"""The canonical printer's boolean chains (canon_printer.CanonPrinter.visit_BoolOp).

CPython 3.11's unparser raises the precedence one level per operand, so the
third operand of `a and b and c` printed in parentheses when it was a
comparison or a `not` (`x < 1 and y < 2 and (z < 3)`, `not q and (not p)`;
Spec 03 S3-3N). The canonical printer prints those operands bare, keeps the
parentheses of a boolean operation nested in another, and always prints text
that parses back to the same tree.
"""
from __future__ import annotations

import ast

import pytest

from olympiad_data.tool_records.canon_printer import canonical_python

CASES = [
    # (source, canonical print)
    ("print(a < 1 and b < 2 and (c < 3))", "print(a < 1 and b < 2 and c < 3)"),
    ("print(not q and (not p))", "print(not q and not p)"),
    ("print(x % 4 == 3 and x % 12 == 11 and (x % 15 == 14) and (x > 0))",
     "print(x % 4 == 3 and x % 12 == 11 and x % 15 == 14 and x > 0)"),
    ("print(a < 1 or b < 2 or (c < 3))", "print(a < 1 or b < 2 or c < 3)"),
    # a nested boolean operation keeps its grouping, whichever operator it has
    ("print(P or (not Q and P))", "print(P or (not Q and P))"),
    ("print(a or b and c or d)", "print(a or (b and c) or d)"),
    ("print(a and (b and c))", "print(a and (b and c))"),
    ("print((a or b) and c and (d or e))", "print((a or b) and c and (d or e))"),
    # the rest of the precedence table is untouched
    ("print((not a) <= b)", "print((not a) <= b)"),
    ("print(not (a and b))", "print(not (a and b))"),
    ("y = [p for p in r if p % 2 == 0 and p % 3 == 0 and p > 5]",
     "y = [p for p in r if p % 2 == 0 and p % 3 == 0 and p > 5]"),
]


@pytest.mark.parametrize("source,expected", CASES)
def test_boolean_chains_print_flat_and_keep_nested_groups(source, expected):
    printed = canonical_python(source)
    assert printed == expected
    assert ast.dump(ast.parse(printed)) == ast.dump(ast.parse(source))
    assert canonical_python(printed) == printed
