"""
Arithmetic generators for Stages 1-6 of the curriculum.

Stage 1: Single-digit arithmetic (+, -, *, /)
Stage 2: 2-digit arithmetic with dual format
Stage 3: 3-digit arithmetic with dual format
Stage 4: 4-digit arithmetic with dual format
Stage 5: 5-digit arithmetic with dual format
Stage 6: 6-digit arithmetic with dual format

All generators produce problems with LaTeX formatting and
reasoning traces suitable for scratch pad training.
"""

from olympiad_data.generators.arithmetic.addition import (
    SingleDigitAdditionGenerator,
    TwoDigitAdditionGenerator,
    ThreeDigitAdditionGenerator,
    FourDigitAdditionGenerator,
    FiveDigitAdditionGenerator,
    SixDigitAdditionGenerator,
    MultiDigitAdditionAlias as MultiDigitAdditionGenerator,  # Backward compat
    generate_addition_problem,
)
from olympiad_data.generators.arithmetic.subtraction import (
    SingleDigitSubtractionGenerator,
    TwoDigitSubtractionGenerator,
    ThreeDigitSubtractionGenerator,
    FourDigitSubtractionGenerator,
    FiveDigitSubtractionGenerator,
    SixDigitSubtractionGenerator,
    MultiDigitSubtractionAlias as MultiDigitSubtractionGenerator,  # Backward compat
)
from olympiad_data.generators.arithmetic.multiplication import (
    SingleDigitMultiplicationGenerator,
    TwoDigitMultiplicationGenerator,
    ThreeDigitMultiplicationGenerator,
    FourDigitMultiplicationGenerator,
    FiveDigitMultiplicationGenerator,
    SixDigitMultiplicationGenerator,
    MultiDigitMultiplicationAlias as MultiDigitMultiplicationGenerator,  # Backward compat
)
from olympiad_data.generators.arithmetic.division import (
    SingleDigitDivisionGenerator,
    TwoDigitDivisionGenerator,
    ThreeDigitDivisionGenerator,
    FourDigitDivisionGenerator,
    FiveDigitDivisionGenerator,
    SixDigitDivisionGenerator,
    MultiDigitDivisionAlias as MultiDigitDivisionGenerator,  # Backward compat
    generate_division_problem,
)
from olympiad_data.generators.arithmetic.mixed import (
    OrderOfOperationsGenerator,
)
from olympiad_data.generators.arithmetic.substage_basic import (
    AdditionSubstage2a,
    SubtractionSubstage2b,
    MultiplicationSubstage2c,
    DivisionSubstage2d,
    ModulusSubstage2e,
)

# V2 generators (config-driven architecture)
# Import to trigger registration
from olympiad_data.generators.arithmetic import addition_v2  # noqa: F401
from olympiad_data.generators.arithmetic import subtraction_v2  # noqa: F401
from olympiad_data.generators.arithmetic import multiplication_v2  # noqa: F401
from olympiad_data.generators.arithmetic import division_v2  # noqa: F401
from olympiad_data.generators.arithmetic import modulus_v2  # noqa: F401
from olympiad_data.generators.arithmetic import comparison_v2  # noqa: F401
from olympiad_data.generators.arithmetic import mixed_v2  # noqa: F401
from olympiad_data.generators.arithmetic import pemdas_v2  # noqa: F401

__all__ = [
    # Stage 1 (single digit)
    "SingleDigitAdditionGenerator",
    "SingleDigitSubtractionGenerator",
    "SingleDigitMultiplicationGenerator",
    "SingleDigitDivisionGenerator",
    # Multi-digit addition with dual format (Stages 2-6)
    "TwoDigitAdditionGenerator",
    "ThreeDigitAdditionGenerator",
    "FourDigitAdditionGenerator",
    "FiveDigitAdditionGenerator",
    "SixDigitAdditionGenerator",
    "generate_addition_problem",
    # Multi-digit subtraction with dual format (Stages 2-6)
    "TwoDigitSubtractionGenerator",
    "ThreeDigitSubtractionGenerator",
    "FourDigitSubtractionGenerator",
    "FiveDigitSubtractionGenerator",
    "SixDigitSubtractionGenerator",
    # Multi-digit multiplication with dual format (Stages 2-6)
    "TwoDigitMultiplicationGenerator",
    "ThreeDigitMultiplicationGenerator",
    "FourDigitMultiplicationGenerator",
    "FiveDigitMultiplicationGenerator",
    "SixDigitMultiplicationGenerator",
    # Multi-digit division with dual format (Stages 2-6) - integer results only
    "TwoDigitDivisionGenerator",
    "ThreeDigitDivisionGenerator",
    "FourDigitDivisionGenerator",
    "FiveDigitDivisionGenerator",
    "SixDigitDivisionGenerator",
    "generate_division_problem",
    # Legacy/backward compatibility
    "MultiDigitAdditionGenerator",
    "MultiDigitSubtractionGenerator",
    "MultiDigitMultiplicationGenerator",
    "MultiDigitDivisionGenerator",
    "OrderOfOperationsGenerator",
    # Sub-stage generators (2a-2e)
    "AdditionSubstage2a",
    "SubtractionSubstage2b",
    "MultiplicationSubstage2c",
    "DivisionSubstage2d",
    "ModulusSubstage2e",
]
