"""
Algebra generators for Stage 5-6 of the curriculum.

Stage 5: Pre-Algebra
- Linear equations (one-step, two-step)
- Variable evaluation

Stage 6: Algebra I
- Quadratic equations (factoring, quadratic formula)
- Systems of equations (2 variables)
- Polynomial expansion and factoring

All generators produce problems with LaTeX formatting and
reasoning traces suitable for scratch pad training.
"""

import mmc.generators.algebra.pre_algebra  # noqa: F401 — registers stage 5 generators
import mmc.generators.algebra.literal_equations  # noqa: F401 — registers stage 5.8 generators
import mmc.generators.algebra.formula_substitution  # noqa: F401 — registers stage 5.9 generators
import mmc.generators.algebra.slope_linear  # noqa: F401 — registers stage 5.10 generators
import mmc.generators.algebra.functions  # noqa: F401 — registers stage 5.11 + 6.14 generators
import mmc.generators.algebra.literal_equations_advanced  # noqa: F401 — registers stage 6.13
import mmc.generators.algebra.piecewise  # noqa: F401 — registers stage 6.16
import mmc.generators.algebra.sequences_v2  # noqa: F401 — registers stage 6.15
import mmc.generators.algebra.completing_square  # noqa: F401 — registers stage 6.3.7-8
import mmc.generators.algebra.exponential_equations  # noqa: F401 — registers stage 6.10.4-6
import mmc.generators.algebra.compound_inequalities  # noqa: F401 — registers stage 6.12.4-5
import mmc.generators.algebra.function_behavior  # noqa: F401 — registers stage 6.17
import mmc.generators.algebra.case_reasoning  # noqa: F401 — registers stage 6.18-6.20
import mmc.generators.algebra.modeling_scale  # noqa: F401 — registers stage 6.21-6.22
import mmc.generators.algebra.strategy_bridge  # noqa: F401 — registers stage 7 generators
import mmc.generators.algebra.strategy_advanced  # noqa: F401 — registers stage 12 generators
import mmc.generators.algebra.inequality_strategy  # noqa: F401 — registers stage 13 generators
import mmc.generators.algebra.functional_equation_strategy  # noqa: F401 — registers stage 14 generators
import mmc.generators.algebra.olympiad_expansion  # noqa: F401 — registers stage 12-14/22 expansion generators
import mmc.generators.algebra.algebra_core  # noqa: F401 — registers stage 6 generators
import mmc.generators.algebra.algebra_advanced  # noqa: F401 — registers stage 6 advanced generators

from mmc.generators.algebra.linear import (
    OneStepLinearEquationGenerator,
    TwoStepLinearEquationGenerator,
    LinearEquationGenerator,
)
from mmc.generators.algebra.evaluation import (
    VariableEvaluationGenerator,
)
from mmc.generators.algebra.quadratic import (
    QuadraticFactoringGenerator,
    QuadraticFormulaGenerator,
    QuadraticEquationGenerator,
)
from mmc.generators.algebra.systems import (
    SystemsOfEquationsGenerator,
)
from mmc.generators.algebra.polynomials import (
    PolynomialExpansionGenerator,
    PolynomialFactoringGenerator,
)
from mmc.generators.algebra.exponents import (
    ExponentBasicGenerator,
    ExponentRulesGenerator,
)
from mmc.generators.algebra.roots import (
    SquareRootGenerator,
    RootSimplifyGenerator,
)
from mmc.generators.algebra.logarithms import (
    LogarithmBasicGenerator,
    LogarithmPropertiesGenerator,
    LogarithmNaturalGenerator,
)
from mmc.generators.algebra.sequences import (
    FibonacciSequenceGenerator,
)
from mmc.generators.algebra.series import (
    SigmaNotationGenerator,
)
from mmc.generators.algebra.complex import (
    ComplexBasicGenerator,
    ComplexMultiplyGenerator,
    ComplexDivideGenerator,
)
from mmc.generators.algebra.inequalities import (
    LinearInequalityGenerator,
    QuadraticInequalityGenerator,
)
from mmc.generators.algebra.absolute_value import (
    AbsoluteValueEquationGenerator,
    AbsoluteValueInequalityGenerator,
)
from mmc.generators.algebra.strategy_advanced import (
    HiddenFactorizationStage12Generator,
    IdentityConstructionStage12Generator,
    ParameterCasesStage12Generator,
    PolynomialRootConstraintsStage12Generator,
    RationalizationConjugatesStage12Generator,
    SubstitutionChoiceStage12Generator,
    SymmetricExpressionStage12Generator,
    VietaTransformStage12Generator,
)
from mmc.generators.algebra.inequality_strategy import (
    AmGmDirectGenerator,
    CauchyEngelGenerator,
    EqualityCaseTrackingGenerator,
    IntervalSplittingGenerator,
    MonotonicBoundGenerator,
    ProveExtremumGenerator,
    RearrangementOrderingGenerator,
    SymmetricReductionInequalityGenerator,
)
from mmc.generators.algebra.functional_equation_strategy import (
    BranchConstraintsGenerator,
    CompareSubstitutionsGenerator,
    ConstrainedCauchyGenerator,
    FiniteDomainTableGenerator,
    InjectiveSurjectiveGenerator,
    ParityAdditivityGenerator,
    PlugIdentityValuesGenerator,
    ProveUniquenessGenerator,
)

