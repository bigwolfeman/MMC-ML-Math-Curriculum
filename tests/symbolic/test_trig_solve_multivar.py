"""Trig rewriting, equation solving, multivariable — verdicts and steps,
with a comprehensive sympy sweep over every special angle."""

from fractions import Fraction

import pytest
import sympy as sp

from olympiad_data.symbolic import (
    E, HALF, NEG_ONE, ONE, PI, TWO, ZERO,
    add, angle_addition_ledger, chain_rule_ledger, critical_points_ledger,
    directional_derivative_ledger, div, double_angle_ledger,
    double_integral_ledger, exact_value_ledger, exp, exp_solve_ledger, fun,
    gradient_ledger, half_angle_ledger, hessian_ledger, lagrange_ledger,
    linear_solve_ledger, mul, neg, num, partial_ledger, polar_integral_ledger,
    poly_solve_ledger, pow_, product_to_sum_ledger, pythagorean_ledger,
    quadratic_solve_ledger, render, sqrt, sub, sum_to_product_ledger,
    trig_solve_ledger, triple_angle_ledger, var, weierstrass_ledger,
)
from ._sympy_bridge import sym_equal, to_sympy

x = var("x")
y = var("y")
X, Y = sp.Symbol("x"), sp.Symbol("y")


class TestExactValues:
    def test_every_special_angle_against_sympy(self):
        """Sweep sin/cos/tan over all multiples of π/6 and π/4 in [0, 2π)."""
        checked = 0
        for q in (1, 2, 3, 4, 6):
            for p in range(0, 2 * q):
                angle = sp.pi * sp.Rational(p, q)
                for fname, sfun in (("sin", sp.sin), ("cos", sp.cos), ("tan", sp.tan)):
                    expected = sfun(angle)
                    if expected in (sp.zoo, sp.nan):  # tan poles
                        with pytest.raises(ZeroDivisionError):
                            exact_value_ledger(fname, p, q)
                        continue
                    v, L = exact_value_ledger(fname, p, q)
                    assert sym_equal(v, expected), f"{fname}({p}π/{q})"
                    assert L.steps[0] == ("route", "special_angle")
                    checked += 1
        assert checked > 70

    def test_reference_angle_shown_off_axis(self):
        _, L = exact_value_ledger("sin", 5, 6)
        assert any("α=π/6" in p for _, p in L.steps)
        assert any(p.startswith("QⅡ") for _, p in L.steps)


class TestIdentities:
    def test_angle_addition_sin_5pi12(self):
        v, L = angle_addition_ledger("sin", (1, 4), (1, 6), "+")
        assert render(v) == "√2/4 + √6/4"
        assert sym_equal(v, sp.sin(sp.pi * 5 / 12))
        assert ("rw", "sin(a+b)=sin a·cos b+cos a·sin b") in L.steps

    def test_angle_subtraction_cos(self):
        v, _ = angle_addition_ledger("cos", (1, 3), (1, 4), "−")
        assert sym_equal(v, sp.cos(sp.pi / 12))

    def test_tangent_addition(self):
        v, _ = angle_addition_ledger("tan", (1, 4), (1, 6), "+")
        assert sym_equal(v, sp.tan(sp.pi * 5 / 12))

    def test_double_angle_forms(self):
        for form, expected in (("cos2", 2 * sp.cos(X) ** 2 - 1),
                               ("sin2", 1 - 2 * sp.sin(X) ** 2),
                               ("both", sp.cos(X) ** 2 - sp.sin(X) ** 2)):
            v, _ = double_angle_ledger("cos", x, cos_form=form)
            assert sym_equal(v, expected)

    def test_half_angle_sign_from_quadrant(self):
        v_pos, _ = half_angle_ledger("sin", HALF, 1)
        v_neg, _ = half_angle_ledger("sin", HALF, 3)
        assert render(v_pos) == "1/2"
        assert render(v_neg) == "−1/2"

    def test_triple_angle(self):
        v, _ = triple_angle_ledger("sin", x)
        assert sym_equal(v, sp.expand_trig(sp.sin(3 * X)))

    def test_product_to_sum_and_back(self):
        a, b = mul(num(3), x), x
        v, _ = product_to_sum_ledger("sin", "cos", a, b)
        assert sym_equal(v, sp.sin(3 * X) * sp.cos(X))
        v2, _ = sum_to_product_ledger("cos", "−", a, b)
        assert sym_equal(v2, sp.cos(3 * X) - sp.cos(X))

    def test_pythagorean_quadrant_sign(self):
        v, L = pythagorean_ledger("sin", num(3, 5), 2)
        assert render(v) == "−4/5"
        assert any(op == "gate" for op, _ in L.steps)

    def test_weierstrass_rationalises(self):
        v, L = weierstrass_ledger(div(ONE, add(ONE, fun("cos", x))))
        assert render(v) == "(t^2 + 1)/2"
        assert L.steps[0] == ("route", "weierstrass")


