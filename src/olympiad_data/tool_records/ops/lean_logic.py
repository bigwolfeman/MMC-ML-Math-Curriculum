"""Lean ops of the proof-verb stages 34.13-34.21 (Spec 03, W-C36).

Each stage names a proof verb (for all, induction, contradiction) and asks for one value the proof computes. The
ops below state the claim the question names together with that value, and prove both:

| op | stage | statement |
|---|---|---|
| `poly_residue_image` | 34.13 | `{r : ℤ \\| ∃ n : ℤ, P(n) % m = r} = S`: one case per residue of n, a witness per value |
| `forward_difference` | 34.14 | `∀ n : ℤ, P (n + 1) - P n = a * n ^ 2 + b * n + c` for the stated cubic P |
| `order_of_power` | 34.15 | `orderOf (g ^ d) = k / gcd(k, d) ∧ Nat.gcd k d = gcd(k, d)` in every group with `orderOf g = k` |
| `weak_induction_closed_form` | 34.16 | the closed form C = S for every n ≥ 1 (`Nat.le_induction`) and the value S(N) |
| `strong_induction_split` | 34.17 | T(n) = a n² for every n ≥ 1 (`Nat.strong_induction_on`) and the value T(N) |
| `valuation_parity_nonsquare` | 34.20 | `¬ IsSquare N ∧ padicValNat p N = v`: an odd valuation refutes every square |
| `erdos_gallai_deficit` | 34.21 | no simple graph on `Fin 5` has the degrees, and the Erdős–Gallai deficit at k = 2 |

34.19 uses `square_residue_obstruction` (`ops/lean_meta.py`, 18.6): its statement is already the claim the
question names. 34.18 has no op: no atom carries the tree `t_0` (the family file's coverage row says why).

Every op computes its value from the question's references and refuses a guess that names another value
(`value_disagrees`), and refuses references that are not an instance of the object its proof assumes
(`op_arg_type`), so a false statement never reaches the kernel.

Which references. 34.13 and 34.14 read the polynomial `P(n)=…` as a math span (the lane declares `functions=P`).
The other questions write their objects in spans the transcriber keeps as residue (`\\operatorname{ord}`,
`v_{3}(N)`, `[1,0,4,0,2]`, a list or a vector) or in spans whose structure the op does not need, so those ops take
question numbers (`nN`) and check that every number is the one the stage's object writes there.
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd

import sympy

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import transcribe as T
from olympiad_data.tool_records.ops.lean import (
    ATOM,
    LANE_TYPED,
    MUL,
    NO_BINDERS,
    LeanBuilt,
    LeanOpError,
    Lit,
    Term,
    _h,
    _Hole,
    _lean_op,
    _one,
    _statement,
    recipe,
    span_term,
)
from olympiad_data.tool_records.ops.lean_proof import signed_ints

_U_EQ = "  intro v1 h\n  exact h.symm.trans t"
_U_SECOND = "  intro v1 h\n  exact h.2.symm.trans t.2"


# ---------------------------------------------------------------- shared checks

def _disagree(op: str, want, got) -> None:
    """Refuse a guess that is not the value the question's references give."""
    if want != got:
        raise LeanOpError("value_disagrees", f"{op}: the question gives {want}; the guess is {got}")


def _lit_text(v) -> str:
    return v.text if isinstance(v, Lit) else str(v)


def _ints(op: str, value, count: int) -> list:
    """The integers a lane-typed guess writes in its `count` holes (`Lit` texts `3`, `-7`)."""
    vals = _one(value)
    if len(vals) != count:
        raise LeanOpError("op_typing", f"{op} takes {count} hole(s), got {len(vals)}")
    out = []
    for v in vals:
        text = _lit_text(v).replace(" ", "")
        try:
            out.append(int(text))
        except ValueError:
            raise LeanOpError("op_value", f"{op}: the hole {text!r} is not an integer literal") from None
    return out


def _rational(op: str, value) -> Fraction:
    """The rational a one-hole lane-typed guess writes (`Lit` text `130`, `-7/2`)."""
    vals = _one(value)
    if len(vals) != 1:
        raise LeanOpError("op_typing", f"{op} takes one hole, got {len(vals)}")
    text = _lit_text(vals[0]).replace(" ", "")
    try:
        return Fraction(text)
    except ValueError:
        raise LeanOpError("op_value", f"{op}: the hole {text!r} is not a rational literal") from None


