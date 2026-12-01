"""Lean ops of the rounded-closure stages 41.1-45.6 (Spec 03, W-RC41).

Bands 41-45 are the `rounded_closure` six-packs (`generators/rounded_closure_bandc.py`): finite maps, Catalan
models, recurrences and inequality gaps. Their questions write the data in prose (`f=[2,3,1,0,4] on \\{0..4\\}`,
`a=3, b=2`, `p=a+b=−4`) and no `$...$` span, so every op here reads question numbers (`nN`) and structures
(`dN`), checks that each number sits where the stage's object writes it (`op_arg_type` otherwise), computes the
answer and refuses a guess that names another (`value_disagrees`, `verdict_disagrees`). A false statement never
reaches the kernel.

| op | stage | statement |
|---|---|---|
| `inverse_or_collision` | 41.1 | `Function.Bijective f ∧ ∀ i, f i = k ↔ i.val = ?1`, or `¬ Function.Injective f` and the one colliding pair |
| `string_count` | 41.3 | `Fintype.card (Fin L → Fin a)`: every string of length L over a letters |
| `adjacent_distinct_strings` | 41.3 | the strings whose adjacent letters differ, a `Finset.filter` decided by the kernel |
| `dyck_word_count_sum` | 41.6 | `Fintype.card {p : DyckWord // p.semilength = a + b + 1}` (the 15.13 form, F-8) |
| `incidence_ones_count` | 42.1 | the ones of every 0/1 matrix with the stated row sums |
| `least_at_least_average` | 42.5 | `IsLeast {x ∈ S \\| Σ / n ≤ x}` over the listed values |
| `recurrence_term` | 43.2 | `a k` for every sequence with `a 0`, `a 1` and `a n = a (n − 1) + a (n − 2)` |
| `catalan_ballot` | 43.3 | `C(2n, n) − C(2n, n + 1) = catalan n ∧ catalan n = ?1` |
| `dyck_word_count_recurrence` | 43.6 | `Fintype.card {p : DyckWord // p.semilength = a 5}` for every such sequence |
| `largest_normalized_share` | 44.1 | `IsGreatest {v : ℚ \\| ∃ i, v = w i / ∑ j, w j}` |
| `sum_square_amgm_gap` | 44.2 | `(a + b) ^ 2 - 4 * a * b = ?1` at the stated a, b |
| `engel_gap` | 44.3 | `a ^ 2 / x + b ^ 2 / y - (a + b) ^ 2 / (x + y) = ?1` at the stated values |
| `jensen_square_gap` | 44.4 | `(f a + f b) / 2 - f ((a + b) / 2) = ?1` for `f t = t ^ 2` |
| `scaled_inequality` | 44.5 | `a * m = ?1 ∧ b * m = ?2 ∧ ?1 < ?2` (m > 0) or `… ∧ ?1 > ?2` (m < 0) |
| `fixed_sum_square_min` | 45.1 | `IsLeast {v : ℝ \\| ∃ a b : ℝ, a + b = s ∧ v = a ^ 2 + b ^ 2}` (the `sum_squares_min` form) |
| `smoothing_square_drop` | 45.3 | `x ^ 2 + y ^ 2 - (m ^ 2 + m ^ 2) = ?1` for the stated pairs |
| `paired_dot_products` | 45.5 | `∑ i, a i * b i = ?1 ∧ ∑ i, a i * b (Fin.rev i) = ?2` |
| `sum_product_square_gap` | 45.6 | `a ^ 2 + b ^ 2 - 2 * a * b = ?1` given `a + b = s` and `a * b = p` |

Reused, not redefined (STYLE §5.6, one op per concept): 42.3 `pigeonhole_guaranteed_load` and 42.6
`triangle_free_max_edges` (`lean_counting.py`), 45.2 `sum_product_square_sum` (`lean_meta.py`). The Python
lanes of these bands are in `ops/closure_a.py`.
"""
from __future__ import annotations

import math
from fractions import Fraction

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops.lean import (
    ADD,
    ATOM,
    LANE_TYPED,
    MUL,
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
    extremum_set,
    is_least,
    recipe,
    structure_terms,
)
from olympiad_data.tool_records.ops.lean_proof import check_decided, signed_ints

_U_EQ = "  intro v1 h\n  exact h.symm.trans t"
_U_SECOND = "  intro v1 h\n  exact h.2.symm.trans t.2"
_U_PAIR = "  intro v1 v2 h\n  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1⟩"


# ---------------------------------------------------------------- shared checks

def _disagree(op: str, want, got) -> None:
    """Refuse a guess that is not the value the question's references give."""
    if want != got:
        raise LeanOpError("value_disagrees", f"{op}: the question gives {want}; the guess is {got}")


def _lit_text(v) -> str:
    return v.text if isinstance(v, Lit) else str(v)


