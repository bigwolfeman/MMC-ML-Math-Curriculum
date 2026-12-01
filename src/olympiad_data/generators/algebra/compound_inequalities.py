"""
Compound inequality generators for Stage 6.12.4-6.12.5.

Extends linear inequalities (6.12.1) with AND/OR compound forms.

Stages:
    6.12.4: AND compound — a < bx + c < d
    6.12.5: OR compound — bx + c < a OR bx + c > d

All scratchpads are pure symbols. No NLP.
"""

from __future__ import annotations

import random
from typing import List

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_ARROW,
    SCRATCH_LT,
    SCRATCH_GT,
    SCRATCH_LE,
    SCRATCH_GE,
)
from olympiad_data.generators.algebra.formula_bank import pick_variables

__all__ = [
    "CompoundInequalityAndGenerator",
    "CompoundInequalityOrGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt(n: int) -> str:
    return f"{n:,}"


def _signed(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(n))}"
    return _fmt(n)


class _CompoundBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


# =========================================================================
# 6.12.4: AND compound inequality
# a < bx + c < d → (a−c)/b < x < (d−c)/b
# Handles sign flip when b is negative
# =========================================================================

@GeneratorRegistry.register("compound_ineq_and")
class CompoundInequalityAndGenerator(_CompoundBase):
    """6.12.4 — AND compound inequalities: a < bx + c < d."""

    @property
    def stage(self) -> str:
        return "6.12.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["compound_ineq_and"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyztw"))
        use_strict = rng.choice([True, False])
        lt = SCRATCH_LT if use_strict else SCRATCH_LE

        # b must divide cleanly into (a-c) and (d-c)
        b = rng.choice([1, 2, 3, 4, 5, -1, -2, -3, -4, -5])
        while b == 0:
            b = rng.randint(-5, 5)

        c = rng.randint(-10, 10)
        # For b == 1 (positive unit coefficient) there is no division step, so the
        # trace is [restate original] → [subtract c]. If c == 0 the original is
        # already ``lo < x < hi`` and those two lines collide. Force a nonzero
        # constant so the subtraction is a genuine transformation.
        if b == 1 and c == 0:
            c = rng.choice([-1, 1]) * rng.randint(1, 10)

        # Pick solution bounds
        lo = rng.randint(-8, 3)
        hi = lo + rng.randint(1, 8)

        # a = b*lo + c, d = b*hi + c
        if b > 0:
            a_val = b * lo + c
            d_val = b * hi + c
        else:
            # When b < 0, inequalities flip: b*hi + c < bx+c < b*lo + c
            a_val = b * hi + c
            d_val = b * lo + c

        # Build middle expression
        if abs(b) == 1:
            if b == 1:
                mid = xvar
            else:
                mid = f"{SCRATCH_MINUS}{xvar}"
        else:
            mid = f"{_fmt(b)}{xvar}"

        if c > 0:
            mid_full = f"{mid} {SCRATCH_PLUS} {_fmt(c)}"
        elif c < 0:
            mid_full = f"{mid} {SCRATCH_MINUS} {_fmt(abs(c))}"
        else:
            mid_full = mid

        equation = f"{_signed(a_val)} {lt} {mid_full} {lt} {_signed(d_val)}"

        answer = f"{_signed(lo)} {lt} {xvar} {lt} {_signed(hi)}"

        steps = []
        if b == 1:
            # Positive unit coefficient: dividing by 1 is a no-op, so the natural
            # trace is [restate original] → [subtract c to isolate x]. c is forced
            # nonzero (see above) so these two lines are always distinct.
            steps.append(_step(f"{_signed(a_val)} {lt} {mid_full} {lt} {_signed(d_val)}", "restate"))
            op = "subtract" if c > 0 else "add"
            steps.append(_step(f"{_signed(a_val - c)} {lt} {xvar} {lt} {_signed(d_val - c)}", op))
        else:
            # Step 1: subtract c from all three parts (or restate the bx form if
            # c == 0). ``mid`` is the bx term without the constant.
            if c != 0:
                steps.append(_step(
                    f"{_signed(a_val - c)} {lt} {mid} {lt} {_signed(d_val - c)}",
                    "subtract" if c > 0 else "add",
                ))
            else:
                steps.append(_step(f"{_signed(a_val)} {lt} {mid} {lt} {_signed(d_val)}", "restate"))

            # Step 2: divide by b
            if b > 1:
                # ``divide`` already yields ``lo < x < hi`` (== the answer); no
                # redundant "result" restatement is emitted.
                steps.append(_step(answer, "divide"))
            else:
                # b < 0: dividing flips the inequality direction, so the divide
                # line (hi > x > lo) differs from the reoriented result line.
                gt = SCRATCH_GT if use_strict else SCRATCH_GE
                if b == -1:
                    steps.append(_step(f"× ({SCRATCH_MINUS}1) {SCRATCH_ARROW} flip", "sign_flip"))
                    steps.append(_step(f"{_signed(hi)} {gt} {xvar} {gt} {_signed(lo)}", "negate"))
                else:
                    steps.append(_step(f"÷ ({_signed(b)}) {SCRATCH_ARROW} flip", "sign_flip"))
                    steps.append(_step(f"{_signed(hi)} {gt} {xvar} {gt} {_signed(lo)}", "divide"))
                steps.append(_step(answer, "result"))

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
# 6.12.5: OR compound inequality
# bx + c < a OR bx + c > d
# =========================================================================

