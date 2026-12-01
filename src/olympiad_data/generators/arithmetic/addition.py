"""
Addition generators for Stages 1-7 arithmetic.

This module provides generators for:
- Single-digit addition (Stage 1) - no dual format
- 2-digit addition (Stage 2) - dual format
- 3-digit addition (Stage 3) - dual format
- 4-digit addition (Stage 4) - dual format
- 5-digit addition (Stage 5) - dual format
- 6-digit addition (Stage 6) - dual format

Each generator is registered separately for fine-grained curriculum control.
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
from olympiad_data.core.digit_format import (
    to_pipe_format,
    to_comma_format,
    format_answer,
    format_number_dual,
    format_latex_dual,
    get_digit_range,
)


@GeneratorRegistry.register("addition_1digit")
class SingleDigitAdditionGenerator(ProblemGenerator):
    """
    Generator for single-digit addition problems (Stage 1).

    Produces problems like: "Calculate $7 + 5$?" with answer "12"
    No dual format for single-digit numbers.

    Difficulty scaling:
    - 0.0-0.3: Numbers 1-5
    - 0.3-0.7: Numbers 1-9
    - 0.7-1.0: Numbers 5-9 (larger sums)
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: Use substage generators (2a-2e) instead

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["single_digit_addition"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a single-digit addition problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        a = rng.randint(params["min_val"], params["max_val"])
        b = rng.randint(params["min_val"], params["max_val"])
        result = a + b

        problem_data = {"a": a, "b": b, "result": result}
        steps = self.generate_reasoning(problem_data)

        # Use format_answer for consistency with dual-format curriculum
        formatted_answer = format_answer(result)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a} + {b}$?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="single_digit_addition",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for single-digit addition."""
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]

        return (
            ReasoningStep(content=f"${a} + {b}$", operation="setup"),
            ReasoningStep(content=f"$= {result}$", operation="compute"),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to number ranges."""
        if difficulty < 0.3:
            return {"min_val": 1, "max_val": 5}
        elif difficulty < 0.7:
            return {"min_val": 1, "max_val": 9}
        else:
            return {"min_val": 5, "max_val": 9}

    def validate(self, problem: Problem) -> bool:
        """Validate the addition is correct."""
        if problem.numeric_answer is None:
            return False
        return 2 <= problem.numeric_answer <= 18


