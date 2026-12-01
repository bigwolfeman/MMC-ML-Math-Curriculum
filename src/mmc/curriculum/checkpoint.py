#!/usr/bin/env python3
"""
Checkpoint utilities for curriculum state persistence.

This module provides functions for saving and loading curriculum state,
enabling training resume and state inspection. Features:

- JSON serialization of CurriculumState
- Preservation of rolling window contents
- Atomic file writes to prevent corruption
- Compatibility validation on load
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, Union

from .metrics import StageMetrics, WINDOW_SIZE, MIN_SAMPLES_FOR_GRADUATION
from .state import CurriculumState, GRADUATION_THRESHOLD, REGRESSION_THRESHOLD


__all__ = [
    "save_curriculum_checkpoint",
    "load_curriculum_checkpoint",
    "checkpoint_exists",
    "get_checkpoint_info",
    "migrate_checkpoint_stage_ids",
]


# Checkpoint format version for compatibility
CHECKPOINT_VERSION: int = 1


def save_curriculum_checkpoint(
    curriculum: CurriculumState,
    path: Union[str, Path],
    extra_data: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Save curriculum state to disk.

    Serializes the complete curriculum state including:
    - Current stage and total steps
    - Graduation history
    - Configuration parameters
    - Per-stage metrics with window contents

    The save is atomic (write to temp, then rename) to prevent
    corruption from interrupted writes.

    Args:
        curriculum: CurriculumState to save
        path: Path to save checkpoint file
        extra_data: Optional additional data to include

    Example:
        >>> state = CurriculumState()
        >>> # ... training ...
        >>> save_curriculum_checkpoint(state, "checkpoints/curriculum.json")
    """
    path = Path(path)

    # Build state dictionary
    state_dict: Dict[str, Any] = {
        "version": CHECKPOINT_VERSION,
        "timestamp": datetime.now().isoformat(),
        "current_stage": curriculum.current_stage,
        "total_steps": curriculum.total_steps,
        "graduations": curriculum.graduations,
        "config": {
            "graduation_threshold": curriculum.graduation_threshold,
            "regression_threshold": curriculum.regression_threshold,
            "min_samples": curriculum.min_samples,
            "window_size": curriculum.window_size,
            "current_focus_pct": curriculum.current_focus_pct,
            "review_pct": curriculum.review_pct,
            "preview_pct": curriculum.preview_pct,
            "max_stage": curriculum.max_stage,
        },
        "stage_metrics": {},
    }

    # Serialize stage metrics
    for stage, metrics in curriculum.stage_metrics.items():
        state_dict["stage_metrics"][str(stage)] = {
            "stage": metrics.stage,
            "window": list(metrics.window),
            "window_size": metrics.window_size,
            "min_samples": metrics.min_samples,
            "total_recorded": metrics.total_recorded,
            "total_correct": metrics.total_correct,
        }

    # Add extra data if provided
    if extra_data:
        state_dict["extra"] = extra_data

    # Ensure parent directory exists
    path.parent.mkdir(parents=True, exist_ok=True)

    # Atomic write: write to temp file, then rename
    fd, temp_path = tempfile.mkstemp(
        suffix=".json",
        prefix="curriculum_checkpoint_",
        dir=path.parent,
    )
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(state_dict, f, indent=2)
        # Atomic rename
        os.replace(temp_path, path)
    except Exception:
        # Clean up temp file on failure
        if os.path.exists(temp_path):
            os.unlink(temp_path)
        raise


def load_curriculum_checkpoint(
    path: Union[str, Path],
    validate_config: bool = True,
) -> CurriculumState:
    """
    Load curriculum state from disk.

    Restores the complete curriculum state including window contents
    for each stage.

    Args:
        path: Path to checkpoint file
        validate_config: If True, warn about config mismatches

    Returns:
        Restored CurriculumState

    Raises:
        FileNotFoundError: If checkpoint doesn't exist
        ValueError: If checkpoint is invalid or incompatible

    Example:
        >>> state = load_curriculum_checkpoint("checkpoints/curriculum.json")
        >>> print(f"Resumed at stage {state.current_stage}")
    """
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {path}")

    with open(path, 'r') as f:
        state_dict = json.load(f)

    # Version check
    version = state_dict.get("version", 0)
    if version > CHECKPOINT_VERSION:
        raise ValueError(
            f"Checkpoint version {version} is newer than supported "
            f"version {CHECKPOINT_VERSION}"
        )

    # Extract config
    config = state_dict.get("config", {})

    # Validate config if requested
    if validate_config:
        _validate_config(config)

    # Create curriculum state
    curriculum = CurriculumState(
        current_stage=state_dict["current_stage"],
        max_stage=config.get("max_stage", 12),
        graduation_threshold=config.get("graduation_threshold", GRADUATION_THRESHOLD),
        regression_threshold=config.get("regression_threshold", REGRESSION_THRESHOLD),
        min_samples=config.get("min_samples", MIN_SAMPLES_FOR_GRADUATION),
        window_size=config.get("window_size", WINDOW_SIZE),
        current_focus_pct=config.get("current_focus_pct", 0.70),
        review_pct=config.get("review_pct", 0.20),
        preview_pct=config.get("preview_pct", 0.10),
        total_steps=state_dict.get("total_steps", 0),
        graduations=state_dict.get("graduations", []),
        stage_metrics={},  # Will populate below
    )

    # Restore stage metrics
    for stage_str, metrics_data in state_dict.get("stage_metrics", {}).items():
        # Handle both integer and string stage IDs (e.g., "2a", "2b")
        try:
            stage = int(stage_str)
        except ValueError:
            # String sub-stage like "2a"
            stage = stage_str
        metrics = StageMetrics(
            stage=metrics_data.get("stage", stage),
            window_size=metrics_data.get("window_size", WINDOW_SIZE),
            min_samples=metrics_data.get("min_samples", MIN_SAMPLES_FOR_GRADUATION),
        )

        # Restore window contents
        window_data = metrics_data.get("window", [])
        metrics.restore_window(window_data)

        # Restore counters
        metrics._total_recorded = metrics_data.get("total_recorded", len(window_data))
        metrics._total_correct = metrics_data.get("total_correct", sum(window_data))

        curriculum.stage_metrics[stage] = metrics

    # Ensure all stages have metrics
    curriculum.initialize_metrics()

    return curriculum


