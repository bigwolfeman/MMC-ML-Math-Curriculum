#!/usr/bin/env python3
"""
Olympiad-AI Training Script
============================

Main entry point for training the Olympiad-AI curriculum model.

Usage:
    # Production Hydra config (Stage 1 is the first special-case StageSpec)
    python train_olympiad.py --hydra

    # Legacy experiment CLI
    python train_olympiad.py --config configs/olympiad_120m.yaml
    python train_olympiad.py --config configs/olympiad_120m.yaml --wandb-project olympiad-ai

Features:
    - Teacher forcing on a curriculum of certified math problems
    - Curriculum learning with 70-30-0 mixing (70-20-10 with --preview)
    - Progressive vocabulary masking
    - WandB experiment tracking
    - Mixed precision training (AMP)
    - Gradient checkpointing for memory efficiency
    - Graceful shutdown with checkpoint saving

Examples:
    # Full declarative Stage 1 -> Olympiad training
    python train_olympiad.py --hydra

    # Legacy YAML training
    python train_olympiad.py --config configs/olympiad_120m.yaml

    # Resume from checkpoint
    python train_olympiad.py --config configs/olympiad_120m.yaml --resume checkpoints/step_10000.pt

"""

import argparse
from dataclasses import fields as dataclass_fields
import json
import logging
import math
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import time
import gc
import threading
import warnings
import yaml
from datetime import datetime
from pathlib import Path
from typing import Any, Container, Dict, List, Optional, Sequence, Tuple

from tqdm import tqdm

import torch
import torch.nn as nn
from torch.optim.lr_scheduler import LambdaLR
from torch.utils.data import DataLoader

# =============================================================================
# cuDNN 9 Flash Attention for RTX 5090 (sm120)
# =============================================================================
# PyTorch 2.6+ with CUDA 12.8+ can use cuDNN 9's flash attention kernel
# This provides ~200 TFLOPS on 5090 without needing flash-attn package
def setup_cudnn_flash_attention():
    """Enable cuDNN 9 SDPA for RTX 5090/Blackwell GPUs."""
    # Check if we're on a compatible setup
    if not torch.cuda.is_available():
        return False

    # Set environment variables (also set these in shell for full effect)
    os.environ.setdefault("TORCH_CUDNN_SDPA_ENABLED", "1")
    os.environ.setdefault("TORCH_CUDNN_V8_API_DISABLED", "1")

    # Enable cuDNN benchmark for optimal kernel selection
    torch.backends.cudnn.benchmark = True
    torch.backends.cudnn.enabled = True

    # Enable TF32 for faster matmuls on Ampere+
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True

    # Check SDPA backends
    try:
        flash_enabled = torch.backends.cuda.flash_sdp_enabled()
        cudnn_enabled = torch.backends.cuda.cudnn_sdp_enabled()
        mem_efficient = torch.backends.cuda.mem_efficient_sdp_enabled()
        return flash_enabled or cudnn_enabled or mem_efficient
    except AttributeError:
        return False

# Initialize cuDNN flash attention early
_CUDNN_FLASH_AVAILABLE = setup_cudnn_flash_attention()

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from olympiad_data.training import (
    TeacherForcingConfig,
    TeacherForcingTrainer,
    TrainingBatch,
    TokenWeighter,
    print_model_summary,
    init_wandb,
    log_step_metrics,
    finish_wandb,
)
from olympiad_data.training.grading import (
    extract_answer_from_boxed,
    extract_answer_from_tags,
    extract_answer_from_minimal_format,
    compute_aime_accuracy,
    normalize_answer,
    compute_correctness,
)
from olympiad_data.training.checkpoint_io import prune_periodic_checkpoints
from olympiad_data.training.tool_eval import (
    PARSE_FAIL_CODES,
    ToolEvalConfig,
    LeanChecker,
    heldout_tool_eval_set,
    score_tool_generations,
    tool_eval_metrics,
)
from olympiad_data.training.vram_probe import VramProbe
from olympiad_data.runs import (
    load_run_config,
    add_run_arguments,
    CompletionTracker,
    CompletionCriteria,
    RunConfig,
    tracker_for_criteria,
)
from olympiad_data.runs.outcomes import record_stage_outcome
from olympiad_data.training.heldout import heldout_token_nll

def configure_model_runtime_environment(config: Dict[str, Any]) -> None:
    """Apply import-time model runtime switches from the resolved config.

    MORPH's fused-Triton paths (esp. window attention) read DISABLE_FUSED_KERNELS
    at IMPORT time and cache it in module globals, so it must be correct before the
    morph package is first imported (which happens on `from models import ...`).

    The custom window kernel is the fast path but breaks torch.compile, so the rule
    is: run fused kernels only when NOT compiling. When a morph_seed config sets
    `use_kernels: true` + `compile_mode: "off"`, enable them here so the plain launch
    command needs no env var. An explicit DISABLE_FUSED_KERNELS in the environment
    always wins. Measured (5090, 42.7M d512 seed, curriculum): kernels+eager ~12.3
    step/s vs eager-reference ~4.3 vs max-autotune ~1.7 (recompile thrash).
    """
    if str(config.get("model", "")) != "morph_seed":
        return
    if "models" in sys.modules or "models.morph_seed.morph_seed_wrapper" in sys.modules:
        raise RuntimeError(
            "MORPH runtime environment must be configured before importing the "
            "model registry; import-time fused-kernel state is already frozen"
        )
    if "DISABLE_FUSED_KERNELS" in os.environ:
        print(
            "[*] morph_seed: honoring explicit DISABLE_FUSED_KERNELS="
            f"{os.environ['DISABLE_FUSED_KERNELS']}"
        )
        return
    use_kernels = _config_bool(config, "use_kernels", default=False)
    compile_mode = str(config.get("compile_mode", "max-autotune"))
    if use_kernels and compile_mode == "off":
        os.environ["DISABLE_FUSED_KERNELS"] = "0"  # let the fused window kernel run
        print("[*] morph_seed: use_kernels + compile off -> DISABLE_FUSED_KERNELS=0 "
              "(fused kernels ON, no torch.compile)")
    else:
        os.environ["DISABLE_FUSED_KERNELS"] = "1"
        print(
            "[*] morph_seed: fused kernels disabled before model import "
            f"(use_kernels={use_kernels}, compile_mode={compile_mode})"
        )


def _logged_model_shape(model: nn.Module, config: dict, args: Any) -> dict:
    """The shape of the model that was built, for the run config.

    An HF model's shape is its checkpoint's config: the registry drops the
    generic ``d_model``/``n_layers``/``n_heads`` arguments for it, and logging
    them recorded 768/12/12 for SmolLM2-135M, whose shape is 576/30/9 (Spec 03
    S3-TR). Every other family is built from the config values, with the
    constructor constants passed at the create call (``block_size=64``,
    ``causal``, ``attention_dropout=0.0``).
    """
    hf_model = getattr(model, "hf_model", None)
    if hf_model is not None:
        c = hf_model.config
        return {
            "d_model": int(c.hidden_size),
            "n_layers": int(c.num_hidden_layers),
            "n_heads": int(c.num_attention_heads),
            "n_kv_heads": int(getattr(c, "num_key_value_heads", c.num_attention_heads)),
            "d_ff": int(c.intermediate_size),
            "max_position_embeddings": int(c.max_position_embeddings),
            "hf_model_id": getattr(model.config, "hf_model_id", None),
            "hf_revision": getattr(model.config, "hf_revision", None),
        }
    return {
        "d_model": config.get("d_model", args.d_model),
        "n_layers": config.get("n_layers", args.n_layers),
        "n_heads": config.get("n_heads", args.n_heads),
        "model_causal": True,
        "model_block_size": 64,
        "model_attention_dropout": 0.0,
    }


def get_model_registry():
    """Import the model registry only after runtime environment resolution."""
    from models import ModelRegistry

    return ModelRegistry

# morph_seed structural MorphSeedConfig fields that are otherwise factory-only
# defaults (depth n_prelude/n_coda/n_core, channel_dims, quant regime, kernels).
# Forwarded to the factory at BOTH model-creation sites (initial build + the
# post-CompactTokenizer vocab-resize rebuild) so e.g. depth is YAML-controllable.
# Gated to model_type=="morph_seed"; other factories absorb **kwargs. (2026-07-02)
def _morph_seed_struct_kwargs(model_type, config):
    """Validate and forward every declared MorphSeedConfig field exactly once."""
    if model_type != "morph_seed":
        return {}
    from models.morph_seed.morph_seed_config import MorphSeedConfig

    config_fields = {field.name for field in dataclass_fields(MorphSeedConfig)}
    generic_fields = {
        "name",
        "n_layers",
        "tie_weights",
    }
    declared_model_fields = list(config.get("_declared_model_fields", ()))
    unknown = sorted(set(declared_model_fields) - config_fields - generic_fields)
    if unknown:
        raise ValueError(
            "Hydra model config contains fields ignored by MorphSeedConfig: "
            f"{unknown}"
        )

    n_layers = config.get("n_layers")
    if n_layers is not None:
        structural_depth = sum(
            int(config.get(name, getattr(MorphSeedConfig, name)))
            for name in ("n_prelude", "n_core", "n_coda")
        )
        if int(n_layers) != structural_depth:
            raise ValueError(
                f"model.n_layers={n_layers} disagrees with "
                f"n_prelude+n_core+n_coda={structural_depth}"
            )

    passed_explicitly = {
        "vocab_size",
        "d_model",
        "d_ff",
        "n_heads",
        "max_seq_len",
        "window_size",
        "dropout",
    }
    return {
        key: config[key]
        for key in declared_model_fields
        if key in config_fields - passed_explicitly and key in config
    }


# hf_causal_lm factory fields (models/hf_causal_lm/wrapper.py). The model block
# of a pretrained model declares only these plus `name`, `vocab_size` and
# `identity_gate_report`: a from-scratch field such as d_model would be logged
# but has no effect on a model whose shape comes from its config.json.
HF_CAUSAL_LM_FIELDS = ("hf_model_id", "hf_revision", "new_row_scale", "attn_implementation")


def _hf_causal_lm_kwargs(model_type, config):
    """Validate and forward the hf_causal_lm fields (empty for other families)."""
    if model_type != "hf_causal_lm":
        return {}
    declared = set(config.get("_declared_model_fields", ()))
    unknown = sorted(declared - {"name", "vocab_size", "identity_gate_report", *HF_CAUSAL_LM_FIELDS})
    if unknown:
        raise ValueError(
            f"Hydra model config for hf_causal_lm declares fields the pretrained model does not use: {unknown}"
        )
    if not config.get("hf_model_id"):
        raise ValueError("model hf_causal_lm needs hf_model_id (a hub id in the local cache, or a directory)")
    return {key: config[key] for key in HF_CAUSAL_LM_FIELDS if config.get(key) is not None}


def _model_family_kwargs(model_type, config):
    """The family-specific factory kwargs: morph_seed structure or hf_causal_lm source."""
    return {**_morph_seed_struct_kwargs(model_type, config), **_hf_causal_lm_kwargs(model_type, config)}


# Curriculum data imports (real math problems)
from olympiad_data.datasets.batching import DynamicBatchingConfig, round_up
from olympiad_data.datasets.tool_variants import ToolRecordPool, ToolVariantConfig
from olympiad_data.datasets import (
    ShardManager,
    ShardConfig,
    CurriculumSampler,
    SamplerConfig,
    SamplerBatch,
    MaskedTokenizer,
    get_tier_for_stage,
    AsyncCurriculumLoader,
    PrefetchedBatch,
)
from olympiad_data.curriculum.stages import STAGE_CONFIGS, SUBSTAGE_CONFIGS, get_stage_config, LEGACY_STAGE_MAP
from olympiad_data.curriculum.state import (
    CurriculumState as TrainingCurriculumState,
    StageId,
)
from olympiad_data.curriculum.metrics import GROK_WINDOW_SIZE, GROK_LOSS_THRESHOLD, StageMetrics
from olympiad_data.language import WordSpinner, PHRASE_BANKS, create_spinner
from olympiad_data.core.formatter import ProblemFormatter
from olympiad_data.core.record_format import RecordFormatConfig, record_token_manifest


# =============================================================================
# Training Progress Display
# =============================================================================
def configure_training_console_logging() -> None:
    """Keep routine dataset lifecycle logs out of the live progress display."""
    logging.getLogger("olympiad_data.datasets").setLevel(logging.WARNING)


def _curriculum_parent_stage(stage: Any) -> Optional[int]:
    """Extract the integer curriculum parent from a stage or bundle ID."""
    text = str(stage)
    match = re.match(r"^(?:bundle\.)?(\d+)(?:\.|$)", text)
    return int(match.group(1)) if match else None


