"""Exact univariate polynomial helpers for small calculus traces."""

from __future__ import annotations

from fractions import Fraction
from typing import Iterable

from olympiad_data.utils.exact_linear import fmt as fmt_fraction
from olympiad_data.utils.exact_linear import q as frac

Polynomial = tuple[Fraction, ...]  # low-to-high coefficients


def polynomial(coefficients: Iterable[object]) -> Polynomial:
    values = tuple(frac(coefficient) for coefficient in coefficients)
    if not values:
        raise ValueError("polynomial needs at least one coefficient")
    return _trim(values)


def poly(coefficients: Iterable[object]) -> Polynomial:
    return polynomial(coefficients)


def degree(poly: Polynomial) -> int:
    return len(_trim(poly)) - 1


def evaluate(poly: Polynomial, x_value: Fraction) -> Fraction:
    total = Fraction(0)
    power = Fraction(1)
    for coefficient in poly:
        total += coefficient * power
        power *= x_value
    return total


def eval_poly(poly: Polynomial, x_value: Fraction) -> Fraction:
    return evaluate(poly, x_value)


def derivative(poly: Polynomial) -> Polynomial:
    if len(poly) == 1:
        return (Fraction(0),)
    return _trim(tuple(Fraction(index) * coeff for index, coeff in enumerate(poly[1:], start=1)))


def antiderivative(poly: Polynomial, constant: Fraction = Fraction(0)) -> Polynomial:
    return _trim((constant,) + tuple(coeff / Fraction(index) for index, coeff in enumerate(poly, start=1)))


def integral(poly: Polynomial, constant: Fraction = Fraction(0)) -> Polynomial:
    return antiderivative(poly, constant)


def add(left: Polynomial, right: Polynomial) -> Polynomial:
    width = max(len(left), len(right))
    padded_left = left + (Fraction(0),) * (width - len(left))
    padded_right = right + (Fraction(0),) * (width - len(right))
    return _trim(tuple(a + b for a, b in zip(padded_left, padded_right, strict=True)))


def multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    result = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i + j] += a * b
    return _trim(tuple(result))


def mul(left: Polynomial, right: Polynomial) -> Polynomial:
    return multiply(left, right)


def serialize(poly: Polynomial) -> tuple[str, ...]:
    return tuple(fmt_fraction(value) for value in _trim(poly))


def compose_linear(poly: Polynomial, scale: Fraction, shift: Fraction) -> Polynomial:
    result: Polynomial = (Fraction(0),)
    power: Polynomial = (Fraction(1),)
    linear = (shift, scale)
    for coeff in poly:
        result = add(result, tuple(coeff * value for value in power))
        power = multiply(power, linear)
    return _trim(result)


def definite_integral(poly: Polynomial, left: Fraction, right: Fraction) -> Fraction:
    anti = antiderivative(poly)
    return evaluate(anti, right) - evaluate(anti, left)


def fmt_polynomial(poly: Polynomial) -> str:
    poly = _trim(poly)
    if poly == (Fraction(0),):
        return "0"
    terms: list[str] = []
    for power, coefficient in reversed(tuple(enumerate(poly))):
        if coefficient == 0:
            continue
        sign = "-" if coefficient < 0 else "+"
        abs_coeff = abs(coefficient)
        if power == 0:
            body = fmt_fraction(abs_coeff)
        elif power == 1:
            body = "x" if abs_coeff == 1 else f"{fmt_fraction(abs_coeff)}x"
        else:
            body = f"x^{power}" if abs_coeff == 1 else f"{fmt_fraction(abs_coeff)}x^{power}"
        terms.append((sign, body))
    first_sign, first_body = terms[0]
    text = first_body if first_sign == "+" else f"-{first_body}"
    for sign, body in terms[1:]:
        text += f" {sign} {body}"
    return text


def fmt_polynomial_coeffs(poly: Polynomial) -> str:
    return "[" + ",".join(fmt_fraction(value) for value in _trim(poly)) + "]"


def _trim(poly: Polynomial) -> Polynomial:
    values = tuple(poly)
    while len(values) > 1 and values[-1] == 0:
        values = values[:-1]
    return values
