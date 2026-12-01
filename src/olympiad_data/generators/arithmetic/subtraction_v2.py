"""
Subtraction generator v2 using BinaryOpGenerator base class.

This module provides the SubtractionGenerator class that implements
subtraction with the refactored config-driven architecture.

Key features:
- Uses BinaryOpGenerator base class for shape matrix iteration
- Config-driven via StageConfig (from arithmetic_stages.py)
- BorrowPatternStrategy for reasoning steps
- Non-commutative (is_commutative=False) to ensure a >= b
- Deterministic generation with _rng parameter

Example:
    >>> from olympiad_data.generators.config.arithmetic_stages import SUBTRACTION_2B_CONFIG
    >>> from olympiad_data.generators.reasoning.arithmetic import BorrowPatternStrategy
    >>>
    >>> generator = SubtractionGenerator(
    ...     stage_id="2b",
    ...     config=SUBTRACTION_2B_CONFIG,
    ...     reasoning_strategy=BorrowPatternStrategy(),
    ... )
    >>> problem = generator.generate(difficulty=0.5, _rng=random.Random(42))
"""

from __future__ import annotations

import random
from typing import TYPE_CHECKING, Optional

from olympiad_data.generators.arithmetic.binary_op import BinaryOpGenerator
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.base import Problem
from olympiad_data.core.symbol_spin import spin_minus, SCRATCH_MINUS
from olympiad_data.core.digit_format import format_answer

if TYPE_CHECKING:
    from olympiad_data.generators.config.types import StageConfig, OperandShape
    from olympiad_data.generators.reasoning import ReasoningStrategy


__all__ = [
    "SubtractionGenerator",
    "Subtraction2bV2",
    "Subtraction2gV2",
    "Subtraction2iV2",
    "create_subtraction_2b_v2",
    "create_subtraction_2g_v2",
    "create_subtraction_2i_v2",
]


class SubtractionGenerator(BinaryOpGenerator):
    """
    Generator for subtraction problems using config-driven architecture.

    Extends BinaryOpGenerator to provide subtraction-specific behavior:
    - _compute(a, b): Returns a - b
    - _get_symbol(rng): Returns varied minus symbols using spin_minus
    - _get_scratchpad_symbol(): Returns fixed SCRATCH_MINUS for reasoning

    The base class handles:
    - Shape matrix iteration for deterministic coverage
    - Commutation control (disabled for subtraction via is_commutative=False)
    - RNG threading for reproducibility
    - Difficulty tier parameter mapping

    Non-commutative constraint ensures a >= b to avoid negative results.
    The generate() method in the base class will never swap operands when
    is_commutative=False in the config.

    Example:
        >>> from olympiad_data.generators.config.arithmetic_stages import SUBTRACTION_2B_CONFIG
        >>> from olympiad_data.generators.reasoning.arithmetic import BorrowPatternStrategy
        >>>
        >>> gen = SubtractionGenerator("2b", SUBTRACTION_2B_CONFIG, BorrowPatternStrategy())
        >>> problem = gen.generate(difficulty=0.5, _rng=random.Random(42))
        >>> problem.numeric_answer >= 0  # Always non-negative
        True
    """

    def _compute(self, a: int, b: int) -> int:
        """
        Compute subtraction result.

        Args:
            a: Minuend (first operand)
            b: Subtrahend (second operand)

        Returns:
            a - b (guaranteed non-negative due to is_commutative=False)
        """
        return a - b

    def _get_symbol(self, rng: random.Random) -> str:
        """
        Get varied minus symbol for question template.

        Uses spin_minus() to provide symbol variation across different
        representations (-, \\-, −).

        Args:
            rng: Random number generator for symbol selection

        Returns:
            Varied minus symbol (LaTeX or UTF-8)
        """
        return spin_minus(rng)

    def _get_scratchpad_symbol(self) -> str:
        """
        Get fixed minus symbol for reasoning steps.

        Returns SCRATCH_MINUS (−) for consistent scratchpad notation
        across all reasoning steps.

        Returns:
            Fixed UTF-8 minus symbol: "−"
        """
        return SCRATCH_MINUS

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        operand_shape: Optional["OperandShape"] = None,
        commute: Optional[bool] = None,
        _rng: Optional[random.Random] = None,
    ) -> Problem:
        """
        Generate a subtraction problem ensuring a >= b.

        Overrides base class to ensure a >= b for non-negative results.
        The base class generates a and b independently based on shape,
        which can result in a < b. We swap them if needed.

        Args:
            problem_type: Ignored (single type per generator)
            difficulty: Difficulty level 0.0-1.0
            max_digits: Legacy parameter (ignored if operand_shape provided)
            min_digits: Legacy parameter (ignored if operand_shape provided)
            operand_shape: Explicit shape to use (overrides matrix sampling)
            commute: Force commutation True/False (None = use shape matrix)
            _rng: Random number generator for reproducibility

        Returns:
            Problem instance with a >= b guaranteed (numeric_answer >= 0)
        """
        rng = _rng if _rng is not None else random.Random()

        # Get shape: explicit, or sample from matrix
        if operand_shape is not None:
            shape = operand_shape
            is_commuted = commute if commute is not None else False
        else:
            shape, is_commuted = self._get_next_shape_variant(rng)
            if commute is not None:
                is_commuted = commute

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)

        # Generate operands respecting shape
        a = self._generate_operand(shape.a_digits, params, rng)
        b = self._generate_operand(shape.b_digits, params, rng)

        # CRITICAL: Ensure a >= b to avoid negative results
        # The config has is_commutative=False, but the base class
        # generates a and b independently. We swap if needed.
        if a < b:
            a, b = b, a

        # Compute result (now guaranteed non-negative)
        result = self._compute(a, b)

        # Build problem data for reasoning strategy
        problem_data = {
            "a": a,
            "b": b,
            "result": result,
            "commuted": False,  # We may have swapped, but not "commuted" semantically
        }

        # Generate reasoning steps
        steps = self._strategy.generate_steps(problem_data)

        # Format answer
        formatted_answer = format_answer(result)

        # Get symbol for question
        symbol = self._get_symbol(rng)

        # Build question template
        question_template = f"{{{{COMPUTE_QUERY}}}} ${a} {symbol} {b}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=formatted_answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )


# =============================================================================
# Factory Functions
# =============================================================================


def create_subtraction_2b_v2() -> SubtractionGenerator:
    """
    Create subtraction generator for stage 2b (1-2 digits).

    Returns:
        SubtractionGenerator configured for 1-2 digit subtraction
    """
    from olympiad_data.generators.config.arithmetic_stages import SUBTRACTION_2B_CONFIG
    from olympiad_data.generators.reasoning.arithmetic import BorrowPatternStrategy

    return SubtractionGenerator(
        stage_id="2.2",
        config=SUBTRACTION_2B_CONFIG,
        reasoning_strategy=BorrowPatternStrategy(),
    )


def create_subtraction_2g_v2() -> SubtractionGenerator:
    """
    Create subtraction generator for stage 2g (3 digits).

    Returns:
        SubtractionGenerator configured for 3-digit subtraction
    """
    from olympiad_data.generators.config.arithmetic_stages import SUBTRACTION_2G_CONFIG
    from olympiad_data.generators.reasoning.arithmetic import BorrowPatternStrategy

    return SubtractionGenerator(
        stage_id="2.7",
        config=SUBTRACTION_2G_CONFIG,
        reasoning_strategy=BorrowPatternStrategy(),
    )


def create_subtraction_2i_v2() -> SubtractionGenerator:
    """
    Create subtraction generator for stage 2i (4 digits).

    Returns:
        SubtractionGenerator configured for 4-digit subtraction
    """
    from olympiad_data.generators.config.arithmetic_stages import SUBTRACTION_2I_CONFIG
    from olympiad_data.generators.reasoning.arithmetic import BorrowPatternStrategy

    return SubtractionGenerator(
        stage_id="2.9",
        config=SUBTRACTION_2I_CONFIG,
        reasoning_strategy=BorrowPatternStrategy(),
    )


# =============================================================================
# Registry Registration
# =============================================================================


# Note: GeneratorRegistry expects classes, not instances.
# We create wrapper classes that instantiate with the correct config.


# Register under original names (replacing v1 registrations)
@GeneratorRegistry.register("subtraction_substage_2b", override=True)
class Subtraction2bV2(SubtractionGenerator):
    """Subtraction generator for stage 2b (1-2 digits) - v2 config-driven."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import SUBTRACTION_2B_CONFIG
        from olympiad_data.generators.reasoning.arithmetic import BorrowPatternStrategy

        super().__init__(
            stage_id="2.2",
            config=SUBTRACTION_2B_CONFIG,
            reasoning_strategy=BorrowPatternStrategy(),
        )


@GeneratorRegistry.register("subtraction_3digit_2g", override=True)
class Subtraction2gV2(SubtractionGenerator):
    """Subtraction generator for stage 2g (3 digits) - v2 config-driven."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import SUBTRACTION_2G_CONFIG
        from olympiad_data.generators.reasoning.arithmetic import BorrowPatternStrategy

        super().__init__(
            stage_id="2.7",
            config=SUBTRACTION_2G_CONFIG,
            reasoning_strategy=BorrowPatternStrategy(),
        )


@GeneratorRegistry.register("subtraction_4digit_2i", override=True)
class Subtraction2iV2(SubtractionGenerator):
    """Subtraction generator for stage 2i (4 digits) - v2 config-driven."""

    def __init__(self):
        from olympiad_data.generators.config.arithmetic_stages import SUBTRACTION_2I_CONFIG
        from olympiad_data.generators.reasoning.arithmetic import BorrowPatternStrategy

        super().__init__(
            stage_id="2.9",
            config=SUBTRACTION_2I_CONFIG,
            reasoning_strategy=BorrowPatternStrategy(),
        )
