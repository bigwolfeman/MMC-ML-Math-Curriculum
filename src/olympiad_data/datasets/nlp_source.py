"""NLP corpus source for continual-pretraining / catastrophic-forgetting probes.

Wraps a MORPH-style pre-tokenized shard (``tokens.u16.bin`` + ``doc_offsets.i64.npy``
+ ``doc_lens.i32.npy`` + ``meta.json``) as a streaming source of fixed-length
next-token-prediction windows, emitting the exact per-sample dict contract the
``CurriculumSampler`` uses so it can be mixed in as a fourth ("nlp") category.

Why this exists
---------------
The MORPH seed is grown from an Olympiad math seed. Before transplant we want to
measure how the math skill degrades under general-language continue-pretraining
and find a math-replay concentration that protects it. The corpus is MORPH's own
cached OpenWebText (``data/pretok/owt``) so the distribution is apples-to-apples
with the hundreds of prior MORPH runs. Its StarCoder2 token ids (max 49149) are a
strict subset of Olympiad's 49169 vocab, so no remapping is needed — verified by
decoding real docs with Olympiad's StarCoder2-15b tokenizer.

Packing contract (mirrors ``morph/training/curriculum_data.py``)
----------------------------------------------------------------
* Whole documents (each already EOS-terminated, eos_id from meta) are drawn in a
  shuffled epoch order and concatenated into one continuous stream.
* Carry-split: each window takes exactly ``seq_len`` tokens; the remainder carries
  to the next window (no gaps, no cross-window padding).
* Standard NTP: ``labels == input_ids`` (the trainer shifts internally, matching
  the ``fixed_dataset`` branch in ``curriculum_sampler.get_sample``).
"""

from __future__ import annotations

import json
import os
import threading
from typing import Any, Dict, Optional

import numpy as np
import torch

from olympiad_data.datasets.data_placement import DataRuntimeConfig, TokenStore

# Default: MORPH's cached OpenWebText pretok shard (clean, non-math general text).
# Portable override for public checkouts: set MORPH_OWT_DIR, or MORPH_REPO (repo root).
DEFAULT_OWT_DIR = os.environ.get("MORPH_OWT_DIR") or os.path.join(
    os.environ.get("MORPH_REPO", "."), "data", "pretok", "owt"
)

# Sentinel stage id used to tag NLP samples in the sampler's bookkeeping.
NLP_STAGE = "nlp"


