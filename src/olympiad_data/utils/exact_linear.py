"""Exact rational vector and matrix operations."""

from __future__ import annotations

from fractions import Fraction
from math import gcd, isqrt, lcm
from typing import Iterable, Sequence

Rational = Fraction | int | str
Vector = tuple[Fraction, ...]
Matrix = tuple[Vector, ...]


def q(value: Rational) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value, 1)
    text = value.strip().replace(",", "")
    if "/" in text:
        numerator, denominator = text.split("/", 1)
        denominator_int = int(denominator)
        if denominator_int == 0:
            raise ValueError("denominator zero")
        return Fraction(int(numerator), denominator_int)
    return Fraction(int(text), 1)


def fmt(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def vector(values: Sequence[Rational]) -> Vector:
    return tuple(q(value) for value in values)


def matrix(rows: Sequence[Sequence[Rational]]) -> Matrix:
    converted = tuple(vector(row) for row in rows)
    if not converted:
        raise ValueError("matrix has no rows")
    width = len(converted[0])
    if width == 0:
        raise ValueError("matrix has no columns")
    if any(len(row) != width for row in converted):
        raise ValueError("ragged matrix")
    return converted


def serialize_vector(values: Sequence[Fraction]) -> tuple[str, ...]:
    return tuple(fmt(value) for value in values)


def serialize_matrix(rows: Sequence[Sequence[Fraction]]) -> tuple[tuple[str, ...], ...]:
    return tuple(serialize_vector(row) for row in rows)


# --- canonical display/answer literals (unicode minus, bracket notation) -----
# Shared by the stage-32/33 generator AND the linear-algebra oracle so their
# answer strings are byte-identical by construction (no gen/oracle drift).

def lit_scalar(value: Fraction | int | str) -> str:
    return fmt(q(value)).replace("-", "−")


def lit_vector(values: Sequence[Fraction | int | str]) -> str:
    return "[" + ",".join(lit_scalar(v) for v in values) + "]"


def lit_point(values: Sequence[Fraction | int | str]) -> str:
    return "(" + ",".join(lit_scalar(v) for v in values) + ")"


def lit_matrix(rows: Sequence[Sequence[Fraction | int | str]]) -> str:
    return "[" + ",".join(lit_vector(row) for row in rows) + "]"


# --- eigen helpers (shared by the stage-33 eigen generators AND the oracle) ---
# Rational eigenvalues (correlation / [0,1] lanes) and canonical unit eigenvectors,
# defined once so the generator's answer and the oracle's recompute are identical.

def rational_sqrt(value: Fraction) -> Fraction | None:
    """Exact sqrt of a nonnegative rational, or None when it is irrational."""
    if value < 0:
        return None
    num_root = isqrt(value.numerator)
    den_root = isqrt(value.denominator)
    if num_root * num_root == value.numerator and den_root * den_root == value.denominator:
        return Fraction(num_root, den_root)
    return None


def eig_2x2_rational(a: Matrix) -> tuple[Fraction, Fraction]:
    """Eigenvalues of a 2x2 with RATIONAL eigenvalues, ascending. Raises when the
    discriminant is not a perfect rational square (irrational/complex spectrum)."""
    if rows_count(a) != 2 or cols_count(a) != 2:
        raise ValueError("eig_2x2_rational requires a 2x2 matrix")
    trace = a[0][0] + a[1][1]
    determinant = a[0][0] * a[1][1] - a[0][1] * a[1][0]
    root = rational_sqrt(trace * trace - 4 * determinant)
    if root is None:
        raise ValueError("eigenvalues are not rational")
    return (trace - root) / 2, (trace + root) / 2


def eigenvector_2x2(a: Matrix, lam: Fraction) -> Vector:
    """A nonzero solution v of (A - lam I) v = 0 for a genuine eigenvalue lam."""
    a00, a01 = a[0][0], a[0][1]
    a10, a11 = a[1][0], a[1][1]
    if a01 != 0:
        return (a01, lam - a00)
    if a10 != 0:
        return (lam - a11, a10)
    return (Fraction(1), Fraction(0)) if a00 == lam else (Fraction(0), Fraction(1))


def primitive_int_vector(v: Vector) -> tuple[int, int]:
    """Canonical ray representative of a rational 2-vector: primitive integer
    (gcd 1) with the first nonzero component positive."""
    if len(v) != 2:
        raise ValueError("primitive_int_vector requires a 2-vector")
    scale = lcm(v[0].denominator, v[1].denominator)
    a, b = int(v[0] * scale), int(v[1] * scale)
    g = gcd(a, b)
    if g == 0:
        raise ValueError("zero vector has no primitive form")
    a, b = a // g, b // g
    if a < 0 or (a == 0 and b < 0):
        a, b = -a, -b
    return a, b


def lit_unit_eigenvector(a: int, b: int) -> str:
    """Canonical exact unit-eigenvector literal from a primitive integer vector:
    the rational unit vector [a/m, b/m] when a^2+b^2 is a perfect square, else the
    exact symbolic form [a,b]/√n."""
    n = a * a + b * b
    m = isqrt(n)
    if m * m == n:
        return lit_vector([Fraction(a, m), Fraction(b, m)])
    return f"[{lit_scalar(a)},{lit_scalar(b)}]/√{n}"


def rows_count(a: Matrix) -> int:
    return len(a)


def cols_count(a: Matrix) -> int:
    return len(a[0])


def vector_add(a: Vector, b: Vector) -> Vector:
    if len(a) != len(b):
        raise ValueError("incompatible vector dimensions")
    return tuple(x + y for x, y in zip(a, b, strict=True))


def scalar_vector(c: Fraction, a: Vector) -> Vector:
    return tuple(c * x for x in a)


def dot(a: Vector, b: Vector) -> Fraction:
    if len(a) != len(b):
        raise ValueError("incompatible vector dimensions")
    return sum((x * y for x, y in zip(a, b, strict=True)), Fraction(0))


def norm_squared(a: Vector) -> Fraction:
    return dot(a, a)


def matrix_add(a: Matrix, b: Matrix) -> Matrix:
    _same_shape(a, b)
    return tuple(tuple(x + y for x, y in zip(row_a, row_b, strict=True)) for row_a, row_b in zip(a, b, strict=True))


def scalar_matrix(c: Fraction, a: Matrix) -> Matrix:
    return tuple(tuple(c * x for x in row) for row in a)


def matmul(a: Matrix, b: Matrix) -> Matrix:
    if cols_count(a) != rows_count(b):
        raise ValueError("incompatible matrix dimensions")
    b_t = transpose(b)
    return tuple(tuple(dot(row, col) for col in b_t) for row in a)


def matvec(a: Matrix, x: Vector) -> Vector:
    if cols_count(a) != len(x):
        raise ValueError("incompatible matrix-vector dimensions")
    return tuple(dot(row, x) for row in a)


def transpose(a: Matrix) -> Matrix:
    return tuple(tuple(row[col] for row in a) for col in range(cols_count(a)))


def identity(n: int) -> Matrix:
    if n <= 0:
        raise ValueError("identity size must be positive")
    return tuple(tuple(Fraction(1 if i == j else 0) for j in range(n)) for i in range(n))


def diagonal(values: Sequence[Fraction]) -> Matrix:
    return tuple(
        tuple(value if i == j else Fraction(0) for j, value in enumerate(values))
        for i, _ in enumerate(values)
    )


def det(a: Matrix) -> Fraction:
    if rows_count(a) != cols_count(a):
        raise ValueError("determinant requires square matrix")
    n = rows_count(a)
    if n == 1:
        return a[0][0]
    if n == 2:
        return a[0][0] * a[1][1] - a[0][1] * a[1][0]
    total = Fraction(0)
    for col, value in enumerate(a[0]):
        minor = tuple(tuple(row[j] for j in range(n) if j != col) for row in a[1:])
        total += ((-1) ** col) * value * det(minor)
    return total


def inverse2(a: Matrix) -> Matrix:
    if rows_count(a) != 2 or cols_count(a) != 2:
        raise ValueError("inverse2 requires a 2x2 matrix")
    determinant = det(a)
    if determinant == 0:
        raise ValueError("singular matrix")
    return (
        (a[1][1] / determinant, -a[0][1] / determinant),
        (-a[1][0] / determinant, a[0][0] / determinant),
    )


def rref(a: Matrix) -> tuple[Matrix, tuple[int, ...]]:
    rows = [list(row) for row in a]
    pivot_cols: list[int] = []
    lead = 0
    for r in range(len(rows)):
        if lead >= len(rows[0]):
            break
        pivot = r
        while rows[pivot][lead] == 0:
            pivot += 1
            if pivot == len(rows):
                pivot = r
                lead += 1
                if lead == len(rows[0]):
                    return tuple(tuple(row) for row in rows), tuple(pivot_cols)
        rows[r], rows[pivot] = rows[pivot], rows[r]
        divisor = rows[r][lead]
        rows[r] = [value / divisor for value in rows[r]]
        for other in range(len(rows)):
            if other == r:
                continue
            factor = rows[other][lead]
            if factor == 0:
                continue
            rows[other] = [x - factor * y for x, y in zip(rows[other], rows[r], strict=True)]
        pivot_cols.append(lead)
        lead += 1
    return tuple(tuple(row) for row in rows), tuple(pivot_cols)


def rank(a: Matrix) -> int:
    return len(rref(a)[1])


def solve_unique(a: Matrix, b: Vector) -> Vector:
    if rows_count(a) != len(b):
        raise ValueError("incompatible linear system dimensions")
    augmented = tuple(row + (rhs,) for row, rhs in zip(a, b, strict=True))
    reduced, pivots = rref(augmented)
    n_vars = cols_count(a)
    for row in reduced:
        if all(value == 0 for value in row[:n_vars]) and row[-1] != 0:
            raise ValueError("inconsistent linear system")
    if len([pivot for pivot in pivots if pivot < n_vars]) != n_vars:
        raise ValueError("linear system does not have a unique solution")
    result = [Fraction(0) for _ in range(n_vars)]
    for row in reduced:
        pivot = next((idx for idx, value in enumerate(row[:n_vars]) if value == 1), None)
        if pivot is not None:
            result[pivot] = row[-1]
    return tuple(result)


def span_membership(columns: Sequence[Vector], target: Vector) -> bool:
    if not columns:
        return all(value == 0 for value in target)
    if any(len(col) != len(target) for col in columns):
        raise ValueError("incompatible span dimensions")
    a = transpose(tuple(columns))
    try:
        solve_unique(a, target)
        return True
    except ValueError as exc:
        if str(exc) == "inconsistent linear system":
            return False
        augmented = tuple(row + (rhs,) for row, rhs in zip(a, target, strict=True))
        reduced, _ = rref(augmented)
        width = cols_count(a)
        return not any(all(value == 0 for value in row[:width]) and row[-1] != 0 for row in reduced)


def projection(u: Vector, v: Vector) -> Vector:
    denom = dot(u, u)
    if denom == 0:
        raise ValueError("cannot project onto zero vector")
    return scalar_vector(dot(v, u) / denom, u)


def is_zero_vector(v: Vector) -> bool:
    return all(value == 0 for value in v)


def _same_shape(a: Matrix, b: Matrix) -> None:
    if rows_count(a) != rows_count(b) or cols_count(a) != cols_count(b):
        raise ValueError("incompatible matrix dimensions")


def flatten(values: Iterable[Iterable[Fraction]]) -> tuple[Fraction, ...]:
    return tuple(value for row in values for value in row)
