"""
olympiad_data.generators.config.decimal_stages.division
========================================================

Division stage configurations for decimal generators.

Stages:
    - 4.4.5: Dec ÷ integer (1-2 int digits, 1dp)
    - 4.4.6: Dec ÷ Dec (1-2 int digits, 1dp)
    - 4.5.5: Dec ÷ Dec (2dp ÷ 1-2dp)
    - 4.6.4: Dec ÷ Dec (3 int digits, 1-2dp)
    - 4.7.4: Dec ÷ Dec (4 int digits, 1-2dp)
    - 4.8.3: Large-scale mixed decimal division (cross-scale, 1-3dp)

OperandShape convention for decimals:
    OperandShape(a, b) where a = integer-part digit count for dividend,
    b = integer-part digit count for divisor.
    is_commutative=False for all division (a ÷ b ≠ b ÷ a).
    dp_a / dp_b in DifficultyTier params; dp_b=0 means integer divisor.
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
    "DECIMAL_DIV_4_4_5_CONFIG",
    "DECIMAL_DIV_4_4_6_CONFIG",
    "DECIMAL_DIV_4_5_5_CONFIG",
    "DECIMAL_DIV_4_6_4_CONFIG",
    "DECIMAL_DIV_4_7_4_CONFIG",
    "DECIMAL_DIV_4_8_3_CONFIG",
]


# =============================================================================
# Stage 4.4.5: Decimal ÷ Integer (1-2 int digits, 1dp dividend)
# Strategy: shift dividend to integer, divide, place decimal in result.
# Examples: 3.6 ÷ 4, 12.5 ÷ 5, 7.8 ÷ 6
# =============================================================================

DECIMAL_DIV_4_4_5_CONFIG = StageConfig(
    stage_id="4.4.5",
    domain=Domain.DECIMALS,
    operation="decimal_division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.# ÷ # (e.g., 3.6 ÷ 4)
            OperandShape(2, 1),  # ##.# ÷ # (e.g., 12.5 ÷ 5)
            OperandShape(2, 2),  # ##.# ÷ ## (e.g., 12.5 ÷ 25)
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 1dp ÷ 1-digit integer (0.00-0.50)
        DifficultyTier(
            threshold=0.5,
            params={"dp_a": 1, "dp_b": 0},
        ),
        # Tier 2: 1dp ÷ 2-digit integer (0.50-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a": 1, "dp_b": 0, "b_digits": 2},
        ),
    ),
    reasoning_strategy="decimal_shift_div",
    problem_type="decimal_div_dec_by_int_1dp",
)


# =============================================================================
# Stage 4.4.6: Decimal ÷ Decimal (1-2 int digits, 1dp ÷ 1dp)
# Strategy: multiply both by 10 to shift divisor to integer, then divide.
# Examples: 3.6 ÷ 0.4, 12.5 ÷ 2.5, 9.6 ÷ 1.2
# =============================================================================

DECIMAL_DIV_4_4_6_CONFIG = StageConfig(
    stage_id="4.4.6",
    domain=Domain.DECIMALS,
    operation="decimal_division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 1),  # ##.# ÷ #.#  (e.g., 12.5 ÷ 2.5)
            OperandShape(2, 2),  # ##.# ÷ ##.# (e.g., 12.5 ÷ 25.0 → invalid; keep a > b)
            OperandShape(1, 1),  # #.# ÷ #.#   (e.g., 9.6 ÷ 1.2)
        ),
        is_commutative=False,  # a ÷ b only
    ),
    difficulty_tiers=(
        DifficultyTier(1.0, {"dp_a": 1, "dp_b": 1}),
    ),
    reasoning_strategy="decimal_shift_div",
    problem_type="decimal_div_1dp_by_1dp",
)


# =============================================================================
# Stage 4.5.5: Decimal ÷ Decimal (2dp ÷ 1-2dp)
# Examples: 3.48 ÷ 0.4, 12.56 ÷ 2.5, 9.72 ÷ 1.2, 3.84 ÷ 0.48
# =============================================================================

DECIMAL_DIV_4_5_5_CONFIG = StageConfig(
    stage_id="4.5.5",
    domain=Domain.DECIMALS,
    operation="decimal_division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.## ÷ #.#   or #.## ÷ #.##
            OperandShape(2, 1),  # ##.## ÷ #.#  or ##.## ÷ #.##
            OperandShape(2, 2),  # ##.## ÷ ##.# or ##.## ÷ ##.##
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 2dp ÷ 1dp (0.00-0.50)
        DifficultyTier(
            threshold=0.5,
            params={"dp_a": 2, "dp_b": 1},
        ),
        # Tier 2: 2dp ÷ 2dp (0.50-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a": 2, "dp_b": 2},
        ),
    ),
    reasoning_strategy="decimal_shift_div",
    problem_type="decimal_div_2dp",
)


# =============================================================================
# Stage 4.6.4: Decimal ÷ Decimal (3 int digits, 1-2dp)
# Examples: 678.3 ÷ 12.3, 456.78 ÷ 6.7, 345.6 ÷ 0.789
# =============================================================================

DECIMAL_DIV_4_6_4_CONFIG = StageConfig(
    stage_id="4.6.4",
    domain=Domain.DECIMALS,
    operation="decimal_division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 1),  # ###.# ÷ #.#    (e.g., 678.3 ÷ 8.3)
            OperandShape(3, 2),  # ###.# ÷ ##.#   (e.g., 345.7 ÷ 12.3)
            OperandShape(3, 3),  # ###.# ÷ ###.#  (e.g., 678.3 ÷ 345.7 — result < 10)
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 1dp ÷ 1dp (0.00-0.40)
        DifficultyTier(
            threshold=0.4,
            params={"dp_a": 1, "dp_b": 1},
        ),
        # Tier 2: 2dp ÷ 1dp (0.40-0.70)
        DifficultyTier(
            threshold=0.7,
            params={"dp_a": 2, "dp_b": 1},
        ),
        # Tier 3: 2dp ÷ 2dp (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a": 2, "dp_b": 2},
        ),
    ),
    reasoning_strategy="decimal_shift_div",
    problem_type="decimal_div_3int",
)


# =============================================================================
# Stage 4.7.4: Decimal ÷ Decimal (4 int digits, 1-2dp)
# Examples: 9876.5 ÷ 12.3, 1234.56 ÷ 6.7, 3456.78 ÷ 0.789
# =============================================================================

DECIMAL_DIV_4_7_4_CONFIG = StageConfig(
    stage_id="4.7.4",
    domain=Domain.DECIMALS,
    operation="decimal_division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 1),  # ####.# ÷ #.#    (e.g., 9876.5 ÷ 8.3)
            OperandShape(4, 2),  # ####.# ÷ ##.#   (e.g., 3456.7 ÷ 12.3)
            OperandShape(4, 3),  # ####.# ÷ ###.#  (e.g., 3456.7 ÷ 678.3)
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 1dp ÷ 1dp (0.00-0.40)
        DifficultyTier(
            threshold=0.4,
            params={"dp_a": 1, "dp_b": 1},
        ),
        # Tier 2: 2dp ÷ 1dp (0.40-0.70)
        DifficultyTier(
            threshold=0.7,
            params={"dp_a": 2, "dp_b": 1},
        ),
        # Tier 3: 2dp ÷ 2dp (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a": 2, "dp_b": 2},
        ),
    ),
    reasoning_strategy="decimal_shift_div",
    problem_type="decimal_div_4int",
)


# =============================================================================
# Stage 4.8.3: Large-Scale Mixed Decimal Division (cross-scale, 1-3dp)
# Tests the shift-to-integer strategy under extreme digit-count mismatches.
# Examples: 1234.5 ÷ 0.789, 3456.12 ÷ 0.07, 9999.9 ÷ 0.001
# =============================================================================

DECIMAL_DIV_4_8_3_CONFIG = StageConfig(
    stage_id="4.8.3",
    domain=Domain.DECIMALS,
    operation="decimal_division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 1),  # ####.xxx ÷ #.xxx   (large ÷ small int part)
            OperandShape(4, 2),  # ####.xxx ÷ ##.xxx
            OperandShape(3, 1),  # ###.xxx  ÷ #.xxx
            OperandShape(3, 2),  # ###.xxx  ÷ ##.xxx
            OperandShape(2, 1),  # ##.xxx   ÷ #.xxx
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 1dp ÷ 1dp (0.00-0.35)
        DifficultyTier(
            threshold=0.35,
            params={"dp_a": 1, "dp_b": 1},
        ),
        # Tier 2: 2dp ÷ 1-2dp (0.35-0.70)
        DifficultyTier(
            threshold=0.7,
            params={"dp_a_min": 1, "dp_a_max": 2, "dp_b_min": 1, "dp_b_max": 2},
        ),
        # Tier 3: 1-3dp ÷ 1-3dp (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a_min": 1, "dp_a_max": 3, "dp_b_min": 1, "dp_b_max": 3},
        ),
    ),
    reasoning_strategy="decimal_shift_div",
    problem_type="decimal_div_mixed_scale",
)
