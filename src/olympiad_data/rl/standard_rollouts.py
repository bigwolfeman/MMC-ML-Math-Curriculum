"""Standard rollout graph declarations."""

from __future__ import annotations

from olympiad_data.rl.dsl import rollout
from olympiad_data.rl.dsl.registry import loss_registry, telemetry_profile_registry


@loss_registry.register("grpo_reflection_credit_v1")
def grpo_reflection_credit_v1():
    return {
        "algorithm": "grpo",
        "credit_source": "rollout_credit_events",
    }


@telemetry_profile_registry.register("basic_rollout_health_v1")
def basic_rollout_health_v1():
    return {
        "events": (
            "rollout_terminal",
            "phase_status",
            "gate_status",
            "credit_event",
            "parser_failure",
            "verifier_failure",
        )
    }


@telemetry_profile_registry.register("example_reflect_retry_health_v1")
def example_reflect_retry_health_v1():
    return {
        "events": (
            "rollout_terminal",
            "phase_status",
            "gate_status",
            "credit_event",
            "parser_failure",
            "verifier_failure",
        ),
        "branch_metrics": (
            "direct_success_no_update",
            "fail_then_success",
            "fail_then_fail",
            "verifier_unknown_or_timeout",
        ),
    }


@rollout("direct_answer_reward_v1")
def direct_answer_reward_v1(g):
    """One-shot answer graph: verified answers receive solver-token credit."""

    solver = g.policy("solver", model_ref="trainable")

    answer = g.policy_call(
        "answer",
        policy=solver,
        prompt="Solve",
        parser="math_answer_v1",
        inputs={"problem": g.source.problem},
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=512,
    )
    grade = g.verify(
        "grade",
        inputs={"answer": answer.answer, "task": g.source.task},
        gates=["answer_exact"],
    )
    stop_success = g.terminate("stop_success", status="success")
    stop_failure = g.terminate("stop_failure", status="failed")
    stop_unknown = g.terminate("stop_unknown", status="unknown")
    stop_timeout = g.terminate("stop_timeout", status="timeout")
    stop_error = g.terminate("stop_error", status="error")

    grade.on(
        verified=stop_success,
        rejected=stop_failure,
        unknown=stop_unknown,
        timeout=stop_timeout,
        error=stop_error,
    )

    g.credit(
        "direct_answer_correct",
        when=grade.verified,
        target=answer.tokens,
        value=1.0,
        normalize="group",
    )


@rollout("retry_answer_reward_v1")
def retry_answer_reward_v1(g):
    """Retry answer graph without a reflection phase."""

    solver = g.policy("solver", model_ref="trainable")

    attempt_1 = g.policy_call(
        "attempt_1",
        policy=solver,
        prompt="Solve",
        parser="math_answer_v1",
        inputs={"problem": g.source.problem},
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=512,
    )
    grade_1 = g.verify(
        "grade_1",
        inputs={"answer": attempt_1.answer, "task": g.source.task},
        gates=["answer_exact"],
    )
    stop_success = g.terminate("stop_success_no_update", status="no_update")
    attempt_2 = g.policy_call(
        "attempt_2",
        policy=solver,
        prompt="Solve",
        parser="math_answer_v1",
        inputs={
            "problem": g.source.problem,
            "previous_attempt": attempt_1.completion_text,
        },
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=512,
    )
    grade_2 = g.verify(
        "grade_2",
        inputs={"answer": attempt_2.answer, "task": g.source.task},
        gates=["answer_exact"],
    )
    stop_retry_success = g.terminate("stop_retry_success", status="success")
    stop_failure = g.terminate("stop_failure", status="failed")
    stop_unknown = g.terminate("stop_unknown", status="unknown")
    stop_timeout = g.terminate("stop_timeout", status="timeout")
    stop_error = g.terminate("stop_error", status="error")

    grade_1.on(
        verified=stop_success,
        rejected=attempt_2,
        unknown=stop_unknown,
        timeout=stop_timeout,
        error=stop_error,
    )
    grade_2.on(
        verified=stop_retry_success,
        rejected=stop_failure,
        unknown=stop_unknown,
        timeout=stop_timeout,
        error=stop_error,
    )

    g.credit(
        "retry_answer_corrected",
        when=grade_1.rejected & grade_2.verified,
        target=attempt_2.tokens,
        value=1.0,
        normalize="group",
    )


@rollout("self_check_answer_reward_v1")
def self_check_answer_reward_v1(g):
    """Self-check/refine text followed by a final answer."""

    solver = g.policy("solver", model_ref="trainable")

    self_check = g.policy_call(
        "self_check",
        policy=solver,
        prompt="Check",
        parser="plain_text_nonempty_v1",
        inputs={"problem": g.source.problem},
        outputs={"completion_text": "reflection_text"},
        max_tokens=192,
    )
    final_answer = g.policy_call(
        "final_answer",
        policy=solver,
        prompt="Solve",
        parser="math_answer_v1",
        inputs={
            "problem": g.source.problem,
            "self_check": self_check.completion_text,
        },
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=512,
    )
    grade = g.verify(
        "grade",
        inputs={"answer": final_answer.answer, "task": g.source.task},
        gates=["answer_exact"],
    )
    stop_success = g.terminate("stop_success", status="success")
    stop_failure = g.terminate("stop_failure", status="failed")
    stop_unknown = g.terminate("stop_unknown", status="unknown")
    stop_timeout = g.terminate("stop_timeout", status="timeout")
    stop_error = g.terminate("stop_error", status="error")

    g.connect(self_check, final_answer)
    grade.on(
        verified=stop_success,
        rejected=stop_failure,
        unknown=stop_unknown,
        timeout=stop_timeout,
        error=stop_error,
    )

    g.credit(
        "self_check_final_answer_correct",
        when=grade.verified,
        target=final_answer.tokens,
        value=1.0,
        normalize="group",
    )


