"""Exact differentiation with step-ledger emission.

Two layers:

* :func:`derivative` — the pure value, no ledger (fast path, used internally
  and by checks);
* :func:`derivative_ledger` and friends — the same computation emitting an
  explicit derivation, one transformation per line.

DETERMINISM RULES (documented per the pretraining contract):

* rule dispatch is a pure function of the canonical expression shape — sum,
  product (quotient when a negative-exponent factor contains the variable),
  power, chain, general ``u^v`` via logarithmic differentiation;
* n-ary products differentiate left-to-right in canonical factor order;
* sums differentiate term-by-term in canonical term order.

There is no search and no randomness: identical input expression → byte
identical ledger.
"""

from __future__ import annotations

from .expr import (
    ADD, CONST, FUN, MUL, NUM, POW, VAR,
    Expr, E, NEG_ONE, ONE, TWO, ZERO,
    add, contains_var, div, fun, is_num, mul, neg, num, pow_, sub,
)
from .ledger import Ledger, LedgerError
from .render import render

# outer-derivative table: name -> (lambda u: dF/du)
_FUN_DERIV = {
    "sin": lambda u: fun("cos", u),
    "cos": lambda u: neg(fun("sin", u)),
    "tan": lambda u: pow_(fun("sec", u), TWO),
    "sec": lambda u: mul(fun("sec", u), fun("tan", u)),
    "csc": lambda u: neg(mul(fun("csc", u), fun("cot", u))),
    "cot": lambda u: neg(pow_(fun("csc", u), TWO)),
    "ln": lambda u: pow_(u, NEG_ONE),
    "arcsin": lambda u: pow_(sub(ONE, pow_(u, TWO)), num(-1, 2)),
    "arccos": lambda u: neg(pow_(sub(ONE, pow_(u, TWO)), num(-1, 2))),
    "arctan": lambda u: pow_(add(ONE, pow_(u, TWO)), NEG_ONE),
    "sinh": lambda u: fun("cosh", u),
    "cosh": lambda u: fun("sinh", u),
    "tanh": lambda u: sub(ONE, pow_(fun("tanh", u), TWO)),
    "abs": lambda u: div(u, fun("abs", u)),
}

# human-readable rule text used on rw: lines, keyed like _FUN_DERIV
_FUN_RULE = {
    "sin": "cos(u)", "cos": "−sin(u)", "tan": "sec(u)^2",
    "sec": "sec(u)tan(u)", "csc": "−csc(u)cot(u)", "cot": "−csc(u)^2",
    "ln": "1/u", "arcsin": "1/√(1 − u^2)", "arccos": "−1/√(1 − u^2)",
    "arctan": "1/(1 + u^2)", "sinh": "cosh(u)", "cosh": "sinh(u)",
    "tanh": "1 − tanh(u)^2", "abs": "u/|u|",
}


# --------------------------------------------------------------------------
# Pure derivative (no ledger)
# --------------------------------------------------------------------------


def derivative(e: Expr, name: str = "x") -> Expr:
    op = e[0]
    if op == NUM or op == CONST:
        return ZERO
    if op == VAR:
        return ONE if e[1] == name else ZERO
    if op == ADD:
        return add(*[derivative(t, name) for t in e[1:]])
    if op == MUL:
        factors = e[1:]
        terms = []
        for i, f in enumerate(factors):
            df = derivative(f, name)
            if df == ZERO:
                continue
            rest = factors[:i] + factors[i + 1:]
            terms.append(mul(df, *rest) if rest else df)
        return add(*terms) if terms else ZERO
    if op == POW:
        base, ex = e[1], e[2]
        base_has = contains_var(base, name)
        exp_has = contains_var(ex, name)
        if not base_has and not exp_has:
            return ZERO
        if not exp_has:
            # d u^n = n·u^(n−1)·u′
            return mul(ex, pow_(base, sub(ex, ONE)), derivative(base, name))
        if not base_has:
            # d a^v = a^v · ln a · v′   (a = e gives ln e = 1 automatically)
            return mul(e, fun("ln", base), derivative(ex, name))
        # general u^v: u^v (v′ ln u + v u′/u)
        u, v = base, ex
        return mul(e, add(mul(derivative(v, name), fun("ln", u)),
                          mul(v, div(derivative(u, name), u))))
    # FUN
    fname = e[1]
    if fname == "log":
        b, u = e[2], e[3]
        return div(derivative(u, name), mul(u, fun("ln", b)))
    if fname in ("floor", "ceil"):
        return ZERO  # a.e.; callers must gate non-integer points themselves
    rule = _FUN_DERIV.get(fname)
    if rule is None:
        raise LedgerError(f"no derivative rule for function {fname!r}")
    u = e[2]
    du = derivative(u, name)
    return mul(rule(u), du) if du != ONE else rule(u)


