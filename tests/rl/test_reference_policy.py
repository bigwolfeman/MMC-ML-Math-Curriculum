from __future__ import annotations

import pytest
import torch

from olympiad_data.rl.reference_policy import (
    assert_reference_policy_frozen,
    compute_reference_token_distribution_kl,
    compute_selected_token_kl,
    compute_token_distribution_kl,
    copy_frozen_reference_policy,
    freeze_reference_policy,
    require_matching_policy_fingerprint,
)


class TinyLM(torch.nn.Module):
    def __init__(self, vocab_size: int = 8) -> None:
        super().__init__()
        self.transition_logits = torch.nn.Embedding(vocab_size, vocab_size)
        torch.nn.init.zeros_(self.transition_logits.weight)

    def forward(self, input_ids: torch.Tensor) -> dict[str, torch.Tensor]:
        return {"logits": self.transition_logits(input_ids)}


def test_copy_frozen_reference_policy_copies_weights_and_disables_gradients():
    policy = TinyLM()
    with torch.no_grad():
        policy.transition_logits.weight[2, 3] = 4.0

    reference = copy_frozen_reference_policy(policy)

    assert reference is not policy
    assert reference.training is False
    assert torch.allclose(reference.transition_logits.weight, policy.transition_logits.weight)
    assert all(not parameter.requires_grad for parameter in reference.parameters())
    assert all(parameter.grad is None for parameter in reference.parameters())
    assert_reference_policy_frozen(reference)


def test_reference_distribution_kl_is_zero_for_identical_snapshot_positive_after_perturbation_and_no_ref_grads():
    policy = TinyLM()
    reference = copy_frozen_reference_policy(policy)
    input_ids = torch.tensor([[0, 1, 2, 3]], dtype=torch.long)
    token_mask = torch.tensor([[True, True, False, True]])

    zero_kl = compute_reference_token_distribution_kl(policy, reference, input_ids, token_mask=token_mask)
    assert zero_kl.item() == pytest.approx(0.0, abs=1e-7)

    with torch.no_grad():
        policy.transition_logits.weight[1, 4] = 2.0
        policy.transition_logits.weight[3, 5] = -1.5

    kl = compute_reference_token_distribution_kl(policy, reference, input_ids, token_mask=token_mask)
    assert kl.item() > 0.0
    kl.backward()

    assert policy.transition_logits.weight.grad is not None
    assert policy.transition_logits.weight.grad.abs().sum().item() > 0.0
    assert all(parameter.grad is None for parameter in reference.parameters())
    assert all(not parameter.requires_grad for parameter in reference.parameters())


def test_distribution_and_selected_token_kl_respect_masks_and_validate_shapes():
    policy_logits = torch.zeros((1, 3, 4))
    reference_logits = policy_logits.clone()
    reference_logits[0, 1, 2] = 2.0
    mask = torch.tensor([[False, True, False]])

    full_kl = compute_token_distribution_kl(policy_logits, reference_logits, token_mask=mask)
    assert full_kl.item() > 0.0
    assert compute_token_distribution_kl(policy_logits, policy_logits, token_mask=mask).item() == pytest.approx(0.0)

    selected_policy = torch.tensor([[-1.0, -2.0, -3.0]])
    selected_reference = torch.tensor([[-1.0, -1.25, -3.0]])
    selected_mask = torch.tensor([[False, True, False]])
    selected_kl = compute_selected_token_kl(selected_policy, selected_reference, token_mask=selected_mask)
    assert selected_kl.item() > 0.0
    assert compute_selected_token_kl(selected_policy, selected_policy, token_mask=selected_mask).item() == pytest.approx(0.0)

    with pytest.raises(ValueError, match="shape"):
        compute_selected_token_kl(selected_policy, selected_reference[:, :2])
    with pytest.raises(ValueError, match="selects no tokens"):
        compute_token_distribution_kl(policy_logits, reference_logits, token_mask=torch.zeros((1, 3), dtype=torch.bool))


def test_reference_policy_assertion_rejects_trainable_or_grad_bearing_params():
    reference = TinyLM()
    with pytest.raises(ValueError, match="trainable"):
        assert_reference_policy_frozen(reference)

    freeze_reference_policy(reference)
    next(reference.parameters()).grad = torch.ones_like(next(reference.parameters()))
    with pytest.raises(ValueError, match="existing gradients"):
        assert_reference_policy_frozen(reference)


def test_require_matching_policy_fingerprint_fails_closed_on_stale_rollout():
    require_matching_policy_fingerprint("policy-a", "policy-a")

    with pytest.raises(ValueError, match="fingerprint mismatch"):
        require_matching_policy_fingerprint("policy-a", "policy-b")
    with pytest.raises(ValueError, match="non-empty"):
        require_matching_policy_fingerprint("", "policy-b")
