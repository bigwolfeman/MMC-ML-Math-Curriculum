"""The W-READ2 readings of the transcriber: `imaginary=yes`, the opt-in prose heads `prose=sequence` and
`prose=bare`, and a function's closed domain `on [a,b]` (module docstring of `ops/transcribe.py`).

Each rule is tested on live draws of the lane that needs it (keyed (stage, seed) at difficulty 1.0, generator 0;
`atom_of` first checks that the draw still writes the text, so a generator change fails loudly), with the reading
checked against the draw's DSL answer by an independent route, and on written questions for the cases no draw
reaches. Each declared rule is checked to change nothing without its declaration, and every rule to move no
m/n/v/d/f reference.

Each rule has a mutation in `mutate_transcribe.py` (M106 onward) that this file kills.
"""
from __future__ import annotations

import pytest
import sympy as sp

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import transcribe as T

I = sp.I
n, x, t = sp.symbols("n x t")


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def atom_of(drawer, stage, seed, text, **decl):
    """(the prose atom whose text is `text`, the draw, the atoms) of a live draw read with `decl`."""
    d = drawer.draw(stage, seed)
    atoms = T.transcribe(d.question, **decl)
    hits = [a for a in atoms.prose if a.text == text]
    assert hits, f"{stage} seed {seed} no longer writes {text!r}: {d.question!r}"
    return hits[0], d, atoms


def value(atom):
    return T.run_python(atom.python(), atom)


def constructs(question, **decl):
    return [a.residue.construct if a.residue else None for a in T.transcribe(question, **decl).prose]


def cx(answer: str):
    """A DSL complex answer `−3−4i` as a sympy number, by string surgery (not the transcriber)."""
    s = answer.replace("−", "-")
    k = max(s.rfind("+"), s.rfind("-"))
    return sp.Integer(s[:k]) + sp.Integer(s[k:-1]) * I


# ---------------------------------------------------------------- `imaginary=yes`


def test_declared_i_is_the_imaginary_unit_and_the_sign_between_the_parts_is_kept(drawer):
    z, d, atoms = atom_of(drawer, "49.1", 2, "−6−5i", imaginary=True)
    w = atoms.prose[1]
    assert (z.head, z.name, w.name) == ("value", "z", "w")
    assert z.python() == "-6 - 5 * sympy.I" and value(z) == -6 - 5 * I
    assert w.text == "0+1i" and w.python() == "0 + 1 * sympy.I"
    assert sp.expand(value(z) * value(w)) == cx(d.answer)  # 49.1 multiplies z by the unit w
    assert z.declared == ("imaginary",)


def test_the_readings_of_a_plus_bi_and_a_minus_bi_differ(drawer):
    plus, _, _ = atom_of(drawer, "49.1", 1, "−4+3i", imaginary=True)
    minus = T.read_prose("Inputs: z=−4−3i, w=0+1i.", T.Declarations(imaginary=True))[0]
    assert value(plus) == -4 + 3 * I and value(minus) == -4 - 3 * I


def test_rotate_then_scale_reads_z_and_k(drawer):
    z, d, atoms = atom_of(drawer, "49.6", 1, "−4+3i", imaginary=True)
    k = atoms.prose[1]
    assert (k.name, value(k)) == ("k", 2)
    assert sp.expand(value(k) * I * value(z)) == cx(d.answer)


def test_undeclared_i_is_a_letter_everywhere(drawer):
    d = drawer.draw("49.1", 1)
    assert constructs(d.question) == ["prose-letter", "prose-letter"]
    assert constructs(d.question, imaginary=False) == ["prose-letter", "prose-letter"]
    (m,) = T.transcribe("Let $3+2i$ be given.").math
    assert m.python() == "3 + 2 * i" and m.symbols == ("i",)
    (m,) = T.transcribe("Let $3+2i$ be given.", imaginary=True).math
    assert m.python() == "3 + 2 * sympy.I" and m.symbols == ()


def test_a_declared_unit_does_not_excuse_another_letter():
    assert constructs("Inputs: z=3+2j.", imaginary=True) == ["prose-letter"]
    assert constructs("Inputs: z=3x+2i.", imaginary=True) == ["prose-letter"]


# ---------------------------------------------------------------- `prose=sequence`


def test_a_declared_sequence_head_reads_the_quotient_in_its_index(drawer):
    s, d, _ = atom_of(drawer, "52.2", 1, "(3n+4)/(2n+2)", prose={"sequence"})
    assert (s.ref, s.head, s.name, s.variable) == ("e1", "sequence", "a", "n")
    assert value(s) == (3 * n + 4) / (2 * n + 2)
    assert sp.limit(value(s), n, sp.oo) == sp.Rational(d.answer)


def test_an_unwritten_coefficient_one_and_an_unwritten_constant_are_read(drawer):
    s, d, _ = atom_of(drawer, "52.2", 2, "(n+1)/(2n+6)", prose={"sequence"})
    assert value(s) == (n + 1) / (2 * n + 6) and sp.limit(value(s), n, sp.oo) == sp.Rational(d.answer)
    (s,) = T.read_prose("With a_n=(3n)/(n+6).", T.Declarations(prose=frozenset({"sequence"})))
    assert value(s) == 3 * n / (n + 6)


def test_undeclared_a_sequence_head_is_no_atom_and_moves_no_eN(drawer):
    assert T.transcribe(drawer.draw("52.2", 1).question).prose == ()
    q = drawer.draw("36.10", 1).question  # `Given a_n=n/(n+1), c=3/6.`: `c` stays e1 without the declaration
    assert [(a.ref, a.name) for a in T.transcribe(q).prose] == [("e1", "c")]
    assert [(a.ref, a.head) for a in T.transcribe(q, prose={"sequence"}).prose] == [("e1", "sequence"), ("e2", "value")]


