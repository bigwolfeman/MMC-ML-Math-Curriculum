"""24.4 must DERIVE `4*k*a*b`, never be handed it (repair queue entry D-3).

24.4 teaches a two-step forward rewrite chain: expand
`(a+k*b)^2 - (a-k*b)^2`, certify each edge, land on `4*k*a*b`. That final
monomial is the answer, and answer tokens carry 10-15x weight -- so if it is
recoverable from the question by copying, the cheapest way to cut loss is the
copy and the expansion never becomes causally necessary. `final_answer_exactness`
is also a live RL reward route, where the same copy is directly reward-hackable.

Two leaks were live here and BOTH are guarded below, because the obvious test
catches neither:

* `given:` stated `"{lhs} = {target}"`, handing over the RHS as a premise.
* All eight question templates interpolated `4{k}ab` -- literal `4` and literal
  `k` juxtaposed with no operator. So the question stated the answer *and*
  stated it wrong: k=8 rendered `48ab` where the identity gives `32ab`, i.e.
  every draw asked the model to certify a false equation.

The naive check -- `str(answer) in question` -- passes on BOTH of those, because
the answer carries `*` separators (`4*8*a*b`) that the question form does not.
That is the undercount CLAUDE.md records for the corpus-wide leak scan. These
tests therefore compare on a punctuation-stripped normal form, which is what a
tokenizer-level copy circuit effectively sees.

Falsified 2026-08-01 by reverting the builder on disk: 3 of these 5 tests fail
(normalised leak at 20000/20000 draws, `given:` leak, and the false-identity
check reporting `48ab != 32ab`).
"""
from __future__ import annotations

import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.certification.oracles._exact_expr import ExactExprError, polynomial
from olympiad_data.generators.registry import GeneratorRegistry

STAGE = "24.4"
DRAWS = 4_000


def _generator():
    names = GeneratorRegistry.for_stage(STAGE, instantiate=False)
    assert names, f"{STAGE} has no registered generator"
    return GeneratorRegistry.get(names[0])


def _squash(text: str) -> str:
    """Punctuation-free normal form: `4*8*a*b` and `48ab` both become `48ab`."""
    return re.sub(r"[^0-9A-Za-z]", "", text)


@pytest.fixture(scope="module")
def draws():
    generator = _generator()
    return [generator.generate(_rng=random.Random(seed)) for seed in range(DRAWS)]


def test_one_question_never_carries_two_answers(draws):
    """Groundedness: the answer must be a function of the question text.

    Removing a leak can leave a stage UNGROUNDED, which is strictly worse than
    the leak -- the target at the answer position becomes non-unique and no
    amount of capacity fixes it. Every 24.4 template states k, and the answer is
    a function of k alone, so this must hold exactly.
    """
    by_question: dict[str, set[str]] = {}
    for problem in draws:
        by_question.setdefault(problem.question_template, set()).add(str(problem.answer))
    collisions = {q: sorted(a) for q, a in by_question.items() if len(a) > 1}
    assert not collisions, (
        f"{STAGE}: {len(collisions)} question(s) carry more than one answer, so "
        f"the answer is not a function of the question. Example: {next(iter(collisions.items()))}"
    )
    assert len(by_question) > 1, "the stage collapsed to a single question"


def test_the_answer_is_not_recoverable_from_the_question(draws):
    """The leak gate, on a normal form -- `str(answer) in question` is too weak."""
    offenders = [
        (p.question_template, p.answer)
        for p in draws
        if _squash(str(p.answer)) in _squash(p.question_template)
    ]
    assert not offenders, (
        f"{STAGE}: the answer is copyable from the question on "
        f"{len(offenders)}/{len(draws)} draws, so the 10-15x answer weighting "
        f"lands on a copy instead of on the rewrite chain. Example:\n"
        f"  question: {offenders[0][0]}\n  answer:   {offenders[0][1]}"
    )


def test_the_given_line_states_only_the_premise(draws):
    """`given:` must not contain the derived RHS."""
    offenders = []
    for problem in draws:
        given = next(
            (s.content for s in problem.steps if s.content.startswith("given:")), None
        )
        assert given is not None, f"{STAGE} draw has no given: line"
        if _squash(str(problem.answer)) in _squash(given):
            offenders.append(given)
    assert not offenders, (
        f"{STAGE}: `given:` restates the answer on {len(offenders)}/{len(draws)} "
        f"draws, handing the model its own target as an input premise. "
        f"Example: {offenders[0]}"
    )


def test_every_equation_the_question_states_is_true(draws):
    """The question must not assert a false identity.

    The old templates rendered `4{k}ab`, gluing the coefficient 4 to the value
    of k, so k=8 claimed `(a+8b)^2-(a-8b)^2 = 48ab` when the identity gives
    `32ab`. Certification never caught it because the oracle reads the trace,
    not the question.
    """
    failures = []
    for problem in draws:
        for equation in re.findall(r"([^\s,.;?]+)=([^\s,.;?]+)", problem.question_template):
            lhs, rhs = (_implicit_to_explicit(side) for side in equation)
            try:
                if polynomial(lhs) != polynomial(rhs):
                    failures.append((problem.question_template, lhs, rhs))
            except ExactExprError:
                # Not a polynomial equation (e.g. `k=8` metadata); nothing to check.
                continue
    assert not failures, (
        f"{STAGE}: the question asserts an equation that is not an identity on "
        f"{len(failures)}/{len(draws)} draws. Example: {failures[0]}"
    )


def _implicit_to_explicit(text: str) -> str:
    """`48ab` -> `48*a*b`, `(a+8b)^2` -> `(a+8*b)^2` so `polynomial()` can read it."""
    text = re.sub(r"(\d)([A-Za-z])", r"\1*\2", text)
    text = re.sub(r"([A-Za-z])([A-Za-z(])", r"\1*\2", text)
    return text


def test_certification_still_reaches_c2_proof_leaf():
    """A leak repair must not cost the certificate.

    The `formal_rewrite_chain` oracle parses `check: rewrite_chain target=...`
    and the `rewrite:` edges. Those are untouched by the repair -- `given:` is
    not part of its certifying surface -- and this pins that fact.
    """
    from olympiad_data.certification.certifier import build_certification_report

    generator = _generator()
    for seed in range(200):
        problem = generator.generate(_rng=random.Random(seed))
        report = build_certification_report(problem, use_z3=False)
        assert report.accepted, (
            f"{STAGE} seed {seed} no longer certifies: "
            f"achieved {report.achieved_level.value}"
        )
        assert report.achieved_level.value == "C2_proof_leaf", (
            f"{STAGE} seed {seed} dropped to {report.achieved_level.value}"
        )
