"""Python ops of the rounded-closure stages 53.1-56.6 (Spec 03, W-RC53).

The Lean ops of bands 53-56 are in `ops/lean_closure_d.py`; these are the lanes that fail the Lean probe of STYLE §6.1
(the family file `band-53-56-rounded-closure/rounded-closure-d.md` §2 has each attempt and its error): the
standardized value is the CLT's arithmetic shadow; Bayes' odds form over a measure needs a per-instance
nonlinear certificate; the eigenspace dimensions, diagonalizability, weighted paths and compositions are no
decidable propositions the kernel can evaluate.

| op | question (stage) | emitters |
|---|---|---|
| `posterior_odds(a, b, c, d)` | posterior odds = prior odds a:b times the likelihood ratio c:d, in lowest terms (53.1) | `Fraction(...).as_integer_ratio()`; `sympy.fraction` of a `sympy.Rational` product; the products over `math.gcd` |
| `clt_standardize(n, mu, s2, S)` | z = (S − nμ)/√(nσ²) for a sum S of n draws (53.6) | `sympy.sqrt`; `Fraction` over `math.isqrt`; the mean form (S/n − μ)/(σ/√n) |
| `eigenbasis_size(A)` | the number of independent eigenvectors of A (54.2.2) | the basis lengths of `.eigenvects()`, summed; the bases flattened and counted |
| `diagonalizable_or_defective(A)` | whether A is diagonalizable (54.2.4) | every eigenvalue's basis as long as its multiplicity (`.eigenvects()`); the basis lengths summed to the size |
| `shortest_path_5(u1, v1, w1, ..., src, tgt)` | the least path weight from src to tgt in a weighted DAG of five edges (55.4) | `min` over the paths read from the weight dict; `sympy.Min` over them |
| `step_compositions(steps, n)` | ordered sequences of steps from the stated set that sum to n (55.5) | the counts by total in a declared loop; the coefficient of tⁿ in 1/(1 − Σ tˢ) by `sympy.series`; count `itertools.product` sequences (n ≤ 18) |

55.5 is not `tilings_1_2` (`arith.py`): that op takes n alone, and 55.5 states its step set as data, which every
program must hold (L97). Each op here has a parity generator inside the generator's ranges
(`rounded_closure_bandc._b_53_1`, `_b_53_6`, `_b_54_2_2`, `_b_54_2_4`, `_b_55_4`, `_b_55_5`; DESIGN-GUIDE N-55),
written in the eight rounded-closure frames, and a reference by a route no emitter takes (N-54): the posterior
probability turned back into odds, z² with its sign, the rank of A − λI by exact elimination, Dijkstra, and the
multinomial count of each step vector.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

import sympy

from olympiad_data.tool_records.ops.counting import INT, LABEL, RATIONAL, _int, _ratio
from olympiad_data.tool_records.ops.registry import Case, Emitter, NotApplicable, Op, Prog, T, expr, register

_PAIR = T("Tuple[Int, Int]")


def _op(name: str, params: tuple, result, emitters: tuple, comparator: str, why: str, words: tuple, parity,
        reference, fresh: tuple = ()) -> Op:
    return Op(name=name, params=params, result_type=result, python_emitters=emitters, comparator=comparator, why=why,
              words=words, parity=parity, reference=reference, module="closure_d", fresh=fresh)


def _frame(rng: random.Random, core: str, surface: str, title: str) -> str:
    """A question in one of the eight rounded-closure frames (`rounded_closure_bandc.spin`), with the stage's title."""
    subject = title[:1].lower() + title[1:]
    return rng.choice((f"{core} Data: {surface}.", f"{title}. {core} Given {surface}.",
                       f"Work the exact case. {core} Setup: {surface}.", f"{core} Here {surface}.",
                       f"Task ({subject}): {core} Inputs: {surface}.", f"{core} Use the stated data: {surface}.",
                       f"Compute exactly. {core} Values: {surface}.", f"{subject.capitalize()} — {core} With {surface}."))


