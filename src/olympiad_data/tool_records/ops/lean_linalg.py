"""Lean ops of bands 33 (linear algebra 2) and 37 (ML math) (Spec 03, W-LA33).

Band 33 asks for eigen-structure and inner-product facts of 2x2 rational matrices; band 37 asks for the exact
information quantities and fits of small ML examples. Every op reads the question's structures (`dN`) and numbers
(`nN`), computes the value or the verdict itself, and refuses a guess that names another value (`value_disagrees`)
or another outcome (`verdict_disagrees`), so a false statement never reaches the kernel. The statements use
Mathlib's own notions where Mathlib has one:

- `LinearIndependent`, `Module.finrank` of a span (33.1, 33.2), `Matrix.mulVec` (33.3, 33.10);
- `spectrum ℚ` of a matrix (33.4, 33.13, 33.14): the proof goes through `Matrix.mem_spectrum_iff_isRoot_charpoly`
  and `Matrix.charpoly_fin_two`;
- `Module.End.HasEigenvector` of `Matrix.toLin'` (33.5), `P⁻¹` (33.6), `Matrix.PosDef` (33.11);
- the orthogonal projection `(ℝ ∙ u).starProjection` and `InnerProductSpace.gramSchmidt` on `EuclideanSpace ℝ (Fin 2)`
  (33.7, 33.8), read back to `Fin 2 → ℝ` through `EuclideanSpace.equiv`;
- the normal equations `(Aᵀ A) x̂ = Aᵀ b` (33.9, 37.8, 69.4), which is what the question asks;
- `Real.logb 2` for bits (37.2-37.4), `Matrix.vecMulVec` for the covariance (37.5), the least-squares line as the
  minimum of the squared error over every line (37.7), `deriv` (37.9).

A structure the statement uses twice is a binder with its defining hypothesis (STYLE §5.2, L68); one used once is
written in place.
"""
from __future__ import annotations

import math
from fractions import Fraction

from olympiad_data.tool_records.ops import lean as L
from olympiad_data.tool_records.ops.lean import (
    LANE_TYPED,
    NO_BINDERS,
    LeanBuilt,
    LeanOpError,
    _h,
    _lean_op,
    _statement,
    number_term,
)
from olympiad_data.tool_records.ops.lean_analysis_verdict import _rank_one_proof

_MAT22Q = "Matrix (Fin 2) (Fin 2) ℚ"
_E2 = "EuclideanSpace ℝ (Fin 2)"
_EQUIV = "(EuclideanSpace.equiv (Fin 2) ℝ)"


# ---------------------------------------------------------------- question data

def _numeral(text: str) -> Fraction:
    """A structure element (`−7`, `3`, `2/5`) as an exact rational."""
    t = text.replace("−", "-").strip()
    if "." in t:
        raise LeanOpError("op_arg_type", f"{text!r} is a decimal: the op reads integers and p/q")
    return Fraction(t)


def _group(atom):
    node = getattr(atom, "node", None)
    if not isinstance(node, tuple) or node[0] != "group" or node[2]:
        raise LeanOpError("op_arg_type", f"{getattr(atom, 'ref', atom)} is not a bracket structure")
    return node


def _vector(atom, size: int | None = None) -> list:
    """The numbers of a flat structure `[a, b]` or `(a, b, c)`, in question order."""
    _, _, _, items = _group(atom)
    if not items or any(x[:2] != ("atom", "number") for x in items):
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r} is not a flat list of numbers")
    out = [_numeral(x[2]) for x in items]
    if size is not None and len(out) != size:
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r} has {len(out)} entries, not {size}")
    return out


def _matrix(atom, shape: tuple | None = None) -> list:
    """The rows of a structure `[[a, b], [c, d]]`, each a list of rationals."""
    _, op, _, items = _group(atom)
    if op != "[" or not items or any(x[0] != "group" for x in items):
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r} is not a list of rows")
    rows = []
    for r in items:
        if r[1] != "[" or r[2] or not r[3] or any(x[:2] != ("atom", "number") for x in r[3]):
            raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r}: a row is not a list of numbers")
        rows.append([_numeral(x[2]) for x in r[3]])
    if len({len(r) for r in rows}) != 1:
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r}: the rows differ in length")
    if shape is not None and (len(rows), len(rows[0])) != shape:
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r} is {len(rows)}x{len(rows[0])}, not "
                                         f"{shape[0]}x{shape[1]}")
    return rows


def _int_number(op: str, ref) -> int:
    text = number_term(ref).text
    try:
        return int(text)
    except ValueError:
        raise LeanOpError("op_arg_type", f"{op}: {ref.ref} {ref.text!r} is not an integer") from None


# ---------------------------------------------------------------- Lean text

def _lit(q: Fraction) -> str:
    """An exact rational as a Lean literal: `-7 / 2`, `3`."""
    q = Fraction(q)
    return str(q.numerator) if q.denominator == 1 else f"{q.numerator} / {q.denominator}"


def _par(q: Fraction) -> str:
    """The literal in an operand position: parenthesized when negative or a fraction."""
    q = Fraction(q)
    return _lit(q) if q >= 0 and q.denominator == 1 else f"({_lit(q)})"


def _vec(xs: list) -> str:
    return "![" + ", ".join(_lit(x) for x in xs) + "]"


def _evec(xs: list) -> str:
    return "!₂[" + ", ".join(_lit(x) for x in xs) + "]"


def _mat(rows: list) -> str:
    return "!![" + "; ".join(", ".join(_lit(x) for x in r) for r in rows) + "]"


def _lin(terms: list) -> str:
    """`a * x 0 + b * x 1` with the signs folded (`6 * x 0 - x 1`); a zero coefficient stays (`0 * x 1`)."""
    out = ""
    for k, (c, name) in enumerate(terms):
        c = Fraction(c)
        mag = abs(c)
        piece = name if mag == 1 else f"{_lit(mag)} * {name}"
        if k == 0:
            out = ("-" if c < 0 else "") + piece
        else:
            out += (" - " if c < 0 else " + ") + piece
    return out


# ---------------------------------------------------------------- the guess

def _lit_values(value) -> list:
    """The rationals a lane-typed hole writes, in its order (`![-2, 0]`, `!![1, 2; 3, 4]`, `{-4, 0}`, `49 / 38`)."""
    out = []
    for v in L._one(value):
        text = v.text if isinstance(v, L.Lit) else str(v)
        body = text.strip()
        for head in ("!![", "!₂[", "![", "{", "("):
            if body.startswith(head):
                body = body[len(head):]
                break
        body = body.rstrip("]})")
        for piece in body.replace(";", ",").split(","):
            p = piece.strip().replace(" ", "")
            if not p:
                continue
            try:
                out.append(Fraction(p))
            except ValueError:
                raise LeanOpError("op_value", f"the hole {text!r} holds {piece.strip()!r}, not a rational") from None
    return out


def _disagree(op: str, want: list, value, unordered: bool = False) -> None:
    got = _lit_values(value)
    if (sorted(got) if unordered else got) != (sorted(want) if unordered else list(want)):
        shown = ", ".join(_lit(x) for x in want)
        raise LeanOpError("value_disagrees", f"{op}: the question's numbers give {shown}; the guess is "
                                             f"{', '.join(_lit(x) for x in got)}")


def _decided(op: str, outcome: str, decided: str, outcomes: tuple, why: str) -> None:
    if outcome not in outcomes:
        raise LeanOpError("verdict_outcome", f"{op} decides one of {list(outcomes)}, not {outcome!r}")
    if outcome != decided:
        raise LeanOpError("verdict_disagrees", f"{op}: the question's numbers decide {decided!r} ({why}); the guess "
                                               f"names {outcome!r}")


