# Implementation Plan: code cleanup before Track B (Spec 01)

**Branch**: `feature/new` | **Date**: 2026-09-06 | **Spec**: [../01-code-cleanup.md](../01-code-cleanup.md)
**Input**: Spec 01 (line-anchored, measured at `5576411`; unchanged at HEAD `7cb34f6`, `git diff 5576411 HEAD --stat -- src tests configs scripts` is empty).

**Note on tooling.** This plan follows the `/speckit.plan` workflow (technical context, constitution gate, Phase 0 research, Phase 1 design artifacts) but not its directory conventions: the repo has no `.specify/` tree, root `specs/` is gitignored and is itself archived by Step 3 of this spec, and work runs on `feature/new` by the spec's commit plan rather than on a `NNN-name` branch. Artifacts live beside the spec in `docs/specs/01-code-cleanup/`.

## Summary

Delete the code that served the dropped hypotheses (Titans neural memory, learned/physics optimizers, adversarial and student forcing, JEPA, discrete diffusion, the legacy `src/training/` framework) in six gated commits, without changing the behaviour of any kept path. Research (Phase 0) confirmed the spec's six import blockers with an independent static tool and corrected eighteen facts in the spec, the largest being that the entire `src/training/` package has no importer and is deleted rather than edited (R7), that `eval_step`, `create_professor_forcing_trainer` and `conftest_pipeline.py` have no callers and are deleted rather than rewritten (R5, R11), and that `--fast-mode`, `--hyper-mode` and `--test-mode` cannot survive without the deleted student-forcing step (R2, R3).

## Technical Context

**Language/Version**: Python 3.11.14 in `./.venv` with torch 2.11.0.dev20260130+cu128 (the fish-shell `python` is a CPU-only torch and must not be used).
**Primary Dependencies**: torch (CUDA, sm_120), pytest; no new dependency is added by this work.
**Storage**: git working tree; checkpoints on ZFS (`checkpoints/`, 442 GB, gitignored). Two checkpoint files are inputs to gates: the Track A baseline candidate `checkpoints/morph_seed_d512_warmup_all_v2_newgrammar/final_step_6858801.pt` and `checkpoint-blueberry-stage-2/final_step_261201.pt`.
**Testing**: pytest over the six gate directories (`tests/generators tests/rl tests/vocab tests/training tests/ir tests/certification`) for pass counts, plus collection over all 21 `tests/` directories for collection errors.
**Target Platform**: Linux (CachyOS), RTX 5090; tests may use the GPU (idle at plan time, 80 W).
**Project Type**: single Python project, `src/` + `tests/`.
**Performance Goals**: none; a deletion. The kept training path must be step-for-step identical (checked by the fixed 32-record probe in §5.4).
**Constraints**: no behaviour change on kept paths (§1.3); no `try/except ImportError` guards; no alias modules; no edits to generators, oracles, curriculum configs, datasets, tokenizer or RL behaviour; the frontier freeze in project `CLAUDE.md` is untouched because no generator changes.
**Scale/Scope**: 597 tracked `src/*.py`, 306,145 lines. Delete list 164 files / 62,543 lines before research; R7 adds the rest of `src/training/` (`optimizer_factory.py`, `shared/` 11 files, `__init__.py`) and R3/R5 add functions, not files. Final counts are recorded in §9.3 of the spec by the implementer.

## Constitution Check

*GATE: passes before Phase 0 and again after Phase 1 design.* The repo has no `.specify/memory/constitution.md`, root `AGENTS.md` or `docs/constitution.md` (gap, see Complexity Tracking). Gates derive from the global No-Theater rule, the project `CLAUDE.md`, and Spec 01 §1.3.

