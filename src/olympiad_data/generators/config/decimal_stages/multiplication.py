"""
olympiad_data.generators.config.decimal_stages.multiplication
=============================================================

Multiplication stage configurations for decimal generators.

Stages:
    - 4.4.3: Dec × integer (1-2 int digits, 1dp)
    - 4.4.4: 1dp × 1dp
    - 4.5.3: 2dp × 1dp
    - 4.5.4: 2dp × 2dp
    - 4.6.3: 3 int digits, decimal × decimal (1-2dp)
    - 4.7.3: 4 int digits, decimal × decimal (1-2dp)
    - 4.8.2: Large-scale mixed decimal multiplication (cross-scale)

OperandShape convention for decimals:
    OperandShape(a, b) where a = integer-part digit count for operand a,
    b = integer-part digit count for operand b.
    dp_a / dp_b (0 = integer operand) in DifficultyTier params.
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
    "DECIMAL_MUL_4_4_3_CONFIG",
    "DECIMAL_MUL_4_4_4_CONFIG",
    "DECIMAL_MUL_4_5_3_CONFIG",
    "DECIMAL_MUL_4_5_4_CONFIG",
    "DECIMAL_MUL_4_6_3_CONFIG",
    "DECIMAL_MUL_4_7_3_CONFIG",
    "DECIMAL_MUL_4_8_2_CONFIG",
]


# =============================================================================
# Stage 4.4.3: Decimal × Integer (1-2 int digits, 1dp decimal × 1-2 digit int)
# Examples: 3.7 × 4, 12.5 × 7, 8.9 × 23
# dp_b = 0 means b is a whole integer (no decimal places).
# =============================================================================

DECIMAL_MUL_4_4_3_CONFIG = StageConfig(
    stage_id="4.4.3",
    domain=Domain.DECIMALS,
    operation="decimal_multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.# × #    (e.g., 3.7 × 4)
            OperandShape(2, 1),  # ##.# × #   (e.g., 12.5 × 7)
            OperandShape(2, 2),  # ##.# × ##  (e.g., 12.5 × 23)
            OperandShape(1, 2),  # #.# × ##   (e.g., 3.7 × 23)
        ),
        is_commutative=True,  # × is commutative; generates both orderings
    ),
    difficulty_tiers=(
        # Tier 1: 1dp × 1-digit integer (0.00-0.50)
        DifficultyTier(
            threshold=0.5,
            params={"dp_a": 1, "dp_b": 0},
        ),
        # Tier 2: 1dp × 2-digit integer (0.50-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a": 1, "dp_b": 0, "b_digits": 2},
        ),
    ),
    reasoning_strategy="decimal_place_value_mul",
    problem_type="decimal_mul_dec_by_int_1dp",
)


# =============================================================================
# Stage 4.4.4: Decimal × Decimal (1dp × 1dp)
# Examples: 3.7 × 4.2, 1.5 × 2.8, 0.7 × 0.9
# =============================================================================

DECIMAL_MUL_4_4_4_CONFIG = StageConfig(
    stage_id="4.4.4",
    domain=Domain.DECIMALS,
    operation="decimal_multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.# × #.#  (e.g., 3.7 × 4.2)
            OperandShape(2, 1),  # ##.# × #.# (e.g., 12.5 × 3.7)
            OperandShape(2, 2),  # ##.# × ##.# (e.g., 12.5 × 23.4)
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        DifficultyTier(1.0, {"dp_a": 1, "dp_b": 1}),
    ),
    reasoning_strategy="decimal_place_value_mul",
    problem_type="decimal_mul_1dp_x_1dp",
)


# =============================================================================
# Stage 4.5.3: Decimal × Decimal (2dp × 1dp)
# Examples: 3.47 × 4.2, 12.53 × 0.7, 0.47 × 3.8
# =============================================================================

DECIMAL_MUL_4_5_3_CONFIG = StageConfig(
    stage_id="4.5.3",
    domain=Domain.DECIMALS,
    operation="decimal_multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.## × #.#  (e.g., 3.47 × 4.2)
            OperandShape(2, 1),  # ##.## × #.# (e.g., 12.53 × 3.7)
            OperandShape(2, 2),  # ##.## × ##.# (e.g., 12.53 × 23.4)
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        DifficultyTier(1.0, {"dp_a": 2, "dp_b": 1}),
    ),
    reasoning_strategy="decimal_place_value_mul",
    problem_type="decimal_mul_2dp_x_1dp",
)


# =============================================================================
# Stage 4.5.4: Decimal × Decimal (2dp × 2dp)
# Examples: 3.47 × 4.28, 12.53 × 0.75, 0.47 × 0.53
# =============================================================================

DECIMAL_MUL_4_5_4_CONFIG = StageConfig(
    stage_id="4.5.4",
    domain=Domain.DECIMALS,
    operation="decimal_multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.## × #.##  (e.g., 3.47 × 4.28)
            OperandShape(2, 1),  # ##.## × #.## (e.g., 12.53 × 3.47)
            OperandShape(2, 2),  # ##.## × ##.## (e.g., 12.53 × 23.47)
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        DifficultyTier(1.0, {"dp_a": 2, "dp_b": 2}),
    ),
    reasoning_strategy="decimal_place_value_mul",
    problem_type="decimal_mul_2dp_x_2dp",
)


# =============================================================================
# Stage 4.6.3: Decimal Multiplication (3 int digits, 1-2dp × 1-2dp)
# Examples: 345.7 × 12.3, 123.45 × 6.7, 345.6 × 7.89
# =============================================================================

DECIMAL_MUL_4_6_3_CONFIG = StageConfig(
    stage_id="4.6.3",
    domain=Domain.DECIMALS,
    operation="decimal_multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 1),  # ###.# × #.#    (e.g., 345.7 × 8.3)
            OperandShape(3, 2),  # ###.# × ##.#   (e.g., 345.7 × 12.3)
            OperandShape(3, 3),  # ###.# × ###.#  (e.g., 345.7 × 678.3)
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # Tier 1: 1dp × 1dp (0.00-0.40)
        DifficultyTier(
            threshold=0.4,
            params={"dp_a": 1, "dp_b": 1},
        ),
        # Tier 2: 2dp × 1dp (0.40-0.70)
        DifficultyTier(
            threshold=0.7,
            params={"dp_a": 2, "dp_b": 1},
        ),
        # Tier 3: 2dp × 2dp (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a": 2, "dp_b": 2},
        ),
    ),
    reasoning_strategy="decimal_place_value_mul",
    problem_type="decimal_mul_3int",
)


# =============================================================================
# Stage 4.7.3: Decimal Multiplication (4 int digits, 1-2dp × 1-2dp)
# Examples: 3456.7 × 12.3, 1234.56 × 6.7, 3456.78 × 7.89
# =============================================================================

DECIMAL_MUL_4_7_3_CONFIG = StageConfig(
    stage_id="4.7.3",
    domain=Domain.DECIMALS,
    operation="decimal_multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 1),  # ####.# × #.#    (e.g., 3456.7 × 8.3)
            OperandShape(4, 2),  # ####.# × ##.#   (e.g., 3456.7 × 12.3)
            OperandShape(4, 3),  # ####.# × ###.#  (e.g., 3456.7 × 678.3)
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # Tier 1: 1dp × 1dp (0.00-0.40)
        DifficultyTier(
            threshold=0.4,
            params={"dp_a": 1, "dp_b": 1},
        ),
        # Tier 2: 2dp × 1dp (0.40-0.70)
        DifficultyTier(
            threshold=0.7,
            params={"dp_a": 2, "dp_b": 1},
        ),
        # Tier 3: 2dp × 2dp (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a": 2, "dp_b": 2},
        ),
    ),
    reasoning_strategy="decimal_place_value_mul",
    problem_type="decimal_mul_4int",
)


# =============================================================================
# Stage 4.8.2: Large-Scale Mixed Decimal Multiplication (cross-scale, 1-3dp)
# Extreme int-digit mismatches. Tests generalization of dp-counting rule.
# Examples: 1234.5 × 0.789, 3456.12 × 0.07, 0.001 × 9999.9
# =============================================================================

DECIMAL_MUL_4_8_2_CONFIG = StageConfig(
    stage_id="4.8.2",
    domain=Domain.DECIMALS,
    operation="decimal_multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 1),  # ####.xxx × #.xxx   (large × small int part)
            OperandShape(4, 2),  # ####.xxx × ##.xxx
            OperandShape(3, 1),  # ###.xxx  × #.xxx
            OperandShape(1, 4),  # #.xxx    × ####.xxx (commuted extreme)
            OperandShape(1, 3),  # #.xxx    × ###.xxx
        ),
        is_commutative=False,  # Shapes already cover both orderings explicitly
    ),
    difficulty_tiers=(
        # Tier 1: 1dp × 1dp (0.00-0.35)
        DifficultyTier(
            threshold=0.35,
            params={"dp_a": 1, "dp_b": 1},
        ),
        # Tier 2: 2dp × 1-2dp (0.35-0.70)
        DifficultyTier(
            threshold=0.7,
            params={"dp_a_min": 1, "dp_a_max": 2, "dp_b_min": 1, "dp_b_max": 2},
        ),
        # Tier 3: 1-3dp × 1-3dp (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a_min": 1, "dp_a_max": 3, "dp_b_min": 1, "dp_b_max": 3},
        ),
    ),
    reasoning_strategy="decimal_place_value_mul",
    problem_type="decimal_mul_mixed_scale",
)
