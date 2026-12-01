"""
olympiad_data.runs.checkpointing
================================

Per-stage checkpoint strategies and difficulty scheduling.

This module provides:
- CheckpointManager: Manages checkpoint timing based on strategy
- DifficultyScheduler: Schedules difficulty progression within stages

Checkpoint Modes:
- interval: Save every N steps (most common)
- on_complete: Save only when stage completes
- on_enter: Save when entering a stage (good for restore points)
- never: No checkpoints (for short debug stages)

Difficulty schedules are deprecated. Legacy schedule configs still load, but
runtime generation difficulty is frozen to the canonical default.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Literal, Union

from olympiad_data.core.constants import DEFAULT_GENERATION_DIFFICULTY

from .schema import CheckpointStrategy


__all__ = [
    "CheckpointManager",
    "CheckpointEvent",
    "DifficultyScheduler",
    "get_difficulty_at_progress",
    "create_checkpoint_path",
    "find_latest_checkpoint",
]


# Checkpoint event types
CheckpointEvent = Literal[
    "interval",      # Regular interval checkpoint
    "stage_enter",   # Entering a new stage
    "stage_complete", # Stage completed
    "manual",        # Manually triggered
]


@dataclass
class CheckpointManager:
    """
    Manages checkpoint timing based on per-stage strategy.

    Determines when to save checkpoints based on:
    - Configured strategy (interval, on_complete, on_enter, never)
    - Current step count
    - Stage transitions

    Attributes:
        strategy: The CheckpointStrategy configuration
        stage_id: Current stage ID
        steps_since_checkpoint: Steps since last checkpoint
        total_checkpoints: Total checkpoints saved this stage
        last_checkpoint_step: Step number of last checkpoint

    Example:
        >>> manager = CheckpointManager(
        ...     strategy=CheckpointStrategy(mode="interval", interval_steps=1000),
        ...     stage_id="2.1"
        ... )
        >>> # Training loop
        >>> for step in range(10000):
        ...     if manager.should_checkpoint(step):
        ...         save_checkpoint()
        ...         manager.record_checkpoint(step)
    """

    strategy: CheckpointStrategy
    stage_id: str
    steps_since_checkpoint: int = 0
    total_checkpoints: int = 0
    last_checkpoint_step: Optional[int] = None
    _entered: bool = False  # Track if on_enter checkpoint was saved

    def should_checkpoint(
        self,
        step: int,
        event: Optional[CheckpointEvent] = None,
    ) -> bool:
        """
        Check if a checkpoint should be saved now.

        Args:
            step: Current training step
            event: Optional event type (stage_enter, stage_complete, etc.)

        Returns:
            True if checkpoint should be saved

        Example:
            >>> if manager.should_checkpoint(step):
            ...     save_checkpoint()
            ...     manager.record_checkpoint(step)
        """
        mode = self.strategy.mode

        # Never mode - no checkpoints except manual
        if mode == "never":
            return event == "manual"

        # Manual always saves
        if event == "manual":
            return True

        # Handle specific events
        if event == "stage_enter" and mode == "on_enter":
            return not self._entered  # Only once per stage

        if event == "stage_complete" and mode in ("on_complete", "on_enter"):
            return True

        # Interval mode - check step count
        if mode == "interval":
            interval = self.strategy.interval_steps or 1000
            if self.last_checkpoint_step is None:
                return step >= interval
            return (step - self.last_checkpoint_step) >= interval

        return False

    def record_checkpoint(self, step: int, event: Optional[CheckpointEvent] = None) -> None:
        """
        Record that a checkpoint was saved.

        Args:
            step: Step at which checkpoint was saved
            event: Event that triggered the checkpoint
        """
        self.steps_since_checkpoint = 0
        self.total_checkpoints += 1
        self.last_checkpoint_step = step

        if event == "stage_enter":
            self._entered = True

    def on_stage_enter(self, stage_id: str) -> bool:
        """
        Handle entering a new stage.

        Args:
            stage_id: The new stage ID

        Returns:
            True if checkpoint should be saved (on_enter mode)
        """
        self.stage_id = stage_id
        self._entered = False
        return self.should_checkpoint(0, event="stage_enter")

    def on_stage_complete(self, step: int) -> bool:
        """
        Handle stage completion.

        Args:
            step: Current step when stage completed

        Returns:
            True if checkpoint should be saved
        """
        return self.should_checkpoint(step, event="stage_complete")

    def record_step(self) -> None:
        """Record a training step."""
        self.steps_since_checkpoint += 1

    def get_checkpoint_metadata(self, step: int, event: CheckpointEvent) -> Dict[str, Any]:
        """
        Get metadata to include in checkpoint.

        Args:
            step: Current step
            event: Event triggering checkpoint

        Returns:
            Dict with checkpoint metadata
        """
        return {
            "stage_id": self.stage_id,
            "step": step,
            "event": event,
            "checkpoint_number": self.total_checkpoints + 1,
            "save_optimizer": self.strategy.save_optimizer,
            "save_curriculum": self.strategy.save_curriculum,
        }


@dataclass
class DifficultyScheduler:
    """
    Deprecated compatibility wrapper for legacy difficulty schedules.

    Legacy configs may still specify linear, cosine, or step schedules, but
    runtime generation difficulty is frozen to the canonical default.

    Attributes:
        schedule: Schedule type ("linear", "cosine", "step")
        start_difficulty: Starting difficulty (0.0-1.0)
        end_difficulty: Ending difficulty (0.0-1.0)
        total_steps: Total steps for the schedule
        step_thresholds: For "step" mode, progress thresholds for increases

    Example:
        >>> scheduler = DifficultyScheduler(
        ...     schedule="linear",
        ...     start_difficulty=0.3,
        ...     end_difficulty=0.8,
        ...     total_steps=10000
        ... )
        >>> scheduler.get_difficulty(0)
        1.0
    """

    schedule: Literal["linear", "cosine", "step"]
    start_difficulty: float
    end_difficulty: float
    total_steps: int
    step_thresholds: List[float] = field(default_factory=lambda: [0.25, 0.5, 0.75])

    def __post_init__(self) -> None:
        """Validate scheduler configuration."""
        if not 0.0 <= self.start_difficulty <= 1.0:
            raise ValueError(
                f"start_difficulty must be in [0.0, 1.0], got {self.start_difficulty}"
            )
        if not 0.0 <= self.end_difficulty <= 1.0:
            raise ValueError(
                f"end_difficulty must be in [0.0, 1.0], got {self.end_difficulty}"
            )
        if self.total_steps < 1:
            raise ValueError(f"total_steps must be >= 1, got {self.total_steps}")

    def get_difficulty(self, step: int) -> float:
        """
        Get frozen runtime difficulty for a given step.

        Args:
            step: Current step number

        Returns:
            Canonical runtime difficulty.
        """
        return DEFAULT_GENERATION_DIFFICULTY

    def _linear_schedule(self, progress: float) -> float:
        """Linear interpolation between start and end."""
        return self.start_difficulty + progress * (self.end_difficulty - self.start_difficulty)

    def _cosine_schedule(self, progress: float) -> float:
        """
        Cosine annealing schedule.

        Starts slow, speeds up in the middle, slows down at end.
        Uses the standard cosine annealing formula.
        """
        # Cosine annealing: 0.5 * (1 - cos(pi * progress))
        cosine_factor = 0.5 * (1 - math.cos(math.pi * progress))
        return self.start_difficulty + cosine_factor * (self.end_difficulty - self.start_difficulty)

    def _step_schedule(self, progress: float) -> float:
        """
        Step function schedule.

        Difficulty increases in discrete steps at threshold points.
        """
        thresholds = sorted(self.step_thresholds)
        n_steps = len(thresholds) + 1  # Including start and after last threshold
        diff_range = self.end_difficulty - self.start_difficulty

        # Count how many thresholds we've passed
        steps_passed = sum(1 for t in thresholds if progress >= t)

        # Calculate difficulty for this step
        difficulty = self.start_difficulty + (steps_passed / n_steps) * diff_range
        return min(difficulty, self.end_difficulty)


def get_difficulty_at_progress(
    progress: float,
    start_difficulty: float,
    end_difficulty: float,
    schedule: str = "linear",
) -> float:
    """
    Compatibility helper for legacy progress-based difficulty calls.

    Args:
        progress: Progress through stage (0.0-1.0)
        start_difficulty: Starting difficulty
        end_difficulty: Ending difficulty
        schedule: Schedule type ("linear", "cosine", "step")

    Returns:
        Canonical runtime difficulty.

    Example:
        >>> get_difficulty_at_progress(0.5, 0.3, 0.8, "linear")
        1.0
    """
    return DEFAULT_GENERATION_DIFFICULTY


def create_checkpoint_path(
    base_dir: Union[str, Path],
    stage_id: str,
    step: int,
    event: CheckpointEvent,
    prefix: str = "checkpoint",
) -> Path:
    """
    Generate a checkpoint file path.

    Format: {base_dir}/{prefix}_{stage_id}_{event}_{step}.pt

    Args:
        base_dir: Base checkpoint directory
        stage_id: Current stage ID
        step: Current step
        event: Checkpoint event type
        prefix: Filename prefix

    Returns:
        Path to checkpoint file

    Example:
        >>> create_checkpoint_path("checkpoints", "2.1", 5000, "interval")
        Path("checkpoints/checkpoint_2-1_interval_step5000.pt")
    """
    base_dir = Path(base_dir)
    base_dir.mkdir(parents=True, exist_ok=True)

    # Sanitize stage_id for filename (2.1 -> 2-1)
    safe_stage = stage_id.replace(".", "-")

    filename = f"{prefix}_{safe_stage}_{event}_step{step}.pt"
    return base_dir / filename


def find_latest_checkpoint(
    base_dir: Union[str, Path],
    stage_id: Optional[str] = None,
    prefix: str = "checkpoint",
) -> Optional[Path]:
    """
    Find the most recent checkpoint file.

    Args:
        base_dir: Directory to search
        stage_id: Optional stage ID filter
        prefix: Checkpoint prefix to match

    Returns:
        Path to latest checkpoint, or None if none found
    """
    base_dir = Path(base_dir)
    if not base_dir.exists():
        return None

    pattern = f"{prefix}_*.pt"
    if stage_id:
        safe_stage = stage_id.replace(".", "-")
        pattern = f"{prefix}_{safe_stage}_*.pt"

    checkpoints = list(base_dir.glob(pattern))
    if not checkpoints:
        return None

    # Sort by modification time, return most recent
    return max(checkpoints, key=lambda p: p.stat().st_mtime)
