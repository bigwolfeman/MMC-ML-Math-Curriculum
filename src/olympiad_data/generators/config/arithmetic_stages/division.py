"""
olympiad_data.generators.config.arithmetic_stages.division
==========================================================

Division stage configurations for arithmetic generators.

Stages:
    - 2.4: 1-2 digit division
    - 2.11: 3-digit division
    - 2.13: 4-digit division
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
    "DIVISION_2D_CONFIG",
    "DIVISION_2K_CONFIG",
    "DIVISION_2K1_CONFIG",
    "DIVISION_2K2_CONFIG",
    "DIVISION_2K3_CONFIG",
    "DIVISION_2M_CONFIG",
]


# =============================================================================
# Stage 2.4: Division (1-2 digits)
# =============================================================================

DIVISION_2D_CONFIG = StageConfig(
    stage_id="2.4",
    domain=Domain.ARITHMETIC,
    operation="division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # 2-digit dividend (e.g., 56 / 7 = 8)
            OperandShape(2, 1),  # 2-digit dividend, 1-digit result
            OperandShape(1, 1),  # 1-digit dividend (e.g., 8 / 2 = 4)
        ),
        is_commutative=False,  # Division is NOT commutative (no b / a)
    ),
    difficulty_tiers=(
        # Tier 1: Easy division (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "divisor_min": 2,
                "divisor_max": 5,
                "quotient_min": 2,
                "quotient_max": 5,
            },
        ),
        # Tier 2: Full single digit (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "divisor_min": 2,
                "divisor_max": 9,
                "quotient_min": 2,
                "quotient_max": 9,
            },
        ),
        # Tier 3: Larger quotients (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "divisor_min": 2,
                "divisor_max": 9,
                "quotient_min": 5,
                "quotient_max": 12,
            },
        ),
        # Tier 4: 2-digit with larger divisors (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "divisor_min": 6,
                "divisor_max": 12,
                "quotient_min": 5,
                "quotient_max": 12,
            },
        ),
    ),
    reasoning_strategy="verify_factorization",
    problem_type="division_1_2_digit",
)


# =============================================================================
# Stage 2.11: Division (3 digits)
# =============================================================================

DIVISION_2K_CONFIG = StageConfig(
    stage_id="2.11",
    domain=Domain.ARITHMETIC,
    operation="division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # 3-digit dividend (e.g., 1080 / 360 = 3)
            OperandShape(3, 2),  # 3-digit dividend with 2-digit divisor
            OperandShape(3, 1),  # 3-digit dividend with 1-digit divisor
        ),
        is_commutative=False,  # Division is NOT commutative
    ),
    difficulty_tiers=(
        # For 3-digit division, difficulty doesn't change much
        # The _generate_division_pair method handles variety by varying divisor size
        DifficultyTier(
            threshold=1.0,
            params={},  # No specific params needed, handled by generator
        ),
    ),
    reasoning_strategy="verify_factorization",
    problem_type="multidigit_division_3digit",
)


# =============================================================================
# Stage 2.11.1: Division (3÷1 digits) - Sub-substage
# =============================================================================

DIVISION_2K1_CONFIG = StageConfig(
    stage_id="2.11.1",
    domain=Domain.ARITHMETIC,
    operation="division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 1),  # 3-digit dividend ÷ 1-digit divisor (e.g., 456 ÷ 7)
        ),
        is_commutative=False,  # Division is NOT commutative
    ),
    difficulty_tiers=(
        # For 3÷1, difficulty progression not critical - shape determines complexity
        DifficultyTier(1.0, {}),
    ),
    reasoning_strategy="verify_factorization",
    problem_type="division_3div1_substage",
)


# =============================================================================
# Stage 2.11.2: Division (3÷2 digits) - Sub-substage
# =============================================================================

DIVISION_2K2_CONFIG = StageConfig(
    stage_id="2.11.2",
    domain=Domain.ARITHMETIC,
    operation="division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 2),  # 3-digit dividend ÷ 2-digit divisor (e.g., 456 ÷ 78) - primary
            OperandShape(3, 1),  # 3-digit dividend ÷ 1-digit divisor (e.g., 456 ÷ 7) - review
        ),
        is_commutative=False,  # Division is NOT commutative
        weights=(0.85, 0.15),  # 85% new 3÷2, 15% review 3÷1
    ),
    difficulty_tiers=(
        # Shape-based generation - difficulty progression not critical
        DifficultyTier(1.0, {}),
    ),
    reasoning_strategy="verify_factorization",
    problem_type="division_3div2_substage",
)


# =============================================================================
# Stage 2.11.3: Division (3÷3 digits) - Sub-substage
# =============================================================================

DIVISION_2K3_CONFIG = StageConfig(
    stage_id="2.11.3",
    domain=Domain.ARITHMETIC,
    operation="division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # 3-digit dividend ÷ 3-digit divisor (e.g., 456 ÷ 789) - primary
            OperandShape(3, 2),  # 3-digit dividend ÷ 2-digit divisor (e.g., 456 ÷ 78) - review
            OperandShape(3, 1),  # 3-digit dividend ÷ 1-digit divisor (e.g., 456 ÷ 7) - review
        ),
        is_commutative=False,  # Division is NOT commutative
        weights=(0.70, 0.15, 0.15),  # 70% new 3÷3, 15% review 3÷2, 15% review 3÷1
    ),
    difficulty_tiers=(
        # Shape-based generation - difficulty progression not critical
        DifficultyTier(1.0, {}),
    ),
    reasoning_strategy="verify_factorization",
    problem_type="division_3div3_substage",
)


# =============================================================================
# Stage 2.13: Division (4 digits)
# =============================================================================

DIVISION_2M_CONFIG = StageConfig(
    stage_id="2.13",
    domain=Domain.ARITHMETIC,
    operation="division",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),  # 4-digit dividend ÷ 4-digit divisor
            OperandShape(4, 3),  # 4-digit dividend ÷ 3-digit divisor
            OperandShape(4, 2),  # 4-digit dividend with 2-digit divisor
            OperandShape(4, 1),  # 4-digit dividend with 1-digit divisor
        ),
        is_commutative=False,  # Division is NOT commutative
    ),
    difficulty_tiers=(
        # For 4-digit division, difficulty doesn't change much
        # The _generate_division_pair method handles variety by varying divisor size
        DifficultyTier(
            threshold=1.0,
            params={},  # No specific params needed, handled by generator
        ),
    ),
    reasoning_strategy="verify_factorization",
    problem_type="multidigit_division_4digit",
)
