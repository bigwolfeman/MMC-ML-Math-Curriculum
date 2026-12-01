"""Offline builder for formal proof artifacts."""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

from olympiad_data.certification.artifact_schema import (
    ARTIFACT_SCHEMA_VERSION_V2,
    canonical_json_text,
    normalized_statement_hash,
    sha256_file,
    sha256_text,
    validate_artifact_payload,
)
from olympiad_data.traces.tools import VerificationObligation, VerificationStatus, verify_obligation
from olympiad_data.utils.paths import recorded_command as _recorded_command
from olympiad_data.utils.paths import recorded_path as _recorded_path


EMPTY_SHA256 = sha256_text("")
def build_z3_artifact(
    *,
    source_path: Path,
    output_path: Path,
    artifact_id: str,
    stage: str,
    substage: str,
    problem_type: str,
    generator_id: str,
    problem_fingerprint: str,
    statement: str,
    theorem_name: str,
    timeout_ms: int = 1000,
    dependencies: Sequence[Path] = (),
    checked_at: str | None = None,
) -> dict[str, Any]:
    """Run Z3 on a normalized obligation source and persist a v2 artifact."""

    source_path = source_path.resolve()
    output_path = output_path.resolve()
    source = _load_z3_source(source_path)
    obligation = VerificationObligation(
        kind=str(source["kind"]),
        payload=_tuplify(source["payload"]),
    )
    expected_status = str(source.get("expected_status", VerificationStatus.VERIFIED.value))
    result = verify_obligation(obligation, timeout_ms=timeout_ms)
    artifact_status = (
        VerificationStatus.VERIFIED.value
        if result.status.value == expected_status
        else result.status.value
    )

    try:
        import z3  # type: ignore

        z3_version = z3.get_version_string()
    except ImportError:
        z3_version = ""

    command = [
        sys.executable,
        "-m",
        "olympiad_data.certification.artifact_builder",
        "build-z3",
        "--source",
        str(source_path),
        "--output",
        str(output_path),
        "--artifact-id",
        artifact_id,
        "--stage",
        stage,
        "--substage",
        substage,
        "--problem-type",
        problem_type,
        "--generator-id",
        generator_id,
        "--problem-fingerprint",
        problem_fingerprint,
        "--statement",
        statement,
        "--theorem-name",
        theorem_name,
        "--timeout-ms",
        str(timeout_ms),
    ]
    portable_command = [
        "python",
        "-m",
        "olympiad_data.certification.artifact_builder",
        "build-z3",
        "--source",
        str(source_path.name),
        "--output",
        str(output_path.name),
    ]
    log_text = "\n".join((result.status.value, result.message, *result.details))
    dependency_entries = _dependency_entries(dependencies, relative_to=output_path.parent)
    payload = _artifact_payload(
        artifact_id=artifact_id,
        backend="z3",
        stage=stage,
        substage=substage,
        problem_type=problem_type,
        generator_id=generator_id,
        problem_fingerprint=problem_fingerprint,
        statement=statement,
        proof_source_path=_relative_path(source_path, output_path.parent),
        proof_source_sha256=sha256_file(source_path),
        theorem={
            "name": theorem_name,
            "module": "z3",
            "imports": ["z3"],
        },
        toolchain={
            "tool": "z3",
            "version": z3_version,
            "python": platform.python_version(),
        },
        checker={
            "tool": "z3",
            "cwd": _recorded_path(Path.cwd()),
            "env": _env_summary(),
            "command": _recorded_command(command),
            "portable_command": portable_command,
            "exit_code": 0 if artifact_status == VerificationStatus.VERIFIED.value else 1,
            "output": {
                "stdout_sha256": EMPTY_SHA256,
                "stderr_sha256": EMPTY_SHA256,
                "log_sha256": sha256_text(log_text),
            },
        },
        dependencies=dependency_entries,
        status=artifact_status,
        provenance={
            "checked": artifact_status == VerificationStatus.VERIFIED.value,
            "backend": "z3",
            "checker_tool": "z3",
            "exit_code": 0 if artifact_status == VerificationStatus.VERIFIED.value else 1,
            "problem_fingerprint": problem_fingerprint,
            "proof_source_sha256": sha256_file(source_path),
            "toolchain_version": z3_version,
            "dependency_sha256": [entry["sha256"] for entry in dependency_entries],
            "checked_at": checked_at or _utc_now(),
            "raw_result_status": result.status.value,
            "expected_status": expected_status,
        },
        backend_result={
            "status": result.status.value,
            "message": result.message,
            "details": list(result.details),
            "obligation": _jsonable_obligation(obligation),
        },
    )
    _write_artifact(output_path, payload)
    return payload