# --------------------------------------------------------------------------
# Ledger-emitting differentiation
# --------------------------------------------------------------------------


def derivative_ledger(e: Expr, name: str = "x", ledger: Ledger | None = None,
                      *, emit_route: bool = True) -> tuple[Expr, Ledger]:
    """Differentiate with an explicit derivation.

    Returns ``(derivative, ledger)``.  The ledger opens with a ``route:``
    line naming the governing rule (suppress with ``emit_route=False`` when
    composing into a larger derivation)."""
    L = ledger if ledger is not None else Ledger()
    if emit_route:
        L.route(_route_name(e, name))
    result = _emit(e, name, L, top=True)
    return result, L


def _route_name(e: Expr, name: str) -> str:
    op = e[0]
    if op == ADD:
        return "power_rule" if _is_poly_like(e, name) else "sum_rule"
    if op == MUL:
        return "quotient_rule" if _quotient_split(e, name) else "product_rule"
    if op == POW:
        base, ex = e[1], e[2]
        if contains_var(base, name) and contains_var(ex, name):
            return "log_diff"
        if not contains_var(base, name):
            return "chain_rule"
        if base[0] == VAR:
            return "power_rule"
        return "chain_rule"
    if op == FUN:
        return "chain_rule" if e[2][0] != VAR else "table_derivative"
    return "power_rule"


def _is_poly_like(e: Expr, name: str) -> bool:
    if e[0] == ADD:
        return all(_is_poly_like(t, name) for t in e[1:])
    if e[0] == MUL:
        return all(_is_poly_like(f, name) for f in e[1:])
    if e[0] == POW:
        return e[1][0] == VAR and e[2][0] == NUM and e[2][2] == 1 and e[2][1] > 0
    return e[0] in (NUM, VAR, CONST)


def _quotient_split(e: Expr, name: str) -> tuple[Expr, Expr] | None:
    """Split a canonical MUL into (numerator, denominator) when it is a real
    quotient — some negative-exponent factor contains the variable."""
    if e[0] != MUL:
        return None
    num_f: list[Expr] = []
    den_f: list[Expr] = []
    for f in e[1:]:
        if f[0] == POW and f[2][0] == NUM and f[2][1] < 0 and contains_var(f[1], name):
            inv = pow_(f[1], num(-f[2][1], f[2][2]))
            den_f.append(inv)
        else:
            num_f.append(f)
    if not den_f:
        return None
    numerator = mul(*num_f) if num_f else ONE
    denominator = mul(*den_f)
    return numerator, denominator


