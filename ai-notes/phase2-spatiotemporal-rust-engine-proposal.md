# Architectural Proposal: Phase 2 Spatiotemporal Plugin Engine via Rust FFI
**Date:** August 28, 2026  
**Topic:** Reusable Spatiotemporal Composability Engine (Cordis / Paper paradigm) implemented in Rust for Olympiad-AI.  
**Reference Papers/Projects:**
- *A Programming Paradigm for Spatiotemporal Composability* ([cordiverse/paper](https://github.com/cordiverse/paper))
- Meta-Framework of Spatiotemporal Composability ([cordiverse/cordis](https://github.com/cordiverse/cordis))

---

## 1. Executive Summary & Problem Context

During early development, Olympiad-AI accumulated substantial technical debt from experimental features:
- **Neural Long-Term Memory (Titans / TitanMAC)**
- **Physics-Inspired / Meta-Learned Optimizers (Snell, Lagrangian, DMGD, Deep Nested)**
- **Adversarial Trajectory Generators (Professor Forcing, Student Forcing)**

These features were directly hardcoded into `train_olympiad.py`, `optimizer_factory.py`, and `graduation.py` using dozens of boolean flags, mutable global state, and custom eval save/restore hooks. This created an entangled codebase where disabling or removing a feature risked breaking baseline training.

### The Solution for Phase 2:
Adopt the formal calculus of **Spatiotemporal Composability** (revertible effects + reactive coeffects + mediated context) powered by a high-performance **Rust engine** via PyO3 FFI. This enables experimental features to be mounted as isolated plugins while guaranteeing that baseline teacher-forced pretraining runs on a zero-overhead, unpolluted fast path.

---

## 2. Core Concepts: Spatiotemporal Composability in ML Training

```
                               ┌───────────────────────────┐
                               │      TrainingContext      │
                               │  (Mediates State/Signals) │
                               └─────────────┬─────────────┘
                                             │
            ┌────────────────────────────────┼────────────────────────────────┐
            │ [Reactive Coeffects]           │ [Revertible Effects]           │ [Lifecycle Hooks]
            ▼                                ▼                                ▼
    ┌──────────────────────┐      ┌──────────────────────┐      ┌──────────────────────┐
    │  Optimizer Plugins   │      │  Aux Loss Plugins    │      │  Diagnostic Plugins  │
    │  - Snell Refraction  │      │  - Neural Memory LTM │      │  - Hessian Spectrum  │
    │  - Lagrangian Leap   │      │  - Professor Forcing │      │  - Dynamic Grokking  │
    │  - Deep Nested Meta  │      │  - Token Diffusion   │      │  - Weight Spectral   │
    └──────────────────────┘      └──────────────────────┘      └──────────────────────┘
```

### 2.1 Temporal Composability (Revertible Effects)
- Every plugin that modifies runtime state (e.g., test-time parameter adaptation, forward pre/post hooks, temporary optimizer multipliers) registers an exact inverse operation on an undo journal held by the Rust engine.
- Upon evaluation boundaries, stage graduation, or plugin unmounting, the engine automatically rolls back all mutations.
- **Result:** Zero dirty state, no manual `state_dict()` save/restore hacks in evaluation loops.

### 2.2 Spatial Composability (Reactive Coeffects)
- Plugins declare explicit dependencies on runtime signals (e.g., `needs: [LastLayerResiduals, LossGradient]`).
- The Rust engine statically or dynamically reconciles these dependencies before training begins. If a prerequisite is missing, the plugin cleanly deactivates rather than crashing deep inside an iteration.

### 2.3 Mediated Context vs. Flag Spaghetti
- The core training loop does not contain `if args.use_neural_memory:` or `if args.lagrangian_optimizer:`.
- Instead, the training loop emits pure lifecycle events to the mediated `TrainingContext`:
  - `on_step_start(ctx)`
  - `on_forward_end(ctx, outputs)`
  - `on_loss_compute(ctx, base_loss)` $\to$ plugins add auxiliary terms via context mediation
  - `on_backward_end(ctx)` $\to$ plugins modify gradients or perform meta-optimization
  - `on_stage_transition(ctx, old_stage, new_stage)` $\to$ plugins handle state resets

---

## 3. Performance & Rust FFI Architecture

### 3.1 Training-Time Latency Analysis

On a compact seed model (`d512` / `d768`), a single PyTorch training step takes **10,000 to 50,000 $\mu\text{s}$ ($10\text{--}50\text{ ms}$)**, dominated by CUDA kernel execution.

| Layer | Execution Scale | Overhead Impact |
|---|---|---|
| **GPU Forward / Backward / Fused AdamW** | 10,000 – 50,000 $\mu\text{s}$ | Heavy compute bound |
| **Python Function Call Dispatch** | 0.5 – 2.0 $\mu\text{s}$ | Negligible |
| **Rust FFI Call via PyO3 / C-ABI** | **0.02 – 0.05 $\mu\text{s}$ (20–50 ns)** | **Zero perceptible overhead (<0.001%)** |

Because PyO3 direct in-process calls execute in tens of nanoseconds within the same memory address space, lifecycle hooks introduce no measurable latency.

### 3.2 The Three Golden Rules for Zero-Cost Training

1. **No Tensor Memory Copies Across the FFI Boundary:**
   - PyTorch GPU tensors stay in VRAM. Rust handles DAG resolution, plugin lifecycle state, schedule reconciliation, and metadata coordination.
   - If tensor metadata is passed to Rust, it is passed via lightweight descriptors or raw device pointers (`data_ptr()`).
2. **Compile as an In-Process Native CPython Extension (`maturin` / `PyO3`):**
   - No IPC, sockets, or subprocess daemons. The extension loads directly as a Python module (`import olympiad_engine`).
3. **Zero-Cost Fast Path for Baseline Training:**
   - When no experimental plugins are active, step hook invocations in Rust resolve via an inlined atomic bitmask check and return immediately:
     ```rust
     #[inline(always)]
     pub fn on_step_start(&self) -> bool {
         self.active_plugins_mask == 0
     }
     ```

---

## 4. Architectural Division of Labor

```
┌─────────────────────────────────────────────────────────────┐
│                    RUST ENGINE (PyO3)                       │
│  - Spatial Graph: Plugin dependency & coeffect resolution   │
│  - Temporal Journal: Undo stack & revertible state tracking │
│  - Configuration Reconciliation & Dynamic Hot-Reloading     │
│  - Strict Type-Safe Lifecycle State Machine                 │
│  - High-Throughput Concurrent Shard Prefetching (No GIL)   │
└──────────────────────────────┬──────────────────────────────┘
                               │ Zero-copy FFI (~30ns)
┌──────────────────────────────▼──────────────────────────────┐
│                    PYTHON / PYTORCH HARNESS                 │
│  - Core Teacher-Forced Curriculum Runner (Pristine Loop)    │
│  - PyTorch CUDA Autograd Engine & Fused Optimizers          │
│  - Mathematical Generator Sampling & Shard Sealing          │
│  - Evaluation Metric Scoring & WandB Logging                │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. Implementation Roadmap

### Phase 1: Baseline Stabilization (Current Focus)
1. Complete the non-destructive audit (documented in `ai-notes/refactor-audit-2026-08-28.md`).
2. Prune all dead code:
   - Purge `scratchpad/`, `diagnostics/`, `long-term-memory-experiment/`, `src/titans_jepa/`.
   - Remove `src/titans_core/` and duplicate `src/models/titans_core/`.
   - Strip legacy training framework `src/training/` (`morpheus/`, `ar/`, etc.).
   - Clean `train_olympiad.py` down to pure teacher-forced pretraining.
3. Verify test suite on core generators, tokenizers, and datasets.

### Phase 2: Spatiotemporal Rust Plugin Engine Integration
1. **Engine Setup:** Package the Rust spatiotemporal implementation into a crate (e.g. `crates/olympiad_engine`) compiled with `maturin`.
2. **Lifecycle Hooks:** Instrument the clean `train_olympiad.py` loop with lightweight Rust context calls (`ctx.step()`, `ctx.forward()`, `ctx.loss()`).
3. **Plugin Porting:** Wrap any future experimental optimizers, auxiliary loss terms, or diagnostic analyzers as decoupled plugins satisfying the Rust engine's plugin trait.
4. **Verification:** Benchmark baseline training throughput to confirm 0.0% regression versus un-instrumented PyTorch.