def format_curriculum_route(
    current_stage: Any,
    stage_sequence: Sequence[Any],
    *,
    width: int = 120,
) -> str:
    """Render the current substage route through the next parent-stage boundary."""
    stages = [str(stage) for stage in stage_sequence]
    current = str(current_stage)
    width = max(40, int(width))
    if current not in stages:
        return f"Curriculum route: [{current}]"

    current_index = stages.index(current)
    parent = _curriculum_parent_stage(current)
    if parent is None:
        group_start = current_index
        group_end = current_index + 1
    else:
        group_start = current_index
        while (
            group_start > 0
            and _curriculum_parent_stage(stages[group_start - 1]) == parent
        ):
            group_start -= 1
        group_end = current_index + 1
        while (
            group_end < len(stages)
            and _curriculum_parent_stage(stages[group_end]) == parent
        ):
            group_end += 1

    group = stages[group_start:group_end]
    position = current_index - group_start
    destination_stage = stages[group_end] if group_end < len(stages) else None
    destination_parent = _curriculum_parent_stage(destination_stage)
    if destination_parent is not None and destination_parent != parent:
        destination = f"Stage {destination_parent}"
    elif destination_stage is not None:
        destination = destination_stage
    else:
        destination = "finish"

    remaining = group[position + 1 :]
    if width < 70:
        destination_short = (
            f"S{destination_parent}" if destination_parent is not None else destination
        )
        current_short = current if len(current) <= 12 else f"S{parent or '?'}"
        last_stage = remaining[-1] if remaining else current
        last_short = last_stage if len(last_stage) <= 12 else f"S{parent or '?'}"
        tail = (
            f" ... {last_short} => {destination_short}"
            if remaining
            else f" => {destination_short}"
        )
        labels = f" {position + 1}/{len(group)} [{current_short}]" + tail
        bar_width = max(4, min(12, width - len(labels) - 2))
        current_cell = min(
            bar_width - 1,
            (position * bar_width) // max(1, len(group)),
        )
        bar = "#" * current_cell + ">" + "-" * (bar_width - current_cell - 1)
        return (f"[{bar}]" + labels)[:width]

    # The bar is deliberately bounded so stage 2's 52 substages do not crowd
    # the route labels off a normal terminal. It represents exact fractional
    # progress even when there is not one cell per substage.
    bar_width = min(32, max(8, width // 4), max(8, len(group)))
    current_cell = min(bar_width - 1, (position * bar_width) // max(1, len(group)))
    bar = "#" * current_cell + ">" + "-" * (bar_width - current_cell - 1)
    prefix = f"To {destination} [{bar}] {position + 1}/{len(group)} "

    route_start = f"[{current}]"
    route_end = f" -> {destination}"
    if not remaining:
        line = prefix + route_start + route_end
        return line[:width]

    # Keep the immediate future readable. If every remaining ID cannot fit,
    # preserve both the near-term substages and the final gate before the next
    # integer stage instead of allowing the terminal to wrap to a third line.
    full_middle = "".join(f" -> {stage}" for stage in remaining)
    full_line = prefix + route_start + full_middle + route_end
    if len(full_line) <= width:
        return full_line

    last_stage = remaining[-1]
    compact_end = f" -> ... -> {last_stage}{route_end}"
    line = prefix + route_start
    for stage in remaining[:-1]:
        candidate = line + f" -> {stage}" + compact_end
        if len(candidate) > width:
            break
        line += f" -> {stage}"
    line += compact_end
    return line[:width]


class TrainingProgressBar:
    """
    Manages training progress display with tqdm for TTY or traditional logging for files.

    Features:
    - Two updating terminal rows: curriculum route above the training bar
    - Falls back to periodic line prints when stdout is redirected to file
    - Tracks and displays last eval results persistently
    - Allows debug output (GRADING DEBUG, etc.) to print normally
    """

    def __init__(
        self,
        total_steps: int,
        start_step: int = 0,
        log_every: int = 10,
        disable: bool = False,
        stage_sequence: Optional[Sequence[Any]] = None,
    ):
        """
        Initialize the progress bar.

        Args:
            total_steps: Maximum training steps
            start_step: Starting step (for resume)
            log_every: How often to update display
            disable: If True, use traditional line printing even on TTY
            stage_sequence: Exact ordered run stages for the curriculum route
        """
        self.total_steps = total_steps
        self.start_step = start_step
        self.log_every = log_every
        self.disable = disable
        self.stage_sequence = tuple(str(stage) for stage in (stage_sequence or ()))
        self.last_route_stage = None

        # Check if we're outputting to a terminal
        self.is_tty = sys.stdout.isatty() and not disable

        # Last eval results (persisted across updates)
        self.last_eval_step = None
        self.last_eval_loss = None
        self.last_eval_acc = None
        self.last_eval_answerable = None

        # Progress bar (only created for TTY)
        self.pbar = None
        self.route_pbar = None
        if self.is_tty:
            self._create_pbar()

    def _create_pbar(self):
        """Create the curriculum route row and training progress row."""
        if self.stage_sequence:
            self.route_pbar = tqdm(
                total=0,
                desc="Curriculum route",
                bar_format="{desc}",
                position=0,
                dynamic_ncols=True,
                leave=True,
            )
        self.pbar = tqdm(
            total=self.total_steps,
            initial=self.start_step,
            desc="Training",
            unit="step",
            dynamic_ncols=True,
            bar_format="{desc} | {bar} | {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]",
            position=1 if self.route_pbar is not None else 0,
            leave=True,
        )

    def _update_curriculum_route(self, stage: Any) -> None:
        """Update the upper route row only when the active stage changes."""
        if stage is None or not self.stage_sequence:
            return
        stage_text = str(stage)
        if stage_text == self.last_route_stage:
            return
        self.last_route_stage = stage_text
        width = shutil.get_terminal_size(fallback=(120, 24)).columns
        route = format_curriculum_route(stage_text, self.stage_sequence, width=width)
        if self.is_tty and self.route_pbar is not None:
            self.route_pbar.set_description_str(route, refresh=True)
        elif not self.is_tty:
            print(route)

    def update(
        self,
        step: int,
        metrics: Dict[str, Any],
        current_lr: float,
        stage: Optional[Any] = None,
        forcing_mode: str = "teacher",
    ):
        """
        Update the progress display with current training state.

        Args:
            step: Current training step
            metrics: Dict with loss_gen, loss_nll, samples_per_sec, etc.
            current_lr: Current learning rate
            stage: Current curriculum stage (int or str)
            forcing_mode: Current forcing mode (always "teacher")
        """
        # Build description string
        loss_gen = metrics.get('loss_gen', 0.0)
        loss_nll = metrics.get('loss_nll', 0.0)
        samples_per_sec = metrics.get('samples_per_sec', 0.0)

        # Stage info
        stage_str = f"S{stage}" if stage is not None else ""

        # Build compact description
        desc_parts = [
            f"Stage {stage}" if stage is not None else "Training",
        ]

        # Build postfix dict for tqdm
        postfix = {
            "Loss": f"{loss_gen:.4f}",
            "NLL": f"{loss_nll:.4f}",
            "LR": f"{current_lr:.2e}",
            "samp/s": f"{samples_per_sec:.0f}",
        }

        # Add focal/margin if available
        if "weight/focal_ce" in metrics:
            focal = float(metrics.get("weight/focal_ce", 0))
            margin = float(metrics.get("weight/margin_loss", 0))
            postfix["Focal"] = f"{focal:.4f}"
            postfix["Margin"] = f"{margin:.4f}"

        if self.is_tty and self.pbar is not None:
            # TTY mode: update progress bar in place
            self._update_curriculum_route(stage)
            self.pbar.n = step
            self.pbar.set_description(" | ".join(desc_parts))
            self.pbar.set_postfix(postfix, refresh=False)

            # Build the eval line if we have results
            if self.last_eval_step is not None:
                eval_line = f"Last Eval: step {self.last_eval_step}"
                if self.last_eval_loss is not None:
                    eval_line += f" | loss={self.last_eval_loss:.4f}"
                if self.last_eval_acc is not None:
                    eval_line += f" | acc={self.last_eval_acc:.3f}"
                if self.last_eval_answerable is not None:
                    eval_line += f" | ans={self.last_eval_answerable:.1%}"
                # Write eval line below progress bar
                self.pbar.set_postfix_str(
                    self.pbar.postfix + f" | {eval_line}" if self.pbar.postfix else eval_line,
                    refresh=False
                )

            self.pbar.refresh()
        else:
            # Non-TTY mode: traditional line printing
            self._update_curriculum_route(stage)
            # Build weight info string if available
            weight_info = ""
            if "weight/answer_tokens" in metrics:
                ans_tokens = int(metrics.get("weight/answer_tokens", 0))
                ans_pct = float(metrics.get("weight/answer_pct", 0))
                loss_weighted = float(metrics.get("weight/loss_weighted", 0))
                loss_unweighted = float(metrics.get("weight/loss_unweighted", 0))
                weight_info = f" | Ans: {ans_tokens}tok ({ans_pct:.1f}%) W={loss_weighted:.4f} U={loss_unweighted:.4f}"

            if "weight/focal_ce" in metrics:
                focal_ce = float(metrics.get("weight/focal_ce", 0))
                margin_loss = float(metrics.get("weight/margin_loss", 0))
                weight_info += f" | Focal={focal_ce:.4f} Margin={margin_loss:.4f}"

            curriculum_info = f" | Stage: {stage}" if stage is not None else ""

            print(
                f"Step {step:6d} | "
                f"Loss: {metrics['loss_gen']:.4f} (NLL: {metrics['loss_nll']:.4f}) | "
                f"LR: {current_lr:.2e} | "
                f"Mode: {forcing_mode} | "
                f"{samples_per_sec:.1f} samples/s{curriculum_info}{weight_info}"
            )

    def set_eval_results(
        self,
        step: int,
        loss: Optional[float] = None,
        accuracy: Optional[float] = None,
        answerable: Optional[float] = None,
    ):
        """
        Store eval results to display persistently.

        Args:
            step: Step at which eval was performed
            loss: Evaluation loss
            accuracy: AIME accuracy (0-1)
            answerable: Answerable rate (0-1)
        """
        self.last_eval_step = step
        self.last_eval_loss = loss
        self.last_eval_acc = accuracy
        self.last_eval_answerable = answerable

    def write(self, message: str):
        """
        Write a message that should appear in full (debug output, etc.).

        This pauses the progress bar, prints the message, and resumes.
        """
        if self.is_tty and self.pbar is not None:
            # Clear the progress bar line, print message, redraw bar
            self.pbar.write(message)
        else:
            print(message)

    def close(self):
        """Close the progress bar."""
        if self.pbar is not None:
            self.pbar.close()
        if self.route_pbar is not None:
            self.route_pbar.close()


def parse_bool(value: Any) -> bool:
    """Parse CLI booleans while supporting '--flag true' style arguments."""
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"1", "true", "t", "yes", "y", "on"}:
        return True
    if text in {"0", "false", "f", "no", "n", "off"}:
        return False
    raise argparse.ArgumentTypeError(f"expected boolean value, got {value!r}")


def parse_stage_id(stage_str: str) -> StageId:
    """
    Parse a stage ID string into the appropriate type.

    Args:
        stage_str: Stage as string (e.g., "1", "2a", "2v", "2.10", "2.10.3", "2.16.1", "overfit-2a")

    Returns:
        int if pure number (1, 3, 4), str if sub-stage ("2.10", "2.10.3", "2.16.1", "overfit-2a")
    """
    if stage_str.isdigit():
        return int(stage_str)
    if stage_str.startswith("bundle."):
        return stage_str
    # Check if it's a decimal substage format (e.g., "2.10", "2.10.3", "2.16.1")
    if '.' in stage_str:
        parts = stage_str.split('.')
        # Validate all parts are numeric
        if all(p.isdigit() for p in parts) and len(parts) in (2, 3):
            return stage_str  # Return as string for decimal substages
    # Check if it's a valid sub-stage (including custom ones like "overfit-2a")
    if stage_str in SUBSTAGE_CONFIGS:
        return stage_str
    # Check if it's a letter-based stage ID (e.g., "2v" -> "2.22")
    if stage_str in LEGACY_STAGE_MAP:
        return LEGACY_STAGE_MAP[stage_str]
    # Try to parse as int anyway (handles edge cases)
    try:
        return int(stage_str)
    except ValueError:
        # List valid sub-stages for helpful error message
        valid_substages = sorted(SUBSTAGE_CONFIGS.keys())[:5]
        valid_letters = sorted(LEGACY_STAGE_MAP.keys())[:5]
        raise ValueError(
            f"Invalid stage format: {stage_str}. "
            f"Expected int (1-18), decimal sub-stage (2.10, 2.10.3, 2.16.1), "
            f"letter sub-stage ({', '.join(valid_substages)}...), "
            f"or letter ID ({', '.join(valid_letters)}...)"
        )


def stage_to_numeric(stage: StageId) -> float:
    """
    Convert stage to numeric value for comparisons.

    Supports multiple formats:
    - Integer stages: 3 -> 3.0
    - Letter substages: "2a" -> 2.01, "2za" -> 2.27
    - Decimal substages: "2.10" -> 2.10, "2.10.3" -> 2.1003

    Ordering examples:
    - 2a < 2b < ... < 2z < 2za < 3
    - 2.1 < 2.10 < 2.10.1 < 2.10.2 < 2.10.3 < 2.11 < 2.12 < 3

    Args:
        stage: Stage identifier (int like 3, str like "2a", "2.10", "2.10.3")

    Returns:
        Numeric value for comparison
    """
    if isinstance(stage, int):
        return float(stage)
    if isinstance(stage, str):
        if stage.startswith("bundle."):
            for part in stage.split(".")[1:]:
                if part.isdigit():
                    return float(int(part))

        # Try decimal notation first: "2.10", "2.10.3", "2.11.2", etc.
        if '.' in stage:
            parts = stage.split('.')
            if len(parts) == 2:
                # "2.10" -> 2 + 0.10 = 2.10
                try:
                    parent = int(parts[0])
                    substage = int(parts[1])
                    return parent + (substage * 0.01)
                except ValueError:
                    pass
            elif len(parts) == 3:
                # "2.10.3" -> 2 + 0.10 + 0.0003 = 2.1003
                # This ensures 2.10.1 < 2.10.2 < 2.10.3 < 2.11
                try:
                    parent = int(parts[0])
                    substage = int(parts[1])
                    subsubstage = int(parts[2])
                    return parent + (substage * 0.01) + (subsubstage * 0.0001)
                except ValueError:
                    pass

        # Check if it's a valid letter-based substage in config
        if stage in SUBSTAGE_CONFIGS:
            config = SUBSTAGE_CONFIGS[stage]
            parent = config.parent_stage
            # Extract letter suffix and convert to offset
            suffix = stage[len(str(parent)):]  # "2a" -> "a", "2za" -> "za"
            # Handle multi-character suffixes (z, za, zb, zc, etc.)
            if len(suffix) == 1:
                offset = ord(suffix) - ord('a') + 1  # a=1, b=2, ..., z=26
            elif len(suffix) == 2 and suffix[0] == 'z':
                # za=27, zb=28, zc=29, ..., zg=33
                offset = 26 + (ord(suffix[1]) - ord('a') + 1)
            else:
                offset = 1  # Fallback
            return parent + (offset * 0.01)  # "2a" = 2.01, "2za" = 2.27

        # Try parsing as int string (e.g., "3" -> 3.0)
        try:
            return float(int(stage))
        except ValueError:
            pass
    return 1.0  # Fallback


def resolve_effective_start_stage(
    config: Dict[str, Any],
    args: argparse.Namespace,
    run_config: Optional[RunConfig] = None,
) -> StageId:
    """Resolve start stage with CLI > run config > model config > legacy default."""
    cli_start_stage = parse_stage_id(args.start_stage)
    default_start = parse_stage_id(str(getattr(args, "cli_defaults", {}).get("start_stage", "1")))
    if cli_start_stage != default_start:
        return cli_start_stage

    if run_config is not None:
        return run_config.resume_from_stage or run_config.stage_ids[0]

    if "curriculum_start_stage" in config:
        return config["curriculum_start_stage"]

    return default_start


def resolve_resume_stage_redirect(
    redirect: Optional[str],
    restored_stage_id: str,
    scheduled_stage_ids: Container[str],
) -> Optional[str]:
    """Decide what an explicit start stage means on a RESUME.

    By the time this runs the checkpoint's ``curriculum_state`` has already been
    restored, so the checkpoint -- not the flag -- has set the stage. There are
    exactly three cases:

    * The checkpoint's stage was restructured away (a bundle split into warmup +
      per-substage stages, say) and the requested stage IS in the new schedule.
      Honour the redirect; that is what it exists for, and it keeps the weights.
    * The request matches where the checkpoint already is, or there is no
      request. Nothing to do.
    * Anything else -- a genuine backtrack request. **Refuse.**

    The third case used to fall through silently, and the flag did nothing: on
    2026-07-25 a run was asked to return to 32.8 and resumed at 37.5 without a
    word. Moving the stage here would not fix it either, because every
    completion tracker between the two is still satisfied and the graduation
    check is a pure state comparison -- the run would graduate one stage per
    step straight back to where it started. Rewinding the trackers as well is
    what ``scripts/rollback_curriculum_stage.py`` does, so point at it.

    Returns the stage to redirect to, or None to leave the restored stage alone.
    """
    if redirect is None or str(redirect) == restored_stage_id:
        return None
    if restored_stage_id not in scheduled_stage_ids:
        if str(redirect) in scheduled_stage_ids:
            return str(redirect)
        return None  # neither is in the schedule; the guard below reports it
    raise ValueError(
        f"cannot resume at {str(redirect)!r}: the checkpoint is at "
        f"{restored_stage_id!r} and its curriculum state has already been "
        f"restored. A start stage cannot move a resume on its own -- the "
        f"completion trackers for the stages in between are still satisfied "
        f"and would graduate again immediately. Roll the checkpoint back "
        f"first:\n"
        f"    ./.venv/bin/python scripts/rollback_curriculum_stage.py \\\n"
        f"        --checkpoint <ckpt> --to-stage {str(redirect)} \\\n"
        f"        --curriculum <curriculum.yaml> --apply\n"
        f"then resume from the rolled-back file and drop the start stage "
        f"override."
    )


def get_parent_stage_for_runtime(stage: StageId, run_config: Optional[RunConfig] = None) -> int:
    """Return the real parent stage number used for tier/mode decisions."""
    if isinstance(stage, int):
        return stage

    if isinstance(stage, str) and stage.startswith("bundle."):
        if run_config is None:
            raise ValueError(f"Bundle start stage {stage!r} requires a run config")
        member_stages = run_config.get_sample_stages(stage)
        if not member_stages:
            raise ValueError(f"Bundle stage {stage!r} has no sample_stages")
        return get_stage_config(member_stages[0]).parent_stage

    return get_stage_config(stage).parent_stage


def advance_curriculum_stage_for_run_config(
    curriculum_state: TrainingCurriculumState,
    run_config: RunConfig,
) -> Optional[StageId]:
    """Advance curriculum_state through run-config order, including bundles."""
    old_stage = curriculum_state.current_stage
    new_stage = run_config.get_next_stage(str(old_stage))
    curriculum_state.graduations.append((old_stage, curriculum_state.total_steps))

    if new_stage is None:
        return None

    curriculum_state.current_stage = new_stage
    if new_stage not in curriculum_state.stage_metrics:
        curriculum_state.stage_metrics[new_stage] = StageMetrics(
            stage=new_stage,
            window_size=curriculum_state.window_size,
            min_samples=curriculum_state.min_samples,
            eval_window_size=curriculum_state.eval_window_size,
            eval_aime_threshold=curriculum_state.eval_aime_threshold,
            eval_loss_threshold=curriculum_state.eval_loss_threshold,
            grok_loss_threshold=curriculum_state.grok_loss_threshold,
            grok_window_size=curriculum_state.grok_window_size,
        )
    return new_stage


def stage_reached_end(current: StageId, end: StageId) -> bool:
    """
    Check if current stage has reached or passed the end stage boundary.

    The end stage is exclusive - we stop BEFORE entering it. So if end_stage=4:
    - current=3 -> False (still in stage 3)
    - current="3i" -> False (still in stage 3 substages)
    - current=4 -> True (reached the boundary, should stop)
    - current="4a" -> True (would be starting stage 4)

    Args:
        current: Current stage identifier
        end: End stage boundary (exclusive)

    Returns:
        True if training should stop (current >= end)
    """
    return stage_to_numeric(current) >= stage_to_numeric(end)


def parse_args(argv: Optional[list[str]] = None):
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Train Olympiad-AI on the curriculum",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    # Config
    parser.add_argument(
        "--config",
        type=str,
        default="configs/olympiad_120m.yaml",
        help="Path to config YAML file",
    )

    # Model
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help=(
            "Registered model architecture to use. Required: no config file sets "
            "a model name, so a default here silently decides the architecture."
        ),
    )
    parser.add_argument(
        "--vocab-size",
        type=int,
        default=49169,
        help="Vocabulary size (StarCoder2 base + 17 special tokens)",
    )
    parser.add_argument(
        "--d-model",
        type=int,
        default=768,
        help="Model dimension",
    )
    parser.add_argument(
        "--n-layers",
        type=int,
        default=12,
        help="Number of transformer layers",
    )
    parser.add_argument(
        "--n-heads",
        type=int,
        default=12,
        help="Number of attention heads",
    )

    # Training
    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
        help="Batch size per GPU",
    )
    parser.add_argument(
        "--learning-rate",
        type=float,
        default=3e-4,
        help="Generator learning rate",
    )
    parser.add_argument(
        "--weight-decay",
        type=float,
        default=0.01,
        help="Weight decay for AdamW",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=1_000_000,
        help="Maximum training steps",
    )
    parser.add_argument(
        "--warmup-steps",
        type=int,
        default=1000,
        help="Learning rate warmup steps",
    )
    parser.add_argument(
        "--use-lr-scheduler",
        action="store_true",
        default=True,
        help="Use LR scheduler with warmup and cosine decay",
    )
    parser.add_argument(
        "--no-lr-scheduler",
        action="store_true",
        help="Disable LR scheduler",
    )
    parser.add_argument(
        "--min-lr-ratio",
        type=float,
        default=0.1,
        help="Minimum LR as fraction of base LR for cosine decay",
    )
    parser.add_argument(
        "--aime-magnitude",
        action="store_true",
        help="Use magnitude-based scoring instead of binary (measures how close answer is, not just right/wrong)",
    )
    parser.add_argument(
        "--seq-len",
        type=int,
        default=512,
        help="Sequence length for training",
    )
    parser.add_argument(
        "--max-seq-len",
        type=int,
        default=2048,
        help="Maximum sequence length model supports",
    )
    parser.add_argument(
        "--window-size",
        type=int,
        default=512,
        help="Attention window size",
    )

    # Checkpointing
    parser.add_argument(
        "--checkpoint-dir",
        type=str,
        default="checkpoints",
        help="Directory for checkpoints",
    )
    parser.add_argument(
        "--save-every",
        type=int,
        default=10000,
        help="Save checkpoint every N steps",
    )
    parser.add_argument(
        "--resume",
        type=str,
        default=None,
        help="Resume from checkpoint path",
    )
    parser.add_argument(
        "--nocheckpoint",
        action="store_true",
        help="Disable all automatic checkpointing. On Ctrl+C, prompts to save (default: no).",
    )

    # WandB
    parser.add_argument(
        "--wandb-project",
        type=str,
        default="olympiad-ai",
        help="WandB project name",
    )
    parser.add_argument(
        "--wandb-run-name",
        type=str,
        default=None,
        help="WandB run name (auto-generated if None)",
    )
    parser.add_argument(
        "--no-wandb",
        action="store_true",
        help="Disable WandB logging",
    )

    # Performance
    parser.add_argument(
        "--use-amp",
        action="store_true",
        default=True,
        help="Use automatic mixed precision",
    )
    parser.add_argument(
        "--no-amp",
        action="store_true",
        help="Disable automatic mixed precision",
    )
    parser.add_argument(
        "--gradient-checkpointing",
        action="store_true",
        default=True,
        help="Enable gradient checkpointing",
    )
    parser.add_argument(
        "--compile",
        action="store_true",
        help="Use torch.compile (PyTorch 2.0+)",
    )

    # Debug
    parser.add_argument(
        "--dummy-data",
        action="store_true",
        help="Use random dummy data instead of curriculum (for debugging)",
    )

    # Curriculum
    parser.add_argument(
        "--start-stage",
        type=str,
        default="1",
        help="Curriculum starting stage (e.g., 1, 2a, 2b, 3)",
    )
    parser.add_argument(
        "--end-stage",
        type=str,
        default=None,
        help="Stop training before this stage (e.g., --end-stage 4 stops after completing stage 3)",
    )
    parser.add_argument(
        "--difficulty",
        type=float,
        default=0.5,
        help="Deprecated compatibility flag; runtime generation difficulty is frozen to 1.0",
    )
    parser.add_argument(
        "--no-lookback",
        type=str,
        default=None,
        help="Comma-separated stages to exclude from lookback (e.g., '1,2a,2b')",
    )
    parser.add_argument(
        "--lookback-weight",
        type=parse_bool,
        nargs="?",
        const=True,
        default=False,
        metavar="BOOL",
        help="Default-off: adaptively upweight weak previous stages inside the lookback bucket only",
    )
    parser.add_argument(
        "--no-graduation",
        action="store_true",
        help="Disable automatic curriculum graduation (stay on current stage)",
    )
    parser.add_argument(
        "--grok-threshold",
        type=float,
        default=0.003,
        help="Loss threshold for grok-based graduation (default: 0.003)",
    )
    parser.add_argument(
        "--grok-window",
        type=int,
        default=600,
        help="Number of steps to average loss over for grok threshold (default: 600)",
    )
    parser.add_argument(
        "--shard-size",
        type=int,
        default=10000,
        help="Number of problems per curriculum shard",
    )
    parser.add_argument(
        "--tokenizer-name",
        type=str,
        default="bigcode/starcoder2-15b",
        help="HuggingFace tokenizer to use",
    )
    parser.add_argument(
        "--log-every",
        type=int,
        default=10,
        help="Log metrics every N steps",
    )
    parser.add_argument(
        "--no-progress-bar",
        action="store_true",
        help="Disable tqdm progress bar (use traditional line-by-line logging)",
    )
    parser.add_argument(
        "--eval-every",
        type=int,
        default=100,
        help="Run evaluation every N steps",
    )
    parser.add_argument(
        "--held-out-eval",
        type=str,
        default=None,
        help="Name of held-out validation dataset (e.g., 'overfit-0-val')",
    )

    # Data Loading Performance
    parser.add_argument(
        "--num-workers",
        type=int,
        default=2,
        help="Number of async data loading workers (0 for synchronous)",
    )
    parser.add_argument(
        "--prefetch-count",
        type=int,
        default=4,
        help="Number of batches to prefetch ahead",
    )
    parser.add_argument(
        "--no-pin-memory",
        action="store_true",
        help="Disable pinned memory for GPU transfer",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Enable curriculum preview/lookahead (use 70-20-10 instead of default 70-30-0)",
    )
    parser.add_argument(
        "--sample-every",
        type=int,
        default=200,
        help="Print sample input/output every N steps (0 to disable)",
    )
    parser.add_argument(
        "--answer-weight",
        type=float,
        default=5.0,
        help="Loss weight multiplier for answer tokens (inside <|A|>...<|/A|> tags)",
    )
    parser.add_argument(
        "--gradient-accumulation",
        type=int,
        default=1,
        help="Accumulate gradients over N steps before optimizer.step()",
    )
    parser.add_argument(
        "--top-grads",
        action="store_true",
        help="Track concentration of gradient magnitude in top-k parameters (gradient sparsity analysis)",
    )

    # Sharp logits / focal loss options
    parser.add_argument(
        "--sharp-logits",
        action="store_true",
        help="Enable focal loss + margin loss to penalize confident wrong predictions (for deterministic math tasks)",
    )
    parser.add_argument(
        "--focal-gamma",
        type=float,
        default=2.0,
        help="Gamma for focal loss - higher values down-weight easy examples more (default: 2.0)",
    )
    parser.add_argument(
        "--margin",
        type=float,
        default=1.0,
        help="Margin for margin loss - correct logit must beat max wrong logit by this amount (default: 1.0)",
    )
    parser.add_argument(
        "--margin-lambda",
        type=float,
        default=0.1,
        help="Weight for margin loss term in combined loss (default: 0.1)",
    )

    # Format mode
    parser.add_argument(
        "--format-mode",
        type=str,
        choices=["structured", "minimal"],
        default="structured",
        help="Problem format mode: 'structured' (full <|S|>,<|A|> tags) or 'minimal' (simple 'QUESTION = ANSWER')",
    )
    parser.add_argument(
        "--tokenizer-auto-vocab-upgrade",
        dest="tokenizer_auto_vocab_upgrade",
        action=argparse.BooleanOptionalAction,
        default=None,
        help=(
            "When a compact vocab map is active, audit the runtime curriculum "
            "stages and write a forward-only child map for missing generated tokens."
        ),
    )
    parser.add_argument(
        "--tokenizer-auto-vocab-map-dir",
        type=str,
        default=None,
        help="Directory root for runtime append-only compact vocab maps.",
    )
    parser.add_argument(
        "--tokenizer-auto-vocab-samples-per-type",
        type=int,
        default=None,
        help="Runtime vocab audit samples per declared generator problem_type.",
    )
    parser.add_argument(
        "--tokenizer-auto-vocab-default-samples",
        type=int,
        default=None,
        help="Runtime vocab audit default-generation samples per stage.",
    )
    parser.add_argument(
        "--tokenizer-auto-vocab-seed",
        type=int,
        default=None,
        help="Seed for deterministic runtime compact vocab audit.",
    )
    parser.add_argument(
        "--tokenizer-auto-vocab-init",
        type=str,
        choices=["mean", "zeros", "normal"],
        default=None,
        help="Initialization for appended runtime checkpoint vocab rows.",
    )
    parser.add_argument(
        "--tokenizer-auto-vocab-fail-on-audit-error",
        dest="tokenizer_auto_vocab_fail_on_audit_error",
        action=argparse.BooleanOptionalAction,
        default=None,
        help="Fail startup when a runtime vocab audit generation surface raises.",
    )

    # Add run configuration arguments
    add_run_arguments(parser)

    args = parser.parse_args(argv)

    # Record parser defaults so the config-override loop in main() can tell
    # "explicitly passed on the CLI" apart from "argparse default". Without
    # this, every non-None default (d_model=768, n_heads=12, ...) silently
    # stomps the YAML config — configs only ever worked when they happened to
    # match the CLI defaults (2026-07-01: built a 188M model from a d=256 yaml).
    args.cli_defaults = {k: parser.get_default(k) for k in vars(args)}

    # Handle amp flag
    if args.no_amp:
        args.use_amp = False

    # Handle lr scheduler flag
    if args.no_lr_scheduler:
        args.use_lr_scheduler = False

    return args


def load_config(config_path: str) -> Dict[str, Any]:
    """Load configuration from YAML file and flatten nested structure."""
    if os.path.exists(config_path):
        with open(config_path, "r") as f:
            raw = yaml.safe_load(f) or {}

        # Flatten nested config structure
        flat = {}

        # Model config
        if "model" in raw:
            for k, v in raw["model"].items():
                flat[k] = v

        # Teacher forcing config. The block was named professor_forcing until
        # the Spec 01 cleanup; a config that still uses the old name selects an
        # objective that no longer exists, so refuse it instead of ignoring it.
        if "professor_forcing" in raw:
            raise ValueError(
                f"{config_path}: the `professor_forcing:` block was renamed to "
                "`teacher_forcing:` and its adversarial keys were removed. Keep "
                "only `enabled` and `max_grad_norm` under the new name."
            )
        if "teacher_forcing" in raw:
            for k, v in raw["teacher_forcing"].items():
                flat[k] = v

        # Training config
        if "training" in raw:
            for k, v in raw["training"].items():
                flat[k] = v

        # Curriculum config (prefix to avoid clashes with model.window_size)
        if "curriculum" in raw:
            for k, v in raw["curriculum"].items():
                flat[f"curriculum_{k}"] = v

        # Checkpointing config
        if "checkpointing" in raw:
            for k, v in raw["checkpointing"].items():
                flat[k] = v

        # Logging config
        if "logging" in raw:
            for k, v in raw["logging"].items():
                flat[k] = v

        # WandB config
        if "wandb" in raw:
            for k, v in raw["wandb"].items():
                flat[f"wandb_{k}"] = v

        # Tokenizer config
        if "tokenizer" in raw:
            for k, v in raw["tokenizer"].items():
                flat[f"tokenizer_{k}"] = v

        # Data config
        if "data" in raw:
            for k, v in raw["data"].items():
                flat[k] = v

        return flat
    return {}


def build_auxiliary_mixture_source(config: Dict[str, Any]) -> Optional[Any]:
    """Build the named Stage 1/persistent language mixture from resolved config."""
    children = config.get("auxiliary_children")
    if not children:
        return None
    from olympiad_data.datasets.pretokenized_mixture import PretokenizedMixtureSource

    runtime_children = []
    for child in children:
        runtime = {
            key: value for key, value in child.items()
            if key not in {"stage1_weight", "post_stage1_weight"}
        }
        runtime["weight"] = float(child.get("stage1_weight", child.get("weight", 0.0)))
        runtime_children.append(runtime)
    return PretokenizedMixtureSource(
        runtime_children,
        seq_len=int(config.get("seq_len", 512)),
        seed=int(config.get("auxiliary_seed", 0)),
        vocab_size=int(config["vocab_size"]),
    )


def maybe_resolve_runtime_compact_vocab(
    config: Dict[str, Any],
    args: argparse.Namespace,
    run_config: Optional[RunConfig],
) -> Optional[Any]:
    """Resolve the compact vocab map needed by the stages about to train."""

    source_map = config.get("tokenizer_vocab_map")
    if not source_map:
        return None

    auto_upgrade = _config_bool(
        config,
        "tokenizer_auto_vocab_upgrade",
        default=True,
    )
    auto_map_root = config.get("tokenizer_auto_vocab_map_dir") or "data/vocab_map/auto"
    samples_per_type = int(config.get("tokenizer_auto_vocab_samples_per_type") or 16)
    default_samples = int(config.get("tokenizer_auto_vocab_default_samples") or 32)
    seed = int(config.get("tokenizer_auto_vocab_seed") or 123)
    init = str(config.get("tokenizer_auto_vocab_init") or "mean")
    fail_on_audit_error = _config_bool(
        config,
        "tokenizer_auto_vocab_fail_on_audit_error",
        default=True,
    )
    stage_ids = _runtime_vocab_stage_ids(config, args, run_config)

    from olympiad_data.vocab import (
        build_augmented_tokenizer,
        enumerate_runtime_stage_ids,
        load_vocab_map,
        resolve_runtime_vocab_map,
    )

    audit_stage_ids = enumerate_runtime_stage_ids(stage_ids)

    print("\n[*] Runtime compact vocab resolver")
    print(f"    Source map: {source_map}")
    print(f"    Audit stages: {_summarize_stage_ids(audit_stage_ids)}")
    print(
        "    Audit samples: "
        f"problem_type={samples_per_type}, default={default_samples}, seed={seed}"
    )
    tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=config.get("tokenizer_base", args.tokenizer_name),
        format_mode=getattr(args, "format_mode", "structured"),
        verbose=False,
    )
    resolution = resolve_runtime_vocab_map(
        tokenizer=tokenizer,
        source_map_dir=source_map,
        stage_ids=audit_stage_ids,
        formatter=formatter,
        auto_upgrade=auto_upgrade,
        auto_map_root=auto_map_root,
        samples_per_problem_type=samples_per_type,
        default_generation_samples=default_samples,
        seed=seed,
        fail_on_generation_error=fail_on_audit_error,
    )
    if resolution.audit.failed_generations and not fail_on_audit_error:
        print(f"    Audit generation failures ignored: {len(resolution.audit.failed_generations)}")

    if resolution.changed:
        config["tokenizer_vocab_map"] = str(resolution.target_map_dir)
        print(
            "    Missing generated tokens: "
            f"{len(resolution.audit.missing_full_ids)}"
        )
        assert resolution.append_result is not None
        for info in resolution.append_result.appended[:12]:
            print(
                "      + "
                f"compact_id={info.compact_id} full_id={info.full_id} "
                f"token={info.token!r} text={info.text!r}"
            )
        if len(resolution.append_result.appended) > 12:
            print(f"      ... {len(resolution.append_result.appended) - 12} more")
        print(f"    Runtime map: {resolution.target_map_dir}")
        print(
            "    Compact vocab size: "
            f"{resolution.source_compact_vocab_size} -> {resolution.target_compact_vocab_size}"
        )
    else:
        print("    Missing generated tokens: 0")
        print(f"    Runtime map unchanged: {resolution.target_map_dir}")
        print(f"    Compact vocab size: {resolution.target_compact_vocab_size}")
    print(f"    Scanned generated surfaces: {resolution.audit.scanned_surfaces}")

    runtime_map = load_vocab_map(resolution.target_map_dir)
    config["vocab_size"] = runtime_map.compact_size
    config["_runtime_compact_vocab_size"] = runtime_map.compact_size
    config["_runtime_compact_vocab_init"] = init
    config["_runtime_compact_vocab_resolution"] = resolution
    if args.resume:
        print(f"    Resume checkpoint expansion: in-memory only; source modified on disk: NO ({args.resume})")
    return resolution


def _model_context_limit(model: Any) -> int:
    """The model's max_seq_len: the longest sequence its forward accepts.

    MORPH keeps it on ``seed_config`` (and raises in forward past it, CoPE
    cache bound); blueberry on ``config`` (its RoPE table has that many rows).
    """
    for owner in ("seed_config", "config"):
        value = getattr(getattr(model, owner, None), "max_seq_len", None)
        if value is not None:
            return int(value)
    raise ValueError(
        f"model {type(model).__name__} exposes no max_seq_len on seed_config or "
        "config; tool variants need it to check that the longest tool row fits, "
        "and the generation canvas to bound its length"
    )


def _config_bool(config: Dict[str, Any], key: str, *, default: bool) -> bool:
    value = config.get(key, default)
    if isinstance(value, bool):
        return value
    return parse_bool(value)


def _runtime_vocab_stage_ids(
    config: Dict[str, Any],
    args: argparse.Namespace,
    run_config: Optional[RunConfig],
) -> list[Any]:
    if run_config is not None:
        start_stage = run_config.resume_from_stage or run_config.stage_ids[0]
        start_idx = run_config.stage_ids.index(start_stage)
        selected: list[Any] = []
        for stage_id in run_config.stage_ids[start_idx:]:
            selected.extend(run_config.get_sample_stages(stage_id))
            selected.extend(run_config.get_eval_stages(stage_id))
        return list(dict.fromkeys(selected))

    start_stage = resolve_effective_start_stage(config, args, run_config)
    end_stage = config.get("curriculum_end_stage") or getattr(args, "end_stage", None)
    all_stages = sorted(
        list(STAGE_CONFIGS.keys()) + list(SUBSTAGE_CONFIGS.keys()),
        key=stage_to_numeric,
    )
    if end_stage is None:
        return [start_stage]
    start_value = stage_to_numeric(start_stage)
    end_value = stage_to_numeric(end_stage)
    selected = [
        stage
        for stage in all_stages
        if start_value <= stage_to_numeric(stage) < end_value
    ]
    return selected or [start_stage]


def _summarize_stage_ids(stage_ids: Sequence[Any], limit: int = 18) -> str:
    texts = [str(stage_id) for stage_id in stage_ids]
    if len(texts) <= limit:
        return ", ".join(texts)
    return ", ".join(texts[:limit]) + f", ... ({len(texts)} total)"


