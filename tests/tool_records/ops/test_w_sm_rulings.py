"""W-SM: the three maintainer rulings of 2026-10-05 on the op layer.

- Band 35: a search loop is legal in an op emitter that declares it (`Emitter.loop`; `compile.loop_problems` is
  the form, STYLE §4.3), and a yes/no verdict prints the real bool (`printer` type `Bool`). The band-35 ops
  themselves are tested in `test_discrete_ops.py`.
- 6.12.2 `decimal_center`: two decimal roots print as `print(c - r, c + r)` (`printer` type `Line`), and the
  comparator type `decimals` reads that line as a set of numerals, each with its scale (DESIGN-GUIDE N-114).
- 5.9.3: the generator writes π and φ as symbols; the π lanes are `eval_at` and the φ lane `solve_at`.

Every check here has a near miss that must fail (a wrong scale, a second loop, a branch inside the loop, ...).
"""
from __future__ import annotations

import contextlib
import io
from fractions import Fraction

import pytest

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import printer as PR
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import judge_every_variant, op_lane


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def run(body: str) -> str:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(body, "<record>", "exec"), {})  # noqa: S102  a compiled op program, no input
    return out.getvalue()


def reference(lane, question: str) -> str:
    """The lane's op reference oracle on a question, through the transcriber with the lane's declarations."""
    (op_line,) = lane.op_lines
    atoms = TR.transcribe(question, **lane.declarations())
    args = [R.Arg(OC.atom_type(atoms.ref(r)), None, atoms.ref(r), None) for r in op_line.refs()]
    return R.lookup(op_line.call[1]).reference(*args)


# ---------------------------------------------------------------- the search loop (STYLE §4.3, compile)

_STATE = ("V = {'a', 'b'}", "E = {('a', 'b')}", "seen = set()", "level = {min(V)}")
_BFS = "while level:\n    seen |= level\n    level = {w for u, w in E if u in level} - seen"


def test_a_declared_search_loop_compiles_and_an_undeclared_one_does_not():
    assert OC.statement_problems(_STATE + (_BFS,), "(len(E), seen == V)", loop=True) == []
    assert any("not an assignment to names" in p for p in OC.statement_problems(_STATE + (_BFS,), "(len(E), seen == V)"))


@pytest.mark.parametrize("loop,needle", [
    ("while level:\n    if level:\n        seen |= level\n    level = set()", "is not an assignment to one name"),
    ("while level:\n    seen |= level\n    break", "is not an assignment to one name"),
    ("while level:\n    seen |= level\n    level = set()\nelse:\n    seen = set()", "has no `else`"),
    ("while level:\n    fresh = level - seen\n    level = set()", "not state bound before the loop"),
    ("for u in sorted(V):\n    seen |= {u}", "is not a search loop"),
    ("for u in V:\n    u = 1", "not state bound before the loop"),
    ("while level:\n    seen |= level\n    seen |= level\n    seen |= level\n    level = set()", "one to three assignments"),
])
def test_a_search_loop_outside_the_form_is_refused(loop, needle):
    problems = OC.statement_problems(_STATE + (loop,), "(len(E), seen == V)", loop=True)
    assert any(needle in p for p in problems), problems


def test_a_second_search_loop_is_refused():
    problems = OC.statement_problems(_STATE + (_BFS, _BFS), "(len(E), seen == V)", loop=True)
    assert any("at most one search loop" in p for p in problems), problems


def test_an_emitter_that_writes_a_loop_without_declaring_it_is_an_emitter_statement_reject():
    good = R.lookup("graph_degrees_connected")
    undeclared = R.Emitter("BFS, loop not declared", good.python_emitters[0].build)
    try:
        R.register(lambda: R.Op("graph_bfs_undeclared", good.params, good.result_type, (undeclared,), good.comparator,
                                good.why, good.words, None, good.reference, module="test"))
        q = "Compute vertex degrees and decide connectivity. Data: V=[a,b,c], E=[(a,c),(b,c)]."
        with pytest.raises(OC.CompileError) as exc:
            OC.fill_variants(op_lane("x.1", "t", "type: record", "op: graph_bfs_undeclared(d1, d2)"), q)
        assert exc.value.code == "emitter_statement" and "not an assignment to names" in exc.value.detail
    finally:
        R.unregister("graph_bfs_undeclared")


