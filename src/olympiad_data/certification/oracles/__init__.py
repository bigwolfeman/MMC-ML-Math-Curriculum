"""Domain oracle plug-ins for generated problem certification."""

from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module, util
from typing import Callable, Iterable

from olympiad_data.certification.levels import CertificationLevel, level_rank
from olympiad_data.certification.report import CertificationCheck
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.traces.tools import VerificationStatus


@dataclass(frozen=True, slots=True)
class OracleCertification:
    """Checks and maximum certification level justified by domain oracles."""

    checks: tuple[CertificationCheck, ...] = ()
    achieved_level: CertificationLevel | None = None


OracleFn = Callable[[Problem, StrategyTraceValidationReport], OracleCertification]


def merge_oracle_results(results: Iterable[OracleCertification]) -> OracleCertification:
    """Merge oracle results while keeping the highest justified level."""

    checks: list[CertificationCheck] = []
    achieved: CertificationLevel | None = None
    for result in results:
        checks.extend(result.checks)
        if result.achieved_level is None:
            continue
        if achieved is None or level_rank(result.achieved_level) > level_rank(achieved):
            achieved = result.achieved_level
    return OracleCertification(checks=tuple(checks), achieved_level=achieved)


def verified_check(
    *,
    id: str,
    backend: str,
    kind: str,
    message: str,
    details: tuple[str, ...] = (),
) -> CertificationCheck:
    """Build a verified oracle check."""

    return CertificationCheck(
        id=id,
        backend=backend,
        kind=kind,
        status=VerificationStatus.VERIFIED,
        message=message,
        details=details,
    )


def refuted_check(
    *,
    id: str,
    backend: str,
    kind: str,
    message: str,
    details: tuple[str, ...] = (),
) -> CertificationCheck:
    """Build a refuted oracle check."""

    return CertificationCheck(
        id=id,
        backend=backend,
        kind=kind,
        status=VerificationStatus.REFUTED,
        message=message,
        details=details,
    )


def unknown_check(
    *,
    id: str,
    backend: str,
    kind: str,
    message: str,
    details: tuple[str, ...] = (),
) -> CertificationCheck:
    """Build an unknown oracle check."""

    return CertificationCheck(
        id=id,
        backend=backend,
        kind=kind,
        status=VerificationStatus.UNKNOWN,
        message=message,
        details=details,
    )


def run_domain_oracles(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Run installed domain oracle modules.

    Imports stay local so a broken optional oracle cannot affect package import.
    Import failures are not swallowed by design; oracle code is part of the
    certified data path and must fail loudly during tests.
    """

    modules = [import_module("olympiad_data.certification.oracles.generic")]
    for name in (
        "algebra",
        "functional_equations",
        "combinatorics",
        "number_theory",
        "geometry",
        "mixed",
        "theorem_preconditions",
        "formal_state",
        "formal_nd",
        "descent",
        "probability_stats",
        "linear_algebra",
        "boolean_logic",
        "discrete_structures",
        "calculus",
        "ml_math",
        "abstract_algebra",
        "rounded_closure",
        "verified_goal",
        "proof_verbs",
        "beside_siblings",
    ):
        module_name = f"olympiad_data.certification.oracles.{name}"
        if util.find_spec(module_name) is None:
            continue
        modules.append(import_module(module_name))

    leaf_result = merge_oracle_results(
        module.certify(problem, trace_report) for module in modules
    )

    proof_graph_name = "olympiad_data.certification.oracles.proof_graph"
    if util.find_spec(proof_graph_name) is None:
        return leaf_result
    proof_graph = import_module(proof_graph_name)
    if hasattr(proof_graph, "certify_with_external_checks"):
        verified_checks = tuple(
            check
            for check in leaf_result.checks
            if check.status is VerificationStatus.VERIFIED
        )
        proof_result = proof_graph.certify_with_external_checks(
            problem,
            trace_report,
            verified_checks=verified_checks,
        )
    else:
        proof_result = proof_graph.certify(problem, trace_report)
    return merge_oracle_results((leaf_result, proof_result))


__all__ = (
    "OracleCertification",
    "OracleFn",
    "merge_oracle_results",
    "refuted_check",
    "run_domain_oracles",
    "unknown_check",
    "verified_check",
)
