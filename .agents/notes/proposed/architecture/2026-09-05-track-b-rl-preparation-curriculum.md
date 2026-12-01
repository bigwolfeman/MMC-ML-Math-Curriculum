# Agent Note: Track B, a compact curriculum that prepares a pretrained small model for RL

Status: proposed

Superseded in part (2026-09-25): the base model, trace format and stage design are replaced by
[the tool-channel trace shape note](2026-09-25-tool-channel-trace-shape.md) and the rewritten
[Spec 02](../../../../docs/specs/02-track-b-curriculum-and-rl.md). What survives is listed in Spec 02 §1.3.

Date: 2026-09-05. Owner: the maintainer. Author: Claude. Companion to
[the V2 specification](../../../../docs/v2/README.md),
[the scratchpad channels note](2026-09-05-v2-scratchpad-channels.md) and
[the dead-code removal note](../../implemented/simplification/2026-09-05-dead-code-removal.md).

## Problem

The maintainer's direction on 2026-09-05: create a second curriculum whose job is to
prepare a small model for RL. Very few pretraining stages that cover our
breadth, run as continued training on an existing pretrained model. Then put
the effort into the RL portion.

The existing curriculum is built for a seed trained from scratch. Its ~850
stages, carry masks, 512-token ceiling and one-atom-per-microstage design are
signal-to-noise engineering for a model that starts with nothing. A pretrained
1-2B base already scores well on GSM8K and MATH and already writes code. For
that model the microstages are wasted exposure, and the 512 ceiling is a
constraint that no longer exists.

The July recipe already established why RL cannot be the first phase for a
from-scratch seed ([memory: nlp-reasoning-generalization-recipe]): RL sharpens
behaviour that already fires in a rollout, GRPO needs reward variance inside a
group, and a policy that never solves a prompt gives zero-variance groups and
collapse. The pure-RL floor in the literature sits near 1.5B. Track B is that
recipe applied where it can work.

Evidence gathered on 2026-09-05 (research subagents, primary sources cited in
[the VibeThinker review](../../../../docs/v2/references/vibethinker-2026-09-05.md)
and the vlt thread `v2-scratchpad-channels`):

| Fact | Consequence |
|---|---|
| VibeThinker-1.5B post-trains Qwen2.5-Math-1.5B by teacher distillation then GRPO with an advantage weight that concentrates gradient on prompts at ~0.5 rollout accuracy. Its SFT stage elicits ability the base already has. | The elicitation loop needs a base with latent ability. That is the case for Track B and not for the seed. |
| Kimina-Prover-Distill-1.7B, on Qwen3-1.7B, reaches 72.95% pass@32 on miniF2F-test by distillation from a 72B RL teacher. No published from-scratch RL run exists at or under 2B. | A 1.7B model can hold whole-proof Lean skill. Reaching it without a teacher is unproven. Our generators are the substitute for the teacher. |
| Kimina trains an error-correction turn inside the rollout: the model reads the Lean error and revises. | This is the observation loop in the channels note. It is the load-bearing RL mechanism, not an extra. |
| STP self-play keeps generated statements at the prover's frontier of provability. Alchemy mutates Mathlib proofs symbolically for +2.5 points on miniF2F. | Generator-driven difficulty control and synthetic proof data both have published precedent. |
| Every production verifier rejects `sorry`, unlisted axioms, `native_decide` and statement mutation; a 2026 paper states RL provers exploit any verification loophole. | A06 as written is necessary. The `#print axioms` wrapper is not optional. |
| miniF2F has ~40% flawed statements; miniF2F-v2 scores in "olympiad" mode drop pipeline accuracy from ~71% to ~35%. | Lock miniF2F-v2 olympiad mode as the Lean eval. Never read v1 numbers as capability. |
| Kimina Lean Server: persistent REPL pool, header/body split so Mathlib stays loaded, LRU cache; 0.05-0.27 s per verify, ~100 verifies/s at 64 cores. | The worker pool design is known. Throughput per core is the number to budget against. |

Pipeline coupling, measured on `feature/new` at `0db7d8a`:

| Fact | Where |
|---|---|
| Special tokens are string lookups at runtime; grading is pure text; there is no on-disk tokenized shard cache and no tokenizer digest. | `core/tokens.py:286`, `answer_weighter.py:74-89`, `train_olympiad.py:2958-2960`, `training/grading.py` |
| StarCoder2 and 49,169 are CLI and YAML defaults, overridable, except `morph_seed_config.py:82` `pad_token_id=0`, `generators/ir_bridge.py:91` and `grow_seed_nlp.py:81`, which hardcode the name. | listed |
| No Hugging Face `AutoModelForCausalLM` wrapper exists anywhere. The `OlympiadModel` protocol requires `forward_with_hidden_states` and `forward_free_running`, which are professor-forcing hooks. | `models/base.py:49-174`, `training/professor_forcing.py:255,691,876` |
| The RL policy runtime is architecture-agnostic and already reads Hugging Face output objects. The adapter loads `torch` state dicts only. | `rl/policy_runtime.py:144-176,285-294`, `rl/model_adapter.py:302-337` |
| Bundles exist and can mix hundreds of generators, but member weighting is uniform; there is no per-member weight field. Graduation is bundle-level. | `runs/schema.py:394-560`, `curriculum_sampler.py:771-782`, `runs/completion.py:161-171` |
| `ShardConfig.max_seq_len=512`; `MAX_STEPS=40` is a hard ceiling in the trace DSL; RL phase `max_tokens` is mostly 512. | `shard_manager.py:136`, `core/tokens.py:65`, `trace_dsl.py:298,337`, `rl/standard_rollouts.py` |
| Qwen3-1.7B-Base fits full fine-tuning at 20.4 GB static (bf16 weights and grads, fp32 AdamW moments) with rollouts sharing the training weights. Qwen2.5-0.5B fits at 5.9 GB with room for a second copy. SmolLM3-3B does not fit. | base-model report, formula 12 bytes/param |

## Proposal

### First principles

```
a model that is a good RL subject
├── ability already fires     the base supplies language, code, arithmetic, algebra
├── the format is known       envelope, DSL thought lines, Lean blocks, observation loop
├── every action exists       one canonical trace family per atom in the inventory (R01 holds)
├── prompts sit at the edge   rollout accuracy near 0.5, so groups have reward variance
└── the verifier is airtight  typed answer comparator, kernel check, axiom policy
```

The compact curriculum supplies the middle three. The base supplies the first.
RL supplies selection and search on top of the last. This is the same
division of labour as the pretraining contract in `CLAUDE.md`: pretraining
teaches the pieces, RL chooses among them.

### Two tracks, shared substrate

| | Track A (existing) | Track B (this note) |
|---|---|---|
| Start | from-scratch seed, 8M-130M, MORPH growth to 1-4B | pretrained open base, 0.5B-1.7B |
| Curriculum | ~850 microstages, SNR-driven | 6 broad stages, breadth-driven |
| Context | 512 | 2,048-4,096 |
| Tokenizer | StarCoder2 + 17 tokens | the base's tokenizer + our tokens appended |
| Emphasis | plant ability, survive growth | reach RL readiness fast, then RL |
| Shared | generators, certification oracles, atom inventory, data contract (01), actions and Lean channel (02, channels note), RL environment (05), evaluation rules (06), dead-code refactor first |

Track A is not cancelled by this note. Track B is where the RL work happens
first, because it is the track where RL can work.

### The compact curriculum

Six stages, each a bundle over existing and new generators, mixed at declared
weights. Every record obeys R01: one canonical target per visible setup. The
stages are broad in atoms, not in trace shapes per setup.

| Stage | Content | What it buys |
|---|---|---|
| B0 format | The envelope, step tokens, the DSL verbs, `#eval` blocks, the observation loop, on easy instances across every domain | Format acquisition. Short. Graduates on samples-mode exposure plus a canonical-completion gate. |
| B1 computation breadth | Every numeric-answer atom across all 15 domains, `predict_result` mode | The arithmetic and algebra the base already half-knows, in our format, with typed answers |
| B2 symbolic proof breadth | The DSL proof bands: cases, contradiction, descent, induction, inequalities, functional equations, geometry chains | Informal proof structure as thought lines, the sketch the Lean block will follow |
| B3 Lean writing | Whole kernel-checked proofs across the Lean language register, generated from the atom families; `✓` observations | Lean as a language |
| B4 Lean loop | Partial-proof, repair and `#eval` lessons with real goal states and real errors | The write-run-read loop under teacher forcing, the mechanism Kimina relies on |
| B5 composition and language | Cross-domain compositions, heavy question paraphrase, natural-language views of the same setups | Structural transfer and the NL view. See the open ruling below. |

Each stage declares its atom coverage and, for B3 and B4, its Lean register
coverage. The competition-tier atoms are half missing today; filling them is
generator work and is the real cost of "cover our breadth". A stage may not
claim breadth it does not measure.

