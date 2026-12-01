"""GSM8K calculator-annotation -> certified typed IR (PLAN.md build order #3).

GSM8K answers carry inline ``<<a op b = c>>`` calculator annotations that ARE the
executable arithmetic chain, e.g.::

    Natalia sold 48/2 = <<48/2=24>>24 clips in May.
    Natalia sold 48+24 = <<48+24=72>>72 clips altogether ...
    #### 72

We lift that chain into an :class:`~olympiad_data.ir.schema.IRRecord`:

- each ``<<a op b = c>>`` becomes one binary :class:`Relation` ``r{i} := a op b``;
- an operand is resolved, in priority order, to
    1. a grounded :class:`Fact` on an as-yet-unclaimed question span with that
       value — with a real question span for the grounding validator,
    2. a PRIOR relation target (if it equals an earlier step's result) — the DAG edge,
    3. a fact already built for that value (the same quantity referenced again),
    4. a typed relation literal only when an allowlisted lexical cue or unit
       contract grounds it (the ``2`` from "half", the ``60`` from an
       hour/minute conversion). Any other ungrounded operand rejects the row.
- ``query`` is the last relation target, ``answer`` is the ``#### N`` gold.

**D-20 (fixed 2026-08-11). Rule 1 used to be rule 2**, so a prior result won on
numeric coincidence and an operand the question states outright became a
self-reference. `gsm8k_train_1830`: ice costs "$3.00 for a pack of 10", 15 people
x 2 lb = 30 lb = 3 packs, and because the 3 packs equalled the $3 price the
converter emitted ``r2 := r1 × r1`` — packs times packs. 3 x 3 = 9 is the gold
answer, so every gate passed; the DERIVATION was nonsense. The counterfactual
pass then perturbed 15 -> 16 and shipped 10.24 where the answer is 9.60.

Two consequences of that fix, both deliberate:

* **Facts are keyed by SPAN, not by value.** "Lynne bought 7 books ... each book
  cost 7$" used to collapse into one fact, so ``r1 := r0 × a`` multiplied a book
  count by a book count. Distinct spans now give distinct facts, which is what
  makes value perturbation sound: moving the book count must not move the price.
* **A row whose question states a number that nothing consumes is REJECTED.**
  That is the "every given consumed" property the IR design called for. It is
  also the residual signature of this same bug: if the chain really needed that
  number, some operand should have grounded on it.

Per PLAN.md we **reject** (return ``None`` / fail certification) rather than paper over a
chain that does not certify — no appending the gold answer to an unexecutable program.
Certification itself is delegated to :func:`olympiad_data.ir.validators.certify_ir`; this
module only *builds* candidate records.
"""

from __future__ import annotations

import re
from dataclasses import replace
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

from olympiad_data.ir.executor import derive_proof_steps
from olympiad_data.ir.expr import IRSyntaxError, literal_uses, parse_expression
from olympiad_data.ir.provenance import infer_literal_provenance
from olympiad_data.ir.schema import (
    Fact,
    IRRecord,
    IRSchemaError,
    Provenance,
    ProvenanceKind,
    Relation,
    RelationLiteral,
)
from olympiad_data.ir.values import IRValueError, format_number, parse_number

__all__ = ["gsm8k_to_ir", "parse_calc_steps", "gold_answer", "GSM8KConversionError"]


class GSM8KConversionError(ValueError):
    """The GSM8K row could not be lifted into a candidate IR (not a certify failure)."""


