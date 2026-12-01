"""Multivariable calculus with step ledgers.

Scope (all deterministic, all exact):

* partial derivatives, gradient, Hessian;
* critical points of a QUADRATIC objective in two variables (∇f = 0 is a
  linear system, solved by the shared exact_linear machinery) with the
  second-derivative test D = f_xx·f_yy − f_xy²;
* directional derivative along a caller-supplied direction (normalised when
  the norm is exactly representable);
* multivariable chain rule dz/dt for z = f(x, y), x = x(t), y = y(t);
* iterated double integrals over a rectangle (inner variable first — the
  ORDER IS FIXED by the argument order, disclose it in the question);
* Lagrange multipliers for a quadratic objective under one LINEAR
  constraint (∇f = λ∇g plus g = 0 is a linear system);
* polar change of variables for ∫∫ f(x² + y²) dA over an annulus sector,
  with the Jacobian r shown.
"""

from __future__ import annotations

from fractions import Fraction

from .expr import (
    ADD, FUN, MUL, NUM, POW, VAR,
    Expr, HALF, NEG_ONE, ONE, PI, TWO, ZERO,
    add, contains_var, div, eval_at, free_vars, from_fraction, fun, mul,
    neg, num, poly_coeffs, pow_, sqrt, sub, to_fraction,
)
from .diff import derivative
from .integrate import antiderivative, _integrate, _MAX_DEPTH
from .ledger import Ledger, LedgerError
from .render import render


def partial_ledger(f: Expr, name: str) -> tuple[Expr, Ledger]:
    """∂f/∂name — other variables are constants (that IS the rule shown)."""
    others = [v for v in free_vars(f) if v != name]
    L = Ledger().route("partial")
    if others:
        L.rw(f"∂/∂{name}: treat {','.join(others)}=const")
    result = derivative(f, name)
    L.eval(f"∂f/∂{name}={render(result)}")
    return result, L


def gradient_ledger(f: Expr, names: tuple[str, ...] = ("x", "y")) -> tuple[tuple[Expr, ...], Ledger]:
    L = Ledger().route("gradient")
    parts = []
    for v in names:
        d = derivative(f, v)
        L.eval(f"∂f/∂{v}={render(d)}")
        parts.append(d)
    L.rw(f"∇f=({','.join(render(p) for p in parts)})")
    return tuple(parts), L


def hessian_ledger(f: Expr, names: tuple[str, ...] = ("x", "y")) -> tuple[tuple[tuple[Expr, ...], ...], Ledger]:
    L = Ledger().route("hessian")
    firsts = {v: derivative(f, v) for v in names}
    rows = []
    for vi in names:
        row = []
        for vj in names:
            h = derivative(firsts[vi], vj)
            L.eval(f"f_{vi}{vj}={render(h)}")
            row.append(h)
        rows.append(tuple(row))
    L.rw("H=[" + ",".join("[" + ",".join(render(h) for h in row) + "]" for row in rows) + "]")
    return tuple(rows), L


def critical_points_ledger(f: Expr, names: tuple[str, str] = ("x", "y")) -> tuple[list[dict], Ledger]:
    """Critical points + second-derivative test for a quadratic f(x, y).
    ∇f = 0 is then linear; solved exactly."""
    from olympiad_data.utils.exact_linear import matrix, solve_unique, vector
    x_n, y_n = names
    fx = derivative(f, x_n)
    fy = derivative(f, y_n)
    L = Ledger().route("critical_points")
    L.eval(f"f_{x_n}={render(fx)}, f_{y_n}={render(fy)}")
    rows, rhs = [], []
    for g in (fx, fy):
        lin = _linear_2var(g, x_n, y_n)
        if lin is None:
            raise LedgerError("critical_points scope: quadratic objective (linear gradient)")
        a, b, c = lin
        rows.append([a, b])
        rhs.append(-c)
    sol = solve_unique(matrix(rows), vector(rhs))
    px, py = from_fraction(sol[0]), from_fraction(sol[1])
    L.rw(f"∇f=0 → {x_n}={render(px)}, {y_n}={render(py)}")
    fxx = derivative(fx, x_n)
    fyy = derivative(fy, y_n)
    fxy = derivative(fx, y_n)
    L.eval(f"f_{x_n}{x_n}={render(fxx)}, f_{y_n}{y_n}={render(fyy)}, f_{x_n}{y_n}={render(fxy)}")
    D = sub(mul(fxx, fyy), pow_(fxy, TWO))
    L.eval(f"D=f_{x_n}{x_n}·f_{y_n}{y_n}−f_{x_n}{y_n}²={render(D)}")
    if D[0] != NUM:
        raise LedgerError("second-derivative test needs constant Hessian (quadratic f)")
    if D[1] > 0:
        kind = "min" if fxx[0] == NUM and fxx[1] > 0 else "max"
        L.gate(f"D>0, f_{x_n}{x_n}{'>' if kind == 'min' else '<'}0 → local {kind}")
    elif D[1] < 0:
        kind = "saddle"
        L.gate("D<0 → saddle")
    else:
        kind = "inconclusive"
        L.gate("D=0 → test inconclusive")
    return [{"point": (px, py), "kind": kind, "D": D}], L


