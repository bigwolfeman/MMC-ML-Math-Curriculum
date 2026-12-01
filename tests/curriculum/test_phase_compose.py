"""The SmolLM2 phased schedules: ideal (A, B, C) and practical (B only).

Composer: src/olympiad_data/curriculum/phase_compose.py. The production tool
pool is not built yet, so every composition here reads a fixture pool written
to tmp_path (``_write_pool``): the composer reads only its file stems, row
seeds and split keys. A fixture row's split key is its seed in hex, so a row is
held out exactly when its seed is a multiple of the modulus (W-ADM split rule).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from hydra import compose, initialize_config_dir

from olympiad_data.curriculum.phase_compose import (
    band_of,
    compose_phases,
    old_schedule_stages,
    load_old_schedule,
    schedule_coverage,
    sibling_fragment_members,
)
from olympiad_data.curriculum.schedule_compose import real_sample_stages
from olympiad_data.curriculum.stages import SIBLING_STAGE_IDS
from olympiad_data.training.hydra_runtime import build_run_config, resolved_container

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "configs"
OLD = "curriculum/stage1_joint_then_full.yaml"
HOLDOUT = "runs/smollm2_dsl_holdout.yaml"


def _old_members() -> list[str]:
    """The old-schedule stages the SmolLM2 schedules train: the old schedule minus the retired stages (band 85,
    configs/runs/smollm2_retired_stages.yaml)."""
    from olympiad_data.curriculum.phase_compose import load_retired_stages

    retired = load_retired_stages("runs/smollm2_retired_stages.yaml", CONFIGS)
    return [m for m in real_sample_stages(old_schedule_stages(load_old_schedule(CONFIGS, OLD), CONFIGS))
            if m not in retired]


def _held() -> set[str]:
    """The DSL holdout of both SmolLM2 schedules (none ledger, maintainer 2026-11-06)."""
    return set(yaml.safe_load((CONFIGS / HOLDOUT).read_text())["stages"])


def _curriculum_doc(name: str) -> dict:
    return yaml.safe_load((CONFIGS / "curriculum" / f"{name}.yaml").read_text())


def _siblings(name: str = "smollm2_staged_ideal") -> list[str]:
    return [s for s, _ in sibling_fragment_members(_curriculum_doc(name)["sibling_fragments"], CONFIGS)]


def _write_pool(root: Path, seeds_by_stage: dict[str, list[int]]) -> Path:
    (root / "admitted").mkdir(parents=True)
    (root / "manifest.json").write_text(json.dumps({"fixture": True}))
    for stage, seeds in seeds_by_stage.items():
        rows = [json.dumps({"stage": stage, "seed": seed, "split_key": format(seed, "x")}) for seed in seeds]
        (root / "admitted" / f"{stage}.jsonl").write_text("\n".join(rows) + "\n")
    return root


@pytest.fixture(scope="module")
def pool(tmp_path_factory) -> tuple[Path, dict[str, list[int]]]:
    """Tool rows for the first two old stages of bands 2, 3, 16 and 24, for
    one sibling of band 24, and a band-3 stage whose only seeds are held out."""
    old = _old_members()
    seeds: dict[str, list[int]] = {}
    for band in (2, 3, 16, 24):
        for stage in [m for m in old if band_of(m) == band][:2]:
            seeds[stage] = list(range(1, 21))  # held out: 10, 20
    third_of_band_3 = [m for m in old if band_of(m) == 3][2]
    seeds[third_of_band_3] = [10, 20, 30]  # every row held out: no training rows
    sibling_24 = [s for s in _siblings() if band_of(s) == 24][0]
    seeds[sibling_24] = list(range(1, 21))
    return _write_pool(tmp_path_factory.mktemp("pool"), seeds), seeds


def _run(name: str, pool_dir: Path, *extra: str):
    with initialize_config_dir(version_base="1.3", config_dir=str(CONFIGS)):
        config = compose(
            config_name="train/morph_seed_512_math_v2",
            overrides=[
                f"curriculum={name}",
                f"curriculum.tool_pool.dir={pool_dir}",
                "runtime.output_dir=/tmp/olympiad-phase-compose-test",
                *extra,
            ],
        )
    return build_run_config(resolved_container(config), config_root=CONFIGS)


def _phase_b(run) -> list:
    return [stage for stage in run.stages if stage.phase == "B"]


# ---------------------------------------------------------------------------
# The two YAMLs compose, in phase order
# ---------------------------------------------------------------------------

def test_ideal_yaml_composes_a_then_b_then_c(pool):
    run = _run("smollm2_staged_ideal", pool[0])
    phases = [stage.phase for stage in run.stages]
    order = [p for i, p in enumerate(phases) if i == 0 or phases[i - 1] != p]
    assert order == ["A", "B", "C"]
    old = _old_members()
    trained = [m for m in old if m not in _held()]
    phase_a = [stage for stage in run.stages if stage.phase == "A"]
    # Phase A is the old schedule, per substage, in the old order, except the
    # R-11 digit-ladder bundles (their places: test_r11_dsl_bundles.py) and the
    # held-out stages (test_dsl_holdout.py).
    real_a = [m for stage in phase_a for m in (stage.sample_stages or [stage.stage_id])]
    assert sorted(real_a) == sorted(trained) and len(real_a) == len(set(real_a))
    singles = [stage.stage_id for stage in phase_a if not stage.sample_stages]
    assert singles == [m for m in old if m in set(singles)]
    # 1,025 stages before the holdout (R-11); the holdout's stage count is checked in test_dsl_holdout.py.
    assert len(real_a) == len(old) - len(set(old) & _held())
    assert all(stage.mix is None for stage in phase_a)
    for stage in phase_a:
        completion = run.get_stage_completion(stage.stage_id)
        assert (completion.mode, completion.loss_threshold, completion.on_timeout) == ("loss", 0.001, "advance")
        assert completion.timeout_steps == 20000 and completion.loss_window == 3
    (recovery,) = [stage for stage in run.stages if stage.phase == "C"]
    assert recovery.sample_stages == [m for m in (*old, *_siblings()) if m not in _held()]
    assert (recovery.mix.web_text_pct, recovery.mix.new_pct, recovery.mix.replay_pct) == (0.75, 0.25, 0.0)
    assert run.get_stage_completion(recovery.stage_id).mode == "token_budget"
    # Every Phase B stage replays a window of 64 Phase A stages; the windows
    # cycle through one permutation of Phase A, so together they cover it, and
    # they never replay a held-out stage.
    windows = [stage.mix.replay_stages for stage in run.stages if stage.phase == "B"]
    assert all(len(w) == len(set(w)) == 64 and set(w) <= set(trained) for w in windows)
    assert set().union(*windows) == set(trained)
    assert windows[0] != windows[1]


def test_practical_yaml_has_no_phase_a_no_replay_and_no_recovery(pool):
    run = _run("smollm2_staged_practical", pool[0])
    assert {stage.phase for stage in run.stages} == {"B"}
    for stage in run.stages:
        assert stage.mix.new_pct == 1.0
        assert stage.mix.replay_pct == 0.0 and stage.mix.replay_stages is None
        assert stage.mix.web_text_pct == 0.0
    ideal_b = [(s.stage_id, s.sample_stages) for s in _phase_b(_run("smollm2_staged_ideal", pool[0]))]
    assert [(s.stage_id, s.sample_stages) for s in run.stages] == ideal_b


def test_loss_threshold_is_a_yaml_value_per_phase(pool):
    run = _run(
        "smollm2_staged_ideal",
        pool[0],
        "curriculum.phases.0.completion.loss_threshold=0.01",
        "curriculum.phases.1.completion.loss_threshold=0.0001",
    )
    thresholds = {
        stage.phase: run.get_stage_completion(stage.stage_id).loss_threshold
        for stage in run.stages
        if stage.phase in {"A", "B"}
    }
    assert thresholds == {"A": 0.01, "B": 0.0001}


# ---------------------------------------------------------------------------
# Phase B walks the bands in order
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", ["smollm2_staged_ideal", "smollm2_staged_practical"])
def test_phase_b_walks_bands_in_order_tool_then_siblings(name, pool):
    pool_dir, seeds = pool
    run = _run(name, pool_dir)
    stages = _phase_b(run)
    keys = []
    for stage in stages:
        prefix, phase, band, kind = stage.stage_id.split(".")
        assert (prefix, phase) == ("bundle", "B")
        keys.append((int(band), 0 if kind == "tool" else 1))
        assert all(band_of(m) == int(band) for m in stage.sample_stages)
    assert keys == sorted(keys) and len(keys) == len(set(keys))
    assert keys[0][0] >= 2
    old = _old_members()
    tool_expected = {}
    for m in old:
        if [s for s in seeds.get(m, []) if s % 10]:
            tool_expected.setdefault(band_of(m), []).append(m)
    tool_actual = {
        int(s.stage_id.split(".")[2]): s.sample_stages
        for s in stages
        if s.stage_id.endswith(".tool")
    }
    assert tool_actual == tool_expected
    for stage in stages:
        if stage.stage_id.endswith(".tool"):
            assert stage.mix.tool_fraction == 1.0
    # Every sibling that is not held out (test_dsl_holdout.py) is scheduled once, in its band's siblings stage.
    sibling_stages = [s for s in stages if s.stage_id.endswith(".siblings")]
    scheduled = [m for s in sibling_stages for m in s.sample_stages]
    expected = [m for m in _siblings() if m not in _held()]
    assert sorted(scheduled) == sorted(expected) and len(scheduled) == len(set(scheduled))
    # A band whose siblings have tool rows mixes them at 0.5; the others DSL-only.
    by_band = {int(s.stage_id.split(".")[2]): s.mix.tool_fraction for s in sibling_stages}
    assert by_band[24] == 0.5
    assert all(v == 0.0 for band, v in by_band.items() if band != 24)


def test_a_stage_whose_rows_are_all_held_out_gets_no_tool_training(pool):
    pool_dir, seeds = pool
    run = _run("smollm2_staged_ideal", pool_dir)
    held_only = [m for m, s in seeds.items() if all(x % 10 == 0 for x in s)]
    assert held_only
    trained = {m for s in _phase_b(run) if s.stage_id.endswith(".tool") for m in s.sample_stages}
    assert not set(held_only) & trained


def test_a_band_with_no_held_out_tool_row_cannot_compose(tmp_path):
    old = _old_members()
    band_2 = [m for m in old if band_of(m) == 2][:2]
    pool_dir = _write_pool(tmp_path / "pool", {stage: [1, 2, 3] for stage in band_2})
    with pytest.raises(ValueError, match="no held-out rows"):
        _run("smollm2_staged_ideal", pool_dir)


def test_composing_without_the_pool_names_the_admission_command(tmp_path):
    with pytest.raises(FileNotFoundError, match="tool_records.admission admit"):
        _run("smollm2_staged_ideal", tmp_path / "missing_pool")


def test_sibling_fragments_reject_old_held_and_repeated_stages(tmp_path):
    runs = tmp_path / "runs"
    runs.mkdir()
    for name, members in {
        "old.yaml": ["2.1"],
        "held.yaml": ["78.12"],
        "twice.yaml": ["8.8", "8.8"],
    }.items():
        (runs / name).write_text(yaml.safe_dump({"stages": [
            {"stage_id": "bundle.x", "sample_stages": members, "eval_stages": members}
        ]}))
    with pytest.raises(ValueError, match="not a registered sibling"):
        sibling_fragment_members([{"path": "runs/old.yaml"}], tmp_path)
    with pytest.raises(ValueError, match="held sibling 78.12"):
        sibling_fragment_members([{"path": "runs/held.yaml"}], tmp_path)
    with pytest.raises(ValueError, match="listed in both"):
        sibling_fragment_members([{"path": "runs/twice.yaml"}], tmp_path)


def test_replay_must_name_an_earlier_phase(pool):
    doc = _curriculum_doc("smollm2_staged_ideal")
    doc["tool_pool"]["dir"] = str(pool[0])
    doc["phases"][1]["replay_phase"] = "C"
    with pytest.raises(ValueError, match="does not come before it"):
        compose_phases(doc, config_root=CONFIGS)


# ---------------------------------------------------------------------------
# The coverage audit fails on a gap and on a double
# ---------------------------------------------------------------------------

def test_coverage_audit_names_unscheduled_duplicated_and_excluded_stages():
    registered = ["2.1", "2.2", "8.8", "57.1", "78.12"]
    clean = schedule_coverage(
        {"old": ["2.1", "2.2"], "siblings": ["8.8"]}, retired_parents=[57], registered=registered
    )
    assert clean.ok, clean.describe()
    assert set(clean.excluded) == {"57.1", "78.12"}

    gap = schedule_coverage({"old": ["2.1"], "siblings": ["8.8"]}, retired_parents=[57], registered=registered)
    assert gap.unscheduled == ["2.2"] and not gap.ok
    assert "2.2" in gap.describe()

    twice = schedule_coverage(
        {"old": ["2.1", "2.2", "8.8"], "siblings": ["8.8"]}, retired_parents=[57], registered=registered
    )
    assert twice.duplicated == {"8.8": ["old", "siblings"]} and not twice.ok

    held = schedule_coverage(
        {"old": ["2.1", "2.2"], "siblings": ["8.8", "78.12"]}, retired_parents=[57], registered=registered
    )
    assert "78.12" in held.duplicated and not held.ok


def test_every_registered_sibling_is_in_a_production_fragment_or_held():
    from olympiad_data.curriculum.breadth_siblings import HELD_SIBLINGS

    for name in ("smollm2_staged_ideal", "smollm2_staged_practical"):
        missing = sorted(set(SIBLING_STAGE_IDS) - set(_siblings(name)) - set(HELD_SIBLINGS))
        assert not missing, f"{name}: registered sibling stage(s) in no sibling fragment: {missing}"


# ---------------------------------------------------------------------------
# StageMix and RunConfig refuse mixes that would train something else
# ---------------------------------------------------------------------------

def _run_doc(replay_stages):
    return {
        "name": "mix_check",
        "description": "replay order check",
        "mode": "sequential",
        "default_completion": {"mode": "loss", "loss_threshold": 0.001},
        "default_checkpoint": {"mode": "never"},
        "stages": [
            {"stage_id": "2.1", "description": "a", "phase": "A"},
            {"stage_id": "bundle.B.2.tool", "description": "b", "phase": "B",
             "sample_stages": ["2.3"], "eval_stages": ["2.3"],
             "mix": {"new_pct": 0.8, "replay_pct": 0.2, "tool_fraction": 1.0,
                     "replay_stages": replay_stages}},
        ],
    }


def test_run_config_replays_only_stages_trained_earlier():
    from olympiad_data.runs.schema import RunConfig

    run = RunConfig.from_dict(_run_doc(["2.1"]))
    assert run.get_stage_mixes()["bundle.B.2.tool"].replay_stages == ["2.1"]
    with pytest.raises(ValueError, match="no earlier stage of the run samples: \\['2.2'\\]"):
        RunConfig.from_dict(_run_doc(["2.1", "2.2"]))


@pytest.mark.parametrize(
    ("kwargs", "match"),
    [
        ({"new_pct": 0.8, "replay_pct": 0.1}, "must be 1"),
        ({"new_pct": 0.8, "replay_pct": 0.2}, "needs replay_stages"),
        ({"new_pct": 1.0, "replay_stages": ["2.1"]}, "replay_pct is 0"),
        ({"new_pct": 0.8, "replay_pct": 0.2, "replay_stages": ["2.1", "2.1"]}, "twice"),
        ({"new_pct": 1.0, "tool_fraction": 1.5}, "tool_fraction must be in"),
    ],
)
def test_stage_mix_rejects_inconsistent_shares(kwargs, match):
    from olympiad_data.runs.schema import StageMix

    with pytest.raises(ValueError, match=match):
        StageMix(**kwargs)


def test_a_slice_keeps_replay_and_lookback_of_the_stages_trained_before_it():
    from olympiad_data.runs.schema import RunConfig

    run = RunConfig.from_dict(_run_doc(["2.1"]))
    sliced = run.slice_stages("bundle.B.2.tool")
    assert sliced.stage_ids == ["bundle.B.2.tool"]
    assert sliced.trained_before == ["2.1"]
    positions, first = sliced.lookback_positions()
    assert first["2.1"] < positions["bundle.B.2.tool"]
    assert RunConfig.from_dict(sliced.to_dict()).trained_before == ["2.1"]
    # Without the head it would replay a stage the run never trained.
    doc = sliced.to_dict()
    del doc["trained_before"]
    with pytest.raises(ValueError, match="no earlier stage of the run samples"):
        RunConfig.from_dict(doc)