# <<EXPR = RESULT>> — EXPR is a full (possibly n-ary, parenthesized) arithmetic
# expression, e.g. <<100-50-30-15=5>> or <<70/100*800=560>>. Binary-only parsing
# silently drops n-ary steps and breaks the chain, so we lift the WHOLE left side.
_CALC = re.compile(r"<<\s*([^=<>]+?)\s*=\s*(-?[\d,]*\.?\d+)\s*>>")
# a numeric token inside a calc expression. UNSIGNED on purpose: in "100-50" the "-"
# is a subtraction operator, not a sign — consuming it would make "-50" fail to match
# the prior result 50 and silently become a literal. The `\.\d+` alt catches GSM8K's
# leading-dot decimals ("12*.5"), else the "." orphans and the expr fails to parse.
_EXPRNUM = re.compile(r"\d[\d,]*(?:\.\d+)?|\.\d+")
# only + - * / % ( ) . , digits and whitespace are a pure-arithmetic LHS; anything
# else (a variable like p, a stray word) means the step is algebraic → out of scope.
_ARITH_ONLY = re.compile(r"^[\d\s.,+\-*/%()]+$")
# a numeric token in the QUESTION, with a word-boundary so "48" inside "480" is not matched.
_QNUM = re.compile(r"(?<![\d.])-?(?:\d[\d,]*(?:\.\d+)?|\.\d+)(?!\d)")
# identifier-safe noun candidate for a fact name
_WORD = re.compile(r"[A-Za-z][A-Za-z_]{2,}")
_STOP = {
    "the", "and", "for", "her", "his", "she", "him", "they", "them", "then", "than",
    "many", "much", "how", "did", "does", "was", "were", "are", "has", "have", "had",
    "sold", "each", "per", "half", "twice", "total", "altogether", "some", "more",
    # Prepositions and function words the noun search kept landing on: the base
    # pool carried `given: from = 56` and `given: with = 21`. Names are cosmetic
    # (grounding is checked on value and span) but a preposition as a variable
    # name is noise wherever the raw IR is read.
    "from", "with", "into", "onto", "over", "under", "after", "before", "about",
    "between", "during", "through", "within", "without", "than", "that", "this",
    "these", "those", "there", "their", "what", "which", "when", "will", "would",
    "can", "could", "should", "also", "only", "just", "very", "left", "less",
    "fewer", "another", "other", "same", "every", "both", "all", "any", "one",
}


def gold_answer(answer: str) -> Optional[str]:
    if "####" not in answer:
        return None
    return answer.split("####")[-1].strip()


def parse_calc_steps(answer: str) -> List[Tuple[str, Fraction]]:
    """Ordered ``(lhs_expr, result)`` from every ``<<expr = result>>`` annotation.

    ``lhs_expr`` is the raw arithmetic left side (``×``/``÷`` normalized to ASCII),
    kept whole so n-ary/parenthesized steps survive. Steps whose LHS is not pure
    arithmetic (contains a variable) are dropped."""
    steps: List[Tuple[str, Fraction]] = []
    for m in _CALC.finditer(answer):
        lhs, c_s = m.groups()
        lhs = lhs.replace("x", "*").replace("×", "*").replace("÷", "/").strip()
        lhs = lhs.lstrip("+").strip()  # GSM8K factors a var out: "<<+30+46=76>>"
        if not lhs or not _ARITH_ONLY.match(lhs):
            continue
        try:
            c = parse_number(c_s)
        except IRValueError:
            continue
        steps.append((lhs, c))
    return steps


def _question_numbers(question: str) -> List[Tuple[Fraction, int, int, str]]:
    out: List[Tuple[Fraction, int, int, str]] = []
    for m in _QNUM.finditer(question):
        try:
            out.append((parse_number(m.group(0)), m.start(), m.end(), m.group(0)))
        except IRValueError:
            continue
    return out


def _noun_near(question: str, span_start: int, span_end: int, used: set) -> Optional[str]:
    """A short, unique identifier from the first content word after (else before) the
    number span — purely for readability; grounding is checked on the value/span, not
    the name."""
    after = _WORD.findall(question[span_end : span_end + 40])
    before = list(reversed(_WORD.findall(question[max(0, span_start - 40) : span_start])))
    for w in after + before:
        name = w.lower()
        if name in _STOP or name in used:
            continue
        return name
    return None


