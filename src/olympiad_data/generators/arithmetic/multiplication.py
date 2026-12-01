"""
Multiplication generators for Stages 1-7 arithmetic.

This module provides generators for:
- Single-digit multiplication / times tables (Stage 2)
- 2-digit multiplication (Stage 3)
- 3-digit multiplication (Stage 4)
- 4-digit multiplication (Stage 5)
- 5-digit multiplication (Stage 6)
- 6-digit multiplication (Stage 7)

For multi-digit multiplication:
- First operand matches the digit count
- Second operand is typically single-digit or small
- Result will have more digits than inputs

Output is pure symbolic math with no English prose or pipe notation.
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
    format_answer,
    get_digit_range,
)
from olympiad_data.core.symbol_spin import spin_times, SCRATCH_TIMES


@GeneratorRegistry.register("multiplication_1digit")
class SingleDigitMultiplicationGenerator(ProblemGenerator):
    """
    Generator for single-digit multiplication / times tables (Stage 2).

    Produces problems like: "Calculate $7 \\times 8$?" with answer "56"
    Covers times tables from 2x2 to 9x9.
    Pure symbolic math output.
    """

    @property
    def stage(self) -> int:
        return -2  # DEPRECATED: Use substage generators (2a-2e) instead

    @property
    def domain(self) -> Domain:
        return Domain.ARITHMETIC

    @property
    def problem_types(self) -> List[str]:
        return ["single_digit_multiplication", "times_table"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a single-digit multiplication problem."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        params = self.get_difficulty_params(difficulty)

        # (A fresh `random.Random()` used to be created here "for consistent symbol
        # choice within this problem". Being unseeded, it also made the symbol
        # choice unreproducible; the caller's rng above serves the same purpose.)
        times_sym = spin_times(rng)

        a = rng.randint(params["min_val"], params["max_val"])
        b = rng.randint(params["min_val"], params["max_val"])
        result = a * b

        problem_data = {"a": a, "b": b, "result": result, "times_sym": times_sym}
        steps = self.generate_reasoning(problem_data)

        # Use format_answer for consistency with dual-format curriculum
        formatted_answer = format_answer(result)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a} {times_sym} {b}$?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type="single_digit_multiplication",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for single-digit multiplication.

        Uses fixed SCRATCH_TIMES (×) for consistent scratchpad notation.
        """
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]

        return (
            ReasoningStep(content=f"${a} {SCRATCH_TIMES} {b}$", operation="setup"),
            ReasoningStep(content=f"$= {result}$", operation="compute"),
        )

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to number ranges."""
        if difficulty < 0.3:
            return {"min_val": 2, "max_val": 5}  # Easy times tables
        elif difficulty < 0.7:
            return {"min_val": 2, "max_val": 9}  # Full single digit
        else:
            return {"min_val": 6, "max_val": 9}  # Harder times tables

    def validate(self, problem: Problem) -> bool:
        """Validate the multiplication is correct."""
        if problem.numeric_answer is None:
            return False
        return 4 <= problem.numeric_answer <= 81


class MultiDigitMultiplicationBase(ProblemGenerator):
    """
    Base class for multi-digit multiplication generators (Stages 2-7).

    For N-digit multiplication:
    - First operand has N digits
    - Second operand is single-digit (2-9) for easier problems
    - Second operand is 2-digit (10-20) for harder problems
    - Result has more digits than inputs

    Subclasses must set:
    - _digit_count: Number of digits for first operand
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
        return [f"{self._digit_count}_digit_multiplication"]

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """Generate a multi-digit multiplication problem with pure symbolic math."""
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        min_val, max_val = get_digit_range(self._digit_count)

        # (A fresh `random.Random()` used to be created here "for consistent symbol
        # choice within this problem". Being unseeded, it also made the symbol
        # choice unreproducible; the caller's rng above serves the same purpose.)
        times_sym = spin_times(rng)

        # Scale range based on difficulty
        range_size = max_val - min_val
        if difficulty < 0.5:
            actual_max = min_val + int(range_size * (0.5 + difficulty))
            actual_min = min_val
        else:
            actual_min = min_val + int(range_size * (difficulty - 0.5))
            actual_max = max_val

        # First operand has N digits
        a = rng.randint(actual_min, actual_max)

        # Second operand: single digit for easier, 2-digit for harder
        if difficulty < 0.6:
            b = rng.randint(2, 9)  # Single digit multiplier
        else:
            b = rng.randint(10, 20)  # Two-digit multiplier

        result = a * b

        problem_data = {"a": a, "b": b, "result": result, "digits": self._digit_count, "times_sym": times_sym}
        steps = self.generate_reasoning(problem_data)

        # Format question - pure symbolic math, no pipe notation
        formatted_answer = format_answer(result)

        return Problem(
            question_template=f"{{{{COMPUTE_QUERY}}}} ${a} {times_sym} {b}$?",
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=f"{self._digit_count}_digit_multiplication",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps with pipe notation for multi-digit multiplication.

        Uses fixed SCRATCH_TIMES (×) for consistent scratchpad notation.
        """
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]
        digits = problem_data.get("digits", 2)

        # Setup step - use pipe notation for multi-digit numbers
        a_pipe = to_pipe_format(a)
        b_pipe = to_pipe_format(b) if b >= 10 else str(b)
        steps = [ReasoningStep(
            content=f"${a_pipe} {SCRATCH_TIMES} {b_pipe}$",
            operation="setup",
        )]

        # Different reasoning strategies based on multiplier size
        if b < 10:
            # Single-digit multiplier: use partial products
            steps.extend(self._single_digit_multiplier_reasoning(a, b, result, digits))
        else:
            # Two-digit multiplier: distribute
            steps.extend(self._two_digit_multiplier_reasoning(a, b, result, digits))

        # Final result - use pipe notation
        result_pipe = to_pipe_format(result)
        steps.append(ReasoningStep(
            content=f"$= {result_pipe}$",
            operation="result",
        ))

        return tuple(steps)

    def _single_digit_multiplier_reasoning(
        self, a: int, b: int, result: int, digits: int
    ) -> List[ReasoningStep]:
        """Generate reasoning for single-digit multiplier with pipe notation.

        Uses fixed SCRATCH_TIMES (×) for consistent scratchpad notation.
        """
        if digits == 2:
            # Decompose a into tens and ones
            a_tens = (a // 10) * 10
            a_ones = a % 10
            tens_product = a_tens * b
            ones_product = a_ones * b

            return [
                ReasoningStep(
                    content=f"$= ({to_pipe_format(a_tens)} + {a_ones}) {SCRATCH_TIMES} {b}$",
                    operation="decompose",
                ),
                ReasoningStep(
                    content=f"$= ({to_pipe_format(a_tens)} {SCRATCH_TIMES} {b}) + ({a_ones} {SCRATCH_TIMES} {b})$",
                    operation="distribute",
                ),
                ReasoningStep(
                    content=f"$= {to_pipe_format(tens_product)} + {to_pipe_format(ones_product)}$",
                    operation="multiply",
                ),
            ]
        else:
            # For larger numbers, show digit-by-digit multiplication with pipe notation
            steps = []
            num_digits = len(str(a))
            a_digits = [(a // (10**i)) % 10 for i in range(num_digits)]

            carry = 0
            for i in range(num_digits):  # Show all columns
                base_product = a_digits[i] * b
                product_with_carry = base_product + carry
                new_carry = product_with_carry // 10
                prod_pipe = to_pipe_format(product_with_carry) if product_with_carry >= 10 else str(product_with_carry)
                base_pipe = to_pipe_format(base_product) if base_product >= 10 else str(base_product)
                if carry > 0:
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i]} {SCRATCH_TIMES} {b} + {carry} = {prod_pipe}$",
                        operation=f"multiply_col_{i}",
                    ))
                else:
                    steps.append(ReasoningStep(
                        content=f"${a_digits[i]} {SCRATCH_TIMES} {b} = {base_pipe}$",
                        operation=f"multiply_col_{i}",
                    ))
                carry = new_carry

            return steps

    def _two_digit_multiplier_reasoning(
        self, a: int, b: int, result: int, digits: int
    ) -> List[ReasoningStep]:
        """Generate reasoning for two-digit multiplier with pipe notation.

        Uses fixed SCRATCH_TIMES (×) for consistent scratchpad notation.
        """
        a_pipe = to_pipe_format(a)
        b_tens = (b // 10) * 10
        b_ones = b % 10
        tens_product = a * b_tens
        ones_product = a * b_ones

        return [
            ReasoningStep(
                content=f"$= {a_pipe} {SCRATCH_TIMES} ({to_pipe_format(b_tens)} + {b_ones})$",
                operation="decompose",
            ),
            ReasoningStep(
                content=f"$= ({a_pipe} {SCRATCH_TIMES} {to_pipe_format(b_tens)}) + ({a_pipe} {SCRATCH_TIMES} {b_ones})$",
                operation="distribute",
            ),
            ReasoningStep(
                content=f"$= {to_pipe_format(tens_product)} + {to_pipe_format(ones_product)}$",
                operation="multiply",
            ),
        ]

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """Map difficulty to generation parameters."""
        min_val, max_val = get_digit_range(self._digit_count)
        return {"min_val": min_val, "max_val": max_val, "digits": self._digit_count}

    def validate(self, problem: Problem) -> bool:
        """Validate the multiplication result."""
        if problem.numeric_answer is None:
            return False
        min_val, _ = get_digit_range(self._digit_count)
        return problem.numeric_answer >= min_val * 2  # At minimum 2x


@GeneratorRegistry.register("multiplication_2digit")
class TwoDigitMultiplicationGenerator(MultiDigitMultiplicationBase):
    """Generator for 2-digit multiplication problems (Stage 3)."""
    _digit_count = 2
    _stage = 3  # Stage 1=format, Stage 2=1-digit, Stage 3=2-digit


@GeneratorRegistry.register("multiplication_3digit")
class ThreeDigitMultiplicationGenerator(MultiDigitMultiplicationBase):
    """Generator for 3-digit multiplication problems (Stage 4)."""
    _digit_count = 3
    _stage = 4


@GeneratorRegistry.register("multiplication_4digit")
class FourDigitMultiplicationGenerator(MultiDigitMultiplicationBase):
    """Generator for 4-digit multiplication problems (Stage 5)."""
    _digit_count = 4
    _stage = 5


@GeneratorRegistry.register("multiplication_5digit")
class FiveDigitMultiplicationGenerator(MultiDigitMultiplicationBase):
    """Generator for 5-digit multiplication problems (Stage 6)."""
    _digit_count = 5
    _stage = 6


@GeneratorRegistry.register("multiplication_6digit")
class SixDigitMultiplicationGenerator(MultiDigitMultiplicationBase):
    """Deprecated legacy generator for 6-digit multiplication problems."""
    _digit_count = 6
    _stage = -2


# Factory function for programmatic access
def generate_multiplication_problem(
    digit_count: int,
    difficulty: float = 0.5,
) -> Problem:
    """
    Generate a multiplication problem for a specific digit count.

    Args:
        digit_count: Number of digits for first operand (1-6).
        difficulty: Problem difficulty (0.0-1.0).

    Returns:
        Generated Problem instance.

    Raises:
        ValueError: If digit_count is out of range.
    """
    generators = {
        1: SingleDigitMultiplicationGenerator,
        2: TwoDigitMultiplicationGenerator,
        3: ThreeDigitMultiplicationGenerator,
        4: FourDigitMultiplicationGenerator,
        5: FiveDigitMultiplicationGenerator,
        6: SixDigitMultiplicationGenerator,
    }

    if digit_count not in generators:
        raise ValueError(f"digit_count must be 1-6, got {digit_count}")

    generator = generators[digit_count]()
    return generator.generate(difficulty=difficulty)


# Keep backward compatibility aliases
@GeneratorRegistry.register("multiplication_single_digit")
class SingleDigitMultiplicationAlias(SingleDigitMultiplicationGenerator):
    """Backward compatibility alias for multiplication_single_digit."""
    pass


@GeneratorRegistry.register("multiplication_multi_digit")
class MultiDigitMultiplicationAlias(TwoDigitMultiplicationGenerator):
    """Backward compatibility alias for multiplication_multi_digit (defaults to 2-digit)."""
    pass


MultiDigitMultiplicationGenerator = MultiDigitMultiplicationAlias
