#!/usr/bin/env python3
"""Hydra/W&B evaluation of the semantic-IR oracle-prefix ladder."""

from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import hydra
import numpy as np
import torch
from omegaconf import DictConfig, OmegaConf

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from olympiad_data.ir import certify_ir, dag_shape_key  # noqa: E402
from olympiad_data.ir.eval_ladder import (  # noqa: E402
    LADDER_LANES,
    LadderItem,
    build_ladder_item,
    score_ladder_outputs,
)
from olympiad_data.ir.serialize import record_from_dict  # noqa: E402


def _sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_ir(path: str, limit: int | None = None):
    records = []
    with open(path) as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            record = record_from_dict(json.loads(line))
            report = certify_ir(record)
            if not report.accepted:
                reasons = [check.reason for check in report.failed_checks()]
                raise ValueError(
                    f"{path}:{line_number} failed IR certification: {reasons}"
                )
            records.append(record)
            if limit is not None and len(records) >= limit:
                break
    if not records:
        raise ValueError(f"no IR records loaded from {path}")
    return records


def _forward_logits(model, ids: torch.Tensor) -> torch.Tensor:
    output = model(ids, labels=None, bag_size=0)
    logits = output["logits"]
    if logits is None:
        raise RuntimeError(
            "model returned logits=None; evaluator requires use_kernels=False"
        )
    return logits


@torch.no_grad()
def _generate(
    model,
    tokenizer,
    items: list[LadderItem],
    *,
    answer_close_id: int,
    eos_id: int | None,
    device: torch.device,
    precision: str,
    max_new_tokens: int,
    max_seq_len: int,
    batch_size: int,
) -> list[str]:
    encoded = [
        tokenizer.encode(item.prompt, add_special_tokens=False) for item in items
    ]
    too_long = [
        (item.problem_id, len(ids))
        for item, ids in zip(items, encoded)
        if len(ids) >= max_seq_len
    ]
    if too_long:
        raise ValueError(
            f"{len(too_long)} prompt(s) reach max_seq_len={max_seq_len}: "
            f"{too_long[:5]}"
        )

    by_length: dict[int, list[int]] = {}
    for index, ids in enumerate(encoded):
        by_length.setdefault(len(ids), []).append(index)
    outputs: list[str | None] = [None] * len(items)
    use_bf16 = precision == "bf16"
    completed = 0

    for prompt_len in sorted(by_length):
        indices = by_length[prompt_len]
        for start in range(0, len(indices), batch_size):
            group = indices[start : start + batch_size]
            sequence = torch.tensor(
                [encoded[index] for index in group],
                dtype=torch.long,
                device=device,
            )
            done = torch.zeros(len(group), dtype=torch.bool, device=device)
            generated_columns: list[torch.Tensor] = []
            budget = min(max_new_tokens, max_seq_len - prompt_len)
            for _ in range(budget):
                with torch.amp.autocast(
                    "cuda",
                    dtype=torch.bfloat16,
                    enabled=(use_bf16 and device.type == "cuda"),
                ):
                    logits = _forward_logits(model, sequence)
                next_token = logits[:, -1, :].float().argmax(dim=-1)
                generated_columns.append(next_token.clone())
                sequence = torch.cat((sequence, next_token[:, None]), dim=1)
                hit = next_token == answer_close_id
                if eos_id is not None:
                    hit = hit | (next_token == eos_id)
                done = done | hit
                if bool(done.all()):
                    break

            generated = torch.stack(generated_columns, dim=1)
            for row, item_index in enumerate(group):
                tokens = generated[row].tolist()
                cut = len(tokens)
                for token_index, token in enumerate(tokens):
                    if token == answer_close_id:
                        cut = token_index + 1
                        break
                    if eos_id is not None and token == eos_id:
                        cut = token_index
                        break
                outputs[item_index] = tokenizer.decode(tokens[:cut])
            completed += len(group)
            if completed % 25 < len(group) or completed == len(items):
                print(f"[generate] {completed}/{len(items)}")

    if any(output is None for output in outputs):
        raise RuntimeError("generation left unfilled output slots")
    return [str(output) for output in outputs]


def _flatten_metrics(metrics: dict) -> dict[str, float | int]:
    flat = {}
    for lane, groups in metrics.items():
        for group, values in groups.items():
            for key, value in values.items():
                if value is not None:
                    flat[f"ir_ladder/{lane}/{group}/{key}"] = value
    return flat


