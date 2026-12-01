# Monolith Refactor: train_olympiad.py → Shared Training Library

**Date:** 2026-03-09
**Status:** Planning
**Motivation:** Building a diffusion LM (mulberry) alongside existing AR models. Need shared infrastructure without polluting the 4413-line monolith.

---

## Context

`train_olympiad.py` is 4413 lines combining AR-specific logic, curriculum management, and general training infrastructure. We're building a discrete flow matching diffusion LM that needs the same curriculum system but fundamentally different forward/loss/generation paths. Rather than fork the monolith, we extract shared infrastructure into a library both scripts can import.

## Classification Summary

| Category | Lines | % | Description |
|----------|-------|---|-------------|
| AR-specific | ~1200 | 27% | Generation, AIME eval, professor forcing, JEPA, forcing modes, memory health |
| Curriculum-specific | ~700 | 16% | Stage parsing, sampler creation, graduation, completion tracking |
| Shared/model-agnostic | ~700 | 16% | Progress bar, device setup, config, checkpointing, scheduler, gradient tools |
| Mixed (setup + loop) | ~1800 | 41% | main() setup, training loop, metrics logging, CLI args |

## Target Structure

```
src/training/
├── __init__.py
├── shared/                          # Model-agnostic infrastructure
│   ├── __init__.py
│   ├── progress.py                  # TrainingProgressBar (167-363)
│   ├── device.py                    # CUDA/cuDNN setup (2301-2333)
│   ├── config.py                    # load_config(), YAML flattening (1272-1327)
│   ├── checkpointing.py             # Save/load/GracefulKiller (2229-2261, 4350-4363)
│   ├── scheduler.py                 # create_lr_scheduler() (1584-1616)
│   ├── gradient_tools.py            # compute_gradient_concentration() (1741-1856)
│   ├── logging.py                   # WandB init + metric group helpers (2893-2913, 3834-3992)
│   ├── grad_accumulation.py         # Accumulation loop logic (3266-3338)
│   ├── batch_types.py               # Shared TrainingBatch, DiffusionBatch dataclasses
│   └── dummy_data.py                # create_dummy_dataloader() (1330-1377)
│
├── curriculum/                      # Olympiad-AI curriculum (model-agnostic!)
│   ├── __init__.py
│   ├── stages.py                    # parse_stage_id(), stage_to_numeric() (365-490)
│   ├── system.py                    # create_curriculum_training_system() (1380-1582)
│   ├── graduation.py                # Unified graduation handler (3352-3513 + 4246-4349)
│   ├── completion.py                # create_completion_trackers() (2181-2227)
│   └── batch_loader.py              # Batch fetching with 5 paths unified (3214-3264)
│
├── ar/                              # Autoregressive-specific
│   ├── __init__.py
│   ├── generation.py                # _simple_generate(), fallback (2065-2178)
│   ├── eval_metrics.py              # compute_aime_accuracy_batch() (1859-2063)
│   ├── debug_output.py              # Sample debugging (3995-4244)
│   ├── forcing_modes.py             # Forcing mode determination (3141-3199)
│   ├── memory_health.py             # compute_memory_health() (2661-2770)
│   └── jepa.py                      # train_step_jepa() (1618-1738)
│
├── diffusion/                       # Diffusion-specific (NEW)
│   ├── __init__.py
│   ├── corruption.py                # Noise schedules, token corruption
│   ├── sampling.py                  # Iterative denoising loop
│   ├── eval_metrics.py              # Diffusion-specific accuracy computation
│   └── debug_output.py              # Diffusion-specific sample debugging
│
├── optimizer_factory.py             # Unified optimizer creation (2477-2642)
└── args/                            # CLI argument groups
    ├── __init__.py
    ├── base.py                      # Config + Training + Data args (~70 args)
    ├── ar_args.py                   # ProfessorForcing + Memory + Focal (~57 args)
    ├── curriculum_args.py           # Curriculum-specific (~12 args)
    └── diffusion_args.py            # Diffusion-specific (NEW)
```

Training scripts become thin orchestrators:
```
src/
├── train_olympiad.py      # AR training — imports from training/{shared,curriculum,ar}
├── train_diffusion.py     # Diffusion training — imports from training/{shared,curriculum,diffusion}
```

## Source Line Mapping

