from __future__ import annotations

import json

import numpy as np
import pytest
import torch

from olympiad_data.vocab.compact_extend import (
    append_texts_to_vocab_map,
    expand_adamw_optimizer_state_vocab_in_memory,
    expand_compact_checkpoint_vocab,
    expand_compact_checkpoint_state_in_memory,
    missing_full_token_ids,
)
from olympiad_data.vocab.compact_tokenizer import load_vocab_map


class TinyTokenizer:
    def __init__(self):
        self.id_to_token = {
            0: "old",
            1: "new",
            2: "custom",
            3: "<s>",
            4: "unused",
        }
        self.token_to_id = {token: idx for idx, token in self.id_to_token.items()}

    def __len__(self):
        return len(self.id_to_token)

    def __call__(self, text: str):
        ids = []
        for piece in text.split():
            ids.append(self.token_to_id[piece])
        return {"input_ids": ids}

    def convert_ids_to_tokens(self, idx: int):
        return self.id_to_token[int(idx)]

    def decode(self, ids):
        return " ".join(self.id_to_token[int(idx)] for idx in ids)


def _write_map(path, *, mapped=(0, 3)):
    path.mkdir(parents=True, exist_ok=True)
    full_to_compact = np.full((5,), -1, dtype=np.int32)
    compact_to_full = np.asarray(mapped, dtype=np.int32)
    for compact_id, full_id in enumerate(compact_to_full.tolist()):
        full_to_compact[full_id] = compact_id
    np.save(path / "full_to_compact.i32.npy", full_to_compact)
    np.save(path / "compact_to_full.i32.npy", compact_to_full)
    np.save(path / "token_counts.i64.npy", np.arange(len(compact_to_full), dtype=np.int64))
    (path / "meta.json").write_text(
        json.dumps({"full_vocab_size": 5, "compact_vocab_size": len(compact_to_full)}),
        encoding="utf-8",
    )


def test_append_texts_to_vocab_map_preserves_existing_compact_ids_and_appends_missing(tmp_path):
    source = tmp_path / "v1"
    out = tmp_path / "v2"
    _write_map(source)

    result = append_texts_to_vocab_map(
        tokenizer=TinyTokenizer(),
        map_dir=source,
        out_dir=out,
        texts=("old new custom",),
        reason="unit test custom prompt words",
    )
    loaded = load_vocab_map(out)

    assert result.old_compact_vocab_size == 2
    assert result.new_compact_vocab_size == 4
    assert [(info.full_id, info.compact_id, info.token) for info in result.appended] == [
        (1, 2, "new"),
        (2, 3, "custom"),
    ]
    assert loaded.full_to_compact[0] == 0
    assert loaded.full_to_compact[3] == 1
    assert loaded.full_to_compact[1] == 2
    assert loaded.full_to_compact[2] == 3
    assert loaded.compact_to_full.tolist() == [0, 3, 1, 2]
    assert np.load(out / "token_counts.i64.npy").shape == (4,)
    assert loaded.meta["append_only_hotfixes"][-1]["reason"] == "unit test custom prompt words"


def test_missing_full_token_ids_reports_only_unmapped_tokens(tmp_path):
    source = tmp_path / "v1"
    _write_map(source, mapped=(0, 1, 3))

    missing = missing_full_token_ids(TinyTokenizer(), source, ("old new custom",))

    assert missing == (2,)


