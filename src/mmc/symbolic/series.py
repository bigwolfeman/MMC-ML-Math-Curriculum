"""Taylor/Maclaurin expansion and convergence tests with step ledgers.

DETERMINISM RULES:

* Taylor: coefficients come from repeated exact differentiation — one eval
  line per order; the remainder line is the Lagrange form and is emitted
  only for integrands whose derivative family the engine can bound
  (sin/cos with linear inner: M = |b|^(n+1); e^(bx): M = |b|^(n+1)·e^ξ);
* ratio/root tests: the term ratio is simplified STRUCTURALLY —
  ``fact(n+1) → (n+1)·fact(n)`` then power/base merging — and the limit is
  taken by the limits module.  No numeric probing;
* alternating series: the decrease check is a sufficient structural
  criterion (b(n) − b(n+1) has a nonnegative-coefficient numerator over a
  positive denominator for n ≥ 1), not a sampled one.

Factorials are represented as ``fun("fact", n)`` and render as ``n!``.
"""

from __future__ import annotations

from fractions import Fraction

from .expr import (
    ADD, CONST, FUN, MUL, NUM, POW, VAR,
    Expr, E, NEG_ONE, ONE, TWO, ZERO,
    add, contains_var, div, eval_at, from_fraction, fun, mul, neg, num,
    poly_coeffs, pow_, sub, subst,
)
from .diff import derivative
from .ledger import Ledger, LedgerError
from .limits import INF, NEG_INF, limit_at_infinity, _quotient_split, _rational_split
from .render import render

_MARKS = ["′", "″", "‴", "⁗"]


def _mark(k: int) -> str:
    return _MARKS[k - 1] if 1 <= k <= 4 else f"⁽{k}⁾"


# --------------------------------------------------------------------------
# Taylor / Maclaurin
# --------------------------------------------------------------------------


def taylor_ledger(f: Expr, a: Expr, n: int, name: str = "x",
                  *, remainder: bool = True) -> tuple[Expr, Ledger]:
    """Degree-n Taylor polynomial of f about a, with the derivation shown and
    (when the family is boundable) a Lagrange remainder line."""
    if n < 1:
        raise ValueError("n must be >= 1")
    L = Ledger().route("taylor" if a != ZERO else "maclaurin")
    x_ = (VAR, name)
    shift = sub(x_, a)
    cur = f
    val = eval_at(f, name, a)
    L.eval(f"f({render(a)})={render(val)}")
    coeffs: list[Expr] = [val]
    fact_k = 1
    for k in range(1, n + 1):
        cur = derivative(cur, name)
        vk = eval_at(cur, name, a)
        L.eval(f"f{_mark(k)}({name})={render(cur)}, f{_mark(k)}({render(a)})={render(vk)}")
        fact_k *= k
        coeffs.append(mul(vk, num(1, fact_k)))
    terms = []
    for k, c in enumerate(coeffs):
        if c == ZERO:
            continue
        terms.append(mul(c, pow_(shift, num(k))) if k else c)
    T = add(*terms) if terms else ZERO
    L.rw(f"T{n}({name})=Σ f⁽ᵏ⁾({render(a)})/k!·({render(shift)})^k={render(T)}")
    if remainder:
        bound = _remainder_bound(f, name, n)
        if bound is not None:
            m_txt, note = bound
            m_prefix = "" if m_txt == "1" else f"{m_txt}·"
            tail = f", {note}" if note else ""
            L.rw(f"|R{n}|≤{m_prefix}|{render(shift)}|^{n + 1}/{n + 1}!{tail}")
    return T, L


def _remainder_bound(f: Expr, name: str, n: int) -> tuple[str, str] | None:
    """Lagrange M for the (n+1)-th derivative, when the family is boundable.
    Returns (M text, side note) or None."""
    if f[0] == FUN and f[1] in ("sin", "cos"):
        lin = _linear_coeff(f[2], name)
        if lin is not None:
            if lin == ONE:
                return "1", ""
            return f"|{render(lin)}|^{n + 1}", ""
    if f[0] == POW and f[1] == E:
        lin = _linear_coeff(f[2], name)
        if lin is not None:
            b = "" if lin == ONE else f"|{render(lin)}|^{n + 1}·"
            return f"{b}e^ξ", f"ξ between 0,{name}"
    return None


