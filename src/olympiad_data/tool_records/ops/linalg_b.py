"""Python ops of the band 32-33 linear-algebra dual lanes (W-API2; maintainer ruling 6, 2026-11-06).

Ruling 6 gives Python lanes to the library calls that the Lean-only linear-algebra stages teach in no record
(`sympy.Matrix` and its methods). Each op is the Python half of a dual lane (STYLE §6.1, `lane_spec.DUAL_STAGES`;
T-012: the question ends with `Use Python.` or `Use Lean.`); the Lean half keeps its own op (`ops/lean_linalg.py`,
`ops/lean_analysis.py`). A program checks the definition, not the hand method the stage teaches (STYLE §4.3), so
the Python route is the library's (`.eigenvals`, `.rank`, `.nullspace`, `sympy.GramSchmidt`, `.QRdecomposition`).

| op | asks for (stage) | emitters (one program shape each) |
|---|---|---|
| `eigenvalue_list(A)` | the eigenvalues of a 2x2 matrix, ascending (33.4, 33.13, 33.14) | `sorted(A.eigenvals())`; `sorted(A.eigenvals(multiple=True))`; `sorted(sympy.roots(A.charpoly(), multiple=True))` |
| `basis_dimension(c1, c2)` | whether c1, c2 form a basis of R², and the dimension of their span (33.2) | the rank; the length of `.rowspace()`; the length of `.columnspace()` of the matrix whose columns are c1, c2 |
| `rank_nullity_columns(A, n)` | the rank and nullity of A with n columns (32.9) | `.rank()` and `len(.nullspace())`; the rank and n − rank; `len(.rowspace())`; `len(.columnspace())` |
| `det_rank(A)` | the determinant and rank of A (32.12) | `.det()` with `.rank()`, `len(.rowspace())` or `len(.columnspace())` |
| `basis_coordinates(B, x)` | the coordinates c of x in the basis given by the columns of B, Bc = x (33.3) | `B.solve(x)`; `B.inv() * x` |
| `vector_projection(u, v)` | the orthogonal projection of v onto u (33.7) | `v.project(u)`; (v·u / u·u) u; the projection matrix u uᵀ / (u·u) applied to v |
| `gram_schmidt_pair(u1, v2)` | u1 and v2 orthogonalized against u1, not normalized, as the rows of a matrix (33.8) | `sympy.GramSchmidt`; v2 − `v2.project(u1)`; v2 − (v2·u1 / u1·u1) u1 |
| `least_squares_one_column(A, b)` | x̂ of the least-squares problem for a one-column A (33.9) | `A.solve_least_squares(b)`; the normal equations by `.inv()`; the normal equations by `.solve()`; `.QRdecomposition()` and R x̂ = Qᵀ b |
| `quadratic_form_value(A, x)` | xᵀ A x (33.10) | `(x.T * A * x)[0]`; `x.dot(A * x)` |

A matrix or vector is the question's structure (`dN`), written as `sympy.Matrix(...)` with every fraction entry a
`sympy.Rational` (STYLE §4.3: a program with sympy uses sympy numbers, never `Fraction`). A structure the program
reads twice is bound once under the question's name (`A`, `u`, `x`); one read once is written in place.

Every op has a `parity` generator inside its stage's ranges (`generators/linear_algebra.py`), in that stage's own
frames (never the bare `Solve this ...` frame, which the lanes exclude where it names no operation), and a
`reference` computed by a route no emitter takes (N-54): the quadratic formula over the trace and determinant, the
2x2 minors, Cramer's rule, the projection coefficient in `Fraction`s.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

from olympiad_data.core.text_norm import RENDER_MINUS
from olympiad_data.tool_records.ops.registry import Case, Emitter, NotApplicable, Op, Prog, T, register

STRUCTURE = T("Structure")


def _op(name: str, params: tuple, result_type, emitters: tuple, comparator: str, why: str, words: tuple, parity,
        reference, determined: tuple = ()) -> Op:
    return Op(name=name, params=params, result_type=result_type, python_emitters=emitters, comparator=comparator,
              why=why, words=words, parity=parity, reference=reference, module="linalg_b", determined=determined)


# ---------------------------------------------------------------- reading a structure

def _entry(node) -> tuple:
    """(value, Python source) of one structure entry: an integer, or a fraction p/q as `sympy.Rational(p, q)`."""
    if node[:2] != ("atom", "number"):
        raise NotApplicable(f"the entry {node!r} is not a number")
    text = node[2].replace(RENDER_MINUS, "-")
    if "." in text:
        raise NotApplicable(f"the entry {text!r} is a decimal")
    if "/" in text:
        p, q = (int(x) for x in text.split("/"))
        if q == 0:
            raise NotApplicable(f"the entry {text!r} divides by 0")
        return Fraction(p, q), f"sympy.Rational({p}, {q})"
    return Fraction(int(text)), str(int(text))


def _group(a) -> tuple:
    node = getattr(a.atom, "node", None)
    if not isinstance(node, tuple) or node[0] != "group" or node[2] or not node[3]:
        raise NotApplicable(f"{getattr(a.atom, 'text', a)!r} is not a list")
    return node[3]


def _vector(a) -> tuple:
    """(values, source) of a flat list of numbers (`[−5,−4]`): source `[-5, -4]`."""
    items = _group(a)
    pairs = [_entry(x) for x in items]
    return [v for v, _ in pairs], "[" + ", ".join(s for _, s in pairs) + "]"


def _matrix(a) -> tuple:
    """(rows of values, source) of a rectangular list of number rows (`[[1,1/2],[1/2,1]]`)."""
    rows = _group(a)
    if any(r[0] != "group" or r[2] or not r[3] for r in rows):
        raise NotApplicable(f"{a.atom.text!r} is not a list of rows")
    parsed = [[_entry(x) for x in r[3]] for r in rows]
    if len({len(r) for r in parsed}) != 1:
        raise NotApplicable(f"{a.atom.text!r}: the rows differ in length")
    values = [[v for v, _ in r] for r in parsed]
    return values, "[" + ", ".join("[" + ", ".join(s for _, s in r) + "]" for r in parsed) + "]"


def _square2(a) -> tuple:
    values, src = _matrix(a)
    if len(values) != 2 or len(values[0]) != 2:
        raise NotApplicable(f"{a.atom.text!r} is not a 2x2 matrix")
    return values, src


def _name(a, default: str) -> str:
    return a.name or default


# ---------------------------------------------------------------- printing a reference

def _q(x: Fraction) -> str:
    """A rational as sympy prints it (`-3`, `1/2`)."""
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def _matrix_text(rows) -> str:
    return "Matrix([" + ", ".join("[" + ", ".join(_q(x) for x in r) + "]" for r in rows) + "])"


def _column_text(vals) -> str:
    return _matrix_text([[x] for x in vals])


def _det2(m) -> Fraction:
    return m[0][0] * m[1][1] - m[0][1] * m[1][0]


def _rational_sqrt(x: Fraction) -> Fraction | None:
    if x < 0:
        return None
    p, q = math.isqrt(x.numerator), math.isqrt(x.denominator)
    return Fraction(p, q) if p * p == x.numerator and q * q == x.denominator else None


def _rank_by_minors(m) -> int:
    """The rank of a 2-row matrix from its 2x2 minors (the generator's route, not sympy's)."""
    cols = len(m[0])
    if any(m[0][i] * m[1][j] - m[0][j] * m[1][i] for i in range(cols) for j in range(i + 1, cols)):
        return 2
    return 1 if any(x for r in m for x in r) else 0


# ---------------------------------------------------------------- question text for parity (the generators' notation)

def _qnum(x: Fraction) -> str:
    return _q(x).replace("-", RENDER_MINUS)


def _qvec(vals) -> str:
    return "[" + ",".join(_qnum(Fraction(v)) for v in vals) + "]"


def _qmat(rows) -> str:
    return "[" + ",".join(_qvec(r) for r in rows) + "]"


def _spin(rng: random.Random, core: str, title: str, surface: str, edge: bool = False) -> str:
    """`linear_algebra._spin` without the bare `Solve this {subject}. Values:` frame."""
    subject = title[:1].lower() + title[1:]
    frames = [f"{core} Data: {surface}.", f"{title}. {core} Given {surface}.", f"{core} Here {surface}.",
              f"Work the exact case. {core} Data: {surface}.", f"Task ({subject}): {core} Setup: {surface}.",
              f"{core} Use the stated data: {surface}.", f"Compute exactly. {core} Inputs: {surface}."]
    if edge:
        frames += [f"Edge case — {core} Check the data: {surface}.", f"Degenerate {subject}: {core} Data: {surface}."]
    return rng.choice(frames)


def _ri(rng: random.Random, lo: int, hi: int, nz: bool = False) -> int:
    while True:
        v = rng.randint(lo, hi)
        if not nz or v:
            return v


# ---------------------------------------------------------------- 33.4, 33.13, 33.14: the eigenvalues

def _eigen_pair(A) -> tuple:
    """The two eigenvalues of a 2x2 matrix, ascending, by the quadratic formula over tr and det; None when they are
    not two distinct rationals."""
    m, _ = _square2(A)
    tr, det = m[0][0] + m[1][1], _det2(m)
    root = _rational_sqrt(tr * tr - 4 * det)
    if root is None or root == 0:
        return None
    return (tr - root) / 2, (tr + root) / 2


def _distinct_rational(A) -> str:
    _, src = _square2(A)
    if _eigen_pair(A) is None:
        raise NotApplicable("the eigenvalues are not two distinct rationals: `eigenvals()` keys drop a multiplicity")
    return src


def _ev_keys(A) -> Prog:
    return Prog((), f"sorted(sympy.Matrix({_distinct_rational(A)}).eigenvals())")


def _ev_multiple(A) -> Prog:
    _, src = _square2(A)
    return Prog((), f"sorted(sympy.Matrix({src}).eigenvals(multiple=True))")


def _ev_charpoly(A) -> Prog:
    _, src = _square2(A)
    return Prog((), f"sorted(sympy.roots(sympy.Matrix({src}).charpoly(), multiple=True))")


def _ev_reference(A) -> str:
    pair = _eigen_pair(A)
    if pair is None:
        raise ValueError("the reference covers two distinct rational eigenvalues (the band-33 lanes)")
    return "[" + ", ".join(_q(x) for x in pair) + "]"


_RATIONAL_EIG_POOL = (Fraction(0), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(3, 4),
                      Fraction(1))
_UNIMODULAR_P = (((1, 1), (1, 2)), ((2, 1), (1, 1)), ((1, 2), (1, 1)), ((2, 3), (1, 2)))


def _ev_parity(rng: random.Random) -> Case:
    """33.4 (integer entries in [-6, 6], an off-diagonal entry nonzero, two distinct integer eigenvalues), 33.13
    ([[1, r], [r, 1]], r = num/den) or 33.14 (P D P⁻¹, eigenvalues in [0, 1])."""
    kind = rng.randrange(3)
    if kind == 0:
        while True:
            a = [[rng.randint(-6, 6) for _ in range(2)] for _ in range(2)]
            if a[0][1] == 0 and a[1][0] == 0:
                continue
            tr, det = a[0][0] + a[1][1], a[0][0] * a[1][1] - a[0][1] * a[1][0]
            disc = tr * tr - 4 * det
            if disc > 0 and math.isqrt(disc) ** 2 == disc and (tr + math.isqrt(disc)) % 2 == 0:
                break
        title = "Eigenvalues"
    elif kind == 1:
        den = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16, 20])
        r = Fraction(rng.randint(1, den - 1), den)
        a, title = [[1, r], [r, 1]], "Symmetric Eigenvalues (Correlation Form)"
    else:
        l1, l2 = sorted(rng.sample(_RATIONAL_EIG_POOL, 2))
        (p, q), (s, t) = rng.choice(_UNIMODULAR_P)
        det_p = p * t - q * s
        inv = [[Fraction(t, det_p), Fraction(-q, det_p)], [Fraction(-s, det_p), Fraction(p, det_p)]]
        pd = [[p * l1, q * l2], [s * l1, t * l2]]
        a = [[sum(pd[i][k] * inv[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
        title = "Rational Eigenvalues in [0,1]"
    # 33.14's title states the [0,1] the eigenvalues lie in, which no program reads: the lane's `wording: 0 1`
    return Case(_spin(rng, "Find the eigenvalues of A.", title, f"A={_qmat(a)}"), "eigenvalue_list(d1)",
                wording="0 1" if kind == 2 else "")


@register
def eigenvalue_list() -> Op:
    return _op("eigenvalue_list", (("A", STRUCTURE),), T("List[Rational]"),
               (Emitter("sorted(Matrix(A).eigenvals())", _ev_keys),
                Emitter("sorted(Matrix(A).eigenvals(multiple=True))", _ev_multiple),
                Emitter("sorted(roots(Matrix(A).charpoly(), multiple=True))", _ev_charpoly)),
               "list",
               "`the eigenvalues of A`, a 2x2 matrix, ascending (33.4, 33.13, 33.14)",
               ("the eigenvalues of A",),
               _ev_parity, _ev_reference)


# ---------------------------------------------------------------- 33.2: basis of R² and the dimension of the span

def _pair_rows(c1, c2) -> str:
    v1, s1 = _vector(c1)
    v2, s2 = _vector(c2)
    if len(v1) != 2 or len(v2) != 2:
        raise NotApplicable("c1, c2 are not vectors of R²")
    return f"[{s1}, {s2}]"


def _verdict(r: str) -> str:
    return f"('basis' if {r} == 2 else 'not_basis', {r})"


def _bd_rank(c1, c2) -> Prog:
    return Prog((f"r = sympy.Matrix({_pair_rows(c1, c2)}).rank()",), _verdict("r"))


def _bd_rowspace(c1, c2) -> Prog:
    return Prog((f"r = len(sympy.Matrix({_pair_rows(c1, c2)}).rowspace())",), _verdict("r"))


def _bd_columnspace(c1, c2) -> Prog:
    return Prog((f"r = len(sympy.Matrix({_pair_rows(c1, c2)}).T.columnspace())",), _verdict("r"))


def _bd_reference(c1, c2) -> str:
    rank = _rank_by_minors([_vector(c1)[0], _vector(c2)[0]])
    return f"('{'basis' if rank == 2 else 'not_basis'}', {rank})"


def _bd_parity(rng: random.Random) -> Case:
    """`_b_basis_dimension`: c1 in [-5, 5]² with c1[0] ≠ 0; c2 = k c1 (k in [-3, 3] \\ {0}) or free."""
    c1 = [_ri(rng, -5, 5, nz=True), _ri(rng, -5, 5)]
    if rng.random() < 0.5:
        k = _ri(rng, -3, 3, nz=True)
        c2 = [k * c1[0], k * c1[1]]
    else:
        c2 = [_ri(rng, -5, 5), _ri(rng, -5, 5, nz=True)]
    q = _spin(rng, "Do c1, c2 form a basis of R²? Give the dimension of their span.", "Basis and Dimension",
              f"c1={_qvec(c1)}, c2={_qvec(c2)}", edge=rng.random() < 0.2)
    return Case(q, "basis_dimension(d1, d2)")


@register
def basis_dimension() -> Op:
    return _op("basis_dimension", (("c1", STRUCTURE), ("c2", STRUCTURE)), T("Tuple[Label, Int]"),
               (Emitter("r = Matrix([c1, c2]).rank()", _bd_rank),
                Emitter("r = len(Matrix([c1, c2]).rowspace())", _bd_rowspace),
                Emitter("r = len(Matrix([c1, c2]).T.columnspace())", _bd_columnspace)),
               "record",
               "do two vectors `form a basis of R²` (rank 2), and `the dimension of their span` (33.2)",
               ("form a basis of R²", "the dimension of their span"),
               _bd_parity, _bd_reference)


# ---------------------------------------------------------------- 32.9: rank and nullity

def _rn_matrix(A, n) -> tuple:
    m, src = _matrix(A)
    cols = n.atom.value
    if not cols.is_Integer or int(cols) != len(m[0]):
        raise NotApplicable(f"the question's column count {n.atom.text!r} is not the column count of A")
    return src, n.py


def _rn_nullspace(A, n) -> Prog:
    src, cols = _rn_matrix(A, n)
    a = _name(A, "A")
    return Prog((f"{a} = sympy.Matrix({src})",), f"({a}.rank(), len({a}.nullspace()))", consumed=(cols,))


def _rn_difference(A, n) -> Prog:
    src, cols = _rn_matrix(A, n)
    return Prog((f"r = sympy.Matrix({src}).rank()",), f"(r, {cols} - r)")


def _rn_rowspace(A, n) -> Prog:
    src, cols = _rn_matrix(A, n)
    a = _name(A, "A")
    return Prog((f"{a} = sympy.Matrix({src})",), f"(len({a}.rowspace()), len({a}.nullspace()))", consumed=(cols,))


def _rn_columnspace(A, n) -> Prog:
    src, cols = _rn_matrix(A, n)
    a = _name(A, "A")
    return Prog((f"{a} = sympy.Matrix({src})",), f"(len({a}.columnspace()), len({a}.nullspace()))",
                consumed=(cols,))


def _rn_reference(A, n) -> str:
    m, _ = _matrix(A)
    if len(m) != 2:
        raise ValueError("the reference covers the 2-row matrices of 32.9")
    rank = _rank_by_minors(m)
    return f"({rank}, {len(m[0]) - rank})"


def _rn_parity(rng: random.Random) -> Case:
    """`_b_rank_nullity`: a zero 2x3 (15%), rank 1 (a row and k times it, 40%), or entries in [-9, 9]."""
    r = rng.random()
    if r < 0.15:
        a = [[0, 0, 0], [0, 0, 0]]
    elif r < 0.55:
        row = [0, 0, 0]
        while not any(row):
            row = [_ri(rng, -6, 6) for _ in range(3)]
        k = _ri(rng, -3, 3, nz=True)
        a = [row, [k * x for x in row]]
    else:
        a = [[rng.randint(-9, 9) for _ in range(3)] for _ in range(2)]
    q = _spin(rng, "Compute the rank and nullity of A (3 columns).", "Rank and Nullity", f"A={_qmat(a)}",
              edge=rng.random() < 0.2)
    return Case(q, "rank_nullity_columns(d1, n1)")


@register
def rank_nullity_columns() -> Op:
    return _op("rank_nullity_columns", (("A", STRUCTURE), ("n", T("Int"))), T("Tuple[Int, Int]"),
               (Emitter("(A.rank(), len(A.nullspace()))", _rn_nullspace),
                Emitter("r = A.rank(); (r, n - r)", _rn_difference),
                Emitter("(len(A.rowspace()), len(A.nullspace()))", _rn_rowspace),
                Emitter("(len(A.columnspace()), len(A.nullspace()))", _rn_columnspace)),
               "record",
               "`the rank and nullity of A` for a matrix of n `columns` (32.9)",
               ("the rank and nullity of A", "columns"),
               _rn_parity, _rn_reference,
               determined=(("n", "the column count of A: the written matrix fixes it (`_rn_matrix` refuses another "
                                 "n)"),))


# ---------------------------------------------------------------- 32.12: det and rank

def _dr(A, rank_expr: str) -> Prog:
    _, src = _square2(A)
    a = _name(A, "A")
    return Prog((f"{a} = sympy.Matrix({src})",), f"({a}.det(), {rank_expr.format(a=a)})")


def _dr_rank(A) -> Prog:
    return _dr(A, "{a}.rank()")


def _dr_rowspace(A) -> Prog:
    return _dr(A, "len({a}.rowspace())")


def _dr_columnspace(A) -> Prog:
    return _dr(A, "len({a}.columnspace())")


def _dr_reference(A) -> str:
    m, _ = _square2(A)
    return f"({_q(_det2(m))}, {_rank_by_minors(m)})"


def _dr_parity(rng: random.Random) -> Case:
    """`_b_stage32_assembly`: a nonzero 2x2 with entries in [-6, 6]."""
    a = [[0, 0], [0, 0]]
    while a == [[0, 0], [0, 0]]:
        a = [[rng.randint(-6, 6) for _ in range(2)] for _ in range(2)]
    q = _spin(rng, "Assemble det and rank of A.", "Computational Linear Algebra Assembly", f"A={_qmat(a)}",
              edge=rng.random() < 0.2)
    return Case(q, "det_rank(d1)")


@register
def det_rank() -> Op:
    return _op("det_rank", (("A", STRUCTURE),), T("Tuple[Rational, Int]"),
               (Emitter("(A.det(), A.rank())", _dr_rank),
                Emitter("(A.det(), len(A.rowspace()))", _dr_rowspace),
                Emitter("(A.det(), len(A.columnspace()))", _dr_columnspace)),
               "record",
               "the `det and rank of A`, a 2x2 matrix (32.12)",
               ("det and rank of A",),
               _dr_parity, _dr_reference)


# ---------------------------------------------------------------- 33.3: coordinates in a basis

def _bc(B, x) -> tuple:
    m, bsrc = _square2(B)
    v, xsrc = _vector(x)
    if len(v) != 2:
        raise NotApplicable("x is not a vector of R²")
    if _det2(m) == 0:
        raise NotApplicable("the columns of B are not a basis (det B = 0)")
    return bsrc, xsrc


def _bc_solve(B, x) -> Prog:
    b, v = _bc(B, x)
    return Prog((), f"sympy.Matrix({b}).solve(sympy.Matrix({v}))")


def _bc_inverse(B, x) -> Prog:
    b, v = _bc(B, x)
    return Prog((), f"sympy.Matrix({b}).inv() * sympy.Matrix({v})")


def _bc_reference(B, x) -> str:
    """Cramer's rule."""
    m, _ = _square2(B)
    v, _ = _vector(x)
    det = _det2(m)
    return _column_text([(v[0] * m[1][1] - m[0][1] * v[1]) / det, (m[0][0] * v[1] - v[0] * m[1][0]) / det])


