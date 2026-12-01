"""Spec 03 T-607 (W-LA): the Lean verdict ops of bands 32, 66 and 71 (`ops/lean_analysis_verdict.py`), the verdict
routing of `ops/lean.compile_lean_lane` (`_compile_verdict`) and the Lean op-lane outcome declarations of `lane_spec`
(`type: <label> => label`, `type: <pattern> => pattern`).

`fixtures/lean_analysis_verdict_pins.json` pins real draws (seeds 1-100, one per op line and outcome): the question,
the DSL answer, the record body and the theorems checked beside `t`. A pin with `same_as_template` is byte for byte the
body the template lane wrote at HEAD 29984ba. The others are named improvements: lean-recipes F-6 (`z.1 - -3` written
`z.1 + 3`, 71.11 `b + 4`, 71.14 `(-39 / 9 : ℝ) + 4 / 3`), 32.5's `-6 * x - 5 * y` for the template's `-6 * x + -5 * y`
with evaluated witness points, 66.2's polynomials as `-x ^ 2 - 5 * x + 1` for the template's `(-1) * x ^ 2 + (-5) * x + 1`
(the quadratic's HasDerivAt chain is the question's own form, so no `f = …` restatement).

The other tests each pin one refusal: the routing or an op checks a fact before it writes a statement about it.
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_analysis  # noqa: F401  (registers the value ops)
from olympiad_data.tool_records.ops import lean_analysis_verdict as LV
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_analysis_verdict_pins.json").read_text())
DIRS = ("band-32-linear-algebra", "band-65-66-optimization", "band-71-84-siblings")


@pytest.fixture(scope="module")
def fam():
    return F.load_family(sorted(p for d in DIRS for p in (F.TRACES / d).glob("*.md")))


def _lane(fam, stage, lane):
    return fam.blocks[(stage, lane)]["lean"]


def _emit(fam, stage, lane, question, guess, seed=1):
    return E.emit(_lane(fam, stage, lane), question, guess, LS.DrawKey(stage, lane, seed))


@pytest.mark.parametrize("pin", PINS, ids=[f"{p['stage']}-{p['lane']}-s{p['seed']}" for p in PINS])
def test_every_verdict_op_line_writes_its_pinned_record(fam, pin):
    lane = _lane(fam, pin["stage"], pin["lane"])
    assert lane.is_op_lane
    em = E.emit(lane, pin["question"], pin["guess"], LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))
    assert em.filled.outcome == pin["outcome"]
    assert em.body == pin["body"]
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    extra, names = E.check_theorems(lane, em)
    assert extra == pin["checks"] and list(names) == pin["names"]


def test_the_pins_reach_every_declared_outcome(fam):
    """Each verdict lane's declared outcomes are each written by some pin (a lane outcome no draw reaches is named)."""
    for (stage, lane_name), by_tool in fam.blocks.items():
        lane = by_tool.get("lean")
        if lane is None or not lane.is_op_lane or not any(LL.LEAN_OPS[o.call[1]].kind == "verdict" for o in lane.op_lines
                                                          if o.call[1] in LL.LEAN_OPS):
            continue
        reached = {p["outcome"] for p in PINS if p["stage"] == stage and p["lane"] in lane.header["lane"].split()}
        assert reached == LL._lane_outcomes(lane), (stage, lane_name)


# ---------------------------------------------------------------- routing (`_compile_verdict`) and lane declarations


def test_a_guess_that_names_no_outcome_is_refused(fam):
    q = "With c1 = [−1, −4] and c2 = [5, 6], can target = [0, −1] be written as s·c1 + u·c2 with s, u rational?"
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, "32.13", "span_membership_verdict", q, "maybe")
    assert exc.value.code == "verdict_outcome" and "names no outcome of the lane" in exc.value.detail


def test_an_op_whose_others_miss_a_lane_outcome_is_refused():
    lane = LS.parse_lane("t.md", 1, "stage: 32.13\nlane: x\ntool: lean\nkind: verdict\ntype: yes => label\ntype: no => label\n"
                         "type: undecided => label\nop: span_membership(d1, d2, d3)")
    q = "With c1 = [−1, −4] and c2 = [5, 6], can target = [0, −1] be written as s·c1 + u·c2 with s, u rational?"
    with pytest.raises(LL.LeanOpError) as exc:
        LL.compile_lean_lane(lane, q, "yes")
    assert exc.value.code == "verdict_outcomes"


