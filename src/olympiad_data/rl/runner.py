"""Batch runner for selected RL rollout experiments."""

from __future__ import annotations

import hashlib
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from olympiad_data.core.record_format import RecordFormatConfig
from olympiad_data.rl.experiment import (
    compile_experiment_tasks,
    compile_selected_experiment,
)
from olympiad_data.rl.rollout import PolicyRuntime, RolloutExecutor, default_gates, default_parsers
from olympiad_data.rl.run_config import RLRunBundle, load_rl_run_config
from olympiad_data.rl.schema import Artifact, RolloutRecord
from olympiad_data.rl.security import assert_no_sensitive_values, stable_json_dumps, to_jsonable
from olympiad_data.rl.selection import RLExperimentSelection, load_rl_selection
from olympiad_data.rl.source import CompiledRolloutSource
from olympiad_data.rl.telemetry import JsonlTelemetrySink, TelemetryEvent, extract_events


@dataclass(frozen=True, slots=True)
class RolloutBatchArtifacts:
    rollouts_path: Path
    events_path: Path


@dataclass(frozen=True, slots=True)
class RolloutBatchResult:
    run_id: str
    selection: RLExperimentSelection
    split: str
    records: tuple[RolloutRecord, ...]
    events: tuple[TelemetryEvent, ...]
    source_summary: Mapping[str, object]
    artifacts: RolloutBatchArtifacts


@dataclass(frozen=True, slots=True)
class RolloutBundleResult:
    bundle: RLRunBundle
    sample: RolloutBatchResult
    eval: RolloutBatchResult | None


SelectionInput = RLExperimentSelection | str | Path
BundleInput = RLRunBundle | str | Path | Mapping[str, Any]


def run_rollout_bundle(
    bundle: BundleInput,
    *,
    policy_runtime: PolicyRuntime,
    search_paths: tuple[str | Path, ...] | list[str | Path] | None = None,
    selection_search_paths: tuple[str | Path, ...] | list[str | Path] | None = None,
) -> RolloutBundleResult:
    """Execute sample/eval rollout batches from a behavior-safe run bundle."""

    resolved_bundle = (
        bundle
        if isinstance(bundle, RLRunBundle)
        else load_rl_run_config(
            bundle,
            search_paths=search_paths,
            selection_search_paths=selection_search_paths,
        )
    )
    run_id = resolved_bundle.config.run_id or resolved_bundle.config.name
    sample = run_rollout_batch(
        resolved_bundle.selection,
        policy_runtime=policy_runtime,
        count=resolved_bundle.sample_count,
        output_dir=resolved_bundle.output_dir / "sample",
        split="sample",
        run_id=f"{run_id}:sample",
        timestamp_ms=resolved_bundle.config.timestamp_ms,
        record_format=resolved_bundle.config.record_format,
    )
    eval_result = None
    if resolved_bundle.eval_count > 0:
        eval_result = run_rollout_batch(
            resolved_bundle.selection,
            policy_runtime=policy_runtime,
            count=resolved_bundle.eval_count,
            output_dir=resolved_bundle.output_dir / "eval",
            split="eval",
            run_id=f"{run_id}:eval",
            timestamp_ms=resolved_bundle.config.timestamp_ms,
            record_format=resolved_bundle.config.record_format,
        )
    return RolloutBundleResult(
        bundle=resolved_bundle,
        sample=sample,
        eval=eval_result,
    )