def _placeholder(n: int) -> list:
    """The hole values of an outcome's statement that only stands as an alternative (exclusivity fills `v1`, …)."""
    return [L.Lit("0")] * n


# ---------------------------------------------------------------- 33.1: independent (det) or dependent (c2 = k c1)

_DET, _MULT = "yes,det=$0", "no,k=$0"


def _pair_binders(c1: list, c2: list, field: str):
    return (NO_BINDERS.data("c1 c2", f"Fin 2 → {field}").hyp(L.Term(f"c1 = {_vec(c1)}", L.REL))
            .hyp(L.Term(f"c2 = {_vec(c2)}", L.REL)))


def _pair_independent(field: str) -> tuple:
    """`LinearIndependent F ![c1, c2]` after `subst`: `LinearIndependent.pair_iff`, then the two component equations
    of `s • c1 + u • c2 = 0` (a nonzero determinant) give s = u = 0."""
    return (f"rw [LinearIndependent.pair_iff]", "intro s u h3", "have h4 := congrFun h3 0",
            "have h5 := congrFun h3 1", "simp at h4 h5", "constructor <;> linarith")


def _pair_dependent(c1: list, c2: list, k: Fraction) -> tuple:
    """`¬ LinearIndependent` when c2 = k c1: the combination k • c1 − 1 • c2 = 0 has a nonzero coefficient."""
    return ("rw [LinearIndependent.pair_iff] at h3", f"have h4 := h3 {_par(k)} (-1) (by ext i; fin_cases i <;> norm_num)",
            "norm_num at h4")


@_lean_op("independence_witness", ("d", "d"), LANE_TYPED, "ℚ",
          "whether two vectors of ℚ² are linearly independent, with the witness the DSL writes: independent with "
          "det[c1 | c2] ≠ 0 (`LinearIndependent.pair_iff`, two component equations), or dependent with c2 = k • c1 "
          "(the combination k • c1 − c2 = 0) (question words: are the vectors c1, c2 linearly independent); refs: "
          "c1, c2", kind="verdict")
def _independence_witness(args, outcome, value):
    op = "independence_witness"
    c1, c2 = _vector(args[0], 2), _vector(args[1], 2)
    if c1 == [0, 0]:
        raise LeanOpError("op_arg_type", f"{op}: c1 is the zero vector, so no k writes c2 = k • c1")
    det = c1[0] * c2[1] - c1[1] * c2[0]
    _decided(op, outcome, _DET if det != 0 else _MULT, (_DET, _MULT), f"det = {_lit(det)}")
    b = _pair_binders(c1, c2, "ℚ")

    def indep(vals):
        return _statement("value", "eqs", b, ("LinearIndependent ℚ ![c1, c2] ∧ (Matrix.of ![c1, c2]).det = ", _h(1)),
                          vals, "ℚ")

    def dep(vals):
        return _statement("value", "eqs", b, ("¬ LinearIndependent ℚ ![c1, c2] ∧ c2 = (", _h(1), " : ℚ) • c1"),
                          vals, "ℚ")

    if outcome == _DET:
        _disagree(op, [det], value)
        proof = ("subst h1 h2", "refine ⟨?_, by norm_num [Matrix.det_fin_two_of]⟩") + _pair_independent("ℚ")
        u = "  intro v1 h\n  exact (h _ _ rfl rfl).2.symm.trans (t _ _ rfl rfl).2"
        refute = ("rintro ⟨v1, h3⟩", "exact (h3 _ _ rfl rfl).1 (t _ _ rfl rfl).1")
        return LeanBuilt(indep(value), proof, uniqueness_proof=u, others=((_MULT, dep(_placeholder(1))),),
                         refutes=((_MULT, refute),))
    j = 0 if c1[0] != 0 else 1
    k = c2[j] / c1[j]
    _disagree(op, [k], value)
    proof = (("subst h1 h2", "refine ⟨fun h3 => ?_, by ext i; fin_cases i <;> norm_num⟩")
             + _pair_dependent(c1, c2, k))
    u = (f"  intro v1 h\n  have h3 := congrFun ((h _ _ rfl rfl).2.symm.trans (t _ _ rfl rfl).2) {j}\n"
         "  norm_num at h3\n  linarith")
    refute = ("rintro ⟨v1, h3⟩", "exact (t _ _ rfl rfl).1 (h3 _ _ rfl rfl).1")
    return LeanBuilt(dep(value), proof, uniqueness_proof=u, others=((_DET, indep(_placeholder(1))),),
                     refutes=((_DET, refute),))


# ---------------------------------------------------------------- 33.2: a basis of ℝ², and the dimension of the span

_BASIS, _NOT_BASIS = "basis,dim=2", "not_basis,dim=1"
_SPAN_RANK = "Module.finrank ℝ (Submodule.span ℝ (Set.range ![c1, c2]))"


@_lean_op("basis_dimension", ("d", "d"), LANE_TYPED, "",
          "whether two vectors of ℝ² form a basis, and the dimension of their span: independent and a span of "
          "`Module.finrank` 2 (`finrank_span_eq_card`), or dependent with a span of finrank 1 (c1 is a multiple of the "
          "nonzero c2, `Submodule.span_insert_eq_span`, `finrank_span_singleton`) (question words: do c1, c2 form a "
          "basis of R², give the dimension of their span); refs: c1, c2", kind="verdict")
def _basis_dimension(args, outcome, value):
    op = "basis_dimension"
    if value:
        raise LeanOpError("op_typing", f"{op} states a label outcome, which has no holes; got {len(value)}")
    c1, c2 = _vector(args[0], 2), _vector(args[1], 2)
    if c1 == [0, 0] and c2 == [0, 0]:
        raise LeanOpError("op_arg_type", f"{op}: both vectors are zero, a span of dimension 0")
    det = c1[0] * c2[1] - c1[1] * c2[0]
    _decided(op, outcome, _BASIS if det != 0 else _NOT_BASIS, (_BASIS, _NOT_BASIS), f"det = {_lit(det)}")
    b = _pair_binders(c1, c2, "ℝ")
    basis = L.Statement("verdict", "prop", b, (f"LinearIndependent ℝ ![c1, c2] ∧ {_SPAN_RANK} = 2",))
    line = L.Statement("verdict", "prop", b, (f"¬ LinearIndependent ℝ ![c1, c2] ∧ {_SPAN_RANK} = 1",))
    if outcome == _BASIS:
        proof = (("subst h1 h2", f"have h3 : LinearIndependent ℝ ![({_vec(c1)} : Fin 2 → ℝ), {_vec(c2)}] := by")
                 + tuple("  " + ln for ln in _pair_independent("ℝ"))
                 + ("exact ⟨h3, by rw [finrank_span_eq_card h3]; simp⟩",))
        refute = ("intro h3", "exact (h3 _ _ rfl rfl).1 (t _ _ rfl rfl).1")
        return LeanBuilt(basis, proof, others=((_NOT_BASIS, line),), refutes=((_NOT_BASIS, refute),))
    # c1 and c2 are parallel and nonzero, so their zero entries sit at the same places: the span is that of c2
    if c1 == [0, 0] or c2 == [0, 0]:
        raise LeanOpError("op_arg_type", f"{op}: a zero vector; the op states the span of two nonzero parallel vectors")
    j = 0 if c1[0] != 0 else 1
    k, r = c2[j] / c1[j], c1[j] / c2[j]
    span = ("rw [Matrix.range_cons, Matrix.range_cons, Matrix.range_empty, Set.union_empty, Set.singleton_union,",
            f"  Submodule.span_insert_eq_span (Submodule.mem_span_singleton.2 ⟨{_lit(r)}, by ext i; fin_cases i <;> "
            "norm_num⟩)]")
    proof = (("subst h1 h2", "refine ⟨fun h3 => ?_, ?_⟩")
             + tuple("· " + ln if i == 0 else "  " + ln for i, ln in enumerate(_pair_dependent(c1, c2, k)))
             + tuple("· " + ln if i == 0 else "  " + ln for i, ln in enumerate(span))
             + (f"  exact finrank_span_singleton (by intro h4; have h5 := congrFun h4 {j}; norm_num at h5)",))
    refute = ("intro h3", "exact (t _ _ rfl rfl).1 (h3 _ _ rfl rfl).1")
    return LeanBuilt(line, proof, others=((_BASIS, basis),), refutes=((_BASIS, refute),))


