"""Exact theorem-precondition and dependency-repair certification oracle."""

from __future__ import annotations

import re
from dataclasses import dataclass

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    verified_check,
)
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.traces.tools import VerificationStatus


_BACKEND = "python_exact"
_ATOM_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]*")


@dataclass(frozen=True, slots=True)
class _PreconditionUse:
    check_id: str
    theorem: str
    required: frozenset[str]
    known: frozenset[str]
    role: str | None
    repair_leaf: str | None
    line_index: int


@dataclass(frozen=True, slots=True)
class _RejectedTheorem:
    reject_id: str
    theorem: str
    required: frozenset[str]
    known: frozenset[str]
    missing_preconditions: frozenset[str]
    line_index: int


@dataclass(frozen=True, slots=True)
class _RepairLeaf:
    leaf_id: str
    supplies: frozenset[str]
    line_index: int


@dataclass(frozen=True, slots=True)
class _TheoremUse:
    theorem: str
    check_id: str
    line_index: int


@dataclass(frozen=True, slots=True)
class _ProofLeaf:
    leaf_id: str
    text: str
    line_index: int


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Certify parseable theorem precondition ledgers, fail-closed."""

    if not trace_report.valid:
        return OracleCertification()

    lines = tuple(step.content.strip() for step in problem.steps)
    preconditions, precondition_errors = _parse_precondition_uses(lines)
    rejected, reject_errors = _parse_rejected_theorems(lines)
    repairs = _parse_repair_leaves(lines)
    theorem_uses = _parse_theorem_uses(lines)
    proof_leaves = _parse_proof_leaves(lines)
    dependencies = _parse_dependencies(lines)

    checks = []
    checks.extend(
        _precondition_checks(
            preconditions,
            repairs,
            theorem_uses,
            parse_errors=precondition_errors,
        )
    )
    rejection = _distractor_rejection_check(
        preconditions,
        rejected,
        repairs,
        theorem_uses,
        parse_errors=reject_errors,
        certified_leaf_id=_distractor_rejection_leaf_id(proof_leaves),
    )
    if rejection is not None:
        checks.append(rejection)
    repair = _dependency_repair_check(
        preconditions,
        repairs,
        theorem_uses,
        certified_leaf_id=_dependency_repair_leaf_id(
            preconditions,
            proof_leaves,
            dependencies,
        ),
    )
    if repair is not None:
        checks.append(repair)

    achieved = (
        CertificationLevel.C2_PROOF_LEAF
        if checks and all(check.status is VerificationStatus.VERIFIED for check in checks)
        else None
    )
    return OracleCertification(checks=tuple(checks), achieved_level=achieved)


def _parse_precondition_uses(lines: tuple[str, ...]) -> tuple[tuple[_PreconditionUse, ...], tuple[str, ...]]:
    parsed: list[_PreconditionUse] = []
    errors: list[str] = []
    for index, line in enumerate(lines):
        if not line.startswith("precondition_check:") or "theorem=" not in line:
            continue
        check_id = _field(line, "id") or f"precondition_{index}"
        theorem = _field(line, "theorem")
        required = _set_field(line, "required")
        known = _set_field(line, "known")
        if theorem is None or required is None or known is None:
            errors.append(
                f"line {index}: theorem precondition check must include theorem, required={{...}}, known={{...}}"
            )
            continue
        parsed.append(
            _PreconditionUse(
                check_id=check_id,
                theorem=theorem,
                required=frozenset(required),
                known=frozenset(known),
                role=_field(line, "role"),
                repair_leaf=_field(line, "repair_leaf"),
                line_index=index,
            )
        )
    return tuple(parsed), tuple(errors)


def _parse_rejected_theorems(lines: tuple[str, ...]) -> tuple[tuple[_RejectedTheorem, ...], tuple[str, ...]]:
    parsed: list[_RejectedTheorem] = []
    errors: list[str] = []
    for index, line in enumerate(lines):
        if not line.startswith("reject:") or "theorem=" not in line:
            continue
        reject_id = _field(line, "id")
        theorem = _field(line, "theorem")
        required = _set_field(line, "required")
        known = _set_field(line, "known")
        missing = _set_field(line, "missing_preconditions")
        if reject_id is None or theorem is None or required is None or known is None or missing is None:
            errors.append(
                f"line {index}: theorem rejection must include id, theorem, required={{...}}, known={{...}}, missing_preconditions={{...}}"
            )
            continue
        parsed.append(
            _RejectedTheorem(
                reject_id=reject_id,
                theorem=theorem,
                required=frozenset(required),
                known=frozenset(known),
                missing_preconditions=frozenset(missing),
                line_index=index,
            )
        )
    return tuple(parsed), tuple(errors)


def _parse_repair_leaves(lines: tuple[str, ...]) -> dict[str, _RepairLeaf]:
    repairs: dict[str, _RepairLeaf] = {}
    for index, line in enumerate(lines):
        if "repair_leaf" not in line and "inserted_lemma" not in line:
            continue
        leaf_id = _line_node_id(line) or _field(line, "id")
        supplies = _set_field(line, "supplies")
        if leaf_id is None or supplies is None:
            continue
        repairs[leaf_id] = _RepairLeaf(
            leaf_id=leaf_id,
            supplies=frozenset(supplies),
            line_index=index,
        )
    return repairs


def _parse_theorem_uses(lines: tuple[str, ...]) -> tuple[_TheoremUse, ...]:
    uses: list[_TheoremUse] = []
    for index, line in enumerate(lines):
        if not line.startswith(("use_theorem:", "theorem:", "apply_theorem:")):
            continue
        theorem = _field(line, "theorem")
        check_id = _field(line, "check")
        if theorem is None or check_id is None:
            continue
        uses.append(_TheoremUse(theorem=theorem, check_id=check_id, line_index=index))
    return tuple(uses)


def _parse_proof_leaves(lines: tuple[str, ...]) -> tuple[_ProofLeaf, ...]:
    leaves: list[_ProofLeaf] = []
    for index, line in enumerate(lines):
        if not line.startswith(("lemma:", "prove_leaf:")):
            continue
        leaf_id = _line_node_id(line)
        if leaf_id is None:
            continue
        leaves.append(_ProofLeaf(leaf_id=leaf_id, text=line, line_index=index))
    return tuple(leaves)


def _parse_dependencies(lines: tuple[str, ...]) -> dict[str, frozenset[str]]:
    dependencies: dict[str, frozenset[str]] = {}
    for line in lines:
        if not line.startswith("depends_on:"):
            continue
        match = re.match(r"depends_on:\s+([A-Z][A-Za-z0-9_]*)\s+<-\s+\{([^}]*)\}", line)
        if match is None:
            continue
        deps_text = match.group(2).strip()
        if not deps_text:
            dependencies[match.group(1)] = frozenset()
            continue
        deps = tuple(part.strip() for part in deps_text.split(","))
        if any(_ATOM_RE.fullmatch(dep) is None for dep in deps):
            continue
        dependencies[match.group(1)] = frozenset(deps)
    return dependencies


def _precondition_checks(
    preconditions: tuple[_PreconditionUse, ...],
    repairs: dict[str, _RepairLeaf],
    theorem_uses: tuple[_TheoremUse, ...],
    *,
    parse_errors: tuple[str, ...],
):
    if not preconditions and not parse_errors:
        return ()

    errors = list(parse_errors)
    details: list[str] = []
    for use in preconditions:
        known = _effective_known(use, repairs, theorem_uses)
        missing = sorted(use.required - known)
        if missing:
            errors.append(
                f"{use.check_id}: theorem {use.theorem} missing required preconditions {missing}"
            )
            continue
        details.append(
            f"{use.check_id}:{use.theorem} required={sorted(use.required)} known={sorted(known)}"
        )

    if errors:
        return (
            refuted_check(
                id="theorem_preconditions",
                backend=_BACKEND,
                kind="theorem_preconditions",
                message="theorem precondition ledger failed exact subset checks",
                details=tuple(errors),
            ),
        )
    return (
        verified_check(
            id="theorem_preconditions",
            backend=_BACKEND,
            kind="theorem_preconditions",
            message="all theorem uses have required preconditions available before use",
            details=tuple(details),
        ),
    )


def _distractor_rejection_check(
    preconditions: tuple[_PreconditionUse, ...],
    rejected: tuple[_RejectedTheorem, ...],
    repairs: dict[str, _RepairLeaf],
    theorem_uses: tuple[_TheoremUse, ...],
    *,
    parse_errors: tuple[str, ...],
    certified_leaf_id: str | None,
):
    if not rejected and not parse_errors:
        return None

    errors = list(parse_errors)
    accepted = [use for use in preconditions if use.role == "accepted"]
    if not accepted:
        errors.append("theorem distractor rejection requires an accepted precondition_check with role=accepted")

    for use in accepted:
        missing = sorted(use.required - _effective_known(use, repairs, theorem_uses))
        if missing:
            errors.append(
                f"{use.check_id}: accepted theorem {use.theorem} lacks preconditions {missing}"
            )

    for reject in rejected:
        expected_missing = reject.required - reject.known
        if not expected_missing:
            errors.append(f"{reject.reject_id}: rejected theorem {reject.theorem} has no missing precondition")
        if reject.missing_preconditions != expected_missing:
            errors.append(
                f"{reject.reject_id}: missing_preconditions={sorted(reject.missing_preconditions)} "
                f"does not match required-known={sorted(expected_missing)}"
            )

    if errors:
        return refuted_check(
            id="theorem_distractor_rejection",
            backend=_BACKEND,
            kind="theorem_distractor_rejection",
            message="theorem distractor rejection failed exact precondition checks",
            details=tuple(errors),
        )

    return verified_check(
        id="theorem_distractor_rejection",
        backend=_BACKEND,
        kind="theorem_distractor_rejection",
        message="rejected theorem has a parseable missing-precondition reason and accepted theorem is admissible",
        details=tuple(
            _certified_leaf_details(certified_leaf_id)
            +
            [f"accepted:{use.check_id}:{use.theorem}" for use in accepted]
            + [
                f"rejected:{reject.reject_id}:{reject.theorem}:missing={sorted(reject.missing_preconditions)}"
                for reject in rejected
            ]
        ),
    )


def _dependency_repair_check(
    preconditions: tuple[_PreconditionUse, ...],
    repairs: dict[str, _RepairLeaf],
    theorem_uses: tuple[_TheoremUse, ...],
    *,
    certified_leaf_id: str | None,
):
    repaired = [use for use in preconditions if use.repair_leaf is not None]
    if not repaired and not repairs:
        return None

    errors: list[str] = []
    details: list[str] = []
    for use in repaired:
        missing_before_repair = use.required - use.known
        if not missing_before_repair:
            errors.append(f"{use.check_id}: repair_leaf is present but no precondition is missing before repair")
            continue
        repair = repairs.get(use.repair_leaf or "")
        if repair is None:
            errors.append(f"{use.check_id}: repair_leaf {use.repair_leaf!r} is not declared")
            continue
        uncovered = sorted(missing_before_repair - repair.supplies)
        if uncovered:
            errors.append(
                f"{use.check_id}: repair_leaf {repair.leaf_id} does not supply missing preconditions {uncovered}"
            )
            continue
        theorem_use = _theorem_use_for_check(use, theorem_uses)
        if theorem_use is None:
            errors.append(f"{use.check_id}: no theorem use cites this repaired precondition check")
            continue
        if repair.line_index >= theorem_use.line_index:
            errors.append(
                f"{use.check_id}: repair_leaf {repair.leaf_id} appears after theorem use"
            )
            continue
        details.append(
            f"{use.check_id}:{use.theorem} repaired_by={repair.leaf_id} supplies={sorted(repair.supplies)}"
        )

    unused_repairs = sorted(set(repairs) - {use.repair_leaf for use in repaired})
    if unused_repairs:
        errors.append(f"repair leaves are declared but not cited by a precondition check: {unused_repairs}")

    if errors:
        return refuted_check(
            id="theorem_dependency_repair",
            backend=_BACKEND,
            kind="theorem_dependency_repair",
            message="theorem dependency repair failed exact repair-before-use checks",
            details=tuple(errors),
        )

    return verified_check(
        id="theorem_dependency_repair",
        backend=_BACKEND,
        kind="theorem_dependency_repair",
        message="repair leaf supplies the missing theorem precondition before theorem use",
        details=tuple(_certified_leaf_details(certified_leaf_id) + details),
    )


def _distractor_rejection_leaf_id(proof_leaves: tuple[_ProofLeaf, ...]) -> str | None:
    candidates = tuple(
        leaf.leaf_id
        for leaf in proof_leaves
        if _has_all_words(leaf.text, ("theorem",))
        and _has_any_word(leaf.text, ("distractor", "reject", "rejected"))
    )
    return candidates[0] if len(candidates) == 1 else None


def _dependency_repair_leaf_id(
    preconditions: tuple[_PreconditionUse, ...],
    proof_leaves: tuple[_ProofLeaf, ...],
    dependencies: dict[str, frozenset[str]],
) -> str | None:
    repair_leaf_ids = frozenset(
        use.repair_leaf
        for use in preconditions
        if use.repair_leaf is not None
    )
    if not repair_leaf_ids:
        return None

    dependency_candidates = tuple(
        leaf.leaf_id
        for leaf in proof_leaves
        if dependencies.get(leaf.leaf_id, frozenset()) & repair_leaf_ids
    )
    if len(dependency_candidates) == 1:
        return dependency_candidates[0]

    text_candidates = tuple(
        leaf.leaf_id
        for leaf in proof_leaves
        if _has_all_words(leaf.text, ("theorem",))
        and _has_any_word(leaf.text, ("repair", "inserted", "missing"))
    )
    return text_candidates[0] if len(text_candidates) == 1 else None


def _has_all_words(text: str, words: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return all(word in lowered for word in words)


def _has_any_word(text: str, words: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(word in lowered for word in words)


def _certified_leaf_details(leaf_id: str | None) -> list[str]:
    return [f"certifies_leaf={leaf_id}"] if leaf_id is not None else []


def _effective_known(
    use: _PreconditionUse,
    repairs: dict[str, _RepairLeaf],
    theorem_uses: tuple[_TheoremUse, ...],
) -> frozenset[str]:
    if use.repair_leaf is None:
        return use.known
    repair = repairs.get(use.repair_leaf)
    theorem_use = _theorem_use_for_check(use, theorem_uses)
    if repair is None or theorem_use is None or repair.line_index >= theorem_use.line_index:
        return use.known
    return frozenset(set(use.known) | set(repair.supplies))


def _theorem_use_for_check(
    use: _PreconditionUse,
    theorem_uses: tuple[_TheoremUse, ...],
) -> _TheoremUse | None:
    for theorem_use in theorem_uses:
        if theorem_use.check_id == use.check_id and theorem_use.theorem == use.theorem:
            return theorem_use
    return None


def _field(line: str, name: str) -> str | None:
    match = re.search(rf"\b{re.escape(name)}=([A-Za-z][A-Za-z0-9_]*)\b", line)
    return match.group(1) if match is not None else None


def _set_field(line: str, name: str) -> frozenset[str] | None:
    match = re.search(rf"\b{re.escape(name)}=\{{([^}}]*)\}}", line)
    if match is None:
        return None
    text = match.group(1).strip()
    if not text:
        return frozenset()
    atoms = tuple(part.strip() for part in text.split(","))
    if any(_ATOM_RE.fullmatch(atom) is None for atom in atoms):
        return None
    return frozenset(atoms)


def _line_node_id(line: str) -> str | None:
    match = re.match(
        r"(?:claim|lemma|prove_leaf):\s+([A-Z][A-Za-z0-9_]*)\b",
        line,
    )
    return match.group(1) if match is not None else None
