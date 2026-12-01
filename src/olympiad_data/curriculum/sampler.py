#!/usr/bin/env python3
"""
Curriculum sampler implementing 50-50 lookback mixing strategy.

This module provides the CurriculumSampler class which generates training
batches according to the adaptive curriculum strategy:

- 50% Current Stage/Sub-stage - The stage we're trying to master
- 50% Lookback - ALL previous stages/sub-stages, weighted by inverse mastery

The sampler integrates with:
- CurriculumState for progression tracking
- GeneratorRegistry for problem generation
- StageMetrics for accuracy-based lookback weighting
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from olympiad_data.core.constants import (
    DEFAULT_GENERATION_DIFFICULTY,
    normalize_generation_difficulty,
)

from .state import CurriculumState
from .fixed_dataset import get_fixed_dataset

if TYPE_CHECKING:
    from olympiad_data.core.types import Problem
    from olympiad_data.generators.base import ProblemGenerator


# Type alias for stage identifiers (can be int like 1, 2 or str like "2a", "2b")
StageId = Union[int, str]


__all__ = [
    "CurriculumSampler",
    "TrainingBatch",
    "StageId",
]


def _certify_problem_for_training(
    problem: "Problem",
    *,
    required_level: Any = None,
    policy: Any = "olympiad_certified",
) -> Any:
    """Call the certification package lazily so legacy sampling has no dependency."""
    try:
        from olympiad_data.certification import certify_problem
    except ImportError as exc:
        raise RuntimeError(
            "certification_required=True but olympiad_data.certification is not available"
        ) from exc

    return certify_problem(problem, required_level=required_level, policy=policy)


def _unwrap_certified_problem(certified: Any) -> "Problem":
    """Accept either CertifiedProblem-like wrappers or a direct Problem."""
    return getattr(certified, "problem", certified)


@dataclass
class TrainingBatch:
    """
    A batch of problems for training.

    Contains problems along with their source stages, enabling
    proper result recording back to the curriculum state.

    Attributes:
        problems: List of generated Problem instances
        stages: Source stage for each problem (parallel to problems)
                Can be int (1, 2) or str ("2a", "2b") for sub-stages
        categories: Category for each problem ('current', 'lookback')
    """

    problems: List["Problem"]
    stages: List[StageId]
    categories: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Validate lengths match."""
        if len(self.problems) != len(self.stages):
            raise ValueError(
                f"Mismatched lengths: {len(self.problems)} problems, "
                f"{len(self.stages)} stages"
            )
        if self.categories and len(self.categories) != len(self.problems):
            raise ValueError(
                f"Mismatched lengths: {len(self.problems)} problems, "
                f"{len(self.categories)} categories"
            )

    @property
    def batch_size(self) -> int:
        """Number of problems in the batch."""
        return len(self.problems)

    def get_stage_counts(self) -> Dict[StageId, int]:
        """Get count of problems per stage."""
        counts: Dict[StageId, int] = {}
        for stage in self.stages:
            counts[stage] = counts.get(stage, 0) + 1
        return counts

    def get_category_counts(self) -> Dict[str, int]:
        """Get count of problems per category."""
        counts: Dict[str, int] = {}
        for cat in self.categories:
            counts[cat] = counts.get(cat, 0) + 1
        return counts

    def record_results(
        self,
        correct: List[bool],
        state: CurriculumState,
    ) -> None:
        """
        Record results back to curriculum state.

        Args:
            correct: List of correctness indicators (parallel to problems)
            state: CurriculumState to record to

        Note:
            All results (current and lookback) are recorded.
        """
        if len(correct) != len(self.problems):
            raise ValueError(
                f"Mismatched lengths: {len(self.problems)} problems, "
                f"{len(correct)} results"
            )

        for stage, is_correct in zip(self.stages, correct):
            state.record_result(stage, is_correct)


