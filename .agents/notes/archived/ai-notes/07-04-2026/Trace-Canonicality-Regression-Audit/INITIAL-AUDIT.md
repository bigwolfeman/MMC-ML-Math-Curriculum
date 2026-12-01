# Stage 5+ Trace Canonicality Regression Audit

Date: 2026-07-04

## Trigger

The maintainer flagged a likely bad lever: recent diversity passes may have increased
trace diversity instead of question diversity.

Correct principle:

- Questions should carry surface variety and direct mathematical family variety.
- Traces should stay canonical and low-entropy for a given semantic branch.
- Robustness to distractors comes later; current training should not rely on
  distractor identification.
- Trace text should behave like a compact math program, not varied prose.

## Evidence Commands Run

Repository state:

```text
git status --short --branch
## feature/new...origin/feature/new
```

Pre-diversity comparison worktree:

```text
git worktree add --detach /tmp/Olympiad-AI-pre-92b79fc HEAD~1
```

Baseline probe on previous commit:

```text
PYTHONPATH=/tmp/Olympiad-AI-pre-92b79fc/src \
  <repo>/.venv/bin/python <inline probe>
```

Output:

```text
wrote /tmp/canon_pre_stage5plus.json rows=524 n0=267 errors=21360
```

The old checkout has many setup/generation failures under the current probe, so
pre/post comparisons are only usable for overlapping nonzero rows.

Corrected current probe:

```text
PYTHONPATH=src .venv/bin/python <inline corrected canonicality probe>
```

Output:

```text
wrote /tmp/canon_current_stage5plus_corrected.json rows=524 ok_rows=524 errors=0
```

The corrected probe does not pass a `SubStageConfig` object into generators that
expect `problem_type`. It collapses math chunks to `$M$` to distinguish trace
prose/style entropy from legitimate algebraic/numeric branch differences.

## Key Correction

The first uncorrected metric was misleading for early algebra. It treated many
symbolic branch differences as trace entropy. After collapsing math chunks:

- Stage 5 avg `trace_templates_per_op`: `1.0`
- Stage 6 avg `trace_templates_per_op`: `1.0`
- Stage 7 avg `trace_templates_per_op`: `1.0`
- Stage 8 avg `trace_templates_per_op`: `1.0`
- Stage 9 avg `trace_templates_per_op`: `1.32`
- Stage 10 avg `trace_templates_per_op`: `1.23`
- Stage 11 avg `trace_templates_per_op`: `1.66`

This says Stage 5-11 are not obviously poisoned by trace prose entropy. They
still need question-diversity review, but the trace lever is mostly okay there.

## Confirmed Trace-Prose Risk

Corrected audit classified the worst current rows as:

```text
urgent_trace_prose: 12 rows
parents {13: 4, 15: 1, 17: 7}
```

Urgent rows:

```text
13.2 cauchy_engel_13_2
13.4 monotonic_bound_13_4
13.7 interval_splitting_13_7
13.8 prove_extremum_13_8
15.5 invariant_strategy_15_5
17.1 algebra_vs_inequality_17_1
17.2 geometry_vs_algebraization_17_2
17.3 counting_vs_recurrence_17_3
17.4 number_theory_vs_bounding_17_4
17.5 invariant_recognition_17_5
17.6 substitution_recognition_17_6
17.7 theorem_recognition_mixed_17_7
```

Stage 17 is the clearest regression. Its generator deliberately randomizes
`signals`, `reject`, `legal_transform`, and `fit` prose inside the trace. The old
forbidden-token scan removed obvious `recognize:` / `strategy=` leakage, but did
not solve trace entropy.

Representative Stage 17 trace:

```text
given: candidates={exact_solve,bound,fe_substitution,modular,coordinate,count}; true={target_solution_set,zero_square_equation}; false={target_universal_bound,nonnegative_square_target,finite_residue_problem,coordinate_data}
goal: first_move
signals: zero_square equation; exact root requested
legal_transform: (x-a)^2=0 -> x-a=0
reject: estimate_first; reason=equality_exact; requires={target_universal_bound}
choose_strategy: algebraic_solve
first_move: x-100=0
precondition_check: selected=algebraic_solve; requires={target_solution_set,zero_square_equation}
check_fit: selected=algebraic_solve; reject-invalid lane: bound has no equality extraction
```

Problem:

- The trace asks the model to learn many natural-language labels for the same
  semantic move.
- It includes distractor/reject-lane scaffolding before the model is ready for
  distractor robustness.
- `choose_strategy` and named strategy outputs are likely too semantic for the
  current trace style.

Likely file:

```text
src/olympiad_data/generators/strategy_recognition.py
```

## Moderate Trace-Branch Risk

Corrected audit classified:

```text
moderate_trace_branch: 72 rows
parents {12: 14, 13: 12, 14: 5, 15: 16, 16: 4, 20: 2, 21: 15, 23: 1, 24: 2, 30: 1}
```