def _guess(op: str, value, count: int) -> list:
    """The rationals a lane-typed guess writes in its `count` holes (`Lit` texts `3`, `-7`, `1 / 4`, `-9 / 2`)."""
    vals = _one(value)
    if len(vals) != count:
        raise LeanOpError("op_typing", f"{op} takes {count} hole(s), got {len(vals)}")
    out = []
    for v in vals:
        text = _lit_text(v).replace(" ", "").replace("(", "").replace(")", "")
        try:
            out.append(Fraction(text))
        except ValueError:
            raise LeanOpError("op_value", f"{op}: the hole {text!r} is not a rational literal") from None
    return out


def _expect(op: str, got: list, want: list, what: str) -> None:
    """Every number the op reads at a fixed place of the stage's object is the one that object writes there."""
    if got != want:
        raise LeanOpError("op_arg_type", f"{op}: the numbers {got} are not {what} ({want})")


def _ints(op: str, atom, carrier: str) -> list:
    """The integers of a flat question structure (`dN`), in question order."""
    return [int(t.text) for t in structure_terms(atom, carrier)]


def _vector(xs: list) -> str:
    """`![a, b, c]`, each entry as the question writes it (a negative entry needs no parentheses in a list)."""
    return "![" + ", ".join(str(x) for x in xs) + "]"


def _lit(x) -> str:
    """A rational as a Lean term in operand position: `7`, `-7`, `7 / 2`, `-7 / 2`."""
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator} / {x.denominator}"


def _arg(n: int) -> str:
    """An integer in argument or operand position after an operator: `(-3)` or `3` (STYLE §5.2)."""
    return f"({n})" if n < 0 else str(n)


def _catalan(n: int) -> int:
    return math.comb(2 * n, n) // (n + 1)


# ---------------------------------------------------------------- 41.1: the inverse at the query, or a collision

_INVERSE, _COLLISION = "$0", "not_bijection@$0,$1"


def _map_binders(n: int, images: list):
    return NO_BINDERS.data("f", f"Fin {n} → Fin {n}").hyp(Term(f"f = {_vector(images)}", REL))


# The one colliding pair of a table on {0..n−1} is one concept with one statement form (STYLE §5.6), shared by 41.1
# here and 46.3 (`injective_or_collision`, lean_closure_b.py): the pair i < j is stated as
# `∀ i j : Fin n, i < j → (f i = f j ↔ i.val = ?1 ∧ j.val = ?2)` after the claim that the outcome negates.

def _one_collision(op: str, images: list):
    """The one pair (i, j), i < j, with f i = f j, or None when the values are distinct. A table with two or more
    colliding pairs has no one witness and is refused."""
    pairs = [(i, j) for i in range(len(images)) for j in range(i + 1, len(images)) if images[i] == images[j]]
    if len(pairs) > 1:
        raise LeanOpError("op_arg_type", f"{op}: the table {images} has {len(pairs)} colliding pairs; the witness "
                                         "is not one pair")
    return pairs[0] if pairs else None


def _collision_parts(claim: str, n: int) -> tuple:
    """The statement pieces of the collision outcome: `claim`, then the witness clause with the holes i and j."""
    return (f"{claim}∀ i j : Fin {n}, i < j → (f i = f j ↔ i.val = ", _h(1), " ∧ j.val = ", _h(2), ")")


def _collision_u(i: int, j: int) -> str:
    """`u` of the collision outcome: the witness clause at (i, j) reads both holes off `h` and `t`."""
    return (f"  intro v1 v2 h\n  have h2 := ((h _ rfl).2 {i} {j} (by decide +kernel)).1 "
            f"(((t _ rfl).2 {i} {j} (by decide +kernel)).2 ⟨rfl, rfl⟩)\n"
            "  exact ⟨h2.1.symm.trans rfl, h2.2.symm.trans rfl⟩")


@_lean_op("inverse_or_collision", ("d", "n"), LANE_TYPED, "ℕ",
          "a table f on {0..n−1} is a bijection exactly when its values are distinct (`decide` over `Fin n`): then "
          "f⁻¹(k) is the one input that reaches k, stated as `∀ i, f i = k ↔ i.val = v`; else no such v exists "
          "(the negation of that statement, refuted by `decide` on injectivity) and the one pair i < j with "
          "f i = f j is the collision witness (question words: return f⁻¹ at the query, or a collision witness); "
          "refs: the table f, the query k", kind="verdict")
