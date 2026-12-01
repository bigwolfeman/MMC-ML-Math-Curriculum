"""Counting and probability ops (Spec 03 §3.3, task T-605; bands 15, 20 and 31).

The band-15 counting ops that the op table mapped first live in `arith.py` (`pairs`, `lattice_paths`,
`derangements`, `catalan`, ...). This module holds the ops T-605 adds:

| op | question (stage) | emitters |
|---|---|---|
| `pigeonhole_load(n, k)` | the load some box must reach when n objects go into k boxes (15.7) | `math.ceil` of a Fraction; `-(-n // k)`; `(n + k - 1) // k`; `sympy.ceiling` |
| `pigeonhole_force(k, m)` | the fewest objects that force a box among k to hold m (15.7) | `k * (m - 1) + 1`; the least N whose guaranteed load reaches m |
| `neg_power_coeff(k, a, e)` | `[x^k] (a - x)^e` with a = 1 and e < 0, written in the `[x^k]` notation (15.14) | stars and bars by `math.comb`, by `sympy.binomial`; the generalized binomial `sympy.binomial(e, k)` |
| `orderings(n)` | n non-attacking rooks on an n x n board (20.1 sibling) | `math.factorial`; `sympy.factorial`; `math.perm`; count `itertools.permutations` |
| `necklaces(n, c)` | colorings of n beads in a circle up to rotation (20.2, 20.3 siblings) | Burnside over `math.gcd`; over `sympy.divisors` and `sympy.totient`; count the least rotations |
| `cycle_colorings(n, c)` | proper c-colorings of a cycle of n vertices (20.4 sibling) | the chromatic polynomial of C_n; count `itertools.product`; the closed walks of K_c by `sympy.Matrix` power |
| `multisets(n, k)` | n identical balls into k distinct boxes (20.8 sibling) | `math.comb`; `sympy.binomial`; `sympy.rf` over `sympy.factorial`; count `combinations_with_replacement` |
| `distinct_partitions(n)` | ways to write n as a sum of distinct positive integers (20.9 sibling) | count `itertools.combinations`; count 0/1 choices by `itertools.product` |
| `choose(n, k)` | the k-element subsets of an n-set (20.14 sibling) | `math.comb`; `sympy.binomial`; factorials; count `itertools.combinations` |
| `count_in_range(a, b)` | the integers from a to b inclusive (20.15 sibling) | `b - a + 1`; `len(range(a, b + 1))` |
| `union_probability(o, a, b, ab)` | P(A∪B) from the sizes of Ω, A, B and A∩B (31.2) | `sympy.Rational`; `Fraction`; the sum of three Fractions |
| `conditional_probability(ab, b)` | P(A given B) from the sizes of A∩B and B (31.3) | `sympy.Rational`; `Fraction` |
| `bayes_posterior(prior, likelihood)` | the posterior of the first of two hypotheses (31.4) | the joint weights over `zip`, normalized by `Fraction`, by `sympy.Rational`; the two products |
| `independent_events(o, a, b, ab)` | whether A and B are independent (31.5) | P(A∩B) = P(A)P(B) by `Fraction`, by `sympy.Rational`; the cross-multiplied counts |
| `population_variance(values)` | the population variance of a list (31.7) | squared deviations from a `sympy.Rational` mean; n·Σx² − (Σx)² over n²; E[X²] − E[X]² |
| `binomial_pmf(n, k, a, b)` | P(X = k) for X ~ B(n, a/b) (31.8) | `sympy.binomial`; `math.comb`; the sum over the 0/1 outcomes |
| `geometric_pmf(k, a, b)` | P(first success on trial k) for success probability a/b (31.9) | `sympy.Rational`; `Fraction` |
| `z_score(x, mu, sigma)` | (x − μ)/σ (31.11) | `sympy.Rational`; `Fraction` |
| `hypothesis_decision(pn, pd, an, ad)` | reject when the p-value pn/pd is at most α = an/ad (31.13) | `Fraction`; `sympy.Rational`; cross-multiplied |
| `covariance(xs, ys)` | the population covariance of paired lists (31.14) | n·Σxy − Σx·Σy over n²; centered products; E[XY] − E[X]E[Y] |

Each op has a parity generator inside the ranges its real lanes draw (DESIGN-GUIDE N-55; the band-20 ops
draw the generator's (n, colors) ranges, which their sibling questions keep) and a `reference` computed by a
route no emitter takes (N-54): a greedy adversary for the pigeonhole ops, `sympy.series` for the coefficient,
dynamic programs for the counts, the cycle structure of each rotation for the necklaces, the pairwise form of
the variance, a Bernoulli convolution for the binomial.

What the ops do not serve, and the lanes therefore exclude by the question's shape (N-86; the reasons are in
the family files): a probability whose denominator is 0 (31.3 a B of size 0, 31.4 likelihood [0,0], 31.11 σ = 0:
the answer `undefined` has no program but a branch on two literals, N-35); a p-value equal to α (31.13: the
question does not state the tie rule); and the frames that name a topic in place of the quantity (`Solve this
variance.`, `Compute exactly for this covariance.`: population or sample is not stated).
"""
from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction

import sympy

from olympiad_data.tool_records.ops.printer import Type
from olympiad_data.tool_records.ops.registry import (
    Case,
    Emitter,
    NotApplicable,
    Op,
    Prog,
    T,
    expr,
    fresh,
    register,
)

INT = Type("Int")
RATIONAL = Type("Rational")
LABEL = Type("Label")

# The data frames the band-31 generator writes (probability_stats._spin_question), the two that drop the question
# core excluded: a lane that serves them names the quantity by its topic alone (`Solve this union probability.`).
_LEADS_31 = ("{core} Data: {data}.", "{title}. {core} Setup: {data}.", "{core} Here the finite data is {data}.",
             "Task ({topic}): {core} Given {data}.", "Work the exact finite case. {core} Data: {data}.",
             "{core} Use the stated ledger: {data}.")
_TOPIC_FRAMES_31 = ("Solve this {topic}. Values: {data}.", "Compute exactly for this {topic}. Inputs: {data}.")


def _frame_31(rng: random.Random, core: str, title: str, data: str, topic_frames: bool) -> str:
    """A question in one of the generator's frames, the title as its `_SPECS` row spells it (`Bayes update`)."""
    frames = _LEADS_31 + (_TOPIC_FRAMES_31 if topic_frames else ())
    return rng.choice(frames).format(core=core, title=title, topic=title[:1].lower() + title[1:], data=data)


# ---------------------------------------------------------------- argument helpers


def _int(a) -> int:
    """The integer value of a number argument; not applicable for a decimal."""
    v = a.atom.value
    if not v.is_Integer:
        raise NotApplicable(f"{a.atom.text!r} is not an integer")
    return int(v)


def _at_least(a, low: int, what: str) -> int:
    v = _int(a)
    if v < low:
        raise NotApplicable(f"{what} {v} is below {low}")
    return v


def _ints(a, size: int | None = None) -> list:
    """The integers of a structure argument written as one flat list, in the question's order."""
    node = a.atom.node
    if node[0] != "group" or node[2] or any(x[:2] != ("atom", "number") for x in node[3]):
        raise NotApplicable(f"{a.atom.text!r} is not a flat list of numbers")
    texts = [x[2].replace("−", "-") for x in node[3]]
    if any("/" in t or "." in t for t in texts):
        raise NotApplicable(f"{a.atom.text!r} holds a number that is not an integer")
    vals = [int(t) for t in texts]
    if size is not None and len(vals) != size:
        raise NotApplicable(f"{a.atom.text!r} holds {len(vals)} numbers, not {size}")
    return vals


