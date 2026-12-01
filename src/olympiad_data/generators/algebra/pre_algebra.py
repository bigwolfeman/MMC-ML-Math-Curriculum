"""
Pre-Algebra generators for Stage 5 of the curriculum.

Teaches variable substitution, equation solving, distribution, and
multi-step algebra.  The model has already mastered:
  - Integer arithmetic (stage 2)
  - Fractions (stage 3)
  - Decimals (stage 4)

CRITICAL rules (see generators/CLAUDE.md):
  - Scratchpads: PURE symbols — zero natural language.
  - Questions: use {{SOLVE_QUERY}} / {{COMPUTE_QUERY}} spin slots.
  - Comma formatting: all integers ≥ 1,000 use _fmt().
  - Generate x first, then construct the equation.
  - ~12% edge-case solutions, ~35% negative solutions.
  - Seeded RNG: _rng parameter.
"""

from __future__ import annotations

import math
import random
from typing import List, Optional, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_ARROW,
)

__all__ = [
    # Phase 1: Substitution
    "AlgSubLinearSmGenerator",
    "AlgSubLinearLgGenerator",
    "AlgSubQuadSmGenerator",
    "AlgSubQuadLgGenerator",
    # Phase 2: One-Step Equations
    "AlgOneAddSubSmGenerator",
    "AlgOneAddSubLgGenerator",
    "AlgOneMulDivSmGenerator",
    "AlgOneMulDivLgGenerator",
    # Phase 3: Two-Step
    "AlgTwoStepSmGenerator",
    "AlgTwoStepLgGenerator",
    # Phase 4: Both Sides
    "AlgBothSidesSmGenerator",
    "AlgBothSidesLgGenerator",
    # Phase 5: Distribution
    "AlgDistribSmGenerator",
    "AlgDistribLgGenerator",
    # Phase 6: Multi-Step Distribution
    "AlgMDistSingleSmGenerator",
    "AlgMDistSingleLgGenerator",
    "AlgMDistDoubleSmGenerator",
    "AlgMDistDoubleLgGenerator",
    # Phase 7: Fraction/Decimal Coefficients
    "AlgFracCoeffGenerator",
    "AlgDecCoeffGenerator",
]


# =============================================================================
# Shared helpers
# =============================================================================

def _fmt(n: int) -> str:
    """Format integer with commas (US style)."""
    return f"{n:,}"


EDGE_VALUES = [0, 1, -1, 10, -10, 99, 100, -100, 999, 1000, -1000,
               9999, 10000, -10000, 99999, -99999]


def _maybe_edge(rng: random.Random, lo: int, hi: int, prob: float = 0.12) -> Optional[int]:
    """With probability `prob`, return an edge case value in [lo, hi], else None."""
    if rng.random() < prob:
        valid = [e for e in EDGE_VALUES if lo <= e <= hi]
        if valid:
            return rng.choice(valid)
    return None


def _rand_x(rng: random.Random, lo: int, hi: int, allow_neg: bool = True) -> int:
    """Pick x, with edge case injection and optional negation."""
    edge = _maybe_edge(rng, -hi if allow_neg else lo, hi)
    if edge is not None:
        return edge
    x = rng.randint(lo, hi)
    if allow_neg and rng.random() < 0.35:
        x = -x
    return x


def _signed(n: int) -> str:
    """Return n as a LaTeX-safe signed string (uses proper minus for negatives)."""
    if n < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(n))}"
    return _fmt(n)


def _eq_lhs_linear(a: int, b: int) -> str:
    """Build LaTeX for the LHS of ax + b, normalizing a=±1 and b sign.

    Returns a string like:
        '3x + 7'  'x − 5'  '−2x'  '−x + 1'
    """
    # Coefficient part
    if a == 1:
        coeff = "x"
    elif a == -1:
        coeff = f"{SCRATCH_MINUS}x"
    elif a < 0:
        coeff = f"{SCRATCH_MINUS}{_fmt(abs(a))}x"
    else:
        coeff = f"{_fmt(a)}x"

    # Constant part
    if b == 0:
        return coeff
    elif b > 0:
        return f"{coeff} {SCRATCH_PLUS} {_fmt(b)}"
    else:
        return f"{coeff} {SCRATCH_MINUS} {_fmt(abs(b))}"


def _show_rhs(n: int) -> str:
    """Show n for the RHS of an equation, using proper minus."""
    if n < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(n))}"
    return _fmt(n)


def _paren_if_neg(n: int) -> str:
    """Show negative substitution values in parentheses."""
    s = _show_rhs(n)
    return f"({s})" if n < 0 else s


def _substituted_binomial(x: int, offset: int) -> str:
    """Show x substituted into x +/- offset without collapsing the binomial."""
    x_str = _show_rhs(x)
    if offset > 0:
        return f"{x_str} {SCRATCH_PLUS} {_fmt(offset)}"
    if offset < 0:
        return f"{x_str} {SCRATCH_MINUS} {_fmt(abs(offset))}"
    return x_str


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _select_problem_type(
    rng: random.Random,
    requested: Optional[str],
    problem_types: List[str],
) -> str:
    if requested in problem_types:
        return requested
    return rng.choice(problem_types)


def _edge_or_rand(
    rng: random.Random,
    lo: int,
    hi: int,
    *,
    allow_zero: bool = True,
    force_edge: bool = False,
) -> int:
    valid_edges = [value for value in EDGE_VALUES if lo <= value <= hi]
    if not allow_zero:
        valid_edges = [value for value in valid_edges if value != 0]
    if valid_edges and (force_edge or rng.random() < 0.45):
        return rng.choice(valid_edges)
    value = rng.randint(lo, hi)
    if not allow_zero:
        while value == 0:
            value = rng.randint(lo, hi)
    return value


def _choose_stage5_coeff(
    rng: random.Random,
    *,
    lo: int,
    hi: int,
    problem_type: str,
    allow_unit: bool = False,
) -> int:
    if "unit" in problem_type and allow_unit:
        return rng.choice([-1, 1])
    coeff = _edge_or_rand(rng, lo, hi, allow_zero=False, force_edge="boundary" in problem_type)
    if abs(coeff) == 1 and not allow_unit:
        coeff = 2 if coeff > 0 else -2
    if "negative" in problem_type and coeff > 0:
        coeff = -coeff
    elif "negative" not in problem_type and coeff < 0 and rng.random() < 0.75:
        coeff = -coeff
    return coeff


def _choose_stage5_offset(
    rng: random.Random,
    *,
    lo: int,
    hi: int,
    problem_type: str,
    allow_zero: bool = True,
) -> int:
    if "zero" in problem_type and allow_zero:
        return 0
    offset = _edge_or_rand(rng, lo, hi, allow_zero=allow_zero, force_edge="boundary" in problem_type)
    if "negative" in problem_type and offset > 0:
        offset = -offset
    elif "positive" in problem_type and offset < 0:
        offset = -offset
    if not allow_zero:
        while offset == 0:
            offset = rng.randint(lo, hi)
    return offset


# =============================================================================
# Phase 1: Substitution
# =============================================================================

def _sub_linear_steps(a: int, b: int, x: int) -> Tuple[ReasoningStep, ...]:
    """Build scratchpad steps for ax + b with x substituted."""
    steps = []
    # Step 1: restate x
    steps.append(_step(f"x = {_show_rhs(x)}", "restate"))

    ax = a * x
    # Step 2: multiply (skip if a=1 or a=-1)
    if abs(a) != 1:
        steps.append(_step(
            f"{_signed(a)} {SCRATCH_TIMES} {_show_rhs(x)} = {_show_rhs(ax)}",
            "multiply"
        ))
    else:
        ax = x if a == 1 else -x

    # Step 3: add constant (skip if b=0)
    result = ax + b
    if b == 0:
        # Arrow straight to result
        steps.append(_step(f"{SCRATCH_ARROW} {_show_rhs(ax)}", "result"))
    elif abs(a) == 1:
        # Combined: x + b = result (no separate multiply step shown)
        if b > 0:
            steps.append(_step(f"{_show_rhs(ax)} {SCRATCH_PLUS} {_fmt(b)} = {_show_rhs(result)}", "add"))
        else:
            steps.append(_step(f"{_show_rhs(ax)} {SCRATCH_MINUS} {_fmt(abs(b))} = {_show_rhs(result)}", "subtract"))
    else:
        if b > 0:
            steps.append(_step(f"{_show_rhs(ax)} {SCRATCH_PLUS} {_fmt(b)} = {_show_rhs(result)}", "add"))
        else:
            steps.append(_step(f"{_show_rhs(ax)} {SCRATCH_MINUS} {_fmt(abs(b))} = {_show_rhs(result)}", "subtract"))

    return tuple(steps)


