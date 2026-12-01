"""The equation ops (Spec 03 T-303, op-table.md §2.2) on real draws.

Each case is the lane block a migration would write for one real lane (no
family file migrates in this wave), and four real draws of it. Every emitter
variant of every draw must pass admission's own checks and judge
(`op_draws.judge_every_variant`). The `realset` comparator read is tested
here, on real answers of every lane shape the equation ops serve.
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.pyexec import PyExecutor

from op_draws import first_program, judge_every_variant, most_variants, op_lane

DISCRIMINANT = ("6.19.1", None, (
    "op: search(r'two real roots', q) => k_two_real_roots(m2, v1)",
    "op: search(r'no real roots', q) => k_no_real_roots(m2, v1)",
    "op: k_repeated_root(m2, v1)",
))
VIETA_JUMP = (  # the given root is the last number after `from root`/`one root is`, the first before the span
    "type: rational",
    "op: search(r'from root|one root is', q) => other_root(m1, n5)",
    "op: other_root(m1, n1)",
)

# (op, stage, lane, lane lines, seeds that ask this op)
CASES = [
    ("solve_for", "5.2.1", "one_addsub_sm_x_plus", ("type: int", "op: solve_for(m1, v1)"), (2, 14, 28, 31)),
    ("slope_intercept", "5.10.2", "slope_intercept_form", ("type: lexpr", "op: slope_intercept(m1, v2)"), (1, 2, 3, 4)),
    ("zeros", "6.17.1", "quadratic_features", ("declare: functions=all", "op: search(r'x-intercepts', q) => zeros(m1)"),
     (5, 6, 10, 17)),
    ("roots", "6.3.7", "completing_square_simple", ("op: roots(m1, v1)",), (1, 2, 3, 4)),
    ("roots", "6.3.7", "integer_center", ("op: roots(m1, v1)",), (1, 2, 3, 4)),
    ("piecewise_solve", "6.16.2", "piecewise_solve", ("declare: functions=all", "op: piecewise_solve(m1, m2)"), (1, 2, 3, 4)),
    ("solution_set", "6.12.2", "absval_eq", ("op: solution_set(m1, v1)",), (1, 2, 3, 4)),
    ("solution_set", "6.10.5", "log_symbolic", ("op: solution_set(m1, v1)",), (2, 6, 10, 14)),
    ("solve_inequality", "6.12.1", "inequality_linear", ("op: solve_inequality(m1, v1)",), (1, 2, 3, 4)),
    ("solve_inequality", "6.12.3", "absval_ineq", ("op: solve_inequality(m1, v1)",), (1, 2, 3, 4)),
    ("solve_compound", "6.12.4", "compound_ineq_and", ("op: solve_compound(m1, v1)",), (1, 2, 3, 4)),
    ("solve_compound", "6.12.5", "compound_ineq_or", ("op: solve_compound(m1, v1)",), (1, 2, 3, 4)),
    ("k_two_real_roots", "6.19.1", "discriminant_two_roots", DISCRIMINANT[2], (2, 14, 19, 28)),
    ("k_no_real_roots", "6.19.1", "discriminant_no_real_roots", DISCRIMINANT[2], (7, 13, 16, 23)),
    ("k_repeated_root", "6.19.1", "discriminant_repeated_root", DISCRIMINANT[2], (1, 3, 4, 8)),
    ("linsolve", "6.6.1", "system_sub", ("type: set", "read: x = $0, y = $1 => {($0, $1)}",
                                         "op: search(r'\\$\\(x,y\\)\\$', q) => linsolve(m2, m3, v1, v2)",
                                         "op: linsolve(m1, m2, v2, v1)"), (1, 2, 3, 4)),
    ("arith_find_d", "6.15.1", "arith_find_d", ("wording: 1", "op: arith_find_d(v1, n2, n3, n4)"), (7, 13, 16, 23)),
    ("arith_find_n", "6.15.1", "arith_find_n", ("wording: 1", "op: arith_find_n(v1, n2, n3, n4)"), (9, 11, 12, 24)),
    ("geom_find_ratio", "6.15.3", "geom_find_ratio", ("wording: 1", "op: geom_find_ratio(v1, n2, n3, n4)"), (7, 13, 16, 23)),
    ("transformed_point", "6.17.2", "function_transformations_point",
     ("declare: functions=all pairs=tuple", "op: transformed_point(m2, m3)"), (12, 19, 21, 23)),
    ("other_root", "16.5", "second_root_jump", VIETA_JUMP, (2, 6, 10, 14)),
    ("other_root", "16.5", "smaller_positive_root", VIETA_JUMP, (5, 7, 13, 16)),
    ("integral_roots", "16.5", "integral_root_gate", ("op: integral_roots(m1)",), (1, 3, 4, 8)),
    ("inverse_function", "6.14.3", "func_inverse_rational_general",  # S3-CG: the declared swap letter
     ("declare: functions=f letters=w", "type: expr", "read: f⁻¹(x) = $0 => $0", "read: f⁻¹(y) = $0 => $0",
      "read: f⁻¹(z) = $0 => $0", "op: inverse_function(m1)"), (2, 14, 19, 28)),
    # W-B7: the band-7 op lanes, as written in band-07-algebra-strategy/strategy-bridge.md
    ("difference_recurrence", "7.7", "functional_equation_arithmetic_difference_7_7", (
        "declare: functions=f",
        "degenerate: search('=0n\\\\+0\\\\$', q)",
        "op: search('^Let \\\\$f\\\\$ on', q) => difference_recurrence(m3, m4, m5)",
        "op: search('^[^$]*\\\\$f\\\\([0-9,]+\\\\)\\\\$', q) => difference_recurrence(m4, m5, m1)",
        "op: search('function \\\\$f\\\\$ on the nonnegative integers has', q) => difference_recurrence(m2, m3, m4)",
        "op: search('^For nonnegative integers', q) => difference_recurrence(m2, m3, m4)",
        "op: search('\\\\$ for nonnegative integers \\\\$', q) => difference_recurrence(m1, m2, m4)",
        "op: difference_recurrence(m1, m2, m3)",
    ), (1, 3, 4, 15)),
    ("affine_recurrence", "7.7", "functional_equation_geometric_step_7_7", (
        "declare: functions=f",
        "op: search('^Let \\\\$f\\\\$ on', q) => affine_recurrence(m3, m4, m5)",
        "op: search('^[^$]*\\\\$f\\\\([0-9,]+\\\\)\\\\$', q) => affine_recurrence(m4, m5, m1)",
        "op: search('function \\\\$f\\\\$ on the nonnegative integers has', q) => affine_recurrence(m2, m3, m4)",
        "op: search('^For nonnegative integers', q) => affine_recurrence(m2, m3, m4)",
        "op: search('\\\\$ for nonnegative integers \\\\$', q) => affine_recurrence(m1, m2, m4)",
        "op: affine_recurrence(m1, m2, m3)",
    ), (5, 6, 10, 17)),
    ("second_difference_recurrence", "7.7", "functional_equation_second_difference_7_7", (
        "declare: functions=f",
        "wording: 2",
        "op: search('^Let \\\\$f\\\\$ on', q) => second_difference_recurrence(m3, m4, m5, m6)",
        "op: search('^[^$]*\\\\$f\\\\([0-9,]+\\\\)\\\\$', q) => second_difference_recurrence(m4, m5, m6, m1)",
        ("op: search('function \\\\$f\\\\$ on the nonnegative integers has', q)"
         " => second_difference_recurrence(m2, m3, m4, m5)"),
        "op: search('^For nonnegative integers', q) => second_difference_recurrence(m2, m3, m4, m5)",
        "op: search('\\\\$ for nonnegative integers \\\\$', q) => second_difference_recurrence(m1, m2, m3, m5)",
        "op: second_difference_recurrence(m1, m2, m3, m4)",
    ), (7, 13, 16, 23)),
    ("step_two_recurrence", "7.7", "functional_equation_parity_step_7_7", (
        "declare: functions=f",
        "degenerate: search('\\\\$f\\\\([01]\\\\)\\\\$', q) or search('f\\\\(n\\\\)\\\\+0\\\\$', q)",
        "op: search('^Let \\\\$f\\\\$ on', q) => step_two_recurrence(m3, m4, m5, m6)",
        "op: search('^[^$]*\\\\$f\\\\([0-9,]+\\\\)\\\\$', q) => step_two_recurrence(m4, m5, m6, m1)",
        "op: search('function \\\\$f\\\\$ on the nonnegative integers has', q) => step_two_recurrence(m2, m3, m4, m5)",
        "op: search('^For nonnegative integers', q) => step_two_recurrence(m2, m3, m4, m5)",
        "op: search('\\\\$ for nonnegative integers \\\\$', q) => step_two_recurrence(m1, m2, m3, m5)",
        "op: step_two_recurrence(m1, m2, m3, m4)",
    ), (11, 24, 25, 27)),
    ("additive_recurrence", "7.7", "functional_equation_7_7", (
        "declare: functions=f",
        ("degenerate: search('\\\\$f\\\\(1\\\\)\\\\$', q)"
         " or (search('\\\\+0xy\\\\$', q) and search('f\\\\(1\\\\)=0\\\\$', q))"),
        "op: search('^Let \\\\$f\\\\$ on', q) => additive_recurrence(m3, m4, m5, m6)",
        "op: search('^[^$]*\\\\$f\\\\([0-9,]+\\\\)\\\\$', q) => additive_recurrence(m4, m5, m6, m1)",
        "op: search('function \\\\$f\\\\$ on the nonnegative integers has', q) => additive_recurrence(m2, m3, m4, m5)",
        "op: search('^For nonnegative integers', q) => additive_recurrence(m2, m3, m4, m5)",
        "op: search('\\\\$ for nonnegative integers \\\\$', q) => additive_recurrence(m1, m2, m3, m5)",
        "op: additive_recurrence(m1, m2, m3, m4)",
    ), (2, 14, 19, 28)),
]


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def test_every_equation_op_has_a_real_draw_case():
    equations = {op.name for op in R.all_ops() if op.module == "equations"}
    assert {c[0] for c in CASES} == equations


def test_inverse_function_takes_the_declared_swap_letter():
    """Every honest inverse program needs a swap letter the question does not
    write; the lane declares it (`declare: letters=w`) and the op takes it
    (`Op.fresh`, S3-CG; tests/tool_records/ops/test_cg_ops.py)."""
    assert R.lookup("inverse_function").fresh == ("swap",)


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


def test_no_program_prints_the_args_of_a_set(drawer):
    """N-27: the 6.12.1 lane's template printed `(-7, oo, True, True)`; the op prints the Interval."""
    lane = op_lane("6.12.1", "inequality_linear", "op: solve_inequality(m1, v1)")
    progs = first_program(lane, drawer, "6.12.1", "inequality_linear", 1)
    assert progs == [
        "import sympy\nx = sympy.symbols('x')\nprint(sympy.solveset(3 * x - 16 > -37, x, sympy.S.Reals))",
        "import sympy\nx = sympy.symbols('x')\nprint((3 * x - 16 > -37).as_set())",
        "import sympy\nx = sympy.symbols('x')\nprint(sympy.solve_univariate_inequality(3 * x - 16 > -37, x, relational=False))",
    ]
    assert all(".args" not in p for p in progs)


