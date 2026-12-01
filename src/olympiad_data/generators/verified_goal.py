"""Stages 58-62 verified generator layer (genuine C3 assembly tier).

These generators keep the trace text canonical. Diversity lives in the sampled
raw givens (points, values, moduli), the question surface, and the case regimes.

Each problem carries an in-trace ``check: verified_goal data=b64:<json>`` payload
whose ``leaves`` list names one proof leaf per independently-recomputable
sub-result. The certification oracle
(``certification.oracles.verified_goal``) recomputes every leaf value from the
RAW givens (grounded in the visible question surface) using an INDEPENDENT
reimplementation, then binds the answer leaf to ``problem.answer``. It never
trusts a generator-asserted derived value — a wrong generator refutes itself.

Leaf stages (58.1-58.4/58.6/58.7, 59.1-59.4/59.6/59.7, 60.1-60.4/60.6/60.7,
61.1-61.5/61.7) emit ONE leaf and certify honestly at C2. Assembly stages
(58.5, 59.5, 60.5, 61.6, all of 62.x) emit >=2 load-bearing leaves in a valid
dependency DAG (leaf k+1 consumes leaf k) and certify at C3 only when every
leaf recomputes exactly. This is the honest-C3 bar (maintainer ruling 2026-07-19):
>=2 genuinely independently-recomputed load-bearing leaves + a valid DAG.

The generator-local arithmetic here (``_g_*``) is intentionally a SEPARATE
implementation from the oracle's ``_rg_*`` recompute table, so the two cannot
share a bug.
"""

from __future__ import annotations

import base64
import json
import math
import random
from dataclasses import dataclass
from typing import Callable, Optional

from olympiad_data.core.types import Domain
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.base import Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.verified_goal_leaf_steps import (
    render_leaf_goal, render_leaf_groups, render_leaf_route, render_leaves,
)

__all__: list[str] = []

_CASE_TYPES = ("standard", "zero", "one", "boundary", "wide", "reject")
# The four lanes whose whole point is a fixed value regime (``_scale``). They
# are unreachable from the training path (see the instance-width note below),
# so the widened draws are gated on NOT being one of these: an edge lane keeps
# the regime it was written to exercise.
_REGIME_CASES = frozenset({"zero", "one", "boundary", "wide"})
_CHECK_IDS = {
    58: "verified_geometry_exact",
    59: "verified_inequality_exact",
    60: "verified_fe_exact",
    61: "verified_combinatorics_exact",
    62: "verified_mixed_assembly_exact",
}
_DOMAIN_KEYS = {
    58: "geometry",
    59: "inequality",
    60: "functional_equation",
    61: "combinatorics",
    62: "mixed",
}


# --------------------------------------------------------------------------
# Generator-local exact arithmetic (independent from the oracle recompute)
# --------------------------------------------------------------------------


def _g_det(a, b, c) -> int:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _g_dist2(a, b) -> int:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _g_dot(u, v) -> int:
    return u[0] * v[0] + u[1] * v[1]


def _g_dot_diff(p, q, r) -> int:
    return (p[0] - r[0]) * (q[0] - r[0]) + (p[1] - r[1]) * (q[1] - r[1])


def _g_power(o, p, r) -> int:
    return _g_dist2(o, p) - r * r


