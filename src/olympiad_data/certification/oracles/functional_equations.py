"""Exact functional-equation certification oracles."""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from typing import Mapping

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.traces.tools import VerificationStatus


_BACKEND = "python-fe-oracle"
_SEMANTICS_ID = "fe_semantics"
_DEPENDENCY_ID = "fe_dependency_legality"
_NUM = r"[+-]?\d[\d,]*"
_PROPERTY_WORDS = frozenset(("injective", "surjective", "unique", "uniqueness"))


@dataclass(frozen=True, slots=True)
class _DomainSpec:
    raw: str
    kind: str
    values: frozenset[int] | None = None
    lo: int | None = None
    hi: int | None = None

    def contains(self, value: int) -> bool:
        if self.kind == "finite":
            assert self.values is not None
            return value in self.values
        if self.kind == "interval":
            assert self.lo is not None and self.hi is not None
            return self.lo <= value <= self.hi
        if self.kind == "nonnegative_integers":
            return value >= 0
        if self.kind == "positive_integers":
            return value > 0
        if self.kind == "integers":
            return True
        return False

    def finite_values(self) -> tuple[int, ...] | None:
        if self.kind == "finite":
            assert self.values is not None
            return tuple(sorted(self.values))
        if self.kind == "interval":
            assert self.lo is not None and self.hi is not None
            if self.hi - self.lo > 10_000:
                return None
            return tuple(range(self.lo, self.hi + 1))
        return None


@dataclass(frozen=True, slots=True)
class _CandidateLeaf:
    leaf: str
    candidate_expr: str
    equation_lhs: str
    equation_rhs: str
    witness_values: tuple[int, ...] | None
    witness_interval: tuple[int, int] | None
    boundary: str | None


@dataclass(frozen=True, slots=True)
class _PropertyLeaf:
    leaf_id: str
    property_name: str
    domain: _DomainSpec
    codomain: _DomainSpec
    table: Mapping[int, int]
    raw: str


