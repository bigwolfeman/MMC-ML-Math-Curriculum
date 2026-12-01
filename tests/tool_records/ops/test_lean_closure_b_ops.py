"""Spec 03 T-703 (W-RC46): the Lean op lanes of 46.1-49.6 and the ops of `ops/lean_closure_b.py`.

`fixtures/lean_closure_b_pins.json` pins one real draw per (op line, outcome) of
`band-46-49-rounded-closure/rounded-closure-b.md`: the first draw of seeds 1-400 that the lane admits and that
selects the line. Each pin holds the question, the guess, the record body, the theorems checked beside `t` and the
answer marks (`ignored/spec03/w-rc46/tools/mkpins.py` writes the file). The AFTER admission kernel-checked every
admitted body on the 3070.

The other tests pin what the ops compute. Each op refuses a guess that is not its value (or names the other
outcome), and refuses references that are not an instance of the object its statement describes, before it writes
a statement. Each op's value is compared with an oracle that takes another route, over 1,000 seeded instances
drawn from the generator's ranges (0/1 matrix products, a permutation matrix's trace, sympy's cycle form, repeated
addition, repeated multiplication, a search over p·a + q·b, `sympy.sqrt_mod`, `sympy.Circle`, `sympy.solve`,
`sympy.Matrix.rank`, `sympy.Point.midpoint` and `sympy.centroid`, the balance equation, `sympy.arg`,
`sympy.Point.scale`). The lanes' `degenerate:` predicates are compared with the property they name.
"""
from __future__ import annotations

import itertools
import json
import random
import re
from fractions import Fraction
from pathlib import Path

import pytest
import sympy
from sympy.combinatorics import Permutation

from olympiad_data.tool_records import admission as AD
from olympiad_data.tool_records import emit as E
from olympiad_data.tool_records import family as F
from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as LL
from olympiad_data.tool_records.ops import transcribe as T

PINS = json.loads((Path(__file__).parent / "fixtures" / "lean_closure_b_pins.json").read_text())
FILES = ["band-46-49-rounded-closure/rounded-closure-b.md"]
# the stages this file's ops and pins own; 49.1 and 49.6 are W-READ2's (ops/lean_closure_read.py, pinned by
# test_lean_closure_read_ops.py)
STAGES = {f"{b}.{i}" for b in (46, 47, 48, 49) for i in range(1, 7)} - {"49.1", "49.6"}
N = 1000
OWN_OPS = ("table_composition_value", "involution_fixed_points", "injective_or_collision", "permutation_cycle_length",
           "additive_hom_value", "power_residue_value", "forced_period", "involutive_scalar_count",
           "lattice_points_on_circle", "tangent_secant_far", "parallel_scale_or_cross", "midpoint_and_centroid",
           "triangle_centroid", "center_of_mass_1d", "root_power_angle_deg", "homothety_chain")
VERDICT = {"injective_or_collision", "parallel_scale_or_cross"}


@pytest.fixture(scope="module")
def fam():
    return F.load_family([F.TRACES / f for f in FILES])


def _lane(fam, stage):
    block = fam.blocks[(stage, f"rounded_closure_{stage.replace('.', '_')}")]["lean"]
    assert block.is_op_lane, f"{stage} is not an op lane"
    return block


def _emit(fam, pin, guess=None):
    lane = _lane(fam, pin["stage"])
    return lane, E.emit(lane, pin["question"], pin["guess"] if guess is None else guess,
                        LS.DrawKey(pin["stage"], pin["lane"], pin["seed"]))


def _id(p):
    return f"{p['stage']}-s{p['seed']}-{p['outcome']}"


def _q(core: str, data: str) -> str:
    """A question in the generator's `Compute exactly.` frame (`rounded_closure_bandc.spin`)."""
    return f"Compute exactly. {core} Values: {data}."


def _lst(xs) -> str:
    return "[" + ",".join(str(x).replace("-", "−") for x in xs) + "]"


# ---------------------------------------------------------------- pins

