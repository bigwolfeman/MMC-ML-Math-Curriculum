"""Spec 03 T-604 (W-GEO): the Lean ops of bands 9-11 and 13 (`ops/lean_geometry.py`) and the op lanes that use them.

`fixtures/lean_geometry_pins.json` pins one real draw per `op:` line of the family files (the first draw of seeds
1-400 that selects the line): the question, the DSL answer, the record body, the theorems checked beside `t` and the
answer marks. Every pin is byte for byte the record the template lane wrote at HEAD 29984ba, except the named
improvements of the migration: the 9.4 proof writes each fact as its own `have` (lean-recipes.md §4 F-3, the template's
`nlinarith` line was 172 SmolLM2 tokens), and a vector literal writes a negative element bare, `!₂[-4, 1]`, not
`!₂[(-4), 1]` (F-7, 11.20-11.24). Seeds 1-400 against the template lanes: `ignored/spec03/w-geo/devcmp.py`; the seven
op lines no draw selects: `ignored/spec03/w-geo/rare.py`; kernel: the AFTER admission on the 3070.
W-WARN (2026-10-05) re-pinned the 9.7/9.13 special-right entries (10 value pins, 2 verdict pins): the statement
drops the unused `∠ B A C` hypothesis (`ignored/spec03/w-warn/repin.py`, kernel: the W-WARN AFTER admission).

The other tests each pin one refusal: the op checks a fact of the question before it writes a statement about it.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_geometry as G

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_geometry_pins.json").read_text())
GEO_BANDS = {"9", "10", "11", "13"}
VERDICT_OPS = {n for n, o in LL.LEAN_OPS.items() if o.kind == "verdict"}
FILES = ("band-09-geometry/foundations-strategy.md", "band-09-geometry/beside-claims.md",
         "band-09-11-geometry-siblings/euclidea-circles.md", "band-09-11-geometry-siblings/euclidea-coordinates.md",
         "band-09-11-geometry-siblings/euclidea-triangles.md", "band-13-inequalities/inequality-strategy.md")


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / f for f in FILES])


def _emit(fam, pin):
    lane = fam.blocks[(pin["stage"], pin["lane"])]["lean"]
    assert lane.is_op_lane, f"{pin['stage']} {pin['lane']} is no longer an op lane"
    em = E.emit(lane, pin["question"], pin["guess"], LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))
    return lane, em


@pytest.mark.parametrize("pin", PINS, ids=[f"{p['stage']}-{p['lane']}-s{p['seed']}" for p in PINS])
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert em.body == pin["body"]
    extra, names = E.check_theorems(lane, em)
    assert (extra, list(names)) == (pin["checks"], pin["names"])
    marks = LL.answer_marks(lane, em, pin["question"])
    assert (marks.rule, [em.body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


RARE = {  # op lines no draw of seeds 1-400 selects; ignored/spec03/w-geo/rare.py checks them against the template
    ("9.1", "exterior_angle", "search(r'\\$\\d+π/\\d+\\$.*\\$π/\\d+\\$', q) => exterior_angle_kpi_pi(n1, n2, n3)"),
    ("9.1", "exterior_angle", "search(r'\\$π/\\d+\\$.*\\$\\d+π/\\d+\\$', q) => exterior_angle_pi_kpi(n1, n2, n3)"),
    ("9.1", "remote_from_exterior", "search(r'\\$\\d+π/\\d+\\$.*\\$π/\\d+\\$', q) => remote_from_exterior_kpi_pi(n1, n2, n3)"),
    ("9.1", "remote_from_exterior", "search(r'\\$π/\\d+\\$.*\\$\\d+π/\\d+\\$', q) => remote_from_exterior_pi_kpi(n1, n2, n3)"),
    ("9.2", "same_side", "search(r'\\dπ', q) => same_side_interior_kpi(n2, n3)"),
    ("9.3", "base_from_vertex", "search('π', q) => base_from_vertex_pi(n1)"),
    ("13.8", "sos_two_variable_minimum", "completed_square_min(m1)"),
}


def _op_name(op_line: str) -> str:
    """The op an op line calls: after the last `=>` when the line has a predicate."""
    return re.match(r"\s*([A-Za-z_]\w*)\(", op_line.rsplit("=>", 1)[-1]).group(1)


def test_the_pins_cover_every_op_line_but_the_rare_ones(fam):
    """Value op lines are pinned one by one (PINS); a verdict op line is covered when its op has a draw of every
    outcome in VPINS (one draw per (verdict op, outcome))."""
    pinned = {(p["stage"], p["lane"], p["op_line"]) for p in PINS}
    verdict_ops = {p["op"] for p in VPINS}
    lines = {(lane.header["stage"], lane.header["lane"], o.text) for by_tool in fam.blocks.values() for lane in by_tool.values()
             if lane.is_op_lane and lane.header["tool"] == "lean" and lane.header["stage"].split(".")[0] in GEO_BANDS
             for o in lane.op_lines}
    verdict_lines = {k for k in lines if _op_name(k[2]) in VERDICT_OPS}
    assert lines - verdict_lines - pinned == RARE
    assert pinned <= lines
    assert {_op_name(k[2]) for k in verdict_lines} <= verdict_ops


def test_no_vector_literal_parenthesizes_a_negative_element():
    """lean-recipes F-7: an element of `!₂[…]` is not an argument position, so `-4` stands bare."""
    bodies = [p["body"] for p in PINS if "!₂[" in p["body"]]
    assert len(bodies) >= 6
    assert not any("!₂[(-" in b or ", (-" in b.split("!₂[", 1)[1] for b in bodies)


def test_the_altitude_proof_states_each_fact_on_its_own_line():
    """lean-recipes F-3: the 9.4 bound is `nlinarith` over named facts, not one 172-token line."""
    body = next(p["body"] for p in PINS if p["stage"] == "9.4")
    lines = body.split("\n")
    assert sum(ln.startswith("  have h") for ln in lines) == 5
    assert lines[-1].startswith("  nlinarith [h7, h8, h9, h10, dist_nonneg")


# ---------------------------------------------------------------- the figure machinery

def test_a_signature_splits_into_binder_groups_and_its_conclusion():
    groups, goal = G._split_signature("[Fact (n = 2)] (A B : P) (h1 : f (A) = {x | x ∈ s}) : dist A B = ?1")
    assert groups == ("[Fact (n = 2)]", "(A B : P)", "(h1 : f (A) = {x | x ∈ s})") and goal == "dist A B = ?1"
    assert G._split_signature(": IsLeast {v : ℝ | v = 1} ?1") == ((), "IsLeast {v : ℝ | v = 1} ?1")
    with pytest.raises(ValueError, match="no conclusion"):
        G._split_signature("(A B : P) dist A B = ?1")


def test_a_hypothesis_out_of_order_is_refused_not_renumbered():
    """The figure's proof and `u` name the hypotheses, so `Binders` must number them as the template did."""
    assert G._binders(("(A : P)", "(h1 : A = A)", "(h2 : A = A)")).text == "(A : P) (h1 : A = A) (h2 : A = A)"
    with pytest.raises(LL.LeanOpError, match="is h1 in order"):
        G._binders(("(A : P)", "(h2 : A = A)"))


