# Implementation Plan: Diffusion Training Infrastructure

**Feature:** Diffusion Training on Blueberry
**Created:** 2026-03-14
**Prerequisites:** research.md, data-model.md, contracts/interfaces.md

---

## Phase 1: Shared Library Extraction (from train_olympiad.py)

**Goal:** Extract model-agnostic utilities and curriculum management into `src/training/{shared,curriculum}/`, rewire `train_olympiad.py` to import from them. Zero behavior change.

### Task 1.1: Extract shared/ utilities
**Files:** `src/training/shared/{progress,device,config,scheduler,gradient_tools,dummy_data,batch_types}.py`
**Source:** train_olympiad.py lines as mapped in docs/00-Monolith-Refactor.md
**Method:** Copy code into skeleton files, replace originals with imports
**Risk:** Zero — pure functions with no side effects
**Validation:** `python src/train_olympiad.py --max-steps 10 --no-wandb --start-stage 0 --batch-size 32` produces identical output

Subtasks:
- 1.1.1: Fill `shared/config.py` — `load_config()` (lines 1272-1327)
- 1.1.2: Fill `shared/device.py` — `setup_backends()` (lines 59-87) + `setup_device()` (lines 2301-2333)
- 1.1.3: Fill `shared/scheduler.py` — `create_lr_scheduler()` (lines 1584-1616)
- 1.1.4: Fill `shared/gradient_tools.py` — `compute_gradient_concentration()` (lines 1741-1856)
- 1.1.5: Fill `shared/dummy_data.py` — `create_dummy_dataloader()` (lines 1330-1377)
- 1.1.6: Fill `shared/batch_types.py` — `TrainingBatch` + `DiffusionBatch` dataclasses
- 1.1.7: Fill `shared/progress.py` — `TrainingProgressBar` class (lines 167-363)
- 1.1.8: Rewire train_olympiad.py to import from shared/ (replace inline definitions with imports)
- 1.1.9: Smoke test — verify 10-step training run matches pre-refactor

### Task 1.2: Extract shared/checkpointing.py
**Files:** `src/training/shared/checkpointing.py`
**Source:** train_olympiad.py lines 2229-2261, 4350-4390
**Risk:** Low — but must preserve backward-compatible checkpoint loading
**Validation:** Load an existing checkpoint, verify training resumes correctly

Subtasks:
- 1.2.1: Fill `GracefulKiller` (with `nocheckpoint` + `prompt_for_checkpoint`)
- 1.2.2: Fill `CheckpointAdapter` protocol + `ARCheckpointAdapter`
- 1.2.3: Fill `save_training_state()` / `load_training_state()`
- 1.2.4: Rewire train_olympiad.py checkpoint code to use adapters
- 1.2.5: Test: save checkpoint, kill, resume — verify no state loss

### Task 1.3: Extract shared/logging.py
**Files:** `src/training/shared/logging.py`
**Source:** train_olympiad.py lines 2893-2913, 3834-3992
**Risk:** Low — re-exports existing `init_wandb`, adds new helpers
**Validation:** WandB dashboard shows identical metric names and structure

Subtasks:
- 1.3.1: Import and re-export from `olympiad_data.training.wandb_logger`
- 1.3.2: Implement `log_base_metrics()`, `log_curriculum_metrics()`, `log_optimizer_metrics()`
- 1.3.3: Rewire train_olympiad.py WandB logging to use helpers
- 1.3.4: Verify WandB output matches pre-refactor

### Task 1.4: Extract curriculum/ system
**Files:** `src/training/curriculum/{stages,system,completion,batch_loader}.py`
**Source:** train_olympiad.py lines as mapped in docs/00-Monolith-Refactor.md
**Risk:** Low — these are already somewhat factored
**Validation:** Curriculum stages load, advance, and graduate correctly

Subtasks:
- 1.4.1: Fill `curriculum/stages.py` — re-export from `olympiad_data.curriculum`
- 1.4.2: Fill `curriculum/system.py` — `CurriculumSystem` dataclass + factory (lines 1380-1582)
- 1.4.3: Fill `curriculum/completion.py` — `create_completion_trackers()` (lines 2181-2227)
- 1.4.4: Fill `curriculum/batch_loader.py` — `fetch_batch()` unifying 5 branches (lines 3214-3264)
- 1.4.5: Rewire train_olympiad.py to use extracted curriculum modules
- 1.4.6: Test: run through stage 2.1 → 2.2 graduation

### Task 1.5: Extract curriculum/graduation.py (consolidation)
**Files:** `src/training/curriculum/graduation.py`
**Source:** train_olympiad.py lines 3352-3513 + 4246-4349
**Risk:** Medium — consolidating two paths with subtle differences
**Validation:** Both grok-based and legacy graduation paths still trigger correctly

