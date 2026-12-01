"""Deterministic named mixture over MORPH pretokenized document shards."""
from __future__ import annotations

import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import torch

from olympiad_data.datasets.nlp_source import NLPCorpusSource


def _numpy_cpu(value: Any, *, dtype) -> np.ndarray:
    if torch.is_tensor(value):
        value = value.detach().cpu().numpy()
    return np.asarray(value, dtype=dtype)


@dataclass(frozen=True, slots=True)
class PretokenizedChildConfig:
    name: str
    path: str
    weight: float
    role: str
    seed: int

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("mixture child name cannot be empty")
        if not self.role.strip():
            raise ValueError(f"mixture child {self.name!r} role cannot be empty")
        if not np.isfinite(self.weight) or self.weight <= 0:
            raise ValueError(f"mixture child {self.name!r} weight must be finite and >0")


def _build_alias_table(weights: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Vose alias table. Returns probability thresholds and alias indices."""
    count = int(weights.size)
    scaled = weights.astype(np.float64) * count / float(weights.sum())
    probability = np.empty(count, dtype=np.float64)
    alias = np.empty(count, dtype=np.int64)
    small = [index for index, value in enumerate(scaled) if value < 1.0]
    large = [index for index, value in enumerate(scaled) if value >= 1.0]
    while small and large:
        low = small.pop()
        high = large.pop()
        probability[low] = scaled[low]
        alias[low] = high
        scaled[high] -= 1.0 - scaled[low]
        (small if scaled[high] < 1.0 else large).append(high)
    for index in (*small, *large):
        probability[index] = 1.0
        alias[index] = index
    return probability, alias


class PretokenizedMixtureSource:
    """Sample named child shards first, then consume that child's document stream.

    Source selection is O(1) through a fixed alias table. Each child owns an
    independent shuffled/carry-split stream, and ``state_dict`` captures both the
    mixture RNG and every child cursor so the very next sample is reproducible.
    """

    def __init__(
        self,
        children: Sequence[PretokenizedChildConfig | Mapping[str, Any]],
        *,
        seq_len: int,
        seed: int,
        vocab_size: int,
    ) -> None:
        configs = tuple(
            child if isinstance(child, PretokenizedChildConfig) else PretokenizedChildConfig(**child)
            for child in children
        )
        if not configs:
            raise ValueError("pretokenized mixture must contain at least one child")
        names = [child.name for child in configs]
        if len(set(names)) != len(names):
            raise ValueError(f"pretokenized mixture child names must be unique: {names}")

        self.configs = configs
        self.seq_len = int(seq_len)
        self.seed = int(seed)
        self.vocab_size = int(vocab_size)
        self.sources = tuple(
            NLPCorpusSource(
                shard_dir=str(Path(child.path)),
                seq_len=self.seq_len,
                seed=int(child.seed),
                vocab_size=self.vocab_size,
            )
            for child in configs
        )
        weights = np.asarray([child.weight for child in configs], dtype=np.float64)
        self.normalized_weights = weights / weights.sum()
        self._probability, self._alias = _build_alias_table(self.normalized_weights)
        self._rng = np.random.default_rng(self.seed)
        self._documents = np.zeros(len(configs), dtype=np.int64)
        self._tokens = np.zeros(len(configs), dtype=np.int64)
        self._lock = threading.Lock()

    def set_weights(self, weights_by_name: Mapping[str, float]) -> None:
        """Atomically switch the source profile without resetting child streams."""
        expected = tuple(config.name for config in self.configs)
        actual = tuple(weights_by_name)
        if set(actual) != set(expected):
            raise ValueError(
                f"mixture weight profile names differ: expected={expected}, got={actual}"
            )
        weights = np.asarray([weights_by_name[name] for name in expected], dtype=np.float64)
        if not np.all(np.isfinite(weights)) or np.any(weights < 0) or not float(weights.sum()) > 0:
            raise ValueError("mixture weight profile must be finite, nonnegative, and have positive mass")
        with self._lock:
            self.normalized_weights = weights / weights.sum()
            self._probability, self._alias = _build_alias_table(self.normalized_weights)

    def _select(self) -> int:
        column = int(self._rng.integers(len(self.configs)))
        return column if self._rng.random() < self._probability[column] else int(self._alias[column])

    def get_sample(self) -> dict[str, Any]:
        # One lock covers selection and child advancement. This makes results
        # deterministic even when AsyncCurriculumLoader has multiple workers.
        with self._lock:
            index = self._select()
            sample = self.sources[index].get_sample()
            self._documents[index] += 1
            self._tokens[index] += int(sample["attention_mask"].sum().item())
        config = self.configs[index]
        sample["source_name"] = config.name
        sample["source_role"] = config.role
        sample["problem_type"] = config.name
        sample["category"] = config.role
        return sample

    def stats(self) -> dict[str, Any]:
        with self._lock:
            return {
                config.name: {
                    "role": config.role,
                    "configured_weight": float(self.normalized_weights[index]),
                    "documents": int(self._documents[index]),
                    "tokens": int(self._tokens[index]),
                }
                for index, config in enumerate(self.configs)
            }

    def state_dict(self) -> dict[str, Any]:
        with self._lock:
            return {
                "version": 1,
                "child_names": tuple(config.name for config in self.configs),
                "rng_state": self._rng.bit_generator.state,
                "documents": torch.from_numpy(self._documents.copy()),
                "tokens": torch.from_numpy(self._tokens.copy()),
                "normalized_weights": torch.from_numpy(
                    self.normalized_weights.copy()
                ),
                "children": {
                    config.name: source.state_dict()
                    for config, source in zip(self.configs, self.sources, strict=True)
                },
            }

    def load_state_dict(self, state: Mapping[str, Any]) -> None:
        expected = tuple(config.name for config in self.configs)
        actual = tuple(state["child_names"])
        if actual != expected:
            raise ValueError(f"mixture child mismatch: checkpoint={actual}, runtime={expected}")
        documents = _numpy_cpu(state["documents"], dtype=np.int64)
        tokens = _numpy_cpu(state["tokens"], dtype=np.int64)
        checkpoint_weights = _numpy_cpu(state["normalized_weights"], dtype=np.float64)
        if documents.shape != self._documents.shape or tokens.shape != self._tokens.shape:
            raise ValueError("mixture counter shape does not match configured children")
        if not np.array_equal(checkpoint_weights, self.normalized_weights):
            raise ValueError(
                "mixture source weights changed across resume: "
                f"checkpoint={checkpoint_weights.tolist()} runtime={self.normalized_weights.tolist()}"
            )
        with self._lock:
            self._rng.bit_generator.state = state["rng_state"]
            self._documents = documents.copy()
            self._tokens = tokens.copy()
            for config, source in zip(self.configs, self.sources, strict=True):
                source.load_state_dict(state["children"][config.name])
