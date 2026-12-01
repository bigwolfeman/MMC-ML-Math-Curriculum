from __future__ import annotations

import json

import pytest

from olympiad_data.certification import CertificationLevel, CertificationReport
from olympiad_data.certification.errors import CertificationError
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.rl.experiment import compile_experiment_tasks
from olympiad_data.rl.rollout import PolicyOutput, ScriptedPolicyRuntime
from olympiad_data.rl.runner import run_rollout_batch, run_rollout_bundle
from olympiad_data.rl.schema import TerminalStatus, TokenLogprobTrace
from olympiad_data.rl.selection import load_rl_selection


@GeneratorRegistry.register("rl_runner_secret_fixture", override=True)
class RlRunnerSecretFixtureGenerator(ProblemGenerator):
    @property
    def stage(self):
        return "5.99.2"

    @property
    def domain(self):
        return Domain.ALGEBRA

    @property
    def problem_types(self):
        return ["rl_runner_secret_fixture"]

    def generate(self, problem_type=None, difficulty=1.0, **kwargs):
        return Problem(
            question_template="{{SOLVE_QUERY}} the named fixture token.",
            steps=(ReasoningStep(content="The fixture token is stored as source metadata."),),
            answer="SECRET_GOLD",
            stage="5.99.2",
            domain=Domain.ALGEBRA,
            problem_type="rl_runner_secret_fixture",
            difficulty=difficulty,
            spin_slots={"SOLVE_QUERY": "SOLVE_QUERY"},
        )

    def generate_reasoning(self, problem_data):
        return (ReasoningStep(content="The fixture token is stored as source metadata."),)


def _selection(*, require_certification: bool = False) -> dict:
    return {
        "schema_version": 1,
        "name": "runner_fixture",
        "rollout": {"id": "reflect_retry_reward_v1"},
        "loss": {"id": "grpo_reflection_credit_v1"},
        "telemetry": {"id": "basic_rollout_health_v1"},
        "source": {
            "kind": "stage_bundle",
            "sample_stages": ["5.99.2"],
            "eval_stages": ["5.99.2"],
            "generator_name": "rl_runner_secret_fixture",
            "difficulty": 1.0,
            "seed": 44,
            "require_certification": require_certification,
            "certification_policy": None,
            "required_level": None,
            "use_z3": False,
            "max_retries": 1,
        },
    }


def _write_selection(tmp_path, *, require_certification: bool = False):
    path = tmp_path / "runner_fixture.yaml"
    path.write_text(json.dumps(_selection(require_certification=require_certification)), encoding="utf-8")
    return path


def test_runner_executes_rollout_executor_and_writes_sanitized_jsonl(tmp_path):
    selection_path = _write_selection(tmp_path)
    output_dir = tmp_path / "artifacts"

    result = run_rollout_batch(
        selection_path,
        policy_runtime=ScriptedPolicyRuntime(
            {
                "attempt_1": "answer: WRONG",
                "reflect": "The first answer was rejected; use the fixture token.",
                "attempt_2": "answer: SECRET_GOLD",
            }
        ),
        count=1,
        output_dir=output_dir,
        run_id="run-fixture",
        timestamp_ms=123,
    )

    assert result.records[0].terminal_status is TerminalStatus.SUCCESS
    assert [phase.id for phase in result.records[0].phases] == [
        "attempt_1",
        "grade_1",
        "reflect",
        "attempt_2",
        "grade_2",
        "stop_retry_success",
    ]
    assert result.records[0].credit_events[0].route == "reflection_helped"

    rollout_lines = [json.loads(line) for line in result.artifacts.rollouts_path.read_text().splitlines()]
    event_lines = [json.loads(line) for line in result.artifacts.events_path.read_text().splitlines()]
    rendered_rollouts = json.dumps(rollout_lines, sort_keys=True)
    rendered_events = json.dumps(event_lines, sort_keys=True)

    assert result.artifacts.rollouts_path == output_dir / "rollouts.jsonl"
    assert result.artifacts.events_path == output_dir / "events.jsonl"
    assert rollout_lines[0]["terminal_status"] == "success"
    assert rollout_lines[0]["source"]["generator_name"] == "rl_runner_secret_fixture"
    assert rollout_lines[0]["source"]["task"]["stage_id"] == "5.99.2"
    assert rollout_lines[0]["source"]["certification"] is None
    assert any(event["event_type"] == "rollout_terminal" for event in event_lines)
    assert any(event["event_type"] == "gate_status" for event in event_lines)
    assert "SECRET_GOLD" not in rendered_rollouts
    assert "SECRET_GOLD" not in rendered_events


