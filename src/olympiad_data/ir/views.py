"""Paired training views over a certified IRRecord (PLAN.md "Data production").

Five synchronized views are rendered from ONE certified record; no view contains
math that is not already in the record (the executor is the only computer):

    1. NATURAL      natural question -> semantic-IR trace -> answer
    2. NATURAL_ALT  alternate natural surface -> the IDENTICAL IR/proof
    3. EXPLANATION  concise natural explanation derived only from the certified
                    proof (facts + executed relation values), -> answer
    4. FORMAL       formal question (the semantic-IR header itself) ->
                    canonical compute tail -> answer (compute replay)
    5. DIRECT       direct-answer view: question -> answer, no reasoning

Views 1/2/4 keep the scratch region (`<|S|>`...`<|/S|>`) canonical-DSL only,
per the Natural-Language-vs-Trace-DSL rule. View 3 renders its explanation as
plain text OUTSIDE the scratch markers so NL prose never pollutes the trace
distribution the free-run evaluator prompts into. View 5 has no scratch
section at all (teaches answering when no trace is requested).

The doc text format mirrors ``ProblemFormatter._format_structured`` exactly
(structure tokens from :class:`~olympiad_data.core.tokens.TokenConfig`); a
format-identity test in ``tests/ir/test_views.py`` locks the two together.

With a bound think_boxed ``record_format`` (``core.record_format``) every view
renders through ``RecordFormat.render_dsl`` instead: the trace lines in
``<think>`` without numbering, the answer in ``\\boxed{}``, the base EOS. The
answer-only views (EXPLANATION, DIRECT and the control projection) are DSL
records with an empty trace, ``<think>\\n</think>``, so every record of a
think_boxed run has one grammar. Tag mode (the default) is unchanged.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from olympiad_data.core.record_format import RecordFormat
from olympiad_data.core.tokens import TokenConfig
from olympiad_data.ir.executor import IRExecutionError, execute_record
from olympiad_data.ir.render import (
    render_derive_line,
    render_given_line,
    render_trace,
)
from olympiad_data.ir.schema import IRRecord
from olympiad_data.ir.values import format_number

__all__ = [
    "ViewKind",
    "ViewDoc",
    "render_answer_only_views",
    "render_explanation",
    "render_formal_question",
    "render_view",
    "render_views",
]

_TOKENS = TokenConfig()


class ViewKind(str, Enum):
    NATURAL = "natural"
    NATURAL_ALT = "natural_alt"
    EXPLANATION = "explanation"
    FORMAL = "formal"
    DIRECT = "direct"


@dataclass(frozen=True, slots=True)
class ViewDoc:
    """One rendered training document for one view of one record."""

    view: ViewKind
    problem_id: str
    question: str
    text: str
    answer: str


# --------------------------------------------------------------------------
# Assembly helpers (format-identical to ProblemFormatter, structured mode)
# --------------------------------------------------------------------------


def _structured(
    question: str, steps: list[str], answer: str, record_format: RecordFormat | None = None
) -> str:
    if record_format is not None:
        return record_format.render_dsl(question, steps, answer).text
    if len(steps) > _TOKENS.max_steps:
        raise ValueError(
            f"{len(steps)} trace lines exceed max_steps={_TOKENS.max_steps}"
        )
    parts: list[str] = [question, "\n", _TOKENS.scratch_start, "\n"]
    for i, step in enumerate(steps):
        parts.append(f"{_TOKENS.get_step_token(i)} {step}\n")
    parts.extend(
        (
            _TOKENS.scratch_end,
            "\n",
            _TOKENS.answer_start,
            "\n",
            answer,
            "\n",
            _TOKENS.answer_end,
        )
    )
    return "".join(parts)


def _answer_only(question_block: str, answer: str, record_format: RecordFormat | None = None) -> str:
    if record_format is not None:
        return record_format.render_dsl(question_block, [], answer).text
    return (
        f"{question_block}\n{_TOKENS.answer_start}\n{answer}\n"
        f"{_TOKENS.answer_end}"
    )


def _display(name: str) -> str:
    """Identifier -> readable prose token (identifiers are [a-z0-9_] only)."""

    return name.replace("_", " ")


# --------------------------------------------------------------------------
# View renderers
# --------------------------------------------------------------------------


def render_explanation(record: IRRecord) -> str:
    """Concise NL explanation generated ONLY from the certified proof.

    Every number comes from the record's facts or the executor's env; nothing
    is re-derived here.
    """

    result = execute_record(record)
    if not result.ok:
        raise IRExecutionError(
            f"{record.problem_id}: cannot explain an unexecutable record: "
            f"{result.error}"
        )
    sentences: list[str] = []
    for fact in record.facts:
        unit = f" {fact.unit}" if fact.unit else ""
        sentences.append(
            f"{_display(fact.name)} is {format_number(fact.value)}{unit}."
        )
    for step in result.steps:
        sentences.append(
            f"{_display(step.target)} is {_display(step.expression)} "
            f"= {format_number(step.value)}."
        )
    sentences.append(f"So the answer is {record.answer}.")
    return " ".join(sentences)


def render_formal_question(record: IRRecord) -> str:
    """The semantic-IR header (given/derive/goal) as a formal question."""

    lines = [render_given_line(f) for f in record.facts]
    lines.extend(render_derive_line(r) for r in record.relations)
    lines.append(f"goal: {record.query}")
    return "\n".join(lines)


def render_view(
    record: IRRecord,
    kind: ViewKind,
    *,
    alt_record: IRRecord | None = None,
    record_format: RecordFormat | None = None,
) -> ViewDoc:
    """Render one view. ``NATURAL_ALT`` requires ``alt_record`` — a certified
    record with the identical semantic signature but a different question
    surface (the caller certifies both; this renderer only checks identity).
    ``record_format``: a bound think_boxed format, or None for the tag record.
    """

    if kind is ViewKind.NATURAL_ALT:
        if alt_record is None:
            raise ValueError("NATURAL_ALT requires alt_record")
        if alt_record.semantic_signature() != record.semantic_signature():
            raise ValueError(
                f"{record.problem_id}: alt surface is not the identical IR "
                "(semantic signatures differ)"
            )
        doc = render_view(alt_record, ViewKind.NATURAL, record_format=record_format)
        return ViewDoc(
            view=ViewKind.NATURAL_ALT,
            problem_id=record.problem_id,
            question=doc.question,
            text=doc.text,
            answer=doc.answer,
        )

    if kind is ViewKind.NATURAL:
        steps = render_trace(record).splitlines()
        return ViewDoc(
            view=kind,
            problem_id=record.problem_id,
            question=record.natural_question,
            text=_structured(record.natural_question, steps, record.answer, record_format),
            answer=record.answer,
        )

    if kind is ViewKind.EXPLANATION:
        explanation = render_explanation(record)
        text = _answer_only(
            f"{record.natural_question}\n{explanation}", record.answer, record_format
        )
        return ViewDoc(
            view=kind,
            problem_id=record.problem_id,
            question=record.natural_question,
            text=text,
            answer=record.answer,
        )

    if kind is ViewKind.FORMAL:
        formal_q = render_formal_question(record)
        steps = list(record.proof_steps) + [f"answer: {record.answer}"]
        return ViewDoc(
            view=kind,
            problem_id=record.problem_id,
            question=formal_q,
            text=_structured(formal_q, steps, record.answer, record_format),
            answer=record.answer,
        )

    if kind is ViewKind.DIRECT:
        return ViewDoc(
            view=kind,
            problem_id=record.problem_id,
            question=record.natural_question,
            text=_answer_only(record.natural_question, record.answer, record_format),
            answer=record.answer,
        )

    raise ValueError(f"unknown view kind {kind!r}")  # pragma: no cover


def render_views(
    record: IRRecord,
    *,
    alt_record: IRRecord | None = None,
    record_format: RecordFormat | None = None,
) -> tuple[ViewDoc, ...]:
    """All available views for a record (NATURAL_ALT only with alt_record)."""

    fmt = {"record_format": record_format}
    docs = [render_view(record, ViewKind.NATURAL, **fmt)]
    if alt_record is not None:
        docs.append(
            render_view(record, ViewKind.NATURAL_ALT, alt_record=alt_record, **fmt)
        )
    docs.append(render_view(record, ViewKind.EXPLANATION, **fmt))
    docs.append(render_view(record, ViewKind.FORMAL, **fmt))
    docs.append(render_view(record, ViewKind.DIRECT, **fmt))
    return tuple(docs)


def render_answer_only_views(
    record: IRRecord,
    *,
    alt_record: IRRecord | None = None,
    record_format: RecordFormat | None = None,
) -> tuple[ViewDoc, ...]:
    """The matched answer-only CONTROL projection (trace-uplift shadow arm):
    the same question surfaces (natural, alternate, formal) with the same
    answers, and NO reasoning tokens anywhere."""

    if alt_record is not None and (
        alt_record.semantic_signature() != record.semantic_signature()
    ):
        raise ValueError(
            f"{record.problem_id}: alt surface is not the identical IR"
        )
    docs = [render_view(record, ViewKind.DIRECT, record_format=record_format)]
    if alt_record is not None:
        alt_doc = render_view(alt_record, ViewKind.DIRECT, record_format=record_format)
        docs.append(
            ViewDoc(
                view=ViewKind.DIRECT,
                problem_id=record.problem_id,
                question=alt_doc.question,
                text=alt_doc.text,
                answer=alt_doc.answer,
            )
        )
    formal_q = render_formal_question(record)
    docs.append(
        ViewDoc(
            view=ViewKind.DIRECT,
            problem_id=record.problem_id,
            question=formal_q,
            text=_answer_only(formal_q, record.answer, record_format),
            answer=record.answer,
        )
    )
    return tuple(docs)
