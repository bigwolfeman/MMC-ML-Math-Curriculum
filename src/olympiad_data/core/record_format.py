"""Record format for the SmolLM2 runs: DSL trace in ``<think>``, answer in ``\\boxed{}``.

Agent Note: ``.agents/notes/proposed/architecture/2026-09-27-smollm2-staged-curriculum.md``.

Two record kinds, one set of token strings (all from config, see
``RecordFormatConfig``):

DSL record (a generator instance, the DSL channel)::

    <question>
    <think>
    <trace line 1>
    ...
    <trace line n>
    </think>
    \\boxed{<answer>}<eos>

Tool record (a tool-channel variant of the same instance; Spec 03 §3.1, the
Qwen3-Coder XML-parameter notation, maintainer 2026-09-29)::

    <question>
    <tool_call>
    <function=python>
    <parameter=code>
    <body>
    </parameter>
    </function>
    </tool_call>
    <tool_response>
    <response>
    </tool_response><eos>

``<response>`` is the tool's exact output with its final newline removed
(admission writes it into the pool row as ``response``); it is the model's
guess of the tool's output. A tool record has no ``\\boxed{}`` and no
``<think>``. In a Python record the response is the program's stdout and it is
the answer span. In a Lean record (Spec 03 R-1, maintainer 2026-09-30) the response
is what the kernel prints for the checked file (empty when the proof checks
without a message); it holds no value, so the answer spans sit in the program:
the value inside the theorem statement (``lean_answer_marks`` decides them per
statement kind, ``lean_answer_spans`` reads them back).

The trace lines carry no step numbering. The answer span is found by character
offsets, not by a special token: in a DSL record the content of the LAST
balanced ``\\boxed{...}`` of the text (``find_boxed_spans``), in a Python tool
record the content of the LAST ``<tool_response>`` (``last_response_span``),
in a Lean tool record the marked spans of the program (``lean_answer_spans``).
``<eos>`` is the base tokenizer's own EOS string (``<|endoftext|>`` for
SmolLM2), passed in by the caller from the tokenizer, never written here.

``mode: tags`` (the default) is the original ``<|S|>``/``<|k|>``/``<|A|>``
format of ``ProblemFormatter``; nothing in this module runs in that mode
except ``render_tool_record``, the stored form of a tool record that admission
writes (``tool_records.emit.render_record`` calls it with the tag tokens:
``question \\n <|tool|>python \\n body \\n <|/tool|> \\n <|A|>guess<|/A|> eos``).
The SmolLM2 runs never train that form; the pool re-renders each row with
``RecordFormat.render_tool``.

This module is pure text. The tokenizer side (adding the tokens, the run
manifest) is ``add_record_tokens`` / ``record_token_manifest`` below, which
only duck-type the HF tokenizer API.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

__all__ = [
    "MODE_TAGS",
    "MODE_THINK_BOXED",
    "MODES",
    "TOOLS",
    "TOOL_IDENTIFIER",
    "TOOL_IDENTIFIER_SEP",
    "identifier_tail",
    "tool_question",
    "bare_question",
    "RecordFormatConfig",
    "RecordFormat",
    "RenderedRecord",
    "ToolCall",
    "AnswerSpanError",
    "LeanAnswerMarks",
    "LEAN_ANSWER_RULES",
    "ResponseSpanError",
    "ToolCallParseError",
    "find_boxed_spans",
    "last_boxed_span",
    "last_boxed_content",
    "last_response_span",
    "lean_answer_marks",
    "lean_answer_spans",
    "read_marked_values",
    "response_of_stdout",
    "render_tool_record",
    "add_record_tokens",
    "record_token_manifest",
    "token_answer_mask",
    "token_answer_mask_spans",
]

MODE_TAGS = "tags"
MODE_THINK_BOXED = "think_boxed"
MODES = (MODE_TAGS, MODE_THINK_BOXED)

TOOLS = ("python", "lean")

# Spec 03 T-012 (maintainer 2026-10-05, "the question needs an identifier"; STYLE §2.1): the question of a
# dual-lane record (a lane whose draws are rendered in Python AND in Lean, the draw key picking one tool per
# draw) ends with one fixed line naming its tool, so one question has one tool token. One string per tool, no
# spinning, no digit, no `$`, `=`, `:` or bracket (the transcriber and the grounding checks read the bare
# question, never this line). Every other question is bare (R-10).
TOOL_IDENTIFIER = {"python": "Use Python.", "lean": "Use Lean."}
TOOL_IDENTIFIER_SEP = "\n"


def identifier_tail(tool: str) -> str:
    """What a dual-lane question of ``tool`` ends with: the separator and the
    tool's identifier line. Raises ValueError for a tool not in ``TOOLS``."""
    if tool not in TOOL_IDENTIFIER:
        raise ValueError(f"tool {tool!r} is not one of {sorted(TOOL_IDENTIFIER)}")
    return TOOL_IDENTIFIER_SEP + TOOL_IDENTIFIER[tool]


def tool_question(question: str, tool: str, dual: bool) -> str:
    """The question of a tool record: the draw's question, plus the tool
    identifier line when the lane is dual (T-012). ``tool`` must be one of
    ``TOOLS`` even when the lane is single-tool, so a misspelt tool raises."""
    tail = identifier_tail(tool)
    return question + tail if dual else question


def bare_question(question: str, tool: str, dual: bool) -> str:
    """The inverse of ``tool_question``: the draw's question of a record's
    question. Raises ValueError when a dual-lane question lacks its tool's
    identifier line; a single-tool question is returned as it is."""
    tail = identifier_tail(tool)
    if not dual:
        return question
    if not question.endswith(tail):
        raise ValueError(f"a dual-lane {tool} question does not end with {tail!r}: {question[-60:]!r}")
    return question[: -len(tail)]

