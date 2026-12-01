"""
Fraction operation generators for Stage 3.

This module provides generators for:
- Fraction addition (finding LCD, adding, simplifying)
- Fraction subtraction (finding LCD, subtracting, simplifying)
- Fraction multiplication (multiply across, simplify)
- Fraction division (invert and multiply, simplify)
"""

import random
from math import gcd
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import spin_gcd, spin_frac, SCRATCH_GCD, SCRATCH_TIMES, SCRATCH_DIV


def lcm(a: int, b: int) -> int:
    """Compute least common multiple."""
    return abs(a * b) // gcd(a, b)


def simplify_fraction(num: int, den: int) -> Tuple[int, int]:
    """Reduce fraction to lowest terms."""
    if num == 0:
        return 0, 1
    g = gcd(abs(num), abs(den))
    # Ensure denominator is positive
    if den < 0:
        num, den = -num, -den
    return num // g, den // g


def latex_frac(num: int, den: int) -> str:
    """Format fraction as LaTeX."""
    if den == 1:
        return str(num)
    return f"\\frac{{{num}}}{{{den}}}"


@GeneratorRegistry.register("fraction_addition")
class FractionAdditionGenerator(ProblemGenerator):
    """
    Generator for fraction addition problems (Stage 3).

    Produces problems like: "Calculate $\\frac{1}{3} + \\frac{1}{4}$?"

    Shows reasoning:
    1. Find LCD
    2. Convert fractions
    3. Add numerators
    4. Simplify if needed

    Difficulty scaling:
    - 0.0-0.3: Small denominators (2-6), same denominator sometimes
    - 0.3-0.7: Medium denominators (2-10), different denominators
    - 0.7-1.0: Larger denominators (4-12), may need simplification
    """

    @property
    def stage(self) -> int:
        return 3

    @property
    def domain(self) -> Domain:
        return Domain.FRACTIONS

    @property
    def problem_types(self) -> List[str]:
        return ["fraction_addition", "fraction_addition_same_denom"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a fraction addition problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Generate denominators
        d1 = rng.randint(params["den_min"], params["den_max"])

        if params.get("same_denom", False) and rng.random() < 0.5:
            d2 = d1
            actual_type = "fraction_addition_same_denom"
        else:
            d2 = rng.randint(params["den_min"], params["den_max"])
            actual_type = "fraction_addition"

        # Generate numerators (ensure proper fractions or simple improper)
        n1 = rng.randint(1, params["num_max"])
        n2 = rng.randint(1, params["num_max"])

        # Compute result
        lcd = lcm(d1, d2)
        mult1 = lcd // d1
        mult2 = lcd // d2
        result_num = n1 * mult1 + n2 * mult2
        result_den = lcd

        # Simplify result
        result_num_s, result_den_s = simplify_fraction(result_num, result_den)

        problem_data = {
            "n1": n1, "d1": d1,
            "n2": n2, "d2": d2,
            "lcd": lcd,
            "mult1": mult1, "mult2": mult2,
            "converted_n1": n1 * mult1,
            "converted_n2": n2 * mult2,
            "result_num": result_num,
            "result_den": result_den,
            "result_num_s": result_num_s,
            "result_den_s": result_den_s,
            "needs_simplify": (result_num != result_num_s or result_den != result_den_s),
        }
        steps = self.generate_reasoning(problem_data)

        # Final answer
        answer = latex_frac(result_num_s, result_den_s)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${latex_frac(n1, d1)} + {latex_frac(n2, d2)}$?",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=actual_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=result_num_s / result_den_s if result_den_s != 0 else None,
            symbolic_answer=f"{result_num_s}/{result_den_s}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for fraction addition."""
        n1, d1 = problem_data["n1"], problem_data["d1"]
        n2, d2 = problem_data["n2"], problem_data["d2"]
        lcd = problem_data["lcd"]
        conv_n1 = problem_data["converted_n1"]
        conv_n2 = problem_data["converted_n2"]
        result_num = problem_data["result_num"]
        result_den = problem_data["result_den"]
        result_num_s = problem_data["result_num_s"]
        result_den_s = problem_data["result_den_s"]
        needs_simplify = problem_data["needs_simplify"]

        steps = [
            ReasoningStep(
                content=f"${latex_frac(n1, d1)} + {latex_frac(n2, d2)}$",
                operation="setup",
            ),
        ]

        if d1 != d2:
            steps.append(ReasoningStep(
                content=f"$LCD = {lcd}$",
                operation="find_lcd",
            ))
            steps.append(ReasoningStep(
                content=f"$= {latex_frac(conv_n1, lcd)} + {latex_frac(conv_n2, lcd)}$",
                operation="convert",
            ))

        steps.append(ReasoningStep(
            content=f"$= {latex_frac(result_num, result_den)}$",
            operation="add",
        ))

        if needs_simplify:
            g = gcd(result_num, result_den)
            steps.append(ReasoningStep(
                content=f"${SCRATCH_GCD}({result_num}, {result_den}) = {g}$",
                operation="simplify_hint",
            ))
            steps.append(ReasoningStep(
                content=f"$= {latex_frac(result_num_s, result_den_s)}$",
                operation="simplify",
            ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to fraction parameter ranges."""
        if difficulty < 0.3:
            return {"den_min": 2, "den_max": 6, "num_max": 5, "same_denom": True}
        elif difficulty < 0.7:
            return {"den_min": 2, "den_max": 10, "num_max": 8, "same_denom": False}
        else:
            return {"den_min": 4, "den_max": 12, "num_max": 10, "same_denom": False}


@GeneratorRegistry.register("fraction_addition_same_denom")
class FractionAdditionSameDenomGenerator(ProblemGenerator):
    """
    Generator for fraction addition with SAME denominator only (Stage 3b).

    This is a simpler version for curriculum stage 3b where students
    learn addition without LCD complexity.

    Produces problems like: "Calculate $\\frac{1}{4} + \\frac{2}{4}$?"

    Trace and answer are the 3.2 notation shared with ``FractionSameDenomGenerator``:
    setup, add numerators over the denominator, then gcd and the reduced fraction.

    All problems have IDENTICAL denominators - no LCD step ever.
    """

    @property
    def stage(self) -> str:
        return "3.2"  # Substage - same denominator addition

    @property
    def domain(self) -> Domain:
        return Domain.FRACTIONS

    @property
    def problem_types(self) -> List[str]:
        return ["fraction_addition_same_denom"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a fraction addition problem with same denominator."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Single denominator for both fractions (key difference from regular addition)
        denom = rng.randint(params["den_min"], params["den_max"])

        # Generate numerators (ensure proper fractions for easier learning)
        n1 = rng.randint(1, min(params["num_max"], denom - 1))
        n2 = rng.randint(1, min(params["num_max"], denom - 1))

        # Trace and answer are stage 3.2's one notation, shared with its sibling generator
        # (core_v2.FractionSameDenomGenerator): `a/b + c/b`, `= (a + c)/b`, gcd, reduced
        # plain `p/q`. This generator used to write LaTeX \\frac lines and a \\frac answer,
        # so one question ("$\\frac{1}{2} + \\frac{1}{2}$") had two targets (Q-DSL W3).
        result_num = n1 + n2
        g = gcd(result_num, denom)
        simp_num, simp_den = simplify_fraction(result_num, denom)
        steps = self.generate_reasoning({
            "n1": n1,
            "d": denom,
            "n2": n2,
            "op": "+",
            "result_num": result_num,
            "needs_simplify": g > 1,
            "gcd_value": g,
            "simplified_num": simp_num,
            "simplified_den": simp_den,
        })
        # Imported here, not at module top: importing core_v2 at import time registers its
        # 3.2 generator first and flips the stage's generator order (index 0 is the tool
        # records' generator and the shard path's first generator).
        from olympiad_data.generators.fractions.core_v2 import format_fraction

        answer = format_fraction(simp_num, simp_den)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${latex_frac(n1, denom)} + {latex_frac(n2, denom)}$?",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="fraction_addition_same_denom",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=simp_num / simp_den,
            symbolic_answer=f"{simp_num}/{simp_den}",
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """The 3.2 same-denominator steps (``SameDenomAddSubStrategy``)."""
        from olympiad_data.generators.reasoning.fractions import SameDenomAddSubStrategy  # see generate()

        return SameDenomAddSubStrategy().generate_steps(problem_data)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to fraction parameter ranges.

        Keeps denominators small and consistent for 3b learning.
        """
        if difficulty < 0.3:
            return {"den_min": 2, "den_max": 6, "num_max": 5}
        elif difficulty < 0.7:
            return {"den_min": 2, "den_max": 8, "num_max": 7}
        else:
            return {"den_min": 2, "den_max": 10, "num_max": 9}


@GeneratorRegistry.register("fraction_subtraction")
class FractionSubtractionGenerator(ProblemGenerator):
    """
    Generator for fraction subtraction problems (Stage 3).

    Ensures result is non-negative by ordering fractions appropriately.
    Shows LCD conversion and simplification reasoning.

    Difficulty scaling similar to addition.
    """

    @property
    def stage(self) -> int:
        return 3

    @property
    def domain(self) -> Domain:
        return Domain.FRACTIONS

    @property
    def problem_types(self) -> List[str]:
        return ["fraction_subtraction", "fraction_subtraction_same_denom"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a fraction subtraction problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Generate denominators
        d1 = rng.randint(params["den_min"], params["den_max"])

        if params.get("same_denom", False) and rng.random() < 0.5:
            d2 = d1
            actual_type = "fraction_subtraction_same_denom"
        else:
            d2 = rng.randint(params["den_min"], params["den_max"])
            actual_type = "fraction_subtraction"

        # Generate numerators
        n1 = rng.randint(1, params["num_max"])
        n2 = rng.randint(1, params["num_max"])

        # Compute LCD to compare fractions
        lcd = lcm(d1, d2)
        mult1 = lcd // d1
        mult2 = lcd // d2
        val1 = n1 * mult1
        val2 = n2 * mult2

        # Ensure first fraction >= second fraction
        if val1 < val2:
            n1, n2 = n2, n1
            d1, d2 = d2, d1
            mult1 = lcd // d1
            mult2 = lcd // d2
            val1 = n1 * mult1
            val2 = n2 * mult2

        result_num = val1 - val2
        result_den = lcd

        # Simplify result
        result_num_s, result_den_s = simplify_fraction(result_num, result_den)

        problem_data = {
            "n1": n1, "d1": d1,
            "n2": n2, "d2": d2,
            "lcd": lcd,
            "mult1": mult1, "mult2": mult2,
            "converted_n1": val1,
            "converted_n2": val2,
            "result_num": result_num,
            "result_den": result_den,
            "result_num_s": result_num_s,
            "result_den_s": result_den_s,
            "needs_simplify": (result_num != result_num_s or result_den != result_den_s),
        }
        steps = self.generate_reasoning(problem_data)

        # Final answer
        if result_num_s == 0:
            answer = "0"
        else:
            answer = latex_frac(result_num_s, result_den_s)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${latex_frac(n1, d1)} - {latex_frac(n2, d2)}$?",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=actual_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=result_num_s / result_den_s if result_den_s != 0 else 0.0,
            symbolic_answer=f"{result_num_s}/{result_den_s}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for fraction subtraction."""
        n1, d1 = problem_data["n1"], problem_data["d1"]
        n2, d2 = problem_data["n2"], problem_data["d2"]
        lcd = problem_data["lcd"]
        conv_n1 = problem_data["converted_n1"]
        conv_n2 = problem_data["converted_n2"]
        result_num = problem_data["result_num"]
        result_den = problem_data["result_den"]
        result_num_s = problem_data["result_num_s"]
        result_den_s = problem_data["result_den_s"]
        needs_simplify = problem_data["needs_simplify"]

        steps = [
            ReasoningStep(
                content=f"${latex_frac(n1, d1)} - {latex_frac(n2, d2)}$",
                operation="setup",
            ),
        ]

        if d1 != d2:
            steps.append(ReasoningStep(
                content=f"$LCD = {lcd}$",
                operation="find_lcd",
            ))
            steps.append(ReasoningStep(
                content=f"$= {latex_frac(conv_n1, lcd)} - {latex_frac(conv_n2, lcd)}$",
                operation="convert",
            ))

        steps.append(ReasoningStep(
            content=f"$= {latex_frac(result_num, result_den)}$",
            operation="subtract",
        ))

        if needs_simplify and result_num != 0:
            g = gcd(result_num, result_den)
            steps.append(ReasoningStep(
                content=f"${SCRATCH_GCD}({result_num}, {result_den}) = {g}$",
                operation="simplify_hint",
            ))
            if result_num_s == 0:
                steps.append(ReasoningStep(
                    content="$= 0$",
                    operation="simplify",
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"$= {latex_frac(result_num_s, result_den_s)}$",
                    operation="simplify",
                ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to fraction parameter ranges."""
        if difficulty < 0.3:
            return {"den_min": 2, "den_max": 6, "num_max": 5, "same_denom": True}
        elif difficulty < 0.7:
            return {"den_min": 2, "den_max": 10, "num_max": 8, "same_denom": False}
        else:
            return {"den_min": 4, "den_max": 12, "num_max": 10, "same_denom": False}


@GeneratorRegistry.register("fraction_multiplication")
class FractionMultiplicationGenerator(ProblemGenerator):
    """
    Generator for fraction multiplication problems (Stage 3).

    Produces problems like: "Calculate $\\frac{2}{3} \\times \\frac{3}{4}$?"

    Shows reasoning:
    1. Multiply numerators
    2. Multiply denominators
    3. Simplify (with optional cross-cancellation hint)

    Difficulty scaling:
    - 0.0-0.3: Small numerators/denominators (1-5)
    - 0.3-0.7: Medium values (1-8)
    - 0.7-1.0: Larger values (2-12)
    """

    @property
    def stage(self) -> int:
        return 3

    @property
    def domain(self) -> Domain:
        return Domain.FRACTIONS

    @property
    def problem_types(self) -> List[str]:
        return ["fraction_multiplication"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a fraction multiplication problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Generate fractions
        n1 = rng.randint(params["num_min"], params["num_max"])
        d1 = rng.randint(params["den_min"], params["den_max"])
        n2 = rng.randint(params["num_min"], params["num_max"])
        d2 = rng.randint(params["den_min"], params["den_max"])

        # Compute unsimplified result
        result_num = n1 * n2
        result_den = d1 * d2

        # Simplify result
        result_num_s, result_den_s = simplify_fraction(result_num, result_den)

        # Check for cross-cancellation opportunities
        cross_cancel_1 = gcd(n1, d2) > 1
        cross_cancel_2 = gcd(n2, d1) > 1

        problem_data = {
            "n1": n1, "d1": d1,
            "n2": n2, "d2": d2,
            "result_num": result_num,
            "result_den": result_den,
            "result_num_s": result_num_s,
            "result_den_s": result_den_s,
            "needs_simplify": (result_num != result_num_s or result_den != result_den_s),
            "cross_cancel": cross_cancel_1 or cross_cancel_2,
        }
        steps = self.generate_reasoning(problem_data)

        # Final answer
        answer = latex_frac(result_num_s, result_den_s)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${latex_frac(n1, d1)} \\times {latex_frac(n2, d2)}$?",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="fraction_multiplication",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=result_num_s / result_den_s if result_den_s != 0 else None,
            symbolic_answer=f"{result_num_s}/{result_den_s}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for fraction multiplication."""
        n1, d1 = problem_data["n1"], problem_data["d1"]
        n2, d2 = problem_data["n2"], problem_data["d2"]
        result_num = problem_data["result_num"]
        result_den = problem_data["result_den"]
        result_num_s = problem_data["result_num_s"]
        result_den_s = problem_data["result_den_s"]
        needs_simplify = problem_data["needs_simplify"]

        num_expr = f'{n1} {SCRATCH_TIMES} {n2}'
        den_expr = f'{d1} {SCRATCH_TIMES} {d2}'

        steps = [
            ReasoningStep(
                content=f"${latex_frac(n1, d1)} {SCRATCH_TIMES} {latex_frac(n2, d2)}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"$= {latex_frac(num_expr, den_expr)}$",
                operation="multiply_setup",
            ),
            ReasoningStep(
                content=f"$= {latex_frac(result_num, result_den)}$",
                operation="multiply",
            ),
        ]

        if needs_simplify:
            g = gcd(result_num, result_den)
            steps.append(ReasoningStep(
                content=f"${SCRATCH_GCD}({result_num}, {result_den}) = {g}$",
                operation="simplify_hint",
            ))
            steps.append(ReasoningStep(
                content=f"$= {latex_frac(result_num_s, result_den_s)}$",
                operation="simplify",
            ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to fraction parameter ranges."""
        if difficulty < 0.3:
            return {"num_min": 1, "num_max": 5, "den_min": 2, "den_max": 5}
        elif difficulty < 0.7:
            return {"num_min": 1, "num_max": 8, "den_min": 2, "den_max": 8}
        else:
            return {"num_min": 2, "num_max": 12, "den_min": 2, "den_max": 12}


@GeneratorRegistry.register("fraction_division")
class FractionDivisionGenerator(ProblemGenerator):
    """
    Generator for fraction division problems (Stage 3).

    Produces problems like: "Calculate $\\frac{2}{3} \\div \\frac{4}{5}$?"

    Shows reasoning:
    1. Invert second fraction (reciprocal)
    2. Multiply
    3. Simplify

    To ensure clean answers, we generate by:
    - Pick desired simplified answer first
    - Construct problem to produce that answer

    Difficulty scaling:
    - 0.0-0.3: Simple reciprocals, small values
    - 0.3-0.7: Medium complexity
    - 0.7-1.0: Larger values, more simplification needed
    """

    @property
    def stage(self) -> int:
        return 3

    @property
    def domain(self) -> Domain:
        return Domain.FRACTIONS

    @property
    def problem_types(self) -> List[str]:
        return ["fraction_division"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a fraction division problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Generate fractions
        n1 = rng.randint(params["num_min"], params["num_max"])
        d1 = rng.randint(params["den_min"], params["den_max"])
        n2 = rng.randint(params["num_min"], params["num_max"])
        d2 = rng.randint(params["den_min"], params["den_max"])

        # a/b divided by c/d = a/b * d/c = (a*d)/(b*c)
        result_num = n1 * d2
        result_den = d1 * n2

        # Simplify result
        result_num_s, result_den_s = simplify_fraction(result_num, result_den)

        problem_data = {
            "n1": n1, "d1": d1,
            "n2": n2, "d2": d2,
            "reciprocal_n": d2, "reciprocal_d": n2,
            "result_num": result_num,
            "result_den": result_den,
            "result_num_s": result_num_s,
            "result_den_s": result_den_s,
            "needs_simplify": (result_num != result_num_s or result_den != result_den_s),
        }
        steps = self.generate_reasoning(problem_data)

        # Final answer
        answer = latex_frac(result_num_s, result_den_s)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${latex_frac(n1, d1)} \\div {latex_frac(n2, d2)}$?",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="fraction_division",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=result_num_s / result_den_s if result_den_s != 0 else None,
            symbolic_answer=f"{result_num_s}/{result_den_s}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for fraction division."""
        n1, d1 = problem_data["n1"], problem_data["d1"]
        n2, d2 = problem_data["n2"], problem_data["d2"]
        rec_n, rec_d = problem_data["reciprocal_n"], problem_data["reciprocal_d"]
        result_num = problem_data["result_num"]
        result_den = problem_data["result_den"]
        result_num_s = problem_data["result_num_s"]
        result_den_s = problem_data["result_den_s"]
        needs_simplify = problem_data["needs_simplify"]

        steps = [
            ReasoningStep(
                content=f"${latex_frac(n1, d1)} {SCRATCH_DIV} {latex_frac(n2, d2)}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"$a/b {SCRATCH_DIV} c/d = a/b {SCRATCH_TIMES} d/c$",
                operation="rule",
                justification="division of fractions",
            ),
            ReasoningStep(
                content=f"$= {latex_frac(n1, d1)} {SCRATCH_TIMES} {latex_frac(rec_n, rec_d)}$",
                operation="invert",
            ),
            ReasoningStep(
                content=f"$= {latex_frac(result_num, result_den)}$",
                operation="multiply",
            ),
        ]

        if needs_simplify:
            g = gcd(result_num, result_den)
            steps.append(ReasoningStep(
                content=f"${SCRATCH_GCD}({result_num}, {result_den}) = {g}$",
                operation="simplify_hint",
            ))
            steps.append(ReasoningStep(
                content=f"$= {latex_frac(result_num_s, result_den_s)}$",
                operation="simplify",
            ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to fraction parameter ranges."""
        if difficulty < 0.3:
            return {"num_min": 1, "num_max": 5, "den_min": 2, "den_max": 5}
        elif difficulty < 0.7:
            return {"num_min": 1, "num_max": 8, "den_min": 2, "den_max": 8}
        else:
            return {"num_min": 2, "num_max": 12, "den_min": 2, "den_max": 12}


__all__ = [
    "FractionAdditionGenerator",
    "FractionAdditionSameDenomGenerator",
    "FractionSubtractionGenerator",
    "FractionMultiplicationGenerator",
    "FractionDivisionGenerator",
    # Utility functions
    "lcm",
    "simplify_fraction",
    "latex_frac",
]
