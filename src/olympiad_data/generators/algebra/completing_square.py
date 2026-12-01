"""
Completing the square generators for Stage 6.3.7-6.3.8.

Bridges factoring (6.3) and quadratic formula (6.5).

Stages:
    6.3.7: x² + bx + c = 0 → (x + p)² = q → x = −p ± √q
    6.3.8: ax² + bx + c = 0 → a(x + p)² = q (leading coefficient)

All scratchpads are pure symbols. No NLP.
"""

from __future__ import annotations

import random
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

__all__ = [
    "CompletingSquareSimpleGenerator",
    "CompletingSquareLeadingGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt(n: int) -> str:
    return f"{n:,}"


def _signed(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(n))}"
    return _fmt(n)


class _CtsBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


# =========================================================================
# 6.3.7: Simple completing the square (a=1)
# x² + bx + c = 0
# x² + bx = −c
# x² + bx + (b/2)² = −c + (b/2)²
# (x + b/2)² = −c + (b/2)²
# x = −b/2 ± √(−c + (b/2)²)
# =========================================================================

@GeneratorRegistry.register("completing_square_simple")
class CompletingSquareSimpleGenerator(_CtsBase):
    """6.3.7 — Completing the square, leading coefficient = 1."""

    @property
    def stage(self) -> str:
        return "6.3.7"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["completing_square_simple"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyz"))

        # Generate b as even for clean (b/2)²
        b = rng.choice([2, 4, 6, 8, 10, -2, -4, -6, -8, -10])
        half_b = b // 2
        half_b_sq = half_b * half_b

        # Generate c so that the discriminant is a perfect square or positive
        # q = -c + (b/2)², we want q ≥ 0
        q_choices = [0, 1, 4, 9, 16, 25, 36]
        q = rng.choice(q_choices)
        c = half_b_sq - q  # c = (b/2)² - q → q = -c + (b/2)²

        # Build equation display
        eq_parts = [f"{xvar}²"]
        if b > 0:
            eq_parts.append(f"{SCRATCH_PLUS} {_fmt(b)}{xvar}")
        elif b < 0:
            eq_parts.append(f"{SCRATCH_MINUS} {_fmt(abs(b))}{xvar}")
        if c > 0:
            eq_parts.append(f"{SCRATCH_PLUS} {_fmt(c)}")
        elif c < 0:
            eq_parts.append(f"{SCRATCH_MINUS} {_fmt(abs(c))}")
        equation = f"{' '.join(eq_parts)} = 0"

        steps = []
        # Step 1: move constant
        if c > 0:
            steps.append(_step(f"{xvar}² {SCRATCH_PLUS} {_fmt(b)}{xvar} = {SCRATCH_MINUS}{_fmt(c)}" if b > 0 else
                               f"{xvar}² {SCRATCH_MINUS} {_fmt(abs(b))}{xvar} = {SCRATCH_MINUS}{_fmt(c)}", "subtract"))
        elif c < 0:
            steps.append(_step(f"{xvar}² {SCRATCH_PLUS} {_fmt(b)}{xvar} = {_fmt(abs(c))}" if b > 0 else
                               f"{xvar}² {SCRATCH_MINUS} {_fmt(abs(b))}{xvar} = {_fmt(abs(c))}", "add"))
        else:
            steps.append(_step(f"{xvar}² {SCRATCH_PLUS} {_fmt(b)}{xvar} = 0" if b > 0 else
                               f"{xvar}² {SCRATCH_MINUS} {_fmt(abs(b))}{xvar} = 0", "restate"))

        # Step 2: half of b, squared
        steps.append(_step(f"({_fmt(b)}/2)² = {_fmt(half_b_sq)}", "compute"))

        # Step 3: add to both sides
        neg_c = -c
        rhs = neg_c + half_b_sq  # = q
        steps.append(_step(f"({xvar} {SCRATCH_PLUS} {_signed(half_b)})² = {_fmt(rhs)}", "factor"))

        # Step 4: take square root and solve
        if q == 0:
            steps.append(_step(f"{xvar} = {_signed(-half_b)}", "solve"))
            answer = _signed(-half_b)
        else:
            sqrt_q = int(q ** 0.5)
            if sqrt_q * sqrt_q == q:
                x1 = -half_b + sqrt_q
                x2 = -half_b - sqrt_q
                steps.append(_step(f"{xvar} = {_signed(-half_b)} ± {_fmt(sqrt_q)}", "sqrt"))
                steps.append(_step(f"{xvar} = {_signed(x1)} or {xvar} = {_signed(x2)}", "solve"))
                answer = f"{xvar} = {_signed(x1)} or {xvar} = {_signed(x2)}"
            else:
                steps.append(_step(f"{xvar} = {_signed(-half_b)} ± √{_fmt(q)}", "sqrt"))
                answer = f"{_signed(-half_b)} ± √{_fmt(q)}"

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )


# =========================================================================
# 6.3.8: Completing the square with leading coefficient
# ax² + bx + c = 0 → divide by a first
# =========================================================================

@GeneratorRegistry.register("completing_square_leading")
class CompletingSquareLeadingGenerator(_CtsBase):
    """6.3.8 — Completing the square with leading coefficient a > 1."""

    @property
    def stage(self) -> str:
        return "6.3.8"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["completing_square_leading"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyz"))

        # a is small for clean division
        a = rng.choice([2, 3, 4, 5])

        # b divisible by a for clean fractions, and b/a even for clean (b/2a)²
        half_ba = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        b = 2 * half_ba * a  # b/a = 2*half_ba, so (b/2a) = half_ba

        half_ba_sq = half_ba * half_ba
        # q == half_ba_sq gives c_over_a == 0, which makes the "divide_by_a" line
        # (x² + bx = 0, no constant) identical to the "move_constant" line
        # (x² + bx = 0). Exclude it so there is always a real constant to move.
        q = rng.choice([v for v in [0, 1, 4, 9, 16] if v != half_ba_sq])
        c_over_a = half_ba_sq - q  # so that completing gives q on rhs
        c = c_over_a * a

        # Build equation
        eq_parts = [f"{_fmt(a)}{xvar}²"]
        if b > 0:
            eq_parts.append(f"{SCRATCH_PLUS} {_fmt(b)}{xvar}")
        elif b < 0:
            eq_parts.append(f"{SCRATCH_MINUS} {_fmt(abs(b))}{xvar}")
        if c > 0:
            eq_parts.append(f"{SCRATCH_PLUS} {_fmt(c)}")
        elif c < 0:
            eq_parts.append(f"{SCRATCH_MINUS} {_fmt(abs(c))}")
        equation = f"{' '.join(eq_parts)} = 0"

        ba = b // a
        steps = []
        # Step 1: divide by a
        if c != 0:
            c_disp = f" {SCRATCH_PLUS} {_fmt(c_over_a)}" if c_over_a > 0 else f" {SCRATCH_MINUS} {_fmt(abs(c_over_a))}"
        else:
            c_disp = ""
        ba_disp = f"{SCRATCH_PLUS} {_fmt(ba)}" if ba > 0 else f"{SCRATCH_MINUS} {_fmt(abs(ba))}"
        steps.append(_step(f"{xvar}² {ba_disp}{xvar}{c_disp} = 0", "divide_by_a"))

        # Step 2: move constant
        neg_c_over_a = -c_over_a
        steps.append(_step(f"{xvar}² {ba_disp}{xvar} = {_signed(neg_c_over_a)}", "move_constant"))

        # Step 3: (b/2a)²
        steps.append(_step(f"({_fmt(ba)}/2)² = {_fmt(half_ba_sq)}", "compute"))

        # Step 4: complete
        rhs = neg_c_over_a + half_ba_sq  # = q
        steps.append(_step(f"({xvar} {SCRATCH_PLUS} {_signed(half_ba)})² = {_fmt(rhs)}", "factor"))

        # Step 5: solve
        if q == 0:
            steps.append(_step(f"{xvar} = {_signed(-half_ba)}", "solve"))
            answer = _signed(-half_ba)
        else:
            sqrt_q = int(q ** 0.5)
            if sqrt_q * sqrt_q == q:
                x1 = -half_ba + sqrt_q
                x2 = -half_ba - sqrt_q
                steps.append(_step(f"{xvar} = {_signed(-half_ba)} ± {_fmt(sqrt_q)}", "sqrt"))
                steps.append(_step(f"{xvar} = {_signed(x1)} or {xvar} = {_signed(x2)}", "solve"))
                answer = f"{xvar} = {_signed(x1)} or {xvar} = {_signed(x2)}"
            else:
                steps.append(_step(f"{xvar} = {_signed(-half_ba)} ± √{_fmt(q)}", "sqrt"))
                answer = f"{_signed(-half_ba)} ± √{_fmt(q)}"

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )
