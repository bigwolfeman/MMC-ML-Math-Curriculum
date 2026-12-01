"""The typed comparator reads values; it never evaluates an answer into a value
(REVIEW-2 M-7) and never lets part of a guess escape the check (REVIEW-2 B-4).

`same` is the grader of admission, the linter and the RL route
`final_answer_exactness`. A reader that evaluates `18 × 82` pays a model for
copying the question, so each defect below has a test that failed before the
fix, and the correct readings REVIEW-2 lists are pinned beside them.
"""
from __future__ import annotations

import os
import subprocess
import sys

import pytest
import sympy as sp

from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records.comparator import ValueError_, read_captures_unused, read_guess, read_stdout, same


def _same_guess(a: str, b: str, typ: str, read: str | None = None) -> bool:
    return same(read_guess(a, typ, read), read_guess(b, typ, read), typ)


# ---------------------------------------------------------------- 1. int is a numeral, never an expression

@pytest.mark.parametrize("guess", [
    "2+3", "10/2", "5.0", "18 × 82", "18*82", "(1,476)", "(5)", "2^2", "√25", "1e3", "+ 5", "--5",
    "1,234,5", "12,34", "1,2345", "x", "", "five", "[5]", "{5}", "0x10", "5_000",
])
def test_int_guess_that_is_not_a_numeral_is_unreadable(guess):
    with pytest.raises(ValueError_):
        read_guess(guess, "int", None)


def test_int_expression_never_equals_its_value():
    assert read_guess("1476", "int", None) == 1476
    for expr in ("18 × 82", "(1,476)", "1476/1", "1476.0"):
        with pytest.raises(ValueError_):
            read_guess(expr, "int", None)


@pytest.mark.parametrize("guess,value", [
    ("1,234", 1234), ("1,476", 1476), ("49,956,368", 49956368), ("1234", 1234), ("0", 0), ("+7", 7),
    ("-5", -5), ("−5", -5), ("–5", -5), ("−" + "1,476", -1476), ("89°", 89), ("007", 7),
])
def test_int_numerals_read(guess, value):
    v = read_guess(guess, "int", None)
    assert isinstance(v, sp.Integer) and v == value


def test_int_program_output_is_digits_only():
    assert read_stdout("1476\n", "int") == 1476
    assert read_stdout("-30\n", "int") == -30
    for out in ("2+3", "10/2", "(1476)", "1,476", "9**9**9", "5%0", "1e3", "Integer(5)"):
        with pytest.raises(ValueError_):
            read_stdout(out, "int")


def test_int_read_capture_is_a_numeral():
    assert read_guess("x = 1,234", "int", "x = $0 => $0") == 1234
    with pytest.raises(ValueError_):
        read_guess("x = 2+3", "int", "x = $0 => $0")
    with pytest.raises(ValueError_):
        read_guess("x = 1476", "int", "x = $0 => [$0]")  # a collection slot under a scalar type


# ---------------------------------------------------------------- 1b. rational is a numeral, p/q or a b/c

@pytest.mark.parametrize("guess,value", [
    ("3", sp.Integer(3)), ("361/3", sp.Rational(361, 3)), ("−1/20", sp.Rational(-1, 20)),
    ("2,052.13", sp.Rational(205213, 100)), ("6.5", sp.Rational(13, 2)), ("5.0", sp.Integer(5)),
    ("3 11/12", sp.Rational(47, 12)), ("−3 1/2", sp.Rational(-7, 2)), ("1,381", sp.Integer(1381)),
    ("1,234/5", sp.Rational(1234, 5)),
])
def test_rational_numerals_read(guess, value):
    assert read_guess(guess, "rational", None) == value


@pytest.mark.parametrize("guess", [
    "10/2", "3/1", "2/4", "1/0", "1/2+1/3", "1/2 + 1/3", "(1/2)", "3 4/3", "3 2/4", "3 0/5", "1 1/2 + 1",
    "√2", "π", ".5", "1.", "1/-2",
])
def test_rational_expression_or_unreduced_fraction_is_unreadable(guess):
    with pytest.raises(ValueError_):
        read_guess(guess, "rational", None)


def test_rational_program_output():
    assert read_stdout("7/3\n", "rational") == sp.Rational(7, 3)
    assert read_stdout("-7/3\n", "rational") == sp.Rational(-7, 3)
    assert read_stdout("48\n", "rational") == 48
    for out in ("14/6", "7/1", "1/0", "Rational(1,3)", "1/2+1/3", "2.5"):
        with pytest.raises(ValueError_):
            read_stdout(out, "rational")


