"""Stage 5 trace policy and small checked examples."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from olympiad_data.traces.dsl import TraceOp, TraceStep
from olympiad_data.traces.linear import LinearEquation, format_fraction


STAGE5_ALLOWED_OPS = frozenset(op.value for op in TraceOp)


@dataclass(frozen=True, slots=True)
class Stage5TracePolicy:
    """Policy checks that are independent from algebra solving."""

    allowed_ops: frozenset[str] = STAGE5_ALLOWED_OPS
    require_check_for_equations: bool = True

    def validate(self, steps: tuple[TraceStep, ...]) -> tuple[str, ...]:
        errors: list[str] = []
        if not steps:
            return ("trace must contain at least one step",)

        has_equation = False
        has_check = False
        for index, step in enumerate(steps):
            if step.op not in self.allowed_ops:
                errors.append(f"step {index}: unsupported operation label {step.op!r}")
            if step.equation is not None:
                has_equation = True
            if step.op in {TraceOp.CHECK.value, TraceOp.CHECK_SYMBOLIC.value}:
                has_check = True

        if self.require_check_for_equations and has_equation and not has_check:
            errors.append("equation trace must include a check or check_symbolic step")

        return tuple(errors)


STAGE5_TRACE_POLICY = Stage5TracePolicy()


def _signed_constant(value: int | Fraction) -> str:
    fraction = Fraction(value)
    sign = "+" if fraction >= 0 else "-"
    return f"{sign} {format_fraction(abs(fraction))}"


def make_ax_plus_b_trace(
    *,
    a: int | Fraction,
    b: int | Fraction,
    c: int | Fraction,
    variable: str = "x",
) -> tuple[TraceStep, ...]:
    """Build a high-SNR trace for ``a*x + b = c``.

    This helper is deliberately narrow: it creates examples for the first
    Stage 5 verifier slice, and it raises when the equation is not uniquely
    solvable.
    """

    a_value = Fraction(a)
    b_value = Fraction(b)
    c_value = Fraction(c)
    if a_value == 0:
        raise ValueError("a must be nonzero for a unique ax + b = c trace")

    solution = (c_value - b_value) / a_value
    ax_value = c_value - b_value
    source = LinearEquation.parse(
        f"{format_fraction(a_value)}{variable}{_signed_constant(b_value)} = {format_fraction(c_value)}",
        variable=variable,
    )

    return (
        TraceStep.from_equation(
            TraceOp.RESTATE,
            source,
            content=f"${format_fraction(a_value)}{variable} {_signed_constant(b_value)} = {format_fraction(c_value)}$",
        ),
        TraceStep.from_equation(
            TraceOp.MOVE_TERMS,
            f"{format_fraction(a_value)}{variable} = {format_fraction(c_value)} - {format_fraction(b_value)}",
            content=f"${format_fraction(a_value)}{variable} = {format_fraction(c_value)} - {format_fraction(b_value)}$",
        ),
        TraceStep.from_equation(
            TraceOp.COMBINE,
            f"{format_fraction(a_value)}{variable} = {format_fraction(ax_value)}",
            content=f"${format_fraction(a_value)}{variable} = {format_fraction(ax_value)}$",
        ),
        TraceStep.from_equation(
            TraceOp.ISOLATE,
            f"{variable} = {format_fraction(ax_value)}/{format_fraction(a_value)}",
            content=f"${variable} = {format_fraction(ax_value)} / {format_fraction(a_value)}$",
        ),
        TraceStep.from_equation(
            TraceOp.RESULT,
            f"{variable} = {format_fraction(solution)}",
            content=f"${variable} = {format_fraction(solution)}$",
        ),
        TraceStep.check(
            source,
            solution,
            content=(
                f"${format_fraction(a_value)}({format_fraction(solution)}) "
                f"{_signed_constant(b_value)} = {format_fraction(c_value)}$"
            ),
        ),
    )
