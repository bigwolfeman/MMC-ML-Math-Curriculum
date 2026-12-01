"""Conflict detection and command validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from tools.wizard.knowledge import ParameterKnowledge, Conflict


@dataclass
class ValidationResult:
    """Result of validating a wizard state."""

    valid: bool = True
    errors: list[tuple[str, str]] = field(default_factory=list)  # (description, resolution)
    warnings: list[tuple[str, str]] = field(default_factory=list)
    info: list[str] = field(default_factory=list)

    @property
    def has_errors(self) -> bool:
        return len(self.errors) > 0


class CommandValidator:
    """Validates wizard state against known conflicts and constraints."""

    def __init__(self, knowledge: ParameterKnowledge):
        self.knowledge = knowledge

    def validate(self, state: dict[str, Any]) -> ValidationResult:
        """Check state for conflicts and return results."""
        result = ValidationResult()

        # Check registered conflicts
        triggered = self.knowledge.check_conflicts(state)
        for conflict in triggered:
            if conflict.severity == "error":
                result.valid = False
                result.errors.append((conflict.description, conflict.resolution))
            elif conflict.severity == "warning":
                result.warnings.append((conflict.description, conflict.resolution))
            else:
                result.info.append(conflict.description)

        # Additional structural checks
        self._check_batch_vram(state, result)
        self._check_stage_validity(state, result)

        return result

    def _check_batch_vram(self, state: dict[str, Any], result: ValidationResult):
        """Estimate VRAM usage and warn if likely to OOM."""
        batch = state.get("batch_size", 32)
        seq = state.get("max_seq_len", 2048)
        gpu = state.get("gpu_type", "unknown")
        use_amp = not state.get("no_amp", False)
        grad_ckpt = state.get("gradient_checkpointing", True)

        # Very rough VRAM estimate for 120M model
        # Base: ~0.5 GB model, ~0.5 GB optimizer states
        # Per-sample: ~seq_len * d_model * 4 bytes * num_layers
        # With AMP: roughly 0.6x
        # With grad checkpoint: roughly 0.7x
        per_sample_mb = (seq * 768 * 4 * 12) / (1024 * 1024)  # ~36 MB at seq=512
        if use_amp:
            per_sample_mb *= 0.6
        if grad_ckpt:
            per_sample_mb *= 0.7

        total_gb = (batch * per_sample_mb) / 1024 + 1.0  # +1 GB overhead

        vram_limits = {"5090": 32, "4090": 24, "3090": 24}
        limit = vram_limits.get(gpu, 24)

        if total_gb > limit * 0.9:
            result.warnings.append((
                f"Estimated VRAM usage ({total_gb:.1f} GB) may exceed {gpu} capacity ({limit} GB). "
                f"batch_size={batch}, max_seq_len={seq}.",
                f"Try reducing --batch-size to {max(1, batch // 2)} or --max-seq-len to {seq // 2}.",
            ))

    def _check_stage_validity(self, state: dict[str, Any], result: ValidationResult):
        """Check if the start stage looks valid."""
        stage = state.get("start_stage", "1")
        if stage is None:
            return

        # Known valid stage prefixes
        valid_prefixes = {str(stage) for stage in range(86)}
        base = stage.split(".")[0]
        if base not in valid_prefixes:
            result.warnings.append((
                f"Stage '{stage}' doesn't match known bands (0-85).",
                "Check documentation/references/stages/manifest.md for valid stage IDs.",
            ))
