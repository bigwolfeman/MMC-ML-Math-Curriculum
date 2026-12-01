"""Stage 14.1-14.8 functional-equation strategy — 2026-07-19 trace-grammar rewrite.

The old prose skeleton (signals:/legal_transform:/claim:/prove_leaf:/
derive_property:/use_property:/domain:/codomain:) is gone; every trace is built
through trace_dsl.Trace. Notable fixes asserted here: 14.5 zero_solution_degeneracy
states the query point n (ungrounded-n bug), 14.3/14.6 tables are sampled (not
hardcoded), 14.7 continuity boundary is off 0 so c is computed.
"""

import random
import re
from dataclasses import replace

import olympiad_data.generators  # noqa: F401
from olympiad_data.certification import CertificationLevel, build_certification_report
from olympiad_data.core.types import Domain
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


STAGE14 = {
    "14.1": ("plug_identity_values_14_1", ["zero_reveals_constant", "integer_codomain_check", "positive_domain_legality"]),
    "14.2": ("compare_substitutions_14_2", ["shift_difference_telescopes", "two_anchor_linear_value", "backward_shift_legality"]),
    "14.3": ("injective_surjective_14_3", ["injective_collapse", "surjective_missing_preimage", "bijective_inverse_lookup"]),
    "14.4": ("parity_additivity_14_4", ["additive_integer_value", "odd_function_negation", "zero_from_additivity"]),
    "14.5": ("constrained_cauchy_14_5", ["multiplicative_from_addition", "nonzero_f0_forced", "zero_solution_degeneracy"]),
    "14.6": ("finite_domain_table_14_6", ["iterate_finite_table", "compose_two_tables", "fixed_point_orbit", "inverse_table_lookup"]),
    "14.7": ("branch_constraints_14_7", ["piecewise_continuity_parameter", "piecewise_branch_value", "domain_gap_reject"]),
    "14.8": ("prove_uniqueness_14_8", ["linear_function_unique", "affine_degeneracy_branch"]),
}

# lanes whose answer is an intentional low-weight constant edge case
_CONST_LANES = {"zero_from_additivity", "nonzero_f0_forced", "zero_solution_degeneracy", "domain_gap_reject"}
# stages whose numeric answer space is small by nature (finite codomain / labels)
_LOWCARD = {"injective_surjective_14_3", "finite_domain_table_14_6"}
# generators with a documented weighted edge lane: check the aggregate value cap
_WEIGHTED = ["parity_additivity_14_4", "constrained_cauchy_14_5", "branch_constraints_14_7"]

_FORBIDDEN = ("signals:", "legal_transform:", "prove_leaf:", "derive_property:", "use_property:", "claim:", "TODO", "placeholder")


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(s.content for s in problem.steps)])


def test_stage14_generators_register_exact_substages():
    for stage_id, (name, _pts) in STAGE14.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage14_traces_valid_grounded_and_deterministic():
    for stage_id, (name, pts) in STAGE14.items():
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
                assert 4 <= len(p.steps) <= 11
                assert sum(len(s.content) for s in p.steps) <= 400
                contents = [s.content for s in p.steps]
                assert contents[0].startswith("given:")
                assert contents[-1].startswith("answer:")
                assert any(c.startswith(("use:", "route:")) for c in contents)
                for bad in _FORBIDDEN:
                    assert bad not in _surface(p), (name, pt, bad)


def test_stage14_5_zero_degeneracy_states_query_point():
    """The flagship ungrounded-n bug: the query point n must appear in the question."""
    gen = GeneratorRegistry.get("constrained_cauchy_14_5")
    for seed in range(80):
        p = gen.generate(problem_type="zero_solution_degeneracy", _rng=random.Random(seed))
        goal = next(s.content for s in p.steps if s.content.startswith("goal:"))
        n = re.search(r"f\((\d+)\)", goal).group(1)
        assert n in p.question_template, (seed, p.question_template, goal)


def test_stage14_answer_diversity_no_collapse():
    for _stage_id, (name, pts) in STAGE14.items():
        gen = GeneratorRegistry.get(name)
        for pt in pts:
            if pt in _CONST_LANES:
                continue  # documented weighted edge lane; checked in aggregate below
            answers = [gen.generate(problem_type=pt, _rng=random.Random(s)).answer for s in range(200)]
            top = max(answers.count(a) for a in set(answers))
            cap = 0.45 if name in _LOWCARD else 0.25
            assert top / len(answers) <= cap, (name, pt, top, len(set(answers)))
            assert len(set(answers)) >= (3 if name in _LOWCARD else 5), (name, pt, len(set(answers)))


def test_stage14_weighted_generators_no_answer_value_exceeds_15pct():
    for name in _WEIGHTED:
        gen = GeneratorRegistry.get(name)
        answers = [gen.generate(_rng=random.Random(s)).answer for s in range(1000)]
        top = max(answers.count(a) for a in set(answers))
        assert top / len(answers) <= 0.15, (name, max(set(answers), key=answers.count), top)


def test_stage14_certify_c2_and_refute_wrong_answer():
    for _stage_id, (name, pts) in STAGE14.items():
        gen = GeneratorRegistry.get(name)
        for pt in pts:
            p = gen.generate(problem_type=pt, _rng=random.Random(3))
            report = build_certification_report(p, required_level="C2")
            assert report.accepted, (name, pt, report.checks)
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
            assert any(
                c.backend == "python-algebra-oracle" and c.id.startswith("fe_") and c.status.value == "verified"
                for c in report.checks
            ), (name, pt)

            bad_ans = str(int("".join(ch for ch in p.answer if ch.isdigit()) or "0") + 7) if any(ch.isdigit() for ch in p.answer) else "wronglabel"
            bad = replace(p, answer=bad_ans, symbolic_answer=bad_ans)
            bad_report = build_certification_report(bad, required_level="C2")
            assert any(
                c.backend == "python-algebra-oracle" and c.id.startswith("fe_") and c.status.value == "refuted"
                for c in bad_report.checks
            ), (name, pt)