def _emit(e: Expr, name: str, L: Ledger, *, top: bool = False) -> Expr:
    """Emit derivation lines for d/d<name> e; returns the derivative."""
    op = e[0]
    dvar = f"d/d{name}"
    if op in (NUM, CONST):
        return ZERO
    if op == VAR:
        return ONE if e[1] == name else ZERO
    if op == ADD:
        parts = []
        for t in e[1:]:
            dt = _emit_sub(t, name, L)
            if dt != ZERO and not _trivial_term(t):
                L.eval(f"{dvar} {render(t)}={render(dt)}")
            parts.append(dt)
        result = add(*parts)
        L.rw(f"{dvar} ({render(e)})={render(result)}")
        return result
    if op == MUL:
        quot = _quotient_split(e, name)
        if quot is not None:
            return _emit_quotient(e, quot, name, L)
        coeff = e[1] if e[1][0] == NUM else None
        core = e[2:] if coeff is not None else e[1:]
        if coeff is not None and len(core) == 1:
            # constant multiple: c·f
            inner = core[0]
            dinner = _emit_sub(inner, name, L)
            result = mul(coeff, dinner)
            L.eval(f"{dvar} {render(e)}={render(coeff)}·({render(dinner)})={render(result)}")
            return result
        return _emit_product(e, name, L)
    if op == POW:
        return _emit_pow(e, name, L)
    # FUN
    return _emit_fun(e, name, L)


def _trivial_term(e: Expr) -> bool:
    """Terms whose derivative is one mental step for a model that has already
    mastered the power rule stage: constants, x, c·x."""
    if e[0] in (NUM, CONST, VAR):
        return True
    if e[0] == MUL and len(e) == 3 and e[1][0] == NUM and e[2][0] == VAR:
        return True
    return False


def _one_step(e: Expr, name: str) -> bool:
    """Pieces whose derivative is a single table/power application — the
    caller's own line displays them; no nested emission needed."""
    op = e[0]
    if op in (NUM, CONST, VAR):
        return True
    if op == POW:
        base, ex = e[1], e[2]
        if base[0] == VAR and ex[0] == NUM:
            return True
        if not contains_var(base, name) and ex[0] == VAR:
            return True  # e^x, a^x
    if op == MUL and e[1][0] == NUM and len(e) == 3 and _one_step(e[2], name):
        return True  # c·(one-step)
    if op == FUN and len(e) == 3 and e[2][0] == VAR:
        return True  # sin(x), ln(x), ...
    if op == ADD and all(_trivial_term(t) or (
            t[0] == MUL and t[1][0] == NUM and len(t) == 3 and t[2][0] == POW
            and t[2][1][0] == VAR and t[2][2][0] == NUM
    ) or (t[0] == POW and t[1][0] == VAR and t[2][0] == NUM) for t in e[1:]):
        return True  # plain polynomial — mastered band-36.3 material
    return False


def _emit_sub(e: Expr, name: str, L: Ledger) -> Expr:
    """Sub-derivative: emit lines only when the piece itself is compound
    (needs chain/product work); simple table/power results are shown by the
    caller's own line."""
    if _one_step(e, name):
        return derivative(e, name)
    return _emit(e, name, L)


def _emit_product(e: Expr, name: str, L: Ledger) -> Expr:
    factors = e[1:]
    coeff = None
    if factors[0][0] == NUM:
        coeff, factors = factors[0], factors[1:]
    if len(factors) != 2:
        # n-ary: fall back to term-by-term generalised product rule
        result = derivative(e, name)
        L.rw("(f₁⋯f_k)′=Σ f_i′·∏_{j≠i} f_j")
        L.eval(f"d/d{name} {render(e)}={render(result)}")
        return result
    f, g = factors
    df = _emit_sub(f, name, L)
    dg = _emit_sub(g, name, L)
    L.eval(f"f′={render(df)}, g′={render(dg)}")
    L.rw("(fg)′=f′g+fg′")
    fg_prime = add(mul(df, g), mul(f, dg))
    if coeff is not None:
        fg_prime = mul(coeff, fg_prime)
        L.eval(f"{render(coeff)}(f′g+fg′)={render(fg_prime)}")
    else:
        L.eval(f"f′g+fg′={render(fg_prime)}")
    return fg_prime