_WRAPPER = re.compile(r"\\[A-Za-z]+\{\}\Z")
_TOOL_SLOT = "{tool}"
_CALL_KEYS = ("function_open", "function_close", "parameter_open", "parameter_close", "response_open", "response_close")
_CONFIG_KEYS = ("mode", "think_open", "think_close", "tool_open", "tool_close", "answer_wrapper") + _CALL_KEYS


class AnswerSpanError(ValueError):
    """Lean answer spans that are not where ``lean_answer_marks`` puts them
    (empty, overlapping, out of order, across a line, outside the program,
    wrapped in whitespace), or a span character no token covers
    (``token_answer_mask_spans``)."""


class ResponseSpanError(ValueError):
    """A ``<tool_response>`` opener with no closing tag after it."""


class ToolCallParseError(ValueError):
    """A text whose last tool call is not in the shape ``RecordFormat.render_tool`` writes."""


# ---------------------------------------------------------------------------
# \boxed{} spans
# ---------------------------------------------------------------------------


def find_boxed_spans(text: str, opener: str = "\\boxed{") -> List[Tuple[int, int]]:
    """Character spans ``(start, end)`` of the content of every closed wrapper.

    ``opener`` is the wrapper up to and including its ``{``. The scan counts
    brace depth from the opener: ``{`` opens, ``}`` closes, and a backslash
    escapes the next character (``\\{`` and ``\\}`` are the LaTeX brace
    symbols, not groups; ``\\\\`` is one escaped backslash). An opener whose
    group never closes yields no span. A wrapper nested inside another
    wrapper's content is part of that content, not a span of its own.

    >>> find_boxed_spans("x \\\\boxed{\\\\frac{1}{2}} y")
    [(9, 20)]
    """
    spans: List[Tuple[int, int]] = []
    n = len(text)
    pos = text.find(opener)
    while pos != -1:
        start = pos + len(opener)
        depth = 1
        i = start
        while i < n:
            ch = text[i]
            if ch == "\\":
                i += 2
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        if depth != 0 or i >= n:
            # Unclosed from here to the end of the text: no later opener can
            # close either (it sits inside this unclosed group), so stop.
            break
        spans.append((start, i))
        pos = text.find(opener, i + 1)
    return spans


def last_boxed_span(text: str, opener: str = "\\boxed{") -> Optional[Tuple[int, int]]:
    """The content span of the LAST closed wrapper, or None."""
    spans = find_boxed_spans(text, opener)
    return spans[-1] if spans else None


def last_boxed_content(text: str, opener: str = "\\boxed{") -> Optional[str]:
    """The content of the LAST closed wrapper (the answer of a record), or None."""
    span = last_boxed_span(text, opener)
    return None if span is None else text[span[0]:span[1]]


# ---------------------------------------------------------------------------
# <tool_response> span (the answer of a tool record)
# ---------------------------------------------------------------------------


def last_response_span(
    text: str, opener: str = "<tool_response>", closer: str = "</tool_response>"
) -> Optional[Tuple[int, int]]:
    """Character span ``(start, end)`` of the content of the LAST response block.

    A tool record frames its response as ``opener \\n content \\n closer``
    (Spec 03 §3.1); the span is the content alone, without the two framing
    newlines. The LAST ``opener`` of the text counts, so a text with two
    responses answers with the second. No ``opener`` at all returns None.
    An ``opener`` that is not followed by a newline, or that has no
    ``\\n closer`` after it, raises ``ResponseSpanError``: the block was
    started and not finished, and there is no content to read.

    >>> last_response_span("x\\n<tool_response>\\n{3, 7}\\n</tool_response>")
    (18, 24)
    """
    pos = text.rfind(opener)
    if pos == -1:
        return None
    start = pos + len(opener)
    if not text.startswith("\n", start):
        raise ResponseSpanError(f"{opener!r} at {pos} is not followed by a newline")
    start += 1
    end = text.find("\n" + closer, start)
    if end == -1:
        raise ResponseSpanError(f"{opener!r} at {pos} has no {closer!r} after it")
    return (start, end)


def response_of_stdout(out: str) -> str:
    """A tool record's response from a tool's output: the exact text with its
    final newline removed (Spec 03 §3.1). Python: the program's stdout. Lean:
    what the kernel prints for the checked file (``tool_records.lean_batch.
    lean_response`` builds it). Admission writes it into the pool row; the
    tool scorer compares a generated program's real output with it."""
    return out[:-1] if out.endswith("\n") else out


# ---------------------------------------------------------------------------
# Lean answer spans (Spec 03 R-1: the weight sits on the value in the statement)
# ---------------------------------------------------------------------------