def test_a_hole_in_a_hypothesis_is_refused():
    fig = G.Figure("s", "(A : P) (h1 : dist A A = ?1) : dist A A = #1", (), "")
    with pytest.raises(LL.LeanOpError, match="hole in a hypothesis"):
        fig.build([_num("5")], [LL.Lit("5")])


def test_a_figure_must_use_exactly_the_numbers_it_takes():
    with pytest.raises(ValueError, match="uses numbers \\[1\\] but takes 2"):
        G._figure("w_geo_test_unused", "ss", ": dist #1 0 = ?1", ("simp",), "", "test")
    with pytest.raises(ValueError, match="spec"):
        G._figure("w_geo_test_spec", "x", ": dist #1 0 = ?1", ("simp",), "", "test")
    assert "w_geo_test_unused" not in LL.LEAN_OPS and "w_geo_test_spec" not in LL.LEAN_OPS
    with pytest.raises(ValueError, match="uses numbers \\[1\\] but takes 2"):
        G._verdict("w_geo_test_v_unused", "ss", ": dist #1 0 = 1", "not", "a", "b", ("simp",), ("simp",), None, "test")
    with pytest.raises(ValueError, match="style 'neg'"):
        G._verdict("w_geo_test_v_style", "s", ": dist #1 0 = 1", "neg", "a", "b", ("simp",), ("simp",), None, "test")
    with pytest.raises(ValueError, match="needs one top-level = or ∈"):
        G._verdict("w_geo_test_v_rel", "s", ": P #1", "rel", "a", "b", ("simp",), ("simp",), None, "test")
    assert not {n for n in G.VERDICTS if n.startswith("w_geo_test")}


def _num(text: str):
    from olympiad_data.tool_records.ops import transcribe as T

    return T.transcribe(f"Let $a={text}$.").ref("n1")


def _lane(block: str):
    return LS.parse_lane(None, 1, block + "\n---")


FORTYFIVE = """stage: 9.7
lane: fortyfive
tool: lean
kind: value
type: expr
hole-type: ℝ
op: fortyfive_hypotenuse(n4, n1, n2, n3)"""


