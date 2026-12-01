# CLI Interface Contract: Rich Logging Flags

**Feature**: 2-logging-refactor
**Date**: 2026-02-02

---

## Master Switches

### `--rich-logging [N]`
Enable rich logging tier (moderate cost features).

| State | Value | Meaning |
|-------|-------|---------|
| Absent | `None` | Disabled |
| Present, no N | `-1` (const) | Enabled, use `--eval-every` frequency |
| Present with N | `N` | Enabled, use frequency N |

**Enables** (unless blacklisted):
- Eigenspectra storage
- Per-sample loss tracking
- Problem metadata logging
- Git commit tracking
- RNG state snapshots

### `--expensive-logging [N]`
Enable expensive logging tier (high cost features).

| State | Value | Meaning |
|-------|-------|---------|
| Absent | `None` | Disabled |
| Present, no N | `-1` (const) | Enabled, use `--eval-every` frequency |
| Present with N | `N` | Enabled, use frequency N |

**Enables** (unless blacklisted):
- Hessian spectral analysis (κ, ε, δ)
- Weight spectral analysis (α)
- Embedding snapshots

---

## Blacklist Flags (Rich Tier)

| Flag | Disables |
|------|----------|
| `--no-rich-eigenspectra` | Eigenvalue distribution storage |
| `--no-rich-per-sample-loss` | Per-sample loss tracking |
| `--no-rich-problem-metadata` | Generator metadata logging |
| `--no-rich-git-hash` | Git commit tracking |
| `--no-rich-rng-state` | RNG state snapshots |

---

## Blacklist Flags (Expensive Tier)

| Flag | Disables |
|------|----------|
| `--no-expensive-spectral-analysis` | Hessian κ, ε, δ |
| `--no-expensive-weight-watcher` | Weight α analysis |
| `--no-expensive-embeddings` | Hidden state snapshots |

---

## Configuration Flags

### `--weight-watcher-layers K`
Number of layers to track for weight spectral analysis.

| Value | Meaning |
|-------|---------|
| 0 | Disabled (even if `--expensive-logging` enabled) |
| K > 0 | Track K layers (front/back alternating) |
| Default | 3 |

### `--tensor-store-dir PATH`
Directory for tensor storage.

| Value | Meaning |
|-------|---------|
| Unset | `{checkpoint_dir}/tensors/` |
| PATH | Use specified directory |

---

## Per-Metric Frequency Overrides

All override the tier default frequency.

| Flag | Applies To | Default |
|------|------------|---------|
| `--spectral-analysis-freq N` | Hessian spectral | expensive tier freq |
| `--weight-watcher-freq N` | Weight α | expensive tier freq |
| `--embeddings-freq N` | Embedding snapshots | expensive tier freq |
| `--eigenspectra-freq N` | Eigenvalue storage | rich tier freq |
| `--per-sample-loss-freq N` | Per-sample loss | rich tier freq |
| `--rng-state-freq N` | RNG snapshots | checkpoint freq |

---

## Frequency Resolution Algorithm

```python
def resolve_frequency(metric: str, config: LoggingConfig) -> Optional[int]:
    """
    Resolve the actual frequency for a metric.

    Priority:
    1. Per-metric override (--XXX-freq N)
    2. Tier frequency (--rich-logging N / --expensive-logging N)
    3. --eval-every (fallback)

    Returns None if metric is disabled.
    """
    # Check if tier is enabled
    if metric in RICH_METRICS:
        if not config.rich_logging_enabled:
            return None
        tier_freq = config.rich_logging_freq
    elif metric in EXPENSIVE_METRICS:
        if not config.expensive_logging_enabled:
            return None
        tier_freq = config.expensive_logging_freq
    else:
        return None

    # Check blacklist
    if config.is_blacklisted(metric):
        return None

    # Check per-metric override
    override = config.get_override(metric)
    if override is not None:
        return override

    # Use tier frequency (already resolved to eval_every if needed)
    return tier_freq
```

---

## Usage Examples

```bash
# Minimal training (current behavior)
python src/train_olympiad.py --config configs/olympiad_120m.yaml

# Rich logging at eval frequency
python src/train_olympiad.py --eval-every 400 --rich-logging

# Rich + expensive logging
python src/train_olympiad.py --rich-logging 400 --expensive-logging 2000

# Rich logging, skip embeddings (too expensive)
python src/train_olympiad.py --rich-logging --expensive-logging --no-expensive-embeddings

# Override spectral analysis frequency
python src/train_olympiad.py --expensive-logging 1000 --spectral-analysis-freq 5000

# Configure weight watcher layers
python src/train_olympiad.py --expensive-logging --weight-watcher-layers 6

# Custom tensor storage location
python src/train_olympiad.py --rich-logging --tensor-store-dir /data/experiments/run1
```

---

## Backward Compatibility

### Existing Flags (Preserved)
| Old Flag | Behavior |
|----------|----------|
| `--spectral-analysis` (bool) | Enables spectral, equivalent to `--expensive-logging --no-expensive-weight-watcher --no-expensive-embeddings` |
| `--weight-watcher N` | Sets layer count, equivalent to `--weight-watcher-layers N` |
| `--weight-watcher-freq N` | Same as new flag |
| `--top-grads` | Unchanged |

### Migration Path
Old flags continue to work. New flags extend functionality. Help text documents both.
