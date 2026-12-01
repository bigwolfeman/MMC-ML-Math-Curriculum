"""Accept + refute tests for the stage 74/75 discrete + automata/logic ops.

All ledgers are replayed in full by the oracle; the refute cases include wrong
intermediate cells (not just wrong final answers) to prove the whole-table
contract. Knapsack payload is the PLAN §2/74.7 worked example.
"""

from __future__ import annotations

from _breadth_payload_fixture import assert_certifies, assert_refutes

_S74 = {"stage": "74.7", "check_id": "verified_discrete_algorithms_exact"}
_S75 = {"stage": "75.6", "check_id": "verified_automata_logic_exact"}


# --- induction_affine_recurrence ---------------------------------------------
# x_(n+1) = x/2 + 3, x0 = 2: B = 6, A = -4, x_n = 6 - 4*(1/2)^n.

_AFFINE_OK = {
    "op": "induction_affine_recurrence",
    "a": [1, 2], "b": [3, 1], "x0": [2, 1],
    "closed_A": [-4, 1], "closed_B": [6, 1],
    "base_n": 0, "replay": 5,
}


def test_induction_affine_certifies_generic_and_a_equals_one():
    assert_certifies(
        [
            _AFFINE_OK,
            {
                "op": "induction_affine_recurrence",
                "a": [1, 1], "b": [2, 1], "x0": [5, 1],
                "closed_A": [5, 1], "closed_B": [2, 1],
                "base_n": 0, "replay": 4,
            },
        ],
        **_S74,
    )


def test_induction_affine_refutes_wrong_constant():
    assert_refutes([{**_AFFINE_OK, "closed_A": [4, 1]}], **_S74)


# --- bfs_frontiers -------------------------------------------------------------

_BFS_OK = {
    "op": "bfs_frontiers",
    "edges": [[0, 1], [0, 2], [1, 3], [4, 5]],
    "start": 0,
    "directed": False,
    "frontiers": [[0], [1, 2], [3]],
    "reachable": [0, 1, 2, 3],
}


def test_bfs_frontiers_certifies():
    assert_certifies([_BFS_OK], **_S74)


def test_bfs_frontiers_refutes_wrong_frontier():
    assert_refutes([{**_BFS_OK, "frontiers": [[0], [1, 2, 3]]}], **_S74)


def test_bfs_frontiers_refutes_disconnected_vertex_claimed_reachable():
    assert_refutes([{**_BFS_OK, "reachable": [0, 1, 2, 3, 4]}], **_S74)


# Direction-sensitive graph: the back-edge 2->1 means directed BFS from 0 never
# reaches vertex 2, but undirected BFS does. This exercises the `directed` flag,
# which is inert on the symmetric _BFS_OK graph (anti-poison audit finding).
_BFS_DIRECTED_OK = {
    "op": "bfs_frontiers",
    "edges": [[0, 1], [2, 1]],
    "start": 0,
    "directed": True,
    "frontiers": [[0], [1]],
    "reachable": [0, 1],
}


def test_bfs_frontiers_certifies_directed():
    assert_certifies([_BFS_DIRECTED_OK], **_S74)


def test_bfs_frontiers_refutes_direction_mislabel():
    # Same declared frontiers/reachable but directed=False: undirected BFS reaches
    # vertex 2, producing a third frontier, so the direction mislabel is caught.
    assert_refutes([{**_BFS_DIRECTED_OK, "directed": False}], **_S74)


# --- topo_order -----------------------------------------------------------------

_DAG = [[0, 1], [0, 2], [1, 3], [2, 3]]


def test_topo_order_certifies_order_and_cycle_witness():
    assert_certifies(
        [
            {"op": "topo_order", "edges": _DAG, "order": [0, 1, 2, 3]},
            {"op": "topo_order", "edges": [[0, 1], [1, 2], [2, 0]], "cycle": [0, 1, 2]},
        ],
        **_S74,
    )


