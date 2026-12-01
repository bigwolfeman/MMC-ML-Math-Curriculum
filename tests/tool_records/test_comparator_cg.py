"""The S3-CG comparator readings (Spec 03 T-303, T-304): LaTeX answers, the
`power` type (DESIGN-GUIDE N-42) and the `family` type (8.6).

A more lenient reader must never admit a response that is a different object
from the answer. Each positive reading here has near misses beside it that the
comparator must refuse: another value, the value where the answer is a power,
one member where the answer is the family, a family with another direction.
"""
from __future__ import annotations

import pytest
import sympy

from olympiad_data.tool_records import comparator as C


def _judged(guess: str, printed: str, typ: str, read: str | None = None) -> tuple:
    g, p = C.read_guess(guess, typ, read), C.read_stdout(printed, typ)
    return C.same(g, p, typ), C.same_form(g, p, typ)


# ---------------------------------------------------------------- LaTeX answers


@pytest.mark.parametrize("guess, value", [("\\frac{4}{5}", sympy.Rational(4, 5)), ("−\\frac{4}{3}", sympy.Rational(-4, 3)),
                                          ("\\frac{13}{1,000}", sympy.Rational(13, 1000))])
def test_rational_reads_a_latex_fraction_as_its_numeral(guess, value):
    assert C.read_guess(guess, "rational", None) == value
    assert _judged(guess, str(value), "rational") == (True, True)


@pytest.mark.parametrize("guess", ["\\frac{4}{8}", "\\frac{4}{1}", "\\frac{2+2}{3}", "\\frac{4}{5} + 1", "\\frac{−4}{5}",
                                   "\\frac{4}{0}", "\\dfrac{4}{5}"])
def test_rational_refuses_a_latex_fraction_the_numeral_rules_refuse(guess):
    """Unreduced, denominator 1, an expression inside, a sum, a sign inside, zero, another command."""
    with pytest.raises(C.ValueError_):
        C.read_guess(guess, "rational", None)


def test_rational_latex_fraction_is_not_another_value():
    assert _judged("\\frac{4}{5}", "5/4", "rational") == (False, False)


@pytest.mark.parametrize("latex, dsl", [
    ("3\\sqrt{55}", "3√55"), ("−25\\sqrt{7}", "−25√7"), ("\\frac{x + 2}{x + 8}", "(x + 2)/(x + 8)"),
    ("\\frac{x − 2}{x + 8}", "(x − 2)/(x + 8)"), ("\\frac{12}{x^12}", "12/x^12"), ("11^{12} + 1", "11^12 + 1"),
    ("x^{−3}", "x^(−3)"), ("\\frac{\\sqrt{61}}{61}", "√61/61"), ("\\frac{70\\sqrt{71}}{71}", "70√71/71"),
    ("\\frac{13(11−\\sqrt{61})}{60}", "13(11 − √61)/60"), ("\\frac{64}{x^2 − 6x − 7}", "64/(x^2 − 6x − 7)"),
])
def test_expr_reads_latex_as_the_dsl_it_spells(latex, dsl):
    """A LaTeX answer is read exactly as the same answer in DSL notation: never more leniently."""
    assert C.read_guess(latex, "expr", None) == C.read_guess(dsl, "expr", None)


@pytest.mark.parametrize("guess, value", [("ln(79)/3", sympy.log(79) / 3), ("ln(35)/−2", -sympy.log(35) / 2),
                                          ("−ln(5)", -sympy.log(5)), ("\\ln(12)/13", sympy.log(12) / 13),
                                          ("96\\ln(369)", 96 * sympy.log(369))])
def test_expr_reads_the_natural_log(guess, value):
    assert C.read_guess(guess, "expr", None) == value


@pytest.mark.parametrize("guess, printed", [("\\frac{x + 2}{x + 8}", "(x + 3)/(x + 8)"), ("3\\sqrt{55}", "3*sqrt(56)"),
                                            ("ln(79)/3", "log(78)/3"), ("ln(79)/3", "log(79)/2"), ("\\frac{12}{x^12}", "12/x**11"),
                                            ("11^{12}", "3138428376720")])
def test_expr_latex_is_not_a_near_miss(guess, printed):
    assert _judged(guess, printed, "expr") == (False, False)


@pytest.mark.parametrize("guess, printed", [("11^{4}", "14641"), ("11^{4}", "11**4"), ("4^{−3}", "1/64")])
def test_expr_reads_a_lone_numeric_power_unevaluated(guess, printed):
    """N-42: `11^{4}` alone is a power answer. Under `expr` it keeps its power, so no evaluated print has its form;
    the lane that wants it admitted is typed `power`."""
    assert _judged(guess, printed, "expr") == (True, False)


@pytest.mark.parametrize("guess", ["\\foo{3}", "\\frac{1}", "\\sqrt 5x", "3^{2"])
def test_expr_refuses_latex_it_cannot_read(guess):
    with pytest.raises(C.ValueError_):
        C.read_guess(guess, "expr", None)


@pytest.mark.parametrize("guess", ["2^10", "x + 1", "√41", "9t", "π/2", "1,476"])
def test_expr_without_latex_reads_as_before(guess):
    """The LaTeX rewrite applies only to a guess that writes LaTeX: a DSL guess takes the old path unchanged."""
    assert C.read_guess(guess, "expr", None) == C.seval(C.dsl_to_python(guess, scalar=True))


