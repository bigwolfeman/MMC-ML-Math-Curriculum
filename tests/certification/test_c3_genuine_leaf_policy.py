"""Honest-C3 policy (maintainer ruling, 2026-07-19).

C3_PROOF_ASSEMBLY is a *genuine multi-leaf* assembly: it requires >=2
independently-recomputed proof leaves. A ``branch_exhaustive`` certificate
counts as a genuine leaf only when it does real case work -- a non-trivial
modulus (>=2) AND the branch leaf is load-bearing (some node depends on it).
A decorative branch (nothing consumes it) or a singleton/trivial modulus does
NOT count. Single honest computations are C2, not C3. Fail-closed.

These tests pin the policy on both the pure classifier and on real generated
curriculum, so the gaming vector (append ``branch_exhaustive: modulus=2`` to
reach C3) cannot silently return.
"""

from __future__ import annotations

import random

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.certification.oracles.proof_graph import (
    _Graph,
    _LeafCertificate,
    _genuine_leaf_ids,
)
from olympiad_data.generators.registry import GeneratorRegistry


def _graph(*, leaves: dict[str, _LeafCertificate], edges: dict[str, set[str]]):
    g = _Graph()
    g.assembled = set(leaves)
    g.leaf_certificates = dict(leaves)
    g.nodes = set(leaves) | {s for srcs in edges.values() for s in srcs} | set(edges)
    g.lemmas = set(leaves)
    g.edges = {k: set(v) for k, v in edges.items()}
    return g


def _external(leaf_id: str) -> _LeafCertificate:
    return _LeafCertificate(leaf_id=leaf_id, solver_index=None, solver_kind=None, external_check_id="oracle_x")


def _branch(leaf_id: str, modulus: int) -> _LeafCertificate:
    residues = tuple(range(max(modulus, 1)))
    return _LeafCertificate(leaf_id=leaf_id, solver_index=None, solver_kind=None, branch_modulus=modulus, branch_residues=residues)


def test_two_real_recompute_leaves_are_genuine():
    g = _graph(leaves={"L_a": _external("L_a"), "L_b": _external("L_b")}, edges={"L_a": {"P0"}, "L_b": {"P0"}})
    assert _genuine_leaf_ids(g) == {"L_a", "L_b"}


def test_decorative_branch_leaf_is_not_genuine():
    # L_aff is a real recompute; L_cases is a branch that nothing depends on.
    g = _graph(
        leaves={"L_aff": _external("L_aff"), "L_cases": _branch("L_cases", 2)},
        edges={"L_aff": {"P0"}, "L_cases": {"P0"}},  # nothing depends on L_cases
    )
    assert _genuine_leaf_ids(g) == {"L_aff"}  # decorative branch excluded -> single genuine leaf -> C2


def test_load_bearing_branch_leaf_is_genuine():
    # L_cases is consumed by L_qr: it does real case work.
    g = _graph(
        leaves={"L_cases": _branch("L_cases", 4), "L_qr": _external("L_qr")},
        edges={"L_cases": {"P0"}, "L_qr": {"H", "L_cases"}},  # L_qr depends on L_cases
    )
    assert _genuine_leaf_ids(g) == {"L_cases", "L_qr"}


def test_singleton_modulus_branch_never_counts():
    g = _graph(
        leaves={"L_x": _external("L_x"), "L_gate": _branch("L_gate", 1)},
        edges={"L_x": {"P0"}, "L_gate": {"P0", "L_x"}, "L_top": {"L_gate"}},  # even load-bearing
    )
    # modulus=1 is trivial -> excluded regardless of load-bearing.
    assert _genuine_leaf_ids(g) == {"L_x"}


def test_generated_19_1_affine_value_is_c2_not_gamed_c3():
    # 19.1 computes one affine value; the old fake parity branch used to prop it
    # to C3. Under the honest rule it is a single-leaf computation -> C2.
    name = GeneratorRegistry.for_stage("19.1", instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate(_rng=random.Random(19))
    report = build_certification_report(problem, policy="olympiad_certified")
    assert report.achieved_level is not CertificationLevel.C3_PROOF_ASSEMBLY


def test_generated_19_7_residue_contradiction_is_genuine_c3():
    # 19.7 is a genuine assembly: mod-4 case leaf (load-bearing, consumed by the
    # refutation leaf) + the quadratic-residue refutation leaf -> earns C3.
    name = GeneratorRegistry.for_stage("19.7", instantiate=False)[0]
    problem = GeneratorRegistry.get(name).generate(_rng=random.Random(19))
    report = build_certification_report(problem, policy="olympiad_certified")
    assert report.accepted
    assert report.achieved_level is CertificationLevel.C3_PROOF_ASSEMBLY
