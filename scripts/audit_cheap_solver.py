#!/usr/bin/env python3
"""Can a TRIVIAL strategy score on this stage? A decisive copyability test.

Why this exists
---------------
Substring leak-testing ("does the answer string appear in the question?") is
unsound in both directions:

* FALSE POSITIVES on short numeric answers -- answer ``2`` matches the ``2`` in
  ``p=(1/2,1/4,1/4)``, so stage 37.2 scored an 83% "leak" while being fine.
* FALSE POSITIVES on selection tasks -- if the task is "give the largest value",
  the answer is *necessarily* one of the inputs. That is not a leak.
* FALSE NEGATIVES on labelled answers -- ``w=3-2i`` never appears verbatim in a
  question that states ``-> 3-2i``.

The question that actually matters is not "is the answer present?" but **"can a
model score without reasoning?"** So run a panel of no-reasoning strategies and
measure their accuracy. A stage where one of them beats ~50% is teaching a
shortcut, whatever the leak metric says.

Measured 2026-07-25 on the 286 scheduled substages in bands 37-70: 35 stages
are solvable by a trivial strategy, split into two fix classes -- constant/
near-binary answer collapse, and trivial extraction (max/min/first/last number).
Both are defects in how OPERANDS ARE DRAWN, not in the trace or the mathematics.

Usage:
    python scripts/audit_cheap_solver.py                    # scheduled 37-70
    python scripts/audit_cheap_solver.py --bands 37 70
    python scripts/audit_cheap_solver.py --stages 47.3 38.7
    python scripts/audit_cheap_solver.py --all-registered   # ignore schedule
"""
from __future__ import annotations

import argparse
import collections
import random
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

import olympiad_data.generators  # noqa: E402,F401
from olympiad_data.core.text_norm import fold_dashes  # noqa: E402
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS  # noqa: E402
from olympiad_data.generators.registry import GeneratorRegistry  # noqa: E402

NUM = re.compile(r"-?\d+(?:/\d+)?")
THRESHOLD = 0.50


def _numbers(text: str) -> list[tuple[str, float]]:
    out: list[tuple[str, float]] = []
    for match in NUM.finditer(text):
        token = match.group(0)
        try:
            if "/" in token:
                num, den = token.split("/")
                value = float(num) / float(den)
            else:
                value = float(token)
        except (ValueError, ZeroDivisionError):
            continue
        out.append((token, value))
    return out


STRATEGIES = {
    "first_number": lambda ns: ns[0][0] if ns else None,
    "last_number": lambda ns: ns[-1][0] if ns else None,
    "max_number": lambda ns: max(ns, key=lambda p: p[1])[0] if ns else None,
    "min_number": lambda ns: min(ns, key=lambda p: p[1])[0] if ns else None,
}


def scheduled_stages() -> list[str]:
    """Substages the composed run will actually train (empty if unavailable)."""
    sys.path.insert(0, str(REPO / "tests"))
    try:
        from training.test_hydra_stage1_runtime import ROOT, _resolved

        from olympiad_data.training.hydra_runtime import build_run_config

        run = build_run_config(_resolved(), config_root=ROOT / "configs")
        return sorted(
            {m for s in run.stages for m in s.sample_stages},
            key=lambda x: [int(v) for v in x.split(".")],
        )
    except Exception as exc:  # pragma: no cover - diagnostic path
        print(f"[warn] could not resolve the schedule ({exc}); falling back to registry")
        return []


def audit(stages: list[str], samples: int) -> list[tuple]:
    rows = []
    for stage in stages:
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        if not names:
            continue
        try:
            gen = GeneratorRegistry.get(names[0])
        except Exception:
            continue
        questions, answers = [], []
        for seed in range(samples):
            try:
                problem = gen.generate(_rng=random.Random(seed))
            except Exception:
                continue
            questions.append(fold_dashes(problem.question_template))
            answers.append(fold_dashes(str(problem.answer)).strip())
        if len(answers) < samples // 2:
            continue
        scores = {
            name: sum(1 for q, a in zip(questions, answers) if fn(_numbers(q)) == a) / len(answers)
            for name, fn in STRATEGIES.items()
        }
        modal = collections.Counter(answers).most_common(1)[0]
        scores["constant_answer"] = modal[1] / len(answers)
        best, value = max(scores.items(), key=lambda kv: kv[1])
        if value >= THRESHOLD:
            rows.append((stage, best, value, len(set(answers)), modal[0]))
    return sorted(rows, key=lambda r: -r[2])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bands", nargs=2, type=int, default=[37, 70])
    ap.add_argument("--stages", nargs="*", default=None)
    # 16 draws gives a +/-12pp swing on a balanced binary stage: 52.6.3 measured
    # 62% at n=16 and 52% at n=1000, i.e. the "defect" was instrument noise.
    # Default high enough that a flag is worth acting on.
    ap.add_argument("--samples", type=int, default=200)
    ap.add_argument("--all-registered", action="store_true",
                    help="ignore the composed schedule; audit every registered substage")
    args = ap.parse_args()

    if args.stages:
        stages = list(args.stages)
    else:
        lo, hi = args.bands
        pool = None if args.all_registered else set(scheduled_stages())
        stages = [
            s for s, cfg in sorted(SUBSTAGE_CONFIGS.items())
            if "." in s and s.replace(".", "").isdigit()
            and lo <= cfg.parent_stage <= hi
            and (pool is None or not pool or s in pool)
        ]

    rows = audit(stages, args.samples)
    print(f"stages tested: {len(stages)}")
    print(f"SOLVABLE BY A TRIVIAL STRATEGY (>={THRESHOLD:.0%}): {len(rows)}\n")
    if rows:
        bands = collections.Counter(s.split(".")[0] for s, *_ in rows)
        print("by band:", dict(sorted(bands.items(), key=lambda kv: int(kv[0]))), "\n")
    for stage, strat, value, uniq, modal in rows:
        print(f"   {stage:9s} {strat:16s} {value:5.0%}  uniq_answers={uniq:<3} modal={modal[:26]!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
