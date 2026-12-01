from fractions import Fraction

from olympiad_data.core.types import ReasoningStep
from olympiad_data.traces import (
    TraceOp,
    TraceStep,
    make_ax_plus_b_trace,
    render_reasoning_steps,
    render_trace_text,
    verify_stage5_linear_trace,
)
from olympiad_data.traces.linear import LinearEquation, LinearExpression


def test_linear_expression_parser_combines_terms():
    expression = LinearExpression.parse("7x - 3x + 14 - 18")

    assert expression.coefficient == 4
    assert expression.constant == -4
    assert expression.evaluate(8) == 28


def test_valid_ax_plus_b_trace_preserves_solution_and_checks_candidate():
    trace = make_ax_plus_b_trace(a=3, b=7, c=22)
    report = verify_stage5_linear_trace(trace)

    assert report.valid is True
    assert report.errors == ()
    assert report.solution == 5
    assert report.checked_steps == 6
    assert [step.op for step in trace] == [
        "restate",
        "move_terms",
        "combine",
        "isolate",
        "result",
        "check",
    ]


def test_broken_move_terms_step_is_rejected_by_solution_semantics():
    source = LinearEquation.parse("3x + 7 = 22")
    trace = (
        TraceStep.from_equation(TraceOp.RESTATE, source, content="$3x + 7 = 22$"),
        TraceStep.from_equation(TraceOp.MOVE_TERMS, "3x = 16", content="$3x = 16$"),
        TraceStep.from_equation(TraceOp.RESULT, "x = 16/3", content="$x = 16/3$"),
        TraceStep.check(source, Fraction(16, 3), content="$3(16/3) + 7 = 22$"),
    )

    report = verify_stage5_linear_trace(trace)

    assert report.valid is False
    assert any("changes solution" in error for error in report.errors)
    assert any("does not satisfy" in error for error in report.errors)


def test_missing_check_is_rejected_for_equation_trace():
    trace = make_ax_plus_b_trace(a=3, b=7, c=22)[:-1]

    report = verify_stage5_linear_trace(trace)

    assert report.valid is False
    assert any("must include a check" in error for error in report.errors)
    assert any("valid substitution check" in error for error in report.errors)


def test_unsupported_operation_label_is_rejected():
    source = LinearEquation.parse("3x + 7 = 22")
    trace = (
        TraceStep.from_equation("subtract_both_sides", source, content="$3x + 7 = 22$"),
        TraceStep.from_equation(TraceOp.RESULT, "x = 5", content="$x = 5$"),
        TraceStep.check(source, 5, content="$3(5) + 7 = 22$"),
    )

    report = verify_stage5_linear_trace(trace)

    assert report.valid is False
    assert any("unsupported operation label" in error for error in report.errors)


def test_result_must_be_assignment_to_solution():
    source = LinearEquation.parse("3x + 7 = 22")
    trace = (
        TraceStep.from_equation(TraceOp.RESTATE, source, content="$3x + 7 = 22$"),
        TraceStep.from_equation(TraceOp.RESULT, "2x = 10", content="$2x = 10$"),
        TraceStep.check(source, 5, content="$3(5) + 7 = 22$"),
    )

    report = verify_stage5_linear_trace(trace)

    assert report.valid is False
    assert any("result must be an assignment" in error for error in report.errors)


def test_render_helpers_emit_existing_reasoning_step_shape():
    trace = make_ax_plus_b_trace(a=3, b=7, c=22)
    rendered_steps = render_reasoning_steps(trace)
    text = render_trace_text(trace)

    assert all(isinstance(step, ReasoningStep) for step in rendered_steps)
    assert [step.operation for step in rendered_steps] == [step.op for step in trace]
    assert "$3x + 7 = 22$ [restate]" in text
    assert "$3(5) + 7 = 22$ [check]" in text
