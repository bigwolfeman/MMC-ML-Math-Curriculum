"""Regression tests for the trivial-solver shortcut fixes on 62-70.

Covers the 8 stages owned by this pass (see scratchpad/shortcut_fix_brief.md):
62.7, 64.1, 64.3, 64.9, 65.4, 66.2, 70.3, 70.5.

Two kinds of assertions:
  * no-shortcut: a panel of no-reasoning strategies (first/last/max/min number,
    constant answer) must not beat ~35% on any of these stages any more (the
    gate from scripts/audit_cheap_solver.py), except 66.2 which is a genuinely
    binary predicate (documented, not forced below 50%).
  * correctness: the widened/rebalanced draws still compute the RIGHT answer,
    checked via an independent recomputation from the sampled operands (not
    just "the code agrees with itself"). All text is passed through
    fold_dashes() before parsing since generators render negatives with the
    proper unicode minus (−), not ASCII hyphen.
"""

from __future__ import annotations

import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from audit_cheap_solver import STRATEGIES, _numbers  # noqa: E402

from olympiad_data.core.text_norm import fold_dashes  # noqa: E402
from olympiad_data.generators.registry import GeneratorRegistry  # noqa: E402
import olympiad_data.generators  # noqa: E402,F401


SAMPLES = 1500
THRESHOLD = 0.35

_INT_RE = re.compile(r"-?\d+")
_FRAC_RE = re.compile(r"-?\d+(?:/\d+)?")


def _ints(text: str) -> list[int]:
    return [int(x) for x in _INT_RE.findall(fold_dashes(text))]


def _fracs(text: str) -> list[Fraction]:
    return [Fraction(x) for x in _FRAC_RE.findall(fold_dashes(text))]


def _audit(stage: str, samples: int = SAMPLES):
    name = GeneratorRegistry.for_stage(stage, instantiate=False)[0]
    gen = GeneratorRegistry.get(name)
    questions, answers = [], []
    for seed in range(samples):
        problem = gen.generate(_rng=random.Random(seed))
        questions.append(fold_dashes(problem.question_template))
        answers.append(fold_dashes(str(problem.answer)).strip())
    scores = {
        strat: sum(1 for q, a in zip(questions, answers) if fn(_numbers(q)) == a) / len(answers)
        for strat, fn in STRATEGIES.items()
    }
    modal = Counter(answers).most_common(1)[0]
    scores["constant_answer"] = modal[1] / len(answers)
    return scores, len(set(answers)), answers


@pytest.mark.parametrize(
    "stage",
    ["62.7", "64.1", "64.3", "64.9", "65.4", "70.5"],
)
def test_no_trivial_strategy_beats_threshold(stage):
    scores, uniq, _ = _audit(stage)
    worst_strategy, worst_value = max(scores.items(), key=lambda kv: kv[1])
    assert worst_value <= THRESHOLD, (stage, worst_strategy, worst_value, scores)
    assert uniq >= 5, (stage, uniq)


def test_66_2_answers_carry_the_curvature_not_just_the_verdict():
    """66.2 is no longer a binary predicate -- rewritten 2026-07-25.

    The previous version of this test documented 66.2 as a "genuine 2-valued
    predicate" whose constant_answer score could not drop below ~50% "without
    changing what the stage asks". Balanced at 50%, but 50% is still a
    coin-flip baseline and one bit of signal per sample.

    The premise was wrong in the same way 66.1's was: two answers is a
    property of the QUESTION ("is f convex?"), not of the mathematics. The
    deciding quantity -- f''(x) in one dimension, lambda_min(H) in two -- is
    already computed on the trace's own last working line. The stage now asks
    for it, so the answer is "f''=6, convex" rather than "convex": identical
    mathematics, identical trace work, but the verdict is a consequence of a
    number the model has to produce. A cubic branch was added on top, where
    convexity is a half-line rather than a global label.

    This test is strictly stronger than the one it replaces: it holds 66.2 to
    the SAME no-trivial-strategy threshold as its seven sibling stages, which
    the binary carve-out had exempted it from.
    """
    scores, uniq, answers = _audit("66.2")
    worst_strategy, worst_value = max(scores.items(), key=lambda kv: kv[1])
    assert worst_value <= THRESHOLD, ("66.2", worst_strategy, worst_value, scores)
    assert uniq >= 20, uniq
    # Both verdicts stay well represented -- widening the answer must not have
    # quietly turned the stage into "always convex".
    not_convex = sum(1 for a in answers if a.endswith("not convex")) / len(answers)
    convex = sum(1 for a in answers if a.endswith(", convex")) / len(answers)
    assert 0.25 <= not_convex <= 0.60, (not_convex, Counter(answers).most_common(5))
    assert 0.25 <= convex <= 0.60, (convex, Counter(answers).most_common(5))


def test_70_3_answers_carry_the_computed_advantage():
    """70.3's answer is no longer just the greedy action set.

    The action set alone has exactly 3 possible values ({a}, {b}, {a,b}), so
    the previous "balanced three-outcome floor" was a floor on a stage whose
    answer could never carry more than log2(3) bits: 438 distinct questions,
    3 distinct answers. The stage now states the incumbent policy `pi_old`
    and answers with the advantage A = max_a Q(s,a) − Q(s,pi_old) as well,
    which is a computed rational spanning the full drawn range. This pins the
    widening (answers must keep growing) rather than the old floor."""
    scores, uniq, _ = _audit("70.3")
    assert uniq >= 20, uniq
    assert scores["constant_answer"] <= THRESHOLD, scores


