"""
Integration tests for the run configuration system.

Tests the complete end-to-end workflow:
- Loading run configs from YAML
- Creating RunExecutor
- Iterating through stages
- Tracking completion
- Saving/resuming state
- Preset config validation
"""

import json
import pytest
import sys
import tempfile
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from olympiad_data.runs import (
    RunConfig,
    RunExecutor,
    CompletionCriteria,
    CheckpointStrategy,
    StageSpec,
    ExecutionState,
)


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def temp_checkpoint_dir():
    """Create temporary directory for checkpoints."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def simple_run_config():
    """Create a simple run config for testing."""
    return RunConfig(
        name="test_run",
        description="Simple test run",
        stages=[
            StageSpec(
                stage_id="2.1",
                description="Test stage 1",
                completion=CompletionCriteria(mode="steps", max_steps=10),
                checkpoint=CheckpointStrategy(mode="never"),
            ),
            StageSpec(
                stage_id="2.2",
                description="Test stage 2",
                completion=CompletionCriteria(mode="steps", max_steps=20),
                checkpoint=CheckpointStrategy(mode="never"),
            ),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=100),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )


# =============================================================================
# Test: Load Preset Configs
# =============================================================================

def test_load_preset_configs():
    """Test that all preset configs load without errors."""
    preset_names = [
        "stage2_phase1",
        "stage2_full",
        "stage2_debug",
        "stage12_full",
        "stage13_full",
        "stage14_full",
        "stage15_full",
        "stage16_full",
        "stage17_full",
        "stage18_full",
        "stage19_full",
    ]

    for name in preset_names:
        config_path = Path("configs/runs") / f"{name}.yaml"

        # Config file should exist
        assert config_path.exists(), f"Config file not found: {config_path}"

        # Should load without errors
        config = RunConfig.from_yaml(config_path)

        # Basic validation
        assert config.name == name
        assert len(config.stages) > 0
        assert config.default_completion is not None
        assert config.default_checkpoint is not None

        # All stages should have valid IDs
        for stage in config.stages:
            assert stage.stage_id
            assert stage.description


def test_preset_stage2_phase1():
    """Test stage2_phase1 preset specifics."""
    config = RunConfig.from_yaml("configs/runs/stage2_phase1.yaml")

    assert config.name == "stage2_phase1"
    assert len(config.stages) == 5  # 2.1 through 2.5
    assert config.mode == "mixed"
    assert config.default_completion.mode == "aime_accuracy"
    assert config.default_completion.consecutive_perfect_evals == 3

    # Check stage IDs
    expected_stages = ["2.1", "2.2", "2.3", "2.4", "2.5"]
    assert config.stage_ids == expected_stages


def test_preset_stage2_full():
    """Test stage2_full preset specifics."""
    config = RunConfig.from_yaml("configs/runs/stage2_full.yaml")

    assert config.name == "stage2_full"
    assert len(config.stages) == 23  # 2.1 through 2.21, with 2.10 split into 2.10.1, 2.10.2, 2.10.3
    assert config.mode == "mixed"

    # Verify last stage ID
    last_stage = config.stages[-1]
    assert last_stage.stage_id == "2.21"
    # Note: Stages use default completion criteria unless explicitly overridden


def test_preset_stage2_debug():
    """Test stage2_debug preset specifics."""
    config = RunConfig.from_yaml("configs/runs/stage2_debug.yaml")

    assert config.name == "stage2_debug"
    assert len(config.stages) == 3
    assert config.mode == "sequential"  # Debug uses sequential
    assert config.default_completion.mode == "steps"
    assert config.default_completion.max_steps == 100

    # All stages should have short step counts
    for stage in config.stages:
        assert stage.completion is not None
        assert stage.completion.mode == "steps"
        assert stage.completion.max_steps == 50


# =============================================================================
# Test: E2E Execution
# =============================================================================

def test_e2e_load_and_execute(simple_run_config, temp_checkpoint_dir):
    """Test end-to-end: load config, create executor, iterate stages."""
    executor = RunExecutor(
        config=simple_run_config,
        checkpoint_dir=temp_checkpoint_dir,
    )

    # Should iterate through both stages
    stage_ids = []
    for stage_ctx in executor.stages():
        stage_ids.append(stage_ctx.stage_id)

        # Simulate training steps up to completion
        # Stage 2.1 needs 10 steps (max_steps=10 means step >= 10)
        # Stage 2.2 needs 20 steps
        if stage_ctx.stage_id == "2.1":
            for step in range(11):  # 0-10, so current_step reaches 10
                stage_ctx.record_step(step)
        else:
            for step in range(21):  # 0-20, so current_step reaches 20
                stage_ctx.record_step(step)

        # Finalize stage
        executor.finalize_stage(stage_ctx)

    # Should have processed both stages
    assert stage_ids == ["2.1", "2.2"]

    # State file should exist
    state_file = temp_checkpoint_dir / "state.json"
    assert state_file.exists()

    # State should show current progress (both stages completed)
    state = ExecutionState.load(state_file)
    assert state.run_name == "test_run"
    # After both stages complete, current_stage_index should be advanced
    assert state.current_stage_index == 2  # After both stages
    assert len(state.completed_stages) == 2


def test_stage_context_completion_tracking(simple_run_config, temp_checkpoint_dir):
    """Test that StageContext tracks completion correctly."""
    executor = RunExecutor(
        config=simple_run_config,
        checkpoint_dir=temp_checkpoint_dir,
    )

    for stage_ctx in executor.stages():
        # Initial state: not complete
        assert not stage_ctx.is_complete

        # Record steps up to and past completion target
        # For mode="steps", completion happens when current_step >= target
        completion_target = stage_ctx.completion_tracker.target
        for step in range(int(completion_target) + 1):  # +1 to actually reach target
            stage_ctx.record_step(step)

        # Should be complete after reaching target
        assert stage_ctx.is_complete

        # Finalize
        executor.finalize_stage(stage_ctx)


def test_stage_context_checkpoint_manager(temp_checkpoint_dir):
    """Test that StageContext checkpoint manager works."""
    config = RunConfig(
        name="checkpoint_test",
        description="Test checkpointing",
        stages=[
            StageSpec(
                stage_id="2.1",
                description="Test stage",
                completion=CompletionCriteria(mode="steps", max_steps=100),
                checkpoint=CheckpointStrategy(mode="interval", interval_steps=10),
            ),
        ],
        default_completion=CompletionCriteria(mode="steps", max_steps=100),
        default_checkpoint=CheckpointStrategy(mode="never"),
    )

    executor = RunExecutor(config=config, checkpoint_dir=temp_checkpoint_dir)

    for stage_ctx in executor.stages():
        # Should checkpoint at multiples of 10
        # Need to track when checkpoints happen
        assert not stage_ctx.should_checkpoint(5)
        assert stage_ctx.should_checkpoint(10)
        stage_ctx.checkpoint_manager.record_checkpoint(10)  # Mark checkpoint saved

        assert not stage_ctx.should_checkpoint(15)
        assert stage_ctx.should_checkpoint(20)


# =============================================================================
# Test: Resume from Interrupt
# =============================================================================

def test_resume_from_interrupt(simple_run_config, temp_checkpoint_dir):
    """Test resuming from an interrupted run."""
    # First run: complete first stage only
    executor1 = RunExecutor(
        config=simple_run_config,
        checkpoint_dir=temp_checkpoint_dir,
    )

    stages_completed = []
    for i, stage_ctx in enumerate(executor1.stages()):
        if i == 0:
            # Complete first stage (need step >= 10)
            for step in range(11):
                stage_ctx.record_step(step)
            executor1.finalize_stage(stage_ctx)
            stages_completed.append(stage_ctx.stage_id)
        else:
            # Simulate interrupt on second stage
            break

    assert stages_completed == ["2.1"]

    # State file should exist
    state_file = temp_checkpoint_dir / "state.json"
    assert state_file.exists()

    # Verify first stage marked complete
    state = ExecutionState.load(state_file)
    assert "2.1" in state.completed_stages

    # Resume run: should skip first stage and start from second
    executor2 = RunExecutor(
        config=simple_run_config,
        checkpoint_dir=temp_checkpoint_dir,
        resume=True,
    )

    resumed_stages = []
    for stage_ctx in executor2.stages():
        resumed_stages.append(stage_ctx.stage_id)
        # Complete it (need step >= 20 for stage 2.2)
        for step in range(21):
            stage_ctx.record_step(step)
        executor2.finalize_stage(stage_ctx)

    # Should only process second stage (first was skipped as complete)
    assert resumed_stages == ["2.2"]

    # Final state should show both stages complete
    final_state = ExecutionState.load(state_file)
    assert len(final_state.completed_stages) == 2
    assert "2.1" in final_state.completed_stages
    assert "2.2" in final_state.completed_stages


def test_resume_without_skip_completed(simple_run_config, temp_checkpoint_dir):
    """Test resuming without skipping completed stages."""
    # First run: complete first stage
    executor1 = RunExecutor(
        config=simple_run_config,
        checkpoint_dir=temp_checkpoint_dir,
    )

    for i, stage_ctx in enumerate(executor1.stages()):
        if i == 0:
            for step in range(10):
                stage_ctx.record_step(step)
            executor1.finalize_stage(stage_ctx)
            break

    # Modify config to disable skip_completed
    config_no_skip = RunConfig(
        name=simple_run_config.name,
        description=simple_run_config.description,
        stages=simple_run_config.stages,
        default_completion=simple_run_config.default_completion,
        default_checkpoint=simple_run_config.default_checkpoint,
        skip_completed=False,  # Don't skip completed stages
    )

    # Resume run: should re-run first stage
    executor2 = RunExecutor(
        config=config_no_skip,
        checkpoint_dir=temp_checkpoint_dir,
        resume=True,
    )

    resumed_stages = []
    for stage_ctx in executor2.stages():
        resumed_stages.append(stage_ctx.stage_id)
        for step in range(10):
            stage_ctx.record_step(step)
        executor2.finalize_stage(stage_ctx)

    # Should process both stages (including the already-completed one)
    assert resumed_stages == ["2.1", "2.2"]


# =============================================================================
# Test: Stage Slicing
# =============================================================================

def test_stage_slicing():
    """Test that stage slicing works correctly."""
    config = RunConfig.from_yaml("configs/runs/stage2_full.yaml")

    # Slice to subset of stages (2.10 was split into 2.10.1, 2.10.2, 2.10.3)
    sliced = config.slice_stages("2.5", "2.10.3")

    assert len(sliced.stages) == 8  # 2.5, 2.6, 2.7, 2.8, 2.9, 2.10.1, 2.10.2, 2.10.3
    assert sliced.stage_ids == ["2.5", "2.6", "2.7", "2.8", "2.9", "2.10.1", "2.10.2", "2.10.3"]
    assert "2.5" in sliced.name  # Name should reflect slice


def test_stage_slicing_start_only():
    """Test slicing with only start stage."""
    config = RunConfig.from_yaml("configs/runs/stage2_debug.yaml")

    sliced = config.slice_stages("2.2", None)

    assert sliced.stage_ids == ["2.2", "2.3"]


def test_stage_slicing_end_only():
    """Test slicing with only end stage."""
    config = RunConfig.from_yaml("configs/runs/stage2_debug.yaml")

    sliced = config.slice_stages(None, "2.2")

    assert sliced.stage_ids == ["2.1", "2.2"]


# =============================================================================
# Test: Error Cases
# =============================================================================

def test_load_nonexistent_config():
    """Test loading a config that doesn't exist."""
    with pytest.raises(FileNotFoundError):
        RunConfig.from_yaml("configs/runs/nonexistent.yaml")


