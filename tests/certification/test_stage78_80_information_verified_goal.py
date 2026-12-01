"""Accept + refute tests for the stage 78/79/80 information, modeling and
measure ops.

78.4 bias-variance, 78.1 KL support, 79.7 inverse-square and 80.5 density
payloads are the PLAN worked examples ([MECH] recomputed). The dyadic rule is
exercised both ways: a non-power-of-two entropy payload must refute.
"""

from __future__ import annotations

from _breadth_payload_fixture import assert_certifies, assert_refutes

_S78 = {"stage": "78.4", "check_id": "verified_information_learning_exact"}
_S79 = {"stage": "79.7", "check_id": "verified_modeling_exact"}
_S80 = {"stage": "80.5", "check_id": "verified_measure_probability_exact"}


# --- entropy_dyadic: H(1/2, 1/4, 1/4) = 3/2 -----------------------------------


def test_entropy_dyadic_certifies():
    assert_certifies(
        [{"op": "entropy_dyadic", "probs": [[1, 2], [1, 4], [1, 4]], "H": [3, 2]}],
        **_S78,
    )


def test_entropy_dyadic_refutes_wrong_entropy():
    assert_refutes(
        [{"op": "entropy_dyadic", "probs": [[1, 2], [1, 4], [1, 4]], "H": [7, 4]}],
        **_S78,
    )


def test_entropy_dyadic_refutes_non_dyadic_distribution():
    assert_refutes(
        [{"op": "entropy_dyadic", "probs": [[1, 3], [2, 3]], "H": [1, 1]}],
        **_S78,
    )


# --- cross_entropy_dyadic: H((1/4,3/4), (1/2,1/2)) = 1 --------------------------


def test_cross_entropy_certifies():
    assert_certifies(
        [{"op": "cross_entropy_dyadic", "p": [[1, 4], [3, 4]], "q": [[1, 2], [1, 2]], "H_pq": [1, 1]}],
        **_S78,
    )


def test_cross_entropy_refutes_support_violation():
    assert_refutes(
        [{"op": "cross_entropy_dyadic", "p": [[1, 2], [1, 2]], "q": [[1, 1], [0, 1]], "H_pq": [0, 1]}],
        **_S78,
    )


# --- kl_support_gate (PLAN §2/78.1) -----------------------------------------------


def test_kl_support_gate_certifies_plan_examples():
    assert_certifies(
        [
            {"op": "kl_support_gate", "p": [[1, 3], [2, 3]], "q": [[0, 1], [1, 1]], "finite": False},
            {"op": "kl_support_gate", "p": [[1, 3], [2, 3]], "q": [[1, 6], [5, 6]], "finite": True},
        ],
        **_S78,
    )


def test_kl_support_gate_refutes_false_finiteness():
    assert_refutes(
        [{"op": "kl_support_gate", "p": [[1, 3], [2, 3]], "q": [[0, 1], [1, 1]], "finite": True}],
        **_S78,
    )


# --- mi_table_dyadic: perfectly correlated fair bits, MI = 1 ------------------------

_MI_OK = {
    "op": "mi_table_dyadic",
    "joint": [[[1, 2], [0, 1]], [[0, 1], [1, 2]]],
    "row_marg": [[1, 2], [1, 2]],
    "col_marg": [[1, 2], [1, 2]],
    "dyadic_part": [1, 1],
    "symbolic_terms": [],
    "omitted_cells": [[0, 1], [1, 0]],
}


def test_mi_table_certifies_correlated_bits():
    assert_certifies([_MI_OK], **_S78)


def test_mi_table_refutes_wrong_mi():
    assert_refutes([{**_MI_OK, "dyadic_part": [1, 2]}], **_S78)


def test_mi_table_refutes_unnormalized_joint():
    bad = {**_MI_OK, "joint": [[[1, 2], [0, 1]], [[0, 1], [3, 5]]]}
    assert_refutes([bad], **_S78)


