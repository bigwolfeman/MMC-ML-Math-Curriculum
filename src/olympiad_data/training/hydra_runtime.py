"""Resolve the Stage 1 -> 70 Hydra tree into the legacy trainer runtime contract."""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

from omegaconf import DictConfig, OmegaConf

from olympiad_data.core.record_format import RecordFormatConfig
from olympiad_data.curriculum.schedule_compose import compose_schedule_fragments
from olympiad_data.runs.schema import RunConfig
from olympiad_data.training.phase_runtime import (
    is_phased,
    phased_flat_keys,
    phased_schedule,
    validate_phased_curriculum,
    web_text_preflight,
)


def resolved_container(config: DictConfig | Mapping[str, Any]) -> dict[str, Any]:
    if isinstance(config, DictConfig):
        value = OmegaConf.to_container(config, resolve=True, throw_on_missing=True)
    else:
        value = deepcopy(dict(config))
    if not isinstance(value, dict):
        raise TypeError("resolved Hydra training config must be a mapping")
    return value


def validate_resolved_training_config(config: Mapping[str, Any]) -> None:
    """Reject declarative settings the production runtime cannot honor exactly."""
    model = config["model"]
    trainer = config["trainer"]
    data = config["data"]
    curriculum = config["curriculum"]
    evaluation = config["eval"]
    wandb = config["wandb"]

    if str(trainer["gradient_dtype"]).lower() != "fp32":
        raise ValueError("trainer.gradient_dtype must be fp32")
    if str(trainer["lr_schedule"]).lower() != "cosine":
        raise ValueError(
            "trainer.lr_schedule must be cosine; no other scheduler is implemented"
        )
    if str(trainer.get("resume_optimizer_policy", "")).lower() not in {
        "strict",
        "fresh",
    }:
        raise ValueError(
            "trainer.resume_optimizer_policy must be 'strict' or 'fresh'"
        )
    optimizer_name = str(trainer["optimizer"]["name"]).lower()
    if optimizer_name not in {"adamw", "ademamix_b1zero"}:
        raise ValueError(f"unsupported trainer optimizer: {optimizer_name!r}")
    if int(data["vocab_size"]) != int(model["vocab_size"]):
        raise ValueError("data.vocab_size must equal model.vocab_size")
    if int(data["seq_len"]) != int(trainer["seq_len"]):
        raise ValueError("data.seq_len must equal trainer.seq_len")
    # Parse (and so validate) the record format block before any allocation.
    RecordFormatConfig.from_mapping(data.get("record_format"))
    if not bool(wandb.get("log_full_resolved_config", False)):
        raise ValueError(
            "wandb.log_full_resolved_config must be true for production training"
        )

    post_stage1 = curriculum["post_stage1"]
    if float(data["post_stage1_weight"]) != float(
        post_stage1["persistent_auxiliary_weight"]
    ):
        raise ValueError(
            "data.post_stage1_weight must equal "
            "curriculum.post_stage1.persistent_auxiliary_weight"
        )
    if is_phased(curriculum):
        # No Stage 1, so none of the Stage 1 token/milestone rules below apply.
        validate_phased_curriculum(config)
        return
    stage1 = curriculum["stage1"]
    if not bool(stage1.get("hierarchical_parent_sampling", False)):
        raise ValueError(
            "curriculum.stage1.hierarchical_parent_sampling=false is unsupported"
        )

    target = int(stage1["target_nonpad_tokens"])
    eval_interval = int(stage1["evaluation_every_tokens"])
    checkpoint_interval = int(stage1["checkpoint_every_tokens"])
    if checkpoint_interval < 1 or target % checkpoint_interval:
        raise ValueError(
            "Stage 1 target_nonpad_tokens must be divisible by "
            "checkpoint_every_tokens"
        )
    declared_milestones = [int(value) for value in evaluation["token_milestones"]]
    if bool(evaluation["enabled"]):
        if eval_interval < 1 or target % eval_interval:
            raise ValueError(
                "Stage 1 target_nonpad_tokens must be divisible by "
                "evaluation_every_tokens"
            )
        expected_milestones = list(range(eval_interval, target + 1, eval_interval))
        if declared_milestones != expected_milestones:
            raise ValueError(
                "eval.token_milestones must exactly match the Stage 1 token interval: "
                f"expected {expected_milestones}, got {declared_milestones}"
            )
        if int(evaluation["final_milestone"]) != target:
            raise ValueError("eval.final_milestone must equal Stage 1 target_nonpad_tokens")
    elif declared_milestones:
        raise ValueError("eval.token_milestones must be empty when eval.enabled=false")


