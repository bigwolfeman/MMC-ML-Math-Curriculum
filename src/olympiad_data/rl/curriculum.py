"""Reducer-backed curriculum controller for RL rollout telemetry."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

from olympiad_data.rl.schema import RolloutRecord
from olympiad_data.rl.telemetry import (
    AdaptationDecision,
    EmaReducer,
    RateReducer,
    TelemetryEvent,
    TelemetryEventType,
    advance_curriculum_if_success_stable,
    extract_events,
    gate_unknown_value,
    require_manual_review_if_rate_high,
    terminal_success_value,
)


@dataclass(frozen=True, slots=True)
class CurriculumControllerConfig:
    success_alpha: float = 0.25
    success_threshold: float = 0.95
    unknown_rate_threshold: float = 0.20
    parser_failure_threshold: float = 0.05
    verifier_failure_threshold: float = 0.10
    min_count: int = 16
    rate_window: int = 64
    label_keys: tuple[str, ...] = ("recipe_id", "source_stage", "problem_type")


@dataclass(frozen=True, slots=True)
class CurriculumMetric:
    name: str
    labels: Mapping[str, str]
    value: float
    count: int
    ready: bool


@dataclass(frozen=True, slots=True)
class CurriculumUpdate:
    metrics: tuple[CurriculumMetric, ...]
    decisions: tuple[AdaptationDecision, ...]


@dataclass(slots=True)
class CurriculumController:
    config: CurriculumControllerConfig = field(default_factory=CurriculumControllerConfig)
    success: EmaReducer = field(init=False)
    gate_unknown: RateReducer = field(init=False)
    parser_failure: RateReducer = field(init=False)
    verifier_failure: RateReducer = field(init=False)
    _seen_metric_events: set[tuple[str, str]] = field(default_factory=set, init=False)

    def __post_init__(self) -> None:
        if not 0.0 <= self.config.success_alpha <= 1.0:
            raise ValueError("success_alpha must be in [0, 1]")
        if self.config.min_count < 1:
            raise ValueError("min_count must be >= 1")
        if self.config.rate_window < 1:
            raise ValueError("rate_window must be >= 1")
        self.success = EmaReducer("rl_success_ema", alpha=self.config.success_alpha, initial=0.0, min_count=self.config.min_count)
        self.gate_unknown = RateReducer("rl_gate_unknown_rate", window=self.config.rate_window, min_count=self.config.min_count)
        self.parser_failure = RateReducer("rl_parser_failure_rate", window=self.config.rate_window, min_count=self.config.min_count)
        self.verifier_failure = RateReducer("rl_verifier_failure_rate", window=self.config.rate_window, min_count=self.config.min_count)

    def observe_rollout(self, record: RolloutRecord, *, run_id: str, timestamp_ms: int) -> CurriculumUpdate:
        return self.observe_events(extract_events(record, run_id=run_id, timestamp_ms=timestamp_ms))

    def observe_events(self, events: Iterable[TelemetryEvent]) -> CurriculumUpdate:
        metrics: list[CurriculumMetric] = []
        decisions: list[AdaptationDecision] = []
        for event in events:
            update = self.observe_event(event)
            metrics.extend(update.metrics)
            decisions.extend(update.decisions)
        return CurriculumUpdate(metrics=tuple(metrics), decisions=tuple(decisions))

    def observe_event(self, event: TelemetryEvent) -> CurriculumUpdate:
        if (event.event_type.value, event.event_id) in self._seen_metric_events:
            return CurriculumUpdate(metrics=(), decisions=())
        self._seen_metric_events.add((event.event_type.value, event.event_id))

        if event.event_type is TelemetryEventType.ROLLOUT_TERMINAL:
            return self._observe_terminal(event)
        if event.event_type is TelemetryEventType.GATE_STATUS:
            return self._observe_gate_status(event)
        if event.event_type is TelemetryEventType.PHASE_STATUS:
            return self._observe_phase_status(event)
        if event.event_type is TelemetryEventType.PARSER_FAILURE:
            return self._observe_explicit_failure(event, metric_name="parser_failure", reducer=self.parser_failure)
        if event.event_type is TelemetryEventType.VERIFIER_FAILURE:
            return self._observe_explicit_failure(event, metric_name="verifier_failure", reducer=self.verifier_failure)
        return CurriculumUpdate(metrics=(), decisions=())

    def _observe_terminal(self, event: TelemetryEvent) -> CurriculumUpdate:
        labels = _base_labels(event, self.config.label_keys)
        status = _required_payload_str(event, "terminal_status")
        metric = self.success.update(labels, terminal_success_value(status))
        wrapped = CurriculumMetric("success_ema", labels, metric.value, metric.count, metric.ready)
        decision = advance_curriculum_if_success_stable(metric, labels=labels, threshold=self.config.success_threshold)
        return CurriculumUpdate(metrics=(wrapped,), decisions=tuple(item for item in (decision,) if item is not None))

    def _observe_gate_status(self, event: TelemetryEvent) -> CurriculumUpdate:
        labels = dict(_base_labels(event, self.config.label_keys))
        labels["gate_id"] = _required_payload_str(event, "gate_id")
        status = _required_payload_str(event, "gate_status")
        metric = self.gate_unknown.update(labels, numerator=gate_unknown_value(status))
        wrapped = CurriculumMetric("gate_unknown_rate", labels, metric.value, metric.count, metric.ready)
        decision = require_manual_review_if_rate_high(
            metric,
            labels=labels,
            threshold=self.config.unknown_rate_threshold,
            reason="gate unknown rate exceeded threshold",
        )
        return CurriculumUpdate(metrics=(wrapped,), decisions=tuple(item for item in (decision,) if item is not None))

    def _observe_phase_status(self, event: TelemetryEvent) -> CurriculumUpdate:
        phase_kind = _optional_payload_str(event, "phase_kind")
        if phase_kind == "policy_call":
            labels = self._phase_labels(event)
            failed = _required_payload_str(event, "phase_status") in {"rejected", "error"}
            metric = self.parser_failure.update(labels, numerator=failed)
            wrapped = CurriculumMetric("parser_failure_rate", labels, metric.value, metric.count, metric.ready)
            decision = require_manual_review_if_rate_high(
                metric,
                labels=labels,
                threshold=self.config.parser_failure_threshold,
                reason="parser failure rate exceeded threshold",
            )
            return CurriculumUpdate(metrics=(wrapped,), decisions=tuple(item for item in (decision,) if item is not None))
        if phase_kind == "verifier":
            labels = self._phase_labels(event)
            failed = _required_payload_str(event, "phase_status") in {"unknown", "timeout", "error"}
            metric = self.verifier_failure.update(labels, numerator=failed)
            wrapped = CurriculumMetric("verifier_failure_rate", labels, metric.value, metric.count, metric.ready)
            decision = require_manual_review_if_rate_high(
                metric,
                labels=labels,
                threshold=self.config.verifier_failure_threshold,
                reason="verifier failure rate exceeded threshold",
            )
            return CurriculumUpdate(metrics=(wrapped,), decisions=tuple(item for item in (decision,) if item is not None))
        return CurriculumUpdate(metrics=(), decisions=())

    def _observe_explicit_failure(
        self,
        event: TelemetryEvent,
        *,
        metric_name: str,
        reducer: RateReducer,
    ) -> CurriculumUpdate:
        labels = self._phase_labels(event)
        metric = reducer.update(labels, numerator=True)
        wrapped = CurriculumMetric(f"{metric_name}_rate", labels, metric.value, metric.count, metric.ready)
        threshold = (
            self.config.parser_failure_threshold
            if metric_name == "parser_failure"
            else self.config.verifier_failure_threshold
        )
        decision = require_manual_review_if_rate_high(
            metric,
            labels=labels,
            threshold=threshold,
            reason=f"{metric_name.replace('_', ' ')} rate exceeded threshold",
        )
        return CurriculumUpdate(metrics=(wrapped,), decisions=tuple(item for item in (decision,) if item is not None))

    def _phase_labels(self, event: TelemetryEvent) -> dict[str, str]:
        labels = dict(_base_labels(event, self.config.label_keys))
        labels["phase_id"] = _required_payload_str(event, "phase_id")
        return labels


def _base_labels(event: TelemetryEvent, label_keys: Sequence[str]) -> dict[str, str]:
    values = {
        "recipe_id": event.recipe_id,
        "source_stage": event.source_stage,
        "problem_type": event.problem_type,
    }
    labels: dict[str, str] = {}
    for key in label_keys:
        value = values.get(key)
        labels[key] = value if value is not None else "<none>"
    return labels


def _required_payload_str(event: TelemetryEvent, key: str) -> str:
    value = event.payload.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"telemetry event {event.event_id!r} missing string payload {key!r}")
    return value


def _optional_payload_str(event: TelemetryEvent, key: str) -> str | None:
    value = event.payload.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"telemetry event {event.event_id!r} payload {key!r} must be a string")
    return value
