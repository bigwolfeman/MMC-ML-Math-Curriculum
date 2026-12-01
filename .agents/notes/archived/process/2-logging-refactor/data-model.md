# Data Model: Rich Logging Infrastructure

**Feature**: 2-logging-refactor
**Date**: 2026-02-02

---

## Core Entities

### 1. LoggingConfig

Configuration parsed from CLI arguments controlling all logging behavior.

```
LoggingConfig
├── rich_logging_enabled: bool
├── rich_logging_freq: int (steps)
├── expensive_logging_enabled: bool
├── expensive_logging_freq: int (steps)
├── eval_every: int (fallback frequency)
│
├── Blacklist flags (rich tier):
│   ├── no_rich_eigenspectra: bool
│   ├── no_rich_per_sample_loss: bool
│   ├── no_rich_problem_metadata: bool
│   ├── no_rich_git_hash: bool
│   └── no_rich_rng_state: bool
│
├── Blacklist flags (expensive tier):
│   ├── no_expensive_spectral_analysis: bool
│   ├── no_expensive_weight_watcher: bool
│   └── no_expensive_embeddings: bool
│
├── Per-metric frequency overrides:
│   ├── spectral_analysis_freq: Optional[int]
│   ├── weight_watcher_freq: Optional[int]
│   ├── embeddings_freq: Optional[int]
│   ├── eigenspectra_freq: Optional[int]
│   ├── per_sample_loss_freq: Optional[int]
│   └── rng_state_freq: Optional[int]
│
└── Configuration:
    ├── weight_watcher_layers: int (default: 3)
    └── tensor_store_dir: Path
```

**Methods**:
- `should_log(metric: str, step: int) -> bool`: Check if metric should be logged at step
- `get_frequency(metric: str) -> int`: Get resolved frequency for metric
- `is_enabled(metric: str) -> bool`: Check if metric is enabled (not blacklisted)

**Frequency Resolution**:
```
1. Per-metric override (--XXX-freq N) → highest priority
2. Tier frequency (--rich-logging N / --expensive-logging N)
3. --eval-every → fallback default
```

---

### 2. TensorStore

Zarr-based storage for non-scalar training data.

```
TensorStore
├── store_path: Path
├── zarr_store: zarr.Group
├── chunk_steps: int (default: 1000)
│
├── Datasets:
│   ├── eigenspectra/
│   │   └── {step}: Array[n_eigenvalues]  (variable length)
│   ├── embeddings: Array[step, batch, layer, d_model]
│   ├── per_sample_loss: Array[step, batch_size]
│   └── problem_metadata: JSON records
│
└── Write buffers (for chunk-aligned writes):
    ├── embeddings_buffer: Array[chunk_steps, ...]
    └── loss_buffer: Array[chunk_steps, ...]
```

**Methods**:
- `log_eigenspectra(step: int, eigenvalues: Tensor)`: Store eigenvalue distribution
- `log_embeddings(step: int, hidden_states: Dict[str, Tensor])`: Store layer embeddings
- `log_per_sample_loss(step: int, losses: Tensor)`: Store per-sample losses
- `log_problem_metadata(step: int, metadata: ProblemMetadata)`: Store batch metadata
- `flush()`: Force flush all buffers
- `close()`: Flush and close store

**Storage Layout**:
```
{tensor_store_dir}/
├── tensors.zarr/
│   ├── eigenspectra/
│   │   ├── 0/          # Step 0 eigenvalues
│   │   ├── 1000/       # Step 1000 eigenvalues
│   │   └── ...
│   ├── embeddings/
│   │   ├── .zarray     # Chunked array metadata
│   │   └── 0.0.0.0/    # Chunk files
│   ├── per_sample_loss/
│   └── problem_metadata.json
└── .zmetadata          # Consolidated metadata (post-training)
```

---

### 3. ProblemMetadata

Structured record of batch generation parameters.

```
ProblemMetadata
├── step: int
├── timestamp: datetime
├── stage_id: str (e.g., "2.5", "2.10")
├── difficulty: float (0.0-1.0)
├── generator_name: str
├── generator_version: str
│
├── Shape distribution (count per shape in batch):
│   └── shape_counts: Dict[str, int]
│       e.g., {"1x1": 45, "2x1": 32, "2x2": 51}
│
└── Difficulty tier distribution:
    └── tier_counts: Dict[str, int]
        e.g., {"easy": 30, "medium": 60, "hard": 38}
```

