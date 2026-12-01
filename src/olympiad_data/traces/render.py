"""Rendering helpers for trace examples."""

from __future__ import annotations

from olympiad_data.core.types import ReasoningStep
from olympiad_data.traces.dsl import TraceStep


def render_reasoning_steps(steps: tuple[TraceStep, ...]) -> tuple[ReasoningStep, ...]:
    """Convert trace DSL steps to the existing training ``ReasoningStep`` type."""
    return tuple(
        ReasoningStep(
            content=step.content,
            operation=step.op,
            justification=step.justification,
        )
        for step in steps
    )


def render_trace_text(steps: tuple[TraceStep, ...]) -> str:
    """Render a compact human-inspection view of a trace."""
    return "\n".join(f"{step.content} [{step.op}]" for step in steps)
