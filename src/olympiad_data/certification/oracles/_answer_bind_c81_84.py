"""Cluster answer binders for the stage 71-84 breadth band (see _answer_bind).

Each binder recomputes the canonical answer for its substage from the payload's
VERIFIED check fields (op-recomputed => canonical for recompute ops; canonical
witness recomputed from grounded inputs for sufficiency ops) and returns the
answer STRING the generator emits. Return None (raise _Skip) when the payload
does not carry this substage's answer-bearing op, so oracle-level op fixtures
that reuse the substage name for a different op stay unbound (lenient).

Roots covered: 81 (topology lite), 82 (category lite), 83 (cross-domain
synthesis II), 84 (broad proof capstone). See
``olympiad_data.generators.verified_goal_breadth_c4`` for the generator this
mirrors byte-for-byte.
"""

from __future__ import annotations

from olympiad_data.certification.oracles._answer_bind import (  # noqa: F401
    _Skip,
    _find,
    _fs,
    _g_from4,
    _gfmt,
    _has,
    _int,
    _rat,
    register_binders,
)

BINDERS: dict = {}


# ===========================================================================
# Stage 81 -- topology of spaces lite.
# ===========================================================================


def _b_81_1(checks: list[dict]) -> str:
    c = _find(checks, "metric_axioms_table")
    is_metric = c.get("is_metric")
    if not isinstance(is_metric, bool):
        raise _Skip("81.1 is_metric missing")
    return "metric" if is_metric else "not_metric"


def _b_81_2(checks: list[dict]) -> str:
    c = _find(checks, "ball_membership")
    kind = c.get("kind")
    if kind == "real_line":
        points = c.get("points")
        if not isinstance(points, list) or not points:
            raise _Skip("81.2 real_line points shape")
        total = 0
        count = 0
        for row in points:
            if not isinstance(row, list) or len(row) != 2 or not isinstance(row[1], bool):
                raise _Skip("81.2 point row shape")
            total += 1
            if row[1]:
                count += 1
        return f"inside={count}/{total}"
    if kind == "finite":
        members = c.get("members")
        if not isinstance(members, list):
            raise _Skip("81.2 finite members shape")
        return f"|B|={len(members)}"
    raise _Skip(f"81.2 unsupported kind {kind!r}")


def _b_81_3(checks: list[dict]) -> str:
    c = _find(checks, "subspace_separation")
    connected = c.get("connected")
    if not isinstance(connected, bool):
        raise _Skip("81.3 connected missing")
    return "connected" if connected else "disconnected"


def _b_81_4(checks: list[dict]) -> str:
    c = _find(checks, "finite_subcover_gate")
    compact = c.get("compact")
    if not isinstance(compact, bool):
        raise _Skip("81.4 compact missing")
    return "compact" if compact else "not_compact"


def _b_81_5(checks: list[dict]) -> str:
    c = _find(checks, "preimage_open_gate")
    continuous = c.get("continuous")
    if not isinstance(continuous, bool):
        raise _Skip("81.5 continuous missing")
    return "continuous" if continuous else "discontinuous"


def _b_81_6(checks: list[dict]) -> str:
    c = _find(checks, "bfs_frontiers")
    edges = c.get("edges")
    reachable = c.get("reachable")
    if not isinstance(edges, list) or not isinstance(reachable, list):
        raise _Skip("81.6 shape")
    vertices: set = set()
    for edge in edges:
        if not isinstance(edge, list) or len(edge) != 2:
            raise _Skip("81.6 edge shape")
        vertices.add(edge[0])
        vertices.add(edge[1])
    if not vertices:
        raise _Skip("81.6 empty graph")
    is_connected = set(reachable) == vertices
    return "path_connected" if is_connected else "disconnected"


def _b_81_7(checks: list[dict]) -> str:
    c = _find(checks, "open_set_count_invariant")
    possible = c.get("homeomorphic_possible")
    if not isinstance(possible, bool):
        raise _Skip("81.7 homeomorphic_possible missing")
    return "possible" if possible else "impossible"


