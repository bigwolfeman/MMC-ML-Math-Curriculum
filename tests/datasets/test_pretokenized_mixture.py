from __future__ import annotations

import json

import numpy as np

from olympiad_data.datasets.pretokenized_mixture import PretokenizedMixtureSource


def _write_shard(path, documents):
    path.mkdir(parents=True)
    lengths = np.asarray([len(document) for document in documents], dtype=np.int32)
    offsets = np.concatenate((np.asarray([0], dtype=np.int64), np.cumsum(lengths, dtype=np.int64)))
    tokens = np.concatenate([np.asarray(document, dtype=np.uint16) for document in documents])
    tokens.tofile(path / "tokens.u16.bin")
    np.save(path / "doc_offsets.i64.npy", offsets)
    np.save(path / "doc_lens.i32.npy", lengths)
    (path / "meta.json").write_text(json.dumps({"eos_id": 0}), encoding="utf-8")


def _source(tmp_path):
    left = tmp_path / "left"
    right = tmp_path / "right"
    _write_shard(left, ([11, 12, 0], [13, 14, 15, 0]))
    _write_shard(right, ([21, 22, 0], [23, 24, 25, 0]))
    return PretokenizedMixtureSource(
        (
            {"name": "left", "path": str(left), "weight": 0.75, "role": "compiler", "seed": 1},
            {"name": "right", "path": str(right), "weight": 0.25, "role": "prose", "seed": 2},
        ),
        seq_len=5,
        seed=7,
        vocab_size=100,
    )


def _signature(sample):
    return sample["source_name"], tuple(sample["input_ids"].tolist())


def test_named_mixture_emits_source_and_tracks_observed_mass(tmp_path):
    source = _source(tmp_path)
    samples = [source.get_sample() for _ in range(2000)]
    left = sum(sample["source_name"] == "left" for sample in samples)
    assert 0.72 < left / len(samples) < 0.78
    assert all(sample["source_role"] in {"compiler", "prose"} for sample in samples)
    stats = source.stats()
    assert stats["left"]["documents"] + stats["right"]["documents"] == 2000
    assert stats["left"]["tokens"] + stats["right"]["tokens"] == 10_000


def test_state_restore_reproduces_exact_next_samples(tmp_path):
    source = _source(tmp_path)
    for _ in range(17):
        source.get_sample()
    state = source.state_dict()
    expected = [_signature(source.get_sample()) for _ in range(40)]

    restored = _source(tmp_path / "restored")
    restored.load_state_dict(state)
    actual = [_signature(restored.get_sample()) for _ in range(40)]
    assert actual == expected


def test_weight_profile_switch_keeps_streams_but_changes_selection(tmp_path):
    source = _source(tmp_path)
    source.set_weights({"left": 0.0, "right": 1.0})
    samples = [source.get_sample() for _ in range(50)]
    assert {sample["source_name"] for sample in samples} == {"right"}
