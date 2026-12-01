"""Lean ops of the synthetic-geometry band 21 (Spec 03, W-G21).

Band 21 asks for one value of a synthetic figure: a directed angle of lines, a
same-side interior angle, a midpoint or radius length, a similarity scale, the
foot of a perpendicular, an Euler-line length, a composite homothety scale, a
mass-point ratio, the image of a point under a quarter turn, a cyclic
quadrilateral angle, a tangent length. Each op states the figure the question
describes with the question's numbers, proves the asked value, and builds one
configuration of the figure for `u` (STYLE §5.4). Every op computes its value
from the question's numbers and refuses a guess that names another value
(`lean_geometry._value_figure` calls `_agree`: `value_disagrees`), so a false
statement never reaches the kernel.

Directed angles of lines (21.1, 21.3, 21.5). A line is a direction vector of
the plane and `angle(l,m)` is the oriented angle from l to m reduced modulo π:
`toIcoMod Real.pi_pos 0 (o.oangle l m).toReal`. The reduction to [0, π) is
what makes it an angle of lines (the two directions of a line differ by π),
and a degree `d` is `d * π / 180` (the hole `?1 * π / 180`). The orientation
`o` is a binder, so a statement holds for both orientations of the plane. The
proofs read each hypothesis as `x = d * π / 180 + z • π` (`toIcoMod_eq_iff`)
and close with an integer they compute; Chasles' relation is
`Orientation.oangle_add`. `u` builds the lines from rotations of `!₂[1, 0]`.

Why the ops take numbers: the questions write `angle(l,m)=120°`,
`OG=101`, `k1=−2/3`, `z=9+10i`, `A=(0,0)`; the transcriber reads the numbers
(`nN`) of every template, so an op that takes numbers serves every template,
and the op line's predicate picks the numbers a wording writes (21.1: the
`mod 180` template writes the modulus first).
"""
from __future__ import annotations

import re
from fractions import Fraction

from olympiad_data.tool_records.ops.lean import LeanOpError, _Hole
from olympiad_data.tool_records.ops.lean_geometry import (
    _E2,
    _NORM_DIST,
    _OPI,
    _exact,
    _groups,
    _have_dist,
    _lines,
    _lit,
    _pa,
    _pos_lengths,
    _pt,
    _s,
    _sv,
    _tangent_secant_pin,
    _value_figure,
)

_E2P = _pa(_E2)
_ORI = f"[Fact (Module.finrank ℝ {_E2P} = 2)] (o : Orientation ℝ {_E2P} (Fin 2))"


def _ind(block: str, n: int = 2) -> str:
    """`block` with every line indented by `n` spaces."""
    return "\n".join(" " * n + ln for ln in block.split("\n"))


def _frac_of(x) -> Fraction:
    v = _exact(x)
    return Fraction(int(v.p), int(v.q))


def _int_text(base: str, c: int) -> str:
    """`base + c` as Lean integer text: `z1 + z2`, `z1 + z2 + 1`, `z1 - z2 - 1`."""
    if c == 0:
        return base
    return f"{base} + {c}" if c > 0 else f"{base} - {-c}"


# ---------------------------------------------------------------- directed angles of lines (21.1, 21.3, 21.5)


def _line(x: str, y: str) -> str:
    """The angle of the lines with directions x and y, in [0, π)."""
    return f"toIcoMod Real.pi_pos 0 (o.oangle {x} {y}).toReal"


def _deg(text: str) -> str:
    return f"{text} * π / 180"


def _line_degrees(op: str, *args) -> list:
    """The degrees of the given line angles; each lies in (0°, 180°), the values a line angle takes besides 0."""
    out = []
    for a in args:
        d = _frac_of(_sv(a))
        if not 0 < d < 180:
            raise LeanOpError("op_arg_type", f"{op}: a line angle of {d}° is not in (0°, 180°)")
        out.append(d)
    return out


def _nz(name: str, vec: str, hyp: str, side: str) -> tuple:
    """`have name : vec ≠ 0` from `hyp : toIcoMod … (o.oangle … …).toReal = d * π / 180` with d > 0: a zero
    vector makes the oriented angle 0 (`side` is `left` or `right`, the place of `vec` in the angle)."""
    return (f"have {name} : {vec} ≠ 0 := by",
            "  intro h0",
            f"  rw [h0, o.oangle_zero_{side}, Real.Angle.toReal_zero, (toIcoMod_eq_self Real.pi_pos).2 "
            f"⟨le_rfl, by simp [Real.pi_pos]⟩] at {hyp}",
            f"  {_OPI}")


# `u` of the line ops: the lines are rotations of v = !₂[1, 0]; `K a b c` states the angle from the line at
# angle a to the line at angle b when c = b − a lies in [0, π).
_LINE_KIT = _lines(
    f"have i1 : Fact (Module.finrank ℝ {_E2P} = 2) := ⟨finrank_euclideanSpace_fin⟩",
    f"obtain ⟨o⟩ : Nonempty (Orientation ℝ {_E2P} (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩",
    f"set v : {_E2} := !₂[1, 0]",
    "have k1 : v ≠ 0 := by",
    "  intro k",
    f"  have k2 := congrArg (fun w : {_E2} => w 0) k",
    "  simp [v] at k2",
    "have K : ∀ a b c : ℝ, b - a = c → 0 ≤ c → c < π → "
    "toIcoMod Real.pi_pos 0 (o.oangle (o.rotation (↑a) v) (o.rotation (↑b) v)).toReal = c := by",
    "  intro a b c k2 k3 k4",
    "  rw [o.oangle_rotation_left (by simpa using k1) (by simpa using k1), o.oangle_rotation_right k1 "
    "(by simpa using k1), o.oangle_self, zero_add, ← Real.Angle.coe_sub, k2, "
    "Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, k4.le⟩, toIcoMod_eq_self]",
    "  exact ⟨k3, by linarith⟩",
)


def _kit_fact(name: str, a: str, b: str, c: str) -> str:
    """`name : toIcoMod … (o.oangle (rot a) (rot b)).toReal = c`; `b − a = c` by `ring`, c in [0, π)."""
    return f"have {name} := K ({a}) ({b}) ({c}) (by ring) (by positivity) (by {_OPI})"


def _cancel_pi(both: str) -> str:
    """The last lines of `u`: `both : v1 * π / 180 = d * π / 180` cancels π."""
    return _lines(f"  have m20 := {both}", "  exact mul_right_cancel₀ Real.pi_ne_zero (by linarith)")


def _register_line_sums() -> None:
    for name, sign, what in (("synth_line_angle_sum", 1, "sum"), ("synth_line_angle_difference", -1, "difference")):

        def build(args, value, sign=sign, name=name):
            a, b = _line_degrees(name, *args)
            total = a + b if sign > 0 else a - b
            ans = total % 180
            c = int((total - ans) / 180)
            op = "+" if sign > 0 else "-"
            sig = (f"{_ORI} (l m n p : {_E2}) (h1 : {_line('l', 'm')} = {_deg(_s(args[0]))}) "
                   f"(h2 : {_line('n', 'p')} = {_deg(_s(args[1]))})")
            goal = (f"toIcoMod Real.pi_pos 0 ((o.oangle l m).toReal {op} (o.oangle n p).toReal) = ",
                    _Hole(1, False), " * π / 180")
            proof = ("obtain ⟨-, z1, h3⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h1",
                     "obtain ⟨-, z2, h4⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h2",
                     "rw [toIcoMod_eq_iff, h3, h4]",
                     f"refine ⟨⟨by positivity, by {_OPI}⟩, {_int_text(f'z1 {op} z2', c)}, ?_⟩",
                     "push_cast [zsmul_eq_mul]",
                     "ring")
            da, db = _deg(_s(args[0])), _deg(_s(args[1]))
            u = _lines("  intro v1 h", _ind(_LINE_KIT),
                       "  " + _kit_fact("m1", "0", da, da), "  " + _kit_fact("m2", "0", db, db),
                       _cancel_pi("(h o _ _ _ _ m1 m2).symm.trans (t o _ _ _ _ m1 m2)"))
            return _groups(sig), goal, ans, proof, u

        _value_figure(name, ("n", "n"), "ℝ",
                      f"the directed angle {what} of two pairs of lines: each angle is an oriented angle of direction "
                      "vectors reduced mod π (`toIcoMod`), and the reduction of the "
                      f"{what} is the given degrees' {what} mod 180 (question words: directed angle {what} x, "
                      "angle(l,m), angle(n,p)); refs: angle(l,m), angle(n,p)")(build)


_register_line_sums()


@_value_figure("synth_line_angle_chain", ("n", "n"), "ℝ",
               "Chasles' relation for directed angles of lines, `Orientation.oangle_add`: angle(PH,t) = angle(PH,l) + "
               "angle(l,t) mod 180 (question words: perpendicular foot H, angle(PH,l), angle(l,t), report "
               "angle(PH,t)); refs: angle(PH,l), angle(l,t)")
def _line_angle_chain(args, value):
    a, b = _line_degrees("line_angle_chain", *args)
    ans = (a + b) % 180
    c = int((a + b - ans) / 180)
    sig = (f"{_ORI} (PH l t : {_E2}) (h1 : {_line('PH', 'l')} = {_deg(_s(args[0]))}) "
           f"(h2 : {_line('l', 't')} = {_deg(_s(args[1]))})")
    proof = (*_nz("h3", "PH", "h1", "left"), *_nz("h4", "l", "h1", "right"), *_nz("h5", "t", "h2", "right"),
             "obtain ⟨-, z1, h6⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h1",
             "obtain ⟨-, z2, h7⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h2",
             "obtain ⟨k, h8⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (show ((o.oangle PH t).toReal : Real.Angle) "
             "= ↑((o.oangle PH l).toReal + (o.oangle l t).toReal) by rw [Real.Angle.coe_add, Real.Angle.coe_toReal, "
             "Real.Angle.coe_toReal, Real.Angle.coe_toReal, o.oangle_add h3 h4 h5])",
             "rw [toIcoMod_eq_iff]",
             f"refine ⟨⟨by positivity, by {_OPI}⟩, {_int_text('z1 + z2 + 2 * k', c)}, ?_⟩",
             "push_cast [zsmul_eq_mul] at h6 h7 ⊢",
             "linear_combination h8 + h6 + h7")
    da, db = _deg(_s(args[0])), _deg(_s(args[1]))
    u = _lines("  intro v1 h", _ind(_LINE_KIT),
               "  " + _kit_fact("m1", "0", da, da), "  " + _kit_fact("m2", da, f"{da} + {db}", db),
               _cancel_pi("(h o _ _ _ m1 m2).symm.trans (t o _ _ _ m1 m2)"))
    return _groups(sig), (f"{_line('PH', 't')} = ", _Hole(1, False), " * π / 180"), ans, proof, u


@_value_figure("synth_parallel_equal_angles", ("n",), "ℝ",
               "two lines that make equal directed angles with a transversal are parallel (`2 • ∡(l,m) = 0`, from "
               "Chasles' relation `Orientation.oangle_add`), and the same-side interior angle angle(t,m) is 180° "
               "minus the given angle (question words: angle(l,t)=angle(m,t), prove l parallel m, same-side "
               "interior angle 180-theta); refs: the given angle")
def _parallel_equal_angles(args, value):
    (a,) = _line_degrees("parallel_equal_angles", *args)
    ans = 180 - a
    d = _deg(_s(args[0]))
    sig = f"{_ORI} (l m t : {_E2}) (h1 : {_line('l', 't')} = {d}) (h2 : {_line('m', 't')} = {d})"
    goal = ("(2 : ℤ) • o.oangle l m = 0 ∧ ", f"{_line('t', 'm')} = ", _Hole(1, False), " * π / 180")
    proof = (*_nz("h3", "l", "h1", "left"), *_nz("h4", "t", "h1", "right"), *_nz("h5", "m", "h2", "left"),
             "obtain ⟨-, z1, h6⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h1",
             "obtain ⟨-, z2, h7⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h2",
             "obtain ⟨k, h8⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (show ((o.oangle t m).toReal : Real.Angle) "
             "= ↑(-(o.oangle m t).toReal) by rw [Real.Angle.coe_neg, Real.Angle.coe_toReal, Real.Angle.coe_toReal, "
             "o.oangle_rev])",
             f"have h9 : (o.oangle t m).toReal = {_lit(ans)} * π / 180 + ((2 * k - z2 - 1 : ℤ) : ℝ) * π := by",
             "  push_cast [zsmul_eq_mul] at h7 ⊢",
             "  linear_combination h8 - h7",
             "refine ⟨?_, ?_⟩",
             "· rw [← o.oangle_add h3 h4 h5, ← Real.Angle.coe_toReal (o.oangle l t), ← Real.Angle.coe_toReal "
             "(o.oangle t m), h6, h9, ← Real.Angle.coe_add, ← Real.Angle.coe_zsmul, Real.Angle.coe_eq_zero_iff]",
             "  exact ⟨z1 + 2 * k - z2, by push_cast [zsmul_eq_mul]; ring⟩",
             "· rw [toIcoMod_eq_iff, h9]",
             f"  exact ⟨⟨by positivity, by {_OPI}⟩, 2 * k - z2 - 1, by push_cast [zsmul_eq_mul]; ring⟩")
    u = _lines("  intro v1 h", _ind(_LINE_KIT), "  " + _kit_fact("m1", "0", d, d),
               _cancel_pi("(h o _ _ _ m1 m1).2.symm.trans (t o _ _ _ m1 m1).2"))
    return _groups(sig), goal, ans, proof, u


