"""W-G63: the Lean op lanes of bands 63 and 64 and the ops of `ops/lean_curved.py`.

`fixtures/lean_curved_pins.json` pins one real draw per (op line, outcome) of every Lean lane block of
`band-63-64-trig-curved/` (`ignored/spec03/w-g63/tools/mkpins.py` writes the file from the seeds 1-400 census). Each
pin holds the question, the guess, the record body, the theorems checked beside `t` and the answer marks. The AFTER
admission kernel-checks every admitted body on the 3070.

The other tests pin what the ops compute:

- a value op refuses a guess that is not its value (`value_disagrees`), and a verdict op refuses the other verdict
  (`verdict_disagrees`); the ops this family reuses from other modules are named where they do not;
- an op refuses an instance its statement does not describe (`op_arg_type`) before it writes a statement;
- the oracle: on the real draws of seeds 1-400, each op's value agrees with the value sympy computes by its own
  route (sympy's `cos`/`sin`, `Matrix.det`, `Matrix.dot`, `sympy.solve`, `subs`, the distance formula of ℍ,
  `sympy.integrate` of the cone's sections, `Point2D` inversion, the column norm and the Gram matrix AᵀA).
"""
from __future__ import annotations

import json
import re
from fractions import Fraction
from pathlib import Path

import pytest
import sympy

from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_curved_pins.json").read_text())
FILES = ["band-63-64-trig-curved/trig-radian.md", "band-63-64-trig-curved/projective-affine.md",
         "band-63-64-trig-curved/curved-models.md"]
MINE = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__.endswith("lean_curved"))
# Ops of other modules that this family's lanes reuse and that write a statement for any guess (the kernel then
# rejects a wrong one, `lean_rejected`, instead of the op refusing it, `value_disagrees`). Wave-4 rule: list them.
NO_VALUE_GUARD: set = set()


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / f for f in FILES])


def _lane(fam, stage, lane):
    block = fam.blocks[(stage, lane)]["lean"]
    assert block.is_op_lane, f"{stage} {lane} is not an op lane"
    return block


def _emit(fam, pin, guess=None):
    lane = _lane(fam, pin["stage"], pin["lane"])
    return lane, E.emit(lane, pin["question"], pin["guess"] if guess is None else guess,
                        LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))


def _id(p):
    return f"{p['stage']}-{p['lane']}-{p['outcome']}-s{p['seed']}"


def _op_name(pin) -> str:
    return re.match(r"(?:.* => )?(\w+)\(", pin["op_line"]).group(1)


# ---------------------------------------------------------------- pins