def test_a_lean_op_lane_must_declare_a_pattern_as_pattern():
    lane = LS.parse_lane("t.md", 1, "stage: 32.9\nlane: x\ntool: lean\nkind: value verdict\ntype: int\nhole-type: ℕ\n"
                         "type: rank=2,nullity=$0 => label\nop: rank_nullity(d1)")
    assert any("type: <pattern with $k> => pattern" in e for e in lane.errors)


def test_a_verdict_op_must_read_the_guess_with_the_lane_typing():
    with pytest.raises(LL.LeanBuildError):
        LL._lean_op("w_la_bad_verdict", ("n",), "rational", "ℝ", "test", kind="verdict")(lambda args, o, v: None)


def test_a_verdict_op_on_a_value_lane_is_refused():
    lane = LS.parse_lane("t.md", 1, "stage: 32.13\nlane: x\ntool: lean\nkind: value\ntype: rational\nhole-type: ℝ\n"
                         "op: span_membership(d1, d2, d3)")
    q = "With c1 = [−1, −4] and c2 = [5, 6], can target = [0, −1] be written as s·c1 + u·c2 with s, u rational?"
    with pytest.raises(LL.LeanOpError) as exc:
        LL.compile_lean_lane(lane, q, "yes")
    assert exc.value.code == "op_kind"


# ---------------------------------------------------------------- op refusals


def _refs(question, *refs, **kw):
    a = T.transcribe(question, **kw)
    return [a.ref(r) for r in refs]


def _build(name, args, outcome, value=()):
    return LL.LEAN_OPS[name].build(args, outcome, [LL.Lit(v) for v in value])


def test_span_membership_refuses_a_zero_first_vector():
    args = _refs("c1 = [0, 0], c2 = [0, 0], target = [0, 0]", "d1", "d2", "d3")
    with pytest.raises(LL.LeanOpError, match="zero vector"):
        _build("span_membership", args, "yes")


def test_span_membership_names_the_cramer_point():
    args = _refs("c1 = [1, 0], c2 = [0, 2], target = [3, 5]", "d1", "d2", "d3")
    assert _build("span_membership", args, "yes").proof == ("exact ⟨3, 5 / 2, by norm_num⟩",)


def test_rank_nullity_refuses_a_square_matrix_and_rank_three():
    with pytest.raises(LL.LeanOpError, match="2x3"):
        _build("rank_nullity", _refs("A=[[1,2],[3,4]]", "d1"), "rank=2,nullity=$0", ["0"])
    with pytest.raises(LL.LeanOpError, match="rank 0, 1 or 2"):
        _build("rank_nullity", _refs("A=[[1,2,3],[3,4,5]]", "d1"), "rank=3,nullity=$0", ["0"])


def test_rank_one_factorisation_comes_from_the_first_nonzero_row():
    proof = LV._rank_one_proof([0, 0, 0, 2, 4, 6], 2, 3)
    assert "![0, 1] ![2, 4, 6]" in proof and "![1] ![0]" in proof


def test_linear_system_refuses_a_signed_y_coefficient():
    args = _refs("Given 2x+−3y=1, 1x+1y=2.", "n1", "n2", "n3", "n4", "n5", "n6")
    with pytest.raises(LL.LeanOpError, match="operator"):
        _build("linear_system_pp", args, "(value)", ["(1, 1)"])


def test_linear_system_writes_the_operator_before_y():
    args = _refs("Given 2x−3y=1, 1x+1y=2.", "n1", "n2", "n3", "n4", "n5", "n6")
    st = _build("linear_system_mp", args, "(value)", ["(7 / 5, 3 / 5)"]).statement
    assert "2 * x - 3 * y = 1 ∧ 1 * x + 1 * y = 2" in st.signature


def test_rational_sequence_refuses_a_signed_denominator_term():
    args = _refs("Let a_n=(3n+1)/(2n+−5) for n≥1.", "n1", "n2", "n3", "n4")
    with pytest.raises(LL.LeanOpError, match="magnitudes"):
        _build("rational_sequence_bounds", args, "increasing, inf=$0, sup=$1", ["4 / 7", "3 / 2"])


def test_segment_refuses_a_one_that_is_not_one():
    args = _refs("For $x=(2,0)$, $y=(1,0)$, recover $t$ with $z=tx+(2−t)y$ for $z=(3,0)$", *[f"n{k}" for k in range(1, 8)])
    with pytest.raises(LL.LeanOpError, match="1 of"):
        _build("segment_param_ii", args, "t=$0, in segment", ["1"])


def test_poly_terms_reads_the_written_order_and_signs():
    node = T.transcribe("$−3x^3−4x^2+2x+5$").ref("m1")._node()
    assert LV._poly_terms(node) == [("-", 3, 3), ("-", 4, 2), ("+", 2, 1), ("+", 5, 0)]
    node = T.transcribe("$−x^3+x−1$").ref("m1")._node()
    assert LV._poly_terms(node) == [("-", None, 3), ("+", None, 1), ("-", 1, 0)]