def _sub_quad_steps(a: int, b: int, c: int, x: int) -> Tuple[ReasoningStep, ...]:
    """Build scratchpad steps for ax² + bx + c with x substituted."""
    steps = []
    steps.append(_step(f"x = {_show_rhs(x)}", "restate"))

    x2 = x * x
    ax2 = a * x2
    bx = b * x
    result = ax2 + bx + c

    # x² step
    steps.append(_step(f"x^2 = {_show_rhs(x2)}", "square"))

    # a * x² step (skip if |a|=1). For x ∈ {0, 1} we have x² == x, so the bare
    # ``{a} × {x2}`` line would be byte-identical to the b·x line when a == b;
    # keep the x² monomial explicit in that case to stay distinct.
    if abs(a) != 1:
        if x2 == x:
            a_mult = (
                f"{_signed(a)}x^2 {SCRATCH_ARROW} "
                f"{_signed(a)} {SCRATCH_TIMES} {_show_rhs(x2)} = {_show_rhs(ax2)}"
            )
        else:
            a_mult = f"{_signed(a)} {SCRATCH_TIMES} {_show_rhs(x2)} = {_show_rhs(ax2)}"
        steps.append(_step(a_mult, "multiply"))

    # b * x step (skip if b=0 or |b|=1, those are trivial)
    if b != 0 and abs(b) != 1:
        steps.append(_step(
            f"{_signed(b)} {SCRATCH_TIMES} {_show_rhs(x)} = {_show_rhs(bx)}",
            "multiply"
        ))

    # Final sum — only show if there are multiple terms
    parts = [_show_rhs(ax2)]
    if bx > 0:
        parts.append(f"{SCRATCH_PLUS} {_fmt(bx)}")
    elif bx < 0:
        parts.append(f"{SCRATCH_MINUS} {_fmt(abs(bx))}")

    if c > 0:
        parts.append(f"{SCRATCH_PLUS} {_fmt(c)}")
    elif c < 0:
        parts.append(f"{SCRATCH_MINUS} {_fmt(abs(c))}")

    if b != 0 or c != 0:
        sum_expr = " ".join(parts)
        steps.append(_step(f"{sum_expr} = {_show_rhs(result)}", "sum"))

    return tuple(steps)


