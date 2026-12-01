"""Append-only compact vocabulary extension utilities.

This is the controlled escape hatch for prompt wording that is outside a
compact map. Extending the map changes ``V_c``; existing compact checkpoints
must be expanded to the same size before they can use the new map.
"""

from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import numpy as np
import torch

from olympiad_data.vocab.compact_tokenizer import (
    COMPACT_TO_FULL_FILENAME,
    FULL_TO_COMPACT_FILENAME,
    META_FILENAME,
    load_vocab_map,
)


MORPH_SEED_VOCAB_TABLES: tuple[str, ...] = (
    "model.embed.hybrid.euc_embed.parametrizations.weight.original",
    "model.embed.hybrid.lor_embed.space_embed.weight",
    "model.value_embed_tables.0.weight",
    "model.value_embed_tables.1.weight",
    "model.value_embed_tables.2.weight",
)


@dataclass(frozen=True, slots=True)
class TokenAppendInfo:
    full_id: int
    compact_id: int
    token: str
    text: str


@dataclass(frozen=True, slots=True)
class VocabMapAppendResult:
    map_dir: Path
    out_dir: Path
    old_compact_vocab_size: int
    new_compact_vocab_size: int
    appended: tuple[TokenAppendInfo, ...]
    text_sha256: str


@dataclass(frozen=True, slots=True)
class CheckpointVocabExpansionResult:
    checkpoint_path: Path
    checkpoint_out: Path
    old_vocab_size: int
    new_vocab_size: int
    expanded_tables: tuple[str, ...]
    skipped_leading_vocab_tensors: tuple[str, ...]
    init: str


@dataclass(frozen=True, slots=True)
class OptimizerVocabExpansionResult:
    old_vocab_size: int
    new_vocab_size: int
    expanded_slots: tuple[str, ...]
    skipped_slots: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class CheckpointStateVocabExpansionResult:
    checkpoint: Any
    old_vocab_size: int
    new_vocab_size: int
    expanded_tables: tuple[str, ...]
    skipped_leading_vocab_tensors: tuple[str, ...]
    init: str
    copied: bool
    optimizer_expansion: OptimizerVocabExpansionResult | None = None


def full_token_ids_for_texts(tokenizer: Any, texts: Sequence[str]) -> tuple[int, ...]:
    """Return unique full-vocab token ids produced by tokenizer(text)."""

    ids: set[int] = set()
    for text in texts:
        if not isinstance(text, str) or not text:
            continue
        encoded = tokenizer(text)
        input_ids = encoded["input_ids"] if isinstance(encoded, Mapping) else encoded
        ids.update(_flatten_token_ids(input_ids))
    return tuple(sorted(ids))


def missing_full_token_ids(tokenizer: Any, map_dir: str | Path, texts: Sequence[str]) -> tuple[int, ...]:
    """Return token ids needed by ``texts`` but absent from ``map_dir``."""

    vocab_map = load_vocab_map(map_dir)
    missing = []
    for full_id in full_token_ids_for_texts(tokenizer, texts):
        if full_id < 0 or full_id >= vocab_map.full_size:
            raise ValueError(f"token id {full_id} is outside map full vocab size {vocab_map.full_size}")
        if int(vocab_map.full_to_compact[full_id]) < 0:
            missing.append(full_id)
    return tuple(missing)


