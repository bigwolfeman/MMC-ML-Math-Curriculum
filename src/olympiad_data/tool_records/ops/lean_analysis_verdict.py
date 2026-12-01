"""Lean verdict ops of bands 32 and 71 (Spec 03 T-607): the lanes whose guess names one of several outcomes.

A verdict op (`kind="verdict"`, `ops.lean.LEAN_OP_KINDS`) builds the statement of the outcome the guess names (a label
such as `singular`, a pattern such as `rank=2,nullity=$0`, or `(value)`) and the statement of every other outcome the
lane declares at the same instance, each with the lines that refute it given `t` (`lean.exclusivity` writes the
`r…`/`rv…` theorems from them; a `P` / `¬ P` pair needs none). `ops.lean.compile_lean_lane` routes a verdict op to
`_compile_verdict`, which refuses an op whose `others` are not the lane's other outcomes.

Each op writes the statement, proof and refutations of the band's template lane, from question references instead of
bind slots; the computed `{= e}` slots of the template proofs are computed here, exact. Byte comparison with the
template lanes: `ignored/spec03/w-la/devcmp.py` (`WLA_VERDICT=1`).
"""
from __future__ import annotations

import re
from fractions import Fraction

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import lean as L
from olympiad_data.tool_records.ops import transcribe as T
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
from olympiad_data.tool_records.ops import lean_analysis as LA  # helpers read at call time: lean.py loads both modules


# ---------------------------------------------------------------- verdict ops (kind="verdict"; needs the lean.py routing
# of ignored/spec03/w-la/needs/lean-verdict-op-lanes.patch)
#
# A verdict op builds the statement of the outcome the guess names (`outcome`: a label, a pattern with `$k`, or
# `(value)`) and the statements of every other outcome of its lane at the same instance, each with the lines that
# refute it given `t` (`lean.exclusivity` writes `r…`/`rv…` from them). A `P` / `¬ P` pair needs no refutation.


def _verdict_op(name: str, params: tuple, hole_type: str, why: str):
    return _lean_op(name, params, LANE_TYPED, hole_type, why, kind="verdict")


def _placeholder(n: int) -> list:
    """Hole values of an outcome's statement that only stands as an alternative (`exclusivity` and `answer_marks`
    replace its holes by `v1`, `v2`, …)."""
    return [L.Lit("0")] * n


def _fracs(entries: list) -> list:
    return [Fraction(e.replace(" ", "")) for e in entries]


def _vec2(atom) -> list:
    e = LA._entries(atom)
    if len(e) != 2:
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r} must have 2 components (`Fin 2 → ℚ`)")
    return e


@_verdict_op("span_membership", ("d", "d", "d"), "",
             "whether a target vector of ℚ² is `s·c₁ + u·c₂`: `yes` names s and u (Cramer's rule, or the one "
             "nonzero component when c₁ ∥ c₂), `no` takes the two component equations apart (question words: is "
             "target = s·c1 + u·c2 for some rational s and u); refs: c₁, c₂, target")
def _span_membership(args, outcome, value):
    c1, c2, tg = (_vec2(a) for a in args)
    prop = L.Term(f"∃ s u : ℚ, s • ({LA._vec(c1)} : Fin 2 → ℚ) + u • {LA._vec(c2)} = {LA._vec(tg)}", L.BINDER)
    yes, no = L.verdict(prop, True), L.verdict(prop, False)
    if outcome == "yes":
        (a, b), (c, d), (e, f) = (_fracs(v) for v in (c1, c2, tg))
        det = a * d - b * c
        if det != 0:
            s, u = (e * d - f * c) / det, (a * f - b * e) / det
        elif a != 0 or b != 0:
            s, u = (e / a if a != 0 else f / b), Fraction(0)
        else:
            raise LeanOpError("op_arg_type", "c₁ is the zero vector: no s names the target")
        return LeanBuilt(yes, (f"exact ⟨{LA._lit(s)}, {LA._lit(u)}, by norm_num⟩",), others=(("no", no),))
    if outcome == "no":
        proof = ("rintro ⟨s, u, h1⟩", "have h2 := congrFun h1 0", "have h3 := congrFun h1 1", "dsimp at h2 h3",
                 "linarith")
        return LeanBuilt(no, proof, others=(("yes", yes),))
    raise LeanOpError("verdict_outcome", f"span_membership decides yes or no, not {outcome!r}")


_MAT22Q = "Matrix (Fin 2) (Fin 2) ℚ"


@_verdict_op("inverse_or_singular", ("d",), _MAT22Q,
             "the inverse of a 2x2 rational matrix, `A * B = 1`, or `singular`: `¬ IsUnit A` from det A = 0 (question "
             "words: give A⁻¹, or singular if A has no inverse); refs: A")
def _inverse_or_singular(args, outcome, value):
    rows = LA._rows(args[0])
    LA._square(rows, 2)
    m = f"({LA._mat(rows)} : {_MAT22Q})"
    prod = lambda vals: _statement("value", "eq", NO_BINDERS, (f"{m} * ", _h(1), " = 1"), vals, _MAT22Q)  # noqa: E731
    sing = L.verdict(L.Term(f"IsUnit {m}", L.APP), False)
    u = "  intro v1 h\n  exact (Matrix.inv_eq_right_inv h).symm.trans (Matrix.inv_eq_right_inv t)"
    if outcome == LS.VALUE_OUTCOME:
        refute = ("exact fun h2 => h2 ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two_of]))",)
        return LeanBuilt(prod(value), ("norm_num [Matrix.mul_fin_two, ← Matrix.one_fin_two]",), uniqueness_proof=u,
                         others=(("singular", sing),), refutes=(("singular", refute),))
    if outcome == "singular":
        refute = ("rintro ⟨v1, h2⟩", "have h3 := congrArg Matrix.det h2", "rw [Matrix.det_mul, Matrix.det_fin_two_of] at h3",
                  "norm_num at h3")
        return LeanBuilt(sing, ("norm_num [Matrix.isUnit_iff_isUnit_det, Matrix.det_fin_two_of]",),
                         others=((LS.VALUE_OUTCOME, prod(_placeholder(1))),), refutes=((LS.VALUE_OUTCOME, refute),))
    raise LeanOpError("verdict_outcome", f"inverse_or_singular gives the inverse or singular, not {outcome!r}")


def _pattern_int(outcome: str, prefix: str, field: str) -> int:
    """The integer a pattern label fixes (`rank=2,nullity=$0` → 2 for `rank`)."""
    m = re.search(rf"(?:^|,){field}=(\d+)(?:,|$)", outcome)
    if not outcome.startswith(prefix) or m is None:
        raise LeanOpError("verdict_outcome", f"the outcome {outcome!r} does not fix `{field}`")
    return int(m.group(1))


def _rank_one_proof(e, n_rows: int, n_cols: int) -> str:
    """The rank-1 factorisation and nonzero minor of the template lanes (32.9, 32.12): A = u vᵀ with u, v from the
    first nonzero row, and the 1x1 submatrix at its first nonzero entry."""
    if n_cols == 3:
        a, b, c, d, ee, f = e
        first = a != 0 or b != 0 or c != 0
        ratio = ((d / a if a != 0 else (ee / b if b != 0 else f / c)) if first else Fraction(1))
        u = [Fraction(1) if first else Fraction(0), ratio]
        v = [a, b, c] if first else [d, ee, f]
        col = (0 if a != 0 else (1 if b != 0 else 2)) if first else (0 if d != 0 else (1 if ee != 0 else 2))
        row = 0 if first else 1
        det_lemma = "Matrix.det_unique, Matrix.cons_val_two"
    else:
        a, b, c, d = e
        first = a != 0 or b != 0
        ratio = ((c / a if a != 0 else d / b) if first else Fraction(1))
        u = [Fraction(1) if first else Fraction(0), ratio]
        v = [a, b] if first else [c, d]
        col = (0 if a != 0 else 1) if first else (0 if c != 0 else 1)
        row = 0 if first else 1
        det_lemma = "Matrix.det_unique"
    vec = lambda xs: "![" + ", ".join(LA._lit(x) for x in xs) + "]"  # noqa: E731
    return (f"le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le {vec(u)} {vec(v)})) "
            f"((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [{det_lemma}]))).symm.trans_le "
            f"(Matrix.rank_submatrix_le _ ![{row}] ![{col}]))")