@_value_figure("synth_parallel_supplement", ("n",), "ℝ",
               "through P the line m parallel to l (`2 • ∡(l,m) = 0`, m ≠ 0) makes with the transversal t the "
               "same-side interior angle angle(t,m) = 180° − angle(l,t) (question words: construct through P a line "
               "m parallel to l, angle(l,t), the same-side interior angle); refs: angle(l,t)")
def _parallel_supplement(args, value):
    (a,) = _line_degrees("parallel_supplement", *args)
    ans = 180 - a
    d = _deg(_s(args[0]))
    sig = f"{_ORI} (l m t : {_E2}) (h1 : m ≠ 0) (h2 : (2 : ℤ) • o.oangle l m = 0) (h3 : {_line('l', 't')} = {d})"
    rev = ("o.oangle_rev", "Real.Angle.coe_neg")
    proof = (*_nz("h4", "l", "h3", "left"), *_nz("h5", "t", "h3", "right"),
             "obtain ⟨-, z1, h6⟩ := (toIcoMod_eq_iff Real.pi_pos).1 h3",
             "rw [toIcoMod_eq_iff]",
             "rcases Real.Angle.two_zsmul_eq_zero_iff.1 h2 with h7 | h7",
             "· obtain ⟨k, h8⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (show ((o.oangle t m).toReal : "
             "Real.Angle) = ↑(-(o.oangle l t).toReal) by rw [Real.Angle.coe_toReal, Real.Angle.coe_neg, "
             f"Real.Angle.coe_toReal, ← o.oangle_add h5 h4 h1, h7, add_zero, {rev[0]}])",
             f"  refine ⟨⟨by positivity, by {_OPI}⟩, 2 * k - z1 - 1, ?_⟩",
             "  push_cast [zsmul_eq_mul] at h6 ⊢",
             "  linear_combination h8 - h6",
             "· obtain ⟨k, h8⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 (show ((o.oangle t m).toReal : "
             "Real.Angle) = ↑(-(o.oangle l t).toReal + π) by rw [Real.Angle.coe_toReal, Real.Angle.coe_add, "
             f"Real.Angle.coe_neg, Real.Angle.coe_toReal, ← o.oangle_add h5 h4 h1, h7, {rev[0]}])",
             f"  refine ⟨⟨by positivity, by {_OPI}⟩, 2 * k - z1, ?_⟩",
             "  push_cast [zsmul_eq_mul] at h6 ⊢",
             "  linear_combination h8 - h6")
    rot0 = "o.rotation (↑(0 : ℝ)) v"
    u = _lines("  intro v1 h", _ind(_LINE_KIT),
               f"  have m1 : {rot0} ≠ 0 := by simpa using k1",
               f"  have m2 : (2 : ℤ) • o.oangle ({rot0}) ({rot0}) = 0 := by rw [o.oangle_self, smul_zero]",
               "  " + _kit_fact("m3", "0", d, d),
               _cancel_pi("(h o _ _ _ m1 m2 m3).symm.trans (t o _ _ _ m1 m2 m3)"))
    return _groups(sig), (f"{_line('t', 'm')} = ", _Hole(1, False), " * π / 180"), ans, proof, u


# ---------------------------------------------------------------- witness points and circles (21.4)


@_value_figure("synth_midpoint_half", ("n",), "ℝ",
               "the midpoint X of AB is at distance AB/2 from A, `dist_left_midpoint` (question words: construct "
               "midpoint X of AB, report AX=AB/2); refs: AB")
def _midpoint_half(args, value):
    d = _sv(args[0])
    _pos_lengths("midpoint_half", d)
    sig = f"(A B : {_E2}) (h1 : dist A B = {_s(args[0])})"
    proof = ("rw [dist_left_midpoint, h1]", "norm_num")
    u = _lines("  intro v1 h", _have_dist("k1", "0", _pt(d, 0), d),
               "  exact (h _ _ k1).symm.trans (t _ _ k1)")
    return _groups(sig), ("dist A (midpoint ℝ A B) = ", _Hole(1, False)), d / 2, proof, u


@_value_figure("synth_diameter_radius", ("n",), "ℝ",
               "a circle with diameter AB has radius AB/2, `Sphere.IsDiameter.dist_left_right` (question words: a "
               "point on the circle, its radius R=diameter/2, the diameter); refs: the diameter")
def _diameter_radius(args, value):
    d = _sv(args[0])
    _pos_lengths("diameter_radius", d)
    sig = (f"(s : EuclideanGeometry.Sphere {_E2P}) (A B : {_E2}) (h1 : s.IsDiameter A B) "
           f"(h2 : dist A B = {_s(args[0])})")
    proof = ("have h3 := h1.dist_left_right", "rw [h2] at h3", "linarith")
    B = _pt(d, 0)
    s = f"(EuclideanGeometry.Sphere.mk (midpoint ℝ (0 : {_E2}) {B}) ({_lit(d / 2)} : ℝ))"
    u = _lines("  intro v1 h",
               f"  have k1 : {s}.IsDiameter 0 {B} := by",
               "    refine EuclideanGeometry.Sphere.isDiameter_iff_left_mem_and_midpoint_eq_center.2 ⟨?_, rfl⟩",
               "    rw [EuclideanGeometry.mem_sphere]",
               f"    show dist (0 : {_E2}) (midpoint ℝ (0 : {_E2}) {B}) = ({_lit(d / 2)} : ℝ)",
               "    rw [dist_left_midpoint]",
               f"    {_NORM_DIST}",
               _have_dist("k2", "0", B, d),
               "  exact (h _ _ _ k1 k2).symm.trans (t _ _ _ k1 k2)")
    return _groups(sig), ("s.radius = ", _Hole(1, False)), d / 2, proof, u


# ---------------------------------------------------------------- similarity scale (21.6)


@_value_figure("synth_similarity_scale", ("n", "n"), "ℝ",
               "a similarity f with ratio k (`dist (f x) (f y) = k * dist x y`) that sends A to C and B to D has "
               "k = CD/AB (question words: spiral similarity scale, corresponding segments AB, CD); refs: AB, CD")
def _similarity_scale(args, value):
    p, q = _sv(args[0]), _sv(args[1])
    _pos_lengths("similarity_scale", p, q)
    k = q / p
    sig = (f"(f : {_E2} → {_E2}) (k : ℝ) (A B C D : {_E2}) (h1 : ∀ x y : {_E2}, dist (f x) (f y) = k * dist x y) "
           f"(h2 : f A = C) (h3 : f B = D) (h4 : dist A B = {_s(args[0])}) (h5 : dist C D = {_s(args[1])})")
    proof = ("have h6 := h1 A B", "rw [h2, h3, h4, h5] at h6", "linarith")
    K = _lit(k)
    u = _lines("  intro v1 h",
               f"  have k1 : ∀ x y : {_E2}, dist (({K} : ℝ) • x) (({K} : ℝ) • y) = {_pa(K)} * dist x y := by",
               "    intro x y",
               "    rw [dist_smul₀, Real.norm_of_nonneg (by norm_num)]",
               f"  have k2 : dist (0 : {_E2}) (EuclideanSpace.single 0 {_lit(p)}) = {_lit(p)} := by simp",
               f"  have k3 : dist (({K} : ℝ) • (0 : {_E2})) (({K} : ℝ) • EuclideanSpace.single 0 {_lit(p)}) = "
               f"{_lit(q)} := by",
               "    rw [k1, k2]",
               "    norm_num",
               "  exact (h _ _ _ _ _ _ k1 rfl rfl k2 k3).symm.trans (t _ _ _ _ _ _ k1 rfl rfl k2 k3)")
    return _groups(sig), ("k = ", _Hole(1, False)), k, proof, u


# ---------------------------------------------------------------- the foot of a perpendicular (21.8)


@_value_figure("synth_perpendicular_foot", ("n", "n", "n", "n", "n", "n"), "ℝ ; ℝ",
               "the foot X of the perpendicular from P to line BC is the orthogonal projection "
               "`EuclideanGeometry.orthogonalProjection line[ℝ, B, C] P`: X lies on BC and P − X is orthogonal to "
               "C − B (`coe_orthogonalProjection_eq_iff_mem`) (question words: pedal feet, project P onto BC, foot "
               "X); refs: B, C, P")
def _perpendicular_foot(args, value):
    bx, by, cx, cy, px, py = (_sv(x) for x in args)
    dx, dy = cx - bx, cy - by
    n2 = dx * dx + dy * dy
    if n2 == 0:
        raise LeanOpError("op_arg_type", "synth_perpendicular_foot: B = C spans no line")
    tau = ((px - bx) * dx + (py - by) * dy) / n2
    fx, fy = bx + tau * dx, by + tau * dy
    B, C, P = (f"!₂[{_s(args[i])}, {_s(args[i + 1])}]" for i in (0, 2, 4))
    lhs = f"(EuclideanGeometry.orthogonalProjection line[ℝ, ({B} : {_E2}), {C}] {P} : {_E2}) = "
    proof = ("rw [EuclideanGeometry.coe_orthogonalProjection_eq_iff_mem, direction_affineSpan, vectorSpan_pair, "
             "Submodule.mem_orthogonal_singleton_iff_inner_right]",
             "refine ⟨?_, ?_⟩",
             f"· convert AffineMap.lineMap_mem_affineSpan_pair ({_lit(tau)} : ℝ) ({B} : {_E2}) {C} using 1",
             "  ext i",
             "  fin_cases i <;> norm_num [AffineMap.lineMap_apply]",
             "· norm_num [PiLp.inner_apply, Fin.sum_univ_two]")
    u = _lines("  intro v1 v2 h",
               "  have k1 := h.symm.trans t",
               f"  exact ⟨by simpa using congrArg (fun w : {_E2} => w 0) k1, by simpa using congrArg (fun w : {_E2} => w 1) k1⟩")
    return (), (lhs, "!₂[", _Hole(1, False), ", ", _Hole(2, False), "]"), [fx, fy], proof, u


# ---------------------------------------------------------------- the Euler line and the nine-point circle (21.9)
#
# `u` of the Euler-line ops: the right triangle with legs 6c and 8c at the origin. Its circumcenter is the
# midpoint (3c, 4c) of the hypotenuse (`eq_circumcenter_of_dist_eq`, R = 5c), its centroid (2c, 8c/3), its
# orthocenter the right-angle vertex (`orthocenter_eq_smul_vsub_vadd_circumcenter`), so OG = 5c/3, OH = 5c.

_TRI = f"Affine.Triangle ℝ {_E2P}"
_OG = "dist T.circumcenter (Finset.univ.centroid ℝ T.points)"
_OH = "dist T.circumcenter T.orthocenter"


