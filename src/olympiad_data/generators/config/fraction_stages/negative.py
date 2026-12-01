"""
olympiad_data.generators.config.fraction_stages.negative
========================================================

Negative fraction stage configurations (3.15.1-3.15.4).

These stages introduce signed fractions following the X.N.X pattern
for quick negative onboarding.

Stages:
    - 3.15.1: Negative Fraction Add/Sub (denom 2-20)
    - 3.15.2: Negative Fraction Mul/Div (denom 2-20)
    - 3.15.3.1: Negative Fraction Mixed Ops — 2-op, small denoms (2-10)
    - 3.15.3.2: Negative Fraction Mixed Ops — 2-op, larger denoms (2-20)
    - 3.15.3.3: Negative Fraction Mixed Ops — 3-op (denom 2-20)
    - 3.15.4: Negative Fraction Comparison (denom 2-50)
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
    "NEGATIVE_FRACTION_ADD_SUB_CONFIG",
    "NEGATIVE_FRACTION_MUL_DIV_CONFIG",
    "NEGATIVE_FRACTION_MIXED_2OP_SMALL_CONFIG",
    "NEGATIVE_FRACTION_MIXED_2OP_CONFIG",
    "NEGATIVE_FRACTION_MIXED_3OP_CONFIG",
    "NEGATIVE_FRACTION_COMPARISON_CONFIG",
]


# =============================================================================
# Stage 3.15.1: Negative Fraction Add/Sub (denom 2-20)
# =============================================================================

NEGATIVE_FRACTION_ADD_SUB_CONFIG = StageConfig(
    stage_id="3.15.1",
    domain=Domain.FRACTIONS,
    operation="negative_fraction_add_sub",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # -#/# + #/# or #/# - (-#/#)
            OperandShape(1, 2),  # -#/## + #/## for larger denoms
        ),
        is_commutative=False,  # Sign placement matters
        weights=(0.8, 0.2),  # Focus on single-digit denominators
    ),
    difficulty_tiers=(
        # Tier 1: Same denominator, simple signs (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "denom_min": 2,
                "denom_max": 6,
                "sign_patterns": ["neg_pos", "pos_neg"],  # One negative operand
                "same_denom": True,
            },
        ),
        # Tier 2: Same denominator, both signs (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "sign_patterns": ["neg_pos", "pos_neg", "neg_neg"],
                "same_denom": True,
            },
        ),
        # Tier 3: Different denominators (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "denom_min": 2,
                "denom_max": 15,
                "sign_patterns": ["neg_pos", "pos_neg", "neg_neg"],
                "same_denom": False,
            },
        ),
        # Tier 4: Full range (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 20,
                "sign_patterns": ["neg_pos", "pos_neg", "neg_neg"],
                "same_denom": False,
            },
        ),
    ),
    reasoning_strategy="negative_fraction_sign",
    problem_type="negative_fraction_add_sub",
)


# =============================================================================
# Stage 3.15.2: Negative Fraction Mul/Div (denom 2-20)
# =============================================================================

NEGATIVE_FRACTION_MUL_DIV_CONFIG = StageConfig(
    stage_id="3.15.2",
    domain=Domain.FRACTIONS,
    operation="negative_fraction_mul_div",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # -#/# * #/# or -#/# / #/#
            OperandShape(1, 2),  # Larger denominators
        ),
        is_commutative=False,  # Division not commutative
        weights=(0.8, 0.2),
    ),
    difficulty_tiers=(
        # Tier 1: Single negative, simple denominators (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 2,
                "denom_max": 6,
                "sign_patterns": ["neg_pos", "pos_neg"],
            },
        ),
        # Tier 2: Both negative possible (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "sign_patterns": ["neg_pos", "pos_neg", "neg_neg"],
            },
        ),
        # Tier 3: Medium denominators (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denom_min": 2,
                "denom_max": 15,
                "sign_patterns": ["neg_pos", "pos_neg", "neg_neg"],
            },
        ),
        # Tier 4: Full range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 20,
                "sign_patterns": ["neg_pos", "pos_neg", "neg_neg"],
            },
        ),
    ),
    reasoning_strategy="negative_sign_rule",
    problem_type="negative_fraction_mul_div",
)


# =============================================================================
# Stage 3.15.3.1: Negative Fraction Mixed — 2-op, small denoms (2-10)
# =============================================================================

NEGATIVE_FRACTION_MIXED_2OP_SMALL_CONFIG = StageConfig(
    stage_id="3.15.3.1",
    domain=Domain.FRACTIONS,
    operation="negative_fraction_mixed",
    shape_matrix=ShapeMatrix(
        shapes=(OperandShape(1, 1),),
        is_commutative=False,
    ),
    difficulty_tiers=(
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 2,
                "denom_max": 5,
                "num_operations": 2,
                "negative_prob": 0.4,
            },
        ),
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 2,
                "denom_max": 7,
                "num_operations": 2,
                "negative_prob": 0.4,
            },
        ),
        DifficultyTier(
            threshold=0.85,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "num_operations": 2,
                "negative_prob": 0.5,
            },
        ),
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "num_operations": 2,
                "negative_prob": 0.5,
            },
        ),
    ),
    reasoning_strategy="negative_fraction_pemdas",
    problem_type="negative_fraction_mixed_2op_small",
)


# =============================================================================
# Stage 3.15.3.2: Negative Fraction Mixed — 2-op, larger denoms (2-20)
# =============================================================================

NEGATIVE_FRACTION_MIXED_2OP_CONFIG = StageConfig(
    stage_id="3.15.3.2",
    domain=Domain.FRACTIONS,
    operation="negative_fraction_mixed",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),
            OperandShape(1, 2),
        ),
        is_commutative=False,
        weights=(0.5, 0.5),
    ),
    difficulty_tiers=(
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "num_operations": 2,
                "negative_prob": 0.4,
            },
        ),
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 2,
                "denom_max": 15,
                "num_operations": 2,
                "negative_prob": 0.5,
            },
        ),
        DifficultyTier(
            threshold=0.85,
            params={
                "denom_min": 2,
                "denom_max": 20,
                "num_operations": 2,
                "negative_prob": 0.5,
            },
        ),
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 20,
                "num_operations": 2,
                "negative_prob": 0.5,
            },
        ),
    ),
    reasoning_strategy="negative_fraction_pemdas",
    problem_type="negative_fraction_mixed_2op",
)


# =============================================================================
# Stage 3.15.3.3: Negative Fraction Mixed — 3-op (denom 2-20)
# =============================================================================

NEGATIVE_FRACTION_MIXED_3OP_CONFIG = StageConfig(
    stage_id="3.15.3.3",
    domain=Domain.FRACTIONS,
    operation="negative_fraction_mixed",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),
            OperandShape(1, 2),
        ),
        is_commutative=False,
        weights=(0.5, 0.5),
    ),
    difficulty_tiers=(
        DifficultyTier(
            threshold=0.3,
            params={
                "denom_min": 2,
                "denom_max": 7,
                "num_operations": 3,
                "negative_prob": 0.4,
            },
        ),
        DifficultyTier(
            threshold=0.6,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "num_operations": 3,
                "negative_prob": 0.5,
            },
        ),
        DifficultyTier(
            threshold=0.85,
            params={
                "denom_min": 2,
                "denom_max": 15,
                "num_operations": 3,
                "negative_prob": 0.5,
            },
        ),
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 20,
                "num_operations": 3,
                "negative_prob": 0.5,
            },
        ),
    ),
    reasoning_strategy="negative_fraction_pemdas",
    problem_type="negative_fraction_mixed_3op",
)


# =============================================================================
# Stage 3.15.4: Negative Fraction Comparison (denom 2-50)
# =============================================================================

NEGATIVE_FRACTION_COMPARISON_CONFIG = StageConfig(
    stage_id="3.15.4",
    domain=Domain.FRACTIONS,
    operation="negative_fraction_comparison",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # -#/# vs #/# or -#/# vs -#/#
            OperandShape(1, 2),  # Larger denominators
        ),
        is_commutative=False,  # Comparison order matters
        weights=(0.7, 0.3),
    ),
    difficulty_tiers=(
        # Tier 1: neg vs pos (trivial) (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "denom_min": 2,
                "denom_max": 10,
                "sign_patterns": ["neg_pos"],  # Negative always less than positive
                "comparison_ops": ["<", ">"],
            },
        ),
        # Tier 2: neg vs neg (requires magnitude comparison) (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "denom_min": 2,
                "denom_max": 20,
                "sign_patterns": ["neg_pos", "neg_neg"],
                "comparison_ops": ["<", ">", "="],
            },
        ),
        # Tier 3: All patterns (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "denom_min": 2,
                "denom_max": 35,
                "sign_patterns": ["neg_pos", "pos_neg", "neg_neg"],
                "comparison_ops": ["<", ">", "<=", ">=", "="],
            },
        ),
        # Tier 4: Full range (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denom_min": 2,
                "denom_max": 50,
                "sign_patterns": ["neg_pos", "pos_neg", "neg_neg"],
                "comparison_ops": ["<", ">", "<=", ">=", "=", "!="],
            },
        ),
    ),
    reasoning_strategy="negative_comparison",
    problem_type="negative_fraction_comparison",
)
