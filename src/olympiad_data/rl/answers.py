r"""The one answer reader of the RL stack: what a policy answered, and whether
it is the task's answer.

Every reward route that judges an answer reads it here: the ``answer_exact``
gate (routes ``final_answer_exactness``, ``retry_improvement``,
``reflection_usefulness``) and ``numeric_distance_signal`` (route
``numeric_verifier_distance``). A second reader anywhere in ``rl/`` is a
drift waiting to happen; add the case here.

What is read (``read_answer``), per record shape (``core.record_format``):

    DSL record           <think>…</think> \boxed{a}           the boxed content, in DSL notation
    Python tool record   call, <tool_response> stdout          the response, as program output
    Lean tool record     call (theorem t …), empty response    the value at the gold answer spans
                                                                of the statement (Spec 03 R-1)
    observe-then-answer  call, <tool_response> observation,    the boxed content; the response is
                         \boxed{a}                             an observation, not the answer

A ``\boxed{}`` counts as the answer of a tool record only when it starts after
the closer of the last response block, so a box printed by a program (inside
the response) is never read as the policy's answer.

Equality (``judge``) is the typed comparator, ``tool_records.comparator``,
with the reads admission uses (``admission.judge_python``): the task's answer
is the DSL answer read as a guess (``read_guess(guess_of(answer), type,
read)``); a Python response is read as program output (``read_stdout``); a
boxed answer as a guess; and the two must be ``same`` and ``same_form`` (the
L95 form rule, so ``log(3125)/log(5)`` is not the answer ``5``). The lane's
``type``/``read`` travel with the task in an ``AnswerKey``
(``AnswerKey.from_admitted_row``).

A Lean answer is a program, and only the kernel can say it holds. It needs a
``ToolObservation`` of the kernel's run: none, or one where the tool did not
run, is ``unavailable`` (never a refutation, never a pass); a program the
kernel refused, or accepted with any output, is ``tool_failed`` (Spec 03 R-1:
the response of a record is empty on success; maintainer 2026-10-05). An accepted
program is read against the gold program (``LeanGold``): the gold theorem line
and every line that holds a hole are patterns, fixed outside the holes, so the
candidate states the gold statement with the gold outcome; each hole is read
with ``comparator.lean_hole_value``, and the holes, in the lane's hole order,
must be ``same`` and ``same_form`` as the DSL answer (the relation lint L54
checks between a record's holes and its guess). A verdict or a restated claim
has no hole: the fixed text (its parting characters, ``∉`` against ``∈``) is
the answer.

``numeric_distance_signal`` reads the same value. A scalar answer that is not
equal never lands inside the route's tolerance: a value-equal answer in the
wrong form (``7`` for the decimal ``7.00``) is not applicable rather than
near, so the shaping route never pays for what the exact route refuses.
"""

from __future__ import annotations

import dataclasses
import math
import re
from dataclasses import dataclass, field
from decimal import Decimal
from fractions import Fraction
from typing import Any, Mapping, Sequence

try:
    from enum import StrEnum
except ImportError:  # pragma: no cover - python < 3.11
    from strenum import StrEnum  # type: ignore[no-redef]

from olympiad_data.core.record_format import (
    LEAN_ANSWER_RULES,
    MODE_THINK_BOXED,
    RecordFormat,
    RecordFormatConfig,
    ResponseSpanError,
    ToolCallParseError,
    find_boxed_spans,
    lean_answer_spans,
)
from olympiad_data.rl.reward_routes import NumericVerifierDistanceSignal
from olympiad_data.tool_records import comparator as C
from olympiad_data.tool_records.emit import guess_of
from olympiad_data.tool_records.family import EOS

__all__ = [
    "AnswerKey",
    "AnswerKeyError",
    "AnswerParseFailure",
    "AnswerSource",
    "Judgement",
    "JudgementStatus",
    "LeanGold",
    "PolicyAnswer",
    "ToolObservation",
    "judge",
    "numeric_distance_signal",
    "read_answer",
    "reader_format",
]


class AnswerKeyError(ValueError):
    """An admitted row the reader cannot turn into a key: an unknown tool, a
    Lean row whose spans do not hold its holes, a guess its own type does not
    read. A defect of the row, never of a policy answer."""


# ---------------------------------------------------------------- what the policy answered


