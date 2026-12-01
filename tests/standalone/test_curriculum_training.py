#!/usr/bin/env python3
"""
Tests for the curriculum training system.

This test module verifies:
1. StageMetrics rolling window accuracy
2. CurriculumState graduation logic
3. Regression blocking behavior
4. Review weight computation (inverse mastery)
5. CurriculumSampler batch composition
6. Checkpoint save/load
7. Complete training loop with mock model

Run with: pytest test_curriculum_training.py -v
"""

import json
import os
import random
import sys
import tempfile
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from olympiad_data.curriculum.metrics import (
    StageMetrics,
    WINDOW_SIZE,
    GROK_LOSS_THRESHOLD,
    GROK_WINDOW_SIZE,
    EVAL_WINDOW_SIZE,
)
from olympiad_data.curriculum.state import (
    CurriculumState,
    GRADUATION_THRESHOLD,
    REGRESSION_THRESHOLD,
    get_next_stage,
)
from olympiad_data.curriculum.sampler import CurriculumSampler, TrainingBatch
from olympiad_data.curriculum.checkpoint import (
    save_curriculum_checkpoint,
    load_curriculum_checkpoint,
    checkpoint_exists,
    get_checkpoint_info,
)
from olympiad_data.training.grading import (
    normalize_answer,
    extract_answer,
    compute_correctness,
    extract_boxed,
)


def fill_grok_threshold(state: CurriculumState, stage, loss: float = 0.003):
    """Helper to fill loss window to meet grok threshold for a stage."""
    for _ in range(GROK_WINDOW_SIZE):
        state.record_loss(stage, loss)


def fill_eval_threshold(
    state: CurriculumState,
    stage,
    aime_accuracy: float = 1.0,
    eval_loss: float = 0.05,
):
    """Helper to fill eval window to meet current graduation criteria."""
    for _ in range(EVAL_WINDOW_SIZE):
        state.record_eval(stage, aime_accuracy, eval_loss)


class TestStageMetrics:
    """Tests for StageMetrics class."""

    def test_empty_metrics(self):
        """Test metrics with no data."""
        metrics = StageMetrics(stage=1)
        assert metrics.accuracy == 0.0
        assert metrics.sample_count == 0
        assert not metrics.is_graduation_eligible

    def test_record_single(self):
        """Test recording a single result."""
        metrics = StageMetrics(stage=1)
        metrics.record(True)
        assert metrics.accuracy == 1.0
        assert metrics.sample_count == 1
        metrics.record(False)
        assert metrics.accuracy == 0.5
        assert metrics.sample_count == 2

    def test_window_size_limit(self):
        """Test that window doesn't exceed max size."""
        metrics = StageMetrics(stage=1, window_size=100, min_samples=50)

        # Record more than window size
        for i in range(150):
            metrics.record(True)

        assert metrics.sample_count == 100  # Window maxed at 100
        assert metrics.total_recorded == 150  # But total tracks all

    def test_rolling_accuracy(self):
        """Test rolling accuracy computation."""
        metrics = StageMetrics(stage=1, window_size=100, min_samples=50)

        # Fill with 50 correct, 50 incorrect
        for _ in range(50):
            metrics.record(True)
        for _ in range(50):
            metrics.record(False)

        assert metrics.accuracy == 0.5

        # Now add 50 more correct - should push out the first 50 correct
        for _ in range(50):
            metrics.record(True)

        # Window now has 50 incorrect + 50 correct = 50%
        assert metrics.accuracy == 0.5

    def test_graduation_eligibility(self):
        """Test graduation eligibility threshold."""
        metrics = StageMetrics(stage=1, window_size=1000, min_samples=1000)

        # Not eligible until 1000 samples
        for i in range(999):
            metrics.record(True)
            assert not metrics.is_graduation_eligible

        metrics.record(True)
        assert metrics.is_graduation_eligible

    def test_restore_window(self):
        """Test window restoration from saved data."""
        metrics = StageMetrics(stage=1)
        original_data = [True, False, True, True, False]
        metrics.restore_window(original_data)

        assert metrics.sample_count == 5
        assert metrics.accuracy == 3 / 5