def _bc_parity(rng: random.Random) -> Case:
    """`_b_change_basis`: B in [-9, 9] with det B ≠ 0, c in [-4, 4]², x = B c."""
    while True:
        b = [[rng.randint(-9, 9) for _ in range(2)] for _ in range(2)]
        if _det2(b):
            break
    c = [rng.randint(-4, 4), rng.randint(-4, 4)]
    x = [b[0][0] * c[0] + b[0][1] * c[1], b[1][0] * c[0] + b[1][1] * c[1]]
    q = _spin(rng, "Find the coordinates of x in the basis given by the columns of B.", "Change of Basis",
              f"B={_qmat(b)}, x={_qvec(x)}", edge=rng.random() < 0.2)
    return Case(q, "basis_coordinates(d1, d2)")


@register
def basis_coordinates() -> Op:
    return _op("basis_coordinates", (("B", STRUCTURE), ("x", STRUCTURE)), T("Matrix"),
               (Emitter("Matrix(B).solve(Matrix(x))", _bc_solve),
                Emitter("Matrix(B).inv() * Matrix(x)", _bc_inverse)),
               "vector",
               "`the coordinates of x in the basis given by the columns of B`: the c with B c = x (33.3)",
               ("the coordinates of x in the basis given by the columns of B",),
               _bc_parity, _bc_reference)


