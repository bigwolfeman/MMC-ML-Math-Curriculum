"""Spec 03 T-703 (W-G21): the Lean op lanes of 21.1-21.15 and the ops of `ops/lean_geometry_synth.py`.

`fixtures/lean_synth_pins.json` pins one real draw per `op:` line of `band-21-geometry-proofs/synthesis-deep.md`: the
first draw of seeds 1-400 that the lane admits and that selects the line, or the lane's beside exemplar when no old
draw compiles. Each pin holds the question, the guess, the record body, the theorems checked beside `t` and the
answer marks (`ignored/spec03/w-g21/tools/mkpins.py` writes the file). The AFTER admission kernel-checked every
admitted body on the 3070; the beside bodies were kernel-checked by the linter.

The other tests pin what the ops compute: a value op refuses a guess that is not its value, an op refuses a figure
that does not exist before it writes a statement about it, and a `degenerate:` predicate drops the draws whose answer
the question writes.
"""
from __future__ import annotations

import json
import re
from fractions import Fraction
from pathlib import Path

import pytest

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_synth_pins.json").read_text())
FILE = "band-21-geometry-proofs/synthesis-deep.md"
STAGES = {f"21.{i}" for i in range(1, 16)}


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / FILE])


def _lane(fam, stage, lane):
    lane = fam.blocks[(stage, lane)]["lean"]
    assert lane.is_op_lane, f"{stage} {lane} is not an op lane"
    return lane


def _emit(fam, pin, guess=None):
    lane = _lane(fam, pin["stage"], pin["lane"])
    return lane, E.emit(lane, pin["question"], pin["guess"] if guess is None else guess,
                        LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))


