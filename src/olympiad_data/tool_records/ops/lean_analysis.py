"""Lean ops of bands 32, 65-66 and 71 (Spec 03 T-607): linear algebra, optimization, real analysis.

Each op writes the statement and the proof the band's template lane wrote, from question references instead of
bind slots (STYLE §8.5), registered with `ops.lean._lean_op`. The data comes from the transcribed question only:

- a question structure `dN` (`v=[−7,−1,−6]`, `A=[[2,1],[4,3]]`) prints as a Lean vector or matrix literal
  (`![-7, -1, -6]`, `!![2, 1; 4, 3]`); its elements are the question's numerals (`_entries`, `_rows`);
- a math span `mN` prints through `lean.span_term` (the objective of an optimization question, read once from the
  span, where the template lane needed one signature per sign and coefficient pattern);
- a question number `nN` prints through `lean.number_term`, with its sign (the template's `sN`) or as its
  magnitude (`qN`); where the question writes an operator before a number in prose (`(3n-2)`), the op line's
  predicate picks the op of that operator, as the template's `bind:` predicates picked a signature.

A `{= e}` computed slot of a template proof (a vertex, a witness, a bound) is computed here from the same question
numbers (sympy, exact). The value comes from the DSL answer: a lane-typed op (`LANE_TYPED`) reads it with the lane's
`type:`/`read:`/`hole-type:`, the template lane's rule. Byte equality with the template lanes over seeds 1-400:
`ignored/spec03/w-la/devcmp.py`.
"""
from __future__ import annotations

from fractions import Fraction

from olympiad_data.tool_records.ops import lean as L
from olympiad_data.tool_records.ops import transcribe as T
from olympiad_data.tool_records.ops.lean import (
    LANE_TYPED,
    NO_BINDERS,
    LeanBuilt,
    LeanOpError,
    _h,
    _lean_op,
    _one,
    _statement,
    number_term,
)

# ---------------------------------------------------------------- question data as Lean text


def _numeral(text: str) -> str:
    """A structure element (`−7`, `3`, `2/5`) as a Lean numeral (`-7`, `3`, `2 / 5`)."""
    t = text.replace("−", "-").strip()
    if "/" in t:
        p, q = t.split("/")
        return f"{int(p)} / {int(q)}"
    if "." in t:
        raise LeanOpError("op_arg_type", f"{text!r} is a decimal: a Lean vector or matrix entry is an integer or p / q")
    return str(int(t))


def _node_of(atom):
    node = getattr(atom, "node", None)
    if not isinstance(node, tuple) or node[0] != "group":
        raise LeanOpError("op_arg_type", f"{getattr(atom, 'ref', atom)} is not a bracket structure")
    return node


def _entries(atom) -> list:
    """The numerals of a flat structure `[a, b, c]` or `(a, b, c)` (a vector), in question order (54.5 writes its
    coordinate vector `coords=(2,2)`, W-RC53)."""
    node = _node_of(atom)
    _, op, is_map, items = node
    if op not in ("[", "(") or is_map or not items or any(x[:2] != ("atom", "number") for x in items):
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r} is not a list of numbers")
    return [_numeral(x[2]) for x in items]


def _rows(atom) -> list:
    """The rows of a structure `[[a, b], [c, d]]` (a matrix), each a list of numerals."""
    node = _node_of(atom)
    _, op, is_map, items = node
    if op != "[" or is_map or not items or any(x[0] != "group" for x in items):
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r} is not a list of rows")
    rows = []
    for r in items:
        if r[1] != "[" or r[2] or not r[3] or any(x[:2] != ("atom", "number") for x in r[3]):
            raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r}: a row is not a list of numbers")
        rows.append([_numeral(x[2]) for x in r[3]])
    if len({len(r) for r in rows}) != 1:
        raise LeanOpError("op_arg_type", f"{atom.ref} {atom.text!r}: the rows differ in length")
    return rows


def _vec(entries: list) -> str:
    return "![" + ", ".join(entries) + "]"


def _mat(rows: list) -> str:
    return "!![" + "; ".join(", ".join(r) for r in rows) + "]"


def _square(rows: list, n: int | None = None) -> int:
    size = len(rows)
    if len(rows[0]) != size or (n is not None and size != n):
        raise LeanOpError("op_arg_type", f"a {size}x{len(rows[0])} matrix where the op needs a square one"
                          + (f" of size {n}" if n is not None else ""))
    return size


def _s(ref) -> str:
    """A question number with its sign (the template's `sN`)."""
    return number_term(ref).text


def _q(ref) -> str:
    """A question number's magnitude (the template's `qN`)."""
    return number_term(ref, signed=False).text


def _int(text: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise LeanOpError("op_arg_type", f"{text!r} is not an integer") from None


def _lit(v) -> str:
    """An exact rational as the Lean literal the template's `{= e}` slot printed (`-7 / 2`, `3`)."""
    f = Fraction(v)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator} / {f.denominator}"


# ---------------------------------------------------------------- band 32: vectors and matrices (value)

_U_EQ = "  intro v1 h\n  exact h.symm.trans t"


@_lean_op("vector_add_scaled", ("d", "d", "n"), "vector", "Fin 3 → ℤ",
          "`v + c • w` componentwise, decided over ℤ (question words: compute v+c·w componentwise); refs: v, w, "
          "the scalar c")
def _vector_add_scaled(args, value):
    v, w = _entries(args[0]), _entries(args[1])
    if len(v) != 3 or len(w) != 3:
        raise LeanOpError("op_arg_type", "v and w must have 3 components (`Fin 3 → ℤ`)")
    c = number_term(args[2])
    lhs = L.Term(f"({_vec(v)} : Fin 3 → ℤ) + {L.ascribe(c, 'ℤ').text} • {_vec(w)}", L.ADD)
    return LeanBuilt(L.value_eq(lhs, value, "Fin 3 → ℤ"), ("decide +kernel",))


@_lean_op("dot_plus_square_norm", ("d", "d"), "int", "ℤ",
          "`v ⬝ᵥ w + v ⬝ᵥ v`, the dot product plus the squared norm; `v` is used three times, so it is a binder "
          "with its defining equation (STYLE §5.2) (question words: compute v·w+|v|²); refs: v, w")
def _dot_plus_square_norm(args, value):
    v, w = _entries(args[0]), _entries(args[1])
    if len(v) != 3 or len(w) != 3:
        raise LeanOpError("op_arg_type", "v and w must have 3 components (`Fin 3 → ℤ`)")
    binders = NO_BINDERS.data("v", "Fin 3 → ℤ").hyp(L.Term(f"v = {_vec(v)}", L.REL))
    st = L.value_eq(L.Term(f"v ⬝ᵥ {_vec(w)} + v ⬝ᵥ v", L.ADD), value, "ℤ", binders)
    return LeanBuilt(st, ("subst h1", "decide +kernel"), uniqueness_proof="  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)")


@_lean_op("matrix_add_scaled", ("d", "d", "n"), "matrix", "Matrix (Fin 2) (Fin 2) ℤ",
          "`A + c • B` entrywise, decided over ℤ (question words: compute A + cB); refs: A, B, the scalar c")
def _matrix_add_scaled(args, value):
    a, b = _rows(args[0]), _rows(args[1])
    _square(a, 2)
    _square(b, 2)
    c = number_term(args[2])
    lhs = L.Term(f"({_mat(a)} : Matrix (Fin 2) (Fin 2) ℤ) + {L.ascribe(c, 'ℤ').text} • {_mat(b)}", L.ADD)
    return LeanBuilt(L.value_eq(lhs, value, "Matrix (Fin 2) (Fin 2) ℤ"), ("decide +kernel",))


@_lean_op("matrix_det", ("d",), "int", "ℤ",
          "`Matrix.det` of a 2x2 or 3x3 integer matrix, decided by the kernel (question words: compute det(A), "
          "cofactor expansion)")
def _matrix_det(args, value):
    a = _rows(args[0])
    n = _square(a)
    if n not in (2, 3):
        raise LeanOpError("op_arg_type", f"a {n}x{n} determinant: the op decides 2x2 and 3x3")
    lhs = L.Term(f"({_mat(a)} : Matrix (Fin {n}) (Fin {n}) ℤ).det", L.ATOM)
    return LeanBuilt(L.value_eq(lhs, value, "ℤ"), ("decide +kernel",))


