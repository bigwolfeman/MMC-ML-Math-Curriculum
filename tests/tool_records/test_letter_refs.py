"""Letter slots (STYLE v2.3 §8.4.3): a `%k` template slot bound to `vN`, the
N-th letter of the question's `$...$` spans, repeats counted.

Each test states the contract it guards: the letter reader reads the letters
the question writes and nothing else, a bind line maps letter slots to letter
refs only, the fill names every symbol by the question's own letter and fails
loudly when the question lacks one, the emitter rejects a program whose symbol
the question does not write (L93), and the `lexpr` comparator reads a DSL
product of letters as a product and an equation side by side.
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.pyexec import PyExecutor

SOLVE_LANE = """stage: 5.8.1
lane: literal_add_target_left literal_sub_minuend
tool: python
type: lexpr
bind: %1=v1 %2=v2 %3=v3 %4=v4 @1=o1
---
import sympy
%1, %2, %3 = sympy.symbols('%1 %2 %3')
print(sympy.solve(sympy.Eq(%1 @1 %2, %3), %4)[0])"""

# A template without letter slots and a lane-fixed symbol name (STYLE §4.3 "else the lane block's fixed name").
FIXED_LANE = """stage: 5.8.1
lane: literal_add_target_left
tool: python
type: lexpr
bind: #1=s1
---
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x + #1, 0), x)[0])"""


def lane_block(text: str):
    lane = LS.parse_lane("test", 1, text)
    assert not lane.errors, lane.errors
    return lane


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(workers=2, timeout=5.0) as e:
        yield e


# ---------------------------------------------------------------- the letter reader

def test_letters_in_question_order_with_repeats():
    assert LS.question_letters("Find the root of $r + i = G$ for $r$?") == ["r", "i", "G", "r"]


def test_juxtaposed_letters_are_separate_letters():
    assert LS.question_letters("Solve $ri − G = p$ for $i$?") == ["r", "i", "G", "p", "i"]


def test_greek_letters_are_letters():
    assert LS.question_letters("Determine the value in $kν + H = e$ for $k$?") == ["k", "ν", "H", "e", "k"]
    assert LS.question_letters("$Ω + ω + ς$") == ["Ω", "ω", "ς"]


def test_a_function_name_is_a_letter():
    # `h(l + k)` in 5.8.5 is a product, so a call cannot be told from it: the lane block picks its letters.
    assert LS.question_letters("Determine all valid inputs for $G(x) = 5/(x + 99)$?") == ["G", "x", "x"]


def test_pi_latex_commands_text_groups_prose_and_subscript_digits_are_not_letters():
    q = r"Given a value, compute $l = πk²$, $k = 1, π = 3.14$ with $a_1 \times \text{area} + \Delta b$"
    assert LS.question_letters(q) == ["l", "k", "k", "a", "b"]


def test_question_without_math_spans_has_no_letters():
    assert LS.question_letters("Solve x + y = 3 for x.") == []


# ---------------------------------------------------------------- bind lines

@pytest.mark.parametrize("text", ["%1=q1", "%1=s2", "#1=v1", "@1=v1", "##1=v1", "%1=o1", "%1=v0"])
def test_letter_slots_take_letter_refs_only(text):
    with pytest.raises(LS.TemplateError):
        LS.parse_bind(text)


def test_letter_bind_parses():
    b = LS.parse_bind("search('for', q) => %1=v1 %2=v4 #1=s1 @1=o1")
    assert b.slots == {"%1": "v1", "%2": "v4", "#1": "s1", "@1": "o1"}


def test_template_slot_names_include_letter_slots():
    assert LS.template_slot_names("%1, %2 = sympy.symbols('%1 %2')\nprint(%1 @1 #3)") == {"%1", "%2", "@1", "#3"}


# ---------------------------------------------------------------- the fill

def test_fill_names_symbols_by_the_question_letters():
    lane = lane_block(SOLVE_LANE)
    f = LS.fill_record_body(lane, "Find the root of $r + i = G$ for $r$?", "G − i")
    assert f.body == "import sympy\nr, i, G = sympy.symbols('r i G')\nprint(sympy.solve(sympy.Eq(r + i, G), r)[0])"


def test_fill_with_greek_letters_and_a_repeated_target():
    lane = lane_block(SOLVE_LANE)
    f = LS.fill_record_body(lane, "Work out the solution to $λ − I = ω$ for $λ$?", "ω + I")
    assert f.body == "import sympy\nλ, I, ω = sympy.symbols('λ I ω')\nprint(sympy.solve(sympy.Eq(λ - I, ω), λ)[0])"


def test_a_missing_letter_is_a_fill_error_never_a_default():
    lane = lane_block(SOLVE_LANE)
    with pytest.raises(LS.FillError) as exc:
        LS.fill_record_body(lane, "Solve $r + i = G$?", "G − i")  # 3 letters, the bind line reads v4
    assert exc.value.code == "fill_error" and "3 letter(s)" in exc.value.detail


def test_lean_fill_refuses_letters_that_are_lean_syntax():
    for letter in "λΠΣ":
        with pytest.raises(LS.FillError):
            LS.letter_name_check(letter, "lean", "test")
    LS.letter_name_check("λ", "python", "test")  # a Python identifier


def test_a_letter_that_changes_under_nfkc_is_no_name():
    with pytest.raises(LS.FillError):
        LS.letter_name_check("µ", "python", "test")  # U+00B5 normalizes to U+03BC


