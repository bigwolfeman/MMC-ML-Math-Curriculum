#!/usr/bin/env python3
"""
Build the compact vocabulary map for the masked-vocabulary subsystem.

Generates N problems per curriculum stage/substage through the EXACT training
pipeline (GeneratorRegistry -> WordSpinner -> ProblemFormatter ->
ShardManager._tokenize with the augmented StarCoder2 tokenizer), accumulates a
token-id histogram over the full training sequences (question + scratchpad +
answer + EOS), force-includes special/digit/math tokens, and emits a versioned
map artifact:

    data/vocab_map/v1/full_to_compact.i32.npy   int32 [V_full], -1 unmapped
    data/vocab_map/v1/compact_to_full.i32.npy   int32 [V_c], ascending full ids
    data/vocab_map/v1/token_counts.i64.npy      int64 [V_c] observed counts
    data/vocab_map/v1/meta.json                 build metadata + coverage

Stages with no registered generators (e.g. 11, 12 in the current registry)
are logged and skipped, never fatal.

Usage:
    .venv/bin/python scripts/build_vocab_map.py                    # defaults
    .venv/bin/python scripts/build_vocab_map.py -n 1000 --out data/vocab_map/v2
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

import numpy as np  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build the compact vocabulary map from curriculum generation."
    )
    parser.add_argument(
        "-n", "--samples-per-stage", type=int, default=500,
        help="Problems generated per stage/substage (default 500)",
    )
    parser.add_argument(
        "--out", type=str, default="data/vocab_map/v1",
        help="Output artifact directory (default data/vocab_map/v1)",
    )
    parser.add_argument(
        "--tokenizer", type=str, default="bigcode/starcoder2-15b",
        help="Base tokenizer (must match training)",
    )
    parser.add_argument(
        "--format-mode", type=str, default="structured",
        choices=["structured", "minimal"],
        help="ProblemFormatter mode (must match training; default structured)",
    )
    parser.add_argument(
        "--max-seq-len", type=int, default=4096,
        help="Tokenization cap during the scan (generous; default 4096)",
    )
    parser.add_argument(
        "--seed", type=int, default=42,
        help="Generation seed (default 42, matches training)",
    )
    parser.add_argument(
        "--generation-workers", type=int, default=8,
        help="Parallel problem-generation threads per stage (default 8)",
    )
    parser.add_argument(
        "--stages", type=str, default=None,
        help="Comma-separated stage ids to restrict the scan (debugging)",
    )
    parser.add_argument(
        "--preserve", type=str, default=None,
        help="Path to an existing vocab map dir whose tokens must ALL survive into "
             "the new map (force-included). Guarantees the new map is a strict "
             "superset so a trained checkpoint's embeddings stay valid after "
             "migration. Typically the map the running checkpoint was trained with.",
    )
    return parser.parse_args()


def enumerate_stage_ids(restrict: List[str] | None) -> List[Any]:
    """All parent stages + non-deprecated substages, in curriculum order."""
    from olympiad_data.curriculum.stages import (
        STAGE_CONFIGS,
        SUBSTAGE_CONFIGS,
        _get_deprecated_stages,
    )

    deprecated = _get_deprecated_stages()
    stage_ids: List[Any] = sorted(STAGE_CONFIGS.keys())
    stage_ids.extend(s for s in sorted(SUBSTAGE_CONFIGS.keys()) if s not in deprecated)

    if restrict:
        wanted = {s.strip() for s in restrict}
        stage_ids = [s for s in stage_ids if str(s) in wanted]
    return stage_ids


def _max_var_concat_run() -> int:
    """Longest run of consecutive single-symbol VARIABLE placeholders any formula
    renders with implicit multiplication (e.g. ``{V} = {l}{w}{h}`` -> run 3).

    This is the enumeration DEPTH the algebra force-include must reach: adjacent
    mapped variables BPE-merge into rare k-letter tokens (``Gar``, ``Old``), and
    only depths up to this run can occur. Computed from the live formula bank so
    the map build fails loudly if a formula ever introduces a longer run than the
    enumeration covers (instead of OOV-crashing a run 600k steps in).
    """
    import re

    try:
        import olympiad_data.generators.algebra.formula_substitution as fs
    except Exception:  # formula generators optional in some checkouts
        return 3
    max_run = 0
    for val in vars(fs).values():
        if isinstance(val, list) and val and isinstance(val[0], dict) and "vars" in val[0]:
            for f in val:
                disp = f.get("display", "")
                # collapse each {var} to a sentinel, keep literals/operators
                seq = "".join(
                    "V" if t.startswith("{") else t
                    for t in re.findall(r"\{[^}]+\}|[^{}]", disp)
                )
                runs = re.findall(r"V+", seq)
                if runs:
                    max_run = max(max_run, max(len(r) for r in runs))
    return max_run


def algebra_symbol_token_ids(tokenizer: Any, max_depth: int | None = None) -> set:
    """Force-include the full token universe of algebra VARIABLE_POOL products.

    Literal-equation and formula-substitution generators emit products of
    single-letter symbols (Latin + Greek) with implicit multiplication —
    ``$RV = A$`` (5.8, run 2), ``$x = Gar$`` for ``x = G × a × r`` (5.9, run 3).
    Adjacent symbols BPE-merge into rare k-letter tokens (``RV``, ``Gar``,
    ``Old``, ``Fed``) that random sampling almost never covers, so they OOV a
    compact map hours into a run. The pool is finite (68 symbols) so its product
    vocabulary is ENUMERABLE up to the max concatenation run: force-include every
    ordered tuple up to that depth (bare + leading-space forms; the space marker
    makes " Gar" a different id than "Gar", and products occur in both positions
    after "= " / ")" / a digit). This closes the tail deterministically instead
    of hoping -n is large enough. Batched tokenization keeps it to ~1 min.
    """
    try:
        from olympiad_data.generators.algebra.formula_bank import VARIABLE_POOL
    except Exception as exc:  # pragma: no cover - pool must exist; loud if not
        raise RuntimeError(f"cannot import VARIABLE_POOL for force-include: {exc}") from exc

    depth = max_depth if max_depth is not None else _max_var_concat_run()
    formula_run = _max_var_concat_run()
    if formula_run > depth:
        raise RuntimeError(
            f"A formula concatenates {formula_run} variables but the algebra "
            f"force-include only enumerates depth {depth}. Raise max_depth (cost "
            f"is |POOL|^depth = {len(VARIABLE_POOL)}^{formula_run}) or separate the "
            f"variables in that formula's display. Refusing to build a map that "
            f"would OOV-crash mid-run."
        )

    vocab_size = len(tokenizer)
    pool = list(VARIABLE_POOL)

    # Enumerate all ordered tuples up to `depth`, in bare and leading-space forms.
    def _tuples(k: int):
        from itertools import product
        for combo in product(pool, repeat=k):
            s = "".join(combo)
            yield s
            yield f" {s}"

    strings: list = []
    for a in pool:  # singles also get the $-wrapped form (formula targets: $x$)
        strings += [a, f" {a}", f"${a}$"]
    for k in range(2, depth + 1):
        strings.extend(_tuples(k))

    ids: set = set()
    CHUNK = 16384
    for i in range(0, len(strings), CHUNK):
        batch = tokenizer(strings[i : i + CHUNK], add_special_tokens=False)["input_ids"]
        for row in batch:
            for tid in row:
                t = int(tid)
                if 0 <= t < vocab_size:
                    ids.add(t)
    print(
        f"[*] Algebra product force-include: depth={depth} (formula max run "
        f"{formula_run}), {len(strings):,} strings -> {len(ids):,} token ids"
    )
    return ids


def git_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT,
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except Exception:
        return "unknown"


def main() -> int:
    args = parse_args()

    from olympiad_data.datasets.shard_manager import ShardManager, ShardConfig
    from olympiad_data.language import create_spinner
    from olympiad_data.core.constants import DEFAULT_GENERATION_DIFFICULTY
    from olympiad_data.vocab import (
        build_augmented_tokenizer,
        build_vocab_map_arrays,
        force_include_token_ids,
        save_vocab_map,
    )

    print(f"[*] Building vocab map -> {args.out}")
    tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=args.tokenizer,
        format_mode=args.format_mode,
        verbose=True,
    )
    v_full = len(tokenizer)

    # Identical pipeline objects to create_curriculum_training_system.
    # ShardManager receives the base tokenizer directly: training encodes via
    # MaskedTokenizer.get_base_tokenizer(), i.e. this exact tokenizer.
    word_spinner = create_spinner(seed=args.seed)
    shard_config = ShardConfig(
        shard_size=args.samples_per_stage,
        max_seq_len=args.max_seq_len,
        generation_workers=args.generation_workers,
    )
    manager = ShardManager(
        tokenizer=tokenizer,
        word_spinner=word_spinner,
        formatter=formatter,
        config=shard_config,
        seed=args.seed,
    )

    restrict = args.stages.split(",") if args.stages else None
    stage_ids = enumerate_stage_ids(restrict)
    print(f"[*] Scanning {len(stage_ids)} stages/substages, "
          f"{args.samples_per_stage} problems each")

    histogram = np.zeros(v_full, dtype=np.int64)
    stage_stats: Dict[str, Dict[str, Any]] = {}
    skipped_no_generators: List[str] = []
    failed_stages: Dict[str, str] = {}

    t_start = time.time()
    for idx, stage in enumerate(stage_ids, 1):
        key = str(stage)
        try:
            shard = manager._generate_shard(stage, DEFAULT_GENERATION_DIFFICULTY)
        except RuntimeError as exc:
            if "No generators registered" in str(exc):
                skipped_no_generators.append(key)
                print(f"[{idx}/{len(stage_ids)}] stage {key}: SKIP (no generators)")
            else:
                failed_stages[key] = str(exc)
                print(f"[{idx}/{len(stage_ids)}] stage {key}: FAILED ({exc})")
            continue
        except Exception as exc:  # never let one stage kill the scan
            failed_stages[key] = f"{type(exc).__name__}: {exc}"
            print(f"[{idx}/{len(stage_ids)}] stage {key}: FAILED ({exc})")
            continue

        real = shard.attention_mask.bool()
        ids = shard.input_ids[real].numpy()
        histogram += np.bincount(ids, minlength=v_full)

        error_docs = sum(1 for p in shard.problem_types if p == "error")
        stage_stats[key] = {
            "docs": len(shard),
            "error_docs": error_docs,
            "tokens": int(real.sum()),
            "unique_tokens": int(np.unique(ids).shape[0]),
        }
        print(
            f"[{idx}/{len(stage_ids)}] stage {key}: {len(shard)} docs "
            f"({error_docs} errors), {stage_stats[key]['tokens']} tokens, "
            f"{stage_stats[key]['unique_tokens']} unique"
        )

    scan_seconds = time.time() - t_start

    # Force-include set + map assembly.
    forced_ids = force_include_token_ids(tokenizer, formatter)
    algebra_ids = algebra_symbol_token_ids(tokenizer)
    forced_ids |= algebra_ids

    # Superset guarantee: every token in a prior map must survive so a checkpoint
    # trained under it keeps valid embeddings after migration (new tokens append).
    preserved_ids: set = set()
    if args.preserve:
        prev_c2f = np.load(Path(args.preserve) / "compact_to_full.i32.npy")
        preserved_ids = {int(x) for x in prev_c2f.tolist()}
        forced_ids |= preserved_ids
        print(f"[*] Preserving {len(preserved_ids)} tokens from {args.preserve} "
              f"(strict-superset guarantee)")
    observed_ids = set(np.nonzero(histogram)[0].tolist())
    full_to_compact, compact_to_full = build_vocab_map_arrays(histogram, forced_ids)
    v_c = int(compact_to_full.shape[0])

    # Hard superset check: every preserved token must be present in the new map.
    if preserved_ids:
        new_full_set = set(compact_to_full.tolist())
        dropped = preserved_ids - new_full_set
        if dropped:
            raise RuntimeError(
                f"Superset guarantee VIOLATED: {len(dropped)} preserved tokens "
                f"missing from new map (e.g. {sorted(dropped)[:8]}). Checkpoint "
                f"migration would corrupt these rows. Aborting."
            )
        print(f"[*] Superset OK: all {len(preserved_ids)} prior-map tokens present.")

    total_mass = int(histogram.sum())
    mapped_mass = int(histogram[compact_to_full].sum())
    coverage = mapped_mass / total_mass if total_mass else 0.0
    forced_only = sorted(forced_ids - observed_ids)
    unmapped_observed = observed_ids - set(compact_to_full.tolist())

    meta = {
        "version": Path(args.out).name,
        "built_at": datetime.now(timezone.utc).isoformat(),
        "git_sha": git_sha(),
        "tokenizer_name": args.tokenizer,
        "format_mode": args.format_mode,
        "full_vocab_size": v_full,
        "compact_vocab_size": v_c,
        "coverage_mass": coverage,
        "n_observed_tokens": len(observed_ids),
        "n_forced_tokens": len(forced_ids),
        "n_forced_only_tokens": len(forced_only),
        "build_args": {
            "samples_per_stage": args.samples_per_stage,
            "max_seq_len": args.max_seq_len,
            "seed": args.seed,
            "generation_workers": args.generation_workers,
            "stages_restricted_to": restrict,
        },
        "scan_seconds": round(scan_seconds, 1),
        "stage_stats": stage_stats,
        "skipped_no_generators": skipped_no_generators,
        "failed_stages": failed_stages,
    }

    out_dir = REPO_ROOT / args.out
    save_vocab_map(out_dir, full_to_compact, compact_to_full, meta, histogram)

    # ------------------------------------------------------------------
    # Coverage report
    # ------------------------------------------------------------------
    print("\n" + "=" * 70)
    print("VOCAB MAP COVERAGE REPORT")
    print("=" * 70)
    print(f"Artifact dir:        {out_dir}")
    print(f"Full vocab size:     {v_full}")
    print(f"Compact vocab (V_c): {v_c}")
    print(f"Stages scanned OK:   {len(stage_stats)}")
    print(f"Stages skipped:      {len(skipped_no_generators)} {skipped_no_generators}")
    print(f"Stages failed:       {len(failed_stages)} {sorted(failed_stages)}")
    print(f"Total token mass:    {total_mass:,}")
    print(f"Mass in map:         {mapped_mass:,} ({100 * coverage:.4f}%)")
    print(f"Observed tokens:     {len(observed_ids)}")
    print(f"Forced-only tokens:  {len(forced_only)} (in map, never observed)")

    if unmapped_observed:
        # Cannot happen by construction (observed => included); loud check anyway.
        print(f"[!!] BUG: {len(unmapped_observed)} observed tokens missing from map!")
        return 1

    top = np.argsort(histogram)[::-1][:20]
    print("\nTop 20 observed tokens:")
    for fid in top:
        if histogram[fid] == 0:
            break
        tok = tokenizer.convert_ids_to_tokens(int(fid))
        print(f"  full_id={int(fid):>6}  compact={int(full_to_compact[fid]):>5}  "
              f"count={int(histogram[fid]):>10,}  {tok!r}")

    if histogram.sum() and coverage < 1.0:
        print("[!!] Coverage below 100% — observed tokens escaped the map (bug).")
        return 1

    print("\n[*] Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
