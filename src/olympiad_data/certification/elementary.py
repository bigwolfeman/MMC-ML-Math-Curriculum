"""Certification helpers for elementary symbolic-manipulation traces."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from olympiad_data.generators.base import Problem
from olympiad_data.traces.tools import VerificationResult


_FORBIDDEN_MARKERS = ("{{", "}}", "<|S|>", "<|A|>", "<|T|>")
_STAGE5_ALLOWED_OPS = frozenset(
    {
        "restate",
        "bind",
        "formula",
        "substitute",
        "normalize_sign",
        "distribute_rule",
        "distribute_compute",
        "distribute",
        "move_terms",
        "collect",
        "combine",
        "isolate",
        "simplify",
        "multiply_reciprocal",
        "scale_decimal",
        "square",
        "power",
        "multiply",
        "divide",
        "add",
        "subtract",
        "sum",
        "compare",
        "constraint",
        "solve_constraint",
        "result",
        "check",
        "check_symbolic",
        "compute",
        "evaluate",
        "negate",
        "reorder",
        "scale",
        "cross_multiply",
        "extract",
        "set_denom_zero",
        "solve",
        "exclude",
    }
)
_EQUATION_STAGE5_PREFIXES = (
    "one_",
    "two_step_",
    "both_sides_",
    "distrib_",
    "mdist_",
    "frac_coeff",
    "dec_coeff",
)


@dataclass(frozen=True, slots=True)
class ElementaryTraceValidationReport:
    """Trace-shape report compatible with the certification report surface."""

    valid: bool
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    checked_steps: int
    strategy_key: str | None = None
    solver_results: tuple[VerificationResult, ...] = ()
    mode: str = "elementary"

    def raise_for_errors(self) -> None:
        if not self.valid:
            raise ValueError("; ".join(self.errors))


def verify_elementary_trace(problem: Problem) -> ElementaryTraceValidationReport:
    """Validate low-stage symbolic traces without forcing strategy-proof prose."""

    errors: list[str] = []
    warnings: list[str] = []
    steps = tuple(problem.steps)
    if not steps:
        return ElementaryTraceValidationReport(
            valid=False,
            errors=("trace must contain at least one step",),
            warnings=(),
            checked_steps=0,
        )

    for index, step in enumerate(steps):
        content = str(getattr(step, "content", "")).strip()
        if not content:
            errors.append(f"step {index}: content cannot be empty")
        for marker in _FORBIDDEN_MARKERS:
            if marker in content:
                errors.append(f"step {index}: forbidden marker {marker!r} in trace content")
        operation = getattr(step, "operation", None)
        if _is_stage5(problem) and (not isinstance(operation, str) or not operation.strip()):
            errors.append(f"step {index}: Stage 5 trace step requires an operation label")
        if _is_stage5(problem) and isinstance(operation, str):
            normalized = operation.strip()
            if normalized not in _STAGE5_ALLOWED_OPS:
                errors.append(f"step {index}: unsupported Stage 5 operation {normalized!r}")

    if _is_stage5(problem):
        operations = tuple(str(getattr(step, "operation", "")).strip() for step in steps)
        if _is_stage5_equation_problem(problem):
            if "result" not in operations:
                errors.append("Stage 5 equation trace must include a result step")
            if "check" not in operations and "check_symbolic" not in operations:
                errors.append("Stage 5 equation trace must include a check step")
        if problem.numeric_answer is None and problem.symbolic_answer is None:
            warnings.append("Stage 5 problem has no independent answer oracle metadata")

    return ElementaryTraceValidationReport(
        valid=not errors,
        errors=tuple(errors),
        warnings=tuple(warnings),
        checked_steps=len(steps),
    )


def is_elementary_certification_stage(stage: int | str) -> bool:
    text = str(stage)
    parent = text.split(".", 1)[0]
    return parent in {"0", "1", "2", "3", "4", "5"}


def _is_stage5(problem: Problem) -> bool:
    return str(problem.stage).split(".", 1)[0] == "5"


def _is_stage5_equation_problem(problem: Problem) -> bool:
    problem_type = problem.problem_type
    return problem_type.startswith(_EQUATION_STAGE5_PREFIXES)
