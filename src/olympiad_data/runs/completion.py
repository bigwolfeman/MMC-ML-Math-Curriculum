#!/usr/bin/env python3
"""
Completion criteria tracking for training runs.

This module provides CompletionTracker for monitoring when a substage training
run should complete based on various criteria:

- aime_accuracy: N consecutive perfect AIME evaluations (100% accuracy)
- steps: Fixed step count completion
- loss: Held-out loss threshold completion (mean of the last N held-out evals)

All modes support timeout_steps as a safety limit to prevent infinite training.

The loss of mode "loss" is fed by ``record_heldout_loss`` only: the token NLL of
a held-out batch of the stage (seeds the training stream never draws). The
training-batch loss is never a graduation signal: it mixes in review rows, and
a memorised training stream reaches any threshold without generalising.

Example:
    >>> from olympiad_data.runs.completion import create_tracker
    >>>
    >>> # Track until 3 consecutive perfect AIME evals
    >>> tracker = create_tracker(
    ...     mode="aime_accuracy",
    ...     target=3,
    ...     timeout_steps=100000
    ... )
    >>>
    >>> # Record training steps
    >>> for step in range(1000):
    ...     tracker.record_step(step)
    ...     if step % 100 == 0:
    ...         # Record AIME evaluation
    ...         perfect = evaluate_aime()
    ...         tracker.record_eval(step, perfect=perfect)
    ...
    ...     result = tracker.check()
    ...     if result.is_complete:
    ...         print(f"Complete: {result.reason}")
    ...         break
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Any, Dict, Literal, Optional

__all__ = [
    "CompletionResult",
    "CompletionTracker",
    "create_tracker",
]


CompletionMode = Literal["aime_accuracy", "steps", "loss", "token_budget", "samples"]


@dataclass
class CompletionResult:
    """Result from checking completion criteria.

    Attributes:
        is_complete: Whether the substage is complete
        reason: Human-readable reason for completion (if complete)
        metadata: Additional information about completion state
    """
    is_complete: bool
    reason: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    timed_out: bool = False


class CompletionTracker:
    """Tracks completion criteria for a training substage.

    Supports three completion modes:

    1. aime_accuracy: Complete after N consecutive perfect AIME evaluations
       - Tracks consecutive perfect evals (100% accuracy)
       - Resets counter on any imperfect eval
       - Use for stages where AIME performance is the goal

    2. steps: Complete after fixed step count
       - Simple step counter
       - Use for exploratory or time-boxed training

    3. loss: Complete when the held-out loss drops to the threshold
       - Fed by record_heldout_loss() (held-out evaluations only)
       - Completes when the mean of the last loss_window_size values <= threshold

    All modes support timeout_steps as a safety limit.

    Attributes:
        mode: Completion mode ("aime_accuracy", "steps", "loss")
        target: Target value (consecutive evals, step count, or loss threshold)
        timeout_steps: Maximum steps before forced completion
        current_step: Current training step
        consecutive_perfect: Count of consecutive perfect AIME evals (aime_accuracy mode)
        recent_losses: Sliding window of recent losses (loss mode)
        loss_window_size: Size of loss averaging window
        manually_completed: Whether completion was manually triggered
    """

    def __init__(
        self,
        mode: CompletionMode,
        target: float,
        timeout_steps: Optional[int] = None,
        loss_window_size: int = 100,
    ):
        """Initialize completion tracker.

        Args:
            mode: Completion mode ("aime_accuracy", "steps", "loss")
            target: Target value for completion
                - aime_accuracy: Number of consecutive perfect evals required
                - steps: Total steps before completion
                - loss: Loss threshold for completion
            timeout_steps: Maximum steps before forced completion (optional)
            loss_window_size: Number of held-out losses to average (loss mode only)

        Raises:
            ValueError: If mode is invalid or target is invalid for mode
        """
        if mode not in ("aime_accuracy", "steps", "loss", "token_budget", "samples"):
            raise ValueError(f"Invalid mode: {mode}")

        if mode == "aime_accuracy" and (target <= 0 or target != int(target)):
            raise ValueError(f"aime_accuracy target must be positive integer, got {target}")

        if mode == "steps" and (target <= 0 or target != int(target)):
            raise ValueError(f"steps target must be positive integer, got {target}")

        if mode == "loss" and target <= 0:
            raise ValueError(f"loss target must be positive, got {target}")

        if mode == "token_budget" and (target <= 0 or target != int(target)):
            raise ValueError(f"token_budget target must be positive integer, got {target}")

        if mode == "samples" and (target <= 0 or target != int(target)):
            raise ValueError(f"samples target must be positive integer, got {target}")

        if timeout_steps is not None and timeout_steps <= 0:
            raise ValueError(f"timeout_steps must be positive, got {timeout_steps}")

        self.mode = mode
        self.target = target
        self.timeout_steps = timeout_steps
        self.loss_window_size = loss_window_size

        # State
        self.current_step = 0
        self.start_step: Optional[int] = None  # Set on first record_step
        self.steps_in_stage = 0  # Elapsed steps within this stage
        self.consecutive_perfect = 0
        self.recent_losses: deque[float] = deque(maxlen=loss_window_size)
        self.manually_completed = False
        self.nonpad_tokens = 0
        # Set by mark_not_graduated() when a step cap ends the stage without
        # its criterion (CompletionCriteria.on_timeout="advance").
        self.not_graduated_reason: Optional[str] = None
        # Cumulative training examples consumed while this stage is active
        # (mode="samples"). Batch-size invariant: fixes data exposure, lets the
        # step count float with batch. Accumulated via record_samples().
        self.samples_in_stage = 0

    def record_samples(self, n_samples: int) -> None:
        """Record training examples consumed by the current stage (samples mode).

        Args:
            n_samples: Number of examples in the batch just consumed (the batch
                dimension, not tokens). Pass the actual batch size so variable
                or short final batches accumulate exactly.
        """
        if n_samples < 0:
            raise ValueError(f"n_samples must be non-negative, got {n_samples}")
        self.samples_in_stage += int(n_samples)

    def record_step(self, step: int) -> None:
        """Record a training step.

        Args:
            step: Current training step number (global)
        """
        # Track start step for elapsed time calculation
        if self.start_step is None:
            self.start_step = step

        self.current_step = step
        self.steps_in_stage = step - self.start_step

    def record_heldout_loss(self, step: int, loss: float) -> None:
        """Record the token NLL of one held-out evaluation (mode "loss").

        Args:
            step: Step at which the held-out batch was scored
            loss: Mean token NLL over the held-out batch's supervised tokens

        Raises:
            ValueError: in any other mode (a caller that feeds a loss to an
                accuracy tracker has wired the wrong signal), or for a loss
                that is not a finite non-negative number.
        """
        if self.mode != "loss":
            raise ValueError(f"record_heldout_loss() on a {self.mode!r} tracker")
        value = float(loss)
        if not value >= 0.0 or value == float("inf"):
            raise ValueError(f"held-out loss must be finite and >= 0, got {loss!r}")
        self.recent_losses.append(value)

    def mark_not_graduated(self, reason: str) -> None:
        """Record that the stage ended on its step cap without its criterion."""
        self.not_graduated_reason = str(reason)

    def record_eval(
        self,
        step: int,
        perfect: Optional[bool] = None,
        accuracy: Optional[float] = None,
    ) -> None:
        """Record an AIME evaluation result.

        Args:
            step: Step at which evaluation occurred
            perfect: Whether evaluation was perfect (100% accuracy)
            accuracy: Accuracy score (0-1). If provided and perfect is None,
                     perfect is inferred as accuracy == 1.0

        Note:
            Only relevant for aime_accuracy mode.
        """
        if self.mode != "aime_accuracy":
            return

        # Infer perfect from accuracy if not provided
        if perfect is None and accuracy is not None:
            perfect = (accuracy >= 1.0)

        if perfect is None:
            return

        if perfect:
            self.consecutive_perfect += 1
        else:
            # Reset on any imperfect evaluation
            self.consecutive_perfect = 0

    def record_tokens(self, nonpad_tokens: int) -> None:
        """Record exact non-padding tokens consumed by the current stage."""
        if nonpad_tokens < 0:
            raise ValueError(f"nonpad_tokens must be non-negative, got {nonpad_tokens}")
        self.nonpad_tokens += int(nonpad_tokens)

    def mark_complete(self, reason: str = "Manual completion") -> None:
        """Manually mark substage as complete.

        Args:
            reason: Reason for manual completion
        """
        self.manually_completed = True
        self._manual_reason = reason

    def check(self) -> CompletionResult:
        """Check if completion criteria are met.

        Returns:
            CompletionResult with completion status and reason
        """
        # Check manual completion first
        if self.manually_completed:
            return CompletionResult(
                is_complete=True,
                reason=getattr(self, "_manual_reason", "Manual completion"),
                metadata={"step": self.current_step}
            )

        # Check timeout (based on elapsed steps in this stage, not global step)
        if self.timeout_steps is not None and self.steps_in_stage >= self.timeout_steps:
            return CompletionResult(
                is_complete=False,
                reason=f"Timeout: {self.steps_in_stage} steps in stage (limit: {self.timeout_steps})",
                metadata={"step": self.current_step},
                timed_out=True,
            )

        # Check mode-specific criteria
        if self.mode == "aime_accuracy":
            if self.consecutive_perfect >= self.target:
                return CompletionResult(
                    is_complete=True,
                    reason=f"Achieved {int(self.target)} consecutive perfect AIME evaluations",
                    metadata={
                        "step": self.current_step,
                        "consecutive_perfect": self.consecutive_perfect,
                    }
                )
            return CompletionResult(
                is_complete=False,
                metadata={
                    "step": self.current_step,
                    "consecutive_perfect": self.consecutive_perfect,
                    "target": int(self.target),
                }
            )

        elif self.mode == "steps":
            if self.current_step >= self.target:
                return CompletionResult(
                    is_complete=True,
                    reason=f"Completed {int(self.target)} training steps",
                    metadata={"step": self.current_step}
                )
            return CompletionResult(
                is_complete=False,
                metadata={
                    "step": self.current_step,
                    "target": int(self.target),
                }
            )

        elif self.mode == "loss":
            if len(self.recent_losses) >= self.loss_window_size:
                avg_loss = sum(self.recent_losses) / len(self.recent_losses)
                if avg_loss <= self.target:
                    return CompletionResult(
                        is_complete=True,
                        reason=f"Loss {avg_loss:.6f} below threshold {self.target:.6f}",
                        metadata={
                            "step": self.current_step,
                            "avg_loss": avg_loss,
                            "threshold": self.target,
                        }
                    )
                return CompletionResult(
                    is_complete=False,
                    metadata={
                        "step": self.current_step,
                        "avg_loss": avg_loss,
                        "threshold": self.target,
                        "window_fill": len(self.recent_losses),
                    }
                )
            # Not enough samples yet
            return CompletionResult(
                is_complete=False,
                metadata={
                    "step": self.current_step,
                    "window_fill": len(self.recent_losses),
                    "window_size": self.loss_window_size,
                }
            )

        elif self.mode == "token_budget":
            if self.nonpad_tokens >= self.target:
                return CompletionResult(
                    is_complete=True,
                    reason=(
                        f"Consumed {self.nonpad_tokens} non-padding tokens "
                        f"(target: {int(self.target)})"
                    ),
                    metadata={
                        "step": self.current_step,
                        "nonpad_tokens": self.nonpad_tokens,
                        "target": int(self.target),
                    },
                )
            return CompletionResult(
                is_complete=False,
                metadata={
                    "step": self.current_step,
                    "nonpad_tokens": self.nonpad_tokens,
                    "target": int(self.target),
                },
            )

        elif self.mode == "samples":
            if self.samples_in_stage >= self.target:
                return CompletionResult(
                    is_complete=True,
                    reason=(
                        f"Consumed {self.samples_in_stage} training samples "
                        f"(target: {int(self.target)})"
                    ),
                    metadata={
                        "step": self.current_step,
                        "samples_in_stage": self.samples_in_stage,
                        "target": int(self.target),
                    },
                )
            return CompletionResult(
                is_complete=False,
                metadata={
                    "step": self.current_step,
                    "samples_in_stage": self.samples_in_stage,
                    "target": int(self.target),
                },
            )

        # Should never reach here
        return CompletionResult(is_complete=False)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize tracker state to dictionary.

        Returns:
            Dictionary representation suitable for JSON serialization
        """
        state = {
            "mode": self.mode,
            "target": self.target,
            "timeout_steps": self.timeout_steps,
            "loss_window_size": self.loss_window_size,
            "current_step": self.current_step,
            "start_step": self.start_step,
            "steps_in_stage": self.steps_in_stage,
            "consecutive_perfect": self.consecutive_perfect,
            "recent_losses": list(self.recent_losses),
            "manually_completed": self.manually_completed,
            "nonpad_tokens": self.nonpad_tokens,
            "samples_in_stage": self.samples_in_stage,
            "not_graduated_reason": self.not_graduated_reason,
        }

        if self.manually_completed:
            state["manual_reason"] = getattr(self, "_manual_reason", "Manual completion")

        return state

    def load_progress_state_dict(self, state: Dict[str, Any]) -> None:
        """Restore checkpoint progress while retaining the runtime policy.

        A checkpoint owns the model state and the progress already made within
        a stage. The current Hydra config owns completion mode, target, timeout,
        and loss-window policy. This separation permits intentional policy
        changes, such as disabling timeouts, without erasing stage progress.
        """
        checkpoint_mode = state["mode"]
        if checkpoint_mode != self.mode:
            raise ValueError(
                "completion tracker mode changed across resume: "
                f"checkpoint={checkpoint_mode}, runtime={self.mode}"
            )

        self.current_step = int(state["current_step"])
        start_step = state.get("start_step")
        self.start_step = None if start_step is None else int(start_step)
        self.steps_in_stage = int(state.get("steps_in_stage", 0))
        self.consecutive_perfect = int(state.get("consecutive_perfect", 0))
        self.recent_losses = deque(
            (float(value) for value in state.get("recent_losses", [])),
            maxlen=self.loss_window_size,
        )
        self.manually_completed = bool(state.get("manually_completed", False))
        self.nonpad_tokens = int(state.get("nonpad_tokens", 0))
        self.samples_in_stage = int(state.get("samples_in_stage", 0))
        reason = state.get("not_graduated_reason")
        self.not_graduated_reason = None if reason is None else str(reason)

        if state.get("manual_reason"):
            self._manual_reason = str(state["manual_reason"])
        elif hasattr(self, "_manual_reason"):
            del self._manual_reason

    @classmethod
    def from_dict(cls, state: Dict[str, Any]) -> CompletionTracker:
        """Restore tracker from serialized state.

        Args:
            state: Dictionary from to_dict()

        Returns:
            Restored CompletionTracker instance
        """
        tracker = cls(
            mode=state["mode"],
            target=state["target"],
            timeout_steps=state.get("timeout_steps"),
            loss_window_size=state.get("loss_window_size", 100),
        )

        tracker.current_step = state["current_step"]
        tracker.start_step = state.get("start_step")
        tracker.steps_in_stage = state.get("steps_in_stage", 0)
        tracker.consecutive_perfect = state["consecutive_perfect"]
        tracker.recent_losses = deque(state["recent_losses"], maxlen=tracker.loss_window_size)
        tracker.manually_completed = state["manually_completed"]
        tracker.nonpad_tokens = int(state.get("nonpad_tokens", 0))
        tracker.samples_in_stage = int(state.get("samples_in_stage", 0))
        reason = state.get("not_graduated_reason")
        tracker.not_graduated_reason = None if reason is None else str(reason)

        if state.get("manual_reason"):
            tracker._manual_reason = state["manual_reason"]

        return tracker


def create_tracker(
    mode: CompletionMode,
    target: float,
    timeout_steps: Optional[int] = None,
    loss_window_size: int = 100,
) -> CompletionTracker:
    """Create a completion tracker with specified criteria.

    Factory function for creating CompletionTracker instances with
    cleaner syntax than direct instantiation.

    Args:
        mode: Completion mode ("aime_accuracy", "steps", "loss")
        target: Target value for completion
        timeout_steps: Maximum steps before forced completion (optional)
        loss_window_size: Number of held-out losses to average (loss mode only)

    Returns:
        Configured CompletionTracker instance

    Example:
        >>> # Complete after 3 consecutive perfect AIME evals
        >>> tracker = create_tracker("aime_accuracy", target=3, timeout_steps=50000)
        >>>
        >>> # Complete after 10000 steps
        >>> tracker = create_tracker("steps", target=10000)
        >>>
        >>> # Complete when the mean of the last 3 held-out losses <= 0.5
        >>> tracker = create_tracker("loss", target=0.5, loss_window_size=3)
    """
    return CompletionTracker(
        mode=mode,
        target=target,
        timeout_steps=timeout_steps,
        loss_window_size=loss_window_size,
    )
