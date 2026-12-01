"""The repair-re-run transform: a restricted schedule that IS its own exclusion list.

After a generator repair, the model must step through the stages whose data
actually moved and reach the rest through lookback. Three things have to line up
and each fails silently on its own:

1. the composed schedule must be exactly the restriction (a typo in the list
   just trains less, with no error);
2. every scheduled stage must be excluded from lookback (otherwise the review
   bucket keeps feeding the model the stage it is being retrained on);
3. lookback must run FORWARD (default review reaches only stages numerically
   behind the current one, so retraining 24.3.3 would drop 80.1 out of the mix
   -- the repair buys a fix in one band and pays for it in forgetting in
   another).

(2) is derived from (1) by construction rather than written down twice; this
file asserts the derivation, not the copy.

EVERY repair-rerun curriculum is covered, by glob rather than by name. A repair
pass produces a new dated config, and the failure that motivated the 08-02 one
was a list that answered a narrower question than the run needed -- exactly the
kind of mistake that ships when a new config is written and the tests keep
pinning the old one. A file that matches the pattern is tested or it does not
compose.
"""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.curriculum.schedule_compose import (
    RestrictionError,
    compose_schedule_fragments,
    real_sample_stages,
)
from olympiad_data.training.hydra_runtime import resolve_restrict_to

CONFIG_ROOT = Path(__file__).resolve().parents[2] / "configs"
BASELINE = CONFIG_ROOT / "curriculum/stage1_joint_then_full_warmup_all.yaml"
REPAIRS = sorted((CONFIG_ROOT / "curriculum").glob("stage1_repair_rerun_*.yaml"))
# The newest one is what a launch actually uses; the older ones stay covered so
# a supersede leaves a working config behind rather than a rotting one.
REPAIR = REPAIRS[-1]


def _ids(paths):
    return [path.stem.replace("stage1_repair_rerun_", "") for path in paths]


def test_there_is_at_least_one_repair_curriculum_to_cover():
    """Guards the glob: a rename would otherwise turn this file into a no-op."""
    assert REPAIRS, "no stage1_repair_rerun_*.yaml matched; the glob has rotted"


