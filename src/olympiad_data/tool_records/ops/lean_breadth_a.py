"""Lean ops of the verified-goal breadth siblings of bands 72 and 73 (Spec 03, W-VB72).

Bands 72 (real analysis II) and 73 (complex methods I) have one generator per stage. The parent stages (72.1-72.10,
73.1-73.8) ask for nothing (`traces/QUESTIONS-71-84.md`); the sibling stages (`generators/
verified_goal_siblings_72_73.py`) ask for the quantity. Their data is prose with no `$...$` span: `lim_(x→a⁻)f=-1`,
`slope m=7`, `Let f(x)=1+3x. On [-3,0]`, `p(x)=…, a=−2`, `Let z=-3-1i. Find z^2.`, so the ops read prose
expressions (`eN`: a value head `m=7`, a function head `f(x)=…`, with its domain when the head ends `on [a,b]`) and
question numbers (`nN`). Each op computes the answer from the question and refuses a guess that names another value
(`value_disagrees`) or another outcome (`verdict_disagrees`), and refuses a draw that is not an instance of the
object it states (`op_arg_type`), so a false statement never reaches the kernel.

| op | stage | statement |
|---|---|---|
| `point_continuity_class` | 72.12 | 52.4 `continuity_class`'s three statements at the question's point `a`, over rational limits |
| `uniform_lipschitz_delta` | 72.17 | `IsGreatest {delta : ℝ \\| 0 < delta ∧ ∀ x y : ℝ, \\|x - y\\| < delta → \\|f x - f y\\| < ε} ?1` for every f with `\\|f x - f y\\| = \\|m\\| * \\|x - y\\|` |
| `ivt_guarantee` | 72.15 | `t ∈ Set.uIcc (f a) (f b) ∧ ∃ x ∈ Set.Icc a b, f x = t` (`IVT_ok`) or `t ∉ Set.uIcc (f a) (f b)` (`IVT_na`) |
| `riemann_sum_left`, `_right`, `_mid` (and `_qb`) | 72.19 | `∑ i ∈ Finset.range n, (fun x : ℝ => f) (a + (i + c) * ((b - a) / n)) * ((b - a) / n) = ?1` |
| `poly_extrema_icc` | 72.16, 72.20 | `IsLeast (f '' D) ?1 ∧ IsGreatest (f '' D) ?2`, D = `Set.Icc a b` |
| `piecewise_diff_class` | 72.18 | `¬ ContinuousAt F a`, `ContinuousAt F a ∧ ¬ DifferentiableAt ℝ F a`, or `HasDerivAt F ?1 a`, F = `fun x => if x < a then p else q` written in place |
| `complex_power` | 73.10 | `(a ± b * Complex.I : ℂ) ^ n = ⟨?1, ?2⟩` |
| `conjugate_root_forced` | 73.14 | `p r = 0 ∧ ∀ z : ℂ, p z = 0 → p (starRingEnd ℂ z) = 0`, or the same with `¬ ∀` |

Reused, not redefined (STYLE §5.6, one op per concept): `point_continuity_class` writes the statements and proofs of
`lean_closure_c.continuity_class` (`_CONTINUITY_PROOFS`, `_CONTINUITY_CLASH`); it exists because that op reads integer
`nN` limits and names the point `c`, while 72.12 writes rational limits and names the point `a`. `complex_power`
reads z with `lean_closure_read._cartesian` and writes the value `⟨re, im⟩` with `lean_geometry`'s `_cx_value_parts`
and `_U_CX_NB`, the form of 49.1 `cx_mul`. `uniform_lipschitz_delta` is 52.3 `linear_delta_or_any`'s `IsGreatest`
form for the uniform δ of a Lipschitz equality. `poly_extrema_icc` is STYLE §5.6's `(f '' D)` extremum, value only
(the question asks for min f and max f, not the points).

`poly_extrema_icc` proves each bound with a certificate the op computes: it writes f − min (and max − f) as a
non-negative combination of products of `x − a ≥ 0`, `b − x ≥ 0` and `(x − z)² ≥ 0` at the interior zeros z, solves
the coefficients exactly, and hands `nlinarith` the products the combination uses. A draw with no certificate in
that basis is refused (`op_arg_type`), never left to a search that may time out.
"""
from __future__ import annotations

import itertools
from fractions import Fraction

from olympiad_data.tool_records.ops import transcribe as T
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
    number_term,
    span_term,
)
from olympiad_data.tool_records.ops.lean_closure_c import (
    _CONTINUITY_CLASH,
    _CONTINUITY_PROOFS,
    _U_EQ,
    _arg,
    _disagree,
    _guess,
)
from olympiad_data.tool_records.ops.lean_closure_read import _cartesian, _fraction
from olympiad_data.tool_records.ops.lean_geometry import _U_CX_NB, _cx_value_parts
from olympiad_data.tool_records.ops.lean_proof import check_decided, prop_statement, refuse_holes, signed_ints

# ---------------------------------------------------------------- shared reading

def _prose_of(op: str, atom, head: str):
    """The read prose atom (`transcribe.ProseSpan`) of `head` (`value` or `function`) the op needs."""
    if not isinstance(atom, T.ProseSpan) or atom.head != head:
        what = f"a prose {atom.head}" if isinstance(atom, T.ProseSpan) else type(atom).__name__
        raise LeanOpError("op_arg_type", f"{op}: {getattr(atom, 'ref', atom)} is {what}, not a prose {head}")
    return atom


