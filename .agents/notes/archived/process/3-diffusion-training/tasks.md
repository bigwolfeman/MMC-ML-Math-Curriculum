# Tasks: Diffusion Training Infrastructure

**Feature:** Diffusion Training on Blueberry
**Created:** 2026-03-15
**Total Tasks:** 87
**User Stories:** US1 (AR Regression Safety), US2 (Diffusion Training), US3 (Diffusion Evaluation), US4 (End-to-End Validation)

**Testing Philosophy:** Every extraction must be validated by both unit tests (proving the extracted module works in isolation) and pipeline tests (proving train_olympiad.py still behaves identically). Regression testing is not a final phase — it gates every extraction step.

**Testing Standards:**
- All GPU tests must use `@pytest.mark.gpu` + `@pytest.mark.skipif(not torch.cuda.is_available(), reason="Requires CUDA")`
- Pipeline tests must have `@pytest.mark.timeout()` (120s for <50 steps, 300s for <200 steps, 600s for >=200 steps)
- Use `torch.use_deterministic_algorithms(True)` + fixed seeds for reproducibility where possible
- Loss comparisons use relative tolerance (1e-2) not absolute (1e-4) due to CUDA nondeterminism
- Test assertions must be specific: "loss decreased by >10% of initial" not "loss decreased"

---

## Phase 1: Setup — Shared Utility Extraction + Unit Tests

**Goal:** Extract pure utility functions from train_olympiad.py into training/shared/. Each extraction is paired with a unit test proving the extracted function matches the original.

**Gate:** `pytest tests/training/shared/ -v` passes AND `python src/train_olympiad.py --max-steps 5 --no-wandb --start-stage 0 --batch-size 4` still works.

### Extraction
- [ ] T001 [P] Fill `load_config()` from train_olympiad.py lines 1272-1327 into `src/training/shared/config.py`
- [ ] T002 [P] Fill `setup_backends()` (lines 59-87) and `setup_device()` (lines 2301-2333) into `src/training/shared/device.py`
- [ ] T003 [P] Fill `create_lr_scheduler()` from lines 1584-1616 into `src/training/shared/scheduler.py`
- [ ] T004 [P] Fill `compute_gradient_concentration()` from lines 1741-1856 into `src/training/shared/gradient_tools.py`
- [ ] T005 [P] Fill `create_dummy_dataloader()` from lines 1330-1377 into `src/training/shared/dummy_data.py`
- [ ] T006 [P] Fill `TrainingBatch` and `DiffusionBatch` dataclasses into `src/training/shared/batch_types.py`
- [ ] T007 [P] Fill `TrainingProgressBar` class from lines 167-363 into `src/training/shared/progress.py`
- [ ] T008 [P] Fill `grad_accumulation_step()` with TrainerProtocol from lines 3266-3338 into `src/training/shared/grad_accumulation.py`
- [ ] T009 Update `src/training/shared/__init__.py` with correct re-exports for all filled modules

### Unit Tests
- [ ] T010 [P] Create `tests/training/__init__.py` and `tests/training/shared/__init__.py`
- [ ] T011 [P] Write `tests/training/shared/test_config.py` — load valid YAML, load missing file raises, nested flattening works, malformed YAML raises, empty YAML handled
- [ ] T012 [P] Write `tests/training/shared/test_scheduler.py` — warmup ramps LR correctly, cosine decays to min_lr_ratio, resume with `last_epoch=N` produces correct LR at step N+1 (not warmup LR), scheduler state round-trips through save/load
- [ ] T013 [P] Write `tests/training/shared/test_gradient_tools.py` — concentration on known gradient pattern matches expected values, empty model returns empty dict, top_k > total params handled gracefully
- [ ] T014 [P] Write `tests/training/shared/test_batch_types.py` — TrainingBatch.to() moves tensors, DiffusionBatch inherits correctly, batch_size/seq_len properties work, .to(non_blocking=True) works
- [ ] T015 [P] Write `tests/training/shared/test_dummy_data.py` — dataloader yields correct shapes, iterates correct number of batches, batch_size=1 edge case
- [ ] T016 [P] Write `tests/training/shared/test_progress.py` — TrainingProgressBar initializes, update accepts generic metric dicts, write is thread-safe
- [ ] T017 [P] Write `tests/training/shared/test_grad_accumulation.py` — accumulation with grad_scaler=None (bf16 path) works, zero_grad called at correct micro-step boundaries, optimizer.step called only at cycle end, loss scaling correct across micro-steps