@_lean_op("matrix_mul_vec", ("d", "d"), "vector", "Fin 2 → ℤ",
          "`A.mulVec x`, the image of a vector under a 2x2 integer matrix (question words: apply the linear map, "
          "compute Ax); refs: A, x")
def _matrix_mul_vec(args, value):
    a = _rows(args[0])
    _square(a, 2)
    x = _entries(args[1])
    if len(x) != 2:
        raise LeanOpError("op_arg_type", "x must have 2 components")
    lhs = L.Term(f"({_mat(a)} : Matrix (Fin 2) (Fin 2) ℤ).mulVec {_vec(x)}", L.APP)
    return LeanBuilt(L.value_eq(lhs, value, "Fin 2 → ℤ"), ("decide +kernel",))


# ---------------------------------------------------------------- band 71: sequences and series (value)


def _value_int(value) -> int:
    """The integer a one-hole op's value writes (a lane-typed `Lit` or the op-typed literal)."""
    (v,) = _one(value)
    return _int(v.text if isinstance(v, L.Lit) else L.value_literal(v, "ℕ"))


def _register_epsilon_tail(op_sign: str) -> None:
    name = "epsilon_tail_least_n" + ("_minus" if op_sign == "-" else "")

    @_lean_op(name, ("n",) * 5, "int", "ℕ",
              "the least N from which `|a_n − L| < ε` for a rational sequence `(pn ± q)/(rn + s)` with limit p/r: "
              "an `IsLeast`, the bound checked for n ≥ N and refuted at N − 1 (question words: least N such that "
              f"|a_n-L|<1/e, a_n=(pn{op_sign}q)/(rn+s)); refs: p, q, r, s, e")
    def build(args, value):
        p, q, r, s, e = _q(args[0]), _q(args[1]), _q(args[2]), _q(args[3]), _q(args[4])
        if _int(args[0].merged) == 0 or args[0].negative or args[2].negative:
            raise LeanOpError("op_arg_type", "p and r are positive numerals here (the questions write `(pn±q)/(rn+s)`)")
        seq = f"({p} * (n : ℚ) {op_sign} {q}) / ({r} * n + {s}) - {p} / {r}"
        st = _statement("value", "IsLeast", NO_BINDERS,
                        (f"IsLeast {{N : ℕ | 1 ≤ N ∧ ∀ n : ℕ, N ≤ n → |{seq}| < 1 / {e}}} ", _h(1)), _one(value), "ℕ")
        n0 = _value_int(value)
        proof = ("refine ⟨⟨by norm_num, fun (n : ℕ) h1 => ?_⟩, fun (M : ℕ) ⟨_, h2⟩ => ?_⟩",
                 f"· have h3 : ({n0} : ℚ) ≤ n := by exact_mod_cast h1",
                 f"  have h4 : (0 : ℚ) < {r} * n + {s} := by positivity",
                 "  rw [abs_lt, lt_sub_iff_add_lt, sub_lt_iff_lt_add, lt_div_iff₀ h4, div_lt_iff₀ h4]",
                 "  constructor <;> nlinarith", "· by_contra h3", f"  have h4 := h2 {n0 - 1} (by omega)",
                 "  norm_num [abs_lt] at h4")
        return LeanBuilt(st, proof)


_register_epsilon_tail("+")
_register_epsilon_tail("-")


# The two least-N ops below state the asked set alone. The question's sequence hypothesis (`|a_n| ≤ c/n`, the Cauchy
# modulus) does not enter the asked quantity, so a binder for it is unused: the kernel prints an unused-variable
# warning, which became the record's response (R-1), and Mathlib's unusedArguments linter refuses such a lemma.


@_lean_op("squeeze_least_n", ("n", "n"), "int", "ℕ",
          "`|a_n| ≤ c/n` squeezes a_n to 0: the least N from which `c/n < 1/e` for every n ≥ N, an `IsLeast` "
          "(question words: |a_n|≤c/n, least N such that c/n<1/e); refs: c, e")
def _squeeze_least_n(args, value):
    c, e = _s(args[0]), _s(args[1])
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {{N : ℕ | 1 ≤ N ∧ ∀ n : ℕ, N ≤ n → ({c} : ℚ) / n < 1 / {e}}} ", _h(1)), _one(value), "ℕ")
    n0 = _value_int(value)
    proof = ("refine ⟨⟨by norm_num, fun (n : ℕ) h1 => ?_⟩, fun (M : ℕ) ⟨_, h2⟩ => ?_⟩",
             f"· have h3 : ({n0} : ℚ) ≤ n := by exact_mod_cast h1",
             "  rw [div_lt_div_iff₀ (by linarith) (by norm_num)]", "  linarith", "· by_contra h3",
             f"  have h4 := h2 {n0 - 1} (by omega)", "  norm_num at h4")
    return LeanBuilt(st, proof)


@_lean_op("cauchy_least_n", ("n", "n"), "int", "ℕ",
          "a Cauchy modulus `|a_m − a_n| ≤ c/(K+1)`: the least N with `c/(N+1) < 1/e`, an `IsLeast` (question "
          "words: |a_m-a_n|≤c/(K+1), least N such that c/(N+1)<1/e); refs: c, e")
def _cauchy_least_n(args, value):
    c, e = _s(args[0]), _s(args[1])
    st = _statement("value", "IsLeast", NO_BINDERS, (f"IsLeast {{N : ℕ | ({c} : ℚ) / (N + 1) < 1 / {e}}} ", _h(1)),
                    _one(value), "ℕ")
    n0 = _value_int(value)
    proof = ("refine ⟨by norm_num, fun (M : ℕ) h1 => ?_⟩", "by_contra h2",
             f"have h3 : (M : ℚ) + 1 ≤ {n0} := by exact_mod_cast (by omega : M + 1 ≤ {n0})",
             "rw [Set.mem_setOf_eq, div_lt_div_iff₀ (by positivity) (by norm_num)] at h1", "linarith")
    return LeanBuilt(st, proof)


@_lean_op("alternating_sup_inf", ("n", "n", "n"), LANE_TYPED, "ℝ ; ℝ",
          "sup and inf of `(-1)^n (a + b/n)` over n ≥ m: the sup is attained at the first even n, the inf at the "
          "first odd n, so `IsGreatest.isLUB` and `IsLeast.isGLB` (question words: sup a_n and inf a_n over n≥m); "
          "refs: a, b, m")
def _alternating_sup_inf(args, value):
    a, b, m = _q(args[0]), _q(args[1]), _q(args[2])
    mv = _int(m)
    even, odd = mv + mv % 2, mv + 1 - mv % 2
    seq = f"{{v : ℝ | ∃ n : ℕ, {m} ≤ n ∧ v = (-1) ^ n * ({a} + {b} / n)}}"
    st = _statement("value", "eqs", NO_BINDERS, (f"IsLUB {seq} ", L._Hole(1, True), f" ∧ IsGLB {seq} ", L._Hole(2, True)),
                    list(value), "ℝ ; ℝ")
    proof = (f"refine ⟨IsGreatest.isLUB ⟨⟨{even}, by norm_num, by norm_num⟩, ?_⟩, "
             f"IsLeast.isGLB ⟨⟨{odd}, by norm_num, by norm_num⟩, ?_⟩⟩",
             "· rintro x ⟨n, h1, rfl⟩", "  rcases Nat.even_or_odd n with h2 | h2",
             f"  · have h3 : ({even} : ℝ) ≤ n := by exact_mod_cast (by obtain ⟨k, h4⟩ := h2; omega : {even} ≤ n)",
             f"    have h5 : ({b} : ℝ) / n ≤ {b} / {even} := div_le_div_of_nonneg_left (by norm_num) (by norm_num) h3",
             "    rw [h2.neg_one_pow]", "    linarith", f"  · have h6 : (0 : ℝ) ≤ {b} / n := by positivity",
             "    rw [h2.neg_one_pow]", "    linarith", "· rintro x ⟨n, h7, rfl⟩",
             "  rcases Nat.even_or_odd n with h8 | h8", f"  · have h9 : (0 : ℝ) ≤ {b} / n := by positivity",
             "    rw [h8.neg_one_pow]", "    linarith",
             f"  · have h10 : ({odd} : ℝ) ≤ n := by exact_mod_cast (by obtain ⟨k, h11⟩ := h8; omega : {odd} ≤ n)",
             f"    have h12 : ({b} : ℝ) / n ≤ {b} / {odd} := div_le_div_of_nonneg_left (by norm_num) (by norm_num) h10",
             "    rw [h8.neg_one_pow]", "    linarith")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 v2 h\n  exact ⟨h.1.unique t.1, h.2.unique t.2⟩")