def _emit_quotient(e: Expr, quot: tuple[Expr, Expr], name: str, L: Ledger) -> Expr:
    f, g = quot
    df = _emit_sub(f, name, L)
    dg = _emit_sub(g, name, L)
    L.eval(f"f′={render(df)}, g′={render(dg)}")
    L.rw("(f/g)′=(f′g−fg′)/g^2")
    numerator = sub(mul(df, g), mul(f, dg))
    denominator = pow_(g, TWO)
    result = div(numerator, denominator)
    num_txt = render(numerator) if numerator[0] in (NUM, VAR, CONST) else f"({render(numerator)})"
    L.eval(f"{num_txt}/({render(g)})^2={render(result)}")
    return result


def _emit_pow(e: Expr, name: str, L: Ledger) -> Expr:
    base, ex = e[1], e[2]
    base_has = contains_var(base, name)
    exp_has = contains_var(ex, name)
    dvar = f"d/d{name}"
    if not base_has and not exp_has:
        return ZERO
    if base_has and exp_has:
        # logarithmic differentiation: y=u^v → ln y = v ln u
        u, v = base, ex
        du = _emit_sub(u, name, L)
        dv = _emit_sub(v, name, L)
        L.rw(f"y={render(e)} → ln y={render(v)}·ln({render(u)})")
        inner = add(mul(dv, fun("ln", u)), mul(v, div(du, u)))
        L.eval(f"y′/y={render(inner)}")
        result = mul(e, inner)
        L.eval(f"y′={render(e)}·({render(inner)})={render(result)}")
        return result
    if not base_has:
        # a^v (covers e^v since exp(u) ≡ POW(e, u))
        v = ex
        dv = _emit_sub(v, name, L)
        if base == E:
            L.rw(f"{dvar} e^u=e^u·u′, u={render(v)}")
        else:
            L.rw(f"{dvar} a^u=a^u·ln(a)·u′, a={render(base)}, u={render(v)}")
        if dv != ONE:
            L.eval(f"u′={render(dv)}")
        lna = fun("ln", base)
        result = mul(e, dv) if lna == ONE else mul(e, lna, dv)
        L.eval(f"{dvar} {render(e)}={render(result)}")
        return result
    # u^n, exponent free of the variable
    u = base
    if u[0] == VAR:
        result = mul(ex, pow_(u, sub(ex, ONE)))
        L.eval(f"{dvar} {render(e)}={render(result)}")
        return result
    du = _emit_sub(u, name, L)
    L.rw(f"{dvar} u^{_exp_disp(ex)}={_exp_disp(ex)}·u^{_exp_disp(sub(ex, ONE))}·u′, u={render(u)}")
    if du != ONE:
        L.eval(f"u′={render(du)}")
    result = mul(ex, pow_(u, sub(ex, ONE)), du)
    L.eval(f"{dvar} {render(e)}={render(result)}")
    return result


def _exp_disp(ex: Expr) -> str:
    text = render(ex)
    return text if ex[0] == NUM and ex[2] == 1 and ex[1] >= 0 else f"({text})"


def _emit_fun(e: Expr, name: str, L: Ledger) -> Expr:
    fname = e[1]
    dvar = f"d/d{name}"
    if fname == "log":
        b, u = e[2], e[3]
        du = _emit_sub(u, name, L)
        L.rw(f"{dvar} log_{render(b)}(u)=u′/(u·ln({render(b)})), u={render(u)}")
        result = div(du, mul(u, fun("ln", b)))
        L.eval(f"{dvar} {render(e)}={render(result)}")
        return result
    rule = _FUN_DERIV.get(fname)
    if rule is None:
        raise LedgerError(f"no derivative rule for function {fname!r}")
    u = e[2]
    if u[0] == VAR and u[1] == name:
        result = rule(u)
        L.eval(f"{dvar} {render(e)}={render(result)}")
        return result
    du = _emit_sub(u, name, L)
    L.rw(f"{dvar} {fname}(u)={_FUN_RULE[fname]}·u′, u={render(u)}")
    L.eval(f"u′={render(du)}")
    result = mul(rule(u), du)
    L.eval(f"{dvar} {render(e)}={render(result)}")
    return result


