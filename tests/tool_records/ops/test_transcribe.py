"""The question transcriber (Spec 03 §3.2, T-221 to T-224).

Every question here is a live draw of the training path (`Drawer(1.0)`),
keyed (stage, generator, seed) or (stage, lane, seed); `span_of` first checks
that the draw still writes the span the test names, so a generator change
fails loudly instead of testing a different question. The DESIGN-GUIDE
examples are drawn at their guide keys (P-2, P-3, N-3, N-9).

Each test states the contract it guards: a construct is read to the value the
question means (checked against the draw's DSL answer where one is a number),
printed as canonical Python in the question's operand order, and run as that
Python to the same exact value; a span the text does not decide is residue,
never a guess, and a reference to it raises.
"""
from __future__ import annotations

import ast
from fractions import Fraction

import pytest
import sympy as sp

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records.ops import transcribe as T

x, y, n = sp.symbols("x y n")


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def draw(drawer, stage, seed, gen=0, lane=None):
    return drawer.draw_lane(stage, lane, seed) if lane else drawer.draw(stage, seed, gen)


def span_of(drawer, stage, seed, text, gen=0, lane=None, **kw):
    """The MathSpan of `text` in the live draw; fails if the draw no longer writes it."""
    d = draw(drawer, stage, seed, gen, lane)
    atoms = T.transcribe(d.question, **kw)
    spans = [s for s in atoms.math if s.text == text]
    assert spans, f"{stage} seed {seed} no longer writes ${text}$: {d.question!r}"
    return spans[0], d, atoms


def run(text, span):
    return T.run_python(text, span)


def dsl_rational(answer):
    return C.read_guess(answer, "rational", None)


# ---------------------------------------------------------------- T-221: constructs, on real spans

def test_unicode_minus_is_a_minus_binary_and_unary(drawer):
    s, d, _ = span_of(drawer, "2.27", 1, "220 − −607")  # U+2212 twice: binary, then the sign of 607
    assert s.python() == "220 - -607"
    assert s.value == dsl_rational(d.answer) == 827
    s, d, _ = span_of(drawer, "5.3.1", 1, "−5x − 10 = −3,230")
    assert s.kind == "Eq" and s.python() == "sympy.Eq(-5 * x - 10, -3230)"
    assert sp.solve(s.value, x) == [dsl_rational(d.answer)]


def test_implicit_multiplication_of_number_and_parenthesis_and_root(drawer):
    s, d, _ = span_of(drawer, "5.5.1", 1, "−5(x − 10) = −3,170")
    assert s.python() == "sympy.Eq(-5 * (x - 10), -3170)"
    assert sp.solve(s.value, x) == [dsl_rational(d.answer)]
    s, _, _ = span_of(drawer, "6.11.3", 1, "2\\sqrt{7} − 5\\sqrt{7}")
    assert s.python() == "2 * sympy.sqrt(7) - 5 * sympy.sqrt(7)"
    assert s.value == -3 * sp.sqrt(7)


def test_juxtaposed_letters_multiply_and_i_is_a_letter(drawer):
    s, d, _ = span_of(drawer, "5.8.2", 1, "ri = G")
    r, i, G = sp.symbols("r i G")
    assert s.value == sp.Eq(r * i, G)
    assert s.python() == "sympy.Eq(r * i, G)"
    assert s.symbols == ("r", "i", "G")
    assert sp.solve(s.value, r) == [G / i]  # the DSL answer G/i: `i` is a letter, not the imaginary unit


def test_capital_e_and_i_are_letters_not_constants(drawer):
    s, _, _ = span_of(drawer, "5.8.1", 3, "E − q = V")
    E, q, V = sp.symbols("E q V")
    assert s.value == sp.Eq(E - q, V) and sp.E not in s.value.atoms()
    assert s.python() == "sympy.Eq(E - q, V)"
    s, _, _ = span_of(drawer, "5.8.1", 9, "κ + V = I")
    assert s.value == sp.Eq(sp.Symbol("κ") + V, sp.Symbol("I")) and not s.value.has(sp.I)


def test_superscript_digits_are_powers_and_grounded_numbers(drawer):
    s, d, _ = span_of(drawer, "6.3.7", 1, "x² − 10x − 11 = 0")
    assert s.python() == "sympy.Eq(x ** 2 - 10 * x - 11, 0)"
    assert "2" in s.numbers  # the question states the 2, as a superscript
    assert sorted(sp.solve(s.value, x)) == [-1, 11]


def test_frac_is_an_exact_quotient_and_a_coefficient(drawer):
    s, d, _ = span_of(drawer, "3.2", 1, "\\frac{3}{4} + \\frac{1}{4}")
    assert s.python() == "sympy.Rational(3, 4) + sympy.Rational(1, 4)"
    assert s.python("fraction") == "Fraction(3, 4) + Fraction(1, 4)"
    assert s.value == dsl_rational(d.answer) == 1
    s, d, _ = span_of(drawer, "5.7.1", 1, "\\frac{-10}{3}x + 1 = −2,309")
    assert s.python() == "sympy.Eq(sympy.Rational(-10, 3) * x + 1, -2309)"
    assert sp.solve(s.value, x) == [dsl_rational(d.answer)]


def test_sqrt_and_indexed_root(drawer):
    s, d, _ = span_of(drawer, "6.8.1", 1, "\\sqrt{x + 121} = 11")
    assert s.python() == "sympy.Eq(sympy.sqrt(x + 121), 11)"
    assert sp.solve(s.value, x) == [dsl_rational(d.answer)]
    s, _, _ = span_of(drawer, "6.11.2", 1, "\\sqrt[3]{40}")
    assert s.python() == "sympy.root(40, 3)"
    assert s.value == 2 * sp.cbrt(5)


def test_log_with_base_including_a_thousands_argument(drawer):
    s, d, _ = span_of(drawer, "6.10.1", 5, "\\frac{\\log_{3}3125}{\\log_{3}5}", gen=1)  # DESIGN-GUIDE P-3
    assert s.python() == "sympy.log(3125, 3) / sympy.log(5, 3)"
    assert sp.simplify(s.value) == dsl_rational(d.answer) == 5
    s, d, _ = span_of(drawer, "6.10.1", 1, "\\log_{4}(1,024)")
    assert s.python() == "sympy.log(1024, 4)"
    assert sp.simplify(s.value) == dsl_rational(d.answer)


