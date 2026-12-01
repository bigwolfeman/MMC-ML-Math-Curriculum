"""Tool-pass member groups (maintainer 2026-10-05: band 2 in Python is a copying
problem, so its 52 old stages train as 6 units in the tool pass).

Fragment: configs/runs/smollm2_tool_groups.yaml. Composer:
phase_compose.load_tool_groups and the tool_pass branch of compose_phases.
Runtime: StageMix.member_groups, CurriculumSampler._select_bundle_member and
get_heldout_batch. Measurement and before/after shares:
ignored/spec03/w-b2/PROPOSAL.md (not in the repo; the counts are restated in
the fragment header).
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import pytest
import yaml
from hydra import compose, initialize_config_dir

from olympiad_data.curriculum.phase_compose import (
    band_of,
    compose_phases,
    load_old_schedule,
    load_tool_groups,
    old_schedule_stages,
)
from olympiad_data.curriculum.schedule_compose import real_sample_stages
from olympiad_data.datasets.curriculum_sampler import CurriculumSampler, SamplerConfig
from olympiad_data.datasets.tool_variants import ToolRecordPool
from olympiad_data.runs.schema import StageMix, StageSpec
from olympiad_data.training.hydra_runtime import build_run_config, resolved_container

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "configs"
OLD = "curriculum/stage1_joint_then_full.yaml"
FRAGMENT = "runs/smollm2_tool_groups.yaml"
SCHEDULES = ("smollm2_staged_ideal", "smollm2_staged_practical")

sys.path.insert(0, str(ROOT / "tests" / "datasets"))
import _tool_variant_fixtures as fx  # noqa: E402


def _old_members() -> list[str]:
    return list(real_sample_stages(old_schedule_stages(load_old_schedule(CONFIGS, OLD), CONFIGS)))


BAND2 = [m for m in _old_members() if band_of(m) == 2]


def _fragment_groups() -> list[list[str]]:
    return [g["members"] for g in load_tool_groups(FRAGMENT, CONFIGS, _old_members())[2]]


def _write_pool(root: Path, seeds_by_stage: dict[str, list[int]]) -> Path:
    (root / "admitted").mkdir(parents=True)
    (root / "manifest.json").write_text(json.dumps({"fixture": True}))
    for stage, seeds in seeds_by_stage.items():
        rows = [json.dumps({"stage": stage, "seed": seed, "split_key": format(seed, "x")}) for seed in seeds]
        (root / "admitted" / f"{stage}.jsonl").write_text("\n".join(rows) + "\n")
    return root


def _run(name: str, pool_dir: Path, *extra: str):
    with initialize_config_dir(version_base="1.3", config_dir=str(CONFIGS)):
        config = compose(
            config_name="train/morph_seed_512_math_v2",
            overrides=[
                f"curriculum={name}",
                f"curriculum.tool_pool.dir={pool_dir}",
                "runtime.output_dir=/tmp/olympiad-tool-groups-test",
                *extra,
            ],
        )
    return build_run_config(resolved_container(config), config_root=CONFIGS)


def _tool_phase_index(name: str) -> int:
    phases = yaml.safe_load((CONFIGS / "curriculum" / f"{name}.yaml").read_text())["phases"]
    (index,) = [i for i, phase in enumerate(phases) if phase["kind"] == "tool_pass"]
    return index


@pytest.fixture(scope="module")
def band2_pool(tmp_path_factory) -> Path:
    """Tool rows (seeds 1-20, 10 and 20 held out) for every band-2 old stage
    and the first two old stages of band 3."""
    seeds = {stage: list(range(1, 21)) for stage in BAND2}
    for stage in [m for m in _old_members() if band_of(m) == 3][:2]:
        seeds[stage] = list(range(1, 21))
    return _write_pool(tmp_path_factory.mktemp("pool"), seeds)


# ---------------------------------------------------------------------------
# The fragment
# ---------------------------------------------------------------------------

def test_band2_fragment_puts_every_band2_old_stage_in_exactly_one_of_six_groups():
    groups = load_tool_groups(FRAGMENT, CONFIGS, _old_members())
    assert set(groups) == {2, 3, 4, 5, 6}
    assert [g["group"] for g in groups[2]] == [
        "one_op", "exact_quotient", "compare", "precedence", "signed_one_op", "signed_precedence",
    ]
    members = [m for g in groups[2] for m in g["members"]]
    assert len(BAND2) == 52
    # Every old band-2 stage (so every digit count it trains) is kept, once.
    assert sorted(members) == sorted(BAND2) and len(members) == len(set(members))


BANDS_3_6_GROUPS = {
    3: ["simplify", "one_op", "mixed_number", "multistep", "to_decimal", "signed", "compare"],
    4: ["place_value", "to_decimal", "to_fraction", "one_op", "compare", "precedence",
        "signed_one_op", "signed_precedence"],
    5: ["evaluate_at", "solve_linear", "literal_equation", "lines", "function_domain"],
    6: ["simplify_polynomial", "expand", "factor", "quadratic_roots", "polynomial_division", "systems",
        "rational_expression", "radical_rational_equation", "exponents", "logarithms",
        "exponential_equation", "radicals_and_constants", "inequalities", "absolute_value",
        "literal_equation", "functions", "sequences", "piecewise", "function_features",
        "quadratic_parameters", "modeling", "large_numbers"],
}


@pytest.mark.parametrize("band", sorted(BANDS_3_6_GROUPS))
def test_bands_3_to_6_fragment_puts_every_old_stage_in_exactly_one_group(band):
    """W-GRP (maintainer 2026-10-05: bands 3-6 get member groups like band 2)."""
    groups = load_tool_groups(FRAGMENT, CONFIGS, _old_members())[band]
    assert [g["group"] for g in groups] == BANDS_3_6_GROUPS[band]
    members = [m for g in groups for m in g["members"]]
    old = [m for m in _old_members() if band_of(m) == band]
    assert sorted(members) == sorted(old) and len(members) == len(set(members))


def _write_fragment(tmp_path: Path, bands: dict) -> str:
    path = tmp_path / "groups.yaml"
    path.write_text(yaml.safe_dump({"bands": bands}, sort_keys=False))
    return str(path)


@pytest.mark.parametrize(
    "bands, match",
    [
        ({2: [{"group": "one", "members": BAND2[:-1]}]}, r"leave old stage\(s\) \['2.32'\] in no group"),
        ({2: [{"group": "one", "members": BAND2 + ["3.1"]}]}, "not an old-schedule stage of band 2"),
        ({2: [{"group": "one", "members": BAND2}, {"group": "two", "members": ["2.1"]}]},
         "2.1 is in both group one and two"),
        ({2: [{"group": "One", "members": BAND2}]}, r"must be \[a-z0-9_\]\+"),
        ({2: [{"group": "one", "members": BAND2[:9] + [2.10] + BAND2[10:]}]}, "must be a quoted string"),
        ({"2": [{"group": "one", "members": BAND2}]}, "band key '2' must be an int"),
        ({2: [{"group": "one", "members": BAND2}, {"group": "one", "members": ["2.1"]}]}, "group one twice"),
    ],
)
def test_load_tool_groups_rejects_a_bad_fragment(tmp_path, bands, match):
    with pytest.raises(ValueError, match=match):
        load_tool_groups(_write_fragment(tmp_path, bands), CONFIGS, _old_members())


# ---------------------------------------------------------------------------
# The composed schedules
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("name", SCHEDULES)
def test_band2_tool_stage_draws_the_six_groups_and_no_stage_changes(name, band2_pool):
    run = _run(name, band2_pool)
    band2 = [s for s in run.stages if s.phase == "B" and band_of(s.stage_id.split(".")[2]) == 2]
    # One band-2 tool stage before and after; band 2 has no sibling stage.
    assert [s.stage_id for s in band2] == ["bundle.B.2.tool"]
    (tool,) = band2
    assert tool.sample_stages == BAND2
    assert tool.mix.member_groups == _fragment_groups()
    assert tool.mix.tool_fraction == 1.0
    # Band 3 has groups too (W-GRP); the fixture pool holds rows of 3.1.1 and
    # 3.1.2 only, both in `simplify`, so the other band-3 groups are dropped.
    (band3,) = [s for s in run.stages if s.stage_id == "bundle.B.3.tool"]
    assert band3.mix.member_groups == [["3.1.1", "3.1.2"]]
    # Without the fragment the schedule has the same stages, members and order.
    plain = _run(name, band2_pool, f"~curriculum.phases.{_tool_phase_index(name)}.tool_groups")
    assert [(s.stage_id, s.sample_stages, s.eval_stages) for s in plain.stages] == [
        (s.stage_id, s.sample_stages, s.eval_stages) for s in run.stages
    ]
    (plain_tool,) = [s for s in plain.stages if s.stage_id == "bundle.B.2.tool"]
    assert plain_tool.mix.member_groups is None


def _compose(tmp_path, pool_dir: Path, fragment: str):
    doc = yaml.safe_load((CONFIGS / "curriculum" / "smollm2_staged_practical.yaml").read_text())
    doc["tool_pool"]["dir"] = str(pool_dir)
    doc["phases"][_tool_phase_index("smollm2_staged_practical")]["tool_groups"] = fragment
    return compose_phases(doc, config_root=CONFIGS)


def test_a_group_with_no_held_out_row_cannot_compose(tmp_path):
    seeds = {stage: list(range(1, 21)) for stage in BAND2}
    for stage in ["2.28", "2.31", "2.32"]:
        seeds[stage] = [1, 2, 3]  # training rows only
    pool_dir = _write_pool(tmp_path / "pool", seeds)
    with pytest.raises(ValueError, match="tool group signed_precedence .* has no held-out rows"):
        _compose(tmp_path, pool_dir, FRAGMENT)


def test_a_group_with_no_tool_rows_is_dropped_and_named(tmp_path):
    seeds = {stage: list(range(1, 21)) for stage in BAND2 if stage not in {"2.28", "2.31", "2.32"}}
    pool_dir = _write_pool(tmp_path / "pool", seeds)
    composed = _compose(tmp_path, pool_dir, FRAGMENT)
    (tool,) = [s for s in composed.stages if s["stage_id"] == "bundle.B.2.tool"]
    assert len(tool["mix"]["member_groups"]) == 5
    assert "band 2: tool group signed_precedence has no tool rows (not trained)" in composed.report["B"]


def test_tool_groups_on_a_dsl_pass_is_refused(tmp_path, band2_pool):
    doc = yaml.safe_load((CONFIGS / "curriculum" / "smollm2_staged_ideal.yaml").read_text())
    doc["tool_pool"]["dir"] = str(band2_pool)
    doc["phases"][0]["tool_groups"] = FRAGMENT
    with pytest.raises(ValueError, match="tool_groups is a tool_pass key"):
        compose_phases(doc, config_root=CONFIGS)


# ---------------------------------------------------------------------------
# The schema
# ---------------------------------------------------------------------------

def test_stage_mix_member_groups_round_trip_and_must_partition_the_stage():
    mix = StageMix(new_pct=1.0, tool_fraction=1.0, member_groups=[["2.1", "2.6"], ["2.5"]])
    assert StageMix.from_dict(mix.to_dict()) == mix
    three = ["2.1", "2.5", "2.6"]
    StageSpec(stage_id="bundle.B.2.tool", description="t", sample_stages=three, eval_stages=three, mix=mix)
    with pytest.raises(ValueError, match=r"ungrouped \['2.7'\]"):
        StageSpec(stage_id="bundle.B.2.tool", description="t",
                  sample_stages=three + ["2.7"], eval_stages=three + ["2.7"], mix=mix)
    with pytest.raises(ValueError, match="lists 2.1 twice"):
        StageMix(new_pct=1.0, tool_fraction=1.0, member_groups=[["2.1"], ["2.1"]])


# ---------------------------------------------------------------------------
# The sampler, measured on draws
# ---------------------------------------------------------------------------

MODULUS = 3
EOS_ID = 0


class EvalShardManager(fx.FakeShardManager):
    def generate_evaluation_batch(self, stage, count, *, eval_seed, difficulty):
        return fx.FakeShardManager(seed=eval_seed).get_batch(stage, count)


@pytest.fixture(scope="module")
def many_stage_pool(tmp_path_factory):
    """30 band-2 stages, each holding the real 2.3 fixture rows (seeds 3, 6, 9,
    12 held out at modulus 3) under its own stage id."""
    stages = BAND2[:30]
    rows = fx.real_rows("2.3")
    root = fx.write_pool(
        tmp_path_factory.mktemp("many"),
        {stage: [dict(row, stage=stage) for row in rows] for stage in stages},
    )
    return stages, ToolRecordPool(root, fx.tool_tokenizer(), eos_token_id=EOS_ID, holdout_modulus=MODULUS)


def _sampler(pool, stage, members, groups) -> CurriculumSampler:
    mix = StageMix(new_pct=1.0, tool_fraction=1.0, member_groups=groups)
    config = SamplerConfig(adaptive_weights=False, tool_pool=pool, stage_mixes={stage: mix})
    return CurriculumSampler(EvalShardManager(seed=5), current_stage=stage, config=config,
                             bundle_stage_map={stage: members}, seed=5)


def test_a_draw_picks_a_group_uniformly_then_a_member(many_stage_pool):
    stages, pool = many_stage_pool
    groups = [stages[:1], stages[1:5], stages[5:]]  # sizes 1, 4, 25
    sampler = _sampler(pool, "bundle.B.2.tool", stages, groups)
    counts = collections.Counter()
    for _ in range(150):
        batch = sampler.get_batch(32)
        counts.update(str(stage) for stage in batch.stages)
    n = sum(counts.values())
    shares = [sum(counts[m] for m in group) / n for group in groups]
    # n = 4,800 draws: binomial sd at p = 1/3 is 0.0068; the bound is 4 sd.
    assert all(abs(share - 1 / 3) < 0.028 for share in shares), shares
    # Inside a group the members are uniform: the single member takes a whole
    # group's share, 25 times a member of the 25-group.
    assert counts[stages[0]] / n > 0.3 and max(counts[m] for m in stages[5:]) / n < 0.03
    assert set(counts) == set(stages)


def test_held_out_rows_score_every_group_at_every_eval(many_stage_pool):
    stages, pool = many_stage_pool
    groups = [stages[:1], stages[1:5], stages[5:]]
    sampler = _sampler(pool, "bundle.B.2.tool", stages, groups)
    for eval_seed in range(5):
        batch = sampler.get_heldout_batch("bundle.B.2.tool", stages, 25, eval_seed=eval_seed)
        scored = collections.Counter(str(stage) for stage in batch.stages)
        per_group = [sum(scored[m] for m in group) for group in groups]
        assert per_group == [9, 8, 8]  # round-robin over 3 groups, 25 rows


def test_held_out_rows_reach_every_member_when_members_outnumber_rows(many_stage_pool):
    """The defect this fixes: walking from member 0, a 30-member stage scored
    with 25 tool rows never scores members 26-30 (band 2 has 52 members)."""
    stages, pool = many_stage_pool
    sampler = _sampler(pool, "bundle.B.2.tool", stages, None)
    seen = set()
    for eval_seed in range(12):
        batch = sampler.get_heldout_batch("bundle.B.2.tool", stages, 25, eval_seed=eval_seed)
        members = [str(stage) for stage in batch.stages]
        assert len(members) == len(set(members)) == 25  # one row per sampled member
        seen.update(members)
    assert seen == set(stages)


def test_held_out_rows_walk_members_in_order_when_rows_are_enough(many_stage_pool):
    """No groups and no more members than rows: the order is unchanged (member
    i % n), so the held-out batches of every other stage are the same."""
    stages, pool = many_stage_pool
    members = stages[:7]
    sampler = _sampler(pool, "bundle.B.2.tool", members, None)
    batch = sampler.get_heldout_batch("bundle.B.2.tool", members, 25, eval_seed=3)
    assert [str(stage) for stage in batch.stages] == [members[i % 7] for i in range(25)]


def test_sampler_refuses_groups_that_do_not_partition_the_stage(many_stage_pool):
    stages, pool = many_stage_pool
    with pytest.raises(ValueError, match="must partition the stage's members"):
        _sampler(pool, "bundle.B.2.tool", stages[:5], [stages[:2], stages[2:4]])