def _euler_kit(c) -> str:
    A, B, C = _pt(0, 0), _pt(6 * c, 0), _pt(0, 8 * c)
    return _lines(
        f"  have w1 : AffineIndependent ℝ ![({A} : {_E2}), {B}, {C}] := by",
        f"    rw [affineIndependent_iff_not_collinear_set, collinear_iff_of_mem (p₀ := ({A} : {_E2})) (by simp)]",
        "    rintro ⟨w, hw⟩",
        f"    obtain ⟨r1, hr1⟩ := hw {B} (by simp)",
        f"    obtain ⟨r2, hr2⟩ := hw {C} (by simp)",
        f"    have e1 := congrArg (fun z : {_E2} => z 0) hr1",
        f"    have e2 := congrArg (fun z : {_E2} => z 1) hr1",
        f"    have e3 := congrArg (fun z : {_E2} => z 0) hr2",
        f"    have e4 := congrArg (fun z : {_E2} => z 1) hr2",
        "    simp at e1 e2 e3 e4",
        "    rcases e2 with e2 | e2 <;> simp_all",
        f"  set T : {_TRI} := ⟨_, w1⟩",
        f"  have w2 : T.circumcenter = {_pt(3 * c, 4 * c)} := by",
        f"    refine (T.eq_circumcenter_of_dist_eq (r := {_lit(5 * c)}) ?_ ?_).symm",
        "    · rw [(w1.affineSpan_eq_top_iff_card_eq_finrank_add_one).2 (by simp)]",
        "      exact AffineSubspace.mem_top _ _ _",
        "    · intro i",
        f"      fin_cases i <;> {_NORM_DIST.replace('norm_num [', 'norm_num [T, ')}",
        f"  have w3 : Finset.univ.centroid ℝ T.points = {_pt(2 * c, 8 * c / 3)} := by",
        "    ext i",
        "    fin_cases i <;> simp [T, Finset.centerMass, Fin.sum_univ_three] <;> norm_num",
        f"  have w4 : T.orthocenter = {_pt(0, 0)} := by",
        "    rw [Affine.Triangle.orthocenter_eq_smul_vsub_vadd_circumcenter, w2, w3]",
        "    ext i",
        "    fin_cases i <;> simp <;> norm_num")


def _euler_use(fact: str, given, hyp: str) -> str:
    """`u`'s fact `w5 : fact = given` at the witness triangle and the closing step."""
    return _lines(f"  have w5 : {fact} = {_lit(given)} := by",
                  f"    rw [{hyp}]",
                  f"    {_NORM_DIST}",
                  "  exact (h T w5).symm.trans (t T w5)")


@_value_figure("synth_euler_oh_from_og", ("n",), "ℝ",
               "the orthocenter is `3 • (G − O) + O` (`Affine.Triangle.orthocenter_eq_smul_vsub_vadd_circumcenter`), "
               "so OH = 3·OG (question words: Euler line, OG, find OH); refs: OG")
def _euler_oh_from_og(args, value):
    g = _sv(args[0])
    _pos_lengths("euler_oh_from_og", g)
    sig = f"(T : {_TRI}) (h1 : {_OG} = {_s(args[0])})"
    proof = ("rw [Affine.Triangle.orthocenter_eq_smul_vsub_vadd_circumcenter, dist_comm, dist_vadd_left, norm_smul, "
             "← dist_eq_norm_vsub', h1]", "norm_num")
    u = _lines("  intro v1 h", _euler_kit(3 * g / 5), _euler_use(_OG, g, "w2, w3"))
    return _groups(sig), (f"{_OH} = ", _Hole(1, False)), 3 * g, proof, u


@_value_figure("synth_euler_gh_from_og", ("n",), "ℝ",
               "H − G = 2 • (G − O) from `orthocenter_eq_smul_vsub_vadd_circumcenter`, so GH = 2·OG (question words: "
               "Euler-line centroid ratio, OG, find GH); refs: OG")
def _euler_gh_from_og(args, value):
    g = _sv(args[0])
    _pos_lengths("euler_gh_from_og", g)
    sig = f"(T : {_TRI}) (h1 : {_OG} = {_s(args[0])})"
    proof = (f"have h2 : ∀ x y : {_E2}, (3 : ℝ) • (x -ᵥ y) + (y -ᵥ x) = (2 : ℝ) • (x -ᵥ y) := fun (x y : {_E2}) => by",
             "  rw [← neg_vsub_eq_vsub_rev]",
             "  module",
             "rw [Affine.Triangle.orthocenter_eq_smul_vsub_vadd_circumcenter, dist_comm, dist_eq_norm_vsub, "
             "vadd_vsub_assoc, h2, norm_smul, ← dist_eq_norm_vsub, dist_comm, h1]",
             "norm_num")
    u = _lines("  intro v1 h", _euler_kit(3 * g / 5), _euler_use(_OG, g, "w2, w3"))
    return (_groups(sig), ("dist (Finset.univ.centroid ℝ T.points) T.orthocenter = ", _Hole(1, False)), 2 * g,
            proof, u)


@_value_figure("synth_nine_point_radius", ("n",), "ℝ",
               "the nine-point circle of a triangle has half the circumradius, `Affine.Simplex.ninePointCircle_radius` "
               "(question words: nine-point circle radius, circumradius R); refs: R")
def _nine_point_radius(args, value):
    r = _sv(args[0])
    _pos_lengths("nine_point_radius", r)
    sig = f"(T : {_TRI}) (h1 : T.circumradius = {_s(args[0])})"
    proof = ("rw [Affine.Simplex.ninePointCircle_radius, h1]", "norm_num")
    u = _lines("  intro v1 h", _euler_kit(r / 5),
               f"  have w5 : T.circumradius = {_lit(r)} := by",
               "    rw [← T.dist_circumcenter_eq_circumradius 0, w2]",
               f"    {_NORM_DIST.replace('norm_num [', 'norm_num [T, ')}",
               "  exact (h T w5).symm.trans (t T w5)")
    return _groups(sig), ("T.ninePointCircle.radius = ", _Hole(1, False)), r / 2, proof, u


@_value_figure("synth_euler_on_from_oh", ("n",), "ℝ",
               "N, the midpoint of OH on the Euler line, is at distance OH/2 from O, `dist_left_midpoint` (question "
               "words: Euler-line midpoint distance ON, OH); refs: OH")
def _euler_on_from_oh(args, value):
    h = _sv(args[0])
    _pos_lengths("euler_on_from_oh", h)
    sig = f"(T : {_TRI}) (h1 : {_OH} = {_s(args[0])})"
    proof = ("rw [dist_left_midpoint, h1]", "norm_num")
    u = _lines("  intro v1 h", _euler_kit(h / 5), _euler_use(_OH, h, "w2, w4"))
    return (_groups(sig), ("dist T.circumcenter (midpoint ℝ T.circumcenter T.orthocenter) = ", _Hole(1, False)),
            h / 2, proof, u)


# ---------------------------------------------------------------- tangent from a secant (21.3)


@_value_figure("synth_tangent_length_from_secant", ("n", "n"), "ℝ",
               "tangent-secant: PA² = PB·PC for the tangent PA and the secant PBC, "
               "`Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant`, and PA ≥ 0 (question words: PA tangent, the "
               "secant boundary, tangent-secant power, PB, PC); refs: PB, PC")
def _tangent_length_from_secant(args, value):
    b, c = _sv(args[0]), _sv(args[1])
    _pos_lengths("tangent_length_from_secant", b, c)
    a = _exact(_sympy_sqrt(b * c))
    if not a.is_Rational:
        raise LeanOpError("op_arg_type", "synth_tangent_length_from_secant: PB·PC is not a square; u puts A at a rational point")
    sig = (f"(s : EuclideanGeometry.Sphere {_E2P}) (P A B C : {_E2}) (h1 : B ∈ s) (h2 : C ∈ s) "
           f"(h3 : P ∈ line[ℝ, B, C]) (h4 : s.IsTangentAt A line[ℝ, P, A]) (h5 : dist P B = {_s(args[0])}) "
           f"(h6 : dist P C = {_s(args[1])})")
    proof = ("have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4",
             "rw [h5, h6] at h7", "nlinarith [dist_nonneg (x := P) (y := A)]")
    u = _tangent_secant_pin(a, b, c, "  exact (h _ _ _ _ _ h1 h2 h3 h4 h6 h8).symm.trans (t _ _ _ _ _ h1 h2 h3 h4 h6 h8)")
    return _groups(sig), ("dist P A = ", _Hole(1, False)), a, proof, u


def _sympy_sqrt(x):
    from olympiad_data.tool_records.ops.lean_geometry import _sympy
    return _sympy().sqrt(x)


# ---------------------------------------------------------------- composite homothety (21.12)
#
# A scale k is written as the question writes it: an integer (`2`, `-1`) or a fraction (`3 / 2`, `-99 / 100`);
# the op name says which (`i` or `f`) for k1 then k2, so each op takes the numbers that form write.

_SCALE_FORMS = {"i": 1, "f": 2}


def _scale(form: str, nums: list) -> tuple:
    """(Lean text, value) of a scale written as an integer (one number) or a fraction (two numbers)."""
    if form == "i":
        return _s(nums[0]), _sv(nums[0])
    if nums[1].negative:
        raise LeanOpError("op_arg_type", "a fraction's denominator carries no sign")
    den = _sv(nums[1])
    if den == 0:
        raise LeanOpError("op_arg_type", "a scale with denominator 0")
    return f"{_s(nums[0])} / {_s(nums[1])}", _sv(nums[0]) / den


def _register_homothety() -> None:
    for f1 in _SCALE_FORMS:
        for f2 in _SCALE_FORMS:
            n1, n2 = _SCALE_FORMS[f1], _SCALE_FORMS[f2]
            name = f"synth_homothety_{f1}{f2}"

            def build(args, value, f1=f1, f2=f2, n1=n1):
                (t1, k1), (t2, k2) = _scale(f1, list(args[:n1])), _scale(f2, list(args[n1:]))
                if k1 == 0 or k2 == 0:
                    raise LeanOpError("op_arg_type", "a homothety of scale 0 is no homothety")
                k = k1 * k2
                sig = f"(p q : {_E2})"
                goal = (f"((AffineMap.homothety q ({t2} : ℝ)).comp (AffineMap.homothety p ({t1} : ℝ))).linear = (",
                        _Hole(1, False), " : ℝ) • LinearMap.id")
                proof = ("rw [AffineMap.comp_linear, AffineMap.homothety_linear, AffineMap.homothety_linear, "
                         "LinearMap.smul_comp, LinearMap.comp_smul, LinearMap.id_comp, smul_smul]",
                         "norm_num")
                u = _lines("  intro v1 h",
                           f"  have k1 := congrArg (fun f : {_E2} →ₗ[ℝ] {_E2} => f !₂[1, 0] 0) ((h 0 0).symm.trans (t 0 0))",
                           "  simpa using k1")
                return _groups(sig), goal, k, proof, u

            _value_figure(name, ("n",) * (n1 + n2), "ℝ",
                          "the linear part of a homothety of scale k is `k • LinearMap.id` "
                          "(`AffineMap.homothety_linear`), so the composite of scales k1 then k2 has scale k1·k2, "
                          "whatever the centers (question words: composite homothety scale, k1, k2); refs: k1, k2")(build)


_register_homothety()


# ---------------------------------------------------------------- mass points (21.13)


@_value_figure("synth_mass_point_ratio", ("n", "n", "n"), "ℝ",
               "masses a, b, c at A, B, C balance at P with (a + b + c)·P = a·A + b·B + c·C; the masses at B, C "
               "balance at D on BC with (b + c)·D = b·B + c·C, so P − A = ((b + c)/a)·(D − P) and AP/PD = (b + c)/a "
               "(question words: mass points, masses A:B:C, AP/PD); refs: the three masses")
def _mass_point_ratio(args, value):
    a, b, c = (_sv(x) for x in args)
    _pos_lengths("mass_point_ratio", a, b, c)
    ta, tb, tc = (_s(x) for x in args)
    sig = (f"(A B C P D : {_E2}) (h1 : (({ta} : ℝ) + {tb} + {tc}) • P = ({ta} : ℝ) • A + ({tb} : ℝ) • B + "
           f"({tc} : ℝ) • C) (h2 : (({tb} : ℝ) + {tc}) • D = ({tb} : ℝ) • B + ({tc} : ℝ) • C)")
    m = a + b + c
    r = (b + c) / a  # P − A = r • (D − P): (1/a)·h1 − (1/a)·h2 is that equation times m/a
    proof = ("rw [vsub_eq_sub, vsub_eq_sub]",
             "linear_combination (norm := module) " + ("h1 - h2" if a == 1 else
                                                         f"({_lit(1 / a)} : ℝ) • h1 - ({_lit(1 / a)} : ℝ) • h2"))
    # u: A = (0, 1), B = (0, 0), C = (1, 0); P and D at their balance points.
    P = _pt(c / m, a / m)
    D = _pt(c / (b + c), 0)
    u = _lines("  intro v1 h",
               f"  have k1 : (({ta} : ℝ) + {tb} + {tc}) • ({P} : {_E2}) = ({ta} : ℝ) • ({_pt(0, 1)} : {_E2}) + "
               f"({tb} : ℝ) • ({_pt(0, 0)} : {_E2}) + ({tc} : ℝ) • ({_pt(1, 0)} : {_E2}) := by",
               "    ext i",
               "    fin_cases i <;> norm_num",
               f"  have k2 : (({tb} : ℝ) + {tc}) • ({D} : {_E2}) = ({tb} : ℝ) • ({_pt(0, 0)} : {_E2}) + "
               f"({tc} : ℝ) • ({_pt(1, 0)} : {_E2}) := by",
               "    ext i",
               "    fin_cases i <;> norm_num",
               "  have k3 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) ((h _ _ _ _ _ k1 k2).symm.trans "
               "(t _ _ _ _ _ k1 k2))",
               "  norm_num at k3",
               "  linarith")
    return _groups(sig), ("P -ᵥ A = (", _Hole(1, False), " : ℝ) • (D -ᵥ P)"), r, proof, u