def test_mi_table_certifies_symbolic_non_dyadic_terms():
    ok = {
        "op": "mi_table_dyadic",
        "joint": [[[1, 3], [1, 6]], [[1, 6], [1, 3]]],
        "row_marg": [[1, 2], [1, 2]],
        "col_marg": [[1, 2], [1, 2]],
        "dyadic_part": [0, 1],
        "symbolic_terms": [
            [[1, 3], [4, 3]], [[1, 6], [2, 3]], [[1, 6], [2, 3]], [[1, 3], [4, 3]],
        ],
        "omitted_cells": [],
    }
    assert_certifies([ok], **_S78)


# --- likelihood_compare: k=2, n=3 over {1/4, 1/2, 3/4} ------------------------------

_MLE_OK = {
    "op": "likelihood_compare",
    "k": 2, "n": 3,
    "candidates": [[1, 4], [1, 2], [3, 4]],
    "likelihoods": [[3, 64], [1, 8], [9, 64]],
    "argmax": 2,
}


def test_likelihood_compare_certifies():
    assert_certifies([_MLE_OK], **_S78)


def test_likelihood_compare_refutes_wrong_argmax():
    assert_refutes([{**_MLE_OK, "argmax": 1}], **_S78)


def test_likelihood_compare_refutes_wrong_likelihood():
    assert_refutes([{**_MLE_OK, "likelihoods": [[3, 64], [1, 8], [9, 32]]}], **_S78)


# --- bias_variance_mse (PLAN §2/78.4) --------------------------------------------------

_BV_OK = {
    "op": "bias_variance_mse",
    "theta_num": 3, "theta_den": 1,
    "support": [[2, 1], [4, 1]],
    "probs": [[1, 4], [3, 4]],
    "mean": [7, 2], "bias": [1, 2], "var": [3, 4], "mse": [1, 1],
}


def test_bias_variance_certifies_plan_example():
    assert_certifies([_BV_OK], **_S78)


def test_bias_variance_refutes_wrong_variance():
    assert_refutes([{**_BV_OK, "var": [1, 2], "mse": [3, 4]}], **_S78)


# --- regularized_risk_argmin -------------------------------------------------------------

_RISK_OK = {
    "op": "regularized_risk_argmin",
    "lam": [1, 2],
    "models": [{"loss": [1, 1], "norm2": [4, 1]}, {"loss": [2, 1], "norm2": [1, 1]}],
    "objectives": [[3, 1], [5, 2]],
    "argmin": 1,
}


def test_regularized_risk_certifies():
    assert_certifies([_RISK_OK], **_S78)


def test_regularized_risk_refutes_wrong_argmin():
    assert_refutes([{**_RISK_OK, "argmin": 0}], **_S78)


# --- brier_calibration ---------------------------------------------------------------------

_BRIER_OK = {
    "op": "brier_calibration",
    "forecasts": [[[1, 2], 1], [[1, 2], 0]],
    "sample_brier": [1, 4],
    "bins": [{"p": [1, 2], "count": 2, "positives": 1}],
    "expected_compare": {"q": [3, 4], "p1": [3, 4], "p2": [1, 2], "e1": [3, 16], "e2": [1, 4]},
}


def test_brier_calibration_certifies():
    assert_certifies([_BRIER_OK], **_S78)


def test_brier_calibration_refutes_improper_score_claim():
    bad = dict(_BRIER_OK)
    bad["expected_compare"] = {"q": [3, 4], "p1": [3, 4], "p2": [1, 2], "e1": [1, 4], "e2": [1, 4]}
    assert_refutes([bad], **_S78)


def test_brier_calibration_refutes_wrong_bin_count():
    bad = dict(_BRIER_OK)
    bad["bins"] = [{"p": [1, 2], "count": 3, "positives": 1}]
    assert_refutes([bad], **_S78)