@_lean_op("alternating_error_bound", ("n", "n", "n"), "rational", "ℝ",
          "the alternating series estimate: for an antitone c_n = 1/(an+b), |S − S_N| ≤ c_{N+1}, the first omitted "
          "term, evaluated (question words: alternating series estimate, |S-S_N|, first omitted term); refs: a, "
          "b, N")
def _alternating_error_bound(args, value):
    a, b, n = _s(args[0]), _s(args[1]), _s(args[2])
    nv = _int(n)
    binders = (NO_BINDERS.data("c", "ℕ → ℝ").hyp(L.Term(f"c = fun n : ℕ => 1 / ({a} * (n : ℝ) + {b})", L.REL))
               .data("S", "ℝ")
               .hyp(L.Term("Filter.Tendsto (fun m : ℕ => ∑ i ∈ Finset.range m, (-1) ^ i * c (i + 1)) Filter.atTop "
                           "(nhds S)", L.APP)))
    st = _statement("value", "eqs", binders,
                    (f"|S - ∑ i ∈ Finset.range {n}, (-1) ^ i * c (i + 1)| ≤ c ({n} + 1) ∧ c ({n} + 1) = ", _h(1)),
                    [value], "ℝ")
    proof = ("subst h1",
             f"have h3 : Antitone (fun i : ℕ => 1 / ({a} * ((i + 1 : ℕ) : ℝ) + {b})) := fun (i j : ℕ) h4 => by",
             "  dsimp only", "  gcongr", f"have h5 := h3.tendsto_le_alternating_series h2 {nv // 2}",
             f"have h6 := h3.alternating_series_le_tendsto h2 {(nv + 1) // 2}", "refine ⟨?_, by norm_num⟩",
             "norm_num [Finset.sum_range_succ] at h5 h6 ⊢", "rw [abs_le]", "constructor <;> linarith")
    u = ("  intro v1 h\n"
         "  have h1 : ∀ a b : ℝ, 0 < a → 0 ≤ b → ∃ S : ℝ, Filter.Tendsto (fun m : ℕ => ∑ i ∈ Finset.range m, (-1) ^ i "
         "* (fun n : ℕ => 1 / (a * (n : ℝ) + b)) (i + 1)) Filter.atTop (nhds S) := by\n"
         "    intro a b h2 h3\n"
         "    refine Antitone.tendsto_alternating_series_of_tendsto_zero (fun i j h4 => ?_) ?_\n"
         "    · have h5 : (1 : ℝ) ≤ ((i + 1 : ℕ) : ℝ) := by exact_mod_cast (by omega : 1 ≤ i + 1)\n"
         "      have h6 : ((i + 1 : ℕ) : ℝ) ≤ ((j + 1 : ℕ) : ℝ) := by exact_mod_cast (by omega : i + 1 ≤ j + 1)\n"
         "      exact one_div_le_one_div_of_le (by nlinarith) (by nlinarith)\n"
         "    · exact tendsto_const_nhds.div_atTop (Filter.tendsto_atTop_add_const_right _ b "
         "((tendsto_natCast_atTop_atTop.comp (Filter.tendsto_add_atTop_nat 1)).const_mul_atTop h2))\n"
         "  exact (h1 _ _ (by norm_num) (by norm_num)).elim fun S h2 => (h _ rfl S h2).2.symm.trans (t _ rfl S h2).2")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("telescoping_sum", ("n",), "rational", "ℚ",
          "`∑ 1/(n(n+1))` over 1..N telescopes to N/(N+1): the closed form by induction, then evaluated (question "
          "words: S_N=Σ 1/(n(n+1)), find S_N); refs: N")
def _telescoping_sum(args, value):
    n = _s(args[0])
    st = L.value_eq(L.Term(f"∑ n ∈ Finset.Icc (1 : ℕ) {n}, (1 : ℚ) / (n * (n + 1))", L.BIGOP), value, "ℚ")
    proof = ("have h1 : ∀ m : ℕ, ∑ n ∈ Finset.Icc 1 m, (1 : ℚ) / (n * (n + 1)) = m / (m + 1) := by", "  intro m",
             "  induction m with", "  | zero => simp", "  | succ k ih =>",
             "    rw [Finset.sum_Icc_succ_top (by omega), ih]", "    push_cast", "    field_simp", "    ring",
             "rw [h1]", "norm_num")
    return LeanBuilt(st, proof)


# The radius of convergence of `Σ (x ± c)^(2n) / (d(n) b^n)`: the series is geometric in `(x ± c)² / b` up to the
# factor `1/d(n)` (none, `n`, `n²`), so it converges for `(x ± c)² < b` and diverges for `(x ± c)² > b`, and the
# radius is `√b`. One op per centre sign and denominator, as the template lane had one signature per surface.

_RADIUS_U = (
    "  intro v1 h\n"
    "  have h1 : ∀ m : ℝ, ¬ (v1 < |m| ∧ |m| < ?1) ∧ ¬ (?1 < |m| ∧ |m| < v1) := by\n"
    "    intro m\n"
    "    constructor <;> rintro ⟨h2, h3⟩\n"
    "    · try exact h.2 _ (h2.trans_eq (congrArg abs (sub_add_cancel m _)).symm) (t.1 _ ((congrArg abs (sub_add_cancel m _)).trans_lt h3))\n"
    "      try exact h.2 _ (h2.trans_eq (congrArg abs (add_sub_cancel_right m _)).symm) (t.1 _ ((congrArg abs (add_sub_cancel_right m _)).trans_lt h3))\n"
    "      try exact h.2 m h2 (t.1 m h3)\n"
    "    · try exact t.2 _ (h2.trans_eq (congrArg abs (sub_add_cancel m _)).symm) (h.1 _ ((congrArg abs (sub_add_cancel m _)).trans_lt h3))\n"
    "      try exact t.2 _ (h2.trans_eq (congrArg abs (add_sub_cancel_right m _)).symm) (h.1 _ ((congrArg abs (add_sub_cancel_right m _)).trans_lt h3))\n"
    "      try exact t.2 m h2 (h.1 m h3)\n"
    "  have h2 : v1 ≤ max v1 0 := le_max_left v1 0\n"
    "  have h3 : (0 : ℝ) ≤ max v1 0 := le_max_right v1 0\n"
    "  rcases lt_trichotomy v1 ?1 with h4 | h4 | h4\n"
    "  · have h5 : max v1 0 < ?1 := max_lt h4 (by norm_num)\n"
    "    exact absurd ⟨by rw [abs_of_nonneg (by linarith)]; linarith, by rw [abs_of_nonneg (by linarith)]; linarith⟩ (h1 ((max v1 0 + ?1) / 2)).1\n"
    "  · exact h4\n"
    "  · exact absurd ⟨by rw [abs_of_nonneg (by linarith)]; linarith, by rw [abs_of_nonneg (by linarith)]; linarith⟩ (h1 ((v1 + ?1) / 2)).2")


