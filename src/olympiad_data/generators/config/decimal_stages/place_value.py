"""
olympiad_data.generators.config.decimal_stages.place_value
==========================================================

Place value and conversion stage configurations for decimal generators.

Stages:
    - 4.1: Place value identification (ones, tenths, hundredths, thousandths)
    - 4.2: Fraction → decimal conversion (e.g., 3/4 → 0.75)
    - 4.3: Decimal → fraction conversion (e.g., 0.6 → 3/5)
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
    "DECIMAL_PLACE_VALUE_4_1_CONFIG",
    "DECIMAL_FRAC_TO_DEC_4_2_CONFIG",
    "DECIMAL_DEC_TO_FRAC_4_3_CONFIG",
]


# =============================================================================
# Stage 4.1: Decimal Place Value Identification
# Integer part digit count represents the number of integer digits;
# dp param in tiers specifies decimal places to show.
# =============================================================================

DECIMAL_PLACE_VALUE_4_1_CONFIG = StageConfig(
    stage_id="4.1",
    domain=Domain.DECIMALS,
    operation="decimal_place_value",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # #.# — 1 integer digit, 1 decimal place
            OperandShape(2, 2),  # ##.## — 2 integer digits, 2 decimal places
            OperandShape(3, 3),  # ###.### — 3 integer digits, 3 decimal places
        ),
        is_commutative=False,  # Not a binary operation
    ),
    difficulty_tiers=(
        # Tier 1: 1dp — identify tenths (0.00-0.33)
        DifficultyTier(
            threshold=0.33,
            params={
                "int_digits_min": 1,
                "int_digits_max": 2,
                "dp": 1,
            },
        ),
        # Tier 2: 2dp — identify tenths & hundredths (0.33-0.66)
        DifficultyTier(
            threshold=0.66,
            params={
                "int_digits_min": 1,
                "int_digits_max": 3,
                "dp": 2,
            },
        ),
        # Tier 3: 3dp — identify tenths, hundredths & thousandths (0.66-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "int_digits_min": 1,
                "int_digits_max": 4,
                "dp": 3,
            },
        ),
    ),
    reasoning_strategy="decimal_place_value",
    problem_type="decimal_place_value",
)


# =============================================================================
# Stage 4.2: Fraction → Decimal Conversion
# OperandShape(a, b): a = numerator digits, b = denominator digits
# =============================================================================
#
# NOTE: Stage 3.14 already teaches fraction->decimal, harder and terser. This
# easier/verbose second pass is intentional (redundant on purpose): the two
# reinforce each other, and each stands alone so the 3.x and 4.x blocks stay
# order-independent. Empirically a win. Don't de-duplicate.
# =============================================================================

DECIMAL_FRAC_TO_DEC_4_2_CONFIG = StageConfig(
    stage_id="4.2",
    domain=Domain.DECIMALS,
    operation="decimal_frac_to_dec",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # n/d where both are 1-digit (e.g., 3/4, 1/5)
            OperandShape(2, 1),  # 2-digit numerator, 1-digit denominator (e.g., 12/5)
            OperandShape(2, 2),  # 2-digit / 2-digit (e.g., 15/25)
        ),
        is_commutative=False,  # Numerator / denominator ordering is fixed
    ),
    difficulty_tiers=(
        # Tier 1: Simple unit fractions, terminating decimals (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "denominators": [2, 4, 5, 10],  # Always terminating
                "allow_improper": False,
            },
        ),
        # Tier 2: Common fractions, terminating decimals (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "denominators": [2, 4, 5, 8, 10, 20, 25],
                "allow_improper": False,
            },
        ),
        # Tier 3: Mixed denominators, may include simplification step (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "denominators": [2, 4, 5, 8, 10, 16, 20, 25, 50],
                "allow_improper": True,
            },
        ),
        # Tier 4: Full range including larger denominators (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "denominators": [2, 4, 5, 8, 10, 16, 20, 25, 40, 50, 100, 125, 200],
                "allow_improper": True,
            },
        ),
    ),
    reasoning_strategy="decimal_place_value",
    problem_type="decimal_frac_to_dec",
)


# =============================================================================
# Stage 4.3: Decimal → Fraction Conversion
# OperandShape(a, b): a = integer part digits, b = decimal place count
# =============================================================================

DECIMAL_DEC_TO_FRAC_4_3_CONFIG = StageConfig(
    stage_id="4.3",
    domain=Domain.DECIMALS,
    operation="decimal_dec_to_frac",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # 0.d — 1 decimal place (e.g., 0.5)
            OperandShape(1, 2),  # 0.dd — 2 decimal places (e.g., 0.75)
            OperandShape(2, 2),  # dd.dd — 2 integer, 2 decimal (e.g., 1.25)
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 1dp, no simplification needed (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "dp": 1,
                "requires_simplification": False,
            },
        ),
        # Tier 2: 1-2dp, simplification required (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "dp_min": 1,
                "dp_max": 2,
                "requires_simplification": True,
            },
        ),
        # Tier 3: 2-3dp, always requires simplification (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "dp_min": 2,
                "dp_max": 3,
                "requires_simplification": True,
            },
        ),
        # Tier 4: Full range, decimals may have non-obvious GCD (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "dp_min": 1,
                "dp_max": 3,
                "requires_simplification": True,
                "allow_improper_input": True,
            },
        ),
    ),
    reasoning_strategy="decimal_place_value",
    problem_type="decimal_dec_to_frac",
)
