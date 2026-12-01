"""
Base class for binary operation generators.

This module provides the BinaryOpGenerator abstract base class that handles
common functionality for all a OP b generators:
- Shape matrix iteration for deterministic coverage
- Commutation control for commutative operations
- RNG threading for reproducible generation
- Difficulty tier parameter mapping

Design follows the config-driven architecture where StageConfig defines
the behavior and the generator just executes it.
"""

import random
from abc import abstractmethod
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.generators.base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)
from olympiad_data.core.digit_format import format_answer


class BinaryOpGenerator(ProblemGenerator):
    """
    Abstract base class for parameterized binary operation generators.

    Subclasses implement only the operation-specific logic:
    - _compute(a, b) -> result
    - _get_symbol(rng) -> operation symbol for question
    - _get_scratchpad_symbol() -> fixed symbol for reasoning steps

    Configuration is provided via StageConfig which defines:
    - shape_matrix: All required (a_digits, b_digits) combinations
    - difficulty_tiers: Parameter ranges for difficulty levels
    - reasoning_strategy: Name of the strategy to use

    Example:
        >>> config = StageConfig(
        ...     stage_id="2a",
        ...     shape_matrix=ShapeMatrix(shapes=(...), is_commutative=True),
        ...     ...
        ... )
        >>> gen = AdditionGenerator(config, carry_strategy)
        >>> problem = gen.generate(difficulty=0.5, _rng=random.Random(42))
    """

    def __init__(
        self,
        stage_id: str,
        config: "StageConfig",
        reasoning_strategy: "ReasoningStrategy",
    ):
        """
        Initialize the generator with configuration.

        Args:
            stage_id: String stage identifier (e.g., "2a", "2j")
            config: StageConfig with shape matrix and difficulty tiers
            reasoning_strategy: Strategy object for generating reasoning steps
        """
        super().__init__()
        self._stage_id = stage_id
        self._config = config
        self._strategy = reasoning_strategy
        self._shape_index = 0  # Track position in shape matrix for cycling

    @property
    def stage(self) -> str:
        """Return the stage identifier."""
        return self._stage_id

    @property
    def domain(self) -> Domain:
        """Return the mathematical domain from config."""
        return self._config.domain

    @property
    def problem_types(self) -> List[str]:
        """Return the problem type from config."""
        return [self._config.problem_type]

    @abstractmethod
    def _compute(self, a: int, b: int) -> int:
        """
        Compute the result of the binary operation.

        Args:
            a: First operand
            b: Second operand

        Returns:
            The result of the operation
        """
        pass

    @abstractmethod
    def _get_symbol(self, rng: random.Random) -> str:
        """
        Get the operation symbol for the question template.

        May use RNG for symbol spinning (variant representations).

        Args:
            rng: Random number generator for symbol selection

        Returns:
            LaTeX-formatted operation symbol (e.g., "+", "\\times", "÷")
        """
        pass

    @abstractmethod
    def _get_scratchpad_symbol(self) -> str:
        """
        Get the fixed operation symbol for reasoning steps.

        Returns:
            Fixed UTF-8 symbol (e.g., "+", "×", "÷")
        """
        pass

    def _generate_operand(
        self,
        digit_count: int,
        params: Dict[str, Any],
        rng: random.Random,
    ) -> int:
        """
        Generate a random operand with the specified digit count.

        Args:
            digit_count: Exact number of digits for the operand
            params: Difficulty parameters (may contain constraints)
            rng: Random number generator

        Returns:
            A random integer with exactly digit_count digits
        """
        if digit_count == 1:
            # Single digit: 1-9 (exclude 0 as it's trivial)
            return rng.randint(1, 9)
        else:
            # Multi-digit: 10^(n-1) to 10^n - 1
            min_val = 10 ** (digit_count - 1)
            max_val = (10 ** digit_count) - 1
            return rng.randint(min_val, max_val)

    def _get_next_shape_variant(
        self,
        rng: random.Random,
    ) -> Tuple["OperandShape", bool]:
        """
        Get the next shape variant from the shape matrix.

        Uses weighted selection if weights are specified in the shape matrix,
        otherwise selects uniformly. This ensures proper coverage based on
        the configured distribution.

        Args:
            rng: Random number generator for selection

        Returns:
            Tuple of (OperandShape, is_commuted)
        """
        variants = self._config.get_shape_variants()
        weights = self._config.shape_matrix.get_shape_weights()

        if weights is not None:
            # Weighted selection using random.choices
            idx = rng.choices(range(len(variants)), weights=weights, k=1)[0]
        else:
            # Uniform selection
            idx = rng.randint(0, len(variants) - 1)

        return variants[idx]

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
        Generate a single problem.

        Args:
            problem_type: Ignored (single type per generator)
            difficulty: Difficulty level 0.0-1.0
            max_digits: Legacy parameter (ignored if operand_shape provided)
            min_digits: Legacy parameter (ignored if operand_shape provided)
            operand_shape: Explicit shape to use (overrides matrix sampling)
            commute: Force commutation True/False (None = use shape matrix)
            _rng: Random number generator for reproducibility

        Returns:
            A Problem instance with the generated question and solution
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

        # Apply commutation if needed
        if is_commuted:
            a, b = b, a

        # Compute result
        result = self._compute(a, b)

        # Build problem data for reasoning strategy
        problem_data = {
            "a": a,
            "b": b,
            "result": result,
            "commuted": is_commuted,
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
            stage=self.stage,  # Use generator's stage_id (e.g., "2.12.1")
            domain=self.domain,
            problem_type=self._config.problem_type,
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=float(result),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """
        Generate reasoning steps using the configured strategy.

        This method delegates to the reasoning strategy for actual step generation.

        Args:
            problem_data: Dictionary with a, b, result keys

        Returns:
            Tuple of ReasoningStep instances
        """
        return self._strategy.generate_steps(problem_data)

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """
        Get parameters for the given difficulty level.

        Delegates to the StageConfig's difficulty tier lookup.

        Args:
            difficulty: Difficulty level 0.0-1.0

        Returns:
            Dictionary of parameters for this difficulty
        """
        return self._config.get_params_for_difficulty(difficulty)

    def validate(self, problem: Problem) -> bool:
        """
        Validate the generated problem.

        Default implementation checks numeric_answer exists.
        Subclasses may override for operation-specific validation.

        Args:
            problem: The Problem to validate

        Returns:
            True if valid, False otherwise
        """
        return problem.numeric_answer is not None


# Type hints for forward references
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from olympiad_data.generators.config.types import OperandShape, StageConfig
    from olympiad_data.generators.reasoning import ReasoningStrategy


__all__ = ["BinaryOpGenerator"]
