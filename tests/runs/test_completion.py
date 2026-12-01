#!/usr/bin/env python3
"""
Tests for completion criteria tracking.

Tests cover:
- aime_accuracy mode: consecutive perfect tracking and reset behavior
- steps mode: fixed step count completion
- loss mode: threshold completion with sliding window
- timeout_steps: safety limit for all modes
- serialization: roundtrip preservation of state
- manual completion: user-triggered completion
- edge cases: invalid inputs, boundary conditions
"""

import pytest

from olympiad_data.runs.completion import (
    CompletionTracker,
    CompletionResult,
    create_tracker,
)


def _step_with_heldout(tracker, step, loss):
    """One training step followed by one held-out evaluation of ``loss``."""
    tracker.record_step(step)
    tracker.record_heldout_loss(step, loss)


def test_token_budget_counts_exact_nonpadding_tokens_and_roundtrips():
    tracker = create_tracker("token_budget", target=1_000, timeout_steps=100)
    tracker.record_step(1)
    tracker.record_tokens(384)
    tracker.record_tokens(615)
    assert not tracker.check().is_complete

    restored = CompletionTracker.from_dict(tracker.to_dict())
    restored.record_step(2)
    restored.record_tokens(1)
    result = restored.check()

    assert result.is_complete
    assert result.metadata["nonpad_tokens"] == 1_000


def test_token_budget_rejects_negative_token_updates():
    tracker = create_tracker("token_budget", target=1)
    with pytest.raises(ValueError, match="non-negative"):
        tracker.record_tokens(-1)


class TestCompletionTrackerCreation:
    """Tests for CompletionTracker instantiation and validation."""

    def test_create_aime_accuracy_tracker(self):
        """Test creating tracker for aime_accuracy mode."""
        tracker = create_tracker("aime_accuracy", target=3, timeout_steps=10000)
        assert tracker.mode == "aime_accuracy"
        assert tracker.target == 3
        assert tracker.timeout_steps == 10000
        assert tracker.consecutive_perfect == 0

    def test_create_steps_tracker(self):
        """Test creating tracker for steps mode."""
        tracker = create_tracker("steps", target=5000)
        assert tracker.mode == "steps"
        assert tracker.target == 5000
        assert tracker.timeout_steps is None
        assert tracker.current_step == 0

    def test_create_loss_tracker(self):
        """Test creating tracker for loss mode."""
        tracker = create_tracker("loss", target=0.5, loss_window_size=200)
        assert tracker.mode == "loss"
        assert tracker.target == 0.5
        assert tracker.loss_window_size == 200
        assert len(tracker.recent_losses) == 0

    def test_invalid_mode(self):
        """Test that invalid mode raises ValueError."""
        with pytest.raises(ValueError, match="Invalid mode"):
            create_tracker("invalid_mode", target=10)

    def test_aime_accuracy_invalid_target(self):
        """Test that aime_accuracy mode requires positive integer target."""
        with pytest.raises(ValueError, match="positive integer"):
            create_tracker("aime_accuracy", target=0)

        with pytest.raises(ValueError, match="positive integer"):
            create_tracker("aime_accuracy", target=-5)

        with pytest.raises(ValueError, match="positive integer"):
            create_tracker("aime_accuracy", target=2.5)

    def test_steps_invalid_target(self):
        """Test that steps mode requires positive integer target."""
        with pytest.raises(ValueError, match="positive integer"):
            create_tracker("steps", target=0)

        with pytest.raises(ValueError, match="positive integer"):
            create_tracker("steps", target=-1000)

        with pytest.raises(ValueError, match="positive integer"):
            create_tracker("steps", target=100.5)

    def test_loss_invalid_target(self):
        """Test that loss mode requires positive target."""
        with pytest.raises(ValueError, match="positive"):
            create_tracker("loss", target=0)

        with pytest.raises(ValueError, match="positive"):
            create_tracker("loss", target=-0.5)

    def test_invalid_timeout_steps(self):
        """Test that timeout_steps must be positive."""
        with pytest.raises(ValueError, match="positive"):
            create_tracker("steps", target=1000, timeout_steps=0)

        with pytest.raises(ValueError, match="positive"):
            create_tracker("steps", target=1000, timeout_steps=-500)


