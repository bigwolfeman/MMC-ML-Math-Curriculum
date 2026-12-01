# Feature Specification: Rich Logging & Experiment Tracking Refactor

**Feature ID**: 2-logging-refactor
**Created**: 2026-02-02
**Status**: Draft
**Branch**: `2-logging-refactor`

---

## Problem Statement

The current experiment tracking pipeline (WandB-only) has significant limitations:

1. **Scalar-only visualization**: WandB can only display time-series scalars, making spectral data (eigenvalue distributions), embedding trajectories, and geometric analysis impossible to visualize
2. **Missing data provenance**: No tracking of what data was actually generated (OperandShape, difficulty tiers, generator configs) - only stage IDs are logged
3. **Limited reproducibility**: Checkpoints lack git hash, RNG state, and full generator configuration needed to reproduce runs
4. **No geometric analysis capability**: Cannot track representation flows, curvature, or velocity as described in reasoning analysis research
5. **Performance-impacting metrics lack unified control**: Expensive computations (Hessian spectral, weight alpha, embedding extraction) need consistent gating and frequency control

---

## Feature Overview

Refactor the logging infrastructure to support two tiers of rich logging with blacklist-based configuration:

1. **Rich Logging** (`--rich-logging N`): Enables moderate-cost logging features at frequency N
2. **Expensive Logging** (`--expensive-logging N`): Enables high-cost analysis features at frequency N

Both tiers use a blacklist model where enabling the master flag turns on all features in that tier, and individual features are disabled via `--no-rich-XXX` or `--no-expensive-XXX` flags.

---

## User Scenarios & Testing

### Scenario 1: Research Run with Full Instrumentation
**Actor**: ML Researcher
**Goal**: Run training with complete experiment tracking for later analysis

**Flow**:
1. Researcher starts training with `--rich-logging 400 --expensive-logging 2000`
2. System enables all rich logging features at step frequency 400
3. System enables all expensive features at step frequency 2000
4. Training proceeds, storing tensors and metadata to local storage
5. After training, researcher uses offline analysis tools to compute curvature, visualize embedding trajectories

**Acceptance Criteria**:
- All rich logging features active unless explicitly blacklisted
- All expensive logging features active unless explicitly blacklisted
- Tensor data stored in queryable format (HDF5/Zarr)
- No performance degradation when logging is disabled

### Scenario 2: Production Training with Selective Logging
**Actor**: ML Engineer
**Goal**: Run training with rich logging but skip expensive embedding storage

**Flow**:
1. Engineer starts training with `--rich-logging 1000 --no-rich-embeddings`
2. System enables all rich logging except embedding snapshots
3. Training runs with minimal overhead from logging

**Acceptance Criteria**:
- Embedding storage disabled
- All other rich logging features functional
- Problem metadata and eigenspectra still captured

### Scenario 3: Quick Debug Run
**Actor**: Developer
**Goal**: Fast training iteration without any rich logging overhead

**Flow**:
1. Developer runs training without any logging flags
2. System uses only basic WandB scalar logging (current behavior)
3. No tensor storage or expensive computations

**Acceptance Criteria**:
- Default behavior unchanged from current implementation
- No additional overhead when rich logging disabled

### Scenario 4: Frequency Override
**Actor**: Researcher
**Goal**: Run spectral analysis less frequently than other expensive metrics

**Flow**:
1. Researcher runs with `--expensive-logging 1000 --spectral-analysis-freq 5000`
2. Most expensive features run every 1000 steps
3. Hessian spectral analysis runs every 5000 steps (overriding default)

**Acceptance Criteria**:
- Per-metric frequency overrides respected
- Override only affects specified metric
- Other metrics use tier default frequency

---

## Functional Requirements

### FR-1: Two-Tier Logging Architecture

**FR-1.1**: Rich Logging Tier (`--rich-logging N`)
- Master flag enables all moderate-cost logging features
- N specifies frequency in training steps
- Default frequency: value of `--eval-every` when N omitted
- Features included:
  - Full eigenvalue spectra storage (requires spectral-analysis to compute)
  - Per-sample loss values
  - Problem metadata (OperandShape, difficulty tier, generator config)
  - Git commit hash
  - RNG state snapshots
