# Tasks: code cleanup before Track B (Spec 01)

**Status 2026-09-14**: complete. Ten commits on `feature/new`, `master` fast-forwarded to match, both pushed to origin at `37c135b`.

**Input**: [plan.md](plan.md), [research.md](research.md) (R1-R18), [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md), and the amended contract [../01-code-cleanup.md](../01-code-cleanup.md) (amendments A1-A15 at its top).
**Prerequisites**: all of the above exist. Branch `feature/new`, HEAD `7cb34f6` or later with no change under `src/`, `tests/`, `configs/`, `scripts/` (check: `git diff 7cb34f6 HEAD --stat -- src tests configs scripts` is empty; if not, re-measure anchors before editing).

**Tests**: no new test files are written. Tests are deleted (counted per step) or rewritten where the spec says so. The gate is `contracts/gate.sh`.

**Organization**: one user story per spec step, because each step is one commit with its own gate. Stories are sequential by spec §9.1 (Step N+1 assumes Step N is committed), so "independent" here means "independently gated and revertible", not "can be done in any order". The rulings phase (Phase 2) runs in parallel with US1-US2 and blocks US3 and US5.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: different files, no dependency on an unfinished task in the same story.
- **[Story]**: US1 = Step 0, US2 = Step 1, US3 = Step 2, US4 = Step 3, US5 = Step 4, US6 = Step 5.
- Line numbers are anchors measured at `5576411`/`7cb34f6`. Locate flags by name (A15). Every `train_olympiad.py` line number shifts as you delete; work top-down within a file or re-grep before each edit.

## Path conventions

Single project. `src/`, `tests/`, `configs/`, `scripts/` at the repo root. Python is always `./.venv/bin/python`. Scratch space is `/tmp/claude-1000/`.

---

## Phase 1: Setup (baseline capture)

**Purpose**: the numbers every gate compares against, taken before any edit.

- [x] T001 Confirm a clean tree and record HEAD: `git status --porcelain` empty; `git rev-parse --short HEAD` written into `docs/specs/01-code-cleanup.md` §9.3 "Before Step 0" row header.
- [x] T002 Make the gate scripts executable: `chmod +x docs/specs/01-code-cleanup/contracts/*.sh`.
- [x] T003 Run `docs/specs/01-code-cleanup/contracts/gate.sh > /tmp/claude-1000/gate-baseline.txt` and copy the pytest pass/fail/skip line, the `--help` line count, the `src/` line count (expect 306,145) and the whole-tree collection error count into `docs/specs/01-code-cleanup.md` §9.3 "Before Step 0". List each baseline collection error by file under the table.
- [x] T004 [P] Save the flag inventory: `./.venv/bin/python src/train_olympiad.py --help > /tmp/claude-1000/help-baseline.txt` and count flags with `grep -c '^  --' /tmp/claude-1000/help-baseline.txt`; write the count into §9.3.
- [x] T005 [P] Confirm the two checkpoint inputs exist on disk and record size and mtime in `docs/specs/01-code-cleanup/research.md` R18: `ls -l checkpoint-blueberry-stage-2/final_step_261201.pt checkpoints/morph_seed_d512_warmup_all_v2_newgrammar/final_step_6858801.pt`.
- [x] T006 [P] Re-run the reachability tool from the session scratchpad (`reach.py`, R1) against HEAD and diff its output with `reach_output.txt`; any new edge into a delete-list module is added to spec §1.2 before US1 starts.

**Checkpoint**: §9.3 "Before Step 0" is filled with commands and counts; no edit has been made.

---

## Phase 2: Rulings (the maintainer; parallel with US1-US2, blocks US3 and US5)

**Purpose**: the three decisions the spec reserves for the maintainer, presented with the facts attached.

