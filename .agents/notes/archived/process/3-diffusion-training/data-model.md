# Data Model: Diffusion Training Infrastructure

## Entities

### TrainingBatch (shared)
| Field | Type | Description |
|-------|------|-------------|
| input_ids | Tensor[B, T] | Token IDs |
| target_ids | Tensor[B, T] | Label IDs (-100 for masked positions) |
| attention_mask | Tensor[B, T] | 1 for real tokens, 0 for padding |

**Properties:** `batch_size`, `seq_len`
**Methods:** `.to(device)` for GPU transfer

### DiffusionBatch (extends TrainingBatch)
| Field | Type | Description |
|-------|------|-------------|
| timesteps | Tensor[B] | Sampled timestep per sequence, t in [0, 1-eps] |
| corruption_mask | Tensor[B, T] | 1 where token was corrupted, 0 where clean |
| clean_ids | Tensor[B, T] | Original clean token IDs (loss computed against these) |

**Note:** `input_ids` contains corrupted tokens. `clean_ids` contains originals for loss computation.

### CurriculumSystem
| Field | Type | Description |
|-------|------|-------------|
| tokenizer | MaskedTokenizer | Tokenizer with special math tokens |
| formatter | ProblemFormatter | Formats problems to text |
| shard_manager | ShardManager | Manages pre-tokenized shards |
| sampler | CurriculumSampler | Samples batches with mixing |
| curriculum_state | TrainingCurriculumState | Tracks current stage + graduation |
| async_loader | AsyncCurriculumLoader | Background batch prefetching |

**Factory:** `create_curriculum_system(config, args, device) -> CurriculumSystem`

### GraduationContext
| Field | Type | Description |
|-------|------|-------------|
| curriculum_state | TrainingCurriculumState | Stage tracking |
| sampler | CurriculumSampler | For cache clearing + stage update |
| model | nn.Module | For memory reset (AR) or no-op (diffusion) |
| trainer | Optional | ProfessorForcingTrainer (AR) or None (diffusion) |
| device | torch.device | For CUDA cache clearing |
| checkpoint_dir | Path | For graduation checkpoint |
| step | int | Current training step |
| wandb_enabled | bool | Whether to log graduation event |
| progress_bar | TrainingProgressBar | For graduation message |
| async_loader | Optional | For cache invalidation |
| current_forcing_mode | str | "teacher"/"professor"/"student" (AR) or "diffusion" |
| fast_mode | Optional[int] | Stage threshold for mode switch |
| hyper_mode | Optional[int] | Stage threshold for hyper mode |
| end_stage | Optional | Stop training at this stage |
| is_jepa | bool | JEPA mode flag |
| gen_optimizer | Optimizer | For potential LR reset |
| config | dict | Training config |

### GraduationResult
| Field | Type | Description |
|-------|------|-------------|
| graduated | bool | Whether graduation occurred |
| old_stage | Optional | Previous stage |
| new_stage | Optional | New stage after graduation |
| reason | str | Human-readable graduation reason |
| checkpoint_path | Optional[Path] | Path to graduation checkpoint |
| reached_end_stage | bool | Whether we hit the end-stage boundary |

### CheckpointAdapter (protocol)
| Method | Signature | Description |
|--------|-----------|-------------|
| save_state | (path, **extra) -> None | Save trainer-specific state |
| load_state | (path) -> dict | Load trainer-specific state |
| global_step | property -> int | Current step |

**Implementations:** `ARCheckpointAdapter` (wraps ProfessorForcingTrainer), `DiffusionCheckpointAdapter` (saves model + optimizer + noise schedule state)

### MulberryConfig
| Field | Type | Default | Description |
|-------|------|---------|-------------|
| d_model | int | 512 | Hidden dimension |
| n_heads | int | 8 | Query heads |
| n_layers | int | 22 | Transformer blocks |
| d_ff | int | 2048 | FFN hidden dim |
| n_kv_heads | int | 4 | KV heads (GQA) |
| max_seq_len | int | 2048 | Max sequence length |
| vocab_size | int | 49152 | Vocabulary size |
| dropout | float | 0.0 | Dropout rate |
| noise_schedule | str | "linear" | Noise schedule type |
| num_sampling_steps | int | 64 | Denoising steps for generation |
| time_embed_dim | int | 128 | Timestep embedding dimension |
| adaln_zero_init | bool | True | Zero-init AdaLN modulation |

### LinearSchedule
| Method | Signature | Description |
|--------|-----------|-------------|
| kappa | (t: Tensor) -> Tensor | Returns t (identity) |
| d_kappa | (t: Tensor) -> Tensor | Returns 1 (constant derivative) |
| rate | (t: Tensor) -> Tensor | Returns 1/(1-t) (exit rate) |

## State Transitions

### Curriculum Stage Progression
```
Stage 0 → Stage 2.1 → Stage 2.2 → ... → Stage 12
           ↑                                    ↑
     start-stage                           end-stage
```
Each stage graduates when completion criteria met (accuracy, steps, or loss threshold).

### Diffusion Denoising Process
```
t=1.0 (pure noise/uniform random)
  ↓ step
t=0.9 (mostly noise, some signal emerging)
  ↓ step
  ...
  ↓ step
t=0.0 (clean tokens, generation complete)
```

### Training Loop State Machine
```
INIT → TRAINING → [EVAL → TRAINING]* → GRADUATION → TRAINING → ... → END
                                            ↓
                                     (side effects:
                                      reset memory,
                                      clear cache,
                                      update sampler,
                                      checkpoint,
                                      mode switch)
```
