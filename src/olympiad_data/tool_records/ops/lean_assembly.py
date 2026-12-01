"""Lean ops of the proof-assembly band 28 (Spec 03, W-P28).

Band 28 asks to "assemble" a proof from checked leaves and then reports one value: the value one leaf computes
(an affine value, a CRT class, a combined case period, an opposite angle, a twice-area witness). The ops below
state that leaf as the object the question names and prove it. The assembly words (`L1`, `verified_by:`,
`assemble:`) are DSL wording and are not in any statement. Lanes whose answer is a copy, a fixture status or a
two-instance verdict have no op (the family file's coverage rows say why).

One statement form per concept (STYLE §5.6; W-DUP): a leaf whose concept an earlier band already states uses that
band's op, not an op of this module. 28.1 (an affine value stated as data) uses `lean_competition.affine_value_data`
and 28.13 (twice a triangle's area) uses `lean.triangle_area2`.

Every op computes its value from the question's numbers and refuses a guess that names another value
(`value_disagrees`), and refuses references that are not an instance of the figure or system its proof assumes
(`op_arg_type`), so a false statement never reaches the kernel.

Why the ops take numbers. The band-28 questions write their data outside `$…$` (`Data: f(x)=21x+52; target=73.`,
`A=(0,0), B=(3,4)`), so the transcriber reads no math span; a question number (`nN`) is read in every template.

Three ops serve only the corrected siblings of `beside` lanes (`regular_graph_edge_count`,
`square_value_count_refutation`, `line_inversion_radius`): their questions are the family file's beside records.
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd

from olympiad_data.tool_records.ops.lean import (
    ATOM,
    LANE_TYPED,
    NO_BINDERS,
    LeanBuilt,
    LeanOpError,
    Lit,
    Term,
    _h,
    _lean_op,
    _one,
    _statement,
    is_least,
)
from olympiad_data.tool_records.ops.lean_proof import signed_ints

_U_EQ = "  intro v1 h\n  exact h.symm.trans t"
_U_FIRST = "  intro v1 h\n  exact h.1.symm.trans t.1"
_U_LEAST = "  intro v1 h\n  exact h.unique t"


# ---------------------------------------------------------------- shared checks

def _disagree(op: str, want, got) -> None:
    """Refuse a guess that is not the value the question's numbers give."""
    if want != got:
        raise LeanOpError("value_disagrees", f"{op}: the question's numbers give {want}; the guess is {got}")


def _guess(op: str, value) -> Fraction:
    """The rational a one-hole guess writes (`Lit` text `-13`, `4/3`, `1585`)."""
    v = _one(value)
    if len(v) != 1:
        raise LeanOpError("op_typing", f"{op} takes one hole, got {len(v)}")
    text = v[0].text if isinstance(v[0], Lit) else str(v[0])
    try:
        return Fraction(text.replace(" ", ""))
    except ValueError:
        raise LeanOpError("op_value", f"{op}: the hole {text!r} is not a rational literal") from None


# ---------------------------------------------------------------- 28.9: the period of a joint residue case split

@_lean_op("joint_residue_period", ("n", "n"), LANE_TYPED, "ℕ",
          "the case split of n by its residues mod m₁ and mod m₂ repeats with least period lcm(m₁, m₂): `IsLeast` "
          "of the positive shifts that keep both residues, the lcm a member by `omega`, every member at least it "
          "by `omega` at n = 0 (question words: residue case coverage mod m₁ and mod m₂, combined period, coverage "
          "period, lcm(m₁,m₂)); refs: m₁, m₂")
def _joint_residue_period(args, value):
    op = "joint_residue_period"
    m1, m2 = signed_ints(op, args)
    if min(m1, m2) < 2 or m1 == m2:
        raise LeanOpError("op_arg_type", f"{op}: needs two distinct moduli ≥ 2, got {m1}, {m2}")
    period = m1 * m2 // gcd(m1, m2)
    _disagree(op, Fraction(period), _guess(op, value))
    s = Term(f"{{v : ℕ | 0 < v ∧ ∀ n : ℕ, (n + v) % {m1} = n % {m1} ∧ (n + v) % {m2} = n % {m2}}}", ATOM)
    st = is_least(s, _one(value)[0], "ℕ")
    proof = ("refine ⟨⟨by norm_num, fun (n : ℕ) => by omega⟩, fun (v : ℕ) h1 => ?_⟩", "obtain ⟨h2, h3⟩ := h1",
             "have h4 := h3 0", "omega")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LEAST)


# ---------------------------------------------------------------- 28.6 beside: the edges of a regular graph