def append_texts_to_vocab_map(
    *,
    tokenizer: Any,
    map_dir: str | Path,
    out_dir: str | Path,
    texts: Sequence[str],
    reason: str,
) -> VocabMapAppendResult:
    """Write an append-only compact map containing every token in ``texts``."""

    source = load_vocab_map(map_dir)
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    needed = missing_full_token_ids(tokenizer, map_dir, texts)
    old_size = source.compact_size
    full_to_compact = source.full_to_compact.copy()
    compact_to_full = source.compact_to_full.copy()

    appended_infos: list[TokenAppendInfo] = []
    if needed:
        additions = np.asarray(needed, dtype=np.int32)
        new_ids = np.arange(old_size, old_size + additions.shape[0], dtype=np.int32)
        full_to_compact[additions] = new_ids
        compact_to_full = np.concatenate([compact_to_full, additions])
        for compact_id, full_id in zip(new_ids.tolist(), additions.tolist(), strict=True):
            appended_infos.append(
                TokenAppendInfo(
                    full_id=int(full_id),
                    compact_id=int(compact_id),
                    token=str(tokenizer.convert_ids_to_tokens(int(full_id))),
                    text=str(tokenizer.decode([int(full_id)])),
                )
            )

    token_counts = _extended_token_counts(Path(map_dir), old_size, len(needed))
    np.save(out_path / FULL_TO_COMPACT_FILENAME, full_to_compact.astype(np.int32))
    np.save(out_path / COMPACT_TO_FULL_FILENAME, compact_to_full.astype(np.int32))
    np.save(out_path / "token_counts.i64.npy", token_counts)

    meta = copy.deepcopy(source.meta)
    meta["compact_vocab_size"] = int(compact_to_full.shape[0])
    meta.setdefault("append_only_hotfixes", []).append(
        {
            "append_only": True,
            "built_at": datetime.now(timezone.utc).isoformat(),
            "reason": reason,
            "old_compact_vocab_size": old_size,
            "new_compact_vocab_size": int(compact_to_full.shape[0]),
            "n_appended_tokens": len(appended_infos),
            "appended_full_ids": [info.full_id for info in appended_infos],
            "appended_tokens": [
                {"full_id": info.full_id, "compact_id": info.compact_id, "token": info.token, "text": info.text}
                for info in appended_infos
            ],
            "text_sha256": _texts_sha256(texts),
        }
    )
    with (out_path / META_FILENAME).open("w", encoding="utf-8") as handle:
        json.dump(meta, handle, indent=2, sort_keys=True)

    return VocabMapAppendResult(
        map_dir=Path(map_dir),
        out_dir=out_path,
        old_compact_vocab_size=old_size,
        new_compact_vocab_size=int(compact_to_full.shape[0]),
        appended=tuple(appended_infos),
        text_sha256=_texts_sha256(texts),
    )


def expand_compact_checkpoint_vocab(
    *,
    checkpoint_path: str | Path,
    checkpoint_out: str | Path,
    old_vocab_size: int,
    new_vocab_size: int,
    state_dict_key: str = "generator_state_dict",
    vocab_table_keys: Sequence[str] = MORPH_SEED_VOCAB_TABLES,
    init: str = "mean",
    seed: int = 0,
) -> CheckpointVocabExpansionResult:
    """Expand compact checkpoint vocab tables from ``old_vocab_size`` to ``new_vocab_size``."""

    checkpoint_path = Path(checkpoint_path)
    checkpoint_out = Path(checkpoint_out)
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
    expansion = expand_compact_checkpoint_state_in_memory(
        checkpoint,
        old_vocab_size=old_vocab_size,
        new_vocab_size=new_vocab_size,
        state_dict_key=state_dict_key,
        vocab_table_keys=vocab_table_keys,
        init=init,
        seed=seed,
    )
    checkpoint_out.parent.mkdir(parents=True, exist_ok=True)
    torch.save(checkpoint, checkpoint_out)
    return CheckpointVocabExpansionResult(
        checkpoint_path=checkpoint_path,
        checkpoint_out=checkpoint_out,
        old_vocab_size=old_vocab_size,
        new_vocab_size=new_vocab_size,
        expanded_tables=expansion.expanded_tables,
        skipped_leading_vocab_tensors=expansion.skipped_leading_vocab_tensors,
        init=init,
    )