def _radius(centre: str, den: str, args, value) -> LeanBuilt:
    if centre == "none":
        refs = list(args)
        x, ax = "x", "|x|"
    else:
        c, refs = _q(args[0]), list(args[1:])
        sign = "+" if centre == "plus" else "-"
        x, ax = f"(x {sign} {c})", f"|x {sign} {c}|"
    if _q(refs[0]) != "2" or (den == "n2" and _q(refs[1]) != "2"):
        raise LeanOpError("op_arg_type", "the series is `(x ± c)^(2n)` over `n^2·b^n`: the exponents must be 2")
    b = _q(refs[-1])
    denom = {"plain": f"{b} ^ n", "n": f"(n * {b} ^ n)", "n2": f"(n ^ 2 * {b} ^ n)"}[den]
    term = f"fun n : ℕ => {x} ^ (2 * n) / {denom}"
    parts = (f"(∀ x : ℝ, {ax} < ", _h(1), f" → Summable ({term})) ∧ ∀ x : ℝ, ", _h(1), f" < {ax} → ¬ Summable ({term})")
    st = _statement("value", "eqs", NO_BINDERS, parts, [value], "ℝ")
    if den == "plain":
        proof = ("simp_rw [pow_mul, ← div_pow]", "constructor", "· intro x h1",
                 f"  have h2 : {x} ^ 2 < {b} := by nlinarith [abs_lt.1 h1]",
                 "  exact summable_geometric_of_lt_one (by positivity) ((div_lt_one (by norm_num)).2 h2)",
                 "· intro x h1", f"  have h2 : {b} < {x} ^ 2 := by rw [← sq_abs]; nlinarith",
                 "  rw [summable_geometric_iff_norm_lt_one, Real.norm_eq_abs, abs_of_nonneg (by positivity), "
                 "div_lt_one (by norm_num)]", "  linarith")
    else:
        k = "1" if den == "n" else "2"
        bound = ("div_nat_le_self_of_nonnneg (by positivity) n" if den == "n"
                 else "by exact_mod_cast div_nat_le_self_of_nonnneg (by positivity) (n ^ 2)")
        proof = ("simp_rw [pow_mul, div_mul_eq_div_div_swap, ← div_pow]", "constructor", "· intro x h1",
                 f"  have h2 : {x} ^ 2 < {b} := by nlinarith [abs_lt.1 h1]",
                 "  exact (summable_geometric_of_lt_one (by positivity) ((div_lt_one (by norm_num)).2 h2))"
                 f".of_nonneg_of_le (fun n : ℕ => by positivity) (fun n : ℕ => {bound})",
                 "· intro x h1 h2", f"  have h3 : {b} < {x} ^ 2 := by rw [← sq_abs]; nlinarith",
                 "  obtain ⟨n, h4, h5⟩ := (((h2.tendsto_atTop_zero.mul (tendsto_pow_const_div_const_pow_of_one_lt "
                 f"{k} ((one_lt_div (by norm_num)).2 h3))).eventually_lt_const ((mul_zero 0).trans_lt one_pos))"
                 ".and (Filter.eventually_ne_atTop 0)).exists", "  exact h4.ne (by field_simp)")
    return LeanBuilt(st, proof, uniqueness_proof=_RADIUS_U)


def _register_radius(centre: str, den: str) -> None:
    name = f"series_radius_{centre}_{den}"
    shift = {"plus": "(x+c)", "minus": "(x-c)", "none": "x"}[centre]
    over = {"plain": "b^n", "n": "n*b^n", "n2": "n^2*b^n"}[den]
    refs = (["c"] if centre != "none" else []) + ["the exponent 2 of 2n"] + (["the power 2 of n^2"] if den == "n2" else []) + ["b"]

    @_lean_op(name, ("n",) * len(refs), "int", "ℝ",
              f"the radius of convergence of Σ {shift}^(2n)/({over}) is √b: geometric in {shift}²/b, convergent "
              "inside, divergent outside, a two-sided threshold (question words: radius of convergence R of the "
              f"power series); refs: {', '.join(refs)}")
    def build(args, value):
        return _radius(centre, den, args, value)


for _centre in ("plus", "minus", "none"):
    for _den in ("plain", "n", "n2"):
        _register_radius(_centre, _den)


# ---------------------------------------------------------------- bands 65-66: optimization over ℝ (value)
#
# One statement shape: `IsLeast/IsGreatest (f '' D) v ∧ {x ∈ D | f x = v} = {w}` (or `Set.range f` over ℝ), the
# value and the set of points that attain it. The objective is the question's span (`f(x)=e` with `declare:
# functions=f`, or the bare `e`), printed by `lean.span_term`, so one op serves every coefficient and sign pattern
# the template lane needed one signature for. The domain is the question's numbers (`[a,b]`, `(a,b)`, `{a,b,c}`):
# the transcriber leaves those spans as residue, and the numbers read them exactly. The binders follow the
# question's order (STYLE §5.2): the domain first when the question states it first. The point `w` the proof
# needs is the sole point of the guessed set; `sq_nonneg (x - w)` is written `x + c` for w = -c (`lean.minus`,
# lean-recipes F-6).

_X = T.Node("sym", (), "x")
_U_RANGE = ("  intro v1 v2 h\n  obtain rfl := (h _ rfl).1.unique (t _ rfl).1\n"
            "  exact ⟨rfl, (h _ rfl).2.symm.trans (t _ rfl).2⟩")
_U_DOMAIN = ("  intro v1 v2 h\n  obtain rfl := (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1\n"
             "  exact ⟨rfl, (h _ rfl _ rfl).2.symm.trans (t _ rfl _ rfl).2⟩")
_HEAD = {"min": "IsLeast", "max": "IsGreatest"}


def _nodes(node):
    yield node
    for a in node.args:
        if isinstance(a, T.Node):
            yield from _nodes(a)


def _expr(node) -> L.Term:
    """A transcribed expression as Lean text; `\\max(a, b)` as `max a b` (the one node `lean.span_term` has no rule
    for, read here because only the max-affine objective needs it)."""
    if node.kind == "minmax":
        if len(node.args) != 2:
            raise LeanOpError("op_arg_type", f"\\{node.text.lower()} of {len(node.args)} arguments: the op writes two")
        return L.app(node.text.lower(), *(L._node(a, True, "MOD") for a in node.args))
    return L._node(node, True, "MOD")


_EXTREMUM_MODE = {"max": "max", "argmax": "max", "min": "min", "argmin": "min"}


def _objective(span, mode: str | None = None):
    """(Lean term, node) of the objective a span states: `e` of `f(x)=e` (`f` a declared function), `e` of an
    extremum span `\\max e` / `\\min(e)` / `\\arg\\max e` (the transcriber's `Extremum` atom: the extremum of e over the
    domain the question states elsewhere, which the op's other references read), or the span itself; one variable,
    `x`. `mode` (`max`, `min`): the extremum the op states; an extremum span that asks for the other one, or any
    extremum span when the op states none, is refused."""
    if span.kind == "Extremum":
        asked = _EXTREMUM_MODE[span.extremum]
        if mode is None:
            raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} asks for a {asked}imum; the op states no extremum")
        if asked != mode:
            raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} asks for the {asked}imum; the op states the "
                                             f"{mode}imum")
        node = span.parts[0].node
        syms = {n.text for n in _nodes(node) if n.kind == "sym"}
        if syms != {"x"}:
            raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r}: the objective is a function of x alone")
        return _expr(node), node
    node = span._node()
    if node.kind == "rel":
        lhs, rhs = node.args
        if node.text != "=" or lhs.kind != "call" or lhs.args != (_X,):
            raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not `f(x) = e`")
        node = rhs
    syms = {n.text for n in _nodes(node) if n.kind == "sym"}
    if syms != {"x"}:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r}: the objective is a function of x alone")
    return _expr(node), node


def _rat_term(v) -> L.Term:
    """An exact rational as a Lean term with its precedence: `-3 / 2` and `3 / 2` are quotients (`(-3) / 2`), `-3` a
    negation, `3` an atom."""
    return _point_term(_lit(v))


def _point_term(text: str) -> L.Term:
    t = text.strip()
    return L.Term(t, L.MUL if "/" in t else (L.NEG if t.startswith("-") else L.ATOM))


def _term_fraction(t: L.Term) -> Fraction:
    try:
        return Fraction(t.text.replace(" ", ""))
    except ValueError:
        raise LeanOpError("op_value", f"{t.text!r} is not a rational point") from None


def _sole_point(value) -> L.Term:
    """The one point of the guessed argset `{w}` (a lane-typed value: [extremum, set])."""
    s = value[1].text
    if not (s.startswith("{") and s.endswith("}")) or "," in s:
        raise LeanOpError("op_value", f"the set of points {s!r} is not one point")
    return _point_term(s[1:-1])


def _shift(var: L.Term, w: L.Term) -> L.Term:
    """`var - w`, written `var + c` for w = -c and `var` for w = 0 (lean-recipes F-6)."""
    return _plus(var, -_term_fraction(w))


def _domain_first(span, nums) -> bool:
    return nums[0].start < span.start