# ---------------------------------------------------------------- the complex plane (21.14)


@_value_figure("synth_quarter_turn", ("n", "n"), "ℝ ; ℝ",
               "multiplying z = x + y·i by i is the quarter turn i·z = −y + x·i, read off with `Complex.mul_re`, "
               "`Complex.mul_im` (question words: rotate z by multiplying by i, z=x+yi); refs: x, y")
def _quarter_turn(args, value):
    x, y = _sv(args[0]), _sv(args[1])
    sig = f"(z : ℂ) (h1 : z = {_s(args[0])} + {_s(args[1])} * Complex.I)"
    proof = ("rw [h1]", "constructor <;> simp")
    u = _lines("  intro v1 v2 h",
               "  have k1 := h _ rfl",
               "  have k2 := t _ rfl",
               "  exact ⟨k1.1.symm.trans k2.1, k1.2.symm.trans k2.2⟩")
    return (_groups(sig), ("(Complex.I * z).re = ", _Hole(1, False), " ∧ (Complex.I * z).im = ", _Hole(2, False)),
            [-y, x], proof, u)


# ---------------------------------------------------------------- incenter and excenters (21.10)
#
# Mathlib's incenter bisects the oriented angles at the vertices (`Affine.Triangle.oangle_incenter_eq`), and
# the incenter lies on the same side of each side line as the opposite vertex
# (`Affine.Simplex.sSameSide_incenter_point`). Chasles' relation at B and C and the two angle sums (triangle
# ABC and triangle BIC) give `2 • ∡BIC = ∡BAC + π`; equal signs pick the half: ∠BIC = 90° + ∠BAC/2. The
# halving step is the lemma `_HALF` states for any two oriented angles.

_HALF_STMT = ("∀ ψ α : Real.Angle, (2 : ℤ) • ψ = α + ↑π → ψ.sign = α.sign → α.sign ≠ 0 → "
              "|ψ.toReal| = |α.toReal| / 2 + π / 2")
_HALF_OPP_STMT = ("∀ ψ α : Real.Angle, (2 : ℤ) • ψ = α + ↑π → ψ.sign = -α.sign → α.sign ≠ 0 → "
                  "|ψ.toReal| = π / 2 - |α.toReal| / 2")


def _half_lemma(name: str) -> tuple:
    """`have name : _HALF_STMT`: from `2 • ψ = α + π` and equal signs, |ψ| = |α|/2 + π/2 (ψ is the half of
    α + π whose sign is α's; the other half, + π, has the other sign)."""
    return (f"have {name} : {_HALF_STMT} := by",
            "  intro ψ α k1 k2 k3",
            "  have k4 := Real.Angle.toReal_le_pi α",
            "  have k5 := Real.Angle.neg_pi_lt_toReal α",
            "  have k6 : α.toReal ≠ 0 := fun (k7 : α.toReal = 0) => k3 (by rw [← Real.Angle.coe_toReal α, k7]; simp)",
            "  have k7 : α.toReal ≠ π := fun (k8 : α.toReal = π) => k3 (by rw [← Real.Angle.coe_toReal α, k8]; simp)",
            "  rw [← Real.Angle.coe_toReal α, ← Real.Angle.coe_add, show α.toReal + π = (2 : ℤ) • ((α.toReal + π) / 2) "
            "by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at k1",
            "  rcases Real.Angle.two_zsmul_eq_iff.1 k1 with k8 | k8",
            "  · rcases lt_or_gt_of_ne k6 with k9 | k9",
            "    · have k10 : ψ.sign = 1 := by",
            "        rw [k8]",
            "        apply Real.Angle.toReal_mem_Ioo_iff_sign_pos.1",
            "        rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩]",
            "        exact ⟨by linarith, by linarith⟩",
            "      rw [k10, Real.Angle.toReal_neg_iff_sign_neg.1 k9] at k2",
            "      exact absurd k2 (by decide +kernel)",
            "    · rw [k8, Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩, abs_of_pos (by linarith), "
            "abs_of_pos k9]",
            "      ring",
            "  · rw [← Real.Angle.coe_add, show (α.toReal + π) / 2 + π = (α.toReal - π) / 2 + 2 * π by ring, "
            "Real.Angle.coe_add, Real.Angle.coe_two_pi, add_zero] at k8",
            "    rcases lt_or_gt_of_ne k6 with k9 | k9",
            "    · rw [k8, Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩, abs_of_neg (by linarith), "
            "abs_of_neg k9]",
            "      ring",
            "    · have k10 : ψ.sign = -1 := by",
            "        rw [k8]",
            "        apply Real.Angle.toReal_neg_iff_sign_neg.1",
            "        rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩]",
            "        linarith [lt_of_le_of_ne k4 k7]",
            "      rw [k10, Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 ⟨k9, lt_of_le_of_ne k4 k7⟩] at k2",
            "      exact absurd k2 (by decide +kernel)")


def _half_opp_lemma(name: str) -> tuple:
    """`have name : _HALF_OPP_STMT`: from `2 • ψ = α + π` and opposite signs, |ψ| = π/2 − |α|/2 (ψ is the half
    of α + π whose sign is not α's)."""
    return (f"have {name} : {_HALF_OPP_STMT} := by",
            "  intro ψ α k1 k2 k3",
            "  have k4 := Real.Angle.toReal_le_pi α",
            "  have k5 := Real.Angle.neg_pi_lt_toReal α",
            "  have k6 : α.toReal ≠ 0 := fun (k7 : α.toReal = 0) => k3 (by rw [← Real.Angle.coe_toReal α, k7]; simp)",
            "  have k7 : α.toReal ≠ π := fun (k8 : α.toReal = π) => k3 (by rw [← Real.Angle.coe_toReal α, k8]; simp)",
            "  rw [← Real.Angle.coe_toReal α, ← Real.Angle.coe_add, show α.toReal + π = (2 : ℤ) • ((α.toReal + π) / 2) "
            "by simp only [zsmul_eq_mul]; push_cast; ring, Real.Angle.coe_zsmul] at k1",
            "  rcases Real.Angle.two_zsmul_eq_iff.1 k1 with k8 | k8",
            "  · rcases lt_or_gt_of_ne k6 with k9 | k9",
            "    · rw [k8, Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩, abs_of_pos (by linarith), "
            "abs_of_neg k9]",
            "      ring",
            "    · have k10 : ψ.sign = 1 := by",
            "        rw [k8]",
            "        apply Real.Angle.toReal_mem_Ioo_iff_sign_pos.1",
            "        rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩]",
            "        exact ⟨by linarith, by linarith [lt_of_le_of_ne k4 k7]⟩",
            "      rw [k10, Real.Angle.toReal_mem_Ioo_iff_sign_pos.1 ⟨k9, lt_of_le_of_ne k4 k7⟩] at k2",
            "      exact absurd k2 (by decide +kernel)",
            "  · rw [← Real.Angle.coe_add, show (α.toReal + π) / 2 + π = (α.toReal - π) / 2 + 2 * π by ring, "
            "Real.Angle.coe_add, Real.Angle.coe_two_pi, add_zero] at k8",
            "    rcases lt_or_gt_of_ne k6 with k9 | k9",
            "    · have k10 : ψ.sign = -1 := by",
            "        rw [k8]",
            "        apply Real.Angle.toReal_neg_iff_sign_neg.1",
            "        rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩]",
            "        linarith",
            "      rw [k10, Real.Angle.toReal_neg_iff_sign_neg.1 k9] at k2",
            "      exact absurd k2 (by decide +kernel)",
            "    · rw [k8, Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, by linarith⟩, abs_of_neg (by linarith "
            "[lt_of_le_of_ne k4 k7]), abs_of_pos k9]",
            "      ring")


_TP = ["T.points 0", "T.points 1", "T.points 2"]
_ORIENT_LINES = (f"have i1 : Fact (Module.finrank ℝ {_E2P} = 2) := ⟨finrank_euclideanSpace_fin⟩",
                 f"letI : Module.Oriented ℝ {_E2P} (Fin 2) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩")


def _face_mem(i: int) -> str:
    """`T.points i ∈ affineSpan ℝ (Set.range (T.faceOpposite 0).points)` for i = 1, 2 (the side BC)."""
    return f"(mem_affineSpan ℝ (by rw [Affine.Simplex.range_faceOpposite_points]; exact ⟨{i}, by decide +kernel, rfl⟩))"


def _apex_sign(deg: str) -> tuple:
    """`h13 : (∡ B A C).sign ≠ 0` from `h1 : ∠ B A C = d * π / 180`, 0 < d < 180 (sign 0 makes ∡BAC 0 or π)."""
    return ("have h13 : (∡ (T.points 1) (T.points 0) (T.points 2)).sign ≠ 0 := by",
            "  intro h14",
            "  rcases Real.Angle.sign_eq_zero_iff.1 h14 with h15 | h15",
            "  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h15, Real.Angle.toReal_zero, abs_zero] "
            "at h1",
            f"    {_OPI}",
            "  · rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h15, Real.Angle.toReal_pi, "
            "abs_of_pos Real.pi_pos] at h1",
            f"    {_OPI}")


def _triangle_u(deg: str) -> str:
    """`u` of a triangle op: the triangle with ∠A = d° and base angles (180° − d)/2 (W-G9's
    `_TRIANGLE_BY_ANGLES`), its points as `T`, and `k6 : ∠ (T.points 1) (T.points 0) (T.points 2) = d°`."""
    from olympiad_data.tool_records.ops.lean_geometry import _TRIANGLE_BY_ANGLES
    return _lines(
        "  intro v1 h",
        _TRIANGLE_BY_ANGLES,
        f"  obtain ⟨A, B, C, k1, k2, -, k4, -⟩ := h1 ({deg}) ((π - {deg}) / 2) 1 (by positivity) (by {_OPI}) "
        f"(by {_OPI}) one_pos",
        f"  have k5 : AffineIndependent ℝ ![A, B, C] := by",
        "    rw [affineIndependent_iff_not_collinear_set, Set.insert_comm, "
        "EuclideanGeometry.collinear_iff_eq_or_eq_or_angle_eq_zero_or_angle_eq_pi]",
        "    rintro (k6 | k6 | k6 | k6)",
        "    · exact k1 k6.symm",
        "    · exact k2 k6.symm",
        f"    · rw [k6] at k4; {_OPI}",
        f"    · rw [k6] at k4; {_OPI}",
        f"  set T : {_TRI} := ⟨_, k5⟩",
        f"  have k6 : ∠ (T.points 1) (T.points 0) (T.points 2) = {deg} := k4")


@_value_figure("synth_incenter_angle", ("n",), "ℝ",
               "∠BIC = 90° + ∠BAC/2 at Mathlib's incenter I: it bisects the oriented angles at B and C "
               "(`Affine.Triangle.oangle_incenter_eq`), two angle sums give 2·∡BIC = ∡BAC + π, and I lies on A's side "
               "of BC (`sSameSide_incenter_point`), which picks the half (question words: angle BIC at the "
               "incenter, angle(A)); refs: angle(A)")
def _incenter_angle(args, value):
    (a,) = _line_degrees("synth_incenter_angle", *args)
    ans = 90 + a / 2
    d = _deg(_s(args[0]))
    sig = f"(T : {_TRI}) (h1 : ∠ (T.points 1) (T.points 0) (T.points 2) = {d})"
    goal = ("∠ (T.points 1) T.incenter (T.points 2) = ", _Hole(1, False), " * π / 180")
    proof = (*_ORIENT_LINES,
             "have h2 := T.oangle_incenter_eq (i₁ := 1) (i₂ := 2) (i₃ := 0) (by decide +kernel) (by decide +kernel) (by decide +kernel)",
             "have h3 := T.oangle_incenter_eq (i₁ := 2) (i₂ := 0) (i₃ := 1) (by decide +kernel) (by decide +kernel) (by decide +kernel)",
             "have h4 : T.points 0 ≠ T.points 1 := T.independent.injective.ne (by decide +kernel)",
             "have h5 : T.points 0 ≠ T.points 2 := T.independent.injective.ne (by decide +kernel)",
             "have h6 : T.points 1 ≠ T.points 2 := T.independent.injective.ne (by decide +kernel)",
             "have h7 := T.incenter_ne_point 1",
             "have h8 := T.incenter_ne_point 2",
             "have h9 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6 h7 h8.symm",
             "have h10 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6 h4 h5.symm",
             "have h11 : (2 : ℤ) • ∡ (T.points 1) T.incenter (T.points 2) = ∡ (T.points 1) (T.points 0) (T.points 2) + ↑π "
             ":= by",
             "  linear_combination (norm := module) (2 : ℤ) • h9 - h10 - (EuclideanGeometry.oangle_add h6.symm h7 h4 + h2) "
             "- (EuclideanGeometry.oangle_add h5 h8 h6 - h3)",
             f"have h12 := (T.sSameSide_incenter_point 0).oangle_sign_eq {_face_mem(1)} {_face_mem(2)}",
             *_apex_sign(d),
             *_half_lemma("h16"),
             "rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h7.symm h8.symm, h16 _ _ h11 h12.symm h13, "
             "← EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h1]",
             "ring")
    u = _lines(_triangle_u(d), _cancel_pi("(h T k6).symm.trans (t T k6)"))
    return _groups(sig), goal, ans, proof, u


