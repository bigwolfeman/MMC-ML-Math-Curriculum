"""
Digit formatting utilities for the Olympiad-AI curriculum.

This module provides functions to format integers in various representations
designed to help the model learn numerical structure:

1. **Pipe Format**: Digits separated by pipes (e.g., `1|0|0|0`)
   - Helps the model see individual digit positions explicitly
   - Reinforces place value understanding

2. **Comma Format**: US-style thousands separators (e.g., `1,000`)
   - Standard human-readable format
   - Common in competition math problems

3. **Dual Format**: Both representations together (e.g., `1000 (1|0|0|0)`)
   - Used in questions to provide multiple views of the same number
   - Reduces ambiguity during training

4. **Answer Format**: Full answer wrapper with both formats
   - Standard format: `<A>{pipe_format}\\n{comma_format}</A>`
   - Consistent structure for answer extraction

Example:
    >>> from olympiad_data.core.digit_format import (
    ...     to_pipe_format,
    ...     to_comma_format,
    ...     format_answer,
    ...     format_number_dual,
    ...     format_expression_dual,
    ... )
    >>> to_pipe_format(1000)
    '1|0|0|0'
    >>> to_comma_format(1000000)
    '1,000,000'
    >>> format_answer(1000)
    '<A>1|0|0|0\\n1,000</A>'
    >>> format_number_dual(150)
    '150 (1|5|0)'
    >>> format_expression_dual("150 + 50")
    '150 + 50 (1|5|0 + 5|0)'
"""

from __future__ import annotations

import re
from typing import List, Tuple

__all__ = [
    "to_pipe_format",
    "to_comma_format",
    "format_answer",
    "format_number_dual",
    "format_expression_dual",
    "format_latex_dual",
    "count_digits",
    "get_digit_range",
    "set_scratch_bars",
    "get_scratch_bars",
]

# Global flag for scratch bar notation (off by default, --scratch-bars enables)
_USE_BARS = False


def set_scratch_bars(enabled: bool) -> None:
    """Enable or disable pipe/bar notation in scratch pads.

    When disabled (default), to_pipe_format() returns plain numbers.
    When enabled (--scratch-bars flag), returns pipe-separated digits like '1|2|3'.

    Args:
        enabled: True to use bar notation, False for plain numbers.
    """
    global _USE_BARS
    _USE_BARS = enabled


def get_scratch_bars() -> bool:
    """Check if scratch bar notation is enabled.

    Returns:
        True if bar notation is enabled, False otherwise.
    """
    return _USE_BARS


def to_pipe_format(n: int) -> str:
    """Convert an integer to pipe-separated digit format.

    Each digit is separated by a pipe character, making individual
    digits explicit for the model. This helps with place value
    understanding and digit-level manipulation.

    Note: When scratch bars are disabled (default), this returns
    the plain number as a string. Use set_scratch_bars(True) or
    the --scratch-bars CLI flag to enable pipe notation.

    Args:
        n: The integer to convert. Can be positive, negative, or zero.

    Returns:
        A string with digits separated by pipes (if enabled).
        - Positive numbers: digits separated by pipes
        - Negative numbers: minus sign followed by pipe-separated digits
        - Zero: just '0'
        When disabled, returns str(n).

    Examples:
        >>> to_pipe_format(1000)
        '1|0|0|0'
        >>> to_pipe_format(50)
        '5|0'
        >>> to_pipe_format(7)
        '7'
        >>> to_pipe_format(-50)
        '-5|0'
        >>> to_pipe_format(0)
        '0'
        >>> to_pipe_format(-1234)
        '-1|2|3|4'
    """
    # When bars disabled, just return plain number
    if not _USE_BARS:
        return str(n)

    if n == 0:
        return "0"

    is_negative = n < 0
    abs_n = abs(n)

    # Convert to string and split into individual digits
    digits = list(str(abs_n))
    pipe_separated = "|".join(digits)

    if is_negative:
        return f"-{pipe_separated}"
    return pipe_separated


