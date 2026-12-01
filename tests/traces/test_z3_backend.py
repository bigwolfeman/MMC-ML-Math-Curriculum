import importlib

from olympiad_data.traces.tools import (
    VerificationStatus,
    bounded_counterexample_search,
    crt_compatibility,
    finite_function_table_consistency,
    finite_branch_partition,
    inequality_equality_case,
    linear_diophantine_gate,
    modular_branch_exhaustive,
    simple_graph_degree,
    substitution_legality,
    verify_obligation,
)


def test_crt_compatibility_verifies_compatible_system():
    obligation = crt_compatibility(((1, 6), (7, 10)))

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.VERIFIED
    assert result.verified


def test_crt_compatibility_refutes_incompatible_system():
    obligation = crt_compatibility(((1, 6), (2, 10)))

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.REFUTED
    assert not result.verified


def test_simple_graph_degree_verifies_possible_regular_graph():
    obligation = simple_graph_degree(vertices=4, degree=2)

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.VERIFIED


def test_simple_graph_degree_verifies_large_theorem_gate():
    obligation = simple_graph_degree(vertices=1_000, degree=999)

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.VERIFIED
    assert "theorem gate" in result.message


def test_simple_graph_degree_refutes_impossible_regular_graph():
    obligation = simple_graph_degree(vertices=3, degree=3)

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.REFUTED


def test_modular_branch_exhaustive_verifies_complete_residue_cover():
    obligation = modular_branch_exhaustive(modulus=4, residues=(0, 1, 2, 3, 7))

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.VERIFIED


def test_modular_branch_exhaustive_refutes_missing_residue():
    obligation = modular_branch_exhaustive(modulus=4, residues=(0, 1, 3))

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.REFUTED


def test_finite_function_table_consistency_verifies_single_valued_table():
    obligation = finite_function_table_consistency(((0, 1), (1, 3), (0, 1)))

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.VERIFIED


def test_finite_function_table_consistency_refutes_conflicting_table():
    obligation = finite_function_table_consistency(((0, 1), (1, 3), (0, 2)))

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.REFUTED


def test_linear_diophantine_gate_verifies_solvable_with_witness():
    obligation = linear_diophantine_gate(6, 10, 14, witness=(-1, 2))

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.VERIFIED


def test_linear_diophantine_gate_refutes_invalid_witness():
    obligation = linear_diophantine_gate(6, 10, 14, witness=(1, 1))

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.REFUTED
    assert "witness" in result.message


def test_linear_diophantine_gate_refutes_false_unsolvable_claim():
    obligation = linear_diophantine_gate(0, 5, 10, claim="unsolvable")

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.REFUTED


def test_linear_diophantine_gate_handles_zero_zero_boundary():
    assert verify_obligation(linear_diophantine_gate(0, 0, 0)).status is VerificationStatus.VERIFIED
    assert verify_obligation(linear_diophantine_gate(0, 0, 3)).status is VerificationStatus.REFUTED


def test_finite_branch_partition_verifies_exact_partition():
    obligation = finite_branch_partition((0, 1, 2, 3), ((0, 2), (1, 3)))

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.VERIFIED


def test_finite_branch_partition_refutes_missing_and_overlap():
    missing = finite_branch_partition((0, 1, 2), ((0,), (1,)))
    overlap = finite_branch_partition((0, 1, 2), ((0, 1), (1, 2)))

    assert verify_obligation(missing).status is VerificationStatus.REFUTED
    assert verify_obligation(overlap).status is VerificationStatus.REFUTED


def test_finite_branch_partition_refutes_empty_branch_by_default():
    obligation = finite_branch_partition((0, 1), ((0,), (), (1,)))

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.REFUTED
    assert "empty" in result.message


def test_inequality_equality_case_attainable_and_unattainable_claims():
    gap = {
        "op": "square",
        "value": {
            "op": "sub",
            "left": {"op": "var", "name": "x"},
            "right": {"op": "var", "name": "y"},
        },
    }
    attainable = inequality_equality_case(
        ("x", "y"),
        {"x": (-2, 2), "y": (-2, 2)},
        gap,
        target=0,
        witness={"x": 1, "y": 1},
    )
    unattainable = inequality_equality_case(
        ("x",),
        {"x": (-3, 3)},
        {"op": "add", "args": ({"op": "square", "value": {"op": "var", "name": "x"}}, {"op": "const", "value": 1})},
        target=0,
        claim="unattainable",
    )

    assert verify_obligation(attainable).status is VerificationStatus.VERIFIED
    assert verify_obligation(unattainable).status is VerificationStatus.VERIFIED


def test_inequality_equality_case_refutes_wrong_witness_and_claim():
    expr = {"op": "square", "value": {"op": "var", "name": "x"}}
    wrong_witness = inequality_equality_case(
        ("x",),
        {"x": (-2, 2)},
        expr,
        target=0,
        witness={"x": 2},
    )
    false_unattainable = inequality_equality_case(
        ("x",),
        {"x": (-2, 2)},
        expr,
        target=0,
        claim="unattainable",
    )

    assert verify_obligation(wrong_witness).status is VerificationStatus.REFUTED
    assert verify_obligation(false_unattainable).status is VerificationStatus.REFUTED


def test_bounded_counterexample_search_verifies_or_refutes_claims():
    square = {"op": "square", "value": {"op": "var", "name": "x"}}
    nonnegative = bounded_counterexample_search(
        ("x",),
        {"x": (-3, 3)},
        square,
        ">=",
        {"op": "const", "value": 0},
    )
    strictly_positive = bounded_counterexample_search(
        ("x",),
        {"x": (-3, 3)},
        square,
        ">",
        {"op": "const", "value": 0},
    )

    assert verify_obligation(nonnegative).status is VerificationStatus.VERIFIED
    assert verify_obligation(strictly_positive).status is VerificationStatus.REFUTED


def test_bounded_counterexample_search_respects_assumptions():
    square = {"op": "square", "value": {"op": "var", "name": "x"}}
    obligation = bounded_counterexample_search(
        ("x",),
        {"x": (-3, 3)},
        square,
        ">",
        {"op": "const", "value": 0},
        assumptions=(
            {
                "lhs": {"op": "var", "name": "x"},
                "relation": "!=",
                "rhs": {"op": "const", "value": 0},
            },
        ),
    )

    result = verify_obligation(obligation)

    assert result.status is VerificationStatus.VERIFIED


def test_substitution_legality_verifies_and_refutes_finite_domain_substitutions():
    legal = substitution_legality((0, 1, 2), ((0, 1), (2, 0)))
    outside = substitution_legality((0, 1, 2), ((0, 3),))
    nonzero = substitution_legality((0, 1, 2), ((0, 1),), nonzero_positions=(0,))

    assert verify_obligation(legal).status is VerificationStatus.VERIFIED
    assert verify_obligation(outside).status is VerificationStatus.REFUTED
    assert verify_obligation(nonzero).status is VerificationStatus.REFUTED


def test_missing_z3_reports_unavailable(monkeypatch):
    real_import_module = importlib.import_module

    def import_without_z3(name, package=None):
        if name == "z3":
            raise ImportError("blocked z3 import for test")
        return real_import_module(name, package)

    monkeypatch.setattr(importlib, "import_module", import_without_z3)

    result = verify_obligation(linear_diophantine_gate(4, 6, 8))

    assert result.status is VerificationStatus.UNAVAILABLE
    assert not result.verified
    assert "z3 backend unavailable" in result.message