# ---------------------------------------------------------------- 33.7: the orthogonal projection of v onto u

def _uv(u, v) -> tuple:
    uv, usrc = _vector(u)
    vv, vsrc = _vector(v)
    if len(uv) != len(vv):
        raise NotApplicable("u and v differ in length")
    if not any(uv):
        raise NotApplicable("u = 0: there is no projection onto it")
    return usrc, vsrc


def _vp_project(u, v) -> Prog:
    us, vs = _uv(u, v)
    return Prog((), f"sympy.Matrix({vs}).project(sympy.Matrix({us}))")


def _vp_dot(u, v) -> Prog:
    us, vs = _uv(u, v)
    n = _name(u, "u")
    return Prog((f"{n} = sympy.Matrix({us})",), f"sympy.Matrix({vs}).dot({n}) / {n}.dot({n}) * {n}")


def _vp_matrix(u, v) -> Prog:
    us, vs = _uv(u, v)
    n = _name(u, "u")
    return Prog((f"{n} = sympy.Matrix({us})",), f"{n} * {n}.T * sympy.Matrix({vs}) / {n}.dot({n})")


def _vp_reference(u, v) -> str:
    uv, vv = _vector(u)[0], _vector(v)[0]
    c = sum(a * b for a, b in zip(uv, vv)) / sum(a * a for a in uv)
    return _column_text([c * a for a in uv])


