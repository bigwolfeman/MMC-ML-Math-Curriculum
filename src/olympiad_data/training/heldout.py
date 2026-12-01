"""Held-out loss for loss-mode graduation.

``heldout_token_nll`` scores one held-out batch (``CurriculumSampler.
get_heldout_batch``) under the model: the mean next-token negative
log-likelihood over the supervised positions (labels != -100), with no answer
weighting and no focal term. That is the number ``CompletionCriteria.
loss_threshold`` is compared against, so a threshold of 0.001 means a mean
token NLL of 0.001 nats on data the stage never trained on.
"""
from __future__ import annotations

from typing import Any

import torch
import torch.nn.functional as F

from olympiad_data.training.teacher_forcing import align_causal_labels

__all__ = ["heldout_token_nll"]


def _logits(output: Any) -> torch.Tensor:
    if isinstance(output, dict):
        return output["logits"]
    if torch.is_tensor(output):
        return output
    logits = getattr(output, "logits", None)
    if logits is None:
        raise TypeError(f"model output has no logits: {type(output).__name__}")
    return logits


def heldout_token_nll(
    model: torch.nn.Module,
    input_ids: torch.Tensor,
    labels: torch.Tensor,
    attention_mask: torch.Tensor,
    *,
    use_amp: bool = False,
) -> float:
    """Mean token NLL of ``labels`` given ``input_ids`` (next-token aligned).

    Rows are right-padded; each is scored alone and cut to its
    ``attention_mask`` length, so peak memory is one row's ``[T, vocab]``
    logits in fp32 and padding costs nothing. The model's train/eval mode is
    restored.

    Raises:
        ValueError: the batch has no supervised position.
    """
    aligned = align_causal_labels(labels)
    supervised = int((aligned != -100).sum())
    if supervised == 0:
        raise ValueError("held-out batch has no supervised token")
    was_training = model.training
    model.eval()
    total = torch.zeros((), dtype=torch.float64, device=input_ids.device)
    try:
        with torch.no_grad():
            for row in range(input_ids.shape[0]):
                length = int(attention_mask[row].sum())
                target = aligned[row, :length]
                keep = target != -100
                if not bool(keep.any()):
                    continue
                ids = input_ids[row:row + 1, :length]
                if use_amp and input_ids.is_cuda:
                    with torch.amp.autocast(device_type="cuda", dtype=torch.bfloat16):
                        logits = _logits(model(input_ids=ids))
                else:
                    logits = _logits(model(input_ids=ids))
                logits = logits[0].float()
                total += F.cross_entropy(
                    logits[keep], target[keep], reduction="sum"
                ).double()
    finally:
        model.train(was_training)
    return float(total.item() / supervised)