class TestCurriculumState:
    """Tests for CurriculumState class."""

    def test_initial_state(self):
        """Test initial curriculum state."""
        state = CurriculumState()
        assert state.current_stage == 1
        assert state.total_steps == 0
        assert len(state.graduations) == 0

    def test_record_result(self):
        """Test recording results."""
        state = CurriculumState()
        state.record_result(1, correct=True)
        assert state.get_accuracy(1) == 1.0
        assert state.get_sample_count(1) == 1

    def test_graduation_threshold(self):
        """Test that graduation requires perfect evals and low eval loss."""
        state = CurriculumState(min_samples=100, window_size=100)

        fill_eval_threshold(state, 1, aime_accuracy=1.0, eval_loss=0.2)

        can_grad, reason = state.can_graduate()
        assert not can_grad
        assert "eval" in reason.lower() or "loss" in reason.lower()

        state = CurriculumState(min_samples=100, window_size=100)
        fill_eval_threshold(state, 1, aime_accuracy=1.0, eval_loss=0.05)

        can_grad, reason = state.can_graduate()
        assert can_grad

    def test_graduation_min_samples(self):
        """Test that graduation requires a full eval window."""
        state = CurriculumState(min_samples=1000, window_size=1000)

        for _ in range(EVAL_WINDOW_SIZE - 1):
            state.record_eval(1, 1.0, 0.05)

        can_grad, reason = state.can_graduate()
        assert not can_grad
        assert "evals" in reason.lower()

    def test_regression_blocking(self):
        """Test that regression blocks advancement."""
        state = CurriculumState(min_samples=100, window_size=100)

        # Graduate stage 1 using current eval-based gate.
        for _ in range(100):
            state.record_result(1, correct=True)
        fill_eval_threshold(state, 1)
        state.graduate()
        assert state.current_stage == 2

        # Achieve mastery on stage 2.
        for _ in range(100):
            state.record_result(2, correct=True)
        fill_eval_threshold(state, 2)

        # Now regress stage 1 below 85%
        for _ in range(20):
            state.record_result(1, correct=False)

        # Stage 1 accuracy should now be below 85%
        acc_1 = state.get_accuracy(1)
        assert acc_1 < REGRESSION_THRESHOLD

        # Should NOT be able to graduate
        can_grad, reason = state.can_graduate()
        assert not can_grad
        assert "regress" in reason.lower() or "stage 1" in reason.lower()

    def test_review_weights(self):
        """Test inverse mastery review weighting."""
        # Use lower thresholds for this test since we're testing review weights, not graduation
        state = CurriculumState(
            min_samples=100,
            window_size=100,
            graduation_threshold=0.70,  # Lower for testing
        )

        # Set up prior-stage mastery directly. Current stage "2.3" reviews [1, "2.1", "2.2"].
        state.current_stage = "2.3"
        state.stage_metrics[1].restore_window([True] * 95 + [False] * 5)
        state.stage_metrics["2.1"].restore_window([True] * 90 + [False] * 10)
        state.stage_metrics["2.2"].restore_window([True] * 75 + [False] * 25)

        weights = state.compute_review_weights()

        # "2.2" (lowest accuracy) should have highest weight.
        assert weights["2.2"] > weights["2.1"]
        assert weights["2.1"] >= weights[1]  # "2.1" > 1 or equal due to floor

        # Weights should sum to 1.0
        assert abs(sum(weights.values()) - 1.0) < 0.001


class TestCurriculumSampler:
    """Tests for CurriculumSampler batch sampling."""

    def test_batch_composition(self):
        """Test 50-50 lookback mixing in batch."""
        state = CurriculumState(min_samples=10, window_size=100)

        # Graduate to stage 3 so we have lookback stages
        for _ in range(10):
            state.record_result(1, True)
        state.curriculum_threshold = 0.5  # Hack for testing
        # Skip graduation for this test - just set stage directly
        state.current_stage = 3
        state.stage_metrics[1].restore_window([True] * 100)
        state.stage_metrics[2].restore_window([True] * 100)

        sampler = CurriculumSampler(state, seed=42)

        # Sample many batches and check distribution
        current_count = 0
        lookback_count = 0
        total_samples = 0

        for _ in range(100):
            batch = sampler.sample_batch(100)
            for cat in batch.categories:
                total_samples += 1
                if cat == "current":
                    current_count += 1
                elif cat == "lookback":
                    lookback_count += 1

        # Check approximate distribution (with tolerance for 50-50 split)
        current_pct = current_count / total_samples
        lookback_pct = lookback_count / total_samples

        assert 0.40 < current_pct < 0.60, f"Current: {current_pct:.2%}"
        assert 0.40 < lookback_pct < 0.60, f"Lookback: {lookback_pct:.2%}"


