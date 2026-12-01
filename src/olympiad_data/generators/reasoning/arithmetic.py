"""
Arithmetic reasoning strategies for problem generation.

This module provides reusable reasoning strategies extracted from the
arithmetic generators. Each strategy encapsulates the logic for generating
reasoning steps for a specific type of mathematical operation.

Strategies produce IDENTICAL output to the original inline code in
substage_basic.py - they are a pure refactor for maintainability.

Example:
    >>> from olympiad_data.generators.reasoning.arithmetic import CarryPatternStrategy
    >>> strategy = CarryPatternStrategy()
    >>> steps = strategy.generate_steps({"a": 47, "b": 38, "result": 85})
    >>> len(steps)
    3
"""

from __future__ import annotations

from typing import Any, Dict, Protocol, Tuple

from olympiad_data.core.types import ReasoningStep
from olympiad_data.core.digit_format import format_answer, to_pipe_format, get_scratch_bars
from olympiad_data.core.symbol_spin import (
    SCRATCH_TIMES,
    SCRATCH_DIV,
    SCRATCH_MOD,
    SCRATCH_MINUS,
    long_division_digit_line,
)


__all__ = [
    "ReasoningStrategy",
    "CarryPatternStrategy",
    "BorrowPatternStrategy",
    "DistributiveStrategy",
    "PlaceValueMultiplicationStrategy",
    "LongDivisionStrategy",
    "VerifyFactorizationStrategy",
    "ModulusDecomposeStrategy",
    "SimpleComputeStrategy",
]


# =============================================================================
# Protocol Definition
# =============================================================================


class ReasoningStrategy(Protocol):
    """Protocol for reasoning step generators.

    Each strategy takes problem data and produces a tuple of ReasoningStep
    objects that demonstrate the solution process.
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for the given problem data.

        Args:
            problem_data: Dictionary containing operands and result.
                          Keys depend on the specific strategy.

        Returns:
            Tuple of ReasoningStep objects forming the solution.
        """
        ...


# =============================================================================
# Helper Functions (extracted from substage_basic.py)
# =============================================================================


