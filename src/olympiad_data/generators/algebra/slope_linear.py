"""
Slope and linear equation generators for Stage 5.10.

Pure symbolic coordinate geometry — no graphing needed.

Stages:
    5.10.1: Slope from two points — m = (y₂−y₁)/(x₂−x₁)
    5.10.2: Slope-intercept form — convert ax+by=c → y=mx+b
    5.10.3: Write equation — given point + slope → y = mx + b
    5.10.4: Parallel/perpendicular — same slope vs negative reciprocal

All scratchpads are pure symbols. No NLP.
"""

from __future__ import annotations

import random
from fractions import Fraction
from math import gcd
from typing import List

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_ARROW,
)
from olympiad_data.generators.algebra.formula_bank import pick_variables

__all__ = [
    "SlopeFromPointsGenerator",
    "SlopeInterceptFormGenerator",
    "WriteEquationGenerator",
    "ParallelPerpendicularGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{abs(n):,}"
    return f"{n:,}"


def _fmt_frac(f: Fraction) -> str:
    if f.denominator == 1:
        return _fmt(f.numerator)
    if f.numerator < 0:
        return f"{SCRATCH_MINUS}{abs(f.numerator)}/{f.denominator}"
    return f"{f.numerator}/{f.denominator}"


def _fmt_slope_intercept(m: Fraction, b: Fraction, y_var: str, x_var: str) -> str:
    """Format y = mx + b with proper sign handling."""
    if m == 0:
        return f"{y_var} = {_fmt_frac(b)}"
    if m == 1:
        m_str = x_var
    elif m == -1:
        m_str = f"{SCRATCH_MINUS}{x_var}"
    else:
        m_str = f"{_fmt_frac(m)}{x_var}"

    if b == 0:
        return f"{y_var} = {m_str}"
    elif b > 0:
        return f"{y_var} = {m_str} {SCRATCH_PLUS} {_fmt_frac(b)}"
    else:
        return f"{y_var} = {m_str} {SCRATCH_MINUS} {_fmt_frac(abs(b))}"


def _signed_fraction_term(value: Fraction) -> str:
    """Format a signed constant term for inline equations."""
    if value >= 0:
        return f"{SCRATCH_PLUS} {_fmt_frac(value)}"
    return f"{SCRATCH_MINUS} {_fmt_frac(abs(value))}"


def _paren_frac_if_neg(value: Fraction) -> str:
    """Parenthesize negative fractions when they are an operand."""
    text = _fmt_frac(value)
    return f"({text})" if value < 0 else text


class _SlopeBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


def _select_problem_type(rng: random.Random, requested: str | None, problem_types: List[str]) -> str:
    if requested in problem_types:
        return requested
    return rng.choice(problem_types)


# =========================================================================
# 5.10.1: Slope from two points
# m = (y₂ − y₁) / (x₂ − x₁)
# =========================================================================

@GeneratorRegistry.register("slope_from_points")
class SlopeFromPointsGenerator(_SlopeBase):
    """5.10.1 — Slope from two coordinate points."""

    @property
    def stage(self) -> str:
        return "5.10.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["slope_from_points"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        # Generate two distinct points with integer slope
        x1 = rng.randint(-10, 10)
        x2 = rng.randint(-10, 10)
        while x2 == x1:
            x2 = rng.randint(-10, 10)

        y1 = rng.randint(-10, 10)
        # Make slope a nice fraction
        dx = x2 - x1
        rise = rng.randint(-5, 5) * abs(dx) // rng.choice([1, 2, abs(dx)])
        if rise == 0 and rng.random() > 0.2:
            rise = rng.choice([-1, 1]) * abs(dx)
        y2 = y1 + rise

        slope = Fraction(y2 - y1, x2 - x1)

        # Answer is the numeric slope; the trace uses m/Δy/Δx only. No coordinate
        # variable letters appear in the answer, so none are picked here.
        steps = []
        dy = y2 - y1
        num_str = f"{_fmt(y2)} {SCRATCH_MINUS} {_fmt(y1)}" if y1 >= 0 else f"{_fmt(y2)} {SCRATCH_MINUS} ({_fmt(y1)})"
        den_str = f"{_fmt(x2)} {SCRATCH_MINUS} {_fmt(x1)}" if x1 >= 0 else f"{_fmt(x2)} {SCRATCH_MINUS} ({_fmt(x1)})"
        steps.append(_step(f"m = ({num_str})/({den_str})", "formula"))
        steps.append(_step(f"\\Delta y = {_fmt(dy)}, \\Delta x = {_fmt(dx)}", "subtract"))
        steps.append(_step(f"m = {_fmt(dy)}/{_fmt(dx)}", "compute"))
        if dx < 0 or gcd(abs(dy), abs(dx)) != 1:
            steps.append(_step(f"m = {_fmt_frac(slope)}", "simplify"))

        question = (
            f"{{{{SLOPE_THROUGH_QUERY}}}} $({_fmt(x1)}, {_fmt(y1)})$ "
            f"{{{{POINT_PAIR_CONNECTOR}}}} $({_fmt(x2)}, {_fmt(y2)})$?"
        )
        answer = _fmt_frac(slope)

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(slope),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={
                "SLOPE_THROUGH_QUERY": "SLOPE_THROUGH_QUERY",
                "POINT_PAIR_CONNECTOR": "POINT_PAIR_CONNECTOR",
            },
        )