def test_topo_order_refutes_order_violating_edge():
    assert_refutes([{"op": "topo_order", "edges": _DAG, "order": [1, 0, 2, 3]}], **_S74)


def test_topo_order_refutes_fake_cycle():
    assert_refutes(
        [{"op": "topo_order", "edges": [[0, 1], [1, 2], [2, 0]], "cycle": [0, 2, 1]}],
        **_S74,
    )


# --- dijkstra_table ---------------------------------------------------------------

_DIJKSTRA_OK = {
    "op": "dijkstra_table",
    "edges_w": [["a", "b", 1], ["b", "c", 2], ["a", "c", 5], ["d", "e", 7]],
    "source": "a",
    "dists": [["a", 0], ["b", 1], ["c", 3], ["d", "inf"], ["e", "inf"]],
}


def test_dijkstra_table_certifies():
    assert_certifies([_DIJKSTRA_OK], **_S74)


def test_dijkstra_table_refutes_wrong_distance():
    bad = {**_DIJKSTRA_OK, "dists": [["a", 0], ["b", 1], ["c", 5], ["d", "inf"], ["e", "inf"]]}
    assert_refutes([bad], **_S74)


def test_dijkstra_table_refutes_reachable_vertex_claimed_infinite():
    bad = {**_DIJKSTRA_OK, "dists": [["a", 0], ["b", 1], ["c", "inf"], ["d", "inf"], ["e", "inf"]]}
    assert_refutes([bad], **_S74)


def test_dijkstra_table_refutes_negative_weight():
    bad = {**_DIJKSTRA_OK, "edges_w": [["a", "b", -1], ["b", "c", 2], ["a", "c", 5], ["d", "e", 7]]}
    assert_refutes([bad], **_S74)


# --- mst_weight --------------------------------------------------------------------

_MST_OK = {
    "op": "mst_weight",
    "edges_w": [[0, 1, 1], [1, 2, 2], [0, 2, 3]],
    "tree": [[0, 1, 1], [1, 2, 2]],
    "total": 3,
    "rejected_edge": [0, 2, 3],
    "cycle": [0, 1, 2],
}


def test_mst_weight_certifies():
    assert_certifies([_MST_OK], **_S74)


def test_mst_weight_refutes_non_minimal_tree():
    bad = {
        "op": "mst_weight",
        "edges_w": [[0, 1, 1], [1, 2, 2], [0, 2, 3]],
        "tree": [[0, 1, 1], [0, 2, 3]],
        "total": 4,
    }
    assert_refutes([bad], **_S74)


def test_mst_weight_refutes_rejected_edge_not_cycle_max():
    bad = {**_MST_OK, "edges_w": [[0, 1, 1], [1, 2, 4], [0, 2, 3]], "tree": [[0, 1, 1], [0, 2, 3]], "total": 4, "rejected_edge": [1, 2, 4], "cycle": [0, 1, 2]}
    # Valid: rejected edge (1,2,4) IS the cycle max here -> certifies.
    assert_certifies([bad], **_S74)
    worse = {**bad, "rejected_edge": [0, 2, 3], "tree": [[0, 1, 1], [1, 2, 4]], "total": 5}
    # (0,2,3) is not the max of cycle {1,4,3}; the tree is also non-minimal.
    assert_refutes([worse], **_S74)


# --- dp_table_1d ----------------------------------------------------------------------

_COIN_OK = {
    "op": "dp_table_1d",
    "kind": "coin_min",
    "coins": [1, 3, 4],
    "target": 6,
    "table": [0, 1, 2, 1, 1, 2, 2],
    "opt": 2,
}

_KNAPSACK_OK = {
    "op": "dp_table_1d",
    "kind": "knapsack01",
    "items": [[2, 3], [3, 4], [4, 5]],
    "capacity": 5,
    "table": [0, 0, 3, 4, 5, 7],
    "opt": 7,
}