# --- vc_class_shatter -------------------------------------------------------------------------
#
# One fixture per hypothesis class, each carrying the two-sided proof the op
# requires: 2^d witnessed labelings of d points (VC >= d) and a structurally
# blocked pattern on d+1 points (VC < d+1).


def _q(value):  # a bare integer as the [num, den] pair the oracle parses
    return [value, 1]


_VC_INTERVAL_OK = {
    "op": "vc_class_shatter",
    "class": "interval",  # VC = 2
    "shatter_points": [_q(1), _q(2)],
    "labelings": [
        {"labels": [0, 0], "witness": [_q(3), _q(4)]},
        {"labels": [1, 0], "witness": [[1, 2], [3, 2]]},
        {"labels": [0, 1], "witness": [[3, 2], [5, 2]]},
        {"labels": [1, 1], "witness": [_q(0), _q(3)]},
    ],
    "upper_points": [_q(1), _q(2), _q(3)],
    "impossible_pattern": [1, 0, 1],
    "shatterable": False,
}

_VC_THRESHOLD_OK = {
    "op": "vc_class_shatter",
    "class": "threshold",  # VC = 1
    "shatter_points": [_q(1)],
    "labelings": [
        {"labels": [1], "witness": [_q(1)]},
        {"labels": [0], "witness": [_q(2)]},
    ],
    "upper_points": [_q(1), _q(2)],
    "impossible_pattern": [1, 0],
    "shatterable": False,
}

# (0,0), (4,0), (0,4) shattered by the eight half-planes below; (1,1) sits
# inside that triangle, so 1,1,1,0 is Radon-blocked.
_VC_HALFPLANE_OK = {
    "op": "vc_class_shatter",
    "class": "halfplane",  # VC = 3
    "shatter_points": [[_q(0), _q(0)], [_q(4), _q(0)], [_q(0), _q(4)]],
    "labelings": [
        {"labels": [0, 0, 0], "witness": [_q(1), _q(0), _q(5)]},
        {"labels": [1, 0, 0], "witness": [_q(-4), _q(-4), _q(0)]},
        {"labels": [0, 1, 0], "witness": [_q(4), _q(0), _q(16)]},
        {"labels": [0, 0, 1], "witness": [_q(0), _q(4), _q(16)]},
        {"labels": [1, 1, 0], "witness": [_q(0), _q(-4), _q(0)]},
        {"labels": [1, 0, 1], "witness": [_q(-4), _q(0), _q(0)]},
        {"labels": [0, 1, 1], "witness": [_q(4), _q(4), _q(16)]},
        {"labels": [1, 1, 1], "witness": [_q(1), _q(0), _q(0)]},
    ],
    "upper_points": [[_q(0), _q(0)], [_q(4), _q(0)], [_q(0), _q(4)], [_q(1), _q(1)]],
    "impossible_pattern": [1, 1, 1, 0],
    "shatterable": False,
    "radon": {
        "pos": [0, 1, 2], "neg": [3],
        "pos_weights": [[1, 2], [1, 4], [1, 4]],
        "neg_weights": [_q(1)],
    },
}


def test_vc_class_shatter_certifies_every_class():
    for payload in (_VC_INTERVAL_OK, _VC_THRESHOLD_OK, _VC_HALFPLANE_OK):
        assert_certifies([payload], **_S78)


def test_vc_class_shatter_refutes_wrong_interval_label():
    bad = dict(_VC_INTERVAL_OK)
    bad["labelings"] = [
        {"labels": [0, 0], "witness": [_q(3), _q(4)]},
        {"labels": [1, 0], "witness": [[1, 2], [5, 2]]},  # contains both points
        {"labels": [0, 1], "witness": [[3, 2], [5, 2]]},
        {"labels": [1, 1], "witness": [_q(0), _q(3)]},
    ]
    assert_refutes([bad], **_S78)


