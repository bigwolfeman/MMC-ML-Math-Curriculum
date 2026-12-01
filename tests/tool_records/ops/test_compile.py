"""The op compiler (Spec 03 T-242): an `op:` lane compiles real draws of the
training path into programs that admission's own judge accepts against the
real DSL answer, and every failure is a named reject code.

The three seed ops, one per op family: `expand` (6.2.1 foil_basic, the
largest call pattern), `solve_for` over an `Eq` (5.2.1, the canonical
`sympy.solve(sympy.Eq(lhs, rhs), x)`), `set_ops` over two structures (35.1).
The lane blocks are built here (no family file migrates in this wave).
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.admission import judge_python, judge_response
from olympiad_data.core.record_format import response_of_stdout
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.pyexec import PyExecutor


def op_lane(stage: str, lane: str, *lines: str) -> LS.Lane:
    ln = LS.parse_lane(None, 1, "\n".join([f"stage: {stage}", f"lane: {lane}", "tool: python", *lines, "---"]))
    assert ln.errors == [], ln.errors
    return ln


EXPAND = ("6.2.1", "foil_basic", ("type: expr", "op: expand(m1)"))
SOLVE = ("5.2.1", "one_addsub_sm_x_plus", ("type: int", "op: solve_for(m1, v1)"))
SETS = ("35.1", "set_operations", ("type: record", "read: union=[$0];intersection=[$1];difference=[$2] => ([$0], [$1], [$2])",
                                   "op: set_ops(d1, d2)"))


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def first_draws(drawer, stage: str, lane: str, k: int) -> list:
    out = []
    for seed in range(1, 400):
        d = drawer.draw_lane(stage, lane, seed)
        if d is not None:
            out.append(d)
        if len(out) == k:
            return out
    raise AssertionError(f"{stage} {lane}: fewer than {k} draws in seeds 1-399")


def run_judged(ex, em: E.Emitted, d) -> tuple:
    r = ex.run_many([em.body])[0]
    res = {"rc": r.rc, "out": r.out, "err": r.err, "exc": r.exc}
    code, detail = judge_python(res, d, em.typing)
    return code, detail, res


@pytest.mark.parametrize("spec", [EXPAND, SOLVE, SETS], ids=["expand", "solve_for", "set_ops"])
def test_real_draws_compile_and_admission_judges_them_right(drawer, ex, spec):
    stage, lane_name, lines = spec
    lane = op_lane(stage, lane_name, *lines)
    for d in first_draws(drawer, stage, lane_name, 5):
        key = LS.DrawKey(stage, d.lane, d.seed)
        em = E.emit(lane, d.question, E.guess_of(d.answer), key)
        code, detail, res = run_judged(ex, em, d)
        assert code is None, (d.seed, d.question, em.body, detail)
        row = {"question": d.question, "tool": "python", "body": em.body, "response": response_of_stdout(res["out"])}
        assert judge_response(row, res) == (None, "")


def test_expand_program_is_the_template_lanes_program(drawer):
    """6.2.1 seed 1: the op lane writes, byte for byte, the program the
    family file's template lane admits (algebra-core.md, 6.2.1 seed 1)."""
    lane = op_lane("6.2.1", "foil_basic", *EXPAND[2])
    d = drawer.draw_lane("6.2.1", "foil_basic", 1)
    assert d.question == "Write $(x + 3)(x + 2)$ in standard polynomial form."
    c = OC.compile_lane(lane, d.question, E.guess_of(d.answer))
    assert c.filled.body == "import sympy\nx = sympy.symbols('x')\nprint(sympy.expand((x + 3) * (x + 2)))"
    assert c.typing == ("expr", None) and c.filled.variant == -1


def test_set_ops_program_is_the_35_1_lane_program(drawer):
    lane = op_lane("35.1", "set_operations", *SETS[2])
    d = drawer.draw_lane("35.1", "set_operations", 1)
    c = OC.fill_variants(lane, d.question, E.guess_of(d.answer))[0]
    assert c.filled.body == "L = {'a', 'c'}\nR = {'c', 'd', 'e'}\nprint((sorted(L | R), sorted(L & R), sorted(L - R)))"