def test_dp_table_1d_certifies_coin_min_and_plan_knapsack():
    assert_certifies([_COIN_OK, _KNAPSACK_OK], **_S74)


def test_dp_table_1d_refutes_wrong_intermediate_cell():
    assert_refutes([{**_KNAPSACK_OK, "table": [0, 0, 3, 3, 5, 7]}], **_S74)


def test_dp_table_1d_refutes_wrong_opt():
    assert_refutes([{**_COIN_OK, "opt": 3}], **_S74)


# --- dp_table_2d ----------------------------------------------------------------------

_LCS_OK = {
    "op": "dp_table_2d",
    "kind": "lcs",
    "s": "ab",
    "t": "ba",
    "table": [[0, 0, 0], [0, 0, 1], [0, 1, 1]],
    "opt": 1,
}

_GRID_OK = {
    "op": "dp_table_2d",
    "kind": "grid_paths",
    "rows": 3,
    "cols": 3,
    "blocked": [[1, 1]],
    "table": [[1, 1, 1], [1, 0, 1], [1, 1, 2]],
    "opt": 2,
}

_EDIT_OK = {
    "op": "dp_table_2d",
    "kind": "edit",
    "s": "ab",
    "t": "ac",
    "table": [[0, 1, 2], [1, 0, 1], [2, 1, 1]],
    "opt": 1,
}


def test_dp_table_2d_certifies_all_kinds():
    assert_certifies([_LCS_OK, _GRID_OK, _EDIT_OK], **_S74)


def test_dp_table_2d_refutes_wrong_cell():
    assert_refutes([{**_GRID_OK, "table": [[1, 1, 1], [1, 1, 1], [1, 1, 2]]}], **_S74)


# --- char_root_recurrence ---------------------------------------------------------------
# x_(n+2) = 3x_(n+1) - 2x_n, roots {1, 2}; x0=1, x1=2 -> x_n = 2^n.

_CHAR_OK = {
    "op": "char_root_recurrence",
    "c1": [3, 1], "c2": [-2, 1],
    "roots": [[1, 1], [2, 1]],
    "A": [0, 1], "B": [1, 1],
    "x0": [1, 1], "x1": [2, 1],
    "replay": 4,
}

_CHAR_REPEATED_OK = {
    "op": "char_root_recurrence",
    "c1": [4, 1], "c2": [-4, 1],
    "roots": [[2, 1], [2, 1]],
    "A": [1, 1], "B": [1, 1],
    "x0": [1, 1], "x1": [4, 1],
    "replay": 4,
    "repeated": True,
}


def test_char_root_certifies_distinct_and_repeated():
    assert_certifies([_CHAR_OK, _CHAR_REPEATED_OK], **_S74)


def test_char_root_refutes_non_root():
    assert_refutes([{**_CHAR_OK, "roots": [[1, 1], [3, 1]]}], **_S74)


def test_char_root_refutes_wrong_constants():
    assert_refutes([{**_CHAR_OK, "A": [1, 1]}], **_S74)


# --- bigO_witness -----------------------------------------------------------------------
# p(n) = n^2 + 3n + 1: sum|coeffs| = 5, so (c=5, n0=1) witnesses p(n) <= 5n^2.

_BIGO_OK = {"op": "bigO_witness", "poly": [1, 3, 1], "c": [5, 1], "n0": 1, "replay_to": 10}


def test_bigo_witness_certifies_accept_and_reject_forms():
    assert_certifies(
        [
            _BIGO_OK,
            {"op": "bigO_witness", "lhs_deg": 3, "rhs_deg": 2, "is_bigO": False},
        ],
        **_S74,
    )


def test_bigo_witness_refutes_undersized_constant():
    assert_refutes([{**_BIGO_OK, "c": [2, 1]}], **_S74)


def test_bigo_witness_refutes_equal_degrees_claimed_not_bigo():
    assert_refutes([{"op": "bigO_witness", "lhs_deg": 2, "rhs_deg": 2, "is_bigO": False}], **_S74)


