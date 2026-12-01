"""Typed trace steps and canonical Stage 5 operation labels."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from fractions import Fraction

from olympiad_data.traces.linear import LinearEquation


class TraceOp(str, Enum):
    """Canonical operation labels for high-SNR Stage 5 traces."""

    RESTATE = "restate"
    BIND = "bind"
    FORMULA = "formula"
    SUBSTITUTE = "substitute"
    NORMALIZE_SIGN = "normalize_sign"
    DISTRIBUTE_RULE = "distribute_rule"
    DISTRIBUTE_COMPUTE = "distribute_compute"
    MOVE_TERMS = "move_terms"
    COMBINE = "combine"
    ISOLATE = "isolate"
    MULTIPLY_RECIPROCAL = "multiply_reciprocal"
    SCALE_DECIMAL = "scale_decimal"
    SQUARE = "square"
    POWER = "power"
    MULTIPLY = "multiply"
    DIVIDE = "divide"
    ADD = "add"
    SUBTRACT = "subtract"
    COMPARE = "compare"
    CONSTRAINT = "constraint"
    SOLVE_CONSTRAINT = "solve_constraint"
    RESULT = "result"
    CHECK = "check"
    CHECK_SYMBOLIC = "check_symbolic"


@dataclass(frozen=True, slots=True)
class TraceStep:
    """One structured trace step.

    ``content`` is the training-facing line. ``equation`` and check fields are
    verifier-facing structure, so tests can assert semantics without parsing the
    prose surface.
    """

    op: str
    content: str
    equation: LinearEquation | None = None
    check_equation: LinearEquation | None = None
    candidate: Fraction | None = None
    justification: str | None = None

    def __post_init__(self) -> None:
        op = self.op.value if isinstance(self.op, TraceOp) else self.op
        if not isinstance(op, str) or not op.strip():
            raise ValueError("TraceStep op must be a non-empty string")
        if not self.content or not self.content.strip():
            raise ValueError("TraceStep content cannot be empty")
        object.__setattr__(self, "op", op)

        if self.candidate is not None and not isinstance(self.candidate, Fraction):
            object.__setattr__(self, "candidate", Fraction(self.candidate))

    @classmethod
    def from_equation(
        cls,
        op: TraceOp | str,
        equation: LinearEquation | str,
        *,
        content: str | None = None,
        justification: str | None = None,
    ) -> TraceStep:
        parsed = (
            LinearEquation.parse(equation)
            if isinstance(equation, str)
            else equation
        )
        return cls(
            op=op,
            content=content if content is not None else f"${parsed}$",
            equation=parsed,
            justification=justification,
        )

    @classmethod
    def check(
        cls,
        source_equation: LinearEquation | str,
        candidate: Fraction | int | str,
        *,
        content: str | None = None,
        justification: str | None = None,
    ) -> TraceStep:
        parsed = (
            LinearEquation.parse(source_equation)
            if isinstance(source_equation, str)
            else source_equation
        )
        value = Fraction(candidate)
        return cls(
            op=TraceOp.CHECK,
            content=content if content is not None else f"${parsed.variable}={value}$ checks",
            check_equation=parsed,
            candidate=value,
            justification=justification,
        )