# ---------------------------------------------------------------- 2. every failure is ValueError_

@pytest.mark.parametrize("call", [
    lambda: read_guess("5%0", "expr", None),
    lambda: read_guess("5%0", "int", None),
    lambda: read_stdout("5%0", "expr"),
    lambda: read_guess("1/0", "expr", None),
    lambda: read_guess("0/0", "expr", None),
    lambda: C.seval("x % 0"),
    lambda: C.seval("oo - oo"),
    lambda: C.seval("(" * 5000 + "1" + ")" * 5000),
    lambda: C.seval("sqrt(1, 2, 3)"),
    lambda: C.seval("Matrix([[1, 2], [3]])"),
    lambda: C.seval("Matrix([[1, 2]]) * Matrix([[1, 2]])"),
    lambda: C.seval("(1, 2) ** 2"),
    lambda: C.seval("'a' - 1"),
    lambda: C.seval("Integer('9' * 5000)"),
    lambda: C.seval("\x00"),
])
def test_every_failure_is_a_reject(call):
    with pytest.raises(ValueError_):
        call()


# ---------------------------------------------------------------- 3. evaluation is bounded by size, not time

def _refused_in_child(call: str) -> str:
    """Run one comparator call in a child process. A huge power runs inside
    C and no signal stops it, so the child is the only way a hang shows as a
    failure instead of a stuck run. The 30 s limit guards the test only; the
    comparator's bound is a size, never a time."""
    code = (
        "from olympiad_data.tool_records import comparator as C\n"
        "try:\n"
        f"    {call}\n"
        "    print('READ')\n"
        "except C.ValueError_:\n"
        "    print('REFUSED')\n"
    )
    try:
        p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=30,
                           env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)})
    except subprocess.TimeoutExpired:
        return "HANG"
    return p.stdout.strip() or f"CRASH {p.stderr.strip()[-200:]}"


@pytest.mark.parametrize("text", [
    "9**9**9", "2**(10**6)", "10**100000", "(1/3)**100000", "sqrt(2)**(10**9)", "x**100000",
    "Matrix([[1, 1], [1, 0]])**100000", "2**(pi*10**9)", "2**oo", "2**(1/1000)",
])
def test_huge_power_is_refused_before_it_is_computed(text):
    assert _refused_in_child(f"C.seval({text!r})") == "REFUSED"


def test_huge_power_through_the_guess_and_output_readers():
    assert _refused_in_child("C.read_guess('9^9^9', 'expr', None)") == "REFUSED"
    assert _refused_in_child("C.read_stdout('9**9**9', 'expr')") == "REFUSED"


def test_long_input_is_refused():
    with pytest.raises(ValueError_):
        C.seval("1+" * 3000 + "1")
    with pytest.raises(ValueError_):
        read_guess("1" * (C.MAX_TEXT + 1), "int", None)
    with pytest.raises(ValueError_):
        read_stdout("1" * (C.MAX_TEXT + 1), "int")


def test_legitimate_powers_still_read():
    assert C.seval("2**100") == 2 ** 100
    assert C.seval("9**9") == 9 ** 9
    assert C.seval("(-1)**(10**9)") == 1
    assert C.seval("0**(10**9)") == 0
    assert C.seval("x**3") == sp.Symbol("x") ** 3
    assert C.seval("2**n") == 2 ** sp.Symbol("n")
    assert C.seval("sqrt(2)**4") == 4
    assert C.seval("8**(1/3)") == 2
    assert C.seval("E**(I*pi)") == -1
    assert same(read_guess("2^{10}".replace("{", "(").replace("}", ")"), "expr", None), sp.Integer(1024), "expr")


# ---------------------------------------------------------------- 4. B-4: every capture reaches the template

def test_dropped_capture_is_refused():
    read = "3+$0+x+$1 => $0"
    assert read_captures_unused(read) == ["$1"]
    for guess in ("3+4+x+banana", "3+4+x+999", "3+4+x+4"):
        with pytest.raises(ValueError_):
            read_guess(guess, "expr", read)
        with pytest.raises(ValueError_):
            read_guess(guess, "record", read)


