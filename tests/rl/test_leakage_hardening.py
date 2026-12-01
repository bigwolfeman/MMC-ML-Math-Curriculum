from __future__ import annotations

import hashlib
import json
from dataclasses import replace

import pytest
import yaml

from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.rl.dsl import build_rollout_graph
from olympiad_data.rl.rollout import (
    RolloutExecutor,
    RolloutTask,
    ScriptedPolicyRuntime,
    default_gates,
    default_parsers,
)
from olympiad_data.rl.runner import _write_rollout_records, run_rollout_batch
from olympiad_data.rl.schema import TerminalStatus
from olympiad_data.rl.selection import SourceSelection, load_rl_selection
from olympiad_data.rl.source import compile_source_tasks
from olympiad_data.rl.telemetry import extract_events


SECRET_ANSWER = "SECRET-GOLD"


@GeneratorRegistry.register("rl_leakage_secret_fixture", override=True)
class RlLeakageSecretFixtureGenerator(ProblemGenerator):
    @property
    def stage(self):
        return "5.99.3"

    @property
    def domain(self):
        return Domain.ALGEBRA

    @property
    def problem_types(self):
        return ["rl_leakage_secret_fixture"]

    def generate(self, problem_type=None, difficulty=1.0, **kwargs):
        return Problem(
            question_template="{{SOLVE_QUERY}} the private fixture token.",
            steps=(ReasoningStep(content="The private fixture token is only in source.answer."),),
            answer=SECRET_ANSWER,
            stage="5.99.3",
            domain=Domain.ALGEBRA,
            problem_type="rl_leakage_secret_fixture",
            difficulty=difficulty,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return (ReasoningStep(content="The private fixture token is only in source.answer."),)


@GeneratorRegistry.register("rl_leakage_echo_fixture", override=True)
class RlLeakageEchoFixtureGenerator(ProblemGenerator):
    @property
    def stage(self):
        return "5.99.4"

    @property
    def domain(self):
        return Domain.ALGEBRA

    @property
    def problem_types(self):
        return ["rl_leakage_echo_fixture"]

    def generate(self, problem_type=None, difficulty=1.0, **kwargs):
        return Problem(
            question_template="{{SOLVE_QUERY}} the secret gold token.",
            steps=(ReasoningStep(content="This fixture intentionally echoes the answer."),),
            answer=SECRET_ANSWER,
            stage="5.99.4",
            domain=Domain.ALGEBRA,
            problem_type="rl_leakage_echo_fixture",
            difficulty=difficulty,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return (ReasoningStep(content="This fixture intentionally echoes the answer."),)


def _source(generator_name: str, stage: str) -> SourceSelection:
    return SourceSelection(
        kind="stage_bundle",
        sample_stages=(stage,),
        eval_stages=(stage,),
        generator_name=generator_name,
        difficulty=1.0,
        seed=123,
        require_certification=False,
        certification_policy=None,
        required_level=None,
        use_z3=False,
        max_retries=1,
    )


def _selection_data() -> dict:
    return {
        "schema_version": 1,
        "name": "leakage_fixture",
        "rollout": {"id": "reflect_retry_reward_v1"},
        "loss": {"id": "grpo_reflection_credit_v1"},
        "telemetry": {"id": "basic_rollout_health_v1"},
        "source": {
            "kind": "stage_bundle",
            "sample_stages": ["5.99.3"],
            "eval_stages": ["5.99.3"],
            "generator_name": "rl_leakage_secret_fixture",
            "difficulty": 1.0,
            "seed": 123,
            "require_certification": False,
            "certification_policy": None,
            "required_level": None,
            "use_z3": False,
            "max_retries": 1,
        },
    }


def _write_yaml(tmp_path, data):
    path = tmp_path / "leakage_fixture.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_policy_output_hidden_answer_is_not_serialized_to_rollouts_or_events(tmp_path):
    selection_path = _write_yaml(tmp_path, _selection_data())

    result = run_rollout_batch(
        selection_path,
        policy_runtime=ScriptedPolicyRuntime(
            {
                "attempt_1": f"The hidden value is {SECRET_ANSWER}.\nanswer: WRONG",
                "reflect": f"Do not reveal {SECRET_ANSWER}; retry without private metadata.",
                "attempt_2": f"answer: {SECRET_ANSWER}",
            }
        ),
        count=1,
        output_dir=tmp_path / "artifacts",
        run_id="run-leakage-fixture",
        timestamp_ms=123,
    )

    assert result.records[0].terminal_status is TerminalStatus.SUCCESS
    rollout_payload = result.artifacts.rollouts_path.read_text(encoding="utf-8")
    event_payload = result.artifacts.events_path.read_text(encoding="utf-8")
    assert SECRET_ANSWER not in rollout_payload
    assert SECRET_ANSWER not in event_payload
    assert "secretgold" not in rollout_payload.lower().replace("-", "")
    assert "secretgold" not in event_payload.lower().replace("-", "")


def test_exported_artifacts_are_value_manifests_not_value_payloads(tmp_path):
    selection_path = _write_yaml(tmp_path, _selection_data())

    result = run_rollout_batch(
        selection_path,
        policy_runtime=ScriptedPolicyRuntime(
            {
                "attempt_1": "answer: WRONG",
                "reflect": "Retry with a direct final answer.",
                "attempt_2": f"answer: {SECRET_ANSWER}",
            }
        ),
        count=1,
        output_dir=tmp_path / "artifacts",
        run_id="run-manifest-fixture",
        timestamp_ms=456,
    )

    [line] = result.artifacts.rollouts_path.read_text(encoding="utf-8").splitlines()
    payload = json.loads(line)
    manifest_by_ref = {artifact["ref"]: artifact for artifact in payload["exported_artifacts"]}
    attempt_manifest = manifest_by_ref["attempt_2.completion_text"]

    assert "value" not in attempt_manifest
    assert attempt_manifest["value_len"] == len(f"answer: {SECRET_ANSWER}")
    assert attempt_manifest["value_sha256"] == hashlib.sha256(f"answer: {SECRET_ANSWER}".encode("utf-8")).hexdigest()
    assert payload["source"]["task"]["problem_sha256"]
    assert "problem" not in payload["source"]["task"]
    assert SECRET_ANSWER not in line


def test_source_compilation_rejects_normalized_high_risk_answer_echo():
    with pytest.raises(ValueError, match="hidden answer"):
        compile_source_tasks(
            _source("rl_leakage_echo_fixture", "5.99.4"),
            count=1,
            recipe_id="rl.leakage.echo",
        )


def test_runner_rejects_sensitive_value_in_serialized_phase_payload(tmp_path):
    task = RolloutTask(
        recipe_id="rl.leakage.runner",
        problem="Name the private fixture token.",
        answer=SECRET_ANSWER,
        stage_id="5.99.3",
        problem_type="rl_leakage_secret_fixture",
        seed=9,
    )
    graph = build_rollout_graph(
        "reflect_retry_reward_v1",
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
    )
    record = RolloutExecutor(
        graph,
        policy_runtime=ScriptedPolicyRuntime({"attempt_1": "answer: WRONG", "reflect": "Try again.", "attempt_2": "answer: WRONG"}),
        parsers=default_parsers(),
        gates=default_gates(),
    ).execute(task)
    phase = record.phases[0]
    leaked_record = replace(
        record,
        phases=tuple(replace(phase, error="leaked as secret gold") if item is phase else item for item in record.phases),
    )
    source = compile_source_tasks(_source("rl_leakage_secret_fixture", "5.99.3"), count=1, recipe_id="rl.leakage.runner")[0]

    with pytest.raises(RuntimeError, match="rollout artifact attempted to export hidden artifact values"):
        _write_rollout_records(
            tmp_path / "rollouts.jsonl",
            run_id="run-leakage-fixture",
            split="sample",
            records=(leaked_record,),
            sources=(source,),
            source_summary={},
        )


@pytest.mark.parametrize("section,key", [("source", "allow_hidden_task"), ("source", "artifact_visibility"), ("rollout", "prompt_template")])
def test_selection_behavior_keys_cannot_request_hidden_access(tmp_path, section, key):
    data = _selection_data()
    data[section][key] = True

    with pytest.raises(ValueError, match="behavior keys"):
        load_rl_selection(_write_yaml(tmp_path, data))


def test_telemetry_rejects_normalized_sensitive_value_in_gate_message():
    task = RolloutTask(
        recipe_id="rl.leakage.telemetry",
        problem="Name the private fixture token.",
        answer=SECRET_ANSWER,
        stage_id="5.99.3",
        problem_type="rl_leakage_secret_fixture",
        seed=9,
    )
    graph = build_rollout_graph(
        "reflect_retry_reward_v1",
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
    )
    record = RolloutExecutor(
        graph,
        policy_runtime=ScriptedPolicyRuntime({"attempt_1": "answer: WRONG", "reflect": "Try again.", "attempt_2": "answer: WRONG"}),
        parsers=default_parsers(),
        gates=default_gates(),
    ).execute(task)
    phase = next(item for item in record.phases if item.gate_checks)
    leaked_checks = tuple(replace(check, message="normalized leak: secret gold") for check in phase.gate_checks)
    leaked_phase = replace(phase, gate_checks=leaked_checks)
    leaked_record = replace(
        record,
        phases=tuple(leaked_phase if item.id == phase.id else item for item in record.phases),
    )

    with pytest.raises(RuntimeError, match="telemetry attempted to export hidden artifact values"):
        extract_events(leaked_record, run_id="run-leakage-fixture", timestamp_ms=789)
