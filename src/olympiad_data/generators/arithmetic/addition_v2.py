"""
Addition generators v2 using config-driven architecture.

This module implements the AdditionGenerator using the new BinaryOpGenerator
base class and config-driven design. It replaces the monolithic implementations
in substage_basic.py with modular, testable components.

Generators (registered under original names, replacing v1):
- addition_substage_2a: 1-2 digit addition (Stage 2a)
- addition_3digit_2f: 3-digit addition (Stage 2f)
- addition_4digit_2h: 4-digit addition (Stage 2h)

These generators are now the primary implementations, replacing the deprecated
classes in substage_basic.py.
"""

from __future__ import annotations

import random
from typing import TYPE_CHECKING

from olympiad_data.core.symbol_spin import SCRATCH_PLUS
from olympiad_data.generators.arithmetic.binary_op import BinaryOpGenerator
from olympiad_data.generators.config.arithmetic_stages import (
    ADDITION_2A_CONFIG,
    ADDITION_2F_CONFIG,
    ADDITION_2H_CONFIG,
)
from olympiad_data.generators.reasoning.arithmetic import CarryPatternStrategy
from olympiad_data.generators.registry import GeneratorRegistry

if TYPE_CHECKING:
    from olympiad_data.generators.config.types import StageConfig
    from olympiad_data.generators.reasoning import ReasoningStrategy


__all__ = [
    "AdditionGenerator",
    "create_addition_generator",
]


class AdditionGenerator(BinaryOpGenerator):
    """
    Generator for addition problems using config-driven architecture.

    This generator extends BinaryOpGenerator to implement addition-specific
    behavior. It uses a StageConfig to define shape matrices and difficulty
    tiers, and a CarryPatternStrategy for generating reasoning steps.

    The generator produces problems like:
        Question: "Calculate $47 + 38$?"
        Steps:
            1. "$4|7 + 3|8$" (setup)
            2. "C:1|0|0" (carry pattern)
            3. "$= 8|5$" (result)
        Answer: "85"

    Example:
        >>> config = ADDITION_2A_CONFIG  # 1-2 digit addition
        >>> strategy = CarryPatternStrategy()
        >>> gen = AdditionGenerator("2a", config, strategy)
        >>> problem = gen.generate(difficulty=0.5, _rng=random.Random(42))
        >>> print(problem.answer)
        85
    """

    def _compute(self, a: int, b: int) -> int:
        """
        Compute the sum of two operands.

        Args:
            a: First operand
            b: Second operand

        Returns:
            The sum a + b
        """
        return a + b

    def _get_symbol(self, rng: random.Random) -> str:
        """
        Get the addition symbol for the question template.

        Addition uses a fixed "+" symbol (no variation/spinning).

        Args:
            rng: Random number generator (not used for addition)

        Returns:
            The addition symbol "+"
        """
        return "+"

    def _get_scratchpad_symbol(self) -> str:
        """
        Get the fixed addition symbol for reasoning steps.

        Returns:
            The scratchpad addition symbol "+"
        """
        return SCRATCH_PLUS


def create_addition_generator(stage_id: str) -> AdditionGenerator:
    """
    Factory function to create an addition generator for a specific stage.

    This function selects the appropriate configuration based on the stage_id
    and instantiates an AdditionGenerator with the correct config and strategy.

    Args:
        stage_id: Stage identifier ("2a", "2f", or "2h")

    Returns:
        Configured AdditionGenerator instance

    Raises:
        ValueError: If stage_id is not a valid addition stage

    Example:
        >>> gen = create_addition_generator("2a")
        >>> problem = gen.generate(difficulty=0.5, _rng=random.Random(42))
    """
    # Map stage IDs to their configurations
    configs = {
        "2.1": ADDITION_2A_CONFIG,
        "2.6": ADDITION_2F_CONFIG,
        "2.8": ADDITION_2H_CONFIG,
    }

    if stage_id not in configs:
        valid_stages = ", ".join(configs.keys())
        raise ValueError(
            f"Invalid addition stage_id '{stage_id}'. "
            f"Valid stages: {valid_stages}"
        )

    config = configs[stage_id]
    strategy = CarryPatternStrategy()

    return AdditionGenerator(stage_id, config, strategy)


# =============================================================================
# Generator Registration
# =============================================================================
# Generators are now registered under the original names, replacing the
# deprecated implementations in substage_basic.py. The override=True flag
# ensures these take precedence over any existing registrations.


@GeneratorRegistry.register("addition_substage_2a", override=True)
class Addition2aV2(AdditionGenerator):
    """Addition generator for Stage 2a (1-2 digits) - v2 implementation.

    Replaces the deprecated AdditionSubstage2a from substage_basic.py.
    """

    def __init__(self):
        """Initialize with Stage 2a configuration."""
        super().__init__("2.1", ADDITION_2A_CONFIG, CarryPatternStrategy())


@GeneratorRegistry.register("addition_3digit_2f", override=True)
class Addition2fV2(AdditionGenerator):
    """Addition generator for Stage 2f (3 digits) - v2 implementation.

    Replaces the deprecated Addition3Digit2f from substage_basic.py.
    """

    def __init__(self):
        """Initialize with Stage 2f configuration."""
        super().__init__("2.6", ADDITION_2F_CONFIG, CarryPatternStrategy())


@GeneratorRegistry.register("addition_4digit_2h", override=True)
class Addition2hV2(AdditionGenerator):
    """Addition generator for Stage 2h (4 digits) - v2 implementation.

    Replaces the deprecated Addition4Digit2h from substage_basic.py.
    """

    def __init__(self):
        """Initialize with Stage 2h configuration."""
        super().__init__("2.8", ADDITION_2H_CONFIG, CarryPatternStrategy())