## Phase 2: Foundational — Checkpointing, Logging, Curriculum + Tests

**Goal:** Extract complex shared modules. Each gets unit tests AND the rewiring of train_olympiad.py includes a pipeline regression test.

**Gate:** `pytest tests/training/ -v` passes AND full 10-step pipeline test passes.

### Checkpointing
- [ ] T018 Fill `GracefulKiller` class (lines 2229-2261) with `nocheckpoint` param and `prompt_for_checkpoint()` into `src/training/shared/checkpointing.py`
- [ ] T019 Implement `CheckpointAdapter` protocol and `ARCheckpointAdapter` wrapping ProfessorForcingTrainer in `src/training/shared/checkpointing.py`
- [ ] T020 Implement `save_training_state()` and `load_training_state()` delegating to adapters in `src/training/shared/checkpointing.py`
- [ ] T021 Write `tests/training/shared/test_checkpointing.py` — GracefulKiller signal handling, save/load round-trip with mock adapter, ARCheckpointAdapter wraps trainer correctly, existing checkpoint format loads without error
- [ ] T022 Save a checkpoint fixture using CURRENT pre-refactor code to `tests/training/fixtures/pre_refactor_checkpoint.pt` for backward-compatibility testing

### Logging
- [ ] T023 [P] Import and re-export `init_wandb` from `olympiad_data.training.wandb_logger` in `src/training/shared/logging.py`
- [ ] T024 [P] Implement `log_base_metrics()`, `log_curriculum_metrics()`, `log_optimizer_metrics()` in `src/training/shared/logging.py`
- [ ] T025 [P] Write `tests/training/shared/test_logging.py` — re-exported init_wandb is callable, metric helpers accept expected dict shapes, no duplicate wandb calls

### Curriculum System
- [ ] T026 [P] Fill `parse_stage_id()`, `stage_to_numeric()`, `stage_reached_end()` re-exports in `src/training/curriculum/stages.py`
- [ ] T027 [P] Fill `CurriculumSystem` dataclass and `create_curriculum_system()` factory (lines 1380-1582) in `src/training/curriculum/system.py`
- [ ] T028 [P] Fill `create_completion_trackers()` (lines 2181-2227) in `src/training/curriculum/completion.py`
- [ ] T029 [P] Fill `fetch_batch()` unifying 5 branch paths (lines 3214-3264) in `src/training/curriculum/batch_loader.py`
- [ ] T030 Create `tests/training/curriculum/__init__.py`
- [ ] T031 [P] Write `tests/training/curriculum/test_stages.py` — parse int stages, decimal substages ("2.10", "2.10.3"), legacy letter stages ("2a"), invalid stages raise ValueError, stage_to_numeric preserves total ordering, stage_reached_end boundary detection
- [ ] T032 [P] Write `tests/training/curriculum/test_completion.py` — trackers created for each mode (aime_accuracy, steps, loss), tracker.check() returns correct completion state, timeout triggers when steps exceeded
- [ ] T033 [P] Write `tests/training/curriculum/test_batch_loader.py` — fetch_batch from async_loader path, from sampler path, from dataloader fallback, correct TrainingBatch shape, JEPA collation path, batch_size=1 edge case

### Graduation Consolidation
- [ ] T034 Implement `GraduationContext` dataclass with all 16 fields in `src/training/curriculum/graduation.py`
- [ ] T035 Implement `check_and_graduate()` detecting graduation conditions in `src/training/curriculum/graduation.py`
- [ ] T036 Implement `execute_graduation()` with all 12 side effects in `src/training/curriculum/graduation.py`
- [ ] T037 Write `tests/training/curriculum/test_graduation.py`:
  - Graduation triggers on completion criteria met
  - Graduation does NOT trigger when criteria unmet
  - All 12 side effects fire IN CORRECT ORDER (memory reset before cache clear, checkpoint after all mutations)
  - Memory reset: momentum buffers zeroed but MLP weights/biases UNCHANGED (not `_init_weights()`)
  - Memory reset: surprise_ema reset
  - Gate clamp enforced at `memory_gate_max` after graduation
  - Sampler stage updated, cache cleared
  - End-stage boundary detection stops training
  - Both grok-based and legacy trigger paths produce identical GraduationResult
  - Graduation checkpoint captures post-graduation state (not pre-graduation)

