# Interface Contracts: Diffusion Training Infrastructure

## Module Interfaces

### training.shared

```python
# device.py
def setup_backends() -> None: ...          # Module-level cuDNN/TF32/flash attention
def setup_device(args) -> torch.device: ... # CUDA device selection

# config.py
def load_config(path: str) -> dict: ...

# scheduler.py
def create_lr_scheduler(
    optimizer: Optimizer,
    warmup_steps: int,
    max_steps: int,
    min_lr_ratio: float = 0.1,
) -> LambdaLR: ...

# checkpointing.py
class GracefulKiller:
    kill_now: bool
    def __init__(self, nocheckpoint: bool = False): ...
    def prompt_for_checkpoint(self) -> bool: ...

class CheckpointAdapter(Protocol):
    @property
    def global_step(self) -> int: ...
    def save_state(self, path: Path, **extra) -> None: ...
    def load_state(self, path: Path) -> dict: ...

def save_training_state(
    path: Path,
    adapter: CheckpointAdapter,
    scheduler: Optional[LRScheduler],
    curriculum_state: Optional[TrainingCurriculumState],
    step: int,
) -> None: ...

def load_training_state(
    path: Path,
    adapter: CheckpointAdapter,
    scheduler: Optional[LRScheduler],
) -> dict: ...

# progress.py
class TrainingProgressBar:
    def __init__(self, start_step, max_steps, stage=None, log_every=10): ...
    def update(self, step: int, metrics: dict, stage=None): ...
    def set_eval_results(self, step, loss, accuracy, answerable): ...
    def write(self, message: str): ...
    def close(self): ...

# gradient_tools.py
def compute_gradient_concentration(model: nn.Module, top_k: int = 128) -> dict: ...

# batch_types.py
@dataclass
class TrainingBatch:
    input_ids: Tensor
    target_ids: Tensor
    attention_mask: Tensor
    def to(self, device, non_blocking=False) -> "TrainingBatch": ...

@dataclass
class DiffusionBatch(TrainingBatch):
    timesteps: Tensor
    corruption_mask: Tensor
    clean_ids: Tensor

# logging.py  (re-exports from olympiad_data.training.wandb_logger)
from olympiad_data.training.wandb_logger import init_wandb, finish_wandb
def log_base_metrics(metrics: dict, step: int) -> None: ...
def log_curriculum_metrics(curriculum_state, metrics: dict, step: int) -> None: ...
def log_optimizer_metrics(optimizer, metrics: dict, step: int) -> None: ...

# grad_accumulation.py
class TrainerProtocol(Protocol):
    global_step: int
    def train_step(self, batch, use_amp=False, accumulate_only=False) -> dict: ...
    def zero_grad(self) -> None: ...
    def step_optimizers(self, update_gen=True, update_disc=False) -> tuple: ...

# dummy_data.py
def create_dummy_dataloader(vocab_size, seq_len, batch_size, num_batches) -> DataLoader: ...
```

### training.curriculum

```python
# stages.py
StageId = Union[int, str]
def parse_stage_id(stage_str: str) -> StageId: ...
def stage_to_numeric(stage: StageId) -> float: ...
def stage_reached_end(current: StageId, end: StageId) -> bool: ...

# system.py
@dataclass
class CurriculumSystem:
    tokenizer: MaskedTokenizer
    formatter: ProblemFormatter
    shard_manager: ShardManager
    sampler: CurriculumSampler
    curriculum_state: TrainingCurriculumState
    async_loader: Optional[AsyncCurriculumLoader]

def create_curriculum_system(config: dict, args, device) -> CurriculumSystem: ...

# graduation.py
@dataclass
class GraduationResult: ...  # see data-model.md
@dataclass
class GraduationContext: ...  # see data-model.md

def check_and_graduate(ctx: GraduationContext, metrics: dict) -> GraduationResult: ...
def execute_graduation(ctx: GraduationContext, old_stage, new_stage, reason) -> GraduationResult: ...

# completion.py
def create_completion_trackers(run_config: RunConfig) -> Dict[str, CompletionTracker]: ...

# batch_loader.py
def fetch_batch(
    async_loader: Optional[AsyncCurriculumLoader],
    sampler: Optional[CurriculumSampler],
    dataloader: Optional[DataLoader],
    batch_size: int,
    device: torch.device,
    is_jepa: bool = False,
    jepa_collator = None,
) -> TrainingBatch: ...
```