_KER = "Module.finrank ℚ (LinearMap.ker A.mulVecLin)"


@_verdict_op("rank_nullity", ("d",), "ℕ",
             "the rank of a 2x3 rational matrix and its nullity: rank 2 from an invertible 2x2 minor, rank 1 from a "
             "factorisation u vᵀ and a nonzero entry, rank 0 from A = 0; nullity by rank-nullity (question words: "
             "compute the rank and nullity of A); refs: A")
def _rank_nullity(args, outcome, value):
    rows = LA._rows(args[0])
    if (len(rows), len(rows[0])) != (2, 3):
        raise LeanOpError("op_arg_type", f"a {len(rows)}x{len(rows[0])} matrix: the op reads a 2x3 one")
    e = _fracs([x for r in rows for x in r])
    b = NO_BINDERS.data("A", "Matrix (Fin 2) (Fin 3) ℚ").hyp(L.Term(f"A = {LA._mat(rows)}", L.REL))

    def st(k, vals):
        return _statement("value", "eqs", b, (f"A.rank = {k} ∧ {_KER} = ", _h(1)), vals, "ℕ")

    k = _pattern_int(outcome, "rank=", "rank")
    tail = ("· rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]", "  simp")
    if k == 2:
        a, bb, c, d, ee, f = e
        cols = (0 if a * ee - bb * d != 0 or a * f - c * d != 0 else 1, 1 if a * ee - bb * d != 0 else 2)
        rank = ("· exact le_antisymm (Matrix.rank_le_height _) (Eq.trans_le (Eq.symm (Matrix.rank_of_isUnit _ "
                "((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two, Matrix.cons_val_two])))) "
                f"(Matrix.rank_submatrix_le _ id ![{cols[0]}, {cols[1]}]))",)
    elif k == 1:
        rank = (f"· refine {_rank_one_proof(e, 2, 3)}", "  ext i j",
                "  fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]")
    elif k == 0:
        rank = ("· refine (congrArg Matrix.rank ?_).trans Matrix.rank_zero", "  ext i j",
                "  fin_cases i <;> fin_cases j <;> norm_num")
    else:
        raise LeanOpError("verdict_outcome", f"a 2x3 matrix has rank 0, 1 or 2, not {k}")
    proof = ("subst h1", "refine (fun h2 => ⟨h2, ?_⟩) ?_") + rank + tail
    refute = ("rintro ⟨v1, h2⟩", "exact absurd ((h2 _ rfl).1.symm.trans (t _ rfl).1) (by norm_num)")
    others = tuple((f"rank={j},nullity=$0", st(j, _placeholder(1))) for j in (2, 1, 0) if j != k)
    return LeanBuilt(st(k, value), proof, uniqueness_proof="  intro v1 h\n  exact (h _ rfl).2.symm.trans (t _ rfl).2",
                     others=others, refutes=tuple((lab, refute) for lab, _ in others))


@_verdict_op("det_rank", ("d",), "ℚ",
             "the determinant of a 2x2 rational matrix and its rank: rank 2 from det A ≠ 0, rank 1 from a "
             "factorisation u vᵀ and a nonzero entry (question words: assemble det and rank of A); refs: A")
def _det_rank(args, outcome, value):
    rows = LA._rows(args[0])
    LA._square(rows, 2)
    e = _fracs([x for r in rows for x in r])
    b = NO_BINDERS.data("A", _MAT22Q).hyp(L.Term(f"A = {LA._mat(rows)}", L.REL))

    def st(k, vals):
        return _statement("value", "eqs", b, ("A.det = ", _h(1), f" ∧ A.rank = {k}"), vals, "ℚ")

    k = _pattern_int(outcome, "det=", "rank")
    if k == 2:
        proof = ("subst h1", "exact ⟨by norm_num [Matrix.det_fin_two], Matrix.rank_of_isUnit _ "
                 "((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two]))⟩")
    elif k == 1:
        proof = ("subst h1", f"refine ⟨by norm_num [Matrix.det_fin_two], {_rank_one_proof(e, 2, 2)}⟩", "ext i j",
                 "fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]")
    else:
        raise LeanOpError("verdict_outcome", f"the lane decides rank 2 or rank 1, not {k}")
    other = 1 if k == 2 else 2
    refute = ("rintro ⟨v1, h2⟩", "exact absurd ((h2 _ rfl).2.symm.trans (t _ rfl).2) (by norm_num)")
    lab = f"det=$0,rank={other}"
    return LeanBuilt(st(k, value), proof, uniqueness_proof="  intro v1 h\n  exact (h _ rfl).1.symm.trans (t _ rfl).1",
                     others=((lab, st(other, _placeholder(1))),), refutes=((lab, refute),))