def _signed(x: int) -> str:
    """An integer as the generators write it in a question (`−3`, U+2212)."""
    return f"−{-x}" if x < 0 else str(x)


def _matrix_rows(a) -> list:
    """The integer rows of a matrix structure `[[a, b], [c, d]]` (NotApplicable for any other shape)."""
    node = a.atom.node
    if node[0] != "group" or node[1] != "[" or not node[3] or any(r[0] != "group" or r[1] != "[" for r in node[3]):
        raise NotApplicable(f"{a.atom.text!r} is not a list of rows")
    rows = []
    for r in node[3]:
        if any(x[:2] != ("atom", "number") for x in r[3]):
            raise NotApplicable(f"{a.atom.text!r}: a row is not a list of numbers")
        texts = [x[2].replace("−", "-") for x in r[3]]
        if any("/" in t or "." in t for t in texts):
            raise NotApplicable(f"{a.atom.text!r} has an entry that is not an integer")
        rows.append([int(t) for t in texts])
    if len({len(r) for r in rows}) != 1 or len(rows) != len(rows[0]):
        raise NotApplicable(f"{a.atom.text!r} is not a square matrix")
    return rows


# ---------------------------------------------------------------- 53.1: posterior odds

_ODDS = ("Give the posterior odds in lowest terms.", "Bayes Odds and Likelihood Ratios")


def _odds_args(a, b, c, d) -> None:
    for t, what in ((a, "a prior weight"), (b, "a prior weight"), (c, "a likelihood"), (d, "a likelihood")):
        if _int(t) < 1:
            raise NotApplicable(f"{what} {_int(t)} is not positive")


def _odds_fraction(a, b, c, d) -> Prog:
    _odds_args(a, b, c, d)
    return Prog((), f"(Fraction({a.py}, {b.py}) * Fraction({c.py}, {d.py})).as_integer_ratio()")


def _odds_sympy(a, b, c, d) -> Prog:
    _odds_args(a, b, c, d)
    return Prog((), f"sympy.fraction(sympy.Rational({a.py}, {b.py}) * sympy.Rational({c.py}, {d.py}))")


def _odds_gcd(a, b, c, d) -> Prog:
    """The posterior odds a·c : b·d, both terms over their gcd. Each product is read twice, so it is bound once
    (STYLE §4.3: a product of numerals is an expression, bound when used twice)."""
    _odds_args(a, b, c, d)
    return Prog((f"num = {a.py} * {c.py}", f"den = {b.py} * {d.py}", "g = math.gcd(num, den)"),
                "(num // g, den // g)")


def _odds_reference(a, b, c, d) -> str:
    """By probabilities: P(H) = a/(a+b), the posterior P(H|E) by Bayes, then the odds P(H|E) : (1 − P(H|E))."""
    pa, pb, la, lb = (int(t.atom.value) for t in (a, b, c, d))
    prior = Fraction(pa, pa + pb)
    post = prior * la / (prior * la + (1 - prior) * lb)
    odds = post / (1 - post)
    return str((odds.numerator, odds.denominator))


def _odds_parity(rng: random.Random) -> Case:
    """53.1: a, b, c, d = 1..6."""
    a, b, c, d = (rng.randint(1, 6) for _ in range(4))
    return Case(_frame(rng, _ODDS[0], f"prior={a}:{b}, LR={c}:{d}", _ODDS[1]), "posterior_odds(n1, n2, n3, n4)")


@register
def posterior_odds() -> Op:
    return _op("posterior_odds", (("a", T("Int")), ("b", T("Int")), ("c", T("Int")), ("d", T("Int"))), _PAIR,
               (Emitter("(Fraction(a, b) * Fraction(c, d)).as_integer_ratio()", _odds_fraction),
                Emitter("sympy.fraction(sympy.Rational(a, b) * sympy.Rational(c, d))", _odds_sympy),
                Emitter("num = a c, den = b d, g = math.gcd(num, den), (num // g, den // g)", _odds_gcd)),
               "record",
               "the `posterior odds` of a hypothesis from its `prior` odds a:b and the likelihood ratio `LR` c:d: "
               "posterior odds = prior odds × LR, the pair (numerator, denominator) `in lowest terms`",
               ("posterior odds", "prior", "LR", "in lowest terms"), _odds_parity, _odds_reference)


