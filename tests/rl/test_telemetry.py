from __future__ import annotations

import json

import olympiad_data.rl  # noqa: F401 - imports standard rollout registrations
from olympiad_data.rl.dsl import build_rollout_graph
from olympiad_data.rl.rollout import (
    RolloutExecutor,
    RolloutTask,
    ScriptedPolicyRuntime,
    default_gates,
    default_parsers,
)
from olympiad_data.rl.schema import TerminalStatus
from olympiad_data.rl.telemetry import (
    AdaptationActionKind,
    EmaReducer,
    JsonlTelemetrySink,
    RateReducer,
    extract_events,
    gate_unknown_value,
    require_manual_review_if_rate_high,
    terminal_success_value,
    advance_curriculum_if_success_stable,
)


def _record(secret_answer: str = "SECRET_GOLD"):
    graph = build_rollout_graph(
        "reflect_retry_reward_v1",
        registered_gates=frozenset(default_gates()),
        registered_parsers=frozenset(default_parsers()),
    )
    return RolloutExecutor(
        graph,
        policy_runtime=ScriptedPolicyRuntime(
            {
                "attempt_1": "answer: wrong",
                "reflect": "The first answer was not exact.",
                "attempt_2": "answer: wrong again",
            }
        ),
        parsers=default_parsers(),
        gates=default_gates(),
    ).execute(
        RolloutTask(
            recipe_id="rl.meta.reflect_retry.stage59",
            problem="fixture",
            answer=secret_answer,
            stage_id="59.2.4",
            problem_type="fixture",
            seed=123,
        )
    )


def test_extract_events_does_not_export_hidden_source_answer():
    record = _record(secret_answer="SECRET_GOLD")
    events = extract_events(record, run_id="run1", timestamp_ms=100)
    rendered = "\n".join(json.dumps(event.to_json_dict(), sort_keys=True) for event in events)

    assert "SECRET_GOLD" not in rendered
    assert "hidden_artifact_count" in rendered
    assert any(event.event_type.value == "gate_status" for event in events)


def test_jsonl_sink_writes_exact_event_lines(tmp_path):
    record = _record()
    events = extract_events(record, run_id="run1", timestamp_ms=100)[:2]
    path = tmp_path / "events.jsonl"

    JsonlTelemetrySink(path).write(events)

    lines = [json.loads(line) for line in path.read_text().splitlines()]
    assert len(lines) == 2
    assert lines[0]["event_id"] == events[0].event_id
    assert lines[0]["event_type"] == "rollout_terminal"
    assert lines[1]["event_type"] == "phase_status"


def test_ema_success_matches_hand_computed_values():
    reducer = EmaReducer("ema_success", alpha=0.5, initial=0.0, min_count=3)
    labels = {"recipe_id": "r1"}

    first = reducer.update(labels, 1.0)
    second = reducer.update(labels, 0.0)
    third = reducer.update(labels, 1.0)

    assert first.value == 0.5
    assert not first.ready
    assert second.value == 0.25
    assert not second.ready
    assert third.value == 0.625
    assert third.ready


def test_rate_window_evicts_old_observations():
    reducer = RateReducer("unknown_rate", window=3, min_count=3)
    labels = {"recipe_id": "r1", "gate_id": "answer_exact"}

    reducer.update(labels, numerator=True)
    reducer.update(labels, numerator=False)
    reducer.update(labels, numerator=True)
    metric = reducer.update(labels, numerator=False)

    assert metric.value == 1 / 3
    assert metric.count == 3
    assert metric.ready


def test_verifier_unknown_rate_emits_manual_review():
    reducer = RateReducer("unknown_rate", window=3, min_count=3)
    labels = {"recipe_id": "r1", "gate_id": "answer_exact"}
    for status in ("unknown", "verified", "timeout"):
        metric = reducer.update(labels, numerator=gate_unknown_value(status))

    decision = require_manual_review_if_rate_high(
        metric,
        labels=labels,
        threshold=0.5,
        reason="verifier health",
    )

    assert decision is not None
    assert decision.kind is AdaptationActionKind.REQUIRE_MANUAL_REVIEW
    assert decision.labels == labels


def test_success_ema_emits_advance_curriculum_without_mutating_trainer():
    reducer = EmaReducer("success", alpha=1.0, initial=0.0, min_count=2)
    labels = {"recipe_id": "r1"}
    reducer.update(labels, terminal_success_value(TerminalStatus.SUCCESS))
    metric = reducer.update(labels, terminal_success_value(TerminalStatus.SUCCESS))

    decision = advance_curriculum_if_success_stable(metric, labels=labels, threshold=0.95)

    assert decision is not None
    assert decision.kind is AdaptationActionKind.ADVANCE_CURRICULUM
    assert decision.labels == labels
    assert decision.metric_value == 1.0
