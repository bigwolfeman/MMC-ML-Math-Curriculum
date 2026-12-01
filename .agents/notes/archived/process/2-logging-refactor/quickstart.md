# Quickstart: Rich Logging Implementation

**Feature**: 2-logging-refactor
**Date**: 2026-02-02

---

## Prerequisites

```bash
# Install new dependencies
uv pip install zarr numcodecs safetensors
```

---

## Quick Implementation Order

1. **LoggingConfig** - CLI parsing first (everything depends on this)
2. **TensorStore** - Storage backend
3. **Reproducibility** - Git/RNG capture
4. **CLI Integration** - Add flags to train_olympiad.py
5. **Training Loop** - Wire it all together

---

## Key Patterns

### 1. CLI Flag Pattern (argparse)

```python
parser.add_argument(
    '--rich-logging',
    nargs='?',
    const=-1,       # Flag present, no value
    default=None,   # Flag absent
    type=int,
    metavar='N',
    help='Enable rich logging every N steps'
)
```

### 2. Frequency Resolution

```python
def resolve_frequency(flag_value, eval_every):
    if flag_value is None:
        return None  # Disabled
    if flag_value == -1:
        return eval_every  # Use default
    return flag_value  # Use explicit
```

### 3. TensorStore Buffered Write

```python
class TensorStore:
    def __init__(self, path, chunk_steps=1000):
        self.buffer = []
        self.chunk_steps = chunk_steps

    def log(self, step, data):
        self.buffer.append(data)
        if len(self.buffer) >= self.chunk_steps:
            self._flush()

    def _flush(self):
        # Write entire buffer at once
        dataset.append(np.stack(self.buffer))
        self.buffer = []
```

### 4. Forward Hook Pattern

```python
def setup_hooks(model, frequency):
    activations = {}
    step = [0]  # Mutable for closure

    def hook(module, input, output, name):
        if step[0] % frequency == 0:
            activations[name] = output.detach().cpu()

    for i, layer in enumerate(model.layers):
        layer.register_forward_hook(
            partial(hook, name=f"layer_{i}")
        )

    return activations, step
```

### 5. Git Metadata Capture

```python
import subprocess

def get_git_info():
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            text=True
        ).strip()

        dirty = subprocess.run(
            ["git", "diff", "--quiet", "HEAD"]
        ).returncode != 0

        return {"commit": commit, "dirty": dirty}
    except:
        return {"commit": None, "dirty": False, "error": "not a git repo"}
```

---

## File Structure

```
src/olympiad_data/training/
├── logging_config.py      # LoggingConfig dataclass + parsing
├── tensor_store.py        # Zarr-based storage
├── embedding_extractor.py # Forward hook extraction
├── problem_metadata.py    # Batch metadata extraction
└── reproducibility.py     # Git + RNG capture
```

---

## Testing Commands

```bash
# Unit tests
pytest tests/training/test_logging_config.py -v

# Integration test
python src/train_olympiad.py \
    --config configs/olympiad_120m.yaml \
    --rich-logging 100 \
    --expensive-logging 500 \
    --max-steps 1000 \
    --no-wandb

# Verify storage
python -c "
import zarr
store = zarr.open('checkpoints/tensors.zarr', 'r')
print(store.tree())
"
```

---

## Common Gotchas

1. **Chunk-aligned writes**: Buffer data until chunk_steps reached, don't write row-by-row
2. **Detach tensors**: Always `.detach().cpu()` before storing
3. **Flush before checkpoint**: Call `tensor_store.flush()` before saving
4. **Consolidate after training**: `zarr.consolidate_metadata(store)` for faster opens
5. **RNG state size**: CUDA state is large (~1MB per GPU), store efficiently
