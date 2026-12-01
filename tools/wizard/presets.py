"""Built-in presets for common training scenarios."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Preset:
    """A named preset configuration."""

    name: str
    description: str
    overrides: dict[str, object]  # attr -> value overrides for WizardState
    entry_point: str  # "train_olympiad" or "run_config"
    explanation: str  # Detailed explanation of why these values


PRESETS: dict[str, Preset] = {
    "smoke_test": Preset(
        name="Quick Smoke Test",
        description="Verify installation with a 100-step run (< 1 minute)",
        overrides={
            "max_steps": 100,
            "batch_size": 32,
            "start_stage": "0",
            "no_wandb": True,
            "answer_weight": 10.0,
            "no_professor_forcing": True,
            "sample_every": 20,
            "eval_every": 50,
        },
        entry_point="train_olympiad",
        explanation=(
            "Minimal run to verify everything loads and trains. "
            "No WandB, small batch, few steps. Stage 0 (basic addition) "
            "converges fast, so you'll see real learning even in 100 steps."
        ),
    ),
    "stage2_full": Preset(
        name="Full Stage 2 Arithmetic",
        description="Complete arithmetic curriculum (2.1 through 2.21)",
        overrides={
            "run": "stage2_full",
        },
        entry_point="run_config",
        explanation=(
            "Uses the run config system to train through all 21 arithmetic substages "
            "with proper graduation criteria. Each substage focuses on one operation "
            "or scaling level. Typically takes ~260k total steps."
        ),
    ),
    "stage3_fractions": Preset(
        name="Full Stage 3 Fractions",
        description="Complete fractions curriculum (3.1.1 through 3.15.4)",
        overrides={
            "run": "stage3_full",
        },
        entry_point="run_config",
        explanation=(
            "Uses the run config system for 20+ fraction substages: simplification, "
            "operations, mixed numbers, scaled denominators, and negative fractions."
        ),
    ),
    "ablation_memory": Preset(
        name="Memory Ablation (TitanMAC vs No-Memory)",
        description="Compare TitanMAC with and without neural memory",
        overrides={
            "start_stage": "0",
            "no_graduation": True,
            "no_professor_forcing": True,
            "answer_weight": 15.0,
            "sharp_logits": True,
            "batch_size": 128,
            "max_seq_len": 128,
            "eval_every": 400,
            "sample_every": 400,
        },
        entry_point="train_olympiad",
        explanation=(
            "Generates TWO commands: one with --use-neural-memory and one with "
            "--no-neural-memory. Both use the same hyperparameters for fair comparison. "
            "No graduation so both run on the same stage. Give them different WandB run names."
        ),
    ),
    "resume": Preset(
        name="Resume from Checkpoint",
        description="Continue training from a saved checkpoint",
        overrides={},  # Will prompt for checkpoint path
        entry_point="train_olympiad",
        explanation=(
            "Loads model weights, optimizer state, and training progress from a checkpoint. "
            "LR scheduler is recreated with correct step offset to avoid warmup restart."
        ),
    ),
    "debug_quick": Preset(
        name="Debug Configuration",
        description="Small model, dummy data, 100 steps",
        overrides={
            "test_mode": True,
            "dummy_data": True,
            "max_steps": 100,
            "no_wandb": True,
            "no_professor_forcing": True,
        },
        entry_point="train_olympiad",
        explanation=(
            "Uses --test-mode (small model) and --dummy-data (skip curriculum). "
            "Fastest possible run for testing code changes. No real training happens."
        ),
    ),
    "single_stage": Preset(
        name="Train Single Stage",
        description="Focus on one stage with no graduation",
        overrides={
            "no_graduation": True,
            "no_professor_forcing": True,
            "answer_weight": 15.0,
            "sharp_logits": True,
            "difficulty": 1.0,
        },
        entry_point="train_olympiad",
        explanation=(
            "Trains on a single stage until max_steps. No graduation, so the model "
            "stays focused. Good defaults for answer weighting and focal loss."
        ),
    ),
}


def get_preset(name: str) -> Preset | None:
    """Get a preset by name."""
    return PRESETS.get(name)


def list_presets() -> list[tuple[str, Preset]]:
    """Return all presets as (key, preset) pairs."""
    return list(PRESETS.items())
