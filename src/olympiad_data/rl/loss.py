"""GRPO-style adapters and clipped policy-gradient loss for rollout records."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Literal, Sequence

import torch

from olympiad_data.rl.schema import CreditEvent, RolloutRecord


GroupKeyKind = Literal["recipe_stage", "route"]


@dataclass(frozen=True, slots=True)
class CreditTrainingExample:
    rollout_id: str
    recipe_id: str
    stage_id: str | None
    route: str
    policy: str
    phase: str
    reward: float
    advantage: float
    token_start: int
    token_end: int
    group_kind: GroupKeyKind
    group_id: str


@dataclass(frozen=True, slots=True)
class GRPORolloutBatch:
    """Tensor batch with one row per credit event and masks over generated tokens."""

    examples: tuple[CreditTrainingExample, ...]
    rewards: torch.Tensor
    advantages: torch.Tensor
    token_mask: torch.Tensor

    @property
    def device(self) -> torch.device:
        return self.rewards.device

    @property
    def num_examples(self) -> int:
        return len(self.examples)

    @property
    def sequence_length(self) -> int:
        return int(self.token_mask.shape[1])


def build_grpo_rollout_batch(
    records: Sequence[RolloutRecord],
    *,
    min_group_size: int = 2,
    group_by: Sequence[GroupKeyKind] = ("recipe_stage", "route"),
    sequence_length: int | None = None,
    device: torch.device | str | None = None,
    dtype: torch.dtype = torch.float32,
    eps: float = 1e-8,
) -> GRPORolloutBatch:
    """Convert rollout credit events into a trainable GRPO-style batch.

    Rewards are normalized within the first configured group key that has at
    least ``min_group_size`` examples for that credit event. If any credit event
    cannot be assigned to a valid group, the adapter raises instead of emitting
    raw-reward advantages under a GRPO label.
    """

    if min_group_size < 2:
        raise ValueError("min_group_size must be >= 2 for group-normalized GRPO")
    if not group_by:
        raise ValueError("group_by must include at least one grouping strategy")
    invalid_group_keys = set(group_by) - {"recipe_stage", "route"}
    if invalid_group_keys:
        raise ValueError(f"unsupported group_by entries: {sorted(invalid_group_keys)}")

    pending = _extract_credit_examples(records)
    if not pending:
        raise ValueError("cannot build GRPO batch without credit events")

    max_end = max(item.token_end for item in pending)
    seq_len = max_end if sequence_length is None else sequence_length
    if seq_len < max_end:
        raise ValueError(f"sequence_length={seq_len} is smaller than max credit token end {max_end}")

    group_counts: dict[tuple[GroupKeyKind, str], int] = Counter()
    for item in pending:
        for kind in group_by:
            group_counts[_group_key(item, kind)] += 1

    grouped: dict[tuple[GroupKeyKind, str], list[_PendingCreditExample]] = defaultdict(list)
    selected: list[tuple[_PendingCreditExample, tuple[GroupKeyKind, str]]] = []
    missing: list[str] = []
    for item in pending:
        key = next(
            (candidate for candidate in (_group_key(item, kind) for kind in group_by) if group_counts[candidate] >= min_group_size),
            None,
        )
        if key is None:
            missing.append(f"{item.rollout_id}:{item.route}:{item.phase}")
            continue
        grouped[key].append(item)
        selected.append((item, key))

    if missing:
        preview = ", ".join(missing[:5])
        raise ValueError(
            f"{len(missing)} credit events had no normalization group with at least {min_group_size} examples: {preview}"
        )

    advantages_by_id: dict[int, float] = {}
    for values in grouped.values():
        rewards = [item.reward for item in values]
        mean = sum(rewards) / len(rewards)
        variance = sum((reward - mean) ** 2 for reward in rewards) / len(rewards)
        std = math.sqrt(variance)
        scale = std if std > eps else 1.0
        for item in values:
            advantages_by_id[id(item)] = (item.reward - mean) / scale

    examples: list[CreditTrainingExample] = []
    reward_values: list[float] = []
    advantage_values: list[float] = []
    token_mask = torch.zeros((len(selected), seq_len), dtype=torch.bool, device=device)
    for row, (item, key) in enumerate(selected):
        advantage = advantages_by_id[id(item)]
        token_mask[row, item.token_start : item.token_end] = True
        reward_values.append(item.reward)
        advantage_values.append(advantage)
        examples.append(
            CreditTrainingExample(
                rollout_id=item.rollout_id,
                recipe_id=item.recipe_id,
                stage_id=item.stage_id,
                route=item.route,
                policy=item.policy,
                phase=item.phase,
                reward=item.reward,
                advantage=advantage,
                token_start=item.token_start,
                token_end=item.token_end,
                group_kind=key[0],
                group_id=key[1],
            )
        )

    return GRPORolloutBatch(
        examples=tuple(examples),
        rewards=torch.tensor(reward_values, dtype=dtype, device=device),
        advantages=torch.tensor(advantage_values, dtype=dtype, device=device),
        token_mask=token_mask,
    )


def clipped_policy_gradient_loss(
    new_logprobs: torch.Tensor,
    old_logprobs: torch.Tensor,
    batch: GRPORolloutBatch,
    *,
    clip_epsilon: float = 0.2,
) -> torch.Tensor:
    """Compute a PPO/GRPO clipped policy-gradient loss over credited tokens."""

    if clip_epsilon < 0.0:
        raise ValueError("clip_epsilon must be non-negative")
    if new_logprobs.shape != old_logprobs.shape:
        raise ValueError(f"new_logprobs shape {tuple(new_logprobs.shape)} != old_logprobs shape {tuple(old_logprobs.shape)}")
    if new_logprobs.shape != batch.token_mask.shape:
        raise ValueError(f"logprob shape {tuple(new_logprobs.shape)} must match batch token_mask shape {tuple(batch.token_mask.shape)}")
    if not torch.is_floating_point(new_logprobs) or not torch.is_floating_point(old_logprobs):
        raise TypeError("new_logprobs and old_logprobs must be floating point tensors")
    if not torch.isfinite(new_logprobs).all() or not torch.isfinite(old_logprobs).all():
        raise ValueError("logprob tensors must contain only finite values")

    mask = batch.token_mask.to(device=new_logprobs.device)
    if not mask.any():
        raise ValueError("batch token_mask contains no credited tokens")

    advantages = batch.advantages.to(device=new_logprobs.device, dtype=new_logprobs.dtype).unsqueeze(1)
    ratio = torch.exp(new_logprobs - old_logprobs)
    unclipped = ratio * advantages
    clipped = torch.clamp(ratio, 1.0 - clip_epsilon, 1.0 + clip_epsilon) * advantages
    objective = torch.minimum(unclipped, clipped)
    return -(objective * mask).sum() / mask.sum().to(dtype=new_logprobs.dtype)


@dataclass(frozen=True, slots=True)
class _PendingCreditExample:
    rollout_id: str
    recipe_id: str
    stage_id: str | None
    route: str
    policy: str
    phase: str
    reward: float
    token_start: int
    token_end: int


def _extract_credit_examples(records: Sequence[RolloutRecord]) -> list[_PendingCreditExample]:
    examples: list[_PendingCreditExample] = []
    for record in records:
        for credit in record.credit_events:
            examples.append(_validate_credit(record, credit))
    return examples


def _validate_credit(record: RolloutRecord, credit: CreditEvent) -> _PendingCreditExample:
    if not math.isfinite(credit.value):
        raise ValueError(f"credit reward for rollout {record.rollout_id!r} route {credit.route!r} is not finite")
    span = credit.token_span
    if span is None:
        raise ValueError(f"credit event {record.rollout_id}:{credit.route} has no token span")
    if span.policy != credit.policy or span.phase != credit.phase:
        raise ValueError(
            f"credit event {record.rollout_id}:{credit.route} targets {credit.policy}/{credit.phase} "
            f"but span belongs to {span.policy}/{span.phase}"
        )
    if span.start < 0 or span.end <= span.start:
        raise ValueError(f"credit event {record.rollout_id}:{credit.route} has invalid token span [{span.start}, {span.end})")
    return _PendingCreditExample(
        rollout_id=record.rollout_id,
        recipe_id=record.recipe_id,
        stage_id=record.source_provenance.stage_id,
        route=credit.route,
        policy=credit.policy,
        phase=credit.phase,
        reward=float(credit.value),
        token_start=int(span.start),
        token_end=int(span.end),
    )


def _group_key(item: _PendingCreditExample, kind: GroupKeyKind) -> tuple[GroupKeyKind, str]:
    if kind == "recipe_stage":
        stage = item.stage_id if item.stage_id is not None else "<none>"
        return kind, f"{item.recipe_id}|{stage}"
    if kind == "route":
        return kind, item.route
    raise ValueError(f"unsupported group key kind: {kind}")
