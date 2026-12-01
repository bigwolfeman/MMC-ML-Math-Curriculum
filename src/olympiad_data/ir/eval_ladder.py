"""Pure prompt construction and scoring for the semantic-IR oracle ladder.

Two record formats. The default is the tag record: the prompt ends after
``<|S|>`` and the numbered known trace prefix, the answer is read from
``<|A|>...<|/A|>``. With a bound think_boxed ``record_format``
(``core.record_format``) the prompt is ``RecordFormat.dsl_prompt`` (question,
``<think>``, the known prefix without numbering), the generated trace is the
text before ``</think>`` and the answer is the last balanced ``\\boxed{}``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from olympiad_data.core.record_format import RecordFormat
from olympiad_data.core.tokens import TokenConfig
from olympiad_data.ir.executor import execute_record
from olympiad_data.ir.render import (
    IRParseError,
    OraclePrefixLevel,
    parse_trace,
    render_prefix,
)
from olympiad_data.ir.schema import IRRecord
from olympiad_data.ir.split import dag_shape_key
from olympiad_data.ir.views import render_formal_question
from olympiad_data.ir.validators import (
    validate_defined_before_use,
    validate_execution,
    validate_no_dead_steps,
)
from olympiad_data.training.grading import extract_answer_from_boxed, extract_answer_from_tags

__all__ = [
    "LADDER_LANES",
    "LadderItem",
    "build_ladder_item",
    "score_ladder_outputs",
]

LADDER_LANES = (
    "natural_question",
    "natural_facts",
    "natural_facts_relations",
    "natural_first_step",
    "formal_program",
)

_LEVELS = {
    "natural_question": OraclePrefixLevel.QUESTION_ONLY,
    "natural_facts": OraclePrefixLevel.FACTS,
    "natural_facts_relations": OraclePrefixLevel.FACTS_RELATIONS,
    "natural_first_step": OraclePrefixLevel.FIRST_STEP,
}
_STEP_TOKEN = re.compile(r"<\|\d\|>\s*")
_TOKENS = TokenConfig()


@dataclass(frozen=True, slots=True)
class LadderItem:
    problem_id: str
    lane: str
    prompt: str
    answer: str
    record: IRRecord
    known_trace_prefix: str
    seen_dag: bool


def _numbered_prefix(prefix: str) -> str:
    if not prefix:
        return ""
    return "".join(
        f"{_TOKENS.get_step_token(index)} {line}\n"
        for index, line in enumerate(prefix.splitlines())
    )


def build_ladder_item(
    record: IRRecord,
    lane: str,
    *,
    seen_dag: bool,
    record_format: RecordFormat | None = None,
) -> LadderItem:
    if lane not in LADDER_LANES:
        raise ValueError(f"unknown ladder lane {lane!r}")
    if lane == "formal_program":
        question = render_formal_question(record)
        known = ""
    else:
        question = record.natural_question
        known = render_prefix(record, _LEVELS[lane])
    if record_format is not None:
        prompt = record_format.dsl_prompt(question, known.splitlines())
    else:
        prompt = (
            f"{question}\n{_TOKENS.scratch_start}\n"
            f"{_numbered_prefix(known)}"
        )
    return LadderItem(
        problem_id=record.problem_id,
        lane=lane,
        prompt=prompt,
        answer=record.answer,
        record=record,
        known_trace_prefix=known,
        seen_dag=seen_dag,
    )


def _generated_trace(text: str, record_format: RecordFormat | None = None) -> str:
    if record_format is not None:
        scratch = text.split(record_format.think_close, 1)[0]
        return scratch.split(record_format.answer_open, 1)[0].strip()
    scratch = text.split(_TOKENS.scratch_end, 1)[0]
    scratch = scratch.split(_TOKENS.answer_start, 1)[0]
    return _STEP_TOKEN.sub("", scratch).strip()


def _score_one(item: LadderItem, generated: str, record_format: RecordFormat | None = None) -> dict:
    if record_format is not None:
        extracted = extract_answer_from_boxed(generated, record_format.answer_open)
    else:
        extracted = extract_answer_from_tags(generated)
    answer_correct = (
        extracted is not None
        and extracted.strip() == item.answer.strip()
        and bool(item.answer.strip())
    )
    parsed = None
    parse_error = None
    if item.lane != "formal_program":
        suffix = _generated_trace(generated, record_format)
        trace = "\n".join(
            part for part in (item.known_trace_prefix, suffix) if part
        )
        try:
            parsed = parse_trace(
                trace,
                problem_id=item.problem_id,
                natural_question=item.record.natural_question,
            )
        except IRParseError as exc:
            parse_error = str(exc)
    dag_match = (
        parsed is not None
        and dag_shape_key(parsed) == dag_shape_key(item.record)
    )
    dag_executable = False
    trace_program_valid = False
    if parsed is not None:
        dag_executable = execute_record(parsed).ok
        trace_program_valid = all(
            check.passed
            for check in (
                validate_defined_before_use(parsed),
                validate_execution(parsed),
                validate_no_dead_steps(parsed),
            )
        )
    return {
        "problem_id": item.problem_id,
        "lane": item.lane,
        "seen_dag": item.seen_dag,
        "gold": item.answer,
        "extracted": extracted,
        "answer_correct": answer_correct,
        "trace_parseable": parsed is not None,
        "dag_match": dag_match,
        "dag_executable": dag_executable,
        "trace_program_valid": trace_program_valid,
        "parse_error": parse_error,
        "prompt": item.prompt,
        "generated": generated,
    }


def _aggregate(rows: list[dict], *, structural: bool) -> dict:
    count = len(rows)
    if not count:
        return {
            "count": 0,
            "answer_em": None,
            "answerable_rate": None,
            "trace_parse_rate": None,
            "dag_match_rate": None,
            "dag_executable_rate": None,
            "trace_program_valid_rate": None,
        }
    return {
        "count": count,
        "answer_em": sum(row["answer_correct"] for row in rows) / count,
        "answerable_rate": sum(row["extracted"] is not None for row in rows) / count,
        "trace_parse_rate": (
            sum(row["trace_parseable"] for row in rows) / count
            if structural else None
        ),
        "dag_match_rate": (
            sum(row["dag_match"] for row in rows) / count
            if structural else None
        ),
        "dag_executable_rate": (
            sum(row["dag_executable"] for row in rows) / count
            if structural else None
        ),
        "trace_program_valid_rate": (
            sum(row["trace_program_valid"] for row in rows) / count
            if structural else None
        ),
    }


def score_ladder_outputs(
    items: list[LadderItem],
    generated_texts: list[str],
    record_format: RecordFormat | None = None,
) -> tuple[dict, list[dict]]:
    if len(items) != len(generated_texts):
        raise ValueError(
            f"item/output count mismatch: {len(items)} != {len(generated_texts)}"
        )
    rows = [
        _score_one(item, generated, record_format)
        for item, generated in zip(items, generated_texts)
    ]
    metrics: dict[str, dict] = {}
    for lane in LADDER_LANES:
        lane_rows = [row for row in rows if row["lane"] == lane]
        structural = lane != "formal_program"
        metrics[lane] = {
            "all": _aggregate(lane_rows, structural=structural),
            "seen_dag": _aggregate(
                [row for row in lane_rows if row["seen_dag"]],
                structural=structural,
            ),
            "unseen_dag": _aggregate(
                [row for row in lane_rows if not row["seen_dag"]],
                structural=structural,
            ),
        }
    return metrics, rows
