"""Limits and series: verdicts AND derivations, with sympy as offline oracle
for Taylor coefficients and limit values."""

from fractions import Fraction

import pytest
import sympy as sp

from olympiad_data.symbolic import (
    E, HALF, INF, NEG_INF, NEG_ONE, ONE, TWO, ZERO, NoLimit,
    add, alternating_series_ledger, div, exp, fun, geometric_series_ledger,
    limit_infinity_ledger, limit_ledger, mul, neg, num, one_sided_limit_ledger,
    p_series_ledger, pow_, power_series_radius_ledger, ratio_test_ledger,
    render, root_test_ledger, squeeze_ledger, sub, taylor_ledger, var,
)
from ._sympy_bridge import sym_equal, to_sympy

x = var("x")
n = var("n")
X = sp.Symbol("x")


class TestFiniteLimits:
    def test_direct_substitution(self):
        v, L = limit_ledger(add(pow_(x, TWO), ONE), "x", num(3))
        assert render(v) == "10"
        assert L.steps[0] == ("route", "direct_subst")

    def test_factor_cancel_36_2_style(self):
        f = div(add(pow_(x, TWO), mul(num(-5), x), num(6)), add(x, num(-2)))
        v, L = limit_ledger(f, "x", TWO)
        assert render(v) == "−1"
        assert L.steps[0] == ("route", "factor_cancel")
        # the ÷(x−a) legality gate is mandatory
        assert any(op == "gate" and "≠2" in p for op, p in L.steps)

    def test_lhopital_classifies_form_first(self):
        v, L = limit_ledger(div(fun("sin", x), x), "x", ZERO)
        assert v == ONE
        assert L.steps[0] == ("route", "lhopital")
        gate_idx = [i for i, (op, p) in enumerate(L.steps) if op == "gate"]
        deriv_idx = [i for i, (op, p) in enumerate(L.steps) if p.startswith("p′")]
        assert gate_idx and deriv_idx and gate_idx[0] < deriv_idx[0], \
            "the 0/0 classification must PRECEDE differentiation"
        assert ("gate", "0/0 → l'hôpital") in L.steps

    def test_lhopital_iterates(self):
        # (1-cos x)/x^2 → 1/2 needs two rounds
        f = div(sub(ONE, fun("cos", x)), pow_(x, TWO))
        v, _ = limit_ledger(f, "x", ZERO)
        assert render(v) == "1/2"

    def test_uncertifiable_raises(self):
        with pytest.raises(NoLimit):
            limit_ledger(fun("sin", div(ONE, x)), "x", ZERO)


class TestInfinityAndOneSided:
    def test_rational_equal_degree(self):
        f = div(add(mul(num(3), pow_(x, TWO)), mul(TWO, x)),
                add(pow_(x, TWO), num(-5)))
        v, L = limit_infinity_ledger(f)
        assert render(v) == "3"
        assert L.steps[0] == ("route", "leading_term")

    def test_rational_lower_degree(self):
        v, _ = limit_infinity_ledger(div(x, add(pow_(x, TWO), ONE)))
        assert v == ZERO

    def test_exp_dominates(self):
        v, _ = limit_infinity_ledger(exp(neg(x)))
        assert v == ZERO
        v, _ = limit_infinity_ledger(fun("arctan", x))
        assert render(v) == "π/2"

    def test_one_sided_pole_signs(self):
        f = pow_(add(x, NEG_ONE), NEG_ONE)
        v_r, L = one_sided_limit_ledger(f, "x", ONE, "+")
        v_l, _ = one_sided_limit_ledger(f, "x", ONE, "−")
        assert (v_r, v_l) == (INF, NEG_INF)
        assert L.steps[0] == ("route", "one_sided_pole")

    def test_squeeze_is_sound_not_asserted(self):
        f = mul(pow_(x, TWO), fun("sin", pow_(x, NEG_ONE)))
        v, L = squeeze_ledger(f, "x", ZERO)
        assert v == ZERO
        assert ("rw", "|sin(1/x)|≤1") in L.steps
        # a non-vanishing g must be refused
        with pytest.raises(NoLimit):
            squeeze_ledger(mul(add(x, ONE), fun("sin", x)), "x", ZERO)


class TestTaylor:
    def test_maclaurin_exp_matches_sympy(self):
        T, L = taylor_ledger(exp(x), ZERO, 3)
        expected = sp.series(sp.exp(X), X, 0, 4).removeO()
        assert sym_equal(T, expected)
        # each order is its own eval line
        assert sum(1 for op, p in L.steps if p.startswith("f′") or
                   p.startswith("f″") or p.startswith("f‴")) == 3

    def test_maclaurin_sin_with_unit_remainder(self):
        T, L = taylor_ledger(fun("sin", x), ZERO, 3)
        assert render(T) == "−x^3/6 + x"
        assert L.steps[-1] == ("rw", "|R3|≤|x|^4/4!")

    def test_taylor_about_nonzero_point(self):
        T, _ = taylor_ledger(fun("ln", x), ONE, 3)
        expected = sp.series(sp.log(X), X, 1, 4).removeO()
        assert sym_equal(T, expected)

    def test_exp_remainder_carries_xi(self):
        _, L = taylor_ledger(exp(x), ZERO, 4)
        assert any("e^ξ" in p and "ξ between" in p for _, p in L.steps)


class TestConvergenceTests:
    def test_ratio_factorial(self):
        verdict, rho, L = ratio_test_ledger(div(pow_(TWO, n), fun("fact", n)))
        assert (verdict, rho) == ("converges", ZERO)
        assert ("eval", "a(n+1)/a(n)=2/(n + 1)") in L.steps

    def test_ratio_geometric_diverges(self):
        verdict, _, _ = ratio_test_ledger(pow_(num(3), n))
        assert verdict == "diverges"

    def test_ratio_inconclusive_on_p_series(self):
        verdict, _, _ = ratio_test_ledger(pow_(n, NEG_ONE))
        assert verdict == "inconclusive"

    def test_root_test(self):
        verdict, r, _ = root_test_ledger(mul(pow_(num(3, 4), n), pow_(n, TWO)))
        assert (verdict, render(r)) == ("converges", "3/4")

    def test_p_series(self):
        assert p_series_ledger(Fraction(2))[0] == "converges"
        assert p_series_ledger(Fraction(1))[0] == "diverges"
        assert p_series_ledger(Fraction(1, 2))[0] == "diverges"

    def test_geometric_sum_exact(self):
        s, L = geometric_series_ledger(num(-1, 3), TWO)
        assert render(s) == "3/2"
        assert any(op == "gate" and "<1" in p for op, p in L.steps)

    def test_alternating_harmonic(self):
        verdict, L = alternating_series_ledger(pow_(n, NEG_ONE))
        assert verdict == "converges"
        assert any("decreasing" in p for _, p in L.steps)

    def test_radius(self):
        R, _ = power_series_radius_ledger(div(ONE, fun("fact", n)))
        assert R == INF
        R2, _ = power_series_radius_ledger(pow_(num(3), n))
        assert render(R2) == "1/3"
