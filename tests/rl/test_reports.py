from __future__ import annotations

import pytest

from olympiad_data.rl.reports import render_run_report, render_telemetry_report, write_run_report
from olympiad_data.rl.runner import RolloutBatchArtifacts, RolloutBatchResult, RolloutBundleResult
from olympiad_data.rl.run_config import RLRunBundle, RLRunConfig, RLRunCounts
from olympiad_data.rl.schema import (
    Artifact,
    ArtifactType,
    CreditEvent,
    CreditMask,
    GateCheck,
    GateStatus,
    PhaseExecutionRecord,
    PhaseKind,
    PhaseStatus,
    RolloutRecord,
    SourceProvenance,
    TerminalStatus,
    TokenSpan,
    Visibility,
)
from olympiad_data.rl.selection import RLExperimentSelection, SelectionRef, SourceSelection
from olympiad_data.rl.telemetry import TelemetryEvent, TelemetryEventType


SECRET_ANSWER = "SECRET_GOLD_REPORT"


def _selection() -> RLExperimentSelection:
    return RLExperimentSelection(
        schema_version=1,
        name="report_fixture",
        rollout=SelectionRef(id="direct_answer_reward_v1"),
        loss=SelectionRef(id="grpo_reflection_credit_v1"),
        telemetry=SelectionRef(id="basic_rollout_health_v1"),
        source=SourceSelection(
            kind="stage_bundle",
            sample_stages=("5.99.9",),
            eval_stages=("5.99.9",),
            generator_name="report_fixture",
            require_certification=False,
            certification_policy=None,
            use_z3=False,
        ),
    )


def _record(*, rollout_id: str, terminal_status: TerminalStatus, credit_route: str | None) -> RolloutRecord:
    span = TokenSpan(
        policy="solver",
        phase="answer",
        start=0,
        end=2,
        mask_tags=frozenset({CreditMask.PHASE_TOKENS}),
    )
    credit_events = ()
    if credit_route is not None:
        credit_events = (
            CreditEvent(
                route=credit_route,
                value=1.0,
                policy="solver",
                phase="answer",
                mask=CreditMask.PHASE_TOKENS,
                token_span=span,
            ),
        )
    return RolloutRecord(
        rollout_id=rollout_id,
        recipe_id="rl.report.fixture",
        rollout_graph_id="direct_answer_reward_v1",
        source_provenance=SourceProvenance(
            recipe_id="rl.report.fixture",
            stage_id="5.99.9",
            problem_type="report_fixture",
            seed=7,
        ),
        terminal_status=terminal_status,
        phases=(
            PhaseExecutionRecord(
                id="answer",
                kind=PhaseKind.POLICY_CALL,
                policy="solver",
                status=PhaseStatus.COMPLETED,
                input_refs=("source.problem",),
                output_refs=("answer.completion_text", "answer.tokens"),
                token_span=span,
                prompt_token_ids=(101, 202, 424242),
                completion_token_ids=(9001, 9002),
                next_phase="grade",
            ),
            PhaseExecutionRecord(
                id="grade",
                kind=PhaseKind.VERIFIER,
                policy=None,
                status=PhaseStatus.VERIFIED,
                input_refs=("answer.answer", "source.task"),
                output_refs=("grade.gate_report",),
                gate_report_ref="grade.gate_report",
                gate_checks=(
                    GateCheck(
                        gate="answer_exact",
                        backend="python",
                        status=GateStatus.VERIFIED,
                        message="checked without exporting hidden values",
                    ),
                ),
                next_phase="stop_success",
            ),
        ),
        credit_events=credit_events,
        exported_artifacts=(
            Artifact(
                ref="answer.completion_text",
                type=ArtifactType.COMPLETION_TEXT,
                visibility=Visibility.PUBLIC,
                value=f"answer: {SECRET_ANSWER}",
                produced_by="answer",
            ),
        ),
        hidden_artifact_count=2,
        sensitive_values=(SECRET_ANSWER,),
    )