@GeneratorRegistry.register("compound_ineq_or")
class CompoundInequalityOrGenerator(_CompoundBase):
    """6.12.5 — OR compound inequalities: bx + c < a OR bx + c > d."""

    @property
    def stage(self) -> str:
        return "6.12.5"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["compound_ineq_or"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyztw"))
        use_strict = rng.choice([True, False])
        lt = SCRATCH_LT if use_strict else SCRATCH_LE
        gt = SCRATCH_GT if use_strict else SCRATCH_GE

        b = rng.choice([1, 2, 3, -1, -2, -3])
        c = rng.randint(-8, 8)

        lo = rng.randint(-8, 0)
        hi = lo + rng.randint(3, 10)

        # Boundaries in original expression space
        a_val = b * lo + c
        d_val = b * hi + c
        if b < 0:
            a_val, d_val = d_val, a_val

        # Build expression
        if abs(b) == 1:
            expr = xvar if b == 1 else f"{SCRATCH_MINUS}{xvar}"
        else:
            expr = f"{_fmt(b)}{xvar}"
        if c > 0:
            expr_full = f"{expr} {SCRATCH_PLUS} {_fmt(c)}"
        elif c < 0:
            expr_full = f"{expr} {SCRATCH_MINUS} {_fmt(abs(c))}"
        else:
            expr_full = expr

        equation = f"{expr_full} {lt} {_signed(a_val)} or {expr_full} {gt} {_signed(d_val)}"

        steps = []
        # Solve each part independently
        # Part 1: expr < a_val
        steps.append(_step(f"{expr_full} {lt} {_signed(a_val)}", "part_1"))
        if c != 0:
            steps.append(_step(f"{expr} {lt} {_signed(a_val - c)}", "subtract" if c > 0 else "add"))
        if abs(b) != 1:
            if b > 0:
                steps.append(_step(f"{xvar} {lt} {_signed(lo)}", "divide"))
            else:
                steps.append(_step(f"{xvar} {gt} {_signed(lo)}", "divide_flip"))
        elif b == -1:
            steps.append(_step(f"{xvar} {gt} {_signed(lo)}", "negate_flip"))

        # Part 2: expr > d_val
        steps.append(_step(f"{expr_full} {gt} {_signed(d_val)}", "part_2"))
        if c != 0:
            steps.append(_step(f"{expr} {gt} {_signed(d_val - c)}", "subtract" if c > 0 else "add"))
        if abs(b) != 1:
            if b > 0:
                steps.append(_step(f"{xvar} {gt} {_signed(hi)}", "divide"))
            else:
                steps.append(_step(f"{xvar} {lt} {_signed(hi)}", "divide_flip"))
        elif b == -1:
            steps.append(_step(f"{xvar} {lt} {_signed(hi)}", "negate_flip"))

        answer = f"{xvar} {lt} {_signed(lo)} or {xvar} {gt} {_signed(hi)}"
        steps.append(_step(answer, "result"))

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