def _name(a, default: str) -> str:
    """The question's name for a structure (`values` in `values=[1,4,1]`), else the op's fixed name."""
    return a.name or default


def _ratio(num: int, den: int) -> str:
    """A rational as sympy and Fraction print it: `3/8`, `-5`, `0` (the references' own formatter)."""
    if den == 0:
        raise ZeroDivisionError("a ratio over 0")
    g = math.gcd(num, den) * (1 if den > 0 else -1)
    p, q = num // g, den // g
    return str(p) if q == 1 else f"{p}/{q}"


def _small(count: int, cap: int = 10 ** 5) -> None:
    """An enumeration emitter applies only where listing every object finishes well inside the sandbox's 10 s."""
    if count > cap:
        raise NotApplicable(f"{count} objects are too many to enumerate")


def _op(name: str, params: tuple, result_type, emitters: tuple, comparator: str, why: str, words: tuple, parity,
        reference) -> Op:
    return Op(name=name, params=params, result_type=result_type, python_emitters=emitters, comparator=comparator,
              why=why, words=words, parity=parity, reference=reference, module="counting")


# ---------------------------------------------------------------- pigeonhole (15.7)


def _load_args(n, k) -> None:
    _at_least(n, 1, "an object count")
    _at_least(k, 2, "a box count")  # 15.7 drops one box as degenerate (`n[1] == 1`): the load is then n itself


def _load_ceil(n, k) -> Prog:
    _load_args(n, k)
    return Prog((), f"math.ceil(Fraction({n.py}, {k.py}))")


def _load_negated_floor(n, k) -> Prog:
    _load_args(n, k)
    return Prog((), f"-(-{n.py} // {k.py})")


def _load_shifted_floor(n, k) -> Prog:
    _load_args(n, k)
    return Prog((), f"({n.py} + {k.py} - 1) // {k.py}")


def _load_sympy(n, k) -> Prog:
    _load_args(n, k)
    return Prog((), f"sympy.ceiling(sympy.Rational({n.py}, {k.py}))")


def _load_reference(n, k) -> str:
    """The least load L with L·k >= n, by search (the emitters divide)."""
    objects, boxes = int(n.atom.value), int(k.atom.value)
    return str(next(L for L in itertools.count(0) if L * boxes >= objects))


def _load_parity(rng: random.Random) -> Case:
    """15.7 `some_box_at_least` (seeds 1-400): 1 to 1,000 objects, 2 to 100 boxes (0 objects and 1 box are
    degenerate draws the lane drops), objects first in all three templates."""
    n = rng.randint(1, 50) if rng.random() < 0.5 else rng.randint(51, 1000)
    k = rng.randint(2, 12) if rng.random() < 0.5 else rng.randint(13, 100)
    q = rng.choice((f"Distributing {n} objects among {k} boxes, what number must some box reach?",
                    f"By the pigeonhole principle, what is the guaranteed fullest-box load for {n} objects in {k} boxes?",
                    f"{n} objects are placed into {k} boxes. What load is guaranteed in some box?"))
    return Case(q, "pigeonhole_load(n1, n2)")


@register
def pigeonhole_load() -> Op:
    return _op("pigeonhole_load", (("n", T("Int")), ("k", T("Int"))), INT,
               (Emitter("math.ceil(Fraction(n, k))", _load_ceil), Emitter("-(-n // k)", _load_negated_floor),
                Emitter("(n + k - 1) // k", _load_shifted_floor), Emitter("sympy.ceiling(sympy.Rational(n, k))", _load_sympy)),
               "int",
               "the `load` that `some box` must reach when n `objects` go into k `boxes` (the `pigeonhole principle`): "
               "the ceiling of n / k, by `math.ceil` of an exact Fraction, by the floor of the negation, by the shifted "
               "floor, or by `sympy.ceiling`",
               ("load", "some box", "objects", "boxes", "pigeonhole principle"),
               _load_parity, _load_reference)


def _force_args(k, m) -> None:
    _at_least(k, 2, "a box count")  # 15.7 drops one box as degenerate (`n[0] == 1`)
    _at_least(m, 2, "a target load")


def _force_formula(k, m) -> Prog:
    _force_args(k, m)
    return Prog((), f"{k.py} * ({m.py} - 1) + 1")


def _force_search(k, m) -> Prog:
    """The least N whose guaranteed load, ceil(N / k), reaches m (the definition through `pigeonhole_load`)."""
    _force_args(k, m)
    return Prog((), expr(f"next(N for N in itertools.count(1) if math.ceil(Fraction(N, {k.py})) >= {m.py})"))


def _force_reference(k, m) -> str:
    """The adversary: drop objects one at a time into the emptiest box; the count at which some box first holds m."""
    boxes, target = [0] * int(k.atom.value), int(m.atom.value)
    placed = 0
    while max(boxes) < target:
        boxes[boxes.index(min(boxes))] += 1
        placed += 1
    return str(placed)


def _force_parity(rng: random.Random) -> Case:
    """15.7 `force_box_at_least_k` (seeds 1-400): 1 to 10 boxes (one box is a degenerate draw the lane drops),
    a target of 2 to 6, boxes first in all three templates."""
    k, m = rng.randint(2, 10), rng.randint(2, 6)
    q = rng.choice((f"Using generalized pigeonhole, how many objects force a box among {k} to reach {m}?",
                    f"With {k} boxes, how many objects force some box to hold at least {m}?",
                    f"How many objects guarantee that one of {k} boxes contains at least {m}?"))
    return Case(q, "pigeonhole_force(n1, n2)")


@register
def pigeonhole_force() -> Op:
    return _op("pigeonhole_force", (("k", T("Int")), ("m", T("Int"))), INT,
               (Emitter("k * (m - 1) + 1", _force_formula),
                Emitter("least N with ceil(N / k) >= m", _force_search)),
               "int",
               "how many `objects force` some box among k to hold `at least` m (generalized `pigeonhole`): one more than "
               "k boxes of m − 1 each, or the least N whose guaranteed load reaches m",
               ("objects force", "at least", "pigeonhole"),
               _force_parity, _force_reference)


# ---------------------------------------------------------------- a coefficient of (1 - x)^e (15.14)


def _npc_args(k, a, e) -> str:
    """The magnitude of the exponent, as text; not applicable unless the base is `1 - x` and the exponent negative."""
    _at_least(k, 0, "a coefficient index")
    if _int(a) != 1:
        raise NotApplicable(f"the base is {a.atom.text} − x, not 1 − x")
    if _int(e) >= 0:
        raise NotApplicable(f"the exponent {_int(e)} is not negative: (1 − x)^e is a polynomial")
    return str(-_int(e))


def _npc_comb(k, a, e) -> Prog:
    m = _npc_args(k, a, e)
    return Prog((), f"math.comb({k.py} + {m} - 1, {m} - 1)")


def _npc_binomial(k, a, e) -> Prog:
    m = _npc_args(k, a, e)
    return Prog((), f"sympy.binomial({k.py} + {m} - 1, {k.py})")


def _npc_general(k, a, e) -> Prog:
    """(1 − x)^e = Σ binomial(e, j) (−x)^j, with sympy's binomial at a negative upper argument."""
    _npc_args(k, a, e)
    return Prog((), f"(-{a.py}) ** {k.py} * sympy.binomial({e.py}, {k.py})")