def _vp_parity(rng: random.Random) -> Case:
    """`_b_projection`: u in [-5, 5]² with u[0] ≠ 0, v in [-5, 5]²."""
    u = [_ri(rng, -5, 5, nz=True), _ri(rng, -5, 5)]
    v = [_ri(rng, -5, 5), _ri(rng, -5, 5)]
    q = _spin(rng, "Compute the orthogonal projection of v onto u.", "Orthogonality and Projections",
              f"u={_qvec(u)}, v={_qvec(v)}", edge=rng.random() < 0.2)
    return Case(q, "vector_projection(d1, d2)")


@register
def vector_projection() -> Op:
    return _op("vector_projection", (("u", STRUCTURE), ("v", STRUCTURE)), T("Matrix"),
               (Emitter("Matrix(v).project(Matrix(u))", _vp_project),
                Emitter("(v·u / u·u) u", _vp_dot),
                Emitter("u uᵀ v / (u·u)", _vp_matrix)),
               "vector",
               "`the orthogonal projection of v onto u` (33.7)",
               ("the orthogonal projection of v onto u",),
               _vp_parity, _vp_reference)


# ---------------------------------------------------------------- 33.8: Gram-Schmidt on two vectors

def _gs(u1, v2) -> tuple:
    a, asrc = _vector(u1)
    b, bsrc = _vector(v2)
    if len(a) != len(b):
        raise NotApplicable("u1 and v2 differ in length")
    if not any(a):
        raise NotApplicable("u1 = 0")
    return asrc, bsrc