# ---------------------------------------------------------------- 53.6: CLT standardization of a sum

_CLT = ("Standardize the observation S via the CLT.", "Clt standardization atoms")


def _clt_args(n, mu, s2, s) -> int:
    count, var = _int(n), _int(s2)
    _int(mu), _int(s)
    if count < 1 or var < 1:
        raise NotApplicable(f"n = {count} and σ² = {var} must be positive")
    root = math.isqrt(count * var)
    if root * root != count * var:
        raise NotApplicable(f"nσ² = {count * var} is not a perfect square")
    return root


def _clt_sqrt(n, mu, s2, s) -> Prog:
    _clt_args(n, mu, s2, s)
    return Prog((), f"({s.py} - {n.py} * {mu.py}) / sympy.sqrt({n.py} * {s2.py})")


def _clt_isqrt(n, mu, s2, s) -> Prog:
    """nσ² is a perfect square in every 53.6 question (the emitter steps aside otherwise), so `math.isqrt` is exact."""
    _clt_args(n, mu, s2, s)
    return Prog((), f"Fraction({s.py} - {n.py} * {mu.py}, math.isqrt({n.py} * {s2.py}))")


def _clt_mean(n, mu, s2, s) -> Prog:
    """The sample-mean form: (S/n − μ) over the standard error σ/√n."""
    _clt_args(n, mu, s2, s)
    return Prog((), f"(sympy.Rational({s.py}, {n.py}) - {mu.py}) / (sympy.sqrt({s2.py}) / sympy.sqrt({n.py}))")


def _clt_reference(n, mu, s2, s) -> str:
    """z² = (S − nμ)² / (nσ²), its root taken over exact rationals, with the sign of S − nμ."""
    count, mean, var, total = (int(t.atom.value) for t in (n, mu, s2, s))
    diff = total - count * mean
    sq = Fraction(diff * diff, count * var)
    num, den = math.isqrt(sq.numerator), math.isqrt(sq.denominator)
    if num * num != sq.numerator or den * den != sq.denominator:
        raise ValueError("z is not rational")
    z = Fraction(num, den) * (1 if diff >= 0 else -1)
    return _ratio(z.numerator, z.denominator)


def _clt_parity(rng: random.Random) -> Case:
    """53.6: n = 4..40 and σ² = 1..9 with nσ² a perfect square, μ = 1..5, S = nμ + (−20..20)."""
    while True:
        n, s2 = rng.randint(4, 40), rng.randint(1, 9)
        if math.isqrt(n * s2) ** 2 == n * s2:
            break
    mu = rng.randint(1, 5)
    s = n * mu + rng.randint(-20, 20)
    return Case(_frame(rng, _CLT[0], f"n={n}, μ={mu}, σ²={s2}, S={_signed(s)}", _CLT[1]),
                "clt_standardize(n1, n2, n3, n4)")


@register
def clt_standardize() -> Op:
    return _op("clt_standardize", (("n", T("Int")), ("mu", T("Int")), ("s2", T("Int")), ("S", T("Int"))), RATIONAL,
               (Emitter("(S - n mu) / sympy.sqrt(n s2)", _clt_sqrt),
                Emitter("Fraction(S - n mu, math.isqrt(n s2))", _clt_isqrt),
                Emitter("(S/n - mu) / (sympy.sqrt(s2) / sympy.sqrt(n))", _clt_mean)),
               "rational",
               "`standardize` a sum S of n independent draws of mean μ and variance σ² `via the CLT`: "
               "z = (S − nμ)/√(nσ²), exact when nσ² is a perfect square",
               ("standardize", "via the CLT"), _clt_parity, _clt_reference)