class MultiDigitAdditionBase(ProblemGenerator):
    """
    Base class for multi-digit addition generators (Stages 2-7).

    Subclasses must set:
    - _digit_count: Number of digits for operands
    - _stage: Curriculum stage
    """

    _digit_count: int = 2
    _stage: int = 2

    @property
    def stage(self) -> int:
        return self._stage

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return [f"{self._digit_count}_digit_addition"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a multi-digit addition problem with dual format."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        min_val, max_val = get_digit_range(self._digit_count)

        # Scale range based on difficulty
        range_size = max_val - min_val
        if difficulty < 0.5:
            # Lower half of range for easier problems
            actual_max = min_val + int(range_size * (0.5 + difficulty))
            actual_min = min_val
        else:
            # Upper half of range for harder problems
            actual_min = min_val + int(range_size * (difficulty - 0.5))
            actual_max = max_val

        a = rng.randint(actual_min, actual_max)
        b = rng.randint(actual_min, actual_max)
        result = a + b

        problem_data = {"a": a, "b": b, "result": result, "digits": self._digit_count}
        steps = self.generate_reasoning(problem_data)

        # Format question - pure LaTeX, no pipe notation
        question_expr = f"${a} + {b}$"
        formatted_answer = format_answer(result)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {question_expr}?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=f"{self._digit_count}_digit_addition",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps with pipe notation for multi-digit numbers."""
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]
        digits = problem_data.get("digits", 2)

        # Setup step - use pipe notation for digit separation
        a_pipe = to_pipe_format(a)
        b_pipe = to_pipe_format(b)
        steps = [ReasoningStep(
            content=f"${a_pipe} + {b_pipe}$",
            operation="setup",
        )]

        # Place value decomposition based on digit count
        if digits == 2:
            steps.extend(self._two_digit_reasoning(a, b, result))
        elif digits == 3:
            steps.extend(self._three_digit_reasoning(a, b, result))
        elif digits == 4:
            steps.extend(self._four_digit_reasoning(a, b, result))
        else:
            # For 5+ digits, use simplified column addition reasoning
            steps.extend(self._large_digit_reasoning(a, b, result))

        # Final result - use pipe notation
        result_pipe = to_pipe_format(result)
        steps.append(ReasoningStep(
            content=f"$= {result_pipe}$",
            operation="result",
        ))

        return tuple(steps)

    def _two_digit_reasoning(
        self, a: int, b: int, result: int
    ) -> List[ReasoningStep]:
        """Generate reasoning for 2-digit addition with pipe notation."""
        a_tens = (a // 10) * 10
        a_ones = a % 10
        b_tens = (b // 10) * 10
        b_ones = b % 10

        tens_sum = a_tens + b_tens
        ones_sum = a_ones + b_ones

        return [
            ReasoningStep(
                content=f"$= ({to_pipe_format(a_tens)} + {a_ones}) + ({to_pipe_format(b_tens)} + {b_ones})$",
                operation="decompose",
            ),
            ReasoningStep(
                content=f"$= ({to_pipe_format(a_tens)} + {to_pipe_format(b_tens)}) + ({a_ones} + {b_ones})$",
                operation="regroup",
            ),
            ReasoningStep(
                content=f"$= {to_pipe_format(tens_sum)} + {to_pipe_format(ones_sum)}$",
                operation="add_parts",
            ),
        ]

    def _three_digit_reasoning(
        self, a: int, b: int, result: int
    ) -> List[ReasoningStep]:
        """Generate reasoning for 3-digit addition with pipe notation."""
        a_hundreds = (a // 100) * 100
        a_tens = ((a % 100) // 10) * 10
        a_ones = a % 10
        b_hundreds = (b // 100) * 100
        b_tens = ((b % 100) // 10) * 10
        b_ones = b % 10

        hundreds_sum = a_hundreds + b_hundreds
        tens_sum = a_tens + b_tens
        ones_sum = a_ones + b_ones

        return [
            ReasoningStep(
                content=f"$= ({to_pipe_format(a_hundreds)} + {to_pipe_format(a_tens)} + {a_ones}) + ({to_pipe_format(b_hundreds)} + {to_pipe_format(b_tens)} + {b_ones})$",
                operation="decompose",
            ),
            ReasoningStep(
                content=f"$= {to_pipe_format(hundreds_sum)} + {to_pipe_format(tens_sum)} + {to_pipe_format(ones_sum)}$",
                operation="add_parts",
            ),
        ]

    def _four_digit_reasoning(
        self, a: int, b: int, result: int
    ) -> List[ReasoningStep]:
        """Generate reasoning for 4-digit addition with pipe notation column work."""
        steps = []

        # Extract digits (ones, tens, hundreds, thousands)
        a_digits = [(a // (10**i)) % 10 for i in range(4)]
        b_digits = [(b // (10**i)) % 10 for i in range(4)]

        carry = 0
        partial_sums = []
        for i in range(4):
            col_sum = a_digits[i] + b_digits[i] + carry
            digit = col_sum % 10
            carry = col_sum // 10
            partial_sums.append((a_digits[i], b_digits[i], col_sum, digit, carry))

        # Show column-by-column addition with pipe notation for results
        for i, (ad, bd, col_sum, digit, new_carry) in enumerate(partial_sums):
            place = ["ones", "tens", "hundreds", "thousands"][i]
            col_sum_pipe = to_pipe_format(col_sum) if col_sum >= 10 else str(col_sum)
            if i == 0:
                steps.append(ReasoningStep(
                    content=f"${ad} + {bd} = {col_sum_pipe}$",
                    operation=f"add_{place}",
                    justification="column addition",
                ))
            else:
                prev_carry = partial_sums[i-1][4]
                if prev_carry > 0:
                    steps.append(ReasoningStep(
                        content=f"${ad} + {bd} + {prev_carry} = {col_sum_pipe}$",
                        operation=f"add_{place}",
                        justification="column addition with carry",
                    ))
                else:
                    steps.append(ReasoningStep(
                        content=f"${ad} + {bd} = {col_sum_pipe}$",
                        operation=f"add_{place}",
                        justification="column addition",
                    ))

        return steps

    def _large_digit_reasoning(
        self, a: int, b: int, result: int
    ) -> List[ReasoningStep]:
        """Generate reasoning for 5+ digit addition with pipe notation column work."""
        steps = []

        # Get number of digits
        num_digits = max(len(str(a)), len(str(b)))

        # Extract all digits
        a_digits = [(a // (10**i)) % 10 for i in range(num_digits)]
        b_digits = [(b // (10**i)) % 10 for i in range(num_digits)]

        # Compute column sums with carries
        carry = 0
        partial_sums = []
        for i in range(num_digits):
            col_sum = a_digits[i] + b_digits[i] + carry
            digit = col_sum % 10
            carry = col_sum // 10
            partial_sums.append((a_digits[i], b_digits[i], col_sum, digit, carry))

        # Show first few and last column additions (avoid too many steps)
        positions_to_show = [0, 1, 2] if num_digits > 4 else list(range(num_digits))
        if num_digits > 4:
            positions_to_show.append(num_digits - 1)

        for i in positions_to_show:
            ad, bd, col_sum, digit, new_carry = partial_sums[i]
            col_sum_pipe = to_pipe_format(col_sum) if col_sum >= 10 else str(col_sum)
            if i == 0:
                steps.append(ReasoningStep(
                    content=f"${ad} + {bd} = {col_sum_pipe}$",
                    operation=f"add_col_{i}",
                    justification="column addition",
                ))
            else:
                prev_carry = partial_sums[i-1][4]
                if prev_carry > 0:
                    steps.append(ReasoningStep(
                        content=f"${ad} + {bd} + {prev_carry} = {col_sum_pipe}$",
                        operation=f"add_col_{i}",
                        justification="column addition with carry",
                    ))
                else:
                    steps.append(ReasoningStep(
                        content=f"${ad} + {bd} = {col_sum_pipe}$",
                        operation=f"add_col_{i}",
                        justification="column addition",
                    ))

        return steps

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to generation parameters."""
        min_val, max_val = get_digit_range(self._digit_count)
        return {"min_val": min_val, "max_val": max_val, "digits": self._digit_count}

    def validate(self, problem: Problem) -> bool:
        """Validate the addition is correct."""
        if problem.numeric_answer is None:
            return False
        min_val, _ = get_digit_range(self._digit_count)
        return problem.numeric_answer >= min_val * 2


@GeneratorRegistry.register("addition_2digit_stage0")
class TwoDigitAdditionStage0Generator(MultiDigitAdditionBase):
    """
    Generator for 2-digit addition problems (Stage 0 - baseline).

    Produces minimal reasoning (just setup and result) matching overfit-0 format.
    This is the simplest arithmetic stage before format learning.
    """
    _digit_count = 2
    _stage = 0  # Stage 0 = baseline 2-digit addition

    def __init__(self):
        """Initialize with empty exclusion set."""
        super().__init__()
        self.excluded_pairs = set()

    def set_exclusions(self, excluded_pairs: set):
        """
        Set (a, b) pairs to exclude from generation.

        Args:
            excluded_pairs: Set of (a, b) tuples to avoid generating
        """
        self.excluded_pairs = excluded_pairs

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a 2-digit addition problem, avoiding excluded pairs."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        min_val, max_val = get_digit_range(self._digit_count)

        # Scale range based on difficulty
        range_size = max_val - min_val
        if difficulty < 0.5:
            actual_max = min_val + int(range_size * (0.5 + difficulty))
            actual_min = min_val
        else:
            actual_min = min_val + int(range_size * (difficulty - 0.5))
            actual_max = max_val

        # Try to generate a non-excluded pair (max 1000 attempts)
        max_attempts = 1000
        for _ in range(max_attempts):
            a = rng.randint(actual_min, actual_max)
            b = rng.randint(actual_min, actual_max)

            # Check if this pair should be excluded
            if (a, b) not in self.excluded_pairs:
                break
        # If we exhausted attempts, just use the last pair
        # (shouldn't happen with only 20 excluded out of 8100)

        result = a + b
        problem_data = {"a": a, "b": b, "result": result, "digits": self._digit_count}
        steps = self.generate_reasoning(problem_data)

        # Format question - pure LaTeX, no pipe notation
        question_expr = f"${a} + {b}$"
        formatted_answer = format_answer(result)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {question_expr}?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=f"{self._digit_count}_digit_addition",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """
        Generate minimal reasoning steps for stage 0.

        Format matches overfit-0 fixed dataset:
        - Step 1: "$10 + 15$" (setup)
        - Step 2: "$= 25$" (result)

        No place value decomposition, no pipe notation.
        """
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]

        # Stage 0: Minimal steps (same as overfit-0)
        return (
            ReasoningStep(
                content=f"${a} + {b}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"$= {result}$",
                operation="result",
            ),
        )