def _b_81_8(checks: list[dict]) -> str:
    _find(checks, "metric_axioms_table")
    c = _find(checks, "ball_membership")
    if c.get("kind") != "finite":
        raise _Skip("81.8 requires finite ball_membership")
    members = c.get("members")
    if not isinstance(members, list):
        raise _Skip("81.8 members shape")
    return f"|B|={len(members)}"


# ===========================================================================
# Stage 82 -- category and structure-preserving maps lite.
# ===========================================================================


def _b_82_1(checks: list[dict]) -> str:
    c = _find(checks, "finite_compose_eq")
    if c.get("composable", True) is not True:
        raise _Skip("82.1 not composable")
    g = c.get("g")
    if not isinstance(g, list) or not g:
        raise _Skip("82.1 g shape")
    for row in g:
        if not isinstance(row, list) or len(row) != 2 or row[0] != row[1]:
            raise _Skip("82.1 g is not the identity map")
    # Blended negative case declares a composite that differs from id∘f (expected
    # False); the op verifies the inequality, so bind the answer to that verdict.
    if c.get("expected", True) is False:
        return "id_law_violated"
    return "id_law_holds"


def _b_82_2(checks: list[dict]) -> str:
    c = _find(checks, "finite_compose_eq")
    composable = c.get("composable", True)
    if not isinstance(composable, bool):
        raise _Skip("82.2 composable missing")
    if not composable:
        return "not_composable"
    expected = c.get("expected", True)
    if expected is False:
        return "composite_neq"
    if expected is True:
        return "composed"
    raise _Skip("82.2 expected flag shape")


def _b_82_3(checks: list[dict]) -> str:
    c = _find(checks, "diagram_commute_table")
    commutes = c.get("commutes")
    if not isinstance(commutes, bool):
        raise _Skip("82.3 commutes missing")
    return "commutes" if commutes else "broken"


def _b_82_4(checks: list[dict]) -> str:
    """The paired value AT a disclosed element, recomputed from f and g.

    This returned the constant `pairing_ok`/`copair_ok` until 2026-08-01 -- the
    construction's own name, so each lane had exactly ONE possible answer and
    the 10-15x answer weighting landed on a token already implied by the word
    `product` in the question. Worse, the lane had to be disclosed (it fixes the
    trace shape), so the answer was strictly copyable. Reporting the value at a
    named element makes the answer a function of the tables instead.

    Recomputed from `f`/`g` rather than read out of `pairing`/`copair`, so this
    agrees with the op only when the op's own recomputation agreed -- the tables
    and the membership of `query` are both verified by `_product_pairing`.
    """
    c = _find(checks, "product_pairing")
    kind = c.get("kind", "product")
    raw = c.get("query")
    if raw is None:
        raise _Skip("82.4 product_pairing has no query element")
    f_table = {row[0]: row[1] for row in c.get("f", []) if isinstance(row, list)}
    g_table = {row[0]: row[1] for row in c.get("g", []) if isinstance(row, list)}
    if kind == "product":
        if raw not in f_table or raw not in g_table:
            raise _Skip(f"82.4 query {raw!r} outside the shared domain")
        return f"pair@{raw}=({f_table[raw]},{g_table[raw]})"
    if kind == "coproduct":
        if not isinstance(raw, list) or len(raw) != 2:
            raise _Skip("82.4 coproduct query must be a [tag, element] pair")
        side, element = raw
        source = f_table if side == "inl" else g_table
        if element not in source:
            raise _Skip(f"82.4 query {raw!r} outside the tagged sum")
        return f"copair@{side}{element}={source[element]}"
    raise _Skip(f"82.4 unsupported kind {kind!r}")


def _b_82_5(checks: list[dict]) -> str:
    c = _find(checks, "functor_preserves_composite")
    preserved = c.get("preserved")
    if not isinstance(preserved, bool):
        raise _Skip("82.5 preserved missing")
    return "functorial" if preserved else "violated"


