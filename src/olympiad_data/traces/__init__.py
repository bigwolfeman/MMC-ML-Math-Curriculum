"""Trace DSL and lightweight verifier helpers."""

from olympiad_data.traces.dsl import TraceOp, TraceStep
from olympiad_data.traces.geometry import (
    GEOMETRY_DSL_PREFIXES,
    SUPPORTED_GEOMETRY_THEOREM_KEYS,
    GeometryTraceValidationReport,
    verify_geometry_trace,
)
from olympiad_data.traces.linear import LinearEquation, LinearExpression
from olympiad_data.traces.render import render_reasoning_steps, render_trace_text
from olympiad_data.traces.stage5 import (
    STAGE5_TRACE_POLICY,
    make_ax_plus_b_trace,
)
from olympiad_data.traces.strategy import (
    STRATEGY_DSL_PREFIXES,
    SUPPORTED_STRATEGY_KEYS,
    StrategyTraceValidationReport,
    verify_strategy_trace,
)
from olympiad_data.traces.verifier import (
    TraceVerificationReport,
    verify_stage5_linear_trace,
)

__all__ = [
    "LinearEquation",
    "LinearExpression",
    "GEOMETRY_DSL_PREFIXES",
    "GeometryTraceValidationReport",
    "STAGE5_TRACE_POLICY",
    "STRATEGY_DSL_PREFIXES",
    "SUPPORTED_GEOMETRY_THEOREM_KEYS",
    "SUPPORTED_STRATEGY_KEYS",
    "StrategyTraceValidationReport",
    "TraceOp",
    "TraceStep",
    "TraceVerificationReport",
    "make_ax_plus_b_trace",
    "render_reasoning_steps",
    "render_trace_text",
    "verify_geometry_trace",
    "verify_stage5_linear_trace",
    "verify_strategy_trace",
]
