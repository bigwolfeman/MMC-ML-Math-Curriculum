#!/usr/bin/env python3
"""Anti-poison certification gate for curriculum generators.

Every new/changed generator MUST pass this before its data is trusted: it
generates N samples from a stage (or a named generator), runs each through the
REAL ``build_certification_report``, and fails if any sample

  * is REFUTED by an oracle (a wrong-answer / poison trace — the cardinal sin), or
  * does not reach the expected certification level.

This is the mechanical enforcement of "we can't be producing invalid data":
a generator is not done until this exits 0.

Usage
-----
    ./.venv/bin/python scripts/certify_stage_samples.py --stage 28.1 --expect C3 --n 25
    ./.venv/bin/python scripts/certify_stage_samples.py --generator proof_assembly_28_1 --expect C2 --n 25
    ./.venv/bin/python scripts/certify_stage_samples.py --stage 24.1 --expect C2   # exit 1 if any sample fails

``--expect`` is the MINIMUM acceptable level (C0<C1<C2<C3<C4); a sample that
certifies higher passes. Use ``--exact`` to require the level exactly.
Exit code 0 = all samples clean and at/above the expected level; 1 = at least
one failure (details printed). A single REFUTED check fails the run regardless
of level.
"""
from __future__ import annotations

import argparse
import sys
import traceback

sys.path.insert(0, "src")

import olympiad_data.generators  # noqa: F401  (fires @register decorators)
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry

# Derive the ladder straight from the enum's definition order (C0<C1<C2<C3<C4…),
# so a higher level like C4_KERNEL_CHECKED always out-ranks the requested minimum
# instead of being mis-treated as unknown.
_ORDER = list(CertificationLevel)
_RANK = {lvl: i for i, lvl in enumerate(_ORDER)}
_BY_NAME = {lvl.name.split("_")[0]: lvl for lvl in _ORDER}  # "C0".."C4"


def _resolve_generators(stage: str | None, generator: str | None):
    if generator:
        return [generator]
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    if not names:
        raise SystemExit(f"[!] no generators registered for stage {stage!r}")
    return list(names)


def _sample_report(gen, difficulty):
    problem = gen.generate(difficulty=difficulty)
    report = build_certification_report(problem)
    refuted = [c.id for c in report.checks if c.status.value == "refuted"]
    lvl = report.achieved_level
    return problem, report, lvl, refuted


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--stage", help="stage id, e.g. 28.1 (all its generators)")
    src.add_argument("--generator", help="a single registered generator name")
    ap.add_argument("--expect", default="C2", help="minimum acceptable level (C0..C4)")
    ap.add_argument("--exact", action="store_true", help="require the level exactly, not >=")
    ap.add_argument("--n", type=int, default=25, help="samples per generator")
    args = ap.parse_args()

    if args.expect not in _BY_NAME:
        raise SystemExit(f"[!] --expect must be one of {sorted(_BY_NAME)}")
    want = _BY_NAME[args.expect]
    want_rank = _RANK[want]

    gen_names = _resolve_generators(args.stage, args.generator)
    difficulties = [i / max(1, args.n - 1) for i in range(args.n)]  # sweep 0..1

    overall_ok = True
    for name in gen_names:
        gen = GeneratorRegistry.get(name)
        passed = poisoned = underlevel = errored = 0
        failures = []
        for d in difficulties:
            try:
                problem, report, lvl, refuted = _sample_report(gen, d)
            except Exception as exc:  # a crash IS a failure — surface it
                errored += 1
                failures.append(f"  d={d:.2f} EXCEPTION {exc!r}\n"
                                + "".join(traceback.format_exception_only(type(exc), exc)))
                continue
            lvl_rank = _RANK.get(lvl, -1)
            ok_level = (lvl == want) if args.exact else (lvl_rank >= want_rank)
            if refuted:
                poisoned += 1
                failures.append(f"  d={d:.2f} REFUTED {refuted} "
                                f"(answer={problem.answer!r}) level={lvl.name if lvl else None}")
            elif not ok_level:
                underlevel += 1
                unknown = [c.id for c in report.checks if c.status.value == "unknown"]
                failures.append(f"  d={d:.2f} level={lvl.name if lvl else None} "
                                f"< {want.name} unknown={unknown}")
            else:
                passed += 1
        ok = poisoned == 0 and underlevel == 0 and errored == 0
        overall_ok &= ok
        tag = "OK " if ok else "FAIL"
        print(f"[{tag}] {name}: {passed}/{args.n} >= {want.name} "
              f"| poisoned={poisoned} underlevel={underlevel} errored={errored}")
        for f in failures[:8]:
            print(f)
        if len(failures) > 8:
            print(f"  ... +{len(failures) - 8} more failures")

    print("\nRESULT:", "PASS (no poison, all at/above level)" if overall_ok
          else "FAIL (see above) — DO NOT ship this generator")
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
