"""W-RES (Spec 03, residual raw lanes of bands 4-6): the literal-sign fold, `to_fraction` (4.3),
`decimal_eval_at` (5.9.1), and the op lanes of 6.11.1 and 6.21.2 on real questions.

Each check was falsified once (break the code it names, see the test fail, restore):
ignored/spec03/w-res/falsify.log.
"""
from __future__ import annotations

import ast
import random
from decimal import Decimal
from fractions import Fraction

import pytest
import sympy

from olympiad_data.tool_records.canon_printer import canonical_python
from olympiad_data.tool_records.draw import Drawer
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops.printer import fold_literal_signs
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


@pytest.fixture(scope="module")
def drawer():
    return Drawer(1.0)


# ---------------------------------------------------------------- the literal-sign fold (N-W23-1)


@pytest.mark.parametrize("src, want", [
    ("print(x / -sympy.Rational(12, 11) * -sympy.Rational(18, 10))",
     "print(x / sympy.Rational(-12, 11) * sympy.Rational(-18, 10))"),
    ("print(-Fraction(8, 11) * Fraction(4, 14))", "print(Fraction(-8, 11) * Fraction(4, 14))"),
    ("print(Decimal('4.8') / -Decimal('1.2'))", "print(Decimal('4.8') / Decimal('-1.2'))"),
    ("print(sympy.solve(sympy.Eq(-sympy.Rational('5.2') * x - 39, -533), x)[0])",
     "print(sympy.solve(sympy.Eq(sympy.Rational('-5.2') * x - 39, -533), x)[0])"),
    ("y = -Fraction(1, 2) + Fraction(1, 3)\nprint(y * y)", "y = Fraction(-1, 2) + Fraction(1, 3)\nprint(y * y)"),
    ("print((-sympy.Rational(1, 2)) ** 3)", "print(sympy.Rational(-1, 2) ** 3)"),
])
def test_a_negative_literal_carries_its_sign_inside(src, want):
    assert fold_literal_signs(src) == want


@pytest.mark.parametrize("src", [
    "print(a - -sympy.Rational(1, 2))",  # a double sign stays visible to registry.program_problems (N-38)
    "print(a + -Fraction(1, 2) * b)",  # the sign of a `+` term's leading factor
    "print(-(-Fraction(1, 2)))",
    "print(-sympy.Rational(1, 2) ** 2)",  # a minus on the power, not on the base
    "print(-Decimal('0.0') + Decimal('1.5'))",  # `Decimal('-0.0')` prints `-0.0`
    "print(-sympy.Rational(0, 5) + 1)",
    "print(-sympy.Rational(x, 2))",  # not a literal
    "print(-sympy.Integer(3) + 1)",  # not a fraction or decimal constructor
    "print(-Fraction('1/2'))",  # a string that is not a decimal numeral
])
def test_what_the_fold_leaves(src):
    assert fold_literal_signs(src) == canonical_python(src).rstrip("\n")


def test_the_fold_keeps_a_double_sign_findable():
    assert R.program_problems(fold_literal_signs("print(a - -sympy.Rational(1, 2))"))


_CTORS = (("Fraction", Fraction), ("sympy.Rational", sympy.Rational), ("Decimal", Decimal))


def _expr(rng: random.Random, depth: int, ctor: str) -> str:
    if depth == 0 or rng.random() < 0.3:
        if ctor == "Decimal":
            lit = f"Decimal('{rng.randint(0, 99)}.{rng.randint(1, 9)}')"
        else:
            lit = rng.choice([f"{ctor}({rng.randint(0, 30)}, {rng.randint(1, 30)})", f"{ctor}('{rng.randint(0, 9)}.{rng.randint(1, 9)}')"])
        return rng.choice([lit, "-" + lit, "(-" + lit + ")"])
    a, b = _expr(rng, depth - 1, ctor), _expr(rng, depth - 1, ctor)
    op = rng.choice(["+", "-", "*", "/", "**"] if ctor != "Decimal" else ["+", "-", "*", "/"])
    if op == "**":
        return f"({a}) ** {rng.randint(1, 3)}"
    return rng.choice([f"{a} {op} {b}", f"({a}) {op} ({b})", f"-({a}) {op} {b}"])


