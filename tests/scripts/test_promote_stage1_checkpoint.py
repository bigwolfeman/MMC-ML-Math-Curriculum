from __future__ import annotations

import copy

import pytest

from scripts.promote_stage1_checkpoint import STAGE1_ID, promote_state


def _state():
    return {
        "global_step": 2450,
        "curriculum_state": {"current_stage": STAGE1_ID, "graduations": []},
        "sampler_state": {"current_stage": STAGE1_ID},
        "token_budget_state": {"stage1_nonpad_tokens": 60_211_200},
        "completion_trackers": {
            STAGE1_ID: {
                "mode": "token_budget",
                "nonpad_tokens": 60_211_200,
                "manually_completed": False,
            }
        },
        "generator_state_dict": {"weight": "preserved"},
    }


def test_promotion_changes_only_tracker_and_adds_audit_record():
    original = _state()
    promoted = promote_state(
        copy.deepcopy(original),
        source="source.pt",
        source_sha256="abc123",
        reason="audited truncation",
    )
    assert promoted["generator_state_dict"] == original["generator_state_dict"]
    assert promoted["curriculum_state"] == original["curriculum_state"]
    assert promoted["sampler_state"] == original["sampler_state"]
    tracker = promoted["completion_trackers"][STAGE1_ID]
    assert tracker["manually_completed"] is True
    assert tracker["manual_reason"] == "audited truncation"
    assert promoted["checkpoint_promotions"] == [
        {
            "kind": "complete_partial_stage1",
            "stage_id": STAGE1_ID,
            "global_step": 2450,
            "stage1_nonpad_tokens": 60_211_200,
            "source": "source.pt",
            "source_sha256": "abc123",
            "reason": "audited truncation",
        }
    ]


def test_promotion_rejects_counter_mismatch():
    state = _state()
    state["completion_trackers"][STAGE1_ID]["nonpad_tokens"] -= 1
    with pytest.raises(ValueError, match="token counters disagree"):
        promote_state(state, source="source.pt", source_sha256="abc", reason="x")
