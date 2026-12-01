"""Command builder: converts wizard state to executable CLI commands."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from tools.wizard.knowledge import ParameterKnowledge, PARAM_BY_ATTR, ParamInfo


@dataclass
class BuiltCommand:
    """A fully built CLI command with metadata."""

    command: str  # Full command string
    flags: list[tuple[str, str, str]]  # (flag, value, explanation)
    entry_point: str  # "train_olympiad" or "run_config"
    label: str = ""  # Optional label (for ablation: "with memory", "without memory")


class CommandBuilder:
    """Builds CLI commands from wizard state."""

    def __init__(self, knowledge: ParameterKnowledge):
        self.knowledge = knowledge

    def build(self, state: dict[str, Any]) -> list[BuiltCommand]:
        """Convert wizard state to one or more executable commands.

        Returns a list because ablation presets generate multiple commands.
        """
        entry_point = state.get("entry_point", "train_olympiad")
        is_ablation = state.get("is_ablation", False)

        if is_ablation:
            return self._build_ablation(state)
        elif entry_point == "run_config":
            return [self._build_run_config(state)]
        else:
            return [self._build_train_olympiad(state)]

    def _build_train_olympiad(self, state: dict[str, Any], label: str = "") -> BuiltCommand:
        """Build a python src/train_olympiad.py command."""
        parts = ["python src/train_olympiad.py"]
        flags: list[tuple[str, str, str]] = []

        # Ordered list of attrs to include (maintains readable command order)
        flag_order = [
            # Core
            "config", "model",
            # Training
            "batch_size", "learning_rate", "max_steps", "warmup_steps",
            # Sequence
            "max_seq_len",
            # Curriculum
            "start_stage", "end_stage", "difficulty",
            "no_graduation", "grok_threshold", "grok_window",
            "no_lookback", "preview",
            # Neural memory
            "use_neural_memory", "titans_variant",
            "memory_theta_lr", "memory_warmup_steps", "memory_rampup_steps",
            "memory_gate_max",
            # Loss
            "answer_weight", "sharp_logits", "focal_gamma", "margin", "margin_lambda",
            "format_mode",
            # Eval
            "eval_every", "sample_every", "wandb_project", "wandb_run_name",
            "no_wandb", "aime_magnitude", "held_out_eval",
            # Professor forcing
            "no_professor_forcing", "fr_seq_len",
            # Checkpointing
            "resume", "checkpoint_dir", "save_every", "nocheckpoint",
            # Performance
            "no_amp", "gradient_checkpointing", "compile",
            # Optimizers
            "use_deep_nested_optimizer", "trust_optimizer",
            "snell_optimizer_v11",
            # Debug
            "test_mode", "dummy_data",
            # Run config
            "run",
        ]

        explicit = state.get("_explicit", set())

        for attr in flag_order:
            if attr not in state:
                continue

            value = state[attr]
            param_info = PARAM_BY_ATTR.get(attr)
            if param_info is None:
                continue

            # Skip if same as default and not explicitly set
            if attr not in explicit and value == param_info.default:
                continue

            # Skip None values
            if value is None:
                continue

            flag_str, val_str = self._format_flag(param_info, value)
            if flag_str:
                parts.append(flag_str)
                flags.append((param_info.name, val_str, param_info.short_help))

        command = " \\\n  ".join(parts)
        return BuiltCommand(
            command=command,
            flags=flags,
            entry_point="train_olympiad",
            label=label,
        )

    def _build_run_config(self, state: dict[str, Any]) -> BuiltCommand:
        """Build a command using the run config system."""
        run_name = state.get("run", "")
        parts = ["python src/train_olympiad.py", f"--run {run_name}"]
        flags: list[tuple[str, str, str]] = [
            ("--run", run_name, f"Run config: {run_name}"),
        ]

        # Add any overrides the user explicitly set
        explicit = state.get("_explicit", set())
        override_attrs = ["batch_size", "learning_rate", "eval_every", "no_wandb",
                          "wandb_project", "wandb_run_name", "resume", "max_steps"]

        for attr in override_attrs:
            if attr in explicit and attr in state:
                value = state[attr]
                param_info = PARAM_BY_ATTR.get(attr)
                if param_info and value is not None:
                    flag_str, val_str = self._format_flag(param_info, value)
                    if flag_str:
                        parts.append(flag_str)
                        flags.append((param_info.name, val_str, f"Override: {param_info.short_help}"))

        command = " \\\n  ".join(parts)
        return BuiltCommand(
            command=command,
            flags=flags,
            entry_point="run_config",
        )

    def _build_ablation(self, state: dict[str, Any]) -> list[BuiltCommand]:
        """Build two commands for ablation comparison."""
        # Command 1: with memory
        state_with = dict(state)
        state_with["use_neural_memory"] = True
        state_with["wandb_run_name"] = state.get("wandb_run_name", "titanmac-with-memory")
        if "wandb_run_name" not in state_with.get("_explicit", set()):
            state_with["wandb_run_name"] = "titanmac-with-memory"
        state_with.pop("is_ablation", None)
        cmd_with = self._build_train_olympiad(state_with, label="WITH neural memory")

        # Command 2: without memory
        state_without = dict(state)
        state_without["use_neural_memory"] = False
        state_without["wandb_run_name"] = "titanmac-no-memory"
        state_without.pop("is_ablation", None)
        # Need to explicitly mark use_neural_memory=False since it differs from default
        explicit = set(state_without.get("_explicit", set()))
        explicit.add("use_neural_memory")
        state_without["_explicit"] = explicit
        cmd_without = self._build_train_olympiad(state_without, label="WITHOUT neural memory")

        return [cmd_with, cmd_without]

    def _format_flag(self, param: ParamInfo, value: Any) -> tuple[str, str]:
        """Format a parameter as a CLI flag string.

        Returns (flag_string, display_value) or ("", "") if should be skipped.
        """
        if param.type == "flag":
            if value:
                return param.name, "true"
            else:
                return "", ""
        elif param.type == "int":
            return f"{param.name} {value}", str(value)
        elif param.type == "float":
            # Use scientific notation for very small/large numbers
            if abs(value) < 0.001 or abs(value) >= 10000:
                return f"{param.name} {value:.1e}", f"{value:.1e}"
            return f"{param.name} {value}", str(value)
        elif param.type == "str":
            return f"{param.name} {value}", str(value)
        return "", ""
