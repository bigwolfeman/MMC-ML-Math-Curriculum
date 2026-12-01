"""Lean ops of bands 63 (radian trigonometry) and 64 (projective, inversive, spherical and hyperbolic geometry)
(Spec 03, W-G63).

Band 63 reuses the band-10 trig and conversion ops of `lean_geometry.py` wherever the concept is the same (one op
per concept, STYLE §5.6): `degrees_to_radians`, `radians_to_degrees_m`, `coterminal_m`, `tan_value_m`. Band 64
reuses `invertible_matrix_verdict` (band 11), `inversion_image_distance` and `inversion_radius` (band 10) and
`synth_inversion_circle_line_distance` (band 21). This module adds the concepts no other module has an op for:

- the unit-circle point `(cos t, sin t)` of an exact angle (63.5), stated as the two exact values;
- the reference angle and the quadrant signs of an angle (63.6): the reference angle is `Real.arccos |Real.cos t|`
  (the acute angle whose cosine is |cos t|), and each sign is an order relation of `Real.cos t` or `Real.sin t`
  with 0, so the eight sign patterns are eight statements;
- incidence `l ⬝ᵥ P`, projective equivalence `∃ k ≠ 0, P = k • Q` and its scale (64.1);
- the image dot product, `|det A|`, the area scale factor and the image area of a linear map (64.4, 64.12);
- the pole and the value of a Möbius map (64.6, 64.12);
- the open unit disk as `Metric.ball 0 1` (64.8) and the distance of the upper half-plane `UpperHalfPlane` (64.8);
- the area of a section of the cone and the volume of the solid cone as Lebesgue measures (64.11, 64.13);
- the length ratio of a similarity and the family (Euclidean, similarity, affine) of a 2×2 matrix, as statements
  about `‖Matrix.toEuclideanLin A x‖` (64.12).

Arc length, sector area, the rotation rates of 63.7 and the cross ratio are Python (`curved.py`): Mathlib defines
none of them, so a Lean statement would be the formula itself, an arithmetic shadow (STYLE A.2 C-14).

Each op computes its value or its outcome from the question and refuses a guess that names another
(`value_disagrees`, `verdict_disagrees`), so a false statement never reaches the kernel.
"""
from __future__ import annotations

import math
from fractions import Fraction

from olympiad_data.tool_records.ops import lean as L
from olympiad_data.tool_records.ops.lean import (
    ATOM,
    LANE_TYPED,
    NO_BINDERS,
    REL,
    LeanBuilt,
    LeanOpError,
    Lit,
    Term,
    _h,
    _Hole,
    _lean_op,
    _one,
    _statement,
)
from olympiad_data.tool_records.ops.lean_geometry import (
    _agree,
    _angle_of_span,
    _pi_text,
    _qualify_pi,
    _sympy,
    _trig_proof,
    _trig_value,
    _verdict_op,
)
from olympiad_data.tool_records.ops.lean_inequality import (
    _check_value,
    _definition,
    _frac_node,
    _is_int,
    _lean,
    _node,
    _syms,
    _value,
)
from olympiad_data.tool_records.ops.lean_linalg import (
    _decided,
    _disagree,
    _lit,
    _matrix,
    _par,
    _vec,
    _vector,
)
from olympiad_data.tool_records.ops.lean_proof import signed_ints

_PI = "by linarith [Real.pi_pos]"


# ---------------------------------------------------------------- 63.5: the unit-circle point (cos t, sin t)

@_lean_op("unit_circle_point", ("m",), LANE_TYPED, "ℝ ; ℝ",
          "the point (cos t, sin t) of the unit circle at an exact angle t: `Real.cos t` and `Real.sin t`, each "
          "rewritten into Mathlib's period, reduction and exact-value lemmas (question words: the unit-circle "
          "coordinate (cos t, sin t) at t); refs: the angle `t=…`")
def _unit_circle_point(args, value):
    a = _angle_of_span(args[0])
    vals = _one(value)
    if len(vals) != 2:
        raise LeanOpError("op_value", f"unit_circle_point: two values (cos t, sin t), got {len(vals)}")
    lits = [_agree("unit_circle_point", _trig_value(fn, a), [v]) for fn, v in zip(("cos", "sin"), vals)]
    arg = _qualify_pi(a.term.arg())
    st = _statement("value", "eqs", NO_BINDERS,
                    (f"Real.cos {arg} = ", _h(1), f" ∧ Real.sin {arg} = ", _h(2)), vals, "ℝ ; ℝ")
    proof = ["constructor"]
    for fn, lit in zip(("cos", "sin"), lits):
        lines = [_qualify_pi(ln) for ln in _trig_proof(fn, a, lit)]
        proof += ["· " + lines[0]] + ["  " + ln for ln in lines[1:]]
    u = "  intro v1 v2 h\n  exact ⟨h.1.symm.trans t.1, h.2.symm.trans t.2⟩"
    return LeanBuilt(st, tuple(proof), uniqueness_proof=u)


# ---------------------------------------------------------------- 63.6: the reference angle and the quadrant signs

# The DSL's sign patterns of (cos t, sin t): each sign is a relation of the value with 0.
_REL = {"+": "0 < {f}", "−": "{f} < 0", "0": "{f} = 0"}
SIGN_PATTERNS = ("(+ +)", "(− +)", "(− −)", "(+ −)", "(+ 0)", "(0 +)", "(− 0)", "(0 −)")
REF_OUTCOMES = tuple(f"$0; {s}" for s in SIGN_PATTERNS)


