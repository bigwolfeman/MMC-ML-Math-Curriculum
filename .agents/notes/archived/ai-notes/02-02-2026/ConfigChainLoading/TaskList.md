# Config Chain Loading - Task List

**Status**: IMPLEMENTED (2026-02-03)

**Feature**: Allow run configs to define repetition (epochs) or chain to another config upon completion.

**Use Cases**:
- Run stage2_full 3 times for reinforcement learning
- Auto-transition from stage2 → stage3 → stage4 without manual intervention
- Create complex training pipelines as config files

---

## Phase 1: Schema Changes

### T1.1 - Add chain fields to RunConfig dataclass
**File**: `src/olympiad_data/runs/schema.py`
**Status**: [ ] Pending

Add new fields to `RunConfig`:
```python
# Chain loading options
epochs: int = 1                          # Times to repeat this config (1 = run once)
next_config: Optional[str] = None        # Path/name of config to load after completion
reset_state_each_epoch: bool = True      # Reset completion trackers between epochs
carry_optimizer_state: bool = True       # Keep optimizer/scheduler state across epochs
```

**Validation needed**:
- `epochs >= 1`
- `next_config` path exists (if provided) - defer to runtime?
- Add to `__post_init__`, `to_dict`, `from_dict`

---

### T1.2 - Add ExecutionState tracking
**File**: `src/olympiad_data/runs/schema.py` (or new file)
**Status**: [ ] Pending

```python
@dataclass
class ChainState:
    """Tracks position in config chain execution."""
    current_epoch: int = 1
    config_chain: List[str] = field(default_factory=list)  # History of configs
    chain_start_step: int = 0  # Global step when chain started
```

This may already exist partially in `ExecutionState` - check and extend.

---

### T1.3 - Update YAML serialization
**Status**: [ ] Pending

Ensure new fields round-trip correctly:
- `to_dict()` includes new fields (only if non-default)
- `from_dict()` handles new fields with defaults
- Add test for YAML round-trip with chain fields

---

## Phase 2: Execution Logic

### T2.1 - Identify main execution loop location
**File**: `src/train_olympiad.py` or `src/olympiad_data/runs/executor.py`
**Status**: [ ] Pending

Find where "all stages complete" is detected. This is the hook point.

---

### T2.2 - Implement epoch looping
**Status**: [ ] Pending

After all stages complete:
```python
if chain_state.current_epoch < run_config.epochs:
    chain_state.current_epoch += 1
    if run_config.reset_state_each_epoch:
        reset_completion_trackers()
    log(f"Starting epoch {chain_state.current_epoch}/{run_config.epochs}")
    continue  # Re-enter stage loop
```

---

### T2.3 - Implement config chaining
**Status**: [ ] Pending

After epochs complete (or if epochs=1):
```python
if run_config.next_config:
    chain_state.config_chain.append(run_config.name)
    run_config = RunConfig.from_yaml(resolve_config_path(run_config.next_config))
    completion_trackers = create_completion_trackers(run_config)
    chain_state.current_epoch = 1
    log(f"Chaining to config: {run_config.name}")
    continue  # Start new config
```

---

### T2.4 - Add config path resolution
**Status**: [ ] Pending

`next_config` could be:
- Absolute path: `/path/to/config.yaml`
- Relative to configs/runs/: `stage3_full`
- Relative to current config: `./stage3_full.yaml`

Implement `resolve_config_path(name_or_path: str, current_config_path: Path) -> Path`

---

## Phase 3: Checkpoint Integration

### T3.1 - Save chain state in checkpoints
**Status**: [ ] Pending

Add to checkpoint save:
```python
checkpoint["chain_state"] = {
    "current_epoch": chain_state.current_epoch,
    "config_chain": chain_state.config_chain,
    "original_config": original_config_path,
}
```

---

### T3.2 - Restore chain state from checkpoints
**Status**: [ ] Pending

On resume:
1. Load checkpoint
2. If `chain_state` present, restore epoch/chain position
3. Reload the correct config if we're mid-chain

Edge case: What if the config file changed since checkpoint was saved?

---

### T3.3 - Handle optimizer state across epochs
**Status**: [ ] Pending

If `carry_optimizer_state=True`:
- Keep optimizer, scheduler, grad scaler state
- Only reset completion trackers

If `carry_optimizer_state=False`:
- Re-initialize optimizer with fresh state
- May want fresh warmup schedule

---

## Phase 4: CLI & Logging

### T4.1 - Add CLI flags
**File**: Argparse section of `train_olympiad.py`
**Status**: [ ] Pending

```
--epochs N          Override config epochs
--next-config PATH  Override next_config
--no-chain          Ignore chain settings (run once and stop)
```

---

### T4.2 - Enhance logging for chain execution
**Status**: [ ] Pending

Log messages:
- `[Chain] Epoch 2/3 starting`
- `[Chain] All epochs complete, transitioning to: stage3_full`
- `[Chain] Training pipeline complete. Configs executed: [stage2, stage3, stage4]`

WandB: Log epoch number, chain position, total configs in chain.

---

## Phase 5: Testing

### T5.1 - Unit tests for schema changes
**Status**: [ ] Pending
- Test validation of new fields
- Test YAML round-trip
- Test edge cases (epochs=0, circular chains)

### T5.2 - Integration test for epoch looping
**Status**: [ ] Pending
- Create mini config with 2 epochs, 1 stage
- Verify completion tracker resets
- Verify optimizer state handling

### T5.3 - Integration test for config chaining
**Status**: [ ] Pending
- Create config_a → config_b chain
- Verify transition happens
- Verify checkpoint/resume mid-chain

---

## Example Configs

### Epoch repetition:
```yaml
name: "stage2_3epochs"
epochs: 3
reset_state_each_epoch: true
# ... stages ...
```

### Config chain:
```yaml
name: "stage2_full"
next_config: "stage3_full"
# ... stages ...
```

### Combined:
```yaml
name: "stage2_reinforced"
epochs: 2
next_config: "stage3_full"
# Run stage2 twice, then move to stage3
```

---

## Dependencies

```
T1.1 ─┬─► T1.3
      └─► T2.1 ─► T2.2 ─┬─► T2.3 ─► T2.4
                        │
T1.2 ──────────────────►├─► T3.1 ─► T3.2 ─► T3.3
                        │
                        └─► T4.1 ─► T4.2

T5.* depends on all implementation tasks
```

---

## Estimated Complexity

| Phase | Tasks | Notes |
|-------|-------|-------|
| Schema | 3 | Straightforward dataclass changes |
| Execution | 4 | Medium - need to find right hook points |
| Checkpoints | 3 | Trickiest - state management across resets |
| CLI/Logging | 2 | Simple |
| Testing | 3 | Important for confidence |

**Total**: 15 tasks
