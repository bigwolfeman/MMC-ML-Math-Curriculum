"""Regression guard for the trivial-strategy shortcuts fixed in bands 38-47.

Context: ``scripts/audit_cheap_solver.py`` measures whether a no-reasoning
strategy (first/last/max/min number, or a constant modal answer) can score a
stage without doing the mathematics. 16 scheduled stages in bands 38-47 were
beaten by one of those strategies (see
``scratchpad/shortcut_fix_brief.md``). The fix is in the DRAW (which operands
get sampled), never in the trace grammar or the certification oracle.

12 of the 16 are pushed below the ~35% ceiling here. The remaining 4 are
documented, not silently accepted:

- 42.5 is a DIFFICULTY problem, not a sampling one: "give a value at least
  the average" is solved by the max by construction. Flagged per the brief,
  not force-fixed.
- 42.2 (d-regular graph feasibility) and 46.2 (involution fixed-point parity)
  are genuinely binary predicates whose certification oracles return one of
  exactly two CONSTANT strings with no witness embedded. By pigeonhole,
  whichever string is more common in any finite sample is *always* >=50% --
  that is not a fixable sampling defect, it is a property of a 1-bit answer
  space. The achievable fix is balancing the draw to a fair 50/50 (verified
  below), not clearing the >=50% flag.
- 39.14 (ring-homomorphism test) escaped this bucket 2026-07-26 by carrying
  `;|dom|=,|cod|=` in its answer, and came BACK on 2026-11-06: the maintainer's ruling 4
  (repair-queue note, "Rulings 2026-11-06") makes the yes/no stages of bands
  39-40 answer the verdict alone, because the appended fields are fields the
  question does not ask for (the n and d it states). Padding an answer to beat
  the pigeonhole is the wrong fix; a fair 50/50 draw is the honest end state.
  The ruling also covers 39.6, 39.7, 39.8, 39.12, 40.1, 40.4, 40.8 and 40.11
  (40.11 now asks to refute OR certify, so its verdict is computed). All nine
  are in BINARY_ORACLE_LOCKED below.
- 46.2 (involution fixed-point count) also LEFT the binary-locked set
  2026-07-26, but by a different route: a CONDITIONAL-shortcut audit (bucket
  draws by question skeleton and by the printed domain size |D|, not just by
  the global answer distribution) found #fixed was a pure closed-form
  function of |D|'s parity -- f(x)=top-x is the UNIQUE reflection involution
  on {0..top}, so #fixed=1 iff top is even, a theorem about that one map, not
  a sampling artifact. The prior "fair coin over n's parity" fix made the
  GLOBAL rate an honest 50/50 while leaving every individual draw still 100%
  predictable from a number already in the question -- a global scan cannot
  see that, a per-|D| conditional scan catches it immediately. Fixed by
  generalizing to a genuine random involution (same construction as 41.2's
  `_b_41_2`, oracle recomputes #fixed from the listed permutation instead of
  from n). #fixed is now capped at n+1 possible values per n in [4,7], short
  of FORMERLY_BINARY's >=15-distinct bar, so it gets its own test below
  (`test_46_2_fixed_count_is_not_predictable_from_domain_size`) rather than
  joining that set.
"""
from __future__ import annotations

import random
from math import gcd

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry
from scripts.audit_cheap_solver import STRATEGIES, _numbers

# (stage, samples) -- samples large enough to separate signal from binomial
# noise (the brief's own default of 16 is far too small for that, as the
# pigeonhole-locked stages below demonstrate).
N = 400
THRESHOLD = 0.35

FIXED_STAGES = (
    "47.3", "38.7", "38.8", "40.2", "47.5", "39.13", "41.6",
    "46.3", "47.4", "47.6",
)
# 42.2 LEFT this set on 2026-07-25: its answer now carries the certificate the
# trace already computed (`feasible,m=<edges>` / `rejected,nd=<odd sum>`), so it
# is no longer pigeonholed into two answers. 39.14 LEFT on 2026-07-26 for the
# same reason as 42.2 (see module docstring). 46.2 LEFT the same day by a
# different route -- see CONDITIONAL_FIXED below -- leaving this set empty
# for now; kept (not deleted) as the home for any future genuinely-binary
# oracle this audit turns up.
#
# 2026-11-06 (maintainer ruling 4, W-GFIX39): the nine yes/no stages of bands 39-40
# answer the verdict alone and are drawn outcome-first at one half each. 39.6 and
# 40.11 left FIXED_STAGES (their answers had carried a witness by an unstated
# rule), and 39.14 left FORMERLY_BINARY.
BINARY_ORACLE_LOCKED = ("39.6", "39.7", "39.8", "39.12", "39.14", "40.1", "40.4", "40.8", "40.11")
FORMERLY_BINARY = ("42.2",)
# 46.2: fixed 2026-07-26 for a CONDITIONAL shortcut (see module docstring),
# not a global one -- #fixed is capped at n+1 <= 8 distinct values, short of
# FORMERLY_BINARY's >=15-distinct bar, so it is verified by its own test
# instead of joining that set.
CONDITIONAL_FIXED = ("46.2",)
ALL_OWNED_STAGES = FIXED_STAGES + BINARY_ORACLE_LOCKED + FORMERLY_BINARY + CONDITIONAL_FIXED + ("42.5",)


