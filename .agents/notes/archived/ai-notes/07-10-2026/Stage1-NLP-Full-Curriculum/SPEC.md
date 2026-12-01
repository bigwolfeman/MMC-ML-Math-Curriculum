# MORPH d512: Stage 1 NLP Alignment and Full Olympiad Curriculum

Status: implementation specification; **not launch-ready yet**  
VLT: `olympiad-ai/stage1-nlp-full-curriculum`

## Decision

Replace the old format-only Stage 1. A fresh model will spend a target of
150M non-padding input tokens in a jointly aligned Stage 1, then
continue without resetting model or optimizer state into Stage 2.1 and the rest
of the certified Olympiad curriculum.

This is not a GSM8K fine-tune. Stage 1 establishes one joint distribution from
initialization:

```text
natural language <-> typed semantic program <-> canonical symbolic trace
                                      |
                                      +-> direct answer / ordinary assistant response
```

The old theory that an NLP parser must physically sit "before" a math circuit in
layer order is rejected as a design premise. The transformations can be
distributed across depth. The real path-dependence problem is that the previous
model learned formal math first and then saw weak, template-concentrated language
as a second distribution. Joint training from step zero removes that avoidable
barrier.

## Non-negotiable architecture choices

### 0. One nested growth family

The selected structural family is:

```text
d512 seed -> d1024 base -> d2048 cloud
        x2            x2
```

Its aligned dimensions are d_ff `1408 -> 2816 -> 5632`, heads
`4 -> 8 -> 16`, retention heads `4 -> 8 -> 16`, and channel slices
`[256,160,96] -> [512,320,192] -> [1024,640,384]`. Topology is
`4:0:4 -> 4:6:4 -> 4:8:4`; vocabulary is 49,169 and `n_ve: 0` at every rung.
All attention pooling/window parameters must be identical. This replaces the
non-nested d768 base and changes cloud d_ff from 5504 to 5632.

### 1. Full vocabulary from step zero

Use the augmented StarCoder2 vocabulary (`49,169` IDs) directly. Do not activate
`data/vocab_map/v3` for this run.

Current reality:

- `configs/morph_seed_512_math.yaml` declares `model.vocab_size: 49169`.
- `tokenizer.vocab_map: data/vocab_map/v3` replaces that at runtime with a
  13,697-token compact model.
- Existing IR and general-language pretokenized shards contain full tokenizer IDs
  as high as 49,168.

Live CPU construction of the exact d512 architecture establishes the real model
sizes:

| Runtime vocabulary | Parameters |
|---|---:|
| Compact v3, 13,697 IDs | 57,703,088 |
| Full, 49,169 IDs | 130,349,744 |
| Difference | 72,646,656 |

The difference is four vocabulary tables, not one: the tied token embedding/head
plus three value-embedding tables. Therefore the previous "130M" compact-vocab
training runs actually trained a 57.7M-parameter network. This is useful diagnosis,
but it is **not** the final seed architecture: MORPH base/cloud set `n_ve: 0`, so a
growable fresh seed must also set `n_ve: 0`. Live construction of the proposed
full-vocabulary d512, d_ff=1408, n_ve=0 seed is 54,973,613 parameters. Parameter
count is secondary to exact growth compatibility; the three trained value tables
cannot be discarded during a function-preserving transplant.

### 2. Stage 1 is token-budgeted, not accuracy-graduated

Stage 1 ends after `150,000,000` non-padding input tokens. Count
`attention_mask.sum()` across optimizer batches. Also log supervised target
tokens (`labels != -100`) separately by source lane.

Do not estimate completion from padded `batch_size * seq_len`. At the theoretical
maximum of `32 * 512`, 150M tokens is about 9,156 optimizer steps, but dynamically
padded math documents make that only a planning estimate.

The Stage 1 checkpoint is always written. Model evaluations are reported at
25M-token intervals and at the end, but a noisy early skill metric must not trap
the main Olympiad run indefinitely. Data-integrity failures are hard stops;
capability metrics are decision evidence.

### 3. The language bridge persists after Stage 1

Stage 1 cannot become a discarded preface. From Stage 2.1 onward, every batch has
a fixed top-level source allocation:

| Source | Batch mass |
|---|---:|
| Current Olympiad stage | 59.5% |
| Prior Olympiad review | 25.5% |
| Certified NL-to-semantic-program alignment | 10.0% |
| Educational language / math QA | 5.0% |

The current/review values are the existing 70/30 split applied inside the 85%
Olympiad mass. The 15% alignment/language mass is fixed and is not subject to
mastery-weight decay.

## Stage 1 token contract

| Lane | Tokens | Share | Training surface |
|---|---:|---:|---|
| All-stage formal preview | 52.5M | 35% | Formal question -> canonical trace -> answer |
| Natural semantic compiler | 27.0M | 18% | Diverse natural question -> certified typed IR trace -> answer |
| Paraphrase invariance | 12.0M | 8% | Independent surface -> identical certified program and trace |
| Counterfactual sensitivity | 12.0M | 8% | Minimal relation/value/entity change -> recomputed program and answer |
| Direct and explanation views | 9.0M | 6% | Natural question -> direct answer, or concise grounded explanation |
| Educational math / QA prose | 22.5M | 15% | Textbook and question-answer documents |
| General educational prose | 15.0M | 10% | FineWeb-Edu-like ordinary language |
| **Total** | **150.0M** | **100%** | |

