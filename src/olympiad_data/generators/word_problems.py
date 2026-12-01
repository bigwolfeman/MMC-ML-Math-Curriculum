#!/usr/bin/env python3
"""GSM8K-style word problems with relationship-explicit symbolic proof-state traces.

WHY THIS STAGE EXISTS
---------------------
The d512 model has an intact arithmetic/compute circuit (~0.99 gen_em on olympiad math) but no
natural-language -> symbolic-setup circuit. Fed a word problem it drops into template-fill mode:
it grabs numbers positionally (`given: b = 100`), throws away the RELATIONSHIP, and fabricates
arithmetic (`3000 / 2 = 5000`). This stage builds the missing extraction circuit and routes its
output into the existing compute circuit.

THE CONTRACT
------------
- QUESTION: heavily varied surface form (entity names, relationship phrasings, question verbs).
  Referential consistency (the same entity reused across a sentence) is managed here, NOT via the
  {{PERSON}} spinner slot, because the spinner fills repeated slots independently.
- TRACE: canonical symbolic proof-state DSL. Every derived quantity is a `given:` line that states
  its RELATIONSHIP to earlier variables (this is the signal the collapsed SFT dropped). Arithmetic
  is then reduced ONE operation per line, fully substituted (var = numbers = result), so it routes
  through the mastered compute circuit instead of fabricating.
- Correct-by-construction: every number in the trace is computed in Python; nothing is guessed.

Many surface forms mapping to one canonical extraction is exactly what teaches robust parsing
(the WGS->SGS jump). Emitted format (via ProblemFormatter, structured mode):

    <question>
    <|S|>
    <|0|> given: a = 3,000
    <|1|> given: b = a ÷ 2 + 100
    <|2|> goal: b + 1,000
    <|3|> b = 3,000 ÷ 2 + 100
    <|4|> b = 1,500 + 100
    <|5|> b = 1,600
    <|6|> d = b + 1,000 = 1,600 + 1,000 = 2,600
    <|7|> check: 2,600
    <|8|> answer: 2,600
    <|/S|>
    <|A|>
    2,600
    <|/A|>
"""
from __future__ import annotations

import random
from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Any, Callable, Dict, List, Optional, Tuple

from olympiad_data.generators.base import Domain, Problem, ProblemGenerator, ReasoningStep
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_notation import MINUS as _MINUS

# Canonical scratch symbols (UTF-8; proper minus U+2212, not hyphen). Zero natural language in
# traces per the generator SNR rule.
_TIMES = "×"
_DIV = "÷"
_PLUS = "+"

STAGE_ID = "2.95"  # arithmetic word-problem / extraction bridge (fresh id, no curriculum collision)


# ── entity pools (managed here for referential consistency) ──────────────────────────────
_NAMES = (
    "Natalia", "James", "Marco", "Priya", "Wendi", "Kylar", "Toulouse", "Carla", "Devin",
    "Aisha", "Bruno", "Lena", "Omar", "Sofia", "Hassan", "Greta", "Yuki", "Tariq", "Nadia",
    "Felix",
)
_ITEMS = (
    "clips", "apples", "books", "coins", "marbles", "stamps", "cards", "cookies", "pencils",
    "tickets", "stickers", "shells", "blocks", "beads", "buttons", "ribbons",
)
_FRAC_WORD = {2: "half", 3: "a third", 4: "a quarter", 5: "a fifth"}


def _n(x: int) -> str:
    """Comma-grouped integer, matching the scratch convention (e.g. 6,900)."""
    return f"{int(x):,}"


def _step(content: str, op: str) -> ReasoningStep:
    return ReasoningStep(content=content, operation=op)


# ── relationship families ─────────────────────────────────────────────────────────────────
# Each family returns (question, steps, answer_str, numeric_answer). All arithmetic is computed
# in Python; the trace echoes those exact values.