def run_rollout_batch(
    selection: SelectionInput,
    *,
    policy_runtime: PolicyRuntime,
    count: int,
    output_dir: str | Path,
    split: str = "sample",
    run_id: str | None = None,
    timestamp_ms: int | None = None,
    search_paths: tuple[str | Path, ...] | list[str | Path] | None = None,
    record_format: RecordFormatConfig | None = None,
) -> RolloutBatchResult:
    """Compile certified source tasks, execute rollouts, and write JSONL artifacts.

    ``record_format`` binds the strict ``record_answer_v1`` parser to the
    policy's answer wrapper (``default_parsers``)."""

    if count < 1:
        raise ValueError("count must be >= 1")

    resolved_selection = _resolve_selection(selection, search_paths=search_paths)
    experiment = compile_selected_experiment(resolved_selection)
    sources = compile_experiment_tasks(resolved_selection, count=count, split=split)
    resolved_run_id = run_id or f"{resolved_selection.name}-{uuid.uuid4().hex}"
    resolved_timestamp_ms = timestamp_ms if timestamp_ms is not None else int(time.time() * 1000)

    records: list[RolloutRecord] = []
    events: list[TelemetryEvent] = []
    for source in sources:
        record = RolloutExecutor(
            experiment.graph,
            policy_runtime=policy_runtime,
            parsers=default_parsers(record_format),
            gates=default_gates(),
        ).execute(source.task)
        extracted = extract_events(record, run_id=resolved_run_id, timestamp_ms=resolved_timestamp_ms)
        records.append(record)
        events.extend(extracted)

    artifacts = RolloutBatchArtifacts(
        rollouts_path=Path(output_dir) / "rollouts.jsonl",
        events_path=Path(output_dir) / "events.jsonl",
    )
    source_summary = _source_summary(
        resolved_selection,
        split=split,
        requested_count=count,
        sources=sources,
    )
    _write_rollout_records(
        artifacts.rollouts_path,
        run_id=resolved_run_id,
        split=split,
        records=records,
        sources=sources,
        source_summary=source_summary,
    )
    _replace_jsonl(artifacts.events_path)
    JsonlTelemetrySink(artifacts.events_path).write(tuple(events))

    return RolloutBatchResult(
        run_id=resolved_run_id,
        selection=resolved_selection,
        split=split,
        records=tuple(records),
        events=tuple(events),
        source_summary=source_summary,
        artifacts=artifacts,
    )


def _resolve_selection(
    selection: SelectionInput,
    *,
    search_paths: tuple[str | Path, ...] | list[str | Path] | None,
) -> RLExperimentSelection:
    if isinstance(selection, RLExperimentSelection):
        return selection
    return load_rl_selection(selection, search_paths=search_paths)


def _source_summary(
    selection: RLExperimentSelection,
    *,
    split: str,
    requested_count: int,
    sources: Sequence[CompiledRolloutSource],
) -> dict[str, object]:
    reports = [source.certification_report for source in sources if source.certification_report is not None]
    return {
        "selection_name": selection.name,
        "source_kind": selection.source.kind,
        "split": split,
        "requested_count": requested_count,
        "compiled_count": len(sources),
        "sample_stages": list(selection.source.sample_stages),
        "eval_stages": list(selection.source.eval_stages),
        "require_certification": selection.source.require_certification,
        "certification_policy": selection.source.certification_policy,
        "required_level": selection.source.required_level,
        "use_z3": selection.source.use_z3,
        "selected_stages": sorted({source.selected_stage for source in sources}),
        "generator_names": sorted({source.generator_name for source in sources}),
        "certification": {
            "report_count": len(reports),
            "accepted_count": sum(1 for report in reports if report.accepted),
            "required_levels": sorted({report.required_level.value for report in reports}),
            "achieved_levels": sorted({report.achieved_level.value for report in reports}),
            "policies": sorted({report.policy_name for report in reports}),
        },
    }


def _write_rollout_records(
    path: Path,
    *,
    run_id: str,
    split: str,
    records: Sequence[RolloutRecord],
    sources: Sequence[CompiledRolloutSource],
    source_summary: Mapping[str, object],
) -> None:
    if len(records) != len(sources):
        raise ValueError("records and sources must have the same length")
    _replace_jsonl(path)
    with path.open("w", encoding="utf-8") as handle:
        for record, source in zip(records, sources, strict=True):
            payload = _rollout_record_json(
                record,
                source,
                run_id=run_id,
                split=split,
                source_summary=source_summary,
            )
            _assert_no_hidden_values(record, payload)
            handle.write(stable_json_dumps(payload) + "\n")