# ---------------------------------------------------------------- 54.2.2, 54.2.4: eigenvectors of a matrix

def _eigen_args(a) -> list:
    rows = _matrix_rows(a)
    if not 2 <= len(rows) <= 4:
        raise NotApplicable(f"a {len(rows)}x{len(rows)} matrix: the ops read 2x2 to 4x4")
    return rows


def _rank(rows: list) -> int:
    m = [[Fraction(x) for x in r] for r in rows]
    rank, col = 0, 0
    while rank < len(m) and col < len(m[0]):
        piv = next((r for r in range(rank, len(m)) if m[r][col] != 0), None)
        if piv is None:
            col += 1
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for r in range(len(m)):
            if r != rank and m[r][col] != 0:
                f = m[r][col] / m[rank][col]
                m[r] = [x - f * y for x, y in zip(m[r], m[rank])]
        rank, col = rank + 1, col + 1
    return rank


def _geometric(rows: list) -> list:
    """(eigenvalue, algebraic multiplicity, geometric multiplicity) of every rational eigenvalue: the roots of
    det(A − λI) by `sympy.roots`, and n − rank(A − λI) by exact elimination over Fractions."""
    lam = sympy.Symbol("lam")
    n = len(rows)
    char = sympy.Matrix(rows) - lam * sympy.Matrix(n, n, lambda i, j: int(i == j))
    out = []
    for value, mult in sympy.roots(sympy.Poly(char.det(), lam)).items():
        if not value.is_Rational:
            raise NotApplicable(f"the eigenvalue {value} is not rational")
        q = Fraction(int(value.p), int(value.q))
        shifted = [[Fraction(x) - (q if i == j else 0) for j, x in enumerate(r)] for i, r in enumerate(rows)]
        out.append((q, mult, n - _rank(shifted)))
    if sum(m for _, m, _ in out) != n:
        raise NotApplicable("the characteristic polynomial does not split over ℚ")
    return out


def _basis_sum(a) -> Prog:
    rows = _eigen_args(a)
    _geometric(rows)
    return Prog((), expr(f"sum(len(basis) for value, multiplicity, basis in sympy.Matrix({a.ordered()}).eigenvects())"))


def _basis_flat(a) -> Prog:
    rows = _eigen_args(a)
    _geometric(rows)
    return Prog((), expr(f"len([v for value, multiplicity, basis in sympy.Matrix({a.ordered()}).eigenvects() for v in basis])"))


def _size_reference(a) -> str:
    return str(sum(g for _, _, g in _geometric(_eigen_args(a))))


_SIZE = ("Give the total number of independent eigenvectors.", "Eigenbasis Size Gate")


def _triangular(rng: random.Random) -> list:
    """54.2.2's matrices: 3x3 or 4x4 upper triangular, either distinct diagonal entries 1..9 with free entries
    −3..3 above, or one eigenvalue L = 1..9 with a superdiagonal of zeros and ±1..3 (the generator's two kinds)."""
    n = rng.choice((3, 4))
    size = rng.randint(1, n)
    if size == n:
        diag = rng.sample(range(1, 10), n)
        return [[diag[i] if j == i else (rng.randint(-3, 3) if j > i else 0) for j in range(n)] for i in range(n)]
    lam = rng.randint(1, 9)
    zero_at = set(rng.sample(range(n - 1), size - 1))
    sup = [0 if i in zero_at else rng.choice((-3, -2, -1, 1, 2, 3)) for i in range(n - 1)]
    return [[lam if j == i else (sup[i] if j == i + 1 else 0) for j in range(n)] for i in range(n)]


def _matrix_text(rows: list) -> str:
    return "[" + ",".join("[" + ",".join(_signed(x) for x in r) + "]" for r in rows) + "]"


def _size_parity(rng: random.Random) -> Case:
    return Case(_frame(rng, _SIZE[0], f"A={_matrix_text(_triangular(rng))}", _SIZE[1]), "eigenbasis_size(d1)")