def flatten_training_config(config: Mapping[str, Any]) -> dict[str, Any]:
    """Map the composed config onto the existing trainer's flat runtime keys."""
    validate_resolved_training_config(config)
    model = dict(config["model"])
    trainer = dict(config["trainer"])
    data = dict(config["data"])
    curriculum = dict(config["curriculum"])
    run = dict(config["run"])
    wandb = dict(config["wandb"])
    evaluation = deepcopy(dict(config["eval"]))
    optimizer = dict(trainer.pop("optimizer"))

    flat: dict[str, Any] = {
        **model,
        **trainer,
        "model": model["name"],
        # Retain the declaration boundary so the model factory can reject a
        # Hydra field that would otherwise be logged but ignored at runtime.
        "_declared_model_fields": sorted(model),
        "tokenizer_base": data["tokenizer"],
        # Record format (core/record_format.py): absent = mode tags, the
        # <|S|>/<|k|>/<|A|> records. think_boxed = the SmolLM2 records
        # (<think> trace, \boxed{} answer, configurable token strings).
        # The DSL answer weight is trainer.answer_weight; the tool-record
        # answer weight is trainer.tool_answer_weight (= trainer.answer_weight, Spec 03 R-7).
        "record_format": deepcopy(data.get("record_format")),
        "seq_len": int(trainer["seq_len"]),
        "auxiliary_children": deepcopy(data["children"]),
        "auxiliary_seed": int(data["seed"]),
        "auxiliary_stage1_weight": float(data["stage1_weight"]),
        "auxiliary_post_stage1_weight": float(
            curriculum["post_stage1"]["persistent_auxiliary_weight"]
        ),
        "stage1_full_vocab": bool(data.get("stage1_full_vocab", False)),
        "curriculum_current_focus_pct": float(
            curriculum["post_stage1"]["current_focus_pct"]
        ),
        "curriculum_review_pct": float(curriculum["post_stage1"]["review_pct"]),
        "curriculum_preview_pct": float(curriculum["post_stage1"]["preview_pct"]),
        # Both of these were reachable ONLY as `config.get(..., default)` in
        # train_olympiad.py and were never emitted here, so the Hydra path could
        # not set either one -- lookback was permanently backward-only and the
        # eval window permanently 6. Declared with their historical defaults so
        # nothing moves unless a curriculum asks.
        "curriculum_lookback_all_stages": bool(
            curriculum["post_stage1"].get("lookback_all_stages", False)
        ),
        # Graduation is governed by the run-config completion trackers whenever
        # a run config exists (which it does on the Hydra path), so this is what
        # `curriculum/eval_progress` in wandb is drawn against. Leaving it at 6
        # while the trackers graduate at 3 makes the gauge read 50% at the
        # moment a stage completes.
        "curriculum_eval_window": int(
            curriculum["post_stage1"].get("eval_window", 6)
        ),
        # Tool variants (Spec 02 §7.1.3, datasets/tool_variants.py): the
        # share of each stage's current slice drawn from the admitted tool
        # pool. Absent keys mean off; ToolVariantConfig validates the trio.
        "tool_variant_fraction": float(
            curriculum["post_stage1"].get("tool_variant_fraction", 0.0)
        ),
        "tool_pool_dir": curriculum["post_stage1"].get("tool_pool_dir"),
        "tool_variant_missing_stage": str(
            curriculum["post_stage1"].get("tool_variant_missing_stage", "error")
        ),
        "require_certification": bool(curriculum["certification"]["required"]),
        "certification_policy": curriculum["certification"]["policy"],
        "certification_manifest": bool(curriculum["certification"]["manifest"]),
        "certification_manifest_dir": curriculum["certification"]["manifest_dir"],
        "quarantine_dir": curriculum["certification"]["quarantine_dir"],
        "max_certification_attempts": int(
            curriculum["certification"]["max_attempts"]
        ),
        "checkpoint_dir": run["checkpoint_dir"],
        "seed": int(run["seed"]),
        "wandb_project": wandb["project"],
        "wandb_entity": wandb.get("entity"),
        "wandb_tags": list(wandb.get("tags", [])),
        "wandb_run_name": run["name"],
        "no_wandb": not bool(wandb["enabled"]),
        "use_amp": trainer["precision"] == "bf16",
        "num_workers": int(trainer["data_workers"]),
        "prefetch_count": int(trainer["prefetch_count"]),
        "no_pin_memory": not bool(trainer["pin_memory"]),
        "gradient_accumulation": int(trainer["gradient_accumulation"]),
        "optimizer_name": optimizer["name"],
        "optimizer_resume_policy": trainer["resume_optimizer_policy"],
    }
    if is_phased(curriculum):
        # No Stage 1: no Stage 1 id, token budget or milestone evaluator.
        # The tool pool and the web-text source come from the curriculum.
        flat.update(phased_flat_keys(curriculum))
    else:
        stage1 = curriculum["stage1"]
        flat.update({
            "auxiliary_stage1_stage_id": stage1["stage_id"],
            "hierarchical_bundle_ids": [stage1["stage_id"]],
            "stage1_target_nonpad_tokens": int(stage1["target_nonpad_tokens"]),
            "stage1_checkpoint_every_tokens": int(stage1["checkpoint_every_tokens"]),
            "stage1_milestone_eval": evaluation,
        })
    flat.update({f"optimizer_{key}": value for key, value in optimizer.items() if key != "name"})
    flat.pop("name", None)
    flat.pop("precision", None)
    flat.pop("gradient_dtype", None)
    flat.pop("data_workers", None)
    flat.pop("pin_memory", None)
    forcing = trainer.get("forcing")
    if forcing is not None and forcing != "teacher":
        raise ValueError(
            f"trainer.forcing={forcing!r} is not supported; only 'teacher' "
            "(or an absent/None value) is accepted."
        )
    flat.pop("forcing", None)
    return flat


