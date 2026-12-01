"""
olympiad_data.generators.config.decimal_stages.pemdas
======================================================

PEMDAS / order-of-operations stage configurations for decimal generators.

Stages:
    - 4.10.1: +/- only, 3 operands, 1-2 int digits, 1dp
    - 4.10.2: ×/÷ only, 3 operands, 1-2 int digits, 1-2dp
    - 4.10.3: Mixed +×, 3 operands, 1-2 int digits, 1-2dp  (×-before-+)
    - 4.10.4: Mixed +-×÷, parentheses, 3 operands, 1-2 int digits, 1-2dp
    - 4.10.5: Full PEMDAS, 3-4 operands, 3-4 int digits, 1-2dp

PEMDAS configs use a simplified ShapeMatrix — OperandShape(2, 2) is a
placeholder since PEMDAS involves 3+ operands. Real complexity is encoded
in DifficultyTier params (num_ops, max_int_digits, max_dp, patterns).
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
    "DECIMAL_PEMDAS_4_10_1_CONFIG",
    "DECIMAL_PEMDAS_4_10_2_CONFIG",
    "DECIMAL_PEMDAS_4_10_3_CONFIG",
    "DECIMAL_PEMDAS_4_10_4_CONFIG",
    "DECIMAL_PEMDAS_4_10_5_CONFIG",
]


# Placeholder ShapeMatrix for PEMDAS stages (3+ operands, shape in params)
_PEMDAS_SMALL_SHAPE = ShapeMatrix(
    shapes=(OperandShape(2, 2),),
    is_commutative=False,
)

_PEMDAS_LARGE_SHAPE = ShapeMatrix(
    shapes=(OperandShape(4, 4),),
    is_commutative=False,
)


# =============================================================================
# Stage 4.10.1: Decimal PEMDAS — Addition/Subtraction Only, 3 Operands
# No precedence ambiguity; teaches left-to-right evaluation with decimals.
# Patterns: a + b + c, a + b - c, a - b + c, a - b - c
# Examples: 3.7 + 4.2 - 1.5, 12.5 - 3.8 + 7.4
# =============================================================================

DECIMAL_PEMDAS_4_10_1_CONFIG = StageConfig(
    stage_id="4.10.1",
    domain=Domain.DECIMALS,
    operation="decimal_pemdas",
    shape_matrix=_PEMDAS_SMALL_SHAPE,
    difficulty_tiers=(
        # Tier 1: 1dp, no carry/borrow ambiguity (0.00-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "num_ops": 2,       # 3 operands = 2 binary ops
                "max_int_digits": 2,
                "max_dp": 1,
                "patterns": ["a+b+c", "a+b-c", "a-b+c", "a-b-c"],
            },
        ),
        # Tier 2: 2dp, full +/- mix (0.50-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "num_ops": 2,
                "max_int_digits": 2,
                "max_dp": 2,
                "patterns": ["a+b+c", "a+b-c", "a-b+c", "a-b-c"],
            },
        ),
    ),
    reasoning_strategy="decimal_pemdas",
    problem_type="decimal_pemdas_add_sub",
)


# =============================================================================
# Stage 4.10.2: Decimal PEMDAS — Multiplication/Division Only, 3 Operands
# No precedence ambiguity; teaches chained ×/÷ with decimals.
# Patterns: a × b × c, a × b ÷ c, a ÷ b × c
# Examples: 2.5 × 3.0 × 1.2, 12.0 ÷ 2.5 × 3.0
# =============================================================================

DECIMAL_PEMDAS_4_10_2_CONFIG = StageConfig(
    stage_id="4.10.2",
    domain=Domain.DECIMALS,
    operation="decimal_pemdas",
    shape_matrix=_PEMDAS_SMALL_SHAPE,
    difficulty_tiers=(
        # Tier 1: 1dp, ×/÷ only (0.00-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "num_ops": 2,
                "max_int_digits": 2,
                "max_dp": 1,
                "patterns": ["a*b*c", "a*b/c", "a/b*c"],
            },
        ),
        # Tier 2: 2dp, ×/÷ only (0.50-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "num_ops": 2,
                "max_int_digits": 2,
                "max_dp": 2,
                "patterns": ["a*b*c", "a*b/c", "a/b*c"],
            },
        ),
    ),
    reasoning_strategy="decimal_pemdas",
    problem_type="decimal_pemdas_mul_div",
)


# =============================================================================
# Stage 4.10.3: Decimal PEMDAS — Mixed +/×, 3 Operands (× before +)
# The model must apply multiplication-before-addition precedence with decimals.
# Patterns: a + b × c, a × b + c, a - b × c, a × b - c
# Examples: 3.0 + 2.5 × 4.0, 1.5 × 3.0 + 2.0, 10.0 - 2.5 × 3.0
# =============================================================================

DECIMAL_PEMDAS_4_10_3_CONFIG = StageConfig(
    stage_id="4.10.3",
    domain=Domain.DECIMALS,
    operation="decimal_pemdas",
    shape_matrix=_PEMDAS_SMALL_SHAPE,
    difficulty_tiers=(
        # Tier 1: 1dp, × before + (0.00-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "num_ops": 2,
                "max_int_digits": 2,
                "max_dp": 1,
                "patterns": ["a+b*c", "a*b+c", "a-b*c", "a*b-c"],
            },
        ),
        # Tier 2: 2dp, × and ÷ before +/- (0.50-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "num_ops": 2,
                "max_int_digits": 2,
                "max_dp": 2,
                "patterns": ["a+b*c", "a*b+c", "a-b*c", "a*b-c",
                             "a+b/c", "a/b+c", "a-b/c", "a/b-c"],
            },
        ),
    ),
    reasoning_strategy="decimal_pemdas",
    problem_type="decimal_pemdas_mixed_prec",
)


# =============================================================================
# Stage 4.10.4: Decimal PEMDAS — Mixed +-×÷ with Parentheses, 3 Operands
# Parentheses override standard precedence. Model must evaluate inner first.
# Patterns: (a + b) × c, a × (b + c), (a - b) ÷ c, a ÷ (b + c)
# Examples: (3.0 + 2.5) × 4.0, 1.5 × (3.0 + 2.0), (10.0 - 2.5) ÷ 3.0
# =============================================================================

DECIMAL_PEMDAS_4_10_4_CONFIG = StageConfig(
    stage_id="4.10.4",
    domain=Domain.DECIMALS,
    operation="decimal_pemdas",
    shape_matrix=_PEMDAS_SMALL_SHAPE,
    difficulty_tiers=(
        # Tier 1: 1dp, parentheses with × (0.00-0.40)
        DifficultyTier(
            threshold=0.4,
            params={
                "num_ops": 2,
                "max_int_digits": 2,
                "max_dp": 1,
                "patterns": ["(a+b)*c", "a*(b+c)", "(a-b)*c", "a*(b-c)"],
            },
        ),
        # Tier 2: 2dp, parentheses with × and ÷ (0.40-0.70)
        DifficultyTier(
            threshold=0.7,
            params={
                "num_ops": 2,
                "max_int_digits": 2,
                "max_dp": 2,
                "patterns": ["(a+b)*c", "a*(b+c)", "(a-b)*c", "a*(b-c)",
                             "(a+b)/c", "a/(b+c)", "(a-b)/c"],
            },
        ),
        # Tier 3: 2dp, mixed patterns with and without parentheses (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "num_ops": 2,
                "max_int_digits": 2,
                "max_dp": 2,
                "patterns": ["(a+b)*c", "a*(b+c)", "(a-b)*c", "a*(b-c)",
                             "(a+b)/c", "a/(b+c)", "(a-b)/c",
                             "a+b*c", "a*b+c", "a-b*c"],
            },
        ),
    ),
    reasoning_strategy="decimal_pemdas",
    problem_type="decimal_pemdas_parentheses",
)


# =============================================================================
# Stage 4.10.5: Decimal PEMDAS — Full Order of Operations, 3-4 Operands,
#               3-4 Int Digits, 1-2dp
# Full mix of operators with and without parentheses at larger scale.
# This is the culmination of the decimal PEMDAS curriculum band.
# Examples: 123.4 + 56.7 × 8.9 - 12.3, (345.6 - 12.3) × 4.5 ÷ 6.0
# =============================================================================

DECIMAL_PEMDAS_4_10_5_CONFIG = StageConfig(
    stage_id="4.10.5",
    domain=Domain.DECIMALS,
    operation="decimal_pemdas",
    shape_matrix=_PEMDAS_LARGE_SHAPE,
    difficulty_tiers=(
        # Tier 1: 3 operands, 3 int digits, 1dp (0.00-0.40)
        DifficultyTier(
            threshold=0.4,
            params={
                "num_ops": 2,
                "max_int_digits": 3,
                "max_dp": 1,
                "patterns": ["a+b*c", "a*b+c", "(a+b)*c", "a*(b+c)",
                             "a-b*c", "a*b-c", "(a-b)*c"],
            },
        ),
        # Tier 2: 3-4 operands, 3 int digits, 2dp (0.40-0.70)
        DifficultyTier(
            threshold=0.7,
            params={
                "num_ops_min": 2,
                "num_ops_max": 3,
                "max_int_digits": 3,
                "max_dp": 2,
                "patterns": ["a+b*c-d", "a*(b+c)-d", "(a+b)*(c-d)",
                             "a*b+c*d", "a/b+c*d", "(a+b)/c+d"],
            },
        ),
        # Tier 3: 4 operands, 4 int digits, 1-2dp (0.70-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "num_ops_min": 3,
                "num_ops_max": 3,
                "max_int_digits": 4,
                "max_dp": 2,
                "patterns": ["a+b*c-d", "a*(b+c)-d", "(a+b)*(c-d)",
                             "a*b+c*d", "a/b+c*d", "(a+b)/c+d",
                             "a*(b-c/d)", "(a+b*c)/d"],
            },
        ),
    ),
    reasoning_strategy="decimal_pemdas",
    problem_type="decimal_pemdas_full",
)
