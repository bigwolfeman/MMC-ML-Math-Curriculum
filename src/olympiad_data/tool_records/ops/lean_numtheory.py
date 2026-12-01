"""Lean ops of bands 16 and 23 (Spec 03 T-608, W-L2): congruences, residues, arithmetic functions, valuations,
Pell equations, Vieta descent and two-square obstructions.

Every op reads its numbers from the question (`nN` references, the template lane's `#k = sN` bind slots, one op
line per wording where the template had one bind line per wording) and writes the statement the template lane
wrote, byte for byte on every admitted draw of seeds 1-400, except the named fixes:

- lean-recipes.md §4 F-2 (16.14, 23.9 `first_solution`, 16.21): the fundamental Pell solution is proved by
  `recipe("pell_fundamental")`: the search names `k`, apart from the solution's `y`, and is left out when y0 = 1.
  `pell_residues` uses the same recipe for its `IsLeast` conjunct, and `pell_next` names its search `k` too.
- lean-recipes.md §4 F-9 (16.25): the `have h2 : x ^ 2 + 0 ^ 2 = N := h1` that restated `h1` is gone; the
  intro names the membership's meaning instead (`intro (h1 : x ^ 2 + 0 ^ 2 = N)`).

F-8 (a statement that is the solver's closed form) does not occur here: every statement states the object the
question asks about (a residue, a set of solutions, a valuation, a least element), and the computed values a
proof needs (a CRT class, a search bound, the second root) sit in the proof or are pinned by the question.

The verdict ops (CRT systems, Euler's gate, Pell or no solution, LTE applies or not, a square residue or not, a
square multiplier or not) DECIDE the outcome from the question's numbers and refuse a guess that names another
(`lean_proof.check_decided`). A value op that can check its value exactly does so (`value_disagrees`), so a
false statement never reaches the kernel; the rest leave the value to the kernel (`t` and `u`).
"""
from __future__ import annotations

from math import gcd, isqrt

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops.lean import (
    AND,
    ATOM,
    BINDER,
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
    crt,
    number_term,
    recipe,
    verdict,
)
from olympiad_data.tool_records.ops.lean_proof import (
    _CRT_U,
    build_verdict,
    check_decided,
    crt_merge,
    prop_statement,
    refuse_holes,
    signed_ints,
    signed_terms,
    verdict_op,
)

_NO_SOLUTION = "no solution"
_U_EQ = "  intro v1 h\n  exact h.symm.trans t"
_U_LEAST = "  intro v1 h\n  exact h.unique t"
_U_SECOND = "  intro v1 h\n  exact h.2.symm.trans t.2"
_U_PAIR_LEAST = "  intro v1 v2 h\n  exact Prod.mk.inj (h.unique t)"


def _nonneg(op: str, values: list) -> None:
    if any(v < 0 for v in values):
        raise LeanOpError("op_arg_type", f"{op}: the question's numbers {values} must be ≥ 0 (ℕ)")


def _lits(value) -> list:
    """The integer of each hole `Lit` (a lane-typed value)."""
    try:
        return [int(v.text) for v in value]
    except ValueError:
        raise LeanOpError("op_value", f"a hole is not an integer literal: {[v.text for v in value]}") from None


def _disagree(op: str, want, got) -> None:
    if want != got:
        raise LeanOpError("value_disagrees", f"{op}: the question's numbers give {want}; the guess is {got}")


# ---------------------------------------------------------------- CRT systems (16.9, 16.23, 23.3, 23.13)

def crt_system(pairs: list) -> tuple | None:
    """(R, M) with every x ≡ r (mod m) of `pairs` ⟺ x ≡ R (mod M), 0 ≤ R < M; None when no x solves them all."""
    r, m = pairs[0][0] % pairs[0][1], pairs[0][1]
    for r2, m2 in pairs[1:]:
        merged = crt_merge(r, m, r2, m2)
        if merged is None:
            return None
        r, m = merged
    return r, m


def _crt_op(var: str):
    def build(args, outcome, value):
        op = "crt_system" if var == "x" else f"crt_system_{var}"
        nums = signed_ints(op, args)
        if len(nums) % 2 or len(nums) < 4:
            raise LeanOpError("op_arity", f"{op} takes residue/modulus pairs (two or more), got {len(nums)} numbers")
        pairs = list(zip(nums[0::2], nums[1::2]))
        if any(m < 1 or r < 0 for r, m in pairs):
            raise LeanOpError("op_arg_type", f"{op} needs residues ≥ 0 and moduli ≥ 1, got {pairs}")
        merged = crt_system(pairs)
        decided = _NO_SOLUTION if merged is None else LS.VALUE_OUTCOME
        check_decided(op, outcome, decided, (LS.VALUE_OUTCOME, _NO_SOLUTION),
                      "the pairwise gcd conditions" + (" fail" if merged is None else f" hold: {merged[0]} mod {merged[1]}"))
        terms = [Term(t, ATOM) for t in signed_terms(args)]
        congs = list(zip(terms[0::2], terms[1::2]))
        refuted = crt(var, congs)
        if outcome == _NO_SOLUTION:
            refuse_holes(op, value)
            open_value = crt(var, congs, (Lit("v1"), Lit("v2")))
            return LeanBuilt(refuted, (f"intro {var}", "exact iff_false_intro (by omega)"),
                             others=((LS.VALUE_OUTCOME, open_value),),
                             refutes=((LS.VALUE_OUTCOME, ("rintro ⟨v1, v2, h1, h2⟩",
                                                          "exact (t v1).1 ((h1 v1).2 (Nat.mod_eq_of_lt h2))")),))
        if len(value) != 2:
            raise LeanOpError("op_typing", f"{op}'s value is (R, M), got {len(value)} hole(s)")
        _disagree(op, merged, tuple(_lits(value)))
        st = crt(var, congs, (value[0], value[1]))
        return LeanBuilt(st, ("constructor <;> omega",), uniqueness_proof=_CRT_U, others=((_NO_SOLUTION, refuted),),
                         refutes=((_NO_SOLUTION, ("exact fun h => (h ?1).1 ((t.1 ?1).2 (by decide +kernel))",)),))
    return build


_CRT_WHY = ("congruences x ≡ rᵢ (mod mᵢ) merge into one class mod lcm(mᵢ) when every pair agrees modulo its gcd "
            "(`(∀ {v} : ℕ, system ↔ {v} % M = R) ∧ R < M`, `omega`), else the system is `↔ False` (question words: "
            "merge, combine into one residue class, common solution, or no solution); refs: r₁, m₁, r₂, m₂, …")
verdict_op("crt_system", ("n", "n", "n", "n+"), (LS.VALUE_OUTCOME, _NO_SOLUTION), _CRT_WHY.format(v="x"),
           hole_type="ℕ ; ℕ")(_crt_op("x"))
verdict_op("crt_system_n", ("n", "n", "n", "n+"), (LS.VALUE_OUTCOME, _NO_SOLUTION),
           _CRT_WHY.format(v="n") + "; the question names the unknown n", hole_type="ℕ ; ℕ")(_crt_op("n"))


@_lean_op("crt_then_power", ("n",) * 7, "int", "ℕ",
          "a CRT class, then a power residue modulo its modulus: the class is stated as the T-CRT characterization "
          "and the residue is decided (question words: x ≡ r₁ mod m₁, x ≡ r₂ mod m₂, compute bᵉ mod M); refs: r₁, "
          "m₁, r₂, m₂, b, e, M")