def _npc_reference(k, a, e) -> str:
    x = sympy.Symbol("x")
    kk = int(k.atom.value)
    return str(sympy.series((int(a.atom.value) - x) ** int(e.atom.value), x, 0, kk + 1).removeO().coeff(x, kk))


def _npc_parity(rng: random.Random) -> Case:
    """15.14's `[x^k]` template (seeds 1-400): k = 2..12, the exponent −2, −3 or −4."""
    k, m = rng.randint(2, 12), rng.randint(2, 4)
    return Case(f"Find $[x^{{{k}}}]\\,(1-x)^{{-{m}}}$.", "neg_power_coeff(n1, n2, n3)")


@register
def neg_power_coeff() -> Op:
    return _op("neg_power_coeff", (("k", T("Int")), ("a", T("Int")), ("e", T("Int"))), INT,
               (Emitter("math.comb(k + m - 1, m - 1)", _npc_comb), Emitter("sympy.binomial(k + m - 1, k)", _npc_binomial),
                Emitter("(-1) ** k * sympy.binomial(e, k)", _npc_general)),
               "int",
               "`[x^k]` of (1 − x)^e with e = −m: the coefficient extraction the transcriber cannot read as a span "
               "(`\\,`), served from the question's numbers: multisets of size k from m kinds (stars and bars), or the "
               "generalized binomial coefficient at the negative exponent",
               ("[x^k]",),
               _npc_parity, _npc_reference)


# ---------------------------------------------------------------- the band-20 sibling counts


def _orderings_fact(n) -> Prog:
    _at_least(n, 1, "a board side")
    return Prog((), f"math.factorial({n.py})")


def _orderings_sympy(n) -> Prog:
    _at_least(n, 1, "a board side")
    return Prog((), f"sympy.factorial({n.py})")


def _orderings_perm(n) -> Prog:
    _at_least(n, 1, "a board side")
    return Prog((), f"math.perm({n.py})")


def _orderings_count(n) -> Prog:
    _small(math.factorial(_at_least(n, 1, "a board side")))
    return Prog((), f"len(list(itertools.permutations(range({n.py}))))")


def _orderings_reference(n) -> str:
    out = 1
    for i in range(2, int(n.atom.value) + 1):
        out *= i
    return str(out)


def _orderings_parity(rng: random.Random) -> Case:
    """20.1's n = 1..8 (the sibling keeps the origin draw's n; n = 0 asks for no board)."""
    n = rng.randint(1, 8)
    return Case(rng.choice((f"A square chessboard has side length {n}. In how many ways can that many non-attacking "
                            "rooks be placed on the board?",
                            f"In how many ways can {n} non-attacking rooks be placed on an {n}×{n} board?")),
                "orderings(n1)")


@register
def orderings() -> Op:
    return _op("orderings", (("n", T("Int")),), INT,
               (Emitter("math.factorial(n)", _orderings_fact), Emitter("sympy.factorial(n)", _orderings_sympy),
                Emitter("math.perm(n)", _orderings_perm), Emitter("count itertools.permutations(range(n))", _orderings_count)),
               "int",
               "placements of n `non-attacking rooks` on an n×n board, one per row and column: the orderings of n "
               "columns, n!",
               ("non-attacking rooks",),
               _orderings_parity, _orderings_reference)


def _necklace_args(n, c) -> None:
    _at_least(n, 2, "a bead count")
    _at_least(c, 2, "a color count")


def _necklace_gcd(n, c) -> Prog:
    _necklace_args(n, c)
    return Prog((), f"sum({c.py} ** math.gcd({n.py}, r) for r in range({n.py})) // {n.py}")


def _necklace_totient(n, c) -> Prog:
    _necklace_args(n, c)
    return Prog((), f"sum(sympy.totient(d) * {c.py} ** ({n.py} // d) for d in sympy.divisors({n.py})) // {n.py}")


def _necklace_count(n, c) -> Prog:
    _necklace_args(n, c)
    _small(int(c.atom.value) ** int(n.atom.value))
    return Prog((), expr(f"len({{min(s[i:] + s[:i] for i in range({n.py})) for s in "
                         f"itertools.product(range({c.py}), repeat={n.py})}})"))