def test_vc_class_shatter_refutes_three_point_shatter_claim():
    bad = dict(_VC_INTERVAL_OK)
    bad["shatterable"] = True
    assert_refutes([bad], **_S78)


def test_vc_class_shatter_refutes_realizable_pattern():
    """0,1 IS realizable by a threshold, so it is no upper bound."""
    bad = dict(_VC_THRESHOLD_OK)
    bad["impossible_pattern"] = [0, 1]
    assert_refutes([bad], **_S78)


def test_vc_class_shatter_refutes_interval_pattern_on_the_wrong_class():
    """1,0,1 is realizable by a HALF-PLANE, so the interval argument does not
    carry over: a class-blind op that hardcoded [1, 0, 1] would accept this."""
    bad = dict(_VC_HALFPLANE_OK)
    bad["impossible_pattern"] = [1, 0, 1, 0]
    assert_refutes([bad], **_S78)


def test_vc_class_shatter_refutes_radon_hulls_that_do_not_meet():
    bad = dict(_VC_HALFPLANE_OK)
    bad["radon"] = dict(_VC_HALFPLANE_OK["radon"], pos_weights=[[1, 4], [1, 2], [1, 4]])
    assert_refutes([bad], **_S78)


def test_vc_class_shatter_refutes_halves_that_pin_different_dimensions():
    bad = dict(_VC_INTERVAL_OK)
    bad["upper_points"] = [_q(1), _q(2), _q(3), _q(4)]
    bad["impossible_pattern"] = [1, 0, 1, 0]
    assert_refutes([bad], **_S78)


# =============================================================================
# Stage 79
# =============================================================================

_VELOCITY = [0, 1, -1, 0]
_LENGTH = [0, 1, 0, 0]


def test_dim_vector_check_certifies_add_and_mul():
    # NOTE: PLAN §3.9 names the add/mul selector "op", which collides with the
    # payload op-dispatch key — the shipped contract uses "mode" (defaulting
    # from the presence of "valid" vs "result").
    force = [1, 1, -2, 0]
    assert_certifies(
        [
            {"op": "dim_vector_check", "mode": "add", "terms": [_VELOCITY, _VELOCITY], "valid": True},
            {"op": "dim_vector_check", "terms": [_VELOCITY, _LENGTH], "valid": False},
            {"op": "dim_vector_check", "mode": "mul", "terms": [force, _LENGTH], "result": [1, 2, -2, 0]},
        ],
        **_S79,
    )


def test_dim_vector_check_refutes_mixed_addition_claimed_valid():
    assert_refutes(
        [{"op": "dim_vector_check", "terms": [_VELOCITY, _LENGTH], "valid": True}],
        **_S79,
    )


def test_unit_product_certifies_and_refutes():
    force = [1, 1, -2, 0]
    assert_certifies(
        [{"op": "unit_product", "factors": [force, _LENGTH], "result": [1, 2, -2, 0]}],
        **_S79,
    )
    assert_refutes(
        [{"op": "unit_product", "factors": [force, _LENGTH], "result": [1, 2, -1, 0]}],
        **_S79,
    )


def test_scale_power_law_certifies_and_refutes():
    assert_certifies(
        [
            {"op": "scale_power_law", "exponent": 2, "factor": [3, 1], "result": [9, 1]},
            {"op": "scale_power_law", "exponent": -2, "factor": [2, 1], "result": [1, 4]},
        ],
        **_S79,
    )
    assert_refutes(
        [{"op": "scale_power_law", "exponent": 2, "factor": [3, 1], "result": [6, 1]}],
        **_S79,
    )


def test_balance_eval_certifies_and_refutes():
    assert_certifies(
        [{"op": "balance_eval", "in_rate": [5, 1], "out_coef": [1, 2], "state": [4, 1], "net": [3, 1]}],
        **_S79,
    )
    assert_refutes(
        [{"op": "balance_eval", "in_rate": [5, 1], "out_coef": [1, 2], "state": [4, 1], "net": [2, 1]}],
        **_S79,
    )


