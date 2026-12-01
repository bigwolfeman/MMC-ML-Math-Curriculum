"""Accept + refute tests for the stage 71/72 breadth analysis verified_goal ops.

Every op has (a) a payload that certifies at C2 through the real
``build_certification_report`` path and (b) at least one wrong payload that
REFUTES. Math sources: PLAN §2/§3.1/§3.2 worked examples ([MECH] recomputed).
"""

from __future__ import annotations

from _breadth_payload_fixture import assert_certifies, assert_refutes

_S71 = {"stage": "71.2", "check_id": "verified_analysis_sequences_exact"}
_S72 = {"stage": "72.3", "check_id": "verified_analysis_functions_exact"}


# --- limit_witness_linear_frac (PLAN §1.4 worked example) -------------------
# a_n=(5n-2)/(2n+3), L=5/2, eps=1/100: |a_n-L| = 19/(4n+6); N=474 works, 473 fails.

_LIMIT_OK = {
    "op": "limit_witness_linear_frac",
    "p": 5, "q": -2, "r": 2, "s": 3,
    "L_num": 5, "L_den": 2, "eps_num": 1, "eps_den": 100, "N": 474,
}


def test_limit_witness_certifies_explicit_n():
    assert_certifies([_LIMIT_OK], **_S71)
    assert_certifies([{**_LIMIT_OK, "tight": True}], **_S71)


def test_limit_witness_refutes_wrong_limit():
    assert_refutes([{**_LIMIT_OK, "L_num": 3, "L_den": 2}], **_S71)


def test_limit_witness_refutes_insufficient_n():
    assert_refutes([{**_LIMIT_OK, "N": 473}], **_S71)


def test_limit_witness_refutes_non_tight_witness():
    assert_refutes([{**_LIMIT_OK, "N": 1000, "tight": True}], **_S71)


def test_limit_witness_refutes_nonpositive_denominator():
    assert_refutes([{**_LIMIT_OK, "s": -100000}], **_S71)


# --- monotone_diff_frac (71.10 example: a_n = 2 - 1/(n+1)) ------------------

_MONO_OK = {
    "op": "monotone_diff_frac",
    "num_poly": [1],
    "den_roots_shift": [1, 2],
    "direction": "increasing",
}


def test_monotone_diff_certifies_increasing():
    assert_certifies([_MONO_OK], **_S71)


def test_monotone_diff_refutes_wrong_direction():
    assert_refutes([{**_MONO_OK, "direction": "decreasing"}], **_S71)


def test_monotone_diff_refutes_zero_numerator():
    assert_refutes([{**_MONO_OK, "num_poly": [0]}], **_S71)


# --- bound_pair -------------------------------------------------------------
# a_n = 2 - 1/(n+1): terms 3/2, 5/3, 7/4; bounded in [3/2, 2).

_BOUND_OK = {
    "op": "bound_pair",
    "lo": [3, 2], "hi": [2, 1],
    "terms": [[3, 2], [5, 3], [7, 4]],
    "first_term": [3, 2],
    "strict_hi": True,
}


def test_bound_pair_certifies():
    assert_certifies([_BOUND_OK], **_S71)


def test_bound_pair_refutes_violated_upper_bound():
    assert_refutes([{**_BOUND_OK, "hi": [7, 4]}], **_S71)


def test_bound_pair_refutes_wrong_first_term():
    assert_refutes([{**_BOUND_OK, "first_term": [5, 3]}], **_S71)


# --- squeeze_witness --------------------------------------------------------
# |a_n| <= 3/n squeeze with eps=1/50: N=151 works (3/151 < 1/50).


def test_squeeze_witness_certifies():
    assert_certifies(
        [{"op": "squeeze_witness", "lo_coef": [-3, 1], "hi_coef": [3, 1], "eps": [1, 50], "N": 151}],
        **_S71,
    )


def test_squeeze_witness_refutes_insufficient_n():
    assert_refutes(
        [{"op": "squeeze_witness", "lo_coef": [-3, 1], "hi_coef": [3, 1], "eps": [1, 50], "N": 150}],
        **_S71,
    )


