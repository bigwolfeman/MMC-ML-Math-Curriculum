# V2 evaluation and acceptance

Status: specified, no V2 acceptance gate has run

## V01: measurement rules

Use actual model generation for capability claims. Teacher-forced measurements
and checker tests answer different questions and are reported separately.
A data gate must examine the same formatted/tokenized examples the trainer
consumes. An RL gate must execute the actual policy-to-parser-to-worker-to-reward
path. A manually supplied action is useful adapter validation but is not the
model integration gate.

All counts below are proposed acceptance requirements. They are not results.
Changing a threshold after seeing locked results requires a new experiment and
split version. Store numerator, denominator, per-example outcomes and config
hashes. Aggregate rates by atom/domain and macro-average those groups alongside
micro-averages. A common easy family must not hide a missing hard one.

## V02: metrics

| Metric | Exact meaning |
|---|---|
| Input-target collision rate | Fraction of repeated final input keys with more than one target-token sequence; release requirement is zero. |
| Setup replay consistency | Identical frozen setups reproduce identical program, shape and target bytes under nuisance changes. |
| Canonical trace accuracy | Free-running output has the prescribed action structure, values and canonical serialization for the supervised setup. |
| Semantic transition accuracy | Correct accepted proposed transitions divided by all requested transitions; invalid syntax and wrong results count as failures. |
| First-error position | First incorrect action/value/scope reference in a free-running trace; use a distinct no-error category. |
| Numeric completion | Correct typed final answer divided by all attempted numeric problems, including parse failures. |
| Formal completion | A06-accepted fixed-theorem proofs divided by all attempted formal tasks, with infrastructure errors separately reported. |
| Structural target margin | Target logit minus largest non-target logit at labelled operation/branch positions, under teacher forcing. |
| Structural entropy | Full-vocabulary softmax entropy in nats at those positions; exclude padding and report punctuation separately. |
| Target confidence | Target-token probability and correctness, binned by role and confidence. Sharp wrong predictions remain errors. |
| Retention change | Paired post-training minus baseline correctness on the fixed retained-skill suite, by domain and overall. |
| Structural transfer | Success on disjoint composition families under explicit prescribed setups. It does not measure unprompted selection. |
| RL selection/search | Completion under the fixed episode/search budget without the pretraining method directive. |

Multi-token operation names receive both per-token metrics and a full-operation
sequence log probability. Mark token roles from renderer spans, not guessed
string positions. Report teacher-forced and generated-prefix statistics
separately. Do not combine their entropy values into one number.

For rate differences, resample paired pre/post outcomes within each fixed lesson
stratum, then compute the equal-weight mean of lesson accuracies. Use 10,000
bootstrap resamples and the fixed seed. Retention uses domain strata and an
equal-weight domain mean. Keep stratum labels fixed. Also report raw counts.
For per-family rates, report Wilson 95% intervals. These intervals describe the
sampled distribution, not all mathematics or all possible generator instances.

## V03: acceptance gates

| Gate | Required evidence and pass condition |
|---|---|
| G01 inventory and identity | Complete registry/lane/migration register; no unclassified reachable lane; task, setup and split identities exclude hidden outputs. |
| G02 deterministic data | For every release lesson: 128 frozen setups, each replayed under 8 nuisance seeds across at least 2 fresh processes and worker/cache paths. Zero program/target differences. Cross-family final-input collision index has zero conflicts over admitted data. |
| G03 mathematical admission | Every released record passes its action and terminal checker. Each action family has valid, invalid and boundary fixtures. Injected wrong value, missing premise and wrong-scope changes are rejected where relevant. Zero known invalid admitted rows. |
| G04 source import | Exact tensor/buffer identity and tokenizer mapping pass T03; actual forward/generation comparison is recorded; new-run progress resets; source file remains unchanged. |
| G05 formatting and training wiring | Actual tokenization preserves all targets and masks; no accepted row exceeds context; a real optimizer update changes intended parameters; exact resume reproduces the declared next data and scheduler state. |
| G06 pilot acquisition and retention | The controlled pilot meets the quantitative criteria below. Candidate selection uses development data only. |
| G07 per-lesson graduation | Three disjoint development evaluations of 128 examples each have 128/128 valid canonical completions. Changed/new lessons also meet minimum target exposure. No timeout grants graduation. |
| G08 release capability | All in-scope lessons meet G07; locked composition and retention gates below pass; per-domain coverage is complete as declared; artifacts and full tracking exist. |
| G09 RL end-to-end | Actual selected checkpoint emits actions through the parser, real environment, successor prompts, final certificate and training credit mask. Positive and rejection/recovery flows are observed. |
| G10 formal trust and recovery | All adversarial trust, scope, coupled-goal, snapshot and crash scenarios below behave as specified. |
| G11 search measurement | Real workload reports fixed-budget success and latency against trajectory and automation-only baselines. No unsupported learned-value claims. |
| G12 language/growth retention | Separate frozen language/growth experiment preserves the declared math tolerance and reports language quality. Formal/canonical success alone cannot satisfy it. |

