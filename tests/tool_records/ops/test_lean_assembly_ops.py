"""Spec 03 W-P28: the Lean ops of band 28 (`ops/lean_assembly.py`).

`fixtures/lean_assembly_pins.json` holds one draw per (op, stage, op line) of the band-28 Lean op lanes: an admitted
draw of seeds 1-400 (`--tools lean`, kernel on the 3070), or, for an op that serves only a `beside` lane
(`regular_graph_edge_count`, `square_value_count_refutation`, `line_inversion_radius`), the family file's beside
record, which `lint_records.py` kernel-checks. The tests call each op's `build` directly.

Two band-28 lanes state a concept an earlier band already states, so they use that band's op (STYLE §5.6, one
statement form per concept; W-DUP): 28.1 uses `lean_competition.affine_value_data` and 28.13 uses
`lean.triangle_area2`. Their pins stay here (`MOVED_OPS`), so the band-28 question frames stay pinned.

Each op computes its value from the question's numbers and refuses a guess that names another value; the refusal
tests give every pinned draw a wrong guess. Each op also refuses references that are not an instance of the object
its proof assumes. The oracle tests compare each op's value with a computation that takes another route (sympy's
residue table, a search over shifts, an explicit graph, exact inversion of points of the line).
"""
from __future__ import annotations

import itertools
import json
from dataclasses import replace
from fractions import Fraction
from math import lcm
from pathlib import Path

import pytest
from sympy.ntheory.residue_ntheory import quadratic_residues

from olympiad_data.core.record_format import lean_answer_marks
from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_assembly as A
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_assembly_pins.json").read_text())
ASSEMBLY_OPS = sorted(n for n, o in LL.LEAN_OPS.items() if o.build.__module__ == A.__name__)
# the ops of other modules that band-28 lanes moved to (W-DUP); the stage each one serves here
MOVED_OPS = {"affine_value_data": "28.1", "triangle_area2": "28.13"}


def _build(op, question, refs, value=(), declare=None):
    """The op's value as `compile_lean_lane` gives it: `[Lit]` for a lane-typed op, else the guess read with the
    op's comparator type (`lean.triangle_area2`, 28.13)."""
    atoms = T.transcribe(question, **(declare or {}))
    o = LL.LEAN_OPS[op]
    if o.comparator is LL.LANE_TYPED:
        lits = [LL.Lit(v) for v in value]
    else:
        (guess,) = value
        lits = C.read_guess(guess, o.comparator, None)
    return o.build([atoms.ref(r) for r in refs], lits)


def _pin_build(pin, value=None):
    return _build(pin["op"], pin["question"], pin["refs"], pin["holes"] if value is None else value, pin["declare"])


def _marks(built):
    st = built.statement
    body = st.body(list(built.proof))
    alts = [replace(o, holes=tuple(f"v{k}" for k in range(1, len(o.holes) + 1))).signature for _, o in built.others]
    holes = [(int(h[0]), int(h[1]), int(h[2])) for h in st.match.holes]
    return lean_answer_marks(body, st.kind, st.signature, holes=holes, alternatives=alts)


def _id(p):
    return f"{p['stage']}-{p['lane']}-{p['op']}-{p['seed']}"


# ---------------------------------------------------------------- pins

@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_op_writes_its_pinned_record(pin):
    built = _pin_build(pin)
    st = built.statement
    assert st.kind == LS.outcome_kind(pin["outcome"])
    body = st.body(list(built.proof))
    assert body == pin["body"]
    op = E.LeanOp(st, dict(built.others), {k: tuple(v) for k, v in built.refutes}, built.witness,
                  built.uniqueness_proof)
    extra, names = E.lean_op_theorems(op)
    assert (extra, list(names)) == (pin["extra"], pin["names"])
    marks = _marks(built)
    assert marks.rule == pin["rule"]
    assert [body[a:b] for a, b in marks.spans] == pin["spans"]


@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_every_statement_types_its_hole_as_its_op_declares(pin):
    assert list(_pin_build(pin).statement.hole_types) == LL._hole_types(LL.LEAN_OPS[pin["op"]].hole_type)


def test_the_pins_cover_every_op():
    assert {p["op"] for p in PINS} == set(ASSEMBLY_OPS) | set(MOVED_OPS)
    assert len(ASSEMBLY_OPS) == 4