def _linear_2var(g: Expr, x_n: str, y_n: str) -> tuple[Fraction, Fraction, Fraction] | None:
    """g == a·x + b·y + c → (a, b, c)."""
    a = b = c = Fraction(0)
    terms = g[1:] if g[0] == ADD else (g,)
    for t in terms:
        cx = poly_coeffs(t, x_n)
        if not contains_var(t, x_n) and not contains_var(t, y_n):
            if t[0] != NUM:
                return None
            c += Fraction(t[1], t[2])
        elif contains_var(t, x_n) and not contains_var(t, y_n):
            if cx is None or len(cx) > 2:
                return None
            a += cx[1] if len(cx) == 2 else Fraction(0)
        elif contains_var(t, y_n) and not contains_var(t, x_n):
            cy = poly_coeffs(t, y_n)
            if cy is None or len(cy) > 2:
                return None
            b += cy[1] if len(cy) == 2 else Fraction(0)
        else:
            return None
    return a, b, c


def directional_derivative_ledger(f: Expr, point: tuple[Expr, Expr],
                                  direction: tuple[Fraction, Fraction],
                                  names: tuple[str, str] = ("x", "y")) -> tuple[Expr, Ledger]:
    """D_u f(p) = ∇f(p)·u with u normalised (exact norm required)."""
    from math import isqrt
    x_n, y_n = names
    dx, dy = Fraction(direction[0]), Fraction(direction[1])
    n2 = dx * dx + dy * dy
    if n2 == 0:
        raise LedgerError("zero direction")
    root = sqrt(from_fraction(n2))
    L = Ledger().route("directional_derivative")
    fx = derivative(f, x_n)
    fy = derivative(f, y_n)
    gx = eval_at(eval_at(fx, x_n, point[0]), y_n, point[1])
    gy = eval_at(eval_at(fy, x_n, point[0]), y_n, point[1])
    L.eval(f"∇f=({render(fx)},{render(fy)})")
    L.eval(f"∇f(p)=({render(gx)},{render(gy)})")
    L.eval(f"|v|=√({_ft(n2)})={render(root)}")
    ux = div(from_fraction(dx), root)
    uy = div(from_fraction(dy), root)
    L.rw(f"u=({render(ux)},{render(uy)})")
    result = add(mul(gx, ux), mul(gy, uy))
    L.eval(f"D_u f=∇f(p)·u={render(result)}")
    return result, L


def _ft(fr: Fraction) -> str:
    return str(fr).replace("-", "−")


def chain_rule_ledger(f: Expr, x_of_t: Expr, y_of_t: Expr,
                      names: tuple[str, str] = ("x", "y"),
                      t_name: str = "t") -> tuple[Expr, Ledger]:
    """dz/dt = f_x·x′(t) + f_y·y′(t), then substitute x(t), y(t)."""
    from .expr import subst
    x_n, y_n = names
    fx = derivative(f, x_n)
    fy = derivative(f, y_n)
    dx = derivative(x_of_t, t_name)
    dy = derivative(y_of_t, t_name)
    L = Ledger().route("mv_chain_rule")
    L.rw(f"dz/d{t_name}=f_{x_n}·{x_n}′+f_{y_n}·{y_n}′")
    L.eval(f"f_{x_n}={render(fx)}, f_{y_n}={render(fy)}")
    L.eval(f"{x_n}′({t_name})={render(dx)}, {y_n}′({t_name})={render(dy)}")
    total = add(mul(fx, dx), mul(fy, dy))
    substituted = subst(subst(total, x_n, x_of_t), y_n, y_of_t)
    L.sub(f"{x_n}={render(x_of_t)}, {y_n}={render(y_of_t)} → dz/d{t_name}={render(substituted)}")
    return substituted, L