def _f_sum_two(rng: random.Random):
    n1, n2 = rng.sample(_NAMES, 2)
    item = rng.choice(_ITEMS)
    a = rng.randint(12, 480)
    b = rng.randint(12, 480)
    y = a + b
    q = rng.choice((
        f"{n1} has {_n(a)} {item} and {n2} has {_n(b)} {item}. How many {item} do they have together?",
        f"{n1} counted {_n(a)} {item}; {n2} counted {_n(b)}. How many {item} are there in total?",
        f"One box holds {_n(a)} {item} and another holds {_n(b)}. Find the total number of {item}.",
    ))
    steps = (
        _step(f"given: a = {_n(a)}", "given"),
        _step(f"given: b = {_n(b)}", "given"),
        _step("goal: a + b", "goal"),
        _step(f"a {_PLUS} b = {_n(a)} {_PLUS} {_n(b)} = {_n(y)}", "compute"),
        _step(f"check: {_n(y)}", "check"),
        _step(f"answer: {_n(y)}", "answer"),
    )
    return q, steps, _n(y), float(y)


def _f_k_more(rng: random.Random):
    n1, n2 = rng.sample(_NAMES, 2)
    item = rng.choice(_ITEMS)
    a = rng.randint(8, 400)
    k = rng.randint(2, 90)
    y = a + k
    q = rng.choice((
        f"{n1} has {_n(a)} {item}. {n2} has {k} more {item} than {n1}. How many {item} does {n2} have?",
        f"{n1} collected {_n(a)} {item}, and {n2} collected {k} more than {n1}. How many {item} did {n2} collect?",
        f"{n2} has {k} more {item} than {n1}, who has {_n(a)}. How many {item} does {n2} have?",
    ))
    steps = (
        _step(f"given: a = {_n(a)}", "given"),
        _step(f"given: b = a {_PLUS} {k}", "given"),
        _step("goal: b", "goal"),
        _step(f"b = {_n(a)} {_PLUS} {k} = {_n(y)}", "compute"),
        _step(f"check: {_n(y)}", "check"),
        _step(f"answer: {_n(y)}", "answer"),
    )
    return q, steps, _n(y), float(y)


def _f_k_less(rng: random.Random):
    n1, n2 = rng.sample(_NAMES, 2)
    item = rng.choice(_ITEMS)
    a = rng.randint(40, 500)
    k = rng.randint(2, min(90, a - 1))
    y = a - k
    q = rng.choice((
        f"{n1} has {_n(a)} {item}. {n2} has {k} fewer {item} than {n1}. How many {item} does {n2} have?",
        f"{n1} started with {_n(a)} {item} and gave away {k}. How many {item} does {n1} have left?",
        f"{n2} has {k} fewer {item} than {n1}, who has {_n(a)}. How many {item} does {n2} have?",
    ))
    steps = (
        _step(f"given: a = {_n(a)}", "given"),
        _step(f"given: b = a {_MINUS} {k}", "given"),
        _step("goal: b", "goal"),
        _step(f"b = {_n(a)} {_MINUS} {k} = {_n(y)}", "compute"),
        _step(f"check: {_n(y)}", "check"),
        _step(f"answer: {_n(y)}", "answer"),
    )
    return q, steps, _n(y), float(y)


def _f_times(rng: random.Random):
    n1, n2 = rng.sample(_NAMES, 2)
    item = rng.choice(_ITEMS)
    a = rng.randint(6, 250)
    k = rng.randint(2, 8)
    y = a * k
    q = rng.choice((
        f"{n1} has {_n(a)} {item}. {n2} has {k} times as many {item} as {n1}. How many {item} does {n2} have?",
        f"{n2} has {k} times the {item} that {n1} has. {n1} has {_n(a)} {item}. How many does {n2} have?",
        f"There are {_n(a)} {item} in the small crate and {k} times as many in the large crate. How many are in the large crate?",
    ))
    steps = (
        _step(f"given: a = {_n(a)}", "given"),
        _step(f"given: b = a {_TIMES} {k}", "given"),
        _step("goal: b", "goal"),
        _step(f"b = {_n(a)} {_TIMES} {k} = {_n(y)}", "compute"),
        _step(f"check: {_n(y)}", "check"),
        _step(f"answer: {_n(y)}", "answer"),
    )
    return q, steps, _n(y), float(y)


