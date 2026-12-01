"""Lean ops of the rounded-closure stages of bands 50-52 (Spec 03, W-RC50).

Bands 50-52 are the number-theory and analysis six-packs of `generators/rounded_closure_bandc.py`: valuations,
multiplicative orders, power residues, divisor functions, congruence systems, descents, Vieta roots, Pell
compositions, ε-N and ε-δ witnesses, continuity classes, interval bounds and geometric series. Their questions
write the data in prose (`p=2, n=48`, `x≡0 \\pmod{6}`, `a_n=2+3/(n+3), ε=1/4`) and hold no `$...$` span, so every
op reads question numbers (`nN`). The core sentence and the data line restate some numbers (`Multiplicative order
of 5 modulo 18. Given a=5, n=18.`); an op takes both copies and refuses a question whose copies differ
(`op_arg_type`), so the statement is the object the question states, not a reading of one copy. Each op computes
the answer from the question's numbers and refuses a guess that names another value (`value_disagrees`) or
another outcome (`verdict_disagrees`), so a false statement never reaches the kernel.

| op | stage | statement |
|---|---|---|
| `power_difference_multiplicity` | 50.1 | `emultiplicity p (a ^ e - b ^ e : ℕ) = ?1` (the LTE question; the op checks the LTE premise) |
| `multiplicative_order` | 50.2 | `IsLeast {v : ℕ \\| 0 < v ∧ a ^ v % n = 1} ?1` |
| `multiplicative_order_or_undefined` | 50.2.1 | the same, or `{v : ℕ \\| 0 < v ∧ a ^ v % n = 1} = ∅` (label `undefined`) |
| `order_against_claim` | 50.2.2 | the order, and the claimed exponent is a period: `… ∧ a ^ c % n = 1` |
| `zpowers_index` | 50.2.3 | `(Subgroup.zpowers u).index = ?1` for the unit `u` of `ZMod n` with `↑u = a` |
| `power_cycle_length` | 50.2.4 | `((Finset.range n).image fun v : ℕ => a ^ v % n).card = ?1` |
| `coprime_power_residue` | 50.3, 50.3.2 | `Nat.Coprime a n ∧ a ^ E % n = ?1` (the value form of `euler_residue`, STYLE §5.6) |
| `totient_value`, `divisor_count`, `divisor_sum` | 50.6 | `Nat.totient n`, `(Nat.divisors n).card`, `∑ d ∈ Nat.divisors n, d` (the `phi_tau_sigma` forms) |
| `coprime_divisor_count`, `coprime_divisor_sum` | 51.4 | `Nat.Coprime m n ∧ …` of `m * n` |
| `least_crt_or_none` | 51.1 | `crt_least`'s `IsLeast {x : ℕ \\| …}`, or `∀ x : ℕ, … ↔ False` (label `none`, STYLE §5.6) |
| `crt_least_positive_divisor_count` | 51.6 | `∃ y : ℕ, IsLeast {x : ℕ \\| 0 < x ∧ …} y ∧ (Nat.divisors y).card = ?1` (W-GFIX39) |
| `euclid_terminal_entry`, `euclid_terminal_pair` | 51.2, 51.2.4 | `∃ k : ℕ, (fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[k] (a, b) = (?1, 0)` (`(?1, ?2)`) |
| `euclid_step_count` | 51.2.2 | `IsLeast {v : ℕ \\| ((fun p : ℕ × ℕ => (p.2, p.1 % p.2))^[v] (a, b)).2 = 0} ?1` |
| `halving_steps` | 51.2.1 | `IsLeast {v : ℕ \\| (fun x : ℕ => x / 2)^[v] n = 1} ?1` |
| `division_descent_depth` | 51.2.3 | `IsLeast {v : ℕ \\| ¬ p ∣ (fun x : ℕ => x / p)^[v] n} ?1` |
| `vieta_cofactor_root` | 51.3.1 | `∀ x : ℤ, x ^ 2 - S * x + P = (x - r) * (x - ?1)` |
| `integer_roots_or_none` | 51.3.2 | `{x : ℤ \\| x ^ 2 - S * x + P = 0} = ?1` (a set, `∅` for `none`, STYLE §5.6) |
| `pell_square_step` | 51.5 | `(⟨x, y⟩ : Zsqrtd D) ^ 2 = ⟨?1, ?2⟩` |
| `pell_compose` | 51.5.3 | `(⟨x₀, y₀⟩ * ⟨x, y⟩ : Zsqrtd D) = ⟨?1, ?2⟩` |
| `pell_first_or_undefined` | 51.5.1 | `pell_first`'s statements under the lane's label `undefined` |
| `least_epsilon_index` | 52.1 | `IsLeast {N : ℕ \\| ∀ n : ℕ, N ≤ n → \\|(L + c / (n + s) : ℝ) - L\\| < 1 / e} ?1` |
| `linear_delta_or_any` | 52.3 | `IsGreatest {δ : ℝ \\| 0 < δ ∧ ∀ x a : ℝ, \\|x - a\\| < δ → \\|f x - f a\\| < ε} ?1`, or every δ works (`any`) |
| `continuity_class` | 52.4 | `f c = v → ContinuousAt f c`, `… → ¬ ContinuousAt f c ∧ ContinuousAt (Function.update f c L) c`, or `… → ¬ ∃ M, …` |
| `interval_sup_*`, `interval_inf_*` | 52.5 | `IsGreatest`/`IsLeast` of the interval (attained), or `IsLUB`/`IsGLB` and `∉` (approached) |
| `geometric_sum_or_diverges` | 52.6.1 | `HasSum (fun n : ℕ => a * (p / r : ℝ) ^ n) ?1`, or `¬ Summable …` (label `diverges`) |
| `finite_geometric_sum` | 52.6.2 | `∑ i ∈ Finset.range k, a * (1 / r : ℚ) ^ i = ?1` |

Reused, not redefined (STYLE §5.6, one op per concept): 50.1 `multiplicity` (the valuation of n), 50.3.1 `fermat_residue`, 51.3/51.3.3/51.3.4
`vieta_second_root`, 51.5.2 `pell_fundamental_solution`, 51.5.4 `pell_next` (`lean_numtheory.py`); the value
outcome of `least_crt_or_none` is `lean_meta.crt_least`'s statement and proof, and `pell_first_or_undefined` is
`lean_numtheory.pell_first` with the lane's label. Every reused op refuses a wrong guess (`_disagree` in each).
"""
from __future__ import annotations

import math
from dataclasses import replace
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
    _Hole,
    _lean_op,
    _one,
    _statement,
    structure_terms,
)
from olympiad_data.tool_records.ops.lean_proof import check_decided, prop_statement, refuse_holes, signed_ints

_U_EQ = "  intro v1 h\n  exact h.symm.trans t"
_U_LEAST = "  intro v1 h\n  exact h.unique t"
_U_FIRST = "  intro v1 h\n  exact h.1.unique t.1"


# ---------------------------------------------------------------- shared checks

def _disagree(op: str, want, got) -> None:
    """Refuse a guess that is not the value the question's references give."""
    if want != got:
        raise LeanOpError("value_disagrees", f"{op}: the question gives {want}; the guess is {got}")


def _guess(op: str, value, count: int) -> list:
    """The rationals a lane-typed guess writes in its `count` holes (`Lit` texts `3`, `-7`, `3 / 5`)."""
    vals = _one(value)
    if len(vals) != count:
        raise LeanOpError("op_typing", f"{op} takes {count} hole(s), got {len(vals)}")
    out = []
    for v in vals:
        text = (v.text if isinstance(v, Lit) else str(v)).replace(" ", "").replace("(", "").replace(")", "")
        try:
            out.append(Fraction(text))
        except ValueError:
            raise LeanOpError("op_value", f"{op}: the hole {text!r} is not a rational literal") from None
    return out


