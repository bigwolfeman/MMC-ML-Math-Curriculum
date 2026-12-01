"""Contract tests for token-budget batching (olympiad_data/datasets/batching.py).

Each test names the clause of the contract it checks. The sampler-level tests
drive the real CurriculumSampler over a fake shard manager whose record lengths
differ 10x between stages, so a batcher that favoured short stages, dropped or
repeated records, or broke the budget would fail here.
"""
from __future__ import annotations

import random
from collections import Counter

import pytest
import torch

from olympiad_data.datasets.batching import (
    DynamicBatchingConfig,
    TokenBudgetPlan,
    WindowedTokenBudgetBatcher,
    collate_records,
)
from olympiad_data.datasets.curriculum_sampler import CurriculumSampler, SamplerConfig
from olympiad_data.training.checkpoint_io import atomic_torch_save, load_training_checkpoint


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _record(uid: int, length: int, stage: str = "s", category: str = "current") -> dict:
    ids = torch.full((length,), uid % 50_000 + 1, dtype=torch.long)
    labels = ids.clone()
    labels[: max(1, length // 3)] = -100
    return {
        "input_ids": ids,
        "attention_mask": torch.ones(length, dtype=torch.long),
        "labels": labels,
        "stage": stage,
        "problem_type": "t",
        "category": category,
        "source_name": "olympiad",
        "source_role": category,
        "uid": uid,
    }


def _lengths(seed: int, lo: int, hi: int, n: int) -> list:
    rng = random.Random(seed)
    return [rng.randint(lo, hi) for _ in range(n)]


def _count_mass(labels: torch.Tensor) -> float:
    return float((labels[1:] != -100).sum().item())


class _Stream:
    """draw(n) over a fixed length list; records carry a unique uid."""

    def __init__(self, lengths):
        self.lengths = list(lengths)
        self.cursor = 0

    def draw(self, n):
        out = [_record(self.cursor + i, self.lengths[self.cursor + i]) for i in range(n)]
        self.cursor += n
        return out


def _config(**overrides) -> DynamicBatchingConfig:
    base = dict(enabled=True, max_tokens=4096, window_records=256, length_quantum=1)
    base.update(overrides)
    return DynamicBatchingConfig(**base)


class _VariableLengthShardManager:
    """Fake ShardManager: stage `s<k>` emits records of mean length ~ 8*(k+1).

    Rows are right-padded to a common width like real shards, so the sampler's
    shard-padding strip is exercised. Its RNG state round-trips through
    state_dict so a resumed sampler draws the same records.
    """

    pad_token_id = 0

    def __init__(self, seed: int = 0):
        self.rng = random.Random(seed)
        self.uid = 0

    def ensure_stages(self, stages, difficulty):
        return None

    def warmup(self, stages, difficulty, priority_stages=None):
        return None

    def get_batch(self, stage, count):
        k = int(str(stage).split(".")[-1]) if "." in str(stage) else 1
        width = 16 * (k + 1) + 8
        ids = torch.zeros(count, width, dtype=torch.long)
        mask = torch.zeros_like(ids)
        labels = torch.full_like(ids, -100)
        for row in range(count):
            n = self.rng.randint(4 * (k + 1), min(width, 12 * (k + 1)))
            self.uid += 1
            ids[row, :n] = self.uid
            mask[row, :n] = 1
            labels[row, 2:n] = ids[row, 2:n]
        return {"input_ids": ids, "attention_mask": mask, "labels": labels,
                "problem_types": [str(stage)] * count}

    def state_dict(self):
        return {"rng": self.rng.getstate(), "uid": self.uid}

    def load_state_dict(self, state, hot_stages=None):
        r = state["rng"]
        self.rng.setstate((r[0], tuple(r[1]), r[2]))
        self.uid = int(state["uid"])
        return {}

    def restore_live_state(self, state):
        return self.load_state_dict(state)


def _sampler(dynamic: DynamicBatchingConfig | None, seed: int = 3, stage: str = "3.9"):
    manager = _VariableLengthShardManager(seed=seed)
    config = SamplerConfig(adaptive_weights=False, disable_preview=False,
                           current_weight=0.6, review_weight=0.25, preview_weight=0.15,
                           dynamic_batching=dynamic or DynamicBatchingConfig())
    sampler = CurriculumSampler(manager, current_stage=stage, config=config, seed=seed)
    if dynamic is not None and dynamic.enabled:
        sampler.set_loss_mass_fn(_count_mass)
    return sampler


def _rows(batch):
    """Per-row (stage, first token, length) triples, a content key per record."""
    lengths = batch.attention_mask.sum(dim=1).tolist()
    return [(str(s), int(batch.input_ids[i, 0]), int(n))
            for i, (s, n) in enumerate(zip(batch.stages, lengths))]


# ---------------------------------------------------------------------------
# plan: budget, partition, errors
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("quantum,cap,multiple", [(1, None, 1), (16, None, 1), (64, 40, 8), (256, None, 4)])
def test_plan_respects_budget_and_partitions_every_index_once(quantum, cap, multiple):
    rng = random.Random(1)
    lengths = [rng.choice([rng.randint(5, 120), rng.randint(120, 500), rng.randint(500, 900)])
               for _ in range(3000)]
    plan = TokenBudgetPlan(max_tokens=8192, length_quantum=quantum,
                           max_batch_size=cap, batch_size_multiple=multiple)
    batches = plan.split(lengths, random.Random(2))
    flat = [i for b in batches for i in b]
    assert sorted(flat) == list(range(len(lengths)))
    for b in batches:
        assert b, "empty batch"
        assert plan.batch_cost([lengths[i] for i in b]) <= 8192
        if cap is not None:
            assert len(b) <= cap
    # batch_size_multiple holds except where the rule allows it to break.
    cut = plan.cut(lengths)
    for b in cut[:-1]:
        t = plan.padded_length(max(lengths[i] for i in b))
        if multiple * t <= 8192:
            assert len(b) % multiple == 0, (len(b), t)


def test_plan_greedy_batches_are_full():
    """A closed batch could not take its successor: no needless small batches."""
    rng = random.Random(4)
    lengths = [rng.randint(3, 700) for _ in range(2000)]
    plan = TokenBudgetPlan(max_tokens=6000, length_quantum=1)
    cut = plan.cut(lengths)
    for b, nxt in zip(cut, cut[1:]):
        grown = [lengths[i] for i in b] + [lengths[nxt[0]]]
        assert plan.batch_cost(grown) > 6000


def test_record_longer_than_budget_raises_instead_of_dropping():
    plan = TokenBudgetPlan(max_tokens=1000, length_quantum=256)
    with pytest.raises(ValueError, match="never dropped"):
        plan.split([100, 900, 200], random.Random(0))  # 900 pads to 1024 > 1000


def test_config_rejects_unknown_keys_and_bad_values():
    with pytest.raises(ValueError, match="unknown dynamic_batching keys"):
        DynamicBatchingConfig.from_mapping({"enabled": True, "max_token": 10})
    with pytest.raises(ValueError):
        DynamicBatchingConfig(enabled=True, min_fill=1.0)
    assert DynamicBatchingConfig.from_mapping(None).enabled is False


def test_collate_pads_right_with_ignore_labels_and_quantum_width():
    records = [_record(1, 5), _record(2, 9)]
    out = collate_records(records, pad_token_id=7, length_quantum=8)
    assert out["input_ids"].shape == (2, 16)
    assert out["attention_mask"].sum(dim=1).tolist() == [5, 9]
    assert torch.all(out["input_ids"][0, 5:] == 7)
    assert torch.all(out["labels"][0, 5:] == -100)
    assert torch.equal(out["labels"][1, :9], records[1]["labels"])
    assert out["current_count"] == 2 and out["source_roles"] == ["current", "current"]


# ---------------------------------------------------------------------------
# batcher: exactly-once, carry, determinism, loss scale
# ---------------------------------------------------------------------------

def _drive(batcher, stream, batches):
    out = []
    for _ in range(batches):
        out.append(batcher.next_batch("stage", stream.draw))
    return out


def test_every_drawn_record_is_emitted_exactly_once():
    rng = random.Random(5)
    lengths = [rng.choice([rng.randint(4, 40), rng.randint(300, 900)]) for _ in range(40_000)]
    stream = _Stream(lengths)
    batcher = WindowedTokenBudgetBatcher(_config(max_tokens=4096, window_records=512, min_fill=0.5),
                                         seed=0, loss_mass_fn=_count_mass)
    emitted = []
    while stream.cursor + 512 <= len(lengths) or batcher.pending_batches:
        planned = batcher.next_batch("stage", stream.draw)
        for rec in planned.records:
            emitted.append(rec["uid"])
        assert planned.records and sum(1 for _ in planned.records) > 0
        cost = len(planned.records) * max(r["input_ids"].shape[0] for r in planned.records)
        assert cost <= 4096
        if stream.cursor + 512 > len(lengths) and not batcher.pending_batches:
            break
    counts = Counter(emitted)
    assert max(counts.values()) == 1, "a record was emitted twice"
    missing = set(range(stream.cursor)) - set(counts)
    # Only the final window's carry may still be held back.
    assert len(missing) == batcher.carried_records
    assert batcher.carried_records < 4096 // 300 + 1


def test_carried_records_are_emitted_in_the_next_window_and_only_once():
    # 10 short records, then 3 records of 900: the 900s form an underfull
    # last batch (2700 < 0.75 * 4096) and are carried to the next window.
    lengths = [10] * 10 + [900] * 3 + [10] * 13
    stream = _Stream(lengths)
    batcher = WindowedTokenBudgetBatcher(_config(window_records=13, min_fill=0.75),
                                         seed=0, loss_mass_fn=_count_mass)
    first = batcher.next_batch("stage", stream.draw)
    assert {r["uid"] for r in first.records} == set(range(10))
    assert batcher.carried_records == 3 and batcher.pending_batches == 0
    second_window = []
    while True:
        second_window.extend(r["uid"] for r in batcher.next_batch("stage", stream.draw).records)
        if not batcher.pending_batches:
            break
    # Carried once, so the 900s are forced out in window 2 even though their
    # batch is underfull again.
    assert {10, 11, 12} <= set(second_window)
    assert batcher.carried_records == 0


def test_same_seed_same_stream_different_seed_different_order():
    lengths = _lengths(9, 4, 600, 4096)

    def order(seed):
        stream = _Stream(lengths)
        b = WindowedTokenBudgetBatcher(_config(window_records=1024), seed=seed, loss_mass_fn=_count_mass)
        return [tuple(r["uid"] for r in p.records) for p in _drive(b, stream, 30)]

    assert order(1) == order(1)
    assert order(1) != order(2)


def test_loss_scale_is_batch_mass_over_window_mean():
    lengths = _lengths(3, 4, 700, 1024)
    stream = _Stream(lengths)
    batcher = WindowedTokenBudgetBatcher(_config(window_records=1024, min_fill=0.0),
                                         seed=0, loss_mass_fn=_count_mass)
    window = [batcher.next_batch("stage", stream.draw)]
    while batcher.pending_batches:
        window.append(batcher.next_batch("stage", stream.draw))
    masses = [sum(_count_mass(r["labels"]) for r in p.records) for p in window]
    mean_mass = sum(masses) / len(masses)
    for p, m in zip(window, masses):
        assert p.loss_scale == pytest.approx(m / mean_mass, rel=1e-12)
    assert sum(p.loss_scale for p in window) / len(window) == pytest.approx(1.0, rel=1e-12)
    # The point of the scale: every token gets weight 1/mean_mass, whatever
    # its batch. Without it the per-token weight is 1/mass_b, which differs.
    per_token = {round(p.loss_scale / m, 15) for p, m in zip(window, masses)}
    assert len(per_token) == 1
    assert len({round(1.0 / m, 15) for m in masses}) > 1


def test_planning_without_loss_mass_fn_raises():
    batcher = WindowedTokenBudgetBatcher(_config(), seed=0)
    with pytest.raises(RuntimeError, match="loss_mass_fn"):
        batcher.next_batch("stage", _Stream([10] * 256).draw)


def test_stage_change_discards_the_rest_of_the_window():
    stream = _Stream(_lengths(2, 4, 500, 2048))
    batcher = WindowedTokenBudgetBatcher(_config(window_records=512), seed=0, loss_mass_fn=_count_mass)
    first = batcher.next_batch("7.1", stream.draw)
    pending = batcher.pending_batches + 0
    assert pending > 0
    old_uids = {r["uid"] for r in first.records}
    nxt = batcher.next_batch("7.2", stream.draw)
    assert all(r["uid"] >= 512 for r in nxt.records), "old-stage record after the boundary"
    assert batcher.records_discarded == 512 - len(old_uids)


def test_boundary_cut_is_length_neutral():
    """With the shuffle, a window cut at a random batch keeps short and long
    records at the same rate (the carry is off to isolate the shuffle)."""
    rng = random.Random(11)
    kept = Counter()
    seen = Counter()
    batcher = WindowedTokenBudgetBatcher(_config(window_records=512, min_fill=0.0),
                                         seed=4, loss_mass_fn=_count_mass)
    uid = 0
    for window in range(400):
        lengths = [rng.choice([rng.randint(4, 40), rng.randint(200, 800)]) for _ in range(512)]
        stream = _Stream(lengths)
        stream.cursor = 0
        stage = f"w{window}"
        first = batcher.next_batch(stage, stream.draw)
        total = batcher.pending_batches + 1
        cut = rng.randint(1, total)
        emitted = list(first.records)
        for _ in range(cut - 1):
            emitted.extend(batcher.next_batch(stage, stream.draw).records)
        for n in lengths:
            seen["short" if n <= 40 else "long"] += 1
        for r in emitted:
            kept["short" if r["input_ids"].shape[0] <= 40 else "long"] += 1
        uid += 512
    short_rate = kept["short"] / seen["short"]
    long_rate = kept["long"] / seen["long"]
    assert abs(short_rate - long_rate) < 0.03, (short_rate, long_rate)


# ---------------------------------------------------------------------------
# sampler integration: mixing identical, resume exact, off = unchanged
# ---------------------------------------------------------------------------

def test_disabled_next_training_batch_is_get_batch():
    a, b = _sampler(None), _sampler(None)
    for _ in range(5):
        x, y = a.next_training_batch(24), b.get_batch(24)
        assert torch.equal(x.input_ids, y.input_ids) and x.stages == y.stages
        assert x.loss_scale is None


def test_dynamic_batches_carry_the_same_records_as_the_fixed_draw():
    """Same seed: the records of one dynamic window are exactly the records a
    fixed get_batch(window) draws. Mixing, stages and categories cannot drift."""
    window = 1024
    dyn = _sampler(_config(max_tokens=2048, window_records=window, min_fill=0.0))
    fixed = _sampler(None)
    reference = Counter(_rows(fixed.get_batch(window)))
    emitted = Counter()
    categories = Counter()
    first = dyn.next_training_batch(64)
    batches = [first]
    while dyn._batcher.pending_batches:
        batches.append(dyn.next_training_batch(64))
    for batch in batches:
        assert batch.input_ids.shape[0] * batch.input_ids.shape[1] <= 2048
        emitted.update(_rows(batch))
        categories.update({"current": batch.current_count, "review": batch.review_count,
                           "preview": batch.preview_count})
    assert emitted == reference
    ref_batch = _sampler(None).get_batch(window)
    assert categories == Counter({"current": ref_batch.current_count,
                                  "review": ref_batch.review_count,
                                  "preview": ref_batch.preview_count})


def test_stage_mix_over_many_windows_does_not_favour_short_stages():
    """200 windows: per-stage record shares of the emitted stream equal the
    drawn shares (exactly-once) even though stage lengths differ ~10x."""
    dyn = _sampler(_config(max_tokens=2048, window_records=512, min_fill=0.5), stage="3.9")
    drawn = Counter()
    original_draw = dyn.draw_records

    def counting_draw(n):
        records = original_draw(n)
        drawn.update(str(r["stage"]) for r in records)
        return records

    dyn.draw_records = counting_draw
    emitted = Counter()
    while dyn._batcher.windows_drawn < 200 or dyn._batcher.pending_batches:
        batch = dyn.next_training_batch(64)
        emitted.update(str(s) for s in batch.stages)
        if dyn._batcher.windows_drawn >= 200 and not dyn._batcher.pending_batches:
            break
    held = dyn._batcher.carried_records
    assert sum(drawn.values()) - sum(emitted.values()) == held
    assert len(drawn) >= 5
    for stage, n in drawn.items():
        assert abs(emitted[stage] - n) <= held, stage


def test_resume_from_checkpoint_continues_the_exact_stream(tmp_path):
    config = _config(max_tokens=2048, window_records=512, min_fill=0.5)
    live = _sampler(config)
    for _ in range(7):  # stop mid-window
        live.next_training_batch(64)
    assert live._batcher.pending_batches > 0
    path = tmp_path / "ckpt.pt"
    atomic_torch_save({"sampler_state": live.state_dict()}, path)
    restored_state = load_training_checkpoint(path)["sampler_state"]

    resumed = _sampler(config)
    resumed.load_state_dict(restored_state)
    for _ in range(40):  # crosses into new windows
        a, b = live.next_training_batch(64), resumed.next_training_batch(64)
        assert torch.equal(a.input_ids, b.input_ids)
        assert torch.equal(a.labels, b.labels)
        assert a.stages == b.stages and a.loss_scale == b.loss_scale


def test_checkpoint_with_pending_records_refuses_a_fixed_batch_resume():
    live = _sampler(_config(max_tokens=2048, window_records=512))
    live.next_training_batch(64)
    fixed = _sampler(None)
    with pytest.raises(ValueError, match="dynamic_batching is disabled"):
        fixed.load_state_dict(live.state_dict())


def test_resume_with_changed_batching_config_raises():
    live = _sampler(_config(max_tokens=2048, window_records=512))
    live.next_training_batch(64)
    other = _sampler(_config(max_tokens=4096, window_records=512))
    with pytest.raises(ValueError, match="config changed across resume"):
        other.load_state_dict(live.state_dict())
