"""
Modulus generator (v2 refactored architecture).

This module implements the ModulusGenerator for Stage 2e (1-2 digit modulus).
It extends BinaryOpGenerator with modulus-specific logic.

Key features:
- Ensures divisor (b) != 0
- Ensures dividend >= divisor for meaningful modulus
- Uses ModulusDecomposeStrategy for reasoning steps
- Supports symbol spinning (mod, %, \\mod)

Example:
    >>> from olympiad_data.generators.arithmetic.modulus_v2 import ModulusGenerator
    >>> from olympiad_data.generators.config.arithmetic_stages import MODULUS_2E_CONFIG
    >>> from olympiad_data.generators.reasoning.arithmetic import ModulusDecomposeStrategy
    >>>
    >>> gen = ModulusGenerator(MODULUS_2E_CONFIG, ModulusDecomposeStrategy())
    >>> problem = gen.generate(difficulty=0.5, _rng=random.Random(42))
"""

import random
from typing import Any, Dict, Optional, Tuple

from olympiad_data.core.symbol_spin import spin_mod, SCRATCH_MOD
from olympiad_data.generators.arithmetic.binary_op import BinaryOpGenerator
from olympiad_data.generators.base import Problem, ReasoningStep
from olympiad_data.core.digit_format import format_answer


