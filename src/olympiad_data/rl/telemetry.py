"""Telemetry extraction, reducers, sinks, and adaptation decisions for RL rollouts."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
try:
    from enum import StrEnum
except ImportError:
    from strenum import StrEnum  # type: ignore[no-redef]
from pathlib import Path
from typing import Mapping, Sequence

from olympiad_data.rl.schema import GateStatus, RolloutRecord, TerminalStatus
from olympiad_data.rl.security import assert_no_sensitive_values, stable_json_dumps, to_jsonable


class TelemetryEventType(StrEnum):
    ROLLOUT_TERMINAL = "rollout_terminal"
    PHASE_STATUS = "phase_status"
    GATE_STATUS = "gate_status"
    CREDIT_EVENT = "credit_event"
    PARSER_FAILURE = "parser_failure"
    VERIFIER_FAILURE = "verifier_failure"


class ReducerKind(StrEnum):
    EMA = "ema"
    RATE = "rate"


class AdaptationActionKind(StrEnum):
    REQUIRE_MANUAL_REVIEW = "require_manual_review"
    ADVANCE_CURRICULUM = "advance_curriculum"


@dataclass(frozen=True, slots=True)
class TelemetryEvent:
    event_id: str
    timestamp_ms: int
    run_id: str
    rollout_id: str
    recipe_id: str
    source_stage: str | None
    problem_type: str | None
    event_type: TelemetryEventType
    payload: Mapping[str, object]

    def to_json_dict(self) -> dict[str, object]:
        return {
            "event_id": self.event_id,
            "timestamp_ms": self.timestamp_ms,
            "run_id": self.run_id,
            "rollout_id": self.rollout_id,
            "recipe_id": self.recipe_id,
            "source_stage": self.source_stage,
            "problem_type": self.problem_type,
            "event_type": self.event_type.value,
            "payload": _json_safe(self.payload),
        }


@dataclass(frozen=True, slots=True)
class AdaptiveMetricValue:
    value: float
    count: int
    ready: bool


@dataclass(frozen=True, slots=True)
class AdaptationDecision:
    kind: AdaptationActionKind
    reason: str
    labels: Mapping[str, str]
    metric_value: float


@dataclass(slots=True)
class EmaReducer:
    id: str
    alpha: float
    initial: float = 0.0
    min_count: int = 1
    values: dict[tuple[tuple[str, str], ...], AdaptiveMetricValue] = field(default_factory=dict)

    def update(self, labels: Mapping[str, str], value: float) -> AdaptiveMetricValue:
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"EMA reducer {self.id!r} requires bounded value in [0,1], got {value}")
        key = _label_key(labels)
        previous = self.values.get(
            key,
            AdaptiveMetricValue(value=self.initial, count=0, ready=False),
        )
        next_value = self.alpha * value + (1.0 - self.alpha) * previous.value
        count = previous.count + 1
        metric = AdaptiveMetricValue(
            value=next_value,
            count=count,
            ready=count >= self.min_count,
        )
        self.values[key] = metric
        return metric

    def get(self, labels: Mapping[str, str]) -> AdaptiveMetricValue | None:
        return self.values.get(_label_key(labels))


@dataclass(slots=True)
class RateReducer:
    id: str
    window: int
    min_count: int = 1
    windows: dict[tuple[tuple[str, str], ...], deque[tuple[int, int]]] = field(default_factory=dict)

    def update(self, labels: Mapping[str, str], *, numerator: bool, denominator: bool = True) -> AdaptiveMetricValue:
        if self.window < 1:
            raise ValueError(f"rate reducer {self.id!r} requires window >= 1")
        key = _label_key(labels)
        values = self.windows.setdefault(key, deque(maxlen=self.window))
        values.append((1 if numerator else 0, 1 if denominator else 0))
        den = sum(item[1] for item in values)
        num = sum(item[0] for item in values)
        rate = float(num / den) if den else 0.0
        return AdaptiveMetricValue(
            value=rate,
            count=den,
            ready=den >= self.min_count,
        )


class JsonlTelemetrySink:
    """Append telemetry events as JSON Lines."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def write(self, events: Sequence[TelemetryEvent]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as handle:
            for event in events:
                handle.write(stable_json_dumps(event.to_json_dict()) + "\n")