# ---------------------------------------------------------------- power (N-42)


@pytest.mark.parametrize("guess, printed", [("11^{4}", "11**4"), ("4^{−3}", "4**(-3)"), ("10^{0}", "10**0"),
                                            ("(−2)^{3}", "(-2)**3"), ("x^{12}", "x**12"), ("20^{196}", "20**196"),
                                            ("5^30", "5**30")])
def test_power_admits_the_power_it_answers(guess, printed):
    assert _judged(guess, printed, "power") == (True, True)
    assert isinstance(C.read_stdout(printed, "power"), sympy.Pow)  # read unevaluated: `11**4`, never 14641


@pytest.mark.parametrize("guess, printed", [("11^{4}", "14641"), ("11^{4}", "121**2"), ("4^{−3}", "1/64"),
                                            ("4^{−3}", "(1/4)**3"), ("10^{0}", "1"), ("(−2)^{3}", "-8"),
                                            ("20^{196}", str(20 ** 196)), ("2^{10}", "4**5")])
def test_power_refuses_the_value_or_another_power_of_the_same_value(guess, printed):
    """Same value, another object: the value where the answer is the power (N-42), or another base."""
    assert _judged(guess, printed, "power") == (True, False)


def test_power_refuses_another_exponent():
    assert _judged("11^{4}", "11**5", "power") == (False, False)


def test_power_reading_is_size_bounded_and_takes_no_read_line():
    with pytest.raises(C.ValueError_):
        C.read_guess("9^{99999999}", "power", None)
    with pytest.raises(C.ValueError_):
        C.read_stdout("9**99999999", "power")
    with pytest.raises(C.ValueError_):
        C.read_guess("11^{4}", "power", "$0^{$1} => $0 ** $1")


# ---------------------------------------------------------------- family (8.6)

FAMILY = "{(9*t_0 - 3, 3 - 8*t_0)}"


@pytest.mark.parametrize("guess, printed", [
    ("x = −3 + 9t, y = 3 − 8t", FAMILY),
    ("x = 5 + 3t, y = 0 − 1t", "{(5 - 3*t_0, t_0)}"),  # t -> -t (3 of 183 measured 8.6 draws)
    ("x = 5 + 3t, y = 0 − 1t", "{(8 - 3*t_0, t_0 - 1)}"),  # another member point on the same line
    ("x = 16t, y = -21t", "{(16*t_0, -21*t_0)}"),
    ("x = 1,000 + 999t, y = -10 - 10t", "{(999*t_0 + 1000, -10*t_0 - 10)}"),
    ("y = 3 − 8t, x = −3 + 9t", FAMILY),  # components by name: sympy orders the unknowns x, y
])
def test_family_admits_the_same_set_of_integer_points(guess, printed):
    assert _judged(guess, printed, "family") == (True, True)


@pytest.mark.parametrize("guess, printed", [
    ("x = −3 + 18t, y = 3 − 16t", FAMILY),  # half the points: a direction twice as long
    ("x = −2 + 9t, y = 3 − 8t", FAMILY),  # a line beside it
    ("x = −3 + 9t, y = 3 + 8t", FAMILY),  # the direction reflected in one component
    ("x = 1 + 4t, y = 2t", "{(4*t_0 + 3, 2*t_0 + 1)}"),  # one direction, offset by half of it: interleaved points
    ("x = 3 − 8t, y = −3 + 9t", FAMILY),  # x and y swapped
    ("x = −3 + 9t, y = 3 − 8t", "EmptySet"),
])
def test_family_refuses_a_different_set_of_points(guess, printed):
    assert _judged(guess, printed, "family") == (False, False)


@pytest.mark.parametrize("text", ["{(-3, 3)}", "(-3, 3)", "{(9*t_0 - 3, 3 - 8*s)}", "{(t_0**2, t_0)}",
                                  "{(9*t_0/2, t_0)}", "{(9*t_0 - 3, 3 - 8*t_0), (1, 2)}", "9*t_0 - 3"])
def test_family_refuses_a_print_that_is_not_one_integer_family(text):
    """One member point, two parameters, a nonlinear or non-integer family, two families, a scalar."""
    with pytest.raises(C.ValueError_):
        C.read_stdout(text, "family")


@pytest.mark.parametrize("guess", ["x = −3, y = 3", "x = −3 + 9t, y = 3 − 8s", "x = 1/2 + 3t, y = t", "x = −3 + 9t",
                                   "x = −3 + 9t, x = 3 − 8t", "x = y + 1, y = t"])
def test_family_refuses_a_guess_that_is_not_one_integer_family(guess):
    with pytest.raises(C.ValueError_):
        C.read_guess(guess, "family", None)


def test_family_reads_the_no_solution_label_through_a_read_line():
    read = "no integer solutions => set()"
    assert _judged("no integer solutions", "EmptySet", "family", read) == (True, True)
    assert _judged("no integer solutions", FAMILY, "family", read) == (False, False)
    with pytest.raises(C.ValueError_):  # a read line that builds something other than a family is refused
        C.read_guess("no integer solutions", "family", "no integer solutions => 0")