def build_lean_reference_artifact(
    *,
    source_path: Path,
    output_path: Path,
    artifact_id: str,
    stage: str,
    substage: str,
    problem_type: str,
    generator_id: str,
    problem_fingerprint: str,
    statement: str,
    theorem_name: str,
    status: str,
    module: str,
    imports: Sequence[str],
    dependencies: Sequence[Path] = (),
    checked_at: str | None = None,
) -> dict[str, Any]:
    """Persist a Lean reference artifact without pretending Lean was run here."""

    if status == "verified":
        raise ValueError("verified Lean artifacts must be built with build_lean_artifact")
    source_path = source_path.resolve()
    output_path = output_path.resolve()
    dependency_entries = _dependency_entries(dependencies, relative_to=output_path.parent)
    tool_version = ""
    payload = _artifact_payload(
        artifact_id=artifact_id,
        backend="lean4",
        stage=stage,
        substage=substage,
        problem_type=problem_type,
        generator_id=generator_id,
        problem_fingerprint=problem_fingerprint,
        statement=statement,
        proof_source_path=_relative_path(source_path, output_path.parent),
        proof_source_sha256=sha256_file(source_path),
        theorem={
            "name": theorem_name,
            "module": module,
            "imports": list(imports),
        },
        toolchain={
            "tool": "lean-fixture",
            "version": tool_version,
            "python": platform.python_version(),
        },
        checker={
            "tool": "lean-fixture",
            "cwd": _recorded_path(Path.cwd()),
            "env": _env_summary(),
            "command": ["lean", _recorded_path(source_path)],
            "portable_command": ["lean", source_path.name],
            "exit_code": 0 if status == "verified" else None,
            "output": {
                "stdout_sha256": EMPTY_SHA256,
                "stderr_sha256": EMPTY_SHA256,
                "log_sha256": sha256_text("fixture-backed Lean reference"),
            },
        },
        dependencies=dependency_entries,
        status=status,
        provenance={
            "checked": status == "verified",
            "backend": "lean4",
            "checker_tool": "lean-fixture",
            "exit_code": 0 if status == "verified" else None,
            "problem_fingerprint": problem_fingerprint,
            "proof_source_sha256": sha256_file(source_path),
            "toolchain_version": tool_version,
            "dependency_sha256": [entry["sha256"] for entry in dependency_entries],
            "checked_at": checked_at or _utc_now(),
        },
    )
    _write_artifact(output_path, payload)
    return payload


