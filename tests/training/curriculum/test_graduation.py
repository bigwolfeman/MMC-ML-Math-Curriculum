#!/usr/bin/env python3
"""
Tests for curriculum graduation behavior.

These tests exercise the EXISTING graduation logic before any refactoring.
They focus on the CurriculumState (aliased as TrainingCurriculumState in
train_olympiad.py) and its supporting StageMetrics.

Key behaviors verified:
- Loss and eval recording reach the correct internal windows.
- can_graduate() returns True only when all eval criteria are satisfied.
- graduate() advances current_stage to the correct next stage.
- Stages advance in the correct order (e.g. "2.1" -> "2.2").

NOTE: The inline graduation paths in train_olympiad.py (~3352–3513 and
~4246–4349) depend on this state object. Tests here validate the state
object's contract, not the orchestration code around it.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Make src/ importable
# ---------------------------------------------------------------------------
_SRC = Path(__file__).parent.parent.parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from olympiad_data.curriculum.state import (
    CurriculumState,
    get_next_stage,
)
from olympiad_data.curriculum.metrics import (
    StageMetrics,
    GROK_LOSS_THRESHOLD,
    GROK_WINDOW_SIZE,
    EVAL_WINDOW_SIZE,
    EVAL_AIME_THRESHOLD,
    EVAL_LOSS_THRESHOLD,
)

# train_olympiad.py aliases CurriculumState as TrainingCurriculumState; keep
# both names available so tests read naturally.
TrainingCurriculumState = CurriculumState


def test_curriculum_state_roundtrip_preserves_all_rolling_windows():
    original = CurriculumState(current_stage="2.1", max_stage=3)
    original.record_result("2.1", True)
    original.record_result("2.1", False)
    original.record_loss("2.1", 0.25)
    original.record_eval("2.1", 0.75, 0.5)
    original.increment_step()
    original.graduations.append(("1", 0))

    restored = CurriculumState(current_stage=1, max_stage=3)
    restored.load_state_dict(original.state_dict())

    metrics = restored.stage_metrics["2.1"]
    assert restored.current_stage == "2.1"
    assert restored.total_steps == 1
    assert restored.graduations == [("1", 0)]
    assert list(metrics.window) == [True, False]
    assert list(metrics.loss_window) == [0.25]
    assert list(metrics.eval_aime_window) == [0.75]
    assert list(metrics.eval_loss_window) == [0.5]
    assert metrics._total_recorded == 2
    assert metrics._total_correct == 1


def test_curriculum_state_resume_allows_forward_stage_extension():
    original = CurriculumState(current_stage="2.1", max_stage=3)
    original.record_loss("2.1", 0.25)

    extended = CurriculumState(current_stage=1, max_stage=5)
    extended.load_state_dict(original.state_dict())

    assert extended.max_stage == 5
    assert extended.current_stage == "2.1"
    assert list(extended.stage_metrics["2.1"].loss_window) == [0.25]
    assert 4 in extended.stage_metrics
    assert 5 in extended.stage_metrics
    assert extended.stage_metrics[4].loss_sample_count == 0
    assert extended.stage_metrics[5].loss_sample_count == 0


def test_curriculum_state_resume_rejects_schedule_truncation():
    original = CurriculumState(current_stage="2.1", max_stage=5)
    truncated = CurriculumState(current_stage=1, max_stage=3)

    with pytest.raises(ValueError, match="curriculum was truncated across resume"):
        truncated.load_state_dict(original.state_dict())


# ===========================================================================
# Helpers / fixtures
# ===========================================================================


def _make_state(start_stage=1) -> TrainingCurriculumState:
    """Return a freshly initialised CurriculumState at the given stage."""
    state = TrainingCurriculumState(current_stage=start_stage)
    return state


def _fill_perfect_evals(
    state: TrainingCurriculumState,
    stage,
    n: int = EVAL_WINDOW_SIZE,
    eval_loss: float = 0.01,
) -> None:
    """Record `n` perfect AIME evals (accuracy=1.0) for `stage`."""
    for _ in range(n):
        state.record_eval(stage, aime_accuracy=1.0, eval_loss=eval_loss)


def _fill_imperfect_evals(
    state: TrainingCurriculumState,
    stage,
    n: int = EVAL_WINDOW_SIZE,
    aime_accuracy: float = 0.8,
    eval_loss: float = 0.01,
) -> None:
    """Record `n` imperfect AIME evals for `stage`."""
    for _ in range(n):
        state.record_eval(stage, aime_accuracy=aime_accuracy, eval_loss=eval_loss)


# ===========================================================================
# Fixtures
# ===========================================================================


@pytest.fixture
def fresh_state() -> TrainingCurriculumState:
    """
    A CurriculumState starting at stage 1 with no recorded data.

    Function-scoped (default) so each test starts from a clean slate.
    """
    return _make_state(start_stage=1)


@pytest.fixture
def substage_state() -> TrainingCurriculumState:
    """
    A CurriculumState starting at substage '2.1' with no recorded data.

    Used to test sub-stage graduation paths.
    """
    return _make_state(start_stage="2.1")


# ===========================================================================
# Tests: loss recording
# ===========================================================================


class TestCurriculumStateLossRecording:
    """Verify that record_loss() stores data in the correct stage's window."""

    def test_record_loss_increases_sample_count(self, fresh_state):
        """Each record_loss call must add a sample to the loss window."""
        metrics_before = fresh_state.stage_metrics[1].loss_sample_count
        fresh_state.record_loss(1, 0.5)
        assert fresh_state.stage_metrics[1].loss_sample_count == metrics_before + 1

    def test_record_loss_updates_average(self, fresh_state):
        """The average_loss property must reflect recorded values."""
        for _ in range(GROK_WINDOW_SIZE):
            fresh_state.record_loss(1, 0.002)
        avg = fresh_state.stage_metrics[1].average_loss
        assert avg == pytest.approx(0.002, rel=1e-4)

    def test_record_loss_window_caps_at_grok_window_size(self, fresh_state):
        """Loss window must not grow beyond GROK_WINDOW_SIZE."""
        for _ in range(GROK_WINDOW_SIZE + 50):
            fresh_state.record_loss(1, 0.001)
        assert fresh_state.stage_metrics[1].loss_sample_count == GROK_WINDOW_SIZE

    def test_record_loss_auto_creates_metrics_for_unknown_stage(self, fresh_state):
        """record_loss with an unknown stage key must create metrics on the fly."""
        assert "99" not in fresh_state.stage_metrics
        fresh_state.record_loss("99", 0.1)
        assert "99" in fresh_state.stage_metrics
        assert fresh_state.stage_metrics["99"].loss_sample_count == 1

    def test_meets_grok_threshold_false_insufficient_samples(self, fresh_state):
        """Grok threshold must not be met with fewer than GROK_WINDOW_SIZE samples."""
        for _ in range(GROK_WINDOW_SIZE - 1):
            fresh_state.record_loss(1, 0.001)
        assert not fresh_state.stage_metrics[1].meets_grok_threshold()

    def test_meets_grok_threshold_true_when_low_loss(self, fresh_state):
        """Grok threshold is met once window is full and average loss is low enough."""
        for _ in range(GROK_WINDOW_SIZE):
            fresh_state.record_loss(1, GROK_LOSS_THRESHOLD - 0.001)
        assert fresh_state.stage_metrics[1].meets_grok_threshold()

    def test_meets_grok_threshold_false_when_loss_too_high(self, fresh_state):
        """Grok threshold is not met when average loss exceeds GROK_LOSS_THRESHOLD."""
        for _ in range(GROK_WINDOW_SIZE):
            fresh_state.record_loss(1, GROK_LOSS_THRESHOLD + 0.01)
        assert not fresh_state.stage_metrics[1].meets_grok_threshold()


# ===========================================================================
# Tests: eval recording
# ===========================================================================


class TestCurriculumStateEvalRecording:
    """Verify that record_eval() stores data in the correct stage's window."""

    def test_record_eval_increments_eval_count(self, fresh_state):
        """Each record_eval call must increment eval_count."""
        fresh_state.record_eval(1, aime_accuracy=1.0, eval_loss=0.05)
        assert fresh_state.stage_metrics[1].eval_count == 1

    def test_record_eval_stores_aime_accuracy(self, fresh_state):
        """AIME accuracy must be retrievable from the eval window."""
        fresh_state.record_eval(1, aime_accuracy=0.75, eval_loss=0.05)
        window = fresh_state.stage_metrics[1].eval_aime_window
        assert 0.75 in window

    def test_record_eval_stores_loss(self, fresh_state):
        """Eval loss must be retrievable via last_eval_loss."""
        fresh_state.record_eval(1, aime_accuracy=1.0, eval_loss=0.042)
        assert fresh_state.stage_metrics[1].last_eval_loss == pytest.approx(0.042)

    def test_record_eval_window_caps_at_eval_window_size(self, fresh_state):
        """Eval window must not grow beyond EVAL_WINDOW_SIZE."""
        for i in range(EVAL_WINDOW_SIZE + 5):
            fresh_state.record_eval(1, aime_accuracy=1.0, eval_loss=0.01)
        assert fresh_state.stage_metrics[1].eval_count == EVAL_WINDOW_SIZE

    def test_all_evals_perfect_false_before_window_full(self, fresh_state):
        """all_evals_perfect must be False until the full window is filled."""
        for _ in range(EVAL_WINDOW_SIZE - 1):
            fresh_state.record_eval(1, aime_accuracy=1.0, eval_loss=0.01)
        assert not fresh_state.stage_metrics[1].all_evals_perfect

    def test_all_evals_perfect_true_when_window_full_and_perfect(self, fresh_state):
        """all_evals_perfect must be True when window is full and all evals are 1.0."""
        _fill_perfect_evals(fresh_state, stage=1)
        assert fresh_state.stage_metrics[1].all_evals_perfect

    def test_all_evals_perfect_false_when_any_imperfect(self, fresh_state):
        """all_evals_perfect is False if any eval in the window is below 1.0."""
        for i in range(EVAL_WINDOW_SIZE):
            accuracy = 0.9 if i == 0 else 1.0
            fresh_state.record_eval(1, aime_accuracy=accuracy, eval_loss=0.01)
        assert not fresh_state.stage_metrics[1].all_evals_perfect


