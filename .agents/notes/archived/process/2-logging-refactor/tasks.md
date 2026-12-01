# Implementation Tasks: Rich Logging Infrastructure

**Feature**: 2-logging-refactor
**Branch**: `2-logging-refactor`
**Generated**: 2026-02-02

---

## User Stories (from spec.md)

| ID | Story | Priority | Description |
|----|-------|----------|-------------|
| US1 | Full Instrumentation | P1 | Research run with complete experiment tracking |
| US2 | Selective Logging | P2 | Production training with blacklist-based exclusions |
| US3 | Default Behavior | P3 | Quick debug run with zero overhead |
| US4 | Frequency Override | P4 | Per-metric frequency customization |

---

## Phase 1: Setup

**Goal**: Project initialization and dependencies

- [ ] T001 Add zarr, numcodecs, safetensors to `requirements.txt`
- [ ] T002 Create `src/olympiad_data/training/__init__.py` module exports for new classes
- [ ] T003 [P] Verify dependencies install correctly with `uv pip install -r requirements.txt`

---

## Phase 2: Foundational (Blocking)

**Goal**: Core infrastructure that all user stories depend on

### LoggingConfig (FR-1, FR-2)

- [ ] T004 Create `LoggingConfig` dataclass in `src/olympiad_data/training/logging_config.py`
- [ ] T005 Implement `parse_args()` function with `nargs='?'` pattern for `--rich-logging` and `--expensive-logging` in `src/olympiad_data/training/logging_config.py`
- [ ] T006 Implement blacklist flag parsing (all `--no-rich-XXX` and `--no-expensive-XXX` flags) in `src/olympiad_data/training/logging_config.py`
- [ ] T007 Implement per-metric frequency override parsing (`--XXX-freq N` flags) in `src/olympiad_data/training/logging_config.py`
- [ ] T008 Implement `resolve_frequency(metric, eval_every)` method with priority: override → tier → eval-every in `src/olympiad_data/training/logging_config.py`
- [ ] T009 Implement `should_log(metric, step)` method in `src/olympiad_data/training/logging_config.py`
- [ ] T010 Implement `is_enabled(metric)` blacklist check method in `src/olympiad_data/training/logging_config.py`

### TensorStore (FR-3)

- [ ] T011 Create `TensorStore` class skeleton in `src/olympiad_data/training/tensor_store.py`
- [ ] T012 Implement `__init__()` with zarr group creation and buffer initialization in `src/olympiad_data/training/tensor_store.py`
- [ ] T013 Implement `log_eigenspectra()` with variable-length per-step storage in `src/olympiad_data/training/tensor_store.py`
- [ ] T014 Implement `log_embeddings()` with chunk-aligned buffered writes in `src/olympiad_data/training/tensor_store.py`
- [ ] T015 Implement `log_per_sample_loss()` with chunked array storage in `src/olympiad_data/training/tensor_store.py`
- [ ] T016 Implement `log_problem_metadata()` with JSON lines format in `src/olympiad_data/training/tensor_store.py`
- [ ] T017 Implement `flush()` buffer-to-disk method in `src/olympiad_data/training/tensor_store.py`
- [ ] T018 Implement `close()` with flush and cleanup in `src/olympiad_data/training/tensor_store.py`
- [ ] T019 [P] Implement read methods (`read_eigenspectra`, `read_embeddings`, `read_per_sample_loss`, `read_problem_metadata`) in `src/olympiad_data/training/tensor_store.py`

### Reproducibility (FR-5)

- [ ] T020 Create `GitMetadata` dataclass in `src/olympiad_data/training/reproducibility.py`
- [ ] T021 Implement `capture_git_metadata()` with commit hash, dirty state, branch detection in `src/olympiad_data/training/reproducibility.py`
- [ ] T022 Create `RNGState` dataclass in `src/olympiad_data/training/reproducibility.py`
- [ ] T023 Implement `capture_rng_state()` for torch CPU/CUDA, numpy, python random in `src/olympiad_data/training/reproducibility.py`
- [ ] T024 Implement `restore_rng_state()` with device count validation in `src/olympiad_data/training/reproducibility.py`
- [ ] T025 Implement `to_dict()` and `from_dict()` serialization for both dataclasses in `src/olympiad_data/training/reproducibility.py`

### HiddenStateExtractor (FR-1.2 embeddings)

- [ ] T026 Create `HiddenStateExtractor` class skeleton in `src/olympiad_data/training/embedding_extractor.py`
- [ ] T027 Implement `__init__()` with forward hook registration on target layers in `src/olympiad_data/training/embedding_extractor.py`
- [ ] T028 Implement `_hook()` callback with conditional capture and detach/CPU transfer in `src/olympiad_data/training/embedding_extractor.py`
- [ ] T029 Implement `enable()`, `disable()`, `step()` control methods in `src/olympiad_data/training/embedding_extractor.py`
- [ ] T030 Implement `get_activations()` and `clear()` methods in `src/olympiad_data/training/embedding_extractor.py`
- [ ] T031 Implement `remove_hooks()` cleanup method in `src/olympiad_data/training/embedding_extractor.py`

