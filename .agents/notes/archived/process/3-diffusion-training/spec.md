# Feature Specification: Diffusion Training Infrastructure

**Feature Name:** Diffusion Training on Blueberry
**Short Name:** diffusion-training
**Created:** 2026-03-14
**Status:** Draft

---

## Overview

Build the infrastructure to train a discrete flow matching (DFM) diffusion language model on the existing Olympiad-AI curriculum. This involves two major workstreams: (1) extracting shared training infrastructure from the 4413-line `train_olympiad.py` monolith into a reusable library, and (2) building the diffusion model ("mulberry") and its training script on top of that shared library.

The end state is a working `train_diffusion.py` that trains a copy of blueberry (88M param transformer) modified for discrete flow matching, using the same curriculum stages and data pipeline as the existing AR training.

## User Scenarios & Acceptance Criteria

### Scenario 1: Researcher runs diffusion training on existing curriculum
**Given** the existing curriculum stages (arithmetic through competition math)
**When** the researcher runs `python src/train_diffusion.py --config configs/mulberry_88m.yaml --start-stage 0`
**Then** the model trains on curriculum stages using discrete flow matching, logs metrics to WandB, saves checkpoints, and graduates between stages using the same criteria as AR training.

**Acceptance Criteria:**
- Training starts and produces decreasing loss within the first 100 steps
- WandB logs show diffusion-specific metrics (corruption level, denoising accuracy, sampling quality)
- Checkpoints save and resume correctly (model, optimizer, scheduler, curriculum state)
- Stage graduation works identically to AR training (completion criteria, stage advancement)
- Ctrl+C triggers graceful shutdown with checkpoint prompt

### Scenario 2: Researcher evaluates diffusion model accuracy
**Given** a diffusion model at any training stage
**When** evaluation runs (every N steps, same as AR)
**Then** the model generates answers via iterative denoising (not autoregressive), extracts answers, and reports gen_em/AIME accuracy using the same grading pipeline.

**Acceptance Criteria:**
- Diffusion sampling produces coherent token sequences from fully masked input
- Answer extraction and grading reuse the existing pipeline
- Evaluation metrics are comparable to (though not necessarily matching) AR model metrics
- Evaluation does not corrupt model state (same guarantee as AR eval)

### Scenario 3: Researcher continues using AR training unchanged
**Given** the existing `train_olympiad.py` and all its configurations
**When** the researcher runs any existing training command
**Then** behavior is identical to before the refactor — no regressions in training, eval, graduation, checkpointing, or metrics.

**Acceptance Criteria:**
- All existing training commands produce identical behavior
- Existing checkpoints load correctly
- All 4 optimizer types (AdamW, DeepNested, Trust, Lagrangian) work
- All forcing modes (teacher, professor, student, hyper, JEPA) work
- Curriculum graduation (both grok-based and legacy paths) works
- WandB metric names and structure unchanged

### Scenario 4: Researcher smoke-tests diffusion model quickly
**Given** a fresh checkout
**When** the researcher runs a quick smoke test: `python src/train_diffusion.py --config configs/mulberry_88m.yaml --max-steps 100 --no-wandb --batch-size 32 --start-stage 0`
**Then** training completes in under 5 minutes with no errors, demonstrating the full pipeline works.

**Acceptance Criteria:**
- Smoke test completes without errors
- Loss decreases (even slightly) over 100 steps
- No CUDA OOM on 32GB VRAM with batch_size=32

## Functional Requirements

### FR1: Shared Training Library Extraction
Extract model-agnostic infrastructure from `train_olympiad.py` into `src/training/shared/` so both AR and diffusion training can import it.