class CurriculumSampler:
    """
    Curriculum-aware batch sampler with 50-50 lookback mixing.

    Generates training batches that follow the curriculum mixing strategy:
    - 50% problems from current focus stage/sub-stage
    - 50% lookback problems from ALL previous stages/sub-stages
          (weighted by inverse mastery)

    The sampler integrates with the generator registry to produce
    problems appropriate for each stage.

    Attributes:
        state: CurriculumState tracking progression
        difficulty: Base difficulty for generation (0.0 to 1.0)
        seed: Random seed for reproducibility

    Example:
        >>> state = CurriculumState()
        >>> sampler = CurriculumSampler(state)
        >>> batch = sampler.sample_batch(32)
        >>> # Train on batch...
        >>> results = [train_step(p) for p in batch.problems]
        >>> batch.record_results(results, state)
    """

    # Mixing ratios (50-50 split)
    CURRENT_PCT: float = 0.50
    LOOKBACK_PCT: float = 0.50

    def __init__(
        self,
        state: CurriculumState,
        difficulty: float = 0.5,
        seed: Optional[int] = None,
        certification_required: bool = False,
        min_certification_level: Any = None,
        certification_policy: Any = "olympiad_certified",
    ):
        """
        Initialize the curriculum sampler.

        Args:
            state: CurriculumState for progression tracking
            difficulty: Base difficulty for generation (0.0 to 1.0)
            seed: Random seed for reproducibility
            certification_required: If True, fail closed unless generated
                problems pass the certification gate.
            min_certification_level: Optional minimum certification level to
                pass through to the certification package.
            certification_policy: Certification policy name/object to pass
                through to the certification package in certified mode.
        """
        self.state = state
        self.difficulty = normalize_generation_difficulty(difficulty)
        self._rng = random.Random(seed)
        self._generators_cache: Dict[StageId, List["ProblemGenerator"]] = {}
        self.certification_required = certification_required
        self.min_certification_level = min_certification_level
        self.certification_policy = certification_policy

    def _get_generators_for_stage(self, stage: StageId) -> List["ProblemGenerator"]:
        """
        Get all generators for a stage, with caching.

        Args:
            stage: Stage identifier (int like 1, 2 or str like "2a", "2b")

        Returns:
            List of ProblemGenerator instances for the stage
        """
        if stage not in self._generators_cache:
            from olympiad_data.generators.registry import GeneratorRegistry
            try:
                generators = GeneratorRegistry.for_stage(stage)
                self._generators_cache[stage] = generators
            except Exception:
                self._generators_cache[stage] = []
        return self._generators_cache[stage]

    def _get_previous_stages(self) -> List[StageId]:
        """
        Get all previous stages/sub-stages before the current one.

        For current_stage "2e", returns ["1", "2a", "2b", "2c", "2d"]
        For current_stage 3, returns [1, 2]

        Returns:
            List of previous stage identifiers
        """
        current = self.state.current_stage

        # Check if state has a method to get previous stages
        if hasattr(self.state, 'get_previous_stages'):
            return self.state.get_previous_stages()

        # Fallback: handle both int and string stage IDs
        if isinstance(current, str):
            # String stage like "2a", "2b", etc.
            # Parse to get base stage number and sub-stage letter
            base_num = int(current[:-1]) if current[-1].isalpha() else int(current)
            sub_letter = current[-1] if current[-1].isalpha() else None

            previous: List[StageId] = []

            # Add all whole stages before the base number
            for i in range(1, base_num):
                previous.append(i)

            # Add sub-stages of current base number up to current sub-stage
            if sub_letter:
                for letter in "abcdefghijklmnopqrstuvwxyz":
                    if letter < sub_letter:
                        previous.append(f"{base_num}{letter}")
                    else:
                        break

            return previous
        else:
            # Integer stage
            return list(range(1, current))

    def _select_lookback_stage(self) -> Optional[StageId]:
        """
        Select a lookback stage based on inverse mastery weights.

        All previous stages/sub-stages are candidates.
        Stages with lower accuracy get higher probability.

        Returns:
            Stage identifier for lookback, or None if no previous stages
        """
        previous_stages = self._get_previous_stages()

        if not previous_stages:
            return None

        # Compute weights based on inverse mastery
        # Use state's compute_review_weights if available, otherwise compute here
        weights: Dict[StageId, float] = {}

        for stage in previous_stages:
            accuracy = self.state.get_accuracy(stage)
            # Inverse mastery: lower accuracy = higher need
            # Floor at 0.10 to ensure some lookback even at high mastery
            need = max(0.10, 1.0 - accuracy)
            weights[stage] = need

        if not weights:
            return None

        # Normalize weights to sum to 1.0
        total = sum(weights.values())
        if total > 0:
            weights = {s: w / total for s, w in weights.items()}

        stages_list = list(weights.keys())
        weights_list = list(weights.values())

        return self._rng.choices(stages_list, weights=weights_list)[0]

    def _generate_problem(
        self,
        stage: StageId,
        category: str,
    ) -> Optional["Problem"]:
        """
        Generate a single problem for a stage.

        Args:
            stage: Target stage identifier (int or str like "2a")
            category: Category for difficulty adjustment ('current' or 'lookback')

        Returns:
            Generated Problem, or None if no generators available
        """
        generators = self._get_generators_for_stage(stage)

        if not generators and not self.certification_required:
            # Try adjacent stages as fallback
            # Handle both int and string stage IDs
            if isinstance(stage, int):
                for fallback in [stage - 1, stage + 1]:
                    if 1 <= fallback <= self.state.max_stage:
                        generators = self._get_generators_for_stage(fallback)
                        if generators:
                            break
            else:
                # For string sub-stages, try the base stage number
                base_num = int(stage[:-1]) if stage[-1].isalpha() else int(stage)
                generators = self._get_generators_for_stage(base_num)

        if not generators:
            if self.certification_required:
                raise RuntimeError(
                    f"Certified generation requires an exact generator for stage {stage}"
                )
            return None

        generator = self._rng.choice(generators)

        try:
            problem = generator.generate(difficulty=DEFAULT_GENERATION_DIFFICULTY)
        except Exception as exc:
            if self.certification_required:
                raise RuntimeError(
                    f"Certified generation failed for stage {stage}"
                ) from exc
            return None

        if not self.certification_required:
            return problem

        try:
            certified = _certify_problem_for_training(
                problem,
                required_level=self.min_certification_level,
                policy=self.certification_policy,
            )
        except Exception as exc:
            problem_type = getattr(problem, "problem_type", "<unknown>")
            raise RuntimeError(
                f"Certification failed for stage {stage}, problem_type={problem_type}"
            ) from exc

        return _unwrap_certified_problem(certified)

    def sample_single(
        self,
        force_stage: Optional[StageId] = None,
        force_category: Optional[str] = None,
    ) -> tuple["Problem", StageId, str]:
        """
        Sample a single problem according to 50-50 mixing strategy.

        Args:
            force_stage: Override stage selection (int or str like "2a")
            force_category: Override category selection ('current' or 'lookback')

        Returns:
            Tuple of (problem, stage, category)

        Raises:
            RuntimeError: If no generators available
        """
        # Determine category
        if force_category:
            category = force_category
        else:
            roll = self._rng.random()
            if roll < self.CURRENT_PCT:
                category = "current"
            else:
                category = "lookback"

        # Determine stage
        if force_stage is not None:
            stage = force_stage
        elif category == "current":
            stage = self.state.current_stage
        else:  # lookback
            lookback_stage = self._select_lookback_stage()
            if lookback_stage is not None:
                stage = lookback_stage
            else:
                # No previous stages available, use current
                stage = self.state.current_stage
                category = "current"

        # Generate problem
        problem = self._generate_problem(stage, category)

        if problem is None:
            raise RuntimeError(
                f"No generators available for stage {stage}. "
                "Ensure generators are registered with GeneratorRegistry."
            )

        return problem, stage, category

    def sample_batch(
        self,
        batch_size: int,
        force_stage: Optional[StageId] = None,
    ) -> TrainingBatch:
        """
        Sample a batch of problems using 50-50 lookback mixing.

        The batch composition follows:
        - ~50% from current stage/sub-stage (focus)
        - ~50% from ALL previous stages/sub-stages (lookback, weighted by inverse mastery)

        Args:
            batch_size: Number of problems to generate
            force_stage: If set, all problems come from this stage

        Returns:
            TrainingBatch containing problems and metadata

        Note:
            Actual percentages may vary slightly due to rounding
            and generator availability.
        """
        if batch_size < 1:
            raise ValueError(f"batch_size must be >= 1, got {batch_size}")

        # CHECK FOR FIXED DATASET (overfit stages)
        # For stages like "overfit-2a" that use predetermined problem sets
        current_stage = force_stage if force_stage is not None else self.state.current_stage
        fixed_dataset = get_fixed_dataset(str(current_stage))

        if fixed_dataset is not None:
            # Use fixed dataset - deterministic, no mixing
            fixed_problems = fixed_dataset.get_batch(batch_size)
            # Return TrainingBatch with fixed problems
            return TrainingBatch(
                problems=fixed_problems,
                stages=[current_stage] * len(fixed_problems),
                categories=["fixed"] * len(fixed_problems),
            )

        problems: List["Problem"] = []
        stages: List[StageId] = []
        categories: List[str] = []

        # Compute lookback weights once per batch
        previous_stages = self._get_previous_stages()
        lookback_weights: Dict[StageId, float] = {}

        for stage in previous_stages:
            accuracy = self.state.get_accuracy(stage)
            # Inverse mastery: lower accuracy = higher need
            # Floor at 0.10 to ensure some lookback even at high mastery
            need = max(0.10, 1.0 - accuracy)
            lookback_weights[stage] = need

        # Normalize weights
        if lookback_weights:
            total = sum(lookback_weights.values())
            if total > 0:
                lookback_weights = {s: w / total for s, w in lookback_weights.items()}

        lookback_stages = list(lookback_weights.keys()) if lookback_weights else []
        lookback_probs = list(lookback_weights.values()) if lookback_weights else []

        for _ in range(batch_size):
            if force_stage is not None:
                stage = force_stage
                category = "current"
            else:
                # Select category based on 50-50 mixing
                roll = self._rng.random()

                if roll < self.CURRENT_PCT:
                    # Current stage (50%)
                    stage = self.state.current_stage
                    category = "current"
                else:
                    # Lookback to all previous stages (50%)
                    if lookback_stages:
                        stage = self._rng.choices(
                            lookback_stages, weights=lookback_probs
                        )[0]
                        category = "lookback"
                    else:
                        # No previous stages, use current
                        stage = self.state.current_stage
                        category = "current"

            # Generate problem
            problem = self._generate_problem(stage, category)

            if problem is not None:
                problems.append(problem)
                stages.append(stage)
                categories.append(category)

        return TrainingBatch(
            problems=problems,
            stages=stages,
            categories=categories,
        )

    def clear_cache(self) -> None:
        """Clear the generator cache."""
        self._generators_cache.clear()

    def get_batch_composition(self, batch_size: int) -> Dict[str, int]:
        """
        Calculate expected batch composition for 50-50 mixing.

        Args:
            batch_size: Intended batch size

        Returns:
            Dict with expected counts per category ('current', 'lookback')
        """
        current = int(batch_size * self.CURRENT_PCT)
        lookback = batch_size - current

        return {
            "current": current,
            "lookback": lookback,
        }

    def get_lookback_weights(self) -> Dict[StageId, float]:
        """
        Get current lookback weights for all previous stages.

        Returns:
            Dict mapping previous stage identifiers to normalized weights (sum to 1.0)
        """
        previous_stages = self._get_previous_stages()

        if not previous_stages:
            return {}

        weights: Dict[StageId, float] = {}
        for stage in previous_stages:
            accuracy = self.state.get_accuracy(stage)
            need = max(0.10, 1.0 - accuracy)
            weights[stage] = need

        # Normalize
        total = sum(weights.values())
        if total > 0:
            weights = {s: w / total for s, w in weights.items()}

        return weights

    def set_difficulty(self, difficulty: float) -> None:
        """
        Set the base difficulty level.

        Args:
            difficulty: Difficulty (0.0 to 1.0)
        """
        self.difficulty = normalize_generation_difficulty(difficulty)

    def __repr__(self) -> str:
        return (
            f"CurriculumSampler(stage={self.state.current_stage}, "
            f"difficulty={self.difficulty:.2f}, "
            f"mixing=50-50)"
        )