@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert (em.kind, em.outcome) == (pin["kind"], pin["outcome"])
    assert em.body == pin["body"]
    extra, names = E.check_theorems(lane, em)
    assert (extra, list(names)) == (pin["checks"], pin["names"])
    marks = LL.answer_marks(lane, em, pin["question"])
    assert (marks.rule, [em.body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


def test_the_pins_cover_every_op_line_and_every_outcome(fam):
    lines = {(b.header["stage"], b.header["lane"], o.text) for by in fam.blocks.values() for b in by.values()
             if b.get("tool") == "lean" for o in b.op_lines}
    pinned = {(p["stage"], _lane(fam, p["stage"], p["lane"]).header["lane"], p["op_line"]) for p in PINS}
    assert pinned == lines
    for (stage, lane), by in fam.blocks.items():
        block = by.get("lean")
        if block is None or not any(p["stage"] == stage and p["lane"] == lane for p in PINS):
            continue
        outcomes = set(LS.pattern_outcomes(block)) | set(block.label_outcomes())
        if outcomes:
            got = {p["outcome"] for p in PINS if (p["stage"], _lane(fam, p["stage"], p["lane"]).header["lane"])
                   == (stage, block.header["lane"])}
            assert outcomes <= got | {LS.VALUE_OUTCOME}, (stage, lane, outcomes - got)


def test_the_module_registers_every_op_its_pins_use():
    used = {_op_name(p) for p in PINS}
    assert set(MINE) <= used, set(MINE) - used


@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_answer_mark_lies_in_the_statement(fam, pin):
    """The weighted value sits inside the statement of `t` (R-1), never in the proof."""
    lane, em = _emit(fam, pin)
    marks = LL.answer_marks(lane, em, pin["question"])
    head = em.body.split(":= by", 1)[0]
    for a, b in marks.spans:
        assert b <= len(head), (em.body[a:b], head[-80:])


# ---------------------------------------------------------------- refusals of a wrong guess

def _bump(num: str) -> str:
    v = Fraction(num.replace("−", "-")) + 1
    text = str(abs(v.numerator)) + ("" if v.denominator == 1 else f"/{v.denominator}")
    return ("−" if v < 0 else "") + text


def _wrong(guess: str) -> str:
    """The guess with its last number raised by one (`5π/3` → `5π/4`, `(1/2,√3/2)` → `(1/2,√3/3)`); in a 63.6
    pattern (`π/6; (+ −)`) the value's number, so the signs still name an outcome."""
    found = list(re.finditer(r"−?\d+(?:/\d+)?", guess.split(";")[0]))
    m = found[-1] if found else None
    if m is None:  # `π; (− 0)`: the value has no numeral
        return guess.replace("π", "2π", 1)
    return guess[:m.start()] + _bump(m.group()) + guess[m.end():]


@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_an_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    lane = _lane(fam, pin["stage"], pin["lane"])
    if not LS.has_holes(lane, pin["outcome"]):
        pytest.skip("a plain label has no value")
    if _op_name(pin) in NO_VALUE_GUARD:
        pytest.skip(f"{_op_name(pin)} (another module) writes the statement for any guess")
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


_FLIP = {"true": "false", "false": "true"}


@pytest.mark.parametrize("pin", [p for p in PINS if p["guess"] in _FLIP], ids=_id)
def test_a_verdict_op_refuses_the_other_verdict(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_FLIP[pin["guess"]])
    assert exc.value.code == "verdict_disagrees", exc.value.detail


_SIGNS = ["(+ +)", "(− +)", "(− −)", "(+ −)", "(+ 0)", "(0 +)", "(− 0)", "(0 −)"]


@pytest.mark.parametrize("pin", [p for p in PINS if p["stage"] == "63.6"], ids=_id)
def test_the_reference_angle_op_refuses_every_other_sign_pattern(fam, pin):
    value, signs = pin["guess"].split("; ")
    for other in _SIGNS:
        if other == signs:
            continue
        with pytest.raises(E.EmitError) as exc:
            _emit(fam, pin, guess=f"{value}; {other}")
        assert exc.value.code == "verdict_disagrees", (other, exc.value.detail)


# ---------------------------------------------------------------- refusals of an instance

def _build(op, question, refs, outcome=None, value=(), **declare):
    atoms = T.transcribe(question, **declare)
    args = [atoms.ref(r) for r in refs]
    lits = [LL.Lit(v) for v in value]
    o = LL.LEAN_OPS[op]
    return o.build(args, outcome, lits) if outcome is not None else o.build(args, lits)


@pytest.mark.parametrize("op,question,refs,outcome,value,match,declare", [
    # 63.6: the angle 0 has no quadrant and no reference angle to find
    ("reference_angle_signs", "Find the reference angle and signs of $(cos t,sin t)$ for $t=0$.", ("m2",),
     "$0; (+ 0)", ("0",), "t = 0", {}),
    # 64.1: [0:0:0] is no point
    ("projective_equivalent", "Check $[0:0:0]~[2:3:2]$.", ("n1", "n2", "n3", "n4", "n5", "n6"), "true", (),
     "no point", {}),
    # 64.1: no k gives P = kQ
    ("projective_scale", "Find $k$ with $P=kQ$ for $P=[1:2:3]$, $Q=[1:1:1]$.", ("n1", "n2", "n3", "n4", "n5", "n6"),
     None, ("1",), "no k", {}),
    # 64.4: a singular matrix maps every region to area 0
    ("area_scale_factor", "Find the area scale of $A=(1,2;2,4)$.", ("n1", "n2", "n3", "n4"), None, ("0",),
     "det A = 0", {}),
    # 64.4: a region of area 0
    ("image_area", "Matrix $A=(5,−1;6,5)$ maps a region of area $0$. Find the image area.",
     ("n1", "n2", "n3", "n4", "n5"), None, ("0",), "not positive", {}),
    # 64.6: a denominator without z; a numerator that vanishes at the root
    ("mobius_pole", "Find the pole of $w=(z+1)/5$.", ("m1",), None, ("0",), "not one variable", {}),
    ("mobius_pole", "Find the pole of $w=(2z+2)/(z+1)$.", ("m1",), None, ("−1",), "numerator also vanishes", {}),
    # 64.11: the plane z = 0 meets the cone in one point
    ("cone_section_area", "Cut $x²+y²=z²$ by plane $z=0$. Find area.", ("n1",), None, ("0",), "not positive", {}),
    # 64.12: AᵀA is no multiple of I (no length ratio), or a ratio that is not an integer
    ("similarity_ratio", "$A=[[3,1],[4,3]]$ fixes angles. Find its length ratio $k$.", ("d1",), None, ("5",),
     "no multiple of I", {}),
    ("similarity_ratio", "$A=[[1,−1],[1,1]]$ fixes angles. Find its length ratio $k$.", ("d1",), None, ("1",),
     "not an integer", {}),
    # 64.8: two equal points of ℍ (distance 0, exp d = 1 for every answer)
    ("half_plane_distance", "In $H$, find distance from $4i$ to $4i$.", ("n1", "n2"), None, ("1",), "not two distinct",
     {}),
    # 64.13: the cone below z = 0 is a point
    ("cone_volume", "For $x²+y²=z²$, compute $V$ below $z=0$.", ("n1",), None, ("0",), "not positive", {}),
    # 64.12: a singular matrix is no affine bijection
    ("length_family", "Use $AᵀA$ to name the family of $A=[[1,2],[2,4]]$.", ("d1",), "affine", (), "det A = 0", {}),
])
def test_an_op_refuses_an_instance_its_statement_does_not_describe(op, question, refs, outcome, value, match, declare):
    with pytest.raises(LL.LeanOpError, match=match) as exc:
        _build(op, question, refs, outcome, value, **declare)
    assert exc.value.code == "op_arg_type", exc.value


# ---------------------------------------------------------------- the oracle: sympy's own route on real draws

# The band-10 trig reduction with the W-G63 side patch (`needs/02`): an angle past one period takes one period lemma
# per turn, and a value whose reduced form is a negated root (`-(√3)`) closes by `rw` alone. The AFTER admission
# kernel-checks every body; these rows pin the proof text the patch writes.
@pytest.mark.parametrize("lane,question,guess,line", [
    ("tangent_exact", "Compute $tan t$ for $t=2π/3$.", "−√3",
     "rw [show 2 * Real.pi / 3 = Real.pi - Real.pi / 3 by ring, Real.tan_pi_sub, Real.tan_pi_div_three]"),
    ("tangent_exact", "Compute $tan t$ for $t=5π/3$.", "−√3",
     ("rw [show 5 * Real.pi / 3 = Real.pi - Real.pi / 3 + Real.pi by ring, Real.tan_add_pi, Real.tan_pi_sub, "
      "Real.tan_pi_div_three]")),
    ("tangent_exact", "Compute $tan t$ for $t=π$.", "0", "rw [Real.tan_pi]"),
])
def test_the_trig_reduction_takes_one_lemma_per_period(fam, lane, question, guess, line):
    _, em = _emit(fam, {"stage": "63.5", "lane": lane, "seed": 1, "question": question, "guess": guess})
    proof = em.body.split(":= by\n", 1)[1].strip().splitlines()
    assert [ln.strip() for ln in proof] == [line], em.body


def test_a_point_two_turns_out_reduces_by_two_period_lemmas(fam):
    _, em = _emit(fam, {"stage": "63.5", "lane": "quadrant_signs", "seed": 1,
                        "question": "Obtain $(cos t,sin t)$ for $t=13π/3$.", "guess": "(1/2,√3/2)"})
    assert em.body.count("Real.cos_add_two_pi") == 2 and em.body.count("Real.sin_add_two_pi") == 2, em.body


def _num(atom):
    return sympy.Rational(str(atom.value)) if isinstance(atom, T.Number) else T.value_of(atom.node.args[1]) \
        if atom.node.kind == "rel" else T.value_of(atom.node)


def _sympy_value(op: str, atoms: list):
    """The value of the op's question by sympy's own functions (never the op's code)."""
    s = sympy
    if op == "unit_circle_point":
        t = _num(atoms[0])
        return (s.cos(t), s.sin(t))
    if op == "reference_angle_signs":
        t = _num(atoms[0])
        return s.acos(abs(s.cos(t)))
    if op == "similarity_ratio":
        A = s.Matrix([[s.Rational(str(x[2]).replace("−", "-")) for x in row[3]] for row in atoms[0].node[3]])
        return (A * s.Matrix([1, 0])).norm()
    v = [_num(a) for a in atoms]
    if op == "synth_inversion_circle_line_distance":
        # the far point (2c, 0) of the circle maps to (R²/(2c), 0): sympy's own inversion of a point
        far = s.Point2D(2 * v[1], 0)
        return (far * v[0] ** 2 / far.distance(s.Point2D(0, 0)) ** 2).x
    if op == "half_plane_distance":
        # the distance formula of ℍ, arccosh(1 + |z − w|²/(2 Im z Im w)), not the log ratio the op proves
        z, w = v[0] * s.I, v[1] * s.I
        return s.exp(s.acosh(1 + s.Abs(z - w) ** 2 / (2 * s.im(z) * s.im(w))))
    if op == "cone_volume":
        z = s.Symbol("z", nonnegative=True)
        return s.integrate(s.pi * z ** 2, (z, 0, v[0]))
    if op == "cone_section_area":
        r = s.Symbol("r", positive=True)
        return s.integrate(2 * s.pi * r, (r, 0, v[0]))
    if op == "incidence_value":
        return s.Matrix(v[:3]).dot(s.Matrix(v[3:]))
    if op == "projective_scale":
        return s.solve(s.Matrix(v[:3]) - s.Symbol("k") * s.Matrix(v[3:]), s.Symbol("k"))[s.Symbol("k")]
    if op == "image_dot":
        A = s.Matrix(2, 2, v[:4])
        return (A * s.Matrix(v[4:6])).dot(A * s.Matrix(v[6:8]))
    if op in ("abs_det", "area_scale_factor"):
        return abs(s.Matrix(2, 2, v[:4]).det())
    if op == "image_area":
        return abs(s.Matrix(2, 2, v[:4]).det()) * v[4]
    return None


ORACLE_OPS = ("unit_circle_point", "reference_angle_signs", "incidence_value", "projective_scale", "image_dot",
              "abs_det", "area_scale_factor", "image_area", "similarity_ratio", "synth_inversion_circle_line_distance",
              "cone_section_area", "half_plane_distance", "cone_volume")


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


def _guess_value(block, answer: str):
    from olympiad_data.tool_records import comparator as C

    typ = block.get("type").split(" ")[0] if block.get("type") else "expr"
    text = answer.split("; ")[0]
    reads = block.reads() if hasattr(block, "reads") else []
    if typ == "record" or reads:
        return C.read_guess(text, typ, reads[0] if reads else None)
    return C.seval(C.dsl_to_python(text, scalar=True))


def test_each_op_agrees_with_sympy_on_real_draws(drawer, fam):
    """For every Lean lane whose op line names one of ORACLE_OPS: on seeds 1-60, a draw the op admits (its own
    value equals the DSL answer, else `value_disagrees`) has the value sympy computes by its own functions."""
    checked = 0
    for (stage, lane), by in fam.blocks.items():
        block = by.get("lean")
        if block is None:
            continue
        for seed in range(1, 61):
            for d in drawer.draws_at(stage, seed):
                if d.lane != lane:
                    continue
                try:
                    em = E.emit(block, d.question, E.guess_of(d.answer), LS.DrawKey(stage, lane, seed))
                except E.EmitError:
                    continue
                line = block.op_lines[em.filled.bind_index].text
                op = re.match(r"(?:.* => )?(\w+)\(", line).group(1)
                if op not in ORACLE_OPS:
                    continue
                refs = re.findall(r"\b([mnvd]\d+)\b", line.split("=> ")[-1])
                atoms = T.transcribe(d.question, **block.declarations())
                want = _sympy_value(op, [atoms.ref(r) for r in refs])
                got = _guess_value(block, d.answer)
                if isinstance(want, tuple):
                    assert all(sympy.simplify(a - b) == 0 for a, b in zip(want, got)), (d.question, want, got)
                else:
                    assert sympy.simplify(want - got) == 0, (d.question, want, got)
                checked += 1
    assert checked >= 200, checked


def _verdict_by_sympy(op: str, atom) -> str:
    """The label of a verdict lane by sympy's own objects: the distance of a `Point2D` from the origin, the Gram
    matrix AᵀA of `Matrix`."""
    rows = [[sympy.Rational(str(x[2]).replace("−", "-")) for x in row[3]] if row[0] == "group" else
            [sympy.Rational(str(row[2]).replace("−", "-"))] for row in atom.node[3]]
    if op == "unit_disk_verdict":
        p = sympy.Point2D(*[r[0] for r in rows])
        return "true" if p.distance(sympy.Point2D(0, 0)) < 1 else "false"
    A = sympy.Matrix(rows)
    G = A.T * A
    if G.is_diagonal() and G[0, 0] == G[1, 1]:
        return "Euclidean" if G == sympy.eye(2) else "similarity"
    return "affine"


def test_each_verdict_op_agrees_with_sympy_on_real_draws(drawer, fam):
    """The unit-disk and length-family verdicts: on seeds 1-400, every draw the lane admits carries the label sympy
    decides by its own objects, and both labels of the disk, all three families, occur."""
    seen = {}
    for (stage, lane, op) in (("64.8", "disk_boundary_reject", "unit_disk_verdict"),
                              ("64.12", "distance_euclidean", "length_family")):
        block = fam.blocks[(stage, lane)]["lean"]
        for seed in range(1, 401):
            for d in drawer.draws_at(stage, seed):
                if d.lane != lane:
                    continue
                atom = T.transcribe(d.question, **block.declarations()).ref("d1")
                assert _verdict_by_sympy(op, atom) == d.answer, (d.question, d.answer)
                seen.setdefault(op, set()).add(d.answer)
    assert seen == {"unit_disk_verdict": {"true", "false"}, "length_family": set(LENGTH)}, seen


LENGTH = ("Euclidean", "similarity", "affine")