# --- cauchy_tail_witness ----------------------------------------------------
# tail 1/(N+1) < 1/100 at N=100.


def test_cauchy_tail_certifies():
    assert_certifies(
        [{"op": "cauchy_tail_witness", "tail_coef": [1, 1], "eps": [1, 100], "N": 100}],
        **_S71,
    )


def test_cauchy_tail_refutes_insufficient_n():
    assert_refutes(
        [{"op": "cauchy_tail_witness", "tail_coef": [1, 1], "eps": [1, 100], "N": 99}],
        **_S71,
    )


# --- subseq_limits_distinct ---------------------------------------------------


def test_subseq_limits_certifies_distinct_and_equal():
    assert_certifies(
        [
            {"op": "subseq_limits_distinct", "even_limit": [1, 1], "odd_limit": [-1, 1], "distinct": True},
            {"op": "subseq_limits_distinct", "even_limit": [2, 3], "odd_limit": [4, 6], "distinct": False},
        ],
        **_S71,
    )


def test_subseq_limits_refutes_false_distinctness():
    assert_refutes(
        [{"op": "subseq_limits_distinct", "even_limit": [1, 2], "odd_limit": [2, 4], "distinct": True}],
        **_S71,
    )


# --- series_gate --------------------------------------------------------------


def test_series_gate_certifies_geometric_and_p_series():
    assert_certifies(
        [
            {"op": "series_gate", "kind": "geometric", "params": {"r": [2, 3]}, "converges": True},
            {"op": "series_gate", "kind": "geometric", "params": {"r": [3, 2]}, "converges": False},
            {"op": "series_gate", "kind": "p_series", "params": {"p": [2, 1]}, "converges": True},
            {"op": "series_gate", "kind": "p_series", "params": {"p": [1, 1]}, "converges": False},
        ],
        **_S71,
    )


def test_series_gate_certifies_comparison():
    # a_n = 1/(n^2+1) <= 1 * 1/n^2 for n=1..5; target p-series p=2 converges.
    assert_certifies(
        [
            {
                "op": "series_gate",
                "kind": "comparison",
                "params": {
                    "terms_a": [[1, 2], [1, 5], [1, 10], [1, 17], [1, 26]],
                    "terms_b": [[1, 1], [1, 4], [1, 9], [1, 16], [1, 25]],
                    "c": [1, 1],
                    "target": {"kind": "p_series", "params": {"p": [2, 1]}, "converges": True},
                },
                "converges": True,
            }
        ],
        **_S71,
    )


def test_series_gate_refutes_divergent_geometric_claimed_convergent():
    assert_refutes(
        [{"op": "series_gate", "kind": "geometric", "params": {"r": [3, 2]}, "converges": True}],
        **_S71,
    )


def test_series_gate_refutes_comparison_with_divergent_target():
    assert_refutes(
        [
            {
                "op": "series_gate",
                "kind": "comparison",
                "params": {
                    "terms_a": [[1, 2], [1, 5], [1, 10], [1, 17], [1, 26]],
                    "terms_b": [[1, 1], [1, 2], [1, 3], [1, 4], [1, 5]],
                    "c": [1, 1],
                    "target": {"kind": "p_series", "params": {"p": [1, 1]}, "converges": True},
                },
                "converges": True,
            }
        ],
        **_S71,
    )


def test_series_gate_refutes_broken_termwise_bound():
    assert_refutes(
        [
            {
                "op": "series_gate",
                "kind": "comparison",
                "params": {
                    "terms_a": [[2, 1], [1, 5], [1, 10], [1, 17], [1, 26]],
                    "terms_b": [[1, 1], [1, 4], [1, 9], [1, 16], [1, 25]],
                    "c": [1, 1],
                    "target": {"kind": "p_series", "params": {"p": [2, 1]}, "converges": True},
                },
                "converges": True,
            }
        ],
        **_S71,
    )