@pytest.mark.parametrize("pin", PINS, ids=[_id(p) for p in PINS])
def test_every_op_line_writes_its_pinned_record(fam, pin):
    lane, em = _emit(fam, pin)
    assert lane.op_lines[em.filled.bind_index].text == pin["op_line"]
    assert (em.kind, em.outcome) == (pin["kind"], pin["outcome"])
    assert em.body == pin["body"]
    extra, names = E.check_theorems(lane, em)
    assert (extra, list(names)) == (pin["checks"], pin["names"])
    marks = LL.answer_marks(lane, em, pin["question"])
    assert (marks.rule, [em.body[a:b] for a, b in marks.spans]) == (pin["rule"], pin["spans"])


def test_the_pins_cover_every_op_line_every_outcome_and_every_lean_record_lane(fam):
    lines = {(lane.header["stage"], o.text) for by in fam.blocks.values() for lane in by.values()
             if lane.header["stage"] in STAGES and lane.header["tool"] == "lean" for o in lane.op_lines}
    assert {(p["stage"], p["op_line"]) for p in PINS} == lines
    records = {k[0] for k, by in fam.coverage_rows.items() if k[0] in STAGES
               and any(r.status == "record" for r in by.values())}
    assert records == {p["stage"] for p in PINS} | {"46.5"}
    assert len(records) == 19
    outcomes = {(p["stage"], p["outcome"]) for p in PINS if p["stage"] in ("46.3", "48.3")}
    assert outcomes == {("46.3", "injective"), ("46.3", "collision@$0,$1"), ("48.3", "$0"),
                        ("48.3", "not_parallel:cross=$0")}


def test_the_new_ops_are_the_ones_the_lanes_name(fam):
    named = {re.match(r"(?:.*=>\s*)?(\w+)\(", o.text).group(1) for by in fam.blocks.values() for lane in by.values()
             if lane.header["stage"] in STAGES and lane.header["tool"] == "lean" for o in lane.op_lines}
    assert set(OWN_OPS) <= set(LL.LEAN_OPS)
    assert named - set(OWN_OPS) == {"triangle_angle_sum", "inversion_image_distance"}  # 48.4 and 49.2 reuse them
    assert set(OWN_OPS) <= named


def test_every_pin_is_a_bare_tactic_proof_with_no_sorry():
    for p in PINS:
        assert "sorry" not in p["body"] and "sorry" not in p["checks"], _id(p)
        assert re.match(r"import Mathlib\n(open [^\n]+\n)?theorem t ", p["body"]), _id(p)


# ---------------------------------------------------------------- refusals of a wrong guess

def _wrong(guess: str) -> str:
    """The guess with its last integer raised by one (`collision@1,2` -> `collision@1,3`, `-5/2` -> `-5/3`)."""
    m = list(re.finditer(r"[-−]?\d+", guess))[-1]
    v = int(m.group().replace("−", "-")) + 1
    return guess[:m.start()] + str(v) + guess[m.end():]


# 48.4 reuses the band-9 op `triangle_angle_sum` (lean_geometry.py), which takes its value from the guess and leaves
# a wrong one to the kernel; the ops of this file compute theirs.
_VALUE_PINS = [p for p in PINS if p["outcome"] != "injective" and p["stage"] != "48.4"]


@pytest.mark.parametrize("pin", _VALUE_PINS, ids=[_id(p) for p in _VALUE_PINS])
def test_an_op_refuses_a_guess_that_is_not_its_value(fam, pin):
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=_wrong(pin["guess"]))
    assert exc.value.code == "value_disagrees", exc.value.detail


@pytest.mark.parametrize("stage, outcome, other", [("46.3", "injective", "collision@0,1"),
                                                   ("46.3", "collision@$0,$1", "injective"),
                                                   ("48.3", "$0", "not_parallel:cross=1"),
                                                   ("48.3", "not_parallel:cross=$0", "2")])
def test_a_verdict_op_refuses_the_outcome_the_question_does_not_decide(fam, stage, outcome, other):
    pin = next(p for p in PINS if p["stage"] == stage and p["outcome"] == outcome)
    with pytest.raises(E.EmitError) as exc:
        _emit(fam, pin, guess=other)
    assert exc.value.code == "verdict_disagrees", exc.value.detail


# ---------------------------------------------------------------- refusals of a non-instance

_COMP = "Evaluate the composition f(g(x))."
_INV = "Verify f is an involution and count fixed points."
_INJ = "Decide injectivity, giving a collision witness if it fails."
_PERM = "Show f is a permutation, then give the cycle length of the start."