def _compute_carry_pattern(a: int, b: int) -> str:
    """
    Compute carry pattern for a + b.

    Returns string like "C:1|1|0" where each position (left to right,
    highest to lowest place) indicates if a carry arrives at that place.

    Examples:
        9 + 9 = 18    -> "C:1|0" (carry into tens, none into units)
        59 + 73 = 132 -> "C:1|1|0" (carry into hundreds and tens)
        11 + 11 = 22  -> "C:0|0" (no carries)
    """
    result = a + b
    max_digits = len(str(result))

    # Compute carry at each position
    carry = 0
    carry_out = []  # carry OUT of each position

    for i in range(max_digits):
        a_digit = (a // (10**i)) % 10
        b_digit = (b // (10**i)) % 10
        col_sum = a_digit + b_digit + carry
        carry = 1 if col_sum >= 10 else 0
        carry_out.append(carry)

    # Carry INTO position i = carry OUT of position i-1
    # Position 0 (units) never has carry in
    carry_into = [0] + carry_out[:-1]

    # Pad to match result digits
    while len(carry_into) < max_digits:
        carry_into.append(0)

    # Format: highest place first (left to right like the number)
    sep = "|" if get_scratch_bars() else ""
    return "C:" + sep.join(str(c) for c in reversed(carry_into))


def _compute_carry_pattern_multi(operands: list) -> str:
    """
    Compute carry pattern for sum of N operands.

    Extends _compute_carry_pattern for multi-operand addition.
    Carry values > 1 are possible (e.g., 9+9+9=27) but displayed
    as binary (0 = no carry, 1 = any carry).

    Examples:
        [53336, 466690, 20001000] -> "C:00011110"
        [14120, 141200]           -> "C:010100"
    """
    result = sum(operands)
    max_digits = len(str(result))

    carry = 0
    carry_out = []

    for i in range(max_digits):
        col_sum = sum((op // (10**i)) % 10 for op in operands) + carry
        carry = col_sum // 10
        carry_out.append(1 if carry > 0 else 0)

    # Carry INTO position i = carry OUT of position i-1
    # Position 0 (units) never has carry in
    carry_into = [0] + carry_out[:-1]

    while len(carry_into) < max_digits:
        carry_into.append(0)

    sep = "|" if get_scratch_bars() else ""
    return "C:" + sep.join(str(c) for c in reversed(carry_into))


def _compute_borrow_pattern(a: int, b: int) -> str:
    """
    Compute borrow pattern for a - b (where a >= b).

    Returns string like "B:0|1|0" where each position indicates
    if a borrow is needed at that place.

    Examples:
        32 - 15 = 17  -> "B:0|1|0" (borrow at tens because 2 < 5)
        50 - 23 = 27  -> "B:0|1|0" (borrow at tens because 0 < 3)
        45 - 12 = 33  -> "B:0|0|0" (no borrows)
    """
    max_digits = len(str(a))

    borrow = 0
    borrow_needed = []

    for i in range(max_digits):
        a_digit = (a // (10**i)) % 10
        b_digit = (b // (10**i)) % 10

        a_digit -= borrow  # Apply previous borrow

        if a_digit < b_digit:
            borrow = 1
            borrow_needed.append(1)
        else:
            borrow = 0
            borrow_needed.append(0)

    # Pad to match digits
    while len(borrow_needed) < max_digits:
        borrow_needed.append(0)

    # Format: highest place first
    sep = "|" if get_scratch_bars() else ""
    return "B:" + sep.join(str(b) for b in reversed(borrow_needed))


# =============================================================================
# Strategy Implementations
# =============================================================================


class CarryPatternStrategy:
    """Strategy for addition reasoning with carry pattern notation.

    Generates three steps:
    1. Setup: Show the addition expression
    2. Carry: Show carry pattern (e.g., "C:1|0|0")
    3. Compute: Show the result

    Required problem_data keys:
        - a: First operand (int)
        - b: Second operand (int)
        - result: Sum (int)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for addition with carry notation."""
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]

        # Format operands with pipe notation
        a_fmt = to_pipe_format(a) if a >= 10 else str(a)
        b_fmt = to_pipe_format(b) if b >= 10 else str(b)
        result_fmt = to_pipe_format(result) if result >= 10 else str(result)

        # Compute carry pattern
        carry_pattern = _compute_carry_pattern(a, b)

        return (
            ReasoningStep(content=f"${a_fmt} + {b_fmt}$", operation="setup"),
            ReasoningStep(content=carry_pattern, operation="carry"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="compute"),
        )


class BorrowPatternStrategy:
    """Strategy for subtraction reasoning with borrow pattern notation.

    Generates three steps:
    1. Setup: Show the subtraction expression
    2. Borrow: Show borrow pattern (e.g., "B:0|1|0")
    3. Compute: Show the result

    Required problem_data keys:
        - a: Minuend (int, must be >= b)
        - b: Subtrahend (int)
        - result: Difference (int)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for subtraction with borrow notation."""
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]

        # Format operands with pipe notation
        a_fmt = to_pipe_format(a) if a >= 10 else str(a)
        b_fmt = to_pipe_format(b) if b >= 10 else str(b)
        result_fmt = to_pipe_format(result) if result >= 10 else str(result)

        # Compute borrow pattern
        borrow_pattern = _compute_borrow_pattern(a, b)

        return (
            ReasoningStep(content=f"${a_fmt} {SCRATCH_MINUS} {b_fmt}$", operation="setup"),
            ReasoningStep(content=borrow_pattern, operation="borrow"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="compute"),
        )


class DistributiveStrategy:
    """Strategy for multiplication using distributive property decomposition.

    Handles various digit combinations:
    - 1-digit x 1-digit: Simple computation (2 steps)
    - 2-digit x 1-digit: Decompose first operand
    - 1-digit x 2-digit: Decompose second operand
    - 2-digit x 2-digit: Decompose first operand

    Generates steps showing:
    1. Setup: Original expression
    2. Decompose: Break into place values
    3. Distribute: Apply distributive property
    4. Partial: Compute partial products
    5. Compute: Final result

    Required problem_data keys:
        - a: First operand (int)
        - b: Second operand (int)
        - result: Product (int)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for multiplication with distributive property."""
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]

        # Format result with pipe notation if multi-digit
        result_fmt = to_pipe_format(result) if result >= 10 else str(result)

        # Single-digit * single-digit: simple computation
        if a < 10 and b < 10:
            return (
                ReasoningStep(content=f"${a} {SCRATCH_TIMES} {b}$", operation="setup"),
                ReasoningStep(content=f"$= {result}$", operation="compute"),
            )

        # 2-digit * 1-digit: use distributive property
        if a >= 10 and b < 10:
            a_tens = (a // 10) * 10
            a_ones = a % 10
            partial1 = a_tens * b
            partial2 = a_ones * b
            return (
                ReasoningStep(content=f"${a} {SCRATCH_TIMES} {b}$", operation="setup"),
                ReasoningStep(content=f"$= ({a_tens} + {a_ones}) {SCRATCH_TIMES} {b}$", operation="decompose"),
                ReasoningStep(content=f"$= {a_tens} {SCRATCH_TIMES} {b} + {a_ones} {SCRATCH_TIMES} {b}$", operation="distribute"),
                ReasoningStep(content=f"$= {partial1} + {partial2}$", operation="partial"),
                ReasoningStep(content=_compute_carry_pattern(partial1, partial2), operation="carry"),
                ReasoningStep(content=f"$= {result_fmt}$", operation="compute"),
            )

        # 1-digit * 2-digit: swap and use distributive property
        if a < 10 and b >= 10:
            b_tens = (b // 10) * 10
            b_ones = b % 10
            partial1 = a * b_tens
            partial2 = a * b_ones
            return (
                ReasoningStep(content=f"${a} {SCRATCH_TIMES} {b}$", operation="setup"),
                ReasoningStep(content=f"$= {a} {SCRATCH_TIMES} ({b_tens} + {b_ones})$", operation="decompose"),
                ReasoningStep(content=f"$= {a} {SCRATCH_TIMES} {b_tens} + {a} {SCRATCH_TIMES} {b_ones}$", operation="distribute"),
                ReasoningStep(content=f"$= {partial1} + {partial2}$", operation="partial"),
                ReasoningStep(content=_compute_carry_pattern(partial1, partial2), operation="carry"),
                ReasoningStep(content=f"$= {result_fmt}$", operation="compute"),
            )

        # 2-digit * 2-digit: decompose first operand
        a_tens = (a // 10) * 10
        a_ones = a % 10
        partial1 = a_tens * b
        partial2 = a_ones * b
        return (
            ReasoningStep(content=f"${a} {SCRATCH_TIMES} {b}$", operation="setup"),
            ReasoningStep(content=f"$= ({a_tens} + {a_ones}) {SCRATCH_TIMES} {b}$", operation="decompose"),
            ReasoningStep(content=f"$= {a_tens} {SCRATCH_TIMES} {b} + {a_ones} {SCRATCH_TIMES} {b}$", operation="distribute"),
            ReasoningStep(content=f"$= {partial1} + {partial2}$", operation="partial"),
            ReasoningStep(content=_compute_carry_pattern(partial1, partial2), operation="carry"),
            ReasoningStep(content=f"$= {result_fmt}$", operation="compute"),
        )


class PlaceValueMultiplicationStrategy:
    """Strategy for multiplication with explicit place value decomposition.

    Designed for 3+ digit multiplication (stages 2j, 2l) where we need
    to show each partial product explicitly.

    Pattern:
    1. Setup: Original expression
    2. Decompose: Break second operand into place values
    3. Distribute: Show distribution across all terms
    4-N. Explicit partial products (ones first, then tens, hundreds, etc.)
    N+1. Result: Final sum

    Example for $353 × 440$:
        $353 × 440$
        $= 353 × (400 + 40)$
        $= (353 × 400) + (353 × 40)$
        $353 × 40 = 14,120$
        $353 × 400 = 141,200$
        $= 155,320$

    Required problem_data keys:
        - a: First operand (the multiplier, kept intact)
        - b: Second operand (decomposed into place values)
        - result: Product (int)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps with explicit partial products."""
        a = problem_data["a"]
        b = problem_data["b"]
        result = problem_data["result"]

        # Format result
        result_fmt = format_answer(result)

        # Single-digit * single-digit: simple computation
        if a < 10 and b < 10:
            return (
                ReasoningStep(content=f"${a} {SCRATCH_TIMES} {b}$", operation="setup"),
                ReasoningStep(content=f"$= {result}$", operation="compute"),
            )

        # If b is single digit but a is multi-digit, decompose a instead
        if b < 10 and a >= 10:
            return self._decompose_first_operand(a, b, result, result_fmt)

        # Decompose b into place values (non-zero places only)
        place_values = []
        temp_b = b
        place = 1
        while temp_b > 0:
            digit = temp_b % 10
            if digit > 0:
                place_values.append(digit * place)
            temp_b //= 10
            place *= 10

        # If b is a power of 10 (single place value), decompose a instead
        if len(place_values) == 1:
            return self._decompose_first_operand(a, b, result, result_fmt)

        # Build decomposition string: (400 + 40 + 3) - largest to smallest
        place_values_desc = sorted(place_values, reverse=True)
        decomp_str = " + ".join(format_answer(pv) for pv in place_values_desc)

        # Build distribution string: (a × 400) + (a × 40) + (a × 3)
        a_fmt = format_answer(a)
        dist_parts = [f"({a_fmt} {SCRATCH_TIMES} {format_answer(pv)})" for pv in place_values_desc]
        dist_str = " + ".join(dist_parts)

        steps = [
            ReasoningStep(content=f"${a_fmt} {SCRATCH_TIMES} {format_answer(b)}$", operation="setup"),
            ReasoningStep(content=f"$= {a_fmt} {SCRATCH_TIMES} ({decomp_str})$", operation="decompose"),
            ReasoningStep(content=f"$= {dist_str}$", operation="distribute"),
        ]

        # Add explicit partial product steps (smallest place first for teaching)
        partial_products = []
        for pv in place_values:  # ascending order (ones, tens, hundreds...)
            partial = a * pv
            partial_products.append(partial)
            steps.append(ReasoningStep(
                content=f"${a_fmt} {SCRATCH_TIMES} {format_answer(pv)} = {format_answer(partial)}$",
                operation="partial"
            ))

        # Tally step: show all partial products as addition
        tally_str = " + ".join(format_answer(p) for p in partial_products)
        steps.append(ReasoningStep(content=f"${tally_str}$", operation="tally"))

        # Carry mask for the addition
        if len(partial_products) == 2:
            carry = _compute_carry_pattern(partial_products[0], partial_products[1])
        else:
            carry = _compute_carry_pattern_multi(partial_products)
        steps.append(ReasoningStep(content=carry, operation="carry"))

        # Final result
        steps.append(ReasoningStep(content=f"$= {result_fmt}$", operation="compute"))

        return tuple(steps)

    def _decompose_first_operand(
        self, a: int, b: int, result: int, result_fmt: str
    ) -> Tuple[ReasoningStep, ...]:
        """Decompose the first operand when second is single digit or power of 10."""
        # Decompose a into place values
        place_values = []
        temp_a = a
        place = 1
        while temp_a > 0:
            digit = temp_a % 10
            if digit > 0:
                place_values.append(digit * place)
            temp_a //= 10
            place *= 10

        # Build decomposition string: (2000 + 600 + 60 + 4) - largest to smallest
        place_values_desc = sorted(place_values, reverse=True)
        decomp_str = " + ".join(format_answer(pv) for pv in place_values_desc)

        # Build distribution string: (2000 × b) + (600 × b) + ...
        b_fmt = format_answer(b)
        dist_parts = [f"({format_answer(pv)} {SCRATCH_TIMES} {b_fmt})" for pv in place_values_desc]
        dist_str = " + ".join(dist_parts)

        steps = [
            ReasoningStep(content=f"${format_answer(a)} {SCRATCH_TIMES} {b_fmt}$", operation="setup"),
            ReasoningStep(content=f"$= ({decomp_str}) {SCRATCH_TIMES} {b_fmt}$", operation="decompose"),
            ReasoningStep(content=f"$= {dist_str}$", operation="distribute"),
        ]

        # Add explicit partial product steps (smallest place first)
        partial_products = []
        for pv in place_values:  # ascending order
            partial = pv * b
            partial_products.append(partial)
            steps.append(ReasoningStep(
                content=f"${format_answer(pv)} {SCRATCH_TIMES} {b_fmt} = {format_answer(partial)}$",
                operation="partial"
            ))

        # Tally + carry mask (only when 2+ partial products)
        if len(partial_products) >= 2:
            tally_str = " + ".join(format_answer(p) for p in partial_products)
            steps.append(ReasoningStep(content=f"${tally_str}$", operation="tally"))

            if len(partial_products) == 2:
                carry = _compute_carry_pattern(partial_products[0], partial_products[1])
            else:
                carry = _compute_carry_pattern_multi(partial_products)
            steps.append(ReasoningStep(content=carry, operation="carry"))

        # Final result
        steps.append(ReasoningStep(content=f"$= {result_fmt}$", operation="compute"))

        return tuple(steps)


class LongDivisionStrategy:
    """Strategy for long division with step-by-step computation.

    Generates detailed long division steps showing:
    1. Setup: Original division expression
    2-N. Division steps: For each quotient digit
    N+1. Result: Final answer

    Format for each division step:
        $current / divisor = digit$, $divisor * digit = product$, $current - product = remainder$

    Required problem_data keys:
        - dividend: The number being divided (int)
        - divisor: The number to divide by (int)
        - quotient: The expected result (int, must be integer division)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate long division scratchpad steps."""
        dividend = problem_data["dividend"]
        divisor = problem_data["divisor"]
        quotient = problem_data["quotient"]

        steps = []

        # Step 1: Setup
        dividend_fmt = format_answer(dividend)
        divisor_fmt = format_answer(divisor)
        quotient_fmt = format_answer(quotient)

        steps.append(ReasoningStep(
            content=f"${dividend_fmt} {SCRATCH_DIV} {divisor_fmt}$",
            operation="setup"
        ))

        # Long division algorithm
        dividend_str = str(dividend)
        current = 0
        remaining_digits = list(dividend_str)

        while remaining_digits:
            # Bring down digits until current >= divisor
            while current < divisor and remaining_digits:
                current = current * 10 + int(remaining_digits.pop(0))

            if current < divisor:
                # Remaining current is less than divisor, we're done
                break

            # Find the quotient digit
            q_digit = current // divisor
            product = divisor * q_digit
            remainder = current - product

            # Format the step
            current_fmt = format_answer(current)
            product_fmt = format_answer(product)
            remainder_fmt = format_answer(remainder)

            step_content = long_division_digit_line(current_fmt, divisor_fmt, q_digit, product_fmt, remainder_fmt)
            steps.append(ReasoningStep(content=step_content, operation="divide"))

            # Set up for next iteration
            current = remainder

        # Final step: result
        steps.append(ReasoningStep(content=f"$= {quotient_fmt}$", operation="result"))

        return tuple(steps)


class VerifyFactorizationStrategy:
    """Strategy for division verification showing divisor * quotient = dividend.

    Generates three steps:
    1. Setup: Show the division expression
    2. Factor: Show the multiplication fact (divisor * quotient = dividend)
    3. Result: Show the quotient

    This is the simple 3-step format used for basic division (e.g., stage 2d).

    Required problem_data keys:
        - dividend: The number being divided (int)
        - divisor: The number to divide by (int)
        - quotient: The expected result (int)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for division with factorization verification."""
        dividend = problem_data["dividend"]
        divisor = problem_data["divisor"]
        quotient = problem_data["quotient"]

        # Use pipe format for multi-digit numbers in reasoning
        dividend_fmt = to_pipe_format(dividend) if dividend >= 10 else str(dividend)
        quotient_fmt = to_pipe_format(quotient) if quotient >= 10 else str(quotient)
        divisor_fmt = str(divisor)

        return (
            ReasoningStep(
                content=f"${dividend_fmt} {SCRATCH_DIV} {divisor_fmt}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"${divisor_fmt} {SCRATCH_TIMES} {quotient_fmt} = {dividend_fmt}$",
                operation="factor",
            ),
            ReasoningStep(content=f"$= {quotient_fmt}$", operation="result"),
        )


class ModulusDecomposeStrategy:
    """Strategy for modulus operations showing decomposition.

    Generates three steps:
    1. Setup: Show the modulus expression
    2. Decompose: Show dividend = divisor * quotient + remainder
    3. Result: Show the remainder

    Required problem_data keys:
        - dividend: The number being divided (int)
        - divisor: The modulus (int)
        - result: The remainder (int)
        - quotient: The integer quotient (int)
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate reasoning steps for modulus with decomposition."""
        dividend = problem_data["dividend"]
        divisor = problem_data["divisor"]
        result = problem_data["result"]
        quotient = problem_data["quotient"]

        # Use pipe format for multi-digit numbers in reasoning
        dividend_fmt = to_pipe_format(dividend) if dividend >= 10 else str(dividend)

        return (
            ReasoningStep(
                content=f"${dividend_fmt} {SCRATCH_MOD} {divisor}$",
                operation="setup",
            ),
            ReasoningStep(
                content=f"${dividend_fmt} = {divisor} {SCRATCH_TIMES} {quotient} + {result}$",
                operation="decompose",
            ),
            ReasoningStep(content=f"$= {result}$", operation="result"),
        )


class SimpleComputeStrategy:
    """Strategy for simple operations (comparison, basic arithmetic).

    Generates two steps:
    1. Setup/Compare: Show the expression
    2. Result: Show the answer

    This is used for operations that don't need intermediate reasoning
    steps, such as comparisons or very simple arithmetic.

    Required problem_data keys:
        - expression: The mathematical expression (str)
        - result: The result value (int or str)
        - operation: The operation type (str, e.g., "compare", "setup")
    """

    def generate_steps(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        """Generate simple two-step reasoning."""
        expression = problem_data["expression"]
        result = problem_data["result"]
        operation = problem_data.get("operation", "setup")

        return (
            ReasoningStep(content=f"${expression}$", operation=operation),
            ReasoningStep(content=f"$= {result}$", operation="result"),
        )


# =============================================================================
# Exported helper functions (for backward compatibility)
# =============================================================================

# Export the helper functions for use in generators that need
# direct access (e.g., for custom step construction)
compute_carry_pattern = _compute_carry_pattern
compute_carry_pattern_multi = _compute_carry_pattern_multi
compute_borrow_pattern = _compute_borrow_pattern
