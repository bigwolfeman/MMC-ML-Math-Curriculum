"""Lean ops of the calculus-foundations band 36 (Spec 03, W-C36).

| op | stage | statement |
|---|---|---|
| `limit_by_cancellation` | 36.2 | `Filter.Tendsto (fun x => (x² − b x + c)/(x − a)) (nhdsWithin a {a}ᶜ) (nhds L)`: the factor x − a cancels |
| `least_index_above` | 36.10 | `IsLeast {n : ℕ \\| n/(n + s) > p/q} N` |
| `difference_quotient` | 36.1 | `(p : ℝ → ℝ) (h1 : p = fun x => e) : (p (x0 + h) - p x0) / h = v` (W-READ) |
| `max_over_candidates` | 36.7 | `IsGreatest {v : ℝ \| ∃ x : ℝ, x ∈ ({c₁, …} : Set ℝ) ∧ v = e} v`: p is used once, so it is written in place (L68), and an expression in place takes the set-builder (STYLE §5.6, L49) (W-READ) |
| `definite_integral_ftc` | 36.9 | `(∫ x in a..b, (e)) = v` by the FTC with the antiderivative F and its `HasDerivAt` chain (W-READ) |

The band-36 questions write a polynomial in prose (`Data: p(x)=-6x^2 - 7x - 7.`) with no `$…$` span. W-READ's
ops read it through the prose reference `eN` (`transcribe.read_prose`: every sign as written, an unwritten
coefficient 1 read), which needs `e` in `lean.LEAN_PARAM_KINDS`. Each checks the head of every reference (a
function `p(x)=`, the values `x0=` and `h=`, an integral `∫_{a}^{b} (e) dx`) and never reads a number by its
position. 36.11 does not define its series and 36.12 does not fix its δ. The family file's coverage rows give the
counts.

Why these two ops take numbers. 36.2 and 36.10 also write their data in prose, but every draw of the stage writes
it in one shape: `lim_{x→a} (x^2−bx+c)/(x−a)` (every sign of a, b and c a unary minus the reading keeps) and
`a_n=n/(n+s), c=p/q`. The lane's op line selects only a question that writes that shape (a `search(...)`
predicate on the whole data), and the op checks that the numbers are an instance of it (the exponent 2, the same
a twice, a a root of the numerator; 0 < p < q), so a question in another shape is not compiled.

Every op computes its value from the question's numbers and refuses a guess that names another value
(`value_disagrees`).
"""
from __future__ import annotations

from fractions import Fraction

from olympiad_data.tool_records.ops.lean import (
    ATOM,
    BINDER,
    LANE_TYPED,
    NO_BINDERS,
    REL,
    LeanBuilt,
    LeanOpError,
    Lit,
    Term,
    _Hole,
    _lean_op,
    _one,
    _statement,
    app,
    binop,
    is_greatest,
    number_term,
    span_term,
    structure_terms,
    value_eq,
)
from olympiad_data.tool_records.ops.lean_proof import signed_ints

_U_LEAST = "  intro v1 h\n  exact h.unique t"
_U_LIMIT = "  intro v1 h\n  exact tendsto_nhds_unique h t"


def _guess(op: str, value) -> Fraction:
    """The rational a one-hole lane-typed guess writes (`Lit` text `-4`, `5`)."""
    vals = _one(value)
    if len(vals) != 1:
        raise LeanOpError("op_typing", f"{op} takes one hole, got {len(vals)}")
    text = (vals[0].text if isinstance(vals[0], Lit) else str(vals[0])).replace(" ", "")
    try:
        return Fraction(text)
    except ValueError:
        raise LeanOpError("op_value", f"{op}: the hole {text!r} is not a rational literal") from None


def _disagree(op: str, want, got) -> None:
    if want != got:
        raise LeanOpError("value_disagrees", f"{op}: the question's numbers give {want}; the guess is {got}")


def _signed(n: int) -> str:
    """A signed integer in argument position: `(-3)`, `7`."""
    return f"({n})" if n < 0 else str(n)


# ---------------------------------------------------------------- 36.2: a limit by factoring and cancelling

@_lean_op("limit_by_cancellation", ("n", "n", "n", "n", "n"), LANE_TYPED, "ℝ",
          "x² − b x + c with the root a is (x − a)(x − r), r = b − a, so on x ≠ a the quotient is x − r and its "
          "limit at a is a − r (`Filter.Tendsto.congr'` on `nhdsWithin a {a}ᶜ`, `field_simp`, `ring`; `u` by "
          "`tendsto_nhds_unique`) (question words: evaluate the limit by factoring and cancelling, lim_{x→a}); "
          "refs: a, the exponent 2, b, c, the a of the denominator, in the order `lim_{x→a} (x^2−bx+c)/(x−a)` "
          "writes them")
