"""Lean ops of the optimization bands 67-69 (Spec 03 stage building, W-OPT67).

| op | stage, lane | statement |
|---|---|---|
| `sum_squares_line_min` | 67.1 `line_quadratic_min` | `IsLeast (f '' D) m ∧ {p ∈ D \\| f p = m} = {(c/2, c/2)}`, f = x² + y², D the line x + y = c |
| `sum_squares_line_min_nonneg` | 67.6 `equality_nonnegative_assembly` | the same on the segment x + y = c, x, y ≥ 0 |
| `product_line_max` | 67.1 `product_line_max` | `IsGreatest`, f = xy on the line x + y = c |
| `shifted_square_min_ray` | 67.2 `active_lower_bound` | `IsLeast`, f = (x − t)² on [b, ∞) with t < b (the bound is active) |
| `square_min_box` | 67.2 `box_left_active` | `IsLeast`, f = x² on [lo, hi] with 0 < lo (the left end is active) |
| `lp_polygon_max` | 67.3 `polygon_max` | `IsGreatest`, f = c₁x + c₂y on x, y ≥ 0, x + y ≤ s, x ≤ t; c₁ ≠ c₂ (one vertex) |
| `lp_dual_bound` | 67.4 `lp_upper_bound` | `b·u + t·v = B ∧ ∀ x y, (primal constraints) → c₁x + c₂y ≤ B` (weak duality) |
| `lp_box_max` | 67.5 `max_lp_match` | `IsGreatest`, f = c₁x + c₂y on x ≤ a, y ≤ b, c₁, c₂ > 0 |
| `halfplane_square_min` | 67.6 `quadratic_kkt_assembly` | `IsLeast`, f = (x − a)² + (y − b)² on x + y ≥ s with a + b < s |
| `min_coins` | 68.1 `canonical_coin` | `IsLeast {k : ℕ \\| ∃ a b c, c₁a + c₂b + c₃c = n ∧ k = a + b + c}` |
| `gd_step_{ii,if,fi,ff}` | 69.1 | `x₀ − η · deriv (fun x => a (x − h)²) x₀ = x₁` (a and η an integer or p/q) |
| `newton_step_{i,f}` | 69.2 | `x₀ − deriv f x₀ / deriv (deriv f) x₀ = x₁`, f = a x³ + p x² + q x (x₀ an integer or p/q) |
| `condition_number` | 69.3 | `sSup (spectrum ℝ H) / sInf (spectrum ℝ H) = κ` for a symmetric 2x2 H with two distinct positive eigenvalues |
| `ridge_argmin` | 69.6 (ridge) | `{w \\| ∀ u, L w ≤ L u} = {y / (1 + λ)}`, L = (w − y)² + λw² |
| `soft_threshold_argmin` | 69.6 (L1) | `{w \\| ∀ u, L w ≤ L u} = {w*}`, L = ½(w − z)² + λ\\|w\\| (soft threshold) |

Why numbers. Every band 67-70 question writes its data in prose, with no `$…$` span (`Data: min x^2+y^2,
x+y=4.`), so no op reads an expression. Each stage's lane writes one data shape on every draw, so each lane's op
line selects only a question that writes that shape (a `search(...)` predicate on the whole data) and the op checks
that the numbers are an instance of it (an exponent 2, a 0 bound, a positive objective) before it writes a
statement. A fraction `p/q` of the question reads as two numbers, so a shape with a fraction in a slot is its own
op (`gd_step_if`: a an integer, η a fraction), as `hyperplane_projection_{ab,a,b,unit}` does in `lean_analysis.py`.

The value-at-a-point lanes follow 65.1 (`lean_analysis._argset_statement`): the optimum is the pair (value, set of
points), `read: $0 at x=$1 => ($0, {$1})` and hole types `ℝ ; Set ℝ` (or `Set (ℝ × ℝ)` for a point of the plane),
and the statement binds the domain D and the objective f, each used twice (STYLE §5.2, L68).

Every op computes the value from the question's numbers by its own route (vertices, a closed form, the
characteristic polynomial) and refuses a guess that names another (`value_disagrees`), so a false statement never
reaches the kernel; it refuses numbers that are not an instance of its object (`op_arg_type`).
"""
from __future__ import annotations

import re
from fractions import Fraction

from olympiad_data.tool_records.ops import lean as L
from olympiad_data.tool_records.ops.lean import (
    LANE_TYPED,
    NO_BINDERS,
    LeanBuilt,
    LeanOpError,
    Lit,
    _h,
    _Hole,
    _lean_op,
    _one,
    _statement,
    number_term,
)
from olympiad_data.tool_records.ops.lean_analysis import _U_DOMAIN
from olympiad_data.tool_records.ops.lean_linalg import _matrix, _spectrum_proof, _two_eigenvalues

_MAT22R = "Matrix (Fin 2) (Fin 2) ℝ"
_U_EQ = "  intro v1 h\n  exact h.symm.trans t"
_U_EQ_BOUND = "  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)"
_U_FIRST = "  intro v1 h\n  exact h.1.symm.trans t.1"
_U_LEAST = "  intro v1 h\n  exact h.unique t"
_U_ARGMIN = "  intro v1 h\n  exact Set.singleton_eq_singleton_iff.1 ((h _ rfl).symm.trans (t _ rfl))"


# ---------------------------------------------------------------- question numbers


