"""Python ops of bands 63 and 64 (Spec 03, W-G63): the radian formulas of band 63 and the lanes of band 64
(homogeneous coordinates, the cross ratio, spherical and hyperbolic geometry, the three models of the hyperbolic plane,
the cone and the sphere, affine and Möbius maps) whose Lean statement would be an arithmetic shadow.

STYLE §6.1 puts a lane of bands 31-84 in Lean when its statement states the question's property, and Appendix A.2
(C-14) fails an arithmetic shadow there. Mathlib defines no arc length, sector area, angular velocity, cross ratio,
spherical excess, Poincaré disk, Klein disk, hyperboloid model, cone lateral area or sphere surface area, so a Lean
statement of these lanes is the formula itself: they are Python. The lanes whose property Mathlib states (the unit
disk as `Metric.ball`, inversion, the upper half-plane metric, `MeasureTheory.volume`, norms of `Matrix.toEuclideanLin`)
are Lean, in `lean_curved.py`. Each op computes with exact sympy values: π stays `sympy.pi`, a distance stays
`sympy.log(q)`, a surd stays `sympy.sqrt(n)`.

| op | question (stage) | emitters |
|---|---|---|
| `arc_length(r, t)`, `sector_area(r, t)` | s = rt, A = r²t/2 (63.3, 63.4, 64.7) | the formula the question names |
| `angular_velocity`, `swept_angle`, `sweep_time` | w = x/t, x = wt, t = x/w (63.7) | the formula the question names |
| `cross_ratio(a, b, c, d)`, `cross_ratio_list(points)` | CR(a,b;c,d) (64.3, 64.12) | `fractions.Fraction`; `sympy.Rational` |
| `homogeneous_cross(a, b)` | the meet l × m of two lines (64.2) | `Matrix.cross`; the cofactors written out |
| `homogeneous_cross_points(6 numbers)` | the join P × Q of two points `[a:b:c]` (64.2) | the same two |
| `affine_line_image(T, A, B, P)` | T(P) for P on the line AB, from T(A) and T(B) (64.4) | one |
| `mobius_compose(f, g)` | f(g(z)) by the product of the coefficient matrices (64.6) | one |
| `mobius_at_infinity(w)` | w(∞) = a/c, c ≠ 0 (64.6) | `sympy.limit`; the z coefficients' ratio |
| `spherical_excess_degrees(a, b, c)` | E in radians from angles in degrees (64.7) | `sympy.rad` of each; of the sum |
| `girard_area(R, E)` | area = R²E (64.7) | one |
| `poincare_center_distance(p)` | d(0, p) in the Poincaré disk (64.8, 64.10, 64.13) | `log((1 + r)/(1 - r))`; through the hyperboloid |
| `poincare_segment_distance(a, b)`, `_list(ab)` | d(a, b) on the real diameter (64.8) | the factor ratio; the cross ratio with −1, 1 |
| `hyperbolic_defect(angles)` | δ = π − (α + β + γ) (64.8) | `sum(...)`; the sum written out |
| `hyperbolic_area(delta, K)` | area = δ/|K| (64.8) | `delta/abs(K)`; `-delta/K` |
| `orthogonal_to_unit_circle(c, rho)` | a circle is a geodesic of D: |c|² = ρ² + 1 (64.8) | `==`; `sympy.Eq` |
| `in_unit_disk(p)` | x² + y² < 1 in the Klein disk (64.9) | `P.dot(P) < 1`; `.norm() < 1` |
| `klein_chord(p, q)` | both ends of a Klein chord in the open disk (64.9) | the same two |
| `klein_center_distance(q)` | d(0, q) in the Klein disk (64.9) | one, `log((1 + r)/(1 - r))/2` |
| `lorentz_distance(u, v)` | d(U, V) on the hyperboloid, cosh d = B(U, V) (64.9) | B written out; `2*U[0]*V[0] - U.dot(V)` |
| `on_hyperboloid(x)`, `on_light_cone(x)` | B(X, X) = 1, B(L, L) = 0 (64.9) | the same two forms |
| `poincare_to_hyperboloid`, `hyperboloid_to_poincare`, `poincare_to_klein` | model conversions (64.10) | per coordinate; one vector line |
| `klein_round_trip(p)` | d(0, p) after D → K: the Klein distance of q = 2p/(1 + |p|²) (64.10) | `.norm()` of q; q per coordinate |
| `sphere_area_volume(R)` | (4πR², 4πR³/3) (64.11) | the two formulas; V = S·R/3 |
| `cone_lateral_area(r, h)` | πr√(r² + h²) (64.11) | the slant as a norm; inline `sqrt` |
| `disk_point_lorentz_distance(p, o)` | d(O, X) after the map D → L (64.13) | the two B forms |
| `spherical_triangle_area(R, angles)` | area = R²(α + β + γ − π) (64.13) | `sum(...)`; the sum written out |

Every op checks that its references are an instance of the object it computes on (a point inside the disk, a
point on the hyperboloid, K < 0, two triples that are not proportional, a positive angle) and raises `NotApplicable`
otherwise. The `reference` oracle computes the expected stdout another way (exact `Fraction` arithmetic, a determinant
expansion or a null space for the cross product, the matrix of the Möbius map), never by running an emitter.
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction

import sympy

from olympiad_data.core.text_norm import RENDER_MINUS
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.ops.registry import (
    Case,
    Emitter,
    NotApplicable,
    Op,
    Prog,
    T,
    fresh,
    register,
)

EXPR = T("Expr")
BOOL = T("Bool")
TRIPLE = T("Tuple[Expr, Expr, Expr]")
PAIR = T("Tuple[Expr, Expr]")
EQ = T("Eq")
_M = RENDER_MINUS  # the minus sign the questions write (core.text_norm owns the glyph)


# ---------------------------------------------------------------- reading the arguments


def _node_of(arg):
    n = getattr(arg.atom, "node", None)
    if n is None or not isinstance(n, TR.Node):
        raise NotApplicable(f"a {arg.type} argument has no parse tree")
    return n


def _value_node(arg):
    """The parse node of the value a span states: the right side of `x=…`, the span itself (`4/5`), the second
    argument of `d(0,2/3)` (the first must be the centre 0)."""
    n = _node_of(arg)
    if n.kind == "rel" and n.text == "=":
        return n.args[1]
    if n.kind == "call" and len(n.args) == 2:
        if not R.is_zero(n.args[0]):
            raise NotApplicable(f"{arg.atom.text!r}: the first point is not 0")
        return n.args[1]
    return n


def _scalar(arg) -> tuple:
    """(Python source, sympy value) of a scalar argument: a question number, `4/5`, `r=5/6`, `d(0,2/3)`."""
    if isinstance(arg.atom, TR.Number):
        v = sympy.sympify(arg.atom.value)
        return (arg.source if arg.source is not None else str(v)), v
    n = _value_node(arg)
    if n.kind in ("tuple", "list"):
        raise NotApplicable(f"{arg.atom.text!r} is a tuple, not a number")
    v = R.value(n)
    if not v.is_number:
        raise NotApplicable(f"{arg.atom.text!r} is not a number")
    return R.src(n), v


def _is_vector(arg) -> bool:
    if isinstance(arg.atom, TR.StructureAtom):
        return True
    if arg.atom is None:
        return True  # the result of a nested op (a model conversion): a tuple expression
    if isinstance(arg.atom, TR.Number):
        return False
    return _value_node(arg).kind in ("tuple", "list")


def _vector(arg, k: int) -> tuple:
    """(Python source of the tuple, [sympy values] or None) of a point: a question structure `P=(1/2,0)` (its
    literal, `Fraction` items), a bare tuple span `(20/29,21/29)`, or the tuple a nested op returns (no values)."""
    if arg.atom is None:
        return arg.py, None
    if isinstance(arg.atom, TR.StructureAtom):
        node = arg.atom.node
        if node[0] != "group" or node[1] != "(" or node[2] or len(node[3]) != k:
            raise NotApplicable(f"{arg.atom.text!r} is not a point of {k} coordinates")
        vals = []
        for item in node[3]:
            if item[0] != "atom" or item[1] != "number":
                raise NotApplicable(f"{arg.atom.text!r} holds a coordinate that is not a number")
            vals.append(sympy.Rational(str(Fraction(item[2].replace(_M, "-")))))
        return (arg.source if arg.source is not None else arg.atom.python()), vals
    n = _value_node(arg)
    if n.kind not in ("tuple", "list") or len(n.args) != k:
        raise NotApplicable(f"{arg.atom.text!r} is not a point of {k} coordinates")
    vals = [R.value(x) for x in n.args]
    if any(not v.is_Rational for v in vals):
        raise NotApplicable(f"{arg.atom.text!r} has a coordinate that is not rational")
    return R.src(n), vals


def _name(arg, default: str, taken=()) -> str:
    """The program name of a point: the question's name for the structure (`p`, `X`, `Q`), else `default`."""
    (name,) = fresh(set(taken), getattr(arg, "name", None) or default)
    return name


def _matrix(src: str) -> str:
    return f"sympy.Matrix({src})"


def _log_text(q: Fraction) -> str:
    return str(sympy.log(sympy.Rational(q.numerator, q.denominator)))


def _q(v) -> str:
    """A question-style rational: `4/5`, `−3`."""
    v = Fraction(v)
    s = str(abs(v.numerator)) if v.denominator == 1 else f"{abs(v.numerator)}/{v.denominator}"
    return (_M if v < 0 else "") + s


def _pi(v) -> str:
    """r·π as the questions write it: `π`, `5π/6`, `3π/4`, `2π`."""
    v = Fraction(v)
    num = "π" if abs(v.numerator) == 1 else f"{abs(v.numerator)}π"
    out = num if v.denominator == 1 else f"{num}/{v.denominator}"
    return (_M if v < 0 else "") + out


def _pt(*xs) -> str:
    """A question point `(1/2,−3/4)`. A coordinate list whose comma is followed by three digits (`(240/221,300/221)`)
    reads as a thousands group (`221,300`), in the transcriber as in `lane_spec.question_numbers`; the real
    generators' admitted draws avoid it by the answer check, and a parity draw must not write it."""
    out = "(" + ",".join(_q(x) for x in xs) + ")"
    if re.search(r"\d,\d{3}(?!\d)", out):
        raise _Redraw(out)
    return out


class _Redraw(Exception):
    """A parity draw wrote a point the transcriber reads as a thousands group; the generator draws again."""


def _redrawn(gen):
    """A parity generator that draws again (same rng stream) while a point would read as a thousands group."""
    def parity(rng: random.Random) -> Case:
        for _ in range(100):
            try:
                return gen(rng)
            except _Redraw:
                continue
        raise AssertionError(f"{gen.__name__}: 100 draws in a row wrote a thousands-group point")
    parity.__name__ = gen.__name__
    return parity


def _isqrt_frac(q: Fraction):
    """√q when q is the square of a rational, else None."""
    if q < 0:
        return None
    a, b = sympy.integer_nthroot(q.numerator, 2), sympy.integer_nthroot(q.denominator, 2)
    return Fraction(a[0], b[0]) if a[1] and b[1] else None


# Points of the open unit disk with a rational modulus, as the band-64 generators draw them: r·(a, b)/c for a
# Pythagorean triple (a, b, c) or an axis direction.
_DIRS = ((1, 0, 1), (0, 1, 1), (-1, 0, 1), (0, -1, 1), (3, 4, 5), (4, 3, 5), (-3, 4, 5), (3, -4, 5), (5, 12, 13),
         (-12, 5, 13), (8, 15, 17), (-8, -15, 17))


def _disk_point(rng: random.Random, axis: bool = False) -> tuple:
    r = Fraction(rng.randint(1, 11), rng.choice((2, 3, 4, 5, 6, 7, 9, 12, 13)))
    while not 0 < r < 1:
        r = Fraction(rng.randint(1, 11), rng.choice((5, 7, 9, 12, 13)))
    a, b, c = rng.choice(_DIRS[:4] if axis else _DIRS)
    return r * a / c, r * b / c


def _disk_radius(p) -> tuple:
    """(lines, Python of r) of a disk point: a number r, or a point whose modulus `.norm()` is bound to `r`."""
    if _is_vector(p):
        src, vals = _vector(p, 2)
        if vals is not None and not 0 < sum(v ** 2 for v in vals) < 1:
            raise NotApplicable(f"{p.atom.text!r} is not a nonzero point of the open unit disk")
        return (f"r = {_matrix(src)}.norm()",), "r"
    src, v = _scalar(p)
    if not 0 < v < 1:
        raise NotApplicable(f"r = {v} is not in (0, 1)")
    return (), src


def _disk_r_value(p) -> Fraction:
    if _is_vector(p):
        _, vals = _vector(p, 2)
        r = _isqrt_frac(sum(Fraction(str(v)) ** 2 for v in vals))
        if r is None:
            raise NotApplicable("the modulus is not rational")
        return r
    return Fraction(str(_scalar(p)[1]))