def test_absolute_value_bars(drawer):
    s, _, _ = span_of(drawer, "6.12.2", 397, "|x − 5| = 2", lane="absval_eq")  # DESIGN-GUIDE P-2
    assert s.python() == "sympy.Eq(sympy.Abs(x - 5), 2)"
    s, d, _ = span_of(drawer, "6.12.2", 1, "|2x + 14| = 10")
    assert s.python() == "sympy.Eq(sympy.Abs(2 * x + 14), 10)"
    xr = sp.Symbol("x", real=True)  # sympy solves an Abs equation over the reals only
    assert sorted(sp.solve(s.value.subs(x, xr), xr)) == [-12, -2]  # the DSL answer −2, −12


def test_congruence_with_pmod_and_with_the_modulus_in_prose(drawer):
    s, _, _ = span_of(drawer, "8.2", 5, "12x\\equiv 10\\pmod{18}")
    assert s.kind == "Congruence"
    assert [t.python() for t in s.parts] == ["12 * x", "10"] and s.modulus.python() == "18"
    s, _, atoms = span_of(drawer, "16.10", 3, "11x\\equiv 1")  # "... modulo 25": the modulus is prose
    assert s.kind == "Congruence" and s.modulus is None
    assert [a.merged for a in atoms.numbers][-1] == "25"  # the n-reference that holds it
    s, _, _ = span_of(drawer, "8.1", 2, "n^2 \\pmod{4}")
    assert s.kind == "Reduce" and s.python() == "n ** 2 % 4" and s.modulus.python() == "4"


def test_divisibility_mid(drawer):
    s, _, _ = span_of(drawer, "8.5", 287, "12\\mid 4(n-6)", lane="linear_factor_constraint")  # DESIGN-GUIDE N-3
    assert s.kind == "Divides"
    assert [t.python() for t in s.parts] == ["12", "4 * (n - 6)"]
    s, _, _ = span_of(drawer, "8.5", 2, "100\\mid 7(n-94)")
    assert [t.value for t in s.parts] == [100, 7 * (n - 94)]


def test_thousands_commas_fold_and_a_declared_function(drawer):
    s, d, _ = span_of(drawer, "2.14", 1, "9,425 + 1,133")
    assert s.python() == "9425 + 1133" and s.value == dsl_rational(d.answer)
    s, _, _ = span_of(drawer, "6.17.1", 25, "q(x) = −11(x + 1,000)² + 10", lane="quadratic_features",
                      functions={"q"})  # DESIGN-GUIDE N-9
    assert s.python() == "sympy.Eq(q(x), -11 * (x + 1000) ** 2 + 10)"
    assert s.functions == ("q",) and s.symbols == ("x",)


def test_decimals_are_exact_and_keep_the_question_digits(drawer):
    s, d, _ = span_of(drawer, "4.4.1", 1, "2.8 \\+ 2.5")
    assert s.python() == "sympy.Rational('2.8') + sympy.Rational('2.5')"
    assert s.python("fraction") == "Fraction('2.8') + Fraction('2.5')"
    assert s.value == dsl_rational(d.answer) == sp.Rational(53, 10)
    s, _, _ = span_of(drawer, "4.9.1", 2, "6.50")
    assert s.python("fraction") == "Fraction('6.50')"  # STYLE §4.3: trailing zeros kept


def test_mixed_numbers_match_the_band3_record_print(drawer):
    s, d, _ = span_of(drawer, "3.6", 1, "10\\frac{2}{3} \\+ 2\\frac{8}{9}")
    # band-03-fractions/core.md admits this program for this draw, byte for byte
    assert s.python("fraction") == "10 + Fraction(2, 3) + (2 + Fraction(8, 9))"
    assert s.value == dsl_rational(d.answer) == sp.Rational(122, 9)


def test_numeral_fraction_binds_before_division(drawer):
    # lexpr would read 2/4/1/3 = 1/6; the DSL answer is 3/2
    s, d, _ = span_of(drawer, "3.5", 1, "2/4 ÷ 1/3")
    assert s.python() == "sympy.Rational(2, 4) / sympy.Rational(1, 3)"
    assert s.value == dsl_rational(d.answer) == sp.Rational(3, 2)
    s, d, _ = span_of(drawer, "6.2.1", 9, "(1/5x - 7/2)(5x + 111/10)", gen=1)  # a product after it multiplies it
    assert sp.expand(s.value) == x ** 2 - sp.Rational(382, 25) * x - sp.Rational(777, 20)


def test_relations_chains_logic_and_blank(drawer):
    s, d, _ = span_of(drawer, "2.20", 1, "25 \\gt 73")
    assert s.kind == "Rel" and s.python() == "25 > 73" and bool(s.value) is (d.answer == "1")
    s, _, _ = span_of(drawer, "6.12.4", 1, "−12 < 5y − 7 < 28")
    assert s.kind == "Chain" and s.python() == "sympy.And(-12 < 5 * y - 7, 5 * y - 7 < 28)"
    s, _, _ = span_of(drawer, "6.12.5", 1, "3y − 5 < −8 or 3y − 5 > 22")
    assert s.kind == "Logic" and s.python() == "sympy.Or(3 * y - 5 < -8, 3 * y - 5 > 22)"
    s, d, _ = span_of(drawer, "3.12", 1, "\\frac{3}{19} ? 33/74")
    a, b = (t.value for t in s.parts)
    assert s.kind == "Blank" and a < b and "<" in d.answer


