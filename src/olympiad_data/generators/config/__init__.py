"""
olympiad_data.generators.config
================================

Configuration module for the generator refactor architecture.

This module provides immutable configuration types for defining how arithmetic
generators should operate. The configuration system uses a declarative approach
with frozen dataclasses to ensure thread safety and prevent accidental mutations.

Main Types:
    - **OperandShape**: Exact digit counts for binary operations
    - **ShapeMatrix**: Complete enumeration of required shapes with commutation logic
    - **DifficultyTier**: Maps difficulty thresholds to parameter ranges
    - **StageConfig**: Complete stage configuration combining all elements

Example:
    >>> from olympiad_data.generators.config import (
    ...     OperandShape,
    ...     ShapeMatrix,
    ...     DifficultyTier,
    ...     StageConfig,
    ... )
    >>> from olympiad_data.core.types import Domain
    >>>
    >>> # Create a 4-digit addition configuration
    >>> config = StageConfig(
    ...     stage_id="2h",
    ...     domain=Domain.ARITHMETIC,
    ...     operation="addition",
    ...     shape_matrix=ShapeMatrix(
    ...         shapes=(
    ...             OperandShape(4, 4),
    ...             OperandShape(4, 3),
    ...             OperandShape(4, 2),
    ...             OperandShape(4, 1),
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
"""

from olympiad_data.generators.config.types import (
    DifficultyTier,
    OperandShape,
    ShapeMatrix,
    StageConfig,
)

__all__ = [
    "OperandShape",
    "ShapeMatrix",
    "DifficultyTier",
    "StageConfig",
]
