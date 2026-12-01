"""Preflight checks for RL training runs."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import torch

from olympiad_data.rl.experiment import compile_experiment_tasks, compile_selected_experiment
from olympiad_data.rl.run_config import RLRunBundle
from olympiad_data.rl.schema import PolicyCallPhaseSpec


@dataclass(frozen=True, slots=True)
class TokenizationPreflightResult:
    checked_texts: int
    checked_tokens: int


def preflight_rollout_tokenization(
    bundle: RLRunBundle,
    *,
    policy_runtime: Any,
) -> TokenizationPreflightResult:
    """Tokenize public rollout prompt surfaces before training starts.

    The rollout executor intentionally records runtime failures as rollout
    terminal errors. For compact-vocab training, OOV prompt drift should abort
    the run before any rollout artifacts or optimizer steps are produced.
    """

    tokenizer = getattr(policy_runtime, "tokenizer", None)
    if tokenizer is None:
        raise TypeError("tokenization preflight requires policy_runtime.tokenizer")

    experiment = compile_selected_experiment(bundle.selection)
    policy_phases = [
        phase
        for phase in experiment.graph.spec.phases.values()
        if isinstance(phase, PolicyCallPhaseSpec)
    ]
    checked_texts = 0
    checked_tokens = 0
    for split, count in (("sample", bundle.sample_count), ("eval", bundle.eval_count)):
        if count <= 0:
            continue
        sources = compile_experiment_tasks(bundle.selection, count=count, split=split)
        for source in sources:
            checked_tokens += _tokenize_text(
                tokenizer,
                source.task.problem,
                label=f"{split}[{source.source_index}].source.problem",
            )
            checked_texts += 1
            for phase in policy_phases:
                checked_tokens += _tokenize_text(
                    tokenizer,
                    phase.prompt_template,
                    label=f"{split}[{source.source_index}].phase.{phase.id}.template",
                )
                checked_texts += 1
                if "source.problem" in set(phase.inputs.values()):
                    prompt = f"{phase.prompt_template}\nsource.problem: {source.task.problem}".strip()
                    checked_tokens += _tokenize_text(
                        tokenizer,
                        prompt,
                        label=f"{split}[{source.source_index}].phase.{phase.id}.source_prompt",
                    )
                    checked_texts += 1
    return TokenizationPreflightResult(checked_texts=checked_texts, checked_tokens=checked_tokens)


def _tokenize_text(tokenizer: Any, text: str, *, label: str) -> int:
    try:
        if callable(tokenizer):
            encoded = tokenizer(text, return_tensors="pt")
        elif hasattr(tokenizer, "encode"):
            encoded = tokenizer.encode(text, return_tensors="pt")
        else:
            raise TypeError("tokenizer must be callable or provide encode()")
    except Exception as exc:
        raise RuntimeError(f"tokenization preflight failed for {label}: {exc}") from exc
    input_ids = _input_ids(encoded)
    if input_ids.numel() == 0:
        raise RuntimeError(f"tokenization preflight produced no tokens for {label}")
    return int(input_ids.numel())


def _input_ids(encoded: Any) -> torch.Tensor:
    if isinstance(encoded, torch.Tensor):
        return encoded
    if isinstance(encoded, Mapping):
        value = encoded.get("input_ids")
        if value is None:
            raise RuntimeError("tokenizer output did not include input_ids")
        return torch.as_tensor(value)
    return torch.as_tensor(encoded)
