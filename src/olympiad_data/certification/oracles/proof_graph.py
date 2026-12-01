"""Proof dependency graph certification oracle.

The graph checks here are rejection-oriented. A valid dependency DAG is useful
evidence, but it is not a proof certificate by itself. This oracle promotes a
proof assembly to C3 only when every assembled leaf has a machine-readable
certificate that this oracle can independently check against verified solver
obligations from the current trace report.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import (
    OracleCertification,
    refuted_check,
    unknown_check,
    verified_check,
)
from olympiad_data.certification.report import CertificationCheck
from olympiad_data.generators.base import Problem
from olympiad_data.generators.cert_payload import decode_cert_payload
from olympiad_data.traces.strategy import StrategyTraceValidationReport
from olympiad_data.traces.tools import VerificationStatus

_LEAF_BINDING_PREFIX = "certifies_leaf="


@dataclass(frozen=True, slots=True)
class _LeafCertificate:
    leaf_id: str
    solver_index: int | None
    solver_kind: str | None
    branch_modulus: int | None = None
    branch_residues: tuple[int, ...] = ()
    external_check_id: str | None = None


@dataclass(slots=True)
class _Graph:
    nodes: set[str] = field(default_factory=set)
    lemmas: set[str] = field(default_factory=set)
    edges: dict[str, set[str]] = field(default_factory=dict)
    assembled: set[str] = field(default_factory=set)
    checked_deps: set[str] = field(default_factory=set)
    leaf_certificates: dict[str, _LeafCertificate] = field(default_factory=dict)
    certificate_errors: list[str] = field(default_factory=list)


def certify(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
) -> OracleCertification:
    """Validate proof dependency graph details without external oracle context."""

    return certify_with_external_checks(
        problem,
        trace_report,
    )


def certify_with_external_checks(
    problem: Problem,
    trace_report: StrategyTraceValidationReport,
    *,
    verified_checks: tuple[CertificationCheck, ...] = (),
) -> OracleCertification:
    """Validate proof dependency graph details without structural C3 theater."""

    is_assembly = _is_structural_proof_assembly(problem) or trace_report.strategy_key == "proof_assembly"
    is_dependency_graph = is_assembly or _is_structural_dependency_graph(problem)
    if trace_report.strategy_key not in {"lemma_dependency_graph", "proof_assembly"} and not is_dependency_graph:
        return OracleCertification()

    graph = _parse_graph(tuple(step.content.strip() for step in problem.steps))
    _merge_payload_certificates(graph, problem)
    errors = _graph_errors(graph, require_assembly=is_assembly)
    if errors:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="proof_dependency_graph",
                    backend="python_exact",
                    kind="proof_dependency_graph",
                    message="proof dependency graph failed exact DAG checks",
                    details=tuple(errors),
                ),
            )
        )

    if not is_assembly:
        return OracleCertification(
            checks=(
                verified_check(
                    id="proof_dependency_graph",
                    backend="python_exact",
                    kind="proof_dependency_graph",
                    message="lemma dependency graph is a closed acyclic graph",
                ),
            )
        )

    graph_check = verified_check(
        id="proof_dependency_graph",
        backend="python_exact",
        kind="proof_dependency_graph",
        message="proof dependency graph is closed and acyclic",
    )
    leaf_result = _leaf_certificate_result(
        graph,
        trace_report,
        verified_checks,
    )

    return OracleCertification(
        checks=(graph_check, leaf_result.check),
        achieved_level=(
            CertificationLevel.C3_PROOF_ASSEMBLY
            if is_assembly and leaf_result.c3_certified
            else None
        ),
    )


def _merge_payload_certificates(graph: _Graph, problem: Problem) -> None:
    """Leaf certificates declared OFF-trace, on ``cert_payload``.

    ``leaf_certificates: {leaf_id: check_id}`` binds an assembled leaf to the
    report check that certifies it, exactly as a trace line
    ``verified_by: L1 <- verified_geometry_exact`` did. Bands 58-62 moved the
    binding here on 2026-09-04: that line named the certification oracle on
    every trace, which is generator metadata in the supervised target (the maintainer:
    "we are leaking the meta data into the trace"). A trace line, where one is
    still emitted, takes precedence; a payload entry never overrides it.
    """
    data = decode_cert_payload(getattr(problem, "cert_payload", None))
    if not isinstance(data, dict):
        return
    declared = data.get("leaf_certificates")
    if not isinstance(declared, dict):
        return
    for leaf_id, check_id in declared.items():
        if not isinstance(leaf_id, str) or not isinstance(check_id, str):
            continue
        if leaf_id in graph.leaf_certificates:
            continue
        graph.leaf_certificates[leaf_id] = _LeafCertificate(
            leaf_id=leaf_id, solver_index=None, solver_kind=None, external_check_id=check_id
        )


def _is_structural_proof_assembly(problem: Problem) -> bool:
    lines = tuple(step.content.strip() for step in problem.steps)
    return (
        any(line.startswith(("claim:", "lemma:", "prove_leaf:")) for line in lines)
        and any(line.startswith("assemble:") for line in lines)
    )


def _is_structural_dependency_graph(problem: Problem) -> bool:
    lines = tuple(step.content.strip() for step in problem.steps)
    return any(line.startswith("lemma:") for line in lines) and any(
        line.startswith("depends_on:") for line in lines
    )


def _parse_graph(lines: tuple[str, ...]) -> _Graph:
    graph = _Graph()
    for line in lines:
        if line.startswith(("claim:", "lemma:")):
            node = _line_node_id(line)
            if node is None:
                continue
            graph.nodes.add(node)
            if line.startswith("lemma:"):
                graph.lemmas.add(node)
            continue

        if line.startswith("prove_leaf:"):
            match = re.match(r"prove_leaf:\s+([A-Z][A-Za-z0-9_]*)\b", line)
            if match is not None:
                leaf_id = match.group(1)
                graph.nodes.add(leaf_id)
                graph.lemmas.add(leaf_id)
            continue

        if line.startswith(("depends_on:", "dependency:")):
            target = _dependency_target(line)
            sources = _braced_ids(line)
            if target is not None:
                graph.nodes.add(target)
                graph.edges.setdefault(target, set()).update(sources)
            graph.nodes.update(sources)
            continue

        if line.startswith("assemble:"):
            graph.assembled.update(_braced_ids(line))
            continue

        if line.startswith("check:") and "deps={" in line:
            graph.checked_deps.update(_braced_ids(line))
            continue

        if line.startswith("verified_by:"):
            certificate = _parse_leaf_certificate(line)
            if certificate is None:
                continue
            if certificate.leaf_id in graph.leaf_certificates:
                graph.certificate_errors.append(
                    f"leaf {certificate.leaf_id} has duplicate certificate references"
                )
            else:
                graph.leaf_certificates[certificate.leaf_id] = certificate

    return graph


def _line_node_id(line: str) -> str | None:
    match = re.match(r"(?:claim|lemma):\s+([A-Z][A-Za-z0-9_]*)\b", line)
    return match.group(1) if match is not None else None


def _all_ids(line: str) -> set[str]:
    return set(re.findall(r"\b([A-Z][A-Za-z0-9_]*)\b", line))


def _braced_ids(line: str) -> set[str]:
    left = line.rfind("{")
    right = line.rfind("}")
    if left == -1 or right == -1 or right < left:
        return set()
    return _all_ids(line[left : right + 1])


def _dependency_target(line: str) -> str | None:
    match = re.match(r"(?:depends_on|dependency):\s+([A-Z][A-Za-z0-9_]*)\s*<-", line)
    return match.group(1) if match is not None else None


def _parse_leaf_certificate(line: str) -> _LeafCertificate | None:
    """Parse explicit proof-leaf certificate references.

    Legacy prose markers such as ``verified_by: symbolic_polynomial_expander``
    are intentionally ignored. They describe intended ownership, not a
    certificate this oracle can verify.
    """

    branch_match = re.fullmatch(
        r"verified_by:\s+([A-Z][A-Za-z0-9_]*)\s*<-\s*"
        r"branch_exhaustive:modulus=([+-]?\d[\d,]*),residues=\{([^}]*)\}\s*",
        line,
    )
    if branch_match is not None:
        return _LeafCertificate(
            leaf_id=branch_match.group(1),
            solver_index=None,
            solver_kind=None,
            branch_modulus=_parse_int(branch_match.group(2)),
            branch_residues=_parse_int_items(branch_match.group(3)),
        )

    solver_match = re.fullmatch(
        r"verified_by:\s+([A-Z][A-Za-z0-9_]*)\s*<-\s*solver_(\d+)(?::([A-Za-z0-9_]+))?\s*",
        line,
    )
    if solver_match is not None:
        return _LeafCertificate(
            leaf_id=solver_match.group(1),
            solver_index=int(solver_match.group(2)),
            solver_kind=solver_match.group(3),
        )

    external_match = re.fullmatch(
        r"verified_by:\s+([A-Z][A-Za-z0-9_]*)\s*<-\s*([A-Za-z][A-Za-z0-9_]*)\s*",
        line,
    )
    if external_match is not None:
        return _LeafCertificate(
            leaf_id=external_match.group(1),
            solver_index=None,
            solver_kind=None,
            external_check_id=external_match.group(2),
        )

    return None


def _parse_int(text: str) -> int:
    return int(text.replace(",", "").replace("−", "-"))


def _parse_int_items(text: str) -> tuple[int, ...]:
    return tuple(_parse_int(part.strip()) for part in text.split(",") if part.strip())


def _graph_errors(graph: _Graph, *, require_assembly: bool) -> list[str]:
    errors: list[str] = []
    if require_assembly and not graph.assembled:
        errors.append("proof assembly must cite assembled leaf ids")
    unknown_refs = sorted(
        ref
        for ref in set().union(
            *graph.edges.values(),
            graph.assembled,
            graph.checked_deps,
            graph.leaf_certificates,
        )
        if ref not in graph.nodes
    )
    if unknown_refs:
        errors.append(f"dependency graph references unknown ids {unknown_refs}")
    omitted = sorted(graph.lemmas - graph.assembled) if require_assembly else []
    if omitted:
        errors.append(f"proof assembly omits lemma ids {omitted}")
    if graph.checked_deps and graph.checked_deps != graph.assembled:
        errors.append(
            f"check deps {sorted(graph.checked_deps)} do not match assembled deps {sorted(graph.assembled)}"
        )
    cycle = _cycle(graph.edges)
    if cycle:
        errors.append(f"dependency graph contains cycle {' -> '.join(cycle)}")
    return errors


@dataclass(frozen=True, slots=True)
class _LeafCertificateResult:
    check: CertificationCheck
    c3_certified: bool


def _leaf_certificate_result(
    graph: _Graph,
    trace_report: StrategyTraceValidationReport,
    verified_external_checks: tuple[CertificationCheck, ...],
) -> _LeafCertificateResult:
    errors = list(graph.certificate_errors)
    unverifiable_external_refs: list[str] = []
    missing = sorted(graph.assembled - graph.leaf_certificates.keys())
    verified_external_check_ids = frozenset(
        check.id for check in verified_external_checks
    )
    external_check_index = _external_check_index(verified_external_checks)
    # AuditD hole #2 (solver echo): a legacy ``solver_N`` certificate carries no
    # binding between the solver obligation and the leaf's claim -- it only
    # checks solver_results[N] exists and VERIFIED. So two distinct leaves both
    # citing ``solver_0`` used to count as two independent recomputes. One
    # verified obligation cannot satisfy two leaves: each solver obligation may
    # back at most one assembled leaf. Reuse is refuted.
    claimed_solver_indices: dict[int, str] = {}

    for leaf_id in sorted(graph.assembled & graph.leaf_certificates.keys()):
        certificate = graph.leaf_certificates[leaf_id]
        if certificate.branch_modulus is not None:
            errors.extend(_branch_certificate_errors(leaf_id, certificate))
            continue
        if certificate.external_check_id is not None:
            if certificate.external_check_id not in verified_external_check_ids:
                unverifiable_external_refs.append(
                    f"{leaf_id}->{certificate.external_check_id}"
                )
                continue
            binding_error = _external_leaf_binding_error(
                leaf_id,
                certificate.external_check_id,
                external_check_index,
            )
            if binding_error is not None:
                errors.append(binding_error)
            continue
        assert certificate.solver_index is not None
        if certificate.solver_index in claimed_solver_indices:
            errors.append(
                f"leaf {leaf_id} reuses solver_{certificate.solver_index}, already "
                f"bound to leaf {claimed_solver_indices[certificate.solver_index]}: "
                "one verified obligation cannot independently certify two leaves"
            )
            continue
        claimed_solver_indices[certificate.solver_index] = leaf_id
        if certificate.solver_index >= len(trace_report.solver_results):
            errors.append(
                f"leaf {leaf_id} references missing solver_{certificate.solver_index}"
            )
            continue
        result = trace_report.solver_results[certificate.solver_index]
        if certificate.solver_kind is not None and result.obligation.kind != certificate.solver_kind:
            errors.append(
                f"leaf {leaf_id} references solver_{certificate.solver_index}:"
                f"{certificate.solver_kind}, but solver obligation kind is "
                f"{result.obligation.kind}"
            )
        if result.status is not VerificationStatus.VERIFIED:
            errors.append(
                f"leaf {leaf_id} references solver_{certificate.solver_index} with "
                f"status {result.status.value}"
            )

    if errors:
        return _LeafCertificateResult(
            check=refuted_check(
                id="proof_leaf_certificates",
                backend="python_exact",
                kind="proof_leaf_certificates",
                message="proof assembly leaf certificate references failed exact checks",
                details=tuple(errors),
            ),
            c3_certified=False,
        )

    if missing or unverifiable_external_refs:
        details = []
        if missing:
            details.append(f"missing explicit certificates for leaves {missing}")
        if unverifiable_external_refs:
            details.append(
                "external report-check references were not verified before "
                f"proof assembly: {unverifiable_external_refs}"
            )
        return _LeafCertificateResult(
            check=unknown_check(
                id="proof_leaf_certificates",
                backend="python_exact",
                kind="missing_leaf_certificates",
                message=(
                    "proof assembly has no independently checkable certificate "
                    "for every assembled leaf"
                ),
                details=tuple(details),
            ),
            c3_certified=False,
        )

    # Honest-C3 gate (maintainer ruling, 2026-07-19): C3 is a *genuine multi-leaf*
    # assembly. It requires >=2 independently-recomputed proof leaves. A
    # branch_exhaustive certificate only counts as a genuine leaf when it does
    # real case work: a non-trivial modulus (>=2, so singleton/trivial branches
    # are rejected) AND the branch leaf is load-bearing -- some other node
    # depends on it (a decorative branch whose cases nothing consumes does not
    # affect the result, so it is not a leaf). Single honest computations are
    # C2, not C3. Fail-closed: fall back to C2 when the genuine count is < 2.
    genuine = _genuine_leaf_ids(graph)
    if len(genuine) < 2:
        return _LeafCertificateResult(
            check=unknown_check(
                id="proof_leaf_certificates",
                backend="python_exact",
                kind="insufficient_genuine_leaves",
                message=(
                    "proof assembly is not a genuine multi-leaf assembly: C3 "
                    "requires >=2 independently-recomputed leaves (a single "
                    "honest leaf is C2; decorative or trivial-modulus branches "
                    "do not count)"
                ),
                details=(
                    f"genuine independently-recomputed leaves={sorted(genuine)}; "
                    f"assembled={sorted(graph.assembled)}",
                ),
            ),
            c3_certified=False,
        )

    return _LeafCertificateResult(
        check=verified_check(
            id="proof_leaf_certificates",
            backend="python_exact",
            kind="proof_leaf_certificates",
            message="all assembled leaves reference independently verified certificates",
            details=tuple(
                _certificate_detail(leaf_id, graph.leaf_certificates[leaf_id])
                for leaf_id in sorted(graph.assembled)
            ),
        ),
        c3_certified=True,
    )


def _external_check_index(
    verified_external_checks: tuple[CertificationCheck, ...],
) -> dict[str, tuple[CertificationCheck, ...]]:
    checks_by_id: dict[str, list[CertificationCheck]] = {}
    for check in verified_external_checks:
        if check.status is not VerificationStatus.VERIFIED:
            continue
        checks_by_id.setdefault(check.id, []).append(check)
    return {
        check_id: tuple(checks)
        for check_id, checks in checks_by_id.items()
    }


def _external_leaf_binding_error(
    leaf_id: str,
    external_check_id: str,
    external_check_index: dict[str, tuple[CertificationCheck, ...]],
) -> str | None:
    """Return an error unless a verified external check binds this leaf."""

    checks = external_check_index.get(external_check_id, ())
    if not checks:
        return None
    bound_leaf_ids = tuple(
        leaf
        for check in checks
        for leaf in _certified_leaf_ids(check)
    )
    if not bound_leaf_ids:
        return (
            f"leaf {leaf_id} cites external check {external_check_id}, but verified "
            "check does not bind a certified leaf id"
        )
    if leaf_id in bound_leaf_ids:
        return None
    return (
        f"leaf {leaf_id} cites external check {external_check_id}, but verified "
        f"check binds leaf ids {sorted(set(bound_leaf_ids))}"
    )


def _certified_leaf_ids(check: CertificationCheck) -> tuple[str, ...]:
    leaf_ids: list[str] = []
    for detail in check.details:
        if not detail.startswith(_LEAF_BINDING_PREFIX):
            prove_leaf = re.match(r"prove_leaf:\s+([A-Z][A-Za-z0-9_]*)\b", detail)
            if prove_leaf is None:
                continue
            leaf_id = prove_leaf.group(1)
        else:
            leaf_id = detail.removeprefix(_LEAF_BINDING_PREFIX).strip()
        if re.fullmatch(r"[A-Z][A-Za-z0-9_]*", leaf_id) is not None:
            leaf_ids.append(leaf_id)
    return tuple(leaf_ids)


def _genuine_leaf_ids(graph: _Graph) -> set[str]:
    """Assembled leaves that count as genuine independently-recomputed leaves.

    Solver and external-oracle certificates are always genuine: each is a real,
    independent recomputation of a value/fact and stands on its own (two such
    leaves hanging off the same premise are two independent recomputes -- e.g.
    stage-30 ``L_p``/``L_q``, verified_goal 58-62 ``L1``/``L2``).

    A ``branch_exhaustive`` certificate is different: it is an exhaustive case
    split, not a recomputation. It only advances the proof when something
    *consumes* the split. The gaming vector (AuditD hole #1) is a decorative
    ``branch_exhaustive`` glued into the assembly that nothing depends on -- two
    such parallel branches hung off the premise used to fake a two-leaf C3 with
    no proof content (``answer=42`` decorated by an unrelated mod-2 and mod-3
    coverage). So a branch leaf counts ONLY when it is load-bearing: some node
    ``depends_on`` it (it feeds another leaf/the conclusion). A branch that
    nothing depends on -- whether or not a real-recompute leaf is also present --
    is decoration and does NOT count. (There is no longer a "pure case proof"
    escape hatch: a case split with no consumer is exactly the decorative
    pattern, and two bare parallel branch coverages are indistinguishable from
    the fake, so neither grants C3. A genuine case proof routes the split into a
    consuming leaf, e.g. 19.7 ``L_cases`` -> ``L_qr``.)

    Non-trivial modulus (>= 2) is still required so singleton/trivial branches
    never count even when load-bearing.
    """

    depended_on: set[str] = set()
    for sources in graph.edges.values():
        depended_on |= sources

    certificates = {
        leaf_id: graph.leaf_certificates[leaf_id]
        for leaf_id in graph.assembled & graph.leaf_certificates.keys()
    }

    genuine: set[str] = set()
    for leaf_id, certificate in certificates.items():
        if certificate.branch_modulus is not None:
            modulus = certificate.branch_modulus
            non_trivial = modulus is not None and modulus >= 2
            load_bearing = leaf_id in depended_on
            if non_trivial and load_bearing:
                genuine.add(leaf_id)
            continue
        # solver_index or external_check_id -> a real independent recompute.
        genuine.add(leaf_id)
    return genuine


def _branch_certificate_errors(leaf_id: str, certificate: _LeafCertificate) -> list[str]:
    assert certificate.branch_modulus is not None
    modulus = certificate.branch_modulus
    residues = certificate.branch_residues
    if modulus <= 0:
        return [f"leaf {leaf_id} branch certificate uses nonpositive modulus {modulus}"]
    normalized = {residue % modulus for residue in residues}
    expected = set(range(modulus))
    if normalized != expected:
        return [
            f"leaf {leaf_id} branch certificate residues {sorted(normalized)} "
            f"do not cover modulus {modulus}"
        ]
    return []


def _certificate_detail(leaf_id: str, certificate: _LeafCertificate) -> str:
    if certificate.branch_modulus is not None:
        return f"{leaf_id}->branch_exhaustive:{certificate.branch_modulus}"
    if certificate.external_check_id is not None:
        return f"{leaf_id}->{certificate.external_check_id}"
    return f"{leaf_id}->solver_{certificate.solver_index}"


def _cycle(edges: dict[str, set[str]]) -> tuple[str, ...]:
    visiting: set[str] = set()
    visited: set[str] = set()
    stack: list[str] = []

    def visit(node: str) -> tuple[str, ...]:
        if node in visiting:
            start = stack.index(node)
            return tuple(stack[start:] + [node])
        if node in visited:
            return ()
        visiting.add(node)
        stack.append(node)
        for source in sorted(edges.get(node, ())):
            found = visit(source)
            if found:
                return found
        stack.pop()
        visiting.remove(node)
        visited.add(node)
        return ()

    for node in sorted(edges):
        found = visit(node)
        if found:
            return found
    return ()