def create_dummy_dataloader(
    batch_size: int,
    seq_len: int,
    vocab_size: int,
    num_batches: int = 1000,
    device: torch.device = None,
):
    """
    Create a dummy dataloader for testing.

    In production, this should be replaced with the actual curriculum dataloader.
    """
    class DummyDataset:
        def __init__(self, num_samples, seq_len, vocab_size, device):
            self.num_samples = num_samples
            self.seq_len = seq_len
            self.vocab_size = vocab_size
            self.device = device

        def __len__(self):
            return self.num_samples

        def __getitem__(self, idx):
            # Generate random token sequences
            input_ids = torch.randint(0, self.vocab_size, (self.seq_len,))
            return {"input_ids": input_ids}

    def collate_fn(batch):
        input_ids = torch.stack([b["input_ids"] for b in batch])
        return TrainingBatch(
            input_ids=input_ids.to(device) if device else input_ids,
            target_ids=input_ids.to(device) if device else input_ids,
        )

    dataset = DummyDataset(
        num_samples=num_batches * batch_size,
        seq_len=seq_len,
        vocab_size=vocab_size,
        device=device,
    )

    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True,
        collate_fn=collate_fn,
        num_workers=0,  # For dummy data
    )


def _write_record_format_manifest(config: Dict[str, Any], tokenizer: Any, record_format: Any) -> Dict[str, Any]:
    """Record the think_boxed token list and ids (Spec 02 §2.3: never hardcoded).

    Written to ``<checkpoint_dir>/record_format_manifest.json``, kept in the
    flat config as ``record_format_manifest`` and pushed to the wandb run
    config when a run is live (wandb is initialized before the tokenizer is
    built).
    """
    from olympiad_data.training.wandb_logger import get_wandb_logger

    manifest = record_token_manifest(tokenizer, record_format)
    config["record_format_manifest"] = manifest
    checkpoint_dir = config.get("checkpoint_dir")
    if checkpoint_dir:
        out = Path(checkpoint_dir) / "record_format_manifest.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[*] Record format manifest: {out}")
    for token in manifest["tokens"]:
        print(f"    {token['role']}: {token['token']!r} -> id {token['id']} (new row: {token['new_row']})")
    print(f"    eos: {manifest['eos']['token']!r} -> id {manifest['eos']['id']}")
    logger = get_wandb_logger()
    if logger is not None:
        logger.log_config({"record_format_manifest": manifest})
    return manifest


def _write_model_manifest(config: Dict[str, Any], model: Any, args: argparse.Namespace) -> Optional[Dict[str, Any]]:
    """The Spec 02 §2.4 manifest of a pretrained start point, bound to its gate.

    Only for a model that carries a ``source_manifest`` (``hf_causal_lm``):
    the model source digests, the tokenizer source digests, the record token
    ids, the resize facts and the init rule, cross-checked against each other
    (``build_run_manifest``) and against the passed identity gate report named
    by ``identity_gate_report`` (``check_gate_binding``); any mismatch raises
    before a step is taken. Written to ``<checkpoint_dir>/model_manifest.json``,
    kept as ``config["model_manifest"]`` and pushed to the wandb run config.
    """
    source = getattr(model, "source_manifest", None)
    if source is None:
        return None
    from models.hf_causal_lm.identity_gate import build_run_manifest, check_gate_binding
    from models.hf_causal_lm.source_manifest import resolve_source, tokenizer_source_manifest
    from olympiad_data.training.wandb_logger import get_wandb_logger

    record_tokens = config.get("record_format_manifest")
    if record_tokens is None:
        raise ValueError(
            f"model {config.get('model', args.model)} is a pretrained HF model; it needs "
            "data.record_format.mode=think_boxed (its tokenizer gains the record tokens and "
            "the model grows rows for them)"
        )
    tokenizer_name = config.get("tokenizer_base", args.tokenizer_name)
    manifest = build_run_manifest(
        model_source=source,
        tokenizer_source=tokenizer_source_manifest(resolve_source(tokenizer_name, None, require_pinned=False)),
        record_tokens=record_tokens,
        resize=model.resize,
        trainable_parameters=sum(p.numel() for p in model.parameters() if p.requires_grad),
    )
    report_path = config.get("identity_gate_report")
    if not report_path:
        raise ValueError(
            "model.identity_gate_report is required for a pretrained HF model: run "
            "scripts/smollm2_identity_gate.py (Spec 02 §2.4, G-01) and point the key at its "
            "identity_gate_report.json"
        )
    report = check_gate_binding(Path(report_path), manifest)
    gate = report["identity_gate"]
    manifest["identity_gate"] = {
        "report": str(report_path),
        "passed": True,
        "chosen_scale": gate["chosen_scale"],
        "new_token_mass_mean": gate["chosen"]["new_token_mass_mean"],
        "new_token_mass_max": gate["chosen"]["new_token_mass_max"],
        "old_logits_bit_identical": gate["chosen"]["old_logits_bit_identical"],
        "probe_sha256": gate["probe_sha256"],
    }
    config["model_manifest"] = manifest
    checkpoint_dir = config.get("checkpoint_dir")
    if checkpoint_dir:
        out = Path(checkpoint_dir) / "model_manifest.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[*] Model manifest: {out}")
    model_src = manifest["source"]["model"]
    print(
        f"[*] {model_src['id']}@{model_src['revision']}: rows {model.resize['old_rows']} -> "
        f"{model.resize['new_rows']}, new ids {model.resize['new_ids']}, {manifest['init_rule']}; "
        f"identity gate passed ({report_path})"
    )
    logger = get_wandb_logger()
    if logger is not None:
        logger.log_config({"model_manifest": manifest})
    return manifest


def create_curriculum_training_system(
    config: Dict[str, Any],
    args: argparse.Namespace,
    device: torch.device,
    run_config: Optional[RunConfig] = None,
) -> tuple:
    """
    Create the full curriculum-based training system.

    Sets up:
    - Tokenizer with special tokens
    - WordSpinner for linguistic diversity
    - ProblemFormatter for structured output
    - ShardManager for RAM-cached problem shards
    - CurriculumSampler for curriculum mixing (70-30-0 default, 70-20-10 with --preview)
    - TrainingCurriculumState for grok-based graduation

    Args:
        config: Configuration dictionary
        args: Command line arguments
        device: Training device

    Returns:
        Tuple of (sampler, tokenizer, effective_vocab_size, curriculum_state)
    """
    print("\n[*] Setting up curriculum training system...")

    # 1-2. Base tokenizer + record tokens + formatter, built by the one shared
    # builder (vocab.map_builder.build_augmented_tokenizer) that the parallel
    # shard workers and the tool-record drawer also call, so the ids agree.
    #   record_format.mode=tags (default): the formatter's 17 special tokens,
    #     pad = <|pad|> (NOT eos: padding must not teach EOS-after-EOS).
    #   record_format.mode=think_boxed (SmolLM2 runs): exactly the configured
    #     record tokens; EOS is the base tokenizer's own.
    tokenizer_name = config.get("tokenizer_base", args.tokenizer_name)
    record_format_config = RecordFormatConfig.from_mapping(config.get("record_format"))
    format_mode = getattr(args, "format_mode", "structured")
    print(f"[*] Loading tokenizer: {tokenizer_name} (record_format.mode={record_format_config.mode})")
    from olympiad_data.vocab import build_augmented_tokenizer

    base_tokenizer, formatter = build_augmented_tokenizer(
        tokenizer_name=tokenizer_name,
        format_mode=format_mode,
        verbose=True,
        record_format=record_format_config,
    )
    if format_mode == "minimal":
        print(f"[*] Using MINIMAL format mode: 'QUESTION = ANSWER'")
    if formatter.record_format is not None:
        if config.get("tokenizer_vocab_map"):
            raise ValueError(
                "record_format.mode=think_boxed with tokenizer.vocab_map: the compact "
                "MORPH vocabulary map has no rows for the record tokens"
            )
        _write_record_format_manifest(config, base_tokenizer, formatter.record_format)

    # 2.5. Optional masked-vocabulary subsystem: wrap the augmented tokenizer
    # in CompactTokenizer so every downstream consumer (MaskedTokenizer,
    # ShardManager, AnswerTokenWeighter, eval decode) operates in compact id
    # space. Enabled via `tokenizer: {vocab_map: ...}` in the YAML config
    # (flattened to `tokenizer_vocab_map` by load_config). Single insertion
    # point — the rest of this function is unchanged in both modes.
    vocab_map_dir = config.get("tokenizer_vocab_map")
    if vocab_map_dir:
        from olympiad_data.vocab import CompactTokenizer
        base_tokenizer = CompactTokenizer(base_tokenizer, vocab_map_dir)
        print(
            f"[*] CompactTokenizer active: compact vocab {len(base_tokenizer)} "
            f"/ full {base_tokenizer.full_vocab_size} (map: {vocab_map_dir})"
        )

    # 3. Wrap with MaskedTokenizer for vocabulary restriction
    start_stage = resolve_effective_start_stage(config, args, run_config)
    start_stage_num = get_parent_stage_for_runtime(start_stage, run_config)
    stage1_full_vocab = _config_bool(config, "stage1_full_vocab", default=False)
    stage1_id = config.get("auxiliary_stage1_stage_id")
    initial_tier = (
        10
        if stage1_full_vocab and stage1_id is not None and str(start_stage) == str(stage1_id)
        else get_tier_for_stage(start_stage_num)
    )

    if formatter.record_format is not None:
        # The think_boxed vocabulary has no <|mask|> and no tiers: every
        # stage sees the full vocabulary (code, prose, \boxed{}).
        initial_tier = 10
    masked_tokenizer = MaskedTokenizer(
        base_tokenizer,
        tier=initial_tier,
        olympiad_vocabulary=formatter.record_format is None,
    )
    print(f"[*] MaskedTokenizer at tier {initial_tier} for stage {start_stage}")

    training_seed = int(config.get("seed", getattr(args, "seed", 42)))

    # 4. Create word spinner
    word_spinner = create_spinner(seed=training_seed)

    # 5. Create shard manager
    shard_config = ShardConfig(
        shard_size=config.get("shard_size", args.shard_size),
        max_seq_len=config.get("max_seq_len", args.max_seq_len),
        prefetch_threshold=0.8,
        num_workers=2,  # Background shard regeneration threads
        # A warmup/preview stage mixes ALL of a stage's substages at once, so the
        # cache must hold that many shards simultaneously or it thrashes —
        # regenerating evicted (expensive, certified) shards every step. Stage 11's
        # warmup mixes 19 substages; the largest in the curriculum (stage 6) mixes
        # 84. The default 15 caused ~35s/step at stage 11. This is a CAP, not a
        # preallocation: per-substage stages still hold only a handful. Configurable.
        max_cached_shards=config.get("max_cached_shards", 128),
        require_certification=_config_bool(
            config, "require_certification", default=True
        ),
        min_certification_level=config.get("min_certification_level"),
        certification_policy=config.get(
            "certification_policy", "olympiad_certified"
        ),
        certification_manifest=_config_bool(
            config, "certification_manifest", default=True
        ),
        certification_manifest_dir=(
            Path(config["certification_manifest_dir"])
            if config.get("certification_manifest_dir")
            else None
        ),
        quarantine_dir=(
            Path(config["quarantine_dir"])
            if config.get("quarantine_dir")
            else None
        ),
        max_certification_attempts=int(
            config.get("max_certification_attempts", 3)
        ),
    )

    shard_manager = ShardManager(
        tokenizer=masked_tokenizer,
        word_spinner=word_spinner,
        formatter=formatter,
        config=shard_config,
        seed=training_seed,
    )

    # 6. Create curriculum sampler
    # Preview is DISABLED by default (70-30-0). Pass --preview to enable (70-20-10).
    enable_preview = getattr(args, "preview", False)
    disable_preview = not enable_preview

    # Lookback exclusions come from TWO sources, unioned.
    #
    # The run config's `exclude_from_lookback:` was DEAD until 2026-08-01. Every
    # bundled config in configs/runs/ carries `exclude_from_lookback: ["1"]`, and
    # `RunConfig` parses it, validates it and exposes it via
    # `get_lookback_exclusions()` -- which nothing ever called. The only live
    # path was the `--no-lookback` CLI flag, so stage 1 (format-only) has been
    # sitting in the review pool of every run despite ten configs asking for it
    # not to be. A declared-and-ignored config field is worse than an absent one:
    # it reads as configured behaviour and silently is not.
    #
    # This matters more now than it did, because re-training a REPAIRED stage
    # requires excluding it from lookback -- otherwise the review bucket keeps
    # feeding the model the stage it is currently being retrained on, which is
    # neither current-focus nor review, just double-counted.
    excluded_lookback: frozenset = frozenset()
    if args.no_lookback:
        # Parse comma-separated stages, normalize to strings
        stages = [s.strip() for s in args.no_lookback.split(",") if s.strip()]
        excluded_lookback = frozenset(stages)
        print(f"[*] Excluding stages from lookback (--no-lookback): {sorted(excluded_lookback)}")
    if run_config is not None:
        from_config = {str(s) for s in run_config.get_lookback_exclusions()}
        if from_config:
            excluded_lookback = frozenset(excluded_lookback | from_config)
            print(
                f"[*] Excluding stages from lookback (run config): "
                f"{sorted(from_config)}"
            )

    run_lookback_positions = (
        run_config.lookback_positions() if run_config is not None else ({}, {})
    )
    auxiliary_source = build_auxiliary_mixture_source(config)
    auxiliary_children = config.get("auxiliary_children", [])
    stage1_profile = {
        str(child["name"]): float(child.get("stage1_weight", child.get("weight", 0.0)))
        for child in auxiliary_children
    } or None
    post_profile = {
        str(child["name"]): float(child.get("post_stage1_weight", child.get("weight", 0.0)))
        for child in auxiliary_children
    } or None
    # Token-budget batching (datasets/batching.py). Absent or enabled=false
    # keeps fixed batches of `batch_size`. The budget must hold the longest
    # record the shards can emit, or a legal record would stop the run.
    dynamic_batching = DynamicBatchingConfig.from_mapping(config.get("dynamic_batching"))
    if dynamic_batching.enabled:
        seq_len_limit = int(config.get("seq_len", args.seq_len))
        needed = round_up(seq_len_limit, dynamic_batching.length_quantum)
        if dynamic_batching.max_tokens < needed:
            raise ValueError(
                f"dynamic_batching.max_tokens={dynamic_batching.max_tokens} is below "
                f"one record at seq_len={seq_len_limit} (padded {needed})"
            )
        print(
            "[*] Token-budget batching ON: "
            f"max_tokens={dynamic_batching.max_tokens}, "
            f"window_records={dynamic_batching.window_records}, "
            f"length_quantum={dynamic_batching.length_quantum}, "
            f"max_batch_size={dynamic_batching.max_batch_size}, "
            f"batch_size_multiple={dynamic_batching.batch_size_multiple} "
            "(batch_size is not used for training batches)"
        )
    else:
        print("[*] Token-budget batching OFF: fixed training batches")
    # Tool variants (Spec 02 §7.1.3, datasets/tool_variants.py). Off unless
    # tool_variant_fraction > 0. The pool is tokenized under the tier mask
    # (base tokenizer): tier masking would turn program tokens into <|mask|>.
    # Every tool row trains whole, so the token budget must hold the longest
    # one; the model context is checked once the final model exists.
    tool_variants = ToolVariantConfig.from_flat_config(config)
    tool_pool = None
    if tool_variants.enabled:
        if shard_manager.eos_token_id is None:
            raise ValueError("tool variants need the trainer tokenizer's EOS id; it has none")
        tool_pool = ToolRecordPool(
            tool_variants.pool_dir,
            masked_tokenizer.get_base_tokenizer(),
            eos_token_id=shard_manager.eos_token_id,
            record_format=formatter.record_format,
            holdout_modulus=tool_variants.holdout_modulus,
        )
        if dynamic_batching.enabled:
            needed = round_up(tool_pool.max_tokens, dynamic_batching.length_quantum)
            if dynamic_batching.max_tokens < needed:
                raise ValueError(
                    f"dynamic_batching.max_tokens={dynamic_batching.max_tokens} is below the "
                    f"longest tool row ({tool_pool.max_tokens} tokens, padded {needed}); "
                    "tool rows are never truncated"
                )
        print(
            "[*] Tool variants ON: "
            f"fraction={tool_variants.fraction} of each stage's current slice"
            f"{' (per-stage fractions from the run config StageMix)' if tool_variants.per_stage else ''}, "
            f"holdout_modulus={tool_variants.holdout_modulus}, "
            f"pool={tool_pool.pool_dir} ({tool_pool.total_rows} rows, "
            f"{len(tool_pool.stages())} stages, longest {tool_pool.max_tokens} tokens, "
            f"fingerprint {tool_pool.fingerprint}), "
            f"missing_stage={tool_variants.missing_stage}"
        )
    else:
        print("[*] Tool variants OFF (tool_variant_fraction=0)")
    sampler_config = SamplerConfig(
        current_weight=config.get("curriculum_current_focus_pct", 0.70),
        review_weight=config.get("curriculum_review_pct", 0.30),
        preview_weight=config.get("curriculum_preview_pct", 0.0),
        disable_preview=disable_preview,  # 70-30-0 by default, 70-20-10 if --preview
        graduation_threshold=config.get("curriculum_graduation_threshold", 0.98),
        regression_threshold=config.get("curriculum_regression_threshold", 0.85),
        min_samples_for_graduation=config.get("curriculum_window_size", 1000),
        difficulty=config.get("difficulty", args.difficulty),
        excluded_lookback_stages=excluded_lookback,
        # Repair re-run over an already-completed schedule: review must reach
        # stages numerically AHEAD of the current one (retraining 24.3.3 while
        # 80.1 drops out of review is how a repair pass causes forgetting).
        lookback_all_stages=parse_bool(config.get("curriculum_lookback_all_stages", False)),
        lookback_weight_enabled=parse_bool(config.get("curriculum_lookback_weight", args.lookback_weight)),
        lookback_weight_target_accuracy=config.get("curriculum_lookback_weight_target_accuracy", 0.95),
        lookback_weight_min_observations=config.get("curriculum_lookback_weight_min_observations", 6),
        lookback_weight_max_multiplier=config.get("curriculum_lookback_weight_max_multiplier", 2.0),
        lookback_weight_gain=config.get("curriculum_lookback_weight_gain", 2.0),
        background_warmup_review_limit=config.get("curriculum_background_warmup_review_limit", 4),
        auxiliary_source=auxiliary_source,
        auxiliary_weight=float(config.get("auxiliary_weight", 0.0)),
        stage1_stage_id=config.get("auxiliary_stage1_stage_id"),
        stage1_auxiliary_weight=(
            float(config["auxiliary_stage1_weight"])
            if config.get("auxiliary_stage1_weight") is not None
            else None
        ),
        post_stage1_auxiliary_weight=(
            float(config["auxiliary_post_stage1_weight"])
            if config.get("auxiliary_post_stage1_weight") is not None
            else None
        ),
        hierarchical_bundle_ids=frozenset(
            str(value) for value in config.get("hierarchical_bundle_ids", [])
        ),
        stage1_auxiliary_profile=stage1_profile,
        post_stage1_auxiliary_profile=post_profile,
        dynamic_batching=dynamic_batching,
        tool_variant_fraction=tool_variants.fraction,
        tool_pool=tool_pool,
        tool_variant_missing_stage=tool_variants.missing_stage,
        # Per-stage mixes of a phased schedule (curriculum/phase_compose.py):
        # tool share, replay window of an earlier phase, web-text share.
        stage_mixes=run_config.get_stage_mixes() if run_config is not None else {},
        # Backward lookback reviews only stages this run schedules earlier.
        run_stage_positions=run_lookback_positions[0],
        member_first_positions=run_lookback_positions[1],
    )
    stage1_id = str(config.get("auxiliary_stage1_stage_id", ""))
    if stage1_profile and str(start_stage) == stage1_id:
        total_stage1_weight = sum(stage1_profile.values())
        normalized_profile = ", ".join(
            f"{name}={100.0 * weight / total_stage1_weight:.1f}%"
            for name, weight in stage1_profile.items()
        )
        print("[*] Stage 1 sampling: 100% pretokenized external mixture")
        print(f"[*] Stage 1 source weights: {normalized_profile}")
        post_mix = "70-20-10" if enable_preview else "70-30-0"
        print(f"[*] Post-Stage 1 curriculum mixing: {post_mix}")
    elif enable_preview:
        print("[*] Preview/lookahead enabled: using 70-20-10 curriculum mixing")
    else:
        print("[*] Preview/lookahead disabled (default): using 70-30-0 curriculum mixing")
    print(f"[*] Difficulty frozen to: {sampler_config.difficulty}")
    print(
        "[*] Background lookback warmup limit: "
        f"{sampler_config.background_warmup_review_limit}"
    )
    if sampler_config.lookback_weight_enabled:
        print(
            "[*] Lookback weighting enabled: "
            f"target={sampler_config.lookback_weight_target_accuracy:.2f}, "
            f"min_obs={sampler_config.lookback_weight_min_observations}, "
            f"max_mult={sampler_config.lookback_weight_max_multiplier:.2f}, "
            f"gain={sampler_config.lookback_weight_gain:.2f}"
        )

    # 6.5. Create TrainingCurriculumState for grok-based graduation tracking
    grok_threshold = config.get("grok_threshold", args.grok_threshold)
    grok_window = config.get("grok_window", args.grok_window)

    curriculum_state = TrainingCurriculumState(
        current_stage=start_stage,
        graduation_threshold=config.get("curriculum_graduation_threshold", 0.98),
        regression_threshold=config.get("curriculum_regression_threshold", 0.85),
        min_samples=config.get("curriculum_window_size", 1000),
        current_focus_pct=sampler_config.current_weight,
        review_pct=sampler_config.review_weight,
        preview_pct=sampler_config.preview_weight,
        grok_loss_threshold=grok_threshold,
        grok_window_size=grok_window,
        eval_window_size=config.get("curriculum_eval_window", 6),
        eval_aime_threshold=config.get("curriculum_eval_aime_threshold", 1.0),
        eval_loss_threshold=config.get("curriculum_eval_loss_threshold", 0.1),
    )
    print(f"[*] TrainingCurriculumState initialized: grok threshold = {grok_threshold} over {grok_window} steps")
    if run_config is not None:
        aime_targets = sorted(
            {
                criteria.consecutive_perfect_evals
                for stage in run_config.stages
                for criteria in [stage.completion or run_config.default_completion]
                if criteria.mode == "aime_accuracy"
            }
        )
        print(
            "[*] Eval graduation: run-config completion trackers govern; "
            f"AIME consecutive-perfect targets={aime_targets}"
        )
    else:
        print(f"[*] Eval graduation criteria: {curriculum_state.eval_window_size} consecutive evals "
              f"at >= {curriculum_state.eval_aime_threshold:.2f} AIME acc, eval loss < "
              f"{curriculum_state.eval_loss_threshold}")

    sampler = CurriculumSampler(
        shard_manager=shard_manager,
        current_stage=start_stage,
        config=sampler_config,
        curriculum_state=curriculum_state,  # Pass state for integrated tracking (handles sub-stages)
        bundle_stage_map=run_config.get_bundle_map() if run_config is not None else None,
        seed=training_seed,
    )

    # 6.5. Set up held-out validation if requested
    if args.held_out_eval:
        from olympiad_data.curriculum.fixed_dataset import get_fixed_dataset, extract_addition_pairs
        from olympiad_data.generators.registry import GeneratorRegistry

        val_dataset = get_fixed_dataset(args.held_out_eval)
        if val_dataset is None:
            raise ValueError(f"Unknown validation dataset: {args.held_out_eval}")

        print(f"[*] Loaded held-out validation dataset: {args.held_out_eval} ({len(val_dataset)} problems)")

        # Extract problem pairs to exclude from training
        val_exclusions = extract_addition_pairs(val_dataset)
        if val_exclusions:
            print(f"[*] Excluding {len(val_exclusions)} validation pairs from training generation")

        # Apply exclusions based on held-out dataset type
        if start_stage_num == 0 or start_stage == "overfit-0":
            # Set exclusions on all stage 0 generators
            stage0_generators = GeneratorRegistry.for_stage(0)
            for gen in stage0_generators:
                if hasattr(gen, 'set_exclusions'):
                    gen.set_exclusions(val_exclusions)
                    print(f"[*] Applied exclusions to {gen.__class__.__name__}")

        # Also apply to stage 2a if using 2a validation set
        if args.held_out_eval == "2a-val" or start_stage == "2a":
            stage2a_generators = GeneratorRegistry.for_stage("2a")
            for gen in stage2a_generators:
                if hasattr(gen, 'set_exclusions'):
                    gen.set_exclusions(val_exclusions)
                    print(f"[*] Applied exclusions to {gen.__class__.__name__}")

    # 7. Warmup shards (pre-generate)
    print(f"[*] Warming up shards for stage {start_stage} (tier {initial_tier})...")
    sampler.warmup()

    print(f"[*] Curriculum system ready: {shard_manager}")

    # Return sampler, base tokenizer (for decoding), vocab size (for model sizing), and curriculum_state
    # Note: ShardManager stores masked_tokenizer for vocab mask,
    # but uses base_tokenizer for encoding (no input masking)
    effective_vocab_size = len(base_tokenizer)

    return sampler, base_tokenizer, effective_vocab_size, curriculum_state


def create_lr_scheduler(
    optimizer: torch.optim.Optimizer,
    warmup_steps: int,
    total_steps: int,
    min_lr_ratio: float = 0.1,
) -> LambdaLR:
    """
    Create learning rate scheduler with warmup and cosine decay.

    This implements:
    1. Linear warmup from min_lr_ratio to 1.0 over warmup_steps
    2. Cosine annealing from 1.0 to min_lr_ratio over remaining steps

    Args:
        optimizer: PyTorch optimizer
        warmup_steps: Number of warmup steps
        total_steps: Total training steps
        min_lr_ratio: Minimum LR as fraction of base LR (default 0.1)

    Returns:
        LambdaLR scheduler
    """
    def lr_lambda(current_step: int) -> float:
        if current_step < warmup_steps:
            # Linear warmup
            return min_lr_ratio + (1.0 - min_lr_ratio) * (current_step / warmup_steps)
        else:
            # Cosine decay
            progress = (current_step - warmup_steps) / max(1, total_steps - warmup_steps)
            return min_lr_ratio + 0.5 * (1.0 - min_lr_ratio) * (1.0 + math.cos(math.pi * progress))

    return LambdaLR(optimizer, lr_lambda)