def to_comma_format(n: int) -> str:
    """Convert an integer to comma-separated thousands format.

    Uses US convention with commas separating every 3 digits from
    the right. This is the standard human-readable format used in
    competition mathematics.

    Args:
        n: The integer to convert. Can be positive, negative, or zero.

    Returns:
        A string with commas separating thousands.
        - Numbers < 1000: no commas
        - Numbers >= 1000: commas every 3 digits from right
        - Negative numbers: minus sign preserved

    Examples:
        >>> to_comma_format(1000)
        '1,000'
        >>> to_comma_format(1000000)
        '1,000,000'
        >>> to_comma_format(50)
        '50'
        >>> to_comma_format(7)
        '7'
        >>> to_comma_format(-50)
        '-50'
        >>> to_comma_format(0)
        '0'
        >>> to_comma_format(-1234567)
        '-1,234,567'
        >>> to_comma_format(999)
        '999'
        >>> to_comma_format(1001)
        '1,001'
    """
    # Python's format function handles this elegantly
    return f"{n:,}"


def format_answer(n: int) -> str:
    """Format an integer answer as a simple string.

    Returns the raw number as a string, suitable for the Problem.answer field.
    Uses comma formatting for numbers >= 1000 for readability.

    Note: The ProblemFormatter already wraps answers in <|A|>...<|/A|> tokens,
    so this function should NOT add any wrapper tags.

    Args:
        n: The integer answer to format.

    Returns:
        The number as a string, with comma separators for large numbers.

    Examples:
        >>> format_answer(1000)
        '1,000'
        >>> format_answer(50)
        '50'
        >>> format_answer(7)
        '7'
        >>> format_answer(-1234)
        '-1,234'
        >>> format_answer(0)
        '0'
    """
    return to_comma_format(n)


def format_number_dual(n: int) -> str:
    """Create dual representation for a number in questions.

    For multi-digit numbers (>= 10 or <= -10), shows both the
    normal representation and the pipe-separated format in
    parentheses. Single-digit numbers (including -9 to 9) are
    shown without the parenthetical addition.

    Args:
        n: The integer to format.

    Returns:
        - For |n| >= 10: `{n} ({pipe_format})`
        - For |n| < 10: just the number as a string

    Examples:
        >>> format_number_dual(150)
        '150 (1|5|0)'
        >>> format_number_dual(1000)
        '1000 (1|0|0|0)'
        >>> format_number_dual(7)
        '7'
        >>> format_number_dual(-50)
        '-50 (-5|0)'
        >>> format_number_dual(0)
        '0'
        >>> format_number_dual(9)
        '9'
        >>> format_number_dual(-9)
        '-9'
        >>> format_number_dual(10)
        '10 (1|0)'
        >>> format_number_dual(-10)
        '-10 (-1|0)'
    """
    if -10 < n < 10:
        # Single digit numbers don't need dual format
        return str(n)

    pipe = to_pipe_format(n)
    return f"{n} ({pipe})"


def _extract_numbers_and_tokens(expr: str) -> List[Tuple[str, bool]]:
    """Extract numbers and operators from an expression.

    Parses the expression into a list of tokens, marking each as
    either a number (to be formatted) or an operator (to be kept as-is).

    Args:
        expr: Mathematical expression string.

    Returns:
        List of (token, is_number) tuples.

    Examples:
        >>> _extract_numbers_and_tokens("150 + 50")
        [('150', True), (' + ', False), ('50', True)]
        >>> _extract_numbers_and_tokens("-50 * 3")
        [('-50', True), (' * ', False), ('3', True)]
    """
    tokens: List[Tuple[str, bool]] = []

    # Pattern to match integers (including negative)
    # We need to be careful with minus signs - they could be operators or signs
    pattern = r'(-?\d+)|([^\d-]+)|(-(?!\d))'

    for match in re.finditer(pattern, expr):
        if match.group(1):  # Number (possibly negative)
            tokens.append((match.group(1), True))
        elif match.group(2):  # Non-number (operator, whitespace)
            tokens.append((match.group(2), False))
        elif match.group(3):  # Standalone minus (operator)
            tokens.append((match.group(3), False))

    return tokens