- [x] T007 Ask the maintainer to confirm the Track A baseline checkpoint path, recommending `checkpoints/morph_seed_d512_warmup_all_v2_newgrammar/final_step_6858801.pt` with the R6 facts (step 6,858,801 is the schedule close; pickled config class; untrained discriminator state). Record the answer in `docs/specs/01-code-cleanup.md` §5.3.
- [x] T008 Ask the maintainer for the `src/training/shared/` verdict with the R7/R16 facts (zero importers; the `tests/training/shared/` files test `train_olympiad.py`), recommending delete. Record the answer in `.agents/notes/proposed/simplification/2026-09-05-dead-code-removal.md` under Step 4.
- [x] T009 Ask the maintainer for the `src/models/hrm/` and `src/profile_dataloader.py` verdicts with the R16 facts (hrm: registered, tested by `tests/models/test_hrm.py`, selected by no config, last commit 2026-01-17; profile_dataloader: zero importers, zero tests). Record the answers in the same note.

**Checkpoint**: three answers recorded. T007 and T008 gate US3; T009 gates US5.

---

## Phase 3: US1, Step 0, sever the core from the delete list (Priority P1)

**Goal**: the core imports with every Step 1/2 package physically removed (`contracts/quarantine.sh` passes), with no behaviour change on the teacher-forced path.

**Independent test**: `contracts/quarantine.sh` prints PASS; `contracts/gate.sh` shows pytest passed = baseline − 12 and failed = baseline; `--help` lists none of the removed flags; the blueberry strict load passes.

### Move RMSNorm (spec §3.1)

- [x] T010 [US1] Create `src/models/norms.py` with the `RMSNorm` class copied verbatim from `src/titans_core/blocks/norms.py:12-96` (its only dependencies are `torch`, `torch.nn` and an inline `warnings` import at 90); module docstring names the origin.
- [x] T011 [P] [US1] Change `src/models/blueberry/blueberry_llm.py:22` from `from titans_core.blocks.norms import RMSNorm` to the `models.norms` import, matching the file's existing import style for other `models` modules.
- [x] T012 [P] [US1] Same change at `src/models/blueberry/blueberry_layers.py:21`.
- [x] T013 [US1] Verify state-dict compatibility (G-strict-load): with `./.venv/bin/python`, `torch.load('checkpoint-blueberry-stage-2/final_step_261201.pt', map_location='cpu', weights_only=False)`, read `ck['config']`, build the model through `ModelRegistry.create('blueberry', ...)` from that config, and `load_state_dict(ck['generator_state_dict'], strict=True)`; expect 243 tensors and 97 `*.scale` keys accepted. Paste the printed result into the Step 0 commit message.

### Sever `models/__init__.py` and the model factory (spec §3.2, §3.3, A1)

- [x] T014 [US1] In `src/models/__init__.py` delete line 46 (`titanmac_wrapper` import), line 49 (`mulberry` import), the guarded `titans_jepa` block at 52-58, and the `__all__` entries at 82 and 84. Leave the guarded `morph_seed` block at 60-72 unchanged.
- [x] T015 [US1] In `src/olympiad_data/training/model_factory.py` delete lines 30-34 (`sys.path.insert`, two `titans_core` imports, the `discriminator` import) and the bodies 79-99, 135-163, 165-194 (`create_discriminator`), 195-263, 265-310 (`create_small_model`, TitanMAC-only per A1). If nothing importable remains, delete the file and its `training/__init__.py` re-exports instead of leaving an empty module; say which in the commit.
- [x] T016 [US1] In `src/olympiad_data/training/__init__.py` delete the discriminator imports at 62-65, the `model_factory` re-exports at 93-103 that no longer exist, and the `__all__` entries at 124-125 and 144-147.

### `train_olympiad.py` imports and flags (spec §3.4, §3.5, Appendix A, A1-A3)