### training.diffusion

```python
# corruption.py
class NoiseSchedule(Protocol):
    def kappa(self, t: Tensor) -> Tensor: ...
    def d_kappa(self, t: Tensor) -> Tensor: ...
    def rate(self, t: Tensor) -> Tensor: ...

class LinearSchedule:
    def kappa(self, t: Tensor) -> Tensor: ...   # returns t
    def d_kappa(self, t: Tensor) -> Tensor: ...  # returns 1
    def rate(self, t: Tensor) -> Tensor: ...     # returns 1/(1-t)

def corrupt_tokens(
    clean_ids: Tensor,        # [B, T]
    t: Tensor,                # [B]
    schedule: NoiseSchedule,
    vocab_size: int,
) -> Tuple[Tensor, Tensor]:  # (corrupted_ids, corruption_mask)
    ...

# sampling.py
def euler_sample(
    model: nn.Module,
    prompt_ids: Tensor,       # [B, prompt_len] or None
    gen_length: int,
    num_steps: int,
    schedule: NoiseSchedule,
    vocab_size: int,
    temperature: float = 1.0,
) -> Tensor:                  # [B, gen_length]
    ...

# eval_metrics.py
def compute_diffusion_accuracy_batch(
    model: nn.Module,
    batch: TrainingBatch,
    tokenizer,
    num_sampling_steps: int = 64,
    max_gen_tokens: int = 256,
    use_amp: bool = True,
) -> dict: ...
```

### training.optimizer_factory

```python
def create_optimizer(
    model: nn.Module,
    args,
    config: dict,
    param_fn: Optional[Callable] = None,
) -> Tuple[Optimizer, Optional[Optimizer], Optional[LRScheduler]]:
    """Returns (gen_optimizer, disc_optimizer_or_None, scheduler_or_None)"""
    ...
```

### Model Interface: MulberryWrapper

```python
@ModelRegistry.register("mulberry")
class MulberryWrapper:
    config: MulberryConfig
    hidden_size: int   # property -> config.d_model
    vocab_size: int    # property -> config.vocab_size

    def forward(
        self,
        input_ids: Tensor,        # [B, T] — corrupted token IDs
        timesteps: Tensor,        # [B] — diffusion timestep per sequence
        labels: Optional[Tensor] = None,  # [B, T] — clean token IDs for loss
        corruption_mask: Optional[Tensor] = None,  # [B, T] — where to compute loss
    ) -> dict:
        """Returns {"logits": [B, T, V], "loss": scalar (if labels provided)}"""
        ...

    def sample(
        self,
        prompt_ids: Optional[Tensor],
        gen_length: int,
        num_steps: int = 64,
        temperature: float = 1.0,
    ) -> Tensor:
        """Generate tokens via iterative denoising."""
        ...
```

## Dependency Graph

```
train_diffusion.py
├── training.shared.device          (setup_backends, setup_device)
├── training.shared.config          (load_config)
├── training.shared.progress        (TrainingProgressBar)
├── training.shared.checkpointing   (GracefulKiller, DiffusionCheckpointAdapter, save/load)
├── training.shared.scheduler       (create_lr_scheduler)
├── training.shared.logging         (init_wandb, log_base_metrics, log_curriculum_metrics)
├── training.shared.batch_types     (DiffusionBatch)
├── training.shared.gradient_tools  (compute_gradient_concentration)
├── training.curriculum.system      (create_curriculum_system)
├── training.curriculum.stages      (parse_stage_id)
├── training.curriculum.graduation  (check_and_graduate, GraduationContext)
├── training.curriculum.completion  (create_completion_trackers)
├── training.curriculum.batch_loader(fetch_batch)
├── training.diffusion.corruption   (LinearSchedule, corrupt_tokens)
├── training.diffusion.sampling     (euler_sample)
├── training.diffusion.eval_metrics (compute_diffusion_accuracy_batch)
├── training.optimizer_factory      (create_optimizer)
└── models.mulberry                 (ModelRegistry.create("mulberry"))
```
