"""
Root and radical generators for Stage 10 (Advanced Mathematics).

This module provides generators for:
- Basic square and cube roots (10.3)
- Root simplification: sqrt(50) = 5*sqrt(2) (10.4)

All problems generate by picking values that produce perfect roots or
simplifiable radicals.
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
from olympiad_data.core.symbol_spin import spin_sqrt, SCRATCH_MINUS


@GeneratorRegistry.register("root_square_10c")
class SquareRootGenerator(ProblemGenerator):
    """
    Generator for square and cube root problems (Stage 10.3).

    Produces problems like:
    - "Compute $\\sqrt{144}$" with answer "12"
    - "Compute $\\sqrt[3]{27}$" with answer "3"
    - "Compute $\\sqrt[4]{16}$" with answer "2"

    Generates by: pick a perfect power, compute root.
    """

    @property
    def stage(self) -> str:
        return -2  # DEPRECATED: old Stage 10 moved out of active curriculum

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "square_root",
            "cube_root",
            "fourth_root",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a root problem."""
        params = self.get_difficulty_params(difficulty)

        if problem_type is None:
            problem_type = random.choice(self.problem_types)

        rng = kwargs.get("_rng", random)

        if problem_type == "square_root":
            root = rng.randint(2, params["root_max"])
            radicand = root * root
            root_type = 2
        elif problem_type == "cube_root":
            root = rng.randint(2, params["root_max"] // 2)
            radicand = root * root * root
            root_type = 3
        else:  # fourth_root
            root = rng.randint(2, 4)
            radicand = root ** 4
            root_type = 4

        problem_data = {
            "radicand": radicand,
            "root": root,
            "root_type": root_type,
            "problem_type": problem_type,
        }
        steps = self.generate_reasoning(problem_data)

        if root_type == 2:
            question = f"{{{{COMPUTE_ROOT}}}} $\\sqrt{{{radicand}}}$"
        elif root_type == 3:
            question = f"{{{{COMPUTE_ROOT}}}} $\\sqrt[3]{{{radicand}}}$"
        else:
            question = f"{{{{COMPUTE_ROOT}}}} $\\sqrt[{root_type}]{{{radicand}}}$"

        return Problem(
            question_template=question,
            steps=steps,
            answer=str(root),
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_ROOT": "COMPUTE_ROOT"},
            numeric_answer=float(root),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "root_max": 10 + int(difficulty * 10),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        radicand = problem_data["radicand"]
        root = problem_data["root"]
        root_type = problem_data["root_type"]

        if root_type == 2:
            sqrt_str = f"\\sqrt{{{radicand}}}"
        elif root_type == 3:
            sqrt_str = f"\\sqrt[3]{{{radicand}}}"
        else:
            sqrt_str = f"\\sqrt[{root_type}]{{{radicand}}}"

        steps = [
            ReasoningStep(
                content=f"${sqrt_str}$",
                operation="setup",
            ),
        ]

        if root_type == 2:
            steps.append(ReasoningStep(
                content=f"${root} \\times {root}$",
                operation="find_factor",
            ))
        elif root_type == 3:
            steps.append(ReasoningStep(
                content=f"${root} \\times {root} \\times {root}$",
                operation="find_factor",
            ))
        else:
            factors = [str(root)] * root_type
            steps.append(ReasoningStep(
                content=f"$" + " \\times ".join(factors) + "$",
                operation="find_factor",
            ))

        steps.append(ReasoningStep(
            content=f"$= {radicand}$",
            operation="verify",
        ))

        steps.append(ReasoningStep(
            content=f"$= {root}$",
            operation="result",
        ))

        return tuple(steps)


# ---------------------------------------------------------------------------
# Stage 6.11.2 / 6.11.3 / 6.11.4 -- radicals
# ---------------------------------------------------------------------------
#
# Two defects, repaired together.
#
# 1. Canned instances: 17-22 distinct questions across 2,000 seeds, because
#    every case selected from a 3-element list of hardcoded tuples (and
#    `add_unlike` was a single literal question). The `_b` registration
#    reproduced `_a` byte-for-byte, contributing zero.
# 2. The question announced a shape the derivation did not follow: all eight
#    case names were shared by the three substages, but 6.11.3 routed every one
#    of them into `_radical_arithmetic` and 6.11.4 into `_rationalize`, so
#    "Simplify radical-coefficient-one $..." could be a rationalisation. Each
#    substage now owns the shapes it actually builds, which is what the
#    pretraining contract needs: the question fixes the procedure.

# Trace-only glyph; the question stays ASCII. Mirrors the constant in
# `algebra/exponents.py` -- the shared home for this would be
# `core/symbol_spin.py`, which this module does not own.
_MINUS = SCRATCH_MINUS


def _squarefree_below(limit: int) -> Tuple[int, ...]:
    """`2..limit` with no repeated prime factor, so `sqrt(n)` cannot reduce."""
    values = []
    for candidate in range(2, limit + 1):
        divisor, reducible = 2, False
        while divisor * divisor <= candidate:
            if candidate % (divisor * divisor) == 0:
                reducible = True
                break
            divisor += 1
        if not reducible:
            values.append(candidate)
    return tuple(values)


def _extract_square(value: int) -> Tuple[int, int]:
    """`value = outside^2 * inside` with `inside` squarefree."""
    outside, inside, divisor = 1, value, 2
    while divisor * divisor <= inside:
        while inside % (divisor * divisor) == 0:
            outside *= divisor
            inside //= divisor * divisor
        divisor += 1
    return outside, inside


_SQUAREFREE_60 = _squarefree_below(60)
_SQUAREFREE_99 = _squarefree_below(99)
_SQUAREFREE_149 = _squarefree_below(149)

# `left != right` on purpose: `sqrt(a)*sqrt(a) = a` answers a numeral that is
# already printed in the question, and those degenerate pairs were 40% of the
# table -- a verbatim copy at 10-15x answer weight on a fifth of the substage.
_MULTIPLY_TO_INTEGER_PAIRS = tuple(
    (left, right)
    for left in range(2, 61)
    for right in range(2, 61)
    if left != right and math.isqrt(left * right) ** 2 == left * right
)
_MULTIPLY_RADICAL_PAIRS = tuple(
    (left, right)
    for left in range(2, 61)
    for right in range(2, 61)
    if math.isqrt(left * right) ** 2 != left * right
)
_CONJUGATE_TRIPLES = tuple(
    (numerator, whole, radicand)
    for whole in range(2, 13)
    for radicand in _SQUAREFREE_99
    if whole * whole > radicand
    for numerator in range(2, 31)
    if math.gcd(numerator, whole * whole - radicand) == 1
)
_COPRIME_NUMERATORS = tuple(
    (numerator, radicand)
    for radicand in _SQUAREFREE_99
    for numerator in range(2, 100)
    if math.gcd(numerator, radicand) == 1
)


def _radical(coefficient: int, radicand: int) -> str:
    """`c*sqrt(r)` in the canonical answer form (ASCII, per the grader)."""
    if radicand == 1:
        return str(coefficient)
    if coefficient == 1:
        return f"\\sqrt{{{radicand}}}"
    if coefficient == -1:
        return f"-\\sqrt{{{radicand}}}"
    return f"{coefficient}\\sqrt{{{radicand}}}"


_STAGE6_RADICAL_TYPES = {
    # 6.11.2 "Simplify Radicals": sqrt(a^2 b) -> a sqrt(b)
    "6.11.2": (
        "perfect_square",       # lane a
        "small_extract",        # lane b
        "mixed_extract",        # lane a
        "large_radicand",       # lane b
    ),
    # 6.11.3 "Radical Arithmetic": combine like terms, multiply radicals
    "6.11.3": (
        "add_like",             # lane a
        "subtract_like",        # lane b
        "multiply_radicals",    # lane a
        "multiply_to_integer",  # lane b
    ),
    # 6.11.4 "Rationalize Denominators"
    "6.11.4": (
        "unit_numerator",       # lane a
        "conjugate_denominator",  # lane b
        "integer_numerator",    # lane a
        "multiple_numerator",   # lane b
    ),
}

# The outside factor each 6.11.2 shape draws from. The shape name is stated in
# the question, so the regime it selects is disclosed rather than hidden.
_EXTRACT_RANGES = {
    "small_extract": (range(2, 10), _SQUAREFREE_149),
    "mixed_extract": (range(10, 26), _SQUAREFREE_60),
    "large_radicand": (range(26, 46), _SQUAREFREE_60),
}


class _Stage6RadicalDiversityGenerator(ProblemGenerator):
    """Stage 6.11.2-4 radical drills.

    `_lane` splits each substage's shapes across its two registrations; the
    stage still sees all of them because `ShardManager` picks a generator per
    SAMPLE (`rng.choice(generators)`), not once per shard.
    """

    _stage_id = "6.11.2"
    _lane = "a"

    @property
    def stage(self) -> str:
        return self._stage_id

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        types = _STAGE6_RADICAL_TYPES[self._stage_id]
        return list(types[0 if self._lane == "a" else 1::2])

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        steps = problem_data.get("steps")
        if steps is None:
            raise ValueError("Stage 6 radical diversity reasoning requires precomputed steps")
        return tuple(steps)

    def generate(self, problem_type: Optional[str] = None, difficulty: float = 0.5, **kwargs) -> Problem:
        rng = kwargs.get("_rng", random)
        problem_type = problem_type or rng.choice(self.problem_types)
        builder = getattr(self, f"_build_{problem_type}", None)
        if builder is None:
            raise ValueError(
                f"{type(self).__name__} ({self._stage_id}, lane {self._lane}) has no "
                f"shape named {problem_type!r}; it serves {self.problem_types}"
            )
        question, answer, steps = builder(rng)
        return Problem(
            question_template=question,
            steps=tuple(steps),
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={},
            numeric_answer=float(answer) if answer.lstrip("-").isdigit() else None,
            symbolic_answer=answer,
        )

    # -- 6.11.2 simplification ----------------------------------------------

    def _build_perfect_square(self, rng):
        root = rng.randint(2, 999)
        radicand = root * root
        return (
            f"Simplify perfect-square $\\sqrt{{{radicand}}}$",
            str(root),
            (
                ReasoningStep(f"$\\sqrt{{{radicand}}}$", "setup"),
                ReasoningStep(f"${radicand}={root}^2$", "factor"),
                ReasoningStep(f"$= {root}$", "result"),
            ),
        )

    def _extract_shape(self, rng, problem_type):
        outside_range, inside_pool = _EXTRACT_RANGES[problem_type]
        outside = rng.choice(tuple(outside_range))
        inside = rng.choice(inside_pool)
        square = outside * outside
        radicand = square * inside
        answer = _radical(outside, inside)
        return (
            f"Simplify {problem_type.replace('_', '-')} $\\sqrt{{{radicand}}}$",
            answer,
            (
                ReasoningStep(f"$\\sqrt{{{radicand}}}$", "setup"),
                ReasoningStep(f"${radicand}={square}\\cdot{inside}$", "factor"),
                ReasoningStep(f"$\\sqrt{{{square}}}={outside}$", "extract"),
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )

    def _build_small_extract(self, rng):
        return self._extract_shape(rng, "small_extract")

    def _build_mixed_extract(self, rng):
        return self._extract_shape(rng, "mixed_extract")

    def _build_large_radicand(self, rng):
        return self._extract_shape(rng, "large_radicand")

    # -- 6.11.3 arithmetic ---------------------------------------------------

    def _build_add_like(self, rng):
        left = rng.randint(1, 99)
        right = rng.randint(1, 99)
        radicand = rng.choice(_SQUAREFREE_60)
        answer = _radical(left + right, radicand)
        return (
            f"Combine add-like ${left}\\sqrt{{{radicand}}} + {right}\\sqrt{{{radicand}}}$",
            answer,
            (
                ReasoningStep(
                    f"${left}\\sqrt{{{radicand}}}+{right}\\sqrt{{{radicand}}}$", "setup"
                ),
                ReasoningStep(f"${left}+{right}={left + right}$", "combine_coefficients"),
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )

    def _build_subtract_like(self, rng):
        left = rng.randint(1, 99)
        right = rng.randint(1, 99)
        if right == left:                    # a zero result teaches nothing here
            right = left % 99 + 1
        radicand = rng.choice(_SQUAREFREE_60)
        difference = left - right
        answer = _radical(difference, radicand)
        return (
            f"Combine subtract-like ${left}\\sqrt{{{radicand}}} - {right}\\sqrt{{{radicand}}}$",
            answer,
            (
                ReasoningStep(
                    f"${left}\\sqrt{{{radicand}}}{_MINUS}{right}\\sqrt{{{radicand}}}$", "setup"
                ),
                ReasoningStep(
                    f"${left}{_MINUS}{right}={str(difference).replace('-', _MINUS)}$",
                    "combine_coefficients",
                ),
                ReasoningStep(f"$= {answer.replace('-', _MINUS)}$", "result"),
            ),
        )

    def _build_multiply_radicals(self, rng):
        left, right = rng.choice(_MULTIPLY_RADICAL_PAIRS)
        product = left * right
        outside, inside = _extract_square(product)
        answer = _radical(outside, inside)
        steps = [
            ReasoningStep(f"$\\sqrt{{{left}}}\\sqrt{{{right}}}$", "setup"),
            ReasoningStep(
                f"$\\sqrt{{{left}\\cdot{right}}}=\\sqrt{{{product}}}$", "multiply_radicands"
            ),
        ]
        if outside > 1:
            steps.append(
                ReasoningStep(f"${product}={outside * outside}\\cdot{inside}$", "factor")
            )
            steps.append(
                ReasoningStep(f"$\\sqrt{{{outside * outside}}}={outside}$", "extract")
            )
        steps.append(ReasoningStep(f"$= {answer}$", "result"))
        return (
            f"Multiply multiply-radicals $\\sqrt{{{left}}} \\cdot \\sqrt{{{right}}}$",
            answer,
            tuple(steps),
        )

    def _build_multiply_to_integer(self, rng):
        left, right = rng.choice(_MULTIPLY_TO_INTEGER_PAIRS)
        product = left * right
        root = math.isqrt(product)
        return (
            f"Multiply multiply-to-integer $\\sqrt{{{left}}} \\cdot \\sqrt{{{right}}}$",
            str(root),
            (
                ReasoningStep(f"$\\sqrt{{{left}}}\\sqrt{{{right}}}$", "setup"),
                ReasoningStep(
                    f"$\\sqrt{{{left}\\cdot{right}}}=\\sqrt{{{product}}}$", "multiply_radicands"
                ),
                ReasoningStep(f"${product}={root}^2$", "factor"),
                ReasoningStep(f"$= {root}$", "result"),
            ),
        )

    # -- 6.11.4 rationalisation ----------------------------------------------

    def _build_unit_numerator(self, rng):
        radicand = rng.choice(_SQUAREFREE_99)
        answer = f"\\frac{{\\sqrt{{{radicand}}}}}{{{radicand}}}"
        return (
            f"Rationalize unit-numerator $\\frac{{1}}{{\\sqrt{{{radicand}}}}}$",
            answer,
            (
                ReasoningStep(f"$\\frac{{1}}{{\\sqrt{{{radicand}}}}}$", "setup"),
                ReasoningStep(
                    f"$\\frac{{1}}{{\\sqrt{{{radicand}}}}}"
                    f"\\cdot\\frac{{\\sqrt{{{radicand}}}}}{{\\sqrt{{{radicand}}}}}$",
                    "rationalize",
                ),
                ReasoningStep(
                    f"$\\sqrt{{{radicand}}}\\sqrt{{{radicand}}}={radicand}$", "denominator"
                ),
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )

    def _build_integer_numerator(self, rng):
        numerator, radicand = rng.choice(_COPRIME_NUMERATORS)
        answer = f"\\frac{{{numerator}\\sqrt{{{radicand}}}}}{{{radicand}}}"
        return (
            f"Rationalize integer-numerator $\\frac{{{numerator}}}{{\\sqrt{{{radicand}}}}}$",
            answer,
            (
                ReasoningStep(f"$\\frac{{{numerator}}}{{\\sqrt{{{radicand}}}}}$", "setup"),
                ReasoningStep(
                    f"$\\frac{{{numerator}}}{{\\sqrt{{{radicand}}}}}"
                    f"\\cdot\\frac{{\\sqrt{{{radicand}}}}}{{\\sqrt{{{radicand}}}}}$",
                    "rationalize",
                ),
                ReasoningStep(
                    f"$\\sqrt{{{radicand}}}\\sqrt{{{radicand}}}={radicand}$", "denominator"
                ),
                ReasoningStep(f"$= {answer}$", "result"),
            ),
        )

    def _build_conjugate_denominator(self, rng):
        """`n / (a + sqrt(b))` -- the shape the substage is actually named for."""
        numerator, whole, radicand = rng.choice(_CONJUGATE_TRIPLES)
        denominator = whole * whole - radicand
        answer = (
            f"\\frac{{{numerator}({whole}-\\sqrt{{{radicand}}})}}{{{denominator}}}"
        )
        traced = answer.replace("-", _MINUS)
        return (
            f"Rationalize conjugate-denominator "
            f"$\\frac{{{numerator}}}{{{whole} + \\sqrt{{{radicand}}}}}$",
            answer,
            (
                ReasoningStep(
                    f"$\\frac{{{numerator}}}{{{whole}+\\sqrt{{{radicand}}}}}$", "setup"
                ),
                ReasoningStep(
                    f"$\\frac{{{numerator}}}{{{whole}+\\sqrt{{{radicand}}}}}"
                    f"\\cdot\\frac{{{whole}{_MINUS}\\sqrt{{{radicand}}}}}"
                    f"{{{whole}{_MINUS}\\sqrt{{{radicand}}}}}$",
                    "conjugate",
                ),
                ReasoningStep(
                    f"${whole}^2{_MINUS}{radicand}={denominator}$", "denominator"
                ),
                ReasoningStep(f"$= {traced}$", "result"),
            ),
        )

    def _build_multiple_numerator(self, rng):
        multiple = rng.randint(2, 30)
        radicand = rng.choice(_SQUAREFREE_99)
        numerator = multiple * radicand
        answer = f"{multiple}\\sqrt{{{radicand}}}"
        return (
            f"Rationalize multiple-numerator $\\frac{{{numerator}}}{{\\sqrt{{{radicand}}}}}$",
            answer,
            (
                ReasoningStep(f"$\\frac{{{numerator}}}{{\\sqrt{{{radicand}}}}}$", "setup"),
                ReasoningStep(
                    f"$\\frac{{{numerator}}}{{\\sqrt{{{radicand}}}}}"
                    f"\\cdot\\frac{{\\sqrt{{{radicand}}}}}{{\\sqrt{{{radicand}}}}}"
                    f"=\\frac{{{numerator}\\sqrt{{{radicand}}}}}{{{radicand}}}$",
                    "rationalize",
                ),
                ReasoningStep(f"$= {multiple}\\sqrt{{{radicand}}}$", "cancel"),
            ),
        )


def _register_stage6_radical_diversity() -> None:
    for stage_id in ("6.11.2", "6.11.3", "6.11.4"):
        for lane in ("a", "b"):
            suffix = stage_id.replace(".", "_")
            cls = type(
                f"Stage6RadicalDiversity{lane.upper()}{suffix}",
                (_Stage6RadicalDiversityGenerator,),
                {"_stage_id": stage_id, "_lane": lane},
            )
            GeneratorRegistry.register(f"radical_diversity_{lane}_{suffix}")(cls)


_register_stage6_radical_diversity()


@GeneratorRegistry.register("root_simplify_10d")
class RootSimplifyGenerator(ProblemGenerator):
    """
    Generator for root simplification problems (Stage 10.4).

    Produces problems like:
    - "Simplify $\\sqrt{50}$" with answer "$5\\sqrt{2}$"
    - "Simplify $\\sqrt{72}$" with answer "$6\\sqrt{2}$"
    - "Simplify $\\sqrt[3]{24}$" with answer "$2\\sqrt[3]{3}$"

    Generates by: pick a number with square/cube factors, simplify.
    """

    @property
    def stage(self) -> str:
        return -2  # DEPRECATED: old Stage 10 moved out of active curriculum

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return [
            "simplify_sqrt",
            "simplify_cbrt",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a root simplification problem."""
        params = self.get_difficulty_params(difficulty)

        if problem_type is None:
            problem_type = random.choice(self.problem_types)

        rng = kwargs.get("_rng", random)

        if problem_type == "simplify_sqrt":
            perfect = rng.randint(2, params["factor_max"])
            remaining = rng.choice([2, 3, 5, 6, 7, 10, 11, 13])
            radicand = (perfect ** 2) * remaining
            simplified = perfect
            radical = remaining

            problem_data = {
                "radicand": radicand,
                "simplified": simplified,
                "radical": radical,
                "root_type": 2,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            answer = f"{simplified}\\sqrt{{{radical}}}"
            question = f"{{{{SIMPLIFY}}}} $\\sqrt{{{radicand}}}$"

        else:  # simplify_cbrt
            perfect = rng.randint(2, 4)
            remaining = rng.choice([2, 3, 5, 6, 7, 10])
            radicand = (perfect ** 3) * remaining
            simplified = perfect
            radical = remaining

            problem_data = {
                "radicand": radicand,
                "simplified": simplified,
                "radical": radical,
                "root_type": 3,
                "problem_type": problem_type,
            }
            steps = self.generate_reasoning(problem_data)

            answer = f"{simplified}\\sqrt[3]{{{radical}}}"
            question = f"{{{{SIMPLIFY}}}} $\\sqrt[3]{{{radicand}}}$"

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=problem_type,
            difficulty=difficulty,
            spin_slots={"SIMPLIFY": "SIMPLIFY"},
            numeric_answer=float(simplified),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        return {
            "factor_max": 3 + int(difficulty * 7),
        }

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        radicand = problem_data["radicand"]
        simplified = problem_data["simplified"]
        radical = problem_data["radical"]
        root_type = problem_data["root_type"]

        perfect_sq = simplified ** root_type

        steps = [
            ReasoningStep(
                content=f"$\\sqrt[{root_type}]{{{radicand}}}$",
                operation="setup",
            ),
        ]

        if root_type == 2:
            steps.append(ReasoningStep(
                content=f"$\\sqrt{{{perfect_sq} \\times {radical}}}$",
                operation="factor",
            ))
            steps.append(ReasoningStep(
                content=f"$\\sqrt{{{perfect_sq}}} \\times \\sqrt{{{radical}}}$",
                operation="separate",
                justification="\\sqrt{a \\cdot b} = \\sqrt{a} \\cdot \\sqrt{b}",
            ))
            steps.append(ReasoningStep(
                content=f"$= {simplified} \\times \\sqrt{{{radical}}}$",
                operation="simplify",
            ))
            steps.append(ReasoningStep(
                content=f"$= {simplified}\\sqrt{{{radical}}}$",
                operation="result",
            ))
        else:
            steps.append(ReasoningStep(
                content=f"$\\sqrt[3]{{{perfect_sq} \\times {radical}}}$",
                operation="factor",
            ))
            steps.append(ReasoningStep(
                content=f"$\\sqrt[3]{{{perfect_sq}}} \\times \\sqrt[3]{{{radical}}}$",
                operation="separate",
            ))
            steps.append(ReasoningStep(
                content=f"$= {simplified} \\times \\sqrt[3]{{{radical}}}$",
                operation="simplify",
            ))
            steps.append(ReasoningStep(
                content=f"$= {simplified}\\sqrt[3]{{{radical}}}$",
                operation="result",
            ))

        return tuple(steps)