class TestCheckpoint:
    """Tests for checkpoint save/load."""

    def test_save_load_roundtrip(self):
        """Test that save/load preserves state."""
        # Create state with some history
        state = CurriculumState(min_samples=100, window_size=100)

        for _ in range(50):
            state.record_result(1, True)
        for _ in range(50):
            state.record_result(1, False)
        state.total_steps = 12345
        state.graduations.append((1, 1000))

        # Save and load
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            temp_path = f.name

        try:
            save_curriculum_checkpoint(state, temp_path)
            loaded = load_curriculum_checkpoint(temp_path)

            assert loaded.current_stage == state.current_stage
            assert loaded.total_steps == state.total_steps
            # JSON converts tuples to lists, so compare as lists
            assert [list(g) for g in loaded.graduations] == [list(g) for g in state.graduations]
            assert abs(loaded.get_accuracy(1) - state.get_accuracy(1)) < 0.001
            assert loaded.get_sample_count(1) == state.get_sample_count(1)

        finally:
            os.unlink(temp_path)

    def test_checkpoint_info(self):
        """Test checkpoint info extraction."""
        state = CurriculumState()
        for _ in range(50):
            state.record_result(1, True)
        state.total_steps = 500

        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
            temp_path = f.name

        try:
            save_curriculum_checkpoint(state, temp_path)
            info = get_checkpoint_info(temp_path)

            assert info is not None
            assert info["current_stage"] == 1
            assert info["total_steps"] == 500
            assert 1 in info["stages"]

        finally:
            os.unlink(temp_path)


class TestGrading:
    """Tests for answer grading utilities."""

    def test_normalize_answer(self):
        """Test answer normalization."""
        assert normalize_answer("  42  ") == "42"
        assert normalize_answer("\\boxed{42}") == "42"
        assert normalize_answer("1,234,567") == "1234567"
        assert normalize_answer("\\frac{1}{2}") == "1/2"

    def test_extract_boxed(self):
        """Test boxed answer extraction."""
        assert extract_boxed("The answer is \\boxed{42}") == "42"
        assert extract_boxed("\\boxed{x^2 + 1}") == "x^2 + 1"
        assert extract_boxed("No boxed here") is None

    def test_extract_answer(self):
        """Test answer extraction strategies."""
        # From boxed
        assert extract_answer("Therefore, \\boxed{42}") == "42"

        # From "answer is"
        assert "42" in extract_answer("The answer is 42")

        # From equation
        assert "8" in extract_answer("5 + 3 = 8", expect_numeric=True)

    def test_compute_correctness(self):
        """Test correctness computation."""
        assert compute_correctness("42", "42")
        assert compute_correctness("  42  ", "42")
        assert compute_correctness("0.5", "1/2", use_numeric=True)
        assert not compute_correctness("41", "42")