def test_mod_percent_scientific_piecewise_convert_and_lists(drawer):
    s, d, _ = span_of(drawer, "2.5", 1, "98 \\mod 14")
    assert s.python() == "98 % 14" and s.value == dsl_rational(d.answer)
    d = draw(drawer, "6.21.2", 1)
    atoms = T.transcribe(d.question, functions=set())
    assert [s.python() for s in atoms.math] == [
        "sympy.Eq(A, P * (1 + r) ** t)", "sympy.Eq(P, sympy.Rational('1.000') * 10 ** 5)",
        "sympy.Eq(r, sympy.Rational(0, 100))", "sympy.Eq(t, 2)"]
    assert atoms.math[2].constants == ("100",)  # `%` adds 100, the only number a construct adds
    s, _, _ = span_of(drawer, "6.16.1", 1, "f(x) = {x − 6, x < 4; 4x + 6, x ≥ 4}", functions={"f"})
    f = sp.Function("f")
    assert s.value == sp.Eq(f(x), sp.Piecewise((x - 6, x < 4), (4 * x + 6, x >= 4)))
    s, d, _ = span_of(drawer, "4.2", 1, "\\frac{2}{1} →")
    assert s.kind == "Convert" and s.python() == "sympy.Rational(2, 1)" and s.value == dsl_rational(d.answer)
    s, _, _ = span_of(drawer, "5.9.1", 1, "ρ = 999, η = 100")
    assert s.kind == "List" and s.python() == "(sympy.Eq(ρ, 999), sympy.Eq(η, 100))"


def test_calls_with_a_comma_need_no_declaration(drawer):
    s, _, atoms = span_of(drawer, "5.11.2", 1, "g(y, z) = 2y + 8z + 3")
    assert s.python() == "sympy.Eq(g(y, z), 2 * y + 8 * z + 3)"
    assert atoms.ref("m2").python() == "g(-2, -5)"


def test_max_min_of_two_or_more_arguments_are_sympy_max_min(drawer):
    # T-225 C4: the hinge and the max-affine function of 66.4; both arguments are expressions the text writes
    s, d, _ = span_of(drawer, "66.4", 5, "\\max(0,1−x)")
    assert s.kind == "Expr" and s.python() == "sympy.Max(0, 1 - x)" and s.value == sp.Max(0, 1 - x)
    assert d.answer == "0 at x>=1" and s.value.subs(x, 1) == 0 and s.value.subs(x, 3) == 0 and s.value.subs(x, 0) == 1
    s, d, _ = span_of(drawer, "66.4", 9, "\\max(x+3,−x−1)")
    assert s.python() == "sympy.Max(x + 3, -x - 1)"
    assert d.answer == "1 at x=−2" and s.value.subs(x, -2) == 1 and s.value.subs(x, -1) == 2 and s.value.subs(x, -3) == 2
    s = T.read_span("m1", "2\\min(3, 5)")  # a juxtaposed factor, and Min not Max
    assert s.python() == "2 * sympy.Min(3, 5)" and s.value == 6


def test_an_extremum_of_one_expression_is_the_objective_over_the_stated_domain(drawer):
    """W-TR (T-608): `\\max e`, `\\max(e)`, `\\min e`, `\\arg\\max e` ask for the extremum of e over the domain the
    question states elsewhere: the atom `Extremum`, whose part is the objective. It has no single Python value."""
    s, d, atoms = span_of(drawer, "65.5", 2, "\\max(x−7)")
    assert (s.kind, s.extremum, s.parts[0].python()) == ("Extremum", "max", "x - 7")
    dom = atoms.math[0]
    assert d.question == "For $[−1,2]$, compute $\\max(x−7)$." and dom.residue.construct == "pair-or-interval"
    lo, hi = (p.value for p in T.transcribe(d.question, pairs="interval").math[0].parts)
    f = s.parts[0].value
    assert d.answer == "−5 at x=2" and sp.maximum(f, x, sp.Interval(lo, hi)) == -5 and f.subs(x, 2) == -5
    with pytest.raises(T.NoPythonValue):
        s.python()
    assert s.value == (x - 7,) and atoms.ref(s.ref) is s
    s, d, atoms = span_of(drawer, "65.1", 6, "\\min 1/(x−3)")  # no parentheses: the operand is the rest of the span
    assert (s.extremum, s.parts[0].python()) == ("min", "1 / (x - 3)")
    pts = [p.value for p in atoms.math[0].parts]
    assert atoms.math[0].set_name == "D" and pts == [-2, 0, 2]
    best = min(pts, key=lambda p: s.parts[0].value.subs(x, p))
    assert d.answer == "−1 at x=2" and best == 2 and s.parts[0].value.subs(x, 2) == -1
    s, _, _ = span_of(drawer, "65.3", 7, "\\max ((x−1)^2−5)")  # a space, then the one parenthesized argument
    assert (s.extremum, s.parts[0].python()) == ("max", "(x - 1) ** 2 - 5")
    s, d, atoms = span_of(drawer, "65.2", 15, "\\arg\\max x^2")
    assert (s.kind, s.extremum, s.parts[0].python()) == ("Extremum", "argmax", "x ** 2")
    pts = [p.value for p in atoms.math[0].parts]
    top = max(p ** 2 for p in pts)
    assert d.answer == "1 at x=−1,1" and [p for p in pts if p ** 2 == top] == [-1, 1]
    # only the whole span: inside an expression the text does not bound the operand or say which extremum
    for text in ("\\max(x+1)^2", "2\\max x", "\\max x, y", "−\\min(x)", "\\arg\\max(a, b)", "f(x)=\\max(x)"):
        r = T.read_span("m1", text, decl=T.Declarations(functions=frozenset({"f"})))
        assert r.residue is not None and r.residue.construct == "extremum-over-domain", (text, r.residue)
    assert T.read_span("m1", "\\arg x").residue.construct == "unknown-command"
    assert T.read_span("m1", "\\max(x<2)").residue.construct == "extremum-over-domain"  # the operand is an expression
    assert T.read_span("m1", "\\max(a, b)").python() == "sympy.Max(a, b)"  # two arguments: unchanged


