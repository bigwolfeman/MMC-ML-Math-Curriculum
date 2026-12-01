"""Repair-queue item D-76, 8.4 `PrimeValuationGenerator` threshold verdicts (maintainer ruling 2026-10-06).

Before D-76 three lanes shared every question template and each lane's verdict was constant:
`divisibility_threshold` (target = v_p(N)) yes 100/100, `threshold_accept` (target below) yes 97/97,
`threshold_reject` (target above) no 94/94 in seeds 1-400. The lane is not in the question, so `yes` was right
2 times in 3 without computing.

Now one lane draws the target, then a fair yes/no side, then the exponents with v_p(N) in the side's window.
These tests draw through the training path (`generate_sample`, `Random(seed)`) and check the contract:
the verdict is balanced, it is the comparison of v_p(N) (recomputed here from the question) with the target,
the target alone does not predict it, and the trace has one shape.
"""
from __future__ import annotations

import collections
import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.datasets.sample_draw import generate_sample
from olympiad_data.generators.number_theory import strategy as S
from olympiad_data.generators.registry import GeneratorRegistry

SEEDS = range(1, 401)
_NUM = r"(\d{1,3}(?:,\d{3})*)"
_PRODUCT = re.compile(rf"{_NUM}\^\{{(\d+)\}}\\cdot{_NUM}\^\{{(\d+)\}}")
_HEAD = re.compile(r"\$(\d)\^\{(\d+)\}(?:\$|\\mid)")
# The trace of the lane with every number masked: one skeleton, and the compare line holds one of two relations.
_SKELETON = (
    "$v_#(#)=#,\\ v_#(#)=#$",
    "$v_#(A^rB^s)=r v_#(A)+s v_#(B)$",
    "$v_#= #(#)+#(#)=#$",
    "$# REL #$",
    "$#^#\\mid N:\\ VERDICT$",
)


def _gen():
    return GeneratorRegistry.get("prime_valuation_8_4")


def _draws(seeds=SEEDS, difficulty=1.0):
    for seed in seeds:
        p = generate_sample(_gen(), stage="8.4", difficulty=difficulty, rng=random.Random(seed))
        if p.problem_type == "divisibility_threshold":
            yield seed, p


def _valuation(p: int, n: int) -> int:
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def _read_question(q: str) -> tuple:
    """(p, target, N) parsed back from the question text alone."""
    n1, a, n2, b = (int(g.replace(",", "")) for g in _PRODUCT.search(q).groups())
    head = _HEAD.search(q)
    if head is not None:
        p, target = int(head.group(1)), int(head.group(2))
    else:  # "Compare the p-adic exponent of N with t."
        p = int(re.search(r"the (\d)-adic", q).group(1))
        target = int(re.search(r"with (\d+)\.$", q).group(1))
    return p, target, n1**a * n2**b


def test_d76_one_threshold_lane_and_the_old_lanes_are_refused():
    gen = _gen()
    assert gen.problem_types == ["product_power_valuation", "divisibility_threshold"]
    for old in ("threshold_accept", "threshold_reject"):
        with pytest.raises(ValueError, match="has no lane"):
            gen.generate(problem_type=old, _rng=random.Random(1))


@pytest.mark.parametrize("difficulty", [1.0, 0.5])
def test_d76_verdict_is_balanced(difficulty):
    verdicts = collections.Counter(p.answer for _, p in _draws(difficulty=difficulty))
    n = sum(verdicts.values())
    assert set(verdicts) == {"yes", "no"}, verdicts
    assert max(verdicts.values()) / n <= 0.55, verdicts


def test_d76_verdict_is_the_comparison_of_the_recomputed_valuation_with_the_target():
    seen = collections.Counter()
    for seed, p in _draws():
        prime, target, n = _read_question(p.question_template)
        want = "yes" if _valuation(prime, n) >= target else "no"
        assert p.answer == want, (seed, p.question_template, p.answer)
        assert target >= 1, (seed, p.question_template)
        seen[want] += 1
    assert seen["yes"] and seen["no"], seen


def test_d76_the_target_alone_does_not_predict_the_verdict():
    """Fit the best verdict per target on odd seeds, score it on even seeds. Before D-76 a guess from the target
    alone scored 65.7% (and a constant `yes` 65.3%) on seeds 1-20,000; offsets drawn around v_p without the fair
    side would score 57.9%. The fair side makes P(yes | target) = 1/2 for every target the lane draws."""
    fit, test = collections.defaultdict(collections.Counter), []
    for seed, p in _draws(range(1, 6001)):
        _, target, _ = _read_question(p.question_template)
        if seed % 2:
            fit[target][p.answer] += 1
        else:
            test.append((target, p.answer))
    hits = sum(fit[t].most_common(1)[0][0] == v for t, v in test if fit[t])
    scored = sum(1 for t, _ in test if fit[t])
    assert scored > 1500, scored
    assert hits / scored <= 0.55, hits / scored


def test_d76_trace_has_one_shape_and_states_the_comparison():
    bodies, n = set(), 0
    for seed, p in _draws():
        n += 1
        masked = tuple(re.sub(r"\d{1,3}(?:,\d{3})+|\d+", "#", s.content) for s in p.steps)
        rel = "\\ge" if p.answer == "yes" else "<"
        want = tuple(line.replace("REL", rel).replace("VERDICT", p.answer) for line in _SKELETON)
        assert masked == want, (seed, masked)
        bodies.add(tuple(s.content for s in p.steps))
    assert len(bodies) >= 0.9 * n, (len(bodies), n)  # the body varies with the draw (no ceremony)


def test_d76_every_drawn_target_reaches_both_verdicts():
    """`_THRESHOLD_TARGETS` holds exactly the targets with a reachable valuation on both sides, and every
    valuation the first draw can give has an offset into it (the offset list is never empty)."""
    totals = set(S._VAL_BY_TOTAL)
    for t in range(1, max(totals) + 5):
        both = all(any(v in totals for v in S._threshold_window(t, side)) for side in ("yes", "no"))
        assert (t in S._THRESHOLD_TARGETS) == both, t
    reach = S._THRESHOLD_REACH
    for total in totals:
        assert any(total + d in S._THRESHOLD_TARGETS for d in range(-reach, reach + 2)), total
    for t in S._THRESHOLD_TARGETS:
        assert all(v >= t for v in S._threshold_window(t, "yes"))
        assert all(v < t for v in S._threshold_window(t, "no"))


def test_d76_valuation_lane_draws_are_unchanged():
    """A seed that drew `product_power_valuation` before D-76 draws the same problem now: the lane draw keeps its
    RNG stream (sha256 over the lane's training-path draws of seeds 1-400, taken at 87173f3, before D-76)."""
    import hashlib
    import json

    h = hashlib.sha256()
    for seed in SEEDS:
        p = generate_sample(_gen(), stage="8.4", difficulty=1.0, rng=random.Random(seed))
        if p.problem_type == "product_power_valuation":
            h.update(json.dumps([seed, p.question_template, p.answer, [s.content for s in p.steps]]).encode())
    assert h.hexdigest()[:16] == "b26083b8ef90d490"