def _circulant_offsets(v: int, d: int) -> list:
    """Offsets of a d-regular circulant graph on v vertices: 1..⌊d/2⌋, and v/2 when d is odd (v even)."""
    offs = list(range(1, d // 2 + 1))
    if d % 2:
        offs.append(v // 2)
    return offs


@_lean_op("regular_graph_edge_count", ("n", "n"), LANE_TYPED, "ℕ",
          "a d-regular simple graph on V vertices has Vd/2 edges: the degree sum is twice the edge count "
          "(`SimpleGraph.sum_degrees_eq_twice_card_edges`) and every degree is d; `u` pins the value with a "
          "d-regular circulant graph decided by the kernel (question words: d-regular simple graph, V vertices, "
          "how many edges); refs: d, V. Vd odd or d ≥ V has no such graph and is refused")
def _regular_graph_edge_count(args, value):
    op = "regular_graph_edge_count"
    d, v = signed_ints(op, args)
    if not (1 <= d < v <= 30) or (v * d) % 2:
        raise LeanOpError("op_arg_type", f"{op}: no {d}-regular simple graph on {v} vertices (or V > 30 for the kernel)")
    _disagree(op, Fraction(v * d // 2), _guess(op, value))
    binders = (NO_BINDERS.data("G", f"SimpleGraph (Fin {v})").inst("DecidableRel G.Adj")
               .hyp(Term(f"G.IsRegularOfDegree {d}", ATOM)))
    st = _statement("value", "eq", binders, ("G.edgeFinset.card = ", _h(1)), _one(value), "ℕ")
    proof = ("have h2 := G.sum_degrees_eq_twice_card_edges", f"rw [Finset.sum_congr rfl fun (x : Fin {v}) _ => h1.degree_eq x] at h2",
             "simp at h2", "omega")
    offs = ", ".join(str(o) for o in _circulant_offsets(v, d))
    u = (f"  intro v1 h\n  let G : SimpleGraph (Fin {v}) := SimpleGraph.fromRel fun (i j : Fin {v}) => ((j : ℕ) + {v} - i) % {v} "
         f"∈ ({{{offs}}} : Finset ℕ)\n  have h1 : G.IsRegularOfDegree {d} := by\n    intro x\n    decide +revert\n"
         f"  exact (h G h1).symm.trans (t G h1)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 28.10 beside: the squares mod M, and a refuted one

@_lean_op("square_value_count_refutation", ("n", "n", "n"), LANE_TYPED, "ℕ",
          "x² mod M takes as many values as the image of `Finset.range M` under n ↦ n² mod M, and a residue t "
          "outside that image is no square of `ZMod M`; both conjuncts are decided (question words: refute "
          "x² ≡ t (mod M), count the distinct values of x² mod M); refs: the exponent 2, t, M")
def _square_value_count_refutation(args, value):
    op = "square_value_count_refutation"
    e, t, m = signed_ints(op, args)
    if e != 2:
        raise LeanOpError("op_arg_type", f"{op}: the exponent is {e}, not 2")
    if not (2 <= m <= 100) or not (0 <= t < m):
        raise LeanOpError("op_arg_type", f"{op}: needs 0 ≤ t < M ≤ 100, got t = {t}, M = {m}")
    squares = {k * k % m for k in range(m)}
    if t in squares:
        raise LeanOpError("op_arg_type", f"{op}: {t} is a square mod {m}; there is nothing to refute")
    _disagree(op, Fraction(len(squares)), _guess(op, value))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"((Finset.range {m}).image (fun n : ℕ => n ^ 2 % {m})).card = ", _h(1),
                     f" ∧ ∀ x : ZMod {m}, x ^ 2 ≠ {t}"), _one(value), "ℕ")
    return LeanBuilt(st, ("exact ⟨by decide +kernel, by decide +kernel⟩",), uniqueness_proof=_U_FIRST)


# ---------------------------------------------------------------- 28.11 beside: the image of a line under inversion

@_lean_op("line_inversion_radius", ("n", "n", "n", "n"), LANE_TYPED, "ℝ",
          "the inversion in the circle about O = (0, 0) of radius R maps the line x = d (0 < d) onto the circle "
          "through O with centre (R²/(2d), 0) and radius R²/(2d): unfold `EuclideanGeometry.inversion`, write ‖p‖² "
          "on the line, clear the denominators, `ring`; `u` reads the image of the foot (d, 0), the point (R²/d, 0) "
          "(question words: inversion centre O radius R, line x = d, image circle through O, its radius); refs: "
          "O's coordinates, R, d")
def _line_inversion_radius(args, value):
    op = "line_inversion_radius"
    ox, oy, r, d = signed_ints(op, args)
    if (ox, oy) != (0, 0):
        raise LeanOpError("op_arg_type", f"{op}: the centre ({ox}, {oy}) is not the origin")
    if r < 1 or d < 1:
        raise LeanOpError("op_arg_type", f"{op}: needs R ≥ 1 and a line x = d with d ≥ 1, got R = {r}, d = {d}")
    want = Fraction(r * r, 2 * d)
    _disagree(op, want, _guess(op, value))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"∀ p : EuclideanSpace ℝ (Fin 2), p 0 = {d} → dist (EuclideanGeometry.inversion 0 {r} p) !₂[",
                     _h(1), ", 0] = ", _h(1)), _one(value), "ℝ")
    proof = (
        "intro p h1",
        f"have h2 : ‖p‖ ^ 2 = {d * d} + p 1 ^ 2 := by",
        "  rw [EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity), Fin.sum_univ_two, h1]",
        "  norm_num",
        "have h3 : 0 < ‖p‖ ^ 2 := by rw [h2]; positivity",
        "rw [EuclideanGeometry.inversion, dist_zero_right, EuclideanSpace.dist_eq, "
        "Real.sqrt_eq_iff_mul_self_eq (by positivity) (by norm_num), Fin.sum_univ_two]",
        "simp only [vsub_eq_sub, sub_zero, vadd_eq_add, add_zero, PiLp.smul_apply, smul_eq_mul, Real.dist_eq, "
        "sq_abs, h1, div_pow]",
        "simp only [Matrix.cons_val_zero, Matrix.cons_val_one, h2]",
        "field_simp",
        "ring",
    )
    u = (f"  intro v1 h\n  have h1 := h !₂[{d}, 0] (by simp)\n"
         "  rw [EuclideanGeometry.inversion, dist_zero_right, EuclideanSpace.dist_eq] at h1\n"
         "  simp [Fin.sum_univ_two, EuclideanSpace.norm_eq] at h1\n"
         "  have h2 : 0 ≤ v1 := h1 ▸ abs_nonneg _\n"
         "  rcases (abs_eq h2).1 h1 with h3 | h3 <;> nlinarith")
    return LeanBuilt(st, proof, uniqueness_proof=u)
