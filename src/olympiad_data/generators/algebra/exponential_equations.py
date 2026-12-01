"""
Exponential equation generators for Stage 6.10.4-6.10.6.

Extends logarithms (6.10) with equations where the variable is in the exponent.

Stages:
    6.10.4: Integer solutions — 3^x = 81 → x = 4
    6.10.5: Log solutions — 5^x = 200 → x = log₅(200)
    6.10.6: Natural exponential — ℯ^(kx) = c → x = ln(c)/k

All scratchpads are pure symbols. No NLP.
"""

from __future__ import annotations

import math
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
    "ExponentialEqIntegerGenerator",
    "ExponentialEqLogGenerator",
    "ExponentialEqNaturalGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt(n: int) -> str:
    return f"{n:,}"


def _signed(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(n))}"
    return _fmt(n)


class _ExpBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


# =========================================================================
# 6.10.4: Integer exponent solutions
# b^x = n where n = b^k for some integer k
# =========================================================================

@GeneratorRegistry.register("exp_eq_integer")
class ExponentialEqIntegerGenerator(_ExpBase):
    """6.10.4 — Exponential equations with integer solutions."""

    @property
    def stage(self) -> str:
        return "6.10.4"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["exp_eq_integer"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyzntk"))

        base = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10])
        exp = rng.randint(1, 6)

        # Limit result size
        while base ** exp > 1_000_000:
            exp -= 1

        result = base ** exp

        # Optionally include negative exponents
        if rng.random() < 0.2 and exp <= 3:
            exp = -exp
            result = base ** (-exp)
            equation = f"{_fmt(base)}^{xvar} = 1/{_fmt(result)}"
            steps = []
            steps.append(_step(f"1/{_fmt(result)} = {_fmt(base)}^({SCRATCH_MINUS}{_fmt(-exp)})", "rewrite"))
            steps.append(_step(f"{xvar} = {_signed(exp)}", "match"))
            answer = _signed(exp)
        else:
            equation = f"{_fmt(base)}^{xvar} = {_fmt(result)}"
            steps = []
            # Show as power chain
            if exp <= 4:
                chain = f"{_fmt(base)}"
                for i in range(1, exp):
                    chain += f" {SCRATCH_TIMES} {_fmt(base)}"
                steps.append(_step(f"{_fmt(result)} = {chain} = {_fmt(base)}^{_fmt(exp)}", "factor"))
            else:
                steps.append(_step(f"{_fmt(base)}^{_fmt(exp)} = {_fmt(result)}", "verify"))
            steps.append(_step(f"{xvar} = {_fmt(exp)}", "match"))
            answer = _fmt(exp)

        question = f"{{{{SOLVE_QUERY}}}} ${equation}$?"

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(exp),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )


# =========================================================================
# 6.10.5: Log solutions
# b^x = c where c is NOT a power of b → x = log_b(c)
# =========================================================================

@GeneratorRegistry.register("exp_eq_log")
class ExponentialEqLogGenerator(_ExpBase):
    """6.10.5 — Exponential equations requiring logarithm answer."""

    @property
    def stage(self) -> str:
        return "6.10.5"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["exp_eq_log"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyzntk"))

        base = rng.choice([2, 3, 5, 7, 10])
        # Pick c that is NOT a perfect power of base
        powers = {base ** i for i in range(1, 10) if base ** i < 10000}
        c = rng.randint(10, 999)
        while c in powers:
            c = rng.randint(10, 999)

        equation = f"{_fmt(base)}^{xvar} = {_fmt(c)}"

        steps = []
        steps.append(_step(f"{xvar} = log_{{{_fmt(base)}}}({_fmt(c)})", "take_log"))

        # Show change of base
        if base != 10:
            steps.append(_step(f"{xvar} = log({_fmt(c)})/log({_fmt(base)})", "change_of_base"))

        answer = f"log_{{{_fmt(base)}}}({_fmt(c)})"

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
# 6.10.6: Natural exponential equations
# ℯ^(kx) = c → kx = ln(c) → x = ln(c)/k
# a·ℯ^(kx) = c → ℯ^(kx) = c/a → x = ln(c/a)/k
# =========================================================================

@GeneratorRegistry.register("exp_eq_natural")
class ExponentialEqNaturalGenerator(_ExpBase):
    """6.10.6 — Natural exponential equations with ℯ."""

    @property
    def stage(self) -> str:
        return "6.10.6"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["exp_eq_natural"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyznt"))

        pattern = rng.choice(["simple", "with_k", "with_a"])
        steps = []

        if pattern == "simple":
            # ℯ^x = c
            c = rng.randint(2, 100)
            equation = f"ℯ^{xvar} = {_fmt(c)}"
            steps.append(_step(f"{xvar} = ln({_fmt(c)})", "take_ln"))
            answer = f"ln({_fmt(c)})"

        elif pattern == "with_k":
            # ℯ^(kx) = c
            k = rng.choice([2, 3, 4, 5, -1, -2, -3])
            c = rng.randint(2, 100)
            if abs(k) == 1:
                k_disp = xvar if k == 1 else f"{SCRATCH_MINUS}{xvar}"
            else:
                k_disp = f"{_fmt(k)}{xvar}"
            equation = f"ℯ^({k_disp}) = {_fmt(c)}"
            steps.append(_step(f"{k_disp} = ln({_fmt(c)})", "take_ln"))
            if abs(k) != 1:
                steps.append(_step(f"{xvar} = ln({_fmt(c)})/{_fmt(k)}", "divide"))
                answer = f"ln({_fmt(c)})/{_fmt(k)}"
            elif k == -1:
                steps.append(_step(f"{xvar} = {SCRATCH_MINUS}ln({_fmt(c)})", "negate"))
                answer = f"{SCRATCH_MINUS}ln({_fmt(c)})"
            else:
                answer = f"ln({_fmt(c)})"

        else:  # with_a
            # a·ℯ^(kx) = c
            a = rng.choice([2, 3, 4, 5])
            k = rng.choice([1, 2, 3])
            c_total = a * rng.randint(2, 20)  # ensure c/a is integer
            c_div = c_total // a

            if k == 1:
                k_disp = xvar
            else:
                k_disp = f"{_fmt(k)}{xvar}"

            equation = f"{_fmt(a)}ℯ^({k_disp}) = {_fmt(c_total)}"
            steps.append(_step(f"ℯ^({k_disp}) = {_fmt(c_total)}/{_fmt(a)} = {_fmt(c_div)}", "divide"))
            steps.append(_step(f"{k_disp} = ln({_fmt(c_div)})", "take_ln"))
            if k != 1:
                steps.append(_step(f"{xvar} = ln({_fmt(c_div)})/{_fmt(k)}", "divide"))
                answer = f"ln({_fmt(c_div)})/{_fmt(k)}"
            else:
                answer = f"ln({_fmt(c_div)})"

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
