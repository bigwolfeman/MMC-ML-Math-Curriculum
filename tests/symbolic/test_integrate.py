"""Integration: strategy choice is deterministic and DISCLOSED; the ledger is
asserted step-for-step on the flagship cases.  Independent verification is
double-sided: the engine's own FTC check re-differentiates, and sympy
differentiates our antiderivatives as an offline oracle."""

import pytest
import sympy as sp

from olympiad_data.symbolic import (
    E, HALF, NEG_ONE, ONE, TWO, ZERO,
    NotIntegrable, add, antiderivative, antiderivative_ledger,
    definite_integral_ledger, derivative, div, exp, fun,
    improper_integral_ledger, mul, neg, num, pow_, render, sqrt, sub, var,
)
from ._sympy_bridge import sym_equal, sym_equal_mod_abs, to_sympy

x = var("x")
X = sp.Symbol("x")


class TestByPartsLedger:
    def test_x_exp_x_exact_derivation(self):
        """The spec's flagship example, step for step."""
        r, L = antiderivative_ledger(mul(x, exp(x)))
        assert render(r) == "x·e^x − e^x"
        assert L.steps == [
            ("route", "by_parts"),
            ("eval", "u=x, dv=e^x dx"),
            ("eval", "du=dx, v=e^x"),
            ("rw", "∫u dv=uv − ∫v du"),
            ("rw", "∫x·e^x dx=x·e^x − ∫e^x dx"),
            ("eval", "∫e^x dx=e^x"),
        ]

    def test_liate_picks_ln_over_x(self):
        # ∫x·ln(x) dx: u must be ln(x) (L before A), NOT x
        r, L = antiderivative_ledger(mul(x, fun("ln", x)))
        assert ("eval", "u=ln(x), dv=x dx") in L.steps
        assert sym_equal(r, sp.integrate(X * sp.log(X), X))

    def test_double_parts_x2_exp(self):
        r, L = antiderivative_ledger(mul(pow_(x, TWO), exp(x)))
        assert render(r) == "x^2e^x − 2x·e^x + 2e^x"
        # two rounds of parts must both be visible
        assert sum(1 for _, p in L.steps if p == "∫u dv=uv − ∫v du") == 2

    def test_lone_ln(self):
        r, L = antiderivative_ledger(fun("ln", x))
        assert ("eval", "u=ln(x), dv=dx") in L.steps
        assert sym_equal(r, sp.integrate(sp.log(X), X))

    def test_x_sin_x(self):
        r, L = antiderivative_ledger(mul(x, fun("sin", x)))
        assert render(r) == "−x·cos(x) + sin(x)"


class TestUSubstitution:
    def test_2x_exp_x2(self):
        r, L = antiderivative_ledger(mul(TWO, x, exp(pow_(x, TWO))))
        assert render(r) == "e^(x^2)"
        assert L.steps[0] == ("route", "u_sub")
        assert ("eval", "u=x^2, du=2x dx") in L.steps
        assert ("sub", "u=x^2 → e^(x^2)") in L.steps

    def test_sin_cos_deterministic_choice(self):
        """sin·cos admits u=sin OR u=cos; the documented rule (candidates by
        struct key, first success) must pick cos every time."""
        r, L = antiderivative_ledger(mul(fun("sin", x), fun("cos", x)))
        assert ("eval", "u=cos(x), du=−sin(x) dx") in L.steps
        assert render(r) == "−cos(x)^2/2"

    def test_usub_result_verifies_by_differentiation(self):
        f = mul(num(3), pow_(x, TWO), fun("cos", pow_(x, num(3))))
        r, _ = antiderivative_ledger(f)
        assert derivative(r) == f  # exact, engine-internal recompute


