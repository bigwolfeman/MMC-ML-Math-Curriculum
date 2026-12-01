"""The canonical printer keeps the parentheses of a comparison under `not`
(canon_printer.CanonPrinter.visit_UnaryOp; DESIGN-GUIDE N-149, maintainer 2026-10-06).

CPython 3.11 prints `not` over a comparison bare, because `not` binds more
loosely than every comparison operator. So `not ((not P) != (not Q))` printed
`not (not P) != (not Q)` and `not ((P <= Q) <= R)` printed `not (P <= Q) <= R`
(34.3). Python reads both right, but a reader closes the bracket after `not`
first and sees `(not (not P)) != (not Q)`. The canonical printer keeps the
comparison's parentheses; every other operand of `not` prints as before, and
every print parses back to the same tree.
"""
from __future__ import annotations

import ast

import pytest

from olympiad_data.tool_records.canon_printer import canonical_python

CHANGED = [
    # (source, canonical print): a comparison under `not` keeps its parentheses
    ("print(not (not P) != (not Q))", "print(not ((not P) != (not Q)))"),
    ("print(not (P <= Q) <= R)", "print(not ((P <= Q) <= R))"),
    ("print(not a < b)", "print(not (a < b))"),
    ("print(not a < b < c)", "print(not (a < b < c))"),
    ("print(not x in s)", "print(not (x in s))"),
    ("y = [p for p in r if not p % 2 == 0]", "y = [p for p in r if not (p % 2 == 0)]"),
    # inside a boolean chain and inside a comparison (the 34.3 shapes)
    ("print(not (not P) != (not Q) or P)", "print(not ((not P) != (not Q)) or P)"),
    ("print((not (not Q and P) != (not Q)) <= (not Q != P))",
     "print((not ((not Q and P) != (not Q))) <= (not (Q != P)))"),
    # a `not` over a `not` over a comparison: the inner comparison keeps its parentheses
    ("print(not not a == b)", "print(not not (a == b))"),
]

UNCHANGED = [
    # every other operand of `not` prints as 3.11 prints it
    "print(not P)",
    "print(not not P)",
    "print(not f(x))",
    "print(not (a and b))",
    "print(not P and not Q)",
    # a `not` under a comparison: unchanged
    "print((not a) <= b)",
    "print(a == (not b))",
    # a comparison in a boolean chain, not under `not`: unchanged
    "print(not P or P != Q)",
    "print(x != y)",
]


@pytest.mark.parametrize("source,expected", CHANGED)
def test_a_comparison_under_not_keeps_its_parentheses(source, expected):
    printed = canonical_python(source)
    assert printed == expected
    assert ast.dump(ast.parse(printed)) == ast.dump(ast.parse(source))
    assert canonical_python(printed) == printed


@pytest.mark.parametrize("source", UNCHANGED)
def test_other_operands_of_not_print_as_before(source):
    assert canonical_python(source) == source
