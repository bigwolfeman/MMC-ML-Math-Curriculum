"""
Reasoning strategies for problem generation.

This module provides reusable reasoning strategy classes that encapsulate
the logic for generating step-by-step solutions. Strategies are extracted
from the original inline code in generators to improve maintainability
and enable reuse across different generator implementations.

Each strategy follows the ReasoningStrategy protocol:
    - generate_steps(problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]

Example:
    >>> from olympiad_data.generators.reasoning import CarryPatternStrategy
    >>> strategy = CarryPatternStrategy()
    >>> steps = strategy.generate_steps({"a": 47, "b": 38, "result": 85})
    >>> for step in steps:
    ...     print(step.content)
    $4|7 + 3|8$
    C:0|1|0
    $= 8|5$

Available Strategies:

Arithmetic (Stage 2):
    - CarryPatternStrategy: Addition with carry notation
    - BorrowPatternStrategy: Subtraction with borrow notation
    - DistributiveStrategy: Multiplication using distributive property
    - PlaceValueMultiplicationStrategy: Multi-digit multiplication with explicit partials
    - LongDivisionStrategy: Step-by-step long division
    - VerifyFactorizationStrategy: Division with multiplication verification
    - ModulusDecomposeStrategy: Modulus with quotient decomposition
    - SimpleComputeStrategy: Simple two-step reasoning (comparison, etc.)

Fractions (Stage 3):
    - SameDenomAddSubStrategy: Same denominator add/sub (3.1)
    - LCDAddSubStrategy: Different denominator add/sub with LCD (3.2, 3.7, 3.9)
    - FractionMulStrategy: Fraction multiplication (3.3, 3.8, 3.10)
    - FractionDivStrategy: Fraction division (3.4, 3.8, 3.10)
    - MixedNumberConvertStrategy: Mixed number operations (3.5, 3.6)
    - FractionCompareStrategy: Fraction comparison via cross multiply (3.11)
    - FractionToDecimalStrategy: Fraction to decimal conversion (3.13)
    - NegativeFractionStrategy: Wrapper for negative fraction ops (3.14.X)
    - NegativeFractionCompareStrategy: Negative fraction comparison (3.14.4)

Helper Functions:
    - compute_carry_pattern: Get carry pattern string for addition
    - compute_borrow_pattern: Get borrow pattern string for subtraction
"""

from olympiad_data.generators.reasoning.arithmetic import (
    # Protocol
    ReasoningStrategy,
    # Strategies
    CarryPatternStrategy,
    BorrowPatternStrategy,
    DistributiveStrategy,
    PlaceValueMultiplicationStrategy,
    LongDivisionStrategy,
    VerifyFactorizationStrategy,
    ModulusDecomposeStrategy,
    SimpleComputeStrategy,
    # Helper functions
    compute_carry_pattern,
    compute_borrow_pattern,
)

from olympiad_data.generators.reasoning.fractions import (
    SameDenomAddSubStrategy,
    LCDAddSubStrategy,
    FractionMulStrategy,
    FractionDivStrategy,
    MixedNumberConvertStrategy,
    FractionCompareStrategy,
    FractionToDecimalStrategy,
    NegativeFractionStrategy,
    NegativeFractionCompareStrategy,
)


__all__ = [
    # Protocol
    "ReasoningStrategy",
    # Arithmetic Strategies (Stage 2)
    "CarryPatternStrategy",
    "BorrowPatternStrategy",
    "DistributiveStrategy",
    "PlaceValueMultiplicationStrategy",
    "LongDivisionStrategy",
    "VerifyFactorizationStrategy",
    "ModulusDecomposeStrategy",
    "SimpleComputeStrategy",
    # Fraction Strategies (Stage 3)
    "SameDenomAddSubStrategy",
    "LCDAddSubStrategy",
    "FractionMulStrategy",
    "FractionDivStrategy",
    "MixedNumberConvertStrategy",
    "FractionCompareStrategy",
    "FractionToDecimalStrategy",
    "NegativeFractionStrategy",
    "NegativeFractionCompareStrategy",
    # Helper functions
    "compute_carry_pattern",
    "compute_borrow_pattern",
]
