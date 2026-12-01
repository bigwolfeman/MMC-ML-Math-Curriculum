"""Leaf renderers for band 62 (mixed assembly) -- see ``verified_goal_leaf_steps``.

Ops owned by this module: ``square``, ``crt2``, ``add``, ``divide``, ``isqrt``.

Each renderer must reproduce the arithmetic of the matching ``_g_*`` function in
``verified_goal.py``. Do not infer a formula from the op name: the answer is
already fixed by the builder, so a renderer that derives something else emits a
trace contradicting its own answer.

``square``, ``add`` and ``divide`` have no dedicated ``_g_*`` helper in
``verified_goal.py`` -- they are constructed inline inside ``_mixed`` (see
62.1 for ``divide``/``square`` and 62.5/62.6 for ``add``). Their arithmetic is
reproduced directly rather than mirroring a named function.
"""
from __future__ import annotations

from olympiad_data.generators.verified_goal_leaf_steps import MINUS, num, paren, renders, signed

__all__: list[str] = []

# U+230A/U+230B: LEFT/RIGHT FLOOR BRACKET.
_LFLOOR, _RFLOOR = "⌊", "⌋"


@renders("square", goal="x²")
def _square(leaf: dict) -> tuple[str, ...]:
    """x². Mirrors the inline ``sq = root * root`` / ``sq = x * x`` arithmetic
    in ``verified_goal._mixed`` (62.1, 62.2.1, 62.2.2, 62.7).
    """
    x = leaf["args"]["x"]
    return (
        "rw: y=x²",
        f"eval: x²={paren(x)}·{paren(x)}={num(leaf['value'])}",
    )


@renders("add", goal="x+y")
def _add(leaf: dict) -> tuple[str, ...]:
    """x+y. Mirrors the inline ``total = av + bv`` arithmetic in
    ``verified_goal._mixed`` (62.5/62.6).
    """
    x, y = leaf["args"]["x"], leaf["args"]["y"]
    return (
        "rw: s=x+y",
        f"eval: x+y={num(x)}{signed(y)}={num(leaf['value'])}",
    )


@renders("divide", goal="c÷k")
def _divide(leaf: dict) -> tuple[str, ...]:
    """c÷k. Mirrors the inline ``root = ...; c = k * root`` construction in
    ``verified_goal._mixed`` (62.1): the leaf's ``value`` is exactly
    ``c // k`` since ``c`` is built as a multiple of ``k``. Rendered as the
    division identity (mirrors ``_mod``'s style) so the quotient is derived,
    not asserted; the remainder line is included even in the (unreached-today)
    inexact case so the renderer degrades to floor division rather than lying.
    """
    c, k = leaf["args"]["c"], leaf["args"]["k"]
    q = leaf["value"]
    r = c - k * q
    if r == 0:
        return (
            "rw: x=c÷k",
            f"eval: c=k·x ⇒ {num(c)}={num(k)}·x",
            f"eval: x={num(c)}÷{num(k)}={num(q)}",
        )
    return (
        "rw: x=⌊c÷k⌋",
        f"eval: c=k·x+r, 0≤r<{num(k)} ⇒ {num(c)}={num(k)}·{paren(q)}+{num(r)}",
        f"eval: x={_LFLOOR}{num(c)}÷{num(k)}{_RFLOOR}={num(q)}",
    )


@renders("isqrt", goal="⌊√v⌋")
def _isqrt(leaf: dict) -> tuple[str, ...]:
    """r=⌊√v⌋. Mirrors ``verified_goal._g_isqrt_exact`` (``math.isqrt``).

    Rendered as the defining bracketing property r² ≤ v < (r+1)², so the
    result is checkable rather than asserted.
    """
    v = leaf["args"]["v"]
    r = leaf["value"]
    lo, hi = r * r, (r + 1) * (r + 1)
    return (
        f"rw: r={_LFLOOR}√{num(v)}{_RFLOOR}",
        f"eval: r²={num(r)}²={num(lo)}≤{num(v)}",
        f"eval: (r+1)²={paren(r + 1)}²={num(hi)}>{num(v)}",
        f"eval: r={num(r)}",
    )


@renders("crt2", goal="x mod m₁m₂")
def _crt2(leaf: dict) -> tuple[str, ...]:
    """Solve x≡r1 (mod m1), x≡r2 (mod m2) by successive substitution. Mirrors
    ``verified_goal._g_crt2``:
        x = r1 % m1
        while x % m2 != r2 % m2:
            x += m1
        return x

    This is a search loop, not a formula -- the renderer enumerates candidates
    x = r1, r1+m1, r1+2·m1, ... testing each against r2 (mod m2), stopping at
    the first match. Collapsing this to the final x would be exactly the
    magic jump this rewrite exists to remove.
    """
    args = leaf["args"]
    r1, m1, r2, m2 = args["r1"], args["m1"], args["r2"], args["m2"]
    r1, r2 = r1 % m1, r2 % m2
    lines = [f"rw: x≡{num(r1)} (\\bmod {num(m1)}), x≡{num(r2)} (\\bmod {num(m2)})"]
    x = r1
    while True:
        rem = x % m2
        if rem == r2:
            lines.append(f"eval: x={num(x)}: {num(x)}\\bmod{num(m2)}={num(rem)}≡{num(r2)} ✓")
            break
        lines.append(f"eval: x={num(x)}: {num(x)}\\bmod{num(m2)}={num(rem)}≠{num(r2)}")
        x += m1
    assert x == leaf["value"], "crt2 renderer diverged from builder's search loop"
    return tuple(lines)