def test_runner_json_does_not_export_train_only_token_traces(tmp_path):
    class TraceRuntime:
        def generate(self, *, phase_id, policy_id, prompt, max_tokens, generation_profile=None):
            del prompt, max_tokens, generation_profile
            if phase_id == "attempt_1":
                text = "answer: WRONG"
                completion_ids = (11, 12)
            elif phase_id == "reflect":
                text = "Retry with sanitized feedback."
                completion_ids = (21, 22, 23)
            elif phase_id == "attempt_2":
                text = "answer: SECRET_GOLD"
                completion_ids = (31, 32)
            else:
                raise RuntimeError(f"unexpected phase {phase_id}")
            return PolicyOutput(
                text=text,
                prompt_token_ids=(101, 102),
                completion_token_ids=completion_ids,
                train_trace=TokenLogprobTrace(
                    policy_id=policy_id,
                    phase_id=phase_id,
                    prompt_token_ids=(101, 102),
                    completion_token_ids=completion_ids,
                    completion_logprobs=tuple(-0.125 for _ in completion_ids),
                    model_fingerprint="secret-model-fingerprint",
                    tokenizer_fingerprint="secret-tokenizer-fingerprint",
                    generation_config_hash="secret-generation-hash",
                ),
            )

    selection_path = _write_selection(tmp_path)
    output_dir = tmp_path / "trace-artifacts"

    result = run_rollout_batch(
        selection_path,
        policy_runtime=TraceRuntime(),
        count=1,
        output_dir=output_dir,
        run_id="trace-run",
        timestamp_ms=456,
    )

    reflect_phase = next(phase for phase in result.records[0].phases if phase.id == "reflect")
    assert reflect_phase.train_trace is not None
    rendered_rollouts = result.artifacts.rollouts_path.read_text(encoding="utf-8")
    payload = json.loads(rendered_rollouts)
    assert "train_trace" not in rendered_rollouts
    assert "prompt_token_ids" not in rendered_rollouts
    assert "completion_token_ids" not in rendered_rollouts
    assert "completion_logprobs" not in rendered_rollouts
    assert "secret-model-fingerprint" not in rendered_rollouts
    assert "secret-tokenizer-fingerprint" not in rendered_rollouts
    assert "secret-generation-hash" not in rendered_rollouts
    assert "-0.125" not in rendered_rollouts
    assert all("train_trace" not in phase for phase in payload["phases"])


def test_run_rollout_bundle_executes_sample_and_eval_splits(tmp_path):
    selection_path = _write_selection(tmp_path)
    output_root = tmp_path / "rl-runs"

    result = run_rollout_bundle(
        {
            "schema_version": 1,
            "name": "runner_bundle_fixture",
            "run_id": "bundle-run-001",
            "selection": {"ref": str(selection_path)},
            "counts": {"sample": 2, "eval": 1},
            "output_root": str(output_root),
            "timestamp_ms": 999,
        },
        policy_runtime=ScriptedPolicyRuntime(
            {
                "attempt_1": "answer: WRONG",
                "reflect": "Retry with the fixture token.",
                "attempt_2": "answer: SECRET_GOLD",
            }
        ),
    )

    assert result.bundle.output_dir == output_root / "bundle-run-001"
    assert len(result.sample.records) == 2
    assert result.sample.split == "sample"
    assert result.sample.run_id == "bundle-run-001:sample"
    assert result.sample.artifacts.rollouts_path == output_root / "bundle-run-001" / "sample" / "rollouts.jsonl"
    assert result.sample.artifacts.events_path.exists()
    assert result.eval is not None
    assert len(result.eval.records) == 1
    assert result.eval.split == "eval"
    assert result.eval.run_id == "bundle-run-001:eval"
    assert result.eval.artifacts.rollouts_path == output_root / "bundle-run-001" / "eval" / "rollouts.jsonl"
    assert result.eval.artifacts.events_path.exists()


def test_runner_raises_on_source_certification_failure_without_artifacts(tmp_path, monkeypatch):
    rejected = CertificationReport(
        problem_type="rl_runner_secret_fixture",
        stage="5.99.2",
        required_level=CertificationLevel.C1_ANSWER_ORACLE,
        achieved_level=CertificationLevel.C0_SHAPE_VALID,
        accepted=False,
        checks=(),
    )
    monkeypatch.setattr("olympiad_data.rl.source.build_certification_report", lambda *args, **kwargs: rejected)
    selection_path = _write_selection(tmp_path, require_certification=True)
    output_dir = tmp_path / "failed-artifacts"

    with pytest.raises(CertificationError, match="rl_runner_secret_fixture"):
        run_rollout_batch(
            selection_path,
            policy_runtime=ScriptedPolicyRuntime({"attempt_1": "answer: SECRET_GOLD"}),
            count=1,
            output_dir=output_dir,
        )

    assert not (output_dir / "rollouts.jsonl").exists()
    assert not (output_dir / "events.jsonl").exists()


def test_certification_enabled_stage5_config_produces_certified_task():
    selection = load_rl_selection("reflect_retry_stage5")
    compiled = compile_experiment_tasks(selection, count=1)

    assert selection.source.require_certification is True
    assert compiled[0].task.stage_id in selection.source.sample_stages
    assert compiled[0].certification_report is not None
    assert compiled[0].certification_report.accepted is True
