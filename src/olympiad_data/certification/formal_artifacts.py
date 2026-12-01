"""Fail-closed formal proof artifact validation.

The artifact path is intentionally offline: generation/training can consume a
previously checked Lean artifact without invoking Lean. A C4 promotion still
requires an artifact that says it was kernel checked and whose pinned hashes
match the current problem and proof source.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from olympiad_data.certification.artifact_schema import (
    SUPPORTED_BACKENDS,
    SHA256_RE,
    sha256_file,
    validate_artifact_payload,
)
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
)
from olympiad_data.certification.report import CertificationCheck
from olympiad_data.generators.base import Problem
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.traces.tools import VerificationStatus


ARTIFACT_REFERENCE_PREFIX = "formal_artifact:"
_SHA256_RE = SHA256_RE


@dataclass(frozen=True, slots=True)
class LeanToolStatus:
    """Local Lean/Lake availability for artifact generation diagnostics."""

    status: VerificationStatus
    lean_version: str | None = None
    lake_version: str | None = None
    message: str = ""


@dataclass(frozen=True, slots=True)
class _ArtifactReference:
    path: Path
    sha256: str
    backend: str | None = None


def validate_formal_artifacts(problem: Problem) -> OracleCertification:
    """Validate formal proof artifacts referenced by a problem trace.

    C4 is RETIRED (maintainer ruling, 2026-07-20; AuditD hole #3). The offline
    validator only proves internal self-consistency of a self-authored JSON: it
    trusts a payload that asserts ``status=verified``/``exit_code=0`` without
    ever invoking a kernel, so a fake ``1=2 by sorry`` proof plus a self-authored
    manifest self-certified C4. Self-attestation is not verification, so the
    ``formal_artifact:`` path grants NO certification tier. It still performs
    integrity checks and refutes malformed/tampered/hash-mismatched references
    (fail-closed defence), but a well-formed self-attested artifact is recorded
    as informational only and never promotes a tier the trace did not
    independently earn from its real leaves.
    """

    lines = tuple(step.content.strip() for step in problem.steps)
    # References live on `cert_payload` first (2026-09-04: the repository path
    # and the 64-hex sha256 used to sit on the trace, which is pipeline
    # metadata in the supervised target); a trace line with `path=`/`sha256=`
    # is still accepted, for fixtures and older records.
    reference_lines = tuple(_payload_reference_lines(problem)) + tuple(
        line for line in lines
        if line.startswith(ARTIFACT_REFERENCE_PREFIX) and "path=" in line
    )
    if not reference_lines:
        return OracleCertification()

    checks: list[CertificationCheck] = []
    fingerprint = problem_fingerprint(problem)
    for index, line in enumerate(reference_lines):
        reference = _parse_reference(line)
        check_id = f"formal_artifact_{index}"
        if isinstance(reference, CertificationCheck):
            checks.append(reference)
            continue
        check = _validate_reference(
            check_id=check_id,
            reference=reference,
            expected_problem_fingerprint=fingerprint,
        )
        checks.append(check)

    # C4 is retired: never grant a tier from a self-attested artifact.
    return OracleCertification(checks=tuple(checks), achieved_level=None)


def _payload_reference_lines(problem: Problem) -> list[str]:
    """``formal_artifacts`` entries of ``cert_payload`` as reference lines."""
    data = decode_cert_payload(getattr(problem, "cert_payload", None))
    entries = data.get("formal_artifacts") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        return []
    out = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        parts = [f"{key}={entry[key]}" for key in ("path", "sha256", "backend") if entry.get(key)]
        out.append(f"{ARTIFACT_REFERENCE_PREFIX} " + "; ".join(parts))
    return out


def problem_fingerprint(problem: Problem) -> str:
    """Hash the problem surface covered by a formal artifact.

    ``formal_artifact:`` reference lines are excluded to avoid circular hashes:
    the trace pins the artifact hash, and the artifact pins this problem hash.
    """

    payload = {
        "stage": str(problem.stage),
        "domain": str(problem.domain.value if hasattr(problem.domain, "value") else problem.domain),
        "problem_type": problem.problem_type,
        "answer": problem.answer,
        "steps": tuple(
            _canonical_fingerprint_step(step.content.strip())
            for step in problem.steps
            if not step.content.strip().startswith(ARTIFACT_REFERENCE_PREFIX)
        ),
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def _canonical_fingerprint_step(line: str) -> str:
    if line.startswith("recognize:"):
        line = line.replace("key=", "strategy=", 1)
    return re.sub(r"\blane=[A-Za-z0-9_+-]+", "lane=<lane>", line)


def lean_tool_status(timeout_s: float = 5.0) -> LeanToolStatus:
    """Check local Lean/Lake availability without treating absence as success."""

    lean = _which_tool("lean")
    lake = _which_tool("lake")
    if lean is None or lake is None:
        missing = []
        if lean is None:
            missing.append("lean")
        if lake is None:
            missing.append("lake")
        return LeanToolStatus(
            status=VerificationStatus.UNAVAILABLE,
            message=f"missing tool(s): {', '.join(missing)}",
        )

    try:
        lean_version = _tool_version((lean, "--version"), timeout_s=timeout_s)
        lake_version = _tool_version((lake, "--version"), timeout_s=timeout_s)
    except (subprocess.SubprocessError, OSError) as exc:
        return LeanToolStatus(
            status=VerificationStatus.ERROR,
            message=f"tool version check failed: {type(exc).__name__}: {exc}",
        )

    return LeanToolStatus(
        status=VerificationStatus.VERIFIED,
        lean_version=lean_version,
        lake_version=lake_version,
        message="lean and lake are available",
    )


def _which_tool(name: str) -> str | None:
    path = shutil.which(name)
    if path is not None:
        return path
    elan_path = Path.home() / ".elan" / "bin" / name
    if elan_path.exists() and elan_path.is_file():
        return str(elan_path)
    return None


def _tool_version(command: tuple[str, ...], *, timeout_s: float) -> str:
    proc = subprocess.run(
        command,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout_s,
    )
    if proc.returncode != 0:
        stderr = proc.stderr.strip() or proc.stdout.strip()
        raise subprocess.CalledProcessError(proc.returncode, command, output=proc.stdout, stderr=stderr)
    return (proc.stdout.strip() or proc.stderr.strip()).splitlines()[0]


def _parse_reference(line: str) -> _ArtifactReference | CertificationCheck:
    payload = line.removeprefix(ARTIFACT_REFERENCE_PREFIX).strip()
    parts = _parse_kv_parts(payload)
    path_text = parts.get("path")
    sha256 = parts.get("sha256")
    backend = parts.get("backend")
    if not path_text or not sha256:
        return refuted_check(
            id="formal_artifact_reference",
            backend="formal_artifact",
            kind="formal_artifact_reference",
            message="formal artifact reference requires path and sha256",
            details=(line,),
        )
    normalized_sha = sha256.lower()
    if _SHA256_RE.fullmatch(normalized_sha) is None:
        return refuted_check(
            id="formal_artifact_reference",
            backend="formal_artifact",
            kind="formal_artifact_reference",
            message="formal artifact reference has invalid sha256",
            details=(sha256,),
        )
    if backend is not None and backend not in SUPPORTED_BACKENDS:
        return refuted_check(
            id="formal_artifact_reference",
            backend="formal_artifact",
            kind="formal_artifact_reference",
            message=f"unsupported formal artifact backend {backend!r}",
        )
    return _ArtifactReference(
        path=Path(path_text).expanduser(),
        sha256=normalized_sha,
        backend=backend,
    )


def _parse_kv_parts(payload: str) -> dict[str, str]:
    parts: dict[str, str] = {}
    for raw in payload.split(";"):
        key, sep, value = raw.strip().partition("=")
        if sep:
            parts[key.strip()] = value.strip()
    return parts


def _validate_reference(
    *,
    check_id: str,
    reference: _ArtifactReference,
    expected_problem_fingerprint: str,
) -> CertificationCheck:
    artifact_path = reference.path
    if not artifact_path.exists():
        return CertificationCheck(
            id=check_id,
            backend="formal_artifact",
            kind="formal_artifact",
            status=VerificationStatus.UNAVAILABLE,
            message=f"formal artifact file is unavailable: {artifact_path}",
        )
    if not artifact_path.is_file():
        return refuted_check(
            id=check_id,
            backend="formal_artifact",
            kind="formal_artifact",
            message=f"formal artifact path is not a file: {artifact_path}",
        )

    actual_hash = sha256_file(artifact_path)
    if actual_hash != reference.sha256:
        return refuted_check(
            id=check_id,
            backend="formal_artifact",
            kind="formal_artifact_hash",
            message="formal artifact file hash mismatch",
            details=(f"expected={reference.sha256}", f"actual={actual_hash}"),
        )

    try:
        data = json.loads(artifact_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return refuted_check(
            id=check_id,
            backend="formal_artifact",
            kind="formal_artifact_schema",
            message=f"formal artifact is not valid JSON: {type(exc).__name__}: {exc}",
        )
    if not isinstance(data, dict):
        return refuted_check(
            id=check_id,
            backend="formal_artifact",
            kind="formal_artifact_schema",
            message="formal artifact root must be an object",
        )

    validation = validate_artifact_payload(
        data=data,
        artifact_path=artifact_path,
        expected_problem_fingerprint=expected_problem_fingerprint,
        reference_backend=reference.backend,
    )
    if validation.errors:
        return refuted_check(
            id=check_id,
            backend="formal_artifact",
            kind="formal_artifact_schema",
            message="formal artifact failed integrity/schema validation",
            details=validation.errors,
        )

    if validation.status == "verified":
        backend = validation.backend or "formal_artifact"
        label = "Lean" if backend == "lean4" else backend.upper()
        # C4 retired (AuditD hole #3): the artifact self-asserts verified and its
        # pinned hashes are internally consistent, but nothing here re-ran a
        # kernel. Self-attestation grants no tier -- record it as informational
        # (UNKNOWN), never VERIFIED, so it cannot masquerade as kernel-checking.
        return CertificationCheck(
            id=check_id,
            backend=backend,
            kind="formal_artifact",
            status=VerificationStatus.UNKNOWN,
            message=(
                f"{label} formal artifact self-attests verified with matching "
                "hashes, but C4 is retired: self-attestation is not independent "
                "kernel verification and grants no certification tier"
            ),
            details=(
                f"artifact_id={validation.artifact_id}",
                f"artifact_sha256={reference.sha256}",
                *validation.details,
            ),
        )

    return CertificationCheck(
        id=check_id,
        backend=validation.backend or "formal_artifact",
        kind="formal_artifact",
        status=_artifact_status_to_verification(validation.status or "unknown"),
        message=f"formal artifact status is {validation.status}; C4 not certified",
        details=(f"artifact_id={validation.artifact_id}", *validation.details),
    )


def _artifact_status_to_verification(status: str) -> VerificationStatus:
    if status == "unchecked":
        return VerificationStatus.UNKNOWN
    if status == "unavailable":
        return VerificationStatus.UNAVAILABLE
    if status == "refuted":
        return VerificationStatus.REFUTED
    if status == "error":
        return VerificationStatus.ERROR
    return VerificationStatus.UNKNOWN


def _sha256_file(path: Path) -> str:
    return sha256_file(path)
