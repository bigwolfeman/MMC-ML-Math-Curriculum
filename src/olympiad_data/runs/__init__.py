"""
olympiad_data.runs
==================

Run configuration system for orchestrating training runs.

This package provides:
- RunConfig: Complete configuration for a training run
- StageSpec: Configuration for individual substages
- CompletionCriteria: When to consider a substage complete
- CheckpointStrategy: When/how to save checkpoints
- Loader functions: Load configs from YAML with CLI overrides

Example:
    >>> from olympiad_data.runs import load_run_config
    >>> config = load_run_config("arithmetic_v1.yaml")
    >>> for stage in config.stages:
    ...     print(f"{stage.stage_id}: {stage.description}")
"""

from .schema import (
    CompletionCriteria,
    CheckpointStrategy,
    StageMix,
    StageSpec,
    RunConfig,
)
from .loader import (
    resolve_config_path,
    load_run_config,
    merge_cli_overrides,
    add_run_arguments,
    build_cli_overrides,
)
from .completion import (
    CompletionResult,
    CompletionTracker,
    create_tracker,
)
from .checkpointing import (
    CheckpointManager,
    CheckpointEvent,
    DifficultyScheduler,
    get_difficulty_at_progress,
    create_checkpoint_path,
    find_latest_checkpoint,
)
from .executor import (
    ExecutionState,
    StageContext,
    RunExecutor,
    execute_run,
    execute_run_chain,
    tracker_for_criteria,
)

__all__ = [
    # Schema
    "CompletionCriteria",
    "CheckpointStrategy",
    "StageMix",
    "StageSpec",
    "RunConfig",
    # Loader
    "resolve_config_path",
    "load_run_config",
    "merge_cli_overrides",
    "add_run_arguments",
    "build_cli_overrides",
    # Completion tracking
    "CompletionResult",
    "CompletionTracker",
    "create_tracker",
    # Checkpointing
    "CheckpointManager",
    "CheckpointEvent",
    "DifficultyScheduler",
    "get_difficulty_at_progress",
    "create_checkpoint_path",
    "find_latest_checkpoint",
    # Executor
    "ExecutionState",
    "StageContext",
    "RunExecutor",
    "execute_run",
    "execute_run_chain",
    "tracker_for_criteria",
]
