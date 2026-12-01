"""The question's WORDING must not predict the answer.

Third member of the question-quality family, and the one neither sibling can
see:

  * ``test_answer_collision``            -- question says too little (D-11):
                                           one question, two answers.
  * ``test_question_does_not_state_``    -- question says too much (D-15):
    ``the_answer``                         the answer string is in the question.
  * this file                            -- question says it in OTHER WORDS:
                                           a token that is not the answer, but
                                           whose presence decides it.

Both defects this gate covers were live on 2026-08-01 and both were invisible
to the other two gates, because the giveaway token is not the answer string and
does not make the answer non-unique.

1. ``p_bad`` (82.3). The builder broke a commuting square by writing a
   deliberately impossible label. That was harmless while the question did not
   show ``bottom`` -- and became a 100% shortcut the moment the D-15 repair
   started stating all four maps, because the answer was ``broken`` exactly when
   the token appeared. 82.5 had already been fixed for the identical defect
   (its corrupted image was the constant label ``x_bad``), which is why this is
   a gate and not a one-line fix.

2. ``flavor``/``view`` (all 121 stages). ``verified_goal._question`` picked both
   words as ``signature % n`` over the surface -- a hash of the instance,
   printed in the question. An accepting surface obeys a constraint a rejecting
   one violates, so the lanes do not hash uniformly: on 82.3 over 2,101 distinct
   questions the word ``certificate`` meant ``broken`` 83/83 times. The model
   never has to compute the hash; the hash's output is a word it can read.
"""
from __future__ import annotations

import collections
import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

# The exact word lists `_question` draws from. Duplicated deliberately: if
# someone edits the banks, this gate should keep testing the words that are
# actually reaching the corpus rather than silently following the edit.
FLAVORS = (
    "predicate", "boundary", "witness", "ledger", "gate", "finite", "handoff",
    "edge", "domain", "object", "branch", "certificate", "construction", "table",
    "ratio", "count",
)
VIEWS = ("record", "instance", "data", "setup", "configuration", "case", "object", "ledger")

DRAWS = 1500
MIN_SUPPORT = 40        # draws carrying a word before its skew means anything
MAX_SKEW = 0.20         # allowed |P(answer | word) - P(answer)|

# Binary/low-arity verdict stages, where a phrasing skew is both most likely to
# appear and most damaging. Keeping the list short keeps the gate under a
# second per stage; the defect it guards is in shared code, so a handful of
# stages is enough to catch a reintroduction.
TELL_STAGES = (
    "82.3",                                                  # the original find
    "74.9",                                                  # D-16 remainder, sub-80
    "79.3",                                                  # D-16 remainder, sub-80
    "81.1", "81.3", "81.4", "81.5",                          # D-16 sweep, band 81
    "82.1", "82.2", "82.4", "82.5", "82.7", "82.8",          # D-16 sweep, band 82
    "83.1", "83.2",                                          # D-16 sweep, band 83
    "84.2", "84.3", "84.8", "84.9",                          # D-16 sweep, band 84
)


def _generator(stage: str):
    names = GeneratorRegistry._by_stage[stage]
    return GeneratorRegistry.get(list(names)[0] if not isinstance(names, str) else names)


def _draw(stage: str, draws: int = DRAWS):
    generator = _generator(stage)
    return [generator.generate(_rng=random.Random(seed)) for seed in range(draws)]


@pytest.mark.parametrize("stage", TELL_STAGES)
def test_flavor_and_view_words_do_not_predict_the_answer(stage: str) -> None:
    """A word chosen by `_question` must be independent of the verdict.

    Fails if flavor/view revert to `signature % n`: that made the word a
    readable hash of the instance, and the hash buckets line up with the lanes.
    """
    problems = _draw(stage)
    overall = collections.Counter(problem.answer for problem in problems)
    base = {answer: count / len(problems) for answer, count in overall.items()}

    for word in FLAVORS + VIEWS:
        pattern = re.compile(r"\b" + word + r"\b")
        carrying = [p.answer for p in problems if pattern.search(p.question_template)]
        if len(carrying) < MIN_SUPPORT:
            continue
        seen = collections.Counter(carrying)
        for answer, count in seen.items():
            skew = abs(count / len(carrying) - base[answer])
            assert skew <= MAX_SKEW, (
                f"stage {stage}: the word {word!r} appears in {len(carrying)} of "
                f"{len(problems)} questions and shifts P({answer!r}) from "
                f"{base[answer]:.2f} to {count / len(carrying):.2f}. A word "
                f"`_question` chooses must not carry information about the "
                f"answer -- check that flavor/view still mix in `rng`, rather "
                f"than being a hash of the surface."
            )


def test_82_3_breaks_a_square_with_a_real_label() -> None:
    """The decoy must be drawn from the same alphabet as the honest labels.

    A distinctive label (`p_bad`) makes `broken` readable from one token, so no
    composition is ever required -- and once the D-15 repair put `bottom` into
    the question, that token was right there in the prompt.
    """
    problems = _draw("82.3", draws=800)
    labels = set()
    for problem in problems:
        # p-LABELS only (`p0`, `p1`, `p_bad`) -- not every word starting with p,
        # which would sweep up `predicate`/`points` from the question prose.
        labels.update(re.findall(r"\bp(?:_[a-z]+|[0-9]+)\b", problem.question_template))
    assert labels <= {"p0", "p1"}, (
        f"82.3 questions contain p-labels outside the honest alphabet: "
        f"{sorted(labels - {'p0', 'p1'})}. A label the diagram cannot otherwise "
        f"produce announces the verdict."
    )

    # ...and the stage must still actually produce both verdicts, so the gate
    # above cannot be satisfied by collapsing to one answer.
    answers = collections.Counter(problem.answer for problem in problems)
    assert set(answers) == {"commutes", "broken"}, answers
    assert min(answers.values()) / sum(answers.values()) > 0.4, answers