# =========================================================================
# 5.10.2: Convert to slope-intercept form
# ax + by = c → y = (-a/b)x + c/b
# =========================================================================

@GeneratorRegistry.register("slope_intercept_form")
class SlopeInterceptFormGenerator(_SlopeBase):
    """5.10.2 — Convert standard form to slope-intercept form."""

    @property
    def stage(self) -> str:
        return "5.10.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["slope_intercept_form"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        # Generate nice coefficients that produce clean fractions
        b_coeff = rng.choice([1, 2, 3, 4, 5, -1, -2, -3, -4, -5])
        while b_coeff == 0:
            b_coeff = rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        a_coeff = rng.randint(-9, 9)
        while a_coeff == 0:
            a_coeff = rng.randint(-9, 9)
        c_val = rng.randint(-20, 20)

        m = Fraction(-a_coeff, b_coeff)
        b_int = Fraction(c_val, b_coeff)

        vars_ = pick_variables(rng, 2)
        xv, yv = vars_[0], vars_[1]

        # Build standard form display
        if a_coeff == 1:
            ax = xv
        elif a_coeff == -1:
            ax = f"{SCRATCH_MINUS}{xv}"
        else:
            ax = f"{_fmt(a_coeff)}{xv}"

        if b_coeff == 1:
            by = yv
        elif b_coeff == -1:
            by = f"{SCRATCH_MINUS}{yv}"
        else:
            by = f"{_fmt(b_coeff)}{yv}"

        if a_coeff > 0 and b_coeff > 0:
            lhs = f"{ax} {SCRATCH_PLUS} {by}"
        elif b_coeff < 0:
            lhs = f"{ax} {SCRATCH_MINUS} {_fmt(abs(b_coeff))}{yv}"
        else:
            lhs = f"{ax} {SCRATCH_PLUS} {by}"

        equation = f"{lhs} = {_fmt(c_val)}"

        steps = []
        # Step 1: isolate y term
        if a_coeff > 0:
            steps.append(_step(f"{by} = {_fmt(c_val)} {SCRATCH_MINUS} {ax}", "subtract"))
        else:
            steps.append(_step(f"{by} = {_fmt(c_val)} {SCRATCH_PLUS} {_fmt(abs(a_coeff))}{xv}", "add"))

        # Step 2: divide by b_coeff
        if abs(b_coeff) != 1:
            steps.append(_step(f"{yv} = ({_fmt(c_val)} {SCRATCH_MINUS} {_fmt(a_coeff)}{xv})/{_fmt(b_coeff)}", "divide"))

        # Step 3: simplified form
        result = _fmt_slope_intercept(m, b_int, yv, xv)
        steps.append(_step(result, "simplify"))

        question = (
            f"{{{{SLOPE_INTERCEPT_QUERY}}}} ${equation}$ "
            f"{{{{SLOPE_INTERCEPT_TARGET}}}}?"
        )
        answer = result

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={
                "SLOPE_INTERCEPT_QUERY": "SLOPE_INTERCEPT_QUERY",
                "SLOPE_INTERCEPT_TARGET": "SLOPE_INTERCEPT_TARGET",
            },
        )


