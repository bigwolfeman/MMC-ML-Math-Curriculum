import re
from typing import Tuple, Optional

def extract_operands(question_template: str) -> Tuple[int, int]:
    """Extract numeric operands from a question template.

    Handles formats like:
    - "What is $47 + 38$?"
    - "{{COMPUTE_QUERY}} $123 × 45$?"
    - "What is $-15 + 23$?"
    """
    # Find the math expression (between $ signs)
    match = re.search(r'\$([^$]+)\$', question_template)
    if not match:
        raise ValueError(f"No math expression found in: {question_template}")

    expr = match.group(1)

    # Extract numbers (including negatives)
    numbers = re.findall(r'-?\d+', expr)
    if len(numbers) < 2:
        raise ValueError(f"Expected 2 operands, found {len(numbers)} in: {expr}")

    return int(numbers[0]), int(numbers[1])

def extract_shape(question_template: str) -> Tuple[int, int]:
    """Extract operand digit counts from a question template.

    Returns (a_digits, b_digits) tuple.
    """
    a, b = extract_operands(question_template)
    a_digits = len(str(abs(a)))
    b_digits = len(str(abs(b)))
    return a_digits, b_digits

def count_digits(n: int) -> int:
    """Count digits in a number."""
    return len(str(abs(n)))