# Rule -> does the rule carry answer spans. One rule per admitted Lean row,
# written by admission as ``answer_rule`` beside ``answer_spans``.
#
# The parting point (``_parting_span``; W-PD, 2026-10-06). Two theorem lines
# of one lane at one instance, every hole of a valued line written ``v1``,
# ``v2``, … (so a value never parts them), are read left to right as the model
# writes them. They part at the first character where they differ (the length
# of their common prefix). A line weighs ONE character there: its first
# non-whitespace character at or after that point (BPE writes a space with the
# word that follows, so the token that holds that character also holds the
# space). The weighed tokens are the tokens that overlap it
# (``token_answer_mask_spans``): the token in which the two lines part. The
# rule is the same for every shape: a substitution (``∉`` against ``∈``,
# ``≠`` against ``=``, ``c`` of ``Set.Ici`` against ``i`` of ``Set.Iic``), a
# negation added (``¬`` against ``C``, the first token ``Con`` of the head
# word ``ConvexOn`` it attaches to), a clause added (``∀`` against the ``(``
# of ``(∀ …) ∧ …``), a different conclusion (``(`` of ``(8 / 2 : ℝ) - …``
# against ``F`` of ``Filter.Tendsto``). Every character after it is forced by
# the choice made there, so it is not weighed: the rest of a word, a copied
# hypothesis, the closing ``)`` of ``¬ (P)``, the ``False`` of ``↔ False``.
# Both lines of a pair part at the same point, so both weigh there. No
# character cap and no per-lane case: a later or longer run is never needed.
#
#   value_hole        a valued statement (``= v``, ``IsLeast S v``, ``{v}``)
#                     with no other outcome to part from (a value lane, or a
#                     pattern outcome alone in its lane): the first occurrence
#                     of each hole the statement builder placed in the theorem
#                     line.
#   value_diff        a valued statement in a lane whose other outcomes are
#                     verdicts or other valued forms (25.6 the value form
#                     against ``↔ False``, 15.16 the graph count against
#                     ``¬ ∃ G``; W-PD 2026-10-06): its holes as ``value_hole``,
#                     and its parting point with each other outcome. Before
#                     this rule the verdict side weighed where the two part and
#                     the value side did not.
#   pattern_diff      a pattern outcome (a verdict whose statement also holds
#                     values, ``margin=$0, not in D``; T-013, the maintainer
#                     2026-10-05): as ``value_diff``. Its parting point is the
#                     token that decides the outcome.
#   verdict_diff      a verdict: its parting point with each other outcome's
#                     theorem line at the same instance (another verdict, or a
#                     valued outcome with its holes open).
#   claim_statement_hole  a claim whose statement holds its computed values
#                     (maintainer ruling 2026-10-05, lean-recipes.md F-1: 24.17
#                     ``21609 ∣ n ^ 2``): the first occurrence of each hole the
#                     statement builder placed in the theorem line. Not
#                     ``value_hole``: no uniqueness theorem pins a claim's hole
#                     (``147 ∣ n → 49 ∣ n ^ 2`` holds too).
#   claim_proof_hole  a claim with computed values (STYLE §5.3: a claim's values
#                     sit in the proof's ``have`` lines): the first occurrence of
#                     each hole the lane's proof template placed. Not in the
#                     statement: the statement restates the question's claim.
#   claim_restated    a claim without computed values: the statement is the
#                     question's claim, there is no value; weight 1.
#   verdict_unpaired  a verdict whose lane has no other outcome at all to part
#                     from: weight 1.
# The tokens of a span are every token that overlaps it
# (``token_answer_mask_spans``), also one that BPE merged with a bracket or a
# space beside the value.
LEAN_ANSWER_RULES = {
    "value_hole": True,
    "value_diff": True,
    "pattern_diff": True,
    "verdict_diff": True,
    "claim_statement_hole": True,
    "claim_proof_hole": True,
    "claim_restated": False,
    "verdict_unpaired": False,
}


@dataclass(frozen=True)
class LeanAnswerMarks:
    """The answer spans of a Lean program (character offsets into the body)
    and the rule that placed them (``LEAN_ANSWER_RULES``)."""

    spans: Tuple[Tuple[int, int], ...]
    rule: str

    def __post_init__(self) -> None:
        if self.rule not in LEAN_ANSWER_RULES:
            raise ValueError(f"unknown Lean answer rule {self.rule!r}; known: {sorted(LEAN_ANSWER_RULES)}")
        if bool(self.spans) != LEAN_ANSWER_RULES[self.rule]:
            raise AnswerSpanError(f"rule {self.rule!r} with {len(self.spans)} span(s)")


def lean_answer_spans(body: str, spans: Sequence[Sequence[int]]) -> Tuple[Tuple[int, int], ...]:
    """The answer spans of a Lean program, checked: each ``(start, end)`` is a
    non-empty run of one line of ``body``, not wrapped in whitespace, and the
    spans are in order without overlap. This is the one reader of a Lean
    row's ``answer_spans``; anything else raises ``AnswerSpanError``."""
    out: List[Tuple[int, int]] = []
    last = 0
    for pair in spans:
        if len(pair) != 2 or any(isinstance(v, bool) or not isinstance(v, int) for v in pair):
            raise AnswerSpanError(f"answer span {pair!r} is not two integers")
        start, end = int(pair[0]), int(pair[1])
        if not 0 <= start < end <= len(body):
            raise AnswerSpanError(f"answer span {(start, end)} is empty or outside the {len(body)}-character program")
        if start < last:
            raise AnswerSpanError(f"answer span {(start, end)} overlaps or precedes the span before it")
        text = body[start:end]
        if "\n" in text:
            raise AnswerSpanError(f"answer span {(start, end)} crosses a line: {text!r}")
        if text != text.strip():
            raise AnswerSpanError(f"answer span {(start, end)} starts or ends with whitespace: {text!r}")
        out.append((start, end))
        last = end
    return tuple(out)


def _line_offset(body: str, line: str) -> int:
    """The offset of the one line of ``body`` equal to ``line``."""
    lines = body.split("\n")
    hits = [i for i, ln in enumerate(lines) if ln == line]
    if len(hits) != 1:
        raise AnswerSpanError(f"the theorem line occurs {len(hits)} times in the program: {line[:120]!r}")
    return sum(len(ln) + 1 for ln in lines[: hits[0]])


def _first_per_hole(holes: Sequence[Sequence[int]]) -> List[Tuple[int, int]]:
    """``(start, end)`` of the first occurrence of each hole ``(k, start, end)``."""
    seen, out = set(), []
    for k, start, end in sorted(((int(h[0]), int(h[1]), int(h[2])) for h in holes), key=lambda h: h[1]):
        if k in seen:
            continue
        seen.add(k)
        out.append((start, end))
    return out


def _parting_span(own: str, other: str) -> Optional[Tuple[int, int]]:
    """The parting point of ``own`` from ``other`` (the comment above
    ``LEAN_ANSWER_RULES``): ``(i, i + 1)`` for the first non-whitespace
    character ``i`` of ``own`` at or after the first index where the two
    differ. None when ``own`` has nothing there (``own`` equals ``other`` or is
    ``other`` cut short, up to trailing whitespace)."""
    i, n = 0, min(len(own), len(other))
    while i < n and own[i] == other[i]:
        i += 1
    while i < len(own) and own[i].isspace():
        i += 1
    return (i, i + 1) if i < len(own) else None