def _inverse_or_collision(args, outcome, value):
    op = "inverse_or_collision"
    images = _ints(op, args[0], "ℕ")
    (k,) = signed_ints(op, [args[1]])
    n = len(images)
    if any(not 0 <= x < n for x in images) or not 0 <= k < n:
        raise LeanOpError("op_arg_type", f"{op}: the table {images} or the query {k} leaves {{0..{n - 1}}}")
    pair = _one_collision(op, images)
    check_decided(op, outcome, _COLLISION if pair else _INVERSE, (_INVERSE, _COLLISION),
                  f"{len(set(images))} distinct values on {n} inputs")
    b = _map_binders(n, images)

    at_k = f"Function.Bijective f ∧ ∀ i : Fin {n}, f i = {k} ↔ i.val = "

    def inverse(vals):
        return _statement("value", "eqs", b, (at_k, _h(1)), vals, "ℕ")

    def collision(vals):
        # the query reaches the statement: no inverse value exists at k (the inverse outcome, negated), then the pair
        return _statement("value", "eqs", b, _collision_parts(f"¬ (∃ v : ℕ, {at_k}v) ∧ ", n), vals, "ℕ ; ℕ")

    if outcome == _INVERSE:
        pre = images.index(k)
        _disagree(op, [Fraction(pre)], _guess(op, value, 1))
        u = (f"  intro v1 h\n  have h2 := ((h _ rfl).2 {pre}).1 (((t _ rfl).2 {pre}).2 rfl)\n"
             "  exact h2.symm.trans rfl")
        refute = ("rintro ⟨v1, v2, h2⟩", f"exact (h2 _ rfl).1 ⟨{pre}, t _ rfl⟩")
        return LeanBuilt(inverse(value), ("subst h1", "decide +kernel"), uniqueness_proof=u,
                         others=((_COLLISION, collision([Lit("0"), Lit("0")])),), refutes=((_COLLISION, refute),))
    i, j = pair
    _disagree(op, [Fraction(i), Fraction(j)], _guess(op, value, 2))
    u = _collision_u(i, j)
    refute = ("rintro ⟨v1, h2⟩", "exact (t _ rfl).1 ⟨v1, h2 _ rfl⟩")
    proof = ("subst h1", "refine ⟨?_, by decide +kernel⟩", "rintro ⟨-, h2, -⟩", "exact absurd h2.1 (by decide +kernel)")
    return LeanBuilt(collision(value), proof, uniqueness_proof=u,
                     others=((_INVERSE, inverse([Lit("0")])),), refutes=((_INVERSE, refute),))


# ---------------------------------------------------------------- 41.3: strings over an alphabet

def _alphabet(op: str, args) -> tuple:
    a, length = signed_ints(op, args)
    if a < 1 or length < 1:
        raise LeanOpError("op_arg_type", f"{op}: an alphabet of {a} letters and a length {length} must be positive")
    return a, length


@_lean_op("string_count", ("n", "n"), LANE_TYPED, "ℕ",
          "the strings of length L over an alphabet of a letters are the maps Fin L → Fin a, counted by "
          "`Fintype.card_fun` (`simp`) (question words: count the admissible strings, alphabet a, length L); refs: "
          "a, L")
def _string_count(args, value):
    op = "string_count"
    a, length = _alphabet(op, args)
    _disagree(op, [Fraction(a ** length)], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS, (f"Fintype.card (Fin {length} → Fin {a}) = ", _h(1)), _one(value), "ℕ")
    return LeanBuilt(st, ("simp",))


_ADJACENT_CAP = 5 ** 5  # the kernel enumerates every string: 3125 maps decide in seconds (probe p5, S3)


@_lean_op("adjacent_distinct_strings", ("n", "n"), LANE_TYPED, "ℕ",
          "the strings of length L over a letters whose adjacent letters differ, as the maps s : Fin L → Fin a with "
          "s i ≠ s j whenever j = i + 1, counted by `decide` (question words: count the admissible strings, "
          "adjacent≠); refs: a, L")
def _adjacent_distinct_strings(args, value):
    op = "adjacent_distinct_strings"
    a, length = _alphabet(op, args)
    if a ** length > _ADJACENT_CAP:
        raise LeanOpError("op_arg_type", f"{op}: {a}^{length} strings are more than the kernel enumerates "
                                         f"({_ADJACENT_CAP})")
    _disagree(op, [Fraction(a * (a - 1) ** (length - 1))], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"(Finset.univ.filter fun s : Fin {length} → Fin {a} => ∀ i j : Fin {length}, i.val + 1 = j.val → "
                     "s i ≠ s j).card = ", _h(1)), _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",))


# ---------------------------------------------------------------- 41.6, 43.6: Dyck words (the 15.13 form, F-8)

_DYCK_PROOF = "rw [DyckWord.card_dyckWord_semilength_eq_catalan, catalan_eq_centralBinom_div]"


@_lean_op("dyck_word_count_sum", ("n", "n", "n"), LANE_TYPED, "ℕ",
          "balanced brackets with n pairs are the Dyck words of semilength n, counted by "
          "`DyckWord.card_dyckWord_semilength_eq_catalan`; the semilength is the question's n = a + b + 1, written "
          "as the sum (question words: derive n, count balanced brackets with n pairs); refs: a, b, the 1 of "
          "n=a+b+1")