def _bundle(tmp_path) -> RolloutBundleResult:
    selection = _selection()
    config = RLRunConfig(
        schema_version=1,
        name="report_fixture_run",
        run_id="report-run-001",
        selection_ref="report_fixture",
        counts=RLRunCounts(sample=2, eval=1),
        output_root=tmp_path,
        seed=123,
    )
    bundle = RLRunBundle(config=config, selection=selection, output_dir=tmp_path / "report-run-001")
    sample = RolloutBatchResult(
        run_id="report-run-001:sample",
        selection=selection,
        split="sample",
        records=(
            _record(rollout_id="sample-success", terminal_status=TerminalStatus.SUCCESS, credit_route="direct_answer_correct"),
            _record(rollout_id="sample-failed", terminal_status=TerminalStatus.FAILED, credit_route=None),
        ),
        events=(),
        source_summary={"selection_name": "report_fixture"},
        artifacts=RolloutBatchArtifacts(
            rollouts_path=bundle.output_dir / "sample" / "rollouts.jsonl",
            events_path=bundle.output_dir / "sample" / "events.jsonl",
        ),
    )
    eval_result = RolloutBatchResult(
        run_id="report-run-001:eval",
        selection=selection,
        split="eval",
        records=(
            _record(rollout_id="eval-success", terminal_status=TerminalStatus.SUCCESS, credit_route="direct_answer_correct"),
        ),
        events=(),
        source_summary={"selection_name": "report_fixture"},
        artifacts=RolloutBatchArtifacts(
            rollouts_path=bundle.output_dir / "eval" / "rollouts.jsonl",
            events_path=bundle.output_dir / "eval" / "events.jsonl",
        ),
    )
    return RolloutBundleResult(bundle=bundle, sample=sample, eval=eval_result)


def test_run_report_excludes_hidden_answers_token_ids_and_logprobs(tmp_path):
    report = render_run_report(_bundle(tmp_path), train_metrics=({"loss": 0.25, "grad_norm": 0.5},))

    assert SECRET_ANSWER not in report
    assert "424242" not in report
    assert "9001" not in report
    assert "prompt_token_ids" not in report
    assert "completion_token_ids" not in report
    assert "logprob" not in report.casefold()


def test_run_report_includes_terminal_credit_counts_and_artifact_paths(tmp_path):
    result = _bundle(tmp_path)
    path = write_run_report(result)
    report = path.read_text(encoding="utf-8")

    assert path == tmp_path / "report-run-001" / "report.md"
    assert "| sample | success | 1 |" in report
    assert "| sample | failed | 1 |" in report
    assert "| eval | success | 1 |" in report
    assert "| direct_answer_correct | 2 |" in report
    assert "sample/rollouts.jsonl" in report
    assert "sample/events.jsonl" in report
    assert "eval/rollouts.jsonl" in report
    assert "eval/events.jsonl" in report


def test_run_report_rejects_metric_keys_that_would_export_logprobs(tmp_path):
    with pytest.raises(RuntimeError, match="train-only fields"):
        render_run_report(_bundle(tmp_path), train_metrics=({"old_logprobs": "-1.2,-3.4"},))


def test_run_report_aliases_reference_logprob_kind_without_train_only_name(tmp_path):
    report = render_run_report(
        _bundle(tmp_path),
        train_metrics=({"loss": 0.25, "reference_logprob_kind": "old_policy"},),
    )

    assert "reference_source" in report
    assert "old_policy" in report
    assert "reference_logprob_kind" not in report
    assert "logprob" not in report.casefold()


def test_telemetry_report_counts_events_without_hidden_payloads(tmp_path):
    events = (
        TelemetryEvent(
            event_id="rollout-1:terminal",
            timestamp_ms=1,
            run_id="telemetry-run",
            rollout_id="rollout-1",
            recipe_id="rl.report.fixture",
            source_stage="5.99.9",
            problem_type="report_fixture",
            event_type=TelemetryEventType.ROLLOUT_TERMINAL,
            payload={"terminal_status": "success"},
        ),
        TelemetryEvent(
            event_id="rollout-1:credit:0:direct_answer_correct",
            timestamp_ms=1,
            run_id="telemetry-run",
            rollout_id="rollout-1",
            recipe_id="rl.report.fixture",
            source_stage="5.99.9",
            problem_type="report_fixture",
            event_type=TelemetryEventType.CREDIT_EVENT,
            payload={"route": "direct_answer_correct", "value": 1.0},
        ),
    )

    report = render_telemetry_report(
        run_id="telemetry-run",
        events=events,
        artifact_paths={"events_jsonl": tmp_path / "events.jsonl"},
    )

    assert "| success | 1 |" in report
    assert "| direct_answer_correct | 1 |" in report
    assert "events.jsonl" in report