def _gs_library(u1, v2) -> Prog:
    a, b = _gs(u1, v2)
    x, y = _vector(u1)[0], _vector(v2)[0]
    if len(x) != 2 or x[0] * y[1] - x[1] * y[0] == 0:
        raise NotApplicable("v2 is a multiple of u1 (or not in R²): `sympy.GramSchmidt` refuses the dependent pair")
    return Prog((), f"sympy.Matrix([w.T for w in sympy.GramSchmidt([sympy.Matrix({a}), sympy.Matrix({b})])])")


def _gs_names(u1, v2) -> tuple:
    a, b = _gs(u1, v2)
    n1, n2 = _name(u1, "u1"), _name(v2, "v2")
    return n1, n2, (f"{n1} = sympy.Matrix({a})", f"{n2} = sympy.Matrix({b})")


def _gs_project(u1, v2) -> Prog:
    n1, n2, lines = _gs_names(u1, v2)
    return Prog(lines, f"sympy.Matrix([{n1}.T, ({n2} - {n2}.project({n1})).T])")


def _gs_dot(u1, v2) -> Prog:
    n1, n2, lines = _gs_names(u1, v2)
    return Prog(lines, f"sympy.Matrix([{n1}.T, ({n2} - {n2}.dot({n1}) / {n1}.dot({n1}) * {n1}).T])")