@hydra.main(
    version_base="1.3", config_path="../configs/eval", config_name="ir_ladder"
)
def main(cfg: DictConfig) -> None:
    resolved = OmegaConf.to_container(cfg, resolve=True)
    assert isinstance(resolved, dict)
    lanes = list(cfg.eval.lanes)
    unknown = sorted(set(lanes) - set(LADDER_LANES))
    if unknown:
        raise ValueError(f"unknown eval lanes: {unknown}")
    if cfg.eval.precision not in {"fp32", "bf16"}:
        raise ValueError(f"precision must be fp32 or bf16, got {cfg.eval.precision}")

    random.seed(int(cfg.eval.seed))
    np.random.seed(int(cfg.eval.seed))
    torch.manual_seed(int(cfg.eval.seed))
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(int(cfg.eval.seed))
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False

    sys.path.insert(0, str(Path(cfg.morph_root).resolve()))
    from eval_math_checkpoint import load_checkpoint, load_config_module
    from morph.model.transformer import MORPHTransformer
    from olympiad_data.vocab import build_augmented_tokenizer

    config_module = load_config_module(str(cfg.model_config))
    model_config = config_module.target_config()
    if model_config.use_kernels:
        raise ValueError("IR ladder requires model use_kernels=False")
    model = MORPHTransformer(model_config)
    quant_manifest = config_module.apply_quant(model)
    load_report = load_checkpoint(str(cfg.checkpoint), model)
    device = torch.device(str(cfg.eval.device))
    model.to(device).eval()

    tokenizer, _ = build_augmented_tokenizer(
        tokenizer_name=str(cfg.tokenizer.name),
        format_mode=str(cfg.tokenizer.format_mode),
        verbose=False,
    )
    answer_close_id = int(tokenizer.convert_tokens_to_ids("<|/A|>"))
    eos = getattr(tokenizer, "eos_token_id", None)
    eos_id = int(eos) if eos is not None else None

    train_records = _load_ir(str(cfg.data.train_ir))
    limit = None if cfg.data.limit is None else int(cfg.data.limit)
    eval_records = _load_ir(str(cfg.data.eval_ir), limit=limit)
    train_dags = {dag_shape_key(record) for record in train_records}
    seen_count = sum(
        dag_shape_key(record) in train_dags for record in eval_records
    )
    print(
        f"[data] train={len(train_records)} eval={len(eval_records)} "
        f"seen_dag={seen_count} unseen_dag={len(eval_records) - seen_count}"
    )

    model_config_dict = {
        key: value
        for key, value in vars(model_config).items()
        if isinstance(value, (str, int, float, bool, tuple, list, type(None)))
    }
    run_config = {
        **resolved,
        "model_constructor_config": model_config_dict,
        "quant_manifest": quant_manifest,
        "checkpoint_load_report": load_report,
        "artifact_sha256": {
            "checkpoint": _sha256(str(cfg.checkpoint)),
            "train_ir": _sha256(str(cfg.data.train_ir)),
            "eval_ir": _sha256(str(cfg.data.eval_ir)),
            "model_config": _sha256(str(cfg.model_config)),
        },
        "train_records": len(train_records),
        "eval_records": len(eval_records),
        "seen_dag_records": seen_count,
    }

    import wandb

    run = wandb.init(
        project=str(cfg.wandb.project),
        name=str(cfg.wandb.name),
        group=str(cfg.wandb.group),
        mode=str(cfg.wandb.mode),
        tags=list(cfg.wandb.tags),
        config=run_config,
    )
    try:
        all_items: list[LadderItem] = []
        all_outputs: list[str] = []
        for lane in lanes:
            print(f"[lane] {lane}")
            items = [
                build_ladder_item(
                    record,
                    lane,
                    seen_dag=dag_shape_key(record) in train_dags,
                )
                for record in eval_records
            ]
            outputs = _generate(
                model,
                tokenizer,
                items,
                answer_close_id=answer_close_id,
                eos_id=eos_id,
                device=device,
                precision=str(cfg.eval.precision),
                max_new_tokens=int(cfg.eval.max_new_tokens),
                max_seq_len=int(model_config.max_seq_len),
                batch_size=int(cfg.eval.exact_length_batch_size),
            )
            all_items.extend(items)
            all_outputs.extend(outputs)

        metrics, rows = score_ladder_outputs(all_items, all_outputs)
        output = {"metrics": metrics, "config": run_config, "samples": rows}
        output_path = Path(str(cfg.output_json))
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w") as handle:
            json.dump(output, handle, indent=2, default=str)
        wandb.log(_flatten_metrics(metrics))
        run.summary["output_json"] = str(output_path.resolve())
        print(json.dumps(metrics, indent=2))
        print(f"[output] {output_path.resolve()}")
    finally:
        run.finish()


if __name__ == "__main__":
    main()