@pytest.mark.parametrize("stage, question, guess, match", [
    ("46.1", _q(_COMP, "f=[0,4,0,3], g=[3,3,3,1] on \\{0..3\\}, x=0"), "3", "leaves"),
    ("46.1", _q(_COMP, "f=[0,2,0,3], g=[3,3,3,1] on \\{0..3\\}, x=7"), "3", "not maps and a point of one domain"),
    ("46.2", _q(_INV, "f=[1,2,0,3] on \\{0..3\\}"), "involution;fixed=1", "is not an involution"),
    ("46.3", _q(_INJ, "f=[0,3,0,3] on \\{0..3\\}"), "collision@0,2", "2 colliding pairs"),
    ("46.3", _q(_INJ, "f=[1,1,1] on \\{0..2\\}"), "collision@0,1", "3 colliding pairs"),
    ("46.6", _q(_PERM, "f=[0,0,1,2] on \\{0..3\\} (a permutation), start=1"), "1", "is not a permutation"),
    ("46.6", _q(_PERM, "f=[1,0,2,3] on \\{0..3\\} (a permutation), start=9"), "1", "is not a permutation"),
    ("47.1", _q("Classify the additive FE and evaluate f at the query.", "additive f on Z_5, f(2)=c=3, query k=2"),
     "1", "stated at 1"),
    ("47.1", _q("Classify the additive FE and evaluate f at the query.", "additive f on Z_5, f(1)=c=7, query k=2"),
     "4", "stated at 1"),
    ("47.2", _q("Evaluate the multiplicative FE at the query.", "multiplicative f on Z_5, f(x)=x^e, e=3, query a=7"),
     "3", "is not a power of a residue"),
    ("47.3", _q("Smallest forced period from the two competing periods.", "periods p=0, q=6"), "6", "not positive"),
    ("47.5", _q("Count the parameters t making the FE consistent.", "f(x)=t·x on Z_61, condition f(f(x))=x"), "2",
     "outside 2..60"),
    ("48.1", _q("How many of the points lie on the circle?", "center O=(0,0), radius²=0, points=[[0,0],[1,2]]"), "1",
     "are not a circle"),
    ("48.1", _q("How many of the points lie on the circle?", "center O=(0,0), radius²=5, points=[[1,2,3],[1,2]]"),
     "1", "is not a point"),
    ("48.2", _q("Compute PC from the tangent-secant power relation.", "PA=6 (tangent), PB=6 (secant near)"), "6",
     "not shorter than the tangent"),
    ("48.3", _q("Are the directions parallel (give the scale factor), else the cross value.", "direction u=[0,0], v=[1,2]"),
     "not_parallel:cross=0", "not two directions"),
    ("48.5", _q("Compute the midpoint of AB and the centroid.", "A=[6,−2,1], B=[−5,−6], C=[3,−2]"),
     "mid=(1/2,−4);centroid=(4/3,−10/3)", "is not a point"),
    ("48.6", _q("Assemble the centroid from the AB midpoint and C.", "A=[6,−2], B=[−5,−6], C=[3]"), "(4/3,−10/3)",
     "is not a point"),
    ("49.3", _q("Compute the 1D center of mass.", "masses=[5,1,2], positions=[2,−3]"), "7/6", "not one system"),
    ("49.3", _q("Compute the 1D center of mass.", "masses=[0,0], positions=[2,−3]"), "0", "not one system"),
    ("49.4", _q("Angle (degrees) of the k-th power of the primitive root.", "order n=0, index k=4"), "0",
     "not a root order"),
    ("49.5", _q("Apply the two homothety scales in sequence to x.", "scales 4/4, 5/4; x=5, center=1"), "25/4",
     "is not 0"),
    ("49.5", _q("Apply the two homothety scales in sequence to x.", "scales 0/4, 5/4; x=5, center=0"), "0",
     "not a nonzero ratio"),
], ids=["table_leaves", "x_outside", "not_involution", "two_pairs", "three_pairs", "not_permutation",
        "start_outside", "not_at_1", "c_outside", "a_outside", "period_zero", "modulus_61", "radius_zero", "point_3d",
        "pb_eq_pa", "u_zero", "point_3d_mid", "point_1d", "masses_longer", "mass_zero", "order_zero", "centre_1",
        "scale_zero"])
