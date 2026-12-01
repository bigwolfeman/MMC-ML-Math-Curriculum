# Trace Variety Audit and Repair Plan

Date: 2026-07-03

## Purpose

Stages 2, 3, and 4 are the local gold standard for trace variety because they
were trained and refined over months. Stages 6 onward are much broader, but many
were built quickly around certification and coverage. Certification protects
truth; it does not prove distribution quality. This audit treats variety as a
first-class data-quality axis.

The goal of the next `/goal` loop is not to rename stages or add topic breadth.
The goal is to reduce repeated surfaces and repeated proof skeletons while
preserving the high-SNR trace style.

## Variety Definition

### Question Surface Variety

A stage has question-surface variety when the same mathematical family appears
through multiple compact prompts without changing the underlying task.

Good:
- Several query verbs and sentence frames.
- Multiple notation surfaces where relevant: UTF-8, ASCII, and LaTeX.
- No fixed suffix repeated across most samples.
- No overly generic labels like "exact finite case" unless the stage truly is
  about rejecting/accepting formal finite cases.

Bad:
- Every sample begins or ends the same way.
- The only changing text is a list of numbers.
- Prompt wording reveals a strategy name too explicitly.
- Question text uses long natural-language explanations that the trace cannot
  safely spin.

### Parameter and Edge-Case Variety

A stage has parameter variety when samples cover the real shape matrix of the
concept, not only random interior points.

Required edge coverage:
- `0`, `1`, `-1` where algebraically meaningful.
- Near magnitude boundaries such as `9/10`, `99/100`, `999/1000`, and analogous
  decimal/scientific-notation boundaries.
- Sign flips and zero-denominator/domain rejection where relevant.
- Degenerate but legal cases: repeated roots, zero determinant, equal cases in
  inequalities, non-coprime CRT, empty/full sets, identity elements, nullspaces,
  graph boundary sizes.
- Large-number traces where the model benefits from the full long derivation,
  not only small examples.

### Trace Variety

Trace text should not be spun like prose. Scratchpads and proof traces should
stay canonical and symbol-dense. Variety should come from:
- Different branch choices.
- Different lemma counts and dependency graphs.
- Different case split structures.
- Different algebraic normal forms.
- Different theorem preconditions and rejection reasons.
- Different numeric magnitudes and boundary behavior.

Do not vary:
- DSL marker names.
- Certification payload keys.
- Formal atom labels unless the label is semantically different.
- Step-token policy.
- Pure math scratchpad notation just for style.

### Strategy Variety

For olympiad stages, variety means more than changing numbers:
- Include first-move discrimination with plausible distractors.
- Include both success and rejection/repair cases where the concept has
  preconditions.
- Include short traces for local atoms and longer traces for staged assembly.
- Ensure later proof stages have 2-4 real lemma dependencies, not one-leaf
  "proof shape" clones.

## Baseline Recon

Verified with:

```bash
PYTHONPATH=src python - <<'PY'
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
for parent in [2,3,4,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,29,30,31,32,33,34,35,36,37,38,39,40]:
    ids = [sid for sid,cfg in SUBSTAGE_CONFIGS.items() if cfg.parent_stage == parent]
    if ids:
        print(parent, len(ids), ids[:5], '...', ids[-3:])
PY
```

Result:

| Parent Stage | Substages |
| --- | ---: |
| 2 | 60 |
| 3 | 35 |
| 4 | 35 |
| 6 | 82 |
| 7 | 7 |
| 8 | 7 |
| 9 | 9 |
| 10 | 9 |
| 11 | 15 |
| 12 | 16 |
| 13 | 16 |
| 14 | 16 |
| 15 | 18 |
| 16 | 18 |
| 17 | 15 |
| 18 | 16 |
| 19 | 18 |
| 20 | 15 |
| 21 | 15 |
| 22 | 12 |
| 23 | 12 |
| 24 | 15 |
| 29 | 10 |
| 30 | 12 |
| 31 | 15 |
| 32 | 12 |
| 33 | 12 |
| 34 | 12 |
| 35 | 13 |
| 36 | 13 |
| 37 | 12 |
| 38 | 18 |
| 39 | 16 |
| 40 | 12 |

Parent-stage sampling is not enough; the audit must sample by substage.

## Audit Metrics

For each substage, generate at least 12 deterministic samples using seeds
`0..11`, plus explicit `problem_type` variants when the generator supports
`core`, `edge`, `reject`, `large`, or named families.

