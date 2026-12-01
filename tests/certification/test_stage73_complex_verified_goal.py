"""Accept + refute tests for the stage 73 complex verified_goal ops.

Math sources: PLAN §2/73.1 worked example ([MECH]: (3+4i)(1/2-3i/2) = 15/2-5i/2,
w = 19/2-3i/2, |w|^2 = 185/2) and hand-recomputed roots-of-unity facts.
"""

from __future__ import annotations

from _breadth_payload_fixture import assert_certifies, assert_refutes

_S73 = {"stage": "73.1", "check_id": "verified_complex_exact"}


# --- gaussian_rat_arith (PLAN §2/73.1 example) -------------------------------

_ARITH_OK = {
    "op": "gaussian_rat_arith",
    "expr": [["mul", [3, 1, 4, 1], [1, 2, -3, 2]], ["add", "prev", [2, 1, 1, 1]]],
    "result": [19, 2, -3, 2],
}


def test_gaussian_arith_certifies_plan_example():
    assert_certifies([_ARITH_OK], **_S73)


def test_gaussian_arith_certifies_conj_and_div():
    # conj(3+4i) = 3-4i; (3-4i)/(1-2i) = (3-4i)(1+2i)/5 = (11+2i)/5.
    assert_certifies(
        [
            {
                "op": "gaussian_rat_arith",
                "expr": [["conj", [3, 1, 4, 1]], ["div", "prev", [1, 1, -2, 1]]],
                "result": [11, 5, 2, 5],
            }
        ],
        **_S73,
    )


def test_gaussian_arith_refutes_wrong_result():
    assert_refutes([{**_ARITH_OK, "result": [19, 2, 3, 2]}], **_S73)


def test_gaussian_arith_certifies_expected_division_by_zero():
    assert_certifies(
        [
            {
                "op": "gaussian_rat_arith",
                "expr": [["div", [1, 1, 0, 1], [0, 1, 0, 1]]],
                "expect_undefined": True,
            }
        ],
        **_S73,
    )


def test_gaussian_arith_refutes_unexpected_division_by_zero():
    assert_refutes(
        [{"op": "gaussian_rat_arith", "expr": [["div", [1, 1, 0, 1], [0, 1, 0, 1]]], "result": [0, 1, 0, 1]}],
        **_S73,
    )


def test_gaussian_arith_refutes_false_undefined_claim():
    assert_refutes(
        [{"op": "gaussian_rat_arith", "expr": [["div", [1, 1, 0, 1], [2, 1, 0, 1]]], "expect_undefined": True}],
        **_S73,
    )


# --- cmod2 (PLAN §2/73.1 example: |19/2 - 3i/2|^2 = 185/2) -------------------


def test_cmod2_certifies():
    assert_certifies([{"op": "cmod2", "z": [19, 2, -3, 2], "equals_num": 185, "equals_den": 2}], **_S73)


def test_cmod2_refutes_wrong_modulus():
    assert_refutes([{"op": "cmod2", "z": [19, 2, -3, 2], "equals_num": 187, "equals_den": 2}], **_S73)


# --- demoivre_pow: (1+i)^4 = -4 ----------------------------------------------


def test_demoivre_pow_certifies():
    assert_certifies(
        [{"op": "demoivre_pow", "z": [1, 1, 1, 1], "n": 4, "result": [-4, 1, 0, 1]}],
        **_S73,
    )


def test_demoivre_pow_refutes_wrong_power():
    assert_refutes(
        [{"op": "demoivre_pow", "z": [1, 1, 1, 1], "n": 4, "result": [4, 1, 0, 1]}],
        **_S73,
    )


def test_demoivre_pow_refutes_oversized_exponent():
    assert_refutes(
        [{"op": "demoivre_pow", "z": [1, 1, 1, 1], "n": 13, "result": [0, 1, 0, 1]}],
        **_S73,
    )


# --- roots_of_unity ------------------------------------------------------------

_ROOTS4_OK = {
    "op": "roots_of_unity",
    "n": 4,
    "d": 2,
    "roots": [
        [[1, 0, 1], [0, 0, 1]],
        [[0, 0, 1], [1, 0, 1]],
        [[-1, 0, 1], [0, 0, 1]],
        [[0, 0, 1], [-1, 0, 1]],
    ],
    "side2": [2, 0, 1],
}

_ROOTS6_OK = {
    "op": "roots_of_unity",
    "n": 6,
    "d": 3,
    "roots": [
        [[1, 0, 1], [0, 0, 1]],
        [[1, 0, 2], [0, 1, 2]],
        [[-1, 0, 2], [0, 1, 2]],
        [[-1, 0, 1], [0, 0, 1]],
        [[-1, 0, 2], [0, -1, 2]],
        [[1, 0, 2], [0, -1, 2]],
    ],
    "side2": [1, 0, 1],
}