**FR1.1:** Progress bar, device setup, config loading, LR scheduler, gradient tools, graceful shutdown, and dummy data utilities are extracted and importable.
**FR1.2:** `train_olympiad.py` imports from `training.shared` instead of defining these inline. Behavior is identical.
**FR1.3:** Checkpoint save/load uses an adapter pattern supporting both AR (ProfessorForcingTrainer format) and diffusion checkpoint formats. Existing checkpoints remain loadable.
**FR1.4:** Shared `TrainingBatch` and `DiffusionBatch` types defined in `training.shared.batch_types`.
**FR1.5:** WandB logging re-exports existing `olympiad_data.training.wandb_logger.init_wandb` (no duplication) and adds metric group helpers.

### FR2: Curriculum System Extraction
Extract curriculum management into `src/training/curriculum/` as a model-agnostic system.

**FR2.1:** Stage parsing, completion tracking, and batch loading extracted and usable by both training scripts.
**FR2.2:** Graduation logic consolidated from two duplicate paths (~210 lines each) into a single `check_and_graduate()` with `GraduationContext` providing all needed references for side effects.
**FR2.3:** The curriculum system (tokenizer, shard manager, sampler, async loader) is created via a factory function returning a `CurriculumSystem` dataclass.
**FR2.4:** Diffusion training uses identical curriculum stages, problem generators, and graduation criteria as AR training.

### FR3: Mulberry Diffusion Model
Create a discrete flow matching model by modifying blueberry's architecture.

**FR3.1:** Mulberry is registered in `ModelRegistry` as `"mulberry"` and lives in `src/models/mulberry/`.
**FR3.2:** Architecture modifications from blueberry:
  - Bidirectional attention (causal mask removed)
  - AdaLN-Zero timestep conditioning in each transformer block
  - Zero-initialized output head
  - No KV cache
**FR3.3:** Model accepts `(corrupted_ids, timestep)` and returns logits predicting clean tokens at all positions.
**FR3.4:** Model config (`configs/mulberry_88m.yaml`) matches blueberry's dimensions (512 hidden, 8 heads, 22 layers, GQA) plus diffusion-specific params (noise schedule type, number of sampling steps).

### FR4: Diffusion Training Pipeline
Build the discrete flow matching training loop.

**FR4.1:** Token corruption: linear schedule `kappa(t) = t`, replacing clean tokens with uniform random tokens at rate `t`.
**FR4.2:** Training objective: cross-entropy loss predicting clean tokens from corrupted input, sampled at random timesteps `t ~ U[0, 1-epsilon]`.
**FR4.3:** Sampling: CTMC Euler solver generating tokens from fully masked/random initial state over configurable number of steps (default 64).
**FR4.4:** Training loop uses shared infrastructure (progress bar, checkpointing, scheduler, gradient accumulation, WandB logging).
**FR4.5:** Evaluation uses diffusion sampling to generate answers, then feeds through existing answer extraction and grading pipeline.

### FR5: Diffusion Training Script
`src/train_diffusion.py` as a thin orchestrator (~400-500 lines).

**FR5.1:** CLI args composed from `training.args.base` + `training.args.curriculum` + `training.args.diffusion` (no AR-specific args).
**FR5.2:** Supports all curriculum features: stage start/end, graduation, completion tracking, async data loading.
**FR5.3:** Supports checkpoint save/resume with diffusion-specific state.
**FR5.4:** Supports WandB logging with diffusion-specific metric names.
**FR5.5:** Supports graceful shutdown (Ctrl+C → optional checkpoint save).

## Non-Functional Requirements

### NFR1: Zero Regression
The refactor must not change any behavior of the existing AR training pipeline. This is verified by running a short training run before and after and comparing metrics.

### NFR2: VRAM Budget
The diffusion model must train within 32GB VRAM on a single RTX 5090 at batch_size=32, seq_len=330. The bidirectional attention (no causal mask) uses more memory than causal — this must fit.

### NFR3: Training Speed
Diffusion training steps may be slower than AR (bidirectional attention is ~2x compute of causal for same seq_len). This is acceptable. Target: at least 5 steps/sec at batch_size=32.

