"""
olympiad_data.generators.config.fraction_stages
===============================================

Stage configurations for fraction generators (Stage 3).

This package contains complete configurations for all fraction curriculum stages,
specifying shape matrices, difficulty tiers, and reasoning strategies.

Stage Overview:
    - 3.1.1-3.1.3: Fraction simplification (2-digit, 3-digit, 4-digit)
    - 3.2-3.7: Basic fraction operations (denom 2-10)
    - 3.8-3.11: Scaled denominator operations (denom 10-999)
    - 3.12-3.14: Advanced operations (comparison, multi-step, conversion)
    - 3.15.1-3.15.4: Negative fractions

Configuration pattern for fractions:
    - OperandShape(a, b) represents (num_digits, denom_digits)
    - Difficulty tiers control denominator ranges via denom_min/denom_max params
    - LCD (Least Common Denominator) strategy for different denominator add/sub
    - Cross-multiply strategy for fraction comparison

Example:
    >>> from olympiad_data.generators.config.fraction_stages import (
    ...     FRACTION_SAME_DENOM_ADD_SUB_CONFIG,
    ... )
    >>>
    >>> # Get all shape variants
    >>> variants = FRACTION_SAME_DENOM_ADD_SUB_CONFIG.get_shape_variants()
    >>> len(variants)  # (1,1) with commutation = 2 variants
    2
    >>>
    >>> # Get parameters for a specific difficulty
    >>> params = FRACTION_SAME_DENOM_ADD_SUB_CONFIG.get_params_for_difficulty(0.3)
    >>> params["denom_min"], params["denom_max"]
    (3, 6)
"""

from __future__ import annotations

# Basic fraction operations (3.2-3.7)
from olympiad_data.generators.config.fraction_stages.basic_ops import (
    FRACTION_DIFF_DENOM_ADD_SUB_CONFIG,
    FRACTION_DIVISION_CONFIG,
    FRACTION_MULTIPLICATION_CONFIG,
    FRACTION_SAME_DENOM_ADD_SUB_CONFIG,
    MIXED_NUMBER_ADD_SUB_CONFIG,
    MIXED_NUMBER_MUL_DIV_CONFIG,
)

# Scaled denominator operations (3.7.2, 3.8-3.11)
from olympiad_data.generators.config.fraction_stages.scaled_denom import (
    FRACTION_SMALL_2DIGIT_DENOM_ADD_SUB_CONFIG,
    FRACTION_2DIGIT_DENOM_ADD_SUB_CONFIG,
    FRACTION_2DIGIT_DENOM_MUL_DIV_CONFIG,
    FRACTION_3DIGIT_DENOM_ADD_SUB_CONFIG,
    FRACTION_3DIGIT_DENOM_ADD_SUB_1D_NUM_CONFIG,
    FRACTION_3DIGIT_DENOM_ADD_SUB_2D_NUM_CONFIG,
    FRACTION_3DIGIT_DENOM_ADD_SUB_3D_NUM_CONFIG,
    FRACTION_3DIGIT_DENOM_MUL_DIV_CONFIG,
    FRACTION_MIXED_DENOM_MUL_DIV_CONFIG,
    FRACTION_3DIGIT_DENOM_MUL_DIV_1D_NUM_CONFIG,
    FRACTION_3DIGIT_DENOM_MUL_DIV_2D_NUM_CONFIG,
    FRACTION_3DIGIT_DENOM_MUL_DIV_3D_NUM_CONFIG,
)

# Advanced operations (3.12-3.14)
from olympiad_data.generators.config.fraction_stages.advanced import (
    FRACTION_COMPARISON_CONFIG,
    FRACTION_MULTISTEP_CONFIG,           # 3.13 (deprecated — use 3.13.1-3.13.4)
    FRACTION_MULTISTEP_2OP_ADDSUB_CONFIG,  # 3.13.1
    FRACTION_MULTISTEP_2OP_MIXED_CONFIG,   # 3.13.2
    FRACTION_MULTISTEP_3OP_CONFIG,         # 3.13.3
    FRACTION_MULTISTEP_PARENS_CONFIG,      # 3.13.4
    FRACTION_TO_DECIMAL_CONFIG,
)

