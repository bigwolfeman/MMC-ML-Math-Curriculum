"""Tool variants in the training data path (Spec 02 §7.1.3, P-04 shard rows).

Each test names the clause it checks:

(a) fraction 0 / default config: batches are byte-identical to the data path
    before tool variants existed. The digests below were computed with
    `_tool_variant_fixtures` on commit d231276 (unmodified sampler, batcher and
    weighter) and are compared, not recomputed.
(b) fraction f: the tool share of each stage's current slice is exactly
    floor(f * n) after n draws, review/preview carry no tool rows, the
    sampler's own category/stage draws are unchanged, and every tool row is a
    pool record tokenized as-is with the question masked.
(d) a tool row over 512 tokens reaches the batch whole, through fixed batches
    and through the token-budget batcher.
(e) misconfiguration raises: fraction > 0 without a pool, a pool without a
    fraction, a tokenizer without the tool tokens, a pool admitted under
    another tokenizer, a stage without rows, a resume that changes the pool.

The weight clause (c) is in tests/training/test_tool_variant_weights.py.
"""
from __future__ import annotations

import copy
import math

import pytest
import torch

import _tool_variant_fixtures as fx
from olympiad_data.datasets.batching import DynamicBatchingConfig, collate_records
from olympiad_data.datasets.tool_variants import (
    TOOL_SOURCE_NAME,
    ToolRecordPool,
    ToolVariantConfig,
    require_tool_tokens,
    tool_fraction,
)

# Computed on d231276 before the change; see the module docstring.
GOLDEN_FIXED = "4e055a5050a61fff7596d5ddc8cf97cb40bb6aa6c940cac43959b743dede9410"
GOLDEN_DYNAMIC = "2cea97ad2dd3943830473b7520525e24b0f3a096f83219aa4e7951e5f8ff33d4"
GOLDEN_WEIGHTS = "43d62b6671967b167bd4d91175604ce8e4fb49530bf9ec04d261c75e2e8a3814"

EOS_ID = 0  # <|endoftext|> in SmolLM2 and StarCoder2


def _pool(path=None, **kwargs) -> ToolRecordPool:
    return ToolRecordPool(path or fx.REAL_POOL, fx.tool_tokenizer(), eos_token_id=EOS_ID, **kwargs)


def _tool_sampler(fraction: float, pool: ToolRecordPool, *, stage: str = "2.3",
                  dynamic: bool = False, policy: str = "error", seed: int = 7, **overrides):
    config = fx.default_sampler_config(
        dynamic=dynamic,
        tool_variant_fraction=fraction,
        tool_pool=pool if fraction > 0 else None,
        tool_variant_missing_stage=policy,
        **overrides,
    )
    return fx.make_sampler(config, seed=seed, stage=stage)


def _content(batch, row):
    n = int(batch.attention_mask[row].sum())
    return batch.input_ids[row, :n], batch.labels[row, :n]


# ---------------------------------------------------------------------------
# (a) fraction 0 is the old data path, byte for byte
# ---------------------------------------------------------------------------

def test_default_config_batches_match_the_pre_change_golden():
    assert fx.fixed_stream_digest(fx.default_sampler_config()) == GOLDEN_FIXED
    assert fx.dynamic_stream_digest(fx.default_sampler_config(dynamic=True)) == GOLDEN_DYNAMIC
    assert fx.weighter_digest() == GOLDEN_WEIGHTS


def test_explicit_fraction_zero_matches_the_pre_change_golden():
    zero = dict(tool_variant_fraction=0.0, tool_pool=None, tool_variant_missing_stage="report")
    assert fx.fixed_stream_digest(fx.default_sampler_config(**zero)) == GOLDEN_FIXED
    assert fx.dynamic_stream_digest(fx.default_sampler_config(dynamic=True, **zero)) == GOLDEN_DYNAMIC


def test_fraction_zero_batches_carry_no_channel_field():
    batch = fx.make_sampler(fx.default_sampler_config()).get_batch(16)
    assert batch.tool_rows is None and batch.tool_count == 0


# ---------------------------------------------------------------------------
# (b) the tool share of the current slice, and what a tool row is
# ---------------------------------------------------------------------------

