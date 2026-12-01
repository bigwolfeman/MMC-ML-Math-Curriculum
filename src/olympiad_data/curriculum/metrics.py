#!/usr/bin/env python3
"""
Rolling window metrics tracking for curriculum training.

This module provides the StageMetrics class which implements per-stage
accuracy tracking using a rolling deque window. Key features:

- 1000-sample rolling window for accuracy computation
- Minimum sample threshold before graduation eligibility
- Thread-safe immutable window via deque maxlen

The 1000-sample window ensures statistically significant accuracy
measurements before making advancement decisions.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Deque, List, Optional, Union

# Type alias for stage identifiers - supports both int (1, 3, 4) and str ("2a", "2b")
StageId = Union[int, str]


__all__ = [
    "StageMetrics",
    "StageId",
    "WINDOW_SIZE",
    "MIN_SAMPLES_FOR_GRADUATION",
    "GROK_LOSS_THRESHOLD",
    "GROK_WINDOW_SIZE",
    "EVAL_WINDOW_SIZE",
    "EVAL_AIME_THRESHOLD",
    "EVAL_LOSS_THRESHOLD",
]


# Rolling window size for accuracy tracking
WINDOW_SIZE: int = 1000

# Minimum samples required before graduation can be considered
MIN_SAMPLES_FOR_GRADUATION: int = 1000

# Grok threshold constants for loss-based graduation (legacy)
GROK_LOSS_THRESHOLD: float = 0.003  # Must average below this
GROK_WINDOW_SIZE: int = 600  # Steps to average over

# Eval-based graduation thresholds (new)
EVAL_WINDOW_SIZE: int = 6  # Number of consecutive perfect evals required for graduation
EVAL_AIME_THRESHOLD: float = 1.0  # All evals must have 100% AIME accuracy
EVAL_LOSS_THRESHOLD: float = 0.1  # Eval loss must be below this


@dataclass
class StageMetrics:
    """
    Rolling window accuracy tracking for a single curriculum stage.

    Maintains a fixed-size window of recent training results (correct/incorrect)
    and computes running accuracy. The window automatically discards old results
    when the size limit is reached.

    Attributes:
        window: Deque of boolean results (True=correct, False=incorrect)
        window_size: Maximum size of the rolling window
        min_samples: Minimum samples required for graduation eligibility
        stage: The curriculum stage this tracks (for reference)
        grok_loss_threshold: Loss threshold for graduation (default 0.003)
        grok_window_size: Number of steps to average loss over (default 600)

    Example:
        >>> metrics = StageMetrics(stage=1)
        >>> for _ in range(500):
        ...     metrics.record(True)
        >>> for _ in range(500):
        ...     metrics.record(False)
        >>> print(f"Accuracy: {metrics.accuracy:.1%}")
        Accuracy: 50.0%
        >>> print(f"Eligible: {metrics.is_graduation_eligible}")
        Eligible: True
    """

    stage: StageId  # Can be int (1, 3) or str ("2a", "2b")
    window_size: int = WINDOW_SIZE
    min_samples: int = MIN_SAMPLES_FOR_GRADUATION
    grok_loss_threshold: float = GROK_LOSS_THRESHOLD
    grok_window_size: int = GROK_WINDOW_SIZE
    window: Deque[bool] = field(default_factory=lambda: deque(maxlen=WINDOW_SIZE))
    _total_recorded: int = field(default=0, repr=False)
    _total_correct: int = field(default=0, repr=False)
    # Loss tracking window (separate from accuracy window)
    loss_window: Deque[float] = field(default_factory=lambda: deque(maxlen=GROK_WINDOW_SIZE))
    # Eval-based graduation tracking (new)
    eval_aime_window: Deque[float] = field(default_factory=lambda: deque(maxlen=EVAL_WINDOW_SIZE))
    eval_loss_window: Deque[float] = field(default_factory=lambda: deque(maxlen=EVAL_WINDOW_SIZE))
    eval_window_size: int = EVAL_WINDOW_SIZE
    eval_aime_threshold: float = EVAL_AIME_THRESHOLD
    eval_loss_threshold: float = EVAL_LOSS_THRESHOLD

    def __post_init__(self) -> None:
        """Ensure windows have correct maxlen."""
        if not isinstance(self.window, deque) or self.window.maxlen != self.window_size:
            # Preserve existing contents if any
            contents = list(self.window) if self.window else []
            self.window = deque(contents, maxlen=self.window_size)
        if not isinstance(self.loss_window, deque) or self.loss_window.maxlen != self.grok_window_size:
            # Preserve existing contents if any
            loss_contents = list(self.loss_window) if self.loss_window else []
            self.loss_window = deque(loss_contents, maxlen=self.grok_window_size)
        # Initialize eval tracking windows
        if not isinstance(self.eval_aime_window, deque) or self.eval_aime_window.maxlen != self.eval_window_size:
            eval_aime_contents = list(self.eval_aime_window) if self.eval_aime_window else []
            self.eval_aime_window = deque(eval_aime_contents, maxlen=self.eval_window_size)
        if not isinstance(self.eval_loss_window, deque) or self.eval_loss_window.maxlen != self.eval_window_size:
            eval_loss_contents = list(self.eval_loss_window) if self.eval_loss_window else []
            self.eval_loss_window = deque(eval_loss_contents, maxlen=self.eval_window_size)

    def record(self, correct: bool) -> None:
        """
        Record a single training result.

        Args:
            correct: Whether the model answered correctly

        Note:
            When the window is full, the oldest result is automatically
            discarded to make room for the new one.
        """
        self.window.append(correct)
        self._total_recorded += 1
        if correct:
            self._total_correct += 1

    def record_batch(self, results: List[bool]) -> None:
        """
        Record multiple results at once.

        Args:
            results: List of boolean correctness indicators
        """
        for correct in results:
            self.record(correct)

    def record_loss(self, loss: float) -> None:
        """
        Record a single loss value for grok threshold tracking.

        Args:
            loss: The loss value for this training step

        Note:
            The loss window is separate from the accuracy window.
            When the loss window is full (GROK_WINDOW_SIZE steps),
            the oldest loss is automatically discarded.
        """
        self.loss_window.append(loss)

    @property
    def average_loss(self) -> float:
        """
        Current average loss within the loss window.

        Returns:
            Average loss value, or 0.0 if no loss values recorded

        Note:
            This is the key metric for grok threshold graduation.
            It reflects only the most recent GROK_WINDOW_SIZE samples.
        """
        if len(self.loss_window) == 0:
            return 0.0
        return sum(self.loss_window) / len(self.loss_window)

    @property
    def loss_sample_count(self) -> int:
        """
        Number of loss values currently in the loss window.

        Returns:
            Count of loss samples (0 to GROK_WINDOW_SIZE)
        """
        return len(self.loss_window)

    def meets_grok_threshold(self) -> bool:
        """
        Check if the grok threshold for graduation is met.

        The grok threshold requires:
        1. At least grok_window_size loss samples recorded
        2. Average loss over those samples <= grok_loss_threshold

        Returns:
            True if average loss over last grok_window_size steps is <= grok_loss_threshold
            and we have at least grok_window_size samples

        Note:
            This is an additional graduation criterion beyond accuracy.
            A stage may require BOTH accuracy threshold AND grok threshold
            to be met for graduation.
        """
        if self.loss_sample_count < self.grok_window_size:
            return False
        return self.average_loss <= self.grok_loss_threshold

    def record_eval(self, aime_accuracy: float, eval_loss: float) -> None:
        """
        Record an evaluation result for graduation tracking.

        Args:
            aime_accuracy: AIME exact match accuracy (0.0 to 1.0)
            eval_loss: Evaluation loss value

        Note:
            Both values are stored in rolling windows of size EVAL_WINDOW_SIZE (4).
            Graduation requires all 4 evals to have 100% AIME accuracy
            and the most recent eval loss to be below EVAL_LOSS_THRESHOLD (0.1).
        """
        self.eval_aime_window.append(aime_accuracy)
        self.eval_loss_window.append(eval_loss)

    @property
    def eval_count(self) -> int:
        """Number of evals recorded in the window."""
        return len(self.eval_aime_window)

    @property
    def last_eval_loss(self) -> Optional[float]:
        """Most recent eval loss, or None if no evals recorded."""
        if len(self.eval_loss_window) == 0:
            return None
        return self.eval_loss_window[-1]

    @property
    def all_evals_perfect(self) -> bool:
        """
        Check if all evals in the window have 100% AIME accuracy.

        Returns:
            True if window is full AND all AIME accuracies are 1.0
        """
        if len(self.eval_aime_window) < self.eval_window_size:
            return False
        return all(acc >= self.eval_aime_threshold for acc in self.eval_aime_window)

    def meets_eval_graduation_threshold(self) -> bool:
        """
        Check if eval-based graduation criteria are met.

        Graduation requires:
        1. Last 4 evals all had AIME accuracy of 1.0 (100%)
        2. Most recent eval loss is below 0.1

        Returns:
            True if both criteria are met
        """
        # Need full window of evals
        if len(self.eval_aime_window) < self.eval_window_size:
            return False

        # All evals must have 100% AIME accuracy
        if not self.all_evals_perfect:
            return False

        # Most recent eval loss must be below threshold
        if self.last_eval_loss is None or self.last_eval_loss >= self.eval_loss_threshold:
            return False

        return True

    def get_eval_window_contents(self) -> dict:
        """
        Get copy of eval window contents for serialization.

        Returns:
            Dict with 'aime' and 'loss' lists
        """
        return {
            'aime': list(self.eval_aime_window),
            'loss': list(self.eval_loss_window),
        }

    def restore_eval_windows(self, contents: dict) -> None:
        """
        Restore eval windows from saved contents.

        Args:
            contents: Dict with 'aime' and 'loss' lists
        """
        if 'aime' in contents:
            self.eval_aime_window = deque(contents['aime'], maxlen=self.eval_window_size)
        if 'loss' in contents:
            self.eval_loss_window = deque(contents['loss'], maxlen=self.eval_window_size)

    @property
    def accuracy(self) -> float:
        """
        Current rolling accuracy within the window.

        Returns:
            Accuracy in range [0.0, 1.0], or 0.0 if no samples recorded

        Note:
            This is the key metric for graduation decisions. It reflects
            only the most recent `window_size` samples, not all-time accuracy.
        """
        if len(self.window) == 0:
            return 0.0
        return sum(self.window) / len(self.window)

    @property
    def sample_count(self) -> int:
        """
        Number of samples currently in the rolling window.

        Returns:
            Count of samples (0 to window_size)
        """
        return len(self.window)

    @property
    def total_recorded(self) -> int:
        """
        Total samples ever recorded for this stage.

        Returns:
            Cumulative count across all time (not just window)
        """
        return self._total_recorded

    @property
    def total_correct(self) -> int:
        """
        Total correct answers ever recorded for this stage.

        Returns:
            Cumulative correct count across all time
        """
        return self._total_correct

    @property
    def all_time_accuracy(self) -> float:
        """
        All-time accuracy (not windowed).

        Returns:
            Overall accuracy from all recorded samples
        """
        if self._total_recorded == 0:
            return 0.0
        return self._total_correct / self._total_recorded

    @property
    def is_graduation_eligible(self) -> bool:
        """
        Whether enough samples exist for graduation consideration.

        Graduation requires at least `min_samples` to ensure statistical
        significance of the accuracy measurement.

        Returns:
            True if sample_count >= min_samples
        """
        return self.sample_count >= self.min_samples

    @property
    def is_window_full(self) -> bool:
        """
        Whether the rolling window is at capacity.

        Returns:
            True if sample_count == window_size
        """
        return self.sample_count >= self.window_size

    @property
    def correct_in_window(self) -> int:
        """
        Count of correct answers in current window.

        Returns:
            Number of True values in window
        """
        return sum(self.window)

    @property
    def incorrect_in_window(self) -> int:
        """
        Count of incorrect answers in current window.

        Returns:
            Number of False values in window
        """
        return self.sample_count - self.correct_in_window

    def needs_samples(self, target_accuracy: float) -> int:
        """
        Calculate how many more correct samples needed to reach target accuracy.

        This is useful for estimating time to graduation.

        Args:
            target_accuracy: Desired accuracy (e.g., 0.98)

        Returns:
            Estimated additional correct samples needed.
            Returns 0 if already at or above target.
            Returns -1 if mathematically impossible with current window.
        """
        if self.accuracy >= target_accuracy:
            return 0

        if not self.is_window_full:
            # Can still add more samples
            current_correct = self.correct_in_window
            current_total = self.sample_count
            remaining = self.window_size - current_total

            # Best case: all remaining are correct
            best_accuracy = (current_correct + remaining) / self.window_size
            if best_accuracy < target_accuracy:
                return -1  # Impossible without replacing incorrect

            # Calculate needed
            needed_correct = int(target_accuracy * self.window_size)
            additional_needed = needed_correct - current_correct
            return max(0, additional_needed)

        else:
            # Window is full, need to replace incorrect with correct
            needed_correct = int(target_accuracy * self.window_size)
            current_correct = self.correct_in_window
            return max(0, needed_correct - current_correct)

    def reset(self) -> None:
        """
        Clear all recorded data.

        Use sparingly - this erases training history for this stage.
        """
        self.window.clear()
        self._total_recorded = 0
        self._total_correct = 0
        self.loss_window.clear()
        self.eval_aime_window.clear()
        self.eval_loss_window.clear()

    def get_window_contents(self) -> List[bool]:
        """
        Get copy of window contents for serialization.

        Returns:
            List of boolean values from the window
        """
        return list(self.window)

    def get_loss_window_contents(self) -> List[float]:
        """
        Get copy of loss window contents for serialization.

        Returns:
            List of float loss values from the loss window
        """
        return list(self.loss_window)

    def restore_window(self, contents: List[bool]) -> None:
        """
        Restore window from saved contents.

        Args:
            contents: List of boolean values to restore

        Note:
            This replaces the current window. Use for checkpoint loading.
        """
        self.window = deque(contents, maxlen=self.window_size)

    def restore_loss_window(self, contents: List[float]) -> None:
        """
        Restore loss window from saved contents.

        Args:
            contents: List of float loss values to restore

        Note:
            This replaces the current loss window. Use for checkpoint loading.
        """
        self.loss_window = deque(contents, maxlen=GROK_WINDOW_SIZE)

    def __repr__(self) -> str:
        grok_status = "met" if self.meets_grok_threshold() else f"avg={self.average_loss:.4f}"
        eval_status = "met" if self.meets_eval_graduation_threshold() else f"{self.eval_count}/{self.eval_window_size} evals"
        return (
            f"StageMetrics(stage={self.stage}, "
            f"accuracy={self.accuracy:.1%}, "
            f"samples={self.sample_count}/{self.window_size}, "
            f"eligible={self.is_graduation_eligible}, "
            f"grok={grok_status}, "
            f"eval_grad={eval_status})"
        )
