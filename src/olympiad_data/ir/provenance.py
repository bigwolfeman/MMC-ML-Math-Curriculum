"""Shared semantic provenance contracts for relation literals.

Construction and certification must use one registry.  If a converter can
emit a constant that the validator interprets differently, the IR is not a
contract.  This module is therefore the sole source of truth for lexical
number cues and allowlisted unit/world constants.
"""

from __future__ import annotations

import re
from fractions import Fraction

from olympiad_data.ir.expr import LiteralUse
from olympiad_data.ir.schema import Provenance, ProvenanceKind, RelationLiteral
from olympiad_data.ir.values import (
    IRValueError,
    NUMBER_TOKEN_RE,
    format_number,
    parse_number,
)

__all__ = [
    "CONSTANT_CONTRACTS",
    "LEXICAL_CONSTANTS",
    "infer_literal_provenance",
    "literal_grounding_problem",
]


LEXICAL_CONSTANTS: dict[str, frozenset[Fraction]] = {
    "half": frozenset((Fraction(2), Fraction(1, 2))),
    "halves": frozenset((Fraction(2), Fraction(1, 2))),
    "twice": frozenset((Fraction(2),)),
    "double": frozenset((Fraction(2),)),
    "doubles": frozenset((Fraction(2),)),
    "third": frozenset((Fraction(3), Fraction(1, 3))),
    "one third": frozenset((Fraction(3), Fraction(1, 3))),
    "triple": frozenset((Fraction(3),)),
    "triples": frozenset((Fraction(3),)),
    "thrice": frozenset((Fraction(3),)),
    "quarter": frozenset((Fraction(4), Fraction(1, 4))),
    "one quarter": frozenset((Fraction(4), Fraction(1, 4))),
    "fourth": frozenset((Fraction(4), Fraction(1, 4))),
    "quadruple": frozenset((Fraction(4),)),
    "quadruples": frozenset((Fraction(4),)),
    "fifth": frozenset((Fraction(5), Fraction(1, 5))),
    "one fifth": frozenset((Fraction(5), Fraction(1, 5))),
    "quintuple": frozenset((Fraction(5),)),
    "quintuples": frozenset((Fraction(5),)),
    "square": frozenset((Fraction(2),)),
    "squared": frozenset((Fraction(2),)),
    "dozen": frozenset((Fraction(12),)),
}

#: Cardinals spelled out in the question ("the past three months", "ten boxes of
#: pencils"). Added 2026-08-11: these were the single largest source of
#: `ungrounded relation literal` rejections in the GSM8K conversion -- 3,543 rows
#: (47% of the corpus) failed to convert, and the most common ungrounded values
#: were 2, 3, 1, 4, 5, 10, 12, all of which the question spells out in words.
#: The evidence is as auditable as any other lexical constant: the cue is a real
#: span of the question and the provenance records it.
_CARDINALS: dict[str, int] = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
    "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
    "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20,
    "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90, "hundred": 100, "thousand": 1000,
}
for _word, _value in _CARDINALS.items():
    LEXICAL_CONSTANTS.setdefault(_word, frozenset((Fraction(_value),)))

# note -> (exact value, all case-folded cues required in the question)
CONSTANT_CONTRACTS: dict[str, tuple[Fraction, tuple[str, ...]]] = {
    "minutes_per_hour": (Fraction(60), ("minute", "hour")),
    "seconds_per_minute": (Fraction(60), ("second", "minute")),
    "hours_per_day": (Fraction(24), ("hour", "day")),
    "days_per_week": (Fraction(7), ("day", "week")),
    "months_per_year": (Fraction(12), ("month", "year")),
    "days_per_year": (Fraction(365), ("day", "year")),
    "cents_per_dollar": (Fraction(100), ("cent", "dollar")),
    "percent_base": (Fraction(100), ("percent",)),
}