class TestAimeAccuracyMode:
    """Tests for aime_accuracy completion mode."""

    def test_consecutive_perfect_tracking(self):
        """Test tracking of consecutive perfect evaluations."""
        tracker = create_tracker("aime_accuracy", target=3)

        # First perfect eval
        tracker.record_eval(100, perfect=True)
        assert tracker.consecutive_perfect == 1
        result = tracker.check()
        assert not result.is_complete
        assert result.metadata["consecutive_perfect"] == 1

        # Second perfect eval
        tracker.record_eval(200, perfect=True)
        assert tracker.consecutive_perfect == 2
        result = tracker.check()
        assert not result.is_complete

        # Third perfect eval - should complete
        tracker.record_eval(300, perfect=True)
        assert tracker.consecutive_perfect == 3
        result = tracker.check()
        assert result.is_complete
        assert not result.timed_out
        assert "3 consecutive perfect" in result.reason

    def test_reset_on_imperfect_eval(self):
        """Test that consecutive counter resets on imperfect evaluation."""
        tracker = create_tracker("aime_accuracy", target=3)

        # Two perfect evals
        tracker.record_eval(100, perfect=True)
        tracker.record_eval(200, perfect=True)
        assert tracker.consecutive_perfect == 2

        # Imperfect eval - should reset
        tracker.record_eval(300, perfect=False)
        assert tracker.consecutive_perfect == 0
        result = tracker.check()
        assert not result.is_complete

        # Need to start over
        tracker.record_eval(400, perfect=True)
        assert tracker.consecutive_perfect == 1

    def test_infer_perfect_from_accuracy(self):
        """Test inferring perfect status from accuracy score."""
        tracker = create_tracker("aime_accuracy", target=2)

        # Perfect accuracy (1.0)
        tracker.record_eval(100, accuracy=1.0)
        assert tracker.consecutive_perfect == 1

        # Imperfect accuracy (0.95)
        tracker.record_eval(200, accuracy=0.95)
        assert tracker.consecutive_perfect == 0

        # Perfect again
        tracker.record_eval(300, accuracy=1.0)
        tracker.record_eval(400, accuracy=1.0)
        assert tracker.consecutive_perfect == 2

        result = tracker.check()
        assert result.is_complete
        assert not result.timed_out

    def test_explicit_perfect_overrides_accuracy(self):
        """Test that explicit perfect parameter takes precedence."""
        tracker = create_tracker("aime_accuracy", target=2)

        # Provide both - perfect should be used
        tracker.record_eval(100, perfect=True, accuracy=0.5)
        assert tracker.consecutive_perfect == 1

        tracker.record_eval(200, perfect=False, accuracy=1.0)
        assert tracker.consecutive_perfect == 0

    def test_no_eval_data_ignored(self):
        """Test that evals with no perfect/accuracy data are ignored."""
        tracker = create_tracker("aime_accuracy", target=2)

        # Record eval with no data
        tracker.record_eval(100)
        assert tracker.consecutive_perfect == 0

        # Record with data
        tracker.record_eval(200, perfect=True)
        assert tracker.consecutive_perfect == 1


class TestStepsMode:
    """Tests for steps completion mode."""

    def test_steps_completion(self):
        """Test completion after fixed step count."""
        tracker = create_tracker("steps", target=1000)

        # Record steps
        tracker.record_step(500)
        result = tracker.check()
        assert not result.is_complete
        assert result.metadata["step"] == 500
        assert result.metadata["target"] == 1000

        # At target
        tracker.record_step(1000)
        result = tracker.check()
        assert result.is_complete
        assert not result.timed_out
        assert "1000 training steps" in result.reason

        # Beyond target (still complete)
        tracker.record_step(1500)
        result = tracker.check()
        assert result.is_complete

    def test_steps_mode_ignores_evals(self):
        """Test that steps mode ignores eval recordings."""
        tracker = create_tracker("steps", target=100)

        # Record evals (should be ignored)
        tracker.record_eval(10, perfect=True)
        tracker.record_eval(20, perfect=True)
        tracker.record_eval(30, perfect=True)

        # Only step count matters
        tracker.record_step(50)
        result = tracker.check()
        assert not result.is_complete

        tracker.record_step(100)
        result = tracker.check()
        assert result.is_complete