These are not all equally bad. Some represent real problem-type branches. The
ones to inspect first are:

- Stage 12: route/branch labels in traces (`direct_core_transform`,
  `boundary_value_transform`, etc.).
- Stage 13: inequality signal prose and extremum/equality wording.
- Stage 15: random `signals:` prose from `_signal(rng, ...)`.
- Stage 21: random deep-geometry `legal_transform` prose in
  `synthesis_deep.py`.
- Stage 24: proof assembly `lane=` and formal/proof prose in traces.

Representative Stage 12.10 trace:

```text
recognize: algebraic cue=linear_divisor_remainder; route=direct_core_transform
branch: core branch uses the shortest legal transform; stage=12.10; evaluation_point=5
prove_leaf: remainder_value route=direct_core_transform point=5 value=258
```

Problem:

- Route names and branch prose should probably be either problem type metadata or
  canonical atoms, not varied trace text.

Representative Stage 21.12 issue:

```text
legal_transform: auxiliary construction exists and is unique in this lane
legal_transform: equality boundary tracked with explicit witness
legal_transform: degenerate boundary cases rejected before theorem
```

Problem:

- `synthesis_deep.py` randomizes the legal transform wording for the same
  operation sequence. This is trace entropy, not question diversity.

## Current Near-Term Training Risk

Training is about to reach Stage 4, then Stage 5 soon.

Near-term Stage 5-8 read:

- Stage 5-8 traces appear canonical after corrected math-collapsed audit.
- The older low question-template counts for Stage 5/6 are a separate question
  diversity concern, not trace-poison evidence.
- Stage 7/8 should still be manually sampled because strategy-language can be
  conceptually brittle even when templates are canonical.

Do not revert Stage 5-8 based on the first uncorrected metric.

## Likely Fix Direction

Do not increase trace spin.

For suspect stages:

1. Move variation into question templates and problem-type selection.
2. Canonicalize trace prose to fixed atoms per semantic branch.
3. Replace varied `signals:` prose with stable symbolic predicates.
4. Remove or postpone distractor/reject-lane traces where they train semantic
   identification rather than math execution.
5. If rejecting an invalid branch is necessary, make it a later explicit stage
   with its own canonical trace format.

## Question Diversity Framing

Use an abstract-algebra-style lens for question diversity.

For each topic, define:

- Object type: the mathematical data being acted on.
- Operation family: the allowed transformations/functions on that data.
- Identities and neutral elements: `0`, `1`, empty set, identity map,
  zero vector, unit element, degenerate theorem gate, etc.
- Boundary cases: sign changes, magnitude borders, equality cases, domain
  holes, noninvertible elements, non-coprime moduli, degenerate geometry.
- Macroscopic educational goal: compute, solve, prove, classify, construct,
  certify, reject invalid theorem use.

Question diversity should range over those axes.

Trace diversity should not range over prose phrasings. For a fixed object type,
operation family, and semantic branch, the trace should be the same compact
program. Different questions can instantiate that program with different
objects, numbers, domains, and boundary cases.

Operationally:

```text
question = varied surface over typed object + operation + target
trace    = canonical typed program for that operation/branch
answer   = evaluated/certified output
```

This gives us high dataset coverage without broadening next-token targets inside
the scratchpad.

## New Guardrail

`scripts/audit_trace_diversity.py` now flags trace control metadata with
`trace_policy_leak` warnings.

Initial conservative leak tags:

- `trace_lane_equals`
- `trace_route_equals`
- `trace_stage_equals`
- `trace_selected_equals`
- `trace_choose_strategy`
- `trace_reject_invalid_lane`
- `trace_recognition_signal`
- `trace_matched_key`

The goal is not to ban all English immediately. The goal is to catch explicit
generator/control metadata and strategy-key leakage that should not be part of
the scratchpad target.

Baseline under the stricter policy:

```text
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py \
  --stages 5-24,29-40 --samples-per-substage 20 \
  --out /tmp/stage5plus_policy_baseline

audited 524 substages, 10480 samples, 277 stages with warnings
```

Policy leak subset:

```text
72 substages with trace_policy_leaks
parents {11: 1, 12: 16, 14: 8, 16: 1, 17: 15, 18: 2, 19: 1, 22: 12, 23: 1, 24: 15}
```

Strategy-label subset:

```text
157 substages with strategy_leaks
parents {29: 10, 30: 12, 31: 15, 32: 12, 33: 12, 34: 12, 35: 13, 36: 13, 37: 12, 38: 18, 39: 16, 40: 12}
```

## Open Work

Subagent audits completed:

### Stage 5-11 Subagent Result

Stage 5-8 are safe on the specific wrong-lever concern.

Corrected artifact metrics:

```text
Stage 5 avg/max trace_templates_per_op = 1.0 / 1.0
Stage 6 avg/max trace_templates_per_op = 1.0 / 1.0
Stage 7 avg/max trace_templates_per_op = 1.0 / 1.0
Stage 8 avg/max trace_templates_per_op = 1.0 / 1.0
```