# ---------------------------------------------------------------- 33.3: coordinates in the basis of B's columns

@_lean_op("basis_coordinates", ("d", "d"), LANE_TYPED, "Fin 2 → ℚ",
          "the coordinates c of x in the basis of B's columns: B.mulVec c = x, unique since det B ≠ 0 (the two "
          "component equations; `linarith`) (question words: find the coordinates of x in the basis given by the "
          "columns of B); refs: B, x")
def _basis_coordinates(args, value):
    op = "basis_coordinates"
    bm, x = _matrix(args[0], (2, 2)), _vector(args[1], 2)
    det = bm[0][0] * bm[1][1] - bm[0][1] * bm[1][0]
    if det == 0:
        raise LeanOpError("op_arg_type", f"{op}: det B = 0, the columns are not a basis")
    c = [(x[0] * bm[1][1] - bm[0][1] * x[1]) / det, (bm[0][0] * x[1] - x[0] * bm[1][0]) / det]
    _disagree(op, c, value)
    m = f"({_mat(bm)} : {_MAT22Q})"
    st = _statement("value", "eq", NO_BINDERS, (f"{m}.mulVec ", _h(1), f" = {_vec(x)}"), L._one(value), "Fin 2 → ℚ")
    proof = ("ext i", "fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]")
    u = (f"  intro v1 h\n  have h1 := congrFun h 0\n  have h2 := congrFun h 1\n"
         "  simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h1 h2\n  ext i\n  fin_cases i <;> simp <;> linarith")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 33.4, 33.13, 33.14: the eigenvalues

def _rational_sqrt(q: Fraction) -> Fraction | None:
    if q < 0:
        return None
    a, b = math.isqrt(q.numerator), math.isqrt(q.denominator)
    return Fraction(a, b) if a * a == q.numerator and b * b == q.denominator else None


def _factor(root: Fraction) -> str:
    """`x - r` with the sign folded: `x + 4`, `x - 2 / 3`, and `x` for r = 0."""
    if root == 0:
        return "x"
    return f"x + {_lit(-root)}" if root < 0 else f"x - {_lit(root)}"


def _two_eigenvalues(op: str, a: list) -> tuple:
    """(trace, det, λ₁ < λ₂): the two distinct rational roots of x² − tr x + det, or refused."""
    tr, det = a[0][0] + a[1][1], a[0][0] * a[1][1] - a[0][1] * a[1][0]
    root = _rational_sqrt(tr * tr - 4 * det)
    if root is None or root == 0:
        raise LeanOpError("op_arg_type", f"{op}: the characteristic polynomial has no two distinct rational roots "
                                         f"(discriminant {_lit(tr * tr - 4 * det)})")
    return tr, det, ((tr - root) / 2, (tr + root) / 2)


def _spectrum_proof(m: str, tr: Fraction, det: Fraction, order: list) -> tuple:
    """`spectrum ℚ m = {order[0], order[1]}` by the characteristic polynomial: x is a root iff (x − λ₁)(x − λ₂) = 0,
    factored in the order the set literal lists them, so `left`/`right` pick the matching element."""
    first, second = order
    return (f"have h1 : {m}.trace = {_lit(tr)} := by norm_num [Matrix.trace_fin_two]",
            f"have h2 : {m}.det = {_lit(det)} := by norm_num [Matrix.det_fin_two_of]",
            "ext x",
            "rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]",
            "simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, "
            "Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]",
            "constructor",
            "· intro h3",
            f"  have h4 : {_factor_operand(first)} * {_factor_operand(second)} = 0 := by linear_combination h3",
            "  rcases mul_eq_zero.1 h4 with h5 | h5",
            "  · left",
            "    linarith",
            "  · right",
            "    linarith",
            "· rintro (h3 | h3) <;> subst h3 <;> norm_num")


def _factor_operand(root: Fraction) -> str:
    """The factor as a product operand: `x` for r = 0, else `(x - r)` (no parentheses around a bare `x`)."""
    return "x" if root == 0 else f"({_factor(root)})"


@_lean_op("matrix_eigenvalues", ("d",), LANE_TYPED, "Set ℚ",
          "the eigenvalues of a 2x2 rational matrix as `spectrum ℚ A`: x is in the spectrum iff it is a root of "
          "the characteristic polynomial (`Matrix.mem_spectrum_iff_isRoot_charpoly`), which is "
          "x² − tr(A)·x + det(A) (`Matrix.charpoly_fin_two`); its two distinct rational roots factor it "
          "(question words: find the eigenvalues of A); refs: A")
def _matrix_eigenvalues(args, value):
    op = "matrix_eigenvalues"
    a = _matrix(args[0], (2, 2))
    tr, det, eig = _two_eigenvalues(op, a)
    _disagree(op, list(eig), value, unordered=True)
    m = f"({_mat(a)} : {_MAT22Q})"
    st = _statement("value", "eq", NO_BINDERS, (f"spectrum ℚ {m} = ", _h(1)), L._one(value), "Set ℚ")
    proof = _spectrum_proof(m, tr, det, _lit_values(value))
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact h.symm.trans t")


@_lean_op("rank_and_eigenvalues", ("d",), LANE_TYPED, "ℕ ; Set ℚ",
          "the rank of a 2x2 rational matrix and its eigenvalues (the 33.12 beside sibling, which asks for the rank "
          "where 33.12 writes \"dimension\"): rank 2 from det A ≠ 0 (`Matrix.rank_of_isUnit`), rank 1 from a "
          "factorisation u vᵀ and a nonzero entry; the spectrum by the characteristic polynomial (question words: "
          "find the rank of A and the eigenvalues of A); refs: A")
def _rank_and_eigenvalues(args, value):
    op = "rank_and_eigenvalues"
    a = _matrix(args[0], (2, 2))
    if a == [[0, 0], [0, 0]]:
        raise LeanOpError("op_arg_type", f"{op}: A = 0 has rank 0; the op states rank 1 or 2")
    tr, det, eig = _two_eigenvalues(op, a)
    vals = L._one(value)
    if len(vals) != 2:
        raise LeanOpError("op_value", f"{op}: two holes (the rank, the spectrum), got {len(vals)}")
    rank = 2 if det != 0 else 1
    _disagree(op, [Fraction(rank)], [vals[0]])
    _disagree(op, list(eig), [vals[1]], unordered=True)
    binders = NO_BINDERS.data("A", _MAT22Q).hyp(L.Term(f"A = {_mat(a)}", L.REL))
    st = _statement("value", "eqs", binders, ("A.rank = ", _h(1), " ∧ spectrum ℚ A = ", _h(2)), vals, "ℕ ; Set ℚ")
    if rank == 2:
        rank_lines = ("· exact Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 "
                      "(by norm_num [Matrix.det_fin_two]))",)
    else:
        rank_lines = (f"· refine {_rank_one_proof([x for r in a for x in r], 2, 2)}", "  ext i j",
                      "  fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]")
    # after `subst h1` the goal holds the literal, so the trace and det lemmas name it
    spec = _spectrum_proof(f"({_mat(a)} : {_MAT22Q})", tr, det, _lit_values([vals[1]]))
    proof = ("subst h1", "refine ⟨?_, ?_⟩") + rank_lines + tuple(("· " if k == 0 else "  ") + ln
                                                                for k, ln in enumerate(spec))
    u = "  intro v1 v2 h\n  exact ⟨(h _ rfl).1.symm.trans (t _ rfl).1, (h _ rfl).2.symm.trans (t _ rfl).2⟩"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- entrywise holes (33.5, 33.6)
