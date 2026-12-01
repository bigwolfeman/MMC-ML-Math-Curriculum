"""
Decimal generators package (Stage 4.x).

Registers all decimal generators with GeneratorRegistry on import.
Generators become available by name for curriculum lookup.

Stages:
    4.1  decimal_place_value  — Identify digit at a given decimal place
    4.2  decimal_frac_to_dec  — Fraction → decimal (terminating, long-division)
    4.3  decimal_dec_to_frac  — Decimal → fraction (with GCD simplification)
"""

from olympiad_data.generators.decimals.place_value import *  # noqa: F401, F403
from olympiad_data.generators.decimals.conversions import *  # noqa: F401, F403
from olympiad_data.generators.decimals.arithmetic import *  # noqa: F401, F403
from olympiad_data.generators.decimals.mixed_and_comparison import *  # noqa: F401, F403
from olympiad_data.generators.decimals.pemdas_and_negative import *  # noqa: F401, F403

__all__ = [
    "DecimalPlaceValueGenerator",
    "FracToDecGenerator",
    "DecToFracGenerator",
    # Arithmetic generators (stages 4.4.x–4.7.x)
    "DecimalCarryStrategy",
    "DecimalBorrowStrategy",
    "DecimalPlaceValueMulStrategy",
    "DecimalShiftDivStrategy",
    "DecimalAdditionGenerator",
    "DecimalSubtractionGenerator",
    "DecimalMultiplicationGenerator",
    "DecimalDivisionGenerator",
    # Mixed shape + comparison generators (stages 4.8.x–4.9.x)
    "DecimalAddSubMixedGenerator",
    "DecimalMulMixedGenerator",
    "DecimalDivMixedGenerator",
    "DecimalCompareSmallGenerator",
    "DecimalCompareLargeGenerator",
    # PEMDAS generators (stages 4.10.x)
    "DecimalPemdasAddSubChain",
    "DecimalPemdasMulDivChain",
    "DecimalPemdasMulFirst",
    "DecimalPemdasParens",
    "DecimalPemdas3OpFull",
    # Negative decimal generators (stages 4.11.x)
    "DecimalNegativeAddSub",
    "DecimalNegativeMulDiv",
    "DecimalNegativePemdas",
]