def test_a_negative_right_side_is_added_not_subtracted(drawer):
    """N-38: the difference form of `... = −9` writes `+ 9`, never `- -9`."""
    lane = op_lane("6.16.2", "piecewise_solve", "declare: functions=all", "op: piecewise_solve(m1, m2)")
    progs = first_program(lane, drawer, "6.16.2", "piecewise_solve", 1)
    assert progs[1].endswith("print(sympy.solve(sympy.Piecewise((x - 6, x < 4), (4 * x + 6, x >= 4)) + 9, x))")
    assert all(not R.program_problems(p) for p in progs)


# ---------------------------------------------------------------- the `realset` comparator read

REALSETS = [  # real DSL answers of the equation lanes and the prints of their ops
    ("x > −7", "Interval.open(-7, oo)"),  # 6.12.1
    ("x < -758", "Interval.open(-oo, -758)"),  # 6.12.1 multiply_positive
    ("−1 < y < 7", "Interval.open(-1, 7)"),  # 6.12.4
    ("y < −1 or y > 9", "Union(Interval.open(-oo, -1), Interval.open(9, oo))"),  # 6.12.5
    ("x < 3, x > 9", "Union(Interval.open(-oo, 3), Interval.open(9, oo))"),  # 6.12.3
    ("k < 25", "Interval.open(-oo, 25)"),  # 6.19.1
    ("k > 2,500", "Interval.open(2500, oo)"),  # 6.19.1
    ("k = 529/4", "[529/4]"),  # 6.19.1 repeated root
    ("x = 11 or x = −1", "[-1, 11]"),  # 6.3.7
    ("x = 19 \\pm \\sqrt{392}", "[19 - 14*sqrt(2), 19 + 14*sqrt(2)]"),  # 6.3.7 integer_center
    ("x = (−37 ± √1)/2", "[-19, -18]"),  # 6.5.3
    ("x = −3", "[-3]"),  # 6.16.2
    ("−2, −12", "{-12, -2}"),  # 6.12.2
    ("\\log_{4}52", "{log(52)/log(4)}"),  # 6.10.4
    ("\\ln(52)/21", "{log(52)/21}"),  # 6.10.4
    ("\\log_{7}1/90", "{-log(90)/log(7)}"),  # 6.10.5 log_fraction_target
    ("x = 999", "{999}"),  # 6.17.1 x-intercepts
    ("x = 99", "99"),  # 6.17.1 axis of symmetry
    ("y >= −28", "Interval(-28, oo)"),  # 6.17.1 range
    ("y = −1", "-1"),  # 6.17.3 horizontal asymptote
    ("x ≠ 999", "Union(Interval.open(-oo, 999), Interval.open(999, oo))"),  # 6.17.3 domain restriction
]


