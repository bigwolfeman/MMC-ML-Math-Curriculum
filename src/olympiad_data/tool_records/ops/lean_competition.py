"""Lean ops of the competition-assembly band 19 (Spec 03, W-P19).

Band 19 asks AIME-style values (an affine value, a CRT class, a squared distance, a subset count, a square gap,
an opposite angle) and short proof-assembly verdicts. Most lanes reuse the ops of bands 16-18 (`affine_value`,
`crt_system`, `origin_distance_sq`, `square_gap_square`, `cyclic_opposite_angle`, `triangle_area2`). This module
holds the ops no earlier band has:

- `affine_value_data`: f(k) of an affine f that the question states as data outside `$…$` (19.10, 19.18:
  `Data: f(x)=74x+10; target=75`; also 28.1, which writes its data the same way), so the op reads three numbers,
  not a math span. It is the one number-reading form of the affine value (STYLE §5.6; W-DUP): its statement is
  `lean_meta.affine_value`'s, the definition as the question writes it (`1 * x`, `+ 0` stay);
- `subsets_with_element_one`, `subsets_with_marked_element`: the subsets of an n-element set that contain a given
  element, for every n the band draws (2 to 101), by the complement count (no `decide`: 2¹⁰⁰ subsets);
- `square_residue_assembled`: whether x² ≡ t (mod m) is solvable, decided in `ZMod m`, with the band's own verdict
  labels `solvable assembled` / `contradiction assembled` (19.7);
- `distance_crt_sum`: AB² + (x mod M) for x in a CRT class (the 19.5 beside sibling);
- `even_step_reachability`: whether moves by even amounts reach a target (the 19.8 beside sibling).

Every value op computes its value from the question's numbers and refuses a guess that names another value
(`value_disagrees`); every verdict op decides its outcome from the question's numbers and refuses a guess that names
the other one (`verdict_disagrees`), so a false statement never reaches the kernel.
"""
from __future__ import annotations

from fractions import Fraction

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
    verdict,
)
from olympiad_data.tool_records.ops.lean_meta import _disagree, _guess
from olympiad_data.tool_records.ops.lean_numtheory import crt_system
from olympiad_data.tool_records.ops.lean_proof import (
    build_verdict,
    check_decided,
    refuse_holes,
    signed_ints,
    verdict_op,
)

_E2 = "EuclideanSpace ℝ (Fin 2)"
_U_EQ = "  intro v1 h\n  exact h.symm.trans t"


def _nonneg(op: str, values: list) -> None:
    if any(v < 0 for v in values):
        raise LeanOpError("op_arg_type", f"{op}: the question's numbers {values} must be ≥ 0")


# ---------------------------------------------------------------- 19.10, 19.18: f(k) of an affine f stated as data

@_lean_op("affine_value_data", ("n", "n", "n"), LANE_TYPED, "ℤ",
          "f(x) = ax + b on the integers evaluated at the stated target: rewrite with the definition, then "
          "`norm_num` (question words: `Data: f(x)=ax+b; target=k`, assemble the checked affine leaf, the large "
          "arithmetic leaf); refs: a, b, k. The definition is prose, not a math span, so the op reads its numbers; "
          "a step the question writes (`1x`, `+0`) stays in the statement (DESIGN-GUIDE N-45 amendment, N-58)")
def _affine_value_data(args, value):
    op = "affine_value_data"
    a, b, k = signed_ints(op, args)
    _nonneg(op, [a, b, k])
    _disagree(op, Fraction(a * k + b), _guess(op, value))
    body = f"{a} * x + {b}"
    binders = NO_BINDERS.data("f", "ℤ → ℤ").hyp(Term(f"∀ x : ℤ, f x = {body}", BINDER))
    st = _statement("value", "eq", binders, (f"f {k} = ", _h(1)), _one(value), "ℤ")
    # the function is given, not unified (as `lean_meta.affine_value`): `h _ fun x => rfl` can abstract the wrong
    # occurrence when the target equals a constant of the definition
    fun = f"(fun x => {body})"
    u = f"  intro v1 h\n  exact (h {fun} fun x => rfl).symm.trans (t {fun} fun x => rfl)"
    return LeanBuilt(st, ("norm_num [h1]",), uniqueness_proof=u)


# ---------------------------------------------------------------- 19.4: the subsets that contain a given element

def _subset_proof(elem: str, typ: str) -> tuple:
    """The complement count: the subsets that miss the element are the powerset of `S.erase e`, so the subsets
    that hold it number 2ⁿ − 2ⁿ⁻¹ (`Finset.card_filter_add_card_filter_not`, `Finset.subset_erase`)."""
    return (f"have h3 := Finset.card_filter_add_card_filter_not (s := S.powerset) (fun T : Finset {typ} => {elem} ∈ T)",
            f"have h4 : S.powerset.filter (fun T : Finset {typ} => {elem} ∉ T) = (S.erase {elem}).powerset := by",
            "  ext T",
            "  simp only [Finset.mem_filter, Finset.mem_powerset, Finset.subset_erase]",
            "rw [h4, Finset.card_powerset, Finset.card_powerset, Finset.card_erase_of_mem h2, h1] at h3",
            "norm_num at h3",
            "omega")


