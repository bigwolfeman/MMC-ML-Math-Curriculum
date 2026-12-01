"""
Multiplication generators v2 using config-driven architecture.

This module provides the v2 implementation of multiplication generators using
the BinaryOpGenerator base class and StageConfig-driven design.

Generators:
- multiplication_2c_v2: 1-2 digit multiplication (Stage 2c)
- multiplication_2c2_v2: 2×2 digit multiplication (Stage 2c2)
- multiplication_2c3_v2: 3×1 digit multiplication (Stage 2c3)
- multiplication_2c4_v2: 2×3 digit multiplication (Stage 2c4)
- multiplication_2j_v2: 3-digit multiplication (Stage 2j)
- multiplication_2l_v2: 4-digit multiplication (Stage 2l)

All generators use the DistributiveStrategy for reasoning step generation.
"""

from __future__ import annotations

import random
import warnings
from typing import TYPE_CHECKING

from olympiad_data.generators.arithmetic.binary_op import BinaryOpGenerator
from olympiad_data.generators.config.arithmetic_stages import (
    MULTIPLICATION_2C_CONFIG,
    MULTIPLICATION_2C2_CONFIG,
    MULTIPLICATION_2C3_CONFIG,
    MULTIPLICATION_2C4_CONFIG,
    MULTIPLICATION_2J_CONFIG,
    MULTIPLICATION_2J1_CONFIG,
    MULTIPLICATION_2J2_CONFIG,
    MULTIPLICATION_2J3_CONFIG,
    MULTIPLICATION_2L_CONFIG,
    MULTIPLICATION_2L1_CONFIG,
    MULTIPLICATION_2L2_CONFIG,
    MULTIPLICATION_2L3_CONFIG,
    MULTIPLICATION_2L4_CONFIG,
)
from olympiad_data.generators.reasoning.arithmetic import (
    DistributiveStrategy,
    PlaceValueMultiplicationStrategy,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.symbol_spin import spin_times, SCRATCH_TIMES

if TYPE_CHECKING:
    from olympiad_data.generators.config.types import StageConfig
    from olympiad_data.generators.reasoning import ReasoningStrategy


__all__ = [
    "MultiplicationGenerator",
]


class MultiplicationGenerator(BinaryOpGenerator):
    """
    Config-driven multiplication generator using distributive property.

    This generator extends BinaryOpGenerator to implement multiplication
    with the following features:
    - Distributive property decomposition for multi-digit multiplication
    - Symbol spinning for varied question representations
    - Fixed SCRATCH_TIMES symbol for consistent reasoning notation
    - Full shape matrix coverage with commutation support

    Example:
        >>> from olympiad_data.generators.config.arithmetic_stages import MULTIPLICATION_2C_CONFIG
        >>> from olympiad_data.generators.reasoning.arithmetic import DistributiveStrategy
        >>> generator = MultiplicationGenerator(
        ...     stage_id="2c",
        ...     config=MULTIPLICATION_2C_CONFIG,
        ...     reasoning_strategy=DistributiveStrategy()
        ... )
        >>> problem = generator.generate(difficulty=0.5, _rng=random.Random(42))
    """

    def _compute(self, a: int, b: int) -> int:
        """Compute the product of a and b.

        Args:
            a: First operand
            b: Second operand

        Returns:
            The product a * b
        """
        return a * b

    def _get_symbol(self, rng: random.Random) -> str:
        """Get a random multiplication symbol for the question.

        Uses spin_times to select from variants: \\times, ×, *

        Args:
            rng: Random number generator for symbol selection

        Returns:
            LaTeX-formatted multiplication symbol
        """
        return spin_times(rng)

    def _get_scratchpad_symbol(self) -> str:
        """Get the fixed multiplication symbol for reasoning steps.

        Returns:
            Fixed UTF-8 multiplication symbol: ×
        """
        return SCRATCH_TIMES


# =============================================================================
# Stage 2c: Multiplication (1-2 digits)
# =============================================================================

@GeneratorRegistry.register("multiplication_substage_2c", override=True)
class Multiplication2cV2(MultiplicationGenerator):
    """Multiplication generator for Stage 2c (1-2 digit multiplication) - v2 implementation.

    Shapes:
    - 1×1: Single-digit times tables (e.g., 7 × 8)
    - 2×1, 1×2: 2-digit × 1-digit (e.g., 12 × 5, 5 × 12)
    - 2×2: 2-digit × 2-digit (e.g., 12 × 15)

    Difficulty progression:
    - 0.0-0.3: Easy times tables (2-5 × 2-5)
    - 0.3-0.5: Full single digit (2-9 × 2-9)
    - 0.5-0.7: Small 2-digit × 1-digit (10-15 × 2-9)
    - 0.7-0.9: Larger 2-digit × 1-digit (10-25 × 2-9)
    - 0.9-1.0: 2-digit × 2-digit (10-20 × 10-20)
    """

    def __init__(self):
        """Initialize with Stage 2c configuration."""
        super().__init__(
            stage_id="2.3",
            config=MULTIPLICATION_2C_CONFIG,
            reasoning_strategy=DistributiveStrategy(),
        )


# =============================================================================
# Stage 2c2: Multiplication (2×2 digits)
# =============================================================================

@GeneratorRegistry.register("multiplication_2x2_2c2", override=True)
class Multiplication2c2V2(MultiplicationGenerator):
    """Multiplication generator for Stage 2c2 (2×2 digit multiplication) - v2 implementation.

    Shapes:
    - 2×2: 2-digit × 2-digit only (e.g., 47 × 53)

    Bridge stage between 2c (1-2 digit) and 2j (3-digit).
    Range: 10-99 × 10-99, max result 9,801

    Difficulty progression:
    - 0.0-0.3: Lower 2-digit range (10-30 × 10-30)
    - 0.3-0.6: Mid 2-digit range (20-60 × 20-60)
    - 0.6-0.8: Higher 2-digit range (40-80 × 40-80)
    - 0.8-1.0: Full 2-digit range (10-99 × 10-99)
    """

    def __init__(self):
        """Initialize with Stage 2c2 configuration."""
        super().__init__(
            stage_id="2c2",
            config=MULTIPLICATION_2C2_CONFIG,
            reasoning_strategy=DistributiveStrategy(),
        )


# =============================================================================
# Stage 2c3: Multiplication (3×1 digits)
# =============================================================================

@GeneratorRegistry.register("multiplication_3x1_2c3", override=True)
class Multiplication2c3V2(MultiplicationGenerator):
    """Multiplication generator for Stage 2c3 (3×1 digit multiplication) - v2 implementation.

    Shapes:
    - 3×1: 3-digit × 1-digit only (e.g., 456 × 7)
    - 1×3: 1-digit × 3-digit with commutation (e.g., 7 × 456)

    Bridge stage between 2c2 (2×2) and 2c4 (2×3).
    Range: 100-999 × 2-9, max result 8,991

    Difficulty progression:
    - 0.0-0.3: Lower 3-digit, smaller multiplier (100-300 × 2-4)
    - 0.3-0.6: Mid 3-digit, mid multiplier (200-600 × 3-6)
    - 0.6-0.8: Higher 3-digit, larger multiplier (400-800 × 5-8)
    - 0.8-1.0: Full range (100-999 × 2-9)
    """

    def __init__(self):
        """Initialize with Stage 2c3 configuration."""
        super().__init__(
            stage_id="2c3",
            config=MULTIPLICATION_2C3_CONFIG,
            reasoning_strategy=DistributiveStrategy(),
        )


# =============================================================================
# Stage 2c4: Multiplication (2×3 digits)
# =============================================================================

@GeneratorRegistry.register("multiplication_2x3_2c4", override=True)
class Multiplication2c4V2(MultiplicationGenerator):
    """Multiplication generator for Stage 2c4 (2×3 digit multiplication) - v2 implementation.

    Shapes:
    - 2×3: 2-digit × 3-digit (e.g., 47 × 523)
    - 3×2: 3-digit × 2-digit with commutation (e.g., 523 × 47)

    Final bridge stage before 2j (3×3).
    Range: 10-99 × 100-999, max result 98,901

    Difficulty progression:
    - 0.0-0.3: Lower ranges (10-30 × 100-300)
    - 0.3-0.6: Mid ranges (20-50 × 200-500)
    - 0.6-0.8: Higher ranges (30-70 × 300-700)
    - 0.8-1.0: Full range (10-99 × 100-999)
    """

    def __init__(self):
        """Initialize with Stage 2c4 configuration."""
        super().__init__(
            stage_id="2c4",
            config=MULTIPLICATION_2C4_CONFIG,
            reasoning_strategy=DistributiveStrategy(),
        )


# =============================================================================
# Stage 2j: Multiplication (3 digits) - DEPRECATED
# =============================================================================

@GeneratorRegistry.register("multiplication_3digit_2j", override=True)
class Multiplication2jV2(MultiplicationGenerator):
    """Multiplication generator for Stage 2j (3-digit multiplication) - v2 implementation.

    .. deprecated::
        Use Multiplication2j1V2, Multiplication2j2V2, or Multiplication2j3V2 instead.
        Stage 2.10 has been split into sub-substages 2.10.1, 2.10.2, 2.10.3.

    Shapes:
    - 3×3: 3-digit × 3-digit (e.g., 456 × 789)
    - 3×2, 2×3: 3-digit × 2-digit (e.g., 456 × 89)
    - 3×1, 1×3: 3-digit × 1-digit (e.g., 456 × 9)

    Anchor first operand to 3-digit range, allow second operand to vary
    freely from 1 for diverse problem types.

    Difficulty progression:
    - 0.0-0.3: Lower 3-digit range (100-300 × 1-300)
    - 0.3-0.6: Mid 3-digit range (100-500 × 1-500)
    - 0.6-0.8: Higher 3-digit range (200-700 × 1-700)
    - 0.8-1.0: Full 3-digit range (100-999 × 1-999)
    """

    def __init__(self):
        """Initialize with Stage 2j configuration.

        .. deprecated::
            Use Multiplication2j1V2, Multiplication2j2V2, or Multiplication2j3V2 instead.
            Stage 2.10 has been split into sub-substages 2.10.1, 2.10.2, 2.10.3.
        """
        warnings.warn(
            "Multiplication2jV2 (stage 2.10) is deprecated. "
            "Use Multiplication2j1V2 (2.10.1), Multiplication2j2V2 (2.10.2), "
            "or Multiplication2j3V2 (2.10.3) instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        super().__init__(
            stage_id="2.10",
            config=MULTIPLICATION_2J_CONFIG,
            reasoning_strategy=PlaceValueMultiplicationStrategy(),
        )


# =============================================================================
# Stage 2.10.1: Multiplication (3×1 digits) - Sub-substage
# =============================================================================

@GeneratorRegistry.register("multiplication_3x1_2j1", override=True)
class Multiplication2j1V2(MultiplicationGenerator):
    """Multiplication generator for Stage 2.10.1 (3×1 digit multiplication).

    This is the first sub-substage of 3-digit multiplication, focusing on
    3-digit × 1-digit problems to build foundational skills.

    Shapes:
    - 3×1: 3-digit × 1-digit (e.g., 456 × 7)
    - 1×3: 1-digit × 3-digit with commutation (e.g., 7 × 456)

    Graduation: 0.003 eval loss before advancing to 2.10.2
    """

    def __init__(self):
        """Initialize with Stage 2.10.1 configuration."""
        super().__init__(
            stage_id="2.10.1",
            config=MULTIPLICATION_2J1_CONFIG,
            reasoning_strategy=PlaceValueMultiplicationStrategy(),
        )


# =============================================================================
# Stage 2.10.2: Multiplication (3×2 digits) - Sub-substage
# =============================================================================

@GeneratorRegistry.register("multiplication_3x2_2j2", override=True)
class Multiplication2j2V2(MultiplicationGenerator):
    """Multiplication generator for Stage 2.10.2 (3×2 digit multiplication).

    This is the second sub-substage of 3-digit multiplication, focusing on
    3-digit × 2-digit problems while maintaining review of 3×1.

    Shapes (weighted):
    - 3×2, 2×3: 3-digit × 2-digit (85% of problems)
    - 3×1, 1×3: 3-digit × 1-digit review (15% of problems)

    Graduation: 0.003 eval loss before advancing to 2.10.3
    """

    def __init__(self):
        """Initialize with Stage 2.10.2 configuration."""
        super().__init__(
            stage_id="2.10.2",
            config=MULTIPLICATION_2J2_CONFIG,
            reasoning_strategy=PlaceValueMultiplicationStrategy(),
        )


# =============================================================================
# Stage 2.10.3: Multiplication (3×3 digits) - Sub-substage
# =============================================================================

@GeneratorRegistry.register("multiplication_3x3_2j3", override=True)
class Multiplication2j3V2(MultiplicationGenerator):
    """Multiplication generator for Stage 2.10.3 (3×3 digit multiplication).

    This is the final sub-substage of 3-digit multiplication, focusing on
    3-digit × 3-digit problems while maintaining review of simpler shapes.

    Shapes (weighted):
    - 3×3: 3-digit × 3-digit (70% of problems)
    - 3×2, 2×3: 3-digit × 2-digit review (15% of problems)
    - 3×1, 1×3: 3-digit × 1-digit review (15% of problems)

    Graduation: 0.003 eval loss before advancing to next stage
    """

    def __init__(self):
        """Initialize with Stage 2.10.3 configuration."""
        super().__init__(
            stage_id="2.10.3",
            config=MULTIPLICATION_2J3_CONFIG,
            reasoning_strategy=PlaceValueMultiplicationStrategy(),
        )


# =============================================================================
# Stage 2l: Multiplication (4 digits)
# =============================================================================

@GeneratorRegistry.register("multiplication_4digit_2l", override=True)
class Multiplication2lV2(MultiplicationGenerator):
    """Multiplication generator for Stage 2l (4-digit multiplication) - v2 implementation.

    .. deprecated::
        Use Multiplication2l1V2, Multiplication2l2V2, Multiplication2l3V2, or Multiplication2l4V2 instead.
        Stage 2.12 has been split into sub-substages 2.12.1, 2.12.2, 2.12.3, 2.12.4.

    Shapes:
    - 4×4: 4-digit × 4-digit (e.g., 4567 × 8901)
    - 4×3, 3×4: 4-digit × 3-digit (e.g., 4567 × 901)
    - 4×2, 2×4: 4-digit × 2-digit (e.g., 4567 × 91)
    - 4×1, 1×4: 4-digit × 1-digit (e.g., 4567 × 9)

    Anchor first operand to 4-digit range, allow second operand to vary
    freely from 1 for diverse problem types.

    Difficulty progression:
    - 0.0-0.3: Lower 4-digit range (1000-3000 × 1-3000)
    - 0.3-0.6: Mid 4-digit range (1000-5000 × 1-5000)
    - 0.6-0.8: Higher 4-digit range (2000-7000 × 1-7000)
    - 0.8-1.0: Full 4-digit range (1000-9999 × 1-9999)
    """

    def __init__(self):
        """Initialize with Stage 2l configuration.

        .. deprecated::
            Use Multiplication2l1V2, Multiplication2l2V2, Multiplication2l3V2, or Multiplication2l4V2 instead.
            Stage 2.12 has been split into sub-substages 2.12.1, 2.12.2, 2.12.3, 2.12.4.
        """
        warnings.warn(
            "Multiplication2lV2 (stage 2.12) is deprecated. "
            "Use Multiplication2l1V2 (2.12.1), Multiplication2l2V2 (2.12.2), "
            "Multiplication2l3V2 (2.12.3), or Multiplication2l4V2 (2.12.4) instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        super().__init__(
            stage_id="2.12",
            config=MULTIPLICATION_2L_CONFIG,
            reasoning_strategy=PlaceValueMultiplicationStrategy(),
        )


# =============================================================================
# Stage 2.12.1: Multiplication (4×1 digits) - Sub-substage
# =============================================================================

@GeneratorRegistry.register("multiplication_4x1_2l1", override=True)
class Multiplication2l1V2(MultiplicationGenerator):
    """Multiplication generator for Stage 2.12.1 (4×1 digit multiplication).

    This is the first sub-substage of 4-digit multiplication, focusing on
    4-digit × 1-digit problems to build foundational skills.

    Shapes:
    - 4×1: 4-digit × 1-digit (e.g., 4567 × 7)
    - 1×4: 1-digit × 4-digit with commutation (e.g., 7 × 4567)

    Graduation: 0.003 eval loss before advancing to 2.12.2
    """

    def __init__(self):
        """Initialize with Stage 2.12.1 configuration."""
        super().__init__(
            stage_id="2.12.1",
            config=MULTIPLICATION_2L1_CONFIG,
            reasoning_strategy=PlaceValueMultiplicationStrategy(),
        )


# =============================================================================
# Stage 2.12.2: Multiplication (4×2 digits) - Sub-substage
# =============================================================================

@GeneratorRegistry.register("multiplication_4x2_2l2", override=True)
class Multiplication2l2V2(MultiplicationGenerator):
    """Multiplication generator for Stage 2.12.2 (4×2 digit multiplication).

    This is the second sub-substage of 4-digit multiplication, focusing on
    4-digit × 2-digit problems while maintaining review of 4×1.

    Shapes (weighted):
    - 4×2, 2×4: 4-digit × 2-digit (85% of problems)
    - 4×1, 1×4: 4-digit × 1-digit review (15% of problems)

    Graduation: 0.003 eval loss before advancing to 2.12.3
    """

    def __init__(self):
        """Initialize with Stage 2.12.2 configuration."""
        super().__init__(
            stage_id="2.12.2",
            config=MULTIPLICATION_2L2_CONFIG,
            reasoning_strategy=PlaceValueMultiplicationStrategy(),
        )


# =============================================================================
# Stage 2.12.3: Multiplication (4×3 digits) - Sub-substage
# =============================================================================

@GeneratorRegistry.register("multiplication_4x3_2l3", override=True)
class Multiplication2l3V2(MultiplicationGenerator):
    """Multiplication generator for Stage 2.12.3 (4×3 digit multiplication).

    This is the third sub-substage of 4-digit multiplication, focusing on
    4-digit × 3-digit problems while maintaining review of simpler shapes.

    Shapes (weighted):
    - 4×3, 3×4: 4-digit × 3-digit (70% of problems)
    - 4×2, 2×4: 4-digit × 2-digit review (15% of problems)
    - 4×1, 1×4: 4-digit × 1-digit review (15% of problems)

    Graduation: 0.003 eval loss before advancing to 2.12.4
    """

    def __init__(self):
        """Initialize with Stage 2.12.3 configuration."""
        super().__init__(
            stage_id="2.12.3",
            config=MULTIPLICATION_2L3_CONFIG,
            reasoning_strategy=PlaceValueMultiplicationStrategy(),
        )


# =============================================================================
# Stage 2.12.4: Multiplication (4×4 digits) - Sub-substage
# =============================================================================

@GeneratorRegistry.register("multiplication_4x4_2l4", override=True)
class Multiplication2l4V2(MultiplicationGenerator):
    """Multiplication generator for Stage 2.12.4 (4×4 digit multiplication).

    This is the final sub-substage of 4-digit multiplication, focusing on
    4-digit × 4-digit problems while maintaining review of simpler shapes.

    Shapes (weighted):
    - 4×4: 4-digit × 4-digit (60% of problems)
    - 4×3, 3×4: 4-digit × 3-digit review (20% of problems)
    - 4×2, 2×4: 4-digit × 2-digit review (10% of problems)
    - 4×1, 1×4: 4-digit × 1-digit review (10% of problems)

    Graduation: 0.003 eval loss before advancing to next stage
    """

    def __init__(self):
        """Initialize with Stage 2.12.4 configuration."""
        super().__init__(
            stage_id="2.12.4",
            config=MULTIPLICATION_2L4_CONFIG,
            reasoning_strategy=PlaceValueMultiplicationStrategy(),
        )
