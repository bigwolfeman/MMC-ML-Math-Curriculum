"""
olympiad_data.generators.config.decimal_stages.comparison
==========================================================

Comparison stage configurations for decimal generators.

Stages:
    - 4.9.1: Compare two decimals (same dp, >, <, =)
    - 4.9.2: Compare two decimals (mixed dp, ordering challenge)

Comparison is a binary relation, not commutative in the directionality sense,
but we do want both orderings (a > b AND b < a framed from both perspectives).
is_commutative=True here ensures the generator produces both "a ? b" and
"b ? a" phrasings, training the model on both directions of the relation.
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
    "DECIMAL_COMPARE_4_9_1_CONFIG",
    "DECIMAL_COMPARE_4_9_2_CONFIG",
]


# =============================================================================
# Stage 4.9.1: Decimal Comparison (same dp, 1-4 int digits)
# Model must correctly apply digit-by-digit comparison starting from
# the most significant position, crossing the decimal point.
# Examples: 3.7 vs 3.9, 12.50 vs 12.05, 0.700 vs 0.070
# =============================================================================

DECIMAL_COMPARE_4_9_1_CONFIG = StageConfig(
    stage_id="4.9.1",
    domain=Domain.DECIMALS,
    operation="decimal_comparison",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.ddd vs #.ddd (same int digits)
            OperandShape(2, 2),  # ##.ddd vs ##.ddd
            OperandShape(3, 3),  # ###.ddd vs ###.ddd
            OperandShape(4, 4),  # ####.ddd vs ####.ddd
        ),
        is_commutative=True,  # Generate both a ? b and b ? a phrasings
    ),
    difficulty_tiers=(
        # Tier 1: 1dp, same number of decimal places, obvious difference (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "dp": 1,
                "trailing_zeros": False,
                "close_values": False,
            },
        ),
        # Tier 2: 2dp, same dp, may differ only in tenths (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "dp": 2,
                "trailing_zeros": False,
                "close_values": False,
            },
        ),
        # Tier 3: 2-3dp, trailing zeros introduced (e.g., 0.700 vs 0.070) (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "dp_min": 2,
                "dp_max": 3,
                "trailing_zeros": True,
                "close_values": False,
            },
        ),
        # Tier 4: 1-3dp, close values (differ only in last dp) (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "dp_min": 1,
                "dp_max": 3,
                "trailing_zeros": True,
                "close_values": True,
            },
        ),
    ),
    reasoning_strategy="decimal_comparison",
    problem_type="decimal_compare_same_dp",
)


# =============================================================================
# Stage 4.9.2: Decimal Comparison (mixed dp, ordering challenge)
# The key challenge: 0.5 vs 0.50 vs 0.500 (all equal),
# and 0.5 vs 0.49 (must align decimal places to compare).
# Examples: 3.7 vs 3.70, 0.5 vs 0.49, 12.5 vs 12.50, 0.300 vs 0.3
# =============================================================================

DECIMAL_COMPARE_4_9_2_CONFIG = StageConfig(
    stage_id="4.9.2",
    domain=Domain.DECIMALS,
    operation="decimal_comparison",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.d* vs #.d* (mixed dp on same int digits)
            OperandShape(2, 2),  # ##.d* vs ##.d*
            OperandShape(3, 3),  # ###.d* vs ###.d*
            OperandShape(2, 1),  # ##.d* vs #.d*  (different int digit counts too)
            OperandShape(3, 2),  # ###.d* vs ##.d*
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # Tier 1: 1dp vs 2dp, always different values (0.00-0.33)
        DifficultyTier(
            threshold=0.33,
            params={
                "dp_a_min": 1,
                "dp_a_max": 1,
                "dp_b_min": 2,
                "dp_b_max": 2,
                "include_equal": False,
            },
        ),
        # Tier 2: 1-2dp vs 1-3dp, include equal cases (0.33-0.66)
        DifficultyTier(
            threshold=0.66,
            params={
                "dp_a_min": 1,
                "dp_a_max": 2,
                "dp_b_min": 1,
                "dp_b_max": 3,
                "include_equal": True,
            },
        ),
        # Tier 3: Full range 1-3dp vs 1-3dp, all cases (0.66-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "dp_a_min": 1,
                "dp_a_max": 3,
                "dp_b_min": 1,
                "dp_b_max": 3,
                "include_equal": True,
                "close_values": True,
            },
        ),
    ),
    reasoning_strategy="decimal_comparison",
    problem_type="decimal_compare_mixed_dp",
)
