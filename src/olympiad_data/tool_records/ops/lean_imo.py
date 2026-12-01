"""Lean ops of the IMO-lite band 30 (Spec 03, W-P30).

Band 30 asks to "assemble" a short proof from checked leaves and reports one value the leaves combine into: the sum
of two values of an affine f, the two sides of a² + b² = (a − b)² + 2ab, the image of an affine f on a finite domain,
AB² + AC², and C(V, 2) from a regular graph and its complement. The ops below state that value as the object the
question names, with the route the question names (two values of f, both sides of the identity, the handshake count
of G and of its complement), and prove it. The assembly words (`leaf`, `proof graph`, `certified assembly`) are DSL
wording and are not in any statement.

Every op computes its value from the question's numbers and refuses a guess that names another value
(`value_disagrees`), and refuses references that are not an instance of the object its proof assumes
(`op_arg_type`), so a false statement never reaches the kernel.

Why the ops take numbers. The band-30 questions write their data outside `$…$` (`f(x)=38x+0, p=6, q=18`,
`A=(0,0), B=(38,0)`), so the transcriber reads no math span; a question number (`nN`) or a structure (`dN`) is read
in every template. A step the question writes (`1x`, `0x`, `+0`) stays in the statement (DESIGN-GUIDE N-45
amendment, N-58).

The lanes of 30.11 use `lean.triangle_area2`, and the beside siblings of 30.5, 30.7-30.10 and 30.12 use the ops of
earlier bands (`crt_system`, `origin_distance_sq`, `square_value_count_refutation`, `line_inversion_radius`): one
statement form per concept (STYLE §5.6).
"""
from __future__ import annotations

from fractions import Fraction

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops.lean import (
    ATOM,
    BINDER,
    LANE_TYPED,
    NO_BINDERS,
    LeanBuilt,
    LeanOpError,
    Term,
    _h,
    _lean_op,
    _one,
    _statement,
    number_term,
    structure_terms,
)
from olympiad_data.tool_records.ops.lean_meta import _disagree, _guess
from olympiad_data.tool_records.ops.lean_proof import signed_ints

_E2 = "EuclideanSpace ℝ (Fin 2)"
_U_FIRST = "  intro v1 h\n  exact h.1.symm.trans t.1"


def _nonneg(op: str, values: list) -> None:
    if any(v < 0 for v in values):
        raise LeanOpError("op_arg_type", f"{op}: the question's numbers {values} must be ≥ 0")


# ---------------------------------------------------------------- 30.1: f(p) + f(q) of an affine f

@_lean_op("affine_pair_sum", ("n", "n", "n", "n"), LANE_TYPED, "ℤ",
          "f(x) = ax + b on the integers at two stated points, summed: rewrite both values with the definition, "
          "then `norm_num` (question words: f(x) = ax + b, slope a and intercept b, f(p)+f(q), the two affine "
          "leaves summed, the total); refs: a, b, p, q. The definition is written as the question writes it, `1 * x`, "
          "`0 * x` and `+ 0` included (DESIGN-GUIDE N-45 amendment, N-58), in the form of `affine_value_data`")
def _affine_pair_sum(args, value):
    op = "affine_pair_sum"
    a, b, p, q = signed_ints(op, args)
    _nonneg(op, [a, b, p, q])
    _disagree(op, Fraction(a * p + b + a * q + b), _guess(op, value))
    body = f"{a} * x + {b}"
    binders = NO_BINDERS.data("f", "ℤ → ℤ").hyp(Term(f"∀ x : ℤ, f x = {body}", BINDER))
    st = _statement("value", "eq", binders, (f"f {p} + f {q} = ", _h(1)), _one(value), "ℤ")
    # the function is given, not unified (as `affine_value_data`): `h _ fun x => rfl` can abstract the wrong occurrence
    # when a point equals a constant of the definition
    fun = f"(fun x : ℤ => {body})"
    u = f"  intro v1 h\n  exact (h {fun} fun (x : ℤ) => rfl).symm.trans (t {fun} fun (x : ℤ) => rfl)"
    return LeanBuilt(st, ("norm_num [h1]",), uniqueness_proof=u)


# ---------------------------------------------------------------- 30.2: both sides of a² + b² = (a − b)² + 2ab