def _linear_coeff(u: Expr, name: str) -> Expr | None:
    if u == (VAR, name):
        return ONE
    if u[0] == MUL and len(u) == 3 and u[1][0] == NUM and u[2] == (VAR, name):
        return u[1]
    return None


# --------------------------------------------------------------------------
# Structural term-ratio simplification (fact(n+1) → (n+1)·fact(n), …)
# --------------------------------------------------------------------------


def _expand_fact_shift(e: Expr, name: str) -> Expr:
    """Rewrite fact(n+k) as (n+k)(n+k−1)…(n+1)·fact(n) for integer k ≥ 1."""
    op = e[0]
    if op in (NUM, VAR, CONST):
        return e
    if op == ADD:
        return add(*[_expand_fact_shift(t, name) for t in e[1:]])
    if op == MUL:
        return mul(*[_expand_fact_shift(t, name) for t in e[1:]])
    if op == POW:
        return pow_(_expand_fact_shift(e[1], name), _expand_fact_shift(e[2], name))
    if op == FUN and e[1] == "fact":
        arg = e[2]
        n_var = (VAR, name)
        if arg == n_var:
            return e
        if arg[0] == ADD and len(arg) == 3 and arg[1] == n_var and arg[2][0] == NUM \
                and arg[2][2] == 1 and 1 <= arg[2][1] <= 4:
            k = arg[2][1]
            factors = [add(n_var, num(j)) for j in range(k, 0, -1)]
            return mul(*factors, fun("fact", n_var))
        return e
    return fun(e[1], *[_expand_fact_shift(a, name) for a in e[2:]])


def _abs_strip(e: Expr, name: str) -> Expr:
    """|e| for limit purposes: drop (−1)^n-style alternation, fold negative
    numeric bases/coefficients to their absolute value."""
    op = e[0]
    if op == NUM:
        return num(abs(e[1]), e[2])
    if op == MUL:
        return mul(*[_abs_strip(f, name) for f in e[1:]])
    if op == POW:
        base, ex = e[1], e[2]
        if base[0] == NUM and base[1] < 0 and contains_var(ex, name):
            b = num(abs(base[1]), base[2])
            return ONE if b == ONE else pow_(b, ex)
        return pow_(_abs_strip(base, name), ex)
    return e


# --------------------------------------------------------------------------
# Convergence tests
# --------------------------------------------------------------------------


def ratio_test_ledger(a_n: Expr, name: str = "n") -> tuple[str, Expr, Ledger]:
    """Ratio test on Σ a_n.  Returns (verdict, ρ, ledger); verdict is
    'converges' | 'diverges' | 'inconclusive'."""
    n_var = (VAR, name)
    a_next = subst(a_n, name, add(n_var, ONE))
    ratio = div(_expand_fact_shift(a_next, name), _expand_fact_shift(a_n, name))
    ratio_abs = _abs_strip(ratio, name)
    L = Ledger().route("ratio_test")
    L.eval(f"a({name}+1)/a({name})={render(ratio)}")
    if ratio_abs != ratio:
        L.rw(f"|a({name}+1)/a({name})|={render(ratio_abs)}")
    rho = limit_at_infinity(ratio_abs, name, 1)
    if rho is None:
        raise LedgerError(f"cannot certify lim of ratio {render(ratio_abs)}")
    rho_txt = rho if isinstance(rho, str) else render(rho)
    L.eval(f"ρ=lim|a({name}+1)/a({name})|={rho_txt}")
    if rho == INF:
        L.gate("ρ=∞>1 → Σ diverges")
        return "diverges", rho, L
    if isinstance(rho, str):
        raise LedgerError("unexpected limit sentinel in ratio test")
    cmp = _cmp_one(rho)
    if cmp < 0:
        L.gate(f"ρ={rho_txt}<1 → Σ converges")
        return "converges", rho, L
    if cmp > 0:
        L.gate(f"ρ={rho_txt}>1 → Σ diverges")
        return "diverges", rho, L
    L.gate("ρ=1 → ratio test inconclusive")
    return "inconclusive", rho, L