class AnswerSource(StrEnum):
    BOXED = "boxed"  # a DSL record, or the final box of an observe-then-answer record
    PYTHON_RESPONSE = "python_response"  # the response block of a Python tool record
    LEAN_PROGRAM = "lean_program"  # the program of a Lean tool record (R-1)


@dataclass(frozen=True, slots=True)
class PolicyAnswer:
    """One policy answer: where it was read from and its text (the boxed
    content, the response content, or the Lean program). ``tool`` is the
    tool called (None for a DSL record); ``response`` is the record's own
    response block, also when the answer is a box after it."""

    source: AnswerSource
    text: str
    tool: str | None = None
    response: str | None = None

    def __str__(self) -> str:
        return self.text


@dataclass(frozen=True, slots=True)
class AnswerParseFailure:
    """Why a completion holds no answer. Codes (``tool_eval.PARSE_FAIL_CODES``
    names, read in the same order): ``channel_mismatch`` (no tool call and no
    box), ``no_answer`` (a call with no closed response block, or an empty
    answer), ``malformed_call`` (a call and a response not in the
    ``render_tool`` shape)."""

    code: str
    detail: str


def reader_format(config: RecordFormatConfig | None = None) -> RecordFormat:
    """The record format the reader parses with: ``config``'s strings in the
    think_boxed mode (tool records exist only there), bound to the EOS
    admission binds (``family.EOS``, the SmolLM2 base EOS). Reading never
    looks at the EOS; the binding only satisfies ``RecordFormat``."""
    config = config or RecordFormatConfig()
    if config.mode != MODE_THINK_BOXED:
        config = dataclasses.replace(config, mode=MODE_THINK_BOXED)
    return config.bind(EOS)


def read_answer(text: str, fmt: RecordFormat) -> PolicyAnswer | AnswerParseFailure:
    """The answer of a policy completion (module docstring, table)."""
    c = fmt.config
    opener = fmt.answer_open
    if c.tool_open not in text:
        box = _last_box(text, opener)
        if box is None:
            return AnswerParseFailure("channel_mismatch", f"no {c.tool_open!r} and no closed {c.answer_wrapper}")
        return box
    try:
        call = fmt.parse_tool_record(text)
    except ResponseSpanError as error:
        return AnswerParseFailure("no_answer", f"ResponseSpanError: {error}")
    except ToolCallParseError as error:
        try:
            span = fmt.response_span(text)
        except ResponseSpanError:  # pragma: no cover - parse_tool_record raised it first
            span = None
        code = "no_answer" if span is None else "malformed_call"
        return AnswerParseFailure(code, f"ToolCallParseError: {error}")
    closer = text.rfind("\n" + c.response_close) + 1 + len(c.response_close)
    box = _last_box(text, opener, after=closer)
    if isinstance(box, PolicyAnswer):
        return PolicyAnswer(AnswerSource.BOXED, box.text, tool=call.tool, response=call.response)
    if call.tool == "lean":
        return PolicyAnswer(AnswerSource.LEAN_PROGRAM, call.body, tool="lean", response=call.response)
    if not call.response.strip():
        return AnswerParseFailure("no_answer", "the response block is empty")
    return PolicyAnswer(AnswerSource.PYTHON_RESPONSE, call.response, tool=call.tool, response=call.response)


def _last_box(text: str, opener: str, after: int = 0) -> PolicyAnswer | AnswerParseFailure | None:
    spans = [s for s in find_boxed_spans(text, opener) if s[0] >= after]
    if not spans:
        return None
    start, end = spans[-1]
    answer = text[start:end].strip().strip("$").strip()
    if not answer:
        return AnswerParseFailure("no_answer", "the box is empty")
    return PolicyAnswer(AnswerSource.BOXED, answer)


# ---------------------------------------------------------------- what the tool did


@dataclass(frozen=True, slots=True)
class ToolObservation:
    """What a tool did with the policy's program: ``ran`` (False when the tool
    could not run: host down, sandbox death; never the program's fault),
    ``accepted`` (Python: exit 0, empty stderr, no timeout; Lean: the kernel
    accepts ``theorem t`` with the allowed axioms) and ``response`` (the
    output, ``response_of_stdout`` of it: Python stdout, the Lean kernel's
    messages, empty on success)."""

    tool: str
    ran: bool
    accepted: bool
    response: str = ""


# ---------------------------------------------------------------- the gold


