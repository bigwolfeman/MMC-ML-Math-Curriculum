"""Lean ops of bands 39 (finite rings) and 40 (abstract-algebra assembly) (Spec 03, W-AA39).

The questions state a finite ring or group `Z_n` and its data outside `$…$` (`Z_13, a=2, b=5`, `Z_12, I={0,2,4}`,
`f:Z_6→Z_3, f(x)=x mod 3`), so every op reads question numbers (`nN`) and question sets (`dN`). Each op computes
its value from those numbers and refuses a guess that names another value (`value_disagrees`), and refuses
references that are not an instance of the object its statement describes (`op_arg_type`), so a false statement
never reaches the kernel.

The statements use Mathlib's notions where a value can be pinned with them:

- an element of `ZMod n` is pinned by its representative `.val` in `0 … n − 1` (39.1, 39.3): an equality in
  `ZMod n` with the value on the right does not pin it (`(10 : ZMod 13) = 23`, STYLE §5.4 banned positions);
- a set of elements of `ZMod n` is the set of their representatives, a `Finset.filter` of `Finset.range n` with the
  property as Mathlib states it (`IsUnit`, 39.4), so the hole is a `Finset ℕ`;
- the order of a quotient `ZMod n ⧸ I` (39.9, 39.16, 40.9) and `ZMod n ⧸ H` (40.5) is `Nat.card` of Mathlib's
  quotient, for the ideal or subgroup whose carrier is the set the question lists; the proof is Lagrange for
  modules (`Submodule.card_eq_card_quotient_mul_card`) or groups
  (`AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup`); `u` builds the ideal or subgroup from the listed set
  with its closure decided by the kernel;
- the order of an element (40.2) is `addOrderOf`, proved by its definition (`addOrderOf_eq_iff`: the multiple is 0,
  no smaller positive multiple is);
- the map `f(x) = x mod d` the question writes (39.15, 40.3, 40.12) is the function `x ↦ x % d` on the
  representatives `0 … n − 1`: its kernel is the filter where it is 0, its image the image;
- a congruence system with its stated range `0 ≤ x < M` (40.10) is the T-CRT form of STYLE §5.6 with M the stated
  range, so its one hole is the residue R.

- whether Z_n is a field (39.6, 40.11) or an integral domain (39.7) is Mathlib's `IsField (ZMod n)` /
  `IsDomain (ZMod n)` or its negation, a `P` / `¬ P` verdict pair (W-GFIX39, 2026-11-06). The op decides the
  outcome from n alone (prime or not) and refuses a guess that names the other one (`verdict_disagrees`). The
  positive proof is the instance Mathlib gives for a prime modulus (`Fact (Nat.Prime n)`); the negative one takes
  the least non-unit k ≥ 2 (a zero divisor pair for the domain) and lets `decide +kernel` check every candidate inverse
  (every product), so the witness the DSL trace names is a proof line, never part of the statement.

No op states a field the question does not ask for. Since the maintainer's ruling 4 (2026-11-06) the yes/no stages of bands
39-40 answer the verdict alone; the ideal, subgroup, irreducibility and homomorphism verdicts are Python ops in
`ops/rings.py`, as are the other Python lanes of band 39 (polynomials over F_p, zero divisors and nilpotents).
"""
from __future__ import annotations

import re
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
    structure_terms,
)
from olympiad_data.tool_records.ops import lean as L
from olympiad_data.tool_records.ops.lean_numtheory import _disagree, _lits, _nonneg
from olympiad_data.tool_records.ops.lean_proof import check_decided, refuse_holes, signed_ints

_U_EQ = "  intro v1 h\n  exact h.symm.trans t"
_U_PAIR = "  intro v1 v2 h\n  exact ⟨h.1.symm.trans t.1, h.2.symm.trans t.2⟩"


# ---------------------------------------------------------------- question data

def _ints(op: str, args) -> list:
    """The integers of `nN` references, each ≥ 0 (every number of these questions is a residue or an order)."""
    values = signed_ints(op, args)
    _nonneg(op, values)
    return values


def _modulus(op: str, n: int) -> None:
    if not 2 <= n <= 64:
        raise LeanOpError("op_arg_type", f"{op}: Z_{n} is outside the rings this op states (2 ≤ n ≤ 64)")


