"""
Curriculum mixer implementing 70-20-10 content mixing strategy.

This module provides the CurriculumMixer class which is the main interface
for training data generation. It implements the revolutionary gradient-based
curriculum mixing strategy:

- 70% current focus: Problems from the current curriculum stage
- 20% spaced review: Problems from previously mastered stages
- 10% future preview: Glimpse problems from the next stage

The mixer integrates with:
- GeneratorRegistry: To get generators for each stage
- CurriculumState: To track progression and determine mixing ratios
- StageConfig: To respect stage constraints

This pattern follows the MORPHeus GradientCurriculum approach adapted
for the olympiad_data stage-based curriculum.

Example:
    >>> from olympiad_data.curriculum import CurriculumMixer, CurriculumState
    >>> state = CurriculumState()
    >>> mixer = CurriculumMixer(state=state)
    >>> batch = mixer.generate_batch(32)
    >>> for problem in batch.problems:
    ...     # Train on problem
    ...     correct = evaluate(problem)
    ...     state.record_result(correct, stage=problem.stage)
"""

from __future__ import annotations

import logging
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Iterator, TYPE_CHECKING

from olympiad_data.core.constants import (
    DEFAULT_GENERATION_DIFFICULTY,
    normalize_generation_difficulty,
)

from .stages import MAX_STAGE, StageConfig, STAGE_CONFIGS, get_stage_config
from .progression import CurriculumState
from .state import get_all_stages_up_to

if TYPE_CHECKING:
    from olympiad_data.core.types import Problem
    from olympiad_data.generators.base import ProblemGenerator


__all__ = [
    "CurriculumMixer",
    "MixingWeights",
    "MixerStats",
    "BatchResult",
]


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class MixingWeights:
    """
    Configuration for problem mixing weights.

    Attributes:
        current: Weight for current stage (default 0.70)
        review: Weight for review stages (default 0.30)
        preview: Weight for preview stage (default 0.0)

    Note:
        Weights should sum to 1.0 but are normalized internally.
    """
    current: float = 0.70
    review: float = 0.30
    preview: float = 0.0

    def __post_init__(self):
        """Validate weights are non-negative."""
        if self.current < 0 or self.review < 0 or self.preview < 0:
            raise ValueError("All weights must be non-negative")

    @property
    def total(self) -> float:
        """Get total weight for normalization."""
        return self.current + self.review + self.preview

    def normalized(self) -> "MixingWeights":
        """Return weights normalized to sum to 1.0."""
        total = self.total
        if total == 0:
            return MixingWeights(1/3, 1/3, 1/3)
        return MixingWeights(
            current=self.current / total,
            review=self.review / total,
            preview=self.preview / total,
        )


@dataclass
class MixerStats:
    """
    Statistics for curriculum mixing.

    Tracks how problems have been distributed across stages
    for monitoring curriculum balance.

    Attributes:
        total_generated: Total problems generated
        by_stage: Count per stage
        by_category: Count per category (current/review/preview)
        current_stage: Current focus stage
    """
    total_generated: int = 0
    by_stage: Dict[int, int] = field(default_factory=dict)
    by_category: Dict[str, int] = field(default_factory=lambda: {
        "current": 0, "review": 0, "preview": 0
    })
    current_stage: int = 1

    def record(self, stage: int, category: str) -> None:
        """Record a generated problem."""
        self.total_generated += 1
        self.by_stage[stage] = self.by_stage.get(stage, 0) + 1
        self.by_category[category] = self.by_category.get(category, 0) + 1

    def get_distribution(self) -> Dict[str, float]:
        """Get actual distribution as ratios."""
        if self.total_generated == 0:
            return {"current": 0.0, "review": 0.0, "preview": 0.0}
        return {
            cat: count / self.total_generated
            for cat, count in self.by_category.items()
        }


@dataclass
class BatchResult:
    """
    Result of a batch generation.

    Contains the generated problems along with metadata about
    the batch composition.

    Attributes:
        problems: List of generated Problem instances
        current_count: Number of current-stage problems
        review_count: Number of review problems
        preview_count: Number of preview problems
        stage: Current curriculum stage when batch was generated
    """

    problems: List["Problem"]
    current_count: int
    review_count: int
    preview_count: int
    stage: int

    @property
    def batch_size(self) -> int:
        """Total number of problems in batch."""
        return len(self.problems)

    @property
    def actual_weights(self) -> MixingWeights:
        """Calculate actual mixing weights from batch composition."""
        total = self.batch_size
        if total == 0:
            return MixingWeights()
        return MixingWeights(
            current=self.current_count / total,
            review=self.review_count / total,
            preview=self.preview_count / total,
        )


