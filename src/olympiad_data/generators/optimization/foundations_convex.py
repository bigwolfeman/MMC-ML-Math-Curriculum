"""Stages 65-66 exact optimization-theory generators.

Notation contract (2026-07-25): every emitted surface -- question, trace body
and answer -- renders a minus with **U+2212**, never an ASCII hyphen. The fold
is applied once, centrally, in :func:`_problem`, so no individual draw routine
can drift from it: see :func:`_glyph`. Before this, all 12 stages emitted the
ASCII hyphen while the rest of the corpus (``trace_notation.py``, bands 37 and
58-84) emits U+2212, which makes the same number two different token sequences
for no mathematical reason.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_notation import MINUS, num as _num, paren as _paren, signed as _signed

__all__ = [
    "ObjectiveDomainGates65_1",
    "FiniteCandidateOptimization65_2",
    "QuadraticVertexOptimization65_3",
    "BoundaryInteriorOptimization65_4",
    "MonotonicityOptimization65_5",
    "OptimizationAssembly65_6",
    "ConvexSetMembership66_1",
    "ConvexFunctionGates66_2",
    "FirstOrderOptimality66_3",
    "SubgradientLite66_4",
    "ProjectionConvexSets66_5",
    "ConvexOptimizationAssembly66_6",
]


@dataclass(frozen=True, slots=True)
class _Case:
    problem_type: str
    question_templates: tuple[str, ...]
    steps: tuple[str, ...]
    answer: str


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    problem_types: tuple[str, ...]
    cases: Callable[[], dict[str, _Case]]


def _fmt(value: Fraction | int) -> str:
    value = value if isinstance(value, Fraction) else Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def _step(content: str, operation: str = "calc") -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _signed_term(value: int) -> str:
    """Format an addable integer term with its sign, or '' if zero."""
    if value > 0:
        return f"+{value}"
    if value < 0:
        return str(value)
    return ""


def _shift_expr(pole: int) -> str:
    """Format 'x-pole' with the correct sign, or bare 'x' if pole is 0."""
    if pole > 0:
        return f"x-{pole}"
    if pole < 0:
        return f"x+{-pole}"
    return "x"


def _vertex_sq_str(h: int, k: int) -> str:
    """Format '(x-h)^2+k', collapsing h=0 to plain x^2 and eliding k=0."""
    base = "x^2" if h == 0 else (f"(x-{h})^2" if h > 0 else f"(x+{-h})^2")
    return base + _signed_term(k)


def _bilinear_str(a: int, b: int) -> str:
    """Format 'a x + b y' with correct signs (a is the leading coefficient)."""
    parts = ["x" if a == 1 else "-x" if a == -1 else f"{a}x"]
    if b == 1:
        parts.append("+y")
    elif b == -1:
        parts.append("-y")
    elif b > 0:
        parts.append(f"+{b}y")
    else:
        parts.append(f"{b}y")
    return "".join(parts)


def _fmt_set(values) -> str:
    return "{" + ",".join(str(v) for v in values) + "}"


def _extreme(values: dict, mode: str):
    """Return (best_value, sorted winners) for a dict of x -> value."""
    best = max(values.values()) if mode == "max" else min(values.values())
    winners = sorted(x for x, v in values.items() if v == best)
    return best, winners


def _grp(value) -> str:
    """Parenthesise a substituted value when a bare render would misbind.

    Two cases: a negative fuses with the preceding operator (``+-3``), and a
    fraction binds wrongly under an exponent -- ``1/2^2`` reads as 1/4, which
    is a different number from ``(1/2)^2``.
    """
    rendered = _num(value)
    return f"({rendered})" if rendered.startswith(MINUS) or "/" in rendered else rendered


def _quad_eval_lines(a, b, c, x) -> tuple[str, ...]:
    """Evaluate f(x)=a x^2+b x+c at `x`, one transformation per line.

    The pre-2026-07-25 traces fused the whole evaluation into two lines
    (``f(3)=2(9)-36+23`` then ``f(3)=5``): the 9 and the 36 arrived already
    computed, and the final sum collapsed three terms at once. Here each of
    the four lines does exactly one thing: substitute, evaluate the powers and
    products, apply the leading coefficient, sum.
    """
    a, b, c, x = (Fraction(v) for v in (a, b, c, x))
    label = f"f({_num(x)})"
    sq, bx = x * x, b * x
    ax2 = a * sq
    return (
        f"{label}={_num(a)}·{_grp(x)}^2{_signed(b)}·{_grp(x)}{_signed(c)}",
        f"{label}={_num(a)}·{_grp(sq)}{_signed(bx)}{_signed(c)}",
        f"{label}={_num(ax2)}{_signed(bx)}{_signed(c)}",
        f"{label}={_num(ax2 + bx + c)}",
    )


def _vertex_form_eval_lines(h: int, k: int, x) -> tuple[str, ...]:
    """Evaluate f(x)=(x-h)^2+k at `x`, one transformation per line."""
    x = Fraction(x)
    label = f"f({_num(x)})"
    d = x - h
    return (
        f"{label}=({_num(x)}{_signed(-h)})^2{_signed(k)}",
        f"{label}={_grp(d)}^2{_signed(k)}",
        f"{label}={_num(d * d)}{_signed(k)}",
        f"{label}={_num(d * d + k)}",
    )


def _affine_eval_lines(m: int, c: int, x) -> tuple[str, ...]:
    """Evaluate f(x)=m x+c at `x`, one transformation per line."""
    x = Fraction(x)
    label = f"f({_num(x)})"
    if c == 0:  # `+0` is noise and the third line would repeat the second
        return (f"{label}={_num(m)}·{_grp(x)}", f"{label}={_num(m * x)}")
    return (
        f"{label}={_num(m)}·{_grp(x)}{_signed(c)}",
        f"{label}={_num(m * x)}{_signed(c)}",
        f"{label}={_num(m * x + c)}",
    )


def _vertex_lines(a: int, b: int) -> tuple[str, ...]:
    """Derive x_v=-b/(2a) from the drawn a and b, showing the reduction.

    The old trace jumped straight to ``x_v=-b/(2a)=2/4=1/2``: the ``2/4`` was
    a hand-written constant, not a substitution of the drawn b and a, so the
    only derivable content was the reduction. Both halves are shown now.
    """
    top, bottom = -b, 2 * a
    # The second line PERFORMS the division, so it spells it with the division
    # operator; the first line quotes the formula, where the fraction bar is
    # notation. Keeping the two apart is what makes it visible that -b and 2a
    # were substituted rather than written down already divided.
    return (
        f"x_v=-b/(2a)={MINUS}{_paren(b)}/(2·{_paren(a)})",
        f"x_v={_num(top)}÷{_paren(bottom)}={_num(Fraction(top, bottom))}",
    )


# Every ASCII '-' this module emits is a minus sign or a negation, with exactly
# one exception: the ASCII arrow '->'. Folding on "hyphen not followed by '>'"
# is therefore complete AND safe, and being a single central rule it cannot
# drift the way 12 stages' worth of hand-written f-strings did.
_ASCII_MINUS_NOT_ARROW = re.compile(r"-(?!>)")


def _glyph(text: str) -> str:
    """Fold every emitted ASCII minus onto U+2212 (leaving the '->' arrow)."""
    return _ASCII_MINUS_NOT_ARROW.sub(MINUS, text)


def _problem(*, spec: _Spec, case: _Case, rng: random.Random) -> Problem:
    answer = _glyph(case.answer)
    return Problem(
        question_template=_glyph(rng.choice(case.question_templates)),
        steps=tuple(_step(_glyph(step)) for step in case.steps),
        answer=answer,
        stage=spec.stage,
        domain=Domain.ALGEBRA,
        problem_type=case.problem_type,
        difficulty=1.0,
        spin_slots={},
        numeric_answer=None,
        symbolic_answer=answer,
    )


class _OptimizationBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> list[str]:
        return list(self._spec.problem_types)

    def generate_reasoning(self, problem_data):
        return ()

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        cases = self._spec.cases()
        if selected not in cases:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        return _problem(spec=self._spec, case=cases[selected], rng=rng)


def _objective_domain_cases() -> dict[str, _Case]:
    values = {0: Fraction(-1, 2), 1: Fraction(-1), 3: Fraction(1)}
    root_values = {0: Fraction(1), 4: Fraction(3)}
    return {
        "reciprocal_min_gate": _Case(
            problem_type="reciprocal_min_gate",
            question_templates=(
                "Find the minimum of $f(x)=1/(x-2)$ over $D={0,1,3}$.",
                "Optimize $1/(x-2)$ on the finite domain ${0,1,3}$: give the minimum.",
                "For $D={0,1,3}$, compute $\\min 1/(x-2)$.",
            ),
            steps=(
                "obj=f(x)=1/(x-2)",
                "D={0,1,3}",
                "gate:x!=2",
                f"f(0)={_fmt(values[0])}",
                f"f(1)={_fmt(values[1])}",
                f"f(3)={_fmt(values[3])}",
                f"min={_fmt(values[1])} at x=1",
            ),
            answer="-1 at x=1",
        ),
        "reciprocal_empty_gate": _Case(
            problem_type="reciprocal_empty_gate",
            question_templates=(
                "Find feasible minimizers of $f(x)=1/(x-2)$ over $D={2}$.",
                "For $D={2}$, optimize $1/(x-2)$ if feasible.",
                "Check the domain gate for $f(x)=1/(x-2)$ on ${2}$.",
            ),
            steps=("obj=f(x)=1/(x-2)", "D={2}", "gate:x!=2", "C={}", "opt=none"),
            answer="no feasible x",
        ),
        "root_domain_singleton_min": _Case(
            problem_type="root_domain_singleton_min",
            question_templates=(
                "Find the minimum of $f(x)=\\sqrt{x}+1$ over $D={-1,0,4}$.",
                "Apply the root gate and minimize $\\sqrt{x}+1$ on ${-1,0,4}$.",
                "For $D={-1,0,4}$, compute the feasible minimum of $\\sqrt{x}+1$.",
            ),
            steps=(
                "obj=f(x)=sqrt(x)+1",
                "D={-1,0,4}",
                "gate:x>=0",
                "C={0,4}",
                f"f(0)={_fmt(root_values[0])}",
                f"f(4)={_fmt(root_values[4])}",
                f"min={_fmt(root_values[0])} at x=0",
            ),
            answer="1 at x=0",
        ),
        "open_endpoint_sup": _Case(
            problem_type="open_endpoint_sup",
            question_templates=(
                "Maximize $f(x)=x$ over $D=(0,3)$.",
                "For the open interval $(0,3)$, find the maximum of $x$ if attained.",
                "Compute the optimal status of $f(x)=x$ on $(0,3)$.",
            ),
            steps=("obj=f(x)=x", "D=(0,3)", "gate:0<x<3", "sup=3", "max=none"),
            answer="sup 3, no max",
        ),
    }


def _finite_candidate_cases() -> dict[str, _Case]:
    rational_values = {Fraction(-1, 2): Fraction(-1), Fraction(1, 2): Fraction(1), Fraction(3, 2): Fraction(3)}
    return {
        "finite_quadratic_max": _Case(
            problem_type="finite_quadratic_max",
            question_templates=(
                "Maximize $f(x)=x^2-6x$ over $x\\in{-2,0,3,5}$.",
                "Over ${-2,0,3,5}$, find the maximum of $x^2-6x$.",
                "Enumerate $f(x)=x^2-6x$ on ${-2,0,3,5}$ and return the max.",
            ),
            steps=("D={-2,0,3,5}", "f(-2)=16", "f(0)=0", "f(3)=-9", "f(5)=-5", "max=16 at x=-2"),
            answer="16 at x=-2",
        ),
        "finite_tie_argmax": _Case(
            problem_type="finite_tie_argmax",
            question_templates=(
                "Maximize $f(x)=x^2$ over $x\\in{-2,0,2}$.",
                "Find all maximizers of $x^2$ on ${-2,0,2}$.",
                "Over ${-2,0,2}$, compute $\\arg\\max x^2$.",
            ),
            steps=("D={-2,0,2}", "f(-2)=4", "f(0)=0", "f(2)=4", "max=4", "argmax={-2,2}"),
            answer="4 at x=-2,2",
        ),
        "finite_rational_min": _Case(
            problem_type="finite_rational_min",
            question_templates=(
                "Minimize $f(x)=2x$ over $x\\in{-1/2,1/2,3/2}$.",
                "Over ${-1/2,1/2,3/2}$, find the minimum of $2x$.",
                "Enumerate $2x$ on ${-1/2,1/2,3/2}$ and return the min.",
            ),
            steps=(
                "D={-1/2,1/2,3/2}",
                f"f(-1/2)={_fmt(rational_values[Fraction(-1, 2)])}",
                f"f(1/2)={_fmt(rational_values[Fraction(1, 2)])}",
                f"f(3/2)={_fmt(rational_values[Fraction(3, 2)])}",
                "min=-1 at x=-1/2",
            ),
            answer="-1 at x=-1/2",
        ),
        "finite_negative_max": _Case(
            problem_type="finite_negative_max",
            question_templates=(
                "Maximize $f(x)=-x^2-1$ over $x\\in{-2,-1,0}$.",
                "Find the largest value of $-x^2-1$ on ${-2,-1,0}$.",
                "Over ${-2,-1,0}$, compute $\\max(-x^2-1)$.",
            ),
            steps=("D={-2,-1,0}", "f(-2)=-5", "f(-1)=-2", "f(0)=-1", "max=-1 at x=0"),
            answer="-1 at x=0",
        ),
    }


def _quadratic_vertex_cases() -> dict[str, _Case]:
    xv = Fraction(12, 4)
    down_xv = Fraction(4, 2)
    frac_xv = Fraction(1, 2)
    return {
        "quadratic_vertex_min": _Case(
            problem_type="quadratic_vertex_min",
            question_templates=(
                "Find the minimum of $f(x)=2x^2-12x+23$.",
                "Compute the vertex minimum of $2x^2-12x+23$.",
                "For $f(x)=2x^2-12x+23$, return the minimum value and point.",
            ),
            steps=(
                "f(x)=2x^2-12x+23",
                "a=2>0",
                f"x_v=-b/(2a)=12/4={_fmt(xv)}",
                "f(3)=2(9)-36+23",
                "f(3)=5",
                "min=5 at x=3",
            ),
            answer="5 at x=3",
        ),
        "quadratic_vertex_max": _Case(
            problem_type="quadratic_vertex_max",
            question_templates=(
                "Find the maximum of $f(x)=-x^2+4x+1$.",
                "Compute the vertex maximum of $-x^2+4x+1$.",
                "For $f(x)=-x^2+4x+1$, return the maximum value and point.",
            ),
            steps=(
                "f(x)=-x^2+4x+1",
                "a=-1<0",
                f"x_v=-b/(2a)=-4/-2={_fmt(down_xv)}",
                "f(2)=-4+8+1",
                "f(2)=5",
                "max=5 at x=2",
            ),
            answer="5 at x=2",
        ),
        "quadratic_vertex_interval_endpoint": _Case(
            problem_type="quadratic_vertex_interval_endpoint",
            question_templates=(
                "Minimize $f(x)=(x-4)^2+1$ on $[0,2]$.",
                "Find the constrained minimum of $(x-4)^2+1$ over $[0,2]$.",
                "For $[0,2]$, compute $\\min ((x-4)^2+1)$.",
            ),
            steps=(
                "f(x)=(x-4)^2+1",
                "x_v=4",
                "4 notin [0,2]",
                "C={0,2}",
                "f(0)=17",
                "f(2)=5",
                "min=5 at x=2",
            ),
            answer="5 at x=2",
        ),
        "quadratic_gate_linear": _Case(
            problem_type="quadratic_gate_linear",
            question_templates=(
                "Minimize $f(x)=3x+1$ on $[-1,2]$.",
                "With $a=0$, optimize $3x+1$ over $[-1,2]$.",
                "Find the minimum of the linear quadratic-degenerate case $3x+1$ on $[-1,2]$.",
            ),
            steps=("f(x)=3x+1", "a=0", "f'(x)=3>0", "C={-1}", "f(-1)=-2", "min=-2 at x=-1"),
            answer="-2 at x=-1",
        ),
        "quadratic_fraction_vertex": _Case(
            problem_type="quadratic_fraction_vertex",
            question_templates=(
                "Find the minimum of $f(x)=2x^2-2x+1$.",
                "Compute the vertex of $2x^2-2x+1$ and give the minimum.",
                "For $f(x)=2x^2-2x+1$, return the exact vertex optimum.",
            ),
            steps=(
                "f(x)=2x^2-2x+1",
                "a=2>0",
                f"x_v=-b/(2a)=2/4={_fmt(frac_xv)}",
                "f(1/2)=2(1/4)-1+1",
                "f(1/2)=1/2",
                "min=1/2 at x=1/2",
            ),
            answer="1/2 at x=1/2",
        ),
    }


def _boundary_interior_cases() -> dict[str, _Case]:
    return {
        "cubic_boundary_interior_min": _Case(
            problem_type="cubic_boundary_interior_min",
            question_templates=(
                "Minimize $f(x)=x^3-3x$ on $[-2,3]$.",
                "Find the minimum of $x^3-3x$ over $[-2,3]$.",
                "Compute the boundary and stationary candidates for $x^3-3x$ on $[-2,3]$.",
            ),
            steps=(
                "D=[-2,3]",
                "f'(x)=3x^2-3",
                "f'(x)=0 -> x=-1,1",
                "C={-2,-1,1,3}",
                "f(-2)=-2",
                "f(-1)=2",
                "f(1)=-2",
                "f(3)=18",
                "min=-2 at x=-2,1",
            ),
            answer="-2 at x=-2,1",
        ),
        "open_interval_interior_max": _Case(
            problem_type="open_interval_interior_max",
            question_templates=(
                "Maximize $f(x)=-(x-1)^2$ on $(0,2)$.",
                "Find the maximum of $-(x-1)^2$ over the open interval $(0,2)$.",
                "For $(0,2)$, compute the interior optimum of $-(x-1)^2$.",
            ),
            steps=("D=(0,2)", "f'(x)=-2(x-1)", "f'(x)=0 -> x=1", "C={1}", "f(1)=0", "max=0 at x=1"),
            answer="0 at x=1",
        ),
        "no_critical_endpoint_min": _Case(
            problem_type="no_critical_endpoint_min",
            question_templates=(
                "Minimize $f(x)=x^2+2x$ on $[1,3]$.",
                "Find the constrained minimum of $x^2+2x$ over $[1,3]$.",
                "Compare the valid candidates for $x^2+2x$ on $[1,3]$.",
            ),
            steps=("D=[1,3]", "f'(x)=2x+2", "f'(x)=0 -> x=-1", "-1 notin D", "C={1,3}", "f(1)=3", "f(3)=15", "min=3 at x=1"),
            answer="3 at x=1",
        ),
        "repeated_critical_max": _Case(
            problem_type="repeated_critical_max",
            question_templates=(
                "Maximize $f(x)=-(x-1)^4$ on $[0,2]$.",
                "Find the maximum of $-(x-1)^4$ over $[0,2]$.",
                "Use boundary and critical candidates for $-(x-1)^4$ on $[0,2]$.",
            ),
            steps=("D=[0,2]", "f'(x)=-4(x-1)^3", "f'(x)=0 -> x=1", "C={0,1,2}", "f(0)=-1", "f(1)=0", "f(2)=-1", "max=0 at x=1"),
            answer="0 at x=1",
        ),
    }


def _monotonicity_cases() -> dict[str, _Case]:
    return {
        "increasing_endpoint_max": _Case(
            problem_type="increasing_endpoint_max",
            question_templates=(
                "Maximize $f(x)=4x-7$ on $[-3,5]$.",
                "Use monotonicity to find the maximum of $4x-7$ on $[-3,5]$.",
                "For $[-3,5]$, compute $\\max(4x-7)$.",
            ),
            steps=("D=[-3,5]", "f'(x)=4>0", "inc:D", "max at x=5", "f(5)=13"),
            answer="13 at x=5",
        ),
        "decreasing_endpoint_max": _Case(
            problem_type="decreasing_endpoint_max",
            question_templates=(
                "Maximize $f(x)=-2x+5$ on $[-1,4]$.",
                "Use monotonicity to find the maximum of $-2x+5$ on $[-1,4]$.",
                "For $[-1,4]$, compute $\\max(-2x+5)$.",
            ),
            steps=("D=[-1,4]", "f'(x)=-2<0", "dec:D", "max at x=-1", "f(-1)=7"),
            answer="7 at x=-1",
        ),
        "constant_all_min": _Case(
            problem_type="constant_all_min",
            question_templates=(
                "Minimize $f(x)=6$ on $[-2,2]$.",
                "Find all minimizers of the constant function $6$ on $[-2,2]$.",
                "For $D=[-2,2]$, compute the minimum of $f(x)=6$.",
            ),
            steps=("D=[-2,2]", "f'(x)=0", "const:D", "min=6", "argmin=[-2,2]"),
            answer="6 at every x in [-2,2]",
        ),
        "open_endpoint_sup_monotone": _Case(
            problem_type="open_endpoint_sup_monotone",
            question_templates=(
                "Maximize $f(x)=x$ on $(0,5)$.",
                "Use monotonicity to decide whether $x$ has a maximum on $(0,5)$.",
                "For $D=(0,5)$, compute the optimal status of $f(x)=x$.",
            ),
            steps=("D=(0,5)", "f'(x)=1>0", "inc:D", "sup=5", "max=none"),
            answer="sup 5, no max",
        ),
    }


def _optimization_assembly_cases() -> dict[str, _Case]:
    values = {1: Fraction(3), 2: Fraction(5), 4: Fraction(33, 2)}
    return {
        "assembly_finite_gate_min": _Case(
            problem_type="assembly_finite_gate_min",
            question_templates=(
                "Minimize $f(x)=x^2+2/x$ over $x\\in{1,2,4}$.",
                "Apply the denominator gate and optimize $x^2+2/x$ on ${1,2,4}$.",
                "For $D={1,2,4}$, compute the exact minimum of $x^2+2/x$.",
            ),
            steps=(
                "obj=f(x)=x^2+2/x",
                "D={1,2,4}",
                "gate:x!=0",
                "C={1,2,4}",
                f"f(1)={_fmt(values[1])}",
                f"f(2)={_fmt(values[2])}",
                f"f(4)={_fmt(values[4])}",
                "min=3 at x=1",
            ),
            answer="3 at x=1",
        ),
        "assembly_domain_filter_min": _Case(
            problem_type="assembly_domain_filter_min",
            question_templates=(
                "Minimize $f(x)=x^2+1/(x-1)$ over $x\\in{0,1,2}$.",
                "Filter the domain and optimize $x^2+1/(x-1)$ on ${0,1,2}$.",
                "For $D={0,1,2}$, compute the feasible minimum of $x^2+1/(x-1)$.",
            ),
            steps=("obj=f(x)=x^2+1/(x-1)", "D={0,1,2}", "gate:x!=1", "C={0,2}", "f(0)=-1", "f(2)=5", "min=-1 at x=0"),
            answer="-1 at x=0",
        ),
        "assembly_infeasible_gate": _Case(
            problem_type="assembly_infeasible_gate",
            question_templates=(
                "Minimize $f(x)=1/(x-2)$ over $x\\in{2}$.",
                "Check feasibility before optimizing $1/(x-2)$ on ${2}$.",
                "For $D={2}$, decide the optimization status of $1/(x-2)$.",
            ),
            steps=("obj=f(x)=1/(x-2)", "D={2}", "gate:x!=2", "C={}", "opt=none"),
            answer="no feasible x",
        ),
        "assembly_endpoint_stationary_max": _Case(
            problem_type="assembly_endpoint_stationary_max",
            question_templates=(
                "Maximize $f(x)=-x^2+4x$ on $[0,3]$.",
                "Assemble boundary and stationary candidates for $-x^2+4x$ on $[0,3]$.",
                "For $D=[0,3]$, compute the maximum of $-x^2+4x$.",
            ),
            steps=("obj=f(x)=-x^2+4x", "D=[0,3]", "f'(x)=-2x+4", "f'(x)=0 -> x=2", "C={0,2,3}", "f(0)=0", "f(2)=4", "f(3)=3", "max=4 at x=2"),
            answer="4 at x=2",
        ),
    }


def _convex_set_cases() -> dict[str, _Case]:
    return {
        "box_membership_in": _Case(
            problem_type="box_membership_in",
            question_templates=(
                "Check if $z=(3,2)$ is in the box $1\\le x\\le4$, $-1\\le y\\le2$.",
                "For $D=[1,4]\\times[-1,2]$, test membership of $z=(3,2)$.",
                "Decide whether $(3,2)$ lies in $[1,4]\\times[-1,2]$.",
            ),
            steps=("D=[1,4]x[-1,2]", "z=(3,2)", "1<=3<=4", "-1<=2<=2", "z in D"),
            answer="in D",
        ),
        "box_membership_out": _Case(
            problem_type="box_membership_out",
            question_templates=(
                "Check if $z=(5,0)$ is in the box $1\\le x\\le4$, $-1\\le y\\le2$.",
                "For $D=[1,4]\\times[-1,2]$, test membership of $z=(5,0)$.",
                "Decide whether $(5,0)$ lies in $[1,4]\\times[-1,2]$.",
            ),
            steps=("D=[1,4]x[-1,2]", "z=(5,0)", "1<=5<=4 false", "-1<=0<=2", "z notin D"),
            answer="not in D",
        ),
        "halfspace_membership_in": _Case(
            problem_type="halfspace_membership_in",
            question_templates=(
                "Check if $z=(1,2)$ is in the halfspace $2x+y\\le5$.",
                "For $D={z:2x+y\\le5}$, test $z=(1,2)$.",
                "Decide membership of $(1,2)$ in $2x+y\\le5$.",
            ),
            steps=("D={z:2x+y<=5}", "z=(1,2)", "2(1)+2=4", "4<=5", "z in D"),
            answer="in D",
        ),
        "segment_convex_combo": _Case(
            problem_type="segment_convex_combo",
            question_templates=(
                "Check whether $z=(1,1/2)$ lies on the segment from $(0,0)$ to $(4,2)$.",
                "For $x=(0,0)$, $y=(4,2)$, decide if $z=(1,1/2)$ is a convex combination.",
                "Test segment membership of $(1,1/2)$ between $(0,0)$ and $(4,2)$.",
            ),
            steps=("x=(0,0)", "y=(4,2)", "t=3/4", "z=t x+(1-t)y", "z=3/4(0,0)+1/4(4,2)", "z=(1,1/2)", "z in [x,y]"),
            answer="in segment",
        ),
    }


def _convex_function_cases() -> dict[str, _Case]:
    return {
        "quadratic_convex_second_derivative": _Case(
            problem_type="quadratic_convex_second_derivative",
            question_templates=(
                "Classify $f(x)=3x^2-6x+1$ as convex or not.",
                "Use $f''$ to decide convexity of $3x^2-6x+1$.",
                "Is $f(x)=3x^2-6x+1$ convex?",
            ),
            steps=("f''(x)=6", "6>=0", "convex"),
            answer="convex",
        ),
        "affine_convex_gate": _Case(
            problem_type="affine_convex_gate",
            question_templates=(
                "Classify $f(x)=5x-2$ as convex or not.",
                "Use $f''$ to decide convexity of $5x-2$.",
                "Is the affine function $5x-2$ convex?",
            ),
            steps=("f''(x)=0", "0>=0", "convex"),
            answer="convex",
        ),
        "concave_quadratic_not_convex": _Case(
            problem_type="concave_quadratic_not_convex",
            question_templates=(
                "Classify $f(x)=-2x^2+x$ as convex or not.",
                "Use $f''$ to decide convexity of $-2x^2+x$.",
                "Is $f(x)=-2x^2+x$ convex?",
            ),
            steps=("f''(x)=-4", "-4<0", "not convex"),
            answer="not convex",
        ),
        "diagonal_hessian_convex": _Case(
            problem_type="diagonal_hessian_convex",
            question_templates=(
                "Classify $f(x,y)=x^2+3y^2$ as convex or not.",
                "Use the Hessian to decide convexity of $x^2+3y^2$.",
                "Is $f(x,y)=x^2+3y^2$ convex?",
            ),
            steps=("H=diag(2,6)", "lambda(H)={2,6}", "lambda_min=2>=0", "convex"),
            answer="convex",
        ),
    }


def _first_order_cases() -> dict[str, _Case]:
    return {
        "stationary_global_min": _Case(
            problem_type="stationary_global_min",
            question_templates=(
                "Minimize $f(x)=(x-3)^2+2$ using first-order optimality.",
                "Find the global minimum of the convex function $(x-3)^2+2$.",
                "Use stationarity to optimize $f(x)=(x-3)^2+2$.",
            ),
            steps=("f(x)=(x-3)^2+2", "f''(x)=2>=0", "f'(x)=2x-6", "f'(x)=0 -> x=3", "f(3)=2", "min=2 at x=3"),
            answer="2 at x=3",
        ),
        "boundary_no_stationary_min": _Case(
            problem_type="boundary_no_stationary_min",
            question_templates=(
                "Minimize $f(x)=x^2$ on $[2,5]$ using first-order gates.",
                "For convex $x^2$ on $[2,5]$, find the global minimum.",
                "Use stationarity and boundary gates for $f(x)=x^2$ on $[2,5]$.",
            ),
            steps=("D=[2,5]", "f''(x)=2>=0", "f'(x)=2x", "f'(x)=0 -> x=0", "0 notin D", "x*=2", "f(2)=4", "min=4 at x=2"),
            answer="4 at x=2",
        ),
        "flat_global_min": _Case(
            problem_type="flat_global_min",
            question_templates=(
                "Minimize $f(x)=4$ on $R$ using first-order optimality.",
                "Find all global minimizers of the convex function $4$.",
                "Use the stationarity gate for the constant function $f(x)=4$.",
            ),
            steps=("f(x)=4", "f''(x)=0>=0", "f'(x)=0", "grad=0 on R", "argmin=R", "min=4 at every x"),
            answer="4 at every x",
        ),
        "fraction_stationary_global_min": _Case(
            problem_type="fraction_stationary_global_min",
            question_templates=(
                "Minimize $f(x)=2x^2-2x+1$ using first-order optimality.",
                "Find the convex stationary optimum of $2x^2-2x+1$.",
                "Use $f'(x)=0$ to optimize $2x^2-2x+1$ exactly.",
            ),
            steps=("f(x)=2x^2-2x+1", "f''(x)=4>=0", "f'(x)=4x-2", "f'(x)=0 -> x=1/2", "f(1/2)=1/2", "min=1/2 at x=1/2"),
            answer="1/2 at x=1/2",
        ),
    }


def _subgradient_cases() -> dict[str, _Case]:
    return {
        "absolute_zero_subgradient": _Case(
            problem_type="absolute_zero_subgradient",
            question_templates=(
                "Minimize $f(x)=|x|$ using the subgradient at $0$.",
                "Use a subgradient gate to optimize $|x|$.",
                "Find the global minimum of $|x|$ with a subgradient certificate.",
            ),
            steps=("f(x)=|x|", "partial f(0)=[-1,1]", "0 in [-1,1]", "min=0 at x=0"),
            answer="0 at x=0",
        ),
        "absolute_shift_subgradient": _Case(
            problem_type="absolute_shift_subgradient",
            question_templates=(
                "Minimize $f(x)=|x-3|+2$ using subgradients.",
                "Use a subgradient gate to optimize $|x-3|+2$.",
                "Find the global minimum of $|x-3|+2$ exactly.",
            ),
            steps=("f(x)=|x-3|+2", "partial f(3)=[-1,1]", "0 in [-1,1]", "f(3)=2", "min=2 at x=3"),
            answer="2 at x=3",
        ),
        "hinge_flat_subgradient": _Case(
            problem_type="hinge_flat_subgradient",
            question_templates=(
                "Minimize $f(x)=\\max(0,1-x)$ using subgradients.",
                "Use a subgradient gate to find the minimum of the hinge $\\max(0,1-x)$.",
                "Find the exact minimizer set for $\\max(0,1-x)$.",
            ),
            steps=("f(x)=max(0,1-x)", "x>=1 -> f(x)=0", "partial f(2)={0}", "0 in {0}", "min=0", "argmin=[1,infty)"),
            answer="0 at x>=1",
        ),
        "max_affine_subgradient": _Case(
            problem_type="max_affine_subgradient",
            question_templates=(
                "Minimize $f(x)=\\max(x,-x+2)$ using subgradients.",
                "Use the max-affine subgradient gate for $\\max(x,-x+2)$.",
                "Find the global minimum of $\\max(x,-x+2)$ exactly.",
            ),
            steps=("f(x)=max(x,-x+2)", "x=-x+2 -> x=1", "partial f(1)=conv{-1,1}", "partial f(1)=[-1,1]", "0 in [-1,1]", "f(1)=1", "min=1 at x=1"),
            answer="1 at x=1",
        ),
    }


def _projection_cases() -> dict[str, _Case]:
    return {
        "interval_projection_left": _Case(
            problem_type="interval_projection_left",
            question_templates=(
                "Project $z=-3$ onto the interval $[0,5]$.",
                "Find $\\Pi_{[0,5]}(-3)$.",
                "Compute the Euclidean projection of $-3$ onto $[0,5]$.",
            ),
            steps=("D=[0,5]", "z=-3", "clamp(-3,0,5)=0", "Pi_D(z)=0"),
            answer="0",
        ),
        "box_projection": _Case(
            problem_type="box_projection",
            question_templates=(
                "Project $z=(4,-2)$ onto the box $[0,3]\\times[-1,2]$.",
                "Find $\\Pi_D(4,-2)$ for $D=[0,3]\\times[-1,2]$.",
                "Compute the box projection of $(4,-2)$ onto $[0,3]\\times[-1,2]$.",
            ),
            steps=("D=[0,3]x[-1,2]", "z=(4,-2)", "clamp(4,0,3)=3", "clamp(-2,-1,2)=-1", "Pi_D(z)=(3,-1)"),
            answer="(3,-1)",
        ),
        "line_projection": _Case(
            problem_type="line_projection",
            question_templates=(
                "Project $z=(2,3)$ onto the line $x=y$.",
                "Find the Euclidean projection of $(2,3)$ onto $x=y$.",
                "Compute $\\Pi_{x=y}(2,3)$ exactly.",
            ),
            steps=("D={x=y}", "z=(2,3)", "t=(2+3)/2=5/2", "p=(t,t)", "p=(5/2,5/2)", "z-p=(-1/2,1/2)", "(z-p).(1,1)=0"),
            answer="(5/2,5/2)",
        ),
        "hyperplane_projection": _Case(
            problem_type="hyperplane_projection",
            question_templates=(
                "Project $z=(3,1)$ onto the hyperplane $x+y=2$.",
                "Find $\\Pi_D(3,1)$ for $D={x+y=2}$.",
                "Compute the affine hyperplane projection of $(3,1)$ onto $x+y=2$.",
            ),
            steps=("D={x+y=2}", "z=(3,1)", "a=(1,1)", "az-b=3+1-2=2", "aa=2", "p=z-(2/2)a", "p=(2,0)", "p in D"),
            answer="(2,0)",
        ),
    }


def _convex_assembly_cases() -> dict[str, _Case]:
    return {
        "assembly_convex_stationary": _Case(
            problem_type="assembly_convex_stationary",
            question_templates=(
                "Minimize $f(x)=x^2-4x+7$ over $R$.",
                "Use convexity and stationarity to optimize $x^2-4x+7$.",
                "Find the global minimum of the convex quadratic $x^2-4x+7$.",
            ),
            steps=("obj=f(x)=x^2-4x+7", "D=R", "f''(x)=2>=0", "f'(x)=2x-4", "f'(x)=0 -> x=2", "f(2)=3", "min=3 at x=2"),
            answer="3 at x=2",
        ),
        "assembly_convex_boundary": _Case(
            problem_type="assembly_convex_boundary",
            question_templates=(
                "Minimize $f(x)=x^2$ on $[1,4]$.",
                "Use convexity and projection to optimize $x^2$ over $[1,4]$.",
                "Find the constrained convex minimum of $x^2$ on $[1,4]$.",
            ),
            steps=("obj=f(x)=x^2", "D=[1,4]", "f''(x)=2>=0", "f'(x)=2x", "f'(x)=0 -> x=0", "Pi_D(0)=1", "f(1)=1", "min=1 at x=1"),
            answer="1 at x=1",
        ),
        "assembly_abs_subgradient": _Case(
            problem_type="assembly_abs_subgradient",
            question_templates=(
                "Minimize $f(x)=|x-2|$ on $[0,5]$.",
                "Use convexity and subgradients to optimize $|x-2|$ over $[0,5]$.",
                "Find the constrained convex minimum of $|x-2|$ on $[0,5]$.",
            ),
            steps=("obj=f(x)=|x-2|", "D=[0,5]", "convex", "partial f(2)=[-1,1]", "0 in [-1,1]", "2 in D", "f(2)=0", "min=0 at x=2"),
            answer="0 at x=2",
        ),
        "assembly_empty_convex_domain": _Case(
            problem_type="assembly_empty_convex_domain",
            question_templates=(
                "Minimize $f(x)=x^2$ over $D={x:x\\ge1,x\\le0}$.",
                "Check feasibility before optimizing $x^2$ on $x\\ge1,x\\le0$.",
                "For $D={x:x\\ge1,x\\le0}$, decide the convex optimization status.",
            ),
            steps=("obj=f(x)=x^2", "D={x:x>=1,x<=0}", "gate:x>=1", "gate:x<=0", "C={}", "opt=none"),
            answer="no feasible x",
        ),
    }


@GeneratorRegistry.register("objective_domain_gates_65_1")
class ObjectiveDomainGates65_1(_OptimizationBase):
    _spec = _Spec("65.1", tuple(_objective_domain_cases()), _objective_domain_cases)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        # _objective_domain_cases() returned 4 FULLY hardcoded instances (only
        # question phrasing varied). Rebuilt below so every call draws a fresh
        # pole/domain/shift instead of the single canned constant per type.
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "reciprocal_min_gate": self._draw_reciprocal_min_gate,
            "reciprocal_empty_gate": self._draw_reciprocal_empty_gate,
            "root_domain_singleton_min": self._draw_root_domain_singleton_min,
            "open_endpoint_sup": self._draw_open_endpoint_sup,
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        case = draws[selected](rng)
        return _problem(spec=self._spec, case=case, rng=rng)

    @staticmethod
    def _draw_reciprocal_min_gate(rng: random.Random) -> _Case:
        while True:
            p = rng.randint(-4, 4)
            domain_set: set[int] = set()
            while len(domain_set) < 3:
                v = rng.randint(p - 5, p + 5)
                if v != p:
                    domain_set.add(v)
            domain = sorted(domain_set)
            values = {x: Fraction(1, x - p) for x in domain}
            best, winners = _extreme(values, "min")
            if len(winners) == 1:
                break
        x_star = winners[0]
        fexpr = f"1/({_shift_expr(p)})"
        return _Case(
            problem_type="reciprocal_min_gate",
            question_templates=(
                f"Find the minimum of $f(x)={fexpr}$ over $D={_fmt_set(domain)}$.",
                f"Optimize ${fexpr}$ on the finite domain ${_fmt_set(domain)}$: give the minimum.",
                f"For $D={_fmt_set(domain)}$, compute $\\min {fexpr}$.",
            ),
            steps=(
                f"obj=f(x)={fexpr}",
                f"D={_fmt_set(domain)}",
                f"gate:x!={p}",
                *(f"f({x})={_fmt(values[x])}" for x in domain),
                f"min={_fmt(best)} at x={x_star}",
            ),
            answer=f"{_fmt(best)} at x={x_star}",
        )

    @staticmethod
    def _draw_reciprocal_empty_gate(rng: random.Random) -> _Case:
        p = rng.randint(-5, 5)
        fexpr = f"1/({_shift_expr(p)})"
        return _Case(
            problem_type="reciprocal_empty_gate",
            question_templates=(
                f"Find feasible minimizers of $f(x)={fexpr}$ over $D={{{p}}}$.",
                f"For $D={{{p}}}$, optimize ${fexpr}$ if feasible.",
                f"Check the domain gate for $f(x)={fexpr}$ on ${{{p}}}$.",
            ),
            steps=(f"obj=f(x)={fexpr}", f"D={{{p}}}", f"gate:x!={p}", "C={}", "opt=none"),
            answer="no feasible x",
        )

    @staticmethod
    def _draw_root_domain_singleton_min(rng: random.Random) -> _Case:
        k = rng.randint(-2, 3)
        roots = {0: 0, 1: 1, 4: 2, 9: 3, 16: 4}
        s1, s2 = rng.sample(list(roots), 2)
        neg = -rng.randint(1, 5)
        domain = sorted([neg, s1, s2])
        feasible = sorted([s1, s2])
        values = {x: roots[x] + k for x in feasible}
        best, winners = _extreme(values, "min")
        x_star = winners[0]
        fexpr_q = f"\\sqrt{{x}}{_signed_term(k)}"
        fexpr_t = f"sqrt(x){_signed_term(k)}"
        return _Case(
            problem_type="root_domain_singleton_min",
            question_templates=(
                f"Find the minimum of $f(x)={fexpr_q}$ over $D={_fmt_set(domain)}$.",
                f"Apply the root gate and minimize ${fexpr_q}$ on ${_fmt_set(domain)}$.",
                f"For $D={_fmt_set(domain)}$, compute the feasible minimum of ${fexpr_q}$.",
            ),
            steps=(
                f"obj=f(x)={fexpr_t}",
                f"D={_fmt_set(domain)}",
                "gate:x>=0",
                f"C={_fmt_set(feasible)}",
                *(f"f({x})={values[x]}" for x in feasible),
                f"min={best} at x={x_star}",
            ),
            answer=f"{best} at x={x_star}",
        )

    @staticmethod
    def _draw_open_endpoint_sup(rng: random.Random) -> _Case:
        lo = rng.randint(-5, 5)
        hi = lo + rng.randint(1, 8)
        return _Case(
            problem_type="open_endpoint_sup",
            question_templates=(
                f"Maximize $f(x)=x$ over $D=({lo},{hi})$.",
                f"For the open interval $({lo},{hi})$, find the maximum of $x$ if attained.",
                f"Compute the optimal status of $f(x)=x$ on $({lo},{hi})$.",
            ),
            steps=("obj=f(x)=x", f"D=({lo},{hi})", f"gate:{lo}<x<{hi}", f"sup={hi}", "max=none"),
            answer=f"sup {hi}, no max",
        )


@GeneratorRegistry.register("finite_candidate_optimization_65_2")
class FiniteCandidateOptimization65_2(_OptimizationBase):
    _spec = _Spec("65.2", tuple(_finite_candidate_cases()), _finite_candidate_cases)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "finite_quadratic_max": self._draw_finite_quadratic_max,
            "finite_tie_argmax": self._draw_finite_tie_argmax,
            "finite_rational_min": self._draw_finite_rational_min,
            "finite_negative_max": self._draw_finite_negative_max,
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        case = draws[selected](rng)
        return _problem(spec=self._spec, case=case, rng=rng)

    @staticmethod
    def _draw_finite_quadratic_max(rng: random.Random) -> _Case:
        while True:
            b = rng.choice([v for v in range(-8, 9) if v != 0])
            domain = sorted(rng.sample(range(-6, 7), 4))
            values = {x: x * x + b * x for x in domain}
            best, winners = _extreme(values, "max")
            if len(winners) == 1:
                break
        x_star = winners[0]
        fexpr = _quad_str(1, b, 0)
        return _Case(
            problem_type="finite_quadratic_max",
            question_templates=(
                f"Maximize $f(x)={fexpr}$ over $x\\in{_fmt_set(domain)}$.",
                f"Over ${_fmt_set(domain)}$, find the maximum of ${fexpr}$.",
                f"Enumerate $f(x)={fexpr}$ on ${_fmt_set(domain)}$ and return the max.",
            ),
            steps=(
                f"D={_fmt_set(domain)}",
                *(f"f({x})={values[x]}" for x in domain),
                f"max={best} at x={x_star}",
            ),
            answer=f"{best} at x={x_star}",
        )

    @staticmethod
    def _draw_finite_tie_argmax(rng: random.Random) -> _Case:
        a = rng.randint(1, 8)
        val = a * a
        return _Case(
            problem_type="finite_tie_argmax",
            question_templates=(
                f"Maximize $f(x)=x^2$ over $x\\in{{-{a},0,{a}}}$.",
                f"Find all maximizers of $x^2$ on ${{-{a},0,{a}}}$.",
                f"Over ${{-{a},0,{a}}}$, compute $\\arg\\max x^2$.",
            ),
            steps=(f"D={{-{a},0,{a}}}", f"f(-{a})={val}", "f(0)=0", f"f({a})={val}", f"max={val}", f"argmax={{-{a},{a}}}"),
            answer=f"{val} at x=-{a},{a}",
        )

    @staticmethod
    def _draw_finite_rational_min(rng: random.Random) -> _Case:
        while True:
            start_num = rng.choice(list(range(-9, 10, 2)))
            s = Fraction(start_num, 2)
            domain = [s, s + 1, s + 2]
            k = rng.randint(1, 6)
            values = {x: k * x for x in domain}
            best, winners = _extreme(values, "min")
            if len(winners) == 1:
                break
        x_star = winners[0]
        fexpr = "x" if k == 1 else f"{k}x"
        dom_str = "{" + ",".join(_fmt(x) for x in domain) + "}"
        return _Case(
            problem_type="finite_rational_min",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ over $x\\in{dom_str}$.",
                f"Over ${dom_str}$, find the minimum of ${fexpr}$.",
                f"Enumerate ${fexpr}$ on ${dom_str}$ and return the min.",
            ),
            steps=(
                f"D={dom_str}",
                *(f"f({_fmt(x)})={_fmt(values[x])}" for x in domain),
                f"min={_fmt(best)} at x={_fmt(x_star)}",
            ),
            answer=f"{_fmt(best)} at x={_fmt(x_star)}",
        )

    @staticmethod
    def _draw_finite_negative_max(rng: random.Random) -> _Case:
        while True:
            c = rng.randint(1, 6)
            domain = sorted(rng.sample(range(-6, 7), 3))
            values = {x: -(x * x) - c for x in domain}
            best, winners = _extreme(values, "max")
            if len(winners) == 1:
                break
        x_star = winners[0]
        fexpr = _quad_str(-1, 0, -c)
        return _Case(
            problem_type="finite_negative_max",
            question_templates=(
                f"Maximize $f(x)={fexpr}$ over $x\\in{_fmt_set(domain)}$.",
                f"Find the largest value of ${fexpr}$ on ${_fmt_set(domain)}$.",
                f"Over ${_fmt_set(domain)}$, compute $\\max({fexpr})$.",
            ),
            steps=(
                f"D={_fmt_set(domain)}",
                *(f"f({x})={values[x]}" for x in domain),
                f"max={best} at x={x_star}",
            ),
            answer=f"{best} at x={x_star}",
        )


@GeneratorRegistry.register("quadratic_vertex_optimization_65_3")
class QuadraticVertexOptimization65_3(_OptimizationBase):
    """Vertex optimization of a quadratic.

    Rebuilt 2026-07-25. Before: a fixed pool of 5 canned quadratics (13
    distinct questions at any number of draws, **4** distinct answers over 600
    seeds, one of them on 40% of samples). Every coefficient is drawn now, and
    both the vertex formula and the evaluation of f at the vertex are derived
    line by line instead of arriving pre-computed.
    """

    _spec = _Spec("65.3", tuple(_quadratic_vertex_cases()), _quadratic_vertex_cases)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "quadratic_vertex_min": self._draw_quadratic_vertex_min,
            "quadratic_vertex_max": self._draw_quadratic_vertex_max,
            "quadratic_vertex_interval_endpoint": self._draw_quadratic_vertex_interval_endpoint,
            "quadratic_gate_linear": self._draw_quadratic_gate_linear,
            "quadratic_fraction_vertex": self._draw_quadratic_fraction_vertex,
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        return _problem(spec=self._spec, case=draws[selected](rng), rng=rng)

    @staticmethod
    def _integer_vertex_case(rng: random.Random, *, mode: str, problem_type: str) -> _Case:
        """f(x)=a x^2+b x+c with b chosen so the vertex is an integer."""
        magnitude = rng.randint(1, 4)
        a = magnitude if mode == "min" else -magnitude
        h = rng.choice([v for v in range(-4, 5) if v != 0])
        c = rng.choice([v for v in range(-9, 10) if v != 0])
        b = -2 * a * h
        best = c - a * h * h
        fexpr = _quad_str(a, b, c)
        word = "minimum" if mode == "min" else "maximum"
        return _Case(
            problem_type=problem_type,
            question_templates=(
                f"Find the {word} of $f(x)={fexpr}$.",
                f"Compute the vertex {word} of ${fexpr}$.",
                f"For $f(x)={fexpr}$, return the {word} value and point.",
            ),
            steps=(
                f"f(x)={fexpr}",
                f"a={a}>0" if a > 0 else f"a={a}<0",
                *_vertex_lines(a, b),
                *_quad_eval_lines(a, b, c, h),
                f"{mode}={best} at x={h}",
            ),
            answer=f"{best} at x={h}",
        )

    @classmethod
    def _draw_quadratic_vertex_min(cls, rng: random.Random) -> _Case:
        return cls._integer_vertex_case(rng, mode="min", problem_type="quadratic_vertex_min")

    @classmethod
    def _draw_quadratic_vertex_max(cls, rng: random.Random) -> _Case:
        return cls._integer_vertex_case(rng, mode="max", problem_type="quadratic_vertex_max")

    @staticmethod
    def _draw_quadratic_fraction_vertex(rng: random.Random) -> _Case:
        """Same machinery, but 2a does not divide b so the vertex is a fraction."""
        magnitude = rng.randint(2, 5)
        mode = rng.choice(["min", "max"])
        a = magnitude if mode == "min" else -magnitude
        b = rng.choice([v for v in range(-11, 12) if v != 0 and v % (2 * a) != 0])
        c = rng.choice([v for v in range(-9, 10) if v != 0])
        x_v = Fraction(-b, 2 * a)
        best = Fraction(c) - Fraction(b * b, 4 * a)
        fexpr = _quad_str(a, b, c)
        return _Case(
            problem_type="quadratic_fraction_vertex",
            question_templates=(
                f"Find the {'minimum' if mode == 'min' else 'maximum'} of $f(x)={fexpr}$.",
                f"Compute the vertex of ${fexpr}$ and give the {'minimum' if mode == 'min' else 'maximum'}.",
                f"For $f(x)={fexpr}$, return the exact vertex optimum.",
            ),
            steps=(
                f"f(x)={fexpr}",
                f"a={a}>0" if a > 0 else f"a={a}<0",
                *_vertex_lines(a, b),
                *_quad_eval_lines(a, b, c, x_v),
                f"{mode}={_fmt(best)} at x={_fmt(x_v)}",
            ),
            answer=f"{_fmt(best)} at x={_fmt(x_v)}",
        )

    @staticmethod
    def _draw_quadratic_vertex_interval_endpoint(rng: random.Random) -> _Case:
        """Vertex outside the feasible interval -> the optimum is at an endpoint."""
        lo = rng.randint(-6, 4)
        hi = lo + rng.randint(1, 6)
        h = lo - rng.randint(1, 5) if rng.random() < 0.5 else hi + rng.randint(1, 5)
        k = rng.choice([v for v in range(-8, 9) if v != 0])
        mode = rng.choice(["min", "max"])
        values = {x: (x - h) ** 2 + k for x in (lo, hi)}
        best, winners = _extreme(values, mode)
        x_star = winners[0]
        fexpr = _vertex_sq_str(h, k)
        word = "Minimize" if mode == "min" else "Maximize"
        return _Case(
            problem_type="quadratic_vertex_interval_endpoint",
            question_templates=(
                f"{word} $f(x)={fexpr}$ on $[{lo},{hi}]$.",
                f"Find the constrained {'minimum' if mode == 'min' else 'maximum'} of ${fexpr}$ over $[{lo},{hi}]$.",
                f"For $[{lo},{hi}]$, compute $\\{mode} ({fexpr})$.",
            ),
            steps=(
                f"f(x)={fexpr}",
                f"x_v={h}",
                f"{h} notin [{lo},{hi}]",
                f"C={_fmt_set((lo, hi))}",
                *_vertex_form_eval_lines(h, k, lo),
                *_vertex_form_eval_lines(h, k, hi),
                f"{mode}={best} at x={x_star}",
            ),
            answer=f"{best} at x={x_star}",
        )

    @staticmethod
    def _draw_quadratic_gate_linear(rng: random.Random) -> _Case:
        """Degenerate a=0 branch: the quadratic machinery does not apply."""
        m = rng.choice([v for v in range(-5, 6) if v != 0])
        c = rng.choice([v for v in range(-9, 10) if v != 0])
        lo = rng.randint(-6, 3)
        hi = lo + rng.randint(1, 6)
        mode = rng.choice(["min", "max"])
        # Monotone on [lo,hi], so the optimum is the endpoint the slope points at.
        x_star = lo if (m > 0) == (mode == "min") else hi
        best = m * x_star + c
        fexpr = _aff_str(m, c)
        word = "Minimize" if mode == "min" else "Maximize"
        return _Case(
            problem_type="quadratic_gate_linear",
            question_templates=(
                f"{word} $f(x)={fexpr}$ on $[{lo},{hi}]$.",
                f"With $a=0$, optimize ${fexpr}$ over $[{lo},{hi}]$: give the {'minimum' if mode == 'min' else 'maximum'}.",
                f"Find the {'minimum' if mode == 'min' else 'maximum'} of the linear quadratic-degenerate case ${fexpr}$ on $[{lo},{hi}]$.",
            ),
            steps=(
                f"f(x)={fexpr}",
                "a=0",
                f"f'(x)={m}>0" if m > 0 else f"f'(x)={m}<0",
                f"{'inc' if m > 0 else 'dec'}:[{lo},{hi}]",
                f"C={_fmt_set((x_star,))}",
                *_affine_eval_lines(m, c, x_star),
                f"{mode}={best} at x={x_star}",
            ),
            answer=f"{best} at x={x_star}",
        )


@GeneratorRegistry.register("boundary_interior_optimization_65_4")
class BoundaryInteriorOptimization65_4(_OptimizationBase):
    _spec = _Spec("65.4", tuple(_boundary_interior_cases()), _boundary_interior_cases)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        # _boundary_interior_cases() returns 4 FULLY hardcoded instances. Three
        # were parametrized on 2026-07-25; "cubic_boundary_interior_min" was
        # left canned that day only because its exact answer and its
        # "C={-2,-1,1,3}" trace atom were pinned in a test file that pass could
        # not edit. Those pins are now shape pins and the draw is live: it was
        # still 26% of this stage's 600-draw answer distribution on one string.
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "cubic_boundary_interior_min": self._draw_cubic_boundary_interior_min,
            "open_interval_interior_max": self._draw_open_interval_interior_max,
            "no_critical_endpoint_min": self._draw_no_critical_endpoint_min,
            "repeated_critical_max": self._draw_repeated_critical_max,
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        return _problem(spec=self._spec, case=draws[selected](rng), rng=rng)

    @staticmethod
    def _draw_cubic_boundary_interior_min(rng: random.Random) -> _Case:
        """f(x)=x^3-3p^2 x on an interval straddling both stationary points."""
        p_crit = rng.randint(1, 3)
        coef = 3 * p_crit * p_crit
        lo = -p_crit - rng.randint(1, 4)
        hi = p_crit + rng.randint(1, 4)
        mode = rng.choice(["min", "max"])
        candidates = (lo, -p_crit, p_crit, hi)
        values = {x: x ** 3 - coef * x for x in candidates}
        best, winners = _extreme(values, mode)
        argmax = ",".join(str(w) for w in winners)
        fexpr = f"x^3-{coef}x"
        word = "Minimize" if mode == "min" else "Maximize"
        eval_lines: list[str] = []
        for x in candidates:
            eval_lines.extend((
                f"f({x})={_grp(x)}^3-{coef}·{_grp(x)}",
                f"f({x})={_num(x ** 3)}{_signed(-coef * x)}",
                f"f({x})={_num(values[x])}",
            ))
        return _Case(
            problem_type="cubic_boundary_interior_min",
            question_templates=(
                f"{word} $f(x)={fexpr}$ on $[{lo},{hi}]$.",
                f"Find the {'minimum' if mode == 'min' else 'maximum'} of ${fexpr}$ over $[{lo},{hi}]$.",
                f"Compute the boundary and stationary candidates for ${fexpr}$ on $[{lo},{hi}]$ and give the {mode}.",
            ),
            steps=(
                f"D=[{lo},{hi}]",
                f"f'(x)=3x^2-{coef}",
                f"f'(x)=0 -> x={-p_crit},{p_crit}",
                f"C={_fmt_set(candidates)}",
                *eval_lines,
                f"{mode}={_num(best)} at x={argmax}",
            ),
            answer=f"{_num(best)} at x={argmax}",
        )

    @staticmethod
    def _draw_open_interval_interior_max(rng: random.Random) -> _Case:
        c = rng.randint(-3, 3)
        h = rng.randint(-3, 3)
        lo = c - rng.randint(1, 3)
        hi = c + rng.randint(1, 3)
        fexpr = f"-(x-{c})^2" if h == 0 else (f"-(x-{c})^2+{h}" if h > 0 else f"-(x-{c})^2{h}")
        return _Case(
            problem_type="open_interval_interior_max",
            question_templates=(
                f"Maximize $f(x)={fexpr}$ on $({lo},{hi})$.",
                f"Find the maximum of ${fexpr}$ over the open interval $({lo},{hi})$.",
                f"For $({lo},{hi})$, compute the interior optimum of ${fexpr}$.",
            ),
            steps=(f"D=({lo},{hi})", f"f'(x)=-2(x-{c})", f"f'(x)=0 -> x={c}", f"C={{{c}}}", f"f({c})={h}", f"max={h} at x={c}"),
            answer=f"{h} at x={c}",
        )

    @staticmethod
    def _draw_no_critical_endpoint_min(rng: random.Random) -> _Case:
        b = rng.randint(1, 5)
        crit = -b
        if rng.random() < 0.5:  # critical point below D -> f increasing on D -> min at left endpoint
            lo = crit + rng.randint(1, 4)
            hi = lo + rng.randint(2, 5)
            min_x = lo
        else:  # critical point above D -> f decreasing on D -> min at right endpoint
            hi = crit - rng.randint(1, 4)
            lo = hi - rng.randint(2, 5)
            min_x = hi
        f = lambda x: x * x + 2 * b * x  # noqa: E731
        min_val = f(min_x)
        return _Case(
            problem_type="no_critical_endpoint_min",
            question_templates=(
                f"Minimize $f(x)=x^2+{2*b}x$ on $[{lo},{hi}]$.",
                f"Find the constrained minimum of $x^2+{2*b}x$ over $[{lo},{hi}]$.",
                f"Compare the valid candidates for $x^2+{2*b}x$ on $[{lo},{hi}]$.",
            ),
            steps=(
                f"D=[{lo},{hi}]",
                f"f'(x)=2x+{2*b}",
                f"f'(x)=0 -> x={crit}",
                f"{crit} notin D",
                f"C={{{lo},{hi}}}",
                f"f({lo})={f(lo)}",
                f"f({hi})={f(hi)}",
                f"min={min_val} at x={min_x}",
            ),
            answer=f"{min_val} at x={min_x}",
        )

    @staticmethod
    def _draw_repeated_critical_max(rng: random.Random) -> _Case:
        c = rng.randint(-3, 3)
        h = rng.randint(-3, 3)
        m1 = rng.randint(1, 3)
        m2 = rng.randint(1, 3)
        lo, hi = c - m1, c + m2
        f = lambda x: -((x - c) ** 4) + h  # noqa: E731
        fexpr = f"-(x-{c})^4" if h == 0 else (f"-(x-{c})^4+{h}" if h > 0 else f"-(x-{c})^4{h}")
        return _Case(
            problem_type="repeated_critical_max",
            question_templates=(
                f"Maximize $f(x)={fexpr}$ on $[{lo},{hi}]$.",
                f"Find the maximum of ${fexpr}$ over $[{lo},{hi}]$.",
                f"Use boundary and critical candidates for ${fexpr}$ on $[{lo},{hi}]$.",
            ),
            steps=(
                f"D=[{lo},{hi}]",
                f"f'(x)=-4(x-{c})^3",
                f"f'(x)=0 -> x={c}",
                f"C={{{lo},{c},{hi}}}",
                f"f({lo})={f(lo)}",
                f"f({c})={h}",
                f"f({hi})={f(hi)}",
                f"max={h} at x={c}",
            ),
            answer=f"{h} at x={c}",
        )


@GeneratorRegistry.register("monotonicity_optimization_65_5")
class MonotonicityOptimization65_5(_OptimizationBase):
    _spec = _Spec("65.5", tuple(_monotonicity_cases()), _monotonicity_cases)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "increasing_endpoint_max": self._draw_increasing_endpoint_max,
            "decreasing_endpoint_max": self._draw_decreasing_endpoint_max,
            "constant_all_min": self._draw_constant_all_min,
            "open_endpoint_sup_monotone": self._draw_open_endpoint_sup_monotone,
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        case = draws[selected](rng)
        return _problem(spec=self._spec, case=case, rng=rng)

    @staticmethod
    def _draw_increasing_endpoint_max(rng: random.Random) -> _Case:
        m = rng.randint(1, 6)
        b = rng.randint(-9, 9)
        lo = rng.randint(-6, 3)
        hi = lo + rng.randint(1, 9)
        val = m * hi + b
        fexpr = _aff_str(m, b)
        return _Case(
            problem_type="increasing_endpoint_max",
            question_templates=(
                f"Maximize $f(x)={fexpr}$ on $[{lo},{hi}]$.",
                f"Use monotonicity to find the maximum of ${fexpr}$ on $[{lo},{hi}]$.",
                f"For $[{lo},{hi}]$, compute $\\max({fexpr})$.",
            ),
            # `f(hi)=val` used to be a single line: the value debuted there,
            # nothing derived it, and it is the answer. Evaluated now.
            steps=(f"D=[{lo},{hi}]", f"f'(x)={m}>0", "inc:D", f"max at x={hi}",
                   *_affine_eval_lines(m, b, hi)),
            answer=f"{val} at x={hi}",
        )

    @staticmethod
    def _draw_decreasing_endpoint_max(rng: random.Random) -> _Case:
        m = -rng.randint(1, 6)
        b = rng.randint(-9, 9)
        lo = rng.randint(-6, 3)
        hi = lo + rng.randint(1, 9)
        val = m * lo + b
        fexpr = _aff_str(m, b)
        return _Case(
            problem_type="decreasing_endpoint_max",
            question_templates=(
                f"Maximize $f(x)={fexpr}$ on $[{lo},{hi}]$.",
                f"Use monotonicity to find the maximum of ${fexpr}$ on $[{lo},{hi}]$.",
                f"For $[{lo},{hi}]$, compute $\\max({fexpr})$.",
            ),
            steps=(f"D=[{lo},{hi}]", f"f'(x)={m}<0", "dec:D", f"max at x={lo}",
                   *_affine_eval_lines(m, b, lo)),
            answer=f"{val} at x={lo}",
        )

    @staticmethod
    def _draw_constant_all_min(rng: random.Random) -> _Case:
        c = rng.randint(-9, 9)
        lo = rng.randint(-6, 3)
        hi = lo + rng.randint(1, 9)
        return _Case(
            problem_type="constant_all_min",
            question_templates=(
                f"Minimize $f(x)={c}$ on $[{lo},{hi}]$.",
                f"Find all minimizers of the constant function ${c}$ on $[{lo},{hi}]$.",
                f"For $D=[{lo},{hi}]$, compute the minimum of $f(x)={c}$.",
            ),
            steps=(f"D=[{lo},{hi}]", "f'(x)=0", "const:D", f"min={c}", f"argmin=[{lo},{hi}]"),
            answer=f"{c} at every x in [{lo},{hi}]",
        )

    @staticmethod
    def _draw_open_endpoint_sup_monotone(rng: random.Random) -> _Case:
        m = rng.randint(1, 6)
        lo = rng.randint(-5, 5)
        hi = lo + rng.randint(1, 8)
        sup_val = m * hi
        fexpr = _aff_str(m, 0)
        return _Case(
            problem_type="open_endpoint_sup_monotone",
            question_templates=(
                f"Maximize $f(x)={fexpr}$ on $({lo},{hi})$.",
                f"Use monotonicity to decide whether ${fexpr}$ has a maximum on $({lo},{hi})$.",
                f"For $D=({lo},{hi})$, compute the optimal status of $f(x)={fexpr}$.",
            ),
            steps=(f"D=({lo},{hi})", f"f'(x)={m}>0", "inc:D", f"sup={sup_val}", "max=none"),
            answer=f"sup {sup_val}, no max",
        )


@GeneratorRegistry.register("optimization_assembly_65_6")
class OptimizationAssembly65_6(_OptimizationBase):
    _spec = _Spec("65.6", tuple(_optimization_assembly_cases()), _optimization_assembly_cases)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "assembly_finite_gate_min": self._draw_assembly_finite_gate_min,
            "assembly_domain_filter_min": self._draw_assembly_domain_filter_min,
            "assembly_infeasible_gate": self._draw_assembly_infeasible_gate,
            "assembly_endpoint_stationary_max": self._draw_assembly_endpoint_stationary_max,
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        case = draws[selected](rng)
        return _problem(spec=self._spec, case=case, rng=rng)

    @staticmethod
    def _draw_assembly_finite_gate_min(rng: random.Random) -> _Case:
        while True:
            k = rng.choice([v for v in range(-6, 7) if v != 0])
            domain = sorted(rng.sample(range(1, 7), 3))
            values = {x: Fraction(x * x) + Fraction(k, x) for x in domain}
            best, winners = _extreme(values, "min")
            if len(winners) == 1:
                break
        x_star = winners[0]
        fexpr = "x^2" + (f"+{k}/x" if k > 0 else f"{k}/x")
        return _Case(
            problem_type="assembly_finite_gate_min",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ over $x\\in{_fmt_set(domain)}$.",
                f"Apply the denominator gate and optimize ${fexpr}$ on ${_fmt_set(domain)}$.",
                f"For $D={_fmt_set(domain)}$, compute the exact minimum of ${fexpr}$.",
            ),
            steps=(
                f"obj=f(x)={fexpr}",
                f"D={_fmt_set(domain)}",
                "gate:x!=0",
                f"C={_fmt_set(domain)}",
                *(f"f({x})={_fmt(values[x])}" for x in domain),
                f"min={_fmt(best)} at x={x_star}",
            ),
            answer=f"{_fmt(best)} at x={x_star}",
        )

    @staticmethod
    def _draw_assembly_domain_filter_min(rng: random.Random) -> _Case:
        while True:
            p = rng.randint(-4, 4)
            others_set: set[int] = set()
            while len(others_set) < 2:
                v = rng.randint(p - 5, p + 5)
                if v != p:
                    others_set.add(v)
            others = sorted(others_set)
            domain = sorted([p, *others])
            values = {x: Fraction(x * x) + Fraction(1, x - p) for x in others}
            best, winners = _extreme(values, "min")
            if len(winners) == 1:
                break
        x_star = winners[0]
        fexpr = f"x^2+1/({_shift_expr(p)})"
        return _Case(
            problem_type="assembly_domain_filter_min",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ over $x\\in{_fmt_set(domain)}$.",
                f"Filter the domain and optimize ${fexpr}$ on ${_fmt_set(domain)}$.",
                f"For $D={_fmt_set(domain)}$, compute the feasible minimum of ${fexpr}$.",
            ),
            steps=(
                f"obj=f(x)={fexpr}",
                f"D={_fmt_set(domain)}",
                f"gate:x!={p}",
                f"C={_fmt_set(others)}",
                *(f"f({x})={_fmt(values[x])}" for x in others),
                f"min={_fmt(best)} at x={x_star}",
            ),
            answer=f"{_fmt(best)} at x={x_star}",
        )

    @staticmethod
    def _draw_assembly_infeasible_gate(rng: random.Random) -> _Case:
        p = rng.randint(-5, 5)
        fexpr = f"1/({_shift_expr(p)})"
        return _Case(
            problem_type="assembly_infeasible_gate",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ over $x\\in{{{p}}}$.",
                f"Check feasibility before optimizing ${fexpr}$ on ${{{p}}}$.",
                f"For $D={{{p}}}$, decide the optimization status of ${fexpr}$.",
            ),
            steps=(f"obj=f(x)={fexpr}", f"D={{{p}}}", f"gate:x!={p}", "C={}", "opt=none"),
            answer="no feasible x",
        )

    @staticmethod
    def _draw_assembly_endpoint_stationary_max(rng: random.Random) -> _Case:
        c = rng.randint(1, 5) * 2  # even, so the vertex x*=c/2 is an integer
        vertex = c // 2
        lo = rng.randint(vertex - 6, vertex - 1)
        hi = rng.randint(vertex + 1, vertex + 6)
        candidates = sorted({lo, vertex, hi})
        values = {x: -(x * x) + c * x for x in candidates}
        best, winners = _extreme(values, "max")
        fexpr = _quad_str(-1, c, 0)
        return _Case(
            problem_type="assembly_endpoint_stationary_max",
            question_templates=(
                f"Maximize $f(x)={fexpr}$ on $[{lo},{hi}]$.",
                f"Assemble boundary and stationary candidates for ${fexpr}$ on $[{lo},{hi}]$.",
                f"For $D=[{lo},{hi}]$, compute the maximum of ${fexpr}$.",
            ),
            steps=(
                f"obj=f(x)={fexpr}",
                f"D=[{lo},{hi}]",
                f"f'(x)=-2x+{c}",
                f"f'(x)=0 -> x={vertex}",
                f"C={_fmt_set(candidates)}",
                *(f"f({x})={values[x]}" for x in candidates),
                f"max={best} at x={','.join(str(w) for w in winners)}",
            ),
            answer=f"{best} at x={','.join(str(w) for w in winners)}",
        )


@GeneratorRegistry.register("convex_set_membership_66_1")
class ConvexSetMembership66_1(_OptimizationBase):
    """Membership in a convex set, answered by the *margin*, not by a verdict bit.

    Rebuilt 2026-07-25. The previous pass parametrised the numbers but left the
    answer a categorical verdict, and recorded in a comment that only three
    verdict strings ("in D" / "not in D" / "in segment") were mathematically
    possible. That claim was false in two independent ways:

    * Two of the four draws could only ever produce one outcome by
      construction -- ``_draw_halfspace_membership_in`` picked ``r = a.z +
      slack`` with ``slack >= 0``, and ``_draw_segment_convex_combo`` picked
      ``t`` first and then *built* z from it, so a point off the segment was
      unreachable. "Not in the halfspace" and "not on the segment" are of
      course mathematically possible; they were simply never drawn.
    * More importantly, three verdicts is a property of the QUESTION, not of
      the mathematics. Membership in a polyhedral set is decided by the sign
      of the constraint margin ``min_i s_i(z)``, and membership on a segment
      by whether the recovered convex-combination parameter ``t`` lies in
      [0,1]. Both are numbers. Asking for the number and letting the verdict
      follow from its sign teaches exactly the same test -- the trace does the
      identical arithmetic -- while making the answer carry the arithmetic
      instead of one bit.

    The three-way segment split (t in [0,1] / t outside [0,1] but collinear /
    no t at all) is real mathematical content: it is the difference between
    the convex hull and the affine hull of two points. Without the
    non-collinear draw the "check the other coordinate" line could never fail,
    which would make it ceremony.
    """

    _spec = _Spec("66.1", tuple(_convex_set_cases()), _convex_set_cases)

    @property
    def problem_types(self) -> list[str]:
        return [
            "box_membership_in",
            "box_membership_out",
            "halfspace_membership_in",
            "halfspace_membership_out",
            "segment_convex_combo",
            "segment_outside",
            "segment_off_line",
        ]

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        # No answer-class reweighting any more: with a numeric margin/parameter
        # in the answer there is no constant string worth guessing. The one
        # answer that is still constant ("no t, not in segment", the
        # non-collinear branch) is 1 of 7 uniformly drawn types.
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "box_membership_in": lambda r: self._draw_box(r, inside=True),
            "box_membership_out": lambda r: self._draw_box(r, inside=False),
            "halfspace_membership_in": lambda r: self._draw_halfspace(r, inside=True),
            "halfspace_membership_out": lambda r: self._draw_halfspace(r, inside=False),
            "segment_convex_combo": lambda r: self._draw_segment(r, mode="inside"),
            "segment_outside": lambda r: self._draw_segment(r, mode="outside"),
            "segment_off_line": lambda r: self._draw_segment(r, mode="off_line"),
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        return _problem(spec=self._spec, case=draws[selected](rng), rng=rng)

    @staticmethod
    def _draw_box(rng: random.Random, *, inside: bool) -> _Case:
        """Margin of z against a box: min over the four facet slacks."""
        x1 = rng.randint(-5, 4)
        x2 = x1 + rng.randint(1, 6)
        y1 = rng.randint(-5, 4)
        y2 = y1 + rng.randint(1, 6)
        if inside:
            zx, zy = rng.randint(x1, x2), rng.randint(y1, y2)
        elif rng.random() < 0.5:
            zx = x1 - rng.randint(1, 5) if rng.random() < 0.5 else x2 + rng.randint(1, 5)
            zy = rng.randint(y1, y2)
        else:
            zx = rng.randint(x1, x2)
            zy = y1 - rng.randint(1, 5) if rng.random() < 0.5 else y2 + rng.randint(1, 5)
        slacks = (zx - x1, x2 - zx, zy - y1, y2 - zy)
        margin = min(slacks)
        assert (margin >= 0) == inside
        verdict = "in D" if inside else "not in D"
        box = f"[{x1},{x2}]x[{y1},{y2}]"
        return _Case(
            problem_type="box_membership_in" if inside else "box_membership_out",
            question_templates=(
                f"For the box ${x1}\\le x\\le{x2}$, ${y1}\\le y\\le{y2}$, give the constraint margin of $z=({zx},{zy})$ and decide membership.",
                f"For $D=[{x1},{x2}]\\times[{y1},{y2}]$, compute the smallest slack at $z=({zx},{zy})$ and test membership.",
                f"Report the margin of $({zx},{zy})$ against $[{x1},{x2}]\\times[{y1},{y2}]$ and whether it lies in the set.",
            ),
            steps=(
                f"D={box}",
                f"z=({zx},{zy})",
                "s=(z_1-x_1,x_2-z_1,z_2-y_1,y_2-z_2)",
                f"s_1={zx}-{_paren(x1)}={slacks[0]}",
                f"s_2={x2}-{_paren(zx)}={slacks[1]}",
                f"s_3={zy}-{_paren(y1)}={slacks[2]}",
                f"s_4={y2}-{_paren(zy)}={slacks[3]}",
                f"margin=min({','.join(str(s) for s in slacks)})={margin}",
                f"{margin}>=0" if inside else f"{margin}<0",
                "z in D" if inside else "z notin D",
            ),
            answer=f"margin={margin}, {verdict}",
        )

    @staticmethod
    def _draw_halfspace(rng: random.Random, *, inside: bool) -> _Case:
        """Margin of z against a halfspace a.z <= r: the single slack r - a.z."""
        a = rng.choice([v for v in range(-4, 5) if v != 0])
        b = rng.choice([v for v in range(-4, 5) if v != 0])
        zx = rng.randint(-4, 4)
        zy = rng.randint(-4, 4)
        term_x, term_y = a * zx, b * zy
        lhs = term_x + term_y
        r = lhs + rng.randint(0, 6) if inside else lhs - rng.randint(1, 6)
        margin = r - lhs
        assert (margin >= 0) == inside
        expr = _bilinear_str(a, b)
        verdict = "in D" if inside else "not in D"
        return _Case(
            problem_type="halfspace_membership_in" if inside else "halfspace_membership_out",
            question_templates=(
                f"For the halfspace ${expr}\\le{r}$, give the margin at $z=({zx},{zy})$ and decide membership.",
                f"For $D=\\{{z:{expr}\\le{r}\\}}$, compute the slack at $z=({zx},{zy})$ and test membership.",
                f"Report the margin of $({zx},{zy})$ in ${expr}\\le{r}$ and whether it lies in the set.",
            ),
            steps=(
                "D={z:" + expr + f"<={r}" + "}",
                f"z=({zx},{zy})",
                "margin=r-(a z_1+b z_2)",
                f"{_paren(a)}·{_paren(zx)}={term_x}",
                f"{_paren(b)}·{_paren(zy)}={term_y}",
                f"{term_x}{_signed(term_y)}={lhs}",
                f"margin={r}-{_paren(lhs)}={margin}",
                f"{margin}>=0" if inside else f"{margin}<0",
                "z in D" if inside else "z notin D",
            ),
            answer=f"margin={margin}, {verdict}",
        )

    @staticmethod
    def _draw_segment(rng: random.Random, *, mode: str) -> _Case:
        """Recover t from z and decide segment membership from t and the residual.

        ``mode`` selects the branch: ``inside`` (t in (0,1)), ``outside``
        (collinear but t outside [0,1] -- on the line, off the segment), and
        ``off_line`` (t solves one coordinate and fails the other, so no t
        exists at all).
        """
        while True:
            x0 = (rng.randint(-4, 4), rng.randint(-4, 4))
            y0 = (rng.randint(-4, 4), rng.randint(-4, 4))
            if x0 != y0:
                break
        # Solve for t on a coordinate where x and y actually differ, and check
        # on the other one. If they differ on both, either choice is valid.
        solve_idx = 0 if x0[0] != y0[0] else 1
        check_idx = 1 - solve_idx
        denom = rng.choice([2, 3, 4])
        # off_line keeps t inside (0,1) on purpose: the ONLY reason that draw is
        # rejected must be the second-coordinate residual. If t were also out of
        # range the two failure modes would be confounded and a model could pass
        # the type by reading t alone.
        if mode in ("inside", "off_line"):
            t = Fraction(rng.randint(1, denom - 1), denom)
        else:
            t = Fraction(rng.choice([-3, -2, -1, denom + 1, denom + 2, 2 * denom + 1]), denom)
            if 0 <= t <= 1:  # denom+1 over denom is > 1 always, but be explicit
                t = Fraction(denom + 1, denom)
        one_minus_t = 1 - t
        z = [t * x0[i] + one_minus_t * y0[i] for i in (0, 1)]
        if mode == "off_line":
            # Perturb the CHECK coordinate only, so t still solves the first
            # coordinate and the second one refutes it.
            z[check_idx] += rng.choice([-3, -2, -1, 1, 2, 3])
        collinear = mode != "off_line"
        in_segment = mode == "inside"
        si, ci = solve_idx + 1, check_idx + 1
        top = z[solve_idx] - y0[solve_idx]
        bottom = Fraction(x0[solve_idx] - y0[solve_idx])
        # The numerator and denominator are evaluated, then divided: the line
        # spells the division with the operator, not with a fraction bar, so it
        # is visibly a computation and not a value being exhibited.
        raw = f"{_grp(top)}÷{_grp(bottom)}"
        reduced = _num(t)
        combo = t * x0[check_idx] + one_minus_t * y0[check_idx]
        if in_segment:
            range_line = f"0<={_num(t)}<=1"
        elif collinear:
            range_line = f"{_num(t)}>1" if t > 1 else f"{_num(t)}<0"
        else:
            range_line = "t=none"
        answer = (
            f"t={_num(t)}, in segment" if in_segment
            else f"t={_num(t)}, not in segment" if collinear
            else "no t, not in segment"
        )
        z_str = f"({_num(z[0])},{_num(z[1])})"
        return _Case(
            problem_type=(
                "segment_convex_combo" if mode == "inside"
                else "segment_outside" if mode == "outside" else "segment_off_line"
            ),
            question_templates=(
                f"For $x=({x0[0]},{x0[1]})$, $y=({y0[0]},{y0[1]})$, recover $t$ with $z=tx+(1-t)y$ for $z={z_str}$ and decide segment membership.",
                f"Find the convex-combination parameter of $z={z_str}$ between $({x0[0]},{x0[1]})$ and $({y0[0]},{y0[1]})$, and say whether $z$ is on the segment.",
                f"Test segment membership of ${z_str}$ between $({x0[0]},{x0[1]})$ and $({y0[0]},{y0[1]})$ by solving for $t$.",
            ),
            steps=(
                f"x=({x0[0]},{x0[1]})",
                f"y=({y0[0]},{y0[1]})",
                f"z={z_str}",
                f"t=(z_{si}-y_{si})/(x_{si}-y_{si})",
                f"t=({_num(z[solve_idx])}-{_paren(y0[solve_idx])})/({x0[solve_idx]}-{_paren(y0[solve_idx])})",
                f"t={raw}" if raw == reduced else f"t={raw}={reduced}",
                f"t·x_{ci}+(1-t)·y_{ci}={_grp(t)}·{_paren(x0[check_idx])}+{_grp(one_minus_t)}·{_paren(y0[check_idx])}",
                f"={_num(t * x0[check_idx])}{_signed(one_minus_t * y0[check_idx])}",
                f"={_num(combo)}",
                f"{_num(combo)}=z_{ci}" if collinear else f"{_num(combo)}!=z_{ci}={_num(z[check_idx])}",
                range_line,
                "z in [x,y]" if in_segment else "z notin [x,y]",
            ),
            answer=answer,
        )


def _quad_str(a: int, b: int, c: int) -> str:
    parts = ["x^2" if a == 1 else "-x^2" if a == -1 else f"{a}x^2"]
    if b == 1:
        parts.append("+x")
    elif b == -1:
        parts.append("-x")
    elif b > 0:
        parts.append(f"+{b}x")
    elif b < 0:
        parts.append(f"{b}x")
    if c > 0:
        parts.append(f"+{c}")
    elif c < 0:
        parts.append(f"{c}")
    return "".join(parts)


def _aff_str(b: int, c: int) -> str:
    s = "x" if b == 1 else "-x" if b == -1 else f"{b}x"
    if c > 0:
        s += f"+{c}"
    elif c < 0:
        s += f"{c}"
    return s


def _diag_str(p: int, q: int) -> str:
    first = "x^2" if p == 1 else "-x^2" if p == -1 else f"{p}x^2"
    if q == 1:
        second = "+y^2"
    elif q == -1:
        second = "-y^2"
    elif q > 0:
        second = f"+{q}y^2"
    else:
        second = f"{q}y^2"
    return first + second


def _cubic_str(a: int, b: int, c: int, d: int) -> str:
    """Format 'a x^3 + b x^2 + c x + d' with correct signs, eliding zero terms."""
    parts = ["x^3" if a == 1 else "-x^3" if a == -1 else f"{a}x^3"]
    if b:
        parts.append(("+" if b > 0 else "") + ("x^2" if b == 1 else "-x^2" if b == -1 else f"{b}x^2"))
    if c:
        parts.append(("+" if c > 0 else "") + ("x" if c == 1 else "-x" if c == -1 else f"{c}x"))
    if d:
        parts.append(f"+{d}" if d > 0 else str(d))
    return "".join(parts)


@GeneratorRegistry.register("convex_function_gates_66_2")
class ConvexFunctionGates66_2(_OptimizationBase):
    """Convexity from curvature -- answered by the curvature, not by one bit.

    Rebuilt 2026-07-25. The previous pass parametrised the coefficients and
    balanced the classes, but the answer stayed a two-valued verdict
    ("convex" / "not convex"): one bit per sample, and a coin-flip baseline of
    50%. The deciding quantity is already computed on the trace's own last
    working line -- f''(x) in one dimension, lambda_min(H) in two -- so the
    answer now carries that number alongside the verdict. Identical
    mathematics, identical trace work, but a guesser scores 0 instead of 50%,
    and the answer space goes from 2 strings to ~50.

    ``cubic_convex_region`` is new content in the same subject: for a cubic,
    convexity is a property of a REGION (f''(x)=6ax+2b changes sign), not a
    global label. Without it the stage silently teaches that "convex" is a
    property a function either has or lacks everywhere.
    """

    _spec = _Spec("66.2", tuple(_convex_function_cases()), _convex_function_cases)

    _TYPE_FAMILY = {
        "quadratic_convex_second_derivative": "quadratic_pos",
        "concave_quadratic_not_convex": "quadratic_neg",
        "affine_convex_gate": "affine",
        "diagonal_hessian_convex": "diag_pos",
        "diagonal_hessian_indefinite": "diag_indef",
        "cubic_convex_region": "cubic_region",
    }

    @property
    def problem_types(self) -> list[str]:
        return list(self._TYPE_FAMILY)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        if problem_type is not None:
            if problem_type not in self._TYPE_FAMILY:
                raise ValueError(
                    f"unsupported problem_type {problem_type!r}; expected one of {list(self._TYPE_FAMILY)}"
                )
            family = self._TYPE_FAMILY[problem_type]
        else:
            # Verdict balance still matters for the verdict half of the answer:
            # ~40% convex / ~40% not convex / ~20% region.
            roll = rng.random()
            if roll < 0.2:
                family = "cubic_region"
            elif roll < 0.6:
                family = rng.choice(["quadratic_pos", "affine", "diag_pos"])
            else:
                family = rng.choice(["quadratic_neg", "diag_indef"])
        builders = {
            "quadratic_pos": lambda r: self._draw_quadratic(r, convex=True),
            "quadratic_neg": lambda r: self._draw_quadratic(r, convex=False),
            "affine": self._draw_affine,
            "diag_pos": lambda r: self._draw_diagonal(r, convex=True),
            "diag_indef": lambda r: self._draw_diagonal(r, convex=False),
            "cubic_region": self._draw_cubic_region,
        }
        return _problem(spec=self._spec, case=builders[family](rng), rng=rng)

    @staticmethod
    def _draw_quadratic(rng: random.Random, *, convex: bool) -> _Case:
        a = rng.randint(1, 5) if convex else -rng.randint(1, 5)
        b = rng.choice([v for v in range(-6, 7) if v != 0])
        c = rng.randint(-4, 4)
        fpp = 2 * a
        fexpr = _quad_str(a, b, c)
        verdict = "convex" if convex else "not convex"
        return _Case(
            problem_type="quadratic_convex_second_derivative" if convex else "concave_quadratic_not_convex",
            question_templates=(
                f"Give $f''$ for $f(x)={fexpr}$ and classify it as convex or not.",
                f"Use $f''$ to decide convexity of ${fexpr}$, reporting $f''$.",
                f"For $f(x)={fexpr}$, report the second derivative and whether $f$ is convex.",
            ),
            steps=(
                f"f(x)={fexpr}",
                f"f'(x)={_aff_str(2 * a, b)}",
                f"f''(x)={fpp}",
                f"{fpp}>=0" if convex else f"{fpp}<0",
                verdict,
            ),
            answer=f"f''={fpp}, {verdict}",
        )

    @staticmethod
    def _draw_affine(rng: random.Random) -> _Case:
        b = rng.choice([v for v in range(-6, 7) if v != 0])
        c = rng.randint(-5, 5)
        fexpr = _aff_str(b, c)
        return _Case(
            problem_type="affine_convex_gate",
            question_templates=(
                f"Give $f''$ for $f(x)={fexpr}$ and classify it as convex or not.",
                f"Use $f''$ to decide convexity of ${fexpr}$, reporting $f''$.",
                f"For the affine function ${fexpr}$, report $f''$ and the convexity verdict.",
            ),
            steps=(f"f(x)={fexpr}", f"f'(x)={b}", "f''(x)=0", "0>=0", "convex"),
            answer="f''=0, convex",
        )

    @staticmethod
    def _draw_diagonal(rng: random.Random, *, convex: bool) -> _Case:
        if convex:
            p, q = rng.randint(1, 5), rng.randint(1, 5)
        else:
            p, q = rng.randint(1, 5), -rng.randint(1, 5)
            if rng.random() < 0.5:
                p, q = q, p
        hp, hq = 2 * p, 2 * q
        lam_min = min(hp, hq)
        fexpr = _diag_str(p, q)
        verdict = "convex" if convex else "not convex"
        return _Case(
            problem_type="diagonal_hessian_convex" if convex else "diagonal_hessian_indefinite",
            question_templates=(
                f"Give $\\lambda_{{\\min}}(H)$ for $f(x,y)={fexpr}$ and classify it as convex or not.",
                f"Use the Hessian of ${fexpr}$ to report $\\lambda_{{\\min}}$ and the convexity verdict.",
                f"For $f(x,y)={fexpr}$, give the smallest Hessian eigenvalue and whether $f$ is convex.",
            ),
            steps=(
                f"f(x,y)={fexpr}",
                # 2p and 2q are derived from the coefficients printed on the
                # line above; stating them bare made lambda_min debut as an
                # uncomputed literal that also appears in the answer.
                f"f_xx=2·{_paren(p)}={hp}, f_yy=2·{_paren(q)}={hq}, f_xy=0",
                f"H=diag({hp},{hq})",
                "lambda(H)={" + f"{hp},{hq}" + "}",
                f"lambda_min={lam_min}>=0" if convex else f"lambda_min={lam_min}<0",
                verdict,
            ),
            answer=f"lambda_min={lam_min}, {verdict}",
        )

    @staticmethod
    def _draw_cubic_region(rng: random.Random) -> _Case:
        """Convexity of a cubic is a half-line, not a global label."""
        a = rng.choice([v for v in range(-3, 4) if v != 0])
        b = rng.choice([v for v in range(-6, 7) if v != 0])
        c = rng.randint(-5, 5)
        d = rng.randint(-5, 5)
        lead, const = 6 * a, 2 * b            # f''(x) = 6a x + 2b
        threshold = Fraction(-const, lead)
        fexpr = _cubic_str(a, b, c, d)
        fpp = _aff_str(lead, const)
        raw = f"{_num(-const)}÷{_paren(lead)}"
        reduced = _num(threshold)
        rel = ">=" if lead > 0 else "<="       # dividing by 6a<0 reverses the relation
        region = f"[{reduced},inf)" if lead > 0 else f"(-inf,{reduced}]"
        return _Case(
            problem_type="cubic_convex_region",
            question_templates=(
                f"On which set is $f(x)={fexpr}$ convex?",
                f"Give the region where $f(x)={fexpr}$ satisfies $f''\\ge0$.",
                f"Determine the convexity region of ${fexpr}$.",
            ),
            steps=(
                f"f(x)={fexpr}",
                f"f'(x)={_quad_str(3 * a, 2 * b, c)}",
                f"f''(x)={fpp}",
                f"{fpp}>=0",
                f"{lead}x>={_num(-const)}",
                f"6a={lead}>0" if lead > 0 else f"6a={lead}<0",
                f"x{rel}{raw}" if raw == reduced else f"x{rel}{raw}={reduced}",
                f"convex on {region}",
            ),
            answer=f"convex on {region}",
        )


@GeneratorRegistry.register("first_order_optimality_66_3")
class FirstOrderOptimality66_3(_OptimizationBase):
    _spec = _Spec("66.3", tuple(_first_order_cases()), _first_order_cases)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "stationary_global_min": self._draw_stationary_global_min,
            "boundary_no_stationary_min": self._draw_boundary_no_stationary_min,
            "flat_global_min": self._draw_flat_global_min,
            "fraction_stationary_global_min": self._draw_fraction_stationary_global_min,
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        case = draws[selected](rng)
        return _problem(spec=self._spec, case=case, rng=rng)

    @staticmethod
    def _draw_stationary_global_min(rng: random.Random) -> _Case:
        a = rng.randint(-6, 6)
        k = rng.randint(-6, 6)
        fexpr = _vertex_sq_str(a, k)
        return _Case(
            problem_type="stationary_global_min",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ using first-order optimality.",
                f"Find the global minimum of the convex function ${fexpr}$.",
                f"Use stationarity to optimize $f(x)={fexpr}$.",
            ),
            steps=(
                f"f(x)={fexpr}",
                "f''(x)=2>=0",
                f"f'(x)=2x{_signed_term(-2 * a)}",
                f"f'(x)=0 -> x={a}",
                f"f({a})={k}",
                f"min={k} at x={a}",
            ),
            answer=f"{k} at x={a}",
        )

    @staticmethod
    def _draw_boundary_no_stationary_min(rng: random.Random) -> _Case:
        h = rng.randint(-6, 6)
        below = rng.random() < 0.5
        if below:
            lo = h + rng.randint(1, 4)
            hi = lo + rng.randint(1, 5)
            x_star = lo
        else:
            hi = h - rng.randint(1, 4)
            lo = hi - rng.randint(1, 5)
            x_star = hi
        value = (x_star - h) ** 2
        fexpr = _vertex_sq_str(h, 0)
        return _Case(
            problem_type="boundary_no_stationary_min",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ on $[{lo},{hi}]$ using first-order gates.",
                f"For convex ${fexpr}$ on $[{lo},{hi}]$, find the global minimum.",
                f"Use stationarity and boundary gates for $f(x)={fexpr}$ on $[{lo},{hi}]$.",
            ),
            steps=(
                f"D=[{lo},{hi}]",
                "f''(x)=2>=0",
                f"f'(x)=2x{_signed_term(-2 * h)}",
                f"f'(x)=0 -> x={h}",
                f"{h} notin D",
                f"x*={x_star}",
                f"f({x_star})={value}",
                f"min={value} at x={x_star}",
            ),
            answer=f"{value} at x={x_star}",
        )

    @staticmethod
    def _draw_flat_global_min(rng: random.Random) -> _Case:
        c = rng.randint(-9, 9)
        return _Case(
            problem_type="flat_global_min",
            question_templates=(
                f"Minimize $f(x)={c}$ on $R$ using first-order optimality.",
                f"Find all global minimizers of the convex function ${c}$.",
                f"Use the stationarity gate for the constant function $f(x)={c}$.",
            ),
            # The last line states the answer in the stage's answer form (`min=v at x=x*`
            # elsewhere): it used to end `argmin=R` and answer `c at every x`, a form the
            # trace never wrote (Q-DSL W3).
            steps=(f"f(x)={c}", "f''(x)=0>=0", "f'(x)=0", "grad=0 on R", "argmin=R", f"min={c} at every x"),
            answer=f"{c} at every x",
        )

    @staticmethod
    def _draw_fraction_stationary_global_min(rng: random.Random) -> _Case:
        a = rng.randint(1, 5)
        b = rng.choice([v for v in range(-8, 9) if v != 0])
        c = rng.randint(-6, 6)
        vertex = Fraction(-b, 2 * a)
        min_val = a * vertex * vertex + b * vertex + c
        fexpr = _quad_str(a, b, c)
        return _Case(
            problem_type="fraction_stationary_global_min",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ using first-order optimality.",
                f"Find the convex stationary optimum of ${fexpr}$.",
                f"Use $f'(x)=0$ to optimize ${fexpr}$ exactly.",
            ),
            steps=(
                f"f(x)={fexpr}",
                f"f''(x)={2 * a}>=0",
                f"f'(x)={2 * a}x{_signed_term(b)}",
                f"f'(x)=0 -> x={_fmt(vertex)}",
                f"f({_fmt(vertex)})={_fmt(min_val)}",
                f"min={_fmt(min_val)} at x={_fmt(vertex)}",
            ),
            answer=f"{_fmt(min_val)} at x={_fmt(vertex)}",
        )


@GeneratorRegistry.register("subgradient_lite_66_4")
class SubgradientLite66_4(_OptimizationBase):
    _spec = _Spec("66.4", tuple(_subgradient_cases()), _subgradient_cases)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "absolute_zero_subgradient": self._draw_absolute_zero_subgradient,
            "absolute_shift_subgradient": self._draw_absolute_shift_subgradient,
            "hinge_flat_subgradient": self._draw_hinge_flat_subgradient,
            "max_affine_subgradient": self._draw_max_affine_subgradient,
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        case = draws[selected](rng)
        return _problem(spec=self._spec, case=case, rng=rng)

    @staticmethod
    def _draw_absolute_zero_subgradient(rng: random.Random) -> _Case:
        c = rng.randint(1, 5)
        fexpr = "|x|" if c == 1 else f"{c}|x|"
        return _Case(
            problem_type="absolute_zero_subgradient",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ using the subgradient at $0$.",
                f"Use a subgradient gate to optimize ${fexpr}$.",
                f"Find the global minimum of ${fexpr}$ with a subgradient certificate.",
            ),
            steps=(f"f(x)={fexpr}", f"partial f(0)=[-{c},{c}]", f"0 in [-{c},{c}]", "min=0 at x=0"),
            answer="0 at x=0",
        )

    @staticmethod
    def _draw_absolute_shift_subgradient(rng: random.Random) -> _Case:
        c = rng.randint(1, 5)
        a = rng.randint(-6, 6)
        k = rng.randint(-6, 6)
        base = f"|{_shift_expr(a)}|" if c == 1 else f"{c}|{_shift_expr(a)}|"
        fexpr = base + _signed_term(k)
        return _Case(
            problem_type="absolute_shift_subgradient",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ using subgradients.",
                f"Use a subgradient gate to optimize ${fexpr}$.",
                f"Find the global minimum of ${fexpr}$ exactly.",
            ),
            steps=(
                f"f(x)={fexpr}",
                f"partial f({a})=[-{c},{c}]",
                f"0 in [-{c},{c}]",
                f"f({a})={k}",
                f"min={k} at x={a}",
            ),
            answer=f"{k} at x={a}",
        )

    @staticmethod
    def _draw_hinge_flat_subgradient(rng: random.Random) -> _Case:
        t = rng.randint(-4, 4)
        # The flat-region test point is t+1: one target per question (a drawn offset was
        # a hidden choice, 2026-11-06). The discarded draw keeps the stream.
        rng.randint(1, 4)
        sample = t + 1
        thr_expr = f"{t}-x" if t != 0 else "-x"
        fexpr = f"\\max(0,{thr_expr})"
        return _Case(
            problem_type="hinge_flat_subgradient",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ using subgradients.",
                f"Use a subgradient gate to find the minimum of the hinge ${fexpr}$.",
                f"Find the exact minimizer set for ${fexpr}$.",
            ),
            steps=(
                f"f(x)={fexpr}",
                f"x>={t} -> f(x)=0",
                f"partial f({sample})={{0}}",
                "0 in {0}",
                "min=0",
                f"argmin=[{t},infty)",
            ),
            answer=f"0 at x>={t}",
        )

    @staticmethod
    def _draw_max_affine_subgradient(rng: random.Random) -> _Case:
        b1 = rng.randint(-6, 6)
        b2 = rng.randint(-6, 6)
        x_star = Fraction(b2 - b1, 2)
        value = x_star + b1
        fexpr1 = _aff_str(1, b1)
        fexpr2 = _aff_str(-1, b2)
        return _Case(
            problem_type="max_affine_subgradient",
            question_templates=(
                f"Minimize $f(x)=\\max({fexpr1},{fexpr2})$ using subgradients.",
                f"Use the max-affine subgradient gate for $\\max({fexpr1},{fexpr2})$.",
                f"Find the global minimum of $\\max({fexpr1},{fexpr2})$ exactly.",
            ),
            steps=(
                f"f(x)=max({fexpr1},{fexpr2})",
                f"{fexpr1}={fexpr2} -> x={_fmt(x_star)}",
                f"partial f({_fmt(x_star)})=conv{{-1,1}}",
                f"partial f({_fmt(x_star)})=[-1,1]",
                "0 in [-1,1]",
                f"f({_fmt(x_star)})={_fmt(value)}",
                f"min={_fmt(value)} at x={_fmt(x_star)}",
            ),
            answer=f"{_fmt(value)} at x={_fmt(x_star)}",
        )


@GeneratorRegistry.register("projection_convex_sets_66_5")
class ProjectionConvexSets66_5(_OptimizationBase):
    _spec = _Spec("66.5", tuple(_projection_cases()), _projection_cases)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "interval_projection_left": self._draw_interval_projection_left,
            "box_projection": self._draw_box_projection,
            "line_projection": self._draw_line_projection,
            "hyperplane_projection": self._draw_hyperplane_projection,
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        case = draws[selected](rng)
        return _problem(spec=self._spec, case=case, rng=rng)

    @staticmethod
    def _draw_interval_projection_left(rng: random.Random) -> _Case:
        lo = rng.randint(-5, 5)
        hi = lo + rng.randint(1, 8)
        z = lo - rng.randint(1, 6)
        return _Case(
            problem_type="interval_projection_left",
            question_templates=(
                f"Project $z={z}$ onto the interval $[{lo},{hi}]$.",
                f"Find $\\Pi_{{[{lo},{hi}]}}({z})$.",
                f"Compute the Euclidean projection of ${z}$ onto $[{lo},{hi}]$.",
            ),
            steps=(f"D=[{lo},{hi}]", f"z={z}", f"clamp({z},{lo},{hi})={lo}", f"Pi_D(z)={lo}"),
            answer=f"{lo}",
        )

    @staticmethod
    def _draw_box_projection(rng: random.Random) -> _Case:
        x1 = rng.randint(-5, 4)
        x2 = x1 + rng.randint(1, 6)
        y1 = rng.randint(-5, 4)
        y2 = y1 + rng.randint(1, 6)
        while True:
            zx = rng.randint(x1 - 4, x2 + 4)
            zy = rng.randint(y1 - 4, y2 + 4)
            if zx < x1 or zx > x2 or zy < y1 or zy > y2:
                break
        px = min(max(zx, x1), x2)
        py = min(max(zy, y1), y2)
        return _Case(
            problem_type="box_projection",
            question_templates=(
                f"Project $z=({zx},{zy})$ onto the box $[{x1},{x2}]\\times[{y1},{y2}]$.",
                f"Find $\\Pi_D({zx},{zy})$ for $D=[{x1},{x2}]\\times[{y1},{y2}]$.",
                f"Compute the box projection of $({zx},{zy})$ onto $[{x1},{x2}]\\times[{y1},{y2}]$.",
            ),
            steps=(
                f"D=[{x1},{x2}]x[{y1},{y2}]",
                f"z=({zx},{zy})",
                f"clamp({zx},{x1},{x2})={px}",
                f"clamp({zy},{y1},{y2})={py}",
                f"Pi_D(z)=({px},{py})",
            ),
            answer=f"({px},{py})",
        )

    @staticmethod
    def _draw_line_projection(rng: random.Random) -> _Case:
        zx = rng.randint(-6, 6)
        zy = rng.randint(-6, 6)
        t = Fraction(zx + zy, 2)
        diff_x = zx - t
        diff_y = zy - t
        return _Case(
            problem_type="line_projection",
            question_templates=(
                f"Project $z=({zx},{zy})$ onto the line $x=y$.",
                f"Find the Euclidean projection of $({zx},{zy})$ onto $x=y$.",
                f"Compute $\\Pi_{{x=y}}({zx},{zy})$ exactly.",
            ),
            steps=(
                "D={x=y}",
                f"z=({zx},{zy})",
                # `({zx}+{zy})` fused a sign onto the operator when zy<0
                # (`(-6+-5)`); the second component is a signed term.
                f"t=({zx}{_signed(zy)})/2",
                f"t={_num(zx + zy)}÷2={_num(t)}",
                "p=(t,t)",
                f"p=({_num(t)},{_num(t)})",
                f"z-p=({zx}-{_paren(t)},{zy}-{_paren(t)})",
                f"z-p=({_num(diff_x)},{_num(diff_y)})",
                # Orthogonality used to be the constant string
                # "(z-p).(1,1)=0" -- printed whatever p was, so it could not
                # fail and verified nothing. Computed now: a wrong p gives a
                # non-zero dot product here.
                f"(z-p).(1,1)={_num(diff_x)}{_signed(diff_y)}={_num(diff_x + diff_y)}",
            ),
            answer=f"({_fmt(t)},{_fmt(t)})",
        )

    @staticmethod
    def _draw_hyperplane_projection(rng: random.Random) -> _Case:
        a = rng.randint(1, 3)
        b = rng.randint(1, 3)
        r = rng.randint(-6, 6)
        zx = rng.randint(-6, 6)
        zy = rng.randint(-6, 6)
        d = a * zx + b * zy - r
        aa = a * a + b * b
        scale = Fraction(d, aa)
        px = zx - scale * a
        py = zy - scale * b
        expr = _bilinear_str(a, b)
        return _Case(
            problem_type="hyperplane_projection",
            question_templates=(
                f"Project $z=({zx},{zy})$ onto the hyperplane ${expr}={r}$.",
                f"Find $\\Pi_D({zx},{zy})$ for $D=\\{{{expr}={r}\\}}$.",
                f"Compute the affine hyperplane projection of $({zx},{zy})$ onto ${expr}={r}$.",
            ),
            steps=(
                "D={" + expr + f"={r}" + "}",
                f"z=({zx},{zy})",
                f"a=({a},{b})",
                # p's two components used to debut inside `p=(px,py)` with only
                # `p=z-(d/aa)a` above them: nothing computed either one, and
                # they are the answer. Each is evaluated on its own line now.
                f"a.z={a}·{_paren(zx)}+{b}·{_paren(zy)}",
                f"a.z={_num(a * zx)}{_signed(b * zy)}={_num(a * zx + b * zy)}",
                f"a.z-r={_num(a * zx + b * zy)}-{_paren(r)}={_num(d)}",
                f"a.a={a}^2+{b}^2={aa}",
                f"s={_num(d)}÷{aa}={_num(scale)}",
                f"p_1={zx}-{_paren(scale)}·{a}={_num(px)}",
                f"p_2={zy}-{_paren(scale)}·{b}={_num(py)}",
                f"p=({_num(px)},{_num(py)})",
                # "p in D" was a constant string. Recomputing a.p and comparing
                # it to r is an independent identity a wrong p fails.
                f"a.p={a}·{_paren(px)}+{b}·{_paren(py)}={_num(a * px + b * py)}=r",
            ),
            answer=f"({_fmt(px)},{_fmt(py)})",
        )


@GeneratorRegistry.register("convex_optimization_assembly_66_6")
class ConvexOptimizationAssembly66_6(_OptimizationBase):
    _spec = _Spec("66.6", tuple(_convex_assembly_cases()), _convex_assembly_cases)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 1.0, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or rng.choice(self.problem_types)
        draws = {
            "assembly_convex_stationary": self._draw_assembly_convex_stationary,
            "assembly_convex_boundary": self._draw_assembly_convex_boundary,
            "assembly_abs_subgradient": self._draw_assembly_abs_subgradient,
            "assembly_empty_convex_domain": self._draw_assembly_empty_convex_domain,
        }
        if selected not in draws:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")
        case = draws[selected](rng)
        return _problem(spec=self._spec, case=case, rng=rng)

    @staticmethod
    def _draw_assembly_convex_stationary(rng: random.Random) -> _Case:
        a = rng.randint(1, 5)
        b = rng.choice([v for v in range(-8, 9) if v != 0])
        c = rng.randint(-6, 6)
        vertex = Fraction(-b, 2 * a)
        min_val = a * vertex * vertex + b * vertex + c
        fexpr = _quad_str(a, b, c)
        return _Case(
            problem_type="assembly_convex_stationary",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ over $R$.",
                f"Use convexity and stationarity to optimize ${fexpr}$.",
                f"Find the global minimum of the convex quadratic ${fexpr}$.",
            ),
            steps=(
                f"obj=f(x)={fexpr}",
                "D=R",
                f"f''(x)={2 * a}>=0",
                f"f'(x)={2 * a}x{_signed_term(b)}",
                f"f'(x)=0 -> x={_fmt(vertex)}",
                f"f({_fmt(vertex)})={_fmt(min_val)}",
                f"min={_fmt(min_val)} at x={_fmt(vertex)}",
            ),
            answer=f"{_fmt(min_val)} at x={_fmt(vertex)}",
        )

    @staticmethod
    def _draw_assembly_convex_boundary(rng: random.Random) -> _Case:
        h = rng.randint(-6, 6)
        below = rng.random() < 0.5
        if below:
            lo = h + rng.randint(1, 4)
            hi = lo + rng.randint(1, 5)
            nearest = lo
        else:
            hi = h - rng.randint(1, 4)
            lo = hi - rng.randint(1, 5)
            nearest = hi
        value = (nearest - h) ** 2
        fexpr = _vertex_sq_str(h, 0)
        return _Case(
            problem_type="assembly_convex_boundary",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ on $[{lo},{hi}]$.",
                f"Use convexity and projection to optimize ${fexpr}$ over $[{lo},{hi}]$.",
                f"Find the constrained convex minimum of ${fexpr}$ on $[{lo},{hi}]$.",
            ),
            steps=(
                f"obj=f(x)={fexpr}",
                f"D=[{lo},{hi}]",
                "f''(x)=2>=0",
                f"f'(x)=2x{_signed_term(-2 * h)}",
                f"f'(x)=0 -> x={h}",
                f"Pi_D({h})={nearest}",
                f"f({nearest})={value}",
                f"min={value} at x={nearest}",
            ),
            answer=f"{value} at x={nearest}",
        )

    @staticmethod
    def _draw_assembly_abs_subgradient(rng: random.Random) -> _Case:
        c = rng.randint(1, 4)
        a = rng.randint(-4, 4)
        lo = a - rng.randint(1, 5)
        hi = a + rng.randint(1, 5)
        fexpr = f"|{_shift_expr(a)}|" if c == 1 else f"{c}|{_shift_expr(a)}|"
        return _Case(
            problem_type="assembly_abs_subgradient",
            question_templates=(
                f"Minimize $f(x)={fexpr}$ on $[{lo},{hi}]$.",
                f"Use convexity and subgradients to optimize ${fexpr}$ over $[{lo},{hi}]$.",
                f"Find the constrained convex minimum of ${fexpr}$ on $[{lo},{hi}]$.",
            ),
            steps=(
                f"obj=f(x)={fexpr}",
                f"D=[{lo},{hi}]",
                "convex",
                f"partial f({a})=[-{c},{c}]",
                f"0 in [-{c},{c}]",
                f"{a} in D",
                f"f({a})=0",
                f"min=0 at x={a}",
            ),
            answer=f"0 at x={a}",
        )

    @staticmethod
    def _draw_assembly_empty_convex_domain(rng: random.Random) -> _Case:
        p = rng.randint(-5, 5)
        q = p - rng.randint(1, 6)
        return _Case(
            problem_type="assembly_empty_convex_domain",
            question_templates=(
                f"Minimize $f(x)=x^2$ over $D=\\{{x:x\\ge{p},x\\le{q}\\}}$.",
                f"Check feasibility before optimizing $x^2$ on $x\\ge{p},x\\le{q}$.",
                f"For $D=\\{{x:x\\ge{p},x\\le{q}\\}}$, decide the convex optimization status.",
            ),
            steps=(
                "obj=f(x)=x^2",
                f"D={{x:x>={p},x<={q}}}",
                f"gate:x>={p}",
                f"gate:x<={q}",
                "C={}",
                "opt=none",
            ),
            answer="no feasible x",
        )
