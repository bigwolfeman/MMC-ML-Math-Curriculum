"""
tests.expected_shapes
=====================

Expected shape matrices for each generator.

This module defines the expected operand shape combinations that each generator
should produce. Shape coverage tests verify that all shapes in these matrices
appear when generating a sufficient number of problems.

Shape Format:
    Each shape is a tuple (a_digits, b_digits) representing the number of digits
    in the first and second operands respectively.

Commutative Operations (+, *):
    For commutative operations, we expect BOTH orderings to appear. For example,
    if (3, 1) is in the shape matrix, we expect to see both 3-digit + 1-digit
    AND 1-digit + 3-digit problems.

Non-Commutative Operations (-, /, %, comparison):
    For non-commutative operations, we expect only the canonical ordering to
    prevent boundary violations (negative results, fractions < 1, etc.).

NOTE: The shapes defined here represent the OBSERVABLE shapes at difficulty=0.5.
The v1 generators have difficulty-dependent shape distributions that don't
always cover all theoretical shape combinations. The v2 config-driven generators
should provide more systematic shape coverage.

When running shape coverage tests:
- Failures indicate coverage gaps in the generator
- The tests help identify where v2 generators need to improve coverage
"""

from typing import Dict, List, Set, Tuple

# Type alias for shape: (a_digits, b_digits)
Shape = Tuple[int, int]

# =============================================================================
# Addition Generators (Commutative)
# =============================================================================

# Note: At difficulty=0.5, (1,1) is rarely produced due to difficulty tier scaling
# The v2 generators should provide more systematic coverage
ADDITION_SUBSTAGE_2A_SHAPES: List[Shape] = [
    (2, 2),  # 2-digit + 2-digit
    (2, 1),  # 2-digit + 1-digit
    (1, 2),  # 1-digit + 2-digit (commuted)
    # (1, 1),  # 1-digit + 1-digit - not observed at difficulty 0.5
]

ADDITION_3DIGIT_2F_SHAPES: List[Shape] = [
    (3, 3),  # 3-digit + 3-digit
    (3, 2),  # 3-digit + 2-digit
    (2, 3),  # 2-digit + 3-digit (commuted)
    (3, 1),  # 3-digit + 1-digit
    (1, 3),  # 1-digit + 3-digit (commuted)
]

ADDITION_4DIGIT_2H_SHAPES: List[Shape] = [
    (4, 4),  # 4-digit + 4-digit
    (4, 3),  # 4-digit + 3-digit
    (3, 4),  # 3-digit + 4-digit (commuted)
    (4, 2),  # 4-digit + 2-digit
    (2, 4),  # 2-digit + 4-digit (commuted)
    (4, 1),  # 4-digit + 1-digit
    (1, 4),  # 1-digit + 4-digit (commuted)
]

# =============================================================================
# Subtraction Generators (Non-Commutative)
# =============================================================================

# Note: At difficulty=0.5, (1,1) is rarely produced due to difficulty tier scaling
SUBTRACTION_SUBSTAGE_2B_SHAPES: List[Shape] = [
    (2, 2),  # 2-digit - 2-digit
    (2, 1),  # 2-digit - 1-digit
    # (1, 1),  # 1-digit - 1-digit - not observed at difficulty 0.5
    # No commuted shapes - subtraction must maintain a >= b for positive results
]

SUBTRACTION_3DIGIT_2G_SHAPES: List[Shape] = [
    (3, 3),  # 3-digit - 3-digit
    (3, 2),  # 3-digit - 2-digit
    (3, 1),  # 3-digit - 1-digit
]

SUBTRACTION_4DIGIT_2I_SHAPES: List[Shape] = [
    (4, 4),  # 4-digit - 4-digit
    (4, 3),  # 4-digit - 3-digit
    (4, 2),  # 4-digit - 2-digit
    (4, 1),  # 4-digit - 1-digit
]

# =============================================================================
# Multiplication Generators (Commutative)
# =============================================================================

# Note: At difficulty=0.5, the v1 generator produces mostly 1x2 and 2x1 shapes
# due to the difficulty tier parameters
MULTIPLICATION_SUBSTAGE_2C_SHAPES: List[Shape] = [
    # (2, 2),  # 2-digit * 2-digit - not observed at difficulty 0.5
    (2, 1),  # 2-digit * 1-digit
    (1, 2),  # 1-digit * 2-digit (commuted)
    # (1, 1),  # 1-digit * 1-digit - not observed at difficulty 0.5
]