def create_generator_optimizer(
    model_params: Any,
    *,
    config: Dict[str, Any],
    learning_rate: float,
    weight_decay: float,
) -> torch.optim.Optimizer:
    """Construct the configured production optimizer without silent fallback."""
    optimizer_name = str(config.get("optimizer_name", "adamw")).lower()
    if optimizer_name == "adamw":
        # fused=True runs the single-kernel CUDA AdamW: it does bias-correction
        # and the param update entirely on-GPU, eliminating the per-parameter
        # Python `1 - beta**step` bias-correction listcomp (`_get_value` ->
        # `.item()`/`is_compiling` per param) that the default foreach path
        # runs — that listcomp was measured at ~21% of training wall-clock on
        # the d512 morph-seed run (py-spy, 2026-07-21). fused vs foreach differ
        # only in floating-point accumulation order (both are exact AdamW);
        # optimizer state (m, v, step) is format-compatible, so a resumed run
        # can flip this safely. Gated so an exact-numerics continuation can set
        # optimizer_fused=false. Matches the AdEMAMixB1Zero branch default.
        return torch.optim.AdamW(
            model_params,
            lr=learning_rate,
            betas=(
                float(config.get("optimizer_beta1", 0.9)),
                float(config.get("optimizer_beta2", 0.999)),
            ),
            eps=float(config.get("optimizer_eps", 1e-8)),
            weight_decay=weight_decay,
            fused=_config_bool(config, "optimizer_fused", default=True),
        )
    if optimizer_name != "ademamix_b1zero":
        raise ValueError(f"unsupported generator optimizer: {optimizer_name!r}")

    try:
        from morph.training.ademamix_b1zero import AdEMAMixB1Zero
    except ImportError as exc:
        raise ImportError(
            "optimizer_name=ademamix_b1zero requires the MORPH package in the "
            "active environment; launch with the project venv where MORPH is "
            "installed editable"
        ) from exc

    state_dtype = str(config.get("optimizer_state_dtype", "fp32")).lower()
    if state_dtype not in {"fp32", "int8"}:
        raise ValueError(
            f"optimizer_state_dtype must be 'fp32' or 'int8', got {state_dtype!r}"
        )
    beta1 = float(config.get("optimizer_beta1", 0.0))
    if beta1 != 0.0:
        raise ValueError(f"AdEMAMixB1Zero requires optimizer_beta1=0, got {beta1}")

    optimizer = AdEMAMixB1Zero(
        model_params,
        lr=learning_rate,
        betas=(
            beta1,
            float(config.get("optimizer_beta2", 0.999)),
            float(config.get("optimizer_beta3", 0.999)),
        ),
        alpha=float(config.get("optimizer_alpha", 8.0)),
        alpha_cap=float(config.get("optimizer_alpha_cap", 3.5)),
        t_alpha=int(config.get("optimizer_t_alpha", 8_000)),
        t_beta3=int(config.get("optimizer_t_beta3", 100_000)),
        beta3_warmup_start=float(
            config.get("optimizer_beta3_warmup_start", 0.9)
        ),
        eps=float(config.get("optimizer_eps", 1e-8)),
        weight_decay=weight_decay,
        bits=32 if state_dtype == "fp32" else 8,
        min_8bit_size=int(config.get("optimizer_min_8bit_size", 4096)),
        blocksize=int(config.get("optimizer_blocksize", 256)),
        fused=_config_bool(config, "optimizer_fused", default=True),
        eps_inside=_config_bool(config, "optimizer_eps_inside", default=False),
        update_clip=float(config.get("optimizer_update_clip", 5.0)),
        stale_push_cap_coord=float(
            config.get("optimizer_stale_push_cap_coord", 0.5)
        ),
        g_coef=float(config.get("optimizer_g_coef", 1.0)),
        g_snr_gate_kappa=float(
            config.get("optimizer_g_snr_gate_kappa", 0.3)
        ),
        g_snr_gate_floor=float(
            config.get("optimizer_g_snr_gate_floor", 0.1)
        ),
        track_diag=_config_bool(config, "optimizer_track_diag", default=False),
        fused_dynamic_qmap=_config_bool(
            config, "optimizer_fused_dynamic_qmap", default=True
        ),
        fused_nu_floor=_config_bool(
            config, "optimizer_fused_nu_floor", default=True
        ),
    )
    print(
        "[*] Generator optimizer: AdEMAMixB1Zero "
        f"state={state_dtype}, beta2={optimizer.param_groups[0]['betas'][1]}, "
        f"beta3={optimizer.param_groups[0]['betas'][2]}, "
        f"alpha={optimizer.param_groups[0]['alpha']}, "
        f"alpha_cap={optimizer.param_groups[0]['alpha_cap']}"
    )
    return optimizer




def compute_gradient_concentration(
    model: nn.Module,
    top_k: int = 128,
) -> Dict[str, float]:
    """
    Compute fraction of total gradient magnitude concentrated in top-k elements.

    This reveals whether gradient updates are sparse (concentrated in few parameters,
    indicating thin manifold dynamics) or distributed (uniform across all parameters,
    indicating standard optimization).

    Args:
        model: PyTorch model with gradients computed
        top_k: Maximum k to compute (default: 128)

    Returns:
        Dict with:
            - "grad_concentration/total_params": Total trainable parameters with gradients
            - "grad_concentration/top_2": Fraction of gradient magnitude in top 2 elements
            - "grad_concentration/top_4": Fraction in top 4 elements
            - ... (powers of 2 up to top_k: 2, 4, 8, 16, 32, 64, 128)

    Notes:
        - Uses L1 norm (sum of absolute values) for interpretability
        - High concentration (e.g., 10% in top-128 of 120M params) indicates thin manifold
        - Low concentration (e.g., 0.0001% ≈ k/N) indicates uniform distribution
        - Automatically detects parameter count (no hardcoding)
        - Returns empty dict if no gradients present

    Example:
        >>> metrics = compute_gradient_concentration(model, top_k=128)
        >>> print(f"Total params: {metrics['grad_concentration/total_params']:,}")
        >>> print(f"Top-128 concentration: {metrics['grad_concentration/top_128']:.6f}")
    """
    # Collect all gradient magnitudes from parameters with gradients
    grad_chunks = []
    total_params = 0

    for p in model.parameters():
        if p.grad is not None:
            # Take absolute value and flatten to 1D for concatenation
            grad_chunks.append(p.grad.abs().flatten())
            total_params += p.grad.numel()

    # Handle edge case: no gradients computed yet
    if len(grad_chunks) == 0:
        return {"grad_concentration/total_params": 0}

    # Concatenate all gradients into single tensor and find top-k
    all_grads = torch.cat(grad_chunks)
    actual_k = min(top_k, all_grads.numel())

    # Get top-k gradient magnitudes (sorted descending)
    # This is the only expensive operation: O(N log k) where N = total_params
    top_k_values = torch.topk(all_grads, k=actual_k, largest=True).values

    # Compute total magnitude (L1 norm)
    total_magnitude = all_grads.sum()

    # Compute concentration for powers of 2: [2, 4, 8, 16, 32, 64, 128]
    # This is "free" - we already have top_k sorted, just need to slice and sum
    results = {
        "grad_concentration/total_params": total_params,
    }

    # Only compute concentrations if total magnitude is nonzero
    if total_magnitude > 0:
        # PERF: Compute cumulative sum on GPU once, then transfer a single list to CPU
        # This replaces 128+ individual .item() calls with ONE .tolist()
        cumsum_gpu = torch.cumsum(top_k_values, dim=0)
        total_mag_val = total_magnitude.item()  # Single sync
        cumsum_vals = cumsum_gpu.tolist()  # Single transfer for all values

        k = 2
        while k <= actual_k:
            # Sum top-k gradients from precomputed cumsum
            concentration = cumsum_vals[k - 1] / total_mag_val
            results[f"grad_concentration/top_{k}"] = concentration

            # Uniform baseline: if gradients were uniform, top-k would have k/N fraction
            uniform_baseline = k / total_params

            # Concentration factor: how many times more concentrated than uniform?
            concentration_factor = concentration / uniform_baseline if uniform_baseline > 0 else 0
            results[f"grad_concentration/top_{k}_factor"] = concentration_factor

            # Effective active parameters
            effective_active = concentration * total_params
            results[f"grad_concentration/top_{k}_effective"] = effective_active

            k *= 2

        # Find k where cumulative magnitude >= 0.9 * total (using CPU-side list)
        threshold_90 = 0.9 * total_mag_val
        found_90 = False
        for idx, cumval in enumerate(cumsum_vals):
            if cumval >= threshold_90:
                sparsity_90 = (idx + 1) / total_params
                results["grad_concentration/sparsity_90pct"] = sparsity_90
                results["grad_concentration/active_params_90pct"] = idx + 1
                found_90 = True
                break

        # If 90% not found in top-128, report what we have
        if not found_90:
            top_128_coverage = cumsum_vals[-1] / total_mag_val if total_mag_val > 0 else 0
            results["grad_concentration/top_128_coverage"] = top_128_coverage
            if top_128_coverage > 0:
                estimated_for_90 = int(128 * 0.9 / top_128_coverage)
                results["grad_concentration/estimated_90pct_params"] = estimated_for_90

        # Always report: what % of gradient is in top-128
        top_128_pct = cumsum_vals[-1] / total_mag_val if total_mag_val > 0 else 0
        results["grad_concentration/top_128_percent"] = top_128_pct * 100

    return results


