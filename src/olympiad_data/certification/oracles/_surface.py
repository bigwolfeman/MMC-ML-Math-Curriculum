"""Exact field parsing for colon-DSL check/prove_leaf trace surfaces.

Shared by the proof-machinery oracles (``descent``, ``formal_nd``,
``number_theory`` extensions). The grammar is deliberately strict:

- ``key=<value>`` fields are separated by ``;``,
- brace lists ``key={a,b,c}`` contain plain (ungrouped) integers or atom ids,
- scalar integers may use comma digit grouping (curriculum convention),
- tuple states ``(a,b)`` contain plain integers only — comma grouping inside
  a tuple would be ambiguous with the component separator, so it is not part
  of the grammar and such fields parse as non-numeric.
"""

from __future__ import annotations

import re

INT_RE = r"[−-]?\d[\d,]*"
_PLAIN_INT_RE = re.compile(r"[−-]?\d+")
ATOM_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]*")


def parse_int(text: str) -> int:
    return int(text.replace(",", "").replace("−", "-"))


def field_int(line: str, key: str) -> int | None:
    match = re.search(rf"\b{re.escape(key)}=({INT_RE})\b", line)
    return parse_int(match.group(1)) if match is not None else None


def field_text(line: str, key: str) -> str | None:
    match = re.search(rf"\b{re.escape(key)}=([A-Za-z_][A-Za-z0-9_]*)\b", line)
    return match.group(1) if match is not None else None


def field_raw(line: str, key: str) -> str | None:
    """Field value up to the next ``;`` or end of line."""

    match = re.search(rf"\b{re.escape(key)}=([^;]*)", line)
    return match.group(1).strip() if match is not None else None


def field_bool(line: str, key: str) -> bool | None:
    match = re.search(rf"\b{re.escape(key)}=(true|false)\b", line)
    if match is None:
        return None
    return match.group(1) == "true"


def field_int_list(line: str, key: str) -> list[int] | None:
    """Ordered integer brace list; duplicates preserved; plain ints only."""

    match = re.search(rf"\b{re.escape(key)}=\{{([^}}]*)\}}", line)
    if match is None:
        return None
    parts = [part.strip() for part in match.group(1).split(",") if part.strip()]
    if any(_PLAIN_INT_RE.fullmatch(part) is None for part in parts):
        return None
    return [int(part.replace("−", "-")) for part in parts]


def field_id_list(line: str, key: str) -> list[str] | None:
    """Ordered atom-id brace list; empty braces parse to []."""

    match = re.search(rf"\b{re.escape(key)}=\{{([^}}]*)\}}", line)
    if match is None:
        return None
    parts = [part.strip() for part in match.group(1).split(",") if part.strip()]
    if any(ATOM_RE.fullmatch(part) is None for part in parts):
        return None
    return parts


def parse_state(raw: str | None) -> tuple[int, ...] | None:
    """Parse a concrete integer state: ``(a,b,...)`` or a plain integer."""

    if raw is None:
        return None
    raw = raw.strip()
    if raw.startswith("(") and raw.endswith(")"):
        parts = [part.strip() for part in raw[1:-1].split(",")]
        if not parts or any(_PLAIN_INT_RE.fullmatch(part) is None for part in parts):
            return None
        return tuple(int(part.replace("−", "-")) for part in parts)
    if _PLAIN_INT_RE.fullmatch(raw) is not None:
        return (int(raw.replace("−", "-")),)
    return None


def declared_claim_ids(lines: tuple[str, ...]) -> set[str]:
    """Atom ids declared by ``claim:``/``lemma:`` lines."""

    declared: set[str] = set()
    for line in lines:
        if not line.startswith(("claim:", "lemma:")):
            continue
        payload = line.split(":", 1)[1].strip()
        match = ATOM_RE.match(payload)
        if match is not None:
            declared.add(match.group(0))
    return declared


def prove_leaf_id(lines: tuple[str, ...], leaf_kind: str) -> tuple[str, str] | None:
    """Return ``(leaf_id, line)`` for ``prove_leaf: <ID> <leaf_kind> ...``."""

    pattern = re.compile(rf"prove_leaf:\s+([A-Z][A-Za-z0-9_]*)\s+{re.escape(leaf_kind)}\b")
    for line in lines:
        match = pattern.match(line)
        if match is not None:
            return match.group(1), line
    return None