def test_an_op_refuses_references_that_are_not_an_instance(fam, stage, question, guess, match):
    with pytest.raises(E.EmitError, match=match) as exc:
        E.emit(_lane(fam, stage), question, guess, LS.DrawKey(stage, "x", 0))
    assert exc.value.code == "op_arg_type"


def _atoms_args(question, refs):
    atoms = T.transcribe(question)
    return [atoms.ref(r) for r in refs]


def test_tables_of_two_sizes_are_not_one_composition():
    """f has 4 entries and g 3: the question has 9 numbers, so no op line of 46.1 reads it; the op refuses the pair."""
    q = _q(_COMP, "f=[0,2,0,3], g=[1,1,1] on \\{0..3\\}, x=0")
    with pytest.raises(LL.LeanOpError, match="not maps and a point of one domain") as exc:
        LL.LEAN_OPS["table_composition_value"].build(_atoms_args(q, ["d1", "d2", "n9"]), [LL.Lit("2")])
    assert exc.value.code == "op_arg_type"


def test_a_hole_count_or_a_hole_that_is_no_rational_is_refused():
    args = _atoms_args(_q("Evaluate the multiplicative FE at the query.",
                          "multiplicative f on Z_5, f(x)=x^e, e=3, query a=2"), ["n1", "n2", "n3"])
    build = LL.LEAN_OPS["power_residue_value"].build
    build(args, [LL.Lit("3")])
    with pytest.raises(LL.LeanOpError) as exc:
        build(args, [LL.Lit("3"), LL.Lit("3")])
    assert exc.value.code == "op_typing"
    with pytest.raises(LL.LeanOpError) as exc:
        build(args, [LL.Lit("x")])
    assert exc.value.code == "op_value"
    inj = _atoms_args(_q(_INJ, "f=[0,1,2] on \\{0..2\\}"), ["d1"])
    LL.LEAN_OPS["injective_or_collision"].build(inj, "injective", [])
    with pytest.raises(LL.LeanOpError) as exc:
        LL.LEAN_OPS["injective_or_collision"].build(inj, "injective", [LL.Lit("1")])
    assert exc.value.code == "op_typing"


# ---------------------------------------------------------------- predicates

class _D:
    def __init__(self, question, answer):
        self.question, self.answer = question, answer


def test_the_46_3_predicate_fires_exactly_on_a_table_with_two_or_more_colliding_pairs(fam):
    lane = _lane(fam, "46.3")
    rng = random.Random(463)
    fired = 0
    for _ in range(N):
        n = rng.randint(3, 6)
        f = [rng.randrange(n) for _ in range(n)]
        pairs = sum(1 for i, j in itertools.combinations(range(n), 2) if f[i] == f[j])
        hit = AD.predicate_hit(lane, _D(_q(_INJ, f"f={_lst(f)} on \\{{0..{n - 1}\\}}"), "injective"))
        assert (hit == "degenerate_instance") == (pairs >= 2), f
        fired += hit is not None
    assert 0 < fired < N


def test_the_49_3_predicate_fires_exactly_when_every_position_is_one(fam):
    lane = _lane(fam, "49.3")
    rng = random.Random(493)
    fired = 0
    for _ in range(N):
        n = rng.randint(2, 3)
        ms = [rng.randint(1, 5) for _ in range(n)]
        xs = [rng.randint(-2, 2) for _ in range(n)]
        hit = AD.predicate_hit(lane, _D(_q("Compute the 1D center of mass.", f"masses={_lst(ms)}, positions={_lst(xs)}"),
                                        "0"))
        assert (hit == "degenerate_instance") == (len(set(xs)) == 1), xs
        fired += hit is not None
    assert 0 < fired < N


@pytest.mark.parametrize("stage, data, degenerate", [
    ("47.1", "additive f on Z_7, f(1)=c=1, query k=4", True),
    ("47.1", "additive f on Z_7, f(1)=c=3, query k=4", False),
    ("48.2", "PA=6 (tangent), PB=6 (secant near)", True),
    ("48.2", "PA=6 (tangent), PB=9 (secant near)", True),
    ("48.2", "PA=6 (tangent), PB=4 (secant near)", False),
    ("49.2", "radius R=6, OP=6", True),
    ("49.2", "radius R=6, OP=4", False),
])
def test_the_number_predicates_name_their_instance(fam, stage, data, degenerate):
    core = {"47.1": "Classify the additive FE and evaluate f at the query.",
            "48.2": "Compute PC from the tangent-secant power relation.",
            "49.2": "Compute the inverse point distance OP′=R²/OP."}[stage]
    hit = AD.predicate_hit(_lane(fam, stage), _D(_q(core, data), "1"))
    assert (hit == "degenerate_instance") == degenerate


