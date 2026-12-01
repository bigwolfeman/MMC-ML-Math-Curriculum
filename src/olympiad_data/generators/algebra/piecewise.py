"""
Piecewise function generators for Stage 6.16.

Stages:
    6.16.1: Piecewise evaluation — given x, pick the right branch and compute
    6.16.2: Piecewise solve — find x where f(x) = k across branches

All scratchpads are pure symbols. No NLP.
"""

from __future__ import annotations

import random
from fractions import Fraction
from typing import List, Tuple

from olympiad_data.core.types import Domain, ReasoningStep
from olympiad_data.generators.base import Problem, ProblemGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.geometry.strategy_common import spin_question
from olympiad_data.language.query_templates import (
    compute_phrasings,
    slots_in,
    solve_phrasings,
)
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_MINUS,
    SCRATCH_PLUS,
    SCRATCH_ARROW,
    SCRATCH_GE,
    SCRATCH_LT,
)

__all__ = [
    "PiecewiseEvalGenerator",
    "PiecewiseSolveGenerator",
]


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=f"${content}$", operation=operation)


def _fmt(n: int) -> str:
    return f"{n:,}"


def _signed(n: int) -> str:
    if n < 0:
        return f"{SCRATCH_MINUS}{_fmt(abs(n))}"
    return _fmt(n)


def _signed_rational(q: Fraction) -> str:
    """An exact branch solution: ``−6``, ``24/5``, ``−21/2``."""
    if q.denominator == 1:
        return _signed(q.numerator)
    sign = SCRATCH_MINUS if q < 0 else ""
    return f"{sign}{_fmt(abs(q.numerator))}/{_fmt(q.denominator)}"


def _build_linear(a: int, b: int, var: str) -> str:
    if a == 1:
        s = var
    elif a == -1:
        s = f"{SCRATCH_MINUS}{var}"
    else:
        s = f"{_fmt(a)}{var}"
    if b == 0:
        return s
    elif b > 0:
        return f"{s} {SCRATCH_PLUS} {_fmt(b)}"
    else:
        return f"{s} {SCRATCH_MINUS} {_fmt(abs(b))}"


class _PiecewiseBase(ProblemGenerator):
    def generate_reasoning(self, problem_data):
        return ()


def _make_piecewise_parts(
    rng: random.Random,
    xvar: str,
) -> Tuple[int, int, int, int, int, str]:
    """Generate a 2-branch piecewise: f(x) = {a1*x + b1 if x < boundary, a2*x + b2 if x >= boundary}.

    Returns (a1, b1, a2, b2, boundary, display_str).
    """
    boundary = rng.randint(-5, 5)
    a1 = rng.randint(1, 5) * rng.choice([-1, 1])
    b1 = rng.randint(-9, 9)
    a2 = rng.randint(1, 5) * rng.choice([-1, 1])
    b2 = rng.randint(-9, 9)
    while a1 == a2 and b1 == b2:
        a2 = rng.randint(1, 5) * rng.choice([-1, 1])
        b2 = rng.randint(-9, 9)

    # A branch that renders as bare "x" (a == 1, b == 0) is already solved, so
    # its branch line would byte-duplicate the following "x = k" solve line.
    # Give any such branch a nonzero offset.
    if a1 == 1 and b1 == 0:
        b1 = rng.choice([v for v in range(-9, 10) if v != 0])
    if a2 == 1 and b2 == 0:
        b2 = rng.choice([v for v in range(-9, 10) if v != 0])

    expr1 = _build_linear(a1, b1, xvar)
    expr2 = _build_linear(a2, b2, xvar)

    display = f"f({xvar}) = {{{expr1}, {xvar} {SCRATCH_LT} {_signed(boundary)}; {expr2}, {xvar} {SCRATCH_GE} {_signed(boundary)}}}"

    return a1, b1, a2, b2, boundary, display


# =========================================================================
# 6.16.1: Piecewise evaluation
# =========================================================================