# ---------------------------------------------------------------- the printer: Bool and Line


def test_a_bool_prints_as_it_is():
    assert PR.print_statement(PR.parse_type("Bool"), "set(f) == {'a'}") == "print(set(f) == {'a'})"
    assert PR.print_statement(PR.parse_type("Tuple[Dict[Str, Int], Bool]"), "({v: 1 for v in V}, seen == V)") \
        == "print(({v: 1 for v in sorted(V)}, seen == V))"


def test_a_line_prints_one_argument_per_numeral():
    t = PR.parse_type("Line[Decimal, Decimal]")
    assert PR.print_statement(t, "(Decimal('1.5') - Decimal('0.2'), Decimal('1.5') + Decimal('0.2'))") \
        == "print(Decimal('1.5') - Decimal('0.2'), Decimal('1.5') + Decimal('0.2'))"
    with pytest.raises(PR.PrinterError):
        PR.print_statement(t, "[Decimal('1.3'), Decimal('1.7')]")  # not a tuple display
    with pytest.raises(PR.PrinterError):
        PR.print_statement(t, "(Decimal('1.3'), Decimal('1.7'), Decimal('2'))")  # three values for two


@pytest.mark.parametrize("text", ["Line[Decimal]", "Line[Str, Str]", "Line[Expr, Int]", "Tuple[Line[Int, Int], Int]"])
def test_a_line_takes_two_or_more_numeral_types_and_is_never_nested(text):
    with pytest.raises((PR.TypeSyntaxError, PR.PrinterError)):
        PR.print_statement(PR.parse_type(text), "((1, 2), 3)")


# ---------------------------------------------------------------- the comparator type `decimals`

READ_6122 = r"x = $0 \text{ or } x = $1 => $0 $1"


def test_decimals_reads_the_dsl_pair_and_the_line_as_one_set():
    guess = C.read_guess(r"x = 1006.0 \text{ or } x = 830.4", "decimals", READ_6122)
    out = C.read_stdout("830.4 1006.0\n", "decimals")
    assert C.same(guess, out, "decimals") and C.same_form(guess, out, "decimals")
    neg = C.read_guess(r"x = 85.4 \text{ or } x = −28.4", "decimals", READ_6122)  # U+2212 folds to `-`
    assert C.same(neg, C.read_stdout("-28.4 85.4", "decimals"), "decimals")


@pytest.mark.parametrize("stdout", [
    "830.4 1006",      # a whole root without its place: the DSL writes 1006.0 (the scale is the answer's)
    "830.4 1006.00",   # a place too many
    "830.4 1005.9",    # another value
    "830.4 1006.0 1006.0",  # a third numeral
])
def test_decimals_refuses_another_numeral_or_scale(stdout):
    guess = C.read_guess(r"x = 1006.0 \text{ or } x = 830.4", "decimals", READ_6122)
    assert not C.same(guess, C.read_stdout(stdout, "decimals"), "decimals")


@pytest.mark.parametrize("stdout", ["830.4", "830.4  1006.0", "4152/5 5030/5", "(830.4, 1006.0)",
                                    "[Decimal('830.4'), Decimal('1006.0')]", "8.304E+2 1006.0"])
def test_decimals_does_not_read_one_value_a_double_space_a_fraction_or_a_repr(stdout):
    with pytest.raises(C.ValueError_):
        C.read_stdout(stdout, "decimals")


