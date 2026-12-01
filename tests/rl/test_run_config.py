from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest
import yaml

from olympiad_data.rl.run_config import (
    RLRunBundle,
    build_run_output_dir,
    load_rl_run_config,
)


def _valid_config(selection_ref: str) -> dict:
    return {
        "schema_version": 1,
        "name": "reflect_retry_stage5_smoke",
        "run_id": "run-fixture-001",
        "selection": {"ref": selection_ref},
        "counts": {"sample": 3, "eval": 2},
        "output_root": "outputs/rl",
        "seed": 123,
        "timestamp_ms": 456,
        "telemetry": {"enabled": True, "profile": "basic"},
        "curriculum": {"min_count": 4, "success_threshold": 0.75},
        "loss": {"clip_eps": 0.2},
    }


def _write_yaml(tmp_path, data):
    path = tmp_path / "rl_run.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_valid_mapping_loads_bundle_and_resolves_selection():
    bundle = load_rl_run_config(_valid_config("reflect_retry_stage5"))

    assert isinstance(bundle, RLRunBundle)
    assert bundle.config.name == "reflect_retry_stage5_smoke"
    assert bundle.run_id == "run-fixture-001"
    assert bundle.sample_count == 3
    assert bundle.eval_count == 2
    assert bundle.selection.name == "reflect_retry_stage5"
    assert bundle.output_dir.as_posix() == "outputs/rl/run-fixture-001"
    assert tuple((knob.key, knob.value) for knob in bundle.config.telemetry) == (
        ("enabled", True),
        ("profile", "basic"),
    )

    with pytest.raises(FrozenInstanceError):
        bundle.config.run_id = "mutated"


def test_valid_yaml_loads_with_selection_search_path(tmp_path):
    selection_path = tmp_path / "selection.yaml"
    selection_path.write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "name": "fixture_selection",
                "rollout": {"id": "reflect_retry_reward_v1"},
                "loss": {"id": "grpo_reflection_credit_v1"},
                "telemetry": {"id": "basic_rollout_health_v1"},
                "source": {
                    "kind": "stage_bundle",
                    "sample_stages": ["5.1.1"],
                    "eval_stages": ["5.1.1"],
                    "require_certification": False,
                },
            }
        ),
        encoding="utf-8",
    )
    config_path = _write_yaml(tmp_path, _valid_config("selection"))

    bundle = load_rl_run_config(config_path, selection_search_paths=[tmp_path])

    assert bundle.selection.name == "fixture_selection"
    assert bundle.selection.source.sample_stages == ("5.1.1",)


def test_unknown_top_level_key_is_rejected():
    data = _valid_config("reflect_retry_stage5")
    data["policy_runtime"] = "not_allowed"

    with pytest.raises(ValueError, match="unknown keys"):
        load_rl_run_config(data)


@pytest.mark.parametrize(
    "payload",
    [
        {"telemetry": {"python": "module.func"}},
        {"curriculum": {"nested": {"callback": "module.func"}}},
        {"loss": {"phases": ["attempt_1"]}},
        {"selection": {"ref": "reflect_retry_stage5", "parser": "math_answer"}},
    ],
)
def test_executable_behavior_keys_are_rejected_recursively(payload):
    data = _valid_config("reflect_retry_stage5")
    for section, value in payload.items():
        data[section] = value

    with pytest.raises(ValueError, match="executable/behavior key"):
        load_rl_run_config(data)


def test_declarative_knobs_must_be_scalars():
    data = _valid_config("reflect_retry_stage5")
    data["telemetry"] = {"labels": ["sample", "eval"]}

    with pytest.raises(ValueError, match="telemetry.labels must be a scalar value"):
        load_rl_run_config(data)


def test_output_dir_is_deterministic_with_provided_run_id():
    first = build_run_output_dir("outputs/rl", run_name="ignored-name", run_id="stable-run")
    second = build_run_output_dir("outputs/rl", run_name="other-name", run_id="stable-run")

    assert first == second
    assert first.as_posix() == "outputs/rl/stable-run"


@pytest.mark.parametrize(
    "counts,match",
    [
        ({"sample": 0, "eval": 1}, "counts.sample must be >= 1"),
        ({"sample": 1, "eval": 0}, "counts.eval must be >= 1"),
        ({"sample": True, "eval": 1}, "counts.sample must be an integer"),
        ({"sample": 1}, "missing required keys"),
    ],
)
def test_sample_eval_counts_are_validated(counts, match):
    data = _valid_config("reflect_retry_stage5")
    data["counts"] = counts

    with pytest.raises(ValueError, match=match):
        load_rl_run_config(data)
