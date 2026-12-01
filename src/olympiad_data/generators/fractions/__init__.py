"""
Fraction and decimal generators for Stage 3 of the curriculum.

Stage 3: Fractions and Decimals
- Operations: fraction arithmetic, simplification, conversion
- Steps: 2-5
- Word problems: NO
- Mastery: 85%

All generators produce problems with LaTeX formatting and
reasoning traces suitable for scratch pad training. Fractions
use \\frac{a}{b} notation in questions, a/b in scratchpads.

Generators (Legacy v1):
- FractionAdditionGenerator: Add fractions with LCD reasoning
- FractionSubtractionGenerator: Subtract fractions with LCD reasoning
- FractionMultiplicationGenerator: Multiply fractions, show simplification
- FractionDivisionGenerator: Divide fractions (invert and multiply)
- FractionSimplificationGenerator: Reduce fractions to lowest terms
- FractionDecimalConversionGenerator: Convert between fractions and decimals
- DecimalArithmeticGenerator: Add, subtract, multiply decimals

Simplification V2 Generators (3.1.X):
- FractionSimplification2DigitGenerator: 2-digit simplification (3.1.1)
- FractionSimplification3DigitGenerator: 3-digit simplification (3.1.2)
- FractionSimplification4DigitGenerator: 4-digit simplification (3.1.3)

Core V2 Generators (3.2-3.7):
- FractionSameDenomGenerator: Same denominator add/sub (3.2)
- FractionDiffDenomGenerator: Different denominator add/sub (3.3)
- FractionMulGenerator: Fraction multiplication (3.4)
- FractionDivGenerator: Fraction division (3.5)
- MixedNumberAddSubGenerator: Mixed number add/sub (3.6)
- MixedNumberMulDivGenerator: Mixed number mul/div (3.7.1)

Advanced V2 Generators (3.7.2, 3.8-3.14):
- FractionSmall2DigitDenomAddSubGenerator: Small 2-digit denom add/sub (3.7.2) [TRANSITION]
- Fraction2DigitDenomAddSubGenerator: 2-digit denom add/sub (3.8)
- Fraction2DigitDenomMulDivGenerator: 2-digit denom mul/div (3.9)
- Fraction3DigitDenomAddSub{1,2,3}dNumGenerator: 3-digit denom add/sub (3.10.1-3.10.3)
- FractionMixedDenomMulDivGenerator: Mixed denom mul/div bridge (3.11.1)
- Fraction3DigitDenomMulDiv{1,2,3}dNumGenerator: 3-digit denom mul/div (3.11.2-3.11.4)
- FractionComparisonGenerator: Cross multiply comparison (3.12)
- FractionMultiStepGenerator: PEMDAS with fractions (3.13)
- FractionToDecimalGenerator: Conversion with bar notation (3.14)

Negative Fraction V2 Generators (3.15.X):
- NegativeFractionAddSub3151: Negative fraction add/sub (3.15.1)
- NegativeFractionMulDiv3152: Negative fraction mul/div (3.15.2)
- NegativeFractionMixed31531: 2-op mixed, small denoms (3.15.3.1)
- NegativeFractionMixed31532: 2-op mixed, larger denoms (3.15.3.2)
- NegativeFractionMixed31533: 3-op mixed (3.15.3.3)
- NegativeFractionCompare3154: Negative fraction comparison (3.15.4)
"""

from olympiad_data.generators.fractions.operations import (
    FractionAdditionGenerator,
    FractionSubtractionGenerator,
    FractionMultiplicationGenerator,
    FractionDivisionGenerator,
    # Utility functions
    lcm,
    simplify_fraction,
    latex_frac,
)
from olympiad_data.generators.fractions.simplify import (
    FractionSimplificationGenerator,
)
from olympiad_data.generators.fractions.convert import (
    FractionDecimalConversionGenerator,
    DecimalArithmeticGenerator,
)
# Simplification V2 generators (3.1.X)
from olympiad_data.generators.fractions.simplify_v2 import (
    # Configs
    FRACTION_SIMPLIFICATION_2DIGIT_CONFIG,
    FRACTION_SIMPLIFICATION_3DIGIT_CONFIG,
    FRACTION_SIMPLIFICATION_4DIGIT_CONFIG,
    # Registered generators (3.1.X)
    FractionSimplification2DigitGenerator,  # 3.1.1
    FractionSimplification3DigitGenerator,  # 3.1.2
    FractionSimplification4DigitGenerator,  # 3.1.3
)
# Core V2 generators (3.2-3.7)
from olympiad_data.generators.fractions.core_v2 import (
    # Base class
    FractionGenerator,
    # Registered generators (3.2-3.7)
    FractionSameDenomGenerator,    # 3.2
    FractionDiffDenomGenerator,    # 3.3
    FractionMulGenerator,          # 3.4
    FractionDivGenerator,          # 3.5
    MixedNumberAddSubGenerator,    # 3.6
    MixedNumberMulDivGenerator,    # 3.7
    # V2 utility functions
    gcd_func,
    lcm_func,
    mixed_to_improper,
    improper_to_mixed,
    format_fraction,
    format_mixed,
)
from olympiad_data.generators.fractions.advanced_v2 import (
    # Base classes
    ScaledDenomAddSubGenerator,
    ScaledDenomMulDivGenerator,
    # Registered generators (3.7.2, 3.8-3.14)
    FractionSmall2DigitDenomAddSubGenerator,
    Fraction2DigitDenomAddSubGenerator,
    Fraction2DigitDenomMulDivGenerator,
    # 3.10.x sub-substages (replaced Fraction3DigitDenomAddSubGenerator)
    Fraction3DigitDenomAddSub1dNumGenerator,
    Fraction3DigitDenomAddSub2dNumGenerator,
    Fraction3DigitDenomAddSub3dNumGenerator,
    # 3.11.x sub-substages (replaced Fraction3DigitDenomMulDivGenerator)
    FractionMixedDenomMulDivGenerator,
    Fraction3DigitDenomMulDiv1dNumGenerator,
    Fraction3DigitDenomMulDiv2dNumGenerator,
    Fraction3DigitDenomMulDiv3dNumGenerator,
    FractionComparisonGenerator,
    FractionMultiStepGenerator,             # 3.13
    FractionMultiStep2OpAddSubGenerator,    # 3.13.1
    FractionMultiStep2OpMixedGenerator,     # 3.13.2
    FractionMultiStep3OpGenerator,          # 3.13.3
    FractionMultiStepParensGenerator,       # 3.13.4
    FractionToDecimalGenerator,
)
from olympiad_data.generators.fractions.negative_v2 import (
    # Base classes (configurable)
    NegativeFractionAddSubGenerator,
    NegativeFractionMulDivGenerator,
    NegativeFractionMixedGenerator,
    NegativeFractionCompareGenerator,
    # Registered generators (3.15.X)
    NegativeFractionAddSub3151,
    NegativeFractionMulDiv3152,
    NegativeFractionMixed31531,
    NegativeFractionMixed31532,
    NegativeFractionMixed31533,
    NegativeFractionCompare3154,
)