def _q(ref) -> Fraction:
    """A question number with the sign the question writes."""
    return Fraction(number_term(ref).text)


def _int(op: str, ref) -> int:
    v = _q(ref)
    if v.denominator != 1:
        raise LeanOpError("op_arg_type", f"{op}: {ref.ref} {ref.text!r} is not an integer")
    return int(v)


def _ratio(op: str, p, q) -> Fraction:
    """The fraction p/q the question writes as two numbers; q is a positive denominator."""
    if q.negative or _q(q) <= 0:
        raise LeanOpError("op_arg_type", f"{op}: {q.ref} {q.text!r} is a denominator: a positive numeral")
    return _q(p) / _q(q)


def _two(op: str, *refs) -> None:
    """The exponents the question writes (`x^2`): each must be 2."""
    for r in refs:
        if _q(r) != 2:
            raise LeanOpError("op_arg_type", f"{op}: {r.ref} {r.text!r} is not the exponent 2")


def _s(ref) -> str:
    """A question number as the question writes it, in place: `-4`, `7` (L68)."""
    return number_term(ref).text


def _arg(ref) -> str:
    """The same in argument position: `(-4)`, `7`."""
    return number_term(ref).arg()


def _frac_text(op: str, p, q) -> str:
    """`p / q` as the question writes the fraction (the numerator keeps its sign)."""
    _ratio(op, p, q)
    return f"{_s(p)} / {_s(q)}"


# ---------------------------------------------------------------- Lean text of computed values


def _lit(v: Fraction) -> str:
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator} / {v.denominator}"


def _par(v: Fraction) -> str:
    """A literal in argument position: parenthesized when negative or a fraction."""
    v = Fraction(v)
    return _lit(v) if v >= 0 and v.denominator == 1 else f"({_lit(v)})"


def _minus(v: Fraction) -> str:
    """`- v` after a term, for a value the op computes: `- 4` or `+ 4`, never `- (-4)` (N-38 in a proof line)."""
    v = Fraction(v)
    return f"- {_lit(v)}" if v >= 0 else f"+ {_lit(-v)}"


def _pt(x: Fraction, y: Fraction) -> str:
    return f"({_lit(x)}, {_lit(y)})"


# ---------------------------------------------------------------- the guess


def _texts(value) -> list:
    return [(v.text if isinstance(v, Lit) else str(v)) for v in _one(value)]


def _rational(op: str, text: str) -> Fraction:
    try:
        return Fraction(text.replace(" ", ""))
    except ValueError:
        raise LeanOpError("op_value", f"{op}: {text!r} is not a rational literal") from None


def _guess_scalar(op: str, value) -> Fraction:
    texts = _texts(value)
    if len(texts) != 1:
        raise LeanOpError("op_value", f"{op}: one hole, got {len(texts)}")
    return _rational(op, texts[0])


def _guess_points(op: str, text: str) -> frozenset:
    """The points of a set literal `{6}`, `{(2, 2)}`, `{-1 / 2, 3}` as rationals or pairs of rationals."""
    s = text.strip()
    if not (s.startswith("{") and s.endswith("}")) or not s[1:-1].strip():
        raise LeanOpError("op_value", f"{op}: {text!r} is not a set literal of points")
    inner = s[1:-1]
    if "(" in inner:
        pairs = re.findall(r"\(([^()]*)\)", inner)
        if re.sub(r"\([^()]*\)", "", inner).replace(",", "").strip():
            raise LeanOpError("op_value", f"{op}: {text!r} is not a set of pairs")
        out = []
        for p in pairs:
            parts = p.split(",")
            if len(parts) != 2:
                raise LeanOpError("op_value", f"{op}: ({p}) is not a pair")
            out.append(tuple(_rational(op, x) for x in parts))
        return frozenset(out)
    return frozenset(_rational(op, x) for x in inner.split(","))


def _guess_argset(op: str, value) -> tuple:
    """(extremum, frozenset of points) of a two-hole guess `ℝ ; Set …`."""
    texts = _texts(value)
    if len(texts) != 2:
        raise LeanOpError("op_value", f"{op}: two holes (the extremum, its set of points), got {len(texts)}")
    return _rational(op, texts[0]), _guess_points(op, texts[1])


def _disagree(op: str, want, got) -> None:
    if want != got:
        raise LeanOpError("value_disagrees", f"{op}: the question's numbers give {want}; the guess is {got}")


# ---------------------------------------------------------------- the 65.1 form in the plane and on the line


def _argset(head: str, dom_type: str, dom: str, fn: str, value, hole_type: str):
    """`theorem t (D : Set T) (h1 : D = dom) (f : T → ℝ) (h2 : f = fn) : head (f '' D) ?(1) ∧ {p ∈ D | f p = ?1} =
    ?2` (65.1, `lean_analysis._argset_statement`, in the plane when T is ℝ × ℝ)."""
    var = "p" if dom_type == "ℝ × ℝ" else "x"
    b = (NO_BINDERS.data("D", f"Set ({dom_type})" if " " in dom_type else f"Set {dom_type}")
         .hyp(L.Term(f"D = {dom}", L.REL)).data("f", f"{dom_type} → ℝ").hyp(L.Term(f"f = {fn}", L.REL)))
    parts = (f"{head} (f '' D) ", _Hole(1, True), f" ∧ {{{var} ∈ D | f {var} = ", _h(1), "} = ", _h(2))
    return _statement("value", head, b, parts, _one(value), hole_type)