Record:
- Unique raw question count.
- Unique number-normalized question count.
- Repeated prefix and suffix count.
- Unique trace-signature count after replacing numbers with `#`.
- Number magnitude histogram.
- Presence of boundary values.
- Presence of sign/zero/one cases where applicable.
- Certification/oracle status if the stage has an oracle.
- Manual notes for magic steps, repeated proof skeletons, and over-explicit
  strategy names.

Suggested warning gates:
- Fewer than 3 number-normalized question surfaces in 12 samples.
- One suffix appearing in more than 50% of samples.
- One trace signature appearing in more than 75% of samples, except for atomic
  drills where the substage is intentionally canonical.
- No boundary/degenerate sample in 12 samples when the concept has a meaningful
  boundary.
- Trace contains natural-language filler in scratchpad-like sections.

## Stage Band Ownership

| Band | Scope | Primary Risks |
| --- | --- | --- |
| Baseline | 2-4 | Define what variety looks like here; do not patch unless obvious regression is found. |
| Algebra/NT/Combinatorics | 6-8, 12-16, 20, 22-23 | Template prompts, hidden strategy leakage, weak boundary weighting, repeated proof branches. |
| Geometry/Proof/Formal | 9-11, 17-19, 21, 24, 29-30 | Sparse geometry traces, theorem-precondition clones, one-leaf assemblies, formal bridge surface repetition. |
| Post-IMO Math | 31-40 | Recent stages may be certified but shallow; likely generic prompts and repeated finite-case skeletons. |

## Repair Rules

Allowed in the first repair loop:
- Add compact question frame banks.
- Add notation spinners for question text.
- Add edge-case samplers and explicit case-family selection.
- Add real branch variants that already fit existing validators.
- Add tests that fail on generic repeated prompt surfaces.
- Add sample audit artifacts under this folder.

Not allowed without separate design review:
- Prose-spinning scratchpad traces.
- Weakening or bypassing certification.
- Adding unverified theorem families.
- Adding broad new curriculum topics before fixing distribution quality.
- Renaming strategic labels into traces where they become teacher-forcing leaks.

## Verification Gates

Minimum gate before claiming a repair pass is complete:

```bash
PYTHONPATH=src pytest -q tests/generators tests/traces tests/certification
```

When a pass only touches a narrow band, also run targeted tests for that band
and a deterministic sample audit script that writes:

```text
Ai-notes/07-03-2026/Trace-Variety-Audit/SAMPLE_AUDIT_<band>.md
```

The report must name:
- Number of substages sampled.
- Number of samples generated.
- Warnings before/after patching.
- Any generator failures.
- Tests run and exact pass/fail count.
- What was not verified.

## Subagent Protocol

Each subagent should:
- Read the RLM context if injected by the harness.
- Work only inside its assigned stage band.
- Generate multiple samples per substage, not only per parent stage.
- Patch only clear local variety defects in owned generators.
- Avoid overlapping edits with other agents.
- Write findings to this folder.
- Run focused generation/tests for touched files.
- Do not commit.

## Current State After First Pass

Reports now present:
- `subagent-baseline-2-4.md`
- `subagent-algebra-nt-combo.md`
- `subagent-stage6.md`
- `subagent-geometry-proof-formal.md`
- `subagent-stage20-22.md`
- `subagent-post-imo-31-40.md`

First-pass repairs completed:
- Baseline regression: fraction comparison prompts in `3.12` and `3.15.4`.
- Number theory surfaces: Stage 8 and Stage 16/23 prompt-frame repairs.
- Stage 6 surfaces: all low-frame warnings removed in the 12-seed audit.
- Post-IMO and formal/proof surfaces: compact frame banks and focused variety
  tests added for recent stage families.

First-pass verification:

```text
compileall on touched generator files: exit 0
focused generator suite: 72 passed, 2 warnings in 1.53s
focused certification suite: 129 passed, 2 warnings in 1.10s
full suite: 1323 passed, 6 skipped, 2 xpassed, 250 warnings in 15.18s
```

Important caveat: the background subagent runner failed for several bands in
this environment, so the final Stage 6, geometry/proof/formal, Stage 20/22, and
post-IMO reports include main-agent fallback audits. The two completed external
subagents were the baseline and algebra/NT/combinatorics passes.

Remaining high-priority deficits:
- Stage 6 no longer has low prompt-frame warnings, but still needs a semantic
  edge-family pass for canonical trace-signature clusters and literal-equation
  boundary weighting.
- Geometry/proof/formal stages need branch/precondition/lemma-graph diversity.
  Prompt spinning alone is not enough.
- Stage 20 and Stage 22 need semantic proof skeleton variation; no code repair
  was made there in this pass.
- Stages 31-40 need real semantic family expansion beyond question-frame banks.
  Current certification remains green, but trace-signature diversity is still
  shallow by the conservative metric.

