# Research Summary: Rich Logging Infrastructure

**Feature**: 2-logging-refactor
**Date**: 2026-02-02

---

## Research Questions Addressed

1. HDF5 vs Zarr for tensor storage
2. Argparse pattern for optional numeric flags
3. Embedding extraction from transformer models
4. Git hash and RNG state capture

---

## Decision 1: Tensor Storage Backend

### Decision: **Use Zarr**

### Rationale
- **Concurrent read/write**: Zarr natively supports reading while writing (each chunk is a separate file). HDF5 requires SWMR mode with global lock serialization.
- **Append performance**: Zarr with chunk-aligned writes is optimal for streaming ML data
- **Cloud-friendly**: Zarr designed for cloud storage; HDF5 poor fit for S3/GCS
- **API simplicity**: NumPy-like interface, less boilerplate than h5py

### Alternatives Considered
| Option | Pros | Cons |
|--------|------|------|
| **HDF5** | Single-file format, native VL arrays | Global lock limits parallelism, poor cloud support |
| **Zarr** | Concurrent access, cloud-native, fast | Multi-file (more files), manual VL handling |
| **SQLite** | Single file, queryable | Not designed for tensors |

### Key Implementation Patterns
```python
# CRITICAL: Chunk-aligned writes for performance
# Buffer 1000-5000 steps before flush
chunk_steps = 1000
buffer = np.zeros((chunk_steps, *shape))
# Write entire buffer at once, not row-by-row

# Variable-length data: Use nested groups
store[f'eigenvalues/{step}'] = eigenvalues  # One array per step

# After training: Consolidate metadata for faster opens
zarr.consolidate_metadata(store)
```

### Dependencies
```bash
uv pip install zarr numcodecs
```

---

## Decision 2: CLI Flag Pattern

### Decision: **Use `nargs='?'` with `const` and `default`**

### Rationale
- Provides clean tri-state: disabled (None), default enabled (const), custom value
- Standard Python argparse pattern, well-documented
- Intuitive UX for users

### Implementation
```python
parser.add_argument(
    '--rich-logging',
    nargs='?',           # Value is optional
    const=-1,            # Used when flag present without value (-1 = use eval-every)
    default=None,        # Used when flag absent (None = disabled)
    type=int,
    metavar='N',
    help='Enable rich logging every N steps (default: --eval-every value)'
)

# Resolution logic:
def resolve_frequency(flag_value, eval_every):
    if flag_value is None:
        return None  # Disabled
    if flag_value == -1:
        return eval_every  # Use default
    return flag_value  # Use explicit value
```

### Behavior
```bash
# Flag absent → disabled
python train.py                        # rich_logging = None

# Flag present, no value → use const, resolve to eval-every
python train.py --rich-logging         # rich_logging = eval_every

# Flag with value → use that value
python train.py --rich-logging 400     # rich_logging = 400
```

---

## Decision 3: Embedding Extraction

### Decision: **Use PyTorch forward hooks**

### Rationale
- No model modification required
- Can be enabled/disabled without code changes
- Works with gradient checkpointing
- Standard pattern used by HuggingFace, PyTorch tutorials

### Alternatives Considered
| Option | Pros | Cons |
|--------|------|------|
| **Forward hooks** | Non-invasive, toggleable | Requires hook management |
| **Modified forward()** | Simple | Breaks existing API contract |
| **output_hidden_states flag** | Clean API | Requires model changes |

### Key Implementation Pattern
```python
class HiddenStateExtractor:
    def __init__(self, model, sample_frequency=100):
        self.enabled = False
        self.sample_frequency = sample_frequency
        self.step_counter = 0
        self.activations = defaultdict(list)
        self.handles = []

        # Register hooks on target layers
        for i, layer in enumerate(model.layers):
            handle = layer.register_forward_hook(
                partial(self._hook, name=f"layer_{i}")
            )
            self.handles.append(handle)

    def _hook(self, module, input, output, name):
        if not self.enabled:
            return
        if self.step_counter % self.sample_frequency != 0:
            return

        # Handle tuple outputs (hidden_states, kv_cache)
        hidden = output[0] if isinstance(output, tuple) else output

        # Detach and move to CPU immediately
        self.activations[name].append(hidden.detach().cpu())

    def enable(self):
        self.enabled = True

    def disable(self):
        self.enabled = False

    def step(self):
        if self.enabled:
            self.step_counter += 1
```

### Memory Management
- **Detach immediately**: `.detach().cpu()` to avoid holding computation graph
- **Periodic sampling**: Only capture every N steps
- **FIFO buffer**: Keep max M samples per layer, discard oldest
- **Clear on checkpoint**: Save and clear after each snapshot

---

## Decision 4: Reproducibility Metadata

### Decision: **Capture git hash, dirty state, and full RNG state**

### Rationale
- Git dirty state is critical - clean commit hash isn't enough
- RNG state enables exact reproduction from checkpoint
- Environment info (Python/PyTorch/CUDA versions) for debugging

### Git Metadata Capture
```python
@dataclass
class GitMetadata:
    commit_hash: str
    commit_hash_short: str
    is_dirty: bool          # Critical: uncommitted changes
    branch: str
    has_uncommitted_changes: bool
    untracked_files: bool

def capture_git_metadata():
    # Get commit hash
    commit = subprocess.run(["git", "rev-parse", "HEAD"], ...)

    # Check for dirty state
    dirty = subprocess.run(["git", "diff", "--quiet", "HEAD"], ...)
    is_dirty = (dirty.returncode != 0)

    # Warn on dirty state
    if is_dirty:
        warnings.warn("Saving checkpoint with uncommitted changes")
```

### RNG State Capture
```python
@dataclass
class RNGState:
    torch_cpu_state: torch.Tensor
    torch_cuda_states: List[torch.Tensor]  # One per device
    numpy_seed_entropy: int
    python_random_state: tuple

def capture_rng_state():
    return RNGState(
        torch_cpu_state=torch.get_rng_state(),
        torch_cuda_states=[
            torch.cuda.get_rng_state(i)
            for i in range(torch.cuda.device_count())
        ],
        numpy_seed_entropy=hash(str(np.random.get_state())),
        python_random_state=random.getstate(),
    )
```

### Checkpoint Integration
- Store metadata in separate JSON file (for quick inspection)
- Use safetensors for model state (security + performance)
- Include environment info (PyTorch version, CUDA version, platform)

---

## Summary of Technical Choices

| Component | Choice | Dependency |
|-----------|--------|------------|
| Tensor storage | Zarr | `zarr`, `numcodecs` |
| CLI pattern | `nargs='?'` with const/default | stdlib `argparse` |
| Embedding extraction | Forward hooks | None (PyTorch native) |
| Git metadata | subprocess calls | `git` CLI |
| RNG state | torch/numpy/random state capture | None (native) |
| Checkpoint format | safetensors + JSON metadata | `safetensors` |

---

## New Dependencies Required

```bash
uv pip install zarr numcodecs safetensors
```

---

## Files to Create

1. `src/olympiad_data/training/tensor_store.py` - Zarr-based tensor logging
2. `src/olympiad_data/training/logging_config.py` - CLI flag parsing and frequency resolution
3. `src/olympiad_data/training/embedding_extractor.py` - Forward hook based extraction
4. `src/olympiad_data/training/reproducibility.py` - Git and RNG state capture
5. Update `src/train_olympiad.py` - Integrate new CLI flags