class NLPCorpusSource:
    """Streaming fixed-length NTP windows from a pre-tokenized corpus shard.

    Args:
        shard_dir: Directory containing tokens.u16.bin, doc_offsets.i64.npy,
            doc_lens.i32.npy, meta.json.
        seq_len: Tokens per emitted window (input length; labels are the same
            length, unshifted, per the sampler contract).
        seed: RNG seed for the document shuffle order (reproducibility).
        vocab_size: If given, assert every token id is < vocab_size at load time
            (fail fast on a tokenizer mismatch) — pass the model's vocab_size.
        eos_id: Override the shard's meta eos_id (defaults to meta["eos_id"]).
    """

    def __init__(
        self,
        shard_dir: str = DEFAULT_OWT_DIR,
        seq_len: int = 512,
        seed: int = 0,
        vocab_size: Optional[int] = None,
        eos_id: Optional[int] = None,
    ) -> None:
        if not os.path.isdir(shard_dir):
            raise FileNotFoundError(f"NLP shard dir not found: {shard_dir}")
        self.shard_dir = shard_dir
        self.seq_len = int(seq_len)
        if self.seq_len < 1:
            raise ValueError(f"seq_len must be >= 1, got {seq_len}")

        meta_path = os.path.join(shard_dir, "meta.json")
        with open(meta_path) as f:
            self.meta: Dict[str, Any] = json.load(f)
        self.eos_id = int(eos_id) if eos_id is not None else int(self.meta["eos_id"])

        self.offsets = np.load(os.path.join(shard_dir, "doc_offsets.i64.npy"))  # [n_docs+1]
        self.lens = np.load(os.path.join(shard_dir, "doc_lens.i32.npy"))        # [n_docs]
        # Placement-aware token blob: measured at init (RAM preload on slow storage,
        # mmap+MADV_RANDOM on fast), one report line — see data_placement.py. A blind
        # memmap here starved the GPU when the shard lived on a spinning HDD.
        self._store = TokenStore(
            os.path.join(shard_dir, "tokens.u16.bin"), dtype=np.uint16,
            name=os.path.basename(os.path.normpath(shard_dir)),
            runtime=DataRuntimeConfig.resolve(),
        )
        self.tokens = self._store.array
        self.n_docs = int(len(self.lens))
        self.n_tokens = int(len(self.tokens))
        if self.n_docs < 1:
            raise ValueError(f"NLP shard has no documents: {shard_dir}")

        # Optional fail-fast vocab check (sample the head — a full 10B scan is wasteful).
        self.vocab_size = vocab_size
        if vocab_size is not None:
            head = self.tokens[: min(self.n_tokens, 20_000_000)]
            hi = int(head.max())
            if hi >= vocab_size:
                raise ValueError(
                    f"NLP shard token id {hi} >= model vocab_size {vocab_size} "
                    f"(shard {shard_dir}); tokenizer mismatch."
                )

        self._rng = np.random.default_rng(seed)
        self._order = np.arange(self.n_docs)
        self._rng.shuffle(self._order)
        self._cursor = 0
        # carry is an int64 array of leftover tokens from the last window.
        self._carry = np.empty(0, dtype=np.int64)
        self._lock = threading.Lock()  # AsyncCurriculumLoader drives this from N threads.
        self._windows_emitted = 0
        self._tokens_consumed = 0

    # ── document stream ──────────────────────────────────────────────────────
    def _next_doc(self) -> np.ndarray:
        """Next document's tokens as int64 (copied out of the memmap), incl. trailing EOS."""
        if self._cursor >= self.n_docs:
            # Never mutate an order array after a checkpoint snapshot may refer
            # to it. Copy-on-epoch keeps per-prefetched-batch snapshots O(1)
            # while preserving the exact old permutation for queued batches.
            next_order = self._order.copy()
            self._rng.shuffle(next_order)  # epoch over → reshuffle
            self._order = next_order
            self._cursor = 0
        i = int(self._order[self._cursor])
        self._cursor += 1
        a, b = int(self.offsets[i]), int(self.offsets[i + 1])
        return np.asarray(self.tokens[a:b], dtype=np.int64)

    def _fill(self, n: int) -> np.ndarray:
        """Carry-split: return exactly ``n`` tokens as int64, carrying the remainder."""
        parts = [self._carry] if self._carry.size else []
        total = int(self._carry.size)
        while total < n:
            d = self._next_doc()
            parts.append(d)
            total += int(d.size)
        buf = parts[0] if len(parts) == 1 else np.concatenate(parts)
        out = buf[:n]
        # .copy() the small remainder so we don't pin the large concatenated buffer.
        self._carry = buf[n:].copy()
        return out

    # ── sampler contract ─────────────────────────────────────────────────────
    def get_sample(self) -> Dict[str, Any]:
        """One NTP window as the sampler's per-sample dict.

        Returns keys: input_ids, attention_mask, labels (all LongTensor[seq_len]),
        stage (=NLP_STAGE), problem_type (="nlp"), category (="nlp").
        """
        with self._lock:
            ids_np = self._fill(self.seq_len)
            self._windows_emitted += 1
            self._tokens_consumed += self.seq_len
        input_ids = torch.from_numpy(ids_np).to(torch.long)
        return {
            "input_ids": input_ids,
            "attention_mask": torch.ones(self.seq_len, dtype=torch.long),
            # NTP labels unshifted — trainer shifts, matching the math/fixed path.
            "labels": input_ids.clone(),
            "stage": NLP_STAGE,
            "problem_type": "nlp",
            "category": "nlp",
        }

    def stats(self) -> Dict[str, int]:
        return {
            "windows_emitted": self._windows_emitted,
            "tokens_consumed": self._tokens_consumed,
            "n_docs": self.n_docs,
            "n_tokens": self.n_tokens,
        }

    def state_dict(self) -> Dict[str, Any]:
        """Return the complete stream position required for exact resume."""
        with self._lock:
            return {
                "rng_state": self._rng.bit_generator.state,
                # `_order` is immutable between epoch boundaries, and `_carry`
                # is replaced rather than mutated by `_fill`. Tensor views are
                # therefore safe persistent snapshots without multi-GB copies
                # on every prefetched batch.
                "order": torch.from_numpy(self._order),
                "cursor": self._cursor,
                "carry": torch.from_numpy(self._carry),
                "windows_emitted": self._windows_emitted,
                "tokens_consumed": self._tokens_consumed,
            }

    def load_state_dict(self, state: Dict[str, Any]) -> None:
        """Restore an exact stream position, rejecting incompatible shards."""
        order_value = state["order"]
        carry_value = state["carry"]
        if torch.is_tensor(order_value):
            order_value = order_value.detach().cpu().numpy()
        if torch.is_tensor(carry_value):
            carry_value = carry_value.detach().cpu().numpy()
        order = np.asarray(order_value, dtype=np.int64)
        carry = np.asarray(carry_value, dtype=np.int64)
        cursor = int(state["cursor"])
        if order.shape != (self.n_docs,):
            raise ValueError(
                f"NLP source order length {order.size} does not match shard docs {self.n_docs}"
            )
        if cursor < 0 or cursor > self.n_docs:
            raise ValueError(f"NLP source cursor out of range: {cursor}")
        with self._lock:
            self._rng.bit_generator.state = state["rng_state"]
            self._order = order.copy()
            self._cursor = cursor
            self._carry = carry.copy()
            self._windows_emitted = int(state["windows_emitted"])
            self._tokens_consumed = int(state["tokens_consumed"])
