"""Lean ops of the rounded-closure stages 53.1-56.6 (Spec 03, W-RC53).

Bands 53-56 are the last `rounded_closure` packs (`generators/rounded_closure_bandc.py`): probability atoms (53),
linear algebra (54), algorithms (55) and algebra (56). Their questions write the data in prose
(`X~Bin(4,1/4), k=3`, `A=[[3,3,3],[−9,−9,−9],[−3,−3,−3]]`, `G=Z_8, H=⟨4⟩`) and no `$...$` span, so every op here
reads question numbers (`nN`) and structures (`dN`), checks that each number sits where the stage's object writes
it (`op_arg_type` otherwise), computes the answer and refuses a guess that names another (`value_disagrees`,
`verdict_disagrees`). A false statement never reaches the kernel.

| op | stage | statement |
|---|---|---|
| `events_independence` | 53.2 | `∀ A B : Finset (Fin o)` with the stated sizes, `(¬) IndepSet A B (uniformOn Set.univ)` |
| `variance_definition` | 53.3 | `(∑ i, (x i - (∑ j, x j) / n) ^ 2) / n = ?1` for the listed data `x` |
| `binomial_point_mass` | 53.4 | `(ProbabilityTheory.binomial n p).real {k} = ?1` for `(p : ℝ) = a / b` (0 off the support) |
| `rank_and_nullity` | 54.1 | `A.rank = ?1 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = ?2` for a 3x3 A |
| `similarity_product` | 54.2.3 | `P * D * P⁻¹ = !![?1, ?2; ?3, ?4]`, P a binder (used twice) |
| `jordan_power_top_row` | 54.2.5 | `(A ^ k) 0 0 = ?1 ∧ (A ^ k) 0 1 = ?2` for an upper-triangular 2x2 A |
| `definiteness_class` | 54.4 | one of `A.PosDef ∧ ¬ (-A).PosSemidef`, `¬ A.PosSemidef ∧ (-A).PosDef`, `¬ A.PosSemidef ∧ ¬ (-A).PosSemidef`, or semidefinite and neither definite |
| `triangular_sum` | 55.1 | `(∀ m, ∑ k ∈ Finset.Icc 1 m, k = m * (m + 1) / 2) ∧ ∑ k ∈ Finset.Icc 1 n, k = ?1`, the identity by induction |
| `coin_change_ways` | 55.5.1 | the multiplicity vectors of the listed coins that sum to the target, a `Finset.filter` |
| `grid_paths_avoiding` | 55.5.2 | the monotone paths (step sequences) that do not pass the blocked cell |
| `orbit_size_translation` | 56.1 | `|orb| = ?1 ∧ |orb| * |stab| = n`, the orbit an image and the stabilizer a filter over `Fin n` |
| `sylow_admissible_counts` | 56.2 | `|G| = p ^ a * m ∧ (Nat.divisors m).filter (· % p = 1) = ?1` |
| `zmod_quotient_cyclic` | 56.3 | `Nat.card (ZMod n ⧸ AddSubgroup.zmultiples (h : ZMod n)) = ?1` |
| `quotient_ring_product` | 56.4 | `Ideal.Quotient.mk (span {d}) (a * b) = Ideal.Quotient.mk (span {d}) ?1 ∧ ?1 < d` in `ZMod n` |
| `quadratic_quotient_product` | 56.5 | `AdjoinRoot.mk (X ^ 2 + c) (a * b) = AdjoinRoot.mk (X ^ 2 + c) (C ?1 * X + C ?2) ∧ ?1 < p ∧ ?2 < p` over `ZMod p` |
| `roots_or_irreducible` | 56.6 | `¬ Irreducible f ∧ (Finset.range p).filter (root) = ?1`, or `Irreducible f`, for f = X² + C c over `ZMod p` |

Reused, not redefined (STYLE §5.6, one op per concept): 54.2.1 `matrix_eigenvalues`, 54.3 `vector_projection`,
54.6 `basis_coordinates` (`lean_linalg.py`) and 54.5 `matrix_mul_vec` (`lean_analysis.py`). The Python lanes of
these bands are in `ops/closure_d.py`.

Matrix facts over ℚ are decided by the kernel (`decide +kernel`: a determinant `≠ 0`, a factorisation `A = C * R`,
`P * Q = 1`): `norm_num [Matrix.det_fin_three]` leaves `vecCons … 2` terms it cannot read, and a `simp` that closes
some instances and not others prints a linter warning on the rest, which a record cannot carry (R-1).
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops.lean import (
    LANE_TYPED,
    NO_BINDERS,
    REL,
    LeanBuilt,
    LeanOpError,
    Lit,
    Term,
    _h,
    _lean_op,
    _one,
    _statement,
    structure_terms,
)
from olympiad_data.tool_records.ops.lean_linalg import (
    _decided,
    _disagree,
    _lin,
    _lit,
    _lit_values,
    _mat,
    _matrix,
    _vec,
)
from olympiad_data.tool_records.ops.lean_proof import signed_ints

_U_EQ = "  intro v1 h\n  exact h.symm.trans t"
_U_SECOND = "  intro v1 h\n  exact h.2.symm.trans t.2"
_U_FIRST = "  intro v1 h\n  exact h.1.symm.trans t.1"
_U_PAIR = "  intro v1 v2 h\n  exact ⟨h.1.symm.trans t.1, h.2.symm.trans t.2⟩"
_MAT22Q = "Matrix (Fin 2) (Fin 2) ℚ"
_MAT33Q = "Matrix (Fin 3) (Fin 3) ℚ"


# ---------------------------------------------------------------- shared checks

def _expect(op: str, got: list, want: list, what: str) -> None:
    """Every number the op reads at a fixed place of the stage's object is the one that object writes there."""
    if got != want:
        raise LeanOpError("op_arg_type", f"{op}: the numbers {got} are not {what} ({want})")


def _ints(op: str, atom, carrier: str = "ℤ") -> list:
    """The integers of a flat question structure (`dN`), in question order."""
    return [int(t.text) for t in structure_terms(atom, carrier)]


def _nat_set(op: str, value) -> set:
    """The elements of a `Finset ℕ` hole literal (`{1, 11}`, `∅`)."""
    (v,) = _one(value)
    text = (v.text if isinstance(v, Lit) else str(v)).strip()
    if text == "∅":
        return set()
    m = re.fullmatch(r"\{(\d+(?:, \d+)*)\}", text)
    if not m:
        raise LeanOpError("op_value", f"{op}: the hole {text!r} is not a set of natural numbers")
    return {int(x) for x in m.group(1).split(", ")}


def _nat_text(values) -> str:
    """A set of naturals as a Lean `Finset ℕ` literal, ascending (`∅` when empty)."""
    return "{" + ", ".join(str(v) for v in sorted(values)) + "}" if values else "∅"


def _arg(n: int) -> str:
    """An integer in operand position after an operator: `(-3)` or `3` (STYLE §5.2)."""
    return f"({n})" if n < 0 else str(n)


def _unit_det(m: str) -> str:
    """`IsUnit m.det` for a matrix term `m` over A (the statement's `A = …` is `h1`), by the kernel: the determinant
    of a rational matrix is a computable rational."""
    return f"(Matrix.isUnit_iff_isUnit_det _).2 (isUnit_iff_ne_zero.2 (by subst h1; decide +kernel : ({m}).det ≠ 0))"


# ---------------------------------------------------------------- 53.3: the population variance, by its definition

