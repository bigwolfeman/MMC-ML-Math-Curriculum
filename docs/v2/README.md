# Olympiad-AI V2 specification

Status: specified, implementation not started

Date: 2026-09-05

Owner: the maintainer

## Purpose

V2 teaches reusable atomic mathematical actions to a language model. The main
training path starts from the existing Olympiad-AI checkpoint and retrains it
on a corrected, expanded curriculum. A second consumer uses the mathematical
actions in an executable RL environment. Formal proofs use Lean for validity.
Computational lessons retain compact symbolic traces and exact checking.

The specification covers the complete target design. It does not claim that
V2 generators, a Lean service, a checkpoint importer, or evaluation runners
already exist. This task writes documents. It does not launch training or
change V1 generators.

## Binding decisions

| ID | Requirement |
|---|---|
| R01 | One visible question setup determines one trace shape and one canonical target serialization. No hidden choice of method, order, notation, or proof path enters supervised training. |
| R02 | Preserve the learned state of the existing checkpoint. Start a new V2 training run with explicit reset policies and immutable source provenance. |
| R03 | Keep pretraining focused on execution of specified operations and procedures. Method selection and stochastic search belong to RL. |
| R04 | Teach flexibility across distinct explicit setups, expression structures, domains, scopes, and compositions. Do not create target ambiguity within a setup. |
| R05 | Formal proof success means a checked proof of the fixed statement. Numerical success means a checked answer under a declared answer type. |
| R06 | Lean owns formal proof semantics. Exact computation owns computational results. A computation used in Lean needs Lean-checked evidence. |
| R07 | The model proposes an action or result. The environment owns acceptance, proof state, and verification output. |
| R08 | Preserve the seed architecture and tokenizer identity initially. Expand token coverage only through an explicit, checked migration. |
| R09 | Reject invalid, inconsistent, overlength, or unrepresentable training records. Never silently truncate an answer or substitute a successful default. |
| R10 | Use Hydra and online W&B for ML runs. Record the full resolved configuration, model defaults, data versions, and checkpoint lineage. |
| R11 | Preserve V1 artifacts. Version V2 datasets, vocabulary maps, manifests, and run outputs separately. |
| R12 | Promotion requires free-running execution, semantic validity, unseen composition, and retention results. Low loss or sharp logits alone is insufficient. |
| R13 | Natural-language-heavy training remains a separate curriculum and run. Public datasets guide permitted training archetypes; locked evaluation problems never seed generators. |
| R14 | Use bf16 where appropriate. Gradient accumulation and activation checkpointing remain disabled. Respect the workstation power constraint. |

R01 is the maintainer's explicit correction to the preceding review. Its motivation is
sharp target logits. The specification preserves it without treating logit
sharpness as evidence of mathematical correctness. The earlier recommendation
to introduce multiple target paths for an identical setup is superseded.

## Architecture

```
mathematical setup
|-- typed facts, domains, assumptions, requested operation and order
|-- canonical target program
|   |-- exact computational transitions
|   `-- Lean proof transitions
|-- supervised view
|   |-- compact symbolic computation
|   `-- restricted Lean proof
`-- RL view
    |-- fixed mathematical task and environment-owned state
    |-- policy proposals, checked transitions and explicit failures
    `-- outcome reward and budgeted search
```

The same checked mathematical content serves both consumers. Their policies
differ. Supervised targets are canonical. RL may find a different permitted
proof of the same theorem. The RL verifier does not compare that proof with a
reference script. RL-generated alternatives never enter supervised training
without the canonicalization process in the data contract.

## Document map

| Document | Owns |
|---|---|
| [Data contract](01-data-contract.md) | Setup identity, determinism, schemas, rendering, certification, data provenance and split rules |
| [Mathematical actions](02-mathematical-actions.md) | States, actions, preconditions, scopes, exact computation, Lean boundary and proof completion |
| [Curriculum](03-curriculum.md) | Skill coverage, lesson construction, compositions, domain migration and proof balance |
| [Checkpoint retraining](04-checkpoint-retraining.md) | Source import, optimizer resets, tokenizer compatibility, schedule, losses, resources and tracking |
| [RL environment](05-rl-environment.md) | Session API, state branching, policy integration, observations, rewards and execution budgets |
| [Evaluation and acceptance](06-evaluation-and-acceptance.md) | Metric definitions, gate IDs, sample counts, thresholds, negative cases and release evidence |
| [Implementation and migration](07-implementation-and-migration.md) | Repository integration, work packages, dependency order, deliverables and rollout |
| [Examples](08-examples.md) | Worked setups and canonical mathematical targets, including rejection examples |
| [Evidence and decisions](09-evidence-and-decisions.md) | Current source boundaries, alternatives, external sources and unresolved launch bindings |
| [Pilot lessons](10-pilot-lessons.md) | Fixed parameter spaces, branch mixtures and canonical procedures for the sixteen pilot lessons |
| [Specification profile](spec-profile.yaml) | Proposed numerical defaults and machine-readable bindings for this design |
| [Retraining experiment](../experiments/planned/2026-09-05-v2-checkpoint-retraining.md) | Predictions and the controlled protocol to run after implementation |

Read in this order. The profile records design values. It is not a runnable
Hydra training config and no existing runner accepts all its keys. Work
package P05 creates the real Hydra groups and validates their equivalence to
this specification before any run.

## Completion boundary

A complete V2 release includes all declared in-scope curriculum families,
reproducible source import, canonical data generation, executable formal and
computational checks, training, and the RL adapter. Early work packages can
pass their own gates without earning a full V2 release label.

The initial finite release covers the existing atom inventory through the
migration register. Unknown or unsupported atoms remain visible and block the
claimed coverage for their domain. Do not call a small pilot the full V2
curriculum. If an atom requires a larger model context, retain its specification
and mark its required execution profile explicitly.

The actual checkpoint path, checkpoint hash, exact Lean dependency revisions,
and hardware-qualified physical batch size bind at launch preparation. They
must be resolved before a launch manifest is accepted. These are required
artifact bindings, not permission to choose an arbitrary default at runtime.

## Relationship to project records

The owning decision record is [the V2 Agent Note](../../.agents/notes/proposed/architecture/2026-09-05-v2-mathematical-actions-and-proof-execution.md).
The scratchpad channel decision (thought, action, observation; Lean as a tool
behind the action channel, not the trace language) is
[the scratchpad channels note](../../.agents/notes/proposed/architecture/2026-09-05-v2-scratchpad-channels.md);
it lists the sections of this specification it amends. The dead-code removal
that precedes V2 implementation is
[the dead-code removal note](../../.agents/notes/implemented/simplification/2026-09-05-dead-code-removal.md).
The implementation specifications that followed are in [docs/specs](../specs/README.md); Spec 02 (rewritten 2026-09-25) keeps this document as the contract for the DSL channel and adds tool channels beside it; its §1.4 says how.
The maintainer's 2026-09-05 direction to add a second track, a compact curriculum run as
continued training on a pretrained small base to reach RL readiness fast, is
[the Track B note](../../.agents/notes/proposed/architecture/2026-09-05-track-b-rl-preparation-curriculum.md);
it declares which of these documents are shared between tracks and which
belong to the seed track only.
The prior qualitative sample is [retained here](../../generated_samples/v2_design_review_2026_09_05/).
Existing implementation references remain under [documentation/references](../../documentation/references/README.md).
This specification does not move or duplicate those implementation guides.