## `/goal` Candidate

Objective:

> Fully audit and improve trace/problem variety for stages 6 onward, using
> stages 2-4 as the reference baseline. Use subagents by stage band. For each
> substage, sample deterministic traces, identify repeated question surfaces,
> repeated trace skeletons, and missing edge-case regimes, then apply scoped
> repairs that preserve high-SNR symbolic traces and certification. Finish with
> sample audit reports, targeted tests, and a full generator/trace/certification
> test gate.

Acceptance:
- Every stage band from 6-40 has a written audit report.
- Every touched generator has focused tests or deterministic sample evidence.
- No certification gate is bypassed.
- Trace language remains high-SNR and symbol-dense.
- The final report explicitly lists remaining weak substages instead of hiding
  them.

## Current Verified Status

Committed and pushed:

```text
ebad56e Improve trace question variety
origin/feature/new
```

Reports present:
- `subagent-baseline-2-4.md`: representative Stage 2-4 baseline audit,
  288 samples after patch, `FAIL []`; fixed fraction comparison prompts that
  could produce ungrammatical `Is A and B?` questions.
- `subagent-algebra-nt-combo.md`: stages 6-8, 12-16, 20, 22-23 sampled;
  repaired Stage 8 and Stage 16/23 number-theory question surfaces.
- `subagent-stage6.md`: Stage 6 surface audit/repair; low-frame warning list
  cleared under the 12-seed sampler.
- `subagent-geometry-proof-formal.md`: geometry/proof/formal audit; prompt
  surfaces improved where low risk, semantic trace diversity still open.
- `subagent-stage20-22.md`: Stage 20/22 audit; documents that these need
  semantic proof/branch work, not wording-only repairs.
- `subagent-post-imo-31-40.md`: 135 substages sampled, final 3,240
  default+edge generations, 0 generation failures, 0 question-surface
  warnings, 270 trace-only warnings; repaired Stage 31-40 question surfaces
  and added seeded regression tests.

First-pass repairs are mostly prompt-surface repairs. They include Stage 3
comparison prompts, Stage 6 prompt collapse, Stage 8 and Stage 16/23
number-theory surfaces, Stage 19/24/29/30 proof/formal surfaces, and Stage
31-40 recent stage prompt frames. Certification payloads and trace DSL steps
were not intentionally weakened or bypassed.

Consolidated sampler after repairs:

```text
failures 0 []
parent substages low_frames<3 low_trace<3 suffix>6
6 82 0 5 0
7 7 0 0 0
8 7 0 0 0
9 9 0 4 0
10 9 0 5 0
11 15 0 1 0
12 16 0 1 0
13 16 0 0 0
14 16 0 0 0
15 18 0 7 0
16 18 0 5 0
17 15 0 12 0
18 16 0 12 1
19 18 1 10 3
20 15 0 14 15
21 15 9 7 3
22 12 0 12 0
23 12 0 6 0
24 15 0 12 1
29 10 0 10 0
30 12 0 9 3
31 15 0 15 0
32 12 0 12 0
33 12 0 12 0
34 12 0 12 0
35 13 0 13 0
36 13 0 13 0
37 12 0 12 0
38 18 0 18 0
39 16 0 16 0
40 12 0 12 0
```

Focused venv verification completed by the agents:
- Stage 31-40 generator/oracle slice: `25 passed, 2 warnings`.
- Proof/formal Stage 19/24/29/30 slice: `66 passed, 2 warnings`.
- Stage 8/16/23 number-theory slice: `40 passed, 2 warnings`.
- Focused generator suite: `72 passed, 2 warnings`.
- Focused certification suite: `129 passed, 2 warnings`.
- `git diff --check`: pass.

Main-agent full-suite verification completed after the pushed commit:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q
```

```text
1323 passed, 6 skipped, 2 xpassed, 250 warnings in 14.90s
```

Important environment note: use `.venv/bin/python -m pytest`, not system
`/usr/bin/python`. The system Python cannot import `z3`; the project venv has
`z3` 4.16.0.

Not done:
- Stage 6 received question-surface repairs but still needs a dedicated
  semantic edge/shape/parameter pass.
- Stage 20 and Stage 21 remain the strongest question/trace variety deficits by
  the consolidated sampler.
- Stage 22 still needs semantic proof skeleton variation.
- Geometry/proof/formal stages need branch/precondition/lemma-graph diversity.
- Stages 31-40 need real semantic family expansion beyond question-frame banks.
- Trace skeleton variety remains weak across many proof/oracle-backed stages.
  Fixing that requires semantic branch lanes and verified lemma-graph variants,
  not prose-spinning scratchpads.