def _quadrant(r: Fraction) -> tuple:
    """(sign pattern, reference angle as a multiple of π, the form t is rewritten into, whole turns k, the shape)
    of the angle r·π: t = form + k·2π with form `A` (I), `π - A` (II), `A + π` (III) or `-(A)` (IV), A the
    reference angle, or `0`, `π / 2`, `π`, `-(π / 2)` on an axis."""
    u = r % 2
    k = (r - u) / 2
    if (2 * u).denominator == 1:
        idx = int(2 * u)
        sign = ("(+ 0)", "(0 +)", "(− 0)", "(0 −)")[idx]
        form = ("0", "π / 2", "π", "-(π / 2)")[idx]
        return sign, Fraction(idx % 2, 2), form, k + (1 if idx == 3 else 0), ("IV" if idx == 3 else "I")
    if u < Fraction(1, 2):
        return "(+ +)", u, _pi_text(u), k, "I"
    if u < 1:
        return "(− +)", 1 - u, f"π - {_pi_text(1 - u)}", k, "II"
    if u < Fraction(3, 2):
        return "(− −)", u - 1, f"{_pi_text(u - 1)} + π", k, "III"
    return "(+ −)", 2 - u, f"-({_pi_text(2 - u)})", k + 1, "IV"


# shape: (cos lemma, sin lemma, cos negated, sin negated)
_SHAPE_LEMMA = {"I": (None, None, False, False),
                "II": ("Real.cos_pi_sub", "Real.sin_pi_sub", True, False),
                "III": ("Real.cos_add_pi", "Real.sin_add_pi", True, True),
                "IV": ("Real.cos_neg", "Real.sin_neg", False, True)}


def _reduction(t_text: str, form: str, k: Fraction, shape: str) -> tuple:
    """(cos rewrite lemmas, sin rewrite lemmas, cos negated, sin negated, the `show` that rewrites t, or None when
    t is written as the form already): `Real.cos t` and `Real.sin t` as ± the value at the reference angle."""
    target = form if k == 0 else f"{form} + ({int(k)} : ℤ) * (2 * π)"
    if target == t_text:
        show = None
    else:
        show = f"show {t_text} = {target} by ring" if k == 0 else f"show {t_text} = {target} by push_cast; ring"
    cl, sl, cneg, sneg = _SHAPE_LEMMA[shape]
    cos_l = (["Real.cos_add_int_mul_two_pi"] if k != 0 else []) + ([cl] if cl else [])
    sin_l = (["Real.sin_add_int_mul_two_pi"] if k != 0 else []) + ([sl] if sl else [])
    return cos_l, sin_l, cneg, sneg, show


def _ref_statement(t_arg: str, sign: str, values) -> object:
    cs, ss = sign[1:-1].split(" ")
    parts = (f"Real.arccos |Real.cos {t_arg}| = ", _h(1),
             " ∧ " + _REL[cs].format(f=f"Real.cos {t_arg}") + " ∧ " + _REL[ss].format(f=f"Real.sin {t_arg}"))
    return _statement("value", "eqs", NO_BINDERS, parts, values, "ℝ")


@_lean_op("reference_angle_signs", ("m",), LANE_TYPED, "ℝ",
          "the reference angle of t, `Real.arccos |Real.cos t|` (the angle in [0, π/2] whose cosine is |cos t|), "
          "and the signs of (cos t, sin t) as order relations with 0: t is reduced by whole turns "
          "(`Real.cos_add_int_mul_two_pi`) and by its quadrant (`Real.cos_pi_sub`, `Real.cos_add_pi`, "
          "`Real.cos_neg`) to the reference angle, where cos and sin are positive (`Real.cos_pos_of_mem_Ioo`, "
          "`Real.sin_pos_of_pos_of_lt_pi`) and `Real.arccos_cos` returns it (question words: the reference angle "
          "and the signs of (cos t, sin t), the quadrant signs, at t); refs: the angle `t=…`", kind="verdict")
def _reference_angle_signs(args, outcome, value):
    op = "reference_angle_signs"
    a = _angle_of_span(args[0])
    if a.r == 0:
        raise LeanOpError("op_arg_type", f"{op}: t = 0 has no turn, quadrant or reference to find")
    sign, ref, form, k, shape = _quadrant(a.r)
    decided = f"$0; {sign}"
    if outcome not in REF_OUTCOMES:
        raise LeanOpError("verdict_outcome", f"{op} decides one of {list(REF_OUTCOMES)}, not {outcome!r}")
    if outcome != decided:
        raise LeanOpError("verdict_disagrees", f"{op}: t = {a.text} gives the signs {sign}; the guess names "
                                               f"{outcome!r}")
    sp = _sympy()
    ref_val = sp.Rational(ref.numerator, ref.denominator) * sp.pi
    lit = _agree(op, ref_val, value)
    t_text, t_arg = a.text, a.term.arg()
    ref_text = _pi_text(ref)
    cos_l, sin_l, cneg, sneg, show = _reduction(t_text, form, k, shape)
    axis = sign.count("0") == 1
    proof = []
    if axis:
        cval = {"0": "1", "π / 2": "0", "π": "-1", "-(π / 2)": "0"}[form]
        sval = {"0": "0", "π / 2": "1", "π": "0", "-(π / 2)": "-1"}[form]
        base = {"0": "zero", "π / 2": "pi_div_two", "π": "pi", "-(π / 2)": "pi_div_two"}[form]
        for n, (fn, lem, v) in enumerate((("cos", cos_l, cval), ("sin", sin_l, sval)), start=1):
            rw = ([show] if show else []) + lem + [f"Real.{fn}_{base}"]
            proof.append(f"have h{n} : Real.{fn} {t_arg} = {v} := by")
            proof.append(f"  rw [{', '.join(rw)}]")
        proof += ["rw [h1, h2]", "norm_num [Real.arccos_zero, Real.arccos_one]"]
    else:
        reduce = show is not None or cos_l
        if reduce:
            for n, (fn, lem, neg) in enumerate((("cos", cos_l, cneg), ("sin", sin_l, sneg)), start=1):
                rhs = f"-Real.{fn} ({ref_text})" if neg else f"Real.{fn} ({ref_text})"
                rw = ([show] if show else []) + lem
                proof.append(f"have h{n} : Real.{fn} {t_arg} = {rhs} := by")
                proof.append(f"  rw [{', '.join(rw)}]")
        n0 = 3 if reduce else 1
        proof.append(f"have h{n0} : 0 < Real.cos ({ref_text}) := Real.cos_pos_of_mem_Ioo ⟨{_PI}, {_PI}⟩")
        proof.append(f"have h{n0 + 1} : 0 < Real.sin ({ref_text}) := Real.sin_pos_of_pos_of_lt_pi ({_PI}) ({_PI})")
        if reduce:
            proof.append("refine ⟨?_, by linarith, by linarith⟩")
            head = ["h1", "abs_neg"] if cneg else ["h1"]
        else:
            proof.append(f"refine ⟨?_, h{n0}, h{n0 + 1}⟩")
            head = []
        proof.append(f"rw [{', '.join(head + [f'abs_of_pos h{n0}', f'Real.arccos_cos ({_PI}) ({_PI})'])}]")
    own = _ref_statement(t_arg, sign, [Lit(lit)])
    others, refutes = [], []
    for o in REF_OUTCOMES:
        if o == outcome:
            continue
        others.append((o, _ref_statement(t_arg, o[4:], [Lit("0")])))
        refutes.append((o, ("rintro ⟨v1, k1, k2, k3⟩", "linarith [t.2.1, t.2.2]")))
    u = "  intro v1 h\n  exact h.1.symm.trans t.1"
    return LeanBuilt(own, tuple(proof), uniqueness_proof=u, others=tuple(others), refutes=tuple(refutes))


