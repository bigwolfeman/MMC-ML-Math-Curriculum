from __future__ import annotations

from dataclasses import replace

import pytest

from olympiad_data.certification import CertificationLevel, CertificationReport
from olympiad_data.certification.errors import CertificationError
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
from olympiad_data.rl.selection import FixedRolloutTaskSelection, SourceSelection
from olympiad_data.rl.source import compile_source_tasks
from olympiad_data.rl.telemetry import extract_events


@GeneratorRegistry.register("rl_fixture_addition", override=True)
class RlFixtureAdditionGenerator(ProblemGenerator):
    @property
    def stage(self):
        return "5.99.1"

    @property
    def domain(self):
        return Domain.ALGEBRA

    @property
    def problem_types(self):
        return ["rl_fixture_addition"]

    def generate(self, problem_type=None, difficulty=1.0, *, max_digits=None, min_digits=None, **kwargs):
        return Problem(
            question_template="{{COMPUTE_QUERY}} $2+2$?",
            steps=(ReasoningStep(content="$2+2=4$"),),
            answer="4",
            stage="5.99.1",
            domain=Domain.ALGEBRA,
            problem_type="rl_fixture_addition",
            difficulty=difficulty,
            spin_slots={"COMPUTE_QUERY": "COMPUTE_QUERY"},
            numeric_answer=4.0,
        )

    def generate_reasoning(self, problem_data):
        return (ReasoningStep(content="$2+2=4$"),)


def _source(*, require_certification=False, max_retries=3):
    return SourceSelection(
        kind="stage_bundle",
        sample_stages=("5.99.1",),
        eval_stages=("5.99.1",),
        generator_name="rl_fixture_addition",
        difficulty=1.0,
        seed=123,
        require_certification=require_certification,
        certification_policy=None,
        required_level=None,
        use_z3=False,
        max_retries=max_retries,
    )


def _fixed_source():
    return SourceSelection(
        kind="fixed_tasks",
        seed=321,
        require_certification=False,
        certification_policy=None,
        use_z3=False,
        sample_tasks=(
            FixedRolloutTaskSelection(
                problem="What is 2 - 2?",
                answer="0",
                stage_id="rl.smoke",
                problem_type="zero_subtraction",
            ),
            FixedRolloutTaskSelection(
                problem="What is 3 - 3?",
                answer="0",
                stage_id="rl.smoke",
                problem_type="zero_subtraction",
            ),
        ),
        eval_tasks=(
            FixedRolloutTaskSelection(
                problem="What is 4 - 4?",
                answer="0",
                stage_id="rl.smoke.eval",
                problem_type="zero_subtraction_eval",
            ),
        ),
    )


def test_source_compiler_is_deterministic_for_same_seed():
    first = compile_source_tasks(_source(), count=1, recipe_id="rl.fixture")[0]
    second = compile_source_tasks(_source(), count=1, recipe_id="rl.fixture")[0]

    assert first.task.problem == second.task.problem
    assert first.task.answer == "4"
    assert first.generator_name == "rl_fixture_addition"
    assert first.selected_stage == "5.99.1"


def test_fixed_task_source_compiles_declarative_hidden_answer_tasks():
    compiled = compile_source_tasks(_fixed_source(), count=3, split="sample", recipe_id="rl.fixed")

    assert [item.task.problem for item in compiled] == [
        "What is 2 - 2?",
        "What is 3 - 3?",
        "What is 2 - 2?",
    ]
    assert [item.task.answer for item in compiled] == ["0", "0", "0"]
    assert [item.selected_stage for item in compiled] == ["rl.smoke", "rl.smoke", "rl.smoke"]
    assert {item.generator_name for item in compiled} == {"fixed_tasks"}
    assert all(item.certification_report is None for item in compiled)

    eval_task = compile_source_tasks(_fixed_source(), count=1, split="eval", recipe_id="rl.fixed")[0]
    assert eval_task.task.problem == "What is 4 - 4?"
    assert eval_task.task.answer == "0"
    assert eval_task.selected_stage == "rl.smoke.eval"