@register
def eigenbasis_size() -> Op:
    return _op("eigenbasis_size", (("A", T("Structure")),), INT,
               (Emitter("sum of the basis lengths of A.eigenvects()", _basis_sum),
                Emitter("count of the eigenvectors of A.eigenvects(), flattened", _basis_flat)),
               "int",
               "the `total number of independent eigenvectors` of a square matrix: the sum over its eigenvalues of "
               "the dimension of each eigenspace (the basis `.eigenvects()` returns)",
               ("total number of independent eigenvectors",), _size_parity, _size_reference)


DIAGONALIZABLE = ("diagonalizable", "defective")


def _diag_multiplicities(a) -> Prog:
    rows = _eigen_args(a)
    _geometric(rows)
    cond = f"all(len(basis) == multiplicity for value, multiplicity, basis in sympy.Matrix({a.ordered()}).eigenvects())"
    return Prog((), expr(f"{DIAGONALIZABLE[0]!r} if {cond} else {DIAGONALIZABLE[1]!r}"))


def _diag_count(a) -> Prog:
    rows = _eigen_args(a)
    _geometric(rows)
    m = a.name or "A"
    return Prog((f"{m} = sympy.Matrix({a.ordered()})",),
                expr(f"{DIAGONALIZABLE[0]!r} if sum(len(basis) for value, multiplicity, basis in {m}.eigenvects()) == "
                     f"{m}.rows else {DIAGONALIZABLE[1]!r}"))


def _diag_reference(a) -> str:
    """Every eigenvalue's geometric multiplicity n − rank(A − λI) equals its algebraic one."""
    return DIAGONALIZABLE[0] if all(m == g for _, m, g in _geometric(_eigen_args(a))) else DIAGONALIZABLE[1]


_DIAG = ("Decide whether the repeated-eigenvalue matrix is diagonalizable.", "Repeated Eigenvalue Gate")


def _repeated(rng: random.Random) -> list:
    """54.2.4's matrices: [[L, c12, c13], [0, μ, c23], [0, 0, L]], L ≠ μ in 1..9; half with c12 c23 = c13 (μ − L)
    (diagonalizable), half with any other entries (the generator's two kinds)."""
    lam = rng.randint(1, 9)
    mu = rng.choice([x for x in range(1, 10) if x != lam])
    e = mu - lam
    if rng.random() < 0.5:
        k, c23 = rng.choice((-2, -1, 1, 2)), rng.choice((-3, -2, -1, 1, 2, 3))
        c12, c13 = k * e, k * c23
    else:
        while True:
            c12, c13, c23 = rng.randint(-4, 4), rng.randint(-4, 4), rng.choice((-3, -2, -1, 1, 2, 3))
            if c12 * c23 - c13 * e:
                break
    return [[lam, c12, c13], [0, mu, c23], [0, 0, lam]]


def _diag_parity(rng: random.Random) -> Case:
    return Case(_frame(rng, _DIAG[0], f"A={_matrix_text(_repeated(rng))}", _DIAG[1]),
                "diagonalizable_or_defective(d1)")


@register
def diagonalizable_or_defective() -> Op:
    return _op("diagonalizable_or_defective", (("A", T("Structure")),), LABEL,
               (Emitter("every basis of A.eigenvects() as long as its multiplicity", _diag_multiplicities),
                Emitter("the basis lengths of A.eigenvects() sum to A.rows", _diag_count)),
               "label",
               "whether a square matrix is `diagonalizable` (an eigenbasis: every eigenvalue's eigenspace as large "
               "as its multiplicity) or defective; prints the 54.2.4 labels",
               ("diagonalizable",), _diag_parity, _diag_reference)


# ---------------------------------------------------------------- 55.4: shortest path in a small weighted DAG