def _register_linear_system(signs: str) -> None:
    """`linear_system_<signs>`: `a x ± b y = c` twice; `signs` is the operator before each y term (`p` +, `m` −), which
    the question writes in prose (no `$` span), so the op line's predicate picks it as the template's `bind:` did."""

    @_verdict_op(f"linear_system_{signs}", ("n",) * 6, "ℚ × ℚ",
                 "a 2x2 rational linear system: the one solution as `{(x, y) | …} = {(p, q)}`, `rejected:nonunique_system` "
                 "when the second equation is a multiple of the first, `rejected:inconsistent_system` when no point "
                 f"solves both (question words: solve the 2×2 linear system for (x,y)); y operators {signs}; refs: a₁, "
                 "b₁, c₁, a₂, b₂, c₂")
    def build(args, outcome, value):
        for i in (1, 4):
            if args[i].negative:
                raise LeanOpError("op_arg_type", f"{args[i].ref}: the y coefficient's sign is its operator")
        rows = [(number_term(args[0]), "+" if signs[0] == "p" else "-", number_term(args[1]), number_term(args[2])),
                (number_term(args[3]), "+" if signs[1] == "p" else "-", number_term(args[4]), number_term(args[5]))]

        def eq(row, x, y):
            a, op, b, c = row
            return L.binop(L.binop(L.binop(a, "*", x), op, L.binop(b, "*", y)), "=", c).text

        X, Y = L.ident("x"), L.ident("y")
        e1, e2 = eq(rows[0], X, Y), eq(rows[1], X, Y)
        system = f"{{(x, y) : ℚ × ℚ | {e1} ∧ {e2}}}"

        def val(vals):
            return _statement("value", "singleton", NO_BINDERS, (f"{system} = {{", L._Hole(1, True), "}"), vals, "ℚ × ℚ")

        nonu = L.verdict(L.Term(f"{system} = {{(x, y) : ℚ × ℚ | {e1}}}", L.REL), True)
        inco = L.verdict(L.Term(f"{system} = ∅", L.REL), True)
        fa, fc = Fraction(rows[0][0].text), Fraction(rows[0][3].text)
        fb = Fraction(rows[0][2].text) * (1 if signs[0] == "p" else -1)
        if fa == 0 and fb == 0:
            raise LeanOpError("op_arg_type", "the first equation has no x or y term")
        # two points of the first line, (p₁, p₂) and (p₁, p₂) + (b, -a): the refutations' witnesses
        p = (fa * fc / (fa ** 2 + fb ** 2), fb * fc / (fa ** 2 + fb ** 2))
        q = (p[0] + fb, p[1] - fa)
        P, Q = [LA._rat_term(v) for v in p], [LA._rat_term(v) for v in q]
        first = lambda x, y: eq(rows[0], x, y).replace(f"{rows[0][0].text} * ", f"({rows[0][0].text} : ℚ) * ", 1)  # noqa: E731
        h3 = f"have h3 : {first(*P)} := by norm_num"
        r_nonu = ("intro h2", h3, f"have h4 : {first(*Q)} := by norm_num", "have h5 := Set.ext_iff.1 (h2.symm.trans t)",
                  f"have h6 := (h5 ({P[0].text}, {P[1].text})).1 h3", f"have h7 := (h5 ({Q[0].text}, {Q[1].text})).1 h4",
                  "have h8 := And.intro h6 h7", "norm_num at h8")
        r_inco = ("intro h2", h3, "try exact Set.singleton_ne_empty _ (t.symm.trans h2)",
                  f"try exact (Set.ext_iff.1 (t.symm.trans h2) ({P[0].text}, {P[1].text})).1 h3")
        sx, sy = LA._plus(X, fb), LA._plus(Y, -fa)
        r_val = ("rintro ⟨⟨x, y⟩, h2⟩", f"have h3 : {e1} ∧ {e2} := (Set.ext_iff.1 h2 (x, y)).2 rfl",
                 f"have h4 : {eq(rows[0], sx, sy)} ∧ {eq(rows[1], sx, sy)} := ⟨by linarith, by linarith⟩",
                 f"have h5 := (Set.ext_iff.1 h2 ({sx.text}, {sy.text})).1 h4", "norm_num at h5")
        u = "  intro v1 h\n  exact Set.singleton_eq_singleton_iff.1 (h.symm.trans t)"
        if outcome == LS.VALUE_OUTCOME:
            proof = ("ext ⟨x, y⟩", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]",
                     "constructor <;> intro h1 <;> constructor <;> linarith [h1.1, h1.2]")
            return LeanBuilt(val(value), proof, uniqueness_proof=u,
                             others=(("rejected:inconsistent_system", inco), ("rejected:nonunique_system", nonu)),
                             refutes=(("rejected:inconsistent_system", r_inco), ("rejected:nonunique_system", r_nonu)))
        if outcome == "rejected:nonunique_system":
            return LeanBuilt(nonu, ("ext ⟨x, y⟩", "exact and_iff_left_of_imp fun h1 => by linarith"),
                             others=(("rejected:inconsistent_system", inco), (LS.VALUE_OUTCOME, val(_placeholder(1)))),
                             refutes=(("rejected:inconsistent_system", r_inco), (LS.VALUE_OUTCOME, r_val)))
        if outcome == "rejected:inconsistent_system":
            return LeanBuilt(inco, ("ext ⟨x, y⟩", "exact iff_false_intro fun ⟨h1, h2⟩ => by linarith"),
                             others=(("rejected:nonunique_system", nonu), (LS.VALUE_OUTCOME, val(_placeholder(1)))),
                             refutes=(("rejected:nonunique_system", r_nonu), (LS.VALUE_OUTCOME, r_val)))
        raise LeanOpError("verdict_outcome", f"linear_system decides a point or a rejection, not {outcome!r}")


for _signs in ("pp", "pm", "mp", "mm"):
    _register_linear_system(_signs)


def _register_monotone_rational(op_sign: str) -> None:
    name = "rational_sequence_bounds" + ("_minus" if op_sign == "-" else "")

    @_verdict_op(name, ("n",) * 4, "ℝ",
                 "a rational sequence `(pn ± q)/(rn + s)` on n ≥ 1: strictly increasing or decreasing, its infimum and "
                 "supremum, one attained at n = 1 and the other the limit p/r, approached but not attained (question "
                 f"words: increasing or decreasing, inf a_n and sup a_n, a_n=(pn{op_sign}q)/(rn+s)); refs: p, q, r, s")
    def build(args, outcome, value):
        if args[1].negative or args[2].negative or args[3].negative:
            raise LeanOpError("op_arg_type", "q, r and s are magnitudes here (the question writes `(pn±q)/(rn+s)`)")
        p, q, r, s = LA._s(args[0]), LA._q(args[1]), LA._q(args[2]), LA._q(args[3])
        qs = Fraction(q) * (1 if op_sign == "+" else -1)
        k = LA._lit(abs(Fraction(r) * qs - Fraction(p) * Fraction(s)))
        b = NO_BINDERS.data("a", "ℕ → ℝ").hyp(
            L.Term(f"a = fun n : ℕ => ({p} * (n : ℝ) {op_sign} {q}) / ({r} * n + {s})", L.REL))

        def st(mono, vals):
            parts = (f"{mono} a (Set.Ici 1) ∧ IsGLB (a '' Set.Ici 1) ", L._Hole(1, True),
                     " ∧ IsLUB (a '' Set.Ici 1) ", L._Hole(2, True))
            return _statement("value", "eqs", b, parts, vals, "ℝ ; ℝ")

        inc, dec = "increasing, inf=$0, sup=$1", "decreasing, inf=$0, sup=$1"
        hi = value[1].text  # a value outcome's marks are its statement holes: inline in the proof
        refute = ("rintro ⟨v1, v2, h⟩",
                  "have h2 := (t _ rfl).1 Set.self_mem_Ici (show (2 : ℕ) ∈ Set.Ici 1 by norm_num) (by norm_num)",
                  "have h3 := (h _ rfl).1 Set.self_mem_Ici (show (2 : ℕ) ∈ Set.Ici 1 by norm_num) (by norm_num)",
                  "exact absurd h2 (not_lt.2 h3.le)")
        if outcome == inc:
            proof = ("subst h1", "refine ⟨fun (m : ℕ) _ (n : ℕ) _ h2 => ?_, IsLeast.isGLB ⟨⟨1, Set.self_mem_Ici, by norm_num⟩, "
                     "?_⟩, ⟨?_, fun (b : ℝ) h3 => ?_⟩⟩", "· have h4 : (m : ℝ) < n := by exact_mod_cast h2",
                     "  rw [div_lt_div_iff₀ (by positivity) (by positivity)]", "  nlinarith", "· rintro x ⟨n, h5, rfl⟩",
                     "  have h6 : (1 : ℝ) ≤ n := by exact_mod_cast h5", "  rw [le_div_iff₀ (by positivity)]", "  nlinarith",
                     "· rintro x ⟨n, h7, rfl⟩", "  rw [div_le_iff₀ (by positivity)]", "  linarith", "· by_contra h8",
                     f"  obtain ⟨n, h9⟩ := exists_nat_gt ({k} / ({hi} - b))", "  have h10 := h3 ⟨n + 1, by simp, rfl⟩",
                     "  push_cast at h10", "  rw [div_le_iff₀ (by positivity)] at h10", "  rw [div_lt_iff₀ (by linarith)] at h9",
                     "  nlinarith")
            other, mono = dec, ("StrictMonoOn", "StrictAntiOn")
        elif outcome == dec:
            proof = ("subst h1", "refine ⟨fun (m : ℕ) _ (n : ℕ) _ h2 => ?_, ⟨?_, fun (b : ℝ) h3 => ?_⟩, IsGreatest.isLUB "
                     "⟨⟨1, Set.self_mem_Ici, by norm_num⟩, ?_⟩⟩", "· have h4 : (m : ℝ) < n := by exact_mod_cast h2",
                     "  rw [div_lt_div_iff₀ (by positivity) (by positivity)]", "  nlinarith", "· rintro x ⟨n, h5, rfl⟩",
                     "  rw [le_div_iff₀ (by positivity)]", "  linarith", "· by_contra h6",
                     f"  obtain ⟨n, h7⟩ := exists_nat_gt ({k} / ({LA._plus(L.Term('b', L.ATOM), -LA._lit_fraction(value[0])).text}))",
                     "  have h8 := h3 ⟨n + 1, by simp, rfl⟩",
                     "  push_cast at h8", "  rw [le_div_iff₀ (by positivity)] at h8", "  rw [div_lt_iff₀ (by linarith)] at h7",
                     "  nlinarith", "· rintro x ⟨n, h9, rfl⟩", "  have h10 : (1 : ℝ) ≤ n := by exact_mod_cast h9",
                     "  rw [div_le_iff₀ (by positivity)]", "  nlinarith")
            other, mono = inc, ("StrictAntiOn", "StrictMonoOn")
        else:
            raise LeanOpError("verdict_outcome", f"{name} decides increasing or decreasing, not {outcome!r}")
        u = ("  intro v1 v2 h\n  exact ⟨(h _ rfl).2.1.unique (t _ rfl).2.1, (h _ rfl).2.2.unique (t _ rfl).2.2⟩")
        return LeanBuilt(st(mono[0], value), proof, uniqueness_proof=u, others=((other, st(mono[1], _placeholder(2))),),
                         refutes=((other, refute),))


