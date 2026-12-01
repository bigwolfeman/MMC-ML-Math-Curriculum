"""Dump real training-path draws for many substages in one process, keyed by lane.

A lane is the generator's `problem_type`. Tool-record coverage (STYLE.md) is
measured per (substage, lane), and lanes are usually drawn per seed, so a lane
can need many seeds to appear. This script draws seeds 1..N for each substage
through the same path as `sample_stage.py` (registry generator ->
WordSpinner.spin_problem -> ProblemFormatter.format) and keeps, per lane, the
first `--keep` draws in full plus a count of every draw.

It holds the same machine-wide lock as `sample_stage.py` and runs single-threaded.

Usage:
    ./.venv/bin/python scripts/trace_design/dump_lanes.py --stages 3.3 3.4 --seeds 200 --out lanes.json
    ./.venv/bin/python scripts/trace_design/dump_lanes.py --module number_theory/strategy.py --seeds 300 --out nt.json
    ./.venv/bin/python scripts/trace_design/dump_lanes.py --list-module number_theory/strategy.py

`--module SUBSTR` selects every substage whose first registered generator is
defined in a source file whose path contains SUBSTR: a substage belongs to the
module of its generator 0, the unit L77 partitions. The draws of a substage
are those of EVERY generator it registers (STYLE.md §6.5: training draws
them all); each lane entry names the generator that draws it.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from sample_stage import build_tokenizer, count, hold_machine_lock  # noqa: E402


def _stage_sort_key(stage: str) -> tuple:
    return tuple(int(p) if p.isdigit() else 10**6 for p in str(stage).split("."))


def stages_for_module(substr: str) -> list[str]:
    from olympiad_data.generators.registry import GeneratorRegistry

    found = []
    for stage in GeneratorRegistry.list_stages():
        if not isinstance(stage, str) or "." not in stage:
            continue
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        if not names:
            continue
        path = GeneratorRegistry.source_file(names[0]) or ""
        if substr in path:
            found.append(stage)
    return sorted(set(found), key=_stage_sort_key)


def split_record(text: str) -> tuple[str, str]:
    """Return (question, dsl_answer) from a formatted DSL record."""
    question = text.split("\n<|S|>", 1)[0]
    answer = text.rsplit("<|A|>", 1)[1].split("<|/A|>", 1)[0].strip("\n")
    return question, answer


def dump(stages: list[str], n_seeds: int, keep: int, difficulty: float) -> dict:
    from olympiad_data.generators.registry import GeneratorRegistry

    tokenizer, formatter = build_tokenizer()
    out: dict = {}
    for stage in stages:
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        if not names:
            out[stage] = {"error": "no generator registered"}
            continue
        lanes: dict = {}
        keys: set = set()
        for index, name in enumerate(names):
            generator = GeneratorRegistry.get(name)
            _dump_generator(stage, index, name, generator, n_seeds, keep, difficulty, formatter, tokenizer, lanes, keys)
        for entry in lanes.values():
            if "answers" in entry:
                entry["distinct_answers"] = len(entry["answers"])
                top = sorted(entry["answers"].items(), key=lambda kv: -kv[1])[:5]
                entry["top_answers"] = top
                del entry["answers"]
        out[stage] = {"generators": list(names), "seeds": n_seeds, "lanes": lanes}
        print(f"{stage}: {names}  lanes={sorted(k for k in lanes)}", file=sys.stderr)
    return out


def _dump_generator(stage, index, name, generator, n_seeds, keep, difficulty, formatter, tokenizer, lanes, keys) -> None:
    """Seeds 1..n_seeds of one generator of `stage` into `lanes`. `keys`
    holds the (lane, seed) of every draw of the stage so far: a second
    generator drawing one lane at one seed would make (stage, lane, seed)
    name two instances, and raises (sample_draw.DrawKeyCollision)."""
    from olympiad_data.datasets.sample_draw import DrawKeyCollision
    from sample_stage import training_draw

    for seed in range(1, n_seeds + 1):
        try:
            problem, spun = training_draw(generator, stage, seed, difficulty)
            formatted = formatter.format(spun)
        except Exception as exc:  # recorded, never hidden: a generation failure is data
            lanes.setdefault(f"__generation_error__{name}", {"generator": name, "count": 0, "draws": []})
            entry = lanes[f"__generation_error__{name}"]
            entry["count"] += 1
            if len(entry["draws"]) < keep:
                entry["draws"].append({"seed": seed, "error": f"{type(exc).__name__}: {exc}"})
            continue
        question, dsl_answer = split_record(formatted.text)
        lane = problem.problem_type
        if (lane, seed) in keys:
            raise DrawKeyCollision(f"stage {stage} seed {seed}: generator {index} {name} draws lane {lane!r}, which an earlier generator drew at this seed")
        keys.add((lane, seed))
        entry = lanes.setdefault(lane, {"generators": [], "count": 0, "answers": {}, "draws": []})
        if name not in entry["generators"]:
            entry["generators"].append(name)
        entry["count"] += 1
        entry["answers"][dsl_answer] = entry["answers"].get(dsl_answer, 0) + 1
        if len(entry["draws"]) < keep:
            entry["draws"].append(
                {
                    "seed": seed,
                    "generator": name,
                    "question": question,
                    "dsl_answer": dsl_answer,
                    "problem_answer": problem.answer,
                    "dsl_tokens": count(tokenizer, formatted.text),
                    "dsl_record": formatted.text,
                    "cert_payload": repr(getattr(problem, "cert_payload", None)),
                    "numeric_answer": problem.numeric_answer,
                    "symbolic_answer": problem.symbolic_answer,
                }
            )


def main() -> None:
    _lock = hold_machine_lock()  # noqa: F841  held until the process exits
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stages", nargs="*", default=[])
    parser.add_argument("--module", help="select substages whose generator source path contains this")
    parser.add_argument("--list-module", help="print the substages of a module and exit")
    parser.add_argument("--seeds", type=int, default=100, help="draw seeds 1..N per substage")
    parser.add_argument("--keep", type=int, default=3, help="full draws kept per lane")
    parser.add_argument("--difficulty", type=float, default=1.0)
    parser.add_argument("--out", help="write JSON here (default stdout)")
    args = parser.parse_args()

    import olympiad_data.generators  # noqa: F401  registers every generator

    if args.list_module:
        print(" ".join(stages_for_module(args.list_module)))
        return
    stages = list(args.stages)
    if args.module:
        stages += [s for s in stages_for_module(args.module) if s not in stages]
    if not stages:
        parser.error("give --stages or --module")
    result = dump(stages, args.seeds, args.keep, args.difficulty)
    text = json.dumps(result, indent=1, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text)
    else:
        print(text)


if __name__ == "__main__":
    main()