def root_test_ledger(a_n: Expr, name: str = "n") -> tuple[str, Expr, Ledger]:
    """Root test for terms of the shape c·r^n·(polynomial in n)^±:
    lim |a_n|^(1/n) = |r| because poly^(1/n) → 1."""
    stripped = _abs_strip(a_n, name)
    r = _geometric_base(stripped, name)
    if r is None:
        raise LedgerError("root test scope: terms with a single r^n factor")
    L = Ledger().route("root_test")
    L.rw(f"|a({name})|^(1/{name})={render(r)}·(poly({name}))^(1/{name})")
    L.eval(f"(poly({name}))^(1/{name})→1, L=lim|a({name})|^(1/{name})={render(r)}")
    cmp = _cmp_one(r)
    if cmp < 0:
        L.gate(f"L={render(r)}<1 → Σ converges")
        return "converges", r, L
    if cmp > 0:
        L.gate(f"L={render(r)}>1 → Σ diverges")
        return "diverges", r, L
    L.gate("L=1 → root test inconclusive")
    return "inconclusive", r, L


def _geometric_base(e: Expr, name: str) -> Expr | None:
    """|r| when e == c·r^(linear in name)·(rational in name), else None."""
    factors = e[1:] if e[0] == MUL else (e,)
    base = None
    n_var = (VAR, name)
    for f in factors:
        if f[0] == POW and contains_var(f[2], name) and not contains_var(f[1], name):
            if base is not None:
                return None
            if f[2] != n_var and _linear_coeff(f[2], name) is None:
                return None
            base = f[1]
        elif f[0] == FUN:
            return None
    if base is None:
        return None
    return num(abs(base[1]), base[2]) if base[0] == NUM else base


def _cmp_one(rho: Expr) -> int:
    if rho[0] != NUM:
        if rho == (CONST, "e") or rho == (CONST, "π"):
            return 1
        raise LedgerError(f"cannot compare {render(rho)} with 1")
    return (rho[1] > rho[2]) - (rho[1] < rho[2])


def p_series_ledger(p: Fraction) -> tuple[str, Ledger]:
    """Σ 1/n^p — integral-test justification."""
    L = Ledger().route("p_series")
    p_txt = str(p).replace("-", "−")
    L.rw(f"Σ1/{('n^' + p_txt) if p != 1 else 'n'} ~ ∫1/x^{p_txt} dx")
    if p > 1:
        L.eval(f"∫_1^∞ x^(−{p_txt}) dx=1/({p_txt}−1)<∞")
        L.gate(f"p={p_txt}>1 → Σ converges")
        return "converges", L
    if p == 1:
        L.eval("∫_1^t dx/x=ln(t)→∞")
        L.gate("p=1 → Σ diverges (harmonic)")
        return "diverges", L
    L.eval(f"∫_1^t x^(−{p_txt}) dx→∞")
    L.gate(f"p={p_txt}≤1 → Σ diverges")
    return "diverges", L


def geometric_series_ledger(r: Expr, first: Expr = ONE) -> tuple[Expr, Ledger]:
    """Σ_{k≥0} first·r^k with |r| < 1 — exact sum with the gate shown."""
    if r[0] != NUM or abs(r[1]) >= r[2]:
        raise LedgerError("geometric series requires rational |r| < 1")
    L = Ledger().route("geometric_series")
    L.gate(f"|r|={render(num(abs(r[1]), r[2]))}<1 → Σ converges")
    L.rw("S=a/(1−r)")
    denom = sub(ONE, r)
    total = div(first, denom)
    r_txt = f"({render(r)})" if r[1] < 0 else render(r)
    L.eval(f"S={render(first)}/(1−{r_txt})={render(first)}/({render(denom)})={render(total)}")
    return total, L


def alternating_series_ledger(b_n: Expr, name: str = "n") -> tuple[str, Ledger]:
    """Σ (−1)^n b_n for positive b_n: converges when b is (structurally
    certified) decreasing and b → 0."""
    n_var = (VAR, name)
    diff = sub(b_n, subst(b_n, name, add(n_var, ONE)))
    if not _certify_nonneg(diff, name):
        raise LedgerError("cannot structurally certify b(n) decreasing")
    lim = limit_at_infinity(b_n, name, 1)
    L = Ledger().route("alternating_series")
    L.eval(f"b({name})−b({name}+1)={render(diff)}≥0 → b decreasing")
    if lim == ZERO:
        L.eval(f"lim b({name})=0")
        L.gate("b↓0 → Σ(−1)^n·b(n) converges")
        return "converges", L
    lim_txt = lim if isinstance(lim, str) else (render(lim) if lim is not None else "?")
    L.eval(f"lim b({name})={lim_txt}≠0")
    L.gate("lim b≠0 → Σ diverges (term test)")
    return "diverges", L