def _rat(op: str, atom, head: str) -> Fraction:
    """The rational a prose value or a constant function head writes (`m=7`, `f(a)=-3/2`, `f(x)=-1`)."""
    a = _prose_of(op, atom, head)
    try:
        return _fraction(a)
    except LeanOpError:
        raise LeanOpError("op_arg_type", f"{op}: {a.ref} {a.text!r} is not a rational number") from None


def _sympy():
    import sympy

    return sympy


def _poly(op: str, atom, max_degree: int):
    """(variable, sympy Poly over ℚ) of a prose function head `f(x)=…` of degree at most `max_degree`."""
    sp = _sympy()
    a = _prose_of(op, atom, "function")
    x = sp.Symbol(a.variable)
    try:
        poly = sp.Poly(sp.sympify(a.value), x, domain="QQ")
    except sp.PolynomialError:
        raise LeanOpError("op_arg_type", f"{op}: {a.text!r} is not a polynomial in {a.variable}") from None
    if poly.degree() > max_degree:
        raise LeanOpError("op_arg_type", f"{op}: {a.text!r} has degree {poly.degree()}, above {max_degree}")
    return a.variable, poly


def _at(poly, v: Fraction) -> Fraction:
    sp = _sympy()
    r = poly.eval(sp.Rational(v.numerator, v.denominator))
    return Fraction(int(r.p), int(r.q))


def _between(nums, after, before) -> list:
    """The numbers the question writes after the span `after` and before the span `before` (offsets)."""
    return [n for n in nums if n.start >= after.end and n.end <= before.start]


def _plain(x) -> str:
    """A rational outside argument position (the right side of `=`): `-1`, `3 / 5`."""
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator} / {x.denominator}"


def _lambda(atom) -> str:
    """`fun x : ℝ => <expression as the question writes it>` of a prose function head; `fun _ : ℝ => c` for a
    constant (an unused `x` prints a warning, and a record body prints nothing)."""
    var = atom.variable if _has_var(atom._node(), atom.variable) else "_"
    return f"fun {var} : ℝ => {span_term(atom).text}"


# ---------------------------------------------------------------- 72.12: continuous, removable or jump

_CONTINUOUS, _REMOVABLE, _JUMP = "continuous", "removable", "jump"


@_lean_op("point_continuity_class", ("e", "e", "e"), LANE_TYPED, "",
          "52.4 `continuity_class` at the question's point a over rational one-sided limits l⁻, l⁺ and value f(a): "
          "continuous when l⁻ = l⁺ = f(a), a removable discontinuity when l⁻ = l⁺ ≠ f(a), a jump when l⁻ ≠ l⁺; "
          "each other class refuted at the step function with these limits at 0 (question words: classify a as "
          "continuous, a removable discontinuity, or a jump discontinuity; lim_(x→a⁻)f, lim_(x→a⁺)f, f(a)); refs: "
          "the prose values of l⁻ and l⁺, the function head f(a)=", kind="verdict")
def _point_continuity_class(args, outcome, value):
    op = "point_continuity_class"
    refuse_holes(op, value)
    left, right = (_rat(op, a, "value") for a in args[:2])
    at = _rat(op, args[2], "function")
    if args[2].name != "f" or args[2].variable != "a":
        raise LeanOpError("op_arg_type", f"{op}: {args[2].ref} is not the value f(a)")
    decided = _JUMP if left != right else _CONTINUOUS if at == left else _REMOVABLE
    check_decided(op, outcome, decided, (_CONTINUOUS, _REMOVABLE, _JUMP), f"l⁻ = {left}, l⁺ = {right}, f(a) = {at}")
    binders = (NO_BINDERS.data("f", "ℝ → ℝ").data("a", "ℝ")
               .hyp(Term(f"Filter.Tendsto f (nhdsWithin a (Set.Iio a)) (nhds {_arg(left)})", REL))
               .hyp(Term(f"Filter.Tendsto f (nhdsWithin a (Set.Ioi a)) (nhds {_arg(right)})", REL)))
    lim = "Filter.Tendsto f (nhdsWithin a {{a}}ᶜ) (nhds {L})"
    head = f"f a = {_plain(at)} → "
    concl = {_CONTINUOUS: "ContinuousAt f a",
             _REMOVABLE: lim.format(L=_arg(left)) + " ∧ ¬ ContinuousAt f a",
             _JUMP: "¬ ∃ L : ℝ, " + lim.format(L="L")}
    stmts = {k: prop_statement(head + v, binders) for k, v in concl.items()}
    w = f"(fun x : ℝ => (if x < 0 then {_arg(left)} else if 0 < x then {_arg(right)} else {_arg(at)} : ℝ))"
    witness = (f"have h3 : Filter.Tendsto {w} (nhdsWithin 0 (Set.Iio 0)) (nhds {_arg(left)}) :=",
               "  tendsto_const_nhds.congr' (eventually_nhdsWithin_of_forall fun (x : ℝ) h4 => by simp [Set.mem_Iio.1 h4])",
               f"have h4 : Filter.Tendsto {w} (nhdsWithin 0 (Set.Ioi 0)) (nhds {_arg(right)}) :=",
               "  tendsto_const_nhds.congr' (eventually_nhdsWithin_of_forall fun (x : ℝ) h5 => by",
               "    simp [Set.mem_Ioi.1 h5, not_lt.2 (Set.mem_Ioi.1 h5).le])",
               f"have h5 : {w} 0 = {_plain(at)} := by norm_num",
               "have A := t _ 0 h3 h4 h5", "have B := h _ 0 h3 h4 h5")
    others = tuple((k, stmts[k]) for k in (_CONTINUOUS, _REMOVABLE, _JUMP) if k != outcome)
    refutes = tuple((k, ("intro h", *witness, _CONTINUITY_CLASH[(outcome, k)])) for k, _ in others)
    return LeanBuilt(stmts[outcome], _CONTINUITY_PROOFS[outcome], others=others, refutes=refutes)


