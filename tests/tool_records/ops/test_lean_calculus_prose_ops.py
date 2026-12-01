"""W-READ: the Lean ops of `ops/lean_calculus.py` that read the prose reference `eN` (36.1, 36.7, 36.9).

The pins of their op lines are in `fixtures/lean_logic_calculus_pins.json` (W-C36's band pins, rewritten by
`ignored/spec03/w-c36/tools/mkpins.py`; `test_lean_logic_calculus_ops.py` checks them). This file pins what the ops
compute and what they refuse:

- each op's value equals an oracle that takes another route, over 1,000 seeded instances from the generator's
  ranges (Horner over the generator's own coefficients with `Fraction`; the power rule by hand for the integral), and
  the op refuses the oracle's value plus one (`value_disagrees`);
- each op refuses a reference that is not the head it needs, or a name the question's formula does not use, before
  it writes a statement (`op_arg_type`);
- the antiderivative chain's F differentiates back to the integrand (sympy), and the chain names one lemma per term.
"""
from __future__ import annotations

import random
from fractions import Fraction

import pytest
import sympy

from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_calculus as LC
from olympiad_data.tool_records.ops import transcribe as T
from olympiad_data.utils import exact_polynomial as xp

N = 1000
X = sympy.Symbol("x")


def _poly(rng: random.Random, degree: int) -> tuple:
    """`generators.calculus_foundations._rand_poly`: low-to-high, lower coefficients in [-9, 9], lead ±[1, 9]."""
    lead = rng.randint(1, 9) * (1 if rng.random() < 0.7 else -1)
    return xp.poly([str(rng.randint(-9, 9)) for _ in range(degree)] + [str(lead)])


def _horner(coeffs: tuple, v: Fraction) -> Fraction:
    out = Fraction(0)
    for c in reversed(coeffs):
        out = out * v + Fraction(c)
    return out


def _build(op: str, question: str, refs: list, guess) -> LL.LeanBuilt:
    atoms = T.transcribe(question)
    return LL.LEAN_OPS[op].build([atoms.ref(r) for r in refs], [LL.Lit(str(guess))])


def _refuses(op: str, question: str, refs: list, guess, code: str) -> None:
    with pytest.raises(LL.LeanOpError) as exc:
        _build(op, question, refs, guess)
    assert exc.value.code == code, exc.value


def test_the_difference_quotient_agrees_with_horner_and_refuses_another_value():
    rng = random.Random("difference_quotient")
    for _ in range(N):
        p, x0, h = _poly(rng, 2), Fraction(rng.randint(-4, 4)), Fraction(rng.choice([-2, -1, 1, 2]))
        q = f"Compute the difference quotient (p(x0+h)−p(x0))/h. Data: p(x)={xp.fmt_polynomial(p)}, x0={x0}, h={h}."
        want = (_horner(p, x0 + h) - _horner(p, x0)) / h
        built = _build("difference_quotient", q, ["e1", "e2", "e3"], want)
        assert built.statement.holes == (str(want),), (q, built.statement.holes)
        _refuses("difference_quotient", q, ["e1", "e2", "e3"], want + 1, "value_disagrees")


def test_the_maximum_agrees_with_a_brute_force_and_refuses_another_value():
    rng = random.Random("max_over_candidates")
    for _ in range(N):
        p = _poly(rng, 2)
        cands = sorted({rng.randint(-4, 4) for _ in range(rng.randint(3, 4))})
        while len(cands) < 3:
            cands = sorted({rng.randint(-4, 4) for _ in range(4)})
        q = (f"Maximize p over the candidate points. Data: p(x)={xp.fmt_polynomial(p)}, "
             f"candidates=[{','.join(map(str, cands))}].")
        want = max(_horner(p, Fraction(c)) for c in cands)
        built = _build("max_over_candidates", q, ["e1", "d1"], want)
        member = next(c for c in cands if _horner(p, Fraction(c)) == want)  # the first candidate that attains it
        assert built.proof[0].startswith(f"refine ⟨⟨{member}, "), (q, built.proof[0])
        assert built.proof[-1] == "rcases h2 with " + " | ".join(["rfl"] * len(cands)) + " <;> norm_num"
        _refuses("max_over_candidates", q, ["e1", "d1"], want + 1, "value_disagrees")