def _set_size(op: str, n: int) -> None:
    if not 1 <= n <= 1000:
        raise LeanOpError("op_arg_type", f"{op}: a set of {n} elements is outside 1..1000")


@_lean_op("subsets_with_element_one", ("n", "n"), LANE_TYPED, "ℕ",
          "the subsets of an n-element set that contain the element 1 number 2ⁿ⁻¹: those that miss 1 are the "
          "subsets of the other n − 1 elements (`Finset.card_filter_add_card_filter_not`, `Finset.subset_erase`) "
          "(question words: subsets of an n-element set that contain element 1, include element 1); refs: n, the "
          "element 1")
def _subsets_with_element_one(args, value):
    op = "subsets_with_element_one"
    n, e = signed_ints(op, args)
    _set_size(op, n)
    if e != 1:
        raise LeanOpError("op_arg_type", f"{op}: the marked element is {e}, not 1")
    _disagree(op, Fraction(2 ** (n - 1)), _guess(op, value))
    binders = (NO_BINDERS.data("S", "Finset ℕ").hyp(Term(f"S.card = {n}", ATOM)).hyp(Term("1 ∈ S", ATOM)))
    st = _statement("value", "eq", binders, ("(S.powerset.filter (fun T : Finset ℕ => 1 ∈ T)).card = ", _h(1)),
                    _one(value), "ℕ")
    u = (f"  intro v1 h\n  exact (h (Finset.Icc 1 {n}) (by simp) (by simp)).symm.trans "
         f"(t (Finset.Icc 1 {n}) (by simp) (by simp))")
    return LeanBuilt(st, _subset_proof("1", "ℕ"), uniqueness_proof=u)


@_lean_op("subsets_with_marked_element", ("n",), LANE_TYPED, "ℕ",
          "the subsets of an n-element set that contain a fixed element a number 2ⁿ⁻¹: those that miss a are the "
          "subsets of the other n − 1 elements (`Finset.card_filter_add_card_filter_not`, `Finset.subset_erase`) "
          "(question words: subsets of a size-n set that include a fixed marked element, contain a given "
          "element); ref: n")
def _subsets_with_marked_element(args, value):
    op = "subsets_with_marked_element"
    (n,) = signed_ints(op, args)
    _set_size(op, n)
    _disagree(op, Fraction(2 ** (n - 1)), _guess(op, value))
    binders = (NO_BINDERS.data("α", "Type").inst("DecidableEq α").data("S", "Finset α").data("a", "α")
               .hyp(Term(f"S.card = {n}", ATOM)).hyp(Term("a ∈ S", ATOM)))
    st = _statement("value", "eq", binders, ("(S.powerset.filter (fun T : Finset α => a ∈ T)).card = ", _h(1)),
                    _one(value), "ℕ")
    u = (f"  intro v1 h\n  exact (h ℕ (Finset.range {n}) 0 (by simp) (by simp)).symm.trans "
         f"(t ℕ (Finset.range {n}) 0 (by simp) (by simp))")
    return LeanBuilt(st, _subset_proof("a", "α"), uniqueness_proof=u)


# ---------------------------------------------------------------- 19.7: is x² ≡ t (mod m) solvable

_SOLVABLE, _CONTRADICTION = "solvable assembled", "contradiction assembled"


@verdict_op("square_residue_assembled", ("v", "n", "n"), (_SOLVABLE, _CONTRADICTION),
            "x² ≡ t (mod m) has an integer solution exactly when t is a square of `ZMod m`; both outcomes are "
            "decided (question words: decide whether x² ≡ t (mod m) is solvable, witness or contradiction, using "
            "residues mod m); refs: the question's letter, t, m; labels: the band's `solvable assembled` and "
            "`contradiction assembled`")
def _square_residue_assembled(args, outcome, value):
    op = "square_residue_assembled"
    refuse_holes(op, value)
    var = args[0].name
    t, m = signed_ints(op, args[1:])
    if not 2 <= m <= 1000 or not 0 <= t < m:
        raise LeanOpError("op_arg_type", f"{op}: needs a modulus in 2..1000 and a residue 0 ≤ t < m, got t = {t}, m = {m}")
    squares = sorted({k * k % m for k in range(m)})
    check_decided(op, outcome, _SOLVABLE if t in squares else _CONTRADICTION, (_SOLVABLE, _CONTRADICTION),
                  f"the squares mod {m} are {squares}, t = {t}")
    prop = Term(f"∃ {var} : ZMod {m}, {var} ^ 2 = {t}", BINDER)
    statements = {_SOLVABLE: verdict(prop, True), _CONTRADICTION: verdict(prop, False)}
    return build_verdict(op, outcome, statements, {outcome: ("decide +kernel",)}, None)


