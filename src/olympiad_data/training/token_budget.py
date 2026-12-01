"""Exact non-padding and supervised-token accounting for curriculum training."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

import torch


def crossed_token_milestones(
    before: int,
    after: int,
    milestones: Sequence[int],
    completed: set[int] | frozenset[int] = frozenset(),
) -> list[int]:
    """Return configured milestones crossed by one consumed-token update."""
    if before < 0 or after < before:
        raise ValueError(f"invalid token interval: before={before}, after={after}")
    normalized = [int(value) for value in milestones]
    if any(value < 0 for value in normalized):
        raise ValueError("token milestones must be non-negative")
    if normalized != sorted(set(normalized)):
        raise ValueError("token milestones must be sorted and unique")
    return [
        value
        for value in normalized
        if value not in completed and before < value <= after
    ]


@dataclass
class TokenBudgetState:
    target_stage1_tokens: int
    global_nonpad_tokens: int = 0
    stage1_nonpad_tokens: int = 0
    supervised_tokens_by_source: dict[str, int] = field(default_factory=dict)
    nonpad_tokens_by_source: dict[str, int] = field(default_factory=dict)
    documents_by_source: dict[str, int] = field(default_factory=dict)

    def update(
        self,
        attention_mask: torch.Tensor,
        labels: torch.Tensor,
        *,
        source_names: Sequence[str],
        source_roles: Sequence[str],
        stage1_active: bool,
    ) -> None:
        if attention_mask.ndim != 2 or labels.shape != attention_mask.shape:
            raise ValueError(
                f"token counter expects matching [B,S] masks/labels, got "
                f"{tuple(attention_mask.shape)} and {tuple(labels.shape)}"
            )
        batch_size = attention_mask.shape[0]
        if len(source_names) != batch_size or len(source_roles) != batch_size:
            raise ValueError(
                f"source metadata must have B={batch_size} entries, got "
                f"names={len(source_names)} roles={len(source_roles)}"
            )

        nonpad = attention_mask.to(torch.int64).sum(dim=1).cpu().tolist()
        supervised = ((labels != -100) & attention_mask.bool()).to(torch.int64).sum(dim=1).cpu().tolist()
        global_increment = int(sum(nonpad))
        self.global_nonpad_tokens += global_increment
        if stage1_active:
            self.stage1_nonpad_tokens += global_increment

        nonpad_by_source = defaultdict(int, self.nonpad_tokens_by_source)
        supervised_by_source = defaultdict(int, self.supervised_tokens_by_source)
        documents_by_source = defaultdict(int, self.documents_by_source)
        for name, role, live, target in zip(
            source_names, source_roles, nonpad, supervised, strict=True
        ):
            key = f"{role}/{name}"
            nonpad_by_source[key] += int(live)
            supervised_by_source[key] += int(target)
            documents_by_source[key] += 1
        self.nonpad_tokens_by_source = dict(nonpad_by_source)
        self.supervised_tokens_by_source = dict(supervised_by_source)
        self.documents_by_source = dict(documents_by_source)

    @property
    def stage1_complete(self) -> bool:
        return self.stage1_nonpad_tokens >= self.target_stage1_tokens

    def state_dict(self) -> dict[str, Any]:
        return {
            "version": 1,
            "target_stage1_tokens": self.target_stage1_tokens,
            "global_nonpad_tokens": self.global_nonpad_tokens,
            "stage1_nonpad_tokens": self.stage1_nonpad_tokens,
            "supervised_tokens_by_source": dict(self.supervised_tokens_by_source),
            "nonpad_tokens_by_source": dict(self.nonpad_tokens_by_source),
            "documents_by_source": dict(self.documents_by_source),
        }

    def load_state_dict(self, state: Mapping[str, Any]) -> None:
        target = int(state["target_stage1_tokens"])
        if target != self.target_stage1_tokens:
            raise ValueError(
                f"Stage 1 token target changed across resume: checkpoint={target}, "
                f"runtime={self.target_stage1_tokens}"
            )
        self.global_nonpad_tokens = int(state["global_nonpad_tokens"])
        self.stage1_nonpad_tokens = int(state["stage1_nonpad_tokens"])
        self.supervised_tokens_by_source = {
            str(key): int(value)
            for key, value in state["supervised_tokens_by_source"].items()
        }
        self.nonpad_tokens_by_source = {
            str(key): int(value)
            for key, value in state["nonpad_tokens_by_source"].items()
        }
        self.documents_by_source = {
            str(key): int(value)
            for key, value in state["documents_by_source"].items()
        }
