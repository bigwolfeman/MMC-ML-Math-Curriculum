# Spec 01: code cleanup before Track B

Status: implemented 2026-09-14, six commits on `feature/new` ending at `dcf94c5`. Confirmed with the maintainer on 2026-09-05.

Owner: the maintainer. Author: Claude. Every line number below was measured on `feature/new` at commit `5576411` on 2026-09-05. Re-measure before editing if the file has changed; the numbers are anchors, not instructions to edit blind.

Decision record: [dead-code removal note](../../.agents/notes/implemented/simplification/2026-09-05-dead-code-removal.md).
Evidence: [verified inventory](../../.agents/notes/proposed/simplification/2026-09-05-dead-code-inventory.md).
Frozen snapshot before any deletion: branch `old/2026-09-05-pre-lean-refactor` at `b90a3e0`, on origin.
Follows: [Spec 02, Track B](02-track-b-curriculum-and-rl.md), which lands on the cleaned tree.
Plan: [01-code-cleanup/plan.md](01-code-cleanup/plan.md), with the research that produced the amendments below in [01-code-cleanup/research.md](01-code-cleanup/research.md) and the gate scripts in [01-code-cleanup/contracts/](01-code-cleanup/contracts/).

### Amendments 2026-09-06 (from the plan research; each is applied in place below)

| # | Section | What changed | Research item |
|---|---|---|---|
| A1 | §3.3, App. A | `create_small_model` is TitanMAC-only; it, `--test-mode` and the flag's five reads are deleted together | R3 |
| A2 | §3.5 | `--fast-mode`, `--hyper-mode`, `--student-forcing` all end in the deleted student-forcing step; the whole mode group is deleted | R2 |
| A3 | §3.5 | Step 0 keeps the `ProfessorForcingTrainer(...)` calls at 3924 and 4130; only discriminator construction and adversarial arguments go in Step 0 | R13 |
| A4 | §3.6, §5.1, §7 | `src/training/` has no importer at all (`optimizer_factory.py`, `shared/`, everything); §3.6 is void and the package is deleted whole in Step 2, pending the maintainer on `shared/` | R7 |
| A5 | §3.7, §5.5 | 13 configs carry `professor_forcing:`, not 12; `training.fr_seq_len` and `training.disc_lr` sit outside the block; `blueberry_d512_match.yaml` has one memory key | R9 |
| A6 | §4 | `test_known_fix_regressions.py` has 34 functions: 12 die in Step 0 (10 source-text, 2 mock-filter), 8 in Step 1 (7 imports, 1 path read), 14 stay | R10 |
| A7 | §5.2, App. B | `eval_step` and `create_professor_forcing_trainer` have no callers; deleted, not rewritten or renamed | R5 |
| A8 | §5.2 | `forward_with_hidden_states` stays (used by the kept `_prof_inner_step`); `forward_free_running` is removed with one morph_seed test | R4 |
| A9 | §5.2 | `tests/training/conftest_pipeline.py` has no consumer; deleted whole | R11 |
| A10 | §5.2 | `resolve_professor_forcing_enabled` is defined in `train_olympiad.py:1942-1950`, not in the trainer module | R12 |
| A11 | §5.3 | the checkpoint pickles the config class and carries an untrained discriminator state; the migration drops both; baseline candidate named | R6 |
| A12 | §5.5 | the live `load_config` is `train_olympiad.py:1754`; the `src/training/shared/config.py` copy is dead and deleted by A4 | R8 |
| A13 | §5.1 | all three profiling scripts are deleted (two use the removed `forward_free_running`) | R15 |
| A14 | §6.1 | the two root checkpoint directories have zero tracked files; disk cleanup only, and the blueberry one is a Step 0 gate input | R17 |
| A15 | App. A | A.2 flag line numbers drifted 1-12 lines; locate flags by name | R14 |

---

## 0. Reading guide

| Section | Owns |
|---|---|
| 1 | Purpose, scope, what this spec does not do |
| 2 | Baseline and gates that every step must pass |
| 3 | Step 0: sever the core from the delete list (the only edits to kept files) |
| 4 | Step 1: delete the Titans engine and its dependents |
| 5 | Step 2: remove the adversarial, student-forcing, JEPA and diffusion paths; rename the loader |
| 6 | Step 3: delete root and script clutter, archive `specs/` |
| 7 | Step 4: classify the 107 unclassified files |
| 8 | Step 5: documentation |
| 9 | Commit plan, rollback, acceptance |
| A | Full line-anchored surgery map for `train_olympiad.py` |
| B | Full function map for `professor_forcing.py` |

---

## 1. Purpose and scope

### 1.1 Purpose

Remove the code that served the dropped research hypotheses (Titans neural memory, learned and physics-inspired optimizers, adversarial and free-running training, JEPA, discrete diffusion) and the superseded `src/training/` framework, without changing the behaviour of anything the curriculum, certification, RL and seed-model paths still use.