def test_finite_sets_named_sets_and_membership(drawer):
    """W-TR: a brace group with a comma, or right after `=`, is a finite set in question order; `D = S` names it;
    `x \\in S` is a membership."""
    s, d, atoms = span_of(drawer, "65.2", 15, "{−1,0,1}")
    assert s.kind == "FiniteSet" and s.python() == "sympy.FiniteSet(-1, 0, 1)" and s.value == sp.FiniteSet(-1, 0, 1)
    assert s.set_name is None and [p.python() for p in s.parts] == ["-1", "0", "1"]
    s, d, _ = span_of(drawer, "65.1", 6, "D={−2,0,2}")
    assert (s.kind, s.set_name, s.python()) == ("FiniteSet", "D", "sympy.FiniteSet(-2, 0, 2)")
    s, d, _ = span_of(drawer, "65.1", 1, "D={4}")  # one item after `=`: the set {4}, not the equation D = 4
    assert (s.kind, s.set_name, s.value) == ("FiniteSet", "D", sp.FiniteSet(4))
    assert d.answer == "no feasible x" and "f(x)=1/(x−4)" in d.question  # the only point is the pole
    s, _, _ = span_of(drawer, "14.3", 13, "\\{0,1,2\\}")
    assert s.kind == "FiniteSet" and s.value == sp.FiniteSet(0, 1, 2)
    s, d, _ = span_of(drawer, "65.2", 4, "x\\in{−5,0,5}")
    assert s.kind == "Member" and s.python() == "sympy.Contains(x, sympy.FiniteSet(-5, 0, 5))"
    assert [p.python() for p in s.parts] == ["x", "sympy.FiniteSet(-5, 0, 5)"] and d.answer == "25 at x=−5,5"
    assert T.read_span("m1", "x\\in{4}").parts[1].value == sp.FiniteSet(4)  # one item after `\\in`
    assert T.read_span("m1", "x\\in(0,3)").parts[1].python() == "sympy.Interval.open(0, 3)"
    assert T.read_span("m1", "x\\in D").residue.construct == "member-of-non-set"
    assert T.read_span("m1", "{x+1}").python() == "x + 1"  # no comma, not after `=`: a group, as before
    for text in ("{1,234}", "D={1,234}", "{−1,234}", "{1,234, 5}"):  # a thousands number in braces: one or two items
        assert T.read_span("m1", text).residue.construct == "comma-run", text
    assert T.read_span("m1", "{1,2}+1").residue.construct == "set-in-expression"


def test_closed_intervals_are_read_where_the_text_or_the_lane_decides(drawer):
    s, d, _ = span_of(drawer, "13.4", 3, "[-16,-1]")  # "For the closed interval $[-16,-1]$"
    assert s.kind == "Interval" and s.closed and s.python() == "sympy.Interval(-16, -1)" and s.declared == ()
    s, d, _ = span_of(drawer, "65.3", 7, "[−4,0]", pairs="interval")
    assert (s.python(), s.closed, s.declared) == ("sympy.Interval(-4, 0)", True, ("pairs",))
    s, _, _ = span_of(drawer, "65.3", 7, "[−4,0]", pairs="tuple")
    assert s.residue.construct == "pair-or-interval"
    s, _, _ = span_of(drawer, "66.5", 2, "[−4,−2]")  # "onto the interval $[−4,−2]$"
    assert s.value == sp.Interval(-4, -2)
    m = T.read_span("m1", "x\\in[1,2]")
    assert m.kind == "Member" and m.parts[1].python() == "sympy.Interval(1, 2)"
    assert T.read_span("m1", "[1,2,3]").residue.construct == "bracket-list"
    assert T.read_span("m1", "[ABD]").residue.construct == "syntax"  # 9.6's area: no comma, as before
    s, _, _ = span_of(drawer, "66.5", 1, "D=[4,5]\\times[−1,0]", pairs="interval")
    assert s.residue.construct == "set-in-expression"  # a product of two intervals


def test_set_builder_is_the_bound_letter_and_its_conditions(drawer):
    s, d, atoms = span_of(drawer, "66.1", 16, "D=\\{z:4x+4y\\le9\\}")
    assert (s.kind, s.set_name, [p.python() for p in s.parts]) == ("SetBuilder", "D", ["z", "4 * x + 4 * y <= 9"])
    with pytest.raises(T.NoPythonValue):
        s.python()
    cond = s.parts[1].value
    (z,) = [m for m in T.transcribe(d.question, pairs="tuple").math if m.kind == "Eq"]
    p, q = z.value.rhs
    assert d.answer == "margin=1, in D" and cond.rhs - cond.lhs.subs({x: p, y: q}) == 1 and cond.subs({x: p, y: q})
    s, d, _ = span_of(drawer, "66.6", 12, "D=\\{x:x\\ge−1,x\\le−7\\}")  # a comma between conditions is `and`
    assert s.parts[1].python() == "sympy.And(x >= -1, x <= -7)"
    assert d.answer == "no feasible x" and sp.reduce_inequalities(list(s.parts[1].value.args), x) == sp.false
    assert T.read_span("m1", "\\{x:x+1\\}").residue.construct == "set-brace"  # a condition is a relation
    assert T.read_span("m1", "\\{x:x\\ge1\\}+1").residue.construct == "set-in-expression"
    assert T.read_span("m1", "a:b").residue.construct == "colon"  # a colon outside a set-builder, as before


def test_gcd_argument_comma_is_a_separator(drawer):
    # T-225 C2: 16.12 writes `gcd(49,100)`; gcd takes two or more arguments, so the one comma separates them
    d = draw(drawer, "16.12", 150)
    assert d.question == "Check gcd(49,100) before evaluating arithmetic functions of their product."
    atoms = T.transcribe(d.question)
    n1, n2 = atoms.ref("n1"), atoms.ref("n2")
    assert (n1.value, n2.value, n1.python(), n2.python()) == (49, 100, "49", "100")
    assert [d.question[a.start:a.end] for a in atoms.numbers] == ["49", "100"]
    n = n1.value * n2.value  # the DSL answer is phi, tau, sigma of the product
    assert d.answer == "phi=1,680, tau=27, sigma=12,369"
    assert (sp.totient(n), sp.divisor_count(n), sp.divisor_sigma(n)) == (1680, 27, 12369)
    # the same template with two-digit numbers is two numbers already: one op line reads both draws
    same = T.transcribe(draw(drawer, "16.12", 13).question)
    assert [a.merged for a in same.numbers] == ["25", "36"]
    # the text does not decide these: three groups, a leading zero, no two-argument call
    for q in ("Check gcd(12,345,678) first.", "Check \\gcd(1,049) first.", "Check (49,100) first.",
              "Check f(49,100) first.", "Check gcd(49,100,7) first."):
        a = T.transcribe(q)
        assert any(x.ambiguous for x in a.numbers), q
    a = T.transcribe("Check \\gcd(49,100) and \\operatorname{lcm}(12,300).")
    assert [x.merged for x in a.numbers] == ["49", "100", "12", "300"] and not any(x.ambiguous for x in a.numbers)


