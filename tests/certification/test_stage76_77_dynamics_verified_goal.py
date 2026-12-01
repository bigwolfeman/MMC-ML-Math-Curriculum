"""Accept + refute tests for the stage 76/77 dynamics + numerical ops.

76.3 affine recurrence and 77.8 Newton payloads are the PLAN worked examples
([MECH]: L=6, x_n = 6 - 4*(1/2)^n; x1 = 51/16 - (41/256)/(51/8) = 5161/1632).
Numerical ops certify exact algebraic relations only — no float tolerance.
"""

from __future__ import annotations

from _breadth_payload_fixture import assert_certifies, assert_refutes

_S76 = {"stage": "76.3", "check_id": "verified_dynamics_exact"}
_S77 = {"stage": "77.8", "check_id": "verified_numerical_exact"}


# --- ode_exp_poly_check: y = 3*e^{x^2 - x}, p(0) = 0, y(0) = 3 -----------------

_ODE1_OK = {
    "op": "ode_exp_poly_check",
    "p_coeffs": [0, -1, 1],
    "p_prime_coeffs": [-1, 2],
    "C": [3, 1], "x0": [0, 1], "y0": [3, 1],
}


def test_ode_exp_poly_certifies():
    assert_certifies([_ODE1_OK], **_S76)


def test_ode_exp_poly_refutes_wrong_derivative():
    assert_refutes([{**_ODE1_OK, "p_prime_coeffs": [-1, 3]}], **_S76)


def test_ode_exp_poly_refutes_nonzero_p_at_x0():
    assert_refutes([{**_ODE1_OK, "x0": [2, 1], "y0": [3, 1]}], **_S76)


# --- ode_linear_ic: y' + 2y = 2x + 3 with q = x + 1, y(0) = q(0) + C -----------

_ODE2_OK = {
    "op": "ode_linear_ic",
    "b": [2, 1],
    "q_coeffs": [1, 1],
    "r_coeffs": [3, 2],
    "C": [5, 1], "x0": [0, 1], "y0": [6, 1],
}


def test_ode_linear_ic_certifies():
    assert_certifies([_ODE2_OK], **_S76)


def test_ode_linear_ic_refutes_wrong_rhs():
    assert_refutes([{**_ODE2_OK, "r_coeffs": [2, 2]}], **_S76)


def test_ode_linear_ic_refutes_singular_initial_point():
    assert_refutes([{**_ODE2_OK, "x0": [1, 1], "y0": [7, 1]}], **_S76)


# --- affine_recurrence_solution (PLAN §2/76.3 example) --------------------------

_AFFINE_OK = {
    "op": "affine_recurrence_solution",
    "alpha_num": 1, "alpha_den": 2,
    "beta_num": 3, "beta_den": 1,
    "x0_num": 2, "x0_den": 1,
    "fixed_num": 6, "fixed_den": 1,
    "coef_num": -4, "coef_den": 1,
    "replay_terms": 5,
}


def test_affine_recurrence_certifies_plan_example():
    assert_certifies([_AFFINE_OK], **_S76)


def test_affine_recurrence_refutes_wrong_fixed_point():
    assert_refutes([{**_AFFINE_OK, "fixed_num": 5, "coef_num": -3}], **_S76)


# --- stability_1d: g = x - x^2, equilibria {0 unstable, 1 stable} ---------------

_STAB_OK = {
    "op": "stability_1d",
    "g_coeffs": [0, 1, -1],
    "equilibria": [[0, 1], [1, 1]],
    "g_prime_signs": [1, -1],
    "classes": ["unstable", "stable"],
}


def test_stability_1d_certifies_including_semistable():
    assert_certifies(
        [
            _STAB_OK,
            {
                "op": "stability_1d",
                "g_coeffs": [0, 0, 1],
                "equilibria": [[0, 1]],
                "g_prime_signs": [0],
                "classes": ["inconclusive"],
            },
        ],
        **_S76,
    )


def test_stability_1d_refutes_swapped_classes():
    assert_refutes([{**_STAB_OK, "classes": ["stable", "unstable"]}], **_S76)


def test_stability_1d_refutes_non_equilibrium():
    assert_refutes([{**_STAB_OK, "equilibria": [[0, 1], [2, 1]]}], **_S76)


# --- eigen_stability_gate ---------------------------------------------------------


def test_eigen_stability_certifies_real_and_complex():
    assert_certifies(
        [
            {"op": "eigen_stability_gate", "eigs": [[-1, 2], [-3, 1]], "asymptotically_stable": True},
            {"op": "eigen_stability_gate", "eigs": [[-1, 2, 3, 1], [-2, 1]], "asymptotically_stable": True},
            {"op": "eigen_stability_gate", "eigs": [[-1, 2], [0, 1]], "asymptotically_stable": False},
        ],
        **_S76,
    )