# ---------------------------------------------------------------- the converse of equal inscribed angles (21.2)
#
# A, B, D lie on the circle s; C sees AD under the same angle as B, on the same side (both oriented angles have
# sign 1 for the orientation `o`). Then C lies on s (Mathlib's converse,
# `cospherical_of_two_zsmul_oangle_eq_of_not_collinear`, gives a circle through A, B, C, D, and two circles of
# the plane through A, B, D are one, `eq_of_mem_sphere_of_mem_sphere_of_finrank_eq_two`), and the arc AD that
# B and C do not lie on, the oriented central angle from A to D, is twice the inscribed angle
# (`Sphere.oangle_center_eq_two_zsmul_oangle`). `u` puts A, B, C, D on the unit circle (W-G10's kit).


def _ne_of_sign(name: str, x: str, y: str, hyp: str, how: str) -> tuple:
    """`have name : x ≠ y` from `hyp : (o.oangle …).sign = 1` (equal points make the oriented angle 0)."""
    return (f"have {name} : {x} ≠ {y} := by",
            "  intro k1",
            f"  rw [k1, {how}, Real.Angle.sign_zero] at {hyp}",
            f"  exact absurd {hyp} (by decide +kernel)")


@_value_figure("synth_equal_angles_arc", ("n",), "ℝ",
               "C sees AD under the angle B sees it, on B's side, so C lies on the circle through A, B, D "
               "(`cospherical_of_two_zsmul_oangle_eq_of_not_collinear`); the arc AD is twice the inscribed angle "
               "(`Sphere.oangle_center_eq_two_zsmul_oangle`) (question words: angle(ABD)=angle(ACD), prove A, B, C, D "
               "cyclic, central arc_AD=2*angle(ABD)); refs: the angle")
def _equal_angles_arc(args, value):
    from olympiad_data.tool_records.ops.lean_geometry import _OFIG, _SPOS, _circle_kit, _rot
    (a,) = _line_degrees("synth_equal_angles_arc", *args)
    d = _deg(_s(args[0]))
    sig = (f"{_OFIG} (A B C D : {_E2}) (h1 : A ∈ s) (h2 : B ∈ s) (h3 : D ∈ s) (h4 : ∠ A B D = {d}) "
           f"(h5 : ∠ A C D = {d}) (h6 : (o.oangle (A -ᵥ B) (D -ᵥ B)).sign = 1) "
           "(h7 : (o.oangle (A -ᵥ C) (D -ᵥ C)).sign = 1)")
    goal = ("C ∈ s ∧ toIcoMod Real.two_pi_pos 0 (o.oangle (A -ᵥ s.center) (D -ᵥ s.center)).toReal = ",
            _Hole(1, False), " * π / 180")
    proof = ("letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩",
             *_ne_of_sign("h8", "A", "B", "h6", "vsub_self, o.oangle_zero_left"),
             *_ne_of_sign("h9", "D", "B", "h6", "vsub_self, o.oangle_zero_right"),
             *_ne_of_sign("h10", "A", "D", "h6", "o.oangle_self"),
             "have h11 : ∡ A B D = ∡ A C D := by",
             "  rw [EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h6, EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h7, "
             "h4, h5]",
             "have h12 : ¬ Collinear ℝ {A, B, D} := fun (k1 : Collinear ℝ {A, B, D}) => absurd (h6.symm.trans "
             "(EuclideanGeometry.oangle_sign_eq_zero_iff_collinear.2 k1)) (by decide +kernel)",
             "obtain ⟨c, r, h13⟩ := EuclideanGeometry.cospherical_of_two_zsmul_oangle_eq_of_not_collinear "
             "(congrArg ((2 : ℤ) • ·) h11) h12",
             "refine ⟨?_, ?_⟩",
             "· by_contra h14",
             "  have h15 : s ≠ ⟨c, r⟩ := fun (k1 : s = ⟨c, r⟩) => h14 (k1 ▸ EuclideanGeometry.mem_sphere.2 (h13 C (by simp)))",
             "  rcases EuclideanGeometry.eq_of_mem_sphere_of_mem_sphere_of_finrank_eq_two finrank_euclideanSpace_fin h15 h8 "
             "h1 h2 h3 (EuclideanGeometry.mem_sphere.2 (h13 A (by simp))) (EuclideanGeometry.mem_sphere.2 (h13 B (by simp))) "
             "(EuclideanGeometry.mem_sphere.2 (h13 D (by simp))) with h16 | h16",
             "  · exact h10 h16.symm",
             "  · exact h9 h16",
             f"· have h14 : o.oangle (A -ᵥ s.center) (D -ᵥ s.center) = ↑((2 : ℤ) • ({d})) := by",
             "    rw [Real.Angle.coe_zsmul, ← h4, ← EuclideanGeometry.oangle_eq_angle_of_sign_eq_one h6]",
             "    exact EuclideanGeometry.Sphere.oangle_center_eq_two_zsmul_oangle h1 h2 h3 h8.symm h9.symm",
             "  rw [h14, toIcoMod_eq_iff]",
             "  obtain ⟨k, h15⟩ := Real.Angle.angle_eq_iff_two_pi_dvd_sub.1 "
             f"(Real.Angle.coe_toReal (↑((2 : ℤ) • ({d})) : Real.Angle))",
             f"  refine ⟨⟨by positivity, by {_OPI}⟩, k, ?_⟩",
             "  simp only [zsmul_eq_mul] at h15 ⊢",
             "  push_cast at h15 ⊢",
             "  linarith")
    arc = f"2 * ({d})"
    pb, pc = f"{arc} / 2 - π", f"{arc} / 4 - π / 2"

    def angle_at(name: str, p: str) -> tuple:
        return (f"have {name} : ∠ ({_rot('0')}) ({_rot(p)}) ({_rot(arc)}) = {d} := by",
                f"  have k9 : ∡ ({_rot('0')}) ({_rot(p)}) ({_rot(arc)}) = ↑(({arc} - 0) / 2) := K4 _ _ _ {_SPOS} {_SPOS}",
                f"  rw [EuclideanGeometry.angle_eq_abs_oangle_toReal (K5 ({p}) 0 {_SPOS}) (K5 ({p}) ({arc}) {_SPOS}), k9, "
                f"Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by {_OPI}, by {_OPI}⟩]",
                "  ring")

    def sign_at(name: str, p: str) -> tuple:
        return (f"have {name} : (o.oangle ({_rot('0')} -ᵥ {_rot(p)}) ({_rot(arc)} -ᵥ {_rot(p)})).sign = 1 := by",
                f"  rw [K4 _ _ _ {_SPOS} {_SPOS}]",
                f"  exact SG _ (by {_OPI}) (by {_OPI})")

    cfg = ("have m1 := K3 0", f"have m2 := K3 ({pb})", f"have m3 := K3 ({arc})",
           *angle_at("m4", pb), *angle_at("m5", pc), *sign_at("m6", pb), *sign_at("m7", pc))
    facts = "o _ _ _ _ _ m1 m2 m3 m4 m5 m6 m7"
    u = _lines("  intro v1 h", _circle_kit(False), *("  " + ln for ln in cfg),
               _cancel_pi(f"(h {facts}).2.symm.trans (t {facts}).2"))
    return _groups(sig), goal, 2 * a, proof, u


# ---------------------------------------------------------------- inversion (21.11)
#
# A line l not through O is the perpendicular bisector of O and its reflection Y in l, at distance OY/2 from O
# (`Metric.infDist`: the midpoint is the nearest point, and the triangle inequality bounds every other point);
# a circle through O is `Metric.sphere Y (dist Y O)`. Mathlib's images: `image_inversion_perpBisector` (the
# line goes to the circle through O centred at the inverse of Y, of radius R²/OY, less O) and
# `image_inversion_sphere_dist_center` (the circle through O goes to a line, the perpendicular bisector of O and
# the inverse of Y, with O added).

_PB = "(AffineSubspace.perpBisector {a} {b} : Set {e})"


def _pb(a: str, b: str) -> str:
    return _PB.format(a=a, b=b, e=_E2P)


def _infdist_lemma(name: str, ind: str = "") -> tuple:
    """`have name : ∀ O Y, infDist O (perpBisector O Y) = dist O Y / 2`."""
    return tuple(ind + ln for ln in (
        f"have {name} : ∀ O Y : {_E2}, Metric.infDist O {_pb('O', 'Y')} = dist O Y / 2 := by",
        "  intro O Y",
        "  apply le_antisymm",
        "  · refine (Metric.infDist_le_dist_of_mem (AffineSubspace.midpoint_mem_perpBisector O Y)).trans (le_of_eq ?_)",
        "    rw [dist_left_midpoint]",
        "    norm_num",
        "    ring",
        "  · rw [Metric.le_infDist ⟨_, AffineSubspace.midpoint_mem_perpBisector O Y⟩]",
        "    intro p k1",
        "    have k2 := AffineSubspace.mem_perpBisector_iff_dist_eq.1 k1",
        "    linarith [dist_triangle O p Y, dist_comm p O]"))


def _inversion_point(name: str, R, y) -> tuple:
    """`have name : inversion 0 R (y, 0) = (R²/y, 0)` (y > 0)."""
    return (f"  have {name} : EuclideanGeometry.inversion (0 : {_E2}) {_lit(R)} {_pt(y, 0)} = {_pt(R * R / y, 0)} := by",
            "    rw [EuclideanGeometry.inversion_def]",
            "    simp only [vsub_eq_sub, sub_zero, vadd_eq_add, add_zero, dist_zero_right]",
            f"    rw [show ‖({_pt(y, 0)} : {_E2})‖ = {_lit(y)} by {_NORM_DIST}]",
            "    ext i",
            "    fin_cases i <;> norm_num")


@_value_figure("synth_inversion_line_radius", ("n", "n"), "ℝ",
               "inversion in the circle (O, R) sends a line at distance d from O, the perpendicular bisector of O and "
               "its reflection Y (OY = 2d), to the circle through O of radius R²/OY = R²/(2d) "
               "(`EuclideanGeometry.image_inversion_perpBisector`) (question words: image circle radius under "
               "inversion, R, dist(O,l)); refs: R, d")
def _inversion_line_radius(args, value):
    R, d = _sv(args[0]), _sv(args[1])
    _pos_lengths("synth_inversion_line_radius", R, d)
    r = R * R / (2 * d)
    sig = f"(O Y : {_E2}) (h1 : Metric.infDist O {_pb('O', 'Y')} = {_s(args[1])})"
    goal = (f"EuclideanGeometry.inversion O {_s(args[0])} '' {_pb('O', 'Y')} = "
            f"Metric.sphere (EuclideanGeometry.inversion O {_s(args[0])} Y) ", _Hole(1, True), " \\ {O}")
    proof = ("have h2 : Y ≠ O := by",
             "  rintro rfl",
             "  rw [AffineSubspace.perpBisector_self, Metric.infDist_zero_of_mem (by simp)] at h1",
             "  norm_num at h1",
             *_infdist_lemma("h3"),
             f"have h4 : dist Y O = {_lit(2 * d)} := by linarith [h3 O Y, dist_comm O Y]",
             f"rw [EuclideanGeometry.image_inversion_perpBisector (by norm_num) h2, h4]",
             "norm_num")
    Y = _pt(2 * d, 0)
    far = _pt(2 * r, 0)
    u = _lines("  intro v1 h",
               *_infdist_lemma("k1", "  "),
               f"  have k2 : Metric.infDist (0 : {_E2}) {_pb(f'(0 : {_E2})', Y)} = {_s(args[1])} := by",
               "    rw [k1]",
               f"    {_NORM_DIST}",
               *_inversion_point("k3", R, 2 * d),
               f"  have k4 : ({far} : {_E2}) ∈ Metric.sphere (EuclideanGeometry.inversion (0 : {_E2}) {_s(args[0])} {Y}) "
               f"({_lit(r)} : ℝ) \\ {{0}} := by",
               "    rw [k3]",
               "    refine ⟨?_, ?_⟩",
               "    · rw [Metric.mem_sphere]",
               f"      {_NORM_DIST}",
               "    · intro k5",
               f"      have k6 := congrArg (fun w : {_E2} => w 0) (Set.mem_singleton_iff.1 k5)",
               "      norm_num at k6",
               "  rw [← t _ _ k2, h _ _ k2, k3] at k4",
               "  have k5 := Metric.mem_sphere.1 k4.1",
               f"  {_NORM_DIST} at k5",
               "  linarith")
    return _groups(sig), goal, r, proof, u