@GeneratorRegistry.register("piecewise_eval")
class PiecewiseEvalGenerator(_PiecewiseBase):
    """6.16.1 — Evaluate piecewise function at a given x."""

    @property
    def stage(self) -> str:
        return "6.16.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["piecewise_eval"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyz"))
        a1, b1, a2, b2, boundary, display = _make_piecewise_parts(rng, xvar)

        # Pick evaluation point
        if rng.random() < 0.5:
            x_val = rng.randint(boundary - 8, boundary - 1)  # below boundary
            use_branch = 1
        else:
            x_val = rng.randint(boundary, boundary + 8)  # at or above boundary
            use_branch = 2

        if use_branch == 1:
            result = a1 * x_val + b1
            expr_used = _build_linear(a1, b1, xvar)
            cond = f"{_signed(x_val)} {SCRATCH_LT} {_signed(boundary)}"
        else:
            result = a2 * x_val + b2
            expr_used = _build_linear(a2, b2, xvar)
            cond = f"{_signed(x_val)} {SCRATCH_GE} {_signed(boundary)}"

        steps = []
        steps.append(_step(f"{xvar} = {_signed(x_val)} {SCRATCH_ARROW} {cond}", "check_condition"))
        steps.append(_step(f"f({_signed(x_val)}) = {_build_linear(a1 if use_branch == 1 else a2, b1 if use_branch == 1 else b2, f'({_signed(x_val)})')}", "substitute"))
        steps.append(_step(f"= {_signed(result)}", "compute"))

        # D-19: `{{COMPUTE_QUERY}}` alone could draw "What does", which needs
        # a trailing verb this call site never supplied. `compute_phrasings`
        # splices the complement bank whenever it draws the complement-taking
        # half. Last rng event in generate(), so the numbers are fixed already.
        question = spin_question(
            rng, *compute_phrasings(f"${display}$, $f({_signed(x_val)})$")
        )
        answer = _signed(result)

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(result),
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots=slots_in(question),
        )


# =========================================================================
# 6.16.2: Piecewise solve
# Find x where f(x) = k — check each branch
# =========================================================================

@GeneratorRegistry.register("piecewise_solve")
class PiecewiseSolveGenerator(_PiecewiseBase):
    """6.16.2 — Solve f(x) = k for piecewise functions."""

    @property
    def stage(self) -> str:
        return "6.16.2"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return ["piecewise_solve"]

    def generate(self, problem_type=None, difficulty=0.5, _rng=None, **kwargs) -> Problem:
        rng = _rng if _rng is not None else random.Random()

        xvar = rng.choice(list("xyz"))
        a1, b1, a2, b2, boundary, display = _make_piecewise_parts(rng, xvar)

        # Pick a target k that has a valid solution in branch 1 (x < boundary).
        # Reject any k where branch 2 solves to the SAME x as branch 1: that would
        # emit two byte-identical `x = v` solve lines (one valid, one rejected).
        x_try = rng.randint(boundary - 10, boundary - 1)
        k = a1 * x_try + b1
        for _ in range(20):
            x_try = rng.randint(boundary - 10, boundary - 1)
            k = a1 * x_try + b1
            if a2 != 0 and (k - b2) % a2 == 0 and (k - b2) // a2 == x_try:
                continue
            break

        steps = []
        solutions: List[Fraction] = []

        # D-56 (Q-DSL W1, 2026-11-06): both branches are ALWAYS solved, exactly. Branch 2
        # used to be checked only when (k − b2)/a2 was an integer, so a rational solution
        # in its domain (24/5 ≥ 2) was dropped from the answer and its branch never
        # appeared in the trace. The answer is now the full solution set; the trace
        # shape is fixed (both branches, then a check or the two-solution result).
        for expr, a, b, valid, ok_txt, bad_txt, branch in (
            (_build_linear(a1, b1, xvar), a1, b1, lambda v: v < boundary, SCRATCH_LT, SCRATCH_GE, "branch_1"),
            (_build_linear(a2, b2, xvar), a2, b2, lambda v: v >= boundary, SCRATCH_GE, SCRATCH_LT, "branch_2"),
        ):
            root = Fraction(k - b, a)
            steps.append(_step(f"{expr} = {_signed(k)}", branch))
            steps.append(_step(f"{xvar} = {_signed_rational(root)}", "solve"))
            if valid(root):
                steps.append(_step(f"{_signed_rational(root)} {ok_txt} {_signed(boundary)} ✓", "validate"))
                if root not in solutions:
                    solutions.append(root)
            else:
                steps.append(_step(f"{_signed_rational(root)} {bad_txt} {_signed(boundary)} ✗", "reject"))

        if len(solutions) == 1:
            answer = f"{xvar} = {_signed_rational(solutions[0])}"
            # The winning branch's `solve` line already states x = v and
            # `validate` confirms its range; a bare `result` restatement would be
            # byte-identical to that solve line (min_steps forbids dropping it).
            # Emit a genuine back-substitution check instead.
            v = solutions[0]
            steps.append(_step(f"f({_signed_rational(v)}) = {_signed(k)} ✓", "check"))
        else:
            answer = f"{xvar} = {_signed_rational(solutions[0])} or {xvar} = {_signed_rational(solutions[1])}"
            steps.append(_step(answer, "result"))

        # D-19: see the sibling generator above; SOLVE_QUERY's "What makes" /
        # "For what value does" now live in paired banks with their complements.
        question = spin_question(
            rng, *solve_phrasings(f"${display}$, $f({xvar}) = {_signed(k)}$")
        )

        return Problem(
            question_template=question,
            answer=answer,
            numeric_answer=float(solutions[0]) if len(solutions) == 1 else None,
            stage=self.stage,
            domain=self.domain,
            difficulty=difficulty,
            steps=tuple(steps),
            problem_type=self.problem_types[0],
            spin_slots=slots_in(question),
        )
