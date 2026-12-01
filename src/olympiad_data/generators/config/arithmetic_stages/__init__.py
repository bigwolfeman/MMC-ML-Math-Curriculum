"""
olympiad_data.generators.config.arithmetic_stages
=================================================

Stage configurations for arithmetic generators.

This package contains complete configurations for all arithmetic curriculum stages,
specifying shape matrices, difficulty tiers, and reasoning strategies.

Each StageConfig combines:
1. Shape matrix: Required digit combinations (e.g., 4x4, 4x3, 4x2, 4x1)
2. Difficulty tiers: Parameter ranges for progressive difficulty scaling
3. Reasoning strategy: Strategy name for generating solution steps
4. Problem metadata: Stage ID, domain, operation, and problem type

Configuration pattern:
    - ADDITION_2A_CONFIG: 1-2 digit addition (Stage 2a)
    - ADDITION_2F_CONFIG: 3-digit addition (Stage 2f)
    - ADDITION_2H_CONFIG: 4-digit addition (Stage 2h)

Example:
    >>> from olympiad_data.generators.config.arithmetic_stages import ADDITION_2A_CONFIG
    >>>
    >>> # Get all shape variants
    >>> variants = ADDITION_2A_CONFIG.get_shape_variants()
    >>> len(variants)  # (2,2), (2,1), (1,1) with commutation = 6 variants
    6
    >>>
    >>> # Get parameters for a specific difficulty
    >>> params = ADDITION_2A_CONFIG.get_params_for_difficulty(0.3)
    >>> params["a_min"], params["a_max"]
    (5, 9)
"""

from __future__ import annotations

# Addition configs
from olympiad_data.generators.config.arithmetic_stages.addition import (
    ADDITION_2A_CONFIG,
    ADDITION_2F_CONFIG,
    ADDITION_2H_CONFIG,
)

# Subtraction configs
from olympiad_data.generators.config.arithmetic_stages.subtraction import (
    SUBTRACTION_2B_CONFIG,
    SUBTRACTION_2G_CONFIG,
    SUBTRACTION_2I_CONFIG,
)

# Multiplication configs
from olympiad_data.generators.config.arithmetic_stages.multiplication import (
    MULTIPLICATION_2C_CONFIG,
    MULTIPLICATION_2C2_CONFIG,
    MULTIPLICATION_2C3_CONFIG,
    MULTIPLICATION_2C4_CONFIG,
    MULTIPLICATION_2J_CONFIG,
    MULTIPLICATION_2J1_CONFIG,
    MULTIPLICATION_2J2_CONFIG,
    MULTIPLICATION_2J3_CONFIG,
    MULTIPLICATION_2L_CONFIG,
    MULTIPLICATION_2L1_CONFIG,
    MULTIPLICATION_2L2_CONFIG,
    MULTIPLICATION_2L3_CONFIG,
    MULTIPLICATION_2L4_CONFIG,
)

# Division configs
from olympiad_data.generators.config.arithmetic_stages.division import (
    DIVISION_2D_CONFIG,
    DIVISION_2K_CONFIG,
    DIVISION_2K1_CONFIG,
    DIVISION_2K2_CONFIG,
    DIVISION_2K3_CONFIG,
    DIVISION_2M_CONFIG,
)

# Other configs (modulus, pemdas, comparison, mixed, negative)
from olympiad_data.generators.config.arithmetic_stages.other import (
    # PEMDAS configs for curriculum stages 2.16-2.19
    PEMDAS_1_2_DIGIT_CONFIG,
    PEMDAS_1_2_DIGIT_1_CONFIG,
    PEMDAS_1_2_DIGIT_2_CONFIG,
    PEMDAS_1_2_DIGIT_3_CONFIG,
    PEMDAS_3_4_DIGIT_CONFIG,
    PEMDAS_3_4_DIGIT_1_CONFIG,
    PEMDAS_3_4_DIGIT_2_CONFIG,
    PEMDAS_3_4_DIGIT_3_CONFIG,
    PEMDAS_3_4_DIGIT_4_CONFIG,
    PEMDAS_3_4_DIGIT_5_CONFIG,
    PEMDAS_5_6_DIGIT_CONFIG,
    PEMDAS_5_6_DIGIT_1_CONFIG,
    PEMDAS_5_6_DIGIT_2_CONFIG,
    PEMDAS_5_6_DIGIT_3_CONFIG,
    PEMDAS_7_8_DIGIT_CONFIG,
    # Comparison configs for curriculum stages 2u-2x (2.20-2.23)
    COMPARISON_2U_CONFIG,
    COMPARISON_2V_CONFIG,
    COMPARISON_2W_CONFIG,
    COMPARISON_2X_CONFIG,
    MIXED_2N_CONFIG,
    MIXED_ALL_OPS_3DIGIT_CONFIG,
    MIXED_ALL_OPS_4DIGIT_CONFIG,
    MODULUS_2E_CONFIG,
    NEGATIVE_ADD_SUB_2S_CONFIG,
    NEGATIVE_COMPARISON_2U_CONFIG,
    NEGATIVE_MUL_DIV_2T_CONFIG,
)

__all__ = [
    # Addition
    "ADDITION_2A_CONFIG",
    "ADDITION_2F_CONFIG",
    "ADDITION_2H_CONFIG",
    # Subtraction
    "SUBTRACTION_2B_CONFIG",
    "SUBTRACTION_2G_CONFIG",
    "SUBTRACTION_2I_CONFIG",
    # Multiplication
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
    # Division
    "DIVISION_2D_CONFIG",
    "DIVISION_2K_CONFIG",
    "DIVISION_2K1_CONFIG",
    "DIVISION_2K2_CONFIG",
    "DIVISION_2K3_CONFIG",
    "DIVISION_2M_CONFIG",
    # Modulus
    "MODULUS_2E_CONFIG",
    # PEMDAS/Order of Operations (curriculum stages 2.16-2.19)
    "PEMDAS_1_2_DIGIT_CONFIG",
    "PEMDAS_1_2_DIGIT_1_CONFIG",
    "PEMDAS_1_2_DIGIT_2_CONFIG",
    "PEMDAS_1_2_DIGIT_3_CONFIG",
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
    # Comparison (curriculum stages 2u-2x = 2.20-2.23)
    "COMPARISON_2U_CONFIG",
    "COMPARISON_2V_CONFIG",
    "COMPARISON_2W_CONFIG",
    "COMPARISON_2X_CONFIG",
    # Mixed
    "MIXED_2N_CONFIG",
    "MIXED_ALL_OPS_3DIGIT_CONFIG",
    "MIXED_ALL_OPS_4DIGIT_CONFIG",
    # Negative
    "NEGATIVE_ADD_SUB_2S_CONFIG",
    "NEGATIVE_MUL_DIV_2T_CONFIG",
    "NEGATIVE_COMPARISON_2U_CONFIG",
]
