"""The `decimal` module in the API surface (maintainer ruling R-9, S3-DEC; STYLE §4.2).

Contract: `decimal` joins the import table (`from decimal import Decimal`, the
one name a program uses from it, as `Fraction` is from `fractions`); the
manifest lists every public name of `decimal` and every public `Decimal`
member, keeps `decimal.Decimal` and `.normalize` (the members a canonical
decimal program needs) and drops the rest with a rule group; a program's use
of `Decimal` resolves to `decimal.Decimal`; a program shape keeps the name
`Decimal` and folds its string numeral.
"""
from __future__ import annotations

import pytest

from olympiad_data.tool_records import api_surface as A


@pytest.fixture(scope="module")
def man():
    return A.load_manifest()


def test_decimal_is_in_the_import_table():
    assert "decimal" in A.MODULES and A.ROOTS["Decimal"] == ("decimal", "Decimal")
    assert A.FROM_IMPORTS == {"Fraction": "fractions.Fraction", "Decimal": "decimal.Decimal"}


def test_every_public_decimal_name_and_decimal_member_is_listed(man):
    live = A.live_public_names()
    required = set(A.required_names())
    for n in live["decimal"]:
        assert f"decimal.{n}" in required and f"decimal.{n}" in man.entries
    for n in live["decimal.Decimal"]:
        assert f".{n}" in required and f".{n}" in man.entries
    assert ".normalize" in required and ".quantize" in required


def test_only_what_a_canonical_program_needs_is_kept(man):
    kept = {e.name for e in man.keep() if e.name.startswith("decimal.")}
    assert kept == {"decimal.Decimal"}
    live = A.live_public_names()["decimal.Decimal"]
    kept_members = {n for n in live if man.entries[f".{n}"].status == "keep"}
    # .as_integer_ratio was kept before R-9 (a Fraction member); .normalize is the R-9 addition
    assert kept_members == {"as_integer_ratio", "normalize"}
    for name, group in [("decimal.getcontext", "D-CONTEXT"), ("decimal.ROUND_HALF_UP", "D-CONTEXT"),
                        ("decimal.InvalidOperation", "D-ERROR"), (".quantize", "D-ROUND"), (".sqrt", "D-FLOAT"),
                        (".to_eng_string", "D-PRINT"), ("fractions.Decimal", "D-IMPORT"), (".from_decimal", "D-DUP")]:
        e = man.entries[name]
        assert e.status == "drop" and e.reason.startswith(group + ":"), e
        assert group in man.groups


def test_a_decimal_program_uses_decimal_decimal(man):
    body = "from decimal import Decimal\nprint((Decimal('7.8') + Decimal('5.2')).normalize())"
    got = [(u.name, u.kind, u.call) for u in A.uses(body, man)]
    assert ("decimal.Decimal", "module", True) in got and (".normalize", "member", True) in got
    assert A.l94_problems(body, man) == []


def test_l94_refuses_a_dropped_decimal_member(man):
    p = A.l94_problems("from decimal import Decimal\nprint(Decimal('2.5').quantize(Decimal('1')))", man)
    assert len(p) == 1 and "`.quantize`" in p[0] and "D-ROUND" in p[0]
    p = A.l94_problems("from decimal import Decimal\nprint(Decimal(2).sqrt())", man)
    assert len(p) == 1 and "`.sqrt`" in p[0] and "D-FLOAT" in p[0]


def test_program_shape_keeps_decimal_and_folds_its_numeral():
    """W-OPFIX (2026-11-07): a `Decimal` of a numeral is a number `#`, and arithmetic over numbers is one token `E`;
    a method call on the result is still the program's (`.normalize()`)."""
    a = A.program_shape("from decimal import Decimal\nprint(Decimal('2.8') * Decimal('2.42'))")
    assert a == "from decimal import Decimal\nprint(E)"
    assert "n1" not in a  # `Decimal` is a module root, not a program name
    n = A.program_shape("from decimal import Decimal\nprint((Decimal('2.8') * Decimal('2.40')).normalize())")
    assert n == "from decimal import Decimal\nprint(E.normalize())" and n != a
    c = A.program_shape("from decimal import Decimal\nprint(Decimal('6.3') * Decimal('9.25'))")
    assert a == c  # two draws of one template share a shape
