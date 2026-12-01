"""
Number theory generators for the curriculum.

Legacy number-theory drills:
- Divisibility tests (by 2, 3, 4, 5, 6, 8, 9, 10, 11)
- Prime factorization and primality testing
- GCD and LCM computation
- Modular arithmetic and linear congruences

Stage 8: Number Theory Strategy
- Residue classes and modular contradiction
- Euclidean gcd structure and valuations
- Divisibility constraints and Diophantine families
- Pythagorean parametrization

All generators produce problems with LaTeX formatting and
reasoning traces suitable for scratch pad training.
"""

from olympiad_data.generators.number_theory.divisibility import (
    DivisibilityTestGenerator,
)
from olympiad_data.generators.number_theory.primes import (
    PrimeFactorizationGenerator,
    IsPrimeGenerator,
)
from olympiad_data.generators.number_theory.gcd_lcm import (
    GCDGenerator,
    LCMGenerator,
)
from olympiad_data.generators.number_theory.modular import (
    ModularArithmeticGenerator,
    ModularEquationGenerator,
)
from olympiad_data.generators.number_theory.diophantine import (
    LinearDiophantineGenerator,
    PythagoreanTriplesGenerator,
)
from olympiad_data.generators.number_theory.strategy import (
    ResidueClassCasesGenerator,
    ModularContradictionGenerator,
    GcdEuclideanStructureGenerator,
    PrimeValuationGenerator,
    DivisibilityConstraintsGenerator,
    DiophantineFamilyGenerator,
    PythagoreanParamGenerator,
)
from olympiad_data.generators.number_theory.advanced_strategy import (
    ModularObstructionGenerator,
    ValuationLiftingGenerator,
    OrderModuloGenerator,
    InfiniteDescentGenerator,
    VietaJumpingGenerator,
    GcdNormalizationGenerator,
    CrtConstructionGenerator,
    BoundingIntegerSolutionsGenerator,
)
from olympiad_data.generators.number_theory.theorem_families import (
    NonCoprimeCrtGenerator,
    ModularInverseGcdGenerator,
    EulerFermatWilsonGenerator,
    MultiplicativeFunctionsGenerator,
    QuadraticResiduesGenerator,
    PellTypeGenerator,
    SumTwoSquaresGenerator,
    ExponentialDiophantineGenerator,
    PadicEdgeCasesGenerator,
    NtRecognitionDistractorsGenerator,
    EulerFermatWilsonProofGenerator,
    NonCoprimeLinearCongruencesGenerator,
    CrtCompatibilityGraphGenerator,
    MultiplicativeFunctionsProofGenerator,
    QuadraticResidueContradictionsGenerator,
    LtePadicProofGenerator,
    InfiniteDescentIiGenerator,
    VietaJumpingIiGenerator,
    PellRecurrenceSolutionsGenerator,
    SumTwoSquaresObstructionsGenerator,
    ExponentialDiophantineAssemblyGenerator,
    NtMultiLemmaAssemblyGenerator,
)
__all__ = [
    # Divisibility
    "DivisibilityTestGenerator",
    # Primes
    "PrimeFactorizationGenerator",
    "IsPrimeGenerator",
    # GCD/LCM
    "GCDGenerator",
    "LCMGenerator",
    # Modular arithmetic
    "ModularArithmeticGenerator",
    "ModularEquationGenerator",
    # Legacy Diophantine & Pythagorean
    "LinearDiophantineGenerator",
    "PythagoreanTriplesGenerator",
    # Stage 8 - Number theory strategy
    "ResidueClassCasesGenerator",
    "ModularContradictionGenerator",
    "GcdEuclideanStructureGenerator",
    "PrimeValuationGenerator",
    "DivisibilityConstraintsGenerator",
    "DiophantineFamilyGenerator",
    "PythagoreanParamGenerator",
    # Stage 16 - Advanced number theory strategy
    "ModularObstructionGenerator",
    "ValuationLiftingGenerator",
    "OrderModuloGenerator",
    "InfiniteDescentGenerator",
    "VietaJumpingGenerator",
    "GcdNormalizationGenerator",
    "CrtConstructionGenerator",
    "BoundingIntegerSolutionsGenerator",
    # Stage 16/23 - Number theory theorem families
    "NonCoprimeCrtGenerator",
    "ModularInverseGcdGenerator",
    "EulerFermatWilsonGenerator",
    "MultiplicativeFunctionsGenerator",
    "QuadraticResiduesGenerator",
    "PellTypeGenerator",
    "SumTwoSquaresGenerator",
    "ExponentialDiophantineGenerator",
    "PadicEdgeCasesGenerator",
    "NtRecognitionDistractorsGenerator",
    "EulerFermatWilsonProofGenerator",
    "NonCoprimeLinearCongruencesGenerator",
    "CrtCompatibilityGraphGenerator",
    "MultiplicativeFunctionsProofGenerator",
    "QuadraticResidueContradictionsGenerator",
    "LtePadicProofGenerator",
    "InfiniteDescentIiGenerator",
    "VietaJumpingIiGenerator",
    "PellRecurrenceSolutionsGenerator",
    "SumTwoSquaresObstructionsGenerator",
    "ExponentialDiophantineAssemblyGenerator",
    "NtMultiLemmaAssemblyGenerator",
]
