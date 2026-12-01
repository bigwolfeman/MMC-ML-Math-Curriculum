"""Regression guard for CONDITIONAL answer-shortcuts in 37.2, 46.2, 63.2.

Context (2026-07-26 conditional-shortcut audit): a GLOBAL best-constant-guess
scan measures the best single answer across ALL draws pooled together. That
average hides a shortcut that only shows up inside a subgroup -- bucket draws
by something a model can read straight off the question (question skeleton
with numerals masked, a printed tuple length, a printed set size) and the
modal share inside a bucket can be far higher than the global number. All
three stages here previously CLEARED a global scan (37.2 ~42.5%, 46.2 ~40-52%,
63.2 0% leak) and FAILED a conditional one (37.2 90.8%, 46.2 59.1%, 63.2
51.4%).

46.2's fix and its own dedicated regression test live in
``test_shortcut_38_47.py`` (``test_46_2_fixed_count_is_not_predictable_from_domain_size``)
since that file already owns band 38-47's shortcut ledger. This file covers
37.2 and 63.2.

63.2 (coterminal-angle reduction) is a MIXED outcome, not a clean fix: the
sampling bias was real and fixable (see
``test_63_2_denominator_weight_is_no_longer_accidentally_inflated``), but a
residual >=50% slice at denominator 1 (and, to a lesser degree, denominator
2) is left DELIBERATELY unresolved because it is a genuine mathematical
tautology, not a shortcut -- see
``test_63_2_denominator_one_residual_is_a_documented_tautology_not_a_leak``
for the evidence and the doctrine this follows.
"""
from __future__ import annotations

import random
import re

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

_INT = re.compile(r"\d+")
_DENOM = re.compile(r"/(\d+)")


def _gen(stage: str):
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])


def test_37_2_answer_is_not_predictable_from_probability_count():
    """37.2 (cross-entropy over an exact dyadic distribution): the mechanism.

    `_dyadic()` builds a complete dyadic partition of 1 via stick-breaking.
    For n<=3 entries the multiset of probabilities is not merely likely to
    repeat -- it is the UNIQUE exact solution to the Kraft equality at that
    size (n=2: only {1/2,1/2} sums to 1 in powers of two; n=3: only
    {1/2,1/4,1/4}). Printed tuple length (trivially countable) therefore
    predicted the label's cross-entropy with no computation at all: n=2 was
    100% CE=1 non-edge, n=3 was 2/3 CE=2. n=4 has exactly two tree shapes
    (measured modal 49.8%) -- inside conditional-scan noise, not a safe
    margin.

    Fixed by moving the floor to n=5 (dropping the two forced sizes and the
    borderline one). This pins the property: no bucket keyed by the number
    of probability entries in the question may have a modal answer share
    >=50%. Regressing the floor back toward 2 reproduces the >=50% failure
    immediately (verified by hand during this fix: n=2 alone was 100%).
    """
    gen = _gen("37.2")
    per_n: dict[int, list[str]] = {}
    for seed in range(4000):
        problem = gen.generate(_rng=random.Random(seed))
        m = re.search(r"p=\(([^)]*)\)", problem.question_template)
        assert m, problem.question_template
        n = m.group(1).count(",") + 1
        per_n.setdefault(n, []).append(problem.answer.strip())

    assert len(per_n) >= 4, per_n.keys()
    for n, answers in per_n.items():
        assert len(answers) >= 30, (n, len(answers))
        counts: dict[str, int] = {}
        for a in answers:
            counts[a] = counts.get(a, 0) + 1
        share = max(counts.values()) / len(answers)
        assert share < 0.50, (
            n, counts, share,
            "37.2: cross-entropy answer is predictable from the number of "
            "probability entries alone -- the Kraft-equality-degenerate-n "
            "regression this test exists to catch.",
        )


def _t_denominator(question_template: str) -> int:
    """The printed denominator of `t=...` in 63.2's question, or 1 if `t` has
    no `/d` suffix (an integer multiple of π, or the identity `t=0`)."""
    i = question_template.find("t=")
    j = question_template.find("$", i + 1)
    if j < 0:
        j = len(question_template)
    t_part = question_template[i:j]
    m = _DENOM.search(t_part)
    return int(m.group(1)) if m else 1