# ---------------------------------------------------------------- oracles by another route

def _build(op, question, refs, holes, outcome=None):
    args = _atoms_args(question, refs)
    lits = [LL.Lit(str(h)) for h in holes]
    if op in VERDICT:
        return LL.LEAN_OPS[op].build(args, outcome, lits)
    return LL.LEAN_OPS[op].build(args, lits)


def _accepts_only(op, question, refs, holes, wrong, outcome=None):
    """The op builds with the oracle's holes and refuses the same holes with one changed."""
    _build(op, question, refs, holes, outcome)
    with pytest.raises(LL.LeanOpError) as exc:
        _build(op, question, refs, wrong, outcome)
    assert exc.value.code == "value_disagrees"


def _lean_frac(x) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator} / {x.denominator}"


def _perm_matrix(f) -> sympy.Matrix:
    """The 0/1 matrix M with M e_x = e_{f(x)}."""
    n = len(f)
    return sympy.Matrix(n, n, lambda i, j: 1 if f[j] == i else 0)


def test_table_composition_agrees_with_a_matrix_product():
    rng = random.Random(461)
    for _ in range(N):
        n = rng.randint(3, 6)
        f, g = ([rng.randrange(n) for _ in range(n)] for _ in range(2))
        x = rng.randrange(n)
        col = (_perm_matrix(f) * _perm_matrix(g))[:, x]
        want = next(i for i in range(n) if col[i] == 1)
        q = _q(_COMP, f"f={_lst(f)}, g={_lst(g)} on \\{{0..{n - 1}\\}}, x={x}")
        _accepts_only("table_composition_value", q, ["d1", "d2", f"n{2 * n + 2}"], [want], [(want + 1) % n])


def test_involution_and_fixed_points_agree_with_the_square_and_the_trace_of_the_matrix():
    rng = random.Random(462)
    for _ in range(N):
        n = rng.randint(4, 7)
        f = list(range(n))
        if rng.random() < 0.8:  # an involution: random disjoint transpositions
            elems = rng.sample(range(n), n)
            for a, b in zip(elems[0::2], elems[1::2]):
                if rng.random() < 0.6:
                    f[a], f[b] = b, a
        else:
            f = [rng.randrange(n) for _ in range(n)]
        m = _perm_matrix(f)
        q = _q(_INV, f"f={_lst(f)} on \\{{0..{n - 1}\\}}")
        if m * m != sympy.eye(n):
            with pytest.raises(LL.LeanOpError, match="is not an involution"):
                _build("involution_fixed_points", q, ["d1"], [0])
            continue
        fixed = int(m.trace())
        _accepts_only("involution_fixed_points", q, ["d1"], [fixed], [fixed + 1])


def test_injectivity_and_the_witness_agree_with_a_sort_by_value():
    rng = random.Random(4630)
    for _ in range(N):
        n = rng.randint(3, 6)
        f = [rng.randrange(n) for _ in range(n)]
        order = sorted(range(n), key=lambda i: (f[i], i))
        runs = [list(g) for _, g in itertools.groupby(order, key=lambda i: f[i])]
        pairs = [(r[a], r[b]) for r in runs for a, b in itertools.combinations(range(len(r)), 2)]
        q = _q(_INJ, f"f={_lst(f)} on \\{{0..{n - 1}\\}}")
        if not pairs:
            _build("injective_or_collision", q, ["d1"], [], "injective")
            with pytest.raises(LL.LeanOpError) as exc:
                _build("injective_or_collision", q, ["d1"], [0, 1], "collision@$0,$1")
            assert exc.value.code == "verdict_disagrees"
        elif len(pairs) == 1:
            (i, j), = pairs
            _accepts_only("injective_or_collision", q, ["d1"], [i, j], [i, j + 1], "collision@$0,$1")
        else:
            with pytest.raises(LL.LeanOpError, match="colliding pairs") as exc:
                _build("injective_or_collision", q, ["d1"], [pairs[0][0], pairs[0][1]], "collision@$0,$1")
            assert exc.value.code == "op_arg_type"


