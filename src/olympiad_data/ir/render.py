"""Canonical trace renderer + parser for the typed semantic IR.

The rendered trace is the PLAN.md contract (semantic IR header, then the
existing bare-arithmetic compute tail)::

    given: april_clips = 48 clips
    derive: may_clips := april_clips ÷ 2
    derive: total_clips := april_clips + may_clips
    goal: total_clips
    48 ÷ 2 = 24
    48 + 24 = 72
    answer: 72

Line grammar (strict order: given* derive* goal compute* answer)::

    given:  NAME = NUMBER [UNIT]
    derive: NAME := EXPR
    goal:   NAME
    EXPR = NUMBER          # bare compute line (proof step)
    answer: NUMBER

:func:`render_prefix` emits the partial prefixes for the oracle-prefix
evaluator ladder (question-only / +facts / +relations / +first-step).

``parse_trace`` recovers the renderable projection of the IR — facts come
back without entity/attribute/provenance because the trace intentionally
omits source-side metadata (see ``IRRecord.semantic_signature``).
"""

from __future__ import annotations

import re
from enum import Enum

from olympiad_data.ir.expr import IRSyntaxError, canonicalize_expression
from olympiad_data.ir.schema import Fact, IRRecord, IRSchemaError, Relation
from olympiad_data.ir.values import IRValueError, format_number, parse_number

__all__ = [
    "IRParseError",
    "OraclePrefixLevel",
    "render_given_line",
    "render_derive_line",
    "render_trace",
    "render_prefix",
    "parse_trace",
]


class IRParseError(ValueError):
    """Raised when a rendered trace cannot be parsed back into an IR."""


class OraclePrefixLevel(Enum):
    """Prefix ladder for the oracle-prefix evaluator (PLAN.md gate 2)."""

    QUESTION_ONLY = "question_only"  # empty trace prefix
    FACTS = "facts"  # given lines
    FACTS_RELATIONS = "facts_relations"  # + derive lines + goal
    FIRST_STEP = "first_step"  # + first compute line
    FULL = "full"  # everything incl. answer


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------


def render_given_line(fact: Fact) -> str:
    unit = f" {fact.unit}" if fact.unit else ""
    return f"given: {fact.name} = {format_number(fact.value)}{unit}"


def render_derive_line(relation: Relation) -> str:
    return f"derive: {relation.target} := {relation.expression}"


def _lines(record: IRRecord) -> list[str]:
    lines = [render_given_line(fact) for fact in record.facts]
    lines.extend(render_derive_line(rel) for rel in record.relations)
    lines.append(f"goal: {record.query}")
    lines.extend(record.proof_steps)
    lines.append(f"answer: {record.answer}")
    return lines


def render_trace(record: IRRecord) -> str:
    """Full canonical trace: IR header + compute tail + answer."""

    return "\n".join(_lines(record))


def render_prefix(record: IRRecord, level: OraclePrefixLevel) -> str:
    """The trace prefix for one rung of the oracle-prefix ladder.

    Returns only the trace portion; the evaluator prepends the natural
    question and scratchpad-open token itself.
    """

    if level is OraclePrefixLevel.QUESTION_ONLY:
        return ""
    if level is OraclePrefixLevel.FULL:
        return render_trace(record)
    lines = [render_given_line(fact) for fact in record.facts]
    if level is OraclePrefixLevel.FACTS:
        return "\n".join(lines)
    lines.extend(render_derive_line(rel) for rel in record.relations)
    lines.append(f"goal: {record.query}")
    if level is OraclePrefixLevel.FACTS_RELATIONS:
        return "\n".join(lines)
    if level is OraclePrefixLevel.FIRST_STEP:
        if record.proof_steps:
            lines.append(record.proof_steps[0])
        return "\n".join(lines)
    raise ValueError(f"unknown prefix level {level!r}")  # pragma: no cover


# --------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------

