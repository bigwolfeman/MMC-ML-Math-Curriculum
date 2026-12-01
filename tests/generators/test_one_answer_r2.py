"""maintainer ruling R-2 (2026-10-05), "one answer, not 2": every 34.3 and 38.2-38.6 question has exactly one correct
answer (repair queue D-40, D-41; R1 lifted for `boolean_logic._b_equiv_implication` and `groups._b_axiom_audit`).

Before R-2 (seeds 1-400, `ignored/spec03/w-r2/measure.py`):
- 34.3 reported the first mismatching row in an order the question never stated (138 draws had 2 or more), the
  variant name the question stated decided the verdict on 388 of 400 draws, and 256 draws held a constant
  subformula (`(!Q&Q)`) or a one-letter phi (and, among the first R-2 draws, 71 of 359 an idempotent `(Q&Q)`).
- 38.3 reported the first failing axiom and its least witness in an unstated order (123 draws depended on it),
  and every `group` draw (62.5%) was the addition table of Z_n.

Each test reads the QUESTION text, never `cert_payload`, and recomputes the answer by its own route, so a question
that stops stating its rule, or an answer that follows another rule, fails here even when the generator agrees
with itself.
"""
from __future__ import annotations

import itertools
import json
import random
import re
from collections import Counter

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.core.boolean_expr import eval_expr, parse_expr, variables
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 600


def _draws(stage: str) -> list:
    (name,) = GeneratorRegistry.for_stage(stage, instantiate=False)
    gen = GeneratorRegistry.get(name)
    return [gen.generate(_rng=random.Random(seed)) for seed in range(DRAWS)]


@pytest.fixture(scope="module")
def draws_34():
    return _draws("34.3")


# ---------------------------------------------------------------- 34.3

ORDER_34 = ("If they are equivalent, give the number of rows where φ is true; if not, give the number of rows where "
            "they differ and the first of them, with rows ordered by P, then Q, false before true.")
CLAIM = re.compile(r"ψ is proposed as the (converse|inverse|contrapositive|material) of φ\.")


def _asks(q: str) -> bool:
    """The shared `_spin` frame "Decide this implication variants. Values: ..." asks nothing (D-63, B-3); it is
    outside the builder R-2 reaches, and the tool lane excludes it."""
    return not q.startswith("Decide this")


def _formulas(q: str) -> tuple:
    m = re.search(r"φ=(\S+), ψ=(\S+?)\.$", q)
    assert m, q
    return m.group(1), m.group(2)


def _rows(phi: str, psi: str) -> list:
    """(P, Q, phi, psi) in the order the question states: by P, then Q, false before true."""
    return [(p, q, eval_expr(phi, {"P": p, "Q": q}), eval_expr(psi, {"P": p, "Q": q}))
            for p in (False, True) for q in (False, True)]


def test_34_3_every_asking_question_states_what_the_answer_holds_and_the_row_order(draws_34):
    asking = [p for p in draws_34 if _asks(p.question_template)]
    assert len(asking) > 0.8 * DRAWS
    for p in asking:
        q = p.question_template
        assert ORDER_34 in q and CLAIM.search(q), q
    assert all(re.search(r"\d", p.question_template) is None for p in draws_34)  # the order is in words (L30)


def test_34_3_the_answer_is_the_one_the_question_asks_for(draws_34):
    for p in draws_34:
        phi, psi = _formulas(p.question_template)
        rows = _rows(phi, psi)
        differ = [(a, b) for a, b, x, y in rows if x != y]
        if not differ:
            expected = f"equivalent,trues={sum(x for _, _, x, _ in rows)}"
        else:
            a, b = differ[0]
            expected = f"not_equivalent,mismatches={len(differ)},wit=P={int(a)},Q={int(b)}"
        assert p.answer == expected, (p.question_template, p.answer, expected)


def test_34_3_the_claimed_name_does_not_decide_the_verdict(draws_34):
    by_claim: dict = {}
    for p in draws_34:
        m = CLAIM.search(p.question_template)
        if m:
            by_claim.setdefault(m.group(1), Counter())[p.answer.split(",")[0]] += 1
    assert set(by_claim) == {"converse", "inverse", "contrapositive", "material"}
    for claim, verdicts in by_claim.items():
        share = verdicts["equivalent"] / sum(verdicts.values())
        assert 0.35 <= share <= 0.65, (claim, dict(verdicts))
    named = sum(sum(c.values()) for c in by_claim.values())
    guessed = sum(max(c.values()) for c in by_claim.values())
    prior = max(sum((c for c in by_claim.values()), Counter()).values())
    assert guessed <= prior + 0.05 * named, (guessed, prior, named)


def _nodes(node):
    yield node
    if node[0] == "not":
        yield from _nodes(node[1])
    elif node[0] not in ("var", "const"):
        yield from _nodes(node[1])
        yield from _nodes(node[2])