**Serialization**: JSON records, one per step

---

### 4. GitMetadata

Git repository state for reproducibility.

```
GitMetadata
├── commit_hash: str (40 char SHA)
├── commit_hash_short: str (7 char)
├── is_dirty: bool (any uncommitted changes)
├── branch: Optional[str] (None if detached HEAD)
├── has_uncommitted_changes: bool
├── untracked_files: bool
├── remote_url: Optional[str]
└── error: Optional[str] (if capture failed)
```

**Methods**:
- `is_reproducible() -> bool`: True if clean commit, no dirty state
- `to_dict() -> Dict`: Serialize for checkpoint

---

### 5. RNGState

Complete RNG state for reproducibility.

```
RNGState
├── torch_cpu_state: Tensor
├── torch_cuda_states: List[Tensor] (one per GPU)
├── cuda_device_count: int
├── numpy_seed_entropy: int
└── python_random_state: tuple
```

**Methods**:
- `to_dict() -> Dict`: Serialize (lists, not tensors)
- `from_dict(d: Dict) -> RNGState`: Deserialize

---

### 6. HiddenStateExtractor

Forward hook based embedding capture.

```
HiddenStateExtractor
├── model: nn.Module
├── enabled: bool
├── sample_frequency: int
├── step_counter: int
├── max_samples: int (FIFO buffer limit)
│
├── hooks: List[RemovableHandle]
├── target_layers: List[str]
│
└── activations: Dict[str, List[Tensor]]
    └── layer_name → list of [batch, seq, d_model] tensors
```

**Methods**:
- `enable()`: Start capturing
- `disable()`: Stop capturing
- `step()`: Increment counter
- `get_activations(layer: str) -> List[Tensor]`: Get stored activations
- `clear()`: Clear stored activations
- `remove_hooks()`: Cleanup

---

### 7. CheckpointMetadata (Extended)

Enhanced checkpoint metadata with reproducibility fields.

```
CheckpointMetadata
├── format_version: int (for compatibility)
├── timestamp: str (ISO format)
│
├── Training state:
│   ├── step: int
│   ├── epoch: Optional[int]
│   └── stage_id: Optional[str]
│
├── Reproducibility:
│   ├── git: GitMetadata
│   ├── rng_state: RNGState
│   └── rng_info: Dict (PyTorch/CUDA version info)
│
├── Environment:
│   ├── python_version: str
│   ├── torch_version: str
│   ├── cuda_version: Optional[str]
│   ├── platform: str
│   └── hostname: str
│
├── config: Dict (hyperparameters)
└── extra: Dict (user data)
```

---

## Relationships

```
LoggingConfig
    ↓ controls
TensorStore
    ← writes ← HiddenStateExtractor (embeddings)
    ← writes ← SpectralAnalyzer (eigenspectra)
    ← writes ← TrainingLoop (per_sample_loss, problem_metadata)

CheckpointMetadata
    ← contains ← GitMetadata
    ← contains ← RNGState

ProblemMetadata
    ← extracted from ← Generator/Dataset batch
    → stored in → TensorStore
```

---

## State Transitions

### LoggingConfig Lifecycle
```
CLI Args → parse → LoggingConfig (immutable during training)
```

### TensorStore Lifecycle
```
Created → Open → Writing (buffered) → Flush → Close
                     ↓
              Periodic flush on:
              - Buffer full (chunk_steps reached)
              - Checkpoint save
              - Training end
```

### HiddenStateExtractor Lifecycle
```
Created → Hooks registered → Disabled
    ↓
enable() → Capturing (step % freq == 0) → disable()
    ↓
get_activations() → Analysis
    ↓
clear() → Ready for next batch
    ↓
remove_hooks() → Cleanup
```

---

## Validation Rules

### LoggingConfig
- `rich_logging_freq > 0` if enabled
- `expensive_logging_freq > 0` if enabled
- `weight_watcher_layers >= 0` (0 = disabled even if tier enabled)
- Per-metric freq must be multiple of tier freq (warn if not)

### TensorStore
- `chunk_steps >= 100` (avoid excessive I/O)
- `store_path` must be writable
- Flush before close (data loss prevention)

### GitMetadata
- Warn if `is_dirty == True` when saving checkpoint
- Error if `commit_hash is None` and `error is None`

### RNGState
- Warn if `cuda_device_count` changes between save/restore