def _crt_then_power(args, value):
    op = "crt_then_power"
    r1, m1, r2, m2, b, e, mm = signed_ints(op, args)
    _nonneg(op, [r1, r2, b, e])
    merged = crt_system([(r1, m1), (r2, m2)])
    if merged is None or merged[1] != mm:
        raise LeanOpError("op_arg_type", f"{op}: the system merges to {merged}, not a class mod {mm}")
    if gcd(b, mm) != 1:
        raise LeanOpError("op_arg_type", f"{op}: gcd({b}, {mm}) ≠ 1, the coprimality the statement asserts fails")
    t = signed_terms(args)
    cls = crt("x", [(Term(t[0], ATOM), Term(t[1], ATOM)), (Term(t[2], ATOM), Term(t[3], ATOM))],
              (Lit(str(merged[0])), Lit(t[6])))
    st = _statement("value", "eq", NO_BINDERS,
                    (cls.conclusion(), f" ∧ Nat.Coprime {t[4]} {t[6]} ∧ {t[4]} ^ {t[5]} % {t[6]} = ", _h(1)),
                    _one(value), "ℕ")
    _disagree(op, pow(b, e, mm), int(st.holes[0]))
    return LeanBuilt(st, ("exact ⟨by omega, by decide +kernel⟩",),
                     uniqueness_proof="  intro v1 h\n  exact h.2.2.2.symm.trans t.2.2.2")


@_lean_op("least_crt_power", ("n",) * 6, "int", "ℕ",
          "the least x of a CRT class, then x^e mod M: `IsLeast` pins the least element, its witness is decided, "
          "every other member is bounded by `omega` (question words: the least natural x with x ≡ r₁ (mod m₁) and "
          "x ≡ r₂ (mod m₂), find x^e mod M); refs: r₁, m₁, r₂, m₂, e, M")
def _least_crt_power(args, value):
    op = "least_crt_power"
    r1, m1, r2, m2, e, mm = signed_ints(op, args)
    _nonneg(op, [r1, r2, e])
    merged = crt_system([(r1, m1), (r2, m2)])
    if merged is None:
        raise LeanOpError("op_arg_type", f"{op}: the system has no solution; the statement asserts a least element")
    t = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"∃ x : ℕ, IsLeast {{x : ℕ | x % {t[1]} = {t[0]} ∧ x % {t[3]} = {t[2]}}} x ∧ x ^ {t[4]} % {t[5]} = ",
                     _h(1)), _one(value), "ℕ")
    _disagree(op, pow(merged[0], e, mm), int(st.holes[0]))
    proof = (f"exact ⟨{merged[0]}, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, "
             "by decide +kernel⟩",)
    u = ("  intro v1 h\n  obtain ⟨x, h1, h2⟩ := h\n  obtain ⟨y, h3, h4⟩ := t\n  rw [h1.unique h3] at h2\n"
         "  exact h2.symm.trans h4")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- linear congruences (16.10, 23.2, 23.15)

@_lean_op("linear_congruence_set", ("n", "n", "n"), LANE_TYPED, "Finset ℕ",
          "the residues x mod m with a·x ≡ b (mod m), as the filter of `Finset.range m`, decided (question words: "
          "solve a·x ≡ b mod m, list the residue classes, the solution set, inverse legality); refs: a, b, m")
def _linear_congruence_set(args, value):
    op = "linear_congruence_set"
    a, b, m = signed_ints(op, args)
    if m < 1:
        raise LeanOpError("op_arg_type", f"{op}: the modulus must be ≥ 1, got {m}")
    _nonneg(op, [a, b])
    ta, tb, tm = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"(Finset.range {tm}).filter (fun x : ℕ => {ta} * x % {tm} = {tb} % {tm}) = ", _h(1)),
                    _one(value), "Finset ℕ")
    want = LS.lean_literal({x for x in range(m) if a * x % m == b % m}, "Finset ℕ")
    _disagree(op, want, st.holes[0])
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- Euler, Fermat (16.11, 23.1)

_EULER_INVALID = "Euler invalid"


@verdict_op("euler_residue", ("n", "n", "n"), (LS.VALUE_OUTCOME, _EULER_INVALID),
            "Euler's theorem needs gcd(b, m) = 1: when it holds the residue bᵉ mod m is decided, else the gated "
            "statement `∃ r, Nat.Coprime b m ∧ bᵉ % m = r` is refuted by the gate alone (question words: legal "
            "Euler/Fermat/Wilson move, theorem preconditions, compute or reject); refs: base, exponent, modulus",
            hole_type="ℕ")
def _euler_residue(args, outcome, value):
    op = "euler_residue"
    b, e, m = signed_ints(op, args)
    _nonneg(op, [b, e])
    if m < 2:
        raise LeanOpError("op_arg_type", f"{op}: the modulus must be ≥ 2, got {m}")
    decided = LS.VALUE_OUTCOME if gcd(b, m) == 1 else _EULER_INVALID
    check_decided(op, outcome, decided, (LS.VALUE_OUTCOME, _EULER_INVALID), f"gcd({b}, {m}) = {gcd(b, m)}")
    tb, te, tm = signed_terms(args)
    gate = f"Nat.Coprime {tb} {tm} ∧ {tb} ^ {te} % {tm} = "
    invalid = prop_statement(f"¬ ∃ r : ℕ, {gate}r")
    holes = [Lit("v1")] if outcome == _EULER_INVALID else value
    valued = _statement("value", "eq", NO_BINDERS, (gate, _h(1)), holes, "ℕ")
    if outcome == _EULER_INVALID:
        refuse_holes(op, value)
        return LeanBuilt(invalid, ("rintro ⟨r, h1, h2⟩", "exact absurd h1 (by decide +kernel)"),
                         others=((LS.VALUE_OUTCOME, valued),),
                         refutes=((LS.VALUE_OUTCOME, (f"exact fun ⟨v1, h⟩ => t ⟨{tb} ^ {te} % {tm}, h.1, rfl⟩",)),))
    _disagree(op, pow(b, e, m), int(valued.holes[0]))
    return LeanBuilt(valued, ("decide +kernel",), uniqueness_proof=_U_SECOND, others=((_EULER_INVALID, invalid),),
                     refutes=((_EULER_INVALID, ("exact fun h => h ⟨?1, t⟩",)),))


@_lean_op("fermat_residue", ("n", "n", "n"), "int", "ℕ",
          "Fermat's little theorem is legal for a prime modulus: the statement names the primality and decides the "
          "residue (question words: prime=p, base, exponent, modular theorem gate); refs: prime, base, exponent")
def _fermat_residue(args, value):
    op = "fermat_residue"
    p, b, e = signed_ints(op, args)
    _nonneg(op, [b, e])
    if p < 2 or any(p % d == 0 for d in range(2, isqrt(p) + 1)):
        raise LeanOpError("op_arg_type", f"{op}: {p} is not prime; the statement asserts it")
    tp, tb, te = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS, (f"Nat.Prime {tp} ∧ {tb} ^ {te} % {tp} = ", _h(1)), _one(value), "ℕ")
    _disagree(op, pow(b, e, p), int(st.holes[0]))
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_SECOND)


@_lean_op("factorial_mod", ("n",), "int", "ℕ",
          "Wilson's test as a residue: (n − 1)! mod n, decided (question words: remainder of (n−1)! divided by n, "
          "(n-1)! modulo n); ref: n")
def _factorial_mod(args, value):
    op = "factorial_mod"
    (n,) = signed_ints(op, args)
    if not 2 <= n <= 1000:
        raise LeanOpError("op_arg_type", f"{op}: n = {n} is outside 2..1000, where `decide` checks (n − 1)!")
    (tn,) = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS, (f"Nat.factorial ({tn} - 1) % {tn} = ", _h(1)), _one(value), "ℕ")
    f = 1
    for k in range(2, n):
        f = f * k % n
    _disagree(op, f % n, int(st.holes[0]))
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