def test_the_moved_lanes_name_the_shared_op_and_no_retired_op_is_registered():
    """28.1 and 28.13 state their concept with the earlier band's op; the band-28 forms are gone (W-DUP)."""
    for op, stage in MOVED_OPS.items():
        assert LL.LEAN_OPS[op].build.__module__ != A.__name__, op
        assert {p["stage"] for p in PINS if p["op"] == op} == {stage}, op
    assert "affine_value_at_target" not in LL.LEAN_OPS
    assert "origin_triangle_area2" not in LL.LEAN_OPS


def test_every_pin_is_a_bare_tactic_proof_with_no_sorry():
    for p in PINS:
        assert "sorry" not in p["body"] and "sorry" not in p["extra"], _id(p)
        assert p["body"].startswith("import Mathlib\n"), _id(p)


# ---------------------------------------------------------------- refusals

def _wrong(text: str) -> str:
    """A guess of the same type that is not the pinned value: every integer inside it moved by one."""
    out, num = [], ""
    for ch in text + " ":
        if ch.isdigit():
            num += ch
            continue
        if num:
            out.append(str(int(num) + 1))
            num = ""
        out.append(ch)
    return "".join(out).rstrip(" ")


@pytest.mark.parametrize("pin", PINS, ids=_id)
def test_an_op_refuses_a_guess_the_numbers_do_not_give(pin):
    wrong = [_wrong(h) for h in pin["holes"]]
    assert wrong != pin["holes"]
    with pytest.raises(LL.LeanOpError) as exc:
        _pin_build(pin, value=wrong)
    assert exc.value.code == "value_disagrees", exc.value


@pytest.mark.parametrize("op", ASSEMBLY_OPS)
def test_a_one_hole_op_refuses_a_second_hole(op):
    pin = next(p for p in PINS if p["op"] == op)
    with pytest.raises(LL.LeanOpError) as exc:
        _pin_build(pin, value=pin["holes"] * 2)
    assert exc.value.code == "op_typing", exc.value


@pytest.mark.parametrize("op,question,refs,value", [
    # one modulus twice, and a modulus 1
    ("joint_residue_period", "Certify the residue case coverage over mod 3 and mod 3; give the combined period.",
     ["n1", "n2"], ["3"]),
    ("joint_residue_period", "Certify the residue case coverage over mod 1 and mod 5; give the combined period.",
     ["n1", "n2"], ["5"]),
    # V·d odd: no such graph (the degree sum is even); d ≥ V: no simple graph
    ("regular_graph_edge_count", "A simple 3-regular graph has 7 vertices; how many edges does it have?",
     ["n1", "n2"], ["10"]),
    ("regular_graph_edge_count", "A simple 7-regular graph has 7 vertices; how many edges does it have?",
     ["n1", "n2"], ["24"]),
    # 4 is a square mod 5: nothing to refute; the exponent is 3, not 2
    ("square_value_count_refutation", "Refute $x^2\\equiv 4\\pmod{5}$ and count the distinct values of $x^2$ modulo 5.",
     ["n1", "n2", "n3"], ["3"]),
    ("square_value_count_refutation", "Refute $x^3\\equiv 3\\pmod{7}$ and count the distinct values of $x^3$ modulo 7.",
     ["n1", "n2", "n3"], ["3"]),
    # the residue 9 is not below the modulus 7; the modulus 101 is past the `decide` budget the op allows
    ("square_value_count_refutation", "Refute $x^2\\equiv 9\\pmod{7}$ and count the distinct values of $x^2$ modulo 7.",
     ["n1", "n2", "n3"], ["4"]),
    ("square_value_count_refutation",
     "Refute $x^2\\equiv 3\\pmod{101}$ and count the distinct values of $x^2$ modulo 101.", ["n1", "n2", "n3"], ["51"]),
    # the line x = 0 passes through O: its image is the line itself, not a circle; R = 0 is no inversion
    ("line_inversion_radius", ("The inversion with centre O=(0, 0) and radius R=6 maps the line l: x=0 onto a circle "
                               "through O; give its radius."), ["n1", "n2", "n3", "n4"], ["6"]),
    ("line_inversion_radius", ("The inversion with centre O=(0, 0) and radius R=0 maps the line l: x=3 onto a circle "
                               "through O; give its radius."), ["n1", "n2", "n3", "n4"], ["0"]),
    # the centre is not the origin
    ("line_inversion_radius", ("The inversion with centre O=(1, 0) and radius R=6 maps the line l: x=3 onto a circle "
                               "through O; give its radius."), ["n1", "n2", "n3", "n4"], ["6"]),
])
def test_an_op_refuses_an_instance_its_proof_does_not_cover(op, question, refs, value):
    with pytest.raises(LL.LeanOpError) as exc:
        _build(op, question, refs, value)
    assert exc.value.code == "op_arg_type", exc.value