def test_pair_is_residue_unless_the_text_or_the_lane_decides(drawer):
    # T-225 C3: `(0,3)` in 65.4 is an open interval, `z=(0,−1)` in 66.1 is a point; the span alone does not say
    s, d, atoms = span_of(drawer, "65.4", 1, "(0,3)")
    assert s.residue.construct == "pair-or-interval"
    with pytest.raises(T.Unreadable):
        atoms.ref(s.ref)
    s, d, _ = span_of(drawer, "65.4", 1, "(0,3)", pairs="interval")  # the lane declares it
    assert s.kind == "Interval" and s.python() == "sympy.Interval.open(0, 3)" and s.declared == ("pairs",)
    (eq,) = [m for m in T.transcribe(d.question, functions={"f"}).math if m.residue is None and m.kind == "Eq"]
    objective = eq.value.rhs
    assert d.answer == "3 at x=1" and sp.maximum(objective, x, s.value) == 3 and 1 in s.value
    # the prose decides: "the open interval $(4,10)$" needs no declaration
    s, d, _ = span_of(drawer, "65.1", 9, "(4,10)")
    assert s.kind == "Interval" and s.declared == () and [p.value for p in s.parts] == [4, 10]
    assert d.answer == "sup 10, no max" and s.value.sup == 10 and 10 not in s.value
    s, _, _ = span_of(drawer, "65.1", 9, "(4,10)", pairs="tuple")  # a declaration the prose contradicts
    assert s.residue.construct == "pair-or-interval" and "declares" in s.residue.detail
    # the cue names the span; a span of two pairs does not say which one is the interval
    (s,) = T.transcribe("For the open interval $(4,10), (5,6)$, find the maximum.").math
    assert s.residue.construct == "pair-or-interval"
    s, _, _ = span_of(drawer, "66.1", 1, "z=(0,−1)")
    assert s.residue.construct == "pair-or-interval"
    s, _, _ = span_of(drawer, "66.1", 1, "z=(0,−1)", pairs="tuple")
    assert s.python() == "sympy.Eq(z, (0, -1))"
    s, d, atoms = span_of(drawer, "5.10.1", 2, "(−9, −8)", pairs="tuple")  # two points give the slope
    (x1, y1), (x2, y2) = (m.value for m in atoms.math)
    assert (y2 - y1) / (x2 - x1) == dsl_rational(d.answer) == 1
    assert T.read_span("m1", "(1, 2, 3)").kind == "Tuple"  # three items: never an interval
    with pytest.raises(ValueError):
        T.Declarations(pairs="point")


def test_injective_functional_equation_with_declared_function(drawer):
    s, _, _ = span_of(drawer, "14.3", 1, "f(9x-7)=f(-x+9)", functions={"f"})
    f = sp.Function("f")
    assert s.value == sp.Eq(f(9 * x - 7), f(-x + 9))
    assert s.python() == "sympy.Eq(f(9 * x - 7), f(-x + 9))"


def test_a_prose_hyphen_before_a_number_is_no_minus(drawer):
    # T-225 C1 (lane_spec `_is_prose_hyphen`): a word glued to a number by `-` in prose is a positive number
    from olympiad_data.tool_records import lane_spec as LS

    d = draw(drawer, "15.4", 46)  # D-74 widened 15.4: seed 3 drew this board before 2026-10-06
    assert "a length-9 board" in d.question and d.answer == "55"
    atoms = T.transcribe(d.question)
    assert atoms.ref("n1").value == 9 and atoms.ref("n1").python() == "9"
    qa = LS.QuestionAtoms.of(d.question)
    assert (qa.value("s1"), qa.value("c1")) == ("9", "9")
    assert sp.fibonacci(9 + 1) == 55  # monomer-domino tilings of a length-n board: F(n+1)
    d = draw(drawer, "23.10", 1)  # "the blocking 3-mod-4 prime factor ... (prime p=43)"
    assert [a.value for a in T.transcribe(d.question).numbers] == [3, 4, 43] and d.answer == "43"
    d = draw(drawer, "6.10.1", 1, gen=2)  # "Evaluate log-boundary-1000 $\log_{11}1331$"
    assert T.transcribe(d.question).ref("n1").value == 1000
    # a minus is still a minus: U+2212 anywhere, `-` inside a span, `-` after a space in prose
    assert T.transcribe(draw(drawer, "2.27", 1).question).ref("n2").value == -607
    for q, want in (("Take the value -9 here.", -9), ("Take the value $x-9$.", 9), ("Take length−9 here.", -9)):
        assert T.transcribe(q).ref("n1").value == want, q
    assert LS.QuestionAtoms.of("Take the value $x-9$.").value("c1") == "-9"  # a binary minus is a coefficient sign


# ---------------------------------------------------------------- T-221: residue, never a guess

@pytest.mark.parametrize("stage,seed,gen,text,construct", [
    ("5.11.1", 1, 0, "h(n) = 2n − 6", "letter-call"),  # a call here, a product in 5.8.5's h(l + k)
    ("5.8.5", 1, 0, "r(i − G) = p", "letter-call"),
    ("6.10.4", 7, 2, "e^{21x}=52", "e-power"),  # Euler's number here, a letter in 5.9.3's πe²
    ("6.4.1", 5, 0, "(100t^3 + 990t)/10t", "division-juxtaposition"),  # a/(bc) by the DSL answer
    ("8.7", 1, 0, "(369,800,881)", "comma-run"),  # one number or a triple
    ("6.15.1", 1, 0, "8, 7, 6, 5, ...", "ellipsis"),
    ("6.15.1", 1, 0, "a_{9}", "subscript"),
    ("5.8.2", 323, 0, "or = N", "word-or-letters"),  # the product o·r, or the word `or`
    ("65.4", 1, 0, "(0,3)", "pair-or-interval"),  # an open interval here, a point in 66.1's z=(0,−1)
    ("65.3", 7, 0, "[−4,0]", "pair-or-interval"),  # a closed interval here; a list, a vector, a commutator elsewhere
    ("66.5", 1, 0, "D=[4,5]\\times[−1,0]", "pair-or-interval"),
    ("66.5", 44, 0, "D=\\{3x+3y=5\\}", "set-brace"),  # a line written by its equation: no bound letter, no items
    ("66.5", 37, 0, "\\Pi_{[4,5]}(−2)", "projection-operator"),  # the projection of −2 onto [4,5]
    ("66.5", 1, 0, "\\Pi_D(7,2)", "projection-operator"),
])
def test_undecided_spans_are_residue(drawer, stage, seed, gen, text, construct):
    s, _, atoms = span_of(drawer, stage, seed, text, gen=gen)
    assert s.residue is not None and s.residue.construct == construct, s.residue
    with pytest.raises(T.Unreadable) as exc:
        atoms.ref(s.ref)
    assert exc.value.construct == construct


