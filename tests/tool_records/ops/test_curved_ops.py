"""Band-63 and band-64 Python ops (`ops/curved.py`, W-G63): parity, oracle and falsification.

Every op: its seeded generator writes questions in the real lanes' shapes, the transcriber reads them, every
emitter is compiled and run, all emitters print the same text, and that text equals the op's `reference`
oracle, which computes by another route (exact Fractions, the unit-circle table, the arccosh of a rational
square, the matrix product checked against substitution). The T-306 gate runs `OPS_PARITY_N=1000`.
"""
from __future__ import annotations

import pytest
from test_parity import N_INPUTS, diversity_bar, parity_failures, parity_run

from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.pyexec import PyExecutor

CURVED = sorted(op.name for op in R.all_ops() if op.module == "curved")


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def test_the_curved_module_registers_its_ops():
    assert len(CURVED) >= 25, CURVED


@pytest.mark.parametrize("name", CURVED)
def test_every_curved_emitter_prints_the_same_and_the_reference(ex, name):
    op = R.lookup(name)
    assert op.parity is not None and op.reference is not None
    failures, seen, _n_bodies, n_questions = parity_run(op, ex)
    assert failures == [], failures[:3]
    assert max(seen) == len(op.python_emitters), (seen, len(op.python_emitters))
    assert n_questions >= diversity_bar(op, N_INPUTS), n_questions


# ---------------------------------------------------------------- refusals: an instance the op does not describe

from op_draws import op_lane

from olympiad_data.tool_records.ops import compile as OC


def _refused(question: str, op_line: str, *lines: str) -> str:
    """The compile error code when every emitter of the op line steps aside on this question."""
    lane = op_lane("x.1", "refusal", *lines, f"op: {op_line}")
    with pytest.raises(OC.CompileError) as exc:
        OC.fill_variants(lane, question)
    return exc.value.code


@pytest.mark.parametrize("question,op_line,lines", [
    # a point on or outside the unit circle has no Poincaré distance from 0
    ("Compute $D$ distance from $0$ to $5/4$.", "poincare_center_distance(m3)", ("wording: 0",)),
    ("Use model conversion for $p=(3/5,4/5)$, then compute $d(O,X)$.", "poincare_center_distance(d1)", ()),
    # two diameter points out of order, or outside (−1, 1)
    ("In $D$, find distance from $1/2$ to $−1/2$.", "poincare_segment_distance(m2, m3)", ()),
    ("In $D$, find distance from $−3/2$ to $1/2$.", "poincare_segment_distance(m2, m3)", ()),
    # the D→K round trip: a boundary point, or a radius where the question gives no point to map
    ("For $p=(3/5,4/5)$, compute $d$ in $D$ and in $K$ after $D→K$.", "klein_round_trip(d1)", ("declare: pairs=tuple",)),
    ("Use $D$ formula for $r=1/2$.", "klein_round_trip(m2)", ()),
    # a Klein point on the boundary
    ("In $K$, find $d(0,Q)$ for $Q=(3/5,4/5)$.", "klein_center_distance(d1)", ("wording: 0",)),
    # a point off the upper sheet: B(V, V) ≠ 1, or the lower sheet
    ("Compute Lorentz distance for $U=(1,0,0)$, $V=(2,1,0)$.", "lorentz_distance(d1, d2)", ()),
    ("Check $X∈L$ for $X=(−5/3,4/3,0)$.", "on_hyperboloid(d1)", ()),
    ("Compute $L→D$ for $X=(2,1,0)$.", "hyperboloid_to_poincare(d1)", ()),
    # a disk point on the boundary has no hyperboloid image
    ("Find $X$ for $p=(3/5,−4/5)$.", "poincare_to_hyperboloid(d1)", ()),
    # K > 0 is no hyperbolic plane
    ("$K=5$, $δ=π/2$. Compute area.", "hyperbolic_area(m2, m1)", ()),
    # an angle sum of at least π is no hyperbolic triangle
    ("Find angle $δ$ for $π/2,π/3,π/4$.", "hyperbolic_defect(m2)", ()),
    # an angle sum of at most 180° is no spherical triangle
    ("Convert $60°,60°,60°$ and compute $E$.", "spherical_excess_degrees(n1, n2, n3)", ()),
    ("Compute $S$ area for $R=2$ and angles $π/6,π/6,π/6$.", "spherical_triangle_area(m2, m3)", ()),
    # a zero radius or height
    ("$R=0$. Compute $S$ and $V$.", "sphere_area_volume(m1)", ()),
    ("$r=0$, $h=7$. Compute lateral area.", "cone_lateral_area(m1, m2)", ()),
    # ad − bc = 0 is no Möbius map; c = 0 sends ∞ to ∞
    ("Compose $f(z)=(2z+4)/(z+2)$ and $g(z)=(z+1)/(z−1)$ by matrix: give $f(g(z))$.", "mobius_compose(m1, m2)",
     ("declare: functions=f,g",)),
    ("For $w=(2z−1)/3$, find the image of $z=∞$.", "mobius_at_infinity(m1)", ()),
    # P off the line AB
    ("Map $P=(1,0)$ by $T(x,y)=(x+y,x−y)$, with $A=(0,0)$, $B=(2,2)$.", "affine_line_image(m2, d2, d3, d1)",
     ("declare: functions=T pairs=tuple",)),
    # two proportional triples have no single meet or join
    ("Intersect lines $l=(1,−2,3)$ and $m=(−2,4,−6)$.", "homogeneous_cross(d1, d2)", ()),
    ("Give line $l$ through $[1:2:3]$ and $[2:4:6]$.", "homogeneous_cross_points(n1, n2, n3, n4, n5, n6)", ()),
    # a zero angle or radius: written in, the product no longer depends on the other factor (N-45)
    ("$s=rt$, $r=16$, $t=0$ rad. Work out $s$.", "arc_length(m2, m3)", ()),
    ("A circular sector has radius $r=0$ and central angle $t=π/3$ rad. Find its area $A$.", "sector_area(m1, m2)", ()),
    ("An object turns $x=π$ rad in $t=0$ s. What is the angular velocity $w$.", "angular_velocity(m1, m2)", ()),
    # b = c: the cross ratio is undefined; a = d: the same
    ("Compute $CR(6,−6;−6,1)$.", "cross_ratio(n1, n2, n3, n4)", ()),
    ("$(x1,x2,x3,x4)=(2,5,−1,2)$. Compute the cross-ratio.", "cross_ratio_list(d1)", ()),
])
def test_an_op_refuses_an_instance_it_does_not_describe(question, op_line, lines):
    assert _refused(question, op_line, *lines) == "no_emitter"


