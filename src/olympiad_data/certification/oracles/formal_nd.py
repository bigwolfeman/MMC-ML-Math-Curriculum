"""Exact natural-deduction schema checks for the proof-machinery band.

Implements the NEW-OP verifier specs from the Stage 24-28 proof-machinery
design (.agents/notes/archived/ai-notes/07-10-2026/Stage-25-28-Proof-Design/TRACES.md, Appendix A):

- ``formal_nd_schema`` (A.4) — eigenvariable freshness against the statement
  string, goal-stack discipline (every opened goal closed exactly once, empty
  stack at qed, no ``answer:`` while goals are open, no escaped
  eigenvariables in ``conclude:``/``answer:`` lines).
- ``formal_contradiction_type`` (A.3) — the typed contradiction tag; schema
  evidence only, never sufficient for a level by itself.
- ``formal_refutation_witness`` / ``formal_witness_check`` (A.5) — the
  witness value is recomputed by exact evaluation of the polynomial template,
  the factor/predicate claim is recomputed, and the witness must be
  constructed before the claim (existential discipline).
- ``formal_unfold_check`` (24.10) — one definition substitution per line,
  recomputed by exact string rewriting of a single occurrence.
- ``formal_rewrite_chain`` (24.4) — every expression on every ``rewrite:``
  line must be polynomial-identical to the declared target (port of the
  rounded-closure 57.2 payload recompute onto the trace surface).

All recomputation is exact (Fraction / int / normalized polynomial); any
claim that cannot be recomputed REFUTES — fail closed.
"""

from __future__ import annotations

import re
from fractions import Fraction

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    verified_check,
)
from olympiad_data.certification.oracles._exact_expr import (
    ExactExprError,
    evaluate,
    expression_variables,
    polynomial,
)
from olympiad_data.certification.oracles._surface import (
    field_int,
    field_raw,
    field_text,
    declared_claim_ids,
)
from olympiad_data.certification.report import CertificationCheck
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.traces.tools import VerificationStatus

