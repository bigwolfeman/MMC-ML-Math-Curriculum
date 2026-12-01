from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "audit_trace_diversity.py"
spec = importlib.util.spec_from_file_location("audit_trace_diversity", SCRIPT)
audit = importlib.util.module_from_spec(spec)
assert spec.loader is not None
sys.modules[spec.name] = audit
spec.loader.exec_module(audit)


def test_normalize_text_removes_numeric_only_variation():
    left = audit.normalize_text("Solve 999x + 1 = 1000 for x.", replace_vars=True)
    right = audit.normalize_text("Solve 123x + 7 = 130 for x.", replace_vars=True)

    assert left == "Solve #v + # = # for v."
    assert right == "Solve #v + # = # for v."


def test_edge_and_magnitude_tags_detect_boundaries():
    text = "precondition_check: n=0, k=1000, impossible graph degree fails"
    numbers = audit.extract_numbers(text)

    assert audit.infer_edge_tags(text, numbers) == [
        "boundary_number",
        "graph",
        "precondition",
        "reject",
        "zero",
    ]
    assert audit.infer_magnitude_tags(numbers) == [
        "has_zero",
        "large",
        "power10_boundary",
    ]


def test_metric_row_warns_on_repeated_skeletons():
    samples = [
        audit.SampleSummary(
            stage="20.1",
            generator="g",
            seed=i,
            problem_type="core",
            question=f"Find {i}+1",
            question_frame="Find #+#",
            answer=str(i + 1),
            trace_ops=["given", "answer"],
            trace_signature="given:#|answer:#",
            branch_signature="ops:given>answer",
            edge_tags=[],
            magnitude_tags=["small"],
            step_count=2,
        )
        for i in range(12)
    ]

    row = audit.metric_row("20.1", samples)

    assert "low_question_frames=1" in row["warnings"]
    assert "low_trace_signatures=1" in row["warnings"]
    assert "low_branch_signatures=1" in row["warnings"]
    assert "top_trace=100%" in row["warnings"]


def test_strategy_leak_detection_flags_trace_and_question_labels():
    leaks = audit.detect_strategy_leaks(
        question="Solve this with hidden_factorization.",
        trace_texts=["recognize: strategy=hidden_factorization, cue=sum_product"],
        strategy_labels=["hidden_factorization"],
    )

    assert leaks == [
        "question_strategy_label:hidden_factorization",
        "trace_recognize_strategy",
        "trace_strategy_equals",
    ]

    sample = audit.SampleSummary(
        stage="12.1",
        generator="g",
        seed=1,
        problem_type="core",
        question="Solve this with hidden_factorization.",
        question_frame="Solve this with hidden_factorization.",
        answer="1",
        trace_ops=["recognize"],
        trace_signature="recognize:strategy",
        branch_signature="ops:recognize",
        edge_tags=["precondition"],
        magnitude_tags=["small"],
        step_count=1,
        strategy_leaks=leaks,
    )
    row = audit.metric_row("12.1", [sample])

    assert "strategy_leak=3" in row["warnings"]
    assert row["strategy_leaks"]["trace_strategy_equals"] == 1


def test_trace_policy_detection_flags_control_metadata():
    leaks = audit.detect_trace_policy_leaks(
        [
            "legal_transform: theorem checked; lane=edge",
            "recognize: algebraic cue=linear_divisor; route=direct_core_transform",
            "branch: core branch; stage=12.10",
            "choose_strategy: ptolemy",
            "check_fit: reject-invalid lane: cyclic premise false",
            "given: recognition_signal(ceva_concurrency)",
            "fact: matched_key=ceva_concurrency",
        ]
    )

    assert leaks == [
        "trace_choose_strategy",
        "trace_lane_equals",
        "trace_matched_key",
        "trace_recognition_signal",
        "trace_reject_invalid_lane",
        "trace_route_equals",
        "trace_stage_equals",
    ]

    sample = audit.SampleSummary(
        stage="17.1",
        generator="g",
        seed=1,
        problem_type="core",
        question="Choose the first move.",
        question_frame="Choose the first move.",
        answer="x=0",
        trace_ops=["recognize"],
        trace_signature="recognize:cue",
        branch_signature="ops:recognize",
        edge_tags=["precondition"],
        magnitude_tags=["small"],
        step_count=1,
        trace_policy_leaks=leaks,
    )
    row = audit.metric_row("17.1", [sample])

    assert "trace_policy_leak=7" in row["warnings"]
    assert row["trace_policy_leaks"]["trace_lane_equals"] == 1


def test_bundle_config_loading_and_aggregation_writes_reports(tmp_path, monkeypatch):
    def fake_sample_stage(stage_id, samples_per_substage, base_seed):
        return [
            audit.SampleSummary(
                stage=stage_id,
                generator="fake",
                seed=base_seed + index,
                problem_type="core",
                question=f"{stage_id} question {index}",
                question_frame=f"{stage_id} question #",
                answer=str(index),
                trace_ops=["given", "answer"],
                trace_signature=f"{stage_id}:trace:{index % 2}",
                branch_signature=f"{stage_id}:branch:{index % 2}",
                edge_tags=["construct"],
                magnitude_tags=["small"],
                step_count=2,
            )
            for index in range(samples_per_substage)
        ]

    monkeypatch.setattr(audit, "sample_stage", fake_sample_stage)
    config = audit.RunConfig(
        name="bundle_test",
        description="Bundle audit test",
        stages=[
            audit.StageSpec(
                "bundle.20.sample",
                "Sample bundle",
                sample_stages=["20.1", "20.2"],
                eval_stages=["20.3"],
            ),
        ],
        default_completion=audit.CompletionCriteria(mode="steps", max_steps=10),
        default_checkpoint=audit.CheckpointStrategy(mode="on_complete"),
    )
    config_path = tmp_path / "bundle.yaml"
    out_dir = tmp_path / "audit"
    config.to_yaml(config_path)

    rc = audit.main([
        "--bundle-config",
        str(config_path),
        "--samples-per-substage",
        "3",
        "--out",
        str(out_dir),
    ])

    assert rc == 0
    payload = json.loads((out_dir / "bundle_metrics.json").read_text(encoding="utf-8"))
    bundle = payload["bundles"][0]
    assert bundle["bundle"] == "bundle.20.sample"
    assert bundle["sample_metrics"]["samples"] == 6
    assert bundle["sample_metrics"]["trace_signatures"] == 4
    assert bundle["eval_metrics"]["stage"] == "bundle.20.sample:eval"
    assert bundle["eval_metrics"]["samples"] == 3
    assert (out_dir / "BUNDLES.md").exists()