_MAX_PLACEMENTS = 64
_HOLE_RULES = frozenset({"value_hole", "claim_statement_hole", "claim_proof_hole"})
_MIXED_RULES = frozenset({"value_diff", "pattern_diff"})
_LITERAL_RULES = frozenset({"verdict_diff", "claim_restated", "verdict_unpaired"})
assert _HOLE_RULES | _MIXED_RULES | _LITERAL_RULES == frozenset(LEAN_ANSWER_RULES)


@dataclass(frozen=True)
class LeanGold:
    """The gold program of a Lean row and where its holes sit.

    ``holes``: the hole texts in the lane's hole order (the row's ``hole``,
    ``" ; "``-joined). ``segments``: ``(start, end, k)`` offsets into ``body``
    of the one occurrence of hole ``k`` the answer spans weigh. An answer span
    is a hole (``value_hole``, ``claim_*_hole``), a parting point
    (``verdict_diff``), or either, merged when they touch (``value_diff``,
    ``pattern_diff``: ``{2`` is the parting ``{`` and the hole ``2``). A span
    writes a hole as its text or in parentheses (``(-45)``). Where the spans
    admit two placements of a hole (``pattern_diff`` 32.12: the hole ``2`` and
    a parting ``2``), no placement is chosen: the hole is ``pinned`` and its
    span stays fixed text, so a candidate must write it as the gold does.
    """

    body: str
    spans: tuple[tuple[int, int], ...]
    rule: str
    holes: tuple[str, ...] = ()
    segments: tuple[tuple[int, int, int], ...] = field(init=False)
    pinned: frozenset[int] = field(init=False)

    def __post_init__(self) -> None:
        spans = lean_answer_spans(self.body, self.spans)
        if self.rule not in LEAN_ANSWER_RULES:
            raise AnswerKeyError(f"unknown Lean answer rule {self.rule!r}")
        if bool(spans) != LEAN_ANSWER_RULES[self.rule]:
            raise AnswerKeyError(f"rule {self.rule!r} with {len(spans)} span(s)")
        if self.rule in _LITERAL_RULES and self.holes:
            raise AnswerKeyError(f"rule {self.rule!r} weighs no hole, the row names {len(self.holes)}")
        if self.rule not in _LITERAL_RULES and not self.holes:
            raise AnswerKeyError(f"rule {self.rule!r} needs the row's holes")
        if _theorem_index(self.body.split("\n")) is None:
            raise AnswerKeyError("the gold program has no `theorem ` line")
        object.__setattr__(self, "spans", spans)
        segments, pinned = _place_holes(self.body, spans, self.rule, self.holes)
        object.__setattr__(self, "segments", segments)
        object.__setattr__(self, "pinned", pinned)

    def read_holes(self, body: str) -> list[str] | None:
        """The text of every hole, in hole order, in the candidate program
        ``body``; None when ``body`` does not state the gold statement with
        the gold outcome. A pinned hole reads as the gold's text (its span is
        fixed text, so a candidate that matched wrote exactly that)."""
        gold_lines = self.body.split("\n")
        starts = _line_starts(gold_lines)
        # The checked lines: the theorem line, and every line that holds an
        # answer span (a hole is a capture there; a parting point or a pinned
        # hole is fixed text of the pattern).
        by_line: dict[int, list[tuple[int, int, int]]] = {_theorem_index(gold_lines): []}
        for start, _ in self.spans:
            by_line.setdefault(_line_of(starts, start), [])
        for start, end, k in self.segments:
            idx = _line_of(starts, start)
            by_line[idx].append((start - starts[idx], end - starts[idx], k))
        theorem = _theorem_index(gold_lines)
        got = body.split("\n")
        got_theorem = _theorem_index(got)
        texts: dict[int, str] = {}
        for idx in sorted(by_line):
            line, parts, prev, order = gold_lines[idx], [], 0, []
            for start, end, k in sorted(by_line[idx]):
                parts.append(re.escape(line[prev:start]) + "(.+?)")
                order.append(k)
                prev = end
            rx = re.compile("".join(parts) + re.escape(line[prev:]))
            if idx == theorem:
                candidates = [got[got_theorem]] if got_theorem is not None else []
            else:
                candidates = got
            hit = next((m for m in (rx.fullmatch(c) for c in candidates) if m), None)
            if hit is None:
                return None
            texts.update(zip(order, hit.groups()))
        return [texts.get(k, self.holes[k]) for k in range(len(self.holes))]


