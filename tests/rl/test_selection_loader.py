from __future__ import annotations

import pytest
import yaml

import olympiad_data.rl  # noqa: F401 - registers standard RL selections
from olympiad_data.rl.experiment import compile_selected_experiment
from olympiad_data.rl.selection import load_rl_selection, resolve_rl_config_path


def _write_yaml(tmp_path, data):
    path = tmp_path / "rl_config.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def _valid_data():
    return {
        "schema_version": 1,
        "name": "fixture_rl",
        "rollout": {"id": "reflect_retry_reward_v1"},
        "loss": {"id": "grpo_reflection_credit_v1"},
        "telemetry": {"id": "basic_rollout_health_v1"},
        "source": {
            "kind": "stage_bundle",
            "sample_stages": ["5.1.1"],
            "eval_stages": ["5.1.1"],
            "difficulty": 1.0,
            "seed": 7,
            "require_certification": False,
        },
    }


def test_valid_yaml_loads_registered_selection_and_compiles_graph(tmp_path):
    path = _write_yaml(tmp_path, _valid_data())

    selection = load_rl_selection(path)
    compiled = compile_selected_experiment(selection)

    assert selection.name == "fixture_rl"
    assert selection.rollout.id == "reflect_retry_reward_v1"
    assert selection.source.sample_stages == ("5.1.1",)
    assert compiled.graph.spec.id == "reflect_retry_reward_v1"


def test_fixed_task_source_loads_without_stage_bundle_fields(tmp_path):
    data = _valid_data()
    data["source"] = {
        "kind": "fixed_tasks",
        "sample_tasks": [
            {
                "problem": "What is 2 - 2?",
                "answer": "0",
                "stage_id": "rl.smoke",
                "problem_type": "zero_subtraction",
            }
        ],
        "eval_tasks": [{"problem": "What is 3 - 3?", "answer": "0"}],
        "require_certification": False,
        "seed": 123,
    }

    selection = load_rl_selection(_write_yaml(tmp_path, data))

    assert selection.source.kind == "fixed_tasks"
    assert selection.source.sample_stages == ()
    assert selection.source.eval_stages == ()
    assert selection.source.sample_tasks[0].problem == "What is 2 - 2?"
    assert selection.source.sample_tasks[0].answer == "0"
    assert selection.source.sample_tasks[0].stage_id == "rl.smoke"


def test_resolver_finds_configs_rl_by_name():
    resolved = resolve_rl_config_path("reflect_retry_stage5")

    assert resolved.name == "reflect_retry_stage5.yaml"
    assert resolved.parent.name == "rl"


def test_unknown_rollout_id_is_rejected(tmp_path):
    data = _valid_data()
    data["rollout"] = {"id": "missing_rollout"}

    with pytest.raises(ValueError, match="unknown rollout id"):
        load_rl_selection(_write_yaml(tmp_path, data))


def test_unknown_loss_id_is_rejected(tmp_path):
    data = _valid_data()
    data["loss"] = {"id": "missing_loss"}

    with pytest.raises(ValueError, match="unknown loss id"):
        load_rl_selection(_write_yaml(tmp_path, data))


def test_unknown_telemetry_id_is_rejected(tmp_path):
    data = _valid_data()
    data["telemetry"] = {"id": "missing_telemetry"}

    with pytest.raises(ValueError, match="unknown telemetry id"):
        load_rl_selection(_write_yaml(tmp_path, data))


@pytest.mark.parametrize(
    "section,key",
    [
        ("rollout", "params"),
        ("source", "parser"),
        ("source", "python_path"),
        ("source", "command"),
    ],
)
def test_yaml_behavior_keys_are_rejected(tmp_path, section, key):
    data = _valid_data()
    data[section][key] = "not_allowed"

    with pytest.raises(ValueError, match="behavior keys"):
        load_rl_selection(_write_yaml(tmp_path, data))


def test_stage_bundle_requires_nonempty_sample_and_eval_lists(tmp_path):
    data = _valid_data()
    data["source"]["sample_stages"] = []

    with pytest.raises(ValueError, match="source.sample_stages"):
        load_rl_selection(_write_yaml(tmp_path, data))

    data = _valid_data()
    data["source"]["eval_stages"] = []
    with pytest.raises(ValueError, match="source.eval_stages"):
        load_rl_selection(_write_yaml(tmp_path, data))


def test_fixed_task_source_rejects_certification_and_behavior_keys(tmp_path):
    data = _valid_data()
    data["source"] = {
        "kind": "fixed_tasks",
        "sample_tasks": [{"problem": "What is 2 - 2?", "answer": "0", "parser": "not_allowed"}],
        "eval_tasks": [{"problem": "What is 3 - 3?", "answer": "0"}],
        "require_certification": False,
    }
    with pytest.raises(ValueError, match="behavior keys"):
        load_rl_selection(_write_yaml(tmp_path, data))

    data["source"]["sample_tasks"] = [{"problem": "What is 2 - 2?", "answer": "0"}]
    data["source"]["require_certification"] = True
    with pytest.raises(ValueError, match="fixed_tasks.*require_certification"):
        load_rl_selection(_write_yaml(tmp_path, data))


def test_invalid_stage_id_is_rejected(tmp_path):
    data = _valid_data()
    data["source"]["sample_stages"] = ["bundle.invalid"]

    with pytest.raises(ValueError, match="Invalid stage_id"):
        load_rl_selection(_write_yaml(tmp_path, data))