| # | Gate | Source | Status |
|---|---|---|---|
| C1 | A deleted dependency is a deleted import; no `try/except ImportError` guard, no alias module | global rule "no fallback paths that mask broken primary paths"; spec §1.3 | pass: every step deletes imports and their consumers; §5.3 rule 1 forbids the alias |
| C2 | No stub, placeholder, `pass` or TODO ships; a function without a caller is deleted, not rewritten | No-Theater "hard prohibitions" | pass after R5/R11: `eval_step`, `create_professor_forcing_trainer`, `conftest_pipeline.py` are deleted, not kept as rewritten shells |
| C3 | Every "gate passed" claim cites the command and the counts; deleted-test counts are stated per step | No-Theater "calibrated reporting"; spec §2.2, §9.1 | pass: `contracts/gate.sh` prints them; R10 fixes the per-step counts |
| C4 | No change to generators, oracles, curriculum configs, datasets, tokenizer, RL behaviour | project `CLAUDE.md` frontier freeze and "two consumers" | pass: no file under `generators/`, `certification/`, `curriculum/`, `datasets/`, `rl/` (except the one import at `rl/model_adapter.py:305`) is touched |
| C5 | Kept training path is behaviour-identical; the Track A checkpoint still loads and evaluates identically | project `CLAUDE.md` "a change to the trainer is a change to the RL substrate" | pass by design: §5.4 probe; R6 confirms the migration is needed and specifies it |
| C6 | Decisions live in `.agents/notes/` with Alternatives considered; one home per fact | `.agents` standard | pass: the owning note is `2026-09-05-dead-code-removal.md`; research decisions are in `research.md`; the spec is amended in place with a ledger, not duplicated |
| C7 | One commit per step, gate output in the message, no squash, no force-push | spec §9.1, §9.2 | pass |
| C8 | Duplicated logic is not left in two places | global "util folder / drift" rule | pass after R8: the dead `load_config` copy is deleted with `src/training/` |
| C9 | `./.venv/bin/python` only | memory "MUST use ./.venv/bin/python" | pass: `contracts/gate.sh` hard-codes it |

Post-design re-check (after Phase 1): unchanged. Design artifacts add no module, no wrapper, no guard.

## Project Structure

### Documentation (this feature)

```text
docs/specs/01-code-cleanup.md          # the contract (amended 2026-09-06, ledger at top)
docs/specs/01-code-cleanup/
├── plan.md              # this file
├── research.md          # Phase 0: R1-R18 decisions
├── data-model.md        # Phase 1: the entities a cleanup has (delete list, kept roots, gates, commits)
├── quickstart.md        # Phase 1: how an implementer runs one step end to end
├── tasks.md             # Phase 2: /speckit.tasks output, 72 tasks in six story phases
└── contracts/
    ├── gate.sh          # the per-step gate (§2.2), executable
    ├── final-grep.sh    # the final gate (§2.3), executable
    └── quarantine.sh    # the Step 0 quarantine proof (§3.8), executable
```

`tasks.md` was produced by `/speckit.tasks` on 2026-09-06.

### Source Code (repository root)

Kept roots the reachability tool walks from (R1):

```text
src/
├── train_olympiad.py                 # edited in Steps 0 and 2 (Appendix A)
├── grow_seed_nlp.py                  # kept, untouched
├── models/
│   ├── __init__.py                   # Step 0 (§3.2)
│   ├── base.py                       # Step 2: drop forward_free_running (R4)
│   ├── norms.py                      # NEW in Step 0: RMSNorm moved here (§3.1)
│   ├── blueberry/                    # Step 0: two import lines
│   ├── *_wrapper.py                  # Step 2: drop forward_free_running
│   └── hrm/                          # Step 4 verdict (the maintainer)
├── olympiad_data/
│   ├── training/
│   │   ├── professor_forcing.py      # Step 2: git mv -> teacher_forcing.py, cut by Appendix B (+R5)
│   │   ├── model_factory.py          # Step 0 (§3.3, R3)
│   │   ├── hydra_runtime.py          # Step 0 (§3.5, R12)
│   │   ├── discriminator.py          # Step 2: deleted
│   │   └── __init__.py               # Steps 0 and 2
│   ├── rl/model_adapter.py           # Step 2: one import rename
│   └── {generators,certification,curriculum,datasets,ir,...}   # untouched (C4)
├── titans_core/, models/titans_core/, titans_jepa/   # Step 1: deleted
├── models/mulberry/, train_diffusion.py, train_curriculum.py   # Step 2: deleted
└── training/                         # Step 2: deleted whole (R7), pending the maintainer on shared/

tests/
├── training/                         # edited per R10, R11, R12
├── models/test_morph_seed.py         # Step 2: one test deleted (R4)
└── standalone/test_spectral_metrics.py   # Step 1: deleted

configs/                              # Step 0 memory keys; Step 2 block rename (R9)
scripts/                              # Steps 1-2 deletions; Step 2 adds migrate_checkpoint_trainer_config.py
```

