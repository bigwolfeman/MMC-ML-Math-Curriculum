# Agent Note: Stage 80.7 shows every sum operation, and the breadth envelope stops naming its generator

Status: implemented

## Problem

Two defects in one trace, reported by the maintainer from the live d512 run
(`morph-seed-d512-repair-rerun-v2`, wandb `rlvqhmmy`) on 2026-09-04.

**80.7 would not graduate.** The stage (total expectation over a declared
partition) sat at step 13,380,000 to 13,698,400, a 318k-step plateau with
holdout accuracy between 0.36 and 0.84, while 80.4, 80.5 and 80.6 graduated
in 800 to 2,000 steps. Every logged miss was in the final sum:

```
eval: (1/16)·(9/2)=9/32; (5/16)·(−1/2)=−5/32; (5/16)·10=25/8; (5/16)·12=15/4
eval: E[X]=9/32−5/32+25/8+15/4=107/16        gold 7
eval: E[X]=3/4+5/16−5/16+3/4=7/4             gold 3/2
```

That last `=` fused a common-denominator conversion, the numerator sum and a
reduction. Measured over 2,000 draws, the sum link hid a conversion in 71% of
draws and a reduction in 26%; the products line hid a reduction in 35% of
terms. This is the same defect 77.6 had
(`2026-09-03-stage-77-6-finite-difference-lcd.md`), with the same symptom:
the products are always right and the sum is wrong.

**Every trace named its generator.** The breadth envelope opened with
`given: family=verified_measure_80_7; parts ...`. The tag is the generator's
registry name with the stage index inside it. It is metadata, not
mathematics, about 12 tokens on every trace across all 121 stages in bands
71 to 84, and a handle the model can key a whole stage's behaviour off. The
constant lines of the envelope (`route:`, `claim:`, `prove_leaf:`, `check:`,
`verified_by:`) plus that tag were 110 of 271 body tokens on 80.7.

## Decision

**One operation per `=` in the expectation sum, the products, and the weight
gate.** New trace:

```
gate: Σp_i=1/2+1/8+3/8=4/8+1/8+3/8=8/8=1
eval: (1/2)·12=12/2=6; (1/8)·8=8/8=1; (3/8)·11=33/8
eval: E[X]=6+1+33/8=48/8+8/8+33/8=89/8
```

The chain helpers moved into `trace_notation.py` so 77.6 and 80.7 render
sums from one code path: `sum_chain` (terms, terms over the LCD, unreduced
numerator sum, reduced total, consecutive duplicates collapsed),
`product_chain` (raw numerator and denominator products, then the reduced
value), `eq_chain`, `signed_sum`, `lcd_terms`, `lcd_sum`, `over`. The private
copies in `verified_goal_steps_c2.py` are deleted; `_eval_line` and
`_quotient_line` call the shared ones. `verified_goal_steps_c3.py` grows
`_prod_expr(pairs, unreduced=True)`; only `total_expectation` opts in.

**The family tag is gone from `given:`.** A stage that restates its surface
emits `given: <surface>`; a stage with `restate_surface=False` (75.2, 78.2,
79.8, 80.8, 83.8, 84.3) emits `given: P0`, because the trace grammar
(`traces/strategy.py::_REQUIRED_PREFIXES`) requires a `given:` line and `P0`
is the label the `claim:` line already gives the data record. Nothing reads
the tag: every breadth record carries `cert_payload` with `family`, and the
oracle fallbacks that parse `given: family=` run only when the payload is
missing.

**80.8's instance is keyed by trace shape.** The honest total_expectation
renderer put the three-check assembly at 516 tokens on 8 of 3,000 draws. 80.8
now rejects instances whose conditional products do not share a
denominator, so its expectation sum has no conversion link (the conversion
is 80.7's lesson). Worst case 503 over 3,000 draws, 61 distinct answers,
modal 0.105, 22% negative.

Measured after the change (`scripts/audit_token_budget.py`, 3,000 draws):

| stage | before | after |
|---|---|---|
| 80.7 | 428 | 468 |
| 80.8 | 502 | 503 |
| 77.6 | 502 | 487 |
| 78.2 | 480 | 473 |
| 83.8 | 502 | 494 |

Bands 71 to 84 at 300 draws: 0 over the ceiling.

## Alternatives considered

- **A separate `lcd:` line before the sum.** Rejected for the same reason as
  on 77.6: the label and prefix cost about 10 tokens more than folding the
  conversion into the chain, and 80.8 has no room.
- **Reduce only the products, keep the sum fused.** Rejected: both logged
  misses were in the sum, not the products.
- **Drop the `given:` line entirely on echo-free stages.** Tried first; the
  strategy-trace validator rejects a trace without `given:`, and that rule
  is deliberate (the DSL is Lean-shaped: hypotheses, goal, tactic, check).
- **Strip the other constant envelope lines too.** Not done. They name the
  oracle and the route, which is also metadata, but the validator requires a
  `route:`/`use:` and a `check:` line, and the change would touch every
  consumed stage in 71 to 84 for a token saving 80.7 does not need. Left for
  a ruling.
- **Shrink 80.8 numerically.** Rejected: the builder comment records that
  every numeric bound down to 1 was tried in July without closing the gap.
  Keying on the trace shape closes it without narrowing the numbers.
- **`f ≥ 0` for 80.8.** Fits (worst 480) but removes every negative answer
  from the stage. Rejected.

## Consequences

- 80.7's trace shape changes under a run parked on 80.7. The run's progress
  on the old shape (0.96 to 1.0 on the last three evals before the switch)
  does not carry over; the new shape must be learned from the resume point.
- Every breadth stage's first line changes. Stages behind the frontier are
  consumed; their review samples now come from the new envelope.
- Bands 58 to 62 (`verified_goal.py`) still emit `given: family=...`. They
  are far behind the frontier and untouched.
- Gates: `tests/generators/test_stage80_7_total_expectation.py` (6 tests,
  exact link evaluation), `test_question_determines_answer.py` updated for
  `given: P0`, `test_hypothesis_ledger_tables.py` reads the whole surface,
  `test_token_budget_repair.py` registers 80.7. Full `tests/generators` +
  `tests/certification`: 4,666 passed, 1 xfailed.
