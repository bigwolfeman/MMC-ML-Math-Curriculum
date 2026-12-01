#!/usr/bin/env python3
"""
Curriculum state management for adaptive training.

This module provides the CurriculumState class which tracks the complete
state of curriculum progression including:

- Current stage tracking (supports string sub-stages like "2a", "2b")
- Per-stage metrics (accuracy windows + loss-based grok threshold)
- Graduation logic (loss-based grok threshold)
- Regression blocking (85% threshold on past stages)
- Review weight computation (inverse mastery)

The state object is the central coordinator for the training curriculum,
ensuring the model progresses appropriately through difficulty levels.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from collections import deque
from typing import Any, Mapping
from typing import Dict, List, Optional, Tuple, Union

from .metrics import (
    StageMetrics,
    WINDOW_SIZE,
    MIN_SAMPLES_FOR_GRADUATION,
    GROK_LOSS_THRESHOLD,
    GROK_WINDOW_SIZE,
    EVAL_WINDOW_SIZE,
    EVAL_AIME_THRESHOLD,
    EVAL_LOSS_THRESHOLD,
)
from .stages import (
    get_substages,
    has_substages,
    is_substage,
    get_parent_stage,
    MAX_STAGE,
)


# Type alias for stage identifiers - supports both int (1, 3, 4) and str ("2a", "2b")
StageId = Union[int, str]


__all__ = [
    "CurriculumState",
    "StageId",
    "GRADUATION_THRESHOLD",
    "REGRESSION_THRESHOLD",
    "get_next_stage",
    "get_all_stages_up_to",
    "is_at_max_stage",
]


# Graduation requires 98% accuracy - aggressive but ensures mastery (legacy, kept for backward compat)
GRADUATION_THRESHOLD: float = 0.98

# Block advancement if any past stage drops below 85%
REGRESSION_THRESHOLD: float = 0.85


def get_next_stage(current: StageId) -> StageId:
    """
    Get the next stage in the curriculum progression.

    Key principle: Integer stages and substages are SEPARATE entry points.
    - Starting on stage 2 means you want the full stage 2 experience (shuffled), then go to stage 3
    - Starting on stage 2a means you want the substage progression 2a -> 2b -> ... -> 2i -> 3

    Progression rules:
    - Integer stages: 1 -> 2, 2 -> 3, 7 -> 8, 8 -> 9 (NOT 3 -> 3a)
    - Substages progress through their sequence, then to next integer:
      2a -> 2b, 2i -> 3, 3a -> 3b, 3g -> 4, 4f -> 5, 7g -> 8
    - Special stages (e.g., "overfit-2a"): No progression, raises error

    Args:
        current: Current stage ID (int or str)

    Returns:
        Next stage ID

    Raises:
        ValueError: If current stage is at max, non-graduating, or invalid
    """
    # Check for special non-graduating stages (like overfit experiments)
    if isinstance(current, str) and current.startswith("overfit-"):
        # These stages never graduate - they're for fixed dataset experiments
        raise ValueError(f"Stage {current} is a non-graduating experimental stage")

    if isinstance(current, int):
        # Integer stages just increment
        if current >= MAX_STAGE:
            raise ValueError(f"Already at maximum stage {MAX_STAGE}")
        return current + 1

    # Handle substages (e.g., "2a", "3b", "7f")
    if is_substage(current):
        parent = get_parent_stage(current)
        if parent is None:
            raise ValueError(f"Could not determine parent stage for {current}")

        # Get all substages for this parent (excludes overfit stages since they start with "overfit-")
        # Filter to only get regular substages (e.g., "2a", not "overfit-2a")
        parent_substages = [s for s in get_substages(parent) if not s.startswith("overfit-")]

        if current in parent_substages:
            idx = parent_substages.index(current)
            if idx < len(parent_substages) - 1:
                # Go to next substage within this parent
                return parent_substages[idx + 1]
            else:
                # Last substage - go to next integer stage
                next_int = parent + 1
                if next_int > MAX_STAGE:
                    raise ValueError(f"Already at maximum stage {MAX_STAGE}")
                return next_int

    raise ValueError(f"Unknown stage format: {current}")


def get_all_stages_up_to(current: StageId) -> List[StageId]:
    """
    Get all stages that come before the current stage, in order.

    This is used for computing review weights and checking regressions.
    The returned list follows the same progression logic as get_next_stage():
    - For integer stages: returns all previous stages INCLUDING their substages
    - For substages: returns all previous integer stages up to the parent,
      plus all previous substages within that parent

    Args:
        current: Current stage ID

    Returns:
        List of all previous stage IDs in progression order

    Example:
        >>> get_all_stages_up_to("2.5")
        [1, "2.1", "2.2", "2.3", "2.4"]
        >>> get_all_stages_up_to(3)
        [1, "2.1", "2.2", ..., "2.32"]  # All stage 2 substages
        >>> get_all_stages_up_to("3.3")
        [1, "2.1", ..., "2.32", "3.1.1", "3.1.2", "3.1.3", "3.2"]
    """
    # Handle special stages like "overfit-2a" (no previous stages to review)
    if isinstance(current, str) and current.startswith("overfit-"):
        return []  # No previous stages for experimental overfit stages

    stages: List[StageId] = []

    if isinstance(current, int):
        if current <= 1:
            return []

        # For integer stages, return all previous stages INCLUDING their substages
        for s in range(1, current):
            substages = get_substages(s)
            if substages:
                # Stage has substages - add them (they contain the actual content)
                stages.extend(substages)
            else:
                # No substages, just add the integer stage
                stages.append(s)

        return stages

    # Handle substages (e.g., "2.5", "3.3", "7.2")
    if is_substage(current):
        parent = get_parent_stage(current)
        if parent is None:
            raise ValueError(f"Could not determine parent stage for {current}")

        # Add all stages before the parent (including their substages)
        for s in range(1, parent):
            prev_substages = get_substages(s)
            if prev_substages:
                stages.extend(prev_substages)
            else:
                stages.append(s)

        # Get all substages for this parent (exclude overfit stages)
        parent_substages = [s for s in get_substages(parent) if not s.startswith("overfit-")]

        if current in parent_substages:
            idx = parent_substages.index(current)
            # Add all substages before current
            stages.extend(parent_substages[:idx])

        return stages

    raise ValueError(f"Unknown stage format: {current}")


def is_at_max_stage(current: StageId, max_stage: int = MAX_STAGE) -> bool:
    """
    Check if the current stage is the maximum stage.

    Returns True for:
    - Integer stages >= max_stage
    - Special non-graduating stages (e.g., "overfit-2a")
    """
    # Special non-graduating stages (overfit experiments)
    if isinstance(current, str) and current.startswith("overfit-"):
        return True  # Treat as max stage (never graduate)

    return isinstance(current, int) and current >= max_stage


@dataclass
class CurriculumState:
    """
    Complete state of the curriculum training system.

    Manages progression through the configured curriculum stages (with sub-stages like "2a", "2b"),
    tracking metrics per stage and enforcing graduation/regression rules.

    Graduation now uses loss-based grok threshold (avg loss <= 0.003 over 600 steps)
    instead of accuracy-based threshold.

    Attributes:
        current_stage: The stage currently being focused on (int or str like "2a")
        max_stage: Maximum stage number (default 11)
        stage_metrics: Per-stage metrics tracking (keyed by StageId)
        graduation_threshold: Legacy accuracy threshold (kept for backward compat)
        regression_threshold: Min past-stage accuracy to allow advancement (default 0.85)
        min_samples: Minimum samples before graduation eligible
        window_size: Rolling window size for accuracy
        current_focus_pct: Percent of batch from current stage (default 0.70)
        review_pct: Percent of batch from past stages (default 0.20)
        preview_pct: Percent of batch from next stage (default 0.10)
        total_steps: Total training steps completed
        graduations: History of graduations as (stage, step) tuples

    Example:
        >>> state = CurriculumState()
        >>> state.initialize_metrics()
        >>> # Record loss for grok threshold
        >>> for _ in range(600):
        ...     state.record_loss(1, 0.003)
        >>> can_grad, reason = state.can_graduate()
        >>> print(f"Can graduate: {can_grad}, {reason}")
    """

    current_stage: StageId = 1
    max_stage: int = MAX_STAGE

    # Per-stage metrics (keyed by StageId - int or str)
    stage_metrics: Dict[StageId, StageMetrics] = field(default_factory=dict)

    # Thresholds
    graduation_threshold: float = GRADUATION_THRESHOLD  # Legacy, kept for backward compat
    regression_threshold: float = REGRESSION_THRESHOLD
    min_samples: int = MIN_SAMPLES_FOR_GRADUATION
    window_size: int = WINDOW_SIZE
    grok_loss_threshold: float = GROK_LOSS_THRESHOLD
    grok_window_size: int = GROK_WINDOW_SIZE

    # Eval-based graduation criteria (threaded to every StageMetrics; the
    # defaults reproduce the historical hardcoded behavior: 6 consecutive
    # evals at 100% AIME accuracy with eval loss < 0.1). Configurable via
    # curriculum.eval_window / eval_aime_threshold / eval_loss_threshold —
    # seed-donor runs (MORPH Seed Growth) intentionally loosen these.
    eval_window_size: int = EVAL_WINDOW_SIZE
    eval_aime_threshold: float = EVAL_AIME_THRESHOLD
    eval_loss_threshold: float = EVAL_LOSS_THRESHOLD

    # Mixing ratios
    current_focus_pct: float = 0.70
    review_pct: float = 0.30
    preview_pct: float = 0.0

    # Tracking
    total_steps: int = 0
    graduations: List[Tuple[StageId, int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Initialize metrics for all stages if not already done."""
        if not self.stage_metrics:
            self.initialize_metrics()

    def initialize_metrics(self) -> None:
        """
        Initialize metrics objects for all stages.

        Creates StageMetrics for:
        - All integer stages from 1 through max_stage
        - All substages for stages that have them (2, 8, 10, 11, 12, 13)

        Safe to call multiple times - won't overwrite existing metrics.
        """
        # Initialize all integer stages
        for stage in range(1, self.max_stage + 1):
            if stage not in self.stage_metrics:
                self.stage_metrics[stage] = StageMetrics(
                    stage=stage,
                    window_size=self.window_size,
                    min_samples=self.min_samples,
                    eval_window_size=self.eval_window_size,
                    eval_aime_threshold=self.eval_aime_threshold,
                    eval_loss_threshold=self.eval_loss_threshold,
                    grok_loss_threshold=self.grok_loss_threshold,
                    grok_window_size=self.grok_window_size,
                )

            # Initialize substages for this stage if they exist
            if has_substages(stage):
                for substage in get_substages(stage):
                    # Skip overfit stages - they're experimental and not part of normal progression
                    if substage.startswith("overfit-"):
                        continue
                    if substage not in self.stage_metrics:
                        self.stage_metrics[substage] = StageMetrics(
                            stage=substage,
                            window_size=self.window_size,
                            min_samples=self.min_samples,
                            eval_window_size=self.eval_window_size,
                            eval_aime_threshold=self.eval_aime_threshold,
                            eval_loss_threshold=self.eval_loss_threshold,
                            grok_loss_threshold=self.grok_loss_threshold,
                            grok_window_size=self.grok_window_size,
                        )

        # Backward compatibility check: ensure stage 2 as integer exists
        # in case old checkpoints use it (this is already handled above,
        # but keeping as a safety check)
        if 2 not in self.stage_metrics:
            self.stage_metrics[2] = StageMetrics(
                stage=2,
                window_size=self.window_size,
                min_samples=self.min_samples,
                eval_window_size=self.eval_window_size,
                eval_aime_threshold=self.eval_aime_threshold,
                eval_loss_threshold=self.eval_loss_threshold,
                grok_loss_threshold=self.grok_loss_threshold,
                grok_window_size=self.grok_window_size,
            )

    def state_dict(self) -> Dict[str, Any]:
        """Serialize progression and all rolling metric windows."""
        metrics: Dict[StageId, Dict[str, Any]] = {}
        for stage, value in self.stage_metrics.items():
            metrics[stage] = {
                "stage": value.stage,
                "window_size": value.window_size,
                "min_samples": value.min_samples,
                "grok_loss_threshold": value.grok_loss_threshold,
                "grok_window_size": value.grok_window_size,
                "window": list(value.window),
                "total_recorded": value._total_recorded,
                "total_correct": value._total_correct,
                "loss_window": list(value.loss_window),
                "eval_aime_window": list(value.eval_aime_window),
                "eval_loss_window": list(value.eval_loss_window),
                "eval_window_size": value.eval_window_size,
                "eval_aime_threshold": value.eval_aime_threshold,
                "eval_loss_threshold": value.eval_loss_threshold,
            }
        return {
            "version": 1,
            "current_stage": self.current_stage,
            "max_stage": self.max_stage,
            "total_steps": self.total_steps,
            "graduations": list(self.graduations),
            "stage_metrics": metrics,
        }

    def load_state_dict(self, state: Mapping[str, Any]) -> None:
        """Restore state while retaining the runtime's configured thresholds."""
        checkpoint_max_stage = int(state["max_stage"])
        if checkpoint_max_stage > self.max_stage:
            raise ValueError(
                "curriculum was truncated across resume: "
                f"checkpoint max_stage={checkpoint_max_stage} "
                f"runtime max_stage={self.max_stage}"
            )
        # A forward-only schedule extension is compatible with an existing
        # checkpoint. Preserve the freshly initialized runtime metrics for new
        # stages, then overlay the exact historical state for stages that were
        # present when the checkpoint was written.
        restored: Dict[StageId, StageMetrics] = dict(self.stage_metrics)
        for stage, raw in state["stage_metrics"].items():
            value = StageMetrics(
                stage=raw["stage"],
                window_size=int(raw["window_size"]),
                min_samples=int(raw["min_samples"]),
                grok_loss_threshold=float(raw["grok_loss_threshold"]),
                grok_window_size=int(raw["grok_window_size"]),
                window=deque(raw["window"], maxlen=int(raw["window_size"])),
                loss_window=deque(
                    raw["loss_window"], maxlen=int(raw["grok_window_size"])
                ),
                eval_aime_window=deque(
                    raw["eval_aime_window"], maxlen=int(raw["eval_window_size"])
                ),
                eval_loss_window=deque(
                    raw["eval_loss_window"], maxlen=int(raw["eval_window_size"])
                ),
                eval_window_size=int(raw["eval_window_size"]),
                eval_aime_threshold=float(raw["eval_aime_threshold"]),
                eval_loss_threshold=float(raw["eval_loss_threshold"]),
            )
            value._total_recorded = int(raw["total_recorded"])
            value._total_correct = int(raw["total_correct"])
            restored[stage] = value
        self.current_stage = state["current_stage"]
        self.total_steps = int(state["total_steps"])
        self.graduations = [tuple(item) for item in state["graduations"]]
        self.stage_metrics = restored

    def record_result(self, stage: StageId, correct: bool) -> None:
        """
        Record a single training result for a stage.

        Args:
            stage: The curriculum stage (int like 1, 3 or str like "2a", "2b")
            correct: Whether the answer was correct

        Note:
            Results from preview stage are recorded but do not affect
            graduation decisions for the preview stage.
        """
        if stage not in self.stage_metrics:
            self.stage_metrics[stage] = StageMetrics(
                stage=stage,
                window_size=self.window_size,
                min_samples=self.min_samples,
                eval_window_size=self.eval_window_size,
                eval_aime_threshold=self.eval_aime_threshold,
                eval_loss_threshold=self.eval_loss_threshold,
            )
        self.stage_metrics[stage].record(correct)

    def record_loss(self, stage: StageId, loss: float) -> None:
        """
        Record a training loss value for a stage.

        This is used for the grok threshold graduation check.
        The metrics object tracks average loss over 600 steps.

        Args:
            stage: The curriculum stage (int or str like "2a")
            loss: The training loss value for this step
        """
        if stage not in self.stage_metrics:
            self.stage_metrics[stage] = StageMetrics(
                stage=stage,
                window_size=self.window_size,
                min_samples=self.min_samples,
                eval_window_size=self.eval_window_size,
                eval_aime_threshold=self.eval_aime_threshold,
                eval_loss_threshold=self.eval_loss_threshold,
            )
        self.stage_metrics[stage].record_loss(loss)

    def record_eval(self, stage: StageId, aime_accuracy: float, eval_loss: float) -> None:
        """
        Record an evaluation result for a stage.

        This is used for eval-based graduation. Graduation requires:
        - Last 4 evals all had AIME accuracy of 1.0 (100%)
        - Most recent eval loss below 0.1

        Args:
            stage: The curriculum stage (int or str like "2a")
            aime_accuracy: AIME exact match accuracy (0.0 to 1.0)
            eval_loss: Evaluation loss value
        """
        if stage not in self.stage_metrics:
            self.stage_metrics[stage] = StageMetrics(
                stage=stage,
                window_size=self.window_size,
                min_samples=self.min_samples,
                eval_window_size=self.eval_window_size,
                eval_aime_threshold=self.eval_aime_threshold,
                eval_loss_threshold=self.eval_loss_threshold,
            )
        self.stage_metrics[stage].record_eval(aime_accuracy, eval_loss)

    def record_batch_results(
        self,
        stages: List[StageId],
        correct: List[bool],
        skip_preview: bool = True,
    ) -> None:
        """
        Record results for a batch of problems.

        Args:
            stages: List of stage IDs for each problem
            correct: List of correctness indicators
            skip_preview: If True, don't record preview stage results

        Note:
            By default, preview results (stages after current) are not
            recorded since they're for exposure only.
        """
        if len(stages) != len(correct):
            raise ValueError(
                f"Mismatched lengths: {len(stages)} stages, {len(correct)} results"
            )

        preview_stage = self.get_preview_stage()
        for stage, is_correct in zip(stages, correct):
            # Skip preview stage results if requested
            if skip_preview and preview_stage is not None and stage == preview_stage:
                continue
            self.record_result(stage, is_correct)

    def get_accuracy(self, stage: StageId) -> float:
        """
        Get current accuracy for a stage.

        Args:
            stage: Stage ID (int or str like "2a")

        Returns:
            Rolling window accuracy (0.0 to 1.0)
        """
        if stage not in self.stage_metrics:
            return 0.0
        return self.stage_metrics[stage].accuracy

    def get_sample_count(self, stage: StageId) -> int:
        """
        Get sample count in window for a stage.

        Args:
            stage: Stage ID (int or str like "2a")

        Returns:
            Number of samples in rolling window
        """
        if stage not in self.stage_metrics:
            return 0
        return self.stage_metrics[stage].sample_count

    def can_graduate(self) -> Tuple[bool, str]:
        """
        Check if graduation from current stage is allowed.

        Graduation requires:
        1. Not at max stage
        2. Last 4 evals all had AIME accuracy of 1.0 (100%)
        3. Most recent eval loss is below 0.1
        4. No past stage has regressed below regression_threshold

        Returns:
            Tuple of (can_graduate: bool, reason: str)
        """
        # Check if already at max stage
        if is_at_max_stage(self.current_stage, self.max_stage):
            return False, f"Already at maximum stage {self.max_stage}"

        current_metrics = self.stage_metrics.get(self.current_stage)

        if current_metrics is None:
            return False, "No metrics recorded for current stage"

        # Check eval-based graduation criteria
        if not current_metrics.meets_eval_graduation_threshold():
            eval_count = current_metrics.eval_count
            eval_window = current_metrics.eval_window_size
            last_loss = current_metrics.last_eval_loss

            if eval_count < eval_window:
                return False, (
                    f"Not enough evals for stage {self.current_stage} "
                    f"({eval_count}/{eval_window} evals recorded)"
                )

            if not current_metrics.all_evals_perfect:
                aime_scores = list(current_metrics.eval_aime_window)
                return False, (
                    f"Not all evals have 100% AIME accuracy for stage {self.current_stage} "
                    f"(last {eval_window} evals: {[f'{s:.0%}' for s in aime_scores]})"
                )

            if last_loss is not None and last_loss >= current_metrics.eval_loss_threshold:
                return False, (
                    f"Eval loss too high for stage {self.current_stage} "
                    f"({last_loss:.4f} >= {current_metrics.eval_loss_threshold})"
                )

        # Check for regressions in past stages
        past_stages = get_all_stages_up_to(self.current_stage)
        for past_stage in past_stages:
            past_metrics = self.stage_metrics.get(past_stage)
            if past_metrics is None:
                continue

            # Skip stages with no samples - they were never trained on
            # (this happens when starting at a later stage for testing)
            if past_metrics.sample_count == 0:
                continue

            past_accuracy = past_metrics.accuracy
            if past_accuracy < self.regression_threshold:
                return False, (
                    f"Stage {past_stage} regressed to {past_accuracy:.1%} "
                    f"< {self.regression_threshold:.0%}"
                )

        return True, "Ready to graduate"

    def graduate(self, force: bool = False) -> bool:
        """
        Advance to the next stage if graduation criteria are met.

        Stage progression:
        - 1 -> "2a" -> "2b" -> ... -> "2i" -> 3 -> 4 -> ...

        Args:
            force: If True, skip the internal can_graduate() check.
                   Use when external completion criteria (e.g., run config
                   loss threshold) have already been validated.

        Returns:
            True if graduated, False otherwise

        Raises:
            RuntimeError: If graduation criteria are not met (and force=False)
        """
        if not force:
            can_grad, reason = self.can_graduate()
            if not can_grad:
                raise RuntimeError(f"Cannot graduate: {reason}")

        old_stage = self.current_stage
        self.current_stage = get_next_stage(old_stage)
        self.graduations.append((old_stage, self.total_steps))

        # Ensure metrics exist for new stage
        if self.current_stage not in self.stage_metrics:
            self.stage_metrics[self.current_stage] = StageMetrics(
                stage=self.current_stage,
                window_size=self.window_size,
                min_samples=self.min_samples,
                eval_window_size=self.eval_window_size,
                eval_aime_threshold=self.eval_aime_threshold,
                eval_loss_threshold=self.eval_loss_threshold,
            )

        return True

    def check_and_graduate(self) -> Tuple[bool, str]:
        """
        Check graduation criteria and graduate if met.

        Convenience method that combines can_graduate() and graduate().

        Returns:
            Tuple of (graduated: bool, message: str)
        """
        can_grad, reason = self.can_graduate()
        if can_grad:
            old_stage = self.current_stage
            self.graduate()
            return True, f"Graduated from stage {old_stage} to {self.current_stage}"
        return False, reason

    def has_regression(self) -> Tuple[bool, Optional[StageId]]:
        """
        Check if any past stage has regressed below threshold.

        Returns:
            Tuple of (has_regression: bool, regressed_stage: Optional[StageId])
        """
        past_stages = get_all_stages_up_to(self.current_stage)
        for past_stage in past_stages:
            past_metrics = self.stage_metrics.get(past_stage)
            if past_metrics is None:
                continue

            if past_metrics.accuracy < self.regression_threshold:
                return True, past_stage

        return False, None

    def compute_review_weights(self) -> Dict[StageId, float]:
        """
        Compute review weights based on inverse mastery.

        Stages with lower accuracy get higher review weight.
        Uses a floor of 0.10 to ensure some review even at high mastery.

        Includes all previous stages including sub-stages.
        Example: at "2e", weights cover [1, "2a", "2b", "2c", "2d"]

        Returns:
            Dict mapping past stage IDs to normalized weights (sum to 1.0)
        """
        past_stages = get_all_stages_up_to(self.current_stage)
        if not past_stages:
            return {}

        weights: Dict[StageId, float] = {}
        for stage in past_stages:
            metrics = self.stage_metrics.get(stage)
            if metrics is None:
                continue

            accuracy = metrics.accuracy
            # Inverse mastery: lower accuracy = higher need
            # Floor at 0.10 to ensure some review even at high mastery
            need = max(0.10, 1.0 - accuracy)
            weights[stage] = need

        # Normalize to sum to 1.0
        total = sum(weights.values())
        if total > 0:
            weights = {s: w / total for s, w in weights.items()}

        return weights

    def get_review_stages(self) -> List[StageId]:
        """
        Get list of past stages available for review.

        Includes all previous stages including sub-stages.
        Example: at "2e", returns [1, "2a", "2b", "2c", "2d"]

        Returns:
            List of stage IDs in progression order
        """
        return get_all_stages_up_to(self.current_stage)

    def get_preview_stage(self) -> Optional[StageId]:
        """
        Get the preview stage (next stage).

        Returns:
            Next stage ID, or None if at max stage
        """
        if is_at_max_stage(self.current_stage, self.max_stage):
            return None
        try:
            return get_next_stage(self.current_stage)
        except ValueError:
            return None

    def get_status_summary(self) -> Dict:
        """
        Get comprehensive status summary.

        Returns:
            Dict with current state, accuracies, and graduation info
        """
        can_grad, grad_reason = self.can_graduate()
        has_reg, reg_stage = self.has_regression()

        # Build list of stages to include in summary
        # Include: all past stages, current stage, and preview stage
        stages_to_show: List[StageId] = get_all_stages_up_to(self.current_stage)
        stages_to_show.append(self.current_stage)
        preview = self.get_preview_stage()
        if preview is not None:
            stages_to_show.append(preview)

        stage_summaries = {}
        for stage in stages_to_show:
            metrics = self.stage_metrics.get(stage)
            if metrics is not None:
                stage_summaries[stage] = {
                    "accuracy": metrics.accuracy,
                    "samples": metrics.sample_count,
                    "eligible": metrics.is_graduation_eligible,
                    "total_recorded": metrics.total_recorded,
                }

        return {
            "current_stage": self.current_stage,
            "total_steps": self.total_steps,
            "can_graduate": can_grad,
            "graduation_reason": grad_reason,
            "has_regression": has_reg,
            "regressed_stage": reg_stage,
            "graduations": self.graduations,
            "stages": stage_summaries,
            "review_weights": self.compute_review_weights(),
        }

    def increment_step(self) -> None:
        """Increment the total step counter."""
        self.total_steps += 1

    def __repr__(self) -> str:
        return (
            f"CurriculumState(stage={self.current_stage}, "
            f"steps={self.total_steps}, "
            f"accuracy={self.get_accuracy(self.current_stage):.1%})"
        )