def test_expand_compact_checkpoint_vocab_expands_declared_tables_and_preserves_old_rows(tmp_path):
    checkpoint = tmp_path / "old.pt"
    out = tmp_path / "new.pt"
    state = {
        "embed.weight": torch.tensor([[1.0, 2.0], [3.0, 4.0]]),
        "head.weight": torch.tensor([[5.0], [7.0]]),
        "other.weight": torch.tensor([[11.0], [13.0]]),
    }
    torch.save({"generator_state_dict": state, "global_step": 5}, checkpoint)

    result = expand_compact_checkpoint_vocab(
        checkpoint_path=checkpoint,
        checkpoint_out=out,
        old_vocab_size=2,
        new_vocab_size=4,
        vocab_table_keys=("embed.weight", "head.weight"),
        init="mean",
    )
    loaded = torch.load(out, map_location="cpu", weights_only=False)
    new_state = loaded["generator_state_dict"]

    assert result.expanded_tables == ("embed.weight", "head.weight")
    assert result.skipped_leading_vocab_tensors == ("other.weight",)
    assert new_state["embed.weight"].shape == (4, 2)
    assert new_state["head.weight"].shape == (4, 1)
    assert torch.equal(new_state["embed.weight"][:2], state["embed.weight"])
    assert torch.equal(new_state["head.weight"][:2], state["head.weight"])
    assert torch.equal(new_state["embed.weight"][2:], torch.tensor([[2.0, 3.0], [2.0, 3.0]]))
    assert loaded["compact_vocab_extensions"][-1]["new_vocab_size"] == 4


def test_expand_compact_checkpoint_vocab_requires_declared_table_shapes(tmp_path):
    checkpoint = tmp_path / "old.pt"
    torch.save({"generator_state_dict": {"embed.weight": torch.ones((3, 2))}}, checkpoint)

    with pytest.raises(ValueError, match="expected first dim 2"):
        expand_compact_checkpoint_vocab(
            checkpoint_path=checkpoint,
            checkpoint_out=tmp_path / "new.pt",
            old_vocab_size=2,
            new_vocab_size=4,
            vocab_table_keys=("embed.weight",),
        )


def test_expand_compact_checkpoint_state_in_memory_expands_without_disk_writes(monkeypatch):
    def fail_save(*args, **kwargs):
        raise AssertionError("in-memory checkpoint expansion must not call torch.save")

    monkeypatch.setattr(torch, "save", fail_save)
    state = {
        "embed.weight": torch.tensor([[1.0, 2.0], [3.0, 4.0]]),
        "head.weight": torch.tensor([[5.0], [7.0]]),
        "other.weight": torch.tensor([[11.0], [13.0]]),
    }
    checkpoint = {"generator_state_dict": state, "global_step": 5}
    original_embed = state["embed.weight"].clone()
    original_head = state["head.weight"].clone()

    result = expand_compact_checkpoint_state_in_memory(
        checkpoint,
        old_vocab_size=2,
        new_vocab_size=4,
        vocab_table_keys=("embed.weight", "head.weight"),
        init="mean",
    )

    new_state = checkpoint["generator_state_dict"]
    assert result.checkpoint is checkpoint
    assert result.copied is False
    assert result.expanded_tables == ("embed.weight", "head.weight")
    assert result.skipped_leading_vocab_tensors == ("other.weight",)
    assert new_state["embed.weight"].shape == (4, 2)
    assert new_state["head.weight"].shape == (4, 1)
    assert torch.equal(new_state["embed.weight"][:2], original_embed)
    assert torch.equal(new_state["head.weight"][:2], original_head)
    assert torch.equal(new_state["embed.weight"][2:], torch.tensor([[2.0, 3.0], [2.0, 3.0]]))
    assert checkpoint["compact_vocab_extensions"][-1]["expanded_tables"] == ["embed.weight", "head.weight"]


def test_expand_compact_checkpoint_state_in_memory_can_expand_deep_copy():
    checkpoint = {
        "generator_state_dict": {
            "embed.weight": torch.tensor([[1.0], [3.0]]),
        },
        "global_step": 5,
    }

    result = expand_compact_checkpoint_state_in_memory(
        checkpoint,
        old_vocab_size=2,
        new_vocab_size=3,
        vocab_table_keys=("embed.weight",),
        init="zeros",
        copy_checkpoint=True,
    )

    assert result.checkpoint is not checkpoint
    assert result.copied is True
    assert checkpoint["generator_state_dict"]["embed.weight"].shape == (2, 1)
    assert result.checkpoint["generator_state_dict"]["embed.weight"].shape == (3, 1)
    assert torch.equal(result.checkpoint["generator_state_dict"]["embed.weight"][:2], torch.tensor([[1.0], [3.0]]))
    assert torch.equal(result.checkpoint["generator_state_dict"]["embed.weight"][2:], torch.zeros((1, 1)))
    assert "compact_vocab_extensions" not in checkpoint