- Blacklist flags: `--no-rich-eigenspectra`, `--no-rich-per-sample-loss`, `--no-rich-problem-metadata`, `--no-rich-git-hash`, `--no-rich-rng-state`

**FR-1.2**: Expensive Logging Tier (`--expensive-logging N`)
- Master flag enables all high-cost logging features
- N specifies frequency in training steps
- Default frequency: value of `--eval-every` when N omitted
- Features included:
  - Hessian spectral analysis (κ, ε, δ via Lanczos)
  - Weight spectral analysis (α power-law, default 3 layers)
  - Embedding snapshots (hidden states through layers)
- Blacklist flags: `--no-expensive-spectral-analysis`, `--no-expensive-weight-watcher`, `--no-expensive-embeddings`

### FR-2: Frequency Control

**FR-2.1**: Tier-Level Frequency
- `--rich-logging N` sets base frequency for all rich logging features
- `--expensive-logging N` sets base frequency for all expensive features
- When N omitted, frequency defaults to `--eval-every` value

**FR-2.2**: Per-Metric Frequency Override
- Each metric supports `--XXX-freq N` to override tier default
- Available overrides:
  - `--spectral-analysis-freq N`
  - `--weight-watcher-freq N`
  - `--embeddings-freq N`
  - `--eigenspectra-freq N`
  - `--per-sample-loss-freq N`
- Override frequency must be a multiple of the tier frequency or ignored with warning

**FR-2.3**: Frequency Resolution
- Explicit per-metric frequency takes highest priority
- Tier frequency is second priority
- `--eval-every` is fallback default

### FR-3: Tensor Storage Backend

**FR-3.1**: Storage Format
- Use HDF5 or Zarr for tensor storage (implementation choice)
- Store tensors with step number as key/index
- Support efficient append-only writes during training
- Support random-access reads for offline analysis

**FR-3.2**: Data Organization
- Eigenvalue spectra: `[step, eigenvalue_index]`
- Embedding snapshots: `[step, batch_sample, layer, hidden_dim]`
- Per-sample loss: `[step, batch_sample]`
- Problem metadata: JSON/structured records per step

**FR-3.3**: Storage Location
- Default: `{checkpoint_dir}/tensors/` alongside model checkpoints
- Configurable via `--tensor-store-dir PATH`

### FR-4: Problem Metadata Logging

**FR-4.1**: Per-Batch Metadata
- Stage ID (e.g., "2.5", "2.10")
- Difficulty value (0.0-1.0)
- Generator name/version
- OperandShape distribution (count per shape in batch)
- Difficulty tier breakdown (count per tier in batch)

**FR-4.2**: Logging Frequency
- When enabled, logs every training step (cheap operation)
- Aggregates batch-level statistics, not per-sample

### FR-5: Reproducibility Enhancement

**FR-5.1**: Git Hash Tracking
- Store current git commit hash at run initialization
- Include in checkpoint metadata
- Warn if working directory has uncommitted changes

**FR-5.2**: RNG State Snapshots
- Capture torch, numpy, and python random states
- Store at checkpoint frequency by default
- Configurable via `--rng-state-freq N`

### FR-6: Weight Watcher Configuration

**FR-6.1**: Layer Count
- Default: 3 layers (front/back alternating selection)
- Configurable via `--weight-watcher-layers K`
- K=0 explicitly disables even if expensive-logging enabled

### FR-7: Backward Compatibility

**FR-7.1**: Default Behavior Unchanged
- Without new flags, training behaves identically to current implementation
- Existing flags (`--spectral-analysis`, `--weight-watcher`, `--top-grads`) continue to work
- New flags extend rather than replace existing functionality

**FR-7.2**: Flag Deprecation Path
- Old `--spectral-analysis` (boolean) still works, maps to `--expensive-logging` behavior
- Old `--weight-watcher N` still works for layer count
- Document migration path in help text

---

## Success Criteria

