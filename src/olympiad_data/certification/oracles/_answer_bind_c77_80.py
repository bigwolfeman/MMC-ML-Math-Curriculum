"""Cluster answer binders for the stage 71-84 breadth band (see _answer_bind).

Each binder recomputes the canonical answer for its substage from the payload's
VERIFIED check fields (op-recomputed => canonical for recompute ops; canonical
witness recomputed from grounded inputs for sufficiency ops) and returns the
answer STRING the generator emits. Return None (raise _Skip) when the payload
does not carry this substage's answer-bearing op, so oracle-level op fixtures
that reuse the substage name for a different op stay unbound (lenient).

Covers roots 77 (numerical/approximation), 78 (information/learning), 79
(modeling/dimensional), 80 (measure/probability) -- see
``verified_goal_breadth_c3.py`` for the generator this mirrors.

All the ops exercised here are RECOMPUTE ops (the oracle's ``_ops_dynamics``/
``_ops_information`` fully recomputes and requires-equal every field this
module reads), so binders read the verified field directly rather than
re-deriving it -- consistent with the 71/72 binders in ``_answer_bind.py``.
There are no free (unpinned) sufficiency witnesses in this cluster: even the
77.3 bisection final bracket and 77.4/77.8 Newton step are exact functions of
grounded inputs the op itself checks link-by-link, so reading the check's own
terminal field is already a genuine recompute bind, not a trust-the-generator
echo.
"""

from __future__ import annotations

from fractions import Fraction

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


# ---------------------------------------------------------------------------
# Local helpers (flat ``<key>_num``/``<key>_den`` pairs, bare-int-or-[n,d]).
# ---------------------------------------------------------------------------


def _flat(check: dict, key: str) -> Fraction:
    num = check.get(f"{key}_num")
    den = check.get(f"{key}_den")
    if (
        not isinstance(num, int) or isinstance(num, bool)
        or not isinstance(den, int) or isinstance(den, bool)
        or den == 0
    ):
        raise _Skip(f"{key} flat-rational shape")
    return Fraction(num, den)


def _ri(value) -> Fraction:
    """Parse a bare int OR a [num, den] pair (the generators' ``_emit_bound``/
    ``_emit_poly`` convention: denominator-1 values are emitted bare)."""

    if isinstance(value, int) and not isinstance(value, bool):
        return Fraction(value)
    return _rat(value)


# ===========================================================================
# Stage 77 -- Numerical and Approximation Methods.
# (verified_goal_breadth_c3._numerical77_data)
# ===========================================================================


def _b_77_1(checks: list[dict]) -> str:
    c = _find(checks, "round_half_up")
    result = c.get("result")
    if not isinstance(result, str):
        raise _Skip("round_half_up result type")
    return result


def _b_77_2(checks: list[dict]) -> str:
    c = _find(checks, "error_propagation_first_order")
    if c.get("rel_undefined") is True:
        return "rel_undefined"
    if "rel_bound" in c:
        return f"rel={_fs(_rat(c.get('rel_bound')))}"
    raise _Skip("error_propagation_first_order shape")


def _b_77_3(checks: list[dict]) -> str:
    c = _find(checks, "bisection_bracket")
    if c.get("gate") is False:
        return "no_sign_change"
    brackets = c.get("brackets")
    if not isinstance(brackets, list) or not brackets:
        raise _Skip("bisection_bracket brackets shape")
    last = brackets[-1]
    if not (isinstance(last, list) and len(last) == 2):
        raise _Skip("bisection_bracket last-bracket shape")
    lo, hi = _rat(last[0]), _rat(last[1])
    return f"bracket={_fs(lo)}..{_fs(hi)}"


def _b_77_4(checks: list[dict]) -> str:
    c = _find(checks, "newton_root_step")
    if c.get("zero_derivative") is True:
        return "zero_derivative"
    x1 = _flat(c, "x1")
    return f"x1={_fs(x1)}"


def _b_77_5(checks: list[dict]) -> str:
    c = _find(checks, "quadrature_trap_mid")
    return f"I={_fs(_rat(c.get('value')))}"