@_lean_op("wilson_residue", ("n", "n"), "int", "ℕ",
          "Wilson's theorem is legal for a prime p: the statement names the primality and decides (p − 1)! mod p "
          "(question words: modular theorem gate, prime=p, compute (p−1)! modulo p); refs: p, the 1 of p − 1")
def _wilson_residue(args, value):
    op = "wilson_residue"
    p, one = signed_ints(op, args)
    if one != 1 or p < 2 or p > 1000 or any(p % d == 0 for d in range(2, isqrt(p) + 1)):
        raise LeanOpError("op_arg_type", f"{op}: a prime p ≤ 1000 and (p − 1)!, got p = {p}, p − {one}")
    tp, t1 = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS, (f"Nat.Prime {tp} ∧ Nat.factorial ({tp} - {t1}) % {tp} = ", _h(1)),
                    _one(value), "ℕ")
    _disagree(op, p - 1, int(st.holes[0]))
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_SECOND)


# ---------------------------------------------------------------- arithmetic functions (16.12, 23.4)

def _divisors(n: int) -> list:
    return [d for d in range(1, n + 1) if n % d == 0]


def _phi(n: int) -> int:
    return sum(1 for k in range(1, n + 1) if gcd(k, n) == 1)


_TRIPLE = "Nat.totient {n} = ?1 ∧ (Nat.divisors {n}).card = ?2 ∧ ∑ d ∈ Nat.divisors {n}, d = ?3"


def _triple_parts(n: str) -> tuple:
    return (f"Nat.totient {n} = ", _h(1), f" ∧ (Nat.divisors {n}).card = ", _h(2), f" ∧ ∑ d ∈ Nat.divisors {n}, d = ",
            _h(3))


def _check_triple(op: str, n: int, holes: tuple) -> None:
    ds = _divisors(n)
    _disagree(op, (_phi(n), len(ds), sum(ds)), tuple(int(h) for h in holes))


@_lean_op("phi_tau_sigma", ("n",), LANE_TYPED, "ℕ ; ℕ ; ℕ",
          "φ(n), τ(n) = #divisors, σ(n) = the divisor sum, decided over `Nat.divisors` (question words: phi, tau, "
          "sigma, the three multiplicative-function values); ref: n")
def _phi_tau_sigma(args, value):
    op = "phi_tau_sigma"
    (n,) = signed_ints(op, args)
    if not 1 <= n <= 10 ** 6:
        raise LeanOpError("op_arg_type", f"{op}: n = {n} is outside 1..10^6")
    (tn,) = signed_terms(args)
    st = _statement("value", "eqs", NO_BINDERS, _triple_parts(tn), list(value), "ℕ ; ℕ ; ℕ")
    _check_triple(op, n, st.holes)
    u = "  intro v1 v2 v3 h\n  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1, h.2.2.symm.trans t.2.2⟩"
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=u)


@_lean_op("phi_tau_sigma_product", ("n", "n"), LANE_TYPED, "ℕ ; ℕ ; ℕ",
          "φ, τ, σ of a product the question writes as a·b: the statement names n = a·b, `subst` then decides it, "
          "coprime or not (question words: multiplicativity, coprime product, shared prime factor); refs: a, b")
def _phi_tau_sigma_product(args, value):
    op = "phi_tau_sigma_product"
    a, b = signed_ints(op, args)
    if not (1 <= a and 1 <= b and a * b <= 10 ** 6):
        raise LeanOpError("op_arg_type", f"{op}: a·b = {a}·{b} is outside 1..10^6")
    ta, tb = signed_terms(args)
    binders = NO_BINDERS.data("n", "ℕ").hyp(Term(f"n = {ta} * {tb}", REL))
    st = _statement("value", "eqs", binders, _triple_parts("n"), list(value), "ℕ ; ℕ ; ℕ")
    _check_triple(op, a * b, st.holes)
    u = ("  intro v1 v2 v3 h\n  have h2 := h _ rfl\n  have h3 := t _ rfl\n"
         "  exact ⟨h2.1.symm.trans h3.1, h2.2.1.symm.trans h3.2.1, h2.2.2.symm.trans h3.2.2⟩")
    return LeanBuilt(st, ("subst h1", "decide +kernel"), uniqueness_proof=u)


# ---------------------------------------------------------------- squares modulo m (16.13, 16.20, 23.5)

@_lean_op("square_residue_table", ("n",), LANE_TYPED, "Finset ℕ",
          "the squares modulo m are the image of `Finset.range m` under n ↦ n² mod m, decided (question words: "
          "square table, quadratic-residue table, square every residue class); ref: m")
def _square_residue_table(args, value):
    op = "square_residue_table"
    (m,) = signed_ints(op, args)
    if not 1 <= m <= 1000:
        raise LeanOpError("op_arg_type", f"{op}: the modulus {m} is outside 1..1000")
    (tm,) = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS, (f"(Finset.range {tm}).image (fun n : ℕ => n ^ 2 % {tm}) = ", _h(1)),
                    _one(value), "Finset ℕ")
    _disagree(op, LS.lean_literal({k * k % m for k in range(m)}, "Finset ℕ"), st.holes[0])
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


_SOLUTION_EXISTS = "solution exists"


@verdict_op("square_mod_verdict", ("n", "n"), (_SOLUTION_EXISTS, _NO_SOLUTION),
            "x² ≡ a (mod m) is solvable exactly when a mod m is a square of `ZMod m`; both outcomes are decided "
            "(question words: can x² hit a modulo m, is there x with x² ≡ a, solution exists or no solution); "
            "refs: a, m")
def _square_mod_verdict(args, outcome, value):
    op = "square_mod_verdict"
    refuse_holes(op, value)
    a, m = signed_ints(op, args)
    if not 1 <= m <= 1000 or a < 0:
        raise LeanOpError("op_arg_type", f"{op}: the modulus {m} is outside 1..1000 or a = {a} < 0")
    decided = _SOLUTION_EXISTS if any(k * k % m == a % m for k in range(m)) else _NO_SOLUTION
    check_decided(op, outcome, decided, (_SOLUTION_EXISTS, _NO_SOLUTION), f"the squares mod {m} and a = {a}")
    ta, tm = signed_terms(args)
    prop = Term(f"∃ x : ZMod {tm}, x ^ 2 = {ta}", BINDER)
    statements = {_SOLUTION_EXISTS: verdict(prop, True), _NO_SOLUTION: verdict(prop, False)}
    return build_verdict(op, outcome, statements, {outcome: ("decide +kernel",)}, None)


# ---------------------------------------------------------------- Pell equations (16.14, 16.21, 23.9)

def _pell_set(d: str, extra: str = "0 < y") -> str:
    return f"{{(x, y) : ℕ × ℕ | {extra} ∧ x ^ 2 = {d} * y ^ 2 + 1}}"


def pell_fundamental(d: int) -> tuple:
    """The least positive solution (x, y) of x² − D·y² = 1 for a non-square D ≥ 2: the first convergent p/q of
    the continued fraction of √D with p² − D·q² = 1."""
    a0 = isqrt(d)
    if a0 * a0 == d:
        raise LeanOpError("op_arg_type", f"D = {d} is a square: x² − D·y² = 1 has no positive solution")
    m, den, a = 0, 1, a0
    p_prev, p, q_prev, q = 1, a0, 0, 1
    while p * p - d * q * q != 1:
        m = den * a - m
        den = (d - m * m) // den
        a = (a0 + m) // den
        p_prev, p = p, a * p + p_prev
        q_prev, q = q, a * q + q_prev
    return p, q


def _is_fundamental(d: int, x0: int, y0: int) -> bool:
    return d >= 2 and isqrt(d) ** 2 != d and (x0, y0) == pell_fundamental(d)