def _necklace_reference(n, c) -> str:
    """Burnside over the cycles of each rotation, found by walking the permutation (the emitters use gcd or totient)."""
    size, colors = int(n.atom.value), int(c.atom.value)
    total = 0
    for r in range(size):
        seen, cycles = set(), 0
        for start in range(size):
            if start not in seen:
                cycles += 1
                i = start
                while i not in seen:
                    seen.add(i)
                    i = (i + r) % size
        total += colors ** cycles
    return str(total // size)


def _necklace_parity(rng: random.Random) -> Case:
    """20.2 and 20.3: n = 2..8 beads, 2..10 colors (one color and one bead are the meta questions' edges, which a
    sibling question does not ask)."""
    n, c = rng.randint(2, 8), rng.choice((2, 3, 4, 9, 10))
    q = rng.choice((f"{n} beads are arranged in a circle and each is painted with one of {c} colors. How many color "
                    "patterns are there, counting two patterns the same when one is a rotation of the other?",
                    f"{n} keys hang on a circular keyring and each is painted with one of {c} colors. How many color "
                    "patterns are there, counting two patterns the same when one is a rotation of the other?"))
    return Case(q, "necklaces(n1, n2)")


@register
def necklaces() -> Op:
    return _op("necklaces", (("n", T("Int")), ("c", T("Int"))), INT,
               (Emitter("Burnside: sum of c^gcd(n, r) over r, over n", _necklace_gcd),
                Emitter("sum over d | n of totient(d) c^(n/d), over n", _necklace_totient),
                Emitter("count the least rotation of every coloring", _necklace_count)),
               "int",
               "`color patterns` of n beads in a circle `counting two patterns the same` when one is a `rotation` of the "
               "other: Burnside's average of the colorings each rotation fixes",
               ("color patterns", "counting two patterns the same", "rotation"),
               _necklace_parity, _necklace_reference)


def _cycle_args(n, c) -> None:
    _at_least(n, 3, "a cycle length")
    _at_least(c, 2, "a color count")


def _cycle_polynomial(n, c) -> Prog:
    _cycle_args(n, c)
    return Prog((), f"({c.py} - 1) ** {n.py} + (-1) ** {n.py} * ({c.py} - 1)")


def _cycle_count(n, c) -> Prog:
    _cycle_args(n, c)
    _small(int(c.atom.value) ** int(n.atom.value))
    return Prog((), expr(f"sum(1 for s in itertools.product(range({c.py}), repeat={n.py}) "
                         f"if all(s[i] != s[i - 1] for i in range({n.py})))"))


def _cycle_walks(n, c) -> Prog:
    """A proper coloring of C_n is a closed walk of length n in the complete graph on the c colors: the trace of the
    n-th power of its adjacency matrix (W-LIBFIRST: `.trace()`, kept since 2026-11-07, replaces the flat slice
    `[::c + 1]` of the power that stood in for it)."""
    _cycle_args(n, c)
    return Prog((), expr(f"(sympy.Matrix([[int(i != j) for j in range({c.py})] for i in range({c.py})]) ** {n.py})"
                         ".trace()"))


def _cycle_reference(n, c) -> str:
    """Closed walks of length n in the complete graph on c colors (a dynamic program over the first color)."""
    size, colors = int(n.atom.value), int(c.atom.value)
    same, other = 1, 0  # colorings of a path ending in the first vertex's color, or in another one (per color)
    for _ in range(size - 1):
        same, other = other * (colors - 1), same + other * (colors - 2)
    return str(colors * other * (colors - 1))


def _cycle_parity(rng: random.Random) -> Case:
    """20.4's n = 3..12 (a cycle needs 3 vertices) and its 2..10 colors."""
    n, c = rng.randint(3, 12), rng.choice((2, 3, 4, 9, 10))
    return Case(rng.choice((f"A cycle graph has {n} vertices. In how many ways can they be colored using {c} colors so "
                            "that no two adjacent vertices share a color?",
                            f"In how many ways can the {n} vertices of a cycle be colored with {c} colors so that no two "
                            "adjacent vertices share a color?")),
                "cycle_colorings(n1, n2)")


@register
def cycle_colorings() -> Op:
    return _op("cycle_colorings", (("n", T("Int")), ("c", T("Int"))), INT,
               (Emitter("(c - 1)^n + (-1)^n (c - 1)", _cycle_polynomial),
                Emitter("count colorings with unequal neighbours", _cycle_count),
                Emitter("closed walks: the diagonal of the n-th power of K_c's adjacency matrix", _cycle_walks)),
               "int",
               "colorings of a `cycle` of n vertices with c colors so that `no two adjacent vertices share a color`: the "
               "chromatic polynomial of C_n, a count over every coloring, or the closed walks of length n in K_c",
               ("cycle", "no two adjacent vertices share a color"),
               _cycle_parity, _cycle_reference)


def _multiset_args(n, k) -> None:
    _at_least(n, 1, "a ball count")
    _at_least(k, 2, "a box count")


def _multiset_comb(n, k) -> Prog:
    _multiset_args(n, k)
    return Prog((), f"math.comb({n.py} + {k.py} - 1, {k.py} - 1)")


def _multiset_binomial(n, k) -> Prog:
    _multiset_args(n, k)
    return Prog((), f"sympy.binomial({n.py} + {k.py} - 1, {n.py})")


def _multiset_rising(n, k) -> Prog:
    _multiset_args(n, k)
    return Prog((), f"sympy.rf({k.py}, {n.py}) / sympy.factorial({n.py})")


def _multiset_count(n, k) -> Prog:
    _multiset_args(n, k)
    _small(math.comb(int(n.atom.value) + int(k.atom.value) - 1, int(n.atom.value)))
    return Prog((), f"len(list(itertools.combinations_with_replacement(range({k.py}), {n.py})))")


def _multiset_reference(n, k) -> str:
    """Placements box by box: ways[j] counts the fillings of the boxes so far that use j balls."""
    balls, boxes = int(n.atom.value), int(k.atom.value)
    ways = [1] + [0] * balls
    for _ in range(boxes - 1):
        ways = [sum(ways[: j + 1]) for j in range(balls + 1)]
    return str(sum(ways))


def _multiset_parity(rng: random.Random) -> Case:
    """20.8's n = 1..20 balls and 2..10 boxes."""
    n, k = rng.randint(1, 20), rng.choice((2, 3, 4, 9, 10))
    return Case(rng.choice((f"{n} identical balls are placed into {k} distinct boxes. In how many ways can this be done?",
                            f"In how many ways can {n} identical balls be placed into {k} distinct boxes?")),
                "multisets(n1, n2)")


@register
def multisets() -> Op:
    return _op("multisets", (("n", T("Int")), ("k", T("Int"))), INT,
               (Emitter("math.comb(n + k - 1, k - 1)", _multiset_comb), Emitter("sympy.binomial(n + k - 1, n)", _multiset_binomial),
                Emitter("sympy.rf(k, n) / sympy.factorial(n)", _multiset_rising),
                Emitter("count itertools.combinations_with_replacement", _multiset_count)),
               "int",
               "ways to put n `identical balls` into k `distinct boxes`: the multisets of size n from k kinds (stars and "
               "bars), by the binomial coefficient, the rising factorial, or a count",
               ("identical balls", "distinct boxes"),
               _multiset_parity, _multiset_reference)


def _distinct_args(n) -> int:
    v = _at_least(n, 1, "a total")
    if v > 20:
        raise NotApplicable(f"2^{v} subsets are too many to enumerate")
    return v


def _distinct_combinations(n) -> Prog:
    _distinct_args(n)
    return Prog((), expr(f"sum(1 for k in range(1, {n.py} + 1) for c in itertools.combinations(range(1, {n.py} + 1), k) "
                         f"if sum(c) == {n.py})"))


def _distinct_choices(n) -> Prog:
    _distinct_args(n)
    return Prog((), expr(f"sum(1 for s in itertools.product((0, 1), repeat={n.py}) "
                         f"if sum(i * b for i, b in zip(range(1, {n.py} + 1), s)) == {n.py})"))


def _distinct_reference(n) -> str:
    """Each part used at most once: a 0/1 knapsack count over the parts 1..n."""
    total = int(n.atom.value)
    ways = [1] + [0] * total
    for part in range(1, total + 1):
        for s in range(total, part - 1, -1):
            ways[s] += ways[s - part]
    return str(ways[total])


def _distinct_parity(rng: random.Random) -> Case:
    """20.9's n = 1..20."""
    n = rng.randint(1, 20)
    return Case(rng.choice((f"{n} is written as a sum of distinct positive integers, disregarding order. In how many ways "
                            "can this be done?",
                            f"In how many ways can {n} be written as a sum of distinct positive integers, disregarding order?")),
                "distinct_partitions(n1)")


@register
def distinct_partitions() -> Op:
    return _op("distinct_partitions", (("n", T("Int")),), INT,
               (Emitter("count subsets of 1..n that sum to n", _distinct_combinations),
                Emitter("count 0/1 choices of the parts 1..n that sum to n", _distinct_choices)),
               "int",
               "ways to write n as a `sum of distinct positive integers`, `disregarding order`: the subsets of 1..n "
               "whose sum is n. `sympy.npartitions` counts the ordinary partitions, another sequence",
               ("sum of distinct positive integers", "disregarding order"),
               _distinct_parity, _distinct_reference)


def _choose_args(n, k) -> tuple:
    v, w = _at_least(n, 1, "a set size"), _at_least(k, 1, "a subset size")
    if w > v:
        raise NotApplicable(f"a {w}-element subset of a {v}-element set")
    return v, w


def _choose_comb(n, k) -> Prog:
    _choose_args(n, k)
    return Prog((), f"math.comb({n.py}, {k.py})")


def _choose_binomial(n, k) -> Prog:
    _choose_args(n, k)
    return Prog((), f"sympy.binomial({n.py}, {k.py})")


def _choose_factorials(n, k) -> Prog:
    _choose_args(n, k)
    return Prog((), f"math.factorial({n.py}) // (math.factorial({k.py}) * math.factorial({n.py} - {k.py}))")


def _choose_count(n, k) -> Prog:
    _small(math.comb(*_choose_args(n, k)))
    return Prog((), f"len(list(itertools.combinations(range({n.py}), {k.py})))")


def _choose_reference(n, k) -> str:
    """Pascal's rule, row by row."""
    row = [1]
    for _ in range(int(n.atom.value)):
        row = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]
    return str(row[int(k.atom.value)])


