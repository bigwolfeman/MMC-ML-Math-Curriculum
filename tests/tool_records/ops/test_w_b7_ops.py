"""W-B7 (Spec 03, 2026-10-08): the band-7 Python ops (`ops/algebra.py` band-7 section, `ops/equations.py` recurrences)
and the band-12 Lean ops (`ops/lean_algebra.py`), with the op lanes of
`band-07-algebra-strategy/strategy-bridge.md`, `band-12-algebra-strategy/strategy-advanced.md` and
`band-12-algebra-strategy/olympiad-expansion.md`.

`fixtures/w_b7_pins.json` pins one real draw (seeds 1-400) per op line and per verdict outcome of every lane block:
the question, the DSL answer, the body and, for Lean, the theorems checked beside `t`
(`ignored/spec03/w-b7/tools/make_pins.py`; kernel: the W-B7 AFTER admission on the 3070). Parity and the reference
oracles of the Python ops run in `test_parity.py` (`OPS_PARITY_N=1000` for the gate).

The other tests each pin one refusal: a Lean op computes the value (or the verdict) from the question and refuses a
guess that disagrees, and it checks the shape of the question before it writes a statement about it.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as L
from olympiad_data.tool_records.ops import lean_algebra as LA

PINS = json.loads((Path(__file__).parent / "fixtures" / "w_b7_pins.json").read_text())
FILES = ("band-07-algebra-strategy/strategy-bridge.md", "band-12-algebra-strategy/strategy-advanced.md",
         "band-12-algebra-strategy/olympiad-expansion.md")
B12_OPS = {"real_root_set", "integer_root_set", "root_set_by_square", "root_set_by_shift", "root_multiplicities",
           "vieta_shifted_product", "symmetric_from_sum_product", "rationalize_conjugate", "reciprocal_power",
           "reciprocal_power_ne", "coefficient_sum", "remainder_by_linear", "quadratic_root_type",
           "conjugate_linear_coefficient", "conjugate_constant_coefficient", "conjugate_value_at",
           "arithmetic_recurrence_add", "arithmetic_recurrence_sub", "parameter_from_root", "least_moves"}


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / f for f in FILES])


def _lane(fam, pin):
    return fam.blocks[(pin["stage"], pin["lane"])][pin["tool"]]


def _emit(fam, pin, guess=None, question=None):
    lane = _lane(fam, pin)
    assert lane.is_op_lane, f"{pin['stage']} {pin['lane']} is no longer an op lane"
    return lane, E.emit(lane, question or pin["question"], guess or pin["guess"],
                        LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))


@pytest.mark.parametrize("pin", PINS, ids=[f"{p['stage']}-{p['lane'][:24]}-s{p['seed']}" for p in PINS])
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert em.filled.outcome == pin["outcome"]
    assert em.body == pin["body"]
    if pin["tool"] == "lean":
        extra, names = E.check_theorems(lane, em)
        assert (extra, list(names)) == (pin["checks"], pin["names"])


def test_the_pins_cover_every_op_line_and_every_lean_op(fam):
    have = {(p["stage"], p["op_line"]) for p in PINS}
    lines = {(st, ln.text) for (st, _), tools in fam.blocks.items() for b in tools.values() for ln in b.op_lines}
    assert lines == have
    used = {re.match(r"\s*(\w+)\(", p["op_line"].rsplit("=>", 1)[-1]).group(1) for p in PINS if p["tool"] == "lean"}
    assert used == B12_OPS
    assert {n for n in L.LEAN_OPS if L.LEAN_OPS[n].build.__module__ == LA.__name__} == B12_OPS


def _bump(guess: str) -> str:
    """A wrong guess of the same type: the first integer of the guess plus one."""
    m = re.search(r"\d+", guess)
    return guess[:m.start()] + str(int(m.group()) + 1) + guess[m.end():]


VALUE_PINS = [p for p in PINS if p["tool"] == "lean" and p["outcome"] != "two_real" and p["outcome"] not in ("repeated", "no_real")]


@pytest.mark.parametrize("pin", VALUE_PINS, ids=[f"{p['stage']}-s{p['seed']}" for p in VALUE_PINS])
def test_every_lean_value_op_refuses_a_guess_the_question_does_not_give(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_bump(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value


VERDICT_PINS = [p for p in PINS if p["outcome"] in ("two_real", "repeated", "no_real")]


def test_the_verdict_pins_cover_every_outcome():
    assert {p["outcome"] for p in VERDICT_PINS} == {"two_real", "repeated", "no_real"}


@pytest.mark.parametrize("pin", VERDICT_PINS, ids=[p["outcome"] for p in VERDICT_PINS])
def test_the_root_type_op_refuses_a_verdict_the_discriminant_does_not_give(fam, pin):
    for other in {"two_real", "repeated", "no_real"} - {pin["outcome"]}:
        with pytest.raises(E.EmitError) as exc:
            _emit(fam, pin, guess=other)
        assert exc.value.code == "verdict_disagrees", exc.value


def _pin(stage, op_prefix):
    return next(p for p in PINS if p["stage"] == stage and op_prefix in p["op_line"])


@pytest.mark.parametrize("stage,op,question,guess", [
    # an irrational pair of real roots: no factor over ℚ (the statement would need √)
    ("12.1", "real_root_set", "Solve $x^2-6x+7=0$ by factoring.", None),
    # a rational root beside an irrational pair: the set {1} would drop ±√2
    ("12.1", "real_root_set", "Solve $x^3-x^2-2x+2=0$ by factoring.", "{1}"),
    # a shift that does not centre the roots (the roots −7, −1 centre on x + 4)
    ("12.2", "root_set_by_shift(m1", "Use $u=x+3$ to solve $x^2+8x+7=0$.", "{−7,−1}"),
    # two different shifts: (α − 1)(β − 2) is not symmetric, no one point of the factorisation gives it
    ("12.3", "vieta_shifted_product", "Let $α,β$ be the roots of $x^2+12x+35=0$. Find $(α-1)(β-2)$.", None),
    # complex x, y: no real witness for u, the statement over ℝ would be vacuous (x³ + y³ = 8 − 30)
    ("12.4", "symmetric_from_sum_product", "If $x+y=2$, $xy=5$, find $x^3+y^3$.", "−22"),
    # a perfect square under a root
    ("12.6", "rationalize_conjugate", "Rationalize the denominator of $\\frac{3}{\\sqrt{9}+\\sqrt{5}}$.", None),
    # |s| < 2: no real x has x + 1/x = 1 (x² + 1/x² = 1 − 2)
    ("12.8", "reciprocal_power_ne", "If $x+1/x=1$ and $x\\ne0$, find $x^2+1/x^2$.", "−1"),
    # a target outside the parity class
    ("12.15", "least_moves(n1, n2, n3)", "Using steps of $\\pm2$, how few moves take $6$ to $9$?", None),
    # a non-monic divisor
    ("12.10", "remainder_by_linear(m1, m2)", "What is the remainder of $3x²-4x-8$ divided by $2x-1$?", None),
])
def test_an_op_checks_the_question_before_it_writes_a_statement(fam, stage, op, question, guess):
    pin = _pin(stage, op)
    lane = _lane(fam, pin)
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, question, guess or pin["guess"], LS.DrawKey(stage, pin["lane"], pin["seed"]))
    assert exc.value.code == "op_arg_type", exc.value


def test_a_root_set_keeps_a_definite_quadratic_factor_and_refutes_it():
    pin = next(p for p in PINS if p["stage"] == "12.2" and "nlinarith" in p["body"])
    assert "exfalso; nlinarith [sq_nonneg" in pin["body"]


def test_a_symmetric_value_is_rewritten_in_the_two_hypotheses():
    import sympy

    e1, e2 = sympy.symbols("e1 e2")
    assert LA._sym_text(e1 ** 3 - 3 * e1 * e2, "(x + y)", "(x * y)") == "(x + y) ^ 3 - 3 * (x + y) * (x * y)"
    assert LA._sym_text(e1 ** 4 - 4 * e1 ** 2 * e2 + 2 * e2 ** 2, "(r + s)", "(r * s)") == \
        "(r + s) ^ 4 - 4 * (r + s) ^ 2 * (r * s) + 2 * (r * s) ^ 2"


def test_reciprocal_witness_is_rational_when_the_discriminant_is_a_square(fam):
    pin = _pin("12.8", "reciprocal_power_ne")
    lane = _lane(fam, pin)
    em = E.emit(lane, "If $x+1/x=2$ and $x\\ne0$, find $x^2+1/x^2$.", "2", LS.DrawKey("12.8", pin["lane"], pin["seed"]))
    extra, _ = E.check_theorems(lane, em)
    assert "exact (h 1 (by norm_num) (by norm_num)).symm.trans (t 1 (by norm_num) (by norm_num))" in extra