@_lean_op("variance_definition", ("d", "n"), LANE_TYPED, "ℚ",
          "the population variance of a listed sample x of size n is its definition, the mean squared deviation "
          "from the mean, (∑ i, (x i − (∑ j, x j) / n)²) / n over `Fin n`, evaluated entry by entry "
          "(`Fin.sum_univ_succ`, `norm_num`) (question words: compute the population variance as an exact "
          "fraction, data=[…], n=…); refs: the data, n")
def _variance_definition(args, value):
    op = "variance_definition"
    xs = _ints(op, args[0])
    (n,) = signed_ints(op, [args[1]])
    if n != len(xs) or n < 1:
        raise LeanOpError("op_arg_type", f"{op}: n = {n} is not the size {len(xs)} of the data {xs}")
    mean = Fraction(sum(xs), n)
    _disagree(op, [sum((x - mean) ** 2 for x in xs) / n], value)
    b = NO_BINDERS.data("x", f"Fin {n} → ℚ").hyp(Term(f"x = {_vec(xs)}", REL))
    st = _statement("value", "eq", b, (f"(∑ i, (x i - (∑ j, x j) / {n}) ^ 2) / {n} = ", _h(1)), _one(value), "ℚ")
    proof = ("subst h1", "simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ]",
             "norm_num")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)")


# ---------------------------------------------------------------- 53.2: independent or dependent events

_INDEP, _DEP = "independent", "dependent"


def _events_text(o: int, a: int, b: int, i: int, label: str) -> str:
    """∀ events A, B of the uniform space on Fin o with the stated sizes, (¬) `IndepSet A B`."""
    fin = f"Finset (Fin {o})"
    neg = "¬ " if label == _DEP else ""
    return (f"∀ A B : {fin}, A.card = {a} → B.card = {b} → (A ∩ B).card = {i} → {neg}ProbabilityTheory.IndepSet "
            f"(A : Set (Fin {o})) (B : Set (Fin {o})) (ProbabilityTheory.uniformOn Set.univ)")


_EVENTS_MEASURES = ("ProbabilityTheory.uniformOn_apply_finset, ProbabilityTheory.uniformOn_apply_finset, "
                    "ProbabilityTheory.uniformOn_apply_finset")
_EVENTS_SIMP = "simp only [Finset.univ_inter, h1, h2, h3, Finset.card_univ, Fintype.card_fin]"


@_lean_op("events_independence", ("n", "n", "n", "n"), LANE_TYPED, "",
          "events A, B of an equally likely space of |Ω| outcomes, given only their sizes: every such pair is "
          "independent (`ProbabilityTheory.IndepSet` under `uniformOn Set.univ`) exactly when "
          "|A∩B|·|Ω| = |A|·|B|, and no such pair is otherwise; P(A∩B) = P(A) P(B) by "
          "`indepSet_iff_measure_inter_eq_mul`, each measure |S|/|Ω| by `uniformOn_apply_finset`, compared in ℝ "
          "(`ENNReal.toReal`); the other verdict is refuted at a pair of events with the stated sizes, which also "
          "shows the sizes are possible (question words: classify A,B: independent, disjoint, or dependent, "
          "|Ω|=…, |A|=…, |B|=…, |A∩B|=…); refs: |Ω|, |A|, |B|, |A∩B|", kind="verdict")
def _events_independence(args, outcome, value):
    op = "events_independence"
    o, a, b, i = signed_ints(op, args)
    if value:
        raise LeanOpError("op_typing", f"{op} states a label outcome, which has no holes; got {len(value)}")
    if not (2 <= o <= 24 and 1 <= a < o and 1 <= b < o and 1 <= i <= min(a, b) and a + b - i <= o):
        raise LeanOpError("op_arg_type", f"{op}: |Ω|={o}, |A|={a}, |B|={b}, |A∩B|={i} are not the sizes of two "
                                         "overlapping events")
    cls = _INDEP if i * o == a * b else _DEP
    _decided(op, outcome, cls, (_INDEP, _DEP), f"|A∩B|·|Ω| = {i * o}, |A|·|B| = {a * b}")

    def st(label):
        return _statement("verdict", "prop", NO_BINDERS, (_events_text(o, a, b, i, label),), (), "")

    if cls == _DEP:
        proof = ("intro A B h1 h2 h3 h4",
                 "have h5 := (ProbabilityTheory.indepSet_iff_measure_inter_eq_mul A.measurableSet B.measurableSet "
                 "_).1 h4",
                 f"rw [← Finset.coe_inter, ← Finset.coe_univ, {_EVENTS_MEASURES}] at h5",
                 f"{_EVENTS_SIMP} at h5",
                 "have h6 := congrArg ENNReal.toReal h5",
                 "rw [ENNReal.toReal_mul] at h6",
                 "simp only [ENNReal.toReal_div, ENNReal.toReal_natCast] at h6",
                 "norm_num at h6")
    else:
        fin = "ENNReal.div_ne_top (by norm_num) (by norm_num)"
        proof = ("intro A B h1 h2 h3",
                 "rw [ProbabilityTheory.indepSet_iff_measure_inter_eq_mul A.measurableSet B.measurableSet _, "
                 f"← Finset.coe_inter, ← Finset.coe_univ, {_EVENTS_MEASURES}]",
                 _EVENTS_SIMP,
                 f"rw [← ENNReal.toReal_eq_toReal_iff' ({fin}) (ENNReal.mul_ne_top ({fin}) ({fin}))]",
                 "simp only [ENNReal.toReal_mul, ENNReal.toReal_div, ENNReal.toReal_natCast]",
                 "norm_num")
    # a pair with the stated sizes: A the first a outcomes, B the b outcomes from a − |A∩B| on
    second = f"x.val < {b}" if a == i else f"{a - i} ≤ x.val ∧ x.val < {a - i + b}"
    pair = (f"obtain ⟨A, B, h2, h3, h4⟩ : ∃ A B : Finset (Fin {o}), A.card = {a} ∧ B.card = {b} ∧ (A ∩ B).card = {i} "
            f":= ⟨Finset.univ.filter (fun x : Fin {o} => x.val < {a}), Finset.univ.filter (fun x : Fin {o} => "
            f"{second}), by decide, by decide, by decide⟩")
    clash = ("exact (t A B h2 h3 h4) (h1 A B h2 h3 h4)" if cls == _DEP
             else "exact (h1 A B h2 h3 h4) (t A B h2 h3 h4)")
    other = _DEP if cls == _INDEP else _INDEP
    return LeanBuilt(st(cls), proof, others=((other, st(other)),), refutes=((other, ("intro h1", pair, clash)),))


# ---------------------------------------------------------------- 53.4: a binomial point mass

def _point(pn: int, pd: int) -> str:
    return f"⟨{pn} / {pd}, by norm_num, by norm_num⟩"


@_lean_op("binomial_point_mass", ("n", "n", "n", "n"), LANE_TYPED, "ℝ",
          "P(X = k) for X ~ Bin(n, a/b) is Mathlib's binomial measure at {k}, "
          "`(ProbabilityTheory.binomial n p).real {k}`, which `binomial_real_singleton` writes as "
          "C(n, k) pᵏ (1 − p)ⁿ⁻ᵏ: so it is 0 off the support k > n (`Nat.choose_eq_zero_of_lt`) (question words: "
          "give the binomial point probability, or 0 outside support, X~Bin(n,a/b), k=…); refs: n, a, b, k")
