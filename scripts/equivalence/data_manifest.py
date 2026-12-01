#!/usr/bin/env python
"""Golden-hash manifest of generated curriculum data.

Purpose: prove that a code change did not alter what the curriculum produces.
Run this before the change and after it, then diff the two manifests with
``compare_manifests.py``. A byte-identical manifest is evidence; a passing test
suite is not, because the suite asserts properties, not output.

Two layers are recorded per stage.

``generator``
    The raw ``Problem`` straight from ``GeneratorRegistry``. No spinner, no
    formatter, no tokenizer. Isolates generator behaviour.

``full``
    The production path through ``ShardManager._generate_shard``: generator,
    deterministic word spin, formatter, tokenizer. This is what training eats.

The seeding replicates ``ShardManager._generate_shard``
(``src/olympiad_data/datasets/shard_manager.py:902-933``) exactly, so the
generator layer draws what training draws.

Usage:
    ./.venv/bin/python scripts/equivalence/data_manifest.py --out before.json
    ./.venv/bin/python scripts/equivalence/data_manifest.py --out after.json
    ./.venv/bin/python scripts/equivalence/compare_manifests.py before.json after.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
import traceback
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

import olympiad_data.generators  # noqa: F401,E402  (registers every generator)
from olympiad_data.core.constants import DEFAULT_GENERATION_DIFFICULTY  # noqa: E402
from olympiad_data.curriculum.stages import ALL_STAGE_CONFIGS, get_stage_config  # noqa: E402
from olympiad_data.generators.registry import GeneratorRegistry  # noqa: E402

# Matches ShardManager's epoch stride (shard_manager.py:929).
EPOCH_STRIDE = 0x9E3779B97F4A7C15


def short_error() -> str:
    """Last traceback line, truncated. Some KeyErrors here are 8 KB long."""
    line = traceback.format_exc().strip().splitlines()[-1]
    return line if len(line) <= 240 else line[:240] + f"...[{len(line)} chars]"


def stable_stage_seed(stage: Any) -> int:
    """Stage seed exactly as ShardManager derives it (shard_manager.py:91-93).

    blake2b, not the built-in hash(), so the value is stable across processes
    regardless of PYTHONHASHSEED.
    """
    digest = hashlib.blake2b(str(stage).encode(), digest_size=8).digest()
    return int.from_bytes(digest, "little")


def enumerate_stages() -> list[str]:
    """Every stage id either the registry or the curriculum config knows.

    The two sources disagree in both directions, so the union is the honest
    population. A stage present in one and absent from the other is itself a
    fact worth freezing.
    """
    from_registry = {str(s) for s in GeneratorRegistry.list_stages()}
    from_configs = {str(s) for s in ALL_STAGE_CONFIGS}
    return sorted(from_registry | from_configs, key=_stage_sort_key)


def _stage_sort_key(stage: str) -> tuple:
    parts = []
    for chunk in str(stage).split("."):
        parts.append((0, int(chunk)) if chunk.isdigit() else (1, chunk))
    return tuple(parts)


def _canon(value: Any) -> Any:
    """Canonical, float-exact JSON form. repr() round-trips a Python float."""
    if isinstance(value, float):
        return {"__float__": repr(value)}
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    if isinstance(value, dict):
        return {str(k): _canon(value[k]) for k in sorted(value, key=str)}
    if isinstance(value, (list, tuple)):
        return [_canon(v) for v in value]
    if hasattr(value, "value"):  # Enum
        return {"__enum__": str(value.value)}
    return {"__repr__": repr(value)}


def canon_problem(problem: Any) -> str:
    """Serialize a Problem so that any behaviour change moves the bytes.

    Covers the trace (steps with operation and justification), not just the
    question and answer. A trace-only regression is the exact failure this
    harness exists to catch.
    """
    record = {
        "question_template": problem.question_template,
        "answer": problem.answer,
        "stage": _canon(problem.stage),
        "domain": _canon(problem.domain),
        "problem_type": problem.problem_type,
        "difficulty": _canon(problem.difficulty),
        "spin_slots": _canon(getattr(problem, "spin_slots", {})),
        "numeric_answer": _canon(getattr(problem, "numeric_answer", None)),
        "symbolic_answer": _canon(getattr(problem, "symbolic_answer", None)),
        "steps": [
            {
                "content": step.content,
                "operation": step.operation,
                "justification": step.justification,
            }
            for step in problem.steps
        ],
    }
    return json.dumps(record, sort_keys=True, ensure_ascii=False)


def generator_layer(stage: str, n: int, seed: int, epoch: int) -> dict[str, Any]:
    """Draw n problems for one stage with ShardManager's own seeding."""
    generators = GeneratorRegistry.for_stage(stage)
    entry: dict[str, Any] = {
        # Registration order decides rng.choice outcomes, so freeze it
        # explicitly. An import reorder in generators/__init__.py would
        # otherwise show up as unexplained hash drift.
        "generators": [type(g).__name__ for g in generators],
    }
    if not generators:
        entry["error"] = "no generators registered"
        entry["digest"] = None
        return entry

    # 2.10 and friends are registered generators with no curriculum config
    # entry. ShardManager would fail the same way; record the fact and still
    # draw, because the generator is what this layer is measuring.
    try:
        stage_config = get_stage_config(stage)
        entry["has_stage_config"] = True
    except Exception:
        stage_config = None
        entry["has_stage_config"] = False

    epoch_seed = seed + stable_stage_seed(stage) + epoch * EPOCH_STRIDE
    chooser = random.Random(epoch_seed)
    assignments = [chooser.choice(generators) for _ in range(n)]

    hasher = hashlib.sha256()
    try:
        for index in range(n):
            local_rng = random.Random(epoch_seed + index)
            problem = assignments[index].generate(
                difficulty=DEFAULT_GENERATION_DIFFICULTY,
                max_digits=getattr(stage_config, "max_digits", None),
                min_digits=getattr(stage_config, "min_digits", None),
                _rng=local_rng,
            )
            hasher.update(canon_problem(problem).encode("utf-8"))
            hasher.update(b"\x00")
    except Exception:
        # A stage that raises identically before and after is still equivalent.
        # Freeze the traceback's last line so a NEW failure is visible and an
        # OLD one does not stop the sweep.
        entry["error"] = short_error()
        entry["digest"] = None
        return entry

    entry["digest"] = hasher.hexdigest()
    entry["error"] = None
    return entry