# ---------------------------------------------------------------- 72.17: the uniform δ of a Lipschitz equality

@_lean_op("uniform_lipschitz_delta", ("e", "n", "n"), LANE_TYPED, "ℝ",
          "for every f with |f x − f y| = |m|·|x − y|, the δ usable at every point that force |f x − f y| < ε are "
          "the δ with δ ≤ ε/|m| (`IsGreatest`; a larger δ fails at x = ε/|m|, y = 0), the uniform form of 52.3's "
          "`linear_delta_or_any` (question words: find the largest delta>0, usable at every point, such that "
          "|x-y|<delta guarantees |f(x)-f(y)|<eps; slope m=, eps=p/q); refs: the prose value of m, the numerator "
          "and the denominator of ε")
def _uniform_lipschitz_delta(args, value):
    op = "uniform_lipschitz_delta"
    m = _rat(op, args[0], "value")
    p, q = signed_ints(op, args[1:])
    if args[0].name != "m":
        raise LeanOpError("op_arg_type", f"{op}: {args[0].ref} defines {args[0].name!r}, not the slope m")
    if m == 0 or p < 1 or q < 1 or args[1].start < args[0].end:
        raise LeanOpError("op_arg_type", f"{op}: m = {m} must be non-zero and ε = {p}/{q} a positive fraction after it")
    eps = Fraction(p, q)
    delta = eps / abs(m)
    _disagree(op, [delta], _guess(op, value, 1))
    mt, et = _arg(m), f"{p} / {q}"
    bare = mt[1:-1] if mt.startswith("(") else mt  # inside `|…|` the slope needs no parentheses
    mabs = f"show |({bare} : ℝ)| = {_arg(abs(m))} by norm_num"
    binders = NO_BINDERS.data("f", "ℝ → ℝ").hyp(Term(f"∀ x y : ℝ, |f x - f y| = |{bare}| * |x - y|", REL))
    st = _statement("value", "IsGreatest", binders,
                    (f"IsGreatest {{delta : ℝ | 0 < delta ∧ ∀ x y : ℝ, |x - y| < delta → |f x - f y| < {et}}} ", _Hole(1, True)),
                    _one(value), "ℝ")
    d = _arg(delta)
    proof = ("refine ⟨⟨by norm_num, fun (x y : ℝ) h2 => ?_⟩, fun (delta : ℝ) h2 => ?_⟩",
             f"· rw [h1, {mabs}]", "  linarith",
             "· refine not_lt.1 fun h3 => ?_",
             f"  have h4 := h2.2 {d} 0 (by rw [sub_zero, abs_of_pos (by norm_num)]; exact h3)",
             f"  rw [h1, {mabs}] at h4", "  norm_num at h4")
    u = (f"  intro v1 h\n"
         f"  have h2 : ∀ x y : ℝ, |(fun z : ℝ => {mt} * z) x - (fun z : ℝ => {mt} * z) y| = |{bare}| * |x - y| := "
         "fun x y => by rw [← mul_sub, abs_mul]\n"
         "  exact (h _ h2).unique (t _ h2)")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 72.15: does the IVT guarantee a solution

_IVT_OK, _IVT_NA = "IVT_ok", "IVT_na"


@_lean_op("ivt_guarantee", ("e", "e", "n+"), LANE_TYPED, "",
          "the Intermediate Value Theorem guarantees a solution of f(x) = t on [a, b] for a continuous f exactly when "
          "t lies between f(a) and f(b): `IVT_ok` states `t ∈ Set.uIcc (f a) (f b)` and the solution it gives "
          "(`intermediate_value_uIcc`), `IVT_na` states `t ∉ Set.uIcc (f a) (f b)` (question words: decide whether the "
          "Intermediate Value Theorem guarantees a solution of f(x)=t on [a,b]; answer IVT_ok or IVT_na); refs: the "
          "function head f(x)=…, the head f(x)=t, the question's numbers (a and b are the two between them)",
          kind="verdict")
def _ivt_guarantee(args, outcome, value):
    op = "ivt_guarantee"
    refuse_holes(op, value)
    f, tgt = args[0], args[1]
    x, poly = _poly(op, f, 3)
    tv = _rat(op, tgt, "function")
    if tgt.name != f.name or tgt.variable != x:
        raise LeanOpError("op_arg_type", f"{op}: {tgt.ref} is not the equation {f.name}({x})=t")
    ends = _between(args[2:], f, tgt)
    if len(ends) != 2:
        raise LeanOpError("op_arg_type", f"{op}: the question writes {len(ends)} numbers for [a, b], not 2")
    a, b = signed_ints(op, ends)
    if not a < b:
        raise LeanOpError("op_arg_type", f"{op}: [{a}, {b}] needs a < b")
    fa, fb = _at(poly, Fraction(a)), _at(poly, Fraction(b))
    inside = min(fa, fb) <= tv <= max(fa, fb)
    check_decided(op, outcome, _IVT_OK if inside else _IVT_NA, (_IVT_OK, _IVT_NA), f"f(a) = {fa}, f(b) = {fb}, t = {tv}")
    name = f.name
    binders = NO_BINDERS.data(name, "ℝ → ℝ").hyp(Term(f"{name} = {_lambda(f)}", REL))
    t_ = f"({_plain(tv)} : ℝ)"
    pair = f"Set.uIcc ({name} {_arg(a)}) ({name} {_arg(b)})"
    stmts = {_IVT_OK: prop_statement(f"{t_} ∈ {pair} ∧ ∃ {x} ∈ Set.Icc {_arg(a)} {_arg(b)}, {name} {x} = {_plain(tv)}",
                                     binders),
             _IVT_NA: prop_statement(f"{t_} ∉ {pair}", binders)}
    if outcome == _IVT_OK:
        proof = (f"have h2 : {t_} ∈ {pair} := by", "  norm_num [h1, Set.mem_uIcc]",
                 f"obtain ⟨{x}, h3, h4⟩ := intermediate_value_uIcc (by rw [h1]; fun_prop) h2",
                 f"exact ⟨h2, {x}, by rwa [Set.uIcc_of_le (by norm_num)] at h3, h4⟩")
        refute = ("intro h", "exact h _ rfl (t _ rfl).1")
    else:
        proof = ("norm_num [h1, Set.mem_uIcc]",)
        refute = ("intro h", "exact t _ rfl (h _ rfl).1")
    other = _IVT_NA if outcome == _IVT_OK else _IVT_OK
    return LeanBuilt(stmts[outcome], proof, others=((other, stmts[other]),), refutes=((other, refute),))