# --- telescope_partial_sum (71.10 example: N=20, S=20/21, tail 1/21 < 1/20) ---

_TELE_OK = {
    "op": "telescope_partial_sum",
    "N": 20,
    "sum_num": 20, "sum_den": 21,
    "limit_num": 1, "limit_den": 1,
    "tail_bound_num": 1, "tail_bound_den": 21,
    "eps_num": 1, "eps_den": 20,
}


def test_telescope_partial_sum_certifies():
    assert_certifies([_TELE_OK], **_S71)


def test_telescope_partial_sum_refutes_wrong_sum():
    assert_refutes([{**_TELE_OK, "sum_num": 19}], **_S71)


def test_telescope_partial_sum_refutes_tail_not_below_eps():
    assert_refutes([{**_TELE_OK, "eps_num": 1, "eps_den": 25}], **_S71)


# --- alt_series_bound ---------------------------------------------------------
# Alternating harmonic: c_n = 1/n, |S - S_4| <= c_5 = 1/5.

_ALT_OK = {"op": "alt_series_bound", "kind": "reciprocal", "a": 1, "b": 0, "N": 4, "bound": [1, 5]}


def test_alt_series_bound_certifies():
    assert_certifies([_ALT_OK], **_S71)


def test_alt_series_bound_refutes_wrong_bound():
    assert_refutes([{**_ALT_OK, "bound": [1, 4]}], **_S71)


def test_alt_series_bound_certifies_nonvanishing_rejection():
    assert_certifies(
        [{"op": "alt_series_bound", "kind": "geometric", "r": [3, 2], "applicable": False}],
        **_S71,
    )


def test_alt_series_bound_refutes_false_applicability():
    # r = 3/2 >= 1: the alternating series test is NOT applicable.
    assert_refutes(
        [{"op": "alt_series_bound", "kind": "geometric", "r": [3, 2], "applicable": True, "N": 4, "bound": [81, 16]}],
        **_S71,
    )


# --- radius_geometric ---------------------------------------------------------
# Sum (x-1)^n / (n * 3^n): R=3; x=4 harmonic diverges, x=-2 alternating converges.

_RADIUS_OK = {
    "op": "radius_geometric",
    "center": [1, 1], "ratio_den": [3, 1], "R": [3, 1],
    "variant": "over_n",
    "endpoints": [
        {"x": [4, 1], "converges": False},
        {"x": [-2, 1], "converges": True},
    ],
}


def test_radius_geometric_certifies():
    assert_certifies([_RADIUS_OK], **_S71)


def test_radius_geometric_refutes_wrong_radius():
    assert_refutes([{**_RADIUS_OK, "R": [4, 1]}], **_S71)


def test_radius_geometric_refutes_wrong_endpoint_verdict():
    wrong = {**_RADIUS_OK, "endpoints": [{"x": [4, 1], "converges": True}]}
    assert_refutes([wrong], **_S71)


# =============================================================================
# Stage 72
# =============================================================================

# --- eps_delta_linear: f = 3x+1, eps=1/10 -> delta <= 1/30 --------------------


def test_eps_delta_linear_certifies():
    assert_certifies(
        [{"op": "eps_delta_linear", "slope": [3, 1], "eps": [1, 10], "delta": [1, 30]}],
        **_S72,
    )


def test_eps_delta_linear_refutes_oversized_delta():
    assert_refutes(
        [{"op": "eps_delta_linear", "slope": [3, 1], "eps": [1, 10], "delta": [1, 20]}],
        **_S72,
    )


# --- eps_delta_local_quadratic: x^2 at a=2, w=1 -> |x+a| < 5, delta=eps/5 -----


def test_eps_delta_local_quadratic_certifies():
    assert_certifies(
        [
            {
                "op": "eps_delta_local_quadratic",
                "a": [2, 1], "local_width": [1, 1], "local_bound": [5, 1],
                "eps": [1, 10], "delta": [1, 50],
            }
        ],
        **_S72,
    )