def test_a_special_triangle_reads_its_angles_and_refuses_another_triangle():
    filled, _, _ = LL.compile_lean_lane(_lane(FORTYFIVE), "A $45°$-$45°$-$90°$ triangle has leg $7$. Find the hypotenuse.",
                                        "7√2")
    # W-WARN: the statement leaves out ∠ B A C (the angle sum fixes it; its hypothesis was an unused-variable
    # warning, the trained response), but the op still reads that 45 and refuses a triangle that states another angle
    assert ("theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 45 * π / 180) (h2 : ∠ A C B = 90 * π / 180) "
            "(h3 : dist A C = 7) : dist A B = 7 * √2") in filled.body
    assert "∠ B A C" not in filled.body
    with pytest.raises(LL.LeanOpError, match="n1 is 30, but the figure's proof needs 45"):
        LL.compile_lean_lane(_lane(FORTYFIVE), "A $30°$-$60°$-$90°$ triangle has leg $7$. Find the hypotenuse.", "14")


# ---------------------------------------------------------------- the extremum ops of band 13

def _extremum(opline: str, question: str, guess: str, hole: str = "ℝ", typ: str = "rational"):
    block = f"stage: 13.0\nlane: test\ntool: lean\nkind: value\ntype: {typ}\nhole-type: {hole}\nop: {opline}"
    return LL.compile_lean_lane(_lane(block), question, guess)


def test_an_amgm_minimum_computes_its_witness_from_the_question():
    filled, _, op = _extremum("amgm_reciprocal_min(m1)", "Minimize $x + 49/x$ for positive $x$.", "14")
    assert filled.body.split("\n")[1:] == [
        "theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 49 / x} 14 := by",
        "  refine ⟨⟨7, by norm_num⟩, ?_⟩", "  rintro v ⟨x, h1, rfl⟩", "  field_simp", "  nlinarith [sq_nonneg (x - 7)]"]
    assert E.lean_op_theorems(op)[1] == ("t", "u", "ht")


@pytest.mark.parametrize("opline, question, guess, match", [
    ("amgm_reciprocal_min(m1)", "Minimize $x + 50/x$ for positive $x$.", "10√2", "50 is not a positive integer square"),
    ("amgm_reciprocal_min(m1)", "Minimize $x + 49/x^2$ for positive $x$.", "1", "is not x \\+ k/x"),
    ("amgm_weighted_min(m1)", "Minimize $2x + 30/x^2$ for positive $x$.", "1", "30 is not a positive integer cube"),
    ("ratio_pair_min(m1)", "Minimize $x/y + 2y/x + 3$ for positive $x,y$.", "1", "is not x/y \\+ y/x \\+ c"),
    ("rearrangement_max(m1, m2)", "Find the maximum paired-product sum of $(3,1,2)$ and $(1,2,3)$.", "14",
     "is not sorted ascending"),
    ("linear_max(m1, n3, n4)", "Maximize $x^2+1$ on $[-3,4]$.", "17", "is not linear in one variable"),
    ("linear_max(m1, n3, n4)", "Maximize $2x+1$ on $[5,-4]$.", "11", "is empty"),
    ("reciprocal_max(m1, n2, n3)", "Maximize $1/x$ on $[-3,4]$.", "1", "is not negative"),
    ("reciprocal_max(m1, n2, n3)", "Maximize $2/x$ on $[-3,-1]$.", "-2/3", "is not 1/x"),
    ("abs_max(m1, n3, n4)", "Maximize $|2x+1|$ on $[-3,4]$.", "9", "is not \\|x \\+ c\\|"),
    ("completed_square_min(m1)", "Minimize $x^2+xy+y^2$.", "0", "has a cross term"),
    ("completed_square_min(m1)", "Minimize $2x^2+4x$.", "-2", "the coefficient of x² is not 1"),
    ("completed_square_max(m1)", "Maximize $x^2+4x$.", "4", "the coefficient of x² is not -1"),
    ("sum_squares_min_stated(m1, m2)", "Given real $x+y=4$, minimize $x^2+2y^2$.", "32/3", "is not the sum of squares"),
    ("sum_squares_min(m1)", "Given real $x-y=4$, find the attained square-sum minimum.", "8", "is not x \\+ y"),
    ("product_max(m1, m2)", "For $x+y+z=6$, maximize $xy$.", "9", "must constrain two variables"),
    ("product_max(m1, m2)", "For $x+y=6$, maximize $x^2$.", "9", "is not xy"),
])
def test_an_objective_or_constraint_the_op_does_not_prove_is_refused(opline, question, guess, match):
    with pytest.raises(LL.LeanOpError, match=match):
        _extremum(opline, question, guess, "ℤ" if opline.startswith("rearrangement") else "ℝ",
                  "int" if opline.startswith("rearrangement") else "expr")