def _line_starts(lines: Sequence[str]) -> list[int]:
    starts, pos = [], 0
    for line in lines:
        starts.append(pos)
        pos += len(line) + 1
    return starts


def _line_of(starts: Sequence[int], offset: int) -> int:
    return max(i for i, s in enumerate(starts) if s <= offset)


def _theorem_index(lines: Sequence[str]) -> int | None:
    return next((i for i, line in enumerate(lines) if line.startswith("theorem ")), None)


def _hole_core(text: str, hole: str) -> tuple[int, int] | None:
    """Offsets of ``hole`` inside the span text ``text`` when ``text`` is the
    hole or the hole in parentheses."""
    if text == hole:
        return (0, len(text))
    if text == f"({hole})":
        return (0, len(text))
    return None


def _placements(text: str, hole: str, mixed: bool) -> list[tuple[int, int]]:
    """Every ``(start, end)`` inside a span text where ``hole`` can sit: the
    whole span (the hole, or the hole in parentheses), and in a mixed rule
    also a hole with parting text before or after it inside one merged span."""
    out = []
    whole = _hole_core(text, hole)
    if whole is not None:
        out.append(whole)
    if mixed:
        for form in (hole, f"({hole})"):
            at = text.find(form)
            while at != -1:
                pair = (at, at + len(form))
                # The inside of a span that is the hole in parentheses is that same hole, not a hole between two
                # parting points: the builder writes `(-2)` as the hole, and both read the same value.
                inside = whole is not None and text == f"({hole})" and pair == (1, len(text) - 1)
                if pair != (0, len(text)) and pair not in out and not inside:
                    out.append(pair)
                at = text.find(form, at + 1)
    return out


def _place_holes(
    body: str, spans: Sequence[tuple[int, int]], rule: str, holes: Sequence[str]
) -> tuple[tuple[tuple[int, int, int], ...], frozenset[int]]:
    """``(segments, pinned)`` of ``LeanGold``: every complete placement of the
    holes in the spans, one span holding at most one hole, a hole rule's spans
    holding exactly one each. Holes with the same text are interchangeable
    (any order states the same value), so only one order of them is counted.
    A hole placed the same way by every remaining placement is a segment; any
    other hole could also be a parting point, and is pinned."""
    if rule in _LITERAL_RULES:
        return (), frozenset()
    texts = [body[s:e] for s, e in spans]
    mixed = rule in _MIXED_RULES
    options = [[(i, a, b) for i, t in enumerate(texts) for a, b in _placements(t, h, mixed)] for h in holes]
    twin = [max((j for j in range(k) if holes[j] == holes[k]), default=None) for k in range(len(holes))]
    found: list[tuple[tuple[int, int, int], ...]] = []

    def walk(k: int, used: frozenset[int], chosen: tuple[tuple[int, int, int], ...]) -> None:
        if len(found) > _MAX_PLACEMENTS:
            raise AnswerKeyError(f"rule {rule!r}: more than {_MAX_PLACEMENTS} placements of {list(holes)} in {texts}")
        if k == len(holes):
            if not mixed and len(used) != len(texts):
                return
            found.append(chosen)
            return
        for option in options[k]:
            if option[0] in used:
                continue
            if twin[k] is not None and option[:2] <= chosen[twin[k]][:2]:
                continue  # an equal hole before it: count each order of equal holes once
            walk(k + 1, used | {option[0]}, chosen + (option,))

    walk(0, frozenset(), ())
    if not found:
        raise AnswerKeyError(f"rule {rule!r}: the holes {list(holes)} do not sit in the spans {texts}")
    segments, pinned = [], set()
    for k in range(len(holes)):
        places = {p[k] for p in found}
        if len(places) == 1:
            i, a, b = places.pop()
            segments.append((spans[i][0] + a, spans[i][0] + b, k))
        else:
            pinned.add(k)
    return tuple(segments), frozenset(pinned)


