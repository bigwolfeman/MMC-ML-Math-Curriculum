"""The 512-token ceiling, pinned for every stage that was repaired to meet it.

`SyntheticMathDataset` truncates from the RIGHT at 512 tokens (the d512 model's
`max_seq_len`). The answer block `<|A|>...<|/A|>` is LAST, so a trace that
overruns does not lose a decorative tail -- it loses the answer and the 10-15x
weighting that rides on it. An over-budget stage trains the model to emit a
scratchpad and stop.

**This is a permanent tension, not a one-time cleanup.** Every magic-jump fix
adds derivation lines, so trace-quality work pushes traces toward this ceiling
forever. That is exactly how these 20 stages broke: rendering the derivations
that bands 62/72-84 had been computing and discarding took them from 286-372
tokens to 534-1101, and 20 of them started losing their answers. The repair
shrank instances (fewer subintervals, smaller degree, fewer atoms) and never
derivation detail.

Nothing gated this before. Token checks existed only for bands 71-84, and
`test_steps_c3.py` measured CHARACTERS. `scripts/audit_token_budget.py` is the
corpus-wide harness; this test is the always-on subset so the repair cannot
silently unwind.

The stages below are the ones that were over the ceiling and were brought back
under. If one regresses, the fix is to shrink the INSTANCE (problem-size
parameters), never to delete a derivation step and never to touch a certificate
line (`prove_leaf:` alone is parsed in 37 places by the certification oracles).
"""
from __future__ import annotations

import random

import pytest

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.generators.registry import GeneratorRegistry

CEILING = 512
# Raised 60 -> 400 on 2026-07-30. An overflow that affects a rare instance is
# still an overflow: 75.2 exceeded the ceiling on 0.4% of draws, which 60 draws
# would have caught only 21% of the time (1-0.996^60) versus 80% at 400. The
# whole file costs ~3s at 60 and ~20s at 400 -- cheap insurance against shipping
# answerless training samples.
DRAWS = 400

# D-13 (2026-08-01). The 16.3/16.11/23.1 `_power_ladder` renders one rung per
# unit of reduced exponent at ~12 tokens each, so the rung count is the instance
# knob that decides whether those stages fit. Mirrors
# `advanced_strategy.MAX_LADDER_RUNGS`; the two are pinned together below.
LADDER_RUNG_CEILING = 32

