# Olympiad-AI Codebase Refactor & De-junking Audit
**Audit Date:** August 28, 2026  
**Scope:** Non-destructive audit for full codebase refactor.  
**Objective:** Identify all legacy, experimental, and extraneous components to remove or deprecate, while cleanly defining the core curriculum generators, curriculum loading/data pipeline, RL substrate, and model growth architecture.

---

## Executive Summary & Guiding Architectural Principles

Per the research pivot established on **2026-07-26** (documented in `CLAUDE.md`), the goal of **Olympiad-AI** is:
> Generate a high-SNR synthetic mathematics curriculum to seed mathematical reasoning in a compact dense transformer model (`morph_seed`), which is subsequently grown into a 1–4B parameter instruction-following model (`src/growth/`).

All prior research hypotheses centered on **Neural Long-Term Memory (Titans / TitanMAC)**, **Learned Optimization / Symplectic Integrators (Lagrangian, Snell, DMGD, Deep Nested)**, and **Adversarial Sequence Training (Professor Forcing)** have been dropped. 

This audit catalogs all junk and legacy code across the repository and categorizes every file into **Remove / Delete**, **Deprecate / Decouple**, **Archive**, or **Core (Retain)**.

---

## 1. Custom & Experimental Optimizers to Remove ("Stupid Optimizers")

The codebase contains numerous meta-learned, physics-inspired, and multi-scale optimizers located primarily in `src/titans_core/opt/` (and its duplicate `src/models/titans_core/opt/`), `src/training/optimizer_factory.py`, and `src/train_olympiad.py`.

### 1.1 Inventory of Optimizers to Remove

| Optimizer Name | Implementation File(s) | Key Classes / MLPs | Deletion Target |
|---|---|---|---|
| **`LagrangianOptimizer`** | `src/titans_core/opt/lagrangian_optimizer.py`<br>`src/models/titans_core/opt/lagrangian_optimizer.py`<br>`documentation/lagrangian-optimizer.md` | `LagrangianOptimizer`, `LagrangianMLP` (SiLU 14-dim residual feedback network, Størmer-Verlet symplectic leapfrog updates) | **DELETE** |
| **`SnellOptimizer` & `SnellOptimizerV11`** | `src/titans_core/opt/snell_optimizer.py`<br>`src/titans_core/opt/snell_optimizer_v11.py`<br>`src/titans_core/opt/snell_components/*` (7 files) | `SnellOptimizer`, `SnellOptimizerV11`, `RefractiveIndexMLP`, `TransitionDetector`, `GrokModeDetector`, `CoarseContextManager`, `OpticalPathMetaLoss` | **DELETE** |
| **`TrustOptimizer`** | `src/titans_core/opt/trust_optimizer.py`<br>`src/models/titans_core/opt/trust_optimizer.py` | `TrustOptimizer`, `TrustState`, `_fused_clip_grad_norm_` (2D activity × alignment quadrant tracking) | **DELETE** |
| **`DeepNestedOptimizer` & `NestedController`** | `src/titans_core/opt/deep_nested_optimizer.py`<br>`src/titans_core/opt/nested_controller.py` | `DeepNestedOptimizer`, `NestedController`, `L2RegressionMomentum`, `DirectUpdateMLP`, `ContinuumMemoryState` | **DELETE** |
| **`DMGDOptimizer` (Deep Momentum GD)** | `src/titans_core/opt/dmgd.py`<br>`src/models/titans_core/opt/dmgd.py` | `DMGDOptimizer`, `MomentumMLP` (learned neural momentum transformation) | **DELETE** |
| **`ContinuumOptimizer` & `CMS`** | `src/titans_core/opt/continuum_optimizer.py`<br>`src/titans_core/opt/cms.py` | `ContinuumOptimizer`, `ContinuumMemorySystem` (multi-timescale update scheduler) | **DELETE** |
| **`UnrolledMetaTrainer` & `SimplifiedMetaTrainer`** | `src/titans_core/opt/meta_trainer.py` | `UnrolledMetaTrainer`, `SimplifiedMetaTrainer` ($k$-step unrolled inner-loop differentiation) | **DELETE** |
| **Spectral / Curvature Diagnostics** | `src/titans_core/opt/weight_spectral.py`<br>`src/titans_core/opt/hessian_spectral.py` | `WeightSpectralAnalyzer`, `HessianSpectralAnalyzer` | **DELETE** |

### 1.2 Training Wiring & Factory Cleanup
* **`src/training/optimizer_factory.py`**:
  * Remove dynamic imports of `DeepNestedOptimizer`, `TrustOptimizer`, `LagrangianOptimizer`.
  * Remove `_get_adamw_params()` filter that explicitly checked for `neural_memory.memory_mlp`.
  * Simplify factory to standard PyTorch `AdamW` (with fused CUDA support) and optional `AdEMAMixB1Zero` (for MORPH seed pretraining).
