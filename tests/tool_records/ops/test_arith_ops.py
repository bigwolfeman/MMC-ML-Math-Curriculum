"""The arithmetic and counting ops (Spec 03 T-304, op-table.md §2.3) on real draws.

`LANES` is the lane block a migration would write for every non-`evaluate`,
non-`eval_at` lane the op table maps to an arithmetic op (typing, `wording:`,
op lines per question template). `evaluate` (271 lanes) and `eval_at` (44
lanes) read one span or two, so one block serves every lane
(`evaluate_lane`, `eval_at_lane`, with the stage's `declare:`). The real-draw harness
(`ignored/spec03/s3-3n/real_draws.py`, T-306) runs the same blocks over seeds
1-400; each case below admits every emitter variant of four real draws the way
admission does (`op_draws.judge_every_variant`).
"""
from __future__ import annotations

import pytest
from op_draws import judge_every_variant, op_lane

from olympiad_data.tool_records.ops import (
    arith,  # noqa: F401  (registers the ops until compile.py imports it)
)
from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.pyexec import PyExecutor

RELATION = ("type: record", "read: $0 < $1 => ($0, '<', $1)", "read: $0 > $1 => ($0, '>', $1)",
            "read: $0 = $1 => ($0, '=', $1)")
SERIES = ("type: int", "declare: letters=k", "op: arith_series(n1, n2, n3, n4)")  # W-LIBFIRST: the summation index
TERM = ("type: int", "op: arith_term(n1, n2, n3, n4, n5)")
GEOM_TERM = ("type: rational", "op: geom_term(n1, n2, n3, n4, n5)")
GEOM_SUM = ("type: rational", "op: geom_sum(n1, n2, n3, n4, n5)")
TRUTH = ("type: expr", "read: 1 => True", "read: 0 => False", "op: truth(m1)")