@dataclass(frozen=True)
class AnswerKey:
    """The gold of a typed task: the DSL answer and how answers to it are read.

    ``answer``: the DSL answer (the task's ``answer``). ``type``/``read``: the
    lane's answer typing (STYLE §7, §8.3). ``tool``: the tool of the record the
    key came from; ``tool_required``: the question names the tool (a dual
    lane's ``Use Python.``/``Use Lean.``, T-012), so an answer through the
    other tool is ``wrong_tool``. ``lean``: the gold program of a Lean row.
    """

    answer: str
    type: str
    read: str | None = None
    tool: str | None = None
    tool_required: bool = False
    lean: LeanGold | None = None

    def __post_init__(self) -> None:
        if self.tool not in (None, "python", "lean"):
            raise AnswerKeyError(f"unknown tool {self.tool!r}")
        if self.tool_required and self.tool is None:
            raise AnswerKeyError("tool_required without a tool")
        if (self.lean is not None) != (self.tool == "lean"):
            raise AnswerKeyError("a Lean key carries its gold program, and only a Lean key does")
        self.gold()  # a key whose own answer does not read is refused here, not once per rollout

    @classmethod
    def from_admitted_row(cls, row: Mapping[str, Any], *, check: bool = True) -> "AnswerKey":
        """The key of one admitted pool row (``tool_records.admission``).

        ``check``: the row's own answer (a Python row's response, a Lean row's
        program as the kernel accepted it, empty response) must judge equal
        to its DSL answer, or the row is refused (``AnswerKeyError``): a key
        that refutes its own gold would refute the right answer in every
        rollout. The pool measurement passes False to count such rows
        instead of stopping at the first."""
        tool = row["tool"]
        lean = None
        if tool == "lean":
            holes = tuple(row["hole"].split(" ; ")) if row.get("hole") else ()
            lean = LeanGold(
                body=row["body"],
                spans=tuple(tuple(span) for span in row["answer_spans"]),
                rule=row["answer_rule"],
                holes=holes,
            )
        key = cls(
            answer=row["dsl_answer"],
            type=row["type"],
            read=row.get("read"),
            tool=tool,
            tool_required=bool(row.get("dual")),
            lean=lean,
        )
        if check:
            if tool == "lean":
                own = judge(PolicyAnswer(AnswerSource.LEAN_PROGRAM, row["body"], tool="lean"), key,
                            ToolObservation("lean", ran=True, accepted=True, response=row["response"]))
            else:
                own = judge(PolicyAnswer(AnswerSource.PYTHON_RESPONSE, row["response"], tool=tool), key)
            if not own.equal:
                raise AnswerKeyError(f"row {row.get('stage')}/{row.get('lane')}/{row.get('seed')}: its own answer "
                                     f"judges {own.status.value} ({own.detail})")
        return key

    def gold(self) -> Any:
        """The DSL answer as a typed value (raises ``AnswerKeyError``)."""
        try:
            return C.read_guess(guess_of(self.answer), self.type, self.read)
        except C.ValueError_ as error:
            raise AnswerKeyError(f"the DSL answer {self.answer!r} does not read as {self.type}: {error}") from None


# ---------------------------------------------------------------- the judgement


class JudgementStatus(StrEnum):
    EQUAL = "equal"
    UNEQUAL = "unequal"  # read, and another value (or another outcome)
    UNREADABLE = "unreadable"  # no value of the task's type in the answer
    TOOL_FAILED = "tool_failed"  # Lean: the kernel refused the program or printed a message
    WRONG_TOOL = "wrong_tool"  # the question names one tool, the answer used the other
    UNAVAILABLE = "unavailable"  # the judgement needs a tool run that did not happen


@dataclass(frozen=True, slots=True)
class Judgement:
    """``status``; ``value``: the candidate's typed value when one was read
    (None for an outcome without a hole, or when nothing was read);
    ``gold``: the key's typed value; ``detail``: why, for logs (it can hold
    the candidate's text, never the gold's)."""

    status: JudgementStatus
    value: Any = None
    gold: Any = None
    detail: str = ""

    @property
    def equal(self) -> bool:
        return self.status is JudgementStatus.EQUAL


