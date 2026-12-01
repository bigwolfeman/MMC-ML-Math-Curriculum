# 6.22.5 — the long division hid one operand

**2026-08-12.** the maintainer: *"6.22.5 seems unlearnable."* It is not unlearnable. It
had a magic jump, and the failing traces carry their own control.

## The defect

The old rendering fused a whole long-division step onto one line:

```
1,794 = 3 × 465 + 399
```

That reads as one equation. It is three operations: pick the quotient digit,
compute `3 × 465 = 1,395`, subtract. **The product 1,395 was never written**, so
the subtraction had an operand that appears nowhere in the trace.

## The evidence, from the run's own holdout

Eight failing samples at step 10,618,000-10,618,400 (`gen_em` 0.48 then 0.36).
First divergence in each, classified:

| | count |
|---|---|
| quotient digit correct, **remainder wrong** | **7 / 8** |
| quotient digit wrong | 1 / 8 |

```
s5  2,476 ÷ 617  true q=4 r=8    model q=4 r=208   hidden: 4×617 = 2,468
b4  4,960 ÷ 774  true q=6 r=316  model q=6 r=36    hidden: 6×774 = 4,644
b9  3,461 ÷ 664  true q=5 r=141  model q=5 r=101   hidden: 5×664 = 3,320
```

**The control is in the same trace.** Every one of these problems opens with a
nine-digit subtraction whose operands are both printed:

```
$465z = 445,119,307 − 399,817$
$465z = 444,719,490$
```

That line was correct in **8 of 8**. Same model, same forward pass, larger
numbers. Magnitude is not the problem; the missing token is.

Implied per-line accuracy 86.5% (`0.42 ** (1/6)`). Six division lines compound
with no recovery, so `gen_em` 0.90 would need 98.3% per line — on an operation
whose hard half is unwritten.

Teacher-forced loss was 0.005 the whole time. The six remainders are ~3% of
tokens, so the structure is free and the loss barely feels the hard positions.
This is the high-`tf_accuracy` / low-`gen_em` signature from a third cause.

## What changed

`_exact_division_digit_steps` now spends three lines per quotient digit, each
with every operand visible:

```
$9,182,625 → 918$          take_window     (leading window, once)
$6 × 141 = 846$            trial_product
$918 − 846 = 72; Q = 6$    divide_digit
$72 × 10 + 2 = 722$        bring_down
$5 × 141 = 705$            trial_product
$722 − 705 = 17; Q = 65$   divide_digit
```

`take_window` was **found by the gate, not by reading.** The leading window is a
prefix of the dividend, so it is visible on the page without ever having been
stated as a value — the same defect at smaller scale. The first version of this
fix still had it.

The running `Q` accumulator is kept. The model assembles it correctly today; the
failure was never in the assembly.

## Why five digits and not six

The maintainer's call, and the budget agrees. Truncation is right-side, so an overrun
does not shorten the derivation — it removes `<|A|>` and the sample stops being
answerable.

Measured on the real format path (starcoder2 + the 17 special tokens):

| variant | median | max | fits 512? |
|---|---|---|---|
| old fused rendering, 6-digit | 396 | 404 | yes |
| decomposed, 3-digit | 332 | 342 | yes |
| decomposed, 4-digit | 408 | 422 | yes |
| **decomposed, 5-digit** | **476** | **494** | **yes** |
| decomposed, 6-digit | 562 | 577 | no — 286/300 over |

Worst case driven directly rather than sampled (trace width is a deterministic
function of `(x, a, b)`): **496 tokens** at `x=99,999 a=991 b=999,999`, over
32,540 adversarial draws, zero above 512. **16 tokens of margin — thin.** Any
widening of the operand ranges needs re-measuring, which is what
`test_the_widest_6_22_5_sample_still_fits_512_tokens` is for.

`_LARGE_LINEAR_MAX_SOLUTION = 99_999` carries the reason at the definition.

## No check line, deliberately

The stage-5 trace contract in CLAUDE.md asks for one. Here it would read
`$65,125 × 141 = 9,182,625$` — a five-by-three-digit multiplication on one line,
which is the exact defect being removed. Decomposing it does not fit. The trace
already ends on `$705 − 705 = 0$`, an exactness invariant that is *derived* with
both operands visible rather than asserted. **Filed, not fixed:** a sound check
here needs either a cheap independent test (casting out nines) or a larger
context.

### Correction to my own earlier framing

I called the answer "a triple copy" and cited the answer-weight rule. That rule
is about values copyable **from the question**; here the answer is derived
through fifteen lines of work, so it does not apply. Ordinary scratchpad
behaviour, not a leak.

## Gates

`tests/generators/test_modeling_scale_generators.py`:

* `test_long_division_never_subtracts_an_operand_it_did_not_write` — walks every
  trace keeping the set of values the trace has stated, and asserts both
  operands of every `divide_digit` subtraction are already in it. ~2,000
  division lines over 400 seeds. Also checks each `trial_product` is true, each
  remainder is reduced below the divisor, and each window is the *shortest*
  leading prefix that works.
* `test_the_widest_6_22_5_sample_still_fits_512_tokens` — real tokenizer, 400
  draws plus the corner the draw space allows and a random sample will miss.
* `test_five_digit_cap_holds_and_is_the_token_budget_talking`.

**Verified the gate can fail.** Removing the `trial_product` line from the
generator (the original defect, reintroduced) fails three tests, including
`seed 0: subtracts 846, which the trace never wrote -- this is the
hidden-operand magic jump`. Source restored, 17/17 pass.

## Measurements after the change

```
tokens      med=476  p95=494  max=494   over 512 = 0/3000
steps       7-20
answers     2,730 distinct / 3,000   modal 1.37%
questions   3,000 distinct / 3,000
certified   300/300
suite       6242 passed, 6 skipped, 1 xfailed, 2 xpassed, 0 failed (167s)
```

## Resuming the run

Read from `checkpoints/morph_seed_d512_repair_rerun_v2/final_step_10618484.pt`:

```
6.22.5  start_step 10,606,802  steps_in_stage 11,682  consecutive_perfect 0
        timeout_steps None
```

* **No timeout**, so a resume cannot expire the stage while it relearns.
* 11,682 steps is early. Its own siblings took **6.22.1 168k, 6.22.2 29k,
  6.22.3 36k, 6.22.4 103k**. So "unlearnable after 11.7k" was never supportable
  on the step count — the structural evidence above is what carries the claim.
* The stage consumed 11.7k steps of the old fused format. The model has partial
  weight on a grammar that no longer ships. Expect a visible dip before it
  recovers; that is relearning, not regression.

## Files

* `src/olympiad_data/generators/algebra/modeling_scale.py` —
  `_exact_division_digit_steps`, `_LARGE_LINEAR_MAX_SOLUTION`,
  `LargeLinearEquationGenerator.generate`
* `src/olympiad_data/curriculum/stages.py` — 6.22.5 descriptor
  (`max_digits` 6→5, `min_steps/max_steps` 6-11 → 7-20)
* `configs/atoms/foundations_and_elementary_algebra.yaml` —
  `alg.scale.large_linear_equation`
* `tests/generators/test_modeling_scale_generators.py`,
  `tests/generators/test_stage6_algebra_bridge_integration.py`
