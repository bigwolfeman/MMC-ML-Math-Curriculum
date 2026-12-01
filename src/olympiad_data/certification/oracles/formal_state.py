"""Exact schema checks for formalization-ready proof-state atoms."""

from __future__ import annotations

import re

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    verified_check,
)
from olympiad_data.certification.report import CertificationCheck
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.traces.tools import VerificationStatus


_BACKEND = "python-formal-state"
_ATOM_SCHEMA_ID = "formal_atom_schema"
_CLAIM_SCHEMA_ID = "formal_claim_schema"
_DEPENDENCY_SCHEMA_ID = "formal_dependency_schema"
_ATOM_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
_TYPE_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]*(?:\[[A-Za-z0-9_, ]+\])?")


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Certify typed proof-state atoms without pretending to prove the theorem."""

    if not trace_report.valid:
        return OracleCertification()

    lines = tuple(step.content.strip() for step in problem.steps)
    checks: list[CertificationCheck] = []
    checks.extend(_formal_atom_schema_checks(lines))
    if str(problem.stage) in {"18.1", "24.2"} and _has_claim_extraction_surface(lines):
        checks.append(_claim_schema_check(lines))
    if str(problem.stage) in {"18.2", "24.3", "24.13"} and _has_dependency_graph_surface(lines):
        checks.append(_dependency_schema_check(lines))

    if not checks:
        return OracleCertification()
    if all(check.status is VerificationStatus.VERIFIED for check in checks):
        return OracleCertification(
            checks=tuple(checks),
            achieved_level=CertificationLevel.C2_PROOF_LEAF,
        )
    return OracleCertification(checks=tuple(checks))


def _formal_atom_schema_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    normalize = next(
        (
            line
            for line in lines
            if line.startswith("normalize:")
            and "vars=" in line
            and "hypotheses=" in line
            and "target=" in line
        ),
        None,
    )
    if normalize is None:
        return []

    errors: list[str] = []
    vars_field = _brace_field(normalize, "vars")
    hypotheses_field = _brace_field(normalize, "hypotheses")
    target = _scalar_field(normalize, "target")

    variables = _parse_variables(vars_field)
    hypotheses = _parse_atoms(hypotheses_field)
    if vars_field is None:
        errors.append("normalize line is missing vars={...}")
    elif not variables:
        errors.append("vars must contain typed declarations name:Type")
    if hypotheses_field is None:
        errors.append("normalize line is missing hypotheses={...}")
    elif hypotheses is None:
        errors.append("hypotheses must be comma-separated atom IDs")
    if target is None or _ATOM_RE.fullmatch(target) is None:
        errors.append("target must be a single atom ID")

    if errors:
        return [
            refuted_check(
                id=_ATOM_SCHEMA_ID,
                backend=_BACKEND,
                kind="formal_atom_schema",
                message="formal proof-state atom schema failed exact parsing",
                details=tuple(errors),
            )
        ]

    assert hypotheses is not None
    return [
        verified_check(
            id=_ATOM_SCHEMA_ID,
            backend=_BACKEND,
            kind="formal_atom_schema",
            message="formal proof-state atom schema is well formed",
            details=(
                f"vars={tuple(name for name, _type in variables)}",
                f"hypotheses={tuple(hypotheses)}",
                f"target={target}",
            ),
        )
    ]


def _claim_schema_check(lines: tuple[str, ...]) -> CertificationCheck:
    errors: list[str] = []
    claims: list[tuple[str, str]] = []
    for line in lines:
        if not line.startswith("claim:"):
            continue
        atom, sep, body = line.removeprefix("claim:").strip().partition("=")
        atom = atom.strip()
        body = body.strip()
        if sep != "=" or _ATOM_RE.fullmatch(atom) is None or not body:
            errors.append(f"malformed claim line: {line}")
            continue
        claims.append((atom, body))

    ids = [atom for atom, _body in claims]
    if len(claims) < 2:
        errors.append("claim extraction requires at least two named claim atoms")
    if len(set(ids)) != len(ids):
        errors.append("claim IDs must be unique")
    if not any("claims cover" in line for line in lines if line.startswith("check:")):
        errors.append("claim extraction must include an explicit coverage check")

    if errors:
        return refuted_check(
            id=_CLAIM_SCHEMA_ID,
            backend=_BACKEND,
            kind="formal_claim_schema",
            message="formal claim-extraction schema failed exact parsing",
            details=tuple(errors),
        )
    return verified_check(
        id=_CLAIM_SCHEMA_ID,
        backend=_BACKEND,
        kind="formal_claim_schema",
        message="formal claim-extraction schema is well formed",
        details=(f"claims={tuple(ids)}",),
    )


def _dependency_schema_check(lines: tuple[str, ...]) -> CertificationCheck:
    errors: list[str] = []
    declared: set[str] = set()
    edges: list[tuple[str, tuple[str, ...]]] = []

    for line in lines:
        if line.startswith("claim:"):
            atom = _leading_atom(line.removeprefix("claim:"))
            if atom is not None:
                declared.add(atom)
        elif line.startswith("lemma:"):
            atom = _leading_atom(line.removeprefix("lemma:"))
            if atom is not None:
                declared.add(atom)

    for line in lines:
        if not line.startswith("depends_on:"):
            continue
        lhs, sep, rhs = line.removeprefix("depends_on:").strip().partition("<-")
        lhs = lhs.strip()
        deps = _parse_dependency_set(rhs.strip()) if sep == "<-" else None
        if sep != "<-" or _ATOM_RE.fullmatch(lhs) is None or deps is None or not deps:
            errors.append(f"malformed dependency line: {line}")
            continue
        if len(set(deps)) != len(deps):
            errors.append(f"dependency line repeats atoms: {deps}")
        missing = tuple(dep for dep in deps if dep not in declared)
        if missing:
            errors.append(f"dependency line references undeclared atoms: {missing}")
        edges.append((lhs, deps))

    if not declared:
        errors.append("dependency graph requires named claim or lemma atoms")
    if not edges:
        errors.append("dependency graph requires at least one depends_on edge")
    if not any("dependency" in line or "dependency target" in line for line in lines if line.startswith("check:")):
        errors.append("dependency graph must include an explicit dependency check")

    if errors:
        return refuted_check(
            id=_DEPENDENCY_SCHEMA_ID,
            backend=_BACKEND,
            kind="formal_dependency_schema",
            message="formal dependency graph schema failed exact parsing",
            details=tuple(errors),
        )
    return verified_check(
        id=_DEPENDENCY_SCHEMA_ID,
        backend=_BACKEND,
        kind="formal_dependency_schema",
        message="formal dependency graph schema is well formed",
        details=(f"declared={tuple(sorted(declared))}", f"edges={tuple(edges)}"),
    )


def _brace_field(line: str, name: str) -> str | None:
    match = re.search(rf"\b{re.escape(name)}=\{{([^}}]*)\}}", line)
    return match.group(1).strip() if match is not None else None


def _scalar_field(line: str, name: str) -> str | None:
    match = re.search(rf"\b{re.escape(name)}=([^;,\s]+)", line)
    return match.group(1).strip() if match is not None else None


def _has_claim_extraction_surface(lines: tuple[str, ...]) -> bool:
    claim_count = sum(1 for line in lines if line.startswith("claim:"))
    return claim_count >= 2 and any(
        "claims cover" in line for line in lines if line.startswith("check:")
    )


def _has_dependency_graph_surface(lines: tuple[str, ...]) -> bool:
    return (
        any(line.startswith(("claim:", "lemma:")) for line in lines)
        and any(line.startswith("depends_on:") for line in lines)
        and any("dependency" in line for line in lines if line.startswith("check:"))
    )


def _leading_atom(text: str) -> str | None:
    stripped = text.strip()
    match = _ATOM_RE.match(stripped)
    if match is None:
        return None
    return match.group(0)


def _parse_dependency_set(text: str) -> tuple[str, ...] | None:
    match = re.fullmatch(r"\{([^}]*)\}", text.strip())
    if match is None:
        return None
    deps = tuple(part.strip() for part in match.group(1).split(",") if part.strip())
    if not deps or any(_ATOM_RE.fullmatch(dep) is None for dep in deps):
        return None
    return deps


def _parse_variables(text: str | None) -> tuple[tuple[str, str], ...]:
    if text is None:
        return ()
    parsed: list[tuple[str, str]] = []
    for part in (piece.strip() for piece in text.split(",") if piece.strip()):
        name, sep, type_name = part.partition(":")
        if sep != ":":
            return ()
        name = name.strip()
        type_name = type_name.strip()
        if _ATOM_RE.fullmatch(name) is None or _TYPE_RE.fullmatch(type_name) is None:
            return ()
        parsed.append((name, type_name))
    return tuple(parsed)


def _parse_atoms(text: str | None) -> tuple[str, ...] | None:
    if text is None:
        return None
    if not text:
        return ()
    atoms = tuple(part.strip() for part in text.split(",") if part.strip())
    if any(_ATOM_RE.fullmatch(atom) is None for atom in atoms):
        return None
    return atoms
