"""Checkpoint and resume helpers for RL training runs."""

from __future__ import annotations

import json
import os
import random
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import torch


SCHEMA_VERSION = 1
MANIFEST_FILENAME = "manifest.json"


class RLCheckpointError(RuntimeError):
    """Raised when an RL checkpoint cannot be saved or restored safely."""


class RLCheckpointConfigMismatchError(RLCheckpointError):
    """Raised when a checkpoint config hash does not match the active config."""


@dataclass(frozen=True, slots=True)
class RLCheckpointManifest:
    schema_version: int
    run_id: str
    step: int
    model_state_path: str
    optimizer_state_path: str
    scheduler_state_path: str | None
    curriculum_state_path: str | None
    rollout_cursor_path: str | None
    rng_state_path: str
    config_hash: str
    parent_checkpoint: str | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RLCheckpointManifest":
        required = {
            "schema_version",
            "run_id",
            "step",
            "model_state_path",
            "optimizer_state_path",
            "scheduler_state_path",
            "curriculum_state_path",
            "rollout_cursor_path",
            "rng_state_path",
            "config_hash",
            "parent_checkpoint",
        }
        missing = required - data.keys()
        if missing:
            raise RLCheckpointError(f"checkpoint manifest is missing required fields: {sorted(missing)}")
        manifest = cls(
            schema_version=int(data["schema_version"]),
            run_id=str(data["run_id"]),
            step=int(data["step"]),
            model_state_path=str(data["model_state_path"]),
            optimizer_state_path=str(data["optimizer_state_path"]),
            scheduler_state_path=_optional_str(data["scheduler_state_path"]),
            curriculum_state_path=_optional_str(data["curriculum_state_path"]),
            rollout_cursor_path=_optional_str(data["rollout_cursor_path"]),
            rng_state_path=str(data["rng_state_path"]),
            config_hash=str(data["config_hash"]),
            parent_checkpoint=_optional_str(data["parent_checkpoint"]),
        )
        _validate_manifest(manifest)
        return manifest


@dataclass(frozen=True, slots=True)
class RLCheckpointLoadResult:
    manifest: RLCheckpointManifest
    curriculum_state: Any | None
    rollout_cursor: Any | None


def save_rl_checkpoint(
    checkpoint_dir: str | Path,
    *,
    run_id: str,
    step: int,
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    config_hash: str,
    scheduler: Any | None = None,
    curriculum_state: Any | None = None,
    rollout_cursor: Any | None = None,
    parent_checkpoint: str | Path | None = None,
) -> RLCheckpointManifest:
    """Atomically save a full RL resume checkpoint into ``checkpoint_dir``."""

    if not run_id:
        raise ValueError("run_id must be non-empty")
    if step < 0:
        raise ValueError("step must be non-negative")
    if not config_hash:
        raise ValueError("config_hash must be non-empty")

    root = Path(checkpoint_dir)
    root.mkdir(parents=True, exist_ok=True)

    model_path = root / "model.pt"
    optimizer_path = root / "optimizer.pt"
    scheduler_path = root / "scheduler.pt" if scheduler is not None else None
    curriculum_path = root / "curriculum.pt" if curriculum_state is not None else None
    rollout_cursor_path = root / "rollout_cursor.pt" if rollout_cursor is not None else None
    rng_path = root / "rng.pt"

    _atomic_torch_save(model.state_dict(), model_path)
    _atomic_torch_save(optimizer.state_dict(), optimizer_path)
    if scheduler is not None and scheduler_path is not None:
        _atomic_torch_save(_state_payload(scheduler), scheduler_path)
    if curriculum_state is not None and curriculum_path is not None:
        _atomic_torch_save(_state_payload(curriculum_state), curriculum_path)
    if rollout_cursor is not None and rollout_cursor_path is not None:
        _atomic_torch_save(_state_payload(rollout_cursor), rollout_cursor_path)
    _atomic_torch_save(capture_rng_state(), rng_path)

    manifest = RLCheckpointManifest(
        schema_version=SCHEMA_VERSION,
        run_id=run_id,
        step=int(step),
        model_state_path=model_path.name,
        optimizer_state_path=optimizer_path.name,
        scheduler_state_path=scheduler_path.name if scheduler_path is not None else None,
        curriculum_state_path=curriculum_path.name if curriculum_path is not None else None,
        rollout_cursor_path=rollout_cursor_path.name if rollout_cursor_path is not None else None,
        rng_state_path=rng_path.name,
        config_hash=config_hash,
        parent_checkpoint=str(parent_checkpoint) if parent_checkpoint is not None else None,
    )
    save_rl_checkpoint_manifest(manifest, root / MANIFEST_FILENAME)
    return manifest