def _choose_parity(rng: random.Random) -> Case:
    """20.14's sets of 2..100 elements (the sibling keeps the origin draw's n) and subsets of 2..10 (colors = 1
    gives `k = 1`, which a sibling question does not ask)."""
    n = rng.randint(2, 12) if rng.random() < 0.5 else rng.randint(13, 100)
    k = rng.randint(2, min(10, n))
    if rng.random() < 0.5:
        return Case(f"A set has {n} elements. How many {k}-element subsets does it have?", "choose(n1, n2)")
    return Case(f"How many {k}-element subsets does a set of {n} elements have?", "choose(n2, n1)")


@register
def choose() -> Op:
    return _op("choose", (("n", T("Int")), ("k", T("Int"))), INT,
               (Emitter("math.comb(n, k)", _choose_comb), Emitter("sympy.binomial(n, k)", _choose_binomial),
                Emitter("n! / (k! (n - k)!)", _choose_factorials), Emitter("count itertools.combinations", _choose_count)),
               "int",
               "how many `k-element subsets` an n-element set has: the binomial coefficient, by `math.comb`, "
               "`sympy.binomial`, factorials, or a count",
               ("k-element subsets",),
               _choose_parity, _choose_reference)


def _range_args(a, b) -> None:
    lo, hi = _at_least(a, 1, "a lower end"), _int(b)
    if hi < lo:
        raise NotApplicable(f"the range from {lo} to {hi} is empty")


def _range_formula(a, b) -> Prog:
    _range_args(a, b)
    return Prog((), f"{b.py} - {a.py} + 1")


def _range_len(a, b) -> Prog:
    _range_args(a, b)
    return Prog((), f"len(range({a.py}, {b.py} + 1))")


def _range_reference(a, b) -> str:
    count, i = 0, int(a.atom.value)
    while i <= int(b.atom.value):
        count, i = count + 1, i + 1
    return str(count)


def _range_parity(rng: random.Random) -> Case:
    """20.15's ranges end at n = 1..10; the sibling states both ends (1 to n), and parity also moves the start."""
    a = rng.randint(1, 10)
    b = rng.randint(a, 40)
    return Case(rng.choice((f"How many integers lie in the range from {a} to {b}, inclusive?",
                            f"Count the integers from {a} to {b}, inclusive.")),
                "count_in_range(n1, n2)")


@register
def count_in_range() -> Op:
    return _op("count_in_range", (("a", T("Int")), ("b", T("Int"))), INT,
               (Emitter("b - a + 1", _range_formula), Emitter("len(range(a, b + 1))", _range_len)),
               "int",
               "how many `integers` lie in the range from a to b `inclusive`: b − a + 1, or the length of the Python range",
               ("integers", "inclusive"),
               _range_parity, _range_reference)


# ---------------------------------------------------------------- probability (band 31)


def _union_args(o, a, b, ab) -> None:
    omega, x, y, xy = (_at_least(t, 0, "a count") for t in (o, a, b, ab))
    if omega < 1 or xy > min(x, y) or x + y - xy > omega:
        raise NotApplicable(f"no events with |Ω|={omega}, |A|={x}, |B|={y}, |A∩B|={xy}")


def _union_sympy(o, a, b, ab) -> Prog:
    _union_args(o, a, b, ab)
    return Prog((), f"sympy.Rational({a.py} + {b.py} - {ab.py}, {o.py})")


def _union_fraction(o, a, b, ab) -> Prog:
    _union_args(o, a, b, ab)
    return Prog((), f"Fraction({a.py} + {b.py} - {ab.py}, {o.py})")


def _union_terms(o, a, b, ab) -> Prog:
    """P(A) + P(B) − P(A∩B), three probabilities."""
    _union_args(o, a, b, ab)
    return Prog((), f"Fraction({a.py}, {o.py}) + Fraction({b.py}, {o.py}) - Fraction({ab.py}, {o.py})")


def _union_reference(o, a, b, ab) -> str:
    """Two explicit events in range(|Ω|) that overlap in |A∩B| outcomes; the union counted as a set."""
    x, y, xy = int(a.atom.value), int(b.atom.value), int(ab.atom.value)
    first, second = set(range(x)), set(range(x - xy, x - xy + y))
    return _ratio(len(first | second), int(o.atom.value))


def _union_parity(rng: random.Random) -> Case:
    """31.2 (seeds 1-400): |Ω| = 8..20, |A| = 1..18 and |B| = 1..19 with the union inside Ω, |A∩B| = 0..min."""
    omega = rng.randint(8, 20)
    while True:
        a, b = rng.randint(1, min(18, omega - 1)), rng.randint(1, omega - 1)
        ab = rng.randint(max(0, a + b - omega), min(a, b))
        if a + b - ab <= omega:
            break
    data = f"|Ω|={omega}; |A|={a}; |B|={b}; |A∩B|={ab}"
    return Case(_frame_31(rng, "Compute P(A∪B) from the finite event counts.", "union probability", data, True),
                "union_probability(n1, n2, n3, n4)")


@register
def union_probability() -> Op:
    return _op("union_probability", (("o", T("Int")), ("a", T("Int")), ("b", T("Int")), ("ab", T("Int"))), RATIONAL,
               (Emitter("sympy.Rational(|A| + |B| - |A∩B|, |Ω|)", _union_sympy),
                Emitter("Fraction(|A| + |B| - |A∩B|, |Ω|)", _union_fraction),
                Emitter("P(A) + P(B) - P(A∩B) as Fractions", _union_terms)),
               "rational",
               "`P(A∪B)` (the `union probability`) of two events of a finite sample space from their counts: "
               "inclusion-exclusion over |Ω|",
               ("P(A∪B)", "union probability"),
               _union_parity, _union_reference)


def _cond_args(ab, b) -> None:
    x, y = _at_least(ab, 0, "a count"), _at_least(b, 1, "|B|")  # |B| = 0: `undefined`, which the lane excludes
    if x > y:
        raise NotApplicable(f"|A∩B|={x} exceeds |B|={y}")


def _cond_sympy(ab, b) -> Prog:
    _cond_args(ab, b)
    return Prog((), f"sympy.Rational({ab.py}, {b.py})")


def _cond_fraction(ab, b) -> Prog:
    _cond_args(ab, b)
    return Prog((), f"Fraction({ab.py}, {b.py})")


def _cond_reference(ab, b) -> str:
    """The share of B's outcomes that also lie in A, counted over an explicit B."""
    inside = [i < int(ab.atom.value) for i in range(int(b.atom.value))]
    return _ratio(sum(inside), len(inside))


def _cond_parity(rng: random.Random) -> Case:
    """31.3: |B| = 1..12 (|B| = 0 is the excluded `undefined` draw), |A∩B| = 0..|B|."""
    b = rng.randint(1, 12)
    data = f"|A∩B|={rng.randint(0, b)}; |B|={b}"
    return Case(_frame_31(rng, "Compute the conditional probability P(A|B).", "conditional probability", data, True),
                "conditional_probability(n1, n2)")


@register
def conditional_probability() -> Op:
    return _op("conditional_probability", (("ab", T("Int")), ("b", T("Int"))), RATIONAL,
               (Emitter("sympy.Rational(|A∩B|, |B|)", _cond_sympy), Emitter("Fraction(|A∩B|, |B|)", _cond_fraction)),
               "rational",
               "the `conditional probability` `P(A|B)` in a finite sample space: |A∩B| / |B|",
               ("conditional probability", "P(A|B)"),
               _cond_parity, _cond_reference)


