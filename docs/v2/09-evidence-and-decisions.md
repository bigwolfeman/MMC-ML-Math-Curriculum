# V2 evidence, decisions and launch bindings

Status: specified, implementation not started

## B01: user decisions

On 2026-09-05, the maintainer reaffirmed that each question setup must have one trace
shape to form sharp logits. He proposed retraining the same checkpoint to use
its learned priors and requested the complete V2 specification in docs.
These instructions govern this specification. The earlier review's proposal
to allow multiple supervised paths for one setup is superseded.

The main plan keeps the checkpoint and canonical symbolic instruction. It
expands explicit setups, compositions and scopes, and separates computational
success from formal proof completion. Faster convergence from learned priors
is a prediction. No V2 run has measured it.

## B02: current evidence

The read-only review used checkout `33383475bba6e434095a44a04eeef6d33acf22a5`.
It regenerated 88 examples across 22 selected stages through the actual
question spinner and formatter. It did not apply certification filtering,
tokenization or training sampling weights. The review read one full example
per selected stage and extra variants from 24.6, 25.11 and 83.2. This is
qualitative evidence, not a whole-curriculum defect percentage or a reconstruction
of two months of training data.

The sample, Hydra config and regeneration script are in
[generated_samples/v2_design_review_2026_09_05](../../generated_samples/v2_design_review_2026_09_05/).
Current fraction, polynomial and least-squares examples show meaningful
intermediates. Some proof-labelled tasks permit an easier numerical or status
answer. These observations motivate changed objectives; they do not establish
which shortcut the trained model uses.

| Inspected source | Fact relevant to V2 |
|---|---|
| [Pretraining contract](../../CLAUDE.md) | Canonical traces, method selection in RL, separate NL curriculum and token-budget constraints already govern the project. |
| [Shape audit](../../scripts/audit_trace_shape.py) | Compares mostly verb sequences, uses raw question templates and only a subset of registry enumeration. It is insufficient for D02. |
| [Trace builder](../../src/olympiad_data/generators/trace_dsl.py) | Validates structure and restricts assume/fix scope; it is not a general proof-state executor. |
| [Proof IR status](../../src/olympiad_data/ir/proof/CLAUDE.md) | Rule registry, discharge engine, validators, renderer and migrations are listed as unbuilt. |
| [Default RL rollout](../../src/olympiad_data/rl/rollout.py) | Default gates compare final answers; the action-named parser aliases the answer parser. |
| [RL phase schema](../../src/olympiad_data/rl/schema.py) and [compiler](../../src/olympiad_data/rl/compiler.py) | Typed-env enum naming does not implement its phase union and runtime path. |
| [Checkpoint loader](../../src/olympiad_data/training/professor_forcing.py) | Fresh optimizer policy retains other training state; mismatch resizing and non-strict loading need a stricter V2 import path. |
| [Repair curriculum](../../configs/curriculum/stage1_repair_rerun_2026_08_02.yaml) | Documents stale progress causing silent stage skipping and supports all-stage retention replay. |
| [Historical Hydra snapshot](../../outputs/2026-08-26/07-54-30/resolved_config.yaml) | Provides local prior launch metadata, not proof of the current intended source checkpoint. |

## B03: source checkpoint context

The historical August 26 snapshot names a MORPH d512 model with four prelude
layers, zero core/coda layers, d_ff 1408, vocabulary 49,169 and seed sequence
length 512. It used physical batch 48. Other files describe a 4:0:4 model or
compact vocabularies. Do not combine their parameters when importing weights.

Read-only file metadata in the local repair directory identified
`checkpoints/morph_seed_d512_repair_rerun_v2/final_step_12087526.pt` as its most
recently modified checkpoint, dated August 27. No tensors or embedded config
were read. That does not establish it is the current best, latest on another
machine, or intended source for V2. The September repair notes refer to later
training activity. Resolve the actual intended artifact at launch preparation,
then hash and validate it under T03.

The current `configs/train/morph_seed_512_math_v2.yaml` belongs to an earlier
versioned run. The new design uses `atomic_math_v2` identities to avoid collisions.

## B04: alternatives considered