def _validate_config(config: Dict[str, Any]) -> None:
    """
    Validate checkpoint config against current defaults.

    Logs warnings for mismatches that might affect training behavior.
    """
    import warnings

    expected = {
        "graduation_threshold": GRADUATION_THRESHOLD,
        "regression_threshold": REGRESSION_THRESHOLD,
        "min_samples": MIN_SAMPLES_FOR_GRADUATION,
        "window_size": WINDOW_SIZE,
    }

    for key, expected_value in expected.items():
        actual_value = config.get(key)
        if actual_value is not None and actual_value != expected_value:
            warnings.warn(
                f"Checkpoint config '{key}' ({actual_value}) differs from "
                f"current default ({expected_value}). Using checkpoint value.",
                RuntimeWarning,
            )


def checkpoint_exists(path: Union[str, Path]) -> bool:
    """
    Check if a checkpoint file exists.

    Args:
        path: Path to check

    Returns:
        True if checkpoint exists and is a valid file
    """
    path = Path(path)
    return path.exists() and path.is_file()


def get_checkpoint_info(path: Union[str, Path]) -> Optional[Dict[str, Any]]:
    """
    Get summary information about a checkpoint without loading fully.

    Useful for displaying checkpoint status without the overhead
    of deserializing all window data.

    Args:
        path: Path to checkpoint file

    Returns:
        Dict with checkpoint info, or None if file doesn't exist
    """
    path = Path(path)

    if not path.exists():
        return None

    try:
        with open(path, 'r') as f:
            state_dict = json.load(f)

        config = state_dict.get("config", {})

        # Count samples across stages
        total_samples = 0
        stage_summaries = {}
        for stage_str, metrics_data in state_dict.get("stage_metrics", {}).items():
            # Handle both integer and string stage IDs (e.g., "2a", "2b")
            try:
                stage = int(stage_str)
            except ValueError:
                # String sub-stage like "2a"
                stage = stage_str
            window = metrics_data.get("window", [])
            accuracy = sum(window) / len(window) if window else 0.0
            stage_summaries[stage] = {
                "samples": len(window),
                "accuracy": accuracy,
            }
            total_samples += metrics_data.get("total_recorded", 0)

        return {
            "version": state_dict.get("version", 0),
            "timestamp": state_dict.get("timestamp"),
            "current_stage": state_dict.get("current_stage"),
            "total_steps": state_dict.get("total_steps", 0),
            "total_samples": total_samples,
            "graduations": len(state_dict.get("graduations", [])),
            "stages": stage_summaries,
            "config": config,
        }

    except (json.JSONDecodeError, KeyError, TypeError):
        return None