_PLANE = "ℝ × ℝ"
_ARGSET_PLANE = "ℝ ; Set (ℝ × ℝ)"
_ARGSET_LINE = "ℝ ; Set ℝ"
_SET_PLANE = "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]"


def _plane_fn(body: str) -> str:
    return f"fun ((x, y) : ℝ × ℝ) => {body}"


def _check_argset(op: str, value, best: Fraction, point) -> None:
    got_v, got_pts = _guess_argset(op, value)
    _disagree(op, best, got_v)
    _disagree(op, frozenset([point]), got_pts)


# ---------------------------------------------------------------- 67.1 / 67.6: x² + y² on the line x + y = c


def _register_sum_squares(nonneg: bool) -> None:
    name = "sum_squares_line_min_nonneg" if nonneg else "sum_squares_line_min"
    params = ("n",) * (4 if nonneg else 3)
    where = "on the segment x + y = c, x, y ≥ 0" if nonneg else "on the line x + y = c"
    refs = "the exponents 2 and 2, c, the 0 of x,y>=0" if nonneg else "the exponents 2 and 2, c"

    @_lean_op(name, params, LANE_TYPED, _ARGSET_PLANE,
              f"the least value of x² + y² {where} and the point that attains it: (x − y)² ≥ 0 gives "
              "2(x² + y²) ≥ (x + y)² = c², equality only at x = y = c/2 (`nlinarith`; the point by "
              f"`pow_eq_zero_iff`) (question words: min x^2+y^2, x+y=c); refs: {refs}")
    def build(args, value):
        _two(name, args[0], args[1])
        c = _q(args[2])
        if nonneg:
            if _q(args[3]) != 0:
                raise LeanOpError("op_arg_type", f"{name}: {args[3].ref} {args[3].text!r} is not the bound 0 of x,y>=0")
            if c < 0:
                raise LeanOpError("op_arg_type", f"{name}: the segment x + y = {c}, x, y ≥ 0 is empty")
        half = c / 2
        _check_argset(name, value, 2 * half * half, (half, half))
        dom = f"x + y = {_s(args[2])}" + (f" ∧ x ≥ {_s(args[3])} ∧ y ≥ {_s(args[3])}" if nonneg else "")
        st = _argset("IsLeast", _PLANE, f"{{(x, y) : ℝ × ℝ | {dom}}}", _plane_fn("x ^ 2 + y ^ 2"), value,
                     _ARGSET_PLANE)
        mem = "⟨⟨x, y⟩, ⟨h3, h4, h5⟩, rfl⟩" if nonneg else "⟨⟨x, y⟩, h3, rfl⟩"
        sep = "⟨⟨h3, h4, h5⟩, h6⟩" if nonneg else "⟨h3, h4⟩"
        k = 7 if nonneg else 5
        proof = ("subst h1 h2", f"refine ⟨⟨⟨{_pt(half, half)}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
                 f"· rintro v {mem}", *(() if nonneg else ("  simp only [Set.mem_setOf_eq] at h3",)),
                 "  nlinarith [sq_nonneg (x - y)]", "· ext ⟨x, y⟩", f"  {_SET_PLANE}", "  constructor",
                 f"  · rintro {sep}", f"    have h{k} : (x - y) ^ 2 = 0 := by nlinarith",
                 f"    have h{k + 1} : x - y = 0 := pow_eq_zero_iff two_ne_zero |>.1 h{k}",
                 "    constructor <;> linarith", "  · rintro ⟨rfl, rfl⟩", "    norm_num")
        return LeanBuilt(st, proof, uniqueness_proof=_U_DOMAIN)


_register_sum_squares(False)
_register_sum_squares(True)


# ---------------------------------------------------------------- 67.1: xy on the line x + y = c


@_lean_op("product_line_max", ("n",), LANE_TYPED, _ARGSET_PLANE,
          "the greatest value of xy on the line x + y = c and the point that attains it: (x − y)² ≥ 0 gives "
          "4xy ≤ (x + y)² = c², equality only at x = y = c/2 (`nlinarith`) (question words: max xy, x+y=c); "
          "refs: c")