# ---------------------------------------------------------------- d(0, p) in the Poincaré disk (64.8, 64.10, 64.13)


def _center_direct(p) -> Prog:
    lines, r = _disk_radius(p)
    return Prog(lines, f"sympy.log((1 + {r})/(1 - {r}))")


def _center_hyperboloid(p) -> Prog:
    """Map p to the hyperboloid, x0 = (1 + |p|²)/(1 − |p|²), then d(O, X) = arccosh x0 = log(x0 + sqrt(x0² − 1))."""
    if _is_vector(p):
        src, vals = _vector(p, 2)
        if vals is not None and not 0 < sum(v ** 2 for v in vals) < 1:
            raise NotApplicable(f"{p.atom.text!r} is not a nonzero point of the open unit disk")
        name = _name(p, "p", ("x0",))
        s = f"{name}.dot({name})"
        lines = (f"{name} = {_matrix(src)}", f"x0 = (1 + {s})/(1 - {s})")
    else:
        src, v = _scalar(p)
        if not 0 < v < 1:
            raise NotApplicable(f"r = {v} is not in (0, 1)")
        lines = (f"x0 = (1 + {src}**2)/(1 - {src}**2)",)
    return Prog(lines, "sympy.log(x0 + sympy.sqrt(x0**2 - 1))")


def _center_reference(p) -> str:
    """Exact rationals: (1 + r)/(1 − r) as a Fraction, r the rational modulus, then the sympy log of it."""
    r = _disk_r_value(p)
    return _log_text((1 + r) / (1 - r))


def _center_parity(rng: random.Random) -> Case:
    k = rng.randrange(6)
    r = Fraction(rng.randint(1, 11), rng.choice((2, 3, 4, 5, 6, 7, 9, 12, 13)))
    while not 0 < r < 1:
        r = Fraction(rng.randint(1, 11), rng.choice((5, 7, 9, 12, 13)))
    if k == 0:
        return Case(f"Compute $D$ distance from $0$ to ${_q(r)}$.", "poincare_center_distance(m3)", wording="0")
    if k == 1:
        return Case(f"In $D$, find $d(0,{_q(r)})$.", "poincare_center_distance(m2)", wording="0")
    if k == 2:
        return Case(f"Use $D$ formula for $r={_q(r)}$.", "poincare_center_distance(m2)")
    x, y = _disk_point(rng, axis=True)
    if k == 3:
        return Case(f"For $p={_pt(x, y)}$, compute $d$ in $D$ and in $K$ after $D→K$.",
                    "poincare_center_distance(d1)", declare="pairs=tuple")
    if k == 4:
        return Case(f"Use model conversion for $p={_pt(x, y)}$, then compute $d(O,X)$.",
                    "poincare_center_distance(d1)", declare="pairs=tuple")
    return Case(f"Find $d(O,X)$ after $D→L$ for ${_pt(x, y)}$.", "poincare_center_distance(m3)", declare="pairs=tuple")


@register
def poincare_center_distance() -> Op:
    return Op(
        name="poincare_center_distance",
        params=(("p", T("Any")),),
        result_type=EXPR,
        python_emitters=(Emitter("sympy.log((1 + r)/(1 - r))", _center_direct),
                         Emitter("through the hyperboloid: sympy.log(x0 + sympy.sqrt(x0**2 - 1))", _center_hyperboloid)),
        comparator="expr",
        why="the hyperbolic `distance` from the centre 0 to a point p of the Poincaré disk `D`, d = log((1 + r)/(1 - "
            "r)) with r = |p| (`D distance`, `d(0,·)`, `d(O,X)` after mapping p to the hyperboloid, where "
            "x0 = (1 + r²)/(1 − r²) and d = arccosh x0)",
        words=("distance", "D distance", "d(0,·)", "d(O,X)"),
        parity=_redrawn(_center_parity),
        reference=_center_reference,
        module="curved",
    )


# ---------------------------------------------------------------- d(0, p) after the map D → K (64.10)


def _rt_point(p) -> tuple:
    """(Python of the point, its name) of a nonzero point of the open unit disk, written as a vector."""
    src, vals = _vector(p, 2)  # a radius is refused here: it is no point of 2 coordinates
    if vals is not None and not 0 < sum(v ** 2 for v in vals) < 1:
        raise NotApplicable(f"{p.atom.text!r} is not a nonzero point of the open unit disk")
    return src, _name(p, "p", ("q", "s"))


def _rt_vector(p) -> Prog:
    """s = |q| of the Klein point q = 2p/(1 + |p|²), then the Klein distance d = log(sqrt((1 + s)/(1 − s)))."""
    src, P = _rt_point(p)
    return Prog((f"{P} = {_matrix(src)}", f"s = (2*{P}/(1 + {P}.dot({P}))).norm()"),
                "sympy.log(sympy.sqrt((1 + s)/(1 - s)))")


def _rt_coords(p) -> Prog:
    """The same map per coordinate, |q| as the square root of the sum of squares."""
    src, P = _rt_point(p)
    return Prog((f"{P} = {_matrix(src)}", f"q = [2*x/(1 + {P}.dot({P})) for x in {P}]",
                 "s = sympy.sqrt(q[0]**2 + q[1]**2)"),
                "sympy.log(sympy.sqrt((1 + s)/(1 - s)))")


def _rt_parity(rng: random.Random) -> Case:
    x, y = _disk_point(rng, axis=bool(rng.randrange(2)))
    k = rng.randrange(3)
    if k == 0:
        return Case(f"For $p={_pt(x, y)}$, compute $d$ in $D$ and in $K$ after $D→K$.", "klein_round_trip(d1)",
                    declare="pairs=tuple")
    if k == 1:
        return Case(f"Check $D→K$ preserves $d(0,·)$ for $p={_pt(x, y)}$; report $d$.", "klein_round_trip(d1)",
                    declare="pairs=tuple", wording="0")
    return Case(f"Find $d(0p)$ from both the $D$ and the $K$ formula for $p={_pt(x, y)}$.", "klein_round_trip(d1)",
                declare="pairs=tuple", wording="0")


@register
def klein_round_trip() -> Op:
    return Op(
        name="klein_round_trip",
        params=(("p", T("Any")),),
        result_type=EXPR,
        python_emitters=(Emitter("q = 2p/(1 + p.dot(p)), then the Klein distance", _rt_vector),
                         Emitter("q per coordinate, then the Klein distance", _rt_coords)),
        comparator="expr",
        why="the distance d(0, p) checked through the map `D→K`: the Klein point q = 2p/(1 + |p|²) has the Klein "
            "distance d = (1/2) log((1 + |q|)/(1 − |q|)) = log(sqrt((1 + |q|)/(1 − |q|))), which equals the Poincaré "
            "distance log((1 + |p|)/(1 − |p|)) the map `preserves` (`d in D and in K`, `both the D and the K formula`)",
        words=("D→K", "preserves", "d in D and in K"),
        parity=_redrawn(_rt_parity),
        reference=_center_reference,  # the D distance by exact Fractions: the other side of the round trip
        module="curved",
    )


# ---------------------------------------------------------------- d(a, b) on the real diameter of D (64.8)


def _segment_values(a, b) -> tuple:
    """The data line binding the two points (each read twice), and their names."""
    (ap, av), (bp, bv) = _scalar(a), _scalar(b)
    if not (-1 < av < bv < 1):
        raise NotApplicable(f"the points {av}, {bv} are not two points −1 < a < b < 1 in this order")
    A = _name(a, "a")
    B = _name(b, "b", (A,))
    return (f"{A}, {B} = {ap}, {bp}",), A, B


def _segment_ratio(a, b) -> Prog:
    lines, A, B = _segment_values(a, b)
    return Prog(lines, f"sympy.log((1 + {B})*(1 - {A})/((1 - {B})*(1 + {A})))")


def _segment_cross_ratio(a, b) -> Prog:
    """The cross ratio of a, b with the ends −1 and 1 of the diameter."""
    lines, A, B = _segment_values(a, b)
    return Prog(lines, f"sympy.log(({B} + 1)*({A} - 1)/(({B} - 1)*({A} + 1)))")


def _segment_reference(a, b) -> str:
    fa, fb = Fraction(str(_scalar(a)[1])), Fraction(str(_scalar(b)[1]))
    if not -1 < fa < fb < 1:
        raise NotApplicable("not two ordered points of the diameter")
    return _log_text((1 + fb) * (1 - fa) / ((1 - fb) * (1 + fa)))


def _segment_point(rng: random.Random) -> Fraction:
    a = Fraction(rng.randint(1, 10), rng.choice((2, 3, 4, 5, 6, 7, 9, 11)))
    while a >= 1:
        a = Fraction(rng.randint(1, 10), rng.choice((5, 6, 7, 9, 11)))
    return a


def _segment_pair(rng: random.Random) -> tuple:
    """Two points u < v of the real diameter. The real lanes draw u = −v; half the cases do, the other half draw two
    points of the same set with a random sign each, which the op computes the same way."""
    a = _segment_point(rng)
    if rng.randrange(2):
        return -a, a
    while True:
        x, y = (_segment_point(rng) * rng.choice((-1, 1)) for _ in range(2))
        if x != y:
            return min(x, y), max(x, y)


def _segment_parity(rng: random.Random) -> Case:
    u, v = _segment_pair(rng)
    if rng.randrange(2):
        return Case(f"Compute diameter distance between $u={_q(u)}$ and $v={_q(v)}$.",
                    "poincare_segment_distance(m1, m2)")
    return Case(f"In $D$, find distance from ${_q(u)}$ to ${_q(v)}$.", "poincare_segment_distance(m2, m3)")


_SEGMENT_WORDS = ("distance", "diameter distance", "D distance")
_SEGMENT_WHY = ("the hyperbolic `distance` between two points a < b of the real diameter of the Poincaré disk D, "
                "d = log((1 + b)(1 − a)/((1 − b)(1 + a))), the log of their cross ratio with the ends −1 and 1 "
                "(`diameter distance`, `D distance` for points)")