def test_a_list_holding_a_divisibility_is_residue(drawer):
    """8.4 seed 230 wrote `$5^6\\mid 7^2140,625^1$` before D-75 (2026-10-06): the glued factors read as a list
    holding a divisibility. No real draw writes it since D-75 braces every exponent and writes `\\cdot`, so the
    question is the pre-fix seed-230 draw. D-76 (2026-10-06) drew the threshold instances again, so the live check is
    seed 11, which writes template 2 and reads as one divisibility."""
    atoms = T.transcribe("Use valuations to test $5^6\\mid 7^2140,625^1$.")
    s = atoms.math[0]
    assert s.text == "5^6\\mid 7^2140,625^1" and s.residue is not None and s.residue.construct == "nested-relation"
    with pytest.raises(T.Unreadable) as exc:
        atoms.ref("m1")
    assert exc.value.construct == "nested-relation"
    live, _, _ = span_of(drawer, "8.4", 11, "7^{33}\\mid 1,129,900,996^{2}\\cdot26,411^{4}")
    assert live.residue is None and live.kind == "Divides"


def test_a_constant_with_an_assigned_value_is_residue():
    """`π = 3.14` tells the reader to use 3.14 for π; as an equation it is false. No real draw writes it since the
    2026-10-05 ruling (5.9.3 keeps π and φ as symbols), so the question is the pre-ruling 5.9.3 seed-1 draw."""
    atoms = T.transcribe("Work out $G = 2πp$, $p = 99, π = 3.14$?")
    s = atoms.math[1]
    assert s.text == "p = 99, π = 3.14" and s.residue is not None and s.residue.construct == "constant-assigned"
    with pytest.raises(T.Unreadable) as exc:
        atoms.ref("m2")
    assert exc.value.construct == "constant-assigned"


def test_declarations_resolve_the_letter_call_division_and_e_power(drawer):
    s, d, _ = span_of(drawer, "5.11.1", 1, "h(n) = 2n − 6", functions={"h"})
    h = sp.Function("h")
    assert s.value == sp.Eq(h(n), 2 * n - 6)
    s, d, _ = span_of(drawer, "5.8.5", 1, "r(i − G) = p", functions=set())  # declared: no function letters
    r, i, G, p = sp.symbols("r i G p")
    assert sp.solve(s.value, r) == [p / (i - G)]  # the DSL answer p/(i − G)
    t = sp.Symbol("t")
    s, d, _ = span_of(drawer, "6.4.1", 5, "(100t^3 + 990t)/10t", divisor_product=True)
    assert s.python() == "(100 * t ** 3 + 990 * t) / (10 * t)"
    assert sp.cancel(s.value) == 10 * t ** 2 + 99  # the DSL answer 10t^2 + 99
    s, _, _ = span_of(drawer, "6.4.1", 5, "(100t^3 + 990t)/10t", divisor_product=False)
    assert s.python() == "(100 * t ** 3 + 990 * t) / 10 * t"  # the lexpr reading, when a lane declares it
    s, _, _ = span_of(drawer, "6.10.4", 7, "e^{21x}=52", gen=2, euler=True)
    assert s.python() == "sympy.Eq(sympy.E ** (21 * x), 52)"
    xr = sp.Symbol("x", real=True)  # the real root; sympy lists 20 complex ones for a plain symbol
    roots = sp.solve(s.value.subs(x, xr), xr)
    assert len(roots) == 1 and sp.simplify(sp.expand_log(roots[0], force=True) - sp.log(52) / 21) == 0  # \ln(52)/21


def test_function_powers_and_letter_conflicts_are_residue(drawer):
    # `f^{-1}(2)`: an inverse function, never the product f**(-1)*2
    s, _, _ = span_of(drawer, "14.3", 5, "f^{-1}(2)")
    assert s.residue.construct == "letter-call"
    s, _, _ = span_of(drawer, "14.3", 5, "f^{-1}(2)", functions={"f"})
    assert s.residue.construct == "function-power"
    # `r(x) = x(−9x + 90)/x(4x + 4,000)`: under "all", x would be a function and a symbol at once
    s, _, _ = span_of(drawer, "6.17.3", 75, "r(x) = x(−9x + 90)/x(4x + 4,000)", functions="all", divisor_product=True)
    assert s.residue.construct == "call-and-symbol"
    s, _, _ = span_of(drawer, "6.17.3", 75, "r(x) = x(−9x + 90)/x(4x + 4,000)", functions={"r"}, divisor_product=True)
    assert s.python() == "sympy.Eq(r(x), x * (-9 * x + 90) / (x * (4 * x + 4000)))"


def test_a_declared_function_letter_stands_alone_or_is_called(drawer):
    s, _, _ = span_of(drawer, "14.3", 3, "f", functions={"f"})  # "If $f$ is one-to-one": the name alone is read
    assert s.residue is None and s.functions == ("f",)
    # a declared function letter without its argument inside an expression is named, never multiplied
    s = T.read_span("m1", "2f + 1", decl=T.Declarations(functions=frozenset({"f"})))
    assert s.residue is not None and s.residue.construct == "function-in-expression"


def test_script_e_is_always_euler(drawer):
    d = draw(drawer, "6.10.6", 1)
    atoms = T.transcribe(d.question)
    assert atoms.math[0].text == "2ℯ^(2y) = 10"
    assert atoms.math[0].value == sp.Eq(2 * sp.exp(2 * y), 10)