def _binomial_point_mass(args, value):
    op = "binomial_point_mass"
    n, pn, pd, k = signed_ints(op, args)
    if n < 1 or k < 0 or not 0 <= pn <= pd or pd < 1:
        raise LeanOpError("op_arg_type", f"{op}: Bin({n}, {pn}/{pd}) at k = {k} is not a binomial point mass")
    p = Fraction(pn, pd)
    _disagree(op, [math.comb(n, k) * p ** k * (1 - p) ** (n - k) if k <= n else Fraction(0)], value)
    b = NO_BINDERS.data("p", "unitInterval").hyp(Term(f"(p : ℝ) = {pn} / {pd}", REL))
    st = _statement("value", "eq", b, (f"(ProbabilityTheory.binomial {n} p).real {{{k}}} = ", _h(1)), _one(value), "ℝ")
    if k <= n:
        proof = ("rw [ProbabilityTheory.binomial_real_singleton, h1]", "norm_num [Nat.choose]")
    else:
        proof = ("rw [ProbabilityTheory.binomial_real_singleton, Nat.choose_eq_zero_of_lt (by norm_num), h1]", "norm_num")
    pt = _point(pn, pd)
    u = f"  intro v1 h\n  exact (h {pt} rfl).symm.trans (t {pt} rfl)"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 54.1: rank and nullity of a 3x3 matrix

def _rank(rows: list) -> int:
    m = [[Fraction(x) for x in r] for r in rows]
    rank, col = 0, 0
    while rank < len(m) and col < len(m[0]):
        piv = next((r for r in range(rank, len(m)) if m[r][col] != 0), None)
        if piv is None:
            col += 1
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for r in range(len(m)):
            if r != rank and m[r][col] != 0:
                f = m[r][col] / m[rank][col]
                m[r] = [x - f * y for x, y in zip(m[r], m[rank])]
        rank, col = rank + 1, col + 1
    return rank


def _det2(m: list, rows: tuple, cols: tuple) -> Fraction:
    (i, j), (k, l) = rows, cols
    return m[i][k] * m[j][l] - m[i][l] * m[j][k]


def _rank_two_factor(rows: list) -> tuple:
    """((i, j), (k, l), C): rows i < j of A with a nonzero minor at columns k < l, and the 3x2 matrix C with A = C R,
    R the rows i and j (each row of A in the basis of rows i, j, by Cramer's rule on that minor)."""
    for i in range(3):
        for j in range(i + 1, 3):
            for k in range(3):
                for l in range(k + 1, 3):
                    d = _det2(rows, (i, j), (k, l))
                    if d == 0:
                        continue
                    c = []
                    for r in rows:  # r[k] = α rows[i][k] + β rows[j][k], the same at l
                        alpha = (r[k] * rows[j][l] - r[l] * rows[j][k]) / d
                        beta = (rows[i][k] * r[l] - rows[i][l] * r[k]) / d
                        c.append([alpha, beta])
                    return (i, j), (k, l), c
    raise LeanOpError("op_arg_type", "rank_and_nullity: no nonzero 2x2 minor")


def _rank_proof(rows: list, r: int) -> tuple:
    """The rank line of `rank_and_nullity`. Each matrix fact names A and is decided by the kernel after `subst h1`
    inside its own `by`, so the 3x3 literal is written once, in the statement (a rank-2 proof that restated it twice
    ran to 547 tokens)."""
    dec = "by subst h1; decide +kernel"
    if r == 3:
        return (f"· rw [Matrix.rank_of_isUnit _ ({_unit_det('A')}), Fintype.card_fin]",)
    if r == 0:
        return (f"· exact (congrArg Matrix.rank (show A = 0 {dec})).trans Matrix.rank_zero",)
    if r == 1:
        i = next(i for i, row in enumerate(rows) if any(row))
        j = next(j for j, x in enumerate(rows[i]) if x)
        u = [Fraction(row[j]) / rows[i][j] for row in rows]
        v = rows[i]
        return (f"· exact le_antisymm ((congrArg Matrix.rank (show A = Matrix.vecMulVec {_vec(u)} {_vec(v)} {dec})"
                f").trans_le (Matrix.rank_vecMulVec_le _ _)) ((Matrix.rank_of_isUnit _ "
                f"({_unit_det(f'A.submatrix ![{i}] ![{j}]')})).symm.trans_le (Matrix.rank_submatrix_le _ ![{i}] "
                f"![{j}]))",)
    (i, j), (k, l), c = _rank_two_factor(rows)
    cm, rm = f"({_mat(c)} : Matrix (Fin 3) (Fin 2) ℚ)", f"({_mat([rows[i], rows[j]])} : Matrix (Fin 2) (Fin 3) ℚ)"
    return (f"· exact le_antisymm ((congrArg Matrix.rank (show A = {cm} * {rm} {dec})).trans_le "
            "((Matrix.rank_mul_le_left _ _).trans (Matrix.rank_le_width _))) ((Matrix.rank_of_isUnit _ "
            f"({_unit_det(f'A.submatrix ![{i}, {j}] ![{k}, {l}]')})).symm.trans_le (Matrix.rank_submatrix_le _ "
            f"![{i}, {j}] ![{k}, {l}]))",)


@_lean_op("rank_and_nullity", ("d",), LANE_TYPED, "ℕ ; ℕ",
          "the rank of a 3x3 rational matrix (`Matrix.rank`) and its nullity, the dimension of the kernel of "
          "x ↦ A x (`Module.finrank ℚ (LinearMap.ker A.mulVecLin)`): rank 3 from det A ≠ 0, rank 2 from a "
          "factorisation A = C R through ℚ² and a nonzero 2x2 minor, rank 1 from A = u vᵀ and a nonzero entry, "
          "rank 0 from A = 0 (each matrix fact decided by the kernel); the nullity by rank-nullity "
          "(`LinearMap.finrank_range_add_finrank_ker`) (question words: give the rank and nullity of A); refs: A")
def _rank_and_nullity(args, value):
    op = "rank_and_nullity"
    rows = _matrix(args[0], (3, 3))
    r = _rank(rows)
    _disagree(op, [Fraction(r), Fraction(3 - r)], value)
    b = NO_BINDERS.data("A", _MAT33Q).hyp(Term(f"A = {_mat(rows)}", REL))
    st = _statement("value", "eqs", b, ("A.rank = ", _h(1), " ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = ",
                                        _h(2)), list(value), "ℕ ; ℕ")
    proof = (("refine (fun h2 => ⟨h2, ?_⟩) ?_",) + _rank_proof(rows, r)
             + ("· rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]",
                "  simp"))
    u = "  intro v1 v2 h\n  exact ⟨(h _ rfl).1.symm.trans (t _ rfl).1, (h _ rfl).2.symm.trans (t _ rfl).2⟩"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 54.2.3: A = P D P⁻¹

def _mul2(a: list, b: list) -> list:
    return [[sum(Fraction(a[i][t]) * b[t][j] for t in range(2)) for j in range(2)] for i in range(2)]


_U_MAT4 = ("  intro v1 v2 v3 v4 h\n  have h3 := (h _ rfl).symm.trans (t _ rfl)\n"
           "  have h4 := congrFun (congrFun h3 0) 0\n  have h5 := congrFun (congrFun h3 0) 1\n"
           "  have h6 := congrFun (congrFun h3 1) 0\n  have h7 := congrFun (congrFun h3 1) 1\n"
           "  simp at h4 h5 h6 h7\n  exact ⟨h4, h5, h6, h7⟩")


