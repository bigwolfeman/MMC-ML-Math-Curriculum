"""Durable checkpoint writes, safe reads, and periodic-checkpoint retention."""

from __future__ import annotations

import os
import pickle
import re
import uuid
from pathlib import Path
from typing import Any

import torch


_PERIODIC_CHECKPOINT_RE = re.compile(r"step_(\d+)\.pt")


def atomic_torch_save(payload: Any, path: str | os.PathLike[str]) -> None:
    """Write a Torch checkpoint durably, then atomically publish it."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(
        f".{target.name}.tmp-{os.getpid()}-{uuid.uuid4().hex}"
    )

    try:
        torch.save(payload, temporary)
        with temporary.open("rb") as stream:
            os.fsync(stream.fileno())
        os.replace(temporary, target)
        directory_fd = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    except BaseException as error:
        try:
            temporary.unlink(missing_ok=True)
        except OSError as cleanup_error:
            error.add_note(
                f"failed to remove incomplete checkpoint {temporary}: {cleanup_error}"
            )
        raise


def prune_periodic_checkpoints(
    checkpoint_dir: str | os.PathLike[str],
    *,
    keep_last: int,
    keep_every_steps: int,
) -> tuple[Path, ...]:
    """Delete redundant ``step_N.pt`` files under an explicit retention policy.

    The newest ``keep_last`` periodic checkpoints and every checkpoint aligned
    to ``keep_every_steps`` are retained. Named graduation, timeout, token, and
    final checkpoints are outside this function's scope.
    """
    if keep_last < 1:
        raise ValueError(f"keep_last must be positive, got {keep_last}")
    if keep_every_steps < 1:
        raise ValueError(
            f"keep_every_steps must be positive, got {keep_every_steps}"
        )

    directory = Path(checkpoint_dir)
    periodic: list[tuple[int, Path]] = []
    for path in directory.iterdir():
        if not path.is_file():
            continue
        match = _PERIODIC_CHECKPOINT_RE.fullmatch(path.name)
        if match is not None:
            periodic.append((int(match.group(1)), path))
    periodic.sort(key=lambda item: item[0])

    retained = {path for _, path in periodic[-keep_last:]}
    retained.update(
        path for step, path in periodic if step % keep_every_steps == 0
    )
    removed: list[Path] = []
    for _, path in periodic:
        if path in retained:
            continue
        path.unlink()
        removed.append(path)
    return tuple(removed)


def load_training_checkpoint(
    path: str | os.PathLike[str], *, map_location: Any = "cpu"
) -> Any:
    """Read a checkpoint this project wrote, under ``weights_only=True``.

    Our checkpoints pickle the trainer's config dataclass alongside the
    tensors, so a bare ``torch.load(..., weights_only=True)`` refuses them. This
    allowlists that one class and nothing else, under its current path and its
    pre-rename path (``mmc.legacy_names``).

    Three call sites needed this and each had its own copy; they now share this
    one so they cannot drift apart on which classes are trusted.

    A checkpoint written before the Spec 01 rename pickles a class that no
    longer exists. It raises here, naming the migration script, rather than
    being silently loaded through an unsafe path.
    """
    from .teacher_forcing import TeacherForcingConfig

    from mmc.legacy_names import legacy_name

    legacy = f"{legacy_name(TeacherForcingConfig.__module__)}.{TeacherForcingConfig.__qualname__}"
    with torch.serialization.safe_globals([TeacherForcingConfig, (TeacherForcingConfig, legacy)]):
        try:
            return torch.load(path, map_location=map_location, weights_only=True)
        except (pickle.UnpicklingError, ModuleNotFoundError, AttributeError) as exc:
            raise RuntimeError(
                f"could not unpickle {path}. A checkpoint written before the "
                "trainer rename carries a config class that no longer exists; "
                "convert it once with "
                "`./.venv/bin/python scripts/migrate_checkpoint_trainer_config.py "
                f"{path}` and load the .migrated.pt it writes."
            ) from exc