def test_74_9_states_the_polynomial_in_both_lanes() -> None:
    """One surface schema, so `not_O` costs a degree comparison rather than a word.

    The rejecting lane used to state `lhs_deg=4, rhs_deg=3` and nothing else
    while every accepting draw stated `p coeffs=...`. `lhs_deg` therefore meant
    `not_O` on sight, 4>3 was never compared, and the rejecting lane's whole
    instance space was the 12 (lhs,rhs) pairs it could draw.
    """
    problems = _draw("74.9", draws=800)
    for problem in problems:
        question = problem.question_template
        assert "lhs_deg" not in question and "rhs_deg" not in question, (
            f"74.9 reintroduced a declared-degree field: {question!r}. A field "
            f"only the rejecting lane can carry announces the verdict."
        )
        for field in ("p coeffs=", "bound n^", "replay_to="):
            assert field in question, (
                f"74.9 dropped {field!r} from a question ({problem.answer!r} "
                f"lane): {question!r}. Both lanes must state the same fields or "
                f"the schema itself is the tell."
            )

    answers = collections.Counter(problem.answer for problem in problems)
    # Both verdicts, and the tell must not have been "fixed" by collapsing one.
    assert answers["not_O"] / sum(answers.values()) > 0.15, answers
    assert len(answers) >= 8, f"74.9 accepting lane collapsed: {answers}"

    # ...and the degree comparison has to be a rendered line, not a silent
    # branch: it is the only thing that separates the lanes now.
    for problem in problems[:200]:
        body = "\n".join(step.content for step in problem.steps)
        assert "gate: deg(p)=" in body, body


def test_79_3_states_both_dimension_vectors_in_every_lane() -> None:
    """Same expression schema for both operators and both verdicts.

    Before the repair `q * q^-1` was always dimensionless (and never showed the
    dimension vectors at all, so the trace read them out of a table the question
    withheld), and the symbol `tau` appeared in no lane but the accepting one.
    """
    problems = _draw("79.3", draws=800)
    operator_answers = collections.defaultdict(collections.Counter)
    for problem in problems:
        question = problem.question_template
        vectors = re.findall(r"\[[A-Za-z_]+\]=\[-?\d+,-?\d+,-?\d+,-?\d+\]", question)
        assert len(vectors) == 2, (
            f"79.3 must state BOTH operands' dimension vectors; found "
            f"{vectors} in {question!r}"
        )
        operator = "*" if re.search(r"[a-z] \* [a-z]", question) else "+"
        operator_answers[operator][problem.answer] += 1

    assert set(operator_answers) == {"*", "+"}, operator_answers
    for operator, answers in operator_answers.items():
        assert set(answers) == {"dimensionless", "not_dimensionless"}, (
            f"79.3: the operator {operator!r} only ever produces {sorted(answers)}. "
            f"An operator that decides the verdict is the same defect as a lane "
            f"word that decides it."
        )
        minority = min(answers.values()) / sum(answers.values())
        assert minority > 0.25, (
            f"79.3: {operator!r} is {1 - minority:.0%} one verdict {answers}"
        )


# Empty as of 2026-08-01: the D-16 sweep above band 80 is repaired, so every
# stage in TELL_STAGES is held to this gate rather than excused from it.
#
# Kept rather than deleted, because it is the mechanism for filing the next one
# honestly: add the stage with `strict=True` and a reason, and repairing it
# XPASSes and FAILS the suite until it is taken back off the list. A
# known-defect list that silently absorbs a fix is how debt becomes permanent —
# that is exactly how these three came off it.
D16_UNFIXED: set[str] = set()


@pytest.mark.parametrize("stage", [
    pytest.param(
        stage,
        marks=pytest.mark.xfail(strict=True, reason=f"D-16: {stage} lanes use different surface vocabulary"),
    ) if stage in D16_UNFIXED else stage
    for stage in TELL_STAGES
])
def test_no_question_token_is_exclusive_to_one_answer(stage: str) -> None:
    """No single token may separate the verdicts on sight.

    The general form of `p_bad`. Scoped to the verdict stages: on a stage with
    many numeric answers a rare token legitimately co-occurs with one answer,
    and that is the computation, not a tell.
    """
    token = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
    # Deduplicate by question: repeat draws of ONE instance would otherwise
    # look like agreement between many independent samples.
    rows = {p.question_template: (set(token.findall(p.question_template)), p.answer)
            for p in _draw(stage)}
    spread = collections.defaultdict(collections.Counter)
    for tokens, answer in rows.values():
        for word in tokens:
            spread[word][answer] += 1

    exclusive = sorted(
        (word, sum(counts.values()), next(iter(counts)))
        for word, counts in spread.items()
        if len(counts) == 1 and sum(counts.values()) >= MIN_SUPPORT
    )
    assert not exclusive, (
        f"stage {stage}: these tokens appear in many distinct questions and the "
        f"answer is ALWAYS the same one -- the verdict is readable without doing "
        f"the work: {exclusive[:8]}"
    )