def _expect(op: str, got: list, want: list, what: str) -> None:
    """Every number the op reads at a fixed place of the stage's object is the one that object writes there."""
    if got != want:
        raise LeanOpError("op_arg_type", f"{op}: the numbers {got} are not {what} ({want})")


def _polynomial_definition(op: str, span, degree: int | None = None) -> tuple:
    """(letter, function name, Lean term of the body, integer coefficients high to low) of a span `P(n) = <polynomial>`."""
    if not isinstance(span, T.MathSpan) or span.kind != "Eq":
        raise LeanOpError("op_arg_type", f"{op}: {getattr(span, 'ref', span)!r} is not an equation `P(n) = …`")
    lhs, rhs = span.node.args
    if lhs.kind != "call" or len(lhs.args) != 1 or lhs.args[0].kind != "sym":
        raise LeanOpError("op_arg_type", f"{op}: {span.ref} {span.text!r} does not define a function of one letter")
    var = lhs.args[0].text
    body = span.parts[1].value
    x = sympy.Symbol(var)
    if body.free_symbols - {x}:
        raise LeanOpError("op_arg_type", f"{op}: {span.ref} {span.text!r} uses letters other than {var}")
    poly = sympy.Poly(body, x)
    coeffs = poly.all_coeffs()
    if not all(c.is_Integer for c in coeffs) or (degree is not None and poly.degree() != degree):
        raise LeanOpError("op_arg_type", f"{op}: {span.ref} {span.text!r} is not an integer polynomial"
                                         + (f" of degree {degree}" if degree is not None else ""))
    return var, lhs.text, span_term(span.parts[1]), [int(c) for c in coeffs]


def _eval(coeffs: list, n: int) -> int:
    out = 0
    for c in coeffs:
        out = out * n + c
    return out


def _signed(n: int) -> str:
    """A signed integer in argument position: `(-3)`, `7`."""
    return f"({n})" if n < 0 else str(n)


# ---------------------------------------------------------------- 34.13: the image of a polynomial modulo m

def _image_cases(var: str, m: int, coeffs: list) -> list:
    """The forward direction of the 34.13 set equality: `P(n) % m` is in the image for every integer n.

    One case per residue of n (the `residue_cases` recipe), with the simp set the instance needs: a term whose
    coefficient is a multiple of m vanishes by the default simp set (`Int.mul_emod_right`), and `1 * n` is `n`
    (`one_mul`), so `Int.mul_emod` is passed only when a product is left to reduce, and the split on n's residue
    only when some term depends on it (Lean's unused-simp-argument linter would print a warning otherwise, and a
    record's response must be empty)."""
    *terms, _ = coeffs
    live = [(c, len(terms) - i) for i, c in enumerate(terms) if c % m != 0]
    if not live:
        return ["simp [Int.add_emod]"]
    lines = recipe("residue_cases", var=var, m=Term(str(m), ATOM), negated=False, sums=True)
    if all(c == 1 and k == 1 for c, k in live):
        lines = lines[:-1] + [lines[-1].replace("Int.mul_emod, ", "")]
    return lines


@_lean_op("poly_residue_image", ("m", "n"), LANE_TYPED, "Set ℤ",
          "every value of P(n) mod m over all integers n is the set of `P(n) % m`: one case per residue of n "
          "(`residue_cases`), then a witness below m for each value (question words: report every possible value "
          "of P(n) mod m, the complete image, case-split on the residue of n, true for all integers n); refs: the "
          "definition P(n) = …, m")
def _poly_residue_image(args, value):
    op = "poly_residue_image"
    span, m_ref = args
    var, _, body, coeffs = _polynomial_definition(op, span)
    (m,) = signed_ints(op, [m_ref])
    if not 2 <= m <= 12:
        raise LeanOpError("op_arg_type", f"{op}: the modulus {m} is outside 2..12 (one case per residue)")
    witness = {}
    for k in range(m):
        witness.setdefault(_eval(coeffs, k) % m, k)
    image = sorted(witness)
    st = _statement("value", "eq", NO_BINDERS,
                    (f"{{r : ℤ | ∃ {var} : ℤ, {body.at(MUL + 1)} % {m} = r}} = ", _h(1)), _one(value), "Set ℤ")
    _disagree(op, LS.lean_literal(set(image), "Set ℤ"), st.holes[0])
    forward = ["  " + ln for ln in _image_cases(var, m, coeffs)]
    if len(image) == 1:
        back = ["· rintro rfl", f"  exact ⟨{witness[image[0]]}, by norm_num⟩"]
    else:
        back = [f"· rintro ({' | '.join('rfl' for _ in image)})"]
        back += [f"  · exact ⟨{witness[r]}, by norm_num⟩" for r in image]
    proof = ("ext r", "constructor", f"· rintro ⟨{var}, rfl⟩", *forward, *back)
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 34.14: the forward difference of a cubic