Subtasks:
- 1.5.1: Implement `GraduationContext` with all 16 fields
- 1.5.2: Implement `check_and_graduate()` — detect graduation condition
- 1.5.3: Implement `execute_graduation()` — execute all 12 side effects in order
- 1.5.4: Replace both graduation paths in train_olympiad.py with single call
- 1.5.5: Test: run to graduation boundary, verify all side effects fire

### Task 1.6: Extract optimizer_factory.py
**Files:** `src/training/optimizer_factory.py`
**Source:** train_olympiad.py lines 2477-2642, 2953-2994
**Risk:** Low — consolidates 3 duplicate creation sites
**Validation:** All 4 optimizer types initialize correctly

Subtasks:
- 1.6.1: Implement `create_optimizer()` supporting AdamW, DeepNested, Trust, Lagrangian
- 1.6.2: Add `param_fn` for JEPA parameter filtering
- 1.6.3: Replace all 3 optimizer creation sites in train_olympiad.py
- 1.6.4: Test: each optimizer type initializes and steps correctly

### Task 1.7: Integration test
**Risk:** This is the gate before Phase 2
**Validation:** Full 200-step regression test

Subtasks:
- 1.7.1: Run 200 steps on stage 2.1 with refactored train_olympiad.py
- 1.7.2: Compare loss curve, metrics, and graduation behavior to pre-refactor baseline
- 1.7.3: Test checkpoint save/resume
- 1.7.4: Test Ctrl+C graceful shutdown

---

## Phase 2: Diffusion Model + Training Script

**Goal:** Build mulberry model and train_diffusion.py. End state: training DFM on the curriculum.

### Task 2.1: Create mulberry model
**Files:** `src/models/mulberry/{mulberry_config.py,mulberry_layers.py,mulberry_llm.py,mulberry_wrapper.py,__init__.py}`
**Method:** Copy blueberry, modify for DFM
**Risk:** Medium — architectural changes to attention + adding AdaLN

Subtasks:
- 2.1.1: Copy blueberry to mulberry directory
- 2.1.2: Create `MulberryConfig` extending `BlueberryConfig` with:
  - `noise_schedule: str = "linear"`
  - `num_sampling_steps: int = 64`
  - `time_embed_dim: int = 256` (sinusoidal dim)
  - `cond_dim: int = 128` (conditioning dimension)
  - `adaln_zero_init: bool = True`
- 2.1.3: Modify `MultiHeadAttention`:
  - Remove KV cache (past_kv, use_cache params)
  - Set `is_causal = False` always
- 2.1.4: Create `AdaLNZero` module:
  - `nn.Linear(cond_dim, 6 * dim, bias=True)` — zero-initialized
  - `modulate(x, shift, scale) -> x * (1 + scale) + shift`
- 2.1.5: Create `TimestepEmbedder`:
  - Sinusoidal(time_embed_dim) → Linear → SiLU → Linear → cond_dim
- 2.1.6: Modify `TransformerBlock`:
  - Replace `RMSNorm` with `AdaLNZero` modulation
  - Accept `cond` vector from timestep embedder
  - Apply gate to sublayer outputs: `residual + gate * sublayer(modulated_x)`
- 2.1.7: Create `DiffusionFinalLayer`:
  - AdaLN(shift, scale only) + zero-initialized output projection
- 2.1.8: Modify `MulberryLLM.forward()`:
  - Input: `(x_t: Tensor[B,T], time: Tensor[B]) -> logits[B,T,V]`
  - Embed x_t, compute timestep conditioning, pass through blocks
  - No token shifting (predict at same positions, not next-token)
- 2.1.9: Create `MulberryWrapper`:
  - `forward(input_ids, timesteps, labels=None, corruption_mask=None) -> dict`
  - Loss: CE on corrupted positions (or all positions)
  - `sample(prompt_ids, gen_length, num_steps, temperature) -> Tensor`
- 2.1.10: Register in ModelRegistry as `"mulberry"`

### Task 2.2: Create mulberry config
**Files:** `configs/mulberry_88m.yaml`
**Risk:** Zero

Subtasks:
- 2.2.1: Create config matching blueberry dimensions + diffusion params
- 2.2.2: Verify model instantiates with correct parameter count (~93M with AdaLN)

### Task 2.3: Implement training/diffusion/corruption.py
**Files:** `src/training/diffusion/corruption.py`
**Risk:** Low — straightforward math

Subtasks:
- 2.3.1: Implement `LinearSchedule` (kappa, d_kappa, rate)
- 2.3.2: Implement `corrupt_tokens(clean_ids, t, schedule, vocab_size)`:
  - For each token: with probability `kappa(t)`, keep clean; else replace with uniform random
  - Return `(corrupted_ids, corruption_mask)`
- 2.3.3: Unit test: at t=0 output equals input, at t=1 output is fully random