def _residues(op: str, n: int, values: list) -> None:
    if any(not 0 <= v < n for v in values):
        raise LeanOpError("op_arg_type", f"{op}: {values} are not all representatives 0 … {n - 1} of Z_{n}")


def _set_of(op: str, atom, n: int) -> list:
    """A question set `{0,2,4}` as its elements (ℕ literals, the question's order kept), each a residue of Z_n."""
    terms = structure_terms(atom, "ℕ")
    values = [int(t.text) for t in terms]
    _residues(op, n, values)
    if len(set(values)) != len(values):
        raise LeanOpError("op_arg_type", f"{op}: {atom.ref} {atom.text!r} lists an element twice")
    return values


def _finset_lit(op: str, lit) -> set:
    """The elements of a `Finset ℕ` hole literal (`{1, 5}`, `∅`)."""
    text = lit.text if isinstance(lit, Lit) else str(lit)
    if text == "∅":
        return set()
    m = re.fullmatch(r"\{(\d+(?:, \d+)*)\}", text)
    if not m:
        raise LeanOpError("op_value", f"{op}: the hole {text!r} is not a set of natural numbers")
    return {int(x) for x in m.group(1).split(", ")}


def _set_text(values) -> str:
    """A set of naturals as a Lean set literal, ascending (`{0, 2, 4}`; the generators list their sets ascending)."""
    return "{" + ", ".join(str(v) for v in sorted(values)) + "}"


def _is_ideal(n: int, s: set) -> bool:
    """0 ∈ S, S + S ⊆ S and Z_n · S ⊆ S over the representatives (the ideal axioms; −a = (n − 1) · a)."""
    return 0 in s and all((a + b) % n in s for a in s for b in s) and all(r * a % n in s for r in range(n) for a in s)


def _is_add_subgroup(n: int, s: set) -> bool:
    return 0 in s and all((a + b) % n in s for a in s for b in s) and all((-a) % n in s for a in s)


# ---------------------------------------------------------------- 39.1, 39.3: arithmetic in Z_n

@_lean_op("zmod_product", ("n", "n", "n"), LANE_TYPED, "ℕ",
          "the product of two elements of the ring Z_n, `ZMod n`, pinned by its representative `.val` in "
          "0 … n − 1 and decided by the kernel (question words: compute the product a·b in the stated ring, Z_n, "
          "a=…, b=…); refs: n, a, b")