def test_symbolic_constants_read_as_declared(drawer):
    """6.11.1 (W-56): `e` and `φ` are constants only where the lane declares them (`euler=yes`, `golden=yes`);
    undeclared, each is a letter. `π` is always pi; `ω` is always a letter (the generator gives it no value)."""
    phi = sp.Symbol("φ")
    s, d, atoms = span_of(drawer, "6.11.1", 5, "14 × 13φ", golden=True)
    assert d.answer == "182φ"
    assert s.python() == "14 * 13 * sympy.GoldenRatio" and s.value == 182 * sp.GoldenRatio
    assert [v.name for v in atoms.letters] == ["φ"]  # still the question's letter (vN), read as the constant
    s, _, _ = span_of(drawer, "6.11.1", 5, "14 × 13φ")
    assert s.python() == "14 * 13 * φ" and s.value == 182 * phi
    s, _, _ = span_of(drawer, "6.11.1", 7, "17φ − 2φ", golden=False)
    assert s.value == 15 * phi
    s, d, _ = span_of(drawer, "6.11.1", 1, "9e + 4e", euler=True)
    assert d.answer == "13e" and s.python() == "9 * sympy.E + 4 * sympy.E" and s.value == 13 * sp.E
    s, _, _ = span_of(drawer, "6.11.1", 1, "9e + 4e")
    assert s.value == 13 * sp.Symbol("e")
    s, _, _ = span_of(drawer, "6.11.1", 9, "6 × 4ω", euler=True, golden=True)
    assert s.value == 24 * sp.Symbol("ω")
    s, _, _ = span_of(drawer, "6.11.1", 2, "3π + 12π")
    assert s.python() == "3 * sympy.pi + 12 * sympy.pi"


def test_comma_run_number_reference_is_ambiguous(drawer):
    d = draw(drawer, "8.7", 1)
    atoms = T.transcribe(d.question)
    amb = [a for a in atoms.numbers if a.text == "369,800,881"]
    assert amb and amb[0].ambiguous
    with pytest.raises(T.Unreadable):
        atoms.ref(amb[0].ref)


# ---------------------------------------------------------------- references

def test_references_are_typed_and_one_based(drawer):
    d = draw(drawer, "2.27", 1)  # Work out $220 − −607$?
    atoms = T.transcribe(d.question)
    assert atoms.ref("m1").kind == "Expr"
    n1, n2 = atoms.ref("n1"), atoms.ref("n2")
    assert (n1.value, n1.type, n2.value, n2.python()) == (220, "Int", -607, "-607")  # n2 carries its unary minus
    d = draw(drawer, "4.4.1", 1)
    n1 = T.transcribe(d.question).ref("n1")
    assert n1.type == "Rational" and n1.value == sp.Rational(14, 5) and n1.python("fraction") == "Fraction('2.8')"
    d = draw(drawer, "5.8.2", 1)  # $ri = G$ for $r$
    atoms = T.transcribe(d.question)
    assert [atoms.ref(f"v{k}").name for k in (1, 2, 3, 4)] == ["r", "i", "G", "r"]
    with pytest.raises(T.UnknownReference):
        atoms.ref("m3")
    with pytest.raises(T.UnknownReference):
        atoms.ref("q1")


def test_structure_and_formula_references_reuse_the_v26_v27_readers(drawer):
    d = draw(drawer, "35.1", 1)  # L=[a,c], R=[c,d,e]
    atoms = T.transcribe(d.question)
    assert atoms.math == ()
    assert atoms.ref("d1").python() == "{'a', 'c'}" and atoms.ref("d1").python(ordered=True) == "['a', 'c']"
    d = draw(drawer, "34.3", 1)  # the 34.3 draw after ruling R-2 (W-R2, 2026-10-05)
    atoms = T.transcribe(d.question)
    assert atoms.ref("f1").text == "((Q^P)->((!Q&P)^!Q))"
    assert atoms.ref("f1").python() == "(Q != P) <= ((not Q and P) != (not Q))"  # lane_spec.formula_python


# ---------------------------------------------------------------- T-223: exactness

def _exact(v):
    return isinstance(v, (int, Fraction)) or (isinstance(v, sp.Basic) and not v.atoms(sp.Float))


def test_band4_decimal_draw_is_exact_in_both_styles(drawer):
    s, d, _ = span_of(drawer, "4.4.6", 1, "42.9 \\div 3.3")
    for style in ("sympy", "fraction"):
        out = run(s.python(style), s)
        assert _exact(out) and not isinstance(out, float)
        assert out == 13 == dsl_rational(d.answer)
    assert isinstance(run(s.python("fraction"), s), Fraction)
    s, d, _ = span_of(drawer, "4.1", 1, "10^{-2}")  # a Python int to a negative power is a float
    assert s.python() == "sympy.Integer(10) ** (-2)" and s.python("fraction") == "Fraction(10) ** (-2)"
    assert run(s.python(), s) == sp.Rational(1, 100) and run(s.python("fraction"), s) == Fraction(1, 100)


def test_band3_fraction_draw_is_exact_and_unreduced_in_the_print(drawer):
    s, d, _ = span_of(drawer, "3.1.1", 1, "18/92")
    assert s.python("fraction") == "Fraction(18, 92)"  # STYLE §4.3: the question's a/b, unreduced
    assert run(s.python("fraction"), s) == Fraction(9, 46) == dsl_rational(d.answer)
    s, d, _ = span_of(drawer, "2.4", 1, "60 ÷ 10")  # int ÷ int is exact, never true division
    assert s.python() == "sympy.Rational(60, 10)" and s.python("fraction") == "Fraction(60, 10)"


def test_fraction_style_refuses_letters_and_roots(drawer):
    s, _, _ = span_of(drawer, "5.3.1", 1, "−5x − 10 = −3,230")
    with pytest.raises(T.StyleError):
        s.python("fraction")
    s, _, _ = span_of(drawer, "6.11.2", 1, "\\sqrt[3]{40}")
    with pytest.raises(T.StyleError):
        s.python("fraction")


# ---------------------------------------------------------------- the checks of verify_span