Mixing needs one small addition: per-member weights on a bundle, so a stage
can up-weight gap atoms and down-weight what the base already does. Uniform
member choice is what exists today.

### RL readiness is the graduation metric

A stage is done when its atoms are RL-ready, not when loss is low. For each
atom family, sample K rollouts per prompt on a frozen development set and
record the per-prompt accuracy. RL readiness for a family is the fraction of
prompts whose accuracy lies in an open interval around 0.5, initially
[0.2, 0.8]. Families entirely at 0 need more SFT. Families entirely at 1 are
done and go to replay. This is the same quantity VibeThinker's advantage
weight and its accuracy-0/1 prompt filter act on, measured before RL rather
than inside it.

### RL: where the effort goes

The environment is the one in `docs/v2/05` with the channels note applied:
the policy writes a Lean block or a DSL derivation, `<|/L|>` stops
generation, the worker pool runs the block, the observation returns, the
policy may revise. Terminal reward only. The pieces to build, in order:

1. Lean worker pool: persistent REPL processes with the Mathlib header
   preloaded, header/body split, result cache keyed by environment digest and
   block bytes, `#print axioms` wrapper rejecting `sorryAx`, unlisted axioms
   and `native_decide`, statement-mutation check against the fixed theorem.
   Built for data generation first (B3, B4), reused by RL.
2. Stop-token generation with resume, and the sub-span credit mask.
3. The typed environment phase in the rollout graph, replacing the enum
   member that has no dispatch.
4. GRPO with the difficulty weight `exp(-λ·KL(p_c‖0.5))`, the accuracy-0/1
   prompt filter at each phase start, KL to the SFT reference with periodic
   resets, the Dr.GRPO mean-only advantage flag. The July DSL-graded-RL
   design's per-line cascade stays retired.
5. Evaluation: miniF2F-v2 olympiad mode, MATH-500 and AIME as locked public
   sets; our structural composition holdouts and retention suite as the
   development sets. Pass@1 and pass@K reported with K stated.

### Base model

Recommendation: Qwen2.5-0.5B for iteration, Qwen3-1.7B-Base for the run.
Both are Apache-2.0, both use the same 151,936-token Qwen tokenizer, so the
tokenizer migration is done once. Qwen3-1.7B-Base reports GSM8K 75.4 and
MATH 43.5, above Qwen2.5-3B at half the size, and fits full fine-tuning with
rollouts sharing the training weights. Kimina-Prover-Distill-1.7B sits on the
same base and is the published upper reference for Lean at this size; it is a
comparison point, not a starting checkpoint, because it is a distilled prover
that may have traded general language for proof style. No Qwen model card
documents Lean in pretraining; treat Lean exposure as unknown.

### Infrastructure changes

| Change | Why |
|---|---|
| A Hugging Face causal-LM wrapper registered in `ModelRegistry`, or a plain teacher-forced trainer for Track B that does not require the professor-forcing hooks | No HF path exists. Recommendation: the plain trainer. It is smaller than adapting the professor-forcing loop, and Track B never uses the discriminator. |
| Tokenizer swap points: `pad_token_id` hardcode, YAML `vocab_size` pins, the two hardcoded model names, appended tokens (4 structure, 4 Lean/observation, 10 step, control) through the append-only path | Everything else resolves by string at runtime. |
| `max_seq_len` to 2,048-4,096 for Track B; `MAX_STEPS` ceiling reviewed | The 512 ceiling is a seed property. |
| Bundle member weights | Breadth stages need non-uniform mixing. |
| Lean worker pool, stop-token generation, sub-span credit, typed environment phase, difficulty-weighted GRPO | The RL portion. |
| Hydra config group `configs/track_b/` with full resolved config and W&B lineage | Standing rule. |

### Compute and the power constraint

Rollouts on the 5090 at a 450 W cap plus Lean workers on the same CPU is the
exact UPS failure mode (GPU above 530 W with two loaded CPU threads). Two
mitigations, both to measure at preflight: hold the GPU cap at 450 W and pin
the Lean pool to a fixed core count; or host the Lean pool on the x86 3070
server over the LAN, which removes the CPU load from the workstation
entirely. The DGX Spark is aarch64, where Lean 4 is cross-compiled but not
CI-tested, so it is the third choice until a build is verified there.

### Consequences for the specification documents