@_lean_op("forward_difference", ("m",), LANE_TYPED, "ℤ ; ℤ ; ℤ",
          "the forward difference P(n + 1) − P(n) of a cubic is the quadratic a n² + b n + c for every integer n: "
          "rewrite with the definition twice, then `ring` (question words: expand the forward difference "
          "P(n+1)-P(n), give it as an expanded polynomial in n, for an arbitrary fixed integer n); ref: the "
          "definition P(n) = …. A term the answer omits has the coefficient 0 in the statement")
def _forward_difference(args, value):
    op = "forward_difference"
    (span,) = args
    var, fn, body, coeffs = _polynomial_definition(op, span, degree=3)
    x = sympy.Symbol(var)
    p = sum(c * x ** (3 - i) for i, c in enumerate(coeffs))
    diff = sympy.Poly(sympy.expand(p.subs(x, x + 1) - p), x)
    want = [int(diff.coeff_monomial(x ** k)) for k in (2, 1, 0)]
    _disagree(op, want, _ints(op, value, 3))
    binders = NO_BINDERS.data(fn, "ℤ → ℤ").hyp(Term(f"∀ {var} : ℤ, {fn} {var} = {body.text}", ATOM))
    parts = (f"∀ {var} : ℤ, {fn} ({var} + 1) - {fn} {var} = ", _Hole(1, True), f" * {var} ^ 2 + ", _Hole(2, True),
             f" * {var} + ", _Hole(3, True))
    st = _statement("value", "eq", binders, parts, _one(value), "ℤ ; ℤ ; ℤ")
    fun = f"(fun {var} : ℤ => {body.text})"
    u = (f"  intro v1 v2 v3 h\n  have h2 := h {fun} fun ({var} : ℤ) => rfl\n  have h3 := h2 0\n  have h4 := h2 1\n"
         "  have h5 := h2 (-1)\n  norm_num at h3 h4 h5\n  exact ⟨by linarith, by linarith, by linarith⟩")
    return LeanBuilt(st, (f"intro {var}", "rw [h1, h1]", "ring"), uniqueness_proof=u)


# ---------------------------------------------------------------- 34.15: the order of a power in a group

@_lean_op("order_of_power", ("n", "n"), LANE_TYPED, "ℕ ; ℕ",
          "in every group, an element g of order k has `orderOf (g ^ d) = k / gcd(k, d)` (`orderOf_pow'`), and the "
          "gcd is computed beside it (question words: arbitrary group G, arbitrary g in G of order k, determine "
          "ord(g^d) and the gcd that reduces it, reduce the order-of-a-power condition); refs: k, d. `u` pins both "
          "values at g = 1 in `Multiplicative (ZMod k)`")