@pytest.mark.parametrize("ctor, cls", _CTORS)
def test_the_fold_keeps_every_value(ctor, cls):
    """600 random expressions over each constructor: the folded program computes the same value."""
    rng = random.Random(ctor)
    env = {"Fraction": Fraction, "Decimal": Decimal, "sympy": sympy}
    folded = 0
    for _ in range(600):
        src = _expr(rng, 4, ctor)
        try:
            want = eval(src, dict(env))
        except ZeroDivisionError:
            continue
        except ArithmeticError:  # decimal.DivisionByZero / InvalidOperation: no value to keep
            continue
        if want == sympy.zoo or want == sympy.nan:  # sympy's own division by zero: no value to keep
            continue
        before = canonical_python(f"print({src})").rstrip("\n")
        out = fold_literal_signs(before)
        folded += out != before
        got = eval(ast.unparse(ast.parse(out).body[0].value.args[0]), dict(env))
        assert got == want and str(got) == str(want), (src, out)
    assert folded > 0


def test_the_compiled_program_writes_one_negative_literal():
    """End to end (W-23's 3.15.3.3 seed 17): the compiler folds the transcriber's `-sympy.Rational(12, 11)`.
    Needs compile.py's call of `fold_literal_signs` (ignored/spec03/w-res/needs/01)."""
    q = r"Compute the value of $17/15 \div (-\frac{12}{11}) \times (-\frac{18}{10}) \times (-\frac{1}{9})$?"
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("3.15.3.3", "x", "op: evaluate(m1)"), q)]
    assert bodies == [
        "from fractions import Fraction\nprint(Fraction(17, 15) / Fraction(-12, 11) * Fraction(-18, 10) * Fraction(-1, 9))",
        "import sympy\nprint(sympy.Rational(17, 15) / sympy.Rational(-12, 11) * sympy.Rational(-18, 10) * sympy.Rational(-1, 9))",
    ]


def test_the_sign_helpers_still_see_the_operator_form():
    """`(1/3) + (−2/4)` is a difference (fold_signs, N-38) before the literal fold, never `+ Fraction(-2, 4)`."""
    q = "Evaluate $(1/3) + (-2/4)$?"
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("3.15.1", "x", "op: evaluate(m1)"), q)]
    assert all(" - " in b and "(-" not in b and ", -" not in b for b in bodies), bodies


# ---------------------------------------------------------------- 4.3 to_fraction


def test_to_fraction_admits_the_real_4_3_draws(ex, drawer):
    lane = op_lane("4.3", "decimal_dec_to_frac", "type: rational", "op: to_fraction(m1)")
    judged = judge_every_variant(drawer, ex, lane, "4.3", "decimal_dec_to_frac", range(1, 41))
    assert [j.seed for j in judged if not j.admitted] == []
    assert judged[0].variants[0][0] == "from fractions import Fraction\nprint(Fraction('9.2'))"  # seed 1, `46/5`


def test_to_fraction_steps_aside_on_a_span_that_is_not_one_decimal():
    with pytest.raises(OC.CompileError, match="no_emitter"):
        OC.fill_variants(op_lane("4.3", "x", "op: to_fraction(m1)"), "Work out $9.2 + 1 →$ fraction?")


def test_to_fraction_reference_reduces_by_the_digits():
    lane_q = "Find $0.250 →$ fraction?"
    from olympiad_data.tool_records.ops import transcribe as TR
    a = TR.transcribe(lane_q).ref("m1")
    assert R.lookup("to_fraction").reference(R.Arg(OC.atom_type(a), None, a)) == "1/4"


# ---------------------------------------------------------------- 5.9.1 decimal_eval_at


