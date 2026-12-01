# Step-61000 NLP Grounding RCA and Decision

Date: 2026-07-10

## Observed result

The honest fp32 free-running evaluation from question plus `<|S|>` produced:

| Holdout | Step 46000 | Step 61000 |
|---|---:|---:|
| legacy olympiad stages 2-10 | 0.710 | 0.865 |
| synthetic `wp_ir_views` | 0.000 | 0.990 |
| human-authored `gsm8k_ir` | 0.010 | 0.010 |

The first two deltas are useful results. The last delta does **not** isolate a
natural-language capacity ceiling.

## Why the current result is confounded

1. The transition blend allocated 36.0% to `wp_ir_views` and 0.5% to
   `gsm8k_ir_views`. This was **not** a 15,000-step continuation: `training.init_from`
   loaded the step-46,000 weights only, reset the counter to zero, and ran 61,000
   fresh updates. At effective batch 64 x 512, Phase A therefore consumed
   1,998,848,000 tokens: approximately 719.6M sampled synthetic-WP tokens and
   10.0M GSM-IR tokens before sampler variance. The checkpoint label `step_61000`
   is the Phase-A-local step, not global step 46,000 + 15,000.
2. A 10,000-record live sample from the native word-problem generator contained
   nine named families but only eight abstract `dag_shape_key` values. Its two
   natural surfaces per program are deterministic templates.
3. The 5,651-record GSM8K training conversion contains 3,804 abstract DAG shapes
   and relation chains up to nine steps. GSM8K therefore changes structure and
   surface simultaneously.
4. The GSM8K converter promotes any calculator operand that is not a prior result
   or numeric question span to an untyped expression literal. This can turn a
   hidden intermediate derived only in prose into an apparent input constant.
   The structural validators check fact grounding but not literal provenance.
5. A conservative diagnosis cannot distinguish language grounding from program
   OOD execution, insufficient exposure, or invalid targets using the 0.01 result.

The rough literal-provenance audit flagged 17-20% of GSM8K records as potentially
affected across splits. That number is not a measured corruption rate because it
also includes legitimate unit and lexical constants. Concrete hidden-intermediate
examples prove the validator hole; the exact prevalence requires the repaired
semantic validator and reconversion.

## Decision

Do not choose among the previous A/B/C menu.

- Do not call this a 28.5M-backbone capacity ceiling.
- Do not "convert full GSM8K" again; the full train split was already converted.
- Do not treat SVAMP plus ASDiv as sufficient natural-language breadth.
- Do not let a small counterfactual probe block corpus construction.

Run the following tracks sequentially. The diagnostic must finish before the
production continuation, and no training branches share the GPU:

### Track 1: discriminate the failure before another transition run

Evaluate step 46000 and step 61000 on the same certified records at these prompt
boundaries:

1. natural question only;
2. deterministic formal rendering only;
3. natural question plus oracle facts;
4. natural question plus facts and relations;
5. natural question plus the first proof step.

Also split evaluation into:

- surface OOD with the same semantic frame and DAG;
- DAG OOD with a controlled surface;
- semantic-frame OOD with a matched DAG;
- minimal counterfactual pairs that preserve numbers while changing the relation.

This ladder locates the earliest failed boundary: semantic extraction, program
selection, program execution, or answer emission.

### Track 2: replace template count with semantic-program breadth

Harden the IR contract before adding more data:

- every expression literal must have typed provenance;
- distinguish lexical constants, unit conversions, and explicit world constants;
- reject hidden intermediates and unannotated arithmetic;
- certify perturbation sensitivity and absence of dead facts/steps;
- keep paraphrase and counterfactual families in one split.

Build a corpus around typed semantic frames paired with arithmetic DAGs. A useful
production target is 100,000 certified parameterized seeds, six counterfactual
instances per seed, and multiple independently certified natural surfaces. Cap any
single DAG family at 2% and any semantic-frame family at 1%. The teacher renders a
known program with typed placeholders; it does not invent or solve the program.

Human benchmark sources are constituents, not the organizing principle. The
organizing unit is the frame x DAG cell: price-count, rate-time, part-whole,
comparison, transfer, percentage change, mixture, geometry, scheduling, and other
typed relations crossed with chain/fork/join program topologies.

## Training consequence

Keep step 61000 as the current production base: it improved honest legacy math and
learned the IR grammar. Resume the certified formal Olympiad progression and broad
language curriculum while the semantic-frame corpus is built; do not hold the main
Olympiad program hostage to another GSM8K-only bridge run.