@dataclass(frozen=True)
class _OpenLine:
    """A theorem line with every hole occurrence written ``v<k>`` (``text``),
    and the map from its offsets back to the line with the values."""

    text: str
    segments: Tuple[Tuple[int, int, int, int, bool], ...]  # (open start, open end, line start, line end, is hole)

    def _at(self, i: int) -> Tuple[int, int, int, int, bool]:
        for seg in self.segments:
            if seg[0] <= i < seg[1]:
                return seg
        raise AnswerSpanError(f"offset {i} lies outside the open line {self.text[:120]!r}")

    def back(self, start: int, end: int) -> Tuple[int, int]:
        """The span of the line with the values that the open span covers: a
        span that reaches into a hole covers the whole value there."""
        a, b = self._at(start), self._at(end - 1)
        return (a[2] if a[4] else a[2] + start - a[0]), (b[3] if b[4] else b[2] + end - b[0])


def _open_holes(signature: str, holes: Sequence[Sequence[int]]) -> _OpenLine:
    """``signature`` with every occurrence ``(k, start, end)`` of every hole
    written ``v<k>``: the form in which the lane's other outcomes are
    written (``alternatives``), so the two lines part only where the outcome
    does, never at a value."""
    occ = sorted(((int(h[1]), int(h[2]), int(h[0])) for h in holes))
    pieces, segments, pos, opos = [], [], 0, 0
    for start, end, k in occ:
        if not pos <= start < end <= len(signature):
            raise AnswerSpanError(f"hole span {(start, end)} overlaps another or lies outside the theorem line")
        if start > pos:
            pieces.append(signature[pos:start])
            segments.append((opos, opos + start - pos, pos, start, False))
            opos += start - pos
        name = f"v{k}"
        pieces.append(name)
        segments.append((opos, opos + len(name), start, end, True))
        opos += len(name)
        pos = end
    if pos < len(signature):
        pieces.append(signature[pos:])
        segments.append((opos, opos + len(signature) - pos, pos, len(signature), False))
    return _OpenLine("".join(pieces), tuple(segments))


def _merge(spans: Sequence[Tuple[int, int]]) -> List[Tuple[int, int]]:
    out: List[Tuple[int, int]] = []
    for start, end in sorted(spans):
        if out and start <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], end))
        else:
            out.append((start, end))
    return out


def lean_answer_marks(
    body: str,
    kind: str,
    signature: str,
    *,
    holes: Sequence[Sequence[int]] = (),
    alternatives: Sequence[str] = (),
    proof_holes: Sequence[Sequence[int]] = (),
) -> LeanAnswerMarks:
    """Where the answer weight of a Lean program goes (Spec 03 R-1), per
    statement kind (``LEAN_ANSWER_RULES`` names each rule).

    ``body``: the program. ``signature``: its theorem line, verbatim (one line
    of ``body``). ``kind``: ``value``, ``verdict``, ``claim`` (STYLE §5.3) or
    ``pattern`` (a pattern outcome: a verdict whose statement holds values).
    ``holes``: ``(k, start, end)`` of every occurrence of every hole the
    statement builder placed in ``signature`` (offsets into it; a value or
    pattern statement has at least one, a claim has them when its statement
    holds its computed values). ``alternatives``: the theorem lines of the
    lane's other outcomes at this instance (other verdicts, and valued or
    pattern outcomes with their holes left open: ``v1``, ``v2``, … in the hole
    positions). ``proof_holes``: ``(k, start, end)`` of every hole the lane's
    proof template placed, as offsets into ``body``.

    A value or pattern statement weighs its holes and, when an alternative
    differs from its line with the holes open, its parting point with each
    (``value_diff``, ``pattern_diff``); a verdict weighs its parting point with
    each alternative (``verdict_diff``). The parting point is one character
    (the comment above ``LEAN_ANSWER_RULES``).

    Every span is one the builder or the lane template fixed; nothing is found
    by searching for a value's text. A kind with nothing to weigh returns a
    rule with no spans (the row trains at weight 1 and is counted).
    """
    if kind in ("value", "pattern"):
        if not holes:
            raise AnswerSpanError(f"a {kind} statement with no hole: the builder placed no answer")
        own = _open_holes(signature, holes) if alternatives else None
        others = [a for a in alternatives if a != own.text] if own is not None else []
        if not others:
            return LeanAnswerMarks(_statement_hole_spans(body, signature, holes), "value_hole")
        off = _line_offset(body, signature)
        found = list(_first_per_hole(holes))
        for other in others:
            span = _parting_span(own.text, other)
            if span is None:
                raise AnswerSpanError(f"{kind} line {signature[:120]!r} has no character apart from {other[:120]!r}")
            found.append(own.back(*span))
        rule = "pattern_diff" if kind == "pattern" else "value_diff"
        return LeanAnswerMarks(lean_answer_spans(body, [(off + s, off + e) for s, e in _merge(found)]), rule)
    if kind == "verdict":
        others = [a for a in alternatives if a != signature]
        if not others:
            return LeanAnswerMarks((), "verdict_unpaired")
        off = _line_offset(body, signature)
        found = []
        for other in others:
            span = _parting_span(signature, other)
            if span is None:
                raise AnswerSpanError(f"verdict line {signature[:120]!r} has no character apart from {other[:120]!r}")
            found.append(span)
        return LeanAnswerMarks(lean_answer_spans(body, [(off + s, off + e) for s, e in _merge(found)]), "verdict_diff")
    if kind == "claim":
        if holes and proof_holes:
            raise AnswerSpanError("a claim with holes in both its statement and its proof: one place holds its values")
        if holes:
            return LeanAnswerMarks(_statement_hole_spans(body, signature, holes), "claim_statement_hole")
        if not proof_holes:
            return LeanAnswerMarks((), "claim_restated")
        return LeanAnswerMarks(lean_answer_spans(body, _first_per_hole(proof_holes)), "claim_proof_hole")
    raise ValueError(f"unknown Lean statement kind {kind!r}; expected value, verdict or claim")


