"""Retired stage generators (maintainer 2026-10-05, R-6 / Spec 03 T-006): 2.95-2.98
leave the tool pass; 2.95 goes to the NL run, 2.96-2.982 retire as stage
generators. Band 85 (85.1-85.5, the GSM8K IR bridge) retires from the SmolLM2
schedules by the 2026-08-21 rulings 1 and 4 (orchestrator 2026-11-06, after the
Q-DSL audit); the old schedule still lists it for the d512 schedules, and the
SmolLM2 composer drops it from every phase. Fragment: configs/runs/smollm2_retired_stages.yaml, read through
`retired_stages:` of both SmolLM2 staged configs
(phase_compose.load_retired_stages). The stage-level analog of the old
config's `retired_parent_stages` (band 57).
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
    load_old_schedule,
    load_retired_stages,
    old_schedule_stages,
    production_coverage,
)
from olympiad_data.curriculum.schedule_compose import real_sample_stages
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.tool_records.family import load_family
from olympiad_data.training.hydra_runtime import build_run_config, resolved_container
from olympiad_data.vocab.runtime_resolver import enumerate_runtime_stage_ids

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "configs"
FRAGMENT = "runs/smollm2_retired_stages.yaml"
SCHEDULES = ("smollm2_staged_ideal", "smollm2_staged_practical")
RETIRED = {
    "2.95": ("gsm_word_bridge", "nl_run"),
    "2.96": ("react_strategyqa", "retired"),
    "2.97": ("react_qasc", "retired"),
    "2.98": ("react_gsm8k", "retired"),
    "2.981": ("react_gsm8k_pad_dsl", "retired"),
    "2.982": ("react_gsm8k_pad_cot", "retired"),
}
# Retired by ruling while the old schedule still lists them (the d512 schedules keep band 85).
RETIRED_FROM_OLD = {f"85.{i}": (f"ir_bridge_gsm8k_85_{i}", "nl_run") for i in range(1, 6)}


def _old_members() -> list[str]:
    old = load_old_schedule(CONFIGS, "curriculum/stage1_joint_then_full.yaml")
    return list(real_sample_stages(old_schedule_stages(old, CONFIGS)))


def _write_pool(root: Path, seeds_by_stage: dict[str, list[int]]) -> Path:
    (root / "admitted").mkdir(parents=True)
    (root / "manifest.json").write_text(json.dumps({"fixture": True}))
    for stage, seeds in seeds_by_stage.items():
        rows = [json.dumps({"stage": stage, "seed": seed, "split_key": format(seed, "x")}) for seed in seeds]
        (root / "admitted" / f"{stage}.jsonl").write_text("\n".join(rows) + "\n")
    return root


@pytest.fixture(scope="module")
def band2_pool(tmp_path_factory) -> Path:
    seeds = {stage: list(range(1, 21)) for stage in _old_members() if band_of(stage) == 2}
    return _write_pool(tmp_path_factory.mktemp("pool"), seeds)


def _doc(name: str, pool: Path) -> dict:
    doc = yaml.safe_load((CONFIGS / "curriculum" / f"{name}.yaml").read_text())
    doc["tool_pool"]["dir"] = str(pool)
    return doc


# ---------------------------------------------------------------------------
# The declaration
# ---------------------------------------------------------------------------

def test_fragment_retires_2_96_to_2_982_and_sends_2_95_to_the_nl_run():
    retired = load_retired_stages(FRAGMENT, CONFIGS)
    assert {s: (v["generator"], v["destination"]) for s, v in retired.items()} == {**RETIRED, **RETIRED_FROM_OLD}
    assert all(retired[s]["reason"].startswith("retired_by_ruling") for s in RETIRED_FROM_OLD)
    # No generator file was deleted: each declared generator is still registered
    # for its stage id, and none of the ids is a runtime stage of band 2.
    runtime = {str(s) for s in enumerate_runtime_stage_ids([2])}
    for stage, (generator, _) in RETIRED.items():
        assert generator in GeneratorRegistry.for_stage(stage, instantiate=False)
        assert stage not in runtime


@pytest.mark.parametrize("name", SCHEDULES)
def test_both_staged_configs_declare_the_fragment(name):
    doc = yaml.safe_load((CONFIGS / "curriculum" / f"{name}.yaml").read_text())
    assert doc["retired_stages"] == FRAGMENT


def _write_fragment(tmp_path: Path, stages: dict) -> str:
    path = tmp_path / "retired.yaml"
    path.write_text(yaml.safe_dump({"stages": stages}, sort_keys=False))
    return str(path)


GOOD = {"generator": "gsm_word_bridge", "destination": "nl_run", "reason": "NL run"}


@pytest.mark.parametrize(
    "stages, match",
    [
        ({2.95: GOOD}, "must be a quoted string"),
        ({"2.95": {**GOOD, "destination": "nl"}}, "destination 'nl' must be one of"),
        ({"2.95": {**GOOD, "reason": " "}}, "needs a reason"),
        ({"2.95": {**GOOD, "generator": "react_qasc"}}, "names generator 'react_qasc', but the registry holds"),
        ({"2.95": "nl_run"}, "needs a mapping"),
    ],
)
def test_load_retired_stages_rejects_a_bad_fragment(tmp_path, stages, match):
    with pytest.raises(ValueError, match=match):
        load_retired_stages(_write_fragment(tmp_path, stages), CONFIGS)


# ---------------------------------------------------------------------------
# The composed schedules
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", SCHEDULES)
def test_no_composed_stage_trains_a_retired_stage_and_phase_b_names_them(name, band2_pool):
    composition = compose_phases(_doc(name, band2_pool), config_root=CONFIGS)
    touched = {
        m
        for stage in composition.stages
        for key in ("sample_stages", "eval_stages")
        for m in stage.get(key, [stage["stage_id"]])
    } | {m for stage in composition.stages for m in (stage.get("mix") or {}).get("replay_stages") or []}
    assert not touched & (set(RETIRED) | set(RETIRED_FROM_OLD))
    assert set(RETIRED_FROM_OLD) <= set(_old_members()), "band 85 left the old schedule: drop RETIRED_FROM_OLD"
    notes = composition.report["B"]
    assert (
        f"stage generators not trained by this schedule (retired, {FRAGMENT}): "
        "['2.96', '2.97', '2.98', '2.981', '2.982']"
    ) in notes
    assert (
        f"stage generators not trained by this schedule (nl_run, {FRAGMENT}): "
        "['2.95', '85.1', '85.2', '85.3', '85.4', '85.5']"
    ) in notes


@pytest.mark.parametrize("name", SCHEDULES)
def test_hydra_passes_retired_stages_to_the_composer(name, band2_pool, tmp_path):
    """The key reaches compose_phases through the run's Hydra path: a pool that
    holds 2.95 rows stops the build."""
    seeds = {stage: list(range(1, 21)) for stage in _old_members() if band_of(stage) == 2}
    seeds["2.95"] = list(range(1, 21))
    pool = _write_pool(tmp_path / "pool", seeds)
    overrides = [f"curriculum={name}", f"curriculum.tool_pool.dir={pool}",
                 "runtime.output_dir=/tmp/olympiad-retired-stages-test"]
    with initialize_config_dir(version_base="1.3", config_dir=str(CONFIGS)):
        config = compose(config_name="train/morph_seed_512_math_v2", overrides=overrides)
    with pytest.raises(ValueError, match=r"tool pool holds rows of retired stage\(s\) \['2.95'\]"):
        build_run_config(resolved_container(config), config_root=CONFIGS)


@pytest.mark.parametrize("name", SCHEDULES)
def test_band_85_is_in_the_old_schedule_but_a_pool_row_of_it_still_refuses(name, tmp_path):
    """Band 85 leaves every phase although the old schedule lists it (the composed-schedule test above); a tool
    pool that holds 85.1 rows still stops the build."""
    assert set(RETIRED_FROM_OLD) <= set(_old_members())
    seeds = {stage: list(range(1, 21)) for stage in _old_members() if band_of(stage) == 2}
    doc = _doc(name, _write_pool(tmp_path / "pool", {**seeds, "85.1": list(range(1, 21))}))
    with pytest.raises(ValueError, match=r"tool pool holds rows of retired stage\(s\) \['85.1'\]"):
        compose_phases(doc, config_root=CONFIGS)


def test_a_retired_stage_in_a_sibling_fragment_cannot_compose(tmp_path, band2_pool):
    doc = _doc("smollm2_staged_practical", band2_pool)
    from olympiad_data.curriculum.phase_compose import sibling_fragment_members

    sibling = next(s for s, _ in sibling_fragment_members(doc["sibling_fragments"], CONFIGS))
    generator = GeneratorRegistry.for_stage(sibling, instantiate=False)[0]
    doc["retired_stages"] = _write_fragment(tmp_path, {sibling: {"generator": generator, "destination": "retired",
                                                                 "reason": "fixture"}})
    with pytest.raises(ValueError, match=rf"stage\(s\) \['{sibling}'\] are declared retired .* sibling fragment"):
        compose_phases(doc, config_root=CONFIGS)


# ---------------------------------------------------------------------------
# The coverage audit and the tool lanes
# ---------------------------------------------------------------------------

def test_production_coverage_names_each_retired_stage_as_excluded():
    coverage = production_coverage(CONFIGS)
    assert coverage.ok, coverage.describe()
    for stage, (generator, destination) in RETIRED.items():
        assert coverage.excluded[stage] == f"retired stage generator: {destination} ({generator})"
        assert stage not in coverage.owners
    for stage in RETIRED_FROM_OLD:  # owned once, by the old schedule the d512 schedules train
        assert coverage.owners[stage] == ["curriculum/stage1_joint_then_full.yaml"], coverage.owners.get(stage)


def test_no_family_file_has_a_tool_lane_or_coverage_row_for_a_retired_stage():
    family = load_family()
    lanes = {stage for stage, _ in family.blocks} | {stage for stage, _ in family.coverage_rows}
    assert not lanes & (set(RETIRED) | set(RETIRED_FROM_OLD))
    assert not {e.stage for e in family.exemplars} & (set(RETIRED) | set(RETIRED_FROM_OLD))
