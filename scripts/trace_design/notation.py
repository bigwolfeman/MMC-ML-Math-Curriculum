"""Canonical answer notation for NEW sibling stages (STYLE.md §3.1, REVIEW-1 M-5).

Old stages keep R3: the guess is their DSL answer byte for byte. A sibling
stage (every `source: beside` record designs one) writes its answers in the
one notation below, so that a comma, a set, a minus and a "no solution" have
one spelling across families:

    integer     digits; groups of three joined by `,` when |n| >= 1000; U+2212 sign
    rational    p/q in lowest terms, q > 1, sign on p; each of p, q is an integer as above
    tuple       (a, b)        list, vector  [a, b]        matrix  [[a, b], [c, d]]
    set         {a, b} ascending by value; ∅ for the empty set
    element separator: `, ` (comma, space) everywhere; a comma with no space is
    always a thousands separator and nothing else
    relations   = ≠ ≤ ≥ < >, never the ASCII `==` `!=` `<=` `>=`
    no escapes  no backslash anywhere (`\\{0, 1\\}` is `{0, 1}`)
    "no solution" is the one label for an empty solution set

`render(value, typ)` produces this notation from a typed value; the linter
requires a beside record's guess to equal it (L19). `notation_errors(guess)`
checks the rules that apply to every guess type, labels included.
"""
from __future__ import annotations

import re

MINUS = "−"
NO_SOLUTION = "no solution"
_BAD_NO_SOLUTION = re.compile(r"^(no (integer|real|positive[- ]integer|natural|rational)s? solutions?|no solutions|∄.*|none|no answer)$")


def group(n: int) -> str:
    s = f"{abs(n):,}"
    return (MINUS if n < 0 else "") + s


def render(value, typ: str) -> str | None:
    """Canonical text of a typed value, or None when the type has no fixed
    rendering (labels, records, symbolic expressions: checked by
    `notation_errors` only)."""
    import sympy as sp

    def scalar(v) -> str:
        v = sp.nsimplify(v) if not isinstance(v, (int, sp.Integer, sp.Rational)) else v
        v = sp.Rational(v)
        if v.q == 1:
            return group(int(v.p))
        return f"{group(int(v.p))}/{group(int(v.q))}"

    try:
        if typ in {"int", "rational"}:
            return scalar(value)
        if typ == "set":
            items = sorted(value, key=lambda x: sp.Rational(x))
            return "∅" if not items else "{" + ", ".join(scalar(x) for x in items) + "}"
        if typ == "tuple":
            return "(" + ", ".join(scalar(x) for x in value) + ")"
        if typ in {"list", "vector"}:
            flat = list(value) if not isinstance(value, sp.MatrixBase) else [x for row in value.tolist() for x in row]
            return "[" + ", ".join(scalar(x) for x in flat) + "]"
        if typ == "matrix":
            rows = value.tolist() if isinstance(value, sp.MatrixBase) else value
            return "[" + ", ".join("[" + ", ".join(scalar(x) for x in row) + "]" for row in rows) + "]"
    except (TypeError, ValueError):
        return None
    return None


def notation_errors(guess: str) -> list[str]:
    errs = []
    if "\\" in guess:
        errs.append("backslash escape (write `{0, 1}`, not `\\{0, 1\\}`)")
    for bad, good in (("==", "="), ("!=", "≠"), (">=", "≥"), ("<=", "≤")):
        if bad in guess:
            errs.append(f"ASCII `{bad}` (write `{good}`)")
    for m in re.finditer(r",", guess):
        i = m.start()
        nxt = guess[i + 1: i + 2]
        if nxt == " ":
            continue
        left = re.search(r"(\d+)$", guess[:i])
        right = re.match(r"\d{3}(?!\d)", guess[i + 1:])
        if left and right and len(left.group(1)) <= 3:
            continue
        errs.append(f"comma at {i} is neither an element separator `, ` nor a thousands separator")
    for m in re.finditer(r"(?<![\d.,])\d{4,}(?![\d,])", guess):
        before = guess[: m.start()]
        if re.search(r"\.\d*$", before):
            continue  # digits after a decimal point are never grouped
        errs.append(f"integer {m.group(0)} is not grouped by thousands")
    if _BAD_NO_SOLUTION.match(guess.strip()):
        errs.append(f"`{guess}` is a variant of the one label `{NO_SOLUTION}`")
    return errs