def test_63_2_denominator_weight_is_no_longer_accidentally_inflated():
    """The real, fixable defect: `_draw_reduced_angle`'s reject/retry loop
    accepts denominator=1 on every attempt (gcd(r,1)=1 for both residues in
    {0,1}) but rejects larger denominators far more often, so denominator=1
    silently ballooned to 26.1% of this stage's draws and denominator=2 to
    13.2% -- 39.1% combined, though the pool lists 7 denominators the code
    reads as an equal-weight choice. `weights=(1,1,3,3,3,3,3)` fixes the bias
    AND caps the two irreducibly-binary denominators as a combined edge case;
    denominators 3/4/6/8/12 should now be close to evenly represented at
    roughly 3/17=17.6% each.
    """
    gen = _gen("63.2")
    counts: dict[int, int] = {}
    total = 20000
    for seed in range(total):
        problem = gen.generate(_rng=random.Random(seed))
        d = _t_denominator(problem.question_template)
        counts[d] = counts.get(d, 0) + 1

    share_1 = counts.get(1, 0) / total
    share_2 = counts.get(2, 0) / total
    assert share_1 < 0.10, (share_1, counts)
    assert share_2 < 0.10, (share_2, counts)
    assert share_1 + share_2 < 0.16, (share_1 + share_2, counts)
    # The richer denominators should be roughly balanced with each other
    # (no leftover reject/retry skew among 3/4/6/8/12).
    rich = [counts.get(d, 0) / total for d in (3, 4, 6, 8, 12)]
    assert min(rich) > 0, (rich, counts)
    assert max(rich) / min(rich) < 1.5, (rich, counts)


def test_63_2_conditional_shortcut_cleared_except_the_documented_binary_denominators():
    """Bucket by question skeleton (as the audit does) and require every
    slice OUTSIDE denominator in {1,2} to stay under 50% modal share -- the
    property this task's bar actually asks for. Denominators 1 and 2 are
    excluded here on purpose; see
    ``test_63_2_denominator_one_residual_is_a_documented_tautology_not_a_leak``
    for why they cannot clear the same bar and are not required to.
    """
    gen = _gen("63.2")
    per_denom: dict[int, dict[str, int]] = {}
    total = 20000
    for seed in range(total):
        problem = gen.generate(_rng=random.Random(seed))
        d = _t_denominator(problem.question_template)
        if d in (1, 2):
            continue
        bucket = per_denom.setdefault(d, {})
        a = problem.answer.strip()
        bucket[a] = bucket.get(a, 0) + 1

    assert len(per_denom) >= 5, per_denom.keys()
    for d, counts in per_denom.items():
        n = sum(counts.values())
        assert n >= 30, (d, n)
        share = max(counts.values()) / n
        assert share < 0.50, (
            d, counts, share,
            "63.2: a denominator outside the documented binary edge case "
            "{1,2} has a >=50% modal answer -- a real conditional shortcut, "
            "not the accepted tautology.",
        )


def test_63_2_denominator_one_residual_is_a_documented_tautology_not_a_leak():
    """Denominator 1 (and, more weakly, denominator 2) cannot clear a <50%
    bar and are not asked to: `gcd(r,1)=1` for BOTH residues in {0,1} (and
    `gcd(r,2)=1` for exactly the two odd residues in {0..3}) is a fact about
    reduced fractions at that denominator, not a sampling choice -- reducing
    an integer multiple of π mod 2π has exactly two possible outputs, 0 or
    π, full stop. This pins that the residual is FAIR (not skewed the way a
    real defect would be) rather than asserting it is small, which it can
    never be made to be without removing the case entirely.

    Same doctrine as 42.2/46.2/39.14 in `test_shortcut_38_47.py`: pigeonhole
    guarantees >=50% modal share in ANY finite sample from a true 2-outcome
    predicate, so a fair coin -- not a skewed one -- is the correct, honest
    end state.
    """
    gen = _gen("63.2")
    counts_by_denom: dict[int, dict[str, int]] = {1: {}, 2: {}}
    total = 20000
    for seed in range(total):
        problem = gen.generate(_rng=random.Random(seed))
        d = _t_denominator(problem.question_template)
        if d not in counts_by_denom:
            continue
        bucket = counts_by_denom[d]
        a = problem.answer.strip()
        bucket[a] = bucket.get(a, 0) + 1

    for d, counts in counts_by_denom.items():
        n = sum(counts.values())
        assert n >= 30, (d, n)
        assert len(counts) == 2, (d, counts)
        share = max(counts.values()) / n
        assert 0.44 <= share <= 0.56, (
            d, counts, share,
            "63.2: denominator", d, "is skewed away from a fair coin -- that "
            "IS a fixable defect, unlike the pigeonhole floor itself.",
        )