- [x] T017 [US1] In `src/train_olympiad.py` delete the imports at 139-140 (`TitanMACConfig`, `TitanMAC`), `ProfessorForcingDiscriminator` (109) and `create_olympiad_model` (112) from the block at 107-119, the JEPA lazy-loader globals and `load_jepa_components()` at 243-273, and the unguarded lazy `titans_core.attn.windowed_attention` import at 3395 with the block that uses it.
- [x] T018 [US1] Delete the whole `memory_group` (1494-1729) and every consumer block in Appendix A.3 tagged `memory`: 2835-2841, 2846-2867, 3031-3047, 3097-3105, 3131-3132, 3439-3484, 3505, 3512, 3516-3519, 3586-3590, 3681-3699, 3741-3856 (`compute_memory_health`), 4064, 4071, 4090-4098, 5060-5066, 5381-5384, 5592-5594.
- [x] T019 [US1] Delete the optimizer and spectral flags located by name (`--use-deep-nested-optimizer`, `--use-cms`, `--meta-update-freq`, `--no-accuracy-signal`, `--spectral-analysis`, `--trust-optimizer`, `--trust-min-lr`, `--trust-max-lr`, `--trust-warmup-steps`, `--trust-alignment-decay`, `--trust-decay`, `--lagrangian-optimizer` and its five sub-flags, `--weight-watcher`, `--weight-watcher-freq`) and their consumers: 2582-2586, 2616-2623, 2630, 3568-3570, 3572-3611, 3613-3644, 3646-3680, 3858-3868, 4086, 4110-4127, 5166-5170, 5340-5341, 5618-5621, 5680-5688, 5692-5705, 5706-5716, 5718-5722, and the comment at 4694.
- [x] T020 [US1] Delete the adversarial flags by name (`--no-professor-forcing`, `--fr-seq-len`, `--lambda-adv`, `--disc-acc-low`, `--disc-acc-high`, `--gumbel-temp`, `--disc-lr`) and their consumers: the display lines 521, 539-541, 595; `resolve_professor_forcing_enabled` and its use at 1942-1951 (A10); the discriminator construction 3538-3543, 3549-3552, 3561; the adversarial config arguments at 3898-3913 and the dict rebuild at 4014-4016; 3877-3906 and 3924-3931 only where they reference the discriminator. Keep the two `ProfessorForcingTrainer(...)` calls at 3924 and 4130 with `enabled=False` (A3).
- [x] T021 [US1] Delete the mutually exclusive group at 1254-1272 (`--student-forcing`, `--fast-mode`, `--hyper-mode`, A2), the `current_forcing_mode` selection at 4655-4671, the graduation switch at 5087-5104, and the dispatch branches at 4809-4813 and 4844-4848 so that `trainer.train_step(batch, use_amp=use_amp)` is the only call; delete the rest of 4629-4685 and 4785-4847 that exists only for those modes.
- [x] T022 [US1] Delete `--test-mode` (1243) and its reads at 3372, 3415-3421 (the `create_small_model` call), 4018, 4041 and 4354 (A1); `--dummy-data` stays.
- [x] T023 [US1] Delete the JEPA blocks: `train_step_jepa` 2529-2650, 3412-3413, 3524-3535, 3545-3552, 3681-3686, 3870-3876, 3935-3950, 4087-4089, 4128-4148, 4303-4322, 4349, 4629-4652, 4678-4696, 4731-4759, 4785-4805, 5129, 5183-5198, 5770-5860, 6023-6070.
- [x] T024 [US1] In `src/olympiad_data/training/hydra_runtime.py` delete the `no_professor_forcing` derivation at 174 and add, before the `flat.pop("forcing", None)` at 189, a validation that `trainer.forcing` is `"teacher"` (default) and raises `ValueError` naming the key for any other value (A10, spec §3.5).

### Configs (spec §3.7, A5)

- [x] T025 [P] [US1] In `configs/olympiad_120m.yaml` delete `n_persistent` (23), lines 39-46 (`use_neural_memory` through `memory_rampup_steps`) and the tag at 172. Do not touch the `professor_forcing:` block.
- [x] T026 [P] [US1] In `configs/blueberry_d512_match.yaml` delete `use_neural_memory` (31) only.

### Tests that assert deleted behaviour (spec §4 as amended, A6; R12)

