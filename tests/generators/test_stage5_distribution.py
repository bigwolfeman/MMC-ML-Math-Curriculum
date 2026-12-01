from __future__ import annotations

import random

import pytest

from olympiad_data.certification import certify_problem
from olympiad_data.generators.algebra.pre_algebra import (
    AlgDistribLgGenerator,
    AlgDistribSmGenerator,
)


@pytest.mark.parametrize(
    ("generator_cls", "zero_offset_type"),
    [
        (AlgDistribSmGenerator, "distrib_sm_zero_offset"),
        (AlgDistribLgGenerator, "distrib_lg_zero_offset"),
    ],
)
def test_zero_offset_distribution_has_seven_distinct_executable_steps(
    generator_cls,
    zero_offset_type: str,
) -> None:
    generator = generator_cls()

    for seed in range(64):
        problem = generator.generate(
            problem_type=zero_offset_type,
            _rng=random.Random(seed),
        )
        contents = [step.content for step in problem.steps]
        operations = [step.operation for step in problem.steps]

        assert len(contents) == 7
        assert len(set(contents)) == len(contents)
        assert operations == [
            "restate",
            "distribute",
            "subtract",
            "simplify",
            "divide",
            "result",
            "check",
        ]
        assert " + 0 = " in contents[1]
        assert " − 0" in contents[2]


@pytest.mark.parametrize("generator_cls", [AlgDistribSmGenerator, AlgDistribLgGenerator])
def test_distribution_sweep_has_no_repeated_trace_lines(generator_cls) -> None:
    generator = generator_cls()

    for seed in range(1_200):
        problem = generator.generate(_rng=random.Random(seed))
        contents = [step.content for step in problem.steps]
        assert len(contents) == 7
        assert len(set(contents)) == len(contents), (
            seed,
            problem.problem_type,
            contents,
        )
        certify_problem(
            problem,
            required_level=None,
            policy="olympiad_certified",
        )


@pytest.mark.parametrize("generator_cls", [AlgDistribSmGenerator, AlgDistribLgGenerator])
def test_only_zero_offset_problem_type_generates_degenerate_parentheses(generator_cls) -> None:
    generator = generator_cls()

    for problem_type in generator.problem_types:
        for seed in range(64):
            problem = generator.generate(
                problem_type=problem_type,
                _rng=random.Random(seed),
            )
            original_equation = problem.steps[0].content
            if "zero_offset" in problem_type:
                assert "(x) =" in original_equation
            else:
                assert "(x) =" not in original_equation