@_value_figure("synth_inversion_circle_line_distance", ("n", "n"), "ℝ",
               "inversion in the circle (O, R) sends the circle through O with centre Y to the perpendicular bisector "
               "of O and the inverse Y' of Y (`EuclideanGeometry.image_inversion_sphere_dist_center`), at distance "
               "OY'/2 = R²/(2·OY) from O (question words: image line distance under inversion, R, center distance); "
               "refs: R, the center distance")
def _inversion_circle_line_distance(args, value):
    R, c = _sv(args[0]), _sv(args[1])
    _pos_lengths("synth_inversion_circle_line_distance", R, c)
    r = R * R / (2 * c)
    inv = f"(EuclideanGeometry.inversion O {_s(args[0])} Y)"
    sig = f"(O Y : {_E2}) (h1 : dist Y O = {_s(args[1])})"
    goal = (f"EuclideanGeometry.inversion O {_s(args[0])} '' Metric.sphere Y (dist Y O) = insert O {_pb('O', inv)} ∧ "
            f"Metric.infDist O {_pb('O', inv)} = ", _Hole(1, False))
    proof = ("have h2 : Y ≠ O := by",
             "  rintro rfl",
             "  rw [dist_self] at h1",
             "  norm_num at h1",
             *_infdist_lemma("h3"),
             "refine ⟨EuclideanGeometry.image_inversion_sphere_dist_center (by norm_num) h2, ?_⟩",
             "rw [h3, EuclideanGeometry.dist_center_inversion, dist_comm, h1]",
             "norm_num")
    u = _lines("  intro v1 h",
               _have_dist("k1", _pt(c, 0), "0", c),
               "  exact (h _ _ k1).2.symm.trans (t _ _ k1).2")
    return _groups(sig), goal, r, proof, u


def _excenter_core() -> tuple:
    """Lines up to `h11 : 2 • ∡BEC = ∡BAC + π` and `h12` (E and A on opposite sides of BC: the signs are
    opposite) for E, Mathlib's excenter opposite A (`T.excenter {0}`), which bisects the exterior angles at B and
    C (`Affine.Triangle.oangle_excenter_singleton_eq_add_pi`)."""
    return (*_ORIENT_LINES,
            "have h2 := T.oangle_excenter_singleton_eq_add_pi (i₁ := 0) (i₂ := 1) (i₃ := 2) (by decide +kernel) (by decide +kernel) "
            "(by decide +kernel)",
            "have h3 := T.oangle_excenter_singleton_eq_add_pi (i₁ := 0) (i₂ := 2) (i₃ := 1) (by decide +kernel) (by decide +kernel) "
            "(by decide +kernel)",
            "have h4 : T.points 0 ≠ T.points 1 := T.independent.injective.ne (by decide +kernel)",
            "have h5 : T.points 0 ≠ T.points 2 := T.independent.injective.ne (by decide +kernel)",
            "have h6 : T.points 1 ≠ T.points 2 := T.independent.injective.ne (by decide +kernel)",
            "have h7 := (T.excenterExists_singleton 0).excenter_ne_point 1",
            "have h8 := (T.excenterExists_singleton 0).excenter_ne_point 2",
            "have h9 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6 h7 h8.symm",
            "have h10 := EuclideanGeometry.oangle_add_oangle_add_oangle_eq_pi h6 h4 h5.symm",
            "have h11 : (2 : ℤ) • ∡ (T.points 1) (T.excenter {0}) (T.points 2) = ∡ (T.points 1) (T.points 0) (T.points 2) "
            "+ ↑π := by",
            "  linear_combination (norm := module) (2 : ℤ) • h9 - h10 - EuclideanGeometry.oangle_add h6.symm h7 h4 - "
            "EuclideanGeometry.oangle_add h5 h8 h6 + h3 + EuclideanGeometry.oangle_rev (T.points 0) (T.points 1) "
            "(T.excenter {0}) - h2 - EuclideanGeometry.oangle_rev (T.points 2) (T.points 1) (T.excenter {0})",
            f"have h12 := (T.sOppSide_excenter_singleton_point 0).oangle_sign_eq_neg {_face_mem(1)} {_face_mem(2)}")


def _register_excenter() -> None:
    for name, supp in (("synth_excenter_angle", False), ("synth_excenter_supplement", True)):

        def build(args, value, supp=supp, name=name):
            (a,) = _line_degrees(name, *args)
            ans = 90 + a / 2 if supp else 90 - a / 2
            d = _deg(_s(args[0]))
            sig = f"(T : {_TRI}) (h1 : ∠ (T.points 1) (T.points 0) (T.points 2) = {d})"
            lhs = "∠ (T.points 1) (T.excenter {0}) (T.points 2)"
            goal = (f"π - {lhs} = " if supp else f"{lhs} = ", _Hole(1, False), " * π / 180")
            proof = (*_excenter_core(), *_apex_sign(d), *_half_opp_lemma("h16"),
                     "rw [EuclideanGeometry.angle_eq_abs_oangle_toReal h7.symm h8.symm, h16 _ _ h11 "
                     "(by rw [h12, neg_neg]) h13, ← EuclideanGeometry.angle_eq_abs_oangle_toReal h4.symm h5.symm, h1]",
                     "ring")
            u = _lines(_triangle_u(d), _cancel_pi("(h T k6).symm.trans (t T k6)"))
            return _groups(sig), goal, ans, proof, u

        what = "its supplement π − ∠BEC = 90° + ∠BAC/2" if supp else "∠BEC = 90° − ∠BAC/2"
        _value_figure(name, ("n",), "ℝ",
                      f"at Mathlib's excenter E opposite A, {what}: E bisects the exterior angles at B and C "
                      "(`Affine.Triangle.oangle_excenter_singleton_eq_add_pi`), two angle sums give 2·∡BEC = ∡BAC + π, "
                      "and E lies across BC from A (`sOppSide_excenter_singleton_point`), which picks the half "
                      "(question words: the excenter I_A opposite A, angle B I_A C, angle(A)); refs: angle(A)")(build)


_register_excenter()



def _circle_image_lemma(name: str, R: str) -> tuple:
    """`have name`: inversion in (O, R) sends a point x at distance ρ from Z (|ZO| = a) to distance |K·ρ| from
    K·(Z − O) + O whenever K·(a² − ρ²) = R². With ⟨x − O, Z − O⟩ = (|x − O|² + a² − ρ²)/2 the 1/|x − O|² terms
    cancel, which is the whole content of "a circle not through O inverts to a circle"."""
    return (f"have {name} : ∀ (Z x : {_E2}) (a ρ K : ℝ), dist Z O = a → dist x Z = ρ → K * (a ^ 2 - ρ ^ 2) = {R} ^ 2 → "
            f"dist (EuclideanGeometry.inversion O {R} x) (K • (Z -ᵥ O) +ᵥ O) = |K * ρ| := by",
            "  intro Z x a ρ K k1 k2 k3",
            "  have k4 : ‖x -ᵥ O - (Z -ᵥ O)‖ = ρ := by rw [vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub, k2]",
            "  have k5 : ‖Z -ᵥ O‖ = a := by rw [← dist_eq_norm_vsub, k1]",
            "  have k6 : ‖x -ᵥ O‖ = dist x O := (dist_eq_norm_vsub _ x O).symm",
            "  have k7 : dist x O ≠ 0 := by",
            "    intro k8",
            "    rw [dist_eq_zero] at k8",
            "    rw [k8, dist_comm, k1] at k2",
            "    rw [k2, sub_self, mul_zero] at k3",
            "    norm_num at k3",
            "  have k8 : inner ℝ (x -ᵥ O) (Z -ᵥ O) = (dist x O ^ 2 + a ^ 2 - ρ ^ 2) / 2 := by",
            "    rw [← k4, ← k5, ← k6, norm_sub_sq_real]",
            "    ring",
            f"  rw [dist_eq_norm_vsub _ (EuclideanGeometry.inversion O {R} x), vsub_vadd_eq_vsub_sub, "
            "EuclideanGeometry.inversion_vsub_center, ← sq_eq_sq₀ (norm_nonneg _) (abs_nonneg _), sq_abs, "
            "norm_sub_sq_real, norm_smul, norm_smul, inner_smul_left, inner_smul_right, k8, k5, k6, Real.norm_eq_abs, "
            "Real.norm_eq_abs, abs_of_nonneg (sq_nonneg _)]",
            "  simp only [RCLike.conj_to_real]",
            "  rw [mul_pow, mul_pow, sq_abs]",
            "  field_simp",
            f"  linear_combination (K * dist x O ^ 2 - ({R} : ℝ) ^ 2) * k3")


@_value_figure("synth_inversion_circle_radius", ("n", "n", "n"), "ℝ",
               "inversion in the circle (O, R) sends a circle of radius r whose centre Y is at distance d > r from O to "
               "the circle of radius K·r centred at K·(Y − O) + O, K = R²/(d² − r²) (a point x of the circle has "
               "⟨x − O, Y − O⟩ = (|x − O|² + d² − r²)/2, so the 1/|x − O|² terms cancel; the reverse inclusion is the "
               "same fact for the image circle and K⁻¹, with `EuclideanGeometry.inversion_inversion`); Mathlib states "
               "only the circles through O (question words: image radius of a circle avoiding the inversion center, R, "
               "center distance, circle radius); refs: R, d, r")
def _inversion_circle_radius(args, value):
    R, d, r = (_sv(x) for x in args)
    _pos_lengths("synth_inversion_circle_radius", R, d, r)
    if d <= r:
        raise LeanOpError("op_arg_type", f"synth_inversion_circle_radius: the center distance {d} is not above the "
                          f"radius {r}, so the circle meets or surrounds O")
    tR, td, tr = (_s(x) for x in args)
    sig = f"(O Y : {_E2}) (h1 : dist Y O = {td})"
    goal = (f"∃ c : {_E2}, EuclideanGeometry.inversion O {tR} '' Metric.sphere Y {tr} = Metric.sphere c ",
            _Hole(1, True))
    pos = "(by rw [h3]; norm_num)"
    proof = (*_circle_image_lemma("h2", tR),
             f"set K : ℝ := {tR} ^ 2 / ({td} ^ 2 - {tr} ^ 2) with h3",
             "refine ⟨K • (Y -ᵥ O) +ᵥ O, ?_⟩",
             "ext y",
             "constructor",
             "· rintro ⟨x, h4, rfl⟩",
             f"  rw [Metric.mem_sphere, h2 Y x {td} {tr} K h1 (Metric.mem_sphere.1 h4) {pos}]",
             "  norm_num [h3]",
             "· intro h4",
             f"  refine ⟨EuclideanGeometry.inversion O {tR} y, ?_, EuclideanGeometry.inversion_inversion O (by norm_num) y⟩",
             f"  have h5 : dist (K • (Y -ᵥ O) +ᵥ O) O = K * {td} := by",
             "    rw [dist_eq_norm_vsub _ _ O, vadd_vsub, norm_smul, ← dist_eq_norm_vsub, h1, Real.norm_eq_abs, "
             f"abs_of_pos {pos}]",
             f"  have h6 := h2 _ y (K * {td}) (K * {tr}) K⁻¹ h5 (by rw [Metric.mem_sphere.1 h4, h3]; norm_num) {pos}",
             f"  rw [vadd_vsub, smul_smul, inv_mul_cancel₀ {pos}, one_smul, vsub_vadd] at h6",
             f"  rw [Metric.mem_sphere, h6, ← mul_assoc, inv_mul_cancel₀ {pos}]",
             "  norm_num")
    ans = R * R * r / (d * d - r * r)
    u = _lines("  intro v1 h",
               _have_dist("k1", _pt(d, 0), "0", d),
               "  obtain ⟨c1, k2⟩ := h _ _ k1",
               "  obtain ⟨c2, k3⟩ := t _ _ k1",
               "  have k4 := k2.symm.trans k3",
               "  rcases lt_or_ge v1 0 with k5 | k5",
               f"  · have k6 := (NormedSpace.sphere_nonempty (x := c2) (r := {_lit(ans)})).2 (by norm_num)",
               "    rw [← k4, Metric.sphere_eq_empty_of_neg k5] at k6",
               "    exact absurd k6 Set.not_nonempty_empty",
               "  · have k6 := congrArg Metric.diam k4",
               "    rw [Metric.diam_sphere_eq _ k5, Metric.diam_sphere_eq _ (by norm_num)] at k6",
               "    linarith")
    return _groups(sig), goal, ans, proof, u



