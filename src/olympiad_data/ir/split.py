"""Deterministic, leakage-safe split keys for typed IR records.

Three disjoint key families (PLAN.md: "train/dev/test splits are disjoint by
base problem, operation DAG, and paraphrase family where required by the
evaluation lane"):

- :func:`base_problem_key` — identity of the underlying certified problem:
  a content hash of facts/relations/query/answer that is IDENTICAL across
  paraphrases of the same problem (the natural question and problem_id are
  deliberately excluded). Splitting on this key guarantees no surface
  rewording of a training problem can appear in test.
- :func:`dag_shape_key` — the abstract operation DAG: names canonicalized
  to first-use indices, numeric literals abstracted to ``#``. Splitting on
  this key holds out whole DAG *families* (structural OOD lanes).
- :func:`paraphrase_family_key` — one specific surface form of one base
  problem: hash of (base key, normalized question). Distinguishes
  paraphrases of the same base so a lane can train on surface A and test on
  surface B of the same underlying problem.

All hashing is ``hashlib.sha256`` over canonical text — never Python's
salted ``hash()`` — so keys are stable across processes and machines.
"""

from __future__ import annotations

import hashlib
import re
from typing import Sequence

from olympiad_data.ir.expr import (
    expression_skeleton,
    free_variables,
    parse_expression,
)
from olympiad_data.ir.schema import IRRecord
from olympiad_data.ir.values import IRValueError, format_number, parse_number

__all__ = [
    "base_problem_key",
    "dag_shape_key",
    "paraphrase_family_key",
    "assign_split",
]

_FIELD_SEP = "\x1f"
_WHITESPACE_RE = re.compile(r"\s+")
_KEY_HEX_CHARS = 16


def _digest(prefix: str, parts: Sequence[str]) -> str:
    payload = _FIELD_SEP.join(parts).encode("utf-8")
    return f"{prefix}-{hashlib.sha256(payload).hexdigest()[:_KEY_HEX_CHARS]}"


def _canonical_answer(record: IRRecord) -> str:
    try:
        return format_number(parse_number(record.answer))
    except IRValueError:
        return record.answer.strip()


def base_problem_key(record: IRRecord) -> str:
    """Content identity of the base problem (paraphrase-invariant)."""

    parts = [
        "facts",
        *sorted(
            f"{fact.name}={fact.value_text}|{fact.unit or ''}"
            for fact in record.facts
        ),
        "relations",
        *(f"{rel.target}:={rel.expression}" for rel in record.relations),
        f"query={record.query}",
        f"answer={_canonical_answer(record)}",
    ]
    return _digest("base", parts)


def dag_shape_key(record: IRRecord) -> str:
    """Abstract operation-DAG identity (values and names abstracted)."""

    trees = [parse_expression(rel.expression) for rel in record.relations]
    name_map: dict[str, str] = {}
    for relation, tree in zip(record.relations, trees):
        for name in free_variables(tree):
            if name not in name_map and name not in {
                rel.target for rel in record.relations
            }:
                name_map[name] = f"f{len(name_map)}"
    # Facts never referenced by any relation still shape the record.
    for fact in record.facts:
        name_map.setdefault(fact.name, f"f{len(name_map)}")
    target_map = {
        rel.target: f"r{index}" for index, rel in enumerate(record.relations)
    }
    rename = {**name_map, **target_map}
    parts = [
        *(
            f"{target_map[rel.target]}:={expression_skeleton(tree, rename)}"
            for rel, tree in zip(record.relations, trees)
        ),
        f"query={rename.get(record.query, record.query)}",
    ]
    return _digest("dag", parts)


def _normalize_question(question: str) -> str:
    return _WHITESPACE_RE.sub(" ", question).strip().casefold()


def paraphrase_family_key(record: IRRecord) -> str:
    """One surface form of one base problem."""

    return _digest(
        "para",
        (
            base_problem_key(record),
            _normalize_question(record.natural_question),
        ),
    )


def assign_split(
    key: str,
    *,
    fractions: Sequence[float] = (0.90, 0.05, 0.05),
    labels: Sequence[str] = ("train", "dev", "test"),
) -> str:
    """Deterministically bucket a split key into a labeled split.

    Uses the first 8 bytes of sha256(key) as a uniform draw in [0, 1);
    stable across processes (no salted ``hash()``).
    """

    if len(fractions) != len(labels) or not labels:
        raise ValueError("fractions and labels must be equal-length, non-empty")
    total = float(sum(fractions))
    if total <= 0:
        raise ValueError("fractions must sum to a positive value")
    draw = int.from_bytes(
        hashlib.sha256(key.encode("utf-8")).digest()[:8], "big"
    ) / float(1 << 64)
    cumulative = 0.0
    for fraction, label in zip(fractions, labels):
        cumulative += fraction / total
        if draw < cumulative:
            return label
    return labels[-1]