# Negative fractions (3.15.1-3.15.4)
from olympiad_data.generators.config.fraction_stages.negative import (
    NEGATIVE_FRACTION_ADD_SUB_CONFIG,
    NEGATIVE_FRACTION_COMPARISON_CONFIG,
    NEGATIVE_FRACTION_MIXED_2OP_SMALL_CONFIG,
    NEGATIVE_FRACTION_MIXED_2OP_CONFIG,
    NEGATIVE_FRACTION_MIXED_3OP_CONFIG,
    NEGATIVE_FRACTION_MUL_DIV_CONFIG,
)

# Import simplification configs from simplify_v2 (dynamically loaded)
# Note: These are defined in olympiad_data.generators.fractions.simplify_v2

__all__ = [
    # Basic operations (3.2-3.7)
    "FRACTION_SAME_DENOM_ADD_SUB_CONFIG",  # 3.2
    "FRACTION_DIFF_DENOM_ADD_SUB_CONFIG",  # 3.3
    "FRACTION_MULTIPLICATION_CONFIG",      # 3.4
    "FRACTION_DIVISION_CONFIG",            # 3.5
    "MIXED_NUMBER_ADD_SUB_CONFIG",         # 3.6
    "MIXED_NUMBER_MUL_DIV_CONFIG",         # 3.7.1
    # Scaled denominator operations (3.7.2, 3.8-3.11)
    "FRACTION_SMALL_2DIGIT_DENOM_ADD_SUB_CONFIG",  # 3.7.2
    "FRACTION_2DIGIT_DENOM_ADD_SUB_CONFIG",  # 3.8
    "FRACTION_2DIGIT_DENOM_MUL_DIV_CONFIG",  # 3.9
    "FRACTION_3DIGIT_DENOM_ADD_SUB_CONFIG",  # 3.10
    "FRACTION_3DIGIT_DENOM_ADD_SUB_1D_NUM_CONFIG",  # 3.10.1
    "FRACTION_3DIGIT_DENOM_ADD_SUB_2D_NUM_CONFIG",  # 3.10.2
    "FRACTION_3DIGIT_DENOM_ADD_SUB_3D_NUM_CONFIG",  # 3.10.3
    "FRACTION_3DIGIT_DENOM_MUL_DIV_CONFIG",  # 3.11
    "FRACTION_MIXED_DENOM_MUL_DIV_CONFIG",  # 3.11.1 (bridge: 2-digit × 3-digit denom)
    "FRACTION_3DIGIT_DENOM_MUL_DIV_1D_NUM_CONFIG",  # 3.11.2
    "FRACTION_3DIGIT_DENOM_MUL_DIV_2D_NUM_CONFIG",  # 3.11.3
    "FRACTION_3DIGIT_DENOM_MUL_DIV_3D_NUM_CONFIG",  # 3.11.4
    # Advanced operations (3.12-3.14)
    "FRACTION_COMPARISON_CONFIG",              # 3.12
    "FRACTION_MULTISTEP_CONFIG",               # 3.13 (deprecated — use 3.13.1-3.13.4)
    "FRACTION_MULTISTEP_2OP_ADDSUB_CONFIG",    # 3.13.1
    "FRACTION_MULTISTEP_2OP_MIXED_CONFIG",     # 3.13.2
    "FRACTION_MULTISTEP_3OP_CONFIG",           # 3.13.3
    "FRACTION_MULTISTEP_PARENS_CONFIG",        # 3.13.4
    "FRACTION_TO_DECIMAL_CONFIG",              # 3.14
    # Negative fractions (3.15.1-3.15.4)
    "NEGATIVE_FRACTION_ADD_SUB_CONFIG",       # 3.15.1
    "NEGATIVE_FRACTION_MUL_DIV_CONFIG",       # 3.15.2
    "NEGATIVE_FRACTION_MIXED_2OP_SMALL_CONFIG",  # 3.15.3.1
    "NEGATIVE_FRACTION_MIXED_2OP_CONFIG",     # 3.15.3.2
    "NEGATIVE_FRACTION_MIXED_3OP_CONFIG",     # 3.15.3.3
    "NEGATIVE_FRACTION_COMPARISON_CONFIG",    # 3.15.4
]


