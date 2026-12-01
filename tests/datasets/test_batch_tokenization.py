"""Regression guard for ShardManager._tokenize_batch.

The batched shard-generation fast path must stay bit-identical to calling
_tokenize per problem. This test covers scratch-boundary detection, EOS append,
and label masking without depending on a heavyweight tokenizer fixture.
"""
from __future__ import annotations

from types import SimpleNamespace

import torch

from olympiad_data.datasets.shard_manager import ShardConfig, ShardManager


class BatchCapableTokenizer:
    """Deterministic stub mirroring an HF fast tokenizer's str/list call shape."""

    pad_token_id = 0
    eos_token_id = 99

    def _encode_one(self, text: str) -> dict:
        input_ids = [(ord(ch) % 50) + 1 for ch in text]
        return {
            "input_ids": input_ids,
            "offset_mapping": [(i, i + 1) for i in range(len(input_ids))],
        }

    def __call__(
        self,
        text,
        return_tensors=None,
        return_offsets_mapping=True,
        add_special_tokens=True,
    ):
        if isinstance(text, (list, tuple)):
            encodings = [self._encode_one(item) for item in text]
            return {
                "input_ids": [encoding["input_ids"] for encoding in encodings],
                "offset_mapping": [encoding["offset_mapping"] for encoding in encodings],
            }
        return self._encode_one(text)


def _fmt(text: str, scratch_start_idx: int) -> SimpleNamespace:
    return SimpleNamespace(text=text, scratch_start_idx=scratch_start_idx)


def _make_manager() -> ShardManager:
    return ShardManager(
        tokenizer=BatchCapableTokenizer(),
        word_spinner=SimpleNamespace(),
        formatter=SimpleNamespace(),
        config=ShardConfig(shard_size=8, max_seq_len=512),
        seed=42,
    )


FIXTURES = [
    _fmt("Q: 2+2?\n<|S|>\n4", 8),
    _fmt("no question here", 0),
    _fmt("all input masked", 999),
    _fmt("x" * 200 + "\n<|S|>\n" + "y" * 200, 201),
    _fmt("a", 0),
    _fmt("ends with eos char" + chr(99 % 50 + 1), 5),
    _fmt("boundary exactly here", 21),
    _fmt("qqqq<|S|>ssss", 4),
]


def test_tokenize_batch_matches_per_sample():
    mgr = _make_manager()
    per_sample = [mgr._tokenize(formatted) for formatted in FIXTURES]
    batched = mgr._tokenize_batch(FIXTURES)

    assert len(batched) == len(per_sample) == len(FIXTURES)
    for sample_idx, (expected, actual) in enumerate(zip(per_sample, batched)):
        for key in ("input_ids", "attention_mask", "labels"):
            assert torch.equal(expected[key], actual[key]), (
                f"sample {sample_idx} field {key} diverged:\n"
                f"per   ={expected[key].tolist()}\n"
                f"batch ={actual[key].tolist()}"
            )


def test_tokenize_batch_empty_returns_empty():
    assert _make_manager()._tokenize_batch([]) == []


def test_tokenize_batch_labels_mask_question_prefix():
    mgr = _make_manager()
    (out,) = mgr._tokenize_batch([_fmt("Q?\n<|S|>\nA", 3)])
    labels = out["labels"].tolist()

    assert labels[:3] == [-100, -100, -100]
    assert all(value != -100 for value in labels[3:])
