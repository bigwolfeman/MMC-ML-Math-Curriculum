import random

from olympiad_data.core.types import Domain
from olympiad_data.generators.number_theory import strategy  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry


GENERATOR_BOUNDS = {
    "8.1": ("residue_class_cases_8_1", 4, 4),
    "8.2": ("modular_contradiction_8_2", 3, 4),
    "8.3": ("gcd_euclidean_structure_8_3", 4, 4),
    "8.4": ("prime_valuation_8_4", 4, 5),
    "8.5": ("divisibility_constraints_8_5", 4, 4),
    "8.6": ("diophantine_family_8_6", 3, 5),
    "8.7": ("pythagorean_param_8_7", 4, 4),
}


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def test_stage8_number_theory_strategy_generators_register_exact_substages():
    for stage_id, (name, _min_steps, _max_steps) in GENERATOR_BOUNDS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage8_number_theory_strategy_generators_generate_bounded_traces():
    for stage_id, (name, min_steps, max_steps) in GENERATOR_BOUNDS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(30):
            problem = gen.generate(difficulty=1.0, _rng=random.Random(seed))
            surface = _surface(problem)

            assert problem.stage == stage_id
            assert problem.domain == Domain.NUMBER_THEORY
            assert problem.problem_type in gen.problem_types
            assert min_steps <= len(problem.steps) <= max_steps
            assert problem.question_template
            assert problem.answer
            assert "{{" not in surface
            assert "}}" not in surface
            assert all(step.content.startswith("$") and step.content.endswith("$") for step in problem.steps)


def test_stage8_number_theory_strategy_problem_types_are_reachable():
    for _stage_id, (name, min_steps, max_steps) in GENERATOR_BOUNDS.items():
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=10):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            assert problem.problem_type == problem_type
            assert min_steps <= len(problem.steps) <= max_steps
            assert "{{" not in _surface(problem)


def test_seeded_boundary_residue_case_exposes_minus_one_mod_boundary():
    gen = GeneratorRegistry.get("residue_class_cases_8_1")
    problem = gen.generate(problem_type="boundary_residue", difficulty=1.0, _rng=random.Random(0))
    surface = _surface(problem)

    assert problem.answer == "0"
    assert "\\equiv -1" in surface
    assert "n^2+n" in surface


def test_seeded_diophantine_no_solution_uses_gcd_obstruction():
    gen = GeneratorRegistry.get("diophantine_family_8_6")
    problem = gen.generate(problem_type="no_solution", difficulty=1.0, _rng=random.Random(0))
    surface = _surface(problem)

    assert problem.answer == "no integer solutions"
    assert "\\gcd" in surface
    assert "\\nmid" in surface
    assert "no integer solutions" in surface


def test_seeded_valuation_case_shows_exponent_equation():
    gen = GeneratorRegistry.get("prime_valuation_8_4")
    problem = gen.generate(problem_type="product_power_valuation", difficulty=1.0, _rng=random.Random(4))
    surface = _surface(problem)

    assert problem.answer.isdigit()
    assert "v_" in surface
    assert "v_3= " in surface
    assert "A^rB^s" in surface


def test_edge_weighting_reaches_magnitude_borders_and_gcd_branches():
    samples = {}
    for name in [case[0] for case in GENERATOR_BOUNDS.values()]:
        gen = GeneratorRegistry.get(name)
        samples[name] = "\n".join(
            _surface(gen.generate(difficulty=1.0, _rng=random.Random(seed)))
            for seed in range(160)
        )

    assert "1,000" in samples["residue_class_cases_8_1"]
    assert "1,000" in samples["divisibility_constraints_8_5"]
    assert "999" in samples["gcd_euclidean_structure_8_3"]
    assert "no integer solutions" in samples["diophantine_family_8_6"]
    assert "g=1" in samples["gcd_euclidean_structure_8_3"]
    assert any(f"\n{g}\n" in samples["gcd_euclidean_structure_8_3"] for g in [2, 3, 4, 6])