_BACKEND = "python-formal-nd"
_ND_SCHEMA_ID = "formal_nd_schema"
_CONTRADICTION_ID = "formal_contradiction_type"
_ATOM = r"[A-Za-z][A-Za-z0-9_]*"


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Certify natural-deduction bookkeeping surfaces exactly."""

    if not trace_report.valid:
        return OracleCertification()

    lines = tuple(step.content.strip() for step in problem.steps)
    checks: list[CertificationCheck] = []
    checks.extend(_nd_schema_checks(lines))
    checks.extend(_contradiction_type_checks(lines))
    checks.extend(_witness_checks(lines))
    checks.extend(_unfold_checks(lines))
    checks.extend(_rewrite_chain_checks(lines))

    if not checks:
        return OracleCertification()
    if any(check.status is VerificationStatus.REFUTED for check in checks):
        return OracleCertification(checks=tuple(checks))
    substantive = [
        check
        for check in checks
        if check.status is VerificationStatus.VERIFIED and check.id != _CONTRADICTION_ID
    ]
    if substantive:
        return OracleCertification(
            checks=tuple(checks),
            achieved_level=CertificationLevel.C2_PROOF_LEAF,
        )
    # A verified contradiction-type tag alone is schema evidence, never a level.
    return OracleCertification(checks=tuple(checks))


# ---------------------------------------------------------------------------
# A.4 formal_nd_schema
# ---------------------------------------------------------------------------

_ND_CLOSE_RE = re.compile(rf"check:\s*nd_close\s+({_ATOM})\b")
_OPEN_GOALS_RE = re.compile(r"open_goals=\{([^}]*)\}")


def _nd_schema_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    if not any(line.startswith(("check: nd_scope", "check: nd_close")) for line in lines):
        return []

    errors: list[str] = []
    statement = _statement_text(lines)
    eigenvariables = _collect_eigenvariables(lines, errors)
    for variable in sorted(eigenvariables):
        if re.search(rf"\b{re.escape(variable)}\b", statement):
            errors.append(f"eigenvariable {variable} occurs in the statement; not fresh")

    open_goals: set[str] = set()
    closed_goals: set[str] = set()
    saw_close = False
    for line in lines:
        if line.startswith("normalize:"):
            target = field_text(line, "target")
            if target is not None:
                open_goals.add(target)
            continue
        if line.startswith("check: nd_scope"):
            declared = _open_goal_ids(line)
            if declared is None:
                errors.append(f"nd_scope line has no parseable open_goals={{...}}: {line}")
                continue
            dropped = open_goals - declared
            if dropped:
                errors.append(
                    f"nd_scope drops open goals {sorted(dropped)} without an nd_close"
                )
            reopened = (declared - open_goals) & closed_goals
            if reopened:
                errors.append(f"goals {sorted(reopened)} are reopened after being closed")
            open_goals = set(declared)
            continue
        if line.startswith("check: nd_close"):
            saw_close = True
            match = _ND_CLOSE_RE.match(line)
            if match is None:
                errors.append(f"nd_close line does not name a goal atom: {line}")
                continue
            goal = match.group(1)
            if field_text(line, "by") is None:
                errors.append(f"nd_close must record a by=<reason> field: {line}")
            declared = _open_goal_ids(line)
            if declared is None:
                errors.append(f"nd_close line has no parseable open_goals={{...}}: {line}")
                continue
            if goal not in open_goals:
                errors.append(f"nd_close closes goal {goal} that is not open")
            else:
                open_goals.discard(goal)
                closed_goals.add(goal)
            if declared != open_goals:
                errors.append(
                    f"nd_close declares open_goals={sorted(declared)} but the recomputed "
                    f"stack is {sorted(open_goals)}"
                )
            continue
        if line.startswith("answer:") and open_goals:
            errors.append(f"answer emitted while goals {sorted(open_goals)} are still open")

    if not saw_close:
        errors.append("nd goal-stack surface has no nd_close line")
    if open_goals:
        errors.append(f"open goals remain at qed: {sorted(open_goals)}")
    for variable in sorted(eigenvariables):
        for line in lines:
            if line.startswith(("conclude:", "answer:")) and re.search(
                rf"\b{re.escape(variable)}\b", line
            ):
                errors.append(f"eigenvariable {variable} escapes into {line!r}")

    if errors:
        return [
            refuted_check(
                id=_ND_SCHEMA_ID,
                backend=_BACKEND,
                kind="formal_nd_schema",
                message="natural-deduction scope/goal-stack audit failed",
                details=tuple(errors),
            )
        ]
    return [
        verified_check(
            id=_ND_SCHEMA_ID,
            backend=_BACKEND,
            kind="formal_nd_schema",
            message="eigenvariable freshness and goal-stack discipline audit passed",
            details=(
                f"eigenvariables={sorted(eigenvariables)}",
                f"closed_goals={sorted(closed_goals)}",
            ),
        )
    ]


def _statement_text(lines: tuple[str, ...]) -> str:
    for line in lines:
        if not line.startswith("given:"):
            continue
        match = re.search(r'statement="([^"]*)"', line)
        return match.group(1) if match is not None else line.removeprefix("given:")
    return ""


# ND introduction/elimination steps historically used the ``legal_transform:``
# op; the canonical trace grammar carries the same machine-checked payload on a
# ``use:`` line. Both prefixes are accepted so the eigenvariable audit is prefix
# agnostic (stages outside the proof_machinery band still emit legal_transform:).
_ND_TACTIC_PREFIXES = ("legal_transform:", "use:")


def _collect_eigenvariables(lines: tuple[str, ...], errors: list[str]) -> set[str]:
    eigenvariables: set[str] = set()
    for line in lines:
        if line.startswith(_ND_TACTIC_PREFIXES) and "forall_intro" in line:
            variable = field_text(line, "eigenvariable")
            if variable is None:
                errors.append(f"forall_intro must name an eigenvariable: {line}")
                continue
            eigenvariables.add(variable)
            fresh = _brace_ids(line, "fresh")
            if fresh is None or variable not in fresh:
                errors.append(f"forall_intro must list the eigenvariable in fresh={{...}}: {line}")
        elif line.startswith(_ND_TACTIC_PREFIXES) and "exists_elim" in line:
            variable = field_text(line, "witness_var")
            if variable is None:
                errors.append(f"exists_elim must name a witness_var: {line}")
                continue
            eigenvariables.add(variable)
        elif line.startswith("check: nd_scope"):
            variable = field_text(line, "eigenvariable")
            if variable is not None:
                eigenvariables.add(variable)
                fresh_in = field_text(line, "fresh_in")
                if fresh_in != "statement":
                    errors.append(f"nd_scope eigenvariable must declare fresh_in=statement: {line}")
    return eigenvariables


def _open_goal_ids(line: str) -> set[str] | None:
    match = _OPEN_GOALS_RE.search(line)
    if match is None:
        return None
    parts = [part.strip() for part in match.group(1).split(",") if part.strip()]
    if any(re.fullmatch(_ATOM, part) is None for part in parts):
        return None
    return set(parts)


def _brace_ids(line: str, key: str) -> set[str] | None:
    match = re.search(rf"\b{re.escape(key)}=\{{([^}}]*)\}}", line)
    if match is None:
        return None
    return {part.strip() for part in match.group(1).split(",") if part.strip()}


# ---------------------------------------------------------------------------
# A.3 formal_contradiction_type
# ---------------------------------------------------------------------------

_CONTRADICTION_RE = re.compile(r"check:\s*contradiction_type=([a-z_]+)")


def _contradiction_type_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    tag_lines = [line for line in lines if _CONTRADICTION_RE.match(line)]
    if not tag_lines:
        return []

    errors: list[str] = []
    if len(tag_lines) > 1:
        errors.append("trace carries more than one contradiction_type line")

    line = tag_lines[0]
    match = _CONTRADICTION_RE.match(line)
    assert match is not None
    tag = match.group(1)
    declared = declared_claim_ids(lines)
    has_raa_discharge = any("raa_discharge" in candidate for candidate in lines)

    if tag == "proof_of_negation":
        discharged = field_text(line, "discharges")
        if discharged is None:
            errors.append(f"proof_of_negation must name discharges=<ID>: {line}")
        elif discharged not in declared:
            errors.append(f"discharged hypothesis {discharged} is not a declared claim atom")
        if has_raa_discharge:
            errors.append("proof_of_negation trace must not carry an raa_discharge line")
    elif tag == "classical_raa":
        assumed = field_text(line, "assumes")
        contradicted = field_text(line, "contradicts")
        if assumed is None or contradicted is None:
            errors.append(f"classical_raa must name assumes=<ID> and contradicts=<ID>: {line}")
        else:
            for atom in (assumed, contradicted):
                if atom not in declared:
                    errors.append(f"referenced atom {atom} is not a declared claim atom")
        if field_text(line, "discharge") != "double_negation":
            errors.append(f"classical_raa must declare discharge=double_negation: {line}")
        if not any(
            candidate.startswith("conclude:") and "by raa_discharge" in candidate
            for candidate in lines
        ):
            errors.append("classical_raa requires a conclude: ... by raa_discharge line")
        if assumed is not None:
            body = _claim_body(lines, assumed)
            if body is None or "assume" not in body.lower():
                errors.append(f"assumed claim {assumed} must be an explicit assumption")
            elif "not(" not in body and "negation" not in body.lower():
                errors.append(f"assumed claim {assumed} carries no negation marker")
    else:
        errors.append(f"unknown contradiction_type value {tag!r}")

    if errors:
        return [
            refuted_check(
                id=_CONTRADICTION_ID,
                backend=_BACKEND,
                kind="formal_contradiction_type",
                message="contradiction typing schema failed exact checks",
                details=tuple(errors),
            )
        ]
    return [
        verified_check(
            id=_CONTRADICTION_ID,
            backend=_BACKEND,
            kind="formal_contradiction_type",
            message=f"contradiction typing {tag} is well formed",
            details=(f"type={tag}",),
        )
    ]


def _claim_body(lines: tuple[str, ...], atom: str) -> str | None:
    for line in lines:
        if not line.startswith("claim:"):
            continue
        payload = line.removeprefix("claim:").strip()
        if re.match(rf"{re.escape(atom)}\b", payload):
            return payload
    return None


# ---------------------------------------------------------------------------
# A.5 formal_refutation_witness / formal_witness_check
# ---------------------------------------------------------------------------

_WITNESS_MODES = {
    "check: witness_refutes": ("formal_refutation_witness", "refutation_witness", False),
    "check: witness_holds": ("formal_witness_check", "existence_witness", True),
}
_PROVE_LEAF_RE = re.compile(rf"prove_leaf:\s+([A-Z][A-Za-z0-9_]*)\s+({_ATOM})\b")
_CONSTRUCT_WITNESS_RE = re.compile(rf"construct:.*\bwitness\b(?:\s+({_ATOM})=([−-]?\d[\d,]*))?")


def _witness_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    checks: list[CertificationCheck] = []
    for index, line in enumerate(lines):
        for prefix, (check_id, leaf_kind, must_hold) in _WITNESS_MODES.items():
            if line.startswith(prefix):
                checks.append(
                    _witness_check(lines, index, line, check_id, leaf_kind, must_hold)
                )
    return checks


def _witness_check(
    lines: tuple[str, ...],
    check_index: int,
    line: str,
    check_id: str,
    leaf_kind: str,
    must_hold: bool,
) -> CertificationCheck:
    errors: list[str] = []
    leaf = _find_witness_leaf(lines, leaf_kind)
    if leaf is None:
        return _witness_refuted(
            check_id, [f"no prove_leaf: <ID> {leaf_kind} line binds this witness check"]
        )
    leaf_id, leaf_line = leaf

    template = field_raw(leaf_line, "poly")
    witness = field_int(leaf_line, "witness")
    value = field_int(leaf_line, "value")
    if template is None or witness is None or value is None:
        return _witness_refuted(
            check_id,
            [f"witness leaf must carry poly=, witness= and value= fields: {leaf_line}"],
        )

    try:
        variables = expression_variables(template)
        if len(variables) > 1:
            raise ExactExprError(f"witness template must have at most one variable, got {variables}")
        env = {variables[0]: Fraction(witness)} if variables else {}
        recomputed = evaluate(template, env)
    except ExactExprError as exc:
        return _witness_refuted(check_id, [f"witness template failed exact evaluation: {exc}"])
    if recomputed != Fraction(value):
        errors.append(
            f"poly({witness}) recomputes to {recomputed}, leaf claims value={value}"
        )

    check_value = field_int(line, "value")
    if check_value is not None and check_value != value:
        errors.append(f"check line value={check_value} disagrees with leaf value={value}")

    construct = _construct_witness(lines)
    if construct is not None:
        construct_index, construct_var, construct_value = construct
        if construct_value is not None and construct_value != witness:
            errors.append(
                f"constructed witness {construct_var}={construct_value} disagrees "
                f"with leaf witness={witness}"
            )
        if construct_index > check_index:
            errors.append("witness must be constructed before the witness claim line")
    elif must_hold:
        errors.append("existential witness must be produced by a construct: witness line")

    errors.extend(_witness_predicate_errors(line, leaf_line, value, must_hold))
    if errors:
        return _witness_refuted(check_id, errors)
    return verified_check(
        id=check_id,
        backend=_BACKEND,
        kind=check_id,
        message=f"witness value and predicate recomputed exactly ({leaf_kind})",
        details=(
            f"witness={witness}",
            f"value={value}",
            f"certifies_leaf={leaf_id}",
        ),
    )


def _witness_predicate_errors(
    line: str,
    leaf_line: str,
    value: int,
    must_hold: bool,
) -> list[str]:
    errors: list[str] = []
    factor = field_int(line, "factor")
    leaf_factor = field_int(leaf_line, "factor")
    if factor is not None or leaf_factor is not None:
        if factor is not None and leaf_factor is not None and factor != leaf_factor:
            errors.append(f"check factor={factor} disagrees with leaf factor={leaf_factor}")
        factor = factor if factor is not None else leaf_factor
        cofactor = field_int(line, "cofactor")
        if cofactor is None:
            errors.append("factor certificate requires a cofactor= field on the check line")
        else:
            assert factor is not None
            if factor * cofactor != value:
                errors.append(f"{factor}*{cofactor}={factor * cofactor} != value={value}")
            if not 1 < factor < value:
                errors.append(f"factor must satisfy 1 < factor < value, got factor={factor}")
        for flag in ("factor_gt_1", "factor_lt_value"):
            if re.search(rf"\b{flag}=(?!true\b)", line):
                errors.append(f"{flag} must be true for a factor certificate")
        return errors

    predicate = field_text(line, "predicate")
    if predicate is None:
        errors.append("witness check carries no factor certificate and no predicate= field")
        return errors
    if predicate == "less_than":
        bound = field_int(line, "bound")
        if bound is None:
            errors.append("predicate=less_than requires bound=")
            return errors
        holds = value < bound
    elif predicate == "divisible_by":
        divisor = field_int(line, "divisor")
        if divisor is None or divisor == 0:
            errors.append("predicate=divisible_by requires a nonzero divisor=")
            return errors
        holds = value % divisor == 0
    elif predicate == "even":
        holds = value % 2 == 0
    elif predicate == "positive":
        holds = value > 0
    else:
        errors.append(f"unsupported witness predicate {predicate!r}")
        return errors
    if must_hold and not holds:
        errors.append(f"predicate {predicate} recomputes false at value={value}")
    if not must_hold and holds:
        errors.append(
            f"predicate {predicate} recomputes true at value={value}; witness refutes nothing"
        )
    return errors


def _find_witness_leaf(lines: tuple[str, ...], leaf_kind: str) -> tuple[str, str] | None:
    for line in lines:
        match = _PROVE_LEAF_RE.match(line)
        if match is not None and match.group(2) == leaf_kind:
            return match.group(1), line
    return None


def _construct_witness(lines: tuple[str, ...]) -> tuple[int, str | None, int | None] | None:
    for index, line in enumerate(lines):
        if not line.startswith("construct:"):
            continue
        match = _CONSTRUCT_WITNESS_RE.match(line)
        if match is not None:
            value = match.group(2)
            parsed = int(value.replace(",", "").replace("−", "-")) if value else None
            return index, match.group(1), parsed
    return None


def _witness_refuted(check_id: str, errors: list[str]) -> CertificationCheck:
    return refuted_check(
        id=check_id,
        backend=_BACKEND,
        kind=check_id,
        message="witness certificate failed exact recomputation",
        details=tuple(errors),
    )


# ---------------------------------------------------------------------------
# 24.10 formal_unfold_check
# ---------------------------------------------------------------------------

_DEF_RE = re.compile(rf"def\s+({_ATOM})\(({_ATOM})\)\s*:=\s*([^;]+)")
_SUBSTITUTE_RE = re.compile(rf"substitute:\s*(unfold|fold)\s+({_ATOM})\s*:\s*(.+?)\s*->\s*(.+)$")


def _unfold_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    check_line = next((line for line in lines if line.startswith("check: unfold_chain")), None)
    if check_line is None:
        return []

    errors: list[str] = []
    definitions: dict[str, tuple[str, str]] = {}
    for line in lines:
        if line.startswith("given:"):
            for match in _DEF_RE.finditer(line):
                definitions[match.group(1)] = (match.group(2), match.group(3).strip())

    name = field_text(check_line, "def")
    steps = field_int(check_line, "steps")
    if name is None or steps is None:
        errors.append(f"unfold_chain requires def=<name> and steps=<n>: {check_line}")
        return [_unfold_refuted(errors)]
    if name not in definitions:
        errors.append(f"definition {name} is not declared with def {name}(<var>) := <body>")
        return [_unfold_refuted(errors)]
    param, body = definitions[name]

    substitutions = [
        match
        for line in lines
        if (match := _SUBSTITUTE_RE.match(line)) is not None and match.group(2) == name
    ]
    if len(substitutions) != steps:
        errors.append(
            f"unfold_chain claims steps={steps} but the trace has {len(substitutions)} "
            f"substitute lines for {name}"
        )
    if not substitutions:
        errors.append(f"unfold_chain has no substitute: unfold/fold {name}: lines")

    for match in substitutions:
        direction, _name, before, after = match.groups()
        source, target = (before, after) if direction == "unfold" else (after, before)
        if not _one_unfold_matches(source, target, name, param, body):
            errors.append(
                f"{direction} step is not a single {name} substitution: "
                f"{before.strip()} -> {after.strip()}"
            )

    if errors:
        return [_unfold_refuted(errors)]
    return [
        verified_check(
            id="formal_unfold_check",
            backend=_BACKEND,
            kind="formal_unfold_check",
            message="definition unfold/fold chain recomputed with one substitution per line",
            details=(f"def={name}({param}):={body}", f"steps={steps}"),
        )
    ]


def _one_unfold_matches(source: str, target: str, name: str, param: str, body: str) -> bool:
    normalized_target = _normalize_ws(target)
    for start, end, argument in _call_occurrences(source, name):
        replacement = re.sub(rf"\b{re.escape(param)}\b", argument, body)
        candidate = source[:start] + replacement + source[end:]
        if _normalize_ws(candidate) == normalized_target:
            return True
    return False


def _call_occurrences(text: str, name: str) -> list[tuple[int, int, str]]:
    occurrences: list[tuple[int, int, str]] = []
    for match in re.finditer(rf"\b{re.escape(name)}\(", text):
        depth = 1
        position = match.end()
        while position < len(text) and depth:
            if text[position] == "(":
                depth += 1
            elif text[position] == ")":
                depth -= 1
            position += 1
        if depth == 0:
            occurrences.append((match.start(), position, text[match.end() : position - 1]))
    return occurrences


def _normalize_ws(text: str) -> str:
    return " ".join(text.split())


def _unfold_refuted(errors: list[str]) -> CertificationCheck:
    return refuted_check(
        id="formal_unfold_check",
        backend=_BACKEND,
        kind="formal_unfold_check",
        message="definition unfold chain failed exact recomputation",
        details=tuple(errors),
    )


# ---------------------------------------------------------------------------
# 24.4 formal_rewrite_chain
# ---------------------------------------------------------------------------


def _rewrite_chain_checks(lines: tuple[str, ...]) -> list[CertificationCheck]:
    check_line = next((line for line in lines if line.startswith("check: rewrite_chain")), None)
    if check_line is None:
        return []

    errors: list[str] = []
    target_match = re.search(r"target=([^;]+)", check_line)
    if target_match is None:
        return [_rewrite_refuted([f"rewrite_chain requires target=<expr>: {check_line}"])]
    target_text = target_match.group(1).strip()

    rewrites = [line.removeprefix("rewrite:").strip() for line in lines if line.startswith("rewrite:")]
    if not rewrites:
        errors.append("rewrite_chain has no rewrite: lines")
    steps = field_int(check_line, "steps")
    if steps is not None and steps != len(rewrites):
        errors.append(f"rewrite_chain claims steps={steps} but the trace has {len(rewrites)}")

    try:
        target_poly = polynomial(target_text)
    except ExactExprError as exc:
        return [_rewrite_refuted(errors + [f"target failed polynomial normalization: {exc}"])]

    for body in rewrites:
        for expression in _split_top_level_eq(body):
            try:
                if polynomial(expression) != target_poly:
                    errors.append(
                        f"rewrite edge {expression!r} is not polynomial-identical "
                        f"to target {target_text!r}"
                    )
            except ExactExprError as exc:
                errors.append(f"rewrite edge {expression!r} failed normalization: {exc}")

    if errors:
        return [_rewrite_refuted(errors)]
    return [
        verified_check(
            id="formal_rewrite_chain",
            backend=_BACKEND,
            kind="formal_rewrite_chain",
            message="every rewrite edge normalizes to the declared target polynomial",
            details=(f"target={target_text}", f"steps={len(rewrites)}"),
        )
    ]


def _split_top_level_eq(text: str) -> list[str]:
    parts: list[str] = []
    depth = 0
    current: list[str] = []
    for char in text:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        if char == "=" and depth == 0:
            parts.append("".join(current).strip())
            current = []
            continue
        current.append(char)
    parts.append("".join(current).strip())
    return [part for part in parts if part]


def _rewrite_refuted(errors: list[str]) -> CertificationCheck:
    return refuted_check(
        id="formal_rewrite_chain",
        backend=_BACKEND,
        kind="formal_rewrite_chain",
        message="rewrite chain failed exact polynomial recomputation",
        details=tuple(errors),
    )