def _argset_statement(mode, span, fn, dom, value, restrict=None, nums=()):
    """The statement; `dom` None is ℝ (`Set.range f`), else the domain's Lean text; `restrict` a suffix of D
    (`\\ {p}`, `∩ Set.Ici 0`)."""
    head = _HEAD[mode]
    fdef = L.Term(f"f = fun x : ℝ => {fn.text}", L.REL)
    if dom is None:
        b = NO_BINDERS.data("f", "ℝ → ℝ").hyp(fdef)
        parts = (f"{head} (Set.range f) ", L._Hole(1, True), " ∧ {x : ℝ | f x = ", _h(1), "} = ", _h(2))
    else:
        ddef = L.Term(f"D = {dom}", L.REL)
        if _domain_first(span, nums):
            b = NO_BINDERS.data("D", "Set ℝ").hyp(ddef).data("f", "ℝ → ℝ").hyp(fdef)
        else:
            b = NO_BINDERS.data("f", "ℝ → ℝ").hyp(fdef).data("D", "Set ℝ").hyp(ddef)
        s = "D" if restrict is None else f"D {restrict}"
        img = "f '' D" if restrict is None else f"f '' ({s})"
        parts = (f"{head} ({img}) ", L._Hole(1, True), f" ∧ {{x ∈ {s} | f x = ", _h(1), "} = ", _h(2))
    return _statement("value", head, b, parts, list(value), "ℝ ; Set ℝ")


def _interval(kind: str, a, b) -> str:
    return f"Set.{kind} {number_term(a).arg()} {number_term(b).arg()}"


def _finite(nums) -> str:
    return "{" + ", ".join(number_term(n).text for n in nums) + "}"


def _finite_fractions(nums) -> str:
    """`{p₁ / q₁, …}` from the numbers of a list of fractions `p/q`, in pairs."""
    if len(nums) % 2:
        raise LeanOpError("op_arg_type", "a list of fractions gives its numbers in (numerator, denominator) pairs")
    out = []
    for p, q in zip(nums[::2], nums[1::2]):
        if q.negative or q.merged == "0":
            raise LeanOpError("op_arg_type", f"{q.ref} is a denominator: a positive numeral")
        out.append(f"{number_term(p).text} / {q.merged}")
    return "{" + ", ".join(out) + "}"


_INTERVAL_KIND = {"icc": "Icc", "ioo": "Ioo"}
_CLOSE = {"linear": ("linarith", False), "quadratic": ("nlinarith", False), "vertex": ("nlinarith", True)}


# ---------------------------------------------------------------- the extremum the question's data give (W-TR, T-608)
#
# Each optimization op computes the extremum and the set of its points from the objective and the domain the question
# states (exact, sympy, by a route the statement does not take: the candidate points and their values) and refuses a
# guess that states another (`value_disagrees`), so a wrong DSL answer is refused by the op, not left to the kernel.


def _sympy_objective(node):
    sp = __import__("sympy")
    return sp, sp.Symbol("x"), T.value_of(node)


def _at(sp, f, x, p):
    """f at the point p, exact; None where f is undefined (a pole)."""
    v = sp.simplify(f.subs(x, sp.Rational(p.numerator, p.denominator)))
    return None if v.has(sp.zoo, sp.nan, sp.oo, -sp.oo) or not v.is_real else v


def _stationary(sp, f, x) -> list:
    """The real points where f' = 0 (a constant objective is refused: every point attains it)."""
    d = sp.diff(f, x)
    if d.is_zero:
        raise LeanOpError("op_arg_type", f"the objective {f} is constant: every point of the domain attains its extremum")
    return [r for r in sp.solve(sp.Eq(d, 0), x) if r.is_real]


def _guess_argset(value) -> tuple:
    """(extremum, frozenset of points) the guess states: `value` is [extremum, `{w₁, …}`] (hole type `ℝ ; Set ℝ`)."""
    s = value[1].text.strip()
    if not (s.startswith("{") and s.endswith("}")) or not s[1:-1].strip():
        raise LeanOpError("op_value", f"the set of points {s!r} is not a set literal of points")
    return _lit_fraction(value[0]), frozenset(_term_fraction(L.Term(t.strip(), L.ATOM)) for t in s[1:-1].split(","))


def _check_argset(op: str, mode: str, sp, f, x, candidates: list, value, where: str) -> None:
    """Refuse a guess whose extremum or set of points differs from the ones `f` takes on `candidates` (the points
    where the extremum lies: every listed point of a finite domain; the ends and the stationary points inside a closed
    interval; the stationary points over ℝ or inside an open interval). Every candidate is exact; an irrational one
    gives an irrational extremum or point, which no rational guess states."""
    vals = [(c, v) for c, v in candidates if v is not None]
    if not vals:
        raise LeanOpError("value_disagrees", f"{op}: the objective {f} has no value on {where}")
    best = max(v for _, v in vals) if mode == "max" else min(v for _, v in vals)
    points = frozenset(c for c, v in vals if sp.simplify(v - best) == 0)
    got_v, got_pts = _guess_argset(value)
    if sp.simplify(best - sp.Rational(got_v.numerator, got_v.denominator)) != 0 or \
            any(not getattr(c, "is_rational", True) for c in points) or \
            {Fraction(str(c)) if not isinstance(c, Fraction) else c for c in points} != got_pts:
        want = ", ".join(str(c) for c in sorted(points, key=float))
        said = ", ".join(str(p) for p in sorted(got_pts))
        raise LeanOpError("value_disagrees", f"{op}: {f} on {where} has the {mode}imum {best} at {{{want}}}; the guess "
                                             f"states {got_v} at {{{said}}}")


def _check_interval(op: str, mode: str, node, domain: str, a: Fraction | None, b: Fraction | None, value) -> None:
    """`_check_argset` over ℝ (`range`), a closed interval (`icc`) or an open one (`ioo`): the candidates are the
    stationary points inside, and the two ends of a closed interval. Over ℝ or an open interval the extremum must be
    attained: a polynomial of even degree whose leading sign opens toward it, or an open interval whose two ends give
    values strictly past it."""
    sp, x, f = _sympy_objective(node)
    stat = _stationary(sp, f, x)
    if domain == "range":
        poly = sp.Poly(f, x)
        lead = poly.LC()
        if poly.degree() % 2 or (lead < 0 if mode == "min" else lead > 0):
            raise LeanOpError("value_disagrees", f"{op}: {f} has no {mode}imum over ℝ")
        inside, where = stat, "ℝ"
    else:
        lo, hi = sp.Rational(a.numerator, a.denominator), sp.Rational(b.numerator, b.denominator)
        if domain == "icc":
            inside = [r for r in stat if lo <= r <= hi] + [lo, hi]
            where = f"[{a}, {b}]"
        else:
            inside = [r for r in stat if lo < r < hi]
            where = f"({a}, {b})"
    cands = [(r if not r.is_Rational else Fraction(int(r.p), int(r.q)), sp.simplify(f.subs(x, r))) for r in inside]
    if domain == "ioo":
        ends = [sp.simplify(f.subs(x, e)) for e in (lo, hi)]
        best = max((v for _, v in cands), default=None) if mode == "max" else min((v for _, v in cands), default=None)
        if best is None or any((e >= best) if mode == "max" else (e <= best) for e in ends):
            raise LeanOpError("value_disagrees", f"{op}: {f} attains no {mode}imum on {where}")
    _check_argset(op, mode, sp, f, x, cands, value, where)