# ---------------------------------------------------------------- 72.19: a Riemann sum by its rule

_RULES = {"left": "{i}", "right": "({i} + 1)", "mid": "({i} + 1 / 2)"}


def _register_riemann(rule: str, frac_b: bool) -> None:
    name = f"riemann_sum_{rule}" + ("_qb" if frac_b else "")
    ends = "a, the numerator and the denominator of b" if frac_b else "a, b"

    @_lean_op(name, ("n", "e") + (("n",) * (3 if frac_b else 2)), LANE_TYPED, "ℝ",
              f"the {rule} Riemann sum of f with n cells on [a, b]: Δx = (b − a)/n and the sample point of cell i is "
              f"a + {_RULES[rule].format(i='i')}·Δx, so S = ∑ i ∈ Finset.range n, f(a + {_RULES[rule].format(i='i')}·Δx)·Δx; "
              "f is used once, so it is written in place as a `fun` (STYLE §5.2), the sum is ascribed `ℝ` (a constant f "
              "fixes no type, and ℕ division would compute another sum), and `norm_num [Finset.sum_range_succ]` "
              f"evaluates the sum (question words: using the {rule} rule with n cells on [a,b], compute the Riemann "
              f"sum S for f(x)=…); refs: n, the function head, {ends}")
    def build(args, value):
        cells, f, rest = args[0], args[1], args[2:]
        (n,) = signed_ints(name, [cells])
        x, poly = _poly(name, f, 3)
        nums = signed_ints(name, rest)
        if frac_b:
            if nums[2] < 2:
                raise LeanOpError("op_arg_type", f"{name}: {rest[2].ref} is a denominator above 1")
            a, b = Fraction(nums[0]), Fraction(nums[1], nums[2])
            bt = f"{nums[1]} / {nums[2]}"
        else:
            a, b = Fraction(nums[0]), Fraction(nums[1])
            bt = str(nums[1])
        if n < 1 or not a < b or any(r.start < cells.end or r.end > f.start for r in rest):
            raise LeanOpError("op_arg_type", f"{name}: n = {n} cells on [{a}, {b}] (written before f) is not a partition")
        dx = (b - a) / n
        shift = {"left": Fraction(0), "right": Fraction(1), "mid": Fraction(1, 2)}[rule]
        total = sum((_at(poly, a + (i + shift) * dx) for i in range(n)), Fraction(0)) * dx
        _disagree(name, [total], _guess(name, value, 1))
        width = f"(({bt} - {_arg(a)}) / {n})"
        point = f"{_arg(a)} + {_RULES[rule].format(i='i')} * {width}"
        lhs = f"(∑ i ∈ Finset.range {n}, ({_lambda(f)}) ({point}) * {width} : ℝ) = "
        st = _statement("value", "eq", NO_BINDERS, (lhs, _h(1)), _one(value), "ℝ")
        return LeanBuilt(st, ("norm_num [Finset.sum_range_succ]",), uniqueness_proof=_U_EQ)


for _rule in _RULES:
    for _frac_b in (False, True):
        _register_riemann(_rule, _frac_b)


# ---------------------------------------------------------------- 72.16, 72.20: min f and max f on [a, b]

def _unique_solution(cols: list, want: list) -> list | None:
    """The one exact solution λ of Σ λ_j·cols[j] = want (Fractions), or None (inconsistent or not unique)."""
    rows = [[c[d] for c in cols] + [want[d]] for d in range(len(want))]
    n, piv, r = len(cols), [], 0
    for col in range(n):
        k = next((i for i in range(r, len(rows)) if rows[i][col] != 0), None)
        if k is None:
            return None
        rows[r], rows[k] = rows[k], rows[r]
        lead = rows[r][col]
        rows[r] = [x / lead for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][col] != 0:
                f = rows[i][col]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[r])]
        piv.append(r)
        r += 1
    if any(row[-1] != 0 for row in rows[r:]):
        return None
    return [rows[p][-1] for p in piv]


def _coeffs(sp, x, expr, width: int) -> list:
    c = [Fraction(int(v.p), int(v.q)) for v in sp.Poly(expr, x).all_coeffs()[::-1]]
    return (c + [Fraction(0)] * width)[:width]