def _b_77_6(checks: list[dict]) -> str:
    c = _find(checks, "finite_difference")
    if c.get("undefined") is True:
        return "undefined"
    if "value" not in c:
        raise _Skip("finite_difference value missing")
    return f"D={_fs(_rat(c.get('value')))}"


def _b_77_7(checks: list[dict]) -> str:
    c = _find(checks, "condition_number_rel")
    if c.get("undefined") is True:
        return "undefined"
    if "kappa" not in c:
        raise _Skip("condition_number_rel kappa missing")
    return f"kappa={_fs(_rat(c.get('kappa')))}"


def _b_77_8(checks: list[dict]) -> str:
    # Assembly: requires the bisection chain, the Newton step, and the
    # tolerance leaf together -- this keeps it disjoint from the op-level
    # fixtures that reuse "77.8" as a generic stage label for a single op.
    bis = _find(checks, "bisection_bracket")
    new = _find(checks, "newton_root_step")
    _find(checks, "abs_diff_lt")
    if bis.get("gate") is False or "brackets" not in bis:
        raise _Skip("77.8 bisection_bracket shape")
    if new.get("zero_derivative") is True:
        raise _Skip("77.8 newton_root_step shape")
    x1 = _flat(new, "x1")
    return f"x1={_fs(x1)}"


# ===========================================================================
# Stage 78 -- Information Theory and Statistical Learning Lite.
# (verified_goal_breadth_c3._information78_data)
# ===========================================================================


def _b_78_1(checks: list[dict]) -> str:
    if _has(checks, "entropy_dyadic"):
        c = _find(checks, "entropy_dyadic")
        return f"H={_fs(_rat(c.get('H')))}"
    if _has(checks, "cross_entropy_dyadic"):
        c = _find(checks, "cross_entropy_dyadic")
        return f"Hpq={_fs(_rat(c.get('H_pq')))}"
    if _has(checks, "kl_support_gate"):
        c = _find(checks, "kl_support_gate")
        finite = c.get("finite")
        if not isinstance(finite, bool):
            raise _Skip("kl_support_gate finite flag")
        return "KL=finite" if finite else "KL=infinite"
    raise _Skip("78.1 no matching op")


def _b_78_2(checks: list[dict]) -> str:
    c = _find(checks, "mi_table_dyadic")
    return f"dyadic={_fs(_rat(c.get('dyadic_part')))}"


def _b_78_3(checks: list[dict]) -> str:
    c = _find(checks, "likelihood_compare")
    argmax = c.get("argmax")
    candidates = c.get("candidates")
    if not isinstance(argmax, int) or isinstance(argmax, bool) or not isinstance(candidates, list):
        raise _Skip("likelihood_compare shape")
    if not (0 <= argmax < len(candidates)):
        raise _Skip("likelihood_compare argmax range")
    return f"theta={_fs(_rat(candidates[argmax]))}"


def _b_78_4(checks: list[dict]) -> str:
    c = _find(checks, "bias_variance_mse")
    return f"mse={_fs(_rat(c.get('mse')))}"


def _b_78_5(checks: list[dict]) -> str:
    c = _find(checks, "regularized_risk_argmin")
    argmin = c.get("argmin")
    if not isinstance(argmin, int) or isinstance(argmin, bool):
        raise _Skip("regularized_risk_argmin argmin type")
    return f"model={argmin}"


def _b_78_6(checks: list[dict]) -> str:
    c = _find(checks, "sensitivity_percent")
    _find(checks, "ratio_equal")
    return f"z={_fs(_rat(c.get('result_pct')))}"


def _b_78_7(checks: list[dict]) -> str:
    c = _find(checks, "brier_calibration")
    if "sample_brier" not in c:
        raise _Skip("brier_calibration missing sample_brier")
    return f"brier={_fs(_rat(c.get('sample_brier')))}"


