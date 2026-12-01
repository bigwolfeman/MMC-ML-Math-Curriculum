"""Generic oracle checks that are domain independent."""

from __future__ import annotations

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import OracleCertification, verified_check
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.traces.tools import VerificationStatus


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Promote traces with verified solver obligations to C2.

    This wraps the existing Z3 backend results as an oracle result so later
    domain modules can focus on exact non-Z3 checks.
    """

    if not trace_report.valid or not trace_report.solver_results:
        return OracleCertification()
    if not all(
        result.status in {VerificationStatus.VERIFIED, VerificationStatus.REFUTED}
        for result in trace_report.solver_results
    ):
        return OracleCertification()
    return OracleCertification(
        checks=(
            verified_check(
                id="solver_leaf_certificate",
                backend="oracle",
                kind="solver_leaf_certificate",
                message="all emitted solver obligations reached terminal verified/refuted status",
            ),
        ),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )
