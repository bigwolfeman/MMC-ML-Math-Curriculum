"""A start stage must never silently fail to move a resume.

On 2026-07-25 a run was asked to backtrack from 37.5 to 32.8. It resumed at 37.5
and said nothing: by the time the redirect is consulted the checkpoint's
``curriculum_state`` has already been restored, and the redirect only fires when
the checkpoint's stage is ABSENT from the runtime schedule. 37.5 was present, so
the request was discarded.

Silently doing nothing is the worst available behaviour -- the operator believes
the curriculum moved and reads the next few hours of metrics under that belief.
Moving the stage there would not have worked either: every completion tracker in
[32.8, 37.5] was still at ``consecutive_perfect == target``, and the graduation
check is a pure state comparison needing no fresh eval, so the run would have
graduated one stage per step straight back to 37.5. Rewinding the trackers too
is `scripts/rollback_curriculum_stage.py`.

The decision was extracted from the ~4000-line training entry point precisely so
it could be tested here.
"""
from __future__ import annotations

import pytest

from train_olympiad import resolve_resume_stage_redirect

SCHEDULE = frozenset({"32.7", "32.8", "32.9", "37.4", "37.5"})


def test_no_redirect_requested_leaves_the_checkpoint_alone():
    assert resolve_resume_stage_redirect(None, "37.5", SCHEDULE) is None


def test_redirect_matching_the_checkpoint_is_a_no_op():
    assert resolve_resume_stage_redirect("37.5", "37.5", SCHEDULE) is None


def test_restructured_away_stage_is_redirected():
    """The case the redirect exists for: a bundle split into substages.

    The checkpoint's stage has no runtime home, the requested one does, and the
    learned weights are worth keeping.
    """
    assert resolve_resume_stage_redirect(
        "32.8", "bundle.32.linear_algebra_computation", SCHEDULE
    ) == "32.8"


def test_backtrack_request_is_refused_not_ignored():
    """The 2026-07-25 case. Both stages are in the schedule; this is a rewind."""
    with pytest.raises(ValueError) as excinfo:
        resolve_resume_stage_redirect("32.8", "37.5", SCHEDULE)
    message = str(excinfo.value)
    assert "32.8" in message and "37.5" in message
    # The error has to be actionable, not just a refusal.
    assert "rollback_curriculum_stage.py" in message, message


def test_neither_stage_in_schedule_defers_to_the_orphan_guard():
    """Not this function's call: the orphaned-tracker guard reports it better."""
    assert resolve_resume_stage_redirect("9.9", "8.8", SCHEDULE) is None
