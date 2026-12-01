"""Exact finite discrete-structures certification oracle for Stage 35."""

from __future__ import annotations

import base64
import json

from olympiad_data.certification.levels import CertificationLevel
from olympiad_data.certification.oracles import OracleCertification, refuted_check, verified_check
# INDEPENDENT recompute: the oracle must NOT reuse core.exact_finite (the module
# the generator computes with) or a bug/monkeypatch there would fool both the
# generator and this "verifier" identically. _independent_finite is a separate
# implementation with byte-identical output on valid inputs.
from olympiad_data.certification.oracles._independent_finite import (
    cartesian_product,
    compose_maps,
    cover_relations,
    dfa_run,
    graph_connected,
    graph_degrees,
    image_set,
    inverse_map,
    is_antisymmetric,
    is_partition,
    is_reflexive,
    is_surjective,
    is_symmetric,
    is_total_map,
    is_transitive,
    reflexive_closure,
    render_list,
    render_map,
    render_rel,
    sorted_unique,
    transitive_closure,
)
from olympiad_data.core.types import Domain
from olympiad_data.generators.base import Problem
from olympiad_data.traces.strategy import StrategyTraceValidationReport


def _poset_width(domain: list, relation) -> int:
    """Max antichain size (Dilworth width), reimplemented independently of
    the generator's `_poset_width` (same discipline as the rest of this
    file's `_independent_finite` import: a shared-bug blind spot would fool
    both the generator and a "verifier" that reused its code identically).
    Brute-force over subsets is fine at |D|<=4."""
    relset = {tuple(p) for p in relation}

    def comparable(x, y):
        return (x, y) in relset or (y, x) in relset

    n = len(domain)
    best = 1 if domain else 0
    for mask in range(1, 1 << n):
        elems = [domain[i] for i in range(n) if mask & (1 << i)]
        if len(elems) <= best:
            continue
        if all(not comparable(elems[i], elems[j]) for i in range(len(elems)) for j in range(i + 1, len(elems))):
            best = len(elems)
    return best


def _certify_disc_assembly(problem: Problem, data: dict) -> OracleCertification:
    """Honest 2-leaf assembly: independently recompute injectivity AND
    surjectivity, emit one verified check per leaf."""
    mapping, cod = data["mapping"], data["codomain"]
    image = image_set(mapping)
    inj = len(image) == len(mapping)
    surj = is_surjective(cod, mapping)
    expected = (f"injective={str(inj).lower()};surjective={str(surj).lower()};"
                f"bijective={str(inj and surj).lower()}")
    if problem.answer != expected:
        return OracleCertification(checks=(refuted_check(
            id="disc_assembly", backend="python_exact", kind="discrete_structures_exact",
            message=f"answer {problem.answer!r} != recomputed {expected!r}"),))
    return OracleCertification(
        checks=(
            verified_check(id="disc_injective", backend="python_exact", kind="discrete_structures_exact",
                           message="assembly leaf: injectivity recomputed", details=("certifies_leaf=L_i", f"injective={str(inj).lower()}")),
            verified_check(id="disc_surjective", backend="python_exact", kind="discrete_structures_exact",
                           message="assembly leaf: surjectivity recomputed", details=("certifies_leaf=L_s", f"surjective={str(surj).lower()}")),
        ),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


def certify(problem: Problem, trace_report: StrategyTraceValidationReport) -> OracleCertification:
    if problem.domain is not Domain.COMBINATORICS or not trace_report.valid:
        return OracleCertification()
    payload = _extract_payload(problem)
    if payload is None:
        return OracleCertification()
    if payload.get("family") == "disc_assembly":
        return _certify_disc_assembly(problem, payload)
    try:
        leaf_answer = _expected_answer(payload)
        expected_leaf = str(payload.get("expected_leaf_answer", payload.get("answer", "")))
        expected_problem_answer = str(payload["answer"])
    except Exception as exc:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="discrete_structures_exact",
                    backend="python_exact",
                    kind="discrete_structures_exact",
                    message=f"invalid discrete-structures payload: {exc}",
                ),
            )
        )
    if leaf_answer != expected_leaf:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="discrete_structures_exact",
                    backend="python_exact",
                    kind="discrete_structures_exact",
                    message=f"payload_answer={expected_leaf!r} independently_recomputed={leaf_answer!r}",
                ),
            )
        )
    if problem.answer != expected_problem_answer:
        return OracleCertification(
            checks=(
                refuted_check(
                    id="discrete_structures_exact",
                    backend="python_exact",
                    kind="discrete_structures_exact",
                    message=f"problem_answer={problem.answer!r} payload_answer={expected_problem_answer!r}",
                ),
            )
        )
    details = (f"family={payload['family']}", f"leaf_answer={leaf_answer}")
    leaf = payload.get("leaf")
    if isinstance(leaf, str):
        details = (f"certifies_leaf={leaf}",) + details
    return OracleCertification(
        checks=(
            verified_check(
                id="discrete_structures_exact",
                backend="python_exact",
                kind="discrete_structures_exact",
                message="exact discrete-structures payload independently recomputed",
                details=details,
            ),
        ),
        achieved_level=CertificationLevel.C2_PROOF_LEAF,
    )