_GIVEN_RE = re.compile(
    r"given:\s*(?P<name>[a-z][a-z0-9_]*)\s*=\s*"
    r"(?P<value>[-−]?[\d][\d,]*(?:\.\d+)?(?:/\d+)?)"
    r"(?:\s+(?P<unit>\S.*?))?\s*\Z"
)
_DERIVE_RE = re.compile(
    r"derive:\s*(?P<target>[a-z][a-z0-9_]*)\s*:=\s*(?P<expr>\S.*?)\s*\Z"
)
_GOAL_RE = re.compile(r"goal:\s*(?P<name>[a-z][a-z0-9_]*)\s*\Z")
_ANSWER_RE = re.compile(r"answer:\s*(?P<value>\S.*?)\s*\Z")
_COMPUTE_RE = re.compile(r"(?P<expr>\S.*?)\s*=\s*(?P<value>[-−]?[\d.,/]+)\s*\Z")

_SECTION_ORDER = ("given", "derive", "goal", "compute", "answer")


def parse_trace(
    text: str,
    *,
    problem_id: str = "parsed",
    natural_question: str = "",
) -> IRRecord:
    """Parse a rendered trace back into an :class:`IRRecord`.

    Strict: unknown lines or out-of-order sections raise
    :class:`IRParseError`. The result carries no fact provenance (the trace
    does not encode it), so a parsed record passes the round-trip validator
    but not the grounding validator on its own.
    """

    facts: list[Fact] = []
    relations: list[Relation] = []
    query: str | None = None
    proof_steps: list[str] = []
    answer: str | None = None
    section = 0  # index into _SECTION_ORDER

    def enter(name: str, line: str) -> None:
        nonlocal section
        target = _SECTION_ORDER.index(name)
        if target < section:
            raise IRParseError(
                f"{name} line out of order (in {_SECTION_ORDER[section]} "
                f"section): {line!r}"
            )
        section = target

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("given:"):
            match = _GIVEN_RE.match(line)
            if match is None:
                raise IRParseError(f"malformed given line: {line!r}")
            enter("given", line)
            try:
                facts.append(
                    Fact(
                        name=match.group("name"),
                        value=parse_number(match.group("value")),
                        unit=match.group("unit"),
                    )
                )
            except (IRValueError, IRSchemaError) as exc:
                raise IRParseError(f"bad given line {line!r}: {exc}") from exc
        elif line.startswith("derive:"):
            match = _DERIVE_RE.match(line)
            if match is None:
                raise IRParseError(f"malformed derive line: {line!r}")
            enter("derive", line)
            try:
                relations.append(
                    Relation(
                        target=match.group("target"),
                        expression=match.group("expr"),
                    )
                )
            except IRSchemaError as exc:
                raise IRParseError(f"bad derive line {line!r}: {exc}") from exc
        elif line.startswith("goal:"):
            match = _GOAL_RE.match(line)
            if match is None:
                raise IRParseError(f"malformed goal line: {line!r}")
            if query is not None:
                raise IRParseError(f"duplicate goal line: {line!r}")
            enter("goal", line)
            query = match.group("name")
        elif line.startswith("answer:"):
            match = _ANSWER_RE.match(line)
            if match is None:
                raise IRParseError(f"malformed answer line: {line!r}")
            if answer is not None:
                raise IRParseError(f"duplicate answer line: {line!r}")
            enter("answer", line)
            answer = match.group("value")
        else:
            match = _COMPUTE_RE.match(line)
            if match is None:
                raise IRParseError(f"unrecognized trace line: {line!r}")
            enter("compute", line)
            try:
                canonical = canonicalize_expression(match.group("expr"))
                value = format_number(parse_number(match.group("value")))
            except (IRSyntaxError, IRValueError) as exc:
                raise IRParseError(
                    f"bad compute line {line!r}: {exc}"
                ) from exc
            proof_steps.append(f"{canonical} = {value}")

    if query is None:
        raise IRParseError("trace has no goal line")
    if answer is None:
        raise IRParseError("trace has no answer line")
    try:
        return IRRecord(
            problem_id=problem_id,
            natural_question=natural_question,
            facts=tuple(facts),
            relations=tuple(relations),
            query=query,
            proof_steps=tuple(proof_steps),
            answer=answer,
        )
    except IRSchemaError as exc:
        raise IRParseError(str(exc)) from exc