@verdict_op("pell_first", ("n",), (LS.VALUE_OUTCOME, _NO_SOLUTION),
            "x² = D·y² + 1 has a least positive solution exactly when D is not a square; `IsLeast` over ℕ × ℕ pins "
            "it: no k below y₀ makes D·k² + 1 a square (decided), so y₀ ≤ y and then x₀ ≤ x (lean-recipes.md F-2: "
            "the search names `k`); a square D leaves the set empty (question words: fundamental, smallest "
            "positive solution of the Pell equation, or no solution); ref: D", hole_type="ℕ ; ℕ")
def _pell_first(args, outcome, value):
    op = "pell_first"
    (d,) = signed_ints(op, args)
    if d < 1:
        raise LeanOpError("op_arg_type", f"{op}: D = {d} must be ≥ 1")
    root = isqrt(d)
    decided = _NO_SOLUTION if root * root == d else LS.VALUE_OUTCOME
    check_decided(op, outcome, decided, (LS.VALUE_OUTCOME, _NO_SOLUTION), f"D = {d}" + (" is a square" if
                                                                                   root * root == d else ""))
    (td,) = signed_terms(args)
    empty = prop_statement(f"{_pell_set(td)} = ∅")
    holes = [Lit("v1"), Lit("v2")] if outcome == _NO_SOLUTION else value
    if len(holes) != 2:
        raise LeanOpError("op_typing", f"{op}'s value is (x, y), got {len(holes)} hole(s)")
    least = _statement("value", "IsLeast", NO_BINDERS, (f"IsLeast {_pell_set(td)} (", _h(1), ", ", _h(2), ")"),
                       holes, "ℕ ; ℕ")
    if outcome == _NO_SOLUTION:
        refuse_holes(op, value)
        proof = ("ext ⟨x, y⟩", "constructor", "· rintro ⟨h1, h2⟩", f"  have h3 : {root} * y < x := by nlinarith",
                 "  nlinarith", "· intro h4", "  aesop")
        return LeanBuilt(empty, proof, others=((LS.VALUE_OUTCOME, least),),
                         refutes=((LS.VALUE_OUTCOME, ("rintro ⟨v1, v2, h1⟩", "exact t.subset h1.1")),))
    x0, y0 = _lits(value)
    if not _is_fundamental(d, x0, y0):
        raise LeanOpError("value_disagrees", f"{op}: ({x0}, {y0}) is not the least positive solution for D = {d}")
    proof = recipe("pell_fundamental", d=Term(td, ATOM), y0=Term(str(y0), ATOM))
    return LeanBuilt(least, tuple(proof), uniqueness_proof=_U_PAIR_LEAST, others=((_NO_SOLUTION, empty),),
                     refutes=((_NO_SOLUTION, ("exact fun h => h.subset t.1",)),))


@_lean_op("pell_fundamental_solution", ("n",), LANE_TYPED, "ℕ ; ℕ",
          "the least positive solution of x² = D·y² + 1 for a non-square D, `IsLeast` over ℕ × ℕ, by "
          "`recipe(\"pell_fundamental\")` (lean-recipes.md F-2) (question words: fundamental, smallest positive "
          "solution, target the fundamental solution); ref: D")
def _pell_fundamental_solution(args, value):
    op = "pell_fundamental_solution"
    (d,) = signed_ints(op, args)
    if d < 2 or isqrt(d) ** 2 == d:
        raise LeanOpError("op_arg_type", f"{op}: D = {d} must be a non-square ≥ 2")
    (td,) = signed_terms(args)
    st = _statement("value", "IsLeast", NO_BINDERS, (f"IsLeast {_pell_set(td)} (", _h(1), ", ", _h(2), ")"),
                    list(value), "ℕ ; ℕ")
    x0, y0 = (int(h) for h in st.holes)
    if not _is_fundamental(d, x0, y0):
        raise LeanOpError("value_disagrees", f"{op}: ({x0}, {y0}) is not the least positive solution for D = {d}")
    proof = recipe("pell_fundamental", d=Term(td, ATOM), y0=Term(str(y0), ATOM))
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_PAIR_LEAST)


@verdict_op("pell_negative_d", ("n",), (_NO_SOLUTION,),
            "x² − D·y² = 1 with D < 0 has no solution in positive integers: x² + |D|·y² = 1 with x, y ≥ 1 is too big "
            "(`nlinarith`) (question words: the Pell equation with a negative coefficient, fundamental solution or "
            "no solution); ref: D")
def _pell_negative_d(args, outcome, value):
    op = "pell_negative_d"
    refuse_holes(op, value)
    (d,) = signed_ints(op, args)
    check_decided(op, outcome, _NO_SOLUTION if d < 0 else None, (_NO_SOLUTION,), f"D = {d}")
    (td,) = signed_terms(args)
    st = prop_statement(f"{{(x, y) : ℤ × ℤ | 0 < x ∧ 0 < y ∧ x ^ 2 - ({td}) * y ^ 2 = 1}} = ∅")
    proof = ("ext ⟨x, y⟩", "constructor", "· rintro ⟨h1, h2, h3⟩", "  nlinarith", "· intro h4", "  aesop")
    return build_verdict(op, outcome, {_NO_SOLUTION: st}, {_NO_SOLUTION: proof}, None)


@_lean_op("pell_next", ("n", "n", "n"), LANE_TYPED, "ℕ ; ℕ",
          "the next Pell solution above a given one (x₀, y₀): `IsLeast` over the solutions with x > x₀ and y > y₀; "
          "below it, (x₀y − y₀x, x₀x − D·y₀y) would be a smaller positive solution (question words: from the "
          "minimal solution, construct the next positive solution); refs: x₀, y₀, D")
def _pell_next(args, value):
    op = "pell_next"
    x0, y0, d = signed_ints(op, args)
    if not _is_fundamental(d, x0, y0):
        raise LeanOpError("op_arg_type", f"{op}: ({x0}, {y0}) is not the fundamental solution for D = {d}")
    tx, ty, td = signed_terms(args)
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {_pell_set(td, f'{tx} < x ∧ {ty} < y')} (", _h(1), ", ", _h(2), ")"), list(value),
                    "ℕ ; ℕ")
    _disagree(op, (x0 * x0 + d * y0 * y0, 2 * x0 * y0), tuple(int(h) for h in st.holes))
    proof = ("refine ⟨by norm_num, ?_⟩", "rintro ⟨x, y⟩ ⟨h1, h2, h3⟩",
             f"have h4 : ∀ k < {ty}, 0 < k → ¬ IsSquare ({td} * k ^ 2 + 1) := by decide +kernel",
             "have h5 : ?2 ≤ y := by", "  by_contra h6", f"  have h7 : {ty} * x < {tx} * y := by nlinarith",
             f"  have h8 : {td} * {ty} * y < {tx} * x := by nlinarith", f"  have h9 : {tx} * y < {ty} * x + {ty} := by nlinarith",
             f"  exact h4 ({tx} * y - {ty} * x) (by omega) (by omega) ⟨{tx} * x - {td} * {ty} * y, by zify [h7.le, h8.le] "
             "at h3 ⊢; linear_combination -h3⟩",
             "exact ⟨by nlinarith, h5⟩")
    return LeanBuilt(st, tuple(ln.replace("?2", st.holes[1]) for ln in proof), uniqueness_proof=_U_PAIR_LEAST)


@_lean_op("pell_residues", ("n", "n"), "tuple", "ℕ × ℕ",
          "the fundamental Pell solution, then its residues: `∃ x y` names the least solution, whose search bound "
          "is decided, and the pair of residues is decided (question words: smallest positive solution, compute "
          "(x mod m, y mod m)); refs: D, m")