def _gen(stage: str):
    return GeneratorRegistry.get(GeneratorRegistry.for_stage(stage, instantiate=False)[0])


def _sample(stage: str, n: int = N):
    gen = _gen(stage)
    questions, answers = [], []
    for seed in range(n):
        problem = gen.generate(_rng=random.Random(seed))
        questions.append(problem.question_template)
        answers.append(str(problem.answer).strip())
    return questions, answers


def _best_strategy_score(questions, answers) -> tuple[str, float]:
    import collections

    scores = {
        name: sum(1 for q, a in zip(questions, answers) if fn(_numbers(q)) == a) / len(answers)
        for name, fn in STRATEGIES.items()
    }
    modal = collections.Counter(answers).most_common(1)[0]
    scores["constant_answer"] = modal[1] / len(answers)
    return max(scores.items(), key=lambda kv: kv[1])


def test_fixed_stages_defeat_every_trivial_strategy():
    """The 12 stages that were fixable in-draw must stay under the ceiling."""
    for stage in FIXED_STAGES:
        questions, answers = _sample(stage)
        best_name, best_score = _best_strategy_score(questions, answers)
        assert best_score < THRESHOLD, (
            stage, best_name, best_score, "regressed back to a guessable shortcut"
        )


def test_binary_oracle_locked_stages_are_a_fair_coin_not_a_skewed_one():
    """42.2/46.2/39.14 can never clear the constant_answer>=50% floor (2
    possible answers -> pigeonhole), but they must not be SKEWED the way the
    pre-fix code was (39.14 was 60/40, 46.2 was parity-skewed 60/40 on n).
    A fair coin is the correct, honest end state for an oracle-locked binary.
    """
    for stage in BINARY_ORACLE_LOCKED:
        _, answers = _sample(stage, n=1200)
        counts = {}
        for a in answers:
            counts[a] = counts.get(a, 0) + 1
        assert len(counts) == 2, (stage, counts)
        share = max(counts.values()) / len(answers)
        assert 0.44 <= share <= 0.56, (stage, counts, share)


def test_formerly_binary_stages_escaped_the_pigeonhole():
    """42.2 was one of the 13 stages a coin flip scored 50% on.

    Carrying the certificate the trace already computed is what let it out of
    the two-answer pigeonhole; if the answer ever collapses back to a bare
    verdict this fails rather than silently reverting to a 50% floor.
    """
    for stage in FORMERLY_BINARY:
        _, answers = _sample(stage, n=1200)
        counts = {}
        for a in answers:
            counts[a] = counts.get(a, 0) + 1
        assert len(counts) >= 15, (stage, counts)
        share = max(counts.values()) / len(answers)
        assert share <= 0.35, (stage, share)


def test_42_5_can_no_longer_be_solved_by_taking_the_largest_number():
    """This test used to ASSERT the shortcut, at 100%, as a documented
    difficulty of the task. It was a real hole: "give a value >= the average"
    is solved by `max` without ever computing the average, so the averaging
    argument -- the entire point of the stage -- was skippable.

    The task now asks for the LEAST value at or above the average. That is
    just as valid a witness and just as unique, but it cannot be found without
    the comparison. The max heuristic still lands whenever the maximum happens
    to be the least such value, which is why this is a ceiling and not zero.
    """
    questions, answers = _sample("42.5")
    fn = STRATEGIES["max_number"]
    score = sum(1 for q, a in zip(questions, answers) if fn(_numbers(q)) == a) / len(answers)
    assert score <= 0.45, ("42.5 max_number still dominant", score)


