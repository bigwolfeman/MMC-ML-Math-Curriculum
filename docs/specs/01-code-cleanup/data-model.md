# Data model: code cleanup (Spec 01)

A cleanup has no runtime data. Its entities are the things the implementer tracks so that a step can be proven complete. Each one below names its fields, where the values come from, and the invariant a gate checks.

## Entities

### DeleteItem

One path scheduled for `git rm`.

| Field | Type | Source |
|---|---|---|
| `path` | repo-relative path (file or directory) | spec §4, §5.1, §6.1; research R7, R15 |
| `step` | 1, 2 or 3 | spec |
| `files`, `lines` | measured counts | inventory note; re-measured at commit time |
| `importers_in_kept_code` | list of `file:line` | `reach.py` output (R1); must be empty at the moment of deletion |
| `tests_deleted_with_it` | list of test ids | R10, R11, R4 |

Invariant: `importers_in_kept_code` is empty before the step's `git rm`. Step 0 exists to make it empty for Step 1's items.

### BlockerEdge

An import from kept code into a DeleteItem.

| Field | Type |
|---|---|
| `from` | `file:line` in kept code |
| `to` | module on the delete list |
| `guarded` | bool (`try/except` around it) |
| `lazy` | bool (inside a function body) |
| `severed_in` | Step 0 edit that removes it (spec §3.x) |

Nine edges at HEAD (R1): six unguarded module-level (the spec's six), one unguarded lazy (`train_olympiad.py:3395`), two unguarded module-level into `discriminator.py` (`training/__init__.py:62`, `professor_forcing.py:41`) whose `severed_in` is Step 2. Invariant: after Step 0, every edge whose `to` is a Step 1 item has been severed; after Step 2, all nine.

### KeptRoot

A module the reachability walk starts from; the definition of "core".

`src/models/__init__.py`, `src/train_olympiad.py`, `src/grow_seed_nlp.py`, `src/olympiad_data/generators/__init__.py`, `src/olympiad_data/rl/`, `src/olympiad_data/training/__init__.py`, `src/olympiad_data/certification/`, `src/olympiad_data/curriculum/`, `src/olympiad_data/datasets/`.

Invariant: the set does not change during the cleanup. A new root would mean the cleanup changed what the project is.

### ConfigKeyEdit

| Field | Type |
|---|---|
| `file` | path under `configs/` |
| `key_path` | dotted, e.g. `training.disc_lr`, `professor_forcing.lambda_adv` |
| `action` | delete, rename-block |
| `step` | 0 (memory keys) or 2 (block rename and adversarial keys) |

Thirteen files carry `professor_forcing:` (R9). Invariant: after Step 2 no config contains `professor_forcing`, `lambda_adv`, `disc_`, `gumbel`, `fr_seq_len`, `use_neural_memory`, `n_persistent`, `memory_`.

### Gate

| Field | Type |
|---|---|
| `id` | G-import, G-pytest, G-help, G-collect, G-clean, G-quarantine, G-final-grep, G-strict-load, G-probe |
| `command` | exact, in `contracts/*.sh` |
| `expected` | pass condition |
| `measured` | the counts the run printed, copied into the commit message |

| id | expected |
|---|---|
| G-import | `import models, train_olympiad, olympiad_data.training, olympiad_data.rl` exits 0 |
| G-pytest | passed == baseline_passed − tests_deleted_this_step; failed == baseline_failed; no new failure id |
| G-help | `--help` exits 0; no removed flag name appears |
| G-collect | collection errors over `tests/` ≤ baseline; none names a kept module |
| G-clean | `git status --porcelain` empty after commit |
| G-quarantine | Step 0 only: G-import passes with the four Step 1/2 packages moved out of `src/` |
| G-final-grep | after Step 5: §2.3 grep returns only the migration script |
| G-strict-load | Step 0: blueberry checkpoint loads through `ModelRegistry` with `strict=True` |
| G-probe | Step 2: migrated Track A baseline gives exact-match outputs on the fixed 32-record probe against the old-branch load |

### StepCommit

| Field | Type |
|---|---|
| `step` | 0-5 |
| `message_title` | fixed by the spec |
| `deleted_tests` | count and ids (R10: Step 0 = 12, Step 1 = 8 + one file, Step 2 = 1 + `conftest_pipeline.py`) |
| `gate_output` | the printed block from `contracts/gate.sh` |
| `decisions_recorded` | free text: R2/R3 flag deletions in Step 0; R16 verdicts in Step 4 |

Invariant: no step commits without its gate block in the message body (spec §9.1).

### VerdictItem

A path that needs a ruling from the maintainer before its step.

| path | facts attached | recommended | blocks |
|---|---|---|---|
| Track A baseline checkpoint path | R6 | `.../final_step_6858801.pt` | Step 2 migration |
| `src/training/shared/` | R7, R16 | delete | Step 2 deletion of `src/training/` |
| `src/profile_dataloader.py` | R16 | delete | Step 4 |
| `src/models/hrm/` | R16 | his call | Step 4 |

## State transitions of a step

```text
planned ──(edits applied)──> edited ──(gate.sh passes)──> gated ──(git commit with gate block)──> committed
   │                            │
   │                            └──(gate fails)──> fix the step, never the kept area or the gate (spec §1.3, §9.4)
   └── Step 0 only: edited ──(quarantine.sh passes)──> quarantined ──> gated
```

A failed gate stops the sequence. Rollback is `git revert` of the step's commit (spec §9.2).

## Validation rules the implementer applies while editing

1. Locate flags by name, not by Appendix A.2 line numbers (R14).
2. When a test fails after a step: if it asserts deleted behaviour, delete it and count it; if it asserts retained behaviour, the step is wrong (spec §4).
3. Delete a function with no caller; do not rewrite it (R5, C2).
4. A duplicated function is reduced to one copy, the one with the live caller (R8).
5. Nothing under `generators/`, `certification/`, `curriculum/`, `datasets/`, `ir/`, `rl/` (except `rl/model_adapter.py:305`) is edited (C4).