def compute_aime_accuracy_batch(
    model: nn.Module,
    batch: TrainingBatch,
    tokenizer,
    vocab_mask: Optional[torch.Tensor] = None,
    max_gen_tokens: int = 256,
    use_amp: bool = True,
    use_magnitude: bool = False,
    force_per_sample: bool = False,
    record_format: Optional[Any] = None,
) -> Dict[str, Any]:
    """
    Compute AIME-style answer accuracy for a training batch.

    Performs greedy decoding from the question portion and compares
    extracted answers to gold labels. This is used to provide accuracy
    feedback to the DeepNestedOptimizer.

    CRITICAL UPDATES (2025-01-27):
    - Uses segment-based generation (generate_mac) for MAC models
    - This properly handles memory state across segment boundaries
    - Falls back to simple generation for non-MAC models

    Previous fixes (2025-01-25):
    - BUG #1: Properly enables test-time memory updates during generation
    - BUG #2: Resets neural memory between samples to prevent leakage
    - BUG #3: Uses proper generation loop that allows memory to update

    Args:
        model: The language model
        batch: Training batch with input_ids and target_ids
        tokenizer: Tokenizer for decoding
        vocab_mask: Optional vocabulary mask for constrained generation
        max_gen_tokens: Maximum tokens to generate per sample
        use_amp: Whether to use automatic mixed precision
        use_magnitude: If True, use magnitude-based scoring (how close)
                       instead of binary (right/wrong)
        record_format: the think_boxed RecordFormat, or None. Set, the gold
            and the generated answers are the content of the LAST balanced
            answer wrapper (``\\boxed{...}``, character offsets, nested
            braces counted); None keeps the <|A|> tag extraction.

    Returns:
        Dict with:
        - accuracy: Float between 0.0 and 1.0
        - num_correct: Number of correct answers
        - num_total: Total number of samples
        - answerable: Number that produced valid answers
        - magnitude_scores: Per-sample scores (if use_magnitude=True)
        - per_sample_correct: Per-sample correctness (0.0 or 1.0) for stage tracking
        - eval_stages: Stage IDs for each evaluated sample (for per-stage accuracy)
    """
    model.eval()
    device = next(model.parameters()).device

    # Sample a subset for efficiency: 25 samples for better per-stage accuracy tracking
    # The batch already contains mixed current/lookback samples per curriculum ratios
    # (70% current, 30% lookback by default with 70-30-0 mixing)
    batch_size = min(25, batch.input_ids.shape[0])
    input_ids = batch.input_ids[:batch_size].to(device)
    target_ids = batch.target_ids[:batch_size].to(device)

    # Track stages for per-stage accuracy recording
    eval_stages = batch.stages[:batch_size] if hasattr(batch, 'stages') else None

    generated_texts = []
    gold_answers = []
    generation_hit_limit = []

    # Get EOS token ID
    eos_id = tokenizer.eos_token_id if hasattr(tokenizer, 'eos_token_id') else None

    def _gold_answer(full_text: str) -> str:
        if record_format is not None:
            gold = extract_answer_from_boxed(full_text, record_format.answer_open)
            return gold if gold is not None else ""
        gold = extract_answer_from_tags(full_text)
        # Fallback to minimal format extraction if no tags found
        # Minimal format: "47 + 38 = 85" - extract answer after "="
        if gold is None:
            gold = extract_answer_from_minimal_format(full_text)
        return gold if gold is not None else ""


    # Batched greedy generation fast path: all prompts right-padded into ONE
    # tensor, stepped together, each row's next-token logits read at its OWN
    # true length. Correct only for a model whose right padding is inert at
    # real positions (`right_padding_inert`: the MORPH seed after the GLA
    # per-token norm fix of 2026-07-03, HF causal LMs of a proven type; each
    # gated by its padding-causality test). Replaces batch_size x ~40 batch-1
    # O(T^2) forwards (~10s/eval measured at --eval-every 400) with ~max_new
    # forwards of [B, T].
    use_batched_generation = (
        _right_padding_inert(model)
        and not force_per_sample
    )

    with torch.no_grad():
        with torch.amp.autocast('cuda', dtype=torch.bfloat16, enabled=use_amp):
            if use_batched_generation:
                prompt_lens = []
                for i in range(batch_size):
                    mask = target_ids[i] != -100
                    if mask.any():
                        p = int(mask.nonzero()[0])
                    else:
                        s_token_id = tokenizer.convert_tokens_to_ids("<|S|>")
                        s_pos = (input_ids[i] == s_token_id).nonzero()
                        p = int(s_pos[0]) if len(s_pos) > 0 else min(15, input_ids.shape[1] // 4)
                    prompt_lens.append(max(1, min(p, input_ids.shape[1] - 1)))

                batch_new_tokens, batch_hit_limit = _canvas_greedy_generate(
                    model,
                    [input_ids[i, :p] for i, p in enumerate(prompt_lens)],
                    max_gen_tokens,
                    vocab_mask,
                    eos_id,
                )
                for i in range(batch_size):
                    generated_texts.append(tokenizer.decode(batch_new_tokens[i]))
                    generation_hit_limit.append(batch_hit_limit[i])
                    attn = batch.attention_mask[i] if hasattr(batch, 'attention_mask') else None
                    gold_end = attn.sum().item() if attn is not None else input_ids.shape[1]
                    full_text = tokenizer.decode(input_ids[i, :gold_end].tolist())
                    gold_answers.append(_gold_answer(full_text))

            for i in range(batch_size if not use_batched_generation else 0):
                # Find where the question ends by looking for first non -100 in targets
                # The target_ids have -100 for the question/input tokens, and actual token IDs
                # for the tokens we supervise (scratch pad + answer). The prompt should be
                # exactly the input portion (where targets are -100).
                mask = target_ids[i] != -100
                if mask.any():
                    # prompt_len is the position of the first supervised token
                    prompt_len = mask.nonzero()[0].item()
                else:
                    # Fallback: no supervised tokens found with -100
                    # This means the entire sequence is supervised - look for <|S|> token
                    # to determine where the question ends
                    # Resolve <|S|> through the tokenizer in scope: correct in
                    # both full-vocab (49152) and compact-vocab modes.
                    s_token_id = tokenizer.convert_tokens_to_ids("<|S|>")
                    s_positions = (input_ids[i] == s_token_id).nonzero()
                    if len(s_positions) > 0:
                        # Use position of <|S|> as prompt length (question ends before it)
                        prompt_len = s_positions[0].item()
                    else:
                        # No <|S|> found, use fraction of sequence
                        prompt_len = min(15, input_ids.shape[1] // 4)
                    if i == 0:
                        print(f"[WARN] Sample {i} has no -100 in target_ids. Found <|S|> at pos={prompt_len}")
                        print(f"[WARN] target_ids[0,:20]: {target_ids[i,:20].tolist()}")
                        print(f"[WARN] input_ids[0,:20]: {input_ids[i,:20].tolist()}")

                # Ensure at least 1 token in prompt, and leave room for generation
                prompt_len = max(1, min(prompt_len, input_ids.shape[1] - 1))
                prompt = input_ids[i:i+1, :prompt_len]

                generated = _simple_generate(model, prompt, max_gen_tokens, vocab_mask, eos_id)

                # Decode ONLY the newly generated tokens (exclude prompt to avoid gold leakage)
                # The prompt contains the answer, so we must only look at what the model generated
                new_tokens = generated[0, prompt_len:].tolist()
                gen_text = tokenizer.decode(new_tokens)
                generated_texts.append(gen_text)
                ended_with_eos = bool(
                    eos_id is not None
                    and new_tokens
                    and new_tokens[-1] == eos_id
                )
                model_max_seq_len = getattr(
                    getattr(model, "seed_config", None),
                    "max_seq_len",
                    None,
                )
                generation_hit_limit.append(
                    not ended_with_eos
                    and (
                        len(new_tokens) >= max_gen_tokens
                        or (
                            model_max_seq_len is not None
                            and generated.shape[1] >= int(model_max_seq_len)
                        )
                    )
                )

                # Extract gold answer — trim padding before decoding
                attn = batch.attention_mask[i] if hasattr(batch, 'attention_mask') else None
                gold_end = attn.sum().item() if attn is not None else input_ids.shape[1]
                full_text = tokenizer.decode(input_ids[i, :gold_end].tolist())
                gold_answers.append(_gold_answer(full_text))

    model.train()

    # Use the grading module's compute_aime_accuracy for unified scoring
    result = compute_aime_accuracy(
        generated_texts=generated_texts,
        gold_answers=gold_answers,
        use_tags=True,
        use_magnitude=use_magnitude,
        generation_hit_limit=generation_hit_limit,
        answer_extractor=(
            None if record_format is None
            else (lambda text: extract_answer_from_boxed(text, record_format.answer_open))
        ),
    )
    # Add debug info - include gold answers and raw generated texts for auditing
    result["gold_answers"] = gold_answers
    result["generated_texts_raw"] = generated_texts
    result["used_mac_generation"] = False
    result["eval_stages"] = eval_stages  # For per-stage accuracy tracking
    return result


def _canvas_greedy_generate(
    model: nn.Module,
    prompts: Sequence[torch.Tensor],
    max_gen_tokens: int,
    vocab_mask: Optional[torch.Tensor],
    eos_id: Optional[int],
) -> Tuple[List[List[int]], List[bool]]:
    """Batched greedy generation on one right-padded canvas (the fast path).

    All prompts (1-D id tensors on the model's device) go into ONE
    ``[B, max_total]`` tensor and step together; each row's next-token logits
    are read at its OWN true length. Correct only because trailing right-pad
    is inert at real positions, so it serves only a model that says so
    (``_right_padding_inert``); its context limit is ``_model_context_limit``.
    The pad id is the model's own (``seed_config``) or EOS; its value cannot
    matter to an inert model. A row stops being written at its EOS or at the
    context limit; the other rows go on. Returns, per prompt, the new ids
    (ending at EOS when one was generated) and whether it stopped without EOS
    at a limit (``max_gen_tokens`` new ids, or the context limit). Called
    under the caller's ``no_grad``/autocast.
    """
    if not _right_padding_inert(model):
        raise ValueError(
            f"{type(model).__name__} does not declare right_padding_inert; the canvas "
            "would let trailing pad change its logits"
        )
    from models.base import apply_vocab_mask  # after the runtime env (get_model_registry)

    batch_size = len(prompts)
    device = prompts[0].device
    prompt_lens = [int(p.shape[0]) for p in prompts]
    seed_config = getattr(model, "seed_config", None)
    pad_id = seed_config.pad_token_id if seed_config is not None else (eos_id or 0)
    max_total = min(max(prompt_lens) + max_gen_tokens, _model_context_limit(model))
    canvas = torch.full((batch_size, max_total), pad_id,
                        dtype=prompts[0].dtype, device=device)
    for i, p in enumerate(prompt_lens):
        canvas[i, :p] = prompts[i]
    lens = torch.tensor(prompt_lens, device=device)
    done = torch.zeros(batch_size, dtype=torch.bool, device=device)
    row_ids = torch.arange(batch_size, device=device)
    for _ in range(max_gen_tokens):
        # A row writes until its EOS or the context limit; the others go on
        # when one row stops (each row gets up to max_gen_tokens new ids).
        active = ~done & (lens < max_total)
        if not bool(active.any()):
            break
        logits = model(canvas[:, : int(lens.max())])["logits"]
        next_logits = logits[row_ids, lens - 1]
        next_logits = apply_vocab_mask(next_logits, vocab_mask)
        next_tok = next_logits.argmax(dim=-1)
        rows = row_ids[active]
        canvas[rows, lens[rows]] = next_tok[rows]
        lens = torch.where(active, lens + 1, lens)
        if eos_id is not None:
            done = done | (active & (next_tok == eos_id))

    lens_list = lens.tolist()
    done_list = done.tolist()
    new_tokens = [canvas[i, prompt_lens[i]:lens_list[i]].tolist() for i in range(batch_size)]
    # At a limit: the token cap (every row's own budget) or the context.
    hit_limit = [
        not done_list[i] and (len(new_tokens[i]) >= max_gen_tokens or lens_list[i] >= max_total)
        for i in range(batch_size)
    ]
    return new_tokens, hit_limit


def _greedy_generate_prompts(
    model: nn.Module,
    prompts: Sequence[torch.Tensor],
    max_gen_tokens: int,
    vocab_mask: Optional[torch.Tensor],
    eos_id: int,
) -> Tuple[List[List[int]], List[bool]]:
    """Greedy continuations of prompts of different lengths, batched where the
    model supports it; the generators are the trainer's two existing ones.

    A model whose right padding is inert (``_right_padding_inert``: the MORPH
    seed, an HF causal LM of a proven type) runs every prompt on one canvas
    (``_canvas_greedy_generate``). Otherwise ``_per_length_greedy_generate``
    runs. Returns, per prompt, the new ids cut after the first EOS, and True
    where no EOS came before a length limit.

    Under bf16 autocast the two paths are not bit-equal for an HF model: the
    canvas recomputes the whole prefix every step (the same forward the
    training step and the held-out loss run), the KV path attends from a
    cached prefix with another reduction order. In fp32 they give the same
    tokens (``tests/training/test_hf_canvas_generation.py``). The canvas is
    the eval path because its numerics are the training forward's.
    """
    if eos_id is None:
        raise ValueError("greedy generation to EOS needs the tokenizer's EOS id")
    if not prompts:
        raise ValueError("no prompts to generate from")
    if _right_padding_inert(model):
        return _canvas_greedy_generate(model, prompts, max_gen_tokens, vocab_mask, eos_id)
    return _per_length_greedy_generate(model, prompts, max_gen_tokens, vocab_mask, eos_id)


def _right_padding_inert(model: nn.Module) -> bool:
    """Whether the model declares that trailing pad cannot change the logits
    at its real positions (the ``right_padding_inert`` property of the model
    wrappers; absent means no)."""
    return bool(getattr(model, "right_padding_inert", False))


def _per_length_greedy_generate(
    model: nn.Module,
    prompts: Sequence[torch.Tensor],
    max_gen_tokens: int,
    vocab_mask: Optional[torch.Tensor],
    eos_id: int,
) -> Tuple[List[List[int]], List[bool]]:
    """Greedy continuations with no padding at all (``_simple_generate``): a
    model with ``generate`` takes a batch of EQUAL-length prompts (its KV cache
    has no padding), so prompts are grouped by length; a model without it
    runs the batch-1 reference loop per prompt. Same return as
    ``_greedy_generate_prompts``."""
    by_length: Dict[int, List[int]] = {}
    for index, prompt in enumerate(prompts):
        by_length.setdefault(int(prompt.shape[0]), []).append(index)
    step = None if hasattr(model, "generate") else 1
    new_tokens: List[Optional[List[int]]] = [None] * len(prompts)
    hit_limit: List[Optional[bool]] = [None] * len(prompts)
    for length, indices in by_length.items():
        width = len(indices) if step is None else step
        for start in range(0, len(indices), width):
            chunk = indices[start:start + width]
            generated = _simple_generate(
                model, torch.stack([prompts[i] for i in chunk]), max_gen_tokens, vocab_mask, eos_id
            )
            for row, index in enumerate(chunk):
                tokens = generated[row, length:].tolist()
                if eos_id in tokens:
                    new_tokens[index] = tokens[: tokens.index(eos_id) + 1]
                    hit_limit[index] = False
                else:
                    new_tokens[index] = tokens
                    hit_limit[index] = True
    return new_tokens, hit_limit


def run_tool_eval_window(
    model: nn.Module,
    tokenizer: Any,
    pool: Any,
    record_format: Any,
    executor: Any,
    stages: Sequence[Any],
    tool_eval: ToolEvalConfig,
    vocab_mask: Optional[torch.Tensor] = None,
    use_amp: bool = True,
) -> Dict[str, Any]:
    """Score the tool channel on the held-out rows of ``stages`` (Spec 02 §8.1,
    C-13; Spec 03 T-211). Logged, never a graduation input.

    Picks the rows (``tool_eval.heldout_tool_eval_set``), prompts the model with
    each row's untrained prefix, generates greedily to EOS or
    ``tool_eval.max_new_tokens``, decodes the new ids with every special token
    kept (the record tokens are what the parser reads), runs the programs on
    ``executor`` and scores them (``score_tool_generations``). Returns
    ``metrics`` (the ``tool/...`` keys), ``eval_set``, ``result`` (None when no
    row was scored) and ``texts`` (the decoded generations). No error is
    caught: a failure here stops the run, like the held-out loss.
    """
    eval_set = heldout_tool_eval_set(pool, stages, tool_eval.rows_per_stage, lean=bool(tool_eval.lean_host))
    items = eval_set.items
    if not items:
        return {"metrics": tool_eval_metrics(eval_set, None, []), "eval_set": eval_set, "result": None, "texts": []}
    longest = max(item.gold_new_tokens for item in items)
    if longest > tool_eval.max_new_tokens:
        raise ValueError(
            f"a held-out tool record needs {longest} new tokens but tool_eval_max_new_tokens is "
            f"{tool_eval.max_new_tokens}; the cap would cut a correct answer and score it wrong"
        )
    eos_id = tokenizer.eos_token_id
    device = next(model.parameters()).device
    was_training = model.training
    model.eval()
    new_tokens: List[List[int]] = []
    hit_limit: List[bool] = []
    with torch.no_grad():
        with torch.amp.autocast('cuda', dtype=torch.bfloat16, enabled=use_amp):
            for start in range(0, len(items), tool_eval.batch_size):
                chunk = items[start:start + tool_eval.batch_size]
                tokens, limits = _greedy_generate_prompts(
                    model,
                    [item.prompt_ids.to(device) for item in chunk],
                    tool_eval.max_new_tokens,
                    vocab_mask,
                    eos_id,
                )
                new_tokens.extend(tokens)
                hit_limit.extend(limits)
    model.train(was_training)
    texts = [
        tokenizer.decode(tokens, skip_special_tokens=False, clean_up_tokenization_spaces=False)
        for tokens in new_tokens
    ]
    lean_checker = LeanChecker(host=tool_eval.lean_host, cache_dir=tool_eval.lean_cache) if tool_eval.lean_host else None
    result = score_tool_generations(texts, [item.gold for item in items], record_format, executor,
                                    lean_checker=lean_checker)
    return {
        "metrics": tool_eval_metrics(eval_set, result, hit_limit),
        "eval_set": eval_set,
        "result": result,
        "texts": texts,
    }


def _simple_generate(
    model: nn.Module,
    prompt: torch.Tensor,
    max_gen_tokens: int,
    vocab_mask: Optional[torch.Tensor],
    eos_id: Optional[int],
) -> torch.Tensor:
    """
    Efficient autoregressive generation using KV caching.

    Uses the model's `generate` method if available (which uses KV caching
    for O(seq_len) complexity). Falls back to reprocessing the entire
    sequence each step if generate method is not available.

    CRITICAL FIX (2025-01-30): Uses _generation_mode flag to prevent memory
    reset on each forward call. Memory is reset once at start, then accumulates
    during generation. This matches training behavior where memory learns
    within a sequence.

    Args:
        model: The language model
        prompt: Prompt token IDs [1, prompt_len]
        max_gen_tokens: Maximum tokens to generate
        vocab_mask: Optional vocabulary mask
        eos_id: EOS token ID for early stopping

    Returns:
        generated: Full sequence [1, prompt_len + generated_len]
    """
    # Enable generation mode - prevents cache reset on each forward call
    # Memory will accumulate across autoregressive steps
    original_generation_mode = getattr(model, '_generation_mode', False)
    if hasattr(model, '_generation_mode'):
        model._generation_mode = True

    try:
        if hasattr(model, 'generate'):
            generated = model.generate(
                prompt_ids=prompt,
                max_new_tokens=max_gen_tokens,
                temperature=0.0,
                vocab_mask=vocab_mask,
                eos_token_id=eos_id,
                use_kv_cache=True,
            )
        else:
            generated = _simple_generate_fallback(model, prompt, max_gen_tokens, vocab_mask, eos_id)
    finally:
        # Always restore generation mode flag
        if hasattr(model, '_generation_mode'):
            model._generation_mode = original_generation_mode

    return generated


def _simple_generate_fallback(
    model: nn.Module,
    prompt: torch.Tensor,
    max_gen_tokens: int,
    vocab_mask: Optional[torch.Tensor],
    eos_id: Optional[int],
) -> torch.Tensor:
    """
    Fallback O(T^2) generation loop that reprocesses the entire sequence each step.

    Used for a model with no ``generate`` method (``_simple_generate``);
    an error in ``generate`` propagates, it never falls back here.
    """
    from models.base import apply_vocab_mask  # after the runtime env (get_model_registry)

    generated = prompt.clone()
    max_total_len = prompt.shape[1] + max_gen_tokens

    for _ in range(max_gen_tokens):
        if generated.shape[1] >= max_total_len:
            break

        outputs = model(generated)
        logits = outputs["logits"] if isinstance(outputs, dict) else outputs
        logits = logits[:, -1, :]

        logits = apply_vocab_mask(logits, vocab_mask)

        next_token = logits.argmax(dim=-1, keepdim=True)
        generated = torch.cat([generated, next_token], dim=1)

        if eos_id is not None and next_token.item() == eos_id:
            break

    return generated


def create_completion_trackers(run_config: RunConfig) -> Dict[str, CompletionTracker]:
    """
    Create completion trackers for each stage in a run config.

    Args:
        run_config: The loaded run configuration

    Returns:
        Dict mapping stage_id to CompletionTracker
    """
    trackers = {}

    for stage_spec in run_config.stages:
        # Get completion criteria (stage-specific or default). One mapping from
        # criteria to tracker (runs.executor.tracker_for_criteria), shared with
        # the executor. A loss tracker averages `loss_window` held-out losses.
        criteria = stage_spec.completion or run_config.default_completion
        tracker = tracker_for_criteria(criteria)
        trackers[stage_spec.stage_id] = tracker

    return trackers


class GracefulKiller:
    """Handle graceful shutdown on SIGINT/SIGTERM."""

    def __init__(self, nocheckpoint: bool = False):
        self.kill_now = False
        self.nocheckpoint = nocheckpoint
        self.user_wants_checkpoint = False  # Set by prompt if nocheckpoint mode
        signal.signal(signal.SIGINT, self.exit_gracefully)
        signal.signal(signal.SIGTERM, self.exit_gracefully)

    def exit_gracefully(self, signum, frame):
        print("\n[!] Received shutdown signal. Finishing current step...")
        self.kill_now = True

    def prompt_for_checkpoint(self) -> bool:
        """
        Prompt user to save checkpoint when in nocheckpoint mode.

        Returns:
            True if user wants to save, False otherwise (default).
        """
        if not self.nocheckpoint:
            return True  # Normal mode: always save

        try:
            # Prompt with default No
            response = input("\n[?] Save checkpoint before exit? [y/N]: ").strip().lower()
            return response in ("y", "yes")
        except (EOFError, KeyboardInterrupt):
            # If user hits Ctrl+C again or input is closed, don't save
            print("\n[!] No response - skipping checkpoint save.")
            return False


def main(
    *,
    config_override: Optional[Dict[str, Any]] = None,
    run_config_override: Optional[RunConfig] = None,
    resolved_config_override: Optional[Dict[str, Any]] = None,
):
    """Main training function."""
    # Dataset internals are high-volume implementation diagnostics that corrupt
    # the persistent two-row terminal display. Keep warnings and failures on the
    # console; detailed shard/loader lifecycle events remain available by
    # explicitly lowering this logger when debugging the data pipeline.
    configure_training_console_logging()

    # Longer GIL switch interval (default 5ms): the async shard-generation
    # threads are CPU-heavy and starve the main thread's kernel-launch loop,
    # which is severe for launch-bound small models (measured 5x on morph_seed).
    # 50ms lets the training loop run in longer uninterrupted bursts; workers
    # still get plenty of time between steps.
    sys.setswitchinterval(0.05)
    args = parse_args([] if config_override is not None else None)

    # Load run configuration if --run flag provided
    run_config = run_config_override
    completion_trackers: Dict[str, CompletionTracker] = {}
    if run_config is not None:
        print(f"[*] Using composed Hydra run: {run_config.name}")
    elif hasattr(args, 'run') and args.run is not None:
        print(f"[*] Loading run configuration from {args.run}")
        run_config = load_run_config(args.run, cli_args=args)
        print(f"[*] Run: {run_config.name}")
        print(f"[*] Description: {run_config.description}")
        print(f"[*] Mode: {run_config.mode}")
        print(f"[*] Stages: {', '.join(run_config.stage_ids)}")
        if run_config.batch_size:
            args.batch_size = run_config.batch_size
        if run_config.learning_rate:
            args.learning_rate = run_config.learning_rate
        if run_config.eval_every:
            args.eval_every = run_config.eval_every

    if run_config is not None:
        completion_trackers = create_completion_trackers(run_config)
        print(f"[*] Run: {run_config.name}")
        print(f"[*] Description: {run_config.description}")
        print(f"[*] Mode: {run_config.mode}")
        print(f"[*] Stages: {len(run_config.stage_ids)} configured stages")
        if run_config.batch_size:
            args.batch_size = run_config.batch_size
        if run_config.learning_rate:
            args.learning_rate = run_config.learning_rate
        if run_config.eval_every:
            args.eval_every = run_config.eval_every
        print(f"[*] Created completion trackers for {len(completion_trackers)} stages")
        tracker_preview = list(completion_trackers.items())[:8]
        for stage_id, tracker in tracker_preview:
            mode_info = f"mode={tracker.mode}, target={tracker.target}"
            if tracker.timeout_steps:
                mode_info += f", timeout={tracker.timeout_steps}"
            print(f"    {stage_id}: {mode_info}")
        if len(completion_trackers) > len(tracker_preview):
            print(f"    ... {len(completion_trackers) - len(tracker_preview)} more")

    # Load config from YAML if exists
    config = dict(config_override) if config_override is not None else load_config(args.config)

    # The Hydra entrypoint injects a fully resolved config and intentionally
    # parses no legacy CLI arguments. Mirror matching runtime keys back onto
    # argparse so older branches that still read `args.*` (resume, sampling,
    # eval cadence, checkpoint flags) obey the source-of-truth Hydra tree.
    if config_override is not None:
        for key, value in config.items():
            if hasattr(args, key):
                setattr(args, key, value)

    # Legacy mode preserves CLI > YAML > argparse-default precedence. Hydra
    # mode has already produced a complete resolved config and must not be
    # contaminated by legacy parser defaults.
    _cli_defaults = getattr(args, "cli_defaults", {})
    if config_override is None:
        for key, value in vars(args).items():
            if value is None or key in ["config", "no_wandb", "no_amp", "cli_defaults"]:
                continue
            if key in config and value == _cli_defaults.get(key):
                continue  # untouched default must not stomp the YAML
            config[key] = value

    # MORPH selects several fused paths at module-import time. Resolve the
    # environment from the final effective config before importing models.
    configure_model_runtime_environment(config)
    model_registry = get_model_registry()

    training_seed = int(config.get("seed", getattr(args, "seed", 42)))
    random.seed(training_seed)
    try:
        import numpy as np
        np.random.seed(training_seed % (2**32))
    except ImportError:
        pass
    torch.manual_seed(training_seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(training_seed)
    print(f"[*] Global training seed: {training_seed}")

    runtime_vocab_resolution = None
    if not args.dummy_data:
        runtime_vocab_resolution = maybe_resolve_runtime_compact_vocab(config, args, run_config)

    # Setup device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[*] Using device: {device}")
    # [VRAM] lines around eval and debug generation; writes nothing off CUDA.
    vram_probe = VramProbe(device)

    if device.type == "cuda":
        print(f"[*] GPU: {torch.cuda.get_device_name(0)}")
        print(f"[*] CUDA version: {torch.version.cuda}")

        # Performance optimizations
        torch.backends.cudnn.benchmark = True
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
        print("[*] Enabled: cudnn.benchmark, TF32 matmul, TF32 cudnn")

        # Check for Blackwell/SM 12.0 and enable FP8 hint
        capability = torch.cuda.get_device_capability(0)
        if capability[0] >= 12:
            print(f"[*] Detected SM {capability[0]}.{capability[1]} (Blackwell) - FP8 available")

        # Enable optimal SDPA backends and report. These three calls were the
        # whole body of the deleted enable_sdpa_backends helper;
        # they are inlined rather than dropped because they change which
        # attention kernel PyTorch selects, which is live training behaviour.
        torch.backends.cuda.enable_mem_efficient_sdp(True)
        torch.backends.cuda.enable_math_sdp(True)
        torch.backends.cuda.enable_flash_sdp(True)

        # Check for cuDNN SDPA (RTX 5090/Blackwell)
        cudnn_sdp = getattr(torch.backends.cuda, 'cudnn_sdp_enabled', lambda: False)()
        cudnn_env = os.environ.get("TORCH_CUDNN_SDPA_ENABLED", "0") == "1"

        print(f"[*] Attention backends: Flash={torch.backends.cuda.flash_sdp_enabled()}, "
              f"MemEfficient={torch.backends.cuda.mem_efficient_sdp_enabled()}, "
              f"cuDNN_SDPA={cudnn_sdp or cudnn_env}")

    # Create model
    print("\n[*] Creating model...")
    # No config file carries a model name, so whatever default sits on --model
    # decides the architecture for every invocation that omits the flag. The
    # previous default named a model this cleanup deletes, and substituting a
    # different one silently would build an architecture nobody asked for.
    model_type = config.get("model", args.model)
    if not model_type:
        raise ValueError(
            "no model selected: pass --model, or set `model:` in the config. "
            f"Registered: {sorted(model_registry.list_models())}"
        )
    print(f"[*] Model type: {model_type} (available: {model_registry.list_models()})")

    # Get model config from YAML or CLI args
    vocab_size = config.get("vocab_size", args.vocab_size)
    d_model = config.get("d_model", args.d_model)
    n_heads = config.get("n_heads", args.n_heads)
    n_layers = config.get("n_layers", args.n_layers)
    d_ff = config.get("d_ff", d_model * 4)
    max_seq_len = config.get("max_seq_len", args.max_seq_len)
    window_size = config.get("window_size", args.window_size)
    n_persistent = config.get("n_persistent", 16)
    use_block_sparse = config.get("use_block_sparse", True)

    print(f"[*] Model config: vocab={vocab_size}, d_model={d_model}, heads={n_heads}, layers={n_layers}")
    print(f"[*] Attention config: max_seq={max_seq_len}, window={window_size}, persistent={n_persistent}")

    # morph_seed structural config → factory (depth/channel_dims/quant/etc.
    # are factory-only defaults otherwise). See module-level helper. This
    # MUST also be applied at the vocab-resize rebuild below, which is the
    # model that actually trains under the CompactTokenizer. hf_causal_lm
    # takes its source (hf_model_id, hf_revision, ...) the same way.
    morph_seed_kwargs = _model_family_kwargs(model_type, config)
    if morph_seed_kwargs:
        print(f"[*] {model_type} fields from config: {morph_seed_kwargs}")

    # Create model via registry
    # Pass all config parameters - ModelRegistry filters to the fields its
    # selected factory declares.
    model = model_registry.create(
        model_type,
        vocab_size=vocab_size,
        d_model=d_model,
        n_heads=n_heads,
        n_layers=n_layers,
        d_ff=d_ff,
        max_seq_len=max_seq_len,
        window_size=window_size,
        n_persistent=n_persistent,
        use_block_sparse=use_block_sparse,
        block_size=64,
        causal=True,
        dropout=float(config.get("dropout", 0.0)),
        attention_dropout=0.0,
        tie_weights=_config_bool(config, "tie_weights", default=True),
        gradient_checkpointing=args.gradient_checkpointing,
        device=str(device),
        # morph_seed structural fields (empty dict for every other family)
        **morph_seed_kwargs,
    )

    print_model_summary(model)

    # Optional: compile model for faster training
    if args.compile and hasattr(torch, "compile"):
        print("[*] Compiling model with torch.compile (mode=reduce-overhead)...")
        # reduce-overhead uses CUDA graphs for lower kernel launch overhead
        model = torch.compile(model, mode="reduce-overhead")

    # Create optimizers
    base_lr = config.get("learning_rate", args.learning_rate)
    max_steps = config.get("max_steps", args.max_steps)
    warmup_steps = config.get("warmup_steps", args.warmup_steps)
    use_lr_scheduler = config.get("use_lr_scheduler", args.use_lr_scheduler)
    # The memory-MLP exclusion filter that used to sit here selected against
    # 'neural_memory.memory_mlp', a parameter name no remaining model family
    # produces, so taking every parameter is the same set in the same order.
    model_params = list(model.parameters())
    print(f"[*] Optimizer params: {sum(p.numel() for p in model_params):,}")

    gen_optimizer = create_generator_optimizer(
        model_params,
        config=config,
        learning_rate=base_lr,
        weight_decay=config.get("weight_decay", args.weight_decay),
    )

    # Create LR scheduler for generator
    if use_lr_scheduler:
        gen_scheduler = create_lr_scheduler(
            optimizer=gen_optimizer,
            warmup_steps=warmup_steps,
            total_steps=max_steps,
            min_lr_ratio=config.get("min_lr_ratio", args.min_lr_ratio),
        )
        # Suppress the false-positive warning about scheduler.step() before optimizer.step()
        # In our training loop, optimizer.step() is always called before scheduler.step()
        # but PyTorch's internal check can trigger on the first iteration
        warnings.filterwarnings(
            "ignore",
            message=".*Detected call of `lr_scheduler.step\\(\\)` before `optimizer.step\\(\\)`.*",
            category=UserWarning,
        )
        print(f"[*] Using LR scheduler: warmup={warmup_steps}, total={max_steps}, min_ratio={args.min_lr_ratio}")
    else:
        gen_scheduler = None
        print("[*] LR scheduler disabled")

    # Create grad scaler for AMP
    use_amp = config.get("use_amp", args.use_amp) and device.type == "cuda"
    # BUG FIX (2026-02-07): GradScaler is designed for fp16 (max 65504) where overflow
    # is common. With bf16 (max ~3.4e38, same exponent as float32), overflow never occurs,
    # so the scaler doubles every 2000 steps without bound. At scale 2^50+, unscaled
    # gradients for small-magnitude params (like memory MLP at norm ~1.5) underflow to
    # zero in float32, while weight_decay still applies → params decay to exact zero.
    # This killed neural memory MLP between steps 60k-70k in overnight training.
    # bf16 does NOT need loss scaling. Disable GradScaler entirely.
    grad_scaler = None
    print(f"[*] Using AMP: {use_amp} (dtype=bfloat16, no GradScaler — bf16 doesn't need loss scaling)")

    # Teacher forcing is the only mode. A config that still asks for the
    # adversarial path must say so out loud rather than be silently downgraded.
    if _config_bool(config, "enabled", default=False):
        raise ValueError(
            "config key teacher_forcing.enabled=true selects the adversarial "
            "training path, which has been removed. Set it to false; the second "
            "network, the free-running pass and the adversarial loss no longer "
            "exist."
        )
    print("[*] Forcing mode: teacher forcing")

    tf_config = TeacherForcingConfig(
        enabled=False,
        max_grad_norm=config.get("max_grad_norm", 1.0),
        # Sharp logits mode (focal loss + margin loss)
        sharp_logits=config.get("sharp_logits", args.sharp_logits),
        focal_gamma=config.get("focal_gamma", args.focal_gamma),
        margin=config.get("margin", args.margin),
        margin_lambda=config.get("margin_lambda", args.margin_lambda),
    )

    if args.sharp_logits:
        print(f"[*] Sharp Logits Mode: ENABLED")
        print(f"    Focal gamma: {args.focal_gamma}")
        print(f"    Margin: {args.margin}")
        print(f"    Margin lambda: {args.margin_lambda}")

    # Create trainer
    trainer = TeacherForcingTrainer(
        config=tf_config,
        generator=model,
        gen_optimizer=gen_optimizer,
        grad_scaler=grad_scaler,
    )

    # Resume from checkpoint if specified
    start_step = 0
    resume_extra_state: Dict[str, Any] = {}
    if args.resume:
        print(f"[*] Resuming from checkpoint: {args.resume}")
        runtime_vocab_size = (
            config.get("_runtime_compact_vocab_size")
            if model_type == "morph_seed"
            else None
        )
        resume_extra_state = trainer.load_checkpoint(
            args.resume,
            runtime_optimizer_name=config.get("optimizer_name", "adamw"),
            optimizer_resume_policy=config.get(
                "optimizer_resume_policy", "strict"
            ),
            runtime_compact_vocab_size=runtime_vocab_size,
            runtime_vocab_init=str(config.get("_runtime_compact_vocab_init", "mean")),
        )
        start_step = trainer.global_step
        print(f"[*] Resumed at step {start_step}")

        # Recreate LR scheduler at the correct position
        # Without this, the scheduler restarts warmup from step 0 on every resume,
        # causing LR to drop to near-zero then ramp back up (degeneration risk)
        if gen_scheduler is not None and start_step > 0:
            gen_scheduler = create_lr_scheduler(
                optimizer=gen_optimizer,
                warmup_steps=warmup_steps,
                total_steps=max_steps,
                min_lr_ratio=config.get("min_lr_ratio", args.min_lr_ratio),
            )
            # Jump scheduler to correct position: set last_epoch so next step()
            # computes LR for the resumed step. LambdaLR increments last_epoch
            # before computing, so set to start_step - 1.
            gen_scheduler.last_epoch = start_step - 1
            gen_scheduler._step_count = start_step
            # Apply the correct LR
            gen_scheduler.step()
            resumed_lr = gen_scheduler.get_last_lr()[0]
            print(f"[*] LR scheduler resumed at step {start_step}, LR={resumed_lr:.6e}")

    # Resolve WandB project. Precedence: explicit CLI --wandb-project >
    # run-config wandb_project > model-config YAML wandb.project > argparse default.
    # (Historically the YAML/run-config values were loaded but never reached
    # wandb.init — only the CLI flag did. This wires them live.)
    _wandb_default = _cli_defaults.get("wandb_project")
    effective_wandb_project = args.wandb_project
    if args.wandb_project == _wandb_default:  # CLI flag not explicitly set
        if run_config is not None and run_config.wandb_project:
            effective_wandb_project = run_config.wandb_project
            print(f"[*] WandB project from run config: {effective_wandb_project}")
        elif config.get("wandb_project"):
            effective_wandb_project = config["wandb_project"]
            print(f"[*] WandB project from model config: {effective_wandb_project}")

    # Initialize WandB
    if not args.no_wandb:
        effective_runtime_config = {
            "model_type": model_type,
            "vocab_size": config.get("vocab_size", args.vocab_size),
            **_logged_model_shape(model, config, args),
            "num_parameters": int(sum(p.numel() for p in model.parameters())),
            "batch_size": config.get("batch_size", args.batch_size),
            "seq_len": config.get("seq_len", args.seq_len),
            "learning_rate": config.get("learning_rate", args.learning_rate),
            "use_amp": use_amp,
            "wandb_project": effective_wandb_project,
            "optimizer_runtime_class": config.get("optimizer_name", "adamw"),
        }
        if resolved_config_override is not None:
            wandb_config = dict(resolved_config_override)
            wandb_config["runtime_effective_flat_config"] = dict(config)
            wandb_config["runtime_effective"] = effective_runtime_config
        else:
            wandb_config = effective_runtime_config
        init_wandb(
            project=effective_wandb_project,
            run_name=config.get("wandb_run_name") or args.wandb_run_name,
            config=wandb_config,
            tags=config.get("wandb_tags"),
            entity=config.get("wandb_entity"),
        )

    # Create data source (curriculum or dummy)
    print("\n[*] Creating data source...")
    use_curriculum = not args.dummy_data

    if use_curriculum:
        # Real curriculum-based training
        sampler, tokenizer, effective_vocab_size, curriculum_state = create_curriculum_training_system(
            config, args, device, run_config=run_config
        )

        # Check if vocab size mismatch - need to recreate model
        if effective_vocab_size != model.vocab_size:
            print(f"[*] Vocab size mismatch: model={model.vocab_size}, tokenizer={effective_vocab_size}")
            print(f"[*] Recreating model with correct vocab size...")

            # Recreate model via registry with updated vocab size
            # Use generic kwargs that work with any model type
            model_kwargs = {
                "vocab_size": effective_vocab_size,
                "d_model": d_model,
                "n_heads": n_heads,
                "n_layers": n_layers,
                "d_ff": d_ff,
                "max_seq_len": max_seq_len,
                "window_size": window_size,
                "n_persistent": n_persistent,
                "use_block_sparse": use_block_sparse,
                "block_size": 64,
                "causal": True,
                "dropout": float(config.get("dropout", 0.0)),
                "attention_dropout": 0.0,
                "tie_weights": _config_bool(config, "tie_weights", default=True),
                "gradient_checkpointing": args.gradient_checkpointing,
                "device": str(device),
                # THE fix: forward morph_seed structural overrides (depth etc.)
                # to the rebuild too. Without this the vocab-resize rebuild fell
                # back to factory defaults (e.g. n_prelude=4), silently ignoring
                # the config's depth — this is the model that actually trains.
                # hf_causal_lm: the same pretrained source, grown to the
                # tokenizer's vocabulary.
                **_model_family_kwargs(model_type, config),
            }
            model = model_registry.create(model_type, **model_kwargs)
            _msk = _model_family_kwargs(model_type, config)
            if _msk:
                print(f"[*] {model_type} fields (rebuild): {_msk}")

            # Recreate optimizer with new model parameters. Same note as the
            # initial creation: the old 'neural_memory.memory_mlp' filter
            # selects nothing in any remaining model family.
            model_params = list(model.parameters())

            gen_optimizer = create_generator_optimizer(
                model_params,
                config=config,
                learning_rate=base_lr,
                weight_decay=config.get("weight_decay", args.weight_decay),
            )
            if use_lr_scheduler:
                gen_scheduler = create_lr_scheduler(
                    optimizer=gen_optimizer,
                    warmup_steps=warmup_steps,
                    total_steps=max_steps,
                    min_lr_ratio=config.get("min_lr_ratio", args.min_lr_ratio),
                )

            # Recreate trainer with new model and optimizer
            trainer = TeacherForcingTrainer(
                config=tf_config,
                generator=model,
                gen_optimizer=gen_optimizer,
                grad_scaler=grad_scaler,
            )
            print(f"[*] Model recreated with vocab_size={effective_vocab_size}")

            # CRITICAL: Reload checkpoint into recreated model
            if args.resume:
                print(f"[*] Reloading checkpoint into recreated model...")
                runtime_vocab_size = (
                    config.get("_runtime_compact_vocab_size")
                    if model_type == "morph_seed"
                    else None
                )
                resume_extra_state = trainer.load_checkpoint(
                    args.resume,
                    load_optimizer=False,
                    runtime_optimizer_name=config.get(
                        "optimizer_name", "adamw"
                    ),
                    optimizer_resume_policy=config.get(
                        "optimizer_resume_policy", "strict"
                    ),
                    runtime_compact_vocab_size=runtime_vocab_size,
                    runtime_vocab_init=str(config.get("_runtime_compact_vocab_init", "mean")),
                )
                start_step = trainer.global_step
                print(f"[*] Checkpoint reloaded at step {start_step}")

        # A pretrained start point (hf_causal_lm) must be the one the Spec 02
        # §2.4 identity gate passed; its manifest goes to the checkpoint dir
        # and the wandb config. No-op for models built from scratch.
        _write_model_manifest(config, model, args)

        # Tool rows train whole (Spec 02 §7.3): refuse to start when the model
        # cannot hold the longest one, instead of failing mid-run in forward.
        if sampler.config.tool_pool is not None:
            context_limit = _model_context_limit(model)
            if sampler.config.tool_pool.max_tokens > context_limit:
                raise ValueError(
                    f"longest tool row is {sampler.config.tool_pool.max_tokens} tokens but the "
                    f"model context is {context_limit} (max_seq_len); tool rows are never "
                    "truncated, so raise max_seq_len or admit shorter records"
                )
            print(
                f"[*] Tool rows fit the model context: longest "
                f"{sampler.config.tool_pool.max_tokens} <= {context_limit}"
            )

        from olympiad_data.training.token_budget import TokenBudgetState

        token_budget_state = TokenBudgetState(
            target_stage1_tokens=int(config.get("stage1_target_nonpad_tokens", 1))
        )
        if resume_extra_state:
            if "curriculum_state" in resume_extra_state:
                curriculum_state.load_state_dict(resume_extra_state["curriculum_state"])
            if "sampler_state" in resume_extra_state:
                sampler.load_state_dict(resume_extra_state["sampler_state"])
            if "token_budget_state" in resume_extra_state:
                token_budget_state.load_state_dict(
                    resume_extra_state["token_budget_state"]
                )
            # If the checkpoint's active stage was restructured away (e.g. a bundle
            # split into warmup + per-substage stages) and the launch supplies an
            # explicit redirect (run.resume_from_stage) that IS in the new schedule,
            # honor it instead of failing the guard below — keeps learned weights.
            # MUST run AFTER sampler.load_state_dict: the sampler's current_stage
            # setter re-syncs curriculum_state.current_stage from the checkpoint's
            # (now-absent) bundle stage, so redirecting earlier would be clobbered.
            redirect = getattr(run_config, "resume_from_stage", None)
            restored_stage_id = str(curriculum_state.current_stage)
            redirect_to = resolve_resume_stage_redirect(
                redirect, restored_stage_id, completion_trackers
            )
            if redirect_to is not None:
                print(
                    f"[!] Checkpoint active stage {restored_stage_id!r} absent "
                    f"from runtime schedule; honoring run.resume_from_stage -> "
                    f"{redirect_to!r}"
                )
                redirect_stage = parse_stage_id(redirect_to)
                # Set through the sampler so sampler._current_stage AND
                # curriculum_state.current_stage stay in sync.
                sampler.current_stage = redirect_stage
                curriculum_state.current_stage = redirect_stage
            restored_trackers = resume_extra_state.get("completion_trackers", {})
            completion_policy_updates = []
            # A checkpoint carries a tracker for every stage in the schedule it was
            # saved under. When the schedule is intentionally restructured (e.g. a
            # bundle stage split into per-substage stages), the old bundle's tracker
            # has no runtime home. Dropping such an orphaned tracker is safe — that
            # stage will not be trained — so warn and skip rather than hard-fail.
            # BUT if the stage we are actually resuming INTO is the one that vanished,
            # the resume is genuinely broken: raise. This still catches the dangerous
            # case of pointing a resume at an entirely wrong schedule.
            resumed_stage_id = str(curriculum_state.current_stage)
            orphaned_trackers = [
                stage_id
                for stage_id in restored_trackers
                if stage_id not in completion_trackers
            ]
            if resumed_stage_id in orphaned_trackers:
                raise ValueError(
                    f"cannot resume: checkpoint's active stage {resumed_stage_id!r} "
                    f"is absent from the runtime schedule (schedule/checkpoint mismatch)"
                )
            if orphaned_trackers:
                print(
                    "[!] Dropping "
                    f"{len(orphaned_trackers)} checkpoint completion tracker(s) absent "
                    f"from the runtime schedule (restructured away): "
                    f"{', '.join(sorted(orphaned_trackers))}"
                )
            for stage_id, tracker_state in restored_trackers.items():
                if stage_id not in completion_trackers:
                    continue
                runtime_tracker = completion_trackers[stage_id]
                checkpoint_policy = (
                    tracker_state.get("mode"),
                    tracker_state.get("target"),
                    tracker_state.get("timeout_steps"),
                )
                runtime_policy = (
                    runtime_tracker.mode,
                    runtime_tracker.target,
                    runtime_tracker.timeout_steps,
                )
                runtime_tracker.load_progress_state_dict(tracker_state)
                if checkpoint_policy != runtime_policy:
                    completion_policy_updates.append(
                        (stage_id, checkpoint_policy, runtime_policy)
                    )
            if completion_policy_updates:
                current_stage_id = str(curriculum_state.current_stage)
                current_update = next(
                    (
                        update
                        for update in completion_policy_updates
                        if update[0] == current_stage_id
                    ),
                    completion_policy_updates[0],
                )
                print(
                    "[*] Runtime completion policy overrides checkpoint policy: "
                    f"{len(completion_policy_updates)} stage tracker(s); "
                    f"current stage {current_update[0]} "
                    f"{current_update[1]} -> {current_update[2]}"
                )
            print(
                "[*] Restored curriculum data state: "
                f"stage={curriculum_state.current_stage}, "
                f"stage1_tokens={token_budget_state.stage1_nonpad_tokens}, "
                f"global_tokens={token_budget_state.global_nonpad_tokens}"
            )

        # Create async data loader for high GPU utilization
        # This prefetches batches in background threads while GPU trains
        num_workers = config.get("num_workers", args.num_workers)
        prefetch_count = config.get("prefetch_count", args.prefetch_count)
        pin_memory = not args.no_pin_memory and device.type == "cuda"

        # Capture the exact consumed state before workers advance the live
        # sampler into their prefetch queue. This is the step-0 checkpoint and
        # the rollback point for a boundary before any GPU batch is consumed.
        initial_consumed_sampler_state = sampler.state_dict()


        # Create answer-aware token weighter and set vocab mask on trainer
        # Create answer-aware token weighter for per-token loss weighting
        # This weights tokens inside <|A|>...<|/A|> tags much higher than format tokens
        # to prevent false convergence where loss=0 but answers are wrong
        from olympiad_data.training.answer_weighter import AnswerTokenWeighter

        answer_weight = config.get("answer_weight", 5.0)
        tool_answer_weight = float(config.get("tool_answer_weight", answer_weight))
        record_format = sampler.shard_manager.formatter.record_format
        answer_weighter = AnswerTokenWeighter(
            tokenizer,
            answer_weight=answer_weight,
            default_weight=1.0,
            tool_answer_weight=tool_answer_weight,
            answer_span="tags" if record_format is None else "offsets",
        )
        print(
            f"[*] Answer token weighter: answer_weight={answer_weight}, "
            f"tool_answer_weight={tool_answer_weight}, default_weight=1.0"
        )
        if record_format is None:
            print(f"    Answer tag IDs: <|A|>={answer_weighter.answer_start_id}, <|/A|>={answer_weighter.answer_end_id}")
        else:
            print(f"    Answer span: {record_format.config.answer_wrapper} content by character offsets")
        trainer.set_token_weighter(answer_weighter)

        # Set vocab mask on trainer for constrained output
        vocab_mask = sampler.shard_manager.get_vocab_mask(device)
        if vocab_mask is not None:
            trainer.set_vocab_mask(vocab_mask)

        # Token-budget batching scales each batch's backward loss by its share
        # of the window's loss-normalizer mass, computed on the loader thread
        # with the trainer's own weighter. It must be in place before any
        # worker plans a window, so the async loader starts after this.
        if sampler.dynamic_batching_enabled:
            sampler.set_loss_mass_fn(trainer.loss_mass_fn())

        if num_workers > 0:
            async_loader = AsyncCurriculumLoader(
                sampler=sampler,
                batch_size=config.get("batch_size", args.batch_size),
                prefetch_count=prefetch_count,
                num_workers=num_workers,
                pin_memory=pin_memory,
            )
            print(f"[*] Async data loading: workers={num_workers}, prefetch={prefetch_count}, pin_memory={pin_memory}")
        else:
            async_loader = None
            print("[*] Synchronous data loading (num_workers=0)")

        dataloader = None  # Handled by async_loader or sampler
    else:
        # Dummy data for testing
        sampler = None
        curriculum_state = None  # No curriculum state for dummy data
        tokenizer = None
        dataloader = create_dummy_dataloader(
            batch_size=config.get("batch_size", args.batch_size),
            seq_len=config.get("seq_len", args.seq_len),
            vocab_size=config.get("vocab_size", args.vocab_size),
            device=device,
        )
        token_budget_state = None

    # Create checkpoint directory (even with --nocheckpoint, user may opt to save on exit)
    checkpoint_dir = Path(config.get("checkpoint_dir", args.checkpoint_dir))
    checkpoint_dir.mkdir(parents=True, exist_ok=True)

    # Setup graceful shutdown
    killer = GracefulKiller(nocheckpoint=args.nocheckpoint)

    if args.nocheckpoint:
        print("[*] Checkpointing DISABLED (--nocheckpoint). Will prompt on Ctrl+C.")

    # Training loop
    print("\n" + "=" * 60)
    print("Starting training...")
    print("=" * 60)

    max_steps = config.get("max_steps", args.max_steps)
    log_every = config.get("log_every", args.log_every)
    save_every = config.get("save_every", args.save_every)
    checkpoint_keep_last = int(config.get("checkpoint_keep_last", 5))
    checkpoint_keep_every_steps = int(
        config.get("checkpoint_keep_every_steps", 100_000)
    )
    batch_size = config.get("batch_size", args.batch_size)
    grad_accum_steps = config.get("gradient_accumulation", args.gradient_accumulation)
    if grad_accum_steps > 1:
        print(f"[*] Gradient accumulation: {grad_accum_steps} steps (effective batch size: {batch_size * grad_accum_steps})")

    data_iter = iter(dataloader) if dataloader is not None else None
    step = start_step
    running_loss = 0.0
    # Batch shape over the current log window, from CPU-side batch tensors
    # (no GPU sync). With token-budget batching B and T vary per step.
    batch_shape_window = {"batches": 0, "records": 0, "real_tokens": 0, "padded_tokens": 0}
    start_time = time.time()
    last_consumed_sampler_state = (
        initial_consumed_sampler_state if sampler is not None else None
    )
    milestone_eval_config = (
        dict(config.get("stage1_milestone_eval", {})) if use_curriculum else {}
    )
    milestone_eval_enabled = bool(milestone_eval_config.get("enabled", False))
    milestone_eval_tokens = [
        int(value) for value in milestone_eval_config.get("token_milestones", [])
    ]
    completed_stage1_eval_milestones = set(
        int(value)
        for value in (
            resume_extra_state.get("completed_stage1_eval_milestones", [])
            if resume_extra_state
            else []
        )
    )
    stage1_checkpoint_interval = int(
        config.get("stage1_checkpoint_every_tokens", 0)
    )
    stage1_checkpoint_milestones = (
        list(
            range(
                stage1_checkpoint_interval,
                int(config.get("stage1_target_nonpad_tokens", 0)) + 1,
                stage1_checkpoint_interval,
            )
        )
        if stage1_checkpoint_interval > 0
        else []
    )
    completed_stage1_checkpoint_milestones = set(
        int(value)
        for value in (
            resume_extra_state.get("completed_stage1_checkpoint_milestones", [])
            if resume_extra_state
            else []
        )
    )

    def _checkpoint_extra_state() -> Dict[str, Any]:
        if not use_curriculum:
            return {}
        return {
            "curriculum_state": curriculum_state.state_dict(),
            "sampler_state": last_consumed_sampler_state,
            "token_budget_state": token_budget_state.state_dict(),
            "completion_trackers": {
                stage_id: tracker.to_dict()
                for stage_id, tracker in completion_trackers.items()
            },
            "completed_stage1_eval_milestones": sorted(
                completed_stage1_eval_milestones
            ),
            "completed_stage1_checkpoint_milestones": sorted(
                completed_stage1_checkpoint_milestones
            ),
            "resolved_training_config": resolved_config_override,
        }

    def _save_stage1_token_checkpoint(milestone: int) -> None:
        """Persist exact Stage 1 data/optimizer state without running evaluation."""
        checkpoint_path = (
            checkpoint_dir / f"stage1_tokens_{milestone:09d}_step_{step}.pt"
        )
        completed_stage1_checkpoint_milestones.add(int(milestone))
        try:
            trainer.save_checkpoint(
                str(checkpoint_path), extra_state=_checkpoint_extra_state()
            )
        except BaseException:
            completed_stage1_checkpoint_milestones.discard(int(milestone))
            raise
        progress_bar.write(
            f"[*] Stage 1 token checkpoint {milestone:,}: {checkpoint_path}"
        )

    def _run_stage1_milestone_eval(milestone: int) -> None:
        """Checkpoint, run all suites sequentially, then seal completion."""
        runner = Path(str(milestone_eval_config["runner"])).resolve()
        if not runner.is_file():
            raise FileNotFoundError(f"Stage 1 milestone runner not found: {runner}")
        checkpoint_path = (
            checkpoint_dir
            / f"stage1_tokens_{milestone:09d}_step_{step}.pt"
        )
        frozen_eval_path = (
            checkpoint_dir
            / f"stage1_tokens_{milestone:09d}_eval_config.yaml"
        )
        effective_eval = dict(milestone_eval_config)
        effective_eval["checkpoint"] = str(checkpoint_path.resolve())
        effective_eval["milestone_tokens"] = int(milestone)
        effective_eval["frozen_config"] = None
        frozen_eval_path.write_text(
            yaml.safe_dump(effective_eval, sort_keys=False), encoding="utf-8"
        )

        # Save before evaluation. If any suite fails, this checkpoint remains
        # retryable because the milestone is not marked completed until every
        # child exits zero.
        completed_stage1_checkpoint_milestones.add(int(milestone))
        trainer.save_checkpoint(
            str(checkpoint_path), extra_state=_checkpoint_extra_state()
        )
        progress_bar.write(
            f"[*] Stage 1 milestone {milestone:,}: running locked eval suites"
        )
        subprocess.run(
            [
                sys.executable,
                str(runner),
                f"frozen_config={frozen_eval_path.resolve()}",
            ],
            cwd=Path(__file__).resolve().parents[1],
            check=True,
        )
        completed_stage1_eval_milestones.add(int(milestone))
        # Rewrite the same checkpoint with the completion marker so an exact
        # resume cannot duplicate a successfully completed expensive eval.
        trainer.save_checkpoint(
            str(checkpoint_path), extra_state=_checkpoint_extra_state()
        )
        if not args.no_wandb:
            import wandb
            wandb.log(
                {
                    "stage1_eval/milestone_complete": 1,
                    "stage1_eval/milestone_tokens": int(milestone),
                },
                step=step,
            )

    # End-of-sequence position tracking for analyzing generation patterns
    eos_position_ema = None  # Initialized on first sample
    eos_ema_decay = 0.99  # EMA decay rate

    # Initialize progress bar (uses tqdm for TTY, falls back to line printing for files)
    progress_bar = TrainingProgressBar(
        total_steps=max_steps,
        start_step=start_step,
        log_every=log_every,
        disable=args.no_progress_bar,
        stage_sequence=run_config.stage_ids if run_config is not None else None,
    )

    def _restore_consumed_sampler_boundary() -> Dict[str, Any]:
        """Undo speculative prefetch through the in-process sampler path."""
        rollback_report = sampler.restore_live_state(last_consumed_sampler_state)
        progress_bar.write(
            "[*] Data rollback: "
            f"reused={rollback_report.get('reused_shards', 0)}, "
            f"regenerated={rollback_report.get('regenerated_shards', 0)}, "
            f"removed_speculative={rollback_report.get('removed_speculative_shards', 0)}, "
            f"waited_futures={rollback_report.get('waited_futures', 0)}, "
            f"elapsed={rollback_report.get('elapsed_ms', 0.0):.1f}ms"
        )
        return rollback_report

    if (
        milestone_eval_enabled
        and 0 in milestone_eval_tokens
        and 0 not in completed_stage1_eval_milestones
        and token_budget_state.stage1_nonpad_tokens == 0
    ):
        _run_stage1_milestone_eval(0)

    # A failed child evaluator leaves a checkpoint taken after the token
    # boundary but before its completion marker. Resume must retry that due
    # milestone even when max_steps has already been reached and no further
    # training batch will cross the boundary again.
    if milestone_eval_enabled:
        for due_milestone in milestone_eval_tokens:
            if (
                due_milestone > 0
                and due_milestone <= token_budget_state.stage1_nonpad_tokens
                and due_milestone not in completed_stage1_eval_milestones
            ):
                _run_stage1_milestone_eval(due_milestone)

    # If the final Stage 1 evaluator failed after the token-budget checkpoint,
    # the resumed tracker is already complete. Cross the boundary now, without
    # consuming an extra Stage 1 optimizer batch merely to revisit graduation
    # logic at the end of the loop.
    stage1_stage_id = str(config.get("auxiliary_stage1_stage_id", ""))
    stage1_tracker = completion_trackers.get(stage1_stage_id)
    if (
        use_curriculum
        and run_config is not None
        and str(curriculum_state.current_stage) == stage1_stage_id
        and stage1_tracker is not None
        and stage1_tracker.check().is_complete
        and not args.no_graduation
    ):
        old_stage = curriculum_state.current_stage
        new_stage = advance_curriculum_stage_for_run_config(
            curriculum_state, run_config
        )
        if new_stage is None:
            raise RuntimeError(
                "Stage 1 completion unexpectedly reached the end of the run config"
            )
        if async_loader is not None:
            async_loader.shutdown()
            _restore_consumed_sampler_boundary()
        sampler.set_stage(new_stage)
        last_consumed_sampler_state = sampler.state_dict()
        if async_loader is not None:
            async_loader = AsyncCurriculumLoader(
                sampler=sampler,
                batch_size=batch_size,
                prefetch_count=prefetch_count,
                num_workers=num_workers,
                pin_memory=pin_memory,
            )
        if device.type == "cuda":
            gc.collect()
            torch.cuda.empty_cache()
        progress_bar.write(
            "[*] Recovered completed Stage 1 boundary without an extra "
            f"optimizer batch: {old_stage} -> {new_stage}"
        )
        if not args.no_wandb:
            import wandb
            wandb.log(
                {
                    "curriculum/graduation": 1,
                    "curriculum/old_stage": str(old_stage),
                    "curriculum/new_stage": str(new_stage),
                    "curriculum/graduation_step": step,
                    "curriculum/recovered_boundary": 1,
                },
                step=step,
            )

    # =========================================================
    # Training Mode Setup (--fast-mode / --hyper-mode)
    # =========================================================
    # Forcing mode: "teacher" is the only mode (ground truth input during training).

    start_stage = resolve_effective_start_stage(config, args, run_config)

    # Parse end stage if provided (--end-stage)
    end_stage: StageId | None = None
    if args.end_stage is not None:
        end_stage = parse_stage_id(args.end_stage)
        print(f"[*] End stage set: training will stop before stage {end_stage}")
        # Validate that end_stage > start_stage
        if stage_to_numeric(end_stage) <= stage_to_numeric(start_stage):
            raise ValueError(
                f"End stage ({end_stage}) must be greater than start stage ({start_stage})"
            )

    # Teacher forcing is the only mode. The variable stays because the progress
    # display and the wandb metrics report it.
    current_forcing_mode = "teacher"
    trainer.config.enabled = False
    print("[*] Standard mode: teacher forcing throughout training")

    # Re-assert the fused AdamW path after ALL checkpoint loading. torch's
    # optimizer.load_state_dict() copies saved param-group hyperparameters over
    # the freshly built ones, silently reverting `fused` to whatever the
    # checkpoint stored (None for pre-fused/foreach checkpoints) — which would
    # negate the fused CUDA kernel on every resume and quietly restore the ~21%
    # per-param Python bias-correction cost. Re-apply the configured intent to
    # the optimizer the trainer actually steps. adamw-only: the custom
    # adamw-only guard: other optimizer families manage their own param groups.
    # See create_generator_optimizer for the perf rationale.
    if str(config.get("optimizer_name", "adamw")).lower() == "adamw":
        _fused_intent = _config_bool(config, "optimizer_fused", default=True)
        for _pg in gen_optimizer.param_groups:
            _pg["fused"] = _fused_intent
            if _fused_intent:
                # The fused CUDA kernel requires state['step'] on the param's
                # device, but the foreach path (and thus any pre-fused
                # checkpoint) stores it on CPU. Without this migration the first
                # fused step raises "state_steps is on cpu, different from other
                # tensors on cuda". Move each step tensor onto its param.
                for _p in _pg["params"]:
                    _st = gen_optimizer.state.get(_p)
                    if _st is not None:
                        _step = _st.get("step")
                        if isinstance(_step, torch.Tensor) and _step.device != _p.device:
                            _st["step"] = _step.to(_p.device)
        print(f"[*] AdamW fused path re-asserted post-resume: fused={_fused_intent}")

    # Flag to track if we've reached the end stage boundary
    reached_end_stage = False

    # Tool-channel evaluation (Spec 02 §8.1, C-13; Spec 03 T-211): one
    # PyExecutor for the whole run, created here and closed in the finally
    # below. Only a run with a tool pool has a tool channel to score.
    tool_eval_config = ToolEvalConfig.from_flat_config(config)
    tool_eval_executor = None
    if use_curriculum and sampler.config.tool_pool is not None:
        if not tool_eval_config.enabled:
            print("[*] Tool eval OFF (tool_eval_enabled=false)")
        else:
            if sampler.shard_manager.formatter.record_format is None:
                raise ValueError(
                    "tool eval reads tool records in the Spec 03 §3.1 shape, which needs "
                    "data.record_format.mode=think_boxed; this run is in tags mode. Set "
                    "trainer.tool_eval_enabled=false to train the tag-format pool unscored"
                )
            if sampler.config.tool_pool.holdout_modulus is None:
                raise ValueError(
                    "tool eval scores held-out tool rows, but the tool pool has no "
                    "holdout_modulus (curriculum.tool_pool.holdout_modulus / "
                    "tool_holdout_modulus); set one, or trainer.tool_eval_enabled=false"
                )
            from olympiad_data.tool_records.pyexec import PyExecutor
            from olympiad_data.training.wandb_logger import get_wandb_logger

            tool_eval_executor = PyExecutor(
                tool_eval_config.executor_workers,
                timeout=tool_eval_config.executor_timeout_s,
            )
            print(
                f"[*] Tool eval ON: every {config.get('eval_every', args.eval_every)} steps, "
                f"up to {tool_eval_config.rows_per_stage} held-out Python rows per eval member "
                f"(holdout_modulus={sampler.config.tool_pool.holdout_modulus}, "
                f"{sampler.config.tool_pool.total_heldout_rows} held-out rows in the pool), "
                f"cap {tool_eval_config.max_new_tokens} new tokens, batch {tool_eval_config.batch_size}; "
                f"PyExecutor {tool_eval_executor.workers} workers, {tool_eval_executor.timeout}s, "
                f"{tool_eval_executor.isolation}, env {tool_eval_executor.environment_digest}"
            )
            tool_eval_logger = get_wandb_logger()
            if tool_eval_logger is not None:
                tool_eval_logger.log_config({
                    "tool_eval": {
                        **tool_eval_config.as_dict(),
                        "executor_environment_digest": tool_eval_executor.environment_digest,
                        "executor": tool_eval_executor.digest_fields,
                    }
                })
    elif tool_eval_config.enabled:
        print("[*] Tool eval OFF: the run has no tool pool")

    training_error: Exception | None = None
    try:
        while step < max_steps and not killer.kill_now and not reached_end_stage:
            # Get next batch
            sampler_batch_for_metrics = None
            crossed_stage1_eval_milestones: list[int] = []
            crossed_stage1_checkpoint_milestones: list[int] = []
            if use_curriculum:
                if async_loader is not None:
                    # HIGH PERFORMANCE: Use async loader with prefetching
                    # Batch is already prepared and pinned in background threads
                    prefetched = async_loader.get_batch()
                    sampler_batch_for_metrics = prefetched

                    # Non-blocking GPU transfer (returns immediately, transfer via DMA)
                    batch = TrainingBatch(
                        input_ids=prefetched.input_ids.to(device, non_blocking=True),
                        target_ids=prefetched.labels.to(device, non_blocking=True),
                        attention_mask=prefetched.attention_mask.to(device, non_blocking=True),
                        loss_scale=prefetched.loss_scale,
                        tool_rows=(
                            None if prefetched.tool_rows is None
                            else prefetched.tool_rows.to(device, non_blocking=True)
                        ),
                        answer_mask=(
                            None if prefetched.answer_mask is None
                            else prefetched.answer_mask.to(device, non_blocking=True)
                        ),
                    )
                else:
                    # SYNCHRONOUS FALLBACK: Use curriculum sampler directly
                    # WARNING: This causes GPU starvation (low utilization)
                    sampler_batch = sampler.next_training_batch(batch_size)
                    sampler_batch_for_metrics = sampler_batch

                    # Convert SamplerBatch to TrainingBatch
                    batch = TrainingBatch(
                        input_ids=sampler_batch.input_ids.to(device),
                        target_ids=sampler_batch.labels.to(device),
                        attention_mask=sampler_batch.attention_mask.to(device),
                        loss_scale=sampler_batch.loss_scale,
                        tool_rows=(
                            None if sampler_batch.tool_rows is None
                            else sampler_batch.tool_rows.to(device)
                        ),
                        answer_mask=(
                            None if sampler_batch.answer_mask is None
                            else sampler_batch.answer_mask.to(device)
                        ),
                    )
            else:
                # Use dummy dataloader
                try:
                    batch = next(data_iter)
                except StopIteration:
                    data_iter = iter(dataloader)
                    batch = next(data_iter)

            # =================================================================
            # Gradient Accumulation Logic
            # =================================================================
            # When grad_accum_steps > 1:
            # - Accumulate gradients over N micro-batches before stepping
            # - micro_step tracks position within accumulation cycle (0 to N-1)
            # - Training loop handles zero_grad() at cycle start and step() at cycle end
            # - Effective batch size = batch_size * grad_accum_steps
            # =================================================================
            if grad_accum_steps > 1:
                # Determine micro-step position within accumulation cycle
                # micro_step = 0 means first step (zero grad), N-1 means last step (optimizer.step)
                micro_step = (trainer.global_step) % grad_accum_steps

                # Zero gradients at the start of each accumulation cycle
                if micro_step == 0:
                    trainer.zero_grad()

                # ALL micro-batches use accumulate_only=True (just backward, no step)
                # We handle optimizer.step() manually at cycle end
                metrics = trainer.train_step(
                    batch, use_amp=use_amp, accumulate_only=True
                )

                # On the final accumulation step, manually step the optimizers
                is_last_micro_step = (micro_step == grad_accum_steps - 1)
                if is_last_micro_step:
                    update_gen = metrics.get("update_gen", True)
                    gen_grad_norm, gen_step_info = trainer.step_optimizers(
                        update_gen=update_gen
                    )
                    # Update metrics with the actual grad norm from stepping
                    metrics["grad_norm_gen"] = gen_grad_norm
                    # step_optimizers returns whatever the optimizer's step()
                    # returns. Both optimizers we construct return None without a
                    # closure, and the DeepNested/spectral consumer that read this
                    # is deleted, so only store it if an optimizer ever starts
                    # returning something. train_step guards it the same way.
                    if gen_step_info is not None:
                        metrics["gen_step_info"] = gen_step_info
                step = trainer.global_step

            else:
                # No gradient accumulation - standard training step.
                metrics = trainer.train_step(batch, use_amp=use_amp)
                step = trainer.global_step

            if use_curriculum and sampler_batch_for_metrics is not None:
                stage1_active = (
                    str(curriculum_state.current_stage)
                    == str(config.get("auxiliary_stage1_stage_id", ""))
                )
                consumed_nonpad = int(
                    sampler_batch_for_metrics.attention_mask.sum().item()
                )
                batch_rows, batch_width = sampler_batch_for_metrics.attention_mask.shape
                batch_shape_window["batches"] += 1
                batch_shape_window["records"] += int(batch_rows)
                batch_shape_window["real_tokens"] += consumed_nonpad
                batch_shape_window["padded_tokens"] += int(batch_rows) * int(batch_width)
                stage1_tokens_before = token_budget_state.stage1_nonpad_tokens
                token_budget_state.update(
                    sampler_batch_for_metrics.attention_mask,
                    sampler_batch_for_metrics.labels,
                    source_names=sampler_batch_for_metrics.source_names,
                    source_roles=sampler_batch_for_metrics.source_roles,
                    stage1_active=stage1_active,
                )
                active_tracker = completion_trackers.get(
                    str(curriculum_state.current_stage)
                )
                if active_tracker is not None and active_tracker.mode == "token_budget":
                    active_tracker.record_tokens(consumed_nonpad)
                if active_tracker is not None and active_tracker.mode == "samples":
                    # Actual batch dimension (not tokens): variable/short final
                    # batches accumulate exactly, keeping data exposure invariant.
                    active_tracker.record_samples(
                        int(sampler_batch_for_metrics.attention_mask.shape[0])
                    )
                if isinstance(sampler_batch_for_metrics, PrefetchedBatch):
                    last_consumed_sampler_state = (
                        sampler_batch_for_metrics.sampler_state_after
                    )
                else:
                    last_consumed_sampler_state = sampler.state_dict()
                if stage1_active and milestone_eval_enabled:
                    from olympiad_data.training.token_budget import (
                        crossed_token_milestones,
                    )
                    crossed_stage1_eval_milestones = crossed_token_milestones(
                        stage1_tokens_before,
                        token_budget_state.stage1_nonpad_tokens,
                        milestone_eval_tokens,
                        completed_stage1_eval_milestones,
                    )
                if stage1_active and stage1_checkpoint_milestones:
                    from olympiad_data.training.token_budget import (
                        crossed_token_milestones,
                    )
                    crossed_stage1_checkpoint_milestones = crossed_token_milestones(
                        stage1_tokens_before,
                        token_budget_state.stage1_nonpad_tokens,
                        stage1_checkpoint_milestones,
                        completed_stage1_checkpoint_milestones,
                    )
            # Accumulate loss for logging - keep on GPU, defer .item() to log time
            loss_tensor = metrics["loss_gen"]
            if torch.is_tensor(loss_tensor):
                if not isinstance(running_loss, torch.Tensor):
                    running_loss = loss_tensor.clone()
                else:
                    running_loss += loss_tensor
            else:
                if isinstance(running_loss, torch.Tensor):
                    running_loss = running_loss.item() + loss_tensor
                else:
                    running_loss += loss_tensor

            # =================================================================
            # Graduation: Check completion criteria (run config or eval-based)
            # =================================================================
            # Record the PRIMARY loss (NLL/cross-entropy on tokens) for graduation tracking.
            # We use loss_nll (the pure language model loss) rather than loss_gen
            # which may include adversarial components.
            if use_curriculum and curriculum_state is not None:
                current_stage = curriculum_state.current_stage
                if torch.is_tensor(metrics["loss_nll"]):
                    nll_loss = metrics["loss_nll"].item()
                else:
                    nll_loss = metrics["loss_nll"]
                curriculum_state.record_loss(current_stage, nll_loss)
                curriculum_state.increment_step()

                # Check for completion tracker from run config
                current_stage_str = str(current_stage)
                completion_tracker = completion_trackers.get(current_stage_str)

                # Feed step and loss to completion tracker if it exists
                # The training loss is NOT a graduation signal: it mixes review
                # rows in and a memorised stream reaches any threshold. Loss mode
                # reads held-out losses (the held-out block after evaluation).
                if completion_tracker is not None:
                    completion_tracker.record_step(step)

                # Cheap token checkpoints and expensive benchmark milestones are
                # deliberately independent. If both land on the same boundary,
                # the evaluation checkpoint below owns the single save.
                for milestone in crossed_stage1_checkpoint_milestones:
                    if milestone not in crossed_stage1_eval_milestones:
                        _save_stage1_token_checkpoint(milestone)

                # Run milestone evaluation only after curriculum loss/step
                # bookkeeping is committed. A fail-closed checkpoint can then
                # resume without losing the optimizer step from curriculum
                # history, while still evaluating before Stage 1 graduation.
                for milestone in crossed_stage1_eval_milestones:
                    _run_stage1_milestone_eval(milestone)

                # Determine graduation criteria:
                # - If completion tracker exists: use its check() method
                # - Otherwise: use standard eval-based graduation from curriculum_state
                can_grad = False
                grad_reason = ""
                use_force_graduate = False  # Skip internal can_graduate() check

                if completion_tracker is not None:
                    # Use completion tracker from run config
                    result = completion_tracker.check()
                    if result.timed_out:
                        safe_stage = current_stage_str.replace("/", "_")
                        timeout_path = (
                            checkpoint_dir
                            / f"timeout_stage_{safe_stage}_step_{step}.pt"
                        )
                        timeout_criteria = (
                            run_config.get_stage_completion(current_stage_str)
                            if run_config is not None
                            and current_stage_str in run_config.stage_ids
                            else None
                        )
                        # --no-graduation pins the stage, so a cap cannot advance.
                        advance = (
                            timeout_criteria is not None
                            and timeout_criteria.on_timeout == "advance"
                            and not args.no_graduation
                        )
                        if advance:
                            # Step cap reached: the stage is NOT graduated. Record
                            # it (tracker state, ledger, wandb) and move on.
                            completion_tracker.mark_not_graduated(str(result.reason))
                            record_stage_outcome(
                                checkpoint_dir,
                                stage=current_stage_str,
                                outcome="not_graduated",
                                step=step,
                                reason=str(result.reason),
                                metadata=result.metadata,
                            )
                        if not args.nocheckpoint:
                            trainer.save_checkpoint(
                                str(timeout_path),
                                extra_state=_checkpoint_extra_state(),
                            )
                        if not advance:
                            raise RuntimeError(
                                "curriculum stage timed out without meeting its "
                                f"completion criterion: stage={current_stage_str}, "
                                f"reason={result.reason}, "
                                f"checkpoint={timeout_path if not args.nocheckpoint else 'disabled'}"
                            )
                        progress_bar.write(
                            f"[NOT GRADUATED] stage {current_stage_str}: {result.reason} "
                            f"(checkpoint {timeout_path if not args.nocheckpoint else 'disabled'})"
                        )
                        if not args.no_wandb:
                            import wandb
                            wandb.log({
                                "curriculum/not_graduated": 1,
                                "curriculum/not_graduated_stage": current_stage_str,
                            }, step=step)
                        can_grad = True
                        grad_reason = f"[not graduated] {result.reason}"
                        use_force_graduate = True
                    elif result.is_complete:
                        can_grad = True
                        grad_reason = f"[{completion_tracker.mode}] {result.reason}"
                        use_force_graduate = True  # External criteria validated
                        if not args.no_graduation:
                            record_stage_outcome(
                                checkpoint_dir,
                                stage=current_stage_str,
                                outcome="graduated",
                                step=step,
                                reason=str(result.reason),
                                metadata=result.metadata,
                            )
                else:
                    # No run config - use legacy eval-based graduation
                    can_grad, grad_reason = curriculum_state.can_graduate()

                if can_grad and not args.no_graduation:
                    old_stage = curriculum_state.current_stage
                    if run_config is not None and str(old_stage) in run_config.stage_ids:
                        new_stage = advance_curriculum_stage_for_run_config(curriculum_state, run_config)
                        if new_stage is None:
                            reached_end_stage = True
                            progress_bar.write("\n" + "=" * 60)
                            progress_bar.write(f"[RUN CONFIG COMPLETE] Final stage {old_stage} completed")
                            progress_bar.write(f"    Reason: {grad_reason}")
                            progress_bar.write(f"    Step: {step}")
                            progress_bar.write("=" * 60 + "\n")
                            break
                    else:
                        curriculum_state.graduate(force=use_force_graduate)
                        new_stage = curriculum_state.current_stage

                    # The async loader may be several batches ahead of the GPU.
                    # Stop it completely, roll sampler RNG/cursors back to the
                    # last batch actually consumed, then cross the curriculum
                    # boundary and start a fresh queue.  Merely changing
                    # sampler.current_stage leaves queued old-stage batches in
                    # flight and silently trains past the graduation boundary on
                    # the wrong distribution.
                    if async_loader is not None:
                        async_loader.shutdown()
                        _restore_consumed_sampler_boundary()
                    sampler.set_stage(new_stage)
                    last_consumed_sampler_state = sampler.state_dict()
                    if async_loader is not None:
                        async_loader = AsyncCurriculumLoader(
                            sampler=sampler,
                            batch_size=batch_size,
                            prefetch_count=prefetch_count,
                            num_workers=num_workers,
                            pin_memory=pin_memory,
                        )
                        progress_bar.write(
                            "[*] Restarted async loader at the exact consumed "
                            f"boundary for stage {new_stage} "
                            f"(live threads={threading.active_count()})"
                        )

                    # Get stage info
                    if isinstance(new_stage, int):
                        stage_config = STAGE_CONFIGS.get(new_stage)
                        stage_name = stage_config.name if stage_config else f"Stage {new_stage}"
                    else:
                        stage_name = f"Stage {new_stage}"

                    progress_bar.write("\n" + "=" * 60)
                    end_label = (
                        "[STAGE END: NOT GRADUATED]"
                        if grad_reason.startswith("[not graduated]")
                        else "[GROK GRADUATION]"
                    )
                    progress_bar.write(f"{end_label} Stage {old_stage} -> Stage {new_stage}: {stage_name}")
                    progress_bar.write(f"    Reason: {grad_reason}")
                    progress_bar.write(f"    Step: {step}")

                    # Log metrics about the graduation
                    metrics_obj = curriculum_state.stage_metrics.get(old_stage)
                    if metrics_obj:
                        progress_bar.write(f"    Avg Loss: {metrics_obj.average_loss:.6f} (threshold: {GROK_LOSS_THRESHOLD})")
                        progress_bar.write(f"    Loss Samples: {metrics_obj.loss_sample_count}/{GROK_WINDOW_SIZE}")
                    progress_bar.write("=" * 60 + "\n")

                    # =========================================================
                    # Cache cleanup on stage transition
                    # =========================================================
                    # Clear caches to prevent VRAM fragmentation/OOM on new stage
                    if hasattr(sampler, 'clear_cache'):
                        sampler.clear_cache()
                        progress_bar.write("[*] Cleared sampler generator cache")

                    # Force CUDA memory cleanup
                    if device.type == "cuda":
                        gc.collect()
                        torch.cuda.empty_cache()
                        progress_bar.write("[*] CUDA cache cleared")

                    # Log to wandb if available
                    if not args.no_wandb:
                        import wandb
                        wandb.log({
                            "curriculum/graduation": 1,
                            "curriculum/old_stage": str(old_stage),
                            "curriculum/new_stage": str(new_stage),
                            "curriculum/graduation_step": step,
                        }, step=step)

                    # =========================================================
                    # End Stage Check: Stop training if we've reached the boundary
                    # =========================================================
                    if end_stage is not None and stage_reached_end(new_stage, end_stage):
                        progress_bar.write("\n" + "=" * 60)
                        progress_bar.write(f"[END STAGE] Reached end stage boundary {end_stage}")
                        progress_bar.write(f"    Completed stage: {old_stage}")
                        progress_bar.write(f"    Would start stage: {new_stage}")
                        progress_bar.write(f"    Step: {step}")
                        progress_bar.write("=" * 60 + "\n")

                        # Save checkpoint with descriptive name
                        end_ckpt_path = checkpoint_dir / f"completed_stage_{old_stage}_step_{step}.pt"
                        progress_bar.write(f"[*] Saving end-stage checkpoint: {end_ckpt_path}")
                        trainer.save_checkpoint(
                            str(end_ckpt_path),
                            extra_state=_checkpoint_extra_state(),
                        )

                        # Log to wandb
                        if not args.no_wandb:
                            wandb.log({
                                "curriculum/end_stage_reached": 1,
                                "curriculum/completed_stage": str(old_stage),
                                "curriculum/end_stage_target": str(end_stage),
                            }, step=step)

                        # Set flag to break out of training loop
                        reached_end_stage = True
                        break  # Break out of batch loop

            # Step the LR scheduler
            # When using gradient accumulation, only step scheduler when optimizer steps
            # (i.e., on the last micro-step of each accumulation cycle)
            should_step_scheduler = True
            if grad_accum_steps > 1:
                micro_step = (step - 1) % grad_accum_steps  # step already incremented
                should_step_scheduler = (micro_step == grad_accum_steps - 1)

            if gen_scheduler is not None and should_step_scheduler:
                gen_scheduler.step()
            if gen_scheduler is not None:
                current_lr = gen_scheduler.get_last_lr()[0]
            else:
                current_lr = base_lr

            # Add learning rate to metrics
            metrics["learning_rate"] = current_lr

            # =================================================================
            # AIME Answer Accuracy
            # =================================================================
            # Computed periodically (every eval_every steps) when the
            # curriculum is active, so there are real problems with answers.
            aime_accuracy_info = None
            eval_every = config.get("eval_every", args.eval_every)
            active_completion_tracker = (
                completion_trackers.get(str(curriculum_state.current_stage))
                if curriculum_state is not None
                else None
            )
            token_budget_stage = (
                active_completion_tracker is not None
                and active_completion_tracker.mode == "token_budget"
            )
            if (
                use_curriculum
                and not token_budget_stage
                and step % eval_every == 0
                and step > 0
            ):
                progress_bar.write(
                    f"[EVAL] Triggering certified current-stage holdout at step {step}"
                )
                # No try/except here. This block feeds graduation
                # (curriculum_state.record_eval and the aime_accuracy completion
                # tracker). A caught error used to print one line and continue,
                # so a broken eval stalled graduation with no stop. Any error now
                # reaches the outer handler and stops the run.
                # Get vocab mask for constrained generation
                debug_vocab_mask = None
                if hasattr(sampler, 'shard_manager'):
                    debug_vocab_mask = sampler.shard_manager.get_vocab_mask(device)

                # VRAM profiling (no-op off CUDA): before eval
                vram_probe.start(progress_bar.write, "eval")

                gen_seq_len = int(
                    config.get("curriculum_holdout_max_gen_tokens", 512)
                )
                use_magnitude = getattr(args, 'aime_magnitude', False)

                # Dedicated certified holdout. It uses a disjoint seed and
                # a separate ShardManager, contains only current-stage
                # tasks (no review/auxiliary dilution), and cannot race or
                # advance the async training sampler.
                current_eval_stage = curriculum_state.current_stage
                if (
                    run_config is not None
                    and str(current_eval_stage) in run_config.stage_ids
                ):
                    eval_members = run_config.get_eval_stages(
                        str(current_eval_stage)
                    )
                else:
                    eval_members = [current_eval_stage]
                eval_batch_size = int(
                    config.get("curriculum_holdout_batch_size", 25)
                )
                eval_seed = (
                    int(config.get("seed", getattr(args, "seed", 42)))
                    + int(config.get("curriculum_holdout_seed_offset", 1592650257))
                    + int(step) * 1_000_003
                )
                eval_sampler_batch = sampler.get_evaluation_batch_for_stages(
                    eval_members,
                    eval_batch_size,
                    eval_seed=eval_seed,
                )
                eval_batch = TrainingBatch(
                    input_ids=eval_sampler_batch.input_ids.to(device),
                    target_ids=eval_sampler_batch.labels.to(device),
                    attention_mask=eval_sampler_batch.attention_mask.to(device),
                )
                eval_stage_ids = list(eval_sampler_batch.stages)

                aime_accuracy_info = compute_aime_accuracy_batch(
                    model=model,
                    batch=eval_batch,
                    tokenizer=tokenizer,
                    vocab_mask=debug_vocab_mask,
                    max_gen_tokens=gen_seq_len,
                    use_amp=use_amp,
                    use_magnitude=use_magnitude,
                    record_format=sampler.shard_manager.formatter.record_format,
                )

                # VRAM profiling (no-op off CUDA): after eval
                vram_probe.finish(progress_bar.write, "eval")

                exact_acc = aime_accuracy_info.get('exact_accuracy', 0.0)
                progress_bar.write(f"\n{'='*60}")
                progress_bar.write(f"[CERTIFIED HOLDOUT] Step {step} - Answer Accuracy: {aime_accuracy_info['accuracy']:.3f} | Exact: {exact_acc:.3f}")
                progress_bar.write(f"  Correct: {aime_accuracy_info['num_correct']}/{aime_accuracy_info['answerable']} answerable ({aime_accuracy_info['num_total']} total)")
                num_trunc = aime_accuracy_info.get('num_truncated', 0)
                if num_trunc > 0:
                    progress_bar.write(f"  Length limit: {num_trunc}/{aime_accuracy_info['num_total']} (no complete answer tags before context exhausted)")
                num_malformed = aime_accuracy_info.get('num_malformed', 0)
                if num_malformed > 0:
                    progress_bar.write(f"  Malformed tags: {num_malformed}/{aime_accuracy_info['num_total']} (generation terminated without a complete answer region)")
                # Print eval loss if available
                if "eval_loss" in metrics:
                    progress_bar.write(f"  Eval Loss: {metrics['eval_loss']:.6f}")
                # Print validation metrics if available
                if "val_loss" in metrics:
                    progress_bar.write(f"  Val Loss: {metrics['val_loss']:.6f}")
                if "val_accuracy" in metrics:
                    progress_bar.write(f"  Val Accuracy: {metrics['val_accuracy']:.3f}")
                extracted = aime_accuracy_info.get('extracted_answers', [])
                gold_answers = aime_accuracy_info.get('gold_answers', [])
                gen_texts_raw = aime_accuracy_info.get('generated_texts_raw', [])
                per_correct = aime_accuracy_info.get('per_sample_correct', [])
                missing_reasons = aime_accuracy_info.get('missing_answer_reasons', [])
                if (
                    sampler is not None
                    and getattr(sampler.config, "lookback_weight_enabled", False)
                    and eval_stage_ids is not None
                    and per_correct
                ):
                    n_eval_results = min(len(eval_stage_ids), len(per_correct))
                    if n_eval_results:
                        sampler.record_stage_accuracies(
                            eval_stage_ids[:n_eval_results],
                            per_correct[:n_eval_results],
                            update_effective_weights=False,
                        )
                sample_order = sorted(
                    range(len(extracted)),
                    key=lambda i: (
                        1 if i < len(per_correct) and per_correct[i] > 0 else 0,
                        0 if i < len(extracted) and extracted[i] is None else 1,
                    ),
                )
                for shown, idx in enumerate(sample_order[:4]):
                    pred = extracted[idx] if idx < len(extracted) else "N/A"
                    gold = gold_answers[idx] if idx < len(gold_answers) else "N/A"
                    if pred is None:
                        reason = (
                            missing_reasons[idx]
                            if idx < len(missing_reasons)
                            else "missing_answer_tags"
                        )
                        progress_bar.write(
                            f"  Sample {idx}: {str(reason).upper()} | gold='{gold}'"
                        )
                    else:
                        is_correct = compute_correctness(pred, gold, use_numeric=True) if pred and gold else False
                        match = "CORRECT" if is_correct else "WRONG"
                        progress_bar.write(f"  Sample {idx}: predicted='{pred}' | gold='{gold}' | {match}")
                    if idx < len(gen_texts_raw):
                        full_gen = gen_texts_raw[idx].replace('\n', ' ')
                        progress_bar.write(f"    Generated ({len(gen_texts_raw[idx])} chars): {full_gen}")
                progress_bar.write(f"{'='*60}\n")

                # Add to metrics for logging
                metrics["aime_accuracy"] = aime_accuracy_info["accuracy"]
                metrics["aime_exact_accuracy"] = aime_accuracy_info.get("exact_accuracy", 0.0)
                metrics["aime_answerable"] = aime_accuracy_info["answerable_rate"]
                metrics["aime_truncated"] = aime_accuracy_info.get("num_truncated", 0)
                metrics["aime_malformed"] = aime_accuracy_info.get("num_malformed", 0)
                metrics["holdout_exact_match"] = aime_accuracy_info["accuracy"]
                metrics["holdout_answerable"] = aime_accuracy_info["answerable_rate"]

                # Compute eval loss (teacher-forcing loss on same batch)
                model.eval()
                eval_loss_value = None
                with torch.no_grad():
                    if use_amp:
                        with torch.amp.autocast(device_type='cuda', dtype=torch.bfloat16):
                            eval_output = model(
                                input_ids=eval_batch.input_ids,
                                labels=eval_batch.target_ids
                            )
                    else:
                        eval_output = model(
                            input_ids=eval_batch.input_ids,
                            labels=eval_batch.target_ids
                        )

                    # Extract loss (handle both dict and direct tensor returns)
                    if isinstance(eval_output, dict):
                        eval_loss = eval_output.get("loss", eval_output.get("loss_nll", None))
                    else:
                        eval_loss = eval_output

                    if eval_loss is not None:
                        eval_loss_value = eval_loss.item() if torch.is_tensor(eval_loss) else eval_loss
                        metrics["eval_loss"] = eval_loss_value

                # Update progress bar with eval results for persistent display
                progress_bar.set_eval_results(
                    step=step,
                    loss=eval_loss_value,
                    accuracy=aime_accuracy_info['accuracy'],
                    answerable=aime_accuracy_info['answerable_rate'],
                )

                # Record eval results for graduation tracking
                if use_curriculum and curriculum_state is not None:
                    current_stage = curriculum_state.current_stage
                    aime_acc = aime_accuracy_info['accuracy']
                    eval_loss_for_grad = eval_loss_value if eval_loss_value is not None else 1.0
                    curriculum_state.record_eval(current_stage, aime_acc, eval_loss_for_grad)

                    # Also update completion tracker for aime_accuracy mode
                    current_stage_str = str(current_stage)
                    completion_tracker = completion_trackers.get(current_stage_str)
                    if completion_tracker is not None and completion_tracker.mode == "aime_accuracy":
                        # Record eval result - perfect if accuracy == 1.0
                        is_perfect = (aime_acc >= 1.0)
                        completion_tracker.record_eval(step, perfect=is_perfect)

                # Compute validation metrics on held-out set if available
                if args.held_out_eval:
                    from olympiad_data.curriculum.fixed_dataset import get_fixed_dataset
                    from types import SimpleNamespace

                    val_dataset = get_fixed_dataset(args.held_out_eval)
                    if val_dataset:
                        # Get a batch of validation problems
                        val_batch_size = min(len(val_dataset), 32)
                        val_problems = val_dataset.get_batch(val_batch_size)

                        # Format and tokenize validation problems
                        formatter = sampler.shard_manager.formatter
                        val_input_ids = []
                        val_labels = []

                        for prob in val_problems:
                            formatted = formatter.format(prob)
                            token_ids = tokenizer.encode(formatted.text, add_special_tokens=True)

                            # Add EOS
                            eos_token_id = tokenizer.eos_token_id
                            if eos_token_id and token_ids[-1] != eos_token_id:
                                token_ids.append(eos_token_id)

                            # Apply masking (same logic as curriculum_sampler.py)
                            prefix = formatted.text[:formatted.scratch_start_idx]
                            prefix_tokens = tokenizer.encode(prefix, add_special_tokens=True)
                            input_end_token_pos = min(len(prefix_tokens), len(token_ids))
                            labels = [-100] * input_end_token_pos + token_ids[input_end_token_pos:]
                            labels = labels[:len(token_ids)]

                            val_input_ids.append(token_ids)
                            val_labels.append(labels)

                        # Pad to max length
                        max_len = max(len(ids) for ids in val_input_ids)
                        pad_token_id = tokenizer.pad_token_id or 0

                        padded_val_input_ids = []
                        padded_val_labels = []
                        for ids, lbls in zip(val_input_ids, val_labels):
                            pad_len = max_len - len(ids)
                            if pad_len > 0:
                                padded_val_input_ids.append(ids + [pad_token_id] * pad_len)
                                padded_val_labels.append(lbls + [-100] * pad_len)
                            else:
                                padded_val_input_ids.append(ids)
                                padded_val_labels.append(lbls)

                        val_input_tensor = torch.tensor(padded_val_input_ids, dtype=torch.long).to(device)
                        val_labels_tensor = torch.tensor(padded_val_labels, dtype=torch.long).to(device)

                        # Compute validation loss
                        with torch.no_grad():
                            if use_amp:
                                with torch.amp.autocast(device_type='cuda', dtype=torch.bfloat16):
                                    val_output = model(input_ids=val_input_tensor, labels=val_labels_tensor)
                            else:
                                val_output = model(input_ids=val_input_tensor, labels=val_labels_tensor)

                            if isinstance(val_output, dict):
                                val_loss = val_output.get("loss", val_output.get("loss_nll", None))
                            else:
                                val_loss = val_output

                            if val_loss is not None:
                                val_loss_value = val_loss.item() if torch.is_tensor(val_loss) else val_loss
                                metrics["val_loss"] = val_loss_value

                        # Compute validation accuracy using compute_aime_accuracy_batch
                        # Create a simple batch object with input_ids and target_ids
                        val_batch = SimpleNamespace(
                            input_ids=val_input_tensor,
                            target_ids=val_labels_tensor,
                        )
                        val_accuracy_info = compute_aime_accuracy_batch(
                            model=model,
                            batch=val_batch,
                            tokenizer=tokenizer,
                            vocab_mask=debug_vocab_mask if hasattr(sampler, 'shard_manager') else None,
                            max_gen_tokens=gen_seq_len,
                            use_amp=use_amp,
                            record_format=sampler.shard_manager.formatter.record_format,
                        )

                        if val_accuracy_info:
                            metrics["val_accuracy"] = val_accuracy_info["accuracy"]
                            metrics["val_exact_accuracy"] = val_accuracy_info.get("exact_accuracy", 0.0)
                            metrics["val_answerable"] = val_accuracy_info["answerable_rate"]

                            # Print held-out eval results with full debug
                            progress_bar.write(f"\n{'='*60}")
                            progress_bar.write(f"[HELD-OUT EVAL] Step {step}")
                            progress_bar.write(f"  Val Accuracy: {val_accuracy_info['accuracy']:.3f} | Exact: {val_accuracy_info.get('exact_accuracy', 0.0):.3f}")
                            progress_bar.write(f"  Correct: {val_accuracy_info.get('num_correct', '?')}/{val_accuracy_info.get('answerable', '?')} answerable ({val_accuracy_info.get('num_total', '?')} total)")
                            val_trunc = val_accuracy_info.get('num_truncated', 0)
                            if val_trunc > 0:
                                progress_bar.write(f"  Length limit: {val_trunc}/{val_accuracy_info.get('num_total', '?')}")
                            val_malformed = val_accuracy_info.get('num_malformed', 0)
                            if val_malformed > 0:
                                progress_bar.write(f"  Malformed tags: {val_malformed}/{val_accuracy_info.get('num_total', '?')}")

                            # Show individual held-out sample details
                            val_generated = val_accuracy_info.get('generated_texts_raw', [])
                            val_golds = val_accuracy_info.get('gold_answers', [])
                            val_extracted = val_accuracy_info.get('extracted_answers', [])
                            val_missing_reasons = val_accuracy_info.get('missing_answer_reasons', [])
                            for idx in range(min(4, len(val_golds))):
                                pred = val_extracted[idx] if idx < len(val_extracted) else 'N/A'
                                gold = val_golds[idx] if idx < len(val_golds) else 'N/A'
                                gen_text = val_generated[idx][:100] if idx < len(val_generated) else 'N/A'
                                if pred is None:
                                    reason = val_missing_reasons[idx] if idx < len(val_missing_reasons) else 'missing_answer_tags'
                                    progress_bar.write(f"  Sample {idx}: {str(reason).upper()} gold='{gold}'")
                                else:
                                    match = "CORRECT" if compute_correctness(str(pred), str(gold), use_numeric=True) else "WRONG"
                                    progress_bar.write(f"  Sample {idx}: pred='{pred}' gold='{gold}' -> {match}")
                                progress_bar.write(f"    Gen: {gen_text}...")
                            progress_bar.write(f"{'='*60}")

                model.train()  # Return to training mode

            # =================================================================
            # Held-out loss for loss-mode graduation
            # =================================================================
            # A stage graduates on this number, so a failure here must stop the
            # run, not vanish. No try/except, same as the certified holdout above.
            # The batch is the stage's own data at its channel shares (fresh
            # DSL seeds + held-out tool rows), never the training batch.
            heldout_tracker = (
                completion_trackers.get(str(curriculum_state.current_stage))
                if use_curriculum and curriculum_state is not None
                else None
            )
            if (
                heldout_tracker is not None
                and heldout_tracker.mode == "loss"
                and step > 0
                and step % config.get("eval_every", args.eval_every) == 0
            ):
                heldout_stage = str(curriculum_state.current_stage)
                heldout_members = (
                    run_config.get_eval_stages(heldout_stage)
                    if run_config is not None and heldout_stage in run_config.stage_ids
                    else [heldout_stage]
                )
                heldout_batch = sampler.get_heldout_batch(
                    heldout_stage,
                    heldout_members,
                    int(config.get("curriculum_holdout_batch_size", 25)),
                    eval_seed=(
                        int(config.get("seed", getattr(args, "seed", 42)))
                        + int(config.get("curriculum_holdout_seed_offset", 1592650257))
                        + int(step) * 1_000_003
                    ),
                )
                heldout_loss = heldout_token_nll(
                    model,
                    heldout_batch.input_ids.to(device),
                    heldout_batch.labels.to(device),
                    heldout_batch.attention_mask.to(device),
                    use_amp=use_amp,
                )
                heldout_tracker.record_heldout_loss(step, heldout_loss)
                metrics["heldout_loss"] = heldout_loss
                progress_bar.write(
                    f"[HELDOUT] step {step} stage {heldout_stage}: token NLL "
                    f"{heldout_loss:.6f} (threshold {heldout_tracker.target}, "
                    f"{heldout_batch.tool_count}/{heldout_batch.batch_size} tool rows)"
                )
                if not args.no_wandb:
                    import wandb
                    wandb.log({
                        "curriculum/heldout_loss": heldout_loss,
                        "curriculum/heldout_tool_rows": heldout_batch.tool_count,
                    }, step=step)

            # =================================================================
            # Tool channel accuracy (Spec 02 §8.1, C-13; Spec 03 T-211)
            # =================================================================
            # Logged at every evaluation window, never read by graduation.
            # Greedy generation from the held-out tool rows of the stage's eval
            # members, programs run on the run's one PyExecutor. No
            # try/except: a failure stops the run, as the held-out loss does.
            if (
                tool_eval_executor is not None
                and curriculum_state is not None
                and step > 0
                and step % eval_every == 0
            ):
                tool_eval_stage = str(curriculum_state.current_stage)
                tool_eval_members = (
                    run_config.get_eval_stages(tool_eval_stage)
                    if run_config is not None and tool_eval_stage in run_config.stage_ids
                    else [tool_eval_stage]
                )
                vram_probe.start(progress_bar.write, "tool eval")
                tool_eval_started = time.perf_counter()
                tool_window = run_tool_eval_window(
                    model,
                    tokenizer,
                    sampler.config.tool_pool,
                    sampler.shard_manager.formatter.record_format,
                    tool_eval_executor,
                    tool_eval_members,
                    tool_eval_config,
                    vocab_mask=sampler.shard_manager.get_vocab_mask(device),
                    use_amp=use_amp,
                )
                vram_probe.finish(progress_bar.write, "tool eval")
                tool_metrics = dict(tool_window["metrics"])
                tool_metrics["tool/eval_seconds"] = time.perf_counter() - tool_eval_started
                tool_rows = int(tool_metrics["tool/eval_rows"])
                if tool_rows:
                    progress_bar.write(
                        f"[TOOL EVAL] step {step} stage {tool_eval_stage}: "
                        f"exec {tool_metrics['tool/exec_acc']:.3f} | "
                        f"pred {tool_metrics['tool/pred_acc']:.3f} | "
                        f"answer {tool_metrics['tool/answer_acc']:.3f} over {tool_rows} held-out rows "
                        f"({int(tool_metrics['tool/malformed'])} malformed, "
                        f"{int(tool_metrics['tool/truncated'])} at the "
                        f"{tool_eval_config.max_new_tokens}-token cap, "
                        f"{int(tool_metrics['tool/skipped_lean'])} Lean rows skipped) "
                        f"in {tool_metrics['tool/eval_seconds']:.1f}s"
                    )
                    progress_bar.write(
                        "  parse_fail: " + ", ".join(
                            f"{code} {int(tool_metrics[f'tool/parse_fail/{code}'])}"
                            for code in PARSE_FAIL_CODES
                        )
                    )
                    first = tool_window["result"]["per_sample"][0]
                    progress_bar.write(
                        f"  Sample 0 ({tool_window['eval_set'].items[0].stage}): "
                        f"gold={tool_window['eval_set'].items[0].gold_response!r} "
                        f"predicted={first.predicted!r} stdout={first.stdout!r} "
                        f"malformed={first.malformed!r}"
                    )
                    progress_bar.write(
                        f"    Generated: {tool_window['texts'][0][:300]!r}"
                    )
                else:
                    progress_bar.write(
                        f"[TOOL EVAL] step {step} stage {tool_eval_stage}: no held-out Python "
                        f"row in {len(tool_eval_members)} eval member(s) "
                        f"({int(tool_metrics['tool/skipped_lean'])} Lean rows skipped)"
                    )
                if not args.no_wandb:
                    import wandb
                    wandb.log(tool_metrics, step=step)

            # =================================================================
            # Gradient Concentration Analysis (optional, behind --top-grads)
            # =================================================================
            # Compute what fraction of gradient magnitude is in top-k parameters.
            # High concentration indicates thin manifold (sparse updates).
            # Low concentration indicates standard optimization (distributed updates).
            # Opt-in diagnostic: a failure here raises, it is never silently skipped.
            if args.top_grads and step % log_every == 0 and step > 0:
                concentration_metrics = compute_gradient_concentration(model, top_k=128)

                # Log to WandB if enabled
                if not args.no_wandb:
                    import wandb
                    wandb.log(concentration_metrics, step=step)

                # Print to console every 10 log cycles for immediate feedback
                if step % (log_every * 10) == 0 and "grad_concentration/top_128" in concentration_metrics:
                    total_p = concentration_metrics["grad_concentration/total_params"]
                    top_128_conc = concentration_metrics["grad_concentration/top_128"]
                    print(f"[Gradient Concentration] {total_p:,} params | Top-128: {top_128_conc:.6f}")

            # Log metrics
            if step % log_every == 0:
                elapsed = time.time() - start_time
                avg_loss = (running_loss.item() if torch.is_tensor(running_loss) else running_loss) / log_every

                # Get forcing mode from metrics (if available) or use current_forcing_mode
                forcing_mode_display = metrics.get("forcing_mode", current_forcing_mode)

                # Get current stage if using curriculum
                current_stage = sampler.current_stage if use_curriculum else None

                # Update progress bar (handles TTY vs file output internally)
                progress_bar.update(
                    step=step,
                    metrics=metrics,
                    current_lr=current_lr,
                    stage=current_stage,
                    forcing_mode=forcing_mode_display,
                )

                if not args.no_wandb:
                    log_step_metrics(step, metrics)
                    # Log forcing mode to wandb
                    import wandb
                    batch_shape_metrics = {}
                    if batch_shape_window["batches"] > 0:
                        batches_seen = batch_shape_window["batches"]
                        batch_shape_metrics = {
                            "batch/records_per_step": batch_shape_window["records"] / batches_seen,
                            "batch/real_tokens_per_step": batch_shape_window["real_tokens"] / batches_seen,
                            "batch/padded_tokens_per_step": batch_shape_window["padded_tokens"] / batches_seen,
                            "batch/padding_fraction": 1.0 - (
                                batch_shape_window["real_tokens"]
                                / max(batch_shape_window["padded_tokens"], 1)
                            ),
                        }
                    wandb.log({
                        "training/forcing_mode": forcing_mode_display,
                        **batch_shape_metrics,
                    }, step=step)

                    # Log AIME accuracy metrics if available
                    if "aime_accuracy" in metrics:
                        aime_metrics = {
                            "aime/accuracy": metrics["aime_accuracy"],
                            "aime/exact_accuracy": metrics.get("aime_exact_accuracy", 0.0),
                            "aime/answerable_rate": metrics.get("aime_answerable", 0.0),
                            "aime/num_truncated": metrics.get("aime_truncated", 0),
                            "aime/num_malformed": metrics.get("aime_malformed", 0),
                        }
                        # Add eval loss if available
                        if "eval_loss" in metrics:
                            aime_metrics["eval/loss"] = metrics["eval_loss"]

                        # Add validation metrics if available
                        if "val_loss" in metrics:
                            aime_metrics["val/loss"] = metrics["val_loss"]
                        if "val_accuracy" in metrics:
                            aime_metrics["val/accuracy"] = metrics["val_accuracy"]
                        if "val_answerable" in metrics:
                            aime_metrics["val/answerable_rate"] = metrics["val_answerable"]

                        wandb.log(aime_metrics, step=step)

                    if use_curriculum:
                        # Log curriculum metrics including grok-based graduation progress
                        curriculum_metrics = {
                            "curriculum/stage": str(sampler.current_stage),  # Handle both int and str stages
                            "curriculum/total_samples": sampler._total_samples,
                        }

                        # Add eval-based graduation metrics if curriculum_state is available
                        if curriculum_state is not None:
                            current_stage = curriculum_state.current_stage
                            stage_metrics = curriculum_state.stage_metrics.get(current_stage)
                            if stage_metrics:
                                # Legacy grok metrics (kept for backward compat)
                                curriculum_metrics["curriculum/loss_avg"] = stage_metrics.average_loss
                                curriculum_metrics["curriculum/loss_samples"] = stage_metrics.loss_sample_count

                                # Eval-based graduation metrics (new)
                                curriculum_metrics["curriculum/eval_count"] = stage_metrics.eval_count
                                curriculum_metrics["curriculum/eval_progress"] = min(1.0, stage_metrics.eval_count / stage_metrics.eval_window_size)
                                curriculum_metrics["curriculum/all_evals_perfect"] = int(stage_metrics.all_evals_perfect)
                                curriculum_metrics["curriculum/eval_grad_ready"] = int(stage_metrics.meets_eval_graduation_threshold())
                                if stage_metrics.last_eval_loss is not None:
                                    curriculum_metrics["curriculum/last_eval_loss"] = stage_metrics.last_eval_loss
                                if stage_metrics.eval_count > 0:
                                    curriculum_metrics["curriculum/last_aime_acc"] = list(stage_metrics.eval_aime_window)[-1]

                                # Total curriculum steps
                                curriculum_metrics["curriculum/total_steps"] = curriculum_state.total_steps

                        wandb.log(curriculum_metrics, step=step)




                running_loss = 0.0
                batch_shape_window = {"batches": 0, "records": 0, "real_tokens": 0, "padded_tokens": 0}

            # Debug: print input/output samples every N steps (controlled by --sample-every)
            if (
                args.sample_every > 0
                and not token_budget_stage
                and step > 0
                and step % args.sample_every == 0
            ):
                pass  # sys imported at module level
                num_samples = 3
                # Use progress_bar.write for debug output to interleave properly with progress bar
                def debug_print(msg, **kwargs):
                    progress_bar.write(msg)
                debug_print("\n" + "=" * 60)
                debug_print(f"[DEBUG] Step {step} - {num_samples} Sample Input/Outputs")
                debug_print("=" * 60)

                if use_curriculum:
                    # VRAM profiling (no-op off CUDA): before debug generation
                    vram_probe.start(debug_print, "debug gen")

                    sample_batch = sampler.get_batch(num_samples)
                    model.eval()

                    # Get vocab mask for constrained generation (same as training)
                    debug_vocab_mask = sampler.shard_manager.get_vocab_mask(device)

                    # Track end-of-sequence positions across all samples
                    eos_positions = []

                    for i in range(min(num_samples, len(sample_batch.input_ids))):
                        sample_input = sample_batch.input_ids[i]
                        sample_labels = sample_batch.labels[i]
                        sample_stage = sample_batch.stages[i] if i < len(sample_batch.stages) else "?"

                        debug_print(f"\n--- Sample {i+1}/{num_samples} (Stage {sample_stage}) ---")

                        # Decode input (strip trailing padding)
                        sample_mask = sample_batch.attention_mask[i]
                        content_len = sample_mask.sum().item()
                        input_text = tokenizer.decode(sample_input[:content_len].tolist())
                        debug_print(f"INPUT ({len(input_text)} chars, {content_len} tokens):\n{input_text}")

                        # Get model output (greedy decode a few tokens)
                        with torch.no_grad():
                            # Find prompt length dynamically from labels
                            # Labels have -100 for input tokens, actual IDs for supervised
                            mask = sample_labels != -100
                            if mask.any():
                                sample_prompt_len = mask.nonzero()[0].item()
                            else:
                                sample_prompt_len = 20  # Fallback
                            # Ensure at least 1 token in prompt
                            sample_prompt_len = max(1, min(sample_prompt_len, len(sample_input) - 1))

                            prompt = sample_input[:sample_prompt_len].unsqueeze(0).to(device)

                            eos_id = tokenizer.eos_token_id
                            first_failure_logged = False
                            # Cap at RoPE buffer limit, and at the eval generation
                            # length: a pretrained model's context (8,192 for
                            # SmolLM2) is not a debug budget, and a model without the
                            # blueberry (logits, kv) inner contract recomputes the
                            # whole sequence every step below.
                            model_max_seq = getattr(getattr(model, 'config', None), 'max_seq_len', 2048)
                            debug_gen_budget = min(
                                2048,
                                model_max_seq - sample_prompt_len,
                                int(config.get("curriculum_holdout_max_gen_tokens", 512)),
                            )

                            # Prefill: process prompt, build KV cache.
                            # Capability-check the inner model's actual contract instead of
                            # structure-sniffing hasattr(model, 'model'): wrappers whose inner
                            # forward doesn't take use_cache (e.g. morph_seed's MORPHTransformer)
                            # must fall through to the no-cache full-reprocess path below.
                            _inner = getattr(model, 'model', None)
                            _inner_supports_cache = False
                            if _inner is not None and hasattr(_inner, 'forward'):
                                try:
                                    import inspect as _inspect
                                    _inner_supports_cache = 'use_cache' in _inspect.signature(_inner.forward).parameters
                                except (TypeError, ValueError):
                                    _inner_supports_cache = False
                            if _inner_supports_cache:
                                prefill_logits, kv_cache = _inner(prompt, use_cache=True)
                            else:
                                prefill_out = model(prompt)
                                prefill_logits = prefill_out["logits"] if isinstance(prefill_out, dict) else prefill_out
                                kv_cache = None

                            generated = prompt.clone()
                            last_logits = prefill_logits[:, -1, :]

                            eos_hit = False
                            for gen_step in range(debug_gen_budget):
                                final_logits = last_logits
                                if debug_vocab_mask is not None:
                                    final_logits = final_logits + debug_vocab_mask

                                next_token = final_logits.argmax(dim=-1, keepdim=True)

                                current_pos = len(generated[0])
                                if current_pos < len(sample_input) and not first_failure_logged:
                                    expected_token_id = sample_input[current_pos].item()
                                    predicted_token_id = next_token.item()

                                    if expected_token_id != predicted_token_id:
                                        first_failure_logged = True
                                        probs = torch.softmax(final_logits[0], dim=-1)
                                        top5_probs, top5_indices = torch.topk(probs, k=min(5, probs.size(0)))

                                        context_start = max(0, current_pos - 5)
                                        context_ids = sample_input[context_start:current_pos].tolist()
                                        context_tokens = [tokenizer.decode([tid]) for tid in context_ids]

                                        debug_print("\n" + "!" * 60)
                                        debug_print(f"[GENERATION FAILURE] Position {current_pos} (generation step {gen_step})")
                                        debug_print(f"Context (last {len(context_tokens)} tokens): {context_tokens}")
                                        debug_print(f"Expected token: '{tokenizer.decode([expected_token_id])}' (ID: {expected_token_id})")
                                        debug_print(f"Predicted token: '{tokenizer.decode([predicted_token_id])}' (ID: {predicted_token_id})")
                                        debug_print("\nTop 5 predictions:")

                                        for rank, (prob, token_id) in enumerate(zip(top5_probs.tolist(), top5_indices.tolist()), 1):
                                            token_text = tokenizer.decode([token_id])
                                            log_prob = math.log(prob) if prob > 0 else float('-inf')
                                            is_expected = " <- EXPECTED" if token_id == expected_token_id else ""
                                            debug_print(f"  {rank}. '{token_text}' (ID: {token_id:5d}) - prob: {prob:.4f}, logprob: {log_prob:7.3f}{is_expected}")

                                        debug_print("!" * 60 + "\n")

                                generated = torch.cat([generated, next_token], dim=1)

                                if eos_id is not None and next_token.item() == eos_id:
                                    eos_positions.append(len(generated[0]) - sample_prompt_len)
                                    eos_hit = True
                                    break

                                # Incremental step: forward just the new token with KV cache
                                if kv_cache is not None:
                                    step_logits, kv_cache = model.model(next_token, past_key_values=kv_cache, use_cache=True)
                                    last_logits = step_logits[:, -1, :]
                                else:
                                    step_out = model(generated)
                                    step_logits = step_out["logits"] if isinstance(step_out, dict) else step_out
                                    last_logits = step_logits[:, -1, :]

                            if not eos_hit:
                                eos_positions.append(len(generated[0]) - sample_prompt_len)

                            output_text = tokenizer.decode(generated[0].tolist())
                            debug_print(f"OUTPUT (prompt + {len(generated[0]) - sample_prompt_len} tokens):\n{output_text}")

                        # Show expected output for comparison (all content after prompt)
                        # Use the dynamically computed sample_prompt_len from above
                        # Find where content ends (first -100 in labels AFTER the prompt)
                        label_mask = sample_labels != -100
                        if label_mask.any():
                            # Find where supervised section ends (if there's padding with -100 at end)
                            supervised_end = len(sample_labels)
                            for idx in range(len(sample_labels) - 1, -1, -1):
                                if sample_labels[idx] != -100:
                                    supervised_end = idx + 1
                                    break
                        else:
                            supervised_end = len(sample_labels)

                        # Show label structure (where loss is computed)
                        non_masked = (sample_labels != -100).sum().item()
                        debug_print(f"Labels: {non_masked}/{len(sample_labels)} tokens supervised")

                    # Update EOS position tracking and log to wandb
                    if eos_positions and not args.no_wandb:
                        # Compute current average EOS position across samples
                        current_eos_pos = sum(eos_positions) / len(eos_positions)

                        # Update EMA (initialize if first time)
                        if eos_position_ema is None:
                            eos_position_ema = current_eos_pos
                        else:
                            eos_position_ema = eos_ema_decay * eos_position_ema + (1 - eos_ema_decay) * current_eos_pos

                        # Log both current and EMA to wandb
                        import wandb
                        wandb.log({
                            "generation/eos_position": current_eos_pos,
                            "generation/eos_position_ema": eos_position_ema,
                        }, step=step)

                        debug_print(f"\nEOS Position Tracking:")
                        debug_print(f"  Current: {current_eos_pos:.2f}, EMA: {eos_position_ema:.2f}")

                    model.train()

                    # VRAM profiling (no-op off CUDA): after debug generation
                    vram_probe.finish(debug_print, "debug gen")
                else:
                    # Dummy data - just show token IDs
                    debug_print("(Using dummy data - no meaningful text to display)")

                debug_print("=" * 60 + "\n")
                sys.stdout.flush()

            # Save checkpoint (skip if --nocheckpoint)
            if step % save_every == 0 and not args.nocheckpoint:
                ckpt_path = checkpoint_dir / f"step_{step}.pt"
                progress_bar.write(f"[*] Saving checkpoint: {ckpt_path}")
                trainer.save_checkpoint(
                    str(ckpt_path), extra_state=_checkpoint_extra_state()
                )
                removed_checkpoints = prune_periodic_checkpoints(
                    checkpoint_dir,
                    keep_last=checkpoint_keep_last,
                    keep_every_steps=checkpoint_keep_every_steps,
                )
                if removed_checkpoints:
                    progress_bar.write(
                        "[*] Checkpoint retention removed "
                        f"{len(removed_checkpoints)} redundant periodic file(s); "
                        f"kept latest {checkpoint_keep_last} and every "
                        f"{checkpoint_keep_every_steps:,} steps"
                    )

    except Exception as e:
        training_error = e
        progress_bar.write(f"\n[!] Error during training: {e}")
        import traceback
        traceback.print_exc()
        raise

    finally:
        # Close progress bar before final messages
        progress_bar.close()

        # Save final checkpoint (prompt if --nocheckpoint)
        should_save = training_error is None and killer.prompt_for_checkpoint()
        if should_save:
            final_path = checkpoint_dir / f"final_step_{step}.pt"
            print(f"[*] Saving final checkpoint: {final_path}")
            trainer.save_checkpoint(
                str(final_path), extra_state=_checkpoint_extra_state()
            )
        elif training_error is None:
            print("[*] Skipping final checkpoint save.")
        else:
            print("[!] Fatal training error: final checkpoint intentionally not written.")

        # Stop data workers before shutting down their shared shard manager.
        if use_curriculum and async_loader is not None:
            async_loader.shutdown()

        # Shutdown shard manager if using curriculum
        if use_curriculum and sampler is not None:
            print("[*] Shutting down shard manager...")
            sampler.shard_manager.shutdown()

        if tool_eval_executor is not None:
            tool_eval_executor.close()

        # Finish WandB
        if not args.no_wandb:
            finish_wandb()

        print("\n" + "=" * 60)
        if training_error is None:
            print(f"Training finished at step {step}")
            if use_curriculum:
                print(f"Final curriculum stage: {sampler.current_stage}")
                if curriculum_state is not None:
                    print(f"Total graduations: {len(curriculum_state.graduations)}")
                    for grad_stage, grad_step in curriculum_state.graduations:
                        print(f"  - Stage {grad_stage} at step {grad_step}")
        else:
            print(f"Training failed at step {step}: {type(training_error).__name__}")
        print("=" * 60)


def hydra_main() -> None:
    """Run the production declarative config path from this executable."""
    import hydra
    from omegaconf import DictConfig, OmegaConf

    from olympiad_data.training.hydra_runtime import (
        build_run_config,
        flatten_training_config,
        resolved_container,
        validate_stage1_data,
    )

    project_root = Path(__file__).resolve().parents[1]
    config_root = project_root / "configs"

    @hydra.main(
        version_base="1.3",
        config_path="../configs",
        config_name="train/morph_seed_512_math_v2",
    )
    def _entrypoint(config: DictConfig) -> None:
        resolved = resolved_container(config)
        validate_stage1_data(resolved, project_root=project_root)
        run_config = build_run_config(resolved, config_root=config_root)
        flat_config = flatten_training_config(resolved)

        output_dir = Path(config.runtime.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        frozen_path = output_dir / str(config.runtime.frozen_config_filename)
        frozen_path.write_text(
            OmegaConf.to_yaml(config, resolve=True),
            encoding="utf-8",
        )

        main(
            config_override=flat_config,
            run_config_override=run_config,
            resolved_config_override=resolved,
        )

    _entrypoint()


if __name__ == "__main__":
    if "--hydra" in sys.argv:
        sys.argv.remove("--hydra")
        hydra_main()
    else:
        main()