### shared/progress.py
- **Source:** train_olympiad.py lines 167-363
- **Class:** `TrainingProgressBar`
- **Dependencies:** tqdm, sys, threading
- **Notes:** Metric names in `update()` are AR-flavored (loss_nll, disc_accuracy) — parameterize or accept generic dict

### shared/device.py
- **Source:** train_olympiad.py lines 2301-2333
- **Function:** `setup_device(args) -> torch.device`
- **Dependencies:** torch, cuDNN backend flags
- **Notes:** Blackwell/FP8 detection, cuDNN flags

### shared/config.py
- **Source:** train_olympiad.py lines 1272-1327
- **Function:** `load_config(path) -> dict`
- **Dependencies:** yaml
- **Notes:** Flattens nested YAML, clean extraction

### shared/checkpointing.py
- **Source:** train_olympiad.py lines 2229-2261 (GracefulKiller), 4350-4363 (save logic)
- **Classes/Functions:** `GracefulKiller`, `save_checkpoint()`, `load_checkpoint()`
- **Dependencies:** signal, torch, pathlib
- **Notes:** Checkpoint format differs between JEPA/ProfessorForcing/plain — need adapter pattern or generic dict

### shared/scheduler.py
- **Source:** train_olympiad.py lines 1584-1616
- **Function:** `create_lr_scheduler(optimizer, warmup_steps, max_steps, min_lr_ratio=0.1)`
- **Dependencies:** torch.optim.lr_scheduler
- **Notes:** LambdaLR with warmup + cosine decay. Clean extraction.

### shared/gradient_tools.py
- **Source:** train_olympiad.py lines 1741-1856
- **Function:** `compute_gradient_concentration(model, top_k=128) -> dict`
- **Dependencies:** torch
- **Notes:** GPU-optimized, single `.tolist()` call. Perfect extraction candidate.

### shared/logging.py
- **Source:** train_olympiad.py lines 2893-2913 (WandB init), 3834-3992 (metric logging)
- **Functions:** `init_wandb(args, config)`, `log_training_metrics(metrics, step)`, metric group helpers
- **Dependencies:** wandb
- **Notes:** 160 lines of conditional WandB logs. Break into `log_base_metrics()`, `log_curriculum_metrics()`, `log_optimizer_metrics()`, etc.

### shared/grad_accumulation.py
- **Source:** train_olympiad.py lines 3266-3338
- **Function:** `accumulation_step(trainer, batch, micro_step, grad_accum_steps, ...) -> metrics`
- **Dependencies:** Trainer protocol (train_step interface)
- **Notes:** Needs a `Trainer` protocol/ABC with `train_step()`, `zero_grad()`, `step_optimizers()`

### shared/dummy_data.py
- **Source:** train_olympiad.py lines 1330-1377
- **Function:** `create_dummy_dataloader(vocab_size, seq_len, batch_size, num_batches)`
- **Dependencies:** torch.utils.data
- **Notes:** Clean extraction.

### curriculum/stages.py
- **Source:** train_olympiad.py lines 365-490
- **Functions:** `parse_stage_id()`, `stage_to_numeric()`, `stage_reached_end()`
- **Dependencies:** STAGE_CONFIGS, SUBSTAGE_CONFIGS, LEGACY_STAGE_MAP
- **Notes:** Already imported from olympiad_data.curriculum — may just need re-export

### curriculum/system.py
- **Source:** train_olympiad.py lines 1380-1582
- **Function:** `create_curriculum_training_system(config, args, device) -> CurriculumSystem`
- **Dependencies:** MaskedTokenizer, ShardManager, CurriculumSampler, etc.
- **Notes:** Returns a named tuple or dataclass with all components. 200 lines of init logic.

### curriculum/graduation.py
- **Source:** train_olympiad.py lines 3352-3513 (grok path) + 4246-4349 (legacy path)
- **Function:** `check_and_graduate(curriculum_state, completion_tracker, metrics, ...) -> GraduationResult`
- **Dependencies:** CurriculumState, CompletionTracker, model memory reset
- **Notes:** CONSOLIDATES two duplicate paths (~210 lines). Biggest maintenance win. Graduation side effects (memory reset, cache clear, mode switch) passed as callbacks.

### curriculum/completion.py
- **Source:** train_olympiad.py lines 2181-2227
- **Function:** `create_completion_trackers(run_config) -> dict`
- **Dependencies:** RunConfig, CompletionTracker
- **Notes:** Clean extraction.

