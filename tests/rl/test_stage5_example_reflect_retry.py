from __future__ import annotations

import json

import pytest

import olympiad_data.rl  # noqa: F401 - imports standard rollout registrations
from olympiad_data.certification import CertificationLevel, CertificationReport
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.rl.dsl import build_rollout_graph
from olympiad_data.rl.dsl.registry import telemetry_profile_registry
from olympiad_data.rl.rollout import (
    RolloutExecutor,
    RolloutTask,
    ScriptedPolicyRuntime,
    default_gates,
    default_parsers,
)
from olympiad_data.rl.reports import summarize_branch_metrics
from olympiad_data.rl.selection import (
    FixedRolloutTaskSelection,
    SourceSelection,
    load_rl_selection,
)
from olympiad_data.rl.source import compile_source_tasks
from olympiad_data.rl.telemetry import extract_events


@GeneratorRegistry.register("rl_example_addition", override=True)
class RlExampleAdditionGenerator(ProblemGenerator):
    @property
    def stage(self):
        return "5.98.1"

    @property
    def domain(self):
        return Domain.ALGEBRA

    @property
    def problem_types(self):
        return ["rl_example_addition"]

    def generate(self, problem_type=None, difficulty=1.0, **kwargs):
        return Problem(
            question_template="{{COMPUTE_QUERY}} $6+7$.",
            steps=(ReasoningStep(content="$6+7=13$"),),
            answer="13",
            stage="5.98.1",
            domain=Domain.ALGEBRA,
            problem_type="rl_example_addition",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=13.0,
        )

    def generate_reasoning(self, problem_data):
        return (ReasoningStep(content="$6+7=13$"),)


def _graph():
    return build_rollout_graph(
        "example_reflect_retry_v1",
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
    )


def _task(*, answer: str = "42") -> RolloutTask:
    return RolloutTask(
        recipe_id="rl.example.reflect_retry.fixture",
        problem="Example item\nProblem:\nWhat is 40 + 2?\nAnswer the requested problem.",
        answer=answer,
        stage_id="5.1.1",
        problem_type="example_reflect_retry_fixture",
        seed=42,
    )


def _execute(outputs: dict[str, str], *, answer: str = "42"):
    return RolloutExecutor(
        _graph(),
        policy_runtime=ScriptedPolicyRuntime(outputs),
        parsers=default_parsers(),
        gates=default_gates(),
    ).execute(_task(answer=answer))


def test_config_loads_registered_example_regime():
    selection = load_rl_selection("stage5_example_reflect_retry")

    assert selection.name == "stage5_example_reflect_retry"
    assert selection.rollout.id == "example_reflect_retry_v1"
    assert selection.telemetry.id == "example_reflect_retry_health_v1"
    assert selection.source.prompt_adapter == "stage5_example_v1"
    assert selection.source.distractor_policy == "benign_context_v1"

    profile = telemetry_profile_registry.get("example_reflect_retry_health_v1")()
    assert "fail_then_success" in profile["branch_metrics"]


def test_direct_success_stops_before_reflection_and_emits_no_credit():
    record = _execute({"attempt_0": "answer: 42"})

    assert record.terminal_status.value == "no_update"
    assert [phase.id for phase in record.phases] == [
        "attempt_0",
        "grade_0",
        "stop_direct_success_no_update",
    ]
    assert record.credit_events == ()


def test_fail_then_success_credits_reflection_tokens_only():
    record = _execute(
        {
            "attempt_0": "answer: 41",
            "reflect": "The first computation is off by one; recompute the sum.",
            "attempt_1": "answer: 42",
        }
    )

    assert record.terminal_status.value == "success"
    assert [phase.id for phase in record.phases] == [
        "attempt_0",
        "grade_0",
        "reflect",
        "attempt_1",
        "grade_1",
        "stop_retry_success",
    ]
    assert len(record.credit_events) == 1
    credit = record.credit_events[0]
    assert credit.route == "reflection_helped_retry"
    assert credit.policy == "reflector"
    assert credit.phase == "reflect"
    assert credit.token_span is not None
    assert credit.token_span.phase == "reflect"


def test_fail_then_fail_emits_no_credit():
    record = _execute(
        {
            "attempt_0": "answer: 41",
            "reflect": "The first computation needs checking.",
            "attempt_1": "answer: 40",
        }
    )

    assert record.terminal_status.value == "failed"
    assert [phase.id for phase in record.phases] == [
        "attempt_0",
        "grade_0",
        "reflect",
        "attempt_1",
        "grade_1",
        "stop_failure",
    ]
    assert record.credit_events == ()


