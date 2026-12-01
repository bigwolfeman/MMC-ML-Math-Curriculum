"""Tests for olympiad_data.runs.checkpointing module."""

import pytest
import math
import tempfile
from pathlib import Path

from olympiad_data.runs.schema import CheckpointStrategy
from olympiad_data.runs.checkpointing import (
    CheckpointManager,
    DifficultyScheduler,
    get_difficulty_at_progress,
    create_checkpoint_path,
    find_latest_checkpoint,
)


class TestCheckpointManager:
    """Tests for CheckpointManager class."""

    def test_interval_mode(self):
        """Test interval checkpoint mode."""
        strategy = CheckpointStrategy(mode="interval", interval_steps=100)
        manager = CheckpointManager(strategy, "2.1")

        # Not yet at interval
        assert not manager.should_checkpoint(50)
        assert not manager.should_checkpoint(99)

        # At interval
        assert manager.should_checkpoint(100)

        # Record checkpoint, then check again
        manager.record_checkpoint(100)
        assert not manager.should_checkpoint(150)
        assert manager.should_checkpoint(200)

    def test_interval_mode_first_checkpoint(self):
        """Test first checkpoint happens at correct interval."""
        strategy = CheckpointStrategy(mode="interval", interval_steps=100)
        manager = CheckpointManager(strategy, "2.1")

        # First checkpoint at step 100
        assert not manager.should_checkpoint(50)
        assert manager.should_checkpoint(100)

    def test_interval_mode_multiple_checkpoints(self):
        """Test multiple checkpoints at regular intervals."""
        strategy = CheckpointStrategy(mode="interval", interval_steps=100)
        manager = CheckpointManager(strategy, "2.1")

        # First checkpoint
        assert manager.should_checkpoint(100)
        manager.record_checkpoint(100)

        # Second checkpoint
        assert not manager.should_checkpoint(150)
        assert manager.should_checkpoint(200)
        manager.record_checkpoint(200)

        # Third checkpoint
        assert not manager.should_checkpoint(250)
        assert manager.should_checkpoint(300)

    def test_on_enter_mode(self):
        """Test on_enter checkpoint mode."""
        strategy = CheckpointStrategy(mode="on_enter")
        manager = CheckpointManager(strategy, "2.1")

        # Should checkpoint on enter
        assert manager.should_checkpoint(0, event="stage_enter")

        # After recording, shouldn't checkpoint again for enter
        manager.record_checkpoint(0, event="stage_enter")
        assert not manager.should_checkpoint(0, event="stage_enter")

        # But should checkpoint on complete
        assert manager.should_checkpoint(1000, event="stage_complete")

    def test_on_enter_mode_no_checkpoint_during_training(self):
        """Test on_enter mode doesn't checkpoint during normal training."""
        strategy = CheckpointStrategy(mode="on_enter")
        manager = CheckpointManager(strategy, "2.1")

        # Record the enter checkpoint
        manager.record_checkpoint(0, event="stage_enter")

        # Should not checkpoint during training
        assert not manager.should_checkpoint(100)
        assert not manager.should_checkpoint(500)
        assert not manager.should_checkpoint(1000)

    def test_on_complete_mode(self):
        """Test on_complete checkpoint mode."""
        strategy = CheckpointStrategy(mode="on_complete")
        manager = CheckpointManager(strategy, "2.1")

        # Should not checkpoint during training
        assert not manager.should_checkpoint(500)

        # Should checkpoint on complete
        assert manager.should_checkpoint(1000, event="stage_complete")

    def test_never_mode(self):
        """Test never checkpoint mode."""
        strategy = CheckpointStrategy(mode="never")
        manager = CheckpointManager(strategy, "2.1")

        # Never checkpoints
        assert not manager.should_checkpoint(0)
        assert not manager.should_checkpoint(1000)
        assert not manager.should_checkpoint(1000, event="stage_complete")

        # Except manual
        assert manager.should_checkpoint(0, event="manual")

    def test_never_mode_ignores_all_events_except_manual(self):
        """Test never mode truly never checkpoints except manual."""
        strategy = CheckpointStrategy(mode="never")
        manager = CheckpointManager(strategy, "2.1")

        # No checkpoints for any event
        assert not manager.should_checkpoint(0, event="stage_enter")
        assert not manager.should_checkpoint(100, event="interval")
        assert not manager.should_checkpoint(1000, event="stage_complete")

        # Only manual works
        assert manager.should_checkpoint(0, event="manual")
        assert manager.should_checkpoint(500, event="manual")

    def test_on_stage_enter(self):
        """Test stage enter handling."""
        strategy = CheckpointStrategy(mode="on_enter")
        manager = CheckpointManager(strategy, "2.1")

        # Enter new stage
        should_save = manager.on_stage_enter("2.2")
        assert should_save
        assert manager.stage_id == "2.2"

    def test_on_stage_enter_resets_entered_flag(self):
        """Test entering a new stage resets the entered flag."""
        strategy = CheckpointStrategy(mode="on_enter")
        manager = CheckpointManager(strategy, "2.1")

        # Enter and checkpoint
        manager.on_stage_enter("2.1")
        manager.record_checkpoint(0, event="stage_enter")

        # Enter new stage - should be able to checkpoint again
        should_save = manager.on_stage_enter("2.2")
        assert should_save

    def test_on_stage_complete(self):
        """Test stage complete handling."""
        strategy = CheckpointStrategy(mode="on_complete")
        manager = CheckpointManager(strategy, "2.1")

        # Complete stage
        should_save = manager.on_stage_complete(1000)
        assert should_save

    def test_record_step(self):
        """Test recording training steps."""
        strategy = CheckpointStrategy(mode="interval", interval_steps=100)
        manager = CheckpointManager(strategy, "2.1")

        assert manager.steps_since_checkpoint == 0

        manager.record_step()
        assert manager.steps_since_checkpoint == 1

        manager.record_step()
        assert manager.steps_since_checkpoint == 2

    def test_get_checkpoint_metadata(self):
        """Test checkpoint metadata generation."""
        strategy = CheckpointStrategy(
            mode="interval",
            interval_steps=100,
            save_optimizer=True,
            save_curriculum=False,
        )
        manager = CheckpointManager(strategy, "2.1")

        metadata = manager.get_checkpoint_metadata(100, "interval")

        assert metadata["stage_id"] == "2.1"
        assert metadata["step"] == 100
        assert metadata["event"] == "interval"
        assert metadata["checkpoint_number"] == 1
        assert metadata["save_optimizer"] is True
        assert metadata["save_curriculum"] is False

    def test_checkpoint_counter_increments(self):
        """Test checkpoint counter increments correctly."""
        strategy = CheckpointStrategy(mode="interval", interval_steps=100)
        manager = CheckpointManager(strategy, "2.1")

        assert manager.total_checkpoints == 0

        manager.record_checkpoint(100)
        assert manager.total_checkpoints == 1

        manager.record_checkpoint(200)
        assert manager.total_checkpoints == 2

    def test_manual_checkpoint_always_works(self):
        """Test manual checkpoints work in all modes."""
        for mode in ["interval", "on_complete", "on_enter", "never"]:
            if mode == "interval":
                strategy = CheckpointStrategy(mode=mode, interval_steps=100)
            else:
                strategy = CheckpointStrategy(mode=mode)

            manager = CheckpointManager(strategy, "2.1")
            assert manager.should_checkpoint(0, event="manual")


