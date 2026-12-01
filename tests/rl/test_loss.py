from __future__ import annotations

from dataclasses import replace

import pytest
import torch

from olympiad_data.rl.loss import build_grpo_rollout_batch, clipped_policy_gradient_loss
from olympiad_data.rl.schema import (
    CreditEvent,
    CreditMask,
    RolloutRecord,
    SourceProvenance,
    TerminalStatus,
    TokenSpan,
)


def _record(rollout_id: str, reward: float, *, route: str = "reflection_helped", stage_id: str | None = "5.1") -> RolloutRecord:
    span = TokenSpan(policy="reflector", phase="reflect", start=2, end=5)
    return RolloutRecord(
        rollout_id=rollout_id,
        recipe_id="rl.fixture",
        rollout_graph_id="graph",
        source_provenance=SourceProvenance(recipe_id="rl.fixture", stage_id=stage_id, problem_type="fixture"),
        terminal_status=TerminalStatus.SUCCESS,
        phases=(),
        credit_events=(
            CreditEvent(
                route=route,
                value=reward,
                policy="reflector",
                phase="reflect",
                mask=CreditMask.PHASE_TOKENS,
                token_span=span,
            ),
        ),
        exported_artifacts=(),
        hidden_artifact_count=0,
    )


def test_build_grpo_batch_group_normalizes_by_recipe_stage_and_masks_credit_tokens():
    batch = build_grpo_rollout_batch([_record("r1", 1.0), _record("r2", 3.0)], min_group_size=2)

    assert batch.num_examples == 2
    assert batch.sequence_length == 5
    assert batch.token_mask.tolist() == [
        [False, False, True, True, True],
        [False, False, True, True, True],
    ]
    assert torch.allclose(batch.rewards, torch.tensor([1.0, 3.0]))
    assert torch.allclose(batch.advantages, torch.tensor([-1.0, 1.0]))
    assert {example.group_kind for example in batch.examples} == {"recipe_stage"}


def test_build_grpo_batch_falls_back_to_route_group_when_stage_group_is_too_small():
    batch = build_grpo_rollout_batch(
        [
            _record("r1", 1.0, stage_id="5.1"),
            _record("r2", 3.0, stage_id="5.2"),
        ],
        min_group_size=2,
    )

    assert [example.group_kind for example in batch.examples] == ["route", "route"]
    assert torch.allclose(batch.advantages, torch.tensor([-1.0, 1.0]))


def test_build_grpo_batch_rejects_invalid_rewards_and_spans():
    bad_reward = _record("bad_reward", float("nan"))
    with pytest.raises(ValueError, match="not finite"):
        build_grpo_rollout_batch([bad_reward, _record("good", 1.0)], min_group_size=2)

    bad_span = replace(
        _record("bad_span", 1.0),
        credit_events=(
            CreditEvent(
                route="reflection_helped",
                value=1.0,
                policy="reflector",
                phase="reflect",
                mask=CreditMask.PHASE_TOKENS,
                token_span=TokenSpan(policy="reflector", phase="reflect", start=5, end=5),
            ),
        ),
    )
    with pytest.raises(ValueError, match="invalid token span"):
        build_grpo_rollout_batch([bad_span, _record("good", 2.0)], min_group_size=2)


def test_build_grpo_batch_rejects_insufficient_groups():
    with pytest.raises(ValueError, match="no normalization group"):
        build_grpo_rollout_batch([_record("solo", 1.0)], min_group_size=2)


def test_clipped_policy_gradient_loss_matches_hand_computed_value():
    batch = build_grpo_rollout_batch([_record("r1", 1.0), _record("r2", 3.0)], min_group_size=2)
    old_logprobs = torch.zeros_like(batch.rewards.unsqueeze(1).expand_as(batch.token_mask).float())
    new_logprobs = old_logprobs.clone()

    loss = clipped_policy_gradient_loss(new_logprobs, old_logprobs, batch, clip_epsilon=0.2)

    assert loss.item() == pytest.approx(0.0)

    boosted = new_logprobs.clone()
    boosted[1, 2:5] = torch.log(torch.tensor(2.0))
    clipped_loss = clipped_policy_gradient_loss(boosted, old_logprobs, batch, clip_epsilon=0.2)

    assert clipped_loss.item() == pytest.approx(-0.1)


def test_clipped_policy_gradient_loss_rejects_shape_mismatch_and_nonfinite_inputs():
    batch = build_grpo_rollout_batch([_record("r1", 1.0), _record("r2", 3.0)], min_group_size=2)
    old_logprobs = torch.zeros(batch.token_mask.shape)

    with pytest.raises(ValueError, match="must match batch token_mask"):
        clipped_policy_gradient_loss(torch.zeros((2, 4)), old_logprobs[:, :4], batch)

    bad = old_logprobs.clone()
    bad[0, 2] = float("inf")
    with pytest.raises(ValueError, match="finite"):
        clipped_policy_gradient_loss(bad, old_logprobs, batch)