def _b_82_6(checks: list[dict]) -> str:
    c = _find(checks, "naturality_table")
    natural = c.get("natural")
    if not isinstance(natural, bool):
        raise _Skip("82.6 natural missing")
    # "commutes" (was "natural" until 2026-07-26): renamed to stop colliding
    # with this stage's own title "Naturality Squares" (a literal substring,
    # scored as a leak on every "natural" draw). Mirrors 82.3's naming.
    return "commutes" if natural else "broken"


def _b_82_7(checks: list[dict]) -> str:
    c = _find(checks, "quotient_factor_gate")
    factors = c.get("factors")
    if not isinstance(factors, bool):
        raise _Skip("82.7 factors missing")
    return "factors" if factors else "no_factor"


def _b_82_8(checks: list[dict]) -> str:
    # DECIDE task: verdict recomputed from the composability + functoriality
    # bits (mirrors 27.5/27.6's positive/negative recompute-and-bind pattern).
    compose = _find(checks, "finite_compose_eq")
    functor = _find(checks, "functor_preserves_composite")
    _find(checks, "handoff_eq")
    composable = compose.get("composable", True)
    preserved = functor.get("preserved")
    if not isinstance(composable, bool) or not isinstance(preserved, bool):
        raise _Skip("82.8 composable/preserved flag shape")
    if composable is not True or preserved is not True:
        return "structure_violated"
    return "structure_preserved"


# ===========================================================================
# Stage 83 -- cross-domain synthesis II.
# ===========================================================================


def _b_83_1(checks: list[dict]) -> str:
    _find(checks, "cov_matrix_psd")
    c = _find(checks, "eig_2x2_rational")
    eigs = c.get("eigs")
    if not isinstance(eigs, list) or len(eigs) != 2:
        raise _Skip("83.1 eigs shape")
    return f"eigs={_fs(_rat(eigs[0]))},{_fs(_rat(eigs[1]))}"


def _b_83_2(checks: list[dict]) -> str:
    c = _find(checks, "normal_equations_2x2")
    unique = c.get("unique")
    if unique is False:
        return "no_unique_solution"
    if unique is True:
        solution = c.get("solution")
        if not isinstance(solution, list) or len(solution) != 2:
            raise _Skip("83.2 solution shape")
        b0 = _rat(solution[0])
        b1 = _rat(solution[1])
        return f"beta=({_fs(b0)},{_fs(b1)})"
    raise _Skip("83.2 unique flag shape")


def _b_83_3(checks: list[dict]) -> str:
    mods = [c for c in checks if isinstance(c, dict) and c.get("op") == "mod"]
    if len(mods) != 3:
        raise _Skip("83.3 requires exactly 3 mod checks")
    m1 = _int(mods[0].get("modulus"))
    m2 = _int(mods[1].get("modulus"))
    combined = mods[2]
    modulus = _int(combined.get("modulus"))
    if modulus != m1 * m2:
        raise _Skip("83.3 combined modulus is not the product")
    residue = _int(combined.get("equals"))
    return f"x={residue} mod {modulus}"


def _b_83_4(checks: list[dict]) -> str:
    c = _find(checks, "bounded_square_min")
    if not _has(checks, "compare_ge"):
        raise _Skip("83.4 missing compare_ge anchor")
    minimum = _int(c.get("minimum"))
    return f"min={minimum}"


def _b_83_5(checks: list[dict]) -> str:
    c = _find(checks, "burnside")
    if not _has(checks, "sum"):
        raise _Skip("83.5 missing sum anchor")
    orbits = _int(c.get("equals"))
    return f"orbits={orbits}"


def _b_83_6(checks: list[dict]) -> str:
    circles = [c for c in checks if isinstance(c, dict) and c.get("op") == "circle_membership"]
    if len(circles) < 2:
        raise _Skip("83.6 requires at least 2 circle_membership checks")
    if not _has(checks, "dot_zero"):
        raise _Skip("83.6 missing dot_zero anchor")
    radius2 = _int(circles[0].get("radius2"))
    for c in circles:
        if _int(c.get("radius2")) != radius2:
            raise _Skip("83.6 radius2 mismatch across circle checks")
    return f"|iz|^2={radius2}"