### curriculum/batch_loader.py
- **Source:** train_olympiad.py lines 3214-3264
- **Function:** `fetch_batch(async_loader, sampler, dataloader, ...) -> TrainingBatch`
- **Dependencies:** AsyncCurriculumLoader, CurriculumSampler, TrainingBatch
- **Notes:** Unifies 5 conditional branches into single function with strategy pattern.

### ar/generation.py
- **Source:** train_olympiad.py lines 2065-2178
- **Functions:** `simple_generate()`, `simple_generate_fallback()`
- **Dependencies:** Model with forward/generate interface
- **Notes:** Heavy coupling to TitanMAC memory flags. Keep AR-specific.

### ar/eval_metrics.py
- **Source:** train_olympiad.py lines 1859-2063
- **Function:** `compute_aime_accuracy_batch()`
- **Dependencies:** generation.py, answer extraction, grading
- **Notes:** 200 lines. Memory MLP save/restore around eval is critical.

### ar/debug_output.py
- **Source:** train_olympiad.py lines 3995-4244
- **Function:** `print_debug_samples(model, batch, tokenizer, step, ...)`
- **Dependencies:** Model forward, tokenizer decode, generation
- **Notes:** 250 lines, 3-way branch (JEPA/non-JEPA/dummy). Could also be a protocol method.

### ar/forcing_modes.py
- **Source:** train_olympiad.py lines 3141-3199
- **Function:** `determine_forcing_mode(args, start_stage, ...) -> str`
- **Dependencies:** CLI args (hyper_mode, pf_enabled, etc.)
- **Notes:** 58 lines of mode selection logic.

### ar/memory_health.py
- **Source:** train_olympiad.py lines 2661-2770
- **Function:** `compute_memory_health(model, logits=None) -> dict`
- **Dependencies:** Model with neural_memory attribute
- **Notes:** 110 lines of diagnostics. Currently a closure in main().

### ar/jepa.py
- **Source:** train_olympiad.py lines 1618-1738
- **Function:** `train_step_jepa(model, batch, optimizer, ...)`
- **Dependencies:** TitanJEPA model, optimizer protocols
- **Notes:** Self-contained training step. Clean extraction.

### optimizer_factory.py
- **Source:** train_olympiad.py lines 2477-2642 (initial) + 2953-2994 (vocab mismatch recreate)
- **Function:** `create_optimizer(model, args, config) -> (optimizer, scheduler)`
- **Dependencies:** AdamW, DeepNestedOptimizer, TrustOptimizer, LagrangianOptimizer
- **Notes:** Consolidates 3 duplicated creation sites into one factory. Returns tuple of (gen_optimizer, disc_optimizer_or_None, scheduler_or_None).

## Build Order

| Phase | Extract | Risk | Validates |
|-------|---------|------|-----------|
| 1 | `shared/` (all 10 files) | Zero — pure utilities | train_olympiad.py still works identically |
| 2 | `curriculum/` (5 files) | Low — consolidates graduation duplication | Curriculum stages still graduate correctly |
| 3 | `optimizer_factory.py` | Low — eliminates 3x duplication | All 4 optimizer types still initialize |
| 4 | `ar/` (7 files) | Medium — extracting from main() closures | AIME eval, generation, debug output unchanged |
| 5 | `diffusion/` (4 files) | N/A — new code | Built fresh using shared + curriculum |
| 6 | `train_diffusion.py` | N/A — new script | Thin orchestrator, ~400-500 lines |
| 7 | Slim `train_olympiad.py` | Medium — final rewire | Full regression: all stages, all modes |

Each phase is independently testable. Run existing training after each extraction to verify no regressions.

## Known Gotchas

