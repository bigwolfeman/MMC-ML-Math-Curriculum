from __future__ import annotations

from pathlib import Path

import pytest
import torch

from olympiad_data.training import checkpoint_io
from olympiad_data.training.checkpoint_io import (
    atomic_torch_save,
    prune_periodic_checkpoints,
)


def test_atomic_torch_save_publishes_loadable_checkpoint(tmp_path: Path) -> None:
    target = tmp_path / "step_10.pt"

    atomic_torch_save({"step": 10, "tensor": torch.arange(4)}, target)

    restored = torch.load(target, map_location="cpu", weights_only=True)
    assert restored["step"] == 10
    assert torch.equal(restored["tensor"], torch.arange(4))
    assert list(tmp_path.glob(".step_10.pt.tmp-*")) == []


def test_atomic_torch_save_preserves_published_file_on_write_failure(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    target = tmp_path / "step_10.pt"
    target.write_bytes(b"known-good-checkpoint")

    def fail_after_partial_write(payload, path) -> None:
        Path(path).write_bytes(b"partial")
        raise OSError("simulated ENOSPC")

    monkeypatch.setattr(checkpoint_io.torch, "save", fail_after_partial_write)

    with pytest.raises(OSError, match="simulated ENOSPC"):
        atomic_torch_save({"step": 11}, target)

    assert target.read_bytes() == b"known-good-checkpoint"
    assert list(tmp_path.glob(".step_10.pt.tmp-*")) == []


def test_prune_periodic_checkpoints_keeps_milestones_latest_and_named_files(
    tmp_path: Path,
) -> None:
    for step in range(10, 121, 10):
        (tmp_path / f"step_{step}.pt").write_bytes(str(step).encode())
    named = tmp_path / "timeout_stage_3.1.2_step_95.pt"
    named.write_bytes(b"preserve")

    removed = prune_periodic_checkpoints(
        tmp_path,
        keep_last=3,
        keep_every_steps=50,
    )

    assert {path.name for path in removed} == {
        "step_10.pt",
        "step_20.pt",
        "step_30.pt",
        "step_40.pt",
        "step_60.pt",
        "step_70.pt",
        "step_80.pt",
        "step_90.pt",
    }
    assert {path.name for path in tmp_path.glob("step_*.pt")} == {
        "step_50.pt",
        "step_100.pt",
        "step_110.pt",
        "step_120.pt",
    }
    assert named.read_bytes() == b"preserve"
