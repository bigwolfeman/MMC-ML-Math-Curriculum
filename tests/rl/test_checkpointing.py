from __future__ import annotations

import copy
import random
from collections.abc import Mapping
from typing import Any

import pytest
import torch

from olympiad_data.rl.checkpointing import (
    RLCheckpointConfigMismatchError,
    RLCheckpointManifest,
    load_rl_checkpoint,
    load_rl_checkpoint_manifest,
    save_rl_checkpoint,
)


class TinyPolicy(torch.nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.linear = torch.nn.Linear(3, 2)

    def forward(self, values: torch.Tensor) -> torch.Tensor:
        return self.linear(values)


def _step(model: TinyPolicy, optimizer: torch.optim.Optimizer) -> None:
    inputs = torch.tensor([[1.0, -2.0, 0.5], [0.25, 1.5, -1.0]])
    targets = torch.tensor([[0.5, -0.25], [1.0, 0.75]])
    optimizer.zero_grad(set_to_none=True)
    loss = torch.nn.functional.mse_loss(model(inputs), targets)
    loss.backward()
    optimizer.step()
    optimizer.zero_grad(set_to_none=True)


def _clone_state_dict(state_dict: Mapping[str, torch.Tensor]) -> dict[str, torch.Tensor]:
    return {key: value.detach().clone() for key, value in state_dict.items()}


def _assert_state_dict_close(actual: Mapping[str, torch.Tensor], expected: Mapping[str, torch.Tensor]) -> None:
    assert actual.keys() == expected.keys()
    for key, expected_value in expected.items():
        assert torch.allclose(actual[key], expected_value), key


def _assert_nested_equal(actual: Any, expected: Any) -> None:
    if isinstance(expected, torch.Tensor):
        assert isinstance(actual, torch.Tensor)
        assert torch.allclose(actual, expected)
        return
    if isinstance(expected, Mapping):
        assert isinstance(actual, Mapping)
        assert actual.keys() == expected.keys()
        for key in expected:
            _assert_nested_equal(actual[key], expected[key])
        return
    if isinstance(expected, list):
        assert isinstance(actual, list)
        assert len(actual) == len(expected)
        for actual_item, expected_item in zip(actual, expected, strict=True):
            _assert_nested_equal(actual_item, expected_item)
        return
    assert actual == expected


def test_checkpoint_manifest_round_trips_and_restores_state_rng_and_metadata(tmp_path):
    torch.manual_seed(123)
    random.seed(456)
    model = TinyPolicy()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)
    _step(model, optimizer)

    expected_model_state = _clone_state_dict(model.state_dict())
    expected_optimizer_state = copy.deepcopy(optimizer.state_dict())
    manifest = save_rl_checkpoint(
        tmp_path,
        run_id="run-a",
        step=7,
        model=model,
        optimizer=optimizer,
        config_hash="cfg-a",
        curriculum_state={"stage": 2, "success_ema": 0.75},
        rollout_cursor={"source": "train", "offset": 19},
    )
    expected_next_torch = torch.rand(4)
    expected_next_python = random.random()

    with torch.no_grad():
        for parameter in model.parameters():
            parameter.add_(100.0)
    optimizer.state.clear()
    torch.manual_seed(999)
    random.seed(999)

    result = load_rl_checkpoint(
        tmp_path,
        model=model,
        optimizer=optimizer,
        expected_config_hash="cfg-a",
    )
    loaded_manifest = load_rl_checkpoint_manifest(tmp_path / "manifest.json")

    assert manifest == loaded_manifest
    assert isinstance(result.manifest, RLCheckpointManifest)
    assert result.manifest.run_id == "run-a"
    assert result.manifest.step == 7
    assert result.curriculum_state == {"stage": 2, "success_ema": 0.75}
    assert result.rollout_cursor == {"source": "train", "offset": 19}
    _assert_state_dict_close(model.state_dict(), expected_model_state)
    _assert_nested_equal(optimizer.state_dict(), expected_optimizer_state)
    assert torch.allclose(torch.rand(4), expected_next_torch)
    assert random.random() == pytest.approx(expected_next_python)


def test_resumed_two_step_run_matches_uninterrupted_two_step_run(tmp_path):
    torch.manual_seed(321)
    uninterrupted = TinyPolicy()
    interrupted = copy.deepcopy(uninterrupted)
    uninterrupted_optimizer = torch.optim.SGD(uninterrupted.parameters(), lr=0.05, momentum=0.9)
    interrupted_optimizer = torch.optim.SGD(interrupted.parameters(), lr=0.05, momentum=0.9)

    _step(uninterrupted, uninterrupted_optimizer)
    _step(interrupted, interrupted_optimizer)
    save_rl_checkpoint(
        tmp_path,
        run_id="run-b",
        step=1,
        model=interrupted,
        optimizer=interrupted_optimizer,
        config_hash="cfg-b",
    )

    _step(uninterrupted, uninterrupted_optimizer)
    with torch.no_grad():
        for parameter in interrupted.parameters():
            parameter.zero_()
    interrupted_optimizer.state.clear()

    load_rl_checkpoint(
        tmp_path,
        model=interrupted,
        optimizer=interrupted_optimizer,
        expected_config_hash="cfg-b",
    )
    _step(interrupted, interrupted_optimizer)

    _assert_state_dict_close(interrupted.state_dict(), uninterrupted.state_dict())
    _assert_nested_equal(interrupted_optimizer.state_dict(), uninterrupted_optimizer.state_dict())


def test_checkpoint_config_mismatch_refuses_resume_unless_drift_is_allowed(tmp_path):
    model = TinyPolicy()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
    save_rl_checkpoint(
        tmp_path,
        run_id="run-c",
        step=0,
        model=model,
        optimizer=optimizer,
        config_hash="original-cfg",
    )

    with pytest.raises(RLCheckpointConfigMismatchError, match="config_hash"):
        load_rl_checkpoint(
            tmp_path,
            model=model,
            optimizer=optimizer,
            expected_config_hash="changed-cfg",
        )

    result = load_rl_checkpoint(
        tmp_path,
        model=model,
        optimizer=optimizer,
        expected_config_hash="changed-cfg",
        allow_config_drift=True,
    )
    assert result.manifest.config_hash == "original-cfg"