# Stage ID to config mapping for easy lookup
# Note: Simplification configs (3.1.1-3.1.3) are defined in simplify_v2.py
STAGE_CONFIG_MAP = {
    # 3.1.X simplification configs are in simplify_v2.py
    "3.2": FRACTION_SAME_DENOM_ADD_SUB_CONFIG,
    "3.3": FRACTION_DIFF_DENOM_ADD_SUB_CONFIG,
    "3.4": FRACTION_MULTIPLICATION_CONFIG,
    "3.5": FRACTION_DIVISION_CONFIG,
    "3.6": MIXED_NUMBER_ADD_SUB_CONFIG,
    "3.7.1": MIXED_NUMBER_MUL_DIV_CONFIG,
    "3.7.2": FRACTION_SMALL_2DIGIT_DENOM_ADD_SUB_CONFIG,
    "3.8": FRACTION_2DIGIT_DENOM_ADD_SUB_CONFIG,
    "3.9": FRACTION_2DIGIT_DENOM_MUL_DIV_CONFIG,
    "3.10": FRACTION_3DIGIT_DENOM_ADD_SUB_CONFIG,
    "3.10.1": FRACTION_3DIGIT_DENOM_ADD_SUB_1D_NUM_CONFIG,
    "3.10.2": FRACTION_3DIGIT_DENOM_ADD_SUB_2D_NUM_CONFIG,
    "3.10.3": FRACTION_3DIGIT_DENOM_ADD_SUB_3D_NUM_CONFIG,
    "3.11": FRACTION_3DIGIT_DENOM_MUL_DIV_CONFIG,
    "3.11.1": FRACTION_MIXED_DENOM_MUL_DIV_CONFIG,
    "3.11.2": FRACTION_3DIGIT_DENOM_MUL_DIV_1D_NUM_CONFIG,
    "3.11.3": FRACTION_3DIGIT_DENOM_MUL_DIV_2D_NUM_CONFIG,
    "3.11.4": FRACTION_3DIGIT_DENOM_MUL_DIV_3D_NUM_CONFIG,
    "3.12": FRACTION_COMPARISON_CONFIG,
    "3.13": FRACTION_MULTISTEP_CONFIG,            # deprecated — kept for backward compat
    "3.13.1": FRACTION_MULTISTEP_2OP_ADDSUB_CONFIG,
    "3.13.2": FRACTION_MULTISTEP_2OP_MIXED_CONFIG,
    "3.13.3": FRACTION_MULTISTEP_3OP_CONFIG,
    "3.13.4": FRACTION_MULTISTEP_PARENS_CONFIG,
    "3.14": FRACTION_TO_DECIMAL_CONFIG,
    "3.15.1": NEGATIVE_FRACTION_ADD_SUB_CONFIG,
    "3.15.2": NEGATIVE_FRACTION_MUL_DIV_CONFIG,
    "3.15.3.1": NEGATIVE_FRACTION_MIXED_2OP_SMALL_CONFIG,
    "3.15.3.2": NEGATIVE_FRACTION_MIXED_2OP_CONFIG,
    "3.15.3.3": NEGATIVE_FRACTION_MIXED_3OP_CONFIG,
    "3.15.4": NEGATIVE_FRACTION_COMPARISON_CONFIG,
}


def get_config_for_stage(stage_id: str):
    """
    Get the configuration for a given stage ID.

    Args:
        stage_id: Stage identifier (e.g., "3.1", "3.14.2")

    Returns:
        StageConfig for the given stage

    Raises:
        KeyError: If stage_id is not found
    """
    if stage_id not in STAGE_CONFIG_MAP:
        valid_stages = sorted(STAGE_CONFIG_MAP.keys())
        raise KeyError(
            f"Unknown stage: {stage_id}. Valid Stage 3 stages: {valid_stages}"
        )
    return STAGE_CONFIG_MAP[stage_id]
