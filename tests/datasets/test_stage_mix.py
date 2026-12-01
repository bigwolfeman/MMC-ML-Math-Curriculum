"""Per-stage mixes (runs.schema.StageMix) in the sampler, measured on draws.

The shares are counted over sampled windows of real draws, not read back from
the config: a sampler that ignored the mix, fell back to the current stage
when replay shards were cold, or let DSL rows into a tool-only slice fails
here. Tool rows come from the real admitted fixture pool
(tests/datasets/fixtures/tool_pool_real: 2.3 seeds 1-9, 11-13; 16.9 seeds 3,
6-10); with holdout_modulus=3 the held-out rows are those whose split key
(the pool predates W-ADM: the hash of the bare question) is a multiple of 3:
2.3 seeds 3, 5, 9, 11, 12, 13 and 16.9 seed 3.
"""
from __future__ import annotations

import collections

import pytest
import torch

import _tool_variant_fixtures as fx
from olympiad_data.datasets.curriculum_sampler import CurriculumSampler, SamplerConfig
from olympiad_data.datasets.tool_variants import ToolRecordPool, admitted_stage_split, is_heldout_row
from olympiad_data.runs.schema import StageMix

EOS_ID = 0
MODULUS = 3
REPLAY = ["3.1", "3.2", "4.1", "5.3", "5.4", "6.1"]


class EvalShardManager(fx.FakeShardManager):
    """FakeShardManager plus the certified-holdout call get_heldout_batch makes."""

    def generate_evaluation_batch(self, stage, count, *, eval_seed, difficulty):
        batch = fx.FakeShardManager(seed=eval_seed).get_batch(stage, count)
        return batch


@pytest.fixture(scope="module")
def pool() -> ToolRecordPool:
    return ToolRecordPool(fx.REAL_POOL, fx.tool_tokenizer(), eos_token_id=EOS_ID, holdout_modulus=MODULUS)


def _sampler(pool, mixes, *, stage, bundles, policy="report", aux=None, seed=11) -> CurriculumSampler:
    config = SamplerConfig(
        adaptive_weights=False,
        tool_pool=pool,
        tool_variant_missing_stage=policy,
        stage_mixes=mixes,
        auxiliary_source=aux,
    )
    return CurriculumSampler(
        EvalShardManager(seed=seed), current_stage=stage, config=config,
        bundle_stage_map=bundles, seed=seed,
    )


def _rows_key(ids: torch.Tensor) -> tuple:
    return tuple(int(x) for x in ids)


def _pool_keys(pool, stage, heldout: bool) -> set:
    rows = pool.heldout_rows(stage) if heldout else pool.rows(stage)
    return {_rows_key(row.input_ids) for row in rows}


def _draw(sampler, batches=200, size=32) -> list:
    records = []
    for _ in range(batches):
        batch = sampler.get_batch(size)
        for row in range(batch.batch_size):
            n = int(batch.attention_mask[row].sum())
            records.append({
                "stage": str(batch.stages[row]),
                "role": batch.source_roles[row],
                "tool": bool(batch.tool_rows[row]),
                "ids": _rows_key(batch.input_ids[row, :n]),
            })
    return records


def test_tool_pass_stage_is_80_new_tool_rows_and_20_old_dsl_replay(pool):
    mix = StageMix(new_pct=0.8, replay_pct=0.2, tool_fraction=1.0, replay_stages=REPLAY)
    sampler = _sampler(pool, {"bundle.B.2.tool": mix}, stage="bundle.B.2.tool",
                       bundles={"bundle.B.2.tool": ["2.3"]})
    records = _draw(sampler)
    n = len(records)
    new = [r for r in records if r["role"] == "current"]
    replay = [r for r in records if r["role"] == "review"]
    assert len(new) + len(replay) == n == 6400
    share = len(new) / n
    # Binomial sd at p=0.8, n=6400 is 0.005; the bound is 4 sd.
    assert abs(share - 0.8) < 0.02, share
    # The new slice is tool rows of 2.3 only, all from its training rows.
    train_keys = _pool_keys(pool, "2.3", heldout=False)
    held_keys = _pool_keys(pool, "2.3", heldout=True)
    assert all(r["tool"] and r["stage"] == "2.3" and r["ids"] in train_keys for r in new)
    assert not any(r["ids"] in held_keys for r in records)
    # The replay slice is DSL rows of the stage's replay window, spread over all of it.
    assert all(not r["tool"] and r["stage"] in REPLAY for r in replay)
    assert set(collections.Counter(r["stage"] for r in replay)) == set(REPLAY)


def test_practical_mix_has_no_replay(pool):
    mix = StageMix(new_pct=1.0, tool_fraction=1.0)
    sampler = _sampler(pool, {"bundle.B.2.tool": mix}, stage="bundle.B.2.tool",
                       bundles={"bundle.B.2.tool": ["2.3"]})
    records = _draw(sampler, batches=60)
    assert {r["role"] for r in records} == {"current"}
    assert all(r["tool"] for r in records)