def _gs_reference(u1, v2) -> str:
    a, b = _vector(u1)[0], _vector(v2)[0]
    c = sum(x * y for x, y in zip(a, b)) / sum(x * x for x in a)
    return _matrix_text([a, [y - c * x for x, y in zip(a, b)]])


def _gs_parity(rng: random.Random) -> Case:
    """`_b_gram_schmidt`: u1 in [-5, 5]² with u1[0] ≠ 0, v2 in [-5, 5]² (v2 ∥ u1 is drawn too: the library emitter
    steps aside there)."""
    u1 = [_ri(rng, -5, 5, nz=True), _ri(rng, -5, 5)]
    v2 = [_ri(rng, -5, 5), _ri(rng, -5, 5)]
    q = _spin(rng, "Orthogonalize v2 against u1 (Gram-Schmidt).", "Gram-Schmidt Lite",
              f"u1={_qvec(u1)}, v2={_qvec(v2)}", edge=rng.random() < 0.2)
    return Case(q, "gram_schmidt_pair(d1, d2)")


@register
def gram_schmidt_pair() -> Op:
    return _op("gram_schmidt_pair", (("u1", STRUCTURE), ("v2", STRUCTURE)), T("Matrix"),
               (Emitter("Matrix([w.T for w in GramSchmidt([u1, v2])])", _gs_library),
                Emitter("rows u1, v2 − v2.project(u1)", _gs_project),
                Emitter("rows u1, v2 − (v2·u1 / u1·u1) u1", _gs_dot)),
               "matrix",
               "`Orthogonalize v2 against u1` by `Gram-Schmidt`, not normalized: the rows u1 and v2 − proj_u1 v2 (33.8)",
               ("Orthogonalize v2 against u1", "Gram-Schmidt"),
               _gs_parity, _gs_reference)


