import math
import random
import re

import pytest

import olympiad_data.generators  # noqa: F401
from olympiad_data.core.types import Domain
from olympiad_data.generators.number_theory.advanced_strategy import _valuation
from olympiad_data.generators.number_theory.theorem_families import (
    _crt_system,
    _linear_congruence_solutions,
    _lte_power_difference,
    _residue_table,
    _sigma,
)
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.generators.trace_dsl import _OPS
from olympiad_data.traces.strategy import verify_strategy_trace


STAGE16_23_GENERATORS = {
    # same_residue_pair (echo-answer lane) retired in the 2026-07-20 rewrite.
    "16.9": ("non_coprime_crt_16_9", {"crt_construction"}),
    "16.10": ("modular_inverse_gcd_16_10", {"crt_construction", "gcd_normalization"}),
    "16.11": ("euler_fermat_wilson_16_11", {"order_modulo"}),
    "16.12": ("multiplicative_functions_16_12", {"order_modulo"}),
    "16.13": ("quadratic_residues_16_13", {"modular_obstruction"}),
    "16.14": ("pell_type_16_14", {"bounding_integer_solutions"}),
    "16.15": ("sum_two_squares_16_15", {"modular_obstruction", "bounding_integer_solutions"}),
    "16.16": ("exponential_diophantine_16_16", {"modular_obstruction", "bounding_integer_solutions"}),
    "16.17": ("padic_edge_cases_16_17", {"valuation_lifting"}),
    "16.18": ("nt_recognition_distractors_16_18", {"theorem_recognition_mixed"}),
    "23.1": ("euler_fermat_wilson_23_1", {"order_modulo"}),
    "23.2": ("non_coprime_linear_congruences_23_2", {"gcd_normalization"}),
    "23.3": ("crt_compatibility_graph_23_3", {"crt_construction"}),
    "23.4": ("multiplicative_functions_proofs_23_4", {"order_modulo"}),
    "23.5": ("quadratic_residue_contradictions_23_5", {"modular_obstruction"}),
    "23.6": ("lte_padic_proofs_23_6", {"valuation_lifting"}),
    "23.7": ("infinite_descent_ii_23_7", {"infinite_descent"}),
    "23.8": ("vieta_jumping_ii_23_8", {"vieta_jumping"}),
    "23.9": ("pell_recurrence_solutions_23_9", {"bounding_integer_solutions"}),
    "23.10": ("sum_two_squares_obstructions_23_10", {"modular_obstruction"}),
    "23.11": ("exponential_diophantine_assembly_23_11", {"modular_obstruction", "bounding_integer_solutions"}),
    "23.12": ("nt_multi_lemma_assembly_23_12", {"proof_assembly"}),
}


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _trace_surface(problem) -> str:
    return "\n".join(step.content for step in problem.steps)


def _assert_canonical_grammar(problem) -> None:
    """The 2026-07-20 trace-grammar contract for stages 16.9-18 + 23.x.

    Fails if the old liturgy skeleton comes back (``legal_transform:`` /
    ``signals:`` / the strategy-key markers) and passes only when every trace
    line is a canonical, registered trace_dsl op. This is the regression guard
    for the coupled 16.9-18 / 23.x rewrite: the base classes and their band-B
    subclasses must emit the same canonical grammar.
    """
    trace_surface = _trace_surface(problem)
    # The deleted liturgy MUST be gone.
    for forbidden in (
        "legal_transform:",
        "signals:",
        "strategy=",
        "strategy: key=",
        "recognize:",
        "cue=",
        "route=",
        "branch=",
    ):
        assert forbidden not in trace_surface, (forbidden, trace_surface)
    # Every emitted op is in the closed, registered trace_dsl vocabulary.
    for step in problem.steps:
        assert step.operation in _OPS, (step.operation, _OPS.keys())
    # Structural contract enforced by Trace.build().
    ops = [step.operation for step in problem.steps]
    assert ops[0] == "given", ops
    assert ops[-1] == "answer", ops
    assert "goal" in ops[:3], ops
    assert any(op in ("check", "qed") for op in ops), ops


def _ints(text: str) -> list[int]:
    return [int(value.replace(",", "")) for value in re.findall(r"-?\d[\d,]*", text)]