def test_sibling_stage_mixes_tool_and_dsl_forms_and_members_without_rows_train_dsl(pool):
    mix = StageMix(new_pct=0.8, replay_pct=0.2, tool_fraction=0.5, replay_stages=REPLAY)
    stage = "bundle.B.16.siblings"
    sampler = _sampler(pool, {stage: mix}, stage=stage, bundles={stage: ["16.9", "16.4"]})
    records = _draw(sampler)
    new = [r for r in records if r["role"] == "current"]
    by_member = collections.defaultdict(list)
    for r in new:
        by_member[r["stage"]].append(r["tool"])
    # Exact quota: floor(0.5 * n) tool rows of the member with rows.
    assert sum(by_member["16.9"]) == len(by_member["16.9"]) // 2
    # 16.4 has no admitted rows: DSL only (policy report).
    assert by_member["16.4"] and not any(by_member["16.4"])
    assert abs(len(new) / len(records) - 0.8) < 0.02


def test_tool_only_stage_never_falls_back_to_dsl(pool):
    mix = StageMix(new_pct=0.8, replay_pct=0.2, tool_fraction=1.0, replay_stages=REPLAY)
    stage = "bundle.B.2.tool"
    sampler = _sampler(pool, {stage: mix}, stage=stage, bundles={stage: ["2.3", "2.4"]})
    with pytest.raises(ValueError, match="tool-only stage bundle.B.2.tool"):
        sampler.get_batch(32)


class FakeWebText:
    """An auxiliary source: fixed-length text rows, deterministic."""

    def __init__(self):
        self.drawn = 0

    def get_sample(self):
        self.drawn += 1
        ids = torch.arange(1, 17) + self.drawn % 7
        return {"input_ids": ids, "attention_mask": torch.ones(16, dtype=torch.long),
                "labels": ids.clone(), "source_name": "fineweb_edu", "source_role": "educational_prose",
                "problem_type": "fineweb_edu", "category": "auxiliary"}

    def state_dict(self):
        return {"drawn": self.drawn}

    def load_state_dict(self, state):
        self.drawn = int(state["drawn"])

    def set_weights(self, weights):
        return None


def test_recovery_stage_mixes_web_text_at_its_share(pool):
    mix = StageMix(new_pct=0.25, web_text_pct=0.75, tool_fraction=0.5)
    stage = "bundle.C.recovery"
    sampler = _sampler(pool, {stage: mix}, stage=stage, bundles={stage: ["2.3", "16.9", "3.1"]},
                       aux=FakeWebText())
    records = _draw(sampler)
    web = sum(r["role"] == "educational_prose" for r in records)
    assert abs(web / len(records) - 0.75) < 0.02
    assert not any(r["role"] == "review" for r in records)


def test_unmixed_stage_draws_are_unchanged_by_the_pool_and_other_stages_mixes(pool):
    """A Phase A stage (no mix) draws the same categories and stages with the
    pool loaded and another stage mixed as with no pool at all."""
    def run(with_pool: bool):
        config = SamplerConfig(
            adaptive_weights=False,
            tool_pool=pool if with_pool else None,
            stage_mixes={"bundle.B.2.tool": StageMix(new_pct=1.0, tool_fraction=1.0)} if with_pool else {},
        )
        sampler = CurriculumSampler(fx.FakeShardManager(seed=5), current_stage="3.9", config=config, seed=5)
        return [(str(s), b.current_count, b.review_count)
                for b in (sampler.get_batch(32) for _ in range(20)) for s in b.stages]

    assert run(True) == run(False)


def test_heldout_batch_is_held_out_rows_at_the_stage_channel_shares(pool):
    tool_only = StageMix(new_pct=0.8, replay_pct=0.2, tool_fraction=1.0, replay_stages=REPLAY)
    sibling = StageMix(new_pct=0.8, replay_pct=0.2, tool_fraction=0.5, replay_stages=REPLAY)
    sampler = _sampler(pool, {"bundle.B.2.tool": tool_only, "bundle.B.16.siblings": sibling},
                       stage="bundle.B.2.tool",
                       bundles={"bundle.B.2.tool": ["2.3"], "bundle.B.16.siblings": ["16.9", "16.4"]})
    before = sampler.state_dict()
    batch = sampler.get_heldout_batch("bundle.B.2.tool", ["2.3"], 20, eval_seed=77)
    held = _pool_keys(pool, "2.3", heldout=True)
    assert batch.tool_count == 20
    for row in range(20):
        n = int(batch.attention_mask[row].sum())
        assert _rows_key(batch.input_ids[row, :n]) in held
    mixed = sampler.get_heldout_batch("bundle.B.16.siblings", ["16.9", "16.4"], 20, eval_seed=77)
    assert mixed.tool_count == 10
    assert sorted(set(map(str, mixed.stages))) == ["16.4", "16.9"]
    # Scoring does not move the training stream.
    after = sampler.state_dict()
    assert after["rng_state"] == before["rng_state"]
    assert after["tool_variants"] == before["tool_variants"]
    # Same seed, same batch.
    again = sampler.get_heldout_batch("bundle.B.2.tool", ["2.3"], 20, eval_seed=77)
    assert torch.equal(again.input_ids, batch.input_ids)


