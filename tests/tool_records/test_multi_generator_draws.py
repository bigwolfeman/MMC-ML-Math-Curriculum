"""The tool path draws every generator of a stage (STYLE §6.5).

Training assigns each shard sample `rng.choice(GeneratorRegistry.for_stage(
stage))`, so a stage that registers several generators trains on all of them.
The tool path drew only the first (`names[0]`) until 2026-09-27: 31 substages
(2.14, 3.2 and 29 band-6 stages) had 60 generators no tool record and no
audit on the tool path had seen. These tests hold the fix:

* a multi-generator stage yields a draw of every generator at every seed;
* generator 0's draws are the old single-generator draws, byte for byte;
* the draw key (stage, lane, seed) is unique, and a collision raises;
* admission gives every generator's draw an outcome under `--stages`, and
  keys outcomes and exemplars by (stage, lane, seed).
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from olympiad_data.datasets import sample_draw as SD
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.tool_records import admission as A

MULTI = ["2.14", "3.2", "6.2.1", "6.10.1", "6.12.3"]
SINGLE = ["2.3", "8.3"]
SEEDS = range(1, 41)


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def _old_draw(drawer, stage: str, seed: int) -> tuple:
    """The single-generator draw as `Drawer.draw` made it before STYLE §6.5: the
    first registered name, a fresh instance, the shard sample path."""
    gen = GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])
    problem, spun = SD.draw_sample(gen, drawer._spin, stage=stage, difficulty=1.0, sample_seed=seed)
    text = drawer._formatter.format(spun).text
    return (problem.problem_type, text.split("\n<|S|>", 1)[0],
            text.rsplit("<|A|>", 1)[1].split("<|/A|>", 1)[0].strip("\n"), getattr(problem, "question_template", "") or "")


@pytest.mark.parametrize("stage", MULTI)
def test_every_generator_is_drawn_at_every_seed(stage, drawer):
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert len(names) > 1, f"{stage} no longer registers several generators; pick another stage"
    for seed in SEEDS:
        at = drawer.draws_at(stage, seed)
        assert [d.generator for d in at] == list(names)
        assert [d.gen_index for d in at] == list(range(len(names)))
        for j, d in enumerate(at):
            gen = GeneratorRegistry.get(names[j])
            problem, _ = SD.draw_sample(gen, drawer._spin, stage=stage, difficulty=1.0, sample_seed=seed)
            assert d.lane == problem.problem_type  # generator j at seed s is draw_sample(generator_j, s)


@pytest.mark.parametrize("stage", MULTI + SINGLE)
def test_generator_zero_keeps_the_old_draws(stage, drawer):
    for seed in SEEDS:
        old = _old_draw(drawer, stage, seed)
        for d in (drawer.draw(stage, seed), drawer.draws_at(stage, seed)[0]):
            assert (d.lane, d.question, d.answer, d.template) == old
            assert d.gen_index == 0


@pytest.mark.parametrize("stage", MULTI)
def test_draw_keys_are_unique_and_lanes_disjoint(stage, drawer):
    keys, lane_gen = set(), {}
    n = 0
    for seed in SEEDS:
        for d in drawer.draws_at(stage, seed):
            keys.add((d.stage, d.lane, d.seed))
            lane_gen.setdefault(d.lane, set()).add(d.generator)
            n += 1
    assert len(keys) == n
    assert all(len(g) == 1 for g in lane_gen.values()), {k: v for k, v in lane_gen.items() if len(v) > 1}


def test_draw_lane_finds_the_generator_of_a_lane(drawer):
    at = drawer.draws_at("6.10.1", 7)
    for d in at:
        assert drawer.draw_lane("6.10.1", d.lane, 7) == d
    assert drawer.draw_lane("6.10.1", "no_such_lane", 7) is None


def test_a_key_collision_raises():
    SD.check_draw_keys("9.9", 1, ["a", "b", "c"])
    with pytest.raises(SD.DrawKeyCollision):
        SD.check_draw_keys("9.9", 1, ["a", "b", "a"])


def test_single_generator_digest_is_unchanged(drawer):
    """The digest of a one-generator stage hashes the same bytes as before
    (a stale-lock or manifest comparison must not move)."""
    import hashlib

    def old_digest(stage: str) -> str:
        h = hashlib.sha256()
        for seed in range(1, 9):
            lane, q, a, t = _old_draw(drawer, stage, seed)
            h.update("\0".join([q, a, lane, t]).encode() + b"\1")
        return h.hexdigest()[:16]

    assert drawer.generator_digest("2.3", seeds=8) == old_digest("2.3")
    # a multi-generator stage's digest also covers generator 1, so a change there moves it
    assert drawer.generator_digest("2.14", seeds=8) != old_digest("2.14")


def test_outcome_index_keys_by_lane():
    a = A.Outcome("6.9.1", 5, "exp_mixed")
    b = A.Outcome("6.9.1", 5, "zero_exponent")
    err = A.Outcome("6.9.1", 5, "?", "draw_error", "boom", generator="exp_diversity_a_6_9_1")
    idx = A.outcome_index([a, b, err])
    assert idx[("6.9.1", "exp_mixed", 5)] is a and idx[("6.9.1", "zero_exponent", 5)] is b
    assert idx[("draw_error", "6.9.1", 5)] is err
    with pytest.raises(SD.DrawKeyCollision):
        A.outcome_index([a, A.Outcome("6.9.1", 5, "exp_mixed")])


def test_exemplar_report_matches_the_exemplars_lane_not_the_seed():
    """Two generators draw at seed 5; the exemplar of generator 1's lane must
    be compared with generator 1's record, not with generator 0's (the
    (stage, seed) index did the latter)."""
    ex = SimpleNamespace(source="sampler", stage="6.9.1", lane="zero_exponent", seed=5, raw="REC-B", tool="python")
    ctx = SimpleNamespace(fam=SimpleNamespace(exemplars=[ex]), lanes={("6.9.1", "zero_exponent"): {"python": object()}})
    a = A.Outcome("6.9.1", 5, "exp_mixed", row={"record": "REC-A"})
    b = A.Outcome("6.9.1", 5, "zero_exponent", row={"record": "REC-B"})
    rep = A.exemplar_report(ctx, A.outcome_index([a, b]), (1, 10))
    assert rep["match"] == 1 and not rep["mismatch"] and not rep["rejected"]
    rep = A.exemplar_report(ctx, A.outcome_index([a]), (1, 10))
    assert rep["rejected"] == [{"stage": "6.9.1", "seed": 5, "lane": "zero_exponent", "code": "not_in_run", "detail": ""}]


def test_gate_names_a_declared_status_before_a_missing_block():
    cov = {("9.9", "gone"): {"lean": SimpleNamespace(status="none")}, ("9.9", "kept"): {"lean": SimpleNamespace(status="record")}}
    ctx = A.Context(SimpleNamespace(blocks={}, coverage_rows=cov), {}, None, {})
    assert A.gate(ctx, SimpleNamespace(stage="9.9", lane="gone")) == (None, "status_none")
    assert A.gate(ctx, SimpleNamespace(stage="9.9", lane="kept")) == (None, "no_lane_block")
    assert A.gate(ctx, SimpleNamespace(stage="9.9", lane="new")) == (None, "no_lane_block")


FAMILY_2_14 = """# 2.14, generator 0 only (test fixture)

