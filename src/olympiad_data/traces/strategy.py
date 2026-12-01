"""Lightweight validator for olympiad strategy trace DSL surfaces."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Iterable

from olympiad_data.traces.tools import (
    VerificationResult,
    VerificationStatus,
    crt_compatibility,
    finite_function_table_consistency,
    modular_branch_exhaustive,
    simple_graph_degree,
    verify_obligation_isolated,
)


STRATEGY_DSL_PREFIXES = (
    "given:",
    "goal:",
    "signals:",
    "recognize:",
    "choose_substitution:",
    "rewrite:",
    "factor:",
    "case:",
    "bound:",
    "equality_case:",
    "reduce_to:",
    "check_endpoint:",
    "substitute:",
    "compare:",
    "derive_property:",
    "branch:",
    "verify_solution:",
    "model_as:",
    "count_total:",
    "subtract_bad:",
    "bijection:",
    "invariant:",
    "recurrence_state:",
    "check_overcount:",
    "choose_modulus:",
    "normalize:",
    "valuation:",
    "descent_step:",
    "jump:",
    "construct:",
    "reject:",
    "choice:",
    "choose_strategy:",
    "first_move:",
    "check_fit:",
    "claim:",
    "compute:",
    "lemma:",
    "depends_on:",
    "prove_leaf:",
    "verified_by:",
    "formal_artifact:",
    "domain:",
    "codomain:",
    "constraints:",
    "legal_transform:",
    "precondition_check:",
    "use_property:",
    "use_theorem:",
    "theorem:",
    "apply_theorem:",
    "branch_exhaustive:",
    "dependency:",
    "construction_witness:",
    "equality_attainable:",
    "excluded_cases:",
    "assemble:",
    "strategy:",
    "subgoal:",
    "execute:",
    "check:",
    "conclude:",
    "answer:",
    # Canonical trace_dsl.py (2026-07-19 "Teens grammar") core ops. Additive:
    # existing old-DSL traces do not use these, so their acceptance is unchanged.
    "route:",
    "use:",
    "sub:",
    "rw:",
    "eval:",
    "gate:",
    "fact:",
    "inv:",
    "wit:",
    "gap:",
    "eq_iff:",
    "qed:",
    # Proof-verb layer (2026-07-26, stages 34.13-34.21). Additive: existing
    # traces do not emit these ops, so their acceptance is unchanged.
    "assume:",
    "contra:",
    "fix:",
    "induct_on:",
    "base_case:",
    "ind_hyp:",
    "ind_step:",
)

SUPPORTED_STRATEGY_KEYS = frozenset(
    {
        "hidden_factorization",
        "substitution_choice",
        "vieta_transform",
        "symmetric_expression",
        "parameter_cases",
        "rationalize_conjugate",
        "polynomial_root_constraints",
        "identity_construction",
        "am_gm_direct",
        "cauchy_engel",
        "rearrangement_ordering",
        "monotonic_bound",
        "equality_case_tracking",
        "symmetric_reduction",
        "interval_split",
        "prove_extremum",
        "plug_identity_values",
        "compare_substitutions",
        "injective_surjective",
        "parity_additivity",
        "constrained_cauchy",
        "finite_domain_table",
        "branch_constraints",
        "prove_uniqueness",
        "complement_counting",
        "double_counting",
        "bijection_strategy",
        "recurrence_state_selection",
        "invariant_strategy",
        "extremal_principle",
        "pigeonhole",
        "graph_interpretation",
        "inclusion_exclusion_audit",
        "modular_obstruction",
        "valuation_lifting",
        "order_modulo",
        "infinite_descent",
        "vieta_jumping",
        "gcd_normalization",
        "crt_construction",
        "bounding_integer_solutions",
        "algebra_vs_inequality",
        "geometry_vs_algebraization",
        "counting_vs_recurrence",
        "number_theory_vs_bounding",
        "invariant_recognition",
        "substitution_recognition",
        "theorem_recognition_mixed",
        "claim_extraction",
        "lemma_dependency_graph",
        "givens_goal_normalization",
        "algebra_leaf_verification",
        "geometry_leaf_verification",
        "contradiction_skeleton",
        "case_proof_skeleton",
        "proof_assembly",
        "solution_assembly",
        "domain_handoff",
        # Induction (band 26). Recomputed by the descent oracle
        # (certification/oracles/descent.py::_induction_checks); the trace-side
        # obligations are in _check_induction_strategy.
        "weak_induction",
        "strong_induction",
        "structural_induction",
    }
)

#: Induction strategy key -> the ``kind=`` its ``induction_skeleton`` leaf must carry.
#: A weak step uses one predecessor (closed_form: F(k)+inc(k)=F(k+1)); a strong step
#: here uses two (two_step: F(k+1)=rule(F(k), F(k-1)), two base cases); a structural
#: proof covers every constructor.
INDUCTION_STRATEGY_KINDS: dict[str, str] = {
    "weak_induction": "closed_form",
    "strong_induction": "two_step",
    "structural_induction": "structural",
}

_REQUIRED_PREFIXES = ("given:", "goal:")
_ORDERED_PREFIXES = (
    "given:",
    "goal:",
    "signals:",
    "recognize:",
    "strategy:",
)


@dataclass(frozen=True, slots=True)
class StrategyTraceValidationReport:
    """Structured result for strategy trace validation."""

    valid: bool
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    checked_steps: int
    strategy_key: str | None = None
    solver_results: tuple[VerificationResult, ...] = ()

    def raise_for_errors(self) -> None:
        if not self.valid:
            raise ValueError("; ".join(self.errors))


def verify_strategy_trace(
    steps: Iterable[object],
    *,
    use_z3: bool = False,
    require_z3: bool = False,
) -> StrategyTraceValidationReport:
    """Validate the canonical strategy trace surface.

    This validator is intentionally structural. It prevents trace drift and
    local lies such as magic transformations, unresolved spin slots, missing
    checks, or unsupported tactic keys. Z3 checks are opt-in offline verifier
    leaves; the default path does not import or call solver code.
    """

    lines = tuple(_step_content(step).strip() for step in steps)
    errors: list[str] = []
    warnings: list[str] = []

    if not lines:
        return StrategyTraceValidationReport(
            valid=False,
            errors=("trace must contain at least one step",),
            warnings=(),
            checked_steps=0,
            strategy_key=None,
        )

    by_prefix: dict[str, list[str]] = {prefix: [] for prefix in STRATEGY_DSL_PREFIXES}
    ordered_seen: list[tuple[int, str]] = []

    for index, line in enumerate(lines):
        if "{{" in line or "}}" in line:
            errors.append(f"step {index}: unresolved trace slot marker in {line!r}")
        prefix = _line_prefix(line)
        if prefix is None:
            errors.append(f"step {index}: trace line must use strategy DSL prefix: {line!r}")
            continue
        by_prefix[prefix].append(line)
        if prefix in _ORDERED_PREFIXES:
            ordered_seen.append((index, prefix))

    for prefix in _REQUIRED_PREFIXES:
        if not by_prefix[prefix]:
            errors.append(f"trace must include a {prefix} step")
    # A trace must declare its tactic. The old strategy DSL used
    # recognize/strategy/legal_transform; the trace_dsl grammar uses route:
    # (tactic routing) or use: (theorem application) instead.
    if not any(
        by_prefix[prefix]
        for prefix in ("recognize:", "strategy:", "legal_transform:", "route:", "use:")
    ):
        errors.append(
            "trace must include a recognize:, strategy:, legal_transform:, route:, or use: step"
        )
    if not by_prefix["check:"] and not by_prefix["check_fit:"] and not by_prefix["qed:"]:
        errors.append("trace must include a check:, check_fit:, or qed: step")

    errors.extend(_check_order(ordered_seen))

    recognize_lines = tuple(by_prefix["recognize:"])
    strategy_lines = tuple(by_prefix["strategy:"])
    legal_transform_lines = tuple(by_prefix["legal_transform:"])
    tactic_lines = recognize_lines + strategy_lines + legal_transform_lines
    strategy_key = _extract_strategy_key(tactic_lines)
    if strategy_key is None:
        # Only the old-DSL recognize/strategy/legal_transform step carries a
        # semantic-payload obligation. trace_dsl grammar traces route through
        # route:/use: and have no such line — nothing to check.
        if tactic_lines and not _recognize_has_semantic_payload(tactic_lines):
            errors.append("recognize/strategy/legal_transform step must include a semantic payload")
    elif strategy_key not in SUPPORTED_STRATEGY_KEYS:
        errors.append(f"unsupported strategy key {strategy_key!r}")

    if by_prefix["factor:"] and not (by_prefix["recognize:"] or by_prefix["strategy:"] or by_prefix["legal_transform:"]):
        errors.append("factorization must be preceded by recognize, strategy, or legal_transform")
    if by_prefix["case:"] and not by_prefix["check:"]:
        errors.append("case split must include check")
    if by_prefix["choose_substitution:"] and not by_prefix["rewrite:"]:
        errors.append("substitution choice must include rewrite")

    errors.extend(_semantic_errors(lines, strategy_key=strategy_key))
    errors.extend(_check_induction_strategy(lines, strategy_key=strategy_key))
    solver_results: tuple[VerificationResult, ...] = ()
    if use_z3 or require_z3:
        solver_results = _z3_results(lines)
        for result in solver_results:
            if result.status is VerificationStatus.VERIFIED:
                continue
            if result.status is VerificationStatus.REFUTED and _z3_refutation_matches_trace(lines, result):
                continue
            if result.status is VerificationStatus.REFUTED:
                errors.append(f"z3 refuted {result.obligation.kind}: {result.message}")
            elif require_z3:
                errors.append(f"z3 did not verify {result.obligation.kind}: {result.status.value}: {result.message}")
            else:
                warnings.append(f"z3 did not verify {result.obligation.kind}: {result.status.value}: {result.message}")

    if strategy_key in SUPPORTED_STRATEGY_KEYS and strategy_key not in INDUCTION_STRATEGY_KINDS:
        warnings.append(f"{strategy_key}: structural validation only")

    return StrategyTraceValidationReport(
        valid=not errors,
        errors=tuple(errors),
        warnings=tuple(warnings),
        checked_steps=len(lines),
        strategy_key=strategy_key,
        solver_results=solver_results,
    )


def _step_content(step: object) -> str:
    if isinstance(step, str):
        return step
    content = getattr(step, "content", None)
    if isinstance(content, str):
        return content
    raise TypeError(f"strategy trace step must be a string or expose .content, got {type(step)!r}")


def _line_prefix(line: str) -> str | None:
    return next((prefix for prefix in STRATEGY_DSL_PREFIXES if line.startswith(prefix)), None)


def _extract_strategy_key(strategy_lines: tuple[str, ...]) -> str | None:
    if not strategy_lines:
        return None
    for line in strategy_lines:
        payload = re.sub(r"^(?:recognize|strategy|legal_transform):", "", line, count=1).strip()
        for part in payload.replace(";", ",").split(","):
            key, sep, value = part.strip().partition("=")
            if sep and key.strip() in {"strategy", "key"}:
                return value.strip()
    for line in strategy_lines:
        payload = re.sub(r"^(?:recognize|strategy|legal_transform):", "", line, count=1).strip().lower()
        if "proof_leaf=declared" in payload or "artifact_proof=declared" in payload:
            return "proof_assembly"
        if "finite_table=declared" in payload:
            return "finite_domain_table"
        if "algebra_leaf=declared" in payload:
            return "algebra_leaf_verification"
        if "finite_validator=declared" in payload:
            return "solution_assembly"
    return None


def _recognize_has_semantic_payload(recognize_lines: tuple[str, ...]) -> bool:
    if not recognize_lines:
        return False
    for line in recognize_lines:
        if line.startswith("legal_transform:"):
            if line.removeprefix("legal_transform:").strip():
                return True
            continue
        payload = line.removeprefix("recognize:").removeprefix("strategy:").strip().lower()
        if any(marker in payload for marker in ("algebraic cue=", "cue=", "route=", "path=", "transform_kind=")):
            return True
    return False


def _check_order(seen_prefixes: list[tuple[int, str]]) -> tuple[str, ...]:
    errors: list[str] = []
    max_rank = -1
    for index, prefix in seen_prefixes:
        rank = _ORDERED_PREFIXES.index(prefix)
        if rank < max_rank:
            expected = _ORDERED_PREFIXES[max_rank]
            errors.append(f"step {index}: {prefix} appears after {expected}")
        else:
            max_rank = rank
    return tuple(errors)


def _semantic_errors(lines: tuple[str, ...], *, strategy_key: str | None) -> tuple[str, ...]:
    """Reject narrow, high-cost semantic foot-guns in generated traces.

    This is not a proof backend. It catches compact invariants that are cheap
    to parse and have repeatedly caused bad high-SNR traces: illegal odd-value
    branches at zero, impossible simple regular graphs, incompatible CRT
    systems, undefined valuations, and orphan proof dependencies.
    """

    errors: list[str] = []
    joined = "\n".join(lines)

    errors.extend(_check_odd_function_zero(joined))
    errors.extend(_check_regular_simple_graph(lines))
    errors.extend(_check_crt_compatibility(lines))
    errors.extend(_check_valuation_zero(lines))
    errors.extend(_check_branch_exhaustive(lines, strategy_key=strategy_key))
    errors.extend(_check_equality_attainable(lines))
    errors.extend(_check_theorem_preconditions(lines))
    errors.extend(_check_proof_dependencies(lines, strategy_key=strategy_key))

    return tuple(errors)


def _z3_results(lines: tuple[str, ...]) -> tuple[VerificationResult, ...]:
    obligations = []
    obligations.extend(_crt_obligations(lines))
    obligations.extend(_simple_graph_obligations(lines))
    obligations.extend(_modular_branch_obligations(lines))
    obligations.extend(_finite_table_obligations(lines))
    return tuple(verify_obligation_isolated(obligation) for obligation in obligations)


def _parse_int(value: str) -> int:
    return int(value.replace(",", "").replace("−", "-"))


def _parse_int_items(value: str) -> tuple[int, ...]:
    if "," in value:
        return tuple(_parse_int(part.strip()) for part in value.split(",") if part.strip())
    return tuple(_parse_int(part) for part in re.findall(r"[−-]?\d+", value))


def _check_odd_function_zero(text: str) -> list[str]:
    errors: list[str] = []
    if "f is odd" not in text:
        return errors
    for match in re.finditer(r"f\(0\)=([−-]?\d[\d,]*)", text):
        value = _parse_int(match.group(1))
        if value != 0:
            errors.append("odd function trace assigns nonzero f(0); oddness forces f(0)=0")
    if "f(-0)" in text:
        errors.append("odd function trace should canonicalize -0 to 0")
    return errors


def _check_regular_simple_graph(lines: tuple[str, ...]) -> list[str]:
    errors: list[str] = []
    for line in lines:
        parsed = _parse_simple_graph_given(line)
        if parsed is None:
            degree_sequence = _parse_simple_graph_degree_sequence(line)
            if degree_sequence is not None:
                vertices, degrees = degree_sequence
                errors.extend(_simple_graph_degree_sequence_errors(vertices, degrees))
            continue
        vertices, degree = parsed
        errors.extend(_regular_simple_graph_errors(vertices, degree))
    return errors


def _simple_graph_obligations(lines: tuple[str, ...]):
    for line in lines:
        parsed = _parse_simple_graph_given(line)
        if parsed is not None:
            vertices, degree = parsed
            yield simple_graph_degree(vertices=vertices, degree=degree)


def _parse_simple_graph_given(line: str) -> tuple[int, int] | None:
    if not line.startswith("given:") or "vertices=" not in line or "degree=" not in line:
        return None
    match = re.search(r"vertices=([−-]?\d[\d,]*).*degree=([−-]?\d[\d,]*)", line)
    if match is None:
        return None
    return _parse_int(match.group(1)), _parse_int(match.group(2))


def _regular_simple_graph_errors(vertices: int, degree: int) -> list[str]:
    errors: list[str] = []
    if vertices < 0:
        errors.append("regular graph trace has negative vertex count")
    if degree < 0:
        errors.append("regular graph trace has negative degree")
    if vertices >= 0 and degree > max(0, vertices - 1):
        errors.append("simple regular graph trace has degree greater than vertices-1")
    if vertices * degree % 2:
        errors.append("regular graph trace has odd incidence count")
    return errors


def _parse_simple_graph_degree_sequence(line: str) -> tuple[int, tuple[int, ...]] | None:
    if not line.startswith("given:") or "vertices=" not in line:
        return None
    if "degree_sequence=" not in line and "degrees=" not in line:
        return None
    vertices_match = re.search(r"vertices=([−-]?\d[\d,]*)", line)
    degrees_match = re.search(r"(?:degree_sequence|degrees)=\{([^}]*)\}", line)
    if vertices_match is None or degrees_match is None:
        return None
    degrees = _parse_int_items(degrees_match.group(1))
    return _parse_int(vertices_match.group(1)), degrees


def _simple_graph_degree_sequence_errors(vertices: int, degrees: tuple[int, ...]) -> list[str]:
    errors: list[str] = []
    if vertices < 0:
        errors.append("simple graph trace has negative vertex count")
    if len(degrees) != vertices:
        errors.append("simple graph degree sequence length must equal vertices")
    for degree in degrees:
        if degree < 0:
            errors.append("simple graph degree sequence has negative degree")
            break
    if vertices >= 0 and any(degree > max(0, vertices - 1) for degree in degrees):
        errors.append("simple graph degree sequence has degree greater than vertices-1")
    if sum(degrees) % 2:
        errors.append("simple graph degree sequence has odd degree sum")
    return errors


def _check_crt_compatibility(lines: tuple[str, ...]) -> list[str]:
    errors: list[str] = []
    for line in lines:
        if not line.startswith("given:") or " mod " not in line:
            continue
        congruences = _parse_crt_congruences(line)
        if len(congruences) < 2:
            continue
        if any(modulus <= 0 for _residue, modulus in congruences):
            errors.append("CRT trace uses nonpositive modulus")
            continue
        incompatible = _crt_incompatible_pairs(congruences)
        if incompatible and not _crt_trace_expects_incompatible(lines):
            errors.append("CRT trace has incompatible residues for non-coprime moduli")
        if not incompatible and _crt_trace_expects_incompatible(lines):
            errors.append("CRT trace rejects compatible residues")
    return errors


def _crt_incompatible_pairs(congruences: tuple[tuple[int, int], ...]) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    incompatible: list[tuple[tuple[int, int], tuple[int, int]]] = []
    for left_index, (a, m1) in enumerate(congruences):
        for b, m2 in congruences[left_index + 1 :]:
            gcd = math.gcd(m1, m2)
            if (a - b) % gcd != 0:
                incompatible.append(((a, m1), (b, m2)))
    return incompatible


def _crt_trace_expects_incompatible(lines: tuple[str, ...]) -> bool:
    text = "\n".join(lines)
    return "reject: incompatible residue classes" in text or "no integer can have two different residues" in text


def _z3_refutation_matches_trace(lines: tuple[str, ...], result: VerificationResult) -> bool:
    return result.obligation.kind == "crt_compatibility" and _crt_trace_expects_incompatible(lines)


def _crt_obligations(lines: tuple[str, ...]):
    for line in lines:
        if not line.startswith("given:") or " mod " not in line:
            continue
        congruences = _parse_crt_congruences(line)
        if len(congruences) >= 2:
            yield crt_compatibility(congruences)


def _parse_crt_congruences(line: str) -> tuple[tuple[int, int], ...]:
    congruences = [
        (_parse_int(residue), _parse_int(modulus))
        for residue, modulus in re.findall(r"x==([−-]?\d[\d,]*) mod ([−-]?\d[\d,]*)", line)
    ]
    if len(congruences) >= 2:
        return tuple(congruences)

    residue_a = re.search(r"residue_a=([−-]?\d[\d,]*) mod ([−-]?\d[\d,]*)", line)
    residue_b = re.search(r"residue_b=([−-]?\d[\d,]*) mod ([−-]?\d[\d,]*)", line)
    if residue_a is not None and residue_b is not None:
        return (
            (_parse_int(residue_a.group(1)), _parse_int(residue_a.group(2))),
            (_parse_int(residue_b.group(1)), _parse_int(residue_b.group(2))),
        )
    return ()


def _modular_branch_obligations(lines: tuple[str, ...]):
    for line in lines:
        if not line.startswith("branch_exhaustive:"):
            continue
        match = re.search(r"modulus=([−-]?\d[\d,]*).*residues=\{([^}]*)\}", line)
        if match is None:
            continue
        modulus = _parse_int(match.group(1))
        residues = _parse_int_items(match.group(2))
        yield modular_branch_exhaustive(modulus=modulus, residues=residues)


def _check_branch_exhaustive(lines: tuple[str, ...], *, strategy_key: str | None) -> list[str]:
    errors: list[str] = []
    branch_seen = any(line.startswith("branch:") for line in lines)
    exhaustive_seen = any(
        line.startswith("branch_exhaustive:") or "branches_exhaustive=" in line
        for line in lines
    )
    if strategy_key == "proof_assembly" and branch_seen and not exhaustive_seen:
        errors.append("proof assembly branch split must include branch_exhaustive marker")

    for line in lines:
        if line.startswith("branch_exhaustive:"):
            parsed = _parse_branch_exhaustive_line(line)
        elif "branches_exhaustive=" in line:
            parsed = _parse_check_branch_exhaustive_line(line, lines)
        else:
            continue
        if parsed is None:
            continue
        modulus, residues = parsed
        errors.extend(_branch_exhaustive_errors(modulus, residues))
    return errors


def _parse_branch_exhaustive_line(line: str) -> tuple[int, tuple[int, ...]] | None:
    match = re.search(r"modulus=([−-]?\d[\d,]*).*residues=\{([^}]*)\}", line)
    if match is None:
        return None
    return (
        _parse_int(match.group(1)),
        _parse_int_items(match.group(2)),
    )


def _parse_check_branch_exhaustive_line(
    line: str,
    lines: tuple[str, ...],
) -> tuple[int, tuple[int, ...]] | None:
    match = re.search(r"branches_exhaustive=\{([^}]*)\}", line)
    if match is None:
        return None
    modulus = _infer_branch_modulus(lines)
    if modulus is None:
        return None
    residues = _parse_int_items(match.group(1))
    return modulus, residues


def _infer_branch_modulus(lines: tuple[str, ...]) -> int | None:
    for line in lines:
        if not line.startswith("branch:"):
            continue
        match = re.search(r"\bmod\s+([−-]?\d[\d,]*)", line)
        if match is not None:
            return _parse_int(match.group(1))
    return None


def _branch_exhaustive_errors(modulus: int, residues: tuple[int, ...]) -> list[str]:
    if modulus <= 0:
        return ["branch_exhaustive trace uses nonpositive modulus"]
    covered = {residue % modulus for residue in residues}
    expected = set(range(modulus))
    if covered != expected:
        missing = sorted(expected - covered)
        extra = sorted(covered - expected)
        if extra:
            return [f"branch_exhaustive residues do not cover modulo {modulus}; missing={missing}, extra={extra}"]
        return [f"branch_exhaustive residues do not cover modulo {modulus}; missing={missing}"]
    return []


def _check_valuation_zero(lines: tuple[str, ...]) -> list[str]:
    errors: list[str] = []
    for line in lines:
        if "v_" not in line:
            continue
        if re.search(r"v_\{?\d+\}?\(0\)", line):
            errors.append("valuation trace asks for v_p(0), which is not finite")
    return errors


def _check_equality_attainable(lines: tuple[str, ...]) -> list[str]:
    errors: list[str] = []
    for line in lines:
        if line.startswith("equality_attainable:"):
            payload = line.removeprefix("equality_attainable:").strip().lower()
            if re.search(r"\b(false|no|unattainable|impossible)\b", payload):
                errors.append("equality_attainable marker rejects the equality case")
            elif not re.search(r"\b(true|yes|attainable|witness)\b", payload):
                errors.append("equality_attainable marker must state an attainable witness")
        elif line.startswith("equality_case:") and re.search(r"\b(unattainable|not attainable|impossible)\b", line.lower()):
            errors.append("equality_case claims an unattainable equality case")
    return errors


def _check_theorem_preconditions(lines: tuple[str, ...]) -> list[str]:
    errors: list[str] = []
    precondition_seen = False
    for index, line in enumerate(lines):
        if line.startswith("precondition_check:"):
            precondition_seen = True
            if _precondition_payload_is_negative(line):
                errors.append("precondition_check marker reports failed theorem preconditions")
            continue
        if _is_theorem_use_line(line) and not precondition_seen:
            errors.append(f"step {index}: theorem use must be preceded by precondition_check")
    return errors


def _precondition_payload_is_negative(line: str) -> bool:
    payload = line.removeprefix("precondition_check:").strip().lower()
    return bool(re.search(r"\b(false|failed|fails|missing|not satisfied|unsatisfied)\b", payload))


def _is_theorem_use_line(line: str) -> bool:
    if line.startswith(("use_theorem:", "theorem:", "apply_theorem:")):
        return True
    if line.startswith("verified_by:") and re.search(r"\btheorem=", line):
        return True
    return False


def _finite_table_obligations(lines: tuple[str, ...]):
    if not any(
        line.startswith("recognize:")
        and ("strategy=finite_domain_table" in line or "finite_table=declared" in line)
        for line in lines
    ):
        return

    tables: dict[str, list[tuple[int, int]]] = {}
    for line in lines:
        if not line.startswith("given:"):
            continue
        for function_name, arg, value in re.findall(r"\b([A-Za-z])\(([−-]?\d[\d,]*)\)=([−-]?\d[\d,]*)", line):
            tables.setdefault(function_name, []).append((_parse_int(arg), _parse_int(value)))

    for entries in tables.values():
        if entries:
            yield finite_function_table_consistency(entries)


def _check_proof_dependencies(lines: tuple[str, ...], *, strategy_key: str | None) -> list[str]:
    errors: list[str] = []
    known_ids: set[str] = set()
    declared_ids: set[str] = set()
    lemma_ids: set[str] = set()
    referenced_ids: set[str] = set()
    duplicate_ids: set[str] = set()

    for line in lines:
        if line.startswith(("claim:", "lemma:")):
            payload = line.split(":", 1)[1].strip()
            match = re.match(r"([A-Z][A-Za-z0-9_]*)\b", payload)
            if match is not None:
                node_id = match.group(1)
                # Duplicate detection considers only claim/lemma DECLARATIONS: a
                # ``prove_leaf: L_x`` paired with a ``lemma: L_x`` for the same
                # leaf is legitimate (the lemma names the node, the prove_leaf
                # carries the recomputable payload), so prove_leaf ids must not
                # make a matching lemma read as a duplicate.
                if node_id in declared_ids:
                    duplicate_ids.add(node_id)
                declared_ids.add(node_id)
                known_ids.add(node_id)
                if line.startswith("lemma:"):
                    lemma_ids.add(node_id)
        elif line.startswith("prove_leaf:"):
            # A ``prove_leaf:`` line declares a proof-leaf node (recomputed by a
            # domain oracle). Register its id as a known node so an ``assemble:``
            # step may reference it without a redundant prose ``lemma:`` line.
            # Intentionally NOT added to lemma_ids/declared_ids: the
            # proof_assembly omitted-lemma and duplicate checks are unchanged.
            payload = line.split(":", 1)[1].strip()
            match = re.match(r"([A-Z][A-Za-z0-9_]*)\b", payload)
            if match is not None:
                known_ids.add(match.group(1))
        if line.startswith("depends_on:"):
            referenced_ids.update(_extract_braced_ids(line))
        elif line.startswith("dependency:"):
            referenced_ids.update(_extract_braced_ids(line))
        elif line.startswith("assemble:"):
            referenced_ids.update(_extract_braced_ids(line))

    if duplicate_ids:
        errors.append(f"proof assembly defines duplicate dependency ids {sorted(duplicate_ids)}")
    orphaned = sorted(ref for ref in referenced_ids if ref not in known_ids)
    if orphaned:
        errors.append(f"proof assembly references unknown dependency ids {orphaned}")
    if strategy_key == "proof_assembly":
        assembly_refs = set().union(*(_extract_braced_ids(line) for line in lines if line.startswith("assemble:")))
        if not assembly_refs:
            errors.append("proof assembly trace must cite dependency ids in assemble step")
        else:
            omitted = sorted(lemma_ids - assembly_refs)
            if omitted:
                errors.append(f"proof assembly omits lemma ids {omitted}")
    return errors


def _check_induction_strategy(lines: tuple[str, ...], *, strategy_key: str | None) -> list[str]:
    """An induction strategy must hand the descent oracle exactly one leaf to recompute.

    The key names the induction form; the leaf's ``kind=`` must be that form (a step that
    uses one predecessor is not strong induction, whatever the label says). Without the
    ``prove_leaf: <ID> induction_skeleton`` / ``check: induction`` pair the oracle has
    nothing to recompute and the trace would certify on shape alone, so both are required.
    """

    expected = INDUCTION_STRATEGY_KINDS.get(strategy_key or "")
    if expected is None:
        return []
    errors: list[str] = []
    leaves = [line for line in lines if re.match(r"prove_leaf:\s+[A-Z][A-Za-z0-9_]*\s+induction_skeleton\b", line)]
    checks = [line for line in lines if line.startswith("check: induction")]
    if len(leaves) != 1:
        errors.append(f"{strategy_key} needs exactly one prove_leaf: <ID> induction_skeleton line, found {len(leaves)}")
    if len(checks) != 1:
        errors.append(f"{strategy_key} needs exactly one check: induction line, found {len(checks)}")
    for line in leaves + checks:
        match = re.search(r"\bkind=([A-Za-z_]+)", line)
        kind = match.group(1) if match else "closed_form"
        if kind != expected:
            errors.append(f"{strategy_key} needs an induction leaf of kind={expected}, got kind={kind}: {line!r}")
    if not any(line.startswith("claim: IH") for line in lines) and expected != "structural":
        errors.append(f"{strategy_key} must state its induction hypothesis (claim: IH = ...)")
    if expected == "two_step" and not any(line.startswith("claim: IH") and "∀j≤k" in line for line in lines):
        errors.append("strong_induction hypothesis must range over every j<=k (claim: IH = ∀j≤k, ...)")
    return errors


def _extract_braced_ids(line: str) -> set[str]:
    left = line.rfind("{")
    right = line.rfind("}")
    if left == -1 or right == -1 or right < left:
        return set()
    return set(re.findall(r"\b([A-Z][A-Za-z0-9_]*)\b", line[left : right + 1]))
