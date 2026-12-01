"""Wizard engine: question flow state machine.

Drives the interactive Q&A through sequential question groups.
Each group inspects accumulated state to decide which questions to show.
"""

from __future__ import annotations

from typing import Any

from tools.wizard.cli import WizardCLI, Choice
from tools.wizard.knowledge import ParameterKnowledge
from tools.wizard.presets import PRESETS, Preset
from tools.wizard.config_reader import list_run_configs, list_checkpoints
from tools.wizard.builder import CommandBuilder, BuiltCommand
from tools.wizard.validator import CommandValidator
from tools.wizard.output import OutputFormatter


class WizardEngine:
    """Drives the interactive wizard flow."""

    def __init__(self):
        self.cli = WizardCLI()
        self.knowledge = ParameterKnowledge()
        self.builder = CommandBuilder(self.knowledge)
        self.validator = CommandValidator(self.knowledge)
        self.output = OutputFormatter(self.cli.console)

        # Wizard state: attr -> value
        self.state: dict[str, Any] = {}
        # Track which params were explicitly set by user
        self._explicit: set[str] = set()

    def run(self) -> list[BuiltCommand]:
        """Execute the full wizard flow."""
        self.cli.banner()

        # Step 1: Intent
        intent = self._ask_intent()

        # Step 2: Apply preset or continue to detailed questions
        if intent == "preset_applied":
            pass  # State already populated
        elif intent == "resume":
            self._ask_resume()
        elif intent == "multi_stage":
            self._ask_run_config()
        elif intent == "ablation":
            self._setup_ablation()
        else:
            # "train_stage" or "single_stage" — full flow
            self._ask_model()
            self._ask_curriculum()

        # Step 3: Hardware / performance (unless preset handled everything)
        if intent not in ("preset_applied",):
            self._ask_hardware()

        # Step 4: Advanced tweaks (optional)
        if intent not in ("preset_applied", "resume"):
            self._offer_advanced()

        # Step 5: Validate
        self.state["_explicit"] = self._explicit
        result = self.validator.validate(self.state)

        if result.errors or result.warnings or result.info:
            self.cli.section("Validation")
            conflicts = []
            for desc, res in result.errors:
                conflicts.append(("error", desc, res))
            for desc, res in result.warnings:
                conflicts.append(("warning", desc, res))
            for desc in result.info:
                conflicts.append(("info", desc, ""))
            self.cli.show_conflicts(conflicts)

            if result.has_errors:
                self.cli.console.print("\n[red bold]Cannot proceed with errors. Please re-run and fix the above.[/]")
                return []

        # Step 6: Build and display
        commands = self.builder.build(self.state)

        self.cli.section("Result")
        self.output.display(commands)

        # Step 7: Offer to save
        self.output.offer_save(commands)

        return commands

    # ------------------------------------------------------------------
    # Question Groups
    # ------------------------------------------------------------------

    def _ask_intent(self) -> str:
        """Step 1: What are you trying to do?"""
        self.cli.section("What do you want to do?")

        options = [
            Choice("smoke_test", "Quick smoke test", "Verify installation (< 1 min)"),
            Choice("single_stage", "Train a specific stage", "Single-stage training with full control"),
            Choice("multi_stage", "Run multi-stage curriculum", "Use a run config for staged training"),
            Choice("resume", "Resume from checkpoint", "Continue a previous training run"),
            Choice("ablation", "Ablation experiment", "Compare configurations side-by-side"),
            Choice("debug", "Debug configuration", "Small model, dummy data"),
        ]

        choice = self.cli.ask_choice("Select your goal:", options)

        if choice.key == "smoke_test":
            self._apply_preset("smoke_test")
            return "preset_applied"
        elif choice.key == "debug":
            self._apply_preset("debug_quick")
            return "preset_applied"
        elif choice.key == "single_stage":
            self._apply_preset("single_stage")
            return "single_stage"

        return choice.key

    def _apply_preset(self, preset_key: str):
        """Apply a preset's overrides to the state."""
        preset = PRESETS.get(preset_key)
        if not preset:
            return

        self.cli.show_info(preset.name, preset.explanation)

        for attr, value in preset.overrides.items():
            self.state[attr] = value
            self._explicit.add(attr)

        self.state["entry_point"] = preset.entry_point

    def _ask_model(self):
        """Model selection."""
        self.cli.section("Model Configuration")

        choice = self.cli.ask_choice(
            "Which model architecture?",
            [
                Choice("titanmac", "TitanMAC", "Transformer + neural long-term memory (primary)"),
                Choice("blueberry", "Blueberry", "Vanilla transformer baseline"),
            ],
            default="titanmac",
        )
        self._set("model", choice.key)

        if choice.key == "titanmac":
            use_mem = self.cli.ask_yes_no("Enable neural memory?", default=True)
            self._set("use_neural_memory", use_mem)

            if use_mem:
                variant = self.cli.ask_choice(
                    "Memory variant?",
                    [
                        Choice("MAC", "MAC (Memory as Context)", "Most stable, prepends memory tokens"),
                        Choice("MAG", "MAG (Memory as Gate)", "Gates attention with memory signals"),
                        Choice("MAL", "MAL (Memory as Layer)", "Experimental, may be flawed"),
                    ],
                    default="MAC",
                )
                self._set("titans_variant", variant.key)
        else:
            self._set("use_neural_memory", False)

    def _ask_curriculum(self):
        """Curriculum configuration."""
        self.cli.section("Curriculum")
        self.cli.show_stage_table()

        stage = self.cli.ask_string("Starting stage?", default="0")
        self._set("start_stage", stage)

        if not self.state.get("no_graduation", False):
            grad = self.cli.ask_yes_no("Enable automatic graduation?", default=False)
            if not grad:
                self._set("no_graduation", True)
            else:
                self._set("no_graduation", False)
                self.cli.show_info(
                    "Graduation",
                    "Model graduates when avg loss < grok_threshold for grok_window steps.\n"
                    "Default: loss < 0.003 for 600 steps."
                )

    def _ask_run_config(self):
        """Run config selection for multi-stage training."""
        self.cli.section("Run Configuration")
        self.state["entry_point"] = "run_config"

        configs = list_run_configs()
        if not configs:
            self.cli.show_warning("No run configs found in configs/runs/")
            self.cli.console.print("  Falling back to direct CLI mode.")
            self.state["entry_point"] = "train_olympiad"
            self._ask_model()
            self._ask_curriculum()
            return

        options = []
        for cfg in configs:
            desc = cfg.get("description", "")
            n = cfg.get("num_stages", "?")
            options.append(Choice(cfg["name"], cfg["name"], f"{desc} ({n} stages)"))

        choice = self.cli.ask_choice("Select run config:", options)
        self._set("run", choice.key)

    def _ask_resume(self):
        """Resume from checkpoint."""
        self.cli.section("Resume Training")
        self.state["entry_point"] = "train_olympiad"

        checkpoints = list_checkpoints()
        if checkpoints:
            self.cli.console.print("\n  [bold]Available checkpoints:[/]")
            for i, ckpt in enumerate(checkpoints[:10], 1):
                step = ckpt.get("step", "?")
                self.cli.console.print(f"    {i}. {ckpt['name']}  [dim](step {step})[/]")

        path = self.cli.ask_string("Checkpoint path?", default=checkpoints[0]["path"] if checkpoints else None)
        self._set("resume", path)

        # Model selection still needed for correct architecture
        self._ask_model()

    def _setup_ablation(self):
        """Setup ablation experiment."""
        self.cli.section("Ablation Experiment")
        self.state["is_ablation"] = True
        self.state["entry_point"] = "train_olympiad"

        self.cli.show_info(
            "Memory Ablation",
            "This will generate TWO commands:\n"
            "  1. TitanMAC WITH neural memory\n"
            "  2. TitanMAC WITHOUT neural memory\n\n"
            "Both use identical hyperparameters for fair comparison."
        )

        self._set("model", "titanmac")
        self._ask_curriculum()

    def _ask_hardware(self):
        """Hardware and performance settings."""
        self.cli.section("Hardware & Performance")

        gpu_choice = self.cli.ask_choice(
            "What GPU are you using?",
            [
                Choice("5090", "RTX 5090", "32 GB VRAM (no flash attention)"),
                Choice("4090", "RTX 4090", "24 GB VRAM"),
                Choice("3090", "RTX 3090", "24 GB VRAM"),
                Choice("other", "Other", "Will use conservative defaults"),
            ],
        )
        self.state["gpu_type"] = gpu_choice.key

        # Suggest batch size based on GPU
        gpu_batch_suggestions = {
            "5090": 128,
            "4090": 64,
            "3090": 64,
            "other": 32,
        }
        suggested = gpu_batch_suggestions.get(gpu_choice.key, 32)

        # Only ask if not already set by a preset
        if "batch_size" not in self._explicit:
            batch = self.cli.ask_int(
                f"Batch size? (suggested: {suggested} for {gpu_choice.key})",
                default=suggested,
                min_val=1,
                max_val=512,
            )
            self._set("batch_size", batch)

        # WandB
        if "no_wandb" not in self._explicit:
            use_wandb = self.cli.ask_yes_no("Enable WandB logging?", default=True)
            if not use_wandb:
                self._set("no_wandb", True)
            else:
                project = self.cli.ask_string("WandB project name?", default="olympiad-ai")
                self._set("wandb_project", project)

    def _offer_advanced(self):
        """Optional advanced parameter tweaks."""
        want_advanced = self.cli.ask_yes_no("\nConfigure advanced parameters?", default=False)
        if not want_advanced:
            return

        self.cli.section("Advanced Configuration")

        # Learning rate
        if "learning_rate" not in self._explicit:
            lr = self.cli.ask_float("Learning rate?", default=3e-4)
            self._set("learning_rate", lr)

        # Answer weight
        if "answer_weight" not in self._explicit:
            aw = self.cli.ask_float(
                "Answer token weight? (5=balanced, 10-15=aggressive)",
                default=15.0,
            )
            self._set("answer_weight", aw)

        # Sharp logits
        if "sharp_logits" not in self._explicit:
            sharp = self.cli.ask_yes_no("Enable focal + margin loss (deterministic math)?", default=True)
            self._set("sharp_logits", sharp)

        # Professor forcing
        if "no_professor_forcing" not in self._explicit:
            pf = self.cli.ask_yes_no(
                "Disable professor forcing? (faster, recommended for most experiments)",
                default=True,
            )
            self._set("no_professor_forcing", pf)

        # Eval frequency
        if "eval_every" not in self._explicit:
            ev = self.cli.ask_int("Evaluate every N steps?", default=400)
            self._set("eval_every", ev)

        # Max steps
        if "max_steps" not in self._explicit:
            ms = self.cli.ask_int("Maximum training steps?", default=100000)
            self._set("max_steps", ms)

        # Memory tweaks (if memory enabled)
        if self.state.get("use_neural_memory", True) and self.state.get("model") == "titanmac":
            want_mem = self.cli.ask_yes_no("Configure neural memory parameters?", default=False)
            if want_mem:
                self._ask_memory_tweaks()

    def _ask_memory_tweaks(self):
        """Neural memory parameter tweaks."""
        self.cli.section("Neural Memory Tweaks")

        theta_lr = self.cli.ask_float(
            "Memory theta LR? (0.001=stable, 0.01=risky)",
            default=0.001,
        )
        self._set("memory_theta_lr", theta_lr)

        gate_max = self.cli.ask_float(
            "Memory gate max? (0.3=stable, prevents co-adaptation)",
            default=0.3,
        )
        self._set("memory_gate_max", gate_max)

        warmup = self.cli.ask_int(
            "Memory warmup steps? (0=immediate, 400=recommended)",
            default=400,
        )
        self._set("memory_warmup_steps", warmup)

        rampup = self.cli.ask_int(
            "Memory rampup steps? (gradual activation after warmup)",
            default=400,
        )
        self._set("memory_rampup_steps", rampup)

    # ------------------------------------------------------------------
    # State helpers
    # ------------------------------------------------------------------

    def _set(self, attr: str, value: Any):
        """Set a state value and mark it as explicitly set."""
        self.state[attr] = value
        self._explicit.add(attr)