def _zmod_product(args, value):
    op = "zmod_product"
    n, a, b = _ints(op, args)
    _modulus(op, n)
    _residues(op, n, [a, b])
    _disagree(op, a * b % n, *_lits(_one(value)))
    st = _statement("value", "eq", NO_BINDERS, (f"(({a} : ZMod {n}) * {b}).val = ", _h(1)), _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


@_lean_op("zmod_sum_product", ("n", "n", "n"), LANE_TYPED, "ℕ ; ℕ",
          "the sum and the product of two elements of the ring Z_n, `ZMod n`, each pinned by its representative "
          "`.val` and decided by the kernel (question words: compute the sum and the product of a and b, Z_n, "
          "a=…, b=…); refs: n, a, b")
def _zmod_sum_product(args, value):
    op = "zmod_sum_product"
    n, a, b = _ints(op, args)
    _modulus(op, n)
    _residues(op, n, [a, b])
    if len(value) != 2:
        raise LeanOpError("op_typing", f"{op}'s value is (sum, product), got {len(value)} hole(s)")
    _disagree(op, ((a + b) % n, a * b % n), tuple(_lits(value)))
    st = _statement("value", "eqs", NO_BINDERS,
                    (f"(({a} : ZMod {n}) + {b}).val = ", _h(1), f" ∧ (({a} : ZMod {n}) * {b}).val = ", _h(2)),
                    list(value), "ℕ ; ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_PAIR)


# ---------------------------------------------------------------- 39.4: the units of Z_n

@_lean_op("zmod_units", ("n",), LANE_TYPED, "Finset ℕ",
          "the units of the ring Z_n, as the representatives k in 0 … n − 1 with `IsUnit (k : ZMod n)`, a "
          "`Finset.filter` the kernel decides (question words: list the units of the stated ring, Z_n); ref: n")
def _zmod_units(args, value):
    op = "zmod_units"
    (n,) = _ints(op, args)
    _modulus(op, n)
    _disagree(op, {k for k in range(n) if gcd(k, n) == 1}, _finset_lit(op, _one(value)[0]))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"(Finset.range {n}).filter (fun k : ℕ => IsUnit (k : ZMod {n})) = ", _h(1)), _one(value),
                    "Finset ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 40.2: the order of an element of Z_n

@_lean_op("zmod_add_order", ("n", "n"), LANE_TYPED, "ℕ",
          "the order of an element of the additive group Z_n is `addOrderOf`, proved by its definition "
          "(`addOrderOf_eq_iff`: k • a = 0 and no smaller positive multiple is 0, both decided by the kernel) "
          "(question words: compute the order of the stated element, Z_n, element=…); refs: n, the element")
def _zmod_add_order(args, value):
    op = "zmod_add_order"
    n, e = _ints(op, args)
    _modulus(op, n)
    _residues(op, n, [e])
    _disagree(op, n // gcd(e, n), *_lits(_one(value)))
    st = _statement("value", "eq", NO_BINDERS, (f"addOrderOf ({e} : ZMod {n}) = ", _h(1)), _one(value), "ℕ")
    proof = ("exact (addOrderOf_eq_iff (by norm_num)).2 ⟨by decide +kernel, by decide +kernel⟩",)
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 39.9, 39.16, 40.9, 40.5: the order of a quotient

def _quotient(op: str, args, value, *, ideal: bool):
    n_ref, s_ref = args
    (n,) = _ints(op, [n_ref])
    _modulus(op, n)
    elems = _set_of(op, s_ref, n)
    s = set(elems)
    if not (_is_ideal(n, s) if ideal else _is_add_subgroup(n, s)):
        kind = "an ideal" if ideal else "a subgroup"
        raise LeanOpError("op_arg_type", f"{op}: {_set_text(s)} is not {kind} of Z_{n}")
    _disagree(op, n // len(s), *_lits(_one(value)))
    name, typ = ("I", f"Ideal (ZMod {n})") if ideal else ("H", f"AddSubgroup (ZMod {n})")
    listed = _set_text(s)
    binders = NO_BINDERS.data(name, typ).hyp(Term(f"({name} : Set (ZMod {n})) = {listed}", ATOM))
    st = _statement("value", "eq", binders, (f"Nat.card (ZMod {n} ⧸ {name}) = ", _h(1)), _one(value), "ℕ")
    lagrange = (f"have h2 := Submodule.card_eq_card_quotient_mul_card {name}" if ideal
                else f"have h2 := AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup {name}")
    proof = (lagrange,
             "rw [Nat.card_zmod, ← SetLike.coe_sort_coe, h1, Nat.card_eq_card_toFinset] at h2",
             f"rw [show ({listed} : Set (ZMod {n})).toFinset.card = {len(s)} by decide +kernel] at h2",
             "omega")
    if ideal:
        build = (f"{{ carrier := {listed}, add_mem' := by decide +kernel, zero_mem' := by decide +kernel, "
                 f"smul_mem' := by decide +kernel }}")
    else:
        build = (f"{{ carrier := {listed}, add_mem' := by decide +kernel, zero_mem' := by decide +kernel, "
                 f"neg_mem' := by decide +kernel }}")
    u = (f"  intro v1 h\n  let J : {typ} := {build}\n"
         f"  exact (h J rfl).symm.trans (t J rfl)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("quotient_ring_order", ("n", "d"), LANE_TYPED, "ℕ",
          "the order of the quotient ring Z_n ⧸ I is `Nat.card (ZMod n ⧸ I)` for the ideal I whose carrier is the "
          "listed set, by Lagrange for modules (`Submodule.card_eq_card_quotient_mul_card`) and the card of the "
          "listed set (question words: find the order of the quotient ring R/I, |R/I|, Z_n, I={…}); refs: n, I")
def _quotient_ring_order(args, value):
    return _quotient("quotient_ring_order", args, value, ideal=True)


@_lean_op("quotient_group_order", ("n", "d"), LANE_TYPED, "ℕ",
          "the order of the quotient group Z_n ⧸ H is `Nat.card (ZMod n ⧸ H)` for the subgroup H whose carrier is "
          "the listed set, by Lagrange (`AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup`) and the card of "
          "the listed set (question words: find the order of the quotient G/H, Z_n, H={…}); refs: n, H")
def _quotient_group_order(args, value):
    return _quotient("quotient_group_order", args, value, ideal=False)


# ---------------------------------------------------------------- 39.15, 40.3, 40.12: the map x ↦ x mod d

def _mod_map(op: str, n: int, d: int) -> None:
    _modulus(op, n)
    if not 1 <= d < n or n % d:
        raise LeanOpError("op_arg_type", f"{op}: x ↦ x mod {d} is a map Z_{n} → Z_{d} only when d ∣ n, 1 ≤ d < n")


@_lean_op("mod_map_kernel_image", ("n", "n", "n"), LANE_TYPED, "Finset ℕ ; Finset ℕ",
          "the kernel and the image of the map f(x) = x mod d from Z_n to Z_d the question writes, on the "
          "representatives 0 … n − 1: the filter where x % d = 0 and the image of x ↦ x % d, decided by the kernel "
          "(question words: enumerate ker(f) and im(f), f:Z_n→Z_d, f(x)=x mod d); refs: n, the codomain d, the d "
          "of the formula")
def _mod_map_kernel_image(args, value):
    op = "mod_map_kernel_image"
    n, d, d2 = _ints(op, args)
    if d != d2:
        raise LeanOpError("op_arg_type", f"{op}: the codomain Z_{d} and the formula x mod {d2} differ")
    _mod_map(op, n, d)
    if len(value) != 2:
        raise LeanOpError("op_typing", f"{op}'s value is (kernel, image), got {len(value)} hole(s)")
    want = ({x for x in range(n) if x % d == 0}, {x % d for x in range(n)})
    _disagree(op, want, tuple(_finset_lit(op, v) for v in value))
    st = _statement("value", "eqs", NO_BINDERS,
                    (f"(Finset.range {n}).filter (fun x : ℕ => x % {d} = 0) = ", _h(1),
                     f" ∧ (Finset.range {n}).image (fun x : ℕ => x % {d}) = ", _h(2)), list(value),
                    "Finset ℕ ; Finset ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_PAIR)


@_lean_op("mod_map_kernel", ("n", "n"), LANE_TYPED, "Finset ℕ",
          "the kernel of the map f(x) = x mod d on Z_n the question writes, on the representatives 0 … n − 1: the "
          "filter where x % d = 0, decided by the kernel (question words: give ker(f), the stated ring map f, Z_n, "
          "f(x)=x mod d); refs: n, d")
def _mod_map_kernel(args, value):
    op = "mod_map_kernel"
    n, d = _ints(op, args)
    _mod_map(op, n, d)
    _disagree(op, {x for x in range(n) if x % d == 0}, _finset_lit(op, _one(value)[0]))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"(Finset.range {n}).filter (fun x : ℕ => x % {d} = 0) = ", _h(1)), _one(value), "Finset ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 40.10: a congruence system in its stated range

_U_CRT_RANGE = ("  intro v1 h\n  have h3 := (h.1 v1).2 (Nat.mod_eq_of_lt h.2)\n  have h4 := (t.1 v1).1 h3\n"
                "  omega")


@_lean_op("crt_in_range", ("n", "n", "n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the unique x with 0 ≤ x < M solving x ≡ r₁ (mod m₁) and x ≡ r₂ (mod m₂), M = m₁m₂ with coprime "
          "moduli: the T-CRT form (STYLE §5.6) `(∀ x : ℕ, system ↔ x % M = R) ∧ R < M` with M the range the "
          "question states, so R is the one hole (question words: solve the simultaneous congruence system, the "
          "unique residue in the stated range, 0≤x<M); refs: r₁, m₁, r₂, m₂, 0, M")
def _crt_in_range(args, value):
    op = "crt_in_range"
    r1, m1, r2, m2, lo, mm = _ints(op, args)
    if lo != 0 or min(m1, m2) < 2 or gcd(m1, m2) != 1 or mm != m1 * m2 or not (r1 < m1 and r2 < m2):
        raise LeanOpError("op_arg_type", f"{op}: needs x ≡ r₁ (mod m₁), x ≡ r₂ (mod m₂) with coprime moduli, "
                                         f"r < m, and the range 0 ≤ x < m₁m₂; got {(r1, m1, r2, m2, lo, mm)}")
    want = next(x for x in range(mm) if x % m1 == r1 and x % m2 == r2)
    _disagree(op, want, *_lits(_one(value)))
    system = f"x % {m1} = {r1} ∧ x % {m2} = {r2}"
    st = _statement("value", "crt", NO_BINDERS, (f"(∀ x : ℕ, {system} ↔ x % {mm} = ", _h(1), ") ∧ ", _h(1), f" < {mm}"),
                    _one(value), "ℕ")
    return LeanBuilt(st, ("constructor <;> omega",), uniqueness_proof=_U_CRT_RANGE)


# ---------------------------------------------------------------- 39.6, 40.11, 39.7: field and integral-domain verdicts

def _is_prime(n: int) -> bool:
    return n >= 2 and all(n % k for k in range(2, int(n ** 0.5) + 1))


def _prime_instance(n: int) -> str:
    return f"have h1 : Fact (Nat.Prime {n}) := ⟨by norm_num⟩"


@_lean_op("zmod_field_verdict", ("n",), LANE_TYPED, "",
          "whether the ring Z_n is a field, Mathlib's `IsField (ZMod n)`: for a prime n the field instance "
          "(`Field.toIsField` under `Fact (Nat.Prime n)`), else `¬ IsField` from the least non-unit k, every "
          "candidate inverse refuted by `decide +kernel` (question words: is the stated ring a field, refute or certify "
          "the claim that the stated ring is a field, Z_n); ref: n", kind="verdict")
def _zmod_field_verdict(args, outcome, value):
    op = "zmod_field_verdict"
    (n,) = _ints(op, args)
    _modulus(op, n)
    refuse_holes(op, value)
    prime = _is_prime(n)
    check_decided(op, outcome, "field" if prime else "not_field", ("field", "not_field"),
                  f"{n} is {'prime' if prime else 'composite'}")
    prop = Term(f"IsField (ZMod {n})", L.APP)
    yes, no = L.verdict(prop, True), L.verdict(prop, False)
    if prime:
        return LeanBuilt(yes, (_prime_instance(n), f"exact Field.toIsField (ZMod {n})"), others=(("not_field", no),))
    k = next(j for j in range(2, n) if gcd(j, n) != 1)
    proof = ("intro h1", f"obtain ⟨b, h2⟩ := h1.mul_inv_cancel (show ({k} : ZMod {n}) ≠ 0 by decide +kernel)",
             "revert b", "decide +kernel")
    return LeanBuilt(no, proof, others=(("field", yes),))


@_lean_op("zmod_domain_verdict", ("n",), LANE_TYPED, "",
          "whether the ring Z_n is an integral domain, Mathlib's `IsDomain (ZMod n)`: for a prime n the instance "
          "Mathlib infers under `Fact (Nat.Prime n)`, else `¬ IsDomain` from the least zero-divisor pair a·b = 0 "
          "(`mul_eq_zero` under the assumed instance; `decide +kernel` refutes both disjuncts) (question words: is the "
          "stated ring an integral domain, Z_n); ref: n", kind="verdict")
def _zmod_domain_verdict(args, outcome, value):
    op = "zmod_domain_verdict"
    (n,) = _ints(op, args)
    _modulus(op, n)
    refuse_holes(op, value)
    prime = _is_prime(n)
    check_decided(op, outcome, "domain" if prime else "not_domain", ("domain", "not_domain"),
                  f"{n} is {'prime' if prime else 'composite'}")
    prop = Term(f"IsDomain (ZMod {n})", L.APP)
    yes, no = L.verdict(prop, True), L.verdict(prop, False)
    if prime:
        return LeanBuilt(yes, (_prime_instance(n), "infer_instance"), others=(("not_domain", no),))
    a, b = next((a, b) for a in range(2, n) for b in range(2, n) if a * b % n == 0)
    proof = ("intro h1", f"have h2 := (mul_eq_zero (M₀ := ZMod {n}) (a := {a}) (b := {b})).1 (by decide +kernel)",
             "revert h2", "decide +kernel")
    return LeanBuilt(no, proof, others=(("domain", yes),))