_register_monotone_rational("+")
_register_monotone_rational("-")


_PARITY_SPLIT = ("have {h} : ∀ e o : ℝ, ∃ a : ℕ → ℝ, Filter.Tendsto (fun k : ℕ => a (2 * k)) Filter.atTop (nhds e) ∧ "
                 "Filter.Tendsto (fun k : ℕ => a (2 * k + 1)) Filter.atTop (nhds o) := fun e o => ⟨fun n : ℕ => if n % 2 = "
                 "0 then e else o, by simp, by simp [Nat.add_mod]⟩")


@_verdict_op("even_odd_limits", ("n", "n", "n", "n"), "ℝ",
             "a sequence whose even and odd terms tend to e and o: it converges to L = e when e = o, and diverges with "
             "gap e − o otherwise (two subsequences with two limits) (question words: a_(2k)→e and a_(2k+1)→o, decide "
             "whether a_n converges); refs: e's numerator and denominator, o's numerator and denominator")
def _even_odd_limits(args, outcome, value):
    e = L.binop(number_term(args[0]), "/", number_term(args[1]))
    o = L.binop(number_term(args[2]), "/", number_term(args[3]))
    b = (NO_BINDERS.data("a", "ℕ → ℝ")
         .hyp(L.Term(f"Filter.Tendsto (fun k : ℕ => a (2 * k)) Filter.atTop (nhds {e.arg()})", L.APP))
         .hyp(L.Term(f"Filter.Tendsto (fun k : ℕ => a (2 * k + 1)) Filter.atTop (nhds {o.arg()})", L.APP)))
    conv_l, div_l = "converges, L=$0", "diverges, gap=$0"
    # lim a_(2k) - lim a_(2k+1), the question's words; a negative o is added (lean-recipes F-6)
    o_mag = L.binop(L.Term(LA._q(args[2]), L.ATOM), "/", number_term(args[3]))
    gap = L.binop(L.ascribe(e, "ℝ"), "+" if args[2].negative else "-", o_mag if args[2].negative else o)

    def conv(vals):
        return _statement("value", "eqs", b, ("Filter.Tendsto a Filter.atTop (nhds ", L._Hole(1, True), ")"), vals, "ℝ")

    def div(vals):
        return _statement("value", "eqs", b, (f"{gap.text} = ", _h(1),
                                              " ∧ ¬ ∃ x : ℝ, Filter.Tendsto a Filter.atTop (nhds x)"), vals, "ℝ")

    ea, oa = L.ascribe(e, "ℝ").text, L.ascribe(o, "ℝ").text
    if outcome == conv_l:
        lv = value[0].text
        proof = (f"rw [show {ea} = {lv} by norm_num] at h1", f"rw [show {oa} = {lv} by norm_num] at h2",
                 "rw [Metric.tendsto_atTop] at h1 h2 ⊢", "intro ε h3", "obtain ⟨m, h4⟩ := h1 ε h3", "obtain ⟨k, h5⟩ := h2 ε h3",
                 "refine ⟨2 * (m + k) + 1, fun (n : ℕ) h6 => ?_⟩", "obtain ⟨j, rfl | rfl⟩ := Nat.even_or_odd' n",
                 "· exact h4 j (by omega)", "· exact h5 j (by omega)")
        refute = ("rintro ⟨v1, h⟩",
                  f"exact (h (fun _ : ℕ => {ea}) tendsto_const_nhds (by rw [show {oa} = {e.text} by norm_num]; exact "
                  "tendsto_const_nhds)).2 ⟨_, tendsto_const_nhds⟩")
        u = (f"  intro v1 h\n  {_PARITY_SPLIT.format(h='h1')}\n"
             "  exact (h1 _ _).elim fun a h2 => tendsto_nhds_unique (h a h2.1 h2.2) (t a h2.1 h2.2)")
        return LeanBuilt(conv(value), proof, uniqueness_proof=u, others=((div_l, div(_placeholder(1))),),
                         refutes=((div_l, refute),))
    if outcome == div_l:
        proof = ("refine ⟨by norm_num, fun ⟨x, h3⟩ => ?_⟩",
                 "have h4 := tendsto_nhds_unique (h3.comp (Filter.tendsto_atTop_mono (fun (k : ℕ) => show k ≤ 2 * k by "
                 "omega) Filter.tendsto_id)) h1",
                 "have h5 := tendsto_nhds_unique (h3.comp (Filter.tendsto_atTop_mono (fun (k : ℕ) => show k ≤ 2 * k + 1 by "
                 "omega) Filter.tendsto_id)) h2", "norm_num [h4] at h5")
        refute = ("rintro ⟨v1, h⟩", _PARITY_SPLIT.format(h="h3"), f"obtain ⟨a, h4, h5⟩ := h3 {e.arg()} {o.arg()}",
                  "exact (t a h4 h5).2 ⟨v1, h a h4 h5⟩")
        u = (f"  intro v1 h\n  {_PARITY_SPLIT.format(h='h1')}\n"
             "  exact (h1 _ _).elim fun a h2 => (h a h2.1 h2.2).1.symm.trans (t a h2.1 h2.2).1")
        return LeanBuilt(div(value), proof, uniqueness_proof=u, others=((conv_l, conv(_placeholder(1))),),
                         refutes=((conv_l, refute),))
    raise LeanOpError("verdict_outcome", f"even_odd_limits decides converges or diverges, not {outcome!r}")


def _register_geometric(form: str) -> None:
    name = "geometric_series" + ("" if form == "frac" else "_int")
    params = ("n", "n") if form == "frac" else ("n",)

    @_verdict_op(name, params, "ℝ",
                 "a geometric series Σ rⁿ: `HasSum` with sum 1/(1 − r) when |r| < 1, `¬ Summable` with |r| − 1 ≥ 0 "
                 "otherwise (question words: decide whether the series Σ_(n≥0) r^n converges, its sum S, |r|-1); refs: "
                 + ("r's numerator and denominator" if form == "frac" else "r"))
    def build(args, outcome, value):
        r = L.ascribe(L.binop(number_term(args[0]), "/", number_term(args[1])) if form == "frac" else number_term(args[0]), "ℝ")
        series = f"fun n : ℕ => {r.text} ^ n"
        conv_l, div_l = "converges, S=$0", "diverges, |r|-1=$0"

        def conv(vals):
            return _statement("value", "HasSum", NO_BINDERS, (f"HasSum ({series}) ", L._Hole(1, True)), vals, "ℝ")

        def div(vals):
            return _statement("value", "eqs", NO_BINDERS, (f"¬ Summable ({series}) ∧ |{r.text}| - 1 = ", _h(1)), vals, "ℝ")

        if outcome == conv_l:
            lemma = "norm_num [abs_div]" if form == "frac" else "norm_num"
            proof = (f"convert hasSum_geometric_of_abs_lt_one (show |{r.text}| < 1 by {lemma}) using 1", "norm_num")
            return LeanBuilt(conv(value), proof, uniqueness_proof="  intro v1 h\n  exact h.unique t",
                             others=((div_l, div(_placeholder(1))),),
                             refutes=((div_l, ("exact fun ⟨v1, h⟩ => h.1 t.summable",)),))
        if outcome == div_l:
            proof = ("refine ⟨?_, by norm_num [abs_div]⟩", "rw [summable_geometric_iff_norm_lt_one, Real.norm_eq_abs]",
                     "norm_num [abs_div]")
            return LeanBuilt(div(value), proof, uniqueness_proof="  intro v1 h\n  exact h.2.symm.trans t.2",
                             others=((conv_l, conv(_placeholder(1))),),
                             refutes=((conv_l, ("exact fun ⟨v1, h⟩ => t.1 h.summable",)),))
        raise LeanOpError("verdict_outcome", f"{name} decides converges or diverges, not {outcome!r}")