# =========================================================================
# 5.10.3: Write equation from point + slope
# Given (x₁, y₁) and m → y = mx + b where b = y₁ − mx₁
# =========================================================================

@GeneratorRegistry.register("write_line_equation")
class WriteEquationGenerator(_SlopeBase):
    """5.10.3 — Write line equation from point and slope."""

    @property
    def stage(self) -> str:
        return "5.10.3"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "write_line_integer_positive",
            "write_line_integer_negative",
            "write_line_fractional",
            "write_line_zero_slope",
            "write_line_zero_intercept",
            "write_line_boundary_point",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)

        # Generate slope as a nice fraction
        if "zero_slope" in problem_type:
            m_num, m_den = 0, 1
        elif "integer_positive" in problem_type:
            m_num, m_den = rng.choice([1, 2, 3, 5, 10]), 1
        elif "integer_negative" in problem_type:
            m_num, m_den = -rng.choice([1, 2, 3, 5, 10]), 1
        elif "fractional" in problem_type:
            m_den = rng.choice([2, 3, 4, 5])
            m_num = rng.choice([n for n in range(-9, 10) if n not in {0} and abs(n) != m_den])
        else:
            m_num = rng.randint(-5, 5)
            m_den = rng.choice([1, 1, 1, 2, 3, 4])
            while m_num == 0:
                m_num = rng.choice([-3, -2, -1, 1, 2, 3])
        m = Fraction(m_num, m_den)

        x1 = rng.choice([-100, -99, -10, -1, 0, 1, 9, 10, 99, 100]) if "boundary_point" in problem_type else rng.randint(-8, 8)
        # Choose y1 so b comes out clean
        mx1 = m * x1
        b = Fraction(0 if "zero_intercept" in problem_type else rng.randint(-100 if "boundary_point" in problem_type else -10, 100 if "boundary_point" in problem_type else 10))
        y1 = m * x1 + b  # y1 = mx1 + b → b = y1 - mx1

        # The question gives only a point + slope, so no equation names the output
        # variables. We keep the letters varied (like 5.10.2/5.10.4) but DECLARE
        # them in the form clause below, so the trace/answer stay knowable rather
        # than guessed. Exclude m,b — the slope-intercept form uses those as the
        # slope/intercept symbols.
        xv, yv = pick_variables(rng, 2, exclude={"m", "b"})

        steps = []
        # Step 1: show point-slope substitution
        b_sym = "b_0"
        steps.append(_step(f"{_fmt_frac(y1)} = {_fmt_frac(m)}({_fmt(x1)}) {SCRATCH_PLUS} {b_sym}", "substitute"))
        # Step 2: compute mx1
        steps.append(_step(f"{_fmt_frac(y1)} = {_fmt_frac(mx1)} {SCRATCH_PLUS} {b_sym}", "multiply"))
        # Step 3: solve for b
        steps.append(_step(f"{b_sym} = {_fmt_frac(y1)} {SCRATCH_MINUS} {_paren_frac_if_neg(mx1)}", "subtract"))
        steps.append(_step(f"{b_sym} = {_fmt_frac(b)}", "simplify"))
        # Step 4: final equation
        result = _fmt_slope_intercept(m, b, yv, xv)
        steps.append(_step(result, "result"))
        steps.append(_step(f"{_fmt_frac(y1)} = {_fmt_frac(m)}({_fmt(x1)}) {_signed_fraction_term(b)}", "check"))

        y1_display = _fmt_frac(y1) if y1.denominator != 1 else _fmt(int(y1))
        # Declare the (varied) output variables in the question so the answer's
        # letters are knowable. Every phrasing names both yv and xv.
        form_clause = rng.choice((
            f"in the form ${yv} = m{xv} + b$",
            f"as ${yv} = m{xv} + b$",
            f"expressing ${yv}$ in terms of ${xv}$",
            f"giving ${yv}$ as a function of ${xv}$",
            f"with ${yv}$ in terms of ${xv}$",
            f"in slope-intercept form ${yv} = m{xv} + b$",
        ))
        question = (
            f"{{{{LINE_EQUATION_QUERY}}}} {{{{POINT_SLOPE_CONNECTOR}}}} "
            f"$({_fmt(x1)}, {y1_display})$ {{{{SLOPE_GIVEN}}}} ${_fmt_frac(m)}$ "
            f"{form_clause}?"
        )
        answer = result

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={
                "LINE_EQUATION_QUERY": "LINE_EQUATION_QUERY",
                "POINT_SLOPE_CONNECTOR": "POINT_SLOPE_CONNECTOR",
                "SLOPE_GIVEN": "SLOPE_GIVEN",
            },
        )


