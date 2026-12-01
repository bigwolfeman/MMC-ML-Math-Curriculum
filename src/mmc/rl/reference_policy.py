"""Reference-policy and KL utilities for RL losses."""

from __future__ import annotations

import copy
from typing import Any, Literal

import torch


Reduction = Literal["mean", "sum", "none"]


def copy_frozen_reference_policy(
    model: torch.nn.Module,
    *,
    eval_mode: bool = True,
) -> torch.nn.Module:
    """Deep-copy ``model`` and freeze the copy for use as a reference policy."""

    reference = copy.deepcopy(model)
    return freeze_reference_policy(reference, eval_mode=eval_mode)


def freeze_reference_policy(model: torch.nn.Module, *, eval_mode: bool = True) -> torch.nn.Module:
    """Disable gradients on every reference-policy parameter and clear old grads."""

    for parameter in model.parameters():
        parameter.requires_grad_(False)
        parameter.grad = None
    if eval_mode:
        model.eval()
    return model


def assert_reference_policy_frozen(model: torch.nn.Module) -> None:
    """Raise if a reference policy can receive parameter gradients."""

    trainable = [name for name, parameter in model.named_parameters() if parameter.requires_grad]
    with_grad = [name for name, parameter in model.named_parameters() if parameter.grad is not None]
    if trainable:
        preview = ", ".join(trainable[:5])
        raise ValueError(f"reference policy has trainable parameters: {preview}")
    if with_grad:
        preview = ", ".join(with_grad[:5])
        raise ValueError(f"reference policy has existing gradients: {preview}")


def compute_selected_token_kl(
    policy_logprobs: torch.Tensor,
    reference_logprobs: torch.Tensor,
    *,
    token_mask: torch.Tensor | None = None,
    reduction: Reduction = "mean",
) -> torch.Tensor:
    """Compute a non-negative selected-token KL estimator from sampled logprobs.

    This is the Schulman k3 estimator over selected action logprobs. Use
    ``compute_token_distribution_kl`` when full vocabulary logits are available.
    """

    if policy_logprobs.shape != reference_logprobs.shape:
        raise ValueError(
            f"policy_logprobs shape {tuple(policy_logprobs.shape)} must match "
            f"reference_logprobs shape {tuple(reference_logprobs.shape)}"
        )
    _require_floating_finite(policy_logprobs, "policy_logprobs")
    _require_floating_finite(reference_logprobs, "reference_logprobs")
    log_ratio = reference_logprobs - policy_logprobs
    selected_kl = torch.exp(log_ratio) - log_ratio - 1.0
    return _reduce(selected_kl, token_mask=token_mask, reduction=reduction)


def compute_token_distribution_kl(
    policy_logits: torch.Tensor,
    reference_logits: torch.Tensor,
    *,
    token_mask: torch.Tensor | None = None,
    reduction: Reduction = "mean",
) -> torch.Tensor:
    """Compute exact KL(policy || reference) over full token distributions."""

    if policy_logits.shape != reference_logits.shape:
        raise ValueError(
            f"policy_logits shape {tuple(policy_logits.shape)} must match "
            f"reference_logits shape {tuple(reference_logits.shape)}"
        )
    if policy_logits.ndim < 1:
        raise ValueError("logits must include a vocabulary dimension")
    _require_floating_finite(policy_logits, "policy_logits")
    _require_floating_finite(reference_logits, "reference_logits")

    policy_logprobs = torch.log_softmax(policy_logits, dim=-1)
    reference_logprobs = torch.log_softmax(reference_logits, dim=-1)
    policy_probs = policy_logprobs.exp()
    token_kl = (policy_probs * (policy_logprobs - reference_logprobs)).sum(dim=-1)
    return _reduce(token_kl, token_mask=token_mask, reduction=reduction)


def compute_reference_token_distribution_kl(
    policy_model: torch.nn.Module,
    reference_model: torch.nn.Module,
    input_ids: torch.Tensor,
    *,
    token_mask: torch.Tensor | None = None,
    reduction: Reduction = "mean",
) -> torch.Tensor:
    """Run policy/reference forwards and compute KL without reference gradients."""

    assert_reference_policy_frozen(reference_model)
    policy_logits = _extract_logits(policy_model(input_ids))
    with torch.no_grad():
        reference_logits = _extract_logits(reference_model(input_ids)).detach()
    return compute_token_distribution_kl(
        policy_logits,
        reference_logits.to(device=policy_logits.device, dtype=policy_logits.dtype),
        token_mask=token_mask,
        reduction=reduction,
    )


def require_matching_policy_fingerprint(
    stored_fingerprint: str,
    expected_fingerprint: str,
    *,
    role: str = "old_policy",
) -> None:
    """Fail closed when rollout policy evidence was produced by a different policy."""

    if not stored_fingerprint:
        raise ValueError(f"{role} stored fingerprint must be non-empty")
    if not expected_fingerprint:
        raise ValueError(f"{role} expected fingerprint must be non-empty")
    if stored_fingerprint != expected_fingerprint:
        raise ValueError(
            f"{role} fingerprint mismatch: rollout has {stored_fingerprint!r}, expected {expected_fingerprint!r}"
        )


def _extract_logits(outputs: Any) -> torch.Tensor:
    if isinstance(outputs, torch.Tensor):
        return outputs
    if isinstance(outputs, dict) and "logits" in outputs:
        return outputs["logits"]
    if hasattr(outputs, "logits"):
        return outputs.logits
    if isinstance(outputs, tuple) and outputs:
        return outputs[0]
    raise RuntimeError("model forward did not return logits")


def _reduce(values: torch.Tensor, *, token_mask: torch.Tensor | None, reduction: Reduction) -> torch.Tensor:
    if reduction not in {"mean", "sum", "none"}:
        raise ValueError(f"unsupported reduction: {reduction!r}")
    if token_mask is not None:
        if token_mask.shape != values.shape:
            raise ValueError(f"token_mask shape {tuple(token_mask.shape)} must match values shape {tuple(values.shape)}")
        mask = token_mask.to(device=values.device, dtype=torch.bool)
        if reduction == "none":
            return torch.where(mask, values, torch.zeros_like(values))
        if not mask.any():
            raise ValueError("token_mask selects no tokens")
        selected = values[mask]
    else:
        selected = values.reshape(-1)
        if reduction == "none":
            return values
    if reduction == "sum":
        return selected.sum()
    return selected.mean()


def _require_floating_finite(value: torch.Tensor, name: str) -> None:
    if not torch.is_floating_point(value):
        raise TypeError(f"{name} must be a floating point tensor")
    if not torch.isfinite(value).all():
        raise ValueError(f"{name} must contain only finite values")


__all__ = [
    "assert_reference_policy_frozen",
    "compute_reference_token_distribution_kl",
    "compute_selected_token_kl",
    "compute_token_distribution_kl",
    "copy_frozen_reference_policy",
    "freeze_reference_policy",
    "require_matching_policy_fingerprint",
]