### Optimizer Factory
- [ ] T038 Implement `create_optimizer()` supporting AdamW, DeepNested, Trust, Lagrangian with `param_fn` in `src/training/optimizer_factory.py`
- [ ] T039 Write `tests/training/test_optimizer_factory.py` — AdamW creates with correct LR/weight_decay, JEPA param_fn filters parameters correctly, all 4 optimizer types instantiate without error on a small model, scheduler attaches correctly, vocab mismatch triggers model recreation with correct new vocab_size

## Phase 3: [US1] AR Regression Safety — Rewire + Pipeline Tests

**Goal:** Replace inline code in train_olympiad.py with imports from extracted modules. Validate via both unit-level import checks and full pipeline execution. Explicitly verify that every known bug fix survives the refactor.

**Gate:** All pipeline regression tests pass. Checkpoint round-trip works. All forcing modes work. All known-fix regression tests pass.

### Pre-Refactor Baseline + Fixtures
- [ ] T040 [US1] Capture pre-refactor baseline: run 50 steps on stage 2.1 (batch=32, no-wandb, seed=42, deterministic=True), record loss at steps 10/20/30/40/50, gradient norms, LR values, and config hash to `tests/training/baselines/stage2_1_50step.json`

### Rewiring (each followed by quick sanity check)
- [ ] T041 [US1] Replace inline utility definitions in train_olympiad.py with imports from `training.shared` (config, device, scheduler, gradient_tools, dummy_data, progress, grad_accumulation) — run 5-step sanity check
- [ ] T042 [US1] Replace `GracefulKiller` and checkpoint save/load in train_olympiad.py with imports from `training.shared.checkpointing` — verify checkpoint save/load cycle
- [ ] T043 [US1] Replace WandB init and metric logging in train_olympiad.py with imports from `training.shared.logging` — verify no import errors
- [ ] T044 [US1] Replace curriculum system creation in train_olympiad.py with `create_curriculum_system()` from `training.curriculum.system` — run 5-step training with curriculum
- [ ] T045 [US1] Replace stage parsing utilities in train_olympiad.py with imports from `training.curriculum.stages`
- [ ] T046 [US1] Replace `create_completion_trackers()` in train_olympiad.py with import from `training.curriculum.completion`
- [ ] T047 [US1] Replace batch fetching logic in train_olympiad.py with `fetch_batch()` from `training.curriculum.batch_loader`
- [ ] T048 [US1] Replace both graduation paths (lines 3352-3513 + 4246-4349) with `check_and_graduate()` from `training.curriculum.graduation`
- [ ] T049 [US1] Replace all 3 optimizer creation sites in train_olympiad.py with `create_optimizer()` from `training.optimizer_factory`

### Pipeline Regression Tests
- [ ] T050 [US1] Write `tests/training/test_ar_pipeline_regression.py` — @gpu @timeout(120) — run 50 steps on stage 2.1 (seed=42, deterministic), compare loss trend to baseline, assert losses match within 1e-2 relative tolerance, verify config hash matches baseline
- [ ] T051 [US1] Write `tests/training/test_ar_checkpoint_roundtrip.py` — @gpu @timeout(120) — train 25 steps, record LR at step 25, save checkpoint, load checkpoint, assert LR after resume == LR at step 25 (NOT warmup LR), train 25 more, verify loss at step 50 matches uninterrupted run within tolerance
- [ ] T052 [US1] Write `tests/training/test_ar_forcing_modes.py` — @gpu @timeout(120) — verify teacher forcing mode runs 5 steps, professor forcing with discriminator runs 5 steps, student forcing runs 5 steps — all without error or NaN
- [ ] T053 [US1] Write `tests/training/test_ar_graduation.py` — @gpu @timeout(120) — run training with low graduation threshold, verify:
  - Stage advances to next stage
  - Memory MLP weights/biases UNCHANGED after graduation (compare state_dict checksums)
  - Memory momentum buffers ARE zeroed after graduation
  - Memory surprise_ema IS reset after graduation
  - Sampler cache cleared
  - Side effects fire in correct order (use mock call recording)