# ---------------------------------------------------------------- oracles (another route to each value)

def test_triangle_area2_agrees_with_the_shoelace_formula():
    """`lean.triangle_area2` (28.13) accepts |shoelace| only, and refuses collinear points (W-DUP guard)."""
    import random

    rng = random.Random(28_13)
    refs = [f"n{i}" for i in range(1, 7)]
    for _ in range(300):
        pts = [(rng.randint(-30, 30), rng.randint(-30, 30)) for _ in range(3)]
        shoelace = sum(pts[i][0] * pts[(i + 1) % 3][1] - pts[(i + 1) % 3][0] * pts[i][1] for i in range(3))
        (ax, ay), (bx, by), (cx, cy) = pts
        q = f"Give the area2 nondegeneracy witness. Data: A=({ax}, {ay}), B=({bx}, {by}), C=({cx}, {cy})."
        if shoelace == 0:
            with pytest.raises(LL.LeanOpError) as exc:
                _build("triangle_area2", q, refs, ["0"])
            assert exc.value.code == "op_arg_type"
            continue
        _build("triangle_area2", q, refs, [str(abs(shoelace))])
        with pytest.raises(LL.LeanOpError) as exc:
            _build("triangle_area2", q, refs, [str(abs(shoelace) + 1)])
        assert exc.value.code == "value_disagrees"


def test_joint_residue_period_agrees_with_a_search_over_shifts():
    for m1, m2 in itertools.permutations(range(2, 16), 2):
        span = m1 * m2 + 1
        least = next(p for p in range(1, span + 1)
                     if all((n + p) % m1 == n % m1 and (n + p) % m2 == n % m2 for n in range(span)))
        assert least == lcm(m1, m2)
        q = f"Certify the residue case coverage over mod {m1} and mod {m2}; give the combined period."
        _build("joint_residue_period", q, ["n1", "n2"], [str(least)])


def test_regular_graph_edge_count_and_its_witness_agree_with_an_explicit_graph():
    """The edge count is checked against the circulant graph `u` builds: it is simple and d-regular for every
    instance the op admits, and it has Vd/2 edges."""
    for v in range(2, 31):
        for d in range(1, v):
            q = f"A simple {d}-regular graph has {v} vertices; how many edges does it have?"
            if (v * d) % 2:
                with pytest.raises(LL.LeanOpError):
                    _build("regular_graph_edge_count", q, ["n1", "n2"], [str(v * d // 2)])
                continue
            offs = set(A._circulant_offsets(v, d))
            adj = {(i, j) for i in range(v) for j in range(v) if i != j and ((j - i) % v in offs or (i - j) % v in offs)}
            assert all(sum((i, j) in adj for j in range(v)) == d for i in range(v)), (v, d)
            edges = len(adj) // 2
            built = _build("regular_graph_edge_count", q, ["n1", "n2"], [str(edges)])
            assert f"{{{', '.join(str(o) for o in sorted(offs))}}}" in built.uniqueness_proof


def test_square_value_count_agrees_with_sympy_residue_table():
    for m in range(2, 40):
        squares = set(quadratic_residues(m))  # sympy's list includes 0
        for t in range(m):
            q = f"Refute $x^2\\equiv {t}\\pmod{{{m}}}$ and count the distinct values of $x^2$ modulo {m}."
            if t in squares:
                with pytest.raises(LL.LeanOpError):
                    _build("square_value_count_refutation", q, ["n1", "n2", "n3"], [str(len(squares))])
                continue
            _build("square_value_count_refutation", q, ["n1", "n2", "n3"], [str(len(squares))])


def test_line_inversion_radius_agrees_with_inverting_points_of_the_line():
    """Invert points (d, y) of the line exactly, p ↦ R² p / |p|², and check each image is at distance R²/(2d) from
    (R²/(2d), 0)."""
    for r in range(1, 13):
        for d in range(1, 13):
            rad = Fraction(r * r, 2 * d)
            for y in range(-20, 21):
                n2 = d * d + y * y
                img = (Fraction(r * r * d, n2), Fraction(r * r * y, n2))
                assert (img[0] - rad) ** 2 + img[1] ** 2 == rad ** 2
            q = (f"The inversion with centre O=(0, 0) and radius R={r} maps the line l: x={d} onto a circle through O; "
                 "give its radius.")
            guess = str(rad.numerator) if rad.denominator == 1 else f"{rad.numerator}/{rad.denominator}"
            _build("line_inversion_radius", q, ["n1", "n2", "n3", "n4"], [guess])