def _pell_residues(args, value):
    op = "pell_residues"
    d, m = signed_ints(op, args)
    if d < 2 or isqrt(d) ** 2 == d or m < 1:
        raise LeanOpError("op_arg_type", f"{op}: D = {d} must be a non-square ≥ 2 and m = {m} ≥ 1")
    y0 = next((k for k in range(1, d + 1) if isqrt(d * k * k + 1) ** 2 == d * k * k + 1), None)
    if y0 is None:
        raise LeanOpError("op_arg_type", f"{op}: no solution with y ≤ D = {d} (the proof's search bound)")
    x0 = isqrt(d * y0 * y0 + 1)
    td, tm = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"∃ x y : ℕ, IsLeast {_pell_set(td)} (x, y) ∧ (x % {tm}, y % {tm}) = ", _Hole(1, True)),
                    _one(value), "ℕ × ℕ")
    _disagree(op, f"({x0 % m}, {y0 % m})", st.holes[0])
    # The `IsLeast` conjunct is the fundamental-solution recipe (F-2) after its own `refine`.
    least = recipe("pell_fundamental", d=Term(td, ATOM), y0=Term(str(y0), ATOM))
    proof = (f"refine ⟨{x0}, {y0}, ⟨by norm_num, ?_⟩, by decide +kernel⟩",) + tuple(least[1:])
    u = ("  intro v1 h\n  obtain ⟨x, y, h1, h2⟩ := h\n  obtain ⟨x', y', h3, h4⟩ := t\n"
         "  obtain ⟨rfl, rfl⟩ := Prod.mk.inj (h1.unique h3)\n  exact h2.symm.trans h4")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- x² = k·y² (23.14)

@verdict_op("square_multiplier_set", ("n",), (LS.VALUE_OUTCOME, _NO_SOLUTION),
            "x² = k·y² in positive integers: when k = s² the solutions are exactly x = s·y; otherwise √k is "
            "irrational and the set is empty (question words: every pair of positive integers with x² = k·y², "
            "describe all of them or no solution); ref: k", hole_type="ℕ")
def _square_multiplier_set(args, outcome, value):
    op = "square_multiplier_set"
    (k,) = signed_ints(op, args)
    if k < 1:
        raise LeanOpError("op_arg_type", f"{op}: k = {k} must be ≥ 1")
    root = isqrt(k)
    decided = LS.VALUE_OUTCOME if root * root == k else _NO_SOLUTION
    check_decided(op, outcome, decided, (LS.VALUE_OUTCOME, _NO_SOLUTION), f"{k}" + (f" = {root}²" if root * root == k
                                                                                    else " is not a square"))
    (tk,) = signed_terms(args)
    lhs = f"{{(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = {tk} * y ^ 2}}"
    empty = prop_statement(f"{lhs} = ∅")
    holes = [Lit("v1")] if outcome == _NO_SOLUTION else value
    line = _statement("value", "eq", NO_BINDERS, (f"{lhs} = {{(x, y) : ℕ × ℕ | 0 < y ∧ x = ", _h(1), " * y}"),
                      holes, "ℕ")
    if outcome == _NO_SOLUTION:
        refuse_holes(op, value)
        proof = ("ext ⟨x, y⟩", "constructor", "· rintro ⟨h1, h2⟩",
                 f"  apply irrational_sqrt_natCast_iff.2 (by decide +kernel : ¬ IsSquare {tk}) ⟨(x : ℚ) / y, ?_⟩",
                 f"  have h3 : (x : ℝ) ^ 2 = {tk} * (y : ℝ) ^ 2 := by exact_mod_cast h2", "  push_cast",
                 "  rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]", "  field_simp",
                 "· intro h4", "  aesop")
        refute = ("rintro ⟨v1, h1⟩",
                  "have h2 : ((v1, 1) : ℕ × ℕ) ∈ {(x, y) : ℕ × ℕ | 0 < y ∧ x = v1 * y} := ⟨by norm_num, by ring⟩",
                  "rw [← h1, t] at h2", "exact h2")
        return LeanBuilt(empty, proof, others=((LS.VALUE_OUTCOME, line),), refutes=((LS.VALUE_OUTCOME, refute),))
    _disagree(op, str(root), line.holes[0])
    proof = ("ext ⟨x, y⟩", "simp only [Set.mem_setOf_eq]", "constructor", "· rintro ⟨h1, h2⟩",
             "  exact ⟨h1, Nat.pow_left_injective (by norm_num : 2 ≠ 0) (h2.trans (by ring))⟩", "· rintro ⟨h1, rfl⟩",
             "  exact ⟨h1, by ring⟩")
    refute = ("intro h1", f"have h2 : ((?1, 1) : ℕ × ℕ) ∈ {lhs} := ⟨by norm_num, by norm_num⟩", "rw [h1] at h2",
              "exact h2")
    u = ("  intro v1 h\n  have h1 : ((?1, 1) : ℕ × ℕ) ∈ {(x, y) : ℕ × ℕ | 0 < y ∧ x = v1 * y} := by\n"
         "    rw [← h, t]\n    exact ⟨by norm_num, by ring⟩\n  simp only [Set.mem_setOf_eq] at h1\n  omega")
    return LeanBuilt(line, proof, uniqueness_proof=u, others=((_NO_SOLUTION, empty),), refutes=((_NO_SOLUTION, refute),))


@_lean_op("prime_multiplier_set", ("n",), LANE_TYPED, "Set (ℕ × ℕ)",
          "x² = p·y² for a prime p has no positive solution: x/y would be √p, which `Nat.Prime.irrational_sqrt` "
          "rules out (question words: all positive integers x, y with x^2 = p y^2, residue then descent); ref: p")
def _prime_multiplier_set(args, value):
    op = "prime_multiplier_set"
    (p,) = signed_ints(op, args)
    if p < 2 or any(p % d == 0 for d in range(2, isqrt(p) + 1)):
        raise LeanOpError("op_arg_type", f"{op}: {p} is not prime; the proof uses `Nat.Prime.irrational_sqrt`")
    (tp,) = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS, (f"{{(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = {tp} * y ^ 2}} = ", _h(1)),
                    _one(value), "Set (ℕ × ℕ)")
    _disagree(op, "∅", st.holes[0])
    proof = ("ext ⟨x, y⟩", "constructor", "· rintro ⟨h1, h2⟩",
             f"  apply Nat.Prime.irrational_sqrt (by norm_num : Nat.Prime {tp}) ⟨(x : ℚ) / y, ?_⟩",
             f"  have h3 : (x : ℝ) ^ 2 = {tp} * (y : ℝ) ^ 2 := by exact_mod_cast h2", "  push_cast",
             "  rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]", "  field_simp", "· intro h4",
             "  aesop")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- exponential equations aˣ + bʸ = N (16.16, 23.11)

def _exp_bound(base: int, n: int) -> int:
    """The least k with baseᵏ > n."""
    k = 0
    while base ** k <= n:
        k += 1
    return k


def _exp_solutions(a: int, b: int, n: int, lo: int = 0) -> set:
    return {(x, y) for x in range(lo, _exp_bound(a, n) + 1) for y in range(lo, _exp_bound(b, n) + 1)
            if a ** x + b ** y == n}


@_lean_op("exp_pairs", ("n", "n", "n"), LANE_TYPED, "Set (ℕ × ℕ)",
          "every (x, y) ∈ ℕ² with aˣ + bʸ = N: each power is below N, so x < the least k with aᵏ > N (and y "
          "likewise), and `interval_cases` checks the box (question words: exponential Diophantine equation, list "
          "the solutions, finite exponent bounds, x,y ≥ 0); refs: a, b, N")