def _f_fraction_of(rng: random.Random):
    n1, n2 = rng.sample(_NAMES, 2)
    item = rng.choice(_ITEMS)
    d = rng.choice((2, 3, 4, 5))
    q_each = rng.randint(6, 160)
    a = q_each * d  # divisible by construction
    y = a // d
    fw = _FRAC_WORD[d]
    q = rng.choice((
        f"{n1} has {_n(a)} {item}. {n2} has {fw} as many {item} as {n1}. How many {item} does {n2} have?",
        f"{n2} has {fw} of the {item} that {n1} has. {n1} has {_n(a)}. How many does {n2} have?",
        f"A shelf holds {_n(a)} {item}; another holds {fw} as many. How many {item} are on the second shelf?",
    ))
    steps = (
        _step(f"given: a = {_n(a)}", "given"),
        _step(f"given: b = a {_DIV} {d}", "given"),
        _step("goal: b", "goal"),
        _step(f"b = {_n(a)} {_DIV} {d} = {_n(y)}", "compute"),
        _step(f"check: {_n(y)}", "check"),
        _step(f"answer: {_n(y)}", "answer"),
    )
    return q, steps, _n(y), float(y)


def _f_frac_plus_k(rng: random.Random):
    """Two-step: b = a ÷ d + k, then goal b (+ optional final add). The YouTube-style relation."""
    n1, n2 = rng.sample(_NAMES, 2)
    item = rng.choice(_ITEMS)
    d = rng.choice((2, 3, 4, 5))
    q_each = rng.randint(6, 180)
    a = q_each * d
    k = rng.randint(5, 200)
    half = a // d
    y = half + k
    fw = _FRAC_WORD[d]
    q = rng.choice((
        f"{n1} has {_n(a)} {item}. {n2} has {k} more than {fw} as many {item} as {n1}. How many {item} does {n2} have?",
        f"{n2} has {k} more than {fw} of what {n1} has. {n1} has {_n(a)} {item}. How many {item} does {n2} have?",
    ))
    steps = (
        _step(f"given: a = {_n(a)}", "given"),
        _step(f"given: b = a {_DIV} {d} {_PLUS} {k}", "given"),
        _step("goal: b", "goal"),
        _step(f"b = {_n(a)} {_DIV} {d} {_PLUS} {k}", "substitute"),
        _step(f"b = {_n(half)} {_PLUS} {k}", "reduce"),
        _step(f"b = {_n(y)}", "compute"),
        _step(f"check: {_n(y)}", "check"),
        _step(f"answer: {_n(y)}", "answer"),
    )
    return q, steps, _n(y), float(y)


def _f_profit_multiple(rng: random.Random):
    """Two-step: value = cost × m ; profit = value − cost."""
    n1 = rng.choice(_NAMES)
    item = rng.choice(("card", "figurine", "watch", "bike", "guitar", "painting", "console"))
    cost = rng.randint(20, 900)
    m = rng.choice((2, 3, 4, 5))
    value = cost * m
    profit = value - cost
    word = {2: "doubles", 3: "triples", 4: "quadruples", 5: "quintuples"}[m]
    q = rng.choice((
        f"{n1} buys a {item} for ${_n(cost)}, and its value {word}. How much profit would {n1} make by selling it?",
        f"{n1} pays ${_n(cost)} for a {item}. Its value {word}. What profit does {n1} make selling it?",
    ))
    steps = (
        _step(f"given: a = {_n(cost)}", "given"),
        _step(f"given: b = a {_TIMES} {m}", "given"),
        _step("goal: b − a", "goal"),
        _step(f"b = {_n(cost)} {_TIMES} {m} = {_n(value)}", "compute"),
        _step(f"b {_MINUS} a = {_n(value)} {_MINUS} {_n(cost)} = {_n(profit)}", "compute"),
        _step(f"check: {_n(profit)}", "check"),
        _step(f"answer: {_n(profit)}", "answer"),
    )
    return q, steps, _n(profit), float(profit)


def _f_rate_duration(rng: random.Random):
    """Two-step unit conversion: months = years × 12 ; total = rate × months."""
    n1 = rng.choice(_NAMES)
    thing = rng.choice(("tractor", "car", "loan", "piano", "boat"))
    rate = rng.randint(40, 400)
    years = rng.randint(2, 8)
    months = years * 12
    total = rate * months
    q = rng.choice((
        f"{n1} financed a {thing} with a monthly payment of ${_n(rate)} for {years} years and no interest. "
        f"How much did {n1} finance in total?",
        f"{n1} pays ${_n(rate)} per month on a {thing} for {years} years with no interest. "
        f"What is the total amount paid?",
    ))
    steps = (
        _step(f"given: a = {_n(rate)}", "given"),
        _step(f"given: b = {years}", "given"),
        _step(f"given: c = b {_TIMES} 12", "given"),
        _step("goal: a × c", "goal"),
        _step(f"c = {years} {_TIMES} 12 = {_n(months)}", "compute"),
        _step(f"a {_TIMES} c = {_n(rate)} {_TIMES} {_n(months)} = {_n(total)}", "compute"),
        _step(f"check: {_n(total)}", "check"),
        _step(f"answer: {_n(total)}", "answer"),
    )
    return q, steps, _n(total), float(total)