def _limit_by_cancellation(args, value):
    op = "limit_by_cancellation"
    a, two, b, c, a2 = signed_ints(op, args)
    if two != 2 or a2 != a or a * a - b * a + c != 0:
        raise LeanOpError("op_arg_type", f"{op}: (x^{two} − {b}x + {c})/(x − {a2}) at x → {a} is not a quadratic "
                                         "over x − a with the root a")
    r = b - a
    limit = a - r
    _disagree(op, Fraction(limit), _guess(op, value))
    ta, _, tb, tc, _ = (number_term(x).text for x in args)
    near = f"nhdsWithin {_signed(a)} {{{ta}}}ᶜ"
    fn = f"fun x : ℝ => (x ^ 2 - {tb} * x + {tc}) / (x - {ta})"
    st = _statement("value", "eq", NO_BINDERS, (f"Filter.Tendsto ({fn}) ({near}) (nhds ", _Hole(1, True), ")"),
                    _one(value), "ℝ")
    proof = (f"have h1 : Filter.Tendsto (fun x : ℝ => x - {r}) ({near}) (nhds ({ta} - {r})) :=",
             f"  ((continuous_sub_right ({r} : ℝ)).tendsto {_signed(a)}).mono_left nhdsWithin_le_nhds",
             f"rw [show ({ta} : ℝ) - {r} = {limit} by norm_num] at h1",
             "refine h1.congr' ?_", "filter_upwards [self_mem_nhdsWithin] with x h2",
             f"have h3 : x - {ta} ≠ 0 := sub_ne_zero.2 h2", "field_simp", "ring")
    return LeanBuilt(st, proof, uniqueness_proof=_U_LIMIT)


# ---------------------------------------------------------------- 36.10: the least index above a threshold

@_lean_op("least_index_above", ("n", "n", "n"), LANE_TYPED, "ℕ",
          "n/(n + s) > p/q holds exactly when n (q − p) > p s, so the least such n is ⌊p s/(q − p)⌋ + 1: `IsLeast`, "
          "the member by `norm_num`, every smaller n refuted by `interval_cases` (question words: find the least n "
          "with a_n > c, a_n = n/(n+s), c = p/q); refs: s, p, q")
def _least_index_above(args, value):
    op = "least_index_above"
    s, p, q = signed_ints(op, args)
    if s < 1 or not 0 < p < q:
        raise LeanOpError("op_arg_type", f"{op}: a_n = n/(n+{s}), c = {p}/{q} is not a positive shift and a "
                                         "threshold in (0, 1)")
    least = p * s // (q - p) + 1
    _disagree(op, Fraction(least), _guess(op, value))
    st = _statement("value", "IsLeast", NO_BINDERS,
                    (f"IsLeast {{n : ℕ | (n : ℚ) / (n + {s}) > {p} / {q}}} ", _Hole(1, True)), _one(value), "ℕ")
    # one case (the least n is 1) takes `interval_cases n` and `norm_num at h1` apart: Lean's linter warns on a
    # `<;>` that runs on one goal, and a record's response must be empty
    cases = ("interval_cases n <;> norm_num at h1",) if least > 1 else ("interval_cases n", "norm_num at h1")
    proof = ("refine ⟨by norm_num, fun (n : ℕ) h1 => not_lt.1 fun h2 => ?_⟩", *cases)
    return LeanBuilt(st, proof, uniqueness_proof=_U_LEAST)


# ---------------------------------------------------------------- W-READ: ops over the prose reference `eN`

def _prose(op: str, atom, head: str, name: str | None = None):
    """The prose atom (`transcribe.ProseSpan`) of the head the op needs (and the name the question gives it)."""
    from olympiad_data.tool_records.ops import transcribe as TR

    if not isinstance(atom, TR.ProseSpan) or atom.head != head:
        what = f"a prose {atom.head}" if isinstance(atom, TR.ProseSpan) else type(atom).__name__
        raise LeanOpError("op_arg_type", f"{op}: {getattr(atom, 'ref', atom)} is {what}, not a prose {head}")
    if name is not None and atom.name != name:
        raise LeanOpError("op_arg_type", f"{op}: {atom.ref} defines {atom.name!r}, not {name!r}")
    return atom


