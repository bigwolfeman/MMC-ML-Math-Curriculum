"""The decimal ops (maintainer ruling R-9, S3-DEC): `decimal_value`, `to_decimal`, `decimal_percent_change`.

The response is the answer target, so a decimal question's program prints the
decimal numeral the DSL answers, at the DSL's scale (the comparator type
`decimal`). Real questions of the lanes each op serves are compiled through the
op path, run in the sandbox and judged as admission judges them. Near misses
the ops must refuse: a print at the summed scale (`13.0`, `7.00`), an exponent
print (`1.054E+4`, `1E+1`), a rounded repeating decimal, a no-op `.normalize()`
(N-5), an increase by 0% (a product with 0, N-45), and a fraction print.
Parity of the three ops is in test_parity_arith_nt.py (it runs every arith op).
"""
from __future__ import annotations

import pytest
from test_parity import parity_failures

from olympiad_data.tool_records.admission import judge_python
from olympiad_data.tool_records.ops import arith as A
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import op_lane


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def _bodies(question: str, op_line: str) -> list:
    return [c.filled.body for c in OC.fill_variants(op_lane("4.x", "dec", f"op: {op_line}"), question)]


def _prints(ex, bodies: list) -> list:
    return [r.out for r in ex.run_many(bodies)]


class _Draw:
    def __init__(self, answer):
        self.answer = answer


# ---------------------------------------------------------------- decimal_value: real band-4 questions

@pytest.mark.parametrize("question, dsl, shapes", [
    ("Work out $2.8 × 2.42$?", "6.776", {"plain", "exact"}),              # 4.5.3 seed 1
    ("Work out $7.8 + 5.2$?", "13", {"normalize", "exact"}),             # 4.4.1: Decimal prints 13.0
    ("Work out $2.8 × 2.5$?", "7", {"normalize", "exact"}),              # 4.4.4: Decimal prints 7.00
    ("Work out $5.25 × 682.18$?", "3,581.445", {"normalize", "exact"}),  # 4.6.3: 3581.4450
    ("Determine the value of $(75.4 + 60.6) * 77.5$?", "10,540", {"exact"}),  # 4.10.4: normalize prints 1.054E+4
    ("Find $50.5 \\div 5.05$?", "10", {"exact"}),                         # 4.8.3: Decimal prints 1E+1
    ("Compute $1,034 / 1.1$?", "940", {"exact"}),                        # 4.8.3: 9.4E+2
    ("What is $-740.2 \\- (-720.1)$?", "-20.1", {"plain", "exact"}),     # 4.11.1
    ("Evaluate $-95.5 \\times 42.4$?", "-4,049.2", {"normalize", "exact"}),  # 4.11.2
    ("Work out $8.8 / 8$?", "1.1", {"plain", "exact"}),                  # 4.4.5
    ("Calculate $97.3 + 93.4 / 2$?", "144", {"normalize", "exact"}),     # 4.10.3, an int / int would be a float
    ("Work out $2,931.8 \\+ 879.67$?", "3,811.47", {"plain", "exact"}),  # 4.7.1
])
def test_decimal_value_prints_the_dsl_numeral(ex, question, dsl, shapes):
    bodies = _bodies(question, "decimal_value(m1)")
    got = {"normalize" if ".normalize()" in b else "exact" if ".numerator" in b else "plain" for b in bodies}
    assert got == shapes, bodies
    for body, res in zip(bodies, ex.run_many(bodies)):
        code, detail = judge_python({"rc": res.rc, "out": res.out, "err": res.err, "exc": res.exc}, _Draw(dsl), ("decimal", None))
        assert code is None, (body, res.out, detail)
        assert "/" not in res.out and "E" not in res.out


def test_decimal_value_writes_no_noop_normalize():
    """N-5: where the Decimal print is already the shortest numeral, no variant calls `.normalize()`."""
    for q in ("Work out $2.8 × 2.42$?", "Work out $8.77 + 2.8$?", "Work out $43.5 ÷ 8.7$?"):
        assert not any(".normalize()" in b for b in _bodies(q, "decimal_value(m1)")), q


def test_decimal_value_divides_a_decimal_never_two_ints():
    """An int ÷ int inside the span divides `Decimal(a)`: Python's `/` of two ints is a float."""
    plain = [b for b in _bodies("Calculate $97.3 + 93 / 2$?", "decimal_value(m1)") if ".numerator" not in b]
    assert plain and all("Decimal(93) / 2" in b for b in plain), plain


def test_decimal_value_steps_aside_without_a_decimal():
    with pytest.raises(OC.CompileError) as exc:
        _bodies("Work out $12 + 7$?", "decimal_value(m1)")
    assert exc.value.code == "no_emitter" and "writes no decimal" in exc.value.detail


def test_decimal_value_steps_aside_on_a_repeating_value():
    with pytest.raises(OC.CompileError) as exc:
        _bodies("Work out $1.1 ÷ 3$?", "decimal_value(m1)")
    assert exc.value.code == "no_emitter" and "finite decimal" in exc.value.detail


def test_a_raw_fraction_program_is_refused_under_decimal(ex):
    """N-61: today's program prints 847/125 for 6.776; under `decimal` it is unreadable, never admitted."""
    res = ex.run_many(["from fractions import Fraction\nprint(Fraction('2.8') * Fraction('2.42'))"])[0]
    code, _ = judge_python({"rc": res.rc, "out": res.out, "err": res.err, "exc": res.exc}, _Draw("6.776"), ("decimal", None))
    assert res.out == "847/125\n" and code == "output_unreadable"


