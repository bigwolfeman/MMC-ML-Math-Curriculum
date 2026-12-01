"""
olympiad_data.runs.executor
============================

Orchestration layer for executing training runs across multiple stages.

This module provides:
- ExecutionState: Persistent state for run execution
- StageContext: Per-stage training context with completion tracking
- RunExecutor: Main orchestrator that manages stage progression
- execute_run(): Convenience function for complete run execution

The executor bridges the gap between configuration (RunConfig) and actual
training by managing:
- Stage sequencing and iteration
- Completion tracking per stage
- Checkpoint management per stage
- Resume/skip logic for interrupted runs
- State persistence across restarts

Example:
    >>> from olympiad_data.runs import RunConfig, execute_run
    >>>
    >>> config = RunConfig.from_yaml("arithmetic_v1.yaml")
    >>> executor = RunExecutor(config, checkpoint_dir="checkpoints/run1")
    >>>
    >>> for stage_ctx in executor.stages():
    ...     print(f"Training {stage_ctx.stage_id}")
    ...     for step in range(10000):
    ...         loss = train_step()
    ...         stage_ctx.record_step(step)
    ...
    ...         if step % 100 == 0:
    ...             accuracy = evaluate()
    ...             stage_ctx.record_eval(step, accuracy=accuracy)
    ...
    ...         if stage_ctx.should_checkpoint(step):
    ...             save_checkpoint()
    ...
    ...         if stage_ctx.is_complete:
    ...             break
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

from olympiad_data.core.constants import DEFAULT_GENERATION_DIFFICULTY

from .schema import CompletionCriteria, RunConfig, StageSpec
from .completion import CompletionTracker, CompletionResult, create_tracker
from .checkpointing import CheckpointManager, CheckpointEvent
from .loader import resolve_config_path


__all__ = [
    "tracker_for_criteria",
    "ExecutionState",
    "StageContext",
    "RunExecutor",
    "execute_run",
    "execute_run_chain",
]


def tracker_for_criteria(criteria: CompletionCriteria) -> CompletionTracker:
    """The CompletionTracker for one stage's CompletionCriteria.

    The one mapping from criteria to tracker (the trainer and the executor
    both call it), so a mode's target and loss window cannot drift apart.
    """
    targets = {
        "aime_accuracy": criteria.consecutive_perfect_evals,
        "steps": criteria.max_steps,
        "loss": criteria.loss_threshold,
        "token_budget": criteria.target_nonpad_tokens,
        "samples": criteria.target_samples,
    }
    return create_tracker(
        mode=criteria.mode,
        target=targets[criteria.mode],
        timeout_steps=criteria.timeout_steps,
        loss_window_size=criteria.loss_window,
    )


# =============================================================================
# ExecutionState
# =============================================================================

@dataclass
class ExecutionState:
    """
    Persistent state for run execution.

    Tracks which stages have been completed and maintains execution progress
    across restarts. This is separate from model checkpoints - it's purely
    orchestration state.

    Attributes:
        run_name: Name of the run
        current_stage_index: Index of current stage in config
        completed_stages: Set of stage IDs that have completed
        stage_results: Per-stage completion metadata
        total_steps: Total steps across all stages
        current_epoch: Current epoch (1-indexed) in chain execution
        config_chain: List of config names/paths executed in this chain
        original_config_path: Path to the original config that started the chain

    Example:
        >>> state = ExecutionState(run_name="arithmetic_v1")
        >>> state.mark_stage_complete("2.1", {"reason": "3 perfect evals", "step": 5000})
        >>> state.is_stage_complete("2.1")
        True
        >>> state.save("state.json")
        >>> restored = ExecutionState.load("state.json")
    """

    run_name: str
    current_stage_index: int = 0
    completed_stages: set[str] = field(default_factory=set)
    stage_results: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    total_steps: int = 0
    # Chain execution state
    current_epoch: int = 1
    config_chain: List[str] = field(default_factory=list)
    original_config_path: Optional[str] = None

    def mark_stage_complete(
        self,
        stage_id: str,
        result_metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Mark a stage as complete with optional result metadata.

        Args:
            stage_id: Stage identifier
            result_metadata: Optional completion metadata (reason, final metrics, etc.)
        """
        self.completed_stages.add(stage_id)
        if result_metadata:
            self.stage_results[stage_id] = result_metadata

    def is_stage_complete(self, stage_id: str) -> bool:
        """
        Check if a stage has been completed.

        Args:
            stage_id: Stage identifier

        Returns:
            True if stage is complete
        """
        return stage_id in self.completed_stages

    def reset_for_new_epoch(self) -> None:
        """
        Reset stage completion state for a new epoch.

        Keeps run_name, total_steps, current_epoch, config_chain, and
        original_config_path but clears completed_stages and stage_results.
        """
        self.current_stage_index = 0
        self.completed_stages = set()
        self.stage_results = {}

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert to dictionary for JSON serialization.

        Returns:
            Dictionary representation
        """
        result = {
            "run_name": self.run_name,
            "current_stage_index": self.current_stage_index,
            "completed_stages": list(self.completed_stages),
            "stage_results": self.stage_results,
            "total_steps": self.total_steps,
        }
        # Chain state (only include if non-default)
        if self.current_epoch != 1:
            result["current_epoch"] = self.current_epoch
        if self.config_chain:
            result["config_chain"] = self.config_chain
        if self.original_config_path:
            result["original_config_path"] = self.original_config_path
        return result

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ExecutionState:
        """
        Create from dictionary (JSON deserialization).

        Args:
            data: Dictionary from to_dict()

        Returns:
            ExecutionState instance
        """
        return cls(
            run_name=data["run_name"],
            current_stage_index=data.get("current_stage_index", 0),
            completed_stages=set(data.get("completed_stages", [])),
            stage_results=data.get("stage_results", {}),
            total_steps=data.get("total_steps", 0),
            current_epoch=data.get("current_epoch", 1),
            config_chain=data.get("config_chain", []),
            original_config_path=data.get("original_config_path"),
        )

    def save(self, path: str | Path) -> None:
        """
        Save state to JSON file.

        Args:
            path: Path to JSON file
        """
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: str | Path) -> ExecutionState:
        """
        Load state from JSON file.

        Args:
            path: Path to JSON file

        Returns:
            ExecutionState instance

        Raises:
            FileNotFoundError: If file doesn't exist
        """
        path = Path(path)
        with open(path, "r") as f:
            data = json.load(f)
        return cls.from_dict(data)


# =============================================================================
# StageContext
# =============================================================================

@dataclass
class StageContext:
    """
    Per-stage training context.

    Provides a unified interface for training a single stage, including:
    - Completion tracking (AIME accuracy, steps, loss)
    - Checkpoint management
    - Difficulty scheduling
    - Step/eval recording

    This is what the training loop interacts with directly.

    Attributes:
        stage_id: Stage identifier
        stage_spec: Stage configuration
        completion_tracker: Tracks completion criteria
        checkpoint_manager: Manages checkpoint timing
        difficulty_scheduler: Schedules difficulty progression (optional)

    Example:
        >>> # Created by RunExecutor
        >>> for stage_ctx in executor.stages():
        ...     for step in range(10000):
        ...         loss = train_step()
        ...         stage_ctx.record_step(step)
        ...
        ...         if stage_ctx.is_complete:
        ...             break
    """

    stage_id: str
    stage_spec: StageSpec
    completion_tracker: CompletionTracker
    checkpoint_manager: CheckpointManager
    difficulty_scheduler: Optional[Any] = None  # DifficultyScheduler if needed

    def record_step(self, step: int) -> None:
        """
        Record a training step.

        Args:
            step: Current training step
        """
        self.completion_tracker.record_step(step)
        self.checkpoint_manager.record_step()

    def record_heldout_loss(self, step: int, loss: float) -> None:
        """Record the NLL of one held-out batch of this stage (mode "loss")."""
        self.completion_tracker.record_heldout_loss(step, loss)

    def record_eval(
        self,
        step: int,
        perfect: Optional[bool] = None,
        accuracy: Optional[float] = None,
    ) -> None:
        """
        Record an evaluation result.

        Args:
            step: Step at which evaluation occurred
            perfect: Whether evaluation was perfect (100% accuracy)
            accuracy: Accuracy score (0-1)
        """
        self.completion_tracker.record_eval(step, perfect=perfect, accuracy=accuracy)

    def check_completion(self) -> CompletionResult:
        """
        Check if stage is complete.

        Returns:
            CompletionResult with completion status and reason
        """
        return self.completion_tracker.check()

    def should_checkpoint(
        self,
        step: int,
        event: Optional[CheckpointEvent] = None,
    ) -> bool:
        """
        Check if a checkpoint should be saved.

        Args:
            step: Current step
            event: Optional checkpoint event type

        Returns:
            True if checkpoint should be saved
        """
        return self.checkpoint_manager.should_checkpoint(step, event)

    @property
    def is_complete(self) -> bool:
        """Check if stage is complete (convenience property)."""
        return self.check_completion().is_complete

    def get_difficulty(self, step: int) -> float:
        """
        Get current difficulty for step.

        Args:
            step: Current step

        Returns:
            Difficulty value (0.0-1.0)
        """
        return DEFAULT_GENERATION_DIFFICULTY


# =============================================================================
# RunExecutor
# =============================================================================

class RunExecutor:
    """
    Main orchestrator for executing training runs.

    Manages progression through stages, handles resume logic, and maintains
    execution state. The primary interface is the stages() iterator which
    yields StageContext objects for each stage to train.

    IMPORTANT: After training each stage, call finalize_stage() to mark it
    as complete and update state. The iterator itself cannot detect when
    training is done due to how Python generators work.

    Attributes:
        config: Run configuration
        checkpoint_dir: Directory for checkpoints and state
        state: Execution state (progress tracking)
        state_path: Path to state file

    Example:
        >>> config = RunConfig.from_yaml("arithmetic_v1.yaml")
        >>> executor = RunExecutor(config, checkpoint_dir="checkpoints/run1")
        >>>
        >>> for stage_ctx in executor.stages():
        ...     print(f"Training {stage_ctx.stage_id}")
        ...     train_stage(stage_ctx)
        ...     executor.finalize_stage(stage_ctx)  # Mark as complete
        >>>
        >>> # Resume from crash
        >>> executor = RunExecutor(
        ...     config,
        ...     checkpoint_dir="checkpoints/run1",
        ...     resume=True
        ... )
        >>> for stage_ctx in executor.stages():
        ...     # Will skip completed stages
        ...     train_stage(stage_ctx)
        ...     executor.finalize_stage(stage_ctx)
    """

    def __init__(
        self,
        config: RunConfig,
        checkpoint_dir: str | Path,
        state_path: Optional[str | Path] = None,
        resume: bool = False,
    ):
        """
        Initialize run executor.

        Args:
            config: Run configuration
            checkpoint_dir: Directory for checkpoints and state
            state_path: Path to state file (default: checkpoint_dir/state.json)
            resume: If True, load existing state and resume from last position

        Raises:
            FileNotFoundError: If resume=True but state file doesn't exist
        """
        self.config = config
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)

        # Default state path
        if state_path is None:
            state_path = self.checkpoint_dir / "state.json"
        self.state_path = Path(state_path)

        # Load or create state
        if resume:
            if not self.state_path.exists():
                raise FileNotFoundError(
                    f"Cannot resume: state file not found at {self.state_path}"
                )
            self.state = ExecutionState.load(self.state_path)
        else:
            self.state = ExecutionState(run_name=config.name)
            # Save initial state
            self.state.save(self.state_path)

    def stages(self) -> Iterator[StageContext]:
        """
        Iterate through stages to train.

        Yields StageContext for each stage, handling:
        - Skip completed stages if config.skip_completed is True
        - Start from config.resume_from_stage if specified
        - Update execution state during iteration

        IMPORTANT: Call finalize_stage(stage_ctx) after training each stage
        to mark it complete. The iterator cannot detect completion automatically.

        Yields:
            StageContext for each stage to train

        Example:
            >>> for stage_ctx in executor.stages():
            ...     print(f"Training {stage_ctx.stage_id}")
            ...     for step in range(10000):
            ...         train_step()
            ...         if stage_ctx.is_complete:
            ...             break
            ...     executor.finalize_stage(stage_ctx)
        """
        # Determine starting index
        start_idx = self.state.current_stage_index

        # If resume_from_stage is specified, override
        if self.config.resume_from_stage:
            try:
                start_idx = self.config.stage_ids.index(self.config.resume_from_stage)
            except ValueError:
                raise ValueError(
                    f"resume_from_stage '{self.config.resume_from_stage}' not found in config"
                )

        # Iterate through stages
        for idx in range(start_idx, len(self.config.stages)):
            stage_spec = self.config.stages[idx]
            stage_id = stage_spec.stage_id

            # Skip if already completed and skip_completed is True
            if self.config.skip_completed and self.state.is_stage_complete(stage_id):
                continue

            # Update current stage index
            self.state.current_stage_index = idx
            self.state.save(self.state_path)

            # Create stage context
            stage_ctx = self.create_stage_context(stage_id)

            # Notify checkpoint manager of stage entry
            if stage_ctx.checkpoint_manager.on_stage_enter(stage_id):
                # on_enter checkpoint should be saved by training loop
                pass

            yield stage_ctx

    def finalize_stage(self, stage_ctx: StageContext) -> None:
        """
        Finalize a stage after training completes.

        Checks if the stage is complete and marks it in state. This should
        be called after training each stage, even if you break early from
        the training loop.

        Args:
            stage_ctx: The stage context that was trained

        Example:
            >>> for stage_ctx in executor.stages():
            ...     train_stage(stage_ctx)
            ...     executor.finalize_stage(stage_ctx)
        """
        # Check completion
        result = stage_ctx.check_completion()
        if result.is_complete:
            self.state.mark_stage_complete(stage_ctx.stage_id, result.metadata)
            # Move to next stage
            stage_idx = self.config.stage_ids.index(stage_ctx.stage_id)
            self.state.current_stage_index = stage_idx + 1
            self.state.save(self.state_path)

    def create_stage_context(self, stage_id: str) -> StageContext:
        """
        Create a StageContext for a stage.

        Args:
            stage_id: Stage identifier

        Returns:
            StageContext instance

        Raises:
            KeyError: If stage_id not found in config
        """
        stage_spec = self.config.get_stage(stage_id)
        completion_criteria = self.config.get_stage_completion(stage_id)
        checkpoint_strategy = self.config.get_stage_checkpoint(stage_id)

        # Create completion tracker
        tracker = tracker_for_criteria(completion_criteria)

        # Create checkpoint manager
        checkpoint_mgr = CheckpointManager(
            strategy=checkpoint_strategy,
            stage_id=stage_id,
        )

        # Create difficulty scheduler if needed
        difficulty_scheduler = None
        if stage_spec.difficulty_schedule:
            from .checkpointing import DifficultyScheduler

            # Estimate total steps from completion criteria
            total_steps = (
                completion_criteria.max_steps
                if completion_criteria.mode == "steps"
                else completion_criteria.timeout_steps
            )

            difficulty_scheduler = DifficultyScheduler(
                schedule=stage_spec.difficulty_schedule,
                start_difficulty=self.config.get_stage_difficulty(stage_id),
                end_difficulty=stage_spec.difficulty or self.config.default_difficulty,
                total_steps=total_steps,
            )

        return StageContext(
            stage_id=stage_id,
            stage_spec=stage_spec,
            completion_tracker=tracker,
            checkpoint_manager=checkpoint_mgr,
            difficulty_scheduler=difficulty_scheduler,
        )

    def get_progress(self) -> Dict[str, Any]:
        """
        Get execution progress summary.

        Returns:
            Dictionary with progress information:
            - current_stage: Current stage ID (or None if complete)
            - completed_stages: Number of completed stages
            - total_stages: Total number of stages
            - percent_complete: Percentage of stages completed
            - is_complete: Whether run is complete
        """
        total_stages = len(self.config.stages)
        completed_count = len(self.state.completed_stages)
        current_stage = None

        if self.state.current_stage_index < total_stages:
            current_stage = self.config.stages[self.state.current_stage_index].stage_id

        return {
            "current_stage": current_stage,
            "completed_stages": completed_count,
            "total_stages": total_stages,
            "percent_complete": (completed_count / total_stages * 100) if total_stages > 0 else 0,
            "is_complete": self.is_complete(),
        }

    def is_complete(self) -> bool:
        """
        Check if the run is complete.

        Returns:
            True if all stages are complete
        """
        return len(self.state.completed_stages) == len(self.config.stages)

    def get_current_stage(self) -> Optional[str]:
        """
        Get current stage ID.

        Returns:
            Current stage ID, or None if run is complete
        """
        if self.state.current_stage_index < len(self.config.stages):
            return self.config.stages[self.state.current_stage_index].stage_id
        return None


# =============================================================================
# Convenience Functions
# =============================================================================

def execute_run(
    config: RunConfig,
    checkpoint_dir: str | Path,
    train_fn,
    resume: bool = False,
) -> None:
    """
    Execute a complete training run with a provided training function.

    Convenience wrapper around RunExecutor that handles the outer loop
    and stage finalization. The train_fn is called for each stage with
    the StageContext.

    NOTE: This is the simple version that does NOT support chain loading.
    Use execute_run_chain() for epoch repetition and config chaining.

    Args:
        config: Run configuration
        checkpoint_dir: Directory for checkpoints and state
        train_fn: Training function called as train_fn(stage_ctx)
        resume: If True, resume from last checkpoint

    Example:
        >>> def train_stage(stage_ctx: StageContext):
        ...     for step in range(10000):
        ...         loss = train_step()
        ...         stage_ctx.record_step(step)
        ...         if stage_ctx.is_complete:
        ...             break
        >>>
        >>> config = RunConfig.from_yaml("arithmetic_v1.yaml")
        >>> execute_run(config, "checkpoints/run1", train_stage)
    """
    executor = RunExecutor(config, checkpoint_dir, resume=resume)

    for stage_ctx in executor.stages():
        print(f"Training stage: {stage_ctx.stage_id}")
        train_fn(stage_ctx)
        executor.finalize_stage(stage_ctx)
        print(f"Completed stage: {stage_ctx.stage_id}")

    print(f"Run complete: {config.name}")


def execute_run_chain(
    config: RunConfig,
    checkpoint_dir: str | Path,
    train_fn,
    resume: bool = False,
    config_path: Optional[Path] = None,
    on_epoch_complete=None,
    on_config_complete=None,
) -> List[str]:
    """
    Execute a training run with support for epochs and config chaining.

    Handles:
    - Multiple epochs (config.epochs > 1): Repeats the full config N times
    - Config chaining (config.next_config): Loads next config after completion
    - State reset between epochs (config.reset_state_each_epoch)
    - Mid-chain checkpoint/resume

    Args:
        config: Run configuration
        checkpoint_dir: Directory for checkpoints and state
        train_fn: Training function called as train_fn(stage_ctx, epoch, config_name)
        resume: If True, resume from last checkpoint
        config_path: Path to the config file (for resolving relative next_config)
        on_epoch_complete: Optional callback(epoch, config_name) after each epoch
        on_config_complete: Optional callback(config_name) after each config

    Returns:
        List of config names that were executed in the chain

    Example:
        >>> def train_stage(stage_ctx, epoch, config_name):
        ...     print(f"[{config_name}][Epoch {epoch}] Training {stage_ctx.stage_id}")
        ...     for step in range(10000):
        ...         loss = train_step()
        ...         stage_ctx.record_step(step)
        ...         if stage_ctx.is_complete:
        ...             break
        >>>
        >>> config = RunConfig.from_yaml("stage2_full.yaml")
        >>> configs_run = execute_run_chain(
        ...     config,
        ...     "checkpoints/chain_run",
        ...     train_stage,
        ...     config_path=Path("configs/runs/stage2_full.yaml")
        ... )
        >>> print(f"Executed configs: {configs_run}")
    """
    checkpoint_dir = Path(checkpoint_dir)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)

    state_path = checkpoint_dir / "chain_state.json"

    # Initialize or restore chain state
    if resume and state_path.exists():
        state = ExecutionState.load(state_path)
        # If we're mid-chain, we may need to load a different config
        if state.config_chain and state.run_name != config.name:
            # We're resuming into a chained config - load it
            print(f"[Chain] Resuming from chained config: {state.run_name}")
            search_paths = [config_path.parent] if config_path else None
            config = RunConfig.from_yaml(resolve_config_path(
                state.run_name,
                search_paths=search_paths,
            ))
    else:
        state = ExecutionState(
            run_name=config.name,
            original_config_path=str(config_path) if config_path else None,
        )

    configs_executed: List[str] = list(state.config_chain)
    current_config = config
    current_config_path = config_path

    # Track if we're on the first iteration (for resume logic)
    first_epoch_iteration = True

    while True:
        # Execute epochs for current config
        while state.current_epoch <= current_config.epochs:
            epoch = state.current_epoch
            print(f"[Chain] Starting {current_config.name} epoch {epoch}/{current_config.epochs}")

            # Only resume on the very first epoch iteration when resume=True
            # Subsequent epochs start fresh (no state file exists for them yet)
            should_resume = resume and first_epoch_iteration
            first_epoch_iteration = False

            # Create executor for this epoch
            epoch_checkpoint_dir = checkpoint_dir / f"epoch_{epoch}"
            executor = RunExecutor(
                current_config,
                epoch_checkpoint_dir,
                resume=should_resume and (epoch_checkpoint_dir / "state.json").exists(),
            )
            # Sync executor state with our chain state
            executor.state.completed_stages = state.completed_stages.copy()
            executor.state.current_stage_index = state.current_stage_index

            # Train all stages
            for stage_ctx in executor.stages():
                print(f"[Chain] [{current_config.name}][E{epoch}] Training stage: {stage_ctx.stage_id}")
                train_fn(stage_ctx, epoch, current_config.name)
                executor.finalize_stage(stage_ctx)
                print(f"[Chain] [{current_config.name}][E{epoch}] Completed stage: {stage_ctx.stage_id}")

                # Update chain state
                state.completed_stages = executor.state.completed_stages.copy()
                state.current_stage_index = executor.state.current_stage_index
                state.total_steps = executor.state.total_steps
                state.save(state_path)

            # Epoch complete
            if on_epoch_complete:
                on_epoch_complete(epoch, current_config.name)

            state.current_epoch += 1

            # Reset for next epoch if needed
            if state.current_epoch <= current_config.epochs:
                if current_config.reset_state_each_epoch:
                    print(f"[Chain] Resetting state for epoch {state.current_epoch}")
                    state.reset_for_new_epoch()  # Preserves current_epoch
                state.save(state_path)

        # All epochs of current config complete
        if current_config.name not in configs_executed:
            configs_executed.append(current_config.name)
        state.config_chain = configs_executed.copy()

        if on_config_complete:
            on_config_complete(current_config.name)

        print(f"[Chain] Completed config: {current_config.name} ({current_config.epochs} epochs)")

        # Check for next config in chain
        if current_config.next_config:
            print(f"[Chain] Transitioning to: {current_config.next_config}")

            # Resolve and load next config
            search_paths = [current_config_path.parent] if current_config_path else None
            next_config_path = resolve_config_path(
                current_config.next_config,
                search_paths=search_paths,
            )
            current_config = RunConfig.from_yaml(next_config_path)
            current_config_path = next_config_path

            # Reset state for new config
            state.run_name = current_config.name
            state.current_epoch = 1
            state.reset_for_new_epoch()
            state.save(state_path)

            # Continue loop with new config
            resume = False  # Fresh start for new config
            first_epoch_iteration = True  # Reset for new config
        else:
            # No more configs - chain complete
            break

    print(f"[Chain] Pipeline complete. Configs executed: {configs_executed}")
    return configs_executed
