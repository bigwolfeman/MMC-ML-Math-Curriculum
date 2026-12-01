"""
olympiad_data.generators.config.arithmetic_stages.multiplication
================================================================

Multiplication stage configurations for arithmetic generators.

Stages:
    - 2.3: 1-2 digit multiplication (basic)
    - 2c2: 2x2 digit multiplication
    - 2c3: 3x1 digit multiplication
    - 2c4: 2x3 digit multiplication
    - 2.10: 3-digit multiplication
    - 2.12: 4-digit multiplication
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
    "MULTIPLICATION_2C_CONFIG",
    "MULTIPLICATION_2C2_CONFIG",
    "MULTIPLICATION_2C3_CONFIG",
    "MULTIPLICATION_2C4_CONFIG",
    "MULTIPLICATION_2J_CONFIG",
    "MULTIPLICATION_2J1_CONFIG",
    "MULTIPLICATION_2J2_CONFIG",
    "MULTIPLICATION_2J3_CONFIG",
    "MULTIPLICATION_2L_CONFIG",
    "MULTIPLICATION_2L1_CONFIG",
    "MULTIPLICATION_2L2_CONFIG",
    "MULTIPLICATION_2L3_CONFIG",
    "MULTIPLICATION_2L4_CONFIG",
]


# =============================================================================
# Stage 2.3: Multiplication (1-2 digits)
# =============================================================================

MULTIPLICATION_2C_CONFIG = StageConfig(
    stage_id="2.3",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # 2-digit x 2-digit (e.g., 12 x 15)
            OperandShape(2, 1),  # 2-digit x 1-digit (e.g., 12 x 5)
            OperandShape(1, 1),  # 1-digit x 1-digit (e.g., 7 x 8)
        ),
        is_commutative=True,  # Generate both axb and bxa
    ),
    difficulty_tiers=(
        # Tier 1: Easy times tables (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "a_min": 2,
                "a_max": 5,
                "b_min": 2,
                "b_max": 5,
            },
        ),
        # Tier 2: Full single digit (0.30-0.50)
        DifficultyTier(
            threshold=0.5,
            params={
                "a_min": 2,
                "a_max": 9,
                "b_min": 2,
                "b_max": 9,
            },
        ),
        # Tier 3: Small 2-digit x 1-digit (0.50-0.70)
        DifficultyTier(
            threshold=0.7,
            params={
                "a_min": 10,
                "a_max": 15,
                "b_min": 2,
                "b_max": 9,
            },
        ),
        # Tier 4: Larger 2-digit x 1-digit (0.70-0.90)
        DifficultyTier(
            threshold=0.9,
            params={
                "a_min": 10,
                "a_max": 25,
                "b_min": 2,
                "b_max": 9,
            },
        ),
        # Tier 5: Two 2-digit numbers (0.90-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "a_min": 10,
                "a_max": 20,
                "b_min": 10,
                "b_max": 20,
            },
        ),
    ),
    reasoning_strategy="distributive",
    problem_type="multiplication_1_2_digit",
)


# =============================================================================
# Stage 2c2: Multiplication (2x2 digits)
# =============================================================================

MULTIPLICATION_2C2_CONFIG = StageConfig(
    stage_id="2c2",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # 2-digit x 2-digit (e.g., 47 x 53)
        ),
        is_commutative=True,  # Generate both axb and bxa
    ),
    difficulty_tiers=(
        # Tier 1: Lower 2-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "a_min": 10,
                "a_max": 30,
                "b_min": 10,
                "b_max": 30,
            },
        ),
        # Tier 2: Mid 2-digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "a_min": 20,
                "a_max": 60,
                "b_min": 20,
                "b_max": 60,
            },
        ),
        # Tier 3: Higher 2-digit range (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "a_min": 40,
                "a_max": 80,
                "b_min": 40,
                "b_max": 80,
            },
        ),
        # Tier 4: Full 2-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "a_min": 10,
                "a_max": 99,
                "b_min": 10,
                "b_max": 99,
            },
        ),
    ),
    reasoning_strategy="distributive",
    problem_type="multiplication_2x2",
)


# =============================================================================
# Stage 2c3: Multiplication (3x1 digits)
# =============================================================================

MULTIPLICATION_2C3_CONFIG = StageConfig(
    stage_id="2c3",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 1),  # 3-digit x 1-digit (e.g., 456 x 7)
        ),
        is_commutative=True,  # Generate both axb and bxa
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit, smaller multiplier (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "a_min": 100,
                "a_max": 300,
                "b_min": 2,
                "b_max": 4,
            },
        ),
        # Tier 2: Mid 3-digit, mid multiplier (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "a_min": 200,
                "a_max": 600,
                "b_min": 3,
                "b_max": 6,
            },
        ),
        # Tier 3: Higher 3-digit, larger multiplier (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "a_min": 400,
                "a_max": 800,
                "b_min": 5,
                "b_max": 8,
            },
        ),
        # Tier 4: Full range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "a_min": 100,
                "a_max": 999,
                "b_min": 2,
                "b_max": 9,
            },
        ),
    ),
    reasoning_strategy="distributive",
    problem_type="multiplication_3x1",
)


# =============================================================================
# Stage 2c4: Multiplication (2x3 digits)
# =============================================================================

MULTIPLICATION_2C4_CONFIG = StageConfig(
    stage_id="2c4",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 3),  # 2-digit x 3-digit (e.g., 47 x 523)
        ),
        is_commutative=True,  # Generate both axb and bxa
    ),
    difficulty_tiers=(
        # Tier 1: Lower ranges (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "a_min": 10,
                "a_max": 30,
                "b_min": 100,
                "b_max": 300,
            },
        ),
        # Tier 2: Mid ranges (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "a_min": 20,
                "a_max": 50,
                "b_min": 200,
                "b_max": 500,
            },
        ),
        # Tier 3: Higher ranges (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "a_min": 30,
                "a_max": 70,
                "b_min": 300,
                "b_max": 700,
            },
        ),
        # Tier 4: Full range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "a_min": 10,
                "a_max": 99,
                "b_min": 100,
                "b_max": 999,
            },
        ),
    ),
    reasoning_strategy="distributive",
    problem_type="multiplication_2x3",
)


# =============================================================================
# Stage 2.10: Multiplication (3 digits)
# =============================================================================

MULTIPLICATION_2J_CONFIG = StageConfig(
    stage_id="2.10",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # 3-digit x 3-digit (e.g., 456 x 789)
            OperandShape(3, 2),  # 3-digit x 2-digit (e.g., 456 x 89)
            OperandShape(3, 1),  # 3-digit x 1-digit (e.g., 456 x 9)
        ),
        is_commutative=True,  # Generate both axb and bxa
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
                "a_min": 100,
                "a_max": 500,
                "b_min": 1,
                "b_max": 500,
            },
        ),
        # Tier 3: Higher 3-digit range (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "a_min": 200,
                "a_max": 700,
                "b_min": 1,
                "b_max": 700,
            },
        ),
        # Tier 4: Full 3-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "a_min": 100,
                "a_max": 999,
                "b_min": 1,
                "b_max": 999,
            },
        ),
    ),
    reasoning_strategy="distributive",
    problem_type="multiplication_3digit",
)


# =============================================================================
# Stage 2.10.1: Multiplication (3×1 digits) - Sub-substage
# =============================================================================

MULTIPLICATION_2J1_CONFIG = StageConfig(
    stage_id="2.10.1",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 1),  # 3-digit × 1-digit (e.g., 456 × 7)
        ),
        is_commutative=True,  # Also generates 1×3 (e.g., 7 × 456)
    ),
    difficulty_tiers=(
        DifficultyTier(0.3, {"a_min": 100, "a_max": 300, "b_min": 2, "b_max": 4}),
        DifficultyTier(0.6, {"a_min": 200, "a_max": 600, "b_min": 3, "b_max": 6}),
        DifficultyTier(0.8, {"a_min": 400, "a_max": 800, "b_min": 5, "b_max": 8}),
        DifficultyTier(1.0, {"a_min": 100, "a_max": 999, "b_min": 2, "b_max": 9}),
    ),
    reasoning_strategy="place_value_multiplication",
    problem_type="multiplication_3x1_substage",
)


# =============================================================================
# Stage 2.10.2: Multiplication (3×2 digits) - Sub-substage
# =============================================================================

MULTIPLICATION_2J2_CONFIG = StageConfig(
    stage_id="2.10.2",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 2),  # 3-digit × 2-digit (e.g., 456 × 78) - primary
            OperandShape(3, 1),  # 3-digit × 1-digit (e.g., 456 × 7) - review
        ),
        is_commutative=True,
        weights=(0.85, 0.15),  # 85% new 3×2, 15% review 3×1
    ),
    difficulty_tiers=(
        DifficultyTier(0.3, {"a_min": 100, "a_max": 300, "b_min": 10, "b_max": 30}),
        DifficultyTier(0.6, {"a_min": 200, "a_max": 500, "b_min": 20, "b_max": 50}),
        DifficultyTier(0.8, {"a_min": 300, "a_max": 700, "b_min": 30, "b_max": 70}),
        DifficultyTier(1.0, {"a_min": 100, "a_max": 999, "b_min": 10, "b_max": 99}),
    ),
    reasoning_strategy="place_value_multiplication",
    problem_type="multiplication_3x2_substage",
)


# =============================================================================
# Stage 2.10.3: Multiplication (3×3 digits) - Sub-substage
# =============================================================================

MULTIPLICATION_2J3_CONFIG = StageConfig(
    stage_id="2.10.3",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # 3-digit × 3-digit (e.g., 456 × 789) - primary
            OperandShape(3, 2),  # 3-digit × 2-digit (e.g., 456 × 78) - review
            OperandShape(3, 1),  # 3-digit × 1-digit (e.g., 456 × 7) - review
        ),
        is_commutative=True,
        weights=(0.70, 0.15, 0.15),  # 70% new 3×3, 15% review 3×2, 15% review 3×1
    ),
    difficulty_tiers=(
        DifficultyTier(0.3, {"a_min": 100, "a_max": 300, "b_min": 100, "b_max": 300}),
        DifficultyTier(0.6, {"a_min": 100, "a_max": 500, "b_min": 100, "b_max": 500}),
        DifficultyTier(0.8, {"a_min": 200, "a_max": 700, "b_min": 200, "b_max": 700}),
        DifficultyTier(1.0, {"a_min": 100, "a_max": 999, "b_min": 100, "b_max": 999}),
    ),
    reasoning_strategy="place_value_multiplication",
    problem_type="multiplication_3x3_substage",
)


# =============================================================================
# Stage 2.12: Multiplication (4 digits)
# =============================================================================

MULTIPLICATION_2L_CONFIG = StageConfig(
    stage_id="2.12",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),  # 4-digit x 4-digit (e.g., 4567 x 8901)
            OperandShape(4, 3),  # 4-digit x 3-digit (e.g., 4567 x 901)
            OperandShape(4, 2),  # 4-digit x 2-digit (e.g., 4567 x 91)
            OperandShape(4, 1),  # 4-digit x 1-digit (e.g., 4567 x 9)
        ),
        is_commutative=True,  # Generate both axb and bxa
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
                "a_min": 1000,
                "a_max": 5000,
                "b_min": 1,
                "b_max": 5000,
            },
        ),
        # Tier 3: Higher 4-digit range (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "a_min": 2000,
                "a_max": 7000,
                "b_min": 1,
                "b_max": 7000,
            },
        ),
        # Tier 4: Full 4-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "a_min": 1000,
                "a_max": 9999,
                "b_min": 1,
                "b_max": 9999,
            },
        ),
    ),
    reasoning_strategy="distributive",
    problem_type="multiplication_4digit",
)


# =============================================================================
# Stage 2.12.1: Multiplication (4×1 digits) - Sub-substage
# =============================================================================

MULTIPLICATION_2L1_CONFIG = StageConfig(
    stage_id="2.12.1",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 1),  # 4-digit × 1-digit (e.g., 4567 × 7)
        ),
        is_commutative=True,  # Also generates 1×4 (e.g., 7 × 4567)
    ),
    difficulty_tiers=(
        DifficultyTier(0.3, {"a_min": 1000, "a_max": 3000, "b_min": 2, "b_max": 4}),
        DifficultyTier(0.6, {"a_min": 2000, "a_max": 6000, "b_min": 3, "b_max": 6}),
        DifficultyTier(0.8, {"a_min": 4000, "a_max": 8000, "b_min": 5, "b_max": 8}),
        DifficultyTier(1.0, {"a_min": 1000, "a_max": 9999, "b_min": 2, "b_max": 9}),
    ),
    reasoning_strategy="place_value_multiplication",
    problem_type="multiplication_4x1_substage",
)


# =============================================================================
# Stage 2.12.2: Multiplication (4×2 digits) - Sub-substage
# =============================================================================

MULTIPLICATION_2L2_CONFIG = StageConfig(
    stage_id="2.12.2",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 2),  # 4-digit × 2-digit (e.g., 4567 × 78) - primary
            OperandShape(4, 1),  # 4-digit × 1-digit (e.g., 4567 × 7) - review
        ),
        is_commutative=True,
        weights=(0.85, 0.15),  # 85% new 4×2, 15% review 4×1
    ),
    difficulty_tiers=(
        DifficultyTier(0.3, {"a_min": 1000, "a_max": 3000, "b_min": 10, "b_max": 30}),
        DifficultyTier(0.6, {"a_min": 2000, "a_max": 5000, "b_min": 20, "b_max": 50}),
        DifficultyTier(0.8, {"a_min": 3000, "a_max": 7000, "b_min": 30, "b_max": 70}),
        DifficultyTier(1.0, {"a_min": 1000, "a_max": 9999, "b_min": 10, "b_max": 99}),
    ),
    reasoning_strategy="place_value_multiplication",
    problem_type="multiplication_4x2_substage",
)


# =============================================================================
# Stage 2.12.3: Multiplication (4×3 digits) - Sub-substage
# =============================================================================

MULTIPLICATION_2L3_CONFIG = StageConfig(
    stage_id="2.12.3",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 3),  # 4-digit × 3-digit (e.g., 4567 × 789) - primary
            OperandShape(4, 2),  # 4-digit × 2-digit (e.g., 4567 × 78) - review
            OperandShape(4, 1),  # 4-digit × 1-digit (e.g., 4567 × 7) - review
        ),
        is_commutative=True,
        weights=(0.70, 0.15, 0.15),  # 70% new 4×3, 15% review 4×2, 15% review 4×1
    ),
    difficulty_tiers=(
        DifficultyTier(0.3, {"a_min": 1000, "a_max": 3000, "b_min": 100, "b_max": 300}),
        DifficultyTier(0.6, {"a_min": 1000, "a_max": 5000, "b_min": 100, "b_max": 500}),
        DifficultyTier(0.8, {"a_min": 2000, "a_max": 7000, "b_min": 200, "b_max": 700}),
        DifficultyTier(1.0, {"a_min": 1000, "a_max": 9999, "b_min": 100, "b_max": 999}),
    ),
    reasoning_strategy="place_value_multiplication",
    problem_type="multiplication_4x3_substage",
)


# =============================================================================
# Stage 2.12.4: Multiplication (4×4 digits) - Sub-substage
# =============================================================================

MULTIPLICATION_2L4_CONFIG = StageConfig(
    stage_id="2.12.4",
    domain=Domain.ARITHMETIC,
    operation="multiplication",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),  # 4-digit × 4-digit (e.g., 4567 × 8901) - primary
            OperandShape(4, 3),  # 4-digit × 3-digit (e.g., 4567 × 789) - review
            OperandShape(4, 2),  # 4-digit × 2-digit (e.g., 4567 × 78) - review
            OperandShape(4, 1),  # 4-digit × 1-digit (e.g., 4567 × 7) - review
        ),
        is_commutative=True,
        weights=(0.60, 0.20, 0.10, 0.10),  # 60% new 4×4, 20% review 4×3, 10% review 4×2, 10% review 4×1
    ),
    difficulty_tiers=(
        DifficultyTier(0.3, {"a_min": 1000, "a_max": 3000, "b_min": 1000, "b_max": 3000}),
        DifficultyTier(0.6, {"a_min": 1000, "a_max": 5000, "b_min": 1000, "b_max": 5000}),
        DifficultyTier(0.8, {"a_min": 2000, "a_max": 7000, "b_min": 2000, "b_max": 7000}),
        DifficultyTier(1.0, {"a_min": 1000, "a_max": 9999, "b_min": 1000, "b_max": 9999}),
    ),
    reasoning_strategy="place_value_multiplication",
    problem_type="multiplication_4x4_substage",
)