def test_verify_catches_a_wrong_print(monkeypatch):
    s = T.read_span("m1", "82 − 18", verify=False)
    assert T.verify_span(s) == []
    real = T._Printer.py

    def swapped(self, node):  # a broken printer: subtraction printed as addition
        if node.kind == "sub":
            (a, _), (b, _) = real(self, node.args[0]), real(self, node.args[1])
            return ast.BinOp(left=a, op=ast.Add(), right=b), "int"
        return real(self, node)
    monkeypatch.setattr(T._Printer, "py", swapped)
    assert any("gives 100" in p for p in T.verify_span(s))


def test_verify_catches_a_float(monkeypatch):
    s = T.read_span("m1", "10^{-2}", verify=False)
    monkeypatch.setattr(T._Printer, "power", lambda self, b, e: (ast.BinOp(left=self.py(b)[0], op=ast.Pow(), right=self.py(e)[0]), "int"))
    assert any("float" in p for p in T.verify_span(s))


def test_verify_catches_a_non_canonical_print(monkeypatch):
    s = T.read_span("m1", "18 + 82", verify=False)
    monkeypatch.setattr(T, "python_of", lambda node, style="sympy": "18+82")
    assert any("not canonical" in p for p in T.verify_span(s))


def test_verify_catches_a_foreign_or_dropped_number():
    s = T.read_span("m1", "18 + 82", verify=False)
    bad = T.MathSpan(s.ref, "18 + 83", 0, 0, s.node, None, s.symbols, s.functions, s.superscripts, s.constants, s.letters)
    assert any(p.startswith("numbers:") for p in T.verify_span(bad))


def test_verify_catches_letters_that_differ_from_the_vn_reader():
    s = T.read_span("m1", "ri = G", verify=False)
    assert T.verify_span(s) == []
    bad = T.MathSpan(s.ref, s.text, 0, 0, s.node, None, s.symbols, s.functions, s.superscripts, s.constants, ("r", "G"))
    assert any(p.startswith("letters:") for p in T.verify_span(bad))


def test_keyword_letters_check_holds_before_and_after_the_vn_reader_skips_keywords(drawer, monkeypatch):
    # 6.12.5 writes `or` between two relations: the tokenizer reads a word, the vN reader (before S3-2D's LET
    # change) reads the letters o, r. The letters check must pass under both vN readers.
    import re

    from olympiad_data.tool_records import lane_spec as LS

    s, _, _ = span_of(drawer, "6.12.5", 1, "3y − 5 < −8 or 3y − 5 > 22")
    assert s.words == ("or",) and T.verify_span(s) == []
    real = LS.question_letters
    keyword = re.compile(r"(?<= )(?:or|and|mod)(?= )")  # the LET rule: a space-bounded keyword is a word

    def skipping(question):
        return real(re.sub(r"\$([^$]*)\$", lambda m: "$" + keyword.sub(lambda k: " " * len(k.group(0)), m.group(1)) + "$",
                           question))
    monkeypatch.setattr(LS, "question_letters", skipping)
    assert T._vn_reads_keywords_as_words() and skipping("$3y − 5 < −8 or 3y$") == ["y", "y"]
    assert T.verify_span(s) == []


# ---------------------------------------------------------------- T-222: the gate path, on one stage

def test_lexpr_parity_names_a_declared_reading_and_fails_any_other():
    s = T.read_span("m1", "h(n) = 2n − 6", decl=T.Declarations(functions=frozenset({"h"})))
    assert s.declared == ("functions",)
    assert T.lexpr_parity(s)[0] == "declared"  # lexpr reads h*n; the declaration is the only difference
    assert T.read_span("m1", "(100t^3 + 990t)/10t", decl=T.Declarations(divisor_product=True)).declared == ("divisor_product",)
    s = T.read_span("m1", "ri = G")
    assert T.lexpr_parity(s)[0] == "agree"
    wrong = T.MathSpan("m1", "ri = G", 0, 0, T.read_span("m1", "r + i = G").node)  # a misread tree
    assert T.lexpr_parity(wrong)[0] == "diverge"


def test_gate_stage_reads_band3_and_agrees_with_every_answer():
    out = T._gate_stage(("3.5", (1, 40)))
    assert out["verify_failed"] == [] and out["draw_errors"] == []
    assert out["answer"]["disagree"] == 0 and out["answer"]["agree"] == out["draws"] == 40
    assert out["lexpr"]["diverge"] == 0


def test_gate_detail_names_a_huge_value_by_its_size(drawer):
    """8.4 seed 246 wrote `$67,228^34^2$` before D-75 (2026-10-06; the product sign between `67,228^3` and `4^2` was
    lost), which reads as 67228^(34^2), past Python's 4300-digit str limit; the gate's detail names its size instead
    of crashing. The question is the pre-fix draw (answer 15); the live draw writes `67,228^{3}\\cdot4^{2}`."""
    atoms = T.transcribe("Compute the 7-adic valuation of $67,228^34^2$.")
    assert atoms.math[0].text == "67,228^34^2"
    live, d, _ = span_of(drawer, "8.4", 246, "67,228^{3}\\cdot4^{2}")
    assert d.answer == "15" and live.residue is None
    verdict, detail = T.answer_agreement(atoms, d.answer)
    assert verdict == "disagree" and detail == "67228 ** 34 ** 2 = <a rational of 18539 bits> vs 15"
    assert T._brief(sp.Integer(7)) == "7"


def test_every_span_kind_has_an_op_input_type():
    """A Python op lane resolves a span reference through `compile.atom_type`; a span kind it does not know would raise
    KeyError at admission (a crash, not a reject). W-TR's kinds need the `compile.py`/`printer.py` part of its patch."""
    from olympiad_data.tool_records.ops import compile as C

    a = T.transcribe("Over ${−1,0,1}$, compute $\\arg\\max x^2$. Let $x\\in{1,2}$ and $D=\\{z:x+y\\le1\\}$.")
    assert [(m.kind, C.atom_type(m).name) for m in a.math] == [
        ("FiniteSet", "FiniteSet"), ("Extremum", "Extremum"), ("Member", "Member"), ("SetBuilder", "SetBuilder")]
    assert set(T._KIND.values()) | {"Expr", "FiniteSet", "SetBuilder", "Member", "Extremum", "List", "Tuple"} <= set(C._SPAN_TYPES)