def _same(op: str, nums: list, what: str) -> int:
    """The one value a question writes several times (the core sentence and the data line)."""
    if len(set(nums)) != 1:
        raise LeanOpError("op_arg_type", f"{op}: the question writes {what} as {nums}, not one value")
    return nums[0]


def _restated(op: str, args, count: int) -> list:
    """`count` numbers that the question writes twice, in the same order (`a, n` then `a=, n=`)."""
    nums = signed_ints(op, args)
    if len(nums) != 2 * count or nums[:count] != nums[count:]:
        raise LeanOpError("op_arg_type", f"{op}: the core sentence and the data line give {nums[:count]} and "
                                         f"{nums[count:]}, not one instance")
    return nums[:count]


def _prime(n: int) -> bool:
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))


def _vp(n: int, p: int) -> int:
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def _arg(x) -> str:
    """A rational in argument position: `3`, `(-3)`, `(3 / 5)`, `(-3 / 5)` (STYLE §5.2)."""
    x = Fraction(x)
    text = str(x.numerator) if x.denominator == 1 else f"{x.numerator} / {x.denominator}"
    return f"({text})" if x < 0 or x.denominator != 1 else text


# ---------------------------------------------------------------- 50.1: p-adic valuations

@_lean_op("power_difference_multiplicity", ("n",) * 9, LANE_TYPED, "ℕ∞",
          "vₚ(aᵉ − bᵉ) in the `emultiplicity` form of `multiplicity` (the valuation lanes of 50.1 share it): the op "
          "checks the lifting-the-exponent premise the question invokes (p an odd prime, p | a − b, p ∤ a, p ∤ b) "
          "and both conditions of `emultiplicity_eq_coe` are decided (question words: compute v_p of a^n−b^n by "
          "LTE); refs: p, a, e, b, e of the sentence, then the data line's p, a, b, n")
