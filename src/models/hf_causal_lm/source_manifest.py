"""Source manifest of a pretrained HF model and tokenizer (Spec 02 §2.4 step 1).

The manifest freezes what a run starts from: the model id, the resolved
revision (the snapshot commit hash), and sha256 digests of ``config.json``,
every tokenizer file and every ``*.safetensors`` file, read from the local
files that were actually loaded. Nothing here touches the network: a hub id
resolves through the local HF cache only (``local_files_only=True``), and a
missing snapshot raises.

A hub id must be pinned to a 40-hex commit hash, so a run cannot silently move
to a newer upload. A local directory (a saved step-zero artifact, a test
model) takes no revision; its digests are the pin.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

__all__ = [
    "TOKENIZER_FILES",
    "ResolvedSource",
    "file_sha256",
    "model_source_manifest",
    "resolve_source",
    "tokenizer_source_manifest",
]

TOKENIZER_FILES = (
    "tokenizer.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
    "vocab.json",
    "merges.txt",
    "added_tokens.json",
)
_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_CHUNK = 1 << 22


def file_sha256(path: Path) -> str:
    """sha256 of a file's bytes (streamed; symlinks into the blob store are followed)."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(_CHUNK), b""):
            digest.update(block)
    return digest.hexdigest()


@dataclass(frozen=True)
class ResolvedSource:
    """A model or tokenizer id resolved to the local directory it loads from."""

    name: str
    directory: Path
    revision: Optional[str]
    kind: str  # "hub_cache" or "local_directory"


def resolve_source(name: str, revision: Optional[str], *, require_pinned: bool) -> ResolvedSource:
    """Resolve ``name`` to a local directory without network access.

    ``name`` is a local directory or a hub id. A hub id resolves through the
    local HF cache (``local_files_only=True``); ``revision`` None means the
    cached ``refs/main``. With ``require_pinned`` a hub id must carry a 40-hex
    commit hash. The returned revision is the snapshot commit hash that was
    resolved, or None for a local directory.
    """
    path = Path(name)
    if path.is_dir():
        if revision is not None:
            raise ValueError(f"{name} is a local directory; it takes no revision (got {revision!r})")
        return ResolvedSource(name=name, directory=path.resolve(), revision=None, kind="local_directory")
    if require_pinned and (revision is None or not _COMMIT.match(str(revision))):
        raise ValueError(
            f"hub model {name!r} needs hf_revision pinned to a 40-hex commit hash, got {revision!r}"
        )
    from huggingface_hub import snapshot_download

    directory = Path(snapshot_download(repo_id=name, revision=revision, local_files_only=True))
    commit = directory.name
    if not _COMMIT.match(commit):
        raise ValueError(f"resolved snapshot {directory} is not named by a commit hash")
    if revision is not None and _COMMIT.match(str(revision)) and commit != revision:
        raise ValueError(f"asked for revision {revision} of {name}, the cache resolved {commit}")
    return ResolvedSource(name=name, directory=directory, revision=commit, kind="hub_cache")


def _digests(directory: Path, names) -> Dict[str, str]:
    return {name: file_sha256(directory / name) for name in names if (directory / name).is_file()}


def _combined(digests: Dict[str, str]) -> str:
    joined = "".join(f"{name}\0{digests[name]}\n" for name in sorted(digests))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def model_source_manifest(model: ResolvedSource) -> dict:
    """The model half of the §2.4 step 1 manifest: id, revision, digests.

    Raises when the directory holds no ``config.json`` or no ``*.safetensors``
    file: a manifest that digests nothing pins nothing, and a snapshot without
    weights (a cache that holds only the tokenizer) must fail here, loudly.
    """
    config_path = model.directory / "config.json"
    if not config_path.is_file():
        raise FileNotFoundError(f"no config.json in {model.directory}")
    weights = sorted(p.name for p in model.directory.glob("*.safetensors"))
    if not weights:
        raise FileNotFoundError(
            f"no *.safetensors in {model.directory} (model {model.name!r} revision "
            f"{model.revision}); the weights are not in the local cache"
        )
    return {
        "id": model.name,
        "revision": model.revision,
        "source": model.kind,
        "directory": str(model.directory),
        "config_sha256": file_sha256(config_path),
        "safetensors_sha256": _digests(model.directory, weights),
    }


def tokenizer_source_manifest(tokenizer: ResolvedSource) -> dict:
    """The tokenizer half of the §2.4 step 1 manifest: per-file and combined digests."""
    digests = _digests(tokenizer.directory, TOKENIZER_FILES)
    if not digests:
        raise FileNotFoundError(f"no tokenizer file of {TOKENIZER_FILES} in {tokenizer.directory}")
    return {
        "id": tokenizer.name,
        "revision": tokenizer.revision,
        "source": tokenizer.kind,
        "directory": str(tokenizer.directory),
        "files_sha256": digests,
        "sha256": _combined(digests),
    }