* **`src/train_olympiad.py`**:
  * Remove CLI flags: `--use-deep-nested-optimizer`, `--use-cms-updates`, `--meta-warmup-steps`, `--no-nested-accuracy-signal`, `--trust-optimizer`, `--lagrangian-optimizer`, `--lagrangian-warmup`, `--lagrangian-dissipation`, `--lagrangian-velocity-clamp`, `--lagrangian-mlp-hidden`.

---

## 2. Titans, TitanMAC, and Neural Long-Term Memory to Remove

All components implementing the Titans paper (arXiv:2501.00663), neural associative memory, surprise-modulated forgetting, and custom Triton memory kernels are to be eliminated.

### 2.1 File & Directory Pruning List

| Path / Module | Purpose / Contents | Action |
|---|---|---|
| `src/titans_core/` | Complete Titans engine (models, memory, attention, blocks, custom Triton kernels, config, optimizer hooks). | **DELETE** |
| `src/models/titans_core/` | Duplicate copy of `titans_core/`. | **DELETE** |
| `src/titans_jepa/` | Joint-Embedding Predictive Architecture using Titans backbone (`TitanJEPA`, `TitanEncoder`, `JEPAPredictor`, `masking.py`). | **DELETE** |
| `long-term-memory-experiment/` | Standalone subproject (15 ablation configs, `long_term_memory.py`, `titanmac_ltm.py`, `run_experiment.py`). | **DELETE** (or move to archive) |
| `src/models/titanmac_wrapper.py` | `@ModelRegistry.register("titanmac")` factory wrapper. | **DELETE** |
| `src/training/ar/memory_health.py` | 20+ diagnostic metrics for neural memory (`surprise_ema`, `mem_alpha`, `momentum_total_norm`, etc.). | **DELETE** |
| `src/benchmark_triton_attention.py`<br>`src/profile_backward.py` | Benchmarks and profiling scripts written specifically for TitanMAC block-sparse attention and memory kernels. | **DELETE** |
| `diagnostics/debug_neural_memory.py` | Standalone memory debugging script. | **DELETE** |
| `scripts/memory_ablation_examples.sh`<br>`scripts/verify/VERIFY-MEMORY-FIX.sh`<br>`scripts/verify/VERIFY-FIXES.sh` | Shell harnesses for neural memory ablations and regression verification. | **DELETE** |

### 2.2 Hooks and References in Active Training Code
* **`src/train_olympiad.py`**:
  * Remove memory CLI flags: `--use-neural-memory`, `--titans-variant`, `--n-memory-layers`, `--memory-theta-lr`, `--memory-loss-weight`, `--segment-size`, `--n-memory-tokens`.
  * Remove auxiliary memory loss calculation: `loss = ce_loss + memory_loss_weight * memory_loss`.
  * Remove `train/memory_loss` logging.
  * Remove `TitanMACConfig` building and memory state evaluation hooks.
* **`src/training/curriculum/graduation.py`**:
  * Remove `model.neural_memory.reset_momentum()` calls on stage transitions.
* **`src/training/ar/eval_metrics.py` & `generation.py`**:
  * Remove `memory_mlp.state_dict()` save/restore logic around evaluation loops and `generate_mac`.
* **`configs/olympiad_120m.yaml`**:
  * Remove `use_neural_memory`, `titans_variant`, `n_memory_layers`, `window_size`, `n_persistent`.

---

## 3. Deprecate / Remove Non-Teacher-Forcing & Legacy Training Frameworks

### 3.1 Non-Teacher-Forcing Paths

| Path / Mode | Source Files | Description & Clean-Up Plan |
|---|---|---|
| **Professor Forcing (GAN / Discriminator)** | `src/olympiad_data/training/professor_forcing.py`<br>`src/olympiad_data/training/discriminator.py`<br>`src/olympiad_data/training/model_factory.py:202` | **Remove/Deprecate:** Adversarial training path with BiGRU+MLP discriminator, Gumbel-Softmax free-running hidden states, and generator adversarial loss. Pure teacher forcing is the standard for pretraining curriculum. |
| **Student Forcing (Free-running AR NLL)** | `src/olympiad_data/training/professor_forcing.py:1162`<br>`src/training/ar/forcing_modes.py`<br>CLI: `--student-forcing`, `--hyper-mode` in `train_olympiad.py` | **Remove/Deprecate:** Standalone free-running NLL loss mode. Free-running evaluation belongs strictly in RL rollouts (`src/olympiad_data/rl/`). |
| **JEPA Mode** | `src/training/ar/jepa.py`<br>CLI: `--jepa` in `train_olympiad.py` | **Remove:** L2 representation prediction training step. |
| **Discrete Token Diffusion** | `src/train_diffusion.py`<br>`src/training/diffusion/*`<br>`src/models/mulberry/`<br>`configs/mulberry_88m.yaml` | **Deprecate / Segregate:** 88M parameter non-autoregressive flow matching / discrete diffusion experiment. Does not belong in autoregressive pretraining pipeline. |