def test_poly_terms_refuses_a_repeated_power_and_a_foreign_term():
    with pytest.raises(LL.LeanOpError, match="repeats"):
        LV._poly_terms(T.transcribe("$x^2+3x^2$").ref("m1")._node())
    with pytest.raises(LL.LeanOpError, match="not c"):
        LV._poly_terms(T.transcribe("$x^2+y$").ref("m1")._node())
    with pytest.raises(LL.LeanOpError, match="not an integer"):
        LV._poly_terms(T.transcribe("$x^2+xy$").ref("m1")._node())
    with pytest.raises(LL.LeanOpError, match="signed term"):
        LV._poly_terms(T.transcribe("$x^2+−3x$").ref("m1")._node())


def test_written_chain_wraps_only_an_application():
    terms = [("-", None, 3), ("-", None, 2), ("+", 4, 1), ("+", 2, 0)]
    assert LV._written_chain(terms) == ("((((hasDerivAt_pow 3 x).neg.sub (hasDerivAt_pow 2 x)).add ((hasDerivAt_id x)"
                                        ".const_mul 4)).add_const 2).congr_deriv (by ring)")


def test_cubic_region_refuses_a_quadratic():
    with pytest.raises(LL.LeanOpError, match="cubic"):
        _build("cubic_convex_region", _refs("$3x^2+2x$", "m1"), "convex on [$0,inf)", ["0"])


def test_cubic_region_refutes_the_other_half_line_from_the_right_side():
    b = _build("cubic_convex_region", _refs("$x^3−3x^2$", "m1"), "convex on [$0,inf)", ["1"])
    (label, lines), = b.refutes
    assert label == "convex on (-inf,$0]" and "min v1 1 - 1 ∈ Set.Iic v1" in lines[1]


def test_quadratic_convexity_refuses_a_missing_linear_term():
    with pytest.raises(LL.LeanOpError, match="nonzero"):
        _build("quadratic_convexity", _refs("$3x^2+2$", "m1"), "f''=$0, convex", ["6"])


def test_diagonal_hessian_refuses_a_cross_term_and_a_linear_term():
    with pytest.raises(LL.LeanOpError):
        _build("diagonal_hessian", _refs("$x^2+3xy$", "m1"), "lambda_min=$0, convex", ["2"])
    with pytest.raises(LL.LeanOpError, match="a x\\^2"):
        _build("diagonal_hessian", _refs("$x^2+3y$", "m1"), "lambda_min=$0, convex", ["2"])


def test_box_margin_writes_f6_slacks():
    args = _refs("For the box $−3\\le x\\le2$, $4\\le y\\le10$, give the constraint margin of $z=(−2,5)$",
                 "n5", "n6", "n1", "n2", "n3", "n4")
    st = _build("box_margin_ineq", args, "margin=$0, in D", ["1"]).statement
    assert "min (min (min (z.1 + 3) (2 - z.1)) (z.2 - 4)) (10 - z.2) = 1" in st.signature


def test_normal_text_is_the_f6_form_and_its_chain_has_that_function():
    co = {2: Fraction(-1), 1: Fraction(-5), 0: Fraction(1)}
    assert LV._normal_text(co) == "-x ^ 2 - 5 * x + 1"
    assert LV._normal_chain(co) == ("(((hasDerivAt_pow 2 x).neg.sub ((hasDerivAt_id x).const_mul 5)).add_const 1)"
                                    ".congr_deriv (by ring)")
    assert LV._normal_text({1: Fraction(-10), 0: Fraction(6)}) == "-10 * x + 6"
    assert LV._normal_text({0: Fraction(-10)}) == "-10" and LV._arg("-10") == "(-10)" and LV._arg("8") == "8"


def test_quadratic_convexity_differentiates_the_question_form():
    b = _build("quadratic_convexity", _refs("$−x^2−5x+1$", "m1"), "f''=$0, not convex", ["-2"])
    assert b.proof[:4] == ("have h2 : ∀ x : ℝ, HasDerivAt f (-2 * x - 5) x := fun x : ℝ =>",
                           "  h1 ▸ (((hasDerivAt_pow 2 x).neg.sub ((hasDerivAt_id x).const_mul 5)).add_const 1)"
                           ".congr_deriv (by ring)",
                           "have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => -2 * x - 5) (-2) x := fun x : ℝ =>",
                           "  (((hasDerivAt_id x).const_mul (-2)).sub_const 5).congr_deriv (by ring)")


