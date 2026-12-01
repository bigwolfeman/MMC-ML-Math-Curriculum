#!/usr/bin/env python3
"""
Problem generators module for the olympiad_data library.

This module provides the infrastructure for problem generation across
mathematical domains. It exports:

- ProblemGenerator: Abstract base class for all generators
- GeneratorRegistry: Central registry with decorator-based registration
- Domain: Mathematical domain classification enum
- ReasoningStep: Immutable reasoning step dataclass
- Problem: Immutable problem dataclass
- register: Convenience decorator for registration

Quick Start:
    >>> from olympiad_data.generators import (
    ...     ProblemGenerator,
    ...     GeneratorRegistry,
    ...     Domain,
    ...     ReasoningStep,
    ...     Problem,
    ...     register,
    ... )
    >>>
    >>> @register("my_addition")
    ... class MyAdditionGenerator(ProblemGenerator):
    ...     @property
    ...     def stage(self) -> int:
    ...         return 1
    ...
    ...     @property
    ...     def domain(self) -> Domain:
    ...         return Domain.ARITHMETIC
    ...
    ...     @property
    ...     def problem_types(self) -> list:
    ...         return ["my_addition"]
    ...
    ...     def generate(self, problem_type=None, difficulty=0.5):
    ...         # Implementation
    ...         pass
    ...
    ...     def generate_reasoning(self, problem_data):
    ...         # Implementation
    ...         pass
    >>>
    >>> # Later use:
    >>> gen = GeneratorRegistry.get("my_addition")
    >>> problem = gen.generate(difficulty=0.7)

Domain-Specific Generator Subpackages:
    - generators.arithmetic: Addition, subtraction, multiplication, division (Stage 0-2)
    - generators.fractions: Fraction operations, simplification, conversion (Stage 3)
    - generators.algebra: Algebra through strategy bridge topics (Stage 5-7)
    - generators.number_theory: Number-theory strategy and legacy drills (Stage 8)
    - generators.combinatorics: Counting, permutations, combinations, probability (Stage 10+)
    - generators.geometry: Shapes, coordinate geometry, triangles, circles (Stage 9)
    - generators.competition: AMC and AIME level problems (Stage 11-12)

Architecture Notes:
    The generator system follows a plugin architecture pattern:

    1. Registration: Generators register via @register("name") decorator
    2. Discovery: Registry indexes by stage and domain for efficient lookup
    3. Generation: Call generate() to produce Problem instances
    4. Flow: Problem -> (WordSpinner) -> SpunProblem -> (Formatter) -> output

    This design enables:
    - Easy addition of new generators without modifying core code
    - Curriculum-aware problem selection via for_stage()
    - Domain-based filtering via for_domain()
    - Consistent interface across all mathematical domains

V2 Architecture (Config-Driven Generators):
    The arithmetic generators have been refactored to a modular, config-driven
    architecture. The key components are:

    Config Types (generators.config):
        - OperandShape: Defines exact digit counts for operands (e.g., 3-digit + 2-digit)
        - ShapeMatrix: Collection of shapes with commutation rules
        - StageConfig: Full stage configuration with shapes and difficulty tiers
        - DifficultyTier: Maps difficulty ranges to operand constraints

    Reasoning Strategies (generators.reasoning):
        - CarryPatternStrategy: Generates carry notation for addition (C:1|0|0)
        - BorrowPatternStrategy: Generates borrow notation for subtraction (B:0|1|0)
        - DistributiveStrategy: Decomposes multiplication using distributive property
        - VerifyFactorizationStrategy: Shows division as multiplication verification

    Base Classes (generators.arithmetic.binary_op):
        - BinaryOpGenerator: Abstract base for all binary operation generators
          with config-driven shape sampling and reasoning integration

    V2 Generator Modules (generators.arithmetic.*_v2):
        - addition_v2: AdditionGenerator, Addition2aV2, Addition2fV2, Addition2hV2
        - subtraction_v2: SubtractionGenerator, Subtraction2bV2, etc.
        - multiplication_v2: MultiplicationGenerator with distributive reasoning
        - division_v2: DivisionGenerator with long division steps
        - modulus_v2: ModulusGenerator for remainder operations
        - mixed_v2: MixedOpsGenerator for multi-operation problems
        - comparison_v2: ComparisonGenerator for inequality problems
        - negative_v2: Generators for negative number operations

    Migration Notes:
        - Legacy generators in substage_basic.py are deprecated
        - V2 generators are registered under temporary names (e.g., addition_2a_v2)
        - After validation, V2 will replace legacy registrations
        - Import bridge provides backward compatibility for both class names
"""

# Base classes and types
from .base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)

# Registry and registration
from .registry import (
    GeneratorRegistry,
    register,
)