@pytest.mark.parametrize("read", [None, r"x = $0 \text{ or } x = $1 => {$0, $1}", r"x = $0 \text{ or } x = $1 => $0"])
def test_decimals_needs_a_read_line_whose_template_lists_every_capture(read):
    with pytest.raises(C.ValueError_):
        C.read_guess(r"x = 1006.0 \text{ or } x = 830.4", "decimals", read)


# ---------------------------------------------------------------- 6.12.2 decimal_abs_roots

LANE_6122 = ("type: decimals", f"read: {READ_6122}", "op: decimal_abs_roots(m1)")


def test_every_6_12_2_decimal_center_draw_is_admitted(drawer, ex):
    seeds = [s for s in range(1, 401) if drawer.draw_lane("6.12.2", "decimal_center", s) is not None]
    assert len(seeds) == 94
    judged = judge_every_variant(drawer, ex, op_lane("6.12.2", "decimal_center", *LANE_6122), "6.12.2",
                                 "decimal_center", seeds)
    assert [(j.seed, j.variants) for j in judged if not j.admitted] == []


@pytest.mark.parametrize("q,line", [
    ("$|x - 918.2| = 87.8$", "830.4 1006.0"),  # 6.12.2 seed 11: a whole root keeps its place
    ("$|x - 28.5| = 56.9$", "-28.4 85.4"),     # seed 106: a negative root
    ("$|x - 12.6| = 12.6$", "0.0 25.2"),       # a zero root prints at the operands' place
])
def test_decimal_abs_roots_reference_and_program_are_the_hand_value(q, line):
    question = f"Solve absolute-equation-decimal-center {q}"
    lane = op_lane("x.1", "t", *LANE_6122)
    (c,) = OC.fill_variants(lane, question)
    assert run(c.filled.body) == line + "\n"
    assert reference(lane, question) == line


@pytest.mark.parametrize("q,why", [
    ("$|x - 918.2| = 0.0$", "one root"),
    ("$|x - 918| = 87.8$", "decimal numerals"),
    ("$|2x - 918.2| = 87.8$", "decimal numerals"),
    ("$|x + 918.2| = 87.8$", "decimal numerals"),
])
def test_decimal_abs_roots_steps_aside_outside_its_shape(q, why):
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(op_lane("x.1", "t", *LANE_6122), f"Solve absolute-equation-decimal-center {q}")
    assert exc.value.code == "no_emitter" and why in exc.value.detail


# ---------------------------------------------------------------- 5.9.3: π and φ are symbols

PI_LANE = ("type: expr", "declare: euler=no", "op: eval_at(m1, m2)")
PHI_LANE = ("type: expr", "read: $0φ => $0 * GoldenRatio", "declare: golden=yes", "op: solve_at(m1, m2)")
LANES_593 = [("formula_pi_circle_area_boundary", PI_LANE), ("formula_pi_circumference_boundary", PI_LANE),
             ("formula_pi_cylinder_volume_large", PI_LANE), ("formula_pi_sphere_volume_fraction", PI_LANE),
             ("formula_constant_phi_boundary", PHI_LANE)]


@pytest.mark.parametrize("lane_name,lines", LANES_593, ids=[n for n, _ in LANES_593])
def test_every_5_9_3_record_lane_draw_is_admitted_and_states_no_constant_value(drawer, ex, lane_name, lines):
    seeds = [s for s in range(1, 401) if drawer.draw_lane("5.9.3", lane_name, s) is not None]
    judged = judge_every_variant(drawer, ex, op_lane("5.9.3", lane_name, *lines), "5.9.3", lane_name, seeds)
    assert len(judged) > 40 and [(j.seed, j.variants) for j in judged if not j.admitted] == []
    assert not any("π =" in j.question or "φ =" in j.question for j in judged)
    assert all(j.answer.endswith("π") or j.answer.endswith("φ") for j in judged)