- [ ] T054 [US1] Write `tests/training/test_ar_optimizer_types.py` — all 4 optimizer types (AdamW, DeepNested, Trust, Lagrangian) instantiate and step without error on small model

### Known-Fix Regression Tests (bug fixes that MUST survive refactor)
- [ ] T055 [US1] Write `tests/training/test_known_fix_regressions.py`:
  - **bf16 + no GradScaler**: assert `grad_scaler is None` when using bf16 autocast, assert all autocast calls use `dtype=torch.bfloat16` not `torch.float16`
  - **Eval does not corrupt memory MLP**: run eval via `compute_aime_accuracy_batch()`, compare memory MLP state_dict checksums before/after — must be identical, compare momentum buffers before/after — must be identical
  - **LR scheduler resume**: create scheduler, step to position 100, save state, recreate with `last_epoch=99`, assert LR at step 100 matches
  - **Answer token weighting**: assert `AnswerTokenWeighter.get_weights_for_batch()` does NOT use `.nonzero()` in a Python loop (inspect source or profile — <10ms for batch=32)
  - **Graduation uses reset_momentum not reset_memory**: mock neural memory, call graduation, assert `reset_momentum()` called, assert `_init_weights()` NOT called
- [ ] T056 [US1] Write `tests/training/test_checkpoint_backward_compat.py` — @gpu — load fixture checkpoint from T022 (`pre_refactor_checkpoint.pt`) with refactored code, verify all fields present (model weights, optimizer state, scheduler state, curriculum state), run 5 steps from loaded checkpoint without error

### Full Pipeline Regression
- [ ] T057 [US1] Run full 200-step regression: `python src/train_olympiad.py --max-steps 200 --start-stage 2.1 --batch-size 32 --no-wandb --seed 42` — @gpu @timeout(600) — verify loss curve trend, eval produces accuracy metric, no NaN/Inf in any logged value

## Phase 4: [US2] Diffusion Training — Mulberry Model + Training Script

**Goal:** Build mulberry DFM model and train_diffusion.py. Each component gets unit tests.

**Gate:** Model instantiates at ~93M params, forward pass produces correct shapes, training loop runs 100 steps with decreasing loss.

### Mulberry Model
- [ ] T058 [P] [US2] Copy blueberry to `src/models/mulberry/` and rename classes/files to mulberry
- [ ] T059 [US2] Create `MulberryConfig` extending BlueberryConfig with diffusion params (noise_schedule, num_sampling_steps, time_embed_dim=256, cond_dim=128, adaln_zero_init=True) in `src/models/mulberry/mulberry_config.py`
- [ ] T060 [US2] Remove KV cache infrastructure and set `is_causal=False` in `src/models/mulberry/mulberry_layers.py` MultiHeadAttention
- [ ] T061 [US2] Create `AdaLNZero` module with zero-initialized `nn.Linear(cond_dim, 6*dim)` and `modulate()` function in `src/models/mulberry/mulberry_layers.py`
- [ ] T062 [US2] Create `TimestepEmbedder` (Sinusoidal(256)→Linear→SiLU→Linear→cond_dim) in `src/models/mulberry/mulberry_layers.py`
- [ ] T063 [US2] Modify `TransformerBlock` to accept `cond` vector and use AdaLN-Zero modulation with gates in `src/models/mulberry/mulberry_layers.py`
- [ ] T064 [US2] Create `DiffusionFinalLayer` with AdaLN shift/scale and zero-initialized output projection in `src/models/mulberry/mulberry_layers.py`
- [ ] T065 [US2] Modify `MulberryLLM.forward()` to accept `(x_t, time)` and pass conditioning through blocks in `src/models/mulberry/mulberry_llm.py`
- [ ] T066 [US2] Create `MulberryWrapper` with forward (loss computation) and sample method, register as "mulberry" in `src/models/mulberry/mulberry_wrapper.py`
- [ ] T067 [US2] Create config file `configs/mulberry_88m.yaml` matching blueberry dims + diffusion params