def test_a_described_instance_compiles():
    """The refusal test is not vacuous: the same frames with a described instance compile."""
    lane = op_lane("x.1", "refusal", "wording: 0", "op: poincare_center_distance(m3)")
    assert OC.fill_variants(lane, "Compute $D$ distance from $0$ to $4/5$.")
    lane = op_lane("x.1", "refusal", "op: hyperbolic_area(m2, m1)")
    assert OC.fill_variants(lane, "$K=−5$, $δ=π/2$. Compute area.")


# ---------------------------------------------------------------- the oracle on the parity inputs is independent


def test_the_references_do_not_call_an_emitter():
    """Each reference computes the stdout by its own route: no reference function is an emitter's builder."""
    for name in CURVED:
        op = R.lookup(name)
        builds = {e.build for e in op.python_emitters}
        assert op.reference not in builds, name


def test_parity_catches_a_wrong_curved_emitter(ex):
    """Falsification: a Poincaré distance with the log's argument inverted, log((1 − r)/(1 + r)) = −d, prints the
    negative of the reference on every input and must fail parity."""
    from olympiad_data.tool_records.ops import curved as C

    good = R.lookup("poincare_center_distance")

    def inverted(p):
        lines, r = C._disk_radius(p)
        return R.Prog(lines, f"sympy.log((1 - {r})/(1 + {r}))")

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, c.op_line.replace("poincare_center_distance(", "poincare_center_distance_broken("),
                      c.declare, c.wording)

    R.register(lambda: R.Op("poincare_center_distance_broken", good.params, good.result_type,
                            (R.Emitter("inverted", inverted),), good.comparator, good.why, good.words, parity,
                            good.reference))
    try:
        failures, _, _ = parity_failures(R.lookup("poincare_center_distance_broken"), ex, n=20)
        assert failures and all("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("poincare_center_distance_broken")


def test_parity_catches_a_wrong_cross_ratio(ex):
    """Falsification: the cross ratio with c and d swapped, ((a − d)(b − c))/((a − c)(b − d)), is the reciprocal of
    the reference on every input whose value is not ±1 and must fail parity."""
    from olympiad_data.tool_records.ops import curved as C

    good = R.lookup("cross_ratio")

    def swapped(a, b, c, d):
        return C._cr_text(C._cr_args(a, b, d, c), "Fraction")

    def parity(rng):
        c = R.case(good.parity(rng))
        return R.Case(c.question, c.op_line.replace("cross_ratio(", "cross_ratio_broken("), c.declare, c.wording)

    R.register(lambda: R.Op("cross_ratio_broken", good.params, good.result_type, (R.Emitter("swapped", swapped),),
                            good.comparator, good.why, good.words, parity, good.reference))
    try:
        failures, _, _ = parity_failures(R.lookup("cross_ratio_broken"), ex, n=20)
        assert len(failures) >= 15 and all("reference" in f[2] for f in failures), failures[:2]
    finally:
        R.unregister("cross_ratio_broken")