def _valid_ident(name: str) -> bool:
    return bool(re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", name))


def gsm8k_to_ir(question: str, answer: str, problem_id: str) -> IRRecord:
    """Build a CANDIDATE IRRecord from a GSM8K row. Raises GSM8KConversionError if the
    row has no usable chain / gold; the caller must still run ``certify_ir`` — a returned
    record is *structurally* buildable, not yet certified."""
    question = question.strip()
    steps = parse_calc_steps(answer)
    if not steps:
        raise GSM8KConversionError("no <<calc>> annotations")
    gold_s = gold_answer(answer)
    if gold_s is None:
        raise GSM8KConversionError("no #### gold answer")
    try:
        gold = parse_number(gold_s)
    except IRValueError as exc:
        raise GSM8KConversionError(f"ungradeable gold {gold_s!r}") from exc

    qnums = _question_numbers(question)
    used_names: set = set()
    facts: List[Fact] = []
    claimed_spans: set = set()          # indices into `qnums` already bound
    result_name: Dict[Fraction, str] = {}
    relations: List[Relation] = []

    def _free_span(val: Fraction) -> Optional[int]:
        """Index of a question span stating ``val`` that no fact has claimed."""

        for index, (v, _s, _e, _t) in enumerate(qnums):
            if v == val and index not in claimed_spans:
                return index
        return None

    def claim_span(index: int) -> str:
        """Build a fact on a specific question span."""

        _v, start, end, text = qnums[index]
        claimed_spans.add(index)
        name = _noun_near(question, start, end, used_names)
        if name is None or not _valid_ident(name):
            name = f"v{len(facts)}"
            while name in used_names:
                name += "_"
        used_names.add(name)
        fact = Fact(
            name=name,
            value=qnums[index][0],
            provenance=Provenance(ProvenanceKind.QUESTION_SPAN, start, end, text),
        )
        facts.append(fact)
        return name

    def existing_fact(val: Fraction) -> Optional[str]:
        for fact in facts:
            if fact.value == val:
                return fact.name
        return None

    for i, (lhs, c) in enumerate(steps):
        unresolved_values: List[Fraction] = []

        def resolve_token(m: "re.Match[str]") -> str:
            val = parse_number(m.group(0))
            # A question span nobody has claimed outranks a prior result whose
            # value merely coincides. This ordering IS the D-20 fix: the old
            # code took the DAG edge first and silently discarded the number the
            # question actually stated.
            free = _free_span(val)
            if free is not None:
                return claim_span(free)
            if val in result_name:               # DAG edge to a prior step
                return result_name[val]
            name = existing_fact(val)            # same quantity, referenced again
            if name is not None:
                return name
            unresolved_values.append(val)
            return format_number(val)

        expr = _EXPRNUM.sub(resolve_token, lhs)
        tgt = f"r{i}"
        try:
            uses = literal_uses(parse_expression(expr))
            if tuple(use.value for use in uses) != tuple(unresolved_values):
                raise GSM8KConversionError(
                    f"step {i} literal normalization changed source values"
                )
            literal_bindings = []
            for use in uses:
                provenance = infer_literal_provenance(
                    use.value, question, use
                )
                if provenance is None:
                    raise GSM8KConversionError(
                        f"ungrounded relation literal "
                        f"{format_number(use.value)} in step {i}"
                    )
                literal_bindings.append(
                    RelationLiteral(use.value, provenance)
                )
            relations.append(
                Relation(tgt, expr, tuple(literal_bindings))
            )  # canonicalizes/validates syntax and literal binding order
        except (IRSyntaxError, IRSchemaError) as exc:
            raise GSM8KConversionError(
                f"step {i} expr {expr!r} not valid arithmetic: {exc}"
            ) from exc
        result_name[c] = tgt

    # Every given consumed. A number the question states that no fact and no
    # relation literal uses means the chain did not read the question it claims
    # to read -- the residual signature of D-20. Reject rather than paper over.
    consumed = {fact.value for fact in facts}
    for relation in relations:
        consumed.update(
            use.value for use in literal_uses(parse_expression(relation.expression))
        )
    unconsumed = sorted(
        {value for value, _s, _e, _t in qnums} - consumed
    )
    if unconsumed:
        raise GSM8KConversionError(
            "question states "
            + ", ".join(format_number(value) for value in unconsumed[:3])
            + " but no fact or literal uses it"
        )

    query = relations[-1].target
    record = IRRecord(
        problem_id=problem_id,
        natural_question=question,
        facts=tuple(facts),
        relations=tuple(relations),
        query=query,
        proof_steps=(),
        answer=format_number(gold),
    )
    return replace(record, proof_steps=derive_proof_steps(record))