#
# A pattern outcome reads each capture as a scalar (`lane_spec.outcome_typing`), so a vector or matrix the DSL writes
# inside a verdict (`yes,Av=[0,0]`) is one capture per entry: the statement writes `![?1, ?2]` or `!![?1, ?2; ?3, ?4]`,
# and `u` reads each entry back with `congrFun`.


def _vec_holes(first: int) -> tuple:
    return ("![", _h(first), ", ", _h(first + 1), "]")


def _mat_holes(first: int) -> tuple:
    return ("!![", _h(first), ", ", _h(first + 1), "; ", _h(first + 2), ", ", _h(first + 3), "]")


def _entry_uniqueness(n_binders: int, entries: tuple) -> str:
    """`u` of a statement `… ∧ X = <entry holes>`: read every entry of the second conjunct's equality under `h`
    against the one `t` gives."""
    names = " ".join(f"v{k + 1}" for k in range(len(entries)))
    us = " ".join("_" for _ in range(n_binders)) + " " + " ".join("rfl" for _ in range(n_binders))
    hs = [f"h{k + 4}" for k in range(len(entries))]
    lines = [f"  intro {names} h", f"  have h3 := (h {us}).2.symm.trans (t {us}).2"]
    lines += [f"  have {hk} := {e}" for hk, e in zip(hs, entries)]
    lines += [f"  simp at {' '.join(hs)}", "  refine ⟨" + ", ".join("?_" for _ in entries) + "⟩ <;> linarith"]
    return "\n".join(lines)


_VEC_ENTRIES = ("congrFun h3 0", "congrFun h3 1")
_MAT_ENTRIES = ("congrFun (congrFun h3 0) 0", "congrFun (congrFun h3 0) 1", "congrFun (congrFun h3 1) 0",
                "congrFun (congrFun h3 1) 1")


# ---------------------------------------------------------------- 33.5: is v an eigenvector of A for λ

_EIG_YES, _EIG_NO = "yes,Av=[$0,$1]", "no,r=[$0,$1]"


def _mulvec(a: list, v: list) -> list:
    return [a[0][0] * v[0] + a[0][1] * v[1], a[1][0] * v[0] + a[1][1] * v[1]]


def _smul_text(lam: int) -> str:
    """`A.mulVec v - λ • v` with the sign of λ folded (`+ (4 : ℚ) • v` for λ = −4); λ = 0 stays as written."""
    return f"A.mulVec v + ({-lam} : ℚ) • v" if lam < 0 else f"A.mulVec v - ({lam} : ℚ) • v"


@_lean_op("eigenvector_check", ("d", "n", "d"), LANE_TYPED, "ℚ",
          "whether v is an eigenvector of A for λ (`Module.End.HasEigenvector (Matrix.toLin' A) λ v`: v ≠ 0 and "
          "A v = λ v), with the vector the DSL writes: A v when it is, the residual A v − λ v when it is not (a "
          "nonzero residual component, or v = 0) (question words: is v an eigenvector of A for eigenvalue λ); refs: "
          "A, λ, v", kind="verdict")
def _eigenvector_check(args, outcome, value):
    op = "eigenvector_check"
    a, v = _matrix(args[0], (2, 2)), _vector(args[2], 2)
    lam = _int_number(op, args[1])
    av = _mulvec(a, v)
    res = [av[0] - lam * v[0], av[1] - lam * v[1]]
    is_eig = v != [0, 0] and res == [0, 0]
    _decided(op, outcome, _EIG_YES if is_eig else _EIG_NO, (_EIG_YES, _EIG_NO), f"A v − λ v = {res}, v = {v}")
    b = (NO_BINDERS.data("A", _MAT22Q).data("v", "Fin 2 → ℚ").hyp(L.Term(f"A = {_mat(a)}", L.REL))
         .hyp(L.Term(f"v = {_vec(v)}", L.REL)))
    lam_t = number_term(args[1]).arg()
    has = f"Module.End.HasEigenvector (Matrix.toLin' A) {lam_t} v"

    def yes(vals):
        return _statement("value", "eqs", b, (f"{has} ∧ A.mulVec v = ",) + _vec_holes(1), vals, "ℚ ; ℚ")

    def no(vals):
        return _statement("value", "eqs", b, (f"¬ {has} ∧ {_smul_text(lam)} = ",) + _vec_holes(1), vals, "ℚ ; ℚ")

    comp = "fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]"
    u = _entry_uniqueness(2, _VEC_ENTRIES)
    if outcome == _EIG_YES:
        _disagree(op, av, value)
        j = 0 if v[0] != 0 else 1
        proof = ("subst h1 h2", "refine ⟨Module.End.hasEigenvector_iff.2 ⟨?_, ?_⟩, ?_⟩",
                 "· rw [Module.End.mem_eigenspace_iff, Matrix.toLin'_apply]", "  ext i", f"  {comp}",
                 "· intro h3", f"  have h4 := congrFun h3 {j}", "  norm_num at h4", "· ext i", f"  {comp}")
        refute = ("rintro ⟨v1, v2, h3⟩", "exact (h3 _ _ rfl rfl).1 (t _ _ rfl rfl).1")
        return LeanBuilt(yes(value), proof, uniqueness_proof=u, others=((_EIG_NO, no(_placeholder(2))),),
                         refutes=((_EIG_NO, refute),))
    _disagree(op, res, value)
    if v == [0, 0]:
        # v = 0 is no eigenvector; `rfl` does not close `![0, 0] = 0` on every instance, so the entries are compared
        first = ("refine ⟨fun h3 => (Module.End.hasEigenvector_iff.1 h3).2 (by ext i; fin_cases i <;> simp), ?_⟩",)
    else:
        j = 0 if res[0] != 0 else 1
        first = ("refine ⟨fun h3 => ?_, ?_⟩",
                 "· have h4 := Module.End.mem_eigenspace_iff.1 (Module.End.hasEigenvector_iff.1 h3).1",
                 "  rw [Matrix.toLin'_apply] at h4", f"  have h5 := congrFun h4 {j}",
                 "  norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h5")
    tail = ("ext i", comp) if v == [0, 0] else ("· ext i", f"  {comp}")
    proof = ("subst h1 h2",) + first + tail
    refute = ("rintro ⟨v1, v2, h3⟩", "exact (t _ _ rfl rfl).1 (h3 _ _ rfl rfl).1")
    return LeanBuilt(no(value), proof, uniqueness_proof=u, others=((_EIG_YES, yes(_placeholder(2))),),
                     refutes=((_EIG_YES, refute),))


# ---------------------------------------------------------------- 33.6: is A = P D P⁻¹

_DIAG_YES, _DIAG_NO = "yes,AP=[[$0,$1],[$2,$3]]", "no,R=[[$0,$1],[$2,$3]]"


def _matmul(x: list, y: list) -> list:
    return [[sum(x[i][k] * y[k][j] for k in range(2)) for j in range(2)] for i in range(2)]