# ================================================================ band 64: homogeneous coordinates, affine maps,
# Möbius maps. The questions write points and lines of the projective plane as `[x:y:z]` and `(a,b,c)` and 2×2
# matrices as `(a,b;c,d)` or `[[a,b],[c,d]]`, which no `$…$` reading takes, so these ops read the question's
# numbers (`nN`, with their signs) in the order the op line names.

def _vec_q(xs: list, carrier: str) -> str:
    """`![(-4 : ℤ), -3, -3]`: the first entry carries the vector's type (STYLE §5.2)."""
    head = f"({_lit(xs[0])} : {carrier})"
    return "![" + ", ".join([head] + [_lit(x) for x in xs[1:]]) + "]"


def _mat_q(a: list, carrier: str) -> str:
    """`!![(5 : ℝ), -1; 6, 5]` of the entries a11, a12, a21, a22."""
    return f"!![({_lit(a[0])} : {carrier}), {_lit(a[1])}; {_lit(a[2])}, {_lit(a[3])}]"


def _det2(a: list) -> int:
    return a[0] * a[3] - a[1] * a[2]


# ---------------------------------------------------------------- 64.1: the incidence value l(P) = ax + by + cz

@_lean_op("incidence_value", ("n",) * 6, LANE_TYPED, "ℤ",
          "the incidence value l(P) = ax + by + cz of the point P = [x:y:z] and the line l = (a,b,c) is the dot "
          "product `l ⬝ᵥ P` (`dotProduct`, summed over `Fin 3`) (question words: the incidence value l(P), "
          "l(P)=ax+by+cz); refs: x, y, z of P, then a, b, c of l")
def _incidence_value(args, value):
    p, l = signed_ints("incidence_value", args[:3]), signed_ints("incidence_value", args[3:])
    _disagree("incidence_value", [sum(x * y for x, y in zip(l, p))], value)
    st = _statement("value", "eq", NO_BINDERS, (f"{_vec_q(l, 'ℤ')} ⬝ᵥ {_vec(p)} = ", _h(1)), _one(value), "ℤ")
    return LeanBuilt(st, ("simp [dotProduct, Fin.sum_univ_three]",), uniqueness_proof=None)


# ---------------------------------------------------------------- 64.1: P ~ Q, and the scale k with P = kQ

def _proj_point(op: str, args) -> list:
    v = signed_ints(op, args)
    if not any(v):
        raise LeanOpError("op_arg_type", f"{op}: [0:0:0] is no point of the projective plane")
    return v


def _scale(p: list, q: list):
    """k with p = k q, or None."""
    j = next(i for i in range(3) if q[i] != 0)
    k = Fraction(p[j], q[j])
    return k if all(Fraction(p[i]) == k * q[i] for i in range(3)) else None


def _components(p: list, q: list, k: str, skip_zero: bool) -> tuple:
    """`have h<i> : (p_i : ℚ) = k * q_i := by simpa using congrFun h3 i` for the coordinates that say something
    (a coordinate with p_i = q_i = 0 is `0 = k * 0`, which `simp` closes alone and `simpa` flags)."""
    out = []
    for i in range(3):
        if skip_zero and p[i] == 0 and q[i] == 0:
            continue
        out.append(f"have h{4 + i} : ({_lit(p[i])} : ℚ) = {k} * {_par(q[i])} := by simpa using congrFun h3 {i}")
    return tuple(out)


_TRUE, _FALSE = "true", "false"


@_lean_op("projective_equivalent", ("n",) * 6, LANE_TYPED, "",
          "two coordinate triples name the same point of the projective plane, P ~ Q, when P = k • Q for some "
          "k ≠ 0: true with the k, false when the coordinate equations p_i = k q_i have no common solution "
          "(`congrFun`, `linarith`) (question words: the truth value of P~Q, check P~Q); refs: P, then Q",
          kind="verdict")
def _projective_equivalent(args, outcome, value):
    op = "projective_equivalent"
    if value:
        raise LeanOpError("op_typing", f"{op} states a label outcome, which has no holes; got {len(value)}")
    p, q = _proj_point(op, args[:3]), _proj_point(op, args[3:])
    k = _scale(p, q)
    _decided(op, outcome, _TRUE if k is not None else _FALSE, (_TRUE, _FALSE), f"P = {k} • Q" if k else "no k")
    claim = f"∃ k : ℚ, k ≠ 0 ∧ {_vec_q(p, 'ℚ')} = k • {_vec(q)}"
    yes = L.Statement("verdict", "prop", NO_BINDERS, (claim,))
    no = L.Statement("verdict", "prop", NO_BINDERS, (f"¬ ({claim})",))
    if outcome == _TRUE:
        proof = (f"refine ⟨{_par(k)}, by norm_num, ?_⟩", "ext i", "fin_cases i <;> norm_num")
        return LeanBuilt(yes, proof, others=((_FALSE, no),), refutes=((_FALSE, ("intro h3", "exact h3 t")),))
    proof = ("rintro ⟨k, h2, h3⟩",) + _components(p, q, "k", True) + ("linarith",)
    return LeanBuilt(no, proof, others=((_TRUE, yes),), refutes=((_TRUE, ("intro h3", "exact t h3")),))


