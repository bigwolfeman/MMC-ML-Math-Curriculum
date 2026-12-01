"""
Combination generators for Stage 8 combinatorics.

This module provides generators for:
- Combinations C(n, r) / binomial coefficients
- Choose notation problems
"""

import random
from math import comb, factorial
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import spin_binom, spin_cdot, SCRATCH_TIMES
from olympiad_data.core.digit_format import format_answer


@GeneratorRegistry.register("combination")
class CombinationGenerator(ProblemGenerator):
    """
    Generator for combination problems C(n, r).

    Produces problems computing C(n, r) = n! / (r!(n-r)!)
    Uses binomial notation: \\binom{n}{r}

    Example: "Calculate $\\binom{8}{3}$?"

    The number of ways to choose r objects from n distinct objects
    where order does NOT matter.

    Difficulty scaling:
    - 0.0-0.3: Small n (4-6), small r (2-3)
    - 0.3-0.6: Medium n (5-8), varying r (2-4)
    - 0.6-1.0: Larger n (7-12), varying r (2-5)
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: combinatorics awaits a staged rebuild

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> List[str]:
        return ["combination_cnr", "binomial_coefficient", "choose"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a combination problem."""
        params = self.get_difficulty_params(difficulty)

        n = random.randint(params["min_n"], params["max_n"])
        r = random.randint(params["min_r"], min(params["max_r"], n - 1))

        result = comb(n, r)

        # Get binomial notation variant
        binom_notation = spin_binom(n, r)

        problem_data = {
            "n": n,
            "r": r,
            "result": result,
            "binom_notation": binom_notation,
        }
        steps = self.generate_reasoning(problem_data)

        # Use the spun binomial notation
        question = f"{{{{COMPUTE_QUERY}}}} ${binom_notation}$?"

        return Problem(
            question_template=question,
            steps=steps,
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="combination_cnr",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for combination problem."""
        n = problem_data["n"]
        r = problem_data["r"]
        result = problem_data["result"]
        binom_notation = problem_data.get("binom_notation", spin_binom(n, r))

        steps = []

        n_minus_r = n - r
        cdot = spin_cdot()

        # Step 1: State the formula with full factorial notation
        steps.append(ReasoningStep(
            content=f"${binom_notation} = \\frac{{{n}!}}{{{r}!({n}-{r})!}}$",
            operation="formula",
        ))

        # Step 2: Substitute (n-r)
        steps.append(ReasoningStep(
            content=f"$= \\frac{{{n}!}}{{{r}! {cdot} {n_minus_r}!}}$",
            operation="substitute",
        ))

        # Step 3: Expand numerator (showing only relevant factors)
        # We show n * (n-1) * ... * (n-r+1) in numerator over r!
        numerator_factors = [n - i for i in range(r)]
        numerator_str = f" {SCRATCH_TIMES} ".join(str(f) for f in numerator_factors)

        denominator_factors = list(range(r, 0, -1))
        denominator_str = f" {SCRATCH_TIMES} ".join(str(f) for f in denominator_factors)

        steps.append(ReasoningStep(
            content=f"$= \\frac{{{numerator_str}}}{{{denominator_str}}}$",
            operation="expand",
        ))

        # Step 4: Compute numerator product
        numerator_product = 1
        for f in numerator_factors:
            numerator_product *= f

        denominator_product = factorial(r)

        steps.append(ReasoningStep(
            content=f"$= \\frac{{{numerator_product}}}{{{denominator_product}}}$",
            operation="compute_products",
        ))

        # Step 5: Final division
        steps.append(ReasoningStep(
            content=f"$= {result}$",
            operation="divide",
        ))

        # Step 6: Therefore statement
        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} ${binom_notation} = {result}$",
            operation="conclude",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to combination parameters."""
        if difficulty < 0.3:
            return {"min_n": 4, "max_n": 6, "min_r": 2, "max_r": 3}
        elif difficulty < 0.6:
            return {"min_n": 5, "max_n": 8, "min_r": 2, "max_r": 4}
        else:
            return {"min_n": 7, "max_n": 12, "min_r": 2, "max_r": 5}

    def validate(self, problem: Problem) -> bool:
        """Validate the combination problem."""
        if problem.numeric_answer is None:
            return False
        # Result should be a positive integer
        return problem.numeric_answer >= 1 and problem.numeric_answer == int(problem.numeric_answer)


__all__ = [
    "CombinationGenerator",
]