@_lean_op("similarity_product", ("d", "d"), LANE_TYPED, "ℚ ; ℚ ; ℚ ; ℚ",
          "the matrix P D P⁻¹ of an invertible 2x2 P and a diagonal D, entry by entry, with Mathlib's inverse "
          "`P⁻¹`: P⁻¹ is the right inverse Q with P Q = 1 (`Matrix.inv_eq_right_inv`), then the product is decided "
          "by the kernel (question words: compute A=P·D·P⁻¹ and give its entries); refs: P, D")
def _similarity_product(args, value):
    op = "similarity_product"
    p, d = _matrix(args[0], (2, 2)), _matrix(args[1], (2, 2))
    det = p[0][0] * p[1][1] - p[0][1] * p[1][0]
    if det == 0 or d[0][1] != 0 or d[1][0] != 0:
        raise LeanOpError("op_arg_type", f"{op}: P must be invertible and D diagonal, got P={p}, D={d}")
    q = [[p[1][1] / det, -p[0][1] / det], [-p[1][0] / det, p[0][0] / det]]
    a = _mul2(_mul2(p, d), q)
    _disagree(op, [x for r in a for x in r], value)
    # P is named by the question and used twice, so it is a binder with its defining hypothesis (STYLE §5.2); D is
    # used once and is written in place, as in 33.x `diagonalization_check`
    b = NO_BINDERS.data("P", _MAT22Q).hyp(Term(f"P = {_mat(p)}", REL))
    st = _statement("value", "eqs", b,
                    (f"P * {_mat(d)} * P⁻¹ = !![", _h(1), ", ", _h(2), "; ", _h(3), ", ", _h(4), "]"),
                    list(value), "ℚ ; ℚ ; ℚ ; ℚ")
    proof = ("subst h1", f"rw [Matrix.inv_eq_right_inv (B := {_mat(q)}) (by decide +kernel)]", "decide +kernel")
    return LeanBuilt(st, proof, uniqueness_proof=_U_MAT4)


# ---------------------------------------------------------------- 54.2.5: the top row of a power of [[λ, b], [0, λ]]

@_lean_op("jordan_power_top_row", ("d", "n"), LANE_TYPED, "ℤ ; ℤ",
          "the top row of A^k for an upper-triangular 2x2 integer A = [[λ, b], [0, λ]], `(A ^ k) 0 0` and "
          "`(A ^ k) 0 1`, by expanding the power (`pow_succ`, `Matrix.mul_fin_two`) (question words: give the top "
          "row of the Jordan block raised to the k-th power, A=[[λ,b],[0,λ]], k=…); refs: A, k")
def _jordan_power_top_row(args, value):
    op = "jordan_power_top_row"
    a = _matrix(args[0], (2, 2))
    (k,) = signed_ints(op, [args[1]])
    (lam, b), (z, lam2) = a
    if z != 0 or lam != lam2 or any(x.denominator != 1 for x in (lam, b)) or not 1 <= k <= 6:
        raise LeanOpError("op_arg_type", f"{op}: A={a} is not [[λ, b], [0, λ]] over ℤ, or k = {k} is not in 1..6")
    lam, b = int(lam), int(b)
    _disagree(op, [Fraction(lam ** k), Fraction(k * b * lam ** (k - 1))], value)
    bnd = NO_BINDERS.data("A", "Matrix (Fin 2) (Fin 2) ℤ").hyp(Term(f"A = {_mat(a)}", REL))
    st = _statement("value", "eqs", bnd, (f"(A ^ {k}) 0 0 = ", _h(1), f" ∧ (A ^ {k}) 0 1 = ", _h(2)), list(value),
                    "ℤ ; ℤ")
    u = "  intro v1 v2 h\n  exact ⟨(h _ rfl).1.symm.trans (t _ rfl).1, (h _ rfl).2.symm.trans (t _ rfl).2⟩"
    return LeanBuilt(st, ("subst h1", "norm_num [pow_succ, Matrix.mul_fin_two]"), uniqueness_proof=u)


# ---------------------------------------------------------------- 54.4: the definiteness class of a symmetric 2x2

_PD, _ND, _INDEF, _SEMI = "positive_definite", "negative_definite", "indefinite", "semidefinite"
_DEF_OUTCOMES = (_PD, _ND, _INDEF, _SEMI)
# Each class states the definiteness of both A and −A, so the four statements use the same binders (A twice or more:
# `(A : …) (h1 : A = …)`, STYLE §5.2) and are exclusive by their text; the label's weight lands on the first token
# where they part (`A.PosDef`, `¬ A.PosSemidef ∧ (-A)`, `¬ A.PosSemidef ∧ ¬`, `(A.PosSemidef ∨`), inside the statement.
# Rejected: `A.PosDef` alone, which names A once, so L68 writes the literal in place there while the other classes bind
# it, and the positive-definite verdict then sits on the `:` after `theorem t` (W-RC53, 2026-10-17).
_DEF_TEXT = {_PD: "A.PosDef ∧ ¬ (-A).PosSemidef", _ND: "¬ A.PosSemidef ∧ (-A).PosDef",
             _INDEF: "¬ A.PosSemidef ∧ ¬ (-A).PosSemidef",
             _SEMI: "(A.PosSemidef ∨ (-A).PosSemidef) ∧ ¬ A.PosDef ∧ ¬ (-A).PosDef"}
_HERMITIAN = "· fin_cases i <;> fin_cases j <;> rfl"


def _bullet(lines) -> tuple:
    return tuple(("· " if k == 0 else "  ") + ln for k, ln in enumerate(lines))


def _definite_proof(m: str, a, b, c) -> tuple:
    """`m.PosDef` (m = `A` or `(-A)`) for a definite [[a, b], [b, c]] with m's quadratic form positive:
    a·Q = (a x₀ + b x₁)² + det·x₁² and c·Q = (b x₀ + c x₁)² + det·x₀² (`nlinarith`; the W-LA33 proof)."""
    hints = ", ".join((f"sq_nonneg ({_lin([(a, 'x 0'), (b, 'x 1')])})", f"sq_nonneg ({_lin([(b, 'x 0'), (c, 'x 1')])})",
                       "sq_pos_of_ne_zero h3"))
    return ("refine Matrix.posDef_iff_dotProduct_mulVec.2 ⟨Matrix.IsHermitian.ext fun (i j : Fin 2) => ?_, "
            "fun (x : Fin 2 → ℚ) h2 => ?_⟩", _HERMITIAN,
            "· have h3 : x 0 ≠ 0 ∨ x 1 ≠ 0 := by",
            "    by_contra h3",
            "    simp only [not_or, not_not] at h3",
            "    exact h2 (by ext i; fin_cases i <;> simp [h3])",
            "  simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]",
            f"  rcases h3 with h3 | h3 <;> nlinarith [{hints}]")


def _form_witness(name: str, x: list) -> tuple:
    """`h3 := name.dotProduct_mulVec_nonneg x`, read off (its quadratic form at x has the wrong sign)."""
    return (f"have h3 := {name}.dotProduct_mulVec_nonneg {_vec(x)}",
            "norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h3")


def _pos_witness(name: str, x: list) -> tuple:
    """`h3 := name.dotProduct_mulVec_pos (x := x)`: x ≠ 0 with a zero quadratic form refutes definiteness."""
    j = 0 if x[0] != 0 else 1
    return (f"have h3 := {name}.dotProduct_mulVec_pos (x := {_vec(x)}) (by intro h4; have h5 := congrFun h4 {j}; "
            "norm_num at h5)",
            "norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h3")


def _definiteness(a, b, c) -> str:
    det = a * c - b * b
    if det < 0:
        return _INDEF
    if det == 0:
        return _SEMI
    return _PD if a > 0 else _ND


