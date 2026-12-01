"""CLI audit for generated problem certification."""

from __future__ import annotations

import argparse
import json
from collections import Counter

from olympiad_data.certification import (
    CertificationLevel,
    build_certification_report,
    parse_certification_level,
)
import olympiad_data.generators  # noqa: F401 - import side effects register generators
from olympiad_data.generators.registry import GeneratorRegistry


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, help="Stage id, e.g. 16.9 or 24.15")
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--min", default=None, help="Minimum level, e.g. C2")
    parser.add_argument("--policy", default="olympiad_certified")
    parser.add_argument("--jsonl", default=None, help="Optional report JSONL path")
    args = parser.parse_args(argv)

    required = parse_certification_level(args.min) if args.min else None
    names = GeneratorRegistry.for_stage(args.stage, instantiate=False)
    if not names:
        raise SystemExit(f"no generators registered for stage {args.stage}")

    accepted = 0
    rejected = 0
    levels: Counter[str] = Counter()
    statuses: Counter[str] = Counter()
    rows: list[dict[str, object]] = []

    for index in range(args.samples):
        generator = GeneratorRegistry.get(names[index % len(names)])
        problem = generator.generate(seed=index)
        report = build_certification_report(
            problem,
            required_level=required,
            policy=args.policy,
        )
        accepted += int(report.accepted)
        rejected += int(not report.accepted)
        levels[report.achieved_level.value] += 1
        for check in report.checks:
            statuses[f"{check.backend}:{check.kind}:{check.status.value}"] += 1
        rows.append(
            {
                "index": index,
                "stage": args.stage,
                "problem_type": problem.problem_type,
                "accepted": report.accepted,
                "required_level": report.required_level.value,
                "achieved_level": report.achieved_level.value,
                "checks": [
                    {
                        "backend": check.backend,
                        "kind": check.kind,
                        "status": check.status.value,
                        "message": check.message,
                    }
                    for check in report.checks
                ],
            }
        )

    if args.jsonl:
        with open(args.jsonl, "w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, sort_keys=True) + "\n")

    print(f"stage={args.stage} samples={args.samples} accepted={accepted} rejected={rejected}")
    print(f"levels={dict(levels)}")
    print(f"statuses={dict(statuses)}")
    return 0 if rejected == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