def _order_of_power(args, value):
    op = "order_of_power"
    k, d = signed_ints(op, args)
    if k < 1 or d < 1:
        raise LeanOpError("op_arg_type", f"{op}: the order {k} and the exponent {d} are not both positive")
    g = gcd(k, d)
    _disagree(op, [k // g, g], _ints(op, value, 2))
    binders = NO_BINDERS.data("G", "Type").inst("Group G").data("g", "G").hyp(Term(f"orderOf g = {k}", ATOM))
    st = _statement("value", "eq", binders, (f"orderOf (g ^ {d}) = ", _h(1), f" ∧ Nat.gcd {k} {d} = ", _h(2)),
                    _one(value), "ℕ ; ℕ")
    u = (f"  intro v1 v2 h\n  have h2 : orderOf (Multiplicative.ofAdd (1 : ZMod {k})) = {k} := by\n"
         "    rw [orderOf_ofAdd_eq_addOrderOf, ZMod.addOrderOf_one]\n  have h3 := h _ _ h2\n  have h4 := t _ _ h2\n"
         "  exact ⟨h3.1.symm.trans h4.1, h3.2.symm.trans h4.2⟩")
    return LeanBuilt(st, ("rw [orderOf_pow' g (by norm_num), h1]", "norm_num"), uniqueness_proof=u)


# ---------------------------------------------------------------- 34.16: weak induction for a closed form

@_lean_op("weak_induction_closed_form", ("n",) * 11, LANE_TYPED, "ℚ",
          "S(1) = a and S(k + 1) = S(k) + (a + d k) give S(n) = a n + d n (n − 1)/2 for every n ≥ 1 by weak "
          "induction (`Nat.le_induction`), and the closed form gives S(N) (question words: certify C = S by weak "
          "induction, find or report S(N)); refs: every number of `S(1)=a`, `S(k+1)=S(k)+(a+d*k)`, `k≥1`, "
          "`C(n)=a*n+d*n*(n-1)/2` and `S(N)`, in that order")
def _weak_induction_closed_form(args, value):
    op = "weak_induction_closed_form"
    nums = signed_ints(op, args)
    a, d, big = nums[1], nums[4], nums[10]
    _expect(op, nums, [1, a, 1, a, d, 1, a, d, 1, 2, big], "S(1)=a, S(k+1)=S(k)+(a+d*k), k≥1, C(n)=a*n+d*n*(n-1)/2, S(N)")
    if d < 1 or big < 1:
        raise LeanOpError("op_arg_type", f"{op}: d = {d} and N = {big} must be positive")
    _disagree(op, Fraction(a * big) + Fraction(d * big * (big - 1), 2), _rational(op, value))
    closed = f"{a} * n + {d} * n * (n - 1) / 2"
    binders = (NO_BINDERS.data("S", "ℕ → ℚ").hyp(Term(f"S 1 = {a}", ATOM))
               .hyp(Term(f"∀ k : ℕ, 1 ≤ k → S (k + 1) = S k + ({a} + {d} * k)", ATOM)))
    st = _statement("value", "eq", binders, (f"(∀ n : ℕ, 1 ≤ n → S n = {closed}) ∧ S {big} = ", _h(1)), _one(value), "ℚ")
    proof = (f"have h3 : ∀ n : ℕ, 1 ≤ n → S n = {closed} := by", "  intro n h4",
             "  induction n, h4 using Nat.le_induction with", "  | base =>", "    rw [h1]", "    norm_num",
             "  | succ k h5 h6 =>", "    rw [h2 k h5, h6]", "    push_cast", "    ring",
             f"exact ⟨h3, by norm_num [h3 {big} (by norm_num)]⟩")
    fun = f"(fun n : ℕ => {a} * (n : ℚ) + {d} * n * (n - 1) / 2)"
    u = (f"  intro v1 h\n  have h2 := h {fun} (by norm_num) fun (k : ℕ) h3 => by\n    push_cast\n    ring\n"
         f"  have h4 := t {fun} (by norm_num) fun (k : ℕ) h3 => by\n    push_cast\n    ring\n  exact h2.2.symm.trans h4.2")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 34.17: strong induction over a split recurrence

@_lean_op("strong_induction_split", ("n",) * 7, LANE_TYPED, "ℕ",
          "T(1) = a and T(m) = T(j) + T(m − j) + 2a j (m − j) for 1 ≤ j < m give T(n) = a n² for every n ≥ 1 by "
          "strong induction (`Nat.strong_induction_on`, the split at j = 1), and the closed form gives T(N) "
          "(question words: certify C(n) = a n² by strong induction, over all j ≤ k, evaluate or find T(N)); refs: "
          "the 1 of T(1), a, the coefficient 2a, the 1 of 1 ≤ j, the a of C(n), the exponent 2, N. The hypotheses "
          "keep the question's order")
def _strong_induction_split(args, value):
    op = "strong_induction_split"
    nums = signed_ints(op, args)
    a, big = nums[1], nums[6]
    _expect(op, nums, [1, a, 2 * a, 1, a, 2, big], "T(1)=a, the split coefficient 2a, 1≤j, C(n)=a*n^2, T(N)")
    if a < 1 or big < 1:
        raise LeanOpError("op_arg_type", f"{op}: a = {a} and N = {big} must be positive")
    _disagree(op, [a * big * big], _ints(op, value, 1))
    base = Term(f"T 1 = {a}", ATOM)
    split = Term(f"∀ m j : ℕ, 1 ≤ j → j < m → T m = T j + T (m - j) + {2 * a} * j * (m - j)", ATOM)
    base_first = args[0].start < args[2].start
    binders = NO_BINDERS.data("T", "ℕ → ℕ")
    binders = binders.hyp(base).hyp(split) if base_first else binders.hyp(split).hyp(base)
    hb, hs = ("h1", "h2") if base_first else ("h2", "h1")
    st = _statement("value", "eq", binders, (f"(∀ n : ℕ, 1 ≤ n → T n = {a} * n ^ 2) ∧ T {big} = ", _h(1)),
                    _one(value), "ℕ")
    proof = (f"have h3 : ∀ n : ℕ, 1 ≤ n → T n = {a} * n ^ 2 := by", "  intro n",
             "  induction n using Nat.strong_induction_on with", "  | _ n h4 =>", "    intro h5",
             "    rcases Nat.eq_or_lt_of_le h5 with h6 | h6", f"    · norm_num [← h6, {hb}]",
             "    · obtain ⟨k, rfl⟩ : ∃ k : ℕ, n = k + 1 := ⟨n - 1, by omega⟩",
             f"      rw [{hs} (k + 1) 1 (le_refl 1) h6, {hb}, Nat.add_sub_cancel, h4 k (by omega) (by omega)]",
             "      ring", f"exact ⟨h3, by norm_num [h3 {big} (by norm_num)]⟩")
    fun = f"(fun n : ℕ => {a} * n ^ 2)"
    args_u = "rfl h2" if base_first else "h2 rfl"
    u = (f"  intro v1 h\n  have h2 : ∀ m j : ℕ, 1 ≤ j → j < m → {a} * m ^ 2 = {a} * j ^ 2 + {a} * (m - j) ^ 2 + "
         f"{2 * a} * j * (m - j) := by\n    intro m j h3 h4\n"
         "    obtain ⟨d, rfl⟩ : ∃ d : ℕ, m = j + d := ⟨m - j, by omega⟩\n    rw [Nat.add_sub_cancel_left]\n    ring\n"
         f"  exact (h {fun} {args_u}).2.symm.trans (t {fun} {args_u}).2")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 34.20: an odd valuation refutes a square

def _valuation(p: int, n: int) -> tuple:
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v, n


@_lean_op("valuation_parity_nonsquare", ("n", "n"), LANE_TYPED, "ℕ",
          "N = p^v · m with p ∤ m has `padicValNat p N = v` (`padicValNat.mul`, `padicValNat.prime_pow`), and a "
          "square r · r has the even valuation 2 v_p(r), so an odd v refutes `IsSquare N` (question words: p-adic "
          "valuation parity, show N is not a perfect square, report v_p(N)); refs: p, N")
def _valuation_parity_nonsquare(args, value):
    op = "valuation_parity_nonsquare"
    p, n = signed_ints(op, args)
    if not sympy.isprime(p) or n < 1:
        raise LeanOpError("op_arg_type", f"{op}: p = {p} is not a prime or N = {n} is not positive")
    v, rest = _valuation(p, n)
    if v % 2 == 0:
        raise LeanOpError("op_arg_type", f"{op}: v_{p}({n}) = {v} is even, so its parity refutes no square")
    _disagree(op, [v], _ints(op, value, 1))
    st = _statement("value", "eq", NO_BINDERS, (f"¬ IsSquare ({n} : ℕ) ∧ padicValNat {p} {n} = ", _h(1)),
                    _one(value), "ℕ")
    proof = (f"have h1 : Fact (Nat.Prime {p}) := ⟨by norm_num⟩",
             f"have h2 : padicValNat {p} {n} = {v} := by",
             f"  rw [show ({n} : ℕ) = {p} ^ {v} * {rest} by norm_num, padicValNat.mul (by norm_num) (by norm_num),",
             "    padicValNat.prime_pow, padicValNat.eq_zero_of_not_dvd (by norm_num)]",
             "refine ⟨fun ⟨r, h3⟩ => ?_, h2⟩", "have h4 : r ≠ 0 := by", "  rintro rfl", "  norm_num at h3",
             f"have h5 := congrArg (padicValNat {p}) h3", "rw [padicValNat.mul h4 h4, h2] at h5", "omega")
    return LeanBuilt(st, proof, uniqueness_proof=_U_SECOND)


# ---------------------------------------------------------------- 34.21: Erdős–Gallai at k = 2 refutes a degree sequence

_EG_VERTICES = 5


@_lean_op("erdos_gallai_deficit", ("n",) * (_EG_VERTICES + 1), LANE_TYPED, "ℤ",
          "no simple graph on five vertices has the stated degrees: each degree is the sum of the adjacency "
          "indicators of its vertex (`Finset.card_filter`), adjacency is symmetric and loopless, and `omega` finds "
          "the Erdős–Gallai inequality at k = 2 violated; beside it the deficit L − R of the sorted sequence, L the "
          "two largest degrees, R = k(k − 1) + Σ min(dᵢ, k) (question words: Erdos-Gallai bound or criterion at "
          "k=2, no simple graph realizes or has degree sequence, not graphic, report the deficit L-R); refs: k, the "
          "five degrees")
def _erdos_gallai_deficit(args, value):
    op = "erdos_gallai_deficit"
    k, *degs = signed_ints(op, args)
    if k != 2 or len(degs) != _EG_VERTICES or any(not 0 <= x < _EG_VERTICES for x in degs):
        raise LeanOpError("op_arg_type", f"{op}: k = {k} and degrees {degs} are not five degrees below 5 at k = 2")
    srt = sorted(degs, reverse=True)
    left = srt[0] + srt[1]
    right = k * (k - 1) + sum(min(x, k) for x in srt[k:])
    if left <= right:
        raise LeanOpError("op_arg_type", f"{op}: {degs} meets the Erdős–Gallai bound at k = 2 ({left} ≤ {right})")
    _disagree(op, [left - right], _ints(op, value, 1))
    degrees = " ∧ ".join(f"G.degree {i} = {x}" for i, x in enumerate(degs))
    mins = " + ".join(f"min {x} {k}" for x in srt[k:])
    st = _statement("value", "eq", NO_BINDERS,
                    (f"(¬ ∃ G : SimpleGraph (Fin {_EG_VERTICES}), ∃ _ : DecidableRel G.Adj, {degrees}) ∧ "
                     f"({srt[0]} + {srt[1]} : ℤ) - ({k} * ({k} - 1) + ({mins})) = ", _h(1)), _one(value), "ℤ")
    pairs = [(i, j) for i in range(_EG_VERTICES) for j in range(i + 1, _EG_VERTICES)]
    hyps = " ".join(f"h{i + 2}" for i in range(_EG_VERTICES))
    proof = ["refine ⟨?_, by norm_num⟩", f"rintro ⟨G, h1, {', '.join(f'h{i + 2}' for i in range(_EG_VERTICES))}⟩",
             f"have h7 : ∀ i j : Fin {_EG_VERTICES}, (if G.Adj i j then 1 else 0 : ℕ) = if G.Adj j i then 1 else 0 := "
             f"fun (i j : Fin {_EG_VERTICES}) => by", "  simp only [G.adj_comm i j]",
             f"have h8 : ∀ i j : Fin {_EG_VERTICES}, (if G.Adj i j then 1 else 0 : ℕ) ≤ 1 := "
             f"fun (i j : Fin {_EG_VERTICES}) => by",
             "  split_ifs <;> norm_num",
             f"have h9 : ∀ i : Fin {_EG_VERTICES}, G.degree i = ∑ j : Fin {_EG_VERTICES}, if G.Adj i j then 1 else 0 := "
             f"fun (i : Fin {_EG_VERTICES}) => by", "  rw [← G.card_neighborFinset_eq_degree, G.neighborFinset_eq_filter, Finset.card_filter]",
             f"simp only [h9, Fin.sum_univ_five, SimpleGraph.irrefl, if_false] at {hyps}",
             f"simp only [{', '.join(f'h7 {j} {i}' for i, j in pairs)}] at {hyps}"]
    proof += [f"have h{10 + n} := h8 {i} {j}" for n, (i, j) in enumerate(pairs)]
    proof.append("omega")
    return LeanBuilt(st, tuple(proof), uniqueness_proof=_U_SECOND)
