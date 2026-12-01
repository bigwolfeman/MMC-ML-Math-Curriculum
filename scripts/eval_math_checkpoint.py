#!/usr/bin/env python3
"""
Evaluate a MORPH checkpoint's math ability on an olympiad eval holdout.

Zero MORPH changes: builds a ``MORPHTransformer`` (optionally quantized), loads a
normalized checkpoint, and scores it against the ``eval_holdout.jsonl`` produced
by ``scripts/export_morph_shards.py``.

Metrics
-------
1. TF (teacher-forced): full-sequence CE per doc, plus CE and top-1 accuracy
   restricted to the ANSWER region (tokens between <|A|> and <|/A|>).
2. gen_em (HONEST, free-running): greedy-decode from the prompt up to & including
   <|S|> — the question + scratchpad trigger, NO gold reasoning. The model must
   generate the ENTIRE trace and the <|A|>answer<|/A|> block. This is the metric
   that measures question -> trace -> answer.
3. answer_given_gold_reasoning (DIAGNOSTIC): greedy-decode from the prompt up to &
   including <|A|> — i.e. the full gold scratchpad IS in the prompt and only the
   answer is generated. This was previously (mis)labeled ``gen_em``; it does NOT
   measure reasoning generation and must never be reported as a solving score
   (see .agents/notes/archived/ai-notes/07-09-2026/NLP-Olympiad-Transition-Overhaul/PLAN.md).

Model
-----
--preset d1024   builds the config inline (ternary backbone + int6 embeds,
                 exactly like tests/growth/test_transplant_e2e.py's _quant).
--preset cloud   builds the cloud config inline (÷1 scale), same quant stack.
--config FILE    a python file exporting ``target_config() -> MORPHConfig`` and
                 optional ``apply_quant(model)``.

State dict is normalized (strip ``_orig_mod.``/``module.`` prefixes; reconcile
``parametrizations.weight.original`` <-> live key names against the target
model), loaded strict=False, and the only tolerated missing/unexpected keys are
quant-parametrization artifacts or ``_cms`` buffers (printed explicitly).

Usage
-----
    .venv/bin/python scripts/eval_math_checkpoint.py \
        --ckpt cloud_init.pt --preset d1024 \
        --eval-file data/morph_shards/olympiad_math_v1/eval_holdout.jsonl \
        --limit 200 --device cuda --out-json eval_metrics.json
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

import numpy as np  # noqa: E402
import torch  # noqa: E402

from growth.math_eval import (  # noqa: E402
    merge_tf_metrics,
    prompt_boundary,
    resolve_answer_ids,
    resolve_scratch_id,
    scratch_boundary,
    score_gen_em,
    teacher_forced_metrics,
)


# ----------------------------------------------------------------------------
# Config construction
# ----------------------------------------------------------------------------
def build_d1024_config():
    """Local mini-growth validation target (Spec.md O6): exact ÷2 of cloud."""
    from morph.model.transformer import MORPHConfig

    return MORPHConfig(
        d_model=1024,
        n_heads=8,
        n_kv_heads=4,
        n_prelude=4,
        n_core=8,
        n_coda=4,
        channel_dims=(512, 320, 192),
        d_ff=2752,
        retention_heads=8,
        vocab_size=49169,
        max_seq_len=4096,
        mean_depth=8,
        max_depth=16,
        bigram_hash_vocab=49152,
        use_kernels=False,
    )


def build_cloud_config():
    """Cloud target (Spec.md O6 references d=2048 cloud; ×2 of d1024)."""
    from morph.model.transformer import MORPHConfig

    return MORPHConfig(
        d_model=2048,
        n_heads=16,
        n_kv_heads=8,
        n_prelude=4,
        n_core=8,
        n_coda=4,
        channel_dims=(1024, 640, 384),
        d_ff=5504,
        retention_heads=16,
        vocab_size=49169,
        max_seq_len=4096,
        mean_depth=8,
        max_depth=16,
        bigram_hash_vocab=49152,
        use_kernels=False,
    )


def apply_preset_quant(model, preset: str) -> Dict[str, Any]:
    """Apply the d1024/cloud quant stack: ternary backbone + int6 embeds,
    matching tests/growth/test_transplant_e2e.py's _quant helper exactly."""
    from morph.model.ternary_qat import apply_ternary_qat
    from morph.model.embed_quant import apply_embed_quant

    tern = apply_ternary_qat(model, scope="backbone", scale_group="tensor")
    emb = apply_embed_quant(model, embed_quant="int6", lm_head_quant="off")
    return {"ternary": tern, "embed": emb}