class TestDifficultyScheduler:
    """Tests for DifficultyScheduler class."""

    @pytest.mark.parametrize("schedule", ["linear", "cosine", "step"])
    def test_schedules_are_quarantined_to_default_difficulty(self, schedule):
        """Legacy schedules still load, but runtime difficulty is frozen."""
        scheduler = DifficultyScheduler(
            schedule=schedule,
            start_difficulty=0.2,
            end_difficulty=0.8,
            total_steps=100,
        )

        assert scheduler.get_difficulty(0) == pytest.approx(1.0)
        assert scheduler.get_difficulty(50) == pytest.approx(1.0)
        assert scheduler.get_difficulty(100) == pytest.approx(1.0)

    def test_validates_difficulty_range(self):
        """Test scheduler validates difficulty is in [0, 1]."""
        # Invalid start_difficulty
        with pytest.raises(ValueError, match="start_difficulty"):
            DifficultyScheduler(
                schedule="linear",
                start_difficulty=-0.1,
                end_difficulty=0.8,
                total_steps=100,
            )

        with pytest.raises(ValueError, match="start_difficulty"):
            DifficultyScheduler(
                schedule="linear",
                start_difficulty=1.5,
                end_difficulty=0.8,
                total_steps=100,
            )

        # Invalid end_difficulty
        with pytest.raises(ValueError, match="end_difficulty"):
            DifficultyScheduler(
                schedule="linear",
                start_difficulty=0.2,
                end_difficulty=-0.1,
                total_steps=100,
            )

        with pytest.raises(ValueError, match="end_difficulty"):
            DifficultyScheduler(
                schedule="linear",
                start_difficulty=0.2,
                end_difficulty=1.5,
                total_steps=100,
            )

    def test_validates_total_steps(self):
        """Test scheduler validates total_steps >= 1."""
        with pytest.raises(ValueError, match="total_steps"):
            DifficultyScheduler(
                schedule="linear",
                start_difficulty=0.2,
                end_difficulty=0.8,
                total_steps=0,
            )

        with pytest.raises(ValueError, match="total_steps"):
            DifficultyScheduler(
                schedule="linear",
                start_difficulty=0.2,
                end_difficulty=0.8,
                total_steps=-10,
            )

    def test_unknown_legacy_schedule_is_quarantined(self):
        """Unknown restored schedule names do not affect runtime difficulty."""
        scheduler = DifficultyScheduler(
            schedule="linear",
            start_difficulty=0.2,
            end_difficulty=0.8,
            total_steps=100,
        )

        # Manually set invalid schedule to bypass validation
        scheduler.schedule = "invalid"

        assert scheduler.get_difficulty(50) == pytest.approx(1.0)


