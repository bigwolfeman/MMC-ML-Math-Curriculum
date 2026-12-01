"""Data a generator reads from a local file instead of computing it.

A few generators are file-backed: band 85 reads the GSM8K-derived IR pool and the ReAct bridges read
materialized public-dataset rows. Those files are built locally and are not in git (public datasets are a
shape reference here, not a shipped corpus). A missing file raises ``LocalDataMissing``; the test suite
reports a test that hits it as skipped, naming the file and the command that builds it.
"""
from __future__ import annotations

from pathlib import Path


class LocalDataMissing(FileNotFoundError):
    """A locally built data file is absent. Subclasses FileNotFoundError, so existing handlers still catch it."""


def require_local_file(path: str | Path, how_to_build: str) -> Path:
    """``path`` if it exists, else raise ``LocalDataMissing`` with the build instruction."""
    path = Path(path)
    if not path.exists():
        raise LocalDataMissing(f"local data file {path} is missing; {how_to_build}")
    return path