def _b_83_7(checks: list[dict]) -> str:
    c = _find(checks, "normal_equations_2x2")
    if not _has(checks, "sum"):
        raise _Skip("83.7 missing sum anchor")
    solution = c.get("solution")
    if not isinstance(solution, list) or len(solution) != 2:
        raise _Skip("83.7 solution shape")
    b0 = _rat(solution[0])
    b1 = _rat(solution[1])
    return f"beta=({_fs(b0)},{_fs(b1)})"


def _b_83_8(checks: list[dict]) -> str:
    _find(checks, "cov_matrix_psd")
    _find(checks, "eig_2x2_rational")
    _find(checks, "handoff_eq")
    c = _find(checks, "rayleigh_max")
    top = _rat(c.get("max"))
    return f"max_var={_fs(top)}"


# ===========================================================================
# Stage 84 -- broad proof and verification capstone.
# ===========================================================================

# Keyed by the ORDERED precondition tuple, and deliberately re-typed here
# rather than imported from the generator: this module is the independent
# verifier, so a builder that reorders or renames a hypothesis has to fail
# certification rather than have the oracle agree with it by construction.
# `tests/certification/test_hypothesis_ledger_tables.py` asserts the two tables
# hold the same theorems, which is a different claim from sharing an object.
_LEDGER_NAMES = {
    ("continuous_on_ab", "differentiable_on_ab", "equal_endpoints"): "rolle",
    ("continuous_on_ab", "differentiable_on_ab"): "mvt",
    ("continuous_on_ab", "sign_change"): "ivt",
    ("continuous_on_ab", "differentiable_on_ab", "zero_derivative"): "constant_test",
    ("continuous_on_ab", "differentiable_on_ab", "positive_derivative"): "increasing_test",
    ("continuous_on_ab", "self_map"): "brouwer",
    ("continuous_on_ab", "strictly_monotone"): "inverse_1d",
    ("continuous_on_ab",): "evt",
    ("differentiable_on_ab",): "darboux",
}


def _b_84_1(checks: list[dict]) -> str:
    c = _find(checks, "bfs_frontiers")
    if not _has(checks, "sum"):
        raise _Skip("84.1 missing sum anchor")
    frontiers = c.get("frontiers")
    if not isinstance(frontiers, list) or not frontiers:
        raise _Skip("84.1 frontiers shape")
    return f"layers={len(frontiers)}"


def _b_84_2(checks: list[dict]) -> str:
    c = _find(checks, "hypothesis_ledger_bind")
    preconditions = c.get("preconditions")
    if not isinstance(preconditions, list):
        raise _Skip("84.2 preconditions shape")
    name = _LEDGER_NAMES.get(tuple(preconditions))
    if name is None:
        raise _Skip("84.2 unrecognized ledger preconditions")
    all_bound = c.get("all_bound")
    if not isinstance(all_bound, bool):
        raise _Skip("84.2 all_bound missing")
    return f"{name}_applies" if all_bound else f"{name}_blocked"


def _b_84_3(checks: list[dict]) -> str:
    composes = [c for c in checks if isinstance(c, dict) and c.get("op") == "finite_compose_eq"]
    if len(composes) < 3:
        raise _Skip("84.3 requires 3 finite_compose_eq checks")
    # Blended negative case marks the wrong-order reversal check expected=False; the
    # op verifies the inequality, so bind the answer to that verdict.
    violated = any(c.get("expected", True) is False for c in composes)
    return "inverse_reversal_violated" if violated else "inverse_reversal_holds"


def _b_84_4(checks: list[dict]) -> str:
    c = _find(checks, "induction_certificate")
    base_n = _int(c.get("base_n"))
    replay_to = _int(c.get("replay_to"))
    return f"replayed_n={base_n}..{replay_to}"