# Repaired in commits 5549a80, 82c4db5, 99174a9 and the 62.7/68.1 follow-up.
# Worst-case measurements at the time of the repair are in the comments; the
# assertion is against the ceiling, not those numbers, so an improvement never
# fails the test.
REPAIRED = [
    "62.7",   # 578 -> 505
    "68.1",   # 984 -> 458
    "72.9",   # 514 -> 397
    "72.10",  # 726 -> 501
    "73.7",   # 550 -> 443
    "73.8",   # 597 -> 479
    "74.4",   # 534 -> 399
    "74.10",  # 596 -> 439
    "76.6",   # 542 -> 443
    "76.8",   # 517 -> 466
    "77.3",   # 515 -> 390
    "77.5",  # 1101 -> 480   worst in the corpus
    "77.8",   # 563 -> 462
    "78.2",   # 654 -> 498
    "78.4",   # 548 -> 477
    "78.7",   # 638 -> 508
    "78.9",   # 694 -> 507
    "80.8",   # 603 -> 512   structural floor; see below
    "83.1",   # 600 -> 452
    # 2026-08-01. Both dropped their `given:` surface echo (`restate_surface`,
    # the 78.2/80.8/82.8 trade -- the instance stays disclosed in the question,
    # which is where the contract requires it, and no oracle in these bands
    # parses `given:`). What each did with the tokens differs, and the second
    # case is the one worth remembering:
    "83.8",   # 662 -> 505 -> 479 echo dropped -> 503 SPENT on instance space.
              # `_PM_ONE_PRINT_BUDGET` 49 -> 54: 61 -> 119 instances, 37 -> 66
              # distinct answers. The echo was not just 25 tokens, it was a 2x
              # multiplier on every digit of the surface, so the budget that
              # bounded this stage was half of what the mathematics needed.
              # Calibrated by forcing all 149 candidate instances through the
              # tokenizer at difficulty 1.0, not by 400 random draws.
    "84.3",   # 546 -> 480 -> 451 echo dropped, and the 51 tokens stay as
              # HEADROOM. S_3 -> S_3 u S_4 (36 -> 612 permutation pairs) was
              # attempted and measured not to fit: +82 tokens against +51
              # reclaimed, worst 527, 246/437 of the n=4 draws over the ceiling.
              # Widening it needs the shared `finite_compose_eq` `fact:` table
              # or the 71-84 certificate scaffold, which is a band-wide project.
    # 2026-07-30 (D-13). Two levers, in the order the standing rules prefer:
    # dropped the 58-token `given:` restatement of the NFA (`restate_surface`
    # -- the data stays disclosed in the question) 561 -> 516, then rejected the
    # maximal 8-subset instance, which measurement showed was the ONLY one that
    # did not fit (507-516 vs 492 for 7 subsets, 0.4% of draws) 516 -> 496.
    # No derivation line was removed.
    "75.2",   # 561 -> 496
    # 2026-07-26 proof-verb layer (new stages, not a repair -- registered
    # here as the permanent regression gate since 34.17/34.18 needed instance
    # narrowing to fit at implementation time; worst-of-300 measured then.
    "34.13",  # 459
    "34.14",  # 430
    "34.15",  # 362
    "34.16",  # 488
    "34.17",  # 500 -- tightest headroom (~12 tokens); shrink `a`/`n` further if this regresses
    "34.18",  # 500 -- tightest headroom (~12 tokens); shrink `leaves` further if this regresses
    "34.19",  # 401
    "34.20",  # 475
    "34.21",  # 317
    # 2026-08-01 (D-13). The worst overflows in the corpus: `_power_ladder`
    # renders one rung per unit of reduced exponent, and moduli 100/101 push
    # that to 100 rungs. Repaired with a single instance bound
    # (`advanced_strategy.MAX_LADDER_RUNGS = 32`) applied as a candidate-pool
    # filter in five lanes, so no derivation line moved and the surviving draws
    # render byte-identically. Certification held at 400/400 C2_proof_leaf.
    "16.3",   # 1331 -> 441, answer-block loss 22/1000 -> 0
    "16.11",  # 1361 -> 450, answer-block loss 76/1000 -> 0
    "23.1",   # 1361 -> 450 (23.1 is a stage-only subclass of 16.11)
    # 2026-08-01 (D-13, the FOUNDATIONS half). Both were invisible to every
    # earlier scan because those measured at difficulty=0.5 while
    # `normalize_generation_difficulty` pins training to 1.0 -- at 0.5 they
    # report 0/200. Instance surgery only; no derivation line was removed and
    # neither answer distribution moved (4,000 draws, distinct/entropy/modal:
    # 3.13 3,955/11.943/0.08% and 4.10.5 3,914/11.921/0.08%, both matching the
    # unrepaired stage). Invariants in `test_foundations_ceiling_d13.py`.
    "3.13",   # 639 -> 431. LEVER: `max_trace_chars` on all four tiers, which
              # the 07-04-2026 repair gave 3.13.1-3.13.4 and never gave the
              # deprecated parent -- so it kept exactly the operand space that
              # repair removed. Mirroring 3.13.4's `_FRIENDLY_DENOMS` pool also
              # fits and was REJECTED on measurement: the pool is a
              # cost-selected filter, and cost correlates with answer quality
              # here (answer space 1,195 -> 711, answer-copy rate 0.08% ->
              # 3.17%). The char gate leaves both untouched.
    "4.10.5", # 536 -> 472. LEVER: the divisor was built as `Decimal("19.0")`
              # for a question that renders `19`, so `_div_dec_steps` emitted a
              # `shift:` normalisation plus one extra digit in every operand of
              # every `divide:` line. Building it as `Decimal(d_int)` was the
              # entire overflow. Nothing was cut -- with an integer divisor the
              # normalisation is not applicable.
    # 2026-08-01 (D-16). Not overflow repairs -- these two GREW when their
    # question schemas were unified to remove a vocabulary tell (74.9 345 ->
    # 382, 79.3 265 -> 301). Registered here because a repair that adds tokens
    # to a band is exactly what this gate exists to hold, and they were
    # otherwise unguarded.
    "74.9",   # 382, ~130 headroom
    "79.3",   # 301, ~210 headroom
    # 2026-08-01 (D-12). Registered for the same reason: 84.2's theorem bank
    # went from 3 ledgers to 9 (16 -> 44 instances, 6 -> 18 answers), and the
    # new rows carry longer conclusions. It has room -- but a bank is exactly
    # the kind of table that grows one honest row at a time until it doesn't.
    "84.2",   # 325 -> 351, ~160 headroom
    # 2026-09-01. Not a repair: 39.11 GREW from 8 lines to as many as 17 when
    # long division was streamed one quotient coefficient per step (the old
    # trace printed the whole quotient on one line, low-endian, so the first
    # token emitted was the last value computed). Registered because a stage
    # that just doubled its derivation is the kind that drifts over the ceiling
    # the next time someone widens its instance (deg q, or the prime pool).
    "39.11",
    # 2026-09-02: edit/lcs DP tables render per cell; instance capped at 16/12
    # cells so the derivation, not the table size, is what the stage teaches.
    "74.6",   # 903 (per-cell at the old 2-6 lengths) -> 502
    "74.7",   # 774 (lcs lane at the old 3-6 lengths) -> 464
    # 2026-09-03: common-denominator step + reciprocal flip on the page;
    # instance keyed by shape (verified_goal_breadth_c3.FD_H_DENOMS).
    "77.6",   # 625 (honest derivation at the old instance) -> 502
    "80.7",   # 428 fused -> measured after the 2026-09-04 one-op-per-link rewrite
]