def format_expression_dual(expr: str) -> str:
    """Format a full expression with dual representation.

    Takes a mathematical expression and adds pipe-separated format
    in parentheses after the expression for all multi-digit numbers.

    Supported operators: +, -, *, /, =

    The function:
    1. Parses the expression to identify numbers and operators
    2. Builds a parenthetical suffix with pipe-formatted numbers
    3. Only adds the parenthetical if there are multi-digit numbers

    Args:
        expr: A mathematical expression string containing integers
              and operators (+, -, *, /, =).

    Returns:
        The expression followed by its pipe-format version in parentheses.
        If all numbers are single-digit, returns the original expression.

    Examples:
        >>> format_expression_dual("150 + 50")
        '150 + 50 (1|5|0 + 5|0)'
        >>> format_expression_dual("1000 - 500")
        '1000 - 500 (1|0|0|0 - 5|0|0)'
        >>> format_expression_dual("3 + 5")
        '3 + 5'
        >>> format_expression_dual("100 * 2 = 200")
        '100 * 2 = 200 (1|0|0 * 2 = 2|0|0)'
        >>> format_expression_dual("-50 + 30")
        '-50 + 30 (-5|0 + 3|0)'
        >>> format_expression_dual("7")
        '7'
        >>> format_expression_dual("1234")
        '1234 (1|2|3|4)'
    """
    tokens = _extract_numbers_and_tokens(expr)

    if not tokens:
        return expr

    # Check if there are any multi-digit numbers
    has_multidigit = False
    for token, is_number in tokens:
        if is_number:
            n = int(token)
            if n >= 10 or n <= -10:
                has_multidigit = True
                break

    # If no multi-digit numbers, return original expression
    if not has_multidigit:
        return expr

    # Build the pipe-format version
    pipe_parts: List[str] = []
    for token, is_number in tokens:
        if is_number:
            n = int(token)
            pipe_parts.append(to_pipe_format(n))
        else:
            pipe_parts.append(token)

    pipe_expr = "".join(pipe_parts)

    return f"{expr} ({pipe_expr})"


def format_latex_dual(
    a: int,
    op: str,
    b: int,
    threshold: int = 10,
) -> str:
    """Format a binary expression in LaTeX with optional dual format.

    Like format_expression_dual but wraps the expression in LaTeX delimiters.
    The pipe-separated format appears outside the LaTeX delimiters.

    Args:
        a: First operand.
        op: LaTeX operation symbol (e.g., "+", "-", "\\times", "\\div").
        b: Second operand.
        threshold: Numbers >= this value get dual format.

    Returns:
        LaTeX-formatted expression string with $ delimiters.

    Examples:
        >>> format_latex_dual(47, "+", 38)
        '$47 + 38$ (4|7 + 3|8)'
        >>> format_latex_dual(5, "+", 3)
        '$5 + 3$'
        >>> format_latex_dual(47, "\\\\times", 5)
        '$47 \\\\times 5$ (4|7 * 5)'
    """
    latex_expr = f"${a} {op} {b}$"

    # Check if either number needs dual format
    needs_dual = abs(a) >= threshold or abs(b) >= threshold

    if not needs_dual:
        return latex_expr

    # Format with pipes (use simpler op for pipe format)
    op_simple = op.replace("\\times", "*").replace("\\div", "/")
    a_pipe = to_pipe_format(a)
    b_pipe = to_pipe_format(b)

    return f"{latex_expr} ({a_pipe} {op_simple} {b_pipe})"


def count_digits(n: int) -> int:
    """Count the number of digits in an integer.

    Args:
        n: The integer to count digits for.

    Returns:
        Number of digits.

    Examples:
        >>> count_digits(0)
        1
        >>> count_digits(5)
        1
        >>> count_digits(47)
        2
        >>> count_digits(123)
        3
        >>> count_digits(-123)
        3
    """
    if n == 0:
        return 1
    return len(str(abs(n)))


def get_digit_range(digit_count: int) -> Tuple[int, int]:
    """Get the min and max values for a given digit count.

    Args:
        digit_count: Number of digits (1-9).

    Returns:
        Tuple of (min_value, max_value) for that digit count.

    Examples:
        >>> get_digit_range(1)
        (0, 9)
        >>> get_digit_range(2)
        (10, 99)
        >>> get_digit_range(3)
        (100, 999)
        >>> get_digit_range(6)
        (100000, 999999)
    """
    if digit_count < 1:
        raise ValueError(f"digit_count must be >= 1, got {digit_count}")

    if digit_count == 1:
        return (0, 9)

    min_val = 10 ** (digit_count - 1)
    max_val = (10 ** digit_count) - 1
    return (min_val, max_val)


