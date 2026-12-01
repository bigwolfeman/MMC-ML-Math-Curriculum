"""Leaf renderers for band 60 (functional equation) -- see ``verified_goal_leaf_steps``.

Ops owned by this module: ``affine_mod``, ``affine_compose2``, ``odd_transport``, ``table_compose2``, ``affine_fit``.

Each renderer must reproduce the arithmetic of the matching ``_g_*`` function in
``verified_goal.py``. Do not infer a formula from the op name: the answer is
already fixed by the builder, so a renderer that derives something else emits a
trace contradicting its own answer.
"""
from __future__ import annotations

from olympiad_data.generators.verified_goal_leaf_steps import MINUS, num, paren, renders, signed

__all__: list[str] = []


def _affine_apply_lines(x, a, b, n) -> tuple[tuple[str, ...], int]:
    """One application of f(t)=(a·t+b) \\bmod n, as separate eval/reduction lines.

    Mirrors ``verified_goal._g_affine_mod``: ``(a * x + b) % n``. The mod
    reduction is shown via the division identity ``lin = n*q + r, 0<=r<n``,
    the same shape as the ``mod`` exemplar in ``verified_goal_leaf_steps.py``,
    so both ops read consistently within the band.
    """
    lin = a * x + b
    r = (a * x + b) % n
    q = (lin - r) // n
    lines = (
        f"eval: a·x={num(a)}·{paren(x)}={num(a * x)}",
        f"eval: a·x+b={num(a * x)}{signed(b)}={num(lin)}",
        f"rw: {num(lin)}={num(n)}·q+r, 0≤r<{num(n)}",
        f"eval: q={num(q)}; {num(n)}·{num(q)}={num(n * q)}",
        f"eval: r={num(lin)}{MINUS}{paren(n * q)}={num(r)}",
    )
    return lines, r


@renders("affine_mod", goal="f(x₀)")
def _affine_mod(leaf: dict) -> tuple[str, ...]:
    """f(x0) for f(t)=(a·t+b) \\bmod n. Mirrors ``_g_affine_mod``."""
    args = leaf["args"]
    x, a, b, n = args["x"], args["a"], args["b"], args["n"]
    lines, _r = _affine_apply_lines(x, a, b, n)
    return (f"rw: f(t)=(a·t+b) \\bmod n",) + lines


@renders("affine_compose2", goal="f(f(x₀))")
def _affine_compose2(leaf: dict) -> tuple[str, ...]:
    """f(f(x0)) for f(t)=(a·t+b) \\bmod n: two chained applications of ``_g_affine_mod``.

    Mirrors the builder's ``inner = _g_affine_mod(x0,a,b,n); val =
    _g_affine_mod(inner,a,b,n)``: each application is rendered with the same
    shape as ``affine_mod`` above, with an explicit handoff line showing the
    first result feeding the second call.
    """
    args = leaf["args"]
    x, a, b, n = args["x"], args["a"], args["b"], args["n"]
    inner_lines, inner = _affine_apply_lines(x, a, b, n)
    outer_lines, _outer = _affine_apply_lines(inner, a, b, n)
    return (
        (f"rw: f(t)=(a·t+b) \\bmod n",)
        + inner_lines
        + (f"use: x=f(x0)={num(inner)}",)
        + outer_lines
    )


@renders("odd_transport", goal="f(−k)+f(0)")
def _odd_transport(leaf: dict) -> tuple[str, ...]:
    """f(−k)+f(0) where g(x)=f(x)−c is odd and f(k)=v. Mirrors the builder's ``val = 3*c - v``.

    Derived from the odd-function identity g(−t)=−g(t): t=0 gives g(0)=0, so f(0)=c; t=k gives g(−k)=−g(k), so
    f(−k)=c−(v−c). Until W-GFIX58 (2026-11-06) f itself was odd (c=0), and the answer was the stated v negated.
    """
    args = leaf["args"]
    c, k, v = args["c"], args["k"], args["v"]
    gk = v - c
    gmk = -gk
    fmk = gmk + c
    return (
        f"rw: g(x)=f(x){MINUS}c, g({MINUS}t)={MINUS}g(t)",
        f"eval: g(0)={MINUS}g(0) ⇒ g(0)=0 ⇒ f(0)=c={num(c)}",
        f"eval: g({num(k)})=f({num(k)}){MINUS}c={num(v)}{MINUS}{paren(c)}={num(gk)}",
        # −g(k) is written out only when g(k) is negative (−(−9)=9); for g(k)≥0 the negation is the value itself.
        f"eval: g({MINUS}{num(k)})={MINUS}g({num(k)})="
        + (f"{MINUS}{paren(gk)}={num(gmk)}" if gk < 0 else num(gmk)),
        f"eval: f({MINUS}{num(k)})=g({MINUS}{num(k)})+c={num(gmk)}{signed(c)}={num(fmk)}",
        f"eval: f({MINUS}{num(k)})+f(0)={num(fmk)}{signed(c)}={num(leaf['value'])}",
    )


@renders("table_compose2", goal="f(f(x₀))")
def _table_compose2(leaf: dict) -> tuple[str, ...]:
    """f(f(x0)) as two separate finite-table lookups. Mirrors ``_g_table_compose2``."""
    args = leaf["args"]
    table = args["table"]
    x0 = args["x0"]
    d = {k: v for k, v in table}
    y = d[x0]
    z = d[y]
    return (
        "rw: z=f(f(x0))",
        f"eval: f(x0)=f({num(x0)})={num(y)}",
        f"eval: f(f(x0))=f({num(y)})={num(z)}",
    )


@renders("affine_fit", goal="(a,b)")
def _affine_fit(leaf: dict) -> tuple[str, ...]:
    """a,b with f(x)=a·x+b from two points. Mirrors ``_g_affine_fit``.

    ``a`` uses integer floor division (``//``), rendered explicitly via ⌊⌋ so
    the truncation is visible rather than a silently exact-looking division.
    """
    args = leaf["args"]
    p0, p1 = args["p0"], args["p1"]
    dy = p1[1] - p0[1]
    dx = p1[0] - p0[0]
    a, b = leaf["value"]
    ax0 = a * p0[0]
    return (
        "rw: a=⌊(y1−y0)/(x1−x0)⌋, b=y0−a·x0",
        f"eval: y1−y0={num(p1[1])}{MINUS}{paren(p0[1])}={num(dy)}",
        f"eval: x1−x0={num(p1[0])}{MINUS}{paren(p0[0])}={num(dx)}",
        f"eval: a=⌊{num(dy)}/{num(dx)}⌋={num(a)}",
        f"eval: a·x0={num(a)}·{paren(p0[0])}={num(ax0)}",
        f"eval: b={num(p0[1])}{MINUS}{paren(ax0)}={num(b)}",
    )