def _exp_pairs(args, value):
    op = "exp_pairs"
    a, b, n = signed_ints(op, args)
    if a < 2 or b < 2 or n < 1:
        raise LeanOpError("op_arg_type", f"{op}: bases {a}, {b} must be ≥ 2 and N = {n} ≥ 1")
    ta, tb, tn = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS, (f"{{(x, y) : ℕ × ℕ | {ta} ^ x + {tb} ^ y = {tn}}} = ", _h(1)),
                    _one(value), "Set (ℕ × ℕ)")
    _disagree(op, LS.lean_literal(_exp_solutions(a, b, n), "Set (ℕ × ℕ)"), st.holes[0])
    ka, kb = _exp_bound(a, n), _exp_bound(b, n)
    proof = ("ext ⟨x, y⟩", "constructor", "· intro h1", "  simp only [Set.mem_setOf_eq] at h1",
             f"  have h2 : x < {ka} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le ({tb} ^ y)] "
             f": {ta} ^ x < {ta} ^ {ka})",
             f"  have h3 : y < {kb} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le ({ta} ^ x)] "
             f": {tb} ^ y < {tb} ^ {kb})",
             "  interval_cases x <;> interval_cases y <;> simp_all", "· intro h4", "  aesop")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


@_lean_op("exp_pairs_none_from", ("n", "n", "n", "n", "n"), LANE_TYPED, "Set (ℕ × ℕ)",
          "aˣ + bʸ = N with x, y ≥ L has no solution when the common factor of aᴸ and bᴸ leaves N: write x = L + n, "
          "y = L + m, and `omega` reads the divisibility (parity for 2ˣ + 2ʸ, mod 3 for 3ˣ + 3ʸ) (question words: "
          "x,y ≥ 1, parity or residue gate, reject); refs: L, L, a, b, N")
def _exp_pairs_none_from(args, value):
    op = "exp_pairs_none_from"
    lx, ly, a, b, n = signed_ints(op, args)
    if lx != ly or lx < 1 or a < 2 or b < 2:
        raise LeanOpError("op_arg_type", f"{op}: one lower bound ≥ 1 for both exponents and bases ≥ 2, got {args}")
    if _exp_solutions(a, b, n, lx):
        raise LeanOpError("value_disagrees", f"{op}: {a}^x + {b}^y = {n} has a solution with x, y ≥ {lx}")
    tl, _, ta, tb, tn = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"{{(x, y) : ℕ × ℕ | {tl} ≤ x ∧ {tl} ≤ y ∧ {ta} ^ x + {tb} ^ y = {tn}}} = ", _h(1)), _one(value),
                    "Set (ℕ × ℕ)")
    _disagree(op, "∅", st.holes[0])
    proof = ("ext ⟨x, y⟩", "constructor", "· rintro ⟨h1, h2, h3⟩", "  obtain ⟨n, rfl⟩ := Nat.exists_eq_add_of_le h1",
             "  obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le h2", "  rw [pow_add, pow_add] at h3", "  omega",
             "· intro h4", "  aesop")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


@_lean_op("exp_pairs_from", ("n", "n", "n", "n", "n"), LANE_TYPED, "Set (ℕ × ℕ)",
          "every (x, y) with x ≥ L₁, y ≥ L₂ and aˣ + bʸ = N: each power is below N, so x and y are bounded, and "
          "`interval_cases` checks the box (question words: integer solutions of a^x+b^y=N with x>=L1, y>=L2, a "
          "residue gate); refs: L₁, L₂, a, b, N")
def _exp_pairs_from(args, value):
    op = "exp_pairs_from"
    lx, ly, a, b, n = signed_ints(op, args)
    if lx < 0 or ly < 0 or a < 2 or b < 2 or n < 1:
        raise LeanOpError("op_arg_type", f"{op}: lower bounds ≥ 0, bases ≥ 2, N ≥ 1, got {lx}, {ly}, {a}, {b}, {n}")
    tlx, tly, ta, tb, tn = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"{{(x, y) : ℕ × ℕ | {tlx} ≤ x ∧ {tly} ≤ y ∧ {ta} ^ x + {tb} ^ y = {tn}}} = ", _h(1)),
                    _one(value), "Set (ℕ × ℕ)")
    want = {(x, y) for x, y in _exp_solutions(a, b, n) if x >= lx and y >= ly}
    _disagree(op, LS.lean_literal(want, "Set (ℕ × ℕ)"), st.holes[0])
    ka, kb = _exp_bound(a, n), _exp_bound(b, n)
    proof = ("ext ⟨x, y⟩", "constructor", "· rintro ⟨h1, h2, h3⟩",
             f"  have h4 : x < {ka} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le ({tb} ^ y)] "
             f": {ta} ^ x < {ta} ^ {ka})",
             f"  have h5 : y < {kb} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le ({ta} ^ x)] "
             f": {tb} ^ y < {tb} ^ {kb})",
             "  interval_cases x", "  all_goals interval_cases y", "  all_goals simp_all", "· intro h6", "  aesop")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- valuations (16.17, 16.19, 23.6)

def _v(p: int, n: int) -> int:
    k = 0
    while n and n % p == 0:
        n //= p
        k += 1
    return k


def _p2_valuation(op: str, args, value, even: bool) -> LeanBuilt:
    """`Odd b ∧ Even e ∧ padicValNat 2 (b ^ e - c) = v` (the LTE branch for p = 2) or, `even` False, the same with
    `Odd e` (the branch where v₂(bᵉ − 1) = v₂(b − 1)). `c` is the question's `1` when it writes it (four references),
    else the statement's own `1`."""
    nums = signed_ints(op, args)
    p, b, e = nums[:3]
    c = nums[3] if len(nums) == 4 else 1
    if p != 2 or b % 2 == 0 or b < 3 or e < 1 or (e % 2 == 0) != even or c != 1:
        raise LeanOpError("op_arg_type", f"{op}: p = 2, an odd base ≥ 3, an {'even' if even else 'odd'} exponent and "
                                         f"bᵉ − 1, got p = {p}, b = {b}, e = {e}, c = {c}")
    t = signed_terms(args)
    tp, tb, te = t[:3]
    tc = t[3] if len(t) == 4 else "1"
    st = _statement("value", "eq", NO_BINDERS, (f"Odd {tb} ∧ {'Even' if even else 'Odd'} {te} ∧ padicValNat {tp} "
                                                f"({tb} ^ {te} - {tc}) = ", _h(1)), _one(value), "ℕ")
    _disagree(op, _v(2, b ** e - 1), int(st.holes[0]))
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof="  intro v1 h\n  exact h.2.2.symm.trans t.2.2")


_P2_WHY = ("the p = 2 branch of LTE: an odd base and {parity} exponent, named in the statement, then v₂(bᵉ − 1) "
           "decided (question words: prime=2, base, exponent, the p=2 exception, valuation gate); refs: p, b, e{c}")
_lean_op("p2_lte_valuation", ("n", "n", "n"), "int", "ℕ", _P2_WHY.format(parity="an even", c=""))(
    lambda args, value: _p2_valuation("p2_lte_valuation", args, value, True))
_lean_op("p2_lte_valuation_c", ("n", "n", "n", "n"), "int", "ℕ",
         _P2_WHY.format(parity="an even", c=", and the 1 of bᵉ − 1 the question writes"))(
    lambda args, value: _p2_valuation("p2_lte_valuation_c", args, value, True))
_lean_op("p2_odd_exponent_valuation", ("n", "n", "n"), "int", "ℕ", _P2_WHY.format(parity="an odd", c=""))(
    lambda args, value: _p2_valuation("p2_odd_exponent_valuation", args, value, False))