def _bayes_values(prior, likelihood) -> tuple:
    p, w = _ints(prior, 2), _ints(likelihood, 2)
    if min(p + w) < 0 or p[0] * w[0] + p[1] * w[1] == 0:
        raise NotApplicable("no posterior: the data has probability 0 under both hypotheses")  # the excluded `undefined`
    return p, w


def _bayes_zip(prior, likelihood, number: str) -> Prog:
    _bayes_values(prior, likelihood)
    return Prog((f"joint = [p * l for p, l in zip({prior.ordered()}, {likelihood.ordered()})]",),
                f"{number}(joint[0], sum(joint))")


def _bayes_zip_fraction(prior, likelihood) -> Prog:
    return _bayes_zip(prior, likelihood, "Fraction")


def _bayes_zip_sympy(prior, likelihood) -> Prog:
    return _bayes_zip(prior, likelihood, "sympy.Rational")


def _bayes_products(prior, likelihood) -> Prog:
    """P(A)P(D|A) / (P(A)P(D|A) + P(B)P(D|B)), the first product bound (it is read twice). A factor 1 would fold
    away (N-45): in the first product it leaves `joint` bound to a numeral (L28), in the second a bare number whose
    role the program no longer shows. The emitter steps aside on both."""
    (p1, p2), (l1, l2) = _bayes_values(prior, likelihood)
    if 1 in (p1, l1, p2, l2):
        raise NotApplicable("a factor 1 in a product folds away (N-45)")
    return Prog((f"joint = {p1} * {l1}",), f"sympy.Rational(joint, joint + {p2} * {l2})")


def _bayes_reference(prior, likelihood) -> str:
    """Normalize the prior first, then weigh it by the likelihoods (the emitters never normalize the prior)."""
    p, w = _ints(prior, 2), _ints(likelihood, 2)
    pa, pb = Fraction(p[0], sum(p)), Fraction(p[1], sum(p))
    post = pa * w[0] / (pa * w[0] + pb * w[1])
    return _ratio(post.numerator, post.denominator)


def _bayes_parity(rng: random.Random) -> Case:
    """31.4: prior entries 1..5, likelihood entries 0..5, not both 0 (the excluded `undefined` draw)."""
    p = [rng.randint(1, 5), rng.randint(1, 5)]
    while True:
        w = [rng.randint(0, 5), rng.randint(0, 5)]
        if w != [0, 0]:
            break
    data = f"prior=[{p[0]},{p[1]}]; likelihood=[{w[0]},{w[1]}]"
    core = "Compute the finite Bayes posterior P(A∣D) for hypothesis A."
    return Case(_frame_31(rng, core, "Bayes update", data, False), "bayes_posterior(d1, d2)")


@register
def bayes_posterior() -> Op:
    return _op("bayes_posterior", (("prior", T("Structure")), ("likelihood", T("Structure"))), RATIONAL,
               (Emitter("the joint weights over zip, normalized by Fraction", _bayes_zip_fraction),
                Emitter("the joint weights over zip, normalized by sympy.Rational", _bayes_zip_sympy),
                Emitter("P(A)P(D|A) over the sum of both products", _bayes_products)),
               "rational",
               "the `Bayes posterior` of the first hypothesis `for hypothesis A` from a `prior` and a `likelihood` over two "
               "hypotheses: its joint weight over the sum of the joint weights",
               ("Bayes posterior", "for hypothesis A", "prior", "likelihood"),
               _bayes_parity, _bayes_reference)


INDEPENDENT = ("independent", "dependent")


def _indep_args(o, a, b, ab) -> None:
    _union_args(o, a, b, ab)


def _indep_fraction(o, a, b, ab) -> Prog:
    _indep_args(o, a, b, ab)
    cond = f"Fraction({ab.py}, {o.py}) == Fraction({a.py}, {o.py}) * Fraction({b.py}, {o.py})"
    return Prog((), expr(f"{INDEPENDENT[0]!r} if {cond} else {INDEPENDENT[1]!r}"))


def _indep_sympy(o, a, b, ab) -> Prog:
    _indep_args(o, a, b, ab)
    cond = f"sympy.Rational({ab.py}, {o.py}) == sympy.Rational({a.py}, {o.py}) * sympy.Rational({b.py}, {o.py})"
    return Prog((), expr(f"{INDEPENDENT[0]!r} if {cond} else {INDEPENDENT[1]!r}"))


def _indep_counts(o, a, b, ab) -> Prog:
    """|A∩B| · |Ω| = |A| · |B|: the product rule with both sides times |Ω|²."""
    _indep_args(o, a, b, ab)
    return Prog((), expr(f"{INDEPENDENT[0]!r} if {ab.py} * {o.py} == {a.py} * {b.py} else {INDEPENDENT[1]!r}"))


def _indep_reference(o, a, b, ab) -> str:
    """P(A|B) = P(A), the conditional form (the emitters test the product form)."""
    omega, x, y, xy = (int(t.atom.value) for t in (o, a, b, ab))
    return INDEPENDENT[0] if Fraction(xy, y) == Fraction(x, omega) else INDEPENDENT[1]


def _indep_parity(rng: random.Random) -> Case:
    """31.5: |Ω| = 4..16 (even sizes, as the generator draws), |A|, |B| = 2..12, |A∩B| = 0..min; about half
    independent (seeds 1-400: 180 independent, 220 dependent)."""
    while True:
        omega = rng.choice((4, 6, 8, 9, 10, 12, 16))
        a, b = rng.randint(2, min(12, omega - 1)), rng.randint(2, min(12, omega - 1))
        if rng.random() < 0.5 and (a * b) % omega == 0 and a * b // omega <= min(a, b):
            ab = a * b // omega
        else:
            ab = rng.randint(max(0, a + b - omega), min(a, b))
        if a + b - ab <= omega:
            break
    data = f"|Ω|={omega}; |A|={a}; |B|={b}; |A∩B|={ab}"
    core = "Decide whether the two finite events A and B are independent."
    return Case(_frame_31(rng, core, "event independence", data, True), "independent_events(n1, n2, n3, n4)")


@register
def independent_events() -> Op:
    return _op("independent_events", (("o", T("Int")), ("a", T("Int")), ("b", T("Int")), ("ab", T("Int"))), LABEL,
               (Emitter("P(A∩B) == P(A) P(B) by Fraction", _indep_fraction),
                Emitter("P(A∩B) == P(A) P(B) by sympy.Rational", _indep_sympy),
                Emitter("|A∩B| |Ω| == |A| |B|", _indep_counts)),
               "label",
               "whether two events of a finite sample space are `independent` (`event independence`): P(A∩B) = P(A)P(B); "
               "prints the 31.5 labels",
               ("independent", "event independence"),
               _indep_parity, _indep_reference)


def _list_bound(a, default: str, size: int) -> tuple:
    """(name, line): a list structure the program reads several times, bound once under the question's name."""
    _ints(a, size)
    name = _name(a, default)
    return name, f"{name} = {a.ordered()}"


def _var_mean(values) -> Prog:
    """The mean squared deviation; the mean is written inside the sum (a name read once is not bound, L28)."""
    v, line = _list_bound(values, "values", 3)
    (x,) = fresh({v}, "x")
    return Prog((line,), f"sum(({x} - sympy.Rational(sum({v}), len({v}))) ** 2 for {x} in {v}) / len({v})")


def _var_sums(values) -> Prog:
    v, line = _list_bound(values, "values", 3)
    (x,) = fresh({v}, "x")
    return Prog((line,), f"Fraction(len({v}) * sum({x} ** 2 for {x} in {v}) - sum({v}) ** 2, len({v}) ** 2)")


