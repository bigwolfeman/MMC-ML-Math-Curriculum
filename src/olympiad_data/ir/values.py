"""Canonical numeric values for the typed semantic IR.

All IR arithmetic is exact: every value is a ``fractions.Fraction``. The
canonical text form is deterministic so render -> parse -> render is stable:

- integral values render as plain integers (``72``, ``−5``);
- negative signs render as proper minus ``−`` (U+2212), matching the trace
  DSL; ASCII ``-`` is accepted on input;
- fractions with a terminating decimal expansion (denominator ``2^a * 5^b``)
  render as exact decimals (``2.5``, ``0.125``);
- everything else renders as a reduced fraction (``2/3``, ``-7/12``).

No digit grouping (``1,234``) is emitted; the parser tolerates it on input
because question spans and legacy traces contain grouped digits.
"""

from __future__ import annotations

import re
from fractions import Fraction

__all__ = [
    "IRValueError",
    "format_number",
    "parse_number",
    "has_terminating_decimal",
    "NUMBER_TOKEN_RE",
]


class IRValueError(ValueError):
    """Raised when a numeric literal cannot be parsed or rendered."""


# Matches any number token inside free text (used for grounding checks):
# optional sign, grouped or plain digits, optional decimal part, optional
# /denominator fraction part.
NUMBER_TOKEN_RE = re.compile(
    r"[-−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:/\d+)?"
)

_MAX_POW2_5 = 64  # sanity bound when factoring denominators


def parse_number(text: str) -> Fraction:
    """Parse a canonical (or digit-grouped / unicode-minus) numeric literal."""

    cleaned = text.strip().replace("−", "-").replace(",", "")
    if not cleaned:
        raise IRValueError("empty numeric literal")
    try:
        return Fraction(cleaned)
    except (ValueError, ZeroDivisionError) as exc:
        raise IRValueError(f"unparseable numeric literal {text!r}") from exc


def _pow2_5_exponents(denominator: int) -> tuple[int, int] | None:
    """Return (a, b) with denominator == 2^a * 5^b, or None."""

    twos = 0
    fives = 0
    value = denominator
    while value % 2 == 0 and twos < _MAX_POW2_5:
        value //= 2
        twos += 1
    while value % 5 == 0 and fives < _MAX_POW2_5:
        value //= 5
        fives += 1
    return (twos, fives) if value == 1 else None


def has_terminating_decimal(value: Fraction) -> bool:
    """Whether the value renders as an integer or exact decimal (not p/q)."""

    return (
        value.denominator == 1
        or _pow2_5_exponents(value.denominator) is not None
    )


def format_number(value: Fraction) -> str:
    """Render a Fraction in the canonical deterministic text form."""

    if not isinstance(value, Fraction):
        raise IRValueError(f"expected Fraction, got {type(value).__name__}")
    sign = "−" if value < 0 else ""
    magnitude = -value if value < 0 else value
    if magnitude.denominator == 1:
        return f"{sign}{magnitude.numerator}"
    exponents = _pow2_5_exponents(magnitude.denominator)
    if exponents is not None:
        places = max(exponents)
        digits = int(magnitude * Fraction(10**places))
        text = str(digits).rjust(places + 1, "0")
        return f"{sign}{text[:-places]}.{text[-places:]}"
    return f"{sign}{magnitude.numerator}/{magnitude.denominator}"
