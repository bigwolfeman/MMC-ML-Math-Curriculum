"""Leaf renderers for band 58 (geometry) -- see ``verified_goal_leaf_steps``.

Ops owned by this module: ``dot_diff``, ``power``, ``dist2``.

Each renderer must reproduce the arithmetic of the matching ``_g_*`` function in
``verified_goal.py``. Do not infer a formula from the op name: the answer is
already fixed by the builder, so a renderer that derives something else emits a
trace contradicting its own answer.
"""
from __future__ import annotations

from olympiad_data.generators.verified_goal_leaf_steps import MINUS, num, paren, renders, signed

__all__: list[str] = []


@renders("dot_diff", goal="(P−R)·(Q−R)")
def _dot_diff(leaf: dict) -> tuple[str, ...]:
    """Inner product (P-R)·(Q-R). Mirrors ``verified_goal._g_dot_diff``:
        (Px-Rx)(Qx-Rx) + (Py-Ry)(Qy-Ry)
    """
    p, q, r = leaf["args"]["p"], leaf["args"]["q"], leaf["args"]["r"]
    dpx, dpy = p[0] - r[0], p[1] - r[1]
    dqx, dqy = q[0] - r[0], q[1] - r[1]
    left, right = dpx * dqx, dpy * dqy
    return (
        f"rw: (P{MINUS}R)·(Q{MINUS}R)=(Px{MINUS}Rx)(Qx{MINUS}Rx)+(Py{MINUS}Ry)(Qy{MINUS}Ry)",
        f"eval: Px{MINUS}Rx={num(p[0])}{MINUS}{paren(r[0])}={num(dpx)}; "
        f"Qx{MINUS}Rx={num(q[0])}{MINUS}{paren(r[0])}={num(dqx)}",
        f"eval: Py{MINUS}Ry={num(p[1])}{MINUS}{paren(r[1])}={num(dpy)}; "
        f"Qy{MINUS}Ry={num(q[1])}{MINUS}{paren(r[1])}={num(dqy)}",
        f"eval: {paren(dpx)}·{paren(dqx)}={num(left)}; {paren(dpy)}·{paren(dqy)}={num(right)}",
        f"eval: (P{MINUS}R)·(Q{MINUS}R)={num(left)}{signed(right)}={num(leaf['value'])}",
    )


@renders("dist2", goal="|AB|²")
def _dist2(leaf: dict) -> tuple[str, ...]:
    """Squared distance |AB|^2. Mirrors ``verified_goal._g_dist2``:
        (Ax-Bx)^2 + (Ay-By)^2
    """
    a, b = leaf["args"]["a"], leaf["args"]["b"]
    dx, dy = a[0] - b[0], a[1] - b[1]
    sx, sy = dx * dx, dy * dy
    return (
        f"rw: |AB|²=(Ax{MINUS}Bx)²+(Ay{MINUS}By)²",
        f"eval: Ax{MINUS}Bx={num(a[0])}{MINUS}{paren(b[0])}={num(dx)}; "
        f"Ay{MINUS}By={num(a[1])}{MINUS}{paren(b[1])}={num(dy)}",
        f"eval: {paren(dx)}²={num(sx)}; {paren(dy)}²={num(sy)}",
        f"eval: |AB|²={num(sx)}+{num(sy)}={num(leaf['value'])}",
    )


@renders("power", goal="pow(P,ω)")
def _power(leaf: dict) -> tuple[str, ...]:
    """Power of point P w.r.t. circle (O,r). Mirrors ``verified_goal._g_power``,
    itself defined via ``_g_dist2``:
        |OP|^2 - r^2 = (Ox-Px)^2 + (Oy-Py)^2 - r^2
    """
    o, p, r = leaf["args"]["o"], leaf["args"]["p"], leaf["args"]["r"]
    dx, dy = o[0] - p[0], o[1] - p[1]
    sx, sy = dx * dx, dy * dy
    d2 = sx + sy
    r2 = r * r
    return (
        f"rw: |OP|²{MINUS}r²=(Ox{MINUS}Px)²+(Oy{MINUS}Py)²{MINUS}r²",
        f"eval: Ox{MINUS}Px={num(o[0])}{MINUS}{paren(p[0])}={num(dx)}; "
        f"Oy{MINUS}Py={num(o[1])}{MINUS}{paren(p[1])}={num(dy)}",
        f"eval: {paren(dx)}²={num(sx)}; {paren(dy)}²={num(sy)}",
        f"eval: |OP|²={num(sx)}+{num(sy)}={num(d2)}",
        f"eval: r²={num(r)}·{num(r)}={num(r2)}",
        f"eval: |OP|²{MINUS}r²={num(d2)}{MINUS}{paren(r2)}={num(leaf['value'])}",
    )