def _b_78_8(checks: list[dict]) -> str:
    # The dimension is READ OFF THE WITNESSES, not off a claimed field and not
    # from a literal: d is how many points the lower-bound half shatters, and
    # the payload only pins a value when the upper-bound half blocks d+1 of
    # them. (The oracle's vc_class_shatter has already replayed every
    # membership test and the impossibility argument; this binder only has to
    # agree with it on the shape.) A payload carrying one half establishes
    # VC>=d or VC<d+1 alone -- not an answer -- so it stays unbound.
    c = _find(checks, "vc_class_shatter")
    lower = c.get("shatter_points")
    upper = c.get("upper_points")
    labelings = c.get("labelings")
    if not isinstance(lower, list) or not lower:
        raise _Skip("78.8 missing shatter_points (lower-bound) section")
    if not isinstance(upper, list) or not upper:
        raise _Skip("78.8 missing upper_points (upper-bound) section")
    if not isinstance(labelings, list):
        raise _Skip("78.8 labelings shape")
    dimension = len(lower)
    if len(labelings) != 2**dimension:
        raise _Skip("78.8 labelings do not cover the 2^d patterns")
    if len(upper) != dimension + 1:
        raise _Skip("78.8 upper-bound set is not the shattered size plus one")
    return f"VC={dimension}"


def _b_78_9(checks: list[dict]) -> str:
    ent = _find(checks, "entropy_dyadic")
    _find(checks, "cross_entropy_dyadic")
    mle = _find(checks, "likelihood_compare")
    h = _rat(ent.get("H"))
    argmax = mle.get("argmax")
    candidates = mle.get("candidates")
    if not isinstance(argmax, int) or isinstance(argmax, bool) or not isinstance(candidates, list):
        raise _Skip("78.9 likelihood_compare shape")
    if not (0 <= argmax < len(candidates)):
        raise _Skip("78.9 argmax range")
    theta = _rat(candidates[argmax])
    return f"H={_fs(h)};theta={_fs(theta)}"


# ===========================================================================
# Stage 79 -- Mathematical Modeling and Dimensional Reasoning.
# (verified_goal_breadth_c3._modeling79_data)
# ===========================================================================


def _b_79_1(checks: list[dict]) -> str:
    add_check = None
    for c in checks:
        if isinstance(c, dict) and c.get("op") == "dim_vector_check" and "valid" in c:
            add_check = c
            break
    if add_check is None:
        raise _Skip("79.1 no add-mode dim_vector_check")
    _find(checks, "unit_product")
    valid = add_check.get("valid")
    if not isinstance(valid, bool):
        raise _Skip("79.1 valid flag")
    return "consistent" if valid else "inconsistent"


def _b_79_2(checks: list[dict]) -> str:
    c = _find(checks, "scale_power_law")
    return f"scale={_fs(_rat(c.get('result')))}"


def _b_79_3(checks: list[dict]) -> str:
    """Recompute the verdict from the stated exponent vectors.

    Both modes are now two-sided (D-16): before the repair a mul-mode payload
    could only ever be dimensionless, which is exactly why the operator gave the
    answer away. Neither branch trusts the payload's own `result`/`valid` field
    -- both recompute from `terms`, so the binder is an independent check.
    """
    c = _find(checks, "dim_vector_check")
    terms = c.get("terms")
    if (not isinstance(terms, list) or not terms
            or not all(isinstance(t, list) and len(t) == 4 for t in terms)):
        raise _Skip("79.3 terms shape")
    mode = c.get("mode")
    if mode == "mul":
        product = [sum(term[axis] for term in terms) for axis in range(4)]
        return "dimensionless" if product == [0, 0, 0, 0] else "not_dimensionless"
    if mode == "add":
        # A well-formed sum still carries the dimension of its terms, so the
        # sum is dimensionless only when that shared vector is the zero vector.
        consistent = all(term == terms[0] for term in terms)
        return ("dimensionless" if consistent and terms[0] == [0, 0, 0, 0]
                else "not_dimensionless")
    raise _Skip("79.3 mode")


def _b_79_4(checks: list[dict]) -> str:
    c = _find(checks, "balance_eval")
    return f"net={_fs(_rat(c.get('net')))}"


def _b_79_5(checks: list[dict]) -> str:
    c = _find(checks, "balance_eval")
    if _rat(c.get("net")) != 0:
        raise _Skip("79.5 requires net=0 (equilibrium)")
    _find(checks, "dim_vector_check")
    return f"x={_fs(_rat(c.get('state')))}"


