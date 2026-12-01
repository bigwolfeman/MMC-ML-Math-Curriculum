from __future__ import annotations

import torch
from torch import nn

from scripts.eval_math_checkpoint import normalize_state_dict_for_model


def test_normalize_strips_training_wrapper_prefix_for_raw_eval_model() -> None:
    raw_model = nn.Sequential(nn.Linear(3, 4), nn.Linear(4, 2))
    wrapped_state = {
        f"model.{key}": value.clone()
        for key, value in raw_model.state_dict().items()
    }

    normalized, stats = normalize_state_dict_for_model(wrapped_state, raw_model)

    assert normalized.keys() == raw_model.state_dict().keys()
    assert stats["wrapper_prefix"] == len(wrapped_state)
    assert stats["unmatched"] == 0
    for key, expected in raw_model.state_dict().items():
        torch.testing.assert_close(normalized[key], expected)


def test_normalize_preserves_legitimate_model_submodule_prefix() -> None:
    class Owner(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.model = nn.Linear(3, 2)

    owner = Owner()
    state = {key: value.clone() for key, value in owner.state_dict().items()}

    normalized, stats = normalize_state_dict_for_model(state, owner)

    assert normalized.keys() == owner.state_dict().keys()
    assert stats["wrapper_prefix"] == 0
    assert stats["unmatched"] == 0