def _f_total_minus_parts(rng: random.Random):
    """Multi-step: rest of items share equal price. (total − p1 − p2) ÷ n_rest."""
    n1 = rng.choice(_NAMES)
    n_rest = rng.choice((3, 4, 5, 6))
    p1 = rng.randint(10, 95)
    p2 = rng.randint(10, 95)
    per = rng.randint(5, 90)
    total = p1 + p2 + per * n_rest
    n_items = n_rest + 2
    t1 = total - p1
    t2 = t1 - p2
    q = rng.choice((
        f"{n1} spent ${_n(total)} on {n_items} items. One cost ${_n(p1)} and another cost ${_n(p2)}. "
        f"If the other {n_rest} items were all the same price, how many dollars was one of those items?",
        f"{n1} paid ${_n(total)} for {n_items} items; two of them cost ${_n(p1)} and ${_n(p2)}. "
        f"The remaining {n_rest} items had equal price. What was the price of one of them?",
    ))
    steps = (
        _step(f"given: a = {_n(total)}", "given"),
        _step(f"given: b = {_n(p1)}", "given"),
        _step(f"given: c = {_n(p2)}", "given"),
        _step(f"given: n = {n_rest}", "given"),
        _step("goal: (a − b − c) ÷ n", "goal"),
        _step(f"d = a {_MINUS} b = {_n(total)} {_MINUS} {_n(p1)} = {_n(t1)}", "compute"),
        _step(f"e = d {_MINUS} c = {_n(t1)} {_MINUS} {_n(p2)} = {_n(t2)}", "compute"),
        _step(f"e {_DIV} n = {_n(t2)} {_DIV} {n_rest} = {_n(per)}", "compute"),
        _step(f"check: {_n(per)}", "check"),
        _step(f"answer: {_n(per)}", "answer"),
    )
    return q, steps, _n(per), float(per)


# family name -> builder ; weights favor the harder multi-step relations (the actual skill gap)
_FAMILIES: Dict[str, Callable[[random.Random], Tuple[str, Tuple[ReasoningStep, ...], str, float]]] = {
    "sum_two": _f_sum_two,
    "k_more": _f_k_more,
    "k_less": _f_k_less,
    "times": _f_times,
    "fraction_of": _f_fraction_of,
    "frac_plus_k": _f_frac_plus_k,
    "profit_multiple": _f_profit_multiple,
    "rate_duration": _f_rate_duration,
    "total_minus_parts": _f_total_minus_parts,
}
_WEIGHTS = {
    "sum_two": 1.0, "k_more": 1.0, "k_less": 1.0, "times": 1.0, "fraction_of": 1.0,
    "frac_plus_k": 2.0, "profit_multiple": 1.5, "rate_duration": 1.5, "total_minus_parts": 2.0,
}


@GeneratorRegistry.register("gsm_word_bridge")
class WordProblemBridgeGenerator(ProblemGenerator):
    """Natural-language word problems -> relationship-explicit symbolic traces (stage 2.95)."""

    @property
    def stage(self) -> str:
        return STAGE_ID

    @property
    def domain(self) -> Domain:
        return Domain.ALGEBRA

    @property
    def problem_types(self) -> List[str]:
        return list(_FAMILIES.keys())

    def generate(
        self,
        problem_type: Optional[str] = None,
        difficulty: float = 1.0,
        *,
        max_digits: Optional[int] = None,
        min_digits: Optional[int] = None,
        **kwargs: Any,
    ) -> Problem:
        rng: random.Random = kwargs.get("_rng", random)
        if problem_type is not None:
            if problem_type not in _FAMILIES:
                raise ValueError(
                    f"unsupported problem_type {problem_type!r}; expected one of {list(_FAMILIES)!r}"
                )
            name = problem_type
        else:
            names = list(_FAMILIES.keys())
            weights = [_WEIGHTS[n] for n in names]
            name = rng.choices(names, weights=weights, k=1)[0]

        question, steps, answer, numeric = _FAMILIES[name](rng)
        return Problem(
            question_template=question,
            steps=steps,
            answer=answer,
            stage=self.stage,
            domain=self.domain,
            problem_type=name,
            difficulty=1.0,
            numeric_answer=numeric,
            symbolic_answer=answer,
        )

    def generate_reasoning(self, problem_data: Dict[str, Any]) -> Tuple[ReasoningStep, ...]:
        # Steps are built inline in generate() (per-family), mirroring the algebra expansion family.
        return ()

    def validate(self, problem: Problem) -> bool:
        # Correct-by-construction: the numeric answer must match the final `answer:` step value.
        if not problem.steps:
            return False
        last = problem.steps[-1].content
        return last.startswith("answer:") and problem.answer in last


