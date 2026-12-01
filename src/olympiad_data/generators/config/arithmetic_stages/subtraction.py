"""
olympiad_data.generators.config.arithmetic_stages.subtraction
=============================================================

Subtraction stage configurations for arithmetic generators.

Stages:
    - 2.2: 1-2 digit subtraction
    - 2.7: 3-digit subtraction
    - 2.9: 4-digit subtraction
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
    "SUBTRACTION_2B_CONFIG",
    "SUBTRACTION_2G_CONFIG",
    "SUBTRACTION_2I_CONFIG",
]


# =============================================================================
# Stage 2.2: Subtraction (1-2 digits)
# =============================================================================

SUBTRACTION_2B_CONFIG = StageConfig(
    stage_id="2.2",
    domain=Domain.ARITHMETIC,
    operation="subtraction",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # 2-digit - 2-digit (e.g., 85 - 47)
            OperandShape(2, 1),  # 2-digit - 1-digit (e.g., 85 - 7)
            OperandShape(1, 1),  # 1-digit - 1-digit (e.g., 8 - 3)
        ),
        is_commutative=False,  # Must not swap to avoid negative results
    ),
    difficulty_tiers=(
        # Tier 1: Single digit, no borrow (0.00-0.25)
        DifficultyTier(
            threshold=0.25,
            params={
                "a_min": 1,
                "a_max": 4,
                "b_min": 1,
                "b_max": 4,
            },
        ),
        # Tier 2: Single digit, borrow possible (0.25-0.50)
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
    reasoning_strategy="borrow_pattern",
    problem_type="subtraction_1_2_digit",
)


# =============================================================================
# Stage 2.7: Subtraction (3 digits)
# =============================================================================

SUBTRACTION_2G_CONFIG = StageConfig(
    stage_id="2.7",
    domain=Domain.ARITHMETIC,
    operation="subtraction",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # 3-digit - 3-digit (e.g., 876 - 543)
            OperandShape(3, 2),  # 3-digit - 2-digit (e.g., 876 - 43)
            OperandShape(3, 1),  # 3-digit - 1-digit (e.g., 876 - 3)
        ),
        is_commutative=False,  # Must not swap to avoid negative results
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
    reasoning_strategy="borrow_pattern",
    problem_type="subtraction_3digit",
)


# =============================================================================
# Stage 2.9: Subtraction (4 digits)
# =============================================================================

SUBTRACTION_2I_CONFIG = StageConfig(
    stage_id="2.9",
    domain=Domain.ARITHMETIC,
    operation="subtraction",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),  # 4-digit - 4-digit (e.g., 8765 - 4321)
            OperandShape(4, 3),  # 4-digit - 3-digit (e.g., 8765 - 321)
            OperandShape(4, 2),  # 4-digit - 2-digit (e.g., 8765 - 21)
            OperandShape(4, 1),  # 4-digit - 1-digit (e.g., 8765 - 1)
        ),
        is_commutative=False,  # Must not swap to avoid negative results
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
    reasoning_strategy="borrow_pattern",
    problem_type="subtraction_4digit",
)
