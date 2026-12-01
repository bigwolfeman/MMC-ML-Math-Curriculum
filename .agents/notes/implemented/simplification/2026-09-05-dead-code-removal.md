# Agent Note: dead-code removal before the V2 refactor

Status: implemented

Date: 2026-09-05, implemented 2026-09-14 in six commits on `feature/new`.
Owner: the maintainer. Author: Claude. Supersedes the 2026-08-28
audit, now frozen at
[archived/simplification/2026-08-28-refactor-audit.md](../../archived/simplification/2026-08-28-refactor-audit.md).
Implementation contract: [Spec 01](../../../../docs/specs/01-code-cleanup.md), line-anchored.
Plan (2026-09-06): [plan](../../../../docs/specs/01-code-cleanup/plan.md), [research R1-R18](../../../../docs/specs/01-code-cleanup/research.md), gate scripts under `docs/specs/01-code-cleanup/contracts/`. The research amended the spec in fifteen places (ledger at the top of Spec 01); the one that changes this note's Step 0 table is that `src/training/optimizer_factory.py` has no importer, so the row below is void and the whole `src/training/` package is deleted in Step 2.
Evidence: [the verified inventory](2026-09-05-dead-code-inventory.md), measured
on `feature/new` at `b90a3e0`. Snapshot before any deletion: branch
`old/2026-09-05-pre-lean-refactor`, pushed to origin at the same commit.

## Problem

The 2026-08-28 audit lists the Titans engine, the experimental optimizers,
the non-teacher-forcing paths and the legacy `src/training/` framework as
dead, and prescribes deleting them. The maintainer confirmed on 2026-09-05 that it is
not a full inventory. Verifying every claim against the tree found three
kinds of gaps:

1. **Six hard import-time blockers the audit does not name.** Deleting the
   listed paths in the listed order breaks the code the audit itself calls
   core, before any training runs.
2. **Stale claims.** `docs/` is called empty but holds the live V2
   specification. `src/train_with_run_config.py` was deleted on 2026-02-02 in
   commit `32f2792`, seven months before the audit, and the project
   `CLAUDE.md` still documented it as an entrypoint. The test glob
   `tests/standalone/test_memory_*.py` matches nothing.
3. **Unlisted dead code.** `src/training/morpheus/curriculum_plugins/` (five
   files, 3,889 lines, zero importers anywhere), `src/train_curriculum.py`
   (zero importers), a root-level `test_verification_steps.py`, three root
   `verify_*.py` scripts, two stale `RUN*.sh` files, and a root
   `3-21-training.md`.

The delete list is 164 files and 62,543 lines of tracked Python under `src/`.
The core set is 326 files and 210,437 lines. A further 107 files and 33,189
lines are unclassified by either document and need a verdict before the
refactor claims completeness.

## Decision

The deletion runs as one ordered change set on `feature/new`, gated by the core
test suite and an output-equivalence harness at each step. Order is dictated by
the blockers, not by the audit's numbering. Six commits, one per step, nothing
squashed:

| Step | Commit | What it does |
|---|---|---|
| 0 | `f4c48f1` | sever the core from the delete list; nothing deleted yet |
| 0 | `a3e7a11` | fixes from an adversarial review of Step 0 |
| 1 | `abe03a1` | delete the Titans engine, its duplicate, JEPA, memory diagnostics |
| 2 | `9fb5641` | teacher forcing only; delete diffusion, morpheus, `src/training/` |
| 3 | `bdc8323` | delete root scratch scripts; archive `specs/` |
| 4 | `780fec0` | classify the unclassified; record verdicts |
| 5 | `dcf94c5` | docs follow the deletions |
| -- | `6b276f5` | stamp the step-5 hash into the spec and this table |
| -- | `37c135b` | untrack `data/olympiad_bands/`, swept in by a `git add -A` |

Pushed 2026-09-14: `feature/new` and `master` both fast-forwarded
`9f51b2b..37c135b` on origin. The 52 MB of `data/olympiad_bands/` blobs in
`bdc8323` are now permanent. Removing them would need a force-push, which
section 9.2 forbids, so that trade is closed.