def _certificate(sp, x, g, a: Fraction, b: Fraction, var: str) -> list | None:
    """The `nlinarith` hint terms of a certificate that g ≥ 0 on [a, b] (h3 : a ≤ x, h4 : x ≤ b): g as a non-negative
    combination of a constant and products of (x − a), (b − x) and (x − z)², z a zero of g inside (a, b) or the vertex
    of a quadratic cofactor (g itself, g/(x − a), g/(b − x), completed to a square plus a constant). The
    smallest subset of the basis with a unique non-negative exact solution, in basis order; None when there is none."""
    lo, hi = sp.Rational(a.numerator, a.denominator), sp.Rational(b.numerator, b.denominator)
    L, H = x - lo, hi - x
    lt, ht = "sub_nonneg.2 h3", "sub_nonneg.2 h4"
    basis = [(L, lt), (H, ht), (L * H, f"mul_nonneg ({lt}) ({ht})"), (L * L, f"mul_nonneg ({lt}) ({lt})"),
             (H * H, f"mul_nonneg ({ht}) ({ht})")]
    deg = sp.Poly(g, x).degree()
    if deg >= 3:
        basis += [(L * L * H, f"mul_nonneg (mul_nonneg ({lt}) ({lt})) ({ht})"),
                  (L * H * H, f"mul_nonneg (mul_nonneg ({lt}) ({ht})) ({ht})"),
                  (L ** 3, f"pow_nonneg ({lt}) 3"), (H ** 3, f"pow_nonneg ({ht}) 3")]
    points = {r for r in sp.roots(sp.Poly(g, x)) if r.is_Rational and lo < r < hi}
    for cofactor in (g, sp.div(g, L, x), sp.div(g, H, x)):
        q, rem = (cofactor, 0) if cofactor is g else cofactor
        qp = sp.Poly(q, x)
        if rem == 0 and qp.degree() == 2:
            c2, c1 = qp.all_coeffs()[0], qp.all_coeffs()[1]
            points.add(-c1 / (2 * c2))
    for z in sorted(points):
        zf = Fraction(int(z.p), int(z.q))
        sq = f"sq_nonneg ({var} {'+' if zf < 0 else '-'} {_plain(abs(zf))})"
        basis += [((x - z) ** 2, sq), ((x - z) ** 2 * L, f"mul_nonneg ({sq}) ({lt})"),
                  ((x - z) ** 2 * H, f"mul_nonneg ({sq}) ({ht})")]
    width = max(deg, 0) + 1
    if any(sp.Poly(p, x).degree() >= width for p, _ in basis):
        basis = [(p, h) for p, h in basis if sp.Poly(p, x).degree() < width]
    cols = [_coeffs(sp, x, p, width) for p, _ in basis]
    one = [Fraction(1)] + [Fraction(0)] * (width - 1)
    want = _coeffs(sp, x, g, width)
    for size in range(0, width + 1):
        for pick in itertools.combinations(range(len(basis)), size):
            for const in (False, True):
                sol = _unique_solution([cols[k] for k in pick] + ([one] if const else []), want)
                if sol is not None and all(v >= 0 for v in sol):
                    return [basis[k][1] for k, v in zip(pick, sol) if v != 0]
    return None


@_lean_op("poly_extrema_icc", ("e",), LANE_TYPED, "ℝ ; ℝ",
          "the least and the greatest value of a polynomial f (degree ≤ 3) on the closed interval D = [a, b]: STYLE "
          "§5.6's `IsLeast (f '' D) min ∧ IsGreatest (f '' D) max` with f and D bound (each is used twice); each "
          "bound by `nlinarith` over the products of a certificate the op solves exactly (f − min and max − f as "
          "non-negative combinations of (x − a), (b − x) and squares at interior zeros), each value attained at a "
          "point of D (question words: Let f(x)=… on [a,b]. Find min f and max f); ref: the function head with its "
          "domain (W-READ2)")
def _poly_extrema_icc(args, value):
    op = "poly_extrema_icc"
    sp = _sympy()
    f = _prose_of(op, args[0], "function")
    if len(f.domain) != 2:
        raise LeanOpError("op_arg_type", f"{op}: {f.ref} states no domain `on [a,b]`")
    var, poly = _poly(op, f, 3)
    a, b = (_fraction(d) for d in f.domain)
    if not a < b:
        raise LeanOpError("op_arg_type", f"{op}: the domain [{a}, {b}] needs a < b")
    x = sp.Symbol(var)
    crit = [r for r in sp.roots(poly.diff(x)) if r.is_real]
    if any(not r.is_Rational for r in crit if sp.Rational(a.numerator, a.denominator) < r < sp.Rational(b.numerator, b.denominator)):
        raise LeanOpError("op_arg_type", f"{op}: f has an irrational critical point inside [{a}, {b}]")
    cands = [a, b] + [Fraction(int(r.p), int(r.q)) for r in crit if r.is_Rational and a < Fraction(int(r.p), int(r.q)) < b]
    vals = {c: _at(poly, c) for c in cands}
    lo_v, hi_v = min(vals.values()), max(vals.values())
    _disagree(op, [lo_v, hi_v], _guess(op, value, 2))
    arg_lo = min(c for c in cands if vals[c] == lo_v)
    arg_hi = min(c for c in cands if vals[c] == hi_v)
    g_lo = poly.as_expr() - sp.Rational(lo_v.numerator, lo_v.denominator)
    g_hi = sp.Rational(hi_v.numerator, hi_v.denominator) - poly.as_expr()
    hints = []
    for g in (g_lo, g_hi):
        h = _certificate(sp, x, sp.expand(g), a, b, var)
        if h is None:
            raise LeanOpError("op_arg_type", f"{op}: no certificate that {sp.expand(g)} ≥ 0 on [{a}, {b}]")
        hints.append(h)
    name = f.name
    ends = [span_term(d) for d in f.domain]
    binders = (NO_BINDERS.data(name, "ℝ → ℝ").hyp(Term(f"{name} = {_lambda(f)}", REL))
               .data("D", "Set ℝ").hyp(Term(f"D = Set.Icc {ends[0].arg()} {ends[1].arg()}", REL)))
    st = _statement("value", "eqs", binders,
                    (f"IsLeast ({name} '' D) ", _Hole(1, True), f" ∧ IsGreatest ({name} '' D) ", _Hole(2, True)),
                    list(value), "ℝ ; ℝ")

    def close(h):
        return f"  nlinarith [{', '.join(h)}]" if h else "  nlinarith"

    proof = ("subst h1 h2",
             f"refine ⟨⟨⟨{_plain(arg_lo)}, by norm_num, by norm_num⟩, ?_⟩, ⟨{_plain(arg_hi)}, by norm_num, by norm_num⟩, ?_⟩",
             f"· rintro _ ⟨{var}, ⟨h3, h4⟩, rfl⟩", close(hints[0]),
             f"· rintro _ ⟨{var}, ⟨h3, h4⟩, rfl⟩", close(hints[1]))
    u = ("  intro v1 v2 h\n"
         "  exact ⟨(h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1, (h _ rfl _ rfl).2.unique (t _ rfl _ rfl).2⟩")
    return LeanBuilt(st, proof, uniqueness_proof=u)


