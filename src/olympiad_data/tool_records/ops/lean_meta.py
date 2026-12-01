"""Lean ops of the method-recognition band 17 and the proof-ledger band 18 (Spec 03, W-M17).

Band 17 asks which route opens a problem, then asks for the value the route reaches. Band 18 asks for the
value a formal claim instantiates. The route name is never the answer of a lane these ops serve: each op
states the object the question asks about (a least value, a count, a residue, a solution set, an angle, a
length) and proves it. Lanes whose answer is a route name, a copy of the question or a hidden tie-break have
no op (the family files' coverage rows say why).

Every op computes its value from the question's numbers and refuses a guess that names another value
(`value_disagrees`), so a false statement never reaches the kernel. A verdict op decides its outcome from
the question's numbers and refuses a guess that names the other one (`lean_proof.check_decided`).

Why most ops take numbers, not math spans. The questions of bands 17 and 18 write `\\min\\,(36/x+x)`,
`\\min_{x>0}(…)`, `x\\equiv 2\\ (\\bmod\\ 5)` and `x\\in\\{0,…,8\\}`, which the transcriber does not read
(`unknown-command`, `subscript`, `ellipsis`; ignored/spec03/w-m17/census.md). A question number (`nN`)
is read in every template, so an op that takes numbers serves every template of its lane, and the op line's
predicate picks the numbers each wording writes. A binary minus is not part of a number (`x^2 − 10x` reads
the number 10), so an objective whose linear sign the numbers cannot carry has one op per sign pattern
(`two_square_min_*`), picked by a predicate on the question.
"""
from __future__ import annotations

from fractions import Fraction
from math import isqrt

from olympiad_data.tool_records import lane_spec as LS
from olympiad_data.tool_records.ops import transcribe as T
from olympiad_data.tool_records.ops.lean import (
    _U_SINGLETON,
    ADD,
    ATOM,
    BINDER,
    LANE_TYPED,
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
    binop,
    extremum_set,
    ident,
    is_least,
    minus,
    number_term,
    recipe,
    set_of,
    span_term,
    term,
)
from olympiad_data.tool_records.ops.lean_numtheory import crt_system
from olympiad_data.tool_records.ops.lean_proof import (
    check_decided,
    refuse_holes,
    signed_ints,
    verdict_op,
)

_U_EQ = "  intro v1 h\n  exact h.symm.trans t"
_E2 = "EuclideanSpace ℝ (Fin 2)"


# ---------------------------------------------------------------- shared checks

def _disagree(op: str, want, got) -> None:
    """Refuse a guess that is not the value the question's numbers give."""
    if want != got:
        raise LeanOpError("value_disagrees", f"{op}: the question's numbers give {want}; the guess is {got}")


def _guess(op: str, value) -> Fraction:
    """The rational a one-hole guess writes (`Lit` text `-13`, `4/3`, `5 / 2`)."""
    v = _one(value)
    if len(v) != 1:
        raise LeanOpError("op_typing", f"{op} takes one hole, got {len(v)}")
    text = v[0].text if isinstance(v[0], Lit) else str(v[0])
    try:
        return Fraction(text.replace(" ", ""))
    except ValueError:
        raise LeanOpError("op_value", f"{op}: the hole {text!r} is not a rational literal") from None


def _lit(q: Fraction) -> str:
    """A rational as a Lean literal, parenthesized when it is not a bare integer (an argument position)."""
    text = LS.lean_rational(q)
    return text if q.denominator == 1 and q >= 0 else f"({text})"


def _magnitudes(op: str, args) -> list:
    out = []
    for a in args:
        try:
            out.append(int(number_term(a, signed=False).text))
        except ValueError:
            raise LeanOpError("op_arg_type", f"{op}: {a.ref} {a.text!r} is not an integer") from None
    return out


def _int_square_root(n: int):
    """The integer square root of n when n is a perfect square ≥ 0, else None."""
    if n < 0:
        return None
    r = isqrt(n)
    return r if r * r == n else None


def _affine(a, var: str, b) -> str:
    """`a * x + b` as a Lean user writes it: `2 * x - 200`, `x + 3`, `2 * x` (a, b rational)."""
    head = var if a == 1 else f"{LS.lean_rational(Fraction(a))} * {var}"
    b = Fraction(b)
    if b == 0:
        return head
    return f"{head} {'+' if b > 0 else '-'} {LS.lean_rational(abs(b))}"


def _closed(c: int, d: int, var: str) -> str:
    """`c + d·var` as a Lean user writes it: no `0 +`, no `1 *` (`3 * n`, `5 + n`, `2 - 4 * n`, `n`, `-n`)."""
    if d == 0:
        return str(c)
    lin = var if abs(d) == 1 else f"{abs(d)} * {var}"
    if c == 0:
        return lin if d > 0 else f"-{lin}"
    return f"{c} {'+' if d > 0 else '-'} {lin}"


# ---------------------------------------------------------------- 17.1: the least value of q(x) = x² + bx + c

@_lean_op("quadratic_function_min", ("m",), LANE_TYPED, "ℝ",
          "`min q` of a named monic quadratic `q(x) = x² + bx + c`: `IsLeast (Set.range q)`, attained at x = −b/2, "
          "`(2x + b)² ≥ 0` bounds every value (question words: q(x) = …, give min q, exact solve or bounding); "
          "ref: the defining equation (the lane declares `functions=q`)")
def _quadratic_function_min(args, value):
    op = "quadratic_function_min"
    (span,) = args
    if span.kind != "Eq" or len(span.functions) != 1 or len(span.symbols) != 1:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not q(x) = a polynomial in x")
    lhs, rhs = span.parts
    if lhs.node.kind != "call" or lhs.node.text != span.functions[0]:
        raise LeanOpError("op_arg_type", f"{span.ref}: the left side is not a call of {span.functions[0]}")
    import sympy

    fn, var = span.functions[0], span.symbols[0]
    x = sympy.Symbol(var)
    poly = sympy.Poly(sympy.expand(rhs.value), x)
    if poly.degree() != 2 or poly.coeff_monomial(x ** 2) != 1:
        raise LeanOpError("op_arg_type", f"{span.ref}: {rhs.value} is not a monic quadratic in {var}")
    b, c = Fraction(str(poly.coeff_monomial(x))), Fraction(str(poly.coeff_monomial(1)))
    _disagree(op, c - b * b / 4, _guess(op, value))
    body = span_term(rhs)
    binders = NO_BINDERS.data(fn, "ℝ → ℝ").hyp(Term(f"∀ {var} : ℝ, {fn} {var} = {body.text}", BINDER))
    st = _statement("value", "IsLeast", binders, (f"IsLeast (Set.range {fn}) ", _Hole(1, True)), _one(value), "ℝ")
    hint = _affine(2, var, b)
    proof = (f"refine ⟨⟨{_lit(-b / 2)}, by rw [h1]; norm_num⟩, ?_⟩", f"rintro v ⟨{var}, rfl⟩", "rw [h1]",
             f"nlinarith [sq_nonneg ({hint})]")
    fun = f"(fun {var} => {body.text})"  # given, not unified (see `affine_value`)
    u = f"  intro v1 h\n  exact (h {fun} fun {var} => rfl).unique (t {fun} fun {var} => rfl)"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 17.7, 17.8: the least value of k/x + x on x > 0

@_lean_op("reciprocal_sum_min", ("n",), LANE_TYPED, "ℝ",
          "the minimum of `k/x + x` over `x > 0` is `2√k` at `x = √k` (AM-GM); the witness attains it and "
          "`(x − √k)² ≥ 0` bounds every value after `field_simp` (question words: x > 0, minimum, min (k/x + x), "
          "the theorem whose preconditions hold); ref: k, which the question writes in `\\min\\,(k/x+x)`, a span "
          "the transcriber does not read")
