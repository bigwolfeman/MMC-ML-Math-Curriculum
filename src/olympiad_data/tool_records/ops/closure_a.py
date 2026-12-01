"""Python ops of the rounded-closure stages 41.4, 41.5 and 43.5 (Spec 03, W-RC41).

The Lean ops of bands 41-45 are in `ops/lean_closure_a.py`; these are the lanes Lean cannot state (the family
file `band-41-45-rounded-closure/rounded-closure-a.md` §2 has the probe evidence): Mathlib has no polygon
triangulation, no non-crossing matching and no lattice path below a diagonal, and the kernel does not reduce
`Nat.Partition.restricted`.

| op | question (stage) | emitters |
|---|---|---|
| `bracket_sequences(n, length)` | balanced brackets, `n` pairs, `length` 2n (41.4) | `math.comb(L, n) // (n + 1)`; the ballot form `math.comb(L, n) - math.comb(L, n + 1)`; `sympy.binomial(L, n) / (n + 1)` |
| `polygon_triangulations(sides)` | triangulations of a convex polygon (41.4) | `sympy.catalan(s - 2)`; `math.comb(2 * (s - 2), s - 2) // (s - 1)`; the ballot form over `2 * s - 4` |
| `noncrossing_matchings(points)` | non-crossing perfect matchings of points on a circle (41.4) | `sympy.catalan(p // 2)`; `math.comb(p, p // 2) // (p // 2 + 1)`; the ballot form over `p` |
| `ballot_paths(up, right)` | paths of `up` up-steps and `right` right-steps that never rise above the diagonal, as total minus reflected-bad (41.5) | `math.comb` of the total minus the reflected count, by the up-steps or by the right-steps; `sympy.binomial` |
| `bounded_partitions(n, m)` | partitions of n into parts of size at most m (43.5) | count `itertools.combinations_with_replacement` of the parts 1..m; count the multiplicity vectors by `itertools.product` |

Reused, not redefined: 41.4's paths and binary trees are `catalan(n)` (`arith.py`), 42.4 is `cycle_colorings(n, c)`
and 43.4 is `necklaces(n, c)` (`counting.py`). Each op here has a parity generator inside the generator's ranges
(`rounded_closure_bandc._b_41_4`, `_b_41_5`, `_b_43_5`; DESIGN-GUIDE N-55) and a reference by a route no emitter
takes (N-54): a dynamic program over prefixes, over the polygon's first edge, over the partner of the first
point, over the grid, and the coin-change table.
"""
from __future__ import annotations

import random

from olympiad_data.tool_records.ops.counting import INT, _at_least, _int, _small
from olympiad_data.tool_records.ops.registry import Case, Emitter, NotApplicable, Op, Prog, T, expr, register


def _op(name: str, params: tuple, emitters: tuple, why: str, words: tuple, parity, reference) -> Op:
    return Op(name=name, params=params, result_type=INT, python_emitters=emitters, comparator="int", why=why,
              words=words, parity=parity, reference=reference, module="closure_a")


def _frame(rng: random.Random, core: str, surface: str, title: str) -> str:
    """A question in one of the eight rounded-closure frames (`rounded_closure_bandc.spin`), with the stage's title."""
    subject = title[:1].lower() + title[1:]
    return rng.choice((f"{core} Data: {surface}.", f"{title}. {core} Given {surface}.",
                       f"Work the exact case. {core} Setup: {surface}.", f"{core} Here {surface}.",
                       f"Task ({subject}): {core} Inputs: {surface}.", f"{core} Use the stated data: {surface}.",
                       f"Compute exactly. {core} Values: {surface}.", f"{subject.capitalize()} — {core} With {surface}."))


_CATALAN = ("Count the objects of the stated Catalan family.", "Catalan Object Models")


# ---------------------------------------------------------------- 41.4: Catalan objects