def test_the_integral_agrees_with_the_power_rule_by_hand_and_refuses_another_value():
    rng = random.Random("definite_integral_ftc")
    for _ in range(N):
        p = _poly(rng, rng.choice([1, 2]))
        a = Fraction(rng.randint(-3, 2))
        b = a + Fraction(rng.randint(1, 4))
        q = f"Compute the definite integral via FTC. Data: ∫_{{{a}}}^{{{b}}} ({xp.fmt_polynomial(p)}) dx."
        anti = [Fraction(0)] + [Fraction(c) / (k + 1) for k, c in enumerate(p)]  # F = Σ c_k x^(k+1) / (k + 1)
        want = _horner(tuple(anti), b) - _horner(tuple(anti), a)
        built = _build("definite_integral_ftc", q, ["e1"], want)
        assert built.statement.holes == (str(want),), (q, built.statement.holes)
        _refuses("definite_integral_ftc", q, ["e1"], want + 1, "value_disagrees")


@pytest.mark.parametrize("coeffs", [(-7, 2), (2, 8), (7, -9, -8), (-5, -3, 1), (3, 1), (4, 0, -1), (0, 5), (1, -2),
                                    (0, 0, 3)])
def test_the_antiderivative_chain_differentiates_back_to_the_integrand(coeffs):
    poly = sympy.Poly(sum(c * X ** k for k, c in enumerate(coeffs)), X)
    f_text, chain = LC._antiderivative_chain("x", poly)
    F = sympy.sympify(f_text.replace("^", "**"), locals={"x": X})
    assert sympy.expand(sympy.diff(F, X) - poly.as_expr()) == 0, (f_text, poly)
    terms = [k for k, c in enumerate(coeffs) if c]
    assert chain.count("hasDerivAt_pow") + chain.count("hasDerivAt_id'") == len(terms), chain
    assert "1 *" not in f_text and "+ -" not in f_text and "- -" not in f_text, f_text


@pytest.mark.parametrize("op,question,refs,code", [
    # the heads in the wrong roles: a value where the function is needed, the function where x0 is
    ("difference_quotient", "Compute the difference quotient. Data: p(x)=2x - 1, x0=3, h=2.", ["e2", "e1", "e3"],
     "op_arg_type"),
    # x0 and h swapped: the names the question's formula uses decide the roles, never the positions
    ("difference_quotient", "Compute the difference quotient. Data: p(x)=2x - 1, h=2, x0=3.", ["e1", "e2", "e3"],
     "op_arg_type"),
    ("difference_quotient", "Compute the difference quotient. Data: p(x)=2x - 1, x0=3, h=0.", ["e1", "e2", "e3"],
     "op_arg_type"),
    ("max_over_candidates", "Maximize p over the candidate points. Data: x0=2, candidates=[1,2,3].", ["e1", "d1"],
     "op_arg_type"),
    ("max_over_candidates", "Maximize p over the candidate points. Data: p(x)=x^2, candidates=[1/2,2,3].",
     ["e1", "d1"], "op_arg_type"),
    ("definite_integral_ftc", "Compute the definite integral via FTC. Data: p(x)=2x - 1.", ["e1"], "op_arg_type"),
])
def test_refusals_are_named(op, question, refs, code):
    _refuses(op, question, refs, 1, code)


def test_the_ops_take_prose_references():
    assert "e" in LL.LEAN_PARAM_KINDS
    assert {n: LL.LEAN_OPS[n].params for n in ("difference_quotient", "max_over_candidates", "definite_integral_ftc")} == {
        "difference_quotient": ("e", "e", "e"), "max_over_candidates": ("e", "d"), "definite_integral_ftc": ("e",)}


def test_a_digit_after_two_dots_is_an_interval_bound_and_after_one_dot_a_projection():
    """`lane_spec.lean_numbers` grounds the numbers of a statement (L31). Before W-READ the `4` of
    `(0 : ℝ)..4` was skipped as if it were the projection `x.4`, so every 36.9 record was `ungrounded`."""
    from olympiad_data.tool_records import lane_spec as LS
    assert LS.lean_numbers("(∫ x in (0 : ℝ)..4, (3 * x)) = 24") == ["0", "4", "3", "24"]
    assert LS.lean_numbers("(∫ x in (-2 : ℝ)..1..5, x)") == ["2", "1", "5"]
    assert LS.lean_numbers("p.1 + q.2 = h1 + x₁") == []
    assert LS.lean_numbers("(2.5 : ℝ) + 3.25") == ["2.5", "3.25"]
