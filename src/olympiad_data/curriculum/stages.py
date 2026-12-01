#!/usr/bin/env python3
"""
Curriculum stage definitions for the olympiad_data library.

This module defines the curriculum progression (0-MAX_STAGE) from pure format learning
through AIME-level competition mathematics. Each stage specifies:

- Vocabulary tier requirements for progressive token revelation
- Allowed mathematical domains
- Reasoning step count constraints
- Word problem configuration
- Mastery threshold for advancement
- Minimum problems required for stage completion
- Dual format flag for pipe|comma answer representation
- Maximum digit constraints for number generation

Stage Mapping (after consolidation):
  Stage 0  - Two-Digit Addition (baseline)
  Stage 1  - Format Only
  Stage 2  - Arithmetic with substages 2.1-2.32
    PHASE 1: Single Operations (1-2 digits) - 2.1-2.5
    PHASE 2: Scale Add/Sub (3-4 digits) - 2.6-2.9
    PHASE 3: Scale Mul/Div (3-4 digits) - 2.10-2.13
    PHASE 4: Mixed Operations (3-4 digits) - 2.14-2.15
    PHASE 5: PEMDAS (1-8 digits) - 2.16-2.19
    PHASE 6: Comparison Operators - 2.20-2.23
    PHASE 7: Negative Numbers - 2.24-2.32
  Stage 3  - Fractions with substages 3.1-3.15
    PHASE 0: Simplification - 3.1.1-3.1.3
    PHASE 1: Foundation (denom 2-10) - 3.2-3.5
    PHASE 2: Mixed Numbers (denom 2-10) - 3.6-3.7
    PHASE 3: Scaled Denominators - 3.8-3.11
      3.11.1: Bridge (mixed 2-digit × 3-digit denom mul/div)
      3.11.2-3.11.4: Both 3-digit denom mul/div (1d/2d/3d num)
    PHASE 4: Advanced - 3.12, 3.13.1-3.13.4, 3.14
    PHASE 5: Negatives - 3.15.1-3.15.4
  Stage 4  - Decimals with substages 4.1-4.11.3 (38 substages)
    PHASE 0: Place Value & Conversion - 4.1-4.3
    PHASE 1: All Ops at 1-2 int digits, 1dp - 4.4.1-4.4.6
    PHASE 2: Scale to 2dp (1-2 int digits) - 4.5.1-4.5.5
    PHASE 3: Scale to 3 int digits (1-2dp) - 4.6.1-4.6.4
    PHASE 4: Scale to 4 int digits (1-3dp) - 4.7.1-4.7.4
    PHASE 5: Mixed Shapes (cross-scale) - 4.8.1-4.8.3
    PHASE 6: Comparison - 4.9.1-4.9.2
    PHASE 7: Mixed Ops & PEMDAS - 4.10.1-4.10.5
    PHASE 8: Negative Decimals - 4.11.1-4.11.3
  Stage 5  - Pre-Algebra with substages 5.1.1-5.11.3
  Stage 6  - Algebra with substages 6.1.1-6.12.3
  Stage 7  - Algebraic Strategy Bridge with substages 7.1-7.7
  Stage 8  - Number Theory Strategy with substages 8.1-8.7
  Stage 9  - Geometry Foundations with substages 9.1-9.9
  Stage 10 - Geometry Strategy with substages 10.1-10.13
  Stage 11 - Geometry Synthesis with substages 11.1-11.19
  Stage 12 - Algebraic Strategy II
  Stage 13 - Inequalities and Bounding
  Stage 14 - Functional Equations
  Stage 15 - Combinatorics Strategy
  Stage 16 - Advanced Number Theory Strategy
  Stage 17 - Mixed Strategy Recognition
  Stage 18 - Formalization Bridge
  Stage 19 - AIME / Olympiad Mixed Assembly
  Stage 20 - Combinatorics Strategy II
  Stage 21 - Geometry Synthesis II
  Stage 22 - Inequality and Functional Equation Proofs
  Stage 23 - Number Theory Theorem Families
  Stage 24 - ATOMS (Formal Proof-State Atoms)
  Stage 25 - REFUTE (Contradiction / Refutation)
  Stage 26 - DESCENT (Descent / Infinite Processes)
  Stage 27 - GEO (Geometry Predicates)
  Stage 28 - IMO-Style Multi-Lemma Proof Assembly
  Stage 29 - Lean/Z3 Bridge
  Stage 30 - IMO-Lite Certified Proofs
  Stage 31 - Probability and Statistics
  Stage 32 - Linear Algebra I
  Stage 33 - Linear Algebra II
  Stage 34 - Boolean Algebra and Logic
  Stage 35 - Sets, Relations, and Discrete Structures
  Stage 36 - Calculus and Analysis Foundations
  Stage 37 - Information Theory and ML Math Bridge
  Stage 38 - Group Theory I
  Stage 39 - Rings, Fields, and Modular Algebra
  Stage 40 - Abstract Algebra Proof Assembly
  Stage 41 - Combinatorial Modeling
  Stage 42 - Combinatorial Counting Proofs
  Stage 43 - Generating Functions and Orbits
  Stage 44 - Inequality Method Selection
  Stage 45 - Inequality Equality and Smoothing
  Stage 46 - Functional Equation Dependency Graphs
  Stage 47 - Functional Equation Classification
  Stage 48 - Geometry Auxiliary Construction
  Stage 49 - Geometry Coordinate and Transform Synthesis
  Stage 50 - Number Theory Theorem Selection
  Stage 51 - Number Theory Proof Assembly
  Stage 52 - Real Analysis Proof Calculus
  Stage 53 - Probability and Statistics II
  Stage 54 - Linear Algebra Proofs
  Stage 55 - Discrete Algorithms and Invariants
  Stage 56 - Abstract Algebra II
  Stage 57 - Formal Proof Atom Bootcamp [RETIRED from sequence 2026-07-19:
             folded 1:1 into the 24-27 ATOMS/REFUTE/DESCENT/GEO proof band
             (TRACES.md §2.3). StageConfig + 57.x generators + rounded_closure
             oracle ops RETAINED as donor code; no run config schedules it.]
  Stage 63 - Radian-Native Geometry Bridge
  Stage 64 - Non-Euclidean and Surface Geometry Bridge
  Stage 71 - Real Analysis I: Sequences and Limits
  Stage 72 - Real Analysis II: Functions and Topology-lite
  Stage 73 - Complex Methods I
  Stage 74 - Discrete Math and Algorithms I
  Stage 75 - Automata, Languages, and Boolean Structure
  Stage 76 - Differential Equations and Dynamical Systems Lite
  Stage 77 - Numerical and Approximation Methods
  Stage 78 - Information Theory and Statistical Learning Theory Lite
  Stage 79 - Mathematical Modeling and Dimensional Reasoning
  Stage 80 - Measure/Integration and Probability Bridge Lite
  Stage 81 - Topology and Geometry of Spaces Lite
  Stage 82 - Category and Structure-Preserving Maps Lite
  Stage 83 - Cross-Domain Synthesis II
  Stage 84 - Broad Proof and Verification Capstone

The stage system follows the key principles:
1. Format before content - Learn structure before math
2. Symbolic before linguistic - Pure math symbols first, words later
3. Single operation before composition - Master 3+5 before 3+5*2
4. Concrete before abstract - Numbers before variables
5. Short chains before long chains - 1-step before 5-step
6. Progressive number magnitude - Single-digit before multi-digit
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import FrozenSet, Optional, Union

from ..core.types import Domain


__all__ = [
    # Core classes
    "StageConfig",
    "SubStageConfig",
    "ArithmeticOp",
    "FractionOp",
    # Configuration dictionaries
    "STAGE_CONFIGS",
    "SUBSTAGE_CONFIGS",
    "ALL_STAGE_CONFIGS",
    "LEGACY_STAGE_MAP",
    # Primary accessors
    "get_stage_config",
    "get_allowed_stages",
    "get_mastery_threshold",
    "get_stages_with_dual_format",
    "get_integer_only_stages",
    # Sub-stage accessors
    "get_substages",
    "get_substage_config",
    "is_substage",
    "get_parent_stage",
    "has_substages",
    "get_substage_order",
    "get_next_substage",
    "get_substages_with_operation",
    # Migration support
    "normalize_stage_id",
    # Type aliases
    "StageIdentifier",
    # Constants
    "MAX_STAGE",
]


# Type alias for stage identifiers (int for legacy stages, str for sub-stages)
StageIdentifier = Union[int, str]


# Arithmetic operations for sub-stage filtering
class ArithmeticOp:
    """Arithmetic operation identifiers for sub-stage constraints."""
    ADD = "add"
    SUB = "sub"
    MUL = "mul"
    DIV = "div"
    MOD = "mod"

    ALL = frozenset({ADD, SUB, MUL, DIV, MOD})


# Fraction operations for sub-stage filtering
class FractionOp:
    """Fraction operation identifiers for sub-stage constraints."""
    SIMPLIFY = "simplify"
    ADD = "add"
    SUB = "sub"
    MUL = "mul"
    DIV = "div"

    ALL = frozenset({SIMPLIFY, ADD, SUB, MUL, DIV})


# Maximum stage number in the curriculum.
# 85 is the typed-IR bridge over real natural-language datasets (GSM8K prose ->
# certified IRRecord traces). It sits last on purpose: it consumes the symbolic
# machinery the earlier bands build rather than teaching any of it.
MAX_STAGE = 85


@dataclass(frozen=True, slots=True)
class StageConfig:
    """
    Configuration for a curriculum stage.

    Each stage represents a level of mathematical complexity with specific
    vocabulary, domain, and mastery requirements. Configurations are
    immutable to prevent runtime modification.

    Attributes:
        stage_num: Stage number (0-MAX_STAGE)
        name: Human-readable stage name
        description: Brief description of stage content
        vocab_tier: Maximum vocabulary tier unlocked at this stage
        allowed_domains: Set of domains that can generate problems for this stage
        min_steps: Minimum reasoning steps for problems at this stage
        max_steps: Maximum reasoning steps for problems at this stage
        word_problems: Whether word problems are enabled
        word_problem_ratio: Fraction of problems that should be word problems (0.0-1.0)
        mastery_threshold: Accuracy required for advancement (0.0-1.0)
        min_problems_for_advancement: Minimum problems completed before advancement
        use_dual_format: Whether to use pipe|comma format in answers (True for stages 1-2)
        max_digits: Maximum digits for numbers in this stage (None = unlimited)
        integer_only: Whether answers must be integers (no decimals/fractions in answer)

    Example:
        >>> config = STAGE_CONFIGS[1]
        >>> print(config.name)
        'Format Only'
        >>> print(config.mastery_threshold)
        0.99
    """

    stage_num: int
    name: str
    description: str
    vocab_tier: int
    allowed_domains: FrozenSet[Domain]
    min_steps: int
    max_steps: int
    word_problems: bool
    word_problem_ratio: float
    mastery_threshold: float
    min_problems_for_advancement: int
    use_dual_format: bool = False
    max_digits: int | None = None
    integer_only: bool = True
    exclude_from_review: bool = False  # If True, this stage is not interleaved during review

    def __post_init__(self) -> None:
        """Validate stage configuration constraints."""
        if not 0 <= self.stage_num <= MAX_STAGE:
            raise ValueError(f"stage_num must be 0-{MAX_STAGE}, got {self.stage_num}")

        if not 0 <= self.vocab_tier <= 10:
            raise ValueError(f"vocab_tier must be 0-10, got {self.vocab_tier}")

        if self.min_steps < 1:
            raise ValueError(f"min_steps must be >= 1, got {self.min_steps}")

        if self.max_steps < self.min_steps:
            raise ValueError(
                f"max_steps ({self.max_steps}) must be >= min_steps ({self.min_steps})"
            )

        if not 0.0 <= self.word_problem_ratio <= 1.0:
            raise ValueError(
                f"word_problem_ratio must be 0.0-1.0, got {self.word_problem_ratio}"
            )

        if not 0.0 <= self.mastery_threshold <= 1.0:
            raise ValueError(
                f"mastery_threshold must be 0.0-1.0, got {self.mastery_threshold}"
            )

        if self.min_problems_for_advancement < 1:
            raise ValueError(
                f"min_problems_for_advancement must be >= 1, "
                f"got {self.min_problems_for_advancement}"
            )

        if self.max_digits is not None and self.max_digits < 1:
            raise ValueError(f"max_digits must be >= 1 or None, got {self.max_digits}")

    @property
    def has_word_problems(self) -> bool:
        """Check if this stage includes word problems."""
        return self.word_problems and self.word_problem_ratio > 0.0

    @property
    def is_formatting_only(self) -> bool:
        """Check if this is a format-only stage with no math content."""
        return Domain.FORMATTING in self.allowed_domains and len(self.allowed_domains) == 1


@dataclass(frozen=True, slots=True)
class SubStageConfig:
    """
    Configuration for a curriculum sub-stage.

    Sub-stages allow finer-grained curriculum progression within a parent stage.
    For example, Stage 2 (arithmetic) can be broken into sub-stages 2a-2t for
    progressive mastery of individual operations, scaled add/sub, scaled mul/div,
    mixed operations, and PEMDAS with increasing digit counts.

    Attributes:
        stage_id: String identifier (e.g., "2a", "2b", "2c")
        parent_stage: Parent stage number (e.g., 2 for "2a")
        name: Human-readable sub-stage name
        description: Brief description of sub-stage content
        vocab_tier: Maximum vocabulary tier unlocked at this sub-stage
        allowed_domains: Set of domains that can generate problems
        allowed_operations: Set of arithmetic operations allowed (None = all)
        min_steps: Minimum reasoning steps for problems
        max_steps: Maximum reasoning steps for problems
        word_problems: Whether word problems are enabled
        word_problem_ratio: Fraction of problems that should be word problems
        mastery_threshold: Accuracy required for advancement
        min_problems_for_advancement: Minimum problems completed before advancement
        use_dual_format: Whether to use pipe|comma format in answers
        min_digits: Minimum digits for numbers in this sub-stage
        max_digits: Maximum digits for numbers in this sub-stage
        integer_only: Whether answers must be integers
        exclude_from_review: If True, this sub-stage is not interleaved during review

    Example:
        >>> config = SUBSTAGE_CONFIGS["2a"]
        >>> print(config.name)
        'Addition (1-2 digit)'
        >>> print(config.allowed_operations)
        frozenset({'add'})
    """

    stage_id: str
    parent_stage: int
    name: str
    description: str
    vocab_tier: int
    allowed_domains: FrozenSet[Domain]
    min_steps: int
    max_steps: int
    word_problems: bool
    word_problem_ratio: float
    mastery_threshold: float
    min_problems_for_advancement: int
    use_dual_format: bool = False
    min_digits: int = 1
    max_digits: int | None = None
    integer_only: bool = True
    exclude_from_review: bool = False
    allowed_operations: FrozenSet[str] | None = None  # None means all operations allowed

    def __post_init__(self) -> None:
        """Validate sub-stage configuration constraints."""
        if not self.stage_id:
            raise ValueError("stage_id cannot be empty")

        if not 0 <= self.parent_stage <= MAX_STAGE:
            raise ValueError(f"parent_stage must be 0-{MAX_STAGE}, got {self.parent_stage}")

        if not 0 <= self.vocab_tier <= 10:
            raise ValueError(f"vocab_tier must be 0-10, got {self.vocab_tier}")

        if self.min_steps < 1:
            raise ValueError(f"min_steps must be >= 1, got {self.min_steps}")

        if self.max_steps < self.min_steps:
            raise ValueError(
                f"max_steps ({self.max_steps}) must be >= min_steps ({self.min_steps})"
            )

        if not 0.0 <= self.word_problem_ratio <= 1.0:
            raise ValueError(
                f"word_problem_ratio must be 0.0-1.0, got {self.word_problem_ratio}"
            )

        if not 0.0 <= self.mastery_threshold <= 1.0:
            raise ValueError(
                f"mastery_threshold must be 0.0-1.0, got {self.mastery_threshold}"
            )

        if self.min_problems_for_advancement < 1:
            raise ValueError(
                f"min_problems_for_advancement must be >= 1, "
                f"got {self.min_problems_for_advancement}"
            )

        if self.min_digits < 1:
            raise ValueError(f"min_digits must be >= 1, got {self.min_digits}")

        if self.max_digits is not None and self.max_digits < self.min_digits:
            raise ValueError(
                f"max_digits ({self.max_digits}) must be >= min_digits ({self.min_digits})"
            )

    @property
    def has_word_problems(self) -> bool:
        """Check if this sub-stage includes word problems."""
        return self.word_problems and self.word_problem_ratio > 0.0

    @property
    def is_formatting_only(self) -> bool:
        """Check if this is a format-only sub-stage with no math content."""
        return Domain.FORMATTING in self.allowed_domains and len(self.allowed_domains) == 1

    @property
    def is_single_operation(self) -> bool:
        """Check if this sub-stage restricts to a single operation."""
        return self.allowed_operations is not None and len(self.allowed_operations) == 1

    @property
    def stage_num(self) -> int:
        """Alias for parent_stage for compatibility with StageConfig interface."""
        return self.parent_stage


# =============================================================================
# Stage Configurations - The 18-Stage Curriculum
# =============================================================================

STAGE_CONFIGS: dict[int, StageConfig] = {
    # -------------------------------------------------------------------------
    # Stage 0: TWO_DIGIT_ADDITION - Simple 2-digit addition only
    # Simplest possible arithmetic before format learning
    # -------------------------------------------------------------------------
    0: StageConfig(
        stage_num=0,
        name="Two-Digit Addition",
        description="Addition only with 2-digit numbers (10-99)",
        vocab_tier=1,  # Minimal tokens - just digits and +, =
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,  # Must master before format learning
        min_problems_for_advancement=50,
        use_dual_format=False,  # No scratchpad format at stage 0
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 1: FORMAT_ONLY - Pure formatting (no math content)
    # Once learned, the format applies to ALL subsequent problems automatically.
    # This stage should NOT be interleaved during review.
    # -------------------------------------------------------------------------
    1: StageConfig(
        stage_num=1,
        name="Format Only",
        description="Learn <S>step|step</S> and <A>digits|formatted</A> structure",
        vocab_tier=1,  # Minimal tokens - structure only
        allowed_domains=frozenset({Domain.FORMATTING}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,  # Must be perfect on format
        min_problems_for_advancement=50,
        use_dual_format=True,
        max_digits=1,
        integer_only=True,
        exclude_from_review=True,  # Format is learned once, applied everywhere
    ),
    # -------------------------------------------------------------------------
    # Stage 2: SINGLE_DIGIT - All operators with 1-digit numbers
    # -------------------------------------------------------------------------
    2: StageConfig(
        stage_num=2,
        name="Single-Digit Arithmetic",
        description="All operators (+, -, *, /) with single-digit numbers (1-9)",
        vocab_tier=2,  # Digits and basic operators
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,  # Must master single-digit perfectly
        min_problems_for_advancement=100,
        use_dual_format=True,
        max_digits=1,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 3: FRACTIONS - Basic fractions with substages 3a-3g
    # -------------------------------------------------------------------------
    3: StageConfig(
        stage_num=3,
        name="Fractions",
        description="Basic fractions with small denominators (2-12), operations and simplification",
        vocab_tier=3,  # Fraction notation
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        max_digits=2,
        integer_only=True,  # Results simplify to integers or simple fractions
    ),
    # -------------------------------------------------------------------------
    # Stage 4: DECIMALS - Decimal operations with substages 4a-4f
    # -------------------------------------------------------------------------
    4: StageConfig(
        stage_num=4,
        name="Decimals",
        description="Decimal operations (internally integer-based for precision)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        max_digits=4,
        integer_only=True,  # Internally represented as scaled integers
    ),
    # -------------------------------------------------------------------------
    # Stage 5: PRE_ALGEBRA - Variables, equations, formulas, lines, functions
    # -------------------------------------------------------------------------
    5: StageConfig(
        stage_num=5,
        name="Pre-Algebra",
        description="Variables, expression evaluation, equations, formulas, lines, and functions",
        vocab_tier=4,  # Variables
        allowed_domains=frozenset({Domain.ARITHMETIC, Domain.ALGEBRA}),
        min_steps=2,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        max_digits=3,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 6: ALGEBRA - Linear equations, systems with substages 6a-6h
    # -------------------------------------------------------------------------
    6: StageConfig(
        stage_num=6,
        name="Algebra",
        description="Linear equations, quadratics, polynomial factoring, systems",
        vocab_tier=4,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=200,
        use_dual_format=False,
        max_digits=4,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 7: ALGEBRAIC_STRATEGY - Post-Algebra 2 olympiad algebra tactics
    # -------------------------------------------------------------------------
    7: StageConfig(
        stage_num=7,
        name="Algebraic Strategy Bridge",
        description="Substitution, hidden factorization, symmetric expressions, Vieta, bounding, parameter cases",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=200,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 8: NUMBER_THEORY_STRATEGY - Olympiad number-theory tactics
    # -------------------------------------------------------------------------
    8: StageConfig(
        stage_num=8,
        name="Number Theory Strategy",
        description="Residues, modular contradiction, gcd structure, valuations, divisibility constraints",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=3,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=200,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 9: EUCLIDEAN_GEOMETRY_FOUNDATIONS
    # -------------------------------------------------------------------------
    9: StageConfig(
        stage_num=9,
        name="Euclidean Geometry Foundations",
        description="Angle chasing, parallel lines, isosceles facts, similarity, area ratios, exact area, and angle-bisector splits",
        vocab_tier=6,  # Greek letters (pi, theta)
        allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=2,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=200,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 10: CIRCLE_GEOMETRY_STRATEGY
    # -------------------------------------------------------------------------
    10: StageConfig(
        stage_num=10,
        name="Circle Geometry Strategy",
        description="Inscribed angles, cyclic quadrilaterals, tangent-chord angles, power of a point, radical-axis power, circle equations, exact radian-native bridge formulas, and exact trig triangle formulas",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=3,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=250,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 11: GEOMETRY_SYNTHESIS - Synthetic and analytic bridge
    # -------------------------------------------------------------------------
    11: StageConfig(
        stage_num=11,
        name="Geometry Synthesis",
        description="Ceva, Menelaus, coordinate synthesis, Ptolemy, Stewart, mass points, homothety, inversion, angle bisectors, theorem recognition, and complex-radian rotation seeds",
        vocab_tier=9,
        allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=2,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 12: ALGEBRAIC_STRATEGY_II - Transformation choice
    # -------------------------------------------------------------------------
    12: StageConfig(
        stage_num=12,
        name="Algebraic Strategy II",
        description="Hidden factorization, substitutions, Vieta transforms, symmetric expressions, parameter cases, conjugates, root constraints, and identity construction",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6,
        max_steps=9,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 13: INEQUALITIES_BOUNDING - Bounds and equality cases
    # -------------------------------------------------------------------------
    13: StageConfig(
        stage_num=13,
        name="Inequalities and Bounding",
        description="AM-GM, Cauchy/Engel, rearrangement, monotonic bounds, equality cases, symmetric reductions, interval splits, and min/max proofs",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5,
        max_steps=9,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 14: FUNCTIONAL_EQUATIONS - Substitution strategy
    # -------------------------------------------------------------------------
    14: StageConfig(
        stage_num=14,
        name="Functional Equations",
        description="Special values, compared substitutions, injective/surjective recognition, parity/additivity/multiplicativity, finite tables, branch constraints, and uniqueness",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5,
        max_steps=9,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 15: COMBINATORICS_STRATEGY - Representation choice
    # -------------------------------------------------------------------------
    15: StageConfig(
        stage_num=15,
        name="Combinatorics Strategy",
        description="Complement counting, double counting, bijections, recurrence state selection, invariants, extremal principle, pigeonhole, graph interpretation, and inclusion-exclusion audits",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=5,
        max_steps=9,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 16: ADVANCED_NUMBER_THEORY_STRATEGY
    # -------------------------------------------------------------------------
    16: StageConfig(
        stage_num=16,
        name="Advanced Number Theory Strategy",
        description="Modular obstruction, valuation lifting, order modulo n, descent, Vieta jumping, gcd normalization, CRT construction, and integer-solution bounds",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=5,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=350,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 17: MIXED_STRATEGY_RECOGNITION
    # -------------------------------------------------------------------------
    17: StageConfig(
        stage_num=17,
        name="Mixed Strategy Recognition",
        description="First-move strategy selection across algebra, inequalities, geometry, counting, number theory, invariants, substitutions, and theorem recognition",
        vocab_tier=10,
        allowed_domains=frozenset({
            Domain.ALGEBRA,
            Domain.NUMBER_THEORY,
            Domain.COMBINATORICS,
            Domain.GEOMETRY,
        }),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 18: FORMALIZATION_BRIDGE
    # -------------------------------------------------------------------------
    18: StageConfig(
        stage_num=18,
        name="Formalization Bridge",
        description="Claim extraction, lemma dependency graphs, givens/goal normalization, checked leaves, contradiction skeletons, case skeletons, and proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({
            Domain.ALGEBRA,
            Domain.NUMBER_THEORY,
            Domain.COMBINATORICS,
            Domain.GEOMETRY,
        }),
        min_steps=5,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=350,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    # -------------------------------------------------------------------------
    # Stage 19: AIME_OLYMPIAD_MIXED_ASSEMBLY
    # -------------------------------------------------------------------------
    19: StageConfig(
        stage_num=19,
        name="AIME / Olympiad Mixed Assembly",
        description="Full mixed-problem traces after strategy substrates are available",
        vocab_tier=10,
        allowed_domains=frozenset({
            Domain.ARITHMETIC,
            Domain.FRACTIONS,
            Domain.DECIMALS,
            Domain.ALGEBRA,
            Domain.NUMBER_THEORY,
            Domain.COMBINATORICS,
            Domain.GEOMETRY,
            Domain.COMPETITION,
        }),
        min_steps=7,
        max_steps=15,
        word_problems=True,
        word_problem_ratio=0.45,
        mastery_threshold=0.95,
        min_problems_for_advancement=500,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
}


# =============================================================================
# Legacy Stage ID Migration Support
# =============================================================================

# Mapping from legacy letter-based substage IDs to new decimal-based IDs
LEGACY_STAGE_MAP: dict[str, str] = {
    "2a": "2.1",
    "2b": "2.2",
    "2c": "2.3",
    "2d": "2.4",
    "2e": "2.5",
    "2f": "2.6",
    "2g": "2.7",
    "2h": "2.8",
    "2i": "2.9",
    # Old letter names map to first sub-substage (letters were replaced with dotted notation)
    "2j": "2.10.1",  # 2j was old name, now 2.10.x sub-substages exist
    "2k": "2.11.1",  # 2k was old name, now 2.11.x sub-substages exist
    "2l": "2.12.1",  # 2l was old name, now 2.12.x sub-substages exist
    "2m": "2.13",
    "2o": "2.14",
    "2p": "2.15",
    "2q": "2.16.1",  # 2q was old name, now 2.16.x sub-substages exist
    "2r": "2.17.1",  # 2r was old name, now 2.17.x sub-substages exist
    "2s": "2.18.1",  # 2s was old name, now 2.18.x sub-substages exist
    "2t": "2.19",
    "2u": "2.20",
    "2v": "2.21",
    "2w": "2.22",
    "2x": "2.23",
    "2y": "2.24",
    "2z": "2.25",
    "2za": "2.26",
    "2zb": "2.27",
    "2zc": "2.28",
    "2zd": "2.29.1",  # 2zd was old name, now 2.29.x sub-substages exist
    "2ze": "2.30",
    # NOTE: Parent stages like 2.10, 2.11, 2.12, 2.16, 2.17, 2.18, 2.29 have their own
    # generators and should NOT be redirected. Only the old letter names are redirected.
    "2zf": "2.31",
    "2zg": "2.32",
    "3a": "3.1.1",  # Old simplify -> new 2-digit simplify
    "3.1": "3.1.1",  # Deprecated: redirect to first sub-substage
    "3b": "3.2",
    "3c": "3.3",
    "3d": "3.4",
    "3e": "3.5",
    "3f": "3.6",
    "3g": "3.7.1",
    "3.7": "3.7.1",    # Deprecated: renamed to sub-substage
    "3.7.5": "3.7.2",  # Deprecated: renamed to sub-substage
    "3.10": "3.10.1",  # Deprecated: redirect to first sub-substage
    "3.11": "3.11.1",  # Deprecated: redirect to first sub-substage (bridge)
    "3.13": "3.13.1",  # Deprecated: redirect to first sub-substage
    "3.15": "3.15.1",    # Deprecated: redirect to first sub-substage
    "3.15.3": "3.15.3.1",  # Deprecated: split into 3.15.3.1-3.15.3.3
    "4a": "4.1",
    "4b": "4.2",
    "4c": "4.3",
    "4d": "4.4.1",  # Deprecated: old monolithic add/sub now splits into 4.4.1-4.4.6
    "4e": "4.5.1",  # Deprecated: old monolithic mul now splits into 4.5.x
    "4f": "4.6.1",  # Deprecated: old monolithic div now splits into 4.6.x
    "4.4": "4.4.1",  # Deprecated: redirect to first sub-substage
    "4.5": "4.5.1",  # Deprecated: redirect to first sub-substage
    "4.6": "4.6.1",  # Deprecated: redirect to first sub-substage
    "5a": "5.1.1",
    "5b": "5.2.1",
    "5c": "5.2.3",
    "5d": "5.3.1",
    "5e": "5.5.1",
    "6a": "6.2.1",   # FOIL
    "6b": "6.2.4",   # Special products
    "6c": "6.2.4",   # Difference of squares
    "6d": "6.3.2",   # Factoring positive
    "6e": "6.3.3",   # Factoring mixed
    "6f": "6.6.1",   # Systems
    "6g": "6.6.2",   # Systems elimination (old 6g → 6.6.2)
    "6h": "6.6.3",   # Systems general (old 6h → 6.6.3)
    "7a": "7.1",
    "7b": "7.2",
    "7c": "7.3",
    "7d": "7.4",
    "7e": "7.5",
    "7f": "7.6",
    "7g": "7.7",
}


def normalize_stage_id(stage_id: StageIdentifier) -> StageIdentifier:
    """
    Normalize a stage ID from legacy or deprecated format to current format.

    Converts:
    - Legacy letter-based substage IDs (e.g., "2a", "2b") to decimal format (e.g., "2.1", "2.2")
    - Deprecated decimal IDs (e.g., "2.10") to their replacements (e.g., "2.10.1")

    Integer stage IDs and already-normalized decimal IDs are returned unchanged.

    Args:
        stage_id: Stage identifier (int, letter-based string, or decimal string)

    Returns:
        Normalized stage identifier (int for main stages, decimal str for substages)

    Examples:
        >>> normalize_stage_id("2a")
        '2.1'
        >>> normalize_stage_id("2.10")
        '2.10.1'
        >>> normalize_stage_id("2.1")
        '2.1'
        >>> normalize_stage_id(2)
        2
    """
    # Integer stage IDs are already normalized
    if isinstance(stage_id, int):
        return stage_id

    # String stage IDs - check if in legacy/deprecated map
    if isinstance(stage_id, str):
        # Check legacy map for both letter-based (e.g., "2a") and deprecated decimal (e.g., "2.10")
        if stage_id in LEGACY_STAGE_MAP:
            return LEGACY_STAGE_MAP[stage_id]
        return stage_id

    return stage_id


def get_substage_config(stage_id: str) -> SubStageConfig:
    """
    Get substage configuration with backward compatibility for legacy IDs.

    Accepts both legacy letter-based IDs (e.g., "2a") and new decimal IDs
    (e.g., "2.1"), automatically normalizing legacy IDs.

    Args:
        stage_id: Substage identifier (legacy or decimal format)

    Returns:
        SubStageConfig for the specified substage

    Raises:
        KeyError: If stage_id is not a valid substage

    Examples:
        >>> config = get_substage_config("2a")  # Legacy format
        >>> config.name
        'Addition (1-2 digit)'
        >>> config2 = get_substage_config("2.1")  # Decimal format
        >>> config2.name
        'Addition (1-2 digit)'
    """
    normalized_id = normalize_stage_id(stage_id)
    return SUBSTAGE_CONFIGS[normalized_id]


# =============================================================================
# Sub-Stage Configurations - Fine-grained Stage 2 Arithmetic Curriculum
# =============================================================================

SUBSTAGE_CONFIGS: dict[str, SubStageConfig] = {
    # -------------------------------------------------------------------------
    # Stage 2a: Addition only (1-2 digits)
    # -------------------------------------------------------------------------
    "2.1": SubStageConfig(
        stage_id="2.1",
        parent_stage=2,
        name="Addition (1-2 digit)",
        description="Addition only with 1-2 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({ArithmeticOp.ADD}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2b: Subtraction only (1-2 digits)
    # -------------------------------------------------------------------------
    "2.2": SubStageConfig(
        stage_id="2.2",
        parent_stage=2,
        name="Subtraction (1-2 digit)",
        description="Subtraction only with 1-2 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({ArithmeticOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2c: Multiplication only (1-2 digits)
    # -------------------------------------------------------------------------
    "2.3": SubStageConfig(
        stage_id="2.3",
        parent_stage=2,
        name="Multiplication (1-2 digit)",
        description="Multiplication only with 1-2 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({ArithmeticOp.MUL}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2d: Division only (1-2 digits)
    # -------------------------------------------------------------------------
    "2.4": SubStageConfig(
        stage_id="2.4",
        parent_stage=2,
        name="Division (1-2 digit)",
        description="Division only with 1-2 digit numbers (integer results)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({ArithmeticOp.DIV}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2e: Modulus only (1-2 digits)
    # -------------------------------------------------------------------------
    "2.5": SubStageConfig(
        stage_id="2.5",
        parent_stage=2,
        name="Modulus (1-2 digit)",
        description="Modulus only with 1-2 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({ArithmeticOp.MOD}),
    ),
    # =========================================================================
    # PHASE 2: Scale Add/Sub (3-4 digits) - 2f-2i
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 2f: Addition (3-digit)
    # -------------------------------------------------------------------------
    "2.6": SubStageConfig(
        stage_id="2.6",
        parent_stage=2,
        name="Addition (3-digit)",
        description="3-digit addition, 100-999 range",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=3,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=3,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"addition_3digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2g: Subtraction (3-digit)
    # -------------------------------------------------------------------------
    "2.7": SubStageConfig(
        stage_id="2.7",
        parent_stage=2,
        name="Subtraction (3-digit)",
        description="3-digit subtraction, 100-999 range",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=3,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=3,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"subtraction_3digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2h: Addition (4-digit)
    # -------------------------------------------------------------------------
    "2.8": SubStageConfig(
        stage_id="2.8",
        parent_stage=2,
        name="Addition (4-digit)",
        description="4-digit addition, 1000-9999 range",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=4,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"addition_4digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2i: Subtraction (4-digit)
    # -------------------------------------------------------------------------
    "2.9": SubStageConfig(
        stage_id="2.9",
        parent_stage=2,
        name="Subtraction (4-digit)",
        description="4-digit subtraction, 1000-9999 range",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=4,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"subtraction_4digit"}),
    ),
    # =========================================================================
    # PHASE 3: Scale Mul/Div (3-4 digits) - 2j-2m
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 2.10.1: Multiplication (3×1 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.10.1": SubStageConfig(
        stage_id="2.10.1",
        parent_stage=2,
        name="Multiplication (3×1 digit)",
        description="3-digit × 1-digit multiplication (### * #)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"multiplication_3x1_substage"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.10.2: Multiplication (3×2 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.10.2": SubStageConfig(
        stage_id="2.10.2",
        parent_stage=2,
        name="Multiplication (3×2 digit)",
        description="3-digit × 2-digit multiplication (### * ##)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=120,
        use_dual_format=True,
        min_digits=2,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"multiplication_3x2_substage"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.10.3: Multiplication (3×3 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.10.3": SubStageConfig(
        stage_id="2.10.3",
        parent_stage=2,
        name="Multiplication (3×3 digit)",
        description="3-digit × 3-digit multiplication (### * ###)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=150,
        use_dual_format=True,
        min_digits=3,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"multiplication_3x3_substage"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.11.1: Division (3÷1 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.11.1": SubStageConfig(
        stage_id="2.11.1",
        parent_stage=2,
        name="Division (3÷1 digit)",
        description="3-digit ÷ 1-digit division (### ÷ #)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"division_3div1_2k1"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.11.2: Division (3÷2 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.11.2": SubStageConfig(
        stage_id="2.11.2",
        parent_stage=2,
        name="Division (3÷2 digit)",
        description="3-digit ÷ 2-digit division (### ÷ ##)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=120,
        use_dual_format=True,
        min_digits=2,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"division_3div2_2k2"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.11.3: Division (3÷3 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.11.3": SubStageConfig(
        stage_id="2.11.3",
        parent_stage=2,
        name="Division (3÷3 digit)",
        description="3-digit ÷ 3-digit division (### ÷ ###)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=150,
        use_dual_format=True,
        min_digits=3,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"division_3div3_2k3"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2k: Division (3-digit) - DEPRECATED: Use 2.11.1, 2.11.2, 2.11.3
    # -------------------------------------------------------------------------
    "2.11": SubStageConfig(
        stage_id="2.11",
        parent_stage=2,
        name="Division (3-digit)",
        description="3-digit division, 100-999 range",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=150,
        use_dual_format=True,
        min_digits=2,
        max_digits=3,
        integer_only=True,
        exclude_from_review=True,  # DEPRECATED - parent stage, use 2.11.X substages
        allowed_operations=frozenset({"multidigit_division_3digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.12.1: Multiplication (4×1 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.12.1": SubStageConfig(
        stage_id="2.12.1",
        parent_stage=2,
        name="Multiplication (4×1 digit)",
        description="4-digit × 1-digit multiplication (#### × #)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"multiplication_4x1_2l1"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.12.2: Multiplication (4×2 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.12.2": SubStageConfig(
        stage_id="2.12.2",
        parent_stage=2,
        name="Multiplication (4×2 digit)",
        description="4-digit × 2-digit multiplication (#### × ##)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=120,
        use_dual_format=True,
        min_digits=2,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"multiplication_4x2_2l2"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.12.3: Multiplication (4×3 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.12.3": SubStageConfig(
        stage_id="2.12.3",
        parent_stage=2,
        name="Multiplication (4×3 digit)",
        description="4-digit × 3-digit multiplication (#### × ###)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=True,
        min_digits=3,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"multiplication_4x3_2l3"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.12.4: Multiplication (4×4 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.12.4": SubStageConfig(
        stage_id="2.12.4",
        parent_stage=2,
        name="Multiplication (4×4 digit)",
        description="4-digit × 4-digit multiplication (#### × ####)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=200,
        use_dual_format=True,
        min_digits=4,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"multiplication_4x4_2l4"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2l: Multiplication (4-digit) - DEPRECATED: Use 2.12.1-2.12.4
    # -------------------------------------------------------------------------
    "2.12": SubStageConfig(
        stage_id="2.12",
        parent_stage=2,
        name="Multiplication (4-digit)",
        description="4-digit multiplication, 1000-9999 range",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=200,
        use_dual_format=True,
        min_digits=3,
        max_digits=4,
        integer_only=True,
        exclude_from_review=True,  # DEPRECATED - parent stage, use 2.12.X substages
        allowed_operations=frozenset({"multidigit_multiplication_4digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2m: Division (4-digit)
    # -------------------------------------------------------------------------
    "2.13": SubStageConfig(
        stage_id="2.13",
        parent_stage=2,
        name="Division (4-digit)",
        description="4-digit division, 1000-9999 range",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=200,
        use_dual_format=True,
        min_digits=3,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"multidigit_division_4digit"}),
    ),
    # =========================================================================
    # PHASE 4: Mixed Operations (3-4 digits) - 2n-2p
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 2o: Mixed All Ops (3-digit)
    # -------------------------------------------------------------------------
    "2.14": SubStageConfig(
        stage_id="2.14",
        parent_stage=2,
        name="Mixed All Ops (3-digit)",
        description="Mixed add/sub/mul/div with 3-digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=True,
        min_digits=2,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"mixed_all_ops_3digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2p: Mixed All Ops (4-digit)
    # -------------------------------------------------------------------------
    "2.15": SubStageConfig(
        stage_id="2.15",
        parent_stage=2,
        name="Mixed All Ops (4-digit)",
        description="Mixed add/sub/mul/div with 4-digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=200,
        use_dual_format=True,
        min_digits=3,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"mixed_all_ops_4digit"}),
    ),
    # =========================================================================
    # PHASE 5: PEMDAS (Order of Operations) - 2q-2t
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 2.16.1: PEMDAS (a+b*c) - Sub-substage
    # -------------------------------------------------------------------------
    "2.16.1": SubStageConfig(
        stage_id="2.16.1",
        parent_stage=2,
        name="PEMDAS (a+b×c)",
        description="Order of operations: addition with multiplication (a + b × c)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_1_2digit_1"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.16.2: PEMDAS (a*b+c) - Sub-substage
    # -------------------------------------------------------------------------
    "2.16.2": SubStageConfig(
        stage_id="2.16.2",
        parent_stage=2,
        name="PEMDAS (a×b+c)",
        description="Order of operations: multiplication with addition (a × b + c)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_1_2digit_2"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.16.3: PEMDAS (parentheses) - Sub-substage
    # -------------------------------------------------------------------------
    "2.16.3": SubStageConfig(
        stage_id="2.16.3",
        parent_stage=2,
        name="PEMDAS (parentheses)",
        description="Order of operations with parentheses: a × (b + c)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=120,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_1_2digit_3"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2q: Order of Operations (PEMDAS) - 1-2 digit - DEPRECATED
    # -------------------------------------------------------------------------
    "2.16": SubStageConfig(
        stage_id="2.16",
        parent_stage=2,
        name="Order of Operations (1-2 digit)",
        description="PEMDAS/BODMAS with 1-2 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        exclude_from_review=True,  # DEPRECATED - parent stage, use 2.16.X substages
        allowed_operations=frozenset({"add_multiply", "multiply_add", "parentheses", "three_operations"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.17.1: PEMDAS 3-4 digit (a+b*c) - Sub-substage
    # -------------------------------------------------------------------------
    "2.17.1": SubStageConfig(
        stage_id="2.17.1",
        parent_stage=2,
        name="PEMDAS 3-4 digit (a+b×c)",
        description="Order of operations: addition with multiplication (3-4 digit)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_3_4digit_1"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.17.2: PEMDAS 3-4 digit (a*b+c) - Sub-substage
    # -------------------------------------------------------------------------
    "2.17.2": SubStageConfig(
        stage_id="2.17.2",
        parent_stage=2,
        name="PEMDAS 3-4 digit (a×b+c)",
        description="Order of operations: multiplication with addition (3-4 digit)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_3_4digit_2"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.17.3: PEMDAS 3-4 digit (parentheses only) - Sub-substage
    # -------------------------------------------------------------------------
    "2.17.3": SubStageConfig(
        stage_id="2.17.3",
        parent_stage=2,
        name="PEMDAS 3-4 digit (parentheses)",
        description="Order of operations: parentheses only (3-4 digit, 100-2,000)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_3_4digit_3"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.17.4: PEMDAS 3-4 digit (3-op, no parens) - Sub-substage
    # -------------------------------------------------------------------------
    "2.17.4": SubStageConfig(
        stage_id="2.17.4",
        parent_stage=2,
        name="PEMDAS 3-4 digit (3-op)",
        description="Order of operations: three operations, no parentheses (3-4 digit, 100-2,000)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_3_4digit_4"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.17.5: PEMDAS 3-4 digit (full) - Sub-substage
    # -------------------------------------------------------------------------
    "2.17.5": SubStageConfig(
        stage_id="2.17.5",
        parent_stage=2,
        name="PEMDAS 3-4 digit (full)",
        description="Full PEMDAS with parentheses and 3 operations (3-4 digit, 100-9,999)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=120,
        use_dual_format=True,
        min_digits=1,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_3_4digit_5"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2r: Order of Operations (PEMDAS) - 3-4 digit - DEPRECATED
    # -------------------------------------------------------------------------
    "2.17": SubStageConfig(
        stage_id="2.17",
        parent_stage=2,
        name="Order of Operations (3-4 digit)",
        description="PEMDAS/BODMAS with 3-4 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=150,
        use_dual_format=True,
        min_digits=1,
        max_digits=4,
        integer_only=True,
        exclude_from_review=True,  # DEPRECATED - parent stage, use 2.17.X substages
        allowed_operations=frozenset({"add_multiply", "multiply_add", "parentheses", "three_operations"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.18.1: PEMDAS 5-6 digit (a+b*c) - Sub-substage
    # -------------------------------------------------------------------------
    "2.18.1": SubStageConfig(
        stage_id="2.18.1",
        parent_stage=2,
        name="PEMDAS 5-6 digit (a+b×c)",
        description="Order of operations: addition with multiplication (5-6 digit)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=6,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_5_6digit_1"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.18.2: PEMDAS 5-6 digit (a*b+c) - Sub-substage
    # -------------------------------------------------------------------------
    "2.18.2": SubStageConfig(
        stage_id="2.18.2",
        parent_stage=2,
        name="PEMDAS 5-6 digit (a×b+c)",
        description="Order of operations: multiplication with addition (5-6 digit)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=True,
        min_digits=1,
        max_digits=6,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_5_6digit_2"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.18.3: PEMDAS 5-6 digit (parentheses) - Sub-substage
    # -------------------------------------------------------------------------
    "2.18.3": SubStageConfig(
        stage_id="2.18.3",
        parent_stage=2,
        name="PEMDAS 5-6 digit (parentheses)",
        description="Order of operations with parentheses (5-6 digit)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=12,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=120,
        use_dual_format=True,
        min_digits=1,
        max_digits=6,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_5_6digit_3"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2s: Order of Operations (PEMDAS) - 5-6 digit - DEPRECATED
    # -------------------------------------------------------------------------
    "2.18": SubStageConfig(
        stage_id="2.18",
        parent_stage=2,
        name="Order of Operations (5-6 digit)",
        description="PEMDAS/BODMAS with 5-6 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=12,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=150,
        use_dual_format=True,
        min_digits=1,
        max_digits=6,
        integer_only=True,
        exclude_from_review=True,  # DEPRECATED - parent stage, use 2.18.X substages
        allowed_operations=frozenset({"add_multiply", "multiply_add", "parentheses", "three_operations"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2t: Advanced Order of Operations (PEMDAS) - 7-8 digit numbers
    # -------------------------------------------------------------------------
    "2.19": SubStageConfig(
        stage_id="2.19",
        parent_stage=2,
        name="Order of Operations (7-8 digit)",
        description="PEMDAS/BODMAS with 7-8 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=3,
        max_steps=20,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=200,
        use_dual_format=True,
        min_digits=2,
        max_digits=8,
        integer_only=True,
        allowed_operations=frozenset({"add_multiply", "multiply_add", "parentheses", "three_operations", "mixed_all"}),
    ),
    # =========================================================================
    # PHASE 6: Comparison Operators - 2u-2x
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 2u: Comparison Operators (2-digit)
    # -------------------------------------------------------------------------
    "2.20": SubStageConfig(
        stage_id="2.20",
        parent_stage=2,
        name="Comparisons (2-digit)",
        description="Comparison operators (<, >, ≤, ≥, =, ≠) with 2-digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=2,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({"comparison_2digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2v: Comparison Operators (3-4 digit)
    # -------------------------------------------------------------------------
    "2.21": SubStageConfig(
        stage_id="2.21",
        parent_stage=2,
        name="Comparisons (3-4 digit)",
        description="Comparison operators with 3-4 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=3,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"comparison_3_4digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2w: Comparison Operators (5-6 digit)
    # -------------------------------------------------------------------------
    "2.22": SubStageConfig(
        stage_id="2.22",
        parent_stage=2,
        name="Comparisons (5-6 digit)",
        description="Comparison operators with 5-6 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=5,
        max_digits=6,
        integer_only=True,
        allowed_operations=frozenset({"comparison_5_6digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2x: Comparison Operators (7-8 digit)
    # -------------------------------------------------------------------------
    "2.23": SubStageConfig(
        stage_id="2.23",
        parent_stage=2,
        name="Comparisons (7-8 digit)",
        description="Comparison operators with 7-8 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=7,
        max_digits=8,
        integer_only=True,
        allowed_operations=frozenset({"comparison_7_8digit"}),
    ),
    # =========================================================================
    # PHASE 7: Negative Numbers - 2y-2zc
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 2y: Negative Add/Sub
    # -------------------------------------------------------------------------
    "2.24": SubStageConfig(
        stage_id="2.24",
        parent_stage=2,
        name="Negative Add/Sub",
        description="Addition and subtraction with negative numbers (2-3 digit)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=3,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=2,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"negative_add_sub"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2z: Negative Mul/Div
    # -------------------------------------------------------------------------
    "2.25": SubStageConfig(
        stage_id="2.25",
        parent_stage=2,
        name="Negative Mul/Div",
        description="Multiplication and division with negative numbers (2-3 digit)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=3,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=2,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"negative_mul_div"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2za: Negative Comparisons
    # -------------------------------------------------------------------------
    "2.26": SubStageConfig(
        stage_id="2.26",
        parent_stage=2,
        name="Negative Comparisons",
        description="Comparison operators with negative numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"negative_comparison"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2zb: Negative Mixed Ops
    # -------------------------------------------------------------------------
    "2.27": SubStageConfig(
        stage_id="2.27",
        parent_stage=2,
        name="Negative Mixed Ops",
        description="Mixed operations with negative numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=3,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({"negative_mixed"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2zc: PEMDAS with Negatives
    # -------------------------------------------------------------------------
    "2.28": SubStageConfig(
        stage_id="2.28",
        parent_stage=2,
        name="PEMDAS with Negatives (1-2 digit)",
        description="Order of operations with negative numbers, 1-2 digit operands",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_negative"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.29.1: Negative Mixed (4-digit only) - Sub-substage
    # -------------------------------------------------------------------------
    "2.29.1": SubStageConfig(
        stage_id="2.29.1",
        parent_stage=2,
        name="Negative Mixed (4-digit)",
        description="Mixed operations with negative 4-digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=4,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"negative_mixed_2.29.1"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.29.2: Negative Mixed (4-5 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.29.2": SubStageConfig(
        stage_id="2.29.2",
        parent_stage=2,
        name="Negative Mixed (4-5 digit)",
        description="Mixed operations with negative 4-5 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=120,
        use_dual_format=False,
        min_digits=4,
        max_digits=5,
        integer_only=True,
        allowed_operations=frozenset({"negative_mixed_2.29.2"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2.29.3: Negative Mixed (5-digit only) - Sub-substage
    # -------------------------------------------------------------------------
    "2.29.3": SubStageConfig(
        stage_id="2.29.3",
        parent_stage=2,
        name="Negative Mixed (5-digit)",
        description="Mixed operations with negative 5-digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=5,
        max_digits=5,
        integer_only=True,
        allowed_operations=frozenset({"negative_mixed_2.29.3"}),  # Matches registry name
    ),
    # -------------------------------------------------------------------------
    # Stage 2zd: Negative Mixed (4-5 digit) - DEPRECATED
    # -------------------------------------------------------------------------
    "2.29": SubStageConfig(
        stage_id="2.29",
        parent_stage=2,
        name="Negative Mixed (4-5 digit)",
        description="Mixed operations with negative 4-5 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=4,
        max_digits=5,
        integer_only=True,
        exclude_from_review=True,  # DEPRECATED - parent stage, use 2.29.X substages
        allowed_operations=frozenset({"negative_mixed_ops_4_5digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.30.1: Negative Add/Sub (6-7 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.30.1": SubStageConfig(
        stage_id="2.30.1",
        parent_stage=2,
        name="Negative Add/Sub (6-7 digit)",
        description="Addition/subtraction with negative 6-7 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=6,
        max_digits=7,
        integer_only=True,
        allowed_operations=frozenset({"negative_mixed_2.30.1"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.30.2: Negative Multiplication (6-digit × 2-digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.30.2": SubStageConfig(
        stage_id="2.30.2",
        parent_stage=2,
        name="Negative Multiplication (6-digit)",
        description="Multiplication with negative 6-digit × 2-digit numbers (6 partial products)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=6,
        max_digits=6,
        integer_only=True,
        allowed_operations=frozenset({"negative_mixed_2.30.2"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.30.3: Negative Division (6-7 digit) - Sub-substage
    # -------------------------------------------------------------------------
    "2.30.3": SubStageConfig(
        stage_id="2.30.3",
        parent_stage=2,
        name="Negative Division (6-7 digit)",
        description="Division with negative 6-7 digit dividends",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=6,
        max_digits=7,
        integer_only=True,
        allowed_operations=frozenset({"negative_mixed_2.30.3"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2.30.4: Negative Mixed All Ops (6-7 digit) - Capstone Sub-substage
    # -------------------------------------------------------------------------
    "2.30.4": SubStageConfig(
        stage_id="2.30.4",
        parent_stage=2,
        name="Negative Mixed All Ops (6-7 digit)",
        description="All operations with negative 6-7 digit numbers (capstone)",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=6,
        max_digits=7,
        integer_only=True,
        allowed_operations=frozenset({"negative_mixed_ops_6_7digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2ze: Negative Mixed (6-7 digit) - DEPRECATED
    # -------------------------------------------------------------------------
    "2.30": SubStageConfig(
        stage_id="2.30",
        parent_stage=2,
        name="Negative Mixed (6-7 digit)",
        description="Mixed operations with negative 6-7 digit numbers",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=6,
        max_digits=7,
        integer_only=True,
        exclude_from_review=True,  # DEPRECATED - parent stage, use 2.30.X substages
        allowed_operations=frozenset({"negative_mixed_ops_6_7digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2zf: PEMDAS Negative (3-4 digit)
    # -------------------------------------------------------------------------
    "2.31": SubStageConfig(
        stage_id="2.31",
        parent_stage=2,
        name="PEMDAS with Negatives (3-4 digit)",
        description="Order of operations with negative numbers, 3-4 digit operands",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=3,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_negative_3_4digit"}),
    ),
    # -------------------------------------------------------------------------
    # Stage 2zg: PEMDAS Negative (5-6 digit)
    # -------------------------------------------------------------------------
    "2.32": SubStageConfig(
        stage_id="2.32",
        parent_stage=2,
        name="PEMDAS with Negatives (5-6 digit)",
        description="Order of operations with negative numbers, 5-6 digit operands",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=5,
        max_digits=6,
        integer_only=True,
        allowed_operations=frozenset({"pemdas_negative_5_6digit"}),
    ),
    # =========================================================================
    # Stage 3 Sub-Stages: Fractions Curriculum
    # =========================================================================
    # =========================================================================
    # PHASE 0: Simplification (3.1.X)
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 3.1.1: Simplification (2-digit nums/denoms)
    # Focus: GCD/reduce fractions with 2-digit numerators/denominators
    # Range: 10-99
    # -------------------------------------------------------------------------
    "3.1.1": SubStageConfig(
        stage_id="3.1.1",
        parent_stage=3,
        name="Simplification (2-digit)",
        description="Simplify fractions with 2-digit numerators and denominators (10-99)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=2,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.SIMPLIFY}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.1.2: Simplification (3-digit nums/denoms)
    # Focus: GCD/reduce fractions with 3-digit numerators/denominators
    # Range: 100-999
    # -------------------------------------------------------------------------
    "3.1.2": SubStageConfig(
        stage_id="3.1.2",
        parent_stage=3,
        name="Simplification (3-digit)",
        description="Simplify fractions with 3-digit numerators and denominators (100-999)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=3,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.SIMPLIFY}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.1.3: Simplification (4-digit nums/denoms)
    # Focus: GCD/reduce fractions with 4-digit numerators/denominators
    # Range: 1000-9999
    # -------------------------------------------------------------------------
    "3.1.3": SubStageConfig(
        stage_id="3.1.3",
        parent_stage=3,
        name="Simplification (4-digit)",
        description="Simplify fractions with 4-digit numerators and denominators (1000-9999)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=4,
        max_digits=4,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.SIMPLIFY}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.1: Fraction Simplification - DEPRECATED: Use 3.1.1, 3.1.2, 3.1.3
    # -------------------------------------------------------------------------
    "3.1": SubStageConfig(
        stage_id="3.1",
        parent_stage=3,
        name="Fraction Simplification",
        description="GCD/reduce fractions to lowest terms (DEPRECATED - use 3.1.X)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=2,
        max_digits=2,
        integer_only=True,
        exclude_from_review=True,  # DEPRECATED - no generator, exclude from lookback
        allowed_operations=frozenset({FractionOp.SIMPLIFY}),
    ),
    # =========================================================================
    # PHASE 1: Foundation (denom 2-10)
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 3.2: Same Denom Add/Sub
    # Focus: Addition/subtraction with same denominators
    # Constraints: denom 2-10
    # -------------------------------------------------------------------------
    "3.2": SubStageConfig(
        stage_id="3.2",
        parent_stage=3,
        name="Same Denom Add/Sub",
        description="Add/subtract fractions with same denominator (denom 2-10)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.3: Different Denom Add/Sub
    # Focus: Addition/subtraction with different denominators (find LCD)
    # Constraints: denom 2-10
    # -------------------------------------------------------------------------
    "3.3": SubStageConfig(
        stage_id="3.3",
        parent_stage=3,
        name="Different Denom Add/Sub",
        description="Add/subtract fractions with different denominators using LCD (denom 2-10)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.4: Fraction Multiplication
    # Focus: Multiply fractions and simplify result
    # Constraints: denom 2-10
    # -------------------------------------------------------------------------
    "3.4": SubStageConfig(
        stage_id="3.4",
        parent_stage=3,
        name="Fraction Multiplication",
        description="Multiply fractions and simplify (denom 2-10)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.MUL}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.5: Fraction Division
    # Focus: Flip and multiply, simplify result
    # Constraints: denom 2-10
    # -------------------------------------------------------------------------
    "3.5": SubStageConfig(
        stage_id="3.5",
        parent_stage=3,
        name="Fraction Division",
        description="Divide fractions (flip and multiply), simplify (denom 2-10)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.DIV}),
    ),
    # =========================================================================
    # PHASE 2: Mixed Numbers (denom 2-10)
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 3.6: Mixed Number Add/Sub
    # Focus: Convert to improper, operate, convert back
    # Constraints: denom 2-10
    # -------------------------------------------------------------------------
    "3.6": SubStageConfig(
        stage_id="3.6",
        parent_stage=3,
        name="Mixed Number Add/Sub",
        description="Add/subtract mixed numbers (convert to improper, operate, convert back)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.7.1: Mixed Number Mul/Div
    # Focus: Convert to improper, operate, convert back
    # Constraints: denom 2-10
    # -------------------------------------------------------------------------
    "3.7.1": SubStageConfig(
        stage_id="3.7.1",
        parent_stage=3,
        name="Mixed Number Mul/Div",
        description="Multiply/divide mixed numbers (convert to improper, operate, convert back)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.MUL, FractionOp.DIV}),
    ),
    # =========================================================================
    # PHASE 3: Scaled Denominators
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 3.7.2: Small 2-Digit Denom Add/Sub (TRANSITION STAGE)
    # Focus: Bridge from denom 2-10 to denom 10-99
    # Denom range: 10-20 (friendly two-digit denominators)
    # -------------------------------------------------------------------------
    "3.7.2": SubStageConfig(
        stage_id="3.7.2",
        parent_stage=3,
        name="Small 2-Digit Denom Add/Sub",
        description="Add/subtract fractions with small 2-digit denominators (10-20)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.8: 2-Digit Denom Add/Sub
    # Focus: Add/sub with 2-digit denominators
    # Denom range: 10-99
    # -------------------------------------------------------------------------
    "3.8": SubStageConfig(
        stage_id="3.8",
        parent_stage=3,
        name="2-Digit Denom Add/Sub",
        description="Add/subtract fractions with 2-digit denominators (10-99)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.9: 2-Digit Denom Mul/Div
    # Focus: Mul/div with 2-digit denominators
    # Denom range: 10-99
    # -------------------------------------------------------------------------
    "3.9": SubStageConfig(
        stage_id="3.9",
        parent_stage=3,
        name="2-Digit Denom Mul/Div",
        description="Multiply/divide fractions with 2-digit denominators (10-99)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.MUL, FractionOp.DIV}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.10.1: 3-Digit Denom Add/Sub (1-digit numerators) - Sub-substage
    # Focus: Add/sub with 3-digit denominators, 1-digit numerators
    # Denom range: 100-999, Numerator: 1-9
    # -------------------------------------------------------------------------
    "3.10.1": SubStageConfig(
        stage_id="3.10.1",
        parent_stage=3,
        name="3-Digit Denom Add/Sub (1d num)",
        description="Add/subtract fractions with 3-digit denominators, 1-digit numerators (#/###)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.10.2: 3-Digit Denom Add/Sub (2-digit numerators) - Sub-substage
    # Focus: Add/sub with 3-digit denominators, 2-digit numerators
    # Denom range: 100-999, Numerator: 1-99
    # -------------------------------------------------------------------------
    "3.10.2": SubStageConfig(
        stage_id="3.10.2",
        parent_stage=3,
        name="3-Digit Denom Add/Sub (2d num)",
        description="Add/subtract fractions with 3-digit denominators, 2-digit numerators (##/###)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=120,
        use_dual_format=False,
        min_digits=2,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.10.3: 3-Digit Denom Add/Sub (3-digit numerators) - Sub-substage
    # Focus: Add/sub with 3-digit denominators, 3-digit numerators
    # Denom range: 100-999, Numerator: 1-999
    # -------------------------------------------------------------------------
    "3.10.3": SubStageConfig(
        stage_id="3.10.3",
        parent_stage=3,
        name="3-Digit Denom Add/Sub (3d num)",
        description="Add/subtract fractions with 3-digit denominators, 3-digit numerators (###/###)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=3,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.11.1: Mixed Denom Mul/Div Bridge
    # Bridge: One fraction 2-digit denom, one 3-digit denom
    # Products stay ≤5 digits, easing transition from 3.9 (2-digit denoms)
    # -------------------------------------------------------------------------
    "3.11.1": SubStageConfig(
        stage_id="3.11.1",
        parent_stage=3,
        name="Mixed Denom Mul/Div Bridge",
        description="Multiply/divide fractions: one 2-digit denom × one 3-digit denom (bridge)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.MUL, FractionOp.DIV}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.11.2: 3-Digit Denom Mul/Div, 1-Digit Numerators
    # Focus: Mul/div with 3-digit denominators, 1-digit numerators
    # Denom range: 100-999, Num range: 1-9
    # -------------------------------------------------------------------------
    "3.11.2": SubStageConfig(
        stage_id="3.11.2",
        parent_stage=3,
        name="3-Digit Denom Mul/Div (1d Num)",
        description="Multiply/divide fractions: 3-digit denominators, 1-digit numerators",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.MUL, FractionOp.DIV}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.11.3: 3-Digit Denom Mul/Div, 2-Digit Numerators
    # Focus: Mul/div with 3-digit denominators, 2-digit numerators
    # Denom range: 100-999, Num range: 1-99
    # -------------------------------------------------------------------------
    "3.11.3": SubStageConfig(
        stage_id="3.11.3",
        parent_stage=3,
        name="3-Digit Denom Mul/Div (2d Num)",
        description="Multiply/divide fractions: 3-digit denominators, 2-digit numerators",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.MUL, FractionOp.DIV}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.11.4: 3-Digit Denom Mul/Div, 3-Digit Numerators
    # Focus: Mul/div with 3-digit denominators, 3-digit numerators
    # Denom range: 100-999, Num range: 1-999
    # -------------------------------------------------------------------------
    "3.11.4": SubStageConfig(
        stage_id="3.11.4",
        parent_stage=3,
        name="3-Digit Denom Mul/Div (3d Num)",
        description="Multiply/divide fractions: 3-digit denominators, 3-digit numerators",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=3,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.MUL, FractionOp.DIV}),
    ),
    # =========================================================================
    # PHASE 4: Advanced
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 3.12: Fraction Comparison
    # Focus: Compare fractions using cross-multiplication
    # Denom range: 2-99
    # -------------------------------------------------------------------------
    "3.12": SubStageConfig(
        stage_id="3.12",
        parent_stage=3,
        name="Fraction Comparison",
        description="Compare fractions using cross-multiplication (denom 2-99)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=None,  # Comparison operation
    ),
    # -------------------------------------------------------------------------
    # Stage 3.13: Multi-Step Fractions [DEPRECATED — use 3.13.1-3.13.4]
    # Focus: PEMDAS with multiple fraction operations
    # Denom range: 2-50
    # -------------------------------------------------------------------------
    "3.13": SubStageConfig(
        stage_id="3.13",
        parent_stage=3,
        name="Multi-Step Fractions (DEPRECATED)",
        description="PEMDAS with multiple fraction operations (denom 2-50) [DEPRECATED - use 3.13.1-3.13.4]",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=200,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=None,  # All operations in PEMDAS order
    ),
    # -------------------------------------------------------------------------
    # Stage 3.13.1: Multi-Step 2-op Add/Sub Only
    # Focus: Chaining LCD add/sub, no PEMDAS ordering needed
    # Denom range: 2-20
    # -------------------------------------------------------------------------
    "3.13.1": SubStageConfig(
        stage_id="3.13.1",
        parent_stage=3,
        name="Multi-Step 2-op Add/Sub",
        description="2-op fraction add/sub chain — LCD chaining, no PEMDAS ordering (denom 2-20)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=15,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.13.2: Multi-Step 2-op Mixed (PEMDAS introduced)
    # Focus: 2-op with mul/div + add/sub, model learns PEMDAS ordering
    # Denom range: 2-20
    # -------------------------------------------------------------------------
    "3.13.2": SubStageConfig(
        stage_id="3.13.2",
        parent_stage=3,
        name="Multi-Step 2-op Mixed (PEMDAS)",
        description="2-op mixed fraction ops — PEMDAS ordering introduced (denom 2-20)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=15,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB, FractionOp.MUL, FractionOp.DIV}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.13.3: Multi-Step 3-op All Operations
    # Focus: 3 operations, full PEMDAS with fractions
    # Denom range: 2-30
    # -------------------------------------------------------------------------
    "3.13.3": SubStageConfig(
        stage_id="3.13.3",
        parent_stage=3,
        name="Multi-Step 3-op All Ops",
        description="3-op fractions, all operations, full PEMDAS (denom 2-30)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=20,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=200,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB, FractionOp.MUL, FractionOp.DIV}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.13.4: Multi-Step 3-4 ops with Parentheses
    # Focus: Parentheses override PEMDAS ordering
    # Denom range: 2-50
    # -------------------------------------------------------------------------
    "3.13.4": SubStageConfig(
        stage_id="3.13.4",
        parent_stage=3,
        name="Multi-Step with Parentheses",
        description="3-4 op fractions with parentheses — full PEMDAS + grouping (denom 2-50)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=22,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=200,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB, FractionOp.MUL, FractionOp.DIV}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.14: Fraction to Decimal
    # Focus: Convert fractions to decimal
    # Denom range: 2-100
    # -------------------------------------------------------------------------
    "3.14": SubStageConfig(
        stage_id="3.14",
        parent_stage=3,
        name="Fraction to Decimal",
        description="Convert fractions to decimal representation (denom 2-100)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=3,
        integer_only=False,  # Decimal results
        allowed_operations=None,  # Conversion operation
    ),
    # =========================================================================
    # PHASE 5: Negatives (3.15.X)
    # =========================================================================
    # -------------------------------------------------------------------------
    # Stage 3.15.1: Negative Frac Add/Sub
    # Focus: Add/sub with negative fractions
    # Denom range: 2-20
    # -------------------------------------------------------------------------
    "3.15.1": SubStageConfig(
        stage_id="3.15.1",
        parent_stage=3,
        name="Negative Frac Add/Sub",
        description="Add/subtract fractions with negatives (denom 2-20)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.ADD, FractionOp.SUB}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.15.2: Negative Frac Mul/Div
    # Focus: Mul/div with sign rules
    # Denom range: 2-20
    # -------------------------------------------------------------------------
    "3.15.2": SubStageConfig(
        stage_id="3.15.2",
        parent_stage=3,
        name="Negative Frac Mul/Div",
        description="Multiply/divide fractions with negatives and sign rules (denom 2-20)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=frozenset({FractionOp.MUL, FractionOp.DIV}),
    ),
    # -------------------------------------------------------------------------
    # Stage 3.15.3: Negative Frac Mixed — DEPRECATED: Use 3.15.3.1-3.15.3.3
    # -------------------------------------------------------------------------
    "3.15.3": SubStageConfig(
        stage_id="3.15.3",
        parent_stage=3,
        name="Negative Frac Mixed",
        description="All fraction operations with negatives (DEPRECATED - use 3.15.3.X)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=200,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        exclude_from_review=True,
        allowed_operations=None,
    ),
    # -------------------------------------------------------------------------
    # Stage 3.15.3.1: Negative Frac Mixed — 2-op, small denoms (2-10)
    # -------------------------------------------------------------------------
    "3.15.3.1": SubStageConfig(
        stage_id="3.15.3.1",
        parent_stage=3,
        name="Neg Frac Mixed 2op Small",
        description="2-op mixed negative fractions (denom 2-10)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=1,
        integer_only=True,
        allowed_operations=None,
    ),
    # -------------------------------------------------------------------------
    # Stage 3.15.3.2: Negative Frac Mixed — 2-op, larger denoms (2-20)
    # -------------------------------------------------------------------------
    "3.15.3.2": SubStageConfig(
        stage_id="3.15.3.2",
        parent_stage=3,
        name="Neg Frac Mixed 2op",
        description="2-op mixed negative fractions (denom 2-20)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=None,
    ),
    # -------------------------------------------------------------------------
    # Stage 3.15.3.3: Negative Frac Mixed — 3-op (denom 2-20)
    # -------------------------------------------------------------------------
    "3.15.3.3": SubStageConfig(
        stage_id="3.15.3.3",
        parent_stage=3,
        name="Neg Frac Mixed 3op",
        description="3-op mixed negative fractions (denom 2-20)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=4,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=200,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=None,
    ),
    # -------------------------------------------------------------------------
    # Stage 3.15.4: Negative Frac Compare
    # Focus: Comparison with negative fractions
    # Denom range: 2-50
    # -------------------------------------------------------------------------
    "3.15.4": SubStageConfig(
        stage_id="3.15.4",
        parent_stage=3,
        name="Negative Frac Compare",
        description="Compare negative fractions (denom 2-50)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        allowed_operations=None,  # Comparison operation
    ),
    # -------------------------------------------------------------------------
    # Stage 3.15: Negative Fractions - DEPRECATED: Use 3.15.1, 3.15.2, 3.15.3, 3.15.4
    # -------------------------------------------------------------------------
    "3.15": SubStageConfig(
        stage_id="3.15",
        parent_stage=3,
        name="Negative Fractions",
        description="All operations with negative fractions (DEPRECATED - use 3.15.X)",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.FRACTIONS}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
        exclude_from_review=True,  # DEPRECATED - no generator, exclude from lookback
        allowed_operations=None,
    ),
    # =========================================================================
    # Stage 4 Sub-Stages: Decimals Curriculum (38 substages)
    # =========================================================================

    # -------------------------------------------------------------------------
    # PHASE 0: Place Value & Conversion
    # -------------------------------------------------------------------------
    # Stage 4.1: Decimal Place Value — identify place values, 1-3dp, up to 9999.999
    # -------------------------------------------------------------------------
    "4.1": SubStageConfig(
        stage_id="4.1",
        parent_stage=4,
        name="Decimal Place Value",
        description="Identify place values, 1-3dp, up to 9999.999",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.2: Fraction to Decimal — terminating fractions to decimals
    # -------------------------------------------------------------------------
    "4.2": SubStageConfig(
        stage_id="4.2",
        parent_stage=4,
        name="Fraction to Decimal",
        description="Terminating fractions to decimals",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=1,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.3: Decimal to Fraction — 1-3dp decimals to simplified fractions
    # -------------------------------------------------------------------------
    "4.3": SubStageConfig(
        stage_id="4.3",
        parent_stage=4,
        name="Decimal to Fraction",
        description="1-3dp decimals to simplified fractions",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=1,
        max_steps=3,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),

    # -------------------------------------------------------------------------
    # PHASE 1: All Ops at 1-2 Integer Digits, 1dp
    # -------------------------------------------------------------------------
    # Stage 4.4.1: Decimal Add (1-2 int, 1dp) — e.g. 34.5 + 8.7
    # -------------------------------------------------------------------------
    "4.4.1": SubStageConfig(
        stage_id="4.4.1",
        parent_stage=4,
        name="Decimal Add (1-2 int, 1dp)",
        description="Decimal addition: 1-2 integer digits, 1dp — e.g. 34.5 + 8.7",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.4.2: Decimal Sub (1-2 int, 1dp) — e.g. 34.5 - 8.7
    # -------------------------------------------------------------------------
    "4.4.2": SubStageConfig(
        stage_id="4.4.2",
        parent_stage=4,
        name="Decimal Sub (1-2 int, 1dp)",
        description="Decimal subtraction: 1-2 integer digits, 1dp — e.g. 34.5 - 8.7",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.4.3: Decimal Mul: Dec × int (1-2 int) — e.g. 3.4 × 7
    # -------------------------------------------------------------------------
    "4.4.3": SubStageConfig(
        stage_id="4.4.3",
        parent_stage=4,
        name="Decimal Mul: Dec × int (1-2 int)",
        description="Decimal × integer multiplication: 1-2 int digits — e.g. 3.4 × 7",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.4.4: Decimal Mul: Dec × Dec (1-2 int, 1dp×1dp) — e.g. 3.4 × 2.7
    # -------------------------------------------------------------------------
    "4.4.4": SubStageConfig(
        stage_id="4.4.4",
        parent_stage=4,
        name="Decimal Mul: Dec × Dec (1-2 int, 1dp×1dp)",
        description="Decimal × decimal multiplication: 1-2 int digits, 1dp×1dp — e.g. 3.4 × 2.7",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.4.5: Decimal Div: Dec ÷ int (1-2 int) — e.g. 7.5 ÷ 4
    # -------------------------------------------------------------------------
    "4.4.5": SubStageConfig(
        stage_id="4.4.5",
        parent_stage=4,
        name="Decimal Div: Dec ÷ int (1-2 int)",
        description="Decimal ÷ integer division: 1-2 int digits — e.g. 7.5 ÷ 4",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.4.6: Decimal Div: Dec ÷ Dec (1-2 int, 1dp) — e.g. 7.5 ÷ 1.5
    # -------------------------------------------------------------------------
    "4.4.6": SubStageConfig(
        stage_id="4.4.6",
        parent_stage=4,
        name="Decimal Div: Dec ÷ Dec (1-2 int, 1dp)",
        description="Decimal ÷ decimal division: 1-2 int digits, 1dp — e.g. 7.5 ÷ 1.5",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),

    # -------------------------------------------------------------------------
    # PHASE 2: Scale to 2dp (1-2 integer digits)
    # -------------------------------------------------------------------------
    # Stage 4.5.1: Decimal Add (1-2 int, 2dp) — e.g. 34.56 + 8.79
    # -------------------------------------------------------------------------
    "4.5.1": SubStageConfig(
        stage_id="4.5.1",
        parent_stage=4,
        name="Decimal Add (1-2 int, 2dp)",
        description="Decimal addition: 1-2 integer digits, 2dp — e.g. 34.56 + 8.79",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.5.2: Decimal Sub (1-2 int, 2dp) — e.g. 34.56 - 8.79
    # -------------------------------------------------------------------------
    "4.5.2": SubStageConfig(
        stage_id="4.5.2",
        parent_stage=4,
        name="Decimal Sub (1-2 int, 2dp)",
        description="Decimal subtraction: 1-2 integer digits, 2dp — e.g. 34.56 - 8.79",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.5.3: Decimal Mul (1-2 int, 2dp×1dp) — e.g. 3.45 × 2.7
    # -------------------------------------------------------------------------
    "4.5.3": SubStageConfig(
        stage_id="4.5.3",
        parent_stage=4,
        name="Decimal Mul (1-2 int, 2dp×1dp)",
        description="Decimal multiplication: 1-2 int digits, 2dp×1dp — e.g. 3.45 × 2.7",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=3,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.5.4: Decimal Mul (1-2 int, 2dp×2dp) — e.g. 3.45 × 2.78
    # -------------------------------------------------------------------------
    "4.5.4": SubStageConfig(
        stage_id="4.5.4",
        parent_stage=4,
        name="Decimal Mul (1-2 int, 2dp×2dp)",
        description="Decimal multiplication: 1-2 int digits, 2dp×2dp — e.g. 3.45 × 2.78",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=3,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.5.5: Decimal Div (1-2 int, 2dp divisor) — e.g. 34.56 ÷ 1.23
    # -------------------------------------------------------------------------
    "4.5.5": SubStageConfig(
        stage_id="4.5.5",
        parent_stage=4,
        name="Decimal Div (1-2 int, 2dp divisor)",
        description="Decimal division: 1-2 int digits, 2dp divisor — e.g. 34.56 ÷ 1.23",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),

    # -------------------------------------------------------------------------
    # PHASE 3: Scale to 3 Integer Digits (1-2dp)
    # -------------------------------------------------------------------------
    # Stage 4.6.1: Decimal Add (3 int, 1-2dp) — e.g. 345.67 + 123.4
    # -------------------------------------------------------------------------
    "4.6.1": SubStageConfig(
        stage_id="4.6.1",
        parent_stage=4,
        name="Decimal Add (3 int, 1-2dp)",
        description="Decimal addition: 3 integer digits, 1-2dp — e.g. 345.67 + 123.4",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=3,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.6.2: Decimal Sub (3 int, 1-2dp) — e.g. 345.67 - 123.4
    # -------------------------------------------------------------------------
    "4.6.2": SubStageConfig(
        stage_id="4.6.2",
        parent_stage=4,
        name="Decimal Sub (3 int, 1-2dp)",
        description="Decimal subtraction: 3 integer digits, 1-2dp — e.g. 345.67 - 123.4",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=3,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.6.3: Decimal Mul (3 int × 1-2 int, 1-2dp) — e.g. 345.6 × 2.7
    # -------------------------------------------------------------------------
    "4.6.3": SubStageConfig(
        stage_id="4.6.3",
        parent_stage=4,
        name="Decimal Mul (3 int × 1-2 int, 1-2dp)",
        description="Decimal multiplication: 3 int × 1-2 int digits, 1-2dp — e.g. 345.6 × 2.7",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=3,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=3,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.6.4: Decimal Div (3 int ÷ 1-2 int, 1-2dp) — e.g. 345.6 ÷ 1.2
    # -------------------------------------------------------------------------
    "4.6.4": SubStageConfig(
        stage_id="4.6.4",
        parent_stage=4,
        name="Decimal Div (3 int ÷ 1-2 int, 1-2dp)",
        description="Decimal division: 3 int ÷ 1-2 int digits, 1-2dp — e.g. 345.6 ÷ 1.2",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=3,
        integer_only=True,
    ),

    # -------------------------------------------------------------------------
    # PHASE 4: Scale to 4 Integer Digits (1-3dp)
    # -------------------------------------------------------------------------
    # Stage 4.7.1: Decimal Add (4 int, 1-3dp) — e.g. 3456.789 + 1234.5
    # -------------------------------------------------------------------------
    "4.7.1": SubStageConfig(
        stage_id="4.7.1",
        parent_stage=4,
        name="Decimal Add (4 int, 1-3dp)",
        description="Decimal addition: 4 integer digits, 1-3dp — e.g. 3456.789 + 1234.5",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.7.2: Decimal Sub (4 int, 1-3dp) — e.g. 4567.89 - 1234.567
    # -------------------------------------------------------------------------
    "4.7.2": SubStageConfig(
        stage_id="4.7.2",
        parent_stage=4,
        name="Decimal Sub (4 int, 1-3dp)",
        description="Decimal subtraction: 4 integer digits, 1-3dp — e.g. 4567.89 - 1234.567",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.7.3: Decimal Mul (4 int × 1-2 int, 1-3dp) — e.g. 3456.7 × 2.345
    # -------------------------------------------------------------------------
    "4.7.3": SubStageConfig(
        stage_id="4.7.3",
        parent_stage=4,
        name="Decimal Mul (4 int × 1-2 int, 1-3dp)",
        description="Decimal multiplication: 4 int × 1-2 int digits, 1-3dp — e.g. 3456.7 × 2.345",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=3,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.7.4: Decimal Div (4 int, 1-3dp) — e.g. 3456.78 ÷ 1.2
    # -------------------------------------------------------------------------
    "4.7.4": SubStageConfig(
        stage_id="4.7.4",
        parent_stage=4,
        name="Decimal Div (4 int, 1-3dp)",
        description="Decimal division: 4 integer digits, 1-3dp — e.g. 3456.78 ÷ 1.2",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),

    # -------------------------------------------------------------------------
    # PHASE 5: Mixed Shapes (cross-scale generalization)
    # -------------------------------------------------------------------------
    # Stage 4.8.1: Mixed Shape Add/Sub — e.g. 3456.7 + 12.345
    # -------------------------------------------------------------------------
    "4.8.1": SubStageConfig(
        stage_id="4.8.1",
        parent_stage=4,
        name="Mixed Shape Add/Sub",
        description="Mixed shape add/subtract: cross-scale — e.g. 3456.7 + 12.345",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.8.2: Mixed Shape Mul — e.g. 1234.5 × 0.678
    # -------------------------------------------------------------------------
    "4.8.2": SubStageConfig(
        stage_id="4.8.2",
        parent_stage=4,
        name="Mixed Shape Mul",
        description="Mixed shape multiplication: cross-scale — e.g. 1234.5 × 0.678",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=3,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.8.3: Mixed Shape Div — e.g. 1234.567 ÷ 0.45
    # -------------------------------------------------------------------------
    "4.8.3": SubStageConfig(
        stage_id="4.8.3",
        parent_stage=4,
        name="Mixed Shape Div",
        description="Mixed shape division: cross-scale — e.g. 1234.567 ÷ 0.45",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),

    # -------------------------------------------------------------------------
    # PHASE 6: Comparison
    # -------------------------------------------------------------------------
    # Stage 4.9.1: Decimal Compare (1-2 int, 1-2dp) — Compare decimals with <, >, =
    # -------------------------------------------------------------------------
    "4.9.1": SubStageConfig(
        stage_id="4.9.1",
        parent_stage=4,
        name="Decimal Compare (1-2 int, 1-2dp)",
        description="Compare decimals with <, >, =: 1-2 int digits, 1-2dp",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=4,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=2,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.9.2: Decimal Compare (3-4 int, 1-3dp) — Compare up to XXXX.XXX
    # -------------------------------------------------------------------------
    "4.9.2": SubStageConfig(
        stage_id="4.9.2",
        parent_stage=4,
        name="Decimal Compare (3-4 int, 1-3dp)",
        description="Compare decimals with <, >, =: up to XXXX.XXX",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=2,
        max_steps=5,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.98,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),

    # -------------------------------------------------------------------------
    # PHASE 7: Mixed Ops & PEMDAS
    # -------------------------------------------------------------------------
    # Stage 4.10.1: Mixed Add/Sub chain (2-op) — e.g. 3.45 + 1.2 - 0.87
    # -------------------------------------------------------------------------
    "4.10.1": SubStageConfig(
        stage_id="4.10.1",
        parent_stage=4,
        name="Mixed Add/Sub chain (2-op)",
        description="Mixed add/subtract chain: 2-op — e.g. 3.45 + 1.2 - 0.87",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=4,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.97,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.10.2: Mixed All Ops (2-op) — e.g. 3.45 × 2 + 1.2
    # -------------------------------------------------------------------------
    "4.10.2": SubStageConfig(
        stage_id="4.10.2",
        parent_stage=4,
        name="Mixed All Ops (2-op)",
        description="Mixed all ops: 2-op — e.g. 3.45 × 2 + 1.2",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=4,
        max_steps=12,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.10.3: PEMDAS a + b×c — mul first then add
    # -------------------------------------------------------------------------
    "4.10.3": SubStageConfig(
        stage_id="4.10.3",
        parent_stage=4,
        name="PEMDAS a + b×c",
        description="PEMDAS: multiplication before addition — e.g. 1.2 + 3.4 × 5.6",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=5,
        max_steps=14,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.10.4: PEMDAS (a+b)×c parens — parens first
    # -------------------------------------------------------------------------
    "4.10.4": SubStageConfig(
        stage_id="4.10.4",
        parent_stage=4,
        name="PEMDAS (a+b)×c parens",
        description="PEMDAS: parentheses first — e.g. (1.2 + 3.4) × 5.6",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=5,
        max_steps=14,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.10.5: PEMDAS 3-op full — full order of operations
    # -------------------------------------------------------------------------
    "4.10.5": SubStageConfig(
        stage_id="4.10.5",
        parent_stage=4,
        name="PEMDAS 3-op full",
        description="PEMDAS: full order of operations, 3-op — e.g. (1.2 + 3.4) × 5.6 - 2.1",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=6,
        max_steps=18,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),

    # -------------------------------------------------------------------------
    # PHASE 8: Negative Decimals
    # -------------------------------------------------------------------------
    # Stage 4.11.1: Negative Decimal Add/Sub — sign rules + decimal ops
    # -------------------------------------------------------------------------
    "4.11.1": SubStageConfig(
        stage_id="4.11.1",
        parent_stage=4,
        name="Negative Decimal Add/Sub",
        description="Negative decimal add/subtract: sign rules + decimal ops",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=3,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.11.2: Negative Decimal Mul/Div — sign rules + decimal ops
    # -------------------------------------------------------------------------
    "4.11.2": SubStageConfig(
        stage_id="4.11.2",
        parent_stage=4,
        name="Negative Decimal Mul/Div",
        description="Negative decimal multiply/divide: sign rules + decimal ops",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=3,
        max_steps=10,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Stage 4.11.3: Negative Decimal PEMDAS — full pipeline
    # -------------------------------------------------------------------------
    "4.11.3": SubStageConfig(
        stage_id="4.11.3",
        parent_stage=4,
        name="Negative Decimal PEMDAS",
        description="Negative decimal PEMDAS: full pipeline with negatives",
        vocab_tier=3,
        allowed_domains=frozenset({Domain.DECIMALS}),
        min_steps=6,
        max_steps=20,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.95,
        min_problems_for_advancement=100,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
    ),
    # -------------------------------------------------------------------------
    # Overfit Stage: Fixed 20 two-digit addition problems for grokking experiments
    # -------------------------------------------------------------------------
    "overfit-0": SubStageConfig(
        stage_id="overfit-0",
        parent_stage=0,
        name="Overfit Experiment (2-Digit Addition)",
        description="Exact same 20 two-digit addition problems, same order, for grokking study",
        vocab_tier=1,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=2,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=10000,  # Effectively infinite - never graduate
        use_dual_format=False,  # No scratchpad format
        min_digits=2,
        max_digits=2,
        integer_only=True,
        exclude_from_review=True,  # CRITICAL: Don't mix with other stages
        allowed_operations=frozenset({ArithmeticOp.ADD}),
    ),
    "overfit-2": SubStageConfig(
        stage_id="overfit-2",
        parent_stage=2,
        name="Overfit Experiment (Mixed Stage 2 Operations)",
        description="Fixed mixed Stage 2 arithmetic problems for grokking study",
        vocab_tier=2,
        allowed_domains=frozenset({Domain.ARITHMETIC}),
        min_steps=1,
        max_steps=12,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.99,
        min_problems_for_advancement=10000,
        use_dual_format=False,
        min_digits=1,
        max_digits=4,
        integer_only=True,
        exclude_from_review=True,
        allowed_operations=frozenset({
            ArithmeticOp.ADD,
            ArithmeticOp.SUB,
            ArithmeticOp.MUL,
            ArithmeticOp.DIV,
            ArithmeticOp.MOD,
        }),
    ),
    # =========================================================================
    # Stage 5 Sub-Stages: Pre-Algebra
    # Variable substitution, equation solving, distribution, coefficients
    # Negatives throughout. Edge cases weighted ~12%.
    # =========================================================================
    # --- Phase 1: Variable Substitution ---
    "5.1.1": SubStageConfig(
        stage_id="5.1.1", parent_stage=5,
        name="Substitution Linear Small",
        description="Evaluate ax+b given x; a∈[1,9], b∈[-9,9], x∈[-9,9], 1-2 digit results",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True,
        allowed_operations=None,
    ),
    "5.1.2": SubStageConfig(
        stage_id="5.1.2", parent_stage=5,
        name="Substitution Linear Large",
        description="Evaluate ax+b given x; a∈[2,99], b∈[-99,99], x∈[-99,99], 3-4 digit results",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=True,
        allowed_operations=None,
    ),
    "5.1.3": SubStageConfig(
        stage_id="5.1.3", parent_stage=5,
        name="Substitution Quadratic Small",
        description="Evaluate ax²+bx+c given x; small coefficients, 1-3 digit results",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=6,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True,
        allowed_operations=None,
    ),
    "5.1.4": SubStageConfig(
        stage_id="5.1.4", parent_stage=5,
        name="Substitution Quadratic Large",
        description="Evaluate ax²+bx+c given x; larger coefficients, 4-5 digit results",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=6,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=3, max_digits=5, integer_only=True,
        allowed_operations=None,
    ),
    # --- Phase 2: One-Step Equations ---
    "5.2.1": SubStageConfig(
        stage_id="5.2.1", parent_stage=5,
        name="One-Step Add/Sub Small",
        description="Solve x±a=b; 1-3 digit solutions, negatives included",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=4,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True,
        allowed_operations=frozenset({ArithmeticOp.ADD, ArithmeticOp.SUB}),
    ),
    "5.2.2": SubStageConfig(
        stage_id="5.2.2", parent_stage=5,
        name="One-Step Add/Sub Large",
        description="Solve x±a=b; 4-5 digit solutions, negatives included",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=4,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=4, max_digits=5, integer_only=True,
        allowed_operations=frozenset({ArithmeticOp.ADD, ArithmeticOp.SUB}),
    ),
    "5.2.3": SubStageConfig(
        stage_id="5.2.3", parent_stage=5,
        name="One-Step Mul/Div Small",
        description="Solve ax=b or x÷a=b; 1-3 digit solutions, negatives included",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=4,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True,
        allowed_operations=frozenset({ArithmeticOp.MUL, ArithmeticOp.DIV}),
    ),
    "5.2.4": SubStageConfig(
        stage_id="5.2.4", parent_stage=5,
        name="One-Step Mul/Div Large",
        description="Solve ax=b or x÷a=b; 4-5 digit solutions, negatives included",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=4,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=4, max_digits=5, integer_only=True,
        allowed_operations=frozenset({ArithmeticOp.MUL, ArithmeticOp.DIV}),
    ),
    # --- Phase 3: Two-Step Equations ---
    "5.3.1": SubStageConfig(
        stage_id="5.3.1", parent_stage=5,
        name="Two-Step Small",
        description="Solve ax±b=c; 1-3 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6, max_steps=6,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True,
        allowed_operations=None,
    ),
    "5.3.2": SubStageConfig(
        stage_id="5.3.2", parent_stage=5,
        name="Two-Step Large",
        description="Solve ax±b=c; 4-5 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6, max_steps=6,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=4, max_digits=5, integer_only=True,
        allowed_operations=None,
    ),
    # --- Phase 4: Variables on Both Sides ---
    "5.4.1": SubStageConfig(
        stage_id="5.4.1", parent_stage=5,
        name="Both Sides Small",
        description="Solve ax+b=cx+d; 1-3 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=6,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True,
        allowed_operations=None,
    ),
    "5.4.2": SubStageConfig(
        stage_id="5.4.2", parent_stage=5,
        name="Both Sides Large",
        description="Solve ax+b=cx+d; 4-5 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=6,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=4, max_digits=5, integer_only=True,
        allowed_operations=None,
    ),
    # --- Phase 5: Distribution ---
    "5.5.1": SubStageConfig(
        stage_id="5.5.1", parent_stage=5,
        name="Distribution Small",
        description="Solve a(x+b)=c; 1-3 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True,
        allowed_operations=None,
    ),
    "5.5.2": SubStageConfig(
        stage_id="5.5.2", parent_stage=5,
        name="Distribution Large",
        description="Solve a(x+b)=c; 4-5 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=4, max_digits=5, integer_only=True,
        allowed_operations=None,
    ),
    # --- Phase 6: Multi-Step Distribution ---
    "5.6.1": SubStageConfig(
        stage_id="5.6.1", parent_stage=5,
        name="Multi-Dist Single Small",
        description="Solve a(x+b)+e=f; 1-3 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True,
        allowed_operations=None,
    ),
    "5.6.2": SubStageConfig(
        stage_id="5.6.2", parent_stage=5,
        name="Multi-Dist Single Large",
        description="Solve a(x+b)+e=f; 4-6 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=4, max_digits=6, integer_only=True,
        allowed_operations=None,
    ),
    "5.6.3": SubStageConfig(
        stage_id="5.6.3", parent_stage=5,
        name="Multi-Dist Double Small",
        description="Solve a(x+b)+c(x+d)=e; 1-3 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6, max_steps=8,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True,
        allowed_operations=None,
    ),
    "5.6.4": SubStageConfig(
        stage_id="5.6.4", parent_stage=5,
        name="Multi-Dist Double Large",
        description="Solve a(x+b)+c(x+d)=e; 4-6 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6, max_steps=8,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=4, max_digits=6, integer_only=True,
        allowed_operations=None,
    ),
    # --- Phase 7: Fraction/Decimal Coefficients ---
    "5.7.1": SubStageConfig(
        stage_id="5.7.1", parent_stage=5,
        name="Fraction Coefficients",
        description="Solve (a/b)x+c=d with fraction coefficients; 1-3 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6, max_steps=7,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True,
        allowed_operations=None,
    ),
    "5.7.2": SubStageConfig(
        stage_id="5.7.2", parent_stage=5,
        name="Decimal Coefficients",
        description="Solve a.bx+c=d with decimal coefficients; integer reduction; 1-3 digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7,
        word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True,
        allowed_operations=None,
    ),
    # =========================================================================
    # Stage 5.8: Literal Equations (simple)
    # =========================================================================
    "5.8.1": SubStageConfig(stage_id="5.8.1", parent_stage=5, name="Literal Eq: Add/Sub",
        description="Solve a+b=c for any variable; pure symbolic answers",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=1, integer_only=False, allowed_operations=None),
    "5.8.2": SubStageConfig(stage_id="5.8.2", parent_stage=5, name="Literal Eq: Mul/Div",
        description="Solve ab=c or a/b=c for any variable; pure symbolic answers",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=1, integer_only=False, allowed_operations=None),
    "5.8.3": SubStageConfig(stage_id="5.8.3", parent_stage=5, name="Literal Eq: Two-Step",
        description="Solve ab+c=d for any variable; two inverse operations",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=1, integer_only=False, allowed_operations=None),
    "5.8.4": SubStageConfig(stage_id="5.8.4", parent_stage=5, name="Literal Eq: Denominator",
        description="Solve a/b+c=d for b (target in denominator)",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=1, integer_only=False, allowed_operations=None),
    "5.8.5": SubStageConfig(stage_id="5.8.5", parent_stage=5, name="Literal Eq: Distribution",
        description="Solve a(b+c)=d for any variable; distribution/factoring",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=1, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 5.9: Formula Substitution
    # =========================================================================
    "5.9.1": SubStageConfig(stage_id="5.9.1", parent_stage=5, name="Formula Sub: Geometry",
        description="Plug values into geometry formulas (A=lw, P=2l+2w, V=lwh, etc.)",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=True, allowed_operations=None),
    "5.9.2": SubStageConfig(stage_id="5.9.2", parent_stage=5, name="Formula Sub: Physics",
        description="Plug values into physics formulas (F=ma, d=vt, W=Fd, etc.)",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=True, allowed_operations=None),
    "5.9.3": SubStageConfig(stage_id="5.9.3", parent_stage=5, name="Formula Sub: Constants",
        description="Formulas with π, ℯ, φ, g, √2, √3 — evaluate with given constant values",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=5, integer_only=False, allowed_operations=None),
    "5.9.4": SubStageConfig(stage_id="5.9.4", parent_stage=5, name="Formula Sub: Multi-Step",
        description="Multi-step formula evaluation (KE=½mv², PE=mgh, z-score, etc.)",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=5, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 5.10: Slope & Linear Equations
    # =========================================================================
    "5.10.1": SubStageConfig(stage_id="5.10.1", parent_stage=5, name="Slope From Points",
        description="Calculate slope m=(y₂−y₁)/(x₂−x₁) from two coordinate points",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=False, allowed_operations=None),
    "5.10.2": SubStageConfig(stage_id="5.10.2", parent_stage=5, name="Slope-Intercept Form",
        description="Convert ax+by=c to y=mx+b slope-intercept form",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=False, allowed_operations=None),
    "5.10.3": SubStageConfig(stage_id="5.10.3", parent_stage=5, name="Write Line Equation",
        description="Write y=mx+b from a point and slope",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=False, allowed_operations=None),
    "5.10.4": SubStageConfig(stage_id="5.10.4", parent_stage=5, name="Parallel/Perpendicular",
        description="Determine if two lines are parallel, perpendicular, or neither",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 5.11: Function Notation
    # =========================================================================
    "5.11.1": SubStageConfig(stage_id="5.11.1", parent_stage=5, name="Function Eval",
        description="Evaluate f(x)=ax+b or f(x)=ax²+bx+c at a given value",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "5.11.2": SubStageConfig(stage_id="5.11.2", parent_stage=5, name="Multi-Variable Functions",
        description="Evaluate f(x,y)=ax+by+c at given values",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "5.11.3": SubStageConfig(stage_id="5.11.3", parent_stage=5, name="Function Domain",
        description="Find domain restrictions: division by zero, square root constraints",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 6 Sub-Stages: Algebra
    # Polynomial operations, FOIL, factoring, division, quadratics, systems,
    # rational expressions, exponents, logarithms, symbolic, inequalities
    # =========================================================================
    # --- Phase 1: Polynomial Operations ---
    "6.1.1": SubStageConfig(stage_id="6.1.1", parent_stage=6, name="Combine Like Terms Linear",
        description="Combine linear like terms, 1-digit coefficients",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=1, integer_only=True, allowed_operations=None),
    "6.1.2": SubStageConfig(stage_id="6.1.2", parent_stage=6, name="Combine Like Terms Quadratic",
        description="Combine quadratic+ like terms, 1-digit coefficients",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.1.3": SubStageConfig(stage_id="6.1.3", parent_stage=6, name="Polynomial Add/Sub",
        description="Add and subtract polynomials, 1-digit coefficients",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6, max_steps=10, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.1.4": SubStageConfig(stage_id="6.1.4", parent_stage=6, name="Monomial Multiplication",
        description="Multiply monomial by polynomial",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.1.5": SubStageConfig(stage_id="6.1.5", parent_stage=6, name="Poly Ops Large Coefficients",
        description="Polynomial operations with 2-3 digit coefficients, up to 5-digit results",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=2, max_digits=5, integer_only=True, allowed_operations=None),
    # --- Phase 2: FOIL & Special Products ---
    "6.2.1": SubStageConfig(stage_id="6.2.1", parent_stage=6, name="Basic FOIL",
        description="FOIL (x+a)(x+b) with 1-digit constants",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.2.2": SubStageConfig(stage_id="6.2.2", parent_stage=6, name="FOIL Negatives",
        description="FOIL with negative constants",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.2.3": SubStageConfig(stage_id="6.2.3", parent_stage=6, name="General FOIL",
        description="FOIL (ax+b)(cx+d) with small coefficients",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.2.4": SubStageConfig(stage_id="6.2.4", parent_stage=6, name="Special Products",
        description="(a+b)², (a-b)², (a+b)(a-b) difference of squares",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.2.5": SubStageConfig(stage_id="6.2.5", parent_stage=6, name="FOIL Large Coefficients",
        description="FOIL with 2-digit coefficients, up to 5-digit results",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=2, max_digits=5, integer_only=True, allowed_operations=None),
    # --- Phase 3: Factoring ---
    "6.3.1": SubStageConfig(stage_id="6.3.1", parent_stage=6, name="GCF Factoring",
        description="Factor out greatest common factor",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.3.2": SubStageConfig(stage_id="6.3.2", parent_stage=6, name="Trinomial Factoring Positive",
        description="Factor x²+bx+c with positive factors",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.3.3": SubStageConfig(stage_id="6.3.3", parent_stage=6, name="Trinomial Factoring Mixed",
        description="Factor x²+bx+c with mixed-sign factors",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.3.4": SubStageConfig(stage_id="6.3.4", parent_stage=6, name="Leading Coefficient Factoring",
        description="Factor ax²+bx+c with a>1, factor by grouping",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.3.5": SubStageConfig(stage_id="6.3.5", parent_stage=6, name="Special Factoring",
        description="Difference of squares x²-a², perfect square trinomials",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.3.6": SubStageConfig(stage_id="6.3.6", parent_stage=6, name="Sum/Difference of Cubes",
        description="Factor a³±b³ using cube formulas",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    # --- Phase 3b: Completing the Square ---
    "6.3.7": SubStageConfig(stage_id="6.3.7", parent_stage=6, name="Completing Square (a=1)",
        description="Solve x²+bx+c=0 by completing the square, leading coefficient 1",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=False, allowed_operations=None),
    "6.3.8": SubStageConfig(stage_id="6.3.8", parent_stage=6, name="Completing Square (a>1)",
        description="Solve ax²+bx+c=0 by completing the square, leading coefficient >1",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=False, allowed_operations=None),
    # --- Phase 4: Polynomial Division ---
    "6.4.1": SubStageConfig(stage_id="6.4.1", parent_stage=6, name="Monomial Division",
        description="Divide polynomial by monomial",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.4.2": SubStageConfig(stage_id="6.4.2", parent_stage=6, name="Poly Division Linear",
        description="Divide degree 2-3 polynomial by linear factor",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.4.3": SubStageConfig(stage_id="6.4.3", parent_stage=6, name="Poly Division Higher",
        description="Divide degree 3-4 polynomial by linear factor",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=12, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    # --- Phase 5: Quadratic Equations ---
    "6.5.1": SubStageConfig(stage_id="6.5.1", parent_stage=6, name="Quadratic Factor Simple",
        description="Solve x²+bx+c=0 by factoring",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.5.2": SubStageConfig(stage_id="6.5.2", parent_stage=6, name="Quadratic Factor Leading",
        description="Solve ax²+bx+c=0 by factoring, a>1",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.5.3": SubStageConfig(stage_id="6.5.3", parent_stage=6, name="Quadratic Formula Rational",
        description="Quadratic formula with perfect square discriminant",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.5.4": SubStageConfig(stage_id="6.5.4", parent_stage=6, name="Quadratic Formula Irrational",
        description="Quadratic formula with irrational roots (symbolic √ answer)",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=False, allowed_operations=None),
    "6.5.5": SubStageConfig(stage_id="6.5.5", parent_stage=6, name="Quadratic Large Coefficients",
        description="Quadratic equations with 2-digit coefficients",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=2, max_digits=5, integer_only=True, allowed_operations=None),
    # --- Phase 6: Systems of Equations ---
    "6.6.1": SubStageConfig(stage_id="6.6.1", parent_stage=6, name="Systems Substitution",
        description="2×2 systems via substitution, one equation pre-solved",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.6.2": SubStageConfig(stage_id="6.6.2", parent_stage=6, name="Systems Elimination",
        description="2×2 systems via elimination, coefficients align",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.6.3": SubStageConfig(stage_id="6.6.3", parent_stage=6, name="Systems General",
        description="General 2×2 systems, may need equation multiplication",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.6.4": SubStageConfig(stage_id="6.6.4", parent_stage=6, name="Systems Large Coefficients",
        description="2×2 systems with 2-digit coefficients, up to 5-digit solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=6, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=2, max_digits=5, integer_only=True, allowed_operations=None),
    # --- Phase 7: Rational Expressions ---
    "6.7.1": SubStageConfig(stage_id="6.7.1", parent_stage=6, name="Rational Simplify",
        description="Simplify rational expressions by factoring and canceling",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.7.2": SubStageConfig(stage_id="6.7.2", parent_stage=6, name="Rational Mul/Div",
        description="Multiply and divide rational expressions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.7.3": SubStageConfig(stage_id="6.7.3", parent_stage=6, name="Rational Add/Sub Same Denom",
        description="Add/subtract rational expressions with same denominator",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.7.4": SubStageConfig(stage_id="6.7.4", parent_stage=6, name="Rational Add/Sub Diff Denom",
        description="Add/subtract rational expressions with different denominators",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    # --- Phase 8: Radical & Rational Equations ---
    "6.8.1": SubStageConfig(stage_id="6.8.1", parent_stage=6, name="Radical Equations",
        description="Solve √(ax+b)=c type equations",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.8.2": SubStageConfig(stage_id="6.8.2", parent_stage=6, name="Simple Rational Equations",
        description="Solve a/x=b and a/(x+c)=b type equations",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.8.3": SubStageConfig(stage_id="6.8.3", parent_stage=6, name="Complex Rational Equations",
        description="Solve a/x + b = c type rational equations",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    # --- Phase 9: Exponent Rules ---
    "6.9.1": SubStageConfig(stage_id="6.9.1", parent_stage=6, name="Exponent Product/Quotient",
        description="Product and quotient rules for exponents",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.9.2": SubStageConfig(stage_id="6.9.2", parent_stage=6, name="Exponent Power/Zero/Negative",
        description="Power rule, zero exponent, negative exponents",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    "6.9.3": SubStageConfig(stage_id="6.9.3", parent_stage=6, name="Exponent Mixed",
        description="Mixed exponent simplification with multiple rules",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.9.4": SubStageConfig(stage_id="6.9.4", parent_stage=6, name="Exponent Large Results",
        description="Numeric exponentiation with 4-6 digit results",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=3, max_digits=6, integer_only=True, allowed_operations=None),
    # --- Phase 10: Logarithms ---
    "6.10.1": SubStageConfig(stage_id="6.10.1", parent_stage=6, name="Basic Logarithms",
        description="Evaluate log_b(x) by converting to exponential form",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.10.2": SubStageConfig(stage_id="6.10.2", parent_stage=6, name="Log Properties",
        description="Product, quotient, power rules for logarithms",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.10.3": SubStageConfig(stage_id="6.10.3", parent_stage=6, name="Log Equations",
        description="Solve logarithmic equations for x",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=True, allowed_operations=None),
    # --- Phase 10b: Exponential Equations ---
    "6.10.4": SubStageConfig(stage_id="6.10.4", parent_stage=6, name="Exponential Eq (Integer)",
        description="Solve b^x=n where n is a power of b; integer solutions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=6, integer_only=True, allowed_operations=None),
    "6.10.5": SubStageConfig(stage_id="6.10.5", parent_stage=6, name="Exponential Eq (Log)",
        description="Solve b^x=c requiring logarithm answer; symbolic log output",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=1, max_steps=2, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=False, allowed_operations=None),
    "6.10.6": SubStageConfig(stage_id="6.10.6", parent_stage=6, name="Natural Exponential Eq",
        description="Solve ℯ^(kx)=c using natural logarithm; symbolic ln output",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=1, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=False, allowed_operations=None),
    # --- Phase 11: Symbolic Constants & Radicals ---
    "6.11.1": SubStageConfig(stage_id="6.11.1", parent_stage=6, name="Pi Operations",
        description="Arithmetic with π: combine, multiply, area formulas",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=1, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=False, allowed_operations=None),
    "6.11.2": SubStageConfig(stage_id="6.11.2", parent_stage=6, name="Simplify Radicals",
        description="Simplify √n to a√b form",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.11.3": SubStageConfig(stage_id="6.11.3", parent_stage=6, name="Radical Arithmetic",
        description="Add/multiply radical expressions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=1, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.11.4": SubStageConfig(stage_id="6.11.4", parent_stage=6, name="Rationalize Denominators",
        description="Rationalize 1/√a and b/√a denominators",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=True, allowed_operations=None),
    # --- Phase 12: Inequalities & Absolute Value ---
    "6.12.1": SubStageConfig(stage_id="6.12.1", parent_stage=6, name="Linear Inequalities",
        description="Solve linear inequalities with sign flip on negative division",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.12.2": SubStageConfig(stage_id="6.12.2", parent_stage=6, name="Absolute Value Equations",
        description="Solve |ax+b|=c with two cases",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.12.3": SubStageConfig(stage_id="6.12.3", parent_stage=6, name="Absolute Value Inequalities",
        description="Solve |ax+b|<c and |ax+b|>c type inequalities",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    # --- Phase 12b: Compound Inequalities ---
    "6.12.4": SubStageConfig(stage_id="6.12.4", parent_stage=6, name="Compound Inequality (AND)",
        description="Solve a < bx+c < d with sign-flip on negative division",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=False, allowed_operations=None),
    "6.12.5": SubStageConfig(stage_id="6.12.5", parent_stage=6, name="Compound Inequality (OR)",
        description="Solve bx+c < a OR bx+c > d",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 6.13: Advanced Literal Equations
    # =========================================================================
    "6.13.1": SubStageConfig(stage_id="6.13.1", parent_stage=6, name="Literal Eq: Both Sides",
        description="Solve ab+c=db+e for b; factor out target variable",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=1, integer_only=False, allowed_operations=None),
    "6.13.2": SubStageConfig(stage_id="6.13.2", parent_stage=6, name="Literal Eq: With Roots",
        description="Solve a²=bc or ab²=c requiring square root",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=1, max_steps=2, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=1, integer_only=False, allowed_operations=None),
    "6.13.3": SubStageConfig(stage_id="6.13.3", parent_stage=6, name="Literal Eq: Multi-Step",
        description="Solve (ab+c)/d=e or a(b+c)−d=e; 3+ step chains",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=1, integer_only=False, allowed_operations=None),
    "6.13.4": SubStageConfig(stage_id="6.13.4", parent_stage=6, name="Formula Rearrangement",
        description="Rearrange real formulas (V=πr²h, KE=½mv², etc.) using sym_engine",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=1, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=1, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 6.14: Function Composition & Inverse
    # =========================================================================
    "6.14.1": SubStageConfig(stage_id="6.14.1", parent_stage=6, name="Function Composition",
        description="Evaluate f(g(x)) with linear functions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.14.2": SubStageConfig(stage_id="6.14.2", parent_stage=6, name="Inverse (Linear)",
        description="Find f⁻¹(x) for linear functions; swap and solve",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=False, allowed_operations=None),
    "6.14.3": SubStageConfig(stage_id="6.14.3", parent_stage=6, name="Inverse (Rational)",
        description="Find f⁻¹(x) for (x+a)/(x+b); cross multiply, collect, factor",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=2, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 6.15: Sequences & Series
    # =========================================================================
    "6.15.1": SubStageConfig(stage_id="6.15.1", parent_stage=6, name="Arithmetic Sequences",
        description="Find nth term, common difference; aₙ=a₁+(n−1)d",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=True, allowed_operations=None),
    "6.15.2": SubStageConfig(stage_id="6.15.2", parent_stage=6, name="Arithmetic Series",
        description="Sum first n terms; Sₙ=n(a₁+aₙ)/2",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=10, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=True, allowed_operations=None),
    "6.15.3": SubStageConfig(stage_id="6.15.3", parent_stage=6, name="Geometric Sequences",
        description="Find nth term, common ratio; aₙ=a₁×rⁿ⁻¹",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=4, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=6, integer_only=True, allowed_operations=None),
    "6.15.4": SubStageConfig(stage_id="6.15.4", parent_stage=6, name="Geometric Series",
        description="Sum first n terms; Sₙ=a₁(1−rⁿ)/(1−r)",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=6, integer_only=True, allowed_operations=None),
    # =========================================================================
    # Stage 6.16: Piecewise Functions
    # =========================================================================
    "6.16.1": SubStageConfig(stage_id="6.16.1", parent_stage=6, name="Piecewise Eval",
        description="Evaluate piecewise function at given x; check conditions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=3, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    "6.16.2": SubStageConfig(stage_id="6.16.2", parent_stage=6, name="Piecewise Solve",
        description="Find x where f(x)=k; check each branch, validate domain",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=True, allowed_operations=None),
    # =========================================================================
    # Stage 6.17: Function Behavior & Representation
    # =========================================================================
    "6.17.1": SubStageConfig(stage_id="6.17.1", parent_stage=6, name="Quadratic Features",
        description="Find vertex, axis, range, or intercepts from quadratic forms",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=False, allowed_operations=None),
    "6.17.2": SubStageConfig(stage_id="6.17.2", parent_stage=6, name="Function Transformations",
        description="Translate between base-function transformations and transformed points/parameters",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=False, allowed_operations=None),
    "6.17.3": SubStageConfig(stage_id="6.17.3", parent_stage=6, name="Rational Function Features",
        description="Find asymptotes, holes, and domain restrictions for simple rational functions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 6.18: Sign Charts & Interval Reasoning
    # =========================================================================
    "6.18.1": SubStageConfig(stage_id="6.18.1", parent_stage=6, name="Quadratic Sign Charts",
        description="Solve factored quadratic inequalities by critical points and sign intervals",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=False, allowed_operations=None),
    "6.18.2": SubStageConfig(stage_id="6.18.2", parent_stage=6, name="Rational Sign Charts",
        description="Solve rational inequalities with zero, undefined point, interval signs, and exclusions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 6.19: Parameter & Root Reasoning
    # =========================================================================
    "6.19.1": SubStageConfig(stage_id="6.19.1", parent_stage=6, name="Discriminant Parameter Cases",
        description="Use discriminants to find parameter ranges for root-count cases",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=False, allowed_operations=None),
    "6.19.2": SubStageConfig(stage_id="6.19.2", parent_stage=6, name="Vieta Root Transformations",
        description="Use sum/product of roots to construct quadratics or transform root expressions",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 6.20: Algebraic Identities
    # =========================================================================
    "6.20.1": SubStageConfig(stage_id="6.20.1", parent_stage=6, name="Identity Verification",
        description="Verify, complete, or simplify algebraic identities by symbolic transformation",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=2, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=4, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 6.21: Algebra Modeling
    # =========================================================================
    "6.21.1": SubStageConfig(stage_id="6.21.1", parent_stage=6, name="Equation Modeling",
        description="Translate compact word problems into equations: mixture, rate, work, age, distance",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=9, word_problems=True, word_problem_ratio=1.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=6, integer_only=False, allowed_operations=None),
    "6.21.2": SubStageConfig(stage_id="6.21.2", parent_stage=6, name="Exponential Modeling",
        description="Evaluate growth and decay models, including large values and scientific notation",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=10, word_problems=True, word_problem_ratio=0.5,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=2, max_digits=7, integer_only=False, allowed_operations=None),
    # =========================================================================
    # Stage 6.22: Numeric Scale, Scientific Notation, Significant Figures
    # =========================================================================
    "6.22.1": SubStageConfig(stage_id="6.22.1", parent_stage=6, name="Scientific Notation Arithmetic",
        description="Multiply, divide, and power scientific-notation quantities with normalized traces",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=2, max_digits=7, integer_only=False, allowed_operations=None),
    "6.22.2": SubStageConfig(stage_id="6.22.2", parent_stage=6, name="Significant Figures",
        description="Compute measurement operations and round by significant-figure or decimal-place rules",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=7, integer_only=False, allowed_operations=None),
    "6.22.3": SubStageConfig(stage_id="6.22.3", parent_stage=6, name="Large Formula Evaluation",
        description="Evaluate five-digit by three-digit formulas with explicit place-value multiplication",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=14, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=3, max_digits=5, integer_only=False, allowed_operations=None),
    "6.22.4": SubStageConfig(stage_id="6.22.4", parent_stage=6, name="Large Quadratic Evaluation",
        description="Evaluate quadratics at three-digit inputs with explicit place-value squaring",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4, max_steps=13, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=3, integer_only=False, allowed_operations=None),
    "6.22.5": SubStageConfig(stage_id="6.22.5", parent_stage=6, name="Large Linear Equations",
        description="Solve for at most five-digit values with explicit exact long-division digits",
        vocab_tier=4, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=20, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.99, min_problems_for_advancement=100,
        use_dual_format=False, min_digits=1, max_digits=5, integer_only=False, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 7: Algebraic Strategy Bridge
    # -------------------------------------------------------------------------
    "7.1": SubStageConfig(
        stage_id="7.1",
        parent_stage=7,
        name="Strategic Substitution",
        description="Choose a substitution that turns a disguised equation into a solved form",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=False,
        allowed_operations=None,
    ),
    "7.2": SubStageConfig(
        stage_id="7.2",
        parent_stage=7,
        name="Hidden Factorization",
        description="Expose a concealed factorization or identity before solving",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=False,
        allowed_operations=None,
    ),
    "7.3": SubStageConfig(
        stage_id="7.3",
        parent_stage=7,
        name="Symmetric Expressions",
        description="Use sum/product invariants to evaluate symmetric expressions",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=False,
        allowed_operations=None,
    ),
    "7.4": SubStageConfig(
        stage_id="7.4",
        parent_stage=7,
        name="Vieta Root Transformations",
        description="Transform roots using Vieta data without solving for roots individually",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=False,
        allowed_operations=None,
    ),
    "7.5": SubStageConfig(
        stage_id="7.5",
        parent_stage=7,
        name="Bounding Inequalities",
        description="Use nonnegative squares, AM-GM-style bounds, or interval bounds to prove an inequality",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3,
        max_steps=6,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=False,
        allowed_operations=None,
    ),
    "7.6": SubStageConfig(
        stage_id="7.6",
        parent_stage=7,
        name="Parameter Case Splits",
        description="Split by discriminant, zero coefficient, or boundary parameter value",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=False,
        allowed_operations=None,
    ),
    "7.7": SubStageConfig(
        stage_id="7.7",
        parent_stage=7,
        name="Functional Equations",
        description="Solve simple finite functional equations from substitutions and invariants",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=False,
        allowed_operations=None,
    ),
    # -------------------------------------------------------------------------
    # Stage 8: Number Theory Strategy
    # -------------------------------------------------------------------------
    "8.1": SubStageConfig(
        stage_id="8.1",
        parent_stage=8,
        name="Residue Class Cases",
        description="Use a compact residue table or parity split to classify possibilities",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=3,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=True,
        allowed_operations=None,
    ),
    "8.2": SubStageConfig(
        stage_id="8.2",
        parent_stage=8,
        name="Modular Contradiction",
        description="Prove impossibility by reducing an equation modulo a small base",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=3,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=True,
        allowed_operations=None,
    ),
    "8.3": SubStageConfig(
        stage_id="8.3",
        parent_stage=8,
        name="GCD Euclidean Structure",
        description="Use Euclidean reduction or gcd invariants instead of raw gcd computation",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=4,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=True,
        allowed_operations=None,
    ),
    "8.4": SubStageConfig(
        stage_id="8.4",
        parent_stage=8,
        name="Prime Valuations",
        description="Track prime exponents in products, divisibility, and perfect powers",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=3,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=True,
        allowed_operations=None,
    ),
    "8.5": SubStageConfig(
        stage_id="8.5",
        parent_stage=8,
        name="Divisibility Constraints",
        description="Convert divisibility statements into parameter or factor constraints",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=3,
        max_steps=7,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=True,
        allowed_operations=None,
    ),
    "8.6": SubStageConfig(
        stage_id="8.6",
        parent_stage=8,
        name="Diophantine Families",
        description="Find or reject integer solutions using gcd conditions and parameter families",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=3,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=True,
        allowed_operations=None,
    ),
    "8.7": SubStageConfig(
        stage_id="8.7",
        parent_stage=8,
        name="Pythagorean Parametrization",
        description="Use Euclid parameters and parity/gcd constraints for primitive triples",
        vocab_tier=6,
        allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=4,
        max_steps=8,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=150,
        use_dual_format=False,
        min_digits=2,
        max_digits=4,
        integer_only=True,
        allowed_operations=None,
    ),
    # -------------------------------------------------------------------------
    # Stage 9: Euclidean Geometry Foundations
    # -------------------------------------------------------------------------
    "9.1": SubStageConfig(stage_id="9.1", parent_stage=9, name="Triangle Angle Chase",
        description="Triangle sums and exterior-angle facts with boundary angles",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=7, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "9.2": SubStageConfig(stage_id="9.2", parent_stage=9, name="Parallel Angle Chase",
        description="Corresponding and same-side interior angle transfers",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=6, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "9.3": SubStageConfig(stage_id="9.3", parent_stage=9, name="Isosceles Angle Chase",
        description="Equal-side angle constraints and vertex/base angle recovery",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "9.4": SubStageConfig(stage_id="9.4", parent_stage=9, name="Right Triangle Altitude",
        description="Altitude and projection geometric-mean relations",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "9.5": SubStageConfig(stage_id="9.5", parent_stage=9, name="Similar Triangle Ratios",
        description="Corresponding-side scale equations with fractional and boundary ratios",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "9.6": SubStageConfig(stage_id="9.6", parent_stage=9, name="Area Ratios Common Height",
        description="Area ratios from shared altitude and base ratios",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "9.7": SubStageConfig(stage_id="9.7", parent_stage=9, name="Special Right Triangles",
        description="30-60-90 and 45-45-90 side-ratio traces",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=7, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "9.8": SubStageConfig(stage_id="9.8", parent_stage=9, name="Heron Exact Area",
        description="Exact triangle area from side lengths, including integer and surd outputs",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "9.9": SubStageConfig(stage_id="9.9", parent_stage=9, name="Angle Bisector Theorem",
        description="Opposite-side splits from angle-bisector side ratios",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 10: Circle Geometry Strategy
    # -------------------------------------------------------------------------
    "10.1": SubStageConfig(stage_id="10.1", parent_stage=10, name="Inscribed Angles",
        description="Inscribed-angle and intercepted-arc equations",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=7, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.2": SubStageConfig(stage_id="10.2", parent_stage=10, name="Cyclic Quadrilaterals",
        description="Opposite-angle supplementary constraints",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.3": SubStageConfig(stage_id="10.3", parent_stage=10, name="Tangent-Chord Angles",
        description="Tangent-chord angle and intercepted-arc equations",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=7, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.4": SubStageConfig(stage_id="10.4", parent_stage=10, name="Intersecting Chords",
        description="Power equations from intersecting chords",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.5": SubStageConfig(stage_id="10.5", parent_stage=10, name="Secant-Tangent Power",
        description="Tangent-square and secant-product power equations",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.6": SubStageConfig(stage_id="10.6", parent_stage=10, name="Equal Tangents",
        description="Equal tangent lengths from a point",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.7": SubStageConfig(stage_id="10.7", parent_stage=10, name="Equal Powers",
        description="Radical-axis style equal-power equations",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.8": SubStageConfig(stage_id="10.8", parent_stage=10, name="External Secant-Tangent Angles",
        description="Exterior circle angles from far-arc and near-arc differences",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.9": SubStageConfig(stage_id="10.9", parent_stage=10, name="Line-Circle Strategy",
        description="Circle equations and exact line-circle intersections",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.10": SubStageConfig(stage_id="10.10", parent_stage=10, name="Radian-Native Geometry Bridge",
        description="Exact radian conversions, modulo 2π normalization, and radian-native arc, sector, and angular-speed formulas",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=7, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.11": SubStageConfig(stage_id="10.11", parent_stage=10, name="Exact Trig and Radian Triangle Bridge",
        description="Exact unit-circle trig values, inverse trig recovery, radian law-of-sines/cosines traces, and mixed-unit gates",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.12": SubStageConfig(stage_id="10.12", parent_stage=10, name="Trig Function Density",
        description="Exact sin, cos, tan, inverse-trig range gates, identities, periodicity, and degree/radian value bridges",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=2, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "10.13": SubStageConfig(stage_id="10.13", parent_stage=10, name="Trig Geometry Applications",
        description="Radian-native triangle area, chord, arc, sector, slope-angle, angle-between-lines, and trig-ratio geometry traces",
        vocab_tier=6, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=3, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 11: Geometry Synthesis and Coordinate-Vector Bridge
    # -------------------------------------------------------------------------
    "11.1": SubStageConfig(stage_id="11.1", parent_stage=11, name="Ceva Ratios",
        description="Ceva product constraints and missing ratio recovery",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.2": SubStageConfig(stage_id="11.2", parent_stage=11, name="Menelaus Ratios",
        description="Menelaus magnitude product constraints and missing ratio recovery",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.3": SubStageConfig(stage_id="11.3", parent_stage=11, name="Centroid Median Ratios",
        description="Centroid 2:1 median division and inverse recovery",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.4": SubStageConfig(stage_id="11.4", parent_stage=11, name="Coordinate Line Intersections",
        description="Coordinate line equations and exact intersection traces",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.5": SubStageConfig(stage_id="11.5", parent_stage=11, name="Affine Section Ratios",
        description="Internal section formula and coordinate ratio constraints",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.6": SubStageConfig(stage_id="11.6", parent_stage=11, name="Reflections and Rotations",
        description="Coordinate transformation rules for reflections and 90-degree rotations",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=5, max_steps=5, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.7": SubStageConfig(stage_id="11.7", parent_stage=11, name="Shoelace Area",
        description="Coordinate polygon area with explicit shoelace sums",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.8": SubStageConfig(stage_id="11.8", parent_stage=11, name="Ptolemy Cyclic Quadrilaterals",
        description="Cyclic quadrilateral diagonal recovery from Ptolemy's theorem",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=7, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.9": SubStageConfig(stage_id="11.9", parent_stage=11, name="Stewart Median Lengths",
        description="Median length recovery from Stewart's median formula with exact curated cases",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.10": SubStageConfig(stage_id="11.10", parent_stage=11, name="Mass Points",
        description="Mass-points cevian split ratios from side ratios",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.11": SubStageConfig(stage_id="11.11", parent_stage=11, name="Homothety Scale",
        description="Homothety scale factors and image/preimage distance recovery",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.12": SubStageConfig(stage_id="11.12", parent_stage=11, name="Inversion Power",
        description="Inversion distance invariant OP times OP prime equals radius squared",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.13": SubStageConfig(stage_id="11.13", parent_stage=11, name="Angle Bisector Ratios",
        description="Internal angle-bisector side split ratios with exact integer side partitions",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.14": SubStageConfig(stage_id="11.14", parent_stage=11, name="Theorem Recognition",
        description="Recognize geometry theorem keys from high-level configuration signals",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=6, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.15": SubStageConfig(stage_id="11.15", parent_stage=11, name="Auxiliary Construction Discovery",
        description="Choose and verify auxiliary construction witnesses before theorem use",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=6, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.16": SubStageConfig(stage_id="11.16", parent_stage=11, name="Complex Radian Rotation Bridge",
        description="Complex multiplication rotations, roots-of-unity angles, directed modulo 2π normalization, and unit-axis rotation seeds",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=6, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.17": SubStageConfig(stage_id="11.17", parent_stage=11, name="Coordinate and Set Notation Bridge",
        description="Coordinate, vector, interval, set-builder, locus, and polar/cartesian notation gates",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=3, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.18": SubStageConfig(stage_id="11.18", parent_stage=11, name="Complex Plane Notation Bridge",
        description="Complex components, conjugates, modulus, argument gates, unit rotations, polar form, roots of unity, and complex-plane metric traces",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=3, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    "11.19": SubStageConfig(stage_id="11.19", parent_stage=11, name="Vector and Matrix Geometry Bridge",
        description="Vector arithmetic, dot products, projections, determinants, matrix transforms, invertibility gates, parametric lines, and Cauchy-Schwarz seeds",
        vocab_tier=9, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=4, max_steps=6, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=4, integer_only=False, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 12: Algebraic Strategy II
    # -------------------------------------------------------------------------
    "12.1": SubStageConfig(stage_id="12.1", parent_stage=12, name="Hidden Factorization",
        description="Recognize and execute concealed factorization before solving",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "12.2": SubStageConfig(stage_id="12.2", parent_stage=12, name="Substitution Choice",
        description="Choose a substitution from the visible equation shape",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "12.3": SubStageConfig(stage_id="12.3", parent_stage=12, name="Vieta Transforms",
        description="Transform root expressions from sum/product data without solving roots",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "12.4": SubStageConfig(stage_id="12.4", parent_stage=12, name="Symmetric Expressions",
        description="Reduce symmetric expressions to elementary symmetric data",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "12.5": SubStageConfig(stage_id="12.5", parent_stage=12, name="Parameter Cases",
        description="Split parameter equations by boundary coefficient or discriminant cases",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "12.6": SubStageConfig(stage_id="12.6", parent_stage=12, name="Rationalization and Conjugates",
        description="Use conjugates to remove radicals or denominator radicals explicitly",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "12.7": SubStageConfig(stage_id="12.7", parent_stage=12, name="Polynomial Root Constraints",
        description="Use factor theorem and rational-root constraints before evaluating candidates",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "12.8": SubStageConfig(stage_id="12.8", parent_stage=12, name="Identity Construction",
        description="Construct reusable identities from a compact invariant",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 13: Inequalities and Bounding
    # -------------------------------------------------------------------------
    "13.1": SubStageConfig(stage_id="13.1", parent_stage=13, name="AM-GM Direct",
        description="Direct AM-GM bounds with explicit equality cases",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "13.2": SubStageConfig(stage_id="13.2", parent_stage=13, name="Cauchy Engel Form",
        description="Cauchy/Engel lower bounds with denominator-sum checks",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "13.3": SubStageConfig(stage_id="13.3", parent_stage=13, name="Rearrangement and Ordering",
        description="Ordering arguments and extremal pairing by rearrangement",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "13.4": SubStageConfig(stage_id="13.4", parent_stage=13, name="Bounding by Monotonicity",
        description="Use monotonicity to reduce a bound to the correct endpoint",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "13.5": SubStageConfig(stage_id="13.5", parent_stage=13, name="Equality Case Tracking",
        description="Prove a bound and verify equality is attainable",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "13.6": SubStageConfig(stage_id="13.6", parent_stage=13, name="Symmetric Reductions",
        description="Reduce symmetric inequalities to sum/product or normalized variables",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "13.7": SubStageConfig(stage_id="13.7", parent_stage=13, name="Interval Splitting",
        description="Split intervals at a sign or monotonicity boundary before bounding",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "13.8": SubStageConfig(stage_id="13.8", parent_stage=13, name="Prove Min / Prove Max",
        description="Complete extremum traces with bound and equality together",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 14: Functional Equations
    # -------------------------------------------------------------------------
    "14.1": SubStageConfig(stage_id="14.1", parent_stage=14, name="Plug Identity Values",
        description="Use identity substitutions such as zero to reveal constants",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "14.2": SubStageConfig(stage_id="14.2", parent_stage=14, name="Compare Two Substitutions",
        description="Compare shifted substitutions to telescope a value",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "14.3": SubStageConfig(stage_id="14.3", parent_stage=14, name="Injective and Surjective Recognition",
        description="Use injectivity or range facts to collapse function equations",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "14.4": SubStageConfig(stage_id="14.4", parent_stage=14, name="Parity, Additivity, Multiplicativity",
        description="Extract additive or parity-style global properties",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "14.5": SubStageConfig(stage_id="14.5", parent_stage=14, name="Constrained Cauchy Domains",
        description="Solve Cauchy-style equations on constrained integer domains",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "14.6": SubStageConfig(stage_id="14.6", parent_stage=14, name="Finite-Domain Function Tables",
        description="Use finite tables and iteration to evaluate function powers",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "14.7": SubStageConfig(stage_id="14.7", parent_stage=14, name="Branch Constraints",
        description="Use branch conditions and boundary matching to constrain parameters",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "14.8": SubStageConfig(stage_id="14.8", parent_stage=14, name="Prove Uniqueness",
        description="Use enough constraints to prove a proposed function is unique",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 15: Combinatorics Strategy
    # -------------------------------------------------------------------------
    "15.1": SubStageConfig(stage_id="15.1", parent_stage=15, name="Complement Counting",
        description="Count the complement when the forbidden set is easier",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "15.2": SubStageConfig(stage_id="15.2", parent_stage=15, name="Double Counting",
        description="Count incidences in two ways before solving for the target",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "15.3": SubStageConfig(stage_id="15.3", parent_stage=15, name="Bijections",
        description="Map the desired objects to an easier set with equal size",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "15.4": SubStageConfig(stage_id="15.4", parent_stage=15, name="Recurrence State Selection",
        description="Define the state before deriving the recurrence and initial values",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "15.5": SubStageConfig(stage_id="15.5", parent_stage=15, name="Invariants",
        description="Use a preserved parity or residue invariant to accept or reject reachability",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "15.6": SubStageConfig(stage_id="15.6", parent_stage=15, name="Extremal Principle",
        description="Select an extremal box/object to force a bound",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "15.7": SubStageConfig(stage_id="15.7", parent_stage=15, name="Pigeonhole",
        description="Convert item/box pressure into a ceiling lower bound",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "15.8": SubStageConfig(stage_id="15.8", parent_stage=15, name="Graph Interpretation",
        description="Translate pair-counting or schedule questions into graph edges",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "15.9": SubStageConfig(stage_id="15.9", parent_stage=15, name="Inclusion-Exclusion Overcount Audit",
        description="Use inclusion-exclusion with explicit pairwise and triple-overcount checks",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 16: Advanced Number Theory Strategy
    # -------------------------------------------------------------------------
    "16.1": SubStageConfig(stage_id="16.1", parent_stage=16, name="Modular Obstruction",
        description="Choose a modulus because its residue classes make the obstruction visible",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=7, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "16.2": SubStageConfig(stage_id="16.2", parent_stage=16, name="Valuation Lifting",
        description="Use p-adic valuation lifting when a power difference has a repeated divisibility source",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "16.3": SubStageConfig(stage_id="16.3", parent_stage=16, name="Order Modulo n",
        description="Find a multiplicative order by tracking the cycle until the first return to 1",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "16.4": SubStageConfig(stage_id="16.4", parent_stage=16, name="Infinite Descent",
        description="Expose a smaller positive solution to contradict minimality",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "16.5": SubStageConfig(stage_id="16.5", parent_stage=16, name="Vieta Jumping",
        description="Use the second root of a monic integer quadratic as the jump target",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "16.6": SubStageConfig(stage_id="16.6", parent_stage=16, name="GCD Normalization",
        description="Divide a Diophantine equation by the coefficient gcd or reject by divisibility",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "16.7": SubStageConfig(stage_id="16.7", parent_stage=16, name="CRT Construction",
        description="Construct one residue modulo the product and verify every congruence",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "16.8": SubStageConfig(stage_id="16.8", parent_stage=16, name="Bounding Integer Solutions",
        description="Bound one variable before enumerating divisibility candidates",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=7, max_steps=7, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=175,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 17: Mixed Strategy Recognition
    # -------------------------------------------------------------------------
    "17.1": SubStageConfig(stage_id="17.1", parent_stage=17, name="Algebra vs Inequality",
        description="Choose between exact algebraic solving and a bounding/inequality first move",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "17.2": SubStageConfig(stage_id="17.2", parent_stage=17, name="Geometry vs Algebraization",
        description="Choose between a synthetic geometry move and coordinate/algebraic representation",
        vocab_tier=10, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "17.3": SubStageConfig(stage_id="17.3", parent_stage=17, name="Counting vs Recurrence",
        description="Choose direct counting or recurrence based on object independence",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "17.4": SubStageConfig(stage_id="17.4", parent_stage=17, name="Number Theory vs Bounding",
        description="Choose residue/divisibility structure or finite bounding first",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "17.5": SubStageConfig(stage_id="17.5", parent_stage=17, name="Invariant Recognition",
        description="Recognize preserved parity, residue, or coloring before attempting search",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "17.6": SubStageConfig(stage_id="17.6", parent_stage=17, name="Substitution Recognition",
        description="Recognize when a repeated expression should become the main variable",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "17.7": SubStageConfig(stage_id="17.7", parent_stage=17, name="Theorem Recognition Mixed Review",
        description="Recognize the theorem family from cues while rejecting nearby distractors",
        vocab_tier=10, allowed_domains=frozenset({Domain.GEOMETRY, Domain.ALGEBRA, Domain.NUMBER_THEORY, Domain.COMBINATORICS}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 18: Formalization Bridge
    # -------------------------------------------------------------------------
    "18.1": SubStageConfig(stage_id="18.1", parent_stage=18, name="Claim Extraction",
        description="Extract named claims from an informal problem without proving them yet",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "18.2": SubStageConfig(stage_id="18.2", parent_stage=18, name="Lemma Dependency Graph",
        description="Name lemmas and declare dependency edges before proof assembly",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "18.3": SubStageConfig(stage_id="18.3", parent_stage=18, name="Givens / Goal Normalization",
        description="Normalize domains, variables, and target form before proof search",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "18.4": SubStageConfig(stage_id="18.4", parent_stage=18, name="Algebra Leaf Verification",
        description="Mark a local algebraic identity as a checker-owned proof leaf",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "18.5": SubStageConfig(stage_id="18.5", parent_stage=18, name="Geometry Leaf Verification",
        description="Mark a local geometry computation as a geometry-validator proof leaf",
        vocab_tier=10, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "18.6": SubStageConfig(stage_id="18.6", parent_stage=18, name="Contradiction Skeletons",
        description="Structure assumption, derived contradiction, and discharged goal",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "18.7": SubStageConfig(stage_id="18.7", parent_stage=18, name="Case-Proof Skeletons",
        description="Declare case coverage, disjointness, and per-case proof leaves",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "18.8": SubStageConfig(stage_id="18.8", parent_stage=18, name="Final Proof Assembly",
        description="Assemble verified leaves and dependencies into a final proof trace",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8, max_steps=8, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=160,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    # -------------------------------------------------------------------------
    # Stage 19: AIME / Olympiad Mixed Assembly
    # -------------------------------------------------------------------------
    "19.1": SubStageConfig(stage_id="19.1", parent_stage=19, name="AIME Algebra",
        description="Assemble a numeric-answer algebra solution from factorization or substitution leaves",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=9, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "19.2": SubStageConfig(stage_id="19.2", parent_stage=19, name="AIME Number Theory",
        description="Assemble a numeric-answer number-theory solution from modular and CRT leaves",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=9, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "19.3": SubStageConfig(stage_id="19.3", parent_stage=19, name="AIME Geometry",
        description="Assemble a numeric-answer geometry solution from coordinate or metric leaves",
        vocab_tier=10, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=9, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "19.4": SubStageConfig(stage_id="19.4", parent_stage=19, name="AIME Combinatorics",
        description="Assemble a numeric-answer counting solution from representation and audit leaves",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=9, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "19.5": SubStageConfig(stage_id="19.5", parent_stage=19, name="Mixed Two-Domain Problems",
        description="Assemble a solution that explicitly hands off from one domain move to another",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=10, max_steps=10, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "19.6": SubStageConfig(stage_id="19.6", parent_stage=19, name="Proof-Style Olympiad Algebra",
        description="Assemble an algebra proof from claims, lemmas, and verified leaves",
        vocab_tier=10, allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=9, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
    "19.7": SubStageConfig(stage_id="19.7", parent_stage=19, name="Proof-Style Olympiad Number Theory",
        description="Assemble a number-theory proof from contradiction and residue leaves",
        vocab_tier=10, allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=9, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "19.8": SubStageConfig(stage_id="19.8", parent_stage=19, name="Proof-Style Olympiad Combinatorics",
        description="Assemble a combinatorics proof from invariant or extremal leaves",
        vocab_tier=10, allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=9, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=True, allowed_operations=None),
    "19.9": SubStageConfig(stage_id="19.9", parent_stage=19, name="Proof-Style Olympiad Geometry",
        description="Assemble a geometry proof from theorem recognition and metric leaves",
        vocab_tier=10, allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=9, max_steps=9, word_problems=False, word_problem_ratio=0.0,
        mastery_threshold=0.96, min_problems_for_advancement=150,
        use_dual_format=False, min_digits=2, max_digits=None, integer_only=False, allowed_operations=None),
}



# =============================================================================
# Olympiad coverage expansion metadata (Stages 12-24)
# =============================================================================

STAGE_CONFIGS.update({
    20: StageConfig(
        stage_num=20,
        name="Combinatorics Strategy II",
        description="Rook polynomials, Burnside/Polya-lite, graph coloring, matchings, trees, Ramsey/Turan seeds, generating functions, partitions, Catalan/reflection, probabilistic method, invariants, bijections, and multi-lemma combinatorics assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=7,
        max_steps=14,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    21: StageConfig(
        stage_num=21,
        name="Geometry Synthesis II",
        description="Directed angles, predicate-first cyclic/tangent/parallel use, auxiliary constructions, spiral similarity, Miquel, Simson, orthocenter/nine-point, incenter/excenter, inversion, homothety, barycentric/mass, complex geometry, and geometry proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8,
        max_steps=12,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    22: StageConfig(
        stage_num=22,
        name="Inequality and Functional Equation Proofs",
        description="Legality-heavy inequality and functional-equation proof leaves: homogenization, normalization, Jensen/tangent ledgers, SOS, equality audits, FE existence/uniqueness, domain-specific FE, composition/orbit, parameter cases, distractor rejection, and multi-branch assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=9,
        max_steps=14,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    23: StageConfig(
        stage_num=23,
        name="Number Theory Theorem Families",
        description="Euler/Fermat/Wilson selection, non-coprime congruences, CRT compatibility graphs, multiplicative functions, quadratic residues, LTE/p-adic proofs, descent, Vieta jumping, Pell/recurrence, sum-of-two-squares obstructions, exponential Diophantine assembly, and NT proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.NUMBER_THEORY}),
        min_steps=8,
        max_steps=16,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=True,
    ),
    24: StageConfig(
        stage_num=24,
        name="ATOMS (Formal Proof-State Atoms)",
        description="The grammar every later proof reuses: given/goal normalize and closure, claim extraction, dependency edges, forward fact chains, conjunction split/goal stacks, exhaustive disjunction cases, quantifier intro/elim, existential witnesses, assumption/discharge with contradiction typing, definition unfold/fold, lemma+precondition discharge, precondition repair, suffices/backward reduction, micro-proof assembly with QED audit, and Lean-normal statement forms",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=8,
        max_steps=16,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    25: StageConfig(
        stage_num=25,
        name="REFUTE (Contradiction / Refutation)",
        description="Proof-of-negation and classical reductio ad absurdum with typed contradiction discharge, ex falso, quantifier negation normal form, universal refutation by witness, incompatible congruences, parity and residue-impossibility contradictions, pigeonhole, minimal counterexample and extremal contradiction, coprime descent contradiction, Euclid's infinitude-of-primes witness, and mixed multi-hypothesis refutation assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.NUMBER_THEORY, Domain.COMPETITION}),
        min_steps=8,
        max_steps=16,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=True,
    ),
    26: StageConfig(
        stage_num=26,
        name="DESCENT (Descent / Infinite Processes)",
        description="Well-ordering and least element, weak/strong/structural induction skeletons, monovariant termination, invariant impossibility, extremal principle, minimal counterexample construction, infinite descent with explicit well-foundedness obligations, worked Fermat descent, Vieta jumping (root flip and extremal minimality), and composite descent plus invariant capstone assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.NUMBER_THEORY, Domain.COMPETITION}),
        min_steps=8,
        max_steps=16,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=True,
    ),
    27: StageConfig(
        stage_num=27,
        name="GEO (Geometry Predicates)",
        description="Synthetic predicate vocabulary with nondegeneracy preconditions: object declaration ledgers, incidence, parallel/perpendicular, directed-angle arithmetic and concyclicity criteria, inscribed/central/tangent-chord angles, cyclic quadrilaterals with Ptolemy, power of a point, Stewart/median identities, signed Ceva/Menelaus, spiral similarity/homothety, inversion/radical axis, harmonic cross-ratio, tangency, and full-configuration nondegeneracy audit assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=8,
        max_steps=16,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    28: StageConfig(
        stage_num=28,
        name="IMO-Style Multi-Lemma Proof Assembly",
        description="Cross-domain proof planning with typed variables, lemma dependency graphs, validator-aware leaves, case coverage, construction witnesses, theorem-distractor rejection, proof repair, formalization-ready states, and IMO-lite full traces",
        vocab_tier=10,
        allowed_domains=frozenset({
            Domain.ALGEBRA,
            Domain.NUMBER_THEORY,
            Domain.COMBINATORICS,
            Domain.GEOMETRY,
            Domain.COMPETITION,
        }),
        min_steps=10,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.45,
        mastery_threshold=0.95,
        min_problems_for_advancement=600,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    29: StageConfig(
        stage_num=29,
        name="Lean/Z3 Bridge",
        description="Offline formal artifact bridge for Z3 leaves, Lean references, provenance manifests, rejection cases, and C4 proof assembly without training-time solver calls",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=10,
        max_steps=16,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    30: StageConfig(
        stage_num=30,
        name="IMO-Lite Certified Proofs",
        description="Compact IMO-lite proof assemblies whose leaves resolve to exact solver, external oracle, or formal artifact certificates",
        vocab_tier=10,
        allowed_domains=frozenset({
            Domain.ALGEBRA,
            Domain.NUMBER_THEORY,
            Domain.COMBINATORICS,
            Domain.GEOMETRY,
            Domain.COMPETITION,
        }),
        min_steps=10,
        max_steps=24,
        word_problems=True,
        word_problem_ratio=0.45,
        mastery_threshold=0.96,
        min_problems_for_advancement=600,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    31: StageConfig(
        stage_num=31,
        name="Probability and Statistics",
        description="Finite probability, conditional probability, Bayes, expectation, variance, distributions, descriptive statistics, confidence arithmetic, and hypothesis-test decisions with exact validators",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS, Domain.COMPETITION}),
        min_steps=6,
        max_steps=14,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    32: StageConfig(
        stage_num=32,
        name="Linear Algebra I",
        description="Exact vector and matrix arithmetic, row reduction, determinants, inverses, rank/nullity, linear systems, transformations, and span membership",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=6,
        max_steps=14,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    33: StageConfig(
        stage_num=33,
        name="Linear Algebra II",
        description="Linear independence, basis and dimension, change of basis, eigenvalues, eigenvectors, diagonalization, orthogonality, projections, least squares, and quadratic forms",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=7,
        max_steps=16,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    34: StageConfig(
        stage_num=34,
        name="Boolean Algebra and Logic",
        description="Truth tables, De Morgan transformations, implication variants, CNF/DNF, SAT/UNSAT, finite quantifiers, and circuit equivalence with brute truth-table or Z3-backed checks",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS, Domain.COMPETITION}),
        min_steps=6,
        max_steps=14,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.95,
        min_problems_for_advancement=400,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    35: StageConfig(
        stage_num=35,
        name="Sets, Relations, and Discrete Structures",
        description="Finite sets, relations, functions, injections/surjections, equivalence relations, partial orders, closures, graph basics, and finite automata-lite",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS, Domain.COMPETITION}),
        min_steps=6,
        max_steps=14,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    36: StageConfig(
        stage_num=36,
        name="Calculus and Analysis Foundations",
        description="Difference quotients, limits by simplification, derivatives, tangent lines, monotonicity, optimization, integrals, series, and epsilon-style linear inequality atoms",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=7,
        max_steps=16,
        word_problems=True,
        word_problem_ratio=0.30,
        mastery_threshold=0.95,
        min_problems_for_advancement=500,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    37: StageConfig(
        stage_num=37,
        name="Information Theory and ML Math Bridge",
        description="Softmax, cross entropy, entropy, KL divergence, covariance, standardization, linear regression, loss gradients, regularization, and classification metrics",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMBINATORICS, Domain.COMPETITION}),
        min_steps=6,
        max_steps=15,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    38: StageConfig(
        stage_num=38,
        name="Group Theory I",
        description="Finite operation tables, group axioms, cyclic groups, element order, subgroups, cosets, Lagrange checks, permutation groups, homomorphisms, kernels, normality, quotient groups, and group actions",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=7,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.95,
        min_problems_for_advancement=500,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    39: StageConfig(
        stage_num=39,
        name="Rings, Fields, and Modular Algebra",
        description="Finite ring tables, Z/nZ arithmetic, units, zero divisors, field/domain tests, ideals, quotient rings, polynomial arithmetic over finite fields, irreducibility, and finite field quotient arithmetic",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.NUMBER_THEORY, Domain.COMPETITION}),
        min_steps=7,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.95,
        min_problems_for_advancement=500,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    40: StageConfig(
        stage_num=40,
        name="Abstract Algebra Proof Assembly",
        description="Finite-model-backed proof assembly for subgroup criteria, cyclic structure, kernels, images, finite isomorphism, group actions, ring homomorphisms, quotient rings, direct products, and proof repair",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=10,
        max_steps=24,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.96,
        min_problems_for_advancement=600,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    41: StageConfig(
        stage_num=41,
        name="Combinatorial Modeling",
        description="Bijections, encodings, involutions, lattice objects, Catalan models, and object-family proof atoms with finite validators",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS, Domain.COMPETITION}),
        min_steps=7,
        max_steps=16,
        word_problems=True,
        word_problem_ratio=0.30,
        mastery_threshold=0.95,
        min_problems_for_advancement=500,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    42: StageConfig(
        stage_num=42,
        name="Combinatorial Counting Proofs",
        description="Double counting, extremal counting, graph constraints, pigeonhole variants, coloring obstructions, and expectation witnesses",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS, Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=550,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    43: StageConfig(
        stage_num=43,
        name="Generating Functions and Orbits",
        description="Coefficient extraction, recurrence extraction, Catalan families, Burnside orbit counts, partition products, and combinatorics assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS, Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=550,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    44: StageConfig(
        stage_num=44,
        name="Inequality Method Selection",
        description="Normalization, theorem legality, Cauchy/AM-GM/Jensen selection, denominator gates, and SOS residual checks",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.30,
        mastery_threshold=0.96,
        min_problems_for_advancement=550,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    45: StageConfig(
        stage_num=45,
        name="Inequality Equality and Smoothing",
        description="Equality ledgers, uvw/pqr reductions, smoothing moves, endpoint attainability, rearrangement, and inequality proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=8,
        max_steps=20,
        word_problems=True,
        word_problem_ratio=0.30,
        mastery_threshold=0.96,
        min_problems_for_advancement=600,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    46: StageConfig(
        stage_num=46,
        name="Functional Equation Dependency Graphs",
        description="Substitution graphs, fixed points, injective/surjective bootstraps, preimage legality, idempotence, and dependency assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.30,
        mastery_threshold=0.96,
        min_problems_for_advancement=550,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    47: StageConfig(
        stage_num=47,
        name="Functional Equation Classification",
        description="Finite additive/multiplicative classification, periodicity, contradiction paths, parameter cases, and table rejection validators",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=8,
        max_steps=20,
        word_problems=True,
        word_problem_ratio=0.30,
        mastery_threshold=0.96,
        min_problems_for_advancement=600,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    48: StageConfig(
        stage_num=48,
        name="Geometry Auxiliary Construction",
        description="Cyclic/tangent/parallel precondition repair, angle chase insertions, midpoint and centroid constructions, and multi-lemma synthetic geometry",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.GEOMETRY, Domain.COMPETITION}),
        min_steps=8,
        max_steps=20,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.96,
        min_problems_for_advancement=600,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    49: StageConfig(
        stage_num=49,
        name="Geometry Coordinate and Transform Synthesis",
        description="Complex rotations, inversion, barycentric and mass-point ledgers, roots of unity, similarity, and transform proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.GEOMETRY, Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=8,
        max_steps=20,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.96,
        min_problems_for_advancement=600,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    50: StageConfig(
        stage_num=50,
        name="Number Theory Theorem Selection",
        description="Valuations, orders, Fermat/Euler/Wilson gates, modulus selection, quadratic residue tables, and divisor-function ledgers",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.NUMBER_THEORY, Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.30,
        mastery_threshold=0.96,
        min_problems_for_advancement=550,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    51: StageConfig(
        stage_num=51,
        name="Number Theory Proof Assembly",
        description="Non-coprime CRT, descent, Vieta jumping, multiplicative functions, Pell recurrences, and multi-lemma number-theory assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.NUMBER_THEORY, Domain.COMPETITION}),
        min_steps=9,
        max_steps=22,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.96,
        min_problems_for_advancement=650,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    52: StageConfig(
        stage_num=52,
        name="Real Analysis Proof Calculus",
        description="Sequence limits, monotone bounded convergence, epsilon witnesses, continuity, supremum/infimum, and series tests",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.30,
        mastery_threshold=0.95,
        min_problems_for_advancement=500,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    53: StageConfig(
        stage_num=53,
        name="Probability and Statistics II",
        description="Bayes odds, independence/disjointness, variance/covariance, distributions, interval mechanics, and CLT-style standardization",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS, Domain.COMPETITION}),
        min_steps=7,
        max_steps=16,
        word_problems=True,
        word_problem_ratio=0.35,
        mastery_threshold=0.95,
        min_problems_for_advancement=500,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    54: StageConfig(
        stage_num=54,
        name="Linear Algebra Proofs",
        description="Rank-nullity, diagonalization gates, projections, definiteness, change of basis, and light matrix factorization proof atoms",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=7,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.95,
        min_problems_for_advancement=500,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    55: StageConfig(
        stage_num=55,
        name="Discrete Algorithms and Invariants",
        description="Recurrence induction, BFS/DFS invariants, topological ordering, shortest paths, dynamic programming, and automata construction",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS, Domain.COMPETITION}),
        min_steps=7,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.30,
        mastery_threshold=0.95,
        min_problems_for_advancement=500,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    56: StageConfig(
        stage_num=56,
        name="Abstract Algebra II",
        description="Orbit-stabilizer, Sylow-lite divisibility, quotient/product groups, ideals and quotient rings, toy field extensions, and irreducibility checks",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.NUMBER_THEORY, Domain.COMPETITION}),
        min_steps=8,
        max_steps=20,
        word_problems=True,
        word_problem_ratio=0.30,
        mastery_threshold=0.95,
        min_problems_for_advancement=550,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    57: StageConfig(
        stage_num=57,
        name="Formal Proof Atom Bootcamp",
        description="Statement decomposition, rewrite chains, induction and case-split skeletons, theorem precondition matching, counterexample rejection, and Lean-friendly normalized variants",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION, Domain.ALGEBRA, Domain.NUMBER_THEORY, Domain.COMBINATORICS, Domain.GEOMETRY}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=500,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    58: StageConfig(
        stage_num=58,
        name="Verified Geometry Synthesis",
        description="Exact coordinate predicates, circle and angle preconditions, similarity/power leaves, auxiliary constructions, and verified geometry assemblies",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.GEOMETRY, Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=550,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    59: StageConfig(
        stage_num=59,
        name="Verified Inequalities and Extremal Algebra",
        description="Domain and sign legality, equality case certification, normalization, finite extremal search, and inequality proof assemblies",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=550,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    60: StageConfig(
        stage_num=60,
        name="Verified Functional Equations and Algebraic Laws",
        description="Domain/codomain legality, substitution dependency graphs, finite-domain tables, candidate rejection, and parameter branch proofs",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA, Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=550,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    61: StageConfig(
        stage_num=61,
        name="Verified Combinatorics and Discrete Structures",
        description="Derangements, graph feasibility, coloring partitions, Burnside/orbit counts, Catalan starters, and exact combinatorics assemblies",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS, Domain.NUMBER_THEORY, Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=550,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    62: StageConfig(
        stage_num=62,
        name="Mixed Verified Proof Assembly",
        description="Cross-domain verified leaf assembly with algebra, inequality, number theory, geometry, combinatorics, and formal artifact handoffs",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION, Domain.ALGEBRA, Domain.NUMBER_THEORY, Domain.COMBINATORICS, Domain.GEOMETRY}),
        min_steps=10,
        max_steps=22,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=600,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    63: StageConfig(
        stage_num=63,
        name="Radian-Native Geometry Bridge",
        description="Exact radian conversion, coterminal angles, arc length, sector area, unit-circle coordinates, reference angles, and angular velocity",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=3,
        max_steps=5,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=250,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    64: StageConfig(
        stage_num=64,
        name="Non-Euclidean and Surface Geometry Bridge",
        description="Projective, affine, inversive, spherical, hyperbolic, Lorentz/Klein, and sphere/cone surface geometry with exact symbolic traces",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.GEOMETRY}),
        min_steps=3,
        max_steps=8,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    65: StageConfig(
        stage_num=65,
        name="Optimization Foundations",
        description="Objective/domain gates, finite candidates, quadratic vertices, boundary checks, monotonicity, and exact optimization assemblies",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4,
        max_steps=9,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=320,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    66: StageConfig(
        stage_num=66,
        name="Convex Optimization",
        description="Convex set gates, convex function predicates, first-order optimality, subgradients, projections, and convex assemblies",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=3,
        max_steps=8,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=320,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    67: StageConfig(
        stage_num=67,
        name="Constrained Optimization and Duality",
        description="Lagrange multipliers, KKT gates, LP vertices, weak dual bounds, strong-duality certificates, and constrained assemblies",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=5,
        max_steps=10,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=360,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    68: StageConfig(
        stage_num=68,
        name="Discrete and Combinatorial Optimization",
        description="Greedy gates, shortest paths, spanning trees, matching, integer programming, and finite optimization assemblies",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=4,
        max_steps=10,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=360,
        use_dual_format=False,
        max_digits=None,
        integer_only=True,
    ),
    69: StageConfig(
        stage_num=69,
        name="Numerical Optimization and ML Loss Geometry",
        description="Gradient descent, Newton updates, conditioning, least squares, cross entropy, regularization, and ML optimization assemblies",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=4,
        max_steps=9,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=360,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    70: StageConfig(
        stage_num=70,
        name="Dynamic and Sequential Optimization",
        description="Bellman recurrences, tiny MDP policy evaluation/improvement, dynamic programming, minimax, and sequential optimization assemblies",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS, Domain.ALGEBRA}),
        min_steps=4,
        max_steps=8,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=360,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
})

# =============================================================================
# Stages 71-84: Breadth Tail (colon-DSL verified_goal leaves; skeleton only)
# =============================================================================
# Source: .agents/notes/archived/ai-notes/07-10-2026/Stage-71-84-Breadth-Plan/PLAN.md (SS2/SS4.5).
# Domain.CALCULUS / Domain.ML_MATH / Domain.PROBABILITY do not exist on the
# 9-member Domain enum (core/types.py) despite being named in the plan's SS4.5
# table (which flagged itself "verify enum members at build time"); those
# substages map to Domain.COMPETITION here, mirroring the plan's own fallback
# rule for domain-less content (e.g. topology/analysis). ALGEBRA/COMBINATORICS
# targets from the plan are used verbatim since those members do exist.
STAGE_CONFIGS.update({
    71: StageConfig(
        stage_num=71,
        name="Real Analysis I: Sequences and Limits",
        description="Monotonicity/boundedness witnesses, explicit-N and squeeze/Cauchy witnesses, subsequential limits, series convergence gates, alternating error bounds, power series radius, and sequence/series proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=350,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    72: StageConfig(
        stage_num=72,
        name="Real Analysis II: Functions and Topology-lite",
        description="Epsilon-delta witnesses, continuity classification, sup/inf attainment, interval compactness, IVT/EVT gates, uniform continuity, Riemann sums, and analysis proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=350,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    73: StageConfig(
        stage_num=73,
        name="Complex Methods I",
        description="Gaussian-rational arithmetic, polar/De Moivre powers, roots of unity, plane transformations, circle/line membership, conjugate root pairs, Mobius evaluation, and complex geometry proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    74: StageConfig(
        stage_num=74,
        name="Discrete Math and Algorithms I",
        description="Induction on affine recurrences, BFS/DFS reachability, topological order, shortest-path relaxation, MST cut/cycle gates, DP tables, characteristic roots, big-O witnesses, and algorithmic invariant assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=350,
        use_dual_format=False,
        max_digits=None,
        integer_only=True,
    ),
    75: StageConfig(
        stage_num=75,
        name="Automata, Languages, and Boolean Structure",
        description="DFA/NFA simulation, regex-lite acceptance, grammar derivations, Boolean circuit evaluation, CNF/SAT model checking and UNSAT enumeration, resolution atoms, and automata/logic proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMBINATORICS}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=True,
    ),
    76: StageConfig(
        stage_num=76,
        name="Differential Equations and Dynamical Systems Lite",
        description="Closed-form separable and integrating-factor ODE families, recurrence fixed points, stability sign/eigenvalue gates, phase lines, matrix recurrences, logistic closed forms, and dynamical proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    77: StageConfig(
        stage_num=77,
        name="Numerical and Approximation Methods",
        description="Rounding and error propagation, bisection/Newton root witnesses, trapezoid/midpoint quadrature, finite differences, condition number gates, and numerical approximation proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    78: StageConfig(
        stage_num=78,
        name="Information Theory and Statistical Learning Theory Lite",
        description="Dyadic entropy/cross-entropy/KL/JS gates, mutual information tables, maximum likelihood, bias-variance decomposition, regularized risk, calibration/Brier scoring, VC-dimension shatter enumeration, and information/learning proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=320,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    79: StageConfig(
        stage_num=79,
        name="Mathematical Modeling and Dimensional Reasoning",
        description="Dimensional consistency and unit products, scale/power-law relations, nondimensionalization, conservation and equilibrium balances, parameter sensitivity, model selection, and modeling proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    80: StageConfig(
        stage_num=80,
        name="Measure/Integration and Probability Bridge Lite",
        description="Finite measure additivity, simple-function integrals, expectation-as-integral bridge, CDF/survival functions, density normalization, affine change of variable, total expectation, and measure/probability proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    81: StageConfig(
        stage_num=81,
        name="Topology and Geometry of Spaces Lite",
        description="Finite metric-space axioms, open/closed balls, connectedness and compactness toys, preimage continuity gates, graph path-connectedness, homeomorphism-lite invariants, and topology proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    82: StageConfig(
        stage_num=82,
        name="Category and Structure-Preserving Maps Lite",
        description="Objects/morphisms, identity/composition laws, commutative diagrams, products/coproducts, functor-lite preservation, naturality squares, universal-property quotient factoring, and structure-preserving proof assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.ALGEBRA}),
        min_steps=8,
        max_steps=18,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=300,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    83: StageConfig(
        stage_num=83,
        name="Cross-Domain Synthesis II",
        description="Cross-domain verified-leaf assemblies spanning probability+linear algebra, optimization+linear algebra, algebra+number theory, analysis+optimization, discrete+algebra, complex+geometry, statistics+optimization, and three-domain synthesis",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=10,
        max_steps=22,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=400,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
    84: StageConfig(
        stage_num=84,
        name="Broad Proof and Verification Capstone",
        description="Typed decomposition, hypothesis-ledger binding, equality-chain and induction certificates, exhaustive-residue contradiction/counterexample proofs, constructive witnesses, proof repair, formal-artifact consumption, and mixed proof-graph/broad capstone assembly",
        vocab_tier=10,
        allowed_domains=frozenset({Domain.COMPETITION}),
        min_steps=8,
        max_steps=22,
        word_problems=True,
        word_problem_ratio=0.25,
        mastery_threshold=0.96,
        min_problems_for_advancement=450,
        use_dual_format=False,
        max_digits=None,
        integer_only=False,
    ),
})


def _add_olympiad_substage(
    stage_id: str,
    name: str,
    description: str,
    domain: Domain,
    *,
    min_steps: int = 8,
    max_steps: int = 12,
    integer_only: bool = False,
    min_problems: int = 150,
) -> None:
    SUBSTAGE_CONFIGS[stage_id] = SubStageConfig(
        stage_id=stage_id,
        parent_stage=int(stage_id.split(".", 1)[0]),
        name=name,
        description=description,
        vocab_tier=10,
        allowed_domains=frozenset({domain}),
        min_steps=min_steps,
        max_steps=max_steps,
        word_problems=False,
        word_problem_ratio=0.0,
        mastery_threshold=0.96,
        min_problems_for_advancement=min_problems,
        use_dual_format=False,
        min_digits=2,
        max_digits=None,
        integer_only=integer_only,
        allowed_operations=None,
    )


for _stage_id, _name, _desc in (
    ("12.9", "Coefficient Comparison", "Expand and equate coefficient ledgers, including zero/missing/leading-term edge cases"),
    ("12.10", "Polynomial Division / Remainder Chains", "Use factor and remainder theorem chains with repeated-root and zero-remainder checks"),
    ("12.11", "Root Taxonomy and Degeneracy", "Branch on leading coefficient and discriminant before root claims"),
    ("12.12", "Complex Root Structure", "Use conjugate-pair, root-of-unity, and modulus structure with real-coefficient preconditions"),
    ("12.13", "Recurrence Algebra", "Solve controlled recurrence and telescoping algebra leaves with initial-value checks"),
    ("12.14", "Parameter Loci", "Find parameter values while rejecting invalid denominator or repeated-root branches"),
    ("12.15", "Algebraic Invariants", "Track preserved residues or expressions under algebraic transformations"),
    ("12.16", "Multi-Lemma Algebra Chain", "Assemble two algebra leaves such as substitution plus Vieta or factorization plus parameter split"),
    ("13.9", "Weighted AM-GM", "Apply weighted AM-GM only after nonnegative or positive domain checks"),
    ("13.10", "Holder / Generalized Cauchy", "Use Holder or generalized Cauchy with denominator/equality ledgers"),
    ("13.11", "Jensen / Tangent Line Bounds", "Check interval membership and tangent contact before convex/concave bounds"),
    ("13.12", "Schur and uvw-lite", "Normalize symmetric three-variable inequalities and record equality candidates"),
    ("13.13", "SOS Decomposition", "Rewrite targets as checked sums of squares with expansion equivalence"),
    ("13.14", "Homogenization", "Normalize scale while preserving inequality legality and excluding zero-scale branches"),
    ("13.15", "Boundary and Equality Audit", "Decide whether bounds are attained, approached, or excluded"),
    ("13.16", "Inequality Family Recognition", "Choose AM-GM/Cauchy/Jensen/SOS/endpoint families while rejecting invalid distractors"),
    ("14.9", "Substitution Dependency Graph", "Track P(a,b) nodes and dependencies across compared substitutions"),
    ("14.10", "Surjective Preimage Picking", "Choose preimages only after range or surjectivity facts are proved"),
    ("14.11", "Constant / Zero / Identity Degeneracy", "Check constant, zero, identity, and oddness-at-zero solution branches"),
    ("14.12", "Composition and Iteration", "Use f(f(x)), fixed-point, idempotent, and finite-orbit ledgers"),
    ("14.13", "Domain-Specific FE", "Separate N, Z, Q, R, R+, and finite-domain legality for transforms"),
    ("14.14", "Existence plus Uniqueness", "Generate a candidate, verify it, and prove uniqueness"),
    ("14.15", "Multi-Branch FE Parameters", "Classify parameterized equations with exhaustive branch coverage"),
    ("14.16", "FE Recognition with Distractors", "Select plug-zero, compared substitutions, surjectivity, induction, or finite-table first moves"),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.ALGEBRA)

for _stage_id, _name, _desc in (
    ("15.10", "Restricted Permutations", "Count fixed/forbidden/circular arrangement restrictions with small brute-force audits"),
    ("15.11", "Derangements", "Use inclusion-exclusion and recurrence views of fixed-point-free permutations"),
    ("15.12", "Stars and Bars with Bounds", "Count weak compositions and bounded variants through complement or inclusion-exclusion"),
    ("15.13", "Catalan Recognition", "Recognize Catalan states before formula use"),
    ("15.14", "Generating Functions Basic", "Extract coefficients from controlled product decompositions"),
    ("15.15", "Probability / Expectation", "Use average-value arguments as existence witnesses"),
    ("15.16", "Graph Degree Feasibility", "Check simple-graph degree bounds and handshaking parity"),
    ("15.17", "Trees and Degree Facts", "Use tree edge counts and degree-sum facts with construction witnesses"),
    ("15.18", "Extremal Construction Witness", "Pair upper bounds with explicit constructions"),
    ("20.1", "Rook Polynomials and Board IE", "Use forbidden-position boards, rook placements, and inclusion-exclusion coefficients"),
    ("20.2", "Burnside Fixed-Point Counting", "Average fixed points over small group actions"),
    ("20.3", "Polya-Lite Color Orbits", "Expose cycle structures before color-count expressions"),
    ("20.4", "Graph Coloring with Constraints", "Handle path/cycle/complete graph coloring with one/two-color and odd/even cases"),
    ("20.5", "Matchings and Hall-Lite Conditions", "Check small bipartite matching existence and deficient subsets"),
    ("20.6", "Trees, Prufer-Lite, and Degree Sequences", "Validate tree degree sums and small Prufer-style encodings"),
    ("20.7", "Ramsey / Turan Seeds", "Use forced contradiction or extremal witness in small graph problems"),
    ("20.8", "Generating Functions II", "Extract coefficients and recurrences from product decompositions"),
    ("20.9", "Partitions and q-lite Products", "Use controlled partition bijections and product states"),
    ("20.10", "Catalan II and Reflection Principle", "Build ballot/reflection proof shapes instead of formula recall"),
    ("20.11", "Probabilistic Method Seeds", "Use expectation/probability existence arguments"),
    ("20.12", "Extremal Combinatorics Proofs", "Prove upper bounds and supply constructions or counterexamples"),
    ("20.13", "Invariant + Coloring Proofs", "Use coloring invariants, parity, and monovariants"),
    ("20.14", "Bijection Construction Proofs", "Declare forward and inverse maps explicitly"),
    ("20.15", "Combinatorics Multi-Lemma Assembly", "Assemble two to four combinatorics leaves with dependencies"),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMBINATORICS, integer_only=True)

for _stage_id, _name, _desc in (
    ("16.9", "Non-Coprime CRT", "Check CRT compatibility when moduli share gcd"),
    ("16.10", "Modular Inverse / GCD Gate", "Use inverses only when gcd is one and solve linear congruence branches otherwise"),
    ("16.11", "Euler / Fermat / Wilson", "Select theorem families with primality and coprimality ledgers"),
    ("16.12", "Multiplicative Functions", "Use phi, tau, sigma, and multiplicativity with coprime checks"),
    ("16.13", "Quadratic Residues", "Use small residue tables and Legendre-style contradictions"),
    ("16.14", "Pell-Type Equations", "Generate and verify small Pell/recurrence solution states"),
    ("16.15", "Sum of Two Squares", "Use prime-factorization obstructions and construction witnesses"),
    ("16.16", "Exponential Diophantine", "Assemble bounded residue and factorization leaves"),
    ("16.17", "p-adic Edge Cases", "Separate p=2 and odd-prime valuation branches and reject v_p(0)"),
    ("16.18", "NT Recognition with Distractors", "Choose the legal theorem family and reject invalid inverse/primality shortcuts"),
    ("23.1", "Euler/Fermat/Wilson Proof Selection", "Choose theorem families from precondition ledgers"),
    ("23.2", "Non-Coprime Linear Congruences", "Count or reject solutions by gcd(a,m)"),
    ("23.3", "CRT Systems with Compatibility Graph", "Build pairwise compatibility graphs for congruence systems"),
    ("23.4", "Multiplicative Functions in Proofs", "Use arithmetic functions with factorization and coprime gates"),
    ("23.5", "Quadratic Residue Contradictions", "Reject impossible congruence classes by residue tables"),
    ("23.6", "LTE and p-adic Proofs", "Apply LTE only after p-adic branch legality checks"),
    ("23.7", "Infinite Descent II", "Produce smaller positive objects from assumed minimal solutions"),
    ("23.8", "Vieta Jumping II", "Use second-root jumps with positivity and integrality"),
    ("23.9", "Pell and Recurrence Solutions", "Connect Pell recurrences to verified solution generation"),
    ("23.10", "Sum of Two Squares Obstructions", "Track prime exponents that block representation"),
    ("23.11", "Exponential Diophantine Assembly", "Assemble residues, valuations, and bounded checks"),
    ("23.12", "NT Multi-Lemma Proof Assembly", "Join number-theory theorem leaves with dependency graphs"),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.NUMBER_THEORY, integer_only=True)

for _stage_id, _name, _desc in (
    ("17.8", "Inequality Family Distractors", "Pick a legal inequality family while rejecting missing-domain distractors"),
    ("17.9", "FE First Substitution", "Choose the first functional-equation substitution under domain pressure"),
    ("17.10", "NT Theorem Choice", "Discriminate theorem families by gcd, modulus, and primality cues"),
    ("17.11", "Counting Method Choice", "Choose direct count, complement, recurrence, or generating function"),
    ("17.12", "Graph vs Counting Choice", "Translate to graph form only when graph predicates are legal"),
    ("17.13", "Geometry Auxiliary Choice", "Choose auxiliary constructions over premature theorem use"),
    ("17.14", "Coordinate vs Synthetic Choice", "Choose coordinate or synthetic geometry based on cues and preconditions"),
    ("17.15", "Two-Move Plan Recognition", "Emit a checked first leaf and the next domain interface"),
    ("18.9", "Theorem Precondition Ledger", "Record theorem preconditions before theorem use"),
    ("18.10", "Branch Coverage Ledger", "Check finite or sign/domain branch coverage"),
    ("18.11", "Domain Ledger", "Normalize domains and permitted operations"),
    ("18.12", "Equality Attainment Ledger", "Check equality candidate satisfiability"),
    ("18.13", "Geometry Predicate Ledger", "Declare geometry predicates before theorem leaves"),
    ("18.14", "NT Compatibility Ledger", "Track modulus/gcd/valuation legality"),
    ("18.15", "Formalization-Ready Atoms", "Produce typed atoms without Lean syntax"),
    ("18.16", "Dependency Assembly Semantic", "Assemble two or three checked proof leaves"),
    ("19.10", "Multi-Lemma Algebra Assembly", "Assemble multi-leaf algebra traces"),
    ("19.11", "Multi-Lemma Inequality Assembly", "Assemble bound and equality-audit leaves"),
    ("19.12", "Multi-Lemma FE Assembly", "Assemble candidate, verification, and uniqueness leaves"),
    ("19.13", "Multi-Lemma Geometry Assembly", "Assemble predicate and theorem leaves"),
    ("19.14", "Recurrence to Congruence", "Hand off recurrence leaves to congruence classes"),
    ("19.15", "Polynomial to Divisibility", "Hand off polynomial root facts to divisibility"),
    ("19.16", "Geometry to Algebra Assembly", "Turn geometry predicates into algebraic equations"),
    ("19.17", "Distractor Repair", "Repair a failed theorem shortcut by inserting the missing lemma"),
    ("19.18", "Long High-SNR Numeric Trace", "Chunk 4-7 digit arithmetic through trace leaves"),
    ("21.1", "Directed Angles Mod 180", "Normalize directed angle statements and orientation"),
    ("21.2", "Prove Cyclic Before Use", "Establish cyclic predicates before cyclic theorem leaves"),
    ("21.3", "Prove Tangent / Parallel Before Use", "Prove tangent or parallel predicates before angle transfer"),
    ("21.4", "Auxiliary Point on Line/Circle", "Construct incidence witnesses for auxiliary points"),
    ("21.5", "Auxiliary Parallel/Perpendicular Construction", "Build helper lines and verify relations"),
    ("21.6", "Spiral Similarity", "Identify centers and pair correspondences"),
    ("21.7", "Miquel Configurations", "Construct shared points from cyclic quadrilateral leaves"),
    ("21.8", "Simson Line / Pedal Seeds", "Use foot constructions and collinearity predicates"),
    ("21.9", "Euler / Nine-Point / Orthocenter Relations", "Check nondegenerate triangles and center relationships"),
    ("21.10", "Incenter / Excenter Relations", "Use angle-bisector and touchpoint predicates"),
    ("21.11", "Inversion Circle-Line Images", "Track inversion center/radius and excluded center cases"),
    ("21.12", "Homothety Centers and Scale Chains", "Record centers, scale ratios, and image predicates"),
    ("21.13", "Barycentric / Mass Point Synthesis", "Normalize ratios and coordinate weights"),
    ("21.14", "Complex Plane Geometry Seeds", "Use unit-circle and conjugation identities in curated cases"),
    ("21.15", "Geometry Multi-Lemma Assembly", "Establish predicates, apply theorem leaves, and assemble target"),
    ("22.1", "Homogenize then Inequality", "Normalize scale before inequality use"),
    ("22.2", "Normalize then uvw/Symmetric Reduction", "Normalize symmetric constraints before reduction"),
    ("22.3", "Jensen/Tangent Proof with Domain Ledger", "Attach interval and convexity ledgers to tangent leaves"),
    ("22.4", "SOS Proof Assembly", "Combine expansion equivalence and nonnegative leaves"),
    ("22.5", "Equality Case Prove or Reject", "Prove or reject equality candidates against original constraints"),
    ("22.6", "FE Existence + Uniqueness Proof", "Verify candidate functions and uniqueness"),
    ("22.7", "FE Domain-Specific Proof on N/Z/Q/R", "Respect domain-specific operation legality"),
    ("22.8", "FE Composition / Orbit Proof", "Assemble orbit/fixed-point dependencies"),
    ("22.9", "FE Parameter Classification", "Classify parameter branches exhaustively"),
    ("22.10", "Inequality + FE Mixed Functional Bound", "Hand function constraints into inequality leaves"),
    ("22.11", "Invalid Theorem Distractor Rejection", "Reject invalid theorem shortcuts with concrete missing preconditions"),
    ("22.12", "Multi-Branch Proof Assembly", "Assemble inequality and FE branches with coverage checks"),
    ("28.1", "Algebra Proof Assembly", "Assemble algebra proof leaves"),
    ("28.2", "Inequality Proof Assembly", "Assemble inequality proof leaves"),
    ("28.3", "Functional Equation Proof Assembly", "Assemble FE proof leaves"),
    ("28.4", "Number Theory Proof Assembly", "Assemble number-theory proof leaves"),
    ("28.5", "Geometry Proof Assembly", "Assemble geometry proof leaves"),
    ("28.6", "Combinatorics Proof Assembly", "Assemble combinatorics proof leaves"),
    ("28.7", "Two-Domain Proof Assembly", "Assemble cross-domain proofs with one handoff"),
    ("28.8", "Three-Domain Proof Assembly", "Assemble cross-domain proofs with two handoffs"),
    ("28.9", "Case Split Heavy Proof", "Prove exhaustive case splits with checked leaves"),
    ("28.10", "Contradiction Heavy Proof", "Structure assumption, contradiction, and discharge"),
    ("28.11", "Construction Heavy Proof", "Build witnesses before using existence claims"),
    ("28.12", "Theorem-Distractor Rejection Proof", "Reject false theorem shortcuts and assemble legal replacements"),
    ("28.13", "Proof Repair / Missing Lemma Detection", "Insert missing lemmas before final assembly"),
    ("28.14", "Formalization-Ready Proof State", "Prepare typed proof-state ledgers for future Lean/Z3 checks"),
    ("28.15", "IMO-Lite Full Trace", "Produce a compact multi-lemma IMO-style proof trace"),
    ("29.1", "Z3 Arithmetic Leaf Artifact", "Consume a prechecked Z3 arithmetic proof leaf artifact"),
    ("29.2", "Z3 Branch Artifact", "Consume a prechecked Z3 branch-coverage artifact"),
    ("29.3", "Z3 Contradiction Artifact", "Consume a prechecked Z3 refutation artifact as a contradiction leaf"),
    ("29.4", "Lean Statement Parse Artifact", "Consume a Lean-kernel-checked statement parse artifact"),
    ("29.5", "Lean Theorem Skeleton Artifact", "Consume a Lean-kernel-checked theorem skeleton artifact"),
    ("29.6", "Lean Checked Proof Reference", "Consume a prechecked Lean proof reference"),
    ("29.7", "Cross-Oracle Proof Graph with Lean Leaf", "Assemble a proof graph with one formal Lean leaf"),
    ("29.8", "Autoformalization Rejection Cases", "Reject malformed formalizations through checked artifacts"),
    ("29.9", "Formal Artifact Provenance Manifest", "Audit portable command and provenance metadata"),
    ("29.10", "C4 Proof Assembly", "Promote an assembled proof trace through a checked formal artifact"),
    ("30.1", "IMO-Lite Algebra", "Assemble certified algebra proof leaves"),
    ("30.2", "IMO-Lite Inequality", "Assemble certified inequality and equality-ledger leaves"),
    ("30.3", "IMO-Lite Functional Equation", "Assemble certified finite functional-equation leaves"),
    ("30.4", "IMO-Lite Geometry", "Assemble certified geometry predicate leaves"),
    ("30.5", "IMO-Lite Number Theory", "Assemble certified number-theory compatibility leaves"),
    ("30.6", "IMO-Lite Combinatorics", "Assemble certified counting and feasibility leaves"),
    ("30.7", "IMO-Lite Two-Domain", "Assemble two certified domain leaves with a handoff"),
    ("30.8", "IMO-Lite Three-Domain", "Assemble three certified domain leaves with dependencies"),
    ("30.9", "IMO-Lite Contradiction Heavy", "Assemble assumption, exhaustive cases, and contradiction leaves"),
    ("30.10", "IMO-Lite Construction Heavy", "Assemble construction witnesses before existence claims"),
    ("30.11", "IMO-Lite Proof Repair", "Insert and certify missing repair lemmas before theorem use"),
    ("30.12", "IMO-Lite Full Mixed Trace", "Assemble a compact full mixed IMO-lite certified proof trace"),
):
    _domain = (
        Domain.GEOMETRY if _stage_id.startswith("21.") or _name.startswith(("Geometry", "Directed", "Prove Cyclic", "Prove Tangent", "Auxiliary", "Spiral", "Miquel", "Simson", "Euler", "Incenter", "Inversion", "Homothety", "Barycentric", "Complex")) else
        Domain.NUMBER_THEORY if _stage_id in {"17.10", "18.14", "28.4", "30.5", "30.9"} else
        Domain.COMBINATORICS if _stage_id in {"17.11", "17.12", "28.6", "30.6"} else
        Domain.ALGEBRA if _stage_id in {"17.8", "17.9", "18.11", "18.12", "19.10", "19.11", "19.12", "22.1", "22.2", "22.3", "22.4", "22.5", "22.6", "22.7", "22.8", "22.9", "22.10", "22.11", "22.12", "28.1", "28.2", "28.3", "30.1", "30.2", "30.3"} else
        Domain.GEOMETRY if _stage_id in {"30.4", "30.10"} else
        Domain.COMPETITION
    )
    _add_olympiad_substage(_stage_id, _name, _desc, _domain)


# =============================================================================
# Stages 24-27: Atomic proof-machinery skeletons (ATOMS / REFUTE / DESCENT / GEO)
# =============================================================================
# Empty skeletons: curriculum entries only, no generators registered yet.
# Source of truth: .agents/notes/archived/ai-notes/07-10-2026/Stage-25-28-Proof-Design/TRACES.md
# (Sections 5-8, substage tables). Generators land in a later task.

for _stage_id, _name, _desc, _domain in (
    # --- Stage 24: ATOMS (formal proof-state atoms) ---
    ("24.1", "Given/Goal Normalize & Closure", "Typed vars, named hypotheses, single target atom", Domain.COMPETITION),
    ("24.2", "Claim Extraction", "Name every claim atom, audit coverage, prove nothing", Domain.COMPETITION),
    ("24.3", "Dependency Edges", "Declare depends_on DAG over claim/lemma atoms", Domain.COMPETITION),
    ("24.4", "Forward Fact Chain", "One rewrite per line, each edge recomputable", Domain.COMPETITION),
    ("24.5", "Conjunction Split / Goal Stack", "Spawn subgoals, close each exactly once", Domain.COMPETITION),
    ("24.6", "Disjunction Cases", "Exhaustive case split with branch certificate", Domain.COMPETITION),
    ("24.7", "Forall-Intro / Forall-Elim", "Eigenvariable freshness, instantiation legality", Domain.COMPETITION),
    ("24.8", "Exists-Intro Witness", "Witness produced before the existential is claimed", Domain.COMPETITION),
    ("24.9", "Assumption / Discharge", "Introduction/elimination bookkeeping with contradiction-type tagging", Domain.COMPETITION),
    ("24.10", "Definition Unfold/Fold", "One definition substitution per line", Domain.COMPETITION),
    ("24.11", "Lemma + Precondition Discharge", "Named lemma, required preconditions known before use", Domain.COMPETITION),
    ("24.12", "Multi-Precondition Repair", "Reject bad use, derive repair leaf, reuse", Domain.COMPETITION),
    ("24.13", "Suffices / Backward Reduction", "Goal replaced by a sufficient subgoal, edge recorded", Domain.COMPETITION),
    ("24.14", "Micro-Proof Assembly & QED Audit", "Full assemble; no open goals, no escaped vars", Domain.COMPETITION),
    ("24.15", "Lean-Normal Statement Forms", "Canonical coefficient/binder normal form", Domain.COMPETITION),
    # --- Stage 25: REFUTE (contradiction / refutation) ---
    ("25.1", "Proof of Negation, Decidable Falsum", "Assume H, one derivation, decidable clash, discharge to not-H", Domain.COMPETITION),
    ("25.2", "Ex Falso / Law of Non-Contradiction", "From H and not-H, any target follows; explicit LNC line", Domain.COMPETITION),
    ("25.3", "Classical by_contra + Double-Negation Discharge", "Positive goal via negated assumption, typed classical RAA", Domain.NUMBER_THEORY),
    ("25.4", "Quantifier Negation Normal Form", "Negation rewriting as normalize atoms", Domain.COMPETITION),
    ("25.5", "Refute Universal by Witness", "One witness, exact evaluation, explicit factor", Domain.NUMBER_THEORY),
    ("25.6", "Incompatible Congruences", "CRT-refutation: two congruences with no common solution", Domain.NUMBER_THEORY),
    ("25.7", "Parity Contradiction", "Odd/even clash from exhaustive parity table", Domain.NUMBER_THEORY),
    ("25.8", "Residue Impossibility mod 3/4", "Quadratic-residue table refutation", Domain.NUMBER_THEORY),
    ("25.9", "Residue Impossibility mod 8/9", "Quadratic-residue table refutation, bigger tables", Domain.NUMBER_THEORY),
    ("25.10", "Pigeonhole as Contradiction", "n+1 objects, n boxes, assumed injective leads to a contradiction", Domain.COMPETITION),
    ("25.11", "Minimal Counterexample", "Least element of nonempty counterexample set plus smaller witness", Domain.NUMBER_THEORY),
    ("25.12", "Extremal Contradiction", "Extremal choice contradicted by a strictly better witness", Domain.COMPETITION),
    ("25.13", "Coprime Descent Contradiction", "Coprimality forced to fail by shared prime divisor", Domain.NUMBER_THEORY),
    ("25.14", "Euclid Infinitude of Primes", "Constructed product-plus-one leaves remainder 1 by each prime", Domain.NUMBER_THEORY),
    ("25.15", "Mixed Multi-Hypothesis Refutation", "Two contradiction leaves assembled", Domain.COMPETITION),
    # --- Stage 26: DESCENT (descent / infinite processes) ---
    ("26.1", "Well-Ordering & Least Element", "Least element of an explicit finite set, recomputed", Domain.COMPETITION),
    ("26.2", "Weak Induction Skeleton", "Base recomputed plus one concrete step instance audited", Domain.NUMBER_THEORY),
    ("26.3", "Strong Induction Skeleton", "Induction hypothesis covers all smaller cases", Domain.NUMBER_THEORY),
    ("26.4", "Structural Induction", "Binary strings/trees; base plus constructor step", Domain.COMPETITION),
    ("26.5", "Monovariant Termination", "Strictly decreasing Nat measure along a concrete run", Domain.NUMBER_THEORY),
    ("26.6", "Invariant Impossibility", "Conserved quantity differs between start and target", Domain.COMPETITION),
    ("26.7", "Extremal Principle", "Extremal choice plus strictly better witness is a well-foundedness clash", Domain.COMPETITION),
    ("26.8", "Minimal Counterexample Construction", "Build the smaller counterexample explicitly", Domain.NUMBER_THEORY),
    ("26.9", "Infinite Descent, Well-Foundedness Explicit", "Full obligation: measure, codomain, strict decrease", Domain.NUMBER_THEORY),
    ("26.10", "Fermat Descent Worked", "Parity forcing plus halving descent", Domain.NUMBER_THEORY),
    ("26.11", "Vieta Formulas Atom", "Sum/product of integer roots recomputed", Domain.NUMBER_THEORY),
    ("26.12", "Vieta Jumping: Root Flip", "Fix one variable, flip the root, land on smaller pair", Domain.NUMBER_THEORY),
    ("26.13", "Vieta Jumping: Extremal Minimality", "Minimal pair assumption plus flip is a well-foundedness contradiction", Domain.NUMBER_THEORY),
    ("26.14", "Composite Descent + Invariant Capstone", "Assembly: branch leaf, well-foundedness leaf, and invariant leaf", Domain.COMPETITION),
    # --- Stage 27: GEO (geometry predicates) ---
    ("27.1", "Object Declaration + Nondegeneracy Ledger", "Distinct points, noncollinear triples, valid circle radii as preconditions", Domain.GEOMETRY),
    ("27.2", "Incidence: on_line / between / midpoint / foot", "Membership plus midpoint predicates with coordinate certificate", Domain.GEOMETRY),
    ("27.3", "Parallel / Perpendicular", "Direction-vector predicates via determinant/dot certificates", Domain.GEOMETRY),
    ("27.4", "Directed Angle Arithmetic mod Pi", "Angle addition/subtraction reduced mod 180 degrees", Domain.GEOMETRY),
    ("27.5", "Directed-Angle Concyclicity Criterion", "Equal directed angles as a concyclicity test", Domain.GEOMETRY),
    ("27.6", "Inscribed / Central / Tangent-Chord", "Angle relations on one circle", Domain.GEOMETRY),
    ("27.7", "Cyclic Quad + Ptolemy", "Equal-power and Ptolemy identities on integer configs", Domain.GEOMETRY),
    ("27.8", "Power of a Point", "Secant product identities", Domain.GEOMETRY),
    ("27.9", "Stewart / Median Identities", "Cevian length identity on integer configs", Domain.GEOMETRY),
    ("27.10", "Ceva / Menelaus (Signed)", "Product of signed ratios equals plus/minus one", Domain.GEOMETRY),
    # 27.11 (Spiral Similarity / Homothety) and 27.12 (Inversion / Radical Axis)
    # are DROPPED here 2026-07-19: they were declared but never implemented
    # (proof_machinery_b3b skips them by design -- both need new relation ops,
    # deferred per Wave-B3 scope). Kept out of SUBSTAGE_CONFIGS so the runtime
    # resolver stops advertising unimplemented substages. Re-add these two rows
    # (and their numbering) when the relation ops land and a generator registers.
    ("27.13", "Harmonic / Cross-Ratio", "Cross-ratio equals negative one on parameterized collinear quadruples", Domain.GEOMETRY),
    ("27.14", "Tangency", "Line-circle and circle-circle tangency, exact integer criterion", Domain.GEOMETRY),
    ("27.15", "Full Configuration + Nondegeneracy Audit", "Synthetic chain, precondition ledger, payload certificate, assembly", Domain.GEOMETRY),
):
    _add_olympiad_substage(_stage_id, _name, _desc, _domain)


for _stage_id, _name, _desc, _domain in (
    ("31.1", "Finite Sample Space Enumeration", "Count favorable and total outcomes in finite sample spaces", Domain.COMBINATORICS),
    ("31.2", "Complements and Union Probability", "Compute complements, unions, overlaps, and disjoint/nested event cases", Domain.COMBINATORICS),
    ("31.3", "Conditional Probability", "Compute conditional probabilities with explicit nonzero denominator checks", Domain.COMBINATORICS),
    ("31.4", "Bayes Updates", "Normalize finite prior and likelihood ledgers for Bayes updates", Domain.COMBINATORICS),
    ("31.5", "Independence and Dependence", "Test exact event independence with false-independence distractors", Domain.COMBINATORICS),
    ("31.6", "Expectation by Indicator Sum", "Compute expected values from finite distributions and indicator decompositions", Domain.COMBINATORICS),
    ("31.7", "Variance and Standard Deviation", "Compute exact variance through E[X^2]-E[X]^2 and symbolic standard deviation where safe", Domain.COMBINATORICS),
    ("31.8", "Binomial Distribution", "Compute exact binomial probabilities including k=0, k=n, p=0, and p=1 boundaries", Domain.COMBINATORICS),
    ("31.9", "Geometric Distribution Lite", "Compute first-success and count-until-success probabilities in exact finite forms", Domain.COMBINATORICS),
    ("31.10", "Descriptive Statistics", "Compute mean, median, mode, range, and quartile-lite values from finite lists", Domain.COMBINATORICS),
    ("31.11", "Z-Scores and Normalization", "Compute z-scores with sigma nonzero checks", Domain.COMBINATORICS),
    ("31.12", "Confidence Interval Arithmetic", "Compute interval endpoints and reject reversed statistical interpretations", Domain.COMBINATORICS),
    ("31.13", "Hypothesis-Test Arithmetic", "Compare p-values and thresholds with correct reject/fail-to-reject direction", Domain.COMBINATORICS),
    ("31.14", "Correlation and Covariance", "Compute covariance and simple correlation ledgers for small datasets", Domain.COMBINATORICS),
    ("31.15", "Probability and Statistics Assembly", "Assemble exact probability/statistics leaves with dependencies", Domain.COMBINATORICS),
    ("32.1", "Vector Addition and Scalar Multiplication", "Recompute vector operations coordinate-wise over exact rationals", Domain.ALGEBRA),
    ("32.2", "Dot Product and Norm Squared", "Compute exact dot products and norm squared values", Domain.ALGEBRA),
    ("32.3", "Matrix Addition and Scalar Multiplication", "Recompute matrix operations element-wise", Domain.ALGEBRA),
    ("32.4", "Matrix Multiplication", "Multiply matrices with dimension checks and identity/zero boundaries", Domain.ALGEBRA),
    ("32.5", "Linear Systems by Substitution", "Solve and verify small exact linear systems", Domain.ALGEBRA),
    ("32.6", "Row Reduction Operations", "Replay exact row-operation ledgers with rational arithmetic", Domain.ALGEBRA),
    ("32.7", "Determinants", "Compute 2x2 and 3x3 determinants including singular cases", Domain.ALGEBRA),
    ("32.8", "Matrix Inverses", "Compute 2x2 inverses and reject singular matrices", Domain.ALGEBRA),
    ("32.9", "Rank and Nullity", "Compute RREF rank and nullity for small matrices", Domain.ALGEBRA),
    ("32.10", "Linear Transformation Images", "Compute matrix-vector images and simple compositions", Domain.ALGEBRA),
    ("32.11", "Span Membership", "Decide span membership by exact linear solving", Domain.ALGEBRA),
    ("32.12", "Computational Linear Algebra Assembly", "Assemble determinant, inverse/rank, and solution-verification leaves", Domain.ALGEBRA),
    ("33.1", "Linear Independence", "Check independence by exact pivot count", Domain.ALGEBRA),
    ("33.2", "Basis and Dimension", "Verify span plus independence and dimension claims", Domain.ALGEBRA),
    ("33.3", "Change of Basis", "Solve exact coordinate conversion problems", Domain.ALGEBRA),
    ("33.4", "Eigenvalues", "Compute integer eigenvalues for small matrices", Domain.ALGEBRA),
    ("33.5", "Eigenvectors and Eigenspaces", "Verify nonzero eigenvectors and eigenspace equations", Domain.ALGEBRA),
    ("33.6", "Diagonalization", "Check A=PDP^-1 for small exact matrices", Domain.ALGEBRA),
    ("33.7", "Orthogonality and Projections", "Compute projections and residual orthogonality", Domain.ALGEBRA),
    ("33.8", "Gram-Schmidt Lite", "Orthogonalize tiny vector lists and verify span equivalence", Domain.ALGEBRA),
    ("33.9", "Least Squares", "Verify normal equations for small least-squares problems", Domain.ALGEBRA),
    ("33.10", "Quadratic Forms", "Compute x^T A x exactly", Domain.ALGEBRA),
    ("33.11", "Positive Definiteness", "Check small positive-definite criteria and boundary failures", Domain.ALGEBRA),
    ("33.12", "Conceptual Linear Algebra Assembly", "Assemble basis, eigen, projection, or least-squares leaves", Domain.ALGEBRA),
    ("33.13", "Symmetric Eigenvalues (Correlation Form)", "Eigenvalues of [[1,r],[r,1]] via det(A-sI), rational spectrum", Domain.ALGEBRA),
    ("33.14", "Rational Eigenvalues in [0,1]", "Characteristic polynomial with rational eigenvalues in the unit interval", Domain.ALGEBRA),
    ("33.15", "Normalized Eigenvectors", "Reduce an eigenvector to a canonical unit vector (exact rational or /√n form)", Domain.ALGEBRA),
    ("34.1", "Truth-Table Evaluation", "Evaluate Boolean formulas over all assignments", Domain.COMBINATORICS),
    ("34.2", "De Morgan and NNF", "Convert negated formulas and verify truth-table equivalence", Domain.COMBINATORICS),
    ("34.3", "Implication Variants", "Distinguish implication, converse, inverse, and contrapositive", Domain.COMBINATORICS),
    ("34.4", "CNF Conversion", "Convert small formulas to CNF and verify equivalence", Domain.COMBINATORICS),
    ("34.5", "DNF Conversion", "Convert small formulas to DNF and verify equivalence", Domain.COMBINATORICS),
    ("34.6", "Tautology Contradiction Satisfiable", "Classify formulas by brute truth-table evaluation", Domain.COMBINATORICS),
    ("34.7", "Boolean Simplification", "Verify simplified formulas by equivalence and explicit complexity metrics", Domain.COMBINATORICS),
    ("34.8", "Finite Predicates and Quantifiers", "Evaluate forall and exists over finite domains including empty-domain cases", Domain.COMBINATORICS),
    ("34.9", "Quantifier Negation", "Verify finite-domain quantifier negations", Domain.COMBINATORICS),
    ("34.10", "Circuit Equivalence", "Evaluate AND/OR/NOT/XOR circuit tables", Domain.COMBINATORICS),
    ("34.11", "SAT and UNSAT", "Verify small SAT/UNSAT claims by brute force or Z3 artifacts", Domain.COMBINATORICS),
    ("34.12", "Logic Proof Assembly", "Assemble Boolean equivalence, quantifier, and SAT leaves", Domain.COMBINATORICS),
    ("35.1", "Set Operations", "Compute finite union, intersection, and difference", Domain.COMBINATORICS),
    ("35.2", "Cartesian Products and Relations", "Enumerate finite Cartesian products and relation subsets", Domain.COMBINATORICS),
    ("35.3", "Functions as Finite Maps", "Check total finite maps from domain to codomain", Domain.COMBINATORICS),
    ("35.4", "Injective Surjective Bijective", "Classify finite maps by exact image/preimage checks", Domain.COMBINATORICS),
    ("35.5", "Function Composition and Inverse", "Compute finite composition and verify inverse maps", Domain.COMBINATORICS),
    ("35.6", "Equivalence Relations", "Check reflexive, symmetric, and transitive relation predicates", Domain.COMBINATORICS),
    ("35.7", "Equivalence Classes and Partitions", "Compute classes and verify disjoint cover", Domain.COMBINATORICS),
    ("35.8", "Partial Orders", "Check reflexive, antisymmetric, and transitive posets", Domain.COMBINATORICS),
    ("35.9", "Hasse Diagram Lite", "Recover cover relations from finite posets", Domain.COMBINATORICS),
    ("35.10", "Closure Operations", "Compute reflexive and transitive closures for tiny relations", Domain.COMBINATORICS),
    ("35.11", "Graph Basics", "Compute degree, connectedness, and path facts from finite adjacency", Domain.COMBINATORICS),
    ("35.12", "Finite Automata Lite", "Simulate deterministic finite automata on finite words", Domain.COMBINATORICS),
    ("35.13", "Discrete Structures Assembly", "Assemble finite map, relation, graph, or DFA leaves", Domain.COMBINATORICS),
    ("36.1", "Slope and Difference Quotient", "Compute exact slopes and difference quotients", Domain.ALGEBRA),
    ("36.2", "Limits by Simplification", "Validate removable simplifications for simple rational limits", Domain.ALGEBRA),
    ("36.3", "Derivative Power Rule", "Differentiate polynomial terms exactly", Domain.ALGEBRA),
    ("36.4", "Product and Chain Rule", "Differentiate simple composite and product formulas", Domain.ALGEBRA),
    ("36.5", "Tangent Line", "Combine derivative and point substitution for tangent equations", Domain.ALGEBRA),
    ("36.6", "Monotonicity Intervals", "Use derivative sign charts over exact intervals", Domain.ALGEBRA),
    ("36.7", "Optimization on Interval", "Evaluate critical points and endpoints exactly", Domain.ALGEBRA),
    ("36.8", "Antiderivatives", "Differentiate candidate antiderivatives to verify simple integrals", Domain.ALGEBRA),
    ("36.9", "Definite Integrals", "Compute exact endpoint differences from antiderivatives", Domain.ALGEBRA),
    ("36.10", "Sequences and Convergence Intuition", "Verify formula-specific sequence bounds and monotonic facts", Domain.ALGEBRA),
    ("36.11", "Geometric Series", "Compute finite and closed-form geometric sums", Domain.ALGEBRA),
    ("36.12", "Epsilon Inequality Atoms", "Verify tiny epsilon-delta linear inequality atoms", Domain.ALGEBRA),
    ("36.13", "Calculus Assembly", "Assemble derivative, critical-point, endpoint, and answer leaves", Domain.ALGEBRA),
    ("37.1", "Logits and Softmax", "Normalize logits with stable softmax arithmetic", Domain.ALGEBRA),
    ("37.2", "Cross Entropy", "Compute one-hot cross entropy from predicted probabilities", Domain.ALGEBRA),
    ("37.3", "Entropy", "Compute entropy of finite distributions with specified log base", Domain.ALGEBRA),
    ("37.4", "KL Divergence", "Compute KL divergence and reject undefined zero-probability branches", Domain.ALGEBRA),
    ("37.5", "Covariance Matrix", "Compute small covariance matrices from data", Domain.ALGEBRA),
    ("37.6", "Correlation and Standardization", "Compute standardized values and correlations", Domain.ALGEBRA),
    ("37.7", "Linear Regression One Variable", "Compute exact closed-form slope and intercept", Domain.ALGEBRA),
    ("37.8", "Least Squares Matrix Form", "Use normal equations for small regression systems", Domain.ALGEBRA),
    ("37.9", "Simple Loss Gradients", "Differentiate squared-error and logistic-lite losses", Domain.ALGEBRA),
    ("37.10", "Regularization", "Compute L2 penalties and gradients", Domain.ALGEBRA),
    ("37.11", "Confusion Matrix Metrics", "Compute accuracy, precision, recall, and F1 with denominator checks", Domain.COMBINATORICS),
    ("37.12", "ML Math Assembly", "Assemble normalization, loss, gradient, and metric leaves", Domain.ALGEBRA),
    ("38.1", "Binary Operation Table Lookup", "Read exact products from finite operation tables", Domain.ALGEBRA),
    ("38.2", "Closure and Magma Check", "Check operation closure on a finite carrier", Domain.ALGEBRA),
    ("38.3", "Associativity Check", "Brute-force associativity over finite triples", Domain.ALGEBRA),
    ("38.4", "Identity Element", "Check two-sided identity and reject one-sided distractors", Domain.ALGEBRA),
    ("38.5", "Inverses", "Verify each element has a two-sided inverse", Domain.ALGEBRA),
    ("38.6", "Group Table Certification", "Assemble closure, associativity, identity, and inverse checks", Domain.ALGEBRA),
    ("38.7", "Cyclic Groups Zn", "Compute cyclic generator and order facts in additive Z/nZ", Domain.ALGEBRA),
    ("38.8", "Element Order", "Find first return to identity for finite elements", Domain.ALGEBRA),
    ("38.9", "Subgroup Test", "Check closure, identity, and inverses for finite subsets", Domain.ALGEBRA),
    ("38.10", "Cosets and Index", "Compute cosets and verify disjoint cover", Domain.ALGEBRA),
    ("38.11", "Lagrange Finite Check", "Verify finite subgroup order divides group order through coset partition", Domain.ALGEBRA),
    ("38.12", "Permutation Groups", "Compose permutations and compute identity/inverse facts", Domain.ALGEBRA),
    ("38.13", "Homomorphism Finite Tables", "Check f(ab)=f(a)f(b) over all finite pairs", Domain.ALGEBRA),
    ("38.14", "Kernel and Image", "Enumerate kernel and image of finite homomorphisms", Domain.ALGEBRA),
    ("38.15", "Normal Subgroup Small Cases", "Check conjugation closure or left/right coset equality", Domain.ALGEBRA),
    ("38.16", "Quotient Group Tiny Cases", "Verify normality and well-defined coset operation", Domain.ALGEBRA),
    ("38.17", "Group Action Orbit Stabilizer", "Check action law, orbit, stabilizer, and size relation", Domain.ALGEBRA),
    ("38.18", "Group Theory Assembly", "Assemble finite group, subgroup, coset, and homomorphism leaves", Domain.ALGEBRA),
    ("39.1", "Ring Operation Tables", "Read addition and multiplication tables and check closure", Domain.ALGEBRA),
    ("39.2", "Ring Axioms Finite Check", "Brute-force additive group, multiplication, and distributivity facts", Domain.ALGEBRA),
    ("39.3", "Zn Ring Arithmetic", "Compute exact modular ring arithmetic", Domain.NUMBER_THEORY),
    ("39.4", "Units in Zn", "Enumerate modular units by gcd or inverse search", Domain.NUMBER_THEORY),
    ("39.5", "Zero Divisors and Nilpotents", "Enumerate zero divisors and nilpotent elements", Domain.NUMBER_THEORY),
    ("39.6", "Field Test for Zn", "Verify every nonzero element has inverse and reject composite moduli", Domain.NUMBER_THEORY),
    ("39.7", "Integral Domain Finite Check", "Check zero-divisor-free commutative finite rings with one", Domain.ALGEBRA),
    ("39.8", "Ideals in Zn", "Check additive subgroup and absorption for finite ideals", Domain.NUMBER_THEORY),
    ("39.9", "Quotient Rings Tiny Cases", "Verify ideal preconditions and coset multiplication", Domain.ALGEBRA),
    ("39.10", "Polynomial Arithmetic over Finite Fields", "Add and multiply polynomials over F_p", Domain.ALGEBRA),
    ("39.11", "Polynomial Division Algorithm", "Verify f=qg+r and deg r < deg g", Domain.ALGEBRA),
    ("39.12", "Irreducibility Small Polynomials", "Check degree 2/3 finite-field polynomials by root/factor tests", Domain.ALGEBRA),
    ("39.13", "Finite Field Arithmetic by Quotient", "Reduce polynomial products modulo an irreducible polynomial", Domain.ALGEBRA),
    ("39.14", "Ring Homomorphism Finite Check", "Check addition and multiplication preservation", Domain.ALGEBRA),
    ("39.15", "Kernel and Image of Ring Homomorphism", "Enumerate kernel and image of finite ring maps", Domain.ALGEBRA),
    ("39.16", "Ring and Field Assembly", "Assemble unit, zero-divisor, ideal, quotient, and polynomial leaves", Domain.ALGEBRA),
    ("40.1", "Subgroup Criterion Proof Atom", "Certify subgroup criteria through finite subset checks", Domain.ALGEBRA),
    ("40.2", "Cyclic Group Structure", "Assemble generated subgroup and element-order leaves", Domain.ALGEBRA),
    ("40.3", "Kernel is Normal Finite Instance", "Assemble homomorphism, kernel, and normality leaves", Domain.ALGEBRA),
    ("40.4", "Image is Subgroup Finite Instance", "Assemble homomorphism and image-subgroup leaves", Domain.ALGEBRA),
    ("40.5", "First Isomorphism Theorem Finite Instance", "Check kernel, image, quotient size, and operation compatibility", Domain.ALGEBRA),
    ("40.6", "Orbit-Stabilizer Finite Instance", "Assemble action law, orbit, stabilizer, and size equation leaves", Domain.ALGEBRA),
    ("40.7", "Class Equation Tiny Instance", "Enumerate conjugacy classes in tiny finite groups", Domain.ALGEBRA),
    ("40.8", "Ring Homomorphism Kernel Ideal", "Assemble ring homomorphism and kernel-ideal checks", Domain.ALGEBRA),
    ("40.9", "Quotient Ring Universal Property Lite", "Check finite quotient map consistency", Domain.ALGEBRA),
    ("40.10", "Direct Product Decomposition", "Verify finite-table isomorphism to a direct product", Domain.ALGEBRA),
    ("40.11", "Algebra Proof Repair", "Refute false subgroup, quotient, homomorphism, isomorphism, or field claims", Domain.ALGEBRA),
    ("40.12", "Mixed Abstract Algebra Assembly", "Assemble verified finite group/ring/homomorphism leaves", Domain.COMPETITION),
):
    _add_olympiad_substage(_stage_id, _name, _desc, _domain)


# =============================================================================
# Stages 34.13-34.21: the proof-verb layer (`fix:`/`assume:`/`contra:`/
# `induct_on:`), new 2026-07-26.
# Source: .agents/notes/archived/ai-notes/07-26-2026/Proof-Verb-Layer-Design/{02,03,04}-*.md.
# Generators + curriculum registration only -- generators/proof_verbs.py.
# Explicit min_steps/max_steps (not the 8/12 default above): these traces
# genuinely run 10-17 lines because they decompose an induction step or a
# contradiction scope instead of asserting it in one line.
# =============================================================================
_add_olympiad_substage(
    "34.13", "Forall-Intro: Residue Image",
    "Fix an arbitrary integer and discharge a universal claim by a complete "
    "residue-system case split",
    Domain.COMPETITION, min_steps=10, max_steps=18,
)
_add_olympiad_substage(
    "34.14", "Forall-Intro: Forward Difference",
    "Fix an arbitrary integer and expand a forward-difference polynomial "
    "with no case split",
    Domain.COMPETITION, min_steps=10, max_steps=14,
)
_add_olympiad_substage(
    "34.15", "Forall-Intro: Order of a Power",
    "Fix an arbitrary group element and reduce the order of a power via gcd",
    Domain.COMPETITION, min_steps=10, max_steps=14,
)
_add_olympiad_substage(
    "34.16", "Weak Induction: Closed-Form Certification",
    "Certify a closed form by weak induction with an explicit step "
    "decomposition and evaluate it at a stated index",
    Domain.COMPETITION, min_steps=12, max_steps=18,
)
_add_olympiad_substage(
    "34.17", "Strong Induction: Split Recurrence",
    "Certify a closed form by strong induction over a symbolic split "
    "recurrence T(m)=T(j)+T(m-j)+...",
    Domain.COMPETITION, min_steps=12, max_steps=18,
)
_add_olympiad_substage(
    "34.18", "Structural Induction: Recursive Tree Function",
    "Certify a recursively defined tree function by structural induction "
    "and evaluate it on a concrete term",
    Domain.COMPETITION, min_steps=12, max_steps=18,
)
_add_olympiad_substage(
    "34.19", "Contradiction: Quadratic-Residue Refutation",
    "Refute an existential claim via an explicit residue table and the "
    "derived collision",
    Domain.COMPETITION, min_steps=9, max_steps=14,
)
_add_olympiad_substage(
    "34.20", "Contradiction: p-adic Valuation Parity",
    "Refute a perfect-square claim by the parity of a p-adic valuation",
    Domain.COMPETITION, min_steps=10, max_steps=20,
)
_add_olympiad_substage(
    "34.21", "Contradiction: Erdos-Gallai Deficit",
    "Refute a degree sequence's graphicality via an Erdos-Gallai bound "
    "violation at a pinned index",
    Domain.COMPETITION, min_steps=10, max_steps=16,
)


for _stage_id, _name, _desc, _domain in (
    ("41.1", "Bijection and Inverse Maps", "Build finite forward and inverse maps between object families", Domain.COMBINATORICS),
    ("41.2", "Involutions and Parity Pairings", "Pair objects by an involution and isolate fixed points", Domain.COMBINATORICS),
    ("41.3", "Encoding and Decoding Maps", "Encode combinatorial objects as words, subsets, or vectors and decode them exactly", Domain.COMBINATORICS),
    ("41.4", "Catalan Object Models", "Match Catalan families through balanced strings, paths, and triangulations", Domain.COMBINATORICS),
    ("41.5", "Lattice Path Reflection Atoms", "Use reflection or forbidden-first-hit maps on small lattice paths", Domain.COMBINATORICS),
    ("41.6", "Combinatorial Modeling Assembly", "Assemble bijection, encoding, and boundary leaves", Domain.COMBINATORICS),
    ("42.1", "Incidence Double Counting", "Count the same finite incidence set by rows and columns", Domain.COMBINATORICS),
    ("42.2", "Graph Degree and Extremal Bounds", "Use handshaking, degree bounds, and witness graphs", Domain.COMBINATORICS),
    ("42.3", "Pigeonhole with Residues and Intervals", "Force collisions through residues, intervals, or subset sizes", Domain.COMBINATORICS),
    ("42.4", "Coloring Obstruction Proofs", "Use parity, adjacency, and color-class constraints", Domain.COMBINATORICS),
    ("42.5", "Expectation Witness Arguments", "Use average value or indicator expectation to prove existence", Domain.COMBINATORICS),
    ("42.6", "Extremal Construction Assembly", "Pair an upper bound with an explicit construction or refutation", Domain.COMBINATORICS),
    ("43.1", "Generating Function Products", "Extract coefficients from finite products and bounded factors", Domain.COMBINATORICS),
    ("43.2", "Recurrence from Denominator", "Recover coefficient recurrences from rational generating functions", Domain.COMBINATORICS),
    ("43.3", "Catalan and Ballot Extraction", "Use Catalan or ballot closed forms with boundary checks", Domain.COMBINATORICS),
    ("43.4", "Burnside Fixed-Point Tables", "Average fixed points over small group actions", Domain.COMBINATORICS),
    ("43.5", "Partition Product Ledgers", "Use q-lite product factors for small partition counts", Domain.COMBINATORICS),
    ("43.6", "Generating Function Assembly", "Assemble coefficient, recurrence, and orbit leaves", Domain.COMBINATORICS),
    ("44.1", "Inequality Normalization Choices", "Choose legal sum, product, or scale normalizations before theorem use", Domain.ALGEBRA),
    ("44.2", "AM-GM Legality and Equality", "Apply AM-GM only after nonnegative and equality-candidate checks", Domain.ALGEBRA),
    ("44.3", "Cauchy and Engel Form", "Move to Cauchy or Engel form with positive denominator gates", Domain.ALGEBRA),
    ("44.4", "Jensen and Tangent Preconditions", "Check interval, convexity, and tangent contact data", Domain.ALGEBRA),
    ("44.5", "Sign-Aware Denominator Gates", "Track sign and nonzero conditions before multiplication or division", Domain.ALGEBRA),
    ("44.6", "SOS Residual Verification", "Rewrite residuals as exact sums of squares and verify expansion", Domain.ALGEBRA),
    ("45.1", "Equality Ledger First", "Find and test equality candidates before selecting a proof move", Domain.ALGEBRA),
    ("45.2", "uvw and pqr Symmetric Reductions", "Reduce symmetric three-variable inequalities through invariant parameters", Domain.ALGEBRA),
    ("45.3", "Smoothing Pair Moves", "Replace pairs by smoother pairs while preserving constraints", Domain.ALGEBRA),
    ("45.4", "Boundary Attainment Audit", "Separate attained, approached, and excluded boundary values", Domain.ALGEBRA),
    ("45.5", "Rearrangement and Ordering", "Sort sequences and verify ordering preconditions", Domain.ALGEBRA),
    ("45.6", "Inequality Proof Assembly II", "Assemble normalization, bound, and equality leaves", Domain.ALGEBRA),
    ("46.1", "Substitution Node Graphs", "Build legal P(x,y) dependency graphs", Domain.ALGEBRA),
    ("46.2", "Fixed Point and Involution Bootstraps", "Extract fixed-point or involution facts from substitutions", Domain.ALGEBRA),
    ("46.3", "Injective Bootstrapping", "Prove and use injectivity before cancellation", Domain.ALGEBRA),
    ("46.4", "Surjective Preimage Legality", "Choose preimages only after codomain and surjectivity checks", Domain.ALGEBRA),
    ("46.5", "Idempotent and Iteration Orbits", "Use f(f(x)) and finite-orbit ledgers", Domain.ALGEBRA),
    ("46.6", "FE Dependency Assembly", "Assemble substitution, property, and verification leaves", Domain.ALGEBRA),
    ("47.1", "Finite Additive FE Classification", "Classify finite additive tables by generator values", Domain.ALGEBRA),
    ("47.2", "Finite Multiplicative FE Classification", "Classify multiplicative tables with zero and one branches", Domain.ALGEBRA),
    ("47.3", "Periodicity from Competing Substitutions", "Derive periods and reject incompatible periods", Domain.ALGEBRA),
    ("47.4", "Contradictory Substitution Paths", "Compare two legal paths that force contradiction", Domain.ALGEBRA),
    ("47.5", "Parameterized FE Branches", "Classify parameters with exhaustive branch coverage", Domain.ALGEBRA),
    ("47.6", "Finite Table Rejection", "Reject partial or illegal finite-domain function tables", Domain.ALGEBRA),
    ("48.1", "Cyclic Predicate Repair", "Prove cyclicity before invoking cyclic angle facts", Domain.GEOMETRY),
    ("48.2", "Tangent Secant Preconditions", "Check tangent, secant, and point-on-circle predicates", Domain.GEOMETRY),
    ("48.3", "Parallel Auxiliary Lines", "Insert legal parallels and transfer angles", Domain.GEOMETRY),
    ("48.4", "Angle Chase Repair", "Add missing angle equalities before theorem application", Domain.GEOMETRY),
    ("48.5", "Midpoint and Centroid Constructions", "Use midpoint, median, and centroid auxiliary facts", Domain.GEOMETRY),
    ("48.6", "Synthetic Geometry Assembly II", "Assemble construction, predicate, and theorem leaves", Domain.GEOMETRY),
    ("49.1", "Complex Rotation Geometry", "Use multiplication by unit complex numbers for rotations", Domain.GEOMETRY),
    ("49.2", "Inversion Circle-Line Choices", "Choose inversion radius and map circles or lines", Domain.GEOMETRY),
    ("49.3", "Barycentric and Mass Points", "Compute ratios from masses or barycentric coordinates", Domain.GEOMETRY),
    ("49.4", "Roots of Unity Geometry", "Use roots of unity for regular polygon and circle facts", Domain.GEOMETRY),
    ("49.5", "Similarity and Homothety Chains", "Track scale factors and oriented ratios", Domain.GEOMETRY),
    ("49.6", "Transform Geometry Assembly", "Assemble complex, inversion, and barycentric leaves", Domain.GEOMETRY),
    ("50.1", "Valuations and LTE Gates", "Use p-adic valuations with p=2 and odd-prime branches", Domain.NUMBER_THEORY),
    ("50.2", "Orders Modulo n", "Compute orders and reject invalid coprimality cases", Domain.NUMBER_THEORY),
    ("50.2.1", "Order Coprimality", "Check gcd preconditions before asking for a multiplicative order", Domain.NUMBER_THEORY),
    ("50.2.2", "Order Minimality", "Verify the first return exponent and reject nonminimal candidates", Domain.NUMBER_THEORY),
    ("50.2.3", "Order Divisibility", "Connect computed order to phi(n) divisibility in finite cases", Domain.NUMBER_THEORY),
    ("50.2.4", "Order Cycle Ledger", "List modular powers until the first return to one", Domain.NUMBER_THEORY),
    ("50.3", "Euler Fermat Wilson Selection", "Choose the theorem only when primality and gcd gates are satisfied", Domain.NUMBER_THEORY),
    ("50.3.1", "Fermat Prime Gate", "Apply Fermat only after prime and coprime checks", Domain.NUMBER_THEORY),
    ("50.3.2", "Euler Phi Gate", "Apply Euler only after modulus and coprime checks", Domain.NUMBER_THEORY),
    ("50.3.3", "Wilson Prime Gate", "Use Wilson residues as a prime/composite gate", Domain.NUMBER_THEORY),
    ("50.3.4", "Power Theorem Selection", "Select Fermat, Euler, Wilson, or blocked theorem use from exact gates", Domain.NUMBER_THEORY),
    ("50.4", "Modulus Selection", "Choose useful residues modulo 3,4,5,8,9,11, or p", Domain.NUMBER_THEORY),
    ("50.5", "Quadratic Residue Tables", "Use small residue and Legendre-lite tables", Domain.NUMBER_THEORY),
    ("50.6", "Divisor Function Ledgers", "Compute phi, tau, sigma, divisor product, and multiplicativity gates", Domain.NUMBER_THEORY),
    ("51.1", "Non-Coprime CRT Assembly", "Check compatibility and construct solutions for shared-gcd moduli", Domain.NUMBER_THEORY),
    ("51.2", "Infinite Descent Atoms", "Produce smaller positive witnesses from minimal counterexamples", Domain.NUMBER_THEORY),
    ("51.2.1", "Scalar Descent Map", "Apply an exact one-variable descent map and verify strict decrease", Domain.NUMBER_THEORY),
    ("51.2.2", "Parity Descent Map", "Split even and odd witnesses into smaller positive cases", Domain.NUMBER_THEORY),
    ("51.2.3", "Valuation Descent Map", "Drop a p-adic valuation by an exact division step", Domain.NUMBER_THEORY),
    ("51.2.4", "Lexicographic Descent", "Verify a smaller ordered pair by lexicographic measure", Domain.NUMBER_THEORY),
    ("51.3", "Vieta Jumping Atoms", "Generate the second root and verify positivity and integrality", Domain.NUMBER_THEORY),
    ("51.3.1", "Second Root Algebra", "Compute the paired Vieta root from sum and product data", Domain.NUMBER_THEORY),
    ("51.3.2", "Vieta Integrality Gate", "Use discriminant and parity checks before accepting a second root", Domain.NUMBER_THEORY),
    ("51.3.3", "Vieta Positivity Gate", "Reject nonpositive or nondecreasing second-root candidates", Domain.NUMBER_THEORY),
    ("51.3.4", "Vieta Descent Step", "Bind the second root to a smaller positive witness", Domain.NUMBER_THEORY),
    ("51.4", "Multiplicative Function Proofs", "Assemble factorization and coprime leaves for arithmetic functions", Domain.NUMBER_THEORY),
    ("51.5", "Pell and Recurrence Number Theory", "Verify small Pell recurrences and solution generation", Domain.NUMBER_THEORY),
    ("51.5.1", "Pell Nonsquare Gate", "Reject square D and certify nonsquare Pell parameters", Domain.NUMBER_THEORY),
    ("51.5.2", "Pell Fundamental Seed", "Verify a minimal positive Pell seed for tiny D", Domain.NUMBER_THEORY),
    ("51.5.3", "Pell Recurrence Step", "Generate the next Pell solution by multiplying by the seed", Domain.NUMBER_THEORY),
    ("51.5.4", "Pell Solution Ledger", "Verify a finite prefix of Pell solutions", Domain.NUMBER_THEORY),
    ("51.6", "Number Theory Proof Assembly II", "Assemble residues, valuations, CRT, and descent leaves", Domain.NUMBER_THEORY),
    ("52.1", "Sequence Limit Witnesses", "Produce explicit N witnesses for rational sequence bounds", Domain.ALGEBRA),
    ("52.2", "Monotone Bounded Convergence", "Check monotonicity and bounds for exact sequences", Domain.ALGEBRA),
    ("52.3", "Epsilon Delta Linear Witnesses", "Compute delta or N for linear inequalities", Domain.ALGEBRA),
    ("52.4", "Continuity Classification", "Classify removable, jump, and continuous finite examples", Domain.ALGEBRA),
    ("52.5", "Supremum and Infimum Ledgers", "Find bounds, least upper bounds, and greatest lower bounds", Domain.ALGEBRA),
    ("52.6", "Series Test Atoms", "Apply geometric, comparison, and p-series-lite checks", Domain.ALGEBRA),
    ("52.6.1", "Geometric Series Gate", "Classify geometric series by exact ratio size", Domain.ALGEBRA),
    ("52.6.2", "Finite Geometric Sum", "Compute finite geometric sums including ratio one", Domain.ALGEBRA),
    ("52.6.3", "p-Series Threshold", "Classify p-series by the exact p greater than one gate", Domain.ALGEBRA),
    ("52.6.4", "Comparison Series Gate", "Use a verified dominant p-series to certify convergence or blockage", Domain.ALGEBRA),
    ("53.1", "Bayes Odds and Likelihood Ratios", "Compute posterior odds from finite likelihood ledgers", Domain.COMBINATORICS),
    ("53.2", "Independence versus Disjointness", "Distinguish independent, disjoint, and impossible event relations", Domain.COMBINATORICS),
    ("53.3", "Variance Covariance Assembly", "Assemble E[X], E[X^2], covariance, and variance leaves", Domain.COMBINATORICS),
    ("53.4", "Distribution Support Boundaries", "Handle Bernoulli, binomial, geometric, Poisson-lite, and support edge cases", Domain.COMBINATORICS),
    ("53.5", "Estimator and Interval Mechanics", "Compute sample mean, variance, and interval endpoints", Domain.COMBINATORICS),
    ("53.6", "CLT Standardization Atoms", "Standardize sums with nonzero variance checks", Domain.COMBINATORICS),
    ("54.1", "Rank Nullity Proof Atom", "Verify rank plus nullity equals the domain dimension", Domain.ALGEBRA),
    ("54.2", "Diagonalization Gate", "Check eigenbasis size and matrix reconstruction", Domain.ALGEBRA),
    ("54.2.1", "Diagonal Matrix Eigenbasis", "Read diagonal eigenvalues and standard eigenvectors exactly", Domain.ALGEBRA),
    ("54.2.2", "Eigenbasis Size Gate", "Check independent eigenvectors before diagonalization", Domain.ALGEBRA),
    ("54.2.3", "PDP Inverse Reconstruction", "Verify A equals P D P inverse for tiny exact matrices", Domain.ALGEBRA),
    ("54.2.4", "Repeated Eigenvalue Gate", "Separate scalar matrices from repeated-root Jordan cases", Domain.ALGEBRA),
    ("54.2.5", "Nondiagonalizable Block", "Reject Jordan blocks with too few eigenvectors", Domain.ALGEBRA),
    ("54.3", "Projection Orthogonality Proof", "Verify projection formula and residual orthogonality", Domain.ALGEBRA),
    ("54.4", "Definiteness and Quadratic Forms", "Classify quadratic forms through exact minors or eigenvalues", Domain.ALGEBRA),
    ("54.5", "Change of Basis Proof Atom", "Verify coordinate maps and inverse changes", Domain.ALGEBRA),
    ("54.6", "Matrix Factorization Lite", "Check QR/LU-style tiny exact factorizations", Domain.ALGEBRA),
    ("55.1", "Recurrence Induction Proofs", "Prove closed forms by base case and recurrence step", Domain.COMBINATORICS),
    ("55.2", "BFS and DFS Reachability Invariants", "Track discovered/frontier/visited sets", Domain.COMBINATORICS),
    ("55.3", "Topological Ordering Invariants", "Verify acyclic dependencies and legal next vertices", Domain.COMBINATORICS),
    ("55.4", "Shortest Path Invariants", "Check relaxation and finalized-distance facts", Domain.COMBINATORICS),
    ("55.5", "Dynamic Programming Recurrences", "Derive state recurrences and boundary rows", Domain.COMBINATORICS),
    ("55.5.1", "Coin Change DP", "Count unordered coin-change states with exact boundary row", Domain.COMBINATORICS),
    ("55.5.2", "Grid Path DP", "Count grid paths with obstacle and boundary cells", Domain.COMBINATORICS),
    ("55.5.3", "Bounded Knapsack DP", "Maximize tiny bounded knapsack states by exact table recurrence", Domain.COMBINATORICS),
    ("55.5.4", "LCS Table DP", "Compute a tiny longest-common-subsequence table", Domain.COMBINATORICS),
    ("55.6", "Finite Automata Construction", "Construct DFA states and transition checks for regular languages", Domain.COMBINATORICS),
    ("56.1", "Orbit Stabilizer II", "Compute orbits, stabilizers, and action laws in finite groups", Domain.ALGEBRA),
    ("56.2", "Sylow-Lite Divisibility", "Use divisibility and congruence restrictions on subgroup counts", Domain.ALGEBRA),
    ("56.3", "Product and Quotient Groups II", "Verify direct product and quotient group structures", Domain.ALGEBRA),
    ("56.4", "Ideals and Quotient Rings II", "Check ideals, quotient maps, and absorption in finite rings", Domain.ALGEBRA),
    ("56.5", "Toy Field Extensions", "Reduce polynomial representatives modulo irreducible polynomials", Domain.ALGEBRA),
    ("56.6", "Polynomial Ring Irreducibility II", "Check low-degree irreducibility over finite fields", Domain.ALGEBRA),
    ("57.1", "Statement Decomposition", "Separate variables, hypotheses, and target in a formal statement", Domain.COMPETITION),
    ("57.2", "Rewrite Chain Atoms", "Normalize rewrite chains and check each equality edge", Domain.COMPETITION),
    ("57.3", "Induction Skeleton Atoms", "Build base, induction hypothesis, and step target ledgers", Domain.COMPETITION),
    ("57.4", "Case Split Skeleton Atoms", "Enumerate exhaustive and disjoint cases", Domain.COMPETITION),
    ("57.5", "Theorem Precondition Matching II", "Match theorem hypotheses before applying a named result", Domain.COMPETITION),
    ("57.6", "Counterexample Rejection Atoms", "Reject false statements with typed counterexamples", Domain.COMPETITION),
    ("57.7", "Lean-Friendly Normal Forms", "Emit normalized informal atoms aligned to Lean-style theorem shapes", Domain.COMPETITION),
):
    _add_olympiad_substage(_stage_id, _name, _desc, _domain, min_steps=8, max_steps=18, min_problems=180)


for _stage_id, _name, _desc, _domain in (
    ("58.1", "Coordinate Predicate Atoms", "Certify collinearity, midpoint, parallel, perpendicular, and length predicates over exact coordinates", Domain.GEOMETRY),
    ("58.2", "Angle and Circle Preconditions", "Check nondegenerate circle, tangent, chord, and diameter predicates before theorem use", Domain.GEOMETRY),
    ("58.2.1", "Cyclic Nondegeneracy Gate", "Reject coincident or collinear triples before cyclic angle leaves", Domain.GEOMETRY),
    ("58.2.2", "Tangent Radius Gate", "Check point-on-circle and perpendicular tangent-radius predicates", Domain.GEOMETRY),
    ("58.2.3", "Chord Angle Gate", "Verify chord endpoints and equal-angle predicates", Domain.GEOMETRY),
    ("58.2.4", "Diameter Right-Angle Gate", "Use diameter midpoint and circle membership to certify right angles", Domain.GEOMETRY),
    ("58.3", "Similarity and Power Leaves", "Certify ratio chains, tangent-secant products, and similarity data", Domain.GEOMETRY),
    ("58.4", "Auxiliary Construction Discovery", "Add legal midpoint, altitude, parallel, angle-bisector, and circle constructions", Domain.GEOMETRY),
    ("58.5", "Geometry Leaf Assemblies", "Assemble two to four verified geometry leaves with exact dependency checks", Domain.GEOMETRY),
    ("58.6", "Geometry Edge-Case Rejection", "Reject invalid geometry shortcuts with visible precondition failures", Domain.GEOMETRY),
    ("58.7", "Geometry Predicate Handoff", "Hand exact coordinate predicates into ratio, angle, or algebraic targets", Domain.GEOMETRY),
    ("59.1", "Domain and Sign Legality", "Check signs, nonzero denominators, roots, reciprocal flips, and squaring legality", Domain.ALGEBRA),
    ("59.2", "Equality Case Certification", "Prove or reject equality candidates with exact witnesses", Domain.ALGEBRA),
    ("59.2.1", "AM-GM Equality Witness", "Certify AM-GM equality and nonnegative terms", Domain.ALGEBRA),
    ("59.2.2", "Cauchy Equality Witness", "Certify proportionality equality and positive denominators", Domain.ALGEBRA),
    ("59.2.3", "Boundary Equality Rejection", "Separate approached endpoints from attained equality", Domain.ALGEBRA),
    ("59.2.4", "Quadratic Equality Gate", "Use exact discriminant or bounded search for equality cases", Domain.ALGEBRA),
    ("59.3", "Normalization and Substitution", "Normalize sums, products, scales, and symmetric parameters legally", Domain.ALGEBRA),
    ("59.4", "Bounded Extremal Search", "Certify finite integer and rational-grid extrema without floats", Domain.ALGEBRA),
    ("59.5", "Inequality Proof Assemblies", "Assemble normalization, bound, and equality leaves", Domain.ALGEBRA),
    ("59.6", "Inequality Edge-Case Rejection", "Reject sign, denominator, and equality-case shortcuts", Domain.ALGEBRA),
    ("59.7", "Inequality Branch Handoff", "Hand sign, equality, or normalization leaves into downstream proof branches", Domain.ALGEBRA),
    ("60.1", "Domain and Codomain Legality", "Check every FE substitution against declared domains and codomains", Domain.ALGEBRA),
    ("60.2", "Substitution Dependency Graphs", "Track substitution dependencies and derived values without magic jumps", Domain.ALGEBRA),
    ("60.2.1", "Zero Substitution Gate", "Handle zero and nonzero-only FE substitutions exactly", Domain.ALGEBRA),
    ("60.2.2", "Oddness at Zero Gate", "Derive f(0)=0 before using oddness at zero", Domain.ALGEBRA),
    ("60.2.3", "Composition Legality Gate", "Check f(f(x)) and orbit substitutions remain in-domain", Domain.ALGEBRA),
    ("60.2.4", "Parameter Substitution Gate", "Split parameter values before substituting exceptional cases", Domain.ALGEBRA),
    ("60.3", "Finite-Domain FE Tables", "Certify finite function tables for single-valuedness and laws", Domain.ALGEBRA),
    ("60.4", "Candidate Classification", "Verify or reject linear, affine, constant, parity, and multiplicative candidates", Domain.ALGEBRA),
    ("60.5", "FE Branch Proof Assemblies", "Assemble domain, candidate, verification, and uniqueness leaves", Domain.ALGEBRA),
    ("60.6", "FE Edge-Case Rejection", "Reject illegal substitutions, false candidates, and missing branches", Domain.ALGEBRA),
    ("60.7", "FE Algebraic Law Handoff", "Hand verified FE properties into algebraic identities or branch conclusions", Domain.ALGEBRA),
    ("61.1", "Derangements and Restricted Permutations", "Use exact inclusion-exclusion and brute-force checks for forbidden positions", Domain.COMBINATORICS),
    ("61.2", "Graph Feasibility and Handshaking", "Certify simple graph degree, bipartite, tree, and connectedness constraints", Domain.COMBINATORICS),
    ("61.2.1", "Regular Graph Degree Gate", "Reject degree larger than n-1 and odd incidence totals", Domain.COMBINATORICS),
    ("61.2.2", "Bipartite Edge Gate", "Check bipartite edge counts and side-size bounds", Domain.COMBINATORICS),
    ("61.2.3", "Tree Edge Gate", "Certify n-1 edge and connectedness constraints in tiny graphs", Domain.COMBINATORICS),
    ("61.2.4", "Degree Sequence Gate", "Reject impossible degree ledgers before counting", Domain.COMBINATORICS),
    ("61.3", "Coloring and Case Partitions", "Check coloring counts and exhaustive disjoint case splits", Domain.COMBINATORICS),
    ("61.4", "Burnside and Orbit Counting", "Average fixed-point counts over tiny group actions", Domain.COMBINATORICS),
    ("61.5", "Catalan and Generating Starter Atoms", "Verify Catalan, lattice path, and recurrence coefficient starters", Domain.COMBINATORICS),
    ("61.6", "Combinatorics Proof Assemblies", "Assemble exact count, feasibility, and partition leaves", Domain.COMBINATORICS),
    ("61.7", "Discrete Structure Handoff", "Hand exact finite counts or graph facts into parity and divisibility conclusions", Domain.COMBINATORICS),
    ("62.1", "Algebra plus Inequality Handoff", "Send a verified algebra substitution into a verified bound leaf", Domain.COMPETITION),
    ("62.2", "Number Theory plus Algebra Handoff", "Send modular or valuation data into algebraic parameter branches", Domain.COMPETITION),
    ("62.2.1", "CRT to Polynomial Branch", "Use compatible residues to choose algebraic branches", Domain.COMPETITION),
    ("62.2.2", "Valuation to Inequality Branch", "Use p-adic data to bound an expression", Domain.COMPETITION),
    ("62.2.3", "Congruence to Counting Branch", "Use residues to partition a finite count", Domain.COMPETITION),
    ("62.2.4", "Diophantine to Parameter Branch", "Use solvability gates to split parameter cases", Domain.COMPETITION),
    ("62.3", "Geometry plus Algebra Handoff", "Convert exact geometry predicates into algebraic equations or ratios", Domain.COMPETITION),
    ("62.4", "Combinatorics plus Number Theory Handoff", "Combine exact counts with parity, modulus, or divisibility leaves", Domain.COMPETITION),
    ("62.5", "Formal Leaf Stitching", "Assemble C3 and optional C4 leaves with checked dependency bindings", Domain.COMPETITION),
    ("62.6", "Mixed Edge-Case Rejection", "Reject cross-domain assemblies whose leaf outputs do not match downstream inputs", Domain.COMPETITION),
    ("62.7", "Three-Leaf Mixed Assembly", "Assemble three verified leaves with checked handoff compatibility", Domain.COMPETITION),
):
    _add_olympiad_substage(_stage_id, _name, _desc, _domain, min_steps=8, max_steps=20, min_problems=180)


for _stage_id, _name, _desc in (
    ("63.1", "Degree Radian Exact Conversion", "Convert between degrees and symbolic multiples of pi"),
    ("63.2", "Coterminal Angles Modulo 2pi", "Normalize exact radian angles into the interval [0,2pi)"),
    ("63.3", "Arc Length in Radians", "Use s=r theta with exact radian angles"),
    ("63.4", "Sector Area in Radians", "Use A=1/2 r^2 theta with exact radian angles"),
    ("63.5", "Unit Circle Exact Coordinates", "Recover exact coordinates for pi/6, pi/4, pi/3, pi/2, axes, and quadrant signs"),
    ("63.6", "Reference Angle and Sign Logic", "Find reference angles and trig-coordinate signs in all quadrants"),
    ("63.7", "Angular Velocity Exact Radians", "Use omega=theta/t and theta=omega t without decimal approximation"),
):
    # 3-5 lines was the budget of the pre-2026-07-25 traces, which fused the
    # whole computation into one step (`s=6×π/6` then `s=π`). Deriving the
    # coterminal wrap, the gcd reduction and the quadrant gate costs real
    # lines; measured range across all lanes is 3-10, and 63.5 (reduce ->
    # quadrant -> reference angle -> signs -> coordinate) is the long one.
    _add_olympiad_substage(
        _stage_id,
        _name,
        _desc,
        Domain.GEOMETRY,
        min_steps=3,
        max_steps=11,
        min_problems=120,
    )


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("64.1", "Homogeneous Coordinates and Incidence", "Use homogeneous point scaling and point-line incidence gates", 3, 8),
    ("64.2", "Projective Lines and Duality", "Compute projective lines and intersections, including points at infinity", 5, 10),
    ("64.3", "Cross-Ratio and Harmonic Division", "Compute exact cross-ratios, infinity cases, and duplicate-point gates", 4, 10),
    ("64.4", "Affine Invariants", "Track affine ratios, determinant area scale, parallelism, and angle failures", 5, 11),
    ("64.5", "Inversive Geometry System", "Use inversion distance products, excluded centers, and line/circle image gates", 4, 10),
    ("64.6", "Mobius Transform Seeds", "Evaluate Mobius maps, pole gates, infinity, and matrix composition", 4, 11),
    ("64.7", "Spherical Radian Geometry", "Use radians for spherical distance, excess, area, and antipodal gates", 3, 6),
    ("64.8", "Hyperbolic Disk and Half-Plane Computations", "Compute Poincare and upper-half-plane gates, distances, geodesics, and defects", 4, 8),
    ("64.9", "Lorentz Hyperboloid and Klein Models", "Use Lorentz form, hyperboloid membership, light cone, and Klein chord gates", 4, 7),
    ("64.10", "Hyperbolic Model Conversion", "Convert among Poincare, hyperboloid, and Klein coordinates", 4, 7),
    ("64.11", "Sphere and Cone Calculus Geometry", "Compute sphere tangent planes, surface measures, cone sections, and parameter points", 4, 7),
    ("64.12", "Transform Selection Without Distractors", "Classify Euclidean, affine, projective, and inversive invariants", 3, 5),
    ("64.13", "Projective Curved Geometry Assembly", "Assemble short model-change computations across projective, inversive, hyperbolic, spherical, and cone systems", 5, 8),
):
    _add_olympiad_substage(
        _stage_id,
        _name,
        _desc,
        Domain.GEOMETRY,
        min_steps=_min_steps,
        max_steps=_max_steps,
        min_problems=140,
    )


for _stage_id, _name, _desc, _domain, _min_steps, _max_steps in (
    ("65.1", "Objective and Domain Gates", "Identify objective, variable, feasible domain, and exact domain exclusions", Domain.ALGEBRA, 4, 7),
    ("65.2", "Finite Candidate Optimization", "Optimize over finite integer or rational candidate sets by exact enumeration", Domain.ALGEBRA, 4, 8),
    ("65.3", "Quadratic Vertex Optimization", "Use vertex or complete-square gates for quadratic optima", Domain.ALGEBRA, 5, 8),
    ("65.4", "Boundary versus Interior", "Compare derivative critical points with interval endpoints and endpoint legality", Domain.ALGEBRA, 6, 10),
    ("65.5", "Monotonicity Optimization", "Use derivative sign or slope gates to select boundary or flat optima", Domain.ALGEBRA, 4, 8),
    ("65.6", "Optimization Assembly I", "Assemble domain, candidate generation, exact comparison, and result leaves", Domain.ALGEBRA, 6, 10),
    ("66.1", "Convex Set Membership", "Check intervals, boxes, halfspaces, and convex-combination membership gates", Domain.ALGEBRA, 4, 7),
    ("66.2", "Convex Function Gates", "Verify convexity through second derivative, Hessian, or discrete midpoint gates", Domain.ALGEBRA, 3, 6),
    ("66.3", "First-Order Optimality", "Use convexity plus zero-gradient or boundary gates for global optimality", Domain.ALGEBRA, 5, 8),
    ("66.4", "Subgradient Lite", "Check exact subgradient intervals for absolute-value, max, and hinge functions", Domain.ALGEBRA, 4, 8),
    ("66.5", "Projection onto Convex Sets", "Project onto intervals, boxes, lines, and affine hyperplanes with exact residual gates", Domain.ALGEBRA, 4, 8),
    ("66.6", "Convex Optimization Assembly", "Assemble convexity, stationarity, projection, and value leaves", Domain.ALGEBRA, 5, 9),
    ("67.1", "Equality Constraints and Lagrange Multipliers", "Solve exact equality-constrained optima through Lagrange stationarity", Domain.ALGEBRA, 6, 10),
    ("67.2", "Inequality Constraints and KKT Gates", "Check feasibility, stationarity, dual feasibility, and complementary slackness", Domain.ALGEBRA, 6, 10),
    ("67.3", "Linear Programming Vertices", "Optimize linear objectives over small polygon vertices with infeasible and unbounded gates", Domain.ALGEBRA, 5, 9),
    ("67.4", "Dual Bounds", "Use weak-duality feasible certificates as exact objective bounds", Domain.ALGEBRA, 5, 8),
    ("67.5", "Strong Duality Lite", "Match tiny primal and dual feasible values to certify optimality", Domain.ALGEBRA, 6, 9),
    ("67.6", "Constrained Optimization Assembly", "Assemble feasibility, KKT, vertex, and dual-certificate leaves", Domain.ALGEBRA, 7, 11),
    ("68.1", "Greedy Choice Gates", "Check interval scheduling, coin, and independence gates including greedy-fail cases", Domain.COMBINATORICS, 4, 8),
    ("68.2", "Shortest Path Optimization", "Run exact shortest-path ledgers with nonnegative, negative-edge, and unreachable gates", Domain.COMBINATORICS, 5, 10),
    ("68.3", "Minimum Spanning Tree", "Use Kruskal or cut/cycle gates to compute exact spanning-tree weights", Domain.COMBINATORICS, 5, 9),
    ("68.4", "Matching and Assignment Tiny Cases", "Enumerate tiny matching or assignment candidates with tie and impossible cases", Domain.COMBINATORICS, 3, 8),
    ("68.5", "Integer Programming Tiny Cases", "Optimize binary or tiny integer programs by exact enumeration and relaxation-gap gates", Domain.COMBINATORICS, 5, 10),
    ("68.6", "Combinatorial Optimization Assembly", "Assemble finite feasibility, objective comparison, bound, and construction leaves", Domain.COMBINATORICS, 6, 10),
    ("69.1", "Gradient Descent Updates", "Compute exact gradient-descent updates and step-size edge cases", Domain.ALGEBRA, 5, 8),
    ("69.2", "Newton Method Updates", "Compute exact Newton updates and reject zero-curvature updates", Domain.ALGEBRA, 4, 8),
    ("69.3", "Conditioning and Curvature", "Classify Hessian curvature, eigenvalues, condition number, and step-size gates", Domain.ALGEBRA, 4, 8),
    ("69.4", "Least Squares Optimization", "Use normal equations, rank gates, and residual orthogonality for exact least squares", Domain.ALGEBRA, 5, 8),
    ("69.5", "Logistic and Cross-Entropy Loss Atoms", "Compute cross entropy, softmax/logistic gradients, and log-domain gates", Domain.ALGEBRA, 4, 8),
    ("69.6", "Regularization", "Compute L2 ridge, L1 threshold, and penalty comparison optima", Domain.ALGEBRA, 5, 8),
    ("69.7", "ML Optimization Assembly", "Assemble prediction, loss gradient, update, and value-check leaves", Domain.ALGEBRA, 6, 10),
    ("70.1", "Bellman Recurrence Basics", "Compute finite-horizon Bellman max/min recurrences and tied actions", Domain.COMBINATORICS, 4, 7),
    ("70.2", "Policy Evaluation Tiny MDPs", "Evaluate deterministic or rational tiny policies with exact discounted returns", Domain.COMBINATORICS, 4, 8),
    ("70.3", "Policy Improvement", "Compare Q-values and update policies with tie and dominance gates", Domain.COMBINATORICS, 3, 6),
    ("70.4", "Dynamic Programming Optimization", "Compute knapsack, grid, edit-distance, or table recurrences with exact boundaries", Domain.COMBINATORICS, 5, 9),
    ("70.5", "Minimax Optimization", "Evaluate tiny minimax trees with tie and bound atoms", Domain.COMBINATORICS, 4, 8),
    ("70.6", "Sequential Optimization Assembly", "Assemble state, action, transition, value recurrence, and optimal action leaves", Domain.COMBINATORICS, 4, 8),
):
    _add_olympiad_substage(
        _stage_id,
        _name,
        _desc,
        _domain,
        min_steps=_min_steps,
        max_steps=_max_steps,
        min_problems=150,
    )


# =============================================================================
# Stages 71-84: Breadth Tail substages (colon-DSL verified_goal envelope)
# =============================================================================
# Skeleton only: no generators exist yet for these substages. Step budgets
# reflect the fixed colon envelope overhead (given/goal/signals/case/
# legal_transform/claim/prove_leaf/check/verified_by/answer = 10 non-compute
# lines minimum) per PLAN.md SS1.2/SS4.5: 8-16 for single-leaf (VG) substages,
# 10-18 for multi-leaf assembly (PG) substages, 12-22 for the 3-leaf 83.8.

for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("71.1", "Monotonicity and Boundedness", "Difference-quotient monotone witness and bound pair", 8, 16),
    ("71.2", "Explicit N Witnesses", "Exact N for rational-limit epsilon; false-limit reject", 8, 16),
    ("71.3", "Squeeze Witness Atoms", "N from the larger error bound; non-squeezing reject", 8, 16),
    ("71.4", "Subsequences and Divergence", "Even/odd subsequential limits; amplitude-to-zero reject", 8, 16),
    ("71.5", "Cauchy Witness Atoms", "Tail-pair bound N; non-Cauchy concrete pair", 8, 16),
    ("71.6", "Limsup/Liminf Windows", "Finite tail-window sup/inf", 8, 16),
    ("71.7", "Series Gates", "Geometric/p-series/comparison accept and reject", 8, 16),
    ("71.8", "Alternating Error Bound", "c_{N+1} bound; non-vanishing-magnitude reject", 8, 16),
    ("71.9", "Power Series Radius", "Geometric-ratio radius plus endpoint split", 8, 16),
    ("71.10", "Sequence/Series Assembly", "Monotone plus witness plus telescope multi-leaf assembly", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMPETITION, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("72.1", "Epsilon-Delta Witnesses", "Linear exact delta; quadratic local-gate delta", 8, 16),
    ("72.2", "Continuity Classification", "Removable vs jump via limit-vs-value", 8, 16),
    ("72.3", "Sup/Inf and Attainment", "Endpoint membership decides attainment", 8, 16),
    ("72.4", "Intervals and Compactness", "Closed-and-bounded gate; open-endpoint reject", 8, 16),
    ("72.5", "IVT Gates", "Continuity plus sign bracket; precondition reject", 8, 16),
    ("72.6", "EVT Gates", "Compact-and-continuous implies attained extrema; reject", 8, 16),
    ("72.7", "Uniform Continuity", "Base-point-free delta; 1/x reject pair", 8, 16),
    ("72.8", "Differentiable Implies Continuous", "Product-of-limits; |x| converse reject", 8, 16),
    ("72.9", "Riemann Sums", "Exact partition arithmetic plus refinement", 8, 16),
    ("72.10", "Analysis Assembly", "Compact plus EVT plus candidates plus IVT multi-leaf assembly", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMPETITION, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("73.1", "Complex Arithmetic", "Gaussian-rational ops, conjugate, mod squared, arg quadrant; arg(0) reject", 8, 16),
    ("73.2", "Polar and De Moivre", "Special-angle polar form and integer powers; zero non-unique-arg reject", 8, 16),
    ("73.3", "Roots of Unity", "n-th roots and polygon side lengths; modulus not equal to one reject", 8, 16),
    ("73.4", "Plane Transformations", "az+b rotation/scale/translate composition", 8, 16),
    ("73.5", "Circles and Lines", "|z-c|=r and Re(alpha*z)=k membership gates", 8, 16),
    ("73.6", "Conjugate Root Pairs", "Real-coefficient gate; non-real-coefficient reject", 8, 16),
    ("73.7", "Mobius Lite", "Fractional linear evaluation; pole reject", 8, 16),
    ("73.8", "Complex Geometry Assembly", "Roots-of-unity plus transform plus circle-image multi-leaf assembly", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.ALGEBRA, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("74.1", "Induction on Recurrences", "Base plus step certificate for affine recurrences", 8, 16),
    ("74.2", "Reachability / BFS / DFS", "Frontier sets; disconnected reject", 8, 16),
    ("74.3", "Topological Order", "Kahn ledger; cycle reject", 8, 16),
    ("74.4", "Shortest-Path Relaxation", "Settle ledger; unreachable equals infinity", 8, 16),
    ("74.5", "MST Cut/Cycle Lite", "Kruskal plus cut-accept plus cycle-reject", 8, 16),
    ("74.6", "DP States and Boundaries", "Edit-distance table with boundary rows", 8, 16),
    ("74.7", "Coin/Grid/Knapsack/LCS", "All four dynamic-programming families", 8, 16),
    ("74.8", "Characteristic Roots Lite", "Distinct plus repeated root; verify at n=2", 8, 16),
    ("74.9", "Big-O Witness Constants", "Explicit (c, n0); counter-witness reject", 8, 16),
    ("74.10", "Algorithmic Invariant Assembly", "Topo-order plus relaxation multi-leaf assembly", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMBINATORICS, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("75.1", "DFA Simulation", "Transition ledger; missing-symbol reject", 8, 16),
    ("75.2", "NFA Subset Construction", "Reachable subsets; empty-subset sink", 8, 16),
    ("75.3", "Regex to DFA Lite", "First-symbol/suffix classifiers; epsilon edge", 8, 16),
    ("75.4", "Grammar Derivations", "a^n b^n derive/reject with order witness", 8, 16),
    ("75.5", "Boolean Circuits", "NAND/NOR/XOR netlist evaluation", 8, 16),
    ("75.6", "CNF/SAT Tseitin-lite", "Model check; exhaustive UNSAT enumeration", 8, 16),
    ("75.7", "Resolution Atoms", "Single resolvent; invalid-resolvent reject", 8, 16),
    ("75.8", "Automata/Logic Assembly", "DFA run plus Boolean accept-bit multi-leaf assembly", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMBINATORICS, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("76.1", "Separable ODEs", "Family-1 closed-form solve; equilibrium-preserved edge", 8, 16),
    ("76.2", "Integrating Factor Lite", "Family-2 closed-form solve; singular-initial-point reject", 8, 16),
    ("76.3", "Recurrence Fixed Points", "Affine fixed point; no-fixed-point reject", 8, 16),
    ("76.4", "Stability Signs/Eigenvalues", "g'(x*) sign classes; zero-eigenvalue reject", 8, 16),
    ("76.5", "Phase Lines", "Interval sign table; semistable edge", 8, 16),
    ("76.6", "Matrix Recurrences", "Diagonal/permutation A^t; period-2 non-decay edge", 8, 16),
    ("76.7", "Logistic Toy Cases", "Closed form; |f'|=1 inconclusive edge", 8, 16),
    ("76.8", "Dynamical Assembly", "Flow plus recurrence multi-leaf assembly; mismatch reject", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMPETITION, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("77.1", "Rounding and Sig Figs", "Half-up rounding, carry-across-magnitude (9.995 to 10.0)", 8, 16),
    ("77.2", "Error Propagation", "First-order abs/rel error; true=0 rel-undefined reject", 8, 16),
    ("77.3", "Bisection Invariants", "Bracket sign containment; no-sign-change reject", 8, 16),
    ("77.4", "Newton Root Step", "Rational one-step update; zero-derivative reject", 8, 16),
    ("77.5", "Trapezoid/Midpoint", "Exact rational quadrature on polynomials", 8, 16),
    ("77.6", "Finite Differences", "Forward/backward/centered differences; h=0 reject", 8, 16),
    ("77.7", "Condition Number Lite", "kappa=|x f'/f|; f=0 undefined reject", 8, 16),
    ("77.8", "Approximation Assembly", "Bisection plus Newton plus tolerance multi-leaf assembly", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMPETITION, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("78.1", "Entropy/CE/KL/JS", "Dyadic exact values; KL support gate reject", 8, 16),
    ("78.2", "Mutual Information Tables", "Joint-table MI; normalization reject (sum=11/10)", 8, 16),
    ("78.3", "Maximum Likelihood", "Finite candidate likelihood comparison", 8, 16),
    ("78.4", "Bias-Variance", "E[T], bias, variance, MSE exact", 8, 16),
    ("78.5", "Regularized Risk", "R + lambda*||w||^2 argmin over a finite set", 8, 16),
    ("78.6", "Logistic Gradient Atoms", "Exact logit; gradient stays symbolic", 8, 16),
    ("78.7", "Calibration/Scoring", "Bin frequencies plus Brier score; proper-rule comparison", 8, 16),
    ("78.8", "VC Dimension Lite", "Interval-class shatter/no-shatter enumeration", 8, 16),
    ("78.9", "Info/Learning Assembly", "MLE plus cross-entropy identity multi-leaf assembly", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMPETITION, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("79.1", "Units and Consistency", "Normalize plus product dimensions; L != L*T^-1 addition reject", 8, 16),
    ("79.2", "Rate/Flow/Scale Laws", "Q=Av, r->3r implies Q->9Q; 10^3 volume border", 8, 16),
    ("79.3", "Nondimensionalization", "Theta, tau dimensionless gates; m/s reject", 8, 16),
    ("79.4", "Conservation Equations", "Tank balance dS/dt = in - out", 8, 16),
    ("79.5", "Equilibrium/Balance", "kx=mg solve with unit ledger", 8, 16),
    ("79.6", "Parameter Sensitivity", "Exponent linearization; pole reject", 8, 16),
    ("79.7", "Model Selection", "Substitution-check I*r^2=const; predict", 8, 16),
    ("79.8", "Modeling Assembly", "Balance plus equilibrium plus nondim plus sensitivity multi-leaf assembly", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.ALGEBRA, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("80.1", "Finite Measures/Additivity", "Disjoint additivity; overlap reject (7 != 11)", 8, 16),
    ("80.2", "Simple Functions", "Integral of f dmu = sum f*mu exact", 8, 16),
    ("80.3", "Expectation as Integral", "E[X] via mu/mu(Omega) bridge", 8, 16),
    ("80.4", "CDF/Survival", "F(t), P(X>t); boundary-mass >= vs > reject", 8, 16),
    ("80.5", "Density Normalization", "Polynomial density c-solve; sign plus mass reject", 8, 16),
    ("80.6", "Affine Change of Variable", "Jacobian 1/|a|; negative-scale edge", 8, 16),
    ("80.7", "Total Expectation", "Partition-weighted expectation", 8, 16),
    ("80.8", "Measure/Probability Assembly", "Measure to P to E multi-leaf assembly; negative-weight reject", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMPETITION, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("81.1", "Finite Metric Spaces", "Axiom table including all triangle triples", 8, 16),
    ("81.2", "Open/Closed Balls", "Real-line and finite-metric balls", 8, 16),
    ("81.3", "Connectedness Toys", "Interval accept; {0,1} separation reject", 8, 16),
    ("81.4", "Compactness Examples", "Finite accept; (0,1) subcover-failure ledger", 8, 16),
    ("81.5", "Preimage Gates", "Continuous accept; indiscrete-to-discrete reject", 8, 16),
    ("81.6", "Graph Path-Connectedness", "Reachability analogy", 8, 16),
    ("81.7", "Homeomorphism-lite Invariants", "Cardinality; open-set-count edge", 8, 16),
    ("81.8", "Topology Assembly", "Axioms plus preimage reject multi-leaf assembly", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.ALGEBRA, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("82.1", "Objects and Morphisms", "Typed source/target lookup", 8, 16),
    ("82.2", "Identity/Composition Laws", "Identity laws; middle-object mismatch reject", 8, 16),
    ("82.3", "Commutative Diagrams", "Pointwise square equality; broken-square witness", 8, 16),
    ("82.4", "Products/Coproducts", "Pairing coordinates; injection tags", 8, 16),
    ("82.5", "Functor-lite Preservation", "F(g.f)=F(g).F(f); mismatch reject", 8, 16),
    ("82.6", "Naturality Squares", "Pointwise naturality; broken component", 8, 16),
    ("82.7", "Universal Properties", "Quotient factoring via constant fibers; reject", 8, 16),
    ("82.8", "Structure-Preserving Assembly", "Objects plus identities plus compositions multi-leaf assembly", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.ALGEBRA, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("83.1", "Probability + LinAlg", "Moments to Sigma to eigen to projection variance; zero-var reject", 10, 18),
    ("83.2", "Optimization + LinAlg", "Normal equations to residual; singular reject", 10, 18),
    ("83.3", "Algebra + NT", "F_5 coefficients to CRT; incompatible reject", 10, 18),
    ("83.4", "Analysis + Optimization", "Convexity plus candidates; sup-not-attained edge", 10, 18),
    ("83.5", "Discrete + Algebra", "Parity language to Burnside; non-closed action reject", 10, 18),
    ("83.6", "Complex + Geometry", "omega-rotation to circle predicate; |2i| != 1 reject", 10, 18),
    ("83.7", "Statistics + Optimization", "Sufficient statistic to regularized argmin; no-finite-MLE edge", 10, 18),
    ("83.8", "Three-Domain Assembly", "Moments to eigen to Rayleigh quotient; non-PSD falsified reject", 12, 22),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMPETITION, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("84.1", "Typed Decomposition", "(A^2)_uv = walk count; typed object ledger", 8, 16),
    ("84.2", "Hypothesis Ledger", "Rolle precondition bind; |x| reject", 8, 16),
    ("84.3", "Equality Chain Certification", "(ab)^-1 = b^-1 a^-1 finite-instance replay", 8, 16),
    ("84.4", "Induction Skeletons", "Base plus step certificate; sum(2k-1)=n^2 replay", 8, 16),
    ("84.5", "Contradiction/Counterexample", "n^2 = 2 mod 4 exhaustive residues; 1/x counterexample", 8, 16),
    ("84.6", "Construction/Witness", "Extended-Euclid inverse with certificate", 8, 16),
    ("84.7", "Proof Repair", "Missing-lemma insertion (even-square lemma)", 8, 16),
    ("84.8", "Artifact Consumption", "Manifest digest/hash/status gates; mismatch reject", 8, 16),
    ("84.9", "Mixed Proof Graph Assembly", "Orbit-stabilizer instance: subgroup plus bijection plus divisibility leaves", 10, 18),
    ("84.10", "Broad Capstone", "Tree-leaves proof skeleton on a finite instance", 10, 18),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.COMPETITION, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


# Sibling stages of bands 71-84: grounded questions over the old certified
# instances (old stages are never edited, maintainer ruling R1). Descriptors live in
# ``breadth_siblings.py``; each copies its parent's domain and step budget.
from olympiad_data.curriculum.breadth_siblings import SIBLING_STAGES as _BREADTH_SIBLINGS  # noqa: E402

for _sib in _BREADTH_SIBLINGS:
    _parent_cfg = SUBSTAGE_CONFIGS[_sib.beside_of]
    _add_olympiad_substage(
        _sib.stage,
        _sib.name,
        _sib.description,
        sorted(_parent_cfg.allowed_domains, key=lambda item: item.value)[0],
        min_steps=_parent_cfg.min_steps,
        max_steps=_parent_cfg.max_steps,
        min_problems=150,
    )


# Beside siblings of bands 8, 15, 16, 23, 24-27, 32 (SIB-BESIDE): corrected
# siblings of defective old lanes (old stages are never edited, maintainer ruling
# R1). Descriptors live in ``beside_siblings.py``.
from olympiad_data.curriculum.beside_siblings import SIBLING_STAGES as _BESIDE_SIBLINGS  # noqa: E402

for _sib in _BESIDE_SIBLINGS:
    _parent_cfg = SUBSTAGE_CONFIGS[_sib.beside_of]
    _add_olympiad_substage(
        _sib.stage,
        _sib.name,
        _sib.description,
        sorted(_parent_cfg.allowed_domains, key=lambda item: item.value)[0],
        min_steps=_sib.min_steps,
        max_steps=_sib.max_steps,
        integer_only=_parent_cfg.integer_only,
        min_problems=150,
    )


# Euclidea siblings of bands 9-11 (SIB-GEO): new geometry stages for question
# diversity (GEOMETRY-VARIANTS-1; no old lane replaced). Descriptors live in
# ``euclidea_siblings.py``.
from olympiad_data.curriculum.euclidea_siblings import SIBLING_STAGES as _EUCLIDEA_SIBLINGS  # noqa: E402

for _sib in _EUCLIDEA_SIBLINGS:
    _add_olympiad_substage(
        _sib.stage,
        _sib.name,
        _sib.description,
        Domain.GEOMETRY,
        min_steps=_sib.min_steps,
        max_steps=_sib.max_steps,
        min_problems=150,
    )


# Every sibling stage id (breadth, beside and Euclidea). A sibling is
# registered under its parent band, so the registry enumerates it with the old
# lanes, but it is scheduled only by its own bundle fragment
# (configs/runs/*siblings_bundled.yaml). `compose_schedule_fragments` uses this
# set to keep a `registry_parents` expansion to the parent's own lanes. Without
# that filter, adding a sibling silently inserts it into every schedule that
# expands its band, which moves the index of every later stage.
SIBLING_STAGE_IDS: frozenset[str] = frozenset(
    sibling.stage
    for sibling in (*_BREADTH_SIBLINGS, *_BESIDE_SIBLINGS, *_EUCLIDEA_SIBLINGS)
)


# -----------------------------------------------------------------------------
# Band 85 -- typed-IR bridge over real natural-language datasets.
#
# The only band whose QUESTIONS the project did not write: real GSM8K prose,
# paired with traces rendered from certified IRRecords (generators/ir_bridge.py).
# It closes the gap the synthetic bands leave -- 12-84 ask "prose frame plus
# key=value blob", a surface no word problem takes -- so it belongs at the END,
# after the symbolic machinery is in place, not as a replacement for it.
#
# Records are normalized before they reach the curriculum
# (`ir/normalize.py`): English fact names become canonical symbols in question
# order, and compound relations split so each compute line does ONE operation.
# Step bounds below are the EXACT min/max over the whole normalized pool, not a
# sample, and they widen with chain depth because depth is the split.
# -----------------------------------------------------------------------------
for _stage_id, _name, _desc, _min_steps, _max_steps in (
    ("85.1", "NL Extraction, Shallow Chains", "Real GSM8K prose to certified IR: 1-2 relation chains", 6, 10),
    ("85.2", "NL Extraction, Medium Chains", "Real GSM8K prose to certified IR: 3 relation chains", 8, 13),
    ("85.3", "NL Extraction, Deep Chains", "Real GSM8K prose to certified IR: 4 relation chains", 10, 17),
    ("85.4", "NL Extraction, Deepest Chains", "Real GSM8K prose to certified IR: 5+ relation chains", 12, 30),
    ("85.5", "IR Compute Replay", "IR header as the question; executor compute tail only", 2, 13),
):
    _add_olympiad_substage(_stage_id, _name, _desc, Domain.ALGEBRA, min_steps=_min_steps, max_steps=_max_steps, min_problems=150)


# =============================================================================
# Combined Stage Configuration Dictionary
# =============================================================================

# Combined dictionary for unified access to both stages and sub-stages
# Keys are either int (stages 0-MAX_STAGE) or str (sub-stages "2a"-"2o", "3a"-"3g", etc.)
ALL_STAGE_CONFIGS: dict[StageIdentifier, Union[StageConfig, SubStageConfig]] = {
    **{k: v for k, v in STAGE_CONFIGS.items()},
    **SUBSTAGE_CONFIGS,
}


def get_stage_config(stage: StageIdentifier) -> Union[StageConfig, SubStageConfig]:
    """
    Get configuration for a specific stage or sub-stage.

    Args:
        stage: Stage identifier - either an integer (0-MAX_STAGE) for stages
               or a string ("2a", "3b", etc.) for sub-stages

    Returns:
        StageConfig for integer stages, SubStageConfig for string sub-stages

    Raises:
        KeyError: If stage is not a valid identifier

    Example:
        >>> config = get_stage_config(1)  # Stage
        >>> print(config.name)
        'Format Only'
        >>> config = get_stage_config("2a")  # Sub-stage
        >>> print(config.name)
        'Addition (1-2 digit)'
    """
    if stage in ALL_STAGE_CONFIGS:
        return ALL_STAGE_CONFIGS[stage]

    # Provide helpful error message
    if isinstance(stage, int):
        raise KeyError(f"Invalid stage {stage}. Valid integer stages: 1-{MAX_STAGE}")
    elif isinstance(stage, str):
        valid_substages = sorted(SUBSTAGE_CONFIGS.keys())
        raise KeyError(f"Invalid sub-stage '{stage}'. Valid sub-stages: {valid_substages}")
    else:
        raise KeyError(f"Stage must be int or str, got {type(stage).__name__}")


def get_allowed_stages(domain: Domain) -> list[int]:
    """
    Get all stages that allow a specific domain.

    Args:
        domain: Mathematical domain to check

    Returns:
        List of stage numbers that include this domain

    Example:
        >>> stages = get_allowed_stages(Domain.ARITHMETIC)
        >>> print(stages)
        [2, 5, 11, 12]
    """
    return [
        stage_num
        for stage_num, config in STAGE_CONFIGS.items()
        if domain in config.allowed_domains
    ]


def get_mastery_threshold(stage: StageIdentifier) -> float:
    """
    Get the mastery threshold for a specific stage or sub-stage.

    Args:
        stage: Stage identifier (int for legacy stages, str for sub-stages)

    Returns:
        Mastery threshold as a float (0.0 to 1.0)

    Example:
        >>> get_mastery_threshold(1)
        0.99
        >>> get_mastery_threshold("2a")
        0.99
        >>> get_mastery_threshold(12)
        0.95
    """
    return get_stage_config(stage).mastery_threshold


def get_stages_with_dual_format() -> list[int]:
    """
    Get all stages that use the dual pipe|comma answer format.

    Returns:
        List of stage numbers where use_dual_format is True

    Example:
        >>> get_stages_with_dual_format()
        [0, 1, 2]
    """
    return [
        stage_num
        for stage_num, config in STAGE_CONFIGS.items()
        if config.use_dual_format
    ]


def get_integer_only_stages() -> list[int]:
    """
    Get all stages that require integer-only answers.

    Returns:
        List of stage numbers where integer_only is True

    Example:
        >>> get_integer_only_stages()
        [0, 1, 2, 3, 4]
    """
    return [
        stage_num
        for stage_num, config in STAGE_CONFIGS.items()
        if config.integer_only
    ]


# =============================================================================
# Sub-Stage Accessor Functions
# =============================================================================


def _stage_sort_key(stage_id: str) -> tuple:
    """
    Sort key for stage IDs that handles numeric ordering correctly.

    Handles formats like "2.1", "2.10", "2.10.1" by splitting on '.'
    and converting numeric parts to integers. Non-numeric stage IDs
    (like "overfit-2") sort after numeric ones.

    Examples:
        "2.1"    -> (0, 2, 1, 0)
        "2.9"    -> (0, 2, 9, 0)
        "2.10"   -> (0, 2, 10, 0)
        "2.10.1" -> (0, 2, 10, 1)
        "overfit-2" -> (1, "overfit-2", 0, 0)  # Non-numeric sorts last
    """
    parts = stage_id.split('.')
    result = []
    is_numeric = True
    for part in parts:
        try:
            result.append(int(part))
        except ValueError:
            is_numeric = False
            result.append(part)

    # Pad to consistent length for comparison, non-numeric sorts last
    while len(result) < 4:
        result.append(0)

    # Prefix with 0 for numeric, 1 for non-numeric (so numeric sorts first)
    return (0 if is_numeric else 1,) + tuple(result[:4])


@lru_cache(maxsize=1)
def _get_deprecated_stages() -> frozenset[str]:
    """Get stages that have been split into sub-substages (deprecated).

    A stage like "2.17" is deprecated if "2.17.1" exists as a sub-substage.
    Works at any depth: "3.15.3" deprecated if "3.15.3.1" exists.
    These deprecated parents should be excluded from progression.

    Memoized: ``SUBSTAGE_CONFIGS`` is populated once at import and never
    mutated afterwards, so this pure scan over all ~1k keys is a compile-time
    constant. It was previously recomputed on every batch fetch (via
    ``get_substages`` → ``curriculum_sampler.get_batch``), costing ~12% of
    training wall-clock. Returns a frozenset (all callers are read-only).
    """
    deprecated = set()
    for stage_id in SUBSTAGE_CONFIGS.keys():
        parts = stage_id.split('.')
        if len(parts) >= 3:  # Any sub-substage (3+ parts)
            parent = '.'.join(parts[:-1])
            if parent in SUBSTAGE_CONFIGS:
                deprecated.add(parent)
    return frozenset(deprecated)


def get_substages(parent_stage: int) -> list[str]:
    """
    Get all active sub-stage IDs for a given parent stage.

    Excludes deprecated parent stages that have been split into sub-substages
    (e.g., excludes "2.12" when "2.12.1", "2.12.2" etc. exist).

    Args:
        parent_stage: Parent stage number (e.g., 2)

    Returns:
        List of active sub-stage string IDs in progression order
        (e.g., ["2.1", "2.2", ..., "2.9", "2.10.1", "2.10.2", "2.10.3", "2.11.1", ...])
        Returns empty list if no sub-stages exist for the parent

    Example:
        >>> get_substages(2)
        ['2.1', '2.2', ..., '2.9', '2.10.1', '2.10.2', '2.10.3', '2.11.1', ...]
        >>> get_substages(1)
        []
    """
    # Fresh list per call (callers may build on it) backed by an immutable
    # cached tuple. SUBSTAGE_CONFIGS is import-time-frozen, so the filter+sort
    # is a constant per parent — previously recomputed on every batch fetch.
    return list(_get_substages_cached(parent_stage))


@lru_cache(maxsize=None)
def _get_substages_cached(parent_stage: int) -> tuple[str, ...]:
    deprecated = _get_deprecated_stages()
    return tuple(
        sorted(
            [
                stage_id
                for stage_id, config in SUBSTAGE_CONFIGS.items()
                if config.parent_stage == parent_stage and stage_id not in deprecated
            ],
            key=_stage_sort_key,
        )
    )


def is_substage(stage_id: StageIdentifier) -> bool:
    """
    Check if a stage identifier refers to a sub-stage.

    Args:
        stage_id: Stage identifier to check

    Returns:
        True if stage_id is a string sub-stage identifier, False otherwise

    Example:
        >>> is_substage("2a")
        True
        >>> is_substage(2)
        False
        >>> is_substage("invalid")
        False
    """
    return isinstance(stage_id, str) and stage_id in SUBSTAGE_CONFIGS


def get_parent_stage(stage_id: StageIdentifier) -> Optional[int]:
    """
    Get the parent stage number for a sub-stage.

    Args:
        stage_id: Stage identifier (int or str)

    Returns:
        Parent stage number if stage_id is a sub-stage, None otherwise

    Example:
        >>> get_parent_stage("2a")
        2
        >>> get_parent_stage(2)
        None
        >>> get_parent_stage(1)
        None
    """
    if is_substage(stage_id):
        return SUBSTAGE_CONFIGS[stage_id].parent_stage  # type: ignore
    return None


def has_substages(stage: int) -> bool:
    """
    Check if a stage has sub-stages defined.

    Args:
        stage: Stage number to check

    Returns:
        True if the stage has sub-stages, False otherwise

    Example:
        >>> has_substages(2)
        True
        >>> has_substages(1)
        False
        >>> has_substages(3)
        False
    """
    return len(get_substages(stage)) > 0


def get_substage_order() -> list[str]:
    """
    Get all sub-stages in curriculum order.

    Returns:
        List of all sub-stage IDs in the order they should be trained.
        Excludes deprecated parent stages that have been split into sub-substages
        (e.g., excludes "2.17" when "2.17.1", "2.17.2", "2.17.3" exist).

    Example:
        >>> get_substage_order()
        ['2.1', '2.2', ..., '2.16.1', '2.16.2', '2.16.3', '2.17.1', '2.17.2', '2.17.3', ...]
    """
    deprecated = _get_deprecated_stages()
    active_stages = [
        stage_id for stage_id in SUBSTAGE_CONFIGS.keys()
        if stage_id not in deprecated
    ]
    return sorted(active_stages, key=_stage_sort_key)


def get_next_substage(current: str) -> Optional[str]:
    """
    Get the next sub-stage after the current one.

    Args:
        current: Current sub-stage ID

    Returns:
        Next sub-stage ID, or None if current is the last sub-stage
        or not a valid sub-stage

    Example:
        >>> get_next_substage("2a")
        '2b'
        >>> get_next_substage("2n")
        '2o'
        >>> get_next_substage("2o")
        None
    """
    if not is_substage(current):
        return None

    order = get_substage_order()
    try:
        idx = order.index(current)
        if idx < len(order) - 1:
            return order[idx + 1]
    except ValueError:
        pass
    return None


def get_substages_with_operation(operation: str) -> list[str]:
    """
    Get all sub-stages that allow a specific arithmetic operation.

    Args:
        operation: Operation identifier (use ArithmeticOp constants)

    Returns:
        List of sub-stage IDs that allow the operation

    Example:
        >>> get_substages_with_operation(ArithmeticOp.ADD)
        ['2a', '2f', '2g', '2h', '2i', ...]
    """
    return [
        stage_id
        for stage_id, config in SUBSTAGE_CONFIGS.items()
        if config.allowed_operations is None or operation in config.allowed_operations
    ]
