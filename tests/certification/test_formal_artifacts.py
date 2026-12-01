from __future__ import annotations

import hashlib
import importlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.certification.artifact_builder import (
    build_lean_artifact,
    build_lean_reference_artifact,
    build_z3_artifact,
    main as artifact_builder_main,
    verify_artifact_file,
)
from olympiad_data.certification.formal_artifacts import (
    lean_tool_status,
    problem_fingerprint,
)
from olympiad_data.generators import GeneratorRegistry
from olympiad_data.generators.base import Domain, Problem, ReasoningStep


def _problem(*, steps: tuple[str, ...], answer: str = "proved") -> Problem:
    return Problem(
        question_template="fixture",
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=answer,
        stage="formal-fixture",
        domain=Domain.ALGEBRA,
        problem_type="lean_formal_artifact_fixture",
        difficulty=1.0,
    )


def _base_steps() -> tuple[str, ...]:
    return (
        "given: n is a natural number",
        "goal: prove n + 0 = n",
        "signals: theorem can be kernel checked",
        "recognize: strategy=proof_assembly, cue=formal_artifact",
        "claim: L_add_zero addition by zero theorem",
        "assemble: target <- {L_add_zero}",
        "check: deps={L_add_zero}; branches_exhaustive=single",
        "answer: proved",
    )


def _generated_artifact_path(problem) -> Path:
    """The artifact a generated 28.x/29.x problem pins, from cert_payload.

    Since 2026-09-04 the path and sha256 ride on ``cert_payload["formal_artifacts"]``
    rather than the trace line (which now carries only backend and status).
    """
    from olympiad_data.generators.cert_payload import decode_cert_payload

    data = decode_cert_payload(problem.cert_payload)
    assert data and data.get("formal_artifacts"), problem.cert_payload
    return Path(data["formal_artifacts"][0]["path"])