def expand_compact_checkpoint_state_in_memory(
    checkpoint: Any,
    old_vocab_size: int,
    new_vocab_size: int,
    state_dict_key: str = "generator_state_dict",
    vocab_table_keys: Sequence[str] = MORPH_SEED_VOCAB_TABLES,
    init: str = "mean",
    seed: int = 0,
    *,
    copy_checkpoint: bool = False,
    optimizer_state_dict_key: str | None = None,
) -> CheckpointStateVocabExpansionResult:
    """Expand compact checkpoint vocab tables without loading or saving paths.

    By default this mutates ``checkpoint`` in place. Set ``copy_checkpoint=True``
    to expand a deep copy and read the expanded object from ``result.checkpoint``.
    """

    target_checkpoint = copy.deepcopy(checkpoint) if copy_checkpoint else checkpoint
    expanded, skipped = _expand_checkpoint_state_dict_vocab_tables(
        target_checkpoint,
        old_vocab_size=old_vocab_size,
        new_vocab_size=new_vocab_size,
        state_dict_key=state_dict_key,
        vocab_table_keys=vocab_table_keys,
        init=init,
        seed=seed,
    )
    optimizer_expansion = None
    if optimizer_state_dict_key is not None:
        optimizer_state = _checkpoint_optimizer_state_dict(target_checkpoint, optimizer_state_dict_key)
        optimizer_expansion = expand_adamw_optimizer_state_vocab_in_memory(
            optimizer_state,
            old_vocab_size=old_vocab_size,
            new_vocab_size=new_vocab_size,
        )
    _attach_checkpoint_extension_meta(
        target_checkpoint,
        old_vocab_size=old_vocab_size,
        new_vocab_size=new_vocab_size,
        expanded_tables=expanded,
        skipped_leading_vocab_tensors=skipped,
        init=init,
    )
    return CheckpointStateVocabExpansionResult(
        checkpoint=target_checkpoint,
        old_vocab_size=old_vocab_size,
        new_vocab_size=new_vocab_size,
        expanded_tables=expanded,
        skipped_leading_vocab_tensors=skipped,
        init=init,
        copied=copy_checkpoint,
        optimizer_expansion=optimizer_expansion,
    )


def expand_adamw_optimizer_state_vocab_in_memory(
    optimizer_state_dict: Mapping[str, Any],
    old_vocab_size: int,
    new_vocab_size: int,
    *,
    fail_on_unknown_vocab_slots: bool = True,
) -> OptimizerVocabExpansionResult:
    """Expand Adam/AdamW vocab-leading moment slots in a live optimizer state dict."""

    if new_vocab_size < old_vocab_size:
        raise ValueError("new_vocab_size must be >= old_vocab_size")
    state = optimizer_state_dict.get("state")
    if not isinstance(state, dict):
        raise ValueError("optimizer state dict must contain a 'state' mapping")

    expanded: list[str] = []
    skipped: list[str] = []
    for param_id, param_state in state.items():
        if not isinstance(param_state, dict):
            continue
        for slot_name, slot_value in param_state.items():
            slot_path = f"state.{param_id}.{slot_name}"
            if slot_name not in {"exp_avg", "exp_avg_sq", "max_exp_avg_sq"}:
                if torch.is_tensor(slot_value) and slot_value.ndim >= 1 and int(slot_value.shape[0]) == old_vocab_size:
                    if fail_on_unknown_vocab_slots:
                        raise ValueError(f"unsupported optimizer vocab-leading slot {slot_path}")
                    skipped.append(slot_path)
                continue
            if not torch.is_tensor(slot_value):
                raise ValueError(f"optimizer slot {slot_path} must be a tensor")
            if slot_value.ndim < 1 or int(slot_value.shape[0]) != old_vocab_size:
                skipped.append(slot_path)
                continue
            param_state[slot_name] = expand_vocab_tensor(slot_value, new_vocab_size, init="zeros", seed=0)
            expanded.append(slot_path)

    return OptimizerVocabExpansionResult(
        old_vocab_size=old_vocab_size,
        new_vocab_size=new_vocab_size,
        expanded_slots=tuple(expanded),
        skipped_slots=tuple(skipped),
    )


def _flatten_token_ids(value: Any) -> Iterable[int]:
    if torch.is_tensor(value):
        for item in value.reshape(-1).detach().cpu().tolist():
            yield int(item)
        return
    array = np.asarray(value, dtype=np.int64)
    for item in array.reshape(-1).tolist():
        yield int(item)


def _extended_token_counts(map_dir: Path, old_size: int, n_new: int) -> np.ndarray:
    path = map_dir / "token_counts.i64.npy"
    if path.exists():
        counts = np.load(path).astype(np.int64)
    else:
        counts = np.zeros((old_size,), dtype=np.int64)
    if counts.shape[0] != old_size:
        raise ValueError(f"token_counts has {counts.shape[0]} rows, expected {old_size}")
    if n_new:
        counts = np.concatenate([counts, np.zeros((n_new,), dtype=np.int64)])
    return counts.astype(np.int64)


def _checkpoint_state_dict(checkpoint: Any, state_dict_key: str) -> dict[str, torch.Tensor]:
    if isinstance(checkpoint, dict) and state_dict_key in checkpoint:
        state_dict = checkpoint[state_dict_key]
    else:
        state_dict = checkpoint
    if not isinstance(state_dict, dict):
        raise ValueError("checkpoint state dict must be a mapping")
    return state_dict