def test_34_3_no_formula_is_degenerate(draws_34):
    for p in draws_34:
        phi, psi = _formulas(p.question_template)
        assert set(variables(phi)) == {"P", "Q"}, p.question_template
        rows = [{"P": a, "Q": b} for a, b in itertools.product((False, True), repeat=2)]
        for text in (phi, psi):
            for node in _nodes(parse_expr(text)):
                assert len({eval_expr(node, r) for r in rows}) == 2, (text, node, p.question_template)
                if node[0] not in ("var", "const", "not"):  # no `(Q&Q)`: one operand written twice
                    assert node[1] != node[2], (text, node, p.question_template)


def test_34_3_no_answer_dominates_and_every_count_is_reached(draws_34):
    answers = Counter(p.answer for p in draws_34)
    assert max(answers.values()) <= 0.25 * DRAWS, answers.most_common(3)
    assert {a for a in answers if a.startswith("equivalent")} == {f"equivalent,trues={k}" for k in (1, 2, 3)}
    assert {int(re.search(r"mismatches=(\d)", a).group(1)) for a in answers if a.startswith("not")} == {2, 3, 4}


# ---------------------------------------------------------------- 38.2-38.6

STAGES_38 = ("38.2", "38.3", "38.4", "38.5", "38.6")
ORDER_38 = ("Check closure, an identity, inverses and associativity in that order. If all four hold, report that T "
            "is a group and give its order; otherwise report the first axiom that fails and its least failing pair "
            "(closure), element (inverses) or triple (associativity), in lexicographic order.")


@pytest.fixture(scope="module")
def draws_38():
    return {stage: _draws(stage) for stage in STAGES_38}


def _table(q: str) -> tuple:
    n = int(re.search(r"Z_(\d+), T=", q).group(1))
    return n, json.loads(re.search(r"T=(\[\[[\d,\[\]]*\]\])\.$", q).group(1))


def _audit_by_sets(n: int, t: list) -> str:
    """The answer the question asks for, by failing SETS and their minima (the generator searches with early
    exits; this route builds every failing set first)."""
    Z = range(n)
    outside = {(a, b) for a in Z for b in Z if t[a][b] not in Z}
    if outside:
        return "fails:closure@({},{})".format(*min(outside))
    identities = {e for e in Z if all(t[e][x] == x and t[x][e] == x for x in Z)}
    if not identities:
        return "fails:identity"
    (e,) = identities
    no_inverse = {x for x in Z if not {y for y in Z if t[x][y] == e} & {y for y in Z if t[y][x] == e}}
    if no_inverse:
        return f"fails:inverse@{min(no_inverse)}"
    bad = {(a, b, c) for a, b, c in itertools.product(Z, repeat=3) if t[t[a][b]][c] != t[a][t[b][c]]}
    if bad:
        return "fails:assoc@({},{},{})".format(*min(bad))
    return f"group;n={n}"


@pytest.mark.parametrize("stage", STAGES_38)
def test_38_every_question_states_the_check_order_and_the_witness_rule(draws_38, stage):
    for p in draws_38[stage]:
        assert ORDER_38 in p.question_template, p.question_template
        assert re.findall(r"\d", p.question_template.split("Z_")[0]) == [], p.question_template


@pytest.mark.parametrize("stage", STAGES_38)
def test_38_the_answer_is_the_one_the_question_asks_for(draws_38, stage):
    for p in draws_38[stage]:
        assert p.answer == _audit_by_sets(*_table(p.question_template)), p.question_template


@pytest.mark.parametrize("stage", STAGES_38)
def test_38_groups_are_not_only_the_addition_table(draws_38, stage):
    groups = [_table(p.question_template) for p in draws_38[stage] if p.answer.startswith("group")]
    added = [t for n, t in groups if t == [[(i + j) % n for j in range(n)] for i in range(n)]]
    klein = [t for n, t in groups if n == 4 and len({t[x][x] for x in range(4)}) == 1]
    identities = {next(e for e in range(n) if t[e] == list(range(n))) for n, t in groups}
    assert len(added) < 0.3 * len(groups), (len(added), len(groups))
    assert klein and len(identities) >= 3, (len(klein), identities)
    assert len({json.dumps(t) for _, t in groups}) >= 30


@pytest.mark.parametrize("stage", STAGES_38)
def test_38_the_verdict_is_near_one_half(draws_38, stage):
    share = sum(p.answer.startswith("group") for p in draws_38[stage]) / DRAWS
    assert 0.42 <= share <= 0.58, share


@pytest.mark.parametrize("stage,identity", [("38.2", True), ("38.3", False), ("38.4", False), ("38.5", True),
                                            ("38.6", True)])
def test_38_every_axiom_fails_somewhere_and_identity_only_in_the_general_audits(draws_38, stage, identity):
    kinds = Counter(p.answer.split("@")[0].split(";")[0] for p in draws_38[stage])
    assert {"fails:closure", "fails:inverse", "fails:assoc", "group"} <= set(kinds), kinds
    assert ("fails:identity" in kinds) is identity, kinds