@_lean_op("power_difference_valuation", ("n", "n", "n"), "int", "ℕ",
          "vₚ(bᵉ − 1), decided (question words: the 2-adic valuation, the exponent of p in bᵉ − 1, the largest k "
          "with pᵏ dividing it); refs: p, b, e")
def _power_difference_valuation(args, value):
    op = "power_difference_valuation"
    p, b, e = signed_ints(op, args)
    if p < 2 or b < 2 or e < 1:
        raise LeanOpError("op_arg_type", f"{op}: p ≥ 2, b ≥ 2, e ≥ 1, got {p}, {b}, {e}")
    tp, tb, te = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS, (f"padicValNat {tp} ({tb} ^ {te} - 1) = ", _h(1)), _one(value), "ℕ")
    _disagree(op, _v(p, b ** e - 1), int(st.holes[0]))
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


_LTE_APPLIES = "LTE applies"
_LTE_INVALID = "LTE invalid"


@verdict_op("lte_odd_branch", ("n", "n", "n"), (_LTE_APPLIES, _LTE_INVALID),
            "the odd-prime LTE lemma vₚ(bᵉ − 1) = vₚ(b − 1) + vₚ(e) needs p an odd prime, p | b − 1, p ∤ b and e ≠ 0; "
            "the conjunction or its negation is decided (question words: does the LTE branch apply, check the "
            "hypotheses, LTE applies or LTE invalid); refs: p, b, e")
def _lte_odd_branch(args, outcome, value):
    op = "lte_odd_branch"
    refuse_holes(op, value)
    p, b, e = signed_ints(op, args)
    if p < 0 or b < 1 or e < 0:
        raise LeanOpError("op_arg_type", f"{op}: p ≥ 0, b ≥ 1, e ≥ 0, got {p}, {b}, {e}")
    prime = p >= 2 and all(p % d for d in range(2, isqrt(p) + 1))
    holds = prime and p % 2 == 1 and (b - 1) % p == 0 and b % p != 0 and e != 0
    check_decided(op, outcome, _LTE_APPLIES if holds else _LTE_INVALID, (_LTE_APPLIES, _LTE_INVALID),
                  f"p = {p}, b = {b}, e = {e}")
    tp, tb, te = signed_terms(args)
    conj = Term(f"Nat.Prime {tp} ∧ Odd {tp} ∧ {tp} ∣ {tb} - 1 ∧ ¬ {tp} ∣ {tb} ∧ {te} ≠ 0", AND)
    statements = {_LTE_APPLIES: verdict(conj, True), _LTE_INVALID: verdict(conj, False)}
    return build_verdict(op, outcome, statements, {outcome: ("decide +kernel",)}, None)


@_lean_op("multiplicity", ("n", "n"), LANE_TYPED, "ℕ∞",
          "the p-adic valuation as `emultiplicity p n`: finite (`emultiplicity_eq_coe`, both conditions decided) for "
          "n ≠ 0, ⊤ for n = 0 (`emultiplicity_zero`) (question words: p-adic valuation v_p(n), the exponent of p "
          "in n, or undefined); refs: p, n")
def _multiplicity(args, value):
    op = "multiplicity"
    p, n = signed_ints(op, args)
    if p < 2 or n < 0:
        raise LeanOpError("op_arg_type", f"{op}: p ≥ 2 and n ≥ 0, got {p}, {n}")
    tp, tn = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS, (f"emultiplicity {tp} ({tn} : ℕ) = ", _h(1)), _one(value), "ℕ∞")
    _disagree(op, "⊤" if n == 0 else str(_v(p, n)), st.holes[0])
    proof = (f"exact emultiplicity_zero {tp}",) if n == 0 else (
        "exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩",)
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


@_lean_op("power_order_mod_two_power", ("n", "n", "n"), "int", "ℕ",
          "the least e ≥ 1 with pᵏ | bᵉ − 1: `IsLeast`, the witness and every smaller e decided (question words: "
          "least positive exponent, smallest e with bᵉ ≡ 1 mod 2ᵏ); refs: p, k, b")
def _power_order_mod_two_power(args, value):
    op = "power_order_mod_two_power"
    p, k, b = signed_ints(op, args)
    if p < 2 or k < 1 or b < 2 or gcd(b, p) != 1:
        raise LeanOpError("op_arg_type", f"{op}: p ≥ 2, k ≥ 1, b ≥ 2 coprime to p, got {p}, {k}, {b}")
    tp, tk, tb = signed_terms(args)
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {{e : ℕ | 0 < e ∧ {tp} ^ {tk} ∣ {tb} ^ e - 1}} ", _Hole(1, True)), _one(value), "ℕ")
    order = next(e for e in range(1, p ** k + 1) if pow(b, e, p ** k) == 1)
    _disagree(op, str(order), st.holes[0])
    proof = ("refine ⟨by decide +kernel, fun (e : ℕ) h1 => ?_⟩",
             f"have h2 : ∀ e < {order}, 0 < e → ¬ {tp} ^ {tk} ∣ {tb} ^ e - 1 := by decide +kernel",
             "exact not_lt.1 fun h3 => h2 e h3 h1.1 h1.2")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LEAST)


# ---------------------------------------------------------------- sums of two squares (16.24, 16.25, 23.10)

def _two_square_pairs(n: int) -> set:
    return {(x, y) for y in range(isqrt(n) + 1) for x in range(y + 1) if x * x + y * y == n}


@_lean_op("two_square_pairs", ("n",), LANE_TYPED, "Set (ℕ × ℕ)",
          "every 0 ≤ x ≤ y with x² + y² = N: y ≤ ⌊√N⌋ bounds the search, `interval_cases` checks it (question "
          "words: all pairs of integers 0 <= x <= y with x^2+y^2 = N, or no solution); ref: N")
def _two_square_pairs_op(args, value):
    op = "two_square_pairs"
    (n,) = signed_ints(op, args)
    if not 0 <= n <= 10 ** 6:
        raise LeanOpError("op_arg_type", f"{op}: N = {n} is outside 0..10^6")
    (tn,) = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS, (f"{{(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = {tn}}} = ", _h(1)),
                    _one(value), "Set (ℕ × ℕ)")
    _disagree(op, LS.lean_literal(_two_square_pairs(n), "Set (ℕ × ℕ)"), st.holes[0])
    proof = ("ext ⟨x, y⟩", "constructor", "· rintro ⟨h1, h2⟩", f"  have h3 : y ≤ {isqrt(n)} := by nlinarith",
             "  interval_cases y <;> interval_cases x <;> simp_all", "· intro h4", "  aesop")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


def _zero_term(var: str):
    def build(args, value):
        op = f"zero_term_square_{var}"
        (n,) = signed_ints(op, args)
        if not 0 <= n <= 10 ** 12:
            raise LeanOpError("op_arg_type", f"{op}: N = {n} is outside 0..10^12")
        (tn,) = signed_terms(args)
        eq = f"{var} ^ 2 + 0 ^ 2 = {tn}" if var == "x" else f"0 ^ 2 + {var} ^ 2 = {tn}"
        st = _statement("value", "eq", NO_BINDERS, (f"{{{var} : ℕ | {eq}}} = ", _h(1)), _one(value), "Set ℕ")
        root = isqrt(n)
        _disagree(op, LS.lean_literal({root} if root * root == n else set(), "Set ℕ"), st.holes[0])
        low = isqrt(n - 1) + 1 if n >= 1 else 0
        # F-9 (lean-recipes.md §4): the intro states the membership's meaning; no `have` restates `h1`
        proof = (f"ext {var}", "constructor", f"· intro (h1 : {eq})", f"  have h2 : {var} ≤ {root} := by nlinarith",
                 f"  have h3 : {low} ≤ {var} := by nlinarith", "  simp", "  omega", "· intro h4", "  simp_all")
        return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)
    return build