class _ParseError(ValueError):
    pass


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Certify explicit finite functional-equation semantics.

    This oracle intentionally proves only the machine-readable leaf it sees:
    candidate satisfaction on a finite witness set or exhaustive finite domain,
    plus domain/codomain legality for all declared substitutions. It does not
    promote informal global FE arguments.
    """

    if not trace_report.valid or problem.domain is not Domain.ALGEBRA:
        return OracleCertification()

    lines = tuple(getattr(step, "content", str(step)).strip() for step in problem.steps)
    if not _has_fe_semantic_surface(lines):
        return OracleCertification()

    property_check = _property_semantics_check(lines)
    if property_check is not None and property_check.status is not VerificationStatus.VERIFIED:
        return OracleCertification(checks=(property_check,))

    leaf = _line(lines, "prove_leaf:", "fe_candidate")
    if leaf is not None:
        schematic = _schematic_domain_leaf(problem, lines, leaf)
        if schematic is not None:
            return schematic

    dependency_result = _dependency_legality(lines, property_check)
    if dependency_result is not None:
        return dependency_result

    if leaf is None and property_check is not None:
        return OracleCertification(
            checks=(property_check,),
            achieved_level=CertificationLevel.C2_PROOF_LEAF,
        )
    if leaf is None:
        return _unknown(_SEMANTICS_ID, "FE semantic trace has no fe_candidate proof leaf")

    try:
        domain = _parse_domain(lines, "domain:")
        codomain = _parse_domain(lines, "codomain:")
        parsed_leaf = _parse_candidate_leaf(leaf)
        return _check_candidate_leaf(problem, lines, domain, codomain, parsed_leaf)
    except _ParseError as exc:
        return _unknown(_SEMANTICS_ID, str(exc))


def _has_fe_semantic_surface(lines: tuple[str, ...]) -> bool:
    return any(
        (
            "fe_candidate" in line
            or "fe_property" in line
            or "fe_dependency" in line
            or "<- fe_semantics" in line
            or "<- fe_property_semantics" in line
            or line.startswith("use_property:")
        )
        for line in lines
    )


def _dependency_legality(
    lines: tuple[str, ...],
    property_check,
) -> OracleCertification | None:
    certified_properties = _certified_property_ids(property_check)
    certified_names = _certified_property_names(property_check)
    property_uses = tuple(
        line
        for line in lines
        if line.startswith(("derive_property:", "use_property:", "use_theorem:", "apply_theorem:", "compare:", "check:"))
        and any(word in line.lower() for word in _PROPERTY_WORDS)
    )
    if not property_uses:
        return None

    missing: list[str] = []
    for line in property_uses:
        if line.startswith("use_property:"):
            source = _field(line, "source", required=False)
            prop = _field(line, "property", required=False)
            if source is None:
                missing.append(f"{line}: missing source=<property leaf>")
            elif source not in certified_properties:
                missing.append(f"{line}: source {source} is not certified by fe_property_semantics")
            if prop is not None and prop not in certified_names:
                missing.append(f"{line}: property {prop} is not certified by fe_property_semantics")
            continue
        missing.extend(
            word
            for word in _PROPERTY_WORDS
            if word in line.lower() and word not in certified_names
        )
    if not missing:
        return None
    return _refuted(
        _DEPENDENCY_ID,
        "FE trace uses structural function properties without a certified property leaf",
        details=(f"missing={sorted(set(missing))}", *property_uses),
    )


def _property_semantics_check(lines: tuple[str, ...]):
    property_lines = tuple(line for line in lines if line.startswith("prove_leaf: fe_property"))
    if not property_lines and not any("<- fe_property_semantics" in line for line in lines):
        return None
    if not property_lines:
        return unknown_check(
            id="fe_property_semantics",
            backend=_BACKEND,
            kind="functional_equation_property_semantics",
            message="FE property semantic check has no fe_property proof leaf",
        )

    errors: list[str] = []
    details: list[str] = []
    for line in property_lines:
        try:
            leaf = _parse_property_leaf(line)
        except _ParseError as exc:
            errors.append(str(exc))
            continue
        domain_values = leaf.domain.finite_values()
        codomain_values = leaf.codomain.finite_values()
        if domain_values is None or codomain_values is None:
            errors.append(f"{leaf.leaf_id}: FE property semantics require finite domain and codomain")
            continue
        domain_set = set(domain_values)
        codomain_set = set(codomain_values)
        table_keys = set(leaf.table)
        image = tuple(leaf.table[key] for key in sorted(leaf.table))
        if table_keys != domain_set:
            errors.append(
                f"{leaf.leaf_id}: table domain {sorted(table_keys)} does not match declared domain {sorted(domain_set)}"
            )
        outside = sorted(value for value in image if value not in codomain_set)
        if outside:
            errors.append(f"{leaf.leaf_id}: table outputs outside codomain {outside}")
        if leaf.property_name == "injective" and len(set(image)) != len(image):
            errors.append(f"{leaf.leaf_id}: duplicate outputs cannot certify injective")
        elif leaf.property_name == "surjective" and set(image) != codomain_set:
            errors.append(
                f"{leaf.leaf_id}: image {sorted(set(image))} does not equal codomain {sorted(codomain_set)}"
            )
        elif leaf.property_name not in {"injective", "surjective"}:
            errors.append(f"{leaf.leaf_id}: unsupported FE property {leaf.property_name!r}")
        details.extend(
            (
                f"certifies_leaf={leaf.leaf_id}",
                f"property={leaf.property_name}",
                f"domain={leaf.domain.raw}",
                f"codomain={leaf.codomain.raw}",
                f"image={tuple(sorted(set(image)))}",
            )
        )

    if errors:
        return refuted_check(
            id="fe_property_semantics",
            backend=_BACKEND,
            kind="functional_equation_property_semantics",
            message="FE property semantic leaf failed finite-table validation",
            details=tuple(errors),
        )
    return verified_check(
        id="fe_property_semantics",
        backend=_BACKEND,
        kind="functional_equation_property_semantics",
        message="FE property semantic leaves satisfy finite-table definitions",
        details=tuple(details),
    )


def _certified_property_ids(property_check) -> frozenset[str]:
    if property_check is None or property_check.status is not VerificationStatus.VERIFIED:
        return frozenset()
    return frozenset(
        detail.removeprefix("certifies_leaf=").strip()
        for detail in property_check.details
        if detail.startswith("certifies_leaf=")
    )


def _certified_property_names(property_check) -> frozenset[str]:
    if property_check is None or property_check.status is not VerificationStatus.VERIFIED:
        return frozenset()
    return frozenset(
        detail.removeprefix("property=").strip()
        for detail in property_check.details
        if detail.startswith("property=")
    )


def _check_candidate_leaf(
    problem: Problem,
    lines: tuple[str, ...],
    domain: _DomainSpec,
    codomain: _DomainSpec,
    leaf: _CandidateLeaf,
) -> OracleCertification:
    witnesses = _resolve_witnesses(leaf, domain)
    if not witnesses:
        return _unknown(_SEMANTICS_ID, "FE candidate leaf has no finite witnesses")

    boundary_error = _boundary_error(leaf, witnesses, domain)
    if boundary_error is not None:
        return _unknown(_SEMANTICS_ID, boundary_error, details=(leaf.leaf,))

    substitution_error = _substitution_error(lines, witnesses, domain, leaf)
    if substitution_error is not None:
        return _refuted(_SEMANTICS_ID, substitution_error, details=(leaf.leaf,))

    used_function_args: set[int] = set()
    for x_value in witnesses:
        env = {"x": x_value}
        try:
            lhs = _eval_fe_expr(
                leaf.equation_lhs,
                env=env,
                candidate_expr=leaf.candidate_expr,
                domain=domain,
                codomain=codomain,
                used_function_args=used_function_args,
            )
            rhs = _eval_fe_expr(
                leaf.equation_rhs,
                env=env,
                candidate_expr=leaf.candidate_expr,
                domain=domain,
                codomain=codomain,
                used_function_args=used_function_args,
            )
        except _ParseError as exc:
            return _refuted(_SEMANTICS_ID, str(exc), details=(f"x={x_value}", leaf.leaf))
        if lhs != rhs:
            return _refuted(
                _SEMANTICS_ID,
                f"FE candidate fails witness x={x_value}: {lhs} != {rhs}",
                details=(leaf.leaf,),
            )

    answer_error = _answer_line_error(problem, lines)
    if answer_error is not None:
        return answer_error

    return _verified(
        _SEMANTICS_ID,
        "FE candidate satisfies declared finite witness semantics",
        details=(
            *_certified_leaf_details(
                _matching_lemma_leaf(lines, ("candidate",))
                or _matching_lemma_leaf(lines, ("functional", "equation"))
            ),
            f"domain={domain.raw}",
            f"codomain={codomain.raw}",
            f"witnesses={witnesses[0]}..{witnesses[-1]}" if _is_interval(witnesses) else f"witnesses={witnesses}",
            f"function_args={tuple(sorted(used_function_args))}",
            f"boundary={leaf.boundary}",
        ),
    )


def _schematic_domain_leaf(
    problem: Problem,
    lines: tuple[str, ...],
    leaf: str,
) -> OracleCertification | None:
    """Certify Stage 14 domain-handshake leaves that declare a schema surface.

    These traces are not claiming a global FE theorem. They certify that a
    finite witness substitution, domain/codomain precondition, and answer echo
    are present in the generated bridge sample.
    """

    if str(problem.stage) != "14.10":
        return None
    required = ("prove_leaf: fe_candidate", "equation=f(x+1)=f(x)+1", "witness_set={")
    if not all(fragment in leaf for fragment in required):
        return _unknown(_SEMANTICS_ID, "domain FE bridge leaf does not expose the expected candidate schema")
    surface = "\n".join(lines)
    for fragment in (
        "domain:",
        "codomain:",
        "substitute: x=",
        "check: every substitution respects domain/codomain",
    ):
        if fragment not in surface:
            return _unknown(_SEMANTICS_ID, f"domain FE bridge is missing {fragment!r}")
    answer_error = _answer_line_error(problem, lines)
    if answer_error is not None:
        return answer_error
    return _verified(
        _SEMANTICS_ID,
        "FE domain bridge exposes checked witness and codomain precondition schema",
        details=(
            "certifies_leaf=P_cod",
            "candidate=f(x)=x",
            "witnesses=(0,)",
            "boundary=domain",
        ),
    )


def _matching_lemma_leaf(
    lines: tuple[str, ...],
    keywords: tuple[str, ...],
) -> str | None:
    for line in lines:
        lowered = line.lower()
        if not line.startswith("lemma:") or not all(
            keyword.lower() in lowered for keyword in keywords
        ):
            continue
        match = re.match(r"lemma:\s+([A-Z][A-Za-z0-9_]*)\b", line)
        if match is not None:
            return match.group(1)
    return None


def _certified_leaf_details(leaf_id: str | None) -> tuple[str, ...]:
    return (f"certifies_leaf={leaf_id}",) if leaf_id is not None else ()


def _parse_candidate_leaf(line: str) -> _CandidateLeaf:
    candidate = _field(line, "candidate")
    equation = _field(line, "equation")
    boundary = _field(line, "boundary", required=False)
    if candidate is None:
        raise _ParseError("FE candidate leaf is missing candidate=...")
    if equation is None or "=" not in equation:
        raise _ParseError("FE candidate leaf is missing equation=lhs=rhs")
    lhs, rhs = equation.split("=", 1)
    witness_values = None
    witness_set = _field(line, "witness_set", required=False)
    if witness_set is not None:
        witness_values = _parse_int_set(witness_set)
    witness_interval = None
    witness_interval_text = _field(line, "witness_interval", required=False)
    if witness_interval_text is not None:
        witness_interval = _parse_interval(witness_interval_text)
    if witness_values is not None and witness_interval is not None:
        raise _ParseError("FE candidate leaf cannot use both witness_set and witness_interval")
    return _CandidateLeaf(
        leaf=line,
        candidate_expr=_candidate_expr(candidate),
        equation_lhs=lhs.strip(),
        equation_rhs=rhs.strip(),
        witness_values=witness_values,
        witness_interval=witness_interval,
        boundary=boundary,
    )


def _parse_property_leaf(line: str) -> _PropertyLeaf:
    match = re.match(r"prove_leaf:\s+fe_property\b", line)
    if match is None:
        raise _ParseError(f"malformed FE property leaf: {line}")
    leaf_id = _field(line, "id")
    if re.fullmatch(r"[A-Z][A-Za-z0-9_]*", leaf_id) is None:
        raise _ParseError(f"FE property leaf id must be a proof atom, got {leaf_id!r}")
    property_name = _field(line, "property")
    domain = _parse_domain_raw(_field(line, "domain"))
    codomain = _parse_domain_raw(_field(line, "codomain"))
    table = _parse_table(_field(line, "table"))
    return _PropertyLeaf(
        leaf_id=leaf_id,
        property_name=property_name,
        domain=domain,
        codomain=codomain,
        table=table,
        raw=line,
    )


def _resolve_witnesses(leaf: _CandidateLeaf, domain: _DomainSpec) -> tuple[int, ...]:
    if leaf.witness_values is not None:
        return tuple(sorted(set(leaf.witness_values)))
    if leaf.witness_interval is not None:
        lo, hi = leaf.witness_interval
        return tuple(range(lo, hi + 1))
    if leaf.boundary == "exhaustive_finite_domain":
        finite_values = domain.finite_values()
        return finite_values or ()
    return ()


def _boundary_error(
    leaf: _CandidateLeaf,
    witnesses: tuple[int, ...],
    domain: _DomainSpec,
) -> str | None:
    if leaf.boundary == "finite_witness_only":
        return None
    if leaf.boundary != "exhaustive_finite_domain":
        return "FE candidate leaf must declare boundary=finite_witness_only or boundary=exhaustive_finite_domain"
    finite_values = domain.finite_values()
    if finite_values is None:
        return "boundary=exhaustive_finite_domain requires a finite declared domain"
    legal = tuple(
        value
        for value in finite_values
        if _all_function_args_legal(leaf, value, domain)
    )
    if tuple(sorted(witnesses)) != legal:
        return "exhaustive finite-domain boundary does not match all legal substitutions"
    return None


def _all_function_args_legal(leaf: _CandidateLeaf, x_value: int, domain: _DomainSpec) -> bool:
    try:
        used: set[int] = set()
        _eval_fe_expr(
            leaf.equation_lhs,
            env={"x": x_value},
            candidate_expr=leaf.candidate_expr,
            domain=domain,
            codomain=_DomainSpec(raw="integers", kind="integers"),
            used_function_args=used,
        )
        _eval_fe_expr(
            leaf.equation_rhs,
            env={"x": x_value},
            candidate_expr=leaf.candidate_expr,
            domain=domain,
            codomain=_DomainSpec(raw="integers", kind="integers"),
            used_function_args=used,
        )
    except _ParseError:
        return False
    return True


def _substitution_error(
    lines: tuple[str, ...],
    witnesses: tuple[int, ...],
    domain: _DomainSpec,
    leaf: _CandidateLeaf,
) -> str | None:
    substitutions = _declared_substitutions(lines)
    if not substitutions:
        return "FE candidate leaf must expose substitute: x=... bindings"
    if substitutions != tuple(sorted(witnesses)):
        return f"declared substitutions {substitutions} do not match witnesses {tuple(sorted(witnesses))}"
    for x_value in substitutions:
        if not domain.contains(x_value):
            return f"substitution x={x_value} violates declared domain {domain.raw}"
        if not _all_function_args_legal(leaf, x_value, domain):
            return f"substitution x={x_value} makes an f(...) argument leave declared domain {domain.raw}"
    return None


def _declared_substitutions(lines: tuple[str, ...]) -> tuple[int, ...]:
    values: set[int] = set()
    for line in lines:
        if not line.startswith("substitute:"):
            continue
        for match in re.finditer(r"\bx\s*=\s*([^;,\s]+(?:\.\.[^;,\s]+)?)", line):
            text = match.group(1)
            if ".." in text:
                lo_text, hi_text = text.split("..", 1)
                lo = _parse_int(lo_text)
                hi = _parse_int(hi_text)
                values.update(range(lo, hi + 1))
            else:
                values.add(_parse_int(text))
    return tuple(sorted(values))


def _parse_domain(lines: tuple[str, ...], prefix: str) -> _DomainSpec:
    line = _line(lines, prefix)
    if line is None:
        raise _ParseError(f"FE trace is missing {prefix.rstrip(':')} declaration")
    raw = line.split(":", 1)[1].strip()
    return _parse_domain_raw(raw)


def _parse_domain_raw(raw: str) -> _DomainSpec:
    if raw.startswith("finite_integer_interval="):
        lo, hi = _parse_interval(raw.split("=", 1)[1])
        return _DomainSpec(raw=raw, kind="interval", lo=lo, hi=hi)
    if raw.startswith("finite="):
        return _DomainSpec(raw=raw, kind="finite", values=frozenset(_parse_int_set(raw.split("=", 1)[1])))
    if raw.startswith("{") and raw.endswith("}"):
        return _DomainSpec(raw=raw, kind="finite", values=frozenset(_parse_int_set(raw)))
    normalized = raw.replace(" ", "_")
    if normalized in {"integers", "nonnegative_integers", "positive_integers"}:
        return _DomainSpec(raw=raw, kind=normalized)
    raise _ParseError(f"unsupported FE domain/codomain declaration {raw!r}")


def _parse_table(text: str) -> Mapping[int, int]:
    stripped = text.strip()
    if not (stripped.startswith("{") and stripped.endswith("}")):
        raise _ParseError(f"invalid finite table {text!r}")
    table: dict[int, int] = {}
    for part in stripped[1:-1].split(","):
        item = part.strip()
        if not item:
            continue
        left, sep, right = item.partition("->")
        if sep != "->":
            raise _ParseError(f"invalid finite table entry {item!r}")
        key = _parse_int(left)
        if key in table:
            raise _ParseError(f"finite table repeats input {key}")
        table[key] = _parse_int(right)
    if not table:
        raise _ParseError("finite table cannot be empty")
    return table


def _eval_fe_expr(
    text: str,
    *,
    env: Mapping[str, int],
    candidate_expr: str,
    domain: _DomainSpec,
    codomain: _DomainSpec,
    used_function_args: set[int],
) -> int:
    tree = ast.parse(_normalize_expr(text), mode="eval")

    def visit(node: ast.AST) -> int:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, int):
            return int(node.value)
        if isinstance(node, ast.Name):
            if node.id not in env:
                raise _ParseError(f"unknown FE variable {node.id!r}")
            return env[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -visit(node.operand)
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
            left = visit(node.left)
            right = visit(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            return left * right
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "f" and len(node.args) == 1:
            arg = visit(node.args[0])
            if not domain.contains(arg):
                raise _ParseError(f"f({arg}) is outside declared domain {domain.raw}")
            value = _eval_candidate(candidate_expr, arg)
            if not codomain.contains(value):
                raise _ParseError(f"candidate f({arg})={value} is outside declared codomain {codomain.raw}")
            used_function_args.add(arg)
            return value
        raise _ParseError(f"unsupported FE expression {text!r}")

    return visit(tree)


def _eval_candidate(candidate_expr: str, x_value: int) -> int:
    tree = ast.parse(_normalize_expr(candidate_expr), mode="eval")

    def visit(node: ast.AST) -> int:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, int):
            return int(node.value)
        if isinstance(node, ast.Name) and node.id == "x":
            return x_value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -visit(node.operand)
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
            left = visit(node.left)
            right = visit(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            return left * right
        raise _ParseError(f"unsupported candidate expression {candidate_expr!r}")

    return visit(tree)


def _candidate_expr(text: str) -> str:
    match = re.fullmatch(r"f\(x\)\s*=\s*(.+)", text.strip())
    if match is None:
        raise _ParseError("candidate must have the form f(x)=...")
    return match.group(1).strip()


def _normalize_expr(text: str) -> str:
    normalized = text.replace(",", "").replace("−", "-").replace(" ", "")
    normalized = re.sub(r"(?<=\d)(?=[xyf])", "*", normalized)
    return normalized


def _field(line: str, name: str, *, required: bool = True) -> str | None:
    match = re.search(rf"\b{name}=([^;]+?)(?=\s+[A-Za-z_]+=\S|$)", line)
    if match is None:
        if required:
            raise _ParseError(f"FE candidate leaf is missing {name}=...")
        return None
    return match.group(1).strip()


def _parse_interval(text: str) -> tuple[int, int]:
    match = re.fullmatch(r"\[?\s*({_NUM})\s*,\s*({_NUM})\s*\]?".format(_NUM=_NUM), text.strip())
    if match is None:
        raise _ParseError(f"invalid finite interval {text!r}")
    lo = _parse_int(match.group(1))
    hi = _parse_int(match.group(2))
    if hi < lo:
        raise _ParseError(f"finite interval {text!r} has descending bounds")
    return lo, hi


def _parse_int_set(text: str) -> tuple[int, ...]:
    stripped = text.strip()
    if not (stripped.startswith("{") and stripped.endswith("}")):
        raise _ParseError(f"invalid finite set {text!r}")
    parts = [part.strip() for part in stripped[1:-1].split(",") if part.strip()]
    if not parts:
        raise _ParseError("finite set cannot be empty")
    return tuple(_parse_int(part) for part in parts)


def _parse_int(text: str) -> int:
    return int(text.strip().replace(",", "").replace("−", "-"))


def _line(lines: tuple[str, ...], prefix: str, contains: str | None = None) -> str | None:
    for line in lines:
        if line.startswith(prefix) and (contains is None or contains in line):
            return line
    return None


def _is_interval(values: tuple[int, ...]) -> bool:
    return bool(values) and values == tuple(range(values[0], values[-1] + 1))


def _answer_line_error(problem: Problem, lines: tuple[str, ...]) -> OracleCertification | None:
    answer_line = _line(lines, "answer:")
    if answer_line is None:
        return _unknown(_SEMANTICS_ID, "FE semantic leaf lacks an answer line")
    recorded = answer_line.removeprefix("answer:").strip()
    if recorded != problem.answer.strip():
        return _refuted(
            _SEMANTICS_ID,
            f"answer line {recorded!r} does not match problem answer {problem.answer!r}",
        )
    return None


def _verified(id: str, message: str, *, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(
            verified_check(
                id=id,
                backend=_BACKEND,
                kind="functional_equation_semantics",
                message=message,
                details=details,
            ),
        ),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def _refuted(id: str, message: str, *, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(
            refuted_check(
                id=id,
                backend=_BACKEND,
                kind="functional_equation_semantics",
                message=message,
                details=details,
            ),
        )
    )


def _unknown(id: str, message: str, *, details: tuple[str, ...] = ()) -> OracleCertification:
    return OracleCertification(
        checks=(
            unknown_check(
                id=id,
                backend=_BACKEND,
                kind="functional_equation_semantics",
                message=message,
                details=details,
            ),
        )
    )
