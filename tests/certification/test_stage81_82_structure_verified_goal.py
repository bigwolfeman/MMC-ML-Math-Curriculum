"""Accept + refute tests for the stage 81/82 topology and category ops.

81.7 open-set-count and 82.7 quotient-factoring payloads are the PLAN worked
examples. Topology payloads are validated as genuine topologies (empty/full
set, closure under union/intersection) before any continuity verdict.
"""

from __future__ import annotations

from _breadth_payload_fixture import assert_certifies, assert_refutes

_S81 = {"stage": "81.7", "check_id": "verified_topology_exact"}
_S82 = {"stage": "82.7", "check_id": "verified_category_exact"}


# --- metric_axioms_table --------------------------------------------------------

_METRIC_OK = {
    "op": "metric_axioms_table",
    "points": [0, 1, 2],
    "d": [[0, 1, [1, 1]], [0, 2, [2, 1]], [1, 2, [1, 1]]],
    "is_metric": True,
    "tight_triple": [0, 1, 2],
}


def test_metric_axioms_certifies_metric_and_non_metric():
    non_metric = {
        "op": "metric_axioms_table",
        "points": [0, 1, 2],
        "d": [[0, 1, [1, 1]], [0, 2, [3, 1]], [1, 2, [1, 1]]],
        "is_metric": False,
    }
    assert_certifies([_METRIC_OK, non_metric], **_S81)


def test_metric_axioms_refutes_triangle_violation_claimed_metric():
    bad = {**_METRIC_OK, "d": [[0, 1, [1, 1]], [0, 2, [3, 1]], [1, 2, [1, 1]]]}
    assert_refutes([bad], **_S81)


def test_metric_axioms_refutes_non_tight_triple():
    bad = {**_METRIC_OK, "d": [[0, 1, [1, 1]], [0, 2, [3, 2]], [1, 2, [1, 1]]]}
    assert_refutes([bad], **_S81)


def test_metric_axioms_refutes_missing_pair():
    bad = {**_METRIC_OK, "d": [[0, 1, [1, 1]], [1, 2, [1, 1]]]}
    assert_refutes([bad], **_S81)


# --- ball_membership --------------------------------------------------------------

_BALL_FINITE = {
    "op": "ball_membership",
    "kind": "finite",
    "points": ["a", "b", "c"],
    "d": [["a", "b", [1, 1]], ["a", "c", [3, 1]], ["b", "c", [1, 1]]],
    "center": "a",
    "radius": [1, 1],
    "open": False,
    "members": ["a", "b"],
}


def test_ball_membership_certifies_real_line_and_finite():
    assert_certifies(
        [
            {
                "op": "ball_membership",
                "kind": "real_line",
                "center": [0, 1],
                "radius": [1, 1],
                "open": True,
                "points": [[[1, 2], True], [[1, 1], False], [[-2, 1], False]],
            },
            {
                "op": "ball_membership",
                "kind": "real_line",
                "center": [0, 1],
                "radius": [1, 1],
                "open": False,
                "points": [[[1, 1], True]],
            },
            _BALL_FINITE,
        ],
        **_S81,
    )


def test_ball_membership_refutes_boundary_point_in_open_ball():
    assert_refutes(
        [
            {
                "op": "ball_membership",
                "kind": "real_line",
                "center": [0, 1],
                "radius": [1, 1],
                "open": True,
                "points": [[[1, 1], True]],
            }
        ],
        **_S81,
    )


def test_ball_membership_refutes_wrong_finite_members():
    assert_refutes([{**_BALL_FINITE, "members": ["a", "b", "c"]}], **_S81)


# --- subspace_separation --------------------------------------------------------------

_SEPARATION_OK = {
    "op": "subspace_separation",
    "kind": "witness",
    "X": [[0, 1], [1, 1]],
    "U": [[0, 1]],
    "V": [[1, 1]],
    "U_interval": [[-1, 2], [1, 2]],
    "V_interval": [[1, 2], [3, 2]],
    "connected": False,
}


def test_subspace_separation_certifies_interval_and_witness():
    assert_certifies(
        [
            {"op": "subspace_separation", "kind": "interval", "lo": [0, 1], "hi": [1, 1], "connected": True},
            _SEPARATION_OK,
        ],
        **_S81,
    )


def test_subspace_separation_refutes_witness_claiming_connected():
    assert_refutes([{**_SEPARATION_OK, "connected": True}], **_S81)


def test_subspace_separation_refutes_non_covering_parts():
    bad = {**_SEPARATION_OK, "X": [[0, 1], [1, 1], [5, 1]]}
    assert_refutes([bad], **_S81)


# --- finite_subcover_gate ----------------------------------------------------------------