@pytest.mark.parametrize("read,unused", [
    ("($0, $1, $2) => ($1, $2)", ["$0"]),
    ("($0, $1) with measure $2->$3 => ($1, $2, $3)", ["$0"]),
    ("$0->$1 => $1", ["$0"]),
    ("rank=$0,nullity=$1 => ($0, $1)", []),
    ("x = $0 => {$0}", []),
    ("$0 => '$0'", []),
    ("no solution => set()", []),
    ("a=$10, b=$1 => ($1, $10)", []),
    ("a=$10, b=$1 => ($1,)", ["$10"]),
])
def test_read_captures_unused(read, unused):
    assert read_captures_unused(read) == unused


def test_template_capture_the_pattern_lacks_is_refused():
    with pytest.raises(ValueError_):
        read_guess("x = 3", "record", "x = $0 => ($0, $1)")


def test_read_line_without_arrow_is_refused():
    with pytest.raises(ValueError_):
        read_captures_unused("x = $0")


def test_repeated_capture_must_repeat_the_same_text():
    read = "$0 mod $0 => $0"
    assert read_guess("5 mod 5", "record", read) == 5
    with pytest.raises(ValueError_):
        read_guess("5 mod 6", "record", read)


def test_multi_digit_capture_is_not_read_as_a_one_digit_capture():
    read = "a=$10, b=$1 => ($1, $10)"
    assert read_guess("a=7, b=3", "record", read) == (3, 7)


# ---------------------------------------------------------------- 5. correct readings REVIEW-2 lists stay correct

def test_thousands_and_list_commas():
    assert _same_guess("1,234", "1234", "int")
    assert read_guess("[1,234]", "vector", None) == [1, 234]
    assert read_guess("[1,234,567]", "vector", None) == [1, 234, 567]
    assert not _same_guess("{1,234}", "{1234}", "set")
    assert read_guess("x = 1,234", "set", "x = $0 => {$0}") == {1, 234}
    assert not same(read_guess("1,234", "int", None), (1, 234), "int")


def test_dash_folds():
    assert _same_guess("−5", "-5", "int")
    assert _same_guess("–5", "-5", "int")
    assert _same_guess("−2/3", "-2/3", "rational")


def test_labels_are_case_sensitive_and_expressions_are_not_symbols():
    assert not _same_guess("Yes", "yes", "label")
    assert _same_guess("no solution", "no solution", "label")
    assert not _same_guess("x", "X", "expr")


def test_sets_compare_as_multisets():
    assert _same_guess("{1, 1, 2}", "{1, 2}", "set")  # a Python set literal folds the duplicate on both sides
    assert same([1, 1, 2], {1, 2}, "set") is False
    assert same([2, 1], {1, 2}, "set")
    assert _same_guess("{−1, 3}", "{3, −1}", "set")


def test_expressions_matrices_and_infinity():
    assert _same_guess("2√2", "√8", "expr")
    assert _same_guess("9π/6", "3π/2", "expr")
    assert _same_guess("1,000√3", "1000√3", "expr")
    assert same(read_guess("undefined", "expr", "undefined => oo"), C.lean_hole_value("⊤"), "expr")
    assert not same(read_guess("undefined", "expr", "undefined => oo"), -sp.oo, "expr")
    assert same(read_stdout("Matrix([[1, 2], [3, 4]])", "matrix"), read_guess("[[1, 2], [3, 4]]", "matrix", None), "matrix")
    assert same(read_stdout("Matrix([[1], [2]])", "vector"), read_guess("[1, 2]", "vector", None), "vector")
    assert same(C.lean_hole_value("!![1, 2; 3, 4]"), read_guess("[[1, 2], [3, 4]]", "matrix", None), "matrix")


def test_set_of_sets_is_hashable():
    v = read_guess("{{1, 2}, {3}}", "set", None)
    assert same(v, {frozenset({1, 2}), frozenset({3})}, "set")


def test_record_reads_through_its_template():
    assert read_guess("rank=2,nullity=1", "record", "rank=$0,nullity=$1 => ($0, $1)") == (2, 1)
    assert read_guess("x = (6 ± √24)/2", "set", "x = ($0 ± √$1)/$2 => {($0 - sqrt($1))/$2, ($0 + sqrt($1))/$2}") == {
        3 - sp.sqrt(6), 3 + sp.sqrt(6)}


def test_float_output_is_refused():
    with pytest.raises(ValueError_):
        read_stdout("2.5", "expr")