class TestMockTraining:
    """Test training loop with mock model."""

    def test_graduation_at_expected_loss(self):
        """Test that graduation occurs when grok threshold (loss) is met."""
        # Create mock "model" that returns correct answers with given probability
        class MockModel:
            def __init__(self, accuracy: float):
                self.accuracy = accuracy

            def respond(self, problem):
                if random.random() < self.accuracy:
                    return problem.answer
                return "wrong"

        # Set up state with small windows for faster testing
        state = CurriculumState(
            min_samples=100,
            window_size=100,
            graduation_threshold=0.98,
        )

        # Simulate training with 100% accuracy and passing evals.
        for _ in range(100):
            state.record_result(1, correct=True)
        fill_eval_threshold(state, 1)

        can_grad, _ = state.can_graduate()
        assert can_grad, "Should be able to graduate with passing evals"

        state.graduate()
        assert state.current_stage == 2

    def test_regression_blocks_graduation(self):
        """Test that regression prevents graduation."""
        state = CurriculumState(
            min_samples=50,
            window_size=100,
            graduation_threshold=0.98,
            regression_threshold=0.85,
        )

        # Graduate stage 1.
        for _ in range(50):
            state.record_result(1, True)
        fill_eval_threshold(state, 1)
        state.graduate()  # -> 2

        # Now on stage 2, perfect accuracy and eval gate met.
        for _ in range(50):
            state.record_result(2, True)
        fill_eval_threshold(state, 2)

        # Cause regression on stage 1
        for _ in range(70):  # Push accuracy below 85%
            state.record_result(1, False)

        # Should be blocked from graduating
        can_grad, reason = state.can_graduate()
        assert not can_grad
        assert "regress" in reason.lower() or "85" in reason

    def test_review_weighting_adapts(self):
        """Test that review weights change based on accuracy."""
        state = CurriculumState(min_samples=10, window_size=100)

        # Set up stages with different accuracies
        # current_stage is "2.2", so previous stages are [1, "2.1"].
        state.current_stage = "2.2"

        # Stage 1: High accuracy (95%)
        state.stage_metrics[1].restore_window([True] * 95 + [False] * 5)

        # Stage "2.1": Low accuracy (70%)
        state.stage_metrics["2.1"].restore_window([True] * 70 + [False] * 30)

        weights = state.compute_review_weights()

        # "2.1" should have higher weight (lower accuracy = more review needed)
        assert weights["2.1"] > weights[1], f"Stage '2.1' weight {weights['2.1']} should be > Stage 1 weight {weights[1]}"


def test_full_integration():
    """
    Full integration test simulating a short training run.

    This test:
    1. Creates curriculum state
    2. Simulates problem generation
    3. Records results and loss values
    4. Verifies graduation logic (loss-based)
    5. Verifies checkpoint save/load
    """
    print("\n=== Full Integration Test ===\n")

    # Create state
    state = CurriculumState(
        min_samples=50,
        window_size=100,
        graduation_threshold=0.95,  # Slightly lower for testing
        regression_threshold=0.80,
    )

    # Simulate training
    random.seed(42)

    steps = 0
    max_steps = 50

    # We need to check against stage like "2a", not just integer 3
    def is_past_first_stages(s):
        """Check if we've graduated past stage 1 and at least one sub-stage."""
        if isinstance(s, str):
            # String sub-stage like "2a", "2b", etc.
            return True
        return s > 1

    graduated_at_least_once = False

    while not (graduated_at_least_once and is_past_first_stages(state.current_stage)) and steps < max_steps:
        # Simulate batch
        batch_size = 10

        # Generate correct answers based on stage
        # Use a baseline loss that will allow graduation
        base_loss = 0.002  # Below grok threshold of 0.003

        for _ in range(batch_size):
            is_correct = random.random() < 0.98
            state.record_result(state.current_stage, is_correct)
            state.record_loss(state.current_stage, base_loss + random.random() * 0.001)
            state.record_eval(state.current_stage, 1.0, 0.05)

        steps += 1

        # Check graduation
        can_grad, _ = state.can_graduate()
        if can_grad:
            old_stage = state.current_stage
            state.graduate()
            graduated_at_least_once = True
            print(f"  Graduated from stage {old_stage} to {state.current_stage} at step {steps}")

    print(f"\n  Final stage: {state.current_stage}")
    print(f"  Total steps: {steps}")
    print(f"  Graduations: {state.graduations}")

    # Verify we made progress
    assert len(state.graduations) >= 1, "Should have graduated at least once"

    # Test checkpoint
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        temp_path = f.name

    try:
        save_curriculum_checkpoint(state, temp_path)
        loaded = load_curriculum_checkpoint(temp_path)
        assert loaded.current_stage == state.current_stage
        # JSON converts tuples to lists, so compare as lists
        assert [list(g) for g in loaded.graduations] == [list(g) for g in state.graduations]
        print("\n  Checkpoint save/load: OK")
    finally:
        os.unlink(temp_path)

    print("\n=== Integration Test Passed ===\n")


if __name__ == "__main__":
    # Run basic tests
    print("Running curriculum training tests...\n")

    # Run pytest if available
    pytest.main([__file__, "-v", "--tb=short"])