_register_geometric("frac")
_register_geometric("int")


def _register_pseries(form: str) -> None:
    name = "p_series" + ("" if form == "frac" else "_int")
    params = ("n", "n") if form == "frac" else ("n",)

    @_verdict_op(name, params, "ℝ",
                 "a p-series Σ 1/n^p: summable exactly when p > 1 (`Real.summable_one_div_nat_rpow`), with p − 1 (question "
                 "words: decide whether the series Σ_(n≥1) 1/n^p converges, give p-1); refs: "
                 + ("p's numerator and denominator" if form == "frac" else "p"))
    def build(args, outcome, value):
        p = L.ascribe(L.binop(number_term(args[0]), "/", number_term(args[1])) if form == "frac" else number_term(args[0]), "ℝ")
        series = f"Summable (fun n : ℕ => 1 / (n : ℝ) ^ {p.text})"
        conv_l, div_l = "converges, p-1=$0", "diverges, p-1=$0"

        def st(neg, vals):
            return _statement("value", "eqs", NO_BINDERS, (f"{'¬ ' if neg else ''}{series} ∧ {p.text} - 1 = ", _h(1)), vals, "ℝ")

        proof = ("refine ⟨?_, by norm_num⟩", "rw [Real.summable_one_div_nat_rpow]", "norm_num")
        u = "  intro v1 h\n  exact h.2.symm.trans t.2"
        if outcome == conv_l:
            return LeanBuilt(st(False, value), proof, uniqueness_proof=u, others=((div_l, st(True, _placeholder(1))),),
                             refutes=((div_l, ("exact fun ⟨v1, h⟩ => h.1 t.1",)),))
        if outcome == div_l:
            return LeanBuilt(st(True, value), proof, uniqueness_proof=u, others=((conv_l, st(False, _placeholder(1))),),
                             refutes=((conv_l, ("exact fun ⟨v1, h⟩ => t.1 h.1",)),))
        raise LeanOpError("verdict_outcome", f"{name} decides converges or diverges, not {outcome!r}")


_register_pseries("frac")
_register_pseries("int")


# ---------------------------------------------------------------- band 66: membership margins and convexity verdicts


_MEMBER_REFUTE = {  # the template refutations: the two membership facts contradict
    "in": ("rintro ⟨v1, h2⟩", "exact (t _ rfl).2 (h2 _ rfl).2"),
    "out": ("rintro ⟨v1, h2⟩", "exact (h2 _ rfl).2 (t _ rfl).2"),
}
_U_FIRST_AT = "  intro v1 h\n  exact (h _ rfl).1.symm.trans (t _ rfl).1"


def _register_box(form: str) -> None:
    @_verdict_op(f"box_margin_{form}", ("n",) * 6, "ℝ",
                 "the margin of a point against a box (the least of its four slacks) and whether the point lies in it "
                 f"(question words: the margin of z against [a,b]×[c,d], decide membership); the box as "
                 f"{'`Set.Icc a b ×ˢ Set.Icc c d`' if form == 'icc' else 'the set of its four inequalities'}; refs: "
                 "the point's coordinates, then a, b, c, d")
    def build(args, outcome, value):
        zx, zy, a, b, c, d = (number_term(r) for r in args)
        z1, z2 = L.Term("z.1", L.ATOM), L.Term("z.2", L.ATOM)
        slack = [L.minus(z1, a), L.minus(b, z1), L.minus(z2, c), L.minus(d, z2)]
        margin = L.app("min", L.app("min", L.app("min", slack[0], slack[1]), slack[2]), slack[3])
        if form == "icc":
            box = f"Set.Icc {a.arg()} {b.arg()} ×ˢ Set.Icc {c.arg()} {d.arg()}"
        else:
            box = f"{{(x, y) : ℝ × ℝ | {a.text} ≤ x ∧ x ≤ {b.text} ∧ {c.text} ≤ y ∧ y ≤ {d.text}}}"
        bnd = NO_BINDERS.data("z", "ℝ × ℝ").hyp(L.Term(f"z = ({zx.text}, {zy.text})", L.REL))
        in_l, out_l = "margin=$0, in D", "margin=$0, not in D"

        def st(member, vals):
            return _statement("value", "eqs", bnd, (f"{margin.text} = ", _h(1), f" ∧ z {'∈' if member else '∉'} {box}"),
                              vals, "ℝ")

        if outcome not in (in_l, out_l):
            raise LeanOpError("verdict_outcome", f"box_margin decides in D or not in D, not {outcome!r}")
        own_in = outcome == in_l
        other = out_l if own_in else in_l
        return LeanBuilt(st(own_in, value), ("subst h1", "norm_num"), uniqueness_proof=_U_FIRST_AT,
                         others=((other, st(not own_in, _placeholder(1))),),
                         refutes=((other, _MEMBER_REFUTE["out" if own_in else "in"]),))


_register_box("icc")
_register_box("ineq")


def _halfspace(span):
    """(lhs node, c node) of the halfspace a span states: `a x + b y ≤ c`, written alone (`$−2x+3y\\le5$`) or as the
    condition of a set-builder (`$D=\\{z:ax+by\\le c\\}$`, the transcriber's `SetBuilder` atom, whose bound point z has
    the coordinates x, y)."""
    if span.kind == "SetBuilder":
        node = span.parts[1].node
    elif span.kind == "Rel":
        node = span._node()
    else:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is a {span.kind}, not a halfspace a x + b y ≤ c")
    if node.kind != "rel" or node.text != "<=":
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r}: the halfspace is written `a x + b y ≤ c`")
    lhs, rhs = node.args
    if {n.text for n in LA._nodes(lhs) if n.kind == "sym"} != {"x", "y"} or any(n.kind == "sym" for n in LA._nodes(rhs)):
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r}: a linear form in x and y, then a number")
    return lhs, rhs


def _point(span) -> tuple:
    """The two coordinate nodes of the point a span states: `z=(p,q)` or `(p,q)` (a tuple: `declare: pairs=tuple`)."""
    node = span._node()
    if node.kind == "rel" and node.text == "=" and node.args[0].kind == "sym" and node.args[0].text == "z":
        node = node.args[1]
    if node.kind != "tuple" or len(node.args) != 2:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not the point z=(p,q)")
    return node.args


def _at_point(node, coords: dict):
    """The node with each coordinate letter replaced (`x` by `z.1`): the margin is stated at the point z."""
    if node.kind == "sym" and node.text in coords:
        return T.Node("sym", (), coords[node.text])
    return T.Node(node.kind, tuple(_at_point(a, coords) if isinstance(a, T.Node) else a for a in node.args), node.text,
                  node.paren)


@_verdict_op("halfspace_margin", ("m", "m"), "ℝ",
             "the margin `c - (a z₁ + b z₂)` of a point against the halfspace `a x + b y ≤ c` and whether the point "
             "lies in it (margin ≥ 0), both computed from the question and a disagreeing guess refused (question words: "
             "the margin or slack of z in the halfspace, decide membership); refs: the halfspace (written alone or as "
             "`D=\\{z: a x + b y ≤ c\\}`), the point `z=(p,q)`")