def infer_literal_provenance(
    value: Fraction, question: str, use: LiteralUse | None = None
) -> Provenance | None:
    """Infer only allowlisted, auditable evidence for a numeric leaf."""

    for match in NUMBER_TOKEN_RE.finditer(question):
        try:
            grounded = parse_number(match.group(0))
        except IRValueError:  # pragma: no cover - regex guarantees parse
            continue
        if grounded == value:
            return Provenance(
                ProvenanceKind.QUESTION_SPAN,
                match.start(),
                match.end(),
                match.group(0),
            )

    for cue, allowed in LEXICAL_CONSTANTS.items():
        if value not in allowed:
            continue
        if use is not None and not _lexical_use_compatible(cue, value, use):
            continue
        match = re.search(
            rf"(?<![A-Za-z]){re.escape(cue)}(?![A-Za-z])",
            question,
            flags=re.IGNORECASE,
        )
        if match is not None:
            return Provenance(
                ProvenanceKind.LEXICAL_CONSTANT,
                match.start(),
                match.end(),
                question[match.start() : match.end()],
                f"lexical:{cue.replace(' ', '_')}",
            )

    percent = _percent_fraction_span(value, question)
    if percent is not None:
        start, end = percent
        return Provenance(
            ProvenanceKind.UNIT_CONVERSION,
            start,
            end,
            question[start:end],
            f"percent_fraction:{format_number(value * 100)}",
        )

    folded = question.casefold()
    for note, (expected, cues) in CONSTANT_CONTRACTS.items():
        if value != expected:
            continue
        if note == "percent_base":
            if "percent" in folded or "%" in question:
                return Provenance(ProvenanceKind.UNIT_CONVERSION, note=note)
            continue
        if all(cue in folded for cue in cues):
            return Provenance(ProvenanceKind.UNIT_CONVERSION, note=note)
    return None


#: "20%" / "20 percent" -> the rate 0.2 the chain actually multiplies by.
_PERCENT_SPAN = re.compile(
    r"(\d+(?:\.\d+)?)\s*(?:%|percent\b)", flags=re.IGNORECASE
)


def _percent_fraction_span(
    value: Fraction, question: str
) -> tuple[int, int] | None:
    """Span of a percentage in the question whose RATE equals ``value``.

    GSM8K writes "20% commission" and its calculator chain writes ``0.2``, so
    the rate is grounded by the percentage even though no span reads "0.2".
    Percentages were the second-largest ungrounded-literal group after spelled
    cardinals (0.01 x101, 0.2 x81, 0.5 x47, 0.25 x44, 0.8 x43, 0.1 x40).

    Bounded on purpose: only a rate in (0, 1] converts, so a literal like 20
    cannot claim grounding from "20%" -- that is `percent_base` arithmetic and
    has its own contract.
    """

    if not (0 < value <= 1):
        return None
    for match in _PERCENT_SPAN.finditer(question):
        try:
            stated = parse_number(match.group(1))
        except IRValueError:  # pragma: no cover - regex guarantees parse
            continue
        if stated / 100 == value:
            return match.start(), match.end()
    return None


def _lexical_use_compatible(
    cue: str, value: Fraction, use: LiteralUse
) -> bool:
    fractional = {
        "half": 2,
        "halves": 2,
        "third": 3,
        "one third": 3,
        "quarter": 4,
        "one quarter": 4,
        "fourth": 4,
        "fifth": 5,
        "one fifth": 5,
    }
    if cue in fractional:
        denominator = Fraction(fractional[cue])
        return (
            value == denominator
            and use.operator == "/"
            and use.side == "right"
        ) or (
            value == 1 / denominator and use.operator == "*"
        )
    multipliers = {
        "twice": 2,
        "double": 2,
        "doubles": 2,
        "triple": 3,
        "triples": 3,
        "thrice": 3,
        "quadruple": 4,
        "quadruples": 4,
        "quintuple": 5,
        "quintuples": 5,
        "dozen": 12,
    }
    if cue in multipliers:
        return value == multipliers[cue] and use.operator == "*"
    if cue in {"square", "squared"}:
        return value == 2 and use.operator == "^" and use.side == "right"
    if cue in _CARDINALS:
        # A spelled-out cardinal is a plain quantity, so unlike "half" or
        # "twice" it carries no operator obligation -- "the past three months"
        # can be added, multiplied or divided by. The binding is still exact:
        # the cue grounds that value and no other.
        return value == _CARDINALS[cue]
    return False