__all__ = [
    # Fraction operations (Stage 3) - legacy v1
    "FractionAdditionGenerator",
    "FractionSubtractionGenerator",
    "FractionMultiplicationGenerator",
    "FractionDivisionGenerator",
    # Simplification (legacy v1)
    "FractionSimplificationGenerator",
    # Conversion and decimals
    "FractionDecimalConversionGenerator",
    "DecimalArithmeticGenerator",
    # Simplification V2 configs and generators (3.1.X)
    "FRACTION_SIMPLIFICATION_2DIGIT_CONFIG",
    "FRACTION_SIMPLIFICATION_3DIGIT_CONFIG",
    "FRACTION_SIMPLIFICATION_4DIGIT_CONFIG",
    "FractionSimplification2DigitGenerator",  # 3.1.1
    "FractionSimplification3DigitGenerator",  # 3.1.2
    "FractionSimplification4DigitGenerator",  # 3.1.3
    # Core V2 generators (3.2-3.7)
    "FractionGenerator",
    "FractionSameDenomGenerator",      # 3.2
    "FractionDiffDenomGenerator",      # 3.3
    "FractionMulGenerator",            # 3.4
    "FractionDivGenerator",            # 3.5
    "MixedNumberAddSubGenerator",      # 3.6
    "MixedNumberMulDivGenerator",      # 3.7
    # Advanced V2 generators (3.7.2, 3.8-3.14)
    "ScaledDenomAddSubGenerator",
    "ScaledDenomMulDivGenerator",
    "FractionSmall2DigitDenomAddSubGenerator",  # 3.7.2
    "Fraction2DigitDenomAddSubGenerator",   # 3.8
    "Fraction2DigitDenomMulDivGenerator",   # 3.9
    # 3.10.x sub-substages
    "Fraction3DigitDenomAddSub1dNumGenerator",  # 3.10.1
    "Fraction3DigitDenomAddSub2dNumGenerator",  # 3.10.2
    "Fraction3DigitDenomAddSub3dNumGenerator",  # 3.10.3
    # 3.11.x sub-substages
    "FractionMixedDenomMulDivGenerator",        # 3.11.1 (bridge)
    "Fraction3DigitDenomMulDiv1dNumGenerator",  # 3.11.2
    "Fraction3DigitDenomMulDiv2dNumGenerator",  # 3.11.3
    "Fraction3DigitDenomMulDiv3dNumGenerator",  # 3.11.4
    "FractionComparisonGenerator",           # 3.12
    "FractionMultiStepGenerator",            # 3.13
    "FractionMultiStep2OpAddSubGenerator",   # 3.13.1
    "FractionMultiStep2OpMixedGenerator",    # 3.13.2
    "FractionMultiStep3OpGenerator",         # 3.13.3
    "FractionMultiStepParensGenerator",      # 3.13.4
    "FractionToDecimalGenerator",            # 3.14
    # Negative fraction V2 generators (3.15.X)
    "NegativeFractionAddSubGenerator",       # Base class
    "NegativeFractionMulDivGenerator",       # Base class
    "NegativeFractionMixedGenerator",        # Base class
    "NegativeFractionCompareGenerator",      # Base class
    "NegativeFractionAddSub3151",            # 3.15.1
    "NegativeFractionMulDiv3152",            # 3.15.2
    "NegativeFractionMixed31531",            # 3.15.3.1
    "NegativeFractionMixed31532",            # 3.15.3.2
    "NegativeFractionMixed31533",            # 3.15.3.3
    "NegativeFractionCompare3154",           # 3.15.4
    # Utility functions (v1)
    "lcm",
    "simplify_fraction",
    "latex_frac",
    # Utility functions (v2)
    "gcd_func",
    "lcm_func",
    "mixed_to_improper",
    "improper_to_mixed",
    "format_fraction",
    "format_mixed",
]