def _halfspace_margin(args, outcome, value):
    lhs, rhs = _halfspace(args[0])
    p, q = _point(args[1])
    sp = __import__("sympy")
    x, y = sp.Symbol("x"), sp.Symbol("y")
    form = T.value_of(lhs)
    poly = sp.Poly(form, x, y)
    if poly.total_degree() != 1 or poly.coeff_monomial(1) != 0:
        raise LeanOpError("op_arg_type", f"{args[0].ref} {args[0].text!r}: the left side is not a x + b y")
    margin = T.value_of(rhs) - form.subs({x: T.value_of(p), y: T.value_of(q)})
    in_l, out_l = "margin=$0, in D", "margin=$0, not in D"
    if outcome not in (in_l, out_l):
        raise LeanOpError("verdict_outcome", f"halfspace_margin decides in D or not in D, not {outcome!r}")
    decided = in_l if margin >= 0 else out_l
    if outcome != decided:
        raise LeanOpError("verdict_disagrees", f"halfspace_margin: the margin is {margin}, so the question's numbers "
                                               f"decide {decided!r}; the guess names {outcome!r}")
    got = LA._lit_fraction(value[0])
    if sp.Rational(got.numerator, got.denominator) != margin:
        raise LeanOpError("value_disagrees", f"halfspace_margin: the margin is {margin}; the guess is {got}")
    form_xy = L._node(lhs, True, "MOD")
    form_z = L._node(_at_point(lhs, {"x": "z.1", "y": "z.2"}), True, "MOD")
    c = L._node(rhs, True, "MOD")
    zp, zq = (L._node(n, True, "MOD") for n in (p, q))
    bnd = NO_BINDERS.data("z", "ℝ × ℝ").hyp(L.Term(f"z = ({zp.text}, {zq.text})", L.REL))
    half = f"{{(x, y) : ℝ × ℝ | {L.binop(form_xy, '≤', c).text}}}"

    def st(member, vals):
        return _statement("value", "eqs", bnd, (f"{L.binop(c, '-', form_z).text} = ", _h(1),
                                                f" ∧ z {'∈' if member else '∉'} {half}"), vals, "ℝ")

    own_in = outcome == in_l
    other = out_l if own_in else in_l
    return LeanBuilt(st(own_in, value), ("subst h1", "norm_num"), uniqueness_proof=_U_FIRST_AT,
                     others=((other, st(not own_in, _placeholder(1))),),
                     refutes=((other, _MEMBER_REFUTE["out" if own_in else "in"]),))


def _register_segment(shape: str) -> None:
    """`shape`: how the question writes z, `i` an integer and `f` a fraction per coordinate."""
    n_z = sum(2 if s == "f" else 1 for s in shape)

    @_verdict_op(f"segment_param_{shape}", ("n",) * (5 + n_z), "ℝ",
                 "the parameter t with z = t·x + (1 − t)·y and whether z lies on the segment [x, y] (t in [0, 1]) "
                 "(question words: recover t with z=tx+(1−t)y, decide segment membership); z written "
                 f"{'/'.join('p/q' if s == 'f' else 'n' for s in shape)}; refs: x, y, the 1 of 1−t, z")
    def build(args, outcome, value):
        x1, x2, y1, y2, one = (number_term(r) for r in args[:5])
        rest, zs = [number_term(r) for r in args[5:]], []
        for s in shape:
            zs.append(L.binop(rest[0], "/", rest[1]) if s == "f" else rest[0])
            rest = rest[2:] if s == "f" else rest[1:]
        if Fraction(one.text) != 1:
            raise LeanOpError("op_arg_type", f"{args[4].ref} is {one.text}, not the 1 of `(1−t)`")
        bnd = (NO_BINDERS.data("x", "ℝ × ℝ").hyp(L.Term(f"x = ({x1.text}, {x2.text})", L.REL))
               .data("y", "ℝ × ℝ").hyp(L.Term(f"y = ({y1.text}, {y2.text})", L.REL))
               .data("z", "ℝ × ℝ").hyp(L.Term(f"z = ({zs[0].text}, {zs[1].text})", L.REL)))
        in_l, out_l = "t=$0, in segment", "t=$0, not in segment"

        def st(member, vals):
            parts = ("z = (", _h(1), " : ℝ) • x + (", f"{one.text} - ", _h(1),
                     f" : ℝ) • y ∧ z {'∈' if member else '∉'} segment ℝ x y")
            return _statement("value", "eqs", bnd, parts, vals, "ℝ")

        tv = value[0].text
        if outcome == in_l:
            proof = ("subst h1 h2 h3", f"refine ⟨?_, {tv}, {one.text} - {tv}, by norm_num, by norm_num, by norm_num, ?_⟩",
                     "· ext <;> norm_num", "· ext <;> norm_num")
        elif outcome == out_l:
            proof = ("subst h1 h2 h3", "constructor", "· ext <;> norm_num", "· rintro ⟨a, b, h4, h5, h6, h7⟩",
                     "  simp only [Prod.ext_iff, Prod.smul_mk, Prod.mk_add_mk, smul_eq_mul] at h7",
                     "  obtain ⟨h8, h9⟩ := h7", "  nlinarith")
        else:
            raise LeanOpError("verdict_outcome", f"segment_param decides in or not in the segment, not {outcome!r}")
        own_in = outcome == in_l
        other = out_l if own_in else in_l
        refute = (("rintro ⟨v1, h4⟩", "exact (h4 _ rfl _ rfl _ rfl).2 (t _ rfl _ rfl _ rfl).2") if own_in else
                  ("rintro ⟨v1, h4⟩", "exact (t _ rfl _ rfl _ rfl).2 (h4 _ rfl _ rfl _ rfl).2"))
        u = ("  intro v1 h\n  have h1 := (h _ rfl _ rfl _ rfl).1.symm.trans (t _ rfl _ rfl _ rfl).1\n"
             "  simp only [Prod.ext_iff, Prod.smul_mk, Prod.mk_add_mk, smul_eq_mul] at h1\n  linarith [h1.1, h1.2]")
        return LeanBuilt(st(own_in, value), proof, uniqueness_proof=u, others=((other, st(not own_in, _placeholder(1))),),
                         refutes=((other, refute),))


for _shape in ("ii", "fi", "if", "ff"):
    _register_segment(_shape)


# ------------------------------------------------ 66.2: one polynomial objective, its derivatives as HasDerivAt chains


def _poly_terms(node, var: str = "x") -> list:
    """The terms of a polynomial in `var` as the question writes them, in order: (sign, coefficient magnitude or None,
    degree). The sign is the operator before the term, or the first term's unary minus (`-3x^3` is `("-", 3, 3)`,
    `-x^3` is `("-", None, 3)`); None is a coefficient the question does not write."""
    out = []

    def term(n, sign):
        neg = False
        if n.kind == "neg":
            neg, n = True, n.args[0]
        coef = None
        if n.kind == "mul":
            c, n = n.args
            if c.kind == "neg":
                neg, c = not neg, c.args[0]
            if c.kind != "int":
                raise LeanOpError("op_arg_type", f"a coefficient {c.text!r} that is not an integer")
            coef = Fraction(int(c.text))
        if n.kind == "int":
            if coef is not None:
                raise LeanOpError("op_arg_type", "a product of two numbers in the objective")
            coef, deg = Fraction(int(n.text)), 0
        elif n.kind == "sym" and n.text == var:
            deg = 1
        elif n.kind == "pow" and n.args[0] == T.Node("sym", (), var) and n.args[1].kind == "int":
            deg = int(n.args[1].text)
        else:
            raise LeanOpError("op_arg_type", f"a term {n.kind}:{n.text!r} that is not c·{var}^k")
        if neg and out:
            raise LeanOpError("op_arg_type", "a signed term after the first (the operator carries the sign)")
        out.append(("-" if neg else sign, coef, deg))

    def walk(n, sign):
        if n.kind in ("add", "sub"):
            walk(n.args[0], sign)
            term(n.args[1], "+" if n.kind == "add" else "-")
        else:
            term(n, sign)

    walk(node, "+")
    degs = [d for _, _, d in out]
    if len(set(degs)) != len(degs):
        raise LeanOpError("op_arg_type", "the objective repeats a power")
    return out