def _b_84_5(checks: list[dict]) -> str:
    c = _find(checks, "exhaustive_residue_cases")
    hit = c.get("target_hit")
    if not isinstance(hit, bool):
        raise _Skip("84.5 target_hit missing")
    return "attained" if hit else "no_solution"


def _b_84_6(checks: list[dict]) -> str:
    c = _find(checks, "ext_euclid_witness")
    inverse = _int(c.get("inverse"))
    return f"inv={inverse}"


def _b_84_7(checks: list[dict]) -> str:
    mods = [c for c in checks if isinstance(c, dict) and c.get("op") == "mod"]
    if len(mods) != 2:
        raise _Skip("84.7 requires exactly 2 mod checks")
    if not _has(checks, "square"):
        raise _Skip("84.7 missing square anchor")
    modulus = _int(mods[1].get("modulus"))
    residue = _int(mods[1].get("equals"))
    return f"n2={residue} mod {modulus}"


def _b_84_8(checks: list[dict]) -> str:
    c = _find(checks, "handoff_eq")
    expected = c.get("expected", True)
    if expected is False:
        if c.get("source") == c.get("target"):
            raise _Skip("84.8 stale branch requires a genuine mismatch")
        return "artifact_stale"
    if expected is True:
        if not _has(checks, "eq"):
            raise _Skip("84.8 missing eq anchor")
        if c.get("source") != c.get("target"):
            raise _Skip("84.8 handoff mismatch")
        return "artifact_accepted"
    raise _Skip("84.8 expected flag shape")


def _b_84_9(checks: list[dict]) -> str:
    composes = [c for c in checks if isinstance(c, dict) and c.get("op") == "finite_compose_eq"]
    if len(composes) < 2:
        raise _Skip("84.9 requires 2 finite_compose_eq checks")
    if not _has(checks, "hypothesis_ledger_bind"):
        raise _Skip("84.9 missing ledger anchor")
    c = _find(checks, "sum")
    n = _int(c.get("equals"))
    return f"orbit_stab={n}"


def _b_84_10(checks: list[dict]) -> str:
    _find(checks, "tree_edges")
    if not _has(checks, "sum"):
        raise _Skip("84.10 missing anchors")
    # "layers={count}" (was "tree_n={n}_e={n-1}" until 2026-07-26): both n and
    # n-1 were already stated verbatim in the surface, so the old answer was
    # a shallow readout, not a consequence of the BFS the trace performs.
    # Mirrors sibling 84.1's identical bind.
    c = _find(checks, "bfs_frontiers")
    frontiers = c.get("frontiers")
    if not isinstance(frontiers, list) or not frontiers:
        raise _Skip("84.10 frontiers shape")
    return f"layers={len(frontiers)}"


BINDERS.update({
    # Stage 81
    "81.1": _b_81_1, "81.2": _b_81_2, "81.3": _b_81_3, "81.4": _b_81_4,
    "81.5": _b_81_5, "81.6": _b_81_6, "81.7": _b_81_7, "81.8": _b_81_8,
    # Stage 82
    "82.1": _b_82_1, "82.2": _b_82_2, "82.3": _b_82_3, "82.4": _b_82_4,
    "82.5": _b_82_5, "82.6": _b_82_6, "82.7": _b_82_7, "82.8": _b_82_8,
    # Stage 83
    "83.1": _b_83_1, "83.2": _b_83_2, "83.3": _b_83_3, "83.4": _b_83_4,
    "83.5": _b_83_5, "83.6": _b_83_6, "83.7": _b_83_7, "83.8": _b_83_8,
    # Stage 84
    "84.1": _b_84_1, "84.2": _b_84_2, "84.3": _b_84_3, "84.4": _b_84_4,
    "84.5": _b_84_5, "84.6": _b_84_6, "84.7": _b_84_7, "84.8": _b_84_8,
    "84.9": _b_84_9, "84.10": _b_84_10,
})

register_binders(BINDERS)
