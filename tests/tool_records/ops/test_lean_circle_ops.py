"""Spec 03 T-703 (W-G10): the Lean op lanes of 9.8, 9.9 and 10.1-10.13 and the ops they call in `ops/lean_geometry.py`.

`fixtures/lean_circle_pins.json` pins one real draw per (`op:` line, outcome) of the four W-G10 family files: the
first draw of seeds 1-400 that the lane admits and that selects the line, and for a verdict lane also its beside
exemplar (the outcome the old lane never draws). Each pin holds the question, the guess, the record body, the
theorems checked beside `t` and the answer marks. Every pinned body is a record the AFTER admission kernel-checked
on the 3070 (`ignored/spec03/w-g10/mkpins.py` writes the file). Two op lines no draw selects are checked by
`ignored/spec03/w-g10/lean/ev/rare.lean`.

The other tests pin what the ops compute: a value op refuses a guess that is not its value, a verdict op refuses
the other label, and an op refuses a figure that does not exist before it writes a statement about it.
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

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_circle_pins.json").read_text())
FILES = ("band-09-geometry/missing-topics.md", "band-10-circle-geometry/circle-strategy.md",
         "band-10-circle-geometry/missing-topics.md", "band-10-circle-geometry/trig-bridge.md")
STAGES = {"9.8", "9.9"} | {f"10.{i}" for i in range(1, 14)}
RARE = {  # op lines no draw of seeds 1-400 selects (lean/ev/rare.lean kernel-checks one record of each)
    ("10.10", "inverse_cos_exact_angle", "search(r'cos\\(t\\)=−√', q) => cos_solve_negsqrt(m2, n1, n2)"),
    ("10.13", "reject_degenerate_triangle", "triangle_sas_verdict_deg(n1, n2, n3)"),
}
# The base op `intersecting_chords` (`_figure`, T-604) writes the guess into its hole and leaves the refusal of a
# wrong value to the kernel (lean/ev/wrong_chords.lean: `linarith failed`); every other value op here computes.
GUESS_IN_HOLE = {"intersecting_chords"}


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / f for f in FILES])


def _lane(fam, stage, lane):
    lane = fam.blocks[(stage, lane)]["lean"]
    assert lane.is_op_lane, f"{stage} {lane} is not an op lane"
    return lane


def _emit(fam, pin, guess=None, question=None):
    lane = _lane(fam, pin["stage"], pin["lane"])
    return lane, E.emit(lane, question or pin["question"], pin["guess"] if guess is None else guess,
                        LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))


def _op_name(op_line: str) -> str:
    return re.match(r"\s*([A-Za-z_]\w*)\(", op_line.rsplit("=>", 1)[-1]).group(1)


@pytest.mark.parametrize("pin", PINS, ids=[f"{p['stage']}-{p['lane']}-s{p['seed']}-{p['outcome']}" for p in PINS])
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert (em.kind, em.outcome) == (pin["kind"], pin["outcome"])
    assert em.body == pin["body"]
    extra, names = E.check_theorems(lane, em)
    assert (extra, list(names)) == (pin["checks"], pin["names"])
    marks = LL.answer_marks(lane, em, pin["question"])
    assert (marks.rule, [em.body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


def test_the_pins_cover_every_op_line_and_both_outcomes_of_every_verdict_lane(fam):
    lines = {(lane.header["stage"], lane.header["lane"], o.text) for by in fam.blocks.values() for lane in by.values()
             if lane.header["stage"] in STAGES and lane.is_op_lane for o in lane.op_lines}
    pinned = {(p["stage"], p["lane"], p["op_line"]) for p in PINS}
    assert pinned <= lines and lines - pinned == RARE
    for stage, lane in {(p["stage"], p["lane"]) for p in PINS if p["kind"] == "verdict"}:
        labels = {p["outcome"] for p in PINS if (p["stage"], p["lane"]) == (stage, lane)}
        assert len(labels) == 2, f"{stage} {lane} pins only {labels}"


def _wrong(guess: str) -> str:
    """The guess with its first number raised by one (`68°` → `69°`, `3π/4` → `4π/4`, `±60` → `±61`); a guess
    with no digit (`π`) becomes twice itself (`2π`)."""
    m = re.search(r"\d+", guess)
    if m is None:
        return "2" + guess
    return guess[:m.start()] + str(int(m.group()) + 1) + guess[m.end():]


VALUE_PINS = [p for p in PINS if p["kind"] == "value" and _op_name(p["op_line"]) not in GUESS_IN_HOLE]


@pytest.mark.parametrize("pin", VALUE_PINS, ids=[f"{p['stage']}-{p['lane']}-s{p['seed']}" for p in VALUE_PINS])
def test_a_value_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


def test_the_guess_in_hole_op_is_the_only_value_op_that_does_not_compute():
    ops = {_op_name(p["op_line"]) for p in PINS if p["kind"] == "value"}
    assert GUESS_IN_HOLE <= ops
    assert len(VALUE_PINS) == sum(p["kind"] == "value" for p in PINS) - sum(
        _op_name(p["op_line"]) in GUESS_IN_HOLE for p in PINS)


VERDICT_PINS = [p for p in PINS if p["kind"] == "verdict"]


@pytest.mark.parametrize("pin", VERDICT_PINS, ids=[f"{p['stage']}-{p['lane']}-{p['outcome']}" for p in VERDICT_PINS])
def test_a_verdict_op_refuses_the_label_its_numbers_do_not_give(fam, pin):
    other = next(p["outcome"] for p in VERDICT_PINS
                 if (p["stage"], p["lane"]) == (pin["stage"], pin["lane"]) and p["outcome"] != pin["outcome"])
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=other)
    assert exc.value.code == "verdict_disagrees", exc.value.detail


@pytest.mark.parametrize("stage, lane, question, guess, match", [
    # 9.9: the angle-bisector ops build the triangle, so the sides must satisfy the strict triangle inequality
    ("9.9", "recover_ab", "Angle bisector $AD$ gives $BD=18$, $DC=20$, and $AC=10$. Solve for $AB$.", "9", "triangle"),
    # 10.5: a secant with PA = PB meets the circle once; it is no secant
    ("10.5", "secant_from_tangent", "From $P$, tangent $PT=100$ and secant near segment $PA=100$. Determine whole "
     "secant $PB$.", "100", "meets the circle once"),
    # 10.8: the two arcs of a tangent and a secant are disjoint, so they sum to less than 360°
    ("10.8", "external_angle_from_arcs",
     "From exterior point $P$, a secant and tangent intercept arcs $358°$ and $356°$. Find $m\\angle P$.", "1°", "near \\+ far < 2π"),
    # 10.6: two tangents of length PA have a chord AB < 2·PA
    ("10.6", "equal_tangents", "Tangents from $P$ touch a circle at $A,B$. If $PA=57$ and $AB=1,000$, calculate "
     "$PA+PB+AB$.", "1,114", "at most 114 apart"),
    # 10.13: an included angle outside [0, π] is no angle of a triangle
    ("10.13", "reject_degenerate_triangle", "$a=4$, $b=7$, included angle $200°$. Accept or reject?", "reject",
     "not in \\[0, π\\]"),
])
def test_an_op_refuses_a_figure_that_does_not_exist(fam, stage, lane, question, guess, match):
    with pytest.raises(E.EmitError, match=match) as exc:
        E.emit(_lane(fam, stage, lane), question, guess, LS.DrawKey(stage, lane, 0))
    assert exc.value.code == "op_arg_type"


def test_the_degenerate_predicates_drop_exactly_the_draws_the_ops_refuse(fam):
    """A `degenerate:` predicate is the op's own refusal, written where admission reads it: no admitted draw of a
    pinned lane is refused, and the pins of a lane with a predicate are draws it admits."""
    from olympiad_data.tool_records import admission as AD

    class _D:
        def __init__(self, q):
            self.question, self.answer = q, ""

    for pin in PINS:
        lane = _lane(fam, pin["stage"], pin["lane"])
        assert not AD.predicate_hit(lane, _D(pin["question"])), (pin["stage"], pin["lane"], pin["seed"])
    lane = _lane(fam, "10.5", "secant_from_tangent")
    assert AD.predicate_hit(lane, _D("From $P$, tangent $PT=100$ and secant near segment $PA=100$. Determine whole "
                                     "secant $PB$."))


# One census draw (seeds 1-400) per lane whose answer is a number the question writes (a unit or repeated segment,
# a right angle (its own supplement), the angle 0, `cos t = 1`, `sin t = 0`, A = B in the law of sines), and one draw of the same lane that is kept.
COPY_DRAWS = [
    ("10.2", "opposite_angle", "In cyclic quadrilateral $ABCD$, $∠A=90°$. Obtain opposite $∠C$.", "90°",
     "In cyclic quadrilateral $ABCD$, $∠A=135°$. Recover opposite $∠C$."),
    ("10.4", "intersecting_chords", "Chords $AB$ and $CD$ meet at $P$. If $PA=1$, $PB=2$, and $PC=1$, recover $PD$.",
     "2", "Chords $AB$ and $CD$ meet at $P$. If $PA=5$, $PB=49$, and $PC=1$, calculate $PD$."),
    ("10.4", "solve_first_segment", "Two chords meet at $P$. If $PB=100$, $PC=100$, and $PD=10$, find $PA$.", "10",
     "Two chords meet at $P$. If $PB=999$, $PC=1$, and $PD=4,995$, determine $PA$."),
    ("10.4", "recover_product",
     "At an interior point $P$, chord segments $PA=10$ and $PB=1$. Obtain the matching product on any other chord.",
     "10", "At an interior point $P$, chord segments $PA=100$ and $PB=11$. Calculate the matching product on any "
     "other chord."),
    ("10.5", "compare_two_secants",
     "Two secants leave point $P$. One has near-whole product $1\\cdot100$. What is the other product.", "100",
     "Two secants leave point $P$. One has near-whole product $9\\cdot16$. Give the other product."),
    ("10.7", "equal_powers",
     "Point $P$ has equal powers to two circles. If one power is $1\\cdot2$ and the other is $1x$, recover $x$.", "2",
     "Point $P$ has equal powers to two circles. If one power is $5\\cdot49$ and the other is $1x$, calculate $x$."),
    ("10.7", "recover_first_factor", "Point $P$ lies on a radical axis: $y\\cdot100=100\\cdot10$. Find $y$.", "10",
     "Point $P$ lies on a radical axis: $y\\cdot999=1\\cdot4,995$. Determine $y$."),
    ("10.7", "same_point_two_secants",
     "From the same point $P$, two secants have products $100\\cdot50$ and $100x$. What is $x$.", "50",
     "From the same point $P$, two secants have products $10\\cdot24$ and $4x$. Give $x$."),
    ("10.11", "law_sines_radian", "Find $b$ if $a=8$, $A=π/4$, $B=π/4$.", "8",
     "Calculate $b$ if $a=6$, $A=π/6$, $B=π/3$."),
    ("10.13", "law_sines_radian", "Find side $b$ from law of sines with $a=6$, $A=π/6$, $B=π/6$.", "6",
     "$a=5$, angles $A=π/6$ and $B=π/2$. Compute side $b$."),
    ("10.12", "degree_radian_value", "$x=0°$. Find $sin(x)$.", "0", "$x=30°$. Find $sin(x)$."),
    ("10.12", "tan_defined_ratio", "Find the tangent value at $0$.", "0", "Compute $tan(7π/6)$."),
    ("10.13", "slope_angle_defined", "A line makes angle $0$ with the positive x-axis. Find slope.", "0",
     "A line makes angle $π/4$ with the positive x-axis. Find slope."),
    ("10.10", "inverse_cos_exact_angle", "If $cos(t)=1$ and $0≤t≤π$, solve for $t$ in rad.", "0",
     "If $cos(t)=−1/2$ and $0≤t≤π$, give $t$ in rad."),
    ("10.10", "inverse_sin_exact_angle", "If $sin(t)=0$ and $|t|≤π/2$, recover $t$ in rad.", "0",
     "If $sin(t)=√3/2$ and $|t|≤π/2$, compute $t$ in rad."),
    ("10.11", "inverse_cos_exact", "Solve for $t$ if $0≤t≤π/2$ and $cos(t)=1$.", "0",
     "Give $t$ if $0≤t≤π/2$ and $cos(t)=0$."),
    ("10.12", "inverse_arcsin_range", "$sin(t)=0$ and $−π/2≤t≤π/2$. Find $t$.", "0",
     "$sin(t)=−1/2$ and $−π/2≤t≤π/2$. Find $t$."),
    ("10.12", "inverse_arccos_range", "$cos(t)=1$ and $0≤t≤π$. Find $t$.", "0", "$cos(t)=0$ and $0≤t≤π$. Find $t$."),
]


@pytest.mark.parametrize("stage, lane, dropped, answer, kept", COPY_DRAWS, ids=[f"{c[0]}-{c[1]}" for c in COPY_DRAWS])
def test_a_degenerate_predicate_drops_the_draw_whose_answer_the_question_writes(fam, stage, lane, dropped, answer,
                                                                              kept):
    """STYLE §6.4: an instance whose answer is copyable on this draw only is `degenerate`. The dropped draw writes its
    answer as a number of the question; the kept draw of the same lane is admitted."""
    from olympiad_data.tool_records import admission as AD

    class _D:
        def __init__(self, q):
            self.question, self.answer = q, ""

    block = fam.blocks[(stage, lane)]["lean"]
    assert re.search(rf"(?<![\d/π])\$?{re.escape(answer)}(?![\d/])", dropped.replace("$", " ")), dropped
    assert AD.predicate_hit(block, _D(dropped)) == "degenerate_instance"
    assert AD.predicate_hit(block, _D(kept)) is None