def _expected_rows(stage: str) -> dict:
    """tokenized ids -> admitted row, tokenized here, independently of the pool."""
    tokenizer = fx.tool_tokenizer()
    return {
        tuple(tokenizer(row["record"], add_special_tokens=True)["input_ids"]): row
        for row in fx.real_rows(stage)
    }


def _pool_covering_neighbours(tmp_path):
    """Rows for 2.3 AND every review/preview stage of 2.3 (relabelled copies),
    so a sampler that drew tool rows outside the current slice would find some."""
    from olympiad_data.datasets.curriculum_sampler import _get_next_stage, _get_previous_stages

    rows = fx.real_rows("2.3")
    others = [str(s) for s in _get_previous_stages("2.3")] + [str(_get_next_stage("2.3"))]
    stages = {"2.3": rows, **{s: [dict(r, stage=s) for r in rows] for s in others}}
    return _pool(fx.write_pool(tmp_path / "pool", stages))


@pytest.mark.parametrize("fraction", [0.2, 0.35])
def test_current_slice_tool_share_is_exactly_the_quota(fraction, tmp_path):
    sampler = _tool_sampler(fraction, _pool_covering_neighbours(tmp_path))
    batches = [sampler.get_batch(32) for _ in range(40)]
    n_current = tools = 0
    for batch in batches:
        names, roles = batch.source_names, batch.source_roles
        assert batch.tool_rows.tolist() == [name == TOOL_SOURCE_NAME for name in names]
        assert batch.tool_count == int(batch.tool_rows.sum())
        for row, (name, role) in enumerate(zip(names, roles)):
            if name == TOOL_SOURCE_NAME:
                assert role == "current", "a tool row outside the current slice"
            if role == "current":
                assert str(batch.stages[row]) == "2.3"
                n_current += 1
                tools += name == TOOL_SOURCE_NAME
    assert n_current > 500
    assert sum(r != "current" for b in batches for r in b.source_roles) > 200
    # Exact quota: floor(f * n); so |share - f| < 1/n and DSL share >= 1 - f.
    assert tools == math.floor(tool_fraction(fraction) * n_current)
    assert abs(tools / n_current - fraction) < 1.0 / n_current
    assert sampler.tool_variant_stats()["tool_rows"] == {"2.3": tools}


def test_every_tool_row_is_a_pool_record_tokenized_as_is():
    expected = _expected_rows("2.3")
    tool_open = fx.tool_tokenizer().get_vocab()["<|tool|>"]
    sampler = _tool_sampler(0.5, _pool())
    seen = set()
    for _ in range(20):
        batch = sampler.get_batch(32)
        for row in torch.nonzero(batch.tool_rows).flatten().tolist():
            ids, labels = _content(batch, row)
            key = tuple(ids.tolist())
            assert key in expected, "tool row is not a pool record tokenized as-is"
            admitted = expected[key]
            assert len(key) == admitted["tokens"]
            assert batch.problem_types[row] == admitted["lane"]
            start = key.index(tool_open)
            assert torch.all(labels[:start] == -100), "question tokens must be masked"
            assert torch.equal(labels[start:], ids[start:]), "tool block through EOS is supervised"
            assert key[-1] == EOS_ID
            seen.add(key)
    assert len(seen) >= 8, "row choice should spread over the stage's rows"


def test_tool_rows_leave_the_samplers_own_draws_unchanged():
    base = fx.make_sampler(fx.default_sampler_config(), seed=7, stage="2.3")
    tool = _tool_sampler(0.3, _pool())
    for _ in range(10):
        a, b = base.get_batch(32), tool.get_batch(32)
        assert [str(s) for s in a.stages] == [str(s) for s in b.stages]
        assert a.source_roles == b.source_roles
    assert base._rng.getstate() == tool._rng.getstate()


def test_resume_continues_the_exact_tool_stream(tmp_path):
    pool = _pool()
    live = _tool_sampler(0.25, pool)
    for _ in range(5):
        live.get_batch(32)
    state = copy.deepcopy(live.state_dict())
    expected = [live.get_batch(32) for _ in range(5)]
    resumed = _tool_sampler(0.25, pool)
    resumed.load_state_dict(state)
    for want in expected:
        got = resumed.get_batch(32)
        assert torch.equal(got.input_ids, want.input_ids)
        assert torch.equal(got.labels, want.labels)
        assert torch.equal(got.tool_rows, want.tool_rows)