def extract_events(
    record: RolloutRecord,
    *,
    run_id: str,
    timestamp_ms: int,
) -> tuple[TelemetryEvent, ...]:
    events: list[TelemetryEvent] = []
    base = {
        "run_id": run_id,
        "rollout_id": record.rollout_id,
        "recipe_id": record.recipe_id,
        "source_stage": record.source_provenance.stage_id,
        "problem_type": record.source_provenance.problem_type,
    }
    events.append(
        TelemetryEvent(
            event_id=f"{record.rollout_id}:terminal",
            timestamp_ms=timestamp_ms,
            event_type=TelemetryEventType.ROLLOUT_TERMINAL,
            payload={
                "terminal_status": record.terminal_status.value,
                "hidden_artifact_count": record.hidden_artifact_count,
                "credit_event_count": len(record.credit_events),
            },
            **base,
        )
    )
    for phase in record.phases:
        events.append(
            TelemetryEvent(
                event_id=f"{record.rollout_id}:phase:{phase.id}",
                timestamp_ms=timestamp_ms,
                event_type=TelemetryEventType.PHASE_STATUS,
                payload={
                    "phase_id": phase.id,
                    "phase_kind": phase.kind.value,
                    "phase_status": phase.status.value,
                    "policy": phase.policy,
                    "error": phase.error,
                },
                **base,
            )
        )
        if phase.status.value in {"unknown", "timeout", "error"} and phase.kind.value == "verifier":
            events.append(
                TelemetryEvent(
                    event_id=f"{record.rollout_id}:verifier_failure:{phase.id}",
                    timestamp_ms=timestamp_ms,
                    event_type=TelemetryEventType.VERIFIER_FAILURE,
                    payload={
                        "phase_id": phase.id,
                        "phase_status": phase.status.value,
                    },
                    **base,
                )
            )
        if phase.status.value in {"rejected", "error"} and phase.kind.value == "policy_call":
            events.append(
                TelemetryEvent(
                    event_id=f"{record.rollout_id}:parser_failure:{phase.id}",
                    timestamp_ms=timestamp_ms,
                    event_type=TelemetryEventType.PARSER_FAILURE,
                    payload={
                        "phase_id": phase.id,
                        "phase_status": phase.status.value,
                        "error": phase.error,
                    },
                    **base,
                )
            )
        for check in phase.gate_checks:
            events.append(
                TelemetryEvent(
                    event_id=f"{record.rollout_id}:gate:{phase.id}:{check.gate}",
                    timestamp_ms=timestamp_ms,
                    event_type=TelemetryEventType.GATE_STATUS,
                    payload={
                        "phase_id": phase.id,
                        "gate_id": check.gate,
                        "backend": check.backend,
                        "gate_status": check.status.value,
                        "message": check.message,
                    },
                    **base,
                )
            )
    for index, credit in enumerate(record.credit_events):
        events.append(
            TelemetryEvent(
                event_id=f"{record.rollout_id}:credit:{index}:{credit.route}",
                timestamp_ms=timestamp_ms,
                event_type=TelemetryEventType.CREDIT_EVENT,
                payload={
                    "route": credit.route,
                    "value": credit.value,
                    "policy": credit.policy,
                    "phase": credit.phase,
                    "mask": credit.mask.value,
                },
                **base,
            )
        )
    _assert_no_hidden_values(record, events)
    return tuple(events)


def require_manual_review_if_rate_high(
    metric: AdaptiveMetricValue,
    *,
    labels: Mapping[str, str],
    threshold: float,
    reason: str,
) -> AdaptationDecision | None:
    if metric.ready and metric.value > threshold:
        return AdaptationDecision(
            kind=AdaptationActionKind.REQUIRE_MANUAL_REVIEW,
            reason=reason,
            labels=dict(labels),
            metric_value=metric.value,
        )
    return None


def advance_curriculum_if_success_stable(
    metric: AdaptiveMetricValue,
    *,
    labels: Mapping[str, str],
    threshold: float,
) -> AdaptationDecision | None:
    if metric.ready and metric.value >= threshold:
        return AdaptationDecision(
            kind=AdaptationActionKind.ADVANCE_CURRICULUM,
            reason="success EMA reached threshold",
            labels=dict(labels),
            metric_value=metric.value,
        )
    return None


def terminal_success_value(status: TerminalStatus | str) -> float:
    normalized = TerminalStatus(status)
    return 1.0 if normalized is TerminalStatus.SUCCESS else 0.0


def gate_unknown_value(status: GateStatus | str) -> bool:
    normalized = GateStatus(status)
    return normalized in {
        GateStatus.UNKNOWN,
        GateStatus.UNAVAILABLE,
        GateStatus.TIMEOUT,
        GateStatus.ERROR,
    }


def _label_key(labels: Mapping[str, str]) -> tuple[tuple[str, str], ...]:
    return tuple(sorted((str(key), str(value)) for key, value in labels.items()))


def _json_safe(value):
    return to_jsonable(value)


def _assert_no_hidden_values(record: RolloutRecord, events: Sequence[TelemetryEvent]) -> None:
    assert_no_sensitive_values([event.to_json_dict() for event in events], record.sensitive_values, surface="telemetry")