def test_solve_at_reads_the_golden_ratio_and_solves_for_the_one_letter_left():
    q = "Compute the value of $U/L = φ$, $L = 100$?"
    bodies = [c.filled.body for c in OC.fill_variants(op_lane("x.1", "t", *PHI_LANE), q, "100φ")]
    assert bodies == [
        "import sympy\nU = sympy.symbols('U')\nprint(sympy.solve(sympy.Eq(U / 100, sympy.GoldenRatio), U)[0])",
        "import sympy\nU, L = sympy.symbols('U L')\nprint(sympy.solve(sympy.Eq(U / L, sympy.GoldenRatio).subs(L, 100), U)[0])",
    ]


@pytest.mark.parametrize("q,declare,why", [
    ("Compute the value of $U/L = φ$, $L = 100$?", "golden=no", "letters without a value"),  # φ a letter: two unknowns
    ("Compute the value of $U/L = φ$, $L = 0$?", "golden=yes", "value is 0"),
    ("Compute the value of $U^2/L = φ$, $L = 100$?", "golden=yes", "not linear"),
    ("Compute the value of $U/L = φ$, $W = 100$?", "golden=yes", "does not hold"),
])
def test_solve_at_steps_aside_outside_its_shape(q, declare, why):
    lane = op_lane("x.1", "t", "type: expr", f"declare: {declare}", "op: solve_at(m1, m2)")
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, q)
    assert exc.value.code == "no_emitter" and why in exc.value.detail


def test_the_phi_read_is_not_a_bare_number():
    """`100φ` reads as 100·φ; the old answer 162 (= 100 · 1.62) no longer compares equal to the new print."""
    g = C.read_guess("100φ", "expr", "$0φ => $0 * GoldenRatio")
    assert C.same_form(g, C.read_stdout("100*GoldenRatio", "expr"), "expr")
    assert not C.same(g, C.read_stdout("162", "expr"), "expr")


def test_emit_routes_a_5_9_3_draw_through_the_op_compiler(drawer):
    d = drawer.draw_lane("5.9.3", "formula_pi_circumference_boundary", 1)
    assert d.question == "Work out $G = 2πp$, $p = 99$?" and d.answer == "198π"
    out = E.emit(op_lane("5.9.3", "formula_pi_circumference_boundary", *PI_LANE), d.question, E.guess_of(d.answer),
                 LS.DrawKey("5.9.3", "formula_pi_circumference_boundary", 1))
    assert "sympy.pi" in out.body and "3.14" not in out.body and run(out.body) == "198*pi\n"


def test_solve_at_reference_is_the_hand_value():
    lane = op_lane("x.1", "t", *PHI_LANE)
    assert reference(lane, "Compute the value of $U/L = φ$, $L = 100$?") == "100*GoldenRatio"
    assert reference(lane, "Determine $B/v = φ$, $v = 99$?") == "99*GoldenRatio"


@pytest.mark.parametrize("coef,text,stdout", [
    (1, "π", "pi"), (100, "100π", "100*pi"), (10000, "10,000π", "10000*pi"),
    (Fraction(32, 3), "32π/3", "32*pi/3"), (Fraction(1, 3), "π/3", "pi/3"), (Fraction(4000, 3), "4,000π/3", "4000*pi/3"),
])
def test_the_generator_writes_an_exact_multiple_of_pi_that_the_comparator_reads(coef, text, stdout):
    """`_coef_symbol` (5.9.3): no seed of 1-400 draws a fractional coefficient today (r is a multiple of 3 in the
    sphere lane), so the fraction branch is pinned here; the DSL text must read as the program's print."""
    from olympiad_data.generators.algebra.formula_substitution import _coef_symbol

    assert _coef_symbol(coef, "π") == text
    g = C.read_guess(text, "expr", None)
    assert C.same_form(g, C.read_stdout(stdout, "expr"), "expr")
    assert not C.same(g, C.read_stdout(f"({stdout})*2", "expr"), "expr")