# ═════════════════════════════════════════════════════════════════════════════
# Native typed-IR emission (PLAN.md build-order item 4)
#
# The generator owns its relationship math, so it constructs the IRRecord
# DIRECTLY (facts with real question spans, relations, query) — never by
# reverse-engineering its own rendered text. The IR executor is the only
# thing that computes numbers; ``certify_ir`` is the only accept gate.
#
# Each family samples its values ONCE and renders TWO distinct question
# surfaces over the identical relation DAG, so the paired NATURAL /
# NATURAL_ALT views (olympiad_data.ir.views) are same-IR paraphrases with
# per-surface grounding spans.
# ═════════════════════════════════════════════════════════════════════════════

from olympiad_data.ir.executor import execute_record  # noqa: E402
from olympiad_data.ir.expr import literal_uses, parse_expression  # noqa: E402
from olympiad_data.ir.provenance import infer_literal_provenance  # noqa: E402
from olympiad_data.ir.schema import (  # noqa: E402
    Fact,
    IRRecord,
    Provenance,
    ProvenanceKind,
    Relation,
    RelationLiteral,
)
from olympiad_data.ir.values import format_number  # noqa: E402


class _QB:
    """Question builder that records the exact char span of every grounded
    number as it is interpolated — spans are exact by construction, never
    re-searched (two equal values in one question stay unambiguous)."""

    def __init__(self) -> None:
        self._parts: List[str] = []
        self._len = 0
        self.spans: Dict[str, Tuple[int, int, str]] = {}

    def txt(self, s: str) -> "_QB":
        self._parts.append(s)
        self._len += len(s)
        return self

    def num(self, fact_name: str, value: int) -> "_QB":
        s = _n(value)
        start = self._len
        self.txt(s)
        # first interpolation wins: a fact grounded once is grounded
        self.spans.setdefault(fact_name, (start, start + len(s), s))
        return self

    def build(self) -> str:
        return "".join(self._parts)


@dataclass(frozen=True, slots=True)
class IRSurfaces:
    """One sampled problem: primary certified-candidate record + an alternate
    question surface over the IDENTICAL relation DAG (may be None if the
    family has a single surface)."""

    family: str
    record: IRRecord
    alt: Optional[IRRecord]


def _mk_record(
    problem_id: str,
    qb: _QB,
    facts_spec: List[Tuple[str, int, Optional[str]]],
    relations: List[Tuple[str, str]],
    query: str,
) -> IRRecord:
    """Assemble a candidate IRRecord; the ANSWER comes from the executor, not
    from any hand computation in this module."""

    question = qb.build()
    facts = []
    for name, value, unit in facts_spec:
        start, end, text = qb.spans[name]
        facts.append(
            Fact(
                name=name,
                value=Fraction(value),
                unit=unit,
                provenance=Provenance(
                    ProvenanceKind.QUESTION_SPAN, start, end, text
                ),
            )
        )
    typed_relations = []
    for target, expression in relations:
        literal_bindings = []
        for use in literal_uses(parse_expression(expression)):
            provenance = infer_literal_provenance(
                use.value, question, use
            )
            if provenance is None:
                raise RuntimeError(
                    f"{problem_id}: relation {target!r} contains ungrounded "
                    f"literal {format_number(use.value)}"
                )
            literal_bindings.append(RelationLiteral(use.value, provenance))
        typed_relations.append(
            Relation(target, expression, tuple(literal_bindings))
        )

    record = IRRecord(
        problem_id=problem_id,
        natural_question=question,
        facts=tuple(facts),
        relations=tuple(typed_relations),
        query=query,
        proof_steps=(),
        answer="0",  # placeholder; replaced from the executor below
    )
    result = execute_record(record)
    if not result.ok:  # pragma: no cover - families are correct by construction
        raise RuntimeError(f"{problem_id}: relation DAG failed: {result.error}")
    return replace(
        record,
        answer=format_number(result.answer_value),
        proof_steps=tuple(s.numeric_line for s in result.steps),
    )