| Choice | Decision and reason |
|---|---|
| Several supervised traces under one identical setup | Rejected by user requirement. Distinct explicit mathematical setups provide variation. |
| New random initialization as the main path | Rejected for this plan. Existing learned weights are the main initialization. A small cold control would be a separate optional speed study. |
| Keep the full bespoke proof engine | Not selected. Useful schemas remain, but Lean owns general proof validity and scope. Avoid duplicating a proof assistant. |
| Convert every arithmetic lesson into raw Lean | Not selected initially. Preserve compact computational instruction and measure Lean-format adaptation in explicit proof lessons. |
| Keep answer-only success for all tasks | Not selected. It cannot establish a proof of a supplied theorem. Retain typed numeric outcome checks for computational tasks. |
| Mandatory formal syntax for every RL planning token | Not selected. The action channel is executable; planning may use prose under the separate RL contract. |
| Resume old optimizer and graduation state for V2 | Not selected. New curriculum and loss objectives require explicit new-run state, with exact resume reserved for interruptions of that new run. |
| Mix old and repaired targets to preserve priors | Rejected for identical setups. Replay preserves mathematical capability through compatible canonical records. |

## B05: primary external sources

- [Lean tactic documentation](https://lean-lang.org/theorem_proving_in_lean4/Tactics/)
  describes proof terms, goals and alternative valid tactic sequences. These
  capabilities inform RL acceptance, not ambiguity in supervised targets.
- [Pantograph paper](https://arxiv.org/abs/2410.16429) describes machine access
  to Lean states and coupled goals. Its local compatibility and throughput
  remain unmeasured.
- [Pantograph protocol source](https://raw.githubusercontent.com/leanprover/Pantograph/dev/Pantograph/Protocol.lean)
  and [REPL reference](https://raw.githubusercontent.com/leanprover/Pantograph/dev/doc/repl.md)
  describe candidate operations. Research found a continuation-argument naming
  difference between source and prose. Pin the actual protocol and execute the
  adapter acceptance suite; do not copy a mutable branch as a dependency lock.
- [Lean axiom documentation](https://lean-lang.org/doc/api/Init/Prelude.html)
  explains `sorryAx` and the need to inspect proof dependencies. V2's allowed
  axiom set is a separate project policy.
- [DeepSeek-Prover-V2](https://arxiv.org/abs/2504.21801) combines informal
  sketches, formal subgoals and RL. It supports separating planning and checking;
  it does not determine this seed's optimal pretraining representation.
- [Show Your Work](https://arxiv.org/abs/2112.00114) reports benefits of
  intermediate computation scratchpads. The transfer and retention of this
  checkpoint still require direct measurement.
- [VibeThinker-1.5B](references/vibethinker-2026-09-05.md), reviewed
  2026-09-05. Its SFT-for-Pass@K stage is teacher distillation and does not
  apply to the seed; its MGPO advantage weighting and accuracy-0/1 prompt
  filter are candidates for E09.

## B06: decisions that bind to future artifacts

The design is complete without inventing artifact identities. P01/P02/P05/P07
must bind the following before dependent work runs:

| Binding | Resolution rule |
|---|---|
| Source checkpoint | Select the intended existing learned artifact, preserve it, hash it and pass T03. Never choose solely by `final` or mtime. |
| Backend versions | Build the candidate Lean adapter, choose one compatible dependency lock, pass real P02 tests and freeze its digest. |
| Full migration rows | Export actual generators and declared lanes, assign successors through C04/C05, and publish exact coverage. |
| Learning rate | Use the fixed pilot candidates and development selection rule. |
| Physical batch/power | Measure the selected machine under T08, without accumulation or a second training model. Freeze the actual profile. |
| Full token-budget feasibility | Verify the profile's maximum budget exceeds the declared minimum exposures and planned evaluations. If it does not, revise the plan before running. |
| Longer-context coverage | Admit only to a separately declared model/context profile. Never count unsupported long lessons as seed successes. |

These bindings are not implemented or measured by this documentation task.
The documents distinguish this from incomplete requirements, which would leave
an implementer unable to decide what acceptance means.