### ProblemMetadata (FR-4)

- [ ] T032 Create `ProblemMetadata` dataclass in `src/olympiad_data/training/problem_metadata.py`
- [ ] T033 Implement `extract_from_batch()` function to get stage_id, difficulty, shape distribution in `src/olympiad_data/training/problem_metadata.py`
- [ ] T034 Implement `to_dict()` serialization for JSON storage in `src/olympiad_data/training/problem_metadata.py`

---

## Phase 3: User Story 1 - Full Instrumentation [US1]

**Goal**: Enable complete experiment tracking with `--rich-logging --expensive-logging`
**Independent Test**: Run training with both flags, verify all tensor types stored

### CLI Integration

- [ ] T035 [US1] Add `--rich-logging` argument group to `src/train_olympiad.py`
- [ ] T036 [US1] Add `--expensive-logging` argument group to `src/train_olympiad.py`
- [ ] T037 [US1] Add `--tensor-store-dir` and `--weight-watcher-layers` config flags to `src/train_olympiad.py`
- [ ] T038 [US1] Create `LoggingConfig` from parsed args in training initialization in `src/train_olympiad.py`

### Training Loop Integration

- [ ] T039 [US1] Initialize `TensorStore` when rich or expensive logging enabled in `src/train_olympiad.py`
- [ ] T040 [US1] Initialize `HiddenStateExtractor` when expensive embeddings enabled in `src/train_olympiad.py`
- [ ] T041 [US1] Add eigenspectra logging call after spectral analysis in training step in `src/train_olympiad.py`
- [ ] T042 [US1] Add embedding logging call with extractor output in training step in `src/train_olympiad.py`
- [ ] T043 [US1] Add per-sample loss computation (no reduction) and logging in training step in `src/train_olympiad.py`
- [ ] T044 [US1] Add problem metadata extraction and logging every step in training step in `src/train_olympiad.py`
- [ ] T045 [US1] Add `tensor_store.flush()` call before each checkpoint save in `src/train_olympiad.py`
- [ ] T046 [US1] Add `tensor_store.close()` call on training end/cleanup in `src/train_olympiad.py`

### Checkpoint Integration

- [ ] T047 [US1] Add `capture_git_metadata()` call in checkpoint metadata in `src/olympiad_data/runs/checkpointing.py`
- [ ] T048 [US1] Add `capture_rng_state()` call in checkpoint metadata in `src/olympiad_data/runs/checkpointing.py`
- [ ] T049 [US1] Add environment info (torch version, CUDA version, platform) to checkpoint metadata in `src/olympiad_data/runs/checkpointing.py`
- [ ] T050 [US1] Add dirty git state warning when saving checkpoint in `src/olympiad_data/runs/checkpointing.py`

---

## Phase 4: User Story 2 - Selective Logging [US2]

**Goal**: Enable blacklist-based feature exclusion
**Independent Test**: Run with `--rich-logging --no-rich-embeddings`, verify embeddings not stored

### Blacklist Flags

- [ ] T051 [US2] Add all `--no-rich-XXX` blacklist flags to argument parser in `src/train_olympiad.py`
- [ ] T052 [US2] Add all `--no-expensive-XXX` blacklist flags to argument parser in `src/train_olympiad.py`
- [ ] T053 [US2] Integrate blacklist checking in TensorStore conditional logging in `src/train_olympiad.py`
- [ ] T054 [US2] Integrate blacklist checking in HiddenStateExtractor initialization in `src/train_olympiad.py`
- [ ] T055 [US2] Integrate blacklist checking in spectral analysis logging in `src/train_olympiad.py`

---

## Phase 5: User Story 3 - Default Behavior [US3]

**Goal**: Zero overhead when logging flags absent
**Independent Test**: Benchmark step time with/without flags, verify <1% variance

### Backward Compatibility

- [ ] T056 [US3] Ensure existing `--spectral-analysis` flag still works (maps to expensive tier) in `src/train_olympiad.py`
- [ ] T057 [US3] Ensure existing `--weight-watcher N` flag still works (maps to layers count) in `src/train_olympiad.py`
- [ ] T058 [US3] Add conditional initialization - no TensorStore when both tiers disabled in `src/train_olympiad.py`
- [ ] T059 [US3] Add conditional initialization - no HiddenStateExtractor when embeddings disabled in `src/train_olympiad.py`
- [ ] T060 [US3] Verify no imports of zarr/safetensors when logging disabled (lazy import) in `src/olympiad_data/training/tensor_store.py`