# =========================================================================
# 5.10.4: Parallel / Perpendicular
# Parallel: same slope
# Perpendicular: m₁ × m₂ = −1
# =========================================================================

@GeneratorRegistry.register("parallel_perpendicular")
class ParallelPerpendicularGenerator(_SlopeBase):
    """5.10.4 — Determine if lines are parallel or perpendicular."""

    @property
    def stage(self) -> str:
        return "5.10.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "parallel_positive",
            "parallel_zero_slope",
            "perpendicular_integer",
            "perpendicular_fractional",
            "neither_close_slope",
            "neither_boundary_intercepts",
        ]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()
        problem_type = _select_problem_type(rng, problem_type, self.problem_types)

        vars_ = pick_variables(rng, 2)
        xv, yv = vars_[0], vars_[1]

        if problem_type.startswith("parallel"):
            relation = "parallel"
        elif problem_type.startswith("perpendicular"):
            relation = "perpendicular"
        else:
            relation = "neither"

        if "zero_slope" in problem_type:
            m1 = Fraction(0, 1)
        elif "fractional" in problem_type:
            m1 = Fraction(rng.choice([-5, -4, -3, -2, 2, 3, 4, 5]), rng.choice([2, 3, 4, 5]))
        else:
            m1_num = rng.randint(1, 5) * rng.choice([-1, 1])
            m1_den = rng.choice([1, 1, 2, 3])
            m1 = Fraction(m1_num, m1_den)

        if relation == "parallel":
            m2 = m1
        elif relation == "perpendicular":
            m2 = Fraction(-m1.denominator, m1.numerator)
        else:
            m2 = m1 + Fraction(rng.choice([-2, -1, 1, 2]), rng.choice([1, 2, 3]))
            while m2 == m1 or m1 * m2 == -1:
                m2 = Fraction(rng.randint(-5, 5), rng.choice([1, 2, 3]))

        if "boundary_intercepts" in problem_type:
            b1 = Fraction(rng.choice([-100, -99, -10, -1, 0, 1, 9, 10, 99, 100]))
            b2 = Fraction(rng.choice([-100, -99, -10, -1, 0, 1, 9, 10, 99, 100]))
        else:
            b1 = Fraction(rng.randint(-8, 8))
            b2 = Fraction(rng.randint(-8, 8))
        if relation == "parallel":
            while b2 == b1:
                b2 = Fraction(rng.randint(-8, 8))

        line1 = _fmt_slope_intercept(m1, b1, yv, xv)
        line2 = _fmt_slope_intercept(m2, b2, yv, xv)

        steps = []
        steps.append(_step(f"m_1 = {_fmt_frac(m1)}", "extract"))
        steps.append(_step(f"m_2 = {_fmt_frac(m2)}", "extract"))

        if relation == "parallel":
            steps.append(_step(f"m_1 = m_2 {SCRATCH_ARROW} parallel", "compare"))
            answer = "parallel"
        elif relation == "perpendicular":
            product = m1 * m2
            steps.append(_step(f"m_1 {SCRATCH_TIMES} m_2 = {_fmt_frac(m1)} {SCRATCH_TIMES} {_fmt_frac(m2)} = {SCRATCH_MINUS}1 {SCRATCH_ARROW} perpendicular", "compare"))
            answer = "perpendicular"
        else:
            product = m1 * m2
            steps.append(_step(f"m_1 ≠ m_2, m_1 {SCRATCH_TIMES} m_2 = {_fmt_frac(product)} ≠ {SCRATCH_MINUS}1 {SCRATCH_ARROW} neither", "compare"))
            answer = "neither"

        question = (
            f"{{{{RELATION_QUERY}}}} ${line1}$ and ${line2}$ "
            f"{{{{RELATION_OPTIONS}}}}?"
        )

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=problem_type,
            spin_slots={
                "RELATION_QUERY": "RELATION_QUERY",
                "RELATION_OPTIONS": "RELATION_OPTIONS",
            },
        )
