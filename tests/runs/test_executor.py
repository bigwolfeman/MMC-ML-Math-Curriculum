#!/usr/bin/env python3
"""
Tests for olympiad_data.runs.executor

Tests:
- ExecutionState serialization/deserialization
- ExecutionState stage completion tracking
- RunExecutor initialization and checkpoint directory creation
- RunExecutor stage iteration
- Skip completed stages behavior
- Resume from specific stage
- State persistence across iterations
- StageContext step/eval tracking
- StageContext completion checking
- execute_run end-to-end functionality
"""

import json
import pytest
from pathlib import Path

from olympiad_data.runs import (
    RunConfig,
    StageSpec,
    CompletionCriteria,
    CheckpointStrategy,
    ExecutionState,
    StageContext,
    RunExecutor,
    execute_run,
)


# =============================================================================
# ExecutionState Tests
# =============================================================================

def test_execution_state_initialization():
    """Test ExecutionState initialization."""
    state = ExecutionState(run_name="test_run")

    assert state.run_name == "test_run"
    assert state.current_stage_index == 0
    assert state.completed_stages == set()
    assert state.stage_results == {}
    assert state.total_steps == 0


def test_execution_state_mark_complete():
    """Test marking stages as complete."""
    state = ExecutionState(run_name="test_run")

    # Mark stage complete without metadata
    state.mark_stage_complete("2.1")
    assert state.is_stage_complete("2.1")
    assert "2.1" in state.completed_stages
    assert "2.1" not in state.stage_results

    # Mark stage complete with metadata
    metadata = {"reason": "3 perfect evals", "step": 5000}
    state.mark_stage_complete("2.2", metadata)
    assert state.is_stage_complete("2.2")
    assert state.stage_results["2.2"] == metadata


def test_execution_state_serialization():
    """Test ExecutionState serialization to/from dict."""
    state = ExecutionState(run_name="test_run")
    state.current_stage_index = 2
    state.mark_stage_complete("2.1", {"reason": "3 perfect evals"})
    state.mark_stage_complete("2.2")
    state.total_steps = 10000

    # Serialize
    data = state.to_dict()
    assert data["run_name"] == "test_run"
    assert data["current_stage_index"] == 2
    assert set(data["completed_stages"]) == {"2.1", "2.2"}
    assert data["stage_results"]["2.1"] == {"reason": "3 perfect evals"}
    assert data["total_steps"] == 10000

    # Deserialize
    restored = ExecutionState.from_dict(data)
    assert restored.run_name == "test_run"
    assert restored.current_stage_index == 2
    assert restored.completed_stages == {"2.1", "2.2"}
    assert restored.stage_results["2.1"] == {"reason": "3 perfect evals"}
    assert restored.total_steps == 10000


def test_execution_state_save_load(tmp_path):
    """Test ExecutionState save/load to file."""
    state = ExecutionState(run_name="test_run")
    state.mark_stage_complete("2.1", {"reason": "3 perfect evals"})
    state.current_stage_index = 1
    state.total_steps = 5000

    # Save
    state_path = tmp_path / "state.json"
    state.save(state_path)
    assert state_path.exists()

    # Load
    restored = ExecutionState.load(state_path)
    assert restored.run_name == "test_run"
    assert restored.is_stage_complete("2.1")
    assert restored.current_stage_index == 1
    assert restored.total_steps == 5000


def test_execution_state_load_nonexistent():
    """Test loading from nonexistent file raises error."""
    with pytest.raises(FileNotFoundError):
        ExecutionState.load("nonexistent.json")


# =============================================================================
# StageContext Tests
# =============================================================================

def test_stage_context_creation():
    """Test StageContext creation."""
    from olympiad_data.runs.completion import create_tracker
    from olympiad_data.runs.checkpointing import CheckpointManager

    stage_spec = StageSpec(
        stage_id="2.1",
        description="Test stage",
        completion=CompletionCriteria(mode="steps", max_steps=1000),
        checkpoint=CheckpointStrategy(mode="interval", interval_steps=100),
    )

    tracker = create_tracker("steps", target=1000)
    checkpoint_mgr = CheckpointManager(
        strategy=CheckpointStrategy(mode="interval", interval_steps=100),
        stage_id="2.1",
    )

    ctx = StageContext(
        stage_id="2.1",
        stage_spec=stage_spec,
        completion_tracker=tracker,
        checkpoint_manager=checkpoint_mgr,
    )

    assert ctx.stage_id == "2.1"
    assert ctx.stage_spec == stage_spec
    assert not ctx.is_complete


