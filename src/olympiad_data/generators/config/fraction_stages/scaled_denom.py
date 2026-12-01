"""
olympiad_data.generators.config.fraction_stages.scaled_denom
============================================================

Scaled denominator fraction stage configurations (3.8-3.11).

These stages progress to larger denominators while the model
has already mastered the basic fraction operations.

Stages:
    - 3.7.2: Small 2-Digit Denom Add/Sub (denom 10-20) [TRANSITION]
    - 3.8: 2-Digit Denom Add/Sub (denom 10-99)
    - 3.9: 2-Digit Denom Mul/Div (denom 10-99)
    - 3.10: 3-Digit Denom Add/Sub (denom 100-999)
    - 3.11: 3-Digit Denom Mul/Div (denom 100-999)

Note:
    These stages include all fraction types (proper, improper, mixed numbers)
    to reinforce the patterns learned in 3.2-3.7 with larger denominators.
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
    "FRACTION_SMALL_2DIGIT_DENOM_ADD_SUB_CONFIG",
    "FRACTION_2DIGIT_DENOM_ADD_SUB_CONFIG",
    "FRACTION_2DIGIT_DENOM_MUL_DIV_CONFIG",
    "FRACTION_3DIGIT_DENOM_ADD_SUB_CONFIG",
    "FRACTION_3DIGIT_DENOM_ADD_SUB_1D_NUM_CONFIG",
    "FRACTION_3DIGIT_DENOM_ADD_SUB_2D_NUM_CONFIG",
    "FRACTION_3DIGIT_DENOM_ADD_SUB_3D_NUM_CONFIG",
    "FRACTION_3DIGIT_DENOM_MUL_DIV_CONFIG",
    "FRACTION_MIXED_DENOM_MUL_DIV_CONFIG",
    "FRACTION_3DIGIT_DENOM_MUL_DIV_1D_NUM_CONFIG",
    "FRACTION_3DIGIT_DENOM_MUL_DIV_2D_NUM_CONFIG",
    "FRACTION_3DIGIT_DENOM_MUL_DIV_3D_NUM_CONFIG",
]


# =============================================================================
# Stage 3.7.2: Small 2-Digit Denom Add/Sub (denom 10-20) [TRANSITION STAGE]
# =============================================================================

FRACTION_SMALL_2DIGIT_DENOM_ADD_SUB_CONFIG = StageConfig(
    stage_id="3.7.2",
    domain=Domain.FRACTIONS,
    operation="fraction_small_2digit_denom_add_sub",
    # Shapes represent numerator/denominator digit combinations
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 2),  # #/## (e.g., 3/12, 7/15)
        ),
        is_commutative=True,
        weights=(1.0,),  # Single shape for transition stage
    ),
    difficulty_tiers=(
        # Tier 1: Smallest friendly denominators (0.00-0.33)
        DifficultyTier(
            threshold=0.33,
            params={
                "denom_min": 10,
                "denom_max": 12,
                "include_mixed": False,
            },
        ),
        # Tier 2: Add 15 (0.33-0.67)
        DifficultyTier(
            threshold=0.67,
            params={
                "denom_min": 10,
                "denom_max": 15,
                "include_mixed": False,
            },
        ),
        # Tier 3: Full range 10-20 (0.67-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 10,
                "denom_max": 20,
                "include_mixed": False,
            },
        ),
    ),
    reasoning_strategy="fraction_lcd",
    problem_type="fraction_small_2digit_denom_add_sub",
)


# =============================================================================
# Stage 3.8: 2-Digit Denom Add/Sub (denom 10-99)
# =============================================================================

FRACTION_2DIGIT_DENOM_ADD_SUB_CONFIG = StageConfig(
    stage_id="3.8",
    domain=Domain.FRACTIONS,
    operation="fraction_2digit_denom_add_sub",
    # Shapes represent numerator/denominator digit combinations
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 2),  # #/## (e.g., 7/12)
            OperandShape(2, 2),  # ##/## (e.g., 15/24)
        ),
        is_commutative=True,
        weights=(0.7, 0.3),  # Prefer smaller numerators initially
    ),
    difficulty_tiers=(
        # Tier 1: Lower 2-digit denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 10,
                "denom_max": 20,
                "include_mixed": False,
            },
        ),
        # Tier 2: Mid 2-digit denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 12,
                "denom_max": 40,
                "include_mixed": True,
            },
        ),
        # Tier 3: Higher 2-digit denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 20,
                "denom_max": 70,
                "include_mixed": True,
            },
        ),
        # Tier 4: Full 2-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 10,
                "denom_max": 99,
                "include_mixed": True,
            },
        ),
    ),
    reasoning_strategy="fraction_lcd",
    problem_type="fraction_2digit_denom_add_sub",
)


# =============================================================================
# Stage 3.9: 2-Digit Denom Mul/Div (denom 10-99)
# =============================================================================

FRACTION_2DIGIT_DENOM_MUL_DIV_CONFIG = StageConfig(
    stage_id="3.9",
    domain=Domain.FRACTIONS,
    operation="fraction_2digit_denom_mul_div",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 2),  # #/## (e.g., 7/12)
            OperandShape(2, 2),  # ##/## (e.g., 15/24)
        ),
        is_commutative=False,  # Division not commutative
        weights=(0.7, 0.3),
    ),
    difficulty_tiers=(
        # Tier 1: Lower 2-digit denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 10,
                "denom_max": 20,
                "include_mixed": False,
            },
        ),
        # Tier 2: Mid 2-digit denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 12,
                "denom_max": 40,
                "include_mixed": True,
            },
        ),
        # Tier 3: Higher 2-digit denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 20,
                "denom_max": 70,
                "include_mixed": True,
            },
        ),
        # Tier 4: Full 2-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 10,
                "denom_max": 99,
                "include_mixed": True,
            },
        ),
    ),
    reasoning_strategy="fraction_multiply",
    problem_type="fraction_2digit_denom_mul_div",
)


# =============================================================================
# Stage 3.10: 3-Digit Denom Add/Sub (denom 100-999)
# =============================================================================

FRACTION_3DIGIT_DENOM_ADD_SUB_CONFIG = StageConfig(
    stage_id="3.10",
    domain=Domain.FRACTIONS,
    operation="fraction_3digit_denom_add_sub",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 3),  # #/### (e.g., 7/128)
            OperandShape(2, 3),  # ##/### (e.g., 15/128)
            OperandShape(3, 3),  # ###/### (e.g., 127/256)
        ),
        is_commutative=True,
        weights=(0.5, 0.35, 0.15),  # Prefer smaller numerators
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 100,
                "denom_max": 200,
                "include_mixed": False,
            },
        ),
        # Tier 2: Mid 3-digit denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 100,
                "denom_max": 400,
                "include_mixed": True,
            },
        ),
        # Tier 3: Higher 3-digit denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 200,
                "denom_max": 700,
                "include_mixed": True,
            },
        ),
        # Tier 4: Full 3-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 100,
                "denom_max": 999,
                "include_mixed": True,
            },
        ),
    ),
    reasoning_strategy="fraction_lcd",
    problem_type="fraction_3digit_denom_add_sub",
)


# =============================================================================
# Stage 3.10.1: 3-Digit Denom Add/Sub, 1-Digit Numerators (num 1-9)
# =============================================================================

FRACTION_3DIGIT_DENOM_ADD_SUB_1D_NUM_CONFIG = StageConfig(
    stage_id="3.10.1",
    domain=Domain.FRACTIONS,
    operation="fraction_3digit_denom_add_sub_1d_num",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 3),  # #/### (e.g., 3/128)
        ),
        is_commutative=True,
        weights=(1.0,),
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 100,
                "denom_max": 200,
                "num_min": 1,
                "num_max": 9,
                "include_mixed": False,
            },
        ),
        # Tier 2: Mid 3-digit denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 100,
                "denom_max": 400,
                "num_min": 1,
                "num_max": 9,
                "include_mixed": False,
            },
        ),
        # Tier 3: Higher 3-digit denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 200,
                "denom_max": 700,
                "num_min": 1,
                "num_max": 9,
                "include_mixed": False,
            },
        ),
        # Tier 4: Full 3-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 100,
                "denom_max": 999,
                "num_min": 1,
                "num_max": 9,
                "include_mixed": False,
            },
        ),
    ),
    reasoning_strategy="fraction_lcd",
    problem_type="fraction_3digit_denom_add_sub_1d_num",
)


# =============================================================================
# Stage 3.10.2: 3-Digit Denom Add/Sub, 2-Digit Numerators (num 1-99)
# =============================================================================

FRACTION_3DIGIT_DENOM_ADD_SUB_2D_NUM_CONFIG = StageConfig(
    stage_id="3.10.2",
    domain=Domain.FRACTIONS,
    operation="fraction_3digit_denom_add_sub_2d_num",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 3),  # #/### (e.g., 7/128)
            OperandShape(2, 3),  # ##/### (e.g., 15/128)
        ),
        is_commutative=True,
        weights=(0.4, 0.6),  # Favor 2-digit numerators
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 100,
                "denom_max": 200,
                "num_min": 1,
                "num_max": 99,
                "include_mixed": False,
            },
        ),
        # Tier 2: Mid 3-digit denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 100,
                "denom_max": 400,
                "num_min": 1,
                "num_max": 99,
                "include_mixed": False,
            },
        ),
        # Tier 3: Higher 3-digit denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 200,
                "denom_max": 700,
                "num_min": 1,
                "num_max": 99,
                "include_mixed": False,
            },
        ),
        # Tier 4: Full 3-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 100,
                "denom_max": 999,
                "num_min": 1,
                "num_max": 99,
                "include_mixed": False,
            },
        ),
    ),
    reasoning_strategy="fraction_lcd",
    problem_type="fraction_3digit_denom_add_sub_2d_num",
)


# =============================================================================
# Stage 3.10.3: 3-Digit Denom Add/Sub, 3-Digit Numerators (num 1-999)
# =============================================================================

FRACTION_3DIGIT_DENOM_ADD_SUB_3D_NUM_CONFIG = StageConfig(
    stage_id="3.10.3",
    domain=Domain.FRACTIONS,
    operation="fraction_3digit_denom_add_sub_3d_num",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 3),  # #/### (e.g., 7/128)
            OperandShape(2, 3),  # ##/### (e.g., 15/128)
            OperandShape(3, 3),  # ###/### (e.g., 127/256)
        ),
        is_commutative=True,
        weights=(0.3, 0.4, 0.3),  # Balanced mix, favor 2-digit
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 100,
                "denom_max": 200,
                "num_min": 1,
                "num_max": 999,
                "include_mixed": False,
            },
        ),
        # Tier 2: Mid 3-digit denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 100,
                "denom_max": 400,
                "num_min": 1,
                "num_max": 999,
                "include_mixed": False,  # No mixed — creates 4-digit improper nums
            },
        ),
        # Tier 3: Higher 3-digit denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 200,
                "denom_max": 700,
                "num_min": 1,
                "num_max": 999,
                "include_mixed": False,
            },
        ),
        # Tier 4: Full 3-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 100,
                "denom_max": 999,
                "num_min": 1,
                "num_max": 999,
                "include_mixed": False,
            },
        ),
    ),
    reasoning_strategy="fraction_lcd",
    problem_type="fraction_3digit_denom_add_sub_3d_num",
)


# =============================================================================
# Stage 3.11: 3-Digit Denom Mul/Div (denom 100-999)
# =============================================================================

FRACTION_3DIGIT_DENOM_MUL_DIV_CONFIG = StageConfig(
    stage_id="3.11",
    domain=Domain.FRACTIONS,
    operation="fraction_3digit_denom_mul_div",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 3),  # #/### (e.g., 7/128)
            OperandShape(2, 3),  # ##/### (e.g., 15/128)
            OperandShape(3, 3),  # ###/### (e.g., 127/256)
        ),
        is_commutative=False,  # Division not commutative
        weights=(0.5, 0.35, 0.15),
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 100,
                "denom_max": 200,
                "include_mixed": False,
            },
        ),
        # Tier 2: Mid 3-digit denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 100,
                "denom_max": 400,
                "include_mixed": True,
            },
        ),
        # Tier 3: Higher 3-digit denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 200,
                "denom_max": 700,
                "include_mixed": True,
            },
        ),
        # Tier 4: Full 3-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 100,
                "denom_max": 999,
                "include_mixed": True,
            },
        ),
    ),
    reasoning_strategy="fraction_multiply",
    problem_type="fraction_3digit_denom_mul_div",
)


# =============================================================================
# Stage 3.11.1: Mixed Denom Mul/Div Bridge (one 2-digit, one 3-digit denom)
# Bridges 3.9 (2-digit denoms) → 3.11.2+ (both 3-digit denoms)
# One fraction has denom 10-99, the other 100-999. Products stay ≤5 digits.
# =============================================================================

FRACTION_MIXED_DENOM_MUL_DIV_CONFIG = StageConfig(
    stage_id="3.11.1",
    domain=Domain.FRACTIONS,
    operation="fraction_mixed_denom_mul_div",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 2),  # #/## (2-digit denom side)
            OperandShape(1, 3),  # #/### (3-digit denom side)
        ),
        is_commutative=False,  # Division not commutative
        weights=(0.5, 0.5),
    ),
    difficulty_tiers=(
        # Tier 1: Small 2-digit × lower 3-digit (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom2d_min": 10,
                "denom2d_max": 30,
                "denom3d_min": 100,
                "denom3d_max": 200,
                "num_min": 1,
                "num_max": 9,
            },
        ),
        # Tier 2: Mid 2-digit × mid 3-digit (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom2d_min": 10,
                "denom2d_max": 50,
                "denom3d_min": 100,
                "denom3d_max": 400,
                "num_min": 1,
                "num_max": 9,
            },
        ),
        # Tier 3: Full 2-digit × higher 3-digit (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom2d_min": 10,
                "denom2d_max": 70,
                "denom3d_min": 200,
                "denom3d_max": 700,
                "num_min": 1,
                "num_max": 9,
            },
        ),
        # Tier 4: Full ranges (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom2d_min": 10,
                "denom2d_max": 99,
                "denom3d_min": 100,
                "denom3d_max": 999,
                "num_min": 1,
                "num_max": 9,
            },
        ),
    ),
    reasoning_strategy="fraction_multiply",
    problem_type="fraction_mixed_denom_mul_div",
)


# =============================================================================
# Stage 3.11.2: 3-Digit Denom Mul/Div, 1-Digit Numerators (num 1-9)
# =============================================================================

FRACTION_3DIGIT_DENOM_MUL_DIV_1D_NUM_CONFIG = StageConfig(
    stage_id="3.11.2",
    domain=Domain.FRACTIONS,
    operation="fraction_3digit_denom_mul_div_1d_num",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 3),  # #/### (e.g., 3/128)
        ),
        is_commutative=False,  # Division not commutative
        weights=(1.0,),
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 100,
                "denom_max": 200,
                "num_min": 1,
                "num_max": 9,
            },
        ),
        # Tier 2: Mid 3-digit denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 100,
                "denom_max": 400,
                "num_min": 1,
                "num_max": 9,
            },
        ),
        # Tier 3: Higher 3-digit denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 200,
                "denom_max": 700,
                "num_min": 1,
                "num_max": 9,
            },
        ),
        # Tier 4: Full 3-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 100,
                "denom_max": 999,
                "num_min": 1,
                "num_max": 9,
            },
        ),
    ),
    reasoning_strategy="fraction_multiply",
    problem_type="fraction_3digit_denom_mul_div_1d_num",
)


# =============================================================================
# Stage 3.11.3: 3-Digit Denom Mul/Div, 2-Digit Numerators (num 1-99)
# =============================================================================

FRACTION_3DIGIT_DENOM_MUL_DIV_2D_NUM_CONFIG = StageConfig(
    stage_id="3.11.3",
    domain=Domain.FRACTIONS,
    operation="fraction_3digit_denom_mul_div_2d_num",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 3),  # #/### (e.g., 7/128)
            OperandShape(2, 3),  # ##/### (e.g., 15/128)
        ),
        is_commutative=False,  # Division not commutative
        weights=(0.4, 0.6),  # Favor 2-digit numerators
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 100,
                "denom_max": 200,
                "num_min": 1,
                "num_max": 99,
            },
        ),
        # Tier 2: Mid 3-digit denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 100,
                "denom_max": 400,
                "num_min": 1,
                "num_max": 99,
            },
        ),
        # Tier 3: Higher 3-digit denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 200,
                "denom_max": 700,
                "num_min": 1,
                "num_max": 99,
            },
        ),
        # Tier 4: Full 3-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 100,
                "denom_max": 999,
                "num_min": 1,
                "num_max": 99,
            },
        ),
    ),
    reasoning_strategy="fraction_multiply",
    problem_type="fraction_3digit_denom_mul_div_2d_num",
)


# =============================================================================
# Stage 3.11.4: 3-Digit Denom Mul/Div, 3-Digit Numerators (num 1-999)
# =============================================================================

FRACTION_3DIGIT_DENOM_MUL_DIV_3D_NUM_CONFIG = StageConfig(
    stage_id="3.11.4",
    domain=Domain.FRACTIONS,
    operation="fraction_3digit_denom_mul_div_3d_num",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 3),  # #/### (e.g., 7/128)
            OperandShape(2, 3),  # ##/### (e.g., 15/128)
            OperandShape(3, 3),  # ###/### (e.g., 127/256)
        ),
        is_commutative=False,  # Division not commutative
        weights=(0.3, 0.4, 0.3),  # Balanced mix, favor 2-digit
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 100,
                "denom_max": 200,
                "num_min": 1,
                "num_max": 999,
            },
        ),
        # Tier 2: Mid 3-digit denominators (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 100,
                "denom_max": 400,
                "num_min": 1,
                "num_max": 999,
            },
        ),
        # Tier 3: Higher 3-digit denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 200,
                "denom_max": 700,
                "num_min": 1,
                "num_max": 999,
            },
        ),
        # Tier 4: Full 3-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 100,
                "denom_max": 999,
                "num_min": 1,
                "num_max": 999,
            },
        ),
    ),
    reasoning_strategy="fraction_multiply",
    problem_type="fraction_3digit_denom_mul_div_3d_num",
)
