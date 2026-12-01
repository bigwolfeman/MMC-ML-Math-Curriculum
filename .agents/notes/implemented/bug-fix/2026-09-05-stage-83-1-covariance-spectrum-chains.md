# Agent Note: 83.1 and 83.8 show every covariance and eigenvalue operation

Status: implemented

## Problem

After the trace-metadata sweep shipped (2026-09-05, `affc607`), the live d512
run graduated 82.1 through 82.8 in about 2,000 steps each and then sat on
83.1 at a holdout of 0.48 to 0.80. The maintainer: "It is learning slow." The logged
miss was the last derivation line:

```
eval: λ=(8±8/3)/2=16/3,8/3        gold
eval: λ=(8±8/3)/2=8/3,32/3        model
```

That one `=` was four operations: write 8 as 24/3, add and subtract 8/3,
halve both, emit the pair. The model produced 8+8/3 with the halving lost.
Measured over 2,000 draws, the trace and the root sat on different
denominators in 26% of draws, and the σ₁₂, \detΣ and D lines each fused two
or three operations in 30 to 34% of draws:

```
eval: σ₁₂=4·2/3+(−4)·1/3−0=4/3     two products, a sum, hidden 2/3=1/3+1/3
eval: \detΣ=4·4−4/3²=128/9          square, convert 16 to 144/9, subtract
eval: D=8²−4·128/9=64/9             square, product, convert, subtract
```

Same defect as 77.6 (`2026-09-03-stage-77-6-finite-difference-lcd.md`) and
80.7 (`2026-09-04-stage-80-7-total-expectation-and-family-tag.md`). The
instance was never the problem: support scale 1 to 6, probabilities in
twenty-fourths at most, 119 instances, worst case 434 tokens.

## Decision

**One operation per `=` in both renderers** (`verified_goal_steps_c4.py`,
`_cov_matrix_psd` and `_eig_2x2_rational`; `trace_notation.py` gains
`weighted_sum_links` and `signed_over`). A zero-mean draw now reads:

```
fact: P(x,y)=P(−x,−y)=P(y,x)
eval: E[x]=E[y]=0
fact: P(xy=36)=3/16+3/16=6/16=3/8, P(xy=−36)=5/16+5/16=10/16=5/8
eval: σ₁₁=E[x²]−E[x]²=6²−0²=36−0=36
eval: σ₁₂=36·3/8+(−36)·5/8−0=108/8−180/8=−72/8=−9
eval: σ₂₂=σ₁₁=36
eval: \detΣ=36·36−(−9)²=1296−81=1215
gate: 36≥0, 36≥0, 1215≥0
eval: \operatorname{tr}M=σ₁₁+σ₂₂=36+36=72, \det M=1215
rw: λ²−72λ+1215=0
eval: D=72²−4·1215=5184−4860=324, √D=18
eval: λ=(72−18)/2,(72+18)/2=54/2,90/2=27,45
```

The two roots run side by side so the last link is the answer pair in the
payload's order. A comonotone draw computes E[x] and σ₁₁ term by term
(`12²·1/2+(−8)²·1/2−2²=144/2+64/2−4=144/2+64/2−8/2=200/2=100`) and cites
`fact: P(x≠y)=0` for σ₁₂=σ₁₁.

**Symmetries are stated, then used.** The full term-by-term trace measured
647 body tokens on a mid-size instance against a budget of about 400. Two
facts read off the atoms pay for most of the gap: `P(x,y)=P(−x,−y)` gives
E[x]=E[y]=0 in one line, and `P(x,y)=P(y,x)` gives σ₂₂=σ₁₁. Both are
checked on the law and emitted only when true, so the trace shape is fixed
by the question. Where x² is one value on the support, E[x²] is that value.

**83.8 cites its question.** Its question states P(x=y) and P(x≠y), never
the four atom probabilities, so the old trace's `1·7/8+(−1)·1/8` was pulling
numbers the question did not print. The check now carries
`agreement_given`, and the renderer writes
`fact: P(xy=9)=P(x=y)=8/9, P(xy=−9)=P(x≠y)=1/9`.

**The instance shrank, not the derivation.** Even with the symmetries the
honest chain does not fit the old grid: every one of the 62 integer-c
instances measured over 500 tokens before the last trims, and the fractional
ones were far worse. So:

- the covariance c=s²(4p−1) must be an integer (zero-mean and 83.8 lanes),
  which keeps the fraction arithmetic in the probability facts and σ₁₂ and
  makes \detΣ, D and λ integer chains;
- a−b is even on the comonotone lane, so the mean and variance are integers;
- the 83.1 law surface prints a negation pair once, `±(6,6)@3/16`, which
  saves about 22 question tokens;
- the print budgets were re-calibrated by forcing every admitted instance
  through the training formatter (12 to 40 spins each), not by random draws.

| lane | budget | instances | distinct answers | worst tokens |
|---|---|---|---|---|
| 83.8 pm-one | 54 → 30 | 68 → 22 | 17 | 496 |
| 83.1 zero-mean | 36 → 26 | 119 → 26 | 18 | 497 |
| 83.1 comonotone | 27 → 14 | 288 → 134 | 7 | 491 |

Over 2,000 random draws: 83.1 has 27 distinct answers, modal 12.3%; 83.8 has
17, modal 9.5%. `audit_token_budget.py` at 1,500 draws: 83.1 497, 83.8 496.

## Alternatives considered

- **Keep the fused lines and shrink the numbers.** Rejected: the failed link
  is fused at every instance size; the model lost the halving on 8±8/3.
- **Eigenvalues by the eigenvectors (1,1), (1,−1).** Every matrix this
  stage builds is s²I+cJ, so `Σ(1,1)=(s²+c)(1,1)` would replace the
  characteristic-polynomial route and cost about 60 fewer tokens. Rejected:
  the route through trace, determinant and discriminant is the lesson the
  op was written for, and the integer-c filter made its chains cheap.
- **Grouped probabilities re-derived from atoms on 83.8.** The first
  version did this (`P(xy=36)=1/24+1/24=2/24=1/12`). Rejected: the atoms
  are not in 83.8's question; citing P(x=y) is both grounded and shorter.
- **A separate `lcd:` line per sum.** Rejected as on 77.6 and 80.7: about 10
  tokens more than folding the conversion into the chain.
- **Widen the zero-mean grid back with a `pm-s, P(x=y)` surface.** It would
  shorten 83.1's question, but reopens D-16 (the two lanes must share one
  law template). Left alone.

## Consequences

- 83.1's trace shape changes under a run parked on it; the plateau progress
  does not carry over.
- 83.8 drops from 68 to 22 instances and the instance-space floor in
  `test_verified_goal_breadth_c134_instance_space.py` moves to 22 (83.1: 175
  to 85). This is the cost of the honest trace under the 512 ceiling; a
  larger seed lifts it.
- Gate: `tests/generators/test_stage83_1_cov_spectrum.py` evaluates every
  chain link as an exact Fraction on 400 draws of 83.1 and 300 of 83.8,
  asserts adjacent links differ, asserts each symmetry fact is true of the
  law it is stated for, pins the instance filters, and checks the answer
  distribution. `test_steps_c4.py` reads the λ pair from the last link.