### Mulberry Unit Tests
- [ ] T068 [P] [US2] Write `tests/training/test_mulberry_model.py` — @gpu:
  - Model instantiates from config, param count in range [90M, 96M]
  - forward(x_t, time) produces logits shape [B, T, vocab_size]
  - AdaLN zero-init: first forward output ≈ output of unmodulated transformer (cosine sim > 0.99)
  - Bidirectional: token at position 0 attends to position T-1 (extract attention weights)
  - Bidirectional: swapping two tokens changes output at ALL positions
  - model.eval() + forward() does not modify any registered buffers
  - No KV cache infrastructure (assert `past_kv` not in forward signature)

### Diffusion Utilities
- [ ] T069 [P] [US2] Implement `LinearSchedule` and `corrupt_tokens()` in `src/training/diffusion/corruption.py`
- [ ] T070 [P] [US2] Implement `DiffusionCheckpointAdapter` (save_state, load_state) in `src/training/shared/checkpointing.py`
- [ ] T071 [P] [US2] Write `tests/training/diffusion/test_corruption.py`:
  - `t=0.0` returns all clean tokens (zero corruption)
  - `t=1.0-1e-3` returns nearly all corrupted tokens
  - `corruption_mask` correctly marks exactly which positions changed
  - Corrupted tokens are uniform random over `[0, vocab_size)` (chi-squared test over 1000 samples)
  - `schedule.rate(0.5)` == 2.0 numerically
  - `schedule.rate(1.0)` raises or returns inf (not NaN — division by zero guard)
  - Mixed batch timesteps: `t=[0.1, 0.5, 0.9]` produces proportionally different corruption rates
  - Empty sequence (seq_len=0) handled gracefully
  - Single token sequence works

### Training Script
- [ ] T072 [US2] Create `src/train_diffusion.py` with CLI args (compose base + curriculum + diffusion args), setup phase (device, config, model, optimizer, curriculum, wandb), and training loop (corrupt → forward → loss → backward → graduate)
- [ ] T073 [US2] Add checkpointing and graceful shutdown to `src/train_diffusion.py`
- [ ] T074 [US2] Add debug sample output (corrupted → denoised → target) to `src/train_diffusion.py`

### Training Pipeline Test
- [ ] T075 [US2] Write `tests/training/test_diffusion_pipeline.py` — @gpu @timeout(120) — train 20 steps on stage 2.1 (batch=4, small model d=128, 4 layers), verify loss decreases by >10% of initial, verify gradient norms are finite and < 100, verify no NaN/Inf in logits, verify no GradScaler active (bf16 path)

## Phase 5: [US3] Diffusion Evaluation — Sampling + Accuracy

**Goal:** Evaluate diffusion model via iterative denoising and grade answers.

**Gate:** Sampling produces valid token sequences, grading pipeline accepts them, accuracy metric is reported.

- [ ] T076 [US3] Implement `euler_sample()` CTMC Euler solver with float32 softmax and float64 categorical in `src/training/diffusion/sampling.py`
- [ ] T077 [US3] Write `tests/training/diffusion/test_sampling.py` — @gpu:
  - euler_sample produces tokens all in `[0, vocab_size)` range
  - Prompt tokens preserved (not overwritten by denoising)
  - `num_steps=1` produces valid output (not NaN/crash)
  - `num_steps=256` doesn't diverge or OOM
  - Softmax uses float32 (check intermediate dtype)
  - Categorical sampler uses float64 (check dtype)
  - All-zero logits (degenerate model) produce uniform-ish distribution (not crash)
  - Extreme negative logits don't cause softmax overflow