def load_config_module(path: str):
    """Import a python config file exporting target_config()/apply_quant."""
    p = Path(path).resolve()
    spec = importlib.util.spec_from_file_location("_eval_cfg_mod", str(p))
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot import config module at {p}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "target_config"):
        raise AttributeError(f"{p} must export target_config() -> MORPHConfig")
    return mod


# ----------------------------------------------------------------------------
# Checkpoint normalization / loading
# ----------------------------------------------------------------------------
_ORIG_MOD = re.compile(r"(^|\.)_orig_mod\.")
_PARAM_KEY = re.compile(r"^(.*)\.parametrizations\.(\w+)\.original$")
# tolerated leftover keys: parametrization machinery + _cms mortar buffers +
# quant scale buffers/params.
_TOLERATE = re.compile(r"(parametrizations|_cms|\.scale|original0|\.mask$)")


def _strip_prefixes(sd: Dict[str, torch.Tensor]) -> Dict[str, torch.Tensor]:
    return {
        _ORIG_MOD.sub(r"\1", k).removeprefix("module."): v for k, v in sd.items()
    }


def normalize_state_dict_for_model(
    sd: Dict[str, torch.Tensor], model: torch.nn.Module
) -> Tuple[Dict[str, torch.Tensor], Dict[str, int]]:
    """Reconcile checkpoint keys to the target model's key namespace.

    - strip torch.compile ``_orig_mod.`` / DDP ``module.`` prefixes
    - if a ckpt key is absent from the model but its parametrized form
      (``X.parametrizations.weight.original``) is present, remap to it
    - if a ckpt key IS a parametrized key absent from the model but its live
      form (``X.weight``) is present, remap to the live form
    """
    sd = _strip_prefixes(sd)
    model_keys = set(model.state_dict().keys())
    # Training checkpoints save MorphSeedWrapper, whose owned transformer is
    # under ``model.*``.  Standalone evaluators intentionally construct the raw
    # MORPHTransformer.  Strip that single ownership prefix only when doing so
    # increases exact key overlap; never blindly strip a legitimate module
    # named ``model`` from another architecture.
    direct_overlap = sum(key in model_keys for key in sd)
    stripped_overlap = sum(
        key.removeprefix("model.") in model_keys for key in sd
    )
    wrapper_prefix = 0
    if stripped_overlap > direct_overlap:
        wrapper_prefix = sum(key.startswith("model.") for key in sd)
        sd = {
            key.removeprefix("model."): value for key, value in sd.items()
        }
    out: Dict[str, torch.Tensor] = {}
    stats = {
        "direct": 0,
        "to_param": 0,
        "to_live": 0,
        "unmatched": 0,
        "wrapper_prefix": wrapper_prefix,
    }
    for k, v in sd.items():
        if k in model_keys:
            out[k] = v
            stats["direct"] += 1
            continue
        m = _PARAM_KEY.match(k)
        if m:  # ckpt is parametrized, model may be live
            live = f"{m.group(1)}.{m.group(2)}"
            if live in model_keys:
                out[live] = v
                stats["to_live"] += 1
                continue
        else:  # ckpt is live, model may be parametrized
            for wname in ("weight", "bias"):
                if k.endswith(f".{wname}"):
                    base = k[: -len(wname) - 1]
                    param = f"{base}.parametrizations.{wname}.original"
                    if param in model_keys:
                        out[param] = v
                        stats["to_param"] += 1
                        break
            else:
                out[k] = v
                stats["unmatched"] += 1
                continue
            if k not in out and out.get(param) is None:
                out[k] = v
                stats["unmatched"] += 1
    return out, stats