All-stage formal preview sampling is hierarchical: choose a parent stage
uniformly, then a certified substage uniformly within that parent, then a
generator uniformly within that substage. A flat substage list is prohibited
because stages with many subdivisions would silently dominate Stage 1.

### Admission rule for aligned data

The current nine-family `wp_ir` corpus is a useful positive-control surface, not
the bridge corpus. Its holdout reuses the same small set of DAGs and sentence
builders. It is capped at 5% of the semantic-compiler lanes (3M Stage 1 tokens).

Every admitted aligned record must have:

1. a typed semantic frame and executable arithmetic DAG;
2. exact grounding of entities, values, units, and query target;
3. a canonical symbolic trace derived from the program, never improvised by a
   teacher;
4. at least one independently generated paraphrase;
5. at least one certified value or relation counterfactual;
6. split assignment at the base-program family level so variants cannot cross
   train/eval boundaries;
7. fail-closed certification and recorded rejection reasons.

The 3.08M-token GSM8K IR shard may be used at most once per Stage 1 epoch-equivalent
unless new certified surfaces/counterfactuals are generated. Repeating it dozens
of times would test memorization, not human-language breadth.

## Data/runtime implementation

### Named pretokenized mixture

Implement a `PretokenizedMixtureSource` over the existing MORPH shard contract:

```text
tokens.u16.bin
doc_offsets.i64.npy
doc_lens.i32.npy
meta.json
```

Each configured child has a stable name, path, weight, seed, and role. Sampling
uses deterministic alias-table selection and independent shuffled document
streams. It emits source name and role in every sample so observed token and
document proportions can be logged and asserted.

The production sampler must select the top-level source first, then perform
current/review selection only inside the Olympiad branch. Do not overload the
existing single `nlp_weight` scalar; it cannot express or audit this contract.

### Formal preview source

Add a bundle pseudo-stage named `bundle.stage1_joint_prior_v1`. Its real members
are every admitted substage in the final production schedule, with hierarchical
parent/substage/generator weights. The old integer Stage 1 generator may remain
for checkpoint compatibility, but it is deprecated and absent from the new run.

### Token counter and resume

Checkpoint state must include:

- global non-pad tokens;
- Stage 1 non-pad tokens;
- supervised tokens per lane;
- documents per lane;
- mixture RNG and each child-source cursor/epoch state;
- current curriculum stage and completion tracker state.

Resume must reproduce the next source choice and next document. A restart that
merely preserves the global step but changes mixture position is not an exact
resume.

## Hydra and W&B source of truth

The current `src/train_olympiad.py` argparse/YAML flattener and hand-selected
W&B config dictionary are not sufficient for this run.

Refactor the training body behind a `train(cfg: DictConfig)` entry and introduce a
Hydra entrypoint. Do not create a wrapper that shells out to the old argparse
entrypoint. Compose:

```text
configs/
  train/morph_seed_512_math_v2.yaml
  model/morph_seed_d512_full_vocab.yaml
  curriculum/stage1_joint_then_full.yaml
  data/stage1_joint_mix.yaml
  trainer/seed_bf16.yaml
  eval/nlp_math_transition.yaml
```

The existing `configs/morph_seed_512_math.yaml` remains the legacy source until
the Hydra path passes parity. At cutover, either replace it with the new Hydra
root or leave a loud deprecation error pointing to the new root; do not maintain
two writable copies of model hyperparameters.

Before `wandb.init`, materialize all factory defaults and hardcoded constructor
arguments into `cfg.runtime.resolved_model`, including quantization, channel
dimensions, retention parameters, optimizer betas, LR schedule, precision, and
kernel flags. Log `OmegaConf.to_container(cfg, resolve=True)` in full. Save the
same frozen resolved YAML beside every checkpoint.

Numerical policy:

- bf16 autocast for activations and most compute;
- fp32 optimizer state, reductions, and gradient norms where required;
- ternary QAT backbone and int6 embeddings unchanged;
- weight-tied LM head unchanged;
- one training process on the 5090, with data workers sized to saturate it.

## Production curriculum after Stage 1

The run order is:

```text
bundle.stage1_joint_prior_v1 [150M non-pad tokens]
2.1 -> 2.2 -> ... -> 10.9 -> 10.10 -> ... -> all admitted stages through 70
```

`configs/runs/morph_math.yaml`, not the model YAML, is the current schedule
surface, and it presently stops at 10.9. The replacement schedule must be Hydra
composed from independently validated stage-family fragments rather than another
monolithic copied list.

Higher parent stages should generally be bundled when their existing production
configs already evaluate the parent capability as a unit. The executed Terra
audit gives the current fail-closed schedule:

```text
2.1 ... 10.9
10.10
bundle.11.geometry_synthesis              [11.1 ... 11.19]
existing certified bundles 12 ... 19
bundle.20 without 20.7
existing certified bundles 21 ... 24
[25 ... 28 absent: no live stage configs or generators]
existing certified bundles 29 ... 62
STOP at 62 until the quarantined coverage is repaired
```

Quarantine rather than silently sample:

| Coverage | Executed admission evidence | Decision |
|---|---:|---|
| 10.10 | 16/16 problem types certified | Admit |
| 10.11 | 5/7 certified | Quarantine whole substage until complete |
| 10.12 | 0/11 certified | Quarantine |
| 10.13 | 0/12 certified | Quarantine |
| 11.16-11.19 | 49/49 certified | Admit with 11.1-11.15 |
| 20.7 | 0/200 seeded samples certified | Quarantine |
| 63-70 | 0/212 problem types certified | Quarantine all |

Stages 63-70 are not missing generators: their targeted generator suites pass
`32 passed, 0 failed`, and the broader stage-generator suite found nonempty
registry output for 639/639 live substages at parent stage >=10. Their failure is
the next contract boundary: dollar-only steps violate the current canonical
trace-shape certifier, and no certification oracle currently admits these stages.

Future bundle IDs, once certification is repaired:

```text
bundle.63.radian_geometry             [63.1 ... 63.7]
bundle.64.surface_geometry            [64.1 ... 64.13]
bundle.65.optimization_foundations    [65.1 ... 65.6]
bundle.66.convex_optimization         [66.1 ... 66.6]
bundle.67.constrained_duality         [67.1 ... 67.6]
bundle.68.discrete_optimization       [68.1 ... 68.6]
bundle.69.ml_loss_geometry            [69.1 ... 69.7]
bundle.70.sequential_optimization     [70.1 ... 70.6]
```

The schedule loader must support disabled/quarantined entries with an explicit
reason, but the active list must not include them. Stage fragments 12-57 match
the live registry; the existing 9-11 configs are stale because they omit
10.10-10.13 and 11.16-11.19. Stage 58-62 intentionally lists leaf `.2.x`
substages rather than umbrella `.2` IDs.

## Evaluation contract

At 0, 25M, 50M, 75M, 100M, 125M, and 150M Stage 1 tokens, save all generations
for fixed, versioned holdouts:

1. formal all-stage preview, seen and unseen generator seeds;
2. synthetic natural-to-IR, split by seen versus unseen DAG;
3. novel paraphrase invariance;
4. value equivariance and relation-flip sensitivity;
5. distractor rejection;
6. human NL fact extraction;
7. human NL relation/DAG recovery;
8. human NL first executable step;
9. full free-running human NL answer EM;
10. ordinary-language loss plus ARC-E/ARC-C normalized and raw scoring.

Score trace parsing, fact precision/recall, binding exact match, relation exact
match, executable predicted IR, answer-from-predicted-IR agreement, and numeric
EM. A parseable trace or `dsl_engaged=100%` is not a success metric.

During the Olympiad curriculum, run the same frozen transition suite plus
free-running legacy/current math at every parent-stage boundary. Answer-conditioned
generation is diagnostic only and must not be labeled free-running exact match.

### What this run can and cannot prove

The main run can prove that language capability and math capability coexist and
whether the compiler improves during trace training. It cannot by itself prove
that traces caused a reasoning uplift. That claim requires a sequentially run,
matched answer-only control with the same seeds, source questions, answer tokens,
and total token budget. One GPU is fine; the arms run one after the other.

## Launch gates

Hard pre-launch gates:

- all configured source paths and checksums resolve;
- every source token ID is `< 49169`;
- observed 1M-sample lane proportions are within 0.25 percentage points of config;
- formal preview parent-stage proportions are within 0.5 percentage points;
- zero uncertified aligned records in a deterministic manifest audit;
- `ShardConfig.require_certification: true` is resolved on the actual training
  path, and one intentionally invalid generator sample makes the smoke fail;
- train/eval family leakage count is zero;
- token-budget completion and exact-resume tests pass;
- Hydra resolves from a clean command with no hidden CLI hyperparameters;
- W&B offline smoke contains the complete resolved config;
- a 100-step real-data smoke runs the actual model, backward, optimizer,
  checkpoint, resume, and one free-running eval;
- measured GPU utilization/throughput is recorded and data loading does not starve
  the 5090.

The smoke is not evidence that the curriculum works. It only admits the full run.

## Explicit blockers before launch

1. The broad semantic compiler corpus with novel frames, paraphrases, and
   counterfactuals is not yet built. The current `wp_ir` corpus cannot fill that
   lane honestly.
2. The production trainer does not yet accept a named pretokenized mixture.
3. Completion tracking counts steps, not non-padding tokens.
4. The production entrypoint is not Hydra-based.
5. W&B currently logs only a handpicked config subset.
6. Certification/trace repair is required before 10.11-10.13, 20.7, or 63-70
   can enter the active schedule. The current production shard default is
   `require_certification=False`, so this must be changed and verified before
   trusting schedule coverage.

Until these are implemented and the launch gates run, this document is a spec,
not a claim that training is ready.