1. **Instrumentation Coverage**: Training runs with `--rich-logging --expensive-logging` capture sufficient data to reproduce the "Geometry of Reasoning" paper analysis (embedding trajectories, curvature computation, velocity similarity)

2. **Performance Isolation**: Training without logging flags has zero overhead compared to current implementation (within 1% step time variance)

3. **Storage Efficiency**: Tensor storage supports runs of 100,000+ steps without corruption or excessive disk usage (configurable retention/sampling)

4. **Reproducibility**: Given checkpoint + stored metadata, a training run can be reproduced to within numerical precision

5. **Usability**: Researcher can enable full instrumentation with 2 flags (`--rich-logging --expensive-logging`) and disable specific features with intuitive `--no-XXX` flags

6. **Offline Analysis**: Stored tensor data can be loaded and analyzed in Python without requiring the training environment

---

## Key Entities

### TensorStore
- Manages HDF5/Zarr file for tensor logging
- Methods: `log_eigenspectra()`, `log_embeddings()`, `log_per_sample_loss()`, `log_problem_metadata()`
- Handles file rotation/chunking for large runs

### LoggingConfig
- Parsed from CLI arguments
- Resolves frequency inheritance (explicit → tier → eval-every)
- Provides `should_log(metric_name, step)` method

### ProblemMetadata
- Structured record of batch generation parameters
- Fields: stage_id, difficulty, generator_name, shape_distribution, tier_distribution

---

## Scope & Boundaries

### In Scope
- CLI flag implementation for both tiers
- Tensor storage backend (HDF5 or Zarr)
- Problem metadata extraction from generators
- Git hash and RNG state capture
- Integration with existing WandB logging (complementary, not replacement)
- Frequency control and inheritance logic

### Out of Scope
- MLFlow integration (future phase)
- Real-time visualization dashboard
- Curvature/velocity computation (offline analysis tools)
- Remote storage backends (S3, GCS)
- Distributed training support (single-GPU focus)

---

## Dependencies

- Existing WandB integration (`wandb_logger.py`)
- Existing spectral analysis (`hessian_spectral.py`, `weight_spectral.py`)
- Generator registry and config system (`olympiad_data/generators/`)
- Checkpoint system (`olympiad_data/runs/checkpointing.py`)

---

## Assumptions

1. **Storage**: Local filesystem has sufficient space for tensor storage (100MB-1GB per 10k steps depending on features enabled)
2. **HDF5/Zarr**: One of these libraries will be added as a dependency
3. **Single-GPU**: Initial implementation targets single-GPU training; distributed support is future work
4. **Offline Analysis**: Geometric flow analysis (curvature, velocity) will be computed offline, not during training
5. **Generator Access**: Problem metadata is accessible from the generator/dataset at batch creation time

---

## Open Questions

None - all critical decisions resolved in pre-specification discussion.

---

## Appendix: CLI Flag Summary

```
# Rich Logging (moderate cost)
--rich-logging [N]              # Enable all, frequency N (default: eval-every)
--no-rich-eigenspectra          # Disable eigenvalue distribution storage
--no-rich-per-sample-loss       # Disable per-sample loss tracking
--no-rich-problem-metadata      # Disable generator metadata logging
--no-rich-git-hash              # Disable git commit tracking
--no-rich-rng-state             # Disable RNG state snapshots

# Expensive Logging (high cost)
--expensive-logging [N]         # Enable all, frequency N (default: eval-every)
--no-expensive-spectral-analysis # Disable Hessian κ,ε,δ
--no-expensive-weight-watcher    # Disable weight α analysis
--no-expensive-embeddings        # Disable hidden state snapshots

# Configuration
--weight-watcher-layers K       # Number of layers for weight analysis (default: 3)
--tensor-store-dir PATH         # Directory for tensor storage

# Per-Metric Frequency Overrides
--spectral-analysis-freq N      # Override spectral analysis frequency
--weight-watcher-freq N         # Override weight watcher frequency
--embeddings-freq N             # Override embedding snapshot frequency
--eigenspectra-freq N           # Override eigenspectra storage frequency
--per-sample-loss-freq N        # Override per-sample loss frequency
--rng-state-freq N              # Override RNG state snapshot frequency
```