def test_finite_subcover_certifies_both_kinds():
    assert_certifies(
        [
            {"op": "finite_subcover_gate", "kind": "finite_space", "points": [0, 1, 2], "compact": True},
            {"op": "finite_subcover_gate", "kind": "unit_open_interval", "compact": False, "N": 5, "missing_point": [1, 10]},
        ],
        **_S81,
    )


def test_finite_subcover_refutes_covered_missing_point():
    assert_refutes(
        [{"op": "finite_subcover_gate", "kind": "unit_open_interval", "compact": False, "N": 5, "missing_point": [1, 2]}],
        **_S81,
    )


def test_finite_subcover_refutes_unit_interval_claimed_compact():
    assert_refutes(
        [{"op": "finite_subcover_gate", "kind": "unit_open_interval", "compact": True, "N": 5, "missing_point": [1, 10]}],
        **_S81,
    )


# --- preimage_open_gate --------------------------------------------------------------------

_SIERPINSKI = {
    "X": [0, 1],
    "Y": [0, 1],
    "opens_X": [[], [0], [0, 1]],
    "opens_Y": [[], [1], [0, 1]],
}


def test_preimage_open_gate_certifies_continuous_and_discontinuous():
    assert_certifies(
        [
            # Constant-0 map is continuous into (Y, {∅,{1},Y}).
            {"op": "preimage_open_gate", **_SIERPINSKI, "f_table": [[0, 0], [1, 0]], "continuous": True},
            # Identity is not: preimage of {1} is {1}, not open in X.
            {"op": "preimage_open_gate", **_SIERPINSKI, "f_table": [[0, 0], [1, 1]], "continuous": False, "witness": [1]},
        ],
        **_S81,
    )


def test_preimage_open_gate_refutes_discontinuous_claimed_continuous():
    assert_refutes(
        [{"op": "preimage_open_gate", **_SIERPINSKI, "f_table": [[0, 0], [1, 1]], "continuous": True}],
        **_S81,
    )


def test_preimage_open_gate_refutes_non_topology():
    bad = {**_SIERPINSKI, "opens_X": [[], [0]]}  # missing the full set
    assert_refutes(
        [{"op": "preimage_open_gate", **bad, "f_table": [[0, 0], [1, 0]], "continuous": True}],
        **_S81,
    )


# --- open_set_count_invariant (PLAN §2/81.7 example) ------------------------------------------

_COUNT_OK = {
    "op": "open_set_count_invariant",
    "opens_x": [[], [0], [1], [0, 1]],
    "opens_y": [[], [0, 1]],
    "count_x": 4,
    "count_y": 2,
    "homeomorphic_possible": False,
}


def test_open_set_count_certifies_plan_example():
    assert_certifies([_COUNT_OK], **_S81)


def test_open_set_count_refutes_false_possibility_claim():
    assert_refutes([{**_COUNT_OK, "homeomorphic_possible": True}], **_S81)


def test_open_set_count_refutes_wrong_count():
    assert_refutes([{**_COUNT_OK, "count_x": 3}], **_S81)


# =============================================================================
# Stage 82
# =============================================================================

_COMPOSE_OK = {
    "op": "finite_compose_eq",
    "f": [[0, "a"], [1, "b"]],
    "g": [["a", "x"], ["b", "y"]],
    "composite": [[0, "x"], [1, "y"]],
    "composable": True,
}


def test_finite_compose_certifies_composition_and_mismatch_forms():
    assert_certifies(
        [
            _COMPOSE_OK,
            # Middle-object mismatch: ran(f) not inside dom(g).
            {"op": "finite_compose_eq", "f": [[0, "a"], [1, "z"]], "g": [["a", "x"]], "composable": False},
            # Same-shape reject twin: a wrong composite declared as unequal.
            {**_COMPOSE_OK, "composite": [[0, "y"], [1, "y"]], "expected": False},
        ],
        **_S82,
    )


def test_finite_compose_refutes_wrong_composite():
    assert_refutes([{**_COMPOSE_OK, "composite": [[0, "y"], [1, "y"]]}], **_S82)


def test_finite_compose_refutes_false_composability_claim():
    assert_refutes(
        [{"op": "finite_compose_eq", "f": [[0, "a"], [1, "z"]], "g": [["a", "x"]], "composable": True, "composite": [[0, "x"]]}],
        **_S82,
    )


# --- diagram_commute_table ----------------------------------------------------------------

_SQUARE_OK = {
    "op": "diagram_commute_table",
    "top": [[0, "a"]],
    "right": [["a", "p"]],
    "left": [[0, "b"]],
    "bottom": [["b", "p"]],
    "commutes": True,
}


