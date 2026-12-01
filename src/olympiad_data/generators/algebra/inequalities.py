"""
Inequality generators for Stage 5-6 (Algebra).

This module provides generators for:
- Linear inequalities: ax + b < c (5.6)
- Quadratic inequalities: x^2 - 4 > 0 (6.9)

All problems generate by picking answer first, then constructing problem.
"""

import random
import math
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import (
    SCRATCH_DIV,
    SCRATCH_MINUS,
    SCRATCH_TIMES,
)


@GeneratorRegistry.register("inequality_linear_5f")
class LinearInequalityGenerator(ProblemGenerator):
    """
    Generator for linear inequality problems (Stage 5.6).

    Produces problems like:
    - "Solve $x + 5 < 12$" with answer "x < 7"
    - "Solve $3x > 12$" with answer "x > 4"
    - "Solve $2x - 3 \\leq 7$" with answer "x \\leq 5"

    Generates by: pick x (solution), create inequality.
    """

    @property
    def stage(self) -> str:
        return "5.6"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "ineq_add",
            "ineq_sub",
            "ineq_mul_pos",
            "ineq_div_pos",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a linear inequality problem."""
        params = self.get_difficulty_params(difficulty)

        # The rng must be resolved BEFORE the lane is chosen. Until 2026-08-01 the
        # lane came from the GLOBAL `random` module while everything after it came
        # from `_rng`, so `generate(_rng=random.Random(seed))` was only partly
        # seeded: the same seed drew a different lane on every run. That makes a
        # shard non-reproducible from its seed and makes any seeded audit of this
        # stage flaky in its lane mix.
        rng = kwargs.get("_rng", random)

        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        x = rng.randint(params["x_min"], params["x_max"])

        # `x` is the SOLUTION BOUND; each branch builds an inequality that has it.
        # The branch owns both sides of that contract -- the equation it renders and
        # the bound it claims -- because splitting them is how `ineq_div_pos` came to
        # ship a wrong answer on 100% of its draws (fixed 2026-08-01): it built
        # `x/a <= a*x`, whose true bound is a^2*x, while a separate `answer` block
        # further down assumed the bound was always `x`.
        if problem_type == "ineq_add":
            b = rng.randint(1, params["b_max"])
            c = x + b
            symbol = "<"
            op_name = "subtract"
            op_val = b
            equation = f"x + {b} {symbol} {c}"
        elif problem_type == "ineq_sub":
            b = rng.randint(1, params["b_max"])
            c = x - b
            symbol = "<"
            op_name = "add"
            op_val = b
            equation = f"x - {b} {symbol} {c}"
        elif problem_type == "ineq_mul_pos":
            a = rng.randint(2, params["a_max"])
            c = a * x
            symbol = ">"
            op_name = "divide_by"
            op_val = a
            equation = f"{a}x {symbol} {c}"
        else:  # ineq_div_pos:  x/a <= c  has bound a*c, so the bound must be a multiple of a
            a = rng.randint(2, params["a_max"])
            x = a * x
            c = x // a
            symbol = "\\leq"
            op_name = "multiply_by"
            op_val = a
            equation = f"\\frac{{x}}{{{a}}} {symbol} {c}"

        answer = f"x {symbol} {x}"

        problem_data = {
            "x": x,
            "c": c,
            "symbol": symbol,
            "op_name": op_name,
            "op_val": op_val,
            "equation": equation,
            "answer": answer,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        question = f"{{{{SOLVE_INEQUALITY_QUERY}}}} ${equation}$"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"SOLVE_INEQUALITY_QUERY": "SOLVE_INEQUALITY_QUERY"},
            numeric_answer=float(x),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "x_min": 2,
            "x_max": 5 + int(difficulty * 8),
            "a_max": 2 + int(difficulty * 3),
            "b_max": 3 + int(difficulty * 5),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        x = problem_data["x"]
        c = problem_data["c"]
        symbol = problem_data["symbol"]
        op_name = problem_data["op_name"]
        op_val = problem_data["op_val"]
        answer = problem_data["answer"]

        # Canonical restatement of the ORIGINAL inequality. Until 2026-08-01 step 0
        # read `Solve for $x$: $< 8$` -- the relation glyph followed by the answer,
        # with the problem itself absent. That put the 10-15x weighted answer on
        # trace line 0 in 100% of draws and left nothing to derive.
        #
        # The relation symbol is carried through verbatim (`\leq`, not the UTF-8
        # glyph) so the trace, the question and the graded answer all spell it the
        # same way. Arithmetic operators the DERIVATION introduces are UTF-8 per
        # the scratchpad notation contract.
        # `ineq_sub` draws c = x - b, which goes NEGATIVE, and Python's str() would
        # put an ASCII hyphen into a line that already uses U+2212 for the operator.
        def _n(value: int) -> str:
            return f"{SCRATCH_MINUS}{-value}" if value < 0 else f"{value}"

        rhs = _n(c)

        if op_name == "subtract":            # x + k < c
            lhs, inverse = f"x + {op_val}", f"{SCRATCH_MINUS} {op_val}"
            check = f"{x} + {op_val} = {rhs}"
        elif op_name == "add":               # x − k < c
            lhs, inverse = f"x {SCRATCH_MINUS} {op_val}", f"+ {op_val}"
            check = f"{x} {SCRATCH_MINUS} {op_val} = {rhs}"
        elif op_name == "divide_by":         # kx > c
            lhs, inverse = f"{op_val}x", f"{SCRATCH_DIV} {op_val}"
            check = f"{op_val} {SCRATCH_TIMES} {x} = {rhs}"
        else:                                # x/k ≤ c
            lhs, inverse = f"\\frac{{x}}{{{op_val}}}", f"{SCRATCH_TIMES} {op_val}"
            check = f"{x} {SCRATCH_DIV} {op_val} = {rhs}"

        return (
            ReasoningStep(content=f"${lhs} {symbol} {rhs}$", operation="setup"),
            # One transformation: the same inverse operation on both sides. A
            # positive multiplier/divisor preserves the direction, so the relation
            # is unchanged -- which is why every lane draws its operand positive.
            ReasoningStep(
                content=f"${lhs} {inverse} {symbol} {rhs} {inverse}$",
                operation=op_name,
                justification="same operation on both sides preserves the relation",
            ),
            ReasoningStep(content=f"${answer}$", operation="result"),
            # Substituting the bound turns the inequality into an equality: this
            # verifies the bound rather than restating it.
            ReasoningStep(content=f"${check}$", operation="check"),
        )


# ---------------------------------------------------------------------------
# Stage 6.12.1 -- linear inequalities
# ---------------------------------------------------------------------------
#
# The substage was an eight-entry `cases` dict of fully written-out problems, so
# 2,000 seeds produced eight questions and `linear_ineq_diversity_b_6_12_1` --
# a subclass with an empty body -- reproduced all eight byte-for-byte. Every
# instance is now drawn, answer-first, so the bound is always exact; the shape
# name still fixes the procedure and is stated in the question.
#
# The relation is drawn too, and the two negative shapes FLIP it. That is the
# lesson of the substage, and it stays a function of the question because both
# the relation and the sign of the coefficient are visible in it.

def _num(value: int) -> str:
    """A signed integer in canonical trace notation (UTF-8 minus, not ASCII).

    Mirrors the identical helper in `algebra/absolute_value.py`; the shared home
    for it would be `core/symbol_spin.py`, which this module does not own.
    """
    return f"{SCRATCH_MINUS}{-value}" if value < 0 else f"{value}"


_INEQUALITY_RELATIONS = ("<", ">", "\\leq", "\\geq")
_FLIPPED_RELATION = {"<": ">", ">": "<", "\\leq": "\\geq", "\\geq": "\\leq"}

_STAGE6_LINEAR_INEQUALITY_TYPES = (
    "add_shift",                # lane a
    "subtract_shift",           # lane b
    "multiply_positive",        # lane a
    "divide_positive",          # lane b
    "multiply_negative_flip",   # lane a
    "divide_negative_flip",     # lane b
    "fraction_coefficient",     # lane a
    "decimal_coefficient",      # lane b
)


@GeneratorRegistry.register("linear_ineq_diversity_6_12_1")
class Stage6LinearInequalityDiversityGenerator(ProblemGenerator):
    """Stage 6.12.1 linear inequalities.

    `_lane` splits the eight shapes across the two registrations; the stage
    still sees all eight because `ShardManager` picks a generator per SAMPLE
    (`rng.choice(generators)`), not once per shard.
    """

    _lane = "a"

    @property
    def stage(self) -> str:
        return "6.12.1"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return list(_STAGE6_LINEAR_INEQUALITY_TYPES[0 if self._lane == "a" else 1::2])

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        steps = problem_data.get("steps")
        if steps is None:
            raise ValueError("Stage 6 inequality diversity reasoning requires precomputed steps")
        return tuple(steps)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        builder = getattr(self, f"_build_{problem_type}", None)
        if builder is None:
            raise ValueError(
                f"{type(self).__name__} (6.12.1, lane {self._lane}) has no shape "
                f"named {problem_type!r}; it serves {self.problem_types}"
            )
        relation = rng.choice(_INEQUALITY_RELATIONS)
        question_lhs, steps, bound, solved_relation = builder(rng, relation)
        return Problem(
            question_template=(
                f"Solve inequality-{problem_type.replace('_', '-')} "
                f"${question_lhs} {relation} {bound[0]}$"
            ),
            steps=tuple(steps),
            answer=f"x {solved_relation} {bound[1]}",
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={},
            symbolic_answer=f"x {solved_relation} {bound[1]}",
        )

    # -- lane a --------------------------------------------------------------

    def _build_add_shift(self, rng, relation):
        shift = rng.randint(1, 999)
        right = rng.randint(-999, 999)
        solution = right - shift
        steps = (
            ReasoningStep(f"$x+{shift}{relation}{_num(right)}$", "setup"),
            ReasoningStep(
                f"$x{relation}{_num(right)}{SCRATCH_MINUS}{shift}$", "subtract_both_sides"
            ),
            ReasoningStep(f"$x{relation}{_num(solution)}$", "result"),
        )
        return f"x + {shift}", steps, (right, solution), relation

    def _build_multiply_positive(self, rng, relation):
        coefficient = rng.randint(2, 99)
        solution = rng.randint(-999, 999)
        right = coefficient * solution
        steps = (
            ReasoningStep(f"${coefficient}x{relation}{_num(right)}$", "setup"),
            ReasoningStep(
                f"$x{relation}{_num(right)}{SCRATCH_DIV}{coefficient}$", "divide_both_sides"
            ),
            ReasoningStep(f"$x{relation}{_num(solution)}$", "result"),
        )
        return f"{coefficient}x", steps, (right, solution), relation

    def _build_multiply_negative_flip(self, rng, relation):
        coefficient = rng.randint(2, 99)
        solution = rng.randint(-999, 999)
        right = -coefficient * solution
        flipped = _FLIPPED_RELATION[relation]
        steps = (
            ReasoningStep(f"${SCRATCH_MINUS}{coefficient}x{relation}{_num(right)}$", "setup"),
            ReasoningStep(
                f"$x{flipped}{_num(right)}{SCRATCH_DIV}({SCRATCH_MINUS}{coefficient})$",
                "divide_by_negative_flips",
            ),
            ReasoningStep(f"$x{flipped}{_num(solution)}$", "result"),
        )
        return f"-{coefficient}x", steps, (right, solution), flipped

    def _build_fraction_coefficient(self, rng, relation):
        numerator = rng.randint(2, 12)
        denominator = rng.randint(2, 12)
        while math.gcd(numerator, denominator) != 1 or denominator == 1:
            denominator = denominator % 12 + 1
        multiple = rng.randint(-99, 99)
        solution = denominator * multiple
        right = numerator * multiple
        lhs = f"\\frac{{{numerator}}}{{{denominator}}}x"
        steps = (
            ReasoningStep(f"${lhs}{relation}{_num(right)}$", "setup"),
            ReasoningStep(
                f"$x{relation}{_num(right)}{SCRATCH_TIMES}"
                f"\\frac{{{denominator}}}{{{numerator}}}$",
                "multiply_by_reciprocal",
            ),
            ReasoningStep(f"$x{relation}{_num(solution)}$", "result"),
        )
        return lhs, steps, (right, solution), relation

    # -- lane b --------------------------------------------------------------

    def _build_subtract_shift(self, rng, relation):
        shift = rng.randint(1, 999)
        right = rng.randint(-999, 999)
        solution = right + shift
        steps = (
            ReasoningStep(f"$x{SCRATCH_MINUS}{shift}{relation}{_num(right)}$", "setup"),
            ReasoningStep(f"$x{relation}{_num(right)}+{shift}$", "add_both_sides"),
            ReasoningStep(f"$x{relation}{_num(solution)}$", "result"),
        )
        return f"x - {shift}", steps, (right, solution), relation

    def _build_divide_positive(self, rng, relation):
        divisor = rng.randint(2, 99)
        right = rng.randint(-99, 99)
        solution = divisor * right
        lhs = f"\\frac{{x}}{{{divisor}}}"
        steps = (
            ReasoningStep(f"${lhs}{relation}{_num(right)}$", "setup"),
            ReasoningStep(
                f"$x{relation}{_num(right)}{SCRATCH_TIMES}{divisor}$", "multiply_both_sides"
            ),
            ReasoningStep(f"$x{relation}{_num(solution)}$", "result"),
        )
        return lhs, steps, (right, solution), relation

    def _build_divide_negative_flip(self, rng, relation):
        divisor = rng.randint(2, 99)
        right = rng.randint(-99, 99)
        solution = -divisor * right
        flipped = _FLIPPED_RELATION[relation]
        lhs = f"\\frac{{x}}{{-{divisor}}}"
        trace_lhs = f"\\frac{{x}}{{{SCRATCH_MINUS}{divisor}}}"
        steps = (
            ReasoningStep(f"${trace_lhs}{relation}{_num(right)}$", "setup"),
            ReasoningStep(
                f"$x{flipped}{_num(right)}{SCRATCH_TIMES}({SCRATCH_MINUS}{divisor})$",
                "multiply_by_negative_flips",
            ),
            ReasoningStep(f"$x{flipped}{_num(solution)}$", "result"),
        )
        return lhs, steps, (right, solution), flipped

    def _build_decimal_coefficient(self, rng, relation):
        tenths = rng.randint(1, 9)
        multiple = rng.randint(-99, 99)
        solution = 10 * multiple
        right = tenths * multiple
        lhs = f"0.{tenths}x"
        steps = (
            ReasoningStep(f"${lhs}{relation}{_num(right)}$", "setup"),
            ReasoningStep(
                f"$x{relation}{_num(right)}{SCRATCH_DIV}0.{tenths}$", "divide_both_sides"
            ),
            ReasoningStep(f"$x{relation}{_num(solution)}$", "result"),
        )
        return lhs, steps, (right, solution), relation


@GeneratorRegistry.register("linear_ineq_diversity_b_6_12_1")
class Stage6LinearInequalityDiversityGeneratorB(Stage6LinearInequalityDiversityGenerator):
    """The second registration for 6.12.1; it owns the other four shapes."""

    _lane = "b"


@GeneratorRegistry.register("inequality_quadratic_6i")
class QuadraticInequalityGenerator(ProblemGenerator):
    """
    Generator for quadratic inequality problems (Stage 6.9).

    Produces problems like:
    - "Solve $x^2 - 4 > 0$" with answer "x < -2 or x > 2"
    - "Solve $x^2 - 9 \\leq 0$" with answer "-3 \\leq x \\leq 3"

    Generates by: pick roots, construct quadratic, determine solution.
    """

    @property
    def stage(self) -> str:
        return "6.9"

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "ineq_quad_gt",
            "ineq_quad_lt",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a quadratic inequality problem."""
        params = self.get_difficulty_params(difficulty)

        # The rng must be resolved BEFORE the lane is chosen. Until 2026-08-01 the
        # lane came from the GLOBAL `random` module while everything after it came
        # from `_rng`, so `generate(_rng=random.Random(seed))` was only partly
        # seeded: the same seed drew a different lane on every run. That makes a
        # shard non-reproducible from its seed and makes any seeded audit of this
        # stage flaky in its lane mix.
        rng = kwargs.get("_rng", random)

        if problem_type is None:
            problem_type = rng.choice(self.problem_types)

        # The equation surface is x^2 - K (no linear term), which factors as (x-a)(x+a)
        # ONLY for symmetric roots. r1,r2 were drawn independently, so (x-r1)(x-r2) was
        # false — and the answer wrong — whenever r1 != -r2. Use symmetric roots ±a.
        a_root = rng.randint(params["r_min"], params["r_max"])
        r1, r2 = -a_root, a_root

        c = r1 * r2

        if problem_type == "ineq_quad_gt":
            equation = f"x^2 - {-c} > 0"
            symbol = ">"
            if r1 == r2:
                answer = f"x \\neq {r1}"
            else:
                answer = f"x < {r1} \\text{{ or }} x > {r2}"
        else:
            equation = f"x^2 - {-c} \\leq 0"
            symbol = "\\leq"
            answer = f"{r1} \\leq x \\leq {r2}"

        problem_data = {
            "r1": r1,
            "r2": r2,
            "c": c,
            "equation": equation,
            "symbol": symbol,
            "answer": answer,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        question = f"{{{{SOLVE_INEQUALITY_QUERY}}}} ${equation}$"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"SOLVE_INEQUALITY_QUERY": "SOLVE_INEQUALITY_QUERY"},
            numeric_answer=float(r1),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "r_min": 2,
            "r_max": 3 + int(difficulty * 3),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        r1 = problem_data["r1"]
        r2 = problem_data["r2"]
        c = problem_data["c"]
        symbol = problem_data["symbol"]
        answer = problem_data["answer"]
        problem_type = problem_data["problem_type"]

        # Canonical trace notation: UTF-8 minus, matching 5.6/6.10/6.11 in this
        # family. The relation symbol is carried verbatim so the trace, question
        # and graded answer spell it identically.
        def _n(value: int) -> str:
            return f"{SCRATCH_MINUS}{-value}" if value < 0 else f"{value}"

        def _fac(r: int) -> str:
            return f"(x {SCRATCH_MINUS} {r})" if r >= 0 else f"(x + {-r})"

        steps = [
            ReasoningStep(
                content=f"$x^2 {SCRATCH_MINUS} {-c} {symbol} 0$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"${_fac(r1)}{_fac(r2)} {symbol} 0$",
                operation="factor",
                justification=f"roots at {r1}, {r2}",
            ),
        ]

        # This IS the result line -- until 2026-08-01 it was followed by a `$=
        # {answer}$` step that restated it verbatim, which is ceremony: a line the
        # model can emit without doing anything.
        if problem_type == "ineq_quad_gt":
            steps.append(ReasoningStep(
                content=f"$x < {_n(r1)} \\text{{ or }} x > {_n(r2)}$",
                operation="result",
                justification="product > 0 when factors have same sign",
            ))
        else:
            steps.append(ReasoningStep(
                content=f"${_n(r1)} \\leq x \\leq {_n(r2)}$",
                operation="result",
                justification="product \\leq 0 when factors have opposite sign",
            ))

        # Each boundary root drives the quadratic to exactly 0, which is what makes
        # it the boundary.
        steps.append(ReasoningStep(
            content=f"$({_n(r1)})^2 {SCRATCH_MINUS} {-c} = 0$, $({_n(r2)})^2 {SCRATCH_MINUS} {-c} = 0$",
            operation="check",
        ))

        return tuple(steps)