def test_stage_context_record_step():
    """Test recording steps in StageContext."""
    from olympiad_data.runs.completion import create_tracker
    from olympiad_data.runs.checkpointing import CheckpointManager

    stage_spec = StageSpec(
        stage_id="2.1",
        description="Test stage",
    )

    tracker = create_tracker("steps", target=100)
    checkpoint_mgr = CheckpointManager(
        strategy=CheckpointStrategy(mode="never"),
        stage_id="2.1",
    )

    ctx = StageContext(
        stage_id="2.1",
        stage_spec=stage_spec,
        completion_tracker=tracker,
        checkpoint_manager=checkpoint_mgr,
    )

    # Record steps
    for step in range(50):
        ctx.record_step(step)
        assert not ctx.is_complete

    # Reach completion
    for step in range(100, 101):
        ctx.record_step(step)

    assert ctx.is_complete
    result = ctx.check_completion()
    assert result.is_complete
    assert "100 training steps" in result.reason


def test_stage_context_record_eval():
    """Test recording evaluations in StageContext."""
    from olympiad_data.runs.completion import create_tracker
    from olympiad_data.runs.checkpointing import CheckpointManager

    stage_spec = StageSpec(
        stage_id="2.1",
        description="Test stage",
    )

    tracker = create_tracker("aime_accuracy", target=3, timeout_steps=10000)
    checkpoint_mgr = CheckpointManager(
        strategy=CheckpointStrategy(mode="never"),
        stage_id="2.1",
    )

    ctx = StageContext(
        stage_id="2.1",
        stage_spec=stage_spec,
        completion_tracker=tracker,
        checkpoint_manager=checkpoint_mgr,
    )

    # Record imperfect evals
    ctx.record_eval(100, perfect=False)
    ctx.record_eval(200, accuracy=0.9)
    assert not ctx.is_complete

    # Record perfect evals
    ctx.record_eval(300, perfect=True)
    ctx.record_eval(400, accuracy=1.0)
    ctx.record_eval(500, perfect=True)

    assert ctx.is_complete
    result = ctx.check_completion()
    assert "consecutive perfect" in result.reason


def test_stage_context_should_checkpoint():
    """Test checkpoint timing in StageContext."""
    from olympiad_data.runs.completion import create_tracker
    from olympiad_data.runs.checkpointing import CheckpointManager

    stage_spec = StageSpec(
        stage_id="2.1",
        description="Test stage",
    )

    tracker = create_tracker("steps", target=10000)
    checkpoint_mgr = CheckpointManager(
        strategy=CheckpointStrategy(mode="interval", interval_steps=100),
        stage_id="2.1",
    )

    ctx = StageContext(
        stage_id="2.1",
        stage_spec=stage_spec,
        completion_tracker=tracker,
        checkpoint_manager=checkpoint_mgr,
    )

    # No checkpoint at start
    assert not ctx.should_checkpoint(0)

    # Checkpoint at interval
    assert ctx.should_checkpoint(100)
    checkpoint_mgr.record_checkpoint(100)

    # No checkpoint between intervals
    assert not ctx.should_checkpoint(150)

    # Checkpoint at next interval
    assert ctx.should_checkpoint(200)


# =============================================================================
# RunExecutor Tests
# =============================================================================

def test_run_executor_initialization(tmp_path):
    """Test RunExecutor initialization."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
            StageSpec(stage_id="2.2", description="Stage 2"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=1000),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "checkpoints"
    executor = RunExecutor(config, checkpoint_dir)

    assert executor.config == config
    assert executor.checkpoint_dir.exists()
    assert executor.state.run_name == "test_run"
    assert executor.state.current_stage_index == 0


def test_run_executor_creates_checkpoint_dir(tmp_path):
    """Test RunExecutor creates checkpoint directory."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[StageSpec(stage_id="2.1", description="Stage 1")],
        default_completion=CompletionCriteria(mode="steps", max_steps=1000),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "nonexistent" / "checkpoints"
    assert not checkpoint_dir.exists()

    executor = RunExecutor(config, checkpoint_dir)
    assert checkpoint_dir.exists()