def _b_79_6(checks: list[dict]) -> str:
    c = _find(checks, "sensitivity_percent")
    return f"delta={_fs(_rat(c.get('result_pct')))}"


def _b_79_7(checks: list[dict]) -> str:
    c = _find(checks, "model_fit_inverse_square")
    predict = _flat(c, "predict")
    return f"I={_fs(predict)}"


def _b_79_8(checks: list[dict]) -> str:
    bal = _find(checks, "balance_eval")
    _find(checks, "dim_vector_check")
    _find(checks, "sensitivity_percent")
    scale = _find(checks, "scale_power_law")
    net = _rat(bal.get("net"))
    sc = _rat(scale.get("result"))
    return f"net={_fs(net)};scale={_fs(sc)}"


# ===========================================================================
# Stage 80 -- Measure/Integration and Probability Bridge Lite.
# (verified_goal_breadth_c3._measure80_data)
# ===========================================================================


def _b_80_1(checks: list[dict]) -> str:
    c = _find(checks, "finite_additivity")
    return f"mu={_fs(_rat(c.get('mu_union')))}"


def _b_80_2(checks: list[dict]) -> str:
    c = _find(checks, "simple_integral")
    return f"I={_fs(_rat(c.get('integral')))}"


def _b_80_3(checks: list[dict]) -> str:
    c = _find(checks, "simple_integral")
    if "P_norm" not in c:
        raise _Skip("80.3 requires P_norm")
    return f"E={_fs(_rat(c.get('P_norm')))}"


def _b_80_4(checks: list[dict]) -> str:
    c = _find(checks, "cdf_survival")
    return f"F={_fs(_rat(c.get('F_t')))}"


def _b_80_5(checks: list[dict]) -> str:
    c = _find(checks, "poly_density_normalize")
    if c.get("c_exists") is False:
        return "no_c"  # zero mass: no c satisfies c*0=1
    if c.get("nonneg_on_support") is False:
        # c normalizes the mass but c*g goes negative on the support, so no
        # density exists. Distinct from "no_c": here c is computable, it just
        # does not yield a density.
        return "no_density"
    c_value = _flat(c, "c")
    return f"c={_fs(c_value)}"


def _b_80_6(checks: list[dict]) -> str:
    c = _find(checks, "affine_change_of_var")
    image = c.get("image")
    if not isinstance(image, list) or len(image) != 2:
        raise _Skip("affine_change_of_var image shape")
    lo, hi = _ri(image[0]), _ri(image[1])
    return f"image={_fs(lo)}..{_fs(hi)}"


def _b_80_7(checks: list[dict]) -> str:
    c = _find(checks, "total_expectation")
    return f"E={_fs(_rat(c.get('total')))}"


def _b_80_8(checks: list[dict]) -> str:
    _find(checks, "finite_additivity")
    integ = _find(checks, "simple_integral")
    _find(checks, "total_expectation")
    if "P_norm" not in integ:
        raise _Skip("80.8 requires P_norm")
    return f"E={_fs(_rat(integ.get('P_norm')))}"


BINDERS.update({
    # Stage 77
    "77.1": _b_77_1, "77.2": _b_77_2, "77.3": _b_77_3, "77.4": _b_77_4,
    "77.5": _b_77_5, "77.6": _b_77_6, "77.7": _b_77_7, "77.8": _b_77_8,
    # Stage 78
    "78.1": _b_78_1, "78.2": _b_78_2, "78.3": _b_78_3, "78.4": _b_78_4,
    "78.5": _b_78_5, "78.6": _b_78_6, "78.7": _b_78_7, "78.8": _b_78_8,
    "78.9": _b_78_9,
    # Stage 79
    "79.1": _b_79_1, "79.2": _b_79_2, "79.3": _b_79_3, "79.4": _b_79_4,
    "79.5": _b_79_5, "79.6": _b_79_6, "79.7": _b_79_7, "79.8": _b_79_8,
    # Stage 80
    "80.1": _b_80_1, "80.2": _b_80_2, "80.3": _b_80_3, "80.4": _b_80_4,
    "80.5": _b_80_5, "80.6": _b_80_6, "80.7": _b_80_7, "80.8": _b_80_8,
})

register_binders(BINDERS)
