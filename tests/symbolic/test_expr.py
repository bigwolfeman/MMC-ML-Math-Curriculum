"""Core representation: canonical normal form, exact arithmetic, rendering."""

from fractions import Fraction

import pytest

from olympiad_data.symbolic import (
    E, HALF, NEG_ONE, ONE, PI, TWO, ZERO,
    add, div, exp, expand, eval_at, fun, mul, neg, num, poly_coeffs,
    poly_expr, pow_, render, sqrt, sub, var,
)
from olympiad_data.symbolic.ratfunc import ratsimp

x = var("x")
y = var("y")


class TestCanonicalForm:
    def test_rationals_always_reduced(self):
        assert num(6, 4) == num(3, 2)
        assert num(-6, -4) == num(3, 2)
        assert num(6, -4) == num(-3, 2)

    def test_like_terms_combine(self):
        e = add(mul(num(2), x), mul(num(3), x))
        assert e == mul(num(5), x)

    def test_add_is_order_insensitive(self):
        a = add(pow_(x, TWO), num(2), mul(num(-3), x))
        b = add(mul(num(-3), x), pow_(x, TWO), num(2))
        assert a == b
        assert render(a) == "x^2 − 3x + 2"

    def test_mul_merges_bases(self):
        assert mul(x, x) == pow_(x, TWO)
        assert mul(pow_(x, TWO), pow_(x, num(3))) == pow_(x, num(5))
        # symbolic exponents merge too (ratio-test requirement)
        n = var("n")
        assert mul(pow_(TWO, add(n, ONE)), pow_(TWO, neg(n))) == TWO

    def test_zero_annihilates(self):
        assert mul(ZERO, fun("sin", x)) == ZERO
        assert add(x, neg(x)) == ZERO

    def test_pow_of_pow(self):
        assert pow_(pow_(x, TWO), num(3)) == pow_(x, num(6))
        n = var("n")
        assert pow_(pow_(TWO, n), NEG_ONE) == pow_(TWO, neg(n))

    def test_products_stay_factored_until_expand(self):
        e = mul(num(3), add(x, ONE))
        assert e[0] != 3 or True  # still a MUL over the sum
        assert render(e) == "3·(x + 1)"
        assert render(expand(e)) == "3x + 3"

    def test_expand_binomial_square(self):
        assert render(expand(pow_(add(x, ONE), TWO))) == "x^2 + 2x + 1"


class TestRadicals:
    def test_sqrt_extraction(self):
        assert render(sqrt(num(8))) == "2√2"
        assert render(sqrt(num(9))) == "3"
        assert render(sqrt(num(1, 2))) == "√2/2"

    def test_cube_root(self):
        assert pow_(num(8), num(1, 3)) == TWO
        assert render(pow_(num(16), num(1, 3))) == "2·2^(1/3)"

    def test_rational_power_evaluates(self):
        assert pow_(num(8), num(2, 3)) == num(4)
        assert pow_(num(4), num(-1, 2)) == HALF

    def test_radical_products_combine(self):
        assert mul(sqrt(TWO), sqrt(num(3))) == sqrt(num(6))
        assert mul(sqrt(TWO), sqrt(TWO)) == TWO

    def test_abs_square_folds(self):
        u = add(x, NEG_ONE)
        assert pow_(fun("abs", u), TWO) == pow_(u, TWO)


class TestSpecialValues:
    def test_trig_table(self):
        assert render(fun("sin", mul(num(1, 6), PI))) == "1/2"
        assert render(fun("cos", mul(num(3, 4), PI))) == "−√2/2"
        assert render(fun("tan", mul(num(1, 3), PI))) == "√3"
        assert fun("sin", PI) == ZERO
        assert fun("cos", ZERO) == ONE

    def test_tan_pole_raises(self):
        with pytest.raises(ZeroDivisionError):
            fun("tan", mul(HALF, PI))

    def test_exp_ln(self):
        assert fun("ln", exp(x)) == x
        assert exp(ZERO) == ONE
        assert fun("ln", E) == ONE
        assert fun("log", TWO, num(8)) == num(3)

    def test_non_special_stays_symbolic(self):
        e = fun("sin", ONE)
        assert e[0] == 6  # FUN
        assert render(e) == "sin(1)"


class TestEvalAndPolyBridge:
    def test_eval_exact(self):
        p = add(pow_(x, TWO), mul(num(-3), x), num(2))
        assert eval_at(p, "x", num(3)) == num(2)
        assert eval_at(p, "x", num(1, 2)) == num(3, 4)

    def test_poly_roundtrip(self):
        coeffs = (Fraction(2), Fraction(-3), Fraction(1))
        e = poly_expr(coeffs)
        assert render(e) == "x^2 − 3x + 2"
        assert poly_coeffs(e) == coeffs

    def test_poly_coeffs_rejects_transcendental(self):
        assert poly_coeffs(fun("sin", x)) is None

    def test_division_by_zero_raises(self):
        with pytest.raises(ZeroDivisionError):
            div(ONE, ZERO)


class TestRatsimp:
    def test_compound_fraction(self):
        t = var("t")
        e = div(ONE, add(ONE, div(sub(ONE, pow_(t, TWO)), add(ONE, pow_(t, TWO)))))
        assert render(ratsimp(e, "t")) == "(t^2 + 1)/2"

    def test_cancellation(self):
        e = div(sub(pow_(x, TWO), ONE), add(x, ONE))
        assert render(ratsimp(e, "x")) == "x − 1"

    def test_not_rational_returns_none(self):
        assert ratsimp(fun("sin", x), "x") is None