@_lean_op("projective_scale", ("n",) * 6, LANE_TYPED, "ℚ",
          "the scale k with P = k • Q of two coordinate triples of one projective point: `ext i; fin_cases i` "
          "checks each coordinate, and a coordinate with q_i ≠ 0 pins k (question words: find k with P=kQ, the "
          "scale k); refs: P, then Q")
def _projective_scale(args, value):
    op = "projective_scale"
    p, q = _proj_point(op, args[:3]), _proj_point(op, args[3:])
    k = _scale(p, q)
    if k is None:
        raise LeanOpError("op_arg_type", f"{op}: no k gives P = k • Q for P = {p}, Q = {q}")
    _disagree(op, [k], value)
    st = _statement("value", "eq", NO_BINDERS, (f"{_vec_q(p, 'ℚ')} = (", _h(1), f" : ℚ) • {_vec(q)}"),
                    _one(value), "ℚ")
    j = next(i for i in range(3) if q[i] != 0)
    u = (f"  intro v1 h3\n  have h4 : ({_lit(p[j])} : ℚ) = v1 * {_par(q[j])} := by simpa using congrFun h3 {j}\n"
         f"  linarith")
    return LeanBuilt(st, ("ext i", "fin_cases i <;> norm_num"), uniqueness_proof=u)


# ---------------------------------------------------------------- 64.4, 64.12: 2×2 matrices of affine maps

def _matrix_args(op: str, args) -> list:
    if len(args) < 4:
        raise LeanOpError("op_arity", f"{op}: the four entries a11, a12, a21, a22")
    return signed_ints(op, args[:4])


@_lean_op("image_dot", ("n",) * 8, LANE_TYPED, "ℤ",
          "the dot product T(u)·T(v) of the images of u and v under the linear map T(x) = A x: "
          "`Matrix.mulVec A u ⬝ᵥ Matrix.mulVec A v`, computed by `simp` over `Fin 2` (question words: the image "
          "dot product T(u)·T(v), give T(u)·T(v)); refs: a11, a12, a21, a22, then u, then v")
def _image_dot(args, value):
    op = "image_dot"
    a = _matrix_args(op, args)
    u, v = signed_ints(op, args[4:6]), signed_ints(op, args[6:8])
    tu = (a[0] * u[0] + a[1] * u[1], a[2] * u[0] + a[3] * u[1])
    tv = (a[0] * v[0] + a[1] * v[1], a[2] * v[0] + a[3] * v[1])
    _disagree(op, [tu[0] * tv[0] + tu[1] * tv[1]], value)
    m = _mat_q(a, "ℤ")
    st = _statement("value", "eq", NO_BINDERS,
                    (f"Matrix.mulVec {m} {_vec(u)} ⬝ᵥ Matrix.mulVec {m} {_vec(v)} = ", _h(1)), _one(value), "ℤ")
    return LeanBuilt(st, ("simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]",), uniqueness_proof=None)


_VOL = "MeasureTheory.volume"
_IMAGE_RW = "MeasureTheory.Measure.addHaar_image_linearMap"


@_lean_op("abs_det", ("n",) * 4, LANE_TYPED, "ℝ",
          "the absolute value of the determinant of a 2×2 matrix, `|Matrix.det A|` (`Matrix.det_fin_two_of`) "
          "(question words: compute |det(A)|); refs: a11, a12, a21, a22")
def _abs_det(args, value):
    a = _matrix_args("abs_det", args)
    _disagree("abs_det", [abs(_det2(a))], value)
    st = _statement("value", "eq", NO_BINDERS, (f"|Matrix.det {_mat_q(a, 'ℝ')}| = ", _h(1)), _one(value), "ℝ")
    return LeanBuilt(st, ("rw [Matrix.det_fin_two_of]", "norm_num"), uniqueness_proof=None)


@_lean_op("area_scale_factor", ("n",) * 4, LANE_TYPED, "ℝ",
          "the area scale factor of the linear map x ↦ A x of the plane: the c ≥ 0 with volume (A '' s) = c · "
          "volume s for every set s (`MeasureTheory.Measure.addHaar_image_linearMap`: c = |det A|); the unit "
          "square pins c (question words: the area scale factor, area'=|det(A)|area, the factor); refs: a11, a12, "
          "a21, a22")
def _area_scale_factor(args, value):
    op = "area_scale_factor"
    a = _matrix_args(op, args)
    if _det2(a) == 0:
        raise LeanOpError("op_arg_type", f"{op}: det A = 0, so every c ≤ 0 is a factor of `ENNReal.ofReal c`")
    _disagree(op, [abs(_det2(a))], value)
    lin = f"Matrix.toLin' {_mat_q(a, 'ℝ')}"
    st = _statement("value", "eq", NO_BINDERS,
                    (f"∀ s : Set (Fin 2 → ℝ), {_VOL} ({lin} '' s) = ENNReal.ofReal ", _Hole(1, True), f" * {_VOL} s"),
                    _one(value), "ℝ")
    proof = ("intro s", f"rw [{_IMAGE_RW}, LinearMap.det_toLin', Matrix.det_fin_two_of]", "norm_num")
    u = ("  intro v1 h\n"
         f"  have h3 : {_VOL} (Set.Icc (0 : Fin 2 → ℝ) 1) = 1 := by\n"
         "    rw [Real.volume_Icc_pi]\n"
         "    norm_num\n"
         "  have h4 := (h (Set.Icc 0 1)).symm.trans (t (Set.Icc 0 1))\n"
         "  rw [h3, mul_one, mul_one] at h4\n"
         "  have h5 : 0 ≤ v1 := by\n"
         "    by_contra h6\n"
         "    rw [ENNReal.ofReal_of_nonpos (le_of_lt (not_le.1 h6))] at h4\n"
         "    norm_num at h4\n"
         "  exact (ENNReal.ofReal_eq_ofReal_iff h5 (by norm_num)).1 h4")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("image_area", ("n",) * 5, LANE_TYPED, "ℝ",
          "the area of the image of a region of area S under x ↦ A x: every set s of volume S has an image of "
          "volume |det A| · S (`MeasureTheory.Measure.addHaar_image_linearMap`), read as a real number "
          "(`ENNReal.toReal`); a box of volume S pins it (question words: A maps a region of area S, the image "
          "area, area'); refs: a11, a12, a21, a22, then S")