def test_run_executor_stage_iteration(tmp_path):
    """Test iterating through stages."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
            StageSpec(stage_id="2.2", description="Stage 2"),
            StageSpec(stage_id="2.3", description="Stage 3"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "checkpoints"
    executor = RunExecutor(config, checkpoint_dir)

    stage_ids = []
    for stage_ctx in executor.stages():
        stage_ids.append(stage_ctx.stage_id)
        # Simulate training to completion (need to reach step 10)
        for step in range(11):  # 0-10
            stage_ctx.record_step(step)
        executor.finalize_stage(stage_ctx)

    assert stage_ids == ["2.1", "2.2", "2.3"]


def test_run_executor_skip_completed(tmp_path):
    """Test skipping completed stages."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
            StageSpec(stage_id="2.2", description="Stage 2"),
            StageSpec(stage_id="2.3", description="Stage 3"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
        skip_completed=True,
    )

    checkpoint_dir = tmp_path / "checkpoints"
    executor = RunExecutor(config, checkpoint_dir)

    # Complete first stage
    stage_ids = []
    for stage_ctx in executor.stages():
        stage_ids.append(stage_ctx.stage_id)
        if stage_ctx.stage_id == "2.1":
            # Complete stage 2.1
            for step in range(11):
                stage_ctx.record_step(step)
            executor.finalize_stage(stage_ctx)
            break

    assert stage_ids == ["2.1"]
    assert executor.state.is_stage_complete("2.1")

    # Resume - should skip 2.1
    executor = RunExecutor(config, checkpoint_dir, resume=True)
    stage_ids = []
    for stage_ctx in executor.stages():
        stage_ids.append(stage_ctx.stage_id)
        # Complete remaining stages
        for step in range(11):
            stage_ctx.record_step(step)
        executor.finalize_stage(stage_ctx)

    assert stage_ids == ["2.2", "2.3"]  # 2.1 skipped


def test_run_executor_skip_completed_false(tmp_path):
    """Test NOT skipping completed stages when skip_completed=False in same run."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
            StageSpec(stage_id="2.2", description="Stage 2"),
            StageSpec(stage_id="2.3", description="Stage 3"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
        skip_completed=False,
    )

    checkpoint_dir = tmp_path / "checkpoints"
    executor = RunExecutor(config, checkpoint_dir)

    # Complete first stage and mark it complete
    stage_ids = []
    for stage_ctx in executor.stages():
        stage_ids.append(stage_ctx.stage_id)
        for step in range(11):
            stage_ctx.record_step(step)
        executor.finalize_stage(stage_ctx)
        if stage_ctx.stage_id == "2.1":
            # Stage 2.1 is now complete, but we continue to 2.2 without breaking
            pass

    # With skip_completed=False, all stages should be processed
    assert "2.1" in stage_ids
    assert "2.2" in stage_ids
    assert "2.3" in stage_ids


def test_run_executor_resume_from_stage(tmp_path):
    """Test resuming from specific stage."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
            StageSpec(stage_id="2.2", description="Stage 2"),
            StageSpec(stage_id="2.3", description="Stage 3"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
        resume_from_stage="2.2",
    )

    checkpoint_dir = tmp_path / "checkpoints"
    executor = RunExecutor(config, checkpoint_dir)

    stage_ids = []
    for stage_ctx in executor.stages():
        stage_ids.append(stage_ctx.stage_id)
        for step in range(11):
            stage_ctx.record_step(step)
        executor.finalize_stage(stage_ctx)

    assert stage_ids == ["2.2", "2.3"]  # Started from 2.2


def test_run_executor_resume_from_stage_invalid():
    """Test error on invalid resume_from_stage."""
    with pytest.raises(ValueError, match="not found in stages"):
        RunConfig(
            name="test_run",
            description="Test run",
            stages=[
                StageSpec(stage_id="2.1", description="Stage 1"),
            ],
            default_completion=CompletionCriteria(mode="steps", max_steps=10),
            default_checkpoint=CheckpointStrategy(mode="never"),
            resume_from_stage="3.1",  # Not in stages
        )