def test_resume_without_state_file(simple_run_config, temp_checkpoint_dir):
    """Test that resume fails gracefully without state file."""
    with pytest.raises(FileNotFoundError):
        RunExecutor(
            config=simple_run_config,
            checkpoint_dir=temp_checkpoint_dir,
            resume=True,  # Try to resume but no state file exists
        )


def test_invalid_stage_slice():
    """Test that invalid stage slices raise errors."""
    config = RunConfig.from_yaml("configs/runs/stage2_debug.yaml")

    # Start stage not in config
    with pytest.raises(ValueError):
        config.slice_stages("2.99", "2.3")

    # End stage not in config
    with pytest.raises(ValueError):
        config.slice_stages("2.1", "2.99")

    # Start comes after end
    with pytest.raises(ValueError):
        config.slice_stages("2.3", "2.1")


# =============================================================================
# Test: Execution State Persistence
# =============================================================================

def test_execution_state_save_load(temp_checkpoint_dir):
    """Test ExecutionState serialization."""
    state = ExecutionState(run_name="test_run")
    state.mark_stage_complete("2.1", {"reason": "Test completion", "step": 100})
    state.mark_stage_complete("2.2", {"reason": "Test completion", "step": 200})
    state.total_steps = 300
    state.current_stage_index = 2

    # Save
    state_file = temp_checkpoint_dir / "state.json"
    state.save(state_file)

    # Load
    loaded = ExecutionState.load(state_file)

    assert loaded.run_name == "test_run"
    assert loaded.total_steps == 300
    assert loaded.current_stage_index == 2
    assert len(loaded.completed_stages) == 2
    assert "2.1" in loaded.completed_stages
    assert "2.2" in loaded.completed_stages
    assert loaded.stage_results["2.1"]["step"] == 100
    assert loaded.stage_results["2.2"]["step"] == 200


# =============================================================================
# Run Tests
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
