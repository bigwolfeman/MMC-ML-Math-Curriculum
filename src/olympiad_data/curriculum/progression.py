#!/usr/bin/env python3
"""
Curriculum progression and mastery tracking for the olympiad_data library.

This module provides the CurriculumState class which tracks learner progress
through the 11-stage curriculum. It implements:

- Per-stage mastery scoring with rolling accuracy windows
- Automatic advancement when mastery thresholds are met
- Regression detection when performance drops
- Problem count tracking per stage

The progression system follows the MORPHeus mastery tracking pattern with
stage-specific mastery thresholds (95% for stage 1 down to 50% for stage 11).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Optional

from .stages import MAX_STAGE, StageConfig, STAGE_CONFIGS, get_stage_config


__all__ = [
    "CurriculumState",
    "MasteryRecord",
]


# Rolling window size for accuracy tracking
ROLLING_WINDOW_SIZE = 50

# Minimum accuracy drop below mastery to trigger regression check
REGRESSION_THRESHOLD_DROP = 0.15

# Minimum problems in window before making advancement decisions
MIN_WINDOW_PROBLEMS = 20


@dataclass
class MasteryRecord:
    """
    Mastery tracking for a single stage.

    Tracks rolling accuracy and problem counts for determining
    stage advancement or regression.

    Attributes:
        stage: Stage number this record tracks
        problems_completed: Total problems completed at this stage
        correct_count: Total correct answers at this stage
        recent_results: Rolling window of recent results (True/False)
        highest_accuracy: Peak accuracy achieved at this stage
        mastery_achieved: Whether mastery threshold was ever met
    """

    stage: int
    problems_completed: int = 0
    correct_count: int = 0
    recent_results: deque = field(default_factory=lambda: deque(maxlen=ROLLING_WINDOW_SIZE))
    highest_accuracy: float = 0.0
    mastery_achieved: bool = False

    def record_result(self, correct: bool) -> None:
        """
        Record a problem result.

        Args:
            correct: Whether the problem was answered correctly
        """
        self.problems_completed += 1
        if correct:
            self.correct_count += 1
        self.recent_results.append(correct)

        # Update highest accuracy
        current_acc = self.rolling_accuracy
        if current_acc > self.highest_accuracy:
            self.highest_accuracy = current_acc

    @property
    def rolling_accuracy(self) -> float:
        """
        Calculate rolling accuracy over recent results.

        Returns:
            Accuracy in range [0.0, 1.0], or 0.0 if no results yet
        """
        if not self.recent_results:
            return 0.0
        return sum(self.recent_results) / len(self.recent_results)

    @property
    def overall_accuracy(self) -> float:
        """
        Calculate overall accuracy across all problems.

        Returns:
            Accuracy in range [0.0, 1.0], or 0.0 if no problems completed
        """
        if self.problems_completed == 0:
            return 0.0
        return self.correct_count / self.problems_completed

    @property
    def has_sufficient_data(self) -> bool:
        """
        Check if enough problems have been completed for reliable accuracy.

        Returns:
            True if rolling window has minimum required problems
        """
        return len(self.recent_results) >= MIN_WINDOW_PROBLEMS


@dataclass
class CurriculumState:
    """
    Complete curriculum state for a learner.

    Tracks current stage, mastery scores per stage, problem counts,
    and provides methods for advancement/regression decisions.

    This is the main state object used by CurriculumMixer to determine
    which generators to sample from.

    Attributes:
        current_stage: Current curriculum stage (1-MAX_STAGE)
        mastery_records: Per-stage mastery tracking
        total_problems: Total problems completed across all stages

    Example:
        >>> state = CurriculumState()
        >>> state.current_stage
        1
        >>> state.record_result(correct=True)
        >>> state.mastery_scores
        {1: 1.0}
        >>> # After many problems...
        >>> if state.should_advance():
        ...     state.advance()
    """

    current_stage: int = 1
    mastery_records: dict[int, MasteryRecord] = field(default_factory=dict)
    total_problems: int = 0
    _regression_cooldown: int = 0  # Prevents immediate re-regression

    def __post_init__(self) -> None:
        """Initialize mastery records for all stages."""
        for stage in range(1, MAX_STAGE + 1):
            if stage not in self.mastery_records:
                self.mastery_records[stage] = MasteryRecord(stage=stage)

    @property
    def mastery_scores(self) -> dict[int, float]:
        """
        Get mastery scores for all stages.

        Returns:
            Dict mapping stage numbers to rolling accuracy [0.0, 1.0]
        """
        return {
            stage: record.rolling_accuracy
            for stage, record in self.mastery_records.items()
        }

    @property
    def problems_completed(self) -> dict[int, int]:
        """
        Get problem counts per stage.

        Returns:
            Dict mapping stage numbers to problem counts
        """
        return {
            stage: record.problems_completed
            for stage, record in self.mastery_records.items()
        }

    @property
    def recent_accuracy(self) -> list[float]:
        """
        Get recent results from current stage as accuracy values.

        Returns:
            List of recent results as floats (1.0 for correct, 0.0 for incorrect)
        """
        record = self.mastery_records[self.current_stage]
        return [1.0 if r else 0.0 for r in record.recent_results]

    def get_current_config(self) -> StageConfig:
        """
        Get configuration for the current stage.

        Returns:
            StageConfig for current stage
        """
        return get_stage_config(self.current_stage)

    def record_result(self, correct: bool, stage: Optional[int] = None) -> None:
        """
        Record a problem result.

        Args:
            correct: Whether the problem was answered correctly
            stage: Stage the problem came from (defaults to current_stage)
        """
        target_stage = stage if stage is not None else self.current_stage
        if target_stage not in self.mastery_records:
            self.mastery_records[target_stage] = MasteryRecord(stage=target_stage)

        self.mastery_records[target_stage].record_result(correct)
        self.total_problems += 1

        # Decrement regression cooldown
        if self._regression_cooldown > 0:
            self._regression_cooldown -= 1

    def should_advance(self) -> bool:
        """
        Check if learner should advance to the next stage.

        Advancement requires:
        1. Current stage is not the final stage (11)
        2. Sufficient problems completed at current stage
        3. Rolling accuracy meets or exceeds mastery threshold
        4. Minimum problem count for advancement is met

        Returns:
            True if advancement criteria are met
        """
        if self.current_stage >= MAX_STAGE:
            return False

        record = self.mastery_records[self.current_stage]
        config = self.get_current_config()

        # Check sufficient data
        if not record.has_sufficient_data:
            return False

        # Check minimum problems
        if record.problems_completed < config.min_problems_for_advancement:
            return False

        # Check mastery threshold
        if record.rolling_accuracy < config.mastery_threshold:
            return False

        # Mark mastery achieved
        record.mastery_achieved = True

        return True

    def should_regress(self) -> bool:
        """
        Check if learner should regress to a previous stage.

        Regression occurs when:
        1. Current stage is not the first stage
        2. Regression cooldown has expired
        3. Rolling accuracy drops significantly below previous stage mastery
        4. Performance is consistently poor (full window of data)

        This prevents the model from being stuck on too-difficult content
        and allows consolidation of foundational skills.

        Returns:
            True if regression criteria are met
        """
        if self.current_stage <= 1:
            return False

        if self._regression_cooldown > 0:
            return False

        record = self.mastery_records[self.current_stage]

        # Need full window of poor performance
        if len(record.recent_results) < ROLLING_WINDOW_SIZE:
            return False

        # Check if accuracy is significantly below the previous stage's threshold
        prev_config = get_stage_config(self.current_stage - 1)
        regression_threshold = prev_config.mastery_threshold - REGRESSION_THRESHOLD_DROP

        return record.rolling_accuracy < regression_threshold

    def advance(self) -> bool:
        """
        Advance to the next stage.

        Returns:
            True if advancement occurred, False if already at max stage

        Raises:
            ValueError: If advancement criteria are not met
        """
        if self.current_stage >= MAX_STAGE:
            return False

        if not self.should_advance():
            raise ValueError(
                f"Cannot advance from stage {self.current_stage}: "
                f"criteria not met"
            )

        self.current_stage += 1
        return True

    def regress(self) -> bool:
        """
        Regress to the previous stage.

        Sets a cooldown to prevent immediate re-regression.

        Returns:
            True if regression occurred, False if already at stage 1
        """
        if self.current_stage <= 1:
            return False

        self.current_stage -= 1
        # Set cooldown: don't regress again for at least this many problems
        self._regression_cooldown = MIN_WINDOW_PROBLEMS

        return True

    def get_review_stages(self) -> list[int]:
        """
        Get stages eligible for review (spaced repetition).

        Review stages are previous stages where mastery was achieved
        but may need reinforcement.

        Returns:
            List of stage numbers eligible for review
        """
        review_stages = []
        for stage in range(1, self.current_stage):
            record = self.mastery_records[stage]
            if record.mastery_achieved or record.problems_completed > 0:
                review_stages.append(stage)
        return review_stages

    def get_preview_stage(self) -> Optional[int]:
        """
        Get the preview stage (next stage for glimpse problems).

        Returns:
            Next stage number if not at max, otherwise None
        """
        if self.current_stage >= MAX_STAGE:
            return None
        return self.current_stage + 1

    def get_state_summary(self) -> dict:
        """
        Get a summary of current curriculum state.

        Returns:
            Dict with current stage, mastery scores, and statistics
        """
        config = self.get_current_config()
        record = self.mastery_records[self.current_stage]

        return {
            "current_stage": self.current_stage,
            "stage_name": config.name,
            "vocab_tier": config.vocab_tier,
            "current_accuracy": record.rolling_accuracy,
            "mastery_threshold": config.mastery_threshold,
            "problems_at_stage": record.problems_completed,
            "min_problems_needed": config.min_problems_for_advancement,
            "total_problems": self.total_problems,
            "can_advance": self.should_advance(),
            "should_regress": self.should_regress(),
            "mastery_scores": self.mastery_scores,
        }

    def save_state(self) -> dict:
        """
        Serialize state for checkpointing.

        Returns:
            Dict representation of state for saving
        """
        return {
            "current_stage": self.current_stage,
            "total_problems": self.total_problems,
            "regression_cooldown": self._regression_cooldown,
            "mastery_records": {
                stage: {
                    "stage": record.stage,
                    "problems_completed": record.problems_completed,
                    "correct_count": record.correct_count,
                    "recent_results": list(record.recent_results),
                    "highest_accuracy": record.highest_accuracy,
                    "mastery_achieved": record.mastery_achieved,
                }
                for stage, record in self.mastery_records.items()
            },
        }

    @classmethod
    def load_state(cls, state_dict: dict) -> CurriculumState:
        """
        Load state from checkpoint.

        Args:
            state_dict: Serialized state dict

        Returns:
            Restored CurriculumState
        """
        state = cls(
            current_stage=state_dict["current_stage"],
            total_problems=state_dict["total_problems"],
        )
        state._regression_cooldown = state_dict.get("regression_cooldown", 0)

        # Restore mastery records
        for stage_str, record_data in state_dict["mastery_records"].items():
            stage = int(stage_str)
            record = MasteryRecord(
                stage=record_data["stage"],
                problems_completed=record_data["problems_completed"],
                correct_count=record_data["correct_count"],
                highest_accuracy=record_data["highest_accuracy"],
                mastery_achieved=record_data["mastery_achieved"],
            )
            # Restore recent results
            record.recent_results = deque(
                record_data["recent_results"],
                maxlen=ROLLING_WINDOW_SIZE,
            )
            state.mastery_records[stage] = record

        return state
