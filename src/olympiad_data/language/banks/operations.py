"""
Mathematical operation phrase banks.

Provides varied ways to describe arithmetic and algebraic operations.
"""

from typing import List, Dict

__all__ = [
    "ADD",
    "SUBTRACT",
    "MULTIPLY",
    "DIVIDE",
    "EQUALS",
    "SQUARE",
    "CUBE",
    "POWER",
    "ROOT",
    "NEGATE",
    "OPERATION_BANKS",
]

# Addition operation phrases
ADD: List[str] = [
    "Add",
    "Plus",
    "Sum",
    "Combine",
    "Put together",
    "Total",
    "Increase by",
    "Added to",
    "Together with",
    "Join",
]

# Subtraction operation phrases
SUBTRACT: List[str] = [
    "Subtract",
    "Minus",
    "Take away",
    "Remove",
    "Deduct",
    "Decrease by",
    "Less",
    "Difference of",
    "Reduced by",
    "Take from",
]

# Multiplication operation phrases
MULTIPLY: List[str] = [
    "Multiply",
    "Times",
    "Product of",
    "Multiplied by",
    "Groups of",
    "Scaled by",
    "Repeated addition of",
    "Sets of",
    "Each group has",
    "By a factor of",
]

# Division operation phrases
DIVIDE: List[str] = [
    "Divide",
    "Split",
    "Quotient of",
    "Divided by",
    "Share equally",
    "Distribute among",
    "Split into",
    "Partition into",
    "Separated into",
    "Ratio of",
]

# Equality phrases
EQUALS: List[str] = [
    "equals",
    "is equal to",
    "gives",
    "results in",
    "yields",
    "produces",
    "is",
    "becomes",
    "evaluates to",
    "simplifies to",
]

# Squaring operation phrases
SQUARE: List[str] = [
    "Square",
    "Squared",
    "The square of",
    "Raised to the second power",
    "Multiplied by itself",
    "To the power of two",
    "The second power of",
    "Self-multiplied",
    "Doubled factor of",
    "Quadratic in",
]

# Cubing operation phrases
CUBE: List[str] = [
    "Cube",
    "Cubed",
    "The cube of",
    "Raised to the third power",
    "To the power of three",
    "The third power of",
    "Triple product of",
    "Three times multiplied",
    "Cubic in",
    "Tripled factor of",
]

# General power operation phrases
POWER: List[str] = [
    "Raised to the power of",
    "To the power of",
    "Exponentiated by",
    "The power",
    "To the",
    "Raised to",
    "The exponent",
    "Powered by",
    "Elevated to",
    "Taken to the power",
]

# Root operation phrases
ROOT: List[str] = [
    "Square root of",
    "Root of",
    "The radical of",
    "nth root of",
    "Cube root of",
    "Fourth root of",
    "The root",
    "Radical expression for",
    "Principal root of",
    "Extract the root of",
]

# Negation operation phrases
NEGATE: List[str] = [
    "Negate",
    "The negative of",
    "Opposite of",
    "Additive inverse of",
    "Flip the sign of",
    "Reverse sign of",
    "Minus",
    "Change sign of",
    "The negation of",
    "Inverse of",
]

# Combined dictionary for easy access
OPERATION_BANKS: Dict[str, List[str]] = {
    "ADD": ADD,
    "SUBTRACT": SUBTRACT,
    "MULTIPLY": MULTIPLY,
    "DIVIDE": DIVIDE,
    "EQUALS": EQUALS,
    "SQUARE": SQUARE,
    "CUBE": CUBE,
    "POWER": POWER,
    "ROOT": ROOT,
    "NEGATE": NEGATE,
}
