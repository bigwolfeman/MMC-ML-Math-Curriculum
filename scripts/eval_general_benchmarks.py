"""General-capability benchmarks for the d512 MORPH-Math checkpoints — GSM8K (generative,
final-number exact-match) and ARC-Challenge/Easy (multiple-choice by LM log-likelihood).

Companion to scripts/eval_math_checkpoint.py (native-format olympiad gen_em). This one
measures *external* capability of the same checkpoint after the NLP continue-pretrain + SFT:
  - GSM8K  : 2-shot compact prompt (model max_seq_len=512), greedy decode, extract the last
             number / the number after "answer is", exact-match vs gold (#### N).
  - ARC    : score each choice by summed LM logprob of the choice given the question; report
             acc (raw sum) and acc_norm (per-token mean). Random baseline = 1/n_choices.

Reuses the model/quant/tokenizer/checkpoint machinery from eval_math_checkpoint.py so the
build is byte-identical to the math eval (ternary backbone + int6 embed, eager forward).

HONESTY NOTE: this is a 130M, d512 model whose native output is a symbolic trace DSL. On
free-form English benchmarks (GSM8K) and MCQ (ARC) it is expected to score LOW; near-random
ARC and low-single-digit GSM8K are real results for a model this size, not harness failure.
The harness is validated by (a) gold-answer parse self-checks and (b) non-degenerate output
inspection printed at the end.

Run (AFTER training/SFT, on the freed GPU):
  OLYMPIAD_REPO=$PWD PYTHONPATH=<MORPH> \
    python scripts/eval_general_benchmarks.py \
      --ckpt <MORPH>/checkpoints/morph/<run>/step_N.pt \
      --config scripts/eval_configs/d512_math_seed.py \
      --which gsm8k,arc --device cuda --out-json bench.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import torch
import torch.nn.functional as F

# reuse the validated build/load/forward helpers from the math eval script
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from eval_math_checkpoint import (  # noqa: E402
    load_config_module,
    load_checkpoint,
    _forward_logits,
)

# ---------------------------------------------------------------------------
# 2-shot GSM8K prompt — compact so (prompt + generation) stays under max_seq_len=512.
# ---------------------------------------------------------------------------
_GSM8K_FEWSHOT = (
    "Question: Natalia sold clips to 48 friends in April, and half as many in May. "
    "How many clips did she sell altogether?\n"
    "Answer: In May she sold 48 / 2 = 24 clips. Altogether 48 + 24 = 72. "
    "The answer is 72.\n\n"
    "Question: Weng earns $12 an hour for babysitting. Yesterday she babysat for 50 minutes. "
    "How much did she earn?\n"
    "Answer: Per minute she earns 12 / 60 = 0.2 dollars. For 50 minutes she earned "
    "0.2 * 50 = 10 dollars. The answer is 10.\n\n"
)
_STOP_STRINGS = ("\nQuestion:", "\n\nQuestion", "\nQ:", "\n\n")
_NUM_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def _extract_gold_gsm8k(answer_field: str) -> Optional[str]:
    """GSM8K gold answer is the token after '#### '."""
    if "####" not in answer_field:
        return None
    tail = answer_field.split("####")[-1].strip()
    m = _NUM_RE.search(tail)
    if not m:
        return None
    return _canon_num(m.group(0))


def _canon_num(s: str) -> str:
    s = s.replace(",", "").replace("$", "").strip()
    # integer-valued floats collapse to int form so "72" == "72.0"
    try:
        f = float(s)
        if f == int(f):
            return str(int(f))
        return repr(f)
    except ValueError:
        return s


def _extract_pred_number(text: str) -> Optional[str]:
    """Prefer the number after the last 'answer is'; else the last number in the text."""
    low = text.lower()
    idx = low.rfind("answer is")
    if idx != -1:
        m = _NUM_RE.search(text[idx:])
        if m:
            return _canon_num(m.group(0))
    nums = _NUM_RE.findall(text)
    if nums:
        return _canon_num(nums[-1])
    return None


def _cut_at_stop(text: str) -> str:
    cut = len(text)
    for s in _STOP_STRINGS:
        i = text.find(s)
        if i != -1:
            cut = min(cut, i)
    return text[:cut]


@torch.no_grad()
def _greedy_generate(model, ids: List[int], device, max_new_tokens: int,
                     max_seq_len: int, eos_ids: Tuple[int, ...], use_bf16: bool) -> List[int]:
    return _greedy_generate_batch_exact(
        model, [ids], device, max_new_tokens, max_seq_len, eos_ids, use_bf16
    )[0]


@torch.no_grad()
def _greedy_generate_batch_exact(
    model,
    batch_ids: List[List[int]],
    device,
    max_new_tokens: int,
    max_seq_len: int,
    eos_ids: Tuple[int, ...],
    use_bf16: bool,
) -> List[List[int]]:
    """Padding-free greedy generation for prompts with one exact token length."""
    if not batch_ids:
        return []
    prompt_len = len(batch_ids[0])
    if any(len(ids) != prompt_len for ids in batch_ids):
        raise ValueError("exact-length generation received unequal prompt lengths")
    seq = torch.tensor(batch_ids, dtype=torch.long, device=device)
    autocast = torch.amp.autocast("cuda", dtype=torch.bfloat16,
                                  enabled=(use_bf16 and device.type == "cuda"))
    outputs: List[List[int]] = [[] for _ in batch_ids]
    done = torch.zeros(len(batch_ids), dtype=torch.bool, device=device)
    budget = min(max_new_tokens, max_seq_len - prompt_len)
    eos_tensor = torch.tensor(eos_ids, dtype=torch.long, device=device)
    for _ in range(max(0, budget)):
        with autocast:
            logits = _forward_logits(model, seq)
        nxt = logits[:, -1, :].float().argmax(dim=-1)
        was_done = done.clone()
        for row, token in enumerate(nxt.tolist()):
            if not bool(was_done[row]):
                outputs[row].append(int(token))
        hit = (nxt[:, None] == eos_tensor[None, :]).any(dim=1)
        done = done | hit
        seq = torch.cat([seq, nxt[:, None]], dim=1)
        if bool(done.all()):
            break
    return outputs


def eval_gsm8k(model, tokenizer, device, limit: Optional[int], max_new_tokens: int,
               max_seq_len: int, eos_ids: Tuple[int, ...], use_bf16: bool,
               exact_length_batch_size: int = 16,
               cache_dir: Optional[str] = None) -> Dict[str, Any]:
    from datasets import load_dataset
    ds = load_dataset("gsm8k", "main", split="test", cache_dir=cache_dir)
    if limit:
        ds = ds.select(range(min(limit, len(ds))))

    fewshot_ids = tokenizer.encode(_GSM8K_FEWSHOT)
    items: List[Dict[str, Any]] = []
    gold_parse_fail = 0
    for ex in ds:
        gold = _extract_gold_gsm8k(ex["answer"])
        if gold is None:
            gold_parse_fail += 1
            continue
        q_ids = tokenizer.encode(f"Question: {ex['question']}\nAnswer:")
        prompt_ids = fewshot_ids + q_ids
        if len(prompt_ids) > max_seq_len - 8:
            prompt_ids = prompt_ids[-(max_seq_len - 8):]
        items.append({"question": ex["question"], "gold": gold, "prompt_ids": prompt_ids})

    by_len: Dict[int, List[int]] = {}
    for index, item in enumerate(items):
        by_len.setdefault(len(item["prompt_ids"]), []).append(index)
    generated: List[Optional[List[int]]] = [None] * len(items)
    completed = 0
    batch_size = max(1, int(exact_length_batch_size))
    for indices in by_len.values():
        for start in range(0, len(indices), batch_size):
            group = indices[start:start + batch_size]
            batch = [items[index]["prompt_ids"] for index in group]
            outputs = _greedy_generate_batch_exact(
                model, batch, device, max_new_tokens, max_seq_len, eos_ids, use_bf16
            )
            for index, output in zip(group, outputs):
                generated[index] = output
            completed += len(group)
            if completed == len(items) or completed // 25 != (completed - len(group)) // 25:
                print(f"[gsm8k generate] {completed}/{len(items)}", flush=True)

    correct = 0
    parsed = 0
    samples: List[Dict[str, str]] = []
    for item, gen in zip(items, generated):
        assert gen is not None
        text = _cut_at_stop(tokenizer.decode(gen))
        pred = _extract_pred_number(text)
        if pred is not None:
            parsed += 1
            if pred == item["gold"]:
                correct += 1
        if len(samples) < 8:
            samples.append({"q": item["question"][:120], "gen": text[:200],
                            "pred": str(pred), "gold": item["gold"]})
    total = len(items)
    acc = correct / total if total else 0.0
    return {
        "benchmark": "gsm8k",
        "n": total,
        "correct": correct,
        "accuracy": acc,
        "parsed_frac": (parsed / total) if total else 0.0,
        "gold_parse_fail": gold_parse_fail,
        "samples": samples,
    }


@torch.no_grad()
def _seq_choice_logprob(model, prompt_ids: List[int], choice_ids: List[int], device,
                        max_seq_len: int, use_bf16: bool) -> Tuple[float, int]:
    """Summed LM logprob of choice_ids given prompt_ids. Returns (sum_logprob, n_choice_tok)."""
    ids = (prompt_ids + choice_ids)[:max_seq_len]
    plen = min(len(prompt_ids), len(ids))
    clen = len(ids) - plen
    if clen <= 0:
        return (-1e9, 0)
    seq = torch.tensor([ids], dtype=torch.long, device=device)
    autocast = torch.amp.autocast("cuda", dtype=torch.bfloat16,
                                  enabled=(use_bf16 and device.type == "cuda"))
    with autocast:
        logits = _forward_logits(model, seq)  # [1, T, V]
    logits = logits[0].float()
    # token at absolute position p is predicted by logits[p-1]
    lp = F.log_softmax(logits[plen - 1: plen + clen - 1, :], dim=-1)  # [clen, V]
    tgt = torch.tensor(ids[plen: plen + clen], dtype=torch.long, device=device)
    tok_lp = lp.gather(-1, tgt[:, None]).squeeze(-1)  # [clen]
    return (float(tok_lp.sum().item()), clen)


def eval_arc(model, tokenizer, device, config_name: str, split: str,
             limit: Optional[int], max_seq_len: int, use_bf16: bool,
             cache_dir: Optional[str] = None) -> Dict[str, Any]:
    from datasets import load_dataset
    ds = load_dataset(
        "allenai/ai2_arc", config_name, split=split, cache_dir=cache_dir
    )
    if limit:
        ds = ds.select(range(min(limit, len(ds))))
    n = 0
    correct_raw = 0
    correct_norm = 0
    skipped = 0
    for ex in ds:
        choices = ex["choices"]["text"]
        labels = ex["choices"]["label"]
        answer_key = ex["answerKey"]
        if answer_key not in labels:
            skipped += 1
            continue
        gold_idx = labels.index(answer_key)
        prompt_ids = tokenizer.encode(f"Question: {ex['question']}\nAnswer:")
        raw_scores: List[float] = []
        norm_scores: List[float] = []
        for ch in choices:
            ch_ids = tokenizer.encode(f" {ch}")
            s, clen = _seq_choice_logprob(model, prompt_ids, ch_ids, device,
                                          max_seq_len, use_bf16)
            raw_scores.append(s)
            norm_scores.append(s / clen if clen else -1e9)
        n += 1
        if int(torch.tensor(raw_scores).argmax()) == gold_idx:
            correct_raw += 1
        if int(torch.tensor(norm_scores).argmax()) == gold_idx:
            correct_norm += 1
    return {
        "benchmark": f"arc_{config_name}",
        "split": split,
        "n": n,
        "skipped": skipped,
        "acc": (correct_raw / n) if n else 0.0,
        "acc_norm": (correct_norm / n) if n else 0.0,
        "random_baseline": 0.25,
    }


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--ckpt", default=None)
    p.add_argument("--config", default=None,
                   help="python file exporting target_config()/apply_quant() (d512_math_seed.py)")
    p.add_argument("--which", default="gsm8k,arc", help="comma list: gsm8k,arc")
    p.add_argument("--device", default="cuda")
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--max-new-tokens", type=int, default=160)
    p.add_argument("--exact-length-batch-size", type=int, default=16)
    p.add_argument("--tokenizer", default="bigcode/starcoder2-15b")
    p.add_argument(
        "--hf-cache-dir",
        default="data/hf_eval_cache_v2",
        help="versioned project-local Hugging Face cache (avoids stale global schemas)",
    )
    p.add_argument("--format-mode", default="structured")
    p.add_argument("--no-bf16", action="store_true")
    p.add_argument("--out-json", default=None)
    p.add_argument("--wandb-project", default="MORPH-Math")
    p.add_argument("--wandb-name", default=None)
    p.add_argument("--wandb-group", default=None)
    p.add_argument("--wandb-mode", default="online", choices=("online", "offline"))
    p.add_argument("--self-check", action="store_true",
                   help="only run parse/gold self-checks (no model, no GPU)")
    return p.parse_args()


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(16 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _self_check() -> int:
    """CPU-only validation of the parsing contract — run during the training window."""
    assert _extract_gold_gsm8k("...\n#### 72") == "72"
    assert _extract_gold_gsm8k("...\n#### 1,024") == "1024"
    assert _extract_gold_gsm8k("no marker") is None
    assert _extract_pred_number("So the answer is 72.") == "72"
    assert _extract_pred_number("blah 10 then 42 total") == "42"
    assert _extract_pred_number("The answer is 1,024 units") == "1024"
    assert _extract_pred_number("no digits here") is None
    assert _canon_num("72.0") == "72"
    assert _cut_at_stop("ans is 5.\nQuestion: next").strip() == "ans is 5."
    print("[self-check] GSM8K/ARC parse contract OK")
    return 0


def main() -> int:
    args = parse_args()
    if args.self_check:
        return _self_check()
    if not args.ckpt or not args.config:
        print("[!] --ckpt and --config are required (unless --self-check)")
        return 1

    from morph.model.transformer import MORPHTransformer
    from olympiad_data.vocab import build_augmented_tokenizer

    device = torch.device(args.device)
    cfg_mod = load_config_module(args.config)
    config = cfg_mod.target_config()
    print(f"[*] MORPHTransformer d_model={config.d_model} vocab={config.vocab_size} "
          f"use_kernels={config.use_kernels} max_seq_len={config.max_seq_len}")
    model = MORPHTransformer(config)
    if hasattr(cfg_mod, "apply_quant"):
        cfg_mod.apply_quant(model)
    load_report = load_checkpoint(args.ckpt, model)
    model.to(device).eval()

    tokenizer, _ = build_augmented_tokenizer(
        tokenizer_name=args.tokenizer, format_mode=args.format_mode, verbose=False
    )
    # eos stop set: id 0 is the shard/document separator this model trained with; also fold in
    # the tokenizer's eos if defined.
    eos_ids = {0}
    if getattr(tokenizer, "eos_token_id", None) is not None:
        eos_ids.add(int(tokenizer.eos_token_id))
    eos_ids = tuple(sorted(eos_ids))

    which = {w.strip() for w in args.which.split(",") if w.strip()}
    use_bf16 = not args.no_bf16
    run_config: Dict[str, Any] = {
        **vars(args),
        "checkpoint_sha256": _sha256(args.ckpt),
        "load_report": load_report,
        "model_config": {
            key: value for key, value in vars(config).items()
            if isinstance(value, (int, float, bool, str, tuple, list))
        },
        "use_bf16": use_bf16,
    }
    results: Dict[str, Any] = {
        "ckpt": args.ckpt,
        "config": args.config,
        "run_config": run_config,
        "results": [],
    }

    if "gsm8k" in which:
        print("[*] GSM8K …")
        r = eval_gsm8k(model, tokenizer, device, args.limit, args.max_new_tokens,
                       config.max_seq_len, eos_ids, use_bf16,
                       args.exact_length_batch_size, args.hf_cache_dir)
        print(f"    GSM8K: acc={r['accuracy']*100:.2f}%  n={r['n']}  "
              f"parsed={r['parsed_frac']*100:.1f}%")
        for s in r["samples"][:4]:
            print(f"      pred={s['pred']} gold={s['gold']} | {s['gen'][:80]!r}")
        results["results"].append(r)

    if "arc" in which:
        for cfg_name in ("ARC-Challenge", "ARC-Easy"):
            print(f"[*] {cfg_name} …")
            r = eval_arc(model, tokenizer, device, cfg_name, "test",
                         args.limit, config.max_seq_len, use_bf16,
                         args.hf_cache_dir)
            print(f"    {cfg_name}: acc={r['acc']*100:.2f}%  "
                  f"acc_norm={r['acc_norm']*100:.2f}%  n={r['n']}")
            results["results"].append(r)

    if args.out_json:
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        with open(args.out_json, "w") as f:
            json.dump(results, f, indent=2)
        print(f"[*] wrote {args.out_json}")
    if args.wandb_name:
        import wandb

        run = wandb.init(
            project=args.wandb_project,
            name=args.wandb_name,
            group=args.wandb_group,
            mode=args.wandb_mode,
            config=run_config,
            tags=["evaluation", "general-benchmarks", "fp32" if args.no_bf16 else "bf16"],
            save_code=True,
        )
        metrics: Dict[str, float] = {}
        for result in results["results"]:
            benchmark = str(result["benchmark"]).replace("-", "_").lower()
            for key in ("accuracy", "parsed_frac", "acc", "acc_norm", "n", "correct"):
                value = result.get(key)
                if isinstance(value, (int, float)):
                    metrics[f"general_eval/{benchmark}/{key}"] = float(value)
        wandb.log(metrics)
        run.summary["output_json"] = str(Path(args.out_json).resolve()) if args.out_json else None
        run.finish()
        print(f"[*] logged to wandb run {run.id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
