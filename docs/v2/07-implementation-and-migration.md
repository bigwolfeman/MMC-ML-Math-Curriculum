# V2 implementation and migration plan

Status: specified, implementation not started

## I01: repository integration

Do not replace the existing trainers, generators or certification tree in one
rewrite. Introduce versioned contracts at their actual integration points.
The table distinguishes existing code from proposed additions.

| Existing integration point | Required V2 work |
|---|---|
| `generators/registry.py`, `curriculum/stages.py`, `configs/atoms/` | Export complete stage/generator/lane inventory and map atoms to canonical setup families. |
| `ir/schema.py`, `ir/expr.py`, `ir/executor.py`, `ir/values.py` | Reuse exact computation; add setup/program identity and trace binding without duplicating arithmetic. |
| `generators/trace_dsl.py`, `proof_verbs.py`, proof machinery/renderers | Separate canonical rendering from checked actions. Replace global nesting prohibitions with scoped lesson limits. |
| `ir/proof/` | Use existing useful schema concepts as data adapters. Do not complete a competing generic proof kernel. Lean supplies formal semantics. |
| `language/spinner.py`, `core/formatter.py`, tokenizers | Enforce final-input target consistency and faithful question semantics. Preserve token identity. |
| `certification/certifier.py`, `certification/oracles/` | Bind rendered actions and conclusions to checker evidence; replace template-only proof acceptance per migrated family. |
| `datasets/shard_manager.py`, pretokenized sealing utilities | Add content/version identities, immutable manifests, correct masks and pre-admission length rejection. |
| `training/professor_forcing.py`, `training/hydra_runtime.py`, `train_olympiad.py` | Implement distinct initialization/resume paths, strict compatibility and task-aware token loss. |
| `runs/completion.py`, curriculum/sampler modules | Reset V2 trackers, count target exposure, support proof and canonical-completion graduation and all-domain replay. |
| `rl/schema.py`, `compiler.py`, `rollout.py`, policy runtime | Implement the typed environment phase, actual state/action execution and certificate reward. |
| `training/checkpoint_io.py`, W&B/runtime configuration | Preserve atomic writes and extend full provenance and exact-resume validation. |

Paths above are relative to `src/olympiad_data/` unless already rooted or named
as top-level files. The implementation should use a small proposed
`src/olympiad_data/actions/` package for shared state/action contracts and backend
adapters, and `configs/v2/` groups for the new release. These paths do not exist
as completed V2 implementations. Each addition must justify its ownership;
a passthrough class with no contract is not a work package deliverable.

## I02: dependency graph

```
P01 inventory and setup identity
|-- P02 exact and Lean execution contracts
|   |-- P03 canonical data/renderer integration
|   |   `-- P04 full curriculum migration
|   `-- P06 RL state/action integration
`-- P05 strict checkpoint initialization and training
    `-- P07 controlled pilot, then full retraining
        |-- P08 locked release and RL evaluation
        `-- P09 separate language/growth handoff
```

P03 depends on P01 and P02. P05 can develop import mechanics alongside data
work, but cannot train until P03 admission passes. P07 uses the migrated pilot
subset first; the full run requires all declared P04 release rows. P08 needs
P06 and a selected P07 checkpoint. No dependency is satisfied by a schema-only
or parser-only smoke.

## I03: work packages

| Package | Deliverables | Exit evidence |
|---|---|---|
| P01 | Machine-readable migration register, typed setup schema, identity specifications, fixed pilot and release scope, split provenance | G01 plus fixed-input collision mutation detection |
| P02 | Exact-action backend, pinned Lean adapter, action/axiom policies, snapshots and complete terminal checking | G03 backend fixtures and G10 trust/recovery scenarios using real Lean |
| P03 | Pure canonical planner/renderer, post-spin token collision index, masks, length rejection, immutable admission/shard manifests | G02, G03 and formatting portion of G05 for pilot records |
| P04 | Every in-scope legacy lane classified and migrated; prerequisite graph; replay eligibility; larger-context obligations visible | Full register with no unclassified row and admitted evidence for every declared successor |
| P05 | Strict source importer, new-run reset state, exact resume, task-aware loss, real Hydra groups and complete W&B lineage | G04 and actual optimizer/data-resume portion of G05 |
| P06 | Typed-env schema/compiler/runtime path, parser, state driver, proof reward producer, correct policy credit masks | Adapter/scenario G09-G10; real checkpoint G09 waits for P07 |
| P07 | Preregistered source baseline, controlled pilot, selected profile, full V2 run from same source checkpoint | G06, G07 and complete immutable training artifacts |
| P08 | Frozen release checkpoint, locked capabilities, actual model RL loop, budgeted search comparisons | G08-G11 with per-domain denominators and limits |
| P09 | Separate NL/growth experiment and retained-math measurements | G12; no claim of post-growth retention until it runs |

Within a package, implement shared contracts first, then generators/adapters.
Read subtree instructions before editing. Each non-trivial design change updates
its owning Agent Note. Predictions and numerical thresholds stay in planned
experiment records until the run. Use actual failing examples or mutations for
meaningful tests; do not test only dictionary shapes or registry membership.

## I04: version and replay migration

Keep V1 data and model artifacts immutable. V2 manifests include the generator,
planner, renderer, checker, tokenizer, source config and split digests. Existing
per-stage shard epoch numbers are not sufficient semantic versioning.

Use an explicit replay eligibility register:

- Unchanged valid V1 setup/target pairs can be retained after V2 admission.
- A changed target replaces the old target for that visible setup throughout
  V2 focus and replay data.
- A different mathematical procedure or output representation can coexist
  only under a distinct explicit visible setup.
- Incorrect traces and status-only shortcuts are excluded with their owning
  migration rows retained as evidence.

A deployment switch changes a manifest reference atomically. It never overwrites
the V1 shard directory in place. Record rollback references to the previous
accepted V2 model, data manifest and environment. Rollback means returning to a
known complete set, not mixing a previous model with arbitrary current data.

## I05: documentation and operational deliverables

The implementation must add a runnable cookbook only after its commands exist.
Do not publish a speculative `train_v2` CLI as working. The cookbook will include
source binding, data build/seal, deterministic replay audit, kernel preflight,
checkpoint import, pilot, full launch, exact resume, evaluation and RL use.
Each command needs actual exit/result evidence before the runbook calls it
validated.

Before any experiment, commit its predictions, configs and source changes with
an immutable commit ID. This documentation task does not require a training
launch or an unsolicited code commit. Normal brownfield commit control applies.
A full run may not start from uncommitted generator changes or mutable latest
checkpoint aliases.

Infrastructure failure stops the affected work package explicitly. It does not
remove a domain from scope or turn a missing checker into an accepted default.
A revised scope requires a recorded decision with its lost coverage stated.

## I06: launch readiness record

The launch preparer must fill and validate a manifest with:

- source checkpoint path/hash, source model/config/tokenizer identities;
- implementation commit and clean source status;
- full dataset/split/admission manifests and replay eligibility register;
- exact Lean/mathlib/interface dependency locks and action/axiom policy hashes;
- resolved Hydra and W&B run identity, optimizer and scheduler state policy;
- selected pilot profile, full token budget and minimum exposure feasibility;
- actual hardware, batch size, power limit and resource measurements;
- passing gate artifacts, declared unrun gates and rollback references.

An unresolved field blocks launch validation. It is not a request to pause the
specification task. The facts depend on artifacts that do not exist yet and
cannot be truthfully filled with guessed hashes or machine measurements.