@_lean_op("diagonalization_check", ("d", "d", "d"), LANE_TYPED, "ℚ",
          "whether A = P D P⁻¹ for an invertible P: it holds iff A P = P D (`Matrix.mul_nonsing_inv_cancel_right`, "
          "`Matrix.nonsing_inv_mul_cancel_right`), with the matrix the DSL writes: A P when it holds, the residual "
          "A P − P D when it does not (question words: verify the claimed diagonalization A=PDP⁻¹); refs: A, P, D",
          kind="verdict")
def _diagonalization_check(args, outcome, value):
    op = "diagonalization_check"
    a, p, d = (_matrix(x, (2, 2)) for x in args)
    detp = p[0][0] * p[1][1] - p[0][1] * p[1][0]
    if detp == 0:
        raise LeanOpError("op_arg_type", f"{op}: det P = 0, P has no inverse")
    if d[0][1] != 0 or d[1][0] != 0:
        raise LeanOpError("op_arg_type", f"{op}: D is not diagonal")
    ap, pd = _matmul(a, p), _matmul(p, d)
    resid = [[ap[i][j] - pd[i][j] for j in range(2)] for i in range(2)]
    holds = resid == [[0, 0], [0, 0]]
    _decided(op, outcome, _DIAG_YES if holds else _DIAG_NO, (_DIAG_YES, _DIAG_NO), f"A P − P D = {resid}")
    unit = (f"have h4 : IsUnit P.det := by", "  rw [h2]", "  norm_num [Matrix.det_fin_two_of]")
    # D is a numeral matrix written in place (STYLE §5.2, L68). Both verdicts take the same binders, so the yes and
    # no statements first differ at the statement's first token (`A` / `¬`), where the verdict weight sits (R-1); a
    # D binder in one branch only moved that weight onto the binder list.
    binders = (NO_BINDERS.data("A P", _MAT22Q).hyp(L.Term(f"A = {_mat(a)}", L.REL))
               .hyp(L.Term(f"P = {_mat(p)}", L.REL)))

    def yes(vals):
        return _statement("value", "eqs", binders, (f"A = P * {_mat(d)} * P⁻¹ ∧ A * P = ",) + _mat_holes(1), vals,
                          "ℚ ; ℚ ; ℚ ; ℚ")

    def no(vals):
        return _statement("value", "eqs", binders, (f"¬A = P * {_mat(d)} * P⁻¹ ∧ A * P - P * {_mat(d)} = ",)
                          + _mat_holes(1), vals,
                          "ℚ ; ℚ ; ℚ ; ℚ")

    entries = "fin_cases i <;> fin_cases j <;> norm_num [Matrix.mul_apply, Fin.sum_univ_two]"
    if outcome == _DIAG_YES:
        _disagree(op, [x for r in ap for x in r], value)
        proof = ("have h3 : IsUnit P.det := by", "  rw [h2]", "  norm_num [Matrix.det_fin_two_of]",
                 f"have h4 : A * P = P * {_mat(d)} := by", "  rw [h1, h2]", "  ext i j", f"  {entries}",
                 "refine ⟨?_, ?_⟩", "· rw [← h4, Matrix.mul_nonsing_inv_cancel_right _ _ h3]",
                 "· subst h1 h2", "  ext i j", f"  {entries}")
        refute = ("rintro ⟨v1, v2, v3, v4, h3⟩", "exact (h3 _ _ rfl rfl).1 (t _ _ rfl rfl).1")
        return LeanBuilt(yes(value), proof, uniqueness_proof=_entry_uniqueness(2, _MAT_ENTRIES),
                         others=((_DIAG_NO, no(_placeholder(4))),), refutes=((_DIAG_NO, refute),))
    _disagree(op, [x for r in resid for x in r], value)
    i, j = next((i, j) for i in range(2) for j in range(2) if resid[i][j] != 0)
    proof = unit + ("refine ⟨fun h5 => ?_, ?_⟩",
                    f"· have h6 : A * P = P * {_mat(d)} := by rw [h5, Matrix.nonsing_inv_mul_cancel_right _ _ h4]",
                    f"  have h7 := congrFun (congrFun h6 {i}) {j}", "  rw [h1, h2] at h7",
                    "  norm_num [Matrix.mul_apply, Fin.sum_univ_two] at h7",
                    "· subst h1 h2", "  ext i j", f"  {entries}")
    refute = ("rintro ⟨v1, v2, v3, v4, h5⟩", "exact (t _ _ rfl rfl).1 (h5 _ _ rfl rfl).1")
    return LeanBuilt(no(value), proof, uniqueness_proof=_entry_uniqueness(2, _MAT_ENTRIES),
                     others=((_DIAG_YES, yes(_placeholder(4))),), refutes=((_DIAG_YES, refute),))


# ---------------------------------------------------------------- 33.7: the orthogonal projection of v onto u

_PROJ_NORM = "rw [Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)]"
_INNER = "norm_num [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]"


@_lean_op("vector_projection", ("d", "d"), LANE_TYPED, "Fin 2 → ℝ",
          "the orthogonal projection of v onto the line of u, Mathlib's `(ℝ ∙ u).starProjection v` on "
          "`EuclideanSpace ℝ (Fin 2)` (`Submodule.starProjection_singleton`: (⟪u, v⟫ / ‖u‖²) • u), read as a vector "
          "of `Fin 2 → ℝ` (question words: compute the orthogonal projection of v onto u); refs: u, v")
def _vector_projection(args, value):
    op = "vector_projection"
    u, v = _vector(args[0], 2), _vector(args[1], 2)
    uu = u[0] * u[0] + u[1] * u[1]
    if uu == 0:
        raise LeanOpError("op_arg_type", f"{op}: u is the zero vector, which spans no line")
    c = (u[0] * v[0] + u[1] * v[1]) / uu
    _disagree(op, [c * u[0], c * u[1]], value)
    lhs = f"{_EQUIV} ((ℝ ∙ ({_evec(u)} : {_E2})).starProjection {_evec(v)})"
    st = _statement("value", "eq", NO_BINDERS, (f"{lhs} = ", _h(1)), L._one(value), "Fin 2 → ℝ")
    proof = (_PROJ_NORM, "ext i", f"fin_cases i <;> {_INNER}")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact h.symm.trans t")


# ---------------------------------------------------------------- 33.8: Gram-Schmidt of (u1, v2)

@_lean_op("gram_schmidt_pair", ("d", "d"), LANE_TYPED, "Matrix (Fin 2) (Fin 2) ℝ",
          "Mathlib's `InnerProductSpace.gramSchmidt` of the family (u1, v2) on `EuclideanSpace ℝ (Fin 2)`, its two "
          "vectors as the rows of a matrix: u1 itself (`gramSchmidt_bot`), then v2 minus its projection onto u1 "
          "(`gramSchmidt_def`, `Submodule.starProjection_singleton`) (question words: orthogonalize v2 against u1 (Gram-Schmidt)); refs: "
          "u1, v2")
