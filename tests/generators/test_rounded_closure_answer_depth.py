"""56.1 and 56.4 must not hand their answer to a one-step reader.

Both stages shipped an answer that was a VERBATIM COPY of a quantity already
printed in the question, by two different mechanisms:

- **56.1 (orbit-stabilizer)**: `|orbit| = m/gcd(k,m)` equals `m` exactly
  whenever `k` is coprime to `m` -- and for PRIME `m` every nonzero `k` is
  coprime, so `|orbit| = m` was FORCED, reproducing the `X=Z_m` modulus already
  in the question. Primes 3, 5, 7 were all in the original `randint(3, 8)`
  range. Measured ~77% of draws a literal copy.
- **56.4 (quotient ring)**: `a·b mod d` is an exact copy of the other operand
  whenever `a == 1` or `b == 1`. The identity multiplier is the same disease
  one level up from the `a == 0` case a previous pass had already fixed.

Why this matters more than it looks: answer tokens carry 10-15x weight in this
trainer. When the answer is copyable, the cheapest way to cut loss is the copy,
so the derivation never becomes causally necessary -- high `tf_accuracy`, low
`gen_em`. A stage in that state certifies as perfectly correct while teaching
nothing, which is the failure mode this curriculum keeps rediscovering.

**This test deliberately does NOT assert a raw substring-leak rate.** Both
answers are small integers and the questions are full of small integers, so
`answer in question` sits near 58% for 56.1 even when the stage is completely
healthy -- the same artifact that makes 46.1 (`f(g(x))` over printed tables)
score 100% while being a genuine two-lookup computation. Asserting on that
number would fail forever and get deleted.

What it asserts instead is the property that actually distinguishes a copy from
a coincidence: **no single fixed slot in the question predicts the answer.** A
real copy is positional and systematic (always the modulus, always the other
operand); a coincidence is scattered. That is the D1 depth criterion, and it is
what the repair actually moved -- 56.1's best fixed slot went from a forced
~77% to 25%.
"""
from __future__ import annotations

import random
import re

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 400
# A copy is positional and systematic. Half the draws sharing one slot is far
# past anything coincidence produces here (observed healthy: 25% and 18%).
MAX_SLOT_HIT = 0.50

_INT = re.compile(r"\d+")


def _slot_hit_rate(stage: str, draws: int = DRAWS) -> tuple[float, int]:
    """Best rate at which one fixed question-number slot equals the answer."""
    names = GeneratorRegistry.for_stage(stage, instantiate=False)
    assert names, f"{stage} has no registered generator"
    generator = GeneratorRegistry.get(names[0])

    rows = []
    for seed in range(draws):
        problem = generator.generate(_rng=random.Random(seed))
        nums = _INT.findall(problem.question_template)
        rows.append((nums, problem.answer.strip()))

    assert rows, "no draws produced; a pass below would be vacuous"
    width = max(len(n) for n, _ in rows)
    best, best_slot = 0, -1
    for i in range(width):
        hits = sum(1 for nums, ans in rows if i < len(nums) and nums[i] == ans)
        if hits > best:
            best, best_slot = hits, i
    return best / len(rows), best_slot


@pytest.mark.parametrize("stage", ["56.1", "56.4"])
def test_no_question_slot_predicts_the_answer(stage):
    rate, slot = _slot_hit_rate(stage)
    assert rate < MAX_SLOT_HIT, (
        f"{stage}: question number #{slot} equals the answer on {rate:.0%} of "
        f"{DRAWS} draws. That is a positional copy, not a coincidence -- the "
        f"answer is being handed to a one-step reader while carrying 10-15x "
        f"loss weight. Fix the INSTANCE distribution (56.1: keep the modulus "
        f"composite so a proper divisor of m is reachable; 56.4: keep both "
        f"operands out of {{0, 1}}), not the trace."
    )


def test_56_1_orbit_size_is_not_the_printed_modulus():
    """The specific mechanism, pinned separately from the general property.

    `X=Z_m` is printed in the question and `|orbit| = m` was the forced outcome
    for prime `m`. This fails if the modulus pool ever readmits primes.
    """
    generator = GeneratorRegistry.get(
        GeneratorRegistry.for_stage("56.1", instantiate=False)[0]
    )
    copies = 0
    for seed in range(DRAWS):
        problem = generator.generate(_rng=random.Random(seed))
        m = re.search(r"X=Z_(\d+)", problem.question_template)
        assert m, f"56.1 question no longer prints X=Z_m: {problem.question_template}"
        if m.group(1) == problem.answer.strip():
            copies += 1
    rate = copies / DRAWS
    assert rate < MAX_SLOT_HIT, (
        f"56.1 orbit size equals the printed modulus on {rate:.0%} of draws. "
        f"A prime modulus forces |orbit| = m/gcd(k,m) = m for every nonzero k, "
        f"so the answer is the modulus verbatim. Keep the pool composite."
    )