_REFUTE = {  # (own, other): ¬ (other) from t, own at this instance (`h2 _ rfl` is the other at this instance)
    (_PD, _ND): "exact (h2 _ rfl).1 (t _ rfl).1.posSemidef",
    (_PD, _INDEF): "exact (h2 _ rfl).1 (t _ rfl).1.posSemidef",
    (_PD, _SEMI): "exact (h2 _ rfl).2.1 (t _ rfl).1",
    (_ND, _PD): "exact (t _ rfl).1 (h2 _ rfl).1.posSemidef",
    (_ND, _INDEF): "exact (h2 _ rfl).2 (t _ rfl).2.posSemidef",
    (_ND, _SEMI): "exact (h2 _ rfl).2.2 (t _ rfl).2",
    (_INDEF, _PD): "exact (t _ rfl).1 (h2 _ rfl).1.posSemidef",
    (_INDEF, _ND): "exact (t _ rfl).2 (h2 _ rfl).2.posSemidef",
    (_INDEF, _SEMI): ("rcases (h2 _ rfl).1 with h3 | h3", "· exact (t _ rfl).1 h3", "· exact (t _ rfl).2 h3"),
    (_SEMI, _PD): "exact (t _ rfl).2.1 (h2 _ rfl).1",
    (_SEMI, _ND): "exact (t _ rfl).2.2 (h2 _ rfl).2",
    (_SEMI, _INDEF): ("rcases (t _ rfl).1 with h3 | h3", "· exact (h2 _ rfl).1 h3", "· exact (h2 _ rfl).2 h3"),
}


@_lean_op("definiteness_class", ("d",), LANE_TYPED, "",
          "the definiteness class of a symmetric 2x2 rational matrix in Mathlib's terms, stated for both A and -A: "
          "`A.PosDef` and `-A` not `PosSemidef` (positive_definite), `A` not `PosSemidef` and `(-A).PosDef` "
          "(negative_definite), neither `A` nor `-A` `PosSemidef` (indefinite), or one of them `PosSemidef` and "
          "neither `PosDef` (semidefinite, det A = 0); a definite form by "
          "`nlinarith` on a·Q = (a x₀ + b x₁)² + det·x₁², every other class refuted by a vector x the instance "
          "gives (e₁, or (−b, a) whose form is a·det) or a diagonal entry (`PosDef.diag_pos`) (question words: "
          "classify the definiteness of the symmetric matrix); refs: A", kind="verdict")
def _definiteness_class(args, outcome, value):
    op = "definiteness_class"
    m = _matrix(args[0], (2, 2))
    (a, b), (b2, c) = m
    if b != b2 or a == 0 or c == 0:
        raise LeanOpError("op_arg_type", f"{op}: A={m} is not symmetric with nonzero diagonal entries")
    if value:
        raise LeanOpError("op_typing", f"{op} states a label outcome, which has no holes; got {len(value)}")
    cls = _definiteness(a, b, c)
    _decided(op, outcome, cls, _DEF_OUTCOMES, f"a = {_lit(a)}, det A = {_lit(a * c - b * b)}")
    binders = NO_BINDERS.data("A", _MAT22Q).hyp(Term(f"A = {_mat(m)}", REL))

    def st(label):
        return _statement("verdict", "prop", binders, (_DEF_TEXT[label],), (), "")

    turn = [-b, a]  # the form at (−b, a) is a·det
    if cls == _PD:
        # A definite; −A is not semidefinite: its form at e₁ is −a < 0
        proof = (("subst h1", "refine ⟨?_, fun h2 => ?_⟩") + _bullet(_definite_proof("A", a, b, c))
                 + _bullet(_form_witness("h2", [1, 0])))
    elif cls == _ND:
        # A is not semidefinite (its form at e₁ is a < 0); −A definite
        proof = (("subst h1", "refine ⟨fun h2 => ?_, ?_⟩") + _bullet(_form_witness("h2", [1, 0]))
                 + _bullet(_definite_proof("(-A)", a, b, c)))
    elif cls == _INDEF:  # a > 0: e₁ is positive and (−b, a) negative; a < 0 the other way round
        pos, neg = ([1, 0], turn) if a > 0 else (turn, [1, 0])
        proof = (("subst h1", "refine ⟨fun h2 => ?_, fun h2 => ?_⟩")
                 + tuple(("· " if k == 0 else "  ") + ln for k, ln in enumerate(_form_witness("h2", neg)))
                 + tuple(("· " if k == 0 else "  ") + ln for k, ln in enumerate(_form_witness("h2", pos))))
    else:  # det = 0: the form is (a x₀ + b x₁)²/a; (−b, a) ≠ 0 has form 0, and the other sign fails at A 0 0
        side = "inl" if a > 0 else "inr"
        sq = f"sq_nonneg ({_lin([(a, 'x 0'), (b, 'x 1')])})"
        diag = ("have h3 := h2.diag_pos (i := 0)", "norm_num at h3")
        not_pd, not_nd = (_pos_witness("h2", turn), diag) if a > 0 else (diag, _pos_witness("h2", turn))
        proof = (("subst h1",
                  f"refine ⟨Or.{side} (Matrix.posSemidef_iff_dotProduct_mulVec.2 ⟨Matrix.IsHermitian.ext fun (i j : "
                  "Fin 2) => ?_, fun (x : Fin 2 → ℚ) => ?_⟩), fun h2 => ?_, fun h2 => ?_⟩", _HERMITIAN,
                  "· simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]", f"  nlinarith [{sq}]")
                 + tuple(("· " if k == 0 else "  ") + ln for k, ln in enumerate(not_pd))
                 + tuple(("· " if k == 0 else "  ") + ln for k, ln in enumerate(not_nd)))
    others = tuple((lab, st(lab)) for lab in _DEF_OUTCOMES if lab != cls)
    refutes = tuple((lab, ("intro h2",) + ((r,) if isinstance(r := _REFUTE[(cls, lab)], str) else r))
                    for lab in _DEF_OUTCOMES if lab != cls)
    return LeanBuilt(st(cls), proof, others=others, refutes=refutes)


# ---------------------------------------------------------------- 55.1: the triangular number as a sum

@_lean_op("triangular_sum", ("n", "n", "n"), LANE_TYPED, "ℕ",
          "the induction identity the question writes, T(m) = m(m+1)/2 as `∑ k ∈ Finset.Icc 1 m, k = m * (m + 1) / 2` "
          "for every m (proved by induction on m: the sum times 2 is m(m+1), `Finset.sum_Icc_succ_top`, then "
          "`Nat.div_eq_of_eq_mul_left`), and the sum at the stated n through it (question words: compute the "
          "triangular sum via the induction identity, T(k)=k(k+1)/2, n=…); refs: the 1 of k+1, the 2 of /2, n")
