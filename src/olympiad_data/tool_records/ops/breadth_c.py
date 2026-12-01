r"""Python ops of the verified-goal breadth siblings of bands 80, 82, 83 and 84 (Spec 03, W-VB80).

The Lean ops of these bands are in `ops/lean_breadth_c.py`; these are the lanes that fail the Lean probe of STYLE
§6.1 (the family file `band-80-84-breadth/verified-goal-80-84.md` §2 has each attempt and its error): a measure of a
set or a normalized measure over `ENNReal` leaves `toReal` goals of fraction sums that no fixed tactic closes; Σ pᵢ·eᵢ
over given conditional means is the arithmetic of the data; maps of named elements (`m0`, `P1`) have no Lean carrier
without a renaming; the least-squares statement cannot hold the stated T = Σy; and the number of BFS layers is an
eccentricity the kernel does not decide.

| op | question (stage) | emitters |
|---|---|---|
| `b80_union_measure_k(m1..mk, A, B)` | μ(A∪B) for a measure of k point masses, k = 3, 4, 5 (80.9) | the masses of the atoms in `A \| B` summed; over `A.union(B)`; inclusion-exclusion μ(A) + μ(B) − μ(A∩B) |
| `b80_expectation_k(m1..mk, f1..fk)` | E[X] = ∫X dμ/μ(Ω), k = 2, 3, 4 atoms (80.11) | `sympy.Rational` of the weighted sum over the total, from the tables by atom; from lists with `zip` |
| `b80_partition_expectation(m1, m2, f1, f2, A, B)` | E[X] under μ/μ(A∪B) for a two-set partition (80.16) | Ω = A ∪ B, the weighted sum over Ω over μ(Ω); the same sums over the parts [A, B] |
| `b80_total_expectation(parts)` | E[X] = Σ P(B_i)·E[X\|B_i] (80.15) | `sum` of the products over the pairs; `sympy.Add` of them |
| `b82_identity_law(f, c)` | c = id∘f (82.9) | `c == {i: f[i] for i in f}`; sizes and pointwise |
| `b82_composite(f, g, c)` | c = g∘f (82.10) | `c == {i: g[f[i]] for i in f}`; sizes and pointwise |
| `b82_square(top, right, left, bottom)` | ρ∘τ = β∘λ (82.11) | the two paths as dicts; sizes and pointwise |
| `b82_naturality(Ff, Gf, eta_s, eta_t)` | Gf∘η = η∘Ff (82.14) | the two paths as dicts; sizes and pointwise |
| `b82_factor_through(q, k)` | ∃k̄ with k = k̄∘q (82.15) | equal q-values force equal k-values; the pairs (q(i), k(i)) are no more than q's values |
| `b83_least_squares_grid(t0..t3, y, T)` | (b0, b1) of the least-squares line with T = Σy stated (83.15) | the normal equations with Σy = T; the centred form with ȳ = T/n |
| `b84_bfs_layers_k(lo, u1, w1, .., uk, wk, root)` | the number of BFS layers from a root, k = 2..7 edges (84.11, 84.20) | BFS by levels (`while levels[-1]:`); BFS over a list queue with a depth dict (`for u in queue:`) |

The ops of one family differ only in arity: a Python op takes a fixed parameter list (`ops/compile.py` binds one
reference per parameter), and these stages write their data as prose values (`a=1/2`, `eN`) and dashed edges
(`0-1;1-2`, numbers), not as one structure, so the lane selects the op of the question's size by a `search(...)`
predicate. A band-82 verdict prints the stage's label (R-4). Each op has a parity generator inside its stage's
ranges (`generators/verified_goal_siblings_77_80.py`, `verified_goal_siblings_81_84.py`; DESIGN-GUIDE N-55) and a
reference by a route no emitter takes (N-54): the union by the indicator of membership, the expectation through the
probabilities μ(a)/μ(Ω), the total expectation by exact `Fraction`s one part at a time, the maps by their graphs as
sets of pairs (82.15 by trying every k̄), the least-squares line by `solve_least_squares` with T unused, and the BFS
depth by Bellman-Ford relaxation.
"""
from __future__ import annotations

import itertools
import random
import string
from fractions import Fraction

import sympy

from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.ops import transcribe as TR
from olympiad_data.tool_records.ops.counting import INT, RATIONAL, _ratio
from olympiad_data.tool_records.ops.registry import (
    ArgumentTypeError,
    Case,
    Emitter,
    NotApplicable,
    Op,
    Prog,
    T,
    fresh,
    register,
)

PROSE = T("Expr")  # an `eN` prose value `a=1/2`
STRUCTURE = T("Structure")


def _op(name: str, params: tuple, result, emitters: tuple, comparator: str, why: str, words: tuple, parity,
        reference) -> Op:
    return Op(name=name, params=params, result_type=result, python_emitters=emitters, comparator=comparator, why=why,
              words=words, parity=parity, reference=reference, module="breadth_c")


# ---------------------------------------------------------------- reading the question


def _named(op: str, args: tuple) -> list:
    """[(atom name, Python source, exact value)] of prose values `a=1/2` (eN references)."""
    out = []
    for a in args:
        atom = a.atom
        if not isinstance(atom, TR.ProseSpan) or atom.head != "value" or not atom.name:
            raise ArgumentTypeError(f"{op}: {getattr(atom, 'text', a)!r} is not a prose value `name=v`")
        out.append((atom.name, a.source, Fraction(str(sympy.Rational(atom.value)))))  # source: None in a reference
    return out


def _masses(op: str, args: tuple) -> list:
    """The point masses `mu: a=1, b=3/2, ...`: distinct atom names, every mass nonnegative and the total positive."""
    mu = _named(op, args)
    if len({n for n, _, _ in mu}) != len(mu):
        raise ArgumentTypeError(f"{op}: the masses {[n for n, _, _ in mu]} name an atom twice")
    if any(v < 0 for _, _, v in mu) or sum(v for _, _, v in mu) <= 0:
        raise ArgumentTypeError(f"{op}: the masses {[str(v) for _, _, v in mu]} are not a finite nonzero measure")
    return mu


def _table(pairs: list) -> str:
    """A dict literal of atom name -> Python value, in the question's order: `{'a': 1, 'b': sympy.Rational(3, 2)}`."""
    return "{" + ", ".join(f"{n!r}: {py}" for n, py, _ in pairs) + "}"