# ---------------------------------------------------------------- 72.18: discontinuous, a corner, or differentiable

_DISC, _CORNER, _DIFF = "discontinuous", "continuous_not_differentiable", "differentiable, f′(a)=$0"


def _has_var(node, var: str) -> bool:
    return (node.kind == "sym" and node.text == var) or any(_has_var(a, var) for a in node.args)


def _const(node) -> str:
    return span_term(T.Term(node)).arg()


def _deriv_chain(op: str, node, var: str, at: str) -> str:
    """A `HasDerivAt` term for the polynomial `node` in `var` at `at`, built term by term in the node's own shape
    (`hasDerivAt_id'`, `hasDerivAt_pow`, `const_mul`, `const_add`, `add`, ...), so its function is the question's.
    A constant polynomial is `hasDerivAt_const` with both arguments ascribed `ℝ` (nothing else fixes their type)."""
    k = node.kind
    if not _has_var(node, var):
        return f"hasDerivAt_const ({at.strip('()')} : ℝ) ({_const(node).strip('()')} : ℝ)"
    if k == "sym":
        return f"hasDerivAt_id' {at}"
    if k == "pow" and node.args[0].kind == "sym" and node.args[1].kind == "int":
        return f"hasDerivAt_pow {node.args[1].text} {at}"
    if k == "neg":
        return f"({_deriv_chain(op, node.args[0], var, at)}).neg"
    if k == "mul":
        left, right = node.args
        if not _has_var(left, var):
            return f"({_deriv_chain(op, right, var, at)}).const_mul {_const(left)}"
        if not _has_var(right, var):
            return f"({_deriv_chain(op, left, var, at)}).mul_const {_const(right)}"
    if k in ("add", "sub"):
        left, right = node.args
        word = "add" if k == "add" else "sub"
        if not _has_var(left, var):
            return f"({_deriv_chain(op, right, var, at)}).const_{word} {_const(left)}"
        if not _has_var(right, var):
            return f"({_deriv_chain(op, left, var, at)}).{word}_const {_const(right)}"
        return f"({_deriv_chain(op, left, var, at)}).{word} ({_deriv_chain(op, right, var, at)})"
    raise LeanOpError("op_arg_type", f"{op}: no derivative rule for a `{k}` node of the polynomial")


@_lean_op("piecewise_diff_class", ("e", "e", "e"), LANE_TYPED, "ℝ",
          "f = p on x < a and f = q on x ≥ a (polynomials p, q): f is discontinuous at a when p(a) ≠ q(a) (the limit "
          "from the left is p(a), `tendsto_nhds_unique`); continuous but not differentiable when p(a) = q(a) and "
          "p′(a) ≠ q′(a) (the one-sided derivatives on `Set.Iic a` and `Set.Ici a` are unique, "
          "`uniqueDiffWithinAt_Iic`); differentiable with f′(a) = p′(a) when the slopes agree too "
          "(`HasDerivWithinAt.union` over `Set.Iic_union_Ici`) (question words: decide whether f is differentiable "
          "at a: compare p(a) with q(a), then p′(a) with q′(a); answer discontinuous, continuous_not_differentiable, "
          "or differentiable with f′(a)); refs: the function heads p(x)=, q(x)= and the prose value a=",
          kind="verdict")
