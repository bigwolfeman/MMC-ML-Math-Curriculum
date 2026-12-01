"""Fail-closed certification for generated olympiad problems."""

from __future__ import annotations

import math
import re
from decimal import Decimal, InvalidOperation

from olympiad_data.core.text_norm import fold_dashes
from olympiad_data.certification.levels import (
    CertificationLevel,
    level_at_least,
    min_level,
    parse_certification_level,
)
from olympiad_data.certification.elementary import (
    is_elementary_certification_stage,
    verify_elementary_trace,
)
from olympiad_data.traces.computational import (
    is_computational_certification_stage,
    verify_computational_trace,
)
from olympiad_data.certification.formal_artifacts import validate_formal_artifacts
from olympiad_data.certification.ir_trace import (
    is_ir_bridge_certification_stage,
    verify_ir_trace,
)
from olympiad_data.certification.policy import (
    CertificationPolicy,
    get_certification_policy,
)
from olympiad_data.certification.oracles import run_domain_oracles
from olympiad_data.certification.report import (
    CertificationCheck,
    CertificationReport,
    CertifiedProblem,
)
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import verify_strategy_trace
from olympiad_data.traces.geometry import verify_geometry_trace
from olympiad_data.traces.tools import VerificationStatus


def certify_problem(
    problem: Problem,
    *,
    required_level: CertificationLevel | str | None = None,
    policy: CertificationPolicy | str | None = None,
    use_z3: bool = True,
) -> CertifiedProblem:
    """Certify one generated problem or raise on rejection."""

    report = build_certification_report(
        problem,
        required_level=required_level,
        policy=policy,
        use_z3=use_z3,
    )
    report.raise_for_rejection()
    return CertifiedProblem(problem=problem, report=report)


def build_certification_report(
    problem: Problem,
    *,
    required_level: CertificationLevel | str | None = None,
    policy: CertificationPolicy | str | None = None,
    use_z3: bool = True,
) -> CertificationReport:
    """Build a certification report without raising."""

    resolved_policy = get_certification_policy(policy)
    required = resolved_policy.required_level_for(
        stage=problem.stage,
        problem_type=problem.problem_type,
    )
    if required_level is not None:
        required = min_level(required, parse_certification_level(required_level))

    elementary_mode = is_elementary_certification_stage(problem.stage)
    computational_mode = is_computational_certification_stage(problem.stage)
    geometry_mode = _is_geometry_bridge_stage(problem.stage)
    ir_mode = is_ir_bridge_certification_stage(problem.stage)
    if elementary_mode:
        trace_report = verify_elementary_trace(problem)
    elif computational_mode:
        trace_report = verify_computational_trace(problem)
    elif geometry_mode:
        trace_report = verify_geometry_trace(problem.steps)
    elif ir_mode:
        trace_report = verify_ir_trace(problem)
    else:
        trace_report = verify_strategy_trace(problem.steps, use_z3=use_z3)
    if _requires_proof_assembly_level(problem):
        required = min_level(required, CertificationLevel.C3_PROOF_ASSEMBLY)
    checks: list[CertificationCheck] = [_trace_check(trace_report)]
    checks.extend(_solver_checks(trace_report))
    checks.extend(getattr(trace_report, "ir_checks", ()))

    achieved = CertificationLevel.C0_SHAPE_VALID if trace_report.valid else None

    # The IR battery re-executes the DAG from question-grounded facts and
    # perturbs every live fact to prove the answer responds. That is a genuine
    # independent answer oracle, so it earns C1 on its own -- unlike
    # `_symbolic_answer_check`, which would compare the generator's answer to
    # the generator's own metadata. Band 85 deliberately leaves
    # numeric_answer/symbolic_answer unset so this is the ONLY route to C1.
    if ir_mode and achieved is not None:
        achieved = CertificationLevel.C1_ANSWER_ORACLE

    answer_check = _numeric_answer_check(problem)
    if answer_check is not None:
        checks.append(answer_check)
        if achieved is not None and answer_check.status is VerificationStatus.VERIFIED:
            achieved = CertificationLevel.C1_ANSWER_ORACLE

    symbolic_check = _symbolic_answer_check(problem)
    if symbolic_check is not None:
        checks.append(symbolic_check)
        if achieved is not None and symbolic_check.status is VerificationStatus.VERIFIED:
            achieved = CertificationLevel.C1_ANSWER_ORACLE

    if achieved is not None and _solver_obligations_certified(trace_report):
        achieved = CertificationLevel.C2_PROOF_LEAF

    # IR mode skips the domain oracles for the same reason elementary and
    # computational do: those oracles read the strategy DSL, and the IR grammar
    # is not that grammar. `certify_ir` above IS this band's oracle.
    if not elementary_mode and not computational_mode and not ir_mode:
        oracle_result = run_domain_oracles(problem, trace_report)
        checks.extend(oracle_result.checks)
        if achieved is not None and oracle_result.achieved_level is not None:
            achieved = min_level(achieved, oracle_result.achieved_level)

        formal_result = validate_formal_artifacts(problem)
        checks.extend(formal_result.checks)
        if achieved is not None and formal_result.achieved_level is not None:
            achieved = min_level(achieved, formal_result.achieved_level)

    if any(check.status is VerificationStatus.REFUTED for check in checks):
        achieved = None

    if achieved is not None and _proof_assembly_graph_valid(trace_report, problem):
        checks.append(
            CertificationCheck(
                id="proof_graph",
                backend="python",
                kind="dependency_graph",
                status=VerificationStatus.VERIFIED,
                message="proof dependency graph is structurally valid",
            )
        )

    final_level = achieved or CertificationLevel.C0_SHAPE_VALID
    accepted = achieved is not None and level_at_least(final_level, required)
    if not accepted and trace_report.valid and not trace_report.solver_results and level_at_least(
        required, CertificationLevel.C2_PROOF_LEAF
    ):
        checks.append(
            CertificationCheck(
                id="certification_level",
                backend="policy",
                kind="missing_proof_leaf_certificate",
                status=VerificationStatus.UNKNOWN,
                message="required proof-leaf certification has no verifier obligations",
            )
        )

    return CertificationReport(
        problem_type=problem.problem_type,
        stage=problem.stage,
        required_level=required,
        achieved_level=final_level,
        accepted=accepted,
        checks=tuple(checks),
        trace_report=trace_report,
        policy_name=resolved_policy.name,
    )