def test_roots_of_unity_certifies_n4_and_n6():
    assert_certifies([_ROOTS4_OK, _ROOTS6_OK], **_S73)


def test_roots_of_unity_refutes_off_circle_value():
    bad = {**_ROOTS4_OK, "roots": [[[2, 0, 1], [0, 0, 1]]] + _ROOTS4_OK["roots"][1:]}
    assert_refutes([bad], **_S73)


def test_roots_of_unity_refutes_duplicate_root():
    bad = {**_ROOTS4_OK, "roots": [_ROOTS4_OK["roots"][0]] * 2 + _ROOTS4_OK["roots"][2:]}
    assert_refutes([bad], **_S73)


def test_roots_of_unity_refutes_wrong_side_length():
    assert_refutes([{**_ROOTS6_OK, "side2": [2, 0, 1]}], **_S73)


# --- complex_circle_line --------------------------------------------------------

_CIRCLE_OK = {
    "op": "complex_circle_line",
    "z": [3, 1, 4, 1],
    "center": [0, 1, 0, 1],
    "r2": [25, 1],
    "on_circle": True,
}


def test_complex_circle_line_certifies():
    assert_certifies(
        [
            _CIRCLE_OK,
            {"op": "complex_circle_line", "z": [3, 1, 4, 1], "alpha": [1, 1, 0, 1], "k": [3, 1], "on_line": True},
            {"op": "complex_circle_line", "z": [3, 1, 4, 1], "alpha": [1, 1, 0, 1], "k": [4, 1], "on_line": False},
        ],
        **_S73,
    )


def test_complex_circle_line_refutes_wrong_membership():
    assert_refutes([{**_CIRCLE_OK, "r2": [24, 1]}], **_S73)


def test_complex_circle_line_refutes_empty_section():
    assert_refutes([{"op": "complex_circle_line", "z": [3, 1, 4, 1]}], **_S73)


# --- conj_pair_gate --------------------------------------------------------------
# p(x) = x^2 - 2x + 5 has root 1+2i and real coefficients.

_CONJ_OK = {
    "op": "conj_pair_gate",
    "coeffs": [[5, 1, 0, 1], [-2, 1, 0, 1], [1, 1, 0, 1]],
    "root": [1, 1, 2, 1],
    "conj_forced": True,
}


def test_conj_pair_gate_certifies_real_and_nonreal_coeffs():
    assert_certifies(
        [
            _CONJ_OK,
            # p(x) = x - i has root i but a non-real coefficient.
            {"op": "conj_pair_gate", "coeffs": [[0, 1, -1, 1], [1, 1, 0, 1]], "root": [0, 1, 1, 1], "conj_forced": False},
        ],
        **_S73,
    )


def test_conj_pair_gate_refutes_non_root():
    assert_refutes([{**_CONJ_OK, "root": [1, 1, 3, 1]}], **_S73)


def test_conj_pair_gate_refutes_false_forcing_claim():
    assert_refutes(
        [{"op": "conj_pair_gate", "coeffs": [[0, 1, -1, 1], [1, 1, 0, 1]], "root": [0, 1, 1, 1], "conj_forced": True}],
        **_S73,
    )


# --- mobius_eval ------------------------------------------------------------------
# (z+1)/(z-1) at z=i equals -i; z=1 is the pole.

_MOBIUS = {
    "op": "mobius_eval",
    "a": [1, 1, 0, 1], "b": [1, 1, 0, 1],
    "c": [1, 1, 0, 1], "d": [-1, 1, 0, 1],
}


def test_mobius_eval_certifies_value_and_pole():
    assert_certifies(
        [
            {**_MOBIUS, "z": [0, 1, 1, 1], "result": [0, 1, -1, 1]},
            {**_MOBIUS, "z": [1, 1, 0, 1], "expect_undefined": True},
        ],
        **_S73,
    )


def test_mobius_eval_refutes_wrong_value():
    assert_refutes([{**_MOBIUS, "z": [0, 1, 1, 1], "result": [0, 1, 1, 1]}], **_S73)


def test_mobius_eval_refutes_degenerate_map():
    degenerate = {
        "op": "mobius_eval",
        "a": [1, 1, 0, 1], "b": [2, 1, 0, 1],
        "c": [2, 1, 0, 1], "d": [4, 1, 0, 1],
        "z": [0, 1, 1, 1], "result": [1, 2, 0, 1],
    }
    assert_refutes([degenerate], **_S73)


def test_mobius_eval_refutes_false_pole_claim():
    assert_refutes([{**_MOBIUS, "z": [0, 1, 1, 1], "expect_undefined": True}], **_S73)
