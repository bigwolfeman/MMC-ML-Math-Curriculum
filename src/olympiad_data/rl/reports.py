"""Human-readable markdown reports for RL rollout runs."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Mapping, Sequence

from olympiad_data.rl.runner import RolloutBatchResult, RolloutBundleResult
from olympiad_data.rl.schema import RolloutRecord
from olympiad_data.rl.security import assert_no_sensitive_values
from olympiad_data.rl.telemetry import TelemetryEvent


@dataclass(frozen=True, slots=True)
class ReportMetric:
    name: str
    value: str | int | float


@dataclass(frozen=True, slots=True)
class ReportMetricsSection:
    title: str
    metrics: tuple[ReportMetric, ...]


_TRAIN_ONLY_NAME_FRAGMENTS = ("prompt_token_ids", "completion_token_ids", "logprob", "logprobs")
_PUBLIC_METRIC_ALIASES = {
    "reference_logprob_kind": "reference_source",
}


def render_run_report(
    result: RolloutBundleResult,
    *,
    model_fingerprints: Mapping[str, str] | None = None,
    train_metrics: Sequence[Mapping[str, object]] | None = None,
    eval_metrics: Sequence[Mapping[str, object]] | None = None,
    curriculum_actions: Sequence[Mapping[str, object]] | None = None,
) -> str:
    """Render a markdown report without hidden artifacts or train-only token data."""

    sections: list[str] = [
        f"# RL Run Report: {_escape_cell(_run_name(result))}",
        "",
        "## Config Summary",
        _table(
            ("Field", "Value"),
            (
                ("name", result.bundle.config.name),
                ("run_id", result.bundle.config.run_id or "(derived from name)"),
                ("selection_ref", result.bundle.config.selection_ref),
                ("sample_count", result.bundle.sample_count),
                ("eval_count", result.bundle.eval_count),
                ("output_dir", result.bundle.output_dir),
                ("seed", _optional_value(result.bundle.config.seed)),
            ),
        ),
        "",
        "## Model / Checkpoint / Tokenizer Fingerprints",
        _fingerprint_table(model_fingerprints),
        "",
        "## Rollout Terminal Status",
        _terminal_status_table(_batches(result)),
        "",
        "## Branch Metrics",
        _branch_metrics_table(_records(result)),
        "",
        "## Credit Route Counts",
        _credit_route_table(_records(result)),
        "",
        "## Parser / Verifier Failures",
        _failure_table(_records(result)),
        "",
        "## Reward Distribution",
        _reward_distribution_table(_records(result)),
        "",
        "## Train Metrics",
        _metric_rows_table(train_metrics),
        "",
        "## Eval Metrics",
        _metric_rows_table(eval_metrics),
        "",
        "## Curriculum Actions",
        _mapping_rows_table(curriculum_actions),
        "",
        "## Artifact Paths",
        _artifact_path_table(_batches(result)),
    ]
    report = "\n".join(sections).rstrip() + "\n"
    _assert_report_has_no_sensitive_values(result, report)
    _assert_report_has_no_train_only_names(report)
    return report


def write_run_report(
    result: RolloutBundleResult,
    *,
    path: str | Path | None = None,
    model_fingerprints: Mapping[str, str] | None = None,
    train_metrics: Sequence[Mapping[str, object]] | None = None,
    eval_metrics: Sequence[Mapping[str, object]] | None = None,
    curriculum_actions: Sequence[Mapping[str, object]] | None = None,
) -> Path:
    """Write ``report.md`` for a rollout bundle and return the written path."""

    report_path = Path(path) if path is not None else result.bundle.output_dir / "report.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        render_run_report(
            result,
            model_fingerprints=model_fingerprints,
            train_metrics=train_metrics,
            eval_metrics=eval_metrics,
            curriculum_actions=curriculum_actions,
        ),
        encoding="utf-8",
    )
    return report_path


def render_telemetry_report(
    *,
    run_id: str,
    events: Sequence[TelemetryEvent],
    artifact_paths: Mapping[str, str | Path] | None = None,
) -> str:
    """Render a compact report from telemetry-like events and explicit paths."""

    terminal_counts = Counter()
    credit_counts = Counter()
    parser_counts = Counter()
    verifier_counts = Counter()
    for event in events:
        if event.event_type.value == "rollout_terminal":
            terminal_counts[str(event.payload.get("terminal_status", "unknown"))] += 1
        elif event.event_type.value == "credit_event":
            credit_counts[str(event.payload.get("route", "unknown"))] += 1
        elif event.event_type.value == "parser_failure":
            parser_counts[str(event.payload.get("phase_status", "unknown"))] += 1
        elif event.event_type.value == "verifier_failure":
            verifier_counts[str(event.payload.get("phase_status", "unknown"))] += 1

    sections = [
        f"# RL Telemetry Report: {_escape_cell(run_id)}",
        "",
        "## Rollout Terminal Status",
        _counter_table(terminal_counts, "Status"),
        "",
        "## Credit Route Counts",
        _counter_table(credit_counts, "Route"),
        "",
        "## Parser / Verifier Failures",
        _table(
            ("Kind", "Status", "Count"),
            [("parser", key, value) for key, value in sorted(parser_counts.items())]
            + [("verifier", key, value) for key, value in sorted(verifier_counts.items())],
        ),
        "",
        "## Artifact Paths",
        _table(
            ("Artifact", "Path"),
            tuple((key, value) for key, value in sorted((artifact_paths or {}).items())),
        ),
    ]
    report = "\n".join(sections).rstrip() + "\n"
    _assert_report_has_no_train_only_names(report)
    return report


def _run_name(result: RolloutBundleResult) -> str:
    return result.bundle.config.run_id or result.bundle.config.name


def _batches(result: RolloutBundleResult) -> tuple[RolloutBatchResult, ...]:
    batches = [result.sample]
    if result.eval is not None:
        batches.append(result.eval)
    return tuple(batches)


def _records(result: RolloutBundleResult) -> tuple[RolloutRecord, ...]:
    return tuple(record for batch in _batches(result) for record in batch.records)


def _terminal_status_table(batches: Sequence[RolloutBatchResult]) -> str:
    rows: list[tuple[object, ...]] = []
    for batch in batches:
        counts = Counter(record.terminal_status.value for record in batch.records)
        for status, count in sorted(counts.items()):
            rows.append((batch.split, status, count))
    return _table(("Split", "Terminal Status", "Count"), rows)


def summarize_branch_metrics(records: Sequence[RolloutRecord]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for record in records:
        counts[_branch_label(record)] += 1
    return counts


def _branch_metrics_table(records: Sequence[RolloutRecord]) -> str:
    return _counter_table(summarize_branch_metrics(records), "Branch")


def _branch_label(record: RolloutRecord) -> str:
    phases = {phase.id: phase.status.value for phase in getattr(record, "phases", ())}
    if "grade_0" in phases:
        if any(phases.get(phase_id) in {"unknown", "timeout"} for phase_id in ("grade_0", "grade_1")):
            return "verifier_unknown_or_timeout"
        if phases.get("grade_0") == "verified" and record.terminal_status.value == "no_update":
            return "direct_success_no_update"
        if phases.get("grade_0") == "rejected" and phases.get("grade_1") == "verified":
            return "fail_then_success"
        if phases.get("grade_0") == "rejected" and phases.get("grade_1") == "rejected":
            return "fail_then_fail"
    return record.terminal_status.value


def _credit_route_table(records: Sequence[RolloutRecord]) -> str:
    counts = Counter(credit.route for record in records for credit in record.credit_events)
    return _counter_table(counts, "Route")


def _failure_table(records: Sequence[RolloutRecord]) -> str:
    rows: list[tuple[object, ...]] = []
    parser_counts = Counter()
    verifier_counts = Counter()
    for record in records:
        for phase in record.phases:
            if phase.kind.value == "policy_call" and phase.status.value in {"rejected", "error"}:
                parser_counts[(phase.id, phase.status.value)] += 1
            if phase.kind.value == "verifier" and phase.status.value in {"unknown", "timeout", "error"}:
                verifier_counts[(phase.id, phase.status.value)] += 1
    rows.extend(("parser", phase, status, count) for (phase, status), count in sorted(parser_counts.items()))
    rows.extend(("verifier", phase, status, count) for (phase, status), count in sorted(verifier_counts.items()))
    return _table(("Kind", "Phase", "Status", "Count"), rows)


def _reward_distribution_table(records: Sequence[RolloutRecord]) -> str:
    values = [credit.value for record in records for credit in record.credit_events]
    if not values:
        return _table(("Metric", "Value"), (("count", 0),))
    return _table(
        ("Metric", "Value"),
        (
            ("count", len(values)),
            ("min", _format_number(min(values))),
            ("max", _format_number(max(values))),
            ("mean", _format_number(mean(values))),
        ),
    )


def _artifact_path_table(batches: Sequence[RolloutBatchResult]) -> str:
    rows: list[tuple[object, ...]] = []
    for batch in batches:
        rows.append((batch.split, "rollouts_jsonl", batch.artifacts.rollouts_path))
        rows.append((batch.split, "events_jsonl", batch.artifacts.events_path))
    return _table(("Split", "Artifact", "Path"), rows)


def _fingerprint_table(model_fingerprints: Mapping[str, str] | None) -> str:
    if not model_fingerprints:
        return _table(("Name", "Fingerprint"), (("not_provided", "not_provided"),))
    return _table(("Name", "Fingerprint"), tuple(sorted(model_fingerprints.items())))


def _metric_rows_table(rows: Sequence[Mapping[str, object]] | None) -> str:
    return _mapping_rows_table(_public_metric_rows(rows))


def _mapping_rows_table(rows: Sequence[Mapping[str, object]] | None) -> str:
    if not rows:
        return _table(("Status",), (("not_provided",),))
    keys = tuple(sorted({str(key) for row in rows for key in row}))
    table_rows = []
    for row in rows:
        table_rows.append(tuple(_optional_value(row.get(key)) for key in keys))
    return _table(keys, table_rows)


def _public_metric_rows(rows: Sequence[Mapping[str, object]] | None) -> tuple[Mapping[str, object], ...] | None:
    if rows is None:
        return None
    public_rows: list[dict[str, object]] = []
    for row in rows:
        public_row: dict[str, object] = {}
        for key, value in row.items():
            raw_key = str(key)
            public_key = _PUBLIC_METRIC_ALIASES.get(raw_key, raw_key)
            _assert_metric_key_is_public(raw_key, public_key)
            public_row[public_key] = value
        public_rows.append(public_row)
    return tuple(public_rows)


def _assert_metric_key_is_public(raw_key: str, public_key: str) -> None:
    if raw_key in _PUBLIC_METRIC_ALIASES:
        return
    lowered = public_key.casefold()
    hits = [name for name in _TRAIN_ONLY_NAME_FRAGMENTS if name in lowered]
    if hits:
        raise RuntimeError(f"markdown run report attempted to export train-only fields: {hits}")


def _counter_table(counter: Counter[str], label: str) -> str:
    if not counter:
        return _table((label, "Count"), (("none", 0),))
    return _table((label, "Count"), tuple((key, count) for key, count in sorted(counter.items())))


def _table(headers: Sequence[object], rows: Sequence[Sequence[object]]) -> str:
    header = "| " + " | ".join(_escape_cell(value) for value in headers) + " |"
    separator = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(_escape_cell(value) for value in row) + " |" for row in rows]
    if not body:
        body = ["| " + " | ".join("none" if index == 0 else "0" for index, _ in enumerate(headers)) + " |"]
    return "\n".join([header, separator, *body])


def _escape_cell(value: object) -> str:
    text = str(_optional_value(value)).replace("\n", " ").replace("|", "\\|")
    return text


def _optional_value(value: object) -> object:
    return "not_provided" if value is None else value


def _format_number(value: float) -> str:
    return f"{value:.6g}"


def _assert_report_has_no_sensitive_values(result: RolloutBundleResult, report: str) -> None:
    sensitive_values = tuple(
        sorted({value for record in _records(result) for value in record.sensitive_values})
    )
    assert_no_sensitive_values(report, sensitive_values, surface="markdown run report")


def _assert_report_has_no_train_only_names(report: str) -> None:
    lowered = report.casefold()
    hits = [name for name in _TRAIN_ONLY_NAME_FRAGMENTS if name in lowered]
    if hits:
        raise RuntimeError(f"markdown run report attempted to export train-only fields: {hits}")
