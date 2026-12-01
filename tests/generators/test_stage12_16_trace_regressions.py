import random
import re

import olympiad_data.generators  # noqa: F401
from olympiad_data.generators.algebra import olympiad_expansion  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


PRIORITY_CASES = (
    ("polynomial_remainder_chain_12_10", ("core", "edge", "precondition", "alternate")),
    ("cauchy_engel_13_2", ("weighted_two_variable_minimum", "three_variable_engel_minimum")),
    ("prove_extremum_13_8", ("completed_square_minimum", "completed_square_maximum", "sos_two_variable_minimum")),
    ("compare_substitutions_14_2", ("shift_difference_telescopes", "two_anchor_linear_value", "backward_shift_legality")),
    ("invariant_strategy_15_5", ("parity_reachability", "domino_coloring_obstruction", "checker_jump_color")),
)

FORBIDDEN_TRACE_MARKERS = (
    "route=",
    "stage=",
    "lane=",
    "P_domain",
    "P_anchor",
    "branch: core branch",
    "branch: boundary branch",
    "branch: precondition branch",
    "branch: alternate branch",
)


def _trace_surface(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _normalized_signal(content: str) -> str:
    content = re.sub(r"-?\d[\d,]*(?:/\d[\d,]*)?", "<n>", content)
    return re.sub(r"\s+", " ", content).strip()


def test_priority_stage12_16_traces_do_not_emit_control_metadata():
    for generator_name, problem_types in PRIORITY_CASES:
        gen = GeneratorRegistry.get(generator_name)
        for problem_type in problem_types:
            for seed in range(30):
                problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
                trace = _trace_surface(problem)
                report = verify_strategy_trace(problem.steps)

                assert report.valid, (generator_name, problem_type, seed, report.errors)
                for marker in FORBIDDEN_TRACE_MARKERS:
                    assert marker not in trace, (generator_name, problem_type, seed, marker, trace)


def test_priority_stage12_16_signal_templates_are_stable_per_problem_type():
    for generator_name, problem_types in PRIORITY_CASES:
        gen = GeneratorRegistry.get(generator_name)
        for problem_type in problem_types:
            signal_templates = set()
            operation_sequences = set()
            uses_new_grammar = False
            for seed in range(40):
                problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
                operation_sequences.add(tuple(step.operation for step in problem.steps))
                signal_templates.update(
                    _normalized_signal(step.content)
                    for step in problem.steps
                    if step.content.startswith("signals:")
                )
                if any(step.content.startswith(("use:", "route:")) for step in problem.steps):
                    uses_new_grammar = True

            assert len(operation_sequences) == 1, (generator_name, problem_type, operation_sequences)
            if uses_new_grammar:
                # trace_dsl grammar (band A rewrite) replaced the signals: skeleton
                # with a use:/route: tactic step; there is no signals: template.
                assert not signal_templates, (generator_name, problem_type, signal_templates)
            else:
                assert len(signal_templates) == 1, (generator_name, problem_type, signal_templates)
