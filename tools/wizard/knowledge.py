"""Parameter knowledge base for the training wizard.

Stores everything the wizard knows about CLI parameters: names, types,
defaults, explanations, groupings, relevance scores, and conflict rules.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class ParamInfo:
    """Complete knowledge about one CLI parameter."""

    name: str  # CLI flag name: "--batch-size"
    attr: str  # Python attribute: "batch_size"
    type: str  # "int", "float", "str", "bool", "flag"
    default: Any  # Default value
    explanation: str  # WHY this matters (not just WHAT)
    short_help: str  # One-line for command output
    group: str  # "core", "training", "curriculum", "memory", "loss", "eval", "perf", "debug", "optimizer", "prof_forcing"
    choices: list[str] | None = None  # Valid choices if applicable
    advanced: bool = False  # Hidden in basic flow, shown in advanced


@dataclass
class Conflict:
    """A known parameter conflict or interaction."""

    id: str
    description: str  # What the conflict is
    severity: str  # "error", "warning", "info"
    resolution: str  # Suggested fix

    def check(self, state: dict[str, Any]) -> bool:
        """Override in subclasses or use ConflictRule."""
        return False


class ConflictRule(Conflict):
    """Conflict with a callable condition."""

    def __init__(
        self,
        id: str,
        description: str,
        severity: str,
        resolution: str,
        condition: Callable[[dict[str, Any]], bool],
    ):
        super().__init__(id, description, severity, resolution)
        self._condition = condition

    def check(self, state: dict[str, Any]) -> bool:
        return self._condition(state)


# ---------------------------------------------------------------------------
# Parameter Registry
# ---------------------------------------------------------------------------

PARAMS: list[ParamInfo] = [
    # === CORE ===
    ParamInfo(
        name="--config",
        attr="config",
        type="str",
        default="configs/olympiad_120m.yaml",
        explanation=(
            "Path to the YAML config file that sets model architecture defaults "
            "(d_model, n_layers, n_heads, etc.). CLI arguments override YAML values."
        ),
        short_help="Model config YAML path",
        group="core",
    ),
    ParamInfo(
        name="--model",
        attr="model",
        type="str",
        default="titanmac",
        explanation=(
            "Model architecture. 'titanmac' is the primary research target with "
            "neural long-term memory. 'blueberry' is the vanilla transformer baseline. "
            "'hrm' is experimental (hierarchical reasoning)."
        ),
        short_help="Model architecture",
        group="core",
        choices=["titanmac", "blueberry", "hrm"],
    ),
    ParamInfo(
        name="--vocab-size",
        attr="vocab_size",
        type="int",
        default=49179,
        explanation="Vocabulary size (StarCoder2-15b base + 27 special math tokens). Rarely changed.",
        short_help="Vocabulary size",
        group="core",
        advanced=True,
    ),
    ParamInfo(
        name="--d-model",
        attr="d_model",
        type="int",
        default=768,
        explanation="Model embedding dimension. 768 gives ~120M params with 12 layers. Changing this changes model size significantly.",
        short_help="Model dimension",
        group="core",
        advanced=True,
    ),
    ParamInfo(
        name="--n-layers",
        attr="n_layers",
        type="int",
        default=12,
        explanation="Number of transformer layers. More layers = more capacity but slower training.",
        short_help="Transformer layers",
        group="core",
        advanced=True,
    ),
    ParamInfo(
        name="--n-heads",
        attr="n_heads",
        type="int",
        default=12,
        explanation="Number of attention heads. Must evenly divide d_model.",
        short_help="Attention heads",
        group="core",
        advanced=True,
    ),
    # === TRAINING ===
    ParamInfo(
        name="--batch-size",
        attr="batch_size",
        type="int",
        default=32,
        explanation=(
            "Problems per training batch. Larger = more stable gradients but more VRAM. "
            "On 5090 (32GB): 128 for stage 0 (short seqs), 32 for later stages (longer seqs). "
            "Model throughput: ~300-450 samples/sec at batch=32."
        ),
        short_help="Batch size per GPU",
        group="training",
    ),
    ParamInfo(
        name="--learning-rate",
        attr="learning_rate",
        type="float",
        default=3e-4,
        explanation=(
            "Generator learning rate. 3e-4 is a good default for AdamW with the 120M model. "
            "Too high causes instability, too low slows convergence."
        ),
        short_help="Generator learning rate",
        group="training",
    ),
    ParamInfo(
        name="--disc-lr",
        attr="disc_lr",
        type="float",
        default=3e-4,
        explanation="Discriminator learning rate (only used with professor forcing).",
        short_help="Discriminator learning rate",
        group="training",
        advanced=True,
    ),
    ParamInfo(
        name="--weight-decay",
        attr="weight_decay",
        type="float",
        default=0.01,
        explanation="Weight decay for AdamW optimizer. Prevents weight growth, especially important for neural memory stability.",
        short_help="AdamW weight decay",
        group="training",
        advanced=True,
    ),
    ParamInfo(
        name="--max-steps",
        attr="max_steps",
        type="int",
        default=1_000_000,
        explanation=(
            "Maximum training steps. Stage 0 converges in ~2000 steps, full stage 2 "
            "takes ~260k steps. Set lower for experiments."
        ),
        short_help="Maximum training steps",
        group="training",
    ),
    ParamInfo(
        name="--warmup-steps",
        attr="warmup_steps",
        type="int",
        default=1000,
        explanation="LR warmup steps. Ramps from near-zero to full learning rate. Important for training stability.",
        short_help="LR warmup steps",
        group="training",
    ),
    ParamInfo(
        name="--use-lr-scheduler",
        attr="use_lr_scheduler",
        type="flag",
        default=True,
        explanation="Enable cosine LR decay schedule after warmup. Recommended for long training runs.",
        short_help="Enable LR scheduler",
        group="training",
        advanced=True,
    ),
    ParamInfo(
        name="--no-lr-scheduler",
        attr="no_lr_scheduler",
        type="flag",
        default=False,
        explanation="Disable LR scheduler. Use constant LR after warmup.",
        short_help="Disable LR scheduler",
        group="training",
        advanced=True,
    ),
    ParamInfo(
        name="--min-lr-ratio",
        attr="min_lr_ratio",
        type="float",
        default=0.1,
        explanation="Minimum LR as fraction of base LR for cosine decay (floor = base_lr * ratio).",
        short_help="Min LR ratio for cosine decay",
        group="training",
        advanced=True,
    ),
    ParamInfo(
        name="--gradient-accumulation",
        attr="gradient_accumulation",
        type="int",
        default=1,
        explanation="Accumulate gradients over N steps before optimizer.step(). Effective batch = batch_size * N.",
        short_help="Gradient accumulation steps",
        group="training",
        advanced=True,
    ),
    # === SEQUENCE ===
    ParamInfo(
        name="--seq-len",
        attr="seq_len",
        type="int",
        default=512,
        explanation="Training sequence length. Actual seq len scales with problem complexity (stage 2.1 ≈ 52 tokens).",
        short_help="Training sequence length",
        group="training",
        advanced=True,
    ),
    ParamInfo(
        name="--max-seq-len",
        attr="max_seq_len",
        type="int",
        default=2048,
        explanation="Maximum sequence length the model supports. Affects positional encoding and memory allocation.",
        short_help="Max model sequence length",
        group="training",
        advanced=True,
    ),
    ParamInfo(
        name="--window-size",
        attr="window_size",
        type="int",
        default=512,
        explanation="Attention window size for windowed/block-sparse attention.",
        short_help="Attention window size",
        group="training",
        advanced=True,
    ),
    # === CURRICULUM ===
    ParamInfo(
        name="--start-stage",
        attr="start_stage",
        type="str",
        default="1",
        explanation=(
            "Starting curriculum stage. Stage 0: basic arithmetic, Stage 2: full arithmetic "
            "(2.1-2.21), Stage 3: fractions, Stage 5-6: algebra, Stage 7: number theory."
        ),
        short_help="Starting curriculum stage",
        group="curriculum",
    ),
    ParamInfo(
        name="--end-stage",
        attr="end_stage",
        type="str",
        default=None,
        explanation="Stop training before this stage. E.g., --end-stage 4 stops after stage 3.",
        short_help="Stop before this stage",
        group="curriculum",
    ),
    ParamInfo(
        name="--difficulty",
        attr="difficulty",
        type="float",
        default=0.5,
        explanation="Problem difficulty within stage (0.0-1.0). Controls operand ranges. 1.0 = full difficulty.",
        short_help="Problem difficulty (0-1)",
        group="curriculum",
    ),
    ParamInfo(
        name="--no-graduation",
        attr="no_graduation",
        type="flag",
        default=False,
        explanation="Stay on current stage forever. Useful for single-stage experiments and ablations.",
        short_help="Disable stage graduation",
        group="curriculum",
    ),
    ParamInfo(
        name="--grok-threshold",
        attr="grok_threshold",
        type="float",
        default=0.003,
        explanation=(
            "Loss threshold for grok-based graduation. When average loss stays below this "
            "for grok_window steps, the model graduates to the next stage."
        ),
        short_help="Loss threshold for graduation",
        group="curriculum",
    ),
    ParamInfo(
        name="--grok-window",
        attr="grok_window",
        type="int",
        default=600,
        explanation="Steps to average loss over for grok threshold. 600 = ~6 evaluation cycles at eval_every=100.",
        short_help="Steps for grok averaging",
        group="curriculum",
    ),
    ParamInfo(
        name="--no-lookback",
        attr="no_lookback",
        type="str",
        default=None,
        explanation="Comma-separated stages to exclude from lookback/review sampling (e.g., '1,2a').",
        short_help="Exclude stages from review",
        group="curriculum",
        advanced=True,
    ),
    ParamInfo(
        name="--preview",
        attr="preview",
        type="flag",
        default=False,
        explanation="Enable curriculum preview (70-20-10 mixing: 70% current, 20% review, 10% preview of next stage).",
        short_help="Enable curriculum preview",
        group="curriculum",
    ),
    ParamInfo(
        name="--shard-size",
        attr="shard_size",
        type="int",
        default=10000,
        explanation="Problems per curriculum shard. Larger shards = less regeneration overhead but more RAM.",
        short_help="Problems per shard",
        group="curriculum",
        advanced=True,
    ),
    ParamInfo(
        name="--tokenizer-name",
        attr="tokenizer_name",
        type="str",
        default="bigcode/starcoder2-15b",
        explanation="HuggingFace tokenizer. Uses StarCoder2-15b with 27 special math tokens added.",
        short_help="Tokenizer model",
        group="curriculum",
        advanced=True,
    ),
    # === RUN CONFIG ===
    ParamInfo(
        name="--run",
        attr="run",
        type="str",
        default=None,
        explanation=(
            "Run config name or path. Loads a multi-stage training sequence from configs/runs/. "
            "E.g., 'stage2_full' for complete arithmetic curriculum, 'stage3_full' for fractions."
        ),
        short_help="Run config name/path",
        group="curriculum",
    ),
    # === LOSS ===
    ParamInfo(
        name="--answer-weight",
        attr="answer_weight",
        type="float",
        default=5.0,
        explanation=(
            "Loss weight for answer tokens (inside <|A|>...<|/A|> tags). Higher = more focus on "
            "getting the answer right vs format tokens. Recommended: 10-15 for stable format."
        ),
        short_help="Answer token loss weight",
        group="loss",
    ),
    ParamInfo(
        name="--sharp-logits",
        attr="sharp_logits",
        type="flag",
        default=False,
        explanation=(
            "Enable focal loss + margin loss. Penalizes confident wrong predictions and enforces "
            "deterministic outputs. Recommended for math tasks where answers are exact."
        ),
        short_help="Enable focal + margin loss",
        group="loss",
    ),
    ParamInfo(
        name="--focal-gamma",
        attr="focal_gamma",
        type="float",
        default=2.0,
        explanation="Focal loss gamma. Higher = more down-weighting of easy examples. 2.0 is standard.",
        short_help="Focal loss gamma",
        group="loss",
        advanced=True,
    ),
    ParamInfo(
        name="--margin",
        attr="margin",
        type="float",
        default=1.0,
        explanation="Margin loss margin. Correct logit must beat max wrong logit by this amount.",
        short_help="Margin loss margin",
        group="loss",
        advanced=True,
    ),
    ParamInfo(
        name="--margin-lambda",
        attr="margin_lambda",
        type="float",
        default=0.1,
        explanation="Weight for margin loss in combined loss. Too high causes instability.",
        short_help="Margin loss weight",
        group="loss",
        advanced=True,
    ),
    ParamInfo(
        name="--format-mode",
        attr="format_mode",
        type="str",
        default="structured",
        explanation="'structured': full <|S|>,<|A|> tags. 'minimal': simple 'QUESTION = ANSWER' format.",
        short_help="Problem format mode",
        group="loss",
        choices=["structured", "minimal"],
        advanced=True,
    ),
    # === EVALUATION & LOGGING ===
    ParamInfo(
        name="--eval-every",
        attr="eval_every",
        type="int",
        default=100,
        explanation="Run evaluation every N steps. Measures gen_em (exact match), gen_answerable, tf_accuracy.",
        short_help="Evaluate every N steps",
        group="eval",
    ),
    ParamInfo(
        name="--sample-every",
        attr="sample_every",
        type="int",
        default=200,
        explanation="Print sample input/output pairs every N steps. 0 to disable.",
        short_help="Print samples every N steps",
        group="eval",
    ),
    ParamInfo(
        name="--log-every",
        attr="log_every",
        type="int",
        default=10,
        explanation="Log metrics to console/WandB every N steps.",
        short_help="Log metrics every N steps",
        group="eval",
        advanced=True,
    ),
    ParamInfo(
        name="--wandb-project",
        attr="wandb_project",
        type="str",
        default="olympiad-ai",
        explanation="WandB project name for experiment tracking.",
        short_help="WandB project name",
        group="eval",
    ),
    ParamInfo(
        name="--wandb-run-name",
        attr="wandb_run_name",
        type="str",
        default=None,
        explanation="WandB run name. Auto-generated if not set.",
        short_help="WandB run name",
        group="eval",
    ),
    ParamInfo(
        name="--no-wandb",
        attr="no_wandb",
        type="flag",
        default=False,
        explanation="Disable WandB logging entirely. Good for quick tests.",
        short_help="Disable WandB",
        group="eval",
    ),
    ParamInfo(
        name="--aime-magnitude",
        attr="aime_magnitude",
        type="flag",
        default=False,
        explanation="Use magnitude-based scoring (how close) instead of binary (right/wrong).",
        short_help="Magnitude-based scoring",
        group="eval",
        advanced=True,
    ),
    ParamInfo(
        name="--held-out-eval",
        attr="held_out_eval",
        type="str",
        default=None,
        explanation="Name of held-out validation dataset (e.g., 'overfit-0-val').",
        short_help="Held-out eval set name",
        group="eval",
        advanced=True,
    ),
    ParamInfo(
        name="--top-grads",
        attr="top_grads",
        type="flag",
        default=False,
        explanation="Track gradient magnitude concentration in top-k parameters.",
        short_help="Track gradient sparsity",
        group="eval",
        advanced=True,
    ),
    ParamInfo(
        name="--no-progress-bar",
        attr="no_progress_bar",
        type="flag",
        default=False,
        explanation="Disable tqdm progress bar, use line-by-line logging instead.",
        short_help="Disable progress bar",
        group="eval",
        advanced=True,
    ),
    # === PROFESSOR FORCING ===
    ParamInfo(
        name="--no-professor-forcing",
        attr="no_professor_forcing",
        type="flag",
        default=False,
        explanation=(
            "Disable professor forcing (teacher forcing only). Much faster training, "
            "no discriminator overhead. Recommended for most experiments."
        ),
        short_help="Disable professor forcing",
        group="prof_forcing",
    ),
    ParamInfo(
        name="--fr-seq-len",
        attr="fr_seq_len",
        type="int",
        default=64,
        explanation="Free-running sequence length for professor forcing generation evaluation.",
        short_help="Free-running seq length",
        group="prof_forcing",
        advanced=True,
    ),
    ParamInfo(
        name="--lambda-adv",
        attr="lambda_adv",
        type="float",
        default=1.0,
        explanation="Adversarial loss weight for professor forcing.",
        short_help="Adversarial loss weight",
        group="prof_forcing",
        advanced=True,
    ),
    ParamInfo(
        name="--disc-acc-low",
        attr="disc_acc_low",
        type="float",
        default=0.75,
        explanation="Lower discriminator accuracy threshold.",
        short_help="Disc accuracy lower bound",
        group="prof_forcing",
        advanced=True,
    ),
    ParamInfo(
        name="--disc-acc-high",
        attr="disc_acc_high",
        type="float",
        default=0.99,
        explanation="Upper discriminator accuracy threshold.",
        short_help="Disc accuracy upper bound",
        group="prof_forcing",
        advanced=True,
    ),
    ParamInfo(
        name="--gumbel-temp",
        attr="gumbel_temp",
        type="float",
        default=1.0,
        explanation="Gumbel-Softmax temperature for differentiable sampling.",
        short_help="Gumbel-Softmax temperature",
        group="prof_forcing",
        advanced=True,
    ),
    # === TRAINING MODES ===
    ParamInfo(
        name="--student-forcing",
        attr="student_forcing",
        type="flag",
        default=False,
        explanation="Use student forcing throughout (no discriminator, model generates own tokens).",
        short_help="Student forcing mode",
        group="prof_forcing",
        advanced=True,
    ),
    ParamInfo(
        name="--fast-mode",
        attr="fast_mode",
        type="int",
        default=None,
        explanation="Professor forcing until STAGE, then switch to student forcing.",
        short_help="Prof forcing until stage N",
        group="prof_forcing",
        advanced=True,
    ),
    ParamInfo(
        name="--hyper-mode",
        attr="hyper_mode",
        type="int",
        default=None,
        explanation="Teacher forcing until STAGE, then switch to student forcing.",
        short_help="Teacher forcing until stage N",
        group="prof_forcing",
        advanced=True,
    ),
    # === CHECKPOINTING ===
    ParamInfo(
        name="--checkpoint-dir",
        attr="checkpoint_dir",
        type="str",
        default="checkpoints",
        explanation="Directory to save model checkpoints.",
        short_help="Checkpoint directory",
        group="checkpointing",
    ),
    ParamInfo(
        name="--save-every",
        attr="save_every",
        type="int",
        default=10000,
        explanation="Save checkpoint every N steps.",
        short_help="Checkpoint interval (steps)",
        group="checkpointing",
    ),
    ParamInfo(
        name="--resume",
        attr="resume",
        type="str",
        default=None,
        explanation="Resume training from checkpoint path (e.g., checkpoints/step_5000.pt).",
        short_help="Resume from checkpoint",
        group="checkpointing",
    ),
    ParamInfo(
        name="--nocheckpoint",
        attr="nocheckpoint",
        type="flag",
        default=False,
        explanation="Disable all automatic checkpointing. On Ctrl+C, prompts to save.",
        short_help="Disable checkpointing",
        group="checkpointing",
    ),
    # === PERFORMANCE ===
    ParamInfo(
        name="--use-amp",
        attr="use_amp",
        type="flag",
        default=True,
        explanation="Use automatic mixed precision (bf16). Halves memory usage with minimal accuracy loss.",
        short_help="Enable mixed precision",
        group="perf",
    ),
    ParamInfo(
        name="--no-amp",
        attr="no_amp",
        type="flag",
        default=False,
        explanation="Disable mixed precision. Uses full fp32. Higher VRAM usage.",
        short_help="Disable mixed precision",
        group="perf",
    ),
    ParamInfo(
        name="--gradient-checkpointing",
        attr="gradient_checkpointing",
        type="flag",
        default=True,
        explanation="Recompute activations during backward pass to save memory. Trades compute for VRAM.",
        short_help="Enable gradient checkpointing",
        group="perf",
    ),
    ParamInfo(
        name="--compile",
        attr="compile",
        type="flag",
        default=False,
        explanation="Use torch.compile (PyTorch 2.0+). May speed up training after initial compilation.",
        short_help="Enable torch.compile",
        group="perf",
        advanced=True,
    ),
    ParamInfo(
        name="--num-workers",
        attr="num_workers",
        type="int",
        default=2,
        explanation="Async data loading worker threads. 0 for synchronous loading.",
        short_help="Data loading workers",
        group="perf",
        advanced=True,
    ),
    ParamInfo(
        name="--prefetch-count",
        attr="prefetch_count",
        type="int",
        default=4,
        explanation="Batches to prefetch ahead of training.",
        short_help="Prefetch count",
        group="perf",
        advanced=True,
    ),
    ParamInfo(
        name="--no-pin-memory",
        attr="no_pin_memory",
        type="flag",
        default=False,
        explanation="Disable pinned memory for CPU-GPU transfer.",
        short_help="Disable pinned memory",
        group="perf",
        advanced=True,
    ),
    # === NEURAL MEMORY ===
    ParamInfo(
        name="--use-neural-memory",
        attr="use_neural_memory",
        type="flag",
        default=True,
        explanation=(
            "Enable gradient-based neural long-term memory (Titans paper). "
            "MLP weights serve as external memory updated via gradient descent."
        ),
        short_help="Enable neural memory",
        group="memory",
    ),
    ParamInfo(
        name="--no-neural-memory",
        attr="use_neural_memory",
        type="flag",
        default=False,
        explanation="Disable neural memory. Use as baseline transformer for ablation studies.",
        short_help="Disable neural memory",
        group="memory",
    ),
    ParamInfo(
        name="--titans-variant",
        attr="titans_variant",
        type="str",
        default="MAC",
        explanation=(
            "MAC: Memory as Context (concatenate memory tokens, most stable). "
            "MAG: Memory as Gate (gate attention with memory signals). "
            "MAL: Memory as Layer (replace attention in some layers; may be flawed)."
        ),
        short_help="Titans memory variant",
        group="memory",
        choices=["MAC", "MAG", "MAL"],
    ),
    ParamInfo(
        name="--n-memory-layers",
        attr="n_memory_layers",
        type="int",
        default=2,
        explanation="Layers in memory MLP. >= 2 recommended for sufficient capacity.",
        short_help="Memory MLP layers",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--memory-theta-lr",
        attr="memory_theta_lr",
        type="float",
        default=0.001,
        explanation=(
            "Learning rate for memory gradient descent. CRITICAL: 0.01 causes cascade collapse "
            "from loss spikes. 0.001 is proven stable through 143k+ steps."
        ),
        short_help="Memory GD learning rate",
        group="memory",
    ),
    ParamInfo(
        name="--segment-size",
        attr="segment_size",
        type="int",
        default=512,
        explanation="Segment size for MAC processing. Memory tokens prepended to each segment.",
        short_help="MAC segment size",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--n-memory-tokens",
        attr="n_memory_tokens",
        type="int",
        default=32,
        explanation="Memory tokens retrieved per segment. More = richer memory but uses attention budget.",
        short_help="Memory tokens per segment",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--memory-forget-hidden",
        attr="memory_forget_hidden",
        type="int",
        default=32,
        explanation="Hidden dim for forget gate MLP.",
        short_help="Forget gate hidden dim",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--memory-decay-hidden",
        attr="memory_decay_hidden",
        type="int",
        default=32,
        explanation="Hidden dim for momentum decay gate MLP.",
        short_help="Decay gate hidden dim",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--d-memory",
        attr="d_memory",
        type="int",
        default=None,
        explanation="Memory dimension (defaults to d_model). Lower = faster memory ops, less capacity.",
        short_help="Memory dimension",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--use-triton",
        attr="use_triton",
        type="flag",
        default=True,
        explanation="Use Triton kernel for memory updates (faster).",
        short_help="Use Triton memory kernel",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--no-triton",
        attr="use_triton",
        type="flag",
        default=False,
        explanation="Use PyTorch autograd for memory updates (slower but more stable).",
        short_help="Use autograd memory",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--no-test-time-memory",
        attr="enable_test_time_memory",
        type="flag",
        default=False,
        explanation="Disable memory MLP updates during inference. Removes core Titans innovation.",
        short_help="Disable test-time memory",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--memory-warmup-steps",
        attr="memory_warmup_steps",
        type="int",
        default=400,
        explanation=(
            "Steps with zero memory influence (pure transformer). Allows base model to "
            "converge before memory activates. Default: 400."
        ),
        short_help="Memory warmup steps",
        group="memory",
    ),
    ParamInfo(
        name="--memory-rampup-steps",
        attr="memory_rampup_steps",
        type="int",
        default=400,
        explanation="Steps to linearly ramp memory influence 0 -> 1 after warmup.",
        short_help="Memory rampup steps",
        group="memory",
    ),
    ParamInfo(
        name="--memory-loss-weight",
        attr="memory_loss_weight",
        type="float",
        default=0.1,
        explanation="Scale factor for memory_loss in total loss. 0.1 prevents outer-loop destabilization.",
        short_help="Memory loss weight",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--memory-alpha-min",
        attr="memory_alpha_min",
        type="float",
        default=0.001,
        explanation="Minimum forgetting rate for surprise-modulated forgetting.",
        short_help="Min forgetting rate",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--memory-alpha-max",
        attr="memory_alpha_max",
        type="float",
        default=0.03,
        explanation="Maximum forgetting rate. Used during high surprise (e.g., stage graduation).",
        short_help="Max forgetting rate",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--memory-surprise-scale",
        attr="memory_surprise_scale",
        type="float",
        default=3.0,
        explanation="Sensitivity to surprise for forgetting rate adjustment.",
        short_help="Surprise sensitivity",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--memory-eta-fixed",
        attr="memory_eta_fixed",
        type="float",
        default=0.95,
        explanation="Fixed momentum decay rate for neural memory.",
        short_help="Momentum decay rate",
        group="memory",
        advanced=True,
    ),
    ParamInfo(
        name="--memory-gate-max",
        attr="memory_gate_max",
        type="float",
        default=0.3,
        explanation=(
            "Maximum gate value for memory output. Prevents co-adaptation instability "
            "where W_Q norm growth opens gate unboundedly. 0.3 proven stable 143k+ steps."
        ),
        short_help="Max memory gate value",
        group="memory",
    ),
    # === OPTIMIZERS (EXPERIMENTAL) ===
    ParamInfo(
        name="--use-deep-nested-optimizer",
        attr="use_deep_nested_optimizer",
        type="flag",
        default=False,
        explanation="Use DeepNestedOptimizer instead of AdamW. Experimental meta-learning optimizer.",
        short_help="DeepNested optimizer",
        group="optimizer",
        advanced=True,
    ),
    ParamInfo(
        name="--use-cms",
        attr="use_cms",
        type="flag",
        default=False,
        explanation="Enable Continuum Memory System (requires --use-deep-nested-optimizer).",
        short_help="Continuum Memory System",
        group="optimizer",
        advanced=True,
    ),
    ParamInfo(
        name="--meta-update-freq",
        attr="meta_update_freq",
        type="int",
        default=100,
        explanation="Meta-parameter update frequency for DeepNestedOptimizer.",
        short_help="Meta update frequency",
        group="optimizer",
        advanced=True,
    ),
    ParamInfo(
        name="--no-accuracy-signal",
        attr="no_accuracy_signal",
        type="flag",
        default=False,
        explanation="Disable AIME accuracy signal to nested optimizer.",
        short_help="Disable accuracy signal",
        group="optimizer",
        advanced=True,
    ),
    ParamInfo(
        name="--spectral-analysis",
        attr="spectral_analysis",
        type="flag",
        default=False,
        explanation="Enable Hessian spectral analysis. Expensive (eigenvalue computation every 10 steps).",
        short_help="Hessian spectral analysis",
        group="optimizer",
        advanced=True,
    ),
    ParamInfo(
        name="--snell-optimizer-v1",
        attr="snell_optimizer_v1",
        type="flag",
        default=False,
        explanation="SnellOptimizer v1 (Snell's law dynamics). Experimental.",
        short_help="Snell optimizer v1",
        group="optimizer",
        advanced=True,
    ),
    ParamInfo(
        name="--snell-optimizer-v11",
        attr="snell_optimizer_v11",
        type="flag",
        default=False,
        explanation="SnellOptimizer v1.1 (fixed physics, transition detection). Preferred over v1.",
        short_help="Snell optimizer v1.1",
        group="optimizer",
        advanced=True,
    ),
    ParamInfo(
        name="--trust-optimizer",
        attr="trust_optimizer",
        type="flag",
        default=False,
        explanation="TrustOptimizer v1.2 (per-parameter LR based on gradient direction stability).",
        short_help="Trust optimizer",
        group="optimizer",
        advanced=True,
    ),
    ParamInfo(
        name="--weight-watcher",
        attr="weight_watcher",
        type="int",
        default=0,
        explanation="GPU weight spectral analysis. N = layers to track (0 = disabled).",
        short_help="Weight spectral analysis",
        group="optimizer",
        advanced=True,
    ),
    # === DEBUG ===
    ParamInfo(
        name="--test-mode",
        attr="test_mode",
        type="flag",
        default=False,
        explanation="Test mode with a small model. Fastest way to verify code changes.",
        short_help="Small model test mode",
        group="debug",
    ),
    ParamInfo(
        name="--dummy-data",
        attr="dummy_data",
        type="flag",
        default=False,
        explanation="Use random dummy data instead of curriculum. For debugging only.",
        short_help="Random dummy data",
        group="debug",
    ),
]

# Build lookup index
PARAM_BY_NAME: dict[str, ParamInfo] = {p.name: p for p in PARAMS}
PARAM_BY_ATTR: dict[str, ParamInfo] = {}
for p in PARAMS:
    if p.attr not in PARAM_BY_ATTR:
        PARAM_BY_ATTR[p.attr] = p

PARAM_GROUPS: dict[str, list[ParamInfo]] = {}
for p in PARAMS:
    PARAM_GROUPS.setdefault(p.group, []).append(p)


# ---------------------------------------------------------------------------
# Conflict Registry
# ---------------------------------------------------------------------------

CONFLICTS: list[Conflict] = [
    ConflictRule(
        id="memory_with_blueberry",
        description="Blueberry model does not support neural memory.",
        severity="error",
        resolution="Either switch to --model titanmac or add --no-neural-memory.",
        condition=lambda s: s.get("model") == "blueberry" and s.get("use_neural_memory", True),
    ),
    ConflictRule(
        id="flash_attn_5090",
        description="Flash Attention package does NOT support RTX 5090. cuDNN SDPA will be used instead.",
        severity="info",
        resolution="No action needed. cuDNN 9 provides comparable performance.",
        condition=lambda s: s.get("gpu_type") == "5090",
    ),
    ConflictRule(
        id="theta_lr_high",
        description=(
            "memory-theta-lr >= 0.01 causes cascade collapse from loss spikes. "
            "A single spike can cascade: 0.0003 -> 39.48 in 30 steps."
        ),
        severity="warning",
        resolution="Use --memory-theta-lr 0.001 (the proven default).",
        condition=lambda s: s.get("use_neural_memory", True) and (s.get("memory_theta_lr", 0.001) >= 0.01),
    ),
    ConflictRule(
        id="fr_seq_without_prof_forcing",
        description="--fr-seq-len is ignored without professor forcing.",
        severity="info",
        resolution="Remove --fr-seq-len or enable professor forcing.",
        condition=lambda s: s.get("no_professor_forcing", False) and s.get("fr_seq_len") is not None,
    ),
    ConflictRule(
        id="no_amp_oom_risk",
        description="Disabling AMP uses full fp32 precision, roughly doubling VRAM usage.",
        severity="warning",
        resolution="Reduce --batch-size or enable --use-amp.",
        condition=lambda s: s.get("no_amp", False),
    ),
    ConflictRule(
        id="cms_without_deep_nested",
        description="--use-cms requires --use-deep-nested-optimizer.",
        severity="error",
        resolution="Add --use-deep-nested-optimizer.",
        condition=lambda s: s.get("use_cms", False) and not s.get("use_deep_nested_optimizer", False),
    ),
    ConflictRule(
        id="snell_v1_and_v11",
        description="Cannot use both --snell-optimizer-v1 and --snell-optimizer-v11.",
        severity="error",
        resolution="Choose one: --snell-optimizer-v11 is preferred.",
        condition=lambda s: s.get("snell_optimizer_v1", False) and s.get("snell_optimizer_v11", False),
    ),
    ConflictRule(
        id="graduation_without_grok",
        description=(
            "Graduation is enabled but grok threshold/window determine WHEN it happens. "
            "Default grok_threshold=0.003 may be too lenient for real mastery."
        ),
        severity="info",
        resolution="Consider --grok-threshold 0.00001 for tighter convergence.",
        condition=lambda s: not s.get("no_graduation", False) and s.get("grok_threshold", 0.003) >= 0.003,
    ),
    ConflictRule(
        id="memory_gate_high",
        description="memory-gate-max > 0.5 risks co-adaptation instability (gate opens unboundedly).",
        severity="warning",
        resolution="Use --memory-gate-max 0.3 (proven stable).",
        condition=lambda s: s.get("use_neural_memory", True) and (s.get("memory_gate_max", 0.3) > 0.5),
    ),
]


class ParameterKnowledge:
    """Central repository of parameter knowledge."""

    def __init__(self):
        self.params = PARAMS
        self.param_by_name = PARAM_BY_NAME
        self.param_by_attr = PARAM_BY_ATTR
        self.param_groups = PARAM_GROUPS
        self.conflicts = CONFLICTS

    def get_params_for_group(self, group: str, include_advanced: bool = False) -> list[ParamInfo]:
        """Get parameters for a group, optionally filtering advanced ones."""
        params = self.param_groups.get(group, [])
        if not include_advanced:
            params = [p for p in params if not p.advanced]
        return params

    def check_conflicts(self, state: dict[str, Any]) -> list[Conflict]:
        """Check all conflicts against current state."""
        triggered = []
        for conflict in self.conflicts:
            if conflict.check(state):
                triggered.append(conflict)
        return triggered

    def get_groups(self) -> list[str]:
        """Return all parameter groups in display order."""
        order = [
            "core", "training", "curriculum", "memory", "loss",
            "eval", "prof_forcing", "checkpointing", "perf",
            "optimizer", "debug",
        ]
        return [g for g in order if g in self.param_groups]

    def get_group_label(self, group: str) -> str:
        """Human-readable label for a parameter group."""
        labels = {
            "core": "Model & Config",
            "training": "Training Hyperparameters",
            "curriculum": "Curriculum & Stages",
            "memory": "Neural Memory (Titans)",
            "loss": "Loss Configuration",
            "eval": "Evaluation & Logging",
            "prof_forcing": "Professor Forcing",
            "checkpointing": "Checkpointing",
            "perf": "Performance",
            "optimizer": "Experimental Optimizers",
            "debug": "Debug",
        }
        return labels.get(group, group.title())