def test_run_executor_state_persistence(tmp_path):
    """Test state persists across executor instances."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
            StageSpec(stage_id="2.2", description="Stage 2"),
            StageSpec(stage_id="2.3", description="Stage 3"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "checkpoints"

    # First executor - complete stage 2.1
    executor1 = RunExecutor(config, checkpoint_dir)
    for stage_ctx in executor1.stages():
        if stage_ctx.stage_id == "2.1":
            for step in range(11):
                stage_ctx.record_step(step)
            executor1.finalize_stage(stage_ctx)
            break

    # Second executor - resume
    executor2 = RunExecutor(config, checkpoint_dir, resume=True)
    assert executor2.state.is_stage_complete("2.1")
    assert executor2.state.current_stage_index == 1  # Moved to next stage


def test_run_executor_resume_without_state(tmp_path):
    """Test error when resuming without existing state."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[StageSpec(stage_id="2.1", description="Stage 1")],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "checkpoints"

    with pytest.raises(FileNotFoundError, match="Cannot resume"):
        RunExecutor(config, checkpoint_dir, resume=True)


def test_run_executor_get_progress(tmp_path):
    """Test get_progress method."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
            StageSpec(stage_id="2.2", description="Stage 2"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "checkpoints"
    executor = RunExecutor(config, checkpoint_dir)

    # Initial progress
    progress = executor.get_progress()
    assert progress["current_stage"] == "2.1"
    assert progress["completed_stages"] == 0
    assert progress["total_stages"] == 2
    assert progress["percent_complete"] == 0.0
    assert not progress["is_complete"]

    # Complete one stage
    for stage_ctx in executor.stages():
        if stage_ctx.stage_id == "2.1":
            for step in range(11):
                stage_ctx.record_step(step)
            executor.finalize_stage(stage_ctx)
            break

    # Mid-progress
    progress = executor.get_progress()
    assert progress["current_stage"] == "2.2"
    assert progress["completed_stages"] == 1
    assert progress["percent_complete"] == 50.0
    assert not progress["is_complete"]

    # Complete all stages
    for stage_ctx in executor.stages():
        for step in range(11):
            stage_ctx.record_step(step)
        executor.finalize_stage(stage_ctx)

    # Final progress
    progress = executor.get_progress()
    assert progress["completed_stages"] == 2
    assert progress["percent_complete"] == 100.0
    assert progress["is_complete"]


def test_run_executor_is_complete(tmp_path):
    """Test is_complete method."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "checkpoints"
    executor = RunExecutor(config, checkpoint_dir)

    assert not executor.is_complete()

    # Complete stage
    for stage_ctx in executor.stages():
        for step in range(11):
            stage_ctx.record_step(step)
        executor.finalize_stage(stage_ctx)

    assert executor.is_complete()