# ===========================================================================
# Tests: can_graduate
# ===========================================================================


class TestCanGraduate:
    """
    Tests for CurriculumState.can_graduate().

    Graduation requires (from state.py ~440-506):
    1. Not at max stage.
    2. Last EVAL_WINDOW_SIZE evals all have AIME accuracy of 1.0.
    3. Most recent eval loss < EVAL_LOSS_THRESHOLD.
    4. No past stage has regressed below regression_threshold.
    """

    def test_cannot_graduate_with_no_evals(self, fresh_state):
        """With zero evals recorded, can_graduate must return False."""
        can_grad, reason = fresh_state.can_graduate()
        assert can_grad is False
        assert "evals" in reason.lower() or "eval" in reason.lower()

    def test_cannot_graduate_insufficient_evals(self, fresh_state):
        """With fewer than EVAL_WINDOW_SIZE perfect evals, can_graduate is False."""
        for _ in range(EVAL_WINDOW_SIZE - 1):
            fresh_state.record_eval(1, aime_accuracy=1.0, eval_loss=0.01)
        can_grad, reason = fresh_state.can_graduate()
        assert can_grad is False

    def test_cannot_graduate_imperfect_evals(self, fresh_state):
        """With EVAL_WINDOW_SIZE evals but some imperfect, can_graduate is False."""
        _fill_imperfect_evals(fresh_state, stage=1, aime_accuracy=0.9)
        can_grad, reason = fresh_state.can_graduate()
        assert can_grad is False
        assert "aime" in reason.lower() or "accuracy" in reason.lower() or "eval" in reason.lower()

    def test_cannot_graduate_high_eval_loss(self, fresh_state):
        """With perfect AIME accuracy but eval loss >= EVAL_LOSS_THRESHOLD, can_graduate is False."""
        _fill_perfect_evals(fresh_state, stage=1, eval_loss=EVAL_LOSS_THRESHOLD + 0.01)
        can_grad, reason = fresh_state.can_graduate()
        assert can_grad is False
        assert "loss" in reason.lower()

    def test_can_graduate_returns_true_on_criteria_met(self, fresh_state):
        """With EVAL_WINDOW_SIZE perfect evals and low loss, can_graduate returns True."""
        _fill_perfect_evals(fresh_state, stage=1, eval_loss=EVAL_LOSS_THRESHOLD - 0.01)
        can_grad, reason = fresh_state.can_graduate()
        assert can_grad is True
        assert "ready" in reason.lower() or "graduate" in reason.lower()

    def test_cannot_graduate_at_max_stage(self):
        """At max stage, can_graduate must always return False."""
        from olympiad_data.curriculum.stages import MAX_STAGE

        state = _make_state(start_stage=MAX_STAGE)
        _fill_perfect_evals(state, stage=MAX_STAGE, eval_loss=0.01)
        can_grad, reason = state.can_graduate()
        assert can_grad is False
        assert "maximum" in reason.lower() or "max" in reason.lower()

    def test_cannot_graduate_with_regression(self, substage_state):
        """
        If a past stage has regressed below regression_threshold, can_graduate is False.

        Start at "2.2" (so "2.1" is a past stage), fill "2.1" with incorrect results
        to create a regression, then try to graduate "2.2".
        """
        state = _make_state(start_stage="2.2")
        # Fill 2.1 (past stage) with incorrect answers to trigger regression
        for _ in range(1000):
            state.record_result("2.1", correct=False)
        # Fill current stage with perfect evals
        _fill_perfect_evals(state, stage="2.2", eval_loss=0.01)
        can_grad, reason = state.can_graduate()
        assert can_grad is False
        assert "regressed" in reason.lower() or "regression" in reason.lower()


# ===========================================================================
# Tests: graduate() — stage advancement
# ===========================================================================