def _image_area(args, value):
    op = "image_area"
    a = _matrix_args(op, args)
    (s,) = signed_ints(op, args[4:5])
    if s <= 0:
        raise LeanOpError("op_arg_type", f"{op}: the area {s} is not positive")
    _disagree(op, [abs(_det2(a)) * s], value)
    lin = f"Matrix.toLin' {_mat_q(a, 'ℝ')}"
    st = _statement("value", "eq", NO_BINDERS,
                    (f"∀ s : Set (Fin 2 → ℝ), {_VOL} s = {s} → ({_VOL} ({lin} '' s)).toReal = ", _h(1)),
                    _one(value), "ℝ")
    proof = ("intro s h1", f"rw [{_IMAGE_RW}, h1, LinearMap.det_toLin', Matrix.det_fin_two_of]", "norm_num")
    u = ("  intro v1 h\n"
         f"  have h3 : {_VOL} (Set.Icc (0 : Fin 2 → ℝ) ![{s}, 1]) = {s} := by\n"
         "    rw [Real.volume_Icc_pi]\n"
         "    norm_num [Fin.prod_univ_two]\n"
         "  rw [← h _ h3, t _ h3]")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 64.6, 64.12: Möbius maps w = (az + b)/(cz + d)

def _quotient(span):
    """(numerator node, denominator node) of `w=(…)/(…)` or a bare `(…)/(…)`."""
    node = _node(span)
    if node.kind == "rel" and node.text == "=":
        node = node.args[1]
    if node.kind != "div":
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not a quotient")
    return node.args


@_lean_op("mobius_pole", ("m",), LANE_TYPED, "ℝ",
          "the pole of w = (az + b)/(cz + d), the z where the denominator vanishes and the numerator does not: "
          "`{z : ℝ | cz + d = 0 ∧ az + b ≠ 0} = {v}` (question words: the pole of w, solve den=0, the z with w=∞); "
          "refs: the map `w=…`")
def _mobius_pole(args, value):
    op = "mobius_pole"
    num, den = _quotient(args[0])
    letters = _syms(den)
    if len(letters) != 1:
        raise LeanOpError("op_arg_type", f"{op}: the denominator has the letters {letters}, not one variable")
    z = letters[0]
    # cz + d is affine in z: its value at 0 and at 1 give d and c.
    d = _value(den, {z: _frac_node(Fraction(0))})
    c = _value(den, {z: _frac_node(Fraction(1))}) - d
    if c == 0:
        raise LeanOpError("op_arg_type", f"{op}: the denominator does not depend on {z}: no pole")
    root = -d / c
    if _value(num, {z: _frac_node(root)}) == 0:
        raise LeanOpError("op_arg_type", f"{op}: the numerator also vanishes at {root}: no pole")
    _disagree(op, [root], value)
    lhs = Term(f"{{{z} : ℝ | {_lean(den, {}, {}).text} = 0 ∧ {_lean(num, {}, {}).text} ≠ 0}}", ATOM)
    st = L.value_singleton(lhs, _one(value)[0], "ℝ")
    proof = (f"ext {z}", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "constructor",
             "· rintro ⟨h1, h2⟩", "  linarith", "· rintro rfl", "  norm_num")
    u = "  intro v1 h\n  exact Set.singleton_eq_singleton_iff.1 (h.symm.trans t)"
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("map_value", ("m", "m"), LANE_TYPED, "ℚ",
          "the value m(a) of a map the question defines, m(z) = …, at a number a: the body with z replaced by a, "
          "evaluated by `norm_num` over ℚ (question words: compute the image of a, find m(a), apply the map to "
          "z=a); refs: the definition `m(z)=…`, then the number a, `z=a` or `m(a)`")
def _map_value(args, value):
    op = "map_value"
    fn, var, body = _definition(args[0])
    at = _node(args[1])
    if at.kind == "rel" and at.text == "=" and at.args[0].kind == "sym" and at.args[0].text == var:
        at = at.args[1]
    elif at.kind == "call" and at.text == fn and len(at.args) == 1:
        at = at.args[0]
    if not _is_int(at):
        raise LeanOpError("op_arg_type", f"{op}: {args[1].ref} {args[1].text!r} is not a number, {var}=a or {fn}(a)")
    env = {var: at}
    _check_value(op, _value(body, env), value)
    st = _statement("value", "eq", NO_BINDERS, (f"{_lean(body, env, {'ascribe': 'ℚ'}).text} = ", _h(1)),
                    _one(value), "ℚ")
    return LeanBuilt(st, ("norm_num",), uniqueness_proof=None)


# ================================================================ band 64: the Euclidean plane `EuclideanSpace ℝ (Fin 2)`
# (STYLE §5.2, geometry C-01): the unit disk is `Metric.ball 0 1`, inversion is `EuclideanGeometry.inversion`, an
# area is `MeasureTheory.volume`, a length is the norm and a linear map is `Matrix.toEuclideanLin`.

_E2 = "EuclideanSpace ℝ (Fin 2)"


def _real_vec(xs: list) -> str:
    """`!₂[(1 : ℝ) / 2, 2 / 3]`: the first entry carries the type (STYLE §5.2)."""
    q = Fraction(xs[0])
    head = f"({q.numerator} : ℝ)" + (f" / {q.denominator}" if q.denominator != 1 else "")
    return "!₂[" + ", ".join([head] + [_lit(x) for x in xs[1:]]) + "]"


def _real_mat(a: list) -> str:
    """`!![(15 : ℝ), -8; 8, 15]` of the rows of a 2×2 matrix."""
    (p, q), (r, s) = a
    return f"!![({_lit(p)} : ℝ), {_lit(q)}; {_lit(r)}, {_lit(s)}]"