def test_stage16_23_number_theory_generators_register_exact_substages():
    for stage_id, (name, _strategy_keys) in STAGE16_23_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage16_23_number_theory_generators_emit_valid_strategy_traces():
    for stage_id, (name, _strategy_keys) in STAGE16_23_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(40):
            problem = gen.generate(difficulty=0.2, _rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)
            surface = _surface(problem)

            assert problem.stage == stage_id
            assert problem.domain == Domain.NUMBER_THEORY
            assert problem.difficulty == 1.0
            assert problem.problem_type in gen.problem_types
            # Proof-band assembly (23.12) opts up to 12 lines; others stay compact.
            assert 6 <= len(problem.steps) <= 12
            assert report.valid, report.errors
            _assert_canonical_grammar(problem)
            assert "{{" not in surface
            assert "}}" not in surface
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()
            assert "through" not in _trace_surface(problem)


def test_stage16_23_number_theory_problem_types_are_reachable():
    for _stage_id, (name, _strategy_keys) in STAGE16_23_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=900):
            problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)

            assert problem.problem_type == problem_type
            assert report.valid, report.errors
            _assert_canonical_grammar(problem)


def test_stage23_impossibility_answers_are_computed_witnesses_not_constants():
    """23.7 (infinite descent) and 23.10 (two-square obstruction) previously
    collapsed the 10x-weighted answer channel to a constant impossibility string.
    Each answer must now be a COMPUTED witness that varies per lane (descended
    object / blocking prime / forbidden residue)."""
    banned = {"no positive integer solutions", "no representation", "no solution"}
    for name in ("infinite_descent_ii_23_7", "sum_two_squares_obstructions_23_10"):
        gen = GeneratorRegistry.get(name)
        for problem_type in gen.problem_types:
            answers = set()
            for seed in range(60):
                problem = gen.generate(problem_type=problem_type, difficulty=1.0, _rng=random.Random(seed))
                assert problem.answer.strip().lower() not in banned, (name, problem_type, problem.answer)
                # a computed integer witness (descended object / prime / residue)
                assert problem.answer.replace(",", "").lstrip("−-").isdigit(), (name, problem_type, problem.answer)
                assert problem.numeric_answer is not None
                answers.add(problem.answer)
            # per-lane: no collapsed constant answer channel
            assert len(answers) >= 2, (name, problem_type, answers)


def test_stage16_18_recognition_is_sampled_not_a_lookup_table():
    """16.18 was four hardcoded instances (one fixed given per lane). The
    rewrite samples fresh data every draw, so the given line must vary widely
    while the answer stays the route label (the classification target)."""
    gen = GeneratorRegistry.get("nt_recognition_distractors_16_18")
    for problem_type in gen.problem_types:
        givens = {
            gen.generate(problem_type=problem_type, _rng=random.Random(seed)).steps[0].content
            for seed in range(60)
        }
        # far more than the single hardcoded instance the old lane emitted
        assert len(givens) >= 5, (problem_type, givens)
        for line in givens:
            assert "nt_theorem_choice" not in line  # the leaf is not the given


def test_number_theory_crt_and_gcd_legality_helpers_cover_edges():
    assert _crt_system(((2, 6), (8, 9))) == (8, 18)
    assert _crt_system(((2, 6), (3, 9))) is None
    with pytest.raises(ValueError, match="greater than 1"):
        _crt_system(((0, 1), (0, 5)))
    with pytest.raises(ValueError, match="at least one"):
        _crt_system(())

    assert _linear_congruence_solutions(6, 8, 10) == [3, 8]
    assert _linear_congruence_solutions(6, 1, 10) == []
    with pytest.raises(ValueError, match="greater than 1"):
        _linear_congruence_solutions(1, 1, 1)


def test_number_theory_padic_residue_and_divisor_helpers_cover_edges():
    assert _lte_power_difference(3, 2, 2) == 3
    assert _lte_power_difference(9, 24, 2) == 6
    with pytest.raises(ValueError, match="p=2"):
        _lte_power_difference(4, 2, 2)
    with pytest.raises(ValueError, match="p=2"):
        _lte_power_difference(3, 3, 2)
    with pytest.raises(ValueError, match="base-1"):
        _lte_power_difference(2, 3, 3)

    assert _residue_table(2, 4) == {0, 1}
    with pytest.raises(ValueError, match="greater than 1"):
        _residue_table(2, 1)
    with pytest.raises(ValueError, match="positive"):
        _residue_table(0, 5)

    assert _sigma(1) == 1
    assert _sigma(13) == 14
    assert _sigma(16) == 31
    assert _sigma(36) == 91
    with pytest.raises(ValueError, match="positive"):
        _sigma(0)


