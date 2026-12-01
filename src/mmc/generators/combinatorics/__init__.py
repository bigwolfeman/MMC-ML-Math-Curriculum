"""
Combinatorics generators for Stage 8 of the curriculum.

Stage 8: Combinatorics
- Counting (multiplication principle)
- Permutations P(n, r)
- Combinations C(n, r) / binomial coefficients
- Basic probability

All generators produce problems with LaTeX formatting and
reasoning traces suitable for scratch pad training.

Notation conventions:
- Permutations: $P(n, r)$ or $n!$
- Combinations: $\\binom{n}{r}$ or $C(n, r)$
- Probability: Fractions (not decimals)
"""

from mmc.generators.combinatorics.counting import (
    BasicCountingGenerator,
)
from mmc.generators.combinatorics.permutations import (
    PermutationGenerator,
)
from mmc.generators.combinatorics.combinations import (
    CombinationGenerator,
)
from mmc.generators.combinatorics.probability import (
    BasicProbabilityGenerator,
)
from mmc.generators.combinatorics.advanced_combinatorics import (
    InclusionExclusionGenerator,
    BinomialExpansionGenerator,
    PascalsTriangleGenerator,
    StarsAndBarsGenerator,
    CombinationsWithRepetitionGenerator,
    DerangementsGenerator,
)
from mmc.generators.combinatorics.strategy import (
    BijectionStrategyGenerator,
    ComplementCountingGenerator,
    DoubleCountingStrategyGenerator,
    ExtremalPrincipleGenerator,
    GraphInterpretationGenerator,
    InclusionExclusionAuditGenerator,
    InvariantStrategyGenerator,
    PigeonholeGenerator,
    RecurrenceStateSelectionGenerator,
)
import mmc.generators.combinatorics.deep_strategy  # noqa: F401 — registers stage 15/20 expansion generators

__all__ = [
    # Counting
    "BasicCountingGenerator",
    # Permutations
    "PermutationGenerator",
    # Combinations
    "CombinationGenerator",
    # Probability
    "BasicProbabilityGenerator",
    # Stage 8 extensions
    "InclusionExclusionGenerator",
    "BinomialExpansionGenerator",
    "PascalsTriangleGenerator",
    "StarsAndBarsGenerator",
    "CombinationsWithRepetitionGenerator",
    "DerangementsGenerator",
    # Stage 15 - Combinatorics Strategy
    "ComplementCountingGenerator",
    "DoubleCountingStrategyGenerator",
    "BijectionStrategyGenerator",
    "RecurrenceStateSelectionGenerator",
    "InvariantStrategyGenerator",
    "ExtremalPrincipleGenerator",
    "PigeonholeGenerator",
    "GraphInterpretationGenerator",
    "InclusionExclusionAuditGenerator",
]
