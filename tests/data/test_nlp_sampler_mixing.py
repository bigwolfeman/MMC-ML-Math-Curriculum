"""CurriculumSampler NLP-mixing tests (continue-pretrain / forgetting-probe path).

Uses a minimal fake ShardManager so we test the mixing/reassembly logic without
building real shards, plus a real NLPCorpusSource over a tiny synthetic shard.
"""

import json
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from olympiad_data.datasets.curriculum_sampler import (  # noqa: E402
    CurriculumSampler,
    SamplerConfig,
)
from olympiad_data.datasets.nlp_source import NLPCorpusSource  # noqa: E402

MATH_LEN = 8
NLP_LEN = 12


def _write_synthetic_shard(dirpath, docs, eos_id=0):
    os.makedirs(dirpath, exist_ok=True)
    flat = np.concatenate([np.asarray(d, dtype=np.uint16) for d in docs])
    flat.tofile(os.path.join(dirpath, "tokens.u16.bin"))
    lens = np.asarray([len(d) for d in docs], dtype=np.int32)
    offsets = np.zeros(len(docs) + 1, dtype=np.int64)
    offsets[1:] = np.cumsum(lens)
    np.save(os.path.join(dirpath, "doc_lens.i32.npy"), lens)
    np.save(os.path.join(dirpath, "doc_offsets.i64.npy"), offsets)
    with open(os.path.join(dirpath, "meta.json"), "w") as f:
        json.dump({"eos_id": eos_id, "n_docs": len(docs), "n_tokens": int(flat.size)}, f)


class FakeShardManager:
    """Minimal stand-in: returns fixed-length math samples with masked question tokens."""

    pad_token_id = 0

    def ensure_stages(self, stages, difficulty):
        pass

    def get_batch(self, stage, count):
        ids = torch.randint(1, 100, (count, MATH_LEN), dtype=torch.long)
        mask = torch.ones(count, MATH_LEN, dtype=torch.long)
        labels = ids.clone()
        labels[:, :3] = -100  # question masked, scratch+answer supervised
        return {
            "input_ids": ids,
            "attention_mask": mask,
            "labels": labels,
            "problem_types": ["math"] * count,
        }

    def get_sample(self, stage):
        b = self.get_batch(stage, 1)
        return {k: (v[0] if isinstance(v, torch.Tensor) else v[0]) for k, v in b.items()}


def _make_nlp_source(tmp_path):
    d = str(tmp_path / "owt_syn")
    docs = [list(range(1, 40)) + [0], list(range(100, 171)) + [0], list(range(300, 322)) + [0]]
    _write_synthetic_shard(d, docs, eos_id=0)
    return NLPCorpusSource(shard_dir=d, seq_len=NLP_LEN, seed=0, vocab_size=49169)


def test_nlp_weight_zero_is_pure_math(tmp_path):
    """Backward-compat: nlp_weight=0 → no NLP samples, unchanged behavior."""
    cfg = SamplerConfig(nlp_source=_make_nlp_source(tmp_path), nlp_weight=0.0)
    sampler = CurriculumSampler(FakeShardManager(), current_stage=1, config=cfg, seed=1)
    batch = sampler.get_batch(64)
    assert batch.nlp_count == 0
    assert "nlp" not in batch.problem_types
    assert batch.current_count + batch.review_count + batch.preview_count == 64


def test_nlp_mixing_counts_and_row_integrity(tmp_path):
    cfg = SamplerConfig(nlp_source=_make_nlp_source(tmp_path), nlp_weight=0.5)
    sampler = CurriculumSampler(FakeShardManager(), current_stage=1, config=cfg, seed=7)
    B = 128
    batch = sampler.get_batch(B)

    # Counts partition the batch.
    assert (batch.nlp_count + batch.current_count
            + batch.review_count + batch.preview_count) == B
    # ~50% NLP with wide tolerance for RNG.
    assert 40 <= batch.nlp_count <= 88, batch.nlp_count
    # Padded to the longest sample (NLP length).
    assert batch.input_ids.shape == (B, NLP_LEN)

    nlp_rows = [i for i, pt in enumerate(batch.problem_types) if pt == "nlp"]
    math_rows = [i for i, pt in enumerate(batch.problem_types) if pt == "math"]
    assert len(nlp_rows) == batch.nlp_count
    assert len(math_rows) == batch.current_count + batch.review_count + batch.preview_count

    for i in nlp_rows:
        # NLP: full-length, fully attended, fully supervised (no -100).
        assert int(batch.attention_mask[i].sum()) == NLP_LEN
        assert torch.equal(batch.labels[i], batch.input_ids[i])
    for i in math_rows:
        # Math: MATH_LEN content, padded to NLP_LEN, question masked.
        assert int(batch.attention_mask[i].sum()) == MATH_LEN
        assert int((batch.labels[i] == -100).sum()) >= 3


def test_nlp_get_sample_single(tmp_path):
    cfg = SamplerConfig(nlp_source=_make_nlp_source(tmp_path), nlp_weight=1.0)
    sampler = CurriculumSampler(FakeShardManager(), current_stage=1, config=cfg, seed=0)
    # nlp_weight=1.0 → every single sample is NLP.
    for _ in range(20):
        s = sampler.get_sample()
        assert s["problem_type"] == "nlp"
        assert s["input_ids"].shape == (NLP_LEN,)