LANES = {
    ("2.20", "comparison_2digit"): TRUTH,
    ("2.21", "comparison_3_4digit"): TRUTH,
    ("2.22", "comparison_5_6digit"): TRUTH,
    ("2.23", "comparison_7_8digit"): TRUTH,
    ("2.26", "negative_comparison"): TRUTH,
    ("3.12", "fraction_comparison"): (*RELATION, "op: search('Fill in', q) => fill_relation(m1)", "op: relation(m1, m2)"),
    ("3.15.4", "negative_fraction_comparison"): (*RELATION, "op: search('Fill in', q) => fill_relation(m1)",
                                                 "op: relation(m1, m2)"),
    ("4.9.1", "decimal_compare_same_dp"): ("type: label", "op: compare(m1, m2)"),
    ("4.9.2", "decimal_compare_mixed_dp"): ("type: label", "op: compare(m1, m2)"),
    ("4.1", "decimal_place_value"): ("type: int", "op: digit_at(n1, n2, n3)"),
    ("5.10.1", "slope_from_points"): ("type: rational", "op: slope(n1, n2, n3, n4)"),
    ("6.21.1", "model_percent"): ("type: rational", "op: percent_change(n1, n2)"),
    # R-9 (S3-DEC): a decimal answer prints the decimal. `percent_change` (type rational) prints 48501/5 for
    # 9,700.20 (N-61); the boundary-rate lane shows the decimal op a migration writes for 6.21.1
    ("6.21.1", "model_percent_boundary_rate"): ("type: decimal", "op: decimal_percent_change(n1, n2)"),
    ("4.10.4", "(a+b)*c"): ("type: decimal", "op: decimal_value(m1)"),
    ("3.14", "fraction_to_decimal"): ("type: decimal", "op: to_decimal(m1)"),
    ("4.2", "decimal_frac_to_dec"): ("type: decimal", "op: to_decimal(m1)"),
    ("6.15.1", "arith_boundary_values"): TERM,
    ("6.15.1", "arith_find_term_negative_d"): TERM,
    ("6.15.1", "arith_find_term_positive"): TERM,
    ("6.15.3", "geom_boundary_values"): GEOM_TERM,
    ("6.15.3", "geom_find_term_negative_ratio"): GEOM_TERM,
    ("6.15.3", "geom_find_term_positive"): GEOM_TERM,
    ("6.15.4", "geom_series_boundary_n"): GEOM_SUM,
    ("6.15.4", "geom_series_boundary_ratio"): GEOM_SUM,
    ("6.15.4", "geom_series_negative_ratio"): GEOM_SUM,
    ("6.15.4", "geom_series_positive"): GEOM_SUM,
    ("6.15.4", "geom_series_ratio_one"): GEOM_SUM,
    ("6.15.2", "arith_series_boundary_n"): SERIES,
    ("6.15.2", "arith_series_negative_d"): SERIES,
    ("6.15.2", "arith_series_positive"): SERIES,
    ("6.15.2", "arith_series_zero_start"): SERIES,
    ("6.15.2", "arith_series_find_last"): ("type: int", "wording: 1", "declare: letters=k", "op: search('^Find', q) => arith_sum(n3, n4, n5, n1)",
                                           "op: arith_sum(n2, n3, n4, n5)"),
    ("6.22.3", "large_formula_eval"): ("type: expr", "op: eval_at3(m1, m2, m3, m4)"),
    ("15.8", "complete_graph_edges"): ("type: int", "op: pairs(n1)"),
    ("15.3", "lattice_paths"): ("type: int", "wording: 0", "op: search('right and [0-9]', q) => lattice_paths(n1, n2)",
                                "op: lattice_paths(n3, n4)"),
    ("15.3", "subsets_containing_marked_element"): ("type: int", "op: subsets_containing(n1)"),
    ("15.10", "edge"): ("type: int", "op: orders_not_first(n1)"),
    ("15.10", "formula"): ("type: int", "op: orders_not_first(n1)"),
    ("15.10", "small_oracle"): ("type: int", "op: orders_not_first(n1)"),
    ("15.10", "witness"): ("type: int", "op: orders_not_first(n1)"),
    ("15.1", "named_people_not_adjacent"): ("type: int", "op: orders_not_adjacent(n1)"),
    ("15.11", "edge"): ("type: int", "op: derangements(n1)"),
    ("15.11", "formula"): ("type: int", "op: derangements(n1)"),
    ("15.11", "small_oracle"): ("type: int", "op: derangements(n1)"),
    ("15.11", "witness"): ("type: int", "op: derangements(n1)"),
    ("15.9", "derangements_inclusion_exclusion"): ("type: int", "op: derangements(n1)"),
    ("15.1", "at_least_one_fixed_point"): ("type: int", "op: at_least_one_fixed(n1)"),
    ("15.13", "edge"): ("type: int", "op: catalan(n1)"),
    ("15.13", "formula"): ("type: int", "op: catalan(n1)"),
    ("15.13", "small_oracle"): ("type: int", "op: catalan(n1)"),
    ("15.13", "witness"): ("type: int", "op: catalan(n1)"),
    ("15.8", "perfect_matchings"): ("type: int", "op: perfect_matchings(n1)"),
    ("15.4", "monomer_domino_tilings"): ("type: int", "op: search('length', q) => tilings_1_2(n1)", "op: tilings_1_2(n2)"),
    ("15.9", "three_divisibility_sets"): ("type: int", "op: search('union of the multiples', q) => count_divisible_by_any(n5, n1, n2, n3)",
                                          "op: count_divisible_by_any(n2, n3, n4, n5)"),
    ("15.1", "not_divisible_count"): ("type: int", "op: search('at most', q) => count_not_divisible(n1, n2)",
                                      "op: count_not_divisible(n2, n3)"),
    ("4.3", "decimal_dec_to_frac"): ("type: rational", "op: to_fraction(m1)"),  # W-RES
    ("5.9.1", "formula_geometry_trapezoid_area_half_boundary"): ("type: decimal", "op: decimal_eval_at(m1, m2)"),
    ("5.9.1", "formula_geometry_triangle_area_half"): ("type: decimal", "op: decimal_eval_at(m1, m2)"),
    # W-SM (maintainer 2026-10-05): two decimal roots on one line; φ kept as the golden ratio
    ("6.12.2", "decimal_center"): ("type: decimals", r"read: x = $0 \text{ or } x = $1 => $0 $1", "op: decimal_abs_roots(m1)"),
    ("5.9.3", "formula_constant_phi_boundary"): ("type: expr", "read: $0φ => $0 * GoldenRatio", "declare: golden=yes",
                                                 "op: solve_at(m1, m2)"),
}

def evaluate_lane(stage: str, lane: str, declare: tuple = ()):
    """The `evaluate` lane block: one span, its exact value (`declare:` from the stage, as S3-2T's table states it)."""
    return op_lane(stage, lane, "type: expr", *declare, "op: evaluate(m1)")


def eval_at_lane(stage: str, lane: str, declare: tuple = ()):
    """The `eval_at` lane block: the expression, formula or function, then the values."""
    return op_lane(stage, lane, "type: expr", *declare, "op: eval_at(m1, m2)")


