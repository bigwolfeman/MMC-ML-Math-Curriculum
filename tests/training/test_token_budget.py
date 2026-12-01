import pytest
import torch

from olympiad_data.training.token_budget import (
    TokenBudgetState,
    crossed_token_milestones,
)


def test_token_budget_counts_nonpad_and_supervised_by_named_source():
    state = TokenBudgetState(target_stage1_tokens=7)
    attention = torch.tensor([[1, 1, 1, 0], [1, 1, 1, 1]])
    labels = torch.tensor([[3, 4, -100, -100], [5, 6, 7, 8]])
    state.update(
        attention,
        labels,
        source_names=("formal", "fineweb"),
        source_roles=("olympiad", "prose"),
        stage1_active=True,
    )
    assert state.global_nonpad_tokens == 7
    assert state.stage1_nonpad_tokens == 7
    assert state.stage1_complete
    assert state.nonpad_tokens_by_source == {"olympiad/formal": 3, "prose/fineweb": 4}
    assert state.supervised_tokens_by_source == {"olympiad/formal": 2, "prose/fineweb": 4}


def test_token_budget_resume_is_exact_and_target_is_immutable():
    original = TokenBudgetState(target_stage1_tokens=10)
    original.update(
        torch.ones((1, 4), dtype=torch.long),
        torch.tensor([[1, 2, 3, 4]]),
        source_names=("compiler",),
        source_roles=("alignment",),
        stage1_active=True,
    )
    restored = TokenBudgetState(target_stage1_tokens=10)
    restored.load_state_dict(original.state_dict())
    assert restored.state_dict() == original.state_dict()

    incompatible = TokenBudgetState(target_stage1_tokens=11)
    with pytest.raises(ValueError, match="token target changed"):
        incompatible.load_state_dict(original.state_dict())


def test_crossed_token_milestones_handles_overshoot_and_completed_set():
    assert crossed_token_milestones(
        24_999_000,
        50_001_000,
        [0, 25_000_000, 50_000_000, 75_000_000],
        {25_000_000},
    ) == [50_000_000]


def test_crossed_token_milestones_rejects_ambiguous_schedule():
    with pytest.raises(ValueError, match="sorted and unique"):
        crossed_token_milestones(0, 10, [10, 5, 10])