def test_the_draw_key_picks_the_solve_for_variant(drawer):
    lane = op_lane("5.2.1", "one_addsub_sm_x_plus", *SOLVE[2])
    d = first_draws(drawer, "5.2.1", "one_addsub_sm_x_plus", 1)[0]
    variants = OC.fill_variants(lane, d.question, E.guess_of(d.answer))
    assert [c.filled.alt for c in variants] == [0, 1]
    assert "sympy.Eq(" in variants[0].filled.body and "sympy.Eq(" not in variants[1].filled.body
    with pytest.raises(OC.CompileError) as exc:
        OC.compile_lane(lane, d.question, E.guess_of(d.answer), None)
    assert exc.value.code == "no_draw_key"
    for seed in range(1, 12):
        key = LS.DrawKey("5.2.1", d.lane, seed)
        c = OC.compile_lane(lane, d.question, E.guess_of(d.answer), key)
        assert c.filled.alt == key.variant(2) and c.filled.body == variants[key.variant(2)].filled.body


def test_an_equation_equal_to_zero_consumes_the_zero():
    """`sympy.solve(lhs, x)` assumes `= 0`: the emitter says so (`consumed`).
    Here the `[0]` index also holds a 0, so L30 passes either way; the probe
    test below is the one where `consumed` decides."""
    lane = op_lane("x.1", "t", "op: solve_for(m1, v1)")
    q = "Solve $3x − 12 = 0$ for $x$."
    bodies = {c.filled.body: c.consumed for c in OC.fill_variants(lane, q, "4")}
    assert bodies == {"import sympy\nx = sympy.symbols('x')\nprint(sympy.solve(sympy.Eq(3 * x - 12, 0), x)[0])": frozenset(),
                      "import sympy\nx = sympy.symbols('x')\nprint(sympy.solve(3 * x - 12, x)[0])": frozenset({"0"})}
    for seed in range(1, 9):
        E.emit(lane, q, "4", LS.DrawKey("x.1", "t", seed))


@pytest.mark.parametrize("op_line,question,code", [
    ("expand(m3)", "Expand $(x + 1)(x + 2)$.", "unresolved_reference"),
    ("set_ops(d1, d2)", "Expand $(x + 1)(x + 2)$.", "unresolved_reference"),
    ("expand(m1)", "Solve $3x + 7 = 22$.", "op_arg_type"),
    ("solve_for(m1, v1)", "Expand $(x + 1)(x + 2)$.", "op_arg_type"),
    ("expnad(m1)", "Expand $(x + 1)(x + 2)$.", "unknown_op"),
    ("expand(m1, m1)", "Expand $(x + 1)(x + 2)$.", "op_arity"),
    ("expand(m1)", "Expand $\\log(x)$.", "unreadable_span"),
    ("set_ops(d1, d1)", "Use L=[a,c], R=[c,d].", "ungrounded_structure"),
    ("solve_for(m1, v2)", "Solve $3x + 7 = 22$ for $y$... or $x$.", "no_emitter"),
])
def test_compile_failures_are_named_reject_codes(op_line, question, code):
    lane = op_lane("x.1", "t", "type: expr", f"op: {op_line}")
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, question, "0", LS.DrawKey("x.1", "t", 1))
    assert exc.value.code == code, exc.value


def test_no_op_line_selects_is_unbound_template():
    lane = op_lane("x.1", "t", "type: expr", "op: search('cube', q) => expand(m1)")
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, "Expand $(x + 1)(x + 2)$.", "0")
    assert exc.value.code == "unbound_template"


def test_an_emitter_that_prints_is_refused():
    try:
        @R.register
        def probe_prints() -> R.Op:
            return R.Op("probe_prints", (("e", R.T("Expr")),), R.T("Expr"),
                        (R.Emitter("print", lambda e: R.Prog((), f"print({e.py})")),), "expr",
                        "a broken op; asked by `probe`", ("probe",))

        lane = op_lane("x.1", "t", "op: probe_prints(m1)")
        with pytest.raises(OC.CompileError) as exc:
            OC.compile_lane(lane, "Expand $(x + 1)$.", "x + 1")
        assert exc.value.code == "emitter_prints"
    finally:
        R.unregister("probe_prints")