@_lean_op("square_sum_identity", ("n",) * 6, LANE_TYPED, "ℤ",
          "the identity a² + b² = (a − b)² + 2ab at stated a and b, with the value both sides take: each side "
          "evaluated by `norm_num` (question words: assemble a^2+b^2 = (a-b)^2 + 2ab with a, b; the gap leaf and "
          "the double-product leaf); refs: the four 2s the identity writes (the three exponents and the factor of "
          "ab), then a, b. A 2 read elsewhere is refused: the references are then not the identity's")
def _square_sum_identity(args, value):
    op = "square_sum_identity"
    e1, e2, e3, c, a, b = signed_ints(op, args)
    if (e1, e2, e3, c) != (2, 2, 2, 2):
        raise LeanOpError("op_arg_type", f"{op}: the identity writes the exponents 2, 2, 2 and the factor 2; the "
                                         f"references read {(e1, e2, e3, c)}")
    _nonneg(op, [a, b])
    _disagree(op, Fraction(a * a + b * b), _guess(op, value))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"({a} : ℤ) ^ 2 + {b} ^ 2 = ", _h(1), f" ∧ (({a} : ℤ) - {b}) ^ 2 + 2 * {a} * {b} = ", _h(1)),
                    _one(value), "ℤ")
    return LeanBuilt(st, ("norm_num",), uniqueness_proof=_U_FIRST)


# ---------------------------------------------------------------- 30.3: the image of an affine f on a finite domain

@_lean_op("affine_finite_image", ("n", "n", "d"), LANE_TYPED, "Finset ℕ",
          "the image of f(x) = sx + i on a finite domain the question lists, as a `Finset` image, decided by the "
          "kernel (question words: recompute the finite-domain image of f(x)=sx+i over domain=(…)); refs: s, i, "
          "the domain. The domain and the values are natural numbers in every draw; a negative is refused")
def _affine_finite_image(args, value):
    op = "affine_finite_image"
    s, i = signed_ints(op, args[:2])
    _nonneg(op, [s, i])
    dom = structure_terms(args[2], "ℕ")
    xs = [int(t.text) for t in dom]
    if len(set(xs)) != len(xs):
        raise LeanOpError("op_arg_type", f"{op}: the domain {xs} lists an element twice")
    st = _statement("value", "eq", NO_BINDERS,
                    (f"Finset.image (fun x : ℕ => {s} * x + {i}) {{{', '.join(t.text for t in dom)}}} = ", _h(1)),
                    _one(value), "Finset ℕ")
    _disagree(op, LS.lean_literal({s * x + i for x in xs}, "Finset ℕ"), st.holes[0])
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof="  intro v1 h\n  exact h.symm.trans t")


# ---------------------------------------------------------------- 30.4: AB² + AC² from coordinates

@_lean_op("squared_distance_sum", ("n",) * 8, LANE_TYPED, "ℝ",
          "AB² + AC² for points A, B, C the question gives by coordinates: A is a binder with its defining equation "
          "(it is used twice), B and C are written in place, `EuclideanSpace.dist_eq` and `Real.sq_sqrt` give each "
          "square, `Real.dist_eq` each coordinate gap (question words: assemble AB^2+AC^2 for A=(…), B=(…), "
          "C=(…)); refs: the two exponents of AB^2+AC^2, then the six coordinates in question order. An exponent "
          "other than 2 is refused: the references are then not the question's sum of squares")
def _squared_distance_sum(args, value):
    op = "squared_distance_sum"
    e1, e2, ax, ay, bx, by, cx, cy = signed_ints(op, args)
    if (e1, e2) != (2, 2):
        raise LeanOpError("op_arg_type", f"{op}: AB^2+AC^2 writes the exponents 2, 2; the references read {(e1, e2)}")
    _disagree(op, Fraction((bx - ax) ** 2 + (by - ay) ** 2 + (cx - ax) ** 2 + (cy - ay) ** 2), _guess(op, value))
    a, b, c = (", ".join(number_term(x).text for x in args[k:k + 2]) for k in (2, 4, 6))
    binders = NO_BINDERS.data("A", _E2).hyp(Term(f"A = !₂[{a}]", ATOM))
    st = _statement("value", "eq", binders, (f"dist A !₂[{b}] ^ 2 + dist A !₂[{c}] ^ 2 = ", _h(1)), _one(value), "ℝ")
    # `simp only`, not `rw`: when B = C the two squares are one term, and a second `rw` of it finds nothing
    proof = ("subst h1",
             "simp only [EuclideanSpace.dist_eq, Real.sq_sqrt (Finset.sum_nonneg fun _ _ => sq_nonneg _)]",
             "norm_num [Fin.sum_univ_two, Real.dist_eq]")
    u = "  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 30.6: C(V, 2) from a regular graph and its complement

