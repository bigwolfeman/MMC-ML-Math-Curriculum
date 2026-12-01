"""
olympiad_data.generators.config.decimal_stages.addition
========================================================

Addition stage configurations for decimal generators.

Each stage represents a phase of the curriculum:
    - 4.4.1: Add, 1-2 int digits, 1dp
    - 4.5.1: Add, 1-2 int digits, 2dp
    - 4.6.1: Add, 3 int digits, 1-2dp
    - 4.7.1: Add, 4 int digits, 1-2dp
    - 4.8.1: Add/Sub mixed, extreme digit mismatches, 1-3dp

OperandShape convention for decimals:
    OperandShape(a, b) where a = integer-part digit count for operand a,
    b = integer-part digit count for operand b.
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
    "DECIMAL_ADD_4_4_1_CONFIG",
    "DECIMAL_ADD_4_5_1_CONFIG",
    "DECIMAL_ADD_4_6_1_CONFIG",
    "DECIMAL_ADD_4_7_1_CONFIG",
    "DECIMAL_ADD_SUB_MIXED_4_8_1_CONFIG",
]


# =============================================================================
# Stage 4.4.1: Decimal Addition (1-2 int digits, 1dp)
# Examples: 3.7 + 4.2, 12.5 + 7.8, 45.3 + 8.9
# =============================================================================

DECIMAL_ADD_4_4_1_CONFIG = StageConfig(
    stage_id="4.4.1",
    domain=Domain.DECIMALS,
    operation="decimal_addition",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.# + #.#  (e.g., 3.7 + 4.2)
            OperandShape(2, 2),  # ##.# + ##.# (e.g., 12.5 + 34.8)
            OperandShape(2, 1),  # ##.# + #.#  (e.g., 14.5 + 7.8)
        ),
        is_commutative=True,  # a + b and b + a both generated
    ),
    difficulty_tiers=(
        DifficultyTier(1.0, {"dp_a": 1, "dp_b": 1}),
    ),
    reasoning_strategy="decimal_carry",
    problem_type="decimal_add_1_2int_1dp",
)


# =============================================================================
# Stage 4.5.1: Decimal Addition (1-2 int digits, 2dp)
# Examples: 3.47 + 4.28, 12.53 + 7.89, 0.47 + 0.53
# =============================================================================

DECIMAL_ADD_4_5_1_CONFIG = StageConfig(
    stage_id="4.5.1",
    domain=Domain.DECIMALS,
    operation="decimal_addition",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.## + #.##  (e.g., 3.47 + 4.28)
            OperandShape(2, 2),  # ##.## + ##.## (e.g., 12.53 + 34.87)
            OperandShape(2, 1),  # ##.## + #.##  (e.g., 14.53 + 7.82)
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # Tier 1: Same dp on both operands (0.00-0.50)
        DifficultyTier(
            threshold=0.5,
            params={"dp_a": 2, "dp_b": 2},
        ),
        # Tier 2: Mixed dp (1dp + 2dp) — requires zero-padding (0.50-1.00)
        DifficultyTier(
            threshold=1.0,
            params={"dp_a_min": 1, "dp_a_max": 2, "dp_b_min": 1, "dp_b_max": 2},
        ),
    ),
    reasoning_strategy="decimal_carry",
    problem_type="decimal_add_1_2int_2dp",
)


# =============================================================================
# Stage 4.6.1: Decimal Addition (3 int digits, 1-2dp)
# Examples: 345.7 + 678.3, 123.45 + 456.78, 345.6 + 78.9
# =============================================================================

DECIMAL_ADD_4_6_1_CONFIG = StageConfig(
    stage_id="4.6.1",
    domain=Domain.DECIMALS,
    operation="decimal_addition",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # ###.# + ###.#  (e.g., 345.7 + 678.3)
            OperandShape(3, 2),  # ###.# + ##.#   (e.g., 345.7 + 89.2)
            OperandShape(3, 1),  # ###.# + #.#    (e.g., 345.7 + 8.9)
        ),
        is_commutative=True,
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
    reasoning_strategy="decimal_carry",
    problem_type="decimal_add_3int",
)


# =============================================================================
# Stage 4.7.1: Decimal Addition (4 int digits, 1-2dp)
# Examples: 3456.7 + 1234.5, 3456.78 + 1234.56, 3456.7 + 89.2
# =============================================================================

DECIMAL_ADD_4_7_1_CONFIG = StageConfig(
    stage_id="4.7.1",
    domain=Domain.DECIMALS,
    operation="decimal_addition",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),  # ####.# + ####.#  (e.g., 3456.7 + 1234.5)
            OperandShape(4, 3),  # ####.# + ###.#   (e.g., 3456.7 + 789.2)
            OperandShape(4, 2),  # ####.# + ##.#    (e.g., 3456.7 + 89.2)
            OperandShape(4, 1),  # ####.# + #.#     (e.g., 3456.7 + 8.9)
        ),
        is_commutative=True,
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
    reasoning_strategy="decimal_carry",
    problem_type="decimal_add_4int",
)


# =============================================================================
# Stage 4.8.1: Decimal Addition & Subtraction Mixed (extreme mismatches, 1-3dp)
# Trains the model on extreme digit-count mismatches and mixed add/sub in
# the same curriculum band. Provides cross-scale generalization.
# Examples: 1234.5 + 0.789, 3456.12 - 7.890, 1.234 + 9999.1
# =============================================================================

DECIMAL_ADD_SUB_MIXED_4_8_1_CONFIG = StageConfig(
    stage_id="4.8.1",
    domain=Domain.DECIMALS,
    operation="decimal_add_sub_mixed",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 1),  # ####.xxx + #.xxx   (extreme mismatch)
            OperandShape(4, 2),  # ####.xxx + ##.xxx
            OperandShape(3, 1),  # ###.xxx  + #.xxx
            OperandShape(1, 4),  # #.xxx    + ####.xxx (commuted extreme mismatch)
            OperandShape(1, 3),  # #.xxx    + ###.xxx
        ),
        is_commutative=False,  # Explicit mismatches, no auto-commute (shapes already cover both)
    ),
    difficulty_tiers=(
        # Tier 1: 1dp, addition only (0.00-0.35)
        DifficultyTier(
            threshold=0.35,
            params={
                "dp_a": 1,
                "dp_b": 1,
                "operations": ["add"],
            },
        ),
        # Tier 2: 1-2dp, addition and subtraction (0.35-0.70)
        DifficultyTier(
            threshold=0.7,
            params={
                "dp_a_min": 1,
                "dp_a_max": 2,
                "dp_b_min": 1,
                "dp_b_max": 2,
                "operations": ["add", "sub"],
            },
        ),
        # Tier 3: 1-3dp, full mixed (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "dp_a_min": 1,
                "dp_a_max": 3,
                "dp_b_min": 1,
                "dp_b_max": 3,
                "operations": ["add", "sub"],
            },
        ),
    ),
    reasoning_strategy="decimal_carry",
    problem_type="decimal_add_sub_mixed",
)