def test_diagonal_hessian_writes_the_quadratic_form_with_signs():
    b = _build("diagonal_hessian", _refs("$f(x,y)=−x^2+y^2$", "m1"), "lambda_min=$0, not convex", ["-2"])
    assert b.proof[0].endswith("= 2 * (-x ^ 2 + y ^ 2) := by")
    b = _build("diagonal_hessian", _refs("$f(x,y)=5x^2−y^2$", "m1"), "lambda_min=$0, not convex", ["-2"])
    assert b.proof[0].endswith("= 2 * (5 * x ^ 2 - y ^ 2) := by")


def test_rational_sequence_adds_a_negative_infimum():
    args = _refs("Let a_n=(-8n+4)/(2n+2) for n≥1.", "n1", "n2", "n3", "n4")
    b = _build("rational_sequence_bounds", args, "decreasing, inf=$0, sup=$1", ["-4", "-1"])
    assert any("exists_nat_gt (24 / (b + 4))" in ln for ln in b.proof)


def test_even_odd_gap_adds_a_negative_odd_limit():
    args = _refs("A sequence a_n has a_(2k)→-39/9 and a_(2k+1)→-4/3 as k→∞.", "n2", "n3", "n6", "n7")
    st = _build("even_odd_limits", args, "diverges, gap=$0", ["-3"]).statement
    assert "(-39 / 9 : ℝ) + 4 / 3 = -3 ∧" in st.signature


# ---------------------------------------------------------------- W-TR (T-608): 66.1 halfspace_margin


HALF = "For $D=\\{z:4x+4y\\le9\\}$, compute the slack at $z=(0,2)$ and test membership."  # 66.1 seed 16: margin 9 − 8 = 1


def test_halfspace_margin_reads_the_set_builder_and_the_bare_relation():
    """The halfspace is the condition of the set-builder `D=\\{z:…\\}` or the relation written alone; both give one
    statement. The margin c − (a z₁ + b z₂) and the verdict are computed from the question."""
    st = _build("halfspace_margin", _refs(HALF, "m1", "m2", pairs="tuple"), "margin=$0, in D", ["1"]).statement
    assert st.signature == ("theorem t (z : ℝ × ℝ) (h1 : z = (0, 2)) : 9 - (4 * z.1 + 4 * z.2) = 1 ∧ z ∈ "
                            "{(x, y) : ℝ × ℝ | 4 * x + 4 * y ≤ 9} := by")
    bare = "Report the margin of $(−4,4)$ in $−x−4y\\le−3$ and whether it lies in the set."  # −3 − (4 − 16) = 9
    st = _build("halfspace_margin", _refs(bare, "m2", "m1", pairs="tuple"), "margin=$0, in D", ["9"]).statement
    assert "-3 - (-z.1 - 4 * z.2) = 9 ∧ z ∈ {(x, y) : ℝ × ℝ | -x - 4 * y ≤ -3}" in st.signature


@pytest.mark.parametrize("outcome, value, code", [
    ("margin=$0, not in D", ["1"], "verdict_disagrees"),  # the margin is 1 ≥ 0: in D
    ("margin=$0, in D", ["2"], "value_disagrees"),
    ("margin=$0, inside", ["1"], "verdict_outcome"),
])
def test_halfspace_margin_refuses_a_guess_the_question_does_not_give(outcome, value, code):
    with pytest.raises(LL.LeanOpError) as exc:
        _build("halfspace_margin", _refs(HALF, "m1", "m2", pairs="tuple"), outcome, value)
    assert exc.value.code == code


@pytest.mark.parametrize("question, refs, match", [
    ("For the line $3x+3y=5$, give the margin at $z=(1,2)$.", ("m1", "m2"), "not a halfspace"),
    ("For the halfspace $3x+3y\\ge5$, give the margin at $z=(1,2)$.", ("m1", "m2"), "written `a x \\+ b y ≤ c`"),
    ("For the halfspace $3x\\le5$, give the margin at $z=(1,2)$.", ("m1", "m2"), "a linear form in x and y"),
    ("For the halfspace $x^2+y\\le5$, give the margin at $z=(1,2)$.", ("m1", "m2"), "is not a x \\+ b y"),
    ("For the halfspace $x+y\\le5$, give the margin at $w=(1,2)$.", ("m1", "m2"), "is not the point z=\\(p,q\\)"),
])
def test_halfspace_margin_refuses_a_span_that_is_no_halfspace_or_point(question, refs, match):
    with pytest.raises(LL.LeanOpError, match=match):
        _build("halfspace_margin", _refs(question, *refs, pairs="tuple"), "margin=$0, in D", ["1"])
