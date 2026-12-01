"""Certification report dataclasses."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from olympiad_data.certification.errors import CertificationError
from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.traces.tools import VerificationStatus

if TYPE_CHECKING:
    from olympiad_data.generators.base import Problem
    from olympiad_data.traces.strategy import StrategyTraceValidationReport


@dataclass(frozen=True, slots=True)
class CertificationCheck:
    """One verifier/oracle check recorded in a certification report."""

    id: str
    backend: str
    kind: str
    status: VerificationStatus
    message: str
    details: tuple[str, ...] = ()
    elapsed_ms: float | None = None


@dataclass(frozen=True, slots=True)
class CertificationReport:
    """Certification outcome for one generated problem."""

    problem_type: str
    stage: int | str
    required_level: CertificationLevel
    achieved_level: CertificationLevel
    accepted: bool
    checks: tuple[CertificationCheck, ...]
    trace_report: "StrategyTraceValidationReport | None" = None
    policy_name: str = "legacy_default"
    certifier_version: str = "v1"

    def raise_for_rejection(self) -> None:
        """Raise with actionable check details if certification failed."""

        if self.accepted:
            return
        failed = [
            f"{check.backend}:{check.kind}:{check.status.value}:{check.message}"
            for check in self.checks
            if check.status is not VerificationStatus.VERIFIED
        ]
        detail = "; ".join(failed[:6]) if failed else "required level not achieved"
        raise CertificationError(
            f"{self.problem_type} stage {self.stage} achieved "
            f"{self.achieved_level.value}, required {self.required_level.value}: {detail}"
        )


@dataclass(frozen=True, slots=True)
class CertifiedProblem:
    """A problem plus its immutable certification report."""

    problem: "Problem"
    report: CertificationReport