def _dyck_word_count_sum(args, value):
    op = "dyck_word_count_sum"
    a, b, one = signed_ints(op, args)
    _expect(op, [one], [1], "the 1 of n=a+b+1")
    if a < 0 or b < 0:
        raise LeanOpError("op_arg_type", f"{op}: a = {a} and b = {b} must be natural numbers")
    _disagree(op, [Fraction(_catalan(a + b + 1))], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"Fintype.card {{p : DyckWord // p.semilength = {a} + {b} + 1}} = ", _h(1)), _one(value), "ℕ")
    return LeanBuilt(st, (_DYCK_PROOF, "decide +kernel"), uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 43.2, 43.6: a_n = a_{n−1} + a_{n−2}

def _sequence(a0: int, a1: int, k: int) -> list:
    seq = [a0, a1]
    while len(seq) <= k:
        seq.append(seq[-1] + seq[-2])
    return seq


def _recurrence_binders(a0: int, a1: int):
    return (NO_BINDERS.data("a", "ℕ → ℕ").hyp(Term(f"a 0 = {a0}", REL)).hyp(Term(f"a 1 = {a1}", REL))
            .hyp(Term("∀ n : ℕ, 2 ≤ n → a n = a (n - 1) + a (n - 2)", ATOM)))


def _unroll(k: int) -> list:
    """`h3` at n = 2..k, the subtractions of literals reduced, so `omega` reads a linear system in a 0, …, a k."""
    names = [f"h{3 + m - 1}" for m in range(2, k + 1)]
    return ([f"have {nm} := h3 {m} (by norm_num)" for nm, m in zip(names, range(2, k + 1))]
            + [f"simp only [Nat.reduceSub] at {' '.join(names)}"])


def _rec_term(a0: int, a1: int, at: str) -> str:
    """The sequence with a 0 = a0, a 1 = a1 and the recurrence, as a closed term (`u` needs one that exists)."""
    return (f"(Nat.rec (motive := fun _ : ℕ => ℕ × ℕ) ({a0}, {a1}) (fun (_ : ℕ) (p : ℕ × ℕ) => (p.2, p.1 + p.2)) "
            f"{at}).1")


def _recurrence_witness(a0: int, a1: int) -> str:
    """`u`'s lines that build the witness sequence and prove its recurrence (`hr`), for `(h s rfl rfl hr)`."""
    s = f"fun m : ℕ => {_rec_term(a0, a1, 'm')}"
    return (f"  have hr : ∀ n : ℕ, 2 ≤ n → ({s}) n = ({s}) (n - 1) + ({s}) (n - 2) := by\n"
            "    intro n h2\n    obtain ⟨m, rfl⟩ : ∃ m : ℕ, n = m + 2 := ⟨n - 2, by omega⟩\n"
            "    show _ = _\n    rw [show m + 2 - 1 = m + 1 by omega, show m + 2 - 2 = m by omega]\n"
            "    exact Nat.add_comm _ _\n"), s


@_lean_op("recurrence_term", ("n",) * 7, LANE_TYPED, "ℕ",
          "every sequence with a 0 = a₀, a 1 = a₁ and a n = a (n − 1) + a (n − 2) for n ≥ 2 takes one value at k: "
          "unroll the recurrence at n = 2..k and solve the linear system by `omega` (question words: compute the "
          "recurrence term a_k, a_n=a_{n−1}+a_{n−2}); refs: every number of `a_0=a₀, a_1=a₁, "
          "a_n=a_{n−1}+a_{n−2}; find a_k`, in that order")
def _recurrence_term(args, value):
    op = "recurrence_term"
    nums = signed_ints(op, args)
    a0, a1, k = nums[1], nums[3], nums[6]
    _expect(op, nums, [0, a0, 1, a1, 1, 2, k], "a_0=a₀, a_1=a₁, a_n=a_{n−1}+a_{n−2}, find a_k")
    if a0 < 0 or a1 < 0 or k < 2:
        raise LeanOpError("op_arg_type", f"{op}: a₀ = {a0}, a₁ = {a1} must be natural and k = {k} at least 2")
    _disagree(op, [Fraction(_sequence(a0, a1, k)[k])], _guess(op, value, 1))
    st = _statement("value", "eq", _recurrence_binders(a0, a1), (f"a {k} = ", _h(1)), _one(value), "ℕ")
    wit, s = _recurrence_witness(a0, a1)
    u = f"  intro v1 h\n{wit}  exact (h ({s}) rfl rfl hr).symm.trans (t ({s}) rfl rfl hr)"
    return LeanBuilt(st, tuple(_unroll(k) + ["omega"]), uniqueness_proof=u)


@_lean_op("dyck_word_count_recurrence", ("n",) * 8, LANE_TYPED, "ℕ",
          "the semilength is the recurrence term a 5 (unrolled as `recurrence_term`), then the Dyck words of that "
          "semilength by `DyckWord.card_dyckWord_semilength_eq_catalan` (question words: unroll the recurrence, "
          "then count balanced brackets with a_5 pairs); refs: the 5 of `a_5 pairs`, then every number of "
          "`a_0=a₀, a_1=a₁, a_n=a_{n−1}+a_{n−2}; brackets n=a_5`")
def _dyck_word_count_recurrence(args, value):
    op = "dyck_word_count_recurrence"
    nums = signed_ints(op, args)
    a0, a1 = nums[2], nums[4]
    _expect(op, nums, [5, 0, a0, 1, a1, 1, 2, 5], "a_5 pairs; a_0=a₀, a_1=a₁, a_n=a_{n−1}+a_{n−2}; brackets n=a_5")
    if a0 < 0 or a1 < 0:
        raise LeanOpError("op_arg_type", f"{op}: a₀ = {a0} and a₁ = {a1} must be natural numbers")
    n = _sequence(a0, a1, 5)[5]
    _disagree(op, [Fraction(_catalan(n))], _guess(op, value, 1))
    st = _statement("value", "eq", _recurrence_binders(a0, a1),
                    ("Fintype.card {p : DyckWord // p.semilength = a 5} = ", _h(1)), _one(value), "ℕ")
    proof = _unroll(5) + [f"have h8 : a 5 = {n} := by omega", _DYCK_PROOF.replace("rw [", "rw [h8, "), "decide +kernel"]
    wit, s = _recurrence_witness(a0, a1)
    u = f"  intro v1 h\n{wit}  exact (h ({s}) rfl rfl hr).symm.trans (t ({s}) rfl rfl hr)"
    return LeanBuilt(st, tuple(proof), uniqueness_proof=u)


# ---------------------------------------------------------------- 42.1: incidences of a 0/1 matrix

@_lean_op("incidence_ones_count", ("n", "n", "d"), LANE_TYPED, "ℕ",
          "the ones of a 0/1 matrix, counted over the cells, are the sum of its row sums: each cell's indicator "
          "is its entry (`Finset.card_filter`, `Fintype.sum_prod_type`); the column count is any c (question words: "
          "count incidences (ones) in the 0/1 matrix from its row sums); refs: the 0 and the 1 of `0/1`, the row "
          "degrees")
def _incidence_ones_count(args, value):
    op = "incidence_ones_count"
    zero, one = signed_ints(op, args[:2])
    _expect(op, [zero, one], [0, 1], "the 0/1 of the matrix")
    degs = _ints(op, args[2], "ℕ")
    r = len(degs)
    _disagree(op, [Fraction(sum(degs))], _guess(op, value, 1))
    b = (NO_BINDERS.data("c", "ℕ").data("M", f"Matrix (Fin {r}) (Fin c) ℕ")
         .hyp(Term(f"∀ (i : Fin {r}) (j : Fin c), M i j = 0 ∨ M i j = 1", ATOM))
         .hyp(Term(f"∀ i : Fin {r}, ∑ j, M i j = {_vector(degs)} i", ATOM)))
    st = _statement("value", "eq", b, (f"(Finset.univ.filter fun p : Fin {r} × Fin c => M p.1 p.2 = 1).card = ", _h(1)),
                    _one(value), "ℕ")
    proof = ("rw [Finset.card_filter, Fintype.sum_prod_type]",
             f"have h3 : ∀ (i : Fin {r}) (j : Fin c), (if M i j = 1 then 1 else 0) = M i j := "
             f"fun (i : Fin {r}) (j : Fin c) => by",
             "  rcases h1 i j with h4 | h4 <;> simp [h4]",
             "simp [h3, h2, Fin.sum_univ_succ]")
    c = max(degs)
    m = f"(Matrix.of fun (i : Fin {r}) (j : Fin {c}) => if j.val < {_vector(degs)} i then 1 else 0)"
    u = (f"  intro v1 h\n  have h1 := h {c} {m} (by decide +kernel) (by decide +kernel)\n"
         f"  have h2 := t {c} {m} (by decide +kernel) (by decide +kernel)\n  exact h1.symm.trans h2")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 42.5: the least value at least the average

@_lean_op("least_at_least_average", ("d",), LANE_TYPED, "ℚ",
          "the least listed value that is at least the average Σ/n: `IsLeast` of the separation set, the listed "
          "values one case each, `linarith` against the average (question words: give the least value that is at "
          "least the average); ref: the values")
def _least_at_least_average(args, value):
    op = "least_at_least_average"
    vals = _ints(op, args[0], "ℤ")
    n = len(vals)
    if n < 2:
        raise LeanOpError("op_arg_type", f"{op}: {vals} lists fewer than two values")
    want = min(v for v in vals if v * n >= sum(vals))
    _disagree(op, [Fraction(want)], _guess(op, value, 1))
    total = " + ".join(str(v) if i == 0 else (f"({v})" if v < 0 else str(v)) for i, v in enumerate(vals))
    s = Term(f"{{x ∈ ({{{', '.join(str(v) for v in vals)}}} : Set ℚ) | ({total}) / {n} ≤ x}}", ATOM)
    st = is_least(s, _one(value)[0], "ℚ")
    proof = ("refine ⟨by norm_num, ?_⟩", f"rintro x ⟨{' | '.join(['rfl'] * n)}, h1⟩ <;> linarith")
    return LeanBuilt(st, proof)


# ---------------------------------------------------------------- 43.3: Catalan by the ballot identity

@_lean_op("catalan_ballot", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the ballot form C(2n, n) − C(2n, n + 1) is Mathlib's `catalan n` (`catalan_eq_centralBinom_div`, then "
          "`decide`), and its value (question words: compute C_n by the ballot subtraction identity, "
          "C_n=\\binom{2n}{n}−\\binom{2n}{n+1}); refs: n, the 2 of each 2n, the 1 of n+1")
def _catalan_ballot(args, value):
    op = "catalan_ballot"
    n, two, two2, one = signed_ints(op, args)
    _expect(op, [two, two2, one], [2, 2, 1], "the 2 of each 2n and the 1 of n+1")
    if n < 1:
        raise LeanOpError("op_arg_type", f"{op}: n = {n} is not positive")
    _disagree(op, [Fraction(_catalan(n))], _guess(op, value, 1))
    st = _statement("value", "eqs", NO_BINDERS,
                    (f"Nat.choose (2 * {n}) {n} - Nat.choose (2 * {n}) ({n} + 1) = catalan {n} ∧ catalan {n} = ", _h(1)),
                    _one(value), "ℕ")
    return LeanBuilt(st, ("rw [catalan_eq_centralBinom_div]", "decide +kernel"), uniqueness_proof=_U_SECOND)


# ---------------------------------------------------------------- 44.1: the largest normalized share

@_lean_op("largest_normalized_share", ("d",), LANE_TYPED, "ℚ",
          "normalizing by the total maps each weight to w i / Σ w; the largest share is `IsGreatest` of that range: "
          "the heaviest index attains it, `fin_cases` bounds the others (question words: normalize by the total and "
          "give the largest share); ref: the weights")
def _largest_normalized_share(args, value):
    op = "largest_normalized_share"
    w = _ints(op, args[0], "ℕ")
    if len(w) < 2 or min(w) < 1:
        raise LeanOpError("op_arg_type", f"{op}: {w} is not a list of two or more positive weights")
    r = len(w)
    _disagree(op, [Fraction(max(w), sum(w))], _guess(op, value, 1))
    b = NO_BINDERS.data("w", f"Fin {r} → ℚ").hyp(Term(f"w = {_vector(w)}", REL))
    # the set-builder form (STYLE §5.6): `Set.range` takes a bound function only, and `w` is the data
    st = _statement("value", "IsGreatest", b, (f"IsGreatest {{v : ℚ | ∃ i : Fin {r}, v = w i / ∑ j, w j}} ",
                                               _Hole(1, True)), _one(value), "ℚ")
    # the witness index as `⟨k, _⟩`: `norm_num` does not reduce `![2, 1, 5] 2` at a numeral index (probe p8)
    proof = ("subst h1", f"refine ⟨⟨⟨{w.index(max(w))}, by norm_num⟩, by norm_num [Fin.sum_univ_succ]⟩, ?_⟩",
             "rintro x ⟨i, rfl⟩",
             "fin_cases i <;> norm_num [Fin.sum_univ_succ]")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact (h _ rfl).unique (t _ rfl)")


# ---------------------------------------------------------------- 44.2, 44.3, 45.3: gaps at stated numbers

@_lean_op("sum_square_amgm_gap", ("n", "n", "n"), LANE_TYPED, "ℤ",
          "the AM-GM gap (a + b)² − 4ab at the stated a and b, evaluated (question words: compare (a+b)² with 4ab and "
          "give the gap); refs: the 4 of 4ab, a, b")
def _sum_square_amgm_gap(args, value):
    op = "sum_square_amgm_gap"
    four, a, b = signed_ints(op, args)
    _expect(op, [four], [4], "the 4 of 4ab")
    _disagree(op, [Fraction((a + b) ** 2 - 4 * a * b)], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS, (f"(({a} : ℤ) + {_arg(b)}) ^ 2 - 4 * {_arg(a)} * {_arg(b)} = ", _h(1)),
                    _one(value), "ℤ")
    return LeanBuilt(st, ("norm_num",), uniqueness_proof=_U_EQ)


@_lean_op("engel_gap", ("n", "n", "n", "n"), LANE_TYPED, "ℚ",
          "the Engel-form gap a²/x + b²/y − (a + b)²/(x + y) at the stated values, evaluated over ℚ (question words: "
          "give the Engel-form gap a²/x+b²/y−(a+b)²/(x+y)); refs: a, b, x, y")
def _engel_gap(args, value):
    op = "engel_gap"
    a, b, x, y = signed_ints(op, args)
    if x < 1 or y < 1:
        raise LeanOpError("op_arg_type", f"{op}: the denominators x = {x} and y = {y} must be positive")
    gap = Fraction(a * a, x) + Fraction(b * b, y) - Fraction((a + b) ** 2, x + y)
    _disagree(op, [gap], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"({a} : ℚ) ^ 2 / {x} + {_arg(b)} ^ 2 / {y} - ({a} + {_arg(b)}) ^ 2 / ({x} + {y}) = ", _h(1)),
                    _one(value), "ℚ")
    return LeanBuilt(st, ("norm_num",), uniqueness_proof=_U_EQ)