---

## Phase 6: User Story 4 - Frequency Override [US4]

**Goal**: Per-metric frequency customization
**Independent Test**: Run with `--expensive-logging 1000 --spectral-analysis-freq 5000`, verify spectral at 5000 not 1000

### Frequency Override Flags

- [ ] T061 [US4] Add `--spectral-analysis-freq N` override flag to `src/train_olympiad.py`
- [ ] T062 [US4] Add `--weight-watcher-freq N` override flag to `src/train_olympiad.py`
- [ ] T063 [US4] Add `--embeddings-freq N` override flag to `src/train_olympiad.py`
- [ ] T064 [US4] Add `--eigenspectra-freq N` override flag to `src/train_olympiad.py`
- [ ] T065 [US4] Add `--per-sample-loss-freq N` override flag to `src/train_olympiad.py`
- [ ] T066 [US4] Add `--rng-state-freq N` override flag to `src/train_olympiad.py`
- [ ] T067 [US4] Integrate frequency override resolution in all logging conditional checks in `src/train_olympiad.py`

---

## Phase 7: Polish & Cross-Cutting

**Goal**: Documentation, help text, final cleanup

### Documentation

- [ ] T068 Create `docs/RICH_LOGGING.md` with flag reference and usage examples
- [ ] T069 Add help text for all new flags in `src/train_olympiad.py`
- [ ] T070 Update `CLAUDE.md` with rich logging section
- [ ] T071 Add migration notes for existing `--spectral-analysis` and `--weight-watcher` users in help text

### Final Verification

- [ ] T072 Run full integration test: training with `--rich-logging --expensive-logging` for 1000 steps
- [ ] T073 Verify tensor store contains all data types (eigenspectra, embeddings, loss, metadata)
- [ ] T074 Verify checkpoint contains git hash, RNG state, environment info
- [ ] T075 Run offline analysis script to load and verify stored data

---

## Dependencies

```
Phase 1 (Setup)
    ↓
Phase 2 (Foundational) ← All user stories depend on this
    ↓
┌───────────────┬───────────────┬───────────────┬───────────────┐
│               │               │               │               │
↓               ↓               ↓               ↓               ↓
Phase 3 [US1]   Phase 4 [US2]   Phase 5 [US3]   Phase 6 [US4]   (Parallel)
│               │               │               │
└───────────────┴───────────────┴───────────────┘
                        ↓
                Phase 7 (Polish)
```

**User Story Dependencies**:
- US1 (Full Instrumentation): Requires all Phase 2 modules
- US2 (Selective Logging): Requires US1 for base integration
- US3 (Default Behavior): Independent of US1/US2
- US4 (Frequency Override): Requires US1 for base integration

---

## Parallel Execution Opportunities

### Within Phase 2 (Foundational)
```bash
# These can run in parallel (different files):
- T011-T019 (TensorStore) || T020-T025 (Reproducibility) || T026-T031 (Extractor) || T032-T034 (Metadata)
```

### Within Phase 3 (US1)
```bash
# CLI integration can parallel with checkpoint integration:
- T035-T038 (CLI) || T047-T050 (Checkpoint)
# Training loop integration (T039-T046) requires CLI complete
```

### Across Phases 4-6
```bash
# User stories are mostly independent after Phase 3:
- Phase 4 [US2] || Phase 5 [US3] || Phase 6 [US4]
```

---

## Implementation Strategy

### MVP (Minimum Viable Product)

**Scope**: Complete Phase 1, Phase 2, and Phase 3 (US1) only

**Delivers**:
- `--rich-logging` and `--expensive-logging` flags working
- All tensor types stored to Zarr
- Git hash and RNG state in checkpoints
- Full instrumentation for research runs

**Excludes** (can ship without):
- Blacklist flags (US2) - users can just not enable specific features
- Backward compat verification (US3) - manual testing sufficient
- Frequency overrides (US4) - tier frequency is reasonable default

### Incremental Delivery

1. **Release 1**: MVP (Phases 1-3) - Full instrumentation works
2. **Release 2**: Add US2 (Phase 4) - Blacklist customization
3. **Release 3**: Add US4 (Phase 6) - Frequency overrides
4. **Release 4**: Add US3 (Phase 5) verification + Polish (Phase 7)

---

## Summary

| Metric | Value |
|--------|-------|
| **Total Tasks** | 75 |
| **Setup Tasks** | 3 |
| **Foundational Tasks** | 31 |
| **US1 Tasks** | 16 |
| **US2 Tasks** | 5 |
| **US3 Tasks** | 5 |
| **US4 Tasks** | 7 |
| **Polish Tasks** | 8 |
| **Parallel Opportunities** | 4 major parallel groups |
| **MVP Scope** | Phases 1-3 (50 tasks) |