__all__ = [
    # Stage 5 - Pre-Algebra
    "OneStepLinearEquationGenerator",
    "TwoStepLinearEquationGenerator",
    "LinearEquationGenerator",
    "VariableEvaluationGenerator",
    # Stage 5.6 - Linear Inequalities
    "LinearInequalityGenerator",
    # Stage 6 - Algebra I
    "QuadraticFactoringGenerator",
    "QuadraticFormulaGenerator",
    "QuadraticEquationGenerator",
    "SystemsOfEquationsGenerator",
    "PolynomialExpansionGenerator",
    "PolynomialFactoringGenerator",
    # Stage 6.9-6.11 - Inequalities & Absolute Value
    "QuadraticInequalityGenerator",
    "AbsoluteValueEquationGenerator",
    "AbsoluteValueInequalityGenerator",
    # Stage 10.1-10.2 - Exponents
    "ExponentBasicGenerator",
    "ExponentRulesGenerator",
    # Stage 10.3-10.4 - Roots
    "SquareRootGenerator",
    "RootSimplifyGenerator",
    # Stage 10.5-10.7 - Logarithms
    "LogarithmBasicGenerator",
    "LogarithmPropertiesGenerator",
    "LogarithmNaturalGenerator",
    # Sequences (quarantined at -2). The arithmetic/geometric pair was
    # deleted 2026-08-01: superseded by the LIVE `arith_seq` (6.15.1) and
    # `geom_seq` (6.15.3) in the same file. See sequences.__doc__.
    "FibonacciSequenceGenerator",
    # Series (quarantined at -2). The arithmetic/geometric pair was deleted
    # 2026-08-01: superseded by the LIVE `arith_series` (6.15.2) and
    # `geom_series` (6.15.4) in the same file. See series.__doc__.
    "SigmaNotationGenerator",
    # Stage 10.14-10.16 - Complex Numbers
    "ComplexBasicGenerator",
    "ComplexMultiplyGenerator",
    "ComplexDivideGenerator",
    # Stage 12 - Algebraic Strategy II
    "HiddenFactorizationStage12Generator",
    "SubstitutionChoiceStage12Generator",
    "VietaTransformStage12Generator",
    "SymmetricExpressionStage12Generator",
    "ParameterCasesStage12Generator",
    "RationalizationConjugatesStage12Generator",
    "PolynomialRootConstraintsStage12Generator",
    "IdentityConstructionStage12Generator",
    # Stage 13 - Inequalities and Bounding
    "AmGmDirectGenerator",
    "CauchyEngelGenerator",
    "RearrangementOrderingGenerator",
    "MonotonicBoundGenerator",
    "EqualityCaseTrackingGenerator",
    "SymmetricReductionInequalityGenerator",
    "IntervalSplittingGenerator",
    "ProveExtremumGenerator",
    # Stage 14 - Functional Equations
    "PlugIdentityValuesGenerator",
    "CompareSubstitutionsGenerator",
    "InjectiveSurjectiveGenerator",
    "ParityAdditivityGenerator",
    "ConstrainedCauchyGenerator",
    "FiniteDomainTableGenerator",
    "BranchConstraintsGenerator",
    "ProveUniquenessGenerator",
]