def resolve_restrict_to(
    curriculum: Mapping[str, Any], *, config_root: Path
) -> tuple[list[str] | None, bool]:
    """``curriculum.restrict_to`` -> (stage ids, exclude-from-lookback).

    Accepts an inline list, or ``{path: <relative file>, ...}`` pointing at a
    newline-delimited stage list (``#`` comments allowed). The file form is what
    a repair re-run wants: the list is machine-generated by
    `scripts/list_changed_stages.py`, and keeping it out of the YAML means the
    config diff stays readable while the list itself stays reviewable.
    """
    raw = curriculum.get("restrict_to")
    if raw is None:
        return None, True
    if isinstance(raw, Mapping):
        exclude = bool(raw.get("exclude_from_lookback", True))
        if "stages" in raw:
            return [str(value) for value in raw["stages"]], exclude
        path = (config_root / str(raw["path"])).resolve()
        if not path.is_file():
            raise FileNotFoundError(f"curriculum.restrict_to.path not found: {path}")
        stages = [
            line.strip()
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        return stages, exclude
    return [str(value) for value in raw], True


def build_run_config(
    config: Mapping[str, Any], *, config_root: Path
) -> RunConfig:
    run_config = config["run"]
    curriculum = config["curriculum"]
    if is_phased(curriculum):
        return _run_config_document(config, phased_schedule(curriculum, config_root=config_root))
    restrict_to, restrict_excludes = resolve_restrict_to(
        curriculum, config_root=config_root
    )
    schedule = compose_schedule_fragments(
        curriculum["schedule_fragments"],
        config_root=config_root,
        stage1_id=curriculum["stage1"]["stage_id"],
        prestage_warmup=curriculum.get("prestage_warmup"),
        expand_bundles=bool(curriculum.get("expand_bundles", False)),
        restrict_to=restrict_to,
        restrict_excludes_from_lookback=restrict_excludes,
    )
    schedule[0]["completion"]["target_nonpad_tokens"] = int(
        curriculum["stage1"]["target_nonpad_tokens"]
    )
    if bool(run_config.get("enforce_default_aime_completion", False)):
        default_completion = run_config["default_completion"]
        if default_completion["mode"] != "aime_accuracy":
            raise ValueError(
                "run.enforce_default_aime_completion requires "
                "run.default_completion.mode=aime_accuracy"
            )
        target = int(default_completion["consecutive_perfect_evals"])
        timeout_steps = default_completion.get("timeout_steps")
        for stage in schedule:
            completion = stage.get("completion")
            if completion is not None and completion.get("mode") == "aime_accuracy":
                completion["consecutive_perfect_evals"] = target
                completion["timeout_steps"] = timeout_steps
    return _run_config_document(config, schedule)


def _run_config_document(config: Mapping[str, Any], schedule: list[dict[str, Any]]) -> RunConfig:
    """RunConfig from the composed stage dicts and the run/trainer blocks."""
    run_config = config["run"]
    document = {
        "name": run_config["name"],
        "description": run_config["description"],
        "mode": run_config["mode"],
        "stages": schedule,
        "exclude_from_lookback": [
            str(stage_id) for stage_id in run_config.get("exclude_from_lookback", [])
        ],
        "default_completion": deepcopy(run_config["default_completion"]),
        "default_checkpoint": deepcopy(run_config["default_checkpoint"]),
        "batch_size": int(config["trainer"]["batch_size"]),
        "learning_rate": float(config["trainer"]["learning_rate"]),
        "wandb": {"project": config["wandb"]["project"]},
    }
    if run_config.get("resume_from_stage") is not None:
        document["resume_from_stage"] = str(run_config["resume_from_stage"])
    return RunConfig.from_dict(document)


def validate_stage1_data(config: Mapping[str, Any], *, project_root: Path) -> None:
    """Fail before model allocation if any configured Stage 1 child is absent.

    A phased curriculum's web-text shards are checked too: present, and
    tokenized with the tokenizer the curriculum names.
    """
    missing = []
    corrupt = []
    if is_phased(config["curriculum"]):
        corrupt.extend(web_text_preflight(config["curriculum"], project_root=project_root))
    for child in config["data"]["children"]:
        path = (project_root / str(child["path"])).resolve()
        if not path.is_dir():
            missing.append(f"{child['name']}: {path}")
            continue
        required = (
            "tokens.u16.bin",
            "doc_offsets.i64.npy",
            "doc_lens.i32.npy",
            "meta.json",
            "tokens.sha256",
        )
        absent = [name for name in required if not (path / name).is_file()]
        if absent:
            corrupt.append(f"{child['name']}: missing {absent}")
            continue
        expected = (path / "tokens.sha256").read_text(encoding="utf-8").split()[-1]
        digest = hashlib.sha256()
        with (path / "tokens.u16.bin").open("rb") as handle:
            while chunk := handle.read(8 << 20):
                digest.update(chunk)
        if digest.hexdigest() != expected:
            corrupt.append(
                f"{child['name']}: token checksum mismatch "
                f"expected={expected} actual={digest.hexdigest()}"
            )
        meta = json.loads((path / "meta.json").read_text(encoding="utf-8"))
        if int(meta.get("n_docs", 0)) < 1 or int(meta.get("n_tokens", 0)) < 1:
            corrupt.append(f"{child['name']}: invalid n_docs/n_tokens in meta.json")
        max_id = meta.get("max_token_id")
        if max_id is not None and int(max_id) >= int(config["model"]["vocab_size"]):
            corrupt.append(
                f"{child['name']}: max_token_id={max_id} exceeds model vocab"
            )
    if missing:
        raise FileNotFoundError(
            "Stage 1 data preflight failed; missing configured sources:\n  - "
            + "\n  - ".join(missing)
        )
    if corrupt:
        raise ValueError(
            "Stage 1 data preflight failed integrity checks:\n  - "
            + "\n  - ".join(corrupt)
        )