@pytest.mark.parametrize("guess, printed", REALSETS)
def test_realset_reads_the_real_answers(guess, printed):
    g, p = C.read_guess(guess, "realset", None), C.read_stdout(printed, "realset")
    assert C.same(g, p, "realset") and C.same_form(g, p, "realset")


REALSET_MISMATCHES = [  # each differs from a true pair above in one thing
    ("x > −7", "Interval(-7, oo)"),  # a closed end
    ("x > −7", "Interval.open(-oo, -7)"),  # the other side
    ("−1 < y < 7", "Interval.open(-1, 8)"),  # an end value
    ("y < −1 or y > 9", "Union(Interval.open(-oo, -1), Interval(9, oo))"),  # one closed end in a union
    ("x = 11 or x = −1", "[-1, 12]"),  # a point
    ("x = 11 or x = −1", "[11]"),  # a missing point
    ("x ≠ 999", "{999}"),  # the complement: the domain restriction is not the singular point
    ("k = 529/4", "Interval.open(-oo, 529/4)"),  # a point against an interval
]


@pytest.mark.parametrize("guess, printed", REALSET_MISMATCHES)
def test_realset_rejects_a_different_set(guess, printed):
    assert not C.same(C.read_guess(guess, "realset", None), C.read_stdout(printed, "realset"), "realset")