# =============================================================================
# Stage 75
# =============================================================================

_DFA = {
    "states": ["q0", "q1"],
    "start": "q0",
    "accept": ["q1"],
    "delta": [["q0", "a", "q1"], ["q1", "a", "q0"], ["q0", "b", "q0"], ["q1", "b", "q1"]],
}


def test_dfa_run_certifies_accept_reject_and_stuck_runs():
    assert_certifies(
        [
            {"op": "dfa_run", **_DFA, "word": "a", "path": ["q0", "q1"], "accepted": True},
            {"op": "dfa_run", **_DFA, "word": "aab", "path": ["q0", "q1", "q0", "q0"], "accepted": False},
            {"op": "dfa_run", **_DFA, "word": "ac", "path": ["q0", "q1"], "invalid_symbol": {"index": 1, "symbol": "c"}},
        ],
        **_S75,
    )


def test_dfa_run_refutes_wrong_acceptance():
    assert_refutes(
        [{"op": "dfa_run", **_DFA, "word": "aab", "path": ["q0", "q1", "q0", "q0"], "accepted": True}],
        **_S75,
    )


def test_dfa_run_refutes_broken_path():
    assert_refutes(
        [{"op": "dfa_run", **_DFA, "word": "aab", "path": ["q0", "q1", "q1", "q1"], "accepted": True}],
        **_S75,
    )


def test_dfa_run_refutes_false_stuck_claim():
    assert_refutes(
        [{"op": "dfa_run", **_DFA, "word": "ab", "path": ["q0", "q1"], "invalid_symbol": {"index": 1, "symbol": "b"}}],
        **_S75,
    )


# --- nfa_subset_step -------------------------------------------------------------

_NFA_OK = {
    "op": "nfa_subset_step",
    "delta": [[0, "a", 0], [0, "a", 1], [1, "b", 2]],
    "subsets": [[0], [0, 1], [2], []],
    "transitions": [[[0], "a", [0, 1]], [[0, 1], "b", [2]], [[2], "a", []]],
}


def test_nfa_subset_step_certifies():
    assert_certifies([_NFA_OK], **_S75)


def test_nfa_subset_step_refutes_wrong_union():
    assert_refutes(
        [{**_NFA_OK, "transitions": [[[0], "a", [1]]]}],
        **_S75,
    )


# --- regex_lite_accept -------------------------------------------------------------


def test_regex_lite_certifies_all_kinds():
    assert_certifies(
        [
            {"op": "regex_lite_accept", "kind": "first_symbol", "symbol": "a", "word": "abc", "accepted": True},
            {"op": "regex_lite_accept", "kind": "first_symbol", "symbol": "a", "word": "bac", "accepted": False},
            {"op": "regex_lite_accept", "kind": "suffix", "suffix": "ab", "word": "cab", "accepted": True},
            {"op": "regex_lite_accept", "kind": "star_pair", "pair": "ab", "word": "ababab", "accepted": True},
            {"op": "regex_lite_accept", "kind": "star_pair", "pair": "ab", "word": "aba", "accepted": False},
        ],
        **_S75,
    )


def test_regex_lite_refutes_wrong_acceptance():
    assert_refutes(
        [{"op": "regex_lite_accept", "kind": "star_pair", "pair": "ab", "word": "aba", "accepted": True}],
        **_S75,
    )


# --- grammar_anbn -------------------------------------------------------------------


def test_grammar_anbn_certifies_derivation_and_rejections():
    assert_certifies(
        [
            {"op": "grammar_anbn", "word": "aabb", "derivable": True},
            {"op": "grammar_anbn", "word": "aab", "derivable": False, "reason": "count"},
            {"op": "grammar_anbn", "word": "aba", "derivable": False, "reason": "order", "witness_index": 2},
            {"op": "grammar_anbn", "word": "axb", "derivable": False, "reason": "bad_char", "witness_index": 1},
        ],
        **_S75,
    )