def _coeffs(terms) -> dict:
    """degree -> signed coefficient of the written terms."""
    out = {}
    for sign, coef, deg in terms:
        c = Fraction(1) if coef is None else coef
        out[deg] = -c if sign == "-" else c
    return out


def _wrap(acc: str) -> str:
    """A HasDerivAt term as the receiver of `.add`/`.sub`: in parentheses when it is an application."""
    depth = 0
    for ch in acc:
        depth += ch in "([⟨"
        depth -= ch in ")]⟩"
        if ch == " " and depth == 0:
            return f"({acc})"
    return acc


def _written_chain(terms) -> str:
    """The HasDerivAt chain of the objective as written (`.sub` for a `-` term, `.neg` for a leading `-x^k`, `.const_mul`
    with the written coefficient, `.add_const`/`.sub_const` for the constant), ending in `.congr_deriv (by ring)`."""

    def base(coef, deg, first_sign):
        atom = "hasDerivAt_id x" if deg == 1 else f"hasDerivAt_pow {deg} x"
        if coef is None:
            return f"({atom}).neg" if first_sign == "-" else atom
        c = -coef if first_sign == "-" else coef  # the first term's coefficient is written with its sign
        return f"({atom}).const_mul {LS.paren(LA._lit(c))}"

    sign0, coef0, deg0 = terms[0]
    if deg0 == 0:
        raise LeanOpError("op_arg_type", "the objective starts with its constant")
    acc = base(coef0, deg0, sign0)
    for sign, coef, deg in terms[1:]:
        op = "add" if sign == "+" else "sub"
        if deg == 0:
            acc = f"{_wrap(acc)}.{op}_const {LA._lit(coef)}"
        else:
            acc = f"{_wrap(acc)}.{op} {_wrap(base(coef, deg, '+'))}"
    return f"{_wrap(acc)}.congr_deriv (by ring)"


def _canon_terms(coeffs: dict) -> list:
    """The nonzero coefficients as `_poly_terms` terms, highest power first: the sign apart, a coefficient of
    magnitude 1 not written (`-x ^ 2`, `x`)."""
    out = []
    for deg in sorted(coeffs, reverse=True):
        c = coeffs[deg]
        if c == 0:
            continue
        out.append(("-" if c < 0 else "+", None if abs(c) == 1 and deg > 0 else abs(c), deg))
    if not out:
        raise LeanOpError("op_arg_type", "a zero polynomial")
    return out


def _terms_text(terms, var: str = "x") -> str:
    """Terms as a Mathlib user writes them: `-3 * x ^ 2 - x + 4`, never `(-3) * x ^ 2 + (-1) * x + 4` (lean-recipes
    F-6). `_written_chain` of the same terms has this function, so `h ▸`/`HasDerivAt` unify by definition."""
    out = []
    for i, (sign, coef, deg) in enumerate(terms):
        mono = var if deg == 1 else f"{var} ^ {deg}"
        body = LA._lit(coef) if deg == 0 else (mono if coef is None else f"{LA._lit(coef)} * {mono}")
        out.append(("-" if sign == "-" else "") + body if i == 0 else f"{sign} {body}")
    return " ".join(out)


def _normal_text(coeffs: dict, var: str = "x") -> str:
    return _terms_text(_canon_terms(coeffs), var)


def _normal_chain(coeffs: dict) -> str:
    """The HasDerivAt chain whose function is `_normal_text(coeffs)`."""
    return _written_chain(_canon_terms(coeffs))


def _arg(text: str) -> str:
    """A term in argument position: parenthesized unless it is one unsigned atom."""
    return f"({text})" if " " in text or text.startswith("-") else text


def _derivative(coeffs: dict) -> dict:
    return {d - 1: c * d for d, c in coeffs.items() if d >= 1}


_SECOND_REFUTE = {
    "convex": ("rintro ⟨v1, h2⟩", "exact (t _ rfl).2 (h2 _ rfl).2"),
    "not convex": ("rintro ⟨v1, h2⟩", "exact (h2 _ rfl).2 (t _ rfl).2"),
}


@_verdict_op("quadratic_convexity", ("m",), "ℝ",
             "f'' of a quadratic `a x² + b x + c` (the constant 2a) and whether f is convex on ℝ (a ≥ 0: the chord "
             "inequality by nlinarith; a < 0: the midpoint of 0 and 1 breaks it) (question words: report f'' and the "
             "convexity verdict); refs: f")
def _quadratic_convexity(args, outcome, value):
    fn, node = LA._objective(args[0])
    co = _coeffs(_poly_terms(node))
    if set(co) - {0, 1, 2} or co.get(2, 0) == 0 or co.get(1, 0) == 0:
        raise LeanOpError("op_arg_type", "the objective is not `a x^2 + b x (+ c)` with a, b nonzero")
    d1 = _derivative(co)
    b = NO_BINDERS.data("f", "ℝ → ℝ").hyp(L.Term(f"f = fun x : ℝ => {fn.text}", L.REL))
    conv_l, nconv_l = "f''=$0, convex", "f''=$0, not convex"

    def st(convex, vals):
        return _statement("value", "eqs", b, ("(∀ x : ℝ, iteratedDeriv 2 f x = ", _h(1),
                                              f") ∧ {'' if convex else '¬'}ConvexOn ℝ Set.univ f"), vals, "ℝ")

    head = (f"have h2 : ∀ x : ℝ, HasDerivAt f ({_normal_text(d1)}) x := fun x : ℝ =>",
            f"  h1 ▸ {_written_chain(_poly_terms(node))}",
            f"have h3 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => {_normal_text(d1)}) {_arg(_normal_text(_derivative(d1)))} x := "
            "fun x : ℝ =>",
            f"  {_normal_chain(d1)}")
    if outcome == conv_l:
        proof = head + ("refine ⟨fun x : ℝ => ?_, ?_⟩",
                        "· rw [iteratedDeriv_succ, iteratedDeriv_one, funext fun x : ℝ => (h2 x).deriv]",
                        "  exact (h3 x).deriv", "· rw [h1]", "  refine ⟨convex_univ, ?_⟩",
                        "  rintro x - y - a b h4 h5 h6", "  simp only [smul_eq_mul]",
                        "  nlinarith [mul_nonneg h4 h5, sq_nonneg (x - y)]")
        own, other = True, nconv_l
    elif outcome == nconv_l:
        proof = head + ("refine ⟨fun x : ℝ => ?_, fun h4 => ?_⟩",
                        "· rw [iteratedDeriv_succ, iteratedDeriv_one, funext fun x : ℝ => (h2 x).deriv]",
                        "  exact (h3 x).deriv",
                        "· have h5 := h4.2 (Set.mem_univ 0) (Set.mem_univ 1) one_half_pos.le one_half_pos.le (add_halves 1)",
                        "  rw [h1] at h5", "  norm_num at h5")
        own, other = False, conv_l
    else:
        raise LeanOpError("verdict_outcome", f"quadratic_convexity decides convex or not convex, not {outcome!r}")
    return LeanBuilt(st(own, value), proof,
                     uniqueness_proof="  intro v1 h\n  exact ((h _ rfl).1 0).symm.trans ((t _ rfl).1 0)",
                     others=((other, st(not own, _placeholder(1))),),
                     refutes=((other, _SECOND_REFUTE["convex" if not own else "not convex"]),))