# ---------------------------------------------------------------------------
# (d) long tool rows reach the batch whole
# ---------------------------------------------------------------------------

def _long_pool(tmp_path):
    row = fx.long_python_row()
    assert row["tokens"] > 512
    return _pool(fx.write_pool(tmp_path / "pool", {"2.3": [row]})), row


def _assert_long_row_whole(batch, row):
    record_ids = fx.tool_tokenizer()(row["record"], add_special_tokens=True)["input_ids"]
    hits = torch.nonzero(batch.tool_rows).flatten().tolist()
    assert hits, "expected at least one tool row"
    for index in hits:
        ids, labels = _content(batch, index)
        assert ids.shape[0] == row["tokens"] > 512
        assert ids.tolist() == record_ids
        assert labels[-1].item() == EOS_ID


def test_long_tool_row_passes_whole_through_fixed_batches(tmp_path):
    pool, row = _long_pool(tmp_path)
    sampler = _tool_sampler(0.5, pool)
    batch = sampler.get_batch(16)
    assert batch.input_ids.shape[1] >= row["tokens"]
    _assert_long_row_whole(batch, row)


def test_long_tool_row_passes_whole_through_the_token_budget_batcher(tmp_path):
    pool, row = _long_pool(tmp_path)
    dynamic = DynamicBatchingConfig(enabled=True, max_tokens=4096, window_records=64)
    sampler = _tool_sampler(0.5, pool, dynamic_batching=dynamic)
    sampler.set_loss_mass_fn(fx.count_mass_any)
    found = False
    for _ in range(30):
        batch = sampler.next_training_batch(32)
        assert batch.input_ids.shape[0] * batch.input_ids.shape[1] <= 4096
        if batch.tool_count:
            _assert_long_row_whole(batch, row)
            found = True
    assert found, "no batch carried the long tool row"


def test_batcher_weighs_tool_rows_with_the_tool_channel(tmp_path):
    """The batcher's loss mass must see the channel, or its loss_scale would
    weigh a tool row's answer at answer_weight (Spec 02 §7.2)."""
    calls = []

    def mass(labels, tool=False):
        calls.append((tuple(labels.tolist()), tool))
        return fx.count_mass(labels)

    dynamic = DynamicBatchingConfig(enabled=True, max_tokens=4096, window_records=128)
    sampler = _tool_sampler(0.3, _pool(), dynamic_batching=dynamic)
    sampler.set_loss_mass_fn(mass)
    batches = [sampler.next_training_batch(32) for _ in range(4)]
    tool_labels = {
        tuple(_content(b, i)[1].tolist())
        for b in batches for i in torch.nonzero(b.tool_rows).flatten().tolist()
    }
    assert tool_labels
    flagged = {labels for labels, tool in calls if tool}
    assert tool_labels <= flagged
    assert all(not tool for labels, tool in calls if labels not in flagged)


def test_token_budget_below_the_longest_tool_row_raises_instead_of_dropping(tmp_path):
    pool, row = _long_pool(tmp_path)
    dynamic = DynamicBatchingConfig(enabled=True, max_tokens=2048, window_records=64)
    sampler = _tool_sampler(0.5, pool, dynamic_batching=dynamic)
    sampler.set_loss_mass_fn(fx.count_mass_any)
    with pytest.raises(ValueError, match="exceeds dynamic_batching.max_tokens"):
        sampler.next_training_batch(32)


# ---------------------------------------------------------------------------
# (e) misconfiguration raises
# ---------------------------------------------------------------------------

def test_config_needs_a_pool_for_a_nonzero_fraction():
    with pytest.raises(ValueError, match="needs tool_pool_dir"):
        ToolVariantConfig(fraction=0.2)
    with pytest.raises(ValueError, match="tool_variant_fraction=0"):
        ToolVariantConfig(fraction=0.0, pool_dir="/somewhere")
    with pytest.raises(ValueError, match=r"\[0, 1\)"):
        ToolVariantConfig(fraction=1.0, pool_dir="/somewhere")
    with pytest.raises(ValueError, match="missing_stage"):
        ToolVariantConfig(fraction=0.2, pool_dir="/p", missing_stage="ignore")
    assert not ToolVariantConfig.from_flat_config({}).enabled
    with pytest.raises(ValueError, match="needs a tool_pool"):
        fx.default_sampler_config(tool_variant_fraction=0.2)
    with pytest.raises(ValueError, match="fraction is 0"):
        fx.default_sampler_config(tool_pool=_pool())