| Document | Change |
|---|---|
| README | Declare the two tracks and which documents are shared |
| 03 curriculum | Add the Track B stage table, RL-readiness graduation, per-member bundle weights |
| 04 checkpoint retraining | Becomes Track A only; new `12-track-b-base-model.md` owns base selection, tokenizer migration, plain trainer, memory profile |
| 05 RL environment | Add difficulty-weighted advantage, prompt filter, KL-to-reference with resets, worker pool placement |
| 06 evaluation | Add miniF2F-v2 olympiad mode and the RL-readiness metric with its interval |
| 07 implementation | Add the Track B work packages; the Lean worker pool moves ahead of P06 because B3 and B4 data need it |
| spec-profile.yaml | Track B block: base model, context, tokens, readiness interval, GRPO defaults |
| docs/experiments/planned | A new planned experiment for the B0-B1 pilot on Qwen2.5-0.5B with predictions written before the run |

## Resolution (grill session, 2026-09-05)

The maintainer confirmed the tree and ruled on every open branch; the rulings ledger is
[Spec 02 §1.3](../../../../docs/specs/02-track-b-curriculum-and-rl.md). Changes
relative to the proposal above: Qwen for everything (Qwen3-0.6B-Base to
iterate, Qwen3-1.7B-Base to run); the DSL thought channel is retired for Track B
in favour of a prose scratchpad with executed Python cells; Lean runs through
glue inside the one Python environment; answers are `\boxed{}`; no step tokens
or scratch/answer envelopes; a single IR-to-Python compiler and an executable-
program inclusion bar; about 200 parametric prose templates as the only
supervised prose; all RL tokens credited; Lean local and concurrent; two specs.
The five rulings requested at the end of this note are all answered there.

## Alternatives considered

- **Keep only Track A and reach RL through growth.** Rejected by the ruling
  and by the July finding: RL cannot plant, and the growth path reaches RL
  readiness last.
- **Start from Kimina-Prover-Distill-1.7B.** It already writes Lean. Rejected
  as the start: a distilled prover may have lost general language, and its
  training distribution is a teacher's, which is the thing R13 keeps out of
  our corpus. Kept as the upper reference and a comparison arm.
- **Start from Qwen2.5-Math-1.5B, VibeThinker's base.** Math-only, 4K
  context, weaker code. Qwen3-1.7B-Base is stronger on the same benchmarks
  with a 32K context.
- **Run the full 850-stage curriculum on the base.** Rejected. The
  microstages are SNR engineering for a from-scratch model; on a base they
  are exposure without information.
- **Distill from a large teacher.** No teacher, and the project rule keeps
  public corpora and their traces out. Generators are the teacher.
- **Symbolic mutation of Mathlib proofs (Alchemy) as a Lean breadth source.**
  Not rejected. It is generator-style synthetic data with published benefit.
  It reads Mathlib source, which is the open ruling below.

## Acceptance criteria

- A Hugging Face base loads through the Track B trainer with our tokens
  appended; the identity gate reports retained-token logits unchanged.
- The six stages exist as Hydra bundles with declared atom and register
  coverage, and coverage reports are produced per stage.
- The RL-readiness metric is computed per atom family on a frozen
  development set before any RL step, and the pilot's prediction document
  states the expected interval fraction before the run.
- The Lean worker pool checks a generated B3 corpus end to end with the
  axiom wrapper, and reports verifies per second per core on the chosen host.
- One RL pilot runs the full policy, stop token, worker, observation, credit
  mask path on the real checkpoint (G09) with the power profile recorded.

## Risks

- Breadth is generator work. The competition tier is half missing in the atom
  inventory, and Lean lessons need a language register that does not exist
  yet. The compact curriculum is only as broad as the generators behind it.
- No published evidence that a ≤2B model reaches strong Lean skill without a
  teacher. Our claim is that generators replace the teacher; the pilot has to
  show it.
- Small models blow up under RL without a KL anchor; the reference-reset
  schedule is a tuning surface, not a solved default.
- Two tracks share generators. A generator change for Track B's context
  budget must not alter Track A's frozen data; versioned dataset manifests
  are the guard.
- The UPS constraint is real. Preflight must measure GPU power with Lean
  workers running, wherever they are hosted.

## Rulings needed from the maintainer

1. Base model: Qwen2.5-0.5B for iteration and Qwen3-1.7B-Base for the run,
   or another.
2. Does the separate NL curriculum ruling still hold for Track B, where the
   base already has language, or does the NL view fold into stage B5.
3. Is Mathlib source admissible as a Lean data source (Alchemy-style
   mutation, register examples), or only generator-produced Lean.
4. Where the Lean worker pool lives: workstation under a core pin, the 3070
   server, or the Spark after a verified build.
5. Does Track A continue in parallel or pause while Track B is built.