def _atom_set(op: str, a) -> set:
    """The atom names of a set structure `A={a,b}` (a dN reference of type Set[Str])."""
    node = a.atom.node if a.type.name == "Structure" else None
    if node is None or node[:2] != ("group", "{") or not node[3] or any(x[:2] != ("atom", "name") for x in node[3]):
        raise ArgumentTypeError(f"{op}: {getattr(a.atom, 'text', a)!r} is not a set of atom names")
    return {x[2] for x in node[3]}


# ---------------------------------------------------------------- parity question text (the generators' notation)


def _srat(x: Fraction) -> str:
    """A rational as the generators write it (`srat`): `3/2`, `−1/2` (U+2212), `4`."""
    s = str(x.numerator if x.denominator == 1 else x)
    return s.replace("-", "−")


def _halves(rng: random.Random, lo: int, hi: int, frac: bool) -> Fraction:
    """An integer in [lo, hi], or with `frac` a multiple of 1/2 in that range."""
    return Fraction(rng.randint(2 * lo, 2 * hi), 2) if frac else Fraction(rng.randint(lo, hi))


def _mu_text(names: str, masses: list) -> str:
    return "mu: " + ", ".join(f"{n}={_srat(m)}" for n, m in zip(names, masses))


def _f_text(names: str, values: list) -> str:
    return "f: " + ", ".join(f"{n}={_srat(v)}" for n, v in zip(names, values))


def _set_text(ids) -> str:
    return "{" + ",".join(ids) + "}"


# ---------------------------------------------------------------- 80.9: the measure of a union


def _union_args(op: str, args: tuple) -> tuple:
    *ms, a, b = args
    mu = _masses(op, ms)
    sa, sb = _atom_set(op, a), _atom_set(op, b)
    names = {n for n, _, _ in mu}
    if not (sa | sb) <= names:
        raise ArgumentTypeError(f"{op}: A ∪ B = {sorted(sa | sb)} is not a set of the atoms {sorted(names)}")
    return mu, a, b


def _union_sum(op: str):
    def build(*args) -> Prog:
        """The masses of the atoms of A | B, each once (the table is read once, so it is written where it is used)."""
        mu, a, b = _union_args(op, args)
        (w,) = fresh(set(), "w")
        return Prog((), f"sum({_table(mu)}[{w}] for {w} in {a.py} | {b.py})")
    return build


def _union_method(op: str):
    def build(*args) -> Prog:
        """The same sum over `A.union(B)`, the set method beside the operator."""
        mu, a, b = _union_args(op, args)
        (w,) = fresh(set(), "w")
        return Prog((), f"sum({_table(mu)}[{w}] for {w} in {a.py}.union({b.py}))")
    return build


def _union_incl_excl(op: str):
    def build(*args) -> Prog:
        mu, a, b = _union_args(op, args)
        an, bn = a.name or "A", b.name or "B"
        if an == bn:
            raise NotApplicable(f"{op}: the two sets share the name {an!r}")
        m, w = fresh({an, bn}, "mu", "w")
        return Prog((f"{m} = {_table(mu)}", f"{an} = {a.py}", f"{bn} = {b.py}"),
                    f"sum({m}[{w}] for {w} in {an}) + sum({m}[{w}] for {w} in {bn}) - "
                    f"sum({m}[{w}] for {w} in {an} & {bn})")
    return build


def _union_reference(op: str):
    def ref(*args) -> str:
        """By the indicator of membership: each atom's mass counts once when it lies in A or in B."""
        mu, a, b = _union_args(op, args)
        sa, sb = _atom_set(op, a), _atom_set(op, b)
        total = sum((v for n, _, v in mu if n in sa or n in sb), Fraction(0))
        return _ratio(total.numerator, total.denominator)
    return ref


def _union_parity(k: int):
    def gen(rng: random.Random) -> Case:
        """80.9: k = 3..5 atoms a.., masses 0..6 or halves 0..6 (half the draws), A an initial run of atoms and B a
        run that reaches the last atom, overlapping A by at most one atom (`_ask_80_9`'s sets)."""
        names = string.ascii_lowercase[:k]
        frac = rng.random() < 0.5
        masses = [_halves(rng, 0, 6, frac) for _ in range(k)]
        if sum(masses) == 0:
            masses[0] = Fraction(1)
        cut = rng.randint(1, k - 1)
        start = cut - rng.choice((0, 1)) if cut > 1 else cut
        a_ids, b_ids = names[:cut], names[start:]
        q = (f"{_mu_text(names, masses)}. Let A={_set_text(a_ids)}, B={_set_text(b_ids)}. Find μ(A∪B).")
        refs = ", ".join(f"e{i}" for i in range(1, k + 1))
        return Case(q, f"b80_union_measure_{k}({refs}, d1, d2)")
    return gen


def _register_union(k: int) -> None:
    name = f"b80_union_measure_{k}"
    params = tuple((f"m{i}", PROSE) for i in range(1, k + 1)) + (("A", STRUCTURE), ("B", STRUCTURE))

    @register
    def _factory() -> Op:
        return _op(name, params, RATIONAL,
                   (Emitter("sum(mu[w] for w in A | B)", _union_sum(name)),
                    Emitter("sum(mu[w] for w in A.union(B))", _union_method(name)),
                    Emitter("mu dict; mu(A) + mu(B) - mu(A & B)", _union_incl_excl(name))),
                   "rational",
                   f"the measure `μ(A∪B)` of a union of atom sets under a measure of {k} point masses (`mu:`): the "
                   "masses of the atoms in A or B, summed once each",
                   ("μ(A∪B)", "mu:"), _union_parity(k), _union_reference(name))


for _k in (3, 4, 5):
    _register_union(_k)


# ---------------------------------------------------------------- 80.11: the expectation under μ/μ(Ω)


def _expect_args(op: str, args: tuple) -> tuple:
    k = len(args) // 2
    mu, f = _masses(op, args[:k]), _named(op, args[k:])
    if [n for n, _, _ in f] != [n for n, _, _ in mu]:
        raise ArgumentTypeError(f"{op}: f's atoms {[n for n, _, _ in f]} are not the masses' {[n for n, _, _ in mu]}")
    return mu, f


def _expect_dicts(op: str):
    def build(*args) -> Prog:
        """The tables μ and f by atom: Σ μ(a)·f(a) over f's atoms, over Σ μ(a)."""
        mu, f = _expect_args(op, args)
        m, fx, w = fresh(set(), "mu", "f", "w")
        return Prog((f"{m} = {_table(mu)}", f"{fx} = {_table(f)}"),
                    f"sympy.Rational(sum({m}[{w}] * {fx}[{w}] for {w} in {fx}), sum({m}[{w}] for {w} in {m}))")
    return build


def _expect_lists(op: str):
    def build(*args) -> Prog:
        mu, f = _expect_args(op, args)
        m, p, x = fresh(set(), "mu", "m", "x")
        return Prog((f"{m} = [{', '.join(py for _, py, _ in mu)}]",),
                    f"sympy.Rational(sum({p} * {x} for {p}, {x} in zip({m}, [{', '.join(py for _, py, _ in f)}])), "
                    f"sum({m}))")
    return build


def _expect_reference(op: str):
    def ref(*args) -> str:
        """Through the probabilities: P(a) = μ(a)/μ(Ω) first, then E[X] = Σ P(a)·f(a)."""
        mu, f = _expect_args(op, args)
        total = sum((v for _, _, v in mu), Fraction(0))
        e = sum((v / total * x for (_, _, v), (_, _, x) in zip(mu, f)), Fraction(0))
        return _ratio(e.numerator, e.denominator)
    return ref


def _expect_parity(k: int):
    def gen(rng: random.Random) -> Case:
        """80.11: k = 2..4 atoms, masses 0..6 (halves on half the draws), f values −3..6 (halves likewise)."""
        names = string.ascii_lowercase[:k]
        masses = [_halves(rng, 0, 6, rng.random() < 0.4) for _ in range(k)]
        if sum(masses) == 0:
            masses[-1] = Fraction(2)
        values = [_halves(rng, -3, 6, rng.random() < 0.3) for _ in range(k)]
        q = (f"{_mu_text(names, masses)}. {_f_text(names, values)}. Treating μ/μ(Ω) as a probability, "
             "find E[X]=∫X dμ/μ(Ω).")
        refs = ", ".join(f"e{i}" for i in range(1, 2 * k + 1))
        return Case(q, f"b80_expectation_{k}({refs})")
    return gen


def _register_expectation(k: int) -> None:
    name = f"b80_expectation_{k}"
    params = tuple((f"m{i}", PROSE) for i in range(1, k + 1)) + tuple((f"f{i}", PROSE) for i in range(1, k + 1))

    @register
    def _factory() -> Op:
        return _op(name, params, RATIONAL,
                   (Emitter("mu, f dicts; sympy.Rational(sum(mu[w] * f[w] for w in f), sum(mu[w] for w in mu))",
                            _expect_dicts(name)),
                    Emitter("mu list; sympy.Rational(sum(m * x for m, x in zip(mu, f)), sum(mu))", _expect_lists(name))),
                   "rational",
                   f"`E[X]=∫X dμ/μ(Ω)` for X = f on {k} point masses, `treating μ/μ(Ω) as a probability`: the "
                   "μ-weighted sum of f over the total mass",
                   ("E[X]=∫X dμ/μ(Ω)", "treating μ/μ(Ω) as a probability"), _expect_parity(k),
                   _expect_reference(name))


for _k in (2, 3, 4):
    _register_expectation(_k)


# ---------------------------------------------------------------- 80.16: the expectation over a two-set partition


def _partition_args(op: str, args: tuple) -> tuple:
    m1, m2, f1, f2, a, b = args
    mu, f = _expect_args(op, (m1, m2, f1, f2))
    sa, sb = _atom_set(op, a), _atom_set(op, b)
    if sa & sb or (sa | sb) != {n for n, _, _ in mu}:
        raise ArgumentTypeError(f"{op}: A = {sorted(sa)}, B = {sorted(sb)} do not partition the atoms")
    return mu, f, a, b


def _partition_omega(op: str):
    def build(*args) -> Prog:
        """Ω = A | B: Σ μ(a)·f(a) over Ω, over μ(Ω) (f's table is read once, so it is written where it is used)."""
        mu, f, a, b = _partition_args(op, args)
        m, om, w = fresh(set(), "mu", "omega", "w")
        return Prog((f"{m} = {_table(mu)}", f"{om} = {a.py} | {b.py}"),
                    f"sympy.Rational(sum({m}[{w}] * {_table(f)}[{w}] for {w} in {om}), sum({m}[{w}] for {w} in {om}))")
    return build


def _partition_parts(op: str):
    def build(*args) -> Prog:
        """By parts: the μ-weighted sum of f and the mass collected over each set of the partition [A, B]."""
        mu, f, a, b = _partition_args(op, args)
        m, parts, s, w = fresh(set(), "mu", "parts", "s", "w")
        return Prog((f"{m} = {_table(mu)}", f"{parts} = [{a.py}, {b.py}]"),
                    f"sympy.Rational(sum({m}[{w}] * {_table(f)}[{w}] for {s} in {parts} for {w} in {s}), "
                    f"sum({m}[{w}] for {s} in {parts} for {w} in {s}))")
    return build


def _partition_reference(op: str):
    def ref(*args) -> str:
        _partition_args(op, args)  # refuses a pair A, B that is not a partition of the atoms
        return _expect_reference(op)(*args[:4])
    return ref


def _partition_parity(rng: random.Random) -> Case:
    """80.16: atoms a, b, integer masses 0..6 (total positive), f values −3..6, A={a}, B={b} (`_ask_80_16`)."""
    masses = [Fraction(rng.randint(0, 6)) for _ in range(2)]
    if sum(masses) == 0:
        masses[1] = Fraction(3)
    values = [Fraction(rng.randint(-3, 6)) for _ in range(2)]
    q = (f"{_mu_text('ab', masses)}. {_f_text('ab', values)}. Let A={{a}}, B={{b}} partition the atoms. Treating "
         "μ/μ(A∪B) as a probability, find E[X].")
    return Case(q, "b80_partition_expectation(e1, e2, e3, e4, d1, d2)")


@register
def b80_partition_expectation() -> Op:
    name = "b80_partition_expectation"
    return _op(name, (("m1", PROSE), ("m2", PROSE), ("f1", PROSE), ("f2", PROSE), ("A", STRUCTURE), ("B", STRUCTURE)),
               RATIONAL,
               (Emitter("omega = A | B; sympy.Rational(sum of mu f over omega, mu(omega))", _partition_omega(name)),
                Emitter("parts = [A, B]; sympy.Rational(sum over parts of mu f, sum over parts of mu)",
                        _partition_parts(name))),
               "rational",
               "`E[X]` `treating μ/μ(A∪B) as a probability` when A and B `partition the atoms`: the μ-weighted sum "
               "of f over Ω = A ∪ B over μ(Ω)",
               ("E[X]", "treating μ/μ(A∪B) as a probability", "partition the atoms"), _partition_parity,
               _partition_reference(name))


# ---------------------------------------------------------------- 80.15: total expectation over a partition


