"""
olympiad_data.generators.config.decimal_stages.subtraction
===========================================================

Subtraction stage configurations for decimal generators.

Stages:
    - 4.4.2: Sub, 1-2 int digits, 1dp
    - 4.5.2: Sub, 1-2 int digits, 2dp
    - 4.6.2: Sub, 3 int digits, 1-2dp
    - 4.7.2: Sub, 4 int digits, 1-2dp

Note: 4.8.1 covers mixed add/sub at extreme mismatches — see addition.py.

OperandShape convention for decimals:
    OperandShape(a, b) where a = integer-part digit count for operand a (minuend),
    b = integer-part digit count for operand b (subtrahend).
    a >= b enforced at generation time (result stays non-negative).
    Decimal places (dp_a, dp_b) are specified in DifficultyTier params.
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
    "DECIMAL_SUB_4_4_2_CONFIG",
    "DECIMAL_SUB_4_5_2_CONFIG",
    "DECIMAL_SUB_4_6_2_CONFIG",
    "DECIMAL_SUB_4_7_2_CONFIG",
]


# =============================================================================
# Stage 4.4.2: Decimal Subtraction (1-2 int digits, 1dp)
# Examples: 9.7 - 4.2, 34.5 - 12.8, 12.3 - 7.9
# =============================================================================

DECIMAL_SUB_4_4_2_CONFIG = StageConfig(
    stage_id="4.4.2",
    domain=Domain.DECIMALS,
    operation="decimal_subtraction",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.# - #.#  (e.g., 9.7 - 4.2)
            OperandShape(2, 2),  # ##.# - ##.# (e.g., 34.5 - 12.8)
            OperandShape(2, 1),  # ##.# - #.#  (e.g., 14.5 - 7.8)
        ),
        is_commutative=False,  # a - b only; generator ensures a >= b
    ),
    difficulty_tiers=(
        # Tier 1: 1dp, no borrow across decimal point (0.00-0.40)
        DifficultyTier(
            threshold=0.4,
            params={
                "dp_a": 1,
                "dp_b": 1,
                "require_borrow": False,
            },
        ),
        # Tier 2: 1dp, borrow required (0.40-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "dp_a": 1,
                "dp_b": 1,
                "require_borrow": True,
            },
        ),
    ),
    reasoning_strategy="decimal_borrow",
    problem_type="decimal_sub_1_2int_1dp",
)


# =============================================================================
# Stage 4.5.2: Decimal Subtraction (1-2 int digits, 2dp)
# Examples: 9.87 - 4.23, 34.56 - 12.78, 0.75 - 0.38
# =============================================================================

DECIMAL_SUB_4_5_2_CONFIG = StageConfig(
    stage_id="4.5.2",
    domain=Domain.DECIMALS,
    operation="decimal_subtraction",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.## - #.##  (e.g., 9.87 - 4.23)
            OperandShape(2, 2),  # ##.## - ##.## (e.g., 34.56 - 12.78)
            OperandShape(2, 1),  # ##.## - #.##  (e.g., 14.53 - 7.82)
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: Same dp on both operands (0.00-0.50)
        DifficultyTier(
            threshold=0.5,
            params={"dp_a": 2, "dp_b": 2},
        ),
        # Tier 2: Mixed dp (1dp - 2dp or 2dp - 1dp) — zero-padding required (0.50-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a_min": 1, "dp_a_max": 2, "dp_b_min": 1, "dp_b_max": 2},
        ),
    ),
    reasoning_strategy="decimal_borrow",
    problem_type="decimal_sub_1_2int_2dp",
)


# =============================================================================
# Stage 4.6.2: Decimal Subtraction (3 int digits, 1-2dp)
# Examples: 678.3 - 345.7, 456.78 - 123.45, 345.6 - 78.9
# =============================================================================

DECIMAL_SUB_4_6_2_CONFIG = StageConfig(
    stage_id="4.6.2",
    domain=Domain.DECIMALS,
    operation="decimal_subtraction",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # ###.# - ###.#  (e.g., 678.3 - 345.7)
            OperandShape(3, 2),  # ###.# - ##.#   (e.g., 345.7 - 89.2)
            OperandShape(3, 1),  # ###.# - #.#    (e.g., 345.7 - 8.9)
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 1dp only (0.00-0.40)
        DifficultyTier(
            threshold=0.4,
            params={"dp_a": 1, "dp_b": 1},
        ),
        # Tier 2: 2dp only (0.40-0.70)
        DifficultyTier(
            threshold=0.7,
            params={"dp_a": 2, "dp_b": 2},
        ),
        # Tier 3: Mixed 1-2dp across operands (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a_min": 1, "dp_a_max": 2, "dp_b_min": 1, "dp_b_max": 2},
        ),
    ),
    reasoning_strategy="decimal_borrow",
    problem_type="decimal_sub_3int",
)


# =============================================================================
# Stage 4.7.2: Decimal Subtraction (4 int digits, 1-2dp)
# Examples: 9876.5 - 3456.7, 9876.54 - 1234.56, 3456.7 - 89.2
# =============================================================================

DECIMAL_SUB_4_7_2_CONFIG = StageConfig(
    stage_id="4.7.2",
    domain=Domain.DECIMALS,
    operation="decimal_subtraction",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),  # ####.# - ####.#  (e.g., 9876.5 - 3456.7)
            OperandShape(4, 3),  # ####.# - ###.#   (e.g., 3456.7 - 789.2)
            OperandShape(4, 2),  # ####.# - ##.#    (e.g., 3456.7 - 89.2)
            OperandShape(4, 1),  # ####.# - #.#     (e.g., 3456.7 - 8.9)
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 1dp only (0.00-0.40)
        DifficultyTier(
            threshold=0.4,
            params={"dp_a": 1, "dp_b": 1},
        ),
        # Tier 2: 2dp only (0.40-0.70)
        DifficultyTier(
            threshold=0.7,
            params={"dp_a": 2, "dp_b": 2},
        ),
        # Tier 3: Mixed 1-2dp across operands (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a_min": 1, "dp_a_max": 2, "dp_b_min": 1, "dp_b_max": 2},
        ),
    ),
    reasoning_strategy="decimal_borrow",
    problem_type="decimal_sub_4int",
)