def test_expand_compact_checkpoint_state_in_memory_requires_declared_table_shapes():
    checkpoint = {"generator_state_dict": {"embed.weight": torch.ones((3, 2))}}

    with pytest.raises(ValueError, match="expected first dim 2"):
        expand_compact_checkpoint_state_in_memory(
            checkpoint,
            old_vocab_size=2,
            new_vocab_size=4,
            vocab_table_keys=("embed.weight",),
        )


def test_expand_compact_checkpoint_state_in_memory_requires_declared_tables():
    checkpoint = {"generator_state_dict": {"head.weight": torch.ones((2, 2))}}

    with pytest.raises(KeyError, match="missing vocab table 'embed.weight'"):
        expand_compact_checkpoint_state_in_memory(
            checkpoint,
            old_vocab_size=2,
            new_vocab_size=4,
            vocab_table_keys=("embed.weight",),
        )


def test_expand_adamw_optimizer_state_vocab_in_memory_expands_known_moment_slots():
    optimizer_state = {
        "state": {
            0: {
                "step": torch.tensor(17),
                "exp_avg": torch.tensor([[1.0, 2.0], [3.0, 4.0]]),
                "exp_avg_sq": torch.tensor([[5.0, 6.0], [7.0, 8.0]]),
            },
            1: {
                "step": torch.tensor(17),
                "exp_avg": torch.ones((1, 2)),
                "exp_avg_sq": torch.ones((1, 2)),
            },
        },
        "param_groups": [{"params": [0, 1]}],
    }
    original_exp_avg = optimizer_state["state"][0]["exp_avg"].clone()
    original_exp_avg_sq = optimizer_state["state"][0]["exp_avg_sq"].clone()
    original_step = optimizer_state["state"][0]["step"].clone()

    result = expand_adamw_optimizer_state_vocab_in_memory(
        optimizer_state,
        old_vocab_size=2,
        new_vocab_size=4,
    )

    assert result.expanded_slots == ("state.0.exp_avg", "state.0.exp_avg_sq")
    assert result.skipped_slots == ("state.1.exp_avg", "state.1.exp_avg_sq")
    assert optimizer_state["state"][0]["exp_avg"].shape == (4, 2)
    assert optimizer_state["state"][0]["exp_avg_sq"].shape == (4, 2)
    assert torch.equal(optimizer_state["state"][0]["exp_avg"][:2], original_exp_avg)
    assert torch.equal(optimizer_state["state"][0]["exp_avg_sq"][:2], original_exp_avg_sq)
    assert torch.equal(optimizer_state["state"][0]["exp_avg"][2:], torch.zeros((2, 2)))
    assert torch.equal(optimizer_state["state"][0]["exp_avg_sq"][2:], torch.zeros((2, 2)))
    assert torch.equal(optimizer_state["state"][0]["step"], original_step)


def test_expand_adamw_optimizer_state_vocab_in_memory_fails_unknown_vocab_leading_slots():
    optimizer_state = {
        "state": {
            0: {
                "step": torch.tensor(17),
                "exp_avg": torch.zeros((2, 2)),
                "exp_avg_sq": torch.zeros((2, 2)),
                "momentum_buffer": torch.ones((2, 2)),
            },
        },
        "param_groups": [{"params": [0]}],
    }

    with pytest.raises(ValueError, match="unsupported optimizer vocab-leading slot state.0.momentum_buffer"):
        expand_adamw_optimizer_state_vocab_in_memory(
            optimizer_state,
            old_vocab_size=2,
            new_vocab_size=4,
        )
