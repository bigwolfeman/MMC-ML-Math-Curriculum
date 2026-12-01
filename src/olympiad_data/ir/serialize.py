"""JSON-safe (de)serialization for the typed IR.

Exact values round-trip through the canonical numeric string (``format_number`` ->
``parse_number``), so a materialized record reconstructs the identical ``Fraction``s.
Kept separate from ``schema.py`` so the schema stays construction/validation only.
"""

from __future__ import annotations

from typing import Any, Dict

from olympiad_data.ir.schema import (
    Fact,
    IRRecord,
    Provenance,
    ProvenanceKind,
    Relation,
    RelationLiteral,
)
from olympiad_data.ir.values import format_number, parse_number

__all__ = ["record_to_dict", "record_from_dict"]


def _prov_to_dict(p: Provenance | None) -> Dict[str, Any] | None:
    if p is None:
        return None
    return {"kind": p.kind.value, "start": p.start, "end": p.end,
            "text": p.text, "note": p.note}


def _prov_from_dict(d: Dict[str, Any] | None) -> Provenance | None:
    if d is None:
        return None
    return Provenance(ProvenanceKind(d["kind"]), int(d["start"]), int(d["end"]),
                      d.get("text", ""), d.get("note", ""))


def _fact_to_dict(f: Fact) -> Dict[str, Any]:
    return {"name": f.name, "value": format_number(f.value), "unit": f.unit,
            "entity": f.entity, "attribute": f.attribute,
            "provenance": _prov_to_dict(f.provenance)}


def _fact_from_dict(d: Dict[str, Any]) -> Fact:
    return Fact(name=d["name"], value=parse_number(d["value"]), unit=d.get("unit"),
                entity=d.get("entity"), attribute=d.get("attribute"),
                provenance=_prov_from_dict(d.get("provenance")))


def _literal_to_dict(item: RelationLiteral) -> Dict[str, Any]:
    return {
        "value": format_number(item.value),
        "provenance": _prov_to_dict(item.provenance),
    }


def _literal_from_dict(d: Dict[str, Any]) -> RelationLiteral:
    provenance = _prov_from_dict(d.get("provenance"))
    if provenance is None:
        raise ValueError("relation literal provenance cannot be null")
    return RelationLiteral(parse_number(d["value"]), provenance)


def record_to_dict(rec: IRRecord) -> Dict[str, Any]:
    return {
        "problem_id": rec.problem_id,
        "natural_question": rec.natural_question,
        "facts": [_fact_to_dict(f) for f in rec.facts],
        "relations": [
            {
                "target": r.target,
                "expression": r.expression,
                "literal_provenance": [
                    _literal_to_dict(item) for item in r.literal_provenance
                ],
            }
            for r in rec.relations
        ],
        "query": rec.query,
        "proof_steps": list(rec.proof_steps),
        "answer": rec.answer,
    }


def record_from_dict(d: Dict[str, Any]) -> IRRecord:
    return IRRecord(
        problem_id=d["problem_id"],
        natural_question=d["natural_question"],
        facts=tuple(_fact_from_dict(f) for f in d["facts"]),
        relations=tuple(
            Relation(
                r["target"],
                r["expression"],
                tuple(
                    _literal_from_dict(item)
                    for item in r.get("literal_provenance", ())
                ),
            )
            for r in d["relations"]
        ),
        query=d["query"],
        proof_steps=tuple(d["proof_steps"]),
        answer=d["answer"],
    )
