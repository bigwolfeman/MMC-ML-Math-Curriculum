from __future__ import annotations

from dataclasses import replace

import pytest

import olympiad_data.rl  # noqa: F401 - imports standard rollout registrations
from olympiad_data.rl.compiler import RolloutGraphCompiler
from olympiad_data.rl.dsl import build_rollout_graph
from olympiad_data.rl.rollout import (
    PolicyOutput,
    math_answer_parser,
    reflection_text_parser,
    RolloutExecutor,
    RolloutTask,
    ScriptedPolicyRuntime,
    default_gates,
    default_parsers,
)
from olympiad_data.rl.schema import (
    AllPredicate,
    CreditRouteSpec,
    CreditTargetSpec,
    PhaseStatus,
    PolicyCallPhaseSpec,
    RewardSpec,
    RolloutGraphSpec,
    TerminalStatus,
    ValidationError,
)


def _graph():
    return build_rollout_graph(
        "reflect_retry_reward_v1",
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
        group_size=8,
    )


def _task(answer: str = "42") -> RolloutTask:
    return RolloutTask(
        recipe_id="rl.meta.reflect_retry.stage59",
        problem="What is 40 + 2?",
        answer=answer,
        stage_id="59.2.4",
        problem_type="fixture",
        seed=123,
    )


def _execute(outputs: dict[str, str], *, answer: str = "42"):
    return RolloutExecutor(
        _graph(),
        policy_runtime=ScriptedPolicyRuntime(outputs),
        parsers=default_parsers(),
        gates=default_gates(),
    ).execute(_task(answer=answer))


def test_standard_reflect_retry_graph_compiles_with_derived_tables():
    graph = _graph()

    assert graph.spec.id == "reflect_retry_reward_v1"
    assert graph.spec.start == "attempt_1"
    assert graph.policy_phases == frozenset({"attempt_1", "reflect", "attempt_2"})
    assert "grade_1" in graph.verifier_phases
    assert "stop_retry_success" in graph.terminal_phases
    assert graph.artifact_visibility["reflect.completion_text"].value == "public"
    assert graph.artifact_visibility["reflect.tokens"].value == "train_only"


def test_first_attempt_correct_terminates_no_update_without_reflection_credit():
    record = _execute({"attempt_1": "answer: 42"})

    assert record.terminal_status is TerminalStatus.NO_UPDATE
    assert [phase.id for phase in record.phases] == [
        "attempt_1",
        "grade_1",
        "stop_success_no_update",
    ]
    assert record.credit_events == ()


def test_retry_correct_rewards_only_reflection_tokens():
    record = _execute(
        {
            "attempt_1": "answer: 41",
            "reflect": "I used the wrong sum; recompute 40 + 2.",
            "attempt_2": "answer: 42",
        }
    )

    assert record.terminal_status is TerminalStatus.SUCCESS
    statuses = {phase.id: phase.status for phase in record.phases}
    assert statuses["grade_1"] is PhaseStatus.REJECTED
    assert statuses["grade_2"] is PhaseStatus.VERIFIED
    assert len(record.credit_events) == 1
    credit = record.credit_events[0]
    assert credit.route == "reflection_helped"
    assert credit.policy == "reflector"
    assert credit.phase == "reflect"
    assert credit.token_span is not None
    assert credit.token_span.phase == "reflect"


def test_policy_output_token_ids_define_credit_span_length_when_available():
    class TokenCountingRuntime:
        def generate(self, *, phase_id, policy_id, prompt, max_tokens, generation_profile=None):
            del policy_id, prompt, max_tokens, generation_profile
            if phase_id == "attempt_1":
                return PolicyOutput(text="answer: 41", completion_token_ids=(10, 11, 12, 13))
            if phase_id == "reflect":
                return PolicyOutput(text="short reflection", completion_token_ids=(20, 21, 22))
            if phase_id == "attempt_2":
                return PolicyOutput(text="answer: 42", completion_token_ids=(30, 31, 32, 33, 34))
            raise RuntimeError(f"unexpected phase {phase_id}")

    record = RolloutExecutor(
        _graph(),
        policy_runtime=TokenCountingRuntime(),
        parsers=default_parsers(),
        gates=default_gates(),
    ).execute(_task())

    assert record.terminal_status is TerminalStatus.SUCCESS
    credit = record.credit_events[0]
    assert credit.token_span is not None
    assert (credit.token_span.start, credit.token_span.end) == (4, 7)
    reflect_phase = next(phase for phase in record.phases if phase.id == "reflect")
    assert reflect_phase.completion_token_ids == (20, 21, 22)


def test_retry_wrong_gets_failed_terminal_and_no_credit():
    record = _execute(
        {
            "attempt_1": "answer: 41",
            "reflect": "Try again.",
            "attempt_2": "answer: 40",
        }
    )

    assert record.terminal_status is TerminalStatus.FAILED
    assert record.credit_events == ()


@pytest.mark.parametrize(
    "text,expected",
    [
        ("answer: 8,510", "8,510"),
        ("Final answer is -3/4.", "-3/4"),
        ("Therefore 42", "42"),
        (r"The final value is \\boxed{17}.", "17"),
        ("42", "42"),
    ],
)
def test_math_answer_parser_accepts_common_real_completion_forms(text, expected):
    parsed = math_answer_parser(text, {"answer": "answer"})

    assert parsed.ok
    assert parsed.artifacts["answer"] == expected


@pytest.mark.parametrize(
    "text",
    [
        "I computed the expression but forgot the final answer.",
        "The result is probably nearby.",
        "",
    ],
)
def test_math_answer_parser_rejects_unmarked_non_answer_text(text):
    parsed = math_answer_parser(text, {"answer": "answer"})

    assert not parsed.ok