1. **Closures over main() locals:** `compute_memory_health()` (line 2661) is defined inside main() and closes over local variables. Must be parameterized during extraction.
2. **Checkpoint format compatibility:** Existing checkpoints save trainer/optimizer state in a specific format. Extraction must preserve load compatibility. Solution: `CheckpointAdapter` protocol — AR adapter wraps `ProfessorForcingTrainer.save/load_checkpoint()`, diffusion adapter saves its own format.
3. **GradScaler=None convention:** All code paths handle `grad_scaler is None` (bf16 mode). Must be preserved in shared grad accumulation.
4. **Memory MLP save/restore around eval:** Critical fix in `compute_aime_accuracy_batch()`. Must not be lost during extraction.
5. **Duplicate graduation paths:** Lines 3352-3513 (grok/run-config) and 4246-4349 (legacy sampler). Consolidation is the goal but must handle both trigger mechanisms.
6. **LR scheduler resume bug fix:** Lines 2872-2890 recreate scheduler with `last_epoch=start_step-1`. Must be preserved in shared scheduler code.
7. **Module-level cuDNN setup:** `setup_cudnn_flash_attention()` (lines 59-87) runs at import time before main(). Must be preserved as `setup_backends()` in `shared/device.py`.
8. **Vocab mismatch model recreation:** Lines 2926-3021 recreate model+optimizer+trainer when `effective_vocab_size != model.vocab_size`. Not covered by optimizer_factory alone — needs a `reinitialize_model_stack()` function or similar.
9. **Duplicate logging:** `olympiad_data.training.wandb_logger` already has `init_wandb()`. `shared/logging.py` should wrap/re-export it, not redefine.
10. **TrainingBatch lives in AR code:** `TrainingBatch` namedtuple is defined in `professor_forcing.py`. Shared batch type needed in `shared/batch_types.py`.
11. **Graduation needs rich context:** 12+ side effects on graduation (memory reset, cache clear, mode switch, checkpoint, wandb log, etc.). Using `GraduationContext` dataclass instead of simple callback.

## Audit Findings (2026-03-09)

### Uncovered Code Blocks

These blocks exist in train_olympiad.py but are not assigned to any skeleton module:

| Lines | What | Size | Proposed Home |
|-------|------|------|---------------|
| 59-87 | `setup_cudnn_flash_attention()` module-level | 28 lines | `shared/device.py` as `setup_backends()` |
| 2773-2782 | `WeightSpectralAnalyzer` creation | 10 lines | `shared/gradient_tools.py` |
| 2926-3021 | Vocab mismatch model recreation | 95 lines | `optimizer_factory.py` or new `model_factory.py` |
| 3128-3129, 4218-4236 | EOS position EMA tracking | 20 lines | `ar/debug_output.py` |
| 3539-3806 (items 2-10) | Eval orchestration (grading debug, optimizer reward, per-stage recording, eval loss, memory health, progress bar, graduation recording, held-out validation) | ~200 lines | Remains in thin orchestrator; `ar/eval_metrics.py` gets `compute_held_out_validation()` |
| 3691-3797 | Held-out validation on fixed dataset | 106 lines | `ar/eval_metrics.py` as `compute_held_out_validation()` |
| 3988-3991 | Weight spectral alpha logging | 4 lines | `shared/logging.py` |

### Skeleton Fixes Applied

| Fix | File | Change |
|-----|------|--------|
| C1 | `shared/checkpointing.py` | Added `nocheckpoint` param, `prompt_for_checkpoint()` method |
| C3 | `ar/memory_health.py` | Fixed metric prefix to `memory_health/` |
| C4 | NEW `shared/batch_types.py` | Shared `TrainingBatch` + `DiffusionBatch` dataclasses |
| C5 | `shared/gradient_tools.py` + `ar/debug_output.py` | Added WeightSpectralAnalyzer ref + EOS tracking |
| I1 | `shared/device.py` | Added `setup_backends()` for module-level init |
| I4 | `shared/logging.py` | Re-exports existing `init_wandb`, adds metric group helpers |
| I7 | `curriculum/stages.py` | Fixed `parse_stage_id` return to `Union[int, str]` |
| I8 | `curriculum/graduation.py` | Added `GraduationContext` dataclass |
| M2 | `ar/eval_metrics.py` | Fixed default `max_gen_tokens` to 256 |
| M3 | `ar/generation.py` | Removed `temperature`, `use_amp` params |
| M5 | `optimizer_factory.py` | Added `param_fn` parameter for JEPA |
| M6 | `ar/eval_metrics.py` | Added `compute_held_out_validation()` skeleton |

## Diffusion Model Notes

The diffusion LM (codename: mulberry) will be a discrete flow matching model based on blueberry's architecture. Key differences from AR:
- **Forward:** `corrupt(tokens, t) → model(corrupted, t) → CE on corrupted positions`
- **Generation:** Iterative parallel denoising (not token-by-token)
- **Eval:** Same AIME accuracy concept but uses diffusion sampling instead of AR generation
- **No professor forcing, no KV cache, no causal mask**
- **New components:** AdaLN timestep conditioning, noise schedules, CTMC Euler sampling

See research notes for DFM vs MDLM comparison and implementation details.
