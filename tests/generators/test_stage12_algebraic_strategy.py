"""Stage 12.1-12.8 algebraic strategy — 2026-07-19 trace-grammar rewrite.

The old signals:/recognize: algebraic cue=/prove_leaf: prose skeleton and the
ASCII sqrt() surface are gone; duplicate lanes are folded (12.3 shifted_product
only, 12.4 cubic_sum+difference_square, 12.5 two boundary lanes, 12.6 one lane,
12.8 square+cube). Every trace is built through trace_dsl.Trace and each answer
is independently recomputed by the certification oracle.
"""

import random
from dataclasses import replace

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


STAGE12 = {
    "12.1": ("hidden_factorization_12_1", ["hidden_factorization", "hidden_difference_square"]),
    "12.2": ("substitution_choice_12_2", ["biquadratic_substitution", "shift_substitution", "biquadratic_domain_filter"]),
    "12.3": ("vieta_transform_12_3", ["shifted_product"]),
    "12.4": ("symmetric_expression_12_4", ["cubic_sum", "difference_square"]),
    "12.5": ("parameter_cases_12_5", ["all_real_boundary", "no_solution_boundary"]),
    "12.6": ("rationalization_conjugates_12_6", ["radical_denominator"]),
    "12.7": ("polynomial_root_constraints_12_7", ["integer_roots_monic_cubic", "root_multiplicity_taxonomy", "factor_theorem_chain"]),
    "12.8": ("identity_construction_12_8", ["reciprocal_square", "reciprocal_cube"]),
}

_FORBIDDEN = ("signals:", "recognize:", "prove_leaf:", "legal_transform:", "sqrt(", "cue=", "path:", "TODO", "placeholder", "+−", "+ -", "--")
# lanes whose answer space is small by nature (root sets over tiny pools, etc.)
_LOWCARD = {"12.2", "12.4", "12.8"}


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(s.content for s in problem.steps)])


def test_stage12_generators_register_exact_substages():
    for stage_id, (name, _pts) in STAGE12.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage12_traces_valid_grounded_and_deterministic():
    for stage_id, (name, pts) in STAGE12.items():
        gen = GeneratorRegistry.get(name)
        assert set(gen.problem_types) == set(pts)
        for pt in pts:
            for seed in range(40):
                p = gen.generate(problem_type=pt, _rng=random.Random(seed))
                p2 = gen.generate(problem_type=pt, _rng=random.Random(seed))
                assert p.stage == stage_id
                assert p.domain == Domain.ALGEBRA
                assert _surface(p) == _surface(p2), (name, pt, seed)
                report = verify_strategy_trace(p.steps)
                assert report.valid, (name, pt, seed, report.errors)
                assert report.strategy_key is None
                assert 4 <= len(p.steps) <= 10
                assert sum(len(s.content) for s in p.steps) <= 400
                contents = [s.content for s in p.steps]
                assert contents[0].startswith("given:")
                assert contents[-1].startswith("answer:")
                assert any(c.startswith(("use:", "route:")) for c in contents)
                for bad in _FORBIDDEN:
                    assert bad not in _surface(p), (name, pt, bad)


def test_stage12_answer_diversity_no_collapse():
    for stage_id, (name, pts) in STAGE12.items():
        gen = GeneratorRegistry.get(name)
        for pt in pts:
            answers = [gen.generate(problem_type=pt, _rng=random.Random(s)).answer for s in range(200)]
            top = max(answers.count(a) for a in set(answers))
            cap = 0.35 if stage_id in _LOWCARD else 0.20
            assert top / len(answers) <= cap, (name, pt, top, len(set(answers)))
            assert len(set(answers)) >= 5, (name, pt, len(set(answers)))


def test_stage12_certify_and_refute_wrong_answer():
    for stage_id, (name, pts) in STAGE12.items():
        gen = GeneratorRegistry.get(name)
        for pt in pts:
            p = gen.generate(problem_type=pt, _rng=random.Random(5))
            report = build_certification_report(p, required_level="C1")
            assert report.accepted, (name, pt, report.checks)
            assert report.achieved_level in {CertificationLevel.C1_ANSWER_ORACLE, CertificationLevel.C2_PROOF_LEAF}
            assert any(
                c.backend == "python-algebra-oracle" and c.id.startswith("algebra_12_") and c.status.value == "verified"
                for c in report.checks
            ), (name, pt, report.checks)

            if "{" in p.answer:
                bad_ans = "{97,98,99}"
            elif "all x" in p.answer:
                bad_ans = p.answer.replace("all x", "no solution")
            elif "no solution" in p.answer:
                bad_ans = p.answer.replace("no solution", "all x")
            elif "multiplicity" in p.answer:
                bad_ans = "97 multiplicity 2; 96 multiplicity 1"
            elif "√" in p.answer:
                bad_ans = "97(" + p.answer + ")"
            else:
                digits = "".join(c for c in p.answer if c.isdigit() or c == "-")
                bad_ans = str(int(digits) + 41)
            bad = replace(p, answer=bad_ans, symbolic_answer=bad_ans)
            bad_report = build_certification_report(bad, required_level="C1")
            assert any(
                c.backend == "python-algebra-oracle" and c.id.startswith("algebra_12_") and c.status.value == "refuted"
                for c in bad_report.checks
            ), (name, pt, bad_ans)


def test_stage12_15_move_count_and_blocked_are_both_reachable():
    """12.15 (olympiad_expansion) rebuilt: computed move count + blocked verdict."""
    gen = GeneratorRegistry.get("algebraic_invariants_12_15")
    answers = {gen.generate(_rng=random.Random(s)).answer for s in range(200)}
    assert "blocked" in answers
    assert any(a.isdigit() for a in answers)