The equivalence harness is the part the original proposal did not have and
needed. The test suite proves the tests still pass; it does not compare output.
`docs/specs/01-code-cleanup/contracts/equivalence.sh` re-generates 16 problems
per stage across 1,208 stages through both the raw generator and the full
`ShardManager` path, hashes every `StageConfig` and the lookback graph, and runs
a fixed forward pass of the seed checkpoint, then diffs all of it against a
baseline frozen before the first edit. It passed at every step. Its own limits
are in `docs/specs/01-code-cleanup/equivalence/README.md`, which is worth
reading before quoting it as proof of anything.

### Step 0: sever the core from the delete list

These edits make the core importable without anything on the delete list.
They are the only edits that touch core files, and they come first.

| Core file | Edit |
|---|---|
| `src/models/blueberry/blueberry_llm.py:22`, `blueberry_layers.py:21` | Move `RMSNorm` out of `titans_core/blocks/norms.py` into `src/models/norms.py` (or the existing shared layers module if one fits) and import it from there. One class, no behavior change. |
| `src/models/__init__.py:46,49` | Delete the unguarded `titanmac_wrapper` and `mulberry` imports. Do not wrap them in `try/except`; a guard would hide the removal. |
| `src/train_olympiad.py:139-140` | Delete the module-level `TitanMACConfig` and `TitanMAC` imports and every code path that uses them (the `--use-neural-memory`, `--titans-variant`, `--n-memory-layers`, `--memory-theta-lr`, `--memory-loss-weight`, `--segment-size`, `--n-memory-tokens` flags, the `memory_loss` term and its logging, the memory state hooks in evaluation). |
| `src/train_olympiad.py:3576,3617,3650,3861,4111` | Delete the lazy optimizer and spectral imports with their flags: `--lagrangian-*`, `--trust-optimizer`, `--use-deep-nested-optimizer`, `--use-cms-updates`, `--meta-warmup-steps`, `--no-nested-accuracy-signal`. |
| `src/olympiad_data/training/model_factory.py:32-34` | Delete the `titans_core` and `discriminator` imports and the `create_olympiad_model` return type that names them. |
| `src/training/optimizer_factory.py:22,27,32` | Delete the guarded `DeepNestedOptimizer`, `TrustOptimizer`, `LagrangianOptimizer` imports and the `neural_memory.memory_mlp` parameter filter. AdamW fused and `AdEMAMixB1Zero` remain. |
| `configs/olympiad_120m.yaml` | Delete `use_neural_memory`, `titans_variant`, `n_memory_layers`, `window_size`, `n_persistent`. |

Gate: `./.venv/bin/python -c "import models, train_olympiad"` succeeds with
`src/titans_core` temporarily renamed, and `pytest tests/generators tests/rl tests/vocab tests/training -q`
reports the same pass count as before the change.

### Step 1: delete the Titans engine and its duplicates

`src/titans_core/` (43 files, 16,575 lines), `src/models/titans_core/` (41
files, 14,452 lines), `src/titans_jepa/` (21 files, 8,002 lines),
`src/models/titanmac_wrapper.py`, `long-term-memory-experiment/`,
`src/training/ar/memory_health.py`, `src/benchmark_triton_attention.py`,
`src/profile_backward.py`, `diagnostics/debug_neural_memory.py`,
`scripts/memory_ablation_examples.sh`, `scripts/verify/VERIFY-MEMORY-FIX.sh`,
`scripts/verify/VERIFY-FIXES.sh`, `scripts/profile_memory.py`,
`documentation/lagrangian-optimizer.md`.

Tests that go with them: `tests/standalone/test_spectral_metrics.py` and the
six `NeuralMemory` sites in `tests/training/test_known_fix_regressions.py`.
The regression test file keeps every case that does not import
`titans_core`.

### Step 2: delete the non-teacher-forcing paths

`src/models/mulberry/` (6 files, 962 lines), `configs/mulberry_88m.yaml`,
`src/train_diffusion.py`, `src/training/diffusion/`, `src/training/ar/`
(7 files), `src/training/args/`, `src/training/curriculum/` (6 files, a
name collision with the core `olympiad_data/curriculum/`, not the same
package), `src/training/morpheus/` (24 files, 16,064 lines, including
`curriculum_plugins/` and the 207 KB `dataset_validation.zip`).