class TestGraduationAdvancesStage:
    """Verify that graduate() moves current_stage to the correct next stage."""

    def test_graduation_advances_stage_integer(self, fresh_state):
        """
        Graduating from integer stage 1 must move current_stage to the next
        value in the progression. Per get_next_stage() in state.py, integer
        stages increment by 1.
        """
        _fill_perfect_evals(fresh_state, stage=1, eval_loss=0.01)
        old = fresh_state.current_stage
        fresh_state.graduate()
        assert fresh_state.current_stage != old

    def test_graduation_records_graduation_history(self, fresh_state):
        """graduate() must append (old_stage, step) to state.graduations."""
        _fill_perfect_evals(fresh_state, stage=1, eval_loss=0.01)
        fresh_state.graduate()
        assert len(fresh_state.graduations) == 1
        old_stage, _step = fresh_state.graduations[0]
        assert old_stage == 1

    def test_graduation_raises_if_criteria_not_met(self, fresh_state):
        """graduate(force=False) must raise RuntimeError when criteria are not met."""
        with pytest.raises(RuntimeError, match="Cannot graduate"):
            fresh_state.graduate(force=False)

    def test_graduation_force_skips_check(self, fresh_state):
        """graduate(force=True) must advance stage even with no evals recorded."""
        old = fresh_state.current_stage
        fresh_state.graduate(force=True)
        assert fresh_state.current_stage != old

    def test_graduation_substage_advances_correctly(self, substage_state):
        """
        Graduating from substage '2.1' must advance to '2.2' (next substage),
        not to integer 3.
        """
        assert substage_state.current_stage == "2.1"
        _fill_perfect_evals(substage_state, stage="2.1", eval_loss=0.01)
        substage_state.graduate()
        assert substage_state.current_stage == "2.2"

    def test_multiple_graduations_advance_in_order(self):
        """
        Multiple consecutive graduations must follow strict stage ordering.

        Expected first few substages: 2.1 -> 2.2 -> 2.3 -> ...
        """
        state = _make_state(start_stage="2.1")
        progression = ["2.1"]

        for _ in range(3):
            stage = state.current_stage
            _fill_perfect_evals(state, stage=stage, eval_loss=0.01)
            state.graduate()
            progression.append(state.current_stage)

        # Verify strict ordering
        from .test_stages import _stage_to_numeric

        numerics = [_stage_to_numeric(s) for s in progression]
        assert numerics == sorted(numerics), (
            f"Graduation progression is not monotonically increasing: {progression}"
        )


# ===========================================================================
# Tests: get_next_stage ordering contract
# ===========================================================================


class TestStageOrderingInGraduation:
    """
    Verify the stage ordering used by get_next_stage() matches training
    expectations. These tests document the expected curriculum progression.
    """

    def test_integer_stage_increments_by_one(self):
        """Integer stage 1 -> 2, 3 -> 4, etc."""
        assert get_next_stage(1) == 2
        assert get_next_stage(3) == 4

    def test_substage_21_goes_to_22(self):
        """'2.1' must advance to '2.2'."""
        assert get_next_stage("2.1") == "2.2"

    def test_substage_22_goes_to_23(self):
        """'2.2' must advance to '2.3'."""
        assert get_next_stage("2.2") == "2.3"

    def test_substage_progression_is_monotone(self):
        """
        A chain of get_next_stage() calls from '2.1' must produce a strictly
        increasing sequence of numeric values.
        """
        from .test_stages import _stage_to_numeric
        from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS

        stage = "2.1"
        visited = [stage]
        for _ in range(5):
            try:
                stage = get_next_stage(stage)
                visited.append(stage)
            except ValueError:
                break  # Reached integer boundary — fine

        numerics = [_stage_to_numeric(s) for s in visited]
        assert numerics == sorted(numerics), (
            f"Stage progression is not monotone: {visited}"
        )

    def test_last_substage_of_parent_advances_to_next_integer(self):
        """
        The final substage of a parent must advance to the next integer stage.
        We verify this by checking that the next stage of the last '2.x' is an int.
        """
        from olympiad_data.curriculum.stages import get_substages

        substages_2 = [s for s in get_substages(2) if not s.startswith("overfit-")]
        assert substages_2, "Stage 2 has no substages — check get_substages()"
        last_substage = substages_2[-1]
        next_s = get_next_stage(last_substage)
        assert isinstance(next_s, int), (
            f"Expected integer stage after last substage '{last_substage}', got '{next_s}'"
        )
        assert next_s == 3

    def test_check_and_graduate_convenience_method(self):
        """
        check_and_graduate() returns (True, message) when criteria are met and
        advances the stage.
        """
        state = _make_state(start_stage=1)
        _fill_perfect_evals(state, stage=1, eval_loss=0.01)
        graduated, msg = state.check_and_graduate()
        assert graduated is True
        assert "graduated" in msg.lower() or "stage" in msg.lower()
        assert state.current_stage != 1