# ---------------------------------------------------------------- to_decimal: 3.14 and 4.2

@pytest.mark.parametrize("question, dsl", [
    ("Change $\\frac{49}{50}$ to decimal?", "0.98"), ("Convert $5/32$ to decimal?", "0.15625"),
    ("Rewrite $\\frac{49}{64}$ to decimal?", "0.765625"), ("Evaluate $\\frac{1}{2} →$ decimal?", "0.5"),
    ("Determine $9/4 →$ decimal?", "2.25"), ("Work out $\\frac{6}{3} →$ decimal?", "2"),
])
def test_to_decimal_prints_the_dsl_numeral(ex, question, dsl):
    bodies = _bodies(question, "to_decimal(m1)")
    assert len(bodies) == 2
    for body, out in zip(bodies, _prints(ex, bodies)):
        assert out == dsl + "\n", (body, out)


@pytest.mark.parametrize("question, why", [
    ("Write $\\frac{1}{7}$ to decimal?", "no finite decimal (a repeating decimal)"),
    ("Convert $5/12$ to decimal?", "no finite decimal (a repeating decimal)"),
    ("Change $\\frac{1}{10000000}$ to decimal?", "prints 1E-7"),
])
def test_to_decimal_steps_aside_where_no_decimal_print_is_the_answer(question, why):
    """A repeating decimal (the 3.14 DSL writes 0.1̄4̄2̄8̄5̄7̄) has no Decimal print: never a 28-digit rounding,
    and the reason is named (the Inexact trap alone would say "more than 28 significant digits", S3-DEC
    falsification). 1/10,000,000 prints 1E-7: an exponent, not the numeral."""
    with pytest.raises(OC.CompileError) as exc:
        _bodies(question, "to_decimal(m1)")
    assert exc.value.code == "no_emitter" and why in exc.value.detail, exc.value.detail


# ---------------------------------------------------------------- decimal_percent_change: 6.21.1

@pytest.mark.parametrize("question, dsl", [
    ("A value 9,510 increases by 2%. Find final value $F$.", "9700.20"),
    ("A value 9,476 increases by 10%. Find final value $F$.", "10423.60"),    # Decimal(10) / 100 would print 10423.6
    ("A value 10,000 increases by 78%. Find final value $F$.", "17800.00"),
    ("A value 9,390 increases by boundary rate 100%. Find $F$.", "18780.00"),
    ("A value 5,067 increases by 1%. Find final value $F$.", "5117.67"),
])
def test_decimal_percent_change_prints_cents(ex, question, dsl):
    bodies = _bodies(question, "decimal_percent_change(n1, n2)")
    assert len(bodies) == 2
    for body, out in zip(bodies, _prints(ex, bodies)):
        assert out == dsl + "\n", (body, out)


def test_decimal_percent_change_steps_aside_at_zero_percent():
    with pytest.raises(OC.CompileError) as exc:
        _bodies("A value 1,000 increases by 0%. Find final value $F$.", "decimal_percent_change(n1, n2)")
    assert exc.value.code == "no_emitter" and "product with 0" in exc.value.detail


# ---------------------------------------------------------------- the reference route (N-54)

@pytest.mark.parametrize("p, q, places, text", [
    (847, 125, None, "6.776"), (7, 1, None, "7"), (-509, 5, None, "-101.8"), (0, 3, None, "0"), (1, 16, None, "0.0625"),
    (970020, 100, 2, "9700.20"), (100000, 100, 2, "1000.00"), (10540, 1, None, "10540"), (-1, 2, None, "-0.5"),
])
def test_reference_text_is_the_shortest_or_fixed_numeral(p, q, places, text):
    assert A._decimal_text(p, q, places) == text


@pytest.mark.parametrize("p, q, places", [(1, 3, None), (1, 1000, 2)])
def test_reference_text_refuses_what_has_no_such_numeral(p, q, places):
    with pytest.raises(ValueError):
        A._decimal_text(p, q, places)


# ---------------------------------------------------------------- falsification: parity catches the near misses

def _with_emitter(base: str, name: str, emitter: R.Emitter) -> R.Op:
    good = R.lookup(base)

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, name + c.op_line[len(base):], c.declare, c.wording)
    return R.Op(name, good.params, good.result_type, good.python_emitters + (emitter,), good.comparator, good.why,
                good.words, parity, good.reference, module="test")


def test_parity_catches_a_print_at_the_summed_scale(ex):
    """Decimal arithmetic printed as it is (13.0, 7.00) on every draw: the reference's shortest numeral differs."""
    def summed(e):
        src, _ = A._decimal_program_node(e.node, e.atom.text)
        return R.Prog((), src)
    try:
        R.register(lambda: _with_emitter("decimal_value", "decimal_value_summed", R.Emitter("summed scale", summed)))
        failures, _, _ = parity_failures(R.lookup("decimal_value_summed"), ex, n=60)
        assert any("disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("decimal_value_summed")


def test_parity_catches_the_percent_over_100_form(ex):
    """`v * (1 + Decimal(p) / 100)` (the T-009 proposal) drops the cents' zero at p = 10, 20, ... (10423.6)."""
    def over_100(v, p):
        return R.Prog((), R.expr(f"{v.py} * (1 + Decimal({p.py}) / 100)"))
    try:
        R.register(lambda: _with_emitter("decimal_percent_change", "decimal_percent_over_100", R.Emitter("Decimal(p) / 100", over_100)))
        failures, _, _ = parity_failures(R.lookup("decimal_percent_over_100"), ex, n=200)
        assert any("disagree" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("decimal_percent_over_100")
