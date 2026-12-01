"""Shape verifier for exact computational traces in bridge Stages 63-70.

These stages teach compact symbolic calculation rather than proof-strategy
selection. Requiring the strategy DSL would add false ``recognize`` prose to
otherwise canonical math. This verifier instead makes the actual contract
explicit and fail-closed: every line is a labelled, math-wrapped symbolic step.
"""
from __future__ import annotations

from dataclasses import dataclass
import re

from olympiad_data.generators.base import Problem
from olympiad_data.traces.tools import VerificationResult


_FORBIDDEN_MARKERS = ("<|S|>", "<|A|>", "<|T|>")
_UNRESOLVED_SLOT = re.compile(r"\{\{[A-Za-z_][^{}]*\}\}")


@dataclass(frozen=True, slots=True)
class ComputationalTraceValidationReport:
    valid: bool
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    checked_steps: int
    strategy_key: str | None = None
    solver_results: tuple[VerificationResult, ...] = ()
    mode: str = "computational"

    def raise_for_errors(self) -> None:
        if not self.valid:
            raise ValueError("; ".join(self.errors))


def verify_computational_trace(problem: Problem) -> ComputationalTraceValidationReport:
    errors: list[str] = []
    steps = tuple(problem.steps)
    if not steps:
        return ComputationalTraceValidationReport(
            valid=False,
            errors=("trace must contain at least one step",),
            warnings=(),
            checked_steps=0,
        )

    for index, step in enumerate(steps):
        content = str(getattr(step, "content", "")).strip()
        operation = getattr(step, "operation", None)
        if not content:
            errors.append(f"step {index}: content cannot be empty")
        elif not (content.startswith("$") and content.endswith("$")):
            errors.append(f"step {index}: computational step must be wrapped in $...$: {content!r}")
        elif len(content) <= 2:
            errors.append(f"step {index}: computational step cannot be empty math")
        for marker in _FORBIDDEN_MARKERS:
            if marker in content:
                errors.append(f"step {index}: forbidden marker {marker!r} in trace content")
        if _UNRESOLVED_SLOT.search(content):
            errors.append(f"step {index}: unresolved slot marker in trace content")
        if not isinstance(operation, str) or not operation.strip():
            errors.append(f"step {index}: computational step requires an operation label")

    return ComputationalTraceValidationReport(
        valid=not errors,
        errors=tuple(errors),
        warnings=(),
        checked_steps=len(steps),
    )


def is_computational_certification_stage(stage: int | str) -> bool:
    return str(stage).split(".", 1)[0] in {
        "6", "7", "8", "63", "64", "65", "66", "67", "68", "69", "70"
    }