def _parts(op: str, p) -> list:
    """The pairs (P(B_i), E[X|B_i]) of the question's list `[(5/6,4), (1/6,11)]`, in order; the P's sum to 1."""
    if p.type.name != "Structure":
        raise ArgumentTypeError(f"{op}: the parts are a question structure (dN), not a {p.type}")
    node = p.atom.node
    if node[0] != "group" or node[1] != "[" or not node[3] or any(
            r[0] != "group" or r[1] != "(" or len(r[3]) != 2 or any(x[:2] != ("atom", "number") for x in r[3])
            for r in node[3]):
        raise ArgumentTypeError(f"{op}: {p.atom.text!r} is not a list of number pairs")
    pairs = [tuple(Fraction(x[2].replace("−", "-")) for x in r[3]) for r in node[3]]
    if any(q < 0 for q, _ in pairs) or sum(q for q, _ in pairs) != 1:
        raise ArgumentTypeError(f"{op}: the probabilities {[str(q) for q, _ in pairs]} do not sum to 1")
    return pairs


def _total_sum(p) -> Prog:
    _parts("b80_total_expectation", p)
    q, e = fresh(set(), "p", "e")
    return Prog((), f"sum({q} * {e} for {q}, {e} in {p.ordered()})")


def _total_add(p) -> Prog:
    _parts("b80_total_expectation", p)
    q, e = fresh(set(), "p", "e")
    return Prog((), f"sympy.Add(*[{q} * {e} for {q}, {e} in {p.ordered()}])")


def _total_reference(p) -> str:
    """One part at a time over exact Fractions, the running total carried forward."""
    acc = Fraction(0)
    for q, e in _parts("b80_total_expectation", p):
        acc = acc + q * e
    return _ratio(acc.numerator, acc.denominator)


def _total_parity(rng: random.Random) -> Case:
    """80.15: 2..4 parts, probabilities k/d summing to 1 (d = 2..16), E[X|B_i] in −4..12 or halves."""
    n = rng.choice((2, 3, 4))
    d = rng.randint(n, 16)
    cuts = sorted(rng.sample(range(1, d), n - 1))
    ps = [Fraction(b - a, d) for a, b in zip([0] + cuts, cuts + [d])]
    es = [_halves(rng, -4, 12, rng.random() < 0.3) for _ in range(n)]
    txt = ", ".join(f"({_srat(q)},{_srat(e)})" for q, e in zip(ps, es))
    return Case(f"A random variable X is split into parts with (P(B_i),E[X|B_i])=[{txt}]. Find E[X]=Σp_i·e_i.",
                "b80_total_expectation(d1)")


@register
def b80_total_expectation() -> Op:
    return _op("b80_total_expectation", (("parts", STRUCTURE),), RATIONAL,
               (Emitter("sum(p * e for p, e in parts)", _total_sum),
                Emitter("sympy.Add(*[p * e for p, e in parts])", _total_add)),
               "rational",
               "the law of total expectation `E[X]=Σp_i·e_i` over the parts B_i of a partition, from each part's "
               "probability and conditional mean `(P(B_i),E[X|B_i])`",
               ("E[X]=Σp_i·e_i", "(P(B_i),E[X|B_i])"), _total_parity, _total_reference)


# ---------------------------------------------------------------- 84.11, 84.20: BFS layers from a root


def _bfs_args(op: str, args: tuple) -> tuple:
    """(edge Python list, root source, edges, root): the vertex range starts at 0, each edge joins two distinct
    vertices, and the root is a vertex of some edge."""
    lo, *ends, root = args
    vals = []
    for a in (lo, *ends, root):
        if not isinstance(a.atom, TR.Number) or not a.atom.value.is_Integer:
            raise ArgumentTypeError(f"{op}: {getattr(a.atom, 'text', a)!r} is not an integer vertex")
        vals.append(int(a.atom.value))
    if vals[0] != 0:
        raise ArgumentTypeError(f"{op}: the vertices start at {vals[0]}, not 0")
    edges = list(zip(vals[1:-1:2], vals[2:-1:2]))
    if any(u == w or u < 0 or w < 0 for u, w in edges):
        raise ArgumentTypeError(f"{op}: {edges} has a loop or a negative vertex")
    r = vals[-1]
    if not any(r in e for e in edges):
        raise ArgumentTypeError(f"{op}: the root {r} is on no edge")
    text = "[" + ", ".join(f"({a.source}, {b.source})" for a, b in zip(ends[0::2], ends[1::2])) + "]"
    return text, root.source, edges, r  # the sources are None in a reference, which reads edges and r only


def _bfs_levels(op: str):
    def build(*args) -> Prog:
        """BFS by levels: the next level is every far end of an edge from the last level, less the vertices of every
        level so far; the search stops at the first empty level, which is not a layer."""
        text, root, _, _ = _bfs_args(op, args)
        e, levels, u, w = fresh(set(), "edges", "levels", "u", "w")
        step = (f"while {levels}[-1]:\n"
                f"    {levels} += [({{{w} for {u}, {w} in {e} if {u} in {levels}[-1]}} | "
                f"{{{u} for {u}, {w} in {e} if {w} in {levels}[-1]}}) - set().union(*{levels})]")
        return Prog((f"{e} = {text}", f"{levels} = [{{{root}}}]", step), f"len({levels}) - 1")
    return build


def _bfs_queue(op: str):
    def build(*args) -> Prog:
        """BFS over a list queue: the edges both ways as arcs; each visited vertex gives its unseen neighbours the
        depth one more than its own and puts them on the queue; the layers are the greatest depth, the root's 1."""
        text, root, _, _ = _bfs_args(op, args)
        e, arcs, depth, queue, u, v, w = fresh(set(), "edges", "arcs", "depth", "queue", "u", "v", "w")
        step = (f"for {u} in {queue}:\n"
                f"    {depth} |= {{{w}: {depth}[{u}] + 1 for {v}, {w} in {arcs} if {v} == {u} and {w} not in {depth}}}\n"
                f"    {queue} += [{w} for {v}, {w} in {arcs} if {v} == {u} and {w} not in {queue}]")
        return Prog((f"{e} = {text}", f"{arcs} = {e} + [({w}, {u}) for {u}, {w} in {e}]", f"{depth} = {{{root}: 1}}",
                     f"{queue} = [{root}]", step), f"max({depth}[{w}] for {w} in {queue})")
    return build