- [ ] T078 [US3] Implement `compute_diffusion_accuracy_batch()` wrapping euler_sample + existing grading pipeline in `src/training/diffusion/eval_metrics.py`
- [ ] T079 [US3] Write `tests/training/diffusion/test_eval_metrics.py` — @gpu:
  - Returns dict with expected keys (accuracy, answerable_rate, num_correct, num_total, extracted_answers, generated_texts_raw)
  - Grading pipeline accepts diffusion-generated text (no format errors)
  - Eval does NOT mutate model weights (compare full state_dict checksums before/after)
  - Eval does NOT mutate optimizer state
  - Works with batch_size=1
- [ ] T080 [US3] Add eval loop to `src/train_diffusion.py` calling `compute_diffusion_accuracy_batch()` every N steps and recording for graduation
- [ ] T081 [US3] Add diffusion debug output showing denoising progression (5 steps visualized) to `src/training/diffusion/debug_output.py`

## Phase 6: [US4] End-to-End Validation

**Goal:** Full integration test proving both training pipelines work correctly together.

### Diffusion End-to-End
- [ ] T082 Write `tests/training/test_diffusion_e2e.py` — @gpu @timeout(300):
  - Full 100-step training run (stage 2.1, batch=32)
  - Initial loss within expected range: `abs(loss - log(vocab_size)) < 1.0`
  - Loss at step 100 < initial loss by >10%
  - Eval at step 100 produces token sequences (length > 0, valid tokens)
  - Checkpoint save + resume: loss at step 101 after resume is within 1e-2 of uninterrupted run
  - No NaN/Inf in any logged metric throughout run
- [ ] T083 Test diffusion Ctrl+C graceful shutdown — start training in subprocess, send SIGINT after 5s, verify checkpoint file exists on disk

### AR Regression Final Verification
- [ ] T084 Write `tests/training/test_ar_e2e.py` — @gpu @timeout(600):
  - Full 200-step training (stage 2.1, batch=32, seed=42)
  - Loss trend matches baseline (monotonically decreasing within sliding window)
  - AIME eval runs and produces accuracy metric > 0 (or at least no crash)
  - No NaN/Inf in any logged metric
  - Checkpoint save/resume produces identical continuation (loss within 1e-2)
- [ ] T085 Test all AR forcing modes end-to-end: @gpu @timeout(120) — teacher (5 steps), professor with discriminator (5 steps), student (5 steps) — all complete without error or NaN

### Final Gate
- [ ] T086 Run `pytest tests/training/ -v --tb=short` — ALL tests pass
- [ ] T087 Run `pytest tests/ -v --tb=short` — ALL existing tests ALSO still pass (no broader regressions)

---

## Dependencies

```
Phase 1 (Setup) ─── no dependencies, all [P] parallelizable
  T001-T009 (extraction) + T010-T017 (unit tests) all parallel
     ↓
Phase 2 (Foundational) ─── T034-T037 depend on T026-T029
  Checkpointing (T018-T022) ─┐
  Logging (T023-T025)       ─┼─ all parallel tracks
  Curriculum (T026-T033)    ─┘
  Graduation (T034-T037) ← depends on curriculum
  Optimizer (T038-T039) ← independent
     ↓
Phase 3 [US1] ─── depends on Phase 1+2 complete
  T040 (baseline + fixtures) ← FIRST
  T041-T049 (rewiring) ← sequential, each with sanity check
  T050-T054 (pipeline regression tests)
  T055-T056 (known-fix + backward-compat regression tests) ← CRITICAL
  T057 (full 200-step regression) ← final gate
     ↓ (GATE: T050 + T055 + T056 + T057 must pass)
Phase 4 [US2] ─── depends on Phase 3 gate
  T058-T068 (model + tests) ─┐
  T069-T071 (utils + tests) ─┼─ parallel tracks
  T072-T075 (script + test) ← depends on model + utils
     ↓
Phase 5 [US3] ─── depends on T066 (MulberryWrapper) + T072 (train script)
  T076-T077 (sampling + test) → T078-T079 (eval + test) → T080-T081 (integration)
     ↓
Phase 6 [US4] ─── depends on all above
  T082-T087 (full e2e + final gate)
```

## Test Organization