def save_training_checkpoint(
    curriculum: CurriculumState,
    model_state: Optional[Dict[str, Any]],
    optimizer_state: Optional[Dict[str, Any]],
    path: Union[str, Path],
    extra_data: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Save complete training checkpoint including model and optimizer.

    This is a higher-level checkpoint that includes both curriculum
    state and model training state for full resume capability.

    Args:
        curriculum: CurriculumState to save
        model_state: Model state dict (e.g., from model.state_dict())
        optimizer_state: Optimizer state dict
        path: Path to save checkpoint
        extra_data: Additional data to include

    Note:
        Model and optimizer states should be serialized with torch.save()
        separately if they contain tensors. This function handles the
        curriculum state and metadata as JSON.
    """
    path = Path(path)

    checkpoint_data = {
        "curriculum": {
            "current_stage": curriculum.current_stage,
            "total_steps": curriculum.total_steps,
            "graduations": curriculum.graduations,
        },
        "has_model_state": model_state is not None,
        "has_optimizer_state": optimizer_state is not None,
    }

    if extra_data:
        checkpoint_data["extra"] = extra_data

    # Save curriculum state
    curriculum_path = path.with_suffix(".curriculum.json")
    save_curriculum_checkpoint(curriculum, curriculum_path, checkpoint_data)


def migrate_checkpoint(
    path: Union[str, Path],
    output_path: Optional[Union[str, Path]] = None,
) -> CurriculumState:
    """
    Migrate an older checkpoint to current format.

    Useful for updating checkpoints from older versions.

    Args:
        path: Path to old checkpoint
        output_path: Where to save migrated checkpoint (optional)

    Returns:
        Loaded and migrated CurriculumState
    """
    state = load_curriculum_checkpoint(path, validate_config=False)

    if output_path:
        save_curriculum_checkpoint(state, output_path)

    return state


def migrate_checkpoint_stage_ids(
    input_path: Union[str, Path],
    output_path: Optional[Union[str, Path]] = None,
    in_place: bool = False,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """
    Migrate checkpoint file from legacy letter-based stage IDs to decimal format.

    Converts all substage IDs in the checkpoint from legacy format (e.g., "2a", "3b")
    to decimal format (e.g., "2.1", "3.2"). Main stage IDs and current_stage are
    also migrated if they use legacy format.

    Args:
        input_path: Path to checkpoint file to migrate
        output_path: Path to save migrated checkpoint (required if not in_place)
        in_place: If True, overwrite the input file (mutually exclusive with output_path)
        dry_run: If True, report what would change but don't save

    Returns:
        Dict with migration report:
            - migrated_count: Number of stage IDs migrated
            - changes: Dict mapping old IDs to new IDs
            - current_stage_migrated: Whether current_stage was migrated
            - current_stage_change: (old, new) tuple if migrated, else None

    Raises:
        FileNotFoundError: If input checkpoint doesn't exist
        ValueError: If both output_path and in_place are specified
        ValueError: If neither output_path nor in_place is specified

    Examples:
        >>> # Preview migration
        >>> report = migrate_checkpoint_stage_ids("checkpoint.json", dry_run=True)
        >>> print(f"Would migrate {report['migrated_count']} stage IDs")

        >>> # Migrate to new file
        >>> migrate_checkpoint_stage_ids("old.json", "new.json")

        >>> # Migrate in-place
        >>> migrate_checkpoint_stage_ids("checkpoint.json", in_place=True)
    """
    from .stages import normalize_stage_id, LEGACY_STAGE_MAP

    input_path = Path(input_path)

    # Validate arguments
    if not input_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {input_path}")

    if in_place and output_path is not None:
        raise ValueError("Cannot specify both output_path and in_place=True")

    if not in_place and output_path is None and not dry_run:
        raise ValueError("Must specify either output_path or in_place=True")

    # Determine output path
    if in_place:
        output_path = input_path
    elif output_path is not None:
        output_path = Path(output_path)

    # Load checkpoint
    with open(input_path, 'r') as f:
        state_dict = json.load(f)

    # Track changes
    changes: Dict[str, str] = {}
    current_stage_change: Optional[tuple[str, str]] = None

    # Migrate current_stage
    old_current_stage = state_dict.get("current_stage")
    if isinstance(old_current_stage, str) and old_current_stage in LEGACY_STAGE_MAP:
        new_current_stage = normalize_stage_id(old_current_stage)
        if new_current_stage != old_current_stage:
            state_dict["current_stage"] = new_current_stage
            current_stage_change = (old_current_stage, new_current_stage)

    # Migrate stage_metrics keys
    old_metrics = state_dict.get("stage_metrics", {})
    new_metrics = {}

    for stage_str, metrics_data in old_metrics.items():
        # Normalize the stage ID
        old_id = stage_str
        new_id = str(normalize_stage_id(stage_str))

        # Track if it changed
        if new_id != old_id:
            changes[old_id] = new_id

        # Update the stage field in metrics_data
        if metrics_data.get("stage") == old_id:
            metrics_data["stage"] = new_id

        # Store with new key
        new_metrics[new_id] = metrics_data

    state_dict["stage_metrics"] = new_metrics

    # Build report
    report = {
        "migrated_count": len(changes),
        "changes": changes,
        "current_stage_migrated": current_stage_change is not None,
        "current_stage_change": current_stage_change,
    }

    # Save if not dry run
    if not dry_run and output_path is not None:
        # Ensure parent directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Atomic write
        fd, temp_path = tempfile.mkstemp(
            suffix=".json",
            prefix="curriculum_checkpoint_",
            dir=output_path.parent,
        )
        try:
            with os.fdopen(fd, 'w') as f:
                json.dump(state_dict, f, indent=2)
            os.replace(temp_path, output_path)
        except Exception:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
            raise

    return report