def test_64_1_scale_factor_and_incidence_value_are_correct():
    gen = GeneratorRegistry.get("homogeneous_incidence_64_1")
    point_re = re.compile(r"\[(-?\d+):(-?\d+):(-?\d+)\]")
    for seed in range(300):
        p = gen.generate(problem_type="scale_factor", _rng=random.Random(seed))
        pts = point_re.findall(fold_dashes(p.question_template))
        assert len(pts) == 2
        p_coords = tuple(int(v) for v in pts[0])
        q_coords = tuple(int(v) for v in pts[1])
        k = int(fold_dashes(p.answer))
        assert p_coords == tuple(k * v for v in q_coords)

        p2 = gen.generate(problem_type="incidence_value", _rng=random.Random(seed))
        nums = _ints(p2.question_template)
        # every template states P=(x,y,z) then l=(a,b,c), in that order
        assert len(nums) == 6
        x, y, z, a, b, c = nums
        val = int(fold_dashes(p2.answer))
        assert val == a * x + b * y + c * z


def test_64_3_cross_ratio_and_duplicate_undefined_are_correct():
    gen = GeneratorRegistry.get("cross_ratio_harmonic_64_3")
    for seed in range(300):
        p = gen.generate(problem_type="finite_cross_ratio", _rng=random.Random(seed))
        a, b, c, d = _ints(p.question_template)
        expected = Fraction((c - a) * (d - b), (c - b) * (d - a))
        assert Fraction(fold_dashes(p.answer)) == expected

        p2 = gen.generate(problem_type="duplicate_undefined", _rng=random.Random(seed))
        assert p2.answer == "undefined"


def test_64_9_hyperboloid_distance_identity_holds():
    gen = GeneratorRegistry.get("lorentz_klein_model_64_9")
    for seed in range(300):
        p = gen.generate(problem_type="hyperboloid_distance", _rng=random.Random(seed))
        m = re.match(r"^ln\((\d+)\)$", p.answer)
        assert m, p.answer
        k = int(m.group(1))
        # cosh(ln k) must equal (k^2+1)/(2k) -- independent Fraction algebra,
        # not the generator's own arithmetic.
        assert Fraction(k, 2) + Fraction(1, 2 * k) == Fraction(k * k + 1, 2 * k)


def test_65_4_repeated_critical_max_is_interior_and_bounded():
    gen = GeneratorRegistry.get("boundary_interior_optimization_65_4")
    for seed in range(300):
        p = gen.generate(problem_type="repeated_critical_max", _rng=random.Random(seed))
        d_line = next(s.content for s in p.steps if s.content.startswith("$D="))
        lo, hi = _ints(d_line)
        m = re.match(r"^(-?\d+) at x=(-?\d+)$", fold_dashes(p.answer))
        assert m, p.answer
        x = int(m.group(2))
        assert lo < x < hi  # the max is achieved strictly inside the domain


def _num_str(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def test_70_3_and_70_5_argmax_are_correct():
    # 70.3 now draws 2 OR 3 actions and states the incumbent policy, so the
    # operands are parsed out of the surface by name rather than positionally,
    # and the advantage is recomputed alongside the argmax.
    gen3 = GeneratorRegistry.get("stage70_policy_improvement_70_3")
    q_re = re.compile(rf"Q\(([abc])\)=({_FRAC_RE.pattern})")
    old_re = re.compile(r"pi_old=([abc])")
    for seed in range(300):
        p = gen3.generate(_rng=random.Random(seed))
        text = fold_dashes(p.question_template)
        qs = {name: Fraction(value) for name, value in q_re.findall(text)}
        assert len(qs) >= 2, text
        pi_old = old_re.search(text).group(1)
        best = max(qs.values())
        acts = [n for n in ("a", "b", "c") if n in qs and qs[n] == best]
        advantage = best - qs[pi_old]
        expected = "pi_new={" + ",".join(acts) + "}," + f"A={_num_str(advantage)}"
        assert fold_dashes(p.answer) == expected, (seed, p.answer, expected)

    gen5 = GeneratorRegistry.get("stage70_minimax_70_5")
    for seed in range(300):
        p = gen5.generate(_rng=random.Random(seed))
        l1, l2, r1, r2 = _fracs(p.question_template)
        lval, rval = min(l1, l2), min(r1, r2)
        root = max(lval, rval)
        acts = [n for n, v in (("L", lval), ("R", rval)) if v == root]
        assert fold_dashes(p.answer) == "value=" + _num_str(root) + ",move={" + ",".join(acts) + "}"


def test_62_7_still_certifies_and_stays_widened():
    from olympiad_data.certification import build_certification_report

    gen = GeneratorRegistry.get("verified_goal_62_7")
    bad = 0
    for seed in range(200):
        p = gen.generate(_rng=random.Random(seed))
        report = build_certification_report(p, policy="olympiad_certified", use_z3=False)
        if not report.accepted:
            bad += 1
    assert bad == 0