`src/olympiad_data/training/professor_forcing.py` (1,741 lines) is the
checkpoint loader, the `TrainingBatch` type and the teacher-forced loss as
well as the discriminator path. Eight test files import it. It is not
deleted in this change. Its adversarial branch (`discriminator.py`, the
Gumbel free-running hidden states, the generator adversarial loss) is
removed and the module is renamed to what it does. The RL adapter's guarded
`safe_globals` registration at `rl/model_adapter.py:305` is updated to the
new name. The V2 specification's T02 import path lands in this module later.

### Step 3: delete root and script clutter

Root: `test_verification_steps.py`, `verify_division_substages.py`,
`verify_pemdas_substages.py`, `verify_substages_2_29.py`, `RUN.sh`,
`RUN-ANSWER-WEIGHTING-TEST.sh`, `3-21-training.md`,
`checkpoint-blueberry-stage-2/`, `checkpoint-grokked-format-titanmac/`,
`src/train_curriculum.py`, `diagnostics/` (6 files, 981 lines). `specs/`
moves under `.agents/notes/archived/` as frozen history. `profile_trace.json`,
`training-20260130-*.log`, `scratchpad/`, `experiments/`, `archive/`,
`outputs/` and `checkpoints/` are already gitignored; they are disk cleanup,
not git changes, and the inventory's claim that `checkpoints/` is unignored is
wrong (`.gitignore:14,207`; `git status --untracked-files=all checkpoints`
reports zero entries).

### Step 4: classify the 107 unclassified files

MEASURED 2026-09-14 at `bdc8323`, after Steps 0-3. Each row counts the files
that import the path, excluding the path itself, split by tree. A package with
no `src/` importer is not automatically dead -- an entry point is never
imported, and a test-only package can be built-ahead infrastructure -- so the
verdict column says which it is.

| Path | files | lines | src | tests | scripts | Verdict |
|---|---:|---:|---:|---:|---:|---|
| `olympiad_data/core/` | 11 | 4,234 | 179 | 77 | 10 | core |
| `olympiad_data/traces/` | 13 | 3,628 | 30 | 36 | 0 | core |
| `olympiad_data/language/` | 8 | 2,253 | 13 | 26 | 8 | core |
| `olympiad_data/vocab/` | 5 | 2,028 | 7 | 6 | 15 | core |
| `olympiad_data/utils/` | 4 | 743 | 7 | 0 | 0 | core |
| `olympiad_data/runs/` | 7 | 3,739 | 3 | 9 | 1 | core (`train_olympiad.py`, `rl/selection.py`, `hydra_runtime.py`) |
| `olympiad_data/mathlib/` | 4 | 906 | 2 | 2 | 0 | core (abstract-algebra generators and their oracle) |
| `models/registry.py` | 1 | 143 | 4 | 0 | 0 | core |
| `models/base.py` | 1 | 144 | 3 | 0 | 0 | core |
| `grow_seed_nlp.py` | 1 | 353 | 0 | 0 | 0 | **entry point.** `@hydra.main`; an entry point is run, never imported, so zero importers is the expected reading, not evidence of death. |
| `olympiad_data/audit/` | 4 | 1,613 | 0 | 1 | 1 | **tooling.** `scripts/audit_generator_repetition.py` is the live harness behind the generator-repetition baseline. Not core, not dead. |
| `olympiad_data/symbolic/` | 12 | 4,251 | 0 | 8 | 1 | **built, tested, unwired.** See below. |
| `olympiad_data/math_tools/` | 2 | 304 | 0 | 0 | 0 | **dead, and a duplicate.** See below. |

`src/training/shared/` was deleted in Step 2 on the maintainer's T008 ruling, and
`src/models/hrm/` with `src/profile_dataloader.py` on his T009 ruling. The three
paths have no rows above because they no longer exist.

#### Two verdicts the spec got wrong

