"""Typed semantic IR schema (PLAN.md "Training record contract").

An :class:`IRRecord` is the structured source record every paired reasoning
example must have, independent of any renderer::

    problem_id
    natural_question
    facts[]          # typed: entity, attribute, value, unit, provenance
    relations[]      # target := executable expression over prior names
    query            # one relation target
    proof_steps[]    # canonical numeric compute lines, one per relation
    answer           # canonical numeric literal

Construction is fail-fast on *syntax* (bad identifiers, unparseable
expressions/values, malformed provenance). All *semantic* certification
(DAG executes, grounding, dead steps, perturbation, round-trip) lives in
:mod:`olympiad_data.ir.validators` and is fail-closed but non-throwing.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from enum import Enum
from fractions import Fraction

from olympiad_data.ir.expr import (
    IDENT_RE,
    IRSyntaxError,
    canonicalize_expression,
    literal_values,
    parse_expression,
)
from olympiad_data.ir.values import IRValueError, format_number, parse_number

__all__ = [
    "IRSchemaError",
    "ProvenanceKind",
    "Provenance",
    "Fact",
    "RelationLiteral",
    "Relation",
    "IRRecord",
]


class IRSchemaError(ValueError):
    """Raised when an IR component is structurally malformed."""


class ProvenanceKind(str, Enum):
    """Where a fact or relation literal obtains its semantic value."""

    QUESTION_SPAN = "question_span"
    LEXICAL_CONSTANT = "lexical_constant"
    UNIT_CONVERSION = "unit_conversion"
    WORLD_CONSTANT = "world_constant"


@dataclass(frozen=True, slots=True)
class Provenance:
    """Grounding evidence for a fact.

    QUESTION_SPAN: ``natural_question[start:end] == text`` and the span text
    contains a number equal to the fact value (checked by the grounding
    validator, not here).
    LEXICAL_CONSTANT: a non-numeric question span such as ``half`` or
    ``triples``; ``note`` identifies the semantic reading.
    UNIT_CONVERSION/WORLD_CONSTANT: allowlisted background knowledge;
    ``note`` identifies the exact constant contract.
    """

    kind: ProvenanceKind
    start: int = -1
    end: int = -1
    text: str = ""
    note: str = ""

    def __post_init__(self) -> None:
        if self.kind in {
            ProvenanceKind.QUESTION_SPAN,
            ProvenanceKind.LEXICAL_CONSTANT,
        }:
            if not (0 <= self.start < self.end):
                raise IRSchemaError(
                    f"question_span provenance needs 0 <= start < end, "
                    f"got [{self.start}, {self.end})"
                )
            if not self.text:
                raise IRSchemaError("question_span provenance needs span text")
            if (
                self.kind is ProvenanceKind.LEXICAL_CONSTANT
                and not self.note
            ):
                raise IRSchemaError(
                    "lexical_constant provenance needs a semantic note"
                )
        elif self.kind in {
            ProvenanceKind.UNIT_CONVERSION,
            ProvenanceKind.WORLD_CONSTANT,
        }:
            if not self.note:
                raise IRSchemaError(
                    f"{self.kind.value} provenance needs a note"
                )
        else:  # pragma: no cover - enum is closed
            raise IRSchemaError(f"unknown provenance kind {self.kind!r}")


def _validate_name(name: str, what: str) -> None:
    if IDENT_RE.match(name) is None:
        raise IRSchemaError(
            f"invalid {what} name {name!r} (must match [a-z][a-z0-9_]*)"
        )


def _coerce_value(value: Fraction | int | str) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str):
        try:
            return parse_number(value)
        except IRValueError as exc:
            raise IRSchemaError(str(exc)) from exc
    raise IRSchemaError(
        f"fact value must be Fraction/int/canonical string, got "
        f"{type(value).__name__} (floats are rejected: IR arithmetic is exact)"
    )


@dataclass(frozen=True, slots=True)
class Fact:
    """A typed input binding: name = value [unit].

    ``entity``/``attribute``/``provenance`` are source-side metadata; they do
    NOT appear in the rendered trace, so :func:`olympiad_data.ir.render
    .parse_trace` recovers facts with those fields empty. ``provenance`` is
    required for certification of every non-world-constant fact.
    """

    name: str
    value: Fraction
    unit: str | None = None
    entity: str | None = None
    attribute: str | None = None
    provenance: Provenance | None = None

    def __post_init__(self) -> None:
        _validate_name(self.name, "fact")
        object.__setattr__(self, "value", _coerce_value(self.value))
        if self.unit is not None and (not self.unit or "\n" in self.unit):
            raise IRSchemaError(f"invalid unit {self.unit!r}")

    @property
    def value_text(self) -> str:
        return format_number(self.value)


@dataclass(frozen=True, slots=True)
class RelationLiteral:
    """One numeric leaf in a relation expression, with semantic evidence.

    Bindings are stored in :func:`literal_values` order.  A literal is not
    certified merely because it makes the arithmetic execute; it must be
    recoverable from the question or from an allowlisted constant contract.
    """

    value: Fraction
    provenance: Provenance

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", _coerce_value(self.value))


@dataclass(frozen=True, slots=True)
class Relation:
    """target := executable expression over facts and prior relation targets.

    The expression is canonicalized at construction (parsed by the safe
    expression parser and re-rendered), so equality/hashing are over the
    canonical form and syntax errors surface immediately.
    """

    target: str
    expression: str
    literal_provenance: tuple[RelationLiteral, ...] = field(default=())

    def __post_init__(self) -> None:
        _validate_name(self.target, "relation target")
        try:
            canonical = canonicalize_expression(self.expression)
        except IRSyntaxError as exc:
            raise IRSchemaError(
                f"relation {self.target!r}: {exc}"
            ) from exc
        object.__setattr__(self, "expression", canonical)
        object.__setattr__(
            self, "literal_provenance", tuple(self.literal_provenance)
        )
        bindings = tuple(item.value for item in self.literal_provenance)
        if bindings:
            leaves = literal_values(parse_expression(canonical))
            if bindings != leaves:
                raise IRSchemaError(
                    f"relation {self.target!r}: literal provenance values "
                    f"{bindings!r} do not match expression leaves {leaves!r}"
                )


@dataclass(frozen=True, slots=True)
class IRRecord:
    """One certified-source reasoning record (see module docstring)."""

    problem_id: str
    natural_question: str
    facts: tuple[Fact, ...]
    relations: tuple[Relation, ...]
    query: str
    proof_steps: tuple[str, ...] = field(default=())
    answer: str = ""

    def __post_init__(self) -> None:
        if not self.problem_id:
            raise IRSchemaError("problem_id must be non-empty")
        object.__setattr__(self, "facts", tuple(self.facts))
        object.__setattr__(self, "relations", tuple(self.relations))
        object.__setattr__(
            self, "proof_steps", tuple(str(s).strip() for s in self.proof_steps)
        )
        _validate_name(self.query, "query")
        if not self.answer:
            raise IRSchemaError("answer must be non-empty")

    # -- structural helpers -------------------------------------------------

    def fact_names(self) -> tuple[str, ...]:
        return tuple(fact.name for fact in self.facts)

    def relation_targets(self) -> tuple[str, ...]:
        return tuple(rel.target for rel in self.relations)

    def semantic_signature(
        self,
    ) -> tuple[
        tuple[tuple[str, Fraction, str | None], ...],
        tuple[tuple[str, str], ...],
        str,
        tuple[str, ...],
        str,
    ]:
        """The renderable projection of the record.

        This is the equality domain of the render -> parse round-trip:
        entity/attribute/provenance are source-side metadata that the
        rendered trace intentionally omits.
        """

        return (
            tuple((f.name, f.value, f.unit) for f in self.facts),
            tuple((r.target, r.expression) for r in self.relations),
            self.query,
            self.proof_steps,
            self.answer,
        )

    def with_fact_value(self, name: str, value: Fraction) -> "IRRecord":
        """A copy with one fact's value replaced (perturbation validator).

        proof_steps are NOT rewritten; the executor recomputes numeric lines
        from the relation DAG, which is the point of the perturbation check.
        """

        if name not in self.fact_names():
            raise IRSchemaError(f"no fact named {name!r}")
        facts = tuple(
            replace(f, value=value) if f.name == name else f for f in self.facts
        )
        return replace(self, facts=facts)