# ---------------------------------------------------------------- 64.8: the open unit disk D

@_verdict_op("unit_disk_verdict", ("d",), "true", "false",
             "a point lies in the Poincaré disk D, the open unit disk `Metric.ball 0 1` of the plane, exactly when "
             "‖P‖ < 1: `mem_ball_zero_iff`, `EuclideanSpace.norm_eq`, then x² + y² against 1 by `norm_num` "
             "(question words: check P∈D, D membership, evaluate x²+y²<1); refs: the point P")
def _unit_disk_verdict(args):
    p = _vector(args[0], 2)
    prop = Term(f"{_real_vec(p)} ∈ Metric.ball 0 1", REL)
    hp = ("rw [mem_ball_zero_iff, EuclideanSpace.norm_eq, Real.sqrt_lt' (by norm_num)]", "norm_num [Fin.sum_univ_two]")
    fp = ("rw [mem_ball_zero_iff, not_lt, EuclideanSpace.norm_eq, Real.le_sqrt (by norm_num) (by positivity)]",
          "norm_num [Fin.sum_univ_two]")
    return p[0] ** 2 + p[1] ** 2 < 1, NO_BINDERS, prop, "not", hp, fp


# ---------------------------------------------------------------- 64.11: the section of the cone x² + y² = z² at z = h

@_lean_op("cone_section_area", ("n",), LANE_TYPED, "ℝ",
          "the plane z = h cuts the cone x² + y² = z² in the circle x² + y² = h², which bounds the disk "
          "{x² + y² ≤ h²}; its area is its `MeasureTheory.volume` in the plane: the closed ball of radius h "
          "(`EuclideanSpace.volume_closedBall_fin_two`, πh²) (question words: section area at z=h, cut x²+y²=z² by "
          "the plane z=h); refs: h")
def _cone_section_area(args, value):
    op = "cone_section_area"
    (h,) = signed_ints(op, args)
    if h <= 0:
        raise LeanOpError("op_arg_type", f"{op}: the height {h} is not positive")
    lit = _agree(op, h * h * _sympy().pi, value)
    region = f"{{p : {_E2} | p 0 ^ 2 + p 1 ^ 2 ≤ {h} ^ 2}}"
    st = _statement("value", "eq", NO_BINDERS, (f"MeasureTheory.volume {region} = ENNReal.ofReal ", _Hole(1, True)),
                    _one(value), "ℝ")
    proof = (
        f"have h1 : {region} = Metric.closedBall 0 {h} := by",
        "  ext p",
        ("  simp only [Set.mem_setOf_eq, Metric.mem_closedBall, dist_zero_right, EuclideanSpace.norm_eq, "
         "Fin.sum_univ_two,"),
        "    Real.norm_eq_abs, sq_abs]",
        "  rw [Real.sqrt_le_left (by norm_num)]",
        ("rw [h1, EuclideanSpace.volume_closedBall_fin_two, ← ENNReal.ofReal_pow (by norm_num), "
         "← ENNReal.ofReal_mul (by positivity)]"),
        "norm_num",
    )
    u = ("  intro v1 h\n"
         "  have h1 := h.symm.trans t\n"
         "  have h2 : 0 ≤ v1 := by\n"
         "    by_contra h3\n"
         "    rw [ENNReal.ofReal_of_nonpos (le_of_lt (not_le.1 h3))] at h1\n"
         f"    have h4 : (0 : ℝ) < {lit} := by positivity\n"
         "    exact absurd h1.symm (by simpa using h4)\n"
         "  exact (ENNReal.ofReal_eq_ofReal_iff h2 (by positivity)).1 h1")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 64.12: lengths under x ↦ A x

def _gram(op: str, arg) -> tuple:
    """(rows of A, (a²+c², ab+cd, b²+d²)) of a 2×2 matrix structure A = [[a, b], [c, d]]: the entries of AᵀA."""
    a = _matrix(arg, (2, 2))
    (p, q), (r, s) = a
    if p * s - q * r == 0:
        raise LeanOpError("op_arg_type", f"{op}: det A = 0, so x ↦ A x is no affine bijection")
    return a, (p * p + r * r, p * q + r * s, q * q + s * s)


def _exact_root(op: str, n: Fraction) -> int:
    k = math.isqrt(int(n)) if n.denominator == 1 and n > 0 else -1
    if k < 0 or k * k != n:
        raise LeanOpError("op_arg_type", f"{op}: the length ratio √{n} is not an integer")
    return k


# The unfolding of `‖Matrix.toEuclideanLin A x‖` into the coordinates of A x, with no arithmetic lemma, so the same
# list rewrites every 2×2 literal matrix (a lemma that fires only on a 0 or 1 entry would be an unused simp argument,
# a warning in the kernel output, on the other matrices). `_UNFOLD` is for a variable x, `_UNFOLD_AT` for the squared
# norms at the fixed vectors (1, 0), (0, 1), (1, 1).
_UNFOLD = ("Matrix.toEuclideanLin, Matrix.ofLp_toLpLin, Matrix.toLin'_apply, Matrix.mulVec, dotProduct, Matrix.of_apply, "
           "Matrix.cons_val', Matrix.cons_val_fin_one, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one, "
           "Real.norm_eq_abs, sq_abs")
_UNFOLD_AT = ("mul_pow, EuclideanSpace.norm_sq_eq, Matrix.toEuclideanLin, Matrix.toLpLin_toLp, Matrix.toLin'_apply, "
              "Matrix.mulVec_cons, Matrix.mulVec_empty, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one, "
              "Matrix.cons_val_fin_one, Real.norm_eq_abs, sq_abs")


def _norm_scale_proof(k: int) -> tuple:
    """`‖A x‖ = k * ‖x‖` for every x, once AᵀA = k²I: both norms are square roots, and the radicands agree by `ring`."""
    return (("rw [EuclideanSpace.norm_eq, EuclideanSpace.norm_eq, "
             f"← Real.sqrt_sq (show (0 : ℝ) ≤ {k} by norm_num), ← Real.sqrt_mul (by norm_num)]"),
            "congr 1",
            f"simp only [{_UNFOLD}]",
            "ring")