def lane_of(stage: str, lane: str):
    return op_lane(stage, lane, *LANES[(stage, lane)])


CASES = [
    ("truth", "2.20", "comparison_2digit", (1, 2, 3, 5)),
    ("truth", "2.26", "negative_comparison", (1, 2, 4, 5)),
    ("relation", "3.12", "fraction_comparison", (2, 3, 4, 6)),
    ("fill_relation", "3.15.4", "negative_fraction_comparison", (1, 10, 12, 18)),
    ("compare", "4.9.1", "decimal_compare_same_dp", (1, 2, 3, 4)),
    ("digit_at", "4.1", "decimal_place_value", (1, 2, 4, 5)),
    ("slope", "5.10.1", "slope_from_points", (1, 2, 3, 5)),
    ("percent_change", "6.21.1", "model_percent", (17, 29, 30, 34)),
    ("arith_term", "6.15.1", "arith_find_term_negative_d", (1, 3, 4, 8)),
    ("geom_term", "6.15.3", "geom_find_term_negative_ratio", (1, 3, 8, 87)),
    ("geom_sum", "6.15.4", "geom_series_ratio_one", (7, 13, 16, 47)),
    ("arith_series", "6.15.2", "arith_series_negative_d", (1, 3, 4, 8)),
    ("arith_sum", "6.15.2", "arith_series_find_last", (5, 6, 10, 17)),
    ("eval_at3", "6.22.3", "large_formula_eval", (1, 2, 3, 4)),
    ("pairs", "15.8", "complete_graph_edges", (2, 6, 19, 31)),
    ("lattice_paths", "15.3", "lattice_paths", (7, 9, 11, 25)),
    ("subsets_containing", "15.3", "subsets_containing_marked_element", (1, 2, 3, 8)),
    ("orders_not_first", "15.10", "formula", (2, 6, 10, 14)),
    ("orders_not_adjacent", "15.1", "named_people_not_adjacent", (5, 6, 19, 20)),
    ("derangements", "15.11", "edge", (1, 3, 8, 33)),
    ("at_least_one_fixed", "15.1", "at_least_one_fixed_point", (7, 9, 12, 23)),
    ("catalan", "15.13", "formula", (2, 6, 10, 14)),
    ("perfect_matchings", "15.8", "perfect_matchings", (9, 11, 12, 24)),
    ("tilings_1_2", "15.4", "monomer_domino_tilings", (1, 2, 3, 8)),
    ("count_divisible_by_any", "15.9", "three_divisibility_sets", (1, 2, 3, 8)),
    ("count_not_divisible", "15.1", "not_divisible_count", (1, 2, 3, 22)),
    # R-9 (S3-DEC): 4.10.4 seed 19 is exact-conversion only (normalize would print 1.054E+4), seeds 43 and 57
    # normalize, seed 2 prints as it is; 3.14 seeds 2, 5, 6, 10 repeat (the lane's `degenerate:` excludes them)
    ("decimal_value", "4.10.4", "(a+b)*c", (2, 19, 43, 57)),
    ("to_decimal", "3.14", "fraction_to_decimal", (1, 3, 4, 7)),
    ("to_decimal", "4.2", "decimal_frac_to_dec", (1, 2, 3, 4)),
    ("decimal_percent_change", "6.21.1", "model_percent_boundary_rate", (19, 20, 27, 37)),
    # W-RES: 5.9.1 seeds 19 and 27 have an integer value, seed 20 a .5 value; seed 27 is the largest trained
    # record of its lane (the `* 1` its question writes is folded, N-45)
    ("to_fraction", "4.3", "decimal_dec_to_frac", (1, 2, 3, 4)),
    ("decimal_eval_at", "5.9.1", "formula_geometry_trapezoid_area_half_boundary", (19, 20, 27, 37)),
    ("decimal_eval_at", "5.9.1", "formula_geometry_triangle_area_half", (5, 6, 10, 142)),
    # W-SM: 6.12.2 seed 11 has a whole root (1006.0), seed 106 a negative root; 5.9.3 seeds 17 and 38 draw
    # L = 100, seeds 24 and 25 draw L = 99, and the two emitters (inline, subs) split by the draw key
    ("decimal_abs_roots", "6.12.2", "decimal_center", (9, 11, 106, 250)),
    ("solve_at", "5.9.3", "formula_constant_phi_boundary", (17, 24, 25, 38)),
]
# seeds: draws of seeds 1-400 whose question selects the op, one per question template where the lane
# has several (ignored/spec03/s3-3n/pick_seeds.py)
EVALUATE_CASES = [("2.1", "addition_1_2_digit", (1, 2, 3, 4))]
EVAL_AT_CASES = [("5.1.1", "sub_linear_sm", (), (1, 2, 3, 5)), ("5.11.1", "func_notation", ("declare: functions=all",), (1, 2, 3, 4)),
                 # W-SM: 5.9.3 writes π as the symbol (maintainer 2026-10-05)
                 ("5.9.3", "formula_pi_cylinder_volume_large", ("declare: euler=no",), (3, 4, 8, 15)),
                 ("5.9.3", "formula_pi_sphere_volume_fraction", ("declare: euler=no",), (5, 13, 23, 30))]


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def test_every_lane_block_parses_and_names_registered_ops():
    for stage, lane in LANES:
        assert OC.static_problems(lane_of(stage, lane)) == [], (stage, lane)