Spec 01 section 7 pre-declared all ten `olympiad_data` packages core "from
imports". Two of them are not, and the measurement is what says so.

**`math_tools/` is dead and duplicates `mathlib/`.** Zero importers in `src/`,
`tests/` or `scripts/`. Its one module, `finite_algebra.py` (297 lines, 41
public functions), is a second implementation of what `mathlib/finite_groups.py`
and `mathlib/finite_rings.py` (658 lines) already provide and the
abstract-algebra generators actually use. The only mention anywhere was a false
comment in `certification/oracles/abstract_algebra.py`, which said the oracle
recomputes through `math_tools`; that file imports `olympiad_data.mathlib` and
never imported the other. The comment is corrected in this step and now points
here. Last touched 2026-07-03.

DELETED 2026-09-14 on the maintainer's approval, in the follow-up round recorded at
[2026-09-14-cleanup-round-2.md](2026-09-14-cleanup-round-2.md). It was not
deleted inside Spec 01 because that spec's delete list is frozen at Step 0 and
this path was not on it. The comment in `abstract_algebra.py` no longer refers
to the package at all; it now just states what the oracle does.

**`symbolic/` is finished infrastructure nothing has picked up.** 4,251 lines,
12 modules, 8 test modules, a benchmark at `scripts/bench_symbolic_engine.py`,
and a design doc it names itself. Its own docstring states the intent: an exact
derivation engine whose every operation emits a ledger mapping 1:1 onto the
trace-DSL verbs, superseding `utils/exact_polynomial.py` for new work. No
generator has called it in the six weeks since 2026-08-01.

That matters beyond tidiness: the atom inventory records the competition tier as
blocked on a polynomial-only engine, and `symbolic/` has `diff.py` and
`integrate.py`. The unblocker exists and is untested against a real stage. Keep
it; the gap is a curriculum task, not a cleanup one.

#### Recorded, not changed

Two hard-coded tokenizer ids stay as they are (spec section 7):
`src/olympiad_data/generators/ir_bridge.py:91` and `src/grow_seed_nlp.py:81`
both name `bigcode/starcoder2-15b` inline. Noted so the next reader knows there
are two, not one.

### Step 5: documentation

`CLAUDE.md` loses the deleted entrypoint and the Titans sections. `README.md`
and `QUICKSTART.md` are checked for the same. The `documentation/references/stages/`
glossary (1,131 generated files) is regenerated by `scripts/generate_stage_glossary.py`
after the deletions, not edited by hand.

### Sequencing with the V2 scratchpad work

This deletion runs first. It is mechanical, it is snapshot-protected, and it
shrinks the tree every later agent has to read by about a fifth of `src/`.
The V2 `actions/` package and the two new tokens land on the cleaned tree.

## Consequences

Measured, not estimated.

| Measure | Before Step 0 (`9f51b2b`) | After Step 5 |
|---|---|---|
| `src/` tracked Python lines | 306,145 | 238,477 |
| `train_olympiad.py --help` lines | 443 (120 flags) | 209 |
| pytest, the six gate directories | 5,516 passed, 0 failed, +1 xfailed | 5,498 passed, 0 failed, +1 xfailed |
| `pytest tests --co` | 6,465 collected, 0 errors | 6,441 collected, 0 errors |
| Deleted-code grep hits outside the allowlist | -- | 0 |

`src/` is 67,668 lines smaller, about a fifth of the tree, with no change to
what the curriculum emits: G-data and G-curriculum passed at every step, and the
seed model's logits are bit-identical before and after on both the 3070 and CPU.

Four things a reader should know now that this has landed.

**The trainer is `teacher_forcing.py`, and teacher forcing is the only mode.** A
config carrying a `professor_forcing:` block is refused by name, not silently
downgraded. The same goes for an unset `--model`: it raises rather than
substituting an architecture.

**Checkpoints written before 2026-09-14 do not load.** They pickle the retired
config class. `scripts/migrate_checkpoint_trainer_config.py` converts one and
writes a `.migrated.pt` beside it, verifying every kept tensor against the
source before publishing. Every checkpoint a live config or test names has been
migrated and repointed. The Track A reference seed, step 13,811,201, is in git
LFS so a clone can run the equivalence gate.