### NFR4: Code Organization
Each extracted module has a single responsibility. No module exceeds 500 lines. The training scripts (`train_olympiad.py`, `train_diffusion.py`) are orchestrators importing from the library, not monoliths.

## Scope

### In Scope
- Extracting `training/shared/` and `training/curriculum/` from `train_olympiad.py`
- Rewiring `train_olympiad.py` to import from extracted modules
- Building mulberry model (blueberry + DFM modifications)
- Building `train_diffusion.py` with full curriculum support
- Building `training/diffusion/` (corruption, sampling, eval, debug)
- Mulberry config file
- Smoke test demonstrating end-to-end diffusion training

### Out of Scope
- Extracting `training/ar/` from `train_olympiad.py` (Phase 4 of refactor plan — deferred)
- AR-to-diffusion weight conversion (attention mask annealing)
- Few-step distillation (FS-DFM)
- Comparative benchmarking AR vs diffusion
- Optimizing diffusion sampling speed
- Variable-length generation (fixed canvas for now, padded to max)

## Dependencies

- Existing curriculum system (`src/olympiad_data/`) must remain stable
- Existing `ModelRegistry` pattern for model registration
- Existing tokenizer (StarCoder2-15b + 27 special math tokens)
- Meta's `facebookresearch/flow_matching` library as reference (not a dependency — we implement our own)

## Assumptions

1. Linear noise schedule `kappa(t) = t` is sufficient for initial experiments (can be swapped later)
2. 64 sampling steps provides adequate generation quality for evaluation
3. Blueberry's GQA architecture works with bidirectional attention (no fundamental incompatibility)
4. The curriculum's problem format (`<|Q|>...<|S|>...<|A|>...`) works for diffusion training without modification
5. AdaLN-Zero is the right timestep conditioning approach (vs simpler additive embedding)
6. bf16 autocast works for diffusion training (same as AR — no GradScaler needed)
7. Padding to fixed canvas length (330 tokens) is acceptable for initial experiments

## Success Criteria

1. `train_diffusion.py` trains mulberry through at least stage 2.1 (basic addition) with decreasing loss
2. Diffusion-sampled answers achieve >0% exact match accuracy on stage 2.1 within 10k steps (proving the pipeline works end-to-end, not that it matches AR performance)
3. `train_olympiad.py` passes a regression test: identical metrics for 200 steps on stage 2.1 before and after refactor
4. The combined `training/` library is <3000 lines total (excluding diffusion-specific code)
5. `train_diffusion.py` is <500 lines (proving the shared library carries its weight)

## Key Entities

| Entity | Description |
|--------|-------------|
| `TrainingBatch` | Shared batch type: input_ids, target_ids, attention_mask |
| `DiffusionBatch` | Extended batch: adds timesteps, corruption_mask |
| `CurriculumSystem` | Dataclass bundling tokenizer, sampler, shard_manager, curriculum_state, async_loader |
| `GraduationContext` | Rich context for graduation side effects (16 fields) |
| `CheckpointAdapter` | Protocol for format-specific checkpoint save/load |
| `MulberryConfig` | Diffusion model config (blueberry dims + noise schedule, sampling steps, AdaLN params) |
| `LinearSchedule` | Noise schedule: kappa(t) = t |

## Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| Bidirectional attention OOMs at seq_len=330, batch=32 | Blocks training | Profile VRAM early; reduce batch size or use gradient checkpointing |
| Extraction breaks subtle AR behavior | Regression in production training | Run 200-step comparison test after each extraction phase |
| AdaLN-Zero adds too many parameters | Model size exceeds target | AdaLN adds ~6 params per block per dim — negligible at 88M scale |
| Diffusion model produces garbage on math | Wasted effort | Success criteria is >0% accuracy — proving pipeline works, not SOTA results |
| Curriculum assumes AR token ordering | Data pipeline breaks for diffusion | Test early: diffusion uses same tokenized data, just different loss computation |
