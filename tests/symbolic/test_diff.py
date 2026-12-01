"""Differentiation: the DERIVATION is the deliverable — these tests assert on
ledger content, not just final values.  Sympy is the independent offline
oracle for the values."""

import random

import sympy as sp

from olympiad_data.symbolic import (
    E, NEG_ONE, ONE, PI, TWO, ZERO,
    add, derivative, derivative_ledger, div, exp, fun,
    implicit_diff_ledger, inverse_derivative_ledger, log_diff_ledger, mul,
    neg, nth_derivative_ledger, num, pow_, render, sub, var,
)
from ._sympy_bridge import sym_equal, to_sympy

x = var("x")
X = sp.Symbol("x")


class TestChainRuleLedger:
    def test_sin_x_squared_full_derivation(self):
        r, L = derivative_ledger(fun("sin", pow_(x, TWO)))
        assert render(r) == "2x·cos(x^2)"
        assert L.steps == [
            ("route", "chain_rule"),
            ("rw", "d/dx sin(u)=cos(u)·u′, u=x^2"),
            ("eval", "u′=2x"),
            ("eval", "d/dx sin(x^2)=2x·cos(x^2)"),
        ]

    def test_exp_chain(self):
        r, L = derivative_ledger(exp(mul(num(3), x)))
        assert render(r) == "3e^(3x)"
        ops = [op for op, _ in L.steps]
        assert ops[0] == "route"
        assert ("rw", "d/dx e^u=e^u·u′, u=3x") in L.steps

    def test_nested_chain_two_levels(self):
        # d/dx sin(e^(2x)) = 2·e^(2x)·cos(e^(2x))
        f = fun("sin", exp(mul(TWO, x)))
        r, L = derivative_ledger(f)
        assert sym_equal(r, sp.diff(to_sympy(f), X))
        # the inner chain must be its own visible step, not folded in
        assert any("e^u" in payload for _, payload in L.steps)


class TestProductQuotient:
    def test_product_rule_steps(self):
        r, L = derivative_ledger(mul(x, exp(x)))
        assert render(r) == "x·e^x + e^x"
        assert ("rw", "(fg)′=f′g+fg′") in L.steps
        assert L.steps[0] == ("route", "product_rule")

    def test_quotient_rule_steps(self):
        f = div(x, add(x, ONE))
        r, L = derivative_ledger(f)
        assert render(r) == "1/(x + 1)^2"
        assert L.steps[0] == ("route", "quotient_rule")
        assert ("rw", "(f/g)′=(f′g−fg′)/g^2") in L.steps

    def test_log_diff_route_for_x_to_x(self):
        f = pow_(x, x)
        r, L = derivative_ledger(f)
        assert L.steps[0] == ("route", "log_diff")
        assert sym_equal(r, sp.diff(X ** X, X))

    def test_explicit_log_diff(self):
        f = mul(pow_(x, TWO), fun("sin", x))
        r, L = log_diff_ledger(f)
        assert L.steps[0] == ("route", "log_diff")
        assert sym_equal(r, sp.diff(to_sympy(f), X))


class TestNamedDerivations:
    def test_implicit_circle(self):
        F = add(pow_(x, TWO), pow_(var("y"), TWO), num(-25))
        r, L = implicit_diff_ledger(F)
        assert render(r) == "−x/y"
        assert ("rw", "dy/dx=−(∂F/∂x)/(∂F/∂y)") in L.steps
        assert any(op == "gate" for op, _ in L.steps)

    def test_inverse_function(self):
        f = add(pow_(x, num(3)), x)
        r, L = inverse_derivative_ledger(f, ONE)
        assert render(r) == "1/4"
        assert ("eval", "f(1)=2") in L.steps
        assert any("≠0" in payload for op, payload in L.steps if op == "gate")

    def test_higher_order(self):
        r, L = nth_derivative_ledger(pow_(x, num(4)), 3)
        assert render(r) == "24x"
        assert len([1 for op, _ in L.steps if op == "eval"]) == 3


class TestSympyOracle:
    """Differential test: 120 random expressions, derivative() vs sympy."""

    def _random_expr(self, rng, depth=2):
        if depth == 0:
            return rng.choice([x, num(rng.randint(1, 5)), num(rng.randint(-4, -1))])
        kind = rng.randrange(6)
        if kind == 0:
            return add(self._random_expr(rng, depth - 1), self._random_expr(rng, depth - 1))
        if kind == 1:
            return mul(num(rng.randint(1, 4)), self._random_expr(rng, depth - 1))
        if kind == 2:
            return mul(self._random_expr(rng, depth - 1), self._random_expr(rng, depth - 1))
        if kind == 3:
            return pow_(x, num(rng.randint(1, 4)))
        if kind == 4:
            return fun(rng.choice(["sin", "cos", "tan", "arctan", "sinh", "cosh", "tanh"]),
                       self._random_expr(rng, depth - 1))
        return exp(mul(num(rng.randint(1, 3)), x))

    def test_derivative_matches_sympy(self):
        rng = random.Random(20260729)
        checked = 0
        for _ in range(120):
            f = self._random_expr(rng)
            r = derivative(f)
            assert sym_equal(r, sp.diff(to_sympy(f), X)), f"mismatch for {render(f)}"
            checked += 1
        assert checked == 120

    def test_ln_and_abs_and_log(self):
        for f, expected in [
            (fun("ln", add(pow_(x, TWO), ONE)), sp.diff(sp.log(X ** 2 + 1), X)),
            (fun("log", TWO, x), sp.diff(sp.log(X, 2), X)),
            (fun("arcsin", x), sp.diff(sp.asin(X), X)),
            (fun("arccos", x), sp.diff(sp.acos(X), X)),
            (fun("sec", x), sp.diff(sp.sec(X), X)),
            (fun("csc", x), sp.diff(sp.csc(X), X)),
            (fun("cot", x), sp.diff(sp.cot(X), X)),
        ]:
            assert sym_equal(derivative(f), expected), render(f)
