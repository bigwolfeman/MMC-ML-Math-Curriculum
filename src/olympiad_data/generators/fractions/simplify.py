"""
Fraction simplification generator for Stage 3.

This module provides generators for:
- Reducing fractions to lowest terms
- Finding GCD and dividing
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
from olympiad_data.core.symbol_spin import SCRATCH_GCD, SCRATCH_TIMES, SCRATCH_DIV

def simplify_fraction(num: int, den: int) -> Tuple[int, int]:
    """Reduce fraction to lowest terms."""
    if num == 0:
        return 0, 1
    g = gcd(abs(num), abs(den))
    if den < 0:
        num, den = -num, -den
    return num // g, den // g

def latex_frac(num: int, den: int) -> str:
    """Format fraction as LaTeX."""
    if den == 1:
        return str(num)
    return f"\\frac{{{num}}}{{{den}}}"

def prime_factors(n: int) -> Dict[int, int]:
    """Return prime factorization as {prime: exponent}."""
    factors = {}
    d = 2
    n = abs(n)
    while d * d <= n:
        while n % d == 0:
            factors[d] = factors.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        factors[n] = factors.get(n, 0) + 1
    return factors

@GeneratorRegistry.register("fraction_simplification")
class FractionSimplificationGenerator(ProblemGenerator):
    """
    Generator for fraction simplification problems (Stage 3).

    Produces problems like: "Simplify $\\frac{12}{18}$"

    Shows reasoning:
    1. Find GCD of numerator and denominator
    2. Divide both by GCD
    3. State simplified fraction

    Generation strategy:
    - Pick a simplified fraction first
    - Multiply both by a factor to create the problem

    Difficulty scaling:
    - 0.0-0.3: Small GCDs (2-4), small resulting fractions
    - 0.3-0.7: Medium GCDs (2-6), medium fractions
    - 0.7-1.0: Larger GCDs (2-12), may involve prime factorization
    """

    @property
    def stage(self) -> int:
        return 3

    @property
    def domain(self) -> Domain:
        return Domain.FRACTIONS

    @property
    def problem_types(self) -> List[str]:
        return ["simplify_fraction", "reduce_fraction"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a fraction simplification problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Start with a simplified fraction
        simple_num = rng.randint(params["simple_num_min"], params["simple_num_max"])
        simple_den = rng.randint(params["simple_den_min"], params["simple_den_max"])

        # Ensure they're coprime
        g = gcd(simple_num, simple_den)
        simple_num //= g
        simple_den //= g

        # Ensure simple_den > simple_num for proper fractions most of the time
        if rng.random() < 0.7 and simple_num > simple_den:
            simple_num, simple_den = simple_den, simple_num

        # Multiply by a factor to create the unsimplified fraction
        multiplier = rng.randint(params["mult_min"], params["mult_max"])
        unsimplified_num = simple_num * multiplier
        unsimplified_den = simple_den * multiplier

        # The GCD of the unsimplified fraction should be the multiplier
        actual_gcd = gcd(unsimplified_num, unsimplified_den)

        problem_data = {
            "unsimplified_num": unsimplified_num,
            "unsimplified_den": unsimplified_den,
            "gcd": actual_gcd,
            "simplified_num": simple_num,
            "simplified_den": simple_den,
            "show_factorization": difficulty > 0.7 and actual_gcd > 6,
        }
        steps = self.generate_reasoning(problem_data)

        # Final answer
        answer = latex_frac(simple_num, simple_den)

        # Choose problem phrasing
        if rng.random() < 0.5:
            question = f"{{{{SIMPLIFY_QUERY}}}} ${latex_frac(unsimplified_num, unsimplified_den)}$?"
            slots = {"SIMPLIFY_QUERY": "SIMPLIFY_QUERY"}
        else:
            question = f"{{{{REDUCE_QUERY}}}} ${latex_frac(unsimplified_num, unsimplified_den)}$ to lowest terms?"
            slots = {"REDUCE_QUERY": "REDUCE_QUERY"}

        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="simplify_fraction",
            difficulty=difficulty,
            spin_slots=slots,
            numeric_answer=simple_num / simple_den if simple_den != 0 else None,
            symbolic_answer=f"{simple_num}/{simple_den}",
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for fraction simplification."""
        unsimplified_num = problem_data["unsimplified_num"]
        unsimplified_den = problem_data["unsimplified_den"]
        g = problem_data["gcd"]
        simplified_num = problem_data["simplified_num"]
        simplified_den = problem_data["simplified_den"]
        show_factorization = problem_data.get("show_factorization", False)

        steps = [
            ReasoningStep(
                content=f"${latex_frac(unsimplified_num, unsimplified_den)}$",
                operation="setup",
            ),
        ]

        if show_factorization:
            # Show prime factorization for harder problems
            num_factors = prime_factors(unsimplified_num)
            den_factors = prime_factors(unsimplified_den)

            num_str = f" {SCRATCH_TIMES} ".join(
                f"{p}^{{{e}}}" if e > 1 else str(p)
                for p, e in sorted(num_factors.items())
            )
            den_str = f" {SCRATCH_TIMES} ".join(
                f"{p}^{{{e}}}" if e > 1 else str(p)
                for p, e in sorted(den_factors.items())
            )

            steps.append(ReasoningStep(
                content=f"$= {latex_frac(num_str, den_str)}$",
                operation="factorize",
            ))

        steps.append(ReasoningStep(
            content=f"${SCRATCH_GCD}({unsimplified_num}, {unsimplified_den}) = {g}$",
            operation="find_gcd",
        ))

        num_expr = f'{unsimplified_num} {SCRATCH_DIV} {g}'
        den_expr = f'{unsimplified_den} {SCRATCH_DIV} {g}'
        steps.append(ReasoningStep(
            content=f"$= {latex_frac(num_expr, den_expr)}$",
            operation="divide_by_gcd",
        ))

        steps.append(ReasoningStep(
            content=f"$= {latex_frac(simplified_num, simplified_den)}$",
            operation="simplify",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to parameter ranges."""
        if difficulty < 0.3:
            return {
                "simple_num_min": 1, "simple_num_max": 5,
                "simple_den_min": 2, "simple_den_max": 6,
                "mult_min": 2, "mult_max": 4,
            }
        elif difficulty < 0.7:
            return {
                "simple_num_min": 1, "simple_num_max": 8,
                "simple_den_min": 2, "simple_den_max": 10,
                "mult_min": 2, "mult_max": 6,
            }
        else:
            return {
                "simple_num_min": 1, "simple_num_max": 12,
                "simple_den_min": 2, "simple_den_max": 15,
                "mult_min": 3, "mult_max": 12,
            }

    def validate(self, problem: Problem) -> bool:
        """Validate the simplification is correct."""
        if problem.symbolic_answer is None:
            return False
        try:
            parts = problem.symbolic_answer.split("/")
            if len(parts) != 2:
                return False
            num, den = int(parts[0]), int(parts[1])
            # Check it's actually simplified
            return gcd(num, den) == 1
        except (ValueError, ZeroDivisionError):
            return False


__all__ = [
    "FractionSimplificationGenerator",
]