def _piecewise_diff_class(args, outcome, value):
    op = "piecewise_diff_class"
    p, q = (_prose_of(op, a, "function") for a in args[:2])
    av = _rat(op, args[2], "value")
    if args[2].name != "a" or p.variable != q.variable:
        raise LeanOpError("op_arg_type", f"{op}: p, q and the point a= are not one instance")
    var, pp = _poly(op, p, 3)
    _, qp = _poly(op, q, 3)
    sp = _sympy()
    xs = sp.Symbol(var)
    pa, qa = _at(pp, av), _at(qp, av)
    dpa, dqa = _at(pp.diff(xs), av), _at(qp.diff(xs), av)
    decided = _DISC if pa != qa else _CORNER if dpa != dqa else _DIFF
    check_decided(op, outcome, decided, (_DISC, _CORNER, _DIFF), f"p(a) = {pa}, q(a) = {qa}, p′(a) = {dpa}, q′(a) = {dqa}")
    if outcome == _DIFF:
        _disagree(op, [dpa], _guess(op, value, 1))
    else:
        refuse_holes(op, value)
    at = _arg(av)
    pl, ql = span_term(p).text, span_term(q).text
    # a constant piece fixes no codomain where it stands alone (`HasDerivAt`, `Continuous`): ascribe it `ℝ` there
    pt, qt = (t if _has_var(n._node(), var) else f"({t} : ℝ)" for t, n in ((pl, p), (ql, q)))
    # two constant pieces fix no codomain for an in-place F either (`ContinuousAt` elaborates in ℕ): ascribe one
    first = pl if _has_var(p._node(), var) or _has_var(q._node(), var) else f"({pl} : ℝ)"
    fun = f"fun {var} : ℝ => if {var} < {_plain(av)} then {first} else {ql}"
    # F is written in place in all three outcomes (no binder: L68 for the once-used outcomes, and one binder shape
    # for the three, so the outcomes part at their first mathematical token, not at the signature's shape); every
    # proof names it with `set … with h1` and reads `f` and `h1` alike
    named = f"set f : ℝ → ℝ := {fun} with h1"

    def diff(vals):
        return _statement("value", "eq", NO_BINDERS, (f"HasDerivAt ({fun}) ", _Hole(1, True), f" {at}"), vals, "ℝ")

    stmts = {_DISC: prop_statement(f"¬ ContinuousAt ({fun}) {at}"),
             _CORNER: prop_statement(f"ContinuousAt ({fun}) {at} ∧ ¬ DifferentiableAt ℝ ({fun}) {at}")}
    sides = (f"have h2 : HasDerivAt (fun {var} : ℝ => {pt}) {_arg(dpa)} {at} :=",
             f"  {_deriv_chain(op, p._node(), var, at)} |>.congr_deriv (by norm_num)",
             f"have h3 : HasDerivAt (fun {var} : ℝ => {qt}) {_arg(dqa)} {at} :=",
             f"  {_deriv_chain(op, q._node(), var, at)} |>.congr_deriv (by norm_num)",
             f"have h4 : Set.EqOn f (fun {var} : ℝ => {pl}) (Set.Iic {at}) := by",
             f"  intro {var} h5", f"  rcases (Set.mem_Iic.1 h5).lt_or_eq with h6 | h6",
             "  · simp [h1, h6]", "  · subst h6", "    norm_num [h1]",
             f"have h5 : Set.EqOn f (fun {var} : ℝ => {ql}) (Set.Ici {at}) := by",
             f"  intro {var} h6", f"  simp [h1, not_lt.2 (Set.mem_Ici.1 h6)]")
    if outcome == _DISC:
        proof = (named, "intro h2",
                 f"have h3 : Filter.Tendsto f (nhdsWithin {at} (Set.Iio {at})) (nhds ((fun {var} : ℝ => {pl}) {at})) := by",
                 f"  refine (((by fun_prop : Continuous fun {var} : ℝ => {pt}).tendsto {at}).mono_left nhdsWithin_le_nhds).congr' ?_",
                 f"  exact eventually_nhdsWithin_of_forall fun ({var} : ℝ) h4 => by simp [h1, Set.mem_Iio.1 h4]",
                 "have h4 := tendsto_nhds_unique h3 (h2.tendsto.mono_left nhdsWithin_le_nhds)",
                 "norm_num [h1] at h4")
        others = ((_CORNER, stmts[_CORNER]), (_DIFF, diff([Lit("0")])))
        refutes = ((_CORNER, ("intro h", "exact t h.1")),
                   (_DIFF, ("rintro ⟨v1, h⟩", "exact t h.continuousAt")))
        return LeanBuilt(stmts[_DISC], proof, others=others, refutes=refutes)
    if outcome == _CORNER:
        proof = (named, *sides, "refine ⟨?_, fun h6 => ?_⟩",
                 "· rw [← continuousWithinAt_univ, ← Set.Iic_union_Ici]",
                 "  exact (h2.continuousAt.continuousWithinAt.congr h4 (h4 Set.self_mem_Iic)).union",
                 "    (h3.continuousAt.continuousWithinAt.congr h5 (h5 Set.self_mem_Ici))",
                 f"· have h7 := (uniqueDiffWithinAt_Iic ({at} : ℝ)).eq_deriv _ h6.hasDerivAt.hasDerivWithinAt",
                 "    (h2.hasDerivWithinAt.congr h4 (h4 Set.self_mem_Iic))",
                 f"  have h8 := (uniqueDiffWithinAt_Ici ({at} : ℝ)).eq_deriv _ h6.hasDerivAt.hasDerivWithinAt",
                 "    (h3.hasDerivWithinAt.congr h5 (h5 Set.self_mem_Ici))",
                 "  linarith")
        others = ((_DISC, stmts[_DISC]), (_DIFF, diff([Lit("0")])))
        refutes = ((_DISC, ("intro h", "exact h t.1")),
                   (_DIFF, ("rintro ⟨v1, h⟩", "exact t.2 h.differentiableAt")))
        return LeanBuilt(stmts[_CORNER], proof, others=others, refutes=refutes)
    proof = (named, *sides, "rw [← hasDerivWithinAt_univ, ← Set.Iic_union_Ici]",
             "exact (h2.hasDerivWithinAt.congr h4 (h4 Set.self_mem_Iic)).union (h3.hasDerivWithinAt.congr h5 "
             "(h5 Set.self_mem_Ici))")
    others = ((_DISC, stmts[_DISC]), (_CORNER, stmts[_CORNER]))
    refutes = ((_DISC, ("intro h", "exact h t.continuousAt")),
               (_CORNER, ("intro h", "exact h.2 t.differentiableAt")))
    return LeanBuilt(diff(value), proof, uniqueness_proof="  intro v1 h\n  exact h.unique t",
                     others=others, refutes=refutes)


