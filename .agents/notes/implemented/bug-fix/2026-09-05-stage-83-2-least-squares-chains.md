# Agent Note: 83.2 and 83.7 show every least-squares operation

Status: implemented

## Problem

83.1 graduated in about 3,000 steps once its chains were honest
(`2026-09-05-stage-83-1-covariance-spectrum-chains.md`). The run then sat on
83.2 for 7,000 steps at a holdout between 0.20 and 0.60. The maintainer pasted the
sample log. Every line of the old trace fused several operations into one
`=`:

```
eval: Σa₁²=3, Σa₁a₂=−5, Σa₂²=13, Σa₁y=−3, Σa₂y=16     five totals, no terms
eval: \det=3·13−(−5)·(−5)=14                            two products and a difference
eval: β₀=(13·(−3)−(−5)·16)/14=41/14=41/14              products, double negative, restated link
```

The certified-holdout misses at step 13,771,600 say which links the model
cannot do in its head. Three of four were `Σa₂y`, three products and their
sum written as a bare total (21 for t=[4,−1,1], y=[5,5,4]; it is 19). The
fourth was `3·12−(−1)·3` with its double negative, written as 45 (it is 39).
The `41/14=41/14` restatement was the f-string writing the unreduced quotient
and the reduced value even when they agree.

The names were also not the question's names. The question states `t` and
`y`; the trace summed `a₁` and `a₂`, so the model had to know that the second
design column is `t` before it could add anything.

## Decision

**One operation per `=`, named after the question.** A draw now reads:

```
eval: n=3, Σt=−1−2+5=2
eval: Σt²=(−1)²+(−2)²+5²=1+4+25=30
eval: Σy=−3+3+3=3
eval: Σty=(−1)·(−3)+(−2)·3+5·3=3−6+15=12
rw: 3β₀+2β₁=3
rw: 2β₀+30β₁=12
eval: \det=3·30−2·2=90−4=86
eval: β₀=(30·3−2·12)/86=(90−24)/86=66/86=33/43
eval: β₁=(3·12−2·3)/86=(36−6)/86=30/86=15/43
```

`_column_sums` builds each statistic through `sum_chain` (substituted terms,
evaluated terms, total). `_cramer_chain` writes the products, the signed
difference, the unreduced quotient and the reduced value through `eq_chain`,
which drops the last link when nothing reduces. The intercept lane (both
builders use rows `[1, t]`) names the statistics `n`, `Σt`, `Σt²`, `Σy`,
`Σty`; a design whose first column is not the intercept keeps the `Σa` names
with the same chains, and the gate test drives that branch directly.

**83.7 cites its given total.** Its question states `T=Σy`, so `_ols_check`
marks the check `y_sum_given` and the trace writes `eval: Σy=T=8`. The
stage's separate `sum` op still recomputes T after, which is the sufficient-
statistic lesson the stage was written for; the two lines no longer duplicate
the same four-term sum.

**No instance change.** The rewrite costs about 100 tokens; at 1,500 draws
83.2 measures 456 and 83.7 460 against the 512 ceiling, with the 3-row
design and the 0..3 grid untouched. Over 1,000 draws 83.2 has 682 distinct
answers with `no_unique_solution` modal at 28% (the reject lane's 0.3 share)
and 83.7 has 623 with a modal share under 1%.

**The link reader is shared.** `tests/generators/trace_links.py` holds the
one-operation-per-link evaluator that the 83.1 gate had inline; the 83.1 and
83.2 gates import it, so the two cannot drift.

## Alternatives considered

- **Keep `Σa₁`, `Σa₂` names and only split the chains.** Rejected: the
  question never says `a₂`, so the model would still map `t` to `a₂` in its
  head before the first product. Naming the statistics after the question's
  symbols removes a hidden step at no token cost.
- **A separate line per product in `Σty`.** Rejected: the term list of
  evaluated products is the same shape the 83.1 moment chains and the 0-2
  arithmetic stages use; one line per product would spend about 30 tokens
  for a step those stages already taught.
- **Drop the `sum` op from 83.7 now that Σy is cited.** Rejected: the answer-
  bind oracle requires the sum anchor, and recomputing T is the stage's
  point. Citing T inside the OLS block and verifying it after is the honest
  order.

## Consequences

- 83.2's trace shape changes under a run parked on it; the plateau progress
  does not carry over. The run restarts from the newest `step_N.pt`.
- Gate: `tests/generators/test_stage83_2_least_squares.py` reads every chain
  of 400 draws of 83.2 and 300 of 83.7 back as exact Fractions against
  statistics recomputed from the certificate's design, checks both normal
  equations against them, requires every product in `Σty` and every square in
  `Σt²` to be written, requires the rank-deficient lane to stop at the gate,
  and pins the 83.7 `T=` citation to the question.
- `test_steps_c4.py`'s regex on the last link still holds.