def _polynomial(op: str, atom):
    """(variable, sympy Poly) of a prose expression in its head's variable: the band's polynomials only."""
    import sympy

    var = atom.variable
    try:
        return var, sympy.Poly(atom.value, sympy.Symbol(var))
    except sympy.PolynomialError:
        raise LeanOpError("op_arg_type", f"{op}: {atom.text!r} is not a polynomial in {var}") from None


def _exact(op: str, atom) -> Fraction:
    """A prose value that is a closed rational (`x0=-2`, `h=1`)."""
    import sympy

    v = sympy.nsimplify(atom.value)
    if not v.is_Rational:
        raise LeanOpError("op_arg_type", f"{op}: {atom.ref} {atom.text!r} is not a rational number")
    return Fraction(int(v.p), int(v.q))


def _function_binders(fn: str, var: str, body: Term) -> "Binders":
    """`(p : ℝ → ℝ) (h1 : p = fun x : ℝ => e)`: the question's definition, the one hypothesis that cannot be
    vacuous (`lane_spec.needs_witness`)."""
    return NO_BINDERS.data(fn, "ℝ → ℝ").hyp(Term(f"{fn} = fun {var} : ℝ => {body.text}", REL))


_U_DEFINED_EQ = "  intro v1 h\n  exact (h _ rfl).symm.trans (t _ rfl)"


@_lean_op("difference_quotient", ("e", "e", "e"), LANE_TYPED, "ℝ",
          "the difference quotient (p(x0 + h) − p(x0))/h of the function p the question defines, at the x0 and h "
          "it states: `p` and its defining equation as binders, `subst`, `norm_num` (question words: compute the "
          "difference quotient (p(x0+h)−p(x0))/h); refs: the prose heads `p(x)=`, `x0=`, `h=` (W-READ)")
def _difference_quotient(args, value):
    op = "difference_quotient"
    p, x0, h = _prose(op, args[0], "function"), _prose(op, args[1], "value", "x0"), _prose(op, args[2], "value", "h")
    var, poly = _polynomial(op, p)
    a, d = _exact(op, x0), _exact(op, h)
    if d == 0:
        raise LeanOpError("op_arg_type", f"{op}: h = 0, the quotient is not defined")
    at = lambda t: Fraction(str(poly.as_expr().subs(var, t)))  # noqa: E731
    _disagree(op, (at(a + d) - at(a)) / d, _guess(op, value))
    fn, tx0, th = p.name, span_term(x0), span_term(h)
    lhs = binop(binop(app(fn, binop(tx0, "+", th)), "-", app(fn, tx0)), "/", th)
    st = value_eq(lhs, _one(value)[0], "ℝ", _function_binders(fn, var, span_term(p)))
    return LeanBuilt(st, ("subst h1", "norm_num"), uniqueness_proof=_U_DEFINED_EQ)


@_lean_op("max_over_candidates", ("e", "d"), LANE_TYPED, "ℝ",
          "the largest value of the function p the question defines over the candidate points it lists: "
          "`IsGreatest {v : ℝ | ∃ x : ℝ, x ∈ ({c₁, …} : Set ℝ) ∧ v = e}` (p is used once, so it is written in "
          "place, L68, and an expression in place takes the set-builder, STYLE §5.6), the member at the first "
          "candidate that attains it, every candidate's value "
          "below it by `rcases` and `norm_num` (question words: maximize p over the candidate points, "
          "candidates=[…]); refs: the prose head `p(x)=` and the candidate list (W-READ)")
def _max_over_candidates(args, value):
    op = "max_over_candidates"
    p = _prose(op, args[0], "function")
    var, poly = _polynomial(op, p)
    cands = structure_terms(args[1], "ℤ")
    values = [Fraction(str(poly.as_expr().subs(var, int(c.text)))) for c in cands]
    best = max(values)
    _disagree(op, best, _guess(op, value))
    at = cands[values.index(best)]
    image = Term(f"{{v : ℝ | ∃ {var} : ℝ, {var} ∈ ({{{', '.join(c.text for c in cands)}}} : Set ℝ) ∧ v = "
                 f"{span_term(p).text}}}", ATOM)
    st = is_greatest(image, _one(value)[0], "ℝ")
    alts = " | ".join(["rfl"] * len(cands))
    proof = (f"refine ⟨⟨{at.text}, by norm_num, by norm_num⟩, ?_⟩", "rintro y ⟨x, h2, rfl⟩",
             "simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at h2", f"rcases h2 with {alts} <;> norm_num")
    return LeanBuilt(st, proof)