# ---------------------------------------------------------------- 33.9: least squares for one column

def _ls(A, b) -> tuple:
    m, asrc = _matrix(A)
    v, bsrc = _vector(b)
    if len(m[0]) != 1 or len(m) != len(v):
        raise NotApplicable(f"A is not one column of {len(v)} rows")
    if not any(r[0] for r in m):
        raise NotApplicable("A = 0: AᵀA is singular")
    return asrc, bsrc


def _ls_library(A, b) -> Prog:
    a, v = _ls(A, b)
    return Prog((), f"sympy.Matrix({a}).solve_least_squares(sympy.Matrix({v}))[0]")


def _ls_inverse(A, b) -> Prog:
    a, v = _ls(A, b)
    n = _name(A, "A")
    return Prog((f"{n} = sympy.Matrix({a})",), f"(({n}.T * {n}).inv() * {n}.T * sympy.Matrix({v}))[0]")


def _ls_solve(A, b) -> Prog:
    a, v = _ls(A, b)
    n = _name(A, "A")
    return Prog((f"{n} = sympy.Matrix({a})",), f"({n}.T * {n}).solve({n}.T * sympy.Matrix({v}))[0]")


def _ls_qr(A, b) -> Prog:
    a, v = _ls(A, b)
    return Prog((f"Q, R = sympy.Matrix({a}).QRdecomposition()",), f"R.solve(Q.T * sympy.Matrix({v}))[0]")