# ---------------------------------------------------------------- the verdict figures (bands 9-11)
#
# `fixtures/lean_geometry_verdict_pins.json`: one draw per (verdict op, outcome), emitted through the converted op
# lanes (`ignored/spec03/w-geo/newv/`) in a tree with the verdict routing of `ops/lean.py` and the S3-LQ `lane_spec`
# patch (`ignored/spec03/w-geo/dep/`). Seeds 1-400 there against the template lanes: every record the same, except
# the F-3 split of the 9.4/9.10 refutation and the F-7 vector elements of 10.18/11.21. Until the routing lands the
# family files keep these lanes as template lanes, so the tests call each figure's `build` directly.

VPINS = json.loads((Path(__file__).parent / "fixtures" / "lean_geometry_verdict_pins.json").read_text())
VRARE = {  # outcomes no draw of seeds 1-400 gives (beside lanes: the old lane draws one verdict); exemplar records
    ("common_height_scale_verdict", "consistent equal heights"),
    ("correspondence_scale_verdict", "valid correspondence"),
    ("same_side_parallel_verdict", "not parallel"),
}


def _vbuild(pin):
    from olympiad_data.tool_records.ops import transcribe as T

    atoms = T.transcribe(pin["question"])
    return G.VERDICTS[pin["op"]].build([atoms.ref(r) for r in pin["refs"]], pin["outcome"], [])


@pytest.mark.parametrize("pin", VPINS, ids=[f"{p['op']}-{p['outcome'].replace(' ', '_')}" for p in VPINS])
def test_every_verdict_figure_writes_its_pinned_record(pin):
    built = _vbuild(pin)
    st = built.statement
    assert st.kind == "verdict"
    assert st.body(list(built.proof)) == pin["body"]
    assert {k: s.signature for k, s in built.others} == pin["others"]
    op = E.LeanOp(st, dict(built.others), {}, built.witness, built.uniqueness_proof)
    extra, names = E.lean_op_theorems(op)
    assert (extra, list(names)) == (pin["checks"], pin["names"])


def test_the_verdict_pins_cover_every_outcome_but_the_rare_ones():
    pinned = {(p["op"], p["outcome"]) for p in VPINS}
    every = {(n, lab) for n, v in G.VERDICTS.items() for lab in (v.holds, v.fails)}
    assert every - pinned == VRARE and pinned <= every


def test_the_outcomes_of_a_verdict_figure_are_a_negation_pair():
    """No refutation is written beside `t` (T-405 L-2): the two statements negate each other."""
    for pin in VPINS:
        built = _vbuild(pin)
        (other,) = [s for _, s in built.others]
        assert LS.negation_pair(built.statement.signature, other.signature), pin["op"]


def test_verdict_ops_are_registered_exactly_when_ops_lean_routes_them():
    routed = "verdict" in LL.LEAN_OP_KINDS
    assert {n for n in G.VERDICTS if n in LL.LEAN_OPS} == (set(G.VERDICTS) if routed else set())


def test_a_verdict_figure_refuses_an_outcome_it_does_not_decide_and_a_hole():
    pin = next(p for p in VPINS if p["op"] == "right_angle_verdict")
    with pytest.raises(LL.LeanOpError, match="decides 'right angle' or 'not a right angle', not 'acute'"):
        _vbuild({**pin, "outcome": "acute"})
    from olympiad_data.tool_records.ops import transcribe as T

    args = [T.transcribe(pin["question"]).ref(r) for r in pin["refs"]]
    with pytest.raises(LL.LeanOpError, match="no holes; the lane gives 1"):
        G.VERDICTS["right_angle_verdict"].build(args, "right angle", [LL.Lit("1")])


def test_the_hypotenuse_verdict_reads_its_angles_and_refuses_another_triangle():
    pin = next(p for p in VPINS if p["op"] == "thirty_sixty_hypotenuse_verdict")
    assert "(h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = " in pin["body"]
    assert "∠ B A C" not in pin["body"]  # W-WARN: the 30° is read and checked, not stated (the angle sum fixes it)
    with pytest.raises(LL.LeanOpError, match="is 45, but the figure's proof needs 30"):
        _vbuild({**pin, "question": pin["question"].replace("30°", "45°", 1)})


def test_the_altitude_refutation_states_each_fact_on_its_own_line():
    """lean-recipes F-3: the template's refutation was one `nlinarith` line of 164 SmolLM2 tokens."""
    body = next(p["body"] for p in VPINS if p["op"] == "altitude_verdict" and p["outcome"] == "reject altitude claim")
    assert body.split("\n")[-1] == "  nlinarith [h8, h9, h10, h11, dist_comm D B]"
    assert sum(ln.startswith("  have h") for ln in body.split("\n")) == 5
