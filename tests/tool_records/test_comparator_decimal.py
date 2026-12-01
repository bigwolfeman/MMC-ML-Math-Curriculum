"""The `decimal` comparator type (maintainer ruling R-9, S3-DEC; DESIGN-GUIDE N-61).

A decimal question's response is the decimal numeral the DSL answers, so the
type compares the numeral: its value AND its scale. Each positive reading has
near misses beside it that must be refused: the value as a fraction (the
defect of N-61: 10,305 admitted rows printed `847/125` for `6.776`), the value
at another scale (`7.00` for `7`, `9700.2` for `9,700.20`), a float print, an
exponent print, and another value.
"""
from __future__ import annotations

from decimal import Decimal

import pytest

from olympiad_data.tool_records import comparator as C


def _judged(guess: str, printed: str) -> tuple:
    g, p = C.read_guess(guess, "decimal", None), C.read_stdout(printed, "decimal")
    return C.same(g, p, "decimal"), C.same_form(g, p, "decimal")


@pytest.mark.parametrize("guess, printed", [
    ("6.776", "6.776"), ("3,581.445", "3581.445"), ("1,100.47", "1100.47"), ("−101.8", "-101.8"),
    ("-101.8", "-101.8"), ("13", "13"), ("0.98", "0.98"), ("9,700.20", "9700.20"), ("1,000.00", "1000.00"),
    ("−6,720.75", "-6720.75"), ("133,631.3064", "133631.3064"), ("0", "0"), ("1006.0", "1006.0"),
])
def test_decimal_equal_numerals(guess, printed):
    assert _judged(guess, printed) == (True, True)


@pytest.mark.parametrize("guess, printed", [
    ("13", "13.0"),            # the value at another scale: 7.8 + 5.2 printed without .normalize()
    ("7", "7.00"),             # a product's summed scale (2.8 × 2.5)
    ("3,581.445", "3581.4450"),
    ("9,700.20", "9700.2"),    # the DSL fixes cents (6.21.1)
    ("1,000.00", "1000"),
    ("1006.0", "1006"),        # 6.12.2 keeps one place
    ("6.776", "6.777"),        # another value
    ("6.776", "-6.776"),       # another sign
    ("6.776", "6.776000000000001"),  # a float print
    ("0", "-0"),
])
def test_decimal_refuses_another_value_or_scale(guess, printed):
    assert _judged(guess, printed) == (False, False)


@pytest.mark.parametrize("printed", ["847/125", "-509/5", "3/4", "1E+1", "9.4E+2", "1.054E+4", "1e-7", "Infinity",
                                     "NaN", "1,100.47", "Decimal('6.776')", ".5", "5.", "+5", "06.7", "", "6.7.7"])
def test_decimal_output_must_be_a_decimal_print(printed):
    """A fraction (N-61), an exponent print (`Decimal('50.5') / Decimal('5.05')` prints `1E+1`), a comma, a
    repr, a bare point: none is the decimal numeral `print(Decimal)` writes for the answer."""
    with pytest.raises(C.ValueError_):
        C.read_stdout(printed, "decimal")


def test_decimal_fraction_print_names_n61():
    with pytest.raises(C.ValueError_, match="N-61"):
        C.read_stdout("847/125", "decimal")


@pytest.mark.parametrize("guess", ["847/125", "\\frac{3}{4}", "1,00.5", "12,3456.1", ".5", "5.", "+3", "3/4",
                                   "6.776 or 6.777", "x = 6.7", "0.1̄4̄2̄8̄5̄7̄", "1E+1", "007.5"])
def test_decimal_guess_must_be_a_decimal_numeral(guess):
    """The DSL answer of a decimal lane is a numeral; a fraction, a repeating decimal or a misgrouped comma is not."""
    with pytest.raises(C.ValueError_):
        C.read_guess(guess, "decimal", None)


def test_decimal_takes_no_read_line():
    with pytest.raises(C.ValueError_, match="no `read:` line"):
        C.read_guess("6.776", "decimal", "x = $0 => $0")


def test_decimal_reads_keep_the_scale():
    assert C.read_guess("9,700.20", "decimal", None).as_tuple() == Decimal("9700.20").as_tuple()
    assert C.read_stdout("13.0", "decimal").as_tuple().exponent == -1
    assert C.read_guess("−0.5", "decimal", None) == Decimal("-0.5")


def test_other_types_still_refuse_a_decimal_print():
    """Only `decimal` reads a point in the output; `rational` and `expr` still treat it as a float that reached
    the answer."""
    for typ in ("rational", "expr", "int"):
        with pytest.raises(C.ValueError_, match="decimal point"):
            C.read_stdout("6.776", typ)


def test_rational_still_admits_the_fraction_print_it_always_did():
    """The defect N-61 is in the lane typing, not in `rational`: a lane typed `rational` reads `847/125` as
    6.776 by value. A decimal lane is typed `decimal`."""
    g, p = C.read_guess("6.776", "rational", None), C.read_stdout("847/125", "rational")
    assert C.same(g, p, "rational") and C.same_form(g, p, "rational")
