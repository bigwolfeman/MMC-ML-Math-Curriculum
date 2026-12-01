"""The algebra ops (Spec 03 T-302, op-table.md §2.1) on real draws.

Each case is the lane block a migration would write for one real lane
(no family file migrates in this wave), and four real draws of it. Every
emitter variant of every draw must pass admission's own checks and judge
(`op_draws.judge_every_variant`). The pinned programs are the ship
hand-read's (S3-3A report). The `point` comparator read is tested here, on
real answers.
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import first_program, judge_every_variant, most_variants, op_lane

QUADRATIC = ("6.17.1", "quadratic_features", (
    "declare: functions=all",
    "op: search(r'axis of symmetry', q) => critical_x(m1)",
    "op: search(r'vertex', q) => vertex(m1)",
    "op: search(r'y-intercept', q) => y_intercept(m1)",
    "op: search(r'range', q) => function_range(m1)",
    "op: zeros(m1)",
))
RATIONAL = ("6.17.3", "rational_function_features", (
    "declare: functions=all divisor_product=yes",
    "op: search(r'vertical asymptote', q) => vertical_asymptotes(m1)",
    "op: search(r'domain restriction', q) => domain(m1)",
    "op: search(r'horizontal asymptote', q) => horizontal_asymptote(m1)",
    "op: hole(m1)",
))
VIETA = ("6.19.2", "vieta_root_transform", (
    "type: record",
    "read: s' = $0, p' = $1 => ($0, $1)",
    "read: $0 = 0 => $0",
    "op: search(r'monic quadratic', q) => poly_from_roots(v1, m2, m3)",
    "op: vieta_transform(m1, m2, m3, m4)",
))

RATIONALIZE = ("type: expr", "read: \\frac{$0($1-\\sqrt{$2})}{$3} => $0 * ($1 - sqrt($2)) / $3", "op: rationalize(m1)")

# (op, stage, lane, lane lines, seeds that ask this op). The lane's typing is the family file's where the op
# prints what the lane's template printed; a changed print states none (the op's comparator type).
CASES = [
    ("expand", "6.2.2", "foil_neg", ("type: expr", "declare: functions=none", "op: expand(m1)"), (1, 2, 3, 4)),
    ("expand", "6.2.3", "foil_general", ("type: expr", "declare: functions=none", "op: expand(m1)"), (1, 2, 3, 4)),
    ("expand", "6.2.4", "foil_special", ("type: expr", "declare: functions=none", "op: expand(m1)"), (1, 2, 4, 5)),
    ("expand", "6.1.4", "mono_mult_cubic", ("type: expr", "declare: functions=none", "op: expand(m1)"), (5, 6, 10, 17)),
    ("factor", "6.3.2", "factor_trinomial_pos", ("type: expr", "op: factor(m1)"), (1, 2, 3, 4)),
    ("cancel", "6.7.1", "diff_squares_cancel", ("type: expr", "op: cancel(m1)"), (2, 14, 28, 31)),
    ("divide", "6.4.2", "linear_div_negative_root", ("type: expr", "declare: functions=none", "op: divide(m1)"),
     (1, 3, 4, 8)),
    ("divide", "6.4.3", "higher_div_square", ("type: expr", "declare: functions=none", "op: divide(m1)"), (2, 6, 10, 14)),
    ("rationalize", "6.11.4", "conjugate_denominator", RATIONALIZE, (1, 2, 3, 4)),
    ("simplify", "6.10.1", "change_of_base", ("type: expr", "op: simplify(m1)"), (5, 6, 10, 17)),
    ("line_relation", "5.10.4", "parallel_positive", ("type: label", "op: line_relation(m1, m2)"), (2, 14, 28, 31)),
    ("line_point_slope", "5.10.3", "write_line_integer_positive",
     ("type: lexpr", "declare: pairs=tuple",  # `as $g = mu + b$` names y, m, x, b: x is the third letter
      "op: search(r'= m', q) => line_point_slope(m1, m2, v1, v3)", "op: line_point_slope(m1, m2, v1, v2)"),
     (2, 14, 28, 31)),
    ("critical_x", *QUADRATIC, (1, 3, 4, 8)),
    ("vertex", *QUADRATIC, (2, 14, 19, 28)),
    ("y_intercept", *QUADRATIC, (9, 11, 12, 24)),
    ("function_range", *QUADRATIC, (7, 13, 16, 23)),
    ("vertical_asymptotes", *RATIONAL, (2, 6, 10, 14)),
    ("domain", *RATIONAL, (5, 7, 13, 16)),
    ("horizontal_asymptote", *RATIONAL, (1, 3, 4, 8)),
    ("hole", *RATIONAL, (9, 11, 12, 17)),
    ("poly_from_roots", *VIETA, (1, 2, 6, 10)),
    ("vieta_transform", *VIETA, (3, 4, 5, 7)),
    ("compose_at", "6.14.1", "func_composition", ("type: int", "declare: functions=f,g", "op: compose_at(m1, m2, m3)"),
     (1, 2, 3, 4)),
    ("series_coeff", "15.14", "small_oracle", ("type: int", "op: series_coeff(m2, m1)"), (5, 7, 13, 23)),
    ("matmul", "32.4", "stage32_matrix_multiplication", ("type: matrix", "op: matmul(d1, d2)"), (2, 3, 4, 5)),
    ("rref", "32.6", "stage32_row_reduction", ("type: matrix", "op: rref(d1)"), (2, 3, 4, 5)),
    # W-B7: the band-7 op lanes, as written in band-07-algebra-strategy/strategy-bridge.md
    ("symmetric_value", "7.3", "symmetric_expression_7_3", (
        "op: search('has sum', q) => symmetric_value_sp(m4, m2, m3)",
        "op: search('the sum of', q) => symmetric_value_sp(m5, m3, m4)",
        "op: search('^Real numbers', q) => symmetric_value(m4, m2, m3)",
        "op: search('value of \\\\$[^$]*\\\\$ when', q) => symmetric_value(m1, m2, m3)",
        "op: symmetric_value(m3, m1, m2)",
    ), (2, 3, 5, 6)),
    ("symmetric_value_sp", "7.3", "symmetric_expression_7_3", (
        "op: search('has sum', q) => symmetric_value_sp(m4, m2, m3)",
        "op: search('the sum of', q) => symmetric_value_sp(m5, m3, m4)",
        "op: search('^Real numbers', q) => symmetric_value(m4, m2, m3)",
        "op: search('value of \\\\$[^$]*\\\\$ when', q) => symmetric_value(m1, m2, m3)",
        "op: symmetric_value(m3, m1, m2)",
    ), (1, 4, 8, 16)),
    ("root_image_equation", "7.4", "vieta_transform_7_4", (
        "declare: letters=z",
        "op: search('where \\\\$α,β\\\\$', q) => root_image_equation(m4, m1, m2)",
        "op: search('roots of \\\\$[^$]*\\\\$ are', q) => root_image_equation(m1, m4, m5)",
        "op: search('\\\\$α\\\\$ and \\\\$β\\\\$ are the', q) => root_image_equation(m3, m4, m5)",
        "op: search('has (nonzero )?roots \\\\$α,β\\\\$', q) => root_image_equation(m1, m3, m4)",
        "op: root_image_equation(m2, m3, m4)",
    ), (2, 6, 10, 14)),
    ("quadratic_min", "7.5", "bounding_inequality_7_5", (
        "type: record",
        "read: min = $0 at x = $1 => ($0, $1)",
        "op: search('^[^$]*\\\\$[a-z]\\\\$', q) => quadratic_min(m2)",
        "op: quadratic_min(m1)",
    ), (2, 6, 10, 14)),
    ("max_product_fixed_sum", "7.5", "bounding_inequality_fixed_sum_product_7_5", (
        "type: record",
        "read: max = $0 at x = y = $1 => ($0, $1)",
        "degenerate: search('x \\\\+ y = 0\\\\$', q) or search('sum \\\\$0\\\\$', q)",
        "op: search('^Real numbers', q) => max_product_fixed_sum(m3, m2)",
        "op: search('^For real', q) => max_product_fixed_sum(m3, m2)",
        "op: search('subject to', q) => max_product_fixed_sum(m1, m2)",
        "op: search('when \\\\$', q) => max_product_fixed_sum(m1, m3)",
        "op: max_product_fixed_sum(m3, m1)",
    ), (9, 12, 24, 25)),
]


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def test_every_algebra_op_has_a_real_draw_case():
    algebra = {op.name for op in R.all_ops() if op.module == "algebra"}
    assert {c[0] for c in CASES} == algebra


@pytest.mark.parametrize("case", CASES, ids=[f"{c[0]}-{c[1]}-{c[2]}" for c in CASES])
def test_every_variant_of_the_op_is_admitted_on_real_draws(drawer, ex, case):
    op, stage, lane_name, lines, seeds = case
    lane = op_lane(stage, lane_name, *lines)
    judged = judge_every_variant(drawer, ex, lane, stage, lane_name, seeds)
    for j in judged:
        assert j.admitted, (j.seed, j.question, j.answer, j.variants)


def test_every_emitter_of_every_op_compiles_on_a_real_draw(drawer):
    """Each op has a real draw among its cases where every one of its emitters applies."""
    assert most_variants(drawer, CASES) == {c[0]: len(R.lookup(c[0]).python_emitters) for c in CASES}


def test_expand_is_not_applicable_when_sympy_already_distributed(drawer):
    """N-28: `−10(10t^2 − 9t + 1)` is a sum when sympy builds it; `expand` would do no work."""
    lane = op_lane("6.1.4", "mono_mult_negative", "type: expr", "declare: functions=none", "op: expand(m1)")
    d = drawer.draw_lane("6.1.4", "mono_mult_negative", 3)
    assert d.question == "Compute $−10(10t^2 − 9t + 1)$."
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, d.question)
    assert exc.value.code == "no_emitter" and "no-op call" in exc.value.detail


def test_matmul_refuses_shapes_that_do_not_chain(drawer):
    lane = op_lane("32.4", "stage32_matrix_multiplication_edge", "type: matrix", "op: matmul(d1, d2)")
    d = drawer.draw_lane("32.4", "stage32_matrix_multiplication_edge", 1)
    assert d.answer == "rejected:incompatible_dimensions"
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, d.question)
    assert exc.value.code == "no_emitter" and "is not defined" in exc.value.detail


def test_series_coeff_bracket_notation_is_transcriber_residue(drawer):
    """`[x^{11}]\\,(1-x)^{-2}` is one span the transcriber leaves as residue: counted, not read around."""
    d = drawer.draw_lane("15.14", "edge", 1)
    assert d.question.startswith("Find $[x^{11}]")
    (span,) = TR.transcribe(d.question).math
    assert span.residue is not None and span.residue.construct == "unknown-command"
    lane = op_lane("15.14", "edge", "type: int", "op: series_coeff(m1, m1)")
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, d.question)
    assert exc.value.code == "unreadable_span"


def test_pinned_programs(drawer):
    """The programs of the ship hand-read, byte for byte (variant order)."""
    lane = op_lane(*QUADRATIC[:2], *QUADRATIC[2])
    assert first_program(lane, drawer, "6.17.1", "quadratic_features", 2) == [
        "import sympy\nx = sympy.symbols('x')\nq = -7 * x ** 2 + 140 * x - 700\nh = sympy.solve(sympy.diff(q, x), x)[0]\n"
        "print((h, q.subs(x, h)))",
        "import sympy\nx = sympy.symbols('x')\na, b, c = sympy.Poly(-7 * x ** 2 + 140 * x - 700, x).all_coeffs()\n"
        "print((-b / (2 * a), c - b ** 2 / (4 * a)))",
    ]
    lane = op_lane(*VIETA[:2], *VIETA[2])
    assert first_program(lane, drawer, "6.19.2", "vieta_root_transform", 3) == [
        "s, p = (19, 90)\nprint((s + 2 * 10, p + 10 * s + 10 ** 2))",
        "import sympy\nα, β = sympy.symbols('α β')\na, b = sympy.solve([sympy.Eq(α + β, 19), sympy.Eq(α * β, 90)], [α, β])[0]\n"
        "print((a + 10 + (b + 10), (a + 10) * (b + 10)))",
    ]


# ---------------------------------------------------------------- the `point` comparator read

POINTS = [  # real DSL answers (6.17.1, 6.17.2, 6.17.3, 16.5) and the prints of their ops
    ("(10, 0)", "(10, 0)"),
    ("(0, −1,445)", "(0, -1445)"),
    ("(−1, −8/891)", "(-1, -8/891)"),
    ("(16, 253)", "(16, 253)"),
    ("(99, 101)", "(99, 101)"),
]


@pytest.mark.parametrize("guess, printed", POINTS)
def test_point_reads_the_real_answers(guess, printed):
    g, p = C.read_guess(guess, "point", None), C.read_stdout(printed, "point")
    assert C.same(g, p, "point") and C.same_form(g, p, "point")


@pytest.mark.parametrize("guess, printed", [("(0, −1,445)", "(0, -1444)"), ("(10, 0)", "(0, 10)"), ("(−1, −8/891)", "(-1, 8/891)")])
def test_point_rejects_another_point(guess, printed):
    assert not C.same(C.read_guess(guess, "point", None), C.read_stdout(printed, "point"), "point")


def test_point_keeps_the_thousands_comma_in_its_number():
    """Falsification of the item split: a plain comma split reads `(0, −1,445)` as three items."""
    assert C.read_guess("(0, −1,445)", "point", None) == (0, -1445)
    with pytest.raises(C.ValueError_):
        C.read_guess("0, 1", "point", None)
    with pytest.raises(C.ValueError_):
        C.read_guess("(1, 2)", "point", "($0, $1) => ($0, $1)")


# ---------------------------------------------------------------- registry and printer helpers (S3-3A)


@pytest.mark.parametrize("a, b, plus, sub", [
    ("x", "-9 * 2", "x - 9 * 2", "x + 9 * 2"),
    ("x", "-9", "x - 9", "x + 9"),
    ("x", "3 * x + 1", "x + (3 * x + 1)", "x - (3 * x + 1)"),
    ("x ** 2 - (2 - 9) * x", "2 * -9", "x ** 2 - (2 - 9) * x + 2 * -9", "x ** 2 - (2 - 9) * x - 2 * -9"),
])
def test_plus_and_sub_fold_a_leading_minus(a, b, plus, sub):
    assert R.plus(a, b) == plus and R.sub(a, b) == sub
    assert not R.program_problems(f"print({R.plus(a, b)})") and not R.program_problems(f"print({R.sub(a, b)})")


@pytest.mark.parametrize("body, found", [
    ("print(sympy.solveset(x > 1, x, sympy.S.Reals).args)", "N-27"),
    ("print(sympy.solve(x - -3, x))", "N-38"),
    ("print(sympy.solve(99 + -x, x))", "N-38"),
    ("print(-(-3))", "N-38"),
])
def test_program_problems_finds_args_and_double_signs(body, found):
    assert any(found in p for p in R.program_problems(body))


def test_the_printer_refuses_an_args_print():
    """N-27: a result that prints a sympy object's constructor tuple is refused, whatever its type."""
    from olympiad_data.tool_records.ops import printer as PR

    with pytest.raises(PR.PrinterError):
        PR.print_statement(R.T("RealSet"), "sympy.solveset(x > 1, x, sympy.S.Reals).args")
    assert PR.print_statement(R.T("RealSet"), "sympy.solveset(x > 1, x, sympy.S.Reals)") == \
        "print(sympy.solveset(x > 1, x, sympy.S.Reals))"


def test_a_compound_param_takes_a_chain_or_a_disjunction():
    from olympiad_data.tool_records.ops import printer as PR

    assert PR.accepts(R.T("Compound"), R.T("Chain")) and PR.accepts(R.T("Compound"), R.T("Logic"))
    assert not PR.accepts(R.T("Compound"), R.T("Rel"))


def test_a_side_constant_in_the_letter_leaves_only_the_derivative_slope(ex):
    """`0Y − 1` names Y but its value is -1: `sympy.LC(-1, Y)` is -1, which called the pair parallel
    (1,000-input parity, seed of `ρ = −Y − 7`). `.coeff` and `LC` are not applicable; `diff` gives 0."""
    lane = op_lane("5.10.4", "parity", "type: label", "op: line_relation(m1, m2)")
    q = "Classify the pair $ρ = −Y − 7$ and $ρ = 0Y − 1$ as parallel, perpendicular, or neither?"
    (only,) = OC.fill_variants(lane, q)
    assert "sympy.diff(" in only.filled.body and "LC" not in only.filled.body
    assert ex.run_many([only.filled.body])[0].out == "neither\n"