def _curriculum(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _compose(curriculum: dict, **kwargs):
    return compose_schedule_fragments(
        curriculum["schedule_fragments"],
        config_root=CONFIG_ROOT,
        stage1_id=curriculum["stage1"]["stage_id"],
        prestage_warmup=curriculum.get("prestage_warmup"),
        expand_bundles=bool(curriculum.get("expand_bundles", False)),
        **kwargs,
    )


@pytest.fixture(scope="module", params=REPAIRS, ids=_ids(REPAIRS))
def repair_config(request):
    return request.param


@pytest.fixture(scope="module")
def restriction(repair_config):
    stages, exclude = resolve_restrict_to(
        _curriculum(repair_config), config_root=CONFIG_ROOT
    )
    assert stages, f"{repair_config.name} has no restriction"
    return stages, exclude


@pytest.fixture(scope="module")
def repair_schedule(repair_config, restriction):
    stages, exclude = restriction
    return _compose(
        _curriculum(repair_config),
        restrict_to=stages,
        restrict_excludes_from_lookback=exclude,
    )


def test_the_composed_schedule_is_exactly_the_restriction(restriction, repair_schedule):
    stages, _ = restriction
    assert set(real_sample_stages(repair_schedule)) == set(stages)
    assert len(real_sample_stages(repair_schedule)) == len(set(stages)), "duplicates"


def test_every_scheduled_stage_is_excluded_from_lookback(restriction, repair_schedule):
    """The exclusion set is DERIVED from the schedule, so it cannot drift."""
    stages, _ = restriction
    flagged = {
        str(stage["stage_id"])
        for stage in repair_schedule
        if stage.get("exclude_from_lookback")
    }
    assert flagged == set(stages), (
        "a stage is being retrained AND fed by the review bucket (or excluded "
        f"but not scheduled): symmetric difference {sorted(flagged ^ set(stages))[:10]}"
    )


def test_warmups_only_mix_restricted_members(repair_schedule):
    """A parent's warmup must not re-introduce the stages the restriction dropped."""
    kept = set(real_sample_stages(repair_schedule))
    for stage in repair_schedule:
        stage_id = str(stage["stage_id"])
        if not stage_id.endswith(".warmup"):
            continue
        members = {str(value) for value in stage["sample_stages"]}
        assert members <= kept, (
            f"{stage_id} previews {sorted(members - kept)}, which the "
            f"restriction excluded from the schedule"
        )
        assert members, f"{stage_id} previews nothing"


def test_stage1_membership_follows_the_restriction(restriction, repair_schedule):
    """Stage 1's mixture is built from the duplicate guard, so it must filter too."""
    stages, _ = restriction
    assert set(repair_schedule[0]["sample_stages"]) == set(stages)


def test_the_baseline_schedule_is_untouched_by_the_new_parameter():
    """Every other curriculum must compose exactly as before."""
    schedule = _compose(_curriculum(BASELINE))
    assert not any(stage.get("exclude_from_lookback") for stage in schedule)
    assert len(real_sample_stages(schedule)) > len(
        real_sample_stages(
            _compose(
                _curriculum(REPAIR),
                restrict_to=resolve_restrict_to(
                    _curriculum(REPAIR), config_root=CONFIG_ROOT
                )[0],
            )
        )
    )


def test_an_unreachable_stage_id_is_rejected_not_silently_dropped():
    """The dangerous failure: the schedule composes and covers less than asked.

    `3.13` is real, registered, and DEPRECATED, so no fragment emits it -- the
    exact shape of mistake a hand-edited list makes.
    """
    with pytest.raises(RestrictionError, match="never emits"):
        _compose(_curriculum(REPAIR), restrict_to=["2.1", "3.13", "not.a.stage"])


def test_an_empty_restriction_is_rejected():
    with pytest.raises(RestrictionError, match="empty"):
        _compose(_curriculum(REPAIR), restrict_to=[])


def test_the_checked_in_stage_list_is_composable(repair_config):
    """The committed list must never contain an id the schedule cannot emit."""
    stages, _ = resolve_restrict_to(_curriculum(repair_config), config_root=CONFIG_ROOT)
    _compose(_curriculum(repair_config), restrict_to=stages)  # raises if unreachable


def test_the_repair_curriculum_turns_forward_lookback_on(repair_config):
    """Without this the whole config is pointless: review stays backward-only."""
    curriculum = _curriculum(repair_config)
    assert curriculum["post_stage1"]["lookback_all_stages"] is True
    # And the baseline must NOT have it: this is an opt-in for repair passes,
    # not a new global default.
    assert _curriculum(BASELINE)["post_stage1"].get("lookback_all_stages", False) is False


def test_the_eval_window_matches_the_graduation_target(repair_config):
    """`curriculum/eval_progress` is divided by this; 6 vs a target of 3 reads 50%."""
    curriculum = _curriculum(repair_config)
    train = yaml.safe_load(
        (CONFIG_ROOT / "train/morph_seed_512_math_v2.yaml").read_text(encoding="utf-8")
    )
    assert curriculum["post_stage1"]["eval_window"] == int(
        train["run"]["default_completion"]["consecutive_perfect_evals"]
    )


def test_the_08_02_list_covers_every_substage_through_32_4():
    """The defect the 08-02 pass exists to fix, pinned so a regeneration can't undo it.

    `repair_stages_2026_08_01.txt` was built purely from a change detector over
    `746908a^..8320164`. That answers "what did the last repair pass move", which
    is the right question ONLY where the run re-consumed the range afterwards.
    It did, from 32.5 up (`final_step_5261669.rollback_32_5.pt`, 07-25 21:12).
    Below 32.5 it did not, and the code state that produced those stages is not
    recoverable -- the oldest surviving checkpoint is step_3700000 (07-20) while
    bands 2-11 graduated before it. The 08-01 list consequently contained no
    band 8-11, 13, 15, 17-21 or 25-31 stage at all, and five of those bands hold
    45 stages that provably changed after the newest date they could have been
    consumed.

    So this list is NOT a change list below 32.5; it is the whole range. Rebuild
    it with a detector alone and this test fails, which is the point -- the
    omission is otherwise invisible, since a short list composes perfectly well
    and simply trains less.

    Deliberately keyed to the 08-02 config by name. A later repair pass starts
    from a different consumption boundary and must state its own, rather than
    inherit this one by matching a glob.
    """
    config = CONFIG_ROOT / "curriculum/stage1_repair_rerun_2026_08_02.yaml"
    assert config.exists(), f"{config.name} is gone; delete this test or restate it"
    baseline = _compose(_curriculum(BASELINE))
    ids = [str(stage["stage_id"]) for stage in baseline]
    through = {
        stage
        for stage in ids[: ids.index("32.5")]
        if not stage.endswith(".warmup") and not stage.startswith("bundle.")
    }
    assert len(through) > 500, "the baseline schedule shrank; the boundary needs re-deriving"
    listed, _ = resolve_restrict_to(_curriculum(config), config_root=CONFIG_ROOT)
    missing = sorted(through - set(listed))
    assert not missing, (
        f"{len(missing)} substages at or before 32.4 are absent from the repair "
        f"list, so they keep the pre-repair data they were trained on: {missing[:12]}"
    )
