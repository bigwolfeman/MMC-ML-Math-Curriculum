"""Typed semantic IR for natural-language -> symbolic-compute routing.

The data contract from .agents/notes/archived/ai-notes/07-09-2026/NLP-Olympiad-Transition-Overhaul/
PLAN.md ("Training record contract"): every paired reasoning example has a
structured, executable, certified source record independent of any renderer.

Submodules:
    schema      Fact / Relation / IRRecord dataclasses (fail-fast on syntax)
    expr        safe expression trees (parse/evaluate/render; no eval())
    executor    deterministic relation-DAG execution over exact Fractions
    render      canonical trace renderer + parser + oracle-prefix ladder
    validators  fail-closed certification battery (PLAN.md checks)
    split       leakage-safe deterministic split keys (sha256)
"""

from olympiad_data.ir.executor import (
    ComputeStep,
    ExecutionResult,
    IRExecutionError,
    answer_matches,
    derive_proof_steps,
    execute_record,
)
from olympiad_data.ir.expr import (
    IREvaluationError,
    IRSyntaxError,
    canonicalize_expression,
    evaluate,
    free_variables,
    parse_expression,
    render_expression,
)
from olympiad_data.ir.render import (
    IRParseError,
    OraclePrefixLevel,
    parse_trace,
    render_prefix,
    render_trace,
)
from olympiad_data.ir.schema import (
    Fact,
    IRRecord,
    IRSchemaError,
    Provenance,
    ProvenanceKind,
    Relation,
    RelationLiteral,
)
from olympiad_data.ir.split import (
    assign_split,
    base_problem_key,
    dag_shape_key,
    paraphrase_family_key,
)
from olympiad_data.ir.validators import (
    ALL_VALIDATORS,
    IRCheck,
    IRValidationReport,
    certify_ir,
    validate_defined_before_use,
    validate_execution,
    validate_grounding,
    validate_literal_grounding,
    validate_no_dead_steps,
    validate_no_derived_as_given,
    validate_perturbation,
    validate_round_trip,
)
from olympiad_data.ir.values import IRValueError, format_number, parse_number

__all__ = (
    "ALL_VALIDATORS",
    "ComputeStep",
    "ExecutionResult",
    "Fact",
    "IRCheck",
    "IREvaluationError",
    "IRExecutionError",
    "IRParseError",
    "IRRecord",
    "IRSchemaError",
    "IRSyntaxError",
    "IRValidationReport",
    "IRValueError",
    "OraclePrefixLevel",
    "Provenance",
    "ProvenanceKind",
    "Relation",
    "RelationLiteral",
    "answer_matches",
    "assign_split",
    "base_problem_key",
    "canonicalize_expression",
    "certify_ir",
    "dag_shape_key",
    "derive_proof_steps",
    "evaluate",
    "execute_record",
    "format_number",
    "free_variables",
    "paraphrase_family_key",
    "parse_expression",
    "parse_number",
    "parse_trace",
    "render_expression",
    "render_prefix",
    "render_trace",
    "validate_defined_before_use",
    "validate_execution",
    "validate_grounding",
    "validate_literal_grounding",
    "validate_no_dead_steps",
    "validate_no_derived_as_given",
    "validate_perturbation",
    "validate_round_trip",
)