def test_sensitivity_percent_certifies_and_refutes():
    assert_certifies(
        [{"op": "sensitivity_percent", "exponents": [2, -1], "deltas_pct": [[1, 100], [2, 100]], "result_pct": [0, 1]}],
        **_S79,
    )
    assert_refutes(
        [{"op": "sensitivity_percent", "exponents": [2, -1], "deltas_pct": [[1, 100], [2, 100]], "result_pct": [1, 100]}],
        **_S79,
    )


# --- model_fit_inverse_square (PLAN §2/79.7 example) ---------------------------------

_FIT_OK = {
    "op": "model_fit_inverse_square",
    "data": [[1, 80], [2, 20], [4, 5]],
    "C": 80,
    "predict_r": 8,
    "predict_num": 5, "predict_den": 4,
}


def test_model_fit_certifies_plan_example():
    assert_certifies([_FIT_OK], **_S79)


def test_model_fit_refutes_broken_data_point():
    assert_refutes([{**_FIT_OK, "data": [[1, 80], [2, 25], [4, 5]]}], **_S79)


def test_model_fit_refutes_wrong_prediction():
    assert_refutes([{**_FIT_OK, "predict_num": 5, "predict_den": 2}], **_S79)


# =============================================================================
# Stage 80
# =============================================================================

_ATOMS = [["a", [2, 1]], ["b", [3, 1]], ["c", [6, 1]]]


def test_finite_additivity_certifies_disjoint_and_overlap():
    assert_certifies(
        [
            {"op": "finite_additivity", "atoms": _ATOMS, "A": ["a", "b"], "B": ["c"], "disjoint": True, "mu_union": [11, 1], "mu_sum": [11, 1]},
            {"op": "finite_additivity", "atoms": _ATOMS, "A": ["a", "b"], "B": ["b", "c"], "disjoint": False, "mu_union": [11, 1], "mu_sum": [14, 1]},
        ],
        **_S80,
    )


def test_finite_additivity_refutes_overlap_claimed_disjoint():
    assert_refutes(
        [{"op": "finite_additivity", "atoms": _ATOMS, "A": ["a", "b"], "B": ["b", "c"], "disjoint": True, "mu_union": [11, 1], "mu_sum": [14, 1]}],
        **_S80,
    )


def test_finite_additivity_refutes_wrong_union_mass():
    assert_refutes(
        [{"op": "finite_additivity", "atoms": _ATOMS, "A": ["a", "b"], "B": ["c"], "disjoint": True, "mu_union": [7, 1], "mu_sum": [11, 1]}],
        **_S80,
    )


# --- simple_integral -----------------------------------------------------------------

_INTEGRAL_OK = {
    "op": "simple_integral",
    "atoms_mu": [["a", [1, 2]], ["b", [3, 2]]],
    "f_table": [["a", [4, 1]], ["b", [2, 1]]],
    "integral": [5, 1],
    "total_mass": [2, 1],
    "P_norm": [5, 2],
}


def test_simple_integral_certifies_with_normalization_bridge():
    assert_certifies([_INTEGRAL_OK], **_S80)


def test_simple_integral_refutes_wrong_integral():
    assert_refutes([{**_INTEGRAL_OK, "integral": [4, 1], "P_norm": [2, 1]}], **_S80)


# --- cdf_survival -----------------------------------------------------------------------

_CDF_OK = {
    "op": "cdf_survival",
    "support_probs": [[[1, 1], [1, 4]], [[2, 1], [1, 2]], [[3, 1], [1, 4]]],
    "t": [2, 1],
    "F_t": [3, 4],
    "P_gt": [1, 4],
    "P_ge": [3, 4],
}


def test_cdf_survival_certifies():
    assert_certifies([_CDF_OK], **_S80)