def test_training_and_heldout_rows_split_by_split_key(pool):
    train, heldout = admitted_stage_split(fx.REAL_POOL, MODULUS)
    assert heldout == {"2.3": [3, 5, 9, 11, 12, 13], "16.9": [3]}
    for stage in ("2.3", "16.9"):
        assert {r.seed for r in pool.rows(stage)} == set(train[stage])
        assert {r.seed for r in pool.heldout_rows(stage)} == set(heldout[stage])
        assert all(is_heldout_row(r, MODULUS) == (r["seed"] in heldout[stage]) for r in fx.real_rows(stage))
    unsplit = ToolRecordPool(fx.REAL_POOL, fx.tool_tokenizer(), eos_token_id=EOS_ID)
    assert unsplit.fingerprint != pool.fingerprint
    assert unsplit.total_rows == pool.total_rows + pool.total_heldout_rows


def test_heldout_batch_refuses_a_tool_stage_with_no_heldout_row(pool, tmp_path):
    rows = [r for r in fx.real_rows("2.3") if not is_heldout_row(r, MODULUS)]
    only_train = ToolRecordPool(fx.write_pool(tmp_path / "p", {"2.3": rows}), fx.tool_tokenizer(),
                                eos_token_id=EOS_ID, holdout_modulus=MODULUS)
    mix = StageMix(new_pct=1.0, tool_fraction=1.0)
    sampler = _sampler(only_train, {"bundle.B.2.tool": mix}, stage="bundle.B.2.tool",
                       bundles={"bundle.B.2.tool": ["2.3"]})
    with pytest.raises(ValueError, match="none of its members has a held-out row"):
        sampler.get_heldout_batch("bundle.B.2.tool", ["2.3"], 8, eval_seed=1)


def test_lookback_reviews_only_stages_the_run_scheduled_earlier():
    """At 10.1 the registry walk offers the band-8/9 siblings; a run that
    never schedules them (or schedules them later) must not review them."""
    from olympiad_data.datasets.curriculum_sampler import _get_previous_stages
    from olympiad_data.curriculum.stages import SIBLING_STAGE_IDS

    registry_prev = [str(s) for s in _get_previous_stages("10.1")]
    siblings = [s for s in registry_prev if s in SIBLING_STAGE_IDS]
    assert siblings  # the leak this guards against
    old = [s for s in registry_prev if s not in SIBLING_STAGE_IDS]
    run_order = [*old, "10.1", "bundle.B.8.siblings"]
    positions = {stage: i for i, stage in enumerate(run_order)}
    first = {stage: i for i, stage in enumerate(old)}
    first.update({s: len(run_order) - 1 for s in siblings})
    config = SamplerConfig(adaptive_weights=False, current_weight=0.5, review_weight=0.5,
                           run_stage_positions=positions, member_first_positions=first)
    sampler = CurriculumSampler(fx.FakeShardManager(seed=3), current_stage="10.1", config=config, seed=3)
    reviewed = {str(sampler._select_stage("review")) for _ in range(4000)}
    assert reviewed and not reviewed & set(siblings)
    assert not {str(s) for s in sampler._get_required_stages()} & set(siblings)


class RecordingShardManager(EvalShardManager):
    def __init__(self, seed=0):
        super().__init__(seed)
        self.warmups = []

    def warmup(self, stages, difficulty, priority_stages=None):
        self.warmups.append(([str(s) for s in stages], [str(s) for s in priority_stages or []]))


@pytest.mark.parametrize(("fraction", "member_shard"), [(1.0, False), (0.5, True)])
def test_tool_only_stage_warms_no_dsl_shard_of_its_members(pool, fraction, member_shard):
    mix = StageMix(new_pct=0.8, replay_pct=0.2, tool_fraction=fraction, replay_stages=REPLAY)
    config = SamplerConfig(adaptive_weights=False, tool_pool=pool, tool_variant_missing_stage="report",
                           stage_mixes={"bundle.B.2.tool": mix})
    manager = RecordingShardManager(seed=1)
    sampler = CurriculumSampler(manager, current_stage="bundle.B.2.tool", config=config,
                                bundle_stage_map={"bundle.B.2.tool": ["2.3"]}, seed=1)
    sampler.warmup()
    (stages, priority), = manager.warmups
    assert ("2.3" in stages) is member_shard and ("2.3" in priority) is member_shard
    # The whole replay window is queued although the run-level background
    # limit (default 4) is smaller than the window.
    assert set(REPLAY) <= set(stages) and config.background_warmup_review_limit < len(REPLAY)
