#!/usr/bin/env python3
"""Pure repetition/leakage detectors for the generator-repetition audit.

Every function in this module is a *pure* function over plain data (lists of
strings, lists of :class:`Sample`).  Nothing here touches the registry, the
filesystem, Hydra, or W&B.  That separation is deliberate: it lets the test
suite drive each detector directly with hand-built fixtures and assert the
exact finding it produces, instead of inferring behaviour from a whole-pipeline
run.

Terminology
-----------
* **line**      one reasoning-trace line (``ReasoningStep.content`` in the raw
                lane, or one parsed ``<|i|>`` step in the formatted lane).
* **lane**      ``"raw"`` (canonical symbolic trace, pre-spin) or
                ``"formatted"`` (spun question + formatted scratchpad).  Kept
                separate so linguistic question-spinning never masks symbolic
                trace repetition.
* **surface**   one ``(stage, generator, requested_type|mixture)`` group of
                samples that the cross-sample detectors analyse together.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional, Sequence

# --------------------------------------------------------------------------- #
# Normalisation
# --------------------------------------------------------------------------- #

# ``<|3|>`` style step-token prefixes emitted by the formatter.
_STEP_TOKEN_PREFIX_RE = re.compile(r"^\s*<\|[^|]*\|>\s*")
# Runs of decimal digits, used to build digit-masked template signatures.
_DIGITS_RE = re.compile(r"\d+")
# Whitespace runs (incl. newlines/tabs) collapsed to a single space.
_WS_RE = re.compile(r"\s+")
# Inline math delimiters we treat as *insignificant* wrappers: $...$, \(...\),
# \[...\].  We strip the delimiters, not the content.
_DOLLAR_RE = re.compile(r"\$+")
_LATEX_INLINE_OPEN_RE = re.compile(r"\\[\(\[]")
_LATEX_INLINE_CLOSE_RE = re.compile(r"\\[\)\]]")


def normalize_line(line: str) -> str:
    """Return ``line`` with insignificant whitespace and math wrappers removed.

    Two lines that are equal after :func:`normalize_line` differ only by things
    that carry no symbolic meaning: surrounding ``$``/``\\(``/``\\[`` delimiters,
    a leading ``<|i|>`` step token, and internal whitespace.  This is the
    equivalence used by the *normalized duplicate* detector.
    """

    text = _STEP_TOKEN_PREFIX_RE.sub("", line)
    text = _LATEX_INLINE_OPEN_RE.sub("", text)
    text = _LATEX_INLINE_CLOSE_RE.sub("", text)
    text = _DOLLAR_RE.sub("", text)
    text = _WS_RE.sub(" ", text)
    return text.strip()


def template_signature(lines: Sequence[str]) -> str:
    """Digit-masked structural signature of a trace.

    All digit runs collapse to ``#`` so ``345 × 20 = 6,900`` and
    ``12 × 30 = 360`` share a signature.  Two traces with the same signature are
    the *same template* with different numbers filled in — the unit of the
    dominant-template detector.
    """

    masked = [_DIGITS_RE.sub("#", normalize_line(line)) for line in lines]
    return "\n".join(masked)


# --------------------------------------------------------------------------- #
# Sample container (shared with the engine)
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Sample:
    """One generated problem, projected into both audit lanes.

    ``raw_*`` fields come straight off the :class:`Problem` before spinning;
    ``fmt_*`` fields come from the deterministically spun + formatted output.
    ``error`` is populated (and every text field left empty) when generation
    raised — those samples are counted as generation failures, not repetition.
    """

    stage: str
    generator: str
    requested_type: Optional[str]
    produced_type: Optional[str]
    generation_path: str  # "problem_type" | "mixture"
    sample_index: int
    gen_seed: int
    spin_seed: int

    raw_question: str = ""
    raw_answer: str = ""
    raw_lines: tuple[str, ...] = ()
    raw_ops: tuple[Optional[str], ...] = ()

    fmt_question: str = ""
    fmt_answer: str = ""
    fmt_lines: tuple[str, ...] = ()
    fmt_full_trace: str = ""

    step_count: int = 0
    error: Optional[str] = None  # generation raised (no lane data available)
    error_type: Optional[str] = None
    format_error: Optional[str] = None  # spin/format raised (raw lane still valid)

    def lines(self, lane: str) -> tuple[str, ...]:
        return self.raw_lines if lane == "raw" else self.fmt_lines

    def question(self, lane: str) -> str:
        return self.raw_question if lane == "raw" else self.fmt_question


# --------------------------------------------------------------------------- #
# Detector output
# --------------------------------------------------------------------------- #

SEVERITY_ORDER = {"INFO": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}


@dataclass(frozen=True)
class Finding:
    """One reportable observation.  Serialised verbatim into ``findings.jsonl``."""

    detector: str
    severity: str
    lane: str
    stage: str
    generator: str
    generation_path: str
    message: str
    requested_type: Optional[str] = None
    produced_type: Optional[str] = None
    repetition_rate: Optional[float] = None
    sample_indices: tuple[int, ...] = ()
    line_indices: tuple[int, ...] = ()
    seeds: tuple[int, ...] = ()
    sample_text: str = ""
    kind: str = ""
    extra: dict = field(default_factory=dict)

    @property
    def severity_rank(self) -> int:
        return SEVERITY_ORDER.get(self.severity, 0)


# --------------------------------------------------------------------------- #
# Intra-trace detectors (operate on the lines of a single sample)
# --------------------------------------------------------------------------- #


def find_adjacent_exact_duplicates(lines: Sequence[str]) -> list[tuple[int, int]]:
    """Indices ``(i, i+1)`` where two *adjacent* lines are byte-identical."""

    out: list[tuple[int, int]] = []
    for i in range(len(lines) - 1):
        if lines[i] == lines[i + 1]:
            out.append((i, i + 1))
    return out


def find_nonadjacent_exact_duplicates(lines: Sequence[str]) -> list[tuple[int, int]]:
    """Index pairs ``(i, j)`` with ``j > i + 1`` and ``lines[i] == lines[j]``.

    Adjacent duplicates are intentionally excluded here — they are reported by
    :func:`find_adjacent_exact_duplicates` at a higher severity.
    """

    first_seen: dict[str, int] = {}
    out: list[tuple[int, int]] = []
    for idx, line in enumerate(lines):
        if line in first_seen:
            prev = first_seen[line]
            if idx - prev > 1:
                out.append((prev, idx))
        else:
            first_seen[line] = idx
    return out


def find_normalized_duplicates(lines: Sequence[str]) -> list[tuple[int, int, str]]:
    """Pairs ``(i, j, kind)`` equal after :func:`normalize_line` but not exactly.

    ``kind`` is ``"adjacent"`` or ``"nonadjacent"``.  Byte-identical pairs are
    excluded so this detector reports *only* whitespace/wrapper-masked repeats
    that the exact detectors miss.
    """

    norm = [normalize_line(line) for line in lines]
    first_seen: dict[str, int] = {}
    out: list[tuple[int, int, str]] = []
    for idx, key in enumerate(norm):
        if key == "":
            continue
        if key in first_seen:
            prev = first_seen[key]
            if lines[prev] != lines[idx]:  # exclude byte-identical
                kind = "adjacent" if idx - prev == 1 else "nonadjacent"
                out.append((prev, idx, kind))
        else:
            first_seen[key] = idx
    return out


# ``+ 0`` / ``− 0`` / ``× 1`` / ``÷ 1`` identity operations, in every notation
# the generators emit (UTF-8, ASCII, LaTeX).  Anchored so ``+ 0`` matches but
# ``+ 05`` / ``+ 0.5`` / ``× 10`` do not.
_NOOP_ADD_ZERO_RE = re.compile(r"[+]\s*0(?![\d.])")
_NOOP_SUB_ZERO_RE = re.compile(r"[−\-]\s*0(?![\d.])")
_NOOP_MUL_ONE_RE = re.compile(r"(?:[×*]|\\times|\\cdot)\s*1(?![\d.])")
_NOOP_DIV_ONE_RE = re.compile(r"(?:[÷/]|\\div)\s*1(?![\d.])")
_EQUATION_RE = re.compile(r"=")


def find_semantic_noops(
    lines: Sequence[str],
) -> list[tuple[int, str]]:
    """Indices of lines that perform a *semantic no-op*, with a kind label.

    Kinds:

    * ``add_zero`` / ``sub_zero`` / ``mul_one`` / ``div_one`` — an identity
      arithmetic operation appears on the line.
    * ``restate_unchanged`` — an equation line is byte-identical to the previous
      line (the step "did nothing").

    These are **reported separately and never gate the build**: several problem
    families (``*_zero_offset``, ``*_unit_factor``) emit ``+ 0`` / ``× 1`` on
    purpose to teach the identity, so a no-op here is information, not a bug.
    """

    out: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        if _NOOP_ADD_ZERO_RE.search(line):
            out.append((idx, "add_zero"))
        if _NOOP_SUB_ZERO_RE.search(line):
            out.append((idx, "sub_zero"))
        if _NOOP_MUL_ONE_RE.search(line):
            out.append((idx, "mul_one"))
        if _NOOP_DIV_ONE_RE.search(line):
            out.append((idx, "div_one"))
        if (
            idx > 0
            and line == lines[idx - 1]
            and _EQUATION_RE.search(line)
        ):
            out.append((idx, "restate_unchanged"))
    return out


# --------------------------------------------------------------------------- #
# Cross-sample detectors (operate on all samples of one surface, one lane)
# --------------------------------------------------------------------------- #


def _group_indices(values: Sequence[object]) -> dict[object, list[int]]:
    groups: dict[object, list[int]] = {}
    for idx, value in enumerate(values):
        groups.setdefault(value, []).append(idx)
    return groups


def repeated_full_values(values: Sequence[object]) -> list[tuple[object, list[int]]]:
    """Every value that appears more than once, with its sample indices."""

    return [
        (value, idxs)
        for value, idxs in _group_indices(values).items()
        if len(idxs) > 1
    ]


def unique_ratio(values: Sequence[object]) -> float:
    """``len(set) / len`` — 1.0 when every value is distinct, 0.0 for empty."""

    if not values:
        return 0.0
    return len(set(values)) / len(values)


def dominant_template(
    signatures: Sequence[str],
) -> tuple[Optional[str], int, float]:
    """Most frequent template signature, its count, and its fraction of total."""

    if not signatures:
        return None, 0, 0.0
    groups = _group_indices(signatures)
    top_sig, top_idxs = max(groups.items(), key=lambda kv: len(kv[1]))
    return str(top_sig), len(top_idxs), len(top_idxs) / len(signatures)