# ---------------------------------------------------------------- area = r·s (21.10 inradius_area)

_AREA = "|o.areaForm (S.points 1 -ᵥ S.points 0) (S.points 2 -ᵥ S.points 0)|"
_SIDES = "dist (S.points 1) (S.points 2) + dist (S.points 2) (S.points 0) + dist (S.points 0) (S.points 1)"
_EXPAND = ("map_add, map_sub, map_smul, LinearMap.add_apply, LinearMap.sub_apply, LinearMap.smul_apply, "
           "o.areaForm_apply_self, smul_eq_mul")
_EXPAND_NEG = ("map_add, map_sub, map_smul, map_neg, LinearMap.add_apply, LinearMap.smul_apply, LinearMap.neg_apply, "
               "o.areaForm_apply_self, smul_eq_mul")
_EXPAND_SUB = ("map_add, map_sub, map_smul, map_neg, LinearMap.add_apply, LinearMap.sub_apply, LinearMap.smul_apply, "
               "o.areaForm_apply_self, smul_eq_mul")


def _area_lemma(name: str, ind: str, tri: str) -> tuple:
    """`have name : |ω(B − A, C − A)| = tri.inradius · (a + b + c)` for the triangle `tri` (`T` in `t`, the witness
    `S` in `u`). The incenter I is the
    affine combination of the vertices with the positive weights w (`incenter_eq_affineCombination`,
    `excenterWeights_empty_pos`), so ω(B − I, C − I) = w₀·ω(B − A, C − A) and cyclically; each side line is the
    insphere's `orthRadius` at its touchpoint F (`affineSpan_pair_eq_orthRadius_insphere`), so I − F ⟂ the side and
    |ω(B − I, C − I)| = |IF|·|BC| = r·a (`abs_areaForm_of_orthogonal`, `dist_incenter`); the weights sum to 1."""
    lines = (
        f"have {name} : {_AREA} = S.inradius * ({_SIDES}) := by",
        f"  have j1 : ∀ P Q F I : {_E2}, F ∈ line[ℝ, P, Q] → inner ℝ (Q -ᵥ P) (F -ᵥ I) = 0 → "
        "|o.areaForm (P -ᵥ I) (Q -ᵥ I)| = dist F I * dist P Q := by",
        "    intro P Q F I k1 k2",
        "    have k3 := AffineSubspace.vsub_mem_direction (left_mem_affineSpan_pair ℝ P Q) k1",
        "    rw [direction_affineSpan, vectorSpan_pair, Submodule.mem_span_singleton] at k3",
        "    obtain ⟨c, k4⟩ := k3",
        "    have k5 : o.areaForm (P -ᵥ Q) (Q -ᵥ P) = 0 := by",
        "      rw [← neg_vsub_eq_vsub_rev P Q, map_neg, o.areaForm_apply_self, neg_zero]",
        "    rw [show Q -ᵥ I = (Q -ᵥ P) + (P -ᵥ I) by rw [vsub_add_vsub_cancel], map_add, o.areaForm_apply_self, add_zero, "
        "show P -ᵥ I = c • (P -ᵥ Q) + (F -ᵥ I) by rw [k4, vsub_add_vsub_cancel], map_add, LinearMap.add_apply, map_smul, "
        "LinearMap.smul_apply, k5, smul_zero, zero_add, o.abs_areaForm_of_orthogonal (by rw [real_inner_comm]; exact k2), "
        "dist_eq_norm_vsub, dist_comm P Q, dist_eq_norm_vsub]",
        "  have j2 : ∀ i₁ i₂ i₃ : Fin 3, i₁ ≠ i₂ → i₁ ≠ i₃ → i₂ ≠ i₃ → |o.areaForm (S.points i₂ -ᵥ S.incenter) "
        "(S.points i₃ -ᵥ S.incenter)| = S.inradius * dist (S.points i₂) (S.points i₃) := by",
        "    intro i₁ i₂ i₃ k1 k2 k3",
        "    have k4 := S.affineSpan_pair_eq_orthRadius_insphere k1 k2 k3",
        "    have k5 : S.points i₂ ∈ S.insphere.orthRadius (S.touchpoint ∅ i₁) := k4 ▸ left_mem_affineSpan_pair ℝ _ _",
        "    have k6 : S.points i₃ ∈ S.insphere.orthRadius (S.touchpoint ∅ i₁) := k4 ▸ right_mem_affineSpan_pair ℝ _ _",
        "    have k7 : S.insphere.center = S.incenter := rfl",
        "    rw [EuclideanGeometry.Sphere.mem_orthRadius_iff_inner_left, k7] at k5 k6",
        "    rw [j1 _ _ (S.touchpoint ∅ i₁) _ (k4 ▸ EuclideanGeometry.Sphere.self_mem_orthRadius _ _), dist_comm, "
        "S.dist_incenter]",
        "    rw [← vsub_sub_vsub_cancel_right _ _ (S.touchpoint ∅ i₁), inner_sub_left, k6, k5, sub_zero]",
        "  have j3 := S.excenterExists_empty.sum_excenterWeights_eq_one",
        "  have j4 : S.incenter -ᵥ S.points 0 = S.excenterWeights ∅ 1 • (S.points 1 -ᵥ S.points 0) + "
        "S.excenterWeights ∅ 2 • (S.points 2 -ᵥ S.points 0) := by",
        "    rw [Affine.Simplex.incenter_eq_affineCombination, "
        "Finset.affineCombination_eq_weightedVSubOfPoint_vadd_of_sum_eq_one _ _ _ j3 (S.points 0), vadd_vsub, "
        "Finset.weightedVSubOfPoint_apply, Fin.sum_univ_three, vsub_self, smul_zero, zero_add]",
        "  rw [Fin.sum_univ_three] at j3",
        "  have j5 := j2 0 1 2 (by decide +kernel) (by decide +kernel) (by decide +kernel)",
        "  have j6 := j2 1 2 0 (by decide +kernel) (by decide +kernel) (by decide +kernel)",
        "  have j7 := j2 2 0 1 (by decide +kernel) (by decide +kernel) (by decide +kernel)",
        "  rw [← vsub_sub_vsub_cancel_right (S.points 1) S.incenter (S.points 0), "
        "← vsub_sub_vsub_cancel_right (S.points 2) S.incenter (S.points 0), j4] at j5",
        "  rw [← vsub_sub_vsub_cancel_right (S.points 2) S.incenter (S.points 0), "
        "← neg_vsub_eq_vsub_rev S.incenter (S.points 0), j4] at j6",
        "  rw [← vsub_sub_vsub_cancel_right (S.points 1) S.incenter (S.points 0), "
        "← neg_vsub_eq_vsub_rev S.incenter (S.points 0), j4] at j7",
        "  have j8 := S.excenterWeights_empty_pos 0",
        "  have j9 := S.excenterWeights_empty_pos 1",
        "  have j10 := S.excenterWeights_empty_pos 2",
        "  generalize S.excenterWeights ∅ 0 = w0 at j3 j5 j6 j7 j8",
        "  generalize S.excenterWeights ∅ 1 = w1 at j3 j5 j6 j7 j9",
        "  generalize S.excenterWeights ∅ 2 = w2 at j3 j5 j6 j7 j10",
        "  generalize S.points 1 -ᵥ S.points 0 = x at j5 j6 j7 ⊢",
        "  generalize S.points 2 -ᵥ S.points 0 = y at j5 j6 j7 ⊢",
        "  have j11 : o.areaForm (x - (w1 • x + w2 • y)) (y - (w1 • x + w2 • y)) = w0 * o.areaForm x y := by",
        f"    simp only [{_EXPAND}]",
        "    rw [o.areaForm_swap y x]",
        "    linear_combination (-(o.areaForm x y)) * j3",
        "  have j12 : o.areaForm (y - (w1 • x + w2 • y)) (-(w1 • x + w2 • y)) = w1 * o.areaForm x y := by",
        f"    simp only [{_EXPAND_SUB}]",
        "    rw [o.areaForm_swap y x]",
        "    ring",
        "  have j13 : o.areaForm (-(w1 • x + w2 • y)) (x - (w1 • x + w2 • y)) = w2 * o.areaForm x y := by",
        f"    simp only [{_EXPAND_NEG}]",
        "    rw [o.areaForm_swap y x]",
        "    ring",
        "  rw [j11, abs_mul, abs_of_pos j8] at j5",
        "  rw [j12, abs_mul, abs_of_pos j9] at j6",
        "  rw [j13, abs_mul, abs_of_pos j10] at j7",
        "  linear_combination j5 + j6 + j7 - |o.areaForm x y| * j3")
    return tuple(ind + re.sub(r"\bS\b", tri, ln) for ln in lines)


@_value_figure("synth_inradius_area", ("n", "n", "n", "n", "n"), "ℝ",
               "the area of a triangle is its inradius times its semiperimeter: the incenter splits it into three "
               "triangles of height r on the three sides, and the incenter's barycentric weights (positive, sum 1) "
               "carry each piece's signed area to the whole one (`Affine.Simplex.incenter_eq_affineCombination`, "
               "`affineSpan_pair_eq_orthRadius_insphere`, `Orientation.abs_areaForm_of_orthogonal`) (question words: "
               "area from the inradius formula, sides=(a,b,c), r, s); refs: a, b, c, r, s (the statement checks the "
               "question's s = (a+b+c)/2 before it uses the sum)")
def _inradius_area(args, value):
    a, b, c, r, sp = (_sv(x) for x in args)
    _pos_lengths("synth_inradius_area", a, b, c, r, sp)
    if a * a + b * b != c * c:
        raise LeanOpError("op_arg_type", f"synth_inradius_area: sides ({a}, {b}, {c}) are not a right triangle with "
                          "hypotenuse c, the only witness this op builds")
    if sp * 2 != a + b + c:
        raise LeanOpError("op_arg_type", f"synth_inradius_area: s = {sp} is not (a + b + c)/2 = {(a + b + c) / 2}")
    if r * (a + b + c) != a * b:
        raise LeanOpError("op_arg_type", f"synth_inradius_area: r = {r} is not the inradius ab/(a+b+c) = "
                          f"{a * b / (a + b + c)} of the sides")
    ta, tb, tc, tr = (_s(x) for x in args[:4])
    sig = (f"{_ORI} (T : {_TRI}) (h1 : dist (T.points 1) (T.points 2) = {ta}) "
           f"(h2 : dist (T.points 2) (T.points 0) = {tb}) (h3 : dist (T.points 0) (T.points 1) = {tc}) "
           f"(h4 : T.inradius = {tr})")
    goal = (f"(dist (T.points 1) (T.points 2) + dist (T.points 2) (T.points 0) + dist (T.points 0) (T.points 1)) / 2 = "
            f"{_s(args[4])} ∧ |o.areaForm (T.points 1 -ᵥ T.points 0) (T.points 2 -ᵥ T.points 0)| / 2 = ", _Hole(1, False))
    proof = (*_area_lemma("h5", "", "T"),
             "refine ⟨by norm_num [h1, h2, h3], ?_⟩",
             "rw [h5, h1, h2, h3, h4]",
             "norm_num")
    A, B, C = _pt(b, 0), _pt(0, a), _pt(0, 0)
    tA, tB, tC = (f"({X} : {_E2})" for X in (A, B, C))
    u = _lines(
        "  intro v1 h",
        f"  have i1 : Fact (Module.finrank ℝ {_E2P} = 2) := ⟨finrank_euclideanSpace_fin⟩",
        f"  let o : Orientation ℝ {_E2P} (Fin 2) := (EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation",
        f"  have k1 : EuclideanGeometry.angle ({A} : {_E2}) {C} {B} = Real.pi / 2 := by",
        "    rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]",
        "    simp [PiLp.inner_apply, Fin.sum_univ_two]",
        f"  have k2 : AffineIndependent ℝ ![({A} : {_E2}), {B}, {C}] := by",
        "    rw [affineIndependent_iff_not_collinear_set, Set.pair_comm, "
        "EuclideanGeometry.collinear_iff_eq_or_eq_or_angle_eq_zero_or_angle_eq_pi]",
        "    rintro (k3 | k3 | k3 | k3)",
        f"    · have k4 := congrArg (fun z : {_E2} => z 0) k3",
        "      norm_num at k4",
        f"    · have k4 := congrArg (fun z : {_E2} => z 1) k3",
        "      norm_num at k4",
        f"    · rw [k1] at k3; {_OPI}",
        f"    · rw [k1] at k3; {_OPI}",
        f"  let S : {_TRI} := ⟨_, k2⟩",
        f"  have k3 : dist (S.points 1) (S.points 2) = {ta} := by",
        f"    show dist ({B} : {_E2}) {C} = {ta}",
        f"    {_NORM_DIST}",
        f"  have k4 : dist (S.points 2) (S.points 0) = {tb} := by",
        f"    show dist ({C} : {_E2}) {A} = {tb}",
        f"    {_NORM_DIST}",
        f"  have k5 : dist (S.points 0) (S.points 1) = {tc} := by",
        f"    show dist ({A} : {_E2}) {B} = {tc}",
        f"    {_NORM_DIST}",
        f"  have k6 : {_AREA} = {_lit(a * b)} := by",
        f"    show |o.areaForm ({tB} -ᵥ {tA}) ({tC} -ᵥ {tA})| = {_lit(a * b)}",
        f"    rw [show {tB} -ᵥ {tA} = ({tB} -ᵥ {tC}) - ({tA} -ᵥ {tC}) from (vsub_sub_vsub_cancel_right _ _ _).symm, "
        f"show {tC} -ᵥ {tA} = -({tA} -ᵥ {tC}) from (neg_vsub_eq_vsub_rev _ _).symm, map_sub, map_neg, "
        "LinearMap.sub_apply, o.areaForm_apply_self, sub_zero, abs_neg, "
        "o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]",
        "    simp only [vsub_eq_sub]",
        f"    {_NORM_DIST}",
        *_area_lemma("k0", "  ", "S"),
        "  have k7 : S.inradius = " + tr + " := by",
        "    rw [k3, k4, k5, k6] at k0",
        "    linarith",
        "  have k8 := (h o S k3 k4 k5 k7).2",
        "  rw [k6] at k8",
        "  linarith")
    return _groups(sig), goal, r * sp, proof, u