# Import subpackages to trigger generator registration
# Each subpackage's __init__.py imports its generators, which run their
# @register decorators, populating the GeneratorRegistry.
from olympiad_data.generators import formatting  # noqa: F401 (Stage 1 - format only)
from olympiad_data.generators import arithmetic  # noqa: F401 (Stage 0-2)
from olympiad_data.generators import fractions  # noqa: F401 (Stage 3)
from olympiad_data.generators import algebra  # noqa: F401 (Stage 5-7)
from olympiad_data.generators import number_theory  # noqa: F401 (Stage 8)
from olympiad_data.generators import combinatorics  # noqa: F401 (Stage 10+)
from olympiad_data.generators import geometry  # noqa: F401 (Stage 9)
from olympiad_data.generators import decimals  # noqa: F401 (Stage 4)
from olympiad_data.generators import strategy_recognition  # noqa: F401 (Stage 17)
from olympiad_data.generators import formalization_bridge  # noqa: F401 (Stage 18)
from olympiad_data.generators import mixed_assembly  # noqa: F401 (Stage 19)
from olympiad_data.generators import olympiad_capstone  # noqa: F401 (Stage 17-24 expansion)
from olympiad_data.generators import formal_bridge  # noqa: F401 (Stage 29)
from olympiad_data.generators import imo_lite_stage30  # noqa: F401 (Stage 30 certified IMO-lite)
from olympiad_data.generators import probability_stats  # noqa: F401 (Stage 31)
from olympiad_data.generators import linear_algebra  # noqa: F401 (Stages 32-33)
from olympiad_data.generators import boolean_logic  # noqa: F401 (Stage 34)
from olympiad_data.generators import discrete_structures  # noqa: F401 (Stage 35)
from olympiad_data.generators import calculus_foundations  # noqa: F401 (Stage 36)
from olympiad_data.generators import ml_math_bridge  # noqa: F401 (Stage 37)
from olympiad_data.generators import abstract_algebra  # noqa: F401 (Stage 38-40 finite algebra)
from olympiad_data.generators import rounded_closure  # noqa: F401 (Stage 41-57 rounded closure)
from olympiad_data.generators import verified_goal  # noqa: F401 (Stage 58-62 verified goal layer)
from olympiad_data.generators import verified_goal_breadth  # noqa: F401 (Stage 71-84 breadth verified goal layer)
from olympiad_data.generators import verified_goal_breadth_c1  # noqa: F401 (breadth cluster: stages 72,73)
from olympiad_data.generators import verified_goal_breadth_c2  # noqa: F401 (breadth cluster: stages 74,75,76)
from olympiad_data.generators import verified_goal_breadth_c3  # noqa: F401 (breadth cluster: stages 77,78,79,80)
from olympiad_data.generators import verified_goal_breadth_c4  # noqa: F401 (breadth cluster: stages 81,82,83,84)
from olympiad_data.generators import verified_goal_siblings  # noqa: F401 (71-84 grounded-question sibling stages)
from olympiad_data.generators import optimization  # noqa: F401 (Stage 65-70 optimization theory)
from olympiad_data.generators import word_problems  # noqa: F401 (Stage 2.95 word-problem extraction bridge)
from olympiad_data.generators import react_bridge  # noqa: F401 (Stage 2.96-2.98 ReAct common-knowledge+math bridge)
from olympiad_data.generators import ir_bridge  # noqa: F401 (Band 85 typed-IR bridge over certified real-NL datasets)
from olympiad_data.generators import proof_machinery  # noqa: F401
from olympiad_data.generators import proof_machinery_atoms_refute  # noqa: F401  (Wave B2 24/25)
from olympiad_data.generators import proof_machinery_descent_geo  # noqa: F401  (Wave B2 26/27)
from olympiad_data.generators import proof_machinery_b3a  # noqa: F401  (Wave B3 refute/misc)
from olympiad_data.generators import proof_machinery_b3b  # noqa: F401  (Wave B3 geo) (Stage 24-27 ATOMS/REFUTE/DESCENT/GEO proof machinery)
from olympiad_data.generators import proof_verbs  # noqa: F401 (Stage 34.13-34.21 proof-verb layer)
from olympiad_data.generators import beside_siblings  # noqa: F401 (SIB-BESIDE sibling stages: 8, 15, 16, 23, 24-27, 32)


__all__ = [
    # Core types
    "Domain",
    "ReasoningStep",
    "Problem",
    # Base class
    "ProblemGenerator",
    # Registry
    "GeneratorRegistry",
    "register",
    # Subpackages (import to access domain-specific generators)
    "formatting",
    "arithmetic",
    "fractions",
    "algebra",
    "number_theory",
    "combinatorics",
    "geometry",
    "decimals",
    "strategy_recognition",
    "formalization_bridge",
    "mixed_assembly",
    "olympiad_capstone",
    "formal_bridge",
    "imo_lite_stage30",
    "probability_stats",
    "linear_algebra",
    "boolean_logic",
    "discrete_structures",
    "calculus_foundations",
    "ml_math_bridge",
    "abstract_algebra",
    "rounded_closure",
    "verified_goal",
    "verified_goal_breadth",
    "optimization",
]

__version__ = "0.1.0"
