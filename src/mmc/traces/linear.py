"""Small stdlib linear-expression model for Stage 5 trace verification."""

from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction


_TERM_RE = re.compile(r"[+-][^+-]+")


def _clean_math(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith("$") and cleaned.endswith("$"):
        cleaned = cleaned[1:-1]
    return (
        cleaned.replace(",", "")
        .replace(" ", "")
        .replace("\\cdot", "*")
        .replace("−", "-")
    )


def _parse_number(text: str) -> Fraction:
    if not text:
        raise ValueError("empty number")
    return Fraction(text)


def _format_fraction(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


@dataclass(frozen=True, slots=True)
class LinearExpression:
    """A single-variable expression ``coefficient * variable + constant``."""

    coefficient: Fraction = Fraction(0)
    constant: Fraction = Fraction(0)
    variable: str = "x"

    @classmethod
    def parse(cls, text: str, *, variable: str = "x") -> LinearExpression:
        source = _clean_math(text)
        if not source:
            raise ValueError("cannot parse an empty linear expression")
        if source[0] not in "+-":
            source = "+" + source

        coefficient = Fraction(0)
        constant = Fraction(0)
        position = 0
        for match in _TERM_RE.finditer(source):
            if match.start() != position:
                raise ValueError(f"unsupported linear expression syntax: {text!r}")
            position = match.end()
            term = match.group()
            sign = -1 if term[0] == "-" else 1
            body = term[1:]
            if variable in body:
                if body.count(variable) != 1:
                    raise ValueError(f"nonlinear term is not supported: {term!r}")
                prefix, suffix = body.split(variable)
                if suffix:
                    raise ValueError(f"unsupported variable term: {term!r}")
                if prefix.endswith("*"):
                    prefix = prefix[:-1]
                term_coeff = Fraction(1) if prefix == "" else _parse_number(prefix)
                coefficient += sign * term_coeff
            else:
                constant += sign * _parse_number(body)

        if position != len(source):
            raise ValueError(f"unsupported linear expression syntax: {text!r}")

        return cls(coefficient=coefficient, constant=constant, variable=variable)

    def evaluate(self, value: Fraction | int | str) -> Fraction:
        x_value = Fraction(value)
        return self.coefficient * x_value + self.constant

    def __str__(self) -> str:
        parts: list[str] = []
        if self.coefficient:
            coeff = self.coefficient
            if coeff == 1:
                parts.append(self.variable)
            elif coeff == -1:
                parts.append(f"-{self.variable}")
            else:
                parts.append(f"{_format_fraction(coeff)}{self.variable}")
        if self.constant:
            const = _format_fraction(abs(self.constant))
            if not parts:
                parts.append(_format_fraction(self.constant))
            elif self.constant > 0:
                parts.append(f"+ {const}")
            else:
                parts.append(f"- {const}")
        if not parts:
            return "0"
        return " ".join(parts)


@dataclass(frozen=True, slots=True)
class LinearEquation:
    """A single-variable linear equation."""

    left: LinearExpression
    right: LinearExpression
    variable: str = "x"

    @classmethod
    def parse(cls, text: str, *, variable: str = "x") -> LinearEquation:
        source = _clean_math(text)
        if source.count("=") != 1:
            raise ValueError(f"linear equation must contain exactly one '=': {text!r}")
        left_text, right_text = source.split("=")
        return cls(
            left=LinearExpression.parse(left_text, variable=variable),
            right=LinearExpression.parse(right_text, variable=variable),
            variable=variable,
        )

    def solve(self) -> Fraction:
        coefficient = self.left.coefficient - self.right.coefficient
        constant = self.right.constant - self.left.constant
        if coefficient == 0:
            raise ValueError(f"equation does not have a unique linear solution: {self}")
        return constant / coefficient

    def is_satisfied_by(self, value: Fraction | int | str) -> bool:
        x_value = Fraction(value)
        return self.left.evaluate(x_value) == self.right.evaluate(x_value)

    def assignment_value(self) -> Fraction | None:
        """Return ``value`` when this equation is exactly ``x = value`` or reversed."""
        left_is_variable = self.left.coefficient == 1 and self.left.constant == 0
        right_is_constant = self.right.coefficient == 0
        if left_is_variable and right_is_constant:
            return self.right.constant

        right_is_variable = self.right.coefficient == 1 and self.right.constant == 0
        left_is_constant = self.left.coefficient == 0
        if right_is_variable and left_is_constant:
            return self.left.constant

        return None

    def equivalent_solution(self, other: LinearEquation) -> bool:
        return self.solve() == other.solve()

    def __str__(self) -> str:
        return f"{self.left} = {self.right}"


def format_fraction(value: Fraction | int | str) -> str:
    """Format verifier rationals compactly for trace content."""
    return _format_fraction(Fraction(value))
