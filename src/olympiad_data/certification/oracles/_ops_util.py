"""Shared exact-arithmetic helpers for the breadth-band verified_goal ops.

Everything here sits on the certification path: all arithmetic is ``int`` /
``fractions.Fraction`` (plus ``decimal.Decimal`` for the rounding op family,
which is likewise exact). No float ever enters a comparison. Malformed input
raises :class:`ValueError`, which the verified_goal oracle converts into a
REFUTED check — fail closed, never fail open.

Conventions (PLAN §3, .agents/notes/archived/ai-notes/07-10-2026/Stage-71-84-Breadth-Plan):

- Rationals travel as ``[num, den]`` int pairs with ``den > 0`` unless an op's
  worked example in the PLAN fixes flat ``<name>_num`` / ``<name>_den`` fields,
  in which case that op reads the flat form.
- Polynomials are coefficient lists in ascending degree order; entries may be
  ints or ``[num, den]`` pairs.
- Gaussian rationals are ``[re_num, re_den, im_num, im_den]`` 4-lists.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Any, Callable

OpFn = Callable[[dict[str, Any]], None]


def require(condition: bool, message: str) -> None:
    """Raise ``ValueError`` (→ refuted check) unless ``condition`` holds."""

    if not condition:
        raise ValueError(message)


def as_int(value: Any, label: str = "value") -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{label} must be an int, got {value!r}")
    return value


def as_bool(value: Any, label: str = "value") -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{label} must be a bool, got {value!r}")
    return value


def as_str(value: Any, label: str = "value") -> str:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a string, got {value!r}")
    return value


def rat(value: Any, label: str = "value") -> Fraction:
    """Parse a ``[num, den]`` pair (den > 0) into an exact Fraction."""

    if (
        not isinstance(value, list)
        or len(value) != 2
        or not all(isinstance(part, int) and not isinstance(part, bool) for part in value)
    ):
        raise ValueError(f"{label} must be a [num, den] int pair, got {value!r}")
    if value[1] <= 0:
        raise ValueError(f"{label} denominator must be positive, got {value!r}")
    return Fraction(value[0], value[1])


def rat_or_int(value: Any, label: str = "value") -> Fraction:
    """Parse either a bare int or a ``[num, den]`` pair."""

    if isinstance(value, int) and not isinstance(value, bool):
        return Fraction(value)
    return rat(value, label)


def flat_rat(check: dict[str, Any], name: str) -> Fraction:
    """Parse flat ``<name>_num`` / ``<name>_den`` fields (PLAN example style)."""

    num = as_int(check.get(f"{name}_num"), f"{name}_num")
    den = as_int(check.get(f"{name}_den"), f"{name}_den")
    if den <= 0:
        raise ValueError(f"{name}_den must be positive, got {den}")
    return Fraction(num, den)


def rat_list(value: Any, label: str = "values") -> list[Fraction]:
    if not isinstance(value, list):
        raise ValueError(f"{label} must be a list, got {value!r}")
    return [rat(item, f"{label}[{index}]") for index, item in enumerate(value)]


def poly(value: Any, label: str = "poly") -> list[Fraction]:
    """Parse ascending coefficients (int or [num, den] entries)."""

    if not isinstance(value, list) or not value:
        raise ValueError(f"{label} must be a nonempty coefficient list, got {value!r}")
    return [rat_or_int(item, f"{label}[{index}]") for index, item in enumerate(value)]


def poly_eval(coeffs: list[Fraction], x: Fraction) -> Fraction:
    total = Fraction(0)
    for coefficient in reversed(coeffs):
        total = total * x + coefficient
    return total


def poly_derivative(coeffs: list[Fraction]) -> list[Fraction]:
    if len(coeffs) <= 1:
        return [Fraction(0)]
    return [coefficient * power for power, coefficient in enumerate(coeffs)][1:]


def poly_antiderivative(coeffs: list[Fraction]) -> list[Fraction]:
    return [Fraction(0)] + [
        coefficient / (power + 1) for power, coefficient in enumerate(coeffs)
    ]


def poly_integrate(coeffs: list[Fraction], lo: Fraction, hi: Fraction) -> Fraction:
    anti = poly_antiderivative(coeffs)
    return poly_eval(anti, hi) - poly_eval(anti, lo)


def poly_degree(coeffs: list[Fraction]) -> int:
    degree = 0
    for power, coefficient in enumerate(coeffs):
        if coefficient != 0:
            degree = power
    return degree


def int_list(value: Any, label: str = "values") -> list[int]:
    if not isinstance(value, list) or not all(
        isinstance(item, int) and not isinstance(item, bool) for item in value
    ):
        raise ValueError(f"{label} must be an int list, got {value!r}")
    return list(value)


def gaussian(value: Any, label: str = "z") -> tuple[Fraction, Fraction]:
    """Parse a Gaussian rational ``[re_num, re_den, im_num, im_den]``."""

    if (
        not isinstance(value, list)
        or len(value) != 4
        or not all(isinstance(part, int) and not isinstance(part, bool) for part in value)
    ):
        raise ValueError(f"{label} must be a [re_n, re_d, im_n, im_d] 4-list, got {value!r}")
    if value[1] <= 0 or value[3] <= 0:
        raise ValueError(f"{label} denominators must be positive, got {value!r}")
    return Fraction(value[0], value[1]), Fraction(value[2], value[3])


def g_add(a: tuple[Fraction, Fraction], b: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
    return (a[0] + b[0], a[1] + b[1])


def g_sub(a: tuple[Fraction, Fraction], b: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
    return (a[0] - b[0], a[1] - b[1])


def g_mul(a: tuple[Fraction, Fraction], b: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def g_conj(a: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
    return (a[0], -a[1])


def g_mod2(a: tuple[Fraction, Fraction]) -> Fraction:
    return a[0] * a[0] + a[1] * a[1]


def g_div(a: tuple[Fraction, Fraction], b: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
    mod2 = g_mod2(b)
    if mod2 == 0:
        raise ZeroDivisionError("gaussian division by zero")
    numerator = g_mul(a, g_conj(b))
    return (numerator[0] / mod2, numerator[1] / mod2)


def merge_ops(*tables: dict[str, OpFn]) -> dict[str, OpFn]:
    """Merge op tables, refusing silent shadowing between families."""

    merged: dict[str, OpFn] = {}
    for table in tables:
        for name, fn in table.items():
            if name in merged:
                raise ValueError(f"duplicate verified_goal op registration: {name}")
            merged[name] = fn
    return merged