def _span_problem(
    provenance: Provenance, question: str, *, label: str
) -> tuple[str | None, str]:
    if provenance.end > len(question):
        return (
            f"{label} span [{provenance.start}, {provenance.end}) exceeds "
            f"question length {len(question)}",
            "",
        )
    span = question[provenance.start : provenance.end]
    if span != provenance.text:
        return (
            f"{label} span text {provenance.text!r} does not match "
            f"question[{provenance.start}:{provenance.end}] == {span!r}",
            span,
        )
    return None, span


def literal_grounding_problem(
    item: RelationLiteral,
    question: str,
    label: str,
    use: LiteralUse | None = None,
) -> str | None:
    """Return a concrete rejection reason, or ``None`` when grounded."""

    provenance = item.provenance
    if provenance.kind is ProvenanceKind.QUESTION_SPAN:
        problem, _ = _span_problem(provenance, question, label=label)
        if problem is not None:
            return problem
        for token in NUMBER_TOKEN_RE.findall(provenance.text):
            try:
                if parse_number(token) == item.value:
                    return None
            except IRValueError:  # pragma: no cover - regex guarantees parse
                continue
        return (
            f"{label} question span {provenance.text!r} contains no number "
            f"equal to {format_number(item.value)}"
        )

    if provenance.kind is ProvenanceKind.LEXICAL_CONSTANT:
        problem, span = _span_problem(provenance, question, label=label)
        if problem is not None:
            return problem
        cue = " ".join(span.casefold().replace("-", " ").split())
        allowed = LEXICAL_CONSTANTS.get(cue)
        if allowed is None:
            return f"{label} uses unrecognized lexical constant {span!r}"
        if item.value not in allowed:
            expected = ", ".join(format_number(v) for v in sorted(allowed))
            return (
                f"{label} lexical constant {span!r} cannot ground "
                f"{format_number(item.value)} (allowed: {expected})"
            )
        if use is not None and not _lexical_use_compatible(
            cue, item.value, use
        ):
            return (
                f"{label} lexical constant {span!r} is incompatible with "
                f"operator role {use.operator!r}/{use.side!r}"
            )
        return None

    if provenance.kind in {
        ProvenanceKind.UNIT_CONVERSION,
        ProvenanceKind.WORLD_CONSTANT,
    }:
        if (provenance.note or "").startswith("percent_fraction:"):
            problem, span = _span_problem(provenance, question, label=label)
            if problem is not None:
                return problem
            if _percent_fraction_span(item.value, span) is None:
                return (
                    f"{label} percent_fraction span {span!r} does not state "
                    f"{format_number(item.value * 100)}%"
                )
            return None

        contract = CONSTANT_CONTRACTS.get(provenance.note)
        if contract is None:
            return (
                f"{label} uses non-allowlisted constant contract "
                f"{provenance.note!r}"
            )
        expected, cues = contract
        if item.value != expected:
            return (
                f"{label} contract {provenance.note!r} requires "
                f"{format_number(expected)}, got {format_number(item.value)}"
            )
        folded = question.casefold()
        if provenance.note == "percent_base":
            if "percent" not in folded and "%" not in question:
                return f"{label} percent_base has no percent cue in question"
        elif any(cue not in folded for cue in cues):
            return (
                f"{label} contract {provenance.note!r} lacks question cues "
                f"{cues!r}"
            )
        return None

    return f"{label} uses unsupported provenance kind {provenance.kind!r}"
