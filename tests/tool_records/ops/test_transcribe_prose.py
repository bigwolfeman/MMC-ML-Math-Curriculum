"""The prose-expression reference `eN` of the transcriber (W-READ; `transcribe.read_prose`).

Band 36 writes its data in prose (`Inputs: p(x)=-8x^2 - 6x - 1.`), with no `$...$` span. Each test states one rule
of the module docstring's "Prose expressions" section: a head the text writes starts the expression, the text ends
it, the `mN` parser reads it (a binary minus signed, an unwritten coefficient 1 read, a double sign as written), and
every span the text does not decide is residue with a named construct, never a guess. Live draws are keyed
(stage, seed) at difficulty 1.0 (generator 0); `prose_of` first checks that the draw still writes the text, so a
generator change fails loudly. The questions written here test a rule no band-36 draw reaches (a word, a thousands
comma, a `$` inside the run).

Each rule has a mutation in `mutate_transcribe.py` (M83 onward) that this file kills.
"""
from __future__ import annotations

import ast

import pytest
import sympy as sp

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import transcribe as T

x = sp.Symbol("x")


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def prose_of(drawer, stage, seed, text):
    """(ProseSpan of `text`, draw, atoms) in the live draw; fails if the draw no longer writes it."""
    d = drawer.draw(stage, seed)
    atoms = T.transcribe(d.question)
    spans = [s for s in atoms.prose if s.text == text]
    assert spans, f"{stage} seed {seed} no longer writes the prose expression {text!r}: {d.question!r}"
    return spans[0], d, atoms


def value(span):
    return T.run_python(span.python(), span)


def residue(question):
    """The construct of every prose atom of `question` (None for a read atom)."""
    return [s.residue.construct if s.residue else None for s in T.transcribe(question).prose]


# ---------------------------------------------------------------- heads and the end rule, on live draws


def test_a_function_head_reads_the_body_with_every_binary_minus_signed(drawer):
    s, d, atoms = prose_of(drawer, "36.3", 1, "-8x^2 - 6x - 1")
    assert (s.ref, s.head, s.name, s.variable) == ("e1", "function", "p", "x")
    assert s.python() == "-8 * x ** 2 - 6 * x - 1"
    assert value(s) == -8 * x**2 - 6 * x - 1
    assert d.question[s.start:s.end] == s.text and d.question[s.end] == "."  # the sentence end ends it
    # the DSL answer is the derivative of exactly this value: the reading is the question's polynomial
    assert sp.diff(value(s), x) == C.read_guess(d.answer, "expr", None)
    assert [n.text for n in atoms.numbers] == ["8", "2", "6", "1"]  # nN unchanged: still unsigned after a binary minus


def test_an_unwritten_coefficient_one_is_read(drawer):
    s, d, _ = prose_of(drawer, "36.3", 6, "x^2 - x + 6")
    assert s.python() == "x ** 2 - x + 6" and value(s) == x**2 - x + 6
    assert sp.diff(value(s), x) == C.read_guess(d.answer, "expr", None)


def test_a_comma_and_space_ends_a_head_and_value_heads_follow(drawer):
    s, d, atoms = prose_of(drawer, "36.1", 1, "2x^2 - x - 7")
    assert [(a.ref, a.head, a.name, a.text) for a in atoms.prose] == [
        ("e1", "function", "p", "2x^2 - x - 7"), ("e2", "value", "x0", "3"), ("e3", "value", "h", "2")]
    p, x0, h = value(atoms.prose[0]), value(atoms.prose[1]), value(atoms.prose[2])
    assert (p.subs(x, x0 + h) - p.subs(x, x0)) / h == int(d.answer) == 15


def test_two_function_heads_are_two_references(drawer):
    _, d, atoms = prose_of(drawer, "36.4", 1, "5x - 7")
    f, g = atoms.prose
    assert (f.name, g.name, f.variable, g.variable) == ("f", "g", "x", "x")
    assert sp.expand(sp.diff(value(f) * value(g), x)) == C.read_guess(d.answer, "expr", None)


def test_a_negative_value_head_keeps_its_sign(drawer):
    _, _, atoms = prose_of(drawer, "36.1", 2, "2x^2 - 7x - 8")
    assert [(a.name, a.python()) for a in atoms.prose[1:]] == [("x0", "-2"), ("h", "1")]


def test_a_definite_integral_reads_its_integrand_variable_and_bounds(drawer):
    s, d, _ = prose_of(drawer, "36.9", 3, "8x + 2")
    assert (s.head, s.name, s.variable) == ("integral", "", "x")
    assert [b.python() for b in s.bounds] == ["-3", "-2"]
    a, b = (T.run_python(t.python(), s) for t in s.bounds)
    assert sp.integrate(value(s), (x, a, b)) == int(d.answer) == -18


def test_a_fraction_value_and_a_greek_name_are_values(drawer):
    _, _, atoms = prose_of(drawer, "36.12", 1, "-8x")
    assert [(a.head, a.name) for a in atoms.prose] == [("function", "f"), ("value", "ε")]
    assert value(atoms.prose[1]) == sp.Rational(1, 5)
    _, _, atoms = prose_of(drawer, "36.10", 1, "3/6")
    assert [(a.name, a.python()) for a in atoms.prose] == [("c", "sympy.Rational(3, 6)")]  # `a_n=` is no head


def test_a_bracket_value_is_a_structure_not_a_prose_expression(drawer):
    _, _, atoms = prose_of(drawer, "36.7", 1, "2x^2 - x - 7")
    assert [a.name for a in atoms.prose] == ["p"] and atoms.structures[0].text.startswith("[")
    # a one-letter name before a bracket is a value head that the structure rule refuses: `dN` reads it
    assert T.read_prose("Data: S={1,2}, L=[a,c], t=(1,2), U=\\{3\\}.") == ()
    assert [d.text for d in T.transcribe("Data: S={1,2}, L=[1,3].").structures] == ["{1,2}", "[1,3]"]