def test_eps_delta_local_quadratic_refutes_undersized_bound():
    assert_refutes(
        [
            {
                "op": "eps_delta_local_quadratic",
                "a": [2, 1], "local_width": [1, 1], "local_bound": [4, 1],
                "eps": [1, 10], "delta": [1, 40],
            }
        ],
        **_S72,
    )


def test_eps_delta_local_quadratic_refutes_oversized_delta():
    assert_refutes(
        [
            {
                "op": "eps_delta_local_quadratic",
                "a": [2, 1], "local_width": [1, 1], "local_bound": [5, 1],
                "eps": [1, 10], "delta": [1, 10],
            }
        ],
        **_S72,
    )


# --- limit_vs_value -----------------------------------------------------------


def test_limit_vs_value_certifies_all_kinds():
    assert_certifies(
        [
            {"op": "limit_vs_value", "left": [2, 1], "right": [2, 1], "has_value": True, "value": [2, 1], "kind": "continuous"},
            {"op": "limit_vs_value", "left": [2, 1], "right": [2, 1], "has_value": True, "value": [5, 1], "kind": "removable"},
            {"op": "limit_vs_value", "left": [2, 1], "right": [2, 1], "has_value": False, "kind": "removable"},
            {"op": "limit_vs_value", "left": [1, 1], "right": [3, 1], "has_value": True, "value": [1, 1], "kind": "jump"},
        ],
        **_S72,
    )


def test_limit_vs_value_refutes_misclassification():
    assert_refutes(
        [{"op": "limit_vs_value", "left": [2, 1], "right": [2, 1], "has_value": True, "value": [5, 1], "kind": "continuous"}],
        **_S72,
    )


# --- sup_inf_attain (72.3 example: S = [1/3, 2)) ------------------------------

_SUP_OK = {
    "op": "sup_inf_attain",
    "lo_num": 1, "lo_den": 3, "hi_num": 2, "hi_den": 1,
    "lo_closed": True, "hi_closed": False,
    "inf_attained": True, "sup_attained": False,
}


def test_sup_inf_attain_certifies():
    assert_certifies([_SUP_OK], **_S72)


def test_sup_inf_attain_refutes_false_attainment():
    assert_refutes([{**_SUP_OK, "sup_attained": True}], **_S72)


def test_sup_inf_attain_refutes_inverted_interval():
    assert_refutes([{**_SUP_OK, "lo_num": 3, "lo_den": 1}], **_S72)


# --- interval_compact_gate ------------------------------------------------------

_COMPACT_OK = {
    "op": "interval_compact_gate",
    "lo": [0, 1], "hi": [1, 1],
    "lo_closed": True, "hi_closed": True, "compact": True,
}


def test_interval_compact_gate_certifies():
    assert_certifies(
        [
            _COMPACT_OK,
            {**_COMPACT_OK, "hi_closed": False, "compact": False},
            {**_COMPACT_OK, "pole": {"p": [1, 2], "in_interval": True}},
            {**_COMPACT_OK, "pole": {"p": [3, 2], "in_interval": False}},
        ],
        **_S72,
    )


def test_interval_compact_gate_refutes_open_interval_claimed_compact():
    assert_refutes([{**_COMPACT_OK, "lo_closed": False}], **_S72)


def test_interval_compact_gate_refutes_wrong_pole_membership():
    assert_refutes([{**_COMPACT_OK, "pole": {"p": [1, 2], "in_interval": False}}], **_S72)


# --- ivt_bracket: f = x^2 - 2 on [1, 2], target 0 -------------------------------


def test_ivt_bracket_certifies_gate_and_rejection():
    assert_certifies(
        [
            {"op": "ivt_bracket", "f_poly": [-2, 0, 1], "lo": [1, 1], "hi": [2, 1], "target": [0, 1], "gate": True},
            {"op": "ivt_bracket", "f_poly": [-2, 0, 1], "lo": [2, 1], "hi": [3, 1], "target": [0, 1], "gate": False},
        ],
        **_S72,
    )


