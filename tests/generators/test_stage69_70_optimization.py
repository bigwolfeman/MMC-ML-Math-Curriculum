from __future__ import annotations

import random
import re

from olympiad_data.core.types import Domain
from olympiad_data.generators.optimization import numerical_sequential  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry


EXPECTED = {
    "69.1": ("stage69_gradient_descent_69_1", Domain.ALGEBRA),
    "69.2": ("stage69_newton_69_2", Domain.ALGEBRA),
    "69.3": ("stage69_conditioning_69_3", Domain.ALGEBRA),
    "69.4": ("stage69_least_squares_69_4", Domain.ALGEBRA),
    "69.5": ("stage69_logistic_ce_69_5", Domain.ALGEBRA),
    "69.6": ("stage69_regularization_69_6", Domain.ALGEBRA),
    "69.7": ("stage69_ml_assembly_69_7", Domain.ALGEBRA),
    "70.1": ("stage70_bellman_70_1", Domain.COMBINATORICS),
    "70.2": ("stage70_policy_evaluation_70_2", Domain.COMBINATORICS),
    "70.3": ("stage70_policy_improvement_70_3", Domain.COMBINATORICS),
    "70.4": ("stage70_dp_optimization_70_4", Domain.COMBINATORICS),
    "70.5": ("stage70_minimax_70_5", Domain.COMBINATORICS),
    "70.6": ("stage70_sequential_assembly_70_6", Domain.COMBINATORICS),
}

FORBIDDEN_TRACE_TOKENS = (
    "because",
    "therefore",
    "strategy",
    "route",
    "selected",
    "removing",
    "through",
    "lorem",
    "{{",
    "}}",
    "sub=",
    "check=",
    "signals",
    "case=",
    "algebra_leaf",
    "declared",
    "exact_fraction",
)

def _trace(problem) -> tuple[str, ...]:
    return tuple(step.content for step in problem.steps)


def test_stage69_70_registration_and_metadata():
    for stage, (name, domain) in EXPECTED.items():
        assert GeneratorRegistry.for_stage(stage, instantiate=False) == [name]
        generator = GeneratorRegistry.get(name)
        problem = generator.generate(problem_type=generator.problem_types[0], _rng=random.Random(6900))

        assert generator.stage == stage
        assert generator.domain is domain
        assert problem.stage == stage
        assert problem.domain is domain
        assert problem.difficulty == 1.0
        assert problem.symbolic_answer == problem.answer


def test_stage69_70_all_problem_types_are_reachable():
    for index, (stage, (name, _domain)) in enumerate(EXPECTED.items(), start=1):
        generator = GeneratorRegistry.get(name)
        assert len(generator.problem_types) >= 4

        answers = set()
        for offset, problem_type in enumerate(generator.problem_types):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(7000 + index * 10 + offset))
            lines = _trace(problem)

            assert problem.problem_type == problem_type
            assert problem.answer
            assert lines[-1] == f"${problem.answer}$"
            answers.add(problem.answer)

        assert len(answers) >= 2, stage


def test_stage69_70_traces_are_symbolic_wrapped_and_validator_clean():
    for index, (stage, (name, _domain)) in enumerate(EXPECTED.items(), start=1):
        generator = GeneratorRegistry.get(name)
        for offset, problem_type in enumerate(generator.problem_types):
            problem = generator.generate(problem_type=problem_type, _rng=random.Random(7100 + index * 10 + offset))
            lines = _trace(problem)
            lowered = "\n".join(lines).lower()

            assert 4 <= len(lines) <= 8
            assert all(line.startswith("$") and line.endswith("$") for line in lines), (stage, problem_type, lines)
            assert not any(line.startswith(("given:", "goal:", "signals:", "case:", "check:", "answer:")) for line in lines)
            assert all(token not in lowered for token in FORBIDDEN_TRACE_TOKENS), (stage, problem_type, lowered)
            assert "<|" not in lowered