def build_full_layer(seed: int, shard_size: int):
    """Production path: generator, deterministic spin, formatter, tokenizer."""
    from transformers import AutoTokenizer

    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.datasets.shard_manager import ShardConfig, ShardManager
    from olympiad_data.datasets.tokenizer import MaskedTokenizer
    from olympiad_data.language import PHRASE_BANKS, WordSpinner

    tokenizer = AutoTokenizer.from_pretrained(
        "bigcode/starcoder2-15b", local_files_only=True
    )
    manager = ShardManager(
        tokenizer=MaskedTokenizer(tokenizer, tier=10),
        word_spinner=WordSpinner(PHRASE_BANKS, seed=1),
        formatter=ProblemFormatter(),
        config=ShardConfig(shard_size=shard_size, generation_workers=1),
        seed=seed,
    )

    def run(stage: str) -> dict[str, Any]:
        try:
            shard = manager._generate_shard(stage, generation_epoch=0)
        except Exception:
            return {"digest": None, "error": short_error()}
        hasher = hashlib.sha256()
        for row in range(len(shard)):
            hasher.update(bytes(memoryview(shard.input_ids[row].contiguous().numpy())))
            hasher.update(b"\x00")
        return {"digest": hasher.hexdigest(), "error": None, "rows": len(shard)}

    return run


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--n", type=int, default=16, help="problems per stage")
    parser.add_argument("--seed", type=int, default=777)
    parser.add_argument("--epoch", type=int, default=0)
    parser.add_argument(
        "--layers",
        default="generator",
        choices=["generator", "full", "both"],
        help="'full' needs the cached StarCoder2 tokenizer on disk",
    )
    parser.add_argument(
        "--stages",
        default="all",
        help="'all' or a comma-separated list of stage ids",
    )
    parser.add_argument("--label", default="", help="free text stored in the manifest")
    args = parser.parse_args()

    stages = (
        enumerate_stages()
        if args.stages == "all"
        else [s.strip() for s in args.stages.split(",") if s.strip()]
    )

    manifest: dict[str, Any] = {
        "schema": "olympiad-equivalence/data/1",
        "params": {
            "n": args.n,
            "seed": args.seed,
            "epoch": args.epoch,
            "layers": args.layers,
            "difficulty": repr(DEFAULT_GENERATION_DIFFICULTY),
            "stage_count": len(stages),
        },
        "label": args.label,
        "stages": {},
        # Timings are informational and are NOT part of any digest.
        "timings_ms": {},
    }

    want_generator = args.layers in ("generator", "both")
    want_full = args.layers in ("full", "both")
    full_run = build_full_layer(args.seed, args.n) if want_full else None

    started = time.time()
    for position, stage in enumerate(stages, 1):
        stage_started = time.time()
        record: dict[str, Any] = {}
        if want_generator:
            record["generator"] = generator_layer(stage, args.n, args.seed, args.epoch)
        if full_run is not None:
            record["full"] = full_run(stage)
        manifest["stages"][stage] = record
        manifest["timings_ms"][stage] = round((time.time() - stage_started) * 1000, 3)
        if position % 100 == 0 or position == len(stages):
            print(
                f"  {position}/{len(stages)} stages, {time.time() - started:.1f}s",
                file=sys.stderr,
                flush=True,
            )

    # One digest over every stage digest, so a single string identifies the run.
    rollup = hashlib.sha256()
    for stage in stages:
        rollup.update(stage.encode())
        record = manifest["stages"][stage]
        for layer in ("generator", "full"):
            if layer in record:
                rollup.update(str(record[layer].get("digest")).encode())
                rollup.update(str(record[layer].get("error")).encode())
                rollup.update(str(record[layer].get("has_stage_config")).encode())
                if layer == "generator":
                    rollup.update(
                        json.dumps(record[layer]["generators"]).encode()
                    )
    manifest["rollup"] = rollup.hexdigest()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(manifest, indent=1, sort_keys=True, ensure_ascii=False))

    failures = sum(
        1
        for record in manifest["stages"].values()
        for layer in record.values()
        if layer.get("error")
    )
    print(f"stages: {len(stages)}")
    print(f"layers: {args.layers}")
    print(f"stage-layers with an error: {failures}")
    print(f"rollup: {manifest['rollup']}")
    print(f"written: {args.out}")
    print(f"elapsed: {time.time() - started:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