def test_number_theory_expansion_sweeps_hit_required_edge_cases():
    combined = {
        name: "\n".join(_surface(GeneratorRegistry.get(name).generate(_rng=random.Random(seed))) for seed in range(320))
        for name, _strategy_keys in STAGE16_23_GENERATORS.values()
    }

    assert "no solution" in combined["non_coprime_crt_16_9"]
    assert "no inverse" in combined["modular_inverse_gcd_16_10"]
    assert "solutions mod" in combined["modular_inverse_gcd_16_10"]
    assert "Euler invalid" in combined["euler_fermat_wilson_16_11"]
    assert "n=1" in combined["multiplicative_functions_16_12"]
    assert "square_residues=" in combined["quadratic_residues_16_13"]
    assert "prime=2" in combined["padic_edge_cases_16_17"]
    assert "value=0" in combined["padic_edge_cases_16_17"]
    assert "pairwise_compatibility=" in combined["crt_compatibility_graph_23_3"]
    assert "nt_theorem_choice" in combined["nt_recognition_distractors_16_18"]
    # No liturgy skeleton survives anywhere in the swept surfaces.
    for surface in combined.values():
        assert "legal_transform:" not in surface
        assert "signals:" not in surface


def test_non_coprime_crt_samples_are_semantically_legal():
    gen = GeneratorRegistry.get("non_coprime_crt_16_9")
    for seed in range(80):
        problem = gen.generate(_rng=random.Random(seed))
        a, m1, b, m2 = _ints(problem.steps[0].content)
        gcd = math.gcd(m1, m2)
        if problem.answer == "no solution":
            assert (b - a) % gcd != 0
        else:
            residue, modulus = _ints(problem.answer)
            assert modulus == m1 * m2 // gcd
            assert residue % m1 == a
            assert residue % m2 == b


def test_stage16_17_lte_invalid_is_branch_audit_and_finite_valuation_exists():
    assert _valuation(4**3 - 1, 7) == 1

    gen = GeneratorRegistry.get("padic_edge_cases_16_17")
    for seed in range(80):
        problem = gen.generate(problem_type="lte_invalid", _rng=random.Random(seed))
        prime, base, exponent = _ints(problem.steps[0].content)
        surface = _surface(problem)

        assert problem.answer == "odd-prime branch invalid"
        assert "finite valuation request" not in surface
        assert "goal: LTE branch legality" in surface
        # the audit rejects only the branch, and never claims the valuation is infinite
        assert (base - 1) % prime != 0
        assert _valuation(base**exponent - 1, prime) >= 0


def test_stage16_14_pell_first_solution_includes_minimality_ledger():
    gen = GeneratorRegistry.get("pell_type_16_14")
    for seed in range(80):
        problem = gen.generate(problem_type="first_solution", _rng=random.Random(seed))
        d_match = re.search(r"x\^2-(\d[\d,]*)y\^2=1", problem.steps[0].content)
        assert d_match is not None
        d = int(d_match.group(1).replace(",", ""))
        x, y = _ints(problem.answer)
        step_ops = [step.operation for step in problem.steps]
        surface = _surface(problem)

        assert "minimality_ledger" in surface
        assert step_ops.index("bound") < step_ops.index("construct")
        assert x * x - d * y * y == 1
        for smaller_y in range(1, y):
            candidate = 1 + d * smaller_y * smaller_y
            root = math.isqrt(candidate)
            assert root * root != candidate


def test_stage23_1_euler_valid_prime_modulus_never_says_composite():
    gen = GeneratorRegistry.get("euler_fermat_wilson_23_1")
    found_prime_euler = False
    for seed in range(240):
        problem = gen.generate(problem_type="euler_valid", _rng=random.Random(seed))
        base, exponent, modulus = _ints(problem.steps[0].content)
        surface = _surface(problem)

        assert pow(base, exponent, modulus) == int(problem.answer.replace(",", ""))
        # the canonical trace never emits a false "composite modulus" claim
        assert "composite modulus" not in surface
        if modulus == 101:
            found_prime_euler = True

    assert found_prime_euler