def _g_midpoint(a, b) -> list[int]:
    return [(a[0] + b[0]) // 2, (a[1] + b[1]) // 2]


def _g_amgm_gap(x, y) -> int:
    return (x + y) ** 2 - 4 * x * y


def _g_cauchy_gap(a, b, c, d) -> int:
    return (a * d - b * c) ** 2


def _g_disc(a, b, c) -> int:
    return b * b - 4 * a * c


def _g_bounded_min(p, q, lo, hi) -> int:
    """min of x^2+px+q over the integers of [lo,hi], p even: complete the square, clamp the vertex."""
    c = -p // 2
    k = q - c * c
    x = min(max(c, lo), hi)
    return (x - c) ** 2 + k


def _g_derange(n) -> int:
    total = 0
    for k in range(n + 1):
        total += (-1) ** k * math.comb(n, k) * math.factorial(n - k)
    return total


def _g_catalan(n) -> int:
    return math.comb(2 * n, n) // (n + 1)


def _g_burnside(fixed, order) -> int:
    return sum(fixed) // order


# The groups of order 2-4 (all abelian), as their elements in the order a question lists them (identity first) and
# their subgroups as (element indices, index [G:H]). An abelian G acting on a transitive G-set G/H fixes all [G:H]
# points with every g in H and none with g outside H, so a G-set with c_H orbits of type G/H has
# |Fix(g)| = sum over H containing g of c_H [G:H] (W-GFIX58, 2026-11-06: 61.4 drew fixed-point lists that no action
# realizes on 250/400 draws; it now draws the action and reads the list off it).
_GROUP_SUBGROUPS: dict[str, tuple[tuple[frozenset, int], ...]] = {
    "Z2": ((frozenset({0}), 2), (frozenset({0, 1}), 1)),
    "Z3": ((frozenset({0}), 3), (frozenset({0, 1, 2}), 1)),
    "Z4": ((frozenset({0}), 4), (frozenset({0, 2}), 2), (frozenset({0, 1, 2, 3}), 1)),  # [e, g, g^2, g^3]
    "V4": ((frozenset({0}), 4), (frozenset({0, 1}), 2), (frozenset({0, 2}), 2), (frozenset({0, 3}), 2),
           (frozenset({0, 1, 2, 3}), 1)),  # [e, a, b, c]
}
_BURNSIDE_SET_MAX = 120  # |X| = |Fix(e)|, the old draw's upper bound


def _g_action_fixed(group: str, counts: dict) -> list[int]:
    """|Fix(g)| per element of the group, for a G-set with counts[i] orbits of the i-th subgroup's type."""
    subgroups = _GROUP_SUBGROUPS[group]
    order = max(len(members) for members, _ in subgroups)
    return [sum(counts[i] * index for i, (members, index) in enumerate(subgroups) if g in members)
            for g in range(order)]


def _g_regular_edges(v, k):
    if 0 <= k <= v - 1 and (v * k) % 2 == 0:
        return v * k // 2
    return "none"


def _g_handshake(deg):
    total = sum(deg)
    return total // 2 if total % 2 == 0 else "none"


def _g_graph_degrees(n: int, rng: random.Random) -> list[int]:
    """The degree sequence, in vertex order, of a random simple graph on n vertices (edge density drawn too)."""
    density = rng.random()
    deg = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < density:
                deg[i] += 1
                deg[j] += 1
    return deg


def _g_mod(v, m) -> int:
    return v % m


def _g_crt2(r1, m1, r2, m2) -> int:
    x = r1 % m1
    while x % m2 != r2 % m2:
        x += m1
    return x


def _g_affine_mod(x, a, b, n) -> int:
    return (a * x + b) % n


def _g_affine_fit(p0, p1) -> list[int]:
    a = (p1[1] - p0[1]) // (p1[0] - p0[0])
    b = p0[1] - a * p0[0]
    return [a, b]


def _g_parity_partition(n) -> list[int]:
    evens = len([x for x in range(n) if x % 2 == 0])
    odds = n - evens
    return [evens, odds]


def _g_table_compose2(table, x0) -> int:
    d = {k: v for k, v in table}
    return d[d[x0]]


def _g_isqrt_exact(v) -> int:
    r = math.isqrt(v)
    return r


# --------------------------------------------------------------------------
# Leaf helpers
# --------------------------------------------------------------------------


def _leaf(lid: str, op: str, value, **args) -> dict:
    return {"id": lid, "op": op, "args": args, "value": value}


def _ref(lid: str) -> dict:
    return {"$ref": lid}


def _ans(value) -> str:
    if isinstance(value, list):
        return ",".join(str(int(x)) for x in value)
    return str(value)


# --------------------------------------------------------------------------
# Per-domain builders
# --------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class _Built:
    surface: str
    task: str
    answer: str
    leaves: tuple[dict, ...]
    answer_leaf: str
    domain_key: str
    domain_payload: dict


def _scale(case: str, rng: random.Random, pool=(2, 3, 5, 7)) -> int:
    return {"zero": 0, "one": 1, "boundary": 9, "wide": 12}.get(case, rng.choice(pool))


# --------------------------------------------------------------------------
# Instance width (D-12 canned-instance repair, 2026-08-01)
# --------------------------------------------------------------------------
#
# ``scripts/audit_canned_instances.py`` keys on the payload ``surface``, which
# is exactly the tuple of raw givens each builder draws. The pool size of a
# stage is therefore the product of its draw ranges and nothing else -- the
# question spinning above it is invisible to the measurement, by design.
# Twenty-three of these generators replayed a saturated fixed pool (61.1 had
# FIVE instances; 62.3 five; 59.2 twenty-eight) because the draw ranges were
# written for a hand-checked smoke test and never widened.
#
# Three rules govern every widening below, and each has already been violated
# once in this band's history:
#
# 1. **Widen the raw givens, never the phrasing.** A wider frame bank moves no
#    number here.
# 2. **Every literal in a leaf's ``args`` must appear in the surface** --
#    ``certification.oracles.verified_goal._recompute_verified_goal`` refuses
#    any integer that is not in ``_surface_ints(surface) | {0,1,2}``. A widened
#    parameter that is not printed refutes the stage instead of certifying it.
# 3. **Token budget before pool size.** Truncation is right-side, so an
#    over-budget draw loses ``<|A|>``. Where the ceiling binds (61.1/61.5/62.7)
#    the range is capped by exhaustive measurement and the residual pool is
#    recorded as a bound, not padded with instances that would not fit.
#
# The case lanes (`zero`/`one`/`boundary`/`wide`/`reject`) are reachable only
# by passing ``problem_type`` explicitly, which the training path never does
# (``curriculum/sampler.py:347``, ``datasets/shard_manager.py:952``/``1079``
# all call ``generate(difficulty=...)``). Every shipped sample is the
# ``standard`` lane, so that lane is what the widening targets; the edge lanes
# keep their regime-defining values.

# Coprime (m1, m2) pairs for the band-62 CRT stages. ``m2`` is capped at 4
# because ``verified_goal_leaf_steps_mixed._crt2`` renders ONE line per
# candidate x = r1, r1+m1, ... and the search runs at most m2 steps: raising m2
# buys instances at ~20 tokens each in a band that has <60 tokens of headroom.
# m1 is free -- it changes the size of x, not the number of lines.
_CRT_MODULI: tuple[tuple[int, int], ...] = tuple(
    (m1, m2)
    for m1 in (5, 7, 11, 13, 17, 19, 23, 25, 29, 31)
    for m2 in (3, 4)
    if math.gcd(m1, m2) == 1
)

# 61.1/61.7 and 61.5 are ONE-PARAMETER stages: the surface is `n=<k>` and
# nothing else, so their instance space is exactly the admissible range of n.
# Both ranges are pinned by the 512-token ceiling, not by taste, and both were
# measured exhaustively through the real spin+format+tokenizer path
# (`tests/generators/test_verified_goal_instance_space.py` re-measures them):
#
#   D_n  (verified_goal_leaf_steps_comb._derangement renders every one of the
#         n+1 inclusion-exclusion terms, ~45 tokens per additional n)
#     n     2    3    4    5    6    7    8    9
#     tok 274  301  338  380  413  457  509  565   <- 9 is over the ceiling
#
#   C_n  (three lines; only the digit count grows)
#     n=20 -> 265 tok, n=39 -> 317 tok. Cheap in tokens, but the renderer
#     ASSERTS \binom{2n}{n} without deriving it, so a large n buys instances by
#     making that magic jump wider. Capped at 18 (9-digit answer) instead.
#
# So 61.1/61.7 top out at SEVEN instances and 61.5 at eighteen. Widening them
# further needs a change this file cannot make: a `derangement` renderer built
# on the recurrence D_n=(n-1)(D_{n-1}+D_{n-2}) with the two predecessors given
# would be O(1) lines instead of O(n) and would lift the cap by an order of
# magnitude -- but that is `verified_goal_leaf_steps_comb.py`, plus a matching
# `_rg_*` recompute. Recorded here rather than papered over with item labels
# or restatements, which would multiply the QUESTION count while leaving the
# same seven problems underneath.
_DERANGEMENT_N = (2, 8)
_CATALAN_N = (1, 18)

# The two-leaf `catalan -> mod m` stages (61.6, 62.4) drew n in [2,6] x m in
# [2,9] = 40 instances. Their measured worst is 447 tokens at the far corner
# (n=12, m=900), so the whole rectangle fits. `m <= C_n` is the load-bearing
# constraint: a modulus above C_n makes the reduction a NO-OP (x = C_n
# unconditionally), which is what collapsed the answer distribution of 62.7
# and 62.2.3 before -- the instances would count as distinct while teaching a
# constant second leaf.
_CATALAN_MOD_N = (2, 12)
_CATALAN_MOD_M = 500

# 62.7 (catalan -> mod -> square) is the one stage in this file where the
# 512-token ceiling, not the mathematics, sets the pool size. Three leaves plus
# the 18-line assembly certificate cost ~480 tokens before any instance digit
# is printed, leaving room for about sixteen digits of rendered value across
# the whole trace.
#
# Measured exhaustively -- every admissible (n,m) pair x 48 question frames
# through the real spin+format+tokenizer path -- the token count is an almost
# exact affine function of that digit total, and the whole spread for a FIXED
# instance is 5 tokens (300 spins of (6,123) span 506-511), so this is a bound
# and not a lucky sample:
#
#     budget  pool  worst tokens
#         12    34          497
#         13    45          500
#         14    57          503
#         15    97          508   <- chosen
#         16   128          511   1 token of headroom; rejected
#
# 15 nearly triples the pool against the 30-instance rectangle it replaces and
# still leaves more margin than the 1 token a 16-digit budget would. The
# ceiling is what caps this stage, so the pool is a measurement of the ceiling:
# 62.7 is EXPECTED to stay flagged by scripts/audit_canned_instances.py.
_MIXED_TRIPLE_DIGIT_BUDGET = 15


def _catalan_mod_pairs(n_range: tuple[int, int], m_cap: int) -> tuple[tuple[int, int], ...]:
    """(n, m) pairs whose modulus actually reduces C_n."""
    return tuple(
        (n, m)
        for n in range(n_range[0], n_range[1] + 1)
        for m in range(2, min(_g_catalan(n), m_cap) + 1)
    )


def _catalan_mod_instance(rng: random.Random, n_range, m_cap) -> tuple[int, int]:
    """Draw n, then m in [2, min(C_n, cap)] -- uniform over n, not over pairs.

    Drawing uniformly over the PAIRS would put 90% of the mass on the largest n
    (C_12 has 500 admissible moduli against C_3's four), which is a fine way to
    widen a pool and a bad way to teach: the small-n instances the model needs
    to see the reduction on would nearly vanish.
    """
    n = rng.randint(*n_range)
    return n, rng.randint(2, min(_g_catalan(n), m_cap))


def _mixed_triple_digits(n: int, m: int) -> int:
    """Decimal digits rendered by the 62.7 chain for (n, m).

    Mirrors what the three renderers print: `\\binom{2n}{n}` and C_n
    (`..._comb._catalan`), m, q and m*q (`..._leaf_steps._mod`), x and x^2
    (`..._mixed._square`).
    """
    comb = math.comb(2 * n, n)
    count = comb // (n + 1)
    x = count % m
    q = (count - x) // m
    return sum(len(str(v)) for v in (comb, count, m, q, m * q, x, x * x))


def _mixed_triple_grid() -> tuple[tuple[int, int], ...]:
    return tuple(
        (n, m)
        for n in range(3, 13)
        for m in range(2, _g_catalan(n) + 1)
        if _mixed_triple_digits(n, m) <= _MIXED_TRIPLE_DIGIT_BUDGET
    )


_MIXED_TRIPLE_GRID = _mixed_triple_grid()

# Primitive Pythagorean legs for 62.3, whose answer is an EXACT integer square
# root: |AB|^2 must be a perfect square or the ``isqrt`` recompute refuses.
# Hypotenuse capped at 29 so that the scaled squared distance stays 5 digits.
_PYTHAGOREAN_LEGS: tuple[tuple[int, int], ...] = (
    (3, 4),
    (5, 12),
    (8, 15),
    (7, 24),
    (20, 21),
)


def _geometry(stage: str, title: str, case: str, rng: random.Random) -> _Built:
    s = _scale(case, rng)
    if stage in {"58.1", "58.2.1", "58.6"}:
        a = [rng.randint(-4, 4), rng.randint(-4, 4)]
        b = [a[0] + (s + 1), a[1] + rng.randint(1, 4)]
        c = [a[0] + 2 * (s + 1) + (1 if case == "reject" else 0), a[1] + rng.randint(-4, 4)]
        det = _g_det(a, b, c)
        surface = f"A=({a[0]},{a[1]}), B=({b[0]},{b[1]}), C=({c[0]},{c[1]})"
        leaves = (_leaf("L1", "det", det, a=a, b=b, c=c),)
        return _Built(surface, "collinearity determinant of (A,B,C)", _ans(det), leaves, "L1", "geometry", {"kind": title})
    if stage in {"58.2", "58.2.3", "58.2.4", "58.7"}:
        cx = [rng.randint(-4, 4), rng.randint(-4, 4)]
        p = [cx[0] + (s + 1), cx[1] + rng.randint(-4, 4)]
        q = [cx[0] + rng.randint(-4, 4), cx[1] + (s + 1)]
        val = _g_dot_diff(p, q, cx)
        surface = f"P=({p[0]},{p[1]}), Q=({q[0]},{q[1]}), R=({cx[0]},{cx[1]})"
        leaves = (_leaf("L1", "dot_diff", val, p=p, q=q, r=cx),)
        return _Built(surface, "inner product of (P-R) and (Q-R)", _ans(val), leaves, "L1", "geometry", {"kind": title})
    if stage in {"58.2.2", "58.3"}:
        o = [rng.randint(-3, 3), rng.randint(-3, 3)]
        r = max(2, abs(s) + 2)
        off = (r + rng.randint(1, 4)) if case != "reject" else max(1, r - 1)
        p = [o[0] + off, o[1]]
        val = _g_power(o, p, r)
        surface = f"O=({o[0]},{o[1]}), P=({p[0]},{p[1]}), r={r}"
        leaves = (_leaf("L1", "power", val, o=o, p=p, r=r),)
        return _Built(surface, "power of P w.r.t. the circle (O,r)", _ans(val), leaves, "L1", "geometry", {"kind": title})
    if stage == "58.4":
        a = [2 * rng.randint(-4, 4), 2 * rng.randint(-4, 4)]
        b = [2 * rng.randint(-4, 4) + (1 if case == "reject" else 0) * 0, 2 * rng.randint(-4, 4)]
        b[0] += (a[0] % 2)  # keep parity so midpoint is integral even after reject nudge
        mid = _g_midpoint(a, b)
        surface = f"A=({a[0]},{a[1]}), B=({b[0]},{b[1]})"
        leaves = (_leaf("L1", "midpoint", mid, a=a, b=b),)
        return _Built(surface, "midpoint of segment AB", _ans(mid), leaves, "L1", "geometry", {"kind": title})
    # 58.5 assembly: midpoint -> squared distance from origin
    a = [2 * rng.randint(-4, 4), 2 * rng.randint(-4, 4)]
    b = [a[0] % 2 + 2 * rng.randint(-4, 4), 2 * rng.randint(-4, 4)]
    o = [0, 0]
    mid = _g_midpoint(a, b)
    d2 = _g_dist2(o, mid)
    surface = f"A=({a[0]},{a[1]}), B=({b[0]},{b[1]}), O=(0,0)"
    leaves = (
        _leaf("L1", "midpoint", mid, a=a, b=b),
        _leaf("L2", "dist2", d2, a=o, b=_ref("L1")),
    )
    return _Built(surface, "|OM|^2 where M is the midpoint of AB", _ans(d2), leaves, "L2", "geometry", {"kind": title})


def _inequality(stage: str, title: str, case: str, rng: random.Random) -> _Built:
    s = _scale(case, rng)
    if stage in {"59.1"}:
        # Was m in {3,4,6,8} x a in [1,6] x (b-a) in [1,6] = 144 instances, and
        # m was POSITIVE on every shipped draw -- a "sign legality" stage that
        # never showed the negative sign. The sign is printed in the surface, so
        # drawing it widens the instance space without hiding a branch.
        magnitude = rng.randint(2, 40)
        negative = case in {"one", "boundary", "reject"} or rng.random() < 0.5
        m = -magnitude if negative else magnitude
        left = rng.randint(1, 40)
        right = left + rng.randint(1, 40)
        prod = m * (right - left)
        surface = f"a={left}, b={right}, m={m}"
        leaves = (_leaf("L1", "sign_legal", prod, m=m, a=left, b=right),)
        return _Built(surface, "m*(b-a) sign-legality product", _ans(prod), leaves, "L1", "inequality", {"kind": title})
    if stage in {"59.2", "59.2.1", "59.2.3", "59.6"}:
        # Was x in {2,3,5,7} x (y-x) in [0,6] = 28 instances (20 on 59.2.3).
        # The equality witness (y=x, gap 0) is the skill 59.2.1 exists to show,
        # so it keeps an explicit 15% weight rather than the 1/41 a flat draw
        # over the widened gap range would leave it.
        x = max(1, s) if case in _REGIME_CASES else rng.randint(1, 40)
        if stage == "59.2.3" or case == "reject":
            y = x + rng.randint(1, 40)  # forced strict inequality lane
        elif rng.random() < 0.15:
            y = x  # equality witness
        else:
            y = x + rng.randint(1, 40)
        gap = _g_amgm_gap(x, y)
        surface = f"x={x}, y={y}"
        leaves = (_leaf("L1", "amgm_gap", gap, x=x, y=y),)
        return _Built(surface, "AM-GM gap (x+y)^2-4xy", _ans(gap), leaves, "L1", "inequality", {"kind": title})
    if stage == "59.2.2":
        a, b, c, d = (rng.randint(1, 6), rng.randint(1, 6), rng.randint(1, 6), rng.randint(1, 6))
        gap = _g_cauchy_gap(a, b, c, d)
        surface = f"u=({a},{b}), v=({c},{d})"
        leaves = (_leaf("L1", "cauchy_gap", gap, a=a, b=b, c=c, d=d),)
        return _Built(surface, "Cauchy-Schwarz gap (ad-bc)^2", _ans(gap), leaves, "L1", "inequality", {"kind": title})
    if stage == "59.2.4":
        a = rng.randint(1, 5)
        b = rng.randint(-6, 6)
        c = rng.randint(-5, 5)
        disc = _g_disc(a, b, c)
        surface = f"a={a}, b={b}, c={c}"
        leaves = (_leaf("L1", "disc", disc, a=a, b=b, c=c),)
        return _Built(surface, "discriminant b^2-4ac", _ans(disc), leaves, "L1", "inequality", {"kind": title})
    if stage == "59.3":
        vals = [rng.randint(0, 6), rng.randint(1, 6), rng.randint(1, 6)]
        total = sum(vals)
        surface = f"values=[{vals[0]},{vals[1]},{vals[2]}]"
        leaves = (_leaf("L1", "sum_list", total, vals=vals),)
        return _Built(surface, "sum of the value list", _ans(total), leaves, "L1", "inequality", {"kind": title})
    if stage == "59.4":
        # W-GFIX58 (2026-11-06): the question wrote f in vertex form (x-c)^2+k and stated k, so the minimum was the
        # stated k whenever the vertex c lay in [lo,hi] (328/400 draws). f is now written expanded, x^2+px+q with p
        # even, so the vertex and its value are derived (c=-p/2, k=q-c^2) before the clamp. c=0 is not drawn: it
        # leaves f=x^2+q, whose minimum on an interval around 0 is the stated q. The interval is drawn around c so
        # all three clamp cases occur (vertex left of, inside, right of [lo,hi]); `reject` keeps c left of it.
        c = rng.choice([v for v in range(-6, 7) if v != 0])
        k = rng.randint(-25, 25)
        p, q = -2 * c, k + c * c
        lo = c + rng.randint(-5, 3) if case != "reject" else c + rng.randint(1, 3)
        hi = lo + rng.randint(2, 6)
        mn = _g_bounded_min(p, q, lo, hi)
        poly = f"x^2{p:+d}x" + (f"{q:+d}" if q else "")
        surface = f"f(x)={poly} on [{lo},{hi}]"
        leaves = (_leaf("L1", "bounded_min", mn, p=p, q=q, lo=lo, hi=hi),)
        return _Built(surface, "integer minimum", _ans(mn), leaves, "L1", "inequality", {"kind": title})
    if stage == "59.7":
        vals = [rng.randint(1, 6), rng.randint(1, 6), rng.randint(1, 6)]
        total = sum(vals)
        surface = f"values=[{vals[0]},{vals[1]},{vals[2]}]"
        leaves = (_leaf("L1", "sum_list", total, vals=vals),)
        return _Built(surface, "sum of the value list", _ans(total), leaves, "L1", "inequality", {"kind": title})
    # 59.5 assembly: AM-GM gap -> scaled by k
    # Was x in {2,3,5,7} x (y-x) in [1,6] x k in [2,5] = 96 instances.
    x = max(1, s) if case in _REGIME_CASES else rng.randint(1, 40)
    y = x + rng.randint(1, 40)
    k = rng.randint(2, 20)
    gap = _g_amgm_gap(x, y)
    scaled = gap * k
    surface = f"x={x}, y={y}, k={k}"
    leaves = (
        _leaf("L1", "amgm_gap", gap, x=x, y=y),
        _leaf("L2", "mul", scaled, x=_ref("L1"), y=k),
    )
    return _Built(surface, "k times the AM-GM gap", _ans(scaled), leaves, "L2", "inequality", {"kind": title})


def _fe(stage: str, title: str, case: str, rng: random.Random) -> _Built:
    s = _scale(case, rng)
    n = max(3, abs(s) + 3)
    a = rng.randint(1, n - 1)
    b = rng.randint(0, n - 1)
    if stage in {"60.1", "60.2.4", "60.6", "60.7"}:
        x0 = rng.randint(0, n - 1)
        val = _g_affine_mod(x0, a, b, n)
        surface = f"f(x)=({a}x+{b}) mod {n}, x0={x0}"
        leaves = (_leaf("L1", "affine_mod", val, x=x0, a=a, b=b, n=n),)
        return _Built(surface, "f(x0)", _ans(val), leaves, "L1", "functional_equation", {"kind": title})
    if stage in {"60.2", "60.2.3"}:
        x0 = rng.randint(0, n - 1)
        inner = _g_affine_mod(x0, a, b, n)
        val = _g_affine_mod(inner, a, b, n)
        surface = f"f(x)=({a}x+{b}) mod {n}, x0={x0}"
        leaves = (_leaf("L1", "affine_compose2", val, x=x0, a=a, b=b, n=n),)
        return _Built(surface, "f(f(x0))", _ans(val), leaves, "L1", "functional_equation", {"kind": title})
    if stage == "60.2.1":
        # W-GFIX58 (2026-11-06): b was drawn below n, so f(0) = b mod n = b was the stated constant on 400/400
        # draws. b is now drawn in [n, 5n-1], so f(0) is the reduction of b mod n the trace derives.
        b += n * rng.randint(1, 4)
        val = _g_affine_mod(0, a, b, n)
        surface = f"f(x)=({a}x+{b}) mod {n}, x0=0"
        leaves = (_leaf("L1", "affine_mod", val, x=0, a=a, b=b, n=n),)
        return _Built(surface, "f(0)", _ans(val), leaves, "L1", "functional_equation", {"kind": title})
    if stage == "60.2.2":
        # W-GFIX58 (2026-11-06): for an odd f, f(-k)+f(0) = -f(k), so the answer was the stated f(k) with its sign
        # flipped on 400/400 draws. The odd function is now g(x)=f(x)-c with c != 0: g(0)=0 gives f(0)=c, and
        # g(-k)=-g(k) gives f(-k)=2c-f(k), so the answer 3c-f(k) is derived from both givens.
        c = rng.choice([w for w in range(-6, 7) if w != 0])
        k = rng.randint(1, 8)
        v = rng.randint(-8, 8)
        val = 3 * c - v
        surface = f"c={c}, k={k}, f(k)={v}"
        leaves = (_leaf("L1", "odd_transport", val, c=c, k=k, v=v),)
        return _Built(surface, "f(-k)+f(0) where f(x)-c is odd", _ans(val), leaves, "L1", "functional_equation", {"kind": title})
    if stage == "60.3":
        perm = list(range(n))
        rng.shuffle(perm)
        table = [[i, perm[i]] for i in range(n)]
        x0 = rng.randint(0, n - 1)
        val = _g_table_compose2([(k, v) for k, v in table], x0)
        flat = "{" + ",".join(f"{k}:{v}" for k, v in table) + "}"
        surface = f"f={flat}, x0={x0}"
        leaves = (_leaf("L1", "table_compose2", val, table=table, x0=x0),)
        return _Built(surface, "f(f(x0)) on the finite table", _ans(val), leaves, "L1", "functional_equation", {"kind": title})
    if stage == "60.4":
        # W-GFIX58 (2026-11-06): the first point was always x=0, so the answer's b was the stated f(0) on 400/400
        # draws. Both points now avoid 0, so b = y0 - a*x0 is derived. The model f(x)=ax+b moves into the data, so
        # the question states it once beside the two values.
        slope = rng.choice([w for w in range(-5, 6) if w != 0])
        inter = rng.randint(-9, 9)
        x0 = rng.choice([w for w in range(-5, 6) if w != 0])
        x1 = rng.choice([w for w in range(x0 + 1, x0 + 5) if w != 0])
        p0 = [x0, slope * x0 + inter]
        p1 = [x1, slope * x1 + inter]
        fit = _g_affine_fit(p0, p1)
        surface = f"f(x)=ax+b, f({p0[0]})={p0[1]}, f({p1[0]})={p1[1]}"
        leaves = (_leaf("L1", "affine_fit", fit, p0=p0, p1=p1),)
        return _Built(surface, "a,b", _ans(fit), leaves, "L1", "functional_equation", {"kind": title})
    # 60.5 assembly: two composed affine substitutions f(f(x0))
    x0 = rng.randint(0, n - 1)
    inner = _g_affine_mod(x0, a, b, n)
    outer = _g_affine_mod(inner, a, b, n)
    surface = f"f(x)=({a}x+{b}) mod {n}, x0={x0}"
    leaves = (
        _leaf("L1", "affine_mod", inner, x=x0, a=a, b=b, n=n),
        _leaf("L2", "affine_mod", outer, x=_ref("L1"), a=a, b=b, n=n),
    )
    return _Built(surface, "f(f(x0)) via two cited substitutions", _ans(outer), leaves, "L2", "functional_equation", {"kind": title})


def _combinatorics(stage: str, title: str, case: str, rng: random.Random) -> _Built:
    s = _scale(case, rng)
    if stage == "61.1":
        n = rng.randint(*_DERANGEMENT_N)
        count = _g_derange(n)
        surface = f"n={n}"
        leaves = (_leaf("L1", "derangement", count, n=n),)
        return _Built(surface, "number of derangements of n items", _ans(count), leaves, "L1", "combinatorics", {"kind": title})
    if stage in {"61.2", "61.2.1"}:
        # Was V in [3,8] -> 33 (V,k) pairs. E=V*k/2 stays 4 digits at V=60, so
        # the whole feasible triangle 3<=V<=60, 0<=k<=V-1 fits the budget.
        v = rng.randint(3, 60)
        k = rng.randint(0, v - 1) if case != "reject" else v
        edges = _g_regular_edges(v, k)
        surface = f"V={v}, k={k}"
        leaves = (_leaf("L1", "regular_edges", edges, v=v, k=k),)
        return _Built(surface, "edge count of a k-regular graph on V vertices", _ans(edges), leaves, "L1", "combinatorics", {"kind": title})
    if stage == "61.2.2":
        # Was [2,6]x[2,6] = 25 instances.
        left = rng.randint(2, 60)
        right = rng.randint(2, 60)
        edges = left * right
        surface = f"left={left}, right={right}"
        leaves = (_leaf("L1", "mul", edges, x=left, y=right),)
        return _Built(surface, "maximum edges of a complete bipartite graph", _ans(edges), leaves, "L1", "combinatorics", {"kind": title})
    if stage == "61.2.3":
        # Was v in [2,10] = 9 instances. A tree on v vertices has v-1 edges for
        # every v>=1, so the range is bounded only by the rendered width.
        v = rng.randint(2, 999)
        edges = v - 1
        surface = f"vertices={v}"
        leaves = (_leaf("L1", "dec", edges, v=v),)
        return _Built(surface, "edge count of a tree on v vertices", _ans(edges), leaves, "L1", "combinatorics", {"kind": title})
    if stage == "61.2.4":
        # W-GFIX58 (2026-11-06): the degrees were drawn independently, and only 68/400 even-sum draws were
        # graphical (Erdos-Gallai), so the answer counted the edges of no graph on 281/400 draws. A sequence is now
        # either the degree sequence of a drawn simple graph (its edge count is the answer) or an odd-sum sequence
        # (no graph at all, by the handshake parity the trace checks: answer `none`), so every count is of a graph.
        n = rng.randint(4, 7)
        if case == "reject" or rng.random() < 0.15:
            deg = [rng.randint(0, n - 1) for _ in range(n)]
            if sum(deg) % 2 == 0:
                idx = rng.randrange(n)
                deg[idx] += 1 if deg[idx] < n - 1 else -1
        else:
            deg = _g_graph_degrees(n, rng)
        res = _g_handshake(deg)
        surface = "deg=[" + ",".join(str(x) for x in deg) + "]"
        leaves = (_leaf("L1", "handshake", res, deg=deg),)
        return _Built(surface, "edge count from the degree sequence", _ans(res), leaves, "L1", "combinatorics", {"kind": title})
    if stage == "61.3":
        # Was n in [3,9] = 7 instances. The trace is three lines of 1-3 digit
        # arithmetic at any n, so the range costs nothing.
        n = rng.randint(3, 600)
        sizes = _g_parity_partition(n)
        surface = f"n={n}"
        leaves = (_leaf("L1", "parity_partition", sizes, n=n),)
        # W-GFIX58 (2026-11-06): the question did not say which n integers are colored; 0..n-1 and 1..n swap the
        # two sizes on the odd-n draws (206/400). It now names the set the trace counts.
        return _Built(surface, "sizes of the even/odd color classes of {0,...,n-1}", _ans(sizes), leaves, "L1", "combinatorics", {"kind": title})
    if stage == "61.4":
        # Was fix_e in [4,20] with a same-parity fix_g = 106 instances, and the
        # group order was FIXED at 2 (it never appeared in the surface at all --
        # 2 is grounding-free, so the oracle accepted it unprinted). Burnside is
        # a sum over the whole group, so |G| is a real instance dimension: it is
        # now drawn AND printed, and the fixed-point counts are drawn for every
        # group element.
        order = 2 if case in _REGIME_CASES else rng.randint(2, 4)
        # W-GFIX58 (2026-11-06): the counts were drawn independently, and on 250/400 draws no action of a group of
        # the stated order had them (order 3 needs |Fix(g)| = |Fix(g^2)|). The action is now drawn -- the group
        # (Z4 or V4 at order 4), then the number of orbits of each type G/H with at least one free orbit -- and the
        # list is read off it, identity first; so the orbit count is a count of real orbits.
        group = {2: "Z2", 3: "Z3"}.get(order) or rng.choice(("Z4", "V4"))
        subgroups = _GROUP_SUBGROUPS[group]
        counts = [0] * len(subgroups)
        for i, (members, index) in enumerate(subgroups):
            if 1 < len(members):
                counts[i] = rng.randint(0, 12)
        room = _BURNSIDE_SET_MAX - sum(counts[i] * index for i, (_, index) in enumerate(subgroups))
        counts[0] = rng.randint(1, max(1, room // order))  # free orbits: subgroups[0] is {e}
        fixed = _g_action_fixed(group, counts)
        orbits = _g_burnside(fixed, order)
        assert orbits == sum(counts), (group, counts, fixed)
        surface = "fix=[" + ",".join(str(x) for x in fixed) + f"], |G|={order}"
        leaves = (_leaf("L1", "burnside", orbits, fixed=list(fixed), order=order),)
        return _Built(surface, "orbit count by Burnside", _ans(orbits), leaves, "L1", "combinatorics", {"kind": title})
    if stage in {"61.5"}:
        n = rng.randint(*_CATALAN_N)
        count = _g_catalan(n)
        surface = f"n={n}"
        leaves = (_leaf("L1", "catalan", count, n=n),)
        return _Built(surface, "the n-th Catalan number", _ans(count), leaves, "L1", "combinatorics", {"kind": title})
    if stage == "61.7":
        n = rng.randint(*_DERANGEMENT_N)
        count = _g_derange(n)
        surface = f"n={n}"
        leaves = (_leaf("L1", "derangement", count, n=n),)
        return _Built(surface, "number of derangements of n items", _ans(count), leaves, "L1", "combinatorics", {"kind": title})
    # 61.6 assembly: catalan -> reduce mod m
    n, m = _catalan_mod_instance(rng, _CATALAN_MOD_N, _CATALAN_MOD_M)
    count = _g_catalan(n)
    res = _g_mod(count, m)
    surface = f"n={n}, m={m}"
    leaves = (
        _leaf("L1", "catalan", count, n=n),
        _leaf("L2", "mod", res, v=_ref("L1"), m=m),
    )
    return _Built(surface, "the n-th Catalan number reduced mod m", _ans(res), leaves, "L2", "combinatorics", {"kind": title})


def _mixed(stage: str, title: str, case: str, rng: random.Random) -> _Built:
    s = _scale(case, rng)
    if stage == "62.1":
        # Was k in [2,6] x root in [1,6] = 30 instances.
        k = rng.randint(2, 40)
        root = rng.randint(1, 40)
        c = k * root
        sq = root * root
        surface = f"{k}x={c}"
        leaves = (
            _leaf("L1", "divide", root, c=c, k=k),
            _leaf("L2", "square", sq, x=_ref("L1")),
        )
        return _Built(surface, "square of the root of kx=c", _ans(sq), leaves, "L2", "mixed", {"kind": title})
    if stage in {"62.2", "62.2.4"}:
        # Was (r1,m1,r2,m2) in [0,4] x {5,7} x [0,2] x {3,4} = 60 instances,
        # with the residues drawn from a range that did not depend on the
        # modulus (r1=4 with m1=5 was reachable, r1=4 with m1=7 too, so the
        # residue never exercised the top of the larger modulus).
        m1, m2 = rng.choice(_CRT_MODULI)
        r1, r2 = rng.randrange(m1), rng.randrange(m2)
        x = _g_crt2(r1, m1, r2, m2)
        if stage == "62.2":
            # The target modulus was FIXED at 4, so the answer lived in
            # {0,1,2,3} on every draw (measured: 4 distinct answers over 400).
            # It is drawn now, and printed, so it is still fully disclosed.
            # [2,30] rather than [2,9]: a one-digit answer drawn from a
            # question full of one-digit residues is a substring of its own
            # question ~66% of the time, which is what a leak scan reports.
            # Two-digit targets break the coincidence without changing the
            # work. A target above x leaves the reduction a no-op, which is
            # harmless HERE (unlike 62.7) because x still varies per instance.
            target = 4 if case in _REGIME_CASES else rng.randint(2, 30)
            res = _g_mod(x, target)
            surface = f"x≡{r1} (mod {m1}), x≡{r2} (mod {m2}), target mod {target}"
            leaves = (
                _leaf("L1", "crt2", x, r1=r1, m1=m1, r2=r2, m2=m2),
                _leaf("L2", "mod", res, v=_ref("L1"), m=target),
            )
            return _Built(surface, f"x mod {target} for the CRT solution", _ans(res), leaves, "L2", "mixed", {"kind": title})
        k = rng.randint(2, 20)
        res = x * k
        surface = f"x≡{r1} (mod {m1}), x≡{r2} (mod {m2}), k={k}"
        leaves = (
            _leaf("L1", "crt2", x, r1=r1, m1=m1, r2=r2, m2=m2),
            _leaf("L2", "mul", res, x=_ref("L1"), y=k),
        )
        # W-GFIX58 (2026-11-06): "the CRT solution" named no member of the class mod m1*m2; the trace takes the
        # least non-negative one, and the question now says so (62.2, a deprecated parent, keeps its words).
        return _Built(surface, "k times the least non-negative CRT solution", _ans(res), leaves, "L2", "mixed", {"kind": title})
    if stage == "62.2.1":
        # Was m1=5, m2=3 FIXED: 15 instances, and the only congruence system
        # this stage ever posed.
        m1, m2 = rng.choice(_CRT_MODULI)
        r1, r2 = rng.randrange(m1), rng.randrange(m2)
        x = _g_crt2(r1, m1, r2, m2)
        sq = x * x
        surface = f"x≡{r1} (mod {m1}), x≡{r2} (mod {m2})"
        leaves = (
            _leaf("L1", "crt2", x, r1=r1, m1=m1, r2=r2, m2=m2),
            _leaf("L2", "square", sq, x=_ref("L1")),
        )
        # W-GFIX58 (2026-11-06): the question names the member the trace squares (see 62.2.4).
        return _Built(surface, "square of the least non-negative CRT solution", _ans(sq), leaves, "L2", "mixed", {"kind": title})
    if stage == "62.2.2":
        av = rng.randint(5, 40)
        m = rng.randint(3, 9)
        r = _g_mod(av, m)
        sq = r * r
        surface = f"a={av}, m={m}"
        leaves = (
            _leaf("L1", "mod", r, v=av, m=m),
            _leaf("L2", "square", sq, x=_ref("L1")),
        )
        return _Built(surface, "square of a mod m", _ans(sq), leaves, "L2", "mixed", {"kind": title})
    if stage == "62.2.3":
        # m in [4,7] (was [2,5]): small moduli forced r into {0,1}, and
        # catalan(0)=catalan(1)=1, collapsing 63% of answers onto '1'. Wider
        # moduli spread r -> answer varies (answer-label collapse fix).
        #
        # D-12 (2026-08-01): a in [5,40] x m in [4,7] was 144 instances, and
        # the C_0=C_1=1 collapse was only half-fixed -- r still landed in {0,1}
        # on 2/m of draws, which measured as a 40% modal answer. The residue is
        # now the drawn quantity (>=2) and `a` is reconstructed from it, so `a`
        # ranges over ~500 values, every residue is a working one, and the
        # question still states nothing but a and m.
        m = rng.randint(6, 12)
        r = rng.randint(2, m - 1)
        av = r + m * rng.randint(1, 40)
        count = _g_catalan(r)
        surface = f"a={av}, m={m}"
        leaves = (
            _leaf("L1", "mod", r, v=av, m=m),
            _leaf("L2", "catalan", count, n=_ref("L1")),
        )
        return _Built(surface, "the (a mod m)-th Catalan number", _ans(count), leaves, "L2", "mixed", {"kind": title})
    if stage == "62.3":
        # Was A=(0,0) and B=(3k,4k) for k in [1,5]: FIVE instances, one
        # Pythagorean triple, one quadrant, the origin every time. |AB|^2 has to
        # be a perfect square for the `isqrt` leaf to recompute, which is the
        # real constraint -- and it admits every primitive triple, every scale,
        # every reflection and every translation, not one ray out of the origin.
        leg_x, leg_y = rng.choice(_PYTHAGOREAN_LEGS)
        if rng.random() < 0.5:
            leg_x, leg_y = leg_y, leg_x
        scale = rng.randint(1, 4)
        a = [rng.randint(-4, 4), rng.randint(-4, 4)]
        b = [
            a[0] + leg_x * scale * rng.choice((-1, 1)),
            a[1] + leg_y * scale * rng.choice((-1, 1)),
        ]
        d2 = _g_dist2(a, b)
        root = _g_isqrt_exact(d2)
        # A is a drawn point now, so it MUST be printed: the oracle grounds
        # every raw literal in a leaf's args against the surface and only 0, 1
        # and 2 are free.
        surface = f"A=({a[0]},{a[1]}), B=({b[0]},{b[1]})"
        leaves = (
            _leaf("L1", "dist2", d2, a=a, b=b),
            _leaf("L2", "isqrt", root, v=_ref("L1")),
        )
        return _Built(surface, "positive x with x^2=|AB|^2", _ans(root), leaves, "L2", "mixed", {"kind": title})
    if stage == "62.4":
        n, m = _catalan_mod_instance(rng, _CATALAN_MOD_N, _CATALAN_MOD_M)
        count = _g_catalan(n)
        res = _g_mod(count, m)
        surface = f"n={n}, m={m}"
        leaves = (
            _leaf("L1", "catalan", count, n=n),
            _leaf("L2", "mod", res, v=_ref("L1"), m=m),
        )
        return _Built(surface, "the n-th Catalan number mod m", _ans(res), leaves, "L2", "mixed", {"kind": title})
    if stage in {"62.5", "62.6"}:
        av = rng.randint(3, 9)
        bv = rng.randint(3, 9)
        if stage == "62.6" and case == "reject":
            bv += rng.randint(1, 4)
        total = av + bv
        m = rng.randint(2, 7)
        res = _g_mod(total, m)
        surface = f"a={av}, b={bv}, m={m}"
        leaves = (
            _leaf("L1", "add", total, x=av, y=bv),
            _leaf("L2", "mod", res, v=_ref("L1"), m=m),
        )
        return _Built(surface, "(a+b) mod m", _ans(res), leaves, "L2", "mixed", {"kind": title})
    # 62.7 three-leaf: catalan -> mod m -> square
    # n in [2,20], m in [4,9] (was: n in [2,6], m FIXED at 4): a fixed modulus
    # of 4 meant the literal number "4" always appeared in the question AND
    # was the modal squared answer (x=2 -> 4), so a "read the last number in
    # the question" extractor tied constant_answer (both ~44-50% at n=16-500
    # samples). Drawing m also breaks that coincidence -- the number a
    # trivial-extraction strategy would read off the surface no longer
    # predicts the answer, and the wider {C_n mod m}^2 space drops the modal
    # share to ~31% (measured over 3000 draws; was ~47% at fixed m=4).
    # n RE-CAPPED to [3,7] (token-budget fix, 2026-07-26): n=20 renders
    # C(40,20)=137846528820 -- a 12-digit intermediate repeated across 3 leaf
    # lines -- and pushed 578-token draws that lose <|A|> at the 512 ceiling
    # (119/200 lost per scripts/audit_token_budget.py). n<=7 caps the
    # intermediate at C(14,7)=3432/C_7=429 (4/3 digits). n=2 was ALSO dropped
    # (not just capped): C_2=2 < every m in [4,9], so the mod op was a no-op
    # (x=2 unconditionally) and squared to a constant 4 on 100% of n=2 draws
    # -- an exhaustive grid search over all (n,m) pairs shows dropping n in
    # {2} (and starting from 3, not 2) is what actually moves the needle:
    # modal share over the full (n,m) grid goes 30.7% (old n in [2,20]) ->
    # 23.3% (n in [3,7]), BETTER than the un-truncated baseline, because
    # small-n/large-m no-op reductions were the real modal-answer source, not
    # n range width. Exhaustively enumerated (not sampled) worst case over
    # every (n,m,frame) triple for this range is 505 tokens -- a proven upper
    # bound, not an observed one, with a 7-token margin under the 512
    # ceiling (this is the INSTANCE shrinking, not the derivation: all 3
    # leaves still render in full, see verified_goal_leaf_steps_mixed.py /
    # verified_goal_leaf_steps.py).
    # D-12 (2026-08-01): the (n,m) rectangle above is replaced by the measured
    # admissible set `_MIXED_TRIPLE_GRID` (see `_MIXED_TRIPLE_DIGIT_BUDGET`).
    # That keeps every property this comment block established -- n>=3 so the
    # reduction is never a no-op, m drawn so the surface's literal modulus does
    # not predict the answer -- while taking the pool from 30 to 128, the most
    # the 512-token ceiling allows. It is still a SATURATED pool by
    # `scripts/audit_canned_instances.py`'s standard and is expected to stay
    # flagged: 128 instances is the ceiling's verdict, not a missing widening.
    n, m = rng.choice(_MIXED_TRIPLE_GRID)
    count = _g_catalan(n)
    x = _g_mod(count, m)
    sq = x * x
    surface = f"c=C_{n}, modulus {m}"
    leaves = (
        _leaf("L1", "catalan", count, n=n),
        _leaf("L2", "mod", x, v=_ref("L1"), m=m),
        _leaf("L3", "square", sq, x=_ref("L2")),
    )
    return _Built(surface, "x^2 where x = C_n mod m", _ans(sq), leaves, "L3", "mixed", {"kind": title})


def _build(stage: str, title: str, case: str, rng: random.Random) -> _Built:
    root = int(stage.split(".", 1)[0])
    if root == 58:
        return _geometry(stage, title, case, rng)
    if root == 59:
        return _inequality(stage, title, case, rng)
    if root == 60:
        return _fe(stage, title, case, rng)
    if root == 61:
        return _combinatorics(stage, title, case, rng)
    return _mixed(stage, title, case, rng)


# --------------------------------------------------------------------------
# Question surface (spun, always embeds the raw-given surface verbatim)
# --------------------------------------------------------------------------

# Frames end with {surface} (which carries the per-seed sampled givens) so the
# question TAIL varies across seeds; the {task} phrase leads. This keeps the
# suffix-diversity contract (no repeated last-6-words) while stating a real
# mathematical question.
_FRAMES = (
    "Compute the {task} for {surface}.",
    "Find the {task} given {surface}.",
    "Determine the {task} for the data {surface}.",
    "Evaluate the {task} using {surface}.",
    "Report the {task} for {surface}.",
    "Return the exact {task} given {surface}.",
    "Give the {task} for {surface}.",
    "State the {task} for {surface}.",
    "Produce the {task} from {surface}.",
    "Using exact finite checks, compute the {task} for {surface}.",
    "Work out the {task} for {surface}.",
    "Certify the {task} for {surface}.",
)


def _compose_question(built: _Built, rng: random.Random) -> str:
    signature = sum((i + 1) * ord(ch) for i, ch in enumerate(built.surface + built.task))
    frame = _FRAMES[(signature + rng.randrange(len(_FRAMES))) % len(_FRAMES)]
    return frame.format(surface=built.surface, task=built.task)


# --------------------------------------------------------------------------
# Legacy helpers preserved for the stage 71-84 breadth generator
# (``verified_goal_breadth`` imports ``_payload``/``_question``/``_step``). The
# 71-84 fighter band is already fixed and certifies bit-identically, so these
# MUST stay behaviourally unchanged for that consumer.
# --------------------------------------------------------------------------


def _payload(data: dict[str, object]) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _question(title: str, case_name: str, rng: random.Random, data: dict[str, object]) -> str:
    subject = title.lower()
    surface = str(data["surface"])
    flavors = (
        "predicate", "boundary", "witness", "ledger", "gate", "finite", "handoff",
        "edge", "domain", "object", "branch", "certificate", "construction", "table",
        "ratio", "count",
    )
    views = ("record", "instance", "data", "setup", "configuration", "case", "object", "ledger")
    signature = sum((index + 1) * ord(char) for index, char in enumerate(surface + title + case_name))
    # `+ rng.randrange(...)` is what keeps these independent of the instance, and
    # it is load-bearing, not stylistic. Until 2026-08-01 both were pure
    # `signature % n` -- a hash of the surface, PRINTED IN THE QUESTION. Because
    # the surface of an accepting instance obeys a constraint the rejecting one
    # violates, the two lanes do not hash uniformly, so a bucket could line up
    # with the verdict: measured on 82.3 over 2,101 distinct questions, the word
    # `certificate` meant `broken` 83/83 times and `ledger` 92%. The model does
    # not have to compute the hash to use that -- the hash's OUTPUT is a word in
    # the question, so it is a one-token answer for free, exactly the shortcut
    # `p_bad` was in 82.3's own builder. Adding a uniform offset makes the word
    # carry zero information about the answer by construction rather than by
    # luck. The `template` line below already did this; flavor/view did not.
    flavor = flavors[(signature + rng.randrange(len(flavors))) % len(flavors)]
    view = views[(signature + rng.randrange(len(views))) % len(views)]
    templates = (
        "{title}. Given the {flavor} {view} {surface}, return the certified conclusion.",
        "Resolve the {flavor} {subject} {view} for {surface}.",
        "Audit {subject} with the {flavor} {view}: {surface}. Give the exact answer.",
        "Use exact finite checks on the {flavor} {view} {surface} to close {subject}.",
        "For {subject}, validate the {flavor} data {surface}.",
        "Return the verifier-owned result for the {flavor} {subject} {view} {surface}.",
        "Check the {flavor} {view} {surface} before answering the {subject} instance.",
        "Compute the certified result from the {flavor} {view} {surface} in {subject}.",
        "Close the {subject} {view} by certifying {surface} as the {flavor} input.",
        "Use the {flavor} facts in {surface} to answer the {subject} {view}.",
        "Validate the {subject} {flavor} gate from {surface}; return the exact result.",
        "Read the {flavor} {view} {surface} and give the certified {subject} answer.",
    )
    if case_name in {"zero", "one", "boundary", "reject"}:
        templates = templates + (
            "Edge-case {subject}: the {flavor} {view} is {surface}. Certify or reject the branch.",
            "Boundary {subject}: use the {flavor} data {surface}; answer after exact checks.",
            "Validate the edge gate for {subject} from the {flavor} {view} {surface}.",
            "Check the {case_name} {subject} {view} {surface} with exact {flavor} gates.",
        )
    template = templates[(signature + rng.randrange(len(templates))) % len(templates)]
    return template.format(
        title=title, subject=subject, surface=surface, flavor=flavor, view=view, case_name=case_name,
    )


# --------------------------------------------------------------------------
# Payload + trace assembly
# --------------------------------------------------------------------------


def _encode(data: dict) -> str:
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "b64:" + base64.urlsafe_b64encode(raw).decode("ascii")


def _step(content: str, operation: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=operation)


def _line_kind(line: str) -> str:
    """Step kind is the DSL prefix of the rendered line (``eval:`` -> ``eval``)."""
    head, _, _ = line.partition(":")
    return head.strip() or "eval"


@dataclass(frozen=True, slots=True)
class _Spec:
    stage: str
    registry: str
    class_name: str
    title: str
    domain: Domain
    problem_type: str


def _registry_name(stage: str) -> str:
    return "verified_goal_" + stage.replace(".", "_")


def _safe_class_name(stage: str) -> str:
    return "VerifiedGoal" + "".join(part.zfill(2) for part in stage.split(".")) + "Generator"


def _problem_type(stage: str, title: str) -> str:
    base = _registry_name(stage)
    root = int(stage.split(".", 1)[0])
    if root == 62 or "Assembly" in title or title.endswith("Assemblies"):
        return base + "_proof_assembly"
    return base


def _domain(config) -> Domain:
    return sorted(config.allowed_domains, key=lambda item: item.value)[0]


def _case(selected: str) -> str:
    return selected if selected in _CASE_TYPES else "standard"


class _VerifiedGoalBase(ProblemGenerator):
    _spec: _Spec

    @property
    def stage(self) -> str:
        return self._spec.stage

    @property
    def domain(self) -> Domain:
        return self._spec.domain

    @property
    def problem_types(self) -> list[str]:
        return [self._spec.problem_type, *_CASE_TYPES]

    def generate_reasoning(self, problem_data):
        """Derivation lines for the built leaves.

        This used to ``return ()``, which is why 55 stages emitted a trace body
        that was byte-identical across every sample: the mathematics was
        computed into ``leaves``, handed to the certification oracle, and thrown
        away before it reached the supervised target.
        """
        if not isinstance(problem_data, dict):
            return ()
        return render_leaves(problem_data.get("leaves"))

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 1.0,
        *,
        max_digits=None,
        min_digits=None,
        **kwargs,
    ) -> Problem:
        rng = kwargs.get("_rng", random)
        selected = problem_type or self._spec.problem_type
        if selected not in self.problem_types:
            raise ValueError(f"unsupported problem_type {selected!r}; expected one of {self.problem_types!r}")

        stage = self._spec.stage
        title = self._spec.title
        case = _case(selected)
        root = int(stage.split(".", 1)[0])
        is_assembly = "proof_assembly" in self._spec.problem_type

        built = _build(stage, title, case, rng)
        if is_assembly and len(built.leaves) < 2:
            raise AssertionError(f"assembly stage {stage} produced <2 leaves")
        if not is_assembly and len(built.leaves) != 1:
            raise AssertionError(f"leaf stage {stage} produced {len(built.leaves)} leaves")

        check_id = _CHECK_IDS[root]
        family = f"{_DOMAIN_KEYS[root]}_{stage.replace('.', '_')}"
        leaf_ids = [leaf["id"] for leaf in built.leaves]
        payload = {
            "check_id": check_id,
            "substage": stage,
            "answer": built.answer,
            "family": family,
            "case": case,
            "surface": built.surface,
            "certifies_leaf": leaf_ids[0],
            # Off-trace leaf -> check binding (was `verified_by: L <- check_id`
            # on the trace); read by certification/oracles/proof_graph.py.
            "leaf_certificates": {lid: check_id for lid in leaf_ids},
            "leaves": list(built.leaves),
            "answer_leaf": built.answer_leaf,
            _DOMAIN_KEYS[root]: {**built.domain_payload, "surface": built.surface},
        }
        encoded = _encode(payload)
        question = _compose_question(built, rng)

        # The envelope, 2026-09-04. It used to open `given: family=
        # verified_geometry_58_1; ...`, `goal: certify verified_geometry_58_1`,
        # `case: verified_geometry_58_1/standard`, `route: verified_goal`,
        # `claim: P0 finite_data declared`, and close each leaf with
        # `prove_leaf: L1 verified_goal family=verified_geometry_58_1`, then
        # `check: verified_goal recompute leaves=L1 via verified_geometry_exact`
        # and `verified_by: L1 <- verified_geometry_exact`, plus `lemma: L1
        # exact_leaf recomputable` on assemblies. Five copies of the stage
        # index and two of the oracle's name per trace: metadata, not
        # mathematics (the maintainer, 2026-09-04). The goal and route now come from
        # the leaf ops themselves (`render_leaf_goal`/`render_leaf_route`), the
        # case is the branch alone, each leaf keeps `prove_leaf: <id> <op>` as
        # the anchor the assembly DAG refers to, and the single required
        # `check:` line names no oracle. The oracle recomputes every leaf from
        # `cert_payload` and never read any of the removed lines.
        steps: list[ReasoningStep] = [
            _step(f"given: {built.surface}", "given"),
            _step(f"goal: {render_leaf_goal(built.leaves)}", "goal"),
            # `case:` only when it is not the training lane (see breadth).
            *(() if case == "standard" else (_step(f"case: {case}", "case"),)),
            _step(f"route: {render_leaf_route(built.leaves)}", "route"),
        ]
        # Each leaf's derivation lands immediately before its own prove_leaf, so
        # on assembly stages the chain reads L1's work -> L1 proved -> L2's work
        # (which consumes L1) -> L2 proved, matching the dependency DAG emitted
        # further down.
        for leaf, lines in zip(built.leaves, render_leaf_groups(built.leaves)):
            for line in lines:
                steps.append(_step(line, _line_kind(line)))
            steps.append(_step(f"prove_leaf: {leaf['id']} {leaf['op']}", "prove_leaf"))
        if is_assembly:
            # Chain DAG: each leaf after the first consumes its predecessor.
            for prev, lid in zip(leaf_ids, leaf_ids[1:]):
                steps.append(_step(f"depends_on: {lid} <- {{{prev}}}", "depends_on"))
            joined = ", ".join(leaf_ids)
            steps.append(_step(f"assemble: target <- {{{joined}}}", "assemble"))
            steps.append(_step(f"check: deps={{{joined}}}; branches_exhaustive=chain", "check"))
        else:
            steps.append(_step(f"check: recompute {leaf_ids[0]}", "check"))
        steps.append(_step(f"answer: {built.answer}", "answer"))

        return Problem(
            question_template=question,
            steps=tuple(steps),
            answer=built.answer,
            stage=stage,
            domain=self._spec.domain,
            problem_type=self._spec.problem_type,
            difficulty=difficulty,
            symbolic_answer=built.answer,
            cert_payload=encoded,
        )


def _specs() -> tuple[_Spec, ...]:
    specs: list[_Spec] = []
    stage_configs = [
        (stage, config)
        for stage, config in SUBSTAGE_CONFIGS.items()
        if "." in stage and stage.replace(".", "").isdigit() and 58 <= config.parent_stage <= 62
    ]
    for stage, config in sorted(stage_configs, key=lambda item: tuple(int(part) for part in item[0].split("."))):
        specs.append(
            _Spec(
                stage=stage,
                registry=_registry_name(stage),
                class_name=_safe_class_name(stage),
                title=config.name,
                domain=_domain(config),
                problem_type=_problem_type(stage, config.name),
            )
        )
    return tuple(specs)


def _register(spec: _Spec) -> None:
    cls = type(
        spec.class_name,
        (_VerifiedGoalBase,),
        {"__module__": __name__, "_spec": spec, "__doc__": f"Generator for {spec.stage}: {spec.title}."},
    )
    globals()[spec.class_name] = GeneratorRegistry.register(spec.registry)(cls)
    __all__.append(spec.class_name)


for _spec in _specs():
    _register(_spec)
