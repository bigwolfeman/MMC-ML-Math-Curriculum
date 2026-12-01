"""Exhaustive reachable-problem-type certification coverage gate."""
from __future__ import annotations

import random
from collections import Counter
from dataclasses import dataclass
from typing import Sequence

from olympiad_data.certification.certifier import build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry


@dataclass(frozen=True, slots=True)
class CertificationCoverageFailure:
    stage: str
    generator: str
    problem_type: str
    seed: int
    required_level: str
    achieved_level: str
    failed_checks: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class CertificationCoverageReport:
    attempted: int
    accepted: int
    failures: tuple[CertificationCoverageFailure, ...]

    @property
    def complete(self) -> bool:
        return not self.failures and self.accepted == self.attempted

    @property
    def rejected(self) -> int:
        return self.attempted - self.accepted

    def failures_by_stage(self) -> dict[str, int]:
        return dict(Counter(failure.stage for failure in self.failures))

    def raise_for_incomplete(self) -> None:
        if self.complete:
            return
        stages = ", ".join(
            f"{stage}={count}" for stage, count in self.failures_by_stage().items()
        )
        raise RuntimeError(
            f"curriculum certification incomplete: {self.accepted}/{self.attempted} "
            f"accepted; rejected={self.rejected}; by_stage: {stages}"
        )


def audit_certification_coverage(
    stage_ids: Sequence[str],
    *,
    policy: str = "olympiad_certified",
    seeds_per_problem_type: int = 1,
    seed: int = 20260710,
) -> CertificationCoverageReport:
    if seeds_per_problem_type < 1:
        raise ValueError("seeds_per_problem_type must be >=1")
    failures: list[CertificationCoverageFailure] = []
    attempted = accepted = 0
    for stage in dict.fromkeys(str(value) for value in stage_ids):
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        if not names:
            failures.append(
                CertificationCoverageFailure(
                    stage=stage,
                    generator="<missing>",
                    problem_type="<missing>",
                    seed=seed,
                    required_level="unknown",
                    achieved_level="none",
                    failed_checks=("no registered generator",),
                )
            )
            attempted += 1
            continue
        for name in names:
            generator = GeneratorRegistry.get(name)
            for problem_index, problem_type in enumerate(generator.problem_types):
                for repeat in range(seeds_per_problem_type):
                    sample_seed = seed + problem_index * 1009 + repeat
                    problem = generator.generate(
                        problem_type=problem_type,
                        difficulty=1.0,
                        _rng=random.Random(sample_seed),
                    )
                    report = build_certification_report(problem, policy=policy)
                    attempted += 1
                    if report.accepted:
                        accepted += 1
                        continue
                    failures.append(
                        CertificationCoverageFailure(
                            stage=stage,
                            generator=name,
                            problem_type=problem_type,
                            seed=sample_seed,
                            required_level=report.required_level.value,
                            achieved_level=report.achieved_level.value,
                            failed_checks=tuple(
                                check.message
                                for check in report.checks
                                if check.status.value != "verified"
                            ),
                        )
                    )
    return CertificationCoverageReport(
        attempted=attempted,
        accepted=accepted,
        failures=tuple(failures),
    )