Localized cleanup candidates before/around Stage 5-8, but not urgent blockers:

- `5.10.4 parallel_perpendicular`: scratchpad renders `parallel`,
  `perpendicular`, `neither`.
- `6.4.2`, `6.4.3`: scratchpad renders `root =`, `quotient =`,
  `remainder =`, `next =`.
- `6.22.2`: scratchpad renders `least significant figures = ...` and
  `least decimal places = ...`.
- Stage 8 sometimes uses `\text{answer}=\text{yes/no}` or
  `\text{no solution}` style outcomes.

Geometry is the first near-term real issue:

- Stage 9 contains prose fragments in rendered trace content, including
  `given:`, `goal:`, `use:`, `fact:`, and occasional reject text.
- Stage 10 contains rendered theorem prose such as
  `fact: angle subtending a diameter is 90°` and
  `$line is tangent at one point$`.
- Stage 11 has broader synthesis prose; `11.14` and `11.15` are worst.

Stage 11.14 theorem recognition is especially risky:

```text
given: recognition_signal(ceva_concurrency)
fact: matched_key=ceva_concurrency
solve: theorem=ceva_concurrency
```

This trains explicit theorem-key lookup rather than a compact math trace.

### Stage 12-17 Subagent Result

Stage 17.1-17.7 are poisoned for the current training path.

They have one fixed operation skeleton with randomized prose lanes, reject
rationales, signal wording, and distractor metadata. They are present in:

```text
configs/runs/stage17_full.yaml
configs/runs/stage17_24_proof_bundled.yaml
```

Worst non-17 substages:

- `13.8`
- `12.10`
- `13.2`
- `15.5`
- `14.2`

Severity from corrected artifact:

```text
17.1-17.7: critical, 61-70 trace templates per one op sequence
13.8: critical, 51 trace templates per op
12.10, 13.2, 14.2, 15.5: high
16 overall: low, worst 16.8 at 9 templates/op
17.8-17.15: lower than 17.1-17.7, but still review reject lanes
```

Responsible surfaces:

- `src/olympiad_data/generators/strategy_recognition.py`
- `src/olympiad_data/generators/algebra/olympiad_expansion.py`
- `src/olympiad_data/generators/algebra/inequality_strategy.py`
- `src/olympiad_data/generators/algebra/functional_equation_strategy.py`
- `src/olympiad_data/generators/combinatorics/strategy.py`

### Stage 18-24 and 29-40 Subagent Result

The maintainer's suspicion is right for Stage 21, partly right for Stage 24, and mostly
not right for Stages 29-40.

High:

- Stage 21.1-21.15, worst `21.12` and `21.14`.
- Cause: `synthesis_deep.py` randomizes `legal_transform` prose via `_req()`
  and similar assembly gates.

Medium-high:

- Stage 24.1-24.15.
- Cause: mostly `lane=core|edge|case|...` leakage, not random proof prose.

Medium:

- Stage 19.17 leaks `choose_strategy: theorem_repair` and repair lane labels.
- Stage 18.9 and 18.15 leak formalization lane labels.
- Stages 29-40 are structurally canonical but widely emit
  `recognize: strategy=...`.

Low / mostly acceptable:

- Stage 18 except 18.9/18.15.
- Stage 20 has some branch-shape variation; much of it is semantic.
- Stage 22/23 mostly canonical enough, but review lane/reject wording.

## Final Triage

### Immediate Training Risk

Not Stage 5-8.

Stage 5-8 need normal question-diversity and small scratchpad-cleanup review, but
the current evidence does not show the recent bad lever poisoned them.

First real deadline:

- Before Stage 9 geometry.

First critical later deadline:

- Before Stage 17 strategy recognition.

### Priority Fix Order

1. Stage 9-11 geometry prose/theorem-label cleanup before training reaches
   geometry.
2. Stage 17.1-17.7 canonicalization before any Stage 17 run.
3. Stage 13.8, 12.10, 13.2, 15.5, 14.2.
4. Stage 21.1-21.15 `_req()` and assembly-gate canonicalization.
5. Stage 24 `lane=` leakage.
6. Global `recognize: strategy=...` policy for 29-40 and Stage 30.
7. Stage 18.9/18.15 and Stage 19.17 label cleanup.
8. Medium Stage 12/13/15 sweep.

### Policy Decision Needed

We need a project-wide trace-style rule:

- No randomized prose in trace content.
- No strategy names in trace content unless the substage explicitly teaches that
  label as the answer.
- No `lane=...`, `route=...`, or `stage=...` control metadata in trace content.
- Reject/distractor traces only in explicit later rejection/repair stages.
- Stable DSL atoms are okay when they represent mathematical state, not
  generator bookkeeping.

This note now includes the three subagent read-only audits plus the
main-orchestrator corrected artifact analysis.