class TestSolve:
    def test_linear_with_check(self):
        v, L = linear_solve_ledger(num(4), num(-18 + 14), num(14), "x")
        assert L.steps[-1][0] == "check"

    def test_quadratic_radical_roots(self):
        roots, L = quadratic_solve_ledger(Fraction(1), Fraction(-2), Fraction(-1))
        assert [render(r) for r in roots] == ["1 − √2", "1 + √2"]
        assert any(p.startswith("D=b²−4ac") for _, p in L.steps)
        assert L.steps[-1][0] == "check"  # Vieta self-check emitted the ✓

    def test_quadratic_no_real_roots(self):
        roots, L = quadratic_solve_ledger(Fraction(1), Fraction(0), Fraction(1))
        assert roots == ()
        assert any("D=−4<0" in p for _, p in L.steps)

    def test_cubic_rational_roots(self):
        roots, _ = poly_solve_ledger([Fraction(-6), Fraction(11), Fraction(-6), Fraction(1)])
        assert [render(r) for r in roots] == ["1", "2", "3"]

    def test_exp_solve(self):
        v, L = exp_solve_ledger(TWO, E, num(3), num(10))
        assert sym_equal(v, sp.log(5) / 3)
        assert any(op == "gate" and ">0" in p for op, p in L.steps)

    def test_trig_principal_branch(self):
        principal, general, L = trig_solve_ledger("sin", 1, 3)
        assert render(principal) == "π/3"
        assert "2kπ" in general
        # arcsin principal branch: sin x = sin(2π/3) must give π/3, not 2π/3
        p2, _, _ = trig_solve_ledger("sin", 2, 3)
        assert render(p2) == "π/3"


class TestMultivar:
    def test_partial_and_gradient(self):
        f = add(mul(pow_(x, TWO), y), pow_(y, num(3)))
        v, L = partial_ledger(f, "x")
        assert render(v) == "2x·y"
        assert any("y=const" in p for _, p in L.steps)
        grad, _ = gradient_ledger(f)
        assert sym_equal(grad[1], sp.diff(X ** 2 * Y + Y ** 3, Y))

    def test_hessian(self):
        f = add(mul(pow_(x, TWO), y), pow_(y, num(3)))
        H, _ = hessian_ledger(f)
        assert render(H[0][1]) == "2x"
        assert H[0][1] == H[1][0]

    def test_critical_point_with_test(self):
        f = add(pow_(x, TWO), pow_(y, TWO), mul(num(-2), x), mul(num(4), y))
        pts, L = critical_points_ledger(f)
        assert pts[0]["kind"] == "min"
        assert (render(pts[0]["point"][0]), render(pts[0]["point"][1])) == ("1", "−2")
        assert any(p.startswith("D=f_xx·f_yy−f_xy²") for _, p in L.steps)

    def test_saddle(self):
        f = sub(pow_(x, TWO), pow_(y, TWO))
        pts, _ = critical_points_ledger(f)
        assert pts[0]["kind"] == "saddle"

    def test_directional_derivative(self):
        f = add(pow_(x, TWO), mul(x, y))
        v, L = directional_derivative_ledger(f, (ONE, TWO), (Fraction(3), Fraction(4)))
        expected = sp.Rational(4, 5) * 4 + sp.Rational(3, 5) * 1
        # ∇f(1,2) = (2x+y, x) = (4, 1); u = (3/5, 4/5) → 12/5 + 4/5
        assert sym_equal(v, sp.Rational(16, 5))
        assert any(p.startswith("u=") for _, p in L.steps)

    def test_mv_chain_rule(self):
        t = var("t")
        v, _ = chain_rule_ledger(mul(x, y), pow_(t, TWO), fun("sin", t))
        T = sp.Symbol("t")
        assert sym_equal(v, sp.diff(T ** 2 * sp.sin(T), T))

    def test_double_integral_vs_sympy(self):
        v, L = double_integral_ledger(mul(x, y), ("y", ZERO, ONE), ("x", ZERO, TWO))
        assert render(v) == "1"
        assert L.steps[-1][0] == "check"

    def test_lagrange(self):
        res, L = lagrange_ledger(add(pow_(x, TWO), pow_(y, TWO)), add(x, y, num(-2)))
        assert render(res["value"]) == "2"
        assert L.steps[-1][0] == "check"

    def test_polar_jacobian_shown(self):
        v, L = polar_integral_ledger(pow_(var("r"), TWO), (ZERO, TWO), (2, 1))
        assert render(v) == "8π"
        assert ("rw", "x=r·cos θ, y=r·sin θ, dA=r dr dθ") in L.steps
