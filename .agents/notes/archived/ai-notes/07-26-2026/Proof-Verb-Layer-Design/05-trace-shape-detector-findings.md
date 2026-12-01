# Trace-shape determinism detector — built, and its first corpus run

**Date:** 2026-07-26. Item 0 of `01-what-we-need-to-build.md`, now done.
**Tool:** `scripts/audit_trace_shape.py` · **Gate:** `tests/generators/test_trace_shape_determinism.py`

## What it tests

The pretraining contract has two halves that pull opposite ways:

| | determined by the question? |
|---|---|
| trace SHAPE | **YES** — else the target is non-unique at that position |
| answer VALUE | **NO** — else nothing to learn |

Every detector we owned tested the *value* channel. Nothing tested *structure*.
This closes that.

## Two tiers, deliberately

**Tier 1 — hard violation, zero false positives.** Two draws whose question text
is byte-identical but whose verb sequences differ. Identical question ⇒
identical information ⇒ the shape difference cannot have come from the data, so
it came from the RNG. Every hit is a real bug.

**Tier 2 — review flag, not a verdict.** Numerals masked, so draws sharing a
phrasing skeleton bucket together. Shape variation there is *usually legal* —
branching forced by the stated data is deliberate design in ~4.2% of stages.
Reported ranked with an example pair for a human to judge. **Do not quote Tier 2
counts as defects.**

The naive one-tier version ("all draws must share one shape") would be a
false-positive machine and would get ignored, which is the same outcome as no
detector.

## Verification of the detector itself

Three mutations, each reverted after:

| mutation | line | result |
|---|---|---|
| `hard = {}` (never report a violation) | `:137` | `test_hidden_branch_is_a_tier1_violation` FAILED ✓ |
| shape includes payloads, not just verbs | `:88` | `test_verb_sequence_ignores_payloads` FAILED ✓ |
| skeleton stops masking numerals | `:93` | `test_skeleton_masks_numerals…` FAILED ✓ |

Restored: `5 passed`. All three failed the *right* test — no no-op mutations.

**A test in this file passed vacuously on the first run** and it is worth
recording. `Problem(stage=99)` violates a 1-18 validation bound, so every draw
raised, `audit_stage` swallowed the exceptions into its `errors` count, `hard`
came back empty, and `test_data_forced_branch_is_not_a_tier1_violation` reported
green against a generator that never produced a single problem. Fixed by
`_assert_really_ran()`, which every test now calls. This is the "test that
passes when the code is broken" failure caught in its natural habitat.

## First corpus run — 838 stages × 40 draws

**31 Tier 1 violations.** 774 of 838 stages had questions repeating often enough
for Tier 1 to speak to them at all; the other 64 are untested by it, so **31 is
a floor, not a total.**

| band | stages | signature |
|---|---|---|
| 20 | 13 | `construct:` vs `excluded_cases:` at position 3 |
| 22 | 9 | `eval:` vs `reject:` at position 3 — **`route:` itself differs** |
| 82 | 3 | `eval:` count varies with undisclosed domain size |
| 78 | 2 | `eval:` count varies |
| 84, 81, 26, 23 | 1 each | 26.9 `+descent_step×2`; 23.7 `case:` vs `descent_step:` |

### Split by the 32.5 rollback frontier

- **Frozen debt (24):** 20.1-20.14 (13), 22.1-22.10 (9), 23.7, 26.9
- **Ahead, fixable now (7):** 78.2, 78.7, 81.6, 82.2, 82.5, 82.6, 84.10

### Hand-verified examples

**22.1 — the worst, and the clearest demonstration of the blind spot.**
Identical question (`a=3, b=3`, "report the square gap") yields:

```
seed 12:  route: equality_audit        seed 35:  route: reject_then_repair
          eval: (a−b)² = (3−3)² = 0              reject: theorem_shortcut ⊥ (missing
          prove_leaf: L1 equality_gap…                  precondition: positivity/convexity)
          verified_by: L1 <- equality_…         gate: (a−b)²=gap=0
                                                verified_by: L1 <- theorem_precondition_…
answer: 0                              answer: 0
```

The divergence begins at `route:`, which is a **prediction target** in
pretraining — so the model faces a coin flip at that position and the entire
downstream shape follows from it. **Both answer `0`, which is exactly why the
existing exact-question answer-collision test rated this stage clean.** Same
question → same answer → different procedure. That is the blind spot in one
example.

**82.2 — ahead of the frontier, so actionable.** The question states
`cand (g∘f)≠target@1` but never states the **domain size**. Seed 2 draws a
2-element domain (2 `eval:` lines), seed 12 draws 3 (3 `eval:` lines). The
question does not determine how many evaluation lines follow. Fix is the
27.4 recipe: **disclose the drawn quantity in the question.** Cheap.

**20.1 — frozen.** Position 3 is `construct: witness_ledger=…` or
`excluded_cases: n<0 impossible; colors<1 impossible…` purely by RNG on an
identical question. Both are boilerplate; the stage is *also* ceremony
(`small_case_formula_oracle=audited` computes nothing). Two defects, one stage.

## What I did NOT verify

- **28 of the 31 are unread.** I hand-checked 22.1, 82.2 and 20.1. The other 28
  are the detector's word, and the detector is one day old.
- **The 136-stage Tier 2 worklist is entirely unreviewed.** Most of it is
  expected to be legal data-forced branching. No one has looked.
- **64 stages are invisible to Tier 1** (questions too varied to collide at 40
  draws). Raising `--draws` would shrink that set; I did not.
- Whether the band-20 and band-22 defects share one root cause in a common base
  class. The signatures are suspiciously uniform within each band, which hints
  at one shared draw site per band rather than 13 and 9 independent bugs.

## DEFERRED BY THE MAINTAINER (2026-07-26): bands 20 and 22 — 24 stages

**Ruling: leave them alone for now, address later.** Recorded here so the debt
stays visible instead of decaying into "nobody noticed".

- **Band 22 (9 stages: 22.1-22.7, 22.9, 22.10)** — the more damaging of the two.
  The shape divergence begins at the **`route:` line itself**
  (`equality_audit` vs `reject_then_repair`), which is a prediction target in
  pretraining. A coin flip there propagates to the entire downstream trace. This
  is the worst position a shape defect can occupy.
- **Band 20 (13 stages: 20.1-20.6, 20.8-20.14)** — position 3 is `construct:`
  or `excluded_cases:` by RNG on an identical question. Both are boilerplate,
  and these stages are *also* ceremony
  (`check_overcount: small_case_formula_oracle=audited` computes nothing), so a
  shape fix alone would not make them teach.
- Plus **23.7** (`case:` vs `descent_step:`) and **26.9** (`+descent_step×2`).

All sit behind the 32.5 rollback target, so fixing them changes data the run has
already consumed. **When this is picked up, band 22 goes first** — the `route:`
position makes it strictly worse than band 20, and band 20 needs a
ceremony rebuild rather than a shape patch anyway.

## Next

1. Fix the 7 ahead-of-frontier stages — 82.2's "disclose the domain size" is the
   template for most of them.
2. Read the remaining 28 before quoting the number anywhere.
3. Decide with the maintainer whether bands 20/22 (24 stages, frozen) are worth
   unfreezing. 22.x is a `route:`-level coin flip, which is the most damaging
   position a shape defect can occupy.
4. Wire Tier 1 into the standing test suite once the ahead-of-frontier set is
   clean, so new stages cannot regress. The frozen set needs an allowlist with
   the same shape as `FROZEN_OVER_BUDGET` in the token-budget gate.
