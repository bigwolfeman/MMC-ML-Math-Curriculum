"""Deterministic prompt grouping utilities for rollout generation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Protocol, Sequence

from olympiad_data.rl.rollout import PolicyOutput, PolicyRuntime
from olympiad_data.rl.security import stable_json_dumps, to_jsonable


@dataclass(frozen=True, slots=True)
class BatchGroupingKey:
    runtime_id: str
    policy_id: str
    generation_profile: str | None
    max_tokens: int
    generation_config_json: str


@dataclass(frozen=True, slots=True)
class BatchedPromptRequest:
    request_id: str
    phase_id: str
    policy_id: str
    prompt: str
    max_tokens: int
    runtime_id: str = "default"
    generation_profile: str | None = None
    generation_config: Mapping[str, object] | None = None
    provenance: Mapping[str, object] | None = None

    @property
    def grouping_key(self) -> BatchGroupingKey:
        if self.max_tokens < 1:
            raise ValueError(f"request {self.request_id!r} max_tokens must be >= 1")
        return BatchGroupingKey(
            runtime_id=self.runtime_id,
            policy_id=self.policy_id,
            generation_profile=self.generation_profile,
            max_tokens=self.max_tokens,
            generation_config_json=stable_json_dumps(to_jsonable(self.generation_config or {})),
        )


@dataclass(frozen=True, slots=True)
class BatchedPromptGroup:
    key: BatchGroupingKey
    original_indices: tuple[int, ...]
    requests: tuple[BatchedPromptRequest, ...]


@dataclass(frozen=True, slots=True)
class BatchGenerationValue:
    output: PolicyOutput | None = None
    error: str | None = None

    def __post_init__(self) -> None:
        if (self.output is None) == (self.error is None):
            raise ValueError("BatchGenerationValue requires exactly one of output or error")


@dataclass(frozen=True, slots=True)
class BatchedPromptOutcome:
    original_index: int
    request: BatchedPromptRequest
    output: PolicyOutput | None = None
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None


class BatchedPromptRuntime(Protocol):
    def generate_batch(self, requests: Sequence[BatchedPromptRequest]) -> Sequence[BatchGenerationValue]:
        raise NotImplementedError("BatchedPromptRuntime implementations must provide generate_batch()")


class SequentialPolicyRuntimeAdapter:
    """Adapt an existing single-prompt runtime to the batched runtime protocol."""

    def __init__(self, runtime: PolicyRuntime):
        self.runtime = runtime

    def generate_batch(self, requests: Sequence[BatchedPromptRequest]) -> tuple[BatchGenerationValue, ...]:
        values: list[BatchGenerationValue] = []
        for request in requests:
            try:
                values.append(
                    BatchGenerationValue(
                        output=self.runtime.generate(
                            phase_id=request.phase_id,
                            policy_id=request.policy_id,
                            prompt=request.prompt,
                            max_tokens=request.max_tokens,
                            generation_profile=request.generation_profile,
                        )
                    )
                )
            except Exception as exc:
                values.append(BatchGenerationValue(error=str(exc)))
        return tuple(values)


def group_prompt_requests(requests: Sequence[BatchedPromptRequest]) -> tuple[BatchedPromptGroup, ...]:
    """Group prompts by runtime, policy, and generation configuration."""

    grouped: dict[BatchGroupingKey, list[tuple[int, BatchedPromptRequest]]] = {}
    order: list[BatchGroupingKey] = []
    for index, request in enumerate(requests):
        key = request.grouping_key
        if key not in grouped:
            grouped[key] = []
            order.append(key)
        grouped[key].append((index, request))
    return tuple(
        BatchedPromptGroup(
            key=key,
            original_indices=tuple(index for index, _ in grouped[key]),
            requests=tuple(request for _, request in grouped[key]),
        )
        for key in order
    )


def run_batched_prompt_requests(
    requests: Sequence[BatchedPromptRequest],
    runtime: BatchedPromptRuntime,
    *,
    max_batch_size: int | None = None,
) -> tuple[BatchedPromptOutcome, ...]:
    """Execute grouped prompt requests and reconstruct outcomes in original order."""

    if max_batch_size is not None and max_batch_size < 1:
        raise ValueError("max_batch_size must be >= 1")

    outcomes: list[BatchedPromptOutcome | None] = [None] * len(requests)
    for group in group_prompt_requests(requests):
        for chunk_start in range(0, len(group.requests), max_batch_size or len(group.requests) or 1):
            chunk_requests = group.requests[chunk_start : chunk_start + (max_batch_size or len(group.requests))]
            chunk_indices = group.original_indices[chunk_start : chunk_start + len(chunk_requests)]
            values = tuple(runtime.generate_batch(chunk_requests))
            if len(values) != len(chunk_requests):
                raise RuntimeError(
                    "batched runtime returned "
                    f"{len(values)} outputs for {len(chunk_requests)} requests in group {group.key}"
                )
            for original_index, request, value in zip(chunk_indices, chunk_requests, values, strict=True):
                outcomes[original_index] = BatchedPromptOutcome(
                    original_index=original_index,
                    request=request,
                    output=value.output,
                    error=value.error,
                )

    missing = [index for index, outcome in enumerate(outcomes) if outcome is None]
    if missing:
        raise RuntimeError(f"batched runtime did not produce outcomes for indices {missing}")
    return tuple(outcome for outcome in outcomes if outcome is not None)