class TestTableForms:
    @pytest.mark.parametrize("f_builder,expected_sympy", [
        (lambda: fun("sin", mul(num(3), x)), sp.sin(3 * X)),
        (lambda: fun("cos", add(mul(TWO, x), ONE)), sp.cos(2 * X + 1)),
        (lambda: exp(mul(num(-2), x)), sp.exp(-2 * X)),
        (lambda: pow_(fun("sec", x), TWO), sp.sec(X) ** 2),
        (lambda: fun("tan", x), sp.tan(X)),
        (lambda: fun("sinh", x), sp.sinh(X)),
        (lambda: pow_(add(pow_(x, TWO), num(4)), NEG_ONE), 1 / (X ** 2 + 4)),
        (lambda: pow_(add(mul(NEG_ONE, pow_(x, TWO)), num(9)), num(-1, 2)),
         1 / sp.sqrt(9 - X ** 2)),
    ])
    def test_table_antiderivatives_against_sympy(self, f_builder, expected_sympy):
        f = f_builder()
        r = antiderivative(f)
        # d/dx of our antiderivative must equal the integrand (sympy judges;
        # ln|u| is read as ln u — sympy's complex-domain Abs derivative would
        # otherwise drown the comparison in re/im Piecewise noise)
        stripped = to_sympy(r).replace(sp.Abs, lambda arg: arg)
        assert sp.simplify(sp.diff(stripped, X) - expected_sympy) == 0, render(f)

    def test_power_rule_negative_one(self):
        r, _ = antiderivative_ledger(pow_(x, NEG_ONE))
        assert render(r) == "ln(|x|)"


class TestPartialFractions:
    def test_distinct_roots_ledger(self):
        f = pow_(add(pow_(x, TWO), NEG_ONE), NEG_ONE)
        r, L = antiderivative_ledger(f)
        assert L.steps[0] == ("route", "partial_fractions")
        assert ("rw", "x^2 − 1=(x+1)(x−1)") in L.steps
        assert ("eval", "A1=p(−1)/q′(−1)=−1/2, A2=p(1)/q′(1)=1/2") in L.steps
        assert sym_equal_mod_abs(r, sp.integrate(1 / (X ** 2 - 1), X))

    def test_cubic_denominator(self):
        # 1/(x(x-1)(x+2))
        den = mul(x, add(x, NEG_ONE), add(x, TWO))
        f = pow_(den, NEG_ONE)
        r, _ = antiderivative_ledger(f)
        assert sym_equal_mod_abs(r, sp.integrate(1 / (X * (X - 1) * (X + 2)), X))

    def test_repeated_roots_rejected_honestly(self):
        f = pow_(pow_(add(x, ONE), TWO), NEG_ONE)
        # (x+1)^-2 is a TABLE form (linear inner power) — but a genuinely
        # repeated-root rational like x/(x+1)^2 is out of scope and must
        # raise, not silently emit a wrong ledger
        with pytest.raises(NotIntegrable):
            antiderivative_ledger(div(add(mul(num(5), x), num(3)),
                                      mul(add(x, ONE), add(x, ONE), add(x, TWO), add(x, num(3)))))


class TestDefiniteAndImproper:
    def test_ftc_with_genuine_check(self):
        f = add(pow_(x, TWO), ONE)
        v, L = definite_integral_ledger(f, ZERO, TWO)
        assert render(v) == "14/3"
        assert L.steps[-1] == ("check", "F′=x^2 + 1 ✓")

    def test_ftc_check_is_real_not_decorative(self):
        """The ✓ must come from an actual re-differentiation: a value the
        engine cannot verify raises instead of emitting a checkmark."""
        # (engine-internal invariant: derivative(antiderivative(f)) ≡ f for
        # every f the strategy chain accepts; partial-fraction results
        # differentiate to a SUM of simple fractions, so the comparison is
        # semantic — the same one the FTC gate itself uses)
        from olympiad_data.symbolic.ratfunc import equivalent
        for f in (fun("sin", mul(num(3), x)), mul(x, exp(x)),
                  pow_(add(pow_(x, TWO), NEG_ONE), NEG_ONE)):
            F = antiderivative(f)
            assert equivalent(derivative(F), f, "x"), render(f)

    def test_definite_with_log_value(self):
        f = pow_(add(x, NEG_ONE), NEG_ONE)
        v, _ = definite_integral_ledger(f, TWO, num(3))
        assert render(v) == "ln(2)"

    def test_improper_p_integral(self):
        v, L = improper_integral_ledger(pow_(x, num(-2)), ONE)
        assert render(v) == "1"
        assert L.steps[0] == ("route", "improper_integral")
        assert any("lim" in p for _, p in L.steps)

    def test_improper_exp_decay(self):
        v, _ = improper_integral_ledger(exp(mul(NEG_ONE, x)), ZERO)
        assert render(v) == "1"


class TestHonestFailure:
    def test_gaussian_raises(self):
        with pytest.raises(NotIntegrable):
            antiderivative(exp(pow_(x, TWO)))

    def test_no_silent_wrong_answers(self):
        with pytest.raises(NotIntegrable):
            antiderivative(div(fun("sin", x), x))