class TestGetDifficultyAtProgress:
    """Tests for get_difficulty_at_progress function."""

    @pytest.mark.parametrize("schedule", ["linear", "cosine", "step"])
    def test_convenience_function_is_quarantined(self, schedule):
        """Legacy progress helper returns the frozen runtime difficulty."""
        assert get_difficulty_at_progress(0.0, 0.2, 0.8, schedule) == pytest.approx(1.0)
        assert get_difficulty_at_progress(0.5, 0.2, 0.8, schedule) == pytest.approx(1.0)
        assert get_difficulty_at_progress(1.0, 0.2, 0.8, schedule) == pytest.approx(1.0)


class TestCheckpointPaths:
    """Tests for checkpoint path utilities."""

    def test_create_checkpoint_path(self, tmp_path):
        """Test checkpoint path generation."""
        path = create_checkpoint_path(tmp_path, "2.1", 5000, "interval")

        assert path.parent == tmp_path
        assert "2-1" in str(path)  # Stage ID sanitized
        assert "interval" in str(path)
        assert "5000" in str(path)
        assert path.suffix == ".pt"

    def test_create_checkpoint_path_sanitizes_stage_id(self, tmp_path):
        """Test stage ID sanitization in checkpoint paths."""
        path = create_checkpoint_path(tmp_path, "2.10", 1000, "interval")

        # Dots should be replaced with dashes
        assert "2-10" in str(path)
        assert "2.10" not in str(path)

    def test_create_checkpoint_path_with_custom_prefix(self, tmp_path):
        """Test checkpoint path with custom prefix."""
        path = create_checkpoint_path(
            tmp_path, "2.1", 5000, "interval", prefix="model"
        )

        assert "model_2-1_interval_step5000.pt" == path.name

    def test_create_checkpoint_path_creates_directory(self, tmp_path):
        """Test checkpoint path creation creates parent directory."""
        checkpoint_dir = tmp_path / "checkpoints" / "nested"

        # Directory shouldn't exist yet
        assert not checkpoint_dir.exists()

        # Create checkpoint path
        path = create_checkpoint_path(checkpoint_dir, "2.1", 5000, "interval")

        # Directory should now exist
        assert checkpoint_dir.exists()
        assert path.parent == checkpoint_dir

    def test_find_latest_checkpoint(self, tmp_path):
        """Test finding latest checkpoint."""
        # Create some checkpoints with time delays
        import time

        path1 = tmp_path / "checkpoint_2-1_interval_step1000.pt"
        path1.write_bytes(b"")
        time.sleep(0.01)  # Small delay to ensure different mtimes

        path2 = tmp_path / "checkpoint_2-1_interval_step2000.pt"
        path2.write_bytes(b"")

        latest = find_latest_checkpoint(tmp_path)
        assert "step2000" in str(latest)

    def test_find_latest_with_stage_filter(self, tmp_path):
        """Test filtering by stage ID."""
        import time

        path1 = tmp_path / "checkpoint_2-1_interval_step1000.pt"
        path1.write_bytes(b"")
        time.sleep(0.01)

        path2 = tmp_path / "checkpoint_2-2_interval_step2000.pt"
        path2.write_bytes(b"")

        latest_2_1 = find_latest_checkpoint(tmp_path, stage_id="2.1")
        assert "2-1" in str(latest_2_1)
        assert "step1000" in str(latest_2_1)

    def test_find_latest_with_multiple_stages(self, tmp_path):
        """Test finding latest across multiple stages."""
        import time

        # Create checkpoints for different stages
        (tmp_path / "checkpoint_2-1_interval_step1000.pt").write_bytes(b"")
        time.sleep(0.01)
        (tmp_path / "checkpoint_2-2_interval_step500.pt").write_bytes(b"")
        time.sleep(0.01)
        (tmp_path / "checkpoint_2-1_interval_step2000.pt").write_bytes(b"")

        # Without filter - should get the most recent
        latest = find_latest_checkpoint(tmp_path)
        assert "step2000" in str(latest)

        # With filter for 2.2 - should get that stage's checkpoint
        latest_2_2 = find_latest_checkpoint(tmp_path, stage_id="2.2")
        assert "2-2" in str(latest_2_2)

    def test_find_returns_none_for_empty(self, tmp_path):
        """Test returns None when no checkpoints exist."""
        assert find_latest_checkpoint(tmp_path) is None

    def test_find_returns_none_for_nonexistent_directory(self):
        """Test returns None when directory doesn't exist."""
        nonexistent = Path("/tmp/definitely_does_not_exist_12345")
        assert find_latest_checkpoint(nonexistent) is None

    def test_find_returns_none_for_stage_with_no_checkpoints(self, tmp_path):
        """Test returns None when stage has no checkpoints."""
        # Create checkpoint for stage 2.1
        (tmp_path / "checkpoint_2-1_interval_step1000.pt").write_bytes(b"")

        # Search for stage 2.2 - should return None
        assert find_latest_checkpoint(tmp_path, stage_id="2.2") is None

    def test_find_with_custom_prefix(self, tmp_path):
        """Test finding checkpoints with custom prefix."""
        import time

        # Create checkpoints with custom prefix
        path1 = tmp_path / "model_2-1_interval_step1000.pt"
        path1.write_bytes(b"")
        time.sleep(0.01)

        path2 = tmp_path / "model_2-1_interval_step2000.pt"
        path2.write_bytes(b"")

        # Default prefix shouldn't find anything
        assert find_latest_checkpoint(tmp_path) is None

        # Custom prefix should find the checkpoints
        latest = find_latest_checkpoint(tmp_path, prefix="model")
        assert "step2000" in str(latest)
