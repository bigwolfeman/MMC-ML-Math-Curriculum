"""
olympiad_data.generators.config.fraction_stages.basic_ops
=========================================================

Basic fraction operations stage configurations (3.2-3.7).

Stages:
    - 3.2: Same Denominator Add/Sub (denom 2-10)
    - 3.3: Different Denominator Add/Sub (denom 2-10)
    - 3.4: Fraction Multiplication (denom 2-10)
    - 3.5: Fraction Division (denom 2-10)
    - 3.6: Mixed Number Add/Sub (denom 2-10)
    - 3.7: Mixed Number Mul/Div (denom 2-10)

Note on Shape Matrix:
    For fractions, OperandShape(a, b) represents (num_digits, denom_digits).
    For example, OperandShape(1, 1) means single-digit numerator and single-digit
    denominator (like 3/7). The actual denominator value ranges are controlled
    by difficulty tiers via denom_min/denom_max parameters.
"""

from __future__ import annotations

from olympiad_data.core.types import Domain
from olympiad_data.generators.config.types import (
    DifficultyTier,
    OperandShape,
    ShapeMatrix,
    StageConfig,
)

__all__ = [
    "FRACTION_SAME_DENOM_ADD_SUB_CONFIG",
    "FRACTION_DIFF_DENOM_ADD_SUB_CONFIG",
    "FRACTION_MULTIPLICATION_CONFIG",
    "FRACTION_DIVISION_CONFIG",
    "MIXED_NUMBER_ADD_SUB_CONFIG",
    "MIXED_NUMBER_MUL_DIV_CONFIG",
]


# =============================================================================
# Stage 3.2: Same Denominator Add/Sub (denom 2-10)
# =============================================================================

FRACTION_SAME_DENOM_ADD_SUB_CONFIG = StageConfig(
    stage_id="3.2",
    domain=Domain.FRACTIONS,
    operation="fraction_same_denom_add_sub",
    # Shape represents (num_digits, denom_digits): single-digit fractions
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #/# + #/# (e.g., 3/7 + 2/7)
        ),
        is_commutative=True,  # Addition is commutative
    ),
    difficulty_tiers=(
        # Tier 1: Small denominators (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "denom_min": 2,
                "denom_max": 4,
                "allow_improper_result": False,
            },
        ),
        # Tier 2: Medium denominators (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "denom_min": 3,
                "denom_max": 6,
                "allow_improper_result": False,
            },
        ),
        # Tier 3: Larger denominators (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "denom_min": 5,
                "denom_max": 8,
                "allow_improper_result": True,
            },
        ),
        # Tier 4: Full range (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "allow_improper_result": True,
            },
        ),
    ),
    reasoning_strategy="fraction_same_denom",
    problem_type="fraction_same_denom_add_sub",
)


# =============================================================================
# Stage 3.3: Different Denominator Add/Sub (denom 2-10)
# =============================================================================

FRACTION_DIFF_DENOM_ADD_SUB_CONFIG = StageConfig(
    stage_id="3.3",
    domain=Domain.FRACTIONS,
    operation="fraction_diff_denom_add_sub",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #/# + #/# with different denoms (e.g., 3/4 + 2/3)
        ),
        is_commutative=True,  # Addition is commutative
    ),
    difficulty_tiers=(
        # Tier 1: Small denominators, LCD = product (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "denom_min": 2,
                "denom_max": 4,
                "lcd_type": "coprime",  # LCD = product of denominators
            },
        ),
        # Tier 2: Medium denominators (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "denom_min": 2,
                "denom_max": 6,
                "lcd_type": "mixed",  # Some coprime, some with common factors
            },
        ),
        # Tier 3: Larger denominators (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "denom_min": 4,
                "denom_max": 8,
                "lcd_type": "common_factor",  # LCD has common factor
            },
        ),
        # Tier 4: Full range (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "lcd_type": "any",
            },
        ),
    ),
    reasoning_strategy="fraction_lcd",
    problem_type="fraction_diff_denom_add_sub",
)


# =============================================================================
# Stage 3.4: Fraction Multiplication (denom 2-10)
# =============================================================================