def test_every_arith_op_has_a_real_draw_case():
    arith_ops = {op.name for op in R.all_ops() if op.module == "arith"}
    assert {c[0] for c in CASES} | {"evaluate", "eval_at"} == arith_ops


@pytest.mark.parametrize("case", CASES, ids=[f"{c[0]}-{c[1]}-{c[2]}" for c in CASES])
def test_every_variant_of_the_op_is_admitted_on_real_draws(drawer, ex, case):
    _, stage, lane_name, seeds = case
    judged = judge_every_variant(drawer, ex, lane_of(stage, lane_name), stage, lane_name, seeds)
    for j in judged:
        assert j.admitted, (j.seed, j.question, j.answer, j.variants)


@pytest.mark.parametrize("case", EVALUATE_CASES, ids=[f"{c[0]}-{c[1]}" for c in EVALUATE_CASES])
def test_evaluate_is_admitted_on_real_draws(drawer, ex, case):
    stage, lane_name, seeds = case
    for j in judge_every_variant(drawer, ex, evaluate_lane(stage, lane_name), stage, lane_name, seeds):
        assert j.admitted, (j.seed, j.question, j.answer, j.variants)


@pytest.mark.parametrize("case", EVAL_AT_CASES, ids=[f"{c[0]}-{c[1]}" for c in EVAL_AT_CASES])
def test_eval_at_is_admitted_on_real_draws(drawer, ex, case):
    stage, lane_name, declare, seeds = case
    for j in judge_every_variant(drawer, ex, eval_at_lane(stage, lane_name, declare), stage, lane_name, seeds):
        assert j.admitted, (j.seed, j.question, j.answer, j.variants)


def _programs(question: str, op_line: str) -> list:
    lane = op_lane("x.1", "pinned", f"op: {op_line}")
    return [c.filled.body for c in OC.fill_variants(lane, question)]


def test_inclusion_exclusion_divides_before_the_sign():
    """The op-table prototype wrote `(-1) ** (r + 1) * n // math.lcm(*s)`, which floors a negative term away
    from zero; the count divides first."""
    search = "print(sum(1 for k in range(1, 100 + 1) if k % 2 == 0 or k % 3 == 0 or k % 5 == 0))"
    union = "print(len(set(range(2, 100 + 1, 2)) | set(range(3, 100 + 1, 3)) | set(range(5, 100 + 1, 5))))"
    signed = ("import itertools\nimport math\nd = (2, 3, 5)\n"
              "print(sum((-1) ** (r + 1) * (100 // math.lcm(*s)) for r in range(1, len(d) + 1) "
              "for s in itertools.combinations(d, r)))")
    question = "How many integers from 1 to 100 are divisible by 2, 3, or 5?"
    assert _programs(question, "count_divisible_by_any(n2, n3, n4, n5)") == [search, union, signed]


def test_evaluate_folds_a_written_negative_into_the_sign():
    """N-38: `$12 + -5 \\times 3$` prints `12 - 5 * 3`, not `12 + -5 * 3`."""
    assert _programs("Evaluate $12 + -5 \\times 3$.", "evaluate(m1)") == ["print(12 - 5 * 3)"]


def test_relation_prints_sympy_numbers_in_the_record():
    """N-30: a Fraction in a tuple prints its repr; the record holds sympy Rationals, which print `25/57`."""
    record = ("import sympy\nx = sympy.Rational(25, 57)\ny = sympy.Rational(33, 74)\n"
              "print((x, '<' if x < y else '>' if x > y else '=', y))")
    assert _programs("Compare $\\frac{25}{57}$ and $\\frac{33}{74}$.", "relation(m1, m2)") == [record]