def _catalan_table(n: int) -> list:
    """C_0..C_n by the first-return recurrence C_{k+1} = Σ C_i C_{k−i}."""
    c = [1]
    for k in range(n):
        c.append(sum(c[i] * c[k - i] for i in range(k + 1)))
    return c


def _bracket_args(n, length) -> None:
    pairs, size = _at_least(n, 1, "a pair count"), _int(length)
    if size != 2 * pairs:
        raise NotApplicable(f"length {size} is not twice the {pairs} pairs")


def _bracket_comb(n, length) -> Prog:
    _bracket_args(n, length)
    return Prog((), f"math.comb({length.py}, {n.py}) // ({n.py} + 1)")


def _bracket_ballot(n, length) -> Prog:
    _bracket_args(n, length)
    return Prog((), f"math.comb({length.py}, {n.py}) - math.comb({length.py}, {n.py} + 1)")


def _bracket_binomial(n, length) -> Prog:
    _bracket_args(n, length)
    return Prog((), f"sympy.binomial({length.py}, {n.py}) / ({n.py} + 1)")


def _bracket_reference(n, length) -> str:
    """Words over `(`/`)` by prefix: ways[d] counts the prefixes of the current length at depth d."""
    ways = [1] + [0] * int(length.atom.value)
    for _ in range(int(length.atom.value)):
        ways = [(ways[d - 1] if d else 0) + (ways[d + 1] if d + 1 < len(ways) else 0) for d in range(len(ways))]
    return str(ways[0])


def _bracket_parity(rng: random.Random) -> Case:
    """41.4's brackets: n = 3..26 pairs."""
    n = rng.randint(3, 26)
    return Case(_frame(rng, _CATALAN[0], f"brackets: n={n} pairs, length {2 * n}", _CATALAN[1]),
                "bracket_sequences(n1, n2)")


@register
def bracket_sequences() -> Op:
    return _op("bracket_sequences", (("n", T("Int")), ("length", T("Int"))),
               (Emitter("comb(L, n) // (n + 1)", _bracket_comb), Emitter("comb(L, n) - comb(L, n + 1)", _bracket_ballot),
                Emitter("sympy.binomial(L, n) / (n + 1)", _bracket_binomial)),
               "balanced `brackets` with n `pairs` of total `length` 2n: the n-th Catalan number from the length and the "
               "pair count, C(2n, n)/(n + 1) or the ballot difference C(2n, n) − C(2n, n + 1)",
               ("brackets", "pairs", "length"), _bracket_parity, _bracket_reference)


def _polygon_args(s) -> int:
    return _at_least(s, 3, "a polygon's side count")


def _polygon_catalan(s) -> Prog:
    _polygon_args(s)
    return Prog((), f"sympy.catalan({s.py} - 2)")


def _polygon_comb(s) -> Prog:
    _polygon_args(s)
    return Prog((), f"math.comb(2 * ({s.py} - 2), {s.py} - 2) // ({s.py} - 1)")


def _polygon_ballot(s) -> Prog:
    _polygon_args(s)
    return Prog((), f"math.comb(2 * {s.py} - 4, {s.py} - 2) - math.comb(2 * {s.py} - 4, {s.py} - 1)")


def _polygon_reference(s) -> str:
    """T(k) triangulations of a k-gon: the triangle on the edge (0, k − 1) has its apex at j, T(k) = Σ T(j+1) T(k−j)."""
    sides = int(s.atom.value)
    t = {2: 1}
    for k in range(3, sides + 1):
        t[k] = sum(t[j + 1] * t[k - j] for j in range(1, k - 1))
    return str(t[sides])


def _polygon_parity(rng: random.Random) -> Case:
    """41.4's polygons: 5..28 sides."""
    return Case(_frame(rng, _CATALAN[0],
                       f"convex polygon, sides={rng.randint(5, 28)}, triangulations", _CATALAN[1]),
                "polygon_triangulations(n1)")