@GeneratorRegistry.register("addition_2digit")
class TwoDigitAdditionGenerator(MultiDigitAdditionBase):
    """Generator for 2-digit addition problems (Stage 3)."""
    _digit_count = 2
    _stage = 3  # Stage 1=format, Stage 2=1-digit, Stage 3=2-digit


@GeneratorRegistry.register("addition_3digit")
class ThreeDigitAdditionGenerator(MultiDigitAdditionBase):
    """Generator for 3-digit addition problems (Stage 4)."""
    _digit_count = 3
    _stage = 4


@GeneratorRegistry.register("addition_4digit")
class FourDigitAdditionGenerator(MultiDigitAdditionBase):
    """Generator for 4-digit addition problems (Stage 5)."""
    _digit_count = 4
    _stage = 5


@GeneratorRegistry.register("addition_5digit")
class FiveDigitAdditionGenerator(MultiDigitAdditionBase):
    """Generator for 5-digit addition problems (Stage 6)."""
    _digit_count = 5
    _stage = 6


@GeneratorRegistry.register("addition_6digit")
class SixDigitAdditionGenerator(MultiDigitAdditionBase):
    """Deprecated legacy generator for 6-digit addition problems."""
    _digit_count = 6
    _stage = -2


# Factory function for programmatic access
def generate_addition_problem(
    digit_count: int,
    difficulty: float = 0.5,
) -> Problem:
    """
    Generate an addition problem for a specific digit count.

    Args:
        digit_count: Number of digits (1-6).
        difficulty: Problem difficulty (0.0-1.0).

    Returns:
        Generated Problem instance.

    Raises:
        ValueError: If digit_count is out of range.
    """
    generators = {
        1: SingleDigitAdditionGenerator,
        2: TwoDigitAdditionGenerator,
        3: ThreeDigitAdditionGenerator,
        4: FourDigitAdditionGenerator,
        5: FiveDigitAdditionGenerator,
        6: SixDigitAdditionGenerator,
    }

    if digit_count not in generators:
        raise ValueError(f"digit_count must be 1-6, got {digit_count}")

    generator = generators[digit_count]()
    return generator.generate(difficulty=difficulty)


# Keep backward compatibility aliases
@GeneratorRegistry.register("addition_single_digit")
class SingleDigitAdditionAlias(SingleDigitAdditionGenerator):
    """Backward compatibility alias for addition_single_digit."""
    pass


@GeneratorRegistry.register("addition_multi_digit")
class MultiDigitAdditionAlias(TwoDigitAdditionGenerator):
    """Backward compatibility alias for addition_multi_digit (defaults to 2-digit)."""
    pass


MultiDigitAdditionGenerator = MultiDigitAdditionAlias