**One reader, not three.** `teacher_forcing.load_checkpoint`, `rl/model_adapter`
and `growth/transplant` all call
`training/checkpoint_io.load_training_checkpoint`. Transplant's own version was
broken before this work started -- it called `weights_only=True` with no
allowlist, so it could never load the two checkpoints `grow_nlp` names -- and
consolidating the three is what found it.

**Two paths the spec called core are not.** See the Step 4 table: `math_tools/`
is dead and duplicates `mathlib/` (deleted 2026-09-14 in the follow-up round);
`symbolic/` is finished infrastructure nothing has picked up.

## Alternatives considered

### Design, weighed before the work

- **Delete in the audit's order.** Rejected. Step 1 of the audit deletes
  `src/titans_core/` first, which breaks `models/__init__.py`, `blueberry`,
  `train_olympiad.py` and `model_factory.py` at import time.
- **Guard the blocking imports with `try/except` instead of removing them.**
  Rejected. That is the pattern that let `titans_jepa` and `morph_seed`
  imports fail silently. A deleted dependency should be a deleted import.
- **Delete `professor_forcing.py` outright as the audit says.** Rejected. It
  owns the checkpoint loader and `TrainingBatch`, and eight tests depend on
  it. Remove the adversarial branch, keep the loader.
- **Move `ai-notes/` wholesale into `.agents/`.** Partly done. The audit is
  archived here because this note supersedes it. The other file,
  `ai-notes/phase2-spatiotemporal-rust-engine-proposal.md`, is a separate
  architecture proposal in a non-note format; it stays where it is until
  The maintainer rules on it.
- **Re-index `vlt coderag` and use its dead-code tool.** Not done in this
  pass. The index is from 2026-01-18 and covers 177 files; the dead-code
  query crashed. Re-indexing is worth doing before Step 4.
### Execution, weighed during the work

- **In-place checkpoint migration.** Rejected by the maintainer: sibling `.migrated.pt`
  files, configs repointed. It costs about 1.5 GB and leaves the originals
  intact, which is the right trade when the alternative destroys training
  artifacts to save disk on a drive at 95%.
- **Loosen the final grep to make it pass.** Rejected. The pattern over-matches
  (`discriminator` is an ordinary English word in the curriculum content) and
  three files must keep a retired name on purpose. The gate now matches deleted
  identifiers instead of words and carries a five-entry allowlist with a reason
  each, and it prints what the allowlist hides so a new one cannot slip in.
- **Delete `math_tools/` on the spot.** Rejected for Spec 01: the delete list
  is frozen at Step 0 and that path is not on it. Recorded with the evidence and
  the command instead. The maintainer approved it the same day and it came out in the
  follow-up round, which is the right shape. The spec stayed honest about its
  own scope and the deletion got gated on its own.

## What this did not verify

Kept from the original Risks section, with what actually happened.

- **No training step was ever run.** The probe is one forward pass on a fixed
  batch: no backward, no optimizer, no multi-step run. Nothing here proves
  training dynamics are unchanged, only that the same weights produce the same
  logits.
- The trainer surgery touches the live checkpoint loader. The dependent tests
  pass and the migrated reference checkpoint loads through both production
  loaders with identical logits. A real resume of a real run was not performed.
- `RMSNorm` extraction changes an import path in the baseline model. Weight
  names are unaffected because the class moved rather than being renamed, and a
  `strict=True` load of an existing `blueberry` checkpoint confirmed it: 243
  tensors, 97 `*.scale` keys accepted.
- The unclassified bucket was classified by a regex over `olympiad_data.<name>`
  and its relative forms. A dynamic import through `importlib` or a string would
  not be seen, and none was looked for.
- The four RL smoke configs were repointed at migrated checkpoints but not
  executed. Only `tests/rl/test_morph_adapter_smoke.py` actually loads one.
- `grow_seed_nlp.py` was not run end to end. `transplant.load_seed_state_dict`
  was checked directly against both migrated checkpoints; the growth pipeline
  around it was not.