def build_lean_artifact(
    *,
    source_path: Path,
    output_path: Path,
    artifact_id: str,
    stage: str,
    substage: str,
    problem_type: str,
    generator_id: str,
    problem_fingerprint: str,
    statement: str,
    theorem_name: str,
    checker_tool: str = "lean",
    module: str = "",
    imports: Sequence[str] = (),
    dependencies: Sequence[Path] = (),
    cwd: Path | None = None,
    lean_executable: Path | None = None,
    timeout_s: float = 30.0,
    checked_at: str | None = None,
) -> dict[str, Any]:
    """Run a real Lean checker and persist a schema v2 artifact.

    Nonzero checker exits are recorded as ``status="error"`` and returned to
    callers; CLI callers convert that status into a nonzero process exit.
    """

    if checker_tool not in {"lean", "lake"}:
        raise ValueError("checker_tool must be 'lean' or 'lake'")
    if lean_executable is not None and checker_tool != "lean":
        raise ValueError("lean_executable can only be used with checker_tool='lean'")
    source_path = source_path.resolve()
    output_path = output_path.resolve()
    run_cwd = (cwd.resolve() if cwd is not None else source_path.parent)
    tool_path = (
        str(_lean_executable(lean_executable))
        if lean_executable is not None
        else _resolve_checker_tool(checker_tool)
    )
    run_source = _relative_path(source_path, run_cwd)
    if checker_tool == "lean":
        command = [tool_path, run_source]
        portable_command = ["lean", source_path.name]
        version_command = [tool_path, "--version"]
    else:
        command = [tool_path, "env", "lean", run_source]
        portable_command = ["lake", "env", "lean", run_source]
        version_command = [tool_path, "--version"]

    tool_version_result = _run_version_command(version_command, timeout_s=timeout_s)
    lean_version_result = (
        tool_version_result
        if checker_tool == "lean"
        else _run_version_command([tool_path, "env", "lean", "--version"], timeout_s=timeout_s, cwd=run_cwd)
    )
    tool_version = str(tool_version_result["version"])
    lean_version = str(lean_version_result["version"])
    proc = subprocess.run(
        command,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout_s,
        cwd=run_cwd,
    )
    log_text = _checker_log_text(
        command=_recorded_command(command),
        cwd=_recorded_path(run_cwd),
        exit_code=proc.returncode,
        stdout=proc.stdout,
        stderr=proc.stderr,
        version_checks=(tool_version_result, lean_version_result),
    )
    dependency_entries = _dependency_entries(dependencies, relative_to=output_path.parent)
    source_sha = sha256_file(source_path)
    artifact_status = "verified" if proc.returncode == 0 else "error"
    payload = _artifact_payload(
        artifact_id=artifact_id,
        backend="lean4",
        stage=stage,
        substage=substage,
        problem_type=problem_type,
        generator_id=generator_id,
        problem_fingerprint=problem_fingerprint,
        statement=statement,
        proof_source_path=_relative_path(source_path, output_path.parent),
        proof_source_sha256=source_sha,
        theorem={
            "name": theorem_name,
            "module": module,
            "imports": list(imports),
        },
        toolchain={
            "tool": checker_tool,
            "version": tool_version,
            "lean_version": lean_version,
            "python": platform.python_version(),
        },
        checker={
            "tool": checker_tool,
            "cwd": _recorded_path(run_cwd),
            "env": _env_summary(),
            "command": _recorded_command(command),
            "portable_command": portable_command,
            "exit_code": proc.returncode,
            "output": {
                "stdout_sha256": sha256_text(proc.stdout),
                "stderr_sha256": sha256_text(proc.stderr),
                "log_sha256": sha256_text(log_text),
            },
        },
        dependencies=dependency_entries,
        status=artifact_status,
        provenance={
            "checked": proc.returncode == 0,
            "backend": "lean4",
            "checker_tool": checker_tool,
            "exit_code": proc.returncode,
            "problem_fingerprint": problem_fingerprint,
            "proof_source_sha256": source_sha,
            "toolchain_version": tool_version,
            "dependency_sha256": [entry["sha256"] for entry in dependency_entries],
            "checked_at": checked_at or _utc_now(),
        },
        backend_result={
            "exit_code": proc.returncode,
            "stdout_bytes": len(proc.stdout.encode("utf-8")),
            "stderr_bytes": len(proc.stderr.encode("utf-8")),
            "version_checks": [dict(tool_version_result), dict(lean_version_result)],
        },
    )
    _write_artifact(output_path, payload)
    return payload


def verify_artifact_file(path: Path, *, problem_fingerprint: str, backend: str | None = None) -> tuple[bool, tuple[str, ...]]:
    """Verify an existing artifact JSON without rewriting it."""

    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return False, ("artifact root must be an object",)
    result = validate_artifact_payload(
        data=data,
        artifact_path=path,
        expected_problem_fingerprint=problem_fingerprint,
        reference_backend=backend,
    )
    if result.valid and result.status == "verified":
        return True, ()
    if result.errors:
        return False, result.errors
    return False, (f"artifact status is {result.status}; not verified",)