def _triangular_sum(args, value):
    op = "triangular_sum"
    one, two, n = signed_ints(op, args)
    _expect(op, [one, two], [1, 2], "the 1 and 2 of T(k)=k(k+1)/2")
    if not 1 <= n <= 400:
        raise LeanOpError("op_arg_type", f"{op}: n = {n} is outside 1..400")
    _disagree(op, [Fraction(n * (n + 1) // 2)], value)
    identity = "∀ m : ℕ, ∑ k ∈ Finset.Icc 1 m, k = m * (m + 1) / 2"
    st = _statement("value", "eq", NO_BINDERS, (f"({identity}) ∧ ∑ k ∈ Finset.Icc (1 : ℕ) {n}, k = ", _h(1)),
                    _one(value), "ℕ")
    proof = ("have h1 : ∀ m : ℕ, (∑ k ∈ Finset.Icc 1 m, k) * 2 = m * (m + 1) := by",
             "  intro m",
             "  induction m with",
             "  | zero => rfl",
             "  | succ m ih =>",
             "    rw [Finset.sum_Icc_succ_top (by omega), add_mul, ih]",
             "    ring",
             "have h2 : ∀ m : ℕ, ∑ k ∈ Finset.Icc 1 m, k = m * (m + 1) / 2 :=",
             "  fun m : ℕ => (Nat.div_eq_of_eq_mul_left two_pos (h1 m).symm).symm",
             f"exact ⟨h2, (h2 {n}).trans (by norm_num)⟩")
    return LeanBuilt(st, proof, uniqueness_proof=_U_SECOND)


# ---------------------------------------------------------------- 55.5.1: coin change, unordered

def _coin_count(coins: list, target: int) -> int:
    ways = [1] + [0] * target
    for c in coins:
        for s in range(c, target + 1):
            ways[s] += ways[s - c]
    return ways[target]


@_lean_op("coin_change_ways", ("d", "n"), LANE_TYPED, "ℕ",
          "an unordered way to make T from the coins c₁ < … < c_r is the vector of how many of each coin it uses, "
          "c₁ x₁ + … + c_r x_r = T, each xᵢ in range (T / cᵢ + 1): a `Finset.filter` over the product of ranges, "
          "decided by the kernel (question words: count unordered ways to make the target from the coins, "
          "coins={…}, target=…); refs: the coins, T")
def _coin_change_ways(args, value):
    op = "coin_change_ways"
    coins = _ints(op, args[0], "ℕ")
    (target,) = signed_ints(op, [args[1]])
    if not 2 <= len(coins) <= 3 or coins != sorted(set(coins)) or coins[0] < 1 or not 1 <= target <= 40:
        raise LeanOpError("op_arg_type", f"{op}: coins {coins} are not 2 or 3 distinct ascending positive values, "
                                         f"or the target {target} is outside 1..40")
    _disagree(op, [Fraction(_coin_count(coins, target))], value)
    # a coin 1 bounds its count by T itself and adds x, not T / 1 and 1 * x (no-op steps the question does not
    # write, DESIGN-GUIDE N-45)
    ranges = " ×ˢ ".join(f"Finset.range ({target} + 1)" if c == 1 else f"Finset.range ({target} / {c} + 1)"
                         for c in coins)
    if len(coins) == 2:
        var, typ = ("x.1", "x.2"), "ℕ × ℕ"
    else:
        var, typ = ("x.1", "x.2.1", "x.2.2"), "ℕ × ℕ × ℕ"
    total = " + ".join(v if c == 1 else f"{c} * {v}" for c, v in zip(coins, var))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"(({ranges}).filter fun x : {typ} => {total} = {target}).card = ", _h(1)), _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 55.5.2: grid paths avoiding a cell

def _grid_count(r: int, c: int, br: int, bc: int) -> int:
    ways = [[0] * c for _ in range(r)]
    for i in range(r):
        for j in range(c):
            if (i, j) == (br, bc):
                ways[i][j] = 0
            elif i == 0 and j == 0:
                ways[i][j] = 1
            else:
                ways[i][j] = (ways[i - 1][j] if i else 0) + (ways[i][j - 1] if j else 0)
    return ways[r - 1][c - 1]


@_lean_op("grid_paths_avoiding", ("n",) * 8, LANE_TYPED, "ℕ",
          "a monotone path from (0,0) to (x, y) is its step sequence f : Fin (x + y) → Bool with x first-coordinate "
          "steps (`true`); it passes the cell (i, j) exactly when i of its first i + j steps are `true`, so the "
          "paths that avoid the blocked cell are a `Finset.filter` the kernel decides (question words: count "
          "monotone lattice paths avoiding the blocked cell, grid R×C from (0,0) to (R−1,C−1), block=(i,j)); refs: "
          "R, C, the start 0, 0, the end x, y, the block i, j")
def _grid_paths_avoiding(args, value):
    op = "grid_paths_avoiding"
    r, c, x0, y0, x1, y1, br, bc = signed_ints(op, args)
    _expect(op, [x0, y0, x1, y1], [0, 0, r - 1, c - 1], "the corners (0,0) and (R−1,C−1) of the grid")
    if not (2 <= r <= 5 and 2 <= c <= 5 and 0 <= br < r and 0 <= bc < c) or (br, bc) in ((0, 0), (x1, y1)):
        raise LeanOpError("op_arg_type", f"{op}: grid {r}×{c} with block ({br},{bc}) is not a grid of side 2..5 "
                                         "blocked strictly inside a path's ends")
    _disagree(op, [Fraction(_grid_count(r, c, br, bc))], value)
    steps = f"Fin ({x1} + {y1})"
    # the path passes (br, bc) exactly when br of its first br + bc steps go down; a 0 coordinate adds nothing
    # (no `+ 0` step the question does not write, N-45)
    reach = f"{br} + {bc}" if br and bc else str(br + bc)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"(Finset.univ.filter (fun f : {steps} → Bool => (Finset.univ.filter (fun i : {steps} => "
                     f"f i = true)).card = {x1} ∧ (Finset.univ.filter (fun i : {steps} => i.val < {reach} ∧ "
                     f"f i = true)).card ≠ {br})).card = ", _h(1)), _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 56.1: an orbit of Z_n acting on Z_m by translation

@_lean_op("orbit_size_translation", ("n",) * 5, LANE_TYPED, "ℕ",
          "the orbit of a point p of Z_m under g·x = x + g·k mod m, g ∈ Z_n, is the image {(p + g k) mod m : g < n}, "
          "and orbit-stabilizer, the step the question names, is the instance |orb(p)| · |stab(p)| = |G| with the "
          "stabilizer {g : (p + g k) mod m = p}; the kernel counts both (an action exactly when n k ≡ 0 mod m) "
          "(question words: give the orbit size via orbit-stabilizer, G=Z_n, X=Z_m, g·x=x+g·k mod m, point=p); "
          "refs: n, m, k, the modulus m, p")
def _orbit_size_translation(args, value):
    op = "orbit_size_translation"
    n, m, k, m2, p = signed_ints(op, args)
    if m != m2 or not (1 <= n <= 64 and 2 <= m <= 64 and 0 <= k and 0 <= p < m) or (n * k) % m:
        raise LeanOpError("op_arg_type", f"{op}: G=Z_{n} on X=Z_{m} by x + g·{k} mod {m2} at {p} is not an action "
                                         "of the stated form")
    _disagree(op, [Fraction(len({(p + g * k) % m for g in range(n)}))], value)
    act = f"({p} + g.val * {k}) % {m}"
    orbit = f"(Finset.univ.image fun g : Fin {n} => {act}).card"
    stab = f"(Finset.univ.filter fun g : Fin {n} => {act} = {p}).card"
    st = _statement("value", "eq", NO_BINDERS, (f"{orbit} = ", _h(1), f" ∧ {orbit} * {stab} = {n}"), _one(value),
                    "ℕ")
    return LeanBuilt(st, ("exact ⟨by decide +kernel, by decide +kernel⟩",), uniqueness_proof=_U_FIRST)


# ---------------------------------------------------------------- 56.2: admissible Sylow counts

@_lean_op("sylow_admissible_counts", ("n",) * 5, LANE_TYPED, "Finset ℕ",
          "Sylow's theorems bound the number n_p of Sylow p-subgroups of a group of order pᵃ m (p ∤ m): n_p divides "
          "m (`Sylow.card_dvd_index`) and n_p ≡ 1 mod p (`card_sylow_modEq_one`); the admissible counts are the "
          "divisors of m that satisfy both, a `Finset.filter` over `Nat.divisors m` the kernel decides, beside the "
          "stated factorisation (question words: list the admissible Sylow counts n_p, |G|=N=p^a·m, p=…); refs: N, "
          "p, a, m, p")
def _sylow_admissible_counts(args, value):
    op = "sylow_admissible_counts"
    g, p, a, m, p2 = signed_ints(op, args)
    if p != p2 or p not in (2, 3, 5, 7, 11, 13) or a < 1 or m < 1 or m % p == 0 or g != p ** a * m:
        raise LeanOpError("op_arg_type", f"{op}: |G|={g}={p}^{a}·{m}, p={p2} is not a factorisation pᵃ·m with p ∤ m")
    want = {x for x in range(1, m + 1) if m % x == 0 and x % p == 1 % p}
    if _nat_set(op, value) != want:
        raise LeanOpError("value_disagrees", f"{op}: the question's numbers give {_nat_text(want)}; the guess is "
                                             f"{_nat_text(_nat_set(op, value))}")
    st = _statement("value", "eqs", NO_BINDERS,
                    (f"({g} : ℕ) = {p} ^ {a} * {m} ∧ (Nat.divisors {m}).filter (fun x : ℕ => x % {p} = 1) = ", _h(1)),
                    _one(value), "Finset ℕ")
    return LeanBuilt(st, ("exact ⟨by decide +kernel, by decide +kernel⟩",), uniqueness_proof=_U_SECOND)


# ---------------------------------------------------------------- 56.3: |Z_n / ⟨h⟩|

@_lean_op("zmod_quotient_cyclic", ("n", "n"), LANE_TYPED, "ℕ",
          "the order of the quotient group Z_n ⧸ ⟨h⟩ is `Nat.card (ZMod n ⧸ AddSubgroup.zmultiples h)`: Lagrange "
          "(`AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup`), |⟨h⟩| = `addOrderOf h` "
          "(`Nat.card_zmultiples`), and that order o by its definition (`addOrderOf_eq_iff`: o • h = 0 and no "
          "smaller positive multiple is 0, both decided by the kernel) (question words: give the order of the "
          "quotient group G/H, G=Z_n, H=⟨h⟩); refs: n, h")
def _zmod_quotient_cyclic(args, value):
    op = "zmod_quotient_cyclic"
    n, h = signed_ints(op, args)
    if not 2 <= n <= 64 or not 0 <= h < n:
        raise LeanOpError("op_arg_type", f"{op}: Z_{n} with generator {h} is outside 2 ≤ n ≤ 64, 0 ≤ h < n")
    o = n // math.gcd(h, n)
    _disagree(op, [Fraction(n // o)], value)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"Nat.card (ZMod {n} ⧸ AddSubgroup.zmultiples ({h} : ZMod {n})) = ", _h(1)), _one(value), "ℕ")
    proof = (f"have h2 := AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup (AddSubgroup.zmultiples ({h} : "
             f"ZMod {n}))",
             f"rw [Nat.card_zmod, Nat.card_zmultiples, (addOrderOf_eq_iff (n := {o}) (by norm_num)).2 "
             "⟨by decide +kernel, by decide +kernel⟩] at h2",
             "omega")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 56.4: a product in Z_n / (d)

@_lean_op("quotient_ring_product", ("n",) * 4, LANE_TYPED, "ℕ",
          "the product of a and b in the quotient ring Z_n ⧸ (d), `Ideal.Quotient.mk (Ideal.span {d})`, pinned by "
          "its representative v < d: mk (a b) = mk v because a b − v is a multiple of d (`Ideal.Quotient.eq`, "
          "`Ideal.mem_span_singleton`), and two representatives below d with one class are equal (each case decided "
          "by the kernel) (question words: multiply the representatives in the quotient ring, R=Z_n, ideal=(d), "
          "a=…, b=…); refs: n, d, a, b")
def _quotient_ring_product(args, value):
    op = "quotient_ring_product"
    n, d, a, b = signed_ints(op, args)
    if not (2 <= d <= 16 and 2 <= n <= 64 and n % d == 0 and d < n and 0 <= a < d and 0 <= b < d):
        raise LeanOpError("op_arg_type", f"{op}: Z_{n}/({d}) with a={a}, b={b} needs d ∣ n, d < n and a, b < d")
    v = a * b % d
    _disagree(op, [Fraction(v)], value)
    ideal = f"Ideal.span {{({d} : ZMod {n})}}"
    st = _statement("value", "eqs", NO_BINDERS,
                    (f"Ideal.Quotient.mk ({ideal}) ({a} * {b}) = Ideal.Quotient.mk ({ideal}) ((", _h(1),
                     f" : ℕ) : ZMod {n}) ∧ (", _h(1), f" : ℕ) < {d}"), _one(value), "ℕ")
    proof = (f"exact ⟨Ideal.Quotient.eq.2 (Ideal.mem_span_singleton.2 ⟨{(a * b - v) // d}, by decide +kernel⟩), "
             "by decide +kernel⟩",)
    u = ("  intro v1 h\n  have h2 := Ideal.mem_span_singleton.1 (Ideal.Quotient.eq.1 (h.1.symm.trans t.1))\n"
         "  have h3 := h.2\n  interval_cases v1 <;> revert h2 <;> decide +kernel")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 56.5: a product in F_p[x]/(x² + c)

def _zcast(v, p: int) -> str:
    """A natural-number hole or value cast into ZMod p: `((4 : ℕ) : ZMod 5)`."""
    return f"(({v} : ℕ) : ZMod {p})"


def _cast_lemmas(values) -> str:
    """The simp lemmas that turn `C ((v : ℕ) : ZMod p)` into the numeral v, for exactly the values present (a lemma
    no value needs is a linter warning in the body, R-1)."""
    cast = {0: "Nat.cast_zero", 1: "Nat.cast_one"}
    hom = {0: "map_zero", 1: "map_one"}
    vals = sorted(set(values))
    names = [cast.get(v, "Nat.cast_ofNat") for v in vals] + [hom.get(v, "map_ofNat") for v in vals]
    return ", ".join(dict.fromkeys(names))


@_lean_op("quadratic_quotient_product", ("n",) * 6, LANE_TYPED, "ℕ ; ℕ",
          "the product of a₁x + a₀ and b₁x + b₀ in F_p[x]/(x² + c), Mathlib's `AdjoinRoot (X ^ 2 + c)` over "
          "`ZMod p`, as its representative v₁ x + v₀ with v₁, v₀ < p: `AdjoinRoot.mk_eq_mk` (the difference is "
          "(x² + c) times the x² coefficient a₁b₁), the coefficients reduced by `reduce_mod_char`; the "
          "representative is unique because a nonzero multiple of x² + c has degree at least 2 "
          "(`Polynomial.eq_zero_of_dvd_of_degree_lt`) (question words: multiply and reduce in the toy field "
          "extension, F_p[x]/(x²+c), a=a₁x+a₀, b=b₁x+b₀); refs: p, c, a₁, a₀, b₁, b₀")
def _quadratic_quotient_product(args, value):
    op = "quadratic_quotient_product"
    p, c, a1, a0, b1, b0 = signed_ints(op, args)
    if p not in (2, 3, 5, 7, 11, 13) or not 0 <= c < p or any(not 0 <= x < p for x in (a1, a0, b1, b0)):
        raise LeanOpError("op_arg_type", f"{op}: F_{p}[x]/(x²+{c}) with a={a1}x+{a0}, b={b1}x+{b0} needs a prime p "
                                         "below 14 and residues 0..p−1")
    x2, x1, x0 = a1 * b1, a1 * b0 + a0 * b1, a0 * b0
    v1, v0 = x1 % p, (x0 - c * x2) % p
    _disagree(op, [Fraction(v1), Fraction(v0)], value)
    poly = f"(Polynomial.X ^ 2 + {c} : Polynomial (ZMod {p}))"
    prod = f"(({a1} * Polynomial.X + {a0}) * ({b1} * Polynomial.X + {b0}))"
    st = _statement("value", "eqs", NO_BINDERS,
                    (f"AdjoinRoot.mk {poly} {prod} = AdjoinRoot.mk {poly} (Polynomial.C ((", _h(1),
                     f" : ℕ) : ZMod {p}) * Polynomial.X + Polynomial.C ((", _h(2), f" : ℕ) : ZMod {p})) ∧ (", _h(1),
                     f" : ℕ) < {p} ∧ (", _h(2), f" : ℕ) < {p}"), list(value), "ℕ ; ℕ")
    # over ℤ the difference is x2 (x² + c) + (x1 − v1) x + (x0 − c x2 − v0); `ring` closes it when the last two
    # terms are 0, else `reduce_mod_char` removes the multiples of p that `ring_nf` leaves
    exact = x1 == v1 and x0 - c * x2 == v0
    proof = (f"refine ⟨AdjoinRoot.mk_eq_mk.2 ⟨{x2}, ?_⟩, by decide +kernel, by decide +kernel⟩",
             f"simp only [{_cast_lemmas((v1, v0))}]") + (("ring",) if exact else ("ring_nf", "reduce_mod_char"))
    w1, w0 = _zcast("v1", p), _zcast("v2", p)
    u = ("  intro v1 v2 h\n"
         f"  haveI := Fact.mk (by norm_num : Nat.Prime {p})\n"
         "  have h2 := AdjoinRoot.mk_eq_mk.1 (h.1.symm.trans t.1)\n"
         f"  have h3 : Polynomial.C {w1} * Polynomial.X + Polynomial.C {w0} - (Polynomial.C {_zcast(v1, p)} * "
         f"Polynomial.X + Polynomial.C {_zcast(v0, p)}) = 0 := by\n"
         "    refine Polynomial.eq_zero_of_dvd_of_degree_lt h2 ?_\n"
         f"    rw [show {poly}.degree = 2 by compute_degree!]\n"
         "    exact (Polynomial.degree_le_of_natDegree_le (n := 1) (by compute_degree!)).trans_lt (by decide)\n"
         "  have h4 := congrArg (Polynomial.coeff · 1) h3\n"
         "  have h5 := congrArg (Polynomial.coeff · 0) h3\n"
         "  simp only [Polynomial.coeff_sub, Polynomial.coeff_add, Polynomial.coeff_C, Polynomial.coeff_C_mul, "
         "Polynomial.coeff_X_one, Polynomial.coeff_X_zero] at h4 h5\n"
         "  norm_num at h4 h5\n"
         f"  have h6 : {w1} = {_zcast(v1, p)} := by linear_combination h4\n"
         f"  have h7 : {w0} = {_zcast(v0, p)} := by linear_combination h5\n"
         "  rw [ZMod.natCast_eq_natCast_iff'] at h6 h7\n"
         "  omega")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 56.6: the roots of x² + c over F_p, or irreducible

_IRREDUCIBLE = "irreducible"
_VALUE = LS.VALUE_OUTCOME


@_lean_op("roots_or_irreducible", ("n", "n"), LANE_TYPED, "Finset ℕ",
          "x² + c over F_p (`Polynomial (ZMod p)`, p prime) has a root or is irreducible: with a root r, "
          "`degree_eq_one_of_irreducible_of_root` refutes irreducibility and the roots are the representatives "
          "x < p with x² + c = 0 in `ZMod p`, a `Finset.filter` the kernel decides; with no root, "
          "`irreducible_of_degree_le_three_of_not_isRoot` proves `Irreducible` (question words: find the roots over "
          "F_p, or declare irreducible, f(x)=x²+c, p=…); refs: c, p", kind="verdict")
def _roots_or_irreducible(args, outcome, value):
    op = "roots_or_irreducible"
    c, p = signed_ints(op, args)
    if p not in (2, 3, 5, 7, 11, 13, 17, 19, 23) or not 0 <= c < p:
        raise LeanOpError("op_arg_type", f"{op}: p = {p} is not a prime below 24, or c = {c} is not a residue")
    roots = {x for x in range(p) if (x * x + c) % p == 0}
    _decided(op, outcome, _VALUE if roots else _IRREDUCIBLE, (_VALUE, _IRREDUCIBLE), f"roots {sorted(roots)}")
    f = f"(Polynomial.X ^ 2 + Polynomial.C {c} : Polynomial (ZMod {p}))"
    def prime(h):
        return f"have {h} : Fact (Nat.Prime {p}) := ⟨by norm_num⟩"

    def rooted(vals):
        return _statement("value", "eqs", NO_BINDERS,
                          (f"¬ Irreducible {f} ∧ (Finset.range {p}).filter (fun x : ℕ => (x : ZMod {p}) ^ 2 + {c} = 0) "
                           "= ", _h(1)), vals, "Finset ℕ")

    irreducible = _statement("verdict", "prop", NO_BINDERS, (f"Irreducible {f}",), (), "")
    if roots:
        if _nat_set(op, value) != roots:
            raise LeanOpError("value_disagrees", f"{op}: the roots are {_nat_text(roots)}; the guess is "
                                                 f"{_nat_text(_nat_set(op, value))}")
        r = min(roots)
        proof = (f"have h2 : ({r} : ZMod {p}) ^ 2 + {c} = 0 := by decide +kernel",
                 "refine ⟨fun h3 => ?_, by decide +kernel⟩", prime("h4"),
                 f"have h5 := Polynomial.degree_eq_one_of_irreducible_of_root h3 (x := {r}) "
                 "(by simpa [Polynomial.IsRoot.def] using h2)",
                 "rw [Polynomial.degree_X_pow_add_C (by norm_num)] at h5", "norm_num at h5")
        return LeanBuilt(rooted(value), proof, uniqueness_proof=_U_SECOND, others=((_IRREDUCIBLE, irreducible),),
                         refutes=((_IRREDUCIBLE, ("exact t.1",)),))
    if value:
        raise LeanOpError("op_typing", f"{op}: the label {_IRREDUCIBLE!r} has no holes; got {len(value)}")
    proof = (f"have h2 : ∀ x : ZMod {p}, x ^ 2 + {c} ≠ 0 := by decide +kernel", prime("h3"),
             "apply Polynomial.irreducible_of_degree_le_three_of_not_isRoot",
             "· rw [Polynomial.natDegree_X_pow_add_C]", "  norm_num",
             "· intro x", "  simpa [Polynomial.IsRoot.def] using h2 x")
    refute = ("rintro ⟨v1, h2, h3⟩", "exact h2 t")
    return LeanBuilt(irreducible, proof, others=((_VALUE, rooted([Lit("∅")])),), refutes=((_VALUE, refute),))