def _bfs_reference(op: str):
    def ref(*args) -> str:
        """Bellman-Ford: relax every edge in both directions until no distance falls; layers = max distance + 1."""
        _, _, edges, r = _bfs_args(op, args)
        dist = {r: 0}
        changed = True
        while changed:
            changed = False
            for u, w in edges:
                for a, b in ((u, w), (w, u)):
                    if a in dist and dist[a] + 1 < dist.get(b, 10 ** 9):
                        dist[b] = dist[a] + 1
                        changed = True
        return str(max(dist.values()) + 1)
    return ref


def _bfs_parity(k: int):
    def gen(rng: random.Random) -> Case:
        """84.11 / 84.20: a connected graph on vertices 0..n−1 with k edges (a random tree, plus extra edges when k
        is more than n − 1), each edge written low-high, root 0, in one of the two stages' sentences."""
        n = rng.randint(max(3, (k + 3) // 2 if k > 4 else 3), k + 1)
        while n * (n - 1) // 2 < k:
            n += 1
        edges = [(rng.randrange(v), v) for v in range(1, n)]
        pool = [(u, w) for u in range(n) for w in range(u + 1, n) if (u, w) not in edges]
        edges += rng.sample(pool, k - len(edges))
        rng.shuffle(edges)
        txt = ";".join(f"{min(u, w)}-{max(u, w)}" for u, w in edges)
        lead = rng.choice((f"Graph 0..{n - 1}, edges={txt}.", f"Random tree on vertices 0..{n - 1}, edges={txt}."))
        if lead.startswith("Random") and k != n - 1:
            lead = f"Graph 0..{n - 1}, edges={txt}."
        refs = ", ".join(f"n{i}" for i in range(1, 2 * k + 3))
        return Case(f"{lead} Find the number of BFS layers from root 0.", f"b84_bfs_layers_{k}({refs})")
    return gen


def _register_bfs(k: int) -> None:
    name = f"b84_bfs_layers_{k}"
    params = (("lo", INT),) + tuple(p for i in range(1, k + 1) for p in ((f"u{i}", INT), (f"w{i}", INT))) + (("root", INT),)

    @register
    def _factory() -> Op:
        return _op(name, params, INT,
                   (Emitter("BFS by levels (while levels[-1]:), len(levels) - 1", _bfs_levels(name), loop=True),
                    Emitter("arcs both ways; BFS over a list queue with a depth dict, max(depth[w] for w in queue)", _bfs_queue(name), loop=True)),
                   "int",
                   f"`the number of BFS layers from root` r of a graph with {k} `edges=`: breadth-first search from "
                   "r, one layer per distance, the root's layer counted",
                   ("the number of BFS layers from root", "edges="), _bfs_parity(k), _bfs_reference(name))


for _k in range(2, 8):
    _register_bfs(_k)


# ---------------------------------------------------------------- band 82: verdicts on finite maps
#
# The maps are dicts the question lists (`f={0↦m0,1↦n0}`, a dN structure the transcriber reads as
# `{0: 'm0', 1: 'n0'}`), their elements numbers or names. A program prints the stage's label (R-4). A map the program
# reads once is written where it is used (STYLE §4.3); a map read twice is bound under the question's name.

LABEL = T("Label")


def _dict(op: str, a) -> dict:
    """The map a question structure `{k↦v,…}` lists, keys and values numbers or names, in question order."""
    node = a.atom.node if a.type.name == "Structure" else None
    if node is None or node[:2] != ("group", "{") or not node[2] or not node[3]:
        raise ArgumentTypeError(f"{op}: {getattr(a.atom, 'text', a)!r} is not a map {{k↦v,…}}")
    out = {}
    for item in node[3]:
        if not (isinstance(item, tuple) and len(item) == 2 and all(x[:2] in (("atom", "number"), ("atom", "name"))
                                                                   for x in item)):
            raise ArgumentTypeError(f"{op}: {a.atom.text!r}: entry {item!r} is not k↦v")
        k, v = (int(x[2]) if x[1] == "number" else x[2] for x in item)
        if k in out:
            raise ArgumentTypeError(f"{op}: {a.atom.text!r} lists {k!r} twice")
        out[k] = v
    return out


def _bind(a, default: str, taken: set) -> str:
    """The program name of a map read twice: the question's name for it, else `default`."""
    (name,) = fresh(taken, a.name or default)
    return name


def _verdict(holds: str, fails: str, cond: str) -> str:
    return R.expr(f"{holds!r} if {cond} else {fails!r}")


def _labels_ref(holds: str, fails: str, ok: bool) -> str:
    return holds if ok else fails


def _same_keys(op: str, *maps) -> None:
    keys = [sorted(m, key=str) for m in maps]
    if any(k != keys[0] for k in keys):
        raise ArgumentTypeError(f"{op}: the maps have the domains {keys}, not one")


def _names(rng: random.Random, prefix: str, k: int) -> list:
    return [f"{prefix}{i}" for i in range(k)]


def _map_text(m: dict) -> str:
    return "{" + ",".join(f"{k}↦{v}" for k, v in m.items()) + "}"


def _maybe_break(rng: random.Random, m: dict, values: list) -> dict:
    """The map, or (on about half the draws) the map with one value changed to another of `values`."""
    if rng.random() < 0.5 or len(values) < 2:
        return dict(m)
    out = dict(m)
    k = rng.choice(list(out))
    out[k] = rng.choice([v for v in values if v != out[k]])
    return out


def _register_map_verdict(name: str, params: tuple, labels: tuple, result, emitters: tuple, comparator: str, why: str,
                          words: tuple, parity, reference) -> None:
    @register
    def _factory() -> Op:
        return _op(name, params, result, emitters, comparator, why, words, parity, reference)


# 82.9: the identity law c = id∘f

_ID = ("id_law_holds", "id_law_violated")


def _id_args(op, f, c):
    fm, cm = _dict(op, f), _dict(op, c)
    _same_keys(op, fm, cm)
    return fm, cm


def _id_compose(f, c) -> Prog:
    """id∘f written out: the map i ↦ f(i) over f's domain, against the declared c."""
    _id_args("b82_identity_law", f, c)
    fn = _bind(f, "f", set())
    (i,) = fresh({fn}, "i")
    return Prog((f"{fn} = {f.py}",), _verdict(*_ID, f"{c.py} == {{{i}: {fn}[{i}] for {i} in {fn}}}"))


def _id_pointwise(f, c) -> Prog:
    """c has f's size and agrees with f at every point of f's domain."""
    _id_args("b82_identity_law", f, c)
    fn = _bind(f, "f", set())
    cn = _bind(c, "c", {fn})
    (i,) = fresh({fn, cn}, "i")
    return Prog((f"{fn} = {f.py}", f"{cn} = {c.py}"),
                _verdict(*_ID, f"len({cn}) == len({fn}) and all({cn}[{i}] == {fn}[{i}] for {i} in {fn})"))


def _id_reference(f, c) -> str:
    fm, cm = _id_args("b82_identity_law", f, c)
    return _labels_ref(*_ID, sorted(fm.items()) == sorted(cm.items()))


def _id_parity(rng: random.Random) -> Case:
    k = rng.choice((2, 3, 4))
    ys = _names(rng, "y", 3)
    f = {i: rng.choice(ys) for i in range(k)}
    c = _maybe_break(rng, f, ys)
    q = (f"f={_map_text(f)}; g=id; declared c={_map_text(c)}. Decide whether c=id∘f (i.e. c=f). Answer id_law_holds "
         "or id_law_violated.")
    return Case(q, "b82_identity_law(d1, d2)")


_register_map_verdict(
    "b82_identity_law", (("f", STRUCTURE), ("c", STRUCTURE)), _ID, LABEL,
    (Emitter("c == {i: f[i] for i in f}", _id_compose), Emitter("len(c) == len(f) and all(c[i] == f[i] for i in f)", _id_pointwise)),
    "label", "the identity law of composition, `c=id∘f`: id∘f is f, so the declared c satisfies it exactly when it "
    "agrees with f everywhere; prints id_law_holds or id_law_violated", ("c=id∘f", "id_law_holds"),
    _id_parity, _id_reference)


# 82.10: is the declared c the composite g∘f?

_COMP = ("composed", "composite_neq")


def _comp_args(op, f, g, c):
    fm, gm, cm = _dict(op, f), _dict(op, g), _dict(op, c)
    _same_keys(op, fm, cm)
    if any(v not in gm for v in fm.values()):
        raise ArgumentTypeError(f"{op}: f's values {sorted(set(fm.values()), key=str)} are not all in g's domain")
    return fm, gm, cm


def _comp_dict(f, g, c) -> Prog:
    _comp_args("b82_composite", f, g, c)
    fn = _bind(f, "f", set())
    (i,) = fresh({fn}, "i")
    return Prog((f"{fn} = {f.py}",), _verdict(*_COMP, f"{c.py} == {{{i}: {g.py}[{fn}[{i}]] for {i} in {fn}}}"))


def _comp_pointwise(f, g, c) -> Prog:
    """c has f's size and agrees with g(f(i)) at every point of f's domain."""
    _comp_args("b82_composite", f, g, c)
    fn = _bind(f, "f", set())
    cn = _bind(c, "c", {fn})
    (i,) = fresh({fn, cn}, "i")
    return Prog((f"{fn} = {f.py}", f"{cn} = {c.py}"),
                _verdict(*_COMP, f"len({cn}) == len({fn}) and all({cn}[{i}] == {g.py}[{fn}[{i}]] for {i} in {fn})"))


def _comp_reference(f, g, c) -> str:
    """The graph of g∘f as a set of pairs against c's graph."""
    fm, gm, cm = _comp_args("b82_composite", f, g, c)
    return _labels_ref(*_COMP, {(i, gm[v]) for i, v in fm.items()} == set(cm.items()))


def _comp_parity(rng: random.Random) -> Case:
    k = rng.choice((2, 3, 4))
    mids = rng.sample(["m0", "m1", "m2", "m3", "n0", "n1"], 2)
    f = {i: rng.choice(mids) for i in range(k)}
    g = {m: rng.choice(("z0", "z1")) for m in sorted(mids)}
    c = _maybe_break(rng, {i: g[f[i]] for i in f}, ["z0", "z1"])
    q = (f"f={_map_text(f)}; g={_map_text(g)}; declared c={_map_text(c)}. Decide whether c=g∘f. Answer composed or "
         "composite_neq.")
    return Case(q, "b82_composite(d1, d2, d3)")


_register_map_verdict(
    "b82_composite", (("f", STRUCTURE), ("g", STRUCTURE), ("c", STRUCTURE)), _COMP, LABEL,
    (Emitter("c == {i: g[f[i]] for i in f}", _comp_dict), Emitter("len(c) == len(f) and all(c[i] == g[f[i]] for i in f)", _comp_pointwise)),
    "label", "whether the declared map is the composite, `c=g∘f`: (g∘f)(i) = g(f(i)) at every point; prints "
    "composed or composite_neq", ("c=g∘f", "composed"), _comp_parity, _comp_reference)


# 82.11: does the square commute, ρ∘τ = β∘λ?

_SQ = ("commutes", "broken")


def _sq_args(op, top, right, left, bottom):
    t, r, l, b = (_dict(op, x) for x in (top, right, left, bottom))
    _same_keys(op, t, l)
    if any(v not in r for v in t.values()) or any(v not in b for v in l.values()):
        raise ArgumentTypeError(f"{op}: a path of the square leaves the domain of its second map")
    return t, r, l, b


def _sq_dicts(top, right, left, bottom) -> Prog:
    _sq_args("b82_square", top, right, left, bottom)
    tn, ln = _bind(top, "top", set()), _bind(left, "left", set())
    (i,) = fresh({tn, ln}, "i")
    return Prog((f"{tn} = {top.py}", f"{ln} = {left.py}"),
                _verdict(*_SQ, f"{{{i}: {right.py}[{tn}[{i}]] for {i} in {tn}}} == "
                               f"{{{i}: {bottom.py}[{ln}[{i}]] for {i} in {ln}}}"))


def _sq_pointwise(top, right, left, bottom) -> Prog:
    """The two corners have one size, and the two paths agree at every point of it."""
    _sq_args("b82_square", top, right, left, bottom)
    tn, ln = _bind(top, "top", set()), _bind(left, "left", set())
    (i,) = fresh({tn, ln}, "i")
    return Prog((f"{tn} = {top.py}", f"{ln} = {left.py}"),
                _verdict(*_SQ, f"len({tn}) == len({ln}) and all({right.py}[{tn}[{i}]] == {bottom.py}[{ln}[{i}]] "
                               f"for {i} in {tn})"))


def _sq_reference(top, right, left, bottom) -> str:
    t, r, l, b = _sq_args("b82_square", top, right, left, bottom)
    return _labels_ref(*_SQ, sorted((i, r[v]) for i, v in t.items()) == sorted((i, b[v]) for i, v in l.items()))


def _sq_parity(rng: random.Random) -> Case:
    k = rng.choice((2, 3))
    a_s, b_s = _names(rng, "a", 2), _names(rng, "b", k)
    top = {i: rng.choice(a_s) for i in range(k)}
    left = {i: b_s[i] for i in range(k)}
    right = {a: rng.choice(("p0", "p1")) for a in a_s}
    bottom = _maybe_break(rng, {b_s[i]: right[top[i]] for i in range(k)}, ["p0", "p1"])
    q = (f"top={_map_text(top)}; right={_map_text(right)}; left={_map_text(left)}; bottom={_map_text(bottom)}. "
         "Decide whether the square commutes (ρ∘τ=β∘λ). Answer commutes or broken.")
    return Case(q, "b82_square(d1, d2, d3, d4)")


_register_map_verdict(
    "b82_square", (("top", STRUCTURE), ("right", STRUCTURE), ("left", STRUCTURE), ("bottom", STRUCTURE)), _SQ, LABEL,
    (Emitter("{i: right[top[i]]} == {i: bottom[left[i]]}", _sq_dicts),
     Emitter("len(top) == len(left) and all(right[top[i]] == bottom[left[i]] for i in top)", _sq_pointwise)),
    "label", "whether `the square commutes`, `ρ∘τ=β∘λ`: the two paths agree at every point of the corner; prints "
    "commutes or broken", ("the square commutes", "ρ∘τ=β∘λ"), _sq_parity, _sq_reference)


# 82.14: naturality of η, Gf∘η = η∘Ff


_NAT = ("commutes", "broken")


def _nat_args(op, ff, gf, es, et):
    a, b, s, t = (_dict(op, x) for x in (ff, gf, es, et))
    _same_keys(op, a, s)
    if any(v not in b for v in s.values()) or any(v not in t for v in a.values()):
        raise ArgumentTypeError(f"{op}: a path of the naturality square leaves the domain of its second map")
    return a, b, s, t


def _nat_dicts(ff, gf, es, et) -> Prog:
    _nat_args("b82_naturality", ff, gf, es, et)
    fn, sn = _bind(ff, "Ff", set()), "eta_s"
    (p,) = fresh({fn, sn}, "p")
    return Prog((f"{fn} = {ff.py}", f"{sn} = {es.py}"),
                _verdict(*_NAT, f"{{{p}: {gf.py}[{sn}[{p}]] for {p} in {sn}}} == "
                                f"{{{p}: {et.py}[{fn}[{p}]] for {p} in {fn}}}"))


def _nat_pointwise(ff, gf, es, et) -> Prog:
    """η at the source objects covers Ff's domain, and the two paths agree at every point of it."""
    _nat_args("b82_naturality", ff, gf, es, et)
    fn, sn = _bind(ff, "Ff", set()), "eta_s"
    (p,) = fresh({fn, sn}, "p")
    return Prog((f"{fn} = {ff.py}", f"{sn} = {es.py}"),
                _verdict(*_NAT, f"len({sn}) == len({fn}) and all({gf.py}[{sn}[{p}]] == {et.py}[{fn}[{p}]] "
                                f"for {p} in {fn})"))


def _nat_reference(ff, gf, es, et) -> str:
    a, b, s, t = _nat_args("b82_naturality", ff, gf, es, et)
    return _labels_ref(*_NAT, {(p, b[s[p]]) for p in s} == {(p, t[a[p]]) for p in a})


def _nat_parity(rng: random.Random) -> Case:
    k = rng.choice((2, 3))
    ps, qs, big_p, big_q = (_names(rng, x, k) for x in ("p", "q", "P", "Q"))
    perm = list(range(k))
    ff = {ps[i]: big_p[rng.randrange(k)] for i in range(k)}
    gf = {qs[i]: big_q[int(ff[ps[i]][1:])] for i in range(k)}
    es = {ps[i]: qs[i] for i in range(k)}
    rng.shuffle(perm)
    et = {big_p[i]: big_q[i] for i in range(k)} if rng.random() < 0.5 else {big_p[i]: big_q[perm[i]] for i in range(k)}
    q = (f"Ff={_map_text(ff)}; Gf={_map_text(gf)}; η at the source objects: {_map_text(es)}; the declared η at the "
         f"target objects: {_map_text(et)}. Decide whether the square commutes (Gf∘η=η∘Ff on every element). Answer "
         "commutes or broken.")
    return Case(q, "b82_naturality(d1, d2, d3, d4)")


_register_map_verdict(
    "b82_naturality", (("Ff", STRUCTURE), ("Gf", STRUCTURE), ("eta_s", STRUCTURE), ("eta_t", STRUCTURE)), _NAT,
    LABEL,
    (Emitter("{p: Gf[eta_s[p]]} == {p: eta_t[Ff[p]]}", _nat_dicts),
     Emitter("len(eta_s) == len(Ff) and all(Gf[eta_s[p]] == eta_t[Ff[p]] for p in Ff)", _nat_pointwise)),
    "label", "naturality of η, `Gf∘η=η∘Ff on every element`: η at the target objects after Ff agrees with Gf after "
    "η at the source objects at every point; prints commutes or broken", ("Gf∘η=η∘Ff on every element",),
    _nat_parity, _nat_reference)


# 82.15: does k factor through q?


_FAC = ("factors", "no_factor")


def _fac_args(op, q, k):
    qm, km = _dict(op, q), _dict(op, k)
    _same_keys(op, qm, km)
    return qm, km


def _fac_pairs(q, k) -> Prog:
    """k factors through q when q(i) = q(j) forces k(i) = k(j) for every pair of points."""
    _fac_args("b82_factor_through", q, k)
    qn, kn = _bind(q, "q", set()), _bind(k, "k", set())
    i, j = fresh({qn, kn}, "i", "j")
    return Prog((f"{qn} = {q.py}", f"{kn} = {k.py}"),
                _verdict(*_FAC, f"all({kn}[{i}] == {kn}[{j}] for {i} in {qn} for {j} in {qn} if {qn}[{i}] == {qn}[{j}])"))


def _fac_count(q, k) -> Prog:
    """k factors through q when the pairs (q(i), k(i)) are no more than the values of q: k̄ is a function."""
    _fac_args("b82_factor_through", q, k)
    qn = _bind(q, "q", set())
    (i,) = fresh({qn}, "i")
    return Prog((f"{qn} = {q.py}",),
                _verdict(*_FAC, f"len({{({qn}[{i}], {k.py}[{i}]) for {i} in {qn}}}) == len({{{qn}[{i}] for {i} in {qn}}})"))


def _fac_reference(q, k) -> str:
    """Every candidate k̄ on q's image tried: some k̄ with k = k̄∘q exists."""
    qm, km = _fac_args("b82_factor_through", q, k)
    image = sorted(set(qm.values()), key=str)
    targets = sorted(set(km.values()), key=str)
    for choice in itertools.product(targets, repeat=len(image)):
        kbar = dict(zip(image, choice))
        if all(km[i] == kbar[qm[i]] for i in qm):
            return _FAC[0]
    return _FAC[1]


def _fac_parity(rng: random.Random) -> Case:
    n = rng.choice((3, 4))
    qm = {i: rng.choice("ab") for i in range(n)}
    km = {i: rng.choice(("z0", "z1")) for i in range(n)}
    text = "{" + ",".join(f"{i}↦{v}" for i, v in qm.items()) + "}"
    q = (f"q={text}; k={_map_text(km)}. Decide whether k factors through q (∃k̄ with k=k̄∘q). Answer factors or "
         "no_factor.")
    return Case(q, "b82_factor_through(d1, d2)")


_register_map_verdict(
    "b82_factor_through", (("q", STRUCTURE), ("k", STRUCTURE)), _FAC, LABEL,
    (Emitter("all(k[i] == k[j] for i in q for j in q if q[i] == q[j])", _fac_pairs),
     Emitter("len({(q[i], k[i])}) == len({q[i]})", _fac_count)),
    "label", "whether `k factors through q`, `∃k̄ with k=k̄∘q`: exactly when points with one q-value share one "
    "k-value (k̄ is then well defined on q's image); prints factors or no_factor", ("k factors through q",),
    _fac_parity, _fac_reference)


# ---------------------------------------------------------------- 83.15: the least-squares line on the grid t = 0..3

PAIR = T("Tuple[Rational, Rational]")


def _ls_args(op: str, t0, t1, t2, t3, y, total) -> tuple:
    """(ts, ys, T): the grid the question lists, the ys of its list and the stated T = Σy (checked)."""
    ts = []
    for a in (t0, t1, t2, t3, total):
        if not isinstance(a.atom, TR.Number) or not a.atom.value.is_Integer:
            raise ArgumentTypeError(f"{op}: {getattr(a.atom, 'text', a)!r} is not an integer")
        ts.append(int(a.atom.value))
    big_t = ts.pop()
    node = y.atom.node if y.type.name == "Structure" else None
    if node is None or node[:2] != ("group", "[") or len(node[3]) != 4 or any(x[:2] != ("atom", "number") for x in node[3]):
        raise ArgumentTypeError(f"{op}: {getattr(y.atom, 'text', y)!r} is not a list of four numbers")
    ys = [Fraction(x[2].replace("−", "-")) for x in node[3]]
    if len(set(ts)) < 2:
        raise ArgumentTypeError(f"{op}: the grid {ts} has one point, so no line is the unique fit")
    if sum(ys) != big_t:
        raise ArgumentTypeError(f"{op}: T = {big_t} is not Σy = {sum(ys)}")
    return ts, ys, big_t


def _ls_normal(*args) -> Prog:
    """The normal equations: b1 = (nΣty − ΣtΣy)/(nΣt² − (Σt)²) with Σy the stated T, then b0 = (T − b1Σt)/n."""
    _ls_args("b83_least_squares_grid", *args)
    t0, t1, t2, t3, y, total = args
    t, b1, a, b = fresh(set(), "t", "b1", "a", "b")
    return Prog((f"{t} = [{t0.py}, {t1.py}, {t2.py}, {t3.py}]",
                 (f"{b1} = sympy.Rational(len({t}) * sum({a} * {b} for {a}, {b} in zip({t}, {y.ordered()})) - "
                  f"sum({t}) * {total.py}, len({t}) * sum({a} * {a} for {a} in {t}) - sum({t}) ** 2)")),
                f"(({total.py} - {b1} * sum({t})) / len({t}), {b1})")


def _ls_centered(*args) -> Prog:
    """Centred form: ȳ = T/n, b1 = Σ(t − t̄)(y − ȳ)/Σ(t − t̄)², b0 = ȳ − b1·t̄."""
    _ls_args("b83_least_squares_grid", *args)
    t0, t1, t2, t3, y, total = args
    t, tbar, ybar, b1, a, b = fresh(set(), "t", "tbar", "ybar", "b1", "a", "b")
    return Prog((f"{t} = [{t0.py}, {t1.py}, {t2.py}, {t3.py}]",
                 f"{tbar} = sympy.Rational(sum({t}), len({t}))",
                 f"{ybar} = sympy.Rational({total.py}, len({t}))",
                 (f"{b1} = sum(({a} - {tbar}) * ({b} - {ybar}) for {a}, {b} in zip({t}, {y.ordered()})) / "
                  f"sum(({a} - {tbar}) ** 2 for {a} in {t})")),
                f"({ybar} - {b1} * {tbar}, {b1})")


def _ls_reference(*args) -> str:
    """The least-squares solution of the design matrix [1, t] by `solve_least_squares`, T unused."""
    ts, ys, _ = _ls_args("b83_least_squares_grid", *args)
    sol = sympy.Matrix([[1, t] for t in ts]).solve_least_squares(sympy.Matrix([sympy.Rational(str(v)) for v in ys]))
    return str((sol[0], sol[1]))


def _ls_parity(rng: random.Random) -> Case:
    """83.15: the grid t = 0,1,2,3, y in [−6, 9]⁴, T = Σy stated."""
    ys = [rng.randint(-6, 9) for _ in range(4)]
    ytxt = ", ".join(_srat(Fraction(v)) for v in ys)
    q = (f"Grid t=0,1,2,3 with y=[{ytxt}], T=Σy={_srat(Fraction(sum(ys)))}. Find (b0,b1), the least-squares line "
         "y=b0+b1·t.")
    return Case(q, "b83_least_squares_grid(n1, n2, n3, n4, d1, n9)")


@register
def b83_least_squares_grid() -> Op:
    return _op("b83_least_squares_grid", (("t0", INT), ("t1", INT), ("t2", INT), ("t3", INT), ("y", STRUCTURE),
                                          ("T", INT)), PAIR,
               (Emitter("normal equations: b1 = (nΣty − ΣtT)/(nΣt² − (Σt)²), b0 = (T − b1Σt)/n", _ls_normal),
                Emitter("centred: ybar = T/n, b1 = Σ(t − tbar)(y − ybar)/Σ(t − tbar)², b0 = ybar − b1 tbar", _ls_centered)),
               "record",
               "`the least-squares line y=b0+b1·t` through the points (t, y) of a grid, the pair (b0, b1) from the "
               "normal equations, with the stated `T=Σy` as Σy",
               ("the least-squares line y=b0+b1·t", "T=Σy"), _ls_parity, _ls_reference)