# ---------------------------------------------------------------- beside exemplars (21.2, 21.13, 21.6, 21.14)


@_value_figure("synth_converse_power", ("n", "n", "n", "n"), "ℝ",
               "chords AB and CD that cross at P with PA·PB = PC·PD have their four ends on one circle (Mathlib's "
               "converse, `cospherical_of_mul_dist_eq_mul_dist_of_angle_eq_pi`), and the common product is the power "
               "(question words: chords AB, CD meet at P, prove A, B, C, D cyclic, the common power PA*PB); refs: PA, "
               "PB, PC, PD")
def _converse_power(args, value):
    a, b, c, d = (_sv(x) for x in args)
    _pos_lengths("synth_converse_power", a, b, c, d)
    if a * b != c * d:
        raise LeanOpError("op_arg_type", f"synth_converse_power: PA·PB = {a * b} but PC·PD = {c * d}")
    ta, tb, tc, td = (_s(x) for x in args)
    sig = (f"(A B C D P : {_E2}) (h1 : ∠ A P B = π) (h2 : ∠ C P D = π) (h3 : ¬ Collinear ℝ {{A, P, C}}) "
           f"(h4 : dist A P = {ta}) (h5 : dist B P = {tb}) (h6 : dist C P = {tc}) (h7 : dist D P = {td})")
    goal = ("EuclideanGeometry.Cospherical {A, B, C, D} ∧ dist A P * dist B P = ", _Hole(1, False))
    proof = ("refine ⟨EuclideanGeometry.cospherical_of_mul_dist_eq_mul_dist_of_angle_eq_pi (by norm_num [h4, h5, h6, h7]) "
             "h1 h2 h3, ?_⟩",
             "norm_num [h4, h5]")
    A, B, C, D = _pt(-a, 0), _pt(b, 0), _pt(0, -c), _pt(0, d)

    def straight(name, X, Y, r):
        return (f"  have {name} : ∠ ({X} : {_E2}) 0 {Y} = π := by",
                "    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, "
                "InnerProductGeometry.angle_eq_pi_iff]",
                f"    refine ⟨by simp, {_lit(r)}, by norm_num, by ext i; fin_cases i <;> norm_num⟩")

    u = _lines("  intro v1 h", *straight("k1", A, B, -b / a), *straight("k2", C, D, -d / c),
               f"  have k3 : ¬ Collinear ℝ {{({A} : {_E2}), 0, {C}}} := by",
               f"    have k8 : ∠ ({A} : {_E2}) 0 {C} = π / 2 := by",
               "      rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]",
               "      simp [PiLp.inner_apply, Fin.sum_univ_two]",
               "    rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_angle_eq_zero_or_angle_eq_pi]",
               "    rintro (k9 | k9 | k9 | k9)",
               f"    · have k10 := congrArg (fun z : {_E2} => z 0) k9",
               "      norm_num at k10",
               f"    · have k10 := congrArg (fun z : {_E2} => z 1) k9",
               "      norm_num at k10",
               f"    · rw [k8] at k9; {_OPI}",
               f"    · rw [k8] at k9; {_OPI}",
               _have_dist("k4", A, "0", a), _have_dist("k5", B, "0", b), _have_dist("k6", C, "0", c),
               _have_dist("k7", D, "0", d),
               "  exact (h _ _ _ _ _ k1 k2 k3 k4 k5 k6 k7).2.symm.trans (t _ _ _ _ _ k1 k2 k3 k4 k5 k6 k7).2")
    return _groups(sig), goal, a * b, proof, u


@_value_figure("synth_barycentric_ratio", ("n", "n", "n"), "ℝ",
               "P = (0 : u : v) in homogeneous barycentrics is (u + v)·P = u·B + v·C on line BC, so u·(P − B) = "
               "v·(C − P) and the signed ratio BP/PC is v/u (question words: signed ratio BP/PC from barycentrics, "
               "P=(0:u:v)); refs: the three coordinates")
def _barycentric_ratio(args, value):
    w, uu, v = (_sv(x) for x in args)
    if w != 0:
        raise LeanOpError("op_arg_type", "synth_barycentric_ratio: P is on line BC only when its A-coordinate is 0")
    if uu == 0 or uu + v == 0:
        raise LeanOpError("op_arg_type", "synth_barycentric_ratio: u = 0 or u + v = 0 names no point of BC")
    tw, tu, tv = (_s(x) for x in args)
    sig = (f"(A B C P : {_E2}) (h1 : (({tw} : ℝ) + {tu} + {tv}) • P = ({tw} : ℝ) • A + ({tu} : ℝ) • B + "
           f"({tv} : ℝ) • C)")
    proof = ("rw [vsub_eq_sub, vsub_eq_sub]",
             "linear_combination (norm := module) " + ("h1" if uu == 1 else f"({_lit(1 / uu)} : ℝ) • h1"))
    # u: A = (0, 1), B = (0, 0), C = (1, 0); P = (v/(u + v), 0)
    P = _pt(v / (uu + v), 0)
    u = _lines("  intro v1 h",
               f"  have k1 : (({tw} : ℝ) + {tu} + {tv}) • ({P} : {_E2}) = ({tw} : ℝ) • ({_pt(0, 1)} : {_E2}) + "
               f"({tu} : ℝ) • ({_pt(0, 0)} : {_E2}) + ({tv} : ℝ) • ({_pt(1, 0)} : {_E2}) := by",
               "    ext i",
               "    fin_cases i <;> norm_num",
               f"  have k2 := congrArg (fun w : {_E2} => w 0) ((h _ _ _ _ k1).symm.trans (t _ _ _ _ k1))",
               "  norm_num at k2",
               "  linarith")
    return _groups(sig), ("P -ᵥ B = (", _Hole(1, False), " : ℝ) • (C -ᵥ P)"), v / uu, proof, u


def _arg_difference_core(alpha: str, beta: str, c: int) -> tuple:
    """Lines that close `toIcoMod two_pi_pos 0 (toIocMod two_pi_pos (-π) (β - α)) = ans` (β − α = ans + 2πc)."""
    return (f"obtain ⟨-, k, h3⟩ := (toIocMod_eq_iff Real.two_pi_pos (a := -π) (b := {beta} - {alpha})).1 rfl",
            "rw [toIcoMod_eq_iff]",
            f"refine ⟨⟨by positivity, by {_OPI}⟩, {_int_text('-k', c)}, ?_⟩",
            "push_cast [zsmul_eq_mul] at h3 ⊢",
            "linarith")


@_value_figure("synth_central_angle", ("n", "n"), "ℝ",
               "points a = e^{iα}, b = e^{iβ} of the unit circle: b/a = e^{i(β − α)} (`Complex.exp_sub`), its argument is "
               "β − α reduced to (−π, π] (`Complex.arg_exp_mul_I`), and the directed central angle AOB is that in "
               "[0, 2π) (question words: directed central angle AOB, arg(a), arg(b)); refs: arg(a), arg(b)")
def _central_angle(args, value):
    al, be = (_frac_of(_sv(x)) for x in args)
    ans = (be - al) % 360
    c = int((be - al - ans) / 360)
    da, db = _deg(_s(args[0])), _deg(_s(args[1]))
    sig = (f"(a b : ℂ) (h1 : a = Complex.exp (↑({da}) * Complex.I)) (h2 : b = Complex.exp (↑({db}) * Complex.I))")
    proof = ("rw [h1, h2, ← Complex.exp_sub, ← sub_mul, ← Complex.ofReal_sub, Complex.arg_exp_mul_I]",
             *_arg_difference_core(f"({da})", f"({db})", c))
    u = _lines("  intro v1 h", _cancel_pi("(h _ _ rfl rfl).symm.trans (t _ _ rfl rfl)"))
    return (_groups(sig), ("toIcoMod Real.two_pi_pos 0 (Complex.arg (b / a)) = ", _Hole(1, False), " * π / 180"),
            ans, proof, u)


@_value_figure("synth_spiral_angle", ("n", "n", "n", "n"), "ℝ",
               "the spiral similarity z ↦ a·z + c that sends A to C and B to D has a = (D − C)/(B − A); with "
               "B − A = |AB|·e^{iα} and D − C = |CD|·e^{iβ}, a = (|CD|/|AB|)·e^{i(β − α)} and its angle is β − α in "
               "[0, 2π) (`Complex.arg_real_mul`, `Complex.arg_exp_mul_I`) (question words: spiral similarity angle, AB "
               "at direction α, CD at direction β); refs: AB, α, CD, β")
def _spiral_angle(args, value):
    p, al, q, be = _sv(args[0]), _frac_of(_sv(args[1])), _sv(args[2]), _frac_of(_sv(args[3]))
    _pos_lengths("synth_spiral_angle", p, q)
    ans = (be - al) % 360
    c = int((be - al - ans) / 360)
    da, db = _deg(_s(args[1])), _deg(_s(args[3]))
    tp, tq = _s(args[0]), _s(args[2])
    sig = (f"(A B C D : ℂ) (h1 : B - A = {tp} * Complex.exp (↑({da}) * Complex.I)) "
           f"(h2 : D - C = {tq} * Complex.exp (↑({db}) * Complex.I))")
    proof = ("rw [h1, h2, mul_div_mul_comm, ← Complex.exp_sub, ← sub_mul, ← Complex.ofReal_sub, "
             f"show ({tq} : ℂ) / {tp} = (({tq} / {tp} : ℝ) : ℂ) by push_cast; ring, Complex.arg_real_mul _ (by norm_num), "
             "Complex.arg_exp_mul_I]",
             *_arg_difference_core(f"({da})", f"({db})", c))
    B = f"{tp} * Complex.exp (↑({da}) * Complex.I)"
    D = f"{tq} * Complex.exp (↑({db}) * Complex.I)"
    u = _lines("  intro v1 h",
               f"  have k1 : ({B}) - 0 = {B} := sub_zero _",
               f"  have k2 : ({D}) - 0 = {D} := sub_zero _",
               _cancel_pi("(h _ _ _ _ k1 k2).symm.trans (t _ _ _ _ k1 k2)"))
    return (_groups(sig), ("toIcoMod Real.two_pi_pos 0 (Complex.arg ((D - C) / (B - A))) = ", _Hole(1, False),
                           " * π / 180"), ans, proof, u)