@register
def polygon_triangulations() -> Op:
    return _op("polygon_triangulations", (("sides", T("Int")),),
               (Emitter("sympy.catalan(s - 2)", _polygon_catalan), Emitter("comb(2(s − 2), s − 2) // (s − 1)", _polygon_comb),
                Emitter("comb(2s − 4, s − 2) - comb(2s − 4, s − 1)", _polygon_ballot)),
               "`triangulations` of a `convex polygon` with s `sides`: the Catalan number C_{s−2}",
               ("triangulations", "convex polygon", "sides"), _polygon_parity, _polygon_reference)


def _matching_args(p) -> int:
    points = _at_least(p, 2, "a point count")
    if points % 2:
        raise NotApplicable(f"{points} points have no perfect matching")
    return points


def _matching_catalan(p) -> Prog:
    _matching_args(p)
    return Prog((), f"sympy.catalan({p.py} // 2)")


def _matching_comb(p) -> Prog:
    _matching_args(p)
    return Prog((), f"math.comb({p.py}, {p.py} // 2) // ({p.py} // 2 + 1)")


def _matching_ballot(p) -> Prog:
    _matching_args(p)
    return Prog((), f"math.comb({p.py}, {p.py} // 2) - math.comb({p.py}, {p.py} // 2 + 1)")


def _matching_reference(p) -> str:
    """M(2k): point 0 pairs with point 2j + 1, splitting the circle into 2j and 2(k − 1 − j) points."""
    half = int(p.atom.value) // 2
    m = [1]
    for k in range(1, half + 1):
        m.append(sum(m[j] * m[k - 1 - j] for j in range(k)))
    return str(m[half])


def _matching_parity(rng: random.Random) -> Case:
    """41.4's matchings: 6..52 points, even."""
    return Case(_frame(rng, _CATALAN[0],
                       f"non-crossing matchings, {2 * rng.randint(3, 26)} points", _CATALAN[1]),
                "noncrossing_matchings(n1)")


@register
def noncrossing_matchings() -> Op:
    return _op("noncrossing_matchings", (("points", T("Int")),),
               (Emitter("sympy.catalan(p // 2)", _matching_catalan), Emitter("comb(p, p/2) // (p/2 + 1)", _matching_comb),
                Emitter("comb(p, p/2) - comb(p, p/2 + 1)", _matching_ballot)),
               "`non-crossing matchings` of p `points` on a circle: the Catalan number C_{p/2}",
               ("non-crossing matchings", "points"), _matching_parity, _matching_reference)


# ---------------------------------------------------------------- 41.5: total minus reflected-bad


def _ballot_args(u, r) -> None:
    up, right = _at_least(u, 1, "an up-step count"), _at_least(r, 1, "a right-step count")
    if right < up:
        raise NotApplicable(f"{up} up-steps and {right} right-steps end above the diagonal")


def _ballot_up(u, r) -> Prog:
    _ballot_args(u, r)
    return Prog((), f"math.comb({u.py} + {r.py}, {u.py}) - math.comb({u.py} + {r.py}, {u.py} - 1)")


def _ballot_right(u, r) -> Prog:
    _ballot_args(u, r)
    return Prog((), f"math.comb({u.py} + {r.py}, {r.py}) - math.comb({u.py} + {r.py}, {r.py} + 1)")


def _ballot_binomial(u, r) -> Prog:
    _ballot_args(u, r)
    return Prog((), f"sympy.binomial({u.py} + {r.py}, {u.py}) - sympy.binomial({u.py} + {r.py}, {u.py} - 1)")


def _ballot_reference(u, r) -> str:
    """The grid of points (x, y) with y ≤ x, each reached from the left or from below."""
    up, right = int(u.atom.value), int(r.atom.value)
    ways = [[0] * (up + 1) for _ in range(right + 1)]
    ways[0][0] = 1
    for x in range(right + 1):
        for y in range(min(x, up) + 1):
            if x or y:
                ways[x][y] = (ways[x - 1][y] if x else 0) + (ways[x][y - 1] if y else 0)
    return str(ways[right][up])