def load_checkpoint(path: str, model: torch.nn.Module) -> Dict[str, Any]:
    ckpt = torch.load(path, map_location="cpu", weights_only=False)
    if isinstance(ckpt, dict):
        for key in ("model", "model_state_dict", "generator_state_dict", "state_dict"):
            if key in ckpt and isinstance(ckpt[key], dict):
                ckpt = ckpt[key]
                break
    if not isinstance(ckpt, dict):
        raise ValueError(f"unrecognized checkpoint structure at {path}")

    sd, remap_stats = normalize_state_dict_for_model(ckpt, model)
    incompat = model.load_state_dict(sd, strict=False)
    missing = list(incompat.missing_keys)
    unexpected = list(incompat.unexpected_keys)

    bad_missing = [k for k in missing if not _TOLERATE.search(k)]
    bad_unexpected = [k for k in unexpected if not _TOLERATE.search(k)]
    tolerated_missing = [k for k in missing if _TOLERATE.search(k)]
    tolerated_unexpected = [k for k in unexpected if _TOLERATE.search(k)]

    print(f"[ckpt] key remap: {remap_stats}")
    print(f"[ckpt] tolerated missing ({len(tolerated_missing)}): "
          f"{tolerated_missing[:6]}{' ...' if len(tolerated_missing) > 6 else ''}")
    print(f"[ckpt] tolerated unexpected ({len(tolerated_unexpected)}): "
          f"{tolerated_unexpected[:6]}{' ...' if len(tolerated_unexpected) > 6 else ''}")
    if bad_missing or bad_unexpected:
        raise RuntimeError(
            "state_dict load has non-tolerated mismatches:\n"
            f"  missing:    {bad_missing[:20]}\n"
            f"  unexpected: {bad_unexpected[:20]}"
        )
    return {
        "remap": remap_stats,
        "tolerated_missing": len(tolerated_missing),
        "tolerated_unexpected": len(tolerated_unexpected),
    }


# ----------------------------------------------------------------------------
# Eval-file loading
# ----------------------------------------------------------------------------
def load_eval_records(path: str, limit: Optional[int]) -> List[Dict[str, Any]]:
    recs: List[Dict[str, Any]] = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            recs.append(json.loads(line))
            if limit is not None and len(recs) >= limit:
                break
    return recs


# ----------------------------------------------------------------------------
# Forward / generation helpers
# ----------------------------------------------------------------------------
def _forward_logits(model, ids: torch.Tensor) -> torch.Tensor:
    out = model(ids, labels=None, bag_size=0)
    logits = out["logits"]
    if logits is None:
        raise RuntimeError(
            "model returned logits=None (fused-CE path). Build with "
            "use_kernels=False for eval."
        )
    return logits


@torch.no_grad()
def compute_tf(
    model, records, a_open, a_close, pad_id, device, max_seq_len, use_bf16,
) -> Dict[str, Any]:
    """Teacher-forced metrics, batched by exact length (no padding contamination)."""
    by_len: Dict[int, List[int]] = {}
    for i, r in enumerate(records):
        ids = r["input_ids"][:max_seq_len]
        by_len.setdefault(len(ids), []).append(i)

    autocast = torch.amp.autocast(
        "cuda", dtype=torch.bfloat16, enabled=(use_bf16 and device.type == "cuda")
    )
    chunks = []
    for L, idxs in by_len.items():
        if L < 2:
            continue
        for s in range(0, len(idxs), 16):
            group = idxs[s : s + 16]
            batch = torch.tensor(
                [records[i]["input_ids"][:L] for i in group],
                dtype=torch.long, device=device,
            )
            with autocast:
                logits = _forward_logits(model, batch)
            chunks.append(
                teacher_forced_metrics(logits, batch, a_open, a_close, pad_id=pad_id)
            )
    return merge_tf_metrics(chunks) if chunks else {
        "tf_ce": float("nan"), "tf_tokens": 0, "answer_ce": float("nan"),
        "answer_top1_acc": float("nan"), "answer_tokens": 0, "docs": 0,
        "docs_with_answer": 0,
    }