@pytest.mark.parametrize("name", [fx.SMOLLM2, "bigcode/starcoder2-15b"])
def test_trainer_tokenizers_without_tool_tokens_raise(name):
    tokenizer = fx.plain_tokenizer(name)
    with pytest.raises(ValueError, match="P-01"):
        require_tool_tokens(tokenizer)
    with pytest.raises(ValueError, match="P-01"):
        ToolRecordPool(fx.REAL_POOL, tokenizer, eos_token_id=EOS_ID)


def test_pool_admitted_under_another_tokenizer_raises(tmp_path):
    rows = fx.real_rows("2.3")
    rows[3] = dict(rows[3], tokens=rows[3]["tokens"] + 1)
    with pytest.raises(ValueError, match="different tokenizer"):
        _pool(fx.write_pool(tmp_path / "pool", {"2.3": rows}))


def test_malformed_pools_raise(tmp_path):
    with pytest.raises(FileNotFoundError, match="manifest"):
        _pool(tmp_path / "absent")
    rows = fx.real_rows("2.3")
    with pytest.raises(ValueError, match="channel"):
        _pool(fx.write_pool(tmp_path / "a", {"2.3": [dict(rows[0], channel="dsl")]}))
    with pytest.raises(ValueError, match="file 2.4.jsonl"):
        _pool(fx.write_pool(tmp_path / "b", {"2.4": rows[:1]}))
    with pytest.raises(ValueError, match="end with"):
        cut = dict(rows[0], record=rows[0]["record"][: -len("<|endoftext|>")])
        _pool(fx.write_pool(tmp_path / "c", {"2.3": [cut]}))
    with pytest.raises(ValueError, match="trainer's EOS"):
        ToolRecordPool(fx.REAL_POOL, fx.tool_tokenizer(), eos_token_id=5)


def test_stage_without_rows_raises_under_the_error_policy():
    sampler = _tool_sampler(0.2, _pool(), stage="2.4")
    with pytest.raises(ValueError, match="no admitted rows"):
        sampler.get_batch(8)


def test_stage_without_rows_is_reported_under_the_report_policy(caplog):
    sampler = _tool_sampler(0.2, _pool(), stage="2.4", policy="report")
    with caplog.at_level("WARNING"):
        batch = sampler.get_batch(32)
    assert batch.tool_count == 0
    assert "no admitted rows" in caplog.text
    stats = sampler.tool_variant_stats()
    assert stats["missing_stage_draws"]["2.4"] == batch.current_count > 0


def test_resume_across_a_changed_pool_or_fraction_raises(tmp_path):
    live = _tool_sampler(0.2, _pool())
    live.get_batch(8)
    state = live.state_dict()
    other_pool = _pool(fx.write_pool(tmp_path / "pool", {"2.3": fx.real_rows("2.3")[:5]}))
    with pytest.raises(ValueError, match="tool pool changed"):
        _tool_sampler(0.2, other_pool).load_state_dict(state)
    with pytest.raises(ValueError, match="fraction changed"):
        _tool_sampler(0.3, _pool()).load_state_dict(state)
    with pytest.raises(ValueError, match="tool_variant_fraction is 0"):
        fx.make_sampler(fx.default_sampler_config(), stage="2.3").load_state_dict(state)


def test_get_sample_refuses_to_bypass_the_mixing():
    with pytest.raises(RuntimeError, match="tool-variant"):
        _tool_sampler(0.2, _pool()).get_sample()


def test_collate_rejects_records_without_a_channel_when_channel_aware():
    record = {"input_ids": torch.ones(3, dtype=torch.long), "attention_mask": torch.ones(3, dtype=torch.long),
              "labels": torch.ones(3, dtype=torch.long), "stage": "2.3", "problem_type": "t",
              "category": "current", "source_name": "olympiad", "source_role": "current"}
    assert "tool_rows" not in collate_records([record], pad_token_id=0)
    with pytest.raises(ValueError, match="unknown channel"):
        collate_records([record], pad_token_id=0, channel_aware=True)