def test_40_11_refutes_composites_and_certifies_primes():
    """40.11 (2026-11-06): the question asks to refute or certify the claim that
    Z_n is a field, so the verdict is computed: `field` exactly when n is prime.
    The witness of a refutation stays in the trace (`wit:`), and the widened
    composite draw keeps it off one value (the old headline bug: Z_14 and Z_6
    both refuted by 2): at least 3 distinct witnesses over 500 draws."""
    gen = _gen("40.11")
    witnesses, verdicts = set(), set()
    for seed in range(500):
        problem = gen.generate(_rng=random.Random(seed))
        n = int(problem.question_template.split("Z_")[1].split(",")[0])
        prime = n > 1 and all(n % k for k in range(2, n))
        assert problem.answer == ("field" if prime else "not_field"), (n, problem.answer)
        verdicts.add(problem.answer)
        wit = [s.content for s in problem.steps if s.content.startswith("wit:")]
        assert bool(wit) == (not prime), (n, wit)
        if wit:
            witnesses.add(wit[0].split("gcd(")[1].split(",")[0])
    assert verdicts == {"field", "not_field"}
    assert len(witnesses) >= 3, witnesses


def test_47_3_period_gcd_is_a_proper_divisor_most_of_the_time():
    """47.3's defect was gcd(p,q) == min(p,q) (e.g. p=8,q=2): "take the
    smaller number" wins. After the fix most draws should have gcd strictly
    less than min(p,q)."""
    gen = _gen("47.3")
    proper = 0
    total = 300
    for seed in range(total):
        problem = gen.generate(_rng=random.Random(seed))
        surface_numbers = _numbers(problem.question_template)
        # surface is "periods p=P, q=Q" -- the two numbers in the question.
        p, q = int(surface_numbers[-2][1]), int(surface_numbers[-1][1])
        g = gcd(p, q)
        if g < min(p, q):
            proper += 1
    assert proper / total >= 0.7, proper / total


def test_38_7_38_8_40_2_order_is_not_always_the_modulus():
    """Element-order stages 38.7/38.8/40.2 previously drew a generator (order
    == n) so often that "take the largest number" won 69%. Verify order < n
    (a proper divisor case) is now the common outcome."""
    for stage in ("38.7", "38.8", "40.2"):
        gen = _gen(stage)
        proper = 0
        total = 300
        for seed in range(total):
            problem = gen.generate(_rng=random.Random(seed))
            order = int(problem.answer)
            n = int(problem.question_template.split("Z_")[-1].split(",")[0].split(".")[0].rstrip("."))
            if order < n:
                proper += 1
        assert proper / total >= 0.55, (stage, proper / total)


def test_46_2_fixed_count_is_not_predictable_from_domain_size():
    """The real defect (conditional-shortcut audit, 2026-07-26): #fixed was a
    pure closed-form function of the printed domain size |D|'s parity, because
    the only involution ever drawn was the reflection f(x)=top-x on the WHOLE
    domain {0..top} -- fixed=1 iff top is even, a theorem about that specific
    map. A global answer-share scan saw a healthy ~16% modal share (the prior
    fair-coin-over-n fix balanced it) and cleared the stage; a scan that
    buckets by |D| instead found every bucket's answer 100% determined by a
    number already in the question.

    Fixed by generalizing to a genuine random involution (random-length
    transposition run, same construction as `_b_41_2`), so #fixed now varies
    within a fixed |D|. This pins the property that actually matters: no
    bucket's modal answer share may reach 50%, which would be true again if
    the reflection map ever came back as the only shape drawn.
    """
    import re

    gen = _gen("46.2")
    per_size: dict[int, list[str]] = {}
    for seed in range(4000):
        problem = gen.generate(_rng=random.Random(seed))
        m = re.search(r"\\\{0\.\.(\d+)\\\}", problem.question_template)
        assert m, problem.question_template
        size = int(m.group(1)) + 1
        per_size.setdefault(size, []).append(problem.answer.strip())

    assert len(per_size) >= 4, per_size.keys()
    for size, answers in per_size.items():
        assert len(answers) >= 30, (size, len(answers))
        counts: dict[str, int] = {}
        for a in answers:
            counts[a] = counts.get(a, 0) + 1
        share = max(counts.values()) / len(answers)
        assert share < 0.50, (
            size, counts, share,
            "46.2: #fixed is predictable from |D| alone -- the reflection-map "
            "regression this test exists to catch.",
        )


def test_certification_accepts_all_owned_stages():
    """Gate from the brief: 0 certification failures across every stage this
    task touched, at a larger sample than the audit script's own default."""
    for stage in ALL_OWNED_STAGES:
        gen = _gen(stage)
        failures = []
        for seed in range(200):
            problem = gen.generate(_rng=random.Random(seed))
            report = build_certification_report(problem, policy="olympiad_certified", use_z3=False)
            if not report.accepted:
                failures.append((seed, problem.answer, report.checks))
        assert not failures, (stage, failures[:3])