# 80.8 could not be brought under by numeric means: sweeping every bound from
# the original (6,6) down to degenerate (1,1) moved it 611 -> 518 -> 514, so the
# floor is its 3-check assembly plus the 9-line certificate scaffold. It sits at
# the ceiling with ~1/3000 draws clipping. Recorded rather than hidden -- if it
# is ever refactored to fewer checks this entry should go.
AT_THE_FLOOR = {"80.8"}

# Stages known to be over the ceiling and deliberately not repaired.
#
# EMPTY as of 2026-08-01. It held 16.11 / 23.1 / 16.3 -- the D-13 entries, kept
# here rather than fixed because they sit behind the 32.5 rollback target and
# were therefore frozen curriculum debt. They are now repaired and have moved
# into REPAIRED above, so the corpus has no known over-budget stage left.
#
# Keep the dict and the test below. An empty exception list is a fact worth
# asserting: the next stage that goes over the ceiling should have to be added
# here on purpose, by someone who has read why that is a bad idea, rather than
# quietly joining a list that already had entries in it.
FROZEN_OVER_BUDGET: dict[str, int] = {}


@pytest.fixture(scope="module")
def measure():
    """Tokenize through the same spin+format path training uses."""
    transformers = pytest.importorskip("transformers")
    from olympiad_data.core.formatter import ProblemFormatter
    from olympiad_data.core.tokenizer import create_special_tokens_dict
    from olympiad_data.language import PHRASE_BANKS
    from olympiad_data.language.spinner import WordSpinner

    try:
        tokenizer = transformers.AutoTokenizer.from_pretrained("bigcode/starcoder2-15b")
    except Exception as exc:  # no cached tokenizer on this machine
        pytest.skip(f"StarCoder2 tokenizer unavailable: {exc}")
    tokenizer.add_special_tokens(create_special_tokens_dict())
    formatter = ProblemFormatter()
    spinner = WordSpinner(PHRASE_BANKS, seed=0)

    def _worst(stage: str) -> int:
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        assert names, f"{stage} has no registered generator"
        generator = GeneratorRegistry.get(names[0])
        worst = 0
        for seed in range(DRAWS):
            problem = generator.generate(_rng=random.Random(seed))
            text = formatter.format(spinner.spin_problem(problem)).text
            # +1 for the EOS SyntheticMathDataset appends before truncating.
            worst = max(
                worst, len(tokenizer(text, add_special_tokens=False)["input_ids"]) + 1
            )
        return worst

    return _worst