@register
def poincare_segment_distance() -> Op:
    return Op(
        name="poincare_segment_distance",
        params=(("a", T("Any")), ("b", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("the ratio of the factors", _segment_ratio),
                         Emitter("the cross ratio with -1 and 1", _segment_cross_ratio)),
        comparator="expr",
        why=_SEGMENT_WHY,
        words=_SEGMENT_WORDS,
        parity=_redrawn(_segment_parity),
        reference=_segment_reference,
        module="curved",
    )


class _Item:
    """The atom of one item of a list span: its parse node and text."""

    def __init__(self, node) -> None:
        self.node = node
        self.text = TR.python_of(node)


def _list_two(ab) -> tuple:
    n = _node_of(ab)
    if n.kind != "list" or len(n.args) != 2:
        raise NotApplicable(f"{ab.atom.text!r} is not a list of two points")
    return tuple(R.Arg(T("Expr"), R.src(x), _Item(x), None) for x in n.args)


def _segment_list_parity(rng: random.Random) -> Case:
    u, v = _segment_pair(rng)
    return Case(f"Find $D$ distance for points ${_q(u)},{_q(v)}$.", "poincare_segment_distance_list(m2)")


@register
def poincare_segment_distance_list() -> Op:
    return Op(
        name="poincare_segment_distance_list",
        params=(("ab", T("Seq")),),
        result_type=EXPR,
        python_emitters=(Emitter("the ratio of the factors", lambda ab: _segment_ratio(*_list_two(ab))),
                         Emitter("the cross ratio with -1 and 1", lambda ab: _segment_cross_ratio(*_list_two(ab)))),
        comparator="expr",
        why=_SEGMENT_WHY + "; the two points in one list span. A separate op because the registry fixes an op's arity",
        words=_SEGMENT_WORDS,
        parity=_redrawn(_segment_list_parity),
        reference=lambda ab: _segment_reference(*_list_two(ab)),
        module="curved",
    )


# ---------------------------------------------------------------- d(0, q) in the Klein disk (64.9)


def _klein_center(q) -> Prog:
    src, vals = _vector(q, 2)
    if not 0 < sum(v ** 2 for v in vals) < 1:
        raise NotApplicable(f"{q.atom.text!r} is not a nonzero point of the open unit disk")
    return Prog((f"r = {_matrix(src)}.norm()",), "sympy.log((1 + r)/(1 - r))/2")


def _klein_reference(q) -> str:
    _, vals = _vector(q, 2)
    r = _isqrt_frac(sum(Fraction(str(v)) ** 2 for v in vals))
    if r is None or not 0 < r < 1:
        raise NotApplicable("the modulus is not a rational in (0, 1)")
    return str(sympy.log(sympy.Rational(((1 + r) / (1 - r)).numerator, ((1 + r) / (1 - r)).denominator)) / 2)


def _klein_parity(rng: random.Random) -> Case:
    x, y = _disk_point(rng)
    k = rng.randrange(3)
    if k == 0:
        return Case(f"Compute Klein distance from $(0,0)$ to $Q={_pt(x, y)}$.", "klein_center_distance(d1)",
                    declare="pairs=tuple", wording="0")
    if k == 1:
        return Case(f"In $K$, find $d(0,Q)$ for $Q={_pt(x, y)}$.", "klein_center_distance(d1)", declare="pairs=tuple",
                    wording="0")
    return Case(f"Use $d=ln((1+|Q|)/(1−|Q|))/2$ for $Q={_pt(x, y)}$.", "klein_center_distance(d1)",
                declare="pairs=tuple")


@register
def klein_center_distance() -> Op:
    return Op(
        name="klein_center_distance",
        params=(("q", T("Any")),),
        result_type=EXPR,
        python_emitters=(Emitter("r = Q.norm(); sympy.log((1 + r)/(1 - r))/2", _klein_center),),
        comparator="expr",
        why="the hyperbolic `distance` from the centre to a point q of the `Klein` disk, d = log((1 + r)/(1 − r))/2 "
            "with r = |q| (`Klein distance`, `d(0,Q)` in K). One emitter: the Poincaré route prints log(·) without "
            "the /2, another form of the same value",
        words=("distance", "Klein", "Klein distance", "d(0,Q)"),
        parity=_redrawn(_klein_parity),
        reference=_klein_reference,
        module="curved",
    )


# ---------------------------------------------------------------- the hyperboloid model L (64.9, 64.13)

def _lorentz(a: list, b: list):
    return a[0] * b[0] - a[1] * b[1] - a[2] * b[2]


def _on_sheet(vals) -> bool:
    return vals is not None and _lorentz(vals, vals) == 1 and vals[0] > 0


def _lorentz_pair(u, v) -> tuple:
    (us, uv), (vs, vv) = _vector(u, 3), _vector(v, 3)
    for name, vals in (("U", uv), ("V", vv)):
        if vals is not None and not _on_sheet(vals):
            raise NotApplicable(f"{name} = {vals} is not on the upper sheet B(X, X) = 1")
    return us, vs


def _lorentz_explicit(u, v) -> Prog:
    us, vs = _lorentz_pair(u, v)
    U, V = _name(u, "U"), _name(v, "V", (_name(u, "U"),))
    return Prog((f"{U} = {_matrix(us)}", f"{V} = {_matrix(vs)}",
                 f"B = {U}[0]*{V}[0] - {U}[1]*{V}[1] - {U}[2]*{V}[2]"), "sympy.log(B + sympy.sqrt(B**2 - 1))")


def _lorentz_dot(u, v) -> Prog:
    """B(U, V) = 2 u0 v0 − U·V: the Euclidean dot product corrected on the time coordinate."""
    us, vs = _lorentz_pair(u, v)
    U, V = _name(u, "U"), _name(v, "V", (_name(u, "U"),))
    return Prog((f"{U} = {_matrix(us)}", f"{V} = {_matrix(vs)}", f"B = 2*{U}[0]*{V}[0] - {U}.dot({V})"),
                "sympy.log(B + sympy.sqrt(B**2 - 1))")


def _lorentz_reference(u, v) -> str:
    """arccosh B = log(B + √(B² − 1)) with the square root taken exactly on Fractions."""
    _, uv = _vector(u, 3)
    _, vv = _vector(v, 3)
    b = _lorentz([Fraction(str(x)) for x in uv], [Fraction(str(x)) for x in vv])
    s = _isqrt_frac(b * b - 1)
    if s is None:
        raise NotApplicable("B² − 1 is not a rational square")
    return _log_text(b + s)


def _sheet_point(rng: random.Random) -> tuple:
    """A point of the upper sheet: the image of a disk point, x = ((1 + s)/(1 − s), 2p/(1 − s))."""
    x, y = _disk_point(rng)
    s = x * x + y * y
    return (1 + s) / (1 - s), 2 * x / (1 - s), 2 * y / (1 - s)


def _lorentz_parity(rng: random.Random) -> Case:
    v = _sheet_point(rng)
    k = rng.randrange(3)
    if k == 0:
        return Case(f"Compute Lorentz distance for $U=(1,0,0)$, $V={_pt(*v)}$.", "lorentz_distance(d1, d2)")
    if k == 1:
        return Case(f"In $L$, find distance from $U=(1,0,0)$ to $V={_pt(*v)}$.", "lorentz_distance(d1, d2)")
    return Case(f"Use $cosh(d)=B(U,V)$ for $U=(1,0,0)$, $V={_pt(*v)}$.", "lorentz_distance(d1, d2)")


@register
def lorentz_distance() -> Op:
    return Op(
        name="lorentz_distance",
        params=(("u", T("Any")), ("v", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("B written out; sympy.log(B + sympy.sqrt(B**2 - 1))", _lorentz_explicit),
                         Emitter("B = 2*U[0]*V[0] - U.dot(V)", _lorentz_dot)),
        comparator="expr",
        why="the hyperbolic `distance` of two points U, V of the hyperboloid model `L`: cosh d = B(U, V) with the "
            "`Lorentz` form B(U, V) = u0 v0 − u1 v1 − u2 v2, so d = log(B + sqrt(B² − 1)) (`Lorentz distance`, "
            "`cosh(d)=B(U,V)`, distance in L)",
        words=("distance", "Lorentz", "Lorentz distance", "cosh(d)=B(U,V)"),
        parity=_redrawn(_lorentz_parity),
        reference=_lorentz_reference,
        module="curved",
    )


def _sheet_guard(x, target: int) -> tuple:
    """A hyperboloid question means the upper sheet: refuse x0 <= 0, where B(X, X) = 1 is not membership."""
    src, vals = _vector(x, 3)
    if target == 1 and vals is not None and vals[0] <= 0:
        raise NotApplicable(f"x0 = {vals[0]} is not on the upper sheet's side")
    return src, vals


def _form_explicit(target: int):
    def build(x) -> Prog:
        src, _ = _sheet_guard(x, target)
        X = _name(x, "X")
        return Prog((f"{X} = {_matrix(src)}",), f"{X}[0]**2 - {X}[1]**2 - {X}[2]**2 == {target}")
    return build


def _form_dot(target: int):
    def build(x) -> Prog:
        src, _ = _sheet_guard(x, target)
        X = _name(x, "X")
        return Prog((f"{X} = {_matrix(src)}",), f"2*{X}[0]**2 - {X}.dot({X}) == {target}")
    return build


def _form_reference(target: int):
    def ref(x) -> str:
        _, vals = _sheet_guard(x, target)
        f = [Fraction(str(v)) for v in vals]
        return str(f[0] * f[0] - f[1] * f[1] - f[2] * f[2] == target)
    return ref


def _membership_parity(rng: random.Random) -> Case:
    x0, x1, x2 = _sheet_point(rng)
    if rng.randrange(2):
        x1 += Fraction(rng.choice((1, 2)), rng.choice((3, 4, 8, 12)))
    k = rng.randrange(3)
    if k == 0:
        return Case(f"Check $B(X,X)=1$ for $X={_pt(x0, x1, x2)}$.", "on_hyperboloid(d1)")
    if k == 1:
        return Case(f"Check $X∈L$ for $X={_pt(x0, x1, x2)}$.", "on_hyperboloid(d1)")
    return Case(f"Evaluate Lorentz membership for $X={_pt(x0, x1, x2)}$.", "on_hyperboloid(d1)")


@register
def on_hyperboloid() -> Op:
    return Op(
        name="on_hyperboloid",
        params=(("x", T("Any")),),
        result_type=BOOL,
        python_emitters=(Emitter("x0**2 - x1**2 - x2**2 == 1", _form_explicit(1)),
                         Emitter("2*X[0]**2 - X.dot(X) == 1", _form_dot(1))),
        comparator="expr",
        why="whether a point X lies on the hyperboloid model L, the `Lorentz membership` test B(X, X) = 1 with "
            "B(X, X) = x0² − x1² − x2² (`B(X,X)=1`, `X∈L`)",
        words=("Lorentz membership", "B(X,X)=1", "X∈L"),
        parity=_redrawn(_membership_parity),
        reference=_form_reference(1),
        module="curved",
    )


def _cone_point(rng: random.Random) -> tuple:
    """(c, a, b) with a² + b² = c² (on the cone) or a moved off it, c ≤ 41 as in the real lane: a primitive triple
    times k, the legs in either order."""
    a, b, c = rng.choice(((3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (12, 35, 37), (9, 40, 41)))
    k = rng.randint(1, 41 // c)
    a, b, c = k * a, k * b, k * c
    if rng.randrange(2):
        a, b = b, a
    if rng.randrange(2):
        return c, a, b
    return c, a + rng.choice((1, 2, 3)), b


def _null_parity(rng: random.Random) -> Case:
    l0, l1, l2 = _cone_point(rng)
    k = rng.randrange(3)
    if k == 0:
        return Case(f"Check $B(L,L)=0$ for $L=({l0},{l1},{l2})$.", "on_light_cone(d1)")
    if k == 1:
        return Case(f"Evaluate null gate for $L=({l0},{l1},{l2})$.", "on_light_cone(d1)")
    return Case(f"Is $L=({l0},{l1},{l2})$ on the light cone?", "on_light_cone(d1)")


@register
def on_light_cone() -> Op:
    return Op(
        name="on_light_cone",
        params=(("x", T("Any")),),
        result_type=BOOL,
        python_emitters=(Emitter("x0**2 - x1**2 - x2**2 == 0", _form_explicit(0)),
                         Emitter("2*X[0]**2 - X.dot(X) == 0", _form_dot(0))),
        comparator="expr",
        why="whether a vector L is a null vector of the Lorentz form, on the `light cone` B(L, L) = 0 with "
            "B(L, L) = l0² − l1² − l2² (`B(L,L)=0`, `null`)",
        words=("light cone", "B(L,L)=0", "null"),
        parity=_redrawn(_null_parity),
        reference=_form_reference(0),
        module="curved",
    )


# ---------------------------------------------------------------- the open unit disk (64.8 D, 64.9 K)


def _disk_dot(p) -> Prog:
    src, _ = _vector(p, 2)
    P = _name(p, "P")
    return Prog((f"{P} = {_matrix(src)}",), f"{P}.dot({P}) < 1")


def _disk_norm(p) -> Prog:
    src, _ = _vector(p, 2)
    return Prog((), f"{_matrix(src)}.norm() < 1")


def _disk_reference(p) -> str:
    _, vals = _vector(p, 2)
    return str(sum(Fraction(str(v)) ** 2 for v in vals) < 1)


def _disk_parity(rng: random.Random) -> Case:
    x, y = _disk_point(rng)
    if rng.randrange(3) == 0:
        x, y = x * rng.choice((2, 3)), y * 2
    k = rng.randrange(5)
    if k == 0:
        return Case(f"Check $D$ membership for $P={_pt(x, y)}$.", "in_unit_disk(d1)", declare="pairs=tuple")
    if k == 1:
        return Case(f"Evaluate $x²+y²<1$ for $P={_pt(x, y)}$.", "in_unit_disk(d1)", declare="pairs=tuple")
    if k == 2:
        return Case(f"Check $Q∈K$ for $Q={_pt(x, y)}$.", "in_unit_disk(d1)", declare="pairs=tuple")
    if k == 3:
        return Case(f"In $K$, check segment from $(0,0)$ to ${_pt(x, y)}$.", "in_unit_disk(m3)", declare="pairs=tuple",
                    wording="0")
    return Case(f"Check Klein membership for point ${_pt(x, y)}$.", "in_unit_disk(m1)", declare="pairs=tuple")


@register
def in_unit_disk() -> Op:
    return Op(
        name="in_unit_disk",
        params=(("p", T("Any")),),
        result_type=BOOL,
        python_emitters=(Emitter("P.dot(P) < 1", _disk_dot), Emitter("sympy.Matrix(p).norm() < 1", _disk_norm)),
        comparator="expr",
        why="whether a point lies in the open unit disk x² + y² < 1, the point set of the Poincaré disk D and of "
            "the Klein disk K (`D membership`, `Klein membership`, `x²+y²<1`; a chord from the centre to q is a "
            "K `segment` exactly when q is in K)",
        words=("D membership", "Klein membership", "x²+y²<1", "segment"),
        parity=_redrawn(_disk_parity),
        reference=_disk_reference,
        module="curved",
    )


def _orth_parts(c, rho) -> tuple:
    rs, rv = _scalar(rho)
    if rv <= 0:
        raise NotApplicable(f"the radius {rv} is not positive")
    if _is_vector(c):
        src, _ = _vector(c, 2)
        C = _name(c, "C")
        return (f"{C} = {_matrix(src)}",), f"{C}.dot({C})", rs
    cs, _ = _scalar(c)
    return (), f"{cs}**2", rs


def _orth_eq(c, rho) -> Prog:
    lines, sq, rs = _orth_parts(c, rho)
    return Prog(lines, f"{sq} == {rs}**2 + 1")


def _orth_sympy_eq(c, rho) -> Prog:
    lines, sq, rs = _orth_parts(c, rho)
    return Prog(lines, f"sympy.Eq({sq}, {rs}**2 + 1)")


def _orth_reference(c, rho) -> str:
    r = Fraction(str(_scalar(rho)[1]))
    if _is_vector(c):
        sq = sum(Fraction(str(v)) ** 2 for v in _vector(c, 2)[1])
    else:
        sq = Fraction(str(_scalar(c)[1])) ** 2
    return str(sq == r * r + 1)


def _orth_parity(rng: random.Random) -> Case:
    r = Fraction(rng.randint(1, 30), rng.choice((3, 4, 7, 11, 12, 14, 24)))
    c = Fraction(str(sympy.sqrt(sympy.Rational(r.numerator ** 2 + r.denominator ** 2, r.denominator ** 2))))\
        if _isqrt_frac(r * r + 1) else r + 1
    if rng.randrange(3) == 0:
        c += Fraction(1, rng.choice((2, 3, 7)))
    k = rng.randrange(3)
    if k == 0:
        return Case(f"Is circle $c={_q(c)}$, $rho={_q(r)}$ a $D$ geo?", "orthogonal_to_unit_circle(m1, m2)")
    if k == 1:
        return Case(f"Check orthogonal-boundary gate for center ${_q(c)}$, radius ${_q(r)}$.",
                    "orthogonal_to_unit_circle(m1, m2)")
    return Case(f"In $D$, check circle center ${_pt(c, 0)}$ radius ${_q(r)}$.", "orthogonal_to_unit_circle(m2, m3)",
                declare="pairs=tuple")


@register
def orthogonal_to_unit_circle() -> Op:
    return Op(
        name="orthogonal_to_unit_circle",
        params=(("c", T("Any")), ("rho", T("Any"))),
        result_type=BOOL,
        python_emitters=(Emitter("|c|**2 == rho**2 + 1", _orth_eq), Emitter("sympy.Eq(|c|**2, rho**2 + 1)", _orth_sympy_eq)),
        comparator="expr",
        why="whether a circle with centre c and radius ρ is a geodesic of the Poincaré disk D: it meets the unit "
            "circle at right angles, |c|² = ρ² + 1 (`orthogonal`, `geo` of D, the `orthogonal-boundary` check)",
        words=("orthogonal", "geo", "orthogonal-boundary"),
        parity=_redrawn(_orth_parity),
        reference=_orth_reference,
        module="curved",
    )


# ---------------------------------------------------------------- the Klein chord (64.9)


def _chord_points(p, q) -> tuple:
    (ps, pv), (qs, qv) = _vector(p, 2), _vector(q, 2)
    return ps, qs, pv, qv


def _chord_dot(p, q) -> Prog:
    ps, qs, _, _ = _chord_points(p, q)
    P, Q = _name(p, "P"), _name(q, "Q", (_name(p, "P"),))
    return Prog((f"{P} = {_matrix(ps)}", f"{Q} = {_matrix(qs)}"), f"{P}.dot({P}) < 1 and {Q}.dot({Q}) < 1")


def _chord_norm(p, q) -> Prog:
    ps, qs, _, _ = _chord_points(p, q)
    return Prog((), f"{_matrix(ps)}.norm() < 1 and {_matrix(qs)}.norm() < 1")


def _chord_reference(p, q) -> str:
    _, _, pv, qv = _chord_points(p, q)
    return str(all(sum(Fraction(str(v)) ** 2 for v in w) < 1 for w in (pv, qv)))


def _chord_parity(rng: random.Random) -> Case:
    x, y = _disk_point(rng)
    if rng.randrange(3) == 0:
        x, y = x * 2, y * 2  # often outside the disk
    if rng.randrange(2):
        return Case(f"Check Klein chord gate for $P=(0,0)$, $Q={_pt(x, y)}$.", "klein_chord(d1, d2)")
    return Case(f"In $K$, check segment from $(0,0)$ to ${_pt(x, y)}$.", "klein_chord(m2, m3)", declare="pairs=tuple")


@register
def klein_chord() -> Op:
    return Op(
        name="klein_chord",
        params=(("p", T("Any")), ("q", T("Any"))),
        result_type=BOOL,
        python_emitters=(Emitter("P.dot(P) < 1 and Q.dot(Q) < 1", _chord_dot),
                         Emitter("sympy.Matrix(p).norm() < 1 and sympy.Matrix(q).norm() < 1", _chord_norm)),
        comparator="expr",
        why="whether the chord PQ is a geodesic `segment` of the `Klein` disk K: the open unit disk is convex, so "
            "the chord lies in K exactly when both ends do (`Klein chord`, a `segment` in K)",
        words=("Klein", "Klein chord", "segment"),
        parity=_redrawn(_chord_parity),
        reference=_chord_reference,
        module="curved",
    )


# ---------------------------------------------------------------- model conversions (64.10, 64.13)


def _disk_vector(p) -> tuple:
    src, vals = _vector(p, 2)
    if vals is not None and not sum(v ** 2 for v in vals) < 1:
        raise NotApplicable(f"{p.atom.text!r} is not a point of the open unit disk")
    return src, vals


def _d2l_lines(p) -> tuple:
    src, _ = _disk_vector(p)
    P = _name(p, "p", ("s",))
    return (f"{P} = {_matrix(src)}", f"s = {P}.dot({P})"), P


def _d2l_entries(p) -> Prog:
    lines, P = _d2l_lines(p)
    return Prog(lines, f"((1 + s)/(1 - s), 2*{P}[0]/(1 - s), 2*{P}[1]/(1 - s))")


def _d2l_scaled(p) -> Prog:
    """The vector (1 + s, 2p) scaled by 1/(1 − s) as one Matrix, read back as a tuple."""
    lines, P = _d2l_lines(p)
    return Prog(lines, f"tuple(sympy.Matrix([1 + s, 2*{P}[0], 2*{P}[1]])/(1 - s))")


def _q_items(vals) -> list:
    return [Fraction(str(v)) for v in vals]


def _tuple_text(vals) -> str:
    return "(" + ", ".join(str(sympy.Rational(v.numerator, v.denominator)) for v in vals) + ")"


def _d2l_value(p) -> list:
    x, y = _q_items(_disk_vector(p)[1])
    s = x * x + y * y
    return [(1 + s) / (1 - s), 2 * x / (1 - s), 2 * y / (1 - s)]


def _d2l_parity(rng: random.Random) -> Case:
    x, y = _disk_point(rng)
    k = rng.randrange(3)
    if k == 0:
        return Case(f"Compute $D→L$ for $p={_pt(x, y)}$.", "poincare_to_hyperboloid(d1)")
    if k == 1:
        return Case(f"Find $X$ for $p={_pt(x, y)}$.", "poincare_to_hyperboloid(d1)")
    return Case(f"Map $p={_pt(x, y)}$ from $D$ to $L$.", "poincare_to_hyperboloid(d1)")


@register
def poincare_to_hyperboloid() -> Op:
    return Op(
        name="poincare_to_hyperboloid",
        params=(("p", T("Any")),),
        result_type=TRIPLE,
        python_emitters=(Emitter("each coordinate over 1 - s", _d2l_entries),
                         Emitter("tuple(sympy.Matrix([1 + s, 2*p0, 2*p1])/(1 - s))", _d2l_scaled)),
        comparator="tuple",
        why="the point X of the hyperboloid model L of a point p of the Poincaré disk D (`D→L`, `from D to L`): "
            "with s = |p|², X = ((1 + s)/(1 − s), 2p/(1 − s))",
        words=("D→L", "from D to L"),
        parity=_redrawn(_d2l_parity),
        reference=lambda p: _tuple_text(_d2l_value(p)),
        module="curved",
    )


def _l2d_check(x) -> tuple:
    src, vals = _vector(x, 3)
    if vals is not None and not _on_sheet(vals):
        raise NotApplicable(f"{x.atom.text!r} is not on the upper sheet B(X, X) = 1")
    return src, _name(x, "X")


def _l2d_entries(x) -> Prog:
    src, X = _l2d_check(x)
    return Prog((f"{X} = {_matrix(src)}",), f"({X}[1]/(1 + {X}[0]), {X}[2]/(1 + {X}[0]))")


def _l2d_slice(x) -> Prog:
    src, X = _l2d_check(x)
    return Prog((f"{X} = {_matrix(src)}",), f"tuple({X}[1:, 0]/(1 + {X}[0]))")


def _l2d_reference(x) -> str:
    _, vals = _vector(x, 3)
    x0, x1, x2 = _q_items(vals)
    return _tuple_text([x1 / (1 + x0), x2 / (1 + x0)])


def _l2d_parity(rng: random.Random) -> Case:
    x = _sheet_point(rng)
    k = rng.randrange(3)
    if k == 0:
        return Case(f"Compute $L→D$ for $X={_pt(*x)}$.", "hyperboloid_to_poincare(d1)")
    if k == 1:
        return Case(f"Find $p$ for $X={_pt(*x)}$.", "hyperboloid_to_poincare(d1)")
    return Case(f"Map $X={_pt(*x)}$ from $L$ to $D$.", "hyperboloid_to_poincare(d1)")


@register
def hyperboloid_to_poincare() -> Op:
    return Op(
        name="hyperboloid_to_poincare",
        params=(("x", T("Any")),),
        result_type=PAIR,
        python_emitters=(Emitter("each coordinate over 1 + x0", _l2d_entries),
                         Emitter("tuple(X[1:, 0]/(1 + X[0]))", _l2d_slice)),
        comparator="tuple",
        why="the point p of the Poincaré disk D of a point X of the hyperboloid model L (`L→D`, `from L to D`): "
            "the stereographic projection from (−1, 0, 0), p = (x1, x2)/(1 + x0)",
        words=("L→D", "from L to D"),
        parity=_redrawn(_l2d_parity),
        reference=_l2d_reference,
        module="curved",
    )


def _d2k_entries(p) -> Prog:
    lines, P = _d2l_lines(p)
    return Prog(lines, f"(2*{P}[0]/(1 + s), 2*{P}[1]/(1 + s))")


def _d2k_scaled(p) -> Prog:
    src, _ = _disk_vector(p)
    P = _name(p, "p")
    return Prog((f"{P} = {_matrix(src)}",), f"tuple(2*{P}/(1 + {P}.dot({P})))")


def _d2k_reference(p) -> str:
    x, y = _q_items(_disk_vector(p)[1])
    s = x * x + y * y
    return _tuple_text([2 * x / (1 + s), 2 * y / (1 + s)])


def _d2k_parity(rng: random.Random) -> Case:
    x, y = _disk_point(rng)
    k = rng.randrange(3)
    if k == 0:
        return Case(f"Compute $D→K$ for $p={_pt(x, y)}$.", "poincare_to_klein(d1)")
    if k == 1:
        return Case(f"Find $k$ for $p={_pt(x, y)}$.", "poincare_to_klein(d1)")
    return Case(f"Map $p={_pt(x, y)}$ from $D$ to $K$.", "poincare_to_klein(d1)")


@register
def poincare_to_klein() -> Op:
    return Op(
        name="poincare_to_klein",
        params=(("p", T("Any")),),
        result_type=PAIR,
        python_emitters=(Emitter("each coordinate 2p_i/(1 + s)", _d2k_entries),
                         Emitter("tuple(2*p/(1 + p.dot(p)))", _d2k_scaled)),
        comparator="tuple",
        why="the point k of the `Klein` disk K of a point p of the Poincaré disk D (`D→K`, `from D to K`): with "
            "s = |p|², k = 2p/(1 + s)",
        words=("Klein", "D→K", "from D to K"),
        parity=_redrawn(_d2k_parity),
        reference=_d2k_reference,
        module="curved",
    )


def _ld_parts(p, o) -> tuple:
    lines, P = _d2l_lines(p)
    osrc, ovals = _vector(o, 3)
    if ovals is not None and not _on_sheet(ovals):
        raise NotApplicable(f"{o.atom.text!r} is not on the upper sheet")
    O = _name(o, "O", (P, "s", "X", "B"))
    return lines + (f"X = sympy.Matrix([1 + s, 2*{P}[0], 2*{P}[1]])/(1 - s)", f"{O} = {_matrix(osrc)}"), O


def _ld_explicit(p, o) -> Prog:
    lines, O = _ld_parts(p, o)
    return Prog(lines + (f"B = {O}[0]*X[0] - {O}[1]*X[1] - {O}[2]*X[2]",), "sympy.log(B + sympy.sqrt(B**2 - 1))")


def _ld_dot(p, o) -> Prog:
    lines, O = _ld_parts(p, o)
    return Prog(lines + (f"B = 2*{O}[0]*X[0] - {O}.dot(X)",), "sympy.log(B + sympy.sqrt(B**2 - 1))")


def _ld_reference(p, o) -> str:
    x = _d2l_value(p)
    ov = _q_items(_vector(o, 3)[1])
    b = _lorentz(ov, x)
    s = _isqrt_frac(b * b - 1)
    if s is None:
        raise NotApplicable("B² − 1 is not a rational square")
    return _log_text(b + s)


def _ld_parity(rng: random.Random) -> Case:
    x, y = _disk_point(rng, axis=True)
    return Case(f"Map $p={_pt(x, y)}$ to $L$, then find distance from $O=(1,0,0)$.", "disk_point_lorentz_distance(d1, d2)")


@register
def disk_point_lorentz_distance() -> Op:
    return Op(
        name="disk_point_lorentz_distance",
        params=(("p", T("Any")), ("o", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("map to L, B written out", _ld_explicit), Emitter("map to L, B = 2*o0*x0 - O.dot(X)", _ld_dot)),
        comparator="expr",
        why="map a point p of the Poincaré disk to the hyperboloid L (`to L`, X = (1 + s, 2p)/(1 − s)), then its "
            "`distance` from a point O of L: cosh d = B(O, X), d = log(B + sqrt(B² − 1))",
        words=("to L", "distance"),
        parity=_redrawn(_ld_parity),
        reference=_ld_reference,
        module="curved",
    )


# ---------------------------------------------------------------- angle sums: hyperbolic defect, spherical excess


def _angle_list(arg, k: int = 3) -> tuple:
    """(Python of the tuple, [Fraction coefficients of π]) of a list span of k angles in radians."""
    n = _node_of(arg)
    if n.kind != "list" or len(n.args) != k:
        raise NotApplicable(f"{arg.atom.text!r} is not a list of {k} angles")
    coeffs = []
    for x in n.args:
        c = sympy.nsimplify(R.value(x) / sympy.pi)
        if not c.is_Rational or c <= 0:
            raise NotApplicable(f"{TR.python_of(x)} is not a positive rational multiple of π")
        coeffs.append(Fraction(int(c.p), int(c.q)))
    return R.src(n), coeffs


def _pi_text(c: Fraction) -> str:
    return str(sympy.Rational(c.numerator, c.denominator) * sympy.pi)


def _defect_sum(angles) -> Prog:
    src, cs = _angle_list(angles)
    if sum(cs) >= 1:
        raise NotApplicable("the angle sum is not below π: not a hyperbolic triangle")
    return Prog((), f"sympy.pi - sum({src})")


def _defect_written(angles) -> Prog:
    _, cs = _angle_list(angles)
    if sum(cs) >= 1:
        raise NotApplicable("the angle sum is not below π: not a hyperbolic triangle")
    a, b, c = (R.src(x) for x in _node_of(angles).args)
    return Prog((), f"sympy.pi - ({a} + {b} + {c})")


def _defect_parity(rng: random.Random) -> Case:
    while True:
        cs = [Fraction(rng.randint(1, 7), rng.choice((4, 6, 12))) for _ in range(3)]
        if sum(cs) < 1:
            break
    t = ",".join(_pi(c) for c in cs)
    k = rng.randrange(3)
    if k == 0:
        return Case(f"An $H$ triangle has angles ${t}$. Find $δ$.", "hyperbolic_defect(m2)")
    if k == 1:
        return Case(f"Compute $δ=π−sum$ for angles ${t}$.", "hyperbolic_defect(m2)")
    return Case(f"Find angle $δ$ for ${t}$.", "hyperbolic_defect(m2)")


@register
def hyperbolic_defect() -> Op:
    return Op(
        name="hyperbolic_defect",
        params=(("angles", T("Seq")),),
        result_type=EXPR,
        python_emitters=(Emitter("sympy.pi - sum(angles)", _defect_sum), Emitter("sympy.pi - (a + b + c)", _defect_written)),
        comparator="expr",
        why="the `defect` δ = π − (α + β + γ) of a hyperbolic triangle (an `H` triangle) from its three `angles` "
            "(`δ=π−sum`)",
        words=("defect", "angles", "H", "δ=π−sum"),
        parity=_redrawn(_defect_parity),
        reference=lambda angles: _pi_text(1 - sum(_angle_list(angles)[1])),
        module="curved",
    )


def _area_parts(delta, K) -> tuple:
    (ds, dv), (ks, kv) = _scalar(delta), _scalar(K)
    if not kv < 0 or not dv > 0:
        raise NotApplicable(f"K = {kv} is not negative or δ = {dv} is not positive")
    return ds, ks


def _area_abs(delta, K) -> Prog:
    ds, ks = _area_parts(delta, K)
    return Prog((), f"{ds}/abs({ks})")


def _area_neg(delta, K) -> Prog:
    """K < 0, so |K| = −K."""
    ds, ks = _area_parts(delta, K)
    return Prog((), f"-({ds})/({ks})")  # the question's K, sign and all (N-45)


def _area_reference(delta, K) -> str:
    dv, kv = _scalar(delta)[1], _scalar(K)[1]
    c = Fraction(str(sympy.nsimplify(dv / sympy.pi)))
    return _pi_text(c / abs(Fraction(str(kv))))


def _area_parity(rng: random.Random) -> Case:
    d, k = Fraction(rng.randint(1, 11), 12), -rng.randint(1, 6)
    t = _pi(d)
    j = rng.randrange(3)
    if j == 0:
        return Case(f"$K={_q(k)}$, $δ={t}$. Compute area.", "hyperbolic_area(m2, m1)")
    if j == 1:
        return Case(f"For $K={_q(k)}$, find triangle area when $δ={t}$.", "hyperbolic_area(m2, m1)")
    return Case(f"Use $area=δ/|K|$ with $δ={t}$, $K={_q(k)}$.", "hyperbolic_area(m2, m3)")


@register
def hyperbolic_area() -> Op:
    return Op(
        name="hyperbolic_area",
        params=(("delta", T("Any")), ("K", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("delta/abs(K)", _area_abs), Emitter("-delta/K for K < 0", _area_neg)),
        comparator="expr",
        why="the `area` of a hyperbolic triangle on a plane of constant curvature K < 0 from its defect δ: "
            "area = δ/|K| (Gauss-Bonnet; `area=δ/|K|`, `triangle area`)",
        words=("area", "triangle area", "area=δ/|K|"),
        parity=_redrawn(_area_parity),
        reference=_area_reference,
        module="curved",
    )


def _excess_check(a, b, c) -> tuple:
    vals = [Fraction(str(_scalar(x)[1])) for x in (a, b, c)]
    if not 180 < sum(vals) < 540 or any(v <= 0 for v in vals):
        raise NotApplicable(f"the angles {vals} are not those of a spherical triangle")
    return tuple(_scalar(x)[0] for x in (a, b, c))


def _excess_each(a, b, c) -> Prog:
    x, y, z = _excess_check(a, b, c)
    return Prog((), f"sympy.rad({x}) + sympy.rad({y}) + sympy.rad({z}) - sympy.pi")


def _excess_sum(a, b, c) -> Prog:
    x, y, z = _excess_check(a, b, c)
    return Prog((), f"sympy.rad({x} + {y} + {z}) - sympy.pi")


def _excess_reference(a, b, c) -> str:
    vals = [Fraction(str(_scalar(x)[1])) for x in (a, b, c)]
    return _pi_text(sum(vals) / 180 - 1)


def _excess_parity(rng: random.Random) -> Case:
    while True:
        a, b, c = (15 * rng.randint(2, 11) for _ in range(3))
        if 180 < a + b + c < 540:
            break
    j = rng.randrange(3)
    if j == 0:
        return Case(f"Convert ${a}°,{b}°,{c}°$ and compute $E$.", "spherical_excess_degrees(n1, n2, n3)")
    if j == 1:
        return Case(f"On $S$, angles are ${a}°,{b}°,{c}°$. Find $E$ in rad.", "spherical_excess_degrees(n1, n2, n3)")
    return Case(f"Find $E$ for angles ${a}°,{b}°,{c}°$ on $R=1$.", "spherical_excess_degrees(n1, n2, n3)", wording="1")


@register
def spherical_excess_degrees() -> Op:
    return Op(
        name="spherical_excess_degrees",
        params=(("a", T("Any")), ("b", T("Any")), ("c", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("sympy.rad of each angle, minus pi", _excess_each),
                         Emitter("sympy.rad of the angle sum, minus pi", _excess_sum)),
        comparator="expr",
        why="the spherical `excess` E = α + β + γ − π of a spherical triangle, in radians (`in rad`, `convert`), "
            "from its angles in degrees",
        words=("excess", "in rad", "convert"),
        parity=_redrawn(_excess_parity),
        reference=_excess_reference,
        module="curved",
    )


def _girard_parts(Rr, E) -> tuple:
    (rs, rv), (es, ev) = _scalar(Rr), _scalar(E)
    if not rv > 0 or not ev > 0:
        raise NotApplicable("R or E is not positive")
    return rs, es


def _girard(Rr, E) -> Prog:
    rs, es = _girard_parts(Rr, E)
    return Prog((), f"{rs}**2*{es}")


def _girard_reference(Rr, E) -> str:
    rv, ev = _scalar(Rr)[1], _scalar(E)[1]
    return _pi_text(Fraction(str(rv)) ** 2 * Fraction(str(sympy.nsimplify(ev / sympy.pi))))


def _girard_parity(rng: random.Random) -> Case:
    r, e = rng.randint(1, 9), _pi(Fraction(rng.randint(1, 5), rng.choice((2, 4, 6))))
    j = rng.randrange(3)
    if j == 0:
        return Case(f"$R={r}$, $E={e}$. Compute triangle area.", "girard_area(m1, m2)")
    if j == 1:
        return Case(f"On $S$ radius ${r}$, find area for $E={e}$.", "girard_area(m2, m3)")
    return Case(f"Use $area=R²E$ with $R={r}$, $E={e}$.", "girard_area(m2, m3)")


@register
def girard_area() -> Op:
    return Op(
        name="girard_area",
        params=(("R", T("Any")), ("E", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("R**2*E", _girard),),
        comparator="expr",
        why="the `area` of a spherical triangle on a sphere of radius R from its excess E, area = R²E (Girard; "
            "`area=R²E`, `triangle area`). One emitter: the product has no second honest shape",
        words=("area", "triangle area", "area=R²E"),
        parity=_redrawn(_girard_parity),
        reference=_girard_reference,
        module="curved",
    )


def _sph_area_check(Rr, angles) -> tuple:
    rs, rv = _scalar(Rr)
    src, cs = _angle_list(angles)
    if not 1 < sum(cs) < 3 or rv <= 0:
        raise NotApplicable("not a spherical triangle")
    return rs, src


def _sph_area_sum(Rr, angles) -> Prog:
    rs, src = _sph_area_check(Rr, angles)
    return Prog((), f"{rs}**2*(sum({src}) - sympy.pi)")


def _sph_area_written(Rr, angles) -> Prog:
    rs, _ = _sph_area_check(Rr, angles)
    a, b, c = (R.src(x) for x in _node_of(angles).args)
    return Prog((), f"{rs}**2*({a} + {b} + {c} - sympy.pi)")


def _sph_area_reference(Rr, angles) -> str:
    rv = Fraction(str(_scalar(Rr)[1]))
    return _pi_text(rv * rv * (sum(_angle_list(angles)[1]) - 1))


def _sph_area_parity(rng: random.Random) -> Case:
    while True:
        cs = [Fraction(rng.randint(1, 5), rng.choice((2, 3, 4, 6))) for _ in range(3)]
        if 1 < sum(cs) < 3 and all(c < 1 for c in cs):
            break
    r, t = rng.randint(1, 4), ",".join(_pi(c) for c in cs)
    j = rng.randrange(3)
    if j == 0:
        return Case(f"Compute $S$ area for $R={r}$ and angles ${t}$.", "spherical_triangle_area(m2, m3)")
    if j == 1:
        return Case(f"Find $R²E$ for angles ${t}$, $R={r}$.", "spherical_triangle_area(m3, m2)")
    return Case(f"On $S$ radius ${r}$, angles ${t}$ form a triangle. Find area.", "spherical_triangle_area(m2, m3)")


@register
def spherical_triangle_area() -> Op:
    return Op(
        name="spherical_triangle_area",
        params=(("R", T("Any")), ("angles", T("Seq"))),
        result_type=EXPR,
        python_emitters=(Emitter("R**2*(sum(angles) - pi)", _sph_area_sum), Emitter("R**2*(a + b + c - pi)", _sph_area_written)),
        comparator="expr",
        why="the `area` of a spherical triangle on a sphere of radius R from its three `angles`: the excess "
            "E = α + β + γ − π, then area = R²E (Girard; `R²E`)",
        words=("area", "angles", "R²E"),
        parity=_redrawn(_sph_area_parity),
        reference=_sph_area_reference,
        module="curved",
    )


# ---------------------------------------------------------------- the sphere and the cone (64.11, 64.13)


def _positive(arg, what: str) -> str:
    s, v = _scalar(arg)
    if not v > 0:
        raise NotApplicable(f"{what} = {v} is not positive")
    return s


def _sav_formulas(Rr) -> Prog:
    r = _positive(Rr, "R")
    return Prog((), f"(4*sympy.pi*({r})**2, 4*sympy.pi*({r})**3/3)")


def _sav_from_area(Rr) -> Prog:
    """V = S·R/3: the volume as the cone over the surface from the centre."""
    r = _positive(Rr, "R")
    return Prog((f"S = 4*sympy.pi*({r})**2",), f"(S, S*({r})/3)")


def _sav_reference(Rr) -> str:
    rv = Fraction(str(_scalar(Rr)[1]))
    return f"({_pi_text(4 * rv * rv)}, {_pi_text(4 * rv ** 3 / 3)})"


def _sav_parity(rng: random.Random) -> Case:
    r = rng.randint(1, 12)  # the real lane draws R = 0..12 (R = 0 is `degenerate:`)
    j = rng.randrange(3)
    if j == 0:
        return Case(f"$R={r}$. Compute $S$ and $V$.", "sphere_area_volume(m1)")
    if j == 1:
        return Case(f"Find $S,V$ for $R={r}$.", "sphere_area_volume(m2)")
    return Case(f"Use $S,V$ formula for $R={r}$.", "sphere_area_volume(m2)")


@register
def sphere_area_volume() -> Op:
    return Op(
        name="sphere_area_volume",
        params=(("R", T("Any")),),
        result_type=PAIR,
        python_emitters=(Emitter("(4*pi*R**2, 4*pi*R**3/3)", _sav_formulas), Emitter("S = 4*pi*R**2; (S, S*R/3)", _sav_from_area)),
        comparator="record",
        why="the surface `area` S = 4πR² and the `volume` V = 4πR³/3 of a sphere of radius R (`S and V`, `S,V`)",
        words=("area", "volume", "S and V", "S,V"),
        parity=_redrawn(_sav_parity),
        reference=_sav_reference,
        module="curved",
    )


def _cone_parts(r, h) -> tuple:
    (rs, rv), (hs, hv) = _scalar(r), _scalar(h)
    if not rv > 0 or not hv > 0:
        raise NotApplicable("r or h is not positive")
    return rs, hs


def _cone_slant(r, h) -> Prog:
    """The slant height as the length of the vector (r, h)."""
    rs, hs = _cone_parts(r, h)
    return Prog((), f"sympy.pi*{rs}*sympy.Matrix([{rs}, {hs}]).norm()")


def _cone_inline(r, h) -> Prog:
    rs, hs = _cone_parts(r, h)
    return Prog((), f"sympy.pi*{rs}*sympy.sqrt({rs}**2 + {hs}**2)")


def _cone_reference(r, h) -> str:
    rv, hv = (Fraction(str(_scalar(x)[1])) for x in (r, h))
    s = _isqrt_frac(rv * rv + hv * hv)
    return _pi_text(rv * s) if s is not None else str(sympy.pi * sympy.Rational(str(rv)) * sympy.sqrt(sympy.Rational(str(rv * rv + hv * hv))))


def _cone_parity(rng: random.Random) -> Case:
    """The real lane draws a Pythagorean (r, h) (r ≤ 20, h ≤ 24, an integer slant); half the cases do, the other
    half draw r and h in the same ranges, whose slant is a surd the emitters keep exact."""
    if rng.randrange(2):
        a, b = rng.choice(((3, 4), (5, 12), (8, 15), (20, 21), (7, 24)))
        k = rng.randint(1, max(1, min(20 // min(a, b), 24 // max(a, b))))
        a, b = k * a, k * b
        if rng.randrange(2) and max(a, b) <= 20:
            a, b = b, a
    else:
        a, b = rng.randint(1, 20), rng.randint(1, 24)
    j = rng.randrange(3)
    if j == 0:
        return Case(f"Find lateral area with $r={a}$ and $h={b}$.", "cone_lateral_area(m1, m2)")
    if j == 1:
        return Case(f"Use slant height for $r={a}$, $h={b}$.", "cone_lateral_area(m1, m2)")
    return Case(f"$r={a}$, $h={b}$. Compute lateral area.", "cone_lateral_area(m1, m2)")


@register
def cone_lateral_area() -> Op:
    return Op(
        name="cone_lateral_area",
        params=(("r", T("Any")), ("h", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("slant height as sympy.Matrix([r, h]).norm()", _cone_slant), Emitter("pi*r*sqrt(r**2 + h**2)", _cone_inline)),
        comparator="expr",
        why="the `lateral area` πrl of a right circular cone of base radius r and height h, with the `slant height` "
            "l = sqrt(r² + h²)",
        words=("lateral area", "slant height"),
        parity=_redrawn(_cone_parity),
        reference=_cone_reference,
        module="curved",
    )


# ---------------------------------------------------------------- Möbius maps (64.6)


def _rhs(arg):
    n = _node_of(arg)
    return n.args[1] if n.kind == "rel" and n.text == "=" else n


def _mobius_check(e, z) -> tuple:
    num, den = sympy.fraction(sympy.together(e))
    if sympy.degree(num, z) > 1 or sympy.degree(den, z) > 1 or sympy.degree(den, z) < 0:
        raise NotApplicable(f"{e} is not (az + b)/(cz + d)")
    a, b, c, d = num.coeff(z, 1), num.coeff(z, 0), den.coeff(z, 1), den.coeff(z, 0)
    if a * d - b * c == 0:
        raise NotApplicable(f"{e}: ad − bc = 0, not a Möbius map")
    return a, b, c, d


def _letter_of(*nodes) -> str:
    letters = set()
    for n in nodes:
        letters |= {s.name for s in R.value(n).free_symbols}
    if len(letters) != 1:
        raise NotApplicable(f"the maps are not in one letter: {sorted(letters)}")
    return letters.pop()


def _compose_matrix(f, g) -> Prog:
    fn, gn = _rhs(f), _rhs(g)
    z = _letter_of(fn, gn)
    zs = sympy.Symbol(z)
    for n in (fn, gn):
        _mobius_check(R.value(n), zs)
    (M,) = fresh({z}, "M")
    return Prog((f"{z} = sympy.symbols('{z}')",
                 f"a, b = sympy.fraction(sympy.together({R.src(fn)}))",
                 f"c, d = sympy.fraction(sympy.together({R.src(gn)}))",
                 (f"{M} = sympy.Matrix([[a.coeff({z}, 1), a.coeff({z}, 0)], [b.coeff({z}, 1), b.coeff({z}, 0)]])"
                  f"*sympy.Matrix([[c.coeff({z}, 1), c.coeff({z}, 0)], [d.coeff({z}, 1), d.coeff({z}, 0)]])")),
                f"({M}[0, 0]*{z} + {M}[0, 1])/({M}[1, 0]*{z} + {M}[1, 1])")


def _compose_reference(f, g) -> str:
    """The composition by substitution, then the quotient of the matrix product's entries (the DSL's form): the
    entries are read off the substituted map's numerator and denominator after scaling them by the product of
    the two denominators' leading data, which is the matrix product up to one common factor."""
    fn, gn = _rhs(f), _rhs(g)
    z = sympy.Symbol(_letter_of(fn, gn))
    fa = _mobius_check(R.value(fn), z)
    ga = _mobius_check(R.value(gn), z)
    p, q, r, s = fa
    t, u, v, w = ga
    m = (p * t + q * v, p * u + q * w, r * t + s * v, r * u + s * w)
    check = sympy.simplify(R.value(fn).subs(z, R.value(gn)) - (m[0] * z + m[1]) / (m[2] * z + m[3]))
    if check != 0:
        raise AssertionError("the matrix product is not the composition")
    return str((m[0] * z + m[1]) / (m[2] * z + m[3]))


def _mob_text(a, b, c, d, z="z") -> str:
    def lin(p, q):
        if p == 0:
            return _q(q)
        head = ("" if p == 1 else _M if p == -1 else _q(p)) + z
        return head if q == 0 else f"{head}{'+' if q > 0 else _M}{abs(q)}"
    num, den = lin(a, b), lin(c, d)
    if c == 0 and d == 1:
        return num
    return f"({num})/({den})"


def _mob_draw(rng: random.Random) -> tuple:
    while True:
        a, b, c, d = (rng.randint(-3, 3) for _ in range(4))
        if a * d - b * c != 0 and (a, c) != (0, 0):
            return a, b, c, d


def _compose_parity(rng: random.Random) -> Case:
    f, g = _mob_draw(rng), _mob_draw(rng)
    if rng.randrange(2):
        return Case(f"Compose $f(z)={_mob_text(*f)}$ and $g(z)={_mob_text(*g)}$ by matrix: give $f(g(z))$.",
                    "mobius_compose(m1, m2)", declare="functions=f,g")
    return Case(f"Compute $f(g(z))$ for $f(z)={_mob_text(*f)}$, $g(z)={_mob_text(*g)}$.", "mobius_compose(m2, m3)",
                declare="functions=f,g")


@register
def mobius_compose() -> Op:
    return Op(
        name="mobius_compose",
        params=(("f", T("Eq")), ("g", T("Eq"))),
        result_type=EXPR,
        python_emitters=(Emitter("coefficient matrices from sympy.fraction, their product", _compose_matrix),),
        comparator="expr",
        why="`compose` two Möbius maps `by matrix`: `f(g(z))` is the map of the `matrix product` of their coefficient "
            "matrices [[a, b], [c, d]] (read from each map's numerator and denominator), printed as (m00 z + m01)/(m10 z + "
            "m11). One emitter: substituting g into f and cancelling prints the reduced quotient, another form of "
            "the value than the product's (L95)",
        words=("compose", "by matrix", "f(g(z))", "matrix product"),
        parity=_redrawn(_compose_parity),
        reference=_compose_reference,
        module="curved",
    )


def _inf_parts(w) -> tuple:
    n = _rhs(w)
    z = _letter_of(n)
    _, _, c, _ = _mobius_check(R.value(n), sympy.Symbol(z))
    if c == 0:
        raise NotApplicable("c = 0: the map sends ∞ to ∞, which a real limit prints as ±oo")
    return z, R.src(n)


def _inf_limit(w) -> Prog:
    z, src = _inf_parts(w)
    return Prog((f"{z} = sympy.symbols('{z}')",), f"sympy.limit({src}, {z}, sympy.oo)")


def _inf_coeffs(w) -> Prog:
    z, src = _inf_parts(w)
    return Prog((f"{z} = sympy.symbols('{z}')", f"w = sympy.together({src})"),
                f"sympy.numer(w).coeff({z})/sympy.denom(w).coeff({z})")


def _inf_reference(w) -> str:
    n = _rhs(w)
    z = sympy.Symbol(_letter_of(n))
    a, _, c, _ = _mobius_check(R.value(n), z)
    return str(sympy.Rational(a) / c)


def _inf_parity(rng: random.Random) -> Case:
    a, b, c, d = _mob_draw(rng)
    while c == 0:
        a, b, c, d = _mob_draw(rng)
    t = _mob_text(a, b, c, d)
    if rng.randrange(2):
        return Case(f"Evaluate $w(∞)$ for ${t}$.", "mobius_at_infinity(m2)")
    return Case(f"For $w={t}$, find the image of $z=∞$.", "mobius_at_infinity(m1)")


@register
def mobius_at_infinity() -> Op:
    return Op(
        name="mobius_at_infinity",
        params=(("w", T("Any")),),
        result_type=EXPR,
        python_emitters=(Emitter("sympy.limit(w, z, sympy.oo)", _inf_limit), Emitter("the z coefficients' ratio a/c", _inf_coeffs)),
        comparator="expr",
        why="the `image` of z = ∞ under a Möbius map w = (az + b)/(cz + d) with c ≠ 0 (`w(∞)`): the limit at "
            "infinity, a/c",
        words=("image", "w(∞)"),
        parity=_redrawn(_inf_parity),
        reference=_inf_reference,
        module="curved",
    )


# ---------------------------------------------------------------- an affine map keeps ratios on a line (64.4)


def _affine_parts(T, A, B, P) -> tuple:
    tn = _rhs(T)
    if tn.kind != "tuple" or len(tn.args) != 2:
        raise NotApplicable(f"{T.atom.text!r} does not define T(x, y) as a pair")
    pts = []
    for arg in (A, B, P):
        src, vals = _vector(arg, 2)
        if vals is None:
            raise NotApplicable("a point is not a question structure")
        pts.append((src, vals))
    (asrc, av), (bsrc, bv), (psrc, pv) = pts
    d = [b - a for a, b in zip(av, bv)]
    e = [p - a for a, p in zip(av, pv)]
    if d == [0, 0] or d[0] * e[1] - d[1] * e[0] != 0:
        raise NotApplicable("P is not on the line AB, or A = B")
    letters = sorted({s.name for c in R.value(tn) for s in sympy.sympify(c).free_symbols})
    if len(letters) > 2:
        raise NotApplicable(f"T reads more than two letters: {letters}")
    return tn, asrc, bsrc, psrc, (0 if d[0] != 0 else 1)


def _affine_ratio(T, A, B, P) -> Prog:
    """T(P) = T(A) + t (T(B) − T(A)) with P = A + t (B − A): the ratio t is read on a coordinate where B − A is not
    0. The map is evaluated at A and B only; that it keeps the ratio is the fact the stage teaches."""
    tn, asrc, bsrc, psrc, i = _affine_parts(T, A, B, P)
    x, y = (a.text for a in _node_of(T).args[0].args) if _node_of(T).kind == "rel" else ("x", "y")
    An, Bn, Pn = _name(A, "A"), _name(B, "B"), _name(P, "P")
    (F, FA) = fresh({x, y, An, Bn, Pn}, "F", "FA")
    return Prog((f"{x}, {y} = sympy.symbols('{x} {y}')",
                 f"{F} = sympy.Matrix({R.src(tn)})",
                 f"{An}, {Bn} = {_matrix(asrc)}, {_matrix(bsrc)}",
                 f"{FA} = {F}.subs({{{x}: {An}[0], {y}: {An}[1]}})"),
                f"tuple({FA} + ({_matrix(psrc)} - {An})[{i}]/({Bn} - {An})[{i}]*({F}.subs({{{x}: {Bn}[0], {y}: {Bn}[1]}}) - {FA}))")


def _affine_reference(T, A, B, P) -> str:
    """T(P) by substitution at P itself (another route than the ratio)."""
    tn, _, _, _, _ = _affine_parts(T, A, B, P)
    lhs = _node_of(T).args[0]
    xs = [sympy.Symbol(a.text) for a in lhs.args]
    pv = _vector(P, 2)[1]
    vals = [sympy.sympify(c).subs(dict(zip(xs, pv))) for c in R.value(tn)]
    return "(" + ", ".join(str(v) for v in vals) + ")"


def _affine_parity(rng: random.Random) -> Case:
    a = (rng.randint(-3, 3), rng.randint(-3, 3))
    d = (rng.randint(-2, 3), rng.randint(-2, 3))
    while d == (0, 0):
        d = (rng.randint(1, 3), rng.randint(-2, 3))
    k = rng.randint(2, 4)
    b = (a[0] + k * d[0], a[1] + k * d[1])
    j = rng.randint(1, k - 1)
    p = (a[0] + j * d[0], a[1] + j * d[1])

    def lin(c1, c2):
        def term(c, v, first):
            if c == 0:
                return ""
            s = ("" if c > 0 else _M) if first else ("+" if c > 0 else _M)
            return s + ("" if abs(c) == 1 else str(abs(c))) + v
        out = term(c1, "x", True) + term(c2, "y", c1 == 0)
        return out or "0"
    m = [rng.randint(-3, 3) for _ in range(4)]
    # `T(x,y)=(x,y)` would be a structure of names (`(x,y)` after `=`), which no real draw writes
    while m[0] * m[3] - m[1] * m[2] == 0 or (lin(m[0], m[1]) in "xy" and lin(m[2], m[3]) in "xy"):
        m = [rng.randint(-3, 3) for _ in range(4)]
    tdef = f"T(x,y)=({lin(m[0], m[1])},{lin(m[2], m[3])})"
    pt = lambda v: f"({_q(v[0])},{_q(v[1])})"
    w = rng.randrange(3)
    if w == 0:
        return Case(f"Compute $T(P)$ for $A={pt(a)}$, $B={pt(b)}$, $P={pt(p)}$ under ${tdef}$.",
                    "affine_line_image(m5, d1, d2, d3)", declare="functions=T pairs=tuple")
    if w == 1:
        return Case(f"Map $P={pt(p)}$ by ${tdef}$, with $A={pt(a)}$, $B={pt(b)}$.",
                    "affine_line_image(m2, d2, d3, d1)", declare="functions=T pairs=tuple")
    return Case(f"Under ${tdef}$, find the image of $P={pt(p)}$ on $A={pt(a)}$, $B={pt(b)}$.",
                "affine_line_image(m1, d2, d3, d1)", declare="functions=T pairs=tuple")


@register
def affine_line_image() -> Op:
    return Op(
        name="affine_line_image",
        params=(("T", T("Eq")), ("A", T("Any")), ("B", T("Any")), ("P", T("Any"))),
        result_type=PAIR,
        python_emitters=(Emitter("T(A) + t*(T(B) - T(A)) with P = A + t*(B - A)", _affine_ratio),),
        comparator="tuple",
        why="the `image` T(P) of a point P on the line AB under an affine map T(x, y) (`map P by T`, `T(P)`): T "
            "keeps the ratio t of P = A + t(B − A), so T(P) = T(A) + t(T(B) − T(A)). One emitter: evaluating T "
            "at P alone drops A and B, which the question states (L97)",
        words=("image", "map P by T", "T(P)"),
        parity=_redrawn(_affine_parity),
        reference=_affine_reference,
        module="curved",
    )


# ---------------------------------------------------------------- homogeneous coordinates (64.2): join and meet


def _triple(arg) -> tuple:
    """(Python of the triple, [ints]) of a homogeneous triple: a question structure `l=(−4,2,−1)` or a bare
    tuple span `(−5,−4,−4)`."""
    if isinstance(arg.atom, TR.StructureAtom):
        src, vals = _vector(arg, 3)
    else:
        n = _node_of(arg)
        if n.kind not in ("tuple", "list") or len(n.args) != 3:
            raise NotApplicable(f"{arg.atom.text!r} is not a triple")
        src, vals = R.src(n), [R.value(x) for x in n.args]
    if any(not sympy.sympify(v).is_Integer for v in vals):
        raise NotApplicable("a coordinate is not an integer")
    return src, [int(v) for v in vals]


def _cross3(u, v) -> list:
    return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]


_CANON = "tuple({c}*sympy.sign(next(x for x in {c} if x != 0))/math.gcd(*{c}))"


def _join_check(u, v) -> None:
    if all(x == 0 for x in _cross3(u, v)):
        raise NotApplicable("the two triples are proportional: they have no single join or meet")


def _join_matrix(a, b) -> Prog:
    (us, uv), (vs, vv) = _triple(a), _triple(b)
    _join_check(uv, vv)
    return Prog((f"c = {_matrix(us)}.cross({_matrix(vs)})",), _CANON.format(c="c"))


def _join_cofactors(a, b) -> Prog:
    """The cross product's cofactors written out, then the same canonical representative."""
    (us, uv), (vs, vv) = _triple(a), _triple(b)
    _join_check(uv, vv)
    return Prog((f"u, v = {us}, {vs}",
                 "c = sympy.Matrix([u[1]*v[2] - u[2]*v[1], u[2]*v[0] - u[0]*v[2], u[0]*v[1] - u[1]*v[0]])"),
                _CANON.format(c="c"))


def _canon_text(c: list) -> str:
    g = 0
    for x in c:
        g = math.gcd(g, abs(x))
    lead = next(x for x in c if x != 0)
    s = 1 if lead > 0 else -1
    return "(" + ", ".join(str(s * x // g) for x in c) + ")"


def _join_reference(a, b) -> str:
    """The cross product by the 3×3 determinant expansion along a row of unit vectors (sympy `det` of a symbolic
    matrix), then the primitive vector with a positive first nonzero entry."""
    (_, uv), (_, vv) = _triple(a), _triple(b)
    e = sympy.symbols("e0:3")
    d = sympy.expand(sympy.Matrix([e, uv, vv]).det())
    c = [int(d.coeff(x)) for x in e]
    if all(x == 0 for x in c):
        raise NotApplicable("proportional")
    return _canon_text(c)


def _triple_text(rng: random.Random) -> list:
    return [rng.randint(-6, 6) for _ in range(3)]


def _join_parity(rng: random.Random) -> Case:
    u, v = _triple_text(rng), _triple_text(rng)
    while all(x == 0 for x in _cross3(u, v)):  # proportional, or u = (0, 0, 0): draw both again
        u, v = _triple_text(rng), _triple_text(rng)
    t = lambda w: "(" + ",".join(_q(x) for x in w) + ")"
    if rng.randrange(2):
        return Case(f"Intersect lines $l={t(u)}$ and $m={t(v)}$.", "homogeneous_cross(d1, d2)")
    return Case(f"Compute intersection of ${t(u)}$ and ${t(v)}$.", "homogeneous_cross(m1, m2)")


_JOIN_WHY = ("the `intersection` of two lines (the point l × m) or the `line through` two points (P × Q) of the "
             "projective plane in homogeneous coordinates: the cross product of the two triples, printed as the "
             "class's canonical triple, divided by the gcd of its entries and signed so its first nonzero entry is "
             "positive (the band's representative of a homogeneous class)")


@register
def homogeneous_cross() -> Op:
    return Op(
        name="homogeneous_cross",
        params=(("a", T("Any")), ("b", T("Any"))),
        result_type=TRIPLE,
        python_emitters=(Emitter("sympy.Matrix(a).cross(sympy.Matrix(b))", _join_matrix),
                         Emitter("the cofactors written out", _join_cofactors)),
        comparator="tuple",
        why=_JOIN_WHY,
        words=("intersection", "line through"),
        parity=_redrawn(_join_parity),
        reference=_join_reference,
        module="curved",
    )


def _six_vals(*ns) -> tuple:
    vals = [_scalar(x)[1] for x in ns]
    if any(not v.is_Integer for v in vals):
        raise NotApplicable("a coordinate is not an integer")
    srcs = [_scalar(x)[0] for x in ns]
    return f"({srcs[0]}, {srcs[1]}, {srcs[2]})", [int(v) for v in vals[:3]], f"({srcs[3]}, {srcs[4]}, {srcs[5]})", \
        [int(v) for v in vals[3:]]


def _points_matrix(a1, a2, a3, b1, b2, b3) -> Prog:
    us, uv, vs, vv = _six_vals(a1, a2, a3, b1, b2, b3)
    _join_check(uv, vv)
    return Prog((f"c = {_matrix(us)}.cross({_matrix(vs)})",), _CANON.format(c="c"))


def _points_cofactors(a1, a2, a3, b1, b2, b3) -> Prog:
    us, uv, vs, vv = _six_vals(a1, a2, a3, b1, b2, b3)
    _join_check(uv, vv)
    return Prog((f"u, v = {us}, {vs}",
                 "c = sympy.Matrix([u[1]*v[2] - u[2]*v[1], u[2]*v[0] - u[0]*v[2], u[0]*v[1] - u[1]*v[0]])"),
                _CANON.format(c="c"))


def _points_reference(a1, a2, a3, b1, b2, b3) -> str:
    _, uv, _, vv = _six_vals(a1, a2, a3, b1, b2, b3)
    c = _cross3(uv, vv)
    if all(x == 0 for x in c):
        raise NotApplicable("proportional")
    # another route: the line through P and Q is the null space of the 2×3 matrix [P; Q]
    ns = sympy.Matrix([uv, vv]).nullspace()[0]
    den = sympy.ilcm(*[sympy.fraction(x)[1] for x in ns])
    return _canon_text([int(x * den) for x in ns])


def _points_parity(rng: random.Random) -> Case:
    u, v = _triple_text(rng), _triple_text(rng)
    while all(x == 0 for x in _cross3(u, v)):  # proportional, or u = (0, 0, 0): draw both again
        u, v = _triple_text(rng), _triple_text(rng)
    t = lambda w: "[" + ":".join(_q(x) for x in w) + "]"
    if rng.randrange(2):
        return Case(f"Find $l$ for $P={t(u)}$, $Q={t(v)}$.", "homogeneous_cross_points(n1, n2, n3, n4, n5, n6)")
    return Case(f"Give line $l$ through ${t(u)}$ and ${t(v)}$.", "homogeneous_cross_points(n1, n2, n3, n4, n5, n6)")


@register
def homogeneous_cross_points() -> Op:
    return Op(
        name="homogeneous_cross_points",
        params=tuple((k, T("Int")) for k in ("a1", "a2", "a3", "b1", "b2", "b3")),
        result_type=TRIPLE,
        python_emitters=(Emitter("sympy.Matrix(P).cross(sympy.Matrix(Q))", _points_matrix),
                         Emitter("the cofactors written out", _points_cofactors)),
        comparator="tuple",
        why=_JOIN_WHY + "; the two points written `[a:b:c]`, read as six question numbers (the colon form is no "
                        "transcriber span). A separate op because the registry fixes an op's arity",
        words=("intersection", "line through"),
        parity=_redrawn(_points_parity),
        reference=_points_reference,
        module="curved",
    )


# ---------------------------------------------------------------- radian formulas (63.3, 63.4, 63.7, 64.7)
# Mathlib defines no arc length, sector area or angular velocity, so a Lean statement of these would be the formula
# itself, an arithmetic shadow (STYLE §6.1, Appendix A.2 C-14: it fails the probe in bands 31+). The programs write
# the formula the question names (`s=rt`, `A=(1/2)r²t`, `w=x/t`, `x=wt`, `t=x/w`) with the question's values in place.


def _nonzero(arg, what: str) -> str:
    """The Python source of a positive scalar argument. A zero value is refused: written in, `22 * 0` no longer depends
    on the other factor (N-45), and the zero-angle lanes are `none`."""
    s, v = _scalar(arg)
    if not v.is_positive:
        raise NotApplicable(f"{what} = {v} is not positive")
    return s


def _pi_coeff(arg) -> Fraction:
    """c of an angle cπ (`3π/4`, `π`) or of a number (c·π/π): the reference oracles' exact route."""
    c = sympy.nsimplify(_scalar(arg)[1] / sympy.pi)
    if not c.is_Rational:
        raise NotApplicable(f"{arg.atom.text!r} is not a rational multiple of π")
    return Fraction(int(c.p), int(c.q))


def _number(arg) -> Fraction:
    v = sympy.nsimplify(_scalar(arg)[1])
    if not v.is_Rational:
        raise NotApplicable(f"{arg.atom.text!r} is not rational")
    return Fraction(int(v.p), int(v.q))


def _arc(r, t) -> Prog:
    return Prog((), R.expr(f"({_nonzero(r, 'r')}) * ({_nonzero(t, 't')})"))


def _arc_parity(rng: random.Random) -> Case:
    r, t = rng.randint(1, 99), _pi(Fraction(rng.randint(1, 23), rng.choice((1, 2, 3, 4, 6, 8, 12))))
    j = rng.randrange(4)
    if j == 0:
        return Case(f"$s=rt$, $r={r}$, $t={t}$ rad. Find $s$.", "arc_length(m2, m3)")
    if j == 1:
        return Case(f"A circular arc has radius $r={r}$ and central angle $t={t}$ rad. Find the arc length $s$.",
                    "arc_length(m1, m2)")
    if j == 2:
        return Case(f"On $S$ radius ${r}$, find arc length for angle ${t}$.", "arc_length(m2, m3)")
    return Case(f"Find $s=Rθ$ for $R={r}$, $θ={t}$.", "arc_length(m2, m3)")


@register
def arc_length() -> Op:
    return Op(
        name="arc_length",
        params=(("r", T("Any")), ("t", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("r * t", _arc),),
        comparator="expr",
        why="the `arc length` s = rt of a circular arc of radius r and central angle t radians (`s=rt`, `s=Rθ`). One "
            "emitter: the product the question names has no second honest shape",
        words=("arc length", "s=rt"),
        parity=_redrawn(_arc_parity),
        reference=lambda r, t: _pi_text(_number(r) * _pi_coeff(t)),
        module="curved",
    )


def _sector(r, t) -> Prog:
    return Prog((), R.expr(f"sympy.Rational(1, 2) * ({_nonzero(r, 'r')})**2 * ({_nonzero(t, 't')})"))


def _sector_parity(rng: random.Random) -> Case:
    r, t = rng.randint(1, 99), _pi(Fraction(rng.randint(1, 23), rng.choice((1, 2, 3, 4, 6, 8, 12))))
    j = rng.randrange(3)
    if j == 0:
        return Case(f"$A=(1/2)r²t$, $r={r}$, $t={t}$ rad. Find $A$.", "sector_area(m2, m3)")
    if j == 1:
        return Case(f"A circular sector has radius $r={r}$ and central angle $t={t}$ rad. Find its area $A$.",
                    "sector_area(m1, m2)")
    return Case(f"Find the sector area $A=(1/2)r²t$ for $r={r}$ and $t={t}$ rad.", "sector_area(m2, m3)")


@register
def sector_area() -> Op:
    return Op(
        name="sector_area",
        params=(("r", T("Any")), ("t", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("sympy.Rational(1, 2) * r**2 * t", _sector),),
        comparator="expr",
        why="the `area` A = (1/2)r²t of a circular sector of radius r and central angle t radians (`sector area`, "
            "`A=(1/2)r²t`). One emitter: the question names the formula",
        words=("sector area", "area", "A=(1/2)r²t"),
        parity=_redrawn(_sector_parity),
        reference=lambda r, t: _pi_text(_number(r) ** 2 * _pi_coeff(t) / 2),
        module="curved",
    )


def _quotient_prog(a, b) -> Prog:
    return Prog((), R.expr(f"({_nonzero(a, 'the dividend')}) / ({_nonzero(b, 'the divisor')})"))


def _product_prog(a, b) -> Prog:
    return Prog((), R.expr(f"({_nonzero(a, 'a factor')}) * ({_nonzero(b, 'a factor')})"))


def _rate_angle(rng: random.Random) -> str:
    return _pi(Fraction(rng.randint(1, 23), rng.choice((1, 2, 3, 4, 6, 8, 12))))


def _velocity_parity(rng: random.Random) -> Case:
    x, t = _rate_angle(rng), rng.randint(1, 15)
    j = rng.randrange(3)
    if j == 0:
        return Case(f"An object turns $x={x}$ rad in $t={t}$ s. What is the angular velocity $w$.",
                    "angular_velocity(m1, m2)")
    if j == 1:
        return Case(f"Give the angular velocity $w=x/t$ for $x={x}$ rad and $t={t}$ s.", "angular_velocity(m2, m3)")
    return Case(f"$x={x}$ rad, $t={t}$ s. Calculate $w$.", "angular_velocity(m1, m2)")


@register
def angular_velocity() -> Op:
    return Op(
        name="angular_velocity",
        params=(("x", T("Any")), ("t", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("x / t", _quotient_prog),),
        comparator="expr",
        why="the `angular velocity` w = x/t of a body that turns x radians in t seconds (`w=x/t`). One emitter: the "
            "quotient the question names",
        words=("angular velocity", "w=x/t"),
        parity=_redrawn(_velocity_parity),
        reference=lambda x, t: _pi_text(_pi_coeff(x) / _number(t)),
        module="curved",
    )


def _swept_parity(rng: random.Random) -> Case:
    w, t = _rate_angle(rng), rng.randint(1, 15)
    j = rng.randrange(3)
    if j == 0:
        return Case(f"At angular velocity $w={w}$ rad/s for $t={t}$ s, find the swept angle $x$.",
                    "swept_angle(m1, m2)")
    if j == 1:
        return Case(f"Find the angle $x=wt$ when $w={w}$ rad/s and $t={t}$ s.", "swept_angle(m2, m3)")
    return Case(f"$w={w}$ rad/s, $t={t}$ s. Compute $x$.", "swept_angle(m1, m2)")


@register
def swept_angle() -> Op:
    return Op(
        name="swept_angle",
        params=(("w", T("Any")), ("t", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("w * t", _product_prog),),
        comparator="expr",
        why="the `swept angle` x = wt at angular velocity w rad/s for t seconds (`x=wt`). One emitter: the product "
            "the question names",
        words=("swept angle", "x=wt"),
        parity=_redrawn(_swept_parity),
        reference=lambda w, t: _pi_text(_pi_coeff(w) * _number(t)),
        module="curved",
    )


def _time_parity(rng: random.Random) -> Case:
    x, w = _rate_angle(rng), _rate_angle(rng)
    j = rng.randrange(3)
    if j == 0:
        return Case(f"An angle $x={x}$ rad is swept at $w={w}$ rad/s. Find the time $t$.", "sweep_time(m1, m2)")
    if j == 1:
        return Case(f"Compute the time $t=x/w$ for $x={x}$ rad and $w={w}$ rad/s.", "sweep_time(m2, m3)")
    return Case(f"$x={x}$ rad, $w={w}$ rad/s. Find $t$.", "sweep_time(m1, m2)")


@register
def sweep_time() -> Op:
    return Op(
        name="sweep_time",
        params=(("x", T("Any")), ("w", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("x / w", _quotient_prog),),
        comparator="expr",
        why="the `time` t = x/w to sweep x radians at angular velocity w rad/s (`t=x/w`). One emitter: the quotient "
            "the question names",
        words=("time", "t=x/w"),
        parity=_redrawn(_time_parity),
        reference=lambda x, w: str(_pi_coeff(x) / _pi_coeff(w)),
        module="curved",
    )


# ---------------------------------------------------------------- the cross ratio (64.3, 64.12)
# (a, b; c, d) = ((a − c)(b − d)) / ((a − d)(b − c)), the convention of the band's questions. Mathlib defines no cross
# ratio, so the Lean op `cross_ratio` (bands 24-27) states the formula: an arithmetic shadow in bands 31+ (C-14).


def _cr_check(vals: list) -> None:
    if any(v.denominator != 1 for v in vals):
        raise NotApplicable("a point is not an integer")
    if len(set(vals)) != 4:
        raise NotApplicable("two points coincide: the cross ratio is undefined (b = c) or 0 or 1")


def _cr_text(srcs: list, kind: str) -> Prog:
    """`Fraction((a - c) * (b - d), (a - d) * (b - c))` (or `sympy.Rational`) with the four sources in place."""
    a, b, c, d = srcs
    return Prog((), f"{kind}(({R.sub(a, c)}) * ({R.sub(b, d)}), ({R.sub(a, d)}) * ({R.sub(b, c)}))")


def _cr_args(*args) -> list:
    vals = [_number(x) for x in args]
    _cr_check(vals)
    return [_scalar(x)[0] for x in args]


def _cr_list(points) -> list:
    """The four sources of a list of four integers: a structure `(x1,x2,x3,x4)=(1,0,−2,−7)` or a span `(−2,−4,5,−5)`."""
    _, vals = _vector(points, 4)
    vals = [Fraction(int(v.p), int(v.q)) for v in vals]
    _cr_check(vals)
    return [str(v) for v in vals]


def _cr_value(vals: list) -> str:
    """Another route: the Möbius map z ↦ ((z − c)(b − d))/((z − d)(b − c)) as a matrix, sending b, c, d to 1, 0, ∞,
    applied to a by the matrix's action on the homogeneous point (a, 1)."""
    a, b, c, d = (sympy.Rational(v.numerator, v.denominator) for v in vals)
    m = sympy.Matrix([[b - d, -c * (b - d)], [b - c, -d * (b - c)]])
    num, den = m * sympy.Matrix([a, 1])
    return str(num / den)


def _cr_parity_points(rng: random.Random) -> list:
    while True:
        p = [rng.randint(-8, 8) for _ in range(4)]
        if len(set(p)) == 4:
            return p


def _cr_parity(rng: random.Random) -> Case:
    a, b, c, d = _cr_parity_points(rng)
    j = rng.randrange(3)
    if j == 0:
        return Case(f"Find the cross-ratio $CR(A,B;C,D)$ for ${_q(a)},{_q(b)},{_q(c)},{_q(d)}$.",
                    "cross_ratio(n1, n2, n3, n4)")
    if j == 1:
        return Case(f"Evaluate $CR({_q(a)},{_q(b)};{_q(c)},{_q(d)})$.", "cross_ratio(n1, n2, n3, n4)")
    return Case(f"Find $CR(x1,x2,x3,x4)$ for $({_q(a)},{_q(b)},{_q(c)},{_q(d)})$.", "cross_ratio(n1, n2, n3, n4)")


_CR_WHY = ("the `cross-ratio` CR(a,b;c,d) = ((a − c)(b − d))/((a − d)(b − c)) of four distinct points of a line (`CR`, "
           "the `PGL invariant`)")


@register
def cross_ratio() -> Op:
    return Op(
        name="cross_ratio",
        params=(("a", T("Any")), ("b", T("Any")), ("c", T("Any")), ("d", T("Any"))),
        result_type=EXPR,
        python_emitters=(Emitter("fractions.Fraction of the two products", lambda *a: _cr_text(_cr_args(*a), "Fraction")),
                         Emitter("sympy.Rational of the two products",
                                 lambda *a: _cr_text(_cr_args(*a), "sympy.Rational"))),
        comparator="rational",
        why=_CR_WHY,
        words=("cross-ratio", "CR", "PGL invariant"),
        parity=_cr_parity,
        reference=lambda *a: _cr_value([_number(x) for x in a]),
        module="curved",
    )


def _cr_list_parity(rng: random.Random) -> Case:
    t = ",".join(_q(x) for x in _cr_parity_points(rng))
    if rng.randrange(2):
        return Case(f"$(x1,x2,x3,x4)=({t})$. Compute the cross-ratio.", "cross_ratio_list(d1)")
    return Case(f"Compute the $PGL$ invariant $CR$ for $(x1,x2,x3,x4)=({t})$.", "cross_ratio_list(d1)")


@register
def cross_ratio_list() -> Op:
    return Op(
        name="cross_ratio_list",
        params=(("points", T("Any")),),
        result_type=EXPR,
        python_emitters=(Emitter("fractions.Fraction of the two products", lambda p: _cr_text(_cr_list(p), "Fraction")),
                         Emitter("sympy.Rational of the two products",
                                 lambda p: _cr_text(_cr_list(p), "sympy.Rational"))),
        comparator="rational",
        why=_CR_WHY + "; the four points in one structure `(x1,x2,x3,x4)=(…)`. A separate op because the registry fixes "
                      "an op's arity",
        words=("cross-ratio", "CR", "PGL invariant"),
        parity=_cr_list_parity,
        reference=lambda p: _cr_value([Fraction(int(v.p), int(v.q)) for v in _vector(p, 4)[1]]),
        module="curved",
    )