def _ballot_parity(rng: random.Random) -> Case:
    """41.5's up = 2..16, right = up + 1..14."""
    up = rng.randint(2, 16)
    right = up + rng.randint(1, 14)
    core = "Count paths that never rise above the diagonal (total minus reflected-bad)."
    return Case(_frame(rng, core, f"up={up}, right={right}", "Lattice Path Reflection Atoms"), "ballot_paths(n1, n2)")


@register
def ballot_paths() -> Op:
    return _op("ballot_paths", (("up", T("Int")), ("right", T("Int"))),
               (Emitter("comb(u + r, u) - comb(u + r, u - 1)", _ballot_up),
                Emitter("comb(u + r, r) - comb(u + r, r + 1)", _ballot_right),
                Emitter("sympy.binomial(u + r, u) - sympy.binomial(u + r, u - 1)", _ballot_binomial)),
               "lattice paths of `up` and `right` steps that `never rise above the diagonal`, as the `total minus "
               "reflected-bad`: every path C(u + r, u), less the paths that touch y = x + 1, which the reflection "
               "maps onto the C(u + r, u − 1) paths ending at (r − 1, u + 1)",
               ("up", "right", "never rise above the diagonal", "total minus reflected-bad"),
               _ballot_parity, _ballot_reference)


# ---------------------------------------------------------------- 43.5: partitions into bounded parts


def _partition_args(n, m) -> tuple:
    total, cap = _at_least(n, 1, "a partitioned number"), _at_least(m, 1, "a part bound")
    if cap > total:
        raise NotApplicable(f"the part bound {cap} is above n = {total}")
    return total, cap


def _partition_multisets(n, m) -> Prog:
    total, cap = _partition_args(n, m)
    _small(sum(_multichoose(cap, k) for k in range(total + 1)))
    return Prog((), expr(f"sum(1 for k in range({n.py} + 1) for c in itertools.combinations_with_replacement("
                         f"range(1, {m.py} + 1), k) if sum(c) == {n.py})"))


def _partition_multiplicities(n, m) -> Prog:
    total, cap = _partition_args(n, m)
    size = 1
    for i in range(1, cap + 1):
        size *= total // i + 1
    _small(size)
    return Prog((), expr(f"sum(1 for c in itertools.product(*(range({n.py} // i + 1) for i in range(1, {m.py} + 1))) "
                         f"if sum(i * j for i, j in zip(range(1, {m.py} + 1), c)) == {n.py})"))


def _multichoose(kinds: int, k: int) -> int:
    out = 1
    for i in range(k):
        out = out * (kinds + i) // (i + 1)
    return out


def _partition_reference(n, m) -> str:
    """The coin-change table: the parts 1..m one at a time, ways[s] the partitions of s so far."""
    total, cap = int(n.atom.value), int(m.atom.value)
    ways = [1] + [0] * total
    for part in range(1, cap + 1):
        for s in range(part, total + 1):
            ways[s] += ways[s - part]
    return str(ways[total])


def _partition_parity(rng: random.Random) -> Case:
    """43.5's n = 4..9 and part bound 2..n."""
    n = rng.randint(4, 9)
    return Case(_frame(rng, "Count partitions of n into parts of bounded size.", f"n={n}, parts ≤ {rng.randint(2, n)}",
                       "Partition Product Ledgers"), "bounded_partitions(n1, n2)")


@register
def bounded_partitions() -> Op:
    return _op("bounded_partitions", (("n", T("Int")), ("m", T("Int"))),
               (Emitter("count multisets of the parts 1..m that sum to n", _partition_multisets),
                Emitter("count the multiplicity vectors of the parts 1..m", _partition_multiplicities)),
               "`partitions of n into parts of bounded size` m: the multisets of 1..m whose sum is n "
               "(`sympy.partition` counts every partition, another number unless m ≥ n)",
               ("partitions of n into parts of bounded size",), _partition_parity, _partition_reference)
