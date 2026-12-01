"""
olympiad_data.core.types
========================

Core domain types for the olympiad_data library.

This module defines immutable data structures for representing mathematical
problems, reasoning steps, and their various transformations through the
generation pipeline:

    Problem -> SpunProblem -> FormattedProblem -> TokenizedProblem

All problem-related dataclasses use frozen=True for immutability, ensuring
thread safety and preventing accidental mutation during the generation pipeline.

Example:
    >>> from olympiad_data.core.types import Domain, Problem, ReasoningStep
    >>> step = ReasoningStep(content="$7 + 5$", operation="add")
    >>> problem = Problem(
    ...     question_template="{{COMPUTE_QUERY}} $7 + 5$?",
    ...     steps=(step, ReasoningStep(content="$= 12$")),
    ...     answer="12",
    ...     stage=1,
    ...     domain=Domain.ARITHMETIC,
    ...     problem_type="single_digit_addition",
    ...     difficulty=0.5,
    ... )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from olympiad_data.core.constants import normalize_generation_difficulty


__all__ = [
    # Enums
    "Domain",
    # Core dataclasses (pipeline order)
    "ReasoningStep",
    "Problem",
    "SpunProblem",
    "FormattedProblem",
    "TokenizedProblem",
    # Supporting types
    "GenerationStats",
    "VerificationResult",
    "StepVerification",
    "ProblemMetadata",
]


class Domain(Enum):
    """
    Mathematical domain classification for problems.

    Each domain represents a distinct area of mathematics with its own
    problem types, solution strategies, and vocabulary requirements.

    Attributes:
        FORMATTING: Pure format learning (no math content, just structure)
        ARITHMETIC: Basic numerical operations (+, -, *, /)
        FRACTIONS: Fraction and decimal operations
        DECIMALS: Decimal number operations
        ALGEBRA: Algebraic expressions and equations
        NUMBER_THEORY: Divisibility, primes, modular arithmetic
        COMBINATORICS: Counting, permutations, combinations
        GEOMETRY: Shapes, coordinates, measurements
        COMPETITION: Competition-level problems (AMC, AIME)
    """

    FORMATTING = "formatting"
    ARITHMETIC = "arithmetic"
    FRACTIONS = "fractions"
    DECIMALS = "decimals"
    ALGEBRA = "algebra"
    NUMBER_THEORY = "number_theory"
    COMBINATORICS = "combinatorics"
    GEOMETRY = "geometry"
    COMPETITION = "competition"

    def __str__(self) -> str:
        """Return the value for string representation."""
        return self.value

    @classmethod
    def from_string(cls, value: str) -> Domain:
        """
        Create Domain from string value.

        Args:
            value: String representation of domain (e.g., "arithmetic")

        Returns:
            Corresponding Domain enum member

        Raises:
            ValueError: If value doesn't match any domain
        """
        for member in cls:
            if member.value == value.lower():
                return member
        valid = [m.value for m in cls]
        raise ValueError(f"Unknown domain: {value}. Valid domains: {valid}")


@dataclass(frozen=True, slots=True)
class ReasoningStep:
    """
    An immutable reasoning step in a mathematical solution.

    Each step represents a single logical or computational move in solving
    a problem. Steps form a chain that demonstrates the solution process.

    Attributes:
        content: LaTeX-formatted mathematical content of this step
        operation: Optional description of what was done (e.g., "add", "factor")
        justification: Optional reference to theorem or rule applied

    Example:
        >>> step1 = ReasoningStep(content="$7 + 5$")
        >>> step2 = ReasoningStep(
        ...     content="$= 12$",
        ...     operation="add",
        ...     justification="arithmetic"
        ... )

    Note:
        This dataclass is frozen (immutable) and uses slots for memory
        efficiency. Once created, a ReasoningStep cannot be modified.
    """

    content: str
    operation: str | None = None
    justification: str | None = None

    def __post_init__(self) -> None:
        """Validate step content is not empty."""
        if not self.content or not self.content.strip():
            raise ValueError("ReasoningStep content cannot be empty")

    def with_operation(self, operation: str) -> ReasoningStep:
        """
        Create a new step with the specified operation.

        Args:
            operation: Operation description to set

        Returns:
            New ReasoningStep with updated operation
        """
        return ReasoningStep(
            content=self.content,
            operation=operation,
            justification=self.justification,
        )

    def with_justification(self, justification: str) -> ReasoningStep:
        """
        Create a new step with the specified justification.

        Args:
            justification: Justification text to set

        Returns:
            New ReasoningStep with updated justification
        """
        return ReasoningStep(
            content=self.content,
            operation=self.operation,
            justification=justification,
        )


@dataclass(frozen=True, slots=True)
class Problem:
    """
    An immutable problem before word spinning.

    This is the canonical representation of a generated problem, containing
    the template question, reasoning steps, and answer along with metadata
    for curriculum placement and verification.

    Attributes:
        question_template: Question text with {{SLOT}} markers for spinning
        steps: Tuple of ReasoningStep objects (immutable sequence)
        answer: Raw answer value (NO \\boxed{} wrapper or other formatting)
        stage: Curriculum stage number
        domain: Mathematical domain classification
        problem_type: Specific problem type (e.g., "single_digit_addition")
        difficulty: Deprecated metadata field, normalized to the canonical
            runtime generation difficulty.
        spin_slots: Mapping of slot names to phrase bank categories
        numeric_answer: Optional numeric value for grading
        symbolic_answer: Optional symbolic representation for symbolic grading

    Example:
        >>> problem = Problem(
        ...     question_template="{{COMPUTE_QUERY}} $7 + 5$?",
        ...     steps=(
        ...         ReasoningStep(content="$7 + 5$"),
        ...         ReasoningStep(content="$= 12$"),
        ...     ),
        ...     answer="12",
        ...     stage=1,
        ...     domain=Domain.ARITHMETIC,
        ...     problem_type="single_digit_addition",
        ...     difficulty=0.5,
        ...     spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
        ...     numeric_answer=12.0,
        ... )

    Note:
        - The `steps` field uses tuple (not list) for immutability
        - The `answer` field contains the RAW value only
        - `spin_slots` maps template slots to phrase bank categories
    """

    # Required fields (no defaults)
    question_template: str
    steps: tuple[ReasoningStep, ...]
    answer: str
    stage: int
    domain: Domain
    problem_type: str
    difficulty: float

    # Optional fields with defaults
    spin_slots: dict[str, str] = field(default_factory=dict)
    numeric_answer: float | None = None
    symbolic_answer: str | None = None

    def __post_init__(self) -> None:
        """Validate problem constraints."""
        # Validate stage range
        if not 1 <= self.stage <= 18:
            raise ValueError(f"Stage must be 1-18, got {self.stage}")

        # Difficulty is deprecated; preserve the field while freezing runtime
        # generation metadata to the canonical value.
        object.__setattr__(
            self,
            "difficulty",
            normalize_generation_difficulty(self.difficulty),
        )

        # Validate required fields are not empty
        if not self.question_template or not self.question_template.strip():
            raise ValueError("question_template cannot be empty")

        if not self.answer:
            raise ValueError("answer cannot be empty")

        if not self.problem_type or not self.problem_type.strip():
            raise ValueError("problem_type cannot be empty")

        # Validate steps is a tuple (not list)
        if not isinstance(self.steps, tuple):
            raise TypeError(f"steps must be a tuple, got {type(self.steps).__name__}")

        # Validate at least one step
        if len(self.steps) == 0:
            raise ValueError("Problem must have at least one reasoning step")

    @property
    def step_count(self) -> int:
        """Return the number of reasoning steps."""
        return len(self.steps)

    @property
    def has_numeric_answer(self) -> bool:
        """Check if numeric answer is available for grading."""
        return self.numeric_answer is not None

    @property
    def has_symbolic_answer(self) -> bool:
        """Check if symbolic answer is available for grading."""
        return self.symbolic_answer is not None

    def with_spin_slots(self, slots: dict[str, str]) -> Problem:
        """
        Create a new Problem with updated spin slots.

        Args:
            slots: New spin slot mapping

        Returns:
            New Problem with updated spin_slots
        """
        return Problem(
            question_template=self.question_template,
            steps=self.steps,
            answer=self.answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=self.problem_type,
            difficulty=self.difficulty,
            spin_slots=slots,
            numeric_answer=self.numeric_answer,
            symbolic_answer=self.symbolic_answer,
        )


@dataclass(frozen=True, slots=True)
class SpunProblem:
    """
    A problem after word spinning transformation.

    This represents a Problem where all {{SLOT}} markers in the question
    template have been replaced with concrete phrases from the phrase banks.
    The reasoning steps remain unchanged.

    Attributes:
        question: Fully resolved question text (no template markers)
        steps: Tuple of ReasoningStep objects (same as original)
        answer: Raw answer value (same as original)
        original: Reference to the original Problem before spinning

    Example:
        >>> # After spinning "{{COMPUTE_QUERY}} $7 + 5$?"
        >>> spun = SpunProblem(
        ...     question="Calculate $7 + 5$?",
        ...     steps=problem.steps,
        ...     answer="12",
        ...     original=problem,
        ... )

    Note:
        The `original` reference allows tracing back to the unspun problem
        for analysis, debugging, and regeneration with different phrases.
    """

    question: str
    steps: tuple[ReasoningStep, ...]
    answer: str
    original: Problem

    def __post_init__(self) -> None:
        """Validate spun problem constraints."""
        if not self.question or not self.question.strip():
            raise ValueError("question cannot be empty")

        if not self.answer:
            raise ValueError("answer cannot be empty")

        if not isinstance(self.steps, tuple):
            raise TypeError(f"steps must be a tuple, got {type(self.steps).__name__}")

    @property
    def stage(self) -> int:
        """Delegate stage to original problem."""
        return self.original.stage

    @property
    def domain(self) -> Domain:
        """Delegate domain to original problem."""
        return self.original.domain

    @property
    def problem_type(self) -> str:
        """Delegate problem_type to original problem."""
        return self.original.problem_type

    @property
    def difficulty(self) -> float:
        """Delegate difficulty to original problem."""
        return self.original.difficulty

    @property
    def numeric_answer(self) -> float | None:
        """Delegate numeric_answer to original problem."""
        return self.original.numeric_answer

    @property
    def symbolic_answer(self) -> str | None:
        """Delegate symbolic_answer to original problem."""
        return self.original.symbolic_answer

    @property
    def step_count(self) -> int:
        """Return the number of reasoning steps."""
        return len(self.steps)


@dataclass(slots=True)
class FormattedProblem:
    """
    Final formatted string ready for tokenization.

    This represents a SpunProblem that has been formatted with special tokens
    for training. It includes the complete text as well as indices marking
    where different sections begin for loss masking during training.

    The format follows the specification:
        [Question text]
        <|S|>
        <|0|> [Step 0 content]
        <|1|> [Step 1 content]
        ...
        <|/S|>
        <|A|>
        [Raw answer]
        <|/A|>

    Attributes:
        text: Complete formatted text with special tokens
        problem: Reference to the source SpunProblem
        input_end_idx: Character index where question ends
        scratch_start_idx: Character index where scratch pad begins
        answer_start_idx: Character index where answer section begins

    Example:
        >>> formatted = FormattedProblem(
        ...     text="Calculate $7 + 5$?\\n<|S|>\\n<|0|> $7 + 5$\\n<|1|> $= 12$\\n<|/S|>\\n<|A|>\\n12\\n<|/A|>",
        ...     problem=spun_problem,
        ...     input_end_idx=18,
        ...     scratch_start_idx=19,
        ...     answer_start_idx=52,
        ... )

    Note:
        This dataclass is NOT frozen because index fields may be adjusted
        during tokenization to account for token boundaries.
    """

    text: str
    problem: SpunProblem
    input_end_idx: int
    scratch_start_idx: int
    answer_start_idx: int
    # End of the answer content. None in the <|A|> formats (the answer section
    # runs to the end of the text); set by the think_boxed format, where the
    # answer is the content of the last \boxed{...} and a character-offset
    # span, not a tag pair (core/record_format.py).
    answer_end_idx: int | None = None

    def __post_init__(self) -> None:
        """Validate index ordering."""
        if not self.text:
            raise ValueError("text cannot be empty")

        if self.answer_end_idx is not None and not (
            self.answer_start_idx <= self.answer_end_idx <= len(self.text)
        ):
            raise ValueError(
                f"Invalid answer span: answer_start={self.answer_start_idx}, "
                f"answer_end={self.answer_end_idx}, text_len={len(self.text)}"
            )

        if not (
            0 <= self.input_end_idx
            <= self.scratch_start_idx
            <= self.answer_start_idx
            <= len(self.text)
        ):
            raise ValueError(
                f"Invalid index ordering: input_end={self.input_end_idx}, "
                f"scratch_start={self.scratch_start_idx}, "
                f"answer_start={self.answer_start_idx}, "
                f"text_len={len(self.text)}"
            )

    @property
    def question_text(self) -> str:
        """Extract the question portion of the text."""
        return self.text[: self.input_end_idx]

    @property
    def scratch_text(self) -> str:
        """Extract the scratch pad portion of the text."""
        return self.text[self.scratch_start_idx : self.answer_start_idx]

    @property
    def answer_text(self) -> str:
        """Extract the answer portion of the text."""
        if self.answer_end_idx is not None:
            return self.text[self.answer_start_idx : self.answer_end_idx]
        return self.text[self.answer_start_idx :]

    @property
    def stage(self) -> int:
        """Delegate stage to source problem."""
        return self.problem.stage

    @property
    def domain(self) -> Domain:
        """Delegate domain to source problem."""
        return self.problem.domain


@dataclass(frozen=True, slots=True)
class TokenizedProblem:
    """
    A fully tokenized problem ready for model training.

    This is the final stage of the pipeline, containing token IDs
    and attention/loss masks for training.

    Attributes:
        input_ids: Token IDs for the complete formatted text
        attention_mask: Attention mask (1 = attend, 0 = ignore)
        loss_mask: Loss computation mask (1 = compute loss, 0 = ignore)
        formatted: Reference to the source FormattedProblem
        tier: Vocabulary tier used for tokenization

    Example:
        >>> tokenized = tokenizer.tokenize(formatted_problem)
        >>> len(tokenized.input_ids)
        64
        >>> tokenized.tier
        2
    """

    input_ids: tuple[int, ...]
    attention_mask: tuple[int, ...]
    loss_mask: tuple[int, ...]
    formatted: FormattedProblem
    tier: int

    def __post_init__(self) -> None:
        """Validate tokenized problem constraints."""
        if not self.input_ids:
            raise ValueError("input_ids cannot be empty")

        # Validate consistent lengths
        n = len(self.input_ids)
        if len(self.attention_mask) != n:
            raise ValueError(
                f"attention_mask length ({len(self.attention_mask)}) "
                f"must match input_ids length ({n})"
            )
        if len(self.loss_mask) != n:
            raise ValueError(
                f"loss_mask length ({len(self.loss_mask)}) "
                f"must match input_ids length ({n})"
            )

        # Validate tier
        if not 0 <= self.tier <= 10:
            raise ValueError(f"tier must be 0-10, got {self.tier}")

    @property
    def sequence_length(self) -> int:
        """Return the token sequence length."""
        return len(self.input_ids)

    @property
    def num_loss_tokens(self) -> int:
        """Return the number of tokens included in loss computation."""
        return sum(self.loss_mask)


# =============================================================================
# Supporting Types
# =============================================================================


@dataclass(frozen=True, slots=True)
class GenerationStats:
    """
    Statistics for a problem generation session.

    Tracks metrics about problems generated, their distribution across
    stages and domains, and validation results.

    Attributes:
        total_generated: Total number of problems generated
        by_stage: Count of problems per stage
        by_domain: Count of problems per domain
        by_problem_type: Count of problems per problem type
        validation_passed: Number that passed validation
        validation_failed: Number that failed validation
        avg_steps: Average number of reasoning steps per problem
        avg_difficulty: Average difficulty across all problems

    Example:
        >>> stats = GenerationStats(
        ...     total_generated=1000,
        ...     by_stage={1: 300, 2: 400, 3: 300},
        ...     by_domain={Domain.ARITHMETIC: 700, Domain.FRACTIONS: 300},
        ...     by_problem_type={"addition": 350, "subtraction": 350, "fractions": 300},
        ...     validation_passed=995,
        ...     validation_failed=5,
        ...     avg_steps=3.5,
        ...     avg_difficulty=0.52,
        ... )
    """

    total_generated: int
    by_stage: dict[int, int]
    by_domain: dict[Domain, int]
    by_problem_type: dict[str, int]
    validation_passed: int
    validation_failed: int
    avg_steps: float
    avg_difficulty: float

    @property
    def validation_rate(self) -> float:
        """Calculate the validation pass rate (0.0 to 1.0)."""
        if self.total_generated == 0:
            return 0.0
        return self.validation_passed / self.total_generated

    @property
    def failure_rate(self) -> float:
        """Calculate the validation failure rate (0.0 to 1.0)."""
        if self.total_generated == 0:
            return 0.0
        return self.validation_failed / self.total_generated

    def __str__(self) -> str:
        """Return a human-readable summary."""
        return (
            f"GenerationStats(total={self.total_generated}, "
            f"pass_rate={self.validation_rate:.1%}, "
            f"avg_steps={self.avg_steps:.1f}, "
            f"avg_difficulty={self.avg_difficulty:.2f})"
        )


@dataclass(frozen=True, slots=True)
class VerificationResult:
    """
    Result of verifying a problem's mathematical correctness.

    Attributes:
        is_valid: Whether the problem is mathematically correct
        problem: The problem that was verified
        error_message: Description of error if invalid
        step_results: Individual step verification results
    """

    is_valid: bool
    problem: Problem
    error_message: str | None = None
    step_results: tuple[StepVerification, ...] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class StepVerification:
    """
    Result of verifying a single reasoning step.

    Attributes:
        step_index: Index of the step in the sequence (0-based)
        step: The step that was verified
        is_valid: Whether this step is valid
        follows_from_previous: Whether this step logically follows
        error_message: Description of error if invalid
    """

    step_index: int
    step: ReasoningStep
    is_valid: bool
    follows_from_previous: bool = True
    error_message: str | None = None


@dataclass(frozen=True, slots=True)
class ProblemMetadata:
    """
    Extended metadata for a problem.

    Contains additional context and provenance information not required
    for the core generation pipeline but useful for analysis and debugging.

    Attributes:
        generator_name: Name of the generator that created this problem
        generation_timestamp: When the problem was generated (ISO format)
        seed: Random seed used for generation (for reproducibility)
        parameters: Generator-specific parameters used
        tags: Additional classification tags
    """

    generator_name: str
    generation_timestamp: str | None = None
    seed: int | None = None
    parameters: dict[str, Any] = field(default_factory=dict)
    tags: tuple[str, ...] = field(default_factory=tuple)
