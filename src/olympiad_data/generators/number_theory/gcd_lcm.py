"""
GCD and LCM generators for Stage 7 Number Theory.

This module provides generators for:
- GCD computation using Euclidean algorithm
- LCM computation using GCD relationship
"""

import random
from math import gcd as math_gcd
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import spin_gcd, SCRATCH_GCD, SCRATCH_LCM, SCRATCH_TIMES
from olympiad_data.core.digit_format import format_answer


def lcm(a: int, b: int) -> int:
    """Compute LCM using GCD relationship."""
    return abs(a * b) // math_gcd(a, b)


def euclidean_steps(a: int, b: int) -> List[Tuple[int, int, int, int]]:
    """
    Compute GCD and return the Euclidean algorithm steps.

    Returns list of (dividend, divisor, quotient, remainder) tuples.
    """
    if a < b:
        a, b = b, a

    steps = []
    while b > 0:
        q, r = divmod(a, b)
        steps.append((a, b, q, r))
        a, b = b, r

    return steps


@GeneratorRegistry.register("gcd")
class GCDGenerator(ProblemGenerator):
    """
    Generator for GCD problems (Stage 7).

    Produces problems like: "Find gcd(48, 18)."

    Shows Euclidean algorithm steps:
    - 48 = 2 * 18 + 12
    - 18 = 1 * 12 + 6
    - 12 = 2 * 6 + 0
    - Therefore gcd(48, 18) = 6

    Generation strategy: Pick two numbers with known GCD.
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use Stage 8 strategy substages instead

    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY

    @property
    def problem_types(self) -> List[str]:
        return ["gcd", "greatest_common_divisor"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a GCD problem."""
        params = self.get_difficulty_params(difficulty)

        # Generate numbers with known GCD
        a, b, gcd_val = self._generate_pair(params)

        problem_data = {
            "a": a,
            "b": b,
            "gcd": gcd_val,
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${spin_gcd()}({a}, {b})$?",
            steps=steps,
            answer=format_answer(gcd_val),
            stage=self.stage,
            domain=self.domain,
            problem_type="gcd",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(gcd_val),
        )

    def _generate_pair(self, params: Dict[str, Any]) -> Tuple[int, int, int]:
        """Generate a pair of numbers with desired GCD properties."""
        min_val = params["min_val"]
        max_val = params["max_val"]
        min_gcd = params["min_gcd"]
        max_gcd = params["max_gcd"]

        # Pick a GCD value
        gcd_val = random.randint(min_gcd, max_gcd)

        # Pick multipliers (coprime preferred for interesting problems)
        mult_a = random.randint(2, max_val // gcd_val)
        mult_b = random.randint(2, max_val // gcd_val)

        # Ensure they give different numbers
        while mult_a == mult_b:
            mult_b = random.randint(2, max_val // gcd_val)

        a = gcd_val * mult_a
        b = gcd_val * mult_b

        # Verify (the actual GCD may be larger if mult_a and mult_b share factors)
        actual_gcd = math_gcd(a, b)

        return a, b, actual_gcd

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps showing Euclidean algorithm."""
        a = problem_data["a"]
        b = problem_data["b"]
        gcd_val = problem_data["gcd"]

        steps = []

        # Initial problem statement
        steps.append(ReasoningStep(
            content=f"${SCRATCH_GCD}({a}, {b})$",
            operation="setup",
        ))

        # Euclidean algorithm steps
        algo_steps = euclidean_steps(a, b)

        for dividend, divisor, quotient, remainder in algo_steps:
            steps.append(ReasoningStep(
                content=f"${dividend} = {quotient} {SCRATCH_TIMES} {divisor} + {remainder}$",
                operation="euclidean_step",
                justification="Euclidean algorithm",
            ))

        # Conclusion
        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} ${SCRATCH_GCD}({a}, {b}) = {gcd_val}$",
            operation="conclude",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to number ranges."""
        if difficulty < 0.25:
            # Easy: small numbers, small GCD
            return {
                "min_val": 10,
                "max_val": 50,
                "min_gcd": 2,
                "max_gcd": 10,
            }
        elif difficulty < 0.5:
            # Medium: two-digit numbers
            return {
                "min_val": 20,
                "max_val": 100,
                "min_gcd": 3,
                "max_gcd": 15,
            }
        elif difficulty < 0.75:
            # Hard: larger numbers
            return {
                "min_val": 50,
                "max_val": 300,
                "min_gcd": 5,
                "max_gcd": 25,
            }
        else:
            # Very hard: three-digit numbers
            return {
                "min_val": 100,
                "max_val": 1000,
                "min_gcd": 10,
                "max_gcd": 50,
            }

    def validate(self, problem: Problem) -> bool:
        """Validate the GCD computation."""
        if problem.numeric_answer is None:
            return False
        return problem.numeric_answer >= 1


@GeneratorRegistry.register("lcm")
class LCMGenerator(ProblemGenerator):
    """
    Generator for LCM problems (Stage 7).

    Produces problems like: "Find lcm(12, 18)."

    Shows relationship with GCD:
    - First compute gcd(a, b)
    - Then lcm(a, b) = a * b / gcd(a, b)

    Generation strategy: Pick numbers with known factors for tractable results.
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use Stage 8 strategy substages instead

    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY

    @property
    def problem_types(self) -> List[str]:
        return ["lcm", "least_common_multiple"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate an LCM problem."""
        params = self.get_difficulty_params(difficulty)

        # Generate numbers with tractable LCM
        a, b, gcd_val, lcm_val = self._generate_pair(params)

        problem_data = {
            "a": a,
            "b": b,
            "gcd": gcd_val,
            "lcm": lcm_val,
        }
        steps = self.generate_reasoning(problem_data)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${SCRATCH_LCM}({a}, {b})$?",
            steps=steps,
            answer=format_answer(lcm_val),
            stage=self.stage,
            domain=self.domain,
            problem_type="lcm",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(lcm_val),
        )

    def _generate_pair(self, params: Dict[str, Any]) -> Tuple[int, int, int, int]:
        """Generate a pair of numbers with tractable LCM."""
        min_val = params["min_val"]
        max_val = params["max_val"]
        max_lcm = params["max_lcm"]

        # Try to generate numbers with reasonable LCM
        for _ in range(100):
            a = random.randint(min_val, max_val)
            b = random.randint(min_val, max_val)
            gcd_val = math_gcd(a, b)
            lcm_val = lcm(a, b)

            if lcm_val <= max_lcm:
                return a, b, gcd_val, lcm_val

        # Fallback: use numbers with guaranteed small LCM
        gcd_val = random.randint(2, 10)
        a = gcd_val * random.randint(2, 5)
        b = gcd_val * random.randint(2, 5)
        return a, b, math_gcd(a, b), lcm(a, b)

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for LCM using GCD."""
        a = problem_data["a"]
        b = problem_data["b"]
        gcd_val = problem_data["gcd"]
        lcm_val = problem_data["lcm"]

        steps = []

        # Setup
        steps.append(ReasoningStep(
            content=f"{{{{BY_THEOREM}}}} ${SCRATCH_LCM}(a, b) = \\frac{{a {SCRATCH_TIMES} b}}{{{SCRATCH_GCD}(a, b)}}$",
            operation="theorem",
            justification="LCM-GCD relationship",
        ))

        # First find GCD (abbreviated if simple)
        steps.append(ReasoningStep(
            content=f"{{{{OBSERVE}}}} First find ${SCRATCH_GCD}({a}, {b})$",
            operation="setup_gcd",
        ))

        # Show a couple Euclidean steps
        algo_steps = euclidean_steps(a, b)
        for dividend, divisor, quotient, remainder in algo_steps[:3]:
            steps.append(ReasoningStep(
                content=f"${dividend} = {quotient} {SCRATCH_TIMES} {divisor} + {remainder}$",
                operation="euclidean_step",
            ))

        if len(algo_steps) > 3:
            steps.append(ReasoningStep(
                content=f"${SCRATCH_GCD}({a}, {b}) = {gcd_val}$",
                operation="gcd_result",
            ))
        else:
            steps.append(ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${SCRATCH_GCD}({a}, {b}) = {gcd_val}$",
                operation="gcd_result",
            ))

        # Compute LCM
        product = a * b
        steps.append(ReasoningStep(
            content=f"${SCRATCH_LCM}({a}, {b}) = \\frac{{{a} {SCRATCH_TIMES} {b}}}{{{gcd_val}}} = \\frac{{{product}}}{{{gcd_val}}}$",
            operation="lcm_formula",
        ))

        steps.append(ReasoningStep(
            content=f"$= {lcm_val}$",
            operation="compute",
        ))

        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} ${SCRATCH_LCM}({a}, {b}) = {lcm_val}$",
            operation="conclude",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to number ranges."""
        if difficulty < 0.25:
            # Easy: small numbers
            return {
                "min_val": 4,
                "max_val": 20,
                "max_lcm": 100,
            }
        elif difficulty < 0.5:
            # Medium: slightly larger
            return {
                "min_val": 6,
                "max_val": 36,
                "max_lcm": 500,
            }
        elif difficulty < 0.75:
            # Hard: two-digit numbers
            return {
                "min_val": 10,
                "max_val": 60,
                "max_lcm": 1000,
            }
        else:
            # Very hard: larger numbers
            return {
                "min_val": 20,
                "max_val": 100,
                "max_lcm": 5000,
            }

    def validate(self, problem: Problem) -> bool:
        """Validate the LCM computation."""
        if problem.numeric_answer is None:
            return False
        return problem.numeric_answer >= 1


__all__ = ["GCDGenerator", "LCMGenerator"]
