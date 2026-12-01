"""Measure padding and tokens per step for fixed vs token-budget batching.

Two subcommands. Both run on the CPU only.

``collect`` draws records from every registered curriculum stage through the
training path (generator -> WordSpinner -> ProblemFormatter), tokenizes them
with the SmolLM2-135M tokenizer (formatter special tokens plus the Spec 02 tool
tokens, plus one EOS), and writes ``{stage: [lengths]}`` as JSON. A stage whose
generator raises is listed under ``"errors"`` in the output, with the message,
so a hole in the distribution is visible instead of silent.

``simulate`` replays a pooled length stream (stage uniform, then a measured
length uniform, plus an optional tail of 512-900 token records) through three
policies: fixed batch size, the token-budget planner in
``olympiad_data.datasets.batching``, and first-fit-decreasing packing. It
prints one row per policy.

Usage:
    OMP_NUM_THREADS=1 ./.venv/bin/python scripts/measure_dynamic_batching.py \\
        collect --seeds 24 --out ignored/batching/lengths.json
    ./.venv/bin/python scripts/measure_dynamic_batching.py \\
        simulate --lengths ignored/batching/lengths.json

Experiment: docs/experiments/planned/2026-09-26-dynamic-batching-padding.md
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np

TOKENIZER = "HuggingFaceTB/SmolLM2-135M"
TOOL_TOKENS = ["<|tool|>", "<|/tool|>"]  # Spec 02 section 2.3


def _hold_machine_lock():
    """Share the trace-design sampler lock so CPU-heavy samplers never overlap."""
    import fcntl

    handle = open("/tmp/olympiad-trace-design-sampler.lock", "w")
    fcntl.flock(handle, fcntl.LOCK_EX)
    return handle


def collect(seeds: int, difficulty: float, out: Path) -> None:
    import olympiad_data.generators  # noqa: F401  registers every generator
    from olympiad_data.generators.registry import GeneratorRegistry
    from olympiad_data.language import create_spinner
    from olympiad_data.vocab import build_augmented_tokenizer

    tokenizer, formatter = build_augmented_tokenizer(tokenizer_name=TOKENIZER, verbose=False)
    tokenizer.add_special_tokens(
        {"additional_special_tokens": TOOL_TOKENS},
        replace_additional_special_tokens=False,
    )
    lengths: dict[str, list[int]] = {}
    errors: dict[str, str] = {}
    stages = GeneratorRegistry.list_stages()
    started = time.perf_counter()
    for index, stage in enumerate(stages):
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        if not names:
            continue
        stage_lengths: list[int] = []
        for seed in range(seeds):
            rng = random.Random(seed)
            generator = GeneratorRegistry.get(names[seed % len(names)])
            try:
                problem = generator.generate(difficulty=difficulty, _rng=rng)
                spun = create_spinner(seed=seed).spin_problem(problem)
                text = formatter.format(spun).text
            except Exception as exc:  # recorded per stage and reported, never dropped silently
                errors[str(stage)] = f"{type(exc).__name__}: {exc}"
                break
            stage_lengths.append(len(tokenizer(text, add_special_tokens=False)["input_ids"]) + 1)
        if stage_lengths:
            lengths[str(stage)] = stage_lengths
        if index % 50 == 0:
            print(
                f"[collect] {index + 1}/{len(stages)} stages, "
                f"{time.perf_counter() - started:.0f}s, errors={len(errors)}",
                flush=True,
            )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"tokenizer": TOKENIZER, "difficulty": difficulty,
                               "seeds": seeds, "lengths": lengths, "errors": errors}))
    flat = [n for values in lengths.values() for n in values]
    print(
        f"[collect] wrote {out}: stages={len(lengths)} records={len(flat)} "
        f"errors={len(errors)} p50={np.percentile(flat, 50):.0f} "
        f"p90={np.percentile(flat, 90):.0f} p99={np.percentile(flat, 99):.0f} max={max(flat)}"
    )


def pooled_stream(lengths: dict[str, list[int]], n: int, tail: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    stages = sorted(lengths)
    stage_pick = rng.integers(0, len(stages), size=n)
    out = np.empty(n, dtype=np.int64)
    for i, s in enumerate(stage_pick):
        values = lengths[stages[s]]
        out[i] = values[rng.integers(0, len(values))]
    is_tail = rng.random(n) < tail
    out[is_tail] = rng.integers(512, 901, size=int(is_tail.sum()))
    return out


def _round_up(length: int, quantum: int) -> int:
    return -(-length // quantum) * quantum


class _Record(dict):
    """Length-only stand-in for a sampler record: the batcher reads only
    ``record["input_ids"].shape[0]``."""

    def __init__(self, length: int):
        tokens = np.empty(length, dtype=np.uint8)
        super().__init__(input_ids=tokens, labels=tokens)


def simulate_fixed(stream: np.ndarray, batch_size: int, quantum: int) -> dict:
    steps = len(stream) // batch_size
    body = stream[: steps * batch_size].reshape(steps, batch_size)
    widths = np.array([_round_up(int(t), quantum) for t in body.max(axis=1)])
    return _summary([(batch_size, int(w), [int(x) for x in row]) for w, row in zip(widths, body)])


def simulate_budget(stream: np.ndarray, budget: int, window: int, quantum: int,
                    min_fill: float, multiple: int, seed: int) -> dict:
    """Drive the real WindowedTokenBudgetBatcher over the stream."""
    from olympiad_data.datasets.batching import DynamicBatchingConfig, WindowedTokenBudgetBatcher

    config = DynamicBatchingConfig(enabled=True, max_tokens=budget, window_records=window,
                                   length_quantum=quantum, min_fill=min_fill,
                                   batch_size_multiple=multiple)
    # Loss mass = token count: every token supervised with weight 1.
    batcher = WindowedTokenBudgetBatcher(config, seed=seed, loss_mass_fn=lambda labels: float(len(labels)))
    cursor = 0

    def draw(n: int) -> list:
        nonlocal cursor
        out = [_Record(int(v)) for v in stream[cursor:cursor + n]]
        cursor += n
        return out

    batches = []
    while cursor + window <= len(stream) or batcher.pending_batches:
        planned = batcher.next_batch("stage", draw)
        lens = [r["input_ids"].shape[0] for r in planned.records]
        batches.append((len(lens), _round_up(max(lens), quantum), lens, planned.loss_scale))
    return _summary(batches)


def simulate_packing(stream: np.ndarray, row: int, rows_per_step: int, window: int) -> dict:
    """First-fit decreasing into rows of `row` tokens; a step is `rows_per_step` rows.

    Attention cost is counted as dense ``row**2`` per row: without a varlen
    kernel, a block-diagonal mask is applied to a full-row attention.
    """
    rows: list[list[int]] = []
    for start in range(0, len(stream) - window + 1, window):
        bins: list[list[int]] = []
        used: list[int] = []
        for length in sorted((int(v) for v in stream[start:start + window]), reverse=True):
            if length > row:
                raise ValueError(f"record of {length} tokens exceeds packing row {row}")
            for b in range(len(bins)):
                if used[b] + length <= row:
                    bins[b].append(length)
                    used[b] += length
                    break
            else:
                bins.append([length])
                used.append(length)
        rows.extend(bins)
    steps = len(rows) // rows_per_step
    return _summary([
        (rows_per_step, row, [n for r in rows[k * rows_per_step:(k + 1) * rows_per_step] for n in r])
        for k in range(steps)
    ])


def _summary(batches: list) -> dict:
    """``batches`` is a list of (B, T_padded, record lengths[, loss_scale]).

    A token's weight in its step's gradient is ``loss_scale / real_tokens``
    (``loss_scale`` is 1 for fixed batches and packing). ``wcv``/``lbias`` use
    that weight; ``wcv_raw``/``lbias_raw`` drop the scale, which is what the
    token-budget batcher would do without it.
    """
    b = np.array([x[0] for x in batches], dtype=np.float64)
    t = np.array([x[1] for x in batches], dtype=np.float64)
    real = np.array([sum(x[2]) for x in batches], dtype=np.float64)
    padded = b * t
    scale = np.array([x[3] if len(x) > 3 else 1.0 for x in batches], dtype=np.float64)
    rec_len = np.array([n for x in batches for n in x[2]], dtype=np.float64)

    def weight_stats(step_weight):
        # Every token of batch k gets step weight step_weight[k].
        token_w = np.repeat(step_weight, real.astype(np.int64))
        rec_w = np.repeat(step_weight, [len(x[2]) for x in batches])
        # Length bias: mean weight of the tokens of records in each length
        # bucket, relative to the mean over all tokens.
        overall = (rec_len * rec_w).sum() / rec_len.sum()
        edges = (0, 100, 200, 300, 512, 10_000)
        bias = {}
        for lo, hi in zip(edges, edges[1:]):
            sel = (rec_len >= lo) & (rec_len < hi)
            if sel.any():
                bias[f"{lo}-{hi}"] = float((rec_len[sel] * rec_w[sel]).sum() / rec_len[sel].sum() / overall)
        return float(token_w.std() / token_w.mean()), bias

    wcv, bias = weight_stats(scale / real)
    wcv_raw, bias_raw = weight_stats(1.0 / real)
    return {
        "steps": int(len(batches)),
        "padding_fraction": float(1.0 - real.sum() / padded.sum()),
        "real_tokens_per_step": float(real.mean()),
        "padded_tokens_per_step": float(padded.mean()),
        "max_padded_tokens": int(padded.max()),
        "real_per_padded_token": float(real.sum() / padded.sum()),
        "real_tokens_cv": float(real.std() / real.mean()),
        "token_weight_cv": wcv,
        "token_weight_cv_raw": wcv_raw,
        "attn_per_real_token": float((b * t * t).sum() / real.sum()),
        "distinct_shapes": len({(int(x), int(y)) for x, y in zip(b, t)}),
        "length_bias": bias,
        "max_length_bias": max(abs(v - 1.0) for v in bias.values()),
        "length_bias_raw": bias_raw,
        "max_length_bias_raw": max(abs(v - 1.0) for v in bias_raw.values()),
    }


def simulate(lengths_path: Path, records: int, seed: int) -> None:
    payload = json.loads(lengths_path.read_text())
    lengths = payload["lengths"]
    flat = np.array([n for values in lengths.values() for n in values])
    print(f"# lengths: {lengths_path} stages={len(lengths)} records={len(flat)} "
          f"p50={np.percentile(flat, 50):.0f} p90={np.percentile(flat, 90):.0f} "
          f"p99={np.percentile(flat, 99):.0f} max={flat.max()} "
          f"collect_errors={len(payload.get('errors', {}))}")
    budget = 64 * 512
    print(f"# budget={budget} padded tokens; attn = sum(B*T^2)/real tokens; "
          f"wcv = cv of the per-token step weight 1/real_tokens(batch); "
          f"lbias = max over length buckets of |bucket mean step weight / overall - 1|; "
          f"_raw = without the batcher's loss_scale")
    print(f"{'tail':>5} {'policy':<40} {'pad%':>6} {'real/step':>9} {'padded/step':>11} "
          f"{'max_padded':>10} {'real/padded':>11} {'cv(real)':>8} {'wcv':>6} {'lbias':>6} "
          f"{'wcv_raw':>7} {'lbias_raw':>9} {'attn':>6} {'shapes':>6} {'steps':>6}")
    for tail in (0.0, 0.02, 0.05):
        stream = pooled_stream(lengths, records, tail, seed)
        rows = [("fixed B=64 q=1", simulate_fixed(stream, 64, 1)),
                ("fixed B=64 q=256 (morph)", simulate_fixed(stream, 64, 256))]
        for window in (512, 1024, 4096, 8192):
            rows.append((f"budget w={window} q=1",
                         simulate_budget(stream, budget, window, 1, 0.5, 1, seed)))
        rows.append(("budget w=4096 q=1 min_fill=0",
                     simulate_budget(stream, budget, 4096, 1, 0.0, 1, seed)))
        for quantum in (16, 32, 64, 256):
            rows.append((f"budget w=4096 q={quantum}",
                         simulate_budget(stream, budget, 4096, quantum, 0.5, 1, seed)))
        rows.append(("budget w=4096 q=32 multiple=8",
                     simulate_budget(stream, budget, 4096, 32, 0.5, 8, seed)))
        for window in (1024, 4096):
            rows.append((f"pack FFD row=1024 w={window}", simulate_packing(stream, 1024, 32, window)))
        for name, r in rows:
            print(f"{tail:>5.2f} {name:<40} {100 * r['padding_fraction']:>6.1f} "
                  f"{r['real_tokens_per_step']:>9.0f} {r['padded_tokens_per_step']:>11.0f} "
                  f"{r['max_padded_tokens']:>10} {r['real_per_padded_token']:>11.3f} "
                  f"{r['real_tokens_cv']:>8.3f} {r['token_weight_cv']:>6.3f} "
                  f"{r['max_length_bias']:>6.3f} {r['token_weight_cv_raw']:>7.3f} "
                  f"{r['max_length_bias_raw']:>9.3f} "
                  f"{r['attn_per_real_token']:>6.0f} {r['distinct_shapes']:>6} {r['steps']:>6}")
        for name, r in rows[:1] + rows[4:5]:
            buckets = " ".join(f"{k}:{v:.3f}" for k, v in r["length_bias"].items())
            raw = " ".join(f"{k}:{v:.3f}" for k, v in r["length_bias_raw"].items())
            print(f"      length bias of step weight, {name}: {buckets} | without loss_scale: {raw}")


def main() -> None:
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--seeds", type=int, default=24)
    c.add_argument("--difficulty", type=float, default=1.0)
    c.add_argument("--out", type=Path, required=True)
    s = sub.add_parser("simulate")
    s.add_argument("--lengths", type=Path, required=True)
    s.add_argument("--records", type=int, default=200_000)
    s.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    if args.command == "collect":
        _lock = _hold_machine_lock()  # noqa: F841  held until the process exits
        collect(args.seeds, args.difficulty, args.out)
    else:
        simulate(args.lengths, args.records, args.seed)


if __name__ == "__main__":
    main()