# --------------------------------------------------------------------------
# Named higher-level derivations
# --------------------------------------------------------------------------


def nth_derivative_ledger(e: Expr, n: int, name: str = "x") -> tuple[Expr, Ledger]:
    """f′, f″, …, f⁽ⁿ⁾ — one eval line per order."""
    if n < 1:
        raise ValueError("n must be >= 1")
    L = Ledger().route("higher_derivative")
    marks = ["′", "″", "‴"] + [f"⁽{k}⁾" for k in range(4, n + 1)]
    cur = e
    for k in range(n):
        cur = derivative(cur, name)
        L.eval(f"f{marks[k]}({name})={render(cur)}")
    return cur, L


def implicit_diff_ledger(F: Expr, x_name: str = "x", y_name: str = "y") -> tuple[Expr, Ledger]:
    """dy/dx from F(x, y) = 0 via dy/dx = −F_x/F_y."""
    Fx = derivative(F, x_name)
    Fy = derivative(F, y_name)
    if Fy == ZERO:
        raise LedgerError("∂F/∂y = 0 — implicit derivative undefined")
    L = Ledger().route("implicit_diff")
    L.eval(f"∂F/∂{x_name}={render(Fx)}")
    L.eval(f"∂F/∂{y_name}={render(Fy)}")
    L.gate(f"∂F/∂{y_name}≠0 → d{y_name}/d{x_name} defined")
    L.rw(f"d{y_name}/d{x_name}=−(∂F/∂{x_name})/(∂F/∂{y_name})")
    result = neg(div(Fx, Fy))
    L.eval(f"d{y_name}/d{x_name}={render(result)}")
    return result, L


def inverse_derivative_ledger(f: Expr, a: Expr, name: str = "x") -> tuple[Expr, Ledger]:
    """(f⁻¹)′(b) = 1/f′(a) at b = f(a); a must make f′(a) ≠ 0."""
    from .expr import eval_at
    b = eval_at(f, name, a)
    df = derivative(f, name)
    dfa = eval_at(df, name, a)
    if dfa == ZERO:
        raise LedgerError("f′(a) = 0 — inverse derivative undefined at this point")
    L = Ledger().route("inverse_function")
    L.eval(f"f({render(a)})={render(b)}")
    L.eval(f"f′({name})={render(df)}")
    L.eval(f"f′({render(a)})={render(dfa)}")
    L.gate(f"f′({render(a)})={render(dfa)}≠0 → f⁻¹ differentiable at {render(b)}")
    result = div(ONE, dfa)
    L.rw(f"(f⁻¹)′({render(b)})=1/f′({render(a)})={render(result)}")
    return result, L


def log_diff_ledger(f: Expr, name: str = "x") -> tuple[Expr, Ledger]:
    """Logarithmic differentiation of a product/power expression, as an
    explicitly chosen route (the caller decides WHEN; the rule here is fixed).
    """
    if f[0] != MUL:
        raise LedgerError("log_diff expects a product")
    L = Ledger().route("log_diff")
    factors = [g for g in f[1:] if g[0] != NUM]
    coeff = f[1] if f[1][0] == NUM else None
    log_terms = []
    dlog_terms = []
    for g in factors:
        if g[0] == POW:
            log_terms.append(f"{render(g[2])}·ln({render(g[1])})")
            dlog_terms.append(mul(g[2], div(derivative(g[1], name), g[1])))
        else:
            log_terms.append(f"ln({render(g)})")
            dlog_terms.append(div(derivative(g, name), g))
    L.rw(f"ln y={' + '.join(log_terms)}" + (f" + ln({render(coeff)})" if coeff is not None else ""))
    inner = add(*dlog_terms)
    L.eval(f"y′/y={render(inner)}")
    result = mul(f, inner)
    L.eval(f"y′={render(f)}·({render(inner)})={render(result)}")
    return result, L