def test_template_matching_reads_a_letter_slot():
    m = LS.match_template("print(%1 @1 %2)", "print(λ - I)", [], [])
    assert m is not None and m.slots == {"%1": "λ", "@1": "-", "%2": "I"}
    assert LS.match_template("print(%1 + %1)", "print(a + b)", [], []) is None  # the same slot twice is one letter


# ---------------------------------------------------------------- L93 and the emitter

def test_l93_names_must_be_question_letters():
    q = "Find the root of $r + i = G$ for $r$?"
    tmpl = LS.python_templates(lane_block(SOLVE_LANE).body)[0]
    body = "import sympy\nr, i, G = sympy.symbols('r i G')\nprint(sympy.solve(sympy.Eq(r + i, G), r)[0])"
    assert LS.symbol_name_problems(body, q, tmpl) == []
    assert LS.symbol_name_problems(body.replace("G", "W"), q, tmpl)


def test_l93_lane_fixed_name_passes_only_without_letter_slots():
    fixed_t = "import sympy\nt = sympy.symbols('t')\nprint(t)"
    assert LS.symbol_name_problems(fixed_t, "Solve in integers: $8x+9y=3$.", fixed_t) == []  # 8.6's parameter
    assert LS.symbol_name_problems("import sympy\nr, t = sympy.symbols('r t')\nprint(r + t)", "Take $r$.",
                                   "import sympy\n%1, t = sympy.symbols('%1 t')\nprint(%1 + t)")


def test_l93_a_letter_declared_twice_fails():
    assert LS.symbol_name_problems("import sympy\nr, r = sympy.symbols('r r')\nprint(r)", "Take $r + r$.",
                                   "import sympy\n%1, %2 = sympy.symbols('%1 %2')\nprint(%1)")


def test_emitter_rejects_a_letter_the_template_reads_as_two():
    # `$r + r = G$`: the template declares %1 and %2 as two symbols, the question writes one letter twice.
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane_block(SOLVE_LANE), "Solve $r + r = G$ for $r$?", "G/2")
    assert exc.value.code == "ungrounded_name" and "declared twice" in exc.value.detail


def test_emitter_rejects_a_fixed_name_beside_letter_slots():
    mixed = SOLVE_LANE.replace("%1, %2, %3 = sympy.symbols('%1 %2 %3')", "%1, %2, %3, x = sympy.symbols('%1 %2 %3 x')")
    mixed = mixed.replace("sympy.Eq(%1 @1 %2, %3)", "sympy.Eq(%1 @1 %2 + 0 * x, %3)")
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane_block(mixed), "Find the root of $r + i = G$ for $r$?", "G − i")
    assert exc.value.code == "ungrounded_name"


def test_a_lane_fixed_name_in_a_template_without_letter_slots_is_emitted():
    # STYLE §4.3: the lane block's fixed name for an object the question does not name (8.6's `t`).
    em = E.emit(lane_block(FIXED_LANE), "Solve $x + 5 = 0$ for $x$?", "−5")
    assert "sympy.symbols('x')" in em.body


def test_emitted_letter_program_prints_the_guess(ex):
    lane = lane_block(SOLVE_LANE)
    for q, guess in [("Find the root of $r + i = G$ for $r$?", "G − i"),
                     ("Work out the solution to $λ − I = ω$ for $λ$?", "ω + I"),
                     ("Solve for the unknown in $h − l = k$ for $h$?", "k + l")]:
        em = E.emit(lane, q, guess)
        res = ex.run(em.body)
        assert res.ok, res
        assert C.same(C.read_guess(guess, "lexpr", None), C.read_stdout(res.out, "lexpr"), "lexpr")


# ---------------------------------------------------------------- the lexpr comparator

@pytest.mark.parametrize("guess,out", [
    ("kl", "k*l"), ("ωI", "I*ω"), ("(λ + V)q", "q*(V + λ)"), ("−3ν", "-3*ν"), ("E/V", "E/V"),
    ("υ = −10r − 2", "Eq(υ, -10*r - 2)"), ("μ = −1/4e", "Eq(μ, -e/4)"), ("α = −5/3B + 30", "Eq(α, 30 - 5*B/3)"),
])
def test_lexpr_reads_dsl_products_and_equations(guess, out):
    assert C.same(C.read_guess(guess, "lexpr", None), C.read_stdout(out, "lexpr"), "lexpr")


@pytest.mark.parametrize("guess,out", [
    ("kl", "k*m"), ("υ = −10r − 2", "Eq(υ, -10*r + 2)"), ("υ = −10r − 2", "Eq(-10*r - 2, υ)"), ("υ = −10r − 2", "-10*r - 2"),
])
def test_lexpr_rejects_a_different_value_or_side_order(guess, out):
    assert not C.same(C.read_guess(guess, "lexpr", None), C.read_stdout(out, "lexpr"), "lexpr")


def test_lexpr_e_and_i_are_letters_not_constants():
    sp = C._sympy()
    assert C.read_guess("E + I", "lexpr", None) == sp.Symbol("E") + sp.Symbol("I")


@pytest.mark.parametrize("text", ["x2", "a = b = c", "√", "kl", "exp(1)"])
def test_lexpr_refuses_what_it_cannot_read(text):
    reader = C.read_stdout if text in {"kl", "exp(1)"} else (lambda t, typ: C.read_guess(t, typ, None))
    with pytest.raises(C.ValueError_):
        reader(text, "lexpr")


def test_lexpr_takes_no_read_line():
    with pytest.raises(C.ValueError_):
        C.read_guess("x = 3", "lexpr", "x = $0 => $0")
