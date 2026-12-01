"""Machine-independent paths for recorded provenance.

Artifacts, pool manifests and environment digests must not carry a machine's
absolute paths: a path inside the repository is recorded relative to it, and a
tool outside it is recorded by name. Code still runs with the resolved path.
"""
from __future__ import annotations

from pathlib import Path
from typing import Sequence

REPO_ROOT = Path(__file__).resolve().parents[3]


def recorded_path(path: Path | str | None) -> str | None:
    """``path`` relative to the repository root when it lies inside it, else unchanged."""
    if path is None:
        return None
    resolved = Path(path).resolve()
    try:
        return resolved.relative_to(REPO_ROOT).as_posix() or "."
    except ValueError:
        return str(path)


def recorded_executable(path: Path | str) -> str:
    """An executable as provenance records it: repo-relative inside the repo, else its name."""
    rel = recorded_path(path)
    return rel if rel is not None and not Path(rel).is_absolute() else Path(path).name


def recorded_command(command: Sequence[str]) -> list[str]:
    """A command as provenance records it: the tool by name, absolute arguments repo-relative."""
    head, *rest = list(command)
    return [Path(head).name, *(recorded_path(arg) if Path(arg).is_absolute() else arg for arg in rest)]