def _reciprocal_sum_min(args, value):
    op = "reciprocal_sum_min"
    (k,) = _magnitudes(op, args)
    r = _int_square_root(k)
    if not k or r is None:
        raise LeanOpError("op_arg_type", f"{op}: k = {k} is not a positive integer square")
    _disagree(op, Fraction(2 * r), _guess(op, value))
    obj = binop(binop(Term(str(k), ATOM), "/", ident("x")), "+", ident("x"))
    s = extremum_set(obj, ["x"], "ℝ", (binop(term("0"), "<", ident("x")),))
    st = is_least(s, _one(value)[0], "ℝ")
    proof = recipe("extremum_sos", witness=[Term(str(r), ATOM)], variables=["x"], constraints=1,
                   hints=[minus(ident("x"), Term(str(r), ATOM))], clear_denominators=True)
    return LeanBuilt(st, tuple(proof))


# ---------------------------------------------------------------- 17.15: the least value of two completed squares

def _two_square_min(sx: str, sy: str):
    def build(args, value):
        op = f"two_square_min_{'p' if sx == '+' else 'm'}{'p' if sy == '+' else 'm'}"
        b1, c1, b2, c2 = _magnitudes(op, args)
        bx, by = Fraction(b1 if sx == "+" else -b1), Fraction(b2 if sy == "+" else -b2)
        _disagree(op, c1 - bx * bx / 4 + c2 - by * by / 4, _guess(op, value))
        obj = Term(f"(x ^ 2 {sx} {b1} * x + {c1}) + (y ^ 2 {sy} {b2} * y + {c2})", ADD)
        st = is_least(extremum_set(obj, ["x", "y"], "ℝ"), _one(value)[0], "ℝ")
        hints = [Term(f"2 * x {sx} {b1}", ADD), Term(f"2 * y {sy} {b2}", ADD)]
        proof = recipe("extremum_sos", witness=[Term(_lit(-bx / 2), ATOM), Term(_lit(-by / 2), ATOM)],
                       variables=["x", "y"], constraints=0, hints=hints, clear_denominators=False)
        return LeanBuilt(st, tuple(proof))
    return build


_TWO_SQUARE_WHY = ("complete each square: `(x² {sx} bx + c) + (y² {sy} dy + e)` is least where both squares vanish; "
                   "`(2x {sx} b)² ≥ 0` and `(2y {sy} d)² ≥ 0` bound every value (question words: minimize, complete "
                   "both squares, two-move plan); refs: b, c, d, e; the op name carries the two linear signs, "
                   "which a question number cannot (`x^2 {sx} 10x` reads the number 10)")
for _sx, _sy in (("+", "+"), ("+", "-"), ("-", "+"), ("-", "-")):
    _name = f"two_square_min_{'p' if _sx == '+' else 'm'}{'p' if _sy == '+' else 'm'}"
    _lean_op(_name, ("n", "n", "n", "n"), LANE_TYPED, "ℝ", _TWO_SQUARE_WHY.format(sx=_sx, sy=_sy))(
        _two_square_min(_sx, _sy))


# ---------------------------------------------------------------- 17.3, 17.11: the subsets of an n-element set

@_lean_op("subset_count", ("n",), LANE_TYPED, "ℕ",
          "an n-element finite set has 2ⁿ subsets: `Finset.card_powerset` (question words: number of subsets, "
          "#subsets of an n-element set, independent choices); ref: n")
def _subset_count(args, value):
    op = "subset_count"
    (n,) = _magnitudes(op, args)
    _disagree(op, Fraction(2 ** n), _guess(op, value))
    binders = NO_BINDERS.data("α", "Type").data("S", "Finset α").hyp(Term(f"S.card = {n}", ATOM))
    st = _statement("value", "eq", binders, ("S.powerset.card = ", _h(1)), _one(value), "ℕ")
    u = (f"  intro v1 h\n  exact (h ℕ (Finset.range {n}) (Finset.card_range {n})).symm.trans "
         f"(t ℕ _ (Finset.card_range {n}))")
    return LeanBuilt(st, ("rw [Finset.card_powerset, h1]", "norm_num"), uniqueness_proof=u)


# ---------------------------------------------------------------- 17.4, 17.7: the least x ≥ 0 of two congruences

@_lean_op("crt_least", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the least natural x with x ≡ r₁ (mod m₁) and x ≡ r₂ (mod m₂): `IsLeast` of the solution set, its "
          "member checked by `norm_num`, every other member bounded by `omega` (question words: least x ≥ 0, "
          "smallest nonnegative x, x ≡ r (mod m)); refs: r₁, m₁, r₂, m₂")
def _crt_least(args, value):
    op = "crt_least"
    r1, m1, r2, m2 = signed_ints(op, args)
    if min(m1, m2) < 1 or min(r1, r2) < 0:
        raise LeanOpError("op_arg_type", f"{op} needs residues ≥ 0 and moduli ≥ 1, got {(r1, m1, r2, m2)}")
    merged = crt_system([(r1, m1), (r2, m2)])
    if merged is None:
        raise LeanOpError("op_arg_type", f"{op}: x ≡ {r1} (mod {m1}), x ≡ {r2} (mod {m2}) has no solution")
    _disagree(op, Fraction(merged[0]), _guess(op, value))
    s = Term(f"{{x : ℕ | x % {m1} = {r1} ∧ x % {m2} = {r2}}}", ATOM)
    st = is_least(s, _one(value)[0], "ℕ")
    proof = ("refine ⟨by norm_num, ?_⟩", "intro x h1", "simp only [Set.mem_setOf_eq] at h1", "omega")
    return LeanBuilt(st, proof)


# ---------------------------------------------------------------- 17.4: divisor pairs and square roots modulo m

@_lean_op("divisor_pair_count", ("n",), LANE_TYPED, "ℕ",
          "the pairs of positive integers x ≤ y with xy = N are the pairs of `Nat.divisorsAntidiagonal N` with "
          "x ≤ y, counted by `decide` (question words: pairs of positive integers x ≤ y, xy = N, count the "
          "pairs); ref: N")
def _divisor_pair_count(args, value):
    op = "divisor_pair_count"
    (n,) = _magnitudes(op, args)
    if not 1 <= n <= 10_000:
        raise LeanOpError("op_arg_type", f"{op}: N = {n} is outside 1..10000")
    _disagree(op, Fraction(sum(1 for d in range(1, isqrt(n) + 1) if n % d == 0)), _guess(op, value))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"((Nat.divisorsAntidiagonal {n}).filter (fun p : ℕ × ℕ => p.1 ≤ p.2)).card = ", _h(1)),
                    _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


@_lean_op("square_root_count", ("n", "n", "n", "n"), LANE_TYPED, "ℕ",
          "the x in {0, …, m − 1} with x² ≡ t (mod m), as the filter of `Finset.Icc 0 (m − 1)` the question writes, "
          "counted by `decide` (question words: how many x in {0,…,m−1}, x² ≡ t (mod m), count the solutions); refs: "
          "0 and m − 1 (the range), t, m")
def _square_root_count(args, value):
    op = "square_root_count"
    lo, hi, t, m = _magnitudes(op, args)
    if not 1 <= m <= 1000 or t >= m or (lo, hi) != (0, m - 1):
        raise LeanOpError("op_arg_type", f"{op}: needs the range 0..m−1 and 0 ≤ t < m ≤ 1000, got {lo}..{hi}, t = {t}, m = {m}")
    _disagree(op, Fraction(sum(1 for x in range(m) if x * x % m == t)), _guess(op, value))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"((Finset.Icc {lo} {hi}).filter (fun x : ℕ => x ^ 2 % {m} = {t})).card = ", _h(1)),
                    _one(value), "ℕ")
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