### 3.2 Dead Legacy Training Framework (`src/training/`)
The older `src/training/` framework has been superseded by `src/olympiad_data/training/` and `src/olympiad_data/curriculum/`:
* **`src/training/morpheus/`**: Contains abandoned multi-engine training loops (`sequential_train.py`, `train.py`, `act_loss_integration_example.py`, `gradient_curriculum-fixed.py`).
* **`src/training/ar/`**: Contains duplicate/dead AR training utilities.
* **`src/training/curriculum/`**: Superseded by `src/olympiad_data/curriculum/`.
* **`src/training/args/`**: Superseded by Hydra configs and `src/olympiad_data/runs/`.

---

## 4. Other Dead Code, Scratchpads, and Weirdness to Clean Up

| Directory / File | Type / Contents | Action |
|---|---|---|
| `scratchpad/` | 42 loose scripts and 9 subdirectories (`fighter-audit/`, `fighter-fix/`, `qdiversity/`, `trace_snr/`, etc.) containing one-off ad-hoc experiment scripts and corpus dumps. | **DELETE** |
| `experiments/` | Old session artifacts (`neural_memory_rca/`, `surprise-ablation/`, `stage2-overfit-comparison/`, etc.). | **ARCHIVE / DELETE** |
| `archive/` | Historical session notes and old markdown fixes. | **ARCHIVE / DELETE** |
| `diagnostics/` | One-off troubleshooting scripts (`check_prompt_length.py`, `check_vram_discrepancy.py`, `debug_config_trace.py`, etc.). | **DELETE** |
| `docs/` | Completely empty directory (actual documentation is in `documentation/`). | **DELETE** |
| `specs/` | Completed historical specifications (`1-generator-refactor/`, `2-logging-refactor/`, `3-diffusion-training/`). | **ARCHIVE** |
| Multiple Training Entrypoints | `train_olympiad.py`, `train_curriculum.py`, `train_with_run_config.py`, `train_diffusion.py`, `training/morpheus/train.py`. | **CONSOLIDATE** into single clean entrypoint (`train_with_run_config.py` / `train_olympiad.py`). |

---

## 5. What is CORE (Strictly Preserved)

These subsystems constitute the real, active Olympiad-AI engine and must NOT be damaged or removed:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                 CORE REPOSITORY ENGINE                                 │
├────────────────────────────┬────────────────────────────┬──────────────────────────────┤
│ 1. Curriculum Generators   │ 2. Data & Loader Pipeline  │ 3. RL & Rollout Substrate    │
│  - 580 Generator modules   │  - Synthetic dataset       │  - Rollout IR DSL & Compiler │
│  - Verified Goal (58-62)   │  - Shard manager & sealer  │  - 7 Reward Routes           │
│  - Goal Breadth (71-84)    │  - 70-20-10 mixing engine  │  - GRPO Policy Optimization  │
│  - Rounded Closure & Proof │  - Compact Tokenizer       │  - GSM8K Training Rollouts   │
│  - Symbolic engine & Traces│  - Dash / minus normalizer │                              │
├────────────────────────────┼────────────────────────────┼──────────────────────────────┤
│ 4. Certification & Oracles │ 5. Seed Model & Growth     │ 6. Active Configurations     │
│  - Ground-truth verifiers  │  - `morph_seed` (d512/768) │  - `configs/curriculum/`     │
│  - Stage level validators  │  - `blueberry` (baseline)  │  - `configs/runs/`           │
│  - DAG Shape Key extractor │  - `src/growth/` engine    │  - `configs/model/`          │
│  - Proof IR (`ir/proof/`)  │  - `grow_seed_nlp.py`      │  - `configs/rl/`             │
└────────────────────────────┴────────────────────────────┴──────────────────────────────┘
```

---

## 6. Recommended Execution Plan for the Refactor

1. **Step 1: Delete Standalone Extraneous Folders**
   * Delete `scratchpad/`, `docs/`, `diagnostics/`, `long-term-memory-experiment/`, `src/titans_jepa/`.
2. **Step 2: Delete Titans Engine and Optimizer Trees**
   * Delete `src/titans_core/` and `src/models/titans_core/`.
   * Delete `src/models/titanmac_wrapper.py`.
3. **Step 3: Remove Dead Training Framework**
   * Remove `src/training/morpheus/`, `src/training/ar/`, `src/training/curriculum/`, `src/training/args/`.
   * Keep clean `src/training/optimizer_factory.py` (with AdamW / AdEMAMix only).
4. **Step 4: Prune CLI Flags & Non-Teacher-Forcing Wiring in `train_olympiad.py`**
   * Remove Professor Forcing, Student Forcing, JEPA, Titans, and custom optimizer flags.
   * Retain pure teacher-forced curriculum training on `morph_seed` / `blueberry`.
5. **Step 5: Clean Test Suite**
   * Remove dead tests in `tests/standalone/test_memory_*.py`, `tests/standalone/test_spectral_metrics.py`, `tests/training/curriculum/`, and `tests/training/shared/`.
   * Verify all core generator, tokenizer, dataset, and RL tests pass (`pytest tests/generators/ tests/rl/ tests/vocab/`).