@torch.no_grad()
def generate_gen_em(
    model, tokenizer, records, a_open, a_close, eos_id, device,
    max_new_tokens, max_seq_len, use_bf16, boundary_fn=None,
) -> Dict[str, Any]:
    """Greedy-decode from a prompt boundary, batched by exact prompt length
    (MORPH has no attention-mask input, so equal-length grouping avoids left-pad
    causal corruption).

    ``boundary_fn(ids) -> Optional[int]`` selects what the model must generate:
      - ``prompt_boundary`` (default): prompt up to & incl <|A|> → the model
        generates ONLY the answer given the gold reasoning. This is the
        ``answer_given_gold_reasoning`` metric, NOT a reasoning-generation test.
      - ``scratch_boundary``: prompt up to & incl <|S|> → the model free-runs the
        ENTIRE trace and the answer. This is the honest ``gen_em``.
    Answer extraction (``score_gen_em``) handles both: it pulls the
    <|A|>…<|/A|> span when present (free-run) and falls back to the raw
    generation up to <|/A|> when the tag was already in the prompt (answer-given).
    """
    if boundary_fn is None:
        boundary_fn = lambda ids: prompt_boundary(ids, a_open)
    prompts: List[Tuple[int, List[int], str]] = []
    skipped = 0
    for r in records:
        ids = r["input_ids"][:max_seq_len]
        pb = boundary_fn(ids)
        if pb is None:
            skipped += 1
            continue
        prompts.append((pb, ids[:pb], r["answer"]))

    autocast = torch.amp.autocast(
        "cuda", dtype=torch.bfloat16, enabled=(use_bf16 and device.type == "cuda")
    )

    pred_texts: List[str] = []
    gold: List[str] = []
    by_len: Dict[int, List[int]] = {}
    for i, (plen, _, _) in enumerate(prompts):
        by_len.setdefault(plen, []).append(i)

    for plen, idxs in by_len.items():
        for s in range(0, len(idxs), 16):
            group = idxs[s : s + 16]
            seq = torch.tensor(
                [prompts[i][1] for i in group], dtype=torch.long, device=device
            )
            done = torch.zeros(len(group), dtype=torch.bool, device=device)
            new_cols: List[torch.Tensor] = []
            budget = min(max_new_tokens, max_seq_len - plen)
            for _ in range(max(0, budget)):
                with autocast:
                    logits = _forward_logits(model, seq)
                nxt = logits[:, -1, :].float().argmax(dim=-1)  # [B]
                new_cols.append(nxt.clone())
                seq = torch.cat([seq, nxt[:, None]], dim=1)
                hit = nxt == a_close
                if eos_id is not None:
                    hit = hit | (nxt == eos_id)
                done = done | hit
                if bool(done.all()):
                    break
            gen = (
                torch.stack(new_cols, dim=1) if new_cols
                else torch.zeros((len(group), 0), dtype=torch.long, device=device)
            )
            for j, gi in enumerate(group):
                toks = gen[j].tolist()
                # Keep the <|/A|> close tag so free-run text has a full
                # <|A|>…<|/A|> span for tag extraction; drop a trailing eos.
                # (answer-given text has no <|A|>, so score_gen_em falls back to
                # split-on-close either way.)
                cut = len(toks)
                for k, t in enumerate(toks):
                    if t == a_close:
                        cut = k + 1
                        break
                    if eos_id is not None and t == eos_id:
                        cut = k
                        break
                text = tokenizer.decode(toks[:cut])
                pred_texts.append(text)
                gold.append(prompts[gi][2])

    result = score_gen_em(pred_texts, gold)
    result["skipped_no_prompt"] = skipped
    return result


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--ckpt", required=True, help="MORPH checkpoint (.pt)")
    p.add_argument("--config", default=None,
                   help="python file exporting target_config()/apply_quant")
    p.add_argument("--preset", default=None, choices=["d1024", "cloud"],
                   help="build config inline instead of --config")
    p.add_argument("--eval-file", required=True, help="eval_holdout.jsonl")
    p.add_argument("--limit", type=int, default=None, help="max docs to eval")
    p.add_argument("--device", default="cuda")
    p.add_argument("--max-new-tokens", type=int, default=64,
                   help="answer-given-gold-reasoning budget (answer only, short)")
    p.add_argument("--free-run-max-new-tokens", type=int, default=400,
                   help="honest gen_em budget: full free-run trace + answer")
    p.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
    p.add_argument("--format-mode", default="structured",
                   choices=["structured", "minimal"])
    p.add_argument("--no-bf16", action="store_true",
                   help="disable bf16 autocast (cuda)")
    p.add_argument("--out-json", default=None, help="write metrics json here")
    p.add_argument("--wandb-run", default=None,
                   help="existing wandb run id to log metrics into")
    p.add_argument("--wandb-project", default="olympiad-morph-eval")
    p.add_argument("--wandb-name", default=None,
                   help="create a named W&B evaluation run (mutually compatible with no --wandb-run)")
    p.add_argument("--wandb-group", default=None)
    p.add_argument("--wandb-mode", default="online", choices=("online", "offline"))
    return p.parse_args()


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(16 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    args = parse_args()
    if not args.config and not args.preset:
        print("[!] one of --config or --preset is required")
        return 1

    from morph.model.transformer import MORPHTransformer
    from olympiad_data.vocab import build_augmented_tokenizer

    device = torch.device(args.device)

    # ── config + model ─────────────────────────────────────────────────────
    quant_manifest: Optional[Dict[str, Any]] = None
    cfg_mod = None
    if args.config:
        cfg_mod = load_config_module(args.config)
        config = cfg_mod.target_config()
    elif args.preset == "d1024":
        config = build_d1024_config()
    else:
        config = build_cloud_config()

    print(f"[*] Building MORPHTransformer: d_model={config.d_model}, "
          f"vocab={config.vocab_size}, n_core={config.n_core}, "
          f"use_kernels={config.use_kernels}")
    model = MORPHTransformer(config)

    if cfg_mod is not None and hasattr(cfg_mod, "apply_quant"):
        quant_manifest = cfg_mod.apply_quant(model)
    elif args.preset in ("d1024", "cloud"):
        quant_manifest = apply_preset_quant(model, args.preset)

    load_report = load_checkpoint(args.ckpt, model)
    model.to(device).eval()

    # ── tokenizer + answer ids ─────────────────────────────────────────────
    tokenizer, _ = build_augmented_tokenizer(
        tokenizer_name=args.tokenizer, format_mode=args.format_mode, verbose=False
    )
    a_open, a_close, eos_id = resolve_answer_ids(tokenizer)
    s_open = resolve_scratch_id(tokenizer)
    pad_id = getattr(tokenizer, "pad_token_id", None)
    print(f"[*] tags: <|S|>={s_open} <|A|>={a_open} <|/A|>={a_close} eos={eos_id} pad={pad_id}")

    records = load_eval_records(args.eval_file, args.limit)
    if not records:
        print("[!] no eval records loaded")
        return 1
    # guard: full-vocab ids must fit the model's embedding table
    max_id = max((max(r["input_ids"]) for r in records if r["input_ids"]), default=0)
    if max_id >= config.vocab_size:
        raise RuntimeError(
            f"eval token id {max_id} >= model vocab {config.vocab_size} — "
            f"the eval model must be full-vocab (>= {max_id + 1})"
        )
    print(f"[*] evaluating {len(records)} docs (max token id {max_id})")

    use_bf16 = not args.no_bf16
    tf = compute_tf(model, records, a_open, a_close, pad_id, device,
                    config.max_seq_len, use_bf16)

    # HONEST gen_em: free-run the whole trace from question + <|S|> (no gold
    # reasoning in the prompt). This is the metric that measures question -> trace
    # -> answer. Needs a large token budget for the full trace.
    fr = generate_gen_em(
        model, tokenizer, records, a_open, a_close, eos_id, device,
        args.free_run_max_new_tokens, config.max_seq_len, use_bf16,
        boundary_fn=lambda ids: scratch_boundary(ids, s_open),
    )
    # DIAGNOSTIC ONLY: answer given the gold scratchpad (prompt through <|A|>).
    # Named honestly — this is NOT a reasoning-generation measurement and must not
    # be reported as gen_em (see PLAN.md "Claims we must prove separately").
    ag = generate_gen_em(
        model, tokenizer, records, a_open, a_close, eos_id, device,
        args.max_new_tokens, config.max_seq_len, use_bf16,
        boundary_fn=lambda ids: prompt_boundary(ids, a_open),
    )

    metrics = {
        "tf_ce": tf["tf_ce"],
        "tf_tokens": tf["tf_tokens"],
        "answer_ce": tf["answer_ce"],
        "answer_top1_acc": tf["answer_top1_acc"],
        "answer_tokens": tf["answer_tokens"],
        "docs": tf["docs"],
        "docs_with_answer": tf["docs_with_answer"],
        # honest free-running generation
        "gen_em": fr["gen_em"],
        "gen_num_correct": fr["num_correct"],
        "gen_num_total": fr["num_total"],
        "gen_answerable": fr["answerable"],
        "gen_skipped_no_prompt": fr["skipped_no_prompt"],
        # answer-given-gold-reasoning (diagnostic, formerly the mislabeled gen_em)
        "answer_given_gold_reasoning": ag["gen_em"],
        "answer_given_num_correct": ag["num_correct"],
        "answer_given_num_total": ag["num_total"],
    }

    print("\n" + "=" * 60)
    print("MATH EVAL METRICS")
    print("=" * 60)
    for k, v in metrics.items():
        if isinstance(v, float):
            print(f"  {k:22}: {v:.4f}")
        else:
            print(f"  {k:22}: {v}")

    full_config = {
        "ckpt": args.ckpt,
        "preset": args.preset,
        "config_file": args.config,
        "eval_file": args.eval_file,
        "limit": args.limit,
        "device": args.device,
        "max_new_tokens": args.max_new_tokens,
        "free_run_max_new_tokens": args.free_run_max_new_tokens,
        "use_bf16": use_bf16,
        "model_config": {
            k: v for k, v in vars(config).items()
            if isinstance(v, (int, float, bool, str, tuple, list))
        },
        "quant": bool(quant_manifest),
        "load_report": load_report,
        "artifact_sha256": {
            "checkpoint": _sha256(args.ckpt),
            "eval_file": _sha256(args.eval_file),
        },
    }
    out = {"metrics": metrics, "config": full_config,
           "gen_examples": fr["per_sample"][:10],
           "answer_given_examples": ag["per_sample"][:10]}

    if args.out_json:
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        with open(args.out_json, "w") as f:
            json.dump(out, f, indent=2, default=str)
        print(f"\n[*] wrote {args.out_json}")

    if args.wandb_run or args.wandb_name:
        try:
            import wandb
            run = wandb.init(
                project=args.wandb_project,
                id=args.wandb_run,
                resume="allow" if args.wandb_run else None,
                name=args.wandb_name,
                group=args.wandb_group,
                mode=args.wandb_mode,
                config=full_config,
                tags=["evaluation", "math-free-run", "fp32" if args.no_bf16 else "bf16"],
                save_code=True,
            )
            wandb.log({f"math_eval/{k}": v for k, v in metrics.items()})
            run.finish()
            print(f"[*] logged to wandb run {run.id}")
        except Exception as exc:
            raise RuntimeError("W&B logging failed for formal math evaluation") from exc

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