def _register_argset(mode: str, domain: str, close: str) -> None:
    """`<close>_<mode>_<domain>`: the extremum and its point by one bound tactic (recipe `extremum_argset`):
    `linear` (linarith), `quadratic` (nlinarith), `vertex` (nlinarith with the square at the point)."""
    name = f"{close}_{mode}_{domain}"
    params = ("m",) if domain == "range" else ("m", "n", "n")
    where = "over ℝ" if domain == "range" else f"over Set.{_INTERVAL_KIND[domain]} a b"
    tactic, hint = _CLOSE[close]

    @_lean_op(name, params, LANE_TYPED, "ℝ ; Set ℝ",
              f"the {mode}imum of a {close} objective {where} and the set of its points, `{_HEAD[mode]}` of the image "
              f"and the argset, closed by {tactic}{' with the square at the point' if hint else ''} (question words: "
              f"{'find the ' + mode + 'imum of f'}); refs: f" + ("" if domain == "range" else ", a, b"))
    def build(args, value):
        span = args[0]
        fn, node = _objective(span, mode)
        w = _sole_point(value)
        ends = (None, None) if domain == "range" else tuple(_frac(r) for r in args[1:])
        _check_interval(name, mode, node, domain, *ends, value)
        if domain == "range":
            st = _argset_statement(mode, span, fn, None, value)
            defs, dom_name, u = 1, "range", _U_RANGE
        else:
            dom = _interval(_INTERVAL_KIND[domain], args[1], args[2])
            st = _argset_statement(mode, span, fn, dom, value, nums=args[1:])
            defs, dom_name, u = 2, _INTERVAL_KIND[domain], _U_DOMAIN
        hints = [_shift(L.ident("x"), w)] if hint else []
        proof = L.recipe("extremum_argset", defs=defs, witness=w, domain=dom_name, close=tactic, hints=hints)
        return LeanBuilt(st, tuple(proof), uniqueness_proof=u)


# The combinations the family files use (a lane's why-raw may name one that waits for a transcriber reading).
for _mode, _domain, _close_name in (("min", "icc", "linear"), ("max", "icc", "linear"),
                                    ("min", "icc", "quadratic"), ("max", "icc", "quadratic"),
                                    ("min", "range", "vertex"), ("max", "range", "vertex"),
                                    ("max", "icc", "vertex"), ("max", "ioo", "vertex")):
    _register_argset(_mode, _domain, _close_name)


def _pole(node) -> L.Term:
    """The one real zero of the objective's denominator (the point the domain must drop)."""
    sp = __import__("sympy")
    x = sp.Symbol("x")
    den = sp.denom(sp.together(T.value_of(node)))
    roots = sp.solve(sp.Eq(den, 0), x)
    if len(roots) != 1 or not roots[0].is_Rational:
        raise LeanOpError("op_arg_type", f"the objective's denominator {den} has {len(roots)} rational zero(s), not one")
    return _rat_term(Fraction(int(roots[0].p), int(roots[0].q)))


def _check_finite(op: str, mode: str, node, points: list, kind: str, value) -> None:
    """`_check_argset` over a listed finite domain. `punctured` drops the objective's pole, `nonneg` the points where
    √x is undefined; in a plain or fraction domain an undefined point is refused (Lean's `1 / 0 = 0` would give the
    statement a value the objective does not have there)."""
    sp, x, f = _sympy_objective(node)
    cands = [(p, _at(sp, f, x, p)) for p in points]
    if kind in ("plain", "fractions") and any(v is None for _, v in cands):
        bad = [str(p) for p, v in cands if v is None]
        raise LeanOpError("op_arg_type", f"{op}: the objective {f} is undefined at {', '.join(bad)} of the domain")
    _check_argset(op, mode, sp, f, x, cands, value, "{" + ", ".join(str(p) for p in points) + "}")


def _register_finite(mode: str, kind: str) -> None:
    """`finite_<mode>[_<kind>]`: the extremum over a listed finite domain, one case per point (recipe
    `extremum_argset_finite`); `fractions` lists `p/q` points, `punctured` drops the pole of the objective,
    `nonneg` keeps the points where √x is defined."""
    name = f"finite_{mode}" + ("" if kind == "plain" else f"_{kind}")
    what = {"plain": "a listed finite domain", "fractions": "a listed finite domain of fractions p/q",
            "punctured": "a listed finite domain without the objective's pole, `D \\ {p}`",
            "nonneg": "the points of a listed finite domain where √x is defined, `D ∩ Set.Ici 0`"}[kind]

    @_lean_op(name, ("m", "n+"), LANE_TYPED, "ℝ ; Set ℝ",
              f"the {mode}imum over {what} and its point, each listed point a case decided by norm_num (question "
              f"words: enumerate f on D, {mode}imize f over D); refs: f, the domain's numbers")
    def build(args, value):
        span, nums = args[0], list(args[1:])
        fn, node = _objective(span, mode)
        dom = _finite_fractions(nums) if kind == "fractions" else _finite(nums)
        size = len(nums) // 2 if kind == "fractions" else len(nums)
        points = ([_frac(p) / _frac(q) for p, q in zip(nums[::2], nums[1::2])] if kind == "fractions"
                  else [_frac(n) for n in nums])
        _check_finite(name, mode, node, points, kind, value)
        restrict = None
        if kind == "punctured":
            restrict = "\\ {" + _pole(node).text + "}"
        elif kind == "nonneg":
            if not any(n.kind == "sqrt" for n in _nodes(node)):
                raise LeanOpError("op_arg_type", "the objective has no √x: nothing restricts the domain")
            restrict = "∩ Set.Ici 0"
        st = _argset_statement(mode, span, fn, dom, value, restrict, nums)
        proof = L.recipe("extremum_argset_finite", defs=2, witness=_sole_point(value), size=size,
                         punctured=restrict is not None)
        return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_DOMAIN)


for _mode, _kind in (("max", "plain"), ("min", "fractions"), ("min", "punctured"), ("min", "nonneg")):
    _register_finite(_mode, _kind)


@_lean_op("finite_max_tie", ("m", "n", "n", "n"), LANE_TYPED, "ℝ ; Set ℝ",
          "the maximum of an even objective over `{-a, 0, a}`, attained at two points: one case per listed point, "
          "each decided by norm_num (question words: find all maximizers of f on D); refs: f, the domain's numbers")