def test_reflection_text_parser_rejects_low_information_boilerplate():
    assert not reflection_text_parser("Try again.", {"completion_text": "reflection_text"}).ok
    assert not reflection_text_parser("Recompute.", {"completion_text": "reflection_text"}).ok

    parsed = reflection_text_parser(
        "The sign was wrong in the first subtraction; recompute that term.",
        {"completion_text": "reflection_text"},
    )
    assert parsed.ok


def test_hidden_source_answer_in_policy_prompt_rejected_at_compile_time():
    graph = _graph().spec
    attempt = graph.phases["attempt_1"]
    assert isinstance(attempt, PolicyCallPhaseSpec)
    phases = dict(graph.phases)
    phases["attempt_1"] = replace(attempt, inputs={"answer": "source.answer"})
    bad = replace(graph, phases=phases)

    with pytest.raises(ValidationError, match="source.answer"):
        RolloutGraphCompiler(
            registered_gates=frozenset(default_gates()),
            registered_parsers=frozenset(default_parsers()),
        ).compile(bad)


def test_future_artifact_ref_rejected_at_compile_time():
    graph = _graph().spec
    attempt = graph.phases["attempt_1"]
    assert isinstance(attempt, PolicyCallPhaseSpec)
    phases = dict(graph.phases)
    phases["attempt_1"] = replace(attempt, inputs={"future": "attempt_2.answer"})
    bad = replace(graph, phases=phases)

    with pytest.raises(ValidationError, match="future artifact"):
        RolloutGraphCompiler(
            registered_gates=frozenset(default_gates()),
            registered_parsers=frozenset(default_parsers()),
        ).compile(bad)


def test_unknown_gate_rejected_before_compile_succeeds():
    graph = _graph().spec
    grade = graph.phases["grade_1"]
    phases = dict(graph.phases)
    phases["grade_1"] = replace(grade, gates=("not_a_gate",))
    bad = replace(graph, phases=phases)

    with pytest.raises(ValidationError, match="unknown gate"):
        RolloutGraphCompiler(
            registered_gates=frozenset(default_gates()),
            registered_parsers=frozenset(default_parsers()),
        ).compile(bad)


def test_answer_exact_verifier_cannot_use_source_answer_as_candidate():
    graph = _graph().spec
    grade = graph.phases["grade_1"]
    phases = dict(graph.phases)
    phases["grade_1"] = replace(grade, inputs={"answer": "source.answer", "task": "source.task"})
    bad = replace(graph, phases=phases)

    with pytest.raises(ValidationError, match="source.answer"):
        RolloutGraphCompiler(
            registered_gates=frozenset(default_gates()),
            registered_parsers=frozenset(default_parsers()),
        ).compile(bad)


def test_unknown_parser_rejected_before_compile_succeeds():
    graph = _graph().spec
    attempt = graph.phases["attempt_1"]
    assert isinstance(attempt, PolicyCallPhaseSpec)
    phases = dict(graph.phases)
    phases["attempt_1"] = replace(attempt, parser="not_a_parser")
    bad = replace(graph, phases=phases)

    with pytest.raises(ValidationError, match="unknown parser"):
        RolloutGraphCompiler(
            registered_gates=frozenset(default_gates()),
            registered_parsers=frozenset(default_parsers()),
        ).compile(bad)


def test_credit_route_to_non_updating_policy_rejected():
    graph = _graph().spec
    policies = dict(graph.policies)
    policies["reflector"] = replace(policies["reflector"], update=False)
    bad = replace(graph, policies=policies)

    with pytest.raises(ValidationError, match="non-trainable policy"):
        RolloutGraphCompiler(
            registered_gates=frozenset(default_gates()),
            registered_parsers=frozenset(default_parsers()),
        ).compile(bad)


def test_raw_string_predicate_rejected():
    graph = _graph().spec
    route = graph.credit.routes[0]
    bad_route = CreditRouteSpec(
        id="bad_string_predicate",
        when="grade_1.rejected and grade_2.verified",  # type: ignore[arg-type]
        reward=RewardSpec(value=1.0),
        target=route.target,
    )
    bad = replace(
        graph,
        credit=replace(graph.credit, routes=(bad_route,)),
    )

    with pytest.raises(ValidationError, match="unsupported predicate"):
        RolloutGraphCompiler(
            registered_gates=frozenset(default_gates()),
            registered_parsers=frozenset(default_parsers()),
        ).compile(bad)


def test_credit_route_to_verifier_phase_rejected():
    graph = _graph().spec
    route = graph.credit.routes[0]
    bad_route = replace(
        route,
        target=CreditTargetSpec(policy="reflector", phase="grade_1", mask=route.target.mask),
    )
    bad = replace(graph, credit=replace(graph.credit, routes=(bad_route,)))

    with pytest.raises(ValidationError, match="non-policy phase"):
        RolloutGraphCompiler(
            registered_gates=frozenset(default_gates()),
            registered_parsers=frozenset(default_parsers()),
        ).compile(bad)


def test_empty_all_predicate_rejected():
    graph = _graph().spec
    route = graph.credit.routes[0]
    bad_route = replace(route, when=AllPredicate(()))
    bad = replace(graph, credit=replace(graph.credit, routes=(bad_route,)))

    with pytest.raises(ValidationError, match="at least one term"):
        RolloutGraphCompiler(
            registered_gates=frozenset(default_gates()),
            registered_parsers=frozenset(default_parsers()),
        ).compile(bad)
