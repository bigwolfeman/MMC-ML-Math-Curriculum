#!/usr/bin/env python3
"""
Abstract base class for problem generators in the olympiad_data library.

This module defines the ProblemGenerator abstract base class that all domain-specific
generators must inherit from. It follows the plugin architecture pattern similar to
MORPHeus DomainPlugin, enabling extensible problem generation across mathematical domains.

Design Principles:
- Separation of concerns: Generation, reasoning, and validation are distinct methods
- Immutable data flow: Generators produce frozen Problem instances
- Registry compatibility: All generators work with GeneratorRegistry
- Verifiable output: Every generated problem can be mathematically validated
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import (
    Dict,
    Iterator,
    List,
    Optional,
    Tuple,
    Any,
)


# Import Domain from core/types to ensure single source of truth
# (Previously duplicated here, causing enum comparison issues)
from olympiad_data.core.types import Domain
from olympiad_data.core.constants import normalize_generation_difficulty


@dataclass(frozen=True)
class ReasoningStep:
    """
    An immutable reasoning step in a problem solution.

    Each step represents a single logical operation or transformation
    in the solution process. Steps are designed to be verifiable and
    can include justifications referencing mathematical theorems.

    Attributes:
        content: LaTeX-formatted mathematical content of the step.
        operation: Optional description of what operation was performed
                   (e.g., "add", "factor", "substitute").
        justification: Optional justification for the step, typically
                       a theorem name or property (e.g., "distributive property").

    Example:
        >>> step = ReasoningStep(
        ...     content="$= (x + 3)(x - 2)$",
        ...     operation="factor",
        ...     justification="factoring quadratic"
        ... )
    """
    content: str
    operation: Optional[str] = None
    justification: Optional[str] = None


@dataclass(frozen=True)
class Problem:
    """
    An immutable problem before word spinning.

    Problem instances are frozen dataclasses that represent a complete
    mathematical problem with its solution. They are designed for the
    immutable data flow: Problem -> SpunProblem -> FormattedProblem.

    Attributes:
        question_template: Question text with {{SLOT}} markers for word spinning.
        steps: Immutable tuple of ReasoningStep instances forming the solution.
        answer: Raw answer value (no boxing or special notation).
        stage: Curriculum stage this problem is designed for.
        domain: Mathematical domain classification.
        problem_type: Specific type identifier (e.g., "single_digit_addition").
        difficulty: Deprecated metadata field, normalized to the canonical
            runtime generation difficulty.
        spin_slots: Mapping of slot names to phrase bank categories.
        numeric_answer: Optional float representation for numeric grading.
        symbolic_answer: Optional sympy expression string for symbolic grading.
        cert_payload: Optional out-of-band certification payload (e.g. the
            ``b64:``-encoded verifier JSON) carried for the certification oracle
            only. This field is NEVER rendered into the supervised trace/question
            text (the formatter emits only question/steps/answer), so it keeps
            machine-verification data out of the training target while still
            reaching the oracle, which receives the live Problem object.

    Example:
        >>> problem = Problem(
        ...     question_template="{{COMPUTE_QUERY}} $7 + 5$?",
        ...     steps=(ReasoningStep(content="$7 + 5$"), ReasoningStep(content="$= 12$")),
        ...     answer="12",
        ...     stage=1,
        ...     domain=Domain.ARITHMETIC,
        ...     problem_type="single_digit_addition",
        ...     difficulty=0.5,
        ...     spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        ...     numeric_answer=12.0,
        ... )
    """
    question_template: str
    steps: Tuple[ReasoningStep, ...]
    answer: str
    stage: int
    domain: Domain
    problem_type: str
    difficulty: float
    spin_slots: Dict[str, str] = field(default_factory=dict)
    numeric_answer: Optional[float] = None
    symbolic_answer: Optional[str] = None
    cert_payload: Optional[str] = None

    def __post_init__(self) -> None:
        """Normalize deprecated difficulty metadata at construction time."""
        object.__setattr__(
            self,
            "difficulty",
            normalize_generation_difficulty(self.difficulty),
        )


class ProblemGenerator(ABC):
    """
    Abstract base class for all problem generators.

    ProblemGenerator defines the interface that all domain-specific generators
    must implement. It follows the plugin architecture pattern, enabling:

    - Easy registration with GeneratorRegistry via decorator
    - Consistent interface across all mathematical domains
    - Separation of problem generation and reasoning trace generation
    - Default implementations for batch generation and validation

    Subclasses must implement:
    - stage: Curriculum stage the generator serves
    - domain: Mathematical domain classification
    - problem_types: List of problem types the generator can produce
    - generate(): Create a single problem
    - generate_reasoning(): Create reasoning steps for problem data

    Subclasses may override:
    - generate_batch(): Batch problem generation (has default)
    - validate(): Problem validation (has default that returns True)
    - get_difficulty_params(): Convert difficulty to generation parameters

    Example:
        >>> @GeneratorRegistry.register("my_addition")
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
        ...     def problem_types(self) -> List[str]:
        ...         return ["my_addition"]
        ...
        ...     def generate(self, problem_type=None, difficulty=0.5):
        ...         # Implementation here
        ...         pass
        ...
        ...     def generate_reasoning(self, problem_data):
        ...         # Implementation here
        ...         pass

    Design Notes:
        - All properties use @property decorator for clean access
        - Abstract methods are marked with @abstractmethod
        - Default implementations provided where appropriate
        - Type hints on all methods for IDE support and validation
    """

    @property
    @abstractmethod
    def stage(self) -> int:
        """
        Curriculum stage this generator serves.

        Stages represent progressive difficulty levels in the curriculum:
        - Stage 1: Single-digit arithmetic
        - Stage 2: Multi-digit arithmetic
        - Stage 3: Fractions & decimals
        - Stage 4: Pre-algebra
        - Stage 5: Algebra I
        - Stage 6: Algebra
        - Stage 7: Algebraic strategy bridge
        - Stage 8: Number theory strategy
        - Stage 9: Geometry
        - Stage 10: AMC level
        - Stage 11: AIME level

        Returns:
            int: Stage number.
        """
        pass

    @property
    @abstractmethod
    def domain(self) -> Domain:
        """
        Mathematical domain this generator covers.

        The domain determines which vocabulary tiers are required
        and how problems are categorized in the curriculum.

        Returns:
            Domain: The mathematical domain enum value.
        """
        pass

    @property
    @abstractmethod
    def problem_types(self) -> List[str]:
        """
        List of problem types this generator can produce.

        Problem types are specific categories within a domain.
        For example, an arithmetic generator might support:
        - "single_digit_addition"
        - "multi_digit_addition"
        - "carrying_addition"

        Returns:
            List[str]: List of supported problem type identifiers.
        """
        pass

    @abstractmethod
    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
    ) -> Problem:
        """
        Generate a single problem.

        This is the core generation method. Implementations should:
        1. Generate random parameters based on difficulty
        2. Compute the mathematical answer
        3. Generate reasoning steps via generate_reasoning()
        4. Return a frozen Problem instance

        Args:
            problem_type: Specific problem type to generate. If None,
                          randomly select from available problem_types.
            difficulty: Difficulty within the stage, 0.0 (easiest) to 1.0 (hardest).
                        This controls parameter ranges, not fundamental complexity.
            max_digits: Optional maximum digits for operands (from stage config).
            min_digits: Optional minimum digits for operands (from stage config).

        Returns:
            Problem: A frozen Problem instance ready for word spinning.

        Raises:
            ValueError: If problem_type is not in self.problem_types.

        Example:
            >>> gen = SingleDigitAdditionGenerator()
            >>> problem = gen.generate(difficulty=0.8)
            >>> print(problem.answer)  # e.g., "17" (from 8 + 9)
        """
        pass

    @abstractmethod
    def generate_reasoning(
        self,
        problem_data: Dict[str, Any],
    ) -> Tuple[ReasoningStep, ...]:
        """
        Generate reasoning steps for given problem data.

        This method creates the scratch pad reasoning trace that shows
        the step-by-step solution process. Each step should be:
        - Mathematically correct
        - Logically following from the previous step
        - Formatted in LaTeX

        Args:
            problem_data: Dictionary containing all values needed to
                          construct the reasoning trace. Keys depend on
                          the specific generator (e.g., {"a": 7, "b": 5, "result": 12}).

        Returns:
            Tuple[ReasoningStep, ...]: Immutable tuple of reasoning steps.

        Example:
            >>> gen = SingleDigitAdditionGenerator()
            >>> steps = gen.generate_reasoning({"a": 7, "b": 5, "result": 12})
            >>> print(steps[0].content)  # "$7 + 5$"
            >>> print(steps[1].content)  # "$= 12$"
        """
        pass

    def generate_batch(
        self,
        n: int,
        problem_type: Optional[str] = None,
        difficulty: float = 0.5,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
    ) -> Iterator[Problem]:
        """
        Generate multiple problems.

        Default implementation yields n problems by calling generate()
        repeatedly. Subclasses may override for efficiency (e.g., to
        generate unique problems without duplicates).

        Args:
            n: Number of problems to generate.
            problem_type: Specific problem type, or None for random selection.
            difficulty: Difficulty level for all generated problems.
            max_digits: Optional maximum digits for operands (from stage config).
            min_digits: Optional minimum digits for operands (from stage config).

        Yields:
            Problem: Generated problem instances.

        Example:
            >>> gen = AdditionGenerator()
            >>> for problem in gen.generate_batch(10, difficulty=0.7):
            ...     print(problem.answer)
        """
        for _ in range(n):
            yield self.generate(
                problem_type=problem_type,
                difficulty=difficulty,
                max_digits=max_digits,
                min_digits=min_digits,
            )

    def validate(self, problem: Problem) -> bool:
        """
        Validate that a problem is mathematically correct.

        Default implementation returns True. Subclasses should override
        to perform actual validation, such as:
        - Verifying the answer is correct for the question
        - Checking that reasoning steps are valid
        - Ensuring difficulty is appropriate for the stage

        Args:
            problem: The Problem instance to validate.

        Returns:
            bool: True if the problem is valid, False otherwise.

        Example:
            >>> gen = AdditionGenerator()
            >>> problem = gen.generate()
            >>> assert gen.validate(problem)
        """
        return True

    def get_difficulty_params(
        self,
        difficulty: float,
    ) -> Dict[str, Any]:
        """
        Convert difficulty level to generation parameters.

        Helper method that maps the normalized 0.0-1.0 difficulty
        to specific parameter ranges. Subclasses may override to
        customize difficulty scaling.

        Default implementation returns the difficulty unchanged.

        Args:
            difficulty: Normalized difficulty (0.0 to 1.0).

        Returns:
            Dict[str, Any]: Parameters for problem generation.

        Example:
            >>> gen = AdditionGenerator()
            >>> params = gen.get_difficulty_params(0.8)
            >>> # Might return {"min_value": 50, "max_value": 100}
        """
        return {"difficulty": normalize_generation_difficulty(difficulty)}


__all__ = [
    "Domain",
    "ReasoningStep",
    "Problem",
    "ProblemGenerator",
]