def test_fixed_task_source_rejects_public_answer_echo():
    source = SourceSelection(
        kind="fixed_tasks",
        require_certification=False,
        certification_policy=None,
        sample_tasks=(FixedRolloutTaskSelection(problem="The answer is SECRET.", answer="SECRET"),),
        eval_tasks=(FixedRolloutTaskSelection(problem="No leak here.", answer="OK"),),
    )

    with pytest.raises(ValueError, match="public RL question appears to contain the hidden answer"):
        compile_source_tasks(source, count=1, recipe_id="rl.fixed")


def test_source_compiler_public_question_has_no_trace_tokens_or_answer_leak():
    compiled = compile_source_tasks(_source(), count=1, recipe_id="rl.fixture")[0]

    assert "{{" not in compiled.task.problem
    assert "<|S|>" not in compiled.task.problem
    assert "<|A|>" not in compiled.task.problem
    assert compiled.task.answer not in compiled.task.problem


def test_certification_rejection_emits_no_task(monkeypatch):
    rejected = CertificationReport(
        problem_type="rl_fixture_addition",
        stage="5.99.1",
        required_level=CertificationLevel.C1_ANSWER_ORACLE,
        achieved_level=CertificationLevel.C0_SHAPE_VALID,
        accepted=False,
        checks=(),
    )

    monkeypatch.setattr("olympiad_data.rl.source.build_certification_report", lambda *args, **kwargs: rejected)

    with pytest.raises(CertificationError, match="rl_fixture_addition"):
        compile_source_tasks(
            _source(require_certification=True, max_retries=1),
            count=1,
            recipe_id="rl.fixture",
        )


def test_compiled_task_executes_existing_reflect_retry_rollout():
    compiled_task = compile_source_tasks(_source(), count=1, recipe_id="rl.fixture")[0].task
    graph = build_rollout_graph(
        "reflect_retry_reward_v1",
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
    )

    record = RolloutExecutor(
        graph,
        policy_runtime=ScriptedPolicyRuntime(
            {
                "attempt_1": "answer: 5",
                "reflect": "Recompute the small sum.",
                "attempt_2": f"answer: {compiled_task.answer}",
            }
        ),
        parsers=default_parsers(),
        gates=default_gates(),
    ).execute(compiled_task)

    assert record.terminal_status.value == "success"
    assert len(record.credit_events) == 1
    rendered = "\n".join(event.to_json_dict()["payload"].get("message", "") for event in extract_events(record, run_id="r", timestamp_ms=1))
    assert compiled_task.answer not in rendered


def test_telemetry_raises_if_gate_message_leaks_sensitive_value():
    secret_task = RolloutTask(
        recipe_id="rl.secret.fixture",
        problem="Name the sentinel.",
        answer="SECRET_GOLD",
        stage_id="5.99.1",
        problem_type="secret_fixture",
        seed=9,
    )
    graph = build_rollout_graph(
        "reflect_retry_reward_v1",
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
    )
    record = RolloutExecutor(
        graph,
        policy_runtime=ScriptedPolicyRuntime({"attempt_1": "answer: 5", "reflect": "Try again.", "attempt_2": "answer: 5"}),
        parsers=default_parsers(),
        gates=default_gates(),
    ).execute(secret_task)
    phase = next(item for item in record.phases if item.gate_checks)
    leaked_checks = tuple(replace(check, message=f"leaked {secret_task.answer}") for check in phase.gate_checks)
    leaked_phase = replace(phase, gate_checks=leaked_checks)
    leaked_record = replace(
        record,
        phases=tuple(leaked_phase if item.id == phase.id else item for item in record.phases),
    )

    with pytest.raises(RuntimeError, match="hidden artifact values"):
        extract_events(leaked_record, run_id="r", timestamp_ms=1)