def _power_difference_multiplicity(args, value):
    op = "power_difference_multiplicity"
    p, a, e, b, e2, p2, a2, b2, e3 = signed_ints(op, args)
    if (p, a, b, e) != (p2, a2, b2, e3) or e2 != e:
        raise LeanOpError("op_arg_type", f"{op}: the sentence v_{p}({a}^{e}−{b}^{e2}) and the data p={p2}, a={a2}, "
                                         f"b={b2}, n={e3} are not one instance")
    if not (_prime(p) and p % 2 and a > b > 0 and (a - b) % p == 0 and a % p and b % p and e >= 1):
        raise LeanOpError("op_arg_type", f"{op}: the LTE premise fails for p = {p}, a = {a}, b = {b}, n = {e}")
    _disagree(op, [Fraction(_vp(a ** e - b ** e, p))], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS, (f"emultiplicity {p} ({a} ^ {e} - {b} ^ {e} : ℕ) = ", _h(1)),
                    _one(value), "ℕ∞")
    return LeanBuilt(st, ("exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩",),
                     uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 50.2: multiplicative orders

def _order(a: int, n: int) -> int | None:
    """The least v > 0 with aᵛ ≡ 1 (mod n); None when gcd(a, n) > 1."""
    if math.gcd(a, n) != 1:
        return None
    return next(v for v in range(1, n + 1) if pow(a, v, n) == 1)


def _order_set(a: int, n: int) -> str:
    return f"{{v : ℕ | 0 < v ∧ {a} ^ v % {n} = 1}}"


def _order_parts(a: int, n: int) -> tuple:
    return (f"IsLeast {_order_set(a, n)} ", _Hole(1, True))


def _order_proof(a: int, n: int, order: int) -> tuple:
    return ("refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩",
            f"have h2 : ∀ v < {order}, 0 < v → {a} ^ v % {n} ≠ 1 := by decide +kernel",
            "exact not_lt.1 fun h3 => h2 v h3 h1.1 h1.2")


def _unit_order(op: str, args, least_base: int = 1) -> tuple:
    a, n = _restated(op, args, 2)
    if not 2 <= n <= 1000 or not least_base <= a < n:
        raise LeanOpError("op_arg_type", f"{op}: the base a = {a} and the modulus n = {n} must have "
                                         f"{least_base} ≤ a < n ≤ 1000")
    return a, n


@_lean_op("multiplicative_order", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the multiplicative order of a unit a modulo n is the least v > 0 with aᵛ % n = 1: `IsLeast`, the witness "
          "and every smaller v decided (question words: multiplicative order of a modulo n); refs: a, n, then the "
          "data line's a, n")
def _multiplicative_order(args, value):
    op = "multiplicative_order"
    a, n = _unit_order(op, args)
    order = _order(a, n)
    if order is None:
        raise LeanOpError("op_arg_type", f"{op}: gcd({a}, {n}) > 1, so {a} has no order modulo {n}")
    _disagree(op, [Fraction(order)], _guess(op, value, 1))
    st = _statement("value", "IsLeast", NO_BINDERS, _order_parts(a, n), _one(value), "ℕ")
    return LeanBuilt(st, _order_proof(a, n, order), uniqueness_proof=_U_LEAST)


_UNDEFINED = "undefined"


@_lean_op("multiplicative_order_or_undefined", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the order of a modulo n when gcd(a, n) = 1 (`IsLeast`, decided), else no v > 0 has aᵛ % n = 1: a common "
          "factor g of a and n divides every aᵛ, so aᵛ % n is a multiple of g (the set is `∅`, `omega`) (question "
          "words: order of a modulo n, guard coprimality); refs: a, n, then the data line's a, n", kind="verdict")
def _multiplicative_order_or_undefined(args, outcome, value):
    op = "multiplicative_order_or_undefined"
    a, n = _unit_order(op, args, least_base=0)  # a = 0 is a draw of 50.2.1: gcd(0, n) = n, no order
    order = _order(a, n)
    g = math.gcd(a, n)
    check_decided(op, outcome, LS.VALUE_OUTCOME if order is not None else _UNDEFINED,
                  (LS.VALUE_OUTCOME, _UNDEFINED), f"gcd({a}, {n}) = {g}")
    empty = prop_statement(f"{_order_set(a, n)} = ∅")

    def least(vals):
        return _statement("value", "IsLeast", NO_BINDERS, _order_parts(a, n), vals, "ℕ")

    if outcome == _UNDEFINED:
        refuse_holes(op, value)
        proof = ("ext v", "simp only [Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false]", "rintro ⟨h1, h2⟩",
                 f"have h3 : {g} ∣ {a} ^ v := Dvd.dvd.pow (by norm_num) h1.ne'", "omega")
        refute = ("rintro ⟨v1, h1⟩", "rw [t] at h1", "exact h1.1")
        return LeanBuilt(empty, proof, others=((LS.VALUE_OUTCOME, least([Lit("v1")])),),
                         refutes=((LS.VALUE_OUTCOME, refute),))
    _disagree(op, [Fraction(order)], _guess(op, value, 1))
    refute = ("intro h", "have h2 := t.1", "rw [h] at h2", "exact h2")
    return LeanBuilt(least(value), _order_proof(a, n, order), uniqueness_proof=_U_LEAST,
                     others=((_UNDEFINED, empty),), refutes=((_UNDEFINED, refute),))


@_lean_op("order_against_claim", ("n",) * 6, LANE_TYPED, "ℕ",
          "the true order of a modulo n, `IsLeast` as `multiplicative_order`, beside the claimed exponent c, which "
          "is a period (aᶜ % n = 1) and not the least one (question words: give the true order of a modulo n, "
          "claim c); refs: a, n, c, then the data line's a, n, c")
def _order_against_claim(args, value):
    op = "order_against_claim"
    a, n, c = _restated(op, args, 3)
    if not 2 <= n <= 1000 or not 1 <= a < n:
        raise LeanOpError("op_arg_type", f"{op}: the base a = {a} and the modulus n = {n} must have 1 ≤ a < n ≤ 1000")
    order = _order(a, n)
    if order is None or c <= order or c % order:
        raise LeanOpError("op_arg_type", f"{op}: the claim {c} is not a period above the order of {a} mod {n}")
    _disagree(op, [Fraction(order)], _guess(op, value, 1))
    st = _statement("value", "IsLeast", NO_BINDERS, (*_order_parts(a, n), f" ∧ {a} ^ {c} % {n} = 1"), _one(value),
                    "ℕ")
    proof = ("refine ⟨⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩, by decide +kernel⟩",
             f"have h2 : ∀ v < {order}, 0 < v → {a} ^ v % {n} ≠ 1 := by decide +kernel",
             "exact not_lt.1 fun h3 => h2 v h3 h1.1 h1.2")
    return LeanBuilt(st, proof, uniqueness_proof=_U_FIRST)


@_lean_op("zpowers_index", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the index of the subgroup generated by the unit a of `ZMod n` is φ(n) / ord(a): Lagrange "
          "(`Subgroup.card_mul_index`), `Nat.card_zpowers`, the order decided by `orderOf_eq_iff`, and "
          "`ZMod.card_units_eq_totient` (question words: index of the subgroup generated by a modulo n); refs: a, "
          "n, then the data line's a, n")
def _zpowers_index(args, value):
    op = "zpowers_index"
    a, n = _unit_order(op, args)
    order = _order(a, n)
    if order is None:
        raise LeanOpError("op_arg_type", f"{op}: gcd({a}, {n}) > 1, so {a} is not a unit modulo {n}")
    phi = sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)
    _disagree(op, [Fraction(phi // order)], _guess(op, value, 1))
    binders = NO_BINDERS.data("a", f"(ZMod {n})ˣ").hyp(Term(f"(a : ZMod {n}) = {a}", REL))
    st = _statement("value", "eq", binders, ("(Subgroup.zpowers a).index = ", _h(1)), _one(value), "ℕ")
    proof = (f"have h2 : orderOf a = {order} := by",
             "  rw [← orderOf_units, h1, orderOf_eq_iff (by norm_num)]", "  decide +kernel",
             "have h3 := (Subgroup.zpowers a).card_mul_index",
             "rw [Nat.card_zpowers, h2, Nat.card_eq_fintype_card, ZMod.card_units_eq_totient] at h3",
             f"have h4 : Nat.totient {n} = {phi} := by decide +kernel", "omega")
    u = (f"  intro v1 h\n  have h2 := h (ZMod.unitOfCoprime {a} (by norm_num)) rfl\n"
         f"  have h3 := t (ZMod.unitOfCoprime {a} (by norm_num)) rfl\n  exact h2.symm.trans h3")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("power_cycle_length", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the power cycle of a modulo n is the set of its powers aᵛ % n; for a unit it returns to 1 after ord(a) "
          "steps, so v < n reaches all of them: its size, decided (question words: length of the power cycle of a "
          "modulo n); refs: a, n, then the data line's a, n")
def _power_cycle_length(args, value):
    op = "power_cycle_length"
    a, n = _unit_order(op, args)
    order = _order(a, n)
    if order is None:
        raise LeanOpError("op_arg_type", f"{op}: gcd({a}, {n}) > 1, so the powers of {a} never return to 1")
    _disagree(op, [Fraction(len({pow(a, v, n) for v in range(n)}))], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS, (f"((Finset.range {n}).image fun v : ℕ => {a} ^ v % {n}).card = ", _h(1)),
                    _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 50.3, 50.3.2: a power residue behind the Euler gate

@_lean_op("coprime_power_residue", ("n",) * 6, LANE_TYPED, "ℕ",
          "Fermat's and Euler's theorems reduce aᴱ mod n when gcd(a, n) = 1: the statement names the gate and "
          "decides the residue (the value form of `euler_residue`, STYLE §5.6) (question words: compute or reduce "
          "a^E mod n by Euler, route a power theorem); refs: a, E, n, then the data line's a, E, n")
def _coprime_power_residue(args, value):
    op = "coprime_power_residue"
    a, e, n = _restated(op, args, 3)
    if n < 2 or a < 0 or e < 0 or math.gcd(a, n) != 1:
        raise LeanOpError("op_arg_type", f"{op}: gcd({a}, {n}) must be 1 with n ≥ 2 (the gate the statement asserts)")
    _disagree(op, [Fraction(pow(a, e, n))], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS, (f"Nat.Coprime {a} {n} ∧ {a} ^ {e} % {n} = ", _h(1)), _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof="  intro v1 h\n  exact h.2.symm.trans t.2")


# ---------------------------------------------------------------- 50.6, 51.4: divisor functions

def _divisors(n: int) -> list:
    return [d for d in range(1, n + 1) if n % d == 0]


def _arith_fn(which: str, n: int) -> int:
    if which == "phi":
        return sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)
    ds = _divisors(n)
    return len(ds) if which == "tau" else sum(ds)


_FN_TEXT = {"phi": "Nat.totient {n} = ", "tau": "(Nat.divisors {n}).card = ", "sigma": "∑ d ∈ Nat.divisors {n}, d = "}


def _register_arith(name: str, which: str, word: str) -> None:
    @_lean_op(name, ("n", "n"), LANE_TYPED, "ℕ",
              f"{word} of n, decided over `Nat.divisors` (the `phi_tau_sigma` conjunct, STYLE §5.6) (question words: "
              f"compute {word} of n from its factorization); refs: n, then the data line's n")
    def build(args, value):
        (n,) = _restated(name, args, 1)
        if not 1 <= n <= 10 ** 6:
            raise LeanOpError("op_arg_type", f"{name}: n = {n} is outside 1..10^6")
        _disagree(name, [Fraction(_arith_fn(which, n))], _guess(name, value, 1))
        st = _statement("value", "eq", NO_BINDERS, (_FN_TEXT[which].format(n=n), _h(1)), _one(value), "ℕ")
        return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


_register_arith("totient_value", "phi", "Euler's φ")
_register_arith("divisor_count", "tau", "τ, the number of divisors,")
_register_arith("divisor_sum", "sigma", "σ, the sum of the divisors,")


def _register_coprime_arith(name: str, which: str, word: str) -> None:
    @_lean_op(name, ("n", "n"), LANE_TYPED, "ℕ",
              f"{word} of a product m·n of coprime factors: the statement names the coprimality the question states "
              f"and decides the value of the product (question words: compute {word} of the coprime product m·n); "
              "refs: m, n")
    def build(args, value):
        m, n = signed_ints(name, args)
        if not (1 <= m and 1 <= n and m * n <= 10 ** 6) or math.gcd(m, n) != 1:
            raise LeanOpError("op_arg_type", f"{name}: m = {m}, n = {n} must be coprime with 1 ≤ m·n ≤ 10^6")
        _disagree(name, [Fraction(_arith_fn(which, m * n))], _guess(name, value, 1))
        st = _statement("value", "eq", NO_BINDERS,
                        (f"Nat.Coprime {m} {n} ∧ " + _FN_TEXT[which].format(n=f"({m} * {n})"), _h(1)), _one(value), "ℕ")
        return LeanBuilt(st, ("decide +kernel",), uniqueness_proof="  intro v1 h\n  exact h.2.symm.trans t.2")


_register_coprime_arith("coprime_divisor_count", "tau", "τ, the number of divisors,")
_register_coprime_arith("coprime_divisor_sum", "sigma", "σ, the sum of the divisors,")


# ---------------------------------------------------------------- 51.1: the least solution of a CRT system, or none

_NONE = "none"


@_lean_op("least_crt_or_none", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the least x ≥ 0 with x ≡ r₁ (mod m₁) and x ≡ r₂ (mod m₂) when r₁ ≡ r₂ (mod gcd(m₁, m₂)) (`crt_least`'s "
          "`IsLeast` and proof), else the system is `↔ False` (STYLE §5.6, `omega`) (question words: smallest "
          "nonnegative simultaneous solution, or none); refs: r₁, m₁, r₂, m₂", kind="verdict")
def _least_crt_or_none(args, outcome, value):
    from olympiad_data.tool_records.ops.lean_meta import _crt_least
    from olympiad_data.tool_records.ops.lean_numtheory import crt_system

    op = "least_crt_or_none"
    r1, m1, r2, m2 = signed_ints(op, args)
    if min(m1, m2) < 1 or not (0 <= r1 < m1 and 0 <= r2 < m2):
        raise LeanOpError("op_arg_type", f"{op} needs residues 0 ≤ r < m, got {(r1, m1, r2, m2)}")
    merged = crt_system([(r1, m1), (r2, m2)])
    check_decided(op, outcome, _NONE if merged is None else LS.VALUE_OUTCOME, (LS.VALUE_OUTCOME, _NONE),
                  f"{r1} ≡ {r2} (mod gcd({m1}, {m2}) = {math.gcd(m1, m2)})" + ("" if merged else " fails"))
    system = f"x % {m1} = {r1} ∧ x % {m2} = {r2}"
    false = prop_statement(f"∀ x : ℕ, {system} ↔ False")
    least = _statement("value", "IsLeast", NO_BINDERS, (f"IsLeast {{x : ℕ | {system}}} ", _Hole(1, True)),
                       [Lit("v1")], "ℕ")
    if outcome == _NONE:
        refuse_holes(op, value)
        return LeanBuilt(false, ("intro x", "exact iff_false_intro (by omega)"),
                         others=((LS.VALUE_OUTCOME, least),),
                         refutes=((LS.VALUE_OUTCOME, ("rintro ⟨v1, h1⟩", "exact (t v1).1 h1.1")),))
    built = _crt_least(args, value)
    return replace(built, uniqueness_proof=_U_LEAST, others=((_NONE, false),),
                   refutes=((_NONE, ("intro h", "exact (h ?1).1 t.1")),))


# ---------------------------------------------------------------- 51.6: τ of the least positive CRT solution

_U_LEAST_POSITIVE = ("  intro v1 h\n  obtain ⟨x, hx, hc⟩ := h\n  obtain ⟨y, hy, hd⟩ := t\n  rw [hx.unique hy] at hc\n"
                     "  exact hc.symm.trans hd")


@_lean_op("crt_least_positive_divisor_count", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the number of divisors of the least positive x with x ≡ r₁ (mod m₁) and x ≡ r₂ (mod m₂): "
          "`∃ y : ℕ, IsLeast {x : ℕ | 0 < x ∧ system} y ∧ (Nat.divisors y).card = ?1`, the member by `norm_num` and "
          "`omega`, τ by `decide +kernel` (question words: solve the system for the least positive x, then count the "
          "divisors of x); refs: r₁, m₁, r₂, m₂ (W-GFIX39, 2026-11-06: the question names the member of the class)")
def _crt_least_positive_divisor_count(args, value):
    from olympiad_data.tool_records.ops.lean_numtheory import crt_system

    op = "crt_least_positive_divisor_count"
    r1, m1, r2, m2 = signed_ints(op, args)
    if min(m1, m2) < 2 or not (0 <= r1 < m1 and 0 <= r2 < m2) or math.lcm(m1, m2) > 10 ** 4:
        raise LeanOpError("op_arg_type", f"{op} needs residues 0 ≤ r < m, moduli ≥ 2 and lcm ≤ 10^4, got "
                                         f"{(r1, m1, r2, m2)}")
    if crt_system([(r1, m1), (r2, m2)]) is None:
        raise LeanOpError("op_arg_type", f"{op}: x ≡ {r1} (mod {m1}), x ≡ {r2} (mod {m2}) has no solution")
    lcm = math.lcm(m1, m2)
    x = next(v for v in range(1, lcm + 1) if v % m1 == r1 and v % m2 == r2)
    _disagree(op, [Fraction(_arith_fn("tau", x))], _guess(op, value, 1))
    system = f"0 < x ∧ x % {m1} = {r1} ∧ x % {m2} = {r2}"
    st = _statement("value", "exists", NO_BINDERS,
                    (f"∃ y : ℕ, IsLeast {{x : ℕ | {system}}} y ∧ (Nat.divisors y).card = ", _h(1)), _one(value), "ℕ")
    proof = (f"refine ⟨{x}, ⟨by norm_num, ?_⟩, by decide +kernel⟩", "intro y h1", "simp only [Set.mem_setOf_eq] at h1",
             "omega")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LEAST_POSITIVE)


# ---------------------------------------------------------------- 51.2.x: descents

_EUCLID = "(fun p : ℕ × ℕ => (p.2, p.1 % p.2))"


def _euclid(a: int, b: int) -> tuple:
    """(steps, gcd) of the descent (a, b) → (b, a mod b) until the second entry is 0."""
    steps = 0
    while b:
        a, b = b, a % b
        steps += 1
    return steps, a


def _pair(op: str, atom) -> tuple:
    """The two natural numbers of a question pair (`dN`, `(74,12)`). A pair is read as a structure: its numbers as
    `nN` would merge a 3-digit second entry into a comma run (`(721,114)`, `Unreadable`)."""
    terms = structure_terms(atom, "ℕ")
    if len(terms) != 2:
        raise LeanOpError("op_arg_type", f"{op}: {atom.ref} {atom.text!r} is not a pair")
    return int(terms[0].text), int(terms[1].text)


def _euclid_args(op: str, args) -> tuple:
    a, b = _pair(op, args[0])
    if not 1 <= b < a:
        raise LeanOpError("op_arg_type", f"{op}: the start pair ({a}, {b}) must have 1 ≤ b < a")
    return a, b


def _euclid_halt(a: int, b: int, steps: int) -> tuple:
    """The halting index of the descent from (a, b), as `IsLeast` over the iterates, and its proof lines."""
    prop = f"({_EUCLID}^[v] ({a}, {b})).2"
    return (f"IsLeast {{v : ℕ | {prop} = 0}}",
            ("refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩", f"have h2 : ∀ v < {steps}, {prop} ≠ 0 := by decide +kernel",
             "exact not_lt.1 fun h3 => h2 v h3 h1"))


def _euclid_terminal(op: str, args, value, pair: bool) -> LeanBuilt:
    """The iterate of the descent at its halting index k: its first entry, or the whole pair."""
    a, b = _euclid_args(op, args)
    steps, g = _euclid(a, b)
    want = [Fraction(g), Fraction(0)] if pair else [Fraction(g)]
    _disagree(op, want, _guess(op, value, len(want)))
    halt, halt_proof = _euclid_halt(a, b, steps)
    at = f"{_EUCLID}^[k] ({a}, {b})"
    tail = (f"{at} = (", _h(1), ", ", _h(2), ")") if pair else (f"({at}).1 = ", _h(1))
    st = _statement("value", "eq", NO_BINDERS, (f"∃ k : ℕ, {halt} k ∧ ", *tail), _one(value),
                    "ℕ ; ℕ" if pair else "ℕ")
    proof = (f"refine ⟨{steps}, ?_, by decide +kernel⟩", *halt_proof)
    vs = "v1 v2" if pair else "v1"
    close = ("  have h5 := h2.symm.trans h4\n  simp only [Prod.mk.injEq] at h5\n  exact ⟨h5.1, h5.2⟩" if pair
             else "  exact h2.symm.trans h4")
    u = (f"  intro {vs} h\n  obtain ⟨k, h1, h2⟩ := h\n  obtain ⟨j, h3, h4⟩ := t\n  rw [h1.unique h3] at h2\n{close}")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("euclid_terminal_entry", ("d",), LANE_TYPED, "ℕ",
          "the Euclidean descent (a, b) → (b, a mod b) halts at the least k whose iterate has second entry 0; the "
          "statement names that k (`IsLeast` over the iterates) and the first entry of its iterate, decided "
          "(question words: run the Euclidean descent to termination, report the terminal first entry); refs: the "
          "start pair (a, b)")
def _euclid_terminal_entry(args, value):
    return _euclid_terminal("euclid_terminal_entry", args, value, pair=False)


@_lean_op("euclid_terminal_pair", ("d",), LANE_TYPED, "ℕ ; ℕ",
          "the terminal pair of the Euclidean descent is its iterate at the least k with second entry 0: the "
          "statement names that k (`IsLeast`) and the whole pair, decided (question words: report the terminal "
          "pair of the descent); ref: the start pair (a, b)")
def _euclid_terminal_pair(args, value):
    return _euclid_terminal("euclid_terminal_pair", args, value, pair=True)


@_lean_op("euclid_step_count", ("d",), LANE_TYPED, "ℕ",
          "the division steps of the Euclidean descent are the least v after which the second entry is 0: "
          "`IsLeast` over the iterates, the witness and every smaller v decided (question words: count the "
          "division steps of the Euclidean descent); ref: the start pair (a, b)")
def _euclid_step_count(args, value):
    op = "euclid_step_count"
    a, b = _euclid_args(op, args)
    steps, _ = _euclid(a, b)
    _disagree(op, [Fraction(steps)], _guess(op, value, 1))
    halt, proof = _euclid_halt(a, b, steps)
    st = _statement("value", "IsLeast", NO_BINDERS, (f"{halt} ", _Hole(1, True)), _one(value), "ℕ")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LEAST)


@_lean_op("halving_steps", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the ⌊x/2⌋ steps that reduce n to 1 are the least v with the v-th iterate of x ↦ x / 2 equal to 1: "
          "`IsLeast`, decided (question words: how many ⌊x/2⌋ steps reduce the start to 1); refs: the 2 and the 1 "
          "of the sentence, the start n, the 2 of the map")
def _halving_steps(args, value):
    op = "halving_steps"
    two, one, n, two2 = signed_ints(op, args)
    if (two, one, two2) != (2, 1, 2) or n < 2:
        raise LeanOpError("op_arg_type", f"{op}: the sentence and the map must write ⌊x/2⌋ and 1, and n ≥ 2, got "
                                         f"{two}, {one}, {two2}, n = {n}")
    steps = n.bit_length() - 1
    _disagree(op, [Fraction(steps)], _guess(op, value, 1))
    prop = f"(fun x : ℕ => x / 2)^[v] {n}"
    st = _statement("value", "IsLeast", NO_BINDERS, (f"IsLeast {{v : ℕ | {prop} = 1}} ", _Hole(1, True)), _one(value),
                    "ℕ")
    proof = ("refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩", f"have h2 : ∀ v < {steps}, {prop} ≠ 1 := by decide +kernel",
             "exact not_lt.1 fun h3 => h2 v h3 h1")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LEAST)


@_lean_op("division_descent_depth", ("n",) * 6, LANE_TYPED, "ℕ",
          "x ↦ x / p applies while p | x: the depth is the least v whose iterate p does not divide, which is "
          "vₚ(n): `IsLeast`, decided (question words: how many times does x→x/p apply before p∤x); refs: the p of "
          "x→x/p, the p of p∤x, the data line's p and n, the p of x/p and of p∣x")
def _division_descent_depth(args, value):
    op = "division_descent_depth"
    p1, p2, p, n, p3, p4 = signed_ints(op, args)
    _same(op, [p1, p2, p, p3, p4], "the prime p")
    if not _prime(p) or n < 1:
        raise LeanOpError("op_arg_type", f"{op}: p = {p} must be prime and n = {n} ≥ 1")
    depth = _vp(n, p)
    _disagree(op, [Fraction(depth)], _guess(op, value, 1))
    prop = f"(fun x : ℕ => x / {p})^[v] {n}"
    st = _statement("value", "IsLeast", NO_BINDERS, (f"IsLeast {{v : ℕ | ¬ {p} ∣ {prop}}} ", _Hole(1, True)),
                    _one(value), "ℕ")
    proof = ("refine ⟨by decide +kernel, fun (v : ℕ) h1 => ?_⟩", f"have h2 : ∀ v < {depth}, {p} ∣ {prop} := by decide +kernel",
             "exact not_lt.1 fun h3 => h1 (h2 v h3)")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LEAST)


