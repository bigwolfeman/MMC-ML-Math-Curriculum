"""Canonical schema and validation helpers for formal proof artifacts."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping


ARTIFACT_SCHEMA_VERSION_V1 = 1
ARTIFACT_SCHEMA_VERSION_V2 = 2
SUPPORTED_BACKENDS = frozenset({"lean4", "z3"})
SUPPORTED_STATUSES = frozenset({"verified", "unchecked", "unavailable", "refuted", "error"})
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


@dataclass(frozen=True, slots=True)
class ArtifactValidation:
    """Result of schema and integrity validation for one artifact payload."""

    status: str | None
    backend: str | None
    artifact_id: str
    schema_version: int | None
    errors: tuple[str, ...]
    details: tuple[str, ...] = ()

    @property
    def valid(self) -> bool:
        return not self.errors


def canonical_json_bytes(payload: Mapping[str, Any]) -> bytes:
    """Serialize payload in the artifact canonical JSON form."""

    return (
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        + "\n"
    ).encode("utf-8")


def canonical_json_text(payload: Mapping[str, Any]) -> str:
    """Human-readable canonical JSON used by committed fixtures."""

    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True) + "\n"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def normalized_statement_hash(statement: str) -> str:
    """Hash a stable whitespace-normalized statement surface."""

    normalized = " ".join(statement.split())
    return sha256_text(normalized)


def validate_artifact_payload(
    *,
    data: Mapping[str, Any],
    artifact_path: Path,
    expected_problem_fingerprint: str,
    reference_backend: str | None = None,
) -> ArtifactValidation:
    """Validate v1/v2 artifact payloads and pinned local files.

    The validator is intentionally offline: it never invokes Lean or Z3. It only
    checks that a previously generated artifact has the required metadata and
    that all pinned file hashes still match.
    """

    schema_version = data.get("schema_version")
    if schema_version == ARTIFACT_SCHEMA_VERSION_V1:
        return _validate_v1(
            data=data,
            artifact_path=artifact_path,
            expected_problem_fingerprint=expected_problem_fingerprint,
            reference_backend=reference_backend,
        )
    if schema_version == ARTIFACT_SCHEMA_VERSION_V2:
        return _validate_v2(
            data=data,
            artifact_path=artifact_path,
            expected_problem_fingerprint=expected_problem_fingerprint,
            reference_backend=reference_backend,
        )
    return ArtifactValidation(
        status=_str_or_none(data.get("status")),
        backend=_str_or_none(data.get("backend")),
        artifact_id=_str_or_empty(data.get("artifact_id")),
        schema_version=schema_version if isinstance(schema_version, int) else None,
        errors=(f"unsupported schema_version {schema_version!r}",),
    )


def _validate_v1(
    *,
    data: Mapping[str, Any],
    artifact_path: Path,
    expected_problem_fingerprint: str,
    reference_backend: str | None,
) -> ArtifactValidation:
    errors: list[str] = []
    backend = _str_or_none(data.get("backend"))
    status = _str_or_none(data.get("status"))

    if backend not in {"lean4"}:
        errors.append(f"unsupported backend {backend!r}")
    if reference_backend is not None and backend != reference_backend:
        errors.append(f"reference backend {reference_backend!r} does not match artifact backend {backend!r}")
    if status not in SUPPORTED_STATUSES:
        errors.append(f"unsupported artifact status {status!r}")
    if data.get("problem_fingerprint") != expected_problem_fingerprint:
        errors.append("artifact problem_fingerprint does not match current problem")

    errors.extend(_proof_source_errors(data.get("proof_source"), artifact_path))

    checker = data.get("checker")
    if not isinstance(checker, dict):
        errors.append("checker must be an object")
    elif status == "verified":
        if checker.get("tool") not in {"lean", "lake"}:
            errors.append("verified Lean artifact checker.tool must be lean or lake")
        if not isinstance(checker.get("tool_version"), str) or not checker.get("tool_version"):
            errors.append("verified Lean artifact requires checker.tool_version")
        if checker.get("exit_code") != 0:
            errors.append("verified Lean artifact requires checker.exit_code=0")
        if not isinstance(checker.get("command"), str) or not checker.get("command"):
            errors.append("verified Lean artifact requires checker.command")
        errors.extend(_v1_provenance_errors(data, expected_problem_fingerprint))

    return ArtifactValidation(
        status=status,
        backend=backend,
        artifact_id=_str_or_empty(data.get("artifact_id")),
        schema_version=ARTIFACT_SCHEMA_VERSION_V1,
        errors=tuple(errors),
        details=(f"schema_version={ARTIFACT_SCHEMA_VERSION_V1}",),
    )


def _validate_v2(
    *,
    data: Mapping[str, Any],
    artifact_path: Path,
    expected_problem_fingerprint: str,
    reference_backend: str | None,
) -> ArtifactValidation:
    errors: list[str] = []
    backend = _str_or_none(data.get("backend"))
    status = _str_or_none(data.get("status"))
    artifact_id = _str_or_empty(data.get("artifact_id"))

    if not artifact_id:
        errors.append("artifact_id is required")
    if backend not in SUPPORTED_BACKENDS:
        errors.append(f"unsupported backend {backend!r}")
    if reference_backend is not None and backend != reference_backend:
        errors.append(f"reference backend {reference_backend!r} does not match artifact backend {backend!r}")
    if status not in SUPPORTED_STATUSES:
        errors.append(f"unsupported artifact status {status!r}")

    problem = data.get("problem")
    if not isinstance(problem, dict):
        errors.append("problem metadata must be an object")
    else:
        for key in ("stage", "substage", "problem_type", "generator_id"):
            if not isinstance(problem.get(key), str) or not problem.get(key):
                errors.append(f"problem.{key} is required")

    statement = data.get("statement")
    if not isinstance(statement, dict):
        errors.append("statement metadata must be an object")
    else:
        normalized = statement.get("normalized")
        statement_hash = statement.get("normalized_sha256")
        if not isinstance(normalized, str) or not normalized:
            errors.append("statement.normalized is required")
        if not _valid_sha(statement_hash):
            errors.append("statement.normalized_sha256 must be a sha256 hex digest")
        elif isinstance(normalized, str) and normalized_statement_hash(normalized) != statement_hash:
            errors.append("statement.normalized_sha256 does not match normalized statement")

    if data.get("problem_fingerprint") != expected_problem_fingerprint:
        errors.append("artifact problem_fingerprint does not match current problem")

    proof_source = data.get("proof_source")
    errors.extend(_proof_source_errors(proof_source, artifact_path))
    proof_sha = proof_source.get("sha256") if isinstance(proof_source, dict) else None

    theorem = data.get("theorem")
    if not isinstance(theorem, dict):
        errors.append("theorem metadata must be an object")
    else:
        if not isinstance(theorem.get("name"), str) or not theorem.get("name"):
            errors.append("theorem.name is required")
        if not isinstance(theorem.get("module"), str):
            errors.append("theorem.module must be a string")
        imports = theorem.get("imports")
        if not isinstance(imports, list) or not all(isinstance(item, str) for item in imports):
            errors.append("theorem.imports must be a list of strings")

    toolchain = data.get("toolchain")
    if not isinstance(toolchain, dict):
        errors.append("toolchain must be an object")
    elif status == "verified":
        if toolchain.get("tool") not in _tools_for_backend(backend):
            errors.append(f"verified {backend} artifact has invalid toolchain.tool")
        if not isinstance(toolchain.get("version"), str) or not toolchain.get("version"):
            errors.append("verified artifact requires toolchain.version")

    checker = data.get("checker")
    if not isinstance(checker, dict):
        errors.append("checker must be an object")
    else:
        errors.extend(_checker_errors(checker, backend=backend, status=status))

    dependency_hashes = _dependency_errors(data.get("dependencies"), artifact_path)
    errors.extend(dependency_hashes[0])

    provenance = data.get("provenance")
    if status == "verified":
        errors.extend(
            _v2_provenance_errors(
                provenance,
                data=data,
                backend=backend,
                expected_problem_fingerprint=expected_problem_fingerprint,
                proof_sha=proof_sha,
                dependency_hashes=dependency_hashes[1],
            )
        )

    return ArtifactValidation(
        status=status,
        backend=backend,
        artifact_id=artifact_id,
        schema_version=ARTIFACT_SCHEMA_VERSION_V2,
        errors=tuple(errors),
        details=(f"schema_version={ARTIFACT_SCHEMA_VERSION_V2}",),
    )


def _proof_source_errors(proof_source: object, artifact_path: Path) -> list[str]:
    if not isinstance(proof_source, dict):
        return ["proof_source must be an object"]
    path_text = proof_source.get("path")
    expected_sha = proof_source.get("sha256")
    if not isinstance(path_text, str) or not path_text:
        return ["proof_source.path is required"]
    if not _valid_sha(expected_sha):
        return ["proof_source.sha256 must be a sha256 hex digest"]

    source_path = _resolve_artifact_relative(artifact_path, path_text)
    if not source_path.exists() or not source_path.is_file():
        return [f"proof source file is unavailable: {source_path}"]
    actual_sha = sha256_file(source_path)
    if actual_sha != str(expected_sha).lower():
        return [
            "proof source hash mismatch",
            f"expected={str(expected_sha).lower()}",
            f"actual={actual_sha}",
        ]
    return []


def _checker_errors(checker: Mapping[str, Any], *, backend: str | None, status: str | None) -> list[str]:
    errors: list[str] = []
    if not isinstance(checker.get("cwd"), str) or not checker.get("cwd"):
        errors.append("checker.cwd is required")
    env = checker.get("env")
    if not isinstance(env, dict):
        errors.append("checker.env must be an object")
    output = checker.get("output")
    if not isinstance(output, dict):
        errors.append("checker.output must be an object")
    else:
        for key in ("stdout_sha256", "stderr_sha256", "log_sha256"):
            if not _valid_sha(output.get(key)):
                errors.append(f"checker.output.{key} must be a sha256 hex digest")
    command = checker.get("command")
    portable = checker.get("portable_command")
    if not isinstance(command, list) or not all(isinstance(item, str) for item in command):
        errors.append("checker.command must be a list of strings")
    if not isinstance(portable, list) or not all(isinstance(item, str) for item in portable):
        errors.append("checker.portable_command must be a list of strings")
    if status == "verified":
        if checker.get("tool") not in _tools_for_backend(backend):
            errors.append(f"verified {backend} artifact checker.tool is invalid")
        if checker.get("exit_code") != 0:
            errors.append("verified artifact requires checker.exit_code=0")
    return errors


def _dependency_errors(dependencies: object, artifact_path: Path) -> tuple[list[str], list[str]]:
    if dependencies is None:
        return [], []
    if not isinstance(dependencies, list):
        return ["dependencies must be a list"], []
    errors: list[str] = []
    hashes: list[str] = []
    for index, dependency in enumerate(dependencies):
        if not isinstance(dependency, dict):
            errors.append(f"dependencies[{index}] must be an object")
            continue
        path_text = dependency.get("path")
        expected_sha = dependency.get("sha256")
        if not isinstance(path_text, str) or not path_text:
            errors.append(f"dependencies[{index}].path is required")
            continue
        if not _valid_sha(expected_sha):
            errors.append(f"dependencies[{index}].sha256 must be a sha256 hex digest")
            continue
        dependency_path = _resolve_artifact_relative(artifact_path, path_text)
        if not dependency_path.exists() or not dependency_path.is_file():
            errors.append(f"dependency file is unavailable: {dependency_path}")
            continue
        actual_sha = sha256_file(dependency_path)
        hashes.append(actual_sha)
        if actual_sha != str(expected_sha).lower():
            errors.append(
                f"dependency hash mismatch for {path_text}: expected={str(expected_sha).lower()} actual={actual_sha}"
            )
    return errors, hashes


def _v1_provenance_errors(data: Mapping[str, Any], expected_problem_fingerprint: str) -> list[str]:
    provenance = data.get("provenance")
    if not isinstance(provenance, dict):
        return ["verified Lean artifact requires provenance object"]

    proof_source = data.get("proof_source")
    proof_sha = proof_source.get("sha256") if isinstance(proof_source, dict) else None
    errors: list[str] = []
    if provenance.get("checked") is not True:
        errors.append("verified Lean artifact provenance.checked must be true")
    if provenance.get("backend") != data.get("backend"):
        errors.append("verified Lean artifact provenance.backend must match backend")
    if provenance.get("checker_tool") not in {"lean", "lake"}:
        errors.append("verified Lean artifact provenance.checker_tool must be lean or lake")
    if provenance.get("exit_code") != 0:
        errors.append("verified Lean artifact provenance.exit_code must be 0")
    if provenance.get("problem_fingerprint") != expected_problem_fingerprint:
        errors.append("verified Lean artifact provenance.problem_fingerprint must match current problem")
    if provenance.get("proof_source_sha256") != proof_sha:
        errors.append("verified Lean artifact provenance.proof_source_sha256 must match proof_source.sha256")
    checked_at = provenance.get("checked_at")
    if not isinstance(checked_at, str) or not checked_at:
        errors.append("verified Lean artifact provenance.checked_at is required")
    return errors


def _v2_provenance_errors(
    provenance: object,
    *,
    data: Mapping[str, Any],
    backend: str | None,
    expected_problem_fingerprint: str,
    proof_sha: object,
    dependency_hashes: list[str],
) -> list[str]:
    if not isinstance(provenance, dict):
        return ["verified artifact requires provenance object"]
    errors: list[str] = []
    if provenance.get("checked") is not True:
        errors.append("verified artifact provenance.checked must be true")
    if provenance.get("backend") != backend:
        errors.append("verified artifact provenance.backend must match backend")
    if provenance.get("checker_tool") not in _tools_for_backend(backend):
        errors.append(f"verified {backend} artifact provenance.checker_tool is invalid")
    if provenance.get("exit_code") != 0:
        errors.append("verified artifact provenance.exit_code must be 0")
    if provenance.get("problem_fingerprint") != expected_problem_fingerprint:
        errors.append("verified artifact provenance.problem_fingerprint must match current problem")
    if provenance.get("proof_source_sha256") != proof_sha:
        errors.append("verified artifact provenance.proof_source_sha256 must match proof_source.sha256")
    if provenance.get("toolchain_version") != _nested_get(data, "toolchain", "version"):
        errors.append("verified artifact provenance.toolchain_version must match toolchain.version")
    if provenance.get("dependency_sha256") != dependency_hashes:
        errors.append("verified artifact provenance.dependency_sha256 must match dependencies")
    checked_at = provenance.get("checked_at")
    if not isinstance(checked_at, str) or not checked_at:
        errors.append("verified artifact provenance.checked_at is required")
    return errors


def _tools_for_backend(backend: str | None) -> frozenset[str]:
    if backend == "lean4":
        return frozenset({"lean", "lake"})
    if backend == "z3":
        return frozenset({"z3"})
    return frozenset()


def _nested_get(data: Mapping[str, Any], *keys: str) -> object:
    current: object = data
    for key in keys:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def _resolve_artifact_relative(artifact_path: Path, path_text: str) -> Path:
    path = Path(path_text).expanduser()
    if not path.is_absolute():
        path = artifact_path.parent / path
    return path


def _valid_sha(value: object) -> bool:
    return isinstance(value, str) and SHA256_RE.fullmatch(value.lower()) is not None


def _str_or_none(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _str_or_empty(value: object) -> str:
    return value if isinstance(value, str) else ""