The next NLP-grounding run is admitted only after:

1. literal provenance rejects the known hidden-intermediate example;
2. reconversion publishes per-reason accept/reject counts;
3. the oracle ladder is executable on both checkpoints;
4. the training inventory reports frame x DAG occupancy and repetition;
5. the Hydra config and full W&B config identify every corpus manifest and hash.

## Trace-uplift claim

The step-46000 to step-61000 improvement does not prove trace-caused reasoning
uplift because the run changed several data sources simultaneously. The causal test
remains a matched trace versus no-trace shadow from the same checkpoint, token
budget, questions, answers, packing, optimizer, schedule, and data order. One pair
is a screen; a durable claim requires replicated paired seeds on untouched
structural-OOD outcomes while legacy math and language gates remain non-inferior.

## Verification boundary

This decision is based on the completed honest checkpoint evaluation plus a live
audit of the transition config, IR converter, validators, generator family/DAG
counts, and materialized corpus metadata. No repaired validator, reconverted corpus,
oracle-ladder run, or new training run has been completed yet.

## Sequential execution update

The original verification boundary above is superseded for the IR repair and
oracle ladder by the completed work below. A new production continuation has
still not been launched.

### Literal provenance repair and reconversion

- Relation numeric leaves now carry first-class provenance through schema and
  serialization.
- Certification rejects missing bindings, forged lexical values, hidden prose
  intermediates, and operator-incompatible cues (for example, `half` cannot
  ground multiplication by `2`).
- The shared lexical/unit contract is the single source used by native
  generation, GSM8K conversion, and validation.
- GSM8K v2 accepted 3,353/7,473 rows (44.87%): 3,032 train, 168 dev, 153 test.
- All 3,353 materialized rows reloaded and passed the eight-check battery.
- The corpus contains 2,020 abstract DAG shapes. Its output hashes are recorded
  in `data/ir/gsm8k_v2/report.json`.
- IR and evaluator tests: 82 passed, 0 failed on 2026-07-10.

Calculator annotations still do not prove entity-role alignment when equal
numeric values occur in unrelated question spans. GSM8K v2 is therefore a
strict value/cue-grounded diagnostic corpus, not the final semantic-frame
training corpus.

### Paired fp32 oracle ladder

Both checkpoints ran the identical 168-record v2 dev split (80 seen-DAG, 88
unseen-DAG), with strict state-dict loads and no skipped prompts.

| Prompt boundary | Step 46000 | Step 61000 | Correct delta |
|---|---:|---:|---:|
| natural question | 1/168 (0.60%) | 2/168 (1.19%) | +1 |
| natural + oracle facts | 0/168 | 4/168 (2.38%) | +4 |
| natural + exact relations | 1/168 (0.60%) | 61/168 (36.31%) | +60 |
| natural + first compute step | 0/168 | 73/168 (43.45%) | +73 |
| formal program | 0/168 | 53/168 (31.55%) | +53 |

At step 61000, exact-relations EM was 60.0% on seen DAGs and 14.77% on
unseen DAGs. First-step EM was 67.5% versus 21.59%.

This localizes the result:

1. Phase A genuinely planted the typed program/execution interface.
2. It did not plant a useful NL-to-facts/relations compiler.
3. Program execution also has a structural-composition deficit on unseen DAGs.

The corrected Phase-A exposure makes this conclusion stronger: the flat natural
question lane followed roughly 10M sampled GSM-IR tokens, not 2.46M. More repeats
of the same small benchmark-derived corpus are not an evidence-producing next step.

### Certified stages 11-13 production inventory

The next formal band was exported through the fail-closed `curriculum_certified`
path after repairing the stage-11 geometry certification route. Export W&B run
`ps54kwi3` produced 2,040,000 accepted documents and 366,605,629 tokens across
51/51 substages, plus 510 disjoint holdout records. There were zero certification
rejects, zero failed stages, and MORPH source-role validation accepted the shard as
`reasoning_midtrain`.

The next band is a fresh 15,000-step schedule initialized weights-only from the
Phase-A step-61,000 checkpoint: 491,520,000 tokens total. Its frozen blend is 45%
new stages 11-13, 10% stages 2-10 replay, 25% FineWeb-Edu, 7% FineMath, 3%
MathPile textbooks, 5% StackExchange QA, and 5% synthetic typed-IR retention.
Every source remains below one pass over its materialized inventory.

Artifacts:

- step 61000 JSON: `outputs/ir_ladder/2026-07-10_11-06-31/metrics.json`,
  sha256 `565f66b5271d2970459b16d9d74beb851adc34baa8425bd55e7aa7a9c8ca125b`,
  W&B run `2ekojk15`.
- step 46000 JSON: `outputs/ir_ladder/2026-07-10_11-19-17/metrics.json`,
  sha256 `4e89687b25d6a9f1198e956ca894724cf1a62f4cc139abcff6778fc6b672181f`,
  W&B run `7neb5or9`.

## Stages 11-13 continuation result

The sequential production run completed all 15,000 updates in 92.79 minutes,
exit code 0. The final checkpoint is
`checkpoints/morph/transition-olympiad-band11-13-d512-v1/step_15000.pt`, sha256
`8224b337d9d138fc488a38ec5a18768f0bdfc7cf81b491ba0480fd3d95151e6b`.
W&B run `9dqv19wy` recorded final realized shares of 44.939% new band, 9.968%
legacy Olympiad, 24.992% FineWeb-Edu, 6.956% FineMath, 3.171% MathPile,
4.973% QA, and 5.001% WP-IR. No divergence, non-finite, or OOM event occurred.

### Locked fp32 free-run results

| Gate | Parent step-61k | New step-15k | Verdict |
|---|---:|---:|---|
| stages 11-13, 510 disjoint holdouts | 2/510 (0.39%) | 403/510 (79.02%) | strong acquisition |
| legacy stages 2-10, first 200 | 173/200 (86.5%) | 169/200 (84.5%) | no significant regression |
| synthetic WP-IR, first 200 | 198/200 (99.0%) | 191/200 (95.5%) | possible mild forgetting |
| GSM8K 2-shot, first 200 | 7/200 (3.5%) | 3/200 (1.5%) | no uplift |
| ARC-Challenge raw / normalized, first 200 | 19.0% / 23.5% | 21.0% / 24.0% | indistinguishable |
| ARC-Easy raw / normalized, first 200 | 37.5% / 32.0% | 35.0% / 29.0% | indistinguishable |

The current-band parent/new artifacts are W&B `p4xvwm2o` / `xl4ru0ct`.
Legacy retention is `hq1j1bb5`; WP-IR retention is `g1qqgv03`. General benchmark
parent/new runs are `j9sprouh` / `gzwcppsv`.

### Human-NL IR ladder after the continuation

| Prompt boundary | Parent step-61k | New step-15k |
|---|---:|---:|
| natural question | 2/168 (1.19%) | 1/168 (0.60%) |
| natural + oracle facts | 4/168 (2.38%) | 2/168 (1.19%) |
| natural + exact relations | 61/168 (36.31%) | 10/168 (5.95%) |
| natural + first compute step | 73/168 (43.45%) | 15/168 (8.93%) |
| formal program | 53/168 (31.55%) | 12/168 (7.14%) |

This is the decisive negative result. The new band acquired its own formal
distribution while human-NL semantic compilation stayed flat and the prior
GSM8K-IR structural execution interface regressed sharply. High synthetic WP-IR
retention therefore does not imply representation-level compositional retention.
The failure is continual representation interference plus insufficient general
language/semantic pretraining, not a failure to fit new formal curriculum.

Artifacts:

- current-band new JSON sha256 `91e17e955f56f8bf3a7294c30d0c54de80e6f1e612824302c005f7fa3647fa73`;
- current-band parent JSON sha256 `e7269ebad3b9f6c8acb371ecac2f13b6b22be4d9e19dfa592cb2f75e0d6226a3`;
- legacy JSON sha256 `cd3e1c1e4c892979334c79c8b3e07e3274145d20c27504c62ffd1e7de7a612c4`;
- WP-IR JSON sha256 `f3f8d7113fb96dc54647009ed16c9d35902430c74fbd5c6a62897dbc52ddfea2`;
- IR ladder JSON `outputs/ir_ladder/2026-07-10_13-37-49/metrics.json`, sha256
  `2d039ba242957944104520a28bffd31fb30b98f355f7c4504badb0481a158a2c`,
  W&B `y19h2tvq`;
- general new/parent JSON sha256
  `ee1e074f914f61fcde52bfac14add797d958105db31cdf64bd38f7ace4825d96` /
  `2c4e5c5f03c84b5b4f52065c3a5665282693a59b37156c0116012c6f0786799b`.

Evaluator verification: `14 passed, 0 failed` for the math-eval and exact-length
general-generation tests. The optimized GSM8K batch path is token-parity tested
against single-sequence generation and rejects unequal-length padding.
