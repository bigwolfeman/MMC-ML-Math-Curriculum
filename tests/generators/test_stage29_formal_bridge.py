from __future__ import annotations

import json
import random
from pathlib import Path

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.curriculum.stages import get_stage_config
from olympiad_data.generators import GeneratorRegistry


FORBIDDEN_TRACE_TEXT = (
    "lane=",
    "route=",
    "stage=",
    "selected=",
    "choose_strategy:",
    "reject-invalid lane",
    "recognition_signal(",
    "matched_key=",
    "strategy=",
    "recognize:",
    "cue=",
)


def _trace_text(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _artifact_reference(problem) -> dict:
    """The pinned artifact, read from cert_payload (off-trace since 2026-09-04)."""
    from olympiad_data.generators.cert_payload import decode_cert_payload

    data = decode_cert_payload(problem.cert_payload)
    assert data and data["formal_artifacts"], problem.cert_payload
    return data["formal_artifacts"][0]


def _assert_no_policy_leaks(problem) -> None:
    trace = _trace_text(problem)
    for token in FORBIDDEN_TRACE_TEXT:
        if token == "recognize:":
            continue
        assert token not in trace


def test_stage29_substages_are_registered_and_policy_certified_at_honest_c1():
    # GateFix (2026-07-20): C4 is retired (AuditD hole #3). Each 29.x has a single
    # leaf verified only by a self-attested offline artifact, so its honest,
    # independently-earned tier is C1 (policy reclassification). The artifact is
    # recorded as informational (unknown) and grants no tier. REDESIGN CANDIDATES.
    assert get_stage_config(29).name == "Lean/Z3 Bridge"
    for index in range(1, 11):
        stage = f"29.{index}"
        assert get_stage_config(stage).parent_stage == 29
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        assert names, stage
        problem = GeneratorRegistry.get(names[0]).generate()

        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)

        assert report.required_level is CertificationLevel.C1_ANSWER_ORACLE
        assert report.accepted, (stage, report.checks)
        assert report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE
        assert any(
            check.id == "formal_artifact_0" and check.status.value == "unknown"
            for check in report.checks
        )
        _assert_no_policy_leaks(problem)


def test_stage29_lean_artifact_references_use_real_lean_provenance():
    for index in (4, 5, 6, 7, 10):
        stage = f"29.{index}"
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        problem = GeneratorRegistry.get(name).generate()
        artifact_path = Path(_artifact_reference(problem)["path"])
        payload = json.loads(artifact_path.read_text(encoding="utf-8"))

        assert payload["backend"] == "lean4"
        assert payload["status"] == "verified"
        assert payload["toolchain"]["tool"] in {"lean", "lake"}
        assert payload["checker"]["tool"] in {"lean", "lake"}
        assert payload["provenance"]["checker_tool"] in {"lean", "lake"}
        assert payload["checker"]["tool"] != "lean-fixture"
        assert payload["provenance"]["checker_tool"] != "lean-fixture"
        assert payload["checker"]["exit_code"] == 0


def test_stage29_lean_artifact_theorem_names_are_real_declarations():
    for index in (4, 5, 6, 7, 10):
        stage = f"29.{index}"
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        problem = GeneratorRegistry.get(name).generate()
        artifact_path = Path(_artifact_reference(problem)["path"])
        payload = json.loads(artifact_path.read_text(encoding="utf-8"))
        source = artifact_path.parent / payload["proof_source"]["path"]
        source_text = source.read_text(encoding="utf-8")

        assert f"theorem {payload['theorem']['name']} " in source_text


def test_stage29_questions_have_obligation_variety_without_trace_noise():
    for index in range(1, 11):
        stage = f"29.{index}"
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        generator = GeneratorRegistry.get(name)
        problems = [
            generator.generate(_rng=random.Random(29000 + index * 100 + offset))
            for offset in range(80)
        ]
        questions = {problem.question_template for problem in problems}

        assert len(questions) >= 8, stage
        for problem in problems:
            _assert_no_policy_leaks(problem)
            assert any(
                step.content.startswith("recognize: proof_leaf=declared; family=")
                and "artifact_proof=offline_manifest" in step.content
                for step in problem.steps
            )