def test_cdf_survival_refutes_boundary_mass_confusion():
    # P(X >= 2) = 3/4, not P(X > 2) = 1/4: the >= vs > distinction is checked.
    assert_refutes([{**_CDF_OK, "P_ge": [1, 4]}], **_S80)


# --- poly_density_normalize (PLAN §2/80.5 example) ------------------------------------------

_DENSITY_OK = {
    "op": "poly_density_normalize",
    "poly_c_coeffs": [0, 1],
    "lo": 0, "hi": 2,
    "c_num": 1, "c_den": 2,
    "prob_lo": 1, "prob_hi": 2,
    "prob_num": 3, "prob_den": 4,
    "nonneg_on_support": True,
}


def test_poly_density_certifies_plan_example_and_no_c_branch():
    assert_certifies(
        [
            _DENSITY_OK,
            {"op": "poly_density_normalize", "poly_c_coeffs": [1, -1], "lo": 0, "hi": 2, "c_exists": False},
        ],
        **_S80,
    )


def test_poly_density_refutes_wrong_constant():
    assert_refutes([{**_DENSITY_OK, "c_num": 1, "c_den": 3}], **_S80)


def test_poly_density_refutes_wrong_probability():
    assert_refutes([{**_DENSITY_OK, "prob_num": 1, "prob_den": 2}], **_S80)


def test_poly_density_refutes_false_no_c_claim():
    assert_refutes(
        [{"op": "poly_density_normalize", "poly_c_coeffs": [0, 1], "lo": 0, "hi": 2, "c_exists": False}],
        **_S80,
    )


# --- affine_change_of_var ---------------------------------------------------------------------


def test_affine_change_of_var_certifies_including_negative_scale():
    assert_certifies(
        [
            # X ~ U[0,2] (density 1/2); Y = 2X + 1 -> density 1/4 on [1, 5].
            {"op": "affine_change_of_var", "fX_coeffs": [[1, 2]], "support": [0, 2], "a": [2, 1], "b": [1, 1], "fY_coeffs": [[1, 4]], "image": [1, 5]},
            # f_X = x/2 on [0,2]; Y = 2X -> f_Y = y/8 on [0, 4].
            {"op": "affine_change_of_var", "fX_coeffs": [0, [1, 2]], "support": [0, 2], "a": [2, 1], "b": [0, 1], "fY_coeffs": [0, [1, 8]], "image": [0, 4]},
            # Negative scale: Y = -X flips the support.
            {"op": "affine_change_of_var", "fX_coeffs": [[1, 2]], "support": [0, 2], "a": [-1, 1], "b": [0, 1], "fY_coeffs": [[1, 2]], "image": [-2, 0]},
        ],
        **_S80,
    )


def test_affine_change_of_var_refutes_missing_jacobian():
    assert_refutes(
        [{"op": "affine_change_of_var", "fX_coeffs": [[1, 2]], "support": [0, 2], "a": [2, 1], "b": [1, 1], "fY_coeffs": [[1, 2]], "image": [1, 5]}],
        **_S80,
    )


# --- total_expectation -------------------------------------------------------------------------


def test_total_expectation_certifies_and_refutes():
    assert_certifies(
        [{"op": "total_expectation", "parts": [{"p": [1, 3], "e": [6, 1]}, {"p": [2, 3], "e": [3, 1]}], "total": [4, 1]}],
        **_S80,
    )
    assert_refutes(
        [{"op": "total_expectation", "parts": [{"p": [1, 3], "e": [6, 1]}, {"p": [2, 3], "e": [3, 1]}], "total": [5, 1]}],
        **_S80,
    )


def test_total_expectation_refutes_non_partition_weights():
    assert_refutes(
        [{"op": "total_expectation", "parts": [{"p": [1, 3], "e": [6, 1]}, {"p": [1, 3], "e": [3, 1]}], "total": [3, 1]}],
        **_S80,
    )
