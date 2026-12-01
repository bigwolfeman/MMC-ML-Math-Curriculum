# Run Config Migration Guide

This guide helps you migrate from the legacy curriculum training approach to the new run configuration system.

## Table of Contents

1. [Why Migrate?](#why-migrate)
2. [Key Changes](#key-changes)
3. [Stage ID Format Changes](#stage-id-format-changes)
4. [Training Invocation Changes](#training-invocation-changes)
5. [Checkpoint Migration](#checkpoint-migration)
6. [Common Issues](#common-issues)
7. [Side-by-Side Comparison](#side-by-side-comparison)

---

## Why Migrate?

The new run configuration system provides:

- **Declarative configuration**: YAML files specify exactly what to train
- **Explicit stage sequencing**: No more implicit curriculum logic
- **Flexible completion criteria**: Per-stage customization (AIME accuracy, steps, loss)
- **Better resume support**: Explicit execution state tracking
- **Reproducibility**: Same config = same training run
- **Stage slicing**: Quickly iterate on subsets of stages

## Key Changes

### 1. Stage ID Format

**Old (Legacy)**: Letter-based substage IDs
```
2a, 2b, 2c, 2d, 2e, 2f, ...
```

**New (Run Config)**: Decimal-based substage IDs
```
2.1, 2.2, 2.3, 2.4, 2.5, 2.6, ...
```

### 2. Configuration Approach

**Old (Legacy)**: Command-line flags + dynamic graduation
```bash
python src/train_curriculum.py \
    --start-stage 1 \
    --graduation-threshold 0.98 \
    --batch-size 32
```

**New (Run Config)**: YAML config files
```bash
python src/train_with_run_config.py --run stage2_phase1
```

### 3. Completion Logic

**Old (Legacy)**: Automatic graduation based on accuracy thresholds
- Model trained until accuracy > threshold
- Graduated to next stage automatically
- Hard to reproduce exact runs

**New (Run Config)**: Explicit completion criteria per stage
- AIME accuracy: N consecutive perfect evaluations
- Steps: Fixed step count
- Loss: Loss threshold
- Timeout: Safety limit for all modes

---

## Stage ID Format Changes

### Full Mapping Table

| Legacy ID | New ID | Description |
|-----------|--------|-------------|
| 2a | 2.1 | Basic addition (1-2 digit) |
| 2b | 2.2 | Basic subtraction (1-2 digit) |
| 2c | 2.3 | Basic multiplication (1-2 digit) |
| 2d | 2.4 | Basic division (1-2 digit) |
| 2e | 2.5 | Modulus operations |
| 2f | 2.6 | Addition (3-digit) |
| 2g | 2.7 | Subtraction (3-digit) |
| 2h | 2.8 | Addition (4-digit) |
| 2i | 2.9 | Subtraction (4-digit) |
| 2j | 2.10 | Multiplication (3-digit) |
| 2k | 2.11 | Division (3-digit) |
| 2l | 2.12 | Multiplication (4-digit) |
| 2m | 2.13 | Division (4-digit) |
| 2n | 2.14 | Mixed operations |
| 2o | 2.15 | Comparison (basic) |
| 2p | 2.16 | Comparison (multi-digit) |
| 2q | 2.17 | Comparison (complex) |
| 2r | 2.18 | Comparison (advanced) |
| 2s | 2.19 | Negative: add/subtract |
| 2t | 2.20 | Negative: multiply/divide |
| 2u | 2.21 | Negative: comparisons |

### Programmatic Conversion

Use the `LEGACY_STAGE_MAP` in `olympiad_data.curriculum.checkpoint`:

```python
from olympiad_data.curriculum.checkpoint import migrate_stage_id

legacy_id = "2a"
new_id = migrate_stage_id(legacy_id)
print(new_id)  # "2.1"
```

---

## Training Invocation Changes

### Before (Legacy Mode)

```bash
# Start training from scratch
python src/train_curriculum.py \
    --start-stage 1 \
    --graduation-threshold 0.98 \
    --regression-threshold 0.85 \
    --batch-size 32 \
    --learning-rate 1e-4 \
    --max-steps 1000000

# Resume from checkpoint
python src/train_curriculum.py \
    --resume-from checkpoints/curriculum_state.json \
    --start-stage 2
```

### After (Run Config Mode)

```bash
# Start training from scratch
python src/train_with_run_config.py --run stage2_phase1

# Resume from interrupt
python src/train_with_run_config.py --run stage2_phase1 --resume

# Train subset of stages
python src/train_with_run_config.py \
    --run stage2_full \
    --start-stage 2.5 \
    --end-stage 2.10
```

### Available Preset Configs

```bash
# Quick debug run (3 stages, 50 steps each)
python src/train_with_run_config.py --run stage2_debug

# Basic operations (stages 2.1-2.5)
python src/train_with_run_config.py --run stage2_phase1

# Full Stage 2 curriculum (stages 2.1-2.21)
python src/train_with_run_config.py --run stage2_full
```

### Creating Custom Configs

Create `configs/runs/my_custom_run.yaml`:

```yaml
name: "my_custom_run"
description: "Custom training run"

default_completion:
  mode: "aime_accuracy"
  consecutive_perfect_evals: 3
  timeout_steps: 50000

default_checkpoint:
  mode: "interval"
  interval_steps: 5000

stages:
  - stage_id: "2.1"
    description: "Addition"
    difficulty: 0.3

  - stage_id: "2.2"
    description: "Subtraction"
    difficulty: 0.4
    completion:
      mode: "steps"
      max_steps: 10000  # Override default
```

Then run:
```bash
python src/train_with_run_config.py --run configs/runs/my_custom_run.yaml
```

---

## Checkpoint Migration

### Migrating Legacy Checkpoints

If you have existing checkpoints with legacy stage IDs (2a, 2b, etc.), migrate them:

```bash
# Dry run (preview changes)
python -m olympiad_data.runs.migration \
    --input checkpoints/curriculum_state.json \
    --dry-run

# Migrate to new file
python -m olympiad_data.runs.migration \
    --input checkpoints/curriculum_state.json \
    --output checkpoints/curriculum_state_migrated.json

# Migrate in-place
python -m olympiad_data.runs.migration \
    --input checkpoints/curriculum_state.json \
    --in-place

# Migrate entire directory
python -m olympiad_data.runs.migration \
    --directory checkpoints/ \
    --in-place
```

### What Gets Migrated

The migration tool updates:
- `current_stage` field: `"2a"` → `"2.1"`
- Stage IDs in `stage_accuracies`: `"2b"` → `"2.2"`
- Stage IDs in `graduation_history`
- Any other stage references in the checkpoint

### Backup Before Migration

**Always backup before migrating in-place:**

```bash
cp -r checkpoints checkpoints_backup
python -m olympiad_data.runs.migration --directory checkpoints --in-place
```

---

## Common Issues

### Issue 1: "Stage not found" Error

**Problem**: Trying to resume with old stage ID format

```
ValueError: Stage not found: 2a
```

**Solution**: Migrate checkpoint file or use new stage ID:

```bash
# Migrate checkpoint
python -m olympiad_data.runs.migration --input checkpoint.json --in-place

# Or update config to use new IDs
python src/train_with_run_config.py --run stage2_full --start-stage 2.1
```

### Issue 2: Different Completion Behavior

**Problem**: Training doesn't complete at same point as legacy mode

**Explanation**: Legacy mode uses dynamic graduation (accuracy thresholds). Run config mode uses explicit completion criteria.

**Solution**: Adjust completion criteria in YAML config:

```yaml
stages:
  - stage_id: "2.1"
    completion:
      mode: "aime_accuracy"
      consecutive_perfect_evals: 5  # Stricter than default 3
      timeout_steps: 100000
```

### Issue 3: Checkpoint File Structure Changed

**Problem**: Old checkpoint format incompatible with new system

**Solution**: Run config system uses separate execution state (`state.json`). Legacy curriculum checkpoints remain compatible with legacy mode.

For new runs, execution state is saved in:
```
checkpoints/
  state.json              # Run execution state (new system)
  checkpoint_*.pt         # Model checkpoints
```

### Issue 4: Can't Find Preset Config

**Problem**:
```
FileNotFoundError: Run config not found: stage2_phase1
```

**Solution**: Ensure you're running from project root:

```bash
# Wrong (in src/)
cd src
python train_with_run_config.py --run stage2_phase1

# Correct (project root)
cd /path/to/Olympiad-AI
python src/train_with_run_config.py --run stage2_phase1
```

---

## Side-by-Side Comparison

### Training a Single Stage

**Legacy Mode:**
```bash
python src/train_curriculum.py \
    --start-stage 2 \
    --graduation-threshold 0.98 \
    --batch-size 32 \
    --max-steps 50000
```

**Run Config Mode:**
```yaml
# configs/runs/single_stage.yaml
name: "single_stage"
description: "Train stage 2.1 only"

stages:
  - stage_id: "2.1"
    description: "Basic addition"
    completion:
      mode: "aime_accuracy"
      consecutive_perfect_evals: 3
      timeout_steps: 50000

default_completion:
  mode: "steps"
  max_steps: 50000

default_checkpoint:
  mode: "interval"
  interval_steps: 5000

batch_size: 32
```

```bash
python src/train_with_run_config.py --run single_stage
```

### Progressive Curriculum

**Legacy Mode:**
```bash
# Stage 1
python src/train_curriculum.py --start-stage 1 --batch-size 32

# Stage 2 (after manual inspection)
python src/train_curriculum.py --start-stage 2 --batch-size 32

# Stage 3 (after manual inspection)
python src/train_curriculum.py --start-stage 3 --batch-size 32
```

**Run Config Mode:**
```bash
# All stages in one run, with explicit sequencing
python src/train_with_run_config.py --run stage2_full

# Or slice to specific range
python src/train_with_run_config.py \
    --run stage2_full \
    --start-stage 2.1 \
    --end-stage 2.5
```

---

## Migration Checklist

- [ ] Backup existing checkpoints
- [ ] Migrate checkpoint files if needed (`python -m olympiad_data.runs.migration`)
- [ ] Update stage IDs in any custom scripts (2a → 2.1)
- [ ] Choose or create a run config YAML
- [ ] Test with `--run stage2_debug` first
- [ ] Update training scripts to use `train_with_run_config.py`
- [ ] Update documentation/README with new invocation

---

## Getting Help

- **Source Code**: `src/olympiad_data/runs/`
- **Examples**: `configs/runs/`
- **Tests**: `tests/runs/test_integration.py`
- **Schema Reference**: `src/olympiad_data/runs/schema.py`

For questions or issues, check:
1. This migration guide
2. Test examples in `tests/runs/`
3. Preset configs in `configs/runs/`