def _edges(args) -> tuple:
    """((u, v, w), ...) of the five edges and (src, tgt), from the question's numbers in its order."""
    vals = [_int(t) for t in args]
    edges = tuple(tuple(vals[i:i + 3]) for i in range(0, 15, 3))
    src, tgt = vals[15], vals[16]
    if any(w < 0 for _, _, w in edges) or len({(u, v) for u, v, _ in edges}) != 5:
        raise NotApplicable("an edge weight is negative or an edge repeats")
    return edges, src, tgt


def _paths(edges: tuple, src: int, tgt: int) -> list:
    """Every path from src to tgt, as node tuples in lexicographic order; NotApplicable when the graph has a cycle
    (a path search that never ends is no weighted DAG)."""
    out = []

    def walk(path):
        node = path[-1]
        if node == tgt:
            out.append(tuple(path))
            return
        for u, v, _ in edges:
            if u == node:
                if v in path:
                    raise NotApplicable("the edges hold a cycle")
                walk(path + [v])

    walk([src])
    if not out:
        raise NotApplicable(f"no path from {src} to {tgt}")
    return sorted(out)


def _weight_dict(edges: tuple) -> str:
    return "w = {" + ", ".join(f"({u}, {v}): {w}" for u, v, w in edges) + "}"


def _path_sum(p: tuple) -> str:
    return " + ".join(f"w[{a}, {b}]" for a, b in zip(p, p[1:]))


def _sp_min(*args) -> Prog:
    edges, src, tgt = _edges(args)
    paths = _paths(edges, src, tgt)
    return Prog((_weight_dict(edges),), f"min({', '.join(_path_sum(p) for p in paths)})")


def _sp_sympy(*args) -> Prog:
    edges, src, tgt = _edges(args)
    paths = _paths(edges, src, tgt)
    if len(paths) < 2:
        raise NotApplicable("one path: no minimum to take")
    return Prog((_weight_dict(edges),), f"sympy.Min({', '.join(_path_sum(p) for p in paths)})")


def _sp_reference(*args) -> str:
    """Dijkstra from src over the edge list (no path is enumerated)."""
    vals = [int(t.atom.value) for t in args]
    edges = [tuple(vals[i:i + 3]) for i in range(0, 15, 3)]
    src, tgt = vals[15], vals[16]
    dist, done = {src: 0}, set()
    while True:
        open_ = [n for n in dist if n not in done]
        if not open_:
            break
        node = min(open_, key=lambda n: dist[n])
        done.add(node)
        for u, v, w in edges:
            if u == node and dist[node] + w < dist.get(v, math.inf):
                dist[v] = dist[node] + w
    return str(dist[tgt])


_SP = ("Compute the shortest distance from source to target.", "Shortest Path Invariants")


def _sp_parity(rng: random.Random) -> Case:
    """55.4: the generator's DAG 0→1, 0→2, 2→1, 1→3, 2→3, weights 1..9, from 0 to 3."""
    w = [rng.randint(1, 9) for _ in range(5)]
    surface = (f"0→1 w={w[0]}, 0→2 w={w[1]}, 2→1 w={w[2]}, 1→3 w={w[3]}, 2→3 w={w[4]}, src=0, tgt=3")
    refs = ", ".join(f"n{k}" for k in range(1, 18))
    return Case(_frame(rng, _SP[0], surface, _SP[1]), f"shortest_path_5({refs})")


@register
def shortest_path_5() -> Op:
    names = [f"{x}{k}" for k in range(1, 6) for x in ("u", "v", "w")] + ["src", "tgt"]
    return _op("shortest_path_5", tuple((n, T("Int")) for n in names), INT,
               (Emitter("min over the paths of their weights from the dict w", _sp_min),
                Emitter("sympy.Min over the paths of their weights", _sp_sympy)),
               "int",
               "the `shortest distance from source to target` in a weighted DAG of five edges u→v w=…: the least "
               "total weight over every path from src to tgt",
               ("shortest distance from source to target",), _sp_parity, _sp_reference)


# ---------------------------------------------------------------- 55.5: ordered compositions with a stated step set