def test_stage69_selected_exact_answers():
    exact = {
        "stage69_gradient_descent_69_1": ("stage69_gradient_descent", "x_1=3"),
        "stage69_gradient_descent_69_1:zero": ("stage69_gradient_descent_zero_step", "x_1=5"),
        # 69.2 minimises a CUBIC (ax³+px²+qx) since 2026-07-25. On the old
        # quadratic a(x−r)² Newton lands on the minimiser in one step, so the
        # answer was always `x_1=r` -- a number printed verbatim in the
        # question. The Newton step on a cubic is a genuine rational update.
        "stage69_newton_69_2": ("stage69_newton", "x_1=23/9"),
        "stage69_newton_69_2:zero_hessian": ("stage69_newton_zero_hessian", "rejected:H_0=0"),
        "stage69_conditioning_69_3": ("stage69_conditioning", "kappa=4"),
        "stage69_least_squares_69_4": ("stage69_least_squares", "x_hat=11/14"),
        # CE is now measured in BITS on dyadic probabilities (as bands
        # 37.2-37.4 already do) instead of the unevaluated symbol `log(4)`,
        # whose argument 1/p no line ever derived. p=1/4 -> CE=2 bits.
        # The minus is U+2212: every number in this band's traces and answers
        # uses one glyph.
        "stage69_logistic_ce_69_5": ("stage69_logistic_ce", "grad=−9/4,CE=2"),
        "stage69_regularization_69_6": ("stage69_regularization", "w_star=2"),
        "stage69_ml_assembly_69_7": ("stage69_ml_assembly", "w_1=1/2,J_1=1/4"),
    }

    for key, (problem_type, answer) in exact.items():
        name = key.split(":", 1)[0]
        problem = GeneratorRegistry.get(name).generate(problem_type=problem_type, _rng=random.Random(69))
        assert problem.answer == answer


def test_stage70_selected_exact_answers():
    exact = {
        "stage70_bellman_70_1": ("stage70_bellman", "V=5,a*={a}"),
        "stage70_bellman_70_1:tie": ("stage70_bellman_tie", "V=4,a*={a,b}"),
        "stage70_policy_evaluation_70_2": ("stage70_policy_evaluation", "V_pi=2"),
        # 70.3 answers with the greedy action set AND the advantage
        # A = max_a Q(s,a) − Q(s,pi_old) since 2026-07-25: the bare action set
        # has exactly 3 possible values, so 438 distinct questions collapsed
        # onto 3 distinct answers.
        "stage70_policy_improvement_70_3": ("stage70_policy_improvement", "pi_new={a},A=2"),
        "stage70_dp_optimization_70_4": ("stage70_dp_optimization", "opt=5"),
        "stage70_minimax_70_5": ("stage70_minimax", "value=3,move={L}"),
        "stage70_sequential_assembly_70_6": ("stage70_sequential_assembly", "V=4,a*={train}"),
    }

    for key, (problem_type, answer) in exact.items():
        name = key.split(":", 1)[0]
        problem = GeneratorRegistry.get(name).generate(problem_type=problem_type, _rng=random.Random(70))
        assert problem.answer == answer


def test_stage69_70_edge_rejection_gates_are_explicit():
    cases = (
        ("stage69_newton_69_2", "stage69_newton_zero_hessian", "H_0=0"),
        ("stage69_conditioning_69_3", "stage69_conditioning_singular", "lambda_min=0"),
        ("stage69_least_squares_69_4", "stage69_least_squares_rank_zero", "rank_zero"),
        ("stage69_logistic_ce_69_5", "stage69_logistic_ce_log_zero", "log(0)"),
        ("stage70_policy_evaluation_70_2", "stage70_policy_evaluation_invalid_probability", "probability_sum"),
    )

    for name, problem_type, marker in cases:
        problem = GeneratorRegistry.get(name).generate(problem_type=problem_type, _rng=random.Random(7200))
        trace = "\n".join(_trace(problem))

        assert problem.answer.startswith("rejected:")
        assert marker in problem.answer or marker in trace
