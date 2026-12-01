"""
olympiad_data.generators.config.types
======================================

Configuration types for the generator refactor architecture.

This module defines immutable configuration dataclasses that specify how
arithmetic generators should operate. The key concepts are:

1. **OperandShape**: Exact digit counts for binary operations (e.g., "4x3" means
   a 4-digit number operated with a 3-digit number).

2. **ShapeMatrix**: Complete enumeration of all required operand shapes for a stage,
   ensuring systematic coverage. Handles commutation logic for operations.

3. **DifficultyTier**: Maps difficulty thresholds to parameter ranges, allowing
   fine-grained control of problem characteristics.

4. **StageConfig**: Complete configuration for a curriculum stage, combining
   shape matrix, difficulty tiers, and reasoning strategy.

All dataclasses use frozen=True for immutability and thread safety.

Example:
    >>> from olympiad_data.core.types import Domain
    >>>
    >>> # Define operand shapes for 4-digit addition
    >>> shape_matrix = ShapeMatrix(
    ...     shapes=(
    ...         OperandShape(4, 4),  # #### + ####
    ...         OperandShape(4, 3),  # #### + ###
    ...         OperandShape(4, 2),  # #### + ##
    ...         OperandShape(4, 1),  # #### + #
    ...     ),
    ...     is_commutative=True,  # Also generates ### + ####, etc.
    ... )
    >>>
    >>> # Create stage configuration
    >>> config = StageConfig(
    ...     stage_id="2h",
    ...     domain=Domain.ARITHMETIC,
    ...     operation="addition",
    ...     shape_matrix=shape_matrix,
    ...     difficulty_tiers=(
    ...         DifficultyTier(0.5, {"carry_prob": 0.3}),
    ...         DifficultyTier(1.0, {"carry_prob": 0.7}),
    ...     ),
    ...     reasoning_strategy="carry_pattern",
    ...     problem_type="addition_4_digit",
    ... )
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.core.types import Domain


__all__ = [
    "OperandShape",
    "ShapeMatrix",
    "DifficultyTier",
    "StageConfig",
]


@dataclass(frozen=True)
class OperandShape:
    """
    Specification for exact operand digit counts in binary operations.

    This class represents a specific digit combination for binary operations,
    such as "4x3" meaning a 4-digit number operated with a 3-digit number.
    Unlike ranges, these are exact counts that must be satisfied.

    Attributes:
        a_digits: Exact digit count for operand a (e.g., 4 for ####)
        b_digits: Exact digit count for operand b (e.g., 3 for ###)

    Example:
        >>> shape = OperandShape(4, 3)
        >>> shape.key
        '4x3'
        >>> shape.value_range(4)
        (1000, 9999)
        >>> shape.commuted()
        OperandShape(a_digits=3, b_digits=4)

    Note:
        Digit counts are limited to [1, 10] to prevent overflow and maintain
        reasonable problem difficulty.
    """

    a_digits: int  # Exact digit count for operand a
    b_digits: int  # Exact digit count for operand b

    def __post_init__(self) -> None:
        """Validate digit counts are within valid range."""
        if not isinstance(self.a_digits, int):
            raise TypeError(f"a_digits must be int, got {type(self.a_digits).__name__}")
        if not isinstance(self.b_digits, int):
            raise TypeError(f"b_digits must be int, got {type(self.b_digits).__name__}")

        if not (1 <= self.a_digits <= 10):
            raise ValueError(f"a_digits must be 1-10, got {self.a_digits}")
        if not (1 <= self.b_digits <= 10):
            raise ValueError(f"b_digits must be 1-10, got {self.b_digits}")

    @property
    def key(self) -> str:
        """
        Canonical identifier for logging and debugging.

        Returns:
            String representation in format "AxB" (e.g., "4x3")

        Example:
            >>> OperandShape(4, 3).key
            '4x3'
        """
        return f"{self.a_digits}x{self.b_digits}"

    def commuted(self) -> OperandShape:
        """
        Return shape with operands swapped.

        Returns:
            New OperandShape with a_digits and b_digits exchanged

        Example:
            >>> shape = OperandShape(4, 3)
            >>> shape.commuted()
            OperandShape(a_digits=3, b_digits=4)
            >>> shape.commuted().key
            '3x4'
        """
        return OperandShape(a_digits=self.b_digits, b_digits=self.a_digits)

    @staticmethod
    def value_range(digit_count: int) -> Tuple[int, int]:
        """
        Return (min_value, max_value) for given digit count.

        Args:
            digit_count: Number of digits (1-10)

        Returns:
            Tuple of (minimum_value, maximum_value) for the digit count

        Raises:
            ValueError: If digit_count is not in range [1, 10]

        Example:
            >>> OperandShape.value_range(1)
            (1, 9)
            >>> OperandShape.value_range(4)
            (1000, 9999)
            >>> OperandShape.value_range(3)
            (100, 999)

        Note:
            Single-digit numbers start at 1 (not 0) to avoid leading zeros.
            Multi-digit numbers use standard positional notation ranges.
        """
        if not isinstance(digit_count, int):
            raise TypeError(f"digit_count must be int, got {type(digit_count).__name__}")
        if not (1 <= digit_count <= 10):
            raise ValueError(f"digit_count must be 1-10, got {digit_count}")

        if digit_count == 1:
            return (1, 9)  # Exclude 0 as leading digit

        min_val = 10 ** (digit_count - 1)
        max_val = (10 ** digit_count) - 1
        return (min_val, max_val)


@dataclass(frozen=True)
class ShapeMatrix:
    """
    Complete enumeration of required operand shape combinations for a stage.

    This class defines all required (a_digits, b_digits) combinations that must
    be systematically covered for a curriculum stage. It handles commutation logic
    to ensure proper coverage while respecting operation semantics.

    CRITICAL: The is_commutative flag controls whether both orderings of operands
    are generated:

    - **Commutative operations (+, ×)**: is_commutative=True generates BOTH
      orderings for each shape. Example: (4,3) generates both "#### + ###" and
      "### + ####".

    - **Non-commutative operations (−, ÷)**: is_commutative=False generates only
      the canonical ordering to avoid boundary violations:
      * Subtraction: "### - ####" would produce negative results
      * Division: "### ÷ ####" would produce fractions < 1

    Attributes:
        shapes: Tuple of all required OperandShape combinations
        is_commutative: Whether to generate both orderings (True for +, ×; False for −, ÷)
        weights: Optional tuple of weights for each shape (must sum to ~1.0, auto-normalized)

    Example:
        >>> # Commutative operation (addition)
        >>> add_matrix = ShapeMatrix(
        ...     shapes=(
        ...         OperandShape(4, 4),
        ...         OperandShape(4, 3),
        ...     ),
        ...     is_commutative=True,
        ... )
        >>> add_matrix.total_variants
        4
        >>> variants = add_matrix.get_all_variants()
        >>> [(s.key, commuted) for s, commuted in variants]
        [('4x4', False), ('4x4', True), ('4x3', False), ('4x3', True)]

        >>> # Non-commutative operation (subtraction)
        >>> sub_matrix = ShapeMatrix(
        ...     shapes=(
        ...         OperandShape(4, 4),
        ...         OperandShape(4, 3),
        ...     ),
        ...     is_commutative=False,
        ... )
        >>> sub_matrix.total_variants
        2
        >>> [(s.key, commuted) for s, commuted in sub_matrix.get_all_variants()]
        [('4x4', False), ('4x3', False)]

        >>> # Weighted shapes (prioritize certain digit combinations)
        >>> weighted_matrix = ShapeMatrix(
        ...     shapes=(
        ...         OperandShape(4, 3),  # 85% of problems
        ...         OperandShape(4, 2),  # 15% of problems
        ...     ),
        ...     is_commutative=True,
        ...     weights=(0.85, 0.15),
        ... )
        >>> weights = weighted_matrix.get_shape_weights()
        >>> weights  # Split evenly between original and commuted variants
        (0.425, 0.425, 0.075, 0.075)
    """

    shapes: Tuple[OperandShape, ...]  # All required (a_digits, b_digits) combinations
    is_commutative: bool = True        # True for +, ×; False for −, ÷
    weights: Optional[Tuple[float, ...]] = None  # Optional shape weights (must sum to ~1.0)

    def __post_init__(self) -> None:
        """Validate that at least one shape is provided and weights if specified."""
        if not isinstance(self.shapes, tuple):
            raise TypeError(f"shapes must be tuple, got {type(self.shapes).__name__}")
        if not self.shapes:
            raise ValueError("At least one shape required in ShapeMatrix")
        if not isinstance(self.is_commutative, bool):
            raise TypeError(f"is_commutative must be bool, got {type(self.is_commutative).__name__}")

        # Validate weights if provided
        if self.weights is not None:
            if not isinstance(self.weights, tuple):
                raise TypeError(f"weights must be tuple, got {type(self.weights).__name__}")
            if len(self.weights) != len(self.shapes):
                raise ValueError(
                    f"weights length ({len(self.weights)}) must match shapes length ({len(self.shapes)})"
                )
            if any(w <= 0 for w in self.weights):
                raise ValueError(f"All weights must be positive, got {self.weights}")

            # Normalize weights if they don't sum to ~1.0
            weight_sum = sum(self.weights)
            if not (0.99 <= weight_sum <= 1.01):
                # Normalize by replacing the tuple (frozen dataclass workaround)
                normalized = tuple(w / weight_sum for w in self.weights)
                object.__setattr__(self, 'weights', normalized)

    def get_all_variants(self) -> List[Tuple[OperandShape, bool]]:
        """
        Return all shapes with commutation flag for complete coverage.

        For commutative operations, each shape appears twice (original + commuted).
        For non-commutative operations, each shape appears once (canonical order only).

        Returns:
            List of (shape, is_commuted) tuples where:
            - shape: OperandShape to use
            - is_commuted: True if operands were swapped from original, False otherwise

        Example:
            >>> matrix = ShapeMatrix(
            ...     shapes=(OperandShape(4, 3), OperandShape(4, 2)),
            ...     is_commutative=True,
            ... )
            >>> variants = matrix.get_all_variants()
            >>> len(variants)
            4
            >>> [(v[0].key, v[1]) for v in variants]
            [('4x3', False), ('4x3', True), ('4x2', False), ('4x2', True)]

        Note:
            The is_commuted flag indicates whether operands should be swapped
            during generation. The shape itself is NOT commuted here - the swap
            is applied in the generator's generate() method.
        """
        variants: List[Tuple[OperandShape, bool]] = []

        for shape in self.shapes:
            # Always include original ordering
            variants.append((shape, False))

            # Include commuted ordering only for commutative operations
            # Note: We return the SAME shape with is_commuted=True; the generator
            # will swap operands during generation
            if self.is_commutative:
                variants.append((shape, True))

        return variants

    @property
    def total_variants(self) -> int:
        """
        Total number of shape variants to cover.

        Returns:
            Number of variants = len(shapes) × (2 if commutative else 1)

        Example:
            >>> ShapeMatrix((OperandShape(4, 4),), is_commutative=True).total_variants
            2
            >>> ShapeMatrix((OperandShape(4, 4),), is_commutative=False).total_variants
            1
        """
        multiplier = 2 if self.is_commutative else 1
        return len(self.shapes) * multiplier

    def get_shape_weights(self) -> Optional[Tuple[float, ...]]:
        """
        Return weights for each variant, accounting for commutation.

        If weights is None, returns None (uniform distribution should be used).
        If weights are specified, distributes them across variants based on
        the is_commutative flag.

        For commutative operations, each shape produces 2 variants (original
        and commuted), so each shape's weight is split evenly between them.

        Returns:
            None if no weights specified, otherwise tuple of weights matching
            the length of get_all_variants()

        Example:
            >>> # Non-weighted case
            >>> matrix = ShapeMatrix(
            ...     shapes=(OperandShape(4, 3), OperandShape(4, 2)),
            ...     is_commutative=True,
            ... )
            >>> matrix.get_shape_weights() is None
            True

            >>> # Weighted commutative case
            >>> matrix = ShapeMatrix(
            ...     shapes=(OperandShape(4, 3), OperandShape(4, 2)),
            ...     is_commutative=True,
            ...     weights=(0.85, 0.15),
            ... )
            >>> weights = matrix.get_shape_weights()
            >>> len(weights)
            4
            >>> weights  # Each shape weight split between original and commuted
            (0.425, 0.425, 0.075, 0.075)

            >>> # Weighted non-commutative case
            >>> matrix = ShapeMatrix(
            ...     shapes=(OperandShape(4, 3), OperandShape(4, 2)),
            ...     is_commutative=False,
            ...     weights=(0.7, 0.3),
            ... )
            >>> matrix.get_shape_weights()
            (0.7, 0.3)

        Note:
            The returned weights correspond to the variants from get_all_variants()
            in the same order.
        """
        if self.weights is None:
            return None

        variant_weights: List[float] = []

        for i, shape_weight in enumerate(self.weights):
            if self.is_commutative:
                # Split weight evenly between original and commuted variant
                half_weight = shape_weight / 2.0
                variant_weights.append(half_weight)  # Original
                variant_weights.append(half_weight)  # Commuted
            else:
                # Non-commutative: one variant per shape
                variant_weights.append(shape_weight)

        return tuple(variant_weights)


@dataclass(frozen=True)
class DifficultyTier:
    """
    Parameter ranges for a difficulty level.

    This class maps a difficulty threshold to a set of parameters that control
    problem generation characteristics. Multiple tiers can be defined to create
    progressive difficulty scaling.

    Attributes:
        threshold: Upper bound of this tier (0.0 < threshold <= 1.0)
        params: Dictionary of parameters for this difficulty level

    Example:
        >>> # Easy tier: small numbers, low carry probability
        >>> easy = DifficultyTier(
        ...     threshold=0.25,
        ...     params={"a_min": 1, "a_max": 4, "carry_prob": 0.1}
        ... )
        >>>
        >>> # Hard tier: larger numbers, high carry probability
        >>> hard = DifficultyTier(
        ...     threshold=1.0,
        ...     params={"a_min": 5, "a_max": 9, "carry_prob": 0.8}
        ... )

    Note:
        - Thresholds should be strictly increasing when multiple tiers are used
        - The highest tier should have threshold=1.0
        - Parameters are operation-specific (e.g., "carry_prob" for addition)
    """

    threshold: float           # Upper bound of this tier (e.g., 0.25, 0.5, 0.75, 1.0)
    params: Dict[str, Any]     # Parameters for this tier

    def __post_init__(self) -> None:
        """Validate threshold is in valid range."""
        if not isinstance(self.threshold, (float, int)):
            raise TypeError(f"threshold must be float or int, got {type(self.threshold).__name__}")
        if not isinstance(self.params, dict):
            raise TypeError(f"params must be dict, got {type(self.params).__name__}")

        if not (0.0 < self.threshold <= 1.0):
            raise ValueError(f"threshold must be in (0.0, 1.0], got {self.threshold}")


@dataclass(frozen=True)
class StageConfig:
    """
    Complete configuration for a generator stage.

    This class combines all configuration elements needed for a curriculum stage:
    the shape matrix (what digit combinations to cover), difficulty tiers (how to
    parameterize problems), and the reasoning strategy (how to generate solution steps).

    Attributes:
        stage_id: Stage identifier (e.g., "2a", "2j", "2k")
        domain: Mathematical domain classification
        operation: Operation name (e.g., "addition", "multiplication")
        shape_matrix: All required shape combinations for this stage
        difficulty_tiers: Ordered tuple of difficulty tiers (by threshold)
        reasoning_strategy: Name of strategy to use for generating steps
        problem_type: Type identifier for Problem instances

    Example:
        >>> from olympiad_data.core.types import Domain
        >>>
        >>> config = StageConfig(
        ...     stage_id="2h",
        ...     domain=Domain.ARITHMETIC,
        ...     operation="addition",
        ...     shape_matrix=ShapeMatrix(
        ...         shapes=(
        ...             OperandShape(4, 4),
        ...             OperandShape(4, 3),
        ...         ),
        ...         is_commutative=True,
        ...     ),
        ...     difficulty_tiers=(
        ...         DifficultyTier(0.5, {"carry_prob": 0.3}),
        ...         DifficultyTier(1.0, {"carry_prob": 0.7}),
        ...     ),
        ...     reasoning_strategy="carry_pattern",
        ...     problem_type="addition_4_digit",
        ... )
        >>>
        >>> # Get parameters for difficulty 0.4
        >>> config.get_params_for_difficulty(0.4)
        {'carry_prob': 0.3}
        >>>
        >>> # Get all shape variants
        >>> len(config.get_shape_variants())
        4

    Note:
        - Difficulty tiers must be ordered by threshold (validated in __post_init__)
        - The highest tier should have threshold=1.0 to ensure all difficulties are covered
    """

    stage_id: str                                  # e.g., "2a", "2j", "2k"
    domain: Domain                                 # Mathematical domain
    operation: str                                 # e.g., "addition", "multiplication"
    shape_matrix: ShapeMatrix                      # All required shape combinations
    difficulty_tiers: Tuple[DifficultyTier, ...]  # Ordered by threshold
    reasoning_strategy: str                        # Name of strategy to use
    problem_type: str                              # Type identifier for Problem

    def __post_init__(self) -> None:
        """Validate configuration constraints."""
        # Type validation
        if not isinstance(self.stage_id, str):
            raise TypeError(f"stage_id must be str, got {type(self.stage_id).__name__}")
        if not isinstance(self.domain, Domain):
            raise TypeError(f"domain must be Domain enum, got {type(self.domain).__name__}")
        if not isinstance(self.operation, str):
            raise TypeError(f"operation must be str, got {type(self.operation).__name__}")
        if not isinstance(self.shape_matrix, ShapeMatrix):
            raise TypeError(f"shape_matrix must be ShapeMatrix, got {type(self.shape_matrix).__name__}")
        if not isinstance(self.difficulty_tiers, tuple):
            raise TypeError(f"difficulty_tiers must be tuple, got {type(self.difficulty_tiers).__name__}")
        if not isinstance(self.reasoning_strategy, str):
            raise TypeError(f"reasoning_strategy must be str, got {type(self.reasoning_strategy).__name__}")
        if not isinstance(self.problem_type, str):
            raise TypeError(f"problem_type must be str, got {type(self.problem_type).__name__}")

        # Content validation
        if not self.stage_id.strip():
            raise ValueError("stage_id cannot be empty")
        if not self.operation.strip():
            raise ValueError("operation cannot be empty")
        if not self.reasoning_strategy.strip():
            raise ValueError("reasoning_strategy cannot be empty")
        if not self.problem_type.strip():
            raise ValueError("problem_type cannot be empty")

        # Validate at least one difficulty tier
        if not self.difficulty_tiers:
            raise ValueError("At least one difficulty tier required")

        # Verify tiers are ordered by threshold
        thresholds = [tier.threshold for tier in self.difficulty_tiers]
        if thresholds != sorted(thresholds):
            raise ValueError(
                f"Difficulty tiers must be ordered by threshold, got {thresholds}"
            )

    def get_shape_variants(self) -> List[Tuple[OperandShape, bool]]:
        """
        Get all shape variants to be generated for complete coverage.

        Returns:
            List of (shape, is_commuted) tuples from the shape matrix

        Example:
            >>> config = StageConfig(
            ...     stage_id="2a",
            ...     domain=Domain.ARITHMETIC,
            ...     operation="addition",
            ...     shape_matrix=ShapeMatrix(
            ...         shapes=(OperandShape(2, 2),),
            ...         is_commutative=True,
            ...     ),
            ...     difficulty_tiers=(DifficultyTier(1.0, {}),),
            ...     reasoning_strategy="carry",
            ...     problem_type="addition_2_digit",
            ... )
            >>> variants = config.get_shape_variants()
            >>> len(variants)
            2
            >>> [(s.key, c) for s, c in variants]
            [('2x2', False), ('2x2', True)]
        """
        return self.shape_matrix.get_all_variants()

    def get_params_for_difficulty(self, difficulty: float) -> Dict[str, Any]:
        """
        Get parameters for the given difficulty level.

        Selects the appropriate tier based on the difficulty value, returning
        the parameters from the first tier whose threshold is >= difficulty.

        Args:
            difficulty: Difficulty value in range [0.0, 1.0]

        Returns:
            Dictionary of parameters from the matching tier

        Raises:
            TypeError: If difficulty is not a numeric type
            ValueError: If difficulty is not in range [0.0, 1.0]

        Example:
            >>> config = StageConfig(
            ...     stage_id="2a",
            ...     domain=Domain.ARITHMETIC,
            ...     operation="addition",
            ...     shape_matrix=ShapeMatrix((OperandShape(2, 2),), True),
            ...     difficulty_tiers=(
            ...         DifficultyTier(0.5, {"carry_prob": 0.3}),
            ...         DifficultyTier(1.0, {"carry_prob": 0.7}),
            ...     ),
            ...     reasoning_strategy="carry",
            ...     problem_type="addition_2_digit",
            ... )
            >>> config.get_params_for_difficulty(0.3)
            {'carry_prob': 0.3}
            >>> config.get_params_for_difficulty(0.8)
            {'carry_prob': 0.7}

        Note:
            If difficulty exceeds all thresholds (shouldn't happen with proper
            validation), falls back to the highest tier's parameters.
        """
        if not isinstance(difficulty, (float, int)):
            raise TypeError(f"difficulty must be float or int, got {type(difficulty).__name__}")
        if not (0.0 <= difficulty <= 1.0):
            raise ValueError(f"difficulty must be in [0.0, 1.0], got {difficulty}")

        # Find first tier whose threshold is >= difficulty
        for tier in self.difficulty_tiers:
            if difficulty <= tier.threshold:
                return tier.params

        # Fallback to highest tier (should not reach here with proper validation)
        return self.difficulty_tiers[-1].params
