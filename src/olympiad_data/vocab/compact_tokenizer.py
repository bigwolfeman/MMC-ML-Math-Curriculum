"""
CompactTokenizer - masked-vocabulary tokenizer wrapper for seed training.

This module implements the remap layer of the masked-vocabulary subsystem
(MORPH seed growth, Spec.md section 3). A vocabulary map built by
``scripts/build_vocab_map.py`` assigns every token id that can actually occur
in the olympiad curriculum a dense "compact" id in ``[0, V_c)``. Training a
seed model against the compact space means the output head has ~V_c rows
instead of the full 49,169, so no gradient is wasted suppressing tens of
thousands of never-seen logits.

Design contract:
    - ``CompactTokenizer`` wraps the *augmented* base tokenizer (StarCoder2 +
      the 17 olympiad special tokens) exactly as constructed by
      ``train_olympiad.create_curriculum_training_system``.
    - ``encode``/``__call__`` delegate to the base tokenizer, then remap ids
      full -> compact. Any id outside the map is a HARD ERROR naming the
      offending token: synthetic data is enumerable, silent UNKing is banned.
    - ``decode``/``batch_decode`` remap compact -> full, then delegate.
    - ``__len__`` returns V_c. This is what defeats the vocab-mismatch model
      rebuild guard in train_olympiad.py (``len(tokenizer)`` vs
      ``model.vocab_size``) so the model is (re)built at compact size.
    - ``-100`` label padding is NEVER remapped. Labels never pass through the
      tokenizer (ShardManager builds them from already-remapped input ids and
      the literal -100 sentinel), so the invariant holds by construction; any
      -100 reaching ``decode`` raises loudly instead of aliasing a token.

Example:
    >>> from transformers import AutoTokenizer
    >>> from olympiad_data.vocab import CompactTokenizer
    >>> base = AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    >>> # ... add the 17 formatter special tokens, set <|pad|> ...
    >>> compact = CompactTokenizer(base, "data/vocab_map/v1")
    >>> ids = compact.encode("<|S|> 12 + 34 = 46 <|/S|>")
    >>> compact.decode(ids)
    '<|S|> 12 + 34 = 46 <|/S|>'
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Union

import numpy as np
import torch


__all__ = [
    "VocabMap",
    "CompactVocabOOVError",
    "load_vocab_map",
    "CompactTokenizer",
]


FULL_TO_COMPACT_FILENAME = "full_to_compact.i32.npy"
COMPACT_TO_FULL_FILENAME = "compact_to_full.i32.npy"
META_FILENAME = "meta.json"


class CompactVocabOOVError(ValueError):
    """Raised when an id outside the compact vocabulary map is encountered."""


@dataclass(frozen=True)
class VocabMap:
    """
    Loaded vocabulary map artifact.

    Attributes:
        full_to_compact: int32 array of length V_full; entry is the compact id
            for that full id, or -1 if the token is not in the map.
        compact_to_full: int32 array of length V_c. Freshly built maps assign
            compact ids in ascending full-id order; append-only hotfixes may add
            rows at the end to preserve checkpoint row identity.
        meta: Parsed ``meta.json`` build metadata.
    """

    full_to_compact: np.ndarray
    compact_to_full: np.ndarray
    meta: Dict[str, Any]

    @property
    def compact_size(self) -> int:
        """Number of tokens in the compact vocabulary (V_c)."""
        return int(self.compact_to_full.shape[0])

    @property
    def full_size(self) -> int:
        """Size of the full vocabulary the map was built against."""
        return int(self.full_to_compact.shape[0])


def load_vocab_map(map_dir: Union[str, Path]) -> VocabMap:
    """
    Load a vocabulary map artifact directory.

    Args:
        map_dir: Directory containing full_to_compact.i32.npy,
            compact_to_full.i32.npy and meta.json.

    Returns:
        VocabMap instance.

    Raises:
        FileNotFoundError: If any artifact file is missing.
        ValueError: If the arrays are internally inconsistent.
    """
    map_dir = Path(map_dir)
    f2c_path = map_dir / FULL_TO_COMPACT_FILENAME
    c2f_path = map_dir / COMPACT_TO_FULL_FILENAME
    meta_path = map_dir / META_FILENAME

    for path in (f2c_path, c2f_path, meta_path):
        if not path.exists():
            raise FileNotFoundError(
                f"Vocab map artifact missing: {path}. "
                f"Build it with scripts/build_vocab_map.py."
            )

    full_to_compact = np.load(f2c_path)
    compact_to_full = np.load(c2f_path)
    with open(meta_path, "r") as f:
        meta = json.load(f)

    # Consistency checks: the two arrays must be exact inverses.
    mapped = full_to_compact >= 0
    n_mapped = int(mapped.sum())
    if n_mapped != compact_to_full.shape[0]:
        raise ValueError(
            f"Vocab map inconsistent: {n_mapped} mapped full ids but "
            f"compact_to_full has {compact_to_full.shape[0]} entries ({map_dir})"
        )
    if not np.array_equal(
        full_to_compact[compact_to_full],
        np.arange(compact_to_full.shape[0], dtype=full_to_compact.dtype),
    ):
        raise ValueError(f"Vocab map inconsistent: round-trip mismatch ({map_dir})")

    return VocabMap(
        full_to_compact=full_to_compact,
        compact_to_full=compact_to_full,
        meta=meta,
    )


class CompactTokenizer:
    """
    Tokenizer wrapper that exposes a dense compact vocabulary.

    Wraps the augmented base tokenizer (StarCoder2 + olympiad special tokens)
    and remaps every id through a prebuilt vocabulary map. The wrapped surface
    covers exactly what the training harness touches (verified against
    MaskedTokenizer, ShardManager, AnswerTokenWeighter and the eval paths in
    train_olympiad.py):

        encode / __call__ / decode / batch_decode
        get_vocab / convert_tokens_to_ids / convert_ids_to_tokens
        add_special_tokens / all_special_tokens / all_special_ids
        pad_token / pad_token_id / eos_token / eos_token_id
        vocab_size / __len__ / get_vocab_mask

    Invariants:
        - ``-100`` (label ignore index) is never remapped. Labels are built
          downstream from already-compact input ids plus the -100 sentinel;
          they do not pass through this class. ``decode`` raises on negative
          ids rather than aliasing.
        - The map is immutable once a model has trained against it. Adding a
          genuinely new token via ``add_special_tokens`` therefore raises.

    Args:
        base_tokenizer: Augmented HuggingFace tokenizer (special tokens already
            added, pad token already set). ``len(base_tokenizer)`` must equal
            the full vocab size the map was built against.
        map_dir: Directory containing the vocab map artifacts.
    """

    def __init__(self, base_tokenizer: Any, map_dir: Union[str, Path]):
        self.base_tokenizer = base_tokenizer
        self.map_dir = str(map_dir)
        self.vocab_map = load_vocab_map(map_dir)

        base_len = len(base_tokenizer)
        if base_len != self.vocab_map.full_size:
            raise ValueError(
                f"Vocab map was built for full vocab size "
                f"{self.vocab_map.full_size}, but base tokenizer has "
                f"{base_len} tokens. Rebuild the map with the identical "
                f"tokenizer construction (scripts/build_vocab_map.py)."
            )

        # int64 lookup tables (fancy-indexing friendly for both numpy & torch)
        self._f2c = self.vocab_map.full_to_compact.astype(np.int64)
        self._c2f = self.vocab_map.compact_to_full.astype(np.int64)
        self._f2c_t = torch.from_numpy(self._f2c)
        self._c2f_t = torch.from_numpy(self._c2f)

        self._compact_vocab: Optional[Dict[str, int]] = None

    # ------------------------------------------------------------------
    # Size surface
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        """Compact vocabulary size V_c (defeats the model-recreate guard)."""
        return self.vocab_map.compact_size

    @property
    def vocab_size(self) -> int:
        """Compact vocabulary size V_c."""
        return self.vocab_map.compact_size

    @property
    def full_vocab_size(self) -> int:
        """Full (base) vocabulary size the map was built against."""
        return self.vocab_map.full_size

    # ------------------------------------------------------------------
    # Remap primitives
    # ------------------------------------------------------------------

    def _raise_oov(self, full_ids: Sequence[int]) -> None:
        """Raise a descriptive error for full ids missing from the map."""
        unique = sorted({int(i) for i in full_ids})
        parts = []
        for fid in unique[:10]:
            if 0 <= fid < self.vocab_map.full_size:
                token = self.base_tokenizer.convert_ids_to_tokens(fid)
                decoded = self.base_tokenizer.decode([fid])
                parts.append(f"full_id={fid} token={token!r} text={decoded!r}")
            else:
                parts.append(f"full_id={fid} (out of range for full vocab)")
        suffix = "" if len(unique) <= 10 else f" (+{len(unique) - 10} more)"
        raise CompactVocabOOVError(
            f"Encountered {len(unique)} token id(s) outside the compact "
            f"vocabulary map ({self.map_dir}): {'; '.join(parts)}{suffix}. "
            f"Synthetic data is enumerable — silent UNK is banned. Either the "
            f"generators emit a token the map build never saw (rebuild the map "
            f"with scripts/build_vocab_map.py) or non-curriculum text was "
            f"encoded through the compact tokenizer."
        )

    def _full_to_compact(self, ids: Any) -> Any:
        """Remap full ids -> compact ids. Hard error on unmapped ids."""
        if isinstance(ids, torch.Tensor):
            if ids.numel() and (
                ids.min().item() < 0 or ids.max().item() >= self.vocab_map.full_size
            ):
                self._raise_oov(ids[(ids < 0) | (ids >= self.vocab_map.full_size)].tolist())
            mapped = self._f2c_t.to(ids.device)[ids]
            if ids.numel() and mapped.min().item() < 0:
                self._raise_oov(ids[mapped < 0].tolist())
            return mapped
        if isinstance(ids, (int, np.integer)):
            return self._full_to_compact([int(ids)])[0]
        if len(ids) > 0 and isinstance(ids[0], (list, tuple, np.ndarray)):
            return [self._full_to_compact(row) for row in ids]
        arr = np.asarray(ids, dtype=np.int64)
        if arr.size and (arr.min() < 0 or arr.max() >= self.vocab_map.full_size):
            self._raise_oov(arr[(arr < 0) | (arr >= self.vocab_map.full_size)].tolist())
        mapped = self._f2c[arr]
        if arr.size and mapped.min() < 0:
            self._raise_oov(arr[mapped < 0].tolist())
        return mapped.tolist()

    def _compact_to_full(self, ids: Any) -> Any:
        """Remap compact ids -> full ids. Hard error on out-of-range ids."""
        v_c = self.vocab_map.compact_size
        if isinstance(ids, torch.Tensor):
            if ids.numel() and (ids.min().item() < 0 or ids.max().item() >= v_c):
                bad = ids[(ids < 0) | (ids >= v_c)].tolist()
                raise CompactVocabOOVError(
                    f"Compact id(s) out of range [0, {v_c}): {sorted(set(bad))[:10]}. "
                    f"-100 labels must never reach decode; strip ignore-index "
                    f"positions before decoding."
                )
            return self._c2f_t.to(ids.device)[ids]
        if isinstance(ids, (int, np.integer)):
            return int(self._compact_to_full([int(ids)])[0])
        if len(ids) > 0 and isinstance(ids[0], (list, tuple, np.ndarray)):
            return [self._compact_to_full(row) for row in ids]
        arr = np.asarray(ids, dtype=np.int64)
        if arr.size and (arr.min() < 0 or arr.max() >= v_c):
            bad = arr[(arr < 0) | (arr >= v_c)].tolist()
            raise CompactVocabOOVError(
                f"Compact id(s) out of range [0, {v_c}): {sorted(set(bad))[:10]}. "
                f"-100 labels must never reach decode; strip ignore-index "
                f"positions before decoding."
            )
        return self._c2f[arr].tolist()

    # ------------------------------------------------------------------
    # Encoding
    # ------------------------------------------------------------------

    def encode(self, text: str, add_special_tokens: bool = True, **kwargs) -> List[int]:
        """
        Encode text and remap the ids into compact space.

        Args:
            text: Text to encode.
            add_special_tokens: Passed through to the base tokenizer.
            **kwargs: Additional base tokenizer arguments.

        Returns:
            List of compact token ids.

        Raises:
            CompactVocabOOVError: If any produced id is not in the map.
        """
        token_ids = self.base_tokenizer.encode(
            text, add_special_tokens=add_special_tokens, **kwargs
        )
        return self._full_to_compact(token_ids)

    def __call__(self, text: Union[str, List[str]], **kwargs) -> Any:
        """
        Tokenize with full options, remapping ``input_ids`` into compact space.

        ``return_offsets_mapping`` passes through untouched: offsets are
        char-level spans and unaffected by the id remap.

        Raises:
            CompactVocabOOVError: If any produced id is not in the map.
        """
        encoded = self.base_tokenizer(text, **kwargs)
        encoded["input_ids"] = self._full_to_compact(encoded["input_ids"])
        return encoded

    # ------------------------------------------------------------------
    # Decoding
    # ------------------------------------------------------------------

    def decode(self, token_ids: Any, **kwargs) -> str:
        """
        Decode compact ids by inverse-mapping to full ids first.

        Args:
            token_ids: Compact ids (int, list, numpy array or torch tensor).
            **kwargs: Passed to the base tokenizer's decode
                (e.g. skip_special_tokens).

        Returns:
            Decoded text.

        Raises:
            CompactVocabOOVError: If any id is outside [0, V_c) — including
                -100 label padding, which must be stripped by the caller.
        """
        return self.base_tokenizer.decode(self._compact_to_full(token_ids), **kwargs)

    def batch_decode(self, sequences: Any, **kwargs) -> List[str]:
        """Decode a batch of compact-id sequences."""
        return self.base_tokenizer.batch_decode(
            [self._compact_to_full(seq) for seq in sequences], **kwargs
        )

    # ------------------------------------------------------------------
    # Vocab surface
    # ------------------------------------------------------------------

    def get_vocab(self) -> Dict[str, int]:
        """
        Vocabulary dict mapping token string -> compact id.

        Only tokens present in the map are included. AnswerTokenWeighter
        resolves <|A|>/<|/A|> through this dict and MaskedTokenizer builds its
        tier caches from it, so both operate natively in compact space.
        """
        if self._compact_vocab is None:
            full_size = self.vocab_map.full_size
            self._compact_vocab = {
                token: int(self._f2c[fid])
                for token, fid in self.base_tokenizer.get_vocab().items()
                if 0 <= fid < full_size and self._f2c[fid] >= 0
            }
        return self._compact_vocab

    def convert_tokens_to_ids(
        self, tokens: Union[str, List[str]]
    ) -> Union[int, List[int]]:
        """Convert token string(s) to compact id(s). Hard error if unmapped."""
        full_ids = self.base_tokenizer.convert_tokens_to_ids(tokens)
        return self._full_to_compact(full_ids)

    def convert_ids_to_tokens(
        self, ids: Union[int, List[int]]
    ) -> Union[str, List[str]]:
        """Convert compact id(s) to token string(s)."""
        return self.base_tokenizer.convert_ids_to_tokens(self._compact_to_full(ids))

    def add_special_tokens(self, special_tokens_dict: Dict[str, Any]) -> int:
        """
        No-op passthrough for already-known tokens; hard error otherwise.

        The vocabulary map is immutable once built (a trained seed's rows are
        indexed by it). Requests that would grow the base vocabulary are
        therefore rejected instead of silently invalidating the map.

        Returns:
            0 (no tokens are ever added through this wrapper).

        Raises:
            RuntimeError: If any requested token is genuinely new.
        """
        requested: List[str] = []
        for value in special_tokens_dict.values():
            if isinstance(value, str):
                requested.append(value)
            elif isinstance(value, (list, tuple)):
                requested.extend(str(v) for v in value)
        base_vocab = self.base_tokenizer.get_vocab()
        new_tokens = [t for t in requested if t not in base_vocab]
        if new_tokens:
            raise RuntimeError(
                f"add_special_tokens would add new token(s) {new_tokens} to a "
                f"frozen compact vocabulary (map: {self.map_dir}). Rebuild the "
                f"vocab map with scripts/build_vocab_map.py instead."
            )
        # Existing tokens: delegate so 'special' status stays registered.
        num_added = self.base_tokenizer.add_special_tokens(special_tokens_dict)
        if num_added != 0:
            raise RuntimeError(
                f"Base tokenizer unexpectedly grew by {num_added} token(s) "
                f"during add_special_tokens; compact vocab map invalidated."
            )
        return 0

    @property
    def all_special_tokens(self) -> List[str]:
        """Special token strings (passthrough)."""
        return self.base_tokenizer.all_special_tokens

    @property
    def all_special_ids(self) -> List[int]:
        """Special token ids in compact space."""
        return self._full_to_compact(self.base_tokenizer.all_special_ids)

    # ------------------------------------------------------------------
    # Pad / EOS surface (what ShardManager._setup_tokens reads)
    # ------------------------------------------------------------------

    @property
    def pad_token(self) -> Optional[str]:
        """Pad token string (passthrough)."""
        return self.base_tokenizer.pad_token

    @property
    def pad_token_id(self) -> Optional[int]:
        """Pad token id in compact space."""
        pid = self.base_tokenizer.pad_token_id
        return None if pid is None else int(self._full_to_compact(pid))

    @property
    def eos_token(self) -> Optional[str]:
        """EOS token string (passthrough)."""
        return self.base_tokenizer.eos_token

    @property
    def eos_token_id(self) -> Optional[int]:
        """EOS token id in compact space."""
        eid = self.base_tokenizer.eos_token_id
        return None if eid is None else int(self._full_to_compact(eid))

    @property
    def name_or_path(self) -> str:
        """Base tokenizer identifier (passthrough, used in logging)."""
        return getattr(self.base_tokenizer, "name_or_path", "compact")

    # ------------------------------------------------------------------
    # Mask surface
    # ------------------------------------------------------------------

    def get_vocab_mask(self, device=None) -> torch.Tensor:
        """
        Compact-space vocabulary mask (all-True baseline).

        Every compact id is, by construction, a token that occurs in the
        curriculum, so the baseline mask allows everything. Tier-based masking
        is MaskedTokenizer's job — when it wraps this tokenizer its mask is
        already sized ``len(self) == V_c``.

        Returns:
            Boolean tensor [V_c] where True = token allowed.
        """
        mask = torch.ones(self.vocab_map.compact_size, dtype=torch.bool)
        return mask.to(device) if device is not None else mask

    def __repr__(self) -> str:
        return (
            f"CompactTokenizer(V_c={self.vocab_map.compact_size}, "
            f"V_full={self.vocab_map.full_size}, map_dir={self.map_dir!r})"
        )