def _var_moments(values) -> Prog:
    v, line = _list_bound(values, "values", 3)
    (x,) = fresh({v}, "x")
    return Prog((line,), f"Fraction(sum({x} ** 2 for {x} in {v}), len({v})) - Fraction(sum({v}), len({v})) ** 2")


def _var_reference(values) -> str:
    """The pairwise form: the mean of (x_i − x_j)² / 2 over all ordered pairs (no mean is formed)."""
    xs = _ints(values)
    n = len(xs)
    total = sum((x - y) ** 2 for x in xs for y in xs)
    return _ratio(total, 2 * n * n)


def _var_parity(rng: random.Random) -> Case:
    """31.7: three values 0..9."""
    vals = [rng.randint(0, 9) for _ in range(3)]
    data = f"values=[{','.join(map(str, vals))}]"
    return Case(_frame_31(rng, "Compute the exact population variance of the finite list.", "variance", data, False),
                "population_variance(d1)")


@register
def population_variance() -> Op:
    return _op("population_variance", (("values", T("Structure")),), RATIONAL,
               (Emitter("mean squared deviation from a sympy.Rational mean", _var_mean),
                Emitter("(n Σx² − (Σx)²) / n² as a Fraction", _var_sums),
                Emitter("E[X²] − E[X]² as Fractions", _var_moments)),
               "rational",
               "the exact `population variance` of a `finite list`: the mean squared deviation from the mean (n in the "
               "denominator, not n − 1)",
               ("population variance", "finite list"),
               _var_parity, _var_reference)


def _p_bound(a, b, number: str) -> str:
    """`p = <number>(a, b)`: a probability the program reads twice."""
    num, den = _at_least(a, 0, "a numerator"), _at_least(b, 1, "a denominator")
    if num > den:
        raise NotApplicable(f"{num}/{den} is not a probability")
    return f"p = {number}({a.py}, {b.py})"


def _binom_args(n, k) -> None:
    if _at_least(k, 0, "a success count") > _at_least(n, 1, "a trial count"):
        raise NotApplicable("more successes than trials")


def _binom_sympy(n, k, a, b) -> Prog:
    _binom_args(n, k)
    return Prog((_p_bound(a, b, "sympy.Rational"),),
                f"sympy.binomial({n.py}, {k.py}) * p ** {k.py} * (1 - p) ** ({n.py} - {k.py})")


def _binom_comb(n, k, a, b) -> Prog:
    _binom_args(n, k)
    return Prog((_p_bound(a, b, "Fraction"),), f"math.comb({n.py}, {k.py}) * p ** {k.py} * (1 - p) ** ({n.py} - {k.py})")


def _binom_outcomes(n, k, a, b) -> Prog:
    """The probability of every 0/1 outcome sequence with k successes, summed (the definition over outcomes)."""
    _binom_args(n, k)
    return Prog((_p_bound(a, b, "Fraction"),),
                expr(f"sum(p ** sum(s) * (1 - p) ** ({n.py} - sum(s)) for s in itertools.product((0, 1), repeat={n.py}) "
                     f"if sum(s) == {k.py})"))


def _binom_reference(n, k, a, b) -> str:
    """The distribution of X built one trial at a time (a convolution of Bernoulli laws), read at k."""
    p = Fraction(int(a.atom.value), int(b.atom.value))
    dist = [Fraction(1)]
    for _ in range(int(n.atom.value)):
        dist = [(dist[j] if j < len(dist) else 0) * (1 - p) + (dist[j - 1] * p if j >= 1 else 0) for j in range(len(dist) + 1)]
    v = dist[int(k.atom.value)]
    return _ratio(v.numerator, v.denominator)


def _binom_parity(rng: random.Random) -> Case:
    """31.8: n = 3..8, k = 1..n−1, p = a/b with b = 2..5 and 1 <= a < b."""
    n = rng.randint(3, 8)
    k = rng.randint(1, n - 1)
    b = rng.randint(2, 5)
    a = rng.randint(1, b - 1)
    data = f"n={n}; k={k}; p={a}/{b}"
    return Case(_frame_31(rng, "Compute the exact binomial probability P(X=k).", "binomial distribution", data, False),
                "binomial_pmf(n1, n2, n3, n4)")


@register
def binomial_pmf() -> Op:
    return _op("binomial_pmf", (("n", T("Int")), ("k", T("Int")), ("a", T("Int")), ("b", T("Int"))), RATIONAL,
               (Emitter("sympy.binomial(n, k) p^k (1 - p)^(n - k)", _binom_sympy),
                Emitter("math.comb(n, k) p^k (1 - p)^(n - k) with a Fraction p", _binom_comb),
                Emitter("sum over the 0/1 outcomes with k successes", _binom_outcomes)),
               "rational",
               "the exact `binomial probability` `P(X=k)` for n trials with success probability p = a/b",
               ("binomial probability", "P(X=k)"),
               _binom_parity, _binom_reference)


def _geom_args(k) -> None:
    _at_least(k, 1, "a trial index")


def _geom_sympy(k, a, b) -> Prog:
    _geom_args(k)
    return Prog((_p_bound(a, b, "sympy.Rational"),), f"(1 - p) ** ({k.py} - 1) * p")


def _geom_fraction(k, a, b) -> Prog:
    _geom_args(k)
    return Prog((_p_bound(a, b, "Fraction"),), f"(1 - p) ** ({k.py} - 1) * p")


def _geom_reference(k, a, b) -> str:
    """The chance the first success has not come before trial k, carried trial by trial."""
    p = Fraction(int(a.atom.value), int(b.atom.value))
    alive = Fraction(1)
    for _ in range(int(k.atom.value) - 1):
        alive -= alive * p
    v = alive * p
    return _ratio(v.numerator, v.denominator)


def _geom_parity(rng: random.Random) -> Case:
    """31.9: k = 2..5, p = a/b with b = 2..5 and 1 <= a < b."""
    k, b = rng.randint(2, 5), rng.randint(2, 5)
    data = f"k={k}; p={rng.randint(1, b - 1)}/{b}"
    core = "Compute the first-success geometric probability P(X=k)."
    return Case(_frame_31(rng, core, "geometric distribution", data, False), "geometric_pmf(n1, n2, n3)")


@register
def geometric_pmf() -> Op:
    return _op("geometric_pmf", (("k", T("Int")), ("a", T("Int")), ("b", T("Int"))), RATIONAL,
               (Emitter("(1 - p)^(k - 1) p, sympy.Rational", _geom_sympy), Emitter("(1 - p)^(k - 1) p, Fraction", _geom_fraction)),
               "rational",
               "the `first-success geometric probability` `P(X=k)`: k − 1 failures, then a success",
               ("first-success geometric probability", "P(X=k)"),
               _geom_parity, _geom_reference)


def _z_args(sigma) -> None:
    _at_least(sigma, 1, "σ")  # σ = 0: `undefined`, which the lane excludes


def _z_sympy(x, mu, sigma) -> Prog:
    _z_args(sigma)
    return Prog((), f"sympy.Rational({x.py} - {mu.py}, {sigma.py})")


def _z_fraction(x, mu, sigma) -> Prog:
    _z_args(sigma)
    return Prog((), f"Fraction({x.py} - {mu.py}, {sigma.py})")


def _z_reference(x, mu, sigma) -> str:
    return _ratio(int(x.atom.value) - int(mu.atom.value), int(sigma.atom.value))


