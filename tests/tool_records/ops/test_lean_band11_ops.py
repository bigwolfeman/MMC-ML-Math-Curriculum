"""Spec 03 T-703 (W-G11): the Lean op lanes of 11.1-11.19 and the band-11 ops they call in `ops/lean_geometry.py`.

`fixtures/lean_band11_pins.json` pins one draw per (`op:` line, outcome) of the three W-G11 family files: the
first draw of seeds 1-400 that the lane admits and that selects the line (`source: census`), a beside lane's beside
exemplar (`source: beside`, the outcome the old lane never draws), and a question in the generator's own template
for an op line no draw of seeds 1-400 selects or an outcome no draw or exemplar gives (`source: crafted`). Each pin
holds the question, the guess, the record body, the theorems checked beside `t` and the answer marks. The census
bodies are records the AFTER admission kernel-checked on the 3070; the beside bodies pass the `lint_records.py`
Lean pass; the crafted bodies and their checks are kernel-checked in `ignored/spec03/w-g11/lean/p/crafted.lean`
(`ignored/spec03/w-g11/mkpins.py` writes both files). A lane block shared by a template group (L53, 11.6 reflect_x
and reflect_y, 11.17 set_builder_empty and set_builder_roster) counts an op line as pinned when any lane of the group
pins it.

The other tests pin what the ops compute: a value op refuses a guess that is not its value, a verdict op refuses
the other label, an op refuses a figure that does not exist before it writes a statement about it, and a
`degenerate:` predicate drops exactly the draws it names.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from olympiad_data.tool_records import admission as AD
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_band11_pins.json").read_text())
FILES = ("band-11-geometry-bridges/synthesis-ratios.md", "band-11-geometry-bridges/synthesis-transforms.md",
         "band-11-geometry-bridges/notation-bridges.md")
STAGES = {f"11.{i}" for i in range(1, 20)}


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
    pinned = {(p["stage"], _lane(fam, p["stage"], p["lane"]).header["lane"], p["op_line"]) for p in PINS}
    assert pinned == lines
    for stage, lane in {(p["stage"], p["lane"]) for p in PINS if p["kind"] == "verdict"}:
        labels = {p["outcome"] for p in PINS if (p["stage"], p["lane"]) == (stage, lane)}
        assert len(labels) >= 2, f"{stage} {lane} pins only {labels}"


def _wrong(pin) -> str:
    """A guess in the lane's own notation that is not this draw's value: the guess of another pin of the lane (another
    real instance's answer), else the guess with its first number raised by one (`(1, 2)` → `(2, 2)`)."""
    for p in PINS:
        if (p["stage"], p["lane"]) == (pin["stage"], pin["lane"]) and p["kind"] == "value" and p["guess"] != pin["guess"]:
            return p["guess"]
    if pin["guess"] == "∅":
        return "{0}"
    m = re.search(r"\d+", pin["guess"])
    if not m:  # the unit answers i and −i (11.16) are each other's wrong guess; π becomes 2π
        return {"i": "−i", "−i": "i"}.get(pin["guess"], "2" + pin["guess"])
    return pin["guess"][:m.start()] + str(int(m.group()) + 1) + pin["guess"][m.end():]


VALUE_PINS = [p for p in PINS if p["kind"] == "value"]


@pytest.mark.parametrize("pin", VALUE_PINS, ids=[f"{p['stage']}-{p['lane']}-s{p['seed']}" for p in VALUE_PINS])
def test_a_value_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin))
    assert exc.value.code == "value_disagrees", exc.value.detail


VERDICT_PINS = [p for p in PINS if p["kind"] == "verdict"]


@pytest.mark.parametrize("pin", VERDICT_PINS, ids=[f"{p['stage']}-{p['lane']}-s{p['seed']}-{p['outcome']}"
                                                   for p in VERDICT_PINS])
def test_a_verdict_op_refuses_every_label_its_numbers_do_not_give(fam, pin):
    others = {p["outcome"] for p in VERDICT_PINS
              if (p["stage"], p["lane"]) == (pin["stage"], pin["lane"]) and p["outcome"] != pin["outcome"]}
    assert others
    for other in sorted(others):
        with pytest.raises(E.EmitError) as exc:
            _emit(fam, pin, guess=other)
        assert exc.value.code == "verdict_disagrees", exc.value.detail


