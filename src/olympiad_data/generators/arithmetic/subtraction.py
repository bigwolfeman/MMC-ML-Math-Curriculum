"""
Subtraction generators for Stages 1-7 arithmetic.

This module provides generators for:
- Single-digit subtraction (Stage 1) - always non-negative
- 2-digit subtraction (Stage 2) - with borrowing
- 3-digit subtraction (Stage 3)
- 4-digit subtraction (Stage 4)
- 5-digit subtraction (Stage 5)
- 6-digit subtraction (Stage 6)

All generators ensure a >= b for non-negative integer results.
Output is pure symbolic math with no English prose and no pipe notation.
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
    format_answer,
    get_digit_range,
)
from olympiad_data.core.symbol_spin import (
    SCRATCH_MINUS,
    SCRATCH_ARROW,
)


@GeneratorRegistry.register("subtraction_1digit")
class SingleDigitSubtractionGenerator(ProblemGenerator):
    """
    Generator for single-digit subtraction problems (Stage 1).

    Always produces non-negative results (a >= b).
    Produces problems like: "Calculate $8 - 3$?" with answer "5"
    No dual format for single-digit numbers.
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: Use substage generators (2a-2e) instead

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["single_digit_subtraction"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a single-digit subtraction problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # Ensure a >= b for non-negative result
        a = rng.randint(params["min_val"], params["max_val"])
        b = rng.randint(params["min_val"], min(a, params["max_val"]))

        if a < b:
            a, b = b, a  # Swap to ensure non-negative

        result = a - b

        problem_data = {"a": a, "b": b, "result": result}
        steps = self.generate_reasoning(problem_data)

        # Use format_answer for consistency with dual-format curriculum
        formatted_answer = format_answer(result)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a} - {b}$?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="single_digit_subtraction",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for single-digit subtraction."""
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]

        return (
            ReasoningStep(content=f"${a} - {b}$", operation="setup"),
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
        """Validate the subtraction result is non-negative."""
        if problem.numeric_answer is None:
            return False
        return 0 <= problem.numeric_answer <= 9


class MultiDigitSubtractionBase(ProblemGenerator):
    """
    Base class for multi-digit subtraction generators (Stages 2-7).

    Ensures a >= b for non-negative results.
    Includes borrowing detection and reasoning.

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
        return [f"{self._digit_count}_digit_subtraction"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a multi-digit subtraction problem with dual format."""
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

        # Generate a and b, ensuring a >= b
        a = rng.randint(actual_min, actual_max)
        b = rng.randint(actual_min, actual_max)

        if a < b:
            a, b = b, a

        result = a - b

        # Check if borrowing is needed
        needs_borrowing = self._check_borrowing(a, b)

        problem_data = {
            "a": a, "b": b, "result": result,
            "digits": self._digit_count,
            "needs_borrowing": needs_borrowing,
        }
        steps = self.generate_reasoning(problem_data)

        # Format question (pure symbolic, no pipe notation)
        question_expr = f"${a} - {b}$"
        formatted_answer = format_answer(result)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} {question_expr}?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=f"{self._digit_count}_digit_subtraction",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def _check_borrowing(self, a: int, b: int) -> bool:
        """Check if subtraction requires borrowing."""
        while a > 0 or b > 0:
            if (a % 10) < (b % 10):
                return True
            a //= 10
            b //= 10
        return False

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps with pipe notation for multi-digit subtraction.

        Uses fixed UTF-8 symbols for consistent scratchpad notation.
        """
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]
        digits = problem_data.get("digits", 2)
        needs_borrowing = problem_data.get("needs_borrowing", False)

        # Setup step with pipe notation
        a_pipe = to_pipe_format(a)
        b_pipe = to_pipe_format(b)
        steps = [ReasoningStep(
            content=f"${a_pipe} {SCRATCH_MINUS} {b_pipe}$",
            operation="setup",
        )]

        if needs_borrowing:
            # Find first column that needs borrowing for symbolic representation
            a_digits = [(a // (10**i)) % 10 for i in range(digits)]
            b_digits = [(b // (10**i)) % 10 for i in range(digits)]
            for i in range(digits):
                if a_digits[i] < b_digits[i] and i + 1 < digits:
                    # Show regrouping: decrement higher place, add 10 to current
                    new_higher = a_digits[i+1] - 1
                    new_current = a_digits[i] + 10
                    # Pure symbolic: show transformation with arrow
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i+1]}|{a_digits[i]} {SCRATCH_ARROW} {new_higher}|{to_pipe_format(new_current)}$",
                        operation="regroup",
                    ))
                    break

        # Place value reasoning based on digit count
        if digits == 2:
            steps.extend(self._two_digit_reasoning(a, b, result, needs_borrowing))
        elif digits == 3:
            steps.extend(self._three_digit_reasoning(a, b, result, needs_borrowing))
        elif digits == 4:
            steps.extend(self._four_digit_reasoning(a, b, result))
        else:
            steps.extend(self._large_digit_reasoning(a, b, result))

        # Final result with pipe notation
        result_pipe = to_pipe_format(result)
        steps.append(ReasoningStep(
            content=f"$= {result_pipe}$",
            operation="result",
        ))

        return tuple(steps)

    def _two_digit_reasoning(
        self, a: int, b: int, result: int, needs_borrowing: bool
    ) -> List[ReasoningStep]:
        """Generate reasoning for 2-digit subtraction with pipe notation.

        Uses pure symbolic notation - no English text labels.
        Note: Borrowing transformation is shown in generate_reasoning, not here.
        """
        a_tens, a_ones = a // 10, a % 10
        b_tens, b_ones = b // 10, b % 10

        steps = []

        if needs_borrowing and a_ones < b_ones:
            # Compute with borrowed values
            new_a_tens = a_tens - 1
            new_a_ones = a_ones + 10
            ones_diff = new_a_ones - b_ones
            tens_diff = new_a_tens - b_tens

            # Ones column subtraction (after borrowing)
            steps.append(ReasoningStep(
                content=f"${to_pipe_format(new_a_ones)} {SCRATCH_MINUS} {b_ones} = {ones_diff}$",
                operation="subtract_ones",
            ))
            # Tens column subtraction (after borrowing)
            steps.append(ReasoningStep(
                content=f"${new_a_tens} {SCRATCH_MINUS} {b_tens} = {tens_diff}$",
                operation="subtract_tens",
            ))
        else:
            ones_diff = a_ones - b_ones
            tens_diff = a_tens - b_tens

            # Ones column subtraction
            steps.append(ReasoningStep(
                content=f"${a_ones} {SCRATCH_MINUS} {b_ones} = {ones_diff}$",
                operation="subtract_ones",
            ))
            # Tens column subtraction
            steps.append(ReasoningStep(
                content=f"${a_tens} {SCRATCH_MINUS} {b_tens} = {tens_diff}$",
                operation="subtract_tens",
            ))

        return steps

    def _three_digit_reasoning(
        self, a: int, b: int, result: int, needs_borrowing: bool
    ) -> List[ReasoningStep]:
        """Generate reasoning for 3-digit subtraction with pipe notation column work.

        Uses pure symbolic notation with consistent UTF-8 minus sign.
        """
        steps = []

        # Extract digits (ones, tens, hundreds)
        a_digits = [(a // (10**i)) % 10 for i in range(3)]
        b_digits = [(b // (10**i)) % 10 for i in range(3)]

        # Process column by column with borrowing
        borrow = 0
        for i in range(3):
            ad = a_digits[i] - borrow
            bd = b_digits[i]
            if ad < bd:
                # Need to borrow
                ad += 10
                next_borrow = 1
                diff = ad - bd
                ad_pipe = to_pipe_format(ad) if ad >= 10 else str(ad)
                if borrow > 0:
                    # (digit - borrow) + 10 - subtrahend = diff
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i]} {SCRATCH_MINUS} {borrow} + {to_pipe_format(10)} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
                else:
                    # digit + 10 - subtrahend = diff
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i]} + {to_pipe_format(10)} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
                borrow = next_borrow
            else:
                diff = ad - bd
                if borrow > 0:
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i]} {SCRATCH_MINUS} {borrow} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
                else:
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i]} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
                borrow = 0

        return steps

    def _four_digit_reasoning(
        self, a: int, b: int, result: int
    ) -> List[ReasoningStep]:
        """Generate reasoning for 4-digit subtraction with pipe notation column work.

        Uses pure symbolic notation with consistent UTF-8 minus sign.
        """
        steps = []

        # Extract digits
        a_digits = [(a // (10**i)) % 10 for i in range(4)]
        b_digits = [(b // (10**i)) % 10 for i in range(4)]

        # Process column by column with borrowing
        borrow = 0
        for i in range(4):
            ad = a_digits[i] - borrow
            bd = b_digits[i]
            if ad < bd:
                ad += 10
                diff = ad - bd
                if borrow > 0:
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i]} {SCRATCH_MINUS} {borrow} + {to_pipe_format(10)} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
                else:
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i]} + {to_pipe_format(10)} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
                borrow = 1
            else:
                diff = ad - bd
                if borrow > 0:
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i]} {SCRATCH_MINUS} {borrow} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
                else:
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i]} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
                borrow = 0

        return steps

    def _large_digit_reasoning(
        self, a: int, b: int, result: int
    ) -> List[ReasoningStep]:
        """Generate reasoning for 5+ digit subtraction with pipe notation column work.

        Uses pure symbolic notation with consistent UTF-8 minus sign.
        """
        steps = []

        # Get number of digits
        num_digits = max(len(str(a)), len(str(b)))

        # Extract all digits
        a_digits = [(a // (10**i)) % 10 for i in range(num_digits)]
        b_digits = [(b // (10**i)) % 10 for i in range(num_digits)]

        # Show first few and last column subtractions (avoid too many steps)
        positions_to_show = [0, 1, 2] if num_digits > 4 else list(range(num_digits))
        if num_digits > 4:
            positions_to_show.append(num_digits - 1)

        # Process column by column with borrowing (simulate for shown positions)
        borrow = 0
        results = []
        for i in range(num_digits):
            ad = a_digits[i] - borrow
            bd = b_digits[i]
            if ad < bd:
                ad += 10
                diff = ad - bd
                results.append((a_digits[i], bd, diff, borrow, True))
                borrow = 1
            else:
                diff = ad - bd
                results.append((a_digits[i], bd, diff, borrow, False))
                borrow = 0

        for i in positions_to_show:
            ad_orig, bd, diff, prev_borrow, borrowed = results[i]
            if borrowed:
                if prev_borrow > 0:
                    steps.append(ReasoningStep(
                        content=f"${ad_orig} {SCRATCH_MINUS} {prev_borrow} + {to_pipe_format(10)} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
                else:
                    steps.append(ReasoningStep(
                        content=f"${ad_orig} + {to_pipe_format(10)} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
            else:
                if prev_borrow > 0:
                    steps.append(ReasoningStep(
                        content=f"${ad_orig} {SCRATCH_MINUS} {prev_borrow} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))
                else:
                    steps.append(ReasoningStep(
                        content=f"${ad_orig} {SCRATCH_MINUS} {bd} = {diff}$",
                        operation=f"subtract_col_{i}",
                    ))

        return steps

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to generation parameters."""
        min_val, max_val = get_digit_range(self._digit_count)
        return {"min_val": min_val, "max_val": max_val, "digits": self._digit_count}

    def validate(self, problem: Problem) -> bool:
        """Validate the subtraction result is non-negative."""
        if problem.numeric_answer is None:
            return False
        return problem.numeric_answer >= 0


@GeneratorRegistry.register("subtraction_2digit")
class TwoDigitSubtractionGenerator(MultiDigitSubtractionBase):
    """Generator for 2-digit subtraction problems (Stage 3)."""
    _digit_count = 2
    _stage = 3  # Stage 1=format, Stage 2=1-digit, Stage 3=2-digit


@GeneratorRegistry.register("subtraction_3digit")
class ThreeDigitSubtractionGenerator(MultiDigitSubtractionBase):
    """Generator for 3-digit subtraction problems (Stage 4)."""
    _digit_count = 3
    _stage = 4


@GeneratorRegistry.register("subtraction_4digit")
class FourDigitSubtractionGenerator(MultiDigitSubtractionBase):
    """Generator for 4-digit subtraction problems (Stage 5)."""
    _digit_count = 4
    _stage = 5


@GeneratorRegistry.register("subtraction_5digit")
class FiveDigitSubtractionGenerator(MultiDigitSubtractionBase):
    """Generator for 5-digit subtraction problems (Stage 6)."""
    _digit_count = 5
    _stage = 6


@GeneratorRegistry.register("subtraction_6digit")
class SixDigitSubtractionGenerator(MultiDigitSubtractionBase):
    """Deprecated legacy generator for 6-digit subtraction problems."""
    _digit_count = 6
    _stage = -2


# Factory function for programmatic access
def generate_subtraction_problem(
    digit_count: int,
    difficulty: float = 0.5,
) -> Problem:
    """
    Generate a subtraction problem for a specific digit count.

    Args:
        digit_count: Number of digits (1-6).
        difficulty: Problem difficulty (0.0-1.0).

    Returns:
        Generated Problem instance.

    Raises:
        ValueError: If digit_count is out of range.
    """
    generators = {
        1: SingleDigitSubtractionGenerator,
        2: TwoDigitSubtractionGenerator,
        3: ThreeDigitSubtractionGenerator,
        4: FourDigitSubtractionGenerator,
        5: FiveDigitSubtractionGenerator,
        6: SixDigitSubtractionGenerator,
    }

    if digit_count not in generators:
        raise ValueError(f"digit_count must be 1-6, got {digit_count}")

    generator = generators[digit_count]()
    return generator.generate(difficulty=difficulty)


# Keep backward compatibility aliases
@GeneratorRegistry.register("subtraction_single_digit")
class SingleDigitSubtractionAlias(SingleDigitSubtractionGenerator):
    """Backward compatibility alias for subtraction_single_digit."""
    pass


@GeneratorRegistry.register("subtraction_multi_digit")
class MultiDigitSubtractionAlias(TwoDigitSubtractionGenerator):
    """Backward compatibility alias for subtraction_multi_digit (defaults to 2-digit)."""
    pass


MultiDigitSubtractionGenerator = MultiDigitSubtractionAlias