def _product_line_max(args, value):
    op = "product_line_max"
    half = _q(args[0]) / 2
    _check_argset(op, value, half * half, (half, half))
    st = _argset("IsGreatest", _PLANE, f"{{(x, y) : ℝ × ℝ | x + y = {_s(args[0])}}}", _plane_fn("x * y"), value,
                 _ARGSET_PLANE)
    proof = ("subst h1 h2", f"refine ⟨⟨⟨{_pt(half, half)}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
             "· rintro v ⟨⟨x, y⟩, h3, rfl⟩", "  simp only [Set.mem_setOf_eq] at h3",
             "  nlinarith [sq_nonneg (x - y)]", "· ext ⟨x, y⟩", f"  {_SET_PLANE}", "  constructor",
             "  · rintro ⟨h3, h4⟩", "    have h5 : (x - y) ^ 2 = 0 := by nlinarith",
             "    have h6 : x - y = 0 := pow_eq_zero_iff two_ne_zero |>.1 h5", "    constructor <;> linarith",
             "  · rintro ⟨rfl, rfl⟩", "    norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_DOMAIN)


# ---------------------------------------------------------------- 67.2: an active bound on a convex square


@_lean_op("shifted_square_min_ray", ("n", "n", "n"), LANE_TYPED, _ARGSET_LINE,
          "the least value of (x − t)² on [b, ∞) when t < b (the bound is active) and its point: for x ≥ b, "
          "(x − t)² − (b − t)² = (x − b)(x + b − 2t) ≥ 0, zero only at x = b (`nlinarith`) (question words: min "
          "(x-t)^2, x>=b); refs: t, the exponent 2, b")
def _shifted_square_min_ray(args, value):
    op = "shifted_square_min_ray"
    _two(op, args[1])
    t, b = _q(args[0]), _q(args[2])
    if not t < b:
        raise LeanOpError("op_arg_type", f"{op}: t = {t} is not below the bound b = {b}: the bound is not active")
    _check_argset(op, value, (b - t) ** 2, b)
    st = _argset("IsLeast", "ℝ", f"Set.Ici {_arg(args[2])}", f"fun x : ℝ => (x - {_s(args[0])}) ^ 2", value,
                 _ARGSET_LINE)
    proof = ("subst h1 h2", f"refine ⟨⟨⟨{_par(b)}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
             "· rintro v ⟨x, h3, rfl⟩", "  simp only [Set.mem_Ici] at h3", "  nlinarith", "· ext x",
             "  simp only [Set.mem_setOf_eq, Set.mem_Ici, Set.mem_singleton_iff]", "  constructor",
             "  · rintro ⟨h3, h4⟩", "    nlinarith", "  · rintro rfl", "    norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_DOMAIN)


@_lean_op("square_min_box", ("n", "n", "n"), LANE_TYPED, _ARGSET_LINE,
          "the least value of x² on [lo, hi] when 0 < lo (the left end is active) and its point: x ≥ lo > 0 gives "
          "x² ≥ lo², equality only at x = lo (`nlinarith`) (question words: min x^2, lo<=x<=hi); refs: the "
          "exponent 2, lo, hi")
def _square_min_box(args, value):
    op = "square_min_box"
    _two(op, args[0])
    lo, hi = _q(args[1]), _q(args[2])
    if not 0 < lo < hi:
        raise LeanOpError("op_arg_type", f"{op}: [{lo}, {hi}] is not an interval right of 0: the left end is not "
                                         "the active bound")
    _check_argset(op, value, lo * lo, lo)
    st = _argset("IsLeast", "ℝ", f"Set.Icc {_arg(args[1])} {_arg(args[2])}", "fun x : ℝ => x ^ 2", value,
                 _ARGSET_LINE)
    proof = ("subst h1 h2", f"refine ⟨⟨⟨{_par(lo)}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
             "· rintro v ⟨x, ⟨h3, h4⟩, rfl⟩", "  nlinarith", "· ext x",
             "  simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]", "  constructor",
             "  · rintro ⟨⟨h3, h4⟩, h5⟩", "    nlinarith", "  · rintro rfl", "    norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_DOMAIN)


# ---------------------------------------------------------------- 67.3: a linear program on a polygon


def _linear_text(c1, c2) -> str:
    """`c₁ * x + c₂ * y` with the question's coefficients written in place (`1 * x` stays: the question writes
    `1x`)."""
    return f"{_s(c1)} * x + {_s(c2)} * y"


@_lean_op("lp_polygon_max", ("n",) * 6, LANE_TYPED, _ARGSET_PLANE,
          "the greatest value of c₁x + c₂y on the polygon x, y ≥ 0, x + y ≤ s, x ≤ t and its one vertex: c₁ > c₂ "
          "puts it at (t, s − t), c₁ < c₂ at (0, s); the bound and the vertex are linear (`linarith`) (question "
          "words: max c1x+c2y, x>=0,y>=0,x+y<=s,x<=t); refs: c₁, c₂, the two 0 bounds, s, t")
def _lp_polygon_max(args, value):
    op = "lp_polygon_max"
    c1, c2, z1, z2, s, t = (_q(a) for a in args)
    if z1 != 0 or z2 != 0:
        raise LeanOpError("op_arg_type", f"{op}: the bounds x>={z1}, y>={z2} are not x, y ≥ 0")
    if not (c1 > 0 and c2 > 0 and 0 < t < s):
        raise LeanOpError("op_arg_type", f"{op}: c = ({c1}, {c2}), s = {s}, t = {t} is not a positive objective on "
                                         "a polygon with 0 < t < s")
    if c1 == c2:
        raise LeanOpError("op_arg_type", f"{op}: c₁ = c₂ = {c1}: the maximum is attained on the edge x + y = s, not "
                                         "at one vertex")
    verts = [(Fraction(0), Fraction(0)), (Fraction(0), s), (t, Fraction(0)), (t, s - t)]
    vals = {v: c1 * v[0] + c2 * v[1] for v in verts}
    best = max(vals.values())
    point = next(v for v in verts if vals[v] == best)
    _check_argset(op, value, best, point)
    dom = f"x ≥ {_s(args[2])} ∧ y ≥ {_s(args[3])} ∧ x + y ≤ {_s(args[4])} ∧ x ≤ {_s(args[5])}"
    st = _argset("IsGreatest", _PLANE, f"{{(x, y) : ℝ × ℝ | {dom}}}", _plane_fn(_linear_text(args[0], args[1])),
                 value, _ARGSET_PLANE)
    proof = ("subst h1 h2", f"refine ⟨⟨⟨{_pt(*point)}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
             "· rintro v ⟨⟨x, y⟩, ⟨h3, h4, h5, h6⟩, rfl⟩", "  linarith", "· ext ⟨x, y⟩", f"  {_SET_PLANE}",
             "  constructor", "  · rintro ⟨⟨h3, h4, h5, h6⟩, h7⟩", "    constructor <;> linarith",
             "  · rintro ⟨rfl, rfl⟩", "    norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_DOMAIN)


# ---------------------------------------------------------------- 67.4: the bound a dual point certifies


@_lean_op("lp_dual_bound", ("n",) * 7, LANE_TYPED, "ℝ",
          "weak duality: the dual point (u, v) of max c₁x + c₂y s.t. x + y ≤ b, x ≤ t, x, y ≥ 0 is feasible "
          "(u + v ≥ c₁, u ≥ c₂, u, v ≥ 0), so its objective b·u + t·v bounds every feasible c₁x + c₂y "
          "(`linarith`); the statement holds the bound's value and the bound (question words: dual bounds, max "
          "c1x+c2y, x+y<=b, x<=t, x,y>=0; dual u=.., v=..); refs: c₁, c₂, b, t, the 0 of x,y>=0, u, v")
def _lp_dual_bound(args, value):
    op = "lp_dual_bound"
    c1, c2, b, t, z, u, v = (_q(a) for a in args)
    if z != 0:
        raise LeanOpError("op_arg_type", f"{op}: {args[4].ref} {args[4].text!r} is not the 0 of x,y>=0")
    if not (u >= 0 and v >= 0 and u + v >= c1 and u >= c2):
        raise LeanOpError("op_arg_type", f"{op}: the dual point ({u}, {v}) is not feasible for c = ({c1}, {c2}): "
                                         "its objective bounds nothing")
    bound = b * u + t * v
    _disagree(op, bound, _guess_scalar(op, value))
    s = _s
    head = f"({s(args[2])} : ℝ) * {_arg(args[5])} + {_arg(args[3])} * {_arg(args[6])} = "
    tail = (f" ∧ ∀ x y : ℝ, x + y ≤ {s(args[2])} → x ≤ {s(args[3])} → x ≥ {s(args[4])} → y ≥ {s(args[4])} → "
            f"{_linear_text(args[0], args[1])} ≤ ")
    st = _statement("value", "eq", NO_BINDERS, (head, _h(1), tail, _h(1)), _one(value), "ℝ")
    proof = ("refine ⟨by norm_num, ?_⟩", "intro x y h1 h2 h3 h4", "linarith")
    return LeanBuilt(st, proof, uniqueness_proof=_U_FIRST)


# ---------------------------------------------------------------- 67.5: a linear program on a box corner


@_lean_op("lp_box_max", ("n",) * 4, LANE_TYPED, "ℝ",
          "the greatest value of c₁x + c₂y on x ≤ a, y ≤ b with c₁, c₂ > 0: the corner (a, b) attains c₁a + c₂b "
          "and every feasible point is below it (`linarith`) (question words: strong duality lite, max c1x+c2y, "
          "x<=a,y<=b); refs: c₁, c₂, a, b")
def _lp_box_max(args, value):
    op = "lp_box_max"
    c1, c2, a, b = (_q(r) for r in args)
    if not (c1 > 0 and c2 > 0):
        raise LeanOpError("op_arg_type", f"{op}: c = ({c1}, {c2}) is not positive: the maximum is not at the corner")
    _disagree(op, c1 * a + c2 * b, _guess_scalar(op, value))
    # the extremum set as a set-builder over the candidate v (STYLE §5.6: L49 wants `(f '' D)` or `{v : T | ...}`,
    # and L68 refuses a D the signature uses once)
    a_t, b_t = _s(args[2]), _s(args[3])
    st = _statement("value", "IsGreatest", NO_BINDERS,
                    (f"IsGreatest {{v : ℝ | ∃ x y : ℝ, x ≤ {a_t} ∧ y ≤ {b_t} ∧ v = {_linear_text(args[0], args[1])}}} ",
                     _Hole(1, True)), _one(value), "ℝ")
    proof = (f"refine ⟨⟨{a_t}, {b_t}, by norm_num, by norm_num, by norm_num⟩, ?_⟩", "rintro v ⟨x, y, h1, h2, rfl⟩",
             "linarith")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LEAST)


# ---------------------------------------------------------------- 67.6: a square distance to a half-plane


@_lean_op("halfplane_square_min", ("n",) * 5, LANE_TYPED, _ARGSET_PLANE,
          "the least value of (x − a)² + (y − b)² on the half-plane x + y ≥ s when a + b < s (the constraint is "
          "active) and its point (a + g/2, b + g/2), g = s − a − b: 2((x − a)² + (y − b)²) ≥ (x + y − a − b)² ≥ g² "
          "(`nlinarith`) (question words: min (x-a)^2+(y-b)^2, x+y>=s); refs: a, the exponent 2, b, the exponent "
          "2, s")
def _halfplane_square_min(args, value):
    op = "halfplane_square_min"
    _two(op, args[1], args[3])
    a, b, s = _q(args[0]), _q(args[2]), _q(args[4])
    g = s - a - b
    if not g > 0:
        raise LeanOpError("op_arg_type", f"{op}: a + b = {a + b} is not below s = {s}: the constraint is not active")
    point = (a + g / 2, b + g / 2)
    _check_argset(op, value, g * g / 2, point)
    fn = _plane_fn(f"(x - {_s(args[0])}) ^ 2 + (y - {_s(args[2])}) ^ 2")
    st = _argset("IsLeast", _PLANE, f"{{(x, y) : ℝ × ℝ | x + y ≥ {_s(args[4])}}}", fn, value, _ARGSET_PLANE)
    hint = f"sq_nonneg (x - y {_minus(a - b)}), sq_nonneg (x + y {_minus(s)})"
    proof = ("subst h1 h2", f"refine ⟨⟨⟨{_pt(*point)}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
             "· rintro v ⟨⟨x, y⟩, h3, rfl⟩", "  simp only [Set.mem_setOf_eq] at h3", f"  nlinarith [{hint}]",
             "· ext ⟨x, y⟩", f"  {_SET_PLANE}", "  constructor", "  · rintro ⟨h3, h4⟩",
             f"    have h5 : x - y {_minus(a - b)} = 0 := by nlinarith [{hint}]",
             f"    have h6 : x + y {_minus(s)} = 0 := by nlinarith [{hint}]", "    constructor <;> linarith",
             "  · rintro ⟨rfl, rfl⟩", "    norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_DOMAIN)


# ---------------------------------------------------------------- 68.1: the fewest coins


@_lean_op("min_coins", ("n",) * 4, LANE_TYPED, "ℕ",
          "the fewest coins of the values c₁, c₂, c₃ (any number of each) that make the amount n: `IsLeast` over "
          "ℕ, the member by a decomposition, the bound by `omega` (question words: coins c1,c2,c3; amount n); refs: "
          "c₁, c₂, c₃, n")
def _min_coins(args, value):
    op = "min_coins"
    coins = [_int(op, r) for r in args[:3]]
    n = _int(op, args[3])
    if any(c <= 0 for c in coins) or len(set(coins)) != 3 or n < 0:
        raise LeanOpError("op_arg_type", f"{op}: coins {coins}, amount {n} is not three distinct positive coin "
                                         "values and an amount")
    best = None  # the fewest coins, by counting every decomposition (the statement's own definition)
    for k3 in range(n // coins[2] + 1):
        for k2 in range((n - k3 * coins[2]) // coins[1] + 1):
            rest = n - k3 * coins[2] - k2 * coins[1]
            if rest % coins[0] == 0:
                cand = (rest // coins[0] + k2 + k3, rest // coins[0], k2, k3)
                best = cand if best is None or cand[0] < best[0] else best
    if best is None:
        raise LeanOpError("op_arg_type", f"{op}: no decomposition of {n} into coins {coins}")
    _disagree(op, Fraction(best[0]), _guess_scalar(op, value))
    s = [_s(r) for r in args]
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {{v : ℕ | ∃ a b c : ℕ, {s[0]} * a + {s[1]} * b + {s[2]} * c = {s[3]} ∧ v = a + b + c}} ",
                     _Hole(1, True)), _one(value), "ℕ")
    proof = (f"refine ⟨⟨{best[1]}, {best[2]}, {best[3]}, by norm_num, by norm_num⟩, ?_⟩", "rintro v ⟨a, b, c, h1, rfl⟩",
             "omega")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LEAST)


# ---------------------------------------------------------------- 69.1: one gradient-descent step


def _register_gd(shape: str) -> None:
    """`f=a(x−h)²; a=..; h=..; x_0=..; eta=..`: a and η each an integer (`i`) or a fraction p/q (`f`)."""
    a_frac, eta_frac = shape[0] == "f", shape[1] == "f"
    count = 5 + a_frac + eta_frac
    refs = ("a" if not a_frac else "a's p, q") + ", h, the 0 of x_0, x₀, " + ("η" if not eta_frac else "η's p, q")

    @_lean_op(f"gd_step_{shape}", ("n",) * count, LANE_TYPED, "ℝ",
              "one gradient-descent step x₁ = x₀ − η f′(x₀) for f = a(x − h)², with Mathlib's `deriv` of the stated "
              f"f, evaluated by `norm_num` (question words: gradient descent update, f=a(x−h)², x_0, eta); refs: {refs}")
    def build(args, value):
        op = f"gd_step_{shape}"
        rest = list(args)
        a_ref = (rest.pop(0), rest.pop(0)) if a_frac else (rest.pop(0),)
        h_ref, zero, x0_ref = rest.pop(0), rest.pop(0), rest.pop(0)
        eta_ref = (rest.pop(0), rest.pop(0)) if eta_frac else (rest.pop(0),)
        if _q(zero) != 0:
            raise LeanOpError("op_arg_type", f"{op}: {zero.ref} {zero.text!r} is not the subscript 0 of x_0")
        a = _ratio(op, *a_ref) if a_frac else _q(a_ref[0])
        eta = _ratio(op, *eta_ref) if eta_frac else _q(eta_ref[0])
        h, x0 = _q(h_ref), _q(x0_ref)
        if a <= 0 or eta < 0:
            raise LeanOpError("op_arg_type", f"{op}: a = {a}, η = {eta} is not a convex square and a step size")
        _disagree(op, x0 - eta * 2 * a * (x0 - h), _guess_scalar(op, value))
        a_t = _frac_text(op, *a_ref) if a_frac else _s(a_ref[0])
        eta_t = _frac_text(op, *eta_ref) if eta_frac else _s(eta_ref[0])
        lhs = (f"({_s(x0_ref)} : ℝ) - {eta_t} * deriv (fun x : ℝ => {a_t} * (x - {_arg(h_ref)}) ^ 2) "
               f"{_arg(x0_ref)} = ")
        st = _statement("value", "eq", NO_BINDERS, (lhs, _h(1)), _one(value), "ℝ")
        return LeanBuilt(st, ("norm_num",), uniqueness_proof=_U_EQ)


for _shape in ("ii", "if", "fi", "ff"):
    _register_gd(_shape)


# ---------------------------------------------------------------- 69.2: one Newton step on a cubic


def _register_newton(shape: str) -> None:
    """`f=ax³+px²+qx; a=..; p=..; q=..; x_0=..`: x₀ an integer (`i`) or a fraction p/q (`f`)."""
    frac = shape == "f"
    count = 6 if frac else 5
    refs = "a, p, q, the 0 of x_0, " + ("x₀'s p, q" if frac else "x₀")

    @_lean_op(f"newton_step_{shape}", ("n",) * count, LANE_TYPED, "ℝ",
              "one Newton step x₁ = x₀ − f′(x₀)/f″(x₀) for f = a x³ + p x² + q x with f″(x₀) ≠ 0: f′ and f″ by "
              "`HasDerivAt` (`hasDerivAt_pow`, `const_mul`, `fun_add`), then `norm_num` (question words: Newton "
              f"update, f=ax³+px²+qx, x_0); refs: {refs}")
    def build(args, value):
        op = f"newton_step_{shape}"
        a, p, q = (_q(r) for r in args[:3])
        if _q(args[3]) != 0:
            raise LeanOpError("op_arg_type", f"{op}: {args[3].ref} {args[3].text!r} is not the subscript 0 of x_0")
        x0 = _ratio(op, args[4], args[5]) if frac else _q(args[4])
        g, hess = 3 * a * x0 * x0 + 2 * p * x0 + q, 6 * a * x0 + 2 * p
        if a == 0 or hess == 0:
            raise LeanOpError("op_arg_type", f"{op}: f″(x₀) = {hess} (a = {a}): the Newton step is not defined")
        _disagree(op, x0 - g / hess, _guess_scalar(op, value))
        # p and q in argument position: `x ^ 3 + (-3) * x ^ 2` substitutes p = −3 (never `+ -3`, N-38)
        sa, sp, sq = _s(args[0]), _arg(args[1]), _arg(args[2])
        x0_t = _frac_text(op, args[4], args[5]) if frac else _s(args[4])
        x0_arg = f"({x0_t})" if frac or x0 < 0 else x0_t
        fx = f"{sa} * x ^ 3 + {sp} * x ^ 2 + {sq} * x"
        d1 = f"{sa} * (3 * x ^ 2) + {sp} * (2 * x) + {sq}"
        d2 = f"{sa} * (3 * (2 * x)) + {sp} * 2"
        binders = NO_BINDERS.data("f", "ℝ → ℝ").hyp(L.Term(f"f = fun x : ℝ => {fx}", L.REL))
        lhs = f"({x0_t} : ℝ) - deriv f {x0_arg} / deriv (deriv f) {x0_arg} = "
        st = _statement("value", "eq", binders, (lhs, _h(1)), _one(value), "ℝ")
        ac, pc, qc = (f"({x} : ℝ)" for x in (sa, sp, sq))
        proof = ("subst h1", f"have h2 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => {fx}) ({d1}) x := by", "  intro x",
                 f"  exact ((((hasDerivAt_pow 3 x).const_mul {ac}).fun_add ((hasDerivAt_pow 2 x).const_mul {pc})).fun_add "
                 f"((hasDerivAt_id' x).const_mul {qc})).congr_deriv (by norm_num)",
                 f"have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => {d1}) ({d2}) x := by", "  intro x",
                 f"  exact (((((hasDerivAt_pow 2 x).const_mul (3 : ℝ)).const_mul {ac}).fun_add "
                 f"(((hasDerivAt_id' x).const_mul (2 : ℝ)).const_mul {pc})).add_const {qc}).congr_deriv (by norm_num)",
                 f"rw [funext fun x : ℝ => (h2 x).deriv, (h3 {x0_arg}).deriv]", "norm_num")
        return LeanBuilt(st, proof, uniqueness_proof=_U_EQ_BOUND)


_register_newton("i")
_register_newton("f")


# ---------------------------------------------------------------- 69.3: the condition number of a 2x2 Hessian


@_lean_op("condition_number", ("d",), LANE_TYPED, "ℝ",
          "the condition number κ = λ_max/λ_min of a symmetric 2x2 matrix with two distinct positive eigenvalues, "
          "as `sSup (spectrum ℝ H) / sInf (spectrum ℝ H)`: the spectrum by the characteristic polynomial "
          "(`Matrix.mem_spectrum_iff_isRoot_charpoly`, `Matrix.charpoly_fin_two`), then `csSup_pair` and "
          "`csInf_pair` (question words: conditioning and curvature, H=[[a,b],[b,d]], kappa); refs: H")
def _condition_number(args, value):
    op = "condition_number"
    m = _matrix(args[0], (2, 2))
    if m[0][1] != m[1][0]:
        raise LeanOpError("op_arg_type", f"{op}: {args[0].text!r} is not symmetric")
    tr, det, (lo, hi) = _two_eigenvalues(op, m)
    if not lo > 0:
        raise LeanOpError("op_arg_type", f"{op}: the eigenvalues {lo}, {hi} are not both positive: κ is not defined")
    _disagree(op, hi / lo, _guess_scalar(op, value))
    mat = "!![" + "; ".join(", ".join(_lit(x) for x in r) for r in m) + "]"
    binders = NO_BINDERS.data("H", _MAT22R).hyp(L.Term(f"H = {mat}", L.REL))
    st = _statement("value", "eq", binders, ("sSup (spectrum ℝ H) / sInf (spectrum ℝ H) = ", _h(1)), _one(value),
                    "ℝ")
    typed = f"({mat} : {_MAT22R})"
    spec = _spectrum_proof(typed, tr, det, [lo, hi])
    proof = ("subst h1", f"have h2 : spectrum ℝ {typed} = {{{_lit(lo)}, {_lit(hi)}}} := by",
             *("  " + ln for ln in spec), "rw [h2, csSup_pair, csInf_pair]", "norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ_BOUND)


# ---------------------------------------------------------------- 69.6: the minimizer of a regularized loss


def _argmin_statement(fn: str, value):
    binders = NO_BINDERS.data("L", "ℝ → ℝ").hyp(L.Term(f"L = {fn}", L.REL))
    return _statement("value", "singleton", binders, ("{w : ℝ | ∀ u : ℝ, L w ≤ L u} = {", _h(1), "}"), _one(value),
                      "ℝ")


_ARGMIN_HEAD = ("subst h1", "ext w", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "constructor")


@_lean_op("ridge_argmin", ("n", "n"), LANE_TYPED, "ℝ",
          "the minimizer of the ridge loss L(w) = (w − y)² + λw², λ > 0: L(w) − L(w*) = (1 + λ)(w − w*)² with "
          "w* = y/(1 + λ), so the set of minimizers is {w*} (`nlinarith`; the point by `pow_eq_zero_iff`) "
          "(question words: regularization, L=(w−y)²+lambda·w², w_star); refs: y, λ")
def _ridge_argmin(args, value):
    op = "ridge_argmin"
    y, lam = _q(args[0]), _q(args[1])
    if not lam > 0:
        raise LeanOpError("op_arg_type", f"{op}: λ = {lam} is not positive (λ = 0 leaves w* = y, a copy)")
    ws = y / (1 + lam)
    _disagree(op, ws, _guess_scalar(op, value))
    st = _argmin_statement(f"fun w : ℝ => (w - {_arg(args[0])}) ^ 2 + {_s(args[1])} * w ^ 2", value)
    proof = (*_ARGMIN_HEAD, "· intro h2", f"  have h3 := h2 {_par(ws)}",
             f"  have h4 : (w {_minus(ws)}) ^ 2 = 0 := by nlinarith [sq_nonneg (w {_minus(ws)})]",
             "  have h5 := pow_eq_zero_iff two_ne_zero |>.1 h4", "  linarith", "· rintro rfl u",
             f"  nlinarith [sq_nonneg (u {_minus(ws)})]")
    return LeanBuilt(st, proof, uniqueness_proof=_U_ARGMIN)


@_lean_op("soft_threshold_argmin", ("n",) * 4, LANE_TYPED, "ℝ",
          "the minimizer of the lasso loss L(w) = ½(w − z)² + λ|w|, λ > 0: the soft threshold "
          "w* = sgn(z)·max(|z| − λ, 0); each sign case of w and of a competitor u is a square bound (`rcases "
          "le_total`, `abs_of_nonneg`, `abs_of_nonpos`, `nlinarith`) (question words: regularization, "
          "L=1/2(w−z)²+lambda·|w|, w_star); refs: the 1 and 2 of 1/2, z, λ")
def _soft_threshold_argmin(args, value):
    op = "soft_threshold_argmin"
    if _ratio(op, args[0], args[1]) != Fraction(1, 2) or _s(args[0]) != "1":
        raise LeanOpError("op_arg_type", f"{op}: {args[0].text}/{args[1].text} is not the ½ of the loss")
    z, lam = _q(args[2]), _q(args[3])
    if not lam > 0:
        raise LeanOpError("op_arg_type", f"{op}: λ = {lam} is not positive")
    ws = Fraction(0) if abs(z) <= lam else (z - lam if z > 0 else z + lam)
    _disagree(op, ws, _guess_scalar(op, value))
    st = _argmin_statement(f"fun w : ℝ => 1 / 2 * (w - {_arg(args[2])}) ^ 2 + {_s(args[3])} * |w|", value)
    w = _par(ws)
    case = lambda v, h, k: (f"rcases le_total 0 {v} with {h} | {h}",  # noqa: E731 - two sign branches
                            f"· rw [abs_of_nonneg {h}]{k}", "  norm_num" + (f" at {k.split()[-1]}" if k else ""),
                            f"  nlinarith [sq_nonneg ({v} {_minus(ws)})]", f"· rw [abs_of_nonpos {h}]{k}",
                            "  norm_num" + (f" at {k.split()[-1]}" if k else ""), f"  nlinarith [sq_nonneg ({v} {_minus(ws)})]")
    proof = (*_ARGMIN_HEAD, "· intro h2", f"  have h3 := h2 {w}", *("  " + ln for ln in case("w", "h4", " at h3")),
             "· rintro rfl u", *("  " + ln for ln in case("u", "h5", "")))
    return LeanBuilt(st, proof, uniqueness_proof=_U_ARGMIN)
