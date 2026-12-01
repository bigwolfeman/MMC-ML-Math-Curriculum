# Implementation Plan: Rich Logging Infrastructure

**Feature**: 2-logging-refactor
**Branch**: `2-logging-refactor`
**Date**: 2026-02-02
**Status**: Ready for Implementation

---

## Overview

Implement a two-tier rich logging system for the Olympiad-AI training pipeline:
- **Rich Logging** (`--rich-logging N`): Moderate-cost features (eigenspectra, per-sample loss, problem metadata, reproducibility)
- **Expensive Logging** (`--expensive-logging N`): High-cost features (spectral analysis, weight watcher, embeddings)

Both tiers use a blacklist model for selective disabling.

---

## Technical Decisions (from research.md)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Tensor storage | Zarr | Concurrent read/write, cloud-friendly, NumPy-like API |
| CLI pattern | `nargs='?'` | Clean tri-state (disabled/default/custom) |
| Embedding extraction | Forward hooks | Non-invasive, toggleable, works with checkpointing |
| Checkpoint format | safetensors + JSON | Security, performance, inspectable metadata |

---

## Artifacts

| File | Purpose |
|------|---------|
| `spec.md` | Feature specification |
| `research.md` | Technical decisions with rationale |
| `data-model.md` | Entity definitions and relationships |
| `contracts/cli-interface.md` | CLI flag contract |
| `contracts/tensor-store-api.md` | TensorStore API contract |
| `tasks.md` | Implementation tasks with acceptance criteria |
| `quickstart.md` | Implementation patterns and gotchas |

---

## Implementation Phases

### Phase 1: Core Infrastructure (~4-6 hours)
1. Add dependencies (zarr, numcodecs, safetensors)
2. Implement `LoggingConfig` with CLI parsing
3. Implement `TensorStore` with Zarr backend
4. Implement `reproducibility` module (git + RNG)

### Phase 2: Extraction & Integration (~6-8 hours)
1. Implement `HiddenStateExtractor` with forward hooks
2. Implement `ProblemMetadata` extractor
3. Add CLI flags to `train_olympiad.py`
4. Integrate TensorStore into training loop
5. Integrate reproducibility into checkpoints

### Phase 3: Testing & Documentation (~3-4 hours)
1. Unit tests for all new modules
2. Integration test (short training with logging)
3. Documentation and examples

---

## New Files

```
src/olympiad_data/training/
├── logging_config.py      # NEW: CLI parsing, frequency resolution
├── tensor_store.py        # NEW: Zarr-based storage
├── embedding_extractor.py # NEW: Forward hook extraction
├── problem_metadata.py    # NEW: Batch metadata extraction
└── reproducibility.py     # NEW: Git + RNG capture

tests/training/
├── test_logging_config.py     # NEW
├── test_tensor_store.py       # NEW
├── test_embedding_extractor.py # NEW
├── test_reproducibility.py    # NEW
└── test_logging_integration.py # NEW

docs/
└── RICH_LOGGING.md        # NEW: Usage documentation
```

---

## Modified Files

```
requirements.txt           # Add zarr, numcodecs, safetensors
src/train_olympiad.py      # Add CLI flags, integrate logging
src/olympiad_data/runs/checkpointing.py  # Add reproducibility metadata
```

---

## Risk Assessment

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| Performance regression | High | Low | Gate behind flags, benchmark |
| Memory pressure | Medium | Medium | Buffer limits, sampling, CPU offload |
| Checkpoint incompatibility | Medium | Low | Version field, graceful fallback |
| Zarr API changes | Low | Low | Pin version |

---

## Success Criteria Validation

| Criterion | How Verified |
|-----------|--------------|
| Instrumentation coverage | Run with `--rich-logging --expensive-logging`, verify tensor store contains all data types |
| Performance isolation | Benchmark training step time with/without flags |
| Storage efficiency | 100k step run without corruption |
| Reproducibility | Resume from checkpoint, verify identical outputs |
| Usability | Enable with 2 flags, selective disable works |
| Offline analysis | Load tensor store in separate Python script |

---

## Getting Started

```bash
# Switch to feature branch
git checkout 2-logging-refactor

# Install dependencies
uv pip install zarr numcodecs safetensors

# Start with Task 1.2 (LoggingConfig)
# See quickstart.md for patterns
```

---

## Notes

- Branch created but not checked out (per user request)
- This is a planning document; implementation deferred
- All research questions resolved; no blockers identified