def test_diagram_commute_certifies_commuting_and_broken_squares():
    broken = {
        **_SQUARE_OK,
        "bottom": [["b", "q"]],
        "commutes": False,
        "witness": 0,
    }
    assert_certifies([_SQUARE_OK, broken], **_S82)


def test_diagram_commute_refutes_broken_square_claimed_commuting():
    assert_refutes([{**_SQUARE_OK, "bottom": [["b", "q"]]}], **_S82)


def test_diagram_commute_refutes_bad_witness():
    assert_refutes(
        [{**_SQUARE_OK, "commutes": False, "witness": 0}],
        **_S82,
    )


# --- functor_preserves_composite ---------------------------------------------------------------

_FUNCTOR_OK = {
    "op": "functor_preserves_composite",
    "f": [[0, 1]],
    "g": [[1, 2]],
    "Ff": [["x0", "x1"]],
    "Fg": [["x1", "x2"]],
    "Fgf": [["x0", "x2"]],
    "preserved": True,
}


def test_functor_preserves_certifies_including_violation_form():
    violating = {**_FUNCTOR_OK, "Fgf": [["x0", "x1"]], "preserved": False}
    assert_certifies([_FUNCTOR_OK, violating], **_S82)


def test_functor_preserves_refutes_false_preservation_claim():
    assert_refutes([{**_FUNCTOR_OK, "Fgf": [["x0", "x1"]]}], **_S82)


# --- naturality_table ---------------------------------------------------------------------------

_NATURAL_OK = {
    "op": "naturality_table",
    "Ff": [["p", "P"], ["q", "Q"]],
    "Gf": [["gp", "GP"], ["gq", "GQ"]],
    "eta_src": [["p", "gp"], ["q", "gq"]],
    "eta_dst": [["P", "GP"], ["Q", "GQ"]],
    "natural": True,
}


def test_naturality_certifies_natural_and_broken_components():
    broken = {
        **_NATURAL_OK,
        "eta_dst": [["P", "GQ"], ["Q", "GP"]],
        "natural": False,
        "witness": "p",
    }
    assert_certifies([_NATURAL_OK, broken], **_S82)


def test_naturality_refutes_broken_square_claimed_natural():
    assert_refutes(
        [{**_NATURAL_OK, "eta_dst": [["P", "GQ"], ["Q", "GP"]]}],
        **_S82,
    )


# --- quotient_factor_gate (PLAN §2/82.7 example) -------------------------------------------------

_QUOTIENT_OK = {
    "op": "quotient_factor_gate",
    "q": [[0, "a"], [1, "a"], [2, "b"]],
    "k": [[0, "z0"], [1, "z0"], [2, "z1"]],
    "factors": True,
    "induced": [["a", "z0"], ["b", "z1"]],
}


def test_quotient_factor_certifies_plan_example_and_reject_twin():
    non_factoring = {
        "op": "quotient_factor_gate",
        "q": [[0, "a"], [1, "a"], [2, "b"]],
        "k": [[0, "z0"], [1, "z1"], [2, "z1"]],
        "factors": False,
    }
    assert_certifies([_QUOTIENT_OK, non_factoring], **_S82)


def test_quotient_factor_refutes_false_factoring_claim():
    assert_refutes(
        [{**_QUOTIENT_OK, "k": [[0, "z0"], [1, "z1"], [2, "z1"]]}],
        **_S82,
    )


def test_quotient_factor_refutes_wrong_induced_map():
    assert_refutes(
        [{**_QUOTIENT_OK, "induced": [["a", "z1"], ["b", "z0"]]}],
        **_S82,
    )


# --- product_pairing -----------------------------------------------------------------------------

_PAIRING_OK = {
    "op": "product_pairing",
    "f": [[0, "a"], [1, "b"]],
    "g": [[0, "x"], [1, "y"]],
    "pairing": [[0, ["a", "x"]], [1, ["b", "y"]]],
}

_COPAIR_OK = {
    "op": "product_pairing",
    "kind": "coproduct",
    "f": [[0, "a"]],
    "g": [[5, "z"]],
    "copair": [[["inl", 0], "a"], [["inr", 5], "z"]],
}


def test_product_pairing_certifies_product_and_coproduct():
    assert_certifies([_PAIRING_OK, _COPAIR_OK], **_S82)


def test_product_pairing_refutes_swapped_coordinates():
    assert_refutes([{**_PAIRING_OK, "pairing": [[0, ["x", "a"]], [1, ["b", "y"]]]}], **_S82)


def test_product_pairing_refutes_misrouted_copair():
    assert_refutes(
        [{**_COPAIR_OK, "copair": [[["inl", 0], "z"], [["inr", 5], "a"]]}],
        **_S82,
    )
