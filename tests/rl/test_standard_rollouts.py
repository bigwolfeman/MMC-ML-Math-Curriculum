from __future__ import annotations

import pytest

import olympiad_data.rl  # noqa: F401 - imports standard rollout registrations
from olympiad_data.rl.dsl import build_rollout_graph
from olympiad_data.rl.dsl.registry import rollout_registry
from olympiad_data.rl.rollout import (
    RolloutExecutor,
    RolloutTask,
    ScriptedPolicyRuntime,
    default_gates,
    default_parsers,
)
from olympiad_data.rl.schema import CreditMask, PhaseKind, PhaseStatus, TerminalStatus


NEW_ROLLOUT_IDS = (
    "direct_answer_reward_v1",
    "retry_answer_reward_v1",
    "self_check_answer_reward_v1",
)


def _graph(rollout_id: str):
    return build_rollout_graph(
        rollout_id,
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
        group_size=8,
    )


def _task(*, answer: str = "42") -> RolloutTask:
    return RolloutTask(
        recipe_id="rl.meta.standard_rollouts.fixture",
        problem="What is 40 + 2?",
        answer=answer,
        stage_id="rl.7.fixture",
        problem_type="standard_rollout_fixture",
        seed=7,
    )


def _execute(rollout_id: str, outputs: dict[str, str], *, answer: str = "42"):
    return RolloutExecutor(
        _graph(rollout_id),
        policy_runtime=ScriptedPolicyRuntime(outputs),
        parsers=default_parsers(),
        gates=default_gates(),
    ).execute(_task(answer=answer))


@pytest.mark.parametrize("rollout_id", NEW_ROLLOUT_IDS)
def test_new_standard_rollout_ids_are_registered_and_compile(rollout_id: str):
    assert rollout_id in rollout_registry.keys()

    graph = _graph(rollout_id)

    assert graph.spec.id == rollout_id
    assert graph.spec.credit.routes
    for phase in graph.spec.phases.values():
        if phase.kind is PhaseKind.POLICY_CALL:
            assert "source.answer" not in set(phase.inputs.values())
        assert graph.artifact_visibility["source.answer"].value == "hidden"


def test_direct_answer_reward_success_credits_answer_tokens():
    record = _execute("direct_answer_reward_v1", {"answer": "answer: 42"})

    assert record.terminal_status is TerminalStatus.SUCCESS
    assert [phase.id for phase in record.phases] == ["answer", "grade", "stop_success"]
    assert len(record.credit_events) == 1
    credit = record.credit_events[0]
    assert credit.route == "direct_answer_correct"
    assert credit.policy == "solver"
    assert credit.phase == "answer"
    assert credit.mask is CreditMask.PHASE_TOKENS
    assert credit.token_span is not None
    assert credit.token_span.phase == "answer"
    assert credit.token_span.policy == "solver"


def test_direct_answer_reward_failure_has_no_credit():
    record = _execute("direct_answer_reward_v1", {"answer": "answer: 41"})

    assert record.terminal_status is TerminalStatus.FAILED
    assert [phase.id for phase in record.phases] == ["answer", "grade", "stop_failure"]
    assert record.credit_events == ()


def test_retry_answer_reward_success_credits_second_solver_attempt():
    record = _execute(
        "retry_answer_reward_v1",
        {
            "attempt_1": "answer: 41",
            "attempt_2": "answer: 42",
        },
    )

    assert record.terminal_status is TerminalStatus.SUCCESS
    assert [phase.id for phase in record.phases] == [
        "attempt_1",
        "grade_1",
        "attempt_2",
        "grade_2",
        "stop_retry_success",
    ]
    statuses = {phase.id: phase.status for phase in record.phases}
    assert statuses["grade_1"] is PhaseStatus.REJECTED
    assert statuses["grade_2"] is PhaseStatus.VERIFIED
    assert len(record.credit_events) == 1
    credit = record.credit_events[0]
    assert credit.route == "retry_answer_corrected"
    assert credit.policy == "solver"
    assert credit.phase == "attempt_2"
    assert credit.mask is CreditMask.PHASE_TOKENS
    assert credit.token_span is not None
    assert credit.token_span.phase == "attempt_2"


def test_retry_answer_reward_first_attempt_success_is_no_update_without_credit():
    record = _execute("retry_answer_reward_v1", {"attempt_1": "answer: 42"})

    assert record.terminal_status is TerminalStatus.NO_UPDATE
    assert [phase.id for phase in record.phases] == [
        "attempt_1",
        "grade_1",
        "stop_success_no_update",
    ]
    assert record.credit_events == ()


def test_retry_answer_reward_failure_has_no_credit():
    record = _execute(
        "retry_answer_reward_v1",
        {
            "attempt_1": "answer: 41",
            "attempt_2": "answer: 40",
        },
    )

    assert record.terminal_status is TerminalStatus.FAILED
    assert [phase.id for phase in record.phases] == [
        "attempt_1",
        "grade_1",
        "attempt_2",
        "grade_2",
        "stop_failure",
    ]
    assert record.credit_events == ()


def test_self_check_answer_reward_success_credits_final_answer_tokens():
    record = _execute(
        "self_check_answer_reward_v1",
        {
            "self_check": "Check the arithmetic and recompute before answering.",
            "final_answer": "answer: 42",
        },
    )

    assert record.terminal_status is TerminalStatus.SUCCESS
    assert [phase.id for phase in record.phases] == [
        "self_check",
        "final_answer",
        "grade",
        "stop_success",
    ]
    assert len(record.credit_events) == 1
    credit = record.credit_events[0]
    assert credit.route == "self_check_final_answer_correct"
    assert credit.policy == "solver"
    assert credit.phase == "final_answer"
    assert credit.mask is CreditMask.PHASE_TOKENS
    assert credit.token_span is not None
    assert credit.token_span.phase == "final_answer"


def test_self_check_answer_reward_failure_has_no_credit():
    record = _execute(
        "self_check_answer_reward_v1",
        {
            "self_check": "Check the arithmetic and recompute before answering.",
            "final_answer": "answer: 41",
        },
    )

    assert record.terminal_status is TerminalStatus.FAILED
    assert [phase.id for phase in record.phases] == [
        "self_check",
        "final_answer",
        "grade",
        "stop_failure",
    ]
    assert record.credit_events == ()