def load_rl_checkpoint(
    checkpoint_path: str | Path,
    *,
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    expected_config_hash: str,
    scheduler: Any | None = None,
    allow_config_drift: bool = False,
    restore_rng: bool = True,
    map_location: str | torch.device | None = "cpu",
) -> RLCheckpointLoadResult:
    """Load a checkpoint and restore model, optimizer, scheduler, and RNG state."""

    manifest_path = _resolve_manifest_path(checkpoint_path)
    manifest = load_rl_checkpoint_manifest(manifest_path)
    if manifest.config_hash != expected_config_hash and not allow_config_drift:
        raise RLCheckpointConfigMismatchError(
            f"checkpoint config_hash {manifest.config_hash!r} does not match expected {expected_config_hash!r}"
        )

    root = manifest_path.parent
    model.load_state_dict(_torch_load(root / manifest.model_state_path, map_location=map_location))
    optimizer.load_state_dict(_torch_load(root / manifest.optimizer_state_path, map_location=map_location))

    if scheduler is not None:
        if manifest.scheduler_state_path is None:
            raise RLCheckpointError("scheduler was provided but checkpoint manifest has no scheduler_state_path")
        scheduler.load_state_dict(_torch_load(root / manifest.scheduler_state_path, map_location=map_location))

    curriculum_state = _load_optional(root, manifest.curriculum_state_path, map_location=map_location)
    rollout_cursor = _load_optional(root, manifest.rollout_cursor_path, map_location=map_location)
    if restore_rng:
        restore_rng_state(_torch_load(root / manifest.rng_state_path, map_location=map_location))

    return RLCheckpointLoadResult(
        manifest=manifest,
        curriculum_state=curriculum_state,
        rollout_cursor=rollout_cursor,
    )


def save_rl_checkpoint_manifest(manifest: RLCheckpointManifest, path: str | Path) -> None:
    _validate_manifest(manifest)
    _atomic_json_save(manifest.to_dict(), Path(path))


def load_rl_checkpoint_manifest(path: str | Path) -> RLCheckpointManifest:
    with Path(path).open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise RLCheckpointError("checkpoint manifest must be a JSON object")
    return RLCheckpointManifest.from_dict(data)


def capture_rng_state() -> dict[str, Any]:
    state: dict[str, Any] = {
        "python": random.getstate(),
        "torch_cpu": torch.get_rng_state(),
        "torch_cuda": [],
        "numpy": None,
    }
    if torch.cuda.is_available():
        state["torch_cuda"] = torch.cuda.get_rng_state_all()
    try:
        import numpy as np
    except ImportError:
        return state
    state["numpy"] = np.random.get_state()
    return state


def restore_rng_state(state: dict[str, Any]) -> None:
    if not isinstance(state, dict):
        raise TypeError("rng checkpoint state must be a dictionary")
    random.setstate(state["python"])
    torch.set_rng_state(state["torch_cpu"])
    cuda_state = state.get("torch_cuda", [])
    if cuda_state and torch.cuda.is_available():
        torch.cuda.set_rng_state_all(cuda_state)
    numpy_state = state.get("numpy")
    if numpy_state is not None:
        try:
            import numpy as np
        except ImportError as exc:
            raise RLCheckpointError("checkpoint contains numpy RNG state but numpy is not available") from exc
        np.random.set_state(numpy_state)


def _validate_manifest(manifest: RLCheckpointManifest) -> None:
    if manifest.schema_version != SCHEMA_VERSION:
        raise RLCheckpointError(f"unsupported checkpoint schema_version {manifest.schema_version}")
    if not manifest.run_id:
        raise RLCheckpointError("checkpoint manifest run_id must be non-empty")
    if manifest.step < 0:
        raise RLCheckpointError("checkpoint manifest step must be non-negative")
    if not manifest.model_state_path or not manifest.optimizer_state_path or not manifest.rng_state_path:
        raise RLCheckpointError("checkpoint manifest state paths must be non-empty")
    if not manifest.config_hash:
        raise RLCheckpointError("checkpoint manifest config_hash must be non-empty")


def _resolve_manifest_path(checkpoint_path: str | Path) -> Path:
    path = Path(checkpoint_path)
    if path.is_dir():
        return path / MANIFEST_FILENAME
    return path


def _load_optional(root: Path, relative_path: str | None, *, map_location: str | torch.device | None) -> Any | None:
    if relative_path is None:
        return None
    return _torch_load(root / relative_path, map_location=map_location)


def _state_payload(value: Any) -> Any:
    state_dict = getattr(value, "state_dict", None)
    if callable(state_dict):
        return state_dict()
    return value


def _atomic_torch_save(value: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_name = ""
    try:
        with tempfile.NamedTemporaryFile(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent, delete=False) as handle:
            tmp_name = handle.name
        torch.save(value, tmp_name)
        os.replace(tmp_name, path)
    finally:
        if tmp_name and os.path.exists(tmp_name):
            os.unlink(tmp_name)


def _atomic_json_save(value: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_name = ""
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            prefix=f".{path.name}.",
            suffix=".tmp",
            dir=path.parent,
            delete=False,
        ) as handle:
            tmp_name = handle.name
            json.dump(value, handle, sort_keys=True, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    finally:
        if tmp_name and os.path.exists(tmp_name):
            os.unlink(tmp_name)


def _torch_load(path: Path, *, map_location: str | torch.device | None) -> Any:
    try:
        return torch.load(path, map_location=map_location, weights_only=False)
    except TypeError:
        return torch.load(path, map_location=map_location)


def _optional_str(value: Any) -> str | None:
    return None if value is None else str(value)


__all__ = [
    "RLCheckpointConfigMismatchError",
    "RLCheckpointError",
    "RLCheckpointLoadResult",
    "RLCheckpointManifest",
    "capture_rng_state",
    "load_rl_checkpoint",
    "load_rl_checkpoint_manifest",
    "restore_rng_state",
    "save_rl_checkpoint",
    "save_rl_checkpoint_manifest",
]