@_lean_op("linear_congruence_range", ("n", "n", "n", "n", "n"), LANE_TYPED, "Finset ℕ",
          "the x in the range {0, …, m − 1} the question writes with a·x ≡ b (mod m), as the filter of "
          "`Finset.Icc 0 (m − 1)`, decided (question words: compute x ∈ {0,…,m−1} with ax ≡ b (mod m)); refs: 0 and "
          "m − 1 (the range), a, b, m. The other wordings state no range: `linear_congruence_set` serves them")
def _linear_congruence_range(args, value):
    op = "linear_congruence_range"
    lo, hi, a, b, m = _magnitudes(op, args)
    if m < 1 or (lo, hi) != (0, m - 1):
        raise LeanOpError("op_arg_type", f"{op}: needs the range 0..m−1 for m = {m}, got {lo}..{hi}")
    if b >= m:
        raise LeanOpError("op_arg_type", f"{op}: the residue {b} is not below the modulus {m}")
    st = _statement("value", "eq", NO_BINDERS,
                    (f"(Finset.Icc {lo} {hi}).filter (fun x : ℕ => {a} * x % {m} = {b}) = ", _h(1)),
                    _one(value), "Finset ℕ")
    _disagree(op, LS.lean_literal({x for x in range(m) if a * x % m == b % m}, "Finset ℕ"), st.holes[0])
    return LeanBuilt(st, ("decide +kernel",), uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 17.5: the residue a set of moves preserves

@_lean_op("move_residue", ("n", "n", "n", "n"), LANE_TYPED, "ℤ",
          "every position reachable from s by the moves +a and −b keeps s's residue modulo m when m divides a "
          "and b: induction on `Relation.ReflTransGen`, each step closed by `omega` (question words: counter, "
          "moves +a or −b, invariant residue mod m); refs: s, a, the signed −b, m. The guess `r (mod m)` is read "
          "by one `read:` line per modulus, whose fixed text holds m")
def _move_residue(args, value):
    op = "move_residue"
    s, a, b, m = signed_ints(op, args)
    if m < 2 or a <= 0 or b >= 0 or a % m or b % m:
        raise LeanOpError("op_arg_type", f"{op}: needs moves +a, −b that m divides, got +{a}, {b}, m = {m}")
    _disagree(op, Fraction(s % m), _guess(op, value))
    rel = f"(fun a b : ℤ => b = a + {a} ∨ b = a - {-b})"
    st = _statement("value", "eq", NO_BINDERS,
                    (f"∀ n : ℤ, Relation.ReflTransGen {rel} {s} n → n % {m} = ", _h(1)), _one(value), "ℤ")
    proof = ("intro n h1", "induction h1 with", "| refl => norm_num", "| tail _ h2 h3 => rcases h2 with rfl | rfl <;> omega")
    u = f"  intro v1 h\n  exact (h {s} Relation.ReflTransGen.refl).symm.trans (t {s} Relation.ReflTransGen.refl)"
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 17.6: two substitutions

@_lean_op("reciprocal_square_sum", ("n",), LANE_TYPED, "ℝ",
          "from x + 1/x = s, x² + 1/x² = (x + 1/x)² − 2 = s² − 2: `field_simp` checks the identity, x ≠ 0 "
          "because 1/0 = 0 would break the hypothesis (question words: x + 1/x = s, find x² + 1/x², symmetric "
          "substitution); ref: s")
def _reciprocal_square_sum(args, value):
    op = "reciprocal_square_sum"
    (s,) = signed_ints(op, args)
    if s < 2:
        raise LeanOpError("op_arg_type", f"{op}: x + 1/x = {s} has no real x (s ≥ 2 needed for the witness of u)")
    _disagree(op, Fraction(s * s - 2), _guess(op, value))
    binders = NO_BINDERS.data("x", "ℝ").hyp(Term(f"x + 1 / x = {s}", ATOM))
    st = _statement("value", "eq", binders, ("x ^ 2 + 1 / x ^ 2 = ", _h(1)), _one(value), "ℝ")
    proof = ("have h2 : x ≠ 0 := by", "  rintro rfl", "  norm_num at h1",
             "have h3 : x ^ 2 + 1 / x ^ 2 = (x + 1 / x) ^ 2 - 2 := by", "  field_simp", "  ring", "rw [h3, h1]", "norm_num")
    d = s * s - 4
    w = f"({s} + √{d}) / 2"
    u = (f"  intro v1 h\n  have h1 : {w} + 1 / ({w}) = {s} := by\n"
         f"    have h2 := Real.sq_sqrt (show (0 : ℝ) ≤ {d} by norm_num)\n    have h3 := Real.sqrt_nonneg {d}\n"
         f"    field_simp\n    nlinarith\n  exact (h _ h1).symm.trans (t _ h1)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("quadratic_roots", ("m",), LANE_TYPED, "Set ℝ",
          "the real solutions of a monic quadratic equation with integer roots, written as the question writes it "
          "(expanded, or in a shifted variable u = x − h): `linear_combination` checks the factorization in x, then "
          "each factor gives a root, one root when the square is perfect (question words: solve, give all x, list "
          "every x, inner substitution, exact solve); ref: the equation")
def _quadratic_roots(args, value):
    op = "quadratic_roots"
    (span,) = args
    if span.kind != "Eq" or len(span.symbols) != 1:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not an equation in one variable")
    import sympy

    var = span.symbols[0]
    x = sympy.Symbol(var)
    lhs, rhs = span.parts
    poly = sympy.Poly(sympy.expand(lhs.value - rhs.value), x)
    roots = sorted(sympy.roots(poly).keys())
    if poly.degree() != 2 or poly.LC() != 1 or not all(r.is_Integer for r in roots):
        raise LeanOpError("op_arg_type", f"{span.ref}: {poly.as_expr()} = 0 is not a monic quadratic with integer roots")
    rs = [int(r) for r in roots]
    lo, hi = rs[0], rs[-1]
    st = _statement("value", "eq", NO_BINDERS, (f"{set_of(var, 'ℝ', span_term(span, flip=False)).text} = ", _h(1)),
                    _one(value), "Set ℝ")
    _disagree(op, LS.lean_literal(set(rs), "Set ℝ"), st.holes[0])
    factor = f"have h2 : ({_affine(1, var, -lo)}) * ({_affine(1, var, -hi)}) = 0 := by linear_combination h1"
    if lo == hi:
        proof = (f"ext {var}", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "constructor", "· intro h1",
                 f"  {factor}", "  rcases mul_eq_zero.1 h2 with h3 | h3 <;> linarith", "· rintro rfl", "  norm_num")
    else:
        proof = (f"ext {var}", "simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]", "constructor",
                 "· intro h1", f"  {factor}", "  rcases mul_eq_zero.1 h2 with h3 | h3", "  · left; linarith",
                 "  · right; linarith", "· rintro (rfl | rfl) <;> norm_num")
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 17.9: a parametric linear equation at a stated parameter

_NONE = "none"


@verdict_op("degenerate_linear", ("n", "n", "n"), (LS.VALUE_OUTCOME, _NONE),
            "`(a − k)x = d` at a stated a: the solution set is `{d / (a − k)}` when a ≠ k and `∅` when a = k and "
            "d ≠ 0; both are set equalities over ℝ closed by `linarith` (question words: solve (a − k)x = d for "
            "a = …, degenerate a, `none`, gate before dividing); refs: k, the signed d, a",
            hole_type="ℝ")
def _degenerate_linear(args, outcome, value):
    op = "degenerate_linear"
    k, d, a = signed_ints(op, args)
    decided = _NONE if a == k and d != 0 else (LS.VALUE_OUTCOME if a != k else None)
    check_decided(op, outcome, decided, (LS.VALUE_OUTCOME, _NONE), f"a − k = {a - k}, d = {d}")
    s = f"{{x : ℝ | ({a} - {k}) * x = {d}}}"
    empty = _statement("verdict", "prop", NO_BINDERS, (f"{s} = ∅",))
    if outcome == _NONE:
        refuse_holes(op, value)
        open_value = _statement("value", "singleton", NO_BINDERS, (f"{s} = {{", _h(1), "}"), [Lit("v1")], "ℝ")
        return LeanBuilt(empty, ("ext x", "simp only [Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false]",
                                 "intro h1", "linarith"),
                         others=((LS.VALUE_OUTCOME, open_value),),
                         refutes=((LS.VALUE_OUTCOME, ("rintro ⟨v1, h⟩", "rw [t] at h",
                                                      "exact Set.singleton_ne_empty v1 h.symm")),))
    _disagree(op, Fraction(d, a - k), _guess(op, value))
    st = _statement("value", "singleton", NO_BINDERS, (f"{s} = {{", _h(1), "}"), list(value), "ℝ")
    proof = ("ext x", "simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]", "constructor <;> intro h1 <;> linarith")
    return LeanBuilt(st, proof, uniqueness_proof=_U_SINGLETON, others=((_NONE, empty),),
                     refutes=((_NONE, ("intro h", "rw [t] at h", "exact Set.singleton_ne_empty _ h")),))


# ---------------------------------------------------------------- 17.12: a step recurrence

@_lean_op("step_recurrence_value", ("n", "n", "n"), LANE_TYPED, "ℝ",
          "f(x + 1) = f(x) + d with f(0) = c gives f(n) = c + dn on the naturals, by induction; then the asked "
          "value (question words: f(x+1) = f(x) + d, f(0) = c, find f(k), telescoping, chain substitution); refs: "
          "d, c, k")
def _step_recurrence_value(args, value):
    op = "step_recurrence_value"
    d, c, k = signed_ints(op, args)
    if k < 0:
        raise LeanOpError("op_arg_type", f"{op}: f({k}) is not a value the recurrence reaches from f(0)")
    _disagree(op, Fraction(c + d * k), _guess(op, value))
    binders = (NO_BINDERS.data("f", "ℝ → ℝ").hyp(Term(f"∀ x : ℝ, f (x + 1) = {_affine(1, 'f x', d)}", BINDER))
               .hyp(Term(f"f 0 = {c}", ATOM)))
    st = _statement("value", "eq", binders, (f"f {k} = ", _h(1)), _one(value), "ℝ")
    closed = _closed(c, d, "n")  # f n = c + d·n as a user writes it: `3 * n`, `5 + n`, `2 - 4 * n`
    # one tactic per step that cannot be closed early: `rw [h1, ih]` closes `f (n + 1) = n + 1` by rfl when c = 0,
    # d = 1, and a `ring` after it fails; `linear_combination` and `linarith` close or fail, never overshoot
    proof = (f"have h3 : ∀ n : ℕ, f n = {closed} := by", "  intro n", "  induction n with",
             "  | zero => simpa using h2", "  | succ n ih => push_cast; linear_combination h1 n + ih",
             f"have h4 := h3 {k}", "push_cast at h4", "linarith")
    fx = _closed(c, d, "x")
    u = (f"  intro v1 h\n  have h1 : ∀ x : ℝ, {_closed(c, d, '(x + 1)')} = {_affine(1, '(' + fx + ')', d)} := fun x => by ring\n"
         f"  exact (h (fun x => {fx}) h1 (by norm_num)).symm.trans (t (fun x => {fx}) h1 (by norm_num))")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 17.13: two secants from an outside point

_SECANT_U_LINES = (
    "  intro v1 h",
    "  have c1 : EuclideanGeometry.Cospherical {{(!₂[{a}, 0] : EuclideanSpace ℝ (Fin 2)), !₂[{b}, 0], !₂[0, {c}], !₂[0, ?1]}} := by",
    "    refine ⟨!₂[({a} + {b}) / 2, ({c} + ?1) / 2], dist (!₂[{a}, 0] : EuclideanSpace ℝ (Fin 2)) !₂[({a} + {b}) / 2, ({c} + ?1) / 2], ?_⟩",
    "    simp only [Set.mem_insert_iff, Set.mem_singleton_iff]",
    "    rintro p (rfl | rfl | rfl | rfl) <;> norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
    "  have n1 : (!₂[{a}, 0] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[{b}, 0] := fun h1 => by simpa using congrArg (fun v => v 0) h1",
    "  have n2 : (!₂[0, {c}] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[0, ?1] := fun h1 => by simpa using congrArg (fun v => v 1) h1",
    "  have a1 : ∠ (!₂[{a}, 0] : EuclideanSpace ℝ (Fin 2)) 0 !₂[{b}, 0] = 0 := by",
    "    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_zero_iff]",
    "    refine ⟨fun h1 => by simpa using congrArg (fun v => v 0) h1, {b} / {a}, by norm_num, by ext i; fin_cases i <;> norm_num⟩",
    "  have a2 : ∠ (!₂[0, {c}] : EuclideanSpace ℝ (Fin 2)) 0 !₂[0, ?1] = 0 := by",
    "    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_zero_iff]",
    "    refine ⟨fun h1 => by simpa using congrArg (fun v => v 1) h1, ?1 / {c}, by norm_num, by ext i; fin_cases i <;> norm_num⟩",
    "  have d1 : dist (!₂[{a}, 0] : EuclideanSpace ℝ (Fin 2)) 0 = {a} := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  have d2 : dist (!₂[{b}, 0] : EuclideanSpace ℝ (Fin 2)) 0 = {b} := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  have d3 : dist (!₂[0, {c}] : EuclideanSpace ℝ (Fin 2)) 0 = {c} := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]",
    "  exact (h _ _ _ _ _ c1 n1 n2 a1 a2 d1 d2 d3).symm.trans (t _ _ _ _ _ c1 n1 n2 a1 a2 d1 d2 d3)",
)
_SECANT_U = "\n".join(_SECANT_U_LINES)


@_lean_op("secant_power", ("n", "n", "n"), LANE_TYPED, "ℝ",
          "power of an outside point: two secants from P meet the circle at A, B and C, D, and PA·PB = PC·PD "
          "(`EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_zero`: A, B on one ray from P, "
          "C, D on another) (question words: P outside the circle, secant, PA, PB, PC, find PD); refs: PA, PB, PC")
def _secant_power(args, value):
    op = "secant_power"
    pa, pb, pc = _magnitudes(op, args)
    if min(pa, pb, pc) < 1 or pa == pb or pa * pb == pc * pc:
        raise LeanOpError("op_arg_type", f"{op}: PA = {pa}, PB = {pb}, PC = {pc} is not two secants "
                                         "(PA = PB or PA·PB = PC² makes a line tangent)")
    _disagree(op, Fraction(pa * pb, pc), _guess(op, value))
    binders = (NO_BINDERS.data("A B C D P", _E2).hyp(Term("EuclideanGeometry.Cospherical {A, B, C, D}", ATOM))
               .hyp(Term("A ≠ B", ATOM)).hyp(Term("C ≠ D", ATOM)).hyp(Term("∠ A P B = 0", ATOM))
               .hyp(Term("∠ C P D = 0", ATOM)).hyp(Term(f"dist A P = {pa}", ATOM)).hyp(Term(f"dist B P = {pb}", ATOM))
               .hyp(Term(f"dist C P = {pc}", ATOM)))
    st = _statement("value", "eq", binders, ("dist D P = ", _h(1)), _one(value), "ℝ")
    proof = ("have h9 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_zero h1 h2 h3 h4 h5",
             "rw [h6, h7, h8] at h9", "linarith")
    return LeanBuilt(st, proof, uniqueness_proof=_SECANT_U.format(a=pa, b=pb, c=pc))


# ---------------------------------------------------------------- 17.7 (beside): Ptolemy's theorem

PTOLEMY_MAX_RADIUS = 130  # the lattice circles x² + y² = R² the configuration search reads


def _lattice_circle(radius: int) -> list:
    """The lattice points of x² + y² = R², counterclockwise from the negative x-axis."""
    import math

    pts = set()
    for x in range(-radius, radius + 1):
        y = _int_square_root(radius * radius - x * x)
        if y is not None:
            pts |= {(x, y), (x, -y)}
    return sorted(pts, key=lambda p: math.atan2(p[1], p[0]))


def ptolemy_configuration(ab: int, bc: int, cd: int, da: int, ac: int):
    """Lattice points A, B, C, D in this order around a circle x² + y² = R² (R ≤ PTOLEMY_MAX_RADIUS) with the five
    given lengths, and R; None when no such circle holds them. The uniqueness proof `u` instantiates the statement
    at this configuration (a statement about every configuration says nothing unless one exists). The four points
    are taken in their order around the circle (a rotation or reversal of it), so ABCD is convex and its diagonals
    AC and BD cross: the `Sbtw` parameters of `u` lie in (0, 1)."""
    from itertools import combinations

    want = (ab * ab, bc * bc, cd * cd, da * da, ac * ac)

    def d2(p, q):
        return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2

    for radius in range(1, PTOLEMY_MAX_RADIUS + 1):
        if 2 * radius < max(ab, bc, cd, da, ac):
            continue
        for quad in combinations(_lattice_circle(radius), 4):
            for k in range(4):
                for order in (quad[k:] + quad[:k], tuple(reversed(quad[k:] + quad[:k]))):
                    a, b, c, d = order
                    if (d2(a, b), d2(b, c), d2(c, d), d2(d, a), d2(a, c)) == want:
                        return order, radius
    return None


def _segment_cut(p, q, r, s):
    """The parameters t, u with p + t(q − p) = r + u(s − r), as Fractions (the diagonals cross)."""
    (px, py), (qx, qy), (rx, ry), (sx, sy) = p, q, r, s
    det = (qx - px) * (ry - sy) - (qy - py) * (rx - sx)
    t = Fraction((rx - px) * (ry - sy) - (ry - py) * (rx - sx), det)
    u = Fraction((qx - px) * (ry - py) - (qy - py) * (rx - px), det)
    return t, u


def _pt(p) -> str:
    return f"!₂[{LS.lean_rational(p[0])}, {LS.lean_rational(p[1])}]"


def _ne_point(p, q) -> str:
    """`p ≠ q` for two points with a differing coordinate, read off that coordinate."""
    i = 0 if p[0] != q[0] else 1
    return f"fun h5 => by have h6 := congrArg (fun v : {_E2} => v {i}) h5; norm_num at h6"


_PTOLEMY_SIDES = (("A", "B"), ("C", "D"), ("B", "C"), ("D", "A"), ("A", "C"))


@_lean_op("ptolemy_diagonal", ("m", "m", "m", "m", "m"), LANE_TYPED, "ℝ",
          "Ptolemy's theorem for a cyclic quadrilateral ABCD whose diagonals AC and BD cross at P: "
          "AB·CD + BC·DA = AC·BD (`EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical`) "
          "(question words: cyclic ABCD, AB, CD, BC, DA, diagonal AC, find BD, recognize the theorem); refs: "
          "AB = ·, CD = ·, BC = ·, DA = ·, AC = ·, in this order")
def _ptolemy_diagonal(args, value):
    op = "ptolemy_diagonal"
    lengths = []
    for span, names in zip(args, _PTOLEMY_SIDES):
        if span.kind != "Eq" or tuple(span.symbols) != names or span.parts[1].node.kind != "int":
            raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not {''.join(names)} = a length")
        lengths.append(int(span.parts[1].value))
    ab, cd, bc, da, ac = lengths
    if min(lengths) < 1:
        raise LeanOpError("op_arg_type", f"{op}: a length is not positive: {lengths}")
    _disagree(op, Fraction(ab * cd + bc * da, ac), _guess(op, value))
    found = ptolemy_configuration(ab, bc, cd, da, ac)
    if found is None:
        raise LeanOpError("op_arg_type", f"{op}: no lattice circle of radius ≤ {PTOLEMY_MAX_RADIUS} holds "
                                         f"AB = {ab}, BC = {bc}, CD = {cd}, DA = {da}, AC = {ac}, so no `u`")
    (a, b, c, d), radius = found
    t_ac, t_bd = _segment_cut(a, c, b, d)
    p = (a[0] + t_ac * (c[0] - a[0]), a[1] + t_ac * (c[1] - a[1]))
    binders = (NO_BINDERS.data("A B C D P", _E2).hyp(Term("EuclideanGeometry.Cospherical {A, B, C, D}", ATOM))
               .hyp(Term("Sbtw ℝ A P C", ATOM)).hyp(Term("Sbtw ℝ B P D", ATOM)))
    for (x, y), n in zip(_PTOLEMY_SIDES, lengths):
        binders = binders.hyp(Term(f"dist {x} {y} = {n}", ATOM))
    st = _statement("value", "eq", binders, ("dist B D = ", _h(1)), _one(value), "ℝ")
    proof = (("have h9 := EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical h1 h2.angle₁₂₃_eq_pi "
              "h3.angle₁₂₃_eq_pi"), "rw [h4, h5, h6, h7, h8] at h9", "linarith")
    dist = "(by rw [h2]; exact h3 _ _ (by norm_num) (by norm_num))"
    sbtw = ("⟨⟨{t}, ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩, "
            "{n1}, {n2}⟩")
    u = (
        "  intro v1 h",
        "  have h2 : ∀ a b c d : ℝ, dist !₂[a, b] !₂[c, d] = √((a - c) ^ 2 + (b - d) ^ 2) := by",
        "    intro a b c d; simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]",
        "  have h3 : ∀ s r : ℝ, 0 ≤ r → s = r ^ 2 → √s = r := by",
        "    intro s r h4 h5; rw [h5, Real.sqrt_sq h4]",
        f"  have h4 := h {_pt(a)} {_pt(b)} {_pt(c)} {_pt(d)} {_pt(p)}",
        f"    ⟨!₂[0, 0], {radius}, by",
        "      simp only [Set.mem_insert_iff, Set.mem_singleton_iff]",
        "      rintro p (rfl | rfl | rfl | rfl) <;> rw [h2] <;> exact h3 _ _ (by norm_num) (by norm_num)⟩",
        "    " + sbtw.format(t=LS.lean_rational(t_ac), n1=_ne_point(p, a), n2=_ne_point(p, c)),
        "    " + sbtw.format(t=LS.lean_rational(t_bd), n1=_ne_point(p, b), n2=_ne_point(p, d)),
        "    " + " ".join([dist] * 5),
        "  rw [← h4, h2]",
        "  exact h3 _ _ (by norm_num) (by norm_num)",
    )
    return LeanBuilt(st, proof, uniqueness_proof="\n".join(u))


# ---------------------------------------------------------------- 17.14, 18.5, 18.13: distance from the origin

def _origin_dist(op: str, args, squared: bool, value) -> LeanBuilt:
    x, y = signed_ints(op, args)
    if (x, y) == (0, 0):
        raise LeanOpError("op_arg_type", f"{op}: B is the origin")
    sq = x * x + y * y
    if squared:
        _disagree(op, Fraction(sq), _guess(op, value))
    else:
        g = _guess(op, value)
        if g < 0 or g * g != sq:
            raise LeanOpError("value_disagrees", f"{op}: |AB|² = {sq}; the guess {g} is not its square root")
    lhs = f"dist (!₂[0, 0] : {_E2}) !₂[{x}, {y}]" + (" ^ 2" if squared else "")
    st = _statement("value", "eq", NO_BINDERS, (f"{lhs} = ", _h(1)), _one(value), "ℝ")
    first = ("rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]" if squared else
             "rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]")
    # one closing `norm_num`: a point on an axis leaves no goal after `simp`, so a second tactic would fail
    return LeanBuilt(st, (first, "norm_num [Fin.sum_univ_two]"), uniqueness_proof=_U_EQ)


@_lean_op("origin_distance", ("n", "n"), LANE_TYPED, "ℝ",
          "the distance from A = (0, 0) to B = (x, y) is √(x² + y²), `EuclideanSpace.dist_eq` and the square root "
          "of a perfect square (question words: A = (0,0), B = (x,y), compute AB, |AB|, coordinate opening); "
          "refs: x, y")
def _origin_distance(args, value):
    return _origin_dist("origin_distance", args, False, value)


@_lean_op("origin_distance_sq", ("n", "n"), LANE_TYPED, "ℝ",
          "the squared distance from A = (0, 0) to B = (x, y) is x² + y², `EuclideanSpace.dist_eq` and "
          "`Real.sq_sqrt` (question words: AB², squared distance leaf, anchored at the origin); refs: x, y")
def _origin_distance_sq(args, value):
    return _origin_dist("origin_distance_sq", args, True, value)


# ---------------------------------------------------------------- 17.2, 17.14, 18.9: opposite angles of a cyclic quadrilateral

_CYCLIC_PROOF = (
    "have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩",
    "have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩",
    "have h7 : A ≠ B := by",
    "  rintro rfl",
    "  rw [EuclideanGeometry.angle_self_right] at h4",
    "  nlinarith [Real.pi_pos]",
    "have h8 : A ≠ D := by",
    "  rintro rfl",
    "  rw [EuclideanGeometry.angle_self_left] at h4",
    "  nlinarith [Real.pi_pos]",
    "have h9 : (∡ B A D).sign ≠ 0 := by",
    "  rw [Real.Angle.sign_ne_zero_iff, EuclideanGeometry.oangle_ne_zero_and_ne_pi_iff_affineIndependent]",
    "  exact (h1.subset (by intro x; simp; tauto)).affineIndependent_of_ne h7.symm h3.left_ne_right h8",
    "have h10 := h2.oangle_sign_eq_of_sbtw h3",
    "have h11 := h2.symm.oangle_sign_eq_of_sbtw h3",
    "have h12 : C ≠ B := by",
    "  rintro rfl",
    "  rw [EuclideanGeometry.oangle_self_right, Real.Angle.sign_zero, EuclideanGeometry.oangle_rotate_sign] at h10",
    "  exact h9 h10",
    "have h13 : C ≠ D := by",
    "  rintro rfl",
    "  rw [EuclideanGeometry.oangle_self_left, Real.Angle.sign_zero, EuclideanGeometry.oangle_rev, Real.Angle.sign_neg] at h11",
    "  revert h9 h11",
    "  cases (∡ B A C).sign <;> decide +kernel",
    "have h14 : (2 : ℤ) • ∡ B C D = (2 : ℤ) • ∡ B A D :=",
    "  (h1.subset (by intro x; simp; tauto) : EuclideanGeometry.Cospherical {B, C, A, D}).two_zsmul_oangle_eq h12 h13 h7 h8",
    "have h15 : (∡ B C D).sign = -(∡ B A D).sign := by",
    "  rw [← EuclideanGeometry.oangle_rotate_sign B C D, h11, ← EuclideanGeometry.oangle_rotate_sign C A B,",
    "    ← EuclideanGeometry.oangle_rotate_sign A B C, EuclideanGeometry.oangle_rev A C B, Real.Angle.sign_neg, ← h10,",
    "    EuclideanGeometry.oangle_rotate_sign B A D]",
    "have h16 := EuclideanGeometry.cos_oangle_eq_cos_angle h12.symm h13.symm",
    "rw [Real.Angle.eq_add_pi_of_two_zsmul_eq_of_sign_eq_neg _ _ h14 h15 h9, Real.Angle.cos_add_pi,",
    "  EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, EuclideanGeometry.angle_comm, h4, ← Real.cos_pi_sub] at h16",
    "have h17 := Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨EuclideanGeometry.angle_nonneg B C D, EuclideanGeometry.angle_le_pi B C D⟩ h16",
    "linarith",
)

_CYCLIC_U_LINES = (
    "  intro v1 h",
    "  have h1 : ∀ x : ℝ, 0 < x → x < π / 2 → ∃ A B C D P : EuclideanSpace ℝ (Fin 2), EuclideanGeometry.Cospherical {{A, B, C, D}} ∧ Sbtw ℝ A P C ∧ Sbtw ℝ B P D ∧ ∠ D A B = 2 * x := by",
    "    intro x h2 h3",
    "    have h4 : 0 < Real.cos x := Real.cos_pos_of_mem_Ioo ⟨by linarith, h3⟩",
    "    have h5 : 0 < Real.sin x := Real.sin_pos_of_pos_of_lt_pi h2 (by linarith)",
    "    have h6 := Real.sin_sq_add_cos_sq x",
    "    refine ⟨0, (2 * Real.cos x) • !₂[Real.cos x, Real.sin x], !₂[2, 0], (2 * Real.cos x) • !₂[Real.cos (-x), Real.sin (-x)], !₂[2 * Real.cos x ^ 2, 0], ⟨!₂[1, 0], 1, ?_⟩, ⟨⟨Real.cos x ^ 2, ⟨by positivity, by nlinarith⟩, ?_⟩, ?_, ?_⟩, ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, ?_, ?_⟩, ?_⟩",
    "    · simp only [Set.mem_insert_iff, Set.mem_singleton_iff]",
    "      rintro p (rfl | rfl | rfl | rfl) <;> simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_one] <;> nlinarith",
    "    · ext i; fin_cases i <;> simp [AffineMap.lineMap_apply]; ring",
    "    · intro h7; have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7; simp at h8; nlinarith",
    "    · intro h7; have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7; simp at h8; rcases h8 with h8 | h8 <;> nlinarith",
    "    · ext i; fin_cases i <;> simp [AffineMap.lineMap_apply] <;> ring",
    "    · intro h7; have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h7; simp at h8; rcases h8 with h8 | h8 <;> nlinarith",
    "    · intro h7; have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h7; simp at h8; rcases h8 with h8 | h8 <;> nlinarith",
    "    · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_smul_left_of_pos _ _ (by positivity), InnerProductGeometry.angle_smul_right_of_pos _ _ (by positivity), InnerProductGeometry.angle]",
    "      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]",
    "      rw [← sub_eq_add_neg, ← Real.cos_add, ← two_mul]",
    "      exact Real.arccos_cos (by linarith) (by linarith)",
    "  obtain ⟨A, B, C, D, P, h2, h3, h4, h5⟩ := h1 ({a} * π / 360) (by positivity) (by linarith [Real.pi_pos])",
    "  have h6 : ∠ D A B = {a} * π / 180 := by rw [h5]; ring",
    "  have h7 := (h _ _ _ _ _ h2 h3 h4 h6).symm.trans (t _ _ _ _ _ h2 h3 h4 h6)",
    "  nlinarith [Real.pi_pos]",
)
_CYCLIC_U = "\n".join(_CYCLIC_U_LINES)


@_lean_op("cyclic_opposite_angle", ("n",), LANE_TYPED, "ℝ",
          "the opposite angles of a convex cyclic quadrilateral are supplementary: the inscribed angles on chord BD "
          "agree mod π (`Cospherical.two_zsmul_oangle_eq`), A and C lie on opposite sides of BD because the "
          "diagonals cross (`Sbtw.oangle_sign_eq_of_sbtw`), so ∡BCD = ∡BAD + π and the cosines are opposite "
          "(question words: cyclic ABCD, ∠A, find ∠C, opposite angle, supplementary); ref: ∠A in degrees. "
          "Convexity is the diagonals crossing at P; ∠A = 90° is refused: ∠C = 90° copies the question")
def _cyclic_opposite_angle(args, value):
    op = "cyclic_opposite_angle"
    (a,) = _magnitudes(op, args)
    if not 0 < a < 180 or a == 90:
        raise LeanOpError("op_arg_type", f"{op}: ∠A = {a}° is not an angle of a convex quadrilateral other than 90°")
    _disagree(op, Fraction(180 - a), _guess(op, value))
    binders = (NO_BINDERS.data("A B C D P", _E2).hyp(Term("EuclideanGeometry.Cospherical {A, B, C, D}", ATOM))
               .hyp(Term("Sbtw ℝ A P C", ATOM)).hyp(Term("Sbtw ℝ B P D", ATOM))
               .hyp(Term(f"∠ D A B = {a} * π / 180", ATOM)))
    st = _statement("value", "eq", binders, ("∠ B C D = ", _h(1), " * π / 180"), _one(value), "ℝ")
    return LeanBuilt(st, _CYCLIC_PROOF, uniqueness_proof=_CYCLIC_U.format(a=a))


# ---------------------------------------------------------------- 17.2: the points a line y = c shares with x² + y² = R

@_lean_op("line_circle_count", ("n", "n"), LANE_TYPED, "ℕ",
          "the circle x² + y² = R meets the line y = c in the points (±√(R − c²), c): two when c² < R, one when "
          "c² = R, none when c² > R; the set is computed and counted with `Set.ncard_pair`, `ncard_singleton` or "
          "`ncard_empty` (question words: how many points meet circle x² + y² = R and line y = c, intersection "
          "count); refs: R, c")
def _line_circle_count(args, value):
    op = "line_circle_count"
    r2, c = signed_ints(op, args)
    if r2 < 1:
        raise LeanOpError("op_arg_type", f"{op}: x² + y² = {r2} is not a circle")
    disc = r2 - c * c
    count = 2 if disc > 0 else (1 if disc == 0 else 0)
    _disagree(op, Fraction(count), _guess(op, value))
    s = f"{{p : ℝ × ℝ | p.1 ^ 2 + p.2 ^ 2 = {r2} ∧ p.2 = {c}}}"
    st = _statement("value", "eq", NO_BINDERS, (f"{s}.ncard = ", _h(1)), _one(value), "ℕ")
    cc = f"({c})" if c < 0 else str(c)
    if count == 0:
        proof = (f"have h1 : {s} = ∅ := by", "  ext ⟨x, y⟩",
                 "  simp only [Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false, not_and]", "  rintro h2 rfl",
                 "  nlinarith [sq_nonneg x]", "rw [h1, Set.ncard_empty]")
    elif count == 1:
        proof = (f"have h1 : {s} = {{(0, {cc})}} := by", "  ext ⟨x, y⟩",
                 "  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]", "  constructor",
                 "  · rintro ⟨h2, rfl⟩", "    exact ⟨by nlinarith, rfl⟩", "  · rintro ⟨rfl, rfl⟩", "    norm_num",
                 "rw [h1, Set.ncard_singleton]")
    else:
        r = _int_square_root(disc)
        w = str(r) if r is not None else f"√{disc}"
        head = (f"have h1 : {s} = {{({w}, {cc}), (-{w}, {cc})}} := by", "  ext ⟨x, y⟩",
                "  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff, Prod.mk.injEq]")
        sq = () if r is not None else (f"  have h2 := Real.sq_sqrt (show (0 : ℝ) ≤ {disc} by norm_num)",)
        i = 2 if r is not None else 3  # the names stay consecutive: h2 is the square root's square when there is one
        body = ("  constructor", f"  · rintro ⟨h{i}, rfl⟩",
                f"    have h{i + 1} : (x - {w}) * (x + {w}) = 0 := by nlinarith",
                f"    rcases mul_eq_zero.1 h{i + 1} with h{i + 2} | h{i + 2}", "    · left; exact ⟨by linarith, rfl⟩",
                "    · right; exact ⟨by linarith, rfl⟩",
                "  · rintro (⟨rfl, rfl⟩ | ⟨rfl, rfl⟩) <;> constructor <;> " + ("norm_num" if r is not None else "nlinarith"))
        tail = (("rw [h1, Set.ncard_pair (by norm_num)]",) if r is not None else
                (f"have h2 := Real.sqrt_pos.2 (show (0 : ℝ) < {disc} by norm_num)",
                 "rw [h1, Set.ncard_pair fun h3 => by linarith [congrArg Prod.fst h3]]"))
        proof = head + sq + body + tail
    return LeanBuilt(st, proof, uniqueness_proof=_U_EQ)


# ---------------------------------------------------------------- 18.1, 18.3: an affine function at a point

@_lean_op("affine_value", ("m", "m"), LANE_TYPED, "ℤ",
          "f(x) = ax + b on the integers evaluated at a stated point: rewrite with the definition, then "
          "`norm_num` (question words: f(x) = …, at x = k, instantiate f(k), integer-domain affine goal); refs: the "
          "definition (the lane declares `functions=f`), then the point as `x = k` or `f(k)`")
def _affine_value(args, value):
    op = "affine_value"
    span, at = args
    if span.kind != "Eq" or len(span.functions) != 1 or len(span.symbols) != 1:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not f(x) = an expression in x")
    lhs, rhs = span.parts
    fn, var = span.functions[0], span.symbols[0]
    if lhs.node.kind != "call" or lhs.node.text != fn:
        raise LeanOpError("op_arg_type", f"{span.ref}: the left side is not a call of {fn}")
    import sympy

    x = sympy.Symbol(var)
    poly = sympy.Poly(sympy.expand(rhs.value), x)
    if poly.degree() > 1:
        raise LeanOpError("op_arg_type", f"{span.ref}: {rhs.value} is not affine in {var}")
    if at.kind == "Eq" and at.parts[0].node.kind == "sym" and at.parts[0].node.text == var:
        k = at.parts[1].value
    elif at.kind == "Expr" and at.node.kind == "call" and at.node.text == fn:
        k = T.Term(at.node.args[0]).value
    else:
        raise LeanOpError("op_arg_type", f"{at.ref} {at.text!r} is neither {var} = k nor {fn}(k)")
    if not getattr(k, "is_Integer", False):
        raise LeanOpError("op_arg_type", f"{at.ref}: the point {k} is not an integer")
    k = int(k)
    _disagree(op, Fraction(int(poly.eval(k))), _guess(op, value))
    body = span_term(rhs)
    binders = NO_BINDERS.data(fn, "ℤ → ℤ").hyp(Term(f"∀ {var} : ℤ, {fn} {var} = {body.text}", BINDER))
    st = _statement("value", "eq", binders, (f"{fn} {k if k >= 0 else f'({k})'} = ", _h(1)), _one(value), "ℤ")
    # the function is given, not unified: `h _ fun x => rfl` abstracts the wrong occurrence when the point equals a
    # constant of the definition (f(x) = 10x − 100 at 100 unified f with fun x => 10 * 100 − x)
    fun = f"(fun {var} => {body.text})"
    u = f"  intro v1 h\n  exact (h {fun} fun {var} => rfl).symm.trans (t {fun} fun {var} => rfl)"
    return LeanBuilt(st, ("norm_num [h1]",), uniqueness_proof=u)


# ---------------------------------------------------------------- 18.1: two identities from a sum and a difference or product

@_lean_op("difference_of_squares", ("n", "n"), LANE_TYPED, "ℝ",
          "a² − b² = (a + b)(a − b), so the given sum and difference give the value (question words: a + b = s, "
          "a − b = d, instantiate a² − b², difference of squares); refs: s, d")
def _difference_of_squares(args, value):
    op = "difference_of_squares"
    s, d = signed_ints(op, args)
    _disagree(op, Fraction(s * d), _guess(op, value))
    binders = NO_BINDERS.data("a b", "ℝ").hyp(Term(f"a + b = {s}", ATOM)).hyp(Term(f"a - b = {d}", ATOM))
    st = _statement("value", "eq", binders, ("a ^ 2 - b ^ 2 = ", _h(1)), _one(value), "ℝ")
    proof = ("have h3 : a ^ 2 - b ^ 2 = (a + b) * (a - b) := by ring", "rw [h3, h1, h2]", "norm_num")
    a, b = _lit(Fraction(s + d, 2)), _lit(Fraction(s - d, 2))
    u = (f"  intro v1 h\n  exact (h {a} {b} (by norm_num) (by norm_num)).symm.trans "
         f"(t {a} {b} (by norm_num) (by norm_num))")
    return LeanBuilt(st, proof, uniqueness_proof=u)


@_lean_op("sum_product_square_sum", ("n", "n"), LANE_TYPED, "ℝ",
          "a² + b² = (a + b)² − 2ab, so the given sum and product give the value; real a, b with that sum and "
          "product exist exactly when s² ≥ 4p, and `u` builds them as the roots of z² − sz + p (question words: "
          "a + b = s, ab = p, instantiate a² + b²); refs: s, p")
def _sum_product_square_sum(args, value):
    op = "sum_product_square_sum"
    s, p = signed_ints(op, args)
    disc = s * s - 4 * p
    if disc < 0:
        raise LeanOpError("op_arg_type", f"{op}: no real a, b have a + b = {s} and ab = {p} (s² − 4p = {disc} < 0)")
    _disagree(op, Fraction(s * s - 2 * p), _guess(op, value))
    binders = NO_BINDERS.data("a b", "ℝ").hyp(Term(f"a + b = {s}", ATOM)).hyp(Term(f"a * b = {p}", ATOM))
    st = _statement("value", "eq", binders, ("a ^ 2 + b ^ 2 = ", _h(1)), _one(value), "ℝ")
    proof = ("have h3 : a ^ 2 + b ^ 2 = (a + b) ^ 2 - 2 * (a * b) := by ring", "rw [h3, h1, h2]", "norm_num")
    r = _int_square_root(disc)
    if r is not None:
        a, b = _lit(Fraction(s + r, 2)), _lit(Fraction(s - r, 2))
        u = (f"  intro v1 h\n  exact (h {a} {b} (by norm_num) (by norm_num)).symm.trans "
             f"(t {a} {b} (by norm_num) (by norm_num))")
    else:
        a, b = f"(({s} + √{disc}) / 2)", f"(({s} - √{disc}) / 2)"
        u = (f"  intro v1 h\n  have h1 := Real.sq_sqrt (show (0 : ℝ) ≤ {disc} by norm_num)\n"
             f"  have h2 : {a} + {b} = {s} := by ring\n  have h3 : {a} * {b} = {p} := by linear_combination -h1 / 4\n"
             f"  exact (h _ _ h2 h3).symm.trans (t _ _ h2 h3)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 18.1, 18.4, 18.8, 18.11: the square gap at stated a, b

def _gap(square: bool):
    def build(args, value):
        op = "square_gap_square" if square else "square_gap"
        a, b = signed_ints(op, args)
        _disagree(op, Fraction((a - b) ** 2), _guess(op, value))
        # the numerals in place (STYLE §4.3, L68): `a = 2` as a hypothesis would only rename the numeral
        lb = str(b) if b >= 0 else f"({b})"
        la = str(a) if a >= 0 else f"({a})"
        lhs = (f"(({a} : ℤ) - {lb}) ^ 2" if square else f"({a} : ℤ) ^ 2 + {lb} ^ 2 - 2 * {la} * {lb}")
        st = _statement("value", "eq", NO_BINDERS, (f"{lhs} = ", _h(1)), _one(value), "ℤ")
        return LeanBuilt(st, ("norm_num",), uniqueness_proof=_U_EQ)
    return build


_lean_op("square_gap", ("n", "n"), LANE_TYPED, "ℤ",
         "the gap a² + b² − 2ab of AM-GM at stated a and b (question words: square gap, instantiate a² + b² − 2ab, "
         "exact gap in a² + b² ≥ 2ab, verify the leaf); refs: a, b")(_gap(False))
_lean_op("square_gap_square", ("n", "n"), LANE_TYPED, "ℤ",
         "the same gap written as the square the question names, (a − b)² (question words: compute (a − b)², "
         "give (a−b)²); refs: a, b")(_gap(True))


# ---------------------------------------------------------------- 18.6: the square table and the residue it excludes

@_lean_op("square_residue_obstruction", ("n", "n"), LANE_TYPED, "Finset ℕ",
          "the squares modulo m are the image of `Finset.range m` under n ↦ n² mod m, and a residue t outside that "
          "set is no square of `ZMod m`; both conjuncts are decided (question words: certify no integer x has "
          "x² ≡ t (mod m), contradiction skeleton, report the square-residue set); refs: t, m")
def _square_residue_obstruction(args, value):
    op = "square_residue_obstruction"
    t, m = _magnitudes(op, args)
    squares = {k * k % m for k in range(m)} if 2 <= m <= 100 else None
    if squares is None or t >= m or t in squares:
        raise LeanOpError("op_arg_type", f"{op}: {t} is not a non-residue below the modulus {m}")
    st = _statement("value", "eqs", NO_BINDERS,
                    (f"(Finset.range {m}).image (fun n : ℕ => n ^ 2 % {m}) = ", _h(1), f" ∧ ∀ x : ZMod {m}, x ^ 2 ≠ {t}"),
                    _one(value), "Finset ℕ")
    _disagree(op, LS.lean_literal(squares, "Finset ℕ"), st.holes[0])
    return LeanBuilt(st, ("exact ⟨by decide +kernel, by decide +kernel⟩",),
                     uniqueness_proof="  intro v1 h\n  exact h.1.symm.trans t.1")


# ---------------------------------------------------------------- 18.15: a linear lower bound

@_lean_op("linear_lower_bound", ("m",), LANE_TYPED, "ℤ",
          "the integers x with `ax + b ≥ c` (a > 0, a ∣ c − b) are the x ≥ (c − b)/a: the solution set is "
          "`Set.Ici ((c − b)/a)`, both inclusions by `omega` (question words: normalize ax + b ≥ c over the "
          "integers, typed atoms, give the bound on x, solved bound); ref: the inequality. Every 18.15 question "
          "has integer coefficients and an integer bound, and one template says `over the integers`, so the lane "
          "states every question over ℤ (one hole type per lane)")
def _linear_lower_bound(args, value):
    op = "linear_lower_bound"
    (span,) = args
    if span.kind != "Rel" or span.relation != ">=" or len(span.symbols) != 1:
        raise LeanOpError("op_arg_type", f"{span.ref} {span.text!r} is not `ax + b ≥ c`")
    import sympy

    var = span.symbols[0]
    x = sympy.Symbol(var)
    lhs, rhs = span.parts
    poly = sympy.Poly(sympy.expand(lhs.value - rhs.value), x)
    a, b = poly.coeff_monomial(x), poly.coeff_monomial(1)
    if poly.degree() != 1 or not (a.is_Integer and b.is_Integer) or a <= 0 or b % a != 0:
        raise LeanOpError("op_arg_type", f"{span.ref}: {poly.as_expr()} ≥ 0 is not an integer lower bound on {var}")
    _disagree(op, Fraction(int(-b / a)), _guess(op, value))
    st = _statement("value", "eq", NO_BINDERS,
                    (f"{set_of(var, 'ℤ', span_term(span)).text} = Set.Ici ", _Hole(1, True)), _one(value), "ℤ")
    proof = (f"ext {var}", "simp only [Set.mem_setOf_eq, Set.mem_Ici]", "omega")
    return LeanBuilt(st, proof, uniqueness_proof="  intro v1 h\n  exact Set.Ici_inj.1 (h.symm.trans t)")
