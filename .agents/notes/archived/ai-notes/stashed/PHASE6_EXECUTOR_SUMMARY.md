# Phase 6: Run Executor - Implementation Summary

## Overview
Implemented the orchestration layer for executing training runs across multiple stages. The executor bridges the gap between configuration (RunConfig) and actual training by managing stage progression, completion tracking, and state persistence.

## Files Created

### 1. src/olympiad_data/runs/executor.py
Main implementation with three key classes:

**ExecutionState:**
- Persistent state for run execution (survives restarts)
- Tracks completed stages and current progress
- JSON serialization for save/load
- Methods:
  - `mark_stage_complete()`: Mark stage as done with metadata
  - `is_stage_complete()`: Check if stage is complete
  - `to_dict()`/`from_dict()`: Serialization
  - `save()`/`load()`: File persistence

**StageContext:**
- Per-stage training context provided to training loops
- Wraps completion tracker, checkpoint manager, and difficulty scheduler
- Unified interface for:
  - `record_step()`: Log training steps
  - `record_eval()`: Log evaluation results
  - `check_completion()`: Check if stage is done
  - `should_checkpoint()`: Check if checkpoint should be saved
  - `is_complete`: Property for quick completion check
  - `get_difficulty()`: Get current difficulty value

**RunExecutor:**
- Main orchestration class
- Key features:
  - `stages()`: Iterator yielding StageContext for each stage
  - `finalize_stage()`: Mark stage complete after training
  - Resume support with state persistence
  - Skip completed stages when `skip_completed=True`
  - Start from specific stage with `resume_from_stage`
  - Progress tracking with `get_progress()`, `is_complete()`
- Creates checkpoint directory automatically
- Manages execution state across restarts

**execute_run():**
- Convenience function for complete run execution
- Wraps RunExecutor with automatic stage finalization
- Simplified API for common use case

## Key Design Decisions

### 1. Explicit Stage Finalization
The `stages()` iterator cannot automatically detect when training is complete due to how Python generators work. If the training loop breaks early, code after `yield` doesn't run. Therefore, we require explicit `finalize_stage()` calls:

```python
for stage_ctx in executor.stages():
    train_stage(stage_ctx)
    executor.finalize_stage(stage_ctx)  # Required!
```

This design is clearer and more explicit than trying to detect completion automatically.

### 2. Resume Logic
- `resume=True`: Load existing state and continue from `current_stage_index`
- `skip_completed=True`: Within iteration, skip stages marked complete
- `resume_from_stage="X"`: Override start position to specific stage

The combination allows flexible restart behavior:
- Resume from crash: `resume=True, skip_completed=True`
- Re-run all stages: `resume=False` (or delete state file)
- Start from middle: `resume_from_stage="2.5"`

### 3. State Persistence
State is saved:
- When entering each stage
- After finalizing each stage (if complete)

This ensures minimal progress loss on crashes.

### 4. Separation of Concerns
- ExecutionState: Just progress tracking (which stages are done)
- StageContext: Training interface (step/eval recording, completion checking)
- RunExecutor: Orchestration (iteration, resume, state management)

## Tests Created

### tests/runs/test_executor.py (27 tests, all passing)

**ExecutionState Tests (5 tests):**
- Initialization
- Mark complete with/without metadata
- Serialization/deserialization
- Save/load from file
- Load nonexistent file error

**StageContext Tests (6 tests):**
- Creation
- Record steps and check completion
- Record evaluations (AIME accuracy mode)
- Checkpoint timing
- Get difficulty (default and with scheduler)

**RunExecutor Tests (13 tests):**
- Initialization and checkpoint directory creation
- Stage iteration
- Skip completed stages behavior
- Skip completed false behavior
- Resume from specific stage
- Invalid resume_from_stage error
- State persistence across instances
- Resume without state error
- Progress tracking
- Completion checking
- Current stage tracking
- Create stage context with different completion modes

**Integration Tests (3 tests):**
- execute_run end-to-end
- execute_run with resume
- Create stage context with aime_accuracy and loss modes

## Integration with Existing System

The executor integrates cleanly with the previously implemented phases:
- **Phase 1 (schema.py)**: Uses RunConfig, StageSpec, CompletionCriteria, CheckpointStrategy
- **Phase 4 (completion.py)**: Creates CompletionTracker for each stage
- **Phase 5 (checkpointing.py)**: Creates CheckpointManager and DifficultyScheduler

## Usage Example

```python
from olympiad_data.runs import RunConfig, RunExecutor

# Load configuration
config = RunConfig.from_yaml("arithmetic_v1.yaml")

# Create executor
executor = RunExecutor(
    config,
    checkpoint_dir="checkpoints/run1",
    resume=True  # Resume from previous run if state exists
)

# Train each stage
for stage_ctx in executor.stages():
    print(f"Training {stage_ctx.stage_id}")

    for step in range(100000):
        # Training step
        loss = train_step(model, batch)
        stage_ctx.record_step(step, loss)

        # Evaluation
        if step % 1000 == 0:
            accuracy = evaluate(model)
            stage_ctx.record_eval(step, accuracy=accuracy)

        # Checkpointing
        if stage_ctx.should_checkpoint(step):
            save_checkpoint(model, step)

        # Check completion
        if stage_ctx.is_complete:
            break

    # Finalize stage (marks as complete if done)
    executor.finalize_stage(stage_ctx)

    print(f"Completed {stage_ctx.stage_id}")

print("Run complete!")
```

## Success Criteria Met

- [x] ExecutionState serializes and deserializes correctly
- [x] RunExecutor creates checkpoint directory
- [x] Stages iterate in correct order
- [x] skip_completed skips already-completed stages
- [x] resume_from_stage starts from specified stage
- [x] State persists after each stage
- [x] StageContext tracks steps and evals correctly
- [x] All 27 tests pass

## Next Steps

Phase 6 completes the core run configuration system. Potential future enhancements:
- Phase 7: Loader module for YAML config loading with CLI overrides
- Phase 8: Integration with actual training loop
- Phase 9: Distributed training support
- Phase 10: Experiment tracking and logging integration