def test_sequence_near_misses_and_undecided_runs():
    decl = {"prose": {"sequence"}}
    assert T.transcribe("With a_{n}=2n+1.", **decl).prose == ()  # a braced index is no head
    assert T.transcribe("With 2a_n=n, xa_n=n.", **decl).prose == ()  # a letter or digit before the name
    assert constructs("With a_a=3a.", **decl) == ["prose-head"]
    assert constructs("With a_n=a_{n−1}+1.", **decl) == ["subscript"]
    assert constructs("With a_n=n+k.", **decl) == ["prose-letter"]


# ---------------------------------------------------------------- `prose=bare`


def test_a_declared_bare_expression_reads_from_its_first_letter_power(drawer):
    s, d, atoms = atom_of(drawer, "44.6", 1, "x²+(−4)x+(3)", prose={"bare"})
    assert (s.ref, s.head, s.name, s.variable) == ("e1", "bare", "", "x")
    assert d.question[s.start:s.end] == s.text and d.question[s.end] == "."
    v = value(s)
    assert v == x**2 - 4 * x + 3
    p, q = v.coeff(x, 1), v.coeff(x, 0)
    assert v.subs(x, -p / 2) == q - p**2 / 4 == sp.Rational(d.answer.replace("−", "-"))  # the vertex value


def test_undeclared_a_bare_expression_is_no_atom(drawer):
    assert T.transcribe(drawer.draw("44.6", 1).question).prose == ()


def test_bare_near_misses():
    decl = {"prose": {"bare"}}
    assert T.transcribe("Given 2x²+3x.", **decl).prose == ()  # a numeral before the letter: no head
    assert T.transcribe("Given f(x²+1).", **decl).prose == ()  # inside a call's parentheses
    q = "Given x+x²."
    assert T.transcribe(q, **decl).prose[0].start == q.index("x²")  # only a letter written with a power starts one
    assert constructs("Given x²+y² mod 4.", **decl) == ["prose-word"]
    (s,) = T.read_prose("Given a x²+1.", T.Declarations(prose=frozenset({"bare"})))
    assert s.text == "x²+1"  # the article `a` is prose


# ---------------------------------------------------------------- a function's domain `on [a,b]`


def test_a_function_run_ending_in_a_closed_domain_reads_both(drawer):
    f, d, _ = atom_of(drawer, "45.4", 2, "−5t+(−4)")
    assert (f.head, f.name, f.variable) == ("function", "f", "t")
    assert d.question[f.end:].startswith(" on [−6,−3]")
    lo, hi = (T.run_python(e.python(), f) for e in f.domain)
    assert (lo, hi) == (-6, -3)
    v = value(f)
    best = max(v.subs(t, lo), v.subs(t, hi))
    end = "lo" if v.subs(t, lo) == best else "hi"
    assert d.answer.replace("−", "-") == f"{best}@{end}"


@pytest.mark.parametrize("question", [
    "Setup: f(x)=x²−12 on [a,4].",                 # an end with a letter
    "Setup: f(x)=(x-c)^2+k on [lo,hi] for c=-1.",  # text after the `]`
    "Setup: f(x)=x on [1,2,3].",                   # not a pair
])
def test_a_run_the_domain_rule_does_not_decide_stays_as_it_was(question):
    assert constructs(question) == ["prose-word"]
    assert T.transcribe(question).prose[0].domain == ()


def test_two_functions_with_domains_are_two_references():
    f, g = T.read_prose("Let f(x)=x^2 on [0,1]; g(x)=2x on [1,3].")
    assert (f.text, g.text) == ("x^2", "2x")
    assert [e.python() for e in f.domain + g.domain] == ["0", "1", "1", "3"]


# ---------------------------------------------------------------- declarations and other references


def test_parse_declare_reads_the_new_keys():
    assert LS.parse_declare("imaginary=yes prose=sequence,bare") == {"imaginary": True,
                                                                      "prose": frozenset({"sequence", "bare"})}
    for bad in ("prose=word", "prose=sequence,sequence", "prose=", "imaginary=maybe"):
        with pytest.raises(LS.OpLineError):
            LS.parse_declare(bad)
    with pytest.raises(ValueError):
        T.Declarations(prose=frozenset({"word"}))


@pytest.mark.parametrize("stage,seed,decl", [("49.1", 1, {"imaginary": True}), ("49.6", 3, {"imaginary": True}),
                                             ("52.2", 2, {"prose": {"sequence"}}), ("44.6", 4, {"prose": {"bare"}}),
                                             ("45.4", 5, {}), ("36.10", 1, {"prose": {"sequence"}})])
def test_no_rule_moves_another_reference(drawer, stage, seed, decl):
    """R3 in miniature: a declaration changes only the eN list (the corpus diff is W-READ2's r3 tool)."""
    q = drawer.draw(stage, seed).question
    on, off = T.transcribe(q, **decl), T.transcribe(q)
    assert (on.math, on.numbers, on.letters, on.structures, on.formulas) == (
        off.math, off.numbers, off.letters, off.structures, off.formulas)


def test_the_new_readings_are_verified_spans(drawer):
    for stage, seed, text, decl in (("49.1", 1, "−4+3i", {"imaginary": True}),
                                    ("52.2", 1, "(3n+4)/(2n+2)", {"prose": {"sequence"}}),
                                    ("44.6", 1, "x²+(−4)x+(3)", {"prose": {"bare"}}), ("45.4", 1, "−3t+(4)", {})):
        s, _, _ = atom_of(drawer, stage, seed, text, **decl)
        assert T.verify_span(s) == [], (stage, text)