def _ls_reference(A, b) -> str:
    col = [r[0] for r in _matrix(A)[0]]
    v = _vector(b)[0]
    return _q(sum(x * y for x, y in zip(col, v)) / sum(x * x for x in col))


def _ls_parity(rng: random.Random) -> Case:
    """`_b_least_squares`: a column of three entries in [1, 5], b in [-4, 6]³."""
    col = [rng.randint(1, 5) for _ in range(3)]
    b = [rng.randint(-4, 6) for _ in range(3)]
    q = _spin(rng, "Solve the least-squares normal equations for x̂.", "Least Squares",
              f"A={_qmat([[c] for c in col])}, b={_qvec(b)}", edge=rng.random() < 0.2)
    return Case(q, "least_squares_one_column(d1, d2)")


@register
def least_squares_one_column() -> Op:
    return _op("least_squares_one_column", (("A", STRUCTURE), ("b", STRUCTURE)), T("Rational"),
               (Emitter("Matrix(A).solve_least_squares(Matrix(b))[0]", _ls_library),
                Emitter("((AᵀA)⁻¹ Aᵀ b)[0]", _ls_inverse),
                Emitter("(AᵀA).solve(Aᵀ b)[0]", _ls_solve),
                Emitter("Q, R = A.QRdecomposition(); R.solve(Qᵀ b)[0]", _ls_qr)),
               "rational",
               "x̂ of `the least-squares normal equations` for a one-column A (33.9)",
               ("the least-squares normal equations",),
               _ls_parity, _ls_reference)


# ---------------------------------------------------------------- 33.10: the quadratic form

def _qf(A, x) -> tuple:
    _, asrc = _square2(A)
    v, xsrc = _vector(x)
    if len(v) != 2:
        raise NotApplicable("x is not a vector of R²")
    return asrc, xsrc, _name(x, "x")


def _qf_product(A, x) -> Prog:
    a, v, n = _qf(A, x)
    return Prog((f"{n} = sympy.Matrix({v})",), f"({n}.T * sympy.Matrix({a}) * {n})[0]")


def _qf_dot(A, x) -> Prog:
    a, v, n = _qf(A, x)
    return Prog((f"{n} = sympy.Matrix({v})",), f"{n}.dot(sympy.Matrix({a}) * {n})")


def _qf_reference(A, x) -> str:
    m, _ = _square2(A)
    v = _vector(x)[0]
    return _q(sum(m[i][j] * v[i] * v[j] for i in range(2) for j in range(2)))


def _qf_parity(rng: random.Random) -> Case:
    """`_b_quadratic_form`: a symmetric A with entries in [-5, 5], x in [-4, 4]²."""
    a00, off, a11 = (rng.randint(-5, 5) for _ in range(3))
    x = [rng.randint(-4, 4), rng.randint(-4, 4)]
    q = _spin(rng, "Compute the quadratic form xᵀAx.", "Quadratic Forms", f"A={_qmat([[a00, off], [off, a11]])}, "
              f"x={_qvec(x)}", edge=rng.random() < 0.2)
    return Case(q, "quadratic_form_value(d1, d2)")


@register
def quadratic_form_value() -> Op:
    return _op("quadratic_form_value", (("A", STRUCTURE), ("x", STRUCTURE)), T("Rational"),
               (Emitter("(x.T * A * x)[0]", _qf_product),
                Emitter("x.dot(A * x)", _qf_dot)),
               "int",
               "`the quadratic form xᵀAx` of a 2x2 matrix at x (33.10)",
               ("the quadratic form xᵀAx",),
               _qf_parity, _qf_reference)