def _who(rng: random.Random) -> Tuple[str, str, str]:
    n1, n2 = rng.sample(_NAMES, 2)
    return n1, n2, rng.choice(_ITEMS)


# ── IR families ──────────────────────────────────────────────────────────────
# Each returns (facts_spec, relations, query, [surface builders]) where a
# surface builder is a zero-arg callable producing a _QB. Value ranges mirror
# the legacy stage-2.95 families so the NL distribution matches the proven
# bridge stage.


def _ir_sum_two(rng: random.Random, pid: str) -> IRSurfaces:
    n1, n2, item = _who(rng)
    a, b = rng.randint(12, 480), rng.randint(12, 480)
    fa, fb, total = f"{n1.lower()}_{item}", f"{n2.lower()}_{item}", f"total_{item}"
    facts = [(fa, a, item), (fb, b, item)]
    rels = [(total, f"{fa} + {fb}")]

    def s1() -> _QB:
        return (
            _QB().txt(f"{n1} has ").num(fa, a).txt(f" {item} and {n2} has ")
            .num(fb, b).txt(f" {item}. How many {item} do they have together?")
        )

    def s2() -> _QB:
        return (
            _QB().txt(f"{n1} counted ").num(fa, a).txt(f" {item}; {n2} counted ")
            .num(fb, b).txt(f". How many {item} are there in total?")
        )

    return IRSurfaces(
        "sum_two",
        _mk_record(pid, s1(), facts, rels, total),
        _mk_record(pid + "&alt", s2(), facts, rels, total),
    )


def _ir_k_more(rng: random.Random, pid: str) -> IRSurfaces:
    n1, n2, item = _who(rng)
    a, k = rng.randint(8, 400), rng.randint(2, 90)
    fa, fk, tgt = f"{n1.lower()}_{item}", "extra", f"{n2.lower()}_{item}"
    facts = [(fa, a, item), (fk, k, item)]
    rels = [(tgt, f"{fa} + {fk}")]

    def s1() -> _QB:
        return (
            _QB().txt(f"{n1} has ").num(fa, a).txt(f" {item}. {n2} has ")
            .num(fk, k).txt(f" more {item} than {n1}. How many {item} does {n2} have?")
        )

    def s2() -> _QB:
        return (
            _QB().txt(f"{n2} has ").num(fk, k).txt(f" more {item} than {n1}, who has ")
            .num(fa, a).txt(f". How many {item} does {n2} have?")
        )

    return IRSurfaces(
        "k_more",
        _mk_record(pid, s1(), facts, rels, tgt),
        _mk_record(pid + "&alt", s2(), facts, rels, tgt),
    )


def _ir_k_less(rng: random.Random, pid: str) -> IRSurfaces:
    n1, n2, item = _who(rng)
    a = rng.randint(40, 500)
    k = rng.randint(2, min(90, a - 1))
    fa, fk, tgt = f"{n1.lower()}_{item}", "fewer", f"{n2.lower()}_{item}"
    facts = [(fa, a, item), (fk, k, item)]
    rels = [(tgt, f"{fa} − {fk}")]

    def s1() -> _QB:
        return (
            _QB().txt(f"{n1} has ").num(fa, a).txt(f" {item}. {n2} has ")
            .num(fk, k).txt(f" fewer {item} than {n1}. How many {item} does {n2} have?")
        )

    def s2() -> _QB:
        return (
            _QB().txt(f"{n2} has ").num(fk, k).txt(f" fewer {item} than {n1}, who has ")
            .num(fa, a).txt(f". How many {item} does {n2} have?")
        )

    return IRSurfaces(
        "k_less",
        _mk_record(pid, s1(), facts, rels, tgt),
        _mk_record(pid + "&alt", s2(), facts, rels, tgt),
    )