@pytest.mark.parametrize("pin", PINS, ids=[f"{p['stage']}-{p['lane']}-s{p['seed']}" for p in PINS])
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert (em.kind, em.outcome) == (pin["kind"], pin["outcome"])
    assert em.body == pin["body"]
    extra, names = E.check_theorems(lane, em)
    assert (extra, list(names)) == (pin["checks"], pin["names"])
    marks = LL.answer_marks(lane, em, pin["question"])
    assert (marks.rule, [em.body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


def test_the_pins_cover_every_op_line(fam):
    """Every op line of every lane block (a block shared by two lanes counts once) has a pin."""
    lines = {(lane.header["stage"], lane.header["lane"], o.text) for by in fam.blocks.values() for lane in by.values()
             if lane.header["stage"] in STAGES and lane.is_op_lane for o in lane.op_lines}
    pinned = {(p["stage"], _lane(fam, p["stage"], p["lane"]).header["lane"], p["op_line"]) for p in PINS}
    assert pinned == lines


def _plus_one(num: str) -> str:
    """A number of a guess (`1,000`, `−297/200`, `2`) plus one, in the same notation (lowest terms, U+2212)."""
    v = Fraction(num.replace(",", "").replace("−", "-")) + 1
    text = str(abs(v.numerator)) + ("" if v.denominator == 1 else f"/{v.denominator}")
    return ("−" if v < 0 else "") + text


def _wrong(guess: str) -> str:
    """The guess with its last number raised by one: `121°` → `122°`, `1,000` → `1001`, `99/200` → `299/200`,
    `(8/5,1/5)` → `(8/5,6/5)`."""
    m = list(re.finditer(r"−?\d[\d,]*(?:/\d+)?" if not guess.startswith("(") else r"−?\d+(?:/\d+)?", guess))[-1]
    return guess[:m.start()] + _plus_one(m.group()) + guess[m.end():]


@pytest.mark.parametrize("pin", PINS, ids=[f"{p['stage']}-{p['lane']}-s{p['seed']}" for p in PINS])
def test_a_value_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


@pytest.mark.parametrize("stage, lane, question, guess, match", [
    # 21.1: a line angle is in (0°, 180°)
    ("21.1", "sum_mod_180", "find the directed angle sum x. Data: angle(l,m)=0°, angle(n,p)=30°.", "30°",
     r"not in \(0°, 180°\)"),
    # 21.8: B = C spans no line
    ("21.8", "simson_line", "construct the pedal feet, project P onto BC, and report foot X. Data: A=(0,0), B=(4,0), "
     "C=(4,0), P=(1,1).", "(4,0)", "spans no line"),
    # 21.3 (beside lane): u puts A at a rational point, so PB·PC is a square
    ("21.3", "tangent_boundary", "Line PA is tangent at A to a circle, and a secant from P meets the circle at B and C. "
     "Given PB=2, PC=3, find PA.", "1", "not a square"),
    # 21.12: a homothety of ratio 0 is no homothety; a denominator 0 is no ratio
    ("21.12", "two_step_chain", "find the composite homothety scale. Data: k1=0, k2=2.", "0", "scale 0"),
    ("21.12", "two_step_chain", "find the composite homothety scale. Data: k1=3/0, k2=2.", "0", "denominator 0"),
    # 21.11: a circle that meets or surrounds O does not invert to a circle of this form
    ("21.11", "circle_not_through_center_to_circle", "find the image radius of a circle avoiding the inversion center. "
     "Data: R=10, center distance=5, circle radius=10.", "1", "not above"),
    # 21.10: the sides, r and s must be one right triangle's
    ("21.10", "inradius_area", "compute the area from the inradius formula. Data: sides=(4,5,6), r=1, s=15/2.", "1",
     "not a right triangle"),
    ("21.10", "inradius_area", "compute the area from the inradius formula. Data: sides=(3,4,5), r=1, s=7.", "7",
     "is not \\(a \\+ b \\+ c\\)/2"),
    ("21.10", "inradius_area", "compute the area from the inradius formula. Data: sides=(6,8,10), r=3, s=12.", "36",
     "is not the inradius"),
    # 21.2 (beside lane): the converse of the power of a point needs PA·PB = PC·PD
    ("21.2", "equal_products", "Chords AB and CD meet at P, with P strictly between A and B and strictly between C and "
     "D, and A, P, C are not on one line. Given PA=9, PB=100, PC=30, PD=31, prove A,B,C,D are cyclic and report the "
     "common power PA*PB.", "900", "PC·PD = 930"),
    # 21.13 (beside lane): P = (w : u : v) is on BC only for w = 0, and names a point only for u ≠ 0, u + v ≠ 0
    ("21.13", "signed_barycentric", "Point P=(1:3:−5) in barycentric coordinates lies on line BC. Find the signed "
     "ratio BP/PC.", "−5/3", "A-coordinate is 0"),
    ("21.13", "signed_barycentric", "Point P=(0:1:−1) in barycentric coordinates lies on line BC. Find the signed "
     "ratio BP/PC.", "−1", "u \\+ v = 0"),
], ids=["angle_zero", "b_equals_c", "nonsquare_power", "ratio_zero", "denominator_zero", "circle_meets_center",
        "not_right", "wrong_s", "wrong_r", "products_differ", "a_coordinate", "uv_sum_zero"])
def test_an_op_refuses_a_figure_that_does_not_exist(fam, stage, lane, question, guess, match):
    with pytest.raises(E.EmitError, match=match) as exc:
        E.emit(_lane(fam, stage, lane), question, guess, LS.DrawKey(stage, lane, 0))
    assert exc.value.code == "op_arg_type"


def test_a_signed_denominator_selects_no_op_line_and_the_op_refuses_it(fam):
    """21.12 reads a fraction as two numbers. The op lines name unsigned denominators, so `3/−2` selects none; the
    op itself refuses a signed denominator when it is called with one."""
    question = "find the composite homothety scale. Data: k1=3/−2, k2=2."
    with pytest.raises(E.EmitError) as exc:
        E.emit(_lane(fam, "21.12", "two_step_chain"), question, "−3", LS.DrawKey("21.12", "two_step_chain", 0))
    assert exc.value.code != "value_disagrees"
    atoms = T.transcribe(question)
    with pytest.raises(LL.LeanOpError, match="denominator carries no sign"):
        LL.LEAN_OPS["synth_homothety_fi"].build([atoms.ref(f"n{i}") for i in (1, 2, 3)], "-3")


class _Draw:
    def __init__(self, q):
        self.question, self.answer = q, ""


# One census draw (seeds 1-400) per lane with a `degenerate:` predicate whose answer is a number the question writes
# (a right angle is its own supplement, AB = 1, r = 1), and one kept draw of the same lane.
COPY_DRAWS = [
    ("21.3", "parallel_boundary", "Verify incidence/angle legality before you prove l parallel m and report the "
     "same-side interior angle 180-theta. Facts: angle(l,t)=angle(m,t)=90°.", "90",
     "Handle the boundary checks, then prove l parallel m and report the same-side interior angle 180-theta. Data: "
     "angle(l,t)=angle(m,t)=2°."),
    ("21.5", "parallel_through_point", "construct through P a line m parallel to l and report the same-side interior "
     "angle; first verify copied corresponding angle. Data: angle(l,t)=90°.", "90",
     "construct through P a line m parallel to l and report the same-side interior angle. Data: angle(l,t)=2°."),
    ("21.6", "scale_from_sides", "find the spiral similarity scale. Data: AB=1, CD=1,000.", "1,000",
     "find the spiral similarity scale. Data: AB=101, CD=1,000."),
    ("21.10", "inradius_area", "Choose a valid auxiliary construction to compute the area from the inradius formula. "
     "Inputs: sides=(3,4,5), r=1, s=6.", "6",
     "compute the area from the inradius formula. Data: sides=(10,24,26), r=4, s=30."),
    ("21.15", "cyclic_then_tangent_angle", "find the opposite angle angle_C of the cyclic quadrilateral. Facts: ABCD "
     "cyclic, angle_A=90°.", "90",
     "find the opposite angle angle_C of the cyclic quadrilateral. Data: ABCD cyclic, angle_A=100°."),
]


@pytest.mark.parametrize("stage, lane, dropped, answer, kept", COPY_DRAWS, ids=[f"{c[0]}-{c[1]}" for c in COPY_DRAWS])
def test_a_degenerate_predicate_drops_the_draw_whose_answer_the_question_writes(fam, stage, lane, dropped, answer,
                                                                              kept):
    """STYLE §6.4: an instance whose answer is copyable on this draw only is `degenerate`. The dropped draw writes its
    answer as a number of the question; the kept draw of the same lane is admitted."""
    from olympiad_data.tool_records import admission as AD

    block = fam.blocks[(stage, lane)]["lean"]
    assert re.search(rf"(?<![\d/,]){re.escape(answer)}(?![\d/,])", dropped), dropped
    assert AD.predicate_hit(block, _Draw(dropped)) == "degenerate_instance"
    assert AD.predicate_hit(block, _Draw(kept)) is None


def test_no_pin_is_a_draw_its_lane_drops(fam):
    from olympiad_data.tool_records import admission as AD

    for pin in PINS:
        assert not AD.predicate_hit(_lane(fam, pin["stage"], pin["lane"]), _Draw(pin["question"])), pin["seed"]