# ---------------------------------------------------------------- 73.10: z^n

@_lean_op("complex_power", ("e", "n"), LANE_TYPED, "ℝ ; ℝ",
          "the power zⁿ of a complex number z = a ± b i written in place as `(a ± b * Complex.I : ℂ) ^ n`, the pair "
          "of its real and imaginary parts by `norm_num [Complex.ext_iff, pow_succ]` (the value form of 49.1 "
          "`cx_mul`) (question words: Let z=a+bi. Find z^n); refs: the prose value z=, the exponent n")
def _complex_power(args, value):
    op = "complex_power"
    re_, im_, z = _cartesian(op, args[0], "z")
    (n,) = signed_ints(op, args[1:])
    if n < 2 or args[1].start < args[0].end:
        raise LeanOpError("op_arg_type", f"{op}: the exponent {n} (written after z) is not a power of 2 or more")
    want = (Fraction(1), Fraction(0))
    for _ in range(n):
        want = (want[0] * re_ - want[1] * im_, want[0] * im_ + want[1] * re_)
    _disagree(op, list(want), _guess(op, value, 2))
    st = _statement("value", "eq", NO_BINDERS, (f"({z} : ℂ) ^ {n} = ", *_cx_value_parts(None)), list(value), "ℝ ; ℝ")
    return LeanBuilt(st, ("norm_num [Complex.ext_iff, pow_succ]",), uniqueness_proof=_U_CX_NB)


# ---------------------------------------------------------------- 73.14: is the conjugate of a root forced

_FORCED, _NOT_FORCED = "conj_forced", "conj_not_forced"


def _complex_i(node):
    """The node with the declared imaginary unit (`const I`) written as the Lean name `Complex.I`."""
    if node.kind == "const" and node.text == "I":
        return T.Node("sym", (), "Complex.I")
    return T.Node(node.kind, tuple(_complex_i(a) for a in node.args), node.text, node.paren)


@_lean_op("conjugate_root_forced", ("e", "e"), LANE_TYPED, "",
          "the conjugate of every root of p is a root exactly when the conjugation fixes p, here when every "
          "coefficient is real: `conj_forced` states that r is a root and `∀ z : ℂ, p z = 0 → p (starRingEnd ℂ z) = "
          "0` (conjugate the equation, `Complex.ext_iff`), `conj_not_forced` that r is a root and the property fails "
          "(at r itself, whose conjugate is not a root) (question words: determine whether p's coefficients are all "
          "real, and state whether the conjugate of r is forced to also be a root; answer conj_forced or "
          "conj_not_forced); refs: the function head p(x)=, the prose value r= (`declare: imaginary=yes`)",
          kind="verdict")
def _conjugate_root_forced(args, outcome, value):
    op = "conjugate_root_forced"
    refuse_holes(op, value)
    p = _prose_of(op, args[0], "function")
    re_, im_, r = _cartesian(op, args[1], "r")
    sp = _sympy()
    x = sp.Symbol(p.variable)
    try:
        poly = sp.Poly(sp.expand(sp.sympify(p.value)), x)
    except sp.PolynomialError:
        raise LeanOpError("op_arg_type", f"{op}: {p.text!r} is not a polynomial in {p.variable}") from None
    root = sp.Rational(re_.numerator, re_.denominator) + sp.I * sp.Rational(im_.numerator, im_.denominator)
    if sp.expand(poly.as_expr().subs(x, root)) != 0 or im_ == 0:
        raise LeanOpError("op_arg_type", f"{op}: r = {root} is not a non-real root of p")
    real = all(sp.im(c) == 0 for c in poly.all_coeffs())
    conj_root = sp.expand(poly.as_expr().subs(x, sp.conjugate(root))) == 0
    decided = _FORCED if real else (_NOT_FORCED if not conj_root else None)
    check_decided(op, outcome, decided, (_FORCED, _NOT_FORCED), f"coefficients real: {real}")
    pl = span_term(T.Term(_complex_i(p._node()))).text
    binders = NO_BINDERS.data("p", "ℂ → ℂ").hyp(Term(f"p = fun {p.variable} : ℂ => {pl}", REL))
    prop = "∀ z : ℂ, p z = 0 → p (starRingEnd ℂ z) = 0"
    stmts = {_FORCED: prop_statement(f"p ({r}) = 0 ∧ {prop}", binders),
             _NOT_FORCED: prop_statement(f"p ({r}) = 0 ∧ ¬ {prop}", binders)}
    if outcome == _FORCED:
        proof = ("subst h1", "refine ⟨by norm_num [Complex.ext_iff, pow_two], fun (z : ℂ) h2 => ?_⟩",
                 "rw [Complex.ext_iff] at h2 ⊢", "simp [pow_two] at h2 ⊢", "constructor <;> nlinarith [h2.1, h2.2]")
        refute = ("intro h", "exact (h _ rfl).2 (t _ rfl).2")
    else:
        proof = ("subst h1", "refine ⟨by norm_num [Complex.ext_iff, pow_two], fun h2 => ?_⟩",
                 f"have h3 := h2 ({r}) (by norm_num [Complex.ext_iff, pow_two])", "norm_num [Complex.ext_iff, pow_two] at h3")
        refute = ("intro h", "exact (t _ rfl).2 (h _ rfl).2")
    other = _NOT_FORCED if outcome == _FORCED else _FORCED
    return LeanBuilt(stmts[outcome], proof, others=((other, stmts[other]),), refutes=((other, refute),))