def judge(answer: PolicyAnswer | str, key: AnswerKey, observation: ToolObservation | None = None) -> Judgement:
    """Is ``answer`` the answer of ``key``? A plain string is a DSL answer
    (the ``record_answer_v1`` artifact). Raises ``AnswerKeyError`` when the
    key's own answer does not read."""
    if isinstance(answer, str):
        answer = PolicyAnswer(AnswerSource.BOXED, answer)
    gold = key.gold()
    if key.tool_required and answer.tool is not None and answer.tool != key.tool:
        return Judgement(JudgementStatus.WRONG_TOOL, gold=gold, detail=f"a {answer.tool} call to a {key.tool} question")
    if answer.source is AnswerSource.LEAN_PROGRAM:
        return _judge_lean(answer.text, key, gold, observation)
    try:
        if answer.source is AnswerSource.PYTHON_RESPONSE:
            value = C.read_stdout(answer.text, key.type)
        else:
            value = C.read_guess(guess_of(answer.text), key.type, key.read)
    except C.ValueError_ as error:
        return Judgement(JudgementStatus.UNREADABLE, gold=gold, detail=str(error))
    return _compare(gold, value, key.type)


def _compare(gold: Any, value: Any, typ: str) -> Judgement:
    if not C.same(gold, value, typ):
        return Judgement(JudgementStatus.UNEQUAL, value=value, gold=gold, detail="another value")
    if not C.same_form(gold, value, typ):
        return Judgement(JudgementStatus.UNEQUAL, value=value, gold=gold, detail="the value in another form (L95)")
    return Judgement(JudgementStatus.EQUAL, value=value, gold=gold)


def _judge_lean(body: str, key: AnswerKey, gold: Any, observation: ToolObservation | None) -> Judgement:
    if observation is None or not observation.ran:
        return Judgement(JudgementStatus.UNAVAILABLE, gold=gold, detail="a Lean answer needs the kernel's run")
    if observation.tool != "lean":
        raise ValueError(f"a Lean program judged with a {observation.tool!r} observation")
    if not observation.accepted:
        return Judgement(JudgementStatus.TOOL_FAILED, gold=gold, detail="the kernel refused the program")
    if observation.response:
        return Judgement(JudgementStatus.TOOL_FAILED, gold=gold, detail="the kernel printed a message (R-1: empty on success)")
    if key.lean is None:
        return Judgement(JudgementStatus.UNREADABLE, gold=gold, detail="a Lean program to a task with no Lean gold")
    texts = key.lean.read_holes(body)
    if texts is None:
        return Judgement(JudgementStatus.UNEQUAL, gold=gold, detail="not the gold statement with the gold outcome")
    if not texts:
        return Judgement(JudgementStatus.EQUAL, gold=gold)
    try:
        values = [C.lean_hole_value(text) for text in texts]
    except C.ValueError_ as error:
        return Judgement(JudgementStatus.UNREADABLE, gold=gold, detail=str(error))
    return _compare(gold, values[0] if len(values) == 1 else tuple(values), key.type)


# ---------------------------------------------------------------- numeric distance


def numeric_distance_signal(
    phase: str,
    answer: PolicyAnswer | str,
    key: AnswerKey,
    *,
    tolerance: float,
    max_error: float,
    observation: ToolObservation | None = None,
    verifier: str = "typed_comparator",
) -> NumericVerifierDistanceSignal:
    """The ``numeric_verifier_distance`` signal of one answer, read by
    ``judge``. Applicable only when the key's value and the answer's value are
    both one finite real number. An equal answer is at distance 0; an unequal
    one at ``|value - gold|``, and not applicable when that falls inside
    ``tolerance`` (an equal value in another form is not near, it is wrong)."""
    judgement = judge(answer, key, observation)
    gold = _real(judgement.gold)
    value = _real(judgement.value)
    error = 0.0
    applicable = gold is not None and value is not None
    if applicable and not judgement.equal:
        error = abs(value - gold)
        applicable = math.isfinite(error) and error > tolerance
    return NumericVerifierDistanceSignal(
        phase=phase,
        verifier=verifier,
        absolute_error=error if applicable else math.inf,
        tolerance=tolerance,
        max_error=max_error,
        applicable=applicable,
    )


def _real(value: Any) -> float | None:
    """One finite real number as a float, else None (a collection, a string,
    a boolean, a symbolic or complex value)."""
    if value is None or isinstance(value, (bool, str, list, tuple, set, frozenset, dict)):
        return None
    if isinstance(value, (int, Fraction, Decimal)):
        out = float(value)
        return out if math.isfinite(out) else None
    sp = C._sympy()
    try:
        v = sp.sympify(value)
    except Exception:  # noqa: BLE001 - a value sympy cannot hold is not a number
        return None
    if not getattr(v, "is_number", False) or v.is_real is not True:
        return None
    out = float(v.evalf(30))
    return out if math.isfinite(out) else None
