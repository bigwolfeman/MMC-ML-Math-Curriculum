"""
olympiad_data.generators.config.arithmetic_stages.addition
==========================================================

Addition stage configurations for arithmetic generators.

Stages:
    - 2.1: 1-2 digit addition
    - 2.6: 3-digit addition
    - 2.8: 4-digit addition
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
    "ADDITION_2A_CONFIG",
    "ADDITION_2F_CONFIG",
    "ADDITION_2H_CONFIG",
]


# =============================================================================
# Stage 2.1: Addition (1-2 digits)
# =============================================================================

ADDITION_2A_CONFIG = StageConfig(
    stage_id="2.1",
    domain=Domain.ARITHMETIC,
    operation="addition",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # 2-digit + 2-digit (e.g., 47 + 38)
            OperandShape(2, 1),  # 2-digit + 1-digit (e.g., 47 + 8)
            OperandShape(1, 1),  # 1-digit + 1-digit (e.g., 7 + 8)
        ),
        is_commutative=True,  # Generate both a+b and b+a
    ),
    difficulty_tiers=(
        # Tier 1: Single digit, no carry possible (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "a_min": 1,
                "a_max": 4,
                "b_min": 1,
                "b_max": 4,
            },
        ),
        # Tier 2: Single digit, carry possible (0.25-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "a_min": 5,
                "a_max": 9,
                "b_min": 5,
                "b_max": 9,
            },
        ),
        # Tier 3: Two 2-digit numbers, smaller range (0.50-0.75)
        DifficultyTier(
            threshold=0.75,
            params={
                "a_min": 10,
                "a_max": 50,
                "b_min": 10,
                "b_max": 50,
            },
        ),
        # Tier 4: Full range (0.75-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "a_min": 0,
                "a_max": 99,
                "b_min": 0,
                "b_max": 99,
            },
        ),
    ),
    reasoning_strategy="carry_pattern",
    problem_type="addition_1_2_digit",
)


# =============================================================================
# Stage 2.6: Addition (3 digits)
# =============================================================================

ADDITION_2F_CONFIG = StageConfig(
    stage_id="2.6",
    domain=Domain.ARITHMETIC,
    operation="addition",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # 3-digit + 3-digit (e.g., 456 + 789)
            OperandShape(3, 2),  # 3-digit + 2-digit (e.g., 456 + 89)
            OperandShape(3, 1),  # 3-digit + 1-digit (e.g., 456 + 9)
        ),
        is_commutative=True,  # Generate both a+b and b+a
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "a_min": 100,
                "a_max": 300,
                "b_min": 1,
                "b_max": 300,
            },
        ),
        # Tier 2: Mid 3-digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "a_min": 250,
                "a_max": 600,
                "b_min": 1,
                "b_max": 600,
            },
        ),
        # Tier 3: Full 3-digit range (0.60-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "a_min": 500,
                "a_max": 999,
                "b_min": 1,
                "b_max": 999,
            },
        ),
    ),
    reasoning_strategy="carry_pattern",
    problem_type="addition_3digit",
)


# =============================================================================
# Stage 2.8: Addition (4 digits)
# =============================================================================

ADDITION_2H_CONFIG = StageConfig(
    stage_id="2.8",
    domain=Domain.ARITHMETIC,
    operation="addition",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),  # 4-digit + 4-digit (e.g., 4567 + 8901)
            OperandShape(4, 3),  # 4-digit + 3-digit (e.g., 4567 + 901)
            OperandShape(4, 2),  # 4-digit + 2-digit (e.g., 4567 + 91)
            OperandShape(4, 1),  # 4-digit + 1-digit (e.g., 4567 + 1)
        ),
        is_commutative=True,  # Generate both a+b and b+a
    ),
    difficulty_tiers=(
        # Tier 1: Lower 4-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "a_min": 1000,
                "a_max": 3000,
                "b_min": 1,
                "b_max": 3000,
            },
        ),
        # Tier 2: Mid 4-digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "a_min": 2500,
                "a_max": 6000,
                "b_min": 1,
                "b_max": 6000,
            },
        ),
        # Tier 3: Full 4-digit range (0.60-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "a_min": 5000,
                "a_max": 9999,
                "b_min": 1,
                "b_max": 9999,
            },
        ),
    ),
    reasoning_strategy="carry_pattern",
    problem_type="addition_4digit",
)
