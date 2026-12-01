"""
Format-only generators for Stage 1: Pure formatting templates.

This module provides the FormatOnlyGenerator which produces problems
that teach only the output format structure with no actual math operations.
The model learns:
- Scratch pad tokens: <S>step1|step2</S>
- Answer tokens: <A>digits|formatted</A>
- Pipe-separated digit representation
- Comma formatting for large numbers

The goal is format memorization before introducing math complexity.

Example problems:
- "Format the number 5" -> <S>5</S> <A>5\\n5</A>
- "Format the number 42" -> <S>4|2</S> <A>4|2\\n42</A>
- "Format 1000" -> <S>1|0|0|0</S> <A>1|0|0|0\\n1,000</A>
"""

import random
from typing import Any, Dict, List, Optional, Tuple

from olympiad_data.generators.base import (
    Domain,
    Problem,
    ProblemGenerator,
    ReasoningStep,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.core.digit_format import (
    to_pipe_format,
    to_comma_format,
    format_answer,
    count_digits,
)


# Spin slot for format queries
FORMAT_QUERY: List[str] = [
    "Format the number",
    "Write",
    "Express",
    "Display",
    "Show the format of",
    "Convert to format",
    "Present",
    "Format",
    "Represent",
    "Output",
]


@GeneratorRegistry.register("format_only")
class FormatOnlyGenerator(ProblemGenerator):
    """
    Generator for Stage 1: Pure formatting templates.

    No actual math - just format memorization.

    This generator produces problems where the only task is to format
    a given number according to the standard output structure. This
    establishes the foundation for more complex problems.

    Problem Types:
        - format_single: Single digit (1-9)
        - format_double: Double digit (10-99)
        - format_triple: Triple digit (100-999)
        - format_quad: 4 digits (1000-9999)
        - format_quint: 5 digits (10000-99999)
        - format_hex: 6 digits (100000-999999)

    Difficulty Controls:
        - 0.0-0.2: single only
        - 0.2-0.4: single + double
        - 0.4-0.6: up to triple
        - 0.6-0.8: up to quad
        - 0.8-1.0: all formats

    Examples:
        >>> gen = FormatOnlyGenerator()
        >>> problem = gen.generate(difficulty=0.1)
        >>> # Returns a single-digit formatting problem
        >>> problem = gen.generate(difficulty=0.9)
        >>> # May return any digit count up to 6

    Attributes:
        stage: Always returns 1 (foundational stage)
        domain: Returns Domain.ARITHMETIC (formatting is arithmetic-adjacent)
        problem_types: List of supported format types
    """

    # Problem type definitions with ranges
    _TYPE_RANGES: Dict[str, Tuple[int, int]] = {
        "format_single": (1, 9),
        "format_double": (10, 99),
        "format_triple": (100, 999),
        "format_quad": (1000, 9999),
        "format_quint": (10000, 99999),
        "format_hex": (100000, 999999),
    }

    # Difficulty thresholds for which types are available
    _DIFFICULTY_THRESHOLDS: List[Tuple[float, List[str]]] = [
        (0.2, ["format_single"]),
        (0.4, ["format_single", "format_double"]),
        (0.6, ["format_single", "format_double", "format_triple"]),
        (0.8, ["format_single", "format_double", "format_triple", "format_quad"]),
        (1.0, ["format_single", "format_double", "format_triple", "format_quad", "format_quint", "format_hex"]),
    ]

    @property
    def stage(self) -> int:
        """Return curriculum stage 1 (foundational)."""
        return 1

    @property
    def domain(self) -> Domain:
        """Return FORMATTING domain (pure format learning)."""
        return Domain.FORMATTING

    @property
    def problem_types(self) -> List[str]:
        """Return all supported format problem types."""
        return list(self._TYPE_RANGES.keys())

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        **kwargs,
    ) -> Problem:
        """
        Generate a format-only problem.

        Args:
            problem_type: Specific problem type to generate. If None,
                randomly select from types available at the given difficulty.
            difficulty: Difficulty within stage, 0.0 (easiest) to 1.0 (hardest).
                Controls which digit counts are available.

        Returns:
            A frozen Problem instance ready for word spinning.

        Raises:
            ValueError: If problem_type is not in self.problem_types.

        Example:
            >>> gen = FormatOnlyGenerator()
            >>> problem = gen.generate(difficulty=0.5)
            >>> print(problem.question_template)
            '{{FORMAT_QUERY}} $123$?'
        """
        # Draw from the caller's rng. These generators previously used the global
        # `random` module while accepting (and silently discarding) `_rng`, so a
        # seeded draw was not reproducible and neither was a shard.
        rng = kwargs.get("_rng", random)

        # Validate problem_type if specified
        if problem_type is not None and problem_type not in self._TYPE_RANGES:
            raise ValueError(
                f"Invalid problem_type '{problem_type}'. "
                f"Valid types: {list(self._TYPE_RANGES.keys())}"
            )

        # Determine available types based on difficulty
        available_types = self._get_types_for_difficulty(difficulty)

        # If specific type requested, validate it's available at this difficulty
        if problem_type is not None:
            if problem_type not in available_types:
                # Allow it anyway but maybe use a type that matches difficulty
                pass
            actual_type = problem_type
        else:
            actual_type = rng.choice(available_types)

        # Generate the number based on type
        min_val, max_val = self._TYPE_RANGES[actual_type]
        n = rng.randint(min_val, max_val)

        # Build problem data
        problem_data = {
            "n": n,
            "problem_type": actual_type,
        }

        # Generate reasoning steps
        steps = self.generate_reasoning(problem_data)

        # Build answer using the digit_format utilities
        answer = format_answer(n)

        # Build question with spin slot
        question_template = f"{{{{FORMAT_QUERY}}}} ${n}$?"

        return Problem(
            question_template=question_template,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=actual_type,
            difficulty=difficulty,
            spin_slots={"FORMAT_QUERY": "FORMAT_QUERY"},
            numeric_answer=float(n),
        )

    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """
        Generate reasoning steps for a format-only problem.

        For format problems, reasoning is minimal - just show the formatted output.
        The scratch pad shows the pipe-separated representation.

        Args:
            problem_data: Dictionary with keys:
                - n: The number to format
                - problem_type: The type of format problem

        Returns:
            Tuple of ReasoningStep objects (typically just one step).

        Example:
            >>> gen = FormatOnlyGenerator()
            >>> steps = gen.generate_reasoning({"n": 42, "problem_type": "format_double"})
            >>> print(steps[0].content)
            '4|2'
        """
        n = problem_data["n"]
        pipe_format = to_pipe_format(n)

        # For format-only problems, reasoning is minimal
        # Just show the pipe-formatted number as the reasoning "step"
        return (
            ReasoningStep(
                content=pipe_format,
                operation="format",
                justification="digit separation",
            ),
        )

    def _get_types_for_difficulty(self, difficulty: float) -> List[str]:
        """
        Get available problem types for a given difficulty level.

        Args:
            difficulty: Difficulty level from 0.0 to 1.0.

        Returns:
            List of available problem type strings.
        """
        # Clamp difficulty to valid range
        difficulty = max(0.0, min(1.0, difficulty))

        # Find the appropriate types for this difficulty
        for threshold, types in self._DIFFICULTY_THRESHOLDS:
            if difficulty <= threshold:
                return types

        # Fallback to all types (should not reach here)
        return list(self._TYPE_RANGES.keys())

    def get_difficulty_params(self, difficulty: float) -> Dict[str, Any]:
        """
        Convert difficulty level to generation parameters.

        Args:
            difficulty: Normalized difficulty (0.0 to 1.0).

        Returns:
            Dictionary with:
                - available_types: List of types available at this difficulty
                - max_digits: Maximum number of digits at this difficulty
        """
        available_types = self._get_types_for_difficulty(difficulty)
        max_digits = len(available_types)  # Rough proxy

        return {
            "difficulty": difficulty,
            "available_types": available_types,
            "max_digits": max_digits,
        }

    def validate(self, problem: Problem) -> bool:
        """
        Validate that a format-only problem is correct.

        Checks:
            - Answer is non-empty
            - Answer contains the expected format_answer output
            - Numeric answer is non-negative

        Args:
            problem: The Problem instance to validate.

        Returns:
            True if valid, False otherwise.
        """
        if not problem.answer:
            return False

        if problem.numeric_answer is None or problem.numeric_answer < 0:
            return False

        # Check that answer matches expected format_answer output
        n = int(problem.numeric_answer)
        expected_answer = format_answer(n)

        return problem.answer == expected_answer


# Register the FORMAT_QUERY phrase bank for word spinning
# This allows the generator's spin_slots to be resolved
def get_format_query_bank() -> Dict[str, List[str]]:
    """
    Get the FORMAT_QUERY phrase bank for word spinner registration.

    Returns:
        Dictionary suitable for adding to phrase banks.

    Example:
        >>> from olympiad_data.generators.formatting.format_only import get_format_query_bank
        >>> banks = get_format_query_bank()
        >>> banks["FORMAT_QUERY"]
        ['Format the number', 'Write', 'Express', ...]
    """
    return {"FORMAT_QUERY": FORMAT_QUERY}


__all__ = [
    "FormatOnlyGenerator",
    "FORMAT_QUERY",
    "get_format_query_bank",
]