def _statement_hole_spans(body: str, signature: str, holes: Sequence[Sequence[int]]) -> Tuple[Tuple[int, int], ...]:
    """The body spans of the first occurrence of each hole ``(k, start, end)``
    that a statement builder placed in ``signature`` (offsets into it)."""
    off = _line_offset(body, signature)
    first = _first_per_hole(holes)
    if any(not 0 <= s < e <= len(signature) for s, e in first):
        raise AnswerSpanError(f"a hole span {first} lies outside the theorem line ({len(signature)} characters)")
    return lean_answer_spans(body, [(off + s, off + e) for s, e in first])


def read_marked_values(gold_body: str, spans: Sequence[Sequence[int]], body: str) -> Optional[List[str]]:
    """The texts a generated Lean program ``body`` holds at the places of the
    gold program's answer spans, or None when it does not hold that shape.

    Each gold line with a span becomes a pattern: its text outside the spans
    is fixed, each span is a capture. The gold theorem line (``theorem `` at
    the start) is read from the generated program's first theorem line; any
    other gold line from the first generated line it matches. The scorer
    compares the captures with the gold texts (``answer``), so a value in
    another place or another shape reads as None.
    """
    spans = lean_answer_spans(gold_body, spans)
    starts, lines, pos = [], gold_body.split("\n"), 0
    for ln in lines:
        starts.append(pos)
        pos += len(ln) + 1
    by_line: Dict[int, List[Tuple[int, int]]] = {}
    for start, end in spans:
        idx = max(i for i, s in enumerate(starts) if s <= start)
        by_line.setdefault(idx, []).append((start - starts[idx], end - starts[idx]))
    got = body.split("\n")
    theorem = next((ln for ln in got if ln.startswith("theorem ")), None)
    values: List[str] = []
    for idx in sorted(by_line):
        gold_line, parts, prev = lines[idx], [], 0
        for start, end in by_line[idx]:
            parts.append(re.escape(gold_line[prev:start]) + "(.+?)")
            prev = end
        rx = re.compile("".join(parts) + re.escape(gold_line[prev:]))
        candidates = [theorem] if gold_line.startswith("theorem ") else got
        hit = next((m for m in (rx.fullmatch(c) for c in candidates if c is not None) if m), None)
        if hit is None:
            return None
        values += list(hit.groups())
    return values


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RecordFormatConfig:
    """The ``record_format`` config block (Hydra ``data.record_format``).

    ``mode``: ``tags`` (default; the original ``<|S|>``/``<|A|>`` records,
    byte-identical to before this block existed) or ``think_boxed``. The token
    strings apply to ``think_boxed`` only. ``answer_wrapper`` is a LaTeX
    command with an empty group, ``\\boxed{}`` by default; DSL records only.

    The tool-call strings (Spec 03 §3.1) are plain text, not added tokens,
    defaulting to the Qwen3-Coder chat template: ``function_open`` holds the
    ``{tool}`` slot (``<function={tool}>``), ``parameter_open`` names the one
    parameter (``<parameter=code>``), and ``response_open``/``response_close``
    frame the response, whose content is the answer span of a tool record.
    """

    mode: str = MODE_TAGS
    think_open: str = "<think>"
    think_close: str = "</think>"
    tool_open: str = "<tool_call>"
    tool_close: str = "</tool_call>"
    answer_wrapper: str = "\\boxed{}"
    function_open: str = "<function={tool}>"
    function_close: str = "</function>"
    parameter_open: str = "<parameter=code>"
    parameter_close: str = "</parameter>"
    response_open: str = "<tool_response>"
    response_close: str = "</tool_response>"

    def __post_init__(self) -> None:
        if self.mode not in MODES:
            raise ValueError(f"record_format.mode must be one of {MODES}, got {self.mode!r}")
        if not _WRAPPER.match(self.answer_wrapper):
            raise ValueError(
                f"record_format.answer_wrapper must be a LaTeX command with an empty "
                f"group such as '\\\\boxed{{}}', got {self.answer_wrapper!r}"
            )
        tokens = self.special_tokens
        for name, token in zip(("think_open", "think_close", "tool_open", "tool_close"), tokens):
            if not token or any(ch.isspace() for ch in token):
                raise ValueError(f"record_format.{name} must be a non-empty token without whitespace, got {token!r}")
            if "\\" in token or "{" in token or "}" in token:
                raise ValueError(f"record_format.{name}={token!r} contains a brace or backslash; the answer scan would read it")
        if len(set(tokens)) != len(tokens):
            raise ValueError(f"record_format tokens must be distinct, got {tokens}")
        call = self.call_strings
        for name, text in zip(_CALL_KEYS, call):
            if not text or any(ch.isspace() for ch in text):
                raise ValueError(f"record_format.{name} must be non-empty text without whitespace, got {text!r}")
        if self.function_open.count(_TOOL_SLOT) != 1:
            raise ValueError(f"record_format.function_open must hold the slot {_TOOL_SLOT} once, got {self.function_open!r}")
        texts = tokens + (self.function_open.replace(_TOOL_SLOT, ""),) + call[1:]
        if len(set(texts)) != len(texts):
            raise ValueError(f"record_format tokens and tool-call strings must be distinct, got {texts}")

    @classmethod
    def from_mapping(cls, block: Optional[Mapping[str, Any]]) -> "RecordFormatConfig":
        """The config block, or the default (``tags``) for None. Unknown keys raise."""
        if block is None:
            return cls()
        unknown = sorted(set(block) - set(_CONFIG_KEYS))
        if unknown:
            raise ValueError(f"record_format has unknown key(s) {unknown}; known: {list(_CONFIG_KEYS)}")
        return cls(**{key: str(block[key]) for key in _CONFIG_KEYS if key in block})

    @property
    def enabled(self) -> bool:
        return self.mode == MODE_THINK_BOXED

    @property
    def special_tokens(self) -> Tuple[str, str, str, str]:
        """The tokens this format adds to the tokenizer, in manifest order."""
        return (self.think_open, self.think_close, self.tool_open, self.tool_close)

    @property
    def call_strings(self) -> Tuple[str, ...]:
        """The tool-call text strings, in ``_CALL_KEYS`` order (never added as tokens)."""
        return tuple(getattr(self, key) for key in _CALL_KEYS)

    def bind(self, eos_token: str) -> "RecordFormat":
        """The renderer, with the base tokenizer's EOS string."""
        if not self.enabled:
            raise ValueError("record_format.mode=tags has no think/boxed renderer")
        return RecordFormat(config=self, eos_token=eos_token)

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class RenderedRecord:
    """One record's text and the character facts the tokenizer needs.

    ``label_start``: first supervised character (``think_open`` or the first
    ``tool_open``); everything before it is the question. ``answer_spans``:
    the ``(start, end)`` of each answer run: one span in a DSL record (the
    boxed content) and in a Python tool record (the response content); in a
    Lean tool record the marked spans of the program (``lean_answer_spans``),
    possibly none (the row trains at weight 1).
    """

    text: str
    label_start: int
    answer_spans: Tuple[Tuple[int, int], ...]

    @property
    def answer_span(self) -> Tuple[int, int]:
        """The one answer span of a DSL or Python tool record."""
        if len(self.answer_spans) != 1:
            raise ValueError(f"the record has {len(self.answer_spans)} answer spans, not one")
        return self.answer_spans[0]

    @property
    def answer(self) -> str:
        return self.text[self.answer_span[0]:self.answer_span[1]]

    @property
    def answers(self) -> Tuple[str, ...]:
        """The text of every answer span, in order."""
        return tuple(self.text[s:e] for s, e in self.answer_spans)