def _replace_jsonl(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()


def _rollout_record_json(
    record: RolloutRecord,
    source: CompiledRolloutSource,
    *,
    run_id: str,
    split: str,
    source_summary: Mapping[str, object],
) -> dict[str, object]:
    return {
        "run_id": run_id,
        "split": split,
        "rollout_id": record.rollout_id,
        "recipe_id": record.recipe_id,
        "rollout_graph_id": record.rollout_graph_id,
        "terminal_status": record.terminal_status.value,
        "source_provenance": _json_safe(record.source_provenance),
        "source": _compiled_source_json(source),
        "source_summary": _json_safe(source_summary),
        "phases": [_phase_json(phase) for phase in record.phases],
        "credit_events": [_credit_json(credit) for credit in record.credit_events],
        "exported_artifacts": [_artifact_manifest(artifact) for artifact in record.exported_artifacts],
        "hidden_artifact_count": record.hidden_artifact_count,
        "sensitive_value_count": len(record.sensitive_values),
    }


def _compiled_source_json(source: CompiledRolloutSource) -> dict[str, object]:
    return {
        "source_index": source.source_index,
        "selected_stage": source.selected_stage,
        "generator_name": source.generator_name,
        "task": {
            "recipe_id": source.task.recipe_id,
            "stage_id": source.task.stage_id,
            "problem_type": source.task.problem_type,
            "seed": source.task.seed,
            "problem_sha256": _sha256_text(source.task.problem),
        },
        "certification": _certification_json(source),
    }


def _certification_json(source: CompiledRolloutSource) -> dict[str, object] | None:
    report = source.certification_report
    if report is None:
        return None
    check_status_counts: dict[str, int] = {}
    checks: list[dict[str, object]] = []
    for check in report.checks:
        status = check.status.value
        check_status_counts[status] = check_status_counts.get(status, 0) + 1
        checks.append(
            {
                "id": check.id,
                "backend": check.backend,
                "kind": check.kind,
                "status": status,
                "detail_count": len(check.details),
                "elapsed_ms": check.elapsed_ms,
            }
        )
    return {
        "accepted": report.accepted,
        "policy_name": report.policy_name,
        "certifier_version": report.certifier_version,
        "problem_type": report.problem_type,
        "stage": str(report.stage),
        "required_level": report.required_level.value,
        "achieved_level": report.achieved_level.value,
        "check_status_counts": check_status_counts,
        "checks": checks,
    }


def _phase_json(phase) -> dict[str, object]:
    return {
        "id": phase.id,
        "kind": phase.kind.value,
        "policy": phase.policy,
        "status": phase.status.value,
        "input_refs": list(phase.input_refs),
        "output_refs": list(phase.output_refs),
        "token_span": _json_safe(phase.token_span),
        "gate_report_ref": phase.gate_report_ref,
        "gate_checks": [
            {
                "gate": check.gate,
                "backend": check.backend,
                "status": check.status.value,
                "message": check.message,
                "detail_count": len(check.details),
            }
            for check in phase.gate_checks
        ],
        "next_phase": phase.next_phase,
        "error": phase.error,
    }


def _credit_json(credit) -> dict[str, object]:
    return {
        "route": credit.route,
        "value": credit.value,
        "policy": credit.policy,
        "phase": credit.phase,
        "mask": credit.mask.value,
        "token_span": _json_safe(credit.token_span),
    }


def _artifact_manifest(artifact: Artifact) -> dict[str, object]:
    value_text = str(artifact.value)
    return {
        "ref": artifact.ref,
        "type": artifact.type.value,
        "visibility": artifact.visibility.value,
        "produced_by": artifact.produced_by,
        "value_type": type(artifact.value).__name__,
        "value_len": len(value_text),
        "value_sha256": _sha256_text(value_text),
    }


def _json_safe(value: Any) -> Any:
    return to_jsonable(value)


def _assert_no_hidden_values(record: RolloutRecord, payload: Mapping[str, object]) -> None:
    assert_no_sensitive_values(payload, record.sensitive_values, surface="rollout artifact")


def _sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()