@_verdict_op("cubic_convex_region", ("m",), "ℝ",
             "the set where f'' ≥ 0 for a cubic `a x³ + …` (a half-line: `Set.Ici (-b/3a)` for a > 0, `Set.Iic` for "
             "a < 0), from the HasDerivAt chains of f and f' (question words: the region where f'' ≥ 0, where f is "
             "convex); refs: f")
def _cubic_convex_region(args, outcome, value):
    fn, node = LA._objective(args[0])
    terms = _poly_terms(node)
    co = _coeffs(terms)
    if set(co) - {0, 1, 2, 3} or co.get(3, 0) == 0:
        raise LeanOpError("op_arg_type", "the objective is not a cubic in x")
    d1 = _derivative(co)
    up, down = "convex on [$0,inf)", "convex on (-inf,$0]"

    def st(ici, vals):
        return _statement("value", "set", NO_BINDERS,
                          (f"{{x : ℝ | 0 ≤ iteratedDeriv 2 (fun x : ℝ => {fn.text}) x}} = Set.{'Ici' if ici else 'Iic'} ",
                           L._Hole(1, True)), vals, "ℝ")

    if outcome not in (up, down):
        raise LeanOpError("verdict_outcome", f"cubic_convex_region decides [$0,inf) or (-inf,$0], not {outcome!r}")
    ici = outcome == up
    proof = (f"have h1 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => {fn.text}) ({_normal_text(d1)}) x := fun x : ℝ =>",
             f"  {_written_chain(terms)}",
             f"have h2 : ∀ x : ℝ, HasDerivAt (fun x : ℝ => {_normal_text(d1)}) ({_normal_text(_derivative(d1))}) x := "
             "fun x : ℝ =>",
             f"  {_normal_chain(d1)}",
             "ext x",
             f"rw [Set.mem_setOf_eq, Set.mem_{'Ici' if ici else 'Iic'}, iteratedDeriv_succ, iteratedDeriv_one, funext "
             "fun x : ℝ => (h1 x).deriv, (h2 x).deriv]",
             "constructor <;> intro h3 <;> linarith")
    pv = LS.paren(value[0].text)
    if ici:  # refute `= Set.Iic v1`: a point below both v1 and the threshold is in Iic v1, not in Ici
        refute = ("rintro ⟨v1, h2⟩", f"have h3 : min v1 {pv} - 1 ∈ Set.Iic v1 := by", "  rw [Set.mem_Iic]",
                  f"  linarith [min_le_left v1 {pv}]", "rw [← h2, t, Set.mem_Ici] at h3",
                  f"linarith [min_le_right v1 {pv}]")
    else:  # refute `= Set.Ici v1`: a point above both
        refute = ("rintro ⟨v1, h2⟩", f"have h3 : max v1 {pv} + 1 ∈ Set.Ici v1 := by", "  rw [Set.mem_Ici]",
                  f"  linarith [le_max_left v1 {pv}]", "rw [← h2, t, Set.mem_Iic] at h3",
                  f"linarith [le_max_right v1 {pv}]")
    other = down if ici else up
    u = ("  intro v1 h\n  have h1 := h.symm.trans t\n  have h2 := (Set.ext_iff.1 h1 v1).1 (by simp)\n"
         f"  have h3 := (Set.ext_iff.1 h1 {pv}).2 (by simp)\n  simp at h2 h3\n  linarith")
    return LeanBuilt(st(ici, value), proof, uniqueness_proof=u, others=((other, st(not ici, _placeholder(1))),),
                     refutes=((other, refute),))


@_verdict_op("diagonal_hessian", ("m",), "ℝ",
             "the least eigenvalue of the Hessian of `a x² + b y²` (2·min(a, b), the least second directional "
             "derivative over unit directions) and whether f is convex (a, b ≥ 0) (question words: λ_min(H) and the "
             "convexity verdict); refs: f")
def _diagonal_hessian(args, outcome, value):
    node = args[0]._node()
    if node.kind == "rel":
        lhs, node = node.args
        if lhs.kind != "call" or lhs.args != (T.Node("sym", (), "x"), T.Node("sym", (), "y")):
            raise LeanOpError("op_arg_type", f"{args[0].ref} is not `f(x,y) = e`")
    fn = L._node(node, True, "MOD")
    if node.kind not in ("add", "sub"):
        raise LeanOpError("op_arg_type", "the objective is not `a x^2 ± b y^2`")
    cx = _coeffs(_poly_terms(node.args[0]))
    cy = _coeffs(_poly_terms(node.args[1], "y"))
    if node.kind == "sub":
        cy = {d: -c for d, c in cy.items()}
    if set(cx) != {2} or set(cy) != {2}:
        raise LeanOpError("op_arg_type", "the objective is not `a x^2 ± b y^2`")
    a, b = cx[2], cy[2]
    quad = f"{_normal_text({2: a})} {'-' if b < 0 else '+'} {_normal_text({2: abs(b)}, 'y')}"
    bnd = NO_BINDERS.data("f", "ℝ → ℝ → ℝ").hyp(L.Term(f"f = fun x y : ℝ => {fn.text}", L.REL))
    conv_l, nconv_l = "lambda_min=$0, convex", "lambda_min=$0, not convex"

    def st(convex, vals):
        return _statement("value", "eqs", bnd, ("IsLeast {v : ℝ | ∃ x y : ℝ, x ^ 2 + y ^ 2 = 1 ∧ v = iteratedDeriv 2 "
                                                "(fun z : ℝ => f (z * x) (z * y)) 0} ", L._Hole(1, True),
                                                f" ∧ {'' if convex else '¬'}ConvexOn ℝ Set.univ (Function.uncurry f)"),
                          vals, "ℝ")

    at_x = a <= b
    head = (f"have h2 : ∀ x y : ℝ, iteratedDeriv 2 (fun z : ℝ => f (z * x) (z * y)) 0 = 2 * ({quad}) := by",
            "  intro x y", f"  have h3 : ∀ z : ℝ, f (z * x) (z * y) = ({quad}) * z ^ 2 := fun z : ℝ => by",
            "    rw [h1]", "    ring", "  rw [funext h3, iteratedDeriv_const_mul_field]", "  simp", "  ring")
    tail = ("· rw [h2]", "  norm_num", "· rintro v ⟨x, y, h7, rfl⟩", "  rw [h2]", "  nlinarith [sq_nonneg x, sq_nonneg y]")
    pick = f"{1 if at_x else 0}, {0 if at_x else 1}"
    if outcome == conv_l:
        proof = head + (f"refine ⟨⟨⟨{pick}, by norm_num, ?_⟩, ?_⟩, ?_⟩",) + tail + (
            "· rw [h1]", "  refine ⟨convex_univ, ?_⟩", "  rintro ⟨p1, p2⟩ - ⟨q1, q2⟩ - a b h6 h7 h8",
            "  simp [Function.uncurry]", "  nlinarith [mul_nonneg h6 h7, sq_nonneg (p1 - q1), sq_nonneg (p2 - q2)]")
        own, other = True, nconv_l
    elif outcome == nconv_l:
        neg_x = a < 0
        proof = head + (f"refine ⟨⟨⟨{pick}, by norm_num, ?_⟩, ?_⟩, fun h6 => ?_⟩",) + tail + (
            f"· have h7 := h6.2 (Set.mem_univ 0) (Set.mem_univ ({1 if neg_x else 0}, {0 if neg_x else 1})) "
            "one_half_pos.le one_half_pos.le (add_halves 1)", "  norm_num [h1, Function.uncurry] at h7")
        own, other = False, conv_l
    else:
        raise LeanOpError("verdict_outcome", f"diagonal_hessian decides convex or not convex, not {outcome!r}")
    return LeanBuilt(st(own, value), proof, uniqueness_proof="  intro v1 h\n  exact (h _ rfl).1.unique (t _ rfl).1",
                     others=((other, st(not own, _placeholder(1))),),
                     refutes=((other, _SECOND_REFUTE["convex" if not own else "not convex"]),))