_ZERO_WHY = ("x² + y² = N with one coordinate 0 is a square test: the other coordinate is ⌊√N⌋ when that squares to "
             "N, bounded above and below by `nlinarith` (question words: set {z}=0, which natural number solves it, "
             "or no solution); ref: N")
_lean_op("zero_term_square_x", ("n",), LANE_TYPED, "Set ℕ", _ZERO_WHY.format(z="y"))(_zero_term("x"))
_lean_op("zero_term_square_y", ("n",), LANE_TYPED, "Set ℕ", _ZERO_WHY.format(z="x"))(_zero_term("y"))


@_lean_op("two_square_residue_obstruction", ("n", "n"), "int", "ℕ",
          "N mod m names a residue no sum of two squares of `ZMod m` reaches, so no x, y exist; both decided "
          "(question words: forbidden residue mod 4 or mod 8, obstruct the two-square representation); refs: N, m")
def _two_square_residue_obstruction(args, value):
    op = "two_square_residue_obstruction"
    n, m = signed_ints(op, args)
    if n < 0 or not 2 <= m <= 64:
        raise LeanOpError("op_arg_type", f"{op}: N ≥ 0 and 2 ≤ m ≤ 64 (`decide` over (ZMod m)²), got {n}, {m}")
    if any((x * x + y * y) % m == n % m for x in range(m) for y in range(m)):
        raise LeanOpError("op_arg_type", f"{op}: {n} mod {m} is a sum of two squares; the obstruction fails")
    tn, tm = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"{tn} % {tm} = ", _h(1), f" ∧ ¬ ∃ x y : ZMod {tm}, x ^ 2 + y ^ 2 = {tn}"), _one(value), "ℕ")
    _disagree(op, n % m, int(st.holes[0]))
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof="  intro v1 h\n  exact h.1.symm.trans t.1")


@_lean_op("two_square_prime_obstruction", ("n", "n", "n"), LANE_TYPED, "Finset ℕ",
          "Fermat's two-square criterion: the primes p ≡ 3 (mod 4) at an odd power in N block every x² + y² = N; "
          "their set and the non-representation are decided (question words: blocking 3-mod-4 prime factor, odd "
          "power, two-square test); refs: N, the residue 3, the modulus 4")
def _two_square_prime_obstruction(args, value):
    op = "two_square_prime_obstruction"
    n, r, m = signed_ints(op, args)
    if (r, m) != (3, 4) or n < 2:
        raise LeanOpError("op_arg_type", f"{op}: the criterion is p ≡ 3 (mod 4) and N ≥ 2, got {r} mod {m}, N = {n}")
    tn, tr, tm = signed_terms(args)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"{{p ∈ Nat.primeFactors {tn} | p % {tm} = {tr} ∧ Odd (padicValNat p {tn})}} = ", _h(1),
                     f" ∧ ¬ ∃ x y : ℕ, {tn} = x ^ 2 + y ^ 2"), _one(value), "Finset ℕ")
    blocking, k, rest = set(), 2, n
    while k * k <= rest:
        if rest % k == 0:
            e = 0
            while rest % k == 0:
                rest //= k
                e += 1
            if k % 4 == 3 and e % 2:
                blocking.add(k)
        k += 1
    if rest > 1 and rest % 4 == 3:
        blocking.add(rest)
    if not blocking:
        raise LeanOpError("op_arg_type", f"{op}: {n} has no 3-mod-4 prime at an odd power; it is a sum of two squares")
    _disagree(op, LS.lean_literal(blocking, "Finset ℕ"), st.holes[0])
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof="  intro v1 h\n  exact h.1.symm.trans t.1")


# ---------------------------------------------------------------- Vieta descent (23.8)

def _least_root_proof(var: str, smaller: int, other: int, excluded: bool) -> tuple:
    return tuple(recipe("quadratic_least_root", var=var, roots=[Term(str(smaller), ATOM), Term(str(other), ATOM)],
                        excluded=excluded))


def _check_roots(op: str, s: int, p: int, r: int) -> int:
    """The second root s − r of v² − s·v + p = 0 given the root r, checked: r is a root and s − r < r."""
    if r * r - s * r + p != 0:
        raise LeanOpError("op_arg_type", f"{op}: {r} is not a root of v^2 - {s}v + {p}")
    if not s - r < r:
        raise LeanOpError("op_arg_type", f"{op}: the second root {s - r} is not below the given root {r}")
    return s - r


@_lean_op("vieta_second_root", ("n", "n", "n"), "int", "ℤ",
          "the root of v² − s·v + p = 0 other than the given r: `IsLeast` over the roots ≠ r, factored by "
          "`linear_combination` (question words: Vieta relations sum, product, root; the second root of the "
          "descent); refs: s, p, r")
def _vieta_second_root(args, value):
    op = "vieta_second_root"
    s, p, r = signed_ints(op, args)
    other = _check_roots(op, s, p, r)
    ts, tp, tr = signed_terms(args)
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {{v : ℤ | v ^ 2 - {ts} * v + {tp} = 0 ∧ v ≠ {tr}}} ", _Hole(1, True)), _one(value), "ℤ")
    _disagree(op, other, int(st.holes[0]))
    return LeanBuilt(st, _least_root_proof("v", other, r, True), uniqueness_proof=_U_LEAST)


@_lean_op("vieta_partner_root", ("n", "n"), "int", "ℤ",
          "the root paired with r when the root sum is s: the product is s·r − r², written out, so the quadratic "
          "is the question's two numbers (question words: root sum, move from root r to its smaller partner, "
          "paired with); refs: s, r")
def _vieta_partner_root(args, value):
    op = "vieta_partner_root"
    s, r = signed_ints(op, args)
    other = _check_roots(op, s, s * r - r * r, r)
    ts, tr = signed_terms(args)
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {{v : ℤ | v ^ 2 - {ts} * v + ({ts} * {tr} - {tr} ^ 2) = 0 ∧ v ≠ {tr}}} ", _Hole(1, True)),
                    _one(value), "ℤ")
    _disagree(op, other, int(st.holes[0]))
    return LeanBuilt(st, _least_root_proof("v", other, r, True), uniqueness_proof=_U_LEAST)


@_lean_op("monic_quadratic_least_root", ("v", "n", "n", "n", "n"), "int", "ℤ",
          "the least root of the monic quadratic the question writes, `t^2 − s·t + p = 0` with two integer roots: "
          "`IsLeast` over its roots, factored by `linear_combination` (question words: given one root of, produce "
          "the smaller second root); refs: the variable, the exponent 2, s, p, the 0 on the right")
def _monic_quadratic_least_root(args, value):
    op = "monic_quadratic_least_root"
    var = args[0].name
    two, s, p, zero = signed_ints(op, args[1:])
    if (two, zero) != (2, 0):
        raise LeanOpError("op_arg_type", f"{op}: the question must write {var}^2 − s{var} + p = 0, got exponent {two}, "
                                         f"right side {zero}")
    disc = s * s - 4 * p
    root = isqrt(disc) if disc >= 0 else -1
    if root < 1 or root * root != disc or (s - root) % 2:
        raise LeanOpError("op_arg_type", f"{op}: {var}^2 − {s}{var} + {p} has no two distinct integer roots")
    small, large = (s - root) // 2, (s + root) // 2
    t2, ts, tp, t0 = signed_terms(args[1:])
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {{{var} : ℤ | {var} ^ {t2} - {ts} * {var} + {tp} = {t0}}} ", _Hole(1, True)), _one(value),
                    "ℤ")
    _disagree(op, small, int(st.holes[0]))
    return LeanBuilt(st, _least_root_proof(var, small, large, False), uniqueness_proof=_U_LEAST)