def _sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_json(path, payload: dict) -> str:
    path.write_text(
        json.dumps(payload, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    return _sha256(path)


def _artifact_payload(
    *,
    problem: Problem,
    proof_path,
    proof_sha: str,
    status: str,
    checker: dict | None = None,
    provenance: dict | None = None,
) -> dict:
    payload = {
        "schema_version": 1,
        "artifact_id": "lean-add-zero-fixture",
        "backend": "lean4",
        "status": status,
        "problem_fingerprint": problem_fingerprint(problem),
        "formal_statement": "theorem add_zero_fixture (n : Nat) : n + 0 = n",
        "proof_source": {
            "path": str(proof_path),
            "sha256": proof_sha,
        },
        "checker": checker
        or {
            "tool": "lean",
            "tool_version": "",
            "command": "",
            "exit_code": None,
        },
    }
    if provenance is not None:
        payload["provenance"] = provenance
    return payload


def _verified_checker(*, version: str = "Lean 4 fixture", command: str = "lean Proof.lean") -> dict:
    return {
        "tool": "lean",
        "tool_version": version,
        "command": command,
        "exit_code": 0,
    }


def _verified_provenance(problem: Problem, proof_sha: str) -> dict:
    return {
        "checked": True,
        "backend": "lean4",
        "checker_tool": "lean",
        "exit_code": 0,
        "problem_fingerprint": problem_fingerprint(problem),
        "proof_source_sha256": proof_sha,
        "checked_at": "2026-07-03T00:00:00Z",
    }


def _with_artifact(base: Problem, artifact_path, artifact_sha: str) -> Problem:
    steps = tuple(step.content for step in base.steps) + (
        f"formal_artifact: path={artifact_path}; sha256={artifact_sha}; backend=lean4",
    )
    return _problem(steps=steps, answer=base.answer)


def _with_artifact_backend(
    base: Problem,
    artifact_path,
    artifact_sha: str,
    *,
    backend: str,
) -> Problem:
    steps = tuple(step.content for step in base.steps) + (
        f"formal_artifact: path={artifact_path}; sha256={artifact_sha}; backend={backend}",
    )
    return Problem(
        question_template=base.question_template,
        steps=tuple(ReasoningStep(content=step) for step in steps),
        answer=base.answer,
        stage=base.stage,
        domain=base.domain,
        problem_type=base.problem_type,
        difficulty=base.difficulty,
        numeric_answer=base.numeric_answer,
        symbolic_answer=base.symbolic_answer,
    )


def test_unchecked_lean_artifact_does_not_certify_c4(tmp_path):
    proof = tmp_path / "Proof.lean"
    proof.write_text("theorem add_zero_fixture (n : Nat) : n + 0 = n := Nat.add_zero n\n")
    base = _problem(steps=_base_steps())
    artifact = tmp_path / "artifact.json"
    artifact_sha = _write_json(
        artifact,
        _artifact_payload(
            problem=base,
            proof_path=proof,
            proof_sha=_sha256(proof),
            status="unchecked",
        ),
    )
    problem = _with_artifact(base, artifact, artifact_sha)

    report = build_certification_report(problem, required_level="C4")

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID
    check = next(check for check in report.checks if check.id == "formal_artifact_0")
    assert check.status.value == "unknown"
    assert "C4 not certified" in check.message


def test_bad_formal_artifact_hash_refutes_report(tmp_path):
    proof = tmp_path / "Proof.lean"
    proof.write_text("theorem add_zero_fixture (n : Nat) : n + 0 = n := Nat.add_zero n\n")
    base = _problem(steps=_base_steps())
    artifact = tmp_path / "artifact.json"
    _write_json(
        artifact,
        _artifact_payload(
            problem=base,
            proof_path=proof,
            proof_sha=_sha256(proof),
            status="unchecked",
        ),
    )
    problem = _with_artifact(base, artifact, "0" * 64)

    report = build_certification_report(problem, required_level="C4")

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID
    check = next(check for check in report.checks if check.id == "formal_artifact_0")
    assert check.status.value == "refuted"
    assert check.kind == "formal_artifact_hash"


def test_unavailable_lean_artifact_status_does_not_certify_c4(tmp_path):
    proof = tmp_path / "Proof.lean"
    proof.write_text("-- proof source not checked because Lean is unavailable in fixture\n")
    base = _problem(steps=_base_steps())
    artifact = tmp_path / "artifact.json"
    artifact_sha = _write_json(
        artifact,
        _artifact_payload(
            problem=base,
            proof_path=proof,
            proof_sha=_sha256(proof),
            status="unavailable",
        ),
    )
    problem = _with_artifact(base, artifact, artifact_sha)

    report = build_certification_report(problem, required_level="C4")

    assert not report.accepted
    check = next(check for check in report.checks if check.id == "formal_artifact_0")
    assert check.status.value == "unavailable"
    assert "C4 not certified" in check.message


def test_mixed_formal_artifact_statuses_do_not_certify_c4(tmp_path):
    proof_verified = tmp_path / "Verified.lean"
    proof_verified.write_text("theorem add_zero_fixture (n : Nat) : n + 0 = n := Nat.add_zero n\n")
    proof_unchecked = tmp_path / "Unchecked.lean"
    proof_unchecked.write_text("-- unchecked companion artifact\n")
    base = _problem(steps=_base_steps())

    verified_artifact = tmp_path / "verified.json"
    proof_verified_sha = _sha256(proof_verified)
    verified_sha = _write_json(
        verified_artifact,
        _artifact_payload(
            problem=base,
            proof_path=proof_verified,
            proof_sha=proof_verified_sha,
            status="verified",
            checker=_verified_checker(command="lean Verified.lean"),
            provenance=_verified_provenance(base, proof_verified_sha),
        ),
    )
    unchecked_artifact = tmp_path / "unchecked.json"
    unchecked_sha = _write_json(
        unchecked_artifact,
        _artifact_payload(
            problem=base,
            proof_path=proof_unchecked,
            proof_sha=_sha256(proof_unchecked),
            status="unchecked",
        ),
    )
    steps = tuple(step.content for step in base.steps) + (
        f"formal_artifact: path={verified_artifact}; sha256={verified_sha}; backend=lean4",
        f"formal_artifact: path={unchecked_artifact}; sha256={unchecked_sha}; backend=lean4",
    )
    problem = _problem(steps=steps, answer=base.answer)

    report = build_certification_report(problem, required_level="C4")

    assert not report.accepted
    assert report.achieved_level is CertificationLevel.C0_SHAPE_VALID
    statuses = {
        check.id: check.status.value
        for check in report.checks
        if check.id.startswith("formal_artifact_")
    }
    # GateFix (2026-07-20): C4 retired. A self-attested "verified" artifact no
    # longer reports VERIFIED -- it is recorded as informational (unknown) and
    # grants no tier, exactly like the unchecked companion.
    assert statuses == {"formal_artifact_0": "unknown", "formal_artifact_1": "unknown"}


def test_verified_artifact_without_checked_provenance_is_refuted(tmp_path):
    proof = tmp_path / "Proof.lean"
    proof.write_text("theorem add_zero_fixture (n : Nat) : n + 0 = n := Nat.add_zero n\n")
    base = _problem(steps=_base_steps())
    artifact = tmp_path / "artifact.json"
    artifact_sha = _write_json(
        artifact,
        _artifact_payload(
            problem=base,
            proof_path=proof,
            proof_sha=_sha256(proof),
            status="verified",
            checker=_verified_checker(),
        ),
    )
    problem = _with_artifact(base, artifact, artifact_sha)

    report = build_certification_report(problem, required_level="C4")

    assert not report.accepted
    check = next(check for check in report.checks if check.id == "formal_artifact_0")
    assert check.status.value == "refuted"
    assert any("provenance object" in detail for detail in check.details)


def test_lean_tool_status_reports_unavailable_when_path_and_home_have_no_lean(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setenv("PATH", "")
    monkeypatch.setenv("HOME", str(tmp_path))

    status = lean_tool_status()

    assert status.status.value == "unavailable"
    assert "lean" in status.message
    assert "lake" in status.message


def _lean_executable() -> str | None:
    found = shutil.which("lean")
    if found is not None:
        return found
    elan_lean = Path.home() / ".elan" / "bin" / "lean"
    if elan_lean.exists():
        return str(elan_lean)
    return None


def _elan_lean_executable() -> str | None:
    lean = Path.home() / ".elan" / "bin" / "lean"
    if lean.exists():
        return str(lean)
    return None


@pytest.mark.skipif(_lean_executable() is None, reason="Lean is not installed")
def test_real_checked_lean_artifact_still_grants_no_c4_after_retirement(tmp_path):
    # GateFix (2026-07-20): C4 is retired entirely (maintainer ruling). The OFFLINE
    # validator cannot distinguish a genuinely kernel-checked artifact from a
    # self-authored ``1=2 by sorry`` one -- both are just JSON asserting
    # verified. So even a real lean-checked artifact grants no tier here. (The
    # only trustworthy path would re-run the kernel at certification time, which
    # this offline validator does not do.)
    proof = tmp_path / "Proof.lean"
    proof.write_text("theorem add_zero_fixture (n : Nat) : n + 0 = n := Nat.add_zero n\n")
    lean = _lean_executable()
    assert lean is not None
    proc = subprocess.run(
        [lean, str(proof)],
        check=False,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert proc.returncode == 0, proc.stderr

    version = subprocess.run(
        [lean, "--version"],
        check=True,
        capture_output=True,
        text=True,
        timeout=10,
    ).stdout.strip()
    base = _problem(steps=_base_steps())
    artifact = tmp_path / "artifact.json"
    proof_sha = _sha256(proof)
    artifact_sha = _write_json(
        artifact,
        _artifact_payload(
            problem=base,
            proof_path=proof,
            proof_sha=proof_sha,
            status="verified",
            checker=_verified_checker(version=version, command=f"{lean} {proof}"),
            provenance=_verified_provenance(base, proof_sha),
        ),
    )
    problem = _with_artifact(base, artifact, artifact_sha)

    report = build_certification_report(problem, required_level="C4")

    assert not report.accepted
    assert report.achieved_level is not CertificationLevel.C4_KERNEL_CHECKED
    check = next(c for c in report.checks if c.id == "formal_artifact_0")
    assert check.status.value == "unknown"
    assert "grants no certification tier" in check.message


@pytest.mark.skipif(_elan_lean_executable() is None, reason="Elan Lean is not installed")
def test_v2_lean_artifact_builder_uses_elan_fallback_grants_no_c4(monkeypatch, tmp_path):
    monkeypatch.setenv("PATH", "")
    proof = tmp_path / "Proof.lean"
    proof.write_text("theorem add_zero_fixture (n : Nat) : n + 0 = n := Nat.add_zero n\n")
    base = _problem(steps=_base_steps())
    artifact = tmp_path / "artifact.json"

    payload = build_lean_artifact(
        source_path=proof,
        output_path=artifact,
        artifact_id="lean-v2-real-builder-fixture",
        stage="formal-fixture",
        substage="lean-real",
        problem_type=base.problem_type,
        generator_id="test-lean-builder",
        problem_fingerprint=problem_fingerprint(base),
        statement="theorem add_zero_fixture (n : Nat) : n + 0 = n",
        theorem_name="add_zero_fixture",
        checked_at="2026-07-03T00:00:00Z",
    )

    assert payload["schema_version"] == 2
    assert payload["status"] == "verified"
    assert payload["toolchain"]["tool"] == "lean"
    assert payload["toolchain"]["version"].startswith("Lean ")
    assert payload["checker"]["tool"] == "lean"
    # The elan fallback ran the checker (PATH is empty), but provenance records the
    # tool by name and no machine path: the executable path is local detail.
    assert _elan_lean_executable()
    assert payload["checker"]["command"][0] == "lean"
    recorded = [*payload["checker"]["command"], *(a for v in payload["backend_result"]["version_checks"] for a in v["command"])]
    assert not any(Path(a).is_absolute() for a in recorded)
    assert payload["checker"]["exit_code"] == 0
    assert payload["checker"]["output"]["stdout_sha256"] == hashlib.sha256(b"").hexdigest()
    assert len(payload["checker"]["output"]["stderr_sha256"]) == 64
    assert len(payload["checker"]["output"]["log_sha256"]) == 64
    artifact_sha = _sha256(artifact)
    problem = _with_artifact(base, artifact, artifact_sha)

    report = build_certification_report(problem, required_level="C4")

    # GateFix (2026-07-20): the builder still produces a valid v2 artifact, but
    # C4 is retired -- the offline artifact grants no tier.
    assert not report.accepted
    assert report.achieved_level is not CertificationLevel.C4_KERNEL_CHECKED
    check = next(c for c in report.checks if c.id == "formal_artifact_0")
    assert check.status.value == "unknown"


@pytest.mark.skipif(_lean_executable() is None, reason="Lean is not installed")
def test_v2_lean_artifact_builder_fails_closed_on_nonzero_lean_exit(tmp_path):
    proof = tmp_path / "Bad.lean"
    proof.write_text("theorem false_fixture : False := by\n  exact True.intro\n")
    base = _problem(steps=_base_steps())
    artifact = tmp_path / "artifact.json"

    exit_code = artifact_builder_main(
        [
            "build-lean",
            "--source",
            str(proof),
            "--output",
            str(artifact),
            "--artifact-id",
            "lean-v2-real-builder-failure",
            "--stage",
            "formal-fixture",
            "--substage",
            "lean-real",
            "--problem-type",
            base.problem_type,
            "--generator-id",
            "test-lean-builder",
            "--problem-fingerprint",
            problem_fingerprint(base),
            "--statement",
            "theorem false_fixture : False",
            "--theorem-name",
            "false_fixture",
        ]
    )
    payload = json.loads(artifact.read_text(encoding="utf-8"))
    artifact_sha = _sha256(artifact)
    problem = _with_artifact(base, artifact, artifact_sha)

    assert exit_code == 1
    assert payload["schema_version"] == 2
    assert payload["status"] == "error"
    assert payload["checker"]["tool"] == "lean"
    assert payload["checker"]["exit_code"] != 0
    assert len(payload["checker"]["output"]["stderr_sha256"]) == 64
    ok, errors = verify_artifact_file(artifact, problem_fingerprint=problem_fingerprint(base), backend="lean4")
    assert not ok
    assert errors == ("artifact status is error; not verified",)

    report = build_certification_report(problem, required_level="C4")

    assert not report.accepted
    check = next(check for check in report.checks if check.id == "formal_artifact_0")
    assert check.status.value == "error"


def test_stage24_generated_formal_artifacts_grant_no_c4():
    # GateFix (2026-07-20): C4 retired. 28.14/28.15 self-attested artifacts grant
    # no tier; their honest independently-earned tier is C1 (policy). The
    # artifact is recorded as informational (unknown), never verified.
    for stage in ("28.14", "28.15"):
        name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
        # seed=0 pins the verified branch (DecideFix made the target true/false);
        # this test asserts the self-attested *verified* artifact -> unknown -> C1.
        problem = GeneratorRegistry.get(name).generate(problem_type="core", seed=0)

        report = build_certification_report(problem, policy="olympiad_certified")

        assert report.accepted, (stage, report.checks)
        assert report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE
        artifact_checks = [check for check in report.checks if check.id.startswith("formal_artifact_")]
        assert len(artifact_checks) == 1
        assert artifact_checks[0].status.value == "unknown"


def test_stage24_14_generated_formal_artifact_bad_hash_is_refuted():
    """A tampered sha256 in the payload reference is refuted.

    The reference (path + sha256) rides on ``cert_payload`` since 2026-09-04;
    the trace line carries only backend and status, so the tamper target is
    the payload, not the steps.
    """
    from olympiad_data.generators.cert_payload import decode_cert_payload, encode_cert_payload

    name = GeneratorRegistry.for_stage("28.14", instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate(problem_type="core", seed=0)
    payload = decode_cert_payload(problem.cert_payload)
    assert payload["formal_artifacts"][0]["sha256"]
    payload["formal_artifacts"][0]["sha256"] = "0" * 64
    bad_problem = Problem(
        question_template=problem.question_template,
        steps=problem.steps,
        answer=problem.answer,
        stage=problem.stage,
        domain=problem.domain,
        problem_type=problem.problem_type,
        difficulty=problem.difficulty,
        numeric_answer=problem.numeric_answer,
        symbolic_answer=problem.symbolic_answer,
        cert_payload=encode_cert_payload(payload),
    )

    report = build_certification_report(bad_problem, required_level="C4")

    assert not report.accepted
    check = next(check for check in report.checks if check.id == "formal_artifact_0")
    assert check.status.value == "refuted"
    assert check.kind == "formal_artifact_hash"


def test_v2_z3_artifact_builder_grants_no_c4_without_training_time_z3(monkeypatch, tmp_path):
    source = tmp_path / "obligation.json"
    source.write_text(
        json.dumps(
            {
                "kind": "crt_compatibility",
                "expected_status": "verified",
                "payload": {"congruences": [[1, 6], [7, 10]]},
            },
            sort_keys=True,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    base = Problem(
        question_template="fixture",
        steps=(
            ReasoningStep("given: backend=z3; source=fixture"),
            ReasoningStep("goal: consume offline artifact"),
            ReasoningStep("recognize: strategy=proof_assembly, cue=z3_artifact"),
            ReasoningStep("claim: P0 CRT compatibility"),
            ReasoningStep("lemma: L0 theorem=crt_compatibility backend=z3"),
            ReasoningStep("depends_on: L0 <- {P0}"),
            ReasoningStep("assemble: target <- {L0}"),
            ReasoningStep("check: deps={L0}; branches_exhaustive=single"),
            ReasoningStep("answer: kernel checked"),
        ),
        answer="kernel checked",
        stage="29.1",
        domain=Domain.COMPETITION,
        problem_type="z3_v2_builder_fixture",
        difficulty=1.0,
    )
    artifact = tmp_path / "artifact.json"
    build_z3_artifact(
        source_path=source,
        output_path=artifact,
        artifact_id="z3-builder-fixture",
        stage="29",
        substage="29.1",
        problem_type=base.problem_type,
        generator_id="test-builder",
        problem_fingerprint=problem_fingerprint(base),
        statement="CRT fixture is satisfiable",
        theorem_name="crt_compatibility",
        checked_at="2026-07-03T00:00:00Z",
    )
    artifact_sha = _sha256(artifact)
    problem = _with_artifact_backend(base, artifact, artifact_sha, backend="z3")

    real_import_module = importlib.import_module

    def import_without_z3(name, package=None):
        if name == "z3":
            raise ImportError("blocked training-time z3 import")
        return real_import_module(name, package)

    monkeypatch.setattr(importlib, "import_module", import_without_z3)
    report = build_certification_report(problem, required_level="C4", use_z3=False)

    # GateFix (2026-07-20): the offline z3 artifact builder still emits a valid,
    # hash-consistent artifact without importing z3 -- but C4 is retired, so it
    # grants no tier. The artifact is recorded as informational (unknown).
    assert not report.accepted
    assert report.achieved_level is not CertificationLevel.C4_KERNEL_CHECKED
    check = next(c for c in report.checks if c.id == "formal_artifact_0")
    assert check.status.value == "unknown"


def test_v2_artifact_verify_command_rejects_bad_problem_fingerprint():
    name = GeneratorRegistry.for_stage("29.1", instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate()
    artifact_path = _generated_artifact_path(problem)

    ok, errors = verify_artifact_file(
        artifact_path,
        problem_fingerprint="0" * 64,
        backend="z3",
    )

    assert not ok
    assert any("problem_fingerprint" in error for error in errors)


def test_stage29_generated_artifacts_grant_no_c4_without_live_z3(monkeypatch):
    # GateFix (2026-07-20): C4 retired (AuditD hole #3). Every 29.x has a single
    # leaf verified only by a self-attested offline artifact, so its honest tier
    # is C1 (policy reclassification). The artifact is recorded as informational
    # (unknown) and grants no tier. REDESIGN CANDIDATES for a real proof tier.
    real_import_module = importlib.import_module

    def import_without_z3(name, package=None):
        if name == "z3":
            raise ImportError("blocked training-time z3 import")
        return real_import_module(name, package)

    monkeypatch.setattr(importlib, "import_module", import_without_z3)

    for index in range(1, 11):
        stage = f"29.{index}"
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        assert names, stage
        problem = GeneratorRegistry.get(names[0]).generate()

        report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)

        assert report.accepted, (stage, report.checks)
        assert report.achieved_level is CertificationLevel.C1_ANSWER_ORACLE
        artifact_checks = [check for check in report.checks if check.id.startswith("formal_artifact_")]
        assert len(artifact_checks) == 1
        assert artifact_checks[0].status.value == "unknown"
        artifact_path = _generated_artifact_path(problem)
        artifact_payload = json.loads(artifact_path.read_text(encoding="utf-8"))
        if artifact_payload["backend"] == "lean4":
            assert artifact_payload["toolchain"]["tool"] in {"lean", "lake"}
            assert artifact_payload["checker"]["tool"] in {"lean", "lake"}
            assert artifact_payload["provenance"]["checker_tool"] in {"lean", "lake"}
            assert artifact_payload["checker"]["tool"] != "lean-fixture"
            assert artifact_payload["checker"]["exit_code"] == 0
            assert artifact_payload["toolchain"]["version"].startswith("Lean ")


def test_stage29_manifest_has_no_verified_lean_fixture_artifacts():
    manifest = Path("src/olympiad_data/certification/fixtures/formal_bridge/manifest.json")
    data = json.loads(manifest.read_text(encoding="utf-8"))

    for entry in data["artifacts"]:
        if entry["backend"] != "lean4":
            continue
        artifact = Path(entry["path"])
        payload = json.loads(artifact.read_text(encoding="utf-8"))
        assert payload["status"] == "verified"
        assert payload["checker"]["tool"] in {"lean", "lake"}
        assert payload["toolchain"]["tool"] in {"lean", "lake"}
        assert payload["provenance"]["checker_tool"] in {"lean", "lake"}


def test_verified_lean_fixture_artifact_is_refuted_even_with_matching_hash(tmp_path):
    name = GeneratorRegistry.for_stage("29.4", instantiate=False)[0]
    base_problem = GeneratorRegistry.get(name).generate()
    original_artifact = _generated_artifact_path(base_problem)
    data = json.loads(original_artifact.read_text(encoding="utf-8"))
    proof_source = original_artifact.parent / data["proof_source"]["path"]
    proof_copy = tmp_path / proof_source.name
    shutil.copy2(proof_source, proof_copy)
    data["proof_source"]["path"] = proof_copy.name
    data["proof_source"]["sha256"] = _sha256(proof_copy)
    data["toolchain"]["tool"] = "lean-fixture"
    data["toolchain"]["version"] = "fixture-backed Lean reference"
    data["checker"]["tool"] = "lean-fixture"
    data["provenance"]["checker_tool"] = "lean-fixture"
    data["provenance"]["toolchain_version"] = "fixture-backed Lean reference"
    data["provenance"]["proof_source_sha256"] = _sha256(proof_copy)
    bad_artifact = tmp_path / "fixture-backed.json"
    bad_sha = _write_json(bad_artifact, data)
    steps = tuple(
        ReasoningStep(
            content=(
                f"formal_artifact: path={bad_artifact}; sha256={bad_sha}; backend=lean4; status=verified"
                if step.content.startswith("formal_artifact:")
                else step.content
            ),
            operation=step.operation,
            justification=step.justification,
        )
        for step in base_problem.steps
    )
    bad_problem = Problem(
        question_template=base_problem.question_template,
        steps=steps,
        answer=base_problem.answer,
        stage=base_problem.stage,
        domain=base_problem.domain,
        problem_type=base_problem.problem_type,
        difficulty=base_problem.difficulty,
        numeric_answer=base_problem.numeric_answer,
        symbolic_answer=base_problem.symbolic_answer,
    )

    report = build_certification_report(bad_problem, required_level="C4", use_z3=False)

    assert not report.accepted
    check = next(check for check in report.checks if check.id == "formal_artifact_0")
    assert check.status.value == "refuted"
    assert any("lean4 artifact checker.tool is invalid" in detail for detail in check.details)


def test_lean_reference_builder_refuses_verified_fixture_status(tmp_path):
    proof = tmp_path / "Proof.lean"
    proof.write_text("theorem add_zero_fixture (n : Nat) : n + 0 = n := Nat.add_zero n\n")
    base = _problem(steps=_base_steps())

    with pytest.raises(ValueError, match="verified Lean artifacts"):
        build_lean_reference_artifact(
            source_path=proof,
            output_path=tmp_path / "artifact.json",
            artifact_id="bad-verified-reference",
            stage="formal-fixture",
            substage="lean-reference",
            problem_type=base.problem_type,
            generator_id="test-lean-reference",
            problem_fingerprint=problem_fingerprint(base),
            statement="theorem add_zero_fixture (n : Nat) : n + 0 = n",
            theorem_name="add_zero_fixture",
            status="verified",
            module="Proof",
            imports=("Init",),
        )


@pytest.mark.parametrize(
    ("mutation", "expected_detail"),
    (
        ("proof_source", "proof source hash mismatch"),
        ("toolchain", "toolchain.version"),
        ("dependency", "dependency hash mismatch"),
        ("provenance", "provenance.checked"),
    ),
)
def test_v2_verified_artifacts_fail_closed_for_tampered_integrity_fields(
    tmp_path,
    mutation,
    expected_detail,
):
    name = GeneratorRegistry.for_stage("29.1", instantiate=False)[0]
    base_problem = GeneratorRegistry.get(name).generate()
    original_artifact = _generated_artifact_path(base_problem)
    data = json.loads(original_artifact.read_text(encoding="utf-8"))
    source_name = data["proof_source"]["path"]
    shutil.copy2(original_artifact.parent / source_name, tmp_path / source_name)
    artifact = tmp_path / "artifact.json"

    if mutation == "proof_source":
        data["proof_source"]["sha256"] = "0" * 64
        data["provenance"]["proof_source_sha256"] = "0" * 64
    elif mutation == "toolchain":
        data["toolchain"]["version"] = ""
        data["provenance"]["toolchain_version"] = ""
    elif mutation == "dependency":
        dependency = tmp_path / "dependency.txt"
        dependency.write_text("original dependency\n", encoding="utf-8")
        data["dependencies"] = [{"path": dependency.name, "sha256": _sha256(dependency)}]
        data["provenance"]["dependency_sha256"] = [_sha256(dependency)]
        dependency.write_text("tampered dependency\n", encoding="utf-8")
    elif mutation == "provenance":
        data["provenance"]["checked"] = False
    else:
        raise AssertionError(mutation)

    artifact_sha = _write_json(artifact, data)
    steps = tuple(
        ReasoningStep(
            content=(
                f"formal_artifact: path={artifact}; sha256={artifact_sha}; backend=z3"
                if step.content.startswith("formal_artifact:")
                else step.content
            ),
            operation=step.operation,
            justification=step.justification,
        )
        for step in base_problem.steps
    )
    bad_problem = Problem(
        question_template=base_problem.question_template,
        steps=steps,
        answer=base_problem.answer,
        stage=base_problem.stage,
        domain=base_problem.domain,
        problem_type=base_problem.problem_type,
        difficulty=base_problem.difficulty,
        numeric_answer=base_problem.numeric_answer,
        symbolic_answer=base_problem.symbolic_answer,
    )

    report = build_certification_report(bad_problem, required_level="C4", use_z3=False)

    assert not report.accepted
    check = next(check for check in report.checks if check.id == "formal_artifact_0")
    assert check.status.value == "refuted"
    assert any(expected_detail in detail for detail in check.details)
