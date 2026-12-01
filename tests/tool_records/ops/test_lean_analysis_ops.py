"""Spec 03 T-607 (W-LA): the Lean ops of bands 32, 65-66 and 71 (`ops/lean_analysis.py`) and the op lanes that use them.

`fixtures/lean_analysis_pins.json` pins one real draw per `op:` line of the family files (seeds 1-60, the first draw the
line selects): the question, the DSL answer, the record body and the theorems checked beside `t`. A pin with
`same_as_template` is byte for byte the body the template lane wrote at HEAD 29984ba; the others are the named
improvements of the migration (lean-recipes F-6 `x - (-c)` written `x + c`, `sq_nonneg x` for a point 0, `1 / x` for the
template's `1 / (x)`, no parentheses around an atomic `abs_cases` argument, the Python variant the draw key picks;
71.13 and 71.15 state the asked set without the question's unused sequence hypothesis, whose unused-variable warning
was the template record's kernel response).
Seeds 1-400 against the template lanes: `ignored/spec03/w-la/devcmp.py`; kernel: the AFTER admission on the 3070.
W-TR (T-608, 2026-10-06) added the pins of 65.1 reciprocal_min_gate, 65.2 finite_negative_max and finite_tie_argmax,
65.3 quadratic_vertex_interval_endpoint and 65.5 decreasing/increasing_endpoint_max (their questions write `\\max e`,
`\\min(e)`, `\\arg\\max e`, read as the transcriber's `Extremum` atom); three of their op lines first select a draw
past seed 60 (65.1 seed 66, `1 / x` for the template's `1 / (x)`; 65.3 seed 238; 65.5 seed 78), so they are pinned
there. Template lanes before the migration: `fixtures/lean_template_lanes_65_66.md`.
W-API2 (maintainer ruling 6, 2026-11-06) added the pins of the Python halves of the 32.9 and 32.12 dual lanes
(`rank_nullity_columns`, `det_rank`, `ops/linalg_b.py`): the first seed of 1-60 whose dual key picks Python.

The other tests each pin one refusal: the op checks a fact of the question before it writes a statement about it.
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
from olympiad_data.tool_records.ops import lean_analysis as LA  # noqa: F401  (registers the ops until ops/lean.py imports it)
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_analysis_pins.json").read_text())
DIRS = ("band-32-linear-algebra", "band-65-66-optimization", "band-71-84-siblings")


@pytest.fixture(scope="module")
def fam():
    return F.load_family(sorted(p for d in DIRS for p in (F.TRACES / d).glob("*.md")))


def _emit(fam, pin):
    lane = fam.blocks[(pin["stage"], pin["lane"])][pin["tool"]]
    assert lane.is_op_lane, f"{pin['stage']} {pin['lane']} is no longer an op lane"
    key = LS.DrawKey(pin["stage"], pin["lane"], pin["seed"])
    return lane, E.emit(lane, pin["question"], pin["guess"], key)


@pytest.mark.parametrize("pin", PINS, ids=[f"{p['stage']}-{p['lane']}-s{p['seed']}" for p in PINS])
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert em.body == pin["body"]
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    if pin["tool"] == "lean":
        extra, names = E.check_theorems(lane, em)
        assert extra == pin["checks"] and list(names) == pin["names"]


def test_the_pins_cover_every_op_line_but_the_rare_ones(fam):
    """An op line no pin reaches is a line seeds 1-60 never select; the six below are named so a new one is seen.
    Verdict op lines (`ops/lean_analysis_verdict.py`) have their own pins (test_lean_analysis_verdict_ops.py)."""
    rare = {("65.3", "op: search('^With', q) and len(n) == 5 => linear_min_icc(m2, n4, n5)"),
            ("65.3", "op: linear_min_icc(m1, n2, n3)"), ("65.4", "op: quartic_max_icc(m1, n3, n4)"),
            ("65.5", "op: linear_sup_ioo(m1, n1, n2)"),
            ("66.5", "op: search('x\\\\+\\\\dy=', q) => hyperplane_projection_b(n1, n2, n3, n4)"),
            ("71.19", 'op: "(x)" in q and "/(n*" in q => series_radius_none_n(n2, n3)')}
    pinned = {(p["stage"], "op: " + p["op_line"]) for p in PINS}
    lines = {(lane.header["stage"], "op: " + o.text) for by_tool in fam.blocks.values() for lane in by_tool.values()
             for o in lane.op_lines
             if lane.header.get("tool") != "lean" or LL.LEAN_OPS[o.call[1]].kind != "verdict"}
    assert lines - pinned == rare


def _lane(text: str):
    return LS.parse_lane(None, 1, text + "\n---")


ARGSET = """stage: 66.3
lane: stationary_global_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
declare: functions=f
op: OPLINE"""


def _argset(opline: str, question: str, guess: str):
    return LL.compile_lean_lane(_lane(ARGSET.replace("OPLINE", opline)), question, guess)


def test_the_point_minus_a_negative_is_written_as_a_sum_and_the_point_0_as_x():
    """lean-recipes F-6: `sq_nonneg (x - (-5))` is `sq_nonneg (x + 5)`, `sq_nonneg (x - 0)` is `sq_nonneg x`."""
    filled, _, _ = _argset("vertex_min_range(m1)", "Find the global minimum of the convex function $(x+5)^2−5$.",
                           "−5 at x=−5")
    assert "nlinarith [sq_nonneg (x + 5)]" in filled.body and "(-5)" not in filled.body.split(":= by")[1]
    filled, _, _ = _argset("vertex_min_range(m1)", "Use stationarity to optimize $f(x)=x^2+1$.", "1 at x=0")
    assert "nlinarith [sq_nonneg x]" in filled.body


def test_the_domain_binder_comes_first_when_the_question_states_the_domain_first():
    d_first, _, _ = _argset("vertex_max_icc(m2, n1, n2)", "For $D=[2,9]$, compute the maximum of $−x^2+10x$.",
                            "25 at x=5")
    f_first, _, _ = _argset("vertex_max_icc(m1, n3, n4)", "Maximize $f(x)=−x^2+10x$ on $[2,9]$.", "25 at x=5")
    assert "theorem t (D : Set ℝ) (h1 : D = Set.Icc 2 9) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => -x ^ 2 + 10 * x)" in d_first.body
    assert "theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -x ^ 2 + 10 * x) (D : Set ℝ) (h2 : D = Set.Icc 2 9)" in f_first.body


@pytest.mark.parametrize("opline, question, guess, match", [
    ("vertex_min_range(m1)", "Minimize $f(y)=y^2+1$.", "1 at x=0", "is not `f\\(x\\) = e`"),
    ("vertex_min_range(m1)", "Minimize $x^2+a$.", "0 at x=0", "a function of x alone"),
    ("vertex_min_range(m1)", "Minimize $x^2−1$.", "−1 at x=−1,1", "is not one point"),
    ("finite_min_fractions(m1, n2, n3, n4, n5, n6)", "Enumerate $6x$ on ${1/2,3/2,5/2}$ and return the min.", "3 at x=1/2",
     "in \\(numerator, denominator\\) pairs"),
    ("finite_min_punctured(m1, n2, n3, n4)", "Minimize $x^2+1$ over $x\\in{1,2,3}$.", "2 at x=1", "rational zero"),
    ("finite_min_nonneg(m1, n2, n3, n4)", "Minimize $x^2+1$ over $x\\in{1,2,3}$.", "2 at x=1", "has no √x"),
    ("cubic_min_icc(m1, n3, n4)", "Minimize $f(x)=x^3+3x$ on $[−2,4]$.", "−14 at x=−2", "is not x\\^3 - p\\*x"),
    ("quartic_max_icc(m1, n3, n4)", "Maximize $f(x)=−(x−3)^2−1$ on $[1,5]$.", "−1 at x=3", "terms `\\(·\\)\\^4`"),
    ("abs_min_range(m1)", "Minimize $x^2+1$ using subgradients.", "1 at x=0", "0 absolute values"),
    ("max_affine_min_range(m1)", "Find the global minimum of $x^2+1$ exactly.", "1 at x=0", "is not `\\\\max"),
])
def test_an_objective_the_op_does_not_read_is_refused(opline, question, guess, match):
    with pytest.raises(LL.LeanOpError, match=match):
        _argset(opline, question, guess)


def test_a_cubic_tie_takes_the_double_root_and_the_other_point():
    """x^3 - 3x on [-2, 4]: min -2 at -2 (endpoint) and 1 (stationary); f x + 2 = (x + 2)(x - 1)^2."""
    filled, _, _ = _argset("cubic_min_icc(m1, n3, n4)",
                           "Compute the boundary and stationary candidates for $x^3−3x$ on $[−2,4]$ and give the min.",
                           "−2 at x=−2,1")
    assert "refine ⟨⟨⟨1, by norm_num, by norm_num⟩, ?_⟩, ?_⟩" in filled.body
    assert "have h8 : (x + 2) * (x ^ 2 - 2 * x + 1) = 0 := by linear_combination h7" in filled.body
    filled, _, _ = _argset("cubic_min_icc(m1, n3, n4)", "Minimize $f(x)=x^3−12x$ on $[−5,3]$.", "−65 at x=−5")
    assert "have h8 : (x + 5) * (x ^ 2 - 5 * x + 13) = 0 := by linear_combination h7" in filled.body


VEC = """stage: 32.1
lane: stage32_vector_operations
tool: lean
kind: value
type: TYPE
hole-type: HOLE
op: OPLINE"""


def _vec(opline, question, guess, typ="vector", hole="Fin 3 → ℤ"):
    return LL.compile_lean_lane(_lane(VEC.replace("OPLINE", opline).replace("TYPE", typ).replace("HOLE", hole)),
                                question, guess)


@pytest.mark.parametrize("opline, question, guess, typ, hole, match", [
    ("vector_add_scaled(d1, d2, n5)", "Compute v+c·w componentwise. Data: v=[1,2], w=[3,4], c=2.", "[7,10]",
     "vector", "Fin 3 → ℤ", "must have 3 components"),
    ("matrix_det(d1)", "Compute det(A). Data: A=[[1,2,3],[4,5,6]].", "0", "int", "ℤ", "the op needs a square one"),
    ("matrix_det(d1)", "Compute det(A). Data: A=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]].", "1", "int", "ℤ",
     "decides 2x2 and 3x3"),
    ("matrix_det(d1)", "Compute det(A). Data: A=[[1.5,2],[3,4]].", "0", "int", "ℤ", "is a decimal"),
    ("matrix_mul_vec(d1, d2)", "Compute the image Ax. Data: A=[[1,2],[3,4]], x=[1,2,3].", "[5,11]", "vector",
     "Fin 2 → ℤ", "x must have 2 components"),
    ("matrix_add_scaled(d1, d2, n8)", "Compute A+c·B entrywise. Data: A=[[1,2],[3,4]], B=[[1,2],[3]], c=2.", "[[3]]",
     "matrix", "Matrix (Fin 2) (Fin 2) ℤ", "rows differ in length"),
])
def test_a_structure_of_the_wrong_shape_is_refused(opline, question, guess, typ, hole, match):
    with pytest.raises(LL.LeanOpError, match=match):
        _vec(opline, question, guess, typ, hole)


SEQ = """stage: 71.12
lane: verified_goal_sibling_71_12
tool: lean
kind: value
type: TYPE
hole-type: HOLE
op: OPLINE"""


def test_a_sequence_whose_leading_coefficient_is_negative_is_refused():
    lane = _lane(SEQ.replace("OPLINE", "epsilon_tail_least_n(n1, n2, n3, n4, n8)").replace("TYPE", "int")
                 .replace("HOLE", "ℕ"))
    q = "Let a_n=(-3n+2)/(4n+1) for n≥1. Find the least N≥1 such that |a_n-L|<1/100 for every n≥N, where L is the limit of a_n."
    with pytest.raises(LL.LeanOpError, match="positive numerals"):
        LL.compile_lean_lane(lane, q, "5")


def test_a_power_series_whose_exponent_is_not_2n_is_refused():
    lane = _lane(SEQ.replace("OPLINE", "series_radius_plus_plain(n2, n3, n4)").replace("TYPE", "int").replace("HOLE", "ℝ"))
    with pytest.raises(LL.LeanOpError, match="the exponents must be 2"):
        LL.compile_lean_lane(lane, "Find the radius of convergence R of the power series Σ_(n≥0)(x+1)^(3n)/(4^n).", "2")


PROJ = """stage: 66.5
lane: box_projection
tool: lean
kind: value
type: tuple
hole-type: ℝ × ℝ
op: OPLINE"""


def test_the_projection_point_is_computed_from_the_question():
    """The nearest point the proof names is the clamp / the hyperplane formula of the stated numbers, the template's
    `{= e}` slots; the kernel then compares it with the guessed point."""
    filled, _, _ = LL.compile_lean_lane(_lane(PROJ.replace("OPLINE", "box_projection(n1, n2, n3, n4, n5, n6)")),
                                        "Project $z=(10,2)$ onto the box $[4,9]\\times[−3,0]$.", "(9,0)")
    assert "have h8 := h7 9 p2" in filled.body and "have h9 := h7 p1 0" in filled.body
    filled, _, _ = LL.compile_lean_lane(
        _lane(PROJ.replace("OPLINE", "hyperplane_projection_ab(n1, n2, n3, n4, n5)")),
        "Project $z=(2,3)$ onto the hyperplane $3x+2y=1$.", "(−7/13,17/13)")
    k = Fraction(3 * 2 + 2 * 3 - 1, 13)
    assert (2 - 3 * k, 3 - 2 * k) == (Fraction(-7, 13), Fraction(17, 13))
    assert "have h5 := h4 (-7 / 13) (17 / 13) (by norm_num)" in filled.body
    assert "sq_nonneg (p1 + 7 / 13), sq_nonneg (p2 - 17 / 13)" in filled.body


def test_the_quartic_hint_writes_the_question_shift_in_the_f6_form():
    """`-(x--1)^4+2`: the statement keeps the question's `x - -1`, the nlinarith hint writes `x + 1` (lean-recipes F-6);
    a base that is not `x - s` is refused."""
    node = T.transcribe("Find the maximum of $−(x−−1)^4+2$ over $[−4,2]$.").ref("m1")._node()
    assert LA._monic_shift(LA._power_base(node, 4)).text == "x + 1"
    node = T.transcribe("Find the maximum of $−(x−3)^4+1$ over $[0,5]$.").ref("m1")._node()
    assert LA._monic_shift(LA._power_base(node, 4)).text == "x - 3"
    with pytest.raises(LL.LeanOpError, match="not x - s"):
        LA._monic_shift(LA._power_base(T.transcribe("Find the maximum of $−(2x−1)^4$ on $[0,1]$.").ref("m1")._node(), 4))


# ---------------------------------------------------------------- W-TR (T-608): extremum spans and the exact value check


@pytest.mark.parametrize("opline, question, guess, match", [
    # the extremum span asks for the other extremum than the op states
    ("quadratic_max_icc(m2, n1, n2)", "For $[−6,−5]$, compute $\\min ((x+2)^2−6)$.", "3 at x=−5", "asks for the minimum"),
    ("finite_min_punctured(m2, n1, n2, n3)", "For $D={−2,0,2}$, compute $\\max 1/(x−3)$.", "−1/3 at x=0",
     "asks for the maximum"),
    ("finite_max_tie(m2, n1, n2, n3)", "Over ${−1,0,1}$, compute $\\arg\\min x^2$.", "0 at x=0", "asks for the minimum"),
])
def test_an_extremum_span_that_asks_for_the_other_extremum_is_refused(opline, question, guess, match):
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _argset(opline, question, guess)
    assert exc.value.code == "op_arg_type"


def test_an_op_that_states_no_extremum_refuses_an_extremum_span():
    span = T.transcribe("Over ${−1,0,1}$, compute $\\max x^2$.").ref("m2")
    assert LA._objective(span, "max")[0].text == "x ^ 2"
    with pytest.raises(LL.LeanOpError, match="the op states no extremum"):
        LA._objective(span)


@pytest.mark.parametrize("opline, question, guess, match", [
    # a listed finite domain: the wrong point, a missing tie point, the wrong value
    ("finite_min_punctured(m2, n1, n2, n3)", "For $D={−2,0,2}$, compute $\\min 1/(x−3)$.", "−1/3 at x=0",
     r"minimum -1 at \{2\}; the guess states -1/3 at \{0\}"),
    ("finite_max_tie(m2, n1, n2, n3)", "Over ${−1,0,1}$, compute $\\arg\\max x^2$.", "1 at x=1",
     r"maximum 1 at \{-1, 1\}; the guess states 1 at \{1\}"),
    ("finite_max(m2, n1, n2, n3)", "Over ${−2,1,6}$, compute $\\max(−x^2−4)$.", "−4 at x=1", "maximum -5 at"),
    # a closed interval: the other end
    ("linear_max_icc(m2, n1, n2)", "For $[−4,2]$, compute $\\max(−5x+8)$.", "−2 at x=2", r"maximum 28 at \{-4\}"),
    ("quadratic_min_icc(m1, n4, n5)", "Minimize $f(x)=(x+3)^2+3$ on $[0,4]$.", "52 at x=4", r"minimum 12 at \{0\}"),
    # over ℝ and an open interval the extremum must be attained
    ("vertex_min_range(m1)", "Minimize $f(x)=−x^2+1$.", "1 at x=0", "has no minimum over ℝ"),
    ("vertex_max_ioo(m1, n3, n4)", "Maximize $−x^2+8x$ on $(5,7)$.", "15 at x=5", "attains no maximum on"),
])
def test_a_guess_the_question_does_not_give_is_refused(opline, question, guess, match):
    """The op computes the extremum and its points from the question's objective and domain (exact) and refuses a
    guess that states others, so a wrong DSL answer stops at the op, not at the kernel."""
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _argset(opline, question, guess)
    assert exc.value.code == "value_disagrees"


def test_a_pole_inside_a_plain_finite_domain_is_refused():
    """Lean's `1 / 0 = 0` would give f a value at its pole: a plain domain must not hold it (the punctured op drops it)."""
    with pytest.raises(LL.LeanOpError, match="undefined at 3") as exc:
        _argset("finite_max(m2, n1, n2, n3)", "Over ${0,1,3}$, compute $\\max 1/(x−3)$.", "−1/3 at x=0")
    assert exc.value.code == "op_arg_type"
    filled, _, _ = _argset("finite_min_punctured(m2, n1, n2, n3)", "For $D={0,1,3}$, compute $\\min 1/(x−3)$.",
                           "−1/2 at x=1")
    assert "IsLeast (f '' (D \\ {3})) (-1 / 2)" in filled.body