def test_run_executor_get_current_stage(tmp_path):
    """Test get_current_stage method."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
            StageSpec(stage_id="2.2", description="Stage 2"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "checkpoints"
    executor = RunExecutor(config, checkpoint_dir)

    assert executor.get_current_stage() == "2.1"

    # Complete first stage
    for stage_ctx in executor.stages():
        if stage_ctx.stage_id == "2.1":
            for step in range(11):
                stage_ctx.record_step(step)
            executor.finalize_stage(stage_ctx)
            break

    assert executor.get_current_stage() == "2.2"


# =============================================================================
# execute_run Tests
# =============================================================================

def test_execute_run_end_to_end(tmp_path):
    """Test execute_run convenience function."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
            StageSpec(stage_id="2.2", description="Stage 2"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "checkpoints"

    # Track which stages were trained
    trained_stages = []

    def train_fn(stage_ctx):
        trained_stages.append(stage_ctx.stage_id)
        # Simulate training
        for step in range(11):
            stage_ctx.record_step(step)

    execute_run(config, checkpoint_dir, train_fn)

    assert trained_stages == ["2.1", "2.2"]


def test_execute_run_with_resume(tmp_path):
    """Test execute_run with resume using stages() iterator for finer control."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(stage_id="2.1", description="Stage 1"),
            StageSpec(stage_id="2.2", description="Stage 2"),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=CheckpointStrategy(mode="never"),
        skip_completed=True,
    )

    checkpoint_dir = tmp_path / "checkpoints"

    # First run - complete only first stage using iterator
    executor1 = RunExecutor(config, checkpoint_dir)
    trained_stages_1 = []

    for stage_ctx in executor1.stages():
        trained_stages_1.append(stage_ctx.stage_id)
        if stage_ctx.stage_id == "2.1":
            for step in range(11):
                stage_ctx.record_step(step)
            executor1.finalize_stage(stage_ctx)
            break  # Stop after first stage

    assert trained_stages_1 == ["2.1"]

    # Second run - resume and complete second stage
    executor2 = RunExecutor(config, checkpoint_dir, resume=True)
    trained_stages_2 = []

    for stage_ctx in executor2.stages():
        trained_stages_2.append(stage_ctx.stage_id)
        for step in range(11):
            stage_ctx.record_step(step)
        executor2.finalize_stage(stage_ctx)

    assert trained_stages_2 == ["2.2"]  # 2.1 skipped


def test_stage_context_get_difficulty_default():
    """Legacy fixed difficulty is quarantined to runtime default."""
    from olympiad_data.runs.completion import create_tracker
    from olympiad_data.runs.checkpointing import CheckpointManager

    stage_spec = StageSpec(
        stage_id="2.1",
        description="Test stage",
        difficulty=0.7,
    )

    tracker = create_tracker("steps", target=1000)
    checkpoint_mgr = CheckpointManager(
        strategy=CheckpointStrategy(mode="never"),
        stage_id="2.1",
    )

    ctx = StageContext(
        stage_id="2.1",
        stage_spec=stage_spec,
        completion_tracker=tracker,
        checkpoint_manager=checkpoint_mgr,
    )

    assert ctx.get_difficulty(0) == 1.0
    assert ctx.get_difficulty(500) == 1.0
    assert ctx.get_difficulty(1000) == 1.0


def test_stage_context_get_difficulty_with_scheduler():
    """Legacy scheduler is quarantined to runtime default."""
    from olympiad_data.runs.completion import create_tracker
    from olympiad_data.runs.checkpointing import CheckpointManager, DifficultyScheduler

    stage_spec = StageSpec(
        stage_id="2.1",
        description="Test stage",
        difficulty=0.5,
        difficulty_schedule="linear",
    )

    tracker = create_tracker("steps", target=1000)
    checkpoint_mgr = CheckpointManager(
        strategy=CheckpointStrategy(mode="never"),
        stage_id="2.1",
    )

    scheduler = DifficultyScheduler(
        schedule="linear",
        start_difficulty=0.3,
        end_difficulty=0.8,
        total_steps=1000,
    )

    ctx = StageContext(
        stage_id="2.1",
        stage_spec=stage_spec,
        completion_tracker=tracker,
        checkpoint_manager=checkpoint_mgr,
        difficulty_scheduler=scheduler,
    )

    assert ctx.get_difficulty(0) == 1.0
    assert ctx.get_difficulty(500) == 1.0
    assert ctx.get_difficulty(1000) == 1.0


def test_create_stage_context_with_aime_accuracy(tmp_path):
    """Test create_stage_context with aime_accuracy completion mode."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(
                stage_id="2.1",
                description="Stage 1",
                completion=CompletionCriteria(
                    mode="aime_accuracy",
                    consecutive_perfect_evals=3,
                    timeout_steps=10000,
                ),
            ),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=1000),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "checkpoints"
    executor = RunExecutor(config, checkpoint_dir)

    stage_ctx = executor.create_stage_context("2.1")
    assert stage_ctx.stage_id == "2.1"
    assert stage_ctx.completion_tracker.mode == "aime_accuracy"
    assert stage_ctx.completion_tracker.target == 3
    assert stage_ctx.completion_tracker.timeout_steps == 10000


def test_create_stage_context_with_loss_mode(tmp_path):
    """Test create_stage_context with loss completion mode."""
    config = RunConfig(
        name="test_run",
        description="Test run",
        stages=[
            StageSpec(
                stage_id="2.1",
                description="Stage 1",
                completion=CompletionCriteria(
                    mode="loss",
                    loss_threshold=0.5,
                    timeout_steps=5000,
                ),
            ),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=1000),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    checkpoint_dir = tmp_path / "checkpoints"
    executor = RunExecutor(config, checkpoint_dir)

    stage_ctx = executor.create_stage_context("2.1")
    assert stage_ctx.stage_id == "2.1"
    assert stage_ctx.completion_tracker.mode == "loss"
    assert stage_ctx.completion_tracker.target == 0.5
    assert stage_ctx.completion_tracker.timeout_steps == 5000


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