def _ir_times(rng: random.Random, pid: str) -> IRSurfaces:
    n1, n2, item = _who(rng)
    a, k = rng.randint(6, 250), rng.randint(2, 8)
    fa, fk, tgt = f"{n1.lower()}_{item}", "factor", f"{n2.lower()}_{item}"
    facts = [(fa, a, item), (fk, k, None)]
    rels = [(tgt, f"{fa} × {fk}")]

    def s1() -> _QB:
        return (
            _QB().txt(f"{n1} has ").num(fa, a).txt(f" {item}. {n2} has ")
            .num(fk, k).txt(f" times as many {item} as {n1}. How many {item} does {n2} have?")
        )

    def s2() -> _QB:
        return (
            _QB().txt(f"{n2} has ").num(fk, k).txt(f" times the {item} that {n1} has. "
                                                   f"{n1} has ")
            .num(fa, a).txt(f" {item}. How many does {n2} have?")
        )

    return IRSurfaces(
        "times",
        _mk_record(pid, s1(), facts, rels, tgt),
        _mk_record(pid + "&alt", s2(), facts, rels, tgt),
    )


def _ir_fraction_of(rng: random.Random, pid: str) -> IRSurfaces:
    n1, n2, item = _who(rng)
    d = rng.choice((2, 3, 4, 5))
    a = rng.randint(6, 160) * d  # divisible by construction
    fa, tgt = f"{n1.lower()}_{item}", f"{n2.lower()}_{item}"
    fw = _FRAC_WORD[d]
    facts = [(fa, a, item)]
    # the divisor is a NUMBER-WORD ("half") — not in the question as digits,
    # so it stays a relation literal, never an ungrounded fact.
    rels = [(tgt, f"{fa} ÷ {d}")]

    def s1() -> _QB:
        return (
            _QB().txt(f"{n1} has ").num(fa, a)
            .txt(f" {item}. {n2} has {fw} as many {item} as {n1}. "
                 f"How many {item} does {n2} have?")
        )

    def s2() -> _QB:
        return (
            _QB().txt(f"{n2} has {fw} of the {item} that {n1} has. {n1} has ")
            .num(fa, a).txt(f". How many does {n2} have?")
        )

    return IRSurfaces(
        "fraction_of",
        _mk_record(pid, s1(), facts, rels, tgt),
        _mk_record(pid + "&alt", s2(), facts, rels, tgt),
    )


def _ir_frac_plus_k(rng: random.Random, pid: str) -> IRSurfaces:
    n1, n2, item = _who(rng)
    d = rng.choice((2, 3, 4, 5))
    a = rng.randint(6, 180) * d
    k = rng.randint(5, 200)
    fa, fk, part, tgt = f"{n1.lower()}_{item}", "extra", "share", f"{n2.lower()}_{item}"
    fw = _FRAC_WORD[d]
    facts = [(fa, a, item), (fk, k, item)]
    rels = [(part, f"{fa} ÷ {d}"), (tgt, f"{part} + {fk}")]

    def s1() -> _QB:
        return (
            _QB().txt(f"{n1} has ").num(fa, a).txt(f" {item}. {n2} has ")
            .num(fk, k).txt(f" more than {fw} as many {item} as {n1}. "
                            f"How many {item} does {n2} have?")
        )

    def s2() -> _QB:
        return (
            _QB().txt(f"{n2} has ").num(fk, k)
            .txt(f" more than {fw} of what {n1} has. {n1} has ")
            .num(fa, a).txt(f" {item}. How many {item} does {n2} have?")
        )

    return IRSurfaces(
        "frac_plus_k",
        _mk_record(pid, s1(), facts, rels, tgt),
        _mk_record(pid + "&alt", s2(), facts, rels, tgt),
    )


def _ir_profit_multiple(rng: random.Random, pid: str) -> IRSurfaces:
    n1 = rng.choice(_NAMES)
    item = rng.choice(("card", "figurine", "watch", "bike", "guitar", "painting", "console"))
    cost = rng.randint(20, 900)
    m = rng.choice((2, 3, 4, 5))
    word = {2: "doubles", 3: "triples", 4: "quadruples", 5: "quintuples"}[m]
    facts = [("cost", cost, "dollars")]
    # the multiple is a NUMBER-WORD ("triples") — relation literal.
    rels = [("value", f"cost × {m}"), ("profit", "value − cost")]

    def s1() -> _QB:
        return (
            _QB().txt(f"{n1} buys a {item} for $").num("cost", cost)
            .txt(f", and its value {word}. How much profit would {n1} make by selling it?")
        )

    def s2() -> _QB:
        return (
            _QB().txt(f"{n1} pays $").num("cost", cost)
            .txt(f" for a {item}. Its value {word}. What profit does {n1} make selling it?")
        )

    return IRSurfaces(
        "profit_multiple",
        _mk_record(pid, s1(), facts, rels, "profit"),
        _mk_record(pid + "&alt", s2(), facts, rels, "profit"),
    )


