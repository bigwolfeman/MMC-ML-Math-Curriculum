"""Leaf renderers for band 59 (inequality) -- see ``verified_goal_leaf_steps``.

Ops owned by this module: ``amgm_gap``, ``sum_list``, ``sign_legal``, ``cauchy_gap``, ``disc``, ``bounded_min``, ``mul``.

Each renderer must reproduce the arithmetic of the matching ``_g_*`` function in
``verified_goal.py``. Do not infer a formula from the op name: the answer is
already fixed by the builder, so a renderer that derives something else emits a
trace contradicting its own answer.
"""
from __future__ import annotations

from olympiad_data.generators.verified_goal_leaf_steps import MINUS, num, paren, renders, signed

__all__: list[str] = []


@renders("sign_legal", goal="sign(m·(b−a))")
def _sign_legal(leaf: dict) -> tuple[str, ...]:
    """m*(b-a) sign-legality product. Mirrors the inline arithmetic at
    ``verified_goal._inequality`` (stage 59.1): ``prod = m * (right - left)``.
    """
    m, a, b = leaf["args"]["m"], leaf["args"]["a"], leaf["args"]["b"]
    diff = b - a
    value = leaf["value"]
    return (
        f"rw: p=m(b{MINUS}a)",
        f"eval: b{MINUS}a={num(b)}{MINUS}{paren(a)}={num(diff)}",
        f"eval: p=m·(b{MINUS}a)={paren(m)}·{paren(diff)}={num(value)}",
    )


@renders("amgm_gap", goal="(x+y)²−4xy")
def _amgm_gap(leaf: dict) -> tuple[str, ...]:
    """AM-GM gap. Mirrors ``verified_goal._g_amgm_gap``: (x+y)^2 - 4xy."""
    x, y = leaf["args"]["x"], leaf["args"]["y"]
    s = x + y
    s2 = s * s
    xy4 = 4 * x * y
    value = leaf["value"]
    return (
        f"rw: g=(x+y)²{MINUS}4xy",
        f"eval: x+y={num(x)}{signed(y)}={num(s)}",
        f"eval: (x+y)²={paren(s)}²={num(s2)}",
        f"eval: 4xy=4·{paren(x)}·{paren(y)}={num(xy4)}",
        f"eval: g={num(s2)}{MINUS}{paren(xy4)}={num(value)}",
    )


@renders("cauchy_gap", goal="(ad−bc)²")
def _cauchy_gap(leaf: dict) -> tuple[str, ...]:
    """Cauchy-Schwarz gap. Mirrors ``verified_goal._g_cauchy_gap``: (ad-bc)^2."""
    a, b, c, d = leaf["args"]["a"], leaf["args"]["b"], leaf["args"]["c"], leaf["args"]["d"]
    ad = a * d
    bc = b * c
    diff = ad - bc
    value = leaf["value"]
    return (
        f"rw: g=(ad{MINUS}bc)²",
        f"eval: ad={num(a)}·{paren(d)}={num(ad)}; bc={num(b)}·{paren(c)}={num(bc)}",
        f"eval: ad{MINUS}bc={num(ad)}{MINUS}{paren(bc)}={num(diff)}",
        f"eval: g={paren(diff)}²={num(value)}",
    )


@renders("disc", goal="b²−4ac")
def _disc(leaf: dict) -> tuple[str, ...]:
    """Discriminant. Mirrors ``verified_goal._g_disc``: b^2 - 4ac."""
    a, b, c = leaf["args"]["a"], leaf["args"]["b"], leaf["args"]["c"]
    b2 = b * b
    fourac = 4 * a * c
    value = leaf["value"]
    return (
        f"rw: Δ=b²{MINUS}4ac",
        f"eval: b²={paren(b)}²={num(b2)}",
        f"eval: 4ac=4·{paren(a)}·{paren(c)}={num(fourac)}",
        f"eval: Δ={num(b2)}{MINUS}{paren(fourac)}={num(value)}",
    )


@renders("sum_list", goal="Σv_i")
def _sum_list(leaf: dict) -> tuple[str, ...]:
    """Sum of a value list. Mirrors the inline ``total = sum(vals)`` at stages
    59.3/59.7. Rendered as a running accumulation so every addend is one line.
    """
    vals = list(leaf["args"]["vals"])
    value = leaf["value"]
    lines: list[str] = ["rw: Σvᵢ"]
    if not vals:
        return tuple(lines)
    acc = vals[0]
    if len(vals) == 1:
        lines.append(f"eval: Σvᵢ={num(acc)}")
        return tuple(lines)
    for v in vals[1:]:
        new_acc = acc + v
        lines.append(f"eval: {num(acc)}{signed(v)}={num(new_acc)}")
        acc = new_acc
    return tuple(lines)


@renders("bounded_min", goal="min f on [lo,hi]")
def _bounded_min(leaf: dict) -> tuple[str, ...]:
    """Integer minimum of f(x)=x²+px+q (p even) on [lo,hi]. Mirrors
    ``verified_goal._g_bounded_min``: complete the square (c=−p/2, k=q−c²), clamp c into [lo,hi], evaluate.

    f is strictly convex with its vertex at the integer c, so the integer minimiser over [lo,hi] is c clamped into
    the interval. The vertex and its value are derived from the expanded coefficients (the question no longer
    states k, W-GFIX58 2026-11-06), and the clamp is an explicit inequality case rather than an asserted minimiser.
    """
    p, q, lo, hi = leaf["args"]["p"], leaf["args"]["q"], leaf["args"]["lo"], leaf["args"]["hi"]
    value = leaf["value"]
    c = -p // 2
    c2 = c * c
    k = q - c2
    if c < lo:
        xstar = lo
        case_line = f"eval: {num(c)}<{num(lo)}⇒x*={num(lo)}"
    elif c > hi:
        xstar = hi
        case_line = f"eval: {num(hi)}<{num(c)}⇒x*={num(hi)}"
    else:
        xstar = c
        case_line = f"eval: {num(lo)}≤{num(c)}≤{num(hi)}⇒x*={num(c)}"
    diff = xstar - c
    sq = diff * diff
    return (
        f"rw: x²+px+q=(x{MINUS}c)²+k, c={MINUS}p/2, k=q{MINUS}c², x∈[lo,hi]",
        f"eval: c={MINUS}{paren(p)}/2={num(c)}",
        f"eval: c²={paren(c)}²={num(c2)}",
        f"eval: k={num(q)}{MINUS}{paren(c2)}={num(k)}",
        case_line,
        f"eval: x*{MINUS}c={num(xstar)}{MINUS}{paren(c)}={num(diff)}",
        f"eval: (x*{MINUS}c)²={paren(diff)}²={num(sq)}",
        f"eval: f(x*)={num(sq)}{signed(k)}={num(value)}",
    )


@renders("mul", goal="x·y")
def _mul(leaf: dict) -> tuple[str, ...]:
    """Product of two values. Owned across bands 59/61/62 -- every call site
    (``verified_goal._inequality`` 59.5, ``_combinatorics`` 61.2.2, ``_mixed``
    62.2/62.2.4) computes plain ``x * y``.
    """
    x, y = leaf["args"]["x"], leaf["args"]["y"]
    value = leaf["value"]
    return (
        "rw: p=x·y",
        f"eval: p={paren(x)}·{paren(y)}={num(value)}",
    )
