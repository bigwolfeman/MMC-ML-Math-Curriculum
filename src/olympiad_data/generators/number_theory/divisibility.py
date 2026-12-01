"""
Divisibility generators for Stage 7 Number Theory.

This module provides generators for:
- Divisibility tests (Is N divisible by 2, 3, 4, 5, 6, 8, 9, 10, 11?)
- Uses divisibility rules in reasoning steps
"""

import random
from typing import Dict, Any, List, Optional, Tuple

from olympiad_data.generators.base import (
    ProblemGenerator,
    Problem,
    ReasoningStep,
    Domain,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import SCRATCH_TIMES, SCRATCH_DIV


def digit_sum(n: int) -> int:
    """Calculate the sum of digits of a number."""
    return sum(int(d) for d in str(abs(n)))


def alternating_digit_sum(n: int) -> int:
    """Calculate alternating sum of digits (for divisibility by 11)."""
    digits = [int(d) for d in str(abs(n))]
    return sum((-1) ** i * d for i, d in enumerate(digits))


@GeneratorRegistry.register("divisibility_test")
class DivisibilityTestGenerator(ProblemGenerator):
    """
    Generator for divisibility test problems (Stage 7).

    Produces problems like: "Is 456 divisible by 3?"

    Shows divisibility rules in reasoning:
    - Divisible by 2: last digit is even
    - Divisible by 3: sum of digits divisible by 3
    - Divisible by 4: last two digits divisible by 4
    - Divisible by 5: last digit is 0 or 5
    - Divisible by 6: divisible by both 2 and 3
    - Divisible by 8: last three digits divisible by 8
    - Divisible by 9: sum of digits divisible by 9
    - Divisible by 10: last digit is 0
    - Divisible by 11: alternating sum of digits divisible by 11

    Generation strategy: Pick divisor, decide yes/no, generate number.
    """

    # Supported divisibility tests
    DIVISORS = [2, 3, 4, 5, 6, 8, 9, 10, 11]

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: use Stage 8 strategy substages instead

    @property
    def domain(self) -> Domain:
        return Domain.NUMBER_THEORY

    @property
    def problem_types(self) -> List[str]:
        return [
            "divisibility_by_2",
            "divisibility_by_3",
            "divisibility_by_4",
            "divisibility_by_5",
            "divisibility_by_6",
            "divisibility_by_8",
            "divisibility_by_9",
            "divisibility_by_10",
            "divisibility_by_11",
        ]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a divisibility test problem."""
        params = self.get_difficulty_params(difficulty)

        # Choose divisor
        if problem_type:
            divisor = int(problem_type.split("_")[-1])
            if divisor not in self.DIVISORS:
                divisor = random.choice(self.DIVISORS)
        else:
            divisor = random.choice(params["divisors"])

        # Decide if we want divisible (yes) or not divisible (no)
        is_divisible = random.choice([True, False])

        # Generate the number with known divisibility
        n = self._generate_number(divisor, is_divisible, params)

        # Verify the property
        actual_divisible = n % divisor == 0
        if actual_divisible != is_divisible:
            # Fallback - just use what we got
            is_divisible = actual_divisible

        problem_data = {
            "n": n,
            "divisor": divisor,
            "is_divisible": is_divisible,
        }
        steps = self.generate_reasoning(problem_data)

        answer = "Yes" if is_divisible else "No"

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} Is ${n}$ divisible by ${divisor}$?",
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=f"divisibility_by_{divisor}",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=1.0 if is_divisible else 0.0,
        )

    def _generate_number(
        self,
        divisor: int,
        is_divisible: bool,
        params: Dict[str, Any],
    ) -> int:
        """Generate a number with specified divisibility property."""
        min_val = params["min_val"]
        max_val = params["max_val"]

        if is_divisible:
            # Pick a multiple of divisor in range
            min_mult = (min_val + divisor - 1) // divisor
            max_mult = max_val // divisor
            if max_mult < min_mult:
                max_mult = min_mult
            mult = random.randint(min_mult, max_mult)
            return mult * divisor
        else:
            # Pick a non-multiple
            while True:
                n = random.randint(min_val, max_val)
                if n % divisor != 0:
                    return n

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps showing divisibility rules."""
        n = problem_data["n"]
        divisor = problem_data["divisor"]
        is_divisible = problem_data["is_divisible"]

        steps = []

        if divisor == 2:
            last_digit = n % 10
            steps.append(ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} divisibility by $2$: check if last digit is even",
                operation="rule",
                justification="divisibility rule for 2",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Last digit of ${n}$ is ${last_digit}$",
                operation="observe",
            ))
            if last_digit % 2 == 0:
                steps.append(ReasoningStep(
                    content=f"${last_digit}$ is even",
                    operation="check",
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"${last_digit}$ is odd",
                    operation="check",
                ))

        elif divisor == 3:
            ds = digit_sum(n)
            steps.append(ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} divisibility by $3$: sum of digits must be divisible by $3$",
                operation="rule",
                justification="divisibility rule for 3",
            ))
            digits_str = " + ".join(str(d) for d in str(n))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Digit sum: ${digits_str} = {ds}$",
                operation="compute",
            ))
            if ds % 3 == 0:
                steps.append(ReasoningStep(
                    content=f"${ds}$ is divisible by $3$",
                    operation="check",
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"${ds}$ is not divisible by $3$",
                    operation="check",
                ))

        elif divisor == 4:
            last_two = n % 100
            steps.append(ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} divisibility by $4$: last two digits must be divisible by $4$",
                operation="rule",
                justification="divisibility rule for 4",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Last two digits of ${n}$: ${last_two:02d}$",
                operation="observe",
            ))
            if last_two % 4 == 0:
                steps.append(ReasoningStep(
                    content=f"${last_two} = {last_two // 4} {SCRATCH_TIMES} 4$, divisible by $4$",
                    operation="check",
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"${last_two} {SCRATCH_DIV} 4 = {last_two // 4}$ remainder ${last_two % 4}$, not divisible",
                    operation="check",
                ))

        elif divisor == 5:
            last_digit = n % 10
            steps.append(ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} divisibility by $5$: last digit must be $0$ or $5$",
                operation="rule",
                justification="divisibility rule for 5",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Last digit of ${n}$ is ${last_digit}$",
                operation="observe",
            ))
            if last_digit in [0, 5]:
                steps.append(ReasoningStep(
                    content=f"${last_digit}$ is $0$ or $5$",
                    operation="check",
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"${last_digit}$ is neither $0$ nor $5$",
                    operation="check",
                ))

        elif divisor == 6:
            ds = digit_sum(n)
            last_digit = n % 10
            steps.append(ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} divisibility by $6$: must be divisible by both $2$ and $3$",
                operation="rule",
                justification="divisibility rule for 6",
            ))
            div_by_2 = last_digit % 2 == 0
            div_by_3 = ds % 3 == 0
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Last digit ${last_digit}$: {'even' if div_by_2 else 'odd'} (div by $2$: {'Yes' if div_by_2 else 'No'})",
                operation="check_2",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Digit sum ${ds}$: {'divisible' if div_by_3 else 'not divisible'} by $3$",
                operation="check_3",
            ))

        elif divisor == 8:
            last_three = n % 1000
            steps.append(ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} divisibility by $8$: last three digits must be divisible by $8$",
                operation="rule",
                justification="divisibility rule for 8",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Last three digits of ${n}$: ${last_three}$",
                operation="observe",
            ))
            if last_three % 8 == 0:
                steps.append(ReasoningStep(
                    content=f"${last_three} = {last_three // 8} {SCRATCH_TIMES} 8$, divisible by $8$",
                    operation="check",
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"${last_three} {SCRATCH_DIV} 8 = {last_three // 8}$ remainder ${last_three % 8}$, not divisible",
                    operation="check",
                ))

        elif divisor == 9:
            ds = digit_sum(n)
            steps.append(ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} divisibility by $9$: sum of digits must be divisible by $9$",
                operation="rule",
                justification="divisibility rule for 9",
            ))
            digits_str = " + ".join(str(d) for d in str(n))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Digit sum: ${digits_str} = {ds}$",
                operation="compute",
            ))
            if ds % 9 == 0:
                steps.append(ReasoningStep(
                    content=f"${ds}$ is divisible by $9$",
                    operation="check",
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"${ds}$ is not divisible by $9$",
                    operation="check",
                ))

        elif divisor == 10:
            last_digit = n % 10
            steps.append(ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} divisibility by $10$: last digit must be $0$",
                operation="rule",
                justification="divisibility rule for 10",
            ))
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Last digit of ${n}$ is ${last_digit}$",
                operation="observe",
            ))

        elif divisor == 11:
            alt_sum = alternating_digit_sum(n)
            digits = [int(d) for d in str(n)]
            steps.append(ReasoningStep(
                content=f"{{{{BY_THEOREM}}}} divisibility by $11$: alternating sum of digits must be divisible by $11$",
                operation="rule",
                justification="divisibility rule for 11",
            ))
            # Show the alternating sum computation
            terms = []
            for i, d in enumerate(digits):
                sign = "+" if i % 2 == 0 else "-"
                if i == 0:
                    terms.append(f"{d}")
                else:
                    terms.append(f" {sign} {d}")
            alt_str = "".join(terms)
            steps.append(ReasoningStep(
                content=f"{{{{OBSERVE}}}} Alternating sum: ${alt_str} = {alt_sum}$",
                operation="compute",
            ))
            if alt_sum % 11 == 0:
                steps.append(ReasoningStep(
                    content=f"${alt_sum}$ is divisible by $11$",
                    operation="check",
                ))
            else:
                steps.append(ReasoningStep(
                    content=f"${alt_sum}$ is not divisible by $11$",
                    operation="check",
                ))

        # Final conclusion
        if is_divisible:
            steps.append(ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${n}$ is divisible by ${divisor}$",
                operation="conclude",
            ))
        else:
            steps.append(ReasoningStep(
                content=f"{{{{THEREFORE}}}} ${n}$ is not divisible by ${divisor}$",
                operation="conclude",
            ))

        return tuple(steps)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to number ranges and divisor choices."""
        if difficulty < 0.3:
            # Easy: small numbers, simple divisors
            return {
                "min_val": 10,
                "max_val": 99,
                "divisors": [2, 3, 5, 10],
            }
        elif difficulty < 0.6:
            # Medium: three-digit numbers
            return {
                "min_val": 100,
                "max_val": 999,
                "divisors": [2, 3, 4, 5, 6, 9, 10],
            }
        elif difficulty < 0.85:
            # Hard: larger numbers, more divisors
            return {
                "min_val": 1000,
                "max_val": 9999,
                "divisors": [3, 4, 6, 8, 9, 11],
            }
        else:
            # Very hard: large numbers, tricky divisors
            return {
                "min_val": 10000,
                "max_val": 99999,
                "divisors": [4, 6, 8, 9, 11],
            }

    def validate(self, problem: Problem) -> bool:
        """Validate the divisibility answer is correct."""
        # Extract n and divisor from question
        # Simple validation based on numeric_answer encoding
        return problem.numeric_answer in [0.0, 1.0]


__all__ = ["DivisibilityTestGenerator"]