def test_eigen_stability_refutes_zero_eigenvalue_claimed_stable():
    assert_refutes(
        [{"op": "eigen_stability_gate", "eigs": [[-1, 2], [0, 1]], "asymptotically_stable": True}],
        **_S76,
    )


# --- matrix_power_2x2 ---------------------------------------------------------------

_POWER_OK = {
    "op": "matrix_power_2x2",
    "m": [[[1, 1], [1, 1]], [[0, 1], [1, 1]]],
    "t": 3,
    "result": [[[1, 1], [3, 1]], [[0, 1], [1, 1]]],
    "x0": [[1, 1], [2, 1]],
    "xt": [[7, 1], [2, 1]],
}


def test_matrix_power_certifies():
    assert_certifies([_POWER_OK], **_S76)


def test_matrix_power_refutes_wrong_power():
    assert_refutes([{**_POWER_OK, "result": [[[1, 1], [2, 1]], [[0, 1], [1, 1]]], "xt": [[5, 1], [2, 1]]}], **_S76)


def test_matrix_power_refutes_wrong_state():
    assert_refutes([{**_POWER_OK, "xt": [[7, 1], [3, 1]]}], **_S76)


# --- logistic_closed_form -------------------------------------------------------------


def test_logistic_closed_form_certifies():
    assert_certifies(
        [{"op": "logistic_closed_form", "r": [1, 2], "K": [100, 1], "P0": [20, 1], "C": [4, 1]}],
        **_S76,
    )


def test_logistic_closed_form_refutes_wrong_constant():
    assert_refutes(
        [{"op": "logistic_closed_form", "r": [1, 2], "K": [100, 1], "P0": [20, 1], "C": [5, 1]}],
        **_S76,
    )


# =============================================================================
# Stage 77
# =============================================================================


def test_round_half_up_certifies_dp_sigfig_and_carry():
    assert_certifies(
        [
            {"op": "round_half_up", "value": "2.345", "mode": "dp", "places": 2, "result": "2.35"},
            {"op": "round_half_up", "value": "9.995", "mode": "dp", "places": 2, "result": "10.00"},
            {"op": "round_half_up", "value": "9.995", "mode": "sigfig", "places": 3, "result": "10.0"},
            {"op": "round_half_up", "value": "0.04567", "mode": "sigfig", "places": 2, "result": "0.046"},
        ],
        **_S77,
    )


def test_round_half_up_refutes_round_down():
    assert_refutes(
        [{"op": "round_half_up", "value": "2.345", "mode": "dp", "places": 2, "result": "2.34"}],
        **_S77,
    )


# --- error_propagation_first_order -----------------------------------------------------

_ERR_OK = {
    "op": "error_propagation_first_order",
    "dx_bound": [1, 100],
    "deriv_at_x": [3, 1],
    "abs_bound": [3, 100],
    "f_at_x": [6, 1],
    "rel_bound": [1, 200],
}


def test_error_propagation_certifies_including_undefined_rel():
    assert_certifies(
        [
            _ERR_OK,
            {
                "op": "error_propagation_first_order",
                "dx_bound": [1, 100], "deriv_at_x": [3, 1], "abs_bound": [3, 100],
                "f_at_x": [0, 1], "rel_undefined": True,
            },
        ],
        **_S77,
    )


def test_error_propagation_refutes_wrong_relative_bound():
    assert_refutes([{**_ERR_OK, "rel_bound": [1, 100]}], **_S77)


def test_error_propagation_refutes_false_undefined_claim():
    assert_refutes(
        [
            {
                "op": "error_propagation_first_order",
                "dx_bound": [1, 100], "deriv_at_x": [3, 1], "abs_bound": [3, 100],
                "f_at_x": [1, 1], "rel_undefined": True,
            }
        ],
        **_S77,
    )


# --- bisection_bracket (f = x^2 - 2) -----------------------------------------------------

_BISECT_OK = {
    "op": "bisection_bracket",
    "poly": [-2, 0, 1],
    "brackets": [[[1, 1], [2, 1]], [[1, 1], [3, 2]]],
}


def test_bisection_bracket_certifies_chain_and_rejection():
    assert_certifies(
        [
            _BISECT_OK,
            {"op": "bisection_bracket", "poly": [-2, 0, 1], "lo": [2, 1], "hi": [3, 1], "gate": False},
        ],
        **_S77,
    )