def test_the_cycle_length_agrees_with_sympy_cycle_form():
    rng = random.Random(466)
    for _ in range(N):
        n = rng.randint(3, 6)
        f = rng.sample(range(n), n)
        s = rng.randrange(n)
        cyc = next((c for c in Permutation(f).cyclic_form if s in c), [s])
        q = _q(_PERM, f"f={_lst(f)} on \\{{0..{n - 1}\\}} (a permutation), start={s}")
        _accepts_only("permutation_cycle_length", q, ["d1", f"n{n + 2}"], [len(cyc)], [len(cyc) + 1])


def test_the_additive_map_agrees_with_repeated_addition():
    rng = random.Random(471)
    for _ in range(N):
        m = rng.randint(4, 9)
        c, k = rng.randint(1, m - 1), rng.randint(2, m - 1)
        v = 0
        for _ in range(k):  # f(k) = f(1) + ... + f(1), k times
            v = (v + c) % m
        q = _q("Classify the additive FE and evaluate f at the query.", f"additive f on Z_{m}, f(1)=c={c}, query k={k}")
        _accepts_only("additive_hom_value", q, ["n1", "n2", "n3", "n4"], [v], [v + 1])


def test_the_power_residue_agrees_with_repeated_multiplication():
    rng = random.Random(472)
    for _ in range(N):
        m, e = rng.randint(4, 9), rng.randint(2, 4)
        a = rng.randint(2, m - 1)
        r = 1
        for _ in range(e):
            r = r * a % m
        q = _q("Evaluate the multiplicative FE at the query.", f"multiplicative f on Z_{m}, f(x)=x^e, e={e}, query a={a}")
        _accepts_only("power_residue_value", q, ["n1", "n2", "n3"], [r], [r + 1])


def test_the_forced_period_agrees_with_the_least_positive_combination():
    rng = random.Random(473)
    for _ in range(N):
        p, q_ = rng.randint(1, 36), rng.randint(1, 36)
        least = min(a * p + b * q_ for a in range(-q_, q_ + 1) for b in range(-p, p + 1) if a * p + b * q_ > 0)
        q = _q("Smallest forced period from the two competing periods.", f"periods p={p}, q={q_}")
        _accepts_only("forced_period", q, ["n1", "n2"], [least], [least + 1])


def test_the_involutive_scalar_count_agrees_with_sympy_sqrt_mod():
    for m in range(2, 61):
        want = len(sympy.sqrt_mod(1, m, all_roots=True))
        q = _q("Count the parameters t making the FE consistent.", f"f(x)=t·x on Z_{m}, condition f(f(x))=x")
        _accepts_only("involutive_scalar_count", q, ["n1"], [want], [want + 1])