@dataclass(frozen=True)
class ToolCall:
    """A parsed tool record or tool generation (``RecordFormat.parse_tool_record``)."""

    tool: str
    body: str
    response: str


def render_tool_record(
    question: str,
    tool: str,
    body: str,
    guess: str,
    *,
    tool_open: str,
    tool_close: str,
    answer_open: str,
    answer_close: str,
    eos: str,
) -> str:
    """The STORED form of a tool record (Spec 02 §3.2), for any token strings.

    ``question \\n tool_open tool \\n body \\n tool_close \\n answer_open guess answer_close eos``

    Admission writes this form with the tag tokens (``emit.render_record``)
    and the pool checks that a row's fields rebuild it. It is not the form a
    SmolLM2 run trains: that is ``RecordFormat.render_tool`` (Spec 03 §3.1).
    """
    return f"{question}\n{tool_open}{tool}\n{body}\n{tool_close}\n{answer_open}{guess}{answer_close}{eos}"


@dataclass(frozen=True)
class RecordFormat:
    """A bound ``think_boxed`` format: config token strings plus the base EOS."""

    config: RecordFormatConfig
    eos_token: str

    def __post_init__(self) -> None:
        if not self.config.enabled:
            raise ValueError("RecordFormat needs record_format.mode=think_boxed")
        if not self.eos_token:
            raise ValueError("RecordFormat needs the base tokenizer's EOS string")
        if self.eos_token in self.config.special_tokens:
            raise ValueError(f"EOS {self.eos_token!r} equals a configured record token")

    # Token strings -----------------------------------------------------------

    @property
    def think_open(self) -> str:
        return self.config.think_open

    @property
    def think_close(self) -> str:
        return self.config.think_close

    @property
    def tool_open(self) -> str:
        return self.config.tool_open

    @property
    def tool_close(self) -> str:
        return self.config.tool_close

    @property
    def answer_open(self) -> str:
        """``\\boxed{``: the wrapper up to and including its ``{``."""
        return self.config.answer_wrapper[:-1]

    @property
    def answer_close(self) -> str:
        return "}"

    @property
    def special_tokens(self) -> Tuple[str, str, str, str]:
        return self.config.special_tokens

    @property
    def reserved_strings(self) -> Tuple[str, ...]:
        """Strings no question, trace line, body, answer or guess may contain."""
        return self.config.special_tokens + (self.eos_token,)

    # Rendering ---------------------------------------------------------------

    def _check_free(self, what: str, text: str) -> None:
        for token in self.reserved_strings:
            if token in text:
                raise ValueError(f"{what} contains the reserved record token {token!r}: {text[:120]!r}")

    def _finish(self, text: str, label_start: int, answer: str) -> RenderedRecord:
        end = len(text) - len(self.eos_token) - len(self.answer_close)
        span = (end - len(answer), end)
        found = last_boxed_span(text, self.answer_open)
        if found != span:
            raise ValueError(
                f"the answer {answer!r} does not read back as the last "
                f"{self.config.answer_wrapper} span (read {found}, expected {span}); "
                "its braces are unbalanced"
            )
        return RenderedRecord(text=text, label_start=label_start, answer_spans=(span,))

    def dsl_prompt(self, question: str, steps: Sequence[str] = ()) -> str:
        """A DSL record up to and including ``steps``: ``question``, ``<think>``,
        then one line per step. A free-run evaluator prompts with it (no steps,
        or a known trace prefix); ``render_dsl`` closes it."""
        self._check_free("question", question)
        for step in steps:
            self._check_free("trace line", step)
        body = "".join(f"{step}\n" for step in steps)
        return f"{question}\n{self.think_open}\n{body}"

    def render_dsl(self, question: str, steps: Sequence[str], answer: str) -> RenderedRecord:
        """A DSL record: trace lines in ``<think>`` without numbering, boxed answer, EOS."""
        prompt = self.dsl_prompt(question, steps)
        self._check_free("answer", answer)
        text = (
            f"{prompt}{self.think_close}\n"
            f"{self.answer_open}{answer}{self.answer_close}{self.eos_token}"
        )
        return self._finish(text, len(question) + 1, answer)

    def extract_answer(self, text: str) -> Optional[str]:
        """The answer of a DSL record or a DSL generation: the last boxed content.
        A tool record's answer is its response (``extract_response``)."""
        return last_boxed_content(text, self.answer_open)

    # Tool records (Spec 03 §3.1) -------------------------------------------------

    @property
    def tool_reserved_strings(self) -> Tuple[str, ...]:
        """Strings no question, program or response of a tool record may contain:
        the record tokens, the EOS, and the closing strings of the call and the
        response (one of them inside a program or a response would end its
        block early, and the answer span would read the wrong text)."""
        c = self.config
        return self.reserved_strings + (c.parameter_close, c.function_close, c.response_open, c.response_close)

    def function_line(self, tool: str) -> str:
        """``<function=python>``: the function line of a call to ``tool``."""
        return self.config.function_open.replace(_TOOL_SLOT, tool)

    def tool_call_text(self, tool: str, body: str) -> str:
        """The call block, from ``<tool_call>`` through ``</tool_call>``."""
        c = self.config
        return (
            f"{c.tool_open}\n{self.function_line(tool)}\n{c.parameter_open}\n"
            f"{body}\n{c.parameter_close}\n{c.function_close}\n{c.tool_close}"
        )

    def _check_tool(self, tool: str) -> None:
        if tool not in TOOLS:
            raise ValueError(f"unknown tool {tool!r}; expected one of {TOOLS}")

    def _check_tool_free(self, what: str, text: str) -> None:
        for token in self.tool_reserved_strings:
            if token in text:
                raise ValueError(f"{what} contains the reserved tool-record string {token!r}: {text[:120]!r}")

    def body_start(self, question: str, tool: str) -> int:
        """The offset of the program's first character in ``render_tool``'s text."""
        c = self.config
        return len(question) + 1 + len(f"{c.tool_open}\n{self.function_line(tool)}\n{c.parameter_open}\n")

    def render_tool(
        self,
        question: str,
        tool: str,
        body: str,
        response: str,
        answer_spans: Optional[Sequence[Sequence[int]]] = None,
    ) -> RenderedRecord:
        """A tool record in the Spec 03 §3.1 shape: the question, the call in the
        Qwen3-Coder XML-parameter notation, the response block, EOS.

        ``response`` is the tool's exact output without its final newline (the
        pool row's ``response``). Python: the program's stdout, and its content
        is the answer span; ``answer_spans`` must be None. Lean (Spec 03 R-1):
        what the kernel prints for the program (empty when it checks without a
        message), and the answer spans are ``answer_spans``, offsets into
        ``body`` (the row's ``answer_spans``, read by ``lean_answer_spans``;
        an empty list is a row without one, which trains at weight 1).
        """
        self._check_tool(tool)
        self._check_tool_free("question", question)
        self._check_tool_free("tool body", body)
        self._check_tool_free("response", response)
        c = self.config
        head = f"{question}\n{self.tool_call_text(tool, body)}\n{c.response_open}\n"
        text = f"{head}{response}\n{c.response_close}{self.eos_token}"
        span = (len(head), len(head) + len(response))
        found = last_response_span(text, c.response_open, c.response_close)
        if found != span:
            raise ValueError(
                f"the response {response!r} does not read back as the last "
                f"{c.response_open} span (read {found}, expected {span})"
            )
        if tool == "python":
            if answer_spans is not None:
                raise ValueError("a Python record's answer is its response; it takes no answer_spans")
            return RenderedRecord(text=text, label_start=len(question) + 1, answer_spans=(span,))
        if answer_spans is None:
            raise ValueError("a Lean record needs its answer_spans (Spec 03 R-1); pass [] for a row without one")
        start = self.body_start(question, tool)
        if text[start:start + len(body)] != body:
            raise ValueError("the program does not sit at body_start in the rendered record")
        spans = tuple((start + s, start + e) for s, e in lean_answer_spans(body, answer_spans))
        return RenderedRecord(text=text, label_start=len(question) + 1, answer_spans=spans)

    def response_span(self, text: str) -> Optional[Tuple[int, int]]:
        """The answer span of a tool record or a tool generation: the content of
        the last response block (``last_response_span``). None when the text has
        no response opener; ``ResponseSpanError`` when the last one is unclosed."""
        return last_response_span(text, self.config.response_open, self.config.response_close)

    def extract_response(self, text: str) -> Optional[str]:
        """The response of a tool record or a generation (see ``response_span``)."""
        span = self.response_span(text)
        return None if span is None else text[span[0]:span[1]]

    def parse_tool_record(self, text: str) -> "ToolCall":
        """The last tool call of ``text`` and the response block right after it.

        Strict: the call must have the exact shape ``render_tool`` writes, and
        the response block must follow its ``</tool_call>`` after one newline.
        Anything else raises ``ToolCallParseError`` (or ``ResponseSpanError``
        for an unclosed response), so a scorer counts it as malformed instead
        of reading a program or a response out of a broken record.
        """
        c = self.config
        start = text.rfind(c.tool_open + "\n")
        if start == -1:
            raise ToolCallParseError(f"no {c.tool_open!r} line")
        prefix, suffix = c.function_open.split(_TOOL_SLOT)
        pos = start + len(c.tool_open) + 1
        if not text.startswith(prefix, pos):
            raise ToolCallParseError(f"{c.tool_open!r} is not followed by {prefix!r}")
        name_end = text.find(suffix + "\n", pos + len(prefix))
        if name_end == -1:
            raise ToolCallParseError(f"the function line has no {suffix!r}")
        tool = text[pos + len(prefix):name_end]
        pos = name_end + len(suffix) + 1
        if not text.startswith(c.parameter_open + "\n", pos):
            raise ToolCallParseError(f"the function line is not followed by {c.parameter_open!r}")
        body_start = pos + len(c.parameter_open) + 1
        tail = f"\n{c.parameter_close}\n{c.function_close}\n{c.tool_close}\n"
        body_end = text.find(tail, body_start)
        if body_end == -1:
            raise ToolCallParseError(f"the program is not closed by {tail!r}")
        opener_at = body_end + len(tail)
        span = self.response_span(text)
        if span is None or not text.startswith(c.response_open + "\n", opener_at) or span[0] != opener_at + len(c.response_open) + 1:
            raise ToolCallParseError(f"no {c.response_open!r} block right after {c.tool_close!r}")
        return ToolCall(tool=tool, body=text[body_start:body_end], response=text[span[0]:span[1]])

    def as_dict(self) -> dict:
        return {**self.config.as_dict(), "eos_token": self.eos_token}


