# Experiment: retrain the existing checkpoint on canonical V2 mathematics

Status: planned

Date: 2026-09-05

Specification: [Olympiad-AI V2](../../v2/README.md)

## Question

Can the existing learned checkpoint acquire repaired and expanded mathematical
actions under one canonical trace per visible setup, while retaining its learned
computational skills? Can it then support the declared formal action interface?

The main initialization is the same existing checkpoint. This experiment does
not replace it with random initialization. The user expects learned priors to
make retraining faster. That speed expectation is separate from this protocol's
primary acquisition and retention claim.

## Hypothesis

The checkpoint's learned arithmetic and symbolic priors support bounded
adaptation to corrected canonical targets. Explicit setup instructions preserve
sharp operation/branch logits. Compatible all-domain replay protects retained
skills. Correct proof-success criteria improve the measured execution of proof
obligations rather than merely increasing answer-token accuracy.

## Predictions

Freeze these before any baseline or optimization run. Numerical definitions
and ceiling handling are in [V04](../../v2/06-evaluation-and-acceptance.md).

1. At least one of the three preregistered learning-rate candidates improves
   macro-average completion on the eight changed-target pilot lessons by at
   least 5 percentage points over the imported checkpoint, with the paired
   confidence interval above zero. If baseline is already at least 95%, the
   preregistered alternative is post-training completion at least 98% without
   a nonnegative post-minus-pre point estimate and a paired 95% interval lower
   bound at least -1 percentage point.
2. The selected profile reaches at least 95% valid canonical completion over
   all sixteen pilot lessons and at least 99% top-1 accuracy at labelled
   operation/branch token positions.
3. Overall retained-skill accuracy changes by no worse than -2 percentage
   points; no domain falls by more than 5 points. The overall paired interval
   lower bound exceeds -3 points.
4. The selected profile meets the same criteria at two additional fixed seeds,
   each initialized independently from the same source checkpoint.

Faster convergence than a random initialization is not an acceptance prediction
of this experiment because there is no cold control. Report token exposure and
wall time, but do not claim a causal speedup from comparison with a different
historical curriculum. If an exact comparable historical baseline exists, show
it as descriptive context. A causal warm-versus-cold speed study needs its own
preregistered matched-content control and is not a prerequisite to this main path.

## Method

### Preconditions

Complete P01-P03 for the pilot subset and P05 for initialization/training.
Pass the relevant G01-G05 checks with real backends. Freeze source checkpoint,
model/tokenizer config, dataset version, final-input collision index, split
manifests, Lean environment and loss-span mapping. W&B must initialize online.
Commit this plan, real Hydra configs and implementation before the first run.

The numerical proposal is [spec-profile.yaml](../../v2/spec-profile.yaml).
It is not currently a runnable training config. P05 creates the actual Hydra
composition and records the equivalence of its resolved values to this plan.
No training command is claimed to exist in this specification task.

### Pilot dataset

The profile names sixteen pilot lessons and eight changed-target primary
lessons. Their ranges, branch mixtures and canonical procedures are fixed in
[the pilot lesson definitions](../../v2/10-pilot-lessons.md). Each needs a typed setup family, canonical program and working checker
before admission. The selection includes arithmetic, rational reduction,
algebraic side conditions, modular inversion, least squares, expectation,
residue proofs, descent, induction, scope, witnesses, deterministic repair and
prescribed compositions. Missing formal families block the declared pilot;
they cannot be replaced by easy numeric fixtures without a new plan.

For each pilot lesson, freeze 512 development examples. Freeze at least 512
retention examples per represented domain across all currently learned domains.
Use separate training and development task/source groups. Include positive,
negative and boundary branches with declared strata. Development examples do
not enter replay. Freeze a distinct locked suite for the later full release.

Train on a 70/30 target-token mixture of pilot-focus and compatible all-domain
retention records. Sample focus lessons uniformly by their target-token quota.
Within a lesson, use its frozen branch distribution. The identical ordered
training stream is used for all rate candidates at the selection seed.
All targets obey the same canonical setup contract; conflicting V1 targets are
not eligible retention records.

### Baseline and candidate runs

1. Run the source and imported step-zero models through the fixed baseline.
   Record tensor/logit agreement, free-running outcomes and token-role metrics.
2. Independently initialize three candidates from the same source, with fresh
   AdamW and new counters. Use learning rates 3e-5, 1e-4 and 3e-4. Each candidate
   receives 2,000,000 loss-bearing target tokens, with the same ordering and seed.
3. Evaluate at baseline and at each 500,000-target-token checkpoint. Candidate
   selection uses its final-budget result, not the best of many checkpoints.
4. Select the lowest learning rate satisfying all primary acquisition and
   retention criteria. If none qualifies, the experiment fails and no full run
   starts. Do not select a candidate using locked evaluation.
5. Repeat the selected rate at seeds 20260906 and 20260907, from the original
   source, for the same budget. Each must satisfy the declared criteria.

The maximum candidate budget is 6,000,000 target tokens. Confirmation adds
4,000,000, for 10,000,000 total optimized target tokens. Baseline/evaluation
compute is additional and reported separately. One training model uses the GPU
at a time. The source checkpoint never changes.

### Full retraining and handoff

Only after pilot success and complete P04 release admission, start the full
curriculum from the original source with the selected profile. Reset all V2
mastery counters. The provisional cap is 12 billion target tokens, with per-lesson
minimum exposure and new graduation evaluations. Freeze its feasibility against
the actual migration register before launch. Exhausting the cap is not graduation.

Select the full release checkpoint using development criteria, freeze it, then
run G08 locked evaluation. Run the actual model/environment loop for G09 and
formal trust/recovery checks for G10. RL learning/search and later language/growth
retention have separate planned protocols before their optimization begins.
Pilot success alone is not full-release success.

## Analysis

Use paired outcomes relative to step zero. Report counts, macro/micro rates,
per-domain retention, canonical versus semantic failures, first-error positions,
operation-token confidence/margin/entropy, actual tokens and wall time. Apply the
fixed bootstrap and Wilson intervals from the acceptance specification.

Separate parser failures, incorrect mathematical transitions, scope failures,
formal checker rejection, context overflow and infrastructure faults. Infrastructure
errors invalidate affected measurements until rerun under the same frozen protocol;
they do not silently reduce the denominator. All result tables include the
registered lesson set, not only successful or available families.

## Artifacts

Store small tracked manifests, per-example results, tables and frozen configs
under `docs/experiments/results/2026-09-05-v2-checkpoint-retraining/`. Store large
model/tensor artifacts under `ignored/experiment-artifacts/` with tracked hashes,
relative pointers and W&B artifact references. Each run has independent source
lineage and the full resolved config, including model-constructor defaults.

Do not create result values before running. After execution, add Results,
Verdict and Updated hypothesis, then move this plan to `successes/` if its
predictions held or `failures/` otherwise. An inconclusive outcome is a method
failure and requires a revised planned experiment. This file currently records
predictions only; no baseline, pilot or full retraining has run.