G02 is finite evidence plus a pure-function design review, not a mathematical
proof of determinism over an infinite input domain. Mutation controls must
show that the detector catches an injected hidden method switch even when
both outputs are mathematically valid and have the same verb sequence.

## V04: numerical thresholds

The [profile](spec-profile.yaml) is the numerical source of truth.

The pilot freezes 512 development examples for each of its 16 lessons. The
primary endpoint is the paired macro-average canonical/semantic completion
rate on the eight designated changed-target lessons. Require an improvement
of at least 5 percentage points over the imported checkpoint and a paired
95% interval lower bound greater than zero. If baseline is already at least
95%, require at least 98% post-training instead, with the non-regression condition defined below.
The ceiling rule applies to the overall equal-weight eight-lesson baseline,
not independently to each lesson. In the ceiling case, require a post-minus-pre
point estimate at least zero and a paired 95% interval lower bound at least
-1 percentage point. These rules are fixed before the baseline runs.

On the retained-skill suite, require overall post-minus-pre accuracy no worse
than -2 percentage points and no domain point estimate worse than -5 points.
Require the overall paired 95% interval lower bound to exceed -3 points.
Use at least 512 examples per represented retention domain. Failure blocks the
full run. It does not justify silently increasing the tolerated regression.

Require at least 95% free-running valid canonical completion over all pilot
lessons at the selected profile. Structural target-token top-1 accuracy must
reach 99% on the pilot's labelled operation/branch positions; report entropy
and margins without imposing an uncalibrated entropy target. Sharp logits do
not waive the completion or retention gates.

For locked release evaluation, use at least 512 problems per declared domain
and at least 1,024 problems across unseen prescribed-composition families.
Require composition macro-average completion at least 90%, with every represented
domain at least 80%. Retention uses the same tolerances as the pilot. The scope
is the frozen release distribution, not general Olympiad-solving capability.
Longer-context profiles have separate denominators and gates.

G07 counts consecutive evaluations for that lesson, resetting its streak after
any failure. Keep evaluated task groups in an exclusion manifest so the next
window is disjoint. A lesson may not inherit a V1 streak.

G07 uses 384 disjoint examples per lesson. A small passing sample is not proof
of universal mastery. Keep the broader structural and retention suites even
when every stage has graduated. Scores from repeated evaluation of the same
items are not independent trials.

## V05: required negative and recovery scenarios

Run these through the actual checker/adapter implementations. Record commands,
exit codes and example-level results. They are implementation acceptance tests,
not tests executed by this document.

1. Hold the final prompt fixed and secretly switch a method, occurrence or
   scope. The deterministic-data gate rejects it, including same-verb traces.
2. Change a rendered arithmetic intermediate while preserving the final answer.
   Admission rejects the row. Answer-only checking cannot pass G03.
3. Cancel a zero factor, use a negative multiplier without reversing order,
   or cite a premise from a sibling scope. The correct transition rejects or
   generates the declared unmet obligation; it never asserts a false equality.
4. Submit two permitted proofs of one theorem in RL. Both can pass formal
   completion. Only the designated canonical one enters that supervised setup.
5. Attempt incompatible shared witnesses for `exists n : Nat, n = 1 and n = 2`.
   Combining separately closed-looking branches cannot complete the root.
6. Close only the focused goal while another root obligation remains. No
   terminal certificate is produced.
7. Submit direct/indirect sorry, an added axiom, an altered theorem, forbidden
   native-trust computation and an environment-changing command. Finalization
   or action admission rejects each. A valid ordinary proof still passes.
8. Append extra syntax to a valid action. The complete parser rejects it.
9. Restore a mid-proof snapshot in a fresh matching worker and finish the
   proof. Wrong task/environment or corrupt snapshot produces an explicit error.
10. Kill the worker during a request. No false success or positive credit
    appears. Recovery retains the last committed state and avoids double credit.
11. Generate many valid irrelevant steps. An unfinished task earns no terminal
    reward. A valid case split that increases goals remains usable.
12. Feed a correct proof but the wrong fixed statement or answer binding.
    Completion fails. Hidden references do not appear in public observations.
13. Import a checkpoint with reordered token IDs or an unexpected tensor shape.
    Initialization fails before optimization, without overlap-copy repair.
14. Restore V1 graduation counters into a new V2 run. The initialization-state
    gate rejects the artifact rather than skipping changed lessons.
15. Create an overlength row whose answer would be clipped by old assembly.
    It is rejected before shard admission and remains visible in coverage reports.

## V06: evidence and release rules

Write implementation and model-run predictions before running their experiments.
Use `docs/experiments/planned/`, commit the plan before a run, and file the
result with raw evidence under `docs/experiments/results/<slug>/`. Large tensors
belong under `ignored/experiment-artifacts/` with tracked hashes and pointers.
A passing software gate does not imply the research prediction held.

A failed or inconclusive research prediction goes under `failures/` with the
method limit and revised hypothesis. Do not relabel an inconclusive experiment
as success because the training process finished. Each release claim names
which of G01-G12 passed, which remain unrun, and the exact capability scope.