@_lean_op("similarity_ratio", ("d",), LANE_TYPED, "ℝ",
          "the length ratio k of a similarity A of the plane: ‖A x‖ = k‖x‖ for every x (`Matrix.toEuclideanLin`, "
          "`EuclideanSpace.norm_eq`); AᵀA = k²I, so the two radicands agree by `ring`, and the unit vector pins k "
          "(question words: A fixes angles, its length ratio k, k with |A·v|=k|v|); refs: A")
def _similarity_ratio(args, value):
    op = "similarity_ratio"
    a, (m00, m01, m11) = _gram(op, args[0])
    if m01 != 0 or m00 != m11:
        raise LeanOpError("op_arg_type", f"{op}: AᵀA = [[{m00}, {m01}], [{m01}, {m11}]] is no multiple of I")
    k = _exact_root(op, Fraction(m00))
    _disagree(op, [k], value)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"∀ x : {_E2}, ‖Matrix.toEuclideanLin {_real_mat(a)} x‖ = ", _Hole(1, True), " * ‖x‖"),
                    _one(value), "ℝ")
    u = ("  intro v1 h\n"
         "  have h1 := (h (EuclideanSpace.single 0 1)).symm.trans (t (EuclideanSpace.single 0 1))\n"
         "  simpa using h1")
    return LeanBuilt(st, ("intro x",) + _norm_scale_proof(k), uniqueness_proof=u)


LENGTH_FAMILIES = ("Euclidean", "similarity", "affine")


@_lean_op("length_family", ("d",), LANE_TYPED, "",
          "what x ↦ A x does to distances: `Euclidean` when ‖A x‖ = ‖x‖ for every x, `similarity` when ‖A x‖ = k‖x‖ "
          "with k ≠ 1, `affine` when no k scales every length; decided by AᵀA (I, k²I, or neither). The affine "
          "outcome compares the squared images of (1, 0), (0, 1) and (1, 1) (question words: which family fixes "
          "dist, Euclidean, similarity, affine, classify it by what it does to dist(P,Q), use AᵀA to name the "
          "family); refs: A", kind="verdict")
def _length_family(args, outcome, value):
    op = "length_family"
    if value:
        raise LeanOpError("op_typing", f"{op} states a label outcome, which has no holes; got {len(value)}")
    a, (m00, m01, m11) = _gram(op, args[0])
    conformal = m01 == 0 and m00 == m11
    fam = "affine" if not conformal else "Euclidean" if m00 == 1 else "similarity"
    _decided(op, outcome, fam, LENGTH_FAMILIES, f"AᵀA = [[{m00}, {m01}], [{m01}, {m11}]]")
    image = f"‖Matrix.toEuclideanLin {_real_mat(a)} x‖"
    texts = {"Euclidean": f"∀ x : {_E2}, {image} = ‖x‖",
             "similarity": f"∃ k : ℝ, k ≠ 1 ∧ ∀ x : {_E2}, {image} = k * ‖x‖",
             "affine": f"¬ ∃ k : ℝ, ∀ x : {_E2}, {image} = k * ‖x‖"}
    st = {lab: L.Statement("verdict", "prop", NO_BINDERS, (txt,)) for lab, txt in texts.items()}
    e0 = "(EuclideanSpace.single 0 1)"
    if fam == "Euclidean":
        proof = ("intro x", "rw [EuclideanSpace.norm_eq, EuclideanSpace.norm_eq]", "congr 1",
                 f"simp only [{_UNFOLD}]", "ring")
        refutes = {"similarity": ("rintro ⟨k, h1, h2⟩", f"have h3 := (h2 {e0}).symm.trans (t {e0})", "simp at h3",
                                  "exact h1 h3"),
                   "affine": ("intro h1", "exact h1 ⟨1, fun x => by rw [one_mul, t x]⟩")}
    elif fam == "similarity":
        k = _exact_root(op, Fraction(m00))
        proof = (f"refine ⟨{k}, by norm_num, fun x => ?_⟩",) + _norm_scale_proof(k)
        refutes = {"Euclidean": ("intro h1", "obtain ⟨k, h2, h3⟩ := t", f"have h4 := (h3 {e0}).symm.trans (h1 {e0})",
                                 "simp at h4", "exact h2 h4"),
                   "affine": ("intro h1", "obtain ⟨k, h2, h3⟩ := t", "exact h1 ⟨k, h3⟩")}
    else:
        proof = ("rintro ⟨k, h1⟩",
                 "have h2 := congrArg (· ^ 2) (h1 !₂[1, 0])",
                 "have h3 := congrArg (· ^ 2) (h1 !₂[0, 1])",
                 "have h4 := congrArg (· ^ 2) (h1 !₂[1, 1])",
                 f"simp only [{_UNFOLD_AT}] at h2 h3 h4",
                 "norm_num at h2 h3 h4",
                 "linarith")
        refutes = {"Euclidean": ("intro h1", "exact t ⟨1, fun x => by rw [one_mul, h1 x]⟩"),
                   "similarity": ("rintro ⟨k, h1, h2⟩", "exact t ⟨k, h2⟩")}
    others = tuple((lab, st[lab]) for lab in LENGTH_FAMILIES if lab != fam)
    return LeanBuilt(st[fam], proof, others=others, refutes=tuple((lab, refutes[lab]) for lab, _ in others))


# ---------------------------------------------------------------- 64.8: the distance of the upper half-plane ℍ

@_lean_op("half_plane_distance", ("n", "n"), LANE_TYPED, "ℝ",
          "the hyperbolic distance of two points ai, bi on the imaginary axis of the upper half-plane is "
          "|log(b/a)| (`UpperHalfPlane.dist_of_re_eq`, Mathlib's metric on `UpperHalfPlane`); the statement holds "
          "exp d, since `Real.log` is not injective on ℝ and `Real.exp` is (question words: the distance in H "
          "between ai and bi, vertical H distance); refs: a, b")
