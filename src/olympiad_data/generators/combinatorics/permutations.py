"""
Permutation generators for Stage 8 combinatorics.

This module provides generators for:
- Permutations P(n, r) - ordered arrangements
- Factorial computations
- Arrangements with all elements
"""

import random
from math import factorial, perm
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import SCRATCH_TIMES
from olympiad_data.core.digit_format import format_answer


@GeneratorRegistry.register("permutation")
class PermutationGenerator(ProblemGenerator):
    """
    Generator for permutation problems P(n, r).

    Produces problems computing P(n, r) = n! / (n-r)!

    Example: "Calculate $P(5, 3)$?"

    The number of ways to arrange r objects from n distinct objects
    where order matters.

    Difficulty scaling:
    - 0.0-0.3: Small n (3-5), r = n or n-1 (full permutations)
    - 0.3-0.6: Medium n (4-7), varying r
    - 0.6-1.0: Larger n (6-10), varying r
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: combinatorics awaits a staged rebuild

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> List[str]:
        return ["permutation_pnr", "factorial", "full_permutation"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a permutation problem."""
        params = self.get_difficulty_params(difficulty)

        n = random.randint(params["min_n"], params["max_n"])

        # Choose r based on difficulty
        if difficulty < 0.3:
            # Full permutation or nearly full
            r = random.choice([n, n - 1]) if n > 2 else n
        else:
            r = random.randint(params["min_r"], min(params["max_r"], n))

        result = perm(n, r)

        problem_data = {
            "n": n,
            "r": r,
            "result": result,
        }
        steps = self.generate_reasoning(problem_data)

        # Use standard P(n,r) notation
        question = f"{{{{COMPUTE_QUERY}}}} $P({n}, {r})$?"

        return Problem(
            question_template=question,
            steps=steps,
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="permutation_pnr",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for permutation problem."""
        n = problem_data["n"]
        r = problem_data["r"]
        result = problem_data["result"]

        steps = []

        # Step 1: State the formula
        steps.append(ReasoningStep(
            content=f"$P({n}, {r}) = \\frac{{{n}!}}{{({n}-{r})!}}$",
            operation="formula",
        ))

        # Step 2: Compute (n-r)
        n_minus_r = n - r
        steps.append(ReasoningStep(
            content=f"$= \\frac{{{n}!}}{{{n_minus_r}!}}$",
            operation="simplify_denominator",
        ))

        # Step 3: Expand or simplify
        if n_minus_r == 0:
            # P(n,n) = n!
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} ${n_minus_r}! = 1$",
                operation="note",
            ))
            steps.append(ReasoningStep(
                content=f"$= {n}!$",
                operation="simplify",
            ))
            # Expand the factorial
            if n <= 6:
                factorial_expansion = f" {SCRATCH_TIMES} ".join(str(i) for i in range(n, 0, -1))
                steps.append(ReasoningStep(
                    content=f"$= {factorial_expansion}$",
                    operation="expand",
                ))
        else:
            # Show cancellation pattern
            # P(n,r) = n * (n-1) * ... * (n-r+1)
            factors = [str(n - i) for i in range(r)]
            factors_str = f" {SCRATCH_TIMES} ".join(factors)
            steps.append(ReasoningStep(
                content=f"$= {factors_str}$",
                operation="expand_and_cancel",
            ))

            # If more than 2 factors, show intermediate
            if r > 2:
                running = n
                for i in range(1, r - 1):
                    running = running * (n - i)
                    next_factor = n - (i + 1) + 1
                steps.append(ReasoningStep(
                    content=f"$= {running} {SCRATCH_TIMES} {factors[-1]}$",
                    operation="partial_compute",
                ))

        # Final result
        steps.append(ReasoningStep(
            content=f"$= {result}$",
            operation="compute",
        ))

        # Therefore statement
        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} $P({n}, {r}) = {result}$",
            operation="conclude",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to permutation parameters."""
        if difficulty < 0.3:
            return {"min_n": 3, "max_n": 5, "min_r": 2, "max_r": 5}
        elif difficulty < 0.6:
            return {"min_n": 4, "max_n": 7, "min_r": 2, "max_r": 5}
        else:
            return {"min_n": 6, "max_n": 10, "min_r": 2, "max_r": 5}

    def validate(self, problem: Problem) -> bool:
        """Validate the permutation problem."""
        if problem.numeric_answer is None:
            return False
        # Result should be a positive integer
        return problem.numeric_answer >= 2 and problem.numeric_answer == int(problem.numeric_answer)


__all__ = [
    "PermutationGenerator",
]
