"""
olympiad_data.generators.config.decimal_stages
===============================================

Stage configurations for decimal curriculum (Stage 4).

This package contains complete configurations for all decimal curriculum stages,
specifying shape matrices, difficulty tiers, and reasoning strategies.

Curriculum overview:
    Stage 4.1:      Place value identification (tenths, hundredths, thousandths)
    Stage 4.2:      Fraction → decimal conversion
    Stage 4.3:      Decimal → fraction conversion
    Stage 4.4.1:    Addition (1-2 int digits, 1dp)
    Stage 4.4.2:    Subtraction (1-2 int digits, 1dp)
    Stage 4.4.3:    Decimal × integer (1-2 int digits, 1dp)
    Stage 4.4.4:    1dp × 1dp
    Stage 4.4.5:    Dec ÷ integer (1-2 int digits, 1dp)
    Stage 4.4.6:    Dec ÷ Dec (1-2 int digits, 1dp)
    Stage 4.5.1:    Addition (1-2 int digits, 2dp)
    Stage 4.5.2:    Subtraction (1-2 int digits, 2dp)
    Stage 4.5.3:    2dp × 1dp
    Stage 4.5.4:    2dp × 2dp
    Stage 4.5.5:    Dec ÷ Dec (2dp)
    Stage 4.6.1:    Addition (3 int digits, 1-2dp)
    Stage 4.6.2:    Subtraction (3 int digits, 1-2dp)
    Stage 4.6.3:    Multiplication (3 int digits, 1-2dp)
    Stage 4.6.4:    Division (3 int digits, 1-2dp)
    Stage 4.7.1:    Addition (4 int digits, 1-2dp)
    Stage 4.7.2:    Subtraction (4 int digits, 1-2dp)
    Stage 4.7.3:    Multiplication (4 int digits, 1-2dp)
    Stage 4.7.4:    Division (4 int digits, 1-2dp)
    Stage 4.8.1:    Mixed add/sub, extreme digit mismatches, 1-3dp
    Stage 4.8.2:    Mixed multiplication, cross-scale, 1-3dp
    Stage 4.8.3:    Mixed division, cross-scale, 1-3dp
    Stage 4.9.1:    Comparison (same dp)
    Stage 4.9.2:    Comparison (mixed dp)
    Stage 4.10.1:   PEMDAS — +/- only, 3 operands
    Stage 4.10.2:   PEMDAS — ×/÷ only, 3 operands
    Stage 4.10.3:   PEMDAS — mixed +× precedence, 3 operands
    Stage 4.10.4:   PEMDAS — mixed +-×÷ with parentheses, 3 operands
    Stage 4.10.5:   PEMDAS — full, 3-4 operands, 3-4 int digits
    Stage 4.11.1:   Negative decimal add/sub
    Stage 4.11.2:   Negative decimal mul/div
    Stage 4.11.3:   Negative decimal mixed operations (capstone)

Example:
    >>> from olympiad_data.generators.config.decimal_stages import DECIMAL_ADD_4_4_1_CONFIG
    >>> params = DECIMAL_ADD_4_4_1_CONFIG.get_params_for_difficulty(1.0)
    >>> params
    {'dp_a': 1, 'dp_b': 1}
"""

from __future__ import annotations

# Place value / conversion configs
from olympiad_data.generators.config.decimal_stages.place_value import (
    DECIMAL_PLACE_VALUE_4_1_CONFIG,
    DECIMAL_FRAC_TO_DEC_4_2_CONFIG,
    DECIMAL_DEC_TO_FRAC_4_3_CONFIG,
)

# Addition configs
from olympiad_data.generators.config.decimal_stages.addition import (
    DECIMAL_ADD_4_4_1_CONFIG,
    DECIMAL_ADD_4_5_1_CONFIG,
    DECIMAL_ADD_4_6_1_CONFIG,
    DECIMAL_ADD_4_7_1_CONFIG,
    DECIMAL_ADD_SUB_MIXED_4_8_1_CONFIG,
)

# Subtraction configs
from olympiad_data.generators.config.decimal_stages.subtraction import (
    DECIMAL_SUB_4_4_2_CONFIG,
    DECIMAL_SUB_4_5_2_CONFIG,
    DECIMAL_SUB_4_6_2_CONFIG,
    DECIMAL_SUB_4_7_2_CONFIG,
)

# Multiplication configs
from olympiad_data.generators.config.decimal_stages.multiplication import (
    DECIMAL_MUL_4_4_3_CONFIG,
    DECIMAL_MUL_4_4_4_CONFIG,
    DECIMAL_MUL_4_5_3_CONFIG,
    DECIMAL_MUL_4_5_4_CONFIG,
    DECIMAL_MUL_4_6_3_CONFIG,
    DECIMAL_MUL_4_7_3_CONFIG,
    DECIMAL_MUL_4_8_2_CONFIG,
)

