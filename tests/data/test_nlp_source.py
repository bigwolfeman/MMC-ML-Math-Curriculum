"""Contract + real-shard tests for NLPCorpusSource (OWT continue-pretrain source).

These exercise the actual on-disk MORPH OWT shard. If the shard is absent the
real-shard tests skip (but the pure-contract logic is still covered via a tiny
synthetic shard written to tmp).
"""

import json
import os

import numpy as np
import pytest
import torch

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from olympiad_data.datasets.nlp_source import (  # noqa: E402
    NLPCorpusSource,
    DEFAULT_OWT_DIR,
    NLP_STAGE,
)

VOCAB = 49169  # Olympiad full vocab (StarCoder2-15b + 17 specials)


def _write_synthetic_shard(dirpath, docs, eos_id=0):
    """Write a MORPH-format shard from a list of doc token lists (each incl. EOS)."""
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


# ── synthetic-shard contract tests (always run) ──────────────────────────────

def test_sample_contract_shapes_and_bounds(tmp_path):
    d = str(tmp_path / "syn")
    docs = [list(range(1, 30)) + [0], list(range(100, 180)) + [0], [7, 8, 9, 0]]
    _write_synthetic_shard(d, docs, eos_id=0)
    src = NLPCorpusSource(shard_dir=d, seq_len=16, seed=1, vocab_size=VOCAB)

    for _ in range(10):
        s = src.get_sample()
        assert set(s.keys()) >= {"input_ids", "attention_mask", "labels",
                                 "stage", "problem_type", "category"}
        assert s["input_ids"].shape == (16,)
        assert s["input_ids"].dtype == torch.long
        assert s["attention_mask"].shape == (16,)
        assert torch.all(s["attention_mask"] == 1)
        # NTP contract: labels are the unshifted copy of input_ids.
        assert torch.equal(s["labels"], s["input_ids"])
        assert s["labels"] is not s["input_ids"]  # independent tensor
        assert s["stage"] == NLP_STAGE and s["category"] == "nlp"
        assert int(s["input_ids"].max()) < VOCAB


def test_carry_split_is_contiguous_and_deterministic(tmp_path):
    """Consecutive windows must form one gap-free stream, and same seed → same stream."""
    d = str(tmp_path / "syn2")
    docs = [list(range(1, 50)) + [0], list(range(200, 260)) + [0], list(range(300, 331)) + [0]]
    _write_synthetic_shard(d, docs, eos_id=0)

    a = NLPCorpusSource(shard_dir=d, seq_len=10, seed=42, vocab_size=VOCAB)
    b = NLPCorpusSource(shard_dir=d, seq_len=10, seed=42, vocab_size=VOCAB)
    # Determinism: identical seeds produce identical window streams.
    for _ in range(20):
        assert torch.equal(a.get_sample()["input_ids"], b.get_sample()["input_ids"])

    # Contiguity: a fresh same-seed source's _fill(3*seq_len) equals concat of 3 windows.
    c = NLPCorpusSource(shard_dir=d, seq_len=10, seed=7, vocab_size=VOCAB)
    w = [c.get_sample()["input_ids"] for _ in range(3)]
    concat = torch.cat(w).numpy()
    ref = NLPCorpusSource(shard_dir=d, seq_len=10, seed=7, vocab_size=VOCAB)._fill(30)
    assert np.array_equal(concat, ref)


def test_vocab_mismatch_raises(tmp_path):
    d = str(tmp_path / "syn3")
    _write_synthetic_shard(d, [[1, 2, 500, 0]], eos_id=0)  # id 500 present
    with pytest.raises(ValueError, match="vocab_size"):
        NLPCorpusSource(shard_dir=d, seq_len=4, seed=0, vocab_size=100)


def test_epoch_reshuffle_does_not_crash(tmp_path):
    """Draw far more windows than the shard holds → forces multiple epoch reshuffles."""
    d = str(tmp_path / "syn4")
    _write_synthetic_shard(d, [[1, 2, 3, 0], [4, 5, 0]], eos_id=0)
    src = NLPCorpusSource(shard_dir=d, seq_len=3, seed=0, vocab_size=VOCAB)
    for _ in range(200):
        s = src.get_sample()
        assert s["input_ids"].shape == (3,)
    assert src.stats()["tokens_consumed"] == 200 * 3


def test_stream_snapshots_share_immutable_order_and_survive_reshuffle(tmp_path):
    """Queued checkpoints stay exact without copying the document permutation."""
    d = str(tmp_path / "snapshot")
    _write_synthetic_shard(d, [[1, 2, 0], [3, 4, 0], [5, 6, 0]], eos_id=0)
    src = NLPCorpusSource(shard_dir=d, seq_len=2, seed=11, vocab_size=VOCAB)

    first = src.state_dict()
    second = src.state_dict()
    assert first["order"].data_ptr() == second["order"].data_ptr()
    frozen_order = first["order"].clone()

    # Consume enough documents to cross an epoch and replace the live order.
    for _ in range(10):
        src.get_sample()
    assert torch.equal(first["order"], frozen_order)

    resume_state = src.state_dict()
    expected = [src.get_sample()["input_ids"].clone() for _ in range(8)]
    restored = NLPCorpusSource(shard_dir=d, seq_len=2, seed=11, vocab_size=VOCAB)
    restored.load_state_dict(resume_state)
    actual = [restored.get_sample()["input_ids"] for _ in range(8)]
    assert all(torch.equal(left, right) for left, right in zip(expected, actual, strict=True))


# ── real OWT shard tests (skip if absent) ────────────────────────────────────

owt_missing = not os.path.isdir(DEFAULT_OWT_DIR)


@pytest.mark.skipif(owt_missing, reason="MORPH OWT shard not on disk")
def test_real_owt_decodes_to_text():
    src = NLPCorpusSource(shard_dir=DEFAULT_OWT_DIR, seq_len=128, seed=0, vocab_size=VOCAB)
    s = src.get_sample()
    assert s["input_ids"].shape == (128,)
    assert int(s["input_ids"].max()) < VOCAB
    assert int(s["input_ids"].min()) >= 0
    # Decode with Olympiad's tokenizer → must be non-trivial real text.
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    text = tok.decode([int(x) for x in s["input_ids"]])
    assert isinstance(text, str) and len(text.strip()) > 20


@pytest.mark.skipif(owt_missing, reason="MORPH OWT shard not on disk")
def test_real_owt_full_vocab_bound():
    """The whole point of apples-to-apples: every OWT id must fit Olympiad's vocab."""
    src = NLPCorpusSource(shard_dir=DEFAULT_OWT_DIR, seq_len=256, seed=3, vocab_size=VOCAB)
    hi = 0
    for _ in range(50):
        hi = max(hi, int(src.get_sample()["input_ids"].max()))
    assert hi < VOCAB