def _gram_schmidt_pair(args, value):
    op = "gram_schmidt_pair"
    u1, v2 = _vector(args[0], 2), _vector(args[1], 2)
    uu = u1[0] * u1[0] + u1[1] * u1[1]
    if uu == 0:
        raise LeanOpError("op_arg_type", f"{op}: u1 is the zero vector")
    c = (u1[0] * v2[0] + u1[1] * v2[1]) / uu
    u2 = [v2[0] - c * u1[0], v2[1] - c * u1[1]]
    _disagree(op, u1 + u2, value)
    fam = f"![({_evec(u1)} : {_E2}), {_evec(v2)}]"
    gs = f"InnerProductSpace.gramSchmidt ℝ {fam}"
    lhs = f"Matrix.of (fun i : Fin 2 => {_EQUIV} ({gs} i))"
    st = _statement("value", "eq", NO_BINDERS, (f"{lhs} = ", _h(1)), L._one(value), "Matrix (Fin 2) (Fin 2) ℝ")
    # the first vector is kept (`gramSchmidt_bot`: ⊥ = 0 in Fin 2); the second unfolds once over Iio 1 = {0}
    proof = (f"have h1 : {gs} 0 = {_evec(u1)} := InnerProductSpace.gramSchmidt_bot ℝ _",
             f"have h2 := InnerProductSpace.gramSchmidt_def ℝ {fam} 1",
             "rw [show Finset.Iio (1 : Fin 2) = {0} by decide +kernel, Finset.sum_singleton, h1, "
             "Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)] at h2",
             "ext i j",
             f"fin_cases i <;> fin_cases j <;> norm_num [h1, h2, EuclideanSpace.inner_eq_star_dotProduct, dotProduct, "
             "Fin.sum_univ_two]")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact h.symm.trans t")


# ---------------------------------------------------------------- 33.9, 37.8: the normal equations, one column

_LSQ_SIMP = ("simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, "
             "Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, "
             "Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]")


@_lean_op("normal_equation_solution", ("d", "d"), LANE_TYPED, "ℚ",
          "the least-squares solution x̂ of A x = b for a one-column A, from the normal equations "
          "(Aᵀ A) x̂ = Aᵀ b as Mathlib matrices (`Matrix.transpose`, `Matrix.mulVec`); AᵀA ≠ 0 makes x̂ unique "
          "(question words: solve the least-squares normal equations for x̂, matrix form); refs: A, b")
def _normal_equation_solution(args, value):
    op = "normal_equation_solution"
    # A is the question's one column: a list of rows `[[6], [1]]`, or a flat vector `(6, 1)` (69.4 writes
    # `A=(6,1)`; x̂ is a scalar, so A has one column, W-OPT67)
    flat = _group(args[0])[3] and all(x[:2] == ("atom", "number") for x in _group(args[0])[3])
    a, bv = ([[x] for x in _vector(args[0])] if flat else _matrix(args[0])), _vector(args[1])
    rows = len(a)
    if len(a[0]) != 1 or len(bv) != rows:
        raise LeanOpError("op_arg_type", f"{op}: A must be one column of {len(bv)} rows, got {rows}x{len(a[0])}")
    ata = sum(r[0] * r[0] for r in a)
    if ata == 0:
        raise LeanOpError("op_arg_type", f"{op}: AᵀA = 0, the normal equations do not fix x̂")
    xhat = sum(a[i][0] * bv[i] for i in range(rows)) / ata
    _disagree(op, [xhat], value)
    col = "!![" + "; ".join(_lit(r[0]) for r in a) + "]"
    binders = NO_BINDERS.data("A", f"Matrix (Fin {rows}) (Fin 1) ℚ").hyp(L.Term(f"A = {col}", L.REL))
    st = _statement("value", "eq", binders, ("(A.transpose * A).mulVec ![", _h(1), f"] = A.transpose.mulVec {_vec(bv)}"),
                    L._one(value), "ℚ")
    proof = ("subst h1", "ext i", "fin_cases i", _LSQ_SIMP, "norm_num")
    u = ("  intro v1 h\n  have h2 := congrFun ((h _ rfl).trans (t _ rfl).symm) 0\n"
         f"  {_LSQ_SIMP} at h2\n  linarith")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 33.10: the quadratic form xᵀAx

@_lean_op("quadratic_form_value", ("d", "d"), LANE_TYPED, "ℤ",
          "the quadratic form xᵀ A x of a 2x2 integer matrix, `x ⬝ᵥ A.mulVec x`, decided by the kernel (question "
          "words: compute the quadratic form xᵀAx); refs: A, x")
def _quadratic_form_value(args, value):
    op = "quadratic_form_value"
    a, x = _matrix(args[0], (2, 2)), _vector(args[1], 2)
    if any(e.denominator != 1 for e in [y for r in a for y in r] + x):
        raise LeanOpError("op_arg_type", f"{op}: the op decides integer entries over ℤ")
    ax = _mulvec(a, x)
    _disagree(op, [x[0] * ax[0] + x[1] * ax[1]], value)
    binders = NO_BINDERS.data("x", "Fin 2 → ℤ").hyp(L.Term(f"x = {_vec(x)}", L.REL))
    st = _statement("value", "eq", binders, (f"x ⬝ᵥ ({_mat(a)} : Matrix (Fin 2) (Fin 2) ℤ).mulVec x = ", _h(1)),
                    L._one(value), "ℤ")
    return LeanBuilt(st, ("subst h1", "decide +kernel"),
                     uniqueness_proof="  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)")


# ---------------------------------------------------------------- 33.11: positive definite, with the leading minors

_PD_YES, _PD_NO = "yes,m=($0,$1)", "no,m=($0,$1)"


@_lean_op("positive_definite_minors", ("d",), LANE_TYPED, "ℚ",
          "whether a symmetric 2x2 rational matrix is `Matrix.PosDef`, with its leading principal minors "
          "(A 0 0, det A): positive definite from xᵀAx > 0 for every x ≠ 0 (a·xᵀAx = (a x₀ + b x₁)² + det·x₁² and "
          "d·xᵀAx = (b x₀ + d x₁)² + det·x₀², `nlinarith`), not from a vector x ≠ 0 with xᵀAx ≤ 0 "
          "(`Matrix.PosDef.dotProduct_mulVec_pos`) (question words: is A positive definite? (symmetric 2×2)); refs: A",
          kind="verdict")
def _positive_definite_minors(args, outcome, value):
    op = "positive_definite_minors"
    m = _matrix(args[0], (2, 2))
    (a, b), (b2, d) = m
    if b != b2:
        raise LeanOpError("op_arg_type", f"{op}: A is not symmetric")
    det = a * d - b * b
    pd = a > 0 and det > 0
    _decided(op, outcome, _PD_YES if pd else _PD_NO, (_PD_YES, _PD_NO), f"m1 = {_lit(a)}, m2 = {_lit(det)}")
    _disagree(op, [a, det], value)
    binders = NO_BINDERS.data("A", _MAT22Q).hyp(L.Term(f"A = {_mat(m)}", L.REL))

    def st(neg: str, vals):
        return _statement("value", "eqs", binders, (f"{neg}A.PosDef ∧ A 0 0 = ", _h(1), " ∧ A.det = ", _h(2)), vals,
                          "ℚ ; ℚ")

    minors = ("by norm_num", "by norm_num [Matrix.det_fin_two_of]")
    u = ("  intro v1 v2 h\n  exact ⟨(h _ rfl).2.1.symm.trans (t _ rfl).2.1, (h _ rfl).2.2.symm.trans "
         "(t _ rfl).2.2⟩")
    if pd:
        hints = ", ".join((f"sq_nonneg ({_lin([(a, 'x 0'), (b, 'x 1')])})", f"sq_nonneg ({_lin([(b, 'x 0'), (d, 'x 1')])})",
                           "sq_pos_of_ne_zero h3"))
        proof = ("subst h1",
                 "refine ⟨Matrix.posDef_iff_dotProduct_mulVec.2 ⟨Matrix.IsHermitian.ext fun (i j : Fin 2) => ?_, "
                 f"fun (x : Fin 2 → ℚ) h2 => ?_⟩, {minors[0]}, {minors[1]}⟩",
                 "· fin_cases i <;> fin_cases j <;> rfl",
                 "· have h3 : x 0 ≠ 0 ∨ x 1 ≠ 0 := by",
                 "    by_contra h3",
                 "    simp only [not_or, not_not] at h3",
                 "    exact h2 (by ext i; fin_cases i <;> simp [h3])",
                 "  simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]",
                 f"  rcases h3 with h3 | h3 <;> nlinarith [{hints}]")
        refute = ("rintro ⟨v1, v2, h2⟩", "exact (h2 _ rfl).1 (t _ rfl).1")
        return LeanBuilt(st("", value), proof, uniqueness_proof=u, others=((_PD_NO, st("¬ ", _placeholder(2))),),
                         refutes=((_PD_NO, refute),))
    w, j = ([Fraction(1), Fraction(0)], 0) if a <= 0 else ([-b, a], 1)
    proof = ("subst h1", f"refine ⟨fun h2 => ?_, {minors[0]}, {minors[1]}⟩",
             f"have h3 := h2.dotProduct_mulVec_pos (x := {_vec(w)}) (by intro h4; have h5 := congrFun h4 {j}; "
             "norm_num at h5)",
             "norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h3")
    refute = ("rintro ⟨v1, v2, h2⟩", "exact (t _ rfl).1 (h2 _ rfl).1")
    return LeanBuilt(st("¬ ", value), proof, uniqueness_proof=u, others=((_PD_YES, st("", _placeholder(2))),),
                     refutes=((_PD_YES, refute),))