def test_near_misses_of_a_head_give_no_atom(drawer):
    for stage, seed in (("36.2", 1), ("36.8", 1)):  # `lim_{x→6} (...)`, `∫p dx`: no head; 36.8 has p(x)= only
        d = drawer.draw(stage, seed)
        names = [a.name for a in T.transcribe(d.question).prose]
        assert names == ([] if stage == "36.2" else ["p"]), (stage, d.question)
    assert T.read_prose("Let 2p(x)=x+1, a_p(x)=2, p′(x)=3x.") == ()
    assert T.read_prose("Check x==3 and y<=2 and z>=1 and w!=0.") == ()
    assert T.read_prose("Evaluate ∫_{0}^{4} (2x - 1) now.") == ()  # no `dx`: not the whole head


# ---------------------------------------------------------------- the reading rules, on written questions


def test_a_double_sign_reads_as_written():
    (s,) = T.read_prose("Data: p(x)=x^2−-11x+-25.")
    assert s.python() == "x ** 2 - -11 * x + -25"
    assert value(s) == x**2 + 11 * x - 25


def test_a_decimal_point_does_not_end_the_expression():
    (s,) = T.read_prose("Data: h=0.5.")
    assert s.text == "0.5" and value(s) == sp.Rational(1, 2)


def test_a_closing_bracket_opened_before_the_head_ends_it():
    (s,) = T.read_prose("Use (x0=3) here.")
    assert (s.name, s.text) == ("x0", "3")


def test_heads_inside_math_spans_are_not_prose():
    assert T.read_prose("Let $p(x)=x^2 + 1$ and $h=2$.") == ()


@pytest.mark.parametrize("question,construct", [
    ("Data: p(x)=2x - 7 dollars.", "prose-word"),          # a word, or a product the prose does not mark
    ("Data: y=2x+1.", "prose-letter"),                     # a value has no variable: `x` may be prose
    ("Data: p(x)=2t + 1.", "prose-letter"),                # a letter that is not the head's variable
    ("Data: p(x)=x<3.", "prose-not-expression"),           # a relation is no expression
    ("Data: p(x)=.", "prose-empty"),
    ("Data: x(x)=2x.", "prose-head"),                      # a function named by its variable
    ("Data: x0=1,000, h=2.", "prose-end"),                 # a thousands mark, a list or an end: undecided
    ("Data: p(x)=2x + $y$.", "prose-end"),                 # a `$` inside the run
    ("Data: ∫_{a}^{4} (2x) dx.", "prose-bound"),           # a bound with a letter
])
def test_what_the_text_does_not_decide_is_residue(question, construct):
    assert residue(question)[0] == construct
    atoms = T.transcribe(question)
    with pytest.raises(T.Unreadable):
        atoms.ref("e1")
    assert atoms.prose_residue[0].construct == construct


def test_a_head_inside_an_expression_is_not_read_again():
    """`p(x)=2x + y=3.`: the function head's run is `2x + y=3`, an equation (residue); `y=3` inside it is no
    second atom."""
    assert residue("Data: p(x)=2x + y=3.") == ["prose-not-expression"]


def test_a_formula_value_is_an_fN_formula_not_a_prose_expression():
    atoms = T.transcribe("Decide whether φ=P&Q is satisfiable.")
    assert atoms.prose == () and len(atoms.formulas) == 1


# ---------------------------------------------------------------- references and verification


def test_e_references_are_one_based_in_question_order_and_typed(drawer):
    _, _, atoms = prose_of(drawer, "36.1", 1, "2x^2 - x - 7")
    assert atoms.ref("e2").name == "x0"
    with pytest.raises(T.UnknownReference):
        atoms.ref("e4")
    with pytest.raises(T.UnknownReference):
        atoms.ref("e0")
    assert LS.parse_op_line("derivative(e1)").refs() == ["e1"]


def test_a_prose_span_passes_verify_span_and_a_broken_print_is_residue(monkeypatch):
    (s,) = T.read_prose("Data: p(x)=-8x^2 - 6x - 1.")
    assert T.verify_span(s) == []
    real = T._Printer.py

    def swapped(self, node):  # a broken printer: subtraction printed as addition
        if node.kind == "sub":
            (a, _), (b, _) = real(self, node.args[0]), real(self, node.args[1])
            return ast.BinOp(left=a, op=ast.Add(), right=b), "int"
        return real(self, node)
    monkeypatch.setattr(T._Printer, "py", swapped)
    assert residue("Data: p(x)=-8x^2 - 6x - 1.") == ["verify-failed"]


def test_the_prose_reader_moves_no_other_reference(drawer, monkeypatch):
    """R3 in miniature (the corpus diff is `ignored/spec03/w-read/tools/r3_diff.py`): with the prose reader
    switched off, every other list of the draw is the same, on band-36 draws and on draws of other bands."""
    keys = [("36.1", 1), ("36.4", 1), ("36.7", 1), ("36.9", 1), ("36.13", 1), ("6.17.1", 1), ("16.1", 1), ("34.3", 1)]
    questions = [drawer.draw(stage, seed).question for stage, seed in keys]
    on = [T.transcribe(q) for q in questions]
    monkeypatch.setattr(T, "read_prose", lambda *a, **k: ())
    off = [T.transcribe(q) for q in questions]
    assert [bool(a.prose) for a in on[:5]] == [True] * 5 and all(a.prose == () for a in off)
    for a, b in zip(on, off):
        assert (a.math, a.numbers, a.letters, a.structures, a.formulas) == (b.math, b.numbers, b.letters,
                                                                         b.structures, b.formulas)
