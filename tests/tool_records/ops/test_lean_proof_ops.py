"""Spec 03 T-606 (W-VD): the Lean verdict ops of bands 24-27 (`ops/lean_proof.py`).

`fixtures/lean_proof_verdict_pins.json` holds one admitted draw of seeds 1-400 per (verdict op, outcome), compiled
through the op lanes of `band-24-27-proof-machinery/` in a tree with the verdict routing of `ops/lean.py`
(`ignored/spec03/w-la/needs/lean-verdict-op-lanes.patch`). Every pinned body is the template lane's body for the same
draw, except the F-11 rows (`f11`: 27.16 `on_circle` and `midpoint` write `x ≠ y`, not `¬ x = y`). The tests call each
op's `build` directly, so they run in a tree without the routing too; the registration test checks both trees.

The decision tests compare each op's outcome with an oracle that takes another route (brute force over the residues,
sympy's geometry), on seeded instances inside the lanes' ranges.
"""
from __future__ import annotations

import json
import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest
import sympy as sp

from olympiad_data.core.record_format import lean_answer_marks
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import lean_proof as P
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_proof_verdict_pins.json").read_text())


def _args(question: str, refs: list) -> list:
    atoms = T.transcribe(question)
    return [atoms.ref(r) for r in refs]


def _build(pin, outcome=None, holes=None, question=None):
    q = question or pin["question"]
    value = [LL.Lit(h) for h in (pin["holes"] if holes is None else holes)]
    return P.VERDICTS[pin["op"]].build(_args(q, pin["refs"]), outcome or pin["outcome"], value)


def _marks(built):
    """The answer marks `ops.lean.answer_marks` gives an op lane's record (other outcomes with open holes)."""
    st = built.statement
    body = st.body(list(built.proof))
    alts = [replace(o, holes=tuple(f"v{k}" for k in range(1, len(o.holes) + 1))).signature for _, o in built.others]
    holes = [(int(h[0]), int(h[1]), int(h[2])) for h in st.match.holes]
    return lean_answer_marks(body, st.kind, st.signature, holes=holes, alternatives=alts)


