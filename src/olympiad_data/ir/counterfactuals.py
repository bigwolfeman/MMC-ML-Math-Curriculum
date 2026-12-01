"""Source-grounded value counterfactuals for certified typed-IR records."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from typing import Iterable

from olympiad_data.ir.executor import derive_proof_steps, execute_record
from olympiad_data.ir.schema import (
    Fact,
    IRRecord,
    Provenance,
    ProvenanceKind,
    Relation,
    RelationLiteral,
)


def _reanchor(question: str, provenance: Provenance) -> Provenance:
    if provenance.kind not in {
        ProvenanceKind.QUESTION_SPAN,
        ProvenanceKind.LEXICAL_CONSTANT,
    }:
        return provenance
    start = question.find(provenance.text)
    if start < 0:
        raise ValueError(
            f"cannot reanchor required span {provenance.text!r} in counterfactual question"
        )
    return replace(provenance, start=start, end=start + len(provenance.text))


def _reanchor_record(record: IRRecord) -> IRRecord:
    question = record.natural_question
    facts = tuple(
        replace(
            fact,
            provenance=(
                _reanchor(question, fact.provenance)
                if fact.provenance is not None
                else None
            ),
        )
        for fact in record.facts
    )
    relations = tuple(
        replace(
            relation,
            literal_provenance=tuple(
                replace(item, provenance=_reanchor(question, item.provenance))
                for item in relation.literal_provenance
            ),
        )
        for relation in record.relations
    )
    return replace(record, facts=facts, relations=relations)


def with_natural_question(record: IRRecord, question: str, *, problem_id: str) -> IRRecord:
    """Attach a new surface and reanchor every explicit provenance span."""
    return _reanchor_record(
        replace(record, natural_question=question.strip(), problem_id=problem_id)
    )


def value_counterfactual(
    record: IRRecord,
    *,
    fact_index: int,
    new_value: int,
    variant_id: str,
) -> IRRecord:
    """Change one explicitly grounded integer fact and recompute the proof/answer."""
    fact = record.facts[fact_index]
    provenance = fact.provenance
    if provenance is None or provenance.kind is not ProvenanceKind.QUESTION_SPAN:
        raise ValueError("counterfactual fact must have question-span provenance")
    if fact.value.denominator != 1 or new_value < 1:
        raise ValueError("counterfactual values must be positive integers")
    if Fraction(new_value) == fact.value:
        raise ValueError("counterfactual value must differ from the source")

    replacement = str(new_value)
    question = (
        record.natural_question[: provenance.start]
        + replacement
        + record.natural_question[provenance.end :]
    )
    changed_provenance = replace(
        provenance,
        start=provenance.start,
        end=provenance.start + len(replacement),
        text=replacement,
    )
    facts = list(record.facts)
    facts[fact_index] = replace(
        fact, value=Fraction(new_value), provenance=changed_provenance
    )
    candidate = replace(
        record,
        problem_id=f"{record.problem_id}/cf/{variant_id}",
        natural_question=question,
        facts=tuple(facts),
    )
    candidate = _reanchor_record(candidate)
    result = execute_record(candidate)
    if not result.ok or result.answer_text is None:
        raise ValueError(f"counterfactual is not executable: {result.error}")
    return replace(
        candidate,
        proof_steps=derive_proof_steps(candidate),
        answer=result.answer_text,
    )


def generate_value_counterfactuals(
    record: IRRecord, *, variants: int = 6
) -> tuple[IRRecord, ...]:
    """Generate deterministic certified candidates across grounded integer facts."""
    relation_spans = {
        (item.provenance.start, item.provenance.end)
        for relation in record.relations
        for item in relation.literal_provenance
        if item.provenance.kind
        in {ProvenanceKind.QUESTION_SPAN, ProvenanceKind.LEXICAL_CONSTANT}
    }
    eligible = [
        index
        for index, fact in enumerate(record.facts)
        if fact.provenance is not None
        and fact.provenance.kind is ProvenanceKind.QUESTION_SPAN
        and fact.value.denominator == 1
        and fact.value > 0
        and (fact.provenance.start, fact.provenance.end) not in relation_spans
    ]
    if not eligible:
        return ()
    output = []
    for variant in range(variants):
        fact_index = eligible[variant % len(eligible)]
        old = int(record.facts[fact_index].value)
        delta = 1 + ((variant * 7 + fact_index * 3) % max(3, min(19, old + 1)))
        try:
            output.append(
                value_counterfactual(
                    record,
                    fact_index=fact_index,
                    new_value=old + delta,
                    variant_id=str(variant),
                )
            )
        except ValueError as exc:
            if "not executable" not in str(exc):
                raise
    return tuple(output)