class TestLossMode:
    """Tests for loss completion mode."""

    def test_loss_threshold_completion(self):
        """Test completion when loss drops below threshold."""
        tracker = create_tracker("loss", target=0.5, loss_window_size=10)

        # Fill window with high loss
        for step in range(5):
            _step_with_heldout(tracker, step, 1.0)

        result = tracker.check()
        assert not result.is_complete  # Window not full yet

        # Complete window with high loss
        for step in range(5, 10):
            _step_with_heldout(tracker, step, 1.0)

        result = tracker.check()
        assert not result.is_complete  # Loss too high
        assert result.metadata["avg_loss"] == 1.0

        # Add low losses to bring average below threshold
        for step in range(10, 20):
            _step_with_heldout(tracker, step, 0.1)

        result = tracker.check()
        assert result.is_complete
        assert "below threshold" in result.reason
        assert result.metadata["avg_loss"] < 0.5

    def test_loss_window_sliding(self):
        """Test that loss window properly slides and forgets old values."""
        tracker = create_tracker("loss", target=0.5, loss_window_size=5)

        # Fill with high loss
        for step in range(5):
            _step_with_heldout(tracker, step, 1.0)

        result = tracker.check()
        assert not result.is_complete

        # Add low losses - old high losses should slide out
        for step in range(5, 10):
            _step_with_heldout(tracker, step, 0.1)

        result = tracker.check()
        assert result.is_complete
        # Window should only contain recent low losses
        assert all(loss == 0.1 for loss in tracker.recent_losses)

    def test_loss_mode_requires_full_window(self):
        """Test that loss mode requires full window before completion."""
        tracker = create_tracker("loss", target=0.5, loss_window_size=100)

        # Add some low losses (but not enough)
        for step in range(50):
            _step_with_heldout(tracker, step, 0.1)

        result = tracker.check()
        assert not result.is_complete
        assert result.metadata["window_fill"] == 50
        assert result.metadata["window_size"] == 100

    def test_loss_mode_ignores_evals(self):
        """Test that loss mode ignores eval recordings."""
        tracker = create_tracker("loss", target=0.5, loss_window_size=10)

        # Record evals (should be ignored)
        tracker.record_eval(10, perfect=True)
        tracker.record_eval(20, perfect=True)

        # Only loss matters
        for step in range(10):
            _step_with_heldout(tracker, step, 0.1)

        result = tracker.check()
        assert result.is_complete