@pytest.mark.parametrize("lane_name", ["formula_geometry_trapezoid_area_half_boundary", "formula_geometry_triangle_area_half"])
def test_decimal_eval_at_admits_the_real_5_9_1_draws(ex, drawer, lane_name):
    lane = op_lane("5.9.1", lane_name, "type: decimal", "op: decimal_eval_at(m1, m2)")
    seeds = [s for s in range(1, 401) if drawer.draw_lane("5.9.1", lane_name, s) is not None][:15]
    judged = judge_every_variant(drawer, ex, lane, "5.9.1", lane_name, seeds)
    assert len(judged) == 15 and [j.seed for j in judged if not j.admitted] == []


def test_decimal_eval_at_prints_the_numeral_not_the_fraction(ex):
    lane = op_lane("5.9.1", "x", "type: decimal", "op: decimal_eval_at(m1, m2)")
    q = "Compute the value of $U = (1/2)Lw$, $L = 99, w = 5$?"
    bodies = [c.filled.body for c in OC.fill_variants(lane, q)]
    assert [r.out for r in ex.run_many(bodies)] == ["247.5\n", "247.5\n"]


def test_decimal_eval_at_never_prints_an_exponent(ex):
    """(1/2)(10 + 100)2 = 110: the Decimal print is `110.0` and `.normalize()` writes `1.1E+2` (N-68), so only
    the exact conversion serves, and it prints `110`."""
    lane = op_lane("5.9.1", "x", "type: decimal", "op: decimal_eval_at(m1, m2)")
    q = "Determine $m = (1/2)(P + v)d$, $P = 10, v = 100, d = 2$?"
    bodies = [c.filled.body for c in OC.fill_variants(lane, q)]
    assert len(bodies) == 1 and "Decimal(x.numerator) / x.denominator" in bodies[0]
    assert [r.out for r in ex.run_many(bodies)] == ["110\n"]


def test_decimal_eval_at_steps_aside_on_a_value_of_zero():
    lane = op_lane("5.9.1", "x", "type: decimal", "op: decimal_eval_at(m1, m2)")
    with pytest.raises(OC.CompileError, match="no_emitter"):
        OC.fill_variants(lane, "Find $H = (1/2)ea$, $e = 0, a = 5$?")


# ---------------------------------------------------------------- 6.11.1 and 6.21.2


def test_symbolic_const_reads_e_and_phi_as_constants(ex, drawer):
    lane = op_lane("6.11.1", "symbolic_const", "type: expr", "read: e => E", "read: $0e => $0 * E",
                   "read: φ => GoldenRatio", "read: $0φ => $0 * GoldenRatio", "read: $0ω => $0 * ω",
                   "declare: euler=yes golden=yes", "op: evaluate(m1)")
    judged = judge_every_variant(drawer, ex, lane, "6.11.1", "symbolic_const", range(1, 61))
    assert [j.seed for j in judged if not j.admitted] == []
    assert any("sympy.GoldenRatio" in b for j in judged for b, _, _ in j.variants)


@pytest.mark.parametrize("q, line, want", [
    ("$A = P(1 + r)^t$, $P=5.326 × 10^5$, $r=1%$, $t=11$. Find the exact value of $A$.",
     "op: eval_at3(m1, m2, m3, m4)", "29710248071697379862581963/50000000000000000000"),
    ("For $P=1.000 × 10^6$ in $A=P(1 + r)^t$, $r=34%$, $t=12$, find the exact value of $A$.",
     r"op: search(r'^[^$]*\$P=', q) => eval_at3(m2, m1, m3, m4)", "8182718904632857144561/244140625000000"),
])
def test_compound_growth_reads_p_before_a_parenthesis_as_a_product(ex, q, line, want):
    """6.21.2 (beside exemplars): `declare: functions=none` reads `P(1 + r)^t` as a product; undeclared, the
    span is residue `letter-call` and nothing compiles."""
    lane = op_lane("6.21.2", "exp_growth_decay", "type: rational", "declare: functions=none", line)
    bodies = [c.filled.body for c in OC.fill_variants(lane, q)]
    assert [r.out for r in ex.run_many(bodies)] == [want + "\n"] * len(bodies) and len(bodies) == 2
    with pytest.raises(OC.CompileError, match="unreadable"):
        OC.fill_variants(op_lane("6.21.2", "exp_growth_decay", "type: rational", line), q)