# ---------------------------------------------------------------- 51.3.1, 51.3.2: monic quadratics x² − Sx + P = 0

def _quadratic(op: str, args) -> tuple:
    """S, P of `x² − Sx + P = 0` and the 0 on the right."""
    s, p, zero = signed_ints(op, args)
    if zero != 0 or s < 1:
        raise LeanOpError("op_arg_type", f"{op}: the question must write x²−Sx+P=0 with S ≥ 1, got S = {s}, = {zero}")
    return s, p


def _poly(s: int, p: int, x: str = "x") -> str:
    return f"{x} ^ 2 - {s} * {x} + {_arg(p)}"


@_lean_op("vieta_cofactor_root", ("n", "n", "n", "n"), LANE_TYPED, "ℤ",
          "the other root r₂ of x² − Sx + P = 0 given the root r₁ is the cofactor of the factor theorem: the "
          "quadratic vanishes exactly where (x − r₁)(x − r₂) does, by `ring`; this form also states a double root "
          "and a second root above r₁, which `vieta_second_root`'s roots-other-than-r set cannot (question words: "
          "find the other root by Vieta's product relation, one root r1); refs: S, P, the 0 on the right, r₁")
def _vieta_cofactor_root(args, value):
    op = "vieta_cofactor_root"
    s, p = _quadratic(op, args[:3])
    (r1,) = signed_ints(op, args[3:])
    if r1 * r1 - s * r1 + p != 0 or r1 == 0:
        raise LeanOpError("op_arg_type", f"{op}: r1 = {r1} is not a nonzero root of x^2 - {s}x + {p}")
    r2 = s - r1
    _disagree(op, [Fraction(r2)], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"∀ x : ℤ, {_poly(s, p)} = 0 ↔ (x - {_arg(r1)}) * (x - ", _Hole(1, True), ") = 0"), _one(value),
                    "ℤ")
    proof = ("intro x", f"rw [show {_poly(s, p)} = (x - {_arg(r1)}) * (x - {_arg(r2)}) by ring]")
    u = (f"  intro v1 h\n  have h2 := (t v1).1 ((h v1).2 (by ring))\n  have h3 := (h {_arg(r2)}).1 ((t {_arg(r2)}).2 (by ring))\n"
         "  rcases mul_eq_zero.1 h2 with h4 | h4 <;> rcases mul_eq_zero.1 h3 with h5 | h5 <;> linarith")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("monic_integer_roots", ("n", "n", "n"), LANE_TYPED, "Set ℤ",
          "the integer roots of x² − Sx + P = 0 as a set (STYLE §5.6 find-all; `∅` when there is none): two roots "
          "factor by `linear_combination`; no integer root is a bounded search, since a root has 0 < x < S "
          "(`nlinarith`, `interval_cases`). The `vieta_integer_roots` form, for a question that writes the equation "
          "in prose (no `$` span) (question words: give the integer roots, or none); refs: S, P, the 0 on the right")
