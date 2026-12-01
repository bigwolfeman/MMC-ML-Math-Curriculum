"""
olympiad_data.generators.config.arithmetic_stages.other
=======================================================

Other arithmetic stage configurations: modulus, comparison, mixed, and negative ops.

Stages:
    - 2.5: Modulus (1-2 digits)
    - 2.14: Mixed add/sub operations (3-4 digits)
    - 2.14: Mixed all ops (3 digits)
    - 2.15: Mixed all ops (4 digits)
    - 2.20-2.23: Comparison (2-8 digits)
    - 2.24-2.26: Negative number operations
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
    "MODULUS_2E_CONFIG",
    # PEMDAS/Order of Operations configs for curriculum stages 2.16-2.19
    "PEMDAS_1_2_DIGIT_CONFIG",
    "PEMDAS_1_2_DIGIT_1_CONFIG",  # Substage 2.16.1
    "PEMDAS_1_2_DIGIT_2_CONFIG",  # Substage 2.16.2
    "PEMDAS_1_2_DIGIT_3_CONFIG",  # Substage 2.16.3
    "PEMDAS_3_4_DIGIT_CONFIG",
    "PEMDAS_3_4_DIGIT_1_CONFIG",
    "PEMDAS_3_4_DIGIT_2_CONFIG",
    "PEMDAS_3_4_DIGIT_3_CONFIG",
    "PEMDAS_3_4_DIGIT_4_CONFIG",
    "PEMDAS_3_4_DIGIT_5_CONFIG",
    "PEMDAS_5_6_DIGIT_CONFIG",
    "PEMDAS_5_6_DIGIT_1_CONFIG",
    "PEMDAS_5_6_DIGIT_2_CONFIG",
    "PEMDAS_5_6_DIGIT_3_CONFIG",
    "PEMDAS_7_8_DIGIT_CONFIG",
    # Comparison configs for curriculum stages 2u-2x (2.20-2.23)
    "COMPARISON_2U_CONFIG",
    "COMPARISON_2V_CONFIG",
    "COMPARISON_2W_CONFIG",
    "COMPARISON_2X_CONFIG",
    "MIXED_2N_CONFIG",
    "MIXED_ALL_OPS_3DIGIT_CONFIG",
    "MIXED_ALL_OPS_4DIGIT_CONFIG",
    "NEGATIVE_ADD_SUB_2S_CONFIG",
    "NEGATIVE_MUL_DIV_2T_CONFIG",
    "NEGATIVE_COMPARISON_2U_CONFIG",
]


# =============================================================================
# Stage 2.5: Modulus (1-2 digits)
# =============================================================================

MODULUS_2E_CONFIG = StageConfig(
    stage_id="2.5",
    domain=Domain.ARITHMETIC,
    operation="modulus",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # 2-digit mod 2-digit (e.g., 47 % 13)
            OperandShape(2, 1),  # 2-digit mod 1-digit (e.g., 47 % 5)
            OperandShape(1, 1),  # 1-digit mod 1-digit (e.g., 7 % 5)
        ),
        is_commutative=False,  # Modulus is not commutative
    ),
    difficulty_tiers=(
        # Tier 1: Small numbers (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "dividend_min": 5,
                "dividend_max": 20,
                "divisor_min": 2,
                "divisor_max": 5,
            },
        ),
        # Tier 2: Medium numbers (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "dividend_min": 10,
                "dividend_max": 50,
                "divisor_min": 3,
                "divisor_max": 8,
            },
        ),
        # Tier 3: Larger numbers (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "dividend_min": 20,
                "dividend_max": 70,
                "divisor_min": 4,
                "divisor_max": 10,
            },
        ),
        # Tier 4: Full range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "dividend_min": 50,
                "dividend_max": 99,
                "divisor_min": 5,
                "divisor_max": 15,
            },
        ),
    ),
    reasoning_strategy="modulus_decompose",
    problem_type="modulus_1_2_digit",
)


# =============================================================================
# Stage 2.16: PEMDAS/Order of Operations (1-2 digits)
# =============================================================================

PEMDAS_1_2_DIGIT_CONFIG = StageConfig(
    stage_id="2.16",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    # PEMDAS uses pattern-based generation with multiple operands
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # Single-digit operands
            OperandShape(2, 2),  # Two-digit operands
            OperandShape(1, 2),  # Mixed single and two-digit
            OperandShape(2, 1),
        ),
        is_commutative=True,  # Expressions can be varied
    ),
    difficulty_tiers=(
        # Tier 1: Simple expressions (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "operand_min": 1,
                "operand_max": 9,
                "mul_operand_max": 5,  # Smaller for multiplication to control results
                "div_operand_max": 9,  # For divisor selection
                "num_operations": 2,  # a + b * c style
            },
        ),
        # Tier 2: Medium complexity (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "operand_min": 1,
                "operand_max": 20,
                "mul_operand_max": 9,
                "div_operand_max": 9,
                "num_operations": 2,
            },
        ),
        # Tier 3: Higher complexity (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "operand_min": 5,
                "operand_max": 50,
                "mul_operand_max": 12,
                "div_operand_max": 12,
                "num_operations": 3,  # a + b * c - d style
            },
        ),
        # Tier 4: Full 1-2 digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 10,
                "operand_max": 99,
                "mul_operand_max": 15,
                "div_operand_max": 15,
                "num_operations": 3,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_1_2_digit",
)


# =============================================================================
# Stage 2.16.1: PEMDAS Substage 1 - +/− and × only (2-op, 1-20)
# =============================================================================

PEMDAS_1_2_DIGIT_1_CONFIG = StageConfig(
    stage_id="2.16.1",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # Single-digit operands
            OperandShape(2, 2),  # Two-digit operands
            OperandShape(1, 2),  # Mixed
            OperandShape(2, 1),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # All difficulty levels use same params for this focused substage
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 1,
                "operand_max": 20,
                "mul_operand_max": 10,  # Keep products manageable
                "div_operand_max": 10,  # Not used (no division)
                "num_operations": 2,    # Always 2 operations
                "allow_division": False, # NO DIVISION in this substage
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_1_2_digit_1",
)


# =============================================================================
# Stage 2.16.2: PEMDAS Substage 2 - adds ÷ (2-op, 1-50)
# =============================================================================

PEMDAS_1_2_DIGIT_2_CONFIG = StageConfig(
    stage_id="2.16.2",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # Single-digit operands
            OperandShape(2, 2),  # Two-digit operands
            OperandShape(1, 2),  # Mixed
            OperandShape(2, 1),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # All difficulty levels use same params for this focused substage
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 1,
                "operand_max": 50,
                "mul_operand_max": 12,
                "div_operand_max": 12,
                "num_operations": 2,    # Always 2 operations
                "allow_division": True,  # NOW includes division
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_1_2_digit_2",
)


# =============================================================================
# Stage 2.16.3: PEMDAS Substage 3 - all + parens (3-op, 1-99)
# =============================================================================

PEMDAS_1_2_DIGIT_3_CONFIG = StageConfig(
    stage_id="2.16.3",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(1, 1),  # Single-digit operands
            OperandShape(2, 2),  # Two-digit operands
            OperandShape(1, 2),  # Mixed
            OperandShape(2, 1),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # All difficulty levels use same params for this focused substage
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 1,
                "operand_max": 99,
                "mul_operand_max": 15,
                "div_operand_max": 15,
                "num_operations": 3,     # Now 3 operations
                "allow_division": True,
                "allow_parentheses": True,  # NOW includes parentheses
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_1_2_digit_3",
)


# =============================================================================
# Stage 2.17: PEMDAS/Order of Operations (3-4 digits)
# =============================================================================

PEMDAS_3_4_DIGIT_CONFIG = StageConfig(
    stage_id="2.17",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # Three-digit operands
            OperandShape(4, 4),  # Four-digit operands
            OperandShape(3, 4),  # Mixed three and four-digit
            OperandShape(4, 3),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "operand_min": 100,
                "operand_max": 300,
                "mul_operand_max": 20,  # Smaller multipliers to control results
                "div_operand_max": 20,
                "num_operations": 2,
            },
        ),
        # Tier 2: Mid 3-digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "operand_min": 100,
                "operand_max": 500,
                "mul_operand_max": 30,
                "div_operand_max": 30,
                "num_operations": 2,
            },
        ),
        # Tier 3: 3-4 digit range (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "operand_min": 200,
                "operand_max": 2000,
                "mul_operand_max": 40,
                "div_operand_max": 40,
                "num_operations": 3,
            },
        ),
        # Tier 4: Full 3-4 digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 100,
                "operand_max": 9999,
                "mul_operand_max": 50,
                "div_operand_max": 50,
                "num_operations": 3,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_3_4_digit",
)


# =============================================================================
# Stage 2.17.1: PEMDAS Substage 1 - +/− and × only (2-op, 100-500)
# =============================================================================

PEMDAS_3_4_DIGIT_1_CONFIG = StageConfig(
    stage_id="2.17.1",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # Three-digit operands
            OperandShape(3, 2),  # Mixed three and two-digit
            OperandShape(2, 3),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # All difficulty levels use same params for this focused substage
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 100,
                "operand_max": 500,
                "mul_operand_max": 20,  # Multipliers 2-20 to control result size
                "div_operand_max": 0,   # Not used (no division)
                "num_operations": 2,    # Always 2 operations
                "allow_division": False, # NO DIVISION in this substage
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_3_4_digit_1",
)


# =============================================================================
# Stage 2.17.2: PEMDAS Substage 2 - adds ÷ (2-op, 100-2,000)
# =============================================================================

PEMDAS_3_4_DIGIT_2_CONFIG = StageConfig(
    stage_id="2.17.2",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # Three-digit operands
            OperandShape(4, 4),  # Four-digit operands
            OperandShape(3, 4),  # Mixed three and four-digit
            OperandShape(4, 3),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # All difficulty levels use same params for this focused substage
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 100,
                "operand_max": 2000,
                "mul_operand_max": 30,
                "div_operand_max": 30,
                "num_operations": 2,    # Always 2 operations
                "allow_division": True,  # NOW includes division
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_3_4_digit_2",
)


# =============================================================================
# Stage 2.17.3: PEMDAS Substage 3 - parentheses only (2-op, 100-2,000)
# =============================================================================

PEMDAS_3_4_DIGIT_3_CONFIG = StageConfig(
    stage_id="2.17.3",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # Three-digit operands
            OperandShape(4, 4),  # Four-digit operands
            OperandShape(3, 4),  # Mixed three and four-digit
            OperandShape(4, 3),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 100,
                "operand_max": 2000,
                "mul_operand_max": 30,
                "div_operand_max": 30,
                "num_operations": 2,
                "allow_division": True,
                "allow_parentheses": True,  # Isolates parentheses concept
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_3_4_digit_3",
)


# =============================================================================
# Stage 2.17.4: PEMDAS Substage 4 - three operations, no parens (3-op, 100-2,000)
# =============================================================================

PEMDAS_3_4_DIGIT_4_CONFIG = StageConfig(
    stage_id="2.17.4",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),
            OperandShape(4, 4),
            OperandShape(3, 4),
            OperandShape(4, 3),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 100,
                "operand_max": 2000,
                "mul_operand_max": 30,
                "div_operand_max": 30,
                "num_operations": 3,      # 3 operations
                "allow_division": True,
                "allow_parentheses": False,  # No parens yet (mastered in 2.17.3)
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_3_4_digit_4",
)


# =============================================================================
# Stage 2.17.5: PEMDAS Substage 5 - full PEMDAS (3-op, 100-9,999)
# =============================================================================

PEMDAS_3_4_DIGIT_5_CONFIG = StageConfig(
    stage_id="2.17.5",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),
            OperandShape(4, 4),
            OperandShape(3, 4),
            OperandShape(4, 3),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 100,
                "operand_max": 9999,
                "mul_operand_max": 50,
                "div_operand_max": 50,
                "num_operations": 3,
                "allow_division": True,
                "allow_parentheses": True,  # Full PEMDAS
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_3_4_digit_5",
)


# =============================================================================
# Stage 2.18: PEMDAS/Order of Operations (5-6 digits)
# =============================================================================

PEMDAS_5_6_DIGIT_CONFIG = StageConfig(
    stage_id="2.18",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(5, 5),  # Five-digit operands
            OperandShape(6, 6),  # Six-digit operands
            OperandShape(5, 6),  # Mixed five and six-digit
            OperandShape(6, 5),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # Tier 1: Lower 5-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "operand_min": 10000,
                "operand_max": 30000,
                "mul_operand_max": 30,
                "div_operand_max": 30,
                "num_operations": 2,
            },
        ),
        # Tier 2: Mid 5-digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "operand_min": 10000,
                "operand_max": 100000,
                "mul_operand_max": 50,
                "div_operand_max": 50,
                "num_operations": 2,
            },
        ),
        # Tier 3: 5-6 digit range (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "operand_min": 50000,
                "operand_max": 500000,
                "mul_operand_max": 70,
                "div_operand_max": 70,
                "num_operations": 3,
            },
        ),
        # Tier 4: Full 5-6 digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 10000,
                "operand_max": 999999,
                "mul_operand_max": 99,
                "div_operand_max": 99,
                "num_operations": 3,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_5_6_digit",
)

# =============================================================================
# Stage 2.18.1: PEMDAS (5-6 digits) - +/- and × only, 2 ops
# =============================================================================

PEMDAS_5_6_DIGIT_1_CONFIG = StageConfig(
    stage_id="2.18.1",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(5, 5),  # Five-digit operands
            OperandShape(6, 6),  # Six-digit operands
            OperandShape(5, 6),  # Mixed five and six-digit
            OperandShape(6, 5),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # Single tier for this substage - 2 operations, no division
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 10000,
                "operand_max": 50000,
                "mul_operand_max": 50,  # Multipliers 2-50
                "div_operand_max": 50,  # Not used (no division)
                "num_operations": 2,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_5_6_digit_1",
)


# =============================================================================
# Stage 2.18.2: PEMDAS (5-6 digits) - adds ÷, 2 ops
# =============================================================================

PEMDAS_5_6_DIGIT_2_CONFIG = StageConfig(
    stage_id="2.18.2",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(5, 5),  # Five-digit operands
            OperandShape(6, 6),  # Six-digit operands
            OperandShape(5, 6),  # Mixed five and six-digit
            OperandShape(6, 5),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # Single tier for this substage - 2 operations, includes division
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 10000,
                "operand_max": 200000,
                "mul_operand_max": 50,
                "div_operand_max": 50,
                "num_operations": 2,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_5_6_digit_2",
)


# =============================================================================
# Stage 2.18.3: PEMDAS (5-6 digits) - all operations + parentheses, 3 ops
# =============================================================================

PEMDAS_5_6_DIGIT_3_CONFIG = StageConfig(
    stage_id="2.18.3",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(5, 5),  # Five-digit operands
            OperandShape(6, 6),  # Six-digit operands
            OperandShape(5, 6),  # Mixed five and six-digit
            OperandShape(6, 5),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # Single tier for this substage - 3 operations, all patterns including parentheses
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 10000,
                "operand_max": 999999,
                "mul_operand_max": 50,
                "div_operand_max": 50,
                "num_operations": 3,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_5_6_digit_3",
)




# =============================================================================
# Stage 2.19: PEMDAS/Order of Operations (7-8 digits)
# =============================================================================

PEMDAS_7_8_DIGIT_CONFIG = StageConfig(
    stage_id="2.19",
    domain=Domain.ARITHMETIC,
    operation="pemdas",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(7, 7),  # Seven-digit operands
            OperandShape(8, 8),  # Eight-digit operands
            OperandShape(7, 8),  # Mixed seven and eight-digit
            OperandShape(8, 7),
        ),
        is_commutative=True,
    ),
    difficulty_tiers=(
        # Tier 1: Lower 7-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "operand_min": 1000000,
                "operand_max": 3000000,
                "mul_operand_max": 50,
                "div_operand_max": 50,
                "num_operations": 2,
            },
        ),
        # Tier 2: Mid 7-digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "operand_min": 1000000,
                "operand_max": 10000000,
                "mul_operand_max": 70,
                "div_operand_max": 70,
                "num_operations": 2,
            },
        ),
        # Tier 3: 7-8 digit range (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "operand_min": 5000000,
                "operand_max": 50000000,
                "mul_operand_max": 99,
                "div_operand_max": 99,
                "num_operations": 3,
            },
        ),
        # Tier 4: Full 7-8 digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "operand_min": 1000000,
                "operand_max": 99999999,
                "mul_operand_max": 150,
                "div_operand_max": 150,
                "num_operations": 3,
            },
        ),
    ),
    reasoning_strategy="order_of_operations",
    problem_type="pemdas_7_8_digit",
)


# =============================================================================
# Stage 2u: Comparison (2 digits) - Curriculum stage 2.20
# =============================================================================

COMPARISON_2U_CONFIG = StageConfig(
    stage_id="2.20",
    domain=Domain.ARITHMETIC,
    operation="comparison",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # 2-digit compare 2-digit (e.g., 45 > 32)
        ),
        is_commutative=False,  # Order matters for comparisons
    ),
    difficulty_tiers=(
        DifficultyTier(
            threshold=1.0,
            params={},
        ),
    ),
    reasoning_strategy="comparison_simple",
    problem_type="comparison_2digit",
)


# =============================================================================
# Stage 2v: Comparison (3-4 digits) - Curriculum stage 2.21
# =============================================================================

COMPARISON_2V_CONFIG = StageConfig(
    stage_id="2.21",
    domain=Domain.ARITHMETIC,
    operation="comparison",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # 3-digit compare 3-digit
            OperandShape(4, 4),  # 4-digit compare 4-digit
            OperandShape(3, 4),  # Mixed: 3-digit compare 4-digit
            OperandShape(4, 3),  # Mixed: 4-digit compare 3-digit
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        DifficultyTier(
            threshold=1.0,
            params={},
        ),
    ),
    reasoning_strategy="comparison_simple",
    problem_type="comparison_3_4digit",
)


# =============================================================================
# Stage 2w: Comparison (5-6 digits) - Curriculum stage 2.22
# =============================================================================

COMPARISON_2W_CONFIG = StageConfig(
    stage_id="2.22",
    domain=Domain.ARITHMETIC,
    operation="comparison",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(5, 5),  # 5-digit compare 5-digit
            OperandShape(6, 6),  # 6-digit compare 6-digit
            OperandShape(5, 6),  # Mixed: 5-digit compare 6-digit
            OperandShape(6, 5),  # Mixed: 6-digit compare 5-digit
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        DifficultyTier(
            threshold=1.0,
            params={},
        ),
    ),
    reasoning_strategy="comparison_simple",
    problem_type="comparison_5_6digit",
)


# =============================================================================
# Stage 2x: Comparison (7-8 digits) - Curriculum stage 2.23
# =============================================================================

COMPARISON_2X_CONFIG = StageConfig(
    stage_id="2.23",
    domain=Domain.ARITHMETIC,
    operation="comparison",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(7, 7),  # 7-digit compare 7-digit
            OperandShape(8, 8),  # 8-digit compare 8-digit
            OperandShape(7, 8),  # Mixed: 7-digit compare 8-digit
            OperandShape(8, 7),  # Mixed: 8-digit compare 7-digit
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        DifficultyTier(
            threshold=1.0,
            params={},
        ),
    ),
    reasoning_strategy="comparison_simple",
    problem_type="comparison_7_8digit",
)


# =============================================================================
# Stage 2n: Mixed Add/Sub (3-4 digits)
# =============================================================================

MIXED_2N_CONFIG = StageConfig(
    stage_id="2.14",
    domain=Domain.ARITHMETIC,
    operation="mixed_add_sub",
    # Note: Mixed ops don't use shape matrix in the same way as binary ops
    # The shape is determined by the difficulty tier ranges
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # Placeholder for validation
        ),
        is_commutative=False,
    ),
    difficulty_tiers=(
        # Tier 1: 3-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "min_val": 100,
                "max_val": 999,
            },
        ),
        # Tier 2: 3-4 digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "min_val": 100,
                "max_val": 3000,
            },
        ),
        # Tier 3: Full 4-digit range (0.60-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "min_val": 100,
                "max_val": 9999,
            },
        ),
    ),
    reasoning_strategy="simple",  # Simple 2-step for add/sub
    problem_type="mixed_add_sub_3digit",
)


# =============================================================================
# Stage 2.14: Mixed All Ops (3-digit) - add/sub/mul/div with 3-digit numbers
# =============================================================================

MIXED_ALL_OPS_3DIGIT_CONFIG = StageConfig(
    stage_id="2.14",
    domain=Domain.ARITHMETIC,
    operation="mixed_all_ops",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(3, 3),  # 3-digit operations
            OperandShape(3, 2),  # 3-digit with 2-digit
            OperandShape(2, 3),  # 2-digit with 3-digit (commutative variant)
            OperandShape(3, 1),  # 3-digit with 1-digit
            OperandShape(1, 3),  # 1-digit with 3-digit (commutative variant)
        ),
        is_commutative=True,  # Generate both orderings for add/mul
    ),
    difficulty_tiers=(
        # Tier 1: Lower 3-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                # For add/sub
                "min_val": 100,
                "max_val": 300,
                # For multiplication (smaller to keep product manageable)
                "mul_a_min": 100,
                "mul_a_max": 200,
                "mul_b_min": 2,
                "mul_b_max": 5,
                # For division
                "div_divisor_min": 2,
                "div_divisor_max": 10,
                "div_quotient_min": 10,
                "div_quotient_max": 50,
            },
        ),
        # Tier 2: Mid 3-digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                # For add/sub
                "min_val": 100,
                "max_val": 600,
                # For multiplication
                "mul_a_min": 100,
                "mul_a_max": 400,
                "mul_b_min": 2,
                "mul_b_max": 8,
                # For division
                "div_divisor_min": 5,
                "div_divisor_max": 20,
                "div_quotient_min": 10,
                "div_quotient_max": 99,
            },
        ),
        # Tier 3: Higher 3-digit range (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                # For add/sub
                "min_val": 200,
                "max_val": 800,
                # For multiplication
                "mul_a_min": 200,
                "mul_a_max": 600,
                "mul_b_min": 3,
                "mul_b_max": 9,
                # For division
                "div_divisor_min": 10,
                "div_divisor_max": 50,
                "div_quotient_min": 10,
                "div_quotient_max": 99,
            },
        ),
        # Tier 4: Full 3-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                # For add/sub
                "min_val": 100,
                "max_val": 999,
                # For multiplication
                "mul_a_min": 100,
                "mul_a_max": 999,
                "mul_b_min": 2,
                "mul_b_max": 9,
                # For division
                "div_divisor_min": 2,
                "div_divisor_max": 99,
                "div_quotient_min": 10,
                "div_quotient_max": 99,
            },
        ),
    ),
    reasoning_strategy="simple",  # Simple for add/sub, detailed for mul/div
    problem_type="mixed_all_ops_3digit",
)


# =============================================================================
# Stage 2.15: Mixed All Ops (4-digit) - add/sub/mul/div with 4-digit numbers
# =============================================================================

MIXED_ALL_OPS_4DIGIT_CONFIG = StageConfig(
    stage_id="2.15",
    domain=Domain.ARITHMETIC,
    operation="mixed_all_ops",
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(4, 4),  # 4-digit operations
            OperandShape(4, 3),  # 4-digit with 3-digit
            OperandShape(3, 4),  # 3-digit with 4-digit (commutative variant)
            OperandShape(4, 2),  # 4-digit with 2-digit
            OperandShape(2, 4),  # 2-digit with 4-digit (commutative variant)
            OperandShape(4, 1),  # 4-digit with 1-digit
            OperandShape(1, 4),  # 1-digit with 4-digit (commutative variant)
        ),
        is_commutative=True,  # Generate both orderings for add/mul
    ),
    difficulty_tiers=(
        # Tier 1: Lower 4-digit range (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                # For add/sub
                "min_val": 1000,
                "max_val": 3000,
                # For multiplication (smaller to keep product manageable)
                "mul_a_min": 1000,
                "mul_a_max": 2000,
                "mul_b_min": 2,
                "mul_b_max": 5,
                # For division
                "div_divisor_min": 2,
                "div_divisor_max": 20,
                "div_quotient_min": 50,
                "div_quotient_max": 200,
            },
        ),
        # Tier 2: Mid 4-digit range (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                # For add/sub
                "min_val": 1000,
                "max_val": 6000,
                # For multiplication
                "mul_a_min": 1000,
                "mul_a_max": 4000,
                "mul_b_min": 2,
                "mul_b_max": 8,
                # For division
                "div_divisor_min": 10,
                "div_divisor_max": 50,
                "div_quotient_min": 50,
                "div_quotient_max": 500,
            },
        ),
        # Tier 3: Higher 4-digit range (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                # For add/sub
                "min_val": 2000,
                "max_val": 8000,
                # For multiplication
                "mul_a_min": 2000,
                "mul_a_max": 6000,
                "mul_b_min": 3,
                "mul_b_max": 9,
                # For division
                "div_divisor_min": 20,
                "div_divisor_max": 100,
                "div_quotient_min": 50,
                "div_quotient_max": 500,
            },
        ),
        # Tier 4: Full 4-digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                # For add/sub
                "min_val": 1000,
                "max_val": 9999,
                # For multiplication
                "mul_a_min": 1000,
                "mul_a_max": 9999,
                "mul_b_min": 2,
                "mul_b_max": 9,
                # For division
                "div_divisor_min": 2,
                "div_divisor_max": 999,
                "div_quotient_min": 10,
                "div_quotient_max": 999,
            },
        ),
    ),
    reasoning_strategy="simple",  # Simple for add/sub, detailed for mul/div
    problem_type="mixed_all_ops_4digit",
)


# =============================================================================
# Stage 2s (2.24): Negative Addition/Subtraction (2-3 digits)
# =============================================================================

NEGATIVE_ADD_SUB_2S_CONFIG = StageConfig(
    stage_id="2.24",
    domain=Domain.ARITHMETIC,
    operation="negative_add_sub",
    # Note: Negative ops use pattern-based generation, shapes are not directly used
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # Placeholder for validation
            OperandShape(3, 3),
            OperandShape(2, 3),
        ),
        is_commutative=False,  # Patterns handle sign placement
    ),
    difficulty_tiers=(
        # Tier 1: 2-digit only (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "min_val": 10,
                "max_val": 99,
            },
        ),
        # Tier 2: 2-digit to low 3-digit (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "min_val": 10,
                "max_val": 300,
            },
        ),
        # Tier 3: Mid range (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "min_val": 50,
                "max_val": 600,
            },
        ),
        # Tier 4: Full 2-3 digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "min_val": 10,
                "max_val": 999,
            },
        ),
    ),
    reasoning_strategy="negative_sign_simplify",
    problem_type="negative_add_sub",
)


# =============================================================================
# Stage 2t (2.25): Negative Multiplication/Division (2-3 digits)
# =============================================================================

NEGATIVE_MUL_DIV_2T_CONFIG = StageConfig(
    stage_id="2.25",
    domain=Domain.ARITHMETIC,
    operation="negative_mul_div",
    # Note: Negative ops use pattern-based generation, shapes are not directly used
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # Placeholder for validation
            OperandShape(3, 3),
            OperandShape(2, 3),
        ),
        is_commutative=False,  # Patterns handle sign placement
    ),
    difficulty_tiers=(
        # Tier 1: 2-digit only (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "min_val": 10,
                "max_val": 99,
                "quot_min": 2,
                "quot_max": 20,
            },
        ),
        # Tier 2: 2-digit to low 3-digit (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "min_val": 10,
                "max_val": 300,
                "quot_min": 5,
                "quot_max": 50,
            },
        ),
        # Tier 3: Mid range (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "min_val": 50,
                "max_val": 600,
                "quot_min": 10,
                "quot_max": 99,
            },
        ),
        # Tier 4: Full 2-3 digit range (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "min_val": 10,
                "max_val": 999,
                "quot_min": 10,
                "quot_max": 200,
            },
        ),
    ),
    reasoning_strategy="negative_sign_rule",
    problem_type="negative_mul_div",
)


# =============================================================================
# Stage 2u (2.26): Negative Comparison (2-4 digits)
# =============================================================================

NEGATIVE_COMPARISON_2U_CONFIG = StageConfig(
    stage_id="2.26",
    domain=Domain.ARITHMETIC,
    operation="negative_comparison",
    # Note: Comparison ops use pattern-based generation
    shape_matrix=ShapeMatrix(
        shapes=(
            OperandShape(2, 2),  # Placeholder for validation
            OperandShape(3, 3),
            OperandShape(4, 4),
        ),
        is_commutative=False,  # Order matters for comparisons
    ),
    difficulty_tiers=(
        # Tier 1: 2-digit magnitudes (0.00-0.30)
        DifficultyTier(
            threshold=0.3,
            params={
                "min_mag": 10,
                "max_mag": 99,
            },
        ),
        # Tier 2: 2-3 digit magnitudes (0.30-0.60)
        DifficultyTier(
            threshold=0.6,
            params={
                "min_mag": 10,
                "max_mag": 999,
            },
        ),
        # Tier 3: 3 digit magnitudes (0.60-0.80)
        DifficultyTier(
            threshold=0.8,
            params={
                "min_mag": 100,
                "max_mag": 999,
            },
        ),
        # Tier 4: 3-4 digit magnitudes (0.80-1.00)
        DifficultyTier(
            threshold=1.0,
            params={
                "min_mag": 100,
                "max_mag": 9999,
            },
        ),
    ),
    reasoning_strategy="comparison_simple",
    problem_type="negative_comparison",
)