class TestHeldoutLossGraduation:
    """Loss mode reads held-out losses only (runs/completion.py docstring)."""

    def test_training_loss_cannot_reach_the_tracker(self):
        tracker = create_tracker("loss", target=0.001, loss_window_size=3)
        with pytest.raises(TypeError):
            tracker.record_step(1, loss=0.0)
        tracker.record_step(1)
        assert list(tracker.recent_losses) == []
        assert not tracker.check().is_complete

    def test_graduates_below_the_threshold_and_not_above(self):
        above = create_tracker("loss", target=0.001, loss_window_size=3)
        below = create_tracker("loss", target=0.001, loss_window_size=3)
        for step, (hi, lo) in enumerate([(0.0011, 0.0009), (0.0012, 0.0008), (0.0010001, 0.0010)]):
            above.record_step(step)
            above.record_heldout_loss(step, hi)
            below.record_step(step)
            below.record_heldout_loss(step, lo)
        assert not above.check().is_complete
        result = below.check()
        assert result.is_complete
        assert result.metadata["avg_loss"] == pytest.approx(0.0009)

    def test_one_low_eval_does_not_graduate_a_high_window(self):
        tracker = create_tracker("loss", target=0.001, loss_window_size=3)
        for step, value in enumerate([0.5, 0.5, 0.0]):
            _step_with_heldout(tracker, step, value)
        assert not tracker.check().is_complete

    @pytest.mark.parametrize("mode,target", [("aime_accuracy", 3), ("steps", 10), ("samples", 5)])
    def test_heldout_loss_on_another_mode_raises(self, mode, target):
        tracker = create_tracker(mode, target=target)
        with pytest.raises(ValueError, match="record_heldout_loss"):
            tracker.record_heldout_loss(0, 0.1)

    @pytest.mark.parametrize("value", [float("nan"), float("inf"), -0.1])
    def test_heldout_loss_must_be_finite_and_nonnegative(self, value):
        tracker = create_tracker("loss", target=0.001, loss_window_size=3)
        with pytest.raises(ValueError):
            tracker.record_heldout_loss(0, value)

    def test_not_graduated_reason_roundtrips_through_state(self):
        tracker = create_tracker("loss", target=0.001, loss_window_size=3, timeout_steps=10)
        tracker.record_step(0)
        tracker.record_step(10)
        result = tracker.check()
        assert result.timed_out and not result.is_complete
        tracker.mark_not_graduated(result.reason)
        state = tracker.to_dict()
        assert state["not_graduated_reason"] == result.reason
        restored = CompletionTracker.from_dict(state)
        assert restored.not_graduated_reason == result.reason
        live = create_tracker("loss", target=0.001, loss_window_size=3, timeout_steps=10)
        live.load_progress_state_dict(state)
        assert live.not_graduated_reason == result.reason


class TestTimeoutSteps:
    """Tests for timeout_steps safety limit."""

    def test_timeout_in_aime_accuracy_mode(self):
        """Test that timeout triggers in aime_accuracy mode."""
        tracker = create_tracker("aime_accuracy", target=5, timeout_steps=100)

        # Timeout is based on elapsed steps within the stage
        # Record step 0 (start), then step 99 (99 steps elapsed)
        tracker.record_step(0)  # start_step = 0
        tracker.record_step(99)  # steps_in_stage = 99
        result = tracker.check()
        assert not result.is_complete  # Need 100 steps, only 99 elapsed

        # Hit timeout (100 steps elapsed)
        tracker.record_step(100)  # steps_in_stage = 100
        result = tracker.check()
        assert not result.is_complete
        assert result.timed_out
        assert "Timeout" in result.reason
        assert "100 steps" in result.reason

    def test_timeout_in_steps_mode(self):
        """Test that timeout can trigger before target in steps mode."""
        tracker = create_tracker("steps", target=1000, timeout_steps=500)

        # Timeout is based on elapsed steps within the stage
        tracker.record_step(0)  # start_step = 0
        tracker.record_step(499)  # steps_in_stage = 499
        result = tracker.check()
        assert not result.is_complete

        tracker.record_step(500)  # steps_in_stage = 500
        result = tracker.check()
        assert not result.is_complete
        assert result.timed_out
        assert "Timeout" in result.reason

    def test_timeout_in_loss_mode(self):
        """Test that timeout triggers in loss mode."""
        tracker = create_tracker("loss", target=0.1, loss_window_size=10, timeout_steps=50)

        # Fill window with high loss
        for step in range(10):
            _step_with_heldout(tracker, step, 1.0)

        # Continue to timeout (need to reach step 50)
        for step in range(10, 51):
            _step_with_heldout(tracker, step, 1.0)

        result = tracker.check()
        assert not result.is_complete
        assert result.timed_out
        assert "Timeout" in result.reason

    def test_no_timeout_when_none(self):
        """Test that None timeout_steps means no timeout."""
        tracker = create_tracker("steps", target=100, timeout_steps=None)

        # Can go beyond reasonable step counts
        tracker.record_step(1000000)
        result = tracker.check()
        assert result.is_complete
        assert "Timeout" not in result.reason
        assert "1000000" not in result.reason


