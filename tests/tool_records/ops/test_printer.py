"""The canonical result printer (Spec 03 §3.5, T-231).

The contract: the program the compiler writes prints the same text under any
hash seed, and every printed set display (and dict display's keys) is in
sorted order. Each test runs the printed program for real (pyexec, the
admission executor), under `PYTHONHASHSEED=0` and `=1` where order matters.
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records.ops import printer as PR
from olympiad_data.tool_records.ops.printer import PrinterError, TypeSyntaxError, parse_type
from olympiad_data.tool_records.pyexec import PyExecutor
from scripts.trace_design.hash_scan import display_problems


@pytest.fixture(scope="module")
def run():
    """body -> (stdout at hash seed 0, stdout at hash seed 1)."""
    with PyExecutor(1) as ex0, PyExecutor(1, hashseed=1) as ex1:
        def go(body: str) -> tuple:
            r0, r1 = ex0.run_many([body])[0], ex1.run_many([body])[0]
            assert r0.ok and r1.ok, (r0.err, r0.exc, r1.err, r1.exc)
            return r0.out, r1.out
        yield go


# a str set whose display order differs between PYTHONHASHSEED 0 and 1 (DESIGN-GUIDE N-1)
STR_SET = "{'a', 'b', 'd', 'e'} | {'c', 'd'}"


def test_raw_str_set_depends_on_the_hash_seed(run):
    """The defect the printer exists for: without it the stdout moves with the hash seed."""
    a, b = run(f"print({STR_SET})")
    assert a != b


def test_str_set_prints_the_same_under_both_hash_seeds(run):
    body = PR.print_statement(parse_type("Set[Str]"), STR_SET)
    a, b = run(body)
    assert a == b == "['a', 'b', 'c', 'd', 'e']\n"


def test_int_set_prints_sorted_through_finite_set(run):
    body = PR.print_statement(parse_type("Set[Int]"), "{0, 9, 3, 6}")
    assert body == "print(sympy.FiniteSet(0, 9, 3, 6))"
    a, b = run("import sympy\n" + body)
    assert a == b == "{0, 3, 6, 9}\n"


def test_int_set_comprehension_becomes_a_generator(run):
    """8.5's T-233 fix, reproduced: `sympy.FiniteSet(*(n for n in ...))`."""
    body = PR.print_statement(parse_type("Set[Int]"), "{n for n in range(12) if 4 * (n - 6) % 12 == 0}")
    assert body == "print(sympy.FiniteSet(*(n for n in range(12) if 4 * (n - 6) % 12 == 0)))"
    assert run("import sympy\n" + body)[0] == "{0, 3, 6, 9}\n"


def test_expr_tuple_set_prints_through_finite_set_under_both_hash_seeds(run):
    """S3-3N: `sympy.diophantine` returns a Python set of tuples of expressions in t_0; a raw
    print of two or more families moves with the hash seed, FiniteSet orders them by sort key."""
    raw = "{(t_0, -t_0 + 5), (3 * t_0 + 1, 2 * t_0), (-t_0, t_0 - 7)}"
    head = "import sympy\nt_0 = sympy.symbols('t_0', integer=True)\n"
    body = PR.print_statement(parse_type("Set[Tuple[Expr, Expr]]"), raw)
    assert body == "print(sympy.FiniteSet((t_0, -t_0 + 5), (3 * t_0 + 1, 2 * t_0), (-t_0, t_0 - 7)))"
    a, b = run(head + body)
    assert a == b and a.startswith("{(") and a.count("t_0") == 6, a
    with pytest.raises(PrinterError):  # a bare Set[Expr] is still not a set the printer orders
        PR.print_statement(parse_type("Set[Expr]"), "{t_0, t_0 + 1}")


def test_tuple_set_prints_in_lexicographic_order(run):
    body = PR.print_statement(parse_type("Set[Tuple[Int, Int]]"), "{(6, 12), (3, 24), (1, 72), (8, 9)}")
    a, b = run("import sympy\n" + body)
    assert a == b == "{(1, 72), (3, 24), (6, 12), (8, 9)}\n"
    assert display_problems(a.strip()) == []