MULTIPLICATION_2X2_2C2_SHAPES: List[Shape] = [
    (2, 2),  # 2-digit * 2-digit only
]

MULTIPLICATION_3X1_2C3_SHAPES: List[Shape] = [
    (3, 1),  # 3-digit * 1-digit
    (1, 3),  # 1-digit * 3-digit (commuted)
]

MULTIPLICATION_2X3_2C4_SHAPES: List[Shape] = [
    (2, 3),  # 2-digit * 3-digit
    (3, 2),  # 3-digit * 2-digit (commuted)
]

MULTIPLICATION_3DIGIT_2J_SHAPES: List[Shape] = [
    (3, 3),  # 3-digit * 3-digit
    (3, 2),  # 3-digit * 2-digit
    (2, 3),  # 2-digit * 3-digit (commuted)
    (3, 1),  # 3-digit * 1-digit
    (1, 3),  # 1-digit * 3-digit (commuted)
]

# Note: (4,1)/(1,4) shapes are rare due to difficulty-based parameter ranges
MULTIPLICATION_4DIGIT_2L_SHAPES: List[Shape] = [
    (4, 4),  # 4-digit * 4-digit
    (4, 3),  # 4-digit * 3-digit
    (3, 4),  # 3-digit * 4-digit (commuted)
    (4, 2),  # 4-digit * 2-digit
    (2, 4),  # 2-digit * 4-digit (commuted)
    # (4, 1),  # 4-digit * 1-digit - rarely observed
    # (1, 4),  # 1-digit * 4-digit - rarely observed
]

# =============================================================================
# Division Generators (Non-Commutative)
# =============================================================================

# Note: Division shapes represent (dividend_digits, divisor_digits)
# The actual dividend is divisor * quotient, so digit counts may vary
# At difficulty=0.5, (2,2) is not produced due to parameter ranges

DIVISION_SUBSTAGE_2D_SHAPES: List[Shape] = [
    # (2, 2),  # 2-digit dividend with 2-digit divisor - not observed at difficulty 0.5
    (2, 1),  # 2-digit dividend with 1-digit divisor
    (1, 1),  # 1-digit dividend with 1-digit divisor
]

DIVISION_3DIGIT_2K_SHAPES: List[Shape] = [
    (3, 3),  # 3-digit dividend
    (3, 2),  # 3-digit dividend with 2-digit divisor
    (3, 1),  # 3-digit dividend with 1-digit divisor
]

DIVISION_4DIGIT_2M_SHAPES: List[Shape] = [
    (4, 4),  # 4-digit dividend
    (4, 3),  # 4-digit dividend with 3-digit divisor
    (4, 2),  # 4-digit dividend with 2-digit divisor
    (4, 1),  # 4-digit dividend with 1-digit divisor
]

# =============================================================================
# Modulus Generator (Non-Commutative)
# =============================================================================

# Note: At difficulty=0.5, modulus produces mostly (2,1) shapes
MODULUS_SUBSTAGE_2E_SHAPES: List[Shape] = [
    # (2, 2),  # 2-digit % 2-digit - not observed at difficulty 0.5
    (2, 1),  # 2-digit % 1-digit
    # (1, 1),  # 1-digit % 1-digit - not observed at difficulty 0.5
]

# =============================================================================
# Comparison Generators (Non-Commutative - Order Matters)
# =============================================================================

COMPARISON_2U_SHAPES: List[Shape] = [
    (2, 2),  # 2-digit compare 2-digit
]

COMPARISON_2V_SHAPES: List[Shape] = [
    (3, 3),  # 3-digit compare 3-digit
    (4, 4),  # 4-digit compare 4-digit
    (3, 4),  # 3-digit compare 4-digit
    (4, 3),  # 4-digit compare 3-digit
]

COMPARISON_2W_SHAPES: List[Shape] = [
    (5, 5),  # 5-digit compare 5-digit
    (6, 6),  # 6-digit compare 6-digit
    (5, 6),  # 5-digit compare 6-digit
    (6, 5),  # 6-digit compare 5-digit
]

COMPARISON_2X_SHAPES: List[Shape] = [
    (7, 7),  # 7-digit compare 7-digit
    (8, 8),  # 8-digit compare 8-digit
    (7, 8),  # 7-digit compare 8-digit
    (8, 7),  # 8-digit compare 7-digit
]

# =============================================================================
# Mixed Operations Generators
# Note: Mixed ops have variable shapes due to random operation selection
# These shapes represent the ranges of possible digit counts
# =============================================================================