# ---------------------------------------------------------------- 37.2-37.4: bits of dyadic distributions

def _log2_exact(op: str, q: Fraction) -> int:
    """e with q = 2^e, for a power of two q > 0."""
    if q <= 0:
        raise LeanOpError("op_arg_type", f"{op}: log₂ of {_lit(q)} is not defined")
    for part in (q.numerator, q.denominator):
        if part & (part - 1):
            raise LeanOpError("op_arg_type", f"{op}: {_lit(q)} is not a power of 2, so log₂ is not an integer")
    return q.numerator.bit_length() - q.denominator.bit_length()


def _power_text(e: int) -> str:
    """2ᵉ as the rewrite target: `2 ^ 3` for e ≥ 0, `(2 ^ 3)⁻¹` for e < 0."""
    return f"2 ^ {e}" if e >= 0 else f"(2 ^ {-e})⁻¹"


def _logb_powers(terms: list) -> tuple:
    """The proof lines that turn each `Real.logb 2 (arg)` of the expanded sum into its integer, for (arg text, e)
    pairs with arg = 2ᵉ: one lemma for log₂ 2ᵏ (and one for log₂ (2ᵏ)⁻¹ when some e < 0), each argument rewritten
    once as a power of 2, then those lemmas. A lemma is written only when some term uses it (an unused `have` or
    simp argument prints a warning, and a record prints none)."""
    neg = any(e < 0 for _, e in terms)
    pos = any(e >= 0 for _, e in terms)
    lines = ["have h2 : ∀ k : ℕ, Real.logb 2 (2 ^ k) = k := fun (k : ℕ) => by",
             "  rw [Real.logb_pow, Real.logb_self_eq_one one_lt_two, mul_one]"]
    if neg:
        lines += ["have h3 : ∀ k : ℕ, Real.logb 2 ((2 ^ k)⁻¹) = -k := fun (k : ℕ) => by", "  rw [Real.logb_inv, h2]"]
    lines.append(_SUM_ENTRIES)
    lines.append("rw [" + ", ".join(f"show ({arg} : ℝ) = {_power_text(e)} by norm_num" for arg, e in terms) + "]")
    lines.append("simp only [" + ", ".join(x for x, keep in (("h2", pos), ("h3", neg)) if keep) + "]")
    lines.append("norm_num")
    return tuple(lines)


_SUM_ENTRIES = ("simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.cons_val_zero, Matrix.cons_val_succ, "
                "add_zero]")


def _distribution(op: str, atom) -> list:
    p = _vector(atom)
    if any(x <= 0 for x in p) or sum(p) != 1:
        raise LeanOpError("op_arg_type", f"{op}: {atom.ref} {atom.text!r} is not a distribution of positive entries")
    return p


@_lean_op("cross_entropy_bits", ("d", "n"), LANE_TYPED, "ℝ",
          "the cross-entropy of a label in bits, −log₂ p(label) (`Real.logb 2`), for a label probability that is a "
          "power of 2: rewrite it as (2ᵉ)⁻¹, then `Real.logb_inv`, `Real.logb_pow`, `Real.logb_self_eq_one` "
          "(question words: compute the cross-entropy −log₂ of the label probability); refs: p, the label (an index "
          "from 0)")
def _cross_entropy_bits(args, value):
    op = "cross_entropy_bits"
    p = _vector(args[0])
    k = _int_number(op, args[1])
    if not 0 <= k < len(p):
        raise LeanOpError("op_arg_type", f"{op}: the label {k} is not an index of p (0..{len(p) - 1})")
    e = -_log2_exact(op, p[k])
    _disagree(op, [Fraction(e)], value)
    lhs = f"-Real.logb 2 (({_vec(p)} : Fin {len(p)} → ℝ) {k})"
    st = _statement("value", "eq", NO_BINDERS, (f"{lhs} = ", _h(1)), L._one(value), "ℝ")
    power = f"(2 ^ {e})⁻¹"
    inv = "Real.logb_inv, " if e > 0 else ""
    if e == 0:
        proof = (f"show -Real.logb 2 {_par(p[k])} = 0", "rw [Real.logb_one, neg_zero]")
    else:
        proof = (f"show -Real.logb 2 ({_lit(p[k])}) = {e}",
                 f"rw [show ({_lit(p[k])} : ℝ) = {power} by norm_num, {inv}Real.logb_pow, "
                 "Real.logb_self_eq_one one_lt_two]",
                 "norm_num")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact h.symm.trans t")


@_lean_op("entropy_bits", ("d",), LANE_TYPED, "ℝ",
          "the entropy in bits of a distribution of powers of 2, −Σ pᵢ log₂ pᵢ (`Real.logb 2`): each log₂ pᵢ is an "
          "integer (`Real.logb_inv`, `Real.logb_pow`), then `norm_num` adds the terms (question words: compute the "
          "entropy H(p) in bits); refs: p")
def _entropy_bits(args, value):
    op = "entropy_bits"
    p = _distribution(op, args[0])
    exps = {x: _log2_exact(op, x) for x in p}
    _disagree(op, [-sum(x * exps[x] for x in p)], value)
    n = len(p)
    binders = NO_BINDERS.data("p", f"Fin {n} → ℝ").hyp(L.Term(f"p = {_vec(p)}", L.REL))
    st = _statement("value", "eq", binders, ("-∑ i, p i * Real.logb 2 (p i) = ", _h(1)), L._one(value), "ℝ")
    # each distinct probability once, in first-use order: a rewrite of `1 / 2` also rewrites its later uses
    terms = [(_lit(x), exps[x]) for x in dict.fromkeys(p)]
    proof = ("subst h1",) + _logb_powers(terms)
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)")


@_lean_op("kl_divergence_bits", ("d", "d"), LANE_TYPED, "ℝ",
          "the KL divergence D(p‖q) = Σ pᵢ log₂(pᵢ / qᵢ) in bits (`Real.logb 2`) of two distributions of powers of 2: "
          "each ratio is a power of 2, so each log is an integer (`Real.logb_inv`, `Real.logb_pow`) (question words: "
          "compute the KL divergence D(p‖q) in bits); refs: p, q")