FRACTION_MULTIPLICATION_CONFIG = StageConfig(
    stage_id="3.4",
    domain=Domain.FRACTIONS,
    operation="fraction_multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #/# x #/# (e.g., 2/3 x 4/5)
        ),
        is_commutative=True,  # Multiplication is commutative
    ),
    difficulty_tiers=(
        # Tier 1: Small denominators, no simplification needed (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 2,
                "denom_max": 5,
                "require_simplify": False,
            },
        ),
        # Tier 2: Medium denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 2,
                "denom_max": 7,
                "require_simplify": False,
            },
        ),
        # Tier 3: Larger denominators, sometimes needs simplification (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 3,
                "denom_max": 9,
                "require_simplify": True,
            },
        ),
        # Tier 4: Full range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "require_simplify": True,
            },
        ),
    ),
    reasoning_strategy="fraction_multiply",
    problem_type="fraction_multiplication",
)


# =============================================================================
# Stage 3.5: Fraction Division (denom 2-10)
# =============================================================================

FRACTION_DIVISION_CONFIG = StageConfig(
    stage_id="3.5",
    domain=Domain.FRACTIONS,
    operation="fraction_division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #/# / #/# (e.g., 3/4 / 2/5)
        ),
        is_commutative=False,  # Division is NOT commutative
    ),
    difficulty_tiers=(
        # Tier 1: Small denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 2,
                "denom_max": 5,
                "require_simplify": False,
            },
        ),
        # Tier 2: Medium denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 2,
                "denom_max": 7,
                "require_simplify": False,
            },
        ),
        # Tier 3: Larger denominators, needs simplification (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 3,
                "denom_max": 9,
                "require_simplify": True,
            },
        ),
        # Tier 4: Full range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "require_simplify": True,
            },
        ),
    ),
    reasoning_strategy="fraction_divide",
    problem_type="fraction_division",
)


# =============================================================================
# Stage 3.6: Mixed Number Add/Sub (denom 2-10)
# =============================================================================

MIXED_NUMBER_ADD_SUB_CONFIG = StageConfig(
    stage_id="3.6",
    domain=Domain.FRACTIONS,
    operation="mixed_number_add_sub",
    # Shape: (whole_part_digits, denom_digits)
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # # #/# (e.g., 2 1/4 + 1 2/3)
        ),
        is_commutative=True,  # Addition is commutative
    ),
    difficulty_tiers=(
        # Tier 1: Small whole parts and denominators (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "whole_min": 1,
                "whole_max": 3,
                "denom_min": 2,
                "denom_max": 4,
            },
        ),
        # Tier 2: Medium range (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "whole_min": 1,
                "whole_max": 5,
                "denom_min": 2,
                "denom_max": 6,
            },
        ),
        # Tier 3: Larger whole parts (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "whole_min": 2,
                "whole_max": 8,
                "denom_min": 3,
                "denom_max": 8,
            },
        ),
        # Tier 4: Full range (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "whole_min": 1,
                "whole_max": 10,
                "denom_min": 2,
                "denom_max": 10,
            },
        ),
    ),
    reasoning_strategy="mixed_number_convert",
    problem_type="mixed_number_add_sub",
)


# =============================================================================
# Stage 3.7: Mixed Number Mul/Div (denom 2-10)
# =============================================================================

MIXED_NUMBER_MUL_DIV_CONFIG = StageConfig(
    stage_id="3.7.1",
    domain=Domain.FRACTIONS,
    operation="mixed_number_mul_div",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # # #/# (e.g., 1 1/2 x 2 2/3)
        ),
        is_commutative=False,  # Division not commutative; treat as mixed
    ),
    difficulty_tiers=(
        # Tier 1: Small whole parts and denominators (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "whole_min": 1,
                "whole_max": 2,
                "denom_min": 2,
                "denom_max": 4,
            },
        ),
        # Tier 2: Medium range (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "whole_min": 1,
                "whole_max": 4,
                "denom_min": 2,
                "denom_max": 6,
            },
        ),
        # Tier 3: Larger whole parts (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "whole_min": 1,
                "whole_max": 7,
                "denom_min": 3,
                "denom_max": 8,
            },
        ),
        # Tier 4: Full range (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "whole_min": 1,
                "whole_max": 10,
                "denom_min": 2,
                "denom_max": 10,
            },
        ),
    ),
    reasoning_strategy="mixed_number_convert",
    problem_type="mixed_number_mul_div",
)