def _ir_rate_duration(rng: random.Random, pid: str) -> IRSurfaces:
    n1 = rng.choice(_NAMES)
    thing = rng.choice(("tractor", "car", "loan", "piano", "boat"))
    rate, years = rng.randint(40, 400), rng.randint(2, 8)
    facts = [("rate", rate, "dollars"), ("years", years, "years")]
    # 12 months/year is background knowledge — a relation literal.
    rels = [("months", "years × 12"), ("total", "rate × months")]

    def s1() -> _QB:
        return (
            _QB().txt(f"{n1} financed a {thing} with a monthly payment of $")
            .num("rate", rate).txt(" for ").num("years", years)
            .txt(f" years and no interest. How much did {n1} finance in total?")
        )

    def s2() -> _QB:
        return (
            _QB().txt(f"{n1} pays $").num("rate", rate)
            .txt(f" per month on a {thing} for ").num("years", years)
            .txt(" years with no interest. What is the total amount paid?")
        )

    return IRSurfaces(
        "rate_duration",
        _mk_record(pid, s1(), facts, rels, "total"),
        _mk_record(pid + "&alt", s2(), facts, rels, "total"),
    )


def _ir_total_minus_parts(rng: random.Random, pid: str) -> IRSurfaces:
    n1 = rng.choice(_NAMES)
    n_rest = rng.choice((3, 4, 5, 6))
    p1, p2, per = rng.randint(10, 95), rng.randint(10, 95), rng.randint(5, 90)
    total = p1 + p2 + per * n_rest
    n_items = n_rest + 2
    facts = [
        ("spent", total, "dollars"),
        ("first", p1, "dollars"),
        ("second", p2, "dollars"),
        ("others", n_rest, None),
    ]
    rels = [
        ("rest", "spent − first"),
        ("rest2", "rest − second"),
        ("each", "rest2 ÷ others"),
    ]

    def s1() -> _QB:
        return (
            _QB().txt(f"{n1} spent $").num("spent", total)
            .txt(f" on {n_items} items. One cost $").num("first", p1)
            .txt(" and another cost $").num("second", p2).txt(". If the other ")
            .num("others", n_rest)
            .txt(" items were all the same price, how many dollars was one of those items?")
        )

    def s2() -> _QB:
        return (
            _QB().txt(f"{n1} paid $").num("spent", total)
            .txt(f" for {n_items} items; two of them cost $").num("first", p1)
            .txt(" and $").num("second", p2).txt(". The remaining ")
            .num("others", n_rest)
            .txt(" items had equal price. What was the price of one of them?")
        )

    return IRSurfaces(
        "total_minus_parts",
        _mk_record(pid, s1(), facts, rels, "each"),
        _mk_record(pid + "&alt", s2(), facts, rels, "each"),
    )


_IR_FAMILIES: Dict[str, Callable[[random.Random, str], IRSurfaces]] = {
    "sum_two": _ir_sum_two,
    "k_more": _ir_k_more,
    "k_less": _ir_k_less,
    "times": _ir_times,
    "fraction_of": _ir_fraction_of,
    "frac_plus_k": _ir_frac_plus_k,
    "profit_multiple": _ir_profit_multiple,
    "rate_duration": _ir_rate_duration,
    "total_minus_parts": _ir_total_minus_parts,
}


def build_ir_problem(rng: random.Random, problem_id: str,
                     family: Optional[str] = None) -> IRSurfaces:
    """Sample one word problem as a typed-IR candidate (2 question surfaces
    over one relation DAG). The caller MUST still run ``certify_ir`` on both
    records and keep only accepted ones — this builds candidates, it does not
    certify."""

    if family is None:
        names = list(_IR_FAMILIES.keys())
        weights = [_WEIGHTS[n] for n in names]
        family = rng.choices(names, weights=weights, k=1)[0]
    elif family not in _IR_FAMILIES:
        raise ValueError(f"unknown IR family {family!r}")
    return _IR_FAMILIES[family](rng, problem_id)