# Division configs
from olympiad_data.generators.config.decimal_stages.division import (
    DECIMAL_DIV_4_4_5_CONFIG,
    DECIMAL_DIV_4_4_6_CONFIG,
    DECIMAL_DIV_4_5_5_CONFIG,
    DECIMAL_DIV_4_6_4_CONFIG,
    DECIMAL_DIV_4_7_4_CONFIG,
    DECIMAL_DIV_4_8_3_CONFIG,
)

# Comparison configs
from olympiad_data.generators.config.decimal_stages.comparison import (
    DECIMAL_COMPARE_4_9_1_CONFIG,
    DECIMAL_COMPARE_4_9_2_CONFIG,
)

# PEMDAS configs
from olympiad_data.generators.config.decimal_stages.pemdas import (
    DECIMAL_PEMDAS_4_10_1_CONFIG,
    DECIMAL_PEMDAS_4_10_2_CONFIG,
    DECIMAL_PEMDAS_4_10_3_CONFIG,
    DECIMAL_PEMDAS_4_10_4_CONFIG,
    DECIMAL_PEMDAS_4_10_5_CONFIG,
)

# Negative decimal configs
from olympiad_data.generators.config.decimal_stages.negative import (
    DECIMAL_NEG_ADD_SUB_4_11_1_CONFIG,
    DECIMAL_NEG_MUL_DIV_4_11_2_CONFIG,
    DECIMAL_NEG_MIXED_4_11_3_CONFIG,
)

__all__ = [
    # Place value / conversion (4.1 – 4.3)
    "DECIMAL_PLACE_VALUE_4_1_CONFIG",
    "DECIMAL_FRAC_TO_DEC_4_2_CONFIG",
    "DECIMAL_DEC_TO_FRAC_4_3_CONFIG",
    # Addition (4.4.1, 4.5.1, 4.6.1, 4.7.1, 4.8.1)
    "DECIMAL_ADD_4_4_1_CONFIG",
    "DECIMAL_ADD_4_5_1_CONFIG",
    "DECIMAL_ADD_4_6_1_CONFIG",
    "DECIMAL_ADD_4_7_1_CONFIG",
    "DECIMAL_ADD_SUB_MIXED_4_8_1_CONFIG",
    # Subtraction (4.4.2, 4.5.2, 4.6.2, 4.7.2)
    "DECIMAL_SUB_4_4_2_CONFIG",
    "DECIMAL_SUB_4_5_2_CONFIG",
    "DECIMAL_SUB_4_6_2_CONFIG",
    "DECIMAL_SUB_4_7_2_CONFIG",
    # Multiplication (4.4.3, 4.4.4, 4.5.3, 4.5.4, 4.6.3, 4.7.3, 4.8.2)
    "DECIMAL_MUL_4_4_3_CONFIG",
    "DECIMAL_MUL_4_4_4_CONFIG",
    "DECIMAL_MUL_4_5_3_CONFIG",
    "DECIMAL_MUL_4_5_4_CONFIG",
    "DECIMAL_MUL_4_6_3_CONFIG",
    "DECIMAL_MUL_4_7_3_CONFIG",
    "DECIMAL_MUL_4_8_2_CONFIG",
    # Division (4.4.5, 4.4.6, 4.5.5, 4.6.4, 4.7.4, 4.8.3)
    "DECIMAL_DIV_4_4_5_CONFIG",
    "DECIMAL_DIV_4_4_6_CONFIG",
    "DECIMAL_DIV_4_5_5_CONFIG",
    "DECIMAL_DIV_4_6_4_CONFIG",
    "DECIMAL_DIV_4_7_4_CONFIG",
    "DECIMAL_DIV_4_8_3_CONFIG",
    # Comparison (4.9.1, 4.9.2)
    "DECIMAL_COMPARE_4_9_1_CONFIG",
    "DECIMAL_COMPARE_4_9_2_CONFIG",
    # PEMDAS (4.10.1 – 4.10.5)
    "DECIMAL_PEMDAS_4_10_1_CONFIG",
    "DECIMAL_PEMDAS_4_10_2_CONFIG",
    "DECIMAL_PEMDAS_4_10_3_CONFIG",
    "DECIMAL_PEMDAS_4_10_4_CONFIG",
    "DECIMAL_PEMDAS_4_10_5_CONFIG",
    # Negative decimals (4.11.1 – 4.11.3)
    "DECIMAL_NEG_ADD_SUB_4_11_1_CONFIG",
    "DECIMAL_NEG_MUL_DIV_4_11_2_CONFIG",
    "DECIMAL_NEG_MIXED_4_11_3_CONFIG",
]