- [x] T027 [US1] In `tests/training/test_known_fix_regressions.py` delete the ten source-text tests that assert the blocks T018 removed (memory save/restore, test-time memory, the `memory_mlp` parameter filter, memory health) and the two mock-filter tests `test_exclusion_functional_with_mock_model` (887-929) and `test_transformer_params_are_in_optimizer` (930-974). Record the twelve ids for the commit message. The fourteen T1/T4/T5 tests stay.
- [x] T028 [US1] Rewrite `tests/training/test_hydra_stage1_runtime.py`: drop `resolve_professor_forcing_enabled` from the import at 17, replace the call at 75-77 with an assertion that the flattened config no longer carries `no_professor_forcing` and that `forcing: teacher` resolves, and add a negative test that a resolved config with `forcing: professor` raises `ValueError` from `hydra_runtime` (R12).

### Gate and commit

- [x] T029 [US1] Run `docs/specs/01-code-cleanup/contracts/quarantine.sh`; it must print PASS with `src/titans_core`, `src/models/titans_core`, `src/titans_jepa`, `src/models/mulberry`, `src/training` all moved out.
- [x] T030 [US1] Run `docs/specs/01-code-cleanup/contracts/gate.sh` with every flag removed in T018-T022 as arguments (list in quickstart.md step 10). Expected: G-import exit 0; pytest passed = baseline − 12, failed = baseline, no new failure id; G-help clean; G-collect errors ≤ baseline. If a kept-area test fails, fix the step, not the test (spec §1.3).
- [x] T031 [US1] Commit `cleanup step 0: sever core from Titans, optimizers and adversarial paths` with the gate block, the twelve deleted test ids, the T013 strict-load line, and the decisions A1/A2/A3 in the body. Re-run `gate.sh` for G-clean.

**Checkpoint**: Step 0 committed; Step 1 is provably safe.

---

## Phase 4: US2, Step 1, delete the Titans engine and its dependents (Priority P2)

**Goal**: `src/titans_core/`, its duplicate, JEPA and the memory diagnostics are gone; the gate holds at baseline − 20.