@rollout("reflect_retry_reward_v1")
def reflect_retry_reward_v1(g):
    """Reflect-Retry-Reward graph from the RL schema docs."""

    solver = g.policy("solver", model_ref="trainable")
    reflector = g.policy(
        "reflector",
        model_ref="trainable",
        shares_weights_with=solver,
    )

    attempt_1 = g.policy_call(
        "attempt_1",
        policy=solver,
        prompt="Solve",
        parser="math_answer_v1",
        inputs={"problem": g.source.problem},
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=512,
    )
    grade_1 = g.verify(
        "grade_1",
        inputs={"answer": attempt_1.answer, "task": g.source.task},
        gates=["answer_exact"],
        failure_summary="bounded_math_failure_v1",
    )
    stop_success = g.terminate("stop_success_no_update", status="no_update")
    reflect = g.policy_call(
        "reflect",
        policy=reflector,
        prompt="Reflect",
        parser="plain_text_nonempty_v1",
        inputs={
            "problem": g.source.problem,
            "previous_attempt": attempt_1.completion_text,
            "failure_summary": grade_1.failure_summary,
        },
        outputs={"completion_text": "reflection_text"},
        max_tokens=128,
    )
    attempt_2 = g.policy_call(
        "attempt_2",
        policy=solver,
        prompt="Solve with reflection",
        parser="math_answer_v1",
        inputs={
            "problem": g.source.problem,
            "reflection": reflect.completion_text,
        },
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=512,
    )
    grade_2 = g.verify(
        "grade_2",
        inputs={"answer": attempt_2.answer, "task": g.source.task},
        gates=["answer_exact"],
    )
    stop_retry_success = g.terminate("stop_retry_success", status="success")
    stop_failure = g.terminate("stop_failure", status="failed")
    stop_unknown = g.terminate("stop_unknown", status="unknown")
    stop_timeout = g.terminate("stop_timeout", status="timeout")
    stop_error = g.terminate("stop_error", status="error")

    grade_1.on(
        verified=stop_success,
        rejected=reflect,
        unknown=stop_unknown,
        timeout=stop_timeout,
        error=stop_error,
    )
    g.connect(reflect, attempt_2)
    grade_2.on(
        verified=stop_retry_success,
        rejected=stop_failure,
        unknown=stop_unknown,
        timeout=stop_timeout,
        error=stop_error,
    )

    g.credit(
        "reflection_helped",
        when=grade_1.rejected & grade_2.verified,
        target=reflect.tokens,
        value=1.0,
        normalize="group",
    )


@rollout("example_reflect_retry_v1")
def example_reflect_retry_v1(g):
    """Example-style attempt, reflection, retry graph for answer-verified RL."""

    solver = g.policy("solver", model_ref="trainable")
    reflector = g.policy(
        "reflector",
        model_ref="trainable",
        shares_weights_with=solver,
    )

    attempt_0 = g.policy_call(
        "attempt_0",
        policy=solver,
        prompt="Solve",
        parser="math_answer_v1",
        inputs={"problem": g.source.problem},
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=512,
    )
    grade_0 = g.verify(
        "grade_0",
        inputs={"answer": attempt_0.answer, "task": g.source.task},
        gates=["answer_exact"],
        failure_summary="bounded_math_failure_v1",
    )
    stop_direct_success = g.terminate("stop_direct_success_no_update", status="no_update")
    reflect = g.policy_call(
        "reflect",
        policy=reflector,
        prompt="Reflect",
        parser="reflection_text_v1",
        inputs={
            "problem": g.source.problem,
            "previous_attempt": attempt_0.completion_text,
            "failure_summary": grade_0.failure_summary,
        },
        outputs={"completion_text": "reflection_text"},
        max_tokens=128,
    )
    attempt_1 = g.policy_call(
        "attempt_1",
        policy=solver,
        prompt="Solve with reflection",
        parser="math_answer_v1",
        inputs={
            "problem": g.source.problem,
            "reflection": reflect.completion_text,
        },
        outputs={"completion_text": "completion_text", "answer": "answer"},
        max_tokens=512,
    )
    grade_1 = g.verify(
        "grade_1",
        inputs={"answer": attempt_1.answer, "task": g.source.task},
        gates=["answer_exact"],
    )
    stop_retry_success = g.terminate("stop_retry_success", status="success")
    stop_failure = g.terminate("stop_failure", status="failed")
    stop_unknown = g.terminate("stop_unknown", status="unknown")
    stop_timeout = g.terminate("stop_timeout", status="timeout")
    stop_error = g.terminate("stop_error", status="error")

    grade_0.on(
        verified=stop_direct_success,
        rejected=reflect,
        unknown=stop_unknown,
        timeout=stop_timeout,
        error=stop_error,
    )
    g.connect(reflect, attempt_1)
    grade_1.on(
        verified=stop_retry_success,
        rejected=stop_failure,
        unknown=stop_unknown,
        timeout=stop_timeout,
        error=stop_error,
    )

    g.credit(
        "reflection_helped_retry",
        when=grade_0.rejected & reflect.completed & grade_1.verified,
        target=reflect.tokens,
        value=1.0,
        normalize="group",
    )