def _checkpoint_optimizer_state_dict(checkpoint: Any, optimizer_state_dict_key: str) -> Mapping[str, Any]:
    if not isinstance(checkpoint, dict) or optimizer_state_dict_key not in checkpoint:
        raise KeyError(f"checkpoint is missing optimizer state dict {optimizer_state_dict_key!r}")
    optimizer_state = checkpoint[optimizer_state_dict_key]
    if not isinstance(optimizer_state, Mapping):
        raise ValueError("optimizer state dict must be a mapping")
    return optimizer_state


def _expand_checkpoint_state_dict_vocab_tables(
    checkpoint: Any,
    *,
    old_vocab_size: int,
    new_vocab_size: int,
    state_dict_key: str,
    vocab_table_keys: Sequence[str],
    init: str,
    seed: int,
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    if new_vocab_size < old_vocab_size:
        raise ValueError("new_vocab_size must be >= old_vocab_size")
    state_dict = _checkpoint_state_dict(checkpoint, state_dict_key)
    expanded: list[str] = []
    table_set = set(vocab_table_keys)
    for key in vocab_table_keys:
        tensor = state_dict.get(key)
        if not torch.is_tensor(tensor):
            raise KeyError(f"checkpoint is missing vocab table {key!r}")
        if tensor.ndim < 1 or int(tensor.shape[0]) != old_vocab_size:
            raise ValueError(
                f"vocab table {key!r} has shape {tuple(tensor.shape)}, expected first dim {old_vocab_size}"
            )
        state_dict[key] = expand_vocab_tensor(tensor, new_vocab_size, init=init, seed=seed + len(expanded))
        expanded.append(key)

    skipped = tuple(
        key
        for key, tensor in state_dict.items()
        if key not in table_set and torch.is_tensor(tensor) and tensor.ndim >= 1 and int(tensor.shape[0]) == old_vocab_size
    )
    return tuple(expanded), skipped


def expand_vocab_tensor(tensor: torch.Tensor, new_vocab_size: int, *, init: str, seed: int) -> torch.Tensor:
    """``tensor`` with rows appended up to ``new_vocab_size`` (a CPU copy).

    ``init``: ``mean`` (every new row is the mean of the existing rows, the
    code base's convention for new vocabulary rows), ``zeros`` (optimizer
    state), or ``normal`` (seeded, the existing rows' mean and std).
    """
    old_vocab_size = int(tensor.shape[0])
    if new_vocab_size == old_vocab_size:
        return tensor.clone()
    n_new = new_vocab_size - old_vocab_size
    if init == "zeros":
        rows = torch.zeros((n_new, *tensor.shape[1:]), dtype=tensor.dtype)
    elif init == "mean":
        rows = tensor.detach().float().mean(dim=0, keepdim=True).repeat(n_new, *([1] * (tensor.ndim - 1))).to(tensor.dtype)
    elif init == "normal":
        generator = torch.Generator(device="cpu")
        generator.manual_seed(int(seed))
        mean = tensor.detach().float().mean()
        std = tensor.detach().float().std(unbiased=False).clamp_min(1.0e-6)
        rows = torch.randn((n_new, *tensor.shape[1:]), generator=generator, dtype=torch.float32)
        rows = (rows * std + mean).to(tensor.dtype)
    else:
        raise ValueError("init must be one of: zeros, mean, normal")
    return torch.cat([tensor.detach().cpu(), rows], dim=0)


def _attach_checkpoint_extension_meta(
    checkpoint: Any,
    *,
    old_vocab_size: int,
    new_vocab_size: int,
    expanded_tables: tuple[str, ...],
    skipped_leading_vocab_tensors: tuple[str, ...],
    init: str,
) -> None:
    if not isinstance(checkpoint, dict):
        return
    checkpoint.setdefault("compact_vocab_extensions", []).append(
        {
            "built_at": datetime.now(timezone.utc).isoformat(),
            "old_vocab_size": old_vocab_size,
            "new_vocab_size": new_vocab_size,
            "expanded_tables": list(expanded_tables),
            "skipped_leading_vocab_tensors": list(skipped_leading_vocab_tensors),
            "init": init,
        }
    )


def _texts_sha256(texts: Sequence[str]) -> str:
    digest = hashlib.sha256()
    for text in texts:
        digest.update(text.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()
