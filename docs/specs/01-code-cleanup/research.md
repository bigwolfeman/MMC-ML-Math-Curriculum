# Research: code cleanup (Spec 01), Phase 0

Date: 2026-09-06. Branch `feature/new`, HEAD `7cb34f6`. Four read-only research agents, partitioned by file ownership (A: `train_olympiad.py`, hydra runtime, configs, two test files; B: trainer, model factory, model protocol, checkpoints; C: static import reachability over all 597 tracked `src/*.py`, the unclassified bucket, profiling scripts; D: baselines). Raw reports are in the session scratchpad (`research-{A,B,C,D}-*.md`, `reach.py`, `reach_output.txt`); this file holds the decisions.

Every item below is a NEEDS CLARIFICATION from the spec, or a place where research showed the spec to be wrong. Each has Decision, Rationale, Alternatives considered. Items marked **spec amendment** are applied to `../01-code-cleanup.md` in the same change as this plan, with a dated ledger at the top of the spec.

## R1. The six blockers, confirmed independently

**Finding.** An `ast` walk over every tracked `src/*.py` (agent C's `reach.py`, 597 files) from the kept roots finds exactly the six unguarded module-level edges the spec names (`train_olympiad.py:139,140`, `blueberry_llm.py:22`, `blueberry_layers.py:21`, `model_factory.py:32,33`, `models/__init__.py:46,49`), plus the unguarded lazy import at `train_olympiad.py:3395`. Two more unguarded module-level edges land on `discriminator.py` (`training/__init__.py:62`, `professor_forcing.py:41`); both are already in §3.3 and §5.2. Two lazy `titans_core.opt` imports at `train_olympiad.py:3861` and `:4111` have no `try/except` and will crash rather than fall back once the package is gone; both lie inside Appendix A consumer blocks (3858-3868, 4110-4127) so they are deleted anyway.

**Decision.** Step 0 as specified. No change.

**Alternatives considered.** Trusting the hand sweep. Rejected; the tool costs nothing and found the two unguarded lazy imports the sweep had listed only as consumer blocks.

**Limit.** Static analysis does not see `importlib`/`__import__`. The Step 0 quarantine gate (§3.8) is the dynamic check.

## R2. `--fast-mode`, `--hyper-mode`, `--student-forcing`: delete all three

**Finding.** `train_olympiad.py:4655-4671` and `:5087-5101`: fast mode runs `"professor"` (adversarial) until a stage then `"student"`; hyper mode runs `"teacher"` then `"student"`. Both dispatch to `trainer.train_step_student_forcing` (`:4809-4813`, `:4844-4848`), which Appendix B deletes. Neither has a code path that stays in teacher forcing for a whole run.

**Decision (spec amendment, §3.5).** Delete the whole mutually exclusive group at `:1254-1272` and the `current_forcing_mode` machinery; the only mode is teacher forcing. The spec's "read its consumer and decide" for `--fast-mode` is resolved: delete.

**Alternatives considered.** Re-declaring `--fast-mode` as a standalone flag. Rejected; it would need `train_step_student_forcing` reimplemented.

## R3. `--test-mode` and `create_small_model`: delete together

**Finding.** `model_factory.py:265-309` hard-codes `TitanMACConfig`/`TitanMAC` and always builds a discriminator. Its only caller is `train_olympiad.py:3417` inside `if args.test_mode:` (3415-3421). `args.test_mode` is also read at `:3372` (skips runtime vocab resolution), `:4018` (config echo), `:4041` (forces dummy data), `:4354` (vocab 1000). None of those reads are in Appendix A.

**Decision (spec amendment, §3.3, Appendix A).** Delete `--test-mode` (`:1243`) and all five reads, `create_small_model`, and its call site. `--dummy-data` stays and is the smoke path; the project's documented smoke test already uses `--max-steps 100 --no-wandb`, not `--test-mode`.

**Alternatives considered.** Rewrite `create_small_model` through `ModelRegistry`. Rejected; the flag exists only to build a tiny TitanMAC, and the dummy-data path already covers the "no curriculum" case.

## R4. `forward_with_hidden_states` stays; `forward_free_running` goes

**Finding.** The three loss functions take `(logits, labels, ...)` and use no hidden states. But `_prof_inner_step` (`professor_forcing.py:685-702`, kept by Appendix B) calls `forward_with_hidden_states` unconditionally at `:691`; it is the `OLYMPIAD_TORCH_PROF=1` profiling path. `forward_free_running` has no caller in kept code: after Step 2 the only callers are `tests/models/test_morph_seed.py:307` (`test_shapes_and_mask`) and `scripts/profiling/profile_blueberry*.py`.

**Decision (spec amendment, §5.2).** Keep `forward_with_hidden_states` in the protocol and every wrapper. Remove `forward_free_running` from `models/base.py`, `blueberry_wrapper.py`, `morph_seed_wrapper.py`, `hrm_wrapper.py`, and delete `test_shapes_and_mask` in `tests/models/test_morph_seed.py` with it (counted as a deleted test). The two tests at `:236` and `:247` use `forward_with_hidden_states` and stay.

**Alternatives considered.** Removing both and deleting `_prof_inner_step`. Rejected; the profiling hook is live tooling with no adversarial dependency.

## R5. `eval_step` and `create_professor_forcing_trainer`: no callers, delete

**Finding.** `eval_step` (`professor_forcing.py:1342-1400`) has zero callers in `src/` or `tests/`. `create_professor_forcing_trainer` (`:1668-1741`) is never called by `train_olympiad.py`, which constructs `ProfessorForcingTrainer` directly at `:3924` and `:4130`; its only references are its docstring and the `training/__init__.py` re-export. Its `use_amp` parameter is declared and never used.

**Decision (spec amendment, §5.2, Appendix B).** Delete both instead of rewriting/renaming. The rename table loses the `create_professor_forcing_trainer` row.

**Alternatives considered.** Rewrite `eval_step` as a teacher-forced evaluation "for future use". Rejected; a function with no caller is dead on arrival, and the Track B trainer is a separate module by Spec 02 §8.

## R6. The checkpoint really pickles `ProfessorForcingConfig`; migration is required

**Finding.** `save_checkpoint` (`:1401-1430`) stores `"config": self.config`, the dataclass instance. Loaded on CPU: `checkpoints/morph_seed_d512_warmup_all_v2_newgrammar/final_step_6858801.pt` (559,682,704 bytes) fails `weights_only=True` with `UnsupportedGlobal: olympiad_data.training.professor_forcing.ProfessorForcingConfig`; with `weights_only=False` the `config` value is a `ProfessorForcingConfig(enabled=False, ...)`. The file also carries `discriminator_state_dict` (14 tensors, never trained: `disc_accuracy_ema=0.5`) and discriminator optimizer state, plus `extra_state` (`curriculum_state`, `sampler_state`, `token_budget_state`, `completion_trackers`, milestones, `resolved_training_config`).

**Decision.** §5.3 stands and gains two rules: the migration script also drops `discriminator_state_dict` and the discriminator optimizer state and prints their tensor counts; `load_checkpoint` after the rename tolerates neither (an unmigrated checkpoint fails loudly, per §5.3 rule 2). Step 6,858,801 is the step at which the Track A schedule closed (memory "Schedule Closes at Band 84"), so this file is the Track A baseline candidate. **the maintainer confirms the path** before Step 2 migrates it; the plan records it as the candidate, not the ruling.

**Alternatives considered.** A custom unpickler inside `load_checkpoint` that maps the old class silently. Rejected by §5.3 rule 1; it keeps the old name alive in the loader forever.

## R7. `src/training/` is dead in its entirety; §3.6 edits a file nothing imports

**Finding.** `optimizer_factory.py` and the eleven files of `src/training/shared/` have zero importers in `src/`, `tests/` or `scripts/` outside their own package (agent C's tool, confirmed by direct grep). `train_olympiad.py` builds fused AdamW and `AdEMAMixB1Zero` inline at `:2436-2520`. The four `tests/training/shared/*.py` test functions in `train_olympiad.py` and `professor_forcing.py` by importing them from those modules (`test_config.py:37` is `from train_olympiad import load_config`); the shared package name is a coincidence. `gradient_tools.py:164-170` holds the guarded `weight_spectral` import the spec mentions, in a dead file.

**Decision (spec amendment, §3.6, §5.1, §7).** §3.6 is void. `src/training/` (all of it: `optimizer_factory.py`, `shared/`, `ar/`, `args/`, `curriculum/`, `diffusion/`, `morpheus/`, `__init__.py`) is deleted in Step 2. `tests/training/shared/` stays; it tests kept code. The Step 4 verdict on `training/shared/` is pre-empted by the fact: zero importers, no tests. It is listed for the maintainer as a recommendation with the evidence, and the Step 2 commit waits for his yes on that one directory.

**Alternatives considered.** Keep `optimizer_factory.py` as the future home of optimizer construction. Rejected; moving the inline builder out of `train_olympiad.py` is a refactor with behaviour risk, outside this spec's §1.3.

## R8. `load_config` is duplicated; the live copy is in `train_olympiad.py`

**Finding.** `src/training/shared/config.py:18` and `train_olympiad.py:1754` are byte-identical. The live call is `train_olympiad.py:3330`. The `professor_forcing` flattening is `:1769-1770`. §5.5 named the dead copy.

**Decision (spec amendment, §5.5).** The block-rename edit lands in `train_olympiad.py:1769-1770`; the dead copy is deleted by R7. This is the "one home per fact" rule applied to code.

## R9. Config facts corrected

**Finding.** Thirteen configs carry a `professor_forcing:` block, not twelve: `configs/blueberry_d512_match.yaml:33-34` has `enabled: false` only. The other twelve share a 15-key block: keep `enabled`, `max_grad_norm`; delete `lambda_adv`, `disc_acc_low`, `disc_acc_high`, `disc_acc_ema_decay`, `gumbel_temperature`, `fr_seq_len_ratio`, `disc_hidden_size`, `disc_dropout`, `disc_label_smoothing`, `min_disc_score`, `max_adv_loss`, `adaptive_lambda`, `lambda_decay_at_acc`. `fr_seq_len_ratio` is never read by code. Two adversarial keys live **outside** the block under `training:` in all twelve: `fr_seq_len` (e.g. `olympiad_120m.yaml:103`) and `disc_lr` (`:107`). `blueberry_d512_match.yaml` has one memory key (`use_neural_memory`, `:31`), not two, and no `n_persistent`. No config anywhere names lagrangian, trust, deep_nested, spectral or weight_watcher; mulberry/diffusion keys exist only in `configs/mulberry_88m.yaml`.

**Decision (spec amendment, §3.7, §5.5).** Numbers and key lists replaced by the above. `training.fr_seq_len` and `training.disc_lr` are added to the Step 2 config deletions.

## R10. `test_known_fix_regressions.py`: 34 functions, three buckets

**Finding.** 34 functions, not 35. Of the spec's nine "titans import" functions, seven import `titans_core`/`NeuralMemory`; `test_exclusion_functional_with_mock_model` and `test_transformer_params_are_in_optimizer` (887-974) are self-contained mocks of the `memory_mlp` filter string. A tenth function, `test_forget_gate_not_called_in_update_path` (842-860), reads `src/titans_core/memory/neural_memory.py` by path and will raise `FileNotFoundError` after Step 1. The range for `test_reset_memory_does_change_mlp_weights_functional` is 395-425, not 395-457. Ten source-text tests assert blocks Appendix A deletes (2846-2867, 3031-3047, 3097-3105, 3681-3699, 3586-3590, 4090-4098, 5060-5066). Fourteen tests (T1 bf16/GradScaler 5, T4 LR-scheduler resume 4, T5 AnswerTokenWeighter 5) touch nothing on the delete list.

**Decision (spec amendment, §4).** Step 0 deletes the ten source-text tests and the two mock-filter tests (their subject dies in Step 0); Step 1 deletes the seven import tests and the one path-reading test. Fourteen remain. Deleted-test counts per step: Step 0 = 12, Step 1 = 8 (plus `test_spectral_metrics.py` whole), Step 2 = 1 (`test_shapes_and_mask`) plus `conftest_pipeline.py` (R11).

## R11. `conftest_pipeline.py` is dead fixture code

**Finding.** `trainer_and_model` (constructs a discriminator) and `curriculum_system` have zero consumers anywhere under `tests/`.

**Decision (spec amendment, §5.2).** Delete the file in Step 2 instead of editing its import.

## R12. `resolve_professor_forcing_enabled` lives in `train_olympiad.py`

**Finding.** Defined at `train_olympiad.py:1942-1950`; imported by `tests/training/test_hydra_stage1_runtime.py:17` and called once at `:75-77` against `flatten_training_config(_resolved())`. Nothing in that file exercises a non-teacher `forcing` value. `hydra_runtime.py` derives exactly one delete-list key, `no_professor_forcing` (`:174`).

**Decision (spec amendment, §5.2 table).** The row moves from "deleted symbol in the renamed module" to "deleted from `train_olympiad.py`". The test rewrite: drop the import at `:17`, replace `:75-77` with an assertion on the flattened `forcing` handling, add a negative test that `forcing: professor` raises `ValueError` from `hydra_runtime`.

## R13. Step 0 boundary for the trainer construction blocks

**Finding.** §3.5 lists 3877-3906 and 3924-3931 (trainer wiring) under Step 0's PF group, but `ProfessorForcingTrainer` must survive until the Step 2 rename or Step 0 has no trainer.

**Decision (spec amendment, §3.5).** In Step 0, within those blocks, delete only the discriminator construction (3538-3561), the adversarial arguments to the config (the `lambda_adv`/`disc_*`/`gumbel`/`fr_seq_len` keys at 3898-3913 and the dict rebuild at 4014-4016), and the display lines (521, 539-541, 595). The `ProfessorForcingTrainer(...)` calls at 3924 and 4130 stay, with `enabled=False`, until Step 2 renames them.

## R14. Appendix A.2 has line drift; A.1 and A.3 are exact

**Finding.** ~60 spot checks: A.1 and A.3 exact. A.2: `--meta-update-freq`, `--no-accuracy-signal`, `--weight-watcher-freq`, `--fr-seq-len`, `--lambda-adv` off by 1-3; `--memory-forget-hidden` through `--memory-eta-fixed` off by 5-12 (rewrapped help strings). `memory_group` start/end (1494-1729) exact.

**Decision (spec amendment, Appendix A header).** Flags are located by name (`grep -n -- "--flag-name"`), never by A.2's line number; A.2 keeps its numbers as a reading aid with that warning.

## R15. Profiling scripts

**Finding.** Only `scripts/profiling/profile_hrm.py:57-79` constructs a discriminator/trainer. `profile_blueberry.py` and `profile_blueberry_compiled.py` call `model.forward_free_running()` on a bare registry model; no trainer.

**Decision (spec amendment, §5.1).** All three are deleted in Step 2: `profile_hrm.py` for the discriminator, the two blueberry scripts because R4 removes the method they profile. The live profiling tool is `scripts/profiling/attach_profiler.py`, which none of the three touch.

**Alternatives considered.** Rewrite the blueberry scripts over plain `forward`. Rejected; they would then measure a different thing under the same name.

## R16. The unclassified bucket, facts for Step 4

| Path | Last commit | Importers in kept code | Tests | Config selects it |
|---|---|---|---|---|
| `src/models/hrm/` | 2026-01-12 / 01-17 | registry only (`@ModelRegistry.register("hrm")`) | `tests/models/test_hrm.py` | none |
| `src/training/shared/` (11 files) | see agent C report | none (R7) | none (the `tests/training/shared/` files test `train_olympiad.py`) | n/a |
| `src/profile_dataloader.py` | see agent C report | none | none | n/a |

`hrm` needs the maintainer's verdict as the spec says; it is registered and tested, and nothing selects it. `training/shared/` is recommended for deletion (R7). `profile_dataloader.py` is recommended for deletion (zero importers, zero tests); both recommendations wait for his word at Step 4, and the R7 deletion of `training/shared/` inside Step 2 waits for it too.

## R17. Root checkpoint directories are untracked

**Finding.** `checkpoint-blueberry-stage-2/` (1.4 GB) and `checkpoint-grokked-format-titanmac/` (2.9 GB): zero tracked files. `specs/` 8 files / 316 KB; `diagnostics/` 7 files / 52 KB; `long-term-memory-experiment/` 23 files / 332 KB.

**Decision.** Step 3 has nothing to `git rm` for the two checkpoint directories; they move to the §6.3 disk list. **`checkpoint-blueberry-stage-2/final_step_261201.pt` is the artifact the §3.1 strict-load verification uses; it must not be deleted from disk before Step 0's gate has run.** The `generator_state_dict` there has 243 tensors under the `model.` prefix with 97 `*.scale` keys (RMSNorm's parameter name), which is what the strict load checks.

## R18. Baselines

Taken 2026-09-06 at `7cb34f6` (agent D ran the two pytest commands; the rest were taken in the main session). The implementer re-takes them per spec §2.1 if HEAD has moved under `src/`, `tests/`, `configs/` or `scripts/` before Step 0.

| Measure | Value at `7cb34f6` (2026-09-06) | Command |
|---|---|---|
| Gate-suite pytest | 5516 passed, 0 failed, 1 xfailed, 49 warnings, 156.47 s | `./.venv/bin/python -m pytest tests/generators tests/rl tests/vocab tests/training tests/ir tests/certification -q -p no:cacheprovider` |
| Whole-tree collection | 6465 tests collected, 0 collection errors, 21 test directories | `./.venv/bin/python -m pytest tests -q --co -p no:cacheprovider` |
| `train_olympiad.py --help` | exit 0, 443 lines, 120 flags | `./.venv/bin/python src/train_olympiad.py --help`; flags = lines matching `^  --` |
| `src/` tracked Python | 306,145 lines | `git ls-files src \| grep '\.py$' \| xargs wc -l` |
| Python / torch / pytest | 3.11.14 / 2.11.0.dev20260130+cu128, CUDA available / 9.0.2 | `./.venv/bin/python -c "import sys, torch, pytest; ..."` |
| Track A baseline candidate | `checkpoints/morph_seed_d512_warmup_all_v2_newgrammar/final_step_6858801.pt`, 559,682,704 bytes, mtime 2026-07-31 02:44 | `ls -l` |
| Blueberry strict-load input | `checkpoint-blueberry-stage-2/final_step_261201.pt`, 1,418,144,499 bytes, mtime 2026-02-11 20:56 | `ls -l` |

The gate suite has no failing test at baseline, so any failure after a step is new. "0 collection errors" is the pytest summary line; 35 test ids merely contain the word "error".

## Constitution sources

The repo has no `.specify/memory/constitution.md`, no root `AGENTS.md` and no `docs/constitution.md`. The gates in `plan.md` derive from: the No-Theater rule and the "no guards, no stubs, cite the gate" prohibitions (global `CLAUDE.md`); the frontier freeze and the "two consumers" rule (project `CLAUDE.md`); Spec 01 §1.3. Filling a project constitution is flagged in `plan.md` as a gap, not done here; it is the maintainer's document.
