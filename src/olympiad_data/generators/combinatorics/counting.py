"""
Basic counting generators for Stage 8 combinatorics.

This module provides generators for:
- Multiplication principle (counting choices)
- Addition principle (counting alternatives)
- Sequential counting tasks
"""

import random
from math import prod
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


@GeneratorRegistry.register("basic_counting")
class BasicCountingGenerator(ProblemGenerator):
    """
    Generator for basic counting problems using multiplication principle.

    Produces problems like: "How many ways to choose from $3$ shirts and $4$ pants?"

    The multiplication principle states: If there are $n_1$ ways to do task 1,
    $n_2$ ways to do task 2, ..., $n_k$ ways to do task $k$, then there are
    $n_1 \\times n_2 \\times ... \\times n_k$ ways to do all tasks.

    Difficulty scaling:
    - 0.0-0.3: 2 categories, small numbers (2-5)
    - 0.3-0.6: 2-3 categories, medium numbers (3-8)
    - 0.6-1.0: 3-4 categories, larger numbers (4-10)
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: combinatorics awaits a staged rebuild

    @property
    def domain(self) -> Domain:
        return Domain.COMBINATORICS

    @property
    def problem_types(self) -> List[str]:
        return ["multiplication_principle", "sequential_counting"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a basic counting problem using multiplication principle."""
        params = self.get_difficulty_params(difficulty)

        # Generate the number of options for each category
        num_categories = params["num_categories"]
        min_val = params["min_val"]
        max_val = params["max_val"]

        values = [random.randint(min_val, max_val) for _ in range(num_categories)]
        result = prod(values)

        problem_data = {
            "values": values,
            "result": result,
            "num_categories": num_categories,
        }
        steps = self.generate_reasoning(problem_data)

        # Build the question template
        if num_categories == 2:
            question = f"{{{{COMPUTE_QUERY}}}} ${values[0]} \\times {values[1]}$ using the multiplication principle?"
        elif num_categories == 3:
            question = f"{{{{COMPUTE_QUERY}}}} ${values[0]} \\times {values[1]} \\times {values[2]}$ using the multiplication principle?"
        else:
            vals_str = " \\times ".join(str(v) for v in values)
            question = f"{{{{COMPUTE_QUERY}}}} ${vals_str}$ using the multiplication principle?"

        return Problem(
            question_template=question,
            steps=steps,
            answer=format_answer(result),
            stage=self.stage,
            domain=self.domain,
            problem_type="multiplication_principle",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for counting problem."""
        values = problem_data["values"]
        result = problem_data["result"]
        num_categories = problem_data["num_categories"]

        steps = []

        # Step 1: Write out the multiplication symbolically
        if num_categories == 2:
            steps.append(ReasoningStep(
                content=f"${values[0]} {SCRATCH_TIMES} {values[1]}$",
                operation="apply_principle",
                justification="multiplication principle",
            ))
        else:
            vals_str = f" {SCRATCH_TIMES} ".join(str(v) for v in values)
            steps.append(ReasoningStep(
                content=f"${vals_str}$",
                operation="apply_principle",
                justification="multiplication principle",
            ))

        # Step 3: Intermediate calculation if more than 2 values
        if num_categories > 2:
            running = values[0]
            for i in range(1, num_categories - 1):
                running = running * values[i]
                steps.append(ReasoningStep(
                    content=f"$= {running} {SCRATCH_TIMES} {values[i + 1]}$",
                    operation="partial_compute",
                ))

        # Step 4: Final result
        steps.append(ReasoningStep(
            content=f"$= {result}$",
            operation="compute",
        ))

        # Step 5: Therefore statement
        steps.append(ReasoningStep(
            content=f"{{{{THEREFORE}}}} ${result}$",
            operation="conclude",
        ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to counting parameters."""
        if difficulty < 0.3:
            return {"num_categories": 2, "min_val": 2, "max_val": 5}
        elif difficulty < 0.6:
            return {"num_categories": random.choice([2, 3]), "min_val": 3, "max_val": 8}
        else:
            return {"num_categories": random.choice([3, 4]), "min_val": 4, "max_val": 10}

    def validate(self, problem: Problem) -> bool:
        """Validate the counting problem."""
        if problem.numeric_answer is None:
            return False
        # Result should be reasonable for multiplication
        return 4 <= problem.numeric_answer <= 10000


__all__ = [
    "BasicCountingGenerator",
]