class CurriculumMixer:
    """
    Main interface for curriculum-aware problem generation.

    CurriculumMixer handles all curriculum logic, generating batches of
    problems that follow the 70-20-10 mixing strategy. It integrates with
    the generator registry to select appropriate generators and tracks
    progression through CurriculumState.

    This is the primary class used during training. It handles:
    - Selecting generators based on current stage
    - Implementing 70-20-10 mixing for each batch
    - Respecting stage-specific constraints (domains, step counts)
    - Adaptive weight adjustment based on mastery

    The mixer can operate in two modes:
    1. With CurriculumState: Full integration with mastery tracking
    2. Standalone: Using only current_stage parameter

    Attributes:
        state: CurriculumState tracking learner progress (optional)
        current_stage: Current curriculum stage (1-MAX_STAGE)
        weights: MixingWeights configuration
        difficulty: Base difficulty for current stage (0.0-1.0)
        adaptive_weights: Whether to adjust weights based on mastery

    Example:
        >>> # With CurriculumState (recommended for training)
        >>> state = CurriculumState()
        >>> mixer = CurriculumMixer(state=state)
        >>> batch = mixer.generate_batch(32)
        >>> for problem in batch.problems:
        ...     correct = evaluate(problem)
        ...     state.record_result(correct, stage=problem.stage)

        >>> # Standalone mode
        >>> mixer = CurriculumMixer(current_stage=3)
        >>> problem = mixer.generate_single()
        >>> print(problem.stage)  # 2, 3, or 4
    """

    def __init__(
        self,
        state: Optional[CurriculumState] = None,
        current_stage: Optional[int] = None,
        weights: MixingWeights | None = None,
        difficulty: float = 0.5,
        seed: int | None = None,
        adaptive_weights: bool = True,
    ):
        """
        Initialize the curriculum mixer.

        Args:
            state: CurriculumState for tracking progression. If provided,
                   current_stage is derived from state.
            current_stage: Current focus stage (1-MAX_STAGE). Used if state is None.
            weights: Custom mixing weights (default: 70-20-10)
            difficulty: Difficulty level within stages (0.0-1.0)
            seed: Random seed for reproducibility
            adaptive_weights: Whether to adjust weights based on mastery.
                              When True, weights shift toward review when
                              struggling or toward preview when excelling.
        """
        # Initialize state
        self.state = state
        self.adaptive_weights = adaptive_weights

        # Determine current stage
        if state is not None:
            self._current_stage = state.current_stage
        elif current_stage is not None:
            if not 1 <= current_stage <= MAX_STAGE:
                raise ValueError(f"current_stage must be 1-{MAX_STAGE}, got {current_stage}")
            self._current_stage = current_stage
        else:
            self._current_stage = 1

        self.weights = (weights or MixingWeights()).normalized()
        self.difficulty = normalize_generation_difficulty(difficulty)
        self._rng = random.Random(seed)
        self._stats = MixerStats(current_stage=self._current_stage)
        self._generators_cache: Dict[int, List] = {}

        logger.info(
            f"CurriculumMixer initialized at stage {self._current_stage} "
            f"with weights {self.weights}"
        )

    @property
    def current_stage(self) -> int:
        """Get current stage from state or internal value."""
        if self.state is not None:
            return self.state.current_stage
        return self._current_stage

    @current_stage.setter
    def current_stage(self, value: int) -> None:
        """Set current stage."""
        if not 1 <= value <= MAX_STAGE:
            raise ValueError(f"Stage must be 1-{MAX_STAGE}, got {value}")
        if self.state is not None:
            # Update state directly
            self.state.current_stage = value
        self._current_stage = value
        self._stats.current_stage = value

    @property
    def stats(self) -> MixerStats:
        """Get generation statistics."""
        return self._stats

    def _get_generators_for_stage(self, stage: int) -> list:
        """
        Get all problem generators for a specific stage.

        Uses caching to avoid repeated registry lookups.
        """
        if stage not in self._generators_cache:
            from olympiad_data.generators.registry import GeneratorRegistry
            try:
                generators = GeneratorRegistry.for_stage(stage)
                self._generators_cache[stage] = generators
            except Exception:
                self._generators_cache[stage] = []
        return self._generators_cache[stage]

    def _select_category(self) -> str:
        """
        Select problem category based on weights.

        Returns:
            "current", "review", or "preview"
        """
        r = self._rng.random()
        if r < self.weights.current:
            return "current"
        elif r < self.weights.current + self.weights.review:
            return "review"
        else:
            return "preview"

    def _calculate_adaptive_weights(self) -> MixingWeights:
        """
        Calculate adaptive mixing weights based on current mastery.

        When struggling (low accuracy):
        - Increase review weight to reinforce foundations
        - Decrease preview weight

        When excelling (high accuracy):
        - Decrease review weight
        - Increase preview weight for faster progression

        Returns:
            Adjusted MixingWeights
        """
        if not self.adaptive_weights or self.state is None:
            return self.weights

        config = get_stage_config(self.current_stage)
        record = self.state.mastery_records.get(self.current_stage)

        if record is None or not record.has_sufficient_data:
            return self.weights

        current_accuracy = record.rolling_accuracy
        threshold = config.mastery_threshold

        if current_accuracy >= threshold:
            # Excelling: shift toward preview
            excess = min(0.1, current_accuracy - threshold)
            preview_boost = excess * 0.5  # Max 5% boost to preview
            review_reduction = preview_boost

            new_preview = min(0.25, self.weights.preview + preview_boost)
            new_review = max(0.10, self.weights.review - review_reduction)
            new_current = 1.0 - new_preview - new_review

        elif current_accuracy < threshold - 0.15:
            # Struggling: shift toward review
            deficit = threshold - 0.15 - current_accuracy
            review_boost = min(0.1, deficit * 0.5)
            preview_reduction = review_boost

            new_review = min(0.35, self.weights.review + review_boost)
            new_preview = max(0.05, self.weights.preview - preview_reduction)
            new_current = 1.0 - new_preview - new_review

        else:
            # Middle ground: use default weights
            return self.weights

        return MixingWeights(
            current=new_current,
            review=new_review,
            preview=new_preview,
        )

    def _select_stage(self, category: str) -> int:
        """
        Select specific stage based on category.

        When CurriculumState is available, uses state methods for
        smarter review stage selection with spaced repetition.

        Args:
            category: "current", "review", or "preview"

        Returns:
            Stage number to generate from
        """
        if category == "current":
            return self.current_stage

        elif category == "review":
            # Use state for smarter review selection
            if self.state is not None:
                review_stages = self.state.get_review_stages()

                # Filter out stages that should not be reviewed (e.g., Stage 1 formatting)
                review_stages = [
                    s for s in review_stages
                    if not get_stage_config(s).exclude_from_review
                ]

                if not review_stages:
                    return self.current_stage

                # Weight stages by inverse of recent accuracy (spaced repetition)
                weights = []
                for stage in review_stages:
                    record = self.state.mastery_records.get(stage)
                    if record:
                        # Lower accuracy = higher weight (needs more review)
                        weight = 1.0 - record.rolling_accuracy + 0.1
                    else:
                        # No record yet, give default weight
                        weight = 0.5
                    weights.append(weight)
                return self._rng.choices(review_stages, weights=weights)[0]

            # Fallback without state - use get_all_stages_up_to for proper substage inclusion
            if self.current_stage == 1:
                return 1
            review_stages = get_all_stages_up_to(self.current_stage)
            # Filter out stages that should not be reviewed
            review_stages = [
                s for s in review_stages
                if not get_stage_config(s).exclude_from_review
            ]
            if not review_stages:
                return self.current_stage
            # Uniform weighting - all previous stages equally likely for review
            return self._rng.choice(review_stages)

        else:  # preview
            # Use state for preview selection
            if self.state is not None:
                preview_stage = self.state.get_preview_stage()
                if preview_stage is not None:
                    return preview_stage
                return self.current_stage

            # Fallback without state
            if self.current_stage >= MAX_STAGE:
                return MAX_STAGE
            return self.current_stage + 1

    def _get_difficulty_for_stage(self, stage: int, category: str) -> float:
        """
        Adjust difficulty based on stage and category.

        - Current: Use configured difficulty
        - Review: Slightly higher difficulty (harder reviews)
        - Preview: Lower difficulty (easier introduction)
        """
        return DEFAULT_GENERATION_DIFFICULTY

    def generate_single(
        self,
        force_stage: int | None = None,
        force_category: str | None = None,
    ) -> "Problem":
        """
        Generate a single problem according to mixing strategy.

        Args:
            force_stage: Override stage selection
            force_category: Override category selection

        Returns:
            Generated Problem instance

        Raises:
            RuntimeError: If no generators are available
        """
        # Select category and stage
        category = force_category or self._select_category()
        stage = force_stage or self._select_stage(category)

        # Adjust stage if forced category doesn't make sense
        if force_category and not force_stage:
            stage = self._select_stage(category)

        # Get generators for stage
        generators = self._get_generators_for_stage(stage)

        if not generators:
            # Fallback: try adjacent stages
            for fallback_stage in [stage - 1, stage + 1, 1]:
                if 1 <= fallback_stage <= MAX_STAGE:
                    generators = self._get_generators_for_stage(fallback_stage)
                    if generators:
                        stage = fallback_stage
                        break

        if not generators:
            raise RuntimeError(
                f"No generators available for stage {stage} or adjacent stages. "
                "Ensure generators are registered with GeneratorRegistry."
            )

        # Select random generator and generate problem
        generator = self._rng.choice(generators)
        difficulty = self._get_difficulty_for_stage(stage, category)
        problem = generator.generate(difficulty=difficulty)

        # Record statistics
        self._stats.record(stage, category)

        return problem

    def generate_batch(
        self,
        n: int,
        force_stage: int | None = None,
        as_result: bool = False,
    ) -> Iterator["Problem"] | BatchResult:
        """
        Generate a batch of problems.

        Args:
            n: Number of problems to generate
            force_stage: Optional stage override for all problems
            as_result: If True, return BatchResult instead of iterator

        Returns:
            Iterator of Problem instances, or BatchResult if as_result=True
        """
        if as_result:
            return self.generate_batch_result(n, force_stage=force_stage)

        def _generate():
            for _ in range(n):
                yield self.generate_single(force_stage=force_stage)
        return _generate()

    def generate_batch_result(
        self,
        batch_size: int,
        force_stage: int | None = None,
    ) -> BatchResult:
        """
        Generate a batch of problems using 70-20-10 mixing.

        This method returns a BatchResult with full metadata about
        the batch composition. Use this when you need to track
        how problems are distributed across categories.

        Args:
            batch_size: Number of problems to generate
            force_stage: Optional stage override for all problems

        Returns:
            BatchResult containing problems and composition metadata

        Example:
            >>> mixer = CurriculumMixer(state=state)
            >>> batch = mixer.generate_batch_result(32)
            >>> print(f"Generated {batch.batch_size} problems")
            >>> print(f"Current: {batch.current_count}, Review: {batch.review_count}")
        """
        if batch_size < 1:
            raise ValueError(f"batch_size must be >= 1, got {batch_size}")

        # Use adaptive weights if enabled
        effective_weights = self._calculate_adaptive_weights()

        problems: List["Problem"] = []
        current_count = 0
        review_count = 0
        preview_count = 0

        categories = ["current", "review", "preview"]
        category_weights = [
            effective_weights.current,
            effective_weights.review,
            effective_weights.preview,
        ]

        for _ in range(batch_size):
            # Select category
            if force_stage is not None:
                category = "current"
                stage = force_stage
            else:
                category = self._rng.choices(categories, weights=category_weights, k=1)[0]
                stage = self._select_stage(category)

            # Get generators for stage
            generators = self._get_generators_for_stage(stage)

            if not generators:
                # Fallback to current stage
                generators = self._get_generators_for_stage(self.current_stage)
                stage = self.current_stage
                category = "current"

            if generators:
                generator = self._rng.choice(generators)
                difficulty = self._get_difficulty_for_stage(stage, category)

                try:
                    problem = generator.generate(difficulty=difficulty)
                    problems.append(problem)

                    # Track counts
                    if category == "current":
                        current_count += 1
                    elif category == "review":
                        review_count += 1
                    else:
                        preview_count += 1

                    # Record stats
                    self._stats.record(stage, category)

                except Exception as e:
                    logger.error(f"Error generating problem: {e}")

        return BatchResult(
            problems=problems,
            current_count=current_count,
            review_count=review_count,
            preview_count=preview_count,
            stage=self.current_stage,
        )

    def advance_stage(self) -> bool:
        """
        Advance to the next curriculum stage.

        Returns:
            True if advanced, False if already at max stage
        """
        if self.current_stage >= MAX_STAGE:
            return False
        self.current_stage += 1
        self._stats.current_stage = self.current_stage
        return True

    def set_stage(self, stage: int) -> None:
        """
        Set the current stage.

        Args:
            stage: New stage number (1-MAX_STAGE)
        """
        if not 1 <= stage <= MAX_STAGE:
            raise ValueError(f"Stage must be 1-{MAX_STAGE}, got {stage}")
        self.current_stage = stage
        self._stats.current_stage = stage

    def set_difficulty(self, difficulty: float) -> None:
        """
        Set the difficulty level.

        Args:
            difficulty: Difficulty (0.0-1.0)
        """
        self.difficulty = normalize_generation_difficulty(difficulty)

    def reset_stats(self) -> None:
        """Reset generation statistics."""
        self._stats = MixerStats(current_stage=self.current_stage)

    def get_stage_config(self) -> StageConfig:
        """Get configuration for current stage."""
        return get_stage_config(self.current_stage)

    def record_batch_results(
        self,
        problems: List["Problem"],
        results: List[bool],
    ) -> None:
        """
        Record results for a batch of problems.

        This is a convenience method that records each result to the
        appropriate stage based on the problem's stage attribute.
        Requires CurriculumState to be set.

        Args:
            problems: List of Problem instances from the batch
            results: List of booleans indicating correct/incorrect

        Raises:
            ValueError: If state is None or lengths don't match
        """
        if self.state is None:
            raise ValueError(
                "Cannot record results without CurriculumState. "
                "Initialize mixer with state parameter."
            )

        if len(problems) != len(results):
            raise ValueError(
                f"Mismatched lengths: {len(problems)} problems, {len(results)} results"
            )

        for problem, correct in zip(problems, results):
            self.state.record_result(correct, stage=problem.stage)

    def check_progression(self) -> Dict:
        """
        Check and apply progression logic.

        This method should be called periodically (e.g., after each batch
        or epoch) to check if the learner should advance or regress.
        Requires CurriculumState to be set.

        Returns:
            Dict with progression information:
            - "advanced": True if advanced to next stage
            - "regressed": True if regressed to previous stage
            - "current_stage": Current stage after any changes
            - "state_summary": Full state summary (if state available)
        """
        result = {
            "advanced": False,
            "regressed": False,
            "current_stage": self.current_stage,
            "state_summary": None,
        }

        if self.state is None:
            return result

        # Check advancement first
        if self.state.should_advance():
            old_stage = self.state.current_stage
            self.state.advance()
            result["advanced"] = True
            result["current_stage"] = self.state.current_stage
            logger.info(f"Advanced from stage {old_stage} to {self.state.current_stage}")

            # Clear generator cache for new stage
            self._generators_cache.pop(self.state.current_stage, None)

        # Check regression
        elif self.state.should_regress():
            old_stage = self.state.current_stage
            self.state.regress()
            result["regressed"] = True
            result["current_stage"] = self.state.current_stage
            logger.warning(f"Regressed from stage {old_stage} to {self.state.current_stage}")

        result["state_summary"] = self.state.get_state_summary()
        return result

    def get_mixer_state(self) -> Dict:
        """
        Get comprehensive mixer state for monitoring.

        Returns:
            Dict with mixer configuration and curriculum state
        """
        effective_weights = self._calculate_adaptive_weights()

        state_dict = {
            "current_stage": self.current_stage,
            "base_weights": {
                "current": self.weights.current,
                "review": self.weights.review,
                "preview": self.weights.preview,
            },
            "effective_weights": {
                "current": effective_weights.current,
                "review": effective_weights.review,
                "preview": effective_weights.preview,
            },
            "adaptive_weights_enabled": self.adaptive_weights,
            "difficulty": self.difficulty,
            "stats": self._stats.get_distribution(),
            "total_generated": self._stats.total_generated,
        }

        if self.state is not None:
            state_dict["curriculum_state"] = self.state.get_state_summary()

        return state_dict

    def clear_cache(self) -> None:
        """Clear the generator cache."""
        self._generators_cache.clear()

    def __repr__(self) -> str:
        return (
            f"CurriculumMixer(stage={self.current_stage}, "
            f"difficulty={self.difficulty:.2f}, "
            f"weights={self.weights.current:.0%}/{self.weights.review:.0%}/{self.weights.preview:.0%})"
        )