### Task 2.4: Implement training/diffusion/sampling.py
**Files:** `src/training/diffusion/sampling.py`
**Risk:** Medium — CTMC Euler solver is the most complex new code

Subtasks:
- 2.4.1: Implement `euler_sample()`:
  - Start from uniform random tokens
  - For each step: model predicts p(x_1|x_t,t), compute jump probabilities, update
  - Last step: take direct sample/argmax
  - Cast logits to float32 before softmax, use float64 for categorical
- 2.4.2: Handle prompt conditioning (prompt tokens fixed, only denoise generation region)
- 2.4.3: Smoke test: random model + sampling produces tokens (not necessarily good ones)

### Task 2.5: Implement training/diffusion/eval_metrics.py
**Files:** `src/training/diffusion/eval_metrics.py`
**Risk:** Low — wraps sampling + existing grading pipeline

Subtasks:
- 2.5.1: Implement `compute_diffusion_accuracy_batch()`:
  - Extract prompts from batch (everything before scratchpad)
  - Generate via `euler_sample()`
  - Extract answers using existing `extract_answer_from_tags()`
  - Grade using existing pipeline
  - Return accuracy dict compatible with curriculum graduation

### Task 2.6: Implement DiffusionCheckpointAdapter
**Files:** `src/training/shared/checkpointing.py` (add to existing)
**Risk:** Low

Subtasks:
- 2.6.1: Implement `DiffusionCheckpointAdapter.save_state()` — model, optimizer, step
- 2.6.2: Implement `DiffusionCheckpointAdapter.load_state()` — restore all state

### Task 2.7: Create train_diffusion.py
**Files:** `src/train_diffusion.py`
**Risk:** Medium — must correctly compose all shared + diffusion modules
**Target:** ~400-500 lines

Subtasks:
- 2.7.1: CLI argument parsing (compose base + curriculum + diffusion args)
- 2.7.2: Setup phase:
  - `setup_backends()` + `setup_device()`
  - `load_config()` + model creation via ModelRegistry
  - `create_optimizer()` + `create_lr_scheduler()`
  - `create_curriculum_system()`
  - `DiffusionCheckpointAdapter` + optional checkpoint resume
  - `init_wandb()`
- 2.7.3: Training loop:
  - `fetch_batch()` from curriculum
  - Sample timesteps `t ~ U[0, 1-eps]`
  - `corrupt_tokens(batch.target_ids, t, schedule, vocab_size)`
  - `model(corrupted, t, labels=clean, corruption_mask=mask)`
  - Backward, grad clip, optimizer step, scheduler step
  - `check_and_graduate()` with appropriate `GraduationContext`
- 2.7.4: Eval loop (every N steps):
  - `compute_diffusion_accuracy_batch()`
  - Log metrics, record for graduation
- 2.7.5: Checkpointing + graceful shutdown
- 2.7.6: Debug sample output (show corrupted → denoised → target)

### Task 2.8: End-to-end smoke test
**Risk:** This is the final gate
**Validation:** Diffusion training runs, loss decreases, eval produces answers

Subtasks:
- 2.8.1: `python src/train_diffusion.py --config configs/mulberry_88m.yaml --start-stage 2.1 --max-steps 100 --no-wandb --batch-size 32`
- 2.8.2: Verify loss decreases from ~10.8 (ln(49152)) to <8 within 100 steps
- 2.8.3: Run eval at step 100 — verify sampling produces token sequences (accuracy may be 0%)
- 2.8.4: Test checkpoint save/resume
- 2.8.5: Test Ctrl+C graceful shutdown

---

## Dependency Graph

```
Phase 1 (sequential within, parallel where noted):
  1.1 (shared/) ─────────────────────┐
  1.2 (checkpointing) ──── can ──────┤
  1.3 (logging) ─────── parallel ────┤
  1.4 (curriculum) ──────────────────┤
  1.5 (graduation) ← depends on 1.4 ┤
  1.6 (optimizer_factory) ───────────┤
  1.7 (integration test) ← ALL ─────┘

Phase 2 (after Phase 1 passes):
  2.1 (mulberry model) ─────────────────────┐
  2.2 (config) ← depends on 2.1 ────────────┤
  2.3 (corruption) ──── can ─────────────────┤
  2.4 (sampling) ──── parallel ──────────────┤
  2.5 (eval_metrics) ← depends on 2.4 ──────┤
  2.6 (checkpoint adapter) ──────────────────┤
  2.7 (train_diffusion.py) ← depends on ALL ┤
  2.8 (smoke test) ← depends on 2.7 ────────┘
```

## Estimated Scope
- Phase 1: ~15 tasks, ~2000 lines moved (not written — extracted and rewired)
- Phase 2: ~12 tasks, ~1500 lines new code (model ~600, diffusion utils ~400, training script ~500)
- Total: ~27 tasks across 2 phases