```
tests/
├── training/
│   ├── __init__.py
│   ├── baselines/
│   │   └── stage2_1_50step.json              # Pre-refactor baseline (T040)
│   ├── fixtures/
│   │   └── pre_refactor_checkpoint.pt        # Backward-compat fixture (T022)
│   ├── shared/
│   │   ├── __init__.py
│   │   ├── test_config.py                    # T011
│   │   ├── test_scheduler.py                 # T012
│   │   ├── test_gradient_tools.py            # T013
│   │   ├── test_batch_types.py               # T014
│   │   ├── test_dummy_data.py                # T015
│   │   ├── test_progress.py                  # T016
│   │   ├── test_grad_accumulation.py         # T017
│   │   ├── test_checkpointing.py             # T021
│   │   └── test_logging.py                   # T025
│   ├── curriculum/
│   │   ├── __init__.py
│   │   ├── test_stages.py                    # T031
│   │   ├── test_completion.py                # T032
│   │   ├── test_batch_loader.py              # T033
│   │   └── test_graduation.py               # T037
│   ├── diffusion/
│   │   ├── __init__.py
│   │   ├── test_corruption.py                # T071
│   │   ├── test_sampling.py                  # T077
│   │   └── test_eval_metrics.py              # T079
│   ├── test_optimizer_factory.py             # T039
│   ├── test_mulberry_model.py                # T068
│   ├── test_ar_pipeline_regression.py        # T050
│   ├── test_ar_checkpoint_roundtrip.py       # T051
│   ├── test_ar_forcing_modes.py              # T052
│   ├── test_ar_graduation.py                 # T053
│   ├── test_ar_optimizer_types.py            # T054
│   ├── test_known_fix_regressions.py         # T055
│   ├── test_checkpoint_backward_compat.py    # T056
│   ├── test_diffusion_pipeline.py            # T075
│   ├── test_diffusion_e2e.py                 # T082
│   └── test_ar_e2e.py                        # T084
```

## Parallel Execution Opportunities

### Phase 1: All extractions + unit tests fully parallel (3 workers)
```
Worker A: T001, T002, T008, T011, T012  (config, device, grad_accum + tests)
Worker B: T003, T004, T013              (scheduler, gradient_tools + tests)
Worker C: T005-T007, T014-T016          (dummy_data, batch_types, progress + tests)
→ Join at T009-T010 (__init__.py files)
```

### Phase 2: Three parallel tracks
```
Worker A: T018-T022   (checkpointing + test + fixture)
Worker B: T023-T025   (logging + test)
Worker C: T026-T033   (curriculum + tests)
→ Join at T034-T039   (graduation + optimizer + tests)
```

### Phase 4: Model + utils parallel
```
Worker A: T058-T068   (mulberry model + tests)
Worker B: T069-T071   (corruption + checkpoint adapter + tests)
→ Join at T072        (train_diffusion.py)
```

## Implementation Strategy

**MVP:** Phase 1-3 (shared library extraction + full AR regression test suite). Proves the architecture and provides safety net for every known bug fix.

**Full Feature:** Phase 4-6 adds diffusion training with its own test suite.

**Test Budget:**
- 11 unit test files covering extracted shared/curriculum modules
- 8 pipeline/regression tests covering AR safety (including known-fix regressions + backward compat)
- 4 diffusion-specific unit tests (corruption, sampling, eval, model)
- 3 end-to-end tests (diffusion e2e, AR e2e, backward compat)
- 2 final gate tests (full pytest suite)
- Total: ~28 test files, 87 tasks

**Key Testing Additions (from audit):**
- `test_known_fix_regressions.py` — explicitly verifies every documented bug fix survives refactor (bf16, eval corruption, graduation memory reset, LR resume, answer weighting)
- `test_checkpoint_backward_compat.py` — loads actual pre-refactor checkpoint fixture
- `test_grad_accumulation.py` — covers the missing grad_accumulation extraction
- Enhanced graduation tests verify side effect ORDER and MLP weight preservation (not just momentum reset)
- Corruption tests include statistical distribution validation and division-by-zero guards
- Sampling tests include numerical stability edge cases (extreme logits, degenerate model)
- All GPU tests marked with `@pytest.mark.gpu` + `skipif` + `timeout`