def _is_geometry_bridge_stage(stage: int | str) -> bool:
    try:
        parent = int(str(stage).split(".", 1)[0])
    except ValueError:
        return False
    return parent in {9, 10, 11}


def _trace_check(trace_report) -> CertificationCheck:
    status = VerificationStatus.VERIFIED if trace_report.valid else VerificationStatus.REFUTED
    mode = getattr(trace_report, "mode", "strategy")
    message = f"{mode} trace is valid" if trace_report.valid else "; ".join(trace_report.errors)
    return CertificationCheck(
        id="trace_shape",
        backend=mode,
        kind="trace_shape",
        status=status,
        message=message,
        details=trace_report.errors,
    )


def _solver_checks(trace_report) -> tuple[CertificationCheck, ...]:
    checks: list[CertificationCheck] = []
    for index, result in enumerate(trace_report.solver_results):
        checks.append(
            CertificationCheck(
                id=f"solver_{index}",
                backend="z3",
                kind=result.obligation.kind,
                status=result.status,
                message=result.message,
                details=result.details,
            )
        )
    return tuple(checks)


def _numeric_answer_check(problem: Problem) -> CertificationCheck | None:
    if problem.numeric_answer is None:
        return None
    parsed = _parse_numeric_answer(problem.answer)
    if parsed is None:
        return None
    expected = float(problem.numeric_answer)
    status = (
        VerificationStatus.VERIFIED
        if math.isclose(float(parsed), expected, rel_tol=1e-12, abs_tol=1e-12)
        else VerificationStatus.REFUTED
    )
    return CertificationCheck(
        id="numeric_answer",
        backend="python",
        kind="answer_oracle",
        status=status,
        message=f"answer={parsed} numeric_answer={expected}",
    )