# Families this oracle owns. Stage 35 shares Domain.COMBINATORICS with the
# probability (31) and boolean (34) oracles, all of which read ``cert_payload``;
# ignore payloads whose family this oracle does not own so a sibling stage's
# payload is not misread and refuted here.
_OWN_FAMILIES = frozenset({
    "set_operations", "cartesian_relation", "total_map", "map_classification",
    "composition_inverse", "equivalence_relation", "partition", "partial_order",
    "hasse_covers", "closures", "graph_basics", "dfa", "disc_assembly",
})


def _extract_payload(problem: Problem) -> dict[str, object] | None:
    cert_payload = getattr(problem, "cert_payload", None)
    if cert_payload:
        data = _loads_payload(cert_payload.strip())
        return data if data.get("family") in _OWN_FAMILIES else None
    for step in problem.steps:
        line = step.content.strip()
        if "discrete_structures" not in line:
            continue
        marker = "data="
        if marker not in line:
            continue
        return _loads_payload(line.split(marker, 1)[1])
    return None


def _loads_payload(text: str) -> dict[str, object]:
    if text.startswith("b64:"):
        text = base64.urlsafe_b64decode(text.removeprefix("b64:").encode("ascii")).decode("utf-8")
    return json.loads(text)


def _compact(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _expected_answer(data: dict[str, object]) -> str:
    family = data["family"]
    if family == "set_operations":
        left = list(data["left"])
        right = list(data["right"])
        return (f"union={render_list(sorted_unique(left + right))};"
                f"intersection={render_list(sorted(set(left) & set(right)))};"
                f"difference={render_list(sorted(set(left) - set(right)))}")
    if family == "cartesian_relation":
        product = set(cartesian_product(data["left"], data["right"]))
        relation = set(map(tuple, data["relation"]))
        return f"product_size={len(product)};relation_subset={str(relation.issubset(product)).lower()}"
    if family == "total_map":
        return "total_map" if is_total_map(data["domain"], data["codomain"], data["mapping"]) else "not_total_map"
    if family == "map_classification":
        mapping = data["mapping"]
        image = image_set(mapping)
        injective = len(image) == len(mapping)
        surjective = is_surjective(data["codomain"], mapping)
        return f"injective={str(injective).lower()};surjective={str(surjective).lower()};bijective={str(injective and surjective).lower()}"
    if family == "composition_inverse":
        composed = compose_maps(data["first"], data["second"])
        inv = inverse_map(data["first"])
        inv_str = render_map(inv) if inv is not None else "undefined"
        return f"composition={render_map(composed)};inverse={inv_str}"
    if family == "equivalence_relation":
        ok = is_reflexive(data["domain"], data["relation"]) and is_symmetric(data["relation"]) and is_transitive(data["relation"])
        return "equivalence_relation" if ok else "not_equivalence_relation"
    if family == "partition":
        return "partition" if is_partition(data["domain"], data["blocks"]) else "not_partition"
    if family == "partial_order":
        # verdict+witness (35.8): "partial_order"/"not_partial_order" alone
        # is one bit. The witness -- the poset's width when it holds, or
        # which invariant is false and its witnessing pair when not -- is
        # recomputed HERE from `domain`/`relation` only, never from the
        # generator's answer string, so a corrupted witness is refuted just
        # like a corrupted verdict. Branch order (antisymmetry checked
        # before transitivity) matches the generator's own trace so the two
        # never disagree about WHICH invariant gets reported when more than
        # one coincidentally fails.
        domain = list(data["domain"])
        relation = data["relation"]
        relset = {tuple(p) for p in relation}
        refl = is_reflexive(domain, relation)
        anti = is_antisymmetric(relation)
        trans = is_transitive(relation)
        if refl and anti and trans:
            return f"partial_order,width={_poset_width(domain, relation)}"
        if not anti:
            x, y = next((a, b) for a in domain for b in domain
                         if a != b and (a, b) in relset and (b, a) in relset)
            return f"not_partial_order,fails=antisymmetry@({x},{y})"
        if not trans:
            a, b, c = next((a, b, c) for a in domain for b in domain for c in domain
                            if a != b and b != c and (a, b) in relset and (b, c) in relset and (a, c) not in relset)
            return f"not_partial_order,fails=transitivity@({a},{c})"
        missing = next(x for x in domain if (x, x) not in relset)
        return f"not_partial_order,fails=reflexivity@({missing})"
    if family == "hasse_covers":
        return f"covers={render_rel(cover_relations(data['domain'], data['relation']))}"
    if family == "closures":
        return (f"reflexive={render_rel(reflexive_closure(data['domain'], data['relation']))};"
                f"transitive={render_rel(transitive_closure(data['relation']))}")
    if family == "graph_basics":
        degrees = graph_degrees(data["vertices"], data["edges"])
        return f"degrees={render_map(degrees)};connected={str(graph_connected(data['vertices'], data['edges'])).lower()}"
    if family == "dfa":
        final, accepted = dfa_run(
            start=str(data["start"]),
            accept=data["accept"],
            transitions=data["transitions"],
            word=str(data["word"]),
        )
        return f"state={final};accepted={str(accepted).lower()}"
    raise ValueError(f"unsupported family {family!r}")
