"""Verifier for the first Stage 5 linear-equation trace slice."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable

from olympiad_data.traces.dsl import TraceOp, TraceStep
from olympiad_data.traces.stage5 import STAGE5_TRACE_POLICY, Stage5TracePolicy


@dataclass(frozen=True, slots=True)
class TraceVerificationReport:
    """Structured verifier result."""

    valid: bool
    errors: tuple[str, ...]
    checked_steps: int
    solution: Fraction | None = None

    def raise_for_errors(self) -> None:
        if not self.valid:
            raise ValueError("; ".join(self.errors))


def verify_stage5_linear_trace(
    steps: Iterable[TraceStep],
    *,
    policy: Stage5TracePolicy = STAGE5_TRACE_POLICY,
) -> TraceVerificationReport:
    """Verify a linear-equation Stage 5 trace.

    The verifier checks:
    - operation labels are approved by the Stage 5 policy;
    - every equation step has the same unique solution as the first equation;
    - ``result`` states an actual assignment equal to that solution;
    - ``check`` substitutes the candidate into the original equation.
    """

    trace = tuple(steps)
    errors = list(policy.validate(trace))
    equation_steps = [step for step in trace if step.equation is not None]
    if not equation_steps:
        errors.append("trace must contain at least one structured equation step")
        return TraceVerificationReport(
            valid=False,
            errors=tuple(errors),
            checked_steps=len(trace),
            solution=None,
        )

    try:
        expected_solution = equation_steps[0].equation.solve()
    except ValueError as exc:
        errors.append(f"first equation is not uniquely solvable: {exc}")
        return TraceVerificationReport(
            valid=False,
            errors=tuple(errors),
            checked_steps=len(trace),
            solution=None,
        )

    saw_result = False
    saw_valid_check = False

    for index, step in enumerate(trace):
        if step.equation is not None:
            try:
                solution = step.equation.solve()
            except ValueError as exc:
                errors.append(f"step {index}: equation is not uniquely solvable: {exc}")
                continue
            if solution != expected_solution:
                errors.append(
                    f"step {index}: equation changes solution from "
                    f"{expected_solution} to {solution}"
                )

        if step.op == TraceOp.RESULT.value:
            saw_result = True
            if step.equation is None:
                errors.append(f"step {index}: result step must carry an equation")
            else:
                assignment = step.equation.assignment_value()
                if assignment is None:
                    errors.append(f"step {index}: result must be an assignment")
                elif assignment != expected_solution:
                    errors.append(
                        f"step {index}: result assignment {assignment} does not "
                        f"match solution {expected_solution}"
                    )

        if step.op == TraceOp.CHECK.value:
            if step.check_equation is None or step.candidate is None:
                errors.append(f"step {index}: check step needs equation and candidate")
                continue
            if not step.check_equation.is_satisfied_by(step.candidate):
                errors.append(
                    f"step {index}: candidate {step.candidate} does not satisfy "
                    f"the checked equation"
                )
                continue
            if step.candidate != expected_solution:
                errors.append(
                    f"step {index}: check candidate {step.candidate} does not "
                    f"match solution {expected_solution}"
                )
                continue
            saw_valid_check = True

    if not saw_result:
        errors.append("trace must include a result step")
    if not saw_valid_check:
        errors.append("trace must include a valid substitution check")

    return TraceVerificationReport(
        valid=not errors,
        errors=tuple(errors),
        checked_steps=len(trace),
        solution=expected_solution,
    )
