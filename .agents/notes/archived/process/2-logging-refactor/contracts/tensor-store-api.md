# TensorStore API Contract

**Feature**: 2-logging-refactor
**Date**: 2026-02-02

---

## Class: TensorStore

Zarr-based storage for non-scalar training data.

---

## Constructor

```python
TensorStore(
    store_dir: Union[str, Path],
    chunk_steps: int = 1000,
    enabled: bool = True,
)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `store_dir` | Path | Required | Directory for zarr store |
| `chunk_steps` | int | 1000 | Steps per chunk (buffer size) |
| `enabled` | bool | True | Global enable/disable |

**Postconditions**:
- Creates `{store_dir}/tensors.zarr/` if not exists
- Initializes empty write buffers

---

## Logging Methods

### `log_eigenspectra`

```python
def log_eigenspectra(
    self,
    step: int,
    eigenvalues: torch.Tensor,
    source: str = "hessian",
) -> None
```

Store full eigenvalue distribution.

| Parameter | Type | Description |
|-----------|------|-------------|
| `step` | int | Training step |
| `eigenvalues` | Tensor | 1D array of eigenvalues |
| `source` | str | "hessian" or "weights" |

**Storage**: `eigenspectra/{source}/{step}` (variable length per step)

---

### `log_embeddings`

```python
def log_embeddings(
    self,
    step: int,
    hidden_states: Dict[str, torch.Tensor],
) -> None
```

Store hidden state embeddings from multiple layers.

| Parameter | Type | Description |
|-----------|------|-------------|
| `step` | int | Training step |
| `hidden_states` | Dict[str, Tensor] | Layer name → [batch, seq, d_model] |

**Storage**: `embeddings/{layer_name}` as chunked array `[step, batch, seq, d_model]`

**Note**: Buffered write - data flushed when buffer reaches `chunk_steps`

---

### `log_per_sample_loss`

```python
def log_per_sample_loss(
    self,
    step: int,
    losses: torch.Tensor,
    sample_ids: Optional[List[str]] = None,
) -> None
```

Store per-sample loss values.

| Parameter | Type | Description |
|-----------|------|-------------|
| `step` | int | Training step |
| `losses` | Tensor | 1D array [batch_size] |
| `sample_ids` | List[str] | Optional sample identifiers |

**Storage**: `per_sample_loss` as chunked array `[step, batch_size]`

---

### `log_problem_metadata`

```python
def log_problem_metadata(
    self,
    step: int,
    metadata: ProblemMetadata,
) -> None
```

Store batch generation metadata.

| Parameter | Type | Description |
|-----------|------|-------------|
| `step` | int | Training step |
| `metadata` | ProblemMetadata | Batch metadata object |

**Storage**: `problem_metadata.jsonl` (JSON lines format)

---

## Control Methods

### `flush`

```python
def flush(self) -> None
```

Force flush all write buffers to disk.

**When to call**:
- Before checkpoint save
- At end of training
- Periodically for safety

---

### `close`

```python
def close(self) -> None
```

Flush buffers and close store.

**Postconditions**:
- All data flushed
- Store closed
- Safe to read from another process

---

## Read Methods (Offline Analysis)

### `read_eigenspectra`

```python
def read_eigenspectra(
    self,
    steps: Optional[List[int]] = None,
    source: str = "hessian",
) -> Dict[int, np.ndarray]
```

Read eigenvalue distributions.

| Parameter | Type | Description |
|-----------|------|-------------|
| `steps` | List[int] | Steps to read (None = all) |
| `source` | str | "hessian" or "weights" |

**Returns**: `{step: eigenvalues_array}`

---

### `read_embeddings`

```python
def read_embeddings(
    self,
    layer: str,
    start_step: int = 0,
    end_step: Optional[int] = None,
) -> np.ndarray
```

Read embedding snapshots for a layer.

| Parameter | Type | Description |
|-----------|------|-------------|
| `layer` | str | Layer name |
| `start_step` | int | Starting step |
| `end_step` | int | Ending step (None = end) |

**Returns**: Array `[n_steps, batch, seq, d_model]`

---

### `read_per_sample_loss`

```python
def read_per_sample_loss(
    self,
    start_step: int = 0,
    end_step: Optional[int] = None,
) -> np.ndarray
```

Read per-sample loss values.

**Returns**: Array `[n_steps, batch_size]`

---

### `read_problem_metadata`

```python
def read_problem_metadata(
    self,
    start_step: int = 0,
    end_step: Optional[int] = None,
) -> List[ProblemMetadata]
```

Read batch metadata records.

**Returns**: List of ProblemMetadata objects

---

## Storage Format

```
{store_dir}/
├── tensors.zarr/
│   ├── .zgroup                    # Zarr group metadata
│   ├── eigenspectra/
│   │   ├── hessian/
│   │   │   ├── 0/                 # Step 0
│   │   │   ├── 1000/              # Step 1000
│   │   │   └── ...
│   │   └── weights/
│   │       └── ...
│   ├── embeddings/
│   │   ├── layer_0/
│   │   │   ├── .zarray            # Array metadata
│   │   │   └── 0.0.0.0/           # Chunk files
│   │   ├── layer_5/
│   │   └── layer_11/
│   ├── per_sample_loss/
│   │   ├── .zarray
│   │   └── 0.0/
│   └── problem_metadata.jsonl
└── .zmetadata                     # Consolidated (post-training)
```

---

## Error Handling

| Error | Behavior |
|-------|----------|
| Store not writable | Raise `PermissionError` on init |
| Disk full | Raise `OSError` on flush |
| Buffer overflow | Flush automatically, warn if slow |
| Read during write | Safe (Zarr supports concurrent access) |

---

## Thread Safety

- **Single writer**: TensorStore assumes single training process writing
- **Multiple readers**: Safe to read from analysis scripts during training
- **No locks needed**: Zarr chunk-based storage is naturally safe

---

## Performance Notes

- **Chunk size**: 1000 steps default balances I/O and memory
- **Compression**: Blosc (default) for speed, Zstd for size
- **Buffering**: Avoid row-by-row writes, use chunk-aligned flushes
- **Post-training**: Call `zarr.consolidate_metadata()` for faster opens
