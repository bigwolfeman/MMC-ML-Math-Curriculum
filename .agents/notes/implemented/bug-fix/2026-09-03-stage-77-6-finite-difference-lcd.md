# Agent Note: Stage 77.6 puts the common-denominator sum and the reciprocal flip on the page

Status: implemented

## Problem

Stage 77.6 (difference quotient of a small polynomial) evaluated each sample
point on one line whose last `=` was a four-term signed sum over mixed
denominators:

```
eval: f(−7/4)=−2·(−7/4)³+3·(−7/4)²+4·(−7/4)+2=343/32+147/16−7+2=477/32
eval: D=(477/32−(991/32))/(1/2)=(−514/32)/(1/2)=−257/8
```

On the live d512 run's certified holdout (2026-09-03, step 13,223,200, 0.92
answer accuracy) every miss was in that sum. The wrong 481/32 is exactly what
−7 scaled to −220/32 instead of −224/32 produces, so the slip was in the
conversion the line never showed. Every cube, square and coefficient product
was right. One graded-correct sample reached gold through two cancelling
errors of 40/64 (3423/64 for 3383/64, then −841/64 for −801/64), so the
answer was not being read off the scratchpad. The quotient line also fused
the reciprocal flip and the reduce, the jump CLAUDE.md names as canonical, and
the sample points x±h never appeared before being used.

## Decision

`verified_goal_steps_c2._finite_difference` now renders:

```
rw: f(x)=3x³−3x²−2x−1; D=(f(x)−f(x−h))/h
eval: x−h=−2−1/2=−5/2
eval: f(−2)=3·(−2)³−3·(−2)²−2·(−2)−1=−24−12+4−1=−33
eval: f(−5/2)=3·(−5/2)³−3·(−5/2)²−2·(−5/2)−1=−375/8−75/4+5−1=−375/8−150/8+40/8−8/8=−493/8
eval: D=(−33−(−493/8))/(1/2)=(−264/8−(−493/8))/(1/2)=(229/8)·2=458/8=229/4
```

The points line derives x+h, x−h and 2h as the rule needs. A rational point's
evaluation chain gains two links after the term values: the terms over their
least common denominator, then the unreduced numerator sum; an integer point
has nothing to convert and keeps its old chain. The quotient converts both
evaluations to one denominator before subtracting, writes division by a
fraction as the reciprocal product, and reduces last. Links that would
restate their neighbour are dropped, and division by h=1 is not a step.
`_eval_line` keeps its signature for the fifteen other callers and takes
`common_denominator=True` for this one.

The instance shrank to fit. Every digit is a token and U+2212 is two, so the
cost is set by numerator size and by how many rational sample points a draw
has. The old instance (degree ≤3, |x|≤3, h∈±{1,1/2,1/4}, any rule) measured
625 worst once the derivation was honest. Now |x|≤2 and the step denominators
are keyed by shape in `verified_goal_breadth_c3.FD_H_DENOMS`: quadratics keep
{1,2,4} one-sided and {1,2} centered; cubics take {1,2} one-sided and {1}
centered. Worst 502 over 5000 draws, zero over; the bound "longest trace plus
longest question template" is 503. Answers: 216 distinct over 2000 draws,
modal 0.088 on the computational lanes.

## Alternatives considered

- **Only the common-denominator line.** Fixes the confirmed miss but leaves
  the points and the flip hidden; rejected as a partial repair of a line
  that had three fused steps.
- **A separate `Δf=` line before `D=`.** Cleaner to read; measured +12
  tokens for the extra label and prefix on a stage where the ceiling binds.
  Rejected. The single line states the divisor once per step instead.
- **A separate common-denominator line with its own `f(point)=` label.**
  First version. Folding it into the eval chain saves the restated label
  (~10 tokens per rational point) and changes nothing about what is shown.
- **Break out the powers** (`(−5/2)³=−125/8`). All six power/product steps
  in the failing samples were right; the tokens go where the misses are.
  Revisit if a probe shows a power slipping.
- **Drop cubics to fit at |x|≤3 with all steps.** Fits at 485 but removes
  the exact shape the run was failing on. Rejected.
- **Cut the coefficient bound 5→3.** Measured: numerator digit counts barely
  move, worst case unchanged within spin variance. Rejected as no-op.
- **Shorten the 94-token `rw:` line.** Corpus-wide notation contract;
  not touched.

## Consequences

- `tests/generators/test_stage77_6_finite_difference.py` evaluates every
  chain link exactly and checks each equals the value it should, checks the
  shape is a function of (rule, x, h), the LCD step appears exactly for
  rational points with something to convert, the flip appears exactly for
  fractional h, the instance obeys the shape-keyed policy while still
  drawing every shape, and the answer stays rich.
- `test_steps_c2._OVER_BUDGET["77.6"]` re-pinned to 510; 77.6 registered in
  `test_token_budget_repair.REPAIRED` (as are 74.6/74.7, whose 2026-09-02
  registration had silently missed: the replace anchor was not the end of
  the list).
- The 77.6 data distribution changes for the live run, which is parked on
  this stage. That is a mid-stage change against the 2026-07-29 ruling;
  The maintainer chose it on 2026-09-03 because the stage was not graduating.
- Not verified: convergence on the new trace, and whether the centered
  cubic at a fractional step (now excluded) needs its own stage later.