Measured on the delete list: 164 tracked Python files, 62,543 lines, of 306,145 under `src/` (`git ls-files src | grep '\.py$' | xargs wc -l`, re-measured 2026-09-05; the inventory's 306,169 came from a different file walk and is superseded). The core set is 326 files, 210,437 lines. 107 files, 33,189 lines, are unclassified and get a verdict in Step 4.

### 1.2 Order is dictated by six blockers

The 2026-08-28 audit's order deletes `src/titans_core/` first. That breaks the core at import time in six places. This spec severs those first (Step 0), verifies the core imports with the delete list renamed away, and only then deletes.

| # | Core file | Import | Guarded |
|---|---|---|---|
| 1 | `src/train_olympiad.py:139` | `from titans_core.config import TitanMACConfig` | no |
| 2 | `src/train_olympiad.py:140` | `from titans_core.models.titanmac import TitanMAC` | no |
| 3 | `src/models/blueberry/blueberry_llm.py:22` | `from titans_core.blocks.norms import RMSNorm` | no |
| 4 | `src/models/blueberry/blueberry_layers.py:21` | `from titans_core.blocks.norms import RMSNorm` | no |
| 5 | `src/olympiad_data/training/model_factory.py:30-33` | `sys.path.insert` plus two `titans_core` imports | no |
| 6 | `src/models/__init__.py:46,49` | `titanmac_wrapper`, `mulberry` | no (the `titans_jepa` and `morph_seed` imports at `:52-58` and `:60-72` are guarded) |

Correction to the note: the surgery map found `models/__init__.py` is not an import-time blocker for `train_olympiad` itself because the registry resolves lazily at `:184-188`; it is a blocker for anything that imports the `models` package, which includes the RL adapter and every test that touches a model. It stays in Step 0.

A seventh, unguarded lazy import inside `main()` was found that neither note lists: `train_olympiad.py:3395` `titans_core.attn.windowed_attention`. It goes in Step 0.

### 1.3 What this spec does not do

- No generator, oracle, curriculum config, dataset, tokenizer or RL behaviour changes. If a test in a kept area fails after a step, that is a defect in the step, not a reason to edit the kept area.
- No `try/except ImportError` guards around removed imports. A deleted dependency is a deleted import.
- No deletion of `professor_forcing.py` as a file. It owns the checkpoint loader and `TrainingBatch`; it is cut down and renamed (§5.2).
- No disk cleanup of gitignored directories (`checkpoints/` 442 GB, `experiments/` 29 GB, `scratchpad/` 64 MB, `profile_trace.json` 114 MB, root `*.log`). Those are not git changes. They are listed in §6.3 as a separate housekeeping task for the maintainer.
- No re-indexing of `vlt coderag`. Recommended before Step 4; not required by this spec.

---

## 2. Baseline and gates

### 2.1 Baseline, taken before Step 0

```
./.venv/bin/python -m pytest tests/generators tests/rl tests/vocab tests/training tests/ir tests/certification -q --co -q | tail -1
```

Measured 2026-09-05: `5517 tests collected in 1.60s`, zero collection errors. Collection is not a pass count. Before Step 0 the implementer runs the same directories without `--co`, records the pass/fail/skip counts and the commit, and writes them into §9.3 of this document. Every later gate compares against those numbers, not against collection.

Also record:

```
./.venv/bin/python src/train_olympiad.py --help | wc -l
git ls-files src | grep '\.py$' | xargs wc -l | tail -1
./.venv/bin/python -m pytest tests -q --co 2>&1 | tail -3
```

The second command gives 306,145 (the `'src/**/*.py'` glob form misses files at one directory depth and reports 296,812; do not use it). The third collects every one of the 21 test directories, not only the six gate directories, and records the collection-error count; a later step may not raise it. Errors that exist at baseline are listed in §9.3 by file so a new one is distinguishable.
### 2.2 Gate after every step

1. `./.venv/bin/python -c "import sys; sys.path.insert(0,'src'); import models, train_olympiad, olympiad_data.training, olympiad_data.rl"` exits 0.
2. The pytest run of §2.1 reports the baseline pass count minus the tests this step deleted, and zero new failures. The deleted-test count is stated in the step's commit message.
3. `./.venv/bin/python src/train_olympiad.py --help` exits 0 and lists none of the flags the step removed (grep for each flag name).
4. `./.venv/bin/python -m pytest tests -q --co 2>&1 | tail -3` reports no more collection errors than the baseline, and no error names a kept module.
5. `git status` clean after the commit.
6. **`docs/specs/01-code-cleanup/contracts/equivalence.sh` exits 0** (added 2026-09-13). It re-generates the curriculum's output and compares it, digest by digest, against the baseline frozen at `9f51b2b` in `01-code-cleanup/equivalence/`: 16 problems per stage from the raw generator and 16 rows of token ids through the full `ShardManager` path over 1,208 stages; every `StageConfig` field and the lookback graph; and a strict load plus fixed forward pass of the MORPH seed checkpoint at step 13,811,201. Gates 1-5 prove the tests still pass. This one proves §1.3's promise that curriculum output did not move. A step that fails it is a defect in the step; the baseline is not re-taken to make it pass. Scope and limits: `01-code-cleanup/equivalence/README.md`.

### 2.3 Final gate, after Step 5

```
grep -rn "titans_core\|titanmac\|titans_jepa\|mulberry\|morpheus\|professor_forcing\|ProfessorForcing\|discriminator\|lagrangian\|snell_optimizer\|trust_optimizer\|deep_nested\|dmgd\|train_diffusion" src tests configs scripts --include='*.py' --include='*.yaml' --include='*.sh'
```

returns nothing except `scripts/migrate_checkpoint_trainer_config.py` (§5.3) and the string literal inside it. This is achievable only because (a) `teacher_forcing.py` does not hold the old class path: its loader detects an old checkpoint by catching the unpickling error that names the missing module, not by matching a literal (§5.3 rule 2); and (b) `hydra_runtime.py` stops deriving `no_professor_forcing` in Step 0 (§3.5). If the implementer finds a third hit that must stay, the allowlist is amended here with the reason, not silently. `src/` tracked Python drops by at least 62,543 lines. `src/train_olympiad.py --help` output shrinks by the flag count in Appendix A.

**Amendment A16 (2026-09-14, during Step 2): the raw pattern over-matches, and the allowlist grows by three categories.** Run as written it returns 20 hits at Step 2, of which exactly zero are surviving dead code. `contracts/final-grep.sh` now encodes the corrected rule; the categories and their reasons:

1. **The rename rejection in `src/train_olympiad.py::load_config`.** T047 requires a config that still carries `professor_forcing:` to raise a `ValueError` naming the rename. A check for a key cannot be written without the key. The spec asks for both this and a zero-hit grep, so one of them has to bend; the check is the one with a user-visible purpose.
2. **Negative tests that assert a name is gone.** `tests/training/shared/test_config.py` (the `professor_forcing:` block raises), `tests/training/test_hydra_stage1_runtime.py` (`no_professor_forcing` is absent from the flattened config, and `forcing: professor` raises), `tests/models/test_morph_seed.py` (`test_no_titanmac_attrs`, `test_create_with_titanmac_junk_kwargs`). Deleting these hits means deleting the tests that prove the deletion held.
3. **`discriminator` as an ordinary English word in curriculum content.** `configs/atoms/discrete_algebra.yaml`, `configs/atoms/foundations_and_elementary_algebra.yaml`, `src/olympiad_data/generators/proof_machinery_b3a.py`, `scripts/audit_magic_steps.py`, `tests/certification/test_{ir_trace_oracle,mixed_oracles}.py` all use it to mean "the fact that tells two cases apart". The pattern is narrowed to the code identifiers that were actually deleted: `ProfessorForcingDiscriminator`, `discriminator_state_dict`, `disc_optimizer`, `create_discriminator`, `training.discriminator`, `from .discriminator`.

Everything else the sweep found at Step 2 was real and was fixed, not allowlisted: `src/models/registry.py` and `src/olympiad_data/training/config.py` still named `titanmac` in docstrings and in a live default (`model_type: str = "titanmac"`).

---

## 3. Step 0: sever the core from the delete list

All edits in this step touch files that stay. Commit as one commit: `cleanup step 0: sever core from Titans, optimizers and adversarial paths`.

### 3.1 Move `RMSNorm`

`src/titans_core/blocks/norms.py:12-96` defines `RMSNorm` (`__init__` at 42-51, `forward` at 53-96) with only `torch`/`torch.nn` dependencies and an inline `warnings` import at 90.

1. Create `src/models/norms.py` containing that class verbatim, module docstring stating its origin.
2. `src/models/blueberry/blueberry_llm.py:22` and `blueberry_layers.py:21`: `from models.norms import RMSNorm` (match the import style those files use for other `models` modules; if they use relative imports, `from ..norms import RMSNorm`).
3. Weight names do not change: the class is moved, not renamed, and `nn.Module` state-dict keys depend on attribute names, not class paths. Verify by loading an existing blueberry checkpoint through `ModelRegistry.create("blueberry", ...)` and calling `load_state_dict(strict=True)`.

The other importers of `titans_core.blocks.norms` (`mulberry_layers.py:28`, the `titans_core` and `titans_jepa` internals, the five duplicates under `src/models/titans_core/`) are all on the delete list and are not edited.

### 3.2 `src/models/__init__.py`

Delete line 46 (`from .titanmac_wrapper import create_titanmac, TitanMACWrapper`), line 49 (`from .mulberry import MulberryWrapper, create_mulberry`), the guarded block at 52-58 (`titans_jepa`), and the corresponding `__all__` entries at 82 and 84. Keep the guarded `morph_seed` block at 60-72 as it is; this spec does not judge that guard.

### 3.3 `src/olympiad_data/training/model_factory.py`

Delete lines 30-33 (`sys.path.insert` and the two `titans_core` imports) and the bodies that use them: 79-99, 135-163, 195-263, 265-310. `create_discriminator` at 165-194 dies with Step 2 but is deleted here because it imports `discriminator` at line 34. `create_small_model` (265-309) hard-codes `TitanMACConfig`/`TitanMAC` and always builds a discriminator; it is TitanMAC-only (A1). Delete it. Its only caller is `train_olympiad.py:3417` inside `if args.test_mode:` (3415-3421); delete the `--test-mode` flag (1243) and its other four reads at 3372, 4018, 4041 and 4354 with it. `--dummy-data` remains the no-curriculum smoke path.

`src/olympiad_data/training/__init__.py`: delete the discriminator imports at 62-65, the `model_factory` re-exports at 93-103 that no longer exist, and the `__all__` entries at 124-125 and 144-147 that name them.

### 3.4 `src/train_olympiad.py`, imports

Delete lines 139-140. In the `from olympiad_data.training import (...)` block at 107-119, delete `ProfessorForcingDiscriminator` (109) and `create_olympiad_model` (112). Delete the JEPA lazy-loader globals and `load_jepa_components()` at 243-273. Delete the unguarded lazy import at 3395 and the block that uses it.

### 3.5 `src/train_olympiad.py`, flags and consumers

Delete every flag and consumer block in Appendix A. The appendix is the contract; this section summarizes the groups.

| Group | Flags | Consumer blocks |
|---|---|---|
| Neural memory (`memory_group`, 1494-1730 entire) | `--use-neural-memory/--no-neural-memory`, `--titans-variant`, `--n-memory-layers`, `--memory-theta-lr`, `--segment-size`, `--n-memory-tokens`, `--memory-forget-hidden`, `--memory-decay-hidden`, `--d-memory`, `--use-triton/--no-triton`, `--enable-test-time-memory/--no-test-time-memory`, `--memory-warmup-steps`, `--memory-rampup-steps`, `--memory-loss-weight`, `--memory-alpha-min`, `--memory-alpha-max`, `--memory-surprise-scale`, `--memory-eta-fixed`, `--memory-gate-max` | 2835-2841, 2846-2867, 3031-3047, 3097-3105, 3131-3132, 3439-3484, 3505, 3512, 3516-3519, 3586-3590, 3681-3699, 3741-3856, 4064, 4071, 4090-4098, 5060-5066, 5381-5384, 5592-5594 |
| Deep nested / CMS / spectral | `--use-deep-nested-optimizer` (1003), `--use-cms` (1008), `--meta-update-freq` (1012), `--no-accuracy-signal` (1018), `--spectral-analysis` (1024) | 2582-2586, 2616-2623, 2630, 3568, 3646-3680, 4086, 4110-4127, 5166-5170, 5340-5341, 5618-5621, 5680-5688 |
| Trust optimizer | `--trust-optimizer` (1030), `--trust-min-lr` (1035), `--trust-max-lr` (1041), `--trust-warmup-steps` (1047), `--trust-alignment-decay` (1053), `--trust-decay` (1059) | 3569, 3613-3644, 5692-5705 |
| Lagrangian | `--lagrangian-optimizer` (1066) and the five sub-flags at 1071, 1077, 1083, 1088, 1094 | 3570, 3572-3611, 5706-5716; the comment at 4694 |
| Weight watcher | `--weight-watcher` (1100), `--weight-watcher-freq` (1106) | 3858-3868, 5718-5722 |
| Professor forcing | `--no-professor-forcing` (1138), `--fr-seq-len` (1144), `--lambda-adv` (1152), `--disc-acc-low` (1155), `--disc-acc-high` (1161), `--gumbel-temp` (1167), `--disc-lr` (962) | 521, 539-541, 595, 1942-1951, 3538-3543, 3549-3552, 3561, 3877-3906, 3924-3931, 4014-4016, 4130-4136 |
| Student / hyper mode | `--student-forcing` (1256), `--hyper-mode` (1268), the mutually exclusive group opened at 1254 | 4629-4685, 4785-4847, 5087-5104 |
| JEPA (selected by `model: titanjepa`, no flag) | none | 2529-2650 (`train_step_jepa`), 3412-3413, 3524-3535, 3545-3552, 3681-3686, 3870-3876, 3935-3950, 4087-4089, 4128-4148, 4303-4322, 4349, 4629-4652, 4678-4696, 4731-4759, 4785-4805, 5129, 5183-5198, 5770-5860, 6023-6070 |

`--fast-mode` (1261), `--hyper-mode` (1268) and `--student-forcing` (1256) share the mutually exclusive group at 1254. Decided (A2): all three are deleted. Fast mode runs adversarial forcing until a stage and then student forcing (4655-4671, 5087-5101); hyper mode runs teacher forcing and then student forcing; both dispatch to `train_step_student_forcing` (4809-4813, 4844-4848), which Appendix B deletes. The `current_forcing_mode` variable and its switch at graduation go with them; the only mode is teacher forcing.

Step 0 boundary for the trainer wiring (A3): within 3877-3931 and 4014-4016 delete the discriminator construction (3538-3561), the adversarial arguments to the trainer config (3898-3913) and the dict rebuild at 4014-4016, and the display lines at 521, 539-541, 595. The `ProfessorForcingTrainer(...)` calls at 3924 and 4130 stay, with `enabled=False`, until Step 2 renames them; otherwise Step 0 has no trainer.

`--no-professor-forcing` is the flag that selects plain teacher forcing today. After Step 2 there is only teacher forcing. Delete the flag and make its `True` branch the only code path. `hydra_runtime.py:174` derives the CLI key `no_professor_forcing` from `trainer.forcing == "teacher"` and `:189` pops `forcing`. In this step delete the derivation at 174 (the flag it feeds is gone), keep the pop at 189, and add a validation before it: `forcing: teacher` is accepted, any other value raises `ValueError` naming the key, so an old config that says `forcing: professor` fails loudly. The key `no_professor_forcing` then appears nowhere, which is what §2.3 requires.

### 3.6 `src/training/optimizer_factory.py` (void, A4)

Nothing imports this file. `train_olympiad.py` builds fused `AdamW` and `AdEMAMixB1Zero` inline at 2436-2520 and never touches `optimizer_factory.py`; the same is true of every file under `src/training/shared/`. No edit here; the whole `src/training/` package is deleted in Step 2 (§5.1). The `neural_memory.memory_mlp` parameter filter that matters is the one in `train_olympiad.py` at 3681-3699, already in Appendix A.

### 3.7 Configs

`configs/olympiad_120m.yaml`: delete `n_persistent` (23), lines 39-46 (`use_neural_memory`, `enable_test_time_memory`, `memory_theta_lr`, `memory_gate_max`, `memory_alpha_max`, `memory_surprise_scale`, `memory_warmup_steps`, `memory_rampup_steps`), and the tag at 172. `configs/blueberry_d512_match.yaml:31`: delete `use_neural_memory` (its only memory key; line 33 is the `professor_forcing:` header, A5). `configs/mulberry_88m.yaml` is deleted whole in Step 2.

The `professor_forcing:` blocks (in `olympiad_120m.yaml:51-92` and the eleven `morph_seed_*` configs) are not touched in this step. The `--lambda-adv` and sibling flags still exist until Step 2, and `tests/training/shared/test_config.py:179-186` asserts that `professor_forcing.lambda_adv` flattens to the top level, so editing the block here would fail the Step 0 gate. The block edit and rename are wholly in §5.5.

### 3.8 Step 0 gate

Before committing, rename the delete list out of the way and prove the core imports without it:

```
mv src/titans_core /tmp/claude-1000/step0-quarantine/titans_core
mv src/models/titans_core /tmp/claude-1000/step0-quarantine/models_titans_core
mv src/titans_jepa /tmp/claude-1000/step0-quarantine/titans_jepa
mv src/models/mulberry /tmp/claude-1000/step0-quarantine/mulberry
./.venv/bin/python -c "import sys; sys.path.insert(0,'src'); import models, train_olympiad, olympiad_data.training, olympiad_data.rl"
```

Then move them back, run the §2.2 gate, commit. The quarantine proves Step 1 is safe before it runs.

---

## 4. Step 1: delete the Titans engine and its dependents

Commit: `cleanup step 1: delete Titans engine, duplicates, JEPA, memory diagnostics`.

`git rm -r` the following:

| Path | Files | Lines |
|---|---|---|
| `src/titans_core/` | 43 | 16,575 |
| `src/models/titans_core/` | 41 | 14,452 |
| `src/titans_jepa/` | 21 | 8,002 |
| `src/models/titanmac_wrapper.py` | 1 | 323 |
| `long-term-memory-experiment/` | 23 tracked | 2,171 Python |
| `src/training/ar/memory_health.py` | 1 | 86 |
| `src/benchmark_triton_attention.py` | 1 | 664 |
| `src/profile_backward.py` | 1 | 495 |
| `diagnostics/debug_neural_memory.py` | 1 | 87 |
| `scripts/memory_ablation_examples.sh`, `scripts/verify/VERIFY-MEMORY-FIX.sh`, `scripts/verify/VERIFY-FIXES.sh` | 3 | shell |
| `scripts/profile_memory.py`, `scripts/profile_training.py`, `scripts/nsys_profile.py`, `scripts/detailed_profile.py` | 4 | all import `titans_core` at 50-51, 45-52, 16-17, 41-42 |
| `documentation/lagrangian-optimizer.md` | 1 | 177 |
| `tests/standalone/test_spectral_metrics.py` | 1 | 308 (imports `src.titans_core.opt.*` at 15-16) |

`tests/training/test_known_fix_regressions.py` has 34 functions (A6), in three buckets:

- **Step 1 deletes 8:** the seven that import `titans_core`/`NeuralMemory`: `test_reset_momentum_clears_buffers_not_weights_functional` (356-394), `test_reset_memory_does_change_mlp_weights_functional` (395-425), `test_compute_surprise_alpha_exists` (723-735), `test_high_surprise_gives_higher_alpha` (736-768), `test_low_surprise_gives_lower_alpha` (769-800), `test_alpha_stays_within_min_max_bounds` (801-825), `test_degenerate_loss_falls_back_to_alpha_min` (826-841); plus `test_forget_gate_not_called_in_update_path` (842-860), which reads `src/titans_core/memory/neural_memory.py` by path and raises `FileNotFoundError` once the directory is gone.
- **Step 0 deletes 12:** the ten source-text assertions against blocks Appendix A deletes (memory save/restore 2846-2867 and 3031-3047, test-time memory 3097-3105, the parameter filter 3681-3699, 3586-3590, 4090-4098, memory health 5060-5066), and the two mock-filter tests `test_exclusion_functional_with_mock_model` (887-929) and `test_transformer_params_are_in_optimizer` (930-974), which replicate the `memory_mlp` filter string inline and become meaningless when the real filter goes in Step 0.
- **14 stay:** T1 bf16/GradScaler (5), T4 LR-scheduler resume (4), T5 AnswerTokenWeighter (5). None touches the delete list.

Rule: a test that asserts deleted behaviour is deleted in the same commit and counted; a test that asserts retained behaviour and fails is a defect in the step and is fixed there, never by editing the test. The file's line 44 holds a path literal to `professor_forcing.py`; update it in Step 2.

Gate: §2.2.

---

## 5. Step 2: remove the adversarial, student-forcing, JEPA and diffusion paths

Commit: `cleanup step 2: teacher forcing only; delete diffusion, morpheus, legacy training framework`.

### 5.1 Deletions

| Path | Files | Lines | Notes |
|---|---|---|---|
| `src/models/mulberry/` | 6 | 962 | unguarded import removed in Step 0 |
| `configs/mulberry_88m.yaml` | 1 | 123 | its `"diffusion"` key at 93 is the last diffusion config reference |
| `src/train_diffusion.py` | 1 | 689 | zero importers |
| `src/training/diffusion/` | 5 | 483 | |
| `src/training/ar/` | 7 | 481 | `forcing_modes.py`, `jepa.py`, `eval_metrics.py`, `generation.py` and the package |
| `src/training/args/` | 5 | 224 | |
| `src/training/curriculum/` | 6 | 1,116 | not the core `olympiad_data/curriculum/`; name collision only |
| `src/training/morpheus/` | 24 | 16,064 | includes `curriculum_plugins/` (5 files, 3,889 lines, zero importers) and `dataset_validation.zip` (207 KB) |
| `src/training/optimizer_factory.py`, `src/training/shared/` (11 files), `src/training/__init__.py` | 13 | | zero importers anywhere (A4); `tests/training/shared/*.py` stay because they test `train_olympiad.py` and `professor_forcing.py` by name coincidence, not this package. The `shared/` deletion waits for the maintainer's word (§7). |
| `src/olympiad_data/training/discriminator.py` | 1 | 272 | |
| `src/train_curriculum.py` | 1 | 420 | zero importers |
| `scripts/profiling/profile_hrm.py`, `profile_blueberry.py`, `profile_blueberry_compiled.py` | 3 | | `profile_hrm.py:57-79` constructs the discriminator; the two blueberry scripts call `forward_free_running`, removed by A8. All three deleted (A13). The live profiler is `scripts/profiling/attach_profiler.py`. |
| `tests/training/conftest_pipeline.py` | 1 | | its fixtures `trainer_and_model` and `curriculum_system` have no consumer (A9) |
| `test_shapes_and_mask` in `tests/models/test_morph_seed.py` (301-) | 1 test | | the only test of `forward_free_running` (A8); the two `forward_with_hidden_states` tests at 236 and 247 stay |

What remains of `src/training/` after this step: nothing.

### 5.2 `professor_forcing.py` becomes `teacher_forcing.py`

Rename the file with `git mv` so history follows. Then cut it down by Appendix B:

Keep (a) types and checkpoint I/O, (b) the teacher-forced step and loss, and delete (c) adversarial, (d) student forcing, (e) memory loss.

Concretely, delete: line 41 (discriminator import); `ProfessorForcingConfig` fields 173-215 (adversarial) while keeping `enabled` (171), `max_grad_norm` (193), `ce_chunk_elems` (200), `sharp_logits`, `focal_gamma`, `margin*` (217-222); `get_training_mode` 598-614; the discriminator half of `step_optimizers` 668-678; 845-849 (memory loss); 863-938 (free-running, discriminator scores, adversarial loss); 940-962 (discriminator accuracy EMA); 1075-1092 (discriminator backward); 1097-1105 (PF-only cache clear); 1136-1141 (PF metrics); 1155-1341 (`train_step_student_forcing`); `eval_step` 1342-1400 whole (it has no caller in `src/` or `tests/`, A7); `create_professor_forcing_trainer` 1668-1741 whole (never called: `train_olympiad.py` constructs the trainer directly at 3924 and 4130, and the only other reference is the `training/__init__.py` re-export, which goes too, A7).

Rename symbols and update every importer in the same commit:

| Old | New | Importers to update |
|---|---|---|
| `ProfessorForcingConfig` | `TeacherForcingConfig` | `training/__init__.py:67-73`; `rl/model_adapter.py:305`; `tests/training/conftest_pipeline.py:73`; `tests/training/test_runtime_vocab_checkpoint_load.py:7`; `train_olympiad.py` |
| `ProfessorForcingTrainer` | `TeacherForcingTrainer` | same set |
| `TrainingBatch` | unchanged | `tests/training/conftest.py:153,182`; `test_grading_termination.py:8`; `shared/test_batch_types.py:38` |
| `materialize_metrics`, `align_causal_labels` | unchanged | `training/__init__.py`; `tests/training/test_causal_loss_alignment.py:5` |
| `resolve_professor_forcing_enabled` (defined in `train_olympiad.py:1942-1950`, A10) | deleted | `tests/training/test_hydra_stage1_runtime.py:17` (import) and `:75-77` (the one call): drop the import, replace the call with an assertion on the flattened `forcing` handling, and add a negative test that `forcing: professor` raises `ValueError` from `hydra_runtime` (nothing in that file exercises a non-teacher value today) |

`tests/training/conftest_pipeline.py` is deleted whole (A9, §5.1). The config-block rename and its test are in §5.5.

The `OlympiadModel` protocol in `src/models/base.py:49-174` requires `forward_with_hidden_states` and `forward_free_running`. After this step nothing calls `forward_free_running`; remove it from the protocol and from every wrapper (`blueberry_wrapper.py`, `morph_seed_wrapper.py`, `hrm_wrapper.py`) and delete the one test of it (§5.1). `forward_with_hidden_states` **stays** (A8): the three loss functions at 329-591 take logits only, but the kept `_prof_inner_step` (685-702) calls it unconditionally at 691 on the `OLYMPIAD_TORCH_PROF=1` profiling path.

### 5.3 Track A checkpoint compatibility

Track A checkpoints pickle a `ProfessorForcingConfig` instance (that is why `rl/model_adapter.py:305` registers it under `torch.serialization.safe_globals`). After the rename, loading such a checkpoint fails on the old class path. Two rules:

1. No compatibility alias module. A `professor_forcing.py` that re-exports the new names is a wrapper that wraps nothing and it would keep the old name alive in every import.
2. A one-shot migration script, `scripts/migrate_checkpoint_trainer_config.py`, loads a checkpoint with a temporary unpickler that maps `olympiad_data.training.professor_forcing.ProfessorForcingConfig` to `TeacherForcingConfig`, drops the deleted fields, drops `discriminator_state_dict` and the discriminator optimizer state (present in every Track A checkpoint, never trained: 14 tensors, `disc_accuracy_ema=0.5`, A11), re-saves atomically to a new path, and prints the field diff and the dropped tensor counts. Verified need (A11): `save_checkpoint` stores the live dataclass, and `weights_only=True` on the baseline candidate fails with `UnsupportedGlobal: ...ProfessorForcingConfig`. The loader in `teacher_forcing.py` detects an old checkpoint by catching the unpickling error (`pickle.UnpicklingError` under `weights_only=True`, or `ModuleNotFoundError`/`AttributeError` otherwise) whose message names a module that no longer exists, and re-raises with the script's name. It does not contain the old class path as a literal; only the migration script does, which is what keeps the §2.3 grep clean. The Track A baseline checkpoint is migrated as part of this step and the migrated copy's hash is recorded in the commit. Candidate (A11): `checkpoints/morph_seed_d512_warmup_all_v2_newgrammar/final_step_6858801.pt` (559,682,704 bytes; step 6,858,801 is where the Track A schedule closed). The maintainer confirms the path before the migration runs.

**Amendment A17 (2026-09-14, during Step 2): the baseline, the blast radius and the write mode all changed.**

*The checkpoint.* the maintainer chose `checkpoints/morph_seed_d512_repair_rerun_v2/final_step_13811201.pt` (560,137,713 bytes, step 13,811,201, 177 tensors, 40,307,192 params, curriculum stage 84.10), not the A11 candidate. It is the only checkpoint on this machine that is both past 1M steps and less than a month old: one run directory, `morph_seed_d512_repair_rerun_v2`, holds every checkpoint newer than 31 days, and this is its newest. Its migrated copy is now tracked in git LFS (`.gitattributes`, plus a re-include in `.gitignore`) so a clone can run the equivalence gate; the pre-rename original stays local-only because it does not load under the current trainer at all.

*The blast radius is every checkpoint, not one.* MEASURED: all five checkpoints named by a live config or test fail `weights_only=True` on the retired class, not just the baseline. `src/growth/transplant.py:60` could never load its two (`checkpoints/morph_seed_512/step_40000.pt`, `checkpoints/morph_seed_768_prelude/completed_stage_2_step_3001.pt`) even before the cleanup: it calls `weights_only=True` with no allowlist at all, so the failure predates Step 2 and was found by it. Confirmed by running that exact call on the pre-cleanup worktree at `9f51b2b`.

*The write mode.* the maintainer's ruling: sibling file, not in place. Each source keeps its bytes; the migration writes `<name>.migrated.pt` beside it, and the four RL smoke configs, both `grow_nlp` configs and `tests/rl/test_morph_adapter_smoke.py` are repointed. The script takes several paths at once, and re-reads each written file and compares every kept tensor against the source before publishing it (177, 355, 678, 372 and 243 tensors respectively, all equal).

*One shared reader, not three copies.* `teacher_forcing.load_checkpoint`, `rl/model_adapter._torch_load_checkpoint` and `growth/transplant.load_seed_state_dict` each had their own idea of how to read one of our checkpoints, and only two of the three worked. They now all call `olympiad_data.training.checkpoint_io.load_training_checkpoint`, which allowlists exactly one class and raises an error naming the migration script otherwise. The §2.3 rule still holds: that function does not spell the old class path either.

*A file hash is not a stable identity.* `torch.save` is not byte-reproducible across runs; migrating the same source twice gave two different file sha256 values. What is stable, and what the gate compares, is the state-dict digest: `e90efeb9cbb47cc529a69fb2c93c89e8f221c4f6b26e1572496b0ea9afbf7a71`, identical from the original checkpoint and from the migrated copy.

### 5.4 Gate

§2.2 (with the config edits of §5.5 in the same commit), plus: load the migrated Track A baseline through `rl/model_adapter.py` and through `teacher_forcing.load_checkpoint` with `strict=True`, and run one evaluation batch to confirm the weights are intact (exact match on a fixed 32-record probe against the pre-migration checkpoint loaded on the old branch).

### 5.5 Configs: `professor_forcing:` becomes `teacher_forcing:`

In the same commit as §5.2, so the config key and the module name change together:

- Thirteen configs carry the block (A5): `configs/olympiad_120m.yaml:51-92`, the eleven `morph_seed_*` configs (identical 15-key block), and `configs/blueberry_d512_match.yaml:33-34` (`enabled` only). In each: keep `enabled` and `max_grad_norm`; delete `lambda_adv`, `disc_acc_low`, `disc_acc_high`, `disc_acc_ema_decay`, `gumbel_temperature`, `fr_seq_len_ratio` (never read by code), `disc_hidden_size`, `disc_dropout`, `disc_label_smoothing`, `min_disc_score`, `max_adv_loss`, `adaptive_lambda`, `lambda_decay_at_acc`; rename the block `teacher_forcing:`.
- Two adversarial keys live outside the block under `training:` in all twelve non-blueberry configs and are deleted too: `fr_seq_len` (e.g. `olympiad_120m.yaml:103`) and `disc_lr` (`:107`).
- The live flattening loader is `train_olympiad.py:1754` (`load_config`, called at 3330; the `professor_forcing` case is 1769-1770). The copy at `src/training/shared/config.py:18` is byte-identical and dead; it goes with `src/training/` (A4, A12). Update the live one to flatten `teacher_forcing:`; a config that still carries a `professor_forcing:` block raises `ValueError` naming the rename, so no old config is silently ignored. `tests/training/shared/test_config.py:37` imports `load_config` from `train_olympiad`, which is why it is the test for this edit.
- `tests/training/shared/test_config.py:179-186` (`test_professor_forcing_section_flattened_without_prefix`, which asserts `lambda_adv` flattens) is rewritten to assert a teacher-forced key flattens from `teacher_forcing:` and that `professor_forcing:` raises.

---

## 6. Step 3: root and script clutter

Commit: `cleanup step 3: delete root-level scratch scripts and stale entry points; archive specs/`.

### 6.1 Delete

`test_verification_steps.py`, `verify_division_substages.py`, `verify_pemdas_substages.py`, `verify_substages_2_29.py` (all root-level, last touched 2026-02-03/04, outside `tests/`); `RUN.sh`, `RUN-ANSWER-WEIGHTING-TEST.sh` (2026-01-25); `3-21-training.md`; `checkpoint-blueberry-stage-2/` (1.4 GB) and `checkpoint-grokked-format-titanmac/` (2.9 GB) have zero tracked files (A14); nothing to `git rm`, they move to §6.3. `checkpoint-blueberry-stage-2/final_step_261201.pt` is the input to the Step 0 strict-load check (§3.1) and must stay on disk until that gate has run; `diagnostics/` (6 Python files, 981 lines, one Markdown, zero importers).

### 6.2 Archive

`specs/` (8 tracked files: `1-generator-refactor/`, `2-logging-refactor/`, `3-diffusion-training/`) moves to `.agents/notes/archived/process/` with `git mv`, one directory per spec, unchanged content. `.gitignore:16` lists `specs/`; the tracked files were force-added. Remove that ignore line in the same commit so the archived location is not ignored by accident.

### 6.3 Disk-only housekeeping (not part of any commit; for the maintainer)

`checkpoints/` (442 GB, gitignored, one 1.4 GB tracked file `completed_stage_3.15.4_step_952001.pt` force-added in `2cdc602`), `experiments/` (29 GB), `outputs/` (12 MB), `scratchpad/` (64 MB, 43 one-off scripts), `archive/` (100 KB), `profile_trace.json` (114 MB), `training-20260130-*.log` (4 files), `wandb/` (711 run dirs). None of these are touched by this spec.

---

## 7. Step 4: classify the unclassified

107 files, 33,189 lines, in `src/olympiad_data/{audit,core,language,mathlib,math_tools,runs,symbolic,traces,utils,vocab}`, `src/olympiad_data/training/` minus the two files handled above, `src/models/{hrm,base.py,registry.py}`, `src/training/{shared,optimizer_factory.py}`, `src/grow_seed_nlp.py`, `src/profile_dataloader.py`.

Verdicts already supportable from imports: `runs/` (imported by `train_olympiad.py`, and CLAUDE.md names it core), `core/`, `language/`, `symbolic/`, `traces/`, `vocab/`, `mathlib/`, `utils/`, `audit/`, `math_tools/` are core. `optimizer_factory.py` is dead (A4), not core. `grow_seed_nlp.py` is the Track A growth entry point and stays.

Needs a verdict from the maintainer, with the facts attached (research R16): `src/models/hrm/` (registered as `hrm`, last commits 2026-01-12/17, tested by `tests/models/test_hrm.py`, selected by no config; his call); `src/training/shared/` (11 files, zero importers in `src/`, `tests/` or `scripts/`; the four `tests/training/shared/*.py` files import from `train_olympiad` and `professor_forcing`, not from this package; `gradient_tools.py:164-170` has a guarded `weight_spectral` import; recommended: delete, and its Step 2 deletion waits for his yes); `src/profile_dataloader.py` (zero importers, zero tests; recommended: delete). The implementer files the facts in the dead-code note and does not delete without the verdict.

Also in this step: `src/olympiad_data/generators/ir_bridge.py:91` and `src/grow_seed_nlp.py:81` hardcode `bigcode/starcoder2-15b`. Neither is a deletion; both are recorded here because Track B replaces the tokenizer and the Track A growth script must keep working. Leave them; Spec 02 does not touch them.

Commit: `cleanup step 4: classify remaining src files; record verdicts`.

---

## 8. Step 5: documentation

Commit: `cleanup step 5: docs follow the deletions`.

- `CLAUDE.md`: delete the "TitanMAC Core" paragraph under Architecture Overview, the `titanmac` bullet under Models, the "Professor Forcing" entry under Key Training Concepts, and the `--use-neural-memory` style flags if any remain in the Build commands; add one line under Models naming `src/models/norms.py`.
- `README.md`, `QUICKSTART.md`: grep for every deleted flag and module name; remove.
- `documentation/references/`: regenerate the stage glossary with `scripts/generate_stage_glossary.py`; do not hand-edit. Delete `documentation/lagrangian-optimizer.md` (Step 1 already did).
- `.agents/notes/proposed/simplification/2026-09-05-dead-code-removal.md` moves to `implemented/simplification/` with `Status: implemented`, present tense, and the measured results of §9.3 filled in.

---

## 9. Commit plan, rollback, acceptance

### 9.1 Commits

Six commits on `feature/new`, one per step, each with the gate output in the message body (pass count, deleted-test count, `--help` line count, `src/` line count). Master fast-forwards after Step 5. Nothing is squashed; the per-step history is the audit trail.

### 9.2 Rollback

`old/2026-09-05-pre-lean-refactor` holds the pre-cleanup tree. A failed step is reverted with `git revert` of that step's commit; earlier steps stay. No force-push.

### 9.3 Measured results (filled in by the implementer)

| Measure | Before Step 0 | After Step 5 |
|---|---|---|
| pytest pass / fail / skip (§2.1 directories) | 5516 / 0 / 0 (+1 xfailed), 154 s, re-measured at `9f51b2b` 2026-09-13 | 5498 / 0 / 0 (+1 xfailed), 161 s |
| `train_olympiad.py --help` lines | 443 (120 flags) | 209 |
| `src/` tracked Python lines | 306,145 | 238,477 (−67,668) |
| Final grep (§2.3) hits outside the A16 allowlist | | 0 |
| Track A baseline checkpoint migrated, state-dict digest | | `e90efeb9cbb47cc529a69fb2c93c89e8f221c4f6b26e1572496b0ea9afbf7a71`, identical before and after; the FILE digest is not reproducible (A17) |
| `pytest tests -q --co` collection errors (by file) | 0 (6465 collected) | 0 (6441 collected) |
| Equivalence gate (§2.2 item 6) | baseline frozen at `9f51b2b` | G-data, G-curriculum, G-probe-cpu PASS at every step |
| Seed logits, 3070 sm_86 CUDA | `fac01c6821f007c65add82e3ec8fb743905015d85ef0be096868a267627a33aa` | identical, through both production loaders |
| Seed logits, CPU pinned to 1 thread | `e3ddcfcda21f9b7d1e3288cf07afc9c9c6c387b90bedea138e886f3154187660` | identical, through both loaders and the bundle |

The 18-test drop is four renames and one addition inside the gate set, plus the
tests of what each step deleted. No test was deleted to make a gate pass; §1.3's
rule held at every step.

`scripts/verify_template.py` does not exist in this repository -- it is not
built from the ai-project-template, so the `.agents/` tree here follows the
standard without that checker.

### 9.4 Acceptance

Every gate in §2.2 passed at every step, §2.3 passed at the end, §9.3 filled in with commands and counts, the Track A baseline loads through both loaders, and the note is moved to `implemented/`. A step that cannot pass its gate stops the sequence; it does not lower the gate.

---

## Appendix A. `src/train_olympiad.py` surgery map

Line-anchored, from the 2026-09-05 sweep. Flag rows give the `add_argument` line; consumer rows give every block that reads the flag or the object it creates. **A.2 line numbers drifted by 1-12 lines when checked on 2026-09-06 (rewrapped help strings inside `memory_group`; the group's own bounds 1494-1729 are exact). Locate every flag by name, `grep -n -- '--flag-name'`, and treat A.2's numbers as a reading aid. A.1 and A.3 were exact at every one of ~60 spot checks (A15).**

### A.1 Imports (1-273)

| Lines | Content | Action |
|---|---|---|
| 107-119 | `from olympiad_data.training import (...)` | delete `ProfessorForcingDiscriminator` (109), `create_olympiad_model` (112); rename the trainer symbols per §5.2 |
| 139 | `from titans_core.config import TitanMACConfig` | delete |
| 140 | `from titans_core.models.titanmac import TitanMAC` | delete |
| 243-273 | JEPA lazy-loader globals and `load_jepa_components()` | delete |

### A.2 Flags

| Flag | Line |
|---|---|
| `--use-deep-nested-optimizer` | 1003 |
| `--use-cms` | 1008 |
| `--meta-update-freq` | 1012 |
| `--no-accuracy-signal` | 1018 |
| `--spectral-analysis` | 1024 |
| `--trust-optimizer` | 1030 |
| `--trust-min-lr` | 1035 |
| `--trust-max-lr` | 1041 |
| `--trust-warmup-steps` | 1047 |
| `--trust-alignment-decay` | 1053 |
| `--trust-decay` | 1059 |
| `--lagrangian-optimizer` | 1066 |
| Lagrangian sub-flags (warmup, dissipation, velocity clamp, mlp hidden, one more) | 1071, 1077, 1083, 1088, 1094 |
| `--weight-watcher` | 1100 |
| `--weight-watcher-freq` | 1106 |
| `--no-professor-forcing` | 1138 |
| `--fr-seq-len` | 1144 |
| `--lambda-adv` | 1152 |
| `--disc-acc-low` | 1155 |
| `--disc-acc-high` | 1161 |
| `--gumbel-temp` | 1167 |
| `--disc-lr` | 962 |
| `--test-mode` | 1243 (A1; reads at 3372, 3415-3421, 4018, 4041, 4354) |
| mutually exclusive group | 1254 (deleted whole, A2) |
| `--student-forcing` | 1256 |
| `--fast-mode` | 1261 (deleted, A2) |
| `--hyper-mode` | 1268 |
| `memory_group` | 1494-1497, whole group 1494-1730 |
| `--use-neural-memory` / `--no-neural-memory` | 1500, 1509, `set_defaults` 1515 |
| `--titans-variant` | 1518 |
| `--n-memory-layers` | 1533 |
| `--memory-theta-lr` | 1544 |
| `--segment-size` | 1557 |
| `--n-memory-tokens` | 1569 |
| `--memory-forget-hidden` | 1593 |
| `--memory-decay-hidden` | 1606 |
| `--d-memory` | 1619 |
| `--use-triton` / `--no-triton` | 1625, 1633 |
| `--enable-test-time-memory` / `--no-test-time-memory` | 1642, 1655 (and 1652) |
| `--memory-warmup-steps` | 1665 |
| `--memory-rampup-steps` | 1675 |
| `--memory-loss-weight` | 1685 |
| `--memory-alpha-min` | 1694 |
| `--memory-alpha-max` | 1703 |
| `--memory-surprise-scale` | 1712 |
| `--memory-eta-fixed` | 1720 |
| `--memory-gate-max` | within 1494-1730 |

### A.3 Consumer blocks

| Lines | What | Group |
|---|---|---|
| 521, 539-541, 595 | display of professor-forcing settings | PF |
| 1942-1951 | `no_professor_forcing` handling | PF |
| 2529-2650 | `train_step_jepa` | JEPA |
| 2582-2586, 2616-2623, 2630 | spectral diagnostics | spectral |
| 2835-2841 | memory flag handling | memory |
| 2846-2867 | save memory state | memory |
| 2861-2866 | triton flag | memory |
| 3031-3047 | restore memory state | memory |
| 3041-3045 | triton flag | memory |
| 3097-3105, 3131-3132 | test-time memory | memory |
| 3395 | lazy `windowed_attention` import (unguarded) | memory |
| 3412-3413 | JEPA model selection | JEPA |
| 3417 | `create_small_model` call | model_factory (§3.3) |
| 3439-3484 | memory kwargs construction | memory |
| 3505, 3512, 3516-3519 | registry kwargs | memory |
| 3524-3535, 3545-3552 | JEPA | JEPA |
| 3538-3543, 3549-3552, 3561 | discriminator construction | PF |
| 3568-3570 | optimizer selection flags | optimizers |
| 3572-3611 | Lagrangian | optimizers |
| 3613-3644 | Trust | optimizers |
| 3646-3680 | Deep nested / CMS / spectral | optimizers |
| 3681-3699 | memory-MLP parameter filter; 3681-3686 JEPA | memory, JEPA |
| 3741-3856 | `compute_memory_health` | memory |
| 3858-3868 | weight watcher | spectral |
| 3870-3876 | JEPA | JEPA |
| 3877-3906, 3924-3931 | PF trainer wiring | PF |
| 3935-3950 | JEPA | JEPA |
| 4014-4016 | PF | PF |
| 4064, 4071, 4090-4098 | memory | memory |
| 4086-4089 | deep nested, JEPA | optimizers, JEPA |
| 4110-4127 | deep nested / CMS / spectral | optimizers |
| 4128-4148 | JEPA | JEPA |
| 4130-4136 | PF | PF |
| 4303-4322, 4349 | JEPA | JEPA |
| 4629-4685 | student / fast / hyper mode; 4629-4652 JEPA | modes |
| 4678-4696 | JEPA | JEPA |
| 4694 | Lagrangian comment | optimizers |
| 4731-4759 | JEPA | JEPA |
| 4785-4847 | student / hyper; 4785-4805 JEPA | modes |
| 5060-5066 | memory | memory |
| 5087-5104 | student / hyper | modes |
| 5129, 5183-5198 | JEPA | JEPA |
| 5166-5170 | deep nested | optimizers |
| 5340-5341 | deep nested, accuracy signal | optimizers |
| 5381-5384 | memory health call | memory |
| 5592-5594 | memory health call | memory |
| 5618-5621 | deep nested | optimizers |
| 5680-5688 | spectral | spectral |
| 5692-5705 | Trust | optimizers |
| 5706-5716 | Lagrangian | optimizers |
| 5718-5722 | weight watcher | spectral |
| 5770-5860 | JEPA | JEPA |
| 6023-6070 | JEPA | JEPA |

### A.4 Survivors named here so they are not deleted by mistake

`argparse`, torch, `olympiad_data.training.grading`, `checkpoint_io`, `runs`, `datasets`, `curriculum.*`, `language`, `core.formatter` imports (41-66, 120-137, 202-218); `ProfessorForcingConfig`/`Trainer`/`TrainingBatch`/`TokenWeighter`/`count_parameters`/`print_model_summary`/wandb symbols (renamed per §5.2); the answer weighter wiring at 4329-4340; the `<|S|>` id resolution at 2958-2960; the config reads at 1769-1770.

## Appendix B. `professor_forcing.py` function map

| Lines | Symbol | Class | Action |
|---|---|---|---|
| 41 | `from .discriminator import ProfessorForcingDiscriminator` | (c) | delete |
| 50-103 | `materialize_metrics` | (a) | keep |
| 88-102 | chunked-CE preamble, `_CE_CHUNK_ELEMS_DEFAULT` | (b) | keep |
| 105-110 | `align_causal_labels` | (b) | keep |
| 112-117 | `_ce_chunk_rows` | (b) | keep |
| 119-165 | `_ChunkedWeightedCE` | (b) | keep |
| 167-224 | `ProfessorForcingConfig` | (a) | rename; delete fields 173-215; keep 171, 193, 200, 217-222 |
| 226-239 | `TrainingBatch` | (a) | keep |
| 272-304 | `__init__` | (b) | keep, minus discriminator members |
| 305-328 | `set_vocab_mask`, `set_token_weighter` | (b) | keep |
| 329-378 | `_compute_focal_loss` | (b) | keep |
| 379-427 | `_compute_margin_loss` | (b) | keep |
| 428-591 | `_compute_weighted_nll_loss` (answer weight at 509-527) | (b) | keep |
| 592-597 | `device` | (b) | keep |
| 598-614 | `get_training_mode` | (c) | delete |
| 615-625 | `zero_grad` | (b) | keep |
| 626-684 | `step_optimizers` | (b)/(c) | keep; delete the discriminator half at 668-678 |
| 685-702 | `_prof_inner_step` | (b) | keep, rename `_inner_step` |
| 703-862 | `train_step`, teacher-forced portion | (b) | keep |
| 845-849 | memory loss | (e) | delete |
| 863-938 | free-running, discriminator scores, adversarial loss | (c) | delete |
| 940-962 | discriminator accuracy EMA | (c) | delete |
| 1075-1092 | discriminator backward | (c) | delete |
| 1094-1153 | teacher-forced tail of `train_step` | (b) | keep |
| 1097-1105 | PF-only cache clear | (c) | delete |
| 1136-1141 | PF metrics | (c) | delete |
| 1155-1341 | `train_step_student_forcing` | (d) | delete |
| 1342-1400 | `eval_step` | (c) | delete; no caller (A7) |
| 1401-1430 | `save_checkpoint` | (a) | keep |
| 1431-1616 | `load_checkpoint` | (a) | keep; add the old-class-path detection of §5.3 |
| 1617-1645 | `_infer_checkpoint_optimizer_name` | (a) | keep |
| 1646-1667 | `_infer_checkpoint_vocab_size` | (a) | keep |
| 1668-1741 | `create_professor_forcing_trainer` | (c) | delete; no caller (A7) |