@_lean_op("smoothing_square_drop", ("d", "d"), LANE_TYPED, "ℤ",
          "the drop in the sum of squares when a pair is replaced by the equal pair of the same sum, evaluated "
          "(question words: sum-fixed smoothing to the equal pair, give the drop in Σ squares); refs: before, after")
def _smoothing_square_drop(args, value):
    op = "smoothing_square_drop"
    before, after = _ints(op, args[0], "ℤ"), _ints(op, args[1], "ℤ")
    if len(before) != 2 or len(after) != 2 or after[0] != after[1] or sum(before) != sum(after):
        raise LeanOpError("op_arg_type", f"{op}: {before} → {after} is not a pair smoothed to the equal pair of its sum")
    (x, y), (m, _) = before, after
    _disagree(op, [Fraction(x * x + y * y - 2 * m * m)], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"({x} : ℤ) ^ 2 + {_arg(y)} ^ 2 - ({_arg(m)} ^ 2 + {_arg(m)} ^ 2) = ", _h(1)), _one(value), "ℤ")
    return LeanBuilt(st, ("norm_num",), uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 44.4: the Jensen gap of t ↦ t²

@_lean_op("jensen_square_gap", ("n", "n"), LANE_TYPED, "ℚ",
          "the Jensen gap (f a + f b)/2 − f((a + b)/2) of the convex square f t = t² at the stated a, b, by "
          "`norm_num` through the definition (question words: give the Jensen gap for the convex square, "
          "f(t)=t²); refs: a, b")
def _jensen_square_gap(args, value):
    op = "jensen_square_gap"
    a, b = signed_ints(op, args)
    _disagree(op, [Fraction((a - b) ** 2, 4)], _guess(op, value, 1))
    binders = NO_BINDERS.data("f", "ℚ → ℚ").hyp(Term("∀ t : ℚ, f t = t ^ 2", ATOM))
    st = _statement("value", "eq", binders,
                    (f"(f {_arg(a)} + f {_arg(b)}) / 2 - f (({a} + {_arg(b)}) / 2) = ", _h(1)), _one(value), "ℚ")
    sq = "(fun x : ℚ => x ^ 2) fun (x : ℚ) => rfl"
    u = f"  intro v1 h\n  exact (h {sq}).symm.trans (t {sq})"
    return LeanBuilt(st, ("norm_num [h1]",), uniqueness_proof=u)


# ---------------------------------------------------------------- 44.5: multiply a < b by m

_KEEP, _FLIP = "$0<$1", "$0>$1"


@_lean_op("scaled_inequality", ("n", "n", "n"), LANE_TYPED, "ℤ",
          "multiplying a < b by m > 0 keeps the direction and by m < 0 flips it; the statement evaluates both "
          "products and orders them (`norm_num`), the other direction refuted by `omega` (question words: "
          "multiply a<b by m and give the resulting inequality); refs: a, b, m", kind="verdict")
def _scaled_inequality(args, outcome, value):
    op = "scaled_inequality"
    a, b, m = signed_ints(op, args)
    if not a < b or m == 0:
        raise LeanOpError("op_arg_type", f"{op}: a = {a} < b = {b} and m = {m} ≠ 0 must hold")
    check_decided(op, outcome, _KEEP if m > 0 else _FLIP, (_KEEP, _FLIP), f"m = {m}")
    lhs = f"({a} : ℤ) * {_arg(m)} = "
    rhs = f" ∧ ({b} : ℤ) * {_arg(m)} = "  # each conjunct is ascribed: `2 * 3 = 6` alone elaborates in ℕ

    def stated(rel, vals):
        return _statement("value", "eqs", NO_BINDERS, (lhs, _h(1), rhs, _h(2), " ∧ ", _h(1), f" {rel} ", _h(2)),
                          vals, "ℤ ; ℤ")

    _disagree(op, [Fraction(a * m), Fraction(b * m)], _guess(op, value, 2))
    own, other = (("<", ">"), _FLIP) if outcome == _KEEP else ((">", "<"), _KEEP)
    refute = ("rintro ⟨v1, v2, h1, h2, h3⟩", "omega")
    return LeanBuilt(stated(own[0], value), ("norm_num",), uniqueness_proof=_U_PAIR,
                     others=((other, stated(own[1], [Lit("0"), Lit("0")])),), refutes=((other, refute),))


# ---------------------------------------------------------------- 45.1: the least a² + b² under a fixed sum

@_lean_op("fixed_sum_square_min", ("n",), LANE_TYPED, "ℝ",
          "under a + b = s the least a² + b² is s²/2, at a = b = s/2: the witness attains it and (a − b)² ≥ 0 "
          "bounds every value (the `sum_squares_min` form of STYLE §5.6; question words: minimize a²+b² under the "
          "fixed sum, equality case, a+b=s); ref: s")
def _fixed_sum_square_min(args, value):
    op = "fixed_sum_square_min"
    (s,) = signed_ints(op, args)
    _disagree(op, [Fraction(s * s, 2)], _guess(op, value, 1))
    obj = Term("a ^ 2 + b ^ 2", ADD)
    st = is_least(extremum_set(obj, ["a", "b"], "ℝ", (Term(f"a + b = {s}", REL),)), _one(value)[0], "ℝ")
    half = Term(f"{_arg(s)} / 2", MUL)
    proof = recipe("extremum_sos", witness=[half, half], variables=["a", "b"], constraints=1,
                   hints=[Term("a - b", ADD)], clear_denominators=False)
    return LeanBuilt(st, tuple(proof))


# ---------------------------------------------------------------- 45.5: the sorted and the reversed dot products

@_lean_op("paired_dot_products", ("d", "d"), LANE_TYPED, "ℤ ; ℤ",
          "two sorted triples paired in order (`∑ i, a i * b i`) and in reverse order (`b (Fin.rev i)`), both "
          "evaluated by `decide` (question words: compute the sorted-order and reversed-order dot products); refs: "
          "a, b")
def _paired_dot_products(args, value):
    op = "paired_dot_products"
    a, b = _ints(op, args[0], "ℤ"), _ints(op, args[1], "ℤ")
    if len(a) != len(b) or len(a) < 2 or a != sorted(a) or b != sorted(b):
        raise LeanOpError("op_arg_type", f"{op}: {a} and {b} are not two sorted lists of one length")
    r = len(a)
    same = sum(x * y for x, y in zip(a, b))
    rev = sum(x * y for x, y in zip(a, reversed(b)))
    _disagree(op, [Fraction(same), Fraction(rev)], _guess(op, value, 2))
    binders = (NO_BINDERS.data("a b", f"Fin {r} → ℤ").hyp(Term(f"a = {_vector(a)}", REL))
               .hyp(Term(f"b = {_vector(b)}", REL)))
    st = _statement("value", "eqs", binders, ("∑ i, a i * b i = ", _h(1), " ∧ ∑ i, a i * b (Fin.rev i) = ", _h(2)),
                    _one(value), "ℤ ; ℤ")
    u = ("  intro v1 v2 h\n  exact ⟨(h _ _ rfl rfl).1.symm.trans (t _ _ rfl rfl).1, "
         "(h _ _ rfl rfl).2.symm.trans (t _ _ rfl rfl).2⟩")
    return LeanBuilt(st, ("subst h1 h2", "decide +kernel"), uniqueness_proof=u)


# ---------------------------------------------------------------- 45.6: the AM-GM gap from p = a + b, q = ab

@_lean_op("sum_product_square_gap", ("n", "n", "n"), LANE_TYPED, "ℝ",
          "a² + b² − 2ab = (a + b)² − 4ab, so the given sum and product give the gap; real a, b with that sum and "
          "product exist exactly when s² ≥ 4p, and `u` builds them as the roots of z² − sz + p (the "
          "`sum_product_square_sum` form; question words: assemble the AM-GM gap a²+b²−2ab from p,q, p=a+b, "
          "q=ab); refs: the 2 of 2ab, s, p")
def _sum_product_square_gap(args, value):
    op = "sum_product_square_gap"
    two, s, p = signed_ints(op, args)
    _expect(op, [two], [2], "the 2 of 2ab")
    disc = s * s - 4 * p
    if disc < 0:
        raise LeanOpError("op_arg_type", f"{op}: no real a, b have a + b = {s} and ab = {p} (s² − 4p = {disc} < 0)")
    _disagree(op, [Fraction(disc)], _guess(op, value, 1))
    binders = NO_BINDERS.data("a b", "ℝ").hyp(Term(f"a + b = {s}", REL)).hyp(Term(f"a * b = {p}", REL))
    st = _statement("value", "eq", binders, ("a ^ 2 + b ^ 2 - 2 * a * b = ", _h(1)), _one(value), "ℝ")
    proof = ("have h3 : a ^ 2 + b ^ 2 - 2 * a * b = (a + b) ^ 2 - 4 * (a * b) := by ring", "rw [h3, h1, h2]", "norm_num")
    r = math.isqrt(disc)
    if r * r == disc:
        x, y = _lit(Fraction(s + r, 2)), _lit(Fraction(s - r, 2))
        x, y = (f"({x})" if x.startswith("-") else x), (f"({y})" if y.startswith("-") else y)
        u = (f"  intro v1 h\n  exact (h {x} {y} (by norm_num) (by norm_num)).symm.trans "
             f"(t {x} {y} (by norm_num) (by norm_num))")
    else:
        x, y = f"(({s} + √{disc}) / 2)", f"(({s} - √{disc}) / 2)"
        u = (f"  intro v1 h\n  have h1 := Real.sq_sqrt (show (0 : ℝ) ≤ {disc} by norm_num)\n"
             f"  have h2 : {x} + {y} = {s} := by ring\n  have h3 : {x} * {y} = {p} := by linear_combination -h1 / 4\n"
             "  exact (h _ _ h2 h3).symm.trans (t _ _ h2 h3)")
    return LeanBuilt(st, proof, uniqueness_proof=u)