@pytest.mark.parametrize("stage, lane, question, guess, match", [
    # 11.13: BC = AB + AC is no triangle (every census draw of split_side), so no statement about it is written
    ("11.13", "split_side", "In triangle $ABC$, angle bisector $AD$ hits $BC$. If $AB=100$, $AC=100$, and $BC=200$, "
     "obtain $BD,DC$.", "100, 100", "triangle"),
    # 11.2: BD/DC = CE/EA = 1 makes D, E midpoints, so DE ∥ AB and no transversal meets line AB
    ("11.2", "menelaus_missing_ratio", "For triangle $ABC$, a transversal meets all three sidelines. If $BD/DC=1$ "
     "and $CE/EA=1$, give $AF/FB$.", "1", "no transversal"),
    # 11.13: the external bisector of A is parallel to BC when AB = AC
    ("11.13", "external_bisector_branch", "An external angle bisector from $A$ meets the extension of $BC$ and "
     "$AB:AC=1:1$. What is the directed ratio $BD/DC$.", "−1", "parallel"),
    # 11.16: the principal argument of the 5th 6th root is −π/3; 5π/3 needs the range [0, 2π) the question omits
    ("11.16", "root_angle", "Let $w_k$ be the $k=5$ of the $n=6$ roots of unity. Recover $arg(w_k)$.", "5π/3", "the question gives -π / 3"),
])
def test_an_op_refuses_a_figure_that_does_not_exist(fam, stage, lane, question, guess, match):
    with pytest.raises(E.EmitError, match=match) as exc:
        E.emit(_lane(fam, stage, lane), question, guess, LS.DrawKey(stage, lane, 0))
    assert exc.value.code in {"op_arg_type", "value_disagrees"}


class _D:
    def __init__(self, q):
        self.question, self.answer = q, ""


def test_no_pin_is_a_draw_its_lane_drops(fam):
    for pin in PINS:
        assert not AD.predicate_hit(_lane(fam, pin["stage"], pin["lane"]), _D(pin["question"])), \
            (pin["stage"], pin["lane"], pin["seed"])


# One census draw (seeds 1-400) per `degenerate:` predicate: the draw it drops (the answer is printed, the figure
# does not exist, or the record would break a lane rule), and one draw of the same lane that it keeps.
DEGENERATE = [
    ("11.2", "menelaus_missing_ratio", "For triangle $ABC$, a transversal meets all three sidelines. If $BD/DC=1$ and "
     "$CE/EA=1$, give $AF/FB$.", "For triangle $ABC$, a transversal meets all three sidelines. If $BD/DC=3/2$ and "
     "$CE/EA=3/2$, give $AF/FB$."),
    ("11.13", "external_bisector_branch", "An external angle bisector from $A$ meets the extension of $BC$ and "
     "$AB:AC=1:1$. What is the directed ratio $BD/DC$.", "An external angle bisector from $A$ meets the extension "
     "of $BC$ and $AB:AC=3:2$. What is the directed ratio $BD/DC$."),
    ("11.16", "unit_rotation_seed", "Find $e^{it}$ for $t=0$.", "Recover $e^{it}$ for $t=π$."),
    ("11.16", "root_angle", "Let $w_k$ be the $k=5$ of the $n=6$ roots of unity. Recover $arg(w_k)$.",
     "Let $w_k$ be the $k=1$ of the $n=6$ roots of unity. Recover $arg(w_k)$."),
]


@pytest.mark.parametrize("stage, lane, dropped, kept", DEGENERATE, ids=[f"{d[0]}-{d[1]}" for d in DEGENERATE])
def test_a_degenerate_predicate_drops_its_draw_and_keeps_the_other(fam, stage, lane, dropped, kept):
    block = _lane(fam, stage, lane)
    assert AD.predicate_hit(block, _D(dropped)) == "degenerate_instance"
    assert AD.predicate_hit(block, _D(kept)) is None