def _symbolic_answer_check(problem: Problem) -> CertificationCheck | None:
    if problem.symbolic_answer is None:
        return None
    expected = _normalize_symbolic_answer(str(problem.symbolic_answer))
    actual = _normalize_symbolic_answer(str(problem.answer))
    numerically_equal = False
    if actual != expected:
        actual_number = _parse_numeric_answer(str(problem.answer))
        expected_number = _parse_numeric_answer(str(problem.symbolic_answer))
        numerically_equal = (
            actual_number is not None
            and expected_number is not None
            and actual_number == expected_number
        )
    status = (
        VerificationStatus.VERIFIED
        if actual == expected or numerically_equal
        else VerificationStatus.REFUTED
    )
    return CertificationCheck(
        id="symbolic_answer",
        backend="python",
        kind="answer_oracle",
        status=status,
        message="symbolic answer matches metadata" if status is VerificationStatus.VERIFIED else "symbolic answer differs from metadata",
    )


def _parse_numeric_answer(answer: str) -> Decimal | None:
    text = fold_dashes(answer.strip().replace(",", ""))
    if text.startswith("$") and text.endswith("$"):
        text = text[1:-1].strip()
    # Repeating decimal notation emitted by the fraction curriculum uses a
    # combining overline after every repeating digit, e.g. 0.8̄1̄ = 9/11.
    repeating = re.fullmatch(r"([+-]?)(\d+)\.(\d*)((?:\d\u0304)+)", text)
    if repeating:
        sign = -1 if repeating.group(1) == "-" else 1
        whole = Decimal(int(repeating.group(2)))
        prefix = repeating.group(3)
        digits = repeating.group(4).replace("\u0304", "")
        prefix_scale = Decimal(10 ** len(prefix))
        prefix_value = Decimal(int(prefix)) / prefix_scale if prefix else Decimal(0)
        repeat_value = Decimal(int(digits)) / (
            prefix_scale * Decimal(10 ** len(digits) - 1)
        )
        return Decimal(sign) * (whole + prefix_value + repeat_value)
    frac_match = re.fullmatch(r"\\frac\{([+-]?\d+)\}\{([+-]?\d+)\}", text)
    if frac_match:
        numerator = Decimal(frac_match.group(1))
        denominator = Decimal(frac_match.group(2))
        if denominator == 0:
            return None
        return numerator / denominator
    simple_fraction = re.fullmatch(r"([+-]?\d+)/([+-]?\d+)", text)
    if simple_fraction:
        numerator = Decimal(simple_fraction.group(1))
        denominator = Decimal(simple_fraction.group(2))
        if denominator == 0:
            return None
        return numerator / denominator
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", text):
        return None
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def _normalize_symbolic_answer(answer: str) -> str:
    return re.sub(r"\s+", "", fold_dashes(answer.strip()))


def _solver_obligations_certified(trace_report) -> bool:
    if not trace_report.valid or not trace_report.solver_results:
        return False
    return all(
        result.status in {VerificationStatus.VERIFIED, VerificationStatus.REFUTED}
        for result in trace_report.solver_results
    )


def _proof_assembly_graph_valid(trace_report, problem: Problem) -> bool:
    return trace_report.valid and _is_structural_proof_assembly(problem)


def _is_structural_proof_assembly(problem: Problem) -> bool:
    lines = tuple(step.content.strip() for step in problem.steps)
    return (
        any(line.startswith("lemma:") for line in lines)
        and any(line.startswith("depends_on:") for line in lines)
        and any(line.startswith("assemble:") for line in lines)
    )


# GateFix (2026-07-20): substages that are structural proof assemblies but are
# NOT genuine >=2-independent-leaf C3 assemblies under the honest gate. They were
# tier-inflated by a closed hole (decorative branch or self-attested C4) and are
# honestly reclassified in policy.py. They must not be force-escalated to an
# unreachable C3. Redesign candidates -- do NOT fake leaves to restore C3.
_NON_ASSEMBLY_C3_SUBSTAGES = frozenset({"24.14", "28.9", "28.14", "28.15", "29.10"})


def _requires_proof_assembly_level(problem: Problem) -> bool:
    """Escalate only stages/types intended as certified proof assemblies."""

    if not _is_structural_proof_assembly(problem):
        return False
    stage = str(problem.stage)
    if stage in _NON_ASSEMBLY_C3_SUBSTAGES:
        return False
    if stage in {"38.18", "39.16"}:
        return True
    root_stage = stage.split(".", 1)[0]
    if root_stage in {"22", "24", "25", "26", "27", "28", "30", "40"}:
        return True
    problem_type = problem.problem_type
    return any(
        marker in problem_type
        for marker in ("proof_assembly", "multi_lemma_assembly", "full_trace", "imo_lite")
    )