**Structure Decision**: single project as it stands; no directory is created except `docs/specs/01-code-cleanup/` and the one new module `src/models/norms.py`.

## Baseline (taken 2026-09-06 at `7cb34f6`; the implementer re-takes these before Step 0 per spec §2.1 if HEAD moved)

| Measure | Value at `7cb34f6` (2026-09-06) | Command |
|---|---|---|
| Gate-suite pytest | 5516 passed, 0 failed, 1 xfailed, 49 warnings, 156.47 s | `./.venv/bin/python -m pytest tests/generators tests/rl tests/vocab tests/training tests/ir tests/certification -q -p no:cacheprovider` |
| Whole-tree collection | 6465 tests collected, 0 collection errors, 21 test directories | `./.venv/bin/python -m pytest tests -q --co -p no:cacheprovider` |
| `train_olympiad.py --help` | exit 0, 443 lines, 120 flags | `./.venv/bin/python src/train_olympiad.py --help`; flags = lines matching `^  --` |
| `src/` tracked Python | 306,145 lines | `git ls-files src \| grep '\.py$' \| xargs wc -l` |
| Python / torch / pytest | 3.11.14 / 2.11.0.dev20260130+cu128, CUDA available / 9.0.2 | `./.venv/bin/python -c "import sys, torch, pytest; ..."` |
| Track A baseline candidate | `checkpoints/morph_seed_d512_warmup_all_v2_newgrammar/final_step_6858801.pt`, 559,682,704 bytes, mtime 2026-07-31 02:44 | `ls -l` |
| Blueberry strict-load input | `checkpoint-blueberry-stage-2/final_step_261201.pt`, 1,418,144,499 bytes, mtime 2026-02-11 20:56 | `ls -l` |


## Phase 0: research

Complete. See `research.md`. All NEEDS CLARIFICATION items in the spec are resolved except two that are the maintainer's by the spec's own text and are carried as open rulings, not unknowns:

| Ruling | Recommendation | Evidence |
|---|---|---|
| Confirm the Track A baseline checkpoint path | `checkpoints/morph_seed_d512_warmup_all_v2_newgrammar/final_step_6858801.pt` | step 6,858,801 is where the Track A schedule closed; the file pickles the config class and carries an untrained discriminator state (R6) |
| `src/training/shared/` (and `src/profile_dataloader.py`, `src/models/hrm/`) | delete `training/shared/` and `profile_dataloader.py`; `hrm` is his call | zero importers, zero tests for the first two (R7, R16); `hrm` is registered and tested but nothing selects it |

## Phase 1: design

- `data-model.md`: the entities (delete-list item, kept root, blocker edge, gate, step commit, verdict item) with their fields, the invariants each step must hold, and the state machine a step moves through (planned → quarantined → gated → committed).
- `contracts/`: the three gates as scripts. They run the real commands and print the counts the commit message must carry. They do not decide; they report.
- `quickstart.md`: one step, start to finish, with the exact commands in order.
- Agent context: no `.specify` agent script exists; the project `CLAUDE.md` is updated in Step 5 of the spec itself (§8), not by this plan.

## Phase 2

`tasks.md` turns Steps 0-5 into 72 tasks. Ordering constraints it must honour: Step 0 before anything; R7's `src/training/` deletion inside Step 2 waits on the maintainer's `training/shared/` ruling; the §3.1 strict-load verification needs `checkpoint-blueberry-stage-2/final_step_261201.pt` on disk (R17); the §5.4 probe needs the migrated baseline (R6).

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|---|---|---|
| No project constitution file exists | the `.agents` standard expects `docs/constitution.md`; gates here derive from `CLAUDE.md` instead | writing one is the maintainer's document, not a cleanup deliverable; recorded as a gap, not filled |
| Speckit directory conventions not followed | root `specs/` is gitignored and archived by Step 3; branch is `feature/new` by spec §9.1 | creating `specs/001-.../` would put the plan in a directory the plan deletes |