def _antiderivative_chain(var: str, poly) -> tuple:
    """(F, the `HasDerivAt` term of F at `var`) for the antiderivative F of a polynomial with constant 0, written
    term by term from the highest power: `c * x ^ k` is `(hasDerivAt_pow k x).const_mul c`, `x` is
    `hasDerivAt_id' x`, a coefficient 1 is no `const_mul`, a leading −1 is `.neg`, and a later negative
    coefficient is `.sub` of its magnitude, so F reads as a Lean user writes it (`x ^ 2 - x`, `-8 / 3 * x ^ 3 - 9 /
    2 * x ^ 2 + 7 * x`) and its function is the chain's own, term for term."""
    import sympy

    X = sympy.Symbol(var)
    anti = sympy.Poly(sympy.integrate(poly.as_expr(), X), X)
    terms = [(k, Fraction(str(c))) for (k,), c in sorted(anti.terms(), reverse=True) if k >= 1 and c != 0]

    text, chain = "", ""
    for i, (k, c) in enumerate(terms):
        mag = c if i == 0 and c not in (1, -1) else abs(c)
        lit = str(mag.numerator) if mag.denominator == 1 else f"{mag.numerator} / {mag.denominator}"
        mono, d = (var, f"hasDerivAt_id' {var}") if k == 1 else (f"{var} ^ {k}", f"hasDerivAt_pow {k} {var}")
        if mag == 1:
            piece, dpiece = mono, f"({d})"
        else:
            piece = f"{lit} * {mono}"
            dpiece = f"({d}).const_mul {lit if mag > 0 and mag.denominator == 1 else f'({lit})'}"
        if i == 0:
            text, chain = (f"-{mono}", f"({d}).neg") if c == -1 else (piece, dpiece)
        else:
            text += f" {'+' if c > 0 else '-'} {piece}"
            chain = f"{_group(chain)}.{'add' if c > 0 else 'sub'} {_group(dpiece)}"
    return text, chain


def _group(t: str) -> str:
    return t if t.startswith("(") and _closes_at_end(t) else f"({t})"


def _closes_at_end(t: str) -> bool:
    """Whether the `(` that opens `t` closes at its last character (`(a).b c` does not)."""
    depth = 0
    for i, ch in enumerate(t):
        depth += ch == "("
        depth -= ch == ")"
        if depth == 0:
            return i == len(t) - 1
    return False


@_lean_op("definite_integral_ftc", ("e",), LANE_TYPED, "ℝ",
          "the definite integral of a polynomial by the fundamental theorem of calculus: the antiderivative F with "
          "its `HasDerivAt` chain (`hasDerivAt_pow`, `const_mul`, `add`, `sub`; `congr_deriv` and `ring` match the "
          "integrand), then `intervalIntegral.integral_eq_sub_of_hasDerivAt` and `norm_num` on F(b) − F(a) "
          "(question words: compute the definite integral via FTC, ∫_{a}^{b} (…) dx); ref: the prose integral "
          "(W-READ)")
def _definite_integral_ftc(args, value):
    op = "definite_integral_ftc"
    e = _prose(op, args[0], "integral")
    var, poly = _polynomial(op, e)
    lo, hi = (Fraction(str(b.value)) for b in e.bounds)
    import sympy

    X = sympy.Symbol(var)
    _disagree(op, Fraction(str(sympy.integrate(poly.as_expr(), (X, sympy.Rational(lo), sympy.Rational(hi))))),
              _guess(op, value))
    ta, tb = (span_term(b) for b in e.bounds)
    body = span_term(e)
    integral = Term(f"∫ {var} in ({ta.text} : ℝ)..{tb.arg()}, ({body.text})", BINDER)
    st = value_eq(integral, _one(value)[0], "ℝ")
    f_text, chain = _antiderivative_chain(var, poly)
    proof = (f"have h1 : ∀ {var} ∈ Set.uIcc ({ta.text} : ℝ) {tb.arg()},",
             f"    HasDerivAt (fun {var} : ℝ => {f_text}) ({body.text}) {var} := by",
             f"  intro {var} _", f"  refine {_group(chain)}.congr_deriv ?_", "  ring",
             "rw [intervalIntegral.integral_eq_sub_of_hasDerivAt h1 (Continuous.intervalIntegrable (by fun_prop) _ _)]",
             "norm_num")
    return LeanBuilt(st, proof)