# ---------------------------------------------------------------------------
# Tokenizer side (duck-typed HF tokenizer)
# ---------------------------------------------------------------------------


def add_record_tokens(tokenizer: Any, fmt: RecordFormat) -> List[str]:
    """Add exactly ``fmt.special_tokens`` to ``tokenizer``; returns the ones added.

    A token the base vocabulary already holds as one id is reused, not
    duplicated (Spec 02 §2.3). Afterwards every record token and the EOS must
    encode to exactly its own single id, or this raises.
    """
    vocab = tokenizer.get_vocab()
    missing = [token for token in fmt.special_tokens if token not in vocab]
    if missing:
        tokenizer.add_special_tokens(
            {"additional_special_tokens": missing},
            replace_additional_special_tokens=False,
        )
    for token in fmt.special_tokens + (fmt.eos_token,):
        ids = list(tokenizer.encode(token, add_special_tokens=False))
        own = tokenizer.convert_tokens_to_ids(token)
        if ids != [own]:
            raise ValueError(f"record token {token!r} encodes to {ids}, not to its single id {own}")
    return missing


def record_token_manifest(tokenizer: Any, fmt: RecordFormat) -> dict:
    """The run-manifest block for the record tokens: strings, ids, EOS, new rows.

    ``base_vocab_size`` is the tokenizer's base vocabulary (HF ``vocab_size``,
    which excludes added tokens); a token whose id is at or above it is a new
    embedding row. New rows start as the mean of the existing rows: the code
    base's convention (``vocab.compact_extend.expand_vocab_tensor``,
    ``init="mean"``) and Spec 02 §2.4 step 3. ``vocab.embedding_resize``
    applies it to a pretrained model.
    """
    base = int(tokenizer.vocab_size)
    roles = ("think_open", "think_close", "tool_open", "tool_close")
    tokens = []
    for role, token in zip(roles, fmt.special_tokens):
        token_id = int(tokenizer.convert_tokens_to_ids(token))
        tokens.append({"role": role, "token": token, "id": token_id, "new_row": token_id >= base})
    eos_id = int(tokenizer.convert_tokens_to_ids(fmt.eos_token))
    return {
        "record_format": fmt.as_dict(),
        "tokenizer": str(getattr(tokenizer, "name_or_path", "")),
        "base_vocab_size": base,
        "vocab_size": int(len(tokenizer)),
        "tokens": tokens,
        "eos": {"token": fmt.eos_token, "id": eos_id, "source": "base tokenizer eos_token"},
        "pad": {"token": tokenizer.pad_token, "id": tokenizer.pad_token_id},
        "new_row_init": {
            "method": "mean of the existing rows",
            "convention": "olympiad_data.vocab.compact_extend.expand_vocab_tensor(init='mean'); Spec 02 §2.4 step 3",
            "ids": [t["id"] for t in tokens if t["new_row"]],
        },
    }