def test_tuple_of_str_sets_is_35_1(run):
    """The 35.1 print of T-233, written by the printer from the operator result."""
    body = PR.print_statement(parse_type("Tuple[Set[Str], Set[Str], Set[Str]]"), "(L | R, L & R, L - R)")
    assert body == "print((sorted(L | R), sorted(L & R), sorted(L - R)))"
    a, b = run("L = {'a', 'b', 'd', 'e'}\nR = {'c', 'd'}\n" + body)
    assert a == b == "(['a', 'b', 'c', 'd', 'e'], ['d'], ['a', 'b', 'e'])\n"


def test_dict_comprehension_iterates_sorted(run):
    """35.11's T-233 fix: the dict is built in sorted key order (DESIGN-GUIDE N-2)."""
    body = PR.print_statement(parse_type("Dict[Str, Int]"), "{v: sum(v in uv for uv in E) for v in V}")
    assert body == "print({v: sum(v in uv for uv in E) for v in sorted(V)})"
    prog = "V = {'d', 'c', 'a', 'e', 'b'}\nE = {('a', 'c'), ('c', 'd')}\n" + body
    a, b = run(prog)
    assert a == b == "{'a': 1, 'b': 0, 'c': 2, 'd': 1, 'e': 0}\n"
    assert display_problems(a.strip(), dicts=True) == []


def test_dict_display_keys_are_sorted_at_compile_time():
    assert PR.print_statement(parse_type("Dict[Str, Int]"), "{'b': 1, 'a': 2}") == "print({'a': 2, 'b': 1})"


def test_already_sorted_values_are_not_sorted_again():
    """DESIGN-GUIDE N-20: a list, a sympy set and scalars print as they are."""
    for t, r in (("List[Int]", "[x for x in range(24) if 24 * x % 24 == 0]"), ("FiniteSet", "sympy.Eq(abs(x - 5), 2).as_set()"),
                 ("Expr", "sympy.expand((x + 3) * (x + 2))"), ("Label", "'yes' if p else 'no'"), ("Rational", "Fraction(7, 3)")):
        assert PR.print_statement(parse_type(t), r) == f"print({r})"


def test_str_set_never_goes_through_finite_set():
    """sympy turns a str into a symbol, and 'N' is sympy's N function (STYLE v2.6)."""
    body = PR.print_statement(parse_type("Set[Str]"), "{'N', 'E', 'I'}")
    assert "FiniteSet" not in body and body.startswith("print(sorted(")


@pytest.mark.parametrize("typ,result,why", [
    ("Tuple[Set[Str], Set[Str]]", "f(L, R)", "tuple display"),
    ("Set[Any]", "S", "no op prints"),
    ("Dict[Str, Int]", "dict(zip(K, W))", "dict display or a dict comprehension"),
    ("Dict[Str, Int]", "{k: 1 for k in K for j in J}", "more than one `for`"),
    ("List[Set[Str]]", "g(L)", "list display or a list comprehension"),
    ("Set[Set[Str]]", "S", "unhashable"),
])
def test_a_result_the_printer_cannot_order_is_a_named_error(typ, result, why):
    with pytest.raises(PrinterError, match=why):
        PR.print_statement(parse_type(typ), result)


def test_type_language():
    assert str(parse_type("Tuple[Set[Str], Int]")) == "Tuple[Set[Str], Int]"
    assert PR.accepts(parse_type("Expr"), parse_type("Int"))
    assert PR.accepts(parse_type("Rational"), parse_type("Int"))
    assert not PR.accepts(parse_type("Int"), parse_type("Rational"))
    assert not PR.accepts(parse_type("Eq"), parse_type("Expr"))
    assert PR.accepts(parse_type("Structure"), parse_type("Structure[Dict[Str, Int]]"))
    assert PR.accepts(parse_type("Structure[Set[Any]]"), parse_type("Structure[Set[Str]]"))
    assert not PR.accepts(parse_type("Structure[Set[Any]]"), parse_type("Structure[Dict[Str, Int]]"))
    for bad in ("Set[", "Foo", "Set[Int, Int]", "Tuple", "Int]"):
        with pytest.raises(TypeSyntaxError):
            parse_type(bad)