class TestManualCompletion:
    """Tests for manual completion triggering."""

    def test_manual_completion_overrides_criteria(self):
        """Test that manual completion takes precedence."""
        tracker = create_tracker("aime_accuracy", target=5)

        # Manually complete
        tracker.mark_complete("User requested early stop")

        result = tracker.check()
        assert result.is_complete
        assert "User requested early stop" in result.reason

    def test_manual_completion_with_default_reason(self):
        """Test manual completion with default reason."""
        tracker = create_tracker("steps", target=1000)

        tracker.mark_complete()

        result = tracker.check()
        assert result.is_complete
        assert "Manual completion" in result.reason

    def test_manual_completion_bypasses_timeout(self):
        """Test that manual completion works before timeout."""
        tracker = create_tracker("steps", target=1000, timeout_steps=500)

        tracker.record_step(100)
        tracker.mark_complete("Early stop due to convergence")

        result = tracker.check()
        assert result.is_complete
        assert "convergence" in result.reason
        assert "Timeout" not in result.reason


class TestSerialization:
    """Tests for tracker state serialization and deserialization."""

    def test_aime_accuracy_roundtrip(self):
        """Test serialization roundtrip for aime_accuracy mode."""
        tracker = create_tracker("aime_accuracy", target=3, timeout_steps=10000)

        # Build up some state
        tracker.record_step(500)
        tracker.record_eval(100, perfect=True)
        tracker.record_eval(200, perfect=True)

        # Serialize
        state = tracker.to_dict()

        # Deserialize
        restored = CompletionTracker.from_dict(state)

        assert restored.mode == "aime_accuracy"
        assert restored.target == 3
        assert restored.timeout_steps == 10000
        assert restored.current_step == 500
        assert restored.consecutive_perfect == 2
        assert restored.manually_completed is False

    def test_steps_mode_roundtrip(self):
        """Test serialization roundtrip for steps mode."""
        tracker = create_tracker("steps", target=5000)
        tracker.record_step(2500)

        state = tracker.to_dict()
        restored = CompletionTracker.from_dict(state)

        assert restored.mode == "steps"
        assert restored.target == 5000
        assert restored.current_step == 2500

    def test_loss_mode_roundtrip(self):
        """Test serialization roundtrip for loss mode."""
        tracker = create_tracker("loss", target=0.5, loss_window_size=50)

        # Add some losses
        for step in range(30):
            _step_with_heldout(tracker, step, 0.8 - step * 0.01)

        state = tracker.to_dict()
        restored = CompletionTracker.from_dict(state)

        assert restored.mode == "loss"
        assert restored.target == 0.5
        assert restored.loss_window_size == 50
        assert len(restored.recent_losses) == 30
        assert list(restored.recent_losses) == list(tracker.recent_losses)

    def test_manual_completion_roundtrip(self):
        """Test that manual completion state is preserved."""
        tracker = create_tracker("steps", target=1000)
        tracker.mark_complete("Custom reason")

        state = tracker.to_dict()
        restored = CompletionTracker.from_dict(state)

        assert restored.manually_completed is True
        result = restored.check()
        assert result.is_complete
        assert "Custom reason" in result.reason

    def test_serialized_state_structure(self):
        """Test that serialized state has expected structure."""
        tracker = create_tracker("aime_accuracy", target=3, timeout_steps=5000)
        tracker.record_step(100)
        tracker.record_eval(100, perfect=True)

        state = tracker.to_dict()

        # Check required fields
        assert "mode" in state
        assert "target" in state
        assert "timeout_steps" in state
        assert "current_step" in state
        assert "consecutive_perfect" in state
        assert "recent_losses" in state
        assert "manually_completed" in state

        # Check types
        assert isinstance(state["recent_losses"], list)
        assert isinstance(state["manually_completed"], bool)

    def test_progress_restore_keeps_runtime_timeout_policy(self):
        checkpoint_tracker = create_tracker(
            "aime_accuracy",
            target=3,
            timeout_steps=100_000,
        )
        checkpoint_tracker.record_step(576_402)
        checkpoint_tracker.record_step(676_402)
        checkpoint_tracker.record_eval(675_600, perfect=True)
        checkpoint_tracker.record_eval(676_000, perfect=True)
        assert checkpoint_tracker.check().timed_out

        runtime_tracker = create_tracker(
            "aime_accuracy",
            target=3,
            timeout_steps=None,
        )
        runtime_tracker.load_progress_state_dict(checkpoint_tracker.to_dict())

        assert runtime_tracker.timeout_steps is None
        assert runtime_tracker.target == 3
        assert runtime_tracker.current_step == 676_402
        assert runtime_tracker.steps_in_stage == 100_000
        assert runtime_tracker.consecutive_perfect == 2
        assert not runtime_tracker.check().timed_out

    def test_progress_restore_rejects_mode_change(self):
        checkpoint_tracker = create_tracker("steps", target=100)
        runtime_tracker = create_tracker("aime_accuracy", target=3)

        with pytest.raises(ValueError, match="mode changed across resume"):
            runtime_tracker.load_progress_state_dict(checkpoint_tracker.to_dict())


class TestEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_zero_step_tracker(self):
        """Test tracker at initialization (step 0)."""
        tracker = create_tracker("steps", target=100)

        result = tracker.check()
        assert not result.is_complete
        assert result.metadata["step"] == 0

    def test_exact_target_completion(self):
        """Test completion exactly at target for all modes."""
        # Steps mode
        tracker = create_tracker("steps", target=100)
        tracker.record_step(100)
        assert tracker.check().is_complete

        # AIME mode
        tracker = create_tracker("aime_accuracy", target=2)
        tracker.record_eval(0, perfect=True)
        tracker.record_eval(0, perfect=True)
        assert tracker.check().is_complete

    def test_loss_window_exactly_full(self):
        """Test loss completion when window is exactly full."""
        tracker = create_tracker("loss", target=0.5, loss_window_size=10)

        for step in range(10):
            _step_with_heldout(tracker, step, 0.1)

        result = tracker.check()
        assert result.is_complete

    def test_multiple_checks_same_state(self):
        """Test that multiple check calls on same state are consistent."""
        tracker = create_tracker("steps", target=100)
        tracker.record_step(150)

        result1 = tracker.check()
        result2 = tracker.check()
        result3 = tracker.check()

        assert result1.is_complete
        assert result2.is_complete
        assert result3.is_complete
        assert result1.reason == result2.reason == result3.reason

    def test_loss_with_zero_target(self):
        """Test that loss mode rejects zero target."""
        with pytest.raises(ValueError):
            create_tracker("loss", target=0.0)

    def test_very_large_window_size(self):
        """Test loss mode with very large window size."""
        tracker = create_tracker("loss", target=0.5, loss_window_size=10000)

        # Add few losses
        for step in range(100):
            _step_with_heldout(tracker, step, 0.1)

        result = tracker.check()
        assert not result.is_complete  # Window not full
        assert result.metadata["window_fill"] == 100

    def test_record_step_takes_no_loss_in_any_mode(self):
        """record_step has no loss argument: a training loss is never recorded."""
        tracker = create_tracker("steps", target=100)
        with pytest.raises(TypeError):
            tracker.record_step(50, loss=0.5)
        tracker.record_step(50)
        assert len(tracker.recent_losses) == 0

    def test_completion_result_metadata(self):
        """Test that CompletionResult provides useful metadata."""
        tracker = create_tracker("aime_accuracy", target=3)

        tracker.record_step(100)
        tracker.record_eval(100, perfect=True)

        result = tracker.check()

        assert "step" in result.metadata
        assert "consecutive_perfect" in result.metadata
        assert "target" in result.metadata
        assert result.metadata["step"] == 100
        assert result.metadata["consecutive_perfect"] == 1
        assert result.metadata["target"] == 3