def _z_parity(rng: random.Random) -> Case:
    """31.11 (seeds 1-400): x = −8..20, μ = 1..12, σ = 1..6 (the lane excludes σ = 0, the `undefined` draw, and μ = 0,
    where `x − 0` folds and the program would print a bare value, N-45)."""
    data = f"x={rng.randint(-8, 20)}; μ={rng.randint(1, 12)}; σ={rng.randint(1, 6)}"
    return Case(_frame_31(rng, "Compute the z-score z=(x−μ)/σ.", "z-score", data, True), "z_score(n1, n2, n3)")


@register
def z_score() -> Op:
    return _op("z_score", (("x", T("Int")), ("mu", T("Int")), ("sigma", T("Int"))), RATIONAL,
               (Emitter("sympy.Rational(x - μ, σ)", _z_sympy), Emitter("Fraction(x - μ, σ)", _z_fraction)),
               "rational",
               "the `z-score` of x: its distance from the mean μ in units of σ, (x − μ)/σ",
               ("z-score",),
               _z_parity, _z_reference)


REJECT = ("reject", "fail_to_reject")


def _hyp_args(pn, pd, an, ad) -> None:
    for num, den in ((pn, pd), (an, ad)):
        _at_least(num, 0, "a numerator")
        _at_least(den, 1, "a denominator")
    if Fraction(_int(pn), _int(pd)) == Fraction(_int(an), _int(ad)):
        raise NotApplicable("the p-value equals α: the question does not state the tie rule")  # the lane excludes it


def _hyp_fraction(pn, pd, an, ad) -> Prog:
    _hyp_args(pn, pd, an, ad)
    cond = f"Fraction({pn.py}, {pd.py}) <= Fraction({an.py}, {ad.py})"
    return Prog((), expr(f"{REJECT[0]!r} if {cond} else {REJECT[1]!r}"))


def _hyp_sympy(pn, pd, an, ad) -> Prog:
    _hyp_args(pn, pd, an, ad)
    cond = f"sympy.Rational({pn.py}, {pd.py}) <= sympy.Rational({an.py}, {ad.py})"
    return Prog((), expr(f"{REJECT[0]!r} if {cond} else {REJECT[1]!r}"))


def _hyp_cross(pn, pd, an, ad) -> Prog:
    _hyp_args(pn, pd, an, ad)
    return Prog((), expr(f"{REJECT[0]!r} if {pn.py} * {ad.py} <= {an.py} * {pd.py} else {REJECT[1]!r}"))


def _hyp_reference(pn, pd, an, ad) -> str:
    """Both fractions over the common denominator lcm(pd, ad), then the numerators compared."""
    p_num, p_den, a_num, a_den = (int(t.atom.value) for t in (pn, pd, an, ad))
    common = math.lcm(p_den, a_den)
    return REJECT[0] if p_num * (common // p_den) <= a_num * (common // a_den) else REJECT[1]


def _hyp_parity(rng: random.Random) -> Case:
    """31.13: p = a/b with b in {10, 20, 25, 50, 100}, α = c/d with d in {10, 20, 25}; ties dropped, as the lane does."""
    while True:
        pd, ad = rng.choice((10, 20, 25, 50, 100)), rng.choice((10, 20, 25))
        pn, an = rng.randint(1, pd), rng.randint(1, ad)
        if Fraction(pn, pd) != Fraction(an, ad):
            break
    data = f"p={pn}/{pd}; α={an}/{ad}"
    core = "Compare the p-value to the significance threshold α."
    return Case(_frame_31(rng, core, "hypothesis-test arithmetic", data, True), "hypothesis_decision(n1, n2, n3, n4)")


@register
def hypothesis_decision() -> Op:
    return _op("hypothesis_decision", (("pn", T("Int")), ("pd", T("Int")), ("an", T("Int")), ("ad", T("Int"))), LABEL,
               (Emitter("Fraction(p) <= Fraction(α)", _hyp_fraction), Emitter("sympy.Rational(p) <= sympy.Rational(α)", _hyp_sympy),
                Emitter("p_num α_den <= α_num p_den", _hyp_cross)),
               "label",
               "compare the `p-value` to the `significance threshold α`: reject the null hypothesis when p <= α; prints the "
               "31.13 labels. A p-value equal to α is not served (the question does not state the tie rule)",
               ("p-value", "significance threshold α"),
               _hyp_parity, _hyp_reference)


def _cov_lists(xs, ys) -> tuple:
    """(xs name, ys name, element names, binding lines): the question's names (`xs`, `ys`), the op's when it gives
    none or one name twice, and element names that are neither."""
    a, la = _list_bound(xs, "xs", 3)
    b, lb = _list_bound(ys, "ys", 3)
    if a == b:
        a, b, la, lb = "xs", "ys", f"xs = {xs.ordered()}", f"ys = {ys.ordered()}"
    x, y = fresh({a, b}, "x", "y")
    return a, b, x, y, (la, lb)


def _cov_sums(xs, ys) -> Prog:
    a, b, x, y, lines = _cov_lists(xs, ys)
    return Prog(lines, f"Fraction(len({a}) * sum({x} * {y} for {x}, {y} in zip({a}, {b})) - sum({a}) * sum({b}), len({a}) ** 2)")


def _cov_centered(xs, ys) -> Prog:
    """The mean of the centered products; each mean is written inside the sum (read once, L28)."""
    a, b, x, y, lines = _cov_lists(xs, ys)
    return Prog(lines, f"sum(({x} - sympy.Rational(sum({a}), len({a}))) * ({y} - sympy.Rational(sum({b}), len({b}))) "
                       f"for {x}, {y} in zip({a}, {b})) / len({a})")


def _cov_moments(xs, ys) -> Prog:
    a, b, x, y, lines = _cov_lists(xs, ys)
    return Prog(lines, f"Fraction(sum({x} * {y} for {x}, {y} in zip({a}, {b})), len({a})) - "
                       f"Fraction(sum({a}), len({a})) * Fraction(sum({b}), len({b}))")


def _cov_reference(xs, ys) -> str:
    """The pairwise form: Σ over ordered pairs (i, j) of (x_i − x_j)(y_i − y_j) / (2n²)."""
    u, v = _ints(xs), _ints(ys)
    n = len(u)
    total = sum((u[i] - u[j]) * (v[i] - v[j]) for i in range(n) for j in range(n))
    return _ratio(total, 2 * n * n)


def _cov_parity(rng: random.Random) -> Case:
    """31.14: three pairs, values 0..8."""
    u, v = [rng.randint(0, 8) for _ in range(3)], [rng.randint(0, 8) for _ in range(3)]
    data = f"xs=[{','.join(map(str, u))}]; ys=[{','.join(map(str, v))}]"
    return Case(_frame_31(rng, "Compute the exact covariance Cov(x,y) of the paired sample.", "covariance", data, False),
                "covariance(d1, d2)")


@register
def covariance() -> Op:
    return _op("covariance", (("xs", T("Structure")), ("ys", T("Structure"))), RATIONAL,
               (Emitter("(n Σxy − Σx Σy) / n² as a Fraction", _cov_sums),
                Emitter("mean of the centered products, sympy.Rational means", _cov_centered),
                Emitter("E[XY] − E[X] E[Y] as Fractions", _cov_moments)),
               "rational",
               "the exact `covariance` `Cov(x,y)` of a `paired sample`, as the population covariance (n in the "
               "denominator)",
               ("covariance", "Cov(x,y)", "paired sample"),
               _cov_parity, _cov_reference)