def test_a_name_that_is_no_question_letter_is_ungrounded():
    try:
        @R.register
        def probe_name() -> R.Op:
            return R.Op("probe_name", (("e", R.T("Expr")),), R.T("Expr"),
                        (R.Emitter("y", lambda e: R.Prog((), f"{e.py} + y")),), "expr",
                        "a broken op; asked by `probe`", ("probe",))

        lane = op_lane("x.1", "t", "op: probe_name(m1)")
        with pytest.raises(OC.CompileError) as exc:
            OC.compile_lane(lane, "Expand $(x + 1)$.", "x + 1")
        assert exc.value.code == "ungrounded_name" and "'y'" in exc.value.detail
    finally:
        R.unregister("probe_name")


def test_structure_names_come_from_the_question():
    lane = op_lane("x.1", "t", "op: set_ops(d1, d2)")
    body = OC.fill_variants(lane, "Given A=[a,b] and B: [b,c], combine.")[0].filled.body
    assert body.split("\n")[:2] == ["A = {'a', 'b'}", "B = {'b', 'c'}"]
    body = OC.fill_variants(lane, "Here x=[a,b] and $x$ is a letter, S={b,c}.")[0].filled.body
    assert body.split("\n")[:2] == ["L = {'a', 'b'}", "S = {'b', 'c'}"]  # `x` is a question letter: the fixed name


def test_static_problems_of_an_op_lane():
    ok = op_lane("x.1", "t", "op: solve_for(m1, v1)")
    assert OC.static_problems(ok) == []
    bad = op_lane("x.1", "t", "op: solve_for(v1, m1)", )
    assert any("takes Eq, got Symbol" in p for p in OC.static_problems(bad))
    assert any("no op named 'expnad'" in p for p in OC.static_problems(op_lane("x.1", "t", "op: expnad(m1)")))
    assert any("takes 2 argument(s), got 1" in p for p in OC.static_problems(op_lane("x.1", "t", "op: solve_for(m1)")))
    assert any("takes Expr, got Formula" in p for p in OC.static_problems(op_lane("x.1", "t", "op: expand(f1)")))


@pytest.mark.parametrize("lines,result,why", [
    (("for k in range(3):\n    pass",), "e", "not an assignment to names"),
    (("s = e",), "s + 1", "read 1 time(s)"),
    (("s = e", "s = e + 1"), "s * s", "bound twice"),
    (("a, b = (e, e)",), "a", "'b' is read 0 time(s)"),
])
def test_emitter_statements_are_straight_line_and_read_twice(lines, result, why):
    """STYLE §4.3 (L23, L28) holds by construction: the compiler refuses an
    emitter that loops, binds a name read once, or binds a name twice."""
    assert any(why in p for p in OC.statement_problems(lines, result))
    assert OC.statement_problems(("L = {1}", "R = {2}"), "(L | R, L & R, L - R)") == []
    assert OC.statement_problems(("x, y, g = sympy.gcdex(a, b)",), "(x, y, g)") == []
    try:
        @R.register
        def probe_loop() -> R.Op:
            return R.Op("probe_loop", (("e", R.T("Expr")),), R.T("Expr"),
                        (R.Emitter("bound once", lambda e: R.Prog((f"s = {e.py}",), "s + 1")),), "expr",
                        "a broken op; asked by `probe`", ("probe",))

        with pytest.raises(OC.CompileError) as exc:
            OC.compile_lane(op_lane("x.1", "t", "op: probe_loop(m1)"), "Expand $(x + 1)$.", None)
        assert exc.value.code == "emitter_statement"
    finally:
        R.unregister("probe_loop")


def test_every_transcriber_span_kind_is_a_type():
    """A span of any kind the transcriber reads has a registry type, so a
    type mismatch is `op_arg_type`, never a crash in `Type()`."""
    from olympiad_data.tool_records.ops import transcribe as TR

    kinds = set(TR._KIND.values()) | {"Eq", "Expr"}
    assert kinds <= set(OC._SPAN_TYPES)
    for k in kinds:
        OC.Type(OC._SPAN_TYPES[k])
    lane = op_lane("x.1", "t", "type: expr", "op: expand(m1)")
    with pytest.raises(E.EmitError) as exc:
        E.emit(lane, "Show $2 < x < 5$.", "0", LS.DrawKey("x.1", "t", 1))
    assert exc.value.code == "op_arg_type" and "Chain" in exc.value.detail