def _kl_divergence_bits(args, value):
    op = "kl_divergence_bits"
    p, q = _distribution(op, args[0]), _distribution(op, args[1])
    if len(p) != len(q):
        raise LeanOpError("op_arg_type", f"{op}: p has {len(p)} entries and q {len(q)}")
    ratios = {(x, y): _log2_exact(op, x / y) for x, y in zip(p, q)}
    _disagree(op, [sum(x * ratios[(x, y)] for x, y in zip(p, q))], value)
    n = len(p)
    binders = NO_BINDERS.data("p", f"Fin {n} → ℝ").hyp(L.Term(f"p = {_vec(p)}", L.REL))
    st = _statement("value", "eq", binders,
                    (f"∑ i, p i * Real.logb 2 (p i / ({_vec(q)} : Fin {n} → ℝ) i) = ", _h(1)), L._one(value), "ℝ")
    # each distinct ratio once: `rw` rewrites every use of the pattern at once
    terms = [(f"{_lit(x)} / ({_lit(y)})", ratios[(x, y)]) for x, y in dict.fromkeys(zip(p, q))]
    proof = ("subst h1",) + _logb_powers(terms)
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)")


# ---------------------------------------------------------------- 37.5: the covariance matrix (÷ n)

@_lean_op("covariance_matrix", ("d", "n"), LANE_TYPED, "Matrix (Fin 2) (Fin 2) ℚ",
          "the covariance matrix (÷ n) of n points of ℚ², (1/n) Σₖ (xₖ − μ)(xₖ − μ)ᵀ with μ the mean "
          "(`Matrix.vecMulVec`), entry by entry (question words: compute the 2×2 covariance matrix (÷n)); refs: the "
          "data rows, n")
def _covariance_matrix(args, value):
    op = "covariance_matrix"
    rows = _matrix(args[0])
    n = _int_number(op, args[1])
    if len(rows[0]) != 2 or len(rows) != n or n != 3:
        raise LeanOpError("op_arg_type", f"{op}: the op reads 3 rows of 2 features with n = 3, got "
                                         f"{len(rows)}x{len(rows[0])}, n = {n}")
    mu = [sum(r[j] for r in rows) / n for j in range(2)]
    cov = [[sum((r[i] - mu[i]) * (r[j] - mu[j]) for r in rows) / n for j in range(2)] for i in range(2)]
    _disagree(op, [x for r in cov for x in r], value)
    binders = (NO_BINDERS.data("data", f"Matrix (Fin {n}) (Fin 2) ℚ").data("μ", "Fin 2 → ℚ")
               .hyp(L.Term(f"data = {_mat(rows)}", L.REL)).hyp(L.Term(f"μ = (1 / {n} : ℚ) • ∑ k, data k", L.REL)))
    st = _statement("value", "eq", binders,
                    (f"(1 / {n} : ℚ) • ∑ k, Matrix.vecMulVec (data k - μ) (data k - μ) = ", _h(1)),
                    L._one(value), "Matrix (Fin 2) (Fin 2) ℚ")
    proof = ("subst h1 h2", "ext i j",
             "fin_cases i <;> fin_cases j <;> simp [Fin.sum_univ_three, Matrix.vecMulVec] <;> norm_num")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact (h _ _ rfl rfl).symm.trans (t _ _ rfl rfl)")


# ---------------------------------------------------------------- 37.7: the least-squares line

@_lean_op("least_squares_line", ("d", "d", "n"), LANE_TYPED, "ℚ ; ℚ",
          "the least-squares line y = m x + c of n points as the minimum of the squared error over every line: the "
          "error of any line is the fitted error plus Σ ((m' − m) xᵢ + (c' − c))², because the fitted residuals are "
          "orthogonal to 1 and to x (`nlinarith`); two distinct xs make the fit unique (question words: fit y=mx+c "
          "by least squares); refs: xs, ys, n")
def _least_squares_line(args, value):
    op = "least_squares_line"
    xs, ys = _vector(args[0]), _vector(args[1])
    n = _int_number(op, args[2])
    if len(xs) != n or len(ys) != n:
        raise LeanOpError("op_arg_type", f"{op}: n = {n}, but xs has {len(xs)} and ys {len(ys)} entries")
    sx, sy = sum(xs), sum(ys)
    sxx, sxy = sum(x * x for x in xs), sum(x * y for x, y in zip(xs, ys))
    den = n * sxx - sx * sx
    if den == 0:
        raise LeanOpError("op_arg_type", f"{op}: the xs are all equal, so no line is the unique fit")
    m, c = (n * sxy - sx * sy) / den, (sy * sxx - sx * sxy) / den
    _disagree(op, [m, c], value)
    binders = (NO_BINDERS.data("xs ys", f"Fin {n} → ℚ").hyp(L.Term(f"xs = {_vec(xs)}", L.REL))
               .hyp(L.Term(f"ys = {_vec(ys)}", L.REL)))
    st = _statement("value", "eqs", binders,
                    ("∀ m c : ℚ, ∑ i, (ys i - (", _h(1), " * xs i + ", _h(2), ")) ^ 2 ≤ "
                     "∑ i, (ys i - (m * xs i + c)) ^ 2"), L._one(value) if len(L._one(value)) == 2 else value,
                    "ℚ ; ℚ")

    def squares(mv: str, cv: str) -> str:
        return ", ".join(f"sq_nonneg (({mv} - {_par(m)}) * {_par(x)} + ({cv} - {_par(c)}))" for x in xs)

    proof = ("subst h1 h2", "intro m c", _SUM_ENTRIES, f"nlinarith [{squares('m', 'c')}]")
    i0 = 0
    i1 = next(i for i in range(1, n) if xs[i] != xs[0])
    sq = squares("v1", "v2")
    zero = lambda i: f"(((v1 - {_par(m)}) * {_par(xs[i])} + (v2 - {_par(c)})) ^ 2 = 0)"  # noqa: E731
    u = (f"  intro v1 v2 h\n  have h3 := h _ _ rfl rfl ({_lit(m)}) ({_lit(c)})\n  have h4 := t _ _ rfl rfl v1 v2\n"
         f"  {_SUM_ENTRIES} at h3 h4\n"
         f"  have h5 : {zero(i0)[1:-1]} := by\n    nlinarith [{sq}]\n"
         f"  have h6 : {zero(i1)[1:-1]} := by\n    nlinarith [{sq}]\n"
         "  have h7 := pow_eq_zero_iff two_ne_zero |>.1 h5\n  have h8 := pow_eq_zero_iff two_ne_zero |>.1 h6\n"
         "  constructor <;> linarith")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 37.9: ∂L/∂w for L = (wx − y)²

@_lean_op("squared_loss_derivative", ("n", "n", "n"), LANE_TYPED, "ℝ",
          "the derivative in w of the squared loss (w x − y)² at the given w, Mathlib's `deriv` of the function of w "
          "(chain rule: 2 (w x − y) x), evaluated by `norm_num` (question words: compute ∂L/∂w for L=(wx−y)² (chain "
          "rule)); refs: w, x, y")
def _squared_loss_derivative(args, value):
    op = "squared_loss_derivative"
    w, x, y = (_int_number(op, a) for a in args)
    _disagree(op, [Fraction(2 * (w * x - y) * x)], value)
    inner = f"w * {_par(x)} + {-y}" if y < 0 else f"w * {_par(x)} - {y}"
    lhs = f"deriv (fun w : ℝ => ({inner}) ^ 2) {number_term(args[0]).arg()}"
    st = _statement("value", "eq", NO_BINDERS, (f"{lhs} = ", _h(1)), L._one(value), "ℝ")
    return LeanBuilt(st, ("norm_num",), uniqueness_proof="  intro v1 h\n  exact h.symm.trans t")