def token_answer_mask(offsets: Sequence[Tuple[int, int]], span: Tuple[int, int]) -> List[bool]:
    """Per token: does its character range overlap the answer content span?

    A token that straddles a span edge (``{\\`` or ``}}`` in BPE) is inside:
    every answer character is covered, and at most the one brace a token
    shares with the content is covered with it. Zero-width offsets (added
    special tokens report their own range, BOS/EOS appended by the tokenizer
    report ``(0, 0)``) are outside.
    """
    start, end = span
    return [bool(e > s and s < end and e > start) for s, e in offsets]


def token_answer_mask_spans(
    offsets: Sequence[Tuple[int, int]], spans: Sequence[Tuple[int, int]], text: str
) -> List[bool]:
    """Per token: does its character range overlap any answer span (a Lean
    record's ``RenderedRecord.answer_spans``)? No spans: no token.

    A Lean value sits inside a line of code, where BPE merges its edge
    characters with the code beside them: the space before it (`` -`` of
    `` -4``), an opening bracket (`` (-`` of ``(-4 / 3)``, `` ((`` of a negated
    conjunction) or a closing one (``)}`` of ``{(10, 1)}``). Such a token is
    the only token that writes those value characters, so it is weighed with
    them, the rule ``token_answer_mask`` keeps for a ``\\boxed{}`` answer
    (Spec 03 S3-LQ). A Python response is different: its span is the whole
    response between two framing newlines, a straddling token there takes in
    a framing character and never a value character the span lacks, and
    admission refuses a response with edge whitespace, so the pool refuses a
    straddle there instead (``ToolRecordPool._record_format_row``).

    Every span character must sit under some token, or ``AnswerSpanError``.
    """
    mask = [False] * len(offsets)
    for start, end in spans:
        covered = start
        for i, (s, e) in enumerate(offsets):
            if not (e > s and s < end and e > start):
                continue
            mask[i] = True
            if s <= covered:
                covered = max(covered, e)
        if covered < end:
            raise AnswerSpanError(f"no token covers characters {covered}..{end} of the answer span {(start, end)}")
    return mask