def _half_plane_distance(args, value):
    op = "half_plane_distance"
    a, b = signed_ints(op, args)
    if a <= 0 or b <= 0 or a == b:
        raise LeanOpError("op_arg_type", f"{op}: {a}i and {b}i are not two distinct points of the upper half-plane")
    hi, lo = max(a, b), min(a, b)
    _disagree(op, [Fraction(hi, lo)], value)

    def pt(k: int) -> str:
        return f"UpperHalfPlane.mk ({k} * Complex.I) (by simp)"

    st = _statement("value", "eq", NO_BINDERS, (f"Real.exp (dist ({pt(a)}) ({pt(b)})) = ", _h(1)), _one(value), "ℝ")
    swap = "dist_comm, " if a < b else ""
    proof = (f"rw [{swap}UpperHalfPlane.dist_of_re_eq (by simp), Real.dist_eq, ← Real.log_div (by simp) (by simp)]",
             "simp only [UpperHalfPlane.im, Complex.mul_im, Complex.I_re, Complex.I_im]",
             "norm_num",
             "rw [abs_of_pos (Real.log_pos (by norm_num)), Real.exp_log (by norm_num)]")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact h.symm.trans t")


# ---------------------------------------------------------------- 64.13: the solid cone below z = h

@_lean_op("cone_volume", ("n",), LANE_TYPED, "ℝ",
          "the solid cone x² + y² ≤ z², 0 ≤ z ≤ h, as a set of ℝ × ℝ² (z first, `MeasureTheory.Measure.volume_eq_prod`): "
          "each slice z is the closed disk of radius z (`EuclideanSpace.volume_closedBall_fin_two`), and the slices "
          "integrate to πh³/3 (`MeasureTheory.Measure.prod_apply`, `integral_pow`) (question words: the volume V of "
          "x²+y²=z² below z=h, cut at z=h, from z=0 to z=h); refs: h")
def _cone_volume(args, value):
    op = "cone_volume"
    (h,) = signed_ints(op, args)
    if h <= 0:
        raise LeanOpError("op_arg_type", f"{op}: the height {h} is not positive")
    lit = _agree(op, h ** 3 * _sympy().pi / 3, value)
    e2, cone = "ℝ × EuclideanSpace ℝ (Fin 2)", f"p.2 0 ^ 2 + p.2 1 ^ 2 ≤ p.1 ^ 2 ∧ 0 ≤ p.1 ∧ p.1 ≤ {h}"
    sliced = f"{{p : {e2} | p.1 ∈ Set.Icc 0 {h} ∧ p.2 ∈ Metric.closedBall 0 p.1}}"
    pre = f"(fun q : EuclideanSpace ℝ (Fin 2) => (z, q)) ⁻¹' {sliced}"
    st = _statement("value", "eq", NO_BINDERS,
                    (f"MeasureTheory.volume {{p : {e2} | {cone}}} = ENNReal.ofReal ", _Hole(1, True)), _one(value), "ℝ")
    proof = (
        f"have h1 : {{p : {e2} | {cone}}} = {sliced} := by",
        "  ext ⟨z, q⟩",
        "  simp only [Set.mem_setOf_eq, Set.mem_Icc, Metric.mem_closedBall, dist_zero_right]",
        "  constructor",
        "  · rintro ⟨h2, h3, h4⟩",
        "    refine ⟨⟨h3, h4⟩, ?_⟩",
        "    rw [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_le_left h3]",
        "    simpa [sq_abs] using h2",
        "  · rintro ⟨⟨h3, h4⟩, h2⟩",
        "    rw [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_le_left h3] at h2",
        "    exact ⟨by simpa [sq_abs] using h2, h3, h4⟩",
        "rw [h1, MeasureTheory.Measure.volume_eq_prod, MeasureTheory.Measure.prod_apply]",
        f"· have h2 : ∀ z : ℝ, MeasureTheory.volume ({pre}) =",
        f"      (Set.Icc (0 : ℝ) {h}).indicator (fun z : ℝ => ENNReal.ofReal (π * z ^ 2)) z := by",
        "    intro z",
        f"    by_cases h3 : z ∈ Set.Icc (0 : ℝ) {h}",
        "    · rw [Set.indicator_of_mem h3]",
        f"      have h4 : {pre} = Metric.closedBall 0 z := by",
        "        ext q",
        "        simp [h3.1, h3.2]",
        "      rw [h4, EuclideanSpace.volume_closedBall_fin_two, ← ENNReal.ofReal_pow h3.1,",
        "        ← ENNReal.ofReal_mul (by positivity), mul_comm]",
        "    · rw [Set.indicator_of_notMem h3]",
        f"      have h4 : {pre} = ∅ := by",
        "        ext q",
        "        simp only [Set.mem_preimage, Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false, not_and]",
        "        intro h5",
        "        exact absurd h5 h3",
        "      rw [h4, MeasureTheory.measure_empty]",
        "  simp_rw [h2]",
        "  rw [MeasureTheory.lintegral_indicator measurableSet_Icc, ← MeasureTheory.ofReal_integral_eq_lintegral_ofReal]",
        "  · congr 1",
        "    rw [MeasureTheory.integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le (by norm_num),",
        "      intervalIntegral.integral_const_mul, integral_pow]",
        "    ring",
        "  · exact (continuous_const.mul (continuous_pow 2)).integrableOn_Icc",
        "  · exact Filter.Eventually.of_forall (fun z : ℝ => by positivity)",
        ("· exact (measurable_fst measurableSet_Icc).inter (measurableSet_le (measurable_snd.dist measurable_const) "
         "measurable_fst)"),
    )
    u = ("  intro v1 h\n"
         "  have h1 := h.symm.trans t\n"
         "  have h2 : 0 ≤ v1 := by\n"
         "    by_contra h3\n"
         "    rw [ENNReal.ofReal_of_nonpos (le_of_lt (not_le.1 h3))] at h1\n"
         f"    have h4 : (0 : ℝ) < {lit} := by positivity\n"
         "    exact absurd h1.symm (by simpa using h4)\n"
         "  exact (ENNReal.ofReal_eq_ofReal_iff h2 (by positivity)).1 h1")
    return LeanBuilt(st, proof, uniqueness_proof=u)