def _monic_integer_roots(args, value):
    op = "monic_integer_roots"
    s, p = _quadratic(op, args)
    if p < 1:
        raise LeanOpError("op_arg_type", f"{op}: P = {p} must be ≥ 1 (the empty-set proof bounds a root by 0 < x < S)")
    roots = sorted({x for x in range(-abs(p) - s - 1, abs(p) + s + 2) if x * x - s * x + p == 0})
    guess = _one(value)
    if len(guess) != 1:
        raise LeanOpError("op_typing", f"{op} takes one set hole, got {len(guess)}")
    text = guess[0].text if isinstance(guess[0], Lit) else str(guess[0])
    want = "{" + ", ".join(str(r) for r in roots) + "}" if roots else "∅"
    if text.replace(" ", "") != want.replace(" ", ""):
        raise LeanOpError("value_disagrees", f"{op}: the integer roots are {want}; the guess is {text}")
    st = _statement("value", "eq", NO_BINDERS, (f"{{x : ℤ | {_poly(s, p)} = 0}} = ", _h(1)), guess, "Set ℤ")
    if not roots:
        proof = ("ext x", "simp only [Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false]", "intro h1",
                 "have h2 : 0 < x := by nlinarith", f"have h3 : x < {s} := by nlinarith", "interval_cases x <;> omega")
    elif len(roots) == 1:
        (r,) = roots
        proof = ("ext x", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "constructor", "· intro h1",
                 f"  have h2 : (x - {_arg(r)}) * (x - {_arg(r)}) = 0 := by linear_combination h1",
                 "  rcases mul_eq_zero.1 h2 with h3 | h3 <;> linarith", "· rintro rfl", "  norm_num")
    else:
        lo, hi = roots
        proof = ("ext x", "simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]", "constructor",
                 "· intro h1", f"  have h2 : (x - {_arg(lo)}) * (x - {_arg(hi)}) = 0 := by linear_combination h1",
                 "  rcases mul_eq_zero.1 h2 with h3 | h3", "  · left; linarith", "  · right; linarith",
                 "· rintro (rfl | rfl) <;> norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 51.5.x: Pell solutions as units of ℤ[√D]

def _pell_pair(op: str, d: int, x: int, y: int) -> None:
    if d < 2 or math.isqrt(d) ** 2 == d or x < 1 or y < 1 or x * x - d * y * y != 1:
        raise LeanOpError("op_arg_type", f"{op}: ({x}, {y}) is not a positive solution of x² − {d}y² = 1")


_U_ZSQRTD = "  intro v1 v2 h\n  have h2 := h.symm.trans t\n  simp only [Zsqrtd.mk.injEq] at h2\n  exact h2"


@_lean_op("pell_square_step", ("n", "d"), LANE_TYPED, "ℤ ; ℤ",
          "one Pell composition step from (x, y) is the square of x + y√D in ℤ[√D] (`Zsqrtd D`), whose components "
          "are x² + Dy² and 2xy, decided (question words: apply one Pell composition step to the fundamental "
          "solution); refs: D, the pair (x, y)")
def _pell_square_step(args, value):
    op = "pell_square_step"
    (d,) = signed_ints(op, args[:1])
    x, y = _pair(op, args[1])
    _pell_pair(op, d, x, y)
    _disagree(op, [Fraction(x * x + d * y * y), Fraction(2 * x * y)], _guess(op, value, 2))
    st = _statement("value", "eqs", NO_BINDERS, (f"(⟨{x}, {y}⟩ : Zsqrtd {d}) ^ 2 = ⟨", _h(1), ", ", _h(2), "⟩"),
                    _one(value), "ℤ ; ℤ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_ZSQRTD)


@_lean_op("pell_compose", ("n", "d", "d"), LANE_TYPED, "ℤ ; ℤ",
          "the Pell recurrence step from the current solution (x, y) with the seed (x₀, y₀) is the product "
          "(x₀ + y₀√D)(x + y√D) in ℤ[√D] (`Zsqrtd D`), decided (question words: advance the current Pell solution "
          "one recurrence step, seed, current); refs: D, the seed (x₀, y₀), the current pair (x, y)")
def _pell_compose(args, value):
    op = "pell_compose"
    (d,) = signed_ints(op, args[:1])
    (x0, y0), (x, y) = _pair(op, args[1]), _pair(op, args[2])
    _pell_pair(op, d, x0, y0)
    _pell_pair(op, d, x, y)
    _disagree(op, [Fraction(x0 * x + d * y0 * y), Fraction(x0 * y + y0 * x)], _guess(op, value, 2))
    st = _statement("value", "eqs", NO_BINDERS,
                    (f"(⟨{x0}, {y0}⟩ * ⟨{x}, {y}⟩ : Zsqrtd {d}) = ⟨", _h(1), ", ", _h(2), "⟩"), _one(value), "ℤ ; ℤ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_ZSQRTD)


@_lean_op("pell_first_or_undefined", ("n", "n", "n"), LANE_TYPED, "ℕ ; ℕ",
          "`pell_first`'s statements and proofs (the least positive solution of x² = D·y² + 1, or the empty "
          "solution set at a square D) under the label the question writes, `undefined` (question words: "
          "fundamental solution of x²−Dy²=1, or undefined); refs: D, the 1 of the equation, the data line's D",
          kind="verdict")
def _pell_first_or_undefined(args, outcome, value):
    from olympiad_data.tool_records.ops import lean as L

    op = "pell_first_or_undefined"
    d, one, d2 = signed_ints(op, args)
    if one != 1 or d != d2:
        raise LeanOpError("op_arg_type", f"{op}: the equation x²−{d}y²={one} and the data D={d2} are not one Pell "
                                         "instance")
    inner = {LS.VALUE_OUTCOME: LS.VALUE_OUTCOME, _UNDEFINED: "no solution"}
    if outcome not in inner:
        raise LeanOpError("verdict_outcome", f"{op} decides (value) or {_UNDEFINED!r}, not {outcome!r}")
    built = L.LEAN_OPS["pell_first"].build(args[:1], inner[outcome], value)
    back = {v: k for k, v in inner.items()}
    return replace(built, others=tuple((back[k], s) for k, s in built.others),
                   refutes=tuple((back[k], r) for k, r in built.refutes))


# ---------------------------------------------------------------- 52.1: the least ε-index of L + c/(n + s)

@_lean_op("least_epsilon_index", ("n", "n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the least N from which |a_n − L| < ε for a_n = L + c/(n + s): the gap is c/(n + s), below 1/e exactly "
          "when n + s > c·e, so `IsLeast` over ℕ with the bound cleared by `div_lt_div_iff₀` (question words: give "
          "the least N with |a_n−L| below ε for all n≥N); refs: L, c, s, the 1 and the e of ε = 1/e")
def _least_epsilon_index(args, value):
    op = "least_epsilon_index"
    lim, c, s, one, e = signed_ints(op, args)
    if one != 1 or c < 1 or s < 1 or e < 1:
        raise LeanOpError("op_arg_type", f"{op}: a_n = {lim}+{c}/(n+{s}) and ε = {one}/{e} need c, s, e ≥ 1 and ε = 1/e")
    least = max(c * e - s + 1, 0)
    _disagree(op, [Fraction(least)], _guess(op, value, 1))
    gap = f"|({_arg(lim)} + {c} / (n + {s}) : ℝ) - {_arg(lim)}|"
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {{N : ℕ | ∀ n : ℕ, N ≤ n → {gap} < 1 / {e}}} ", _Hole(1, True)), _one(value), "ℕ")
    clear = "rw [add_sub_cancel_left, abs_of_pos (by positivity), div_lt_div_iff₀ (by positivity) (by norm_num)]"
    if least == 0:
        raise LeanOpError("op_arg_type", f"{op}: every n works (c·e = {c * e} < s = {s}); the instance has no threshold")
    proof = ("constructor", "· intro n h1", f"  have h2 : ({least} : ℝ) ≤ n := by exact_mod_cast h1", f"  {clear}",
             "  linarith", "· intro N h1", "  refine not_lt.1 fun h2 => ?_", "  have h3 := h1 N le_rfl",
             f"  have h4 : (N : ℝ) ≤ {least - 1} := by exact_mod_cast (by omega : N ≤ {least - 1})", f"  {clear} at h3",
             "  linarith")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LEAST)


# ---------------------------------------------------------------- 52.3: the largest δ of a linear map, or any

_ANY = "any"


@_lean_op("linear_delta_or_any", ("n", "n"), LANE_TYPED, "ℝ",
          "for f(x) = m·x, |f x − f a| = |m|·|x − a|, so the δ that force |f x − f a| < ε are those with "
          "δ ≤ ε/|m| (`IsGreatest`; a larger δ fails at a = 0, x = ε/|m|), and every δ works when m = 0 (label "
          "`any`) (question words: give the largest δ forcing |f(x)−f(a)|<ε, or any); refs: m, ε", kind="verdict")
def _linear_delta_or_any(args, outcome, value):
    op = "linear_delta_or_any"
    m, eps = signed_ints(op, args)
    if eps < 1:
        raise LeanOpError("op_arg_type", f"{op}: ε = {eps} must be positive")
    check_decided(op, outcome, _ANY if m == 0 else LS.VALUE_OUTCOME, (LS.VALUE_OUTCOME, _ANY), f"m = {m}")
    binders = NO_BINDERS.data("f", "ℝ → ℝ").hyp(Term(f"f = fun x : ℝ => {m} * x", REL))
    forcing = f"∀ x a : ℝ, |x - a| < δ → |f x - f a| < {eps}"
    every = prop_statement(f"∀ δ : ℝ, 0 < δ → {forcing}", binders)

    def greatest(vals):
        return _statement("value", "IsGreatest", binders, (f"IsGreatest {{δ : ℝ | 0 < δ ∧ {forcing}}} ", _Hole(1, True)),
                          vals, "ℝ")

    if outcome == _ANY:
        refuse_holes(op, value)
        proof = ("subst h1", "intro δ h2 x a h3", "norm_num")
        refute = ("rintro ⟨v1, h⟩", "have h2 := (h _ rfl).1.1",
                  "have h3 := (h _ rfl).2 ⟨by linarith, t _ rfl (v1 + 1) (by linarith)⟩", "linarith")
        return LeanBuilt(every, proof, others=((LS.VALUE_OUTCOME, greatest([Lit("0")])),),
                         refutes=((LS.VALUE_OUTCOME, refute),))
    delta = Fraction(eps, abs(m))
    _disagree(op, [delta], _guess(op, value, 1))
    d = _arg(delta)
    proof = ("subst h1", "refine ⟨⟨by norm_num, fun (x a : ℝ) h2 => ?_⟩, fun (δ : ℝ) h2 => ?_⟩",
             f"· rw [show {m} * x - {m} * a = {m} * (x - a) by ring, abs_mul]", "  norm_num", "  linarith",
             "· refine not_lt.1 fun h3 => ?_",
             f"  have h4 := h2.2 {d} 0 (by rw [sub_zero, abs_of_pos (by norm_num)]; exact h3)", "  norm_num at h4")
    refute = ("intro h", f"have h2 := (t _ rfl).2 ⟨by norm_num, h _ rfl ({d} + 1) (by norm_num)⟩", "norm_num at h2")
    return LeanBuilt(greatest(value), proof, uniqueness_proof="  intro v1 h\n  exact (h _ rfl).unique (t _ rfl)",
                     others=((_ANY, every),), refutes=((_ANY, refute),))


# ---------------------------------------------------------------- 52.4: continuous, removable or jump

_CONTINUOUS, _REMOVABLE, _JUMP = "continuous", "removable", "jump"
_LIM = "Filter.Tendsto f (nhdsWithin c {{c}}ᶜ) (nhds {L})"
_CONTINUITY_PROOFS = {
    _CONTINUOUS: ("intro h3", "rw [continuousAt_iff_continuous_left'_right', ContinuousWithinAt, ContinuousWithinAt, h3]",
                  "exact ⟨h1, h2⟩"),
    _REMOVABLE: ("intro h3", "refine ⟨?_, fun h4 => ?_⟩", "· rw [← nhdsLT_sup_nhdsGT]", "  exact h1.sup h2",
                 "· have h5 := tendsto_nhds_unique (h4.tendsto.mono_left nhdsWithin_le_nhds) h1", "  rw [h3] at h5",
                 "  norm_num at h5"),
    _JUMP: ("rintro _ ⟨L, h3⟩", "rw [← nhdsLT_sup_nhdsGT, Filter.tendsto_sup] at h3",
            "have h4 := tendsto_nhds_unique h3.1 h1", "have h5 := tendsto_nhds_unique h3.2 h2", "linarith"),
}
# own outcome -> other outcome -> the contradiction of A = t at the witness and B = the other's statement there
_CONTINUITY_CLASH = {
    (_CONTINUOUS, _REMOVABLE): "exact B.2 A", (_CONTINUOUS, _JUMP): "exact B ⟨_, A.tendsto.mono_left nhdsWithin_le_nhds⟩",
    (_REMOVABLE, _CONTINUOUS): "exact A.2 B", (_REMOVABLE, _JUMP): "exact B ⟨_, A.1⟩",
    (_JUMP, _CONTINUOUS): "exact A ⟨_, B.tendsto.mono_left nhdsWithin_le_nhds⟩", (_JUMP, _REMOVABLE): "exact A ⟨_, B.1⟩",
}


@_lean_op("continuity_class", ("n", "n", "n"), LANE_TYPED, "",
          "a point c with one-sided limits l⁻, l⁺ (`nhdsWithin c (Set.Iio c)`, `Set.Ioi c`) and value f(c) is "
          "continuous when l⁻ = l⁺ = f(c) (`continuousAt_iff_continuous_left'_right'`), a removable "
          "discontinuity when l⁻ = l⁺ ≠ f(c) (the punctured limit exists, `nhdsLT_sup_nhdsGT`, and is not f(c)), "
          "and a jump when l⁻ ≠ l⁺ (no punctured limit, `tendsto_nhds_unique` on each side); each other class is "
          "refuted at the step function with these limits at 0 (question words: classify the point: continuous, "
          "removable, or jump; lim⁻, lim⁺, f(c)); refs: l⁻, l⁺, f(c)", kind="verdict")
def _continuity_class(args, outcome, value):
    op = "continuity_class"
    refuse_holes(op, value)
    left, right, at = signed_ints(op, args)
    decided = _JUMP if left != right else _CONTINUOUS if at == left else _REMOVABLE
    check_decided(op, outcome, decided, (_CONTINUOUS, _REMOVABLE, _JUMP), f"l⁻ = {left}, l⁺ = {right}, f(c) = {at}")
    binders = (NO_BINDERS.data("f", "ℝ → ℝ").data("c", "ℝ")
               .hyp(Term(f"Filter.Tendsto f (nhdsWithin c (Set.Iio c)) (nhds {_arg(left)})", REL))
               .hyp(Term(f"Filter.Tendsto f (nhdsWithin c (Set.Ioi c)) (nhds {_arg(right)})", REL)))
    head = f"f c = {_arg(at)} → "
    concl = {_CONTINUOUS: "ContinuousAt f c",
             _REMOVABLE: _LIM.format(L=_arg(left)) + " ∧ ¬ ContinuousAt f c",
             _JUMP: "¬ ∃ L : ℝ, " + _LIM.format(L="L")}
    stmts = {k: prop_statement(head + v, binders) for k, v in concl.items()}
    w = (f"(fun x : ℝ => (if x < 0 then {_arg(left)} else if 0 < x then {_arg(right)} else {_arg(at)} : ℝ))")
    witness = (f"have h3 : Filter.Tendsto {w} (nhdsWithin 0 (Set.Iio 0)) (nhds {_arg(left)}) :=",
               "  tendsto_const_nhds.congr' (eventually_nhdsWithin_of_forall fun x h4 => by simp [Set.mem_Iio.1 h4])",
               f"have h4 : Filter.Tendsto {w} (nhdsWithin 0 (Set.Ioi 0)) (nhds {_arg(right)}) :=",
               "  tendsto_const_nhds.congr' (eventually_nhdsWithin_of_forall fun x h5 => by",
               "    simp [Set.mem_Ioi.1 h5, not_lt.2 (Set.mem_Ioi.1 h5).le])",
               f"have h5 : {w} 0 = {_arg(at)} := by norm_num",
               "have A := t _ 0 h3 h4 h5", "have B := h _ 0 h3 h4 h5")
    others = tuple((k, stmts[k]) for k in (_CONTINUOUS, _REMOVABLE, _JUMP) if k != outcome)
    refutes = tuple((k, ("intro h", *witness, _CONTINUITY_CLASH[(outcome, k)])) for k, _ in others)
    return LeanBuilt(stmts[outcome], _CONTINUITY_PROOFS[outcome], others=others, refutes=refutes)


# ---------------------------------------------------------------- 52.5: the supremum or infimum of an interval

_ATTAINED, _APPROACHED = "$0,attained", "$0,approached"


def _register_interval(bound: str, left_closed: bool, right_closed: bool) -> None:
    shape = ("c" if left_closed else "o") + ("c" if right_closed else "o")
    name = f"interval_{bound}_{shape}"
    lb, rb = ("[" if left_closed else "("), ("]" if right_closed else ")")
    sup = bound == "sup"
    attained = right_closed if sup else left_closed
    word = "supremum" if sup else "infimum"

    @_lean_op(name, ("n", "n"), LANE_TYPED, "ℝ",
              f"the {word} of the interval {lb}lo, hi{rb} is its {'right' if sup else 'left'} end, "
              + ("attained: it is in the set and bounds it (`IsGreatest`/`IsLeast`)" if attained else
                 "approached: `IsLUB`/`IsGLB` of the interval (Mathlib's `isLUB_Ico` family) and the end is not in "
                 "the set (STYLE §5.6 unattained form)")
              + f" (question words: give the {word} of S and whether it is attained, S={lb}lo,hi{rb}); refs: lo, hi",
              kind="verdict")
    def build(args, outcome, value):
        lo, hi = signed_ints(name, args)
        if not lo < hi:
            raise LeanOpError("op_arg_type", f"{name}: the interval {lb}{lo},{hi}{rb} needs lo < hi")
        check_decided(name, outcome, _ATTAINED if attained else _APPROACHED, (_ATTAINED, _APPROACHED),
                      f"S = {lb}{lo},{hi}{rb}")
        end = hi if sup else lo
        _disagree(name, [Fraction(end)], _guess(name, value, 1))
        s = f"{{v : ℝ | {lo} {'≤' if left_closed else '<'} v ∧ v {'≤' if right_closed else '<'} {hi}}}"
        ext = "IsGreatest" if sup else "IsLeast"
        bnd = "IsLUB" if sup else "IsGLB"

        def stated(kind, vals):
            if kind == _ATTAINED:
                return _statement("value", ext, NO_BINDERS, (f"{ext} {s} ", _Hole(1, True)), vals, "ℝ")
            return _statement("value", "eqs", NO_BINDERS, (f"{bnd} {s} ", _Hole(1, True), " ∧ ", _Hole(1, False),
                                                           f" ∉ {s}"), vals, "ℝ")

        other = _APPROACHED if attained else _ATTAINED
        if attained:
            proof = ("exact ⟨⟨by norm_num, le_rfl⟩, fun (v : ℝ) h1 => h1.2⟩",) if sup else (
                "exact ⟨⟨le_rfl, by norm_num⟩, fun (v : ℝ) h1 => h1.1⟩",)
            refute = ("rintro ⟨v1, h1, h2⟩", f"rw [h1.unique t.{'isLUB' if sup else 'isGLB'}] at h2", "exact h2 t.1")
            u = "  intro v1 h\n  exact h.unique t"
        else:
            lemma = {(True, "oo"): "isLUB_Ioo", (True, "co"): "isLUB_Ico", (False, "oo"): "isGLB_Ioo",
                     (False, "oc"): "isGLB_Ioc"}[(sup, shape)]
            proof = (f"exact ⟨{lemma} (by norm_num), by norm_num⟩",)
            refute = ("rintro ⟨v1, h1⟩", f"rw [← t.1.unique h1.{'isLUB' if sup else 'isGLB'}] at h1", "exact t.2 h1.1")
            u = "  intro v1 h\n  exact h.1.unique t.1"
        return LeanBuilt(stated(outcome, value), proof, uniqueness_proof=u,
                         others=((other, stated(other, [Lit("0")])),), refutes=((other, refute),))


for _bound in ("sup", "inf"):
    for _lc in (False, True):
        for _rc in (False, True):
            _register_interval(_bound, _lc, _rc)


# ---------------------------------------------------------------- 52.6.1, 52.6.2: geometric series

_DIVERGES = "diverges"


@_lean_op("geometric_sum_or_diverges", ("n", "n", "n"), LANE_TYPED, "ℝ",
          "Σ a·(p/q)ⁿ over n ≥ 0 has the sum a/(1 − p/q) when 0 ≤ p/q < 1 (`hasSum_geometric_of_lt_one`, scaled by "
          "`HasSum.mul_left`) and is not summable when p/q ≥ 1 (`summable_mul_left_iff`, "
          "`summable_geometric_iff_norm_lt_one`); the `geometric_series` forms with the first term a (question "
          "words: sum the infinite geometric series, or state diverges, a, r=p/q); refs: a, p, q", kind="verdict")
def _geometric_sum_or_diverges(args, outcome, value):
    op = "geometric_sum_or_diverges"
    a, p, q = signed_ints(op, args)
    if a < 1 or p < 1 or q < 1:
        raise LeanOpError("op_arg_type", f"{op}: a = {a} and r = {p}/{q} need a, p, q ≥ 1")
    check_decided(op, outcome, LS.VALUE_OUTCOME if p < q else _DIVERGES, (LS.VALUE_OUTCOME, _DIVERGES),
                  f"r = {p}/{q}")
    series = f"fun n : ℕ => {a} * ({p} / {q} : ℝ) ^ n"
    div = prop_statement(f"¬ Summable ({series})")

    def has_sum(vals):
        return _statement("value", "HasSum", NO_BINDERS, (f"HasSum ({series}) ", _Hole(1, True)), vals, "ℝ")

    if outcome == _DIVERGES:
        refuse_holes(op, value)
        proof = ("rw [summable_mul_left_iff (by norm_num), summable_geometric_iff_norm_lt_one, Real.norm_eq_abs]",
                 "norm_num [abs_div]")
        return LeanBuilt(div, proof, others=((LS.VALUE_OUTCOME, has_sum([Lit("0")])),),
                         refutes=((LS.VALUE_OUTCOME, ("exact fun ⟨v1, h⟩ => t h.summable",)),))
    total = Fraction(a * q, q - p)
    _disagree(op, [total], _guess(op, value, 1))
    st = has_sum(value)
    # the sum is named in the hypothesis, not the goal: `rw` in the goal would also rewrite the q of p / q when the
    # sum is q (5·Σ(2/7)ⁿ = 7, probe d3)
    proof = (f"have h1 := (hasSum_geometric_of_lt_one (by norm_num : (0 : ℝ) ≤ {p} / {q}) (by norm_num)).mul_left {a}",
             f"rwa [show ({a} : ℝ) * (1 - {p} / {q})⁻¹ = {st.holes[0]} by norm_num] at h1")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact h.unique t", others=((_DIVERGES, div),),
                     refutes=((_DIVERGES, ("exact fun h => h t.summable",)),))


@_lean_op("finite_geometric_sum", ("n", "n", "n", "n"), LANE_TYPED, "ℚ",
          "the first k terms a·rⁱ, i < k, of a geometric series with r = 1/d, summed exactly over ℚ "
          "(`Finset.sum_range_succ`, `norm_num`) (question words: sum the first k terms of the geometric series, "
          "a, r=1/d, k); refs: a, the 1 and the d of r, k")
def _finite_geometric_sum(args, value):
    op = "finite_geometric_sum"
    a, one, d, k = signed_ints(op, args)
    if one != 1 or a < 1 or d < 1 or not 1 <= k <= 12:
        raise LeanOpError("op_arg_type", f"{op}: a = {a}, r = {one}/{d}, k = {k} need r = 1/d, a, d ≥ 1, 1 ≤ k ≤ 12")
    _disagree(op, [sum(Fraction(a, d ** i) for i in range(k))], _guess(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS, (f"∑ i ∈ Finset.range {k}, {a} * (1 / {d} : ℚ) ^ i = ", _h(1)),
                    _one(value), "ℚ")
    return LeanBuilt(st, ("norm_num [Finset.sum_range_succ]",), uniqueness_proof=_U_EQ)