@GeneratorRegistry.register("alg_sub_linear_sm")
class AlgSubLinearSmGenerator(ProblemGenerator):
    """5.1.1 — Variable substitution: ax + b, small."""

    @property
    def stage(self) -> str:
        return "5.1.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["sub_linear_sm"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        x = _rand_x(rng, -9, 9)
        a = rng.randint(1, 9)
        if rng.random() < 0.15:
            a = -a
        b = rng.randint(-9, 9)
        result = a * x + b
        question = f"{{{{COMPUTE_QUERY}}}} ${_eq_lhs_linear(a, b)}$, $x = {_show_rhs(x)}$?"
        steps = _sub_linear_steps(a, b, x)
        return Problem(
            question_template=question,
            answer=_show_rhs(result),
            numeric_answer=float(result),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _sub_linear_steps(
            problem_data["a"], problem_data["b"], problem_data["x"]
        )


@GeneratorRegistry.register("alg_sub_linear_lg")
class AlgSubLinearLgGenerator(ProblemGenerator):
    """5.1.2 — Variable substitution: ax + b, large."""

    @property
    def stage(self) -> str:
        return "5.1.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["sub_linear_lg"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        x = _rand_x(rng, -99, 99)
        a = rng.randint(2, 99)
        if rng.random() < 0.15:
            a = -a
        b = rng.randint(-99, 99)
        result = a * x + b
        question = f"{{{{COMPUTE_QUERY}}}} ${_eq_lhs_linear(a, b)}$, $x = {_show_rhs(x)}$?"
        steps = _sub_linear_steps(a, b, x)
        return Problem(
            question_template=question,
            answer=_show_rhs(result),
            numeric_answer=float(result),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _sub_linear_steps(
            problem_data["a"], problem_data["b"], problem_data["x"]
        )


@GeneratorRegistry.register("alg_sub_quad_sm")
class AlgSubQuadSmGenerator(ProblemGenerator):
    """5.1.3 — Variable substitution: ax² + bx + c, small."""

    @property
    def stage(self) -> str:
        return "5.1.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "sub_quad_sm_general",
            "sub_quad_sm_zero_x",
            "sub_quad_sm_zero_linear",
            "sub_quad_sm_zero_const",
            "sub_quad_sm_negative_a",
            "sub_quad_sm_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        x = 0 if "zero_x" in problem_type else _edge_or_rand(rng, -9, 9, force_edge="boundary" in problem_type)
        a = _choose_stage5_coeff(rng, lo=1, hi=9, problem_type=problem_type, allow_unit=True)
        b = 0 if "zero_linear" in problem_type else _choose_stage5_offset(rng, lo=-9, hi=9, problem_type=problem_type)
        c = 0 if "zero_const" in problem_type else _choose_stage5_offset(rng, lo=-9, hi=9, problem_type=problem_type)
        result = a * x * x + b * x + c

        # Build equation display
        lhs = _quad_lhs(a, b, c)
        question = f"{{{{COMPUTE_QUERY}}}} ${lhs}$, $x = {_show_rhs(x)}$?"
        steps = _sub_quad_steps(a, b, c, x)
        return Problem(
            question_template=question,
            answer=_show_rhs(result),
            numeric_answer=float(result),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _sub_quad_steps(
            problem_data["a"], problem_data["b"], problem_data["c"], problem_data["x"]
        )


@GeneratorRegistry.register("alg_sub_quad_lg")
class AlgSubQuadLgGenerator(ProblemGenerator):
    """5.1.4 — Variable substitution: ax² + bx + c, large."""

    @property
    def stage(self) -> str:
        return "5.1.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "sub_quad_lg_general",
            "sub_quad_lg_zero_x",
            "sub_quad_lg_zero_linear",
            "sub_quad_lg_zero_const",
            "sub_quad_lg_negative_a",
            "sub_quad_lg_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        x = 0 if "zero_x" in problem_type else _edge_or_rand(rng, -100, 100, force_edge="boundary" in problem_type)
        a = _choose_stage5_coeff(rng, lo=1, hi=20, problem_type=problem_type, allow_unit=True)
        b = 0 if "zero_linear" in problem_type else _choose_stage5_offset(rng, lo=-99, hi=99, problem_type=problem_type)
        c = 0 if "zero_const" in problem_type else _choose_stage5_offset(rng, lo=-999, hi=999, problem_type=problem_type)
        result = a * x * x + b * x + c

        lhs = _quad_lhs(a, b, c)
        question = f"{{{{COMPUTE_QUERY}}}} ${lhs}$, $x = {_show_rhs(x)}$?"
        steps = _sub_quad_steps(a, b, c, x)
        return Problem(
            question_template=question,
            answer=_show_rhs(result),
            numeric_answer=float(result),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _sub_quad_steps(
            problem_data["a"], problem_data["b"], problem_data["c"], problem_data["x"]
        )


def _quad_lhs(a: int, b: int, c: int) -> str:
    """Build quadratic expression ax² + bx + c for display."""
    # a term
    if a == 1:
        a_term = "x^2"
    elif a == -1:
        a_term = f"{SCRATCH_MINUS}x^2"
    elif a < 0:
        a_term = f"{SCRATCH_MINUS}{_fmt(abs(a))}x^2"
    else:
        a_term = f"{_fmt(a)}x^2"

    # b term
    if b == 0:
        b_term = ""
    elif b == 1:
        b_term = f" {SCRATCH_PLUS} x"
    elif b == -1:
        b_term = f" {SCRATCH_MINUS} x"
    elif b > 0:
        b_term = f" {SCRATCH_PLUS} {_fmt(b)}x"
    else:
        b_term = f" {SCRATCH_MINUS} {_fmt(abs(b))}x"

    # c term
    if c == 0:
        c_term = ""
    elif c > 0:
        c_term = f" {SCRATCH_PLUS} {_fmt(c)}"
    else:
        c_term = f" {SCRATCH_MINUS} {_fmt(abs(c))}"

    return f"{a_term}{b_term}{c_term}"


# =============================================================================
# Phase 2: One-Step Equations
# =============================================================================

def _addsub_steps(eq_type: str, x: int, a: int, b: int) -> Tuple[ReasoningStep, ...]:
    """
    Build scratchpad for one-step add/sub equations.
    eq_type: 'x+a', 'x-a', 'a+x', 'a-x'
    x: solution, a: constant, b: RHS
    """
    steps = []
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS

    if eq_type == "x+a":
        lhs = f"x {p} {_fmt(a)} = {_show_rhs(b)}"
        iso = f"x = {_show_rhs(b)} {m} {_fmt(a)}"
    elif eq_type == "x-a":
        lhs = f"x {m} {_fmt(a)} = {_show_rhs(b)}"
        iso = f"x = {_show_rhs(b)} {p} {_fmt(a)}"
    elif eq_type == "a+x":
        lhs = f"{_fmt(a)} {p} x = {_show_rhs(b)}"
        iso = f"x = {_show_rhs(b)} {m} {_fmt(a)}"
    else:  # a-x
        lhs = f"{_fmt(a)} {m} x = {_show_rhs(b)}"
        iso = f"x = {_fmt(a)} {m} {_show_rhs(b)}"

    steps.append(_step(lhs, "restate"))
    steps.append(_step(iso, "isolate"))
    steps.append(_step(f"x = {_show_rhs(x)}", "result"))
    if eq_type == "x+a":
        check_lhs = f"{_show_rhs(x)} {p} {_fmt(a)}"
    elif eq_type == "x-a":
        check_lhs = f"{_show_rhs(x)} {m} {_fmt(a)}"
    elif eq_type == "a+x":
        check_lhs = f"{_fmt(a)} {p} {_paren_if_neg(x)}"
    else:
        check_lhs = f"{_fmt(a)} {m} {_paren_if_neg(x)}"
    steps.append(_step(f"{check_lhs} = {_show_rhs(b)}", "check"))
    return tuple(steps)


@GeneratorRegistry.register("alg_one_addsub_sm")
class AlgOneAddSubSmGenerator(ProblemGenerator):
    """5.2.1 — One-step add/sub equations, small."""

    @property
    def stage(self) -> str:
        return "5.2.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "one_addsub_sm_x_plus",
            "one_addsub_sm_x_minus",
            "one_addsub_sm_const_plus",
            "one_addsub_sm_const_minus",
            "one_addsub_sm_zero_rhs",
            "one_addsub_sm_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        x = _edge_or_rand(rng, -999, 999, force_edge="boundary" in problem_type)
        a = _edge_or_rand(rng, 1, 999, allow_zero=False, force_edge="boundary" in problem_type)
        if "zero_rhs" in problem_type:
            eq_type = rng.choice(["x+a", "x-a", "a+x", "a-x"])
            if eq_type in {"x+a", "a+x"}:
                a = abs(x)
                if x > 0:
                    x = -x
            elif eq_type == "x-a":
                a = x
                if a <= 0:
                    a = abs(a) or 1
                    x = a
            else:
                a = x
                if a <= 0:
                    a = abs(a) or 1
                    x = a
        elif problem_type.endswith("x_plus"):
            eq_type = "x+a"
        elif problem_type.endswith("x_minus"):
            eq_type = "x-a"
        elif problem_type.endswith("const_plus"):
            eq_type = "a+x"
        elif problem_type.endswith("const_minus"):
            eq_type = "a-x"
        else:
            eq_type = rng.choice(["x+a", "x-a", "a+x", "a-x"])

        if eq_type == "x+a":
            b = x + a
        elif eq_type == "x-a":
            b = x - a
        elif eq_type == "a+x":
            b = a + x
        else:  # a-x
            b = a - x

        steps = _addsub_steps(eq_type, x, a, b)
        # Build question equation string
        m = SCRATCH_MINUS
        p = SCRATCH_PLUS
        if eq_type == "x+a":
            eq_str = f"x {p} {_fmt(a)} = {_show_rhs(b)}"
        elif eq_type == "x-a":
            eq_str = f"x {m} {_fmt(a)} = {_show_rhs(b)}"
        elif eq_type == "a+x":
            eq_str = f"{_fmt(a)} {p} x = {_show_rhs(b)}"
        else:
            eq_str = f"{_fmt(a)} {m} x = {_show_rhs(b)}"

        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _addsub_steps(
            problem_data["eq_type"], problem_data["x"],
            problem_data["a"], problem_data["b"]
        )


@GeneratorRegistry.register("alg_one_addsub_lg")
class AlgOneAddSubLgGenerator(ProblemGenerator):
    """5.2.2 — One-step add/sub equations, large."""

    @property
    def stage(self) -> str:
        return "5.2.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "one_addsub_lg_x_plus",
            "one_addsub_lg_x_minus",
            "one_addsub_lg_const_plus",
            "one_addsub_lg_const_minus",
            "one_addsub_lg_zero_rhs",
            "one_addsub_lg_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        # Large: x mostly positive big numbers, ~35% negative
        edge = _maybe_edge(rng, 1000, 99999, prob=0.55 if "boundary" in problem_type else 0.12)
        if edge is not None:
            x = edge if rng.random() > 0.35 else -edge
        else:
            x = rng.randint(1000, 99999)
            if rng.random() < 0.35:
                x = -x
        a = _edge_or_rand(rng, 1, 9999, allow_zero=False, force_edge="boundary" in problem_type)
        if "zero_rhs" in problem_type:
            eq_type = rng.choice(["x+a", "x-a", "a+x", "a-x"])
            if eq_type in {"x+a", "a+x"}:
                a = abs(x)
                if x > 0:
                    x = -x
            elif eq_type == "x-a":
                a = abs(x)
                x = a
            else:
                a = abs(x)
                x = a
        elif problem_type.endswith("x_plus"):
            eq_type = "x+a"
        elif problem_type.endswith("x_minus"):
            eq_type = "x-a"
        elif problem_type.endswith("const_plus"):
            eq_type = "a+x"
        elif problem_type.endswith("const_minus"):
            eq_type = "a-x"
        else:
            eq_type = rng.choice(["x+a", "x-a", "a+x", "a-x"])

        if eq_type == "x+a":
            b = x + a
        elif eq_type == "x-a":
            b = x - a
        elif eq_type == "a+x":
            b = a + x
        else:
            b = a - x

        steps = _addsub_steps(eq_type, x, a, b)
        m = SCRATCH_MINUS
        p = SCRATCH_PLUS
        if eq_type == "x+a":
            eq_str = f"x {p} {_fmt(a)} = {_show_rhs(b)}"
        elif eq_type == "x-a":
            eq_str = f"x {m} {_fmt(a)} = {_show_rhs(b)}"
        elif eq_type == "a+x":
            eq_str = f"{_fmt(a)} {p} x = {_show_rhs(b)}"
        else:
            eq_str = f"{_fmt(a)} {m} x = {_show_rhs(b)}"

        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _addsub_steps(
            problem_data["eq_type"], problem_data["x"],
            problem_data["a"], problem_data["b"]
        )


def _muldiv_steps(eq_type: str, x: int, a: int, b: int) -> Tuple[ReasoningStep, ...]:
    """
    Build scratchpad for one-step mul/div equations.
    eq_type: 'ax', 'x/a', 'a/x'
    x: solution, a: coefficient/dividend, b: RHS
    """
    steps = []
    m = SCRATCH_MINUS
    d = SCRATCH_DIV
    t = SCRATCH_TIMES

    if eq_type == "ax":
        # ax = b → x = b ÷ a
        a_disp = f"{m}{_fmt(abs(a))}" if a < 0 else _fmt(a)
        lhs = f"{a_disp}x = {_show_rhs(b)}"
        if a < 0:
            iso = f"x = {_show_rhs(b)} {d} ({m}{_fmt(abs(a))})"
        else:
            iso = f"x = {_show_rhs(b)} {d} {_fmt(a)}"
    elif eq_type == "a/x":
        # a ÷ x = b → x = a ÷ b
        lhs = f"{_show_rhs(a)} {d} x = {_show_rhs(b)}"
        if b < 0:
            iso = f"x = {_show_rhs(a)} {d} ({m}{_fmt(abs(b))})"
        else:
            iso = f"x = {_show_rhs(a)} {d} {_fmt(b)}"
    else:
        # x ÷ a = b → x = b × a
        a_disp = f"({m}{_fmt(abs(a))})" if a < 0 else _fmt(a)
        lhs = f"x {d} {a_disp} = {_show_rhs(b)}"
        iso = f"x = {_show_rhs(b)} {t} {a_disp}"

    steps.append(_step(lhs, "restate"))
    steps.append(_step(iso, "isolate"))
    steps.append(_step(f"x = {_show_rhs(x)}", "result"))
    if eq_type == "ax":
        check_lhs = f"{_paren_if_neg(a)} {t} {_paren_if_neg(x)}"
    elif eq_type == "a/x":
        check_lhs = f"{_show_rhs(a)} {d} {_paren_if_neg(x)}"
    else:
        check_lhs = f"{_show_rhs(x)} {d} {_paren_if_neg(a)}"
    steps.append(_step(f"{check_lhs} = {_show_rhs(b)}", "check"))
    return tuple(steps)


@GeneratorRegistry.register("alg_one_muldiv_sm")
class AlgOneMulDivSmGenerator(ProblemGenerator):
    """5.2.3 — One-step mul/div equations, small."""

    @property
    def stage(self) -> str:
        return "5.2.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "one_muldiv_sm_ax",
            "one_muldiv_sm_x_over_a",
            "one_muldiv_sm_a_over_x",
            "one_muldiv_sm_negative",
            "one_muldiv_sm_unit",
            "one_muldiv_sm_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        a = _choose_stage5_coeff(
            rng,
            lo=1,
            hi=12,
            problem_type=problem_type,
            allow_unit="unit" in problem_type,
        )
        if problem_type.endswith("ax") or "negative" in problem_type or "unit" in problem_type:
            eq_type = "ax"
        elif problem_type.endswith("x_over_a"):
            eq_type = "x/a"
        elif problem_type.endswith("a_over_x"):
            eq_type = "a/x"
        else:
            eq_type = rng.choice(["ax", "x/a", "a/x"])

        if eq_type == "ax":
            x = _edge_or_rand(
                rng,
                -999 // max(1, abs(a)),
                999 // max(1, abs(a)),
                force_edge="boundary" in problem_type,
            )
            b = a * x
        elif eq_type == "a/x":
            # a ÷ x = b → pick x (nonzero), pick b, compute a = b*x
            x = _edge_or_rand(rng, 1, 99, allow_zero=False, force_edge="boundary" in problem_type)
            if x == 0:
                x = 1
            b = _choose_stage5_coeff(rng, lo=1, hi=12, problem_type=problem_type, allow_unit=True)
            if "negative" not in problem_type and rng.random() < 0.3:
                b = -b
            a = b * x  # so a/x = b exactly
        else:
            # x ÷ a = b, pick b (quotient), then x = a*b
            b = _edge_or_rand(rng, -99, 99, force_edge="boundary" in problem_type)
            x = a * b  # so x ÷ a = b exactly

        steps = _muldiv_steps(eq_type, x, a, b)
        eq_str = steps[0].content.strip("$")

        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _muldiv_steps(
            problem_data["eq_type"], problem_data["x"],
            problem_data["a"], problem_data["b"]
        )


@GeneratorRegistry.register("alg_one_muldiv_lg")
class AlgOneMulDivLgGenerator(ProblemGenerator):
    """5.2.4 — One-step mul/div equations, large."""

    @property
    def stage(self) -> str:
        return "5.2.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "one_muldiv_lg_ax",
            "one_muldiv_lg_x_over_a",
            "one_muldiv_lg_a_over_x",
            "one_muldiv_lg_negative",
            "one_muldiv_lg_unit",
            "one_muldiv_lg_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        a = _choose_stage5_coeff(
            rng,
            lo=1,
            hi=99,
            problem_type=problem_type,
            allow_unit="unit" in problem_type,
        )
        if problem_type.endswith("ax") or "negative" in problem_type or "unit" in problem_type:
            eq_type = "ax"
        elif problem_type.endswith("x_over_a"):
            eq_type = "x/a"
        elif problem_type.endswith("a_over_x"):
            eq_type = "a/x"
        else:
            eq_type = rng.choice(["ax", "x/a", "a/x"])

        if eq_type == "ax":
            x_abs = _edge_or_rand(
                rng,
                1000,
                max(1000, 99999 // max(1, abs(a))),
                allow_zero=False,
                force_edge="boundary" in problem_type,
            )
            x = x_abs if rng.random() > 0.35 else -x_abs
            b = a * x
        elif eq_type == "a/x":
            # a ÷ x = b → pick x (large), pick b, compute a = b*x
            x_abs = _edge_or_rand(rng, 1000, 99999, allow_zero=False, force_edge="boundary" in problem_type)
            x = x_abs if rng.random() > 0.35 else -x_abs
            if x == 0:
                x = 1000
            b = _choose_stage5_coeff(rng, lo=1, hi=99, problem_type=problem_type, allow_unit=True)
            if "negative" not in problem_type and rng.random() < 0.3:
                b = -b
            a = b * x
        else:
            b_abs = _edge_or_rand(rng, 1000, 9999, allow_zero=False, force_edge="boundary" in problem_type)
            b = b_abs if rng.random() > 0.35 else -b_abs
            x = a * b

        steps = _muldiv_steps(eq_type, x, a, b)
        eq_str = steps[0].content.strip("$")

        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _muldiv_steps(
            problem_data["eq_type"], problem_data["x"],
            problem_data["a"], problem_data["b"]
        )


# =============================================================================
# Phase 3: Two-Step Equations (ax + b = c)
# =============================================================================

def _two_step_eq_str(a: int, b: int, c: int) -> str:
    """Build equation string for ax + b = c display."""
    lhs = _eq_lhs_linear(a, b)
    return f"{lhs} = {_show_rhs(c)}"


def _two_step_steps(a: int, b: int, c: int, x: int) -> Tuple[ReasoningStep, ...]:
    """Build scratchpad for ax + b = c."""
    steps = []
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS
    d = SCRATCH_DIV

    eq_str = _two_step_eq_str(a, b, c)
    steps.append(_step(eq_str, "restate"))

    # Keep the unit coefficient explicit ("1x") through the isolate/simplify
    # lines. Otherwise, for a = 1 the simplify line ``x = value`` and the result
    # line ``x = value`` are byte-identical (cb == x when a == 1).
    isolated_lhs = "1x" if a == 1 else _eq_lhs_linear(a, 0)

    # Isolate ax: c - b
    cb = c - b
    if b > 0:
        # ax + b = c → ax = c - b
        steps.append(_step(
            f"{isolated_lhs} = {_show_rhs(c)} {m} {_fmt(b)}",
            "subtract"
        ))
    elif b < 0:
        # ax - |b| = c → ax = c + |b|
        steps.append(_step(
            f"{isolated_lhs} = {_show_rhs(c)} {p} {_fmt(abs(b))}",
            "add"
        ))
    # if b == 0, skip this step

    if b != 0:
        steps.append(_step(f"{isolated_lhs} = {_show_rhs(cb)}", "simplify"))

    # Divide by a
    a_disp = f"({m}{_fmt(abs(a))})" if a < 0 else _fmt(a)
    steps.append(_step(f"x = {_show_rhs(cb)} {d} {a_disp}", "divide"))
    steps.append(_step(f"x = {_show_rhs(x)}", "result"))
    steps.append(_step(f"{_show_rhs(a * x)} {p if b >= 0 else m} {_fmt(abs(b))} = {_show_rhs(c)}", "check"))
    return tuple(steps)


@GeneratorRegistry.register("alg_two_step_sm")
class AlgTwoStepSmGenerator(ProblemGenerator):
    """5.3.1 — Two-step equations, small."""

    @property
    def stage(self) -> str:
        return "5.3.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "two_step_sm_positive_coeff",
            "two_step_sm_negative_coeff",
            "two_step_sm_zero_const",
            "two_step_sm_unit_coeff",
            "two_step_sm_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        x = _edge_or_rand(rng, -999, 999, force_edge="boundary" in problem_type)
        a = _choose_stage5_coeff(
            rng,
            lo=1,
            hi=12,
            problem_type=problem_type,
            allow_unit="unit_coeff" in problem_type,
        )
        b = 0 if "zero_const" in problem_type else _choose_stage5_offset(rng, lo=-99, hi=99, problem_type=problem_type)
        # A unit coefficient with a zero constant is already solved (``x = c``):
        # the restate and result lines would be identical. Force a real step.
        if "unit_coeff" in problem_type and b == 0:
            b = rng.choice([-1, 1]) * rng.randint(1, 99)
        c = a * x + b

        # Occasionally flip: b + ax = c
        if rng.random() < 0.2 and b > 0:
            eq_str = f"{_fmt(b)} {SCRATCH_PLUS} {_eq_lhs_linear(a, 0)} = {_show_rhs(c)}"
        else:
            eq_str = _two_step_eq_str(a, b, c)

        steps = _two_step_steps(a, b, c, x)
        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _two_step_steps(
            problem_data["a"], problem_data["b"], problem_data["c"], problem_data["x"]
        )


@GeneratorRegistry.register("alg_two_step_lg")
class AlgTwoStepLgGenerator(ProblemGenerator):
    """5.3.2 — Two-step equations, large."""

    @property
    def stage(self) -> str:
        return "5.3.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "two_step_lg_positive_coeff",
            "two_step_lg_negative_coeff",
            "two_step_lg_zero_const",
            "two_step_lg_unit_coeff",
            "two_step_lg_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        a = _choose_stage5_coeff(
            rng,
            lo=1,
            hi=99,
            problem_type=problem_type,
            allow_unit="unit_coeff" in problem_type,
        )
        x_abs = _edge_or_rand(
            rng,
            1000,
            max(1000, 99999 // max(1, abs(a))),
            allow_zero=False,
            force_edge="boundary" in problem_type,
        )
        x = x_abs if rng.random() > 0.35 else -x_abs
        b = 0 if "zero_const" in problem_type else _choose_stage5_offset(rng, lo=-999, hi=999, problem_type=problem_type)
        # A unit coefficient with a zero constant is already solved (``x = c``):
        # the restate and result lines would be identical. Force a real step.
        if "unit_coeff" in problem_type and b == 0:
            b = rng.choice([-1, 1]) * rng.randint(1, 999)
        c = a * x + b

        eq_str = _two_step_eq_str(a, b, c)
        steps = _two_step_steps(a, b, c, x)
        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _two_step_steps(
            problem_data["a"], problem_data["b"], problem_data["c"], problem_data["x"]
        )


# =============================================================================
# Phase 4: Variables on Both Sides (ax + b = cx + d)
# =============================================================================

def _both_sides_steps(a: int, b: int, c: int, d: int, x: int) -> Tuple[ReasoningStep, ...]:
    """
    Build scratchpad for ax + b = cx + d.
    Net coefficient = a - c (positive).
    """
    steps = []
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS
    d_sym = SCRATCH_DIV

    lhs = _eq_lhs_linear(a, b)
    rhs = _eq_lhs_linear(c, d)
    steps.append(_step(f"{lhs} = {rhs}", "restate"))

    # Collect x terms: (a-c)x = d - b
    net_coeff = a - c
    net_const = d - b

    # Show collection: ax - cx = d - b  (subtract cx from both, subtract b from both)
    if b > 0:
        const_step = f"{_show_rhs(d)} {m} {_fmt(b)}"
    elif b < 0:
        const_step = f"{_show_rhs(d)} {p} {_fmt(abs(b))}"
    else:
        const_step = f"{_show_rhs(d)}"

    if c > 0:
        coeff_collect = f"{_eq_lhs_linear(a, 0)} {m} {_eq_lhs_linear(c, 0)} = {const_step}"
    else:
        coeff_collect = f"{_eq_lhs_linear(a, 0)} {p} {_eq_lhs_linear(abs(c), 0)} = {const_step}"

    steps.append(_step(coeff_collect, "collect"))

    if abs(net_coeff) == 1:
        # x = net_const directly (or -x = net_const → x = -net_const)
        steps.append(_step(f"x = {_show_rhs(x)}", "result"))
    else:
        steps.append(_step(f"{_eq_lhs_linear(net_coeff, 0)} = {_show_rhs(net_const)}", "simplify"))
        nc_disp = f"({m}{_fmt(abs(net_coeff))})" if net_coeff < 0 else _fmt(net_coeff)
        steps.append(_step(f"x = {_show_rhs(net_const)} {d_sym} {nc_disp}", "divide"))
        steps.append(_step(f"x = {_show_rhs(x)}", "result"))
    left_val = a * x + b
    right_val = c * x + d
    steps.append(_step(f"{_show_rhs(left_val)} = {_show_rhs(right_val)}", "check"))
    return tuple(steps)


@GeneratorRegistry.register("alg_both_sides_sm")
class AlgBothSidesSmGenerator(ProblemGenerator):
    """5.4.1 — Variables on both sides, small."""

    @property
    def stage(self) -> str:
        return "5.4.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "both_sides_sm_net_positive",
            "both_sides_sm_net_negative",
            "both_sides_sm_unit_net",
            "both_sides_sm_zero_const",
            "both_sides_sm_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        x = _edge_or_rand(rng, -999, 999, force_edge="boundary" in problem_type)
        if "unit_net" in problem_type:
            c = rng.randint(1, 14)
            a = c + rng.choice([-1, 1])
            if a == 0:
                a = 2
                c = 1
        elif "net_negative" in problem_type:
            a = rng.randint(1, 12)
            c = rng.randint(a + 1, 16)
        else:
            a = rng.randint(2, 16)
            c = rng.randint(1, a - 1)
        b = 0 if "zero_const" in problem_type else _choose_stage5_offset(rng, lo=-50, hi=50, problem_type=problem_type)
        d = a * x + b - c * x  # d = (a-c)*x + b

        lhs_str = f"{_eq_lhs_linear(a, b)} = {_eq_lhs_linear(c, d)}"

        steps = _both_sides_steps(a, b, c, d, x)
        question = f"{{{{SOLVE_QUERY}}}} ${lhs_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _both_sides_steps(
            problem_data["a"], problem_data["b"],
            problem_data["c"], problem_data["d"], problem_data["x"]
        )


@GeneratorRegistry.register("alg_both_sides_lg")
class AlgBothSidesLgGenerator(ProblemGenerator):
    """5.4.2 — Variables on both sides, large."""

    @property
    def stage(self) -> str:
        return "5.4.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "both_sides_lg_net_positive",
            "both_sides_lg_net_negative",
            "both_sides_lg_unit_net",
            "both_sides_lg_zero_const",
            "both_sides_lg_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        if "unit_net" in problem_type:
            c = rng.randint(1, 49)
            a = c + rng.choice([-1, 1])
            if a == 0:
                a = 2
                c = 1
        elif "net_negative" in problem_type:
            a = rng.randint(1, 45)
            c = rng.randint(a + 1, 55)
        else:
            a = rng.randint(2, 55)
            c = rng.randint(1, a - 1)
        x_abs = _edge_or_rand(
            rng,
            1000,
            max(1000, 99999 // max(1, abs(a))),
            allow_zero=False,
            force_edge="boundary" in problem_type,
        )
        x = x_abs if rng.random() > 0.35 else -x_abs
        b = 0 if "zero_const" in problem_type else _choose_stage5_offset(rng, lo=-999, hi=999, problem_type=problem_type)
        d = a * x + b - c * x

        lhs_str = f"{_eq_lhs_linear(a, b)} = {_eq_lhs_linear(c, d)}"
        steps = _both_sides_steps(a, b, c, d, x)
        question = f"{{{{SOLVE_QUERY}}}} ${lhs_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _both_sides_steps(
            problem_data["a"], problem_data["b"],
            problem_data["c"], problem_data["d"], problem_data["x"]
        )


# =============================================================================
# Phase 5: Distribution  a(x + b) = c
# =============================================================================

def _distrib_steps(a: int, b: int, c: int, x: int) -> Tuple[ReasoningStep, ...]:
    """Scratchpad for a(x + b) = c."""
    steps = []
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS
    d_sym = SCRATCH_DIV

    # Show original equation
    b_disp = f"{m} {_fmt(abs(b))}" if b < 0 else f"{p} {_fmt(b)}"
    paren_inner = f"x {b_disp}" if b != 0 else "x"
    steps.append(_step(f"{_show_rhs(a)}({paren_inner}) = {_show_rhs(c)}", "restate"))

    # Distribute
    ab = a * b
    expanded_lhs = (
        f"{_eq_lhs_linear(a, 0)} {p} 0"
        if ab == 0
        else _eq_lhs_linear(a, ab)
    )
    steps.append(_step(f"{expanded_lhs} = {_show_rhs(c)}", "distribute"))

    # Isolate ax
    cx = c - ab
    # Keep the unit coefficient explicit until the divide step. Otherwise the
    # simplify and result lines are both exactly ``x = value`` for a = 1.
    isolated_lhs = "1x" if a == 1 else _eq_lhs_linear(a, 0)
    if ab > 0:
        steps.append(_step(f"{isolated_lhs} = {_show_rhs(c)} {m} {_fmt(ab)}", "subtract"))
    elif ab < 0:
        steps.append(_step(f"{isolated_lhs} = {_show_rhs(c)} {p} {_fmt(abs(ab))}", "add"))
    else:
        steps.append(_step(f"{isolated_lhs} = {_show_rhs(c)} {m} 0", "subtract"))
    steps.append(_step(f"{isolated_lhs} = {_show_rhs(cx)}", "simplify"))

    # Divide
    a_disp = f"({m}{_fmt(abs(a))})" if a < 0 else _fmt(a)
    steps.append(_step(f"x = {_show_rhs(cx)} {d_sym} {a_disp}", "divide"))
    steps.append(_step(f"x = {_show_rhs(x)}", "result"))
    steps.append(_step(f"{_show_rhs(a)}({_substituted_binomial(x, b)}) = {_show_rhs(c)}", "check"))
    return tuple(steps)


def _distrib_question(a: int, b: int, c: int) -> str:
    """Build display string for a(x ± b) = c."""
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS
    if b > 0:
        inner = f"x {p} {_fmt(b)}"
    elif b < 0:
        inner = f"x {m} {_fmt(abs(b))}"
    else:
        inner = "x"
    return f"{_show_rhs(a)}({inner}) = {_show_rhs(c)}"


@GeneratorRegistry.register("alg_distrib_sm")
class AlgDistribSmGenerator(ProblemGenerator):
    """5.5.1 — Distribution equations, small."""

    @property
    def stage(self) -> str:
        return "5.5.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "distrib_sm_positive_offset",
            "distrib_sm_negative_offset",
            "distrib_sm_negative_factor",
            "distrib_sm_zero_offset",
            "distrib_sm_unit_factor",
            "distrib_sm_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        x = _edge_or_rand(rng, -999, 999, force_edge="boundary" in problem_type)
        a = _choose_stage5_coeff(
            rng,
            lo=1,
            hi=12,
            problem_type=problem_type,
            allow_unit="unit_factor" in problem_type,
        )
        b = _choose_stage5_offset(
            rng,
            lo=-20,
            hi=20,
            problem_type=problem_type,
            allow_zero="zero_offset" in problem_type,
        )
        c = a * (x + b)

        eq_str = _distrib_question(a, b, c)
        steps = _distrib_steps(a, b, c, x)
        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _distrib_steps(
            problem_data["a"], problem_data["b"], problem_data["c"], problem_data["x"]
        )


@GeneratorRegistry.register("alg_distrib_lg")
class AlgDistribLgGenerator(ProblemGenerator):
    """5.5.2 — Distribution equations, large."""

    @property
    def stage(self) -> str:
        return "5.5.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "distrib_lg_positive_offset",
            "distrib_lg_negative_offset",
            "distrib_lg_negative_factor",
            "distrib_lg_zero_offset",
            "distrib_lg_unit_factor",
            "distrib_lg_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        a = _choose_stage5_coeff(
            rng,
            lo=1,
            hi=50,
            problem_type=problem_type,
            allow_unit="unit_factor" in problem_type,
        )
        b = _choose_stage5_offset(
            rng,
            lo=-99,
            hi=99,
            problem_type=problem_type,
            allow_zero="zero_offset" in problem_type,
        )
        x_abs = _edge_or_rand(
            rng,
            1000,
            max(1000, 99999 // max(1, abs(a))),
            allow_zero=False,
            force_edge="boundary" in problem_type,
        )
        x = x_abs if rng.random() > 0.35 else -x_abs
        c = a * (x + b)

        eq_str = _distrib_question(a, b, c)
        steps = _distrib_steps(a, b, c, x)
        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _distrib_steps(
            problem_data["a"], problem_data["b"], problem_data["c"], problem_data["x"]
        )


# =============================================================================
# Phase 6: Multi-Step Distribution
# =============================================================================

def _mdist_single_steps(a: int, b: int, e: int, f: int, x: int) -> Tuple[ReasoningStep, ...]:
    """Scratchpad for a(x + b) + e = f."""
    steps = []
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS
    d_sym = SCRATCH_DIV

    b_disp = f"{m} {_fmt(abs(b))}" if b < 0 else f"{p} {_fmt(b)}"
    inner = f"x {b_disp}" if b != 0 else "x"
    e_disp = f"{m} {_fmt(abs(e))}" if e < 0 else f"{p} {_fmt(e)}"

    steps.append(_step(f"{_fmt(a)}({inner}) {e_disp} = {_show_rhs(f)}", "restate"))

    ab = a * b
    # Distribute. When ab == 0 (b == 0) keep the "+ 0" explicit so the distribute
    # line stays distinct from the following combine line ``{a}x {e} = f``.
    expanded = f"{_eq_lhs_linear(a, 0)} {p} 0" if ab == 0 else _eq_lhs_linear(a, ab)
    steps.append(_step(f"{expanded} {e_disp} = {_show_rhs(f)}", "distribute"))

    # Combine constants: ab + e
    combined = ab + e
    steps.append(_step(f"{_eq_lhs_linear(a, combined)} = {_show_rhs(f)}", "combine"))

    # Isolate ax
    fx = f - combined
    if combined > 0:
        steps.append(_step(f"{_eq_lhs_linear(a, 0)} = {_show_rhs(f)} {m} {_fmt(combined)}", "subtract"))
    elif combined < 0:
        steps.append(_step(f"{_eq_lhs_linear(a, 0)} = {_show_rhs(f)} {p} {_fmt(abs(combined))}", "add"))
    steps.append(_step(f"{_eq_lhs_linear(a, 0)} = {_show_rhs(fx)}", "simplify"))

    a_disp = f"({m}{_fmt(abs(a))})" if a < 0 else _fmt(a)
    steps.append(_step(f"x = {_show_rhs(fx)} {d_sym} {a_disp}", "divide"))
    steps.append(_step(f"x = {_show_rhs(x)}", "result"))
    steps.append(_step(f"{_show_rhs(a)}({_substituted_binomial(x, b)}) {p if e >= 0 else m} {_fmt(abs(e))} = {_show_rhs(f)}", "check"))
    return tuple(steps)


@GeneratorRegistry.register("alg_mdist_single_sm")
class AlgMDistSingleSmGenerator(ProblemGenerator):
    """5.6.1 — Single group + constant, small."""

    @property
    def stage(self) -> str:
        return "5.6.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["mdist_single_sm"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        x = _rand_x(rng, -999, 999)
        a = rng.randint(2, 12)
        b = rng.randint(-20, 20)
        e = rng.randint(-50, 50)
        f = a * (x + b) + e

        m = SCRATCH_MINUS
        p = SCRATCH_PLUS
        b_disp = f"{m} {_fmt(abs(b))}" if b < 0 else f"{p} {_fmt(b)}"
        e_disp = f"{m} {_fmt(abs(e))}" if e < 0 else f"{p} {_fmt(e)}"
        inner = f"x {b_disp}" if b != 0 else "x"
        eq_str = f"{_fmt(a)}({inner}) {e_disp} = {_show_rhs(f)}"

        steps = _mdist_single_steps(a, b, e, f, x)
        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _mdist_single_steps(
            problem_data["a"], problem_data["b"],
            problem_data["e"], problem_data["f"], problem_data["x"]
        )


@GeneratorRegistry.register("alg_mdist_single_lg")
class AlgMDistSingleLgGenerator(ProblemGenerator):
    """5.6.2 — Single group + constant, large."""

    @property
    def stage(self) -> str:
        return "5.6.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "mdist_single_lg",
            "mdist_single_lg_zero_inner",
            "mdist_single_lg_zero_outer",
            "mdist_single_lg_negative_solution",
            "mdist_single_lg_boundary_solution",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        if problem_type not in self.problem_types:
            problem_type = rng.choice(self.problem_types)

        a = rng.choice([2, 9, 10, 49, 50]) if problem_type == "mdist_single_lg_boundary_solution" else rng.randint(2, 50)

        if problem_type == "mdist_single_lg_zero_inner":
            b = 0
        elif problem_type == "mdist_single_lg_boundary_solution":
            b = rng.choice([-100, -99, -1, 0, 1, 99, 100])
        else:
            b = rng.randint(-99, 99)

        if problem_type == "mdist_single_lg_zero_outer":
            e = 0
        elif problem_type == "mdist_single_lg_boundary_solution":
            e = rng.choice([-1000, -999, -1, 0, 1, 999, 1000])
        else:
            e = rng.randint(-999, 999)

        if problem_type == "mdist_single_lg_boundary_solution":
            candidates = [999, 1000, 1001, 9999, 10000, 99999]
            x_abs = rng.choice([v for v in candidates if v <= 999999 // a])
        else:
            x_abs = rng.randint(1000, 999999 // a)
        x = -x_abs if problem_type == "mdist_single_lg_negative_solution" else x_abs
        if problem_type == "mdist_single_lg" and rng.random() <= 0.35:
            x = -x_abs
        # The combined constant a*b + e drives the isolate steps; if it is 0 the
        # "combine" and "simplify" lines collapse to the same equation. Keep it
        # nonzero (zero_outer keeps e == 0, so its single group must not vanish).
        if problem_type == "mdist_single_lg_zero_outer":
            while b == 0:
                b = rng.randint(-99, 99)
        elif a * b + e == 0:
            e += rng.choice([-1, 1])
        f = a * (x + b) + e

        m = SCRATCH_MINUS
        p = SCRATCH_PLUS
        b_disp = f"{m} {_fmt(abs(b))}" if b < 0 else f"{p} {_fmt(b)}"
        e_disp = f"{m} {_fmt(abs(e))}" if e < 0 else f"{p} {_fmt(e)}"
        inner = f"x {b_disp}" if b != 0 else "x"
        eq_str = f"{_fmt(a)}({inner}) {e_disp} = {_show_rhs(f)}"

        steps = _mdist_single_steps(a, b, e, f, x)
        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _mdist_single_steps(
            problem_data["a"], problem_data["b"],
            problem_data["e"], problem_data["f"], problem_data["x"]
        )


def _mdist_double_steps(a: int, b: int, c: int, d: int, e: int, x: int) -> Tuple[ReasoningStep, ...]:
    """Scratchpad for a(x + b) + c(x + d) = e."""
    steps = []
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS
    d_sym = SCRATCH_DIV

    def inner_str(coef: int, off: int) -> str:
        off_disp = f"{m} {_fmt(abs(off))}" if off < 0 else f"{p} {_fmt(off)}"
        inner = f"x {off_disp}" if off != 0 else "x"
        return f"{_show_rhs(coef)}({inner})"

    join = p if c >= 0 else m
    steps.append(_step(f"{inner_str(a, b)} {join} {inner_str(abs(c), d)} = {_show_rhs(e)}", "restate"))

    ab = a * b
    cd = c * d
    # Distribute both
    lhs1 = _eq_lhs_linear(a, ab)
    cd_part = _eq_lhs_linear(abs(c), abs(c) * d)
    cd_display = f"({cd_part})" if c < 0 else cd_part
    steps.append(_step(f"{lhs1} {join} {cd_display} = {_show_rhs(e)}", "distribute"))

    # Combine x terms and constants. Keep a unit net coefficient explicit ("1x")
    # so that when net_const == 0 the combine line ``x = e`` does not collide with
    # the later result line ``x = e``.
    net_coeff = a + c
    net_const = ab + cd
    if net_coeff == 1:
        if net_const > 0:
            combined_lhs = f"1x {p} {_fmt(net_const)}"
        elif net_const < 0:
            combined_lhs = f"1x {m} {_fmt(abs(net_const))}"
        else:
            combined_lhs = "1x"
    else:
        combined_lhs = _eq_lhs_linear(net_coeff, net_const)
    steps.append(_step(f"{combined_lhs} = {_show_rhs(e)}", "combine"))

    # Isolate. Keep the unit coefficient explicit ("1x") so that for
    # net_coeff == 1 the simplify line ``x = value`` does not collide with the
    # later result line ``x = value`` (fx == x when net_coeff == 1).
    fx = e - net_const
    isolated_lhs = "1x" if net_coeff == 1 else _eq_lhs_linear(net_coeff, 0)
    if net_const != 0:
        if net_const > 0:
            steps.append(_step(f"{isolated_lhs} = {_show_rhs(e)} {m} {_fmt(net_const)}", "subtract"))
        else:
            steps.append(_step(f"{isolated_lhs} = {_show_rhs(e)} {p} {_fmt(abs(net_const))}", "add"))
        steps.append(_step(f"{isolated_lhs} = {_show_rhs(fx)}", "simplify"))

    nc_disp = f"({m}{_fmt(abs(net_coeff))})" if net_coeff < 0 else _fmt(net_coeff)
    steps.append(_step(f"x = {_show_rhs(fx)} {d_sym} {nc_disp}", "divide"))
    steps.append(_step(f"x = {_show_rhs(x)}", "result"))
    steps.append(_step(f"{_show_rhs(a)}({_substituted_binomial(x, b)}) {join} {_show_rhs(abs(c))}({_substituted_binomial(x, d)}) = {_show_rhs(e)}", "check"))
    return tuple(steps)


@GeneratorRegistry.register("alg_mdist_double_sm")
class AlgMDistDoubleSmGenerator(ProblemGenerator):
    """5.6.3 — Double group distribution, small."""

    @property
    def stage(self) -> str:
        return "5.6.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "mdist_double_sm_positive_offsets",
            "mdist_double_sm_mixed_offsets",
            "mdist_double_sm_negative_group",
            "mdist_double_sm_zero_offset",
            "mdist_double_sm_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        x = _edge_or_rand(rng, -999, 999, force_edge="boundary" in problem_type)
        a = rng.randint(2, 9)
        c = rng.randint(2, 9)
        if "negative_group" in problem_type:
            c = -rng.randint(1, max(1, a - 1))
        b = _choose_stage5_offset(
            rng,
            lo=-15,
            hi=15,
            problem_type="positive" if "positive_offsets" in problem_type else problem_type,
        )
        d = 0 if "zero_offset" in problem_type else _choose_stage5_offset(
            rng,
            lo=-15,
            hi=15,
            problem_type="negative" if "mixed_offsets" in problem_type else problem_type,
        )
        e = a * (x + b) + c * (x + d)

        m = SCRATCH_MINUS
        p = SCRATCH_PLUS

        def inner_str(coef: int, off: int) -> str:
            off_disp = f"{m} {_fmt(abs(off))}" if off < 0 else f"{p} {_fmt(off)}"
            inner = f"x {off_disp}" if off != 0 else "x"
            return f"{_show_rhs(coef)}({inner})"

        join = p if c >= 0 else m
        eq_str = f"{inner_str(a, b)} {join} {inner_str(abs(c), d)} = {_show_rhs(e)}"
        steps = _mdist_double_steps(a, b, c, d, e, x)
        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _mdist_double_steps(
            problem_data["a"], problem_data["b"], problem_data["c"],
            problem_data["d"], problem_data["e"], problem_data["x"]
        )


@GeneratorRegistry.register("alg_mdist_double_lg")
class AlgMDistDoubleLgGenerator(ProblemGenerator):
    """5.6.4 — Double group distribution, large."""

    @property
    def stage(self) -> str:
        return "5.6.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "mdist_double_lg_positive_offsets",
            "mdist_double_lg_mixed_offsets",
            "mdist_double_lg_negative_group",
            "mdist_double_lg_zero_offset",
            "mdist_double_lg_boundary",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        a = rng.randint(2, 20)
        c = rng.randint(2, 20)
        if "negative_group" in problem_type:
            c = -rng.randint(1, max(1, a - 1))
        b = _choose_stage5_offset(
            rng,
            lo=-50,
            hi=50,
            problem_type="positive" if "positive_offsets" in problem_type else problem_type,
        )
        d = 0 if "zero_offset" in problem_type else _choose_stage5_offset(
            rng,
            lo=-50,
            hi=50,
            problem_type="negative" if "mixed_offsets" in problem_type else problem_type,
        )
        net = abs(a + c) or 1
        x_abs = _edge_or_rand(
            rng,
            1000,
            max(1000, 999999 // net),
            allow_zero=False,
            force_edge="boundary" in problem_type,
        )
        x = x_abs if rng.random() > 0.35 else -x_abs
        e = a * (x + b) + c * (x + d)

        m = SCRATCH_MINUS
        p = SCRATCH_PLUS

        def inner_str(coef: int, off: int) -> str:
            off_disp = f"{m} {_fmt(abs(off))}" if off < 0 else f"{p} {_fmt(off)}"
            inner = f"x {off_disp}" if off != 0 else "x"
            return f"{_show_rhs(coef)}({inner})"

        join = p if c >= 0 else m
        eq_str = f"{inner_str(a, b)} {join} {inner_str(abs(c), d)} = {_show_rhs(e)}"
        steps = _mdist_double_steps(a, b, c, d, e, x)
        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"
        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _mdist_double_steps(
            problem_data["a"], problem_data["b"], problem_data["c"],
            problem_data["d"], problem_data["e"], problem_data["x"]
        )


# =============================================================================
# Phase 7: Fraction / Decimal Coefficients
# =============================================================================

@GeneratorRegistry.register("alg_frac_coeff")
class AlgFracCoeffGenerator(ProblemGenerator):
    """5.7.1 — Equations with fraction coefficients: (a/b)x + c = d."""

    @property
    def stage(self) -> str:
        return "5.7.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "frac_coeff_positive",
            "frac_coeff_negative",
            "frac_coeff_zero_const",
            "frac_coeff_boundary_x",
            "frac_coeff_const_first",
            "frac_coeff_rhs_first",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        # Pick denominator b, then x must be multiple of b
        denom = _edge_or_rand(rng, 2, 12, allow_zero=False, force_edge="boundary" in problem_type)
        numer = _edge_or_rand(rng, 1, 12, allow_zero=False, force_edge="boundary" in problem_type)
        while math.gcd(abs(numer), denom) != 1:
            numer = rng.randint(1, 9)
        if "negative" in problem_type:
            numer = -abs(numer)

        # k such that x = denom * k
        if "boundary_x" in problem_type:
            boundary = rng.choice([denom, 10 * denom, 99 // denom * denom, 100 // denom * denom])
            k_abs = max(1, abs(boundary) // denom)
        else:
            k_abs = rng.randint(1, max(1, 999 // denom))
        k = k_abs if rng.random() > 0.35 else -k_abs
        x = denom * k

        # const: c in [-50, 50]. Only the zero_const type is allowed c == 0; for
        # the const-bearing types a random 0 would collapse the isolate steps
        # (restate == simplify, or a no-op reorder). Force a real constant.
        c = 0 if "zero_const" in problem_type else _edge_or_rand(rng, -99, 99)
        if "zero_const" not in problem_type and c == 0:
            c = rng.choice([-1, 1]) * rng.randint(1, 99)
        # d = (numer/denom) * x + c = numer * k + c
        val = numer * k  # (a/b)*x = numer * k
        d = val + c

        # Build steps
        orientation = "canonical"
        if "const_first" in problem_type:
            orientation = "const_first"
        elif "rhs_first" in problem_type:
            orientation = "rhs_first"
        steps = _frac_coeff_steps(numer, denom, c, d, x, val, k, orientation=orientation)

        # Build question
        eq_str = _frac_coeff_equation(numer, denom, c, d, orientation=orientation)
        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"

        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _frac_coeff_steps(
            problem_data["numer"], problem_data["denom"],
            problem_data["c"], problem_data["d"],
            problem_data["x"], problem_data["val"], problem_data["k"]
        )


def _frac_coeff_equation(numer: int, denom: int, c: int, d: int, *, orientation: str = "canonical") -> str:
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS
    frac_str = f"\\frac{{{numer}}}{{{denom}}}x"
    c_disp = f"{m} {_fmt(abs(c))}" if c < 0 else (f"{p} {_fmt(c)}" if c != 0 else "")
    canonical = f"{frac_str}{' ' + c_disp if c_disp else ''}"
    if orientation == "const_first" and c != 0:
        return f"{_show_rhs(c)} {p} {frac_str} = {_show_rhs(d)}"
    if orientation == "rhs_first":
        return f"{_show_rhs(d)} = {canonical}"
    return f"{canonical} = {_show_rhs(d)}"


def _frac_coeff_steps(numer: int, denom: int, c: int, d: int,
                       x: int, val: int, k: int, *, orientation: str = "canonical") -> Tuple[ReasoningStep, ...]:
    """Scratchpad for (numer/denom)x + c = d."""
    steps = []
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS
    t = SCRATCH_TIMES
    d_sym = SCRATCH_DIV

    frac_str = f"\\frac{{{numer}}}{{{denom}}}x"
    c_disp = f"{m} {_fmt(abs(c))}" if c < 0 else (f"{p} {_fmt(c)}" if c != 0 else "")
    eq_str = _frac_coeff_equation(numer, denom, c, d, orientation=orientation)
    steps.append(_step(eq_str, "restate"))
    if orientation != "canonical":
        reorder_line = f"{frac_str}{' ' + c_disp if c_disp else ''} = {_show_rhs(d)}"
        # When c == 0 there is no constant to reposition, so a reorder line would
        # merely restate the equation. Only emit it when it actually changes.
        if reorder_line != eq_str:
            steps.append(_step(reorder_line, "reorder"))

    # Isolate frac term
    dc = d - c
    if c > 0:
        steps.append(_step(f"{frac_str} = {_show_rhs(d)} {m} {_fmt(c)}", "subtract"))
    elif c < 0:
        steps.append(_step(f"{frac_str} = {_show_rhs(d)} {p} {_fmt(abs(c))}", "add"))
    # When c == 0 there is nothing to isolate; a simplify line would merely
    # restate ``frac_str = d`` and duplicate the restate line.
    if c != 0:
        steps.append(_step(f"{frac_str} = {_show_rhs(dc)}", "simplify"))

    # Multiply both sides by denom/numer
    inv_str = f"\\frac{{{denom}}}{{{numer}}}"
    steps.append(_step(f"x = {_show_rhs(dc)} {t} {inv_str}", "multiply"))

    # Show multiplication
    prod_num = dc * denom
    steps.append(_step(f"x = \\frac{{{_show_rhs(prod_num)}}}{{{numer}}}", "compute"))
    steps.append(_step(f"x = {_show_rhs(x)}", "result"))
    steps.append(_step(f"{val} {p if c >= 0 else m} {_fmt(abs(c))} = {_show_rhs(d)}", "check"))
    return tuple(steps)


@GeneratorRegistry.register("alg_dec_coeff")
class AlgDecCoeffGenerator(ProblemGenerator):
    """5.7.2 — Equations with decimal coefficients: (N/10)x + c = d."""

    @property
    def stage(self) -> str:
        return "5.7.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "dec_coeff_tenths",
            "dec_coeff_hundredths",
            "dec_coeff_negative",
            "dec_coeff_zero_const",
            "dec_coeff_boundary_x",
            "dec_coeff_rhs_first",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)
        scale = 100 if "hundredths" in problem_type else 10
        # coefficient = N/scale, N not a multiple of scale.
        N = _edge_or_rand(rng, 2, 195 if scale == 100 else 95, allow_zero=False, force_edge="boundary" in problem_type)
        while N % scale == 0:
            N = rng.randint(2, 195 if scale == 100 else 95)
        if "negative" in problem_type:
            N = -abs(N)

        # x must be a multiple of scale/gcd(N, scale) so coeff*x is integer.
        g = math.gcd(abs(N), scale)
        step_size = scale // g

        # Pick x
        max_mult = max(1, 999 // step_size)
        x_mult = _edge_or_rand(rng, 1, max_mult, allow_zero=False, force_edge="boundary_x" in problem_type)
        x = x_mult * step_size
        if rng.random() < 0.35:
            x = -x

        coeff_times_x = N * x // scale
        # Only zero_const is allowed c == 0; force a real constant otherwise so
        # the isolate steps do not collapse (restate == simplify / no-op reorder).
        c = 0 if "zero_const" in problem_type else _edge_or_rand(rng, -999, 999)
        if "zero_const" not in problem_type and c == 0:
            c = rng.choice([-1, 1]) * rng.randint(1, 999)
        d = coeff_times_x + c

        # Format coefficient as decimal
        coeff_str = _decimal_coeff_str(N, scale)

        orientation = "rhs_first" if "rhs_first" in problem_type else "canonical"
        steps = _dec_coeff_steps(N, coeff_str, c, d, x, coeff_times_x, scale=scale, orientation=orientation)

        eq_str = _dec_coeff_equation(coeff_str, c, d, orientation=orientation)
        question = f"{{{{SOLVE_QUERY}}}} ${eq_str}$?"

        return Problem(
            question_template=question,
            answer=_show_rhs(x),
            numeric_answer=float(x),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=steps,
            problem_type=problem_type,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return _dec_coeff_steps(
            problem_data["N"], problem_data["coeff_str"],
            problem_data["c"], problem_data["d"],
            problem_data["x"], problem_data["coeff_times_x"]
        )


def _decimal_coeff_str(N: int, scale: int) -> str:
    sign = "-" if N < 0 else ""
    value = abs(N)
    whole = value // scale
    frac = value % scale
    width = 1 if scale == 10 else 2
    return f"{sign}{whole}.{frac:0{width}d}"


def _dec_coeff_equation(coeff_str: str, c: int, d: int, *, orientation: str = "canonical") -> str:
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS
    c_disp = f"{m} {_fmt(abs(c))}" if c < 0 else (f"{p} {_fmt(c)}" if c != 0 else "")
    lhs = f"{coeff_str}x{' ' + c_disp if c_disp else ''}"
    if orientation == "rhs_first":
        return f"{_show_rhs(d)} = {lhs}"
    return f"{lhs} = {_show_rhs(d)}"


def _dec_coeff_steps(N: int, coeff_str: str, c: int, d: int,
                      x: int, coeff_times_x: int, *, scale: int = 10, orientation: str = "canonical") -> Tuple[ReasoningStep, ...]:
    """Scratchpad for decimal coefficient equation using ×10 integer reduction."""
    steps = []
    m = SCRATCH_MINUS
    p = SCRATCH_PLUS
    t = SCRATCH_TIMES
    a = SCRATCH_ARROW
    d_sym = SCRATCH_DIV

    # Restate
    c_disp = f"{m} {_fmt(abs(c))}" if c < 0 else (f"{p} {_fmt(c)}" if c != 0 else "")
    eq_str = _dec_coeff_equation(coeff_str, c, d, orientation=orientation)
    steps.append(_step(eq_str, "restate"))
    if orientation != "canonical":
        reorder_line = f"{coeff_str}x{' ' + c_disp if c_disp else ''} = {_show_rhs(d)}"
        # Skip a no-op reorder (nothing to reposition when c == 0).
        if reorder_line != eq_str:
            steps.append(_step(reorder_line, "reorder"))

    # Isolate decimal term
    dc = d - c
    if c > 0:
        steps.append(_step(f"{coeff_str}x = {_show_rhs(d)} {m} {_fmt(c)}", "subtract"))
    elif c < 0:
        steps.append(_step(f"{coeff_str}x = {_show_rhs(d)} {p} {_fmt(abs(c))}", "add"))
    # When c == 0 there is nothing to isolate; a simplify line would merely
    # restate ``coeff_str x = d`` and duplicate the restate line.
    if c != 0:
        steps.append(_step(f"{coeff_str}x = {_show_rhs(dc)}", "simplify"))

    # Multiply by the decimal scale to clear the decimal.
    steps.append(_step(f"{t} {scale} {a} {N}x = {_show_rhs(dc * scale)}", "scale"))

    # Divide
    steps.append(_step(f"x = {_show_rhs(dc * scale)} {d_sym} {N}", "divide"))
    steps.append(_step(f"x = {_show_rhs(x)}", "result"))
    steps.append(_step(f"{_show_rhs(coeff_times_x)} {p if c >= 0 else m} {_fmt(abs(c))} = {_show_rhs(d)}", "check"))
    return tuple(steps)