def test_ivt_bracket_refutes_false_gate():
    assert_refutes(
        [{"op": "ivt_bracket", "f_poly": [-2, 0, 1], "lo": [2, 1], "hi": [3, 1], "target": [0, 1], "gate": True}],
        **_S72,
    )


# --- evt_gate: f = x^3 - 3x on [-2, 2] ------------------------------------------
# f' = 3x^2 - 3, critical x = +-1; f(-2)=-2, f(-1)=2, f(1)=-2, f(2)=2.

_EVT_OK = {
    "op": "evt_gate",
    "f_poly": [0, -3, 0, 1],
    "lo": [-2, 1], "hi": [2, 1],
    "candidates": [[-1, 1], [1, 1]],
    "min": [-2, 1], "max": [2, 1],
    "argmin": [1, 1], "argmax": [-1, 1],
}


def test_evt_gate_certifies():
    assert_certifies([_EVT_OK], **_S72)


def test_evt_gate_refutes_wrong_extremum():
    assert_refutes([{**_EVT_OK, "max": [3, 1]}], **_S72)


def test_evt_gate_refutes_missing_critical_point():
    assert_refutes([{**_EVT_OK, "candidates": [[1, 1]], "argmax": [2, 1]}], **_S72)


def test_evt_gate_refutes_irrational_critical_points():
    # f = x^3 - 2x has critical points +-sqrt(2/3): outside the exact contract.
    assert_refutes(
        [{**_EVT_OK, "f_poly": [0, -2, 0, 1], "candidates": [], "argmax": [2, 1], "max": [4, 1], "min": [-4, 1], "argmin": [-2, 1]}],
        **_S72,
    )


# --- riemann_sum: f = x^2 on [0,2], 4 equal cells, midpoint = 21/8 ---------------

_RIEMANN_OK = {
    "op": "riemann_sum",
    "partition": [[0, 1], [1, 2], [1, 1], [3, 2], [2, 1]],
    "rule": "mid",
    "f_poly": [0, 0, 1],
    "value": [21, 8],
}


def test_riemann_sum_certifies_mid_and_left():
    assert_certifies(
        [
            _RIEMANN_OK,
            {**_RIEMANN_OK, "rule": "left", "value": [7, 4]},
        ],
        **_S72,
    )


def test_riemann_sum_refutes_wrong_value():
    assert_refutes([{**_RIEMANN_OK, "value": [11, 4]}], **_S72)


def test_riemann_sum_refutes_non_increasing_partition():
    assert_refutes(
        [{**_RIEMANN_OK, "partition": [[0, 1], [1, 1], [1, 2], [3, 2], [2, 1]]}],
        **_S72,
    )


# --- payload binding rules apply to the breadth band --------------------------


def test_breadth_payload_answer_tampering_is_refuted():
    from dataclasses import replace

    from _breadth_payload_fixture import breadth_problem
    from olympiad_data.certification import build_certification_report

    problem = breadth_problem(
        [_LIMIT_OK], stage="71.2", check_id="verified_analysis_sequences_exact"
    )
    tampered = replace(problem, answer="N=473")
    report = build_certification_report(tampered, required_level="C2", use_z3=False)
    check = next(
        c for c in report.checks if c.id == "verified_analysis_sequences_exact"
    )
    assert check.status.value == "refuted"
    assert any("answer binding" in detail for detail in check.details)
    assert not report.accepted


def test_breadth_payload_check_id_is_stage_bound():
    # A stage-72 problem carrying stage-71's check id must refute.
    from _breadth_payload_fixture import breadth_problem
    from olympiad_data.certification import build_certification_report

    problem = breadth_problem(
        [_LIMIT_OK], stage="72.1", check_id="verified_analysis_sequences_exact"
    )
    report = build_certification_report(problem, required_level="C2", use_z3=False)
    check = next(
        c for c in report.checks if c.id == "verified_analysis_sequences_exact"
    )
    assert check.status.value == "refuted"
    assert any("check id mismatch" in detail for detail in check.details)