def _finite_max_tie(args, value):
    span, nums = args[0], list(args[1:])
    fn, node = _objective(span, "max")
    _check_finite("finite_max_tie", "max", node, [_frac(n) for n in nums], "plain", value)
    st = _argset_statement("max", span, fn, _finite(nums), value, nums=nums)
    w = max((number_term(n).text for n in nums), key=lambda t: Fraction(t))
    proof = ("subst h1 h2", f"refine ⟨⟨⟨{w}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
             "· rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num", "· ext x", "  constructor",
             "  · rintro ⟨rfl | rfl | rfl, h3⟩ <;> norm_num at *", "  · rintro (rfl | rfl) <;> norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_DOMAIN)


def _abs_arg(node) -> L.Term:
    found = [n for n in _nodes(node) if n.kind == "abs"]
    if len(found) != 1:
        raise LeanOpError("op_arg_type", f"the objective has {len(found)} absolute values: the op reads one")
    return L._node(found[0].args[0], True, "MOD")


@_lean_op("abs_min_range", ("m",), LANE_TYPED, "ℝ ; Set ℝ",
          "the minimum over ℝ of `c|x - s| + d` and its point: the bound from `|·| ≥ 0`, the point from the two "
          "cases of the absolute value (question words: minimize f using subgradients); refs: f")
def _abs_min_range(args, value):
    span = args[0]
    fn, node = _objective(span, "min")
    a = _abs_arg(node).arg()
    st = _argset_statement("min", span, fn, None, value)
    proof = ("subst h1", f"refine ⟨⟨⟨{_sole_point(value).text}, by norm_num⟩, ?_⟩, ?_⟩", "· rintro _ ⟨x, rfl⟩",
             f"  nlinarith [abs_nonneg {a}]", "· ext x", "  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]",
             "  constructor", "  · intro h2", f"    rcases abs_cases {a} with ⟨h3, h4⟩ | ⟨h3, h4⟩ <;> linarith",
             "  · rintro rfl", "    norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_RANGE)


@_lean_op("abs_min_icc", ("m", "n", "n"), LANE_TYPED, "ℝ ; Set ℝ",
          "the minimum of `c|x - s|` over `[a, b]` and its point, both from the two cases of the absolute value "
          "(question words: minimize f on [a, b], convexity and subgradients); refs: f, a, b")
def _abs_min_icc(args, value):
    span = args[0]
    fn, node = _objective(span, "min")
    a = _abs_arg(node).arg()
    st = _argset_statement("min", span, fn, _interval("Icc", args[1], args[2]), value, nums=args[1:])
    proof = ("subst h1 h2", f"refine ⟨⟨⟨{_sole_point(value).text}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
             "· rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩", f"  rcases abs_cases {a} with ⟨h5, h6⟩ | ⟨h5, h6⟩ <;> linarith",
             "· ext x", "  simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]", "  constructor",
             "  · rintro ⟨⟨h5, h6⟩, h7⟩", f"    rcases abs_cases {a} with ⟨h8, h9⟩ | ⟨h8, h9⟩ <;> linarith",
             "  · rintro rfl", "    norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_DOMAIN)


@_lean_op("max_affine_min_range", ("m",), LANE_TYPED, "ℝ ; Set ℝ",
          "the minimum over ℝ of `max (x + p) (-x + q)` and its point: the bound from both pieces, the point from "
          "the two orders of the pieces (question words: max-affine subgradient gate); refs: f")
def _max_affine_min_range(args, value):
    span = args[0]
    fn, node = _objective(span, "min")
    if node.kind != "minmax" or node.text != "Max":
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not `\\max(a, b)`")
    a, b = (L._node(x, True, "MOD").arg() for x in node.args)
    st = _argset_statement("min", span, fn, None, value)
    proof = ("subst h1", f"refine ⟨⟨⟨{_sole_point(value).text}, by norm_num⟩, ?_⟩, ?_⟩", "· rintro _ ⟨x, rfl⟩",
             f"  linarith [le_max_left {a} {b}, le_max_right {a} {b}]", "· ext x",
             "  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "  constructor", "  · intro h2",
             f"    rcases le_total {a} {b} with h3 | h3", "    · rw [max_eq_right h3] at h2", "      linarith",
             "    · rw [max_eq_left h3] at h2", "      linarith", "  · rintro rfl", "    norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_RANGE)


def _power_base(node, k: int):
    """The base node of the one `(·)^k` term of the objective."""
    found = [n for n in _nodes(node) if n.kind == "pow" and n.args[1] == T.Node("int", (), str(k))]
    if len(found) != 1:
        raise LeanOpError("op_arg_type", f"the objective has {len(found)} terms `(·)^{k}`: the op reads one")
    return found[0].args[0]


def _monic_shift(base) -> L.Term:
    """The base `x - s` of the question (`x - -1`, `x+2`) as a Mathlib user writes it in a proof: `x + 1`, `x + 2`
    (lean-recipes F-6). The statement keeps the question's form; nlinarith normalizes both."""
    sp = __import__("sympy")
    x = sp.Symbol("x")
    poly = sp.Poly(sp.expand(T.value_of(base)), x)
    if poly.degree() != 1 or poly.LC() != 1:
        raise LeanOpError("op_arg_type", f"the base {base.text!r} is not x - s")
    c = poly.nth(0)
    return _plus(L.Term("x", L.ATOM), Fraction(int(c.p), int(c.q)))


@_lean_op("quartic_max_icc", ("m", "n", "n"), LANE_TYPED, "ℝ ; Set ℝ",
          "the maximum of `-(x - s)^4 + d` over `[a, b]` and its point: the bound from the square of the square, "
          "the point from `(x - s)^4 = 0` (question words: maximize f on [a, b], repeated critical point); refs: f, "
          "a, b")
def _quartic_max_icc(args, value):
    span = args[0]
    fn, node = _objective(span, "max")
    base_node = _power_base(node, 4)
    base = L._node(base_node, True, "MOD")
    sq = L.binop(_monic_shift(base_node), "^", L.Term("2", L.ATOM))
    st = _argset_statement("max", span, fn, _interval("Icc", args[1], args[2]), value, nums=args[1:])
    proof = ("subst h1 h2", f"refine ⟨⟨⟨{_sole_point(value).text}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
             "· rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩", f"  nlinarith [sq_nonneg {sq.arg()}]", "· ext x",
             "  simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]", "  constructor",
             "  · rintro ⟨⟨h5, h6⟩, h7⟩", f"    have h8 : {L.binop(base, '^', L.Term('4', L.ATOM)).text} = 0 := by linarith",
             "    linarith [pow_eq_zero_iff four_ne_zero |>.1 h8]", "  · rintro rfl", "    norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_DOMAIN)


def _cubic_p(node) -> Fraction:
    """p of the objective `x^3 - p x` (p > 0)."""
    sp = __import__("sympy")
    x = sp.Symbol("x")
    poly = sp.Poly(sp.expand(T.value_of(node)), x)
    c = poly.all_coeffs()
    if len(c) != 4 or c[0] != 1 or c[1] != 0 or c[3] != 0 or not c[2] < 0:
        raise LeanOpError("op_arg_type", f"the objective {poly.as_expr()} is not x^3 - p*x with p > 0")
    return Fraction(int(-c[2].p), int(c[2].q))


def _plus(a: L.Term, c: Fraction, mono: L.Term | None = None) -> L.Term:
    """`a + c·mono` (`mono` None: the constant c), written `a - |c|·mono` for c < 0, `a + mono` for c = 1, and `a`
    for c = 0."""
    if c == 0:
        return a
    mag = abs(c)
    t = _rat_term(mag) if mono is None else (mono if mag == 1 else L.binop(_rat_term(mag), "*", mono))
    return L.binop(a, "-" if c < 0 else "+", t)


def _lit_fraction(lit) -> Fraction:
    try:
        return Fraction(lit.text.replace(" ", ""))
    except ValueError:
        raise LeanOpError("op_value", f"{lit.text!r} is not a rational value") from None


def _register_cubic(mode: str) -> None:
    @_lean_op(f"cubic_{mode}_icc", ("m", "n", "n"), LANE_TYPED, "ℝ ; Set ℝ",
              f"the {mode}imum of `x^3 - p x` over `[a, b]` and its points: `f x - v` factors as `(x - r)(x^2 + r x + "
              f"r^2 - p)` at the boundary or stationary candidate r (question words: boundary and stationary "
              f"candidates for f on [a, b]); refs: f, a, b")
    def build(args, value):
        span = args[0]
        fn, node = _objective(span, mode)
        p = _cubic_p(node)
        a, b = (Fraction(number_term(n).text) for n in args[1:])
        v = _lit_fraction(value[0])
        tie = 27 * v * v == 4 * p ** 3 and (v < 0 if mode == "min" else v > 0)
        end = a if mode == "min" else b
        r = 3 * v / p if tie else end  # the double root of f x - v at a stationary tie, else the endpoint
        w = -3 * v / (2 * p) if tie else end  # the point the refine names: the other root, or the endpoint
        st = _argset_statement(mode, span, fn, _interval("Icc", args[1], args[2]), value, nums=args[1:])
        x = L.ident("x")
        sq = L.binop(x, "^", L.Term("2", L.ATOM))
        factor = _shift(x, _rat_term(r))
        gap = factor if mode == "min" else L.minus(_rat_term(r), x)
        half = _shift(x, _rat_term(-r / 2))
        quad = _plus(_plus(sq, r, x), r * r - p)
        proof = ("subst h1 h2", f"refine ⟨⟨⟨{_rat_term(w).text}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩",
                 "· rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩",
                 f"  nlinarith [mul_nonneg (by linarith : (0 : ℝ) ≤ {gap.text}) (sq_nonneg {half.arg()})]", "· ext x",
                 "  simp only [Set.mem_setOf_eq, Set.mem_Icc]", "  constructor", "  · rintro ⟨⟨h5, h6⟩, h7⟩",
                 f"    have h8 : {factor.arg()} * {quad.arg()} = 0 := by linear_combination h7",
                 "    rcases mul_eq_zero.1 h8 with h9 | h9",
                 f"    · obtain rfl : x = {_rat_term(r).text} := by linarith", "      norm_num at *",
                 f"    · obtain rfl : x = {_rat_term(w).text} := by nlinarith [sq_nonneg {half.arg()}]",
                 "      norm_num", "  · rintro (rfl | rfl)", "    all_goals norm_num")
        return LeanBuilt(st, proof, uniqueness_proof=_U_DOMAIN)


_register_cubic("min")
_register_cubic("max")


@_lean_op("linear_sup_ioo", ("m", "n", "n"), LANE_TYPED, "ℝ",
          "the supremum of an increasing linear objective over an open interval `(a, b)`, not attained: the image is "
          "an open interval and `isLUB_Ioo` (question words: maximize f on (a, b), sup, no max); refs: f, a, b")
def _linear_sup_ioo(args, value):
    span = args[0]
    fn, _ = _objective(span, "max")
    b = (NO_BINDERS.data("f", "ℝ → ℝ").hyp(L.Term(f"f = fun x : ℝ => {fn.text}", L.REL)).data("D", "Set ℝ")
         .hyp(L.Term(f"D = {_interval('Ioo', args[1], args[2])}", L.REL)))
    st = _statement("value", "IsLUB", b, ("IsLUB (f '' D) ", L._Hole(1, True), " ∧ ", _h(1), " ∉ f '' D"),
                    _one(value), "ℝ")
    proof = ("subst h1 h2", "norm_num [Set.image_mul_left_Ioo]", "exact isLUB_Ioo (by norm_num)")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1")


# ---------------------------------------------------------------- band 66.5: Euclidean projection onto a set (value)
#
# `{p ∈ D | ∀ q ∈ D, ‖z - p‖² ≤ ‖z - q‖²} = {π}`: the nearest points of D form the one point π. The data are the
# question's numbers (z, then the set's numbers); π is computed from them exactly (a clamp, the hyperplane formula,
# the midpoint), the way the template lane's `{= e}` slots did, and compared with the guess by the kernel.

_NEAREST = ("{p ∈ D | ∀ q ∈ D, (z.1 - p.1) ^ 2 + (z.2 - p.2) ^ 2 ≤ (z.1 - q.1) ^ 2 + (z.2 - q.2) ^ 2} = {", None, "}")
_U_PROJ = "  intro v1 h\n  exact Set.singleton_eq_singleton_iff.1 ((h _ rfl _ rfl).symm.trans (t _ rfl _ rfl))"


def _projection_statement(z, dom: str, value) -> object:
    b = (NO_BINDERS.data("z", "ℝ × ℝ").hyp(L.Term(f"z = ({_s(z[0])}, {_s(z[1])})", L.REL)).data("D", "Set (ℝ × ℝ)")
         .hyp(L.Term(f"D = {dom}", L.REL)))
    return _statement("value", "singleton", b, (_NEAREST[0], L._Hole(1, True), _NEAREST[2]), _one(value), "ℝ × ℝ")


def _frac(ref) -> Fraction:
    return Fraction(number_term(ref).text)


@_lean_op("box_projection", ("n",) * 6, "tuple", "ℝ × ℝ",
          "the projection of z onto the box `[a, b] ×ˢ [c, d]`: each coordinate clamped, every other point of the box "
          "farther (question words: project z onto the box); refs: z₁, z₂, a, b, c, d")
def _box_projection(args, value):
    z1, z2, a, b, c, d = (_frac(r) for r in args)
    dom = f"{_interval('Icc', args[2], args[3])} ×ˢ {_interval('Icc', args[4], args[5])}"
    st = _projection_statement(args[:2], dom, value)
    w1, w2 = min(max(z1, a), b), min(max(z2, c), d)
    proof = ("subst h1 h2", "ext ⟨p1, p2⟩",
             "simp only [Set.mem_setOf_eq, Set.mem_prod, Set.mem_Icc, Set.mem_singleton_iff, Prod.mk.injEq, "
             "Prod.forall]", "constructor", "· rintro ⟨⟨⟨h3, h4⟩, h5, h6⟩, h7⟩",
             f"  have h8 := h7 {_rat_term(w1).arg()} p2 ⟨⟨by norm_num, by norm_num⟩, h5, h6⟩",
             f"  have h9 := h7 p1 {_rat_term(w2).arg()} ⟨⟨h3, h4⟩, by norm_num, by norm_num⟩", "  constructor",
             "  · nlinarith", "  · nlinarith", "· rintro ⟨rfl, rfl⟩",
             "  refine ⟨⟨⟨by norm_num, by norm_num⟩, by norm_num, by norm_num⟩, ?_⟩", "  rintro q1 q2 ⟨⟨h10, h11⟩, h12, h13⟩",
             "  nlinarith")
    return LeanBuilt(st, proof, uniqueness_proof=_U_PROJ)


def _register_hyperplane(shape: str) -> None:
    """`ax + by = c` with a and b written (`ab`), b = 1 unwritten (`a`), a = 1 unwritten (`b`), or both (`unit`)."""
    refs = {"ab": "a, b, c", "a": "a, c", "b": "b, c", "unit": "c"}[shape]
    count = 2 + len(refs.split(", "))

    @_lean_op(f"hyperplane_projection_{shape}", ("n",) * count, "tuple", "ℝ × ℝ",
              "the projection of z onto the line `a x + b y = c`: `z - ((a z₁ + b z₂ - c)/(a² + b²))·(a, b)`, every other "
              f"point of the line farther (question words: project z onto the hyperplane); refs: z₁, z₂, {refs}")
    def build(args, value):
        nums = list(args[2:])
        slots = {"ab": (0, 1, 2), "a": (0, None, 1), "b": (None, 0, 1), "unit": (None, None, 0)}[shape]
        terms = [None if i is None else nums[i] for i in slots]
        a = _frac(terms[0]) if terms[0] is not None else Fraction(1)
        bb = _frac(terms[1]) if terms[1] is not None else Fraction(1)
        c = _frac(terms[2])
        z1, z2 = _frac(args[0]), _frac(args[1])
        xa = L.binop(number_term(terms[0]), "*", L.ident("x")) if terms[0] is not None else L.ident("x")
        yb = L.binop(number_term(terms[1]), "*", L.ident("y")) if terms[1] is not None else L.ident("y")
        line = L.binop(L.binop(xa, "+", yb), "=", number_term(terms[2]))
        st = _projection_statement(args[:2], f"{{(x, y) : ℝ × ℝ | {line.text}}}", value)
        k = (a * z1 + bb * z2 - c) / (a * a + bb * bb)
        w1, w2 = z1 - a * k, z2 - bb * k
        hp = (f"sq_nonneg {_shift(L.ident('p1'), _rat_term(w1)).arg()}, "
              f"sq_nonneg {_shift(L.ident('p2'), _rat_term(w2)).arg()}")
        hq = (f"sq_nonneg {_shift(L.ident('q1'), _rat_term(w1)).arg()}, "
              f"sq_nonneg {_shift(L.ident('q2'), _rat_term(w2)).arg()}")
        proof = ("subst h1 h2", "ext ⟨p1, p2⟩",
                 "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq, Prod.forall]", "constructor",
                 "· rintro ⟨h3, h4⟩", f"  have h5 := h4 {_rat_term(w1).arg()} {_rat_term(w2).arg()} (by norm_num)",
                 "  constructor", f"  · nlinarith [{hp}]", f"  · nlinarith [{hp}]", "· rintro ⟨rfl, rfl⟩",
                 "  refine ⟨by norm_num, ?_⟩", "  rintro q1 q2 h6", f"  nlinarith [{hq}]")
        return LeanBuilt(st, proof, uniqueness_proof=_U_PROJ)


for _shape in ("ab", "a", "b", "unit"):
    _register_hyperplane(_shape)


@_lean_op("diagonal_projection", ("n", "n"), "tuple", "ℝ × ℝ",
          "the projection of z onto the diagonal `x = y`: the midpoint `((z₁ + z₂)/2, (z₁ + z₂)/2)`, every other point "
          "of the diagonal farther (question words: project z onto the line x = y); refs: z₁, z₂")
def _diagonal_projection(args, value):
    st = _projection_statement(args, "{(x, y) : ℝ × ℝ | x = y}", value)
    w = (_frac(args[0]) + _frac(args[1])) / 2
    proof = ("subst h1 h2", "ext ⟨p1, p2⟩", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq, Prod.forall]",
             "constructor", "· rintro ⟨rfl, h4⟩", f"  have h5 := h4 {_rat_term(w).arg()} {_rat_term(w).arg()} rfl",
             "  constructor", f"  · nlinarith [sq_nonneg {_shift(L.ident('p1'), _rat_term(w)).arg()}]",
             f"  · nlinarith [sq_nonneg {_shift(L.ident('p1'), _rat_term(w)).arg()}]", "· rintro ⟨rfl, rfl⟩",
             "  refine ⟨rfl, ?_⟩", "  rintro q1 q2 rfl", f"  nlinarith [sq_nonneg {_shift(L.ident('q1'), _rat_term(w)).arg()}]")
    return LeanBuilt(st, proof, uniqueness_proof=_U_PROJ)