def double_integral_ledger(f: Expr, inner: tuple[str, Expr, Expr],
                           outer: tuple[str, Expr, Expr]) -> tuple[Expr, Ledger]:
    """∫∫ f over a rectangle, iterated: inner variable integrated first.
    Order is fixed by the arguments — the question must state it."""
    iv, ia, ib = inner
    ov, oa, ob = outer
    L = Ledger().route("iterated_integral")
    L.rw(f"∫_{{{render(oa)}}}^{{{render(ob)}}}∫_{{{render(ia)}}}^{{{render(ib)}}} {render(f)} d{iv} d{ov}")
    Fi = _integrate(f, iv, None, _MAX_DEPTH)
    L.eval(f"∫{render(f)} d{iv}={render(Fi)}")
    inner_val = sub(eval_at(Fi, iv, ib), eval_at(Fi, iv, ia))
    L.eval(f"[{render(Fi)}]_{{{iv}={render(ia)}}}^{{{iv}={render(ib)}}}={render(inner_val)}")
    Fo = _integrate(inner_val, ov, None, _MAX_DEPTH)
    L.eval(f"∫{render(inner_val)} d{ov}={render(Fo)}")
    total = sub(eval_at(Fo, ov, ob), eval_at(Fo, ov, oa))
    L.eval(f"[{render(Fo)}]_{{{ov}={render(oa)}}}^{{{ov}={render(ob)}}}={render(total)}")
    if derivative(Fo, ov) != inner_val:
        raise LedgerError("iterated-integral self-check failed")
    L.check(f"d/d{ov} {render(Fo)}={render(inner_val)} ✓")
    return total, L


def lagrange_ledger(f: Expr, g: Expr,
                    names: tuple[str, str] = ("x", "y")) -> tuple[dict, Ledger]:
    """Extremum of quadratic f subject to linear g = 0 via ∇f = λ∇g.
    The three equations are linear in (x, y, λ); solved exactly."""
    from olympiad_data.utils.exact_linear import matrix, solve_unique, vector
    x_n, y_n = names
    fx, fy = derivative(f, x_n), derivative(f, y_n)
    gx, gy = derivative(g, x_n), derivative(g, y_n)
    if gx[0] != NUM or gy[0] != NUM:
        raise LedgerError("lagrange scope: linear constraint")
    L = Ledger().route("lagrange")
    L.rw(f"∇f=λ∇g: f_{x_n}=λg_{x_n}, f_{y_n}=λg_{y_n}, g=0")
    L.eval(f"f_{x_n}={render(fx)}, f_{y_n}={render(fy)}, ∇g=({render(gx)},{render(gy)})")
    # rows over unknowns (x, y, λ)
    rows, rhs = [], []
    for d, gc in ((fx, gx), (fy, gy)):
        lin = _linear_2var(d, x_n, y_n)
        if lin is None:
            raise LedgerError("lagrange scope: quadratic objective")
        a, b, c = lin
        rows.append([a, b, -Fraction(gc[1], gc[2])])
        rhs.append(-c)
    lin_g = _linear_2var(g, x_n, y_n)
    if lin_g is None:
        raise LedgerError("lagrange scope: linear constraint")
    ga, gb, gc0 = lin_g
    rows.append([ga, gb, Fraction(0)])
    rhs.append(-gc0)
    sol = solve_unique(matrix(rows), vector(rhs))
    px, py, lam = (from_fraction(v) for v in sol)
    L.rw(f"solve 3×3 → {x_n}={render(px)}, {y_n}={render(py)}, λ={render(lam)}")
    value = eval_at(eval_at(f, x_n, px), y_n, py)
    L.eval(f"f({render(px)},{render(py)})={render(value)}")
    g_check = eval_at(eval_at(g, x_n, px), y_n, py)
    if g_check != ZERO:
        raise LedgerError("lagrange constraint self-check failed")
    L.check(f"g({render(px)},{render(py)})=0 ✓")
    return {"point": (px, py), "lambda": lam, "value": value}, L


def polar_integral_ledger(radial: Expr, r_bounds: tuple[Expr, Expr],
                          theta_fraction: tuple[int, int] = (2, 1)) -> tuple[Expr, Ledger]:
    """∫∫ f(x² + y²) dA over {r ∈ [r₀, r₁], θ sweep of (p/q)·π}, where
    ``radial`` is f as a function of the variable r **already composed with
    r² = x² + y²** (i.e. the caller passes f(r²) as an expression in r).
    The Jacobian r is shown as its own line."""
    r0, r1 = r_bounds
    p, q = theta_fraction
    L = Ledger().route("polar_jacobian")
    L.rw("x=r·cos θ, y=r·sin θ, dA=r dr dθ")
    integrand = mul(radial, (VAR, "r"))
    L.eval(f"integrand·|J|={render(radial)}·r={render(integrand)}")
    F = _integrate(integrand, "r", None, _MAX_DEPTH)
    L.eval(f"∫{render(integrand)} dr={render(F)}")
    inner = sub(eval_at(F, "r", r1), eval_at(F, "r", r0))
    L.eval(f"[{render(F)}]_{{r={render(r0)}}}^{{r={render(r1)}}}={render(inner)}")
    sweep = mul(num(p, q), PI)
    total = mul(inner, sweep)
    L.eval(f"×Δθ={render(sweep)} → {render(total)}")
    return total, L