def test_low_information_reflection_can_retry_but_gets_no_reflection_credit():
    record = _execute(
        {
            "attempt_0": "answer: 41",
            "reflect": "Try again.",
            "attempt_1": "answer: 42",
        }
    )

    assert record.terminal_status.value == "success"
    statuses = {phase.id: phase.status.value for phase in record.phases}
    assert statuses["reflect"] == "rejected"
    assert statuses["grade_1"] == "verified"
    assert record.credit_events == ()


def test_example_branch_metrics_are_derived_from_records():
    direct = _execute({"attempt_0": "answer: 42"})
    corrected = _execute(
        {
            "attempt_0": "answer: 41",
            "reflect": "The first computation is off by one; recompute.",
            "attempt_1": "answer: 42",
        }
    )
    failed = _execute(
        {
            "attempt_0": "answer: 41",
            "reflect": "The first computation needs checking.",
            "attempt_1": "answer: 40",
        }
    )

    counts = summarize_branch_metrics((direct, corrected, failed))

    assert counts["direct_success_no_update"] == 1
    assert counts["fail_then_success"] == 1
    assert counts["fail_then_fail"] == 1


def test_prompt_adapter_wraps_public_question_without_answer_leak(monkeypatch):
    accepted = CertificationReport(
        problem_type="rl_example_addition",
        stage="5.98.1",
        required_level=CertificationLevel.C1_ANSWER_ORACLE,
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
        accepted=True,
        checks=(),
    )
    monkeypatch.setattr("olympiad_data.rl.source.build_certification_report", lambda *args, **kwargs: accepted)
    source = SourceSelection(
        kind="stage_bundle",
        sample_stages=("5.98.1",),
        eval_stages=("5.98.1",),
        generator_name="rl_example_addition",
        difficulty=1.0,
        seed=9801,
        require_certification=True,
        certification_policy="olympiad_certified",
        use_z3=False,
        prompt_adapter="stage5_example_v1",
        distractor_policy="benign_context_v1",
    )

    compiled = compile_source_tasks(source, count=4, recipe_id="rl.example.adapter")
    prompts = [item.task.problem for item in compiled]

    assert len(set(prompts)) > 1
    assert all(prompt.splitlines()[0] in {"Find:", "Solve:", "Evaluate:", "Use this:"} for prompt in prompts)
    assert all("6+7" in prompt for prompt in prompts)
    assert all("13" not in prompt for prompt in prompts)
    assert all("answer:" not in prompt.casefold() for prompt in prompts)


def test_fixed_task_adapter_uses_adapted_public_problem_and_keeps_hidden_answer_out():
    source = SourceSelection(
        kind="fixed_tasks",
        seed=1234,
        require_certification=False,
        certification_policy=None,
        use_z3=False,
        prompt_adapter="stage5_example_v1",
        distractor_policy="benign_context_v1",
        sample_tasks=(
            FixedRolloutTaskSelection(
                problem="Compute 8 + 9.",
                answer="17",
                stage_id="rl.example.fixed",
                problem_type="fixed_example",
            ),
        ),
        eval_tasks=(
            FixedRolloutTaskSelection(
                problem="Compute 3 + 4.",
                answer="7",
                stage_id="rl.example.fixed.eval",
                problem_type="fixed_example_eval",
            ),
        ),
    )

    compiled = compile_source_tasks(source, count=1, recipe_id="rl.example.fixed")[0]

    assert compiled.task.problem.splitlines()[0] in {"Find:", "Solve:", "Evaluate:", "Use this:"}
    assert "Compute 8 + 9." in compiled.task.problem
    assert "17" not in compiled.task.problem
    assert compiled.task.answer == "17"


def test_example_rollout_telemetry_does_not_export_hidden_answer():
    secret = "SECRET_STAGE5_EXAMPLE"
    record = _execute(
        {
            "attempt_0": "answer: wrong",
            "reflect": "Try the arithmetic again.",
            "attempt_1": "answer: wrong again",
        },
        answer=secret,
    )

    rendered = "\n".join(json.dumps(event.to_json_dict(), sort_keys=True) for event in extract_events(record, run_id="r", timestamp_ms=1))

    assert secret not in rendered
    assert "reflection_helped_retry" not in rendered


def test_selection_rejects_unknown_prompt_surface_ids(tmp_path):
    path = tmp_path / "bad_rl.yaml"
    path.write_text(
        """
schema_version: 1
name: bad_example
rollout:
  id: example_reflect_retry_v1
loss:
  id: grpo_reflection_credit_v1
telemetry:
  id: example_reflect_retry_health_v1
source:
  kind: fixed_tasks
  require_certification: false
  prompt_adapter: missing_adapter
  sample_tasks:
    - problem: "Compute 1 + 1."
      answer: "2"
  eval_tasks:
    - problem: "Compute 1 + 2."
      answer: "3"
""",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="source.prompt_adapter"):
        load_rl_selection(path)