@pytest.mark.parametrize("consumed,code", [(("0",), None), ((), "ungrounded")])
def test_consumed_numbers_count_as_wording_for_their_variant(consumed, code):
    """An emitter whose program never writes the question's 0 (a solve that
    prints the list of roots): with `consumed=("0",)` the draw passes L30,
    without it the draw is an `ungrounded` reject."""
    def build(e, v):
        lhs, _ = e.sides
        return R.Prog((), f"sympy.solve({lhs}, {v.py})", consumed=consumed)

    try:
        @R.register
        def probe_roots() -> R.Op:
            return R.Op("probe_roots", (("e", R.T("Eq")), ("v", R.T("Symbol"))), R.T("List[Expr]"),
                        (R.Emitter("list", build),), "expr", "a probe op; asked by `probe`", ("probe",))

        lane = op_lane("x.1", "t", "type: expr", "op: probe_roots(m1, v1)")
        q = "Solve $3x − 12 = 0$ for $x$."
        if code is None:
            em = E.emit(lane, q, "[4]", LS.DrawKey("x.1", "t", 1))
            assert em.body.endswith("print(sympy.solve(3 * x - 12, x))")
        else:
            with pytest.raises(E.EmitError) as exc:
                E.emit(lane, q, "[4]", LS.DrawKey("x.1", "t", 1))
            assert exc.value.code == code and "question number 0" in exc.value.detail
    finally:
        R.unregister("probe_roots")


def test_solve_for_never_writes_a_double_minus():
    """5.7.2 seed 1 (ship hand-read): `$0.18x − 222 = −132$` has one variant,
    the Eq form, because the difference form would read `- -132`."""
    lane = op_lane("5.7.2", "dec_coeff_hundredths", "type: rational", "op: solve_for(m1, v1)")
    bodies = [c.filled.body for c in OC.fill_variants(lane, "Find the root of $0.18x − 222 = −132$?", "500")]
    assert bodies == ["import sympy\nx = sympy.symbols('x')\nprint(sympy.solve(sympy.Eq(sympy.Rational('0.18') * x - 222, -132), x)[0])"]
    assert not any("- -" in b for b in bodies)


def test_outcome_typing_defaults_to_the_ops_comparator_and_keeps_a_stated_one():
    """STYLE §8.5: an op lane's `type:` is optional. `OC.outcome_typing` is the
    one rule the linter's per-record typing (L67) reads (S3-PL, the 6.2 op lanes
    carry no `type:`): the selected op's comparator type without a `type:` line,
    the lane's own `type:`/`read:` with one; no selecting line is a CompileError."""
    q = "Expand $(x + 3)(x + 2)$."
    bare = op_lane("6.2.1", "foil_basic", "op: expand(m1)")
    assert LS.outcome_typing(bare, LS.VALUE_OUTCOME, "x^2 + 5x + 6") == (None, None)  # the template rule finds none
    assert OC.outcome_typing(bare, q, LS.VALUE_OUTCOME, "x^2 + 5x + 6") == ("expr", None)
    assert OC.outcome_typing(bare, q, LS.VALUE_OUTCOME, "x^2 + 5x + 6") == OC.compile_lane(bare, q, "x^2 + 5x + 6").typing
    stated = op_lane(*SETS[:2], *SETS[2])
    sq = "Compute the union, intersection, and difference of the finite sets. Here L=[a,c], R=[c,d,e]."
    guess = "union=[a,c,d,e];intersection=[c];difference=[a]"
    typ, read = OC.outcome_typing(stated, sq, LS.VALUE_OUTCOME, guess)
    assert typ == "record" and read is not None and read.startswith("union=[$0]")
    gated = op_lane("x.1", "t", "op: search('cube', q) => expand(m1)")
    with pytest.raises(OC.CompileError) as exc:
        OC.outcome_typing(gated, q, LS.VALUE_OUTCOME, "0")
    assert exc.value.code == "unbound_template"
