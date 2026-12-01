"""
olympiad_data.generators.config.decimal_stages.negative
========================================================

Negative decimal stage configurations.

Stages:
    - 4.11.1: Negative decimal addition and subtraction
    - 4.11.2: Negative decimal multiplication and division
    - 4.11.3: Mixed operations with negative decimals (full generalization)

Sign rules are the primary new concept here. The model must apply
(+)×(−) = −, (−)×(−) = +, and sign-aware borrow/carry logic.

OperandShape convention:
    OperandShape(a, b) where a = integer-part digit count for |operand a|,
    b = integer-part digit count for |operand b|.
    Negative sign is applied at generation time per the params.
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
    "DECIMAL_NEG_ADD_SUB_4_11_1_CONFIG",
    "DECIMAL_NEG_MUL_DIV_4_11_2_CONFIG",
    "DECIMAL_NEG_MIXED_4_11_3_CONFIG",
]


# =============================================================================
# Stage 4.11.1: Negative Decimal Addition & Subtraction
# Four sign combinations: (+)+(+), (−)+(+), (+)+(−), (−)+(−)
# And subtraction: (+)−(+), (+)−(−), (−)−(+), (−)−(−)
# Examples: −3.7 + 4.2, 12.5 + (−7.8), −3.47 − 2.83
# =============================================================================

DECIMAL_NEG_ADD_SUB_4_11_1_CONFIG = StageConfig(
    stage_id="4.11.1",
    domain=Domain.DECIMALS,
    operation="decimal_negative_add_sub",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # ±#.# ± #.#   (1 int digit each)
            OperandShape(2, 2),  # ±##.# ± ##.#  (2 int digits each)
            OperandShape(2, 1),  # ±##.# ± #.#   (mixed int digits)
        ),
        is_commutative=True,  # Generate both a op b and b op a
    ),
    difficulty_tiers=(
        # Tier 1: 1dp, one operand negative, addition only (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "dp_a": 1,
                "dp_b": 1,
                "operations": ["add"],
                "sign_combos": ["pos_neg", "neg_pos"],  # One negative
            },
        ),
        # Tier 2: 1dp, both negatives possible, addition (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "dp_a": 1,
                "dp_b": 1,
                "operations": ["add"],
                "sign_combos": ["pos_pos", "pos_neg", "neg_pos", "neg_neg"],
            },
        ),
        # Tier 3: 1-2dp, subtraction introduced (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "dp_a_min": 1,
                "dp_a_max": 2,
                "dp_b_min": 1,
                "dp_b_max": 2,
                "operations": ["add", "sub"],
                "sign_combos": ["pos_pos", "pos_neg", "neg_pos", "neg_neg"],
            },
        ),
        # Tier 4: 1-2dp, full mix of add/sub with all sign combinations (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "dp_a_min": 1,
                "dp_a_max": 2,
                "dp_b_min": 1,
                "dp_b_max": 2,
                "operations": ["add", "sub"],
                "sign_combos": ["pos_pos", "pos_neg", "neg_pos", "neg_neg"],
                "int_digits_max": 3,
            },
        ),
    ),
    reasoning_strategy="decimal_negative",
    problem_type="decimal_neg_add_sub",
)


# =============================================================================
# Stage 4.11.2: Negative Decimal Multiplication & Division
# Sign rule: same signs → positive, opposite signs → negative.
# Examples: −3.7 × 4.2, (−2.5) × (−3.0), −12.6 ÷ 3.0, (−9.0) ÷ (−4.5)
# =============================================================================

DECIMAL_NEG_MUL_DIV_4_11_2_CONFIG = StageConfig(
    stage_id="4.11.2",
    domain=Domain.DECIMALS,
    operation="decimal_negative_mul_div",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # ±#.# × ±#.#   (1 int digit each)
            OperandShape(2, 1),  # ±##.# × ±#.#  (mixed int digits)
            OperandShape(2, 2),  # ±##.# × ±##.# (2 int digits each)
        ),
        is_commutative=True,  # Multiplication is commutative; division is not but
                               # shapes produce both orderings for mul
    ),
    difficulty_tiers=(
        # Tier 1: 1dp × 1dp, one operand negative, multiplication only (0.00-0.33)
        DifficultyTier(
            threshold=0.33,
            params={
                "dp_a": 1,
                "dp_b": 1,
                "operations": ["mul"],
                "sign_combos": ["pos_neg", "neg_pos"],
            },
        ),
        # Tier 2: 1dp × 1dp, all sign combos, multiplication (0.33-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "dp_a": 1,
                "dp_b": 1,
                "operations": ["mul"],
                "sign_combos": ["pos_pos", "pos_neg", "neg_pos", "neg_neg"],
            },
        ),
        # Tier 3: 1-2dp, division introduced (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "dp_a_min": 1,
                "dp_a_max": 2,
                "dp_b_min": 1,
                "dp_b_max": 2,
                "operations": ["mul", "div"],
                "sign_combos": ["pos_pos", "pos_neg", "neg_pos", "neg_neg"],
            },
        ),
        # Tier 4: 1dp, full mix, 2 int digits (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "dp_a_min": 1,
                "dp_a_max": 1,
                "dp_b_min": 1,
                "dp_b_max": 1,
                "operations": ["mul", "div"],
                "sign_combos": ["pos_pos", "pos_neg", "neg_pos", "neg_neg"],
                "int_digits_max": 2,
            },
        ),
    ),
    reasoning_strategy="decimal_negative",
    problem_type="decimal_neg_mul_div",
)


# =============================================================================
# Stage 4.11.3: Negative Decimal Mixed Operations (Full Generalization)
# Combines all operations (+, −, ×, ÷) with negative decimals, including
# PEMDAS precedence. The capstone of the decimal curriculum.
# Examples: −3.7 + 4.2 × (−1.5), (−12.5 − 3.8) ÷ (−2.5)
# =============================================================================

DECIMAL_NEG_MIXED_4_11_3_CONFIG = StageConfig(
    stage_id="4.11.3",
    domain=Domain.DECIMALS,
    operation="decimal_negative_mixed",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # Main shape placeholder — actual shape in params
            OperandShape(3, 2),  # Larger scale variants
        ),
        is_commutative=False,  # Explicit patterns in params control structure
    ),
    difficulty_tiers=(
        # Tier 1: 2 operands, 1-2 int digits, 1dp, +/- with negatives (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "num_ops": 1,
                "max_int_digits": 2,
                "max_dp": 1,
                "operations": ["add", "sub"],
                "sign_combos": ["pos_neg", "neg_pos", "neg_neg"],
                "patterns": ["a+b", "a-b"],
            },
        ),
        # Tier 2: 3 operands, 1-2 int digits, 1-2dp, +/-/× with negatives (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "num_ops": 2,
                "max_int_digits": 2,
                "max_dp": 2,
                "operations": ["add", "sub", "mul"],
                "sign_combos": ["pos_pos", "pos_neg", "neg_pos", "neg_neg"],
                "patterns": ["a+b*c", "a*b+c", "a-b*c", "(a+b)*c"],
            },
        ),
        # Tier 3: 3-4 operands, 2 int digits, 1dp, full ops with negatives (0.60-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "num_ops_min": 2,
                "num_ops_max": 3,
                "max_int_digits": 2,
                "max_dp": 1,
                "operations": ["add", "sub", "mul", "div"],
                "sign_combos": ["pos_pos", "pos_neg", "neg_pos", "neg_neg"],
                "patterns": ["a+b*c-d", "a*(b+c)-d", "(a+b)*(c-d)",
                             "a*b+c*d", "(a-b)/c+d", "-(a+b)*c"],
            },
        ),
    ),
    reasoning_strategy="decimal_negative",
    problem_type="decimal_neg_mixed",
)