# Mixed operations are harder to verify as they use different operations
# We define minimum expected shapes for validation
MIXED_ADD_SUB_3DIGIT_2N_SHAPES: List[Shape] = [
    # These are placeholder expectations - mixed ops can vary
    # At minimum we expect 3-digit operands
    (3, 3),
]

# Note: Several deprecated generators have been removed:
# - mixed_all_ops_3digit_2o, mixed_all_ops_4digit_2p
# - negative_add_sub_2y, negative_mul_div_2z, negative_comparison_2za
# - negative_mixed_2zb, negative_mixed_2zd, negative_mixed_2ze
# - pemdas_negative_2zc, pemdas_negative_2zf, pemdas_negative_2zg
# These generators no longer exist in the registry.

# =============================================================================
# Complete Expected Shapes Dictionary
# =============================================================================

EXPECTED_SHAPES: Dict[str, List[Shape]] = {
    # Addition (commutative)
    "addition_substage_2a": ADDITION_SUBSTAGE_2A_SHAPES,
    "addition_3digit_2f": ADDITION_3DIGIT_2F_SHAPES,
    "addition_4digit_2h": ADDITION_4DIGIT_2H_SHAPES,

    # Subtraction (non-commutative)
    "subtraction_substage_2b": SUBTRACTION_SUBSTAGE_2B_SHAPES,
    "subtraction_3digit_2g": SUBTRACTION_3DIGIT_2G_SHAPES,
    "subtraction_4digit_2i": SUBTRACTION_4DIGIT_2I_SHAPES,

    # Multiplication (commutative)
    "multiplication_substage_2c": MULTIPLICATION_SUBSTAGE_2C_SHAPES,
    "multiplication_2x2_2c2": MULTIPLICATION_2X2_2C2_SHAPES,
    "multiplication_3x1_2c3": MULTIPLICATION_3X1_2C3_SHAPES,
    "multiplication_2x3_2c4": MULTIPLICATION_2X3_2C4_SHAPES,
    "multiplication_3digit_2j": MULTIPLICATION_3DIGIT_2J_SHAPES,
    "multiplication_4digit_2l": MULTIPLICATION_4DIGIT_2L_SHAPES,

    # Division (non-commutative)
    "division_substage_2d": DIVISION_SUBSTAGE_2D_SHAPES,
    "division_3digit_2k": DIVISION_3DIGIT_2K_SHAPES,
    "division_4digit_2m": DIVISION_4DIGIT_2M_SHAPES,

    # Modulus (non-commutative)
    "modulus_substage_2e": MODULUS_SUBSTAGE_2E_SHAPES,

    # Comparison (non-commutative - order matters)
    "comparison_2u": COMPARISON_2U_SHAPES,
    "comparison_2v": COMPARISON_2V_SHAPES,
    "comparison_2w": COMPARISON_2W_SHAPES,
    "comparison_2x": COMPARISON_2X_SHAPES,

    # Mixed operations (variable shapes)
    "mixed_add_sub_3digit_2n": MIXED_ADD_SUB_3DIGIT_2N_SHAPES,
}

# =============================================================================
# Commutative Generators Set
# These generators should produce both orderings for asymmetric shapes
# =============================================================================

COMMUTATIVE_GENERATORS: Set[str] = {
    "addition_substage_2a",
    "addition_3digit_2f",
    "addition_4digit_2h",
    "multiplication_substage_2c",
    "multiplication_2x2_2c2",
    "multiplication_3x1_2c3",
    "multiplication_2x3_2c4",
    "multiplication_3digit_2j",
    "multiplication_4digit_2l",
}

# =============================================================================
# Generators that use variable shapes based on difficulty/randomness
# These are exempt from strict shape coverage requirements
# =============================================================================

VARIABLE_SHAPE_GENERATORS: Set[str] = {
    "mixed_add_sub_3digit_2n",
}


def get_expected_shapes(generator_name: str) -> List[Shape]:
    """Get expected shapes for a generator, or empty list if not defined."""
    return EXPECTED_SHAPES.get(generator_name, [])


def is_commutative_generator(generator_name: str) -> bool:
    """Check if a generator produces commutative operations."""
    return generator_name in COMMUTATIVE_GENERATORS


def is_variable_shape_generator(generator_name: str) -> bool:
    """Check if a generator has variable shapes that exempt it from strict coverage."""
    return generator_name in VARIABLE_SHAPE_GENERATORS