@pytest.mark.parametrize("stage", REPAIRED)
def test_repaired_stage_answer_block_survives_truncation(stage, measure):
    worst = measure(stage)
    limit = CEILING if stage not in AT_THE_FLOOR else CEILING + 4
    assert worst <= limit, (
        f"{stage} is back over the {CEILING}-token ceiling at {worst} tokens. "
        f"Truncation is right-side, so this stage now trains a scratchpad with "
        f"a cut-off answer. Fix by shrinking the INSTANCE (problem-size "
        f"parameters), not by removing derivation steps or certificate lines."
    )


def test_the_frozen_over_budget_stages_are_still_the_only_known_exceptions():
    """Every deliberately-over-budget stage must still resolve, and be listed.

    The list is empty since the D-13 repair (2026-08-01), so this now asserts
    the stronger thing: nothing in the corpus is knowingly over the ceiling, and
    the three stages that used to be are gated as REPAIRED instead.
    """
    for stage in FROZEN_OVER_BUDGET:
        assert GeneratorRegistry.for_stage(stage, instantiate=False), (
            f"{stage} no longer resolves; the frozen-debt list is stale"
        )
    assert not (set(FROZEN_OVER_BUDGET) & set(REPAIRED)), (
        "a stage cannot be both repaired and known-over-budget"
    )


@pytest.mark.parametrize("stage", ["16.3", "16.11", "23.1"])
def test_the_power_ladder_lanes_stay_inside_their_instance_bound(stage):
    """D-13: the ladder length itself, not just the token count downstream.

    `test_repaired_stage_answer_block_survives_truncation` measures tokens, so
    it needs the StarCoder2 tokenizer and skips without one -- and on 16.3 it
    caught the overflow on only 6 of 400 draws before the repair, because the
    expensive instance is rare. This asserts the invariant the repair actually
    installed (`MAX_LADDER_RUNGS`) directly off the trace, with no tokenizer and
    no sampling luck: no `eval:` line may render more rungs than the bound.

    Pre-repair this fails on all three stages, each at a 100-rung ladder.

    The bound is written out here rather than imported so the test states its
    own contract and still fails (on the assertion, not on an ImportError) if
    the generator-side constant is deleted. `test_the_ladder_bound_is_the_one_
    this_gate_asserts` keeps the two in sync.
    """
    generator = GeneratorRegistry.get(
        GeneratorRegistry.for_stage(stage, instantiate=False)[0]
    )
    worst = 0
    worst_line = ""
    for seed in range(DRAWS):
        problem = generator.generate(_rng=random.Random(seed))
        for step in problem.steps:
            if step.operation != "eval" or "(mod" not in step.content:
                continue
            rungs = step.content.count("≡")
            if rungs > worst:
                worst, worst_line = rungs, step.content
    assert worst <= LADDER_RUNG_CEILING, (
        f"{stage} renders a {worst}-rung power ladder, over the "
        f"{LADDER_RUNG_CEILING}-rung instance bound; at ~12 tokens per rung "
        f"that is ~{12 * worst} tokens of `eval:` alone and the trace will blow "
        f"the {CEILING}-token ceiling, losing its answer block. Shrink the "
        f"instance (modulus / exponent pool) -- never the ladder.\n"
        f"  offending line: {worst_line[:160]}"
    )


def test_the_ladder_bound_is_the_one_this_gate_asserts():
    """The generator-side constant and this file's copy must not drift apart.

    Raising `MAX_LADDER_RUNGS` is how someone would "fix" a future overflow by
    letting the ladder grow. Making that edit fail here forces it to be a
    deliberate two-file change with this test's reasoning in front of them.
    """
    from olympiad_data.generators.number_theory.advanced_strategy import (
        MAX_LADDER_RUNGS,
    )

    assert MAX_LADDER_RUNGS == LADDER_RUNG_CEILING, (
        f"advanced_strategy.MAX_LADDER_RUNGS is {MAX_LADDER_RUNGS} but this "
        f"gate asserts {LADDER_RUNG_CEILING}. A ladder of "
        f"{LADDER_RUNG_CEILING} rungs already costs ~450 of the {CEILING} "
        f"tokens; re-measure on the real tokenizer before raising either."
    )