def test_grammar_anbn_refutes_false_derivability():
    assert_refutes([{"op": "grammar_anbn", "word": "aab", "derivable": True}], **_S75)


def test_grammar_anbn_refutes_wrong_rejection_reason():
    assert_refutes(
        [{"op": "grammar_anbn", "word": "aab", "derivable": False, "reason": "order", "witness_index": 1}],
        **_S75,
    )


# --- circuit_eval --------------------------------------------------------------------

_CIRCUIT_OK = {
    "op": "circuit_eval",
    "inputs": {"x": 1, "y": 0},
    "gates": [["NAND", "x", "y"], ["XOR", 0, "x"], ["NOT", 1]],
    "output": 1,
}


def test_circuit_eval_certifies():
    # NAND(1,0)=1; XOR(1,1)=0; NOT(0)=1.
    assert_certifies([_CIRCUIT_OK], **_S75)


def test_circuit_eval_refutes_wrong_output():
    assert_refutes([{**_CIRCUIT_OK, "output": 0}], **_S75)


def test_circuit_eval_refutes_forward_reference():
    bad = {**_CIRCUIT_OK, "gates": [["NAND", "x", "y"], ["XOR", 2, "x"], ["NOT", 1]]}
    assert_refutes([bad], **_S75)


# --- cnf_model / cnf_unsat_enum (PLAN §2/75.6 example) --------------------------------

_UNSAT_OK = {
    "op": "cnf_unsat_enum",
    "vars": ["x", "y"],
    "clauses": [[[1, 1], [2, 1]], [[1, 0], [2, 1]], [[1, 1], [2, 0]], [[1, 0], [2, 0]]],
    "expected_sat": False,
}


def test_cnf_model_certifies():
    assert_certifies(
        [
            {"op": "cnf_model", "clauses": [[[1, 1], [2, 0]]], "assignment": [[1, 0], [2, 0]], "satisfied": True},
            {"op": "cnf_model", "clauses": [[[1, 1]], [[1, 0]]], "assignment": [[1, 1]], "satisfied": False},
        ],
        **_S75,
    )


def test_cnf_model_refutes_wrong_verdict():
    assert_refutes(
        [{"op": "cnf_model", "clauses": [[[1, 1], [2, 0]]], "assignment": [[1, 0], [2, 0]], "satisfied": False}],
        **_S75,
    )


def test_cnf_unsat_enum_certifies_plan_example():
    assert_certifies([_UNSAT_OK], **_S75)


def test_cnf_unsat_enum_refutes_satisfiable_formula_claimed_unsat():
    assert_refutes([{**_UNSAT_OK, "clauses": _UNSAT_OK["clauses"][:3]}], **_S75)


# --- resolution_step -------------------------------------------------------------------


def test_resolution_step_certifies_including_empty_clause():
    assert_certifies(
        [
            {"op": "resolution_step", "c1": [[1, 1], [2, 1]], "c2": [[1, 0], [3, 1]], "pivot": 1, "resolvent": [[2, 1], [3, 1]]},
            {"op": "resolution_step", "c1": [[1, 1]], "c2": [[1, 0]], "pivot": 1, "resolvent": []},
        ],
        **_S75,
    )


def test_resolution_step_refutes_wrong_resolvent():
    assert_refutes(
        [{"op": "resolution_step", "c1": [[1, 1], [2, 1]], "c2": [[1, 0], [3, 1]], "pivot": 1, "resolvent": [[2, 1]]}],
        **_S75,
    )


def test_resolution_step_refutes_tautological_resolvent():
    assert_refutes(
        [{"op": "resolution_step", "c1": [[1, 1], [2, 1]], "c2": [[1, 0], [2, 0]], "pivot": 1, "resolvent": [[2, 1], [2, 0]]}],
        **_S75,
    )
