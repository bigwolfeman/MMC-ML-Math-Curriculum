"""A rollback must not arm a timeout on every stage ahead of the target.

THE 2026-07-26 RUN KILL
-----------------------
`scripts/rollback_curriculum_stage.py` rewound a run to 32.8 at global step
5,261,669. For every stage at/after the target it zeroed the progress fields --
and then wrote::

    tracker["start_step"] = step        # 5_261_669

`steps_in_stage` is DERIVED, not stored: `record_step()` recomputes it as
`step - start_step` on the stage's very next step (completion.py:185). So
zeroing it accomplished nothing, while the sticky `start_step` made all 384
not-yet-reached stages believe they had begun at the rollback step.

The run then trained forward for 140k steps. One step after graduating INTO
`bundle.35.discrete_structures.warmup` it died with::

    Timeout: 140733 steps in stage (limit: 100000)

37 bundle warmup stages -- every armed timeout in bands 33 through 70 -- were
primed the same way. `bundle.35` was merely the first one reached after the
100k budget had elapsed in stages that were not it.

WHY THIS IS THE INTERESTING KIND OF BUG
---------------------------------------
The reset *looked* complete. Six progress fields were explicitly zeroed and the
docstring enumerated them. The one field that actually governs the timeout was
set to a wrong non-None value one line later. A reviewer reading the diff sees a
thorough reset; the only way to catch it is to drive a real tracker forward
afterwards and watch what it reports. That is what these tests do -- they assert
on `check()`'s verdict at a realistic future step, not on the dict's contents.

`None` is the sentinel for "not yet entered" (completion.py:151); `record_step`
stamps it on the stage's first real step.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
import torch
import yaml

from olympiad_data.runs.completion import CompletionTracker

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = PROJECT_ROOT / "scripts" / "rollback_curriculum_stage.py"
CURRICULUM = (
    PROJECT_ROOT / "configs" / "curriculum" / "stage1_joint_then_full_warmup_all.yaml"
)

# The real numbers from the run that died, so the test fails the way it failed.
ROLLBACK_STEP = 5_261_669
TIMEOUT_STEPS = 100_000
# Steps the run legitimately spent in the stages BETWEEN the rollback target and
# the stage under test. Comfortably past the timeout budget, as it was live.
STEPS_LATER = 140_733


def _schedule() -> list[str]:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))
    from olympiad_data.curriculum.schedule_compose import compose_schedule_fragments

    curriculum = yaml.safe_load(CURRICULUM.read_text())
    schedule = compose_schedule_fragments(
        curriculum["schedule_fragments"],
        config_root=CURRICULUM.parent.parent,
        stage1_id=curriculum["stage1"]["stage_id"],
        prestage_warmup=curriculum.get("prestage_warmup"),
        expand_bundles=bool(curriculum.get("expand_bundles", False)),
    )
    return [str(stage["stage_id"]) for stage in schedule]


def _armed_tracker_state() -> dict:
    """A bundle-warmup tracker as it looks mid-run: entered, satisfied, armed."""
    tracker = CompletionTracker(
        mode="aime_accuracy", target=3, timeout_steps=TIMEOUT_STEPS
    )
    tracker.record_step(ROLLBACK_STEP - 500_000)
    tracker.record_step(ROLLBACK_STEP - 400_000)
    tracker.consecutive_perfect = 3  # already graduated once, pre-rollback
    return tracker.to_dict()


@pytest.fixture(scope="module")
def rolled_back(tmp_path_factory) -> tuple[dict, list[str], str]:
    """Run the REAL script on a synthetic checkpoint; return its output."""
    if not CURRICULUM.exists():  # pragma: no cover - config is checked in
        pytest.skip(f"{CURRICULUM} missing")

    order = _schedule()
    target = next(s for s in order if s.startswith("bundle.33."))

    ckpt = {
        "global_step": ROLLBACK_STEP,
        "curriculum_state": {
            "current_stage": order[-1],
            "graduations": [(s, 1) for s in order[:-1]],
            "stage_metrics": {},
        },
        "sampler_state": {"current_stage": order[-1], "shard_manager": {"stages": ()}},
        "completion_trackers": {s: _armed_tracker_state() for s in order},
    }

    tmp = tmp_path_factory.mktemp("rollback")
    src, out = tmp / "in.pt", tmp / "out.pt"
    torch.save(ckpt, src)

    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--checkpoint", str(src),
         "--to-stage", target, "--curriculum", str(CURRICULUM),
         "--out", str(out), "--apply"],
        capture_output=True, text=True, cwd=PROJECT_ROOT,
    )
    assert proc.returncode == 0, (
        f"rollback script exited {proc.returncode}; a 'no timeout' verdict below "
        f"would be vacuous.\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
    )
    assert out.exists(), "script reported success but wrote no checkpoint"

    result = torch.load(out, map_location="cpu", weights_only=False)
    cut = order.index(target)
    return result, order[cut:], target


def test_stage_entered_long_after_a_rollback_does_not_instantly_time_out(rolled_back):
    """The exact failure: enter the stage 140,733 steps after the rollback."""
    result, from_here, _ = rolled_back
    # A stage deep in the rolled-back window, reached only after a long walk.
    stage = next(s for s in from_here if s.startswith("bundle.35."))

    live = CompletionTracker(
        mode="aime_accuracy", target=3, timeout_steps=TIMEOUT_STEPS
    )
    live.load_progress_state_dict(result["completion_trackers"][stage])

    # The run walks forward through OTHER stages, then finally enters this one.
    entry = ROLLBACK_STEP + STEPS_LATER
    live.record_step(entry)
    verdict = live.check()

    assert not verdict.timed_out, (
        f"{stage} timed out on its FIRST step after a rollback: {verdict.reason}. "
        f"start_step={live.start_step} -- it must be None after a rollback so "
        f"record_step() stamps it on entry, not the rollback step."
    )
    assert live.steps_in_stage == 0, (
        f"expected 0 steps in stage on entry, got {live.steps_in_stage}"
    )


def test_every_armed_timeout_ahead_of_the_target_is_disarmed(rolled_back):
    """Not just the one stage that happened to die -- all 37 of them."""
    result, from_here, target = rolled_back
    trackers = result["completion_trackers"]

    armed = [s for s in from_here if trackers[s].get("timeout_steps") is not None]
    assert armed, "fixture built no armed trackers; this test would be vacuous"

    still_primed = [s for s in armed if trackers[s].get("start_step") is not None]
    assert not still_primed, (
        f"{len(still_primed)}/{len(armed)} stages at/after {target} kept a "
        f"non-None start_step, so each will time out the moment the run reaches "
        f"it: {still_primed[:6]}"
    )


def test_rollback_preserves_policy_while_clearing_progress(rolled_back):
    """The reset must not eat mode/target/timeout -- only progress."""
    result, from_here, _ = rolled_back
    stage = next(s for s in from_here if s.startswith("bundle.35."))
    tracker = result["completion_trackers"][stage]

    assert tracker["mode"] == "aime_accuracy"
    assert tracker["target"] == 3
    assert tracker["timeout_steps"] == TIMEOUT_STEPS, (
        "timeout policy was dropped; the stage would then never time out at all, "
        "which trades a crash for a silent infinite stage"
    )
    assert tracker["consecutive_perfect"] == 0, (
        "pre-rollback graduation credit survived; the stage would re-graduate "
        "immediately without a fresh eval"
    )


def test_stages_before_the_target_keep_their_progress(rolled_back):
    """A rollback rewinds forward stages only. Earlier ones are already done."""
    result, from_here, _ = rolled_back
    order = _schedule()
    before = [s for s in order if s not in set(from_here)]
    assert before, "fixture rolled back to the first stage; this test is vacuous"

    trackers = result["completion_trackers"]
    kept = [s for s in before if trackers[s].get("start_step") is not None]
    assert len(kept) == len(before), (
        f"{len(before) - len(kept)} stages BEFORE the target had their "
        f"start_step cleared; the rollback overreached"
    )