def update_manifest(manifest_path: Path, artifact_path: Path, payload: Mapping[str, Any]) -> None:
    """Append or replace one artifact entry in a canonical manifest."""

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if not isinstance(manifest, dict):
            raise ValueError("manifest root must be an object")
    else:
        manifest = {"schema_version": 1, "artifacts": []}
    artifacts = manifest.setdefault("artifacts", [])
    if not isinstance(artifacts, list):
        raise ValueError("manifest.artifacts must be a list")
    entry = {
        "artifact_id": payload["artifact_id"],
        "path": _recorded_path(artifact_path),
        "sha256": sha256_file(artifact_path),
        "backend": payload["backend"],
        "status": payload["status"],
        "stage": payload["problem"]["stage"],
        "substage": payload["problem"]["substage"],
    }
    artifacts[:] = [item for item in artifacts if item.get("artifact_id") != payload["artifact_id"]]
    artifacts.append(entry)
    manifest_path.write_text(canonical_json_text(manifest), encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    z3_parser = subparsers.add_parser("build-z3")
    _add_common_build_args(z3_parser)
    z3_parser.add_argument("--timeout-ms", type=int, default=1000)

    lean_parser = subparsers.add_parser("build-lean-reference")
    _add_common_build_args(lean_parser)
    lean_parser.add_argument("--status", choices=("unchecked", "unavailable", "refuted", "error"), required=True)
    lean_parser.add_argument("--module", default="")
    lean_parser.add_argument("--import", dest="imports", action="append", default=[])

    real_lean_parser = subparsers.add_parser("build-lean")
    _add_common_build_args(real_lean_parser)
    real_lean_parser.add_argument("--checker-tool", choices=("lean", "lake"), default="lean")
    real_lean_parser.add_argument("--module", default="")
    real_lean_parser.add_argument("--import", dest="imports", action="append", default=[])
    real_lean_parser.add_argument("--cwd", type=Path)
    real_lean_parser.add_argument("--lean-executable", type=Path)
    real_lean_parser.add_argument("--timeout-s", type=float, default=30.0)

    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("--artifact", required=True, type=Path)
    verify_parser.add_argument("--problem-fingerprint", required=True)
    verify_parser.add_argument("--backend", choices=sorted({"lean4", "z3"}))

    args = parser.parse_args(argv)
    if args.command == "build-z3":
        payload = build_z3_artifact(
            source_path=args.source,
            output_path=args.output,
            artifact_id=args.artifact_id,
            stage=args.stage,
            substage=args.substage,
            problem_type=args.problem_type,
            generator_id=args.generator_id,
            problem_fingerprint=args.problem_fingerprint,
            statement=args.statement,
            theorem_name=args.theorem_name,
            timeout_ms=args.timeout_ms,
            dependencies=args.dependency,
        )
        if args.manifest is not None:
            update_manifest(args.manifest, args.output, payload)
        return 0 if payload["status"] == VerificationStatus.VERIFIED.value else 1
    if args.command == "build-lean-reference":
        payload = build_lean_reference_artifact(
            source_path=args.source,
            output_path=args.output,
            artifact_id=args.artifact_id,
            stage=args.stage,
            substage=args.substage,
            problem_type=args.problem_type,
            generator_id=args.generator_id,
            problem_fingerprint=args.problem_fingerprint,
            statement=args.statement,
            theorem_name=args.theorem_name,
            status=args.status,
            module=args.module,
            imports=args.imports,
            dependencies=args.dependency,
        )
        if args.manifest is not None:
            update_manifest(args.manifest, args.output, payload)
        return 0 if payload["status"] == "verified" else 1
    if args.command == "build-lean":
        payload = build_lean_artifact(
            source_path=args.source,
            output_path=args.output,
            artifact_id=args.artifact_id,
            stage=args.stage,
            substage=args.substage,
            problem_type=args.problem_type,
            generator_id=args.generator_id,
            problem_fingerprint=args.problem_fingerprint,
            statement=args.statement,
            theorem_name=args.theorem_name,
            checker_tool=args.checker_tool,
            module=args.module,
            imports=args.imports,
            dependencies=args.dependency,
            cwd=args.cwd,
            lean_executable=args.lean_executable,
            timeout_s=args.timeout_s,
        )
        if args.manifest is not None:
            update_manifest(args.manifest, args.output, payload)
        return 0 if payload["status"] == "verified" else 1
    if args.command == "verify":
        ok, errors = verify_artifact_file(
            args.artifact,
            problem_fingerprint=args.problem_fingerprint,
            backend=args.backend,
        )
        if not ok:
            for error in errors:
                print(error, file=sys.stderr)
            return 1
        return 0
    raise AssertionError(args.command)


def _add_common_build_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--artifact-id", required=True)
    parser.add_argument("--stage", required=True)
    parser.add_argument("--substage", required=True)
    parser.add_argument("--problem-type", required=True)
    parser.add_argument("--generator-id", required=True)
    parser.add_argument("--problem-fingerprint", required=True)
    parser.add_argument("--statement", required=True)
    parser.add_argument("--theorem-name", required=True)
    parser.add_argument("--dependency", action="append", default=[], type=Path)
    parser.add_argument("--manifest", type=Path)


def _artifact_payload(
    *,
    artifact_id: str,
    backend: str,
    stage: str,
    substage: str,
    problem_type: str,
    generator_id: str,
    problem_fingerprint: str,
    statement: str,
    proof_source_path: str,
    proof_source_sha256: str,
    theorem: Mapping[str, Any],
    toolchain: Mapping[str, Any],
    checker: Mapping[str, Any],
    dependencies: Sequence[Mapping[str, str]],
    status: str,
    provenance: Mapping[str, Any],
    backend_result: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "schema_version": ARTIFACT_SCHEMA_VERSION_V2,
        "artifact_id": artifact_id,
        "backend": backend,
        "status": status,
        "problem": {
            "stage": stage,
            "substage": substage,
            "problem_type": problem_type,
            "generator_id": generator_id,
        },
        "statement": {
            "normalized": statement,
            "normalized_sha256": normalized_statement_hash(statement),
        },
        "problem_fingerprint": problem_fingerprint,
        "proof_source": {
            "path": proof_source_path,
            "sha256": proof_source_sha256,
        },
        "theorem": dict(theorem),
        "toolchain": dict(toolchain),
        "checker": dict(checker),
        "dependencies": [dict(item) for item in dependencies],
        "provenance": dict(provenance),
    }
    if backend_result is not None:
        payload["backend_result"] = dict(backend_result)
    return payload


def _load_z3_source(source_path: Path) -> Mapping[str, Any]:
    data = json.loads(source_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Z3 source root must be an object")
    if not isinstance(data.get("kind"), str) or not data["kind"]:
        raise ValueError("Z3 source requires string kind")
    if not isinstance(data.get("payload"), dict):
        raise ValueError("Z3 source requires object payload")
    return data


def _write_artifact(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(canonical_json_text(payload), encoding="utf-8")


def _resolve_checker_tool(name: str) -> str:
    path = shutil.which(name)
    if path is not None:
        return path
    elan_path = Path.home() / ".elan" / "bin" / name
    if elan_path.exists() and elan_path.is_file() and os.access(elan_path, os.X_OK):
        return str(elan_path)
    raise FileNotFoundError(f"could not find {name!r} on PATH or at {elan_path}")


def _run_version_command(command: Sequence[str], *, timeout_s: float, cwd: Path | None = None) -> dict[str, Any]:
    proc = subprocess.run(
        list(command),
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout_s,
        cwd=cwd,
    )
    if proc.returncode != 0:
        stderr = proc.stderr.strip() or proc.stdout.strip()
        raise subprocess.CalledProcessError(proc.returncode, list(command), output=proc.stdout, stderr=stderr)
    return {
        "command": _recorded_command(command),
        "cwd": _recorded_path(cwd),
        "exit_code": proc.returncode,
        "version": (proc.stdout.strip() or proc.stderr.strip()).splitlines()[0],
        "stdout_sha256": sha256_text(proc.stdout),
        "stderr_sha256": sha256_text(proc.stderr),
    }


def _checker_log_text(
    *,
    command: Sequence[str],
    cwd: str | None,
    exit_code: int,
    stdout: str,
    stderr: str,
    version_checks: Sequence[Mapping[str, Any]] = (),
) -> str:
    return "\n".join(
        (
            f"version_checks={json.dumps([dict(item) for item in version_checks], sort_keys=True, ensure_ascii=True)}",
            f"command={json.dumps(list(command), ensure_ascii=True)}",
            f"cwd={cwd}",
            f"exit_code={exit_code}",
            "stdout:",
            stdout,
            "stderr:",
            stderr,
        )
    )


def _dependency_entries(dependencies: Sequence[Path], *, relative_to: Path) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for dependency in dependencies:
        resolved = dependency.resolve()
        entries.append(
            {
                "path": _relative_path(resolved, relative_to),
                "sha256": sha256_file(resolved),
            }
        )
    return entries


def _lean_executable(lean_executable: Path | None) -> Path:
    if lean_executable is not None:
        resolved = lean_executable.expanduser().resolve()
        if resolved.exists() and resolved.is_file() and os.access(resolved, os.X_OK):
            return resolved
        raise FileNotFoundError(f"Lean executable is unavailable or not executable: {resolved}")
    found = shutil.which("lean")
    if found is not None:
        return Path(found).resolve()
    elan_lean = Path.home() / ".elan" / "bin" / "lean"
    if elan_lean.exists() and elan_lean.is_file():
        return elan_lean.resolve()
    raise FileNotFoundError("Lean executable is unavailable on PATH and ~/.elan/bin/lean")


def _relative_path(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def _tuplify(value: object) -> object:
    if isinstance(value, list):
        return tuple(_tuplify(item) for item in value)
    if isinstance(value, dict):
        return {key: _tuplify(item) for key, item in value.items()}
    return value


def _jsonable_obligation(obligation: VerificationObligation) -> dict[str, Any]:
    return {
        "kind": obligation.kind,
        "payload": _jsonable(obligation.payload),
    }


def _jsonable(value: object) -> object:
    if isinstance(value, tuple):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    return value


def _env_summary() -> dict[str, str]:
    path = os.environ.get("PATH", "")
    pythonpath = os.environ.get("PYTHONPATH", "")
    return {
        "PATH_sha256": sha256_text(path),
        "PYTHONPATH": os.pathsep.join(
            _recorded_path(entry) if Path(entry).is_absolute() else entry for entry in pythonpath.split(os.pathsep)
        ) if pythonpath else "",
        "platform": platform.platform(),
    }


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


if __name__ == "__main__":
    raise SystemExit(main())