**Independent test**: `contracts/gate.sh` shows pytest passed = baseline − 12 − 8 (minus the whole `test_spectral_metrics.py` file's count, stated separately), failed = baseline.

- [x] T032 [US2] `git rm -r` the spec §4 table: `src/titans_core/`, `src/models/titans_core/`, `src/titans_jepa/`, `src/models/titanmac_wrapper.py`, `long-term-memory-experiment/`, `src/training/ar/memory_health.py`, `src/benchmark_triton_attention.py`, `src/profile_backward.py`, `diagnostics/debug_neural_memory.py`, `documentation/lagrangian-optimizer.md`.
- [x] T033 [P] [US2] `git rm` the scripts: `scripts/memory_ablation_examples.sh`, `scripts/verify/VERIFY-MEMORY-FIX.sh`, `scripts/verify/VERIFY-FIXES.sh`, `scripts/profile_memory.py`, `scripts/profile_training.py`, `scripts/nsys_profile.py`, `scripts/detailed_profile.py`.
- [x] T034 [P] [US2] `git rm tests/standalone/test_spectral_metrics.py` (imports `src.titans_core.opt.*` at 15-16); record its test count from the baseline collection.
- [x] T035 [US2] In `tests/training/test_known_fix_regressions.py` delete the eight Step 1 functions (A6): the seven `titans_core`/`NeuralMemory` importers listed in spec §4 and `test_forget_gate_not_called_in_update_path` (842-860). Record the ids.
- [x] T036 [US2] Run `docs/specs/01-code-cleanup/contracts/gate.sh` (no flag arguments; none removed this step). Expected: passed = baseline − 12 − 8 − (spectral file count), failed = baseline.
- [x] T037 [US2] Commit `cleanup step 1: delete Titans engine, duplicates, JEPA, memory diagnostics` with the gate block and deleted-test ids.

**Checkpoint**: Step 1 committed.

---

## Phase 5: US3, Step 2, teacher forcing only; delete diffusion, morpheus, the legacy training framework (Priority P3)

**Goal**: `professor_forcing.py` becomes `teacher_forcing.py` with only the teacher-forced path and checkpoint I/O; the diffusion, student-forcing and `src/training/` code is gone; the migrated Track A baseline loads and evaluates identically.

**Blocked by**: T007 (baseline path) and T008 (`training/shared/` verdict). If T008 is "keep", exclude `src/training/shared/` and `src/training/__init__.py` from T039 and leave `optimizer_factory.py` too; nothing imports them either way.

**Independent test**: `contracts/gate.sh` at baseline − 21 minus files; G-probe exact match on the 32-record probe; `grep -rn "professor_forcing\|ProfessorForcing" src tests configs scripts` returns only `scripts/migrate_checkpoint_trainer_config.py`.

### Deletions (spec §5.1 as amended)

- [x] T038 [US3] `git rm -r src/models/mulberry configs/mulberry_88m.yaml src/train_diffusion.py src/training/diffusion src/training/ar src/training/args src/training/curriculum src/training/morpheus src/olympiad_data/training/discriminator.py src/train_curriculum.py`.
- [x] T039 [US3] `git rm -r src/training/optimizer_factory.py src/training/shared src/training/__init__.py` (A4; subject to T008). Confirm afterwards that `src/training/` does not exist.
- [x] T040 [P] [US3] `git rm scripts/profiling/profile_hrm.py scripts/profiling/profile_blueberry.py scripts/profiling/profile_blueberry_compiled.py` (A13).
- [x] T041 [P] [US3] `git rm tests/training/conftest_pipeline.py` (A9); confirm with `grep -rn "trainer_and_model\|curriculum_system" tests` that no consumer exists.

### The trainer module (spec §5.2, Appendix B, A7, A8)

- [x] T042 [US3] `git mv src/olympiad_data/training/professor_forcing.py src/olympiad_data/training/teacher_forcing.py`.
- [x] T043 [US3] In `teacher_forcing.py` delete by Appendix B: line 41 (discriminator import); the adversarial fields 173-215 of the config dataclass (keep 171 `enabled`, 193 `max_grad_norm`, 200 `ce_chunk_elems`, 217-222 `sharp_logits`, `focal_gamma`, `margin*`); `get_training_mode` 598-614; the discriminator half of `step_optimizers` 668-678; 845-849 (memory loss); 863-938; 940-962; 1075-1092; 1097-1105; 1136-1141; `train_step_student_forcing` 1155-1341; `eval_step` 1342-1400 whole (A7); `create_professor_forcing_trainer` 1668-1741 whole (A7). Rename `_prof_inner_step` to `_inner_step`; keep its `forward_with_hidden_states` call at 691 (A8).
- [x] T044 [US3] Rename `ProfessorForcingConfig` to `TeacherForcingConfig` and `ProfessorForcingTrainer` to `TeacherForcingTrainer` in `teacher_forcing.py`, and update every importer: `src/olympiad_data/training/__init__.py:67-73` (drop the `create_professor_forcing_trainer` re-export), `src/olympiad_data/rl/model_adapter.py:305`, `src/train_olympiad.py` (the two construction sites and the import block), `tests/training/conftest_pipeline.py` is already gone, `tests/training/test_runtime_vocab_checkpoint_load.py:7`, and the path literal at `tests/training/test_known_fix_regressions.py:44`.
- [x] T045 [US3] In `teacher_forcing.py` `load_checkpoint` (1431-1616) add old-checkpoint detection: catch the unpickling error whose message names `olympiad_data.training.professor_forcing` (`pickle.UnpicklingError` under `weights_only=True`, `ModuleNotFoundError`/`AttributeError` otherwise) and re-raise with the migration script's name. Do not put the old class path as a literal in this file (spec §5.3 rule 2, §2.3).
- [x] T046 [US3] Remove `forward_free_running` from the `OlympiadModel` protocol in `src/models/base.py:49-174` and from `src/models/blueberry_wrapper.py`, `src/models/morph_seed_wrapper.py`, `src/models/hrm_wrapper.py`; delete `test_shapes_and_mask` in `tests/models/test_morph_seed.py` (301-) and record it as one deleted test (A8). Keep `forward_with_hidden_states` everywhere.

### Configs and the live `load_config` (spec §5.5 as amended, A5, A12)

- [x] T047 [US3] In `src/train_olympiad.py` `load_config` (1754; the `professor_forcing` case at 1769-1770) flatten `teacher_forcing:` instead, and raise `ValueError` naming the rename if a `professor_forcing:` block is present.
- [x] T048 [P] [US3] In `configs/olympiad_120m.yaml` and the eleven `configs/morph_seed_*.yaml` that carry the block: keep `enabled` and `max_grad_norm`, delete the thirteen adversarial keys listed in §5.5, rename the block `teacher_forcing:`, and delete `training.fr_seq_len` and `training.disc_lr`. In `configs/blueberry_d512_match.yaml:33-34` rename the block only.
- [x] T049 [US3] Rewrite `tests/training/shared/test_config.py:179-186` (`test_professor_forcing_section_flattened_without_prefix`) to assert a teacher-forced key flattens from `teacher_forcing:` and that a `professor_forcing:` block raises. The import at line 37 (`from train_olympiad import load_config`) is already the right target.

### Checkpoint migration and the probe (spec §5.3, §5.4, A11)

- [x] T050 [US3] Write `scripts/migrate_checkpoint_trainer_config.py`: a temporary `pickle.Unpickler.find_class` override that maps `olympiad_data.training.professor_forcing.ProfessorForcingConfig` to `TeacherForcingConfig`; drop the deleted fields, `discriminator_state_dict` and the discriminator optimizer state; write atomically to `<path>.migrated.pt` (temp file + rename); print the field diff and the dropped tensor counts (expect 14). This file is the only place the old class path appears.
- [x] T051 [US3] Migrate the confirmed Track A baseline (T007) and record `sha256sum` of the output in the commit message.
- [x] T052 [US3] G-probe: on the old branch `old/2026-09-05-pre-lean-refactor`, load the unmigrated baseline and run a fixed 32-record probe (seeded, saved to `/tmp/claude-1000/probe-32.pt` with the records and the logits); on the working tree load the migrated copy through `rl/model_adapter.py` and through `teacher_forcing.load_checkpoint(strict=True)` and compare logits exactly (`torch.equal`). Paste the result into the commit message.

### Gate and commit

- [x] T053 [US3] Run `docs/specs/01-code-cleanup/contracts/gate.sh`. Expected: passed = previous − 1 (T046) minus the `conftest_pipeline.py` fixtures' zero tests, failed = baseline; `grep -rn "professor_forcing\|ProfessorForcing\|discriminator" src tests configs scripts` returns only the migration script.
- [x] T054 [US3] Commit `cleanup step 2: teacher forcing only; delete diffusion, morpheus, legacy training framework` with the gate block, the deleted-test ids, the migrated hash, the probe result, and the T008 ruling.

**Checkpoint**: Step 2 committed; the Track A baseline loads through both loaders.

---

## Phase 6: US4, Step 3, root and script clutter (Priority P4)

**Goal**: root-level scratch scripts and stale entry points gone; `specs/` archived under `.agents/notes/archived/process/`.

**Independent test**: `git ls-files specs diagnostics` empty; the eight archived files present at the new path; gate at the Step 2 counts.

- [x] T055 [US4] `git rm test_verification_steps.py verify_division_substages.py verify_pemdas_substages.py verify_substages_2_29.py RUN.sh RUN-ANSWER-WEIGHTING-TEST.sh 3-21-training.md` and `git rm -r diagnostics`.
- [x] T056 [US4] Confirm `git ls-files checkpoint-blueberry-stage-2 checkpoint-grokked-format-titanmac` is empty (A14); nothing to remove from git; list both in §6.3 with their sizes (1.4 GB, 2.9 GB). Do not delete the blueberry directory from disk; T013 used it and a re-run of Step 0's gate may again.
- [x] T057 [US4] `git mv specs/1-generator-refactor specs/2-logging-refactor specs/3-diffusion-training .agents/notes/archived/process/` (one directory per spec, content unchanged) and remove the `/specs/` line from `.gitignore` (anchored on 2026-09-05; it was `specs/` when the spec was written).
- [x] T058 [US4] Run `docs/specs/01-code-cleanup/contracts/gate.sh`; expected counts unchanged from Step 2.
- [x] T059 [US4] Commit `cleanup step 3: delete root-level scratch scripts and stale entry points; archive specs/`.

**Checkpoint**: Step 3 committed.

---

## Phase 7: US5, Step 4, classify the unclassified (Priority P5)

**Goal**: every file in the 107-file bucket has a recorded verdict; the two the maintainer verdicts from T009 are applied.

**Blocked by**: T009.

**Independent test**: the dead-code note lists every bucket path with a verdict and its evidence; gate unchanged or reduced by exactly the tests of what T009 deleted.

- [x] T060 [US5] In `.agents/notes/proposed/simplification/2026-09-05-dead-code-removal.md` under Step 4, record the verdict per path: core by import for `runs/`, `core/`, `language/`, `symbolic/`, `traces/`, `vocab/`, `mathlib/`, `utils/`, `audit/`, `math_tools/`, `grow_seed_nlp.py`; the R16 facts and the maintainer's answers for `models/hrm/`, `profile_dataloader.py` (and `training/shared/`, already acted on in US3).
- [x] T061 [US5] Apply T009: if delete, `git rm -r src/models/hrm src/models/hrm_wrapper.py tests/models/test_hrm.py` and drop the `hrm` registration/import from `src/models/__init__.py`; `git rm src/profile_dataloader.py`. Record deleted test counts.
- [x] T062 [US5] Record, without changing, the two `bigcode/starcoder2-15b` hard-codes at `src/olympiad_data/generators/ir_bridge.py:91` and `src/grow_seed_nlp.py:81` in the note (spec §7).
- [x] T063 [US5] Run `docs/specs/01-code-cleanup/contracts/gate.sh`; commit `cleanup step 4: classify remaining src files; record verdicts`.

**Checkpoint**: Step 4 committed.

---

## Phase 8: US6, Step 5, documentation and the final gate (Priority P6)

**Goal**: docs match the tree; the note moves to `implemented/`; the final grep is clean; master fast-forwards.

**Independent test**: `contracts/final-grep.sh` prints 0 hits; `python -c` import of `models` after `CLAUDE.md` edits still passes; §9.3 fully filled.

- [x] T064 [P] [US6] In `CLAUDE.md` delete the "TitanMAC Core" paragraph under Architecture Overview, the `titanmac` bullet under Models, the "Professor Forcing" entry under Key Training Concepts; add one line under Models naming `src/models/norms.py`; grep the Build commands for any deleted flag.
- [x] T065 [P] [US6] Grep `README.md` and `QUICKSTART.md` for every deleted flag and module name (`titans`, `titanmac`, `neural-memory`, `professor`, `mulberry`, `diffusion`, `jepa`, `lagrangian`, `trust-optimizer`, `deep-nested`, `fast-mode`, `hyper-mode`, `student-forcing`, `test-mode`) and remove each mention.
- [x] T066 [US6] Regenerate `documentation/references/stages/` with `./.venv/bin/python scripts/generate_stage_glossary.py`; do not hand-edit; commit the regenerated files.
- [x] T067 [US6] `git mv .agents/notes/proposed/simplification/2026-09-05-dead-code-removal.md .agents/notes/implemented/simplification/2026-09-05-dead-code-removal.md` (create `implemented/simplification/` if absent), set `Status: implemented`, rewrite its sections to Problem / Decision / Alternatives considered / Consequences in present tense, and paste the §9.3 numbers. Keep the inventory note beside it.
- [x] T068 [US6] Fill `docs/specs/01-code-cleanup.md` §9.3 "After Step 5" from `contracts/gate.sh` and run `docs/specs/01-code-cleanup/contracts/final-grep.sh`; it must print 0 hits outside the migration script. Set the spec's Status line to implemented with the date and the Step 5 commit hash.
- [x] T069a [US6] Commit `cleanup step 5: docs follow the deletions`.
- [x] T069b [US6] `git branch -f master feature/new && git push origin feature/new master` (no force-push; master fast-forwards only). The maintainer ran it 2026-09-14: both refs fast-forwarded `9f51b2b..37c135b`, and the 546,210,793-byte LFS object `83fb82dc…` is on the remote (`git lfs push --dry-run origin master` has nothing left to upload).

**Checkpoint**: six commits on `feature/new`, master equal to it, spec §9.3 complete.

---

## Final phase: polish and cross-cutting

- [x] T070 [P] Push a vlt entry to thread `v2-scratchpad-channels` with the six commit hashes, the before/after counts from §9.3, and any deviation from the spec that arose during execution.
- [x] T071 [P] Update the memory file `~/.claude/projects/-mnt-sda1-Projects-00NN-Olympiad-AI/memory/track-b-rl-preparation-curriculum.md` with "Spec 01 executed" and the final commit, so Spec 02 work starts from the right tree.
- [x] T072 Delete the scratchpad copies of `reach.py` and the research reports only after `docs/specs/01-code-cleanup/research.md` has been re-read against the final tree; if a finding was wrong in execution, amend research.md first.

---

## Dependencies

```text
Phase 1 (T001-T006) ──> US1 Step 0 (T010-T031) ──> US2 Step 1 (T032-T037) ──> US3 Step 2 (T038-T054) ──> US4 Step 3 ──> US5 Step 4 ──> US6 Step 5
Phase 2 rulings: T007, T008 ──> US3 (T051, T039);  T009 ──> US5 (T061)
Within US1: T010 before T011/T012 before T013; T014-T016 independent of T017-T023 (different files); T024-T026 independent; T027-T028 after T018-T021; T029-T031 last.
Within US3: T038-T041 first (deletions); T042 before T043-T045; T046 independent; T047-T049 independent of the trainer edits; T050-T052 after T044-T045 and T007; T053-T054 last.
```

Stories are sequential by construction. What is parallel is inside a story (the `[P]` tasks) and the rulings phase.

## Parallel execution examples

- **US1**: T011 + T012 + T025 + T026 in one pass (four files, no shared state); T014 + T015 + T016 as a second pass; T017-T023 must be one editor on `train_olympiad.py`, top-down, re-grepping line numbers after each deletion.
- **US3**: T040 + T041 + T048 in parallel with T042-T045; T046 in parallel with both; T050 can be written while T043 is in progress, since it only needs the new class name.
- **US6**: T064 + T065 in parallel; T066 after them (the glossary reads the tree, not the docs).

## Implementation strategy

- **MVP = US1.** Step 0 alone makes the delete list physically removable (the quarantine proves it) without deleting anything. If the sequence stops there, the tree is smaller only by flags and dead branches, but Steps 1-2 are then mechanical `git rm` with a proven gate.
- **Increment 2 = US1 + US2**: the Titans engine is gone (31,000+ lines) with no behaviour change.
- **Increment 3 = through US3**: the trainer is teacher-forcing only and the Track A checkpoint is migrated; this is the state Spec 02 lands on. US4-US6 are hygiene and can follow at any pace.
- Each story is one commit and one `git revert` away from undone; the pre-cleanup tree is `old/2026-09-05-pre-lean-refactor`.

## Format validation

Every task above starts with `- [ ]`, carries a sequential `T0NN` id, a `[P]` only where the files differ and nothing unfinished is depended on, a `[USn]` label on every story-phase task and none on Setup/Rulings/Final tasks, and names at least one exact path or command. Count: 72 tasks. Per story: US1 22 (T010-T031), US2 6, US3 17, US4 5, US5 4, US6 6; Setup 6, Rulings 3, Final 3.
