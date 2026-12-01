from __future__ import annotations

from olympiad_data.rl.curriculum import CurriculumController, CurriculumControllerConfig
from olympiad_data.rl.schema import GateStatus, PhaseKind, PhaseStatus, TerminalStatus
from olympiad_data.rl.telemetry import AdaptationActionKind, TelemetryEvent, TelemetryEventType


def _event(event_type: TelemetryEventType, payload: dict[str, object], *, event_id: str) -> TelemetryEvent:
    return TelemetryEvent(
        event_id=event_id,
        timestamp_ms=1,
        run_id="run",
        rollout_id=event_id.split(":")[0],
        recipe_id="rl.fixture",
        source_stage="5.1",
        problem_type="fixture",
        event_type=event_type,
        payload=payload,
    )


def _terminal(event_id: str, status: TerminalStatus) -> TelemetryEvent:
    return _event(
        TelemetryEventType.ROLLOUT_TERMINAL,
        {"terminal_status": status.value, "hidden_artifact_count": 0, "credit_event_count": 0},
        event_id=event_id,
    )


def _gate(event_id: str, status: GateStatus) -> TelemetryEvent:
    return _event(
        TelemetryEventType.GATE_STATUS,
        {"phase_id": "grade", "gate_id": "answer_exact", "backend": "local", "gate_status": status.value},
        event_id=event_id,
    )


def _phase(event_id: str, kind: PhaseKind, status: PhaseStatus, phase_id: str) -> TelemetryEvent:
    return _event(
        TelemetryEventType.PHASE_STATUS,
        {
            "phase_id": phase_id,
            "phase_kind": kind.value,
            "phase_status": status.value,
            "policy": "solver" if kind is PhaseKind.POLICY_CALL else None,
        },
        event_id=event_id,
    )


def _controller() -> CurriculumController:
    return CurriculumController(
        CurriculumControllerConfig(
            success_alpha=1.0,
            success_threshold=1.0,
            unknown_rate_threshold=0.5,
            parser_failure_threshold=0.5,
            verifier_failure_threshold=0.5,
            min_count=2,
            rate_window=4,
        )
    )


def test_success_decision_waits_for_min_count_then_advances():
    controller = _controller()

    first = controller.observe_event(_terminal("r1:terminal", TerminalStatus.SUCCESS))
    second = controller.observe_event(_terminal("r2:terminal", TerminalStatus.SUCCESS))

    assert first.metrics[0].name == "success_ema"
    assert not first.metrics[0].ready
    assert first.decisions == ()
    assert second.metrics[0].ready
    assert [decision.kind for decision in second.decisions] == [AdaptationActionKind.ADVANCE_CURRICULUM]


def test_gate_unknown_manual_review_waits_for_min_count():
    controller = _controller()

    first = controller.observe_event(_gate("r1:gate", GateStatus.UNKNOWN))
    second = controller.observe_event(_gate("r2:gate", GateStatus.TIMEOUT))

    assert first.metrics[0].name == "gate_unknown_rate"
    assert first.metrics[0].value == 1.0
    assert not first.metrics[0].ready
    assert first.decisions == ()
    assert second.metrics[0].ready
    assert second.decisions[0].kind is AdaptationActionKind.REQUIRE_MANUAL_REVIEW


def test_parser_and_verifier_failure_rates_are_counted_from_phase_statuses():
    controller = _controller()

    parser_ok = controller.observe_event(_phase("r1:phase:attempt", PhaseKind.POLICY_CALL, PhaseStatus.COMPLETED, "attempt"))
    parser_bad = controller.observe_event(_phase("r2:phase:attempt", PhaseKind.POLICY_CALL, PhaseStatus.REJECTED, "attempt"))
    verifier_bad_1 = controller.observe_event(_phase("r1:phase:grade", PhaseKind.VERIFIER, PhaseStatus.UNKNOWN, "grade"))
    verifier_bad_2 = controller.observe_event(_phase("r2:phase:grade", PhaseKind.VERIFIER, PhaseStatus.ERROR, "grade"))

    assert parser_ok.metrics[0].name == "parser_failure_rate"
    assert parser_bad.metrics[0].value == 0.5
    assert parser_bad.metrics[0].ready
    assert parser_bad.decisions == ()
    assert verifier_bad_1.decisions == ()
    assert verifier_bad_2.metrics[0].name == "verifier_failure_rate"
    assert verifier_bad_2.metrics[0].value == 1.0
    assert verifier_bad_2.decisions[0].kind is AdaptationActionKind.REQUIRE_MANUAL_REVIEW


def test_explicit_parser_and_verifier_failure_events_update_metrics():
    controller = _controller()
    parser_failure = _event(
        TelemetryEventType.PARSER_FAILURE,
        {"phase_id": "attempt", "phase_status": "error", "error": "parse failed"},
        event_id="r1:parser_failure:attempt",
    )
    verifier_failure = _event(
        TelemetryEventType.VERIFIER_FAILURE,
        {"phase_id": "grade", "phase_status": "timeout"},
        event_id="r1:verifier_failure:grade",
    )

    parser_update = controller.observe_events([parser_failure, parser_failure])
    verifier_update = controller.observe_event(verifier_failure)

    assert len(parser_update.metrics) == 1
    assert parser_update.metrics[0].name == "parser_failure_rate"
    assert parser_update.metrics[0].count == 1
    assert verifier_update.metrics[0].name == "verifier_failure_rate"
    assert verifier_update.metrics[0].count == 1