class ModulusGenerator(BinaryOpGenerator):
    """
    Generator for modulus problems (a mod b).

    Extends BinaryOpGenerator with modulus-specific constraints:
    - Ensures b (divisor) >= 2 (avoiding division by zero/one)
    - Ensures a (dividend) > b for meaningful modulus results
    - Computes quotient for reasoning steps

    Configuration via MODULUS_2E_CONFIG defines:
    - Shape matrix: (2,2), (2,1), (1,1) - non-commutative
    - Difficulty tiers: Maps to dividend/divisor ranges
    - Reasoning strategy: ModulusDecomposeStrategy
    """

    def _compute(self, a: int, b: int) -> int:
        """
        Compute the modulus result.

        Args:
            a: Dividend
            b: Divisor (must be > 0)

        Returns:
            a % b
        """
        return a % b

    def _get_symbol(self, rng: random.Random) -> str:
        """
        Get the modulus symbol for the question template.

        Uses symbol spinning for varied representations:
        - mod (textual)
        - % (percentage-like)
        - \\mod (LaTeX)

        Args:
            rng: Random number generator for symbol selection

        Returns:
            LaTeX-formatted modulus symbol
        """
        return spin_mod(rng)

    def _get_scratchpad_symbol(self) -> str:
        """
        Get the fixed modulus symbol for reasoning steps.

        Returns:
            Fixed "mod" symbol for consistent scratchpad notation
        """
        return SCRATCH_MOD

    def _generate_operand(
        self,
        digit_count: int,
        params: Dict[str, Any],
        rng: random.Random,
    ) -> int:
        """
        Generate a random operand respecting modulus-specific constraints.

        For modulus, we use the difficulty params to generate operands
        within the dividend/divisor ranges rather than generic digit-based ranges.

        Args:
            digit_count: Exact number of digits for the operand (used for shape validation)
            params: Difficulty parameters with dividend_min/max, divisor_min/max
            rng: Random number generator

        Returns:
            A random integer respecting constraints
        """
        # This is overridden in generate() to use dividend/divisor ranges
        # Keep the parent implementation as fallback
        return super()._generate_operand(digit_count, params, rng)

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
        Generate a modulus problem with special constraints.

        Overrides BinaryOpGenerator.generate() to:
        1. Use dividend/divisor params instead of generic digit ranges
        2. Ensure divisor >= 2
        3. Ensure dividend > divisor
        4. Compute quotient for reasoning steps

        Args:
            problem_type: Ignored (single type per generator)
            difficulty: Difficulty level 0.0-1.0
            max_digits: Legacy parameter (ignored)
            min_digits: Legacy parameter (ignored)
            operand_shape: Explicit shape to use (overrides matrix sampling)
            commute: Ignored (modulus is non-commutative)
            _rng: Random number generator for reproducibility

        Returns:
            A Problem instance with modulus question and solution
        """
        rng = _rng if _rng is not None else random.Random()

        # Get shape from matrix (modulus is non-commutative, so no commutation)
        if operand_shape is not None:
            shape = operand_shape
        else:
            shape, _ = self._get_next_shape_variant(rng)

        # Get difficulty parameters
        params = self._config.get_params_for_difficulty(difficulty)

        # Generate divisor (b) first - must be >= 2
        divisor_min = max(2, params["divisor_min"])
        divisor_max = params["divisor_max"]
        divisor = rng.randint(divisor_min, divisor_max)

        # Generate dividend (a) - must be > divisor for meaningful modulus
        dividend_min = max(divisor + 1, params["dividend_min"])
        dividend_max = params["dividend_max"]

        # Ensure dividend_min <= dividend_max
        if dividend_min > dividend_max:
            dividend_min = divisor + 1
            dividend_max = max(dividend_min, params["dividend_max"])

        dividend = rng.randint(dividend_min, dividend_max)

        # Compute result and quotient
        result = dividend % divisor
        quotient = dividend // divisor

        # Build problem data for reasoning strategy
        # ModulusDecomposeStrategy expects: dividend, divisor, result, quotient
        problem_data = {
            "dividend": dividend,
            "divisor": divisor,
            "result": result,
            "quotient": quotient,
            "a": dividend,  # For compatibility with BinaryOpGenerator
            "b": divisor,
            "commuted": False,
        }

        # Generate reasoning steps
        steps = self._strategy.generate_steps(problem_data)

        # Format answer
        formatted_answer = format_answer(result)

        # Get symbol for question
        symbol = self._get_symbol(rng)

        # Build question template
        question_template = f"{{{{COMPUTE_QUERY}}}} ${dividend} {symbol} {divisor}$?"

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

    def validate(self, problem: Problem) -> bool:
        """
        Validate the modulus result.

        Checks that:
        1. numeric_answer exists
        2. Result is non-negative
        3. Result is less than maximum divisor

        Args:
            problem: The Problem to validate

        Returns:
            True if valid, False otherwise
        """
        if problem.numeric_answer is None:
            return False

        # Result should be non-negative and less than max divisor (15)
        return 0 <= problem.numeric_answer < 15


# =============================================================================
# Factory and Registration
# =============================================================================

def create_modulus_2e_generator() -> ModulusGenerator:
    """
    Create a ModulusGenerator for Stage 2e.

    Returns:
        Configured ModulusGenerator instance
    """
    from olympiad_data.generators.config.arithmetic_stages import MODULUS_2E_CONFIG
    from olympiad_data.generators.reasoning.arithmetic import ModulusDecomposeStrategy

    return ModulusGenerator(
        stage_id="2.5",
        config=MODULUS_2E_CONFIG,
        reasoning_strategy=ModulusDecomposeStrategy(),
    )


# Create a concrete class for registration (registry needs a class, not a factory)
class ModulusGenerator2e(ModulusGenerator):
    """Concrete ModulusGenerator for Stage 2e (for registry)."""

    def __init__(self):
        """Initialize with Stage 2e configuration."""
        from olympiad_data.generators.config.arithmetic_stages import MODULUS_2E_CONFIG
        from olympiad_data.generators.reasoning.arithmetic import ModulusDecomposeStrategy

        super().__init__(
            stage_id="2.5",
            config=MODULUS_2E_CONFIG,
            reasoning_strategy=ModulusDecomposeStrategy(),
        )


# Register the generator
from olympiad_data.generators.registry import GeneratorRegistry


@GeneratorRegistry.register("modulus_substage_2e", override=True)
class _ModulusGenerator2e(ModulusGenerator2e):
    """Registered modulus generator v2 for Stage 2e (replaces original)."""
    pass


__all__ = [
    "ModulusGenerator",
    "ModulusGenerator2e",
    "create_modulus_2e_generator",
]
