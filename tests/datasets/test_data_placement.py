"""Gates for the Olympiad copy of the hardware-adaptive data placement module
(src/olympiad_data/datasets/data_placement.py — sync twin of MORPH's
morph/training/data_placement.py) and its wiring into NLPCorpusSource.

The full policy/prefetch suite lives in the MORPH repo (tests/test_data_placement.py);
here we gate the copy's core policy + the NLPCorpusSource integration so this repo
stays self-verifying after publication.
"""
from __future__ import annotations

import json

import numpy as np
import pytest
import torch

from olympiad_data.datasets.data_placement import (
    DataRuntimeConfig,
    TokenStore,
    decide_tier,
)
from olympiad_data.datasets.nlp_source import NLPCorpusSource

GB = 1 << 30


@pytest.mark.parametrize(
    "size,budget,p50,placement,want",
    [
        (21 * GB, 54 * GB, 11_200.0, "auto", "ram"),    # HDD, fits → preload
        (200 * GB, 54 * GB, 11_200.0, "auto", "mmap"),  # HDD, too big → mmap (never-OOM)
        (21 * GB, 54 * GB, 60.0, "auto", "mmap"),       # NVMe → mmap
        (200 * GB, 54 * GB, None, "ram", "mmap"),       # forced ram REFUSED over budget
    ],
)
def test_decide_tier(size, budget, p50, placement, want):
    tier, reason = decide_tier(size, budget, p50, placement)
    assert tier == want, reason


def _make_shard(root, n_docs=300, seed=3):
    root.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    lens = rng.integers(5, 90, size=n_docs).astype(np.int32)
    toks = rng.integers(1, 49_000, size=int(lens.sum()), dtype=np.uint16)
    offs = np.zeros(n_docs + 1, dtype=np.int64)
    np.cumsum(lens, out=offs[1:])
    toks[offs[1:] - 1] = 0                    # trailing EOS per doc
    toks.tofile(root / "tokens.u16.bin")
    np.save(root / "doc_offsets.i64.npy", offs)
    np.save(root / "doc_lens.i32.npy", lens)
    (root / "meta.json").write_text(json.dumps({"eos_id": 0, "role": "pretrain_bulk"}))
    return toks


def test_tokenstore_tiers_identical(tmp_path):
    ref = _make_shard(tmp_path / "shard")
    path = str(tmp_path / "shard" / "tokens.u16.bin")
    a = TokenStore(path, runtime=DataRuntimeConfig(placement="ram", probe=False))
    b = TokenStore(path, runtime=DataRuntimeConfig(placement="mmap", probe=False))
    assert (a.tier, b.tier) == ("ram", "mmap")
    assert np.array_equal(a.array, ref) and np.array_equal(b.array, ref)
    b.close()


def _windows(shard_dir, monkeypatch, placement, n=25):
    monkeypatch.setenv("MORPH_DATA_PLACEMENT", placement)
    monkeypatch.setenv("MORPH_DATA_PROBE", "0")
    src = NLPCorpusSource(shard_dir=str(shard_dir), seq_len=64, seed=0)
    return [src.get_sample()["input_ids"] for _ in range(n)]


def test_nlp_source_placement_invariant(tmp_path, monkeypatch, capsys):
    """The emitted window stream must be identical whichever tier backs the blob."""
    _make_shard(tmp_path / "shard")
    ram = _windows(tmp_path / "shard", monkeypatch, "ram")
    mm = _windows(tmp_path / "shard", monkeypatch, "mmap")
    for a, b in zip(ram, mm):
        assert torch.equal(a, b)
    assert "[data]" in capsys.readouterr().out   # placement report printed, never silent