def test_bisection_bracket_refutes_wrong_half():
    assert_refutes(
        [{**_BISECT_OK, "brackets": [[[1, 1], [2, 1]], [[3, 2], [2, 1]]]}],
        **_S77,
    )


def test_bisection_bracket_refutes_false_no_sign_change_claim():
    assert_refutes(
        [{"op": "bisection_bracket", "poly": [-2, 0, 1], "lo": [1, 1], "hi": [2, 1], "gate": False}],
        **_S77,
    )


# --- newton_root_step (PLAN §2/77.8 example) ----------------------------------------------

_NEWTON_OK = {
    "op": "newton_root_step",
    "poly": [-10, 0, 1],
    "x0_num": 51, "x0_den": 16,
    "x1_num": 5161, "x1_den": 1632,
}


def test_newton_root_step_certifies_plan_example_and_zero_derivative():
    assert_certifies(
        [
            _NEWTON_OK,
            {"op": "newton_root_step", "poly": [-10, 0, 1], "x0_num": 0, "x0_den": 1, "zero_derivative": True},
        ],
        **_S77,
    )


def test_newton_root_step_refutes_wrong_step():
    assert_refutes([{**_NEWTON_OK, "x1_num": 5160}], **_S77)


def test_newton_root_step_refutes_false_zero_derivative():
    assert_refutes(
        [{"op": "newton_root_step", "poly": [-10, 0, 1], "x0_num": 1, "x0_den": 1, "zero_derivative": True}],
        **_S77,
    )


# --- quadrature_trap_mid (x^2 on [0,2], n=4: trap 11/4, mid 21/8) ---------------------------

_QUAD_OK = {
    "op": "quadrature_trap_mid",
    "poly": [0, 0, 1],
    "lo": [0, 1], "hi": [2, 1],
    "n": 4,
    "rule": "trapezoid",
    "value": [11, 4],
}


def test_quadrature_certifies_trapezoid_and_midpoint():
    assert_certifies(
        [
            _QUAD_OK,
            {**_QUAD_OK, "rule": "midpoint", "value": [21, 8]},
        ],
        **_S77,
    )


def test_quadrature_refutes_wrong_value():
    assert_refutes([{**_QUAD_OK, "value": [21, 8]}], **_S77)


# --- finite_difference (x^2 at x=1, h=1/2) ---------------------------------------------------


def test_finite_difference_certifies_rules_and_h_zero_rejection():
    assert_certifies(
        [
            {"op": "finite_difference", "poly": [0, 0, 1], "x": [1, 1], "h": [1, 2], "rule": "forward", "value": [5, 2]},
            {"op": "finite_difference", "poly": [0, 0, 1], "x": [1, 1], "h": [1, 2], "rule": "centered", "value": [2, 1]},
            {"op": "finite_difference", "poly": [0, 0, 1], "x": [1, 1], "h": [0, 1], "undefined": True},
        ],
        **_S77,
    )


def test_finite_difference_refutes_wrong_quotient():
    assert_refutes(
        [{"op": "finite_difference", "poly": [0, 0, 1], "x": [1, 1], "h": [1, 2], "rule": "forward", "value": [2, 1]}],
        **_S77,
    )


def test_finite_difference_refutes_false_undefined_claim():
    assert_refutes(
        [{"op": "finite_difference", "poly": [0, 0, 1], "x": [1, 1], "h": [1, 2], "undefined": True}],
        **_S77,
    )


# --- condition_number_rel (f = x^2: kappa = 2 everywhere f != 0) -----------------------------


def test_condition_number_certifies_value_and_undefined():
    assert_certifies(
        [
            {"op": "condition_number_rel", "poly": [0, 0, 1], "x": [3, 1], "kappa": [2, 1]},
            {"op": "condition_number_rel", "poly": [0, 0, 1], "x": [0, 1], "undefined": True},
        ],
        **_S77,
    )


def test_condition_number_refutes_wrong_kappa():
    assert_refutes(
        [{"op": "condition_number_rel", "poly": [0, 0, 1], "x": [3, 1], "kappa": [3, 1]}],
        **_S77,
    )


# --- abs_diff_lt (PLAN §2/77.8 tolerance leaf, fully rational) -------------------------------
# |5161/1632 - 79/25| = 97/40800 < 1/100.


def test_abs_diff_lt_certifies():
    assert_certifies(
        [{"op": "abs_diff_lt", "a": [5161, 1632], "b": [79, 25], "tol": [1, 100]}],
        **_S77,
    )


def test_abs_diff_lt_refutes_tolerance_violation():
    assert_refutes(
        [{"op": "abs_diff_lt", "a": [5161, 1632], "b": [79, 25], "tol": [1, 1000]}],
        **_S77,
    )