def test_the_points_on_the_circle_agree_with_sympy_circle():
    rng = random.Random(481)
    for _ in range(N):
        r2 = rng.choice([5, 10, 13, 25])
        pts = [(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(4)]
        circle = sympy.Circle(sympy.Point(0, 0), sympy.sqrt(r2))
        want = sum(1 for p in pts if sympy.Point(*p) in circle)
        data = f"center O=(0,0), radius²={r2}, points=[{','.join(_lst(p) for p in pts)}]"
        _accepts_only("lattice_points_on_circle", _q("How many of the points lie on the circle?", data),
                      ["d1", "n3", "d2"], [want], [want + 1])


def test_the_far_segment_agrees_with_sympy_solve():
    pc = sympy.Symbol("pc")
    for pa in range(3, 13):
        for pb in (d for d in range(1, pa) if pa * pa % d == 0):
            (want,) = sympy.solve(sympy.Eq(pa ** 2, pb * pc), pc)
            q = _q("Compute PC from the tangent-secant power relation.", f"PA={pa} (tangent), PB={pb} (secant near)")
            _accepts_only("tangent_secant_far", q, ["n1", "n2"], [want], [want + 1])


def test_parallel_or_cross_agrees_with_the_rank_and_the_determinant():
    rng = random.Random(483)
    k = sympy.Symbol("k")
    for _ in range(N):
        u = [rng.randint(-5, 5), rng.randint(-5, 5)]
        if u == [0, 0]:
            continue
        v = [x * rng.randint(-4, 4) for x in u] if rng.random() < 0.5 else [rng.randint(-6, 6), rng.randint(-6, 6)]
        mat = sympy.Matrix([u, v])
        q = _q("Are the directions parallel (give the scale factor), else the cross value.",
               f"direction u={_lst(u)}, v={_lst(v)}")
        if mat.rank() < 2:
            (scale,) = sympy.solve([v[i] - k * u[i] for i in range(2)], k, dict=True)
            want = scale[k]
            _accepts_only("parallel_scale_or_cross", q, ["d1", "d2"], [_lean_frac(want)], [_lean_frac(want + 1)], "$0")
        else:
            det = mat.det()
            _accepts_only("parallel_scale_or_cross", q, ["d1", "d2"], [det], [det + 1], "not_parallel:cross=$0")


def test_midpoint_and_centroid_agree_with_sympy_geometry():
    rng = random.Random(485)
    for _ in range(N):
        A, B, C = ([rng.randint(-6, 6), rng.randint(-6, 6)] for _ in range(3))
        pa, pb, pc = (sympy.Point(*p) for p in (A, B, C))
        mid, cen = pa.midpoint(pb), sympy.centroid(pa, pb, pc)
        data = f"A={_lst(A)}, B={_lst(B)}, C={_lst(C)}"
        want = [_lean_frac(c) for c in (mid.x, mid.y, cen.x, cen.y)]
        _accepts_only("midpoint_and_centroid", _q("Compute the midpoint of AB and the centroid.", data),
                      ["d1", "d2", "d3"], want, want[:3] + [_lean_frac(cen.y + 1)])
        want = [_lean_frac(c) for c in (cen.x, cen.y)]
        _accepts_only("triangle_centroid", _q("Assemble the centroid from the AB midpoint and C.", data),
                      ["d1", "d2", "d3"], want, [_lean_frac(cen.x + 1), want[1]])


def test_the_center_of_mass_agrees_with_the_balance_equation():
    rng = random.Random(493)
    c = sympy.Symbol("c")
    for _ in range(N):
        n = rng.randint(2, 3)
        ms = [rng.randint(1, 5) for _ in range(n)]
        xs = [rng.randint(-6, 6) for _ in range(n)]
        (want,) = sympy.solve(sum(m * (x - c) for m, x in zip(ms, xs)), c)
        q = _q("Compute the 1D center of mass.", f"masses={_lst(ms)}, positions={_lst(xs)}")
        _accepts_only("center_of_mass_1d", q, ["d1", "d2"], [_lean_frac(want)], [_lean_frac(want + 1)])


def test_the_root_angle_agrees_with_sympy_arg():
    for n in range(3, 9):
        for k in range(0, 3 * n + 1):
            a = sympy.arg(sympy.exp(2 * sympy.pi * sympy.I * k / n))  # in (-π, π]
            deg = sympy.nsimplify((a if a >= 0 else a + 2 * sympy.pi) * 180 / sympy.pi)
            q = _q("Angle (degrees) of the k-th power of the primitive root.", f"order n={n}, index k={k}")
            _accepts_only("root_power_angle_deg", q, ["n1", "n2"], [_lean_frac(deg)], [_lean_frac(deg + 1)])


def test_the_homothety_chain_agrees_with_sympy_point_scale():
    rng = random.Random(495)
    for _ in range(N):
        p1, q1, p2, q2 = rng.randint(1, 5), rng.randint(2, 5), rng.randint(1, 5), rng.randint(2, 5)
        x = rng.randint(1, 20)
        o = sympy.Point(0, 0)
        img = sympy.Point(x, 0).scale(sympy.Rational(p1, q1), 1, o).scale(sympy.Rational(p2, q2), 1, o).x
        q = _q("Apply the two homothety scales in sequence to x.", f"scales {p1}/{q1}, {p2}/{q2}; x={x}, center=0")
        _accepts_only("homothety_chain", q, [f"n{i}" for i in range(1, 7)], [_lean_frac(img)], [_lean_frac(img + 1)])
