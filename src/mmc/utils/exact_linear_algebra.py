"""Exact rational linear-algebra primitives."""

from __future__ import annotations

from fractions import Fraction
from typing import Iterable, Sequence

Vector = tuple[Fraction, ...]
Matrix = tuple[Vector, ...]
Rational = Fraction | int | str


def frac(value: Rational) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(value)


def fmt_fraction(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def vector(values: Iterable[Rational]) -> Vector:
    return tuple(frac(value) for value in values)


def matrix(rows: Iterable[Iterable[Rational]]) -> Matrix:
    result = tuple(vector(row) for row in rows)
    if not result:
        raise ValueError("matrix must have at least one row")
    width = len(result[0])
    if width == 0:
        raise ValueError("matrix must have at least one column")
    if any(len(row) != width for row in result):
        raise ValueError("matrix rows must have equal width")
    return result


def rows_count(a: Matrix) -> int:
    return len(a)


def cols_count(a: Matrix) -> int:
    return len(a[0])


def serialize_vector(values: Sequence[Fraction]) -> tuple[str, ...]:
    return tuple(fmt_fraction(value) for value in values)


def serialize_matrix(rows: Sequence[Sequence[Fraction]]) -> tuple[tuple[str, ...], ...]:
    return tuple(serialize_vector(row) for row in rows)


def fmt_vector(values: Vector) -> str:
    return "[" + ",".join(fmt_fraction(value) for value in values) + "]"


def fmt_matrix(rows: Matrix) -> str:
    return "[" + ";".join(fmt_vector(row) for row in rows) + "]"


def vector_add(left: Vector, right: Vector) -> Vector:
    _same_len(left, right)
    return tuple(a + b for a, b in zip(left, right, strict=True))


def scalar_vector(scalar: Rational, values: Vector) -> Vector:
    c = frac(scalar)
    return tuple(c * value for value in values)


def dot(left: Vector, right: Vector) -> Fraction:
    _same_len(left, right)
    return sum((a * b for a, b in zip(left, right, strict=True)), Fraction(0))


def norm_squared(values: Vector) -> Fraction:
    return dot(values, values)


def matrix_add(left: Matrix, right: Matrix) -> Matrix:
    _same_shape(left, right)
    return tuple(vector_add(a, b) for a, b in zip(left, right, strict=True))


def scalar_matrix(scalar: Rational, values: Matrix) -> Matrix:
    return tuple(scalar_vector(scalar, row) for row in values)


def transpose(values: Matrix) -> Matrix:
    return tuple(tuple(row[col] for row in values) for col in range(cols_count(values)))


def matmul(left: Matrix, right: Matrix) -> Matrix:
    if cols_count(left) != rows_count(right):
        raise ValueError("incompatible matrix dimensions")
    right_t = transpose(right)
    return tuple(tuple(dot(row, col) for col in right_t) for row in left)


def matvec(left: Matrix, right: Vector) -> Vector:
    if cols_count(left) != len(right):
        raise ValueError("incompatible matrix-vector dimensions")
    return tuple(dot(row, right) for row in left)


def identity(n: int) -> Matrix:
    if n <= 0:
        raise ValueError("identity size must be positive")
    return tuple(tuple(Fraction(1 if row == col else 0) for col in range(n)) for row in range(n))


def diagonal(values: Sequence[Fraction]) -> Matrix:
    return tuple(
        tuple(value if row == col else Fraction(0) for col, value in enumerate(values))
        for row, _ in enumerate(values)
    )


def rref(values: Matrix) -> tuple[Matrix, tuple[int, ...]]:
    rows = [list(row) for row in values]
    pivot_cols: list[int] = []
    lead_row = 0
    width = cols_count(values)
    for col in range(width):
        pivot = next((row for row in range(lead_row, len(rows)) if rows[row][col] != 0), None)
        if pivot is None:
            continue
        rows[lead_row], rows[pivot] = rows[pivot], rows[lead_row]
        scale = rows[lead_row][col]
        rows[lead_row] = [value / scale for value in rows[lead_row]]
        for row in range(len(rows)):
            if row == lead_row or rows[row][col] == 0:
                continue
            factor = rows[row][col]
            rows[row] = [value - factor * pivot_value for value, pivot_value in zip(rows[row], rows[lead_row], strict=True)]
        pivot_cols.append(col)
        lead_row += 1
        if lead_row == len(rows):
            break
    return tuple(tuple(row) for row in rows), tuple(pivot_cols)


def rank(values: Matrix) -> int:
    _, pivots = rref(values)
    return len(pivots)


def nullity(values: Matrix) -> int:
    return cols_count(values) - rank(values)


def determinant(values: Matrix) -> Fraction:
    if rows_count(values) != cols_count(values):
        raise ValueError("determinant requires a square matrix")
    rows = [list(row) for row in values]
    det = Fraction(1)
    n = len(rows)
    for col in range(n):
        pivot = next((row for row in range(col, n) if rows[row][col] != 0), None)
        if pivot is None:
            return Fraction(0)
        if pivot != col:
            rows[col], rows[pivot] = rows[pivot], rows[col]
            det *= -1
        pivot_value = rows[col][col]
        det *= pivot_value
        for row in range(col + 1, n):
            factor = rows[row][col] / pivot_value
            rows[row] = [value - factor * base for value, base in zip(rows[row], rows[col], strict=True)]
    return det


def det(values: Matrix) -> Fraction:
    return determinant(values)


def inverse(values: Matrix) -> Matrix:
    if rows_count(values) != cols_count(values):
        raise ValueError("inverse requires a square matrix")
    n = rows_count(values)
    augmented = tuple(row + identity_row for row, identity_row in zip(values, identity(n), strict=True))
    reduced, pivots = rref(augmented)
    if tuple(range(n)) != pivots[:n]:
        raise ValueError("matrix is singular")
    return tuple(row[n:] for row in reduced)


def inverse2(values: Matrix) -> Matrix:
    if rows_count(values) != 2 or cols_count(values) != 2:
        raise ValueError("inverse2 requires a 2x2 matrix")
    return inverse(values)


def solve_unique(a: Matrix, b: Vector) -> Vector:
    if rows_count(a) != len(b):
        raise ValueError("linear system dimensions do not match")
    augmented = tuple(row + (rhs,) for row, rhs in zip(a, b, strict=True))
    reduced, pivots = rref(augmented)
    width = cols_count(a)
    if any(all(value == 0 for value in row[:width]) and row[-1] != 0 for row in reduced):
        raise ValueError("linear system is inconsistent")
    if len([pivot for pivot in pivots if pivot < width]) != width:
        raise ValueError("linear system does not have a unique solution")
    solution = [Fraction(0)] * width
    for row, pivot in enumerate(pivots):
        if pivot < width:
            solution[pivot] = reduced[row][-1]
    return tuple(solution)


def projection(v: Vector, onto: Vector) -> Vector:
    denom = dot(onto, onto)
    if denom == 0:
        raise ValueError("projection onto zero vector")
    return scalar_vector(dot(v, onto) / denom, onto)


def quadratic_form(a: Matrix, x: Vector) -> Fraction:
    return dot(x, matvec(a, x))


def is_positive_definite_2x2(a: Matrix) -> bool:
    if rows_count(a) != 2 or cols_count(a) != 2:
        raise ValueError("positive definite check expects a 2x2 matrix")
    return a[0][0] > 0 and determinant(a) > 0


def is_zero_vector(v: Vector) -> bool:
    return all(value == 0 for value in v)


def flatten(values: Iterable[Iterable[Fraction]]) -> tuple[Fraction, ...]:
    return tuple(value for row in values for value in row)


def _same_len(left: Vector, right: Vector) -> None:
    if len(left) != len(right):
        raise ValueError("vector dimensions do not match")


def _same_shape(left: Matrix, right: Matrix) -> None:
    if rows_count(left) != rows_count(right) or cols_count(left) != cols_count(right):
        raise ValueError("matrix dimensions do not match")


__all__ = (
    "Matrix",
    "Rational",
    "Vector",
    "cols_count",
    "det",
    "determinant",
    "diagonal",
    "dot",
    "flatten",
    "fmt_fraction",
    "fmt_matrix",
    "fmt_vector",
    "frac",
    "identity",
    "inverse",
    "inverse2",
    "is_positive_definite_2x2",
    "is_zero_vector",
    "matmul",
    "matrix",
    "matrix_add",
    "matvec",
    "norm_squared",
    "nullity",
    "projection",
    "quadratic_form",
    "rank",
    "rref",
    "scalar_matrix",
    "scalar_vector",
    "serialize_matrix",
    "serialize_vector",
    "solve_unique",
    "transpose",
    "vector",
    "vector_add",
)