```coverage
stages: 2.14
stage | lane | tool | status | note
2.14 | mixed_add_sub_3digit | python | record |
```

```lane
stage: 2.14
lane: mixed_add_sub_3digit
tool: python
type: int
bind: @1=o1
---
print(#q1 @1 #q2)
```
"""


def test_admission_draws_every_generator_of_a_selected_stage(tmp_path):
    """`--stages 2.14` over a family file that covers generator 0 only: both
    generators' draws get an outcome. Generator 0's lane is admitted;
    generator 1's lane, which no coverage row declares, rejects
    `no_lane_block` on every seed instead of vanishing (the hole a
    generator-0-only tool path hid). Every reject row names its generator."""
    names = GeneratorRegistry.for_stage("2.14", instantiate=False)
    fam = tmp_path / "fam-2-14.md"
    fam.write_text(FAMILY_2_14)
    out = tmp_path / "adm"
    assert A.main(["admit", "--bands", "2-2", "--stages", "2.14", "--seeds", "1-20", "--family", str(fam),
                   "--out", str(out)]) == 0
    m = json.loads((out / "manifest.json").read_text())
    assert m["draws"] == len(names) * 20 == 40
    assert m["stage_generators"] == {"2.14": list(names)}
    assert m["per_lane"] == {"2.14/mixed_add_sub_3digit": {"admitted": 20}, "2.14/mixed_all_ops_3digit": {"no_lane_block": 20}}
    rows = [json.loads(ln) for ln in (out / "rejects.jsonl").read_text().splitlines()]
    assert len(rows) == 20 and {r["generator"] for r in rows} == {names[1]}
    admitted = [json.loads(ln) for ln in (out / "admitted" / "2.14.jsonl").read_text().splitlines()]
    assert [r["seed"] for r in admitted] == list(range(1, 21))


FAMILY_74_5 = """# 74.5, no lane block (test fixture)

```coverage
stages: 74.5
stage | lane | tool | status | note
74.5 | verified_goal_74_5 | python | none | the question asks nothing
```
"""


def test_admission_draws_a_selected_stage_that_has_no_lane_block(tmp_path):
    """`--stages 74.5` over a family file whose only row is `none`: the stage
    has no lane block, and its draws still get an outcome (`status_none`)
    instead of vanishing from the run's counts (H4, 2026-09-29: the stage
    list came from the lane blocks only, and 400 draws of 74.5 were missing)."""
    fam = tmp_path / "fam-74-5.md"
    fam.write_text(FAMILY_74_5)
    out = tmp_path / "adm"
    assert A.main(["admit", "--bands", "74-74", "--stages", "74.5", "--seeds", "1-10", "--family", str(fam),
                   "--out", str(out)]) == 0
    m = json.loads((out / "manifest.json").read_text())
    assert m["draws"] == 10
    assert m["per_lane"] == {"74.5/verified_goal_74_5": {"status_none": 10}}


def test_generator_index_is_the_order_training_draws_from():
    """The generator index is the position in `for_stage` order, the list the
    shard builder draws `rng.choice` from (shard_manager `_generate_shard`)."""
    names = GeneratorRegistry.for_stage("6.10.1", instantiate=False)
    gens = GeneratorRegistry.for_stage("6.10.1")
    assert [type(g) for g in gens] == [type(GeneratorRegistry.get(n)) for n in names]
    assert SD.stage_generator_names("6.10.1") == list(names)