def _steps(steps, n) -> tuple:
    """(the step set, n): positive distinct integer steps and a target n ≥ 0 (NotApplicable otherwise)."""
    node = steps.atom.node
    if node[0] != "group" or node[1] != "{" or any(x[:2] != ("atom", "number") for x in node[3]):
        raise NotApplicable(f"{steps.atom.text!r} is not a set of numbers")
    vals = [int(x[2]) for x in node[3]]
    if not vals or min(vals) < 1 or len(set(vals)) != len(vals):
        raise NotApplicable(f"the steps {vals} are not distinct positive integers")
    return vals, _int(n)


def _comp_loop(steps, n, t) -> Prog:
    """The table of counts by total, one total per pass (a declared loop, STYLE §4.3): the next total m takes the
    count of m − s for each step s ≤ m."""
    _, target = _steps(steps, n)
    if target < 0:
        raise NotApplicable("a negative target")
    step = f"while len(ways) <= {n.py}:\n    ways = ways + [sum(ways[-s] for s in {steps.py} if s <= len(ways))]"
    return Prog(("ways = [1]", step), f"ways[{n.py}]")


def _comp_series(steps, n, t) -> Prog:
    """The coefficient of tⁿ in 1 / (1 − Σ tˢ), the generating function of the compositions."""
    _, target = _steps(steps, n)
    if target < 0:
        raise NotApplicable("a negative target")
    return Prog((), f"sympy.series(1 / (1 - sum({t.py} ** s for s in {steps.py})), {t.py}, 0, {n.py} + 1)"
                    f".coeff({t.py}, {n.py})")


def _comp_product(steps, n, t) -> Prog:
    """Every sequence of steps of length 0..n, counted when it sums to n (n ≤ 18: at most 2^19 sequences)."""
    vals, target = _steps(steps, n)
    if not 0 <= target <= 18 or len(vals) > 2:
        raise NotApplicable("too many step sequences to enumerate")
    return Prog((), expr(f"sum(1 for k in range({n.py} + 1) for seq in itertools.product({steps.py}, repeat=k) "
                         f"if sum(seq) == {n.py})"))


def _comp_reference(steps, n) -> str:
    """By how many of each step a composition uses: the multinomial (Σ c)! / Π c! summed over every count vector
    with Σ s·c_s = n."""
    vals, target = _steps(steps, n)
    total = 0

    def walk(i, left, counts):
        nonlocal total
        if i == len(vals):
            if left == 0:
                ways = math.factorial(sum(counts))
                for c in counts:
                    ways //= math.factorial(c)
                total += ways
            return
        for c in range(left // vals[i] + 1):
            walk(i + 1, left - c * vals[i], counts + [c])

    walk(0, target, [])
    return str(total)


_COMP = ("Count ordered step compositions reaching n.", "Dynamic Programming Recurrences")


def _comp_parity(rng: random.Random) -> Case:
    """55.5: steps {1, 2}, n = 3..40 (the generator's ranges)."""
    n = rng.randint(3, 40)
    return Case(_frame(rng, _COMP[0], f"steps∈\\{{1,2\\}}, n={n}, ordered", _COMP[1]), "step_compositions(d1, n3)",
                declare="letters=t")


@register
def step_compositions() -> Op:
    return _op("step_compositions", (("steps", T("Structure")), ("n", T("Int"))), INT,
               (Emitter("the table of counts by total, one total per loop pass", _comp_loop, loop=True),
                Emitter("the coefficient of t^n in 1 / (1 - sum of t^s), by sympy.series", _comp_series),
                Emitter("count the itertools.product sequences of steps that sum to n", _comp_product)),
               "int",
               "the `ordered step compositions reaching n`: sequences of steps from the stated set that sum to n, by "
               "their counts per total, by the generating function 1 / (1 − Σ tˢ), or by listing the sequences",
               ("ordered step compositions reaching n",), _comp_parity, _comp_reference, fresh=("t",))