_KERNEL_WITNESS_MAX_V = 100  # the circulant witness of `u` is decided by the kernel: 15 s at V = 100, d = 3 (3070)


def _circulant_offsets(v: int, d: int) -> list:
    """Offsets of a d-regular circulant graph on v vertices: 1..⌊d/2⌋, and v/2 when d is odd (v even)."""
    offs = list(range(1, d // 2 + 1))
    if d % 2:
        offs.append(v // 2)
    return offs


@_lean_op("regular_complement_choose", ("n", "n", "n"), LANE_TYPED, "ℕ",
          "a d-regular simple graph G on V vertices and its complement together have C(V, 2) edges: the degree sum "
          "of G is Vd and that of Gᶜ, which is (V − 1 − d)-regular (`IsRegularOfDegree.compl`), is V(V − 1 − d), "
          "each twice its edge count (`SimpleGraph.sum_degrees_eq_twice_card_edges`); `Nat.choose_two_right` and "
          "`omega` close it (question words: assemble C(V,2) from the regular graph and its complement, "
          "vertices=V, degree=d); refs: the 2 of C(V,2), V, d. `u` pins the value at the cycle graph (d = 2, "
          "`cycleGraph_degree_three_le`) or a circulant graph decided by the kernel (V ≤ 100)")
def _regular_complement_choose(args, value):
    op = "regular_complement_choose"
    two, v, d = signed_ints(op, args)
    if two != 2:
        raise LeanOpError("op_arg_type", f"{op}: the target is C(V, {two}), not C(V, 2)")
    if not (1 <= d <= v - 2) or (v * d) % 2:
        raise LeanOpError("op_arg_type",
                          f"{op}: no simple {d}-regular graph on {v} vertices with a nonempty complement")
    if d != 2 and v > _KERNEL_WITNESS_MAX_V:
        raise LeanOpError("op_arg_type", f"{op}: the kernel decides a {d}-regular witness on at most "
                                         f"{_KERNEL_WITNESS_MAX_V} vertices, not {v}")
    pairs = v * (v - 1) // 2
    _disagree(op, Fraction(pairs), _guess(op, value))
    binders = (NO_BINDERS.data("G", f"SimpleGraph (Fin {v})").inst("DecidableRel G.Adj")
               .hyp(Term(f"G.IsRegularOfDegree {d}", ATOM)))
    st = _statement("value", "eq", binders,
                    (f"G.edgeFinset.card + Gᶜ.edgeFinset.card = Nat.choose {v} 2 ∧ Nat.choose {v} 2 = ", _h(1)),
                    _one(value), "ℕ")
    proof = ("have h2 := G.sum_degrees_eq_twice_card_edges",
             "have h3 := Gᶜ.sum_degrees_eq_twice_card_edges",
             f"rw [Finset.sum_congr rfl fun (x : Fin {v}) _ => h1.degree_eq x] at h2",
             f"rw [Finset.sum_congr rfl fun (x : Fin {v}) _ => h1.compl.degree_eq x] at h3",
             "simp at h2 h3",
             "rw [Nat.choose_two_right]",
             "omega")
    if d == 2:
        witness = (f"  have h1 : (SimpleGraph.cycleGraph {v}).IsRegularOfDegree 2 := "
                   "fun x => SimpleGraph.cycleGraph_degree_three_le\n")
        g = "_"
    else:
        offs = ", ".join(str(o) for o in _circulant_offsets(v, d))
        witness = (f"  let G : SimpleGraph (Fin {v}) := SimpleGraph.fromRel fun (i j : Fin {v}) => "
                   f"((j : ℕ) + {v} - i) % {v} ∈ ({{{offs}}} : Finset ℕ)\n"
                   f"  have h1 : G.IsRegularOfDegree {d} := by\n    intro x\n    decide +revert\n")
        g = "G"
    u = f"  intro v1 h\n{witness}  exact (h {g} h1).2.symm.trans (t {g} h1).2"
    return LeanBuilt(st, proof, uniqueness_proof=u)