@pytest.mark.parametrize("pin", PINS, ids=[f"{p['op']}-{p['outcome']}" for p in PINS])
def test_every_verdict_op_writes_its_pinned_record(pin):
    built = _build(pin)
    st = built.statement
    assert st.kind == LS.outcome_kind(pin["outcome"])
    body = st.body(list(built.proof))
    assert body == pin["body"]
    op = E.LeanOp(st, dict(built.others), {k: tuple(v) for k, v in built.refutes}, built.witness,
                  built.uniqueness_proof)
    extra, names = E.lean_op_theorems(op)
    assert (extra, list(names)) == (pin["extra"], pin["names"])
    marks = _marks(built)
    assert (marks.rule, [body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


def test_the_pins_cover_every_outcome_of_every_op():
    """Every op this module defines (`VERDICTS` also holds the verdict ops of `lean_counting.py`, pinned there)."""
    pinned = {(p["op"], p["outcome"]) for p in PINS}
    assert pinned == {(n, o) for n, v in P.VERDICTS.items() if v.build.__module__ == P.__name__ for o in v.outcomes}


def test_every_other_outcome_is_stated_and_refuted_or_a_negation_pair():
    for pin in PINS:
        built = _build(pin)
        others = dict(built.others)
        assert set(others) == set(P.VERDICTS[pin["op"]].outcomes) - {pin["outcome"]}, pin["op"]
        refuted = dict(built.refutes)
        for label, st in others.items():
            pair = (st.kind == built.statement.kind == "verdict"
                    and LS.negation_pair(built.statement.signature, st.signature))
            assert pair != (label in refuted), (pin["op"], label)


def test_f11_writes_the_mathlib_negation_and_weighs_the_relation():
    """lean-recipes.md §4 F-11: `x ≠ y` where the template wrote `¬ x = y`; both outcomes weigh `=` / `≠`."""
    f11 = [p for p in PINS if p["op"] in ("point_on_circle", "segment_midpoint")]
    assert {p["outcome"] for p in f11 if p["f11"]} == {"¬on_circle(P, O)", "¬midpoint(M, A, B)"}
    for p in f11:
        assert "¬" not in p["body"] and p["spans"] == (["≠"] if p["f11"] else ["="]), p


def test_verdict_ops_are_registered_exactly_when_ops_lean_routes_them():
    routed = "verdict" in LL.LEAN_OP_KINDS
    assert {n for n in P.VERDICTS if n in LL.LEAN_OPS} == (set(P.VERDICTS) if routed else set())
    if routed:
        for name, v in P.VERDICTS.items():
            op = LL.LEAN_OPS[name]
            want = ("verdict", LL.LANE_TYPED, v.params, v.hole_type)
            assert (op.kind, op.comparator, op.params, op.hole_type) == want


# ---------------------------------------------------------------- refusals

def _pin(op, outcome=None):
    return next(p for p in PINS if p["op"] == op and (outcome is None or p["outcome"] == outcome))


def test_an_op_refuses_the_outcome_the_numbers_do_not_decide():
    for pin in PINS:
        for other in P.VERDICTS[pin["op"]].outcomes:
            if other == pin["outcome"]:
                continue
            holes = ["0", "1"] if other == LS.VALUE_OUTCOME else []
            with pytest.raises(LL.LeanOpError) as exc:
                _build(pin, outcome=other, holes=holes)
            assert exc.value.code == "verdict_disagrees", (pin["op"], other, exc.value.detail)


def test_an_op_refuses_a_label_it_does_not_decide_and_a_hole_on_a_label():
    pin = _pin("line_circle_position", "tangent")
    with pytest.raises(LL.LeanOpError) as exc:
        _build(pin, outcome="touching")
    assert exc.value.code == "verdict_outcome"
    with pytest.raises(LL.LeanOpError) as exc:
        _build(pin, holes=["1"])
    assert exc.value.code == "op_typing"


def test_the_merged_class_must_be_the_one_the_system_gives():
    pin = _pin("crt_merge_or_refute", LS.VALUE_OUTCOME)
    r, m = pin["holes"]
    with pytest.raises(LL.LeanOpError) as exc:
        _build(pin, holes=[str(int(r) + 1), m])
    assert exc.value.code == "value_disagrees"
    with pytest.raises(LL.LeanOpError) as exc:
        _build(pin, holes=[r, str(2 * int(m))])
    assert exc.value.code == "value_disagrees"


@pytest.mark.parametrize("op,question,refs", [
    # u = 0: perpendicular and parallel both hold, so neither label is the verdict
    ("direction_relation", "Recompute the direction-vector identity for u=[0, 0], v=[-6, 6].",
     ["n1", "n2", "n3", "n4"]),
    # P = A: on the line, neither strictly between nor outside the segment
    ("collinear_position", "Recompute the incidence identity for A=[2, 3], B=[26, 27], P=[2, 3].",
     ["n1", "n2", "n3", "n4", "n5", "n6"]),
    # k = 6 is neither a square nor a prime: no recipe decides it
    ("coprime_square_descent", "Does x^2=6y^2 admit a positive integer solution with gcd(x,y)=1? Certify your verdict.",
     ["n2"]),
    # k = 3 without coprimality: the strong-induction recipe is the one for k = 2
    ("even_square_descent", "Determine whether x^2=3y^2 admits positive integers x,y, and certify the verdict.",
     ["n2"]),
    # B = C: every label of the lane states B ≠ C
    ("configuration_degeneracy", "Check whether A=[0, 5], line(B=[1, 1],C=[1, 1]), circle O=[0, 0] r²=2 through "
                                 "D=[1, 1] hits a degenerate case.", [f"n{k}" for k in range(1, 12)]),
    # A on line BC and D off the circle: two defects, no label of the lane
    ("configuration_degeneracy", "Check whether A=[0, 0], line(B=[1, 1],C=[2, 2]), circle O=[0, 0] r²=5 through "
                                 "D=[1, 1] hits a degenerate case.", [f"n{k}" for k in range(1, 12)]),
])
def test_an_instance_no_outcome_describes_is_refused(op, question, refs):
    for outcome in P.VERDICTS[op].outcomes:
        with pytest.raises(LL.LeanOpError) as exc:
            P.VERDICTS[op].build(_args(question, refs), outcome, [])
        assert exc.value.code == "verdict_undecided", (op, outcome, exc.value.detail)


def test_the_gcd_surface_reads_the_moduli_from_the_congruences():
    """25.6 `Using \\gcd(a,b), …`: the template read the moduli from the gcd's arguments; the op reads each
    congruence's own modulus, so a question that lists the gcd's arguments in the other order keeps its system."""
    q = "Using \\gcd(12,8), decide whether x==4 mod 8, x==8 mod 12 admits a common solution and produce it or reject."
    built = P.VERDICTS["crt_merge_or_refute"].build(_args(q, ["n3", "n4", "n5", "n6"]), LS.VALUE_OUTCOME,
                                                    [LL.Lit("20"), LL.Lit("24")])
    assert built.statement.signature.startswith("theorem t : (∀ x : ℕ, x % 8 = 4 ∧ x % 12 = 8 ↔ x % 24 = 20)")


def test_the_line_circle_op_reads_q_from_its_own_numbers():
    """27.14: the template bound q's second coordinate to p's (`#4=s2`); every draw of seeds 1-400 has a horizontal
    line, so the records agree, but a slanted line must keep its own q."""
    q = ("Classify the line through p=[0, 0], q=[3, 4], center=[0, 0], r²=4 against the circle: "
         "tangent, secant, or disjoint?")
    built = P.VERDICTS["line_circle_position"].build(_args(q, [f"n{k}" for k in range(1, 8)]), "secant", [])
    assert "(h2 : q = !₂[3, 4])" in built.statement.signature


# ---------------------------------------------------------------- decisions against an oracle by another route

def _crt_brute(r1, m1, r2, m2):
    m = sp.ilcm(m1, m2)
    xs = [x for x in range(m) if x % m1 == r1 and x % m2 == r2]
    return None if not xs else (xs[0], m)


def test_crt_merge_agrees_with_brute_force_over_one_period():
    rng = random.Random(606)
    for _ in range(1000):
        m1, m2 = rng.randint(2, 40), rng.randint(2, 40)
        r1, r2 = rng.randrange(m1), rng.randrange(m2)
        assert P.crt_merge(r1, m1, r2, m2) == _crt_brute(r1, m1, r2, m2), (r1, m1, r2, m2)


def _pts(rng, n, lo=-20, hi=20):
    return [(rng.randint(lo, hi), rng.randint(lo, hi)) for _ in range(n)]


def test_equidistant_point_agrees_with_sympy_concyclicity():
    rng = random.Random(275)
    hits = 0
    for i in range(1500):
        a, b, c = _pts(rng, 3, -12, 12)
        if i % 2 and not sp.Point.is_collinear(sp.Point(*a), sp.Point(*b), sp.Point(*c)):
            # a fourth point on the circle through a, b, c half the time (reflect a across the center)
            o = P.circumcenter(a, b, c)
            d = (2 * o[0] - a[0], 2 * o[1] - a[1])
            if d[0].denominator != 1 or d[1].denominator != 1:
                d = _pts(rng, 1, -12, 12)[0]
            d = (int(d[0]), int(d[1]))
        else:
            d = _pts(rng, 1, -12, 12)[0]
        pts = [sp.Point(*p) for p in (a, b, c, d)]
        distinct = len(set((a, b, c, d))) == 4
        if not distinct:
            continue
        want = sp.Point.is_concyclic(*pts)
        got = P.equidistant_point([a, b, c, d]) is not None
        hits += want
        assert got == want, (a, b, c, d)
    assert hits > 100


def test_circumcenter_is_equidistant_and_matches_sympy():
    rng = random.Random(5)
    for _ in range(500):
        a, b, c = _pts(rng, 3)
        o = P.circumcenter(a, b, c)
        if sp.Point.is_collinear(*(sp.Point(*p) for p in (a, b, c))):
            assert o is None
            continue
        so = sp.Triangle(*(sp.Point(*p) for p in (a, b, c))).circumcenter
        got = (sp.Rational(o[0].numerator, o[0].denominator), sp.Rational(o[1].numerator, o[1].denominator))
        assert got == (so.x, so.y)


def _q(points: list, extra: str = "", start: int = 0) -> str:
    """A question writing `points` as `X=[x, y]` structures, in order (named by letters, so no name holds a digit)."""
    return ", ".join(f"{'ABCDEFGHJKLMN'[start + i]}=[{x}, {y}]" for i, (x, y) in enumerate(points)) + extra


def _decide(op, question, refs):
    """The outcome `op` builds for the instance: the one outcome its `build` does not refuse."""
    args = _args(question, refs)
    ok = []
    for o in P.VERDICTS[op].outcomes:
        try:
            P.VERDICTS[op].build(args, o, [])
            ok.append(o)
        except LL.LeanOpError as exc:
            assert exc.code in ("verdict_disagrees", "verdict_undecided"), exc.detail
    assert len(ok) <= 1, (op, question, ok)
    return ok[0] if ok else None


def _refs(n):
    return [f"n{k}" for k in range(1, n + 1)]


def test_geometry_decisions_agree_with_sympy():
    rng = random.Random(27)
    S = lambda p: sp.Point(*p)  # noqa: E731
    seen = set()
    real = _decide

    def _decide_seen(op, question, refs):
        got = real(op, question, refs)
        seen.add((op, got))
        return got

    _d = _decide_seen
    for _ in range(150):
        # 27.16 / 27.2: a point on a circle (centered lattice circle, often on it)
        o, p = _pts(rng, 2, -9, 9)
        r2 = (p[0] - o[0]) ** 2 + (p[1] - o[1]) ** 2 + rng.choice([0, 0, 1, -1])
        if r2 > 0:
            got = _d("point_on_circle", _q([p, o], f", r²={r2}"), _refs(5))
            assert got == ("on_circle(P, O)" if S(p).distance(S(o)) ** 2 == r2 else "¬on_circle(P, O)")
        # 27.16 midpoint
        a, b = _pts(rng, 2)
        m = ((a[0] + b[0]) // 2, (a[1] + b[1]) // 2) if rng.random() < 0.6 else _pts(rng, 1)[0]
        got = _d("segment_midpoint", _q([a, b, m]), _refs(6))
        want = "midpoint(M, A, B)" if (S(a) + S(b)) / 2 == S(m) else "¬midpoint(M, A, B)"
        assert got == want
        # 27.16 foot of the perpendicular
        a, b, q = _pts(rng, 3, -9, 9)
        if a != b:
            foot = sp.Line(S(a), S(b)).projection(S(q))
            f = (int(foot.x), int(foot.y)) if foot.x.is_integer and foot.y.is_integer and rng.random() < 0.7 \
                else _pts(rng, 1, -9, 9)[0]
            got = _d("perpendicular_foot", _q([a, b, q, f]), _refs(8))
            assert got == ("foot(F, Q, AB)" if foot == S(f) else "¬foot(F, Q, AB)")
        # 27.3 direction vectors
        u = _pts(rng, 1, -6, 6)[0]
        k = rng.randint(-3, 3)
        v = rng.choice([(k * u[0], k * u[1]), (-k * u[1], k * u[0]), _pts(rng, 1, -6, 6)[0]])
        dot, cross = sp.Matrix(u).dot(sp.Matrix(v)), sp.Matrix([[u[0], u[1]], [v[0], v[1]]]).det()
        want = "u⟂v" if dot == 0 and cross != 0 else ("u∥v" if cross == 0 and dot != 0 else None)
        assert _d("direction_relation", _q([u, v]), _refs(4)) == want
        # 27.2 position of a collinear point
        a, b = _pts(rng, 2, -8, 8)
        t = rng.choice([Fraction(-1), Fraction(1, 2), Fraction(2), Fraction(1, 3), Fraction(0), Fraction(1)])
        p = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
        if a != b and p[0].denominator == 1 and p[1].denominator == 1:
            p = (int(p[0]), int(p[1])) if rng.random() < 0.8 else _pts(rng, 1, -8, 8)[0]
            seg = sp.Segment(S(a), S(b))
            if S(p) in (S(a), S(b)) or not sp.Point.is_collinear(S(a), S(b), S(p)):
                want = None
            else:
                want = "between(P,A,B)" if seg.contains(S(p)) else "on_line(P,A,B)"
            assert _d("collinear_position", _q([a, b, p]), _refs(6)) == want
        # 27.14 a line and a circle
        p, q, c = _pts(rng, 3, -9, 9)
        r2 = rng.randint(1, 60)
        if p != q:
            d2 = sp.Line(S(p), S(q)).distance(S(c)) ** 2
            if d2.is_integer and d2 > 0 and rng.random() < 0.5:
                r2 = int(d2)  # the tangent case, which a random r² almost never hits
            want = "tangent" if d2 == r2 else ("secant" if d2 < r2 else "disjoint")
            assert _d("line_circle_position", _q([p, q, c], f", r²={r2}"), _refs(7)) == want
    for op in ("point_on_circle", "segment_midpoint", "perpendicular_foot", "direction_relation", "collinear_position",
               "line_circle_position"):
        assert {(op, o) for o in P.VERDICTS[op].outcomes} <= seen, (op, sorted(x for x in seen if x[0] == op))


def test_configuration_decisions_agree_with_sympy():
    rng = random.Random(271)
    S = lambda p: sp.Point(*p)  # noqa: E731
    seen = set()
    for _ in range(300):
        a, b, c, o = _pts(rng, 4, -9, 9)
        if rng.random() < 0.3:
            c = (2 * b[0] - a[0], 2 * b[1] - a[1])  # A on line BC
        d = _pts(rng, 1, -9, 9)[0]
        r2 = (d[0] - o[0]) ** 2 + (d[1] - o[1]) ** 2 + rng.choice([0, 0, 2, -2])
        if r2 <= 0:
            continue
        col, on = sp.Point.is_collinear(S(a), S(b), S(c)), S(d).distance(S(o)) ** 2 == r2
        want = None if b == c else {(False, True): P._NONDEG, (True, True): P._DEG_LINE,
                                    (False, False): P._DEG_CIRCLE}.get((col, on))
        q = f"A=[{a[0]}, {a[1]}], line(B=[{b[0]}, {b[1]}],C=[{c[0]}, {c[1]}]), circle O=[{o[0]}, {o[1]}] r²={r2} " \
            f"through D=[{d[0]}, {d[1]}]."
        got = _decide("configuration_degeneracy", q, _refs(11))
        assert got == want, q
        seen.add(got)
    assert {P._NONDEG, P._DEG_LINE, P._DEG_CIRCLE} <= seen


def test_circle_decisions_agree_with_sympy():
    rng = random.Random(2715)
    S = lambda p: sp.Point(*p)  # noqa: E731
    seen = set()
    for _ in range(200):
        # 27.6: four points on a given lattice circle (x² + y² = 25 or 65 has many lattice points)
        o = _pts(rng, 1, -5, 5)[0]
        r2 = rng.choice([25, 65])
        ring = [(x, y) for x in range(-9, 10) for y in range(-9, 10) if x * x + y * y == r2]
        pts = [(o[0] + x, o[1] + y) for x, y in rng.sample(ring, 4)]
        if rng.random() < 0.5:
            pts[rng.randrange(4)] = _pts(rng, 1, -14, 14)[0]
        want = "cyclic(ABCD)" if all(S(p).distance(S(o)) ** 2 == r2 for p in pts) else "not_cyclic(ABCD)"
        got = _decide("cyclic_on_circle", _q([o]) + f", r²={r2}, " + _q(pts, start=1), _refs(11))
        assert got == want
        # 27.5: the same four points, no circle given
        if len(set(pts)) == 4 and not sp.Point.is_collinear(*(S(p) for p in pts[:3])):
            want5 = "concyclic(A,B,C,D)" if sp.Point.is_concyclic(*(S(p) for p in pts)) else "not_concyclic(A,B,C,D)"
            assert _decide("concyclic_four", _q(pts), _refs(8)) == want5
            # 27.15: the same four points with a tangent line at A
            c2, t = _pts(rng, 2, -9, 9)
            if t != pts[0]:
                tr2 = int(sp.Line(S(pts[0]), S(t)).distance(S(c2)) ** 2) if rng.random() < 0.5 else rng.randint(1, 50)
                tangent = sp.Line(S(pts[0]), S(t)).distance(S(c2)) ** 2 == tr2
                cyc = sp.Point.is_concyclic(*(S(p) for p in pts))
                q15 = _q(pts + [c2]) + f", r²={tr2}, " + _q([t], start=5)
                want15 = f"{'' if cyc else '¬'}cyclic(ABCD) ∧ {'' if tangent else '¬'}tangent(A,⊙O)"
                assert _decide("concyclic_and_tangent", q15, _refs(13)) == want15
                seen.add(want15)
        seen.add(got)
    assert {"cyclic(ABCD)", "not_cyclic(ABCD)"} <= seen and len(seen) >= 4


def test_descent_decisions_agree_with_sympy():
    for k in range(1, 120):
        q25 = f"Does x^2={k}y^2 admit a positive integer solution with gcd(x,y)=1? Certify your verdict."
        q26 = f"Determine whether x^2={k}y^2 admits positive integers x,y, and certify the verdict."
        square = sp.sqrt(k).is_integer
        want25 = "descent invalid" if square else ("∄ ℤ⁺ solution" if sp.isprime(k) else None)
        want26 = "descent invalid" if square else ("∄ ℤ⁺ solution" if k == 2 else None)
        assert _decide("coprime_square_descent", q25, ["n2"]) == want25, k
        assert _decide("even_square_descent", q26, ["n2"]) == want26, k