# ---------------------------------------------------------------- 19.5 sibling: AB² + (x mod M) for a CRT class

@_lean_op("distance_crt_sum", ("n",) * 9, LANE_TYPED, "ℝ",
          "AB² for A = (a₁, a₂), B = (b₁, b₂) plus the residue x mod M of a CRT class: for every x with "
          "x ≡ r₁ (mod m₁) and x ≡ r₂ (mod m₂), `omega` fixes x mod M, `EuclideanSpace.dist_eq` and `Real.sq_sqrt` "
          "give AB² (question words: A=(a₁, a₂), B=(b₁, b₂), x ≡ r (mod m), report AB²+(x mod M)); refs: a₁, a₂, b₁, "
          "b₂, r₁, m₁, r₂, m₂, M")
def _distance_crt_sum(args, value):
    op = "distance_crt_sum"
    a1, a2, b1, b2, r1, m1, r2, m2, mm = signed_ints(op, args)
    if (a1, a2) == (b1, b2):
        raise LeanOpError("op_arg_type", f"{op}: A = B = ({a1}, {a2})")
    if min(m1, m2) < 2 or not (0 <= r1 < m1 and 0 <= r2 < m2):
        raise LeanOpError("op_arg_type", f"{op}: needs residues 0 ≤ r < m and moduli ≥ 2, got {(r1, m1, r2, m2)}")
    merged = crt_system([(r1, m1), (r2, m2)])
    if merged is None or merged[1] != mm:
        raise LeanOpError("op_arg_type", f"{op}: the system merges to {merged}, not a class mod {mm}")
    r = merged[0]
    _disagree(op, Fraction((b1 - a1) ** 2 + (b2 - a2) ** 2 + r), _guess(op, value))
    pa, pb = (", ".join(number_term(x).text for x in args[i:i + 2]) for i in (0, 2))
    lhs = f"dist (!₂[{pa}] : {_E2}) !₂[{pb}] ^ 2 + ((x % {mm} : ℕ) : ℝ)"
    st = _statement("value", "eq", NO_BINDERS,
                    (f"∀ x : ℕ, x % {m1} = {r1} ∧ x % {m2} = {r2} → {lhs} = ", _h(1)), _one(value), "ℝ")
    proof = ("intro x h1", f"have h2 : x % {mm} = {r} := by omega",
             "rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity), h2]", "norm_num [Fin.sum_univ_two]")
    u = f"  intro v1 h\n  exact (h {r} (by norm_num)).symm.trans (t {r} (by norm_num))"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 19.8 sibling: moves by even amounts

_REACHABLE, _UNREACHABLE = "reachable", "unreachable"
_EVEN_STEP = "(fun n m : ℤ => Even (m - n))"


@verdict_op("even_step_reachability", ("n", "n"), (_REACHABLE, _UNREACHABLE),
            "a move changes the value by an even amount, so the target is reachable exactly when target − start is "
            "even: one move reaches it, and an induction on `Relation.ReflTransGen` keeps the start's residue mod 2 "
            "(question words: moves change a counter by even amounts, starts at s, is t reachable, decide from "
            "parity); refs: start, target")
def _even_step_reachability(args, outcome, value):
    op = "even_step_reachability"
    refuse_holes(op, value)
    s, t = signed_ints(op, args)
    _nonneg(op, [s, t])
    if t <= s:
        raise LeanOpError("op_arg_type", f"{op}: the target {t} is not above the start {s}; a move that adds a "
                                         "nonnegative even amount and one that adds any even amount differ there")
    diff = t - s
    check_decided(op, outcome, _REACHABLE if diff % 2 == 0 else _UNREACHABLE, (_REACHABLE, _UNREACHABLE),
                  f"target − start = {diff}")
    prop = Term(f"Relation.ReflTransGen {_EVEN_STEP} {s} {t}", ATOM)
    statements = {_REACHABLE: verdict(prop, True), _UNREACHABLE: verdict(prop, False)}
    proofs = {
        _REACHABLE: (f"exact Relation.ReflTransGen.single ⟨{diff // 2}, by norm_num⟩",),
        _UNREACHABLE: ("intro h1",
                       f"have h2 : ∀ n : ℤ, Relation.ReflTransGen {_EVEN_STEP} {s} n → n % 2 = {s % 2} := by",
                       "  intro n h3",
                       "  induction h3 with",
                       "  | refl => norm_num",
                       "  | tail _ h4 h5 =>",
                       "    obtain ⟨k, h6⟩ := h4",
                       "    omega",
                       f"exact absurd (h2 {t} h1) (by norm_num)"),
    }
    return build_verdict(op, outcome, statements, proofs, None)