def _certify_nonneg(e: Expr, name: str) -> bool:
    """Sufficient check: e combines (over a common denominator) into a
    rational function whose numerator and denominator have all-nonnegative
    coefficients (⇒ e ≥ 0 for n ≥ 0)."""
    rat = _together(e, name)
    if rat is None:
        return False
    p, q = rat
    return all(c >= 0 for c in p) and all(c >= 0 for c in q)


def _poly_mul(a, b):
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x_ in enumerate(a):
        for j, y_ in enumerate(b):
            out[i + j] += x_ * y_
    return tuple(out)


def _together(e: Expr, name: str):
    """Combine a sum of rational functions over a common denominator.
    Returns (p coeffs, q coeffs) or None."""
    terms = e[1:] if e[0] == ADD else (e,)
    parts = []
    for t in terms:
        rat = _rational_split(t, name)
        if rat is None:
            return None
        parts.append(rat)
    q_total = (Fraction(1),)
    for _, q in parts:
        q_total = _poly_mul(q_total, q)
    p_total = None
    for i, (p, _) in enumerate(parts):
        others = (Fraction(1),)
        for j, (_, q) in enumerate(parts):
            if j != i:
                others = _poly_mul(others, q)
        contrib = _poly_mul(p, others)
        if p_total is None:
            p_total = list(contrib)
        else:
            width = max(len(p_total), len(contrib))
            p_total = [
                (p_total[k] if k < len(p_total) else Fraction(0))
                + (contrib[k] if k < len(contrib) else Fraction(0))
                for k in range(width)
            ]
    return tuple(p_total), q_total


def limit_comparison_ledger(a_n: Expr, b_n: Expr, b_behavior: str,
                            name: str = "n") -> tuple[str, Ledger]:
    """Limit comparison of Σa with Σb; ``b_behavior`` is 'converges' or
    'diverges' and must be the caller's certified fact about Σb (state it in
    the question)."""
    if b_behavior not in ("converges", "diverges"):
        raise ValueError("b_behavior must be 'converges' or 'diverges'")
    ratio = _abs_strip(div(_expand_fact_shift(a_n, name), _expand_fact_shift(b_n, name)), name)
    c = limit_at_infinity(ratio, name, 1)
    L = Ledger().route("limit_comparison")
    L.eval(f"a({name})/b({name})={render(ratio)}")
    if c is None or isinstance(c, str) or c == ZERO:
        raise LedgerError("limit comparison needs 0 < lim a/b < ∞")
    L.eval(f"c=lim a({name})/b({name})={render(c)}")
    L.gate(f"0<c<∞ → Σa,Σb share behavior")
    L.use(f"Σb {b_behavior} → Σa {b_behavior}")
    return b_behavior, L


def integral_test_ledger(f: Expr, name: str = "x") -> tuple[str, Ledger]:
    """Integral test via the improper-integral machinery (f must be the
    caller's positive decreasing term function)."""
    from .integrate import improper_integral_ledger, NotIntegrable
    L = Ledger().route("integral_test")
    try:
        val, sub_L = improper_integral_ledger(f, ONE, name)
    except NotIntegrable:
        L.eval(f"∫_1^∞ {render(f)} d{name}=∞")
        L.gate("integral diverges → Σ diverges")
        return "diverges", L
    for op, payload in sub_L.steps[1:]:
        L.add(op, payload)
    L.gate(f"∫_1^∞ {render(f)} d{name}={render(val)}<∞ → Σ converges")
    return "converges", L


def power_series_radius_ledger(c_n: Expr, name: str = "n") -> tuple[Expr | str, Ledger]:
    """Radius of convergence R = lim |c_n / c_{n+1}| (ratio form)."""
    n_var = (VAR, name)
    c_next = subst(c_n, name, add(n_var, ONE))
    ratio = _abs_strip(div(_expand_fact_shift(c_n, name), _expand_fact_shift(c_next, name)), name)
    R = limit_at_infinity(ratio, name, 1)
    L = Ledger().route("radius_ratio")
    L.eval(f"|c({name})/c({name}+1)|={render(ratio)}")
    if R is None:
        raise LedgerError("cannot certify the radius limit")
    R_txt = R if isinstance(R, str) else render(R)
    L.eval(f"R=lim|c({name})/c({name}+1)|={R_txt}")
    return R, L