# =============================================================================
# Unit Tests
# =============================================================================

if __name__ == "__main__":
    import sys

    def run_tests() -> bool:
        """Run all unit tests for the digit formatting module."""
        passed = 0
        failed = 0

        def assert_eq(actual: object, expected: object, test_name: str) -> None:
            nonlocal passed, failed
            if actual == expected:
                print(f"  [PASS] {test_name}")
                passed += 1
            else:
                print(f"  [FAIL] {test_name}")
                print(f"         Expected: {expected!r}")
                print(f"         Actual:   {actual!r}")
                failed += 1

        # =====================================================================
        # Tests for to_pipe_format
        # =====================================================================
        print("\nTesting to_pipe_format:")

        # Basic positive numbers
        assert_eq(to_pipe_format(1000), "1|0|0|0", "1000 -> 1|0|0|0")
        assert_eq(to_pipe_format(50), "5|0", "50 -> 5|0")
        assert_eq(to_pipe_format(7), "7", "7 -> 7")
        assert_eq(to_pipe_format(1234567), "1|2|3|4|5|6|7", "1234567 -> 1|2|3|4|5|6|7")

        # Zero
        assert_eq(to_pipe_format(0), "0", "0 -> 0")

        # Negative numbers
        assert_eq(to_pipe_format(-50), "-5|0", "-50 -> -5|0")
        assert_eq(to_pipe_format(-7), "-7", "-7 -> -7")
        assert_eq(to_pipe_format(-1234), "-1|2|3|4", "-1234 -> -1|2|3|4")

        # Edge cases
        assert_eq(to_pipe_format(10), "1|0", "10 -> 1|0")
        assert_eq(to_pipe_format(100), "1|0|0", "100 -> 1|0|0")
        assert_eq(to_pipe_format(999), "9|9|9", "999 -> 9|9|9")

        # =====================================================================
        # Tests for to_comma_format
        # =====================================================================
        print("\nTesting to_comma_format:")

        # Basic positive numbers
        assert_eq(to_comma_format(1000), "1,000", "1000 -> 1,000")
        assert_eq(to_comma_format(1000000), "1,000,000", "1000000 -> 1,000,000")
        assert_eq(to_comma_format(50), "50", "50 -> 50")
        assert_eq(to_comma_format(7), "7", "7 -> 7")

        # Zero
        assert_eq(to_comma_format(0), "0", "0 -> 0")

        # Negative numbers
        assert_eq(to_comma_format(-50), "-50", "-50 -> -50")
        assert_eq(to_comma_format(-1234567), "-1,234,567", "-1234567 -> -1,234,567")

        # Edge cases around comma boundaries
        assert_eq(to_comma_format(999), "999", "999 -> 999 (no comma)")
        assert_eq(to_comma_format(1001), "1,001", "1001 -> 1,001")
        assert_eq(to_comma_format(9999), "9,999", "9999 -> 9,999")
        assert_eq(to_comma_format(10000), "10,000", "10000 -> 10,000")
        assert_eq(to_comma_format(123456789), "123,456,789", "123456789 -> 123,456,789")

        # =====================================================================
        # Tests for format_answer
        # =====================================================================
        print("\nTesting format_answer:")

        # Basic cases
        assert_eq(format_answer(1000), "<A>1|0|0|0\n1,000</A>", "format_answer(1000)")
        assert_eq(format_answer(50), "<A>5|0\n50</A>", "format_answer(50)")
        assert_eq(format_answer(7), "<A>7\n7</A>", "format_answer(7)")

        # Zero
        assert_eq(format_answer(0), "<A>0\n0</A>", "format_answer(0)")

        # Negative numbers
        assert_eq(format_answer(-1234), "<A>-1|2|3|4\n-1,234</A>", "format_answer(-1234)")
        assert_eq(format_answer(-7), "<A>-7\n-7</A>", "format_answer(-7)")

        # Large numbers
        assert_eq(
            format_answer(1000000),
            "<A>1|0|0|0|0|0|0\n1,000,000</A>",
            "format_answer(1000000)"
        )

        # =====================================================================
        # Tests for format_number_dual
        # =====================================================================
        print("\nTesting format_number_dual:")

        # Multi-digit numbers (should have parenthetical)
        assert_eq(format_number_dual(150), "150 (1|5|0)", "150 -> 150 (1|5|0)")
        assert_eq(format_number_dual(1000), "1000 (1|0|0|0)", "1000 -> 1000 (1|0|0|0)")
        assert_eq(format_number_dual(10), "10 (1|0)", "10 -> 10 (1|0)")

        # Single-digit numbers (no parenthetical)
        assert_eq(format_number_dual(7), "7", "7 -> 7")
        assert_eq(format_number_dual(0), "0", "0 -> 0")
        assert_eq(format_number_dual(9), "9", "9 -> 9")

        # Negative numbers
        assert_eq(format_number_dual(-50), "-50 (-5|0)", "-50 -> -50 (-5|0)")
        assert_eq(format_number_dual(-9), "-9", "-9 -> -9")
        assert_eq(format_number_dual(-10), "-10 (-1|0)", "-10 -> -10 (-1|0)")

        # =====================================================================
        # Tests for format_expression_dual
        # =====================================================================
        print("\nTesting format_expression_dual:")

        # Basic expressions with multi-digit numbers
        assert_eq(
            format_expression_dual("150 + 50"),
            "150 + 50 (1|5|0 + 5|0)",
            "150 + 50"
        )
        assert_eq(
            format_expression_dual("1000 - 500"),
            "1000 - 500 (1|0|0|0 - 5|0|0)",
            "1000 - 500"
        )
        assert_eq(
            format_expression_dual("100 * 2 = 200"),
            "100 * 2 = 200 (1|0|0 * 2 = 2|0|0)",
            "100 * 2 = 200"
        )

        # Single-digit only expressions (no parenthetical)
        assert_eq(format_expression_dual("3 + 5"), "3 + 5", "3 + 5 (all single-digit)")
        assert_eq(format_expression_dual("7"), "7", "7 alone")

        # Mixed single and multi-digit
        assert_eq(
            format_expression_dual("100 + 5"),
            "100 + 5 (1|0|0 + 5)",
            "100 + 5 (mixed)"
        )

        # Negative numbers in expressions
        assert_eq(
            format_expression_dual("-50 + 30"),
            "-50 + 30 (-5|0 + 3|0)",
            "-50 + 30"
        )

        # Single multi-digit number
        assert_eq(
            format_expression_dual("1234"),
            "1234 (1|2|3|4)",
            "1234 alone"
        )

        # Division
        assert_eq(
            format_expression_dual("100 / 25"),
            "100 / 25 (1|0|0 / 2|5)",
            "100 / 25"
        )

        # Complex expression
        assert_eq(
            format_expression_dual("1000 + 234 - 56"),
            "1000 + 234 - 56 (1|0|0|0 + 2|3|4 - 5|6)",
            "1000 + 234 - 56"
        )

        # =====================================================================
        # Edge case tests
        # =====================================================================
        print("\nTesting edge cases:")

        # Very large numbers
        assert_eq(
            to_pipe_format(999999999),
            "9|9|9|9|9|9|9|9|9",
            "999999999 pipe format"
        )
        assert_eq(
            to_comma_format(999999999),
            "999,999,999",
            "999999999 comma format"
        )

        # Boundary at 10
        assert_eq(format_number_dual(9), "9", "9 (boundary)")
        assert_eq(format_number_dual(10), "10 (1|0)", "10 (boundary)")
        assert_eq(format_number_dual(-9), "-9", "-9 (boundary)")
        assert_eq(format_number_dual(-10), "-10 (-1|0)", "-10 (boundary)")

        # Expression with equals sign
        assert_eq(
            format_expression_dual("50 + 50 = 100"),
            "50 + 50 = 100 (5|0 + 5|0 = 1|0|0)",
            "50 + 50 = 100"
        )

        # =====================================================================
        # Summary
        # =====================================================================
        print(f"\n{'='*60}")
        print(f"Tests passed: {passed}")
        print(f"Tests failed: {failed}")
        print(f"{'='*60}")

        return failed == 0

    success = run_tests()
    sys.exit(0 if success else 1)
