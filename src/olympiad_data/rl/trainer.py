"""One-step RL optimizer integration for verifier-credited rollouts."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal

import torch

from olympiad_data.rl.loss import (
    GRPORolloutBatch,
    GroupKeyKind,
    build_grpo_rollout_batch,
    clipped_policy_gradient_loss,
)
from olympiad_data.rl.reference_policy import require_matching_policy_fingerprint
from olympiad_data.rl.schema import PhaseExecutionRecord, RolloutRecord, TokenSpan


PhaseTokenKey = tuple[str, str] | str
PhaseTokenMap = Mapping[PhaseTokenKey, Sequence[int]] | Mapping[str, Mapping[str, Sequence[int]]]
ReferenceLogprobKind = Literal["old_policy", "reference_policy"]


@dataclass(frozen=True, slots=True)
class RLTrainingConfig:
    """Config for a single GRPO/PPO-style optimizer step."""

    min_group_size: int = 2
    group_by: tuple[GroupKeyKind, ...] = ("recipe_stage", "route")
    clip_epsilon: float = 0.2
    max_grad_norm: float | None = None
    bos_token_id: int | None = None
    reference_logprob_kind: ReferenceLogprobKind = "old_policy"
    expected_old_policy_fingerprint: str | None = None


@dataclass(frozen=True, slots=True)
class RLTrainingStepResult:
    """Scalar metrics from one real optimizer step."""

    loss: float
    grad_norm: float
    num_examples: int
    num_credited_tokens: int
    mean_reward: float
    mean_advantage: float
    reference_logprob_kind: ReferenceLogprobKind


@dataclass(slots=True)
class RLTrainer:
    """Minimal real optimizer wrapper for rollout-bundle training steps."""

    model: torch.nn.Module
    tokenizer: Any
    optimizer: torch.optim.Optimizer
    config: RLTrainingConfig

    def train_step(self, *, rollout_result: Any, step: int) -> Mapping[str, float | int | str]:
        records = _sample_records_from_rollout_result(rollout_result)
        result = run_rl_optimizer_step(
            self.model,
            self.optimizer,
            records,
            tokenizer=self.tokenizer,
            config=self.config,
        )
        return {
            "step": int(step),
            "loss": result.loss,
            "grad_norm": result.grad_norm,
            "num_examples": result.num_examples,
            "num_credited_tokens": result.num_credited_tokens,
            "mean_reward": result.mean_reward,
            "mean_advantage": result.mean_advantage,
            "reference_logprob_kind": result.reference_logprob_kind,
        }


def build_rl_trainer(*, config: Mapping[str, Any], policy_runtime: Any) -> RLTrainer:
    """Build a concrete one-step-capable trainer from the runtime boundary."""

    model = getattr(policy_runtime, "model", None)
    tokenizer = getattr(policy_runtime, "tokenizer", None)
    if not isinstance(model, torch.nn.Module):
        raise TypeError("RL trainer requires policy_runtime.model to be a torch.nn.Module")
    if tokenizer is None:
        raise TypeError("RL trainer requires policy_runtime.tokenizer")

    optimizer = _build_optimizer(model, config.get("optimizer", {}))
    loss_config = config.get("loss", {})
    if not isinstance(loss_config, Mapping):
        raise ValueError("loss config must be a mapping")
    trainer_config = RLTrainingConfig(
        min_group_size=int(loss_config.get("min_group_size", 2)),
        group_by=tuple(loss_config.get("group_by", ("recipe_stage", "route"))),
        clip_epsilon=float(loss_config.get("clip_epsilon", 0.2)),
        max_grad_norm=_optional_float(loss_config.get("max_grad_norm")),
        bos_token_id=_optional_int(loss_config.get("bos_token_id")),
        expected_old_policy_fingerprint=_optional_str(loss_config.get("expected_old_policy_fingerprint")),
    )
    return RLTrainer(model=model, tokenizer=tokenizer, optimizer=optimizer, config=trainer_config)


def compute_selected_token_logprobs(
    model: torch.nn.Module,
    tokenizer: Any,
    records: Sequence[RolloutRecord],
    batch: GRPORolloutBatch,
    *,
    prompt_token_ids_by_phase: PhaseTokenMap | None = None,
    completion_token_ids_by_phase: PhaseTokenMap | None = None,
    bos_token_id: int | None = None,
) -> torch.Tensor:
    """Compute model logprobs for credited rollout completion tokens.

    Rollout JSON intentionally does not expose train-only token IDs. Callers
    should pass train-only prompt and completion token maps keyed by rollout and
    phase. A BOS token is only used when prompt token IDs are absent for a phase.
    Uncredited positions are zero-filled because the loss masks them out.
    """

    if batch.num_examples == 0:
        raise ValueError("cannot compute logprobs for an empty GRPO batch")

    device = _model_device(model)
    bos = _optional_bos_token_id(tokenizer, bos_token_id)
    records_by_id = _records_by_id(records)
    logprobs_by_rollout: dict[str, torch.Tensor] = {}

    for rollout_id in {example.rollout_id for example in batch.examples}:
        record = records_by_id.get(rollout_id)
        if record is None:
            raise ValueError(f"batch example references unknown rollout_id {rollout_id!r}")
        logprobs_by_rollout[rollout_id] = _rollout_completion_logprobs(
            model,
            record,
            batch.sequence_length,
            prompt_token_ids_by_phase=prompt_token_ids_by_phase,
            completion_token_ids_by_phase=completion_token_ids_by_phase,
            bos_token_id=bos,
            device=device,
        )

    result = torch.zeros(
        (batch.num_examples, batch.sequence_length),
        dtype=torch.float32,
        device=device,
    )
    for row, example in enumerate(batch.examples):
        rollout_logprobs = logprobs_by_rollout[example.rollout_id]
        result[row, example.token_start : example.token_end] = rollout_logprobs[
            example.token_start : example.token_end
        ]
    return result


def run_rl_optimizer_step(
    model: torch.nn.Module,
    optimizer: torch.optim.Optimizer,
    records: Sequence[RolloutRecord],
    *,
    tokenizer: Any,
    old_logprobs: torch.Tensor | None = None,
    reference_policy_logprobs: torch.Tensor | None = None,
    reference_policy_model: torch.nn.Module | None = None,
    prompt_token_ids_by_phase: PhaseTokenMap | None = None,
    completion_token_ids_by_phase: PhaseTokenMap | None = None,
    config: RLTrainingConfig | None = None,
) -> RLTrainingStepResult:
    """Run one real policy-gradient optimizer step over rollout credit events."""

    cfg = config or RLTrainingConfig()
    batch = build_grpo_rollout_batch(
        records,
        min_group_size=cfg.min_group_size,
        group_by=cfg.group_by,
        device=_model_device(model),
    )
    new_logprobs = compute_selected_token_logprobs(
        model,
        tokenizer,
        records,
        batch,
        prompt_token_ids_by_phase=prompt_token_ids_by_phase,
        completion_token_ids_by_phase=completion_token_ids_by_phase,
        bos_token_id=cfg.bos_token_id,
    )
    reference_logprobs, reference_kind = _resolve_reference_logprobs(
        model=model,
        tokenizer=tokenizer,
        records=records,
        batch=batch,
        old_logprobs=old_logprobs,
        reference_policy_logprobs=reference_policy_logprobs,
        reference_policy_model=reference_policy_model,
        prompt_token_ids_by_phase=prompt_token_ids_by_phase,
        completion_token_ids_by_phase=completion_token_ids_by_phase,
        config=cfg,
    )

    optimizer.zero_grad(set_to_none=True)
    loss = clipped_policy_gradient_loss(
        new_logprobs,
        reference_logprobs.to(device=new_logprobs.device, dtype=new_logprobs.dtype),
        batch,
        clip_epsilon=cfg.clip_epsilon,
    )
    if not torch.isfinite(loss):
        raise ValueError("policy-gradient loss is not finite")
    loss.backward()
    grad_norm = _grad_norm(model, max_grad_norm=cfg.max_grad_norm)
    optimizer.step()
    optimizer.zero_grad(set_to_none=True)

    return RLTrainingStepResult(
        loss=float(loss.detach().cpu().item()),
        grad_norm=grad_norm,
        num_examples=batch.num_examples,
        num_credited_tokens=int(batch.token_mask.sum().detach().cpu().item()),
        mean_reward=float(batch.rewards.detach().mean().cpu().item()),
        mean_advantage=float(batch.advantages.detach().mean().cpu().item()),
        reference_logprob_kind=reference_kind,
    )


def _resolve_reference_logprobs(
    *,
    model: torch.nn.Module,
    tokenizer: Any,
    records: Sequence[RolloutRecord],
    batch: GRPORolloutBatch,
    old_logprobs: torch.Tensor | None,
    reference_policy_logprobs: torch.Tensor | None,
    reference_policy_model: torch.nn.Module | None,
    prompt_token_ids_by_phase: PhaseTokenMap | None,
    completion_token_ids_by_phase: PhaseTokenMap | None,
    config: RLTrainingConfig,
) -> tuple[torch.Tensor, ReferenceLogprobKind]:
    supplied = [
        old_logprobs is not None,
        reference_policy_logprobs is not None,
        reference_policy_model is not None,
    ]
    if sum(supplied) > 1:
        raise ValueError("provide at most one of old_logprobs, reference_policy_logprobs, or reference_policy_model")

    if old_logprobs is not None:
        reference = old_logprobs.detach()
        kind: ReferenceLogprobKind = "old_policy"
    elif reference_policy_logprobs is not None:
        reference = reference_policy_logprobs.detach()
        kind = "reference_policy"
    elif _records_have_old_logprobs(records):
        reference = old_logprobs_from_records(
            records,
            batch,
            expected_policy_fingerprint=config.expected_old_policy_fingerprint,
        ).detach()
        kind = "old_policy"
    else:
        if reference_policy_model is None:
            raise ValueError("old logprobs are missing from records; provide old_logprobs or reference_policy_model")
        with torch.no_grad():
            reference = compute_selected_token_logprobs(
                reference_policy_model,
                tokenizer,
                records,
                batch,
                prompt_token_ids_by_phase=prompt_token_ids_by_phase,
                completion_token_ids_by_phase=completion_token_ids_by_phase,
                bos_token_id=config.bos_token_id,
            ).detach()
        kind = "reference_policy"

    if reference.shape != batch.token_mask.shape:
        raise ValueError(
            f"reference logprobs shape {tuple(reference.shape)} must match batch token_mask shape {tuple(batch.token_mask.shape)}"
        )
    if not torch.is_floating_point(reference):
        raise TypeError("reference logprobs must be a floating point tensor")
    if not torch.isfinite(reference).all():
        raise ValueError("reference logprobs must contain only finite values")
    if config.reference_logprob_kind != kind and (old_logprobs is not None or reference_policy_logprobs is not None):
        kind = config.reference_logprob_kind
    return reference, kind


def old_logprobs_from_records(
    records: Sequence[RolloutRecord],
    batch: GRPORolloutBatch,
    *,
    expected_policy_fingerprint: str | None = None,
) -> torch.Tensor:
    """Build masked old-policy logprobs from rollout-time train traces."""

    records_by_id = _records_by_id(records)
    result = torch.zeros(batch.token_mask.shape, dtype=torch.float32, device=batch.device)
    for row, example in enumerate(batch.examples):
        record = records_by_id.get(example.rollout_id)
        if record is None:
            raise ValueError(f"batch example references unknown rollout_id {example.rollout_id!r}")
        phase = _phase_record(record, example.phase)
        if phase is None or phase.train_trace is None:
            raise ValueError(f"missing old logprob train trace for rollout {example.rollout_id!r} phase {example.phase!r}")
        trace = phase.train_trace
        if trace.policy_id != example.policy or trace.phase_id != example.phase:
            raise ValueError(
                f"train trace for rollout {example.rollout_id!r} phase {example.phase!r} "
                f"belongs to {trace.policy_id}/{trace.phase_id}"
            )
        if expected_policy_fingerprint is not None:
            require_matching_policy_fingerprint(
                trace.model_fingerprint,
                expected_policy_fingerprint,
                role="old_policy",
            )
        span = example.token_end - example.token_start
        if len(trace.completion_logprobs) != span:
            raise ValueError(
                f"old logprob count {len(trace.completion_logprobs)} for rollout {example.rollout_id!r} "
                f"phase {example.phase!r} does not match credited span length {span}"
            )
        if len(trace.completion_token_ids) != span:
            raise ValueError(
                f"completion token count {len(trace.completion_token_ids)} for rollout {example.rollout_id!r} "
                f"phase {example.phase!r} does not match credited span length {span}"
            )
        values = torch.tensor(trace.completion_logprobs, dtype=torch.float32, device=batch.device)
        if not torch.isfinite(values).all():
            raise ValueError(f"old logprobs for rollout {example.rollout_id!r} phase {example.phase!r} are not finite")
        result[row, example.token_start : example.token_end] = values
    return result


def _rollout_completion_logprobs(
    model: torch.nn.Module,
    record: RolloutRecord,
    sequence_length: int,
    *,
    prompt_token_ids_by_phase: PhaseTokenMap | None,
    completion_token_ids_by_phase: PhaseTokenMap | None,
    bos_token_id: int | None,
    device: torch.device,
) -> torch.Tensor:
    logprobs = torch.zeros((sequence_length,), dtype=torch.float32, device=device)
    filled = torch.zeros((sequence_length,), dtype=torch.bool, device=device)
    spans = _phase_spans(record)
    if not spans:
        raise ValueError(f"rollout {record.rollout_id!r} has no token spans for credited policy phases")

    for phase, span in sorted(spans.items(), key=lambda item: item[1].start):
        completion_ids = _phase_token_ids(
            record,
            phase,
            completion_token_ids_by_phase,
            attrs=("completion_token_ids", "phase_token_ids", "token_ids"),
            label="completion",
        )
        expected = span.end - span.start
        if len(completion_ids) != expected:
            raise ValueError(
                f"rollout {record.rollout_id!r} phase {phase!r} has {len(completion_ids)} completion token ids, "
                f"but token span [{span.start}, {span.end}) requires {expected}"
            )
        if span.end > sequence_length:
            raise ValueError(
                f"rollout {record.rollout_id!r} phase {phase!r} token span ends at {span.end}, "
                f"past sequence_length {sequence_length}"
            )
        prompt_ids = _phase_token_ids(
            record,
            phase,
            prompt_token_ids_by_phase,
            attrs=("prompt_token_ids", "input_token_ids"),
            label="prompt",
            required=False,
        )
        phase_logprobs = _completion_logprobs_from_prompt(
            model,
            prompt_ids,
            completion_ids,
            bos_token_id=bos_token_id,
            device=device,
        )
        for offset, value in enumerate(phase_logprobs):
            slot = span.start + offset
            if filled[slot]:
                raise ValueError(f"rollout {record.rollout_id!r} has overlapping token spans at position {slot}")
            logprobs[slot] = value
            filled[slot] = True

    credited_positions = _credited_positions(record)
    if not credited_positions:
        raise ValueError(f"rollout {record.rollout_id!r} has no credited token positions")
    missing = [position for position in credited_positions if not bool(filled[position].detach().cpu().item())]
    if missing:
        preview = ", ".join(str(index) for index in missing[:5])
        raise ValueError(f"rollout {record.rollout_id!r} is missing logprobs for credited positions: {preview}")
    return logprobs


def _records_have_old_logprobs(records: Sequence[RolloutRecord]) -> bool:
    return any(phase.train_trace is not None for record in records for phase in record.phases)


def _phase_record(record: RolloutRecord, phase_id: str) -> PhaseExecutionRecord | None:
    for phase in record.phases:
        if phase.id == phase_id:
            return phase
    return None


def _phase_spans(record: RolloutRecord) -> dict[str, TokenSpan]:
    spans: dict[str, TokenSpan] = {}
    for phase in record.phases:
        if phase.token_span is not None:
            spans[phase.id] = phase.token_span
    for credit in record.credit_events:
        if credit.token_span is not None:
            existing = spans.get(credit.phase)
            if existing is not None and existing != credit.token_span:
                raise ValueError(f"rollout {record.rollout_id!r} has conflicting token spans for phase {credit.phase!r}")
            spans[credit.phase] = credit.token_span
    return spans


def _credited_positions(record: RolloutRecord) -> list[int]:
    positions: list[int] = []
    for credit in record.credit_events:
        if credit.token_span is None:
            continue
        positions.extend(range(credit.token_span.start, credit.token_span.end))
    return positions


def _phase_token_ids(
    record: RolloutRecord,
    phase: str,
    token_ids_by_phase: PhaseTokenMap | None,
    *,
    attrs: tuple[str, ...],
    label: str,
    required: bool = True,
) -> tuple[int, ...]:
    from_record = _phase_record_token_ids(record, phase, attrs)
    if from_record is not None:
        return from_record
    if token_ids_by_phase is None:
        if not required:
            return ()
        raise ValueError(
            f"rollout {record.rollout_id!r} phase {phase!r} has no train-only {label} token ids; "
            f"pass {label}_token_ids_by_phase"
        )

    value: Sequence[int] | None = None
    nested = token_ids_by_phase.get(record.rollout_id)  # type: ignore[attr-defined]
    if isinstance(nested, Mapping):
        value = nested.get(phase)
    if value is None:
        value = token_ids_by_phase.get((record.rollout_id, phase))  # type: ignore[union-attr]
    if value is None:
        value = token_ids_by_phase.get(f"{record.rollout_id}:{phase}")  # type: ignore[union-attr]
    if value is None:
        if not required:
            return ()
        raise ValueError(f"missing {label} token ids for rollout {record.rollout_id!r} phase {phase!r}")
    return tuple(int(token_id) for token_id in value)


def _phase_record_token_ids(
    record: RolloutRecord,
    phase: str,
    attrs: tuple[str, ...],
) -> tuple[int, ...] | None:
    for phase_record in record.phases:
        if phase_record.id != phase:
            continue
        for attr in attrs:
            value = getattr(phase_record, attr, None)
            if value:
                return tuple(int(token_id) for token_id in value)
    return None


def _completion_logprobs_from_prompt(
    model: torch.nn.Module,
    prompt_token_ids: Sequence[int],
    completion_token_ids: Sequence[int],
    *,
    bos_token_id: int | None,
    device: torch.device,
) -> torch.Tensor:
    if not completion_token_ids:
        raise ValueError("cannot score an empty completion token sequence")
    if not prompt_token_ids and bos_token_id is None:
        raise ValueError("prompt token ids or bos_token_id are required to score completion logprobs")

    prefix = list(prompt_token_ids) if prompt_token_ids else [int(bos_token_id)]
    sequence = prefix + list(completion_token_ids)
    input_values = sequence[:-1]
    target_values = sequence[1:]
    completion_start = len(prefix) - 1
    completion_end = completion_start + len(completion_token_ids)

    input_ids = torch.tensor([input_values], dtype=torch.long, device=device)
    target_ids = torch.tensor([target_values], dtype=torch.long, device=device)
    selected_targets = target_ids[:, completion_start:completion_end]
    outputs = model(input_ids)
    logits = _extract_model_logits(outputs)
    if logits.ndim != 3:
        raise RuntimeError(f"model logits must be rank 3 [batch, seq, vocab], got rank {logits.ndim}")
    if logits.shape[:2] != input_ids.shape:
        raise RuntimeError(
            f"model logits shape {tuple(logits.shape[:2])} must match input_ids shape {tuple(input_ids.shape)}"
        )
    if logits.shape[-1] <= int(selected_targets.max().item()):
        raise ValueError(
            f"model vocab size {logits.shape[-1]} cannot score token id {int(selected_targets.max().item())}"
        )
    selected_logits = logits[:, completion_start:completion_end, :]
    selected_logprobs = torch.log_softmax(selected_logits, dim=-1)
    return selected_logprobs.gather(dim=-1, index=selected_targets.unsqueeze(-1)).squeeze(0).squeeze(-1)


def _extract_model_logits(outputs: Any) -> torch.Tensor:
    if isinstance(outputs, torch.Tensor):
        return outputs
    if isinstance(outputs, Mapping) and "logits" in outputs:
        return outputs["logits"]
    if hasattr(outputs, "logits"):
        return outputs.logits
    if isinstance(outputs, tuple) and outputs:
        return outputs[0]
    raise RuntimeError("model forward did not return logits")


def _optional_bos_token_id(tokenizer: Any, explicit_bos_token_id: int | None) -> int | None:
    if explicit_bos_token_id is not None:
        return int(explicit_bos_token_id)
    value = getattr(tokenizer, "bos_token_id", None)
    return int(value) if value is not None else None


def _records_by_id(records: Sequence[RolloutRecord]) -> dict[str, RolloutRecord]:
    result: dict[str, RolloutRecord] = {}
    for record in records:
        if record.rollout_id in result:
            raise ValueError(f"duplicate rollout_id {record.rollout_id!r}")
        result[record.rollout_id] = record
    return result


def _sample_records_from_rollout_result(rollout_result: Any) -> tuple[RolloutRecord, ...]:
    sample = getattr(rollout_result, "sample", None)
    records = getattr(sample, "records", None)
    if records is None:
        raise TypeError("rollout_result must provide sample.records")
    if not isinstance(records, Sequence):
        raise TypeError("rollout_result.sample.records must be a sequence")
    if not records:
        raise ValueError("rollout_result.sample.records is empty")
    return tuple(records)


def _build_optimizer(model: torch.nn.Module, optimizer_config: object) -> torch.optim.Optimizer:
    if not isinstance(optimizer_config, Mapping):
        raise ValueError("optimizer config must be a mapping")
    name = str(optimizer_config.get("name", "adamw")).lower()
    lr = float(optimizer_config.get("lr", 1.0e-6))
    if lr <= 0.0 or not math.isfinite(lr):
        raise ValueError("optimizer.lr must be positive and finite")
    weight_decay = float(optimizer_config.get("weight_decay", 0.0))
    if weight_decay < 0.0 or not math.isfinite(weight_decay):
        raise ValueError("optimizer.weight_decay must be non-negative and finite")
    if name == "adamw":
        betas_value = optimizer_config.get("betas", (0.9, 0.95))
        if not isinstance(betas_value, Sequence) or len(betas_value) != 2:
            raise ValueError("optimizer.betas must contain exactly two values")
        betas = (float(betas_value[0]), float(betas_value[1]))
        return torch.optim.AdamW(model.parameters(), lr=lr, betas=betas, weight_decay=weight_decay)
    if name == "sgd":
        return torch.optim.SGD(model.parameters(), lr=lr, weight_decay=weight_decay)
    raise ValueError(f"unsupported optimizer.name: {name!r}")


def _optional_float(value: object) -> float | None:
    if value is None:
        return None
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("optional float config value must be finite")
    return result


def _optional_int(value: object) -> int | None:
    return None if value is None else int(value)


def _optional_str(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError("optional string config value must be a non-empty string when provided")
    return value.strip()


def _model_device(model: torch.nn.Module) -> torch.device:
    for tensor in list(model.parameters()) + list(model.buffers()):
        return tensor.device
    return torch.device("cpu")


def _grad_norm(model: torch.nn.Module, *, max_grad_norm: float | None) -> float:
    parameters = [param for param in model.parameters() if param.grad is not None]
    if not parameters:
        raise ValueError("optimizer step produced no gradients")
    if max_grad_norm is not None:
        if max_grad_norm <= 0.0 or not math.isfinite(max_grad_norm):
            raise ValueError("max_grad_norm must be positive and finite")
        norm = torch.nn.utils.clip_grad_norm_(parameters, max_grad_norm)
        return float(norm.detach().cpu().item())
    squared = torch.zeros((), dtype=torch.float32, device=parameters[0].grad.device)
    for param in parameters:
        grad = param.grad
        assert grad is not None
        squared = squared + grad.detach().float().pow(2).sum()
    norm = torch.sqrt(squared)
    if not torch.isfinite(norm):
        raise ValueError("gradient norm is not finite")
    return float(norm.detach().cpu().item())
