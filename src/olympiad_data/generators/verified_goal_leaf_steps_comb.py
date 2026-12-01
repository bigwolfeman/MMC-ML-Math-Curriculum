"""Leaf renderers for band 61 (combinatorics) -- see ``verified_goal_leaf_steps``.

Ops owned by this module: ``catalan``, ``derangement``, ``regular_edges``, ``dec``, ``handshake``, ``parity_partition``, ``burnside``.

Each renderer must reproduce the arithmetic of the matching ``_g_*`` function in
``verified_goal.py``. Do not infer a formula from the op name: the answer is
already fixed by the builder, so a renderer that derives something else emits a
trace contradicting its own answer.
"""
from __future__ import annotations

import math

from olympiad_data.generators.verified_goal_leaf_steps import MINUS, num, paren, renders, signed

__all__: list[str] = []


@renders("catalan", goal="C_n")
def _catalan(leaf: dict) -> tuple[str, ...]:
    """n-th Catalan number. Mirrors ``_g_catalan``: comb(2n,n) // (n+1)."""
    n = leaf["args"]["n"]
    value = leaf["value"]
    two_n = 2 * n
    comb = math.comb(two_n, n)
    return (
        "rw: C_n=\\binom{2n}{n}/(n+1)",
        f"eval: 2n={num(two_n)}; \\binom{{{num(two_n)}}}{{{num(n)}}}={num(comb)}",
        f"eval: C_n={num(comb)}/{num(n + 1)}={num(value)}",
    )


@renders("derangement", goal="D_n")
def _derangement(leaf: dict) -> tuple[str, ...]:
    """Number of derangements of n items. Mirrors ``_g_derange``:

        D_n = sum_{k=0}^{n} (-1)^k * C(n,k) * (n-k)!

    Every term is shown (n is small, 2-6 at every call site), grouped a few
    per line so no single line grows unreadable, then the exact signed sum.
    """
    n = leaf["args"]["n"]
    value = leaf["value"]
    terms = []
    for k in range(n + 1):
        arg = n - k
        c = math.comb(n, k)
        f = math.factorial(arg)
        t = ((-1) ** k) * c * f
        terms.append((k, arg, c, f, t))
    lines = [f"rw: D_n=Σ_{{k=0}}^{{n}}({MINUS}1)^k\\binom{{n}}{{k}}(n{MINUS}k)!"]
    chunk_size = 4
    for start in range(0, len(terms), chunk_size):
        parts = []
        for k, arg, c, f, t in terms[start : start + chunk_size]:
            csign = MINUS if k % 2 else "+"
            parts.append(
                f"T{k}={csign}\\binom{{{num(n)}}}{{{num(k)}}}·{num(arg)}!"
                f"={csign}{num(c)}·{num(f)}={num(t)}"
            )
        lines.append("eval: " + "; ".join(parts))
    total_expr = num(terms[0][4]) + "".join(signed(t[4]) for t in terms[1:])
    lines.append(f"eval: D_n={total_expr}={num(value)}")
    return tuple(lines)


@renders("regular_edges", goal="|E|")
def _regular_edges(leaf: dict) -> tuple[str, ...]:
    """Edge count of a k-regular graph on V vertices. Mirrors ``_g_regular_edges``:

        valid iff 0<=k<=V-1 and V*k is even; then E = V*k/2, else no such graph.

    The reject branch ("none" in the builder) is rendered as the failing gate,
    not skipped and not asserted as a number.
    """
    v, k = leaf["args"]["v"], leaf["args"]["k"]
    value = leaf["value"]
    range_ok = 0 <= k <= v - 1
    prod = v * k
    parity_ok = prod % 2 == 0
    lines = [
        f"rw: 0≤k≤V{MINUS}1 ∧ V·k≡0(\\bmod 2) ⇒ E=V·k/2",
        f"eval: V{MINUS}1={num(v - 1)}, k={num(k)} ⇒ k∈[0,V{MINUS}1]: {'✓' if range_ok else '✗'}",
        f"eval: V·k={num(v)}·{num(k)}={num(prod)}, {num(prod)}\\bmod 2={num(prod % 2)}: "
        f"{'✓' if parity_ok else '✗'}",
    ]
    if range_ok and parity_ok:
        lines.append(f"eval: E={num(prod)}/2={num(value)}")
    else:
        lines.append(f"eval: ¬(k∈[0,V{MINUS}1] ∧ V·k≡0(\\bmod 2)) ⇒ ∄")
    return tuple(lines)


@renders("dec", goal="|E|")
def _dec(leaf: dict) -> tuple[str, ...]:
    """Edge count of a tree on v vertices. Mirrors the ``dec`` leaf: v-1."""
    v = leaf["args"]["v"]
    value = leaf["value"]
    return (
        f"rw: E=V{MINUS}1",
        f"eval: E={num(v)}{MINUS}1={num(value)}",
    )


@renders("handshake", goal="|E|")
def _handshake(leaf: dict) -> tuple[str, ...]:
    """Edge count from a degree sequence. Mirrors ``_g_handshake``:

        total = Σdeg; E = total/2 if total is even, else no such graph.
    """
    deg = leaf["args"]["deg"]
    value = leaf["value"]
    total = sum(deg)
    parity_ok = total % 2 == 0
    deg_sum_expr = "+".join(num(d) for d in deg)
    lines = [
        f"rw: Σdeg=2E ⇒ E=Σdeg/2, valid iff Σdeg≡0(\\bmod 2)",
        f"eval: Σdeg={deg_sum_expr}={num(total)}",
        f"eval: {num(total)}\\bmod 2={num(total % 2)}: {'✓' if parity_ok else '✗'}",
    ]
    if parity_ok:
        lines.append(f"eval: E={num(total)}/2={num(value)}")
    else:
        lines.append(f"eval: ¬(Σdeg≡0(\\bmod 2)) ⇒ ∄")
    return tuple(lines)


@renders("parity_partition", goal="(|even|,|odd|)")
def _parity_partition(leaf: dict) -> tuple[str, ...]:
    """Sizes of the even/odd color classes over [0,n). Mirrors ``_g_parity_partition``:

        evens = |{x in [0,n): x even}| = ⌈n/2⌉, odds = n - evens.
    """
    n = leaf["args"]["n"]
    value = leaf["value"]
    evens, odds = value[0], value[1]
    return (
        f"rw: {{0,…,n{MINUS}1}}, evens=⌈n/2⌉, odds=n{MINUS}evens",
        f"eval: ⌈{num(n)}/2⌉={num(evens)}",
        f"eval: odds={num(n)}{MINUS}{paren(evens)}={num(odds)}",
    )


@renders("burnside", goal="|X/G|")
def _burnside(leaf: dict) -> tuple[str, ...]:
    """Orbit count by Burnside's lemma. Mirrors ``_g_burnside``: Σfixed // order."""
    fixed = leaf["args"]["fixed"]
    order = leaf["args"]["order"]
    value = leaf["value"]
    total = sum(fixed)
    sum_expr = "+".join(num(x) for x in fixed)
    return (
        "rw: |X/G|=(1/|G|)Σ|Fix(g)|",
        f"eval: Σ|Fix(g)|={sum_expr}={num(total)}",
        f"eval: |X/G|={num(total)}/{num(order)}={num(value)}",
    )