@pytest.mark.parametrize("guess", ["x > 3, x < 9", "x < 3 or y > 4", "x > y", "\\alpha", "x = 1 ± 2 ± 3"])
def test_realset_refuses_a_guess_the_text_does_not_decide(guess):
    """Overlapping comma-joined relations (`and` or `or`?), two variables, a LaTeX command with no reading."""
    with pytest.raises(C.ValueError_):
        C.read_guess(guess, "realset", None)


@pytest.mark.parametrize("printed", ["(-7, oo, True, True)", "Interval.open(-7, x)", "Complement(Reals, {3})"])
def test_realset_refuses_an_args_tuple_and_unknown_sets(printed):
    """The `.args` print of N-27 is not a set; neither is a set built from a letter."""
    with pytest.raises(C.ValueError_):
        C.read_stdout(printed, "realset")


def test_realset_takes_no_read_line():
    with pytest.raises(C.ValueError_):
        C.read_guess("x > 1", "realset", "x > $0 => $0")


def test_integral_roots_of_a_double_root_is_not_applicable():
    """`r1, r2 = sympy.solve(...)` unpacks two values; sympy returns a double root once, so the program
    raised ValueError (1,000-input parity, `t^2-72t+1,296=0`)."""
    lane = op_lane("16.5", "parity", "op: integral_roots(m1)")
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, "Use Vieta data to decide whether both roots of $t^2-72t+1,296=0$ are integral.")
    assert exc.value.code == "no_emitter" and "repeated root" in exc.value.detail
