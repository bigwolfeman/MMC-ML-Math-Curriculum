import random
import re

from olympiad_data.core.types import Domain
from olympiad_data.generators.algebra import olympiad_expansion  # noqa: F401
from olympiad_data.generators.registry import GeneratorRegistry
from olympiad_data.traces.strategy import verify_strategy_trace


STAGE12_14_GENERATORS = {
    "12.9": "coefficient_comparison_12_9",
    "12.10": "polynomial_remainder_chain_12_10",
    "12.11": "root_taxonomy_degeneracy_12_11",
    "12.12": "complex_root_structure_12_12",
    "12.13": "recurrence_algebra_12_13",
    "12.14": "parameter_loci_12_14",
    "12.15": "algebraic_invariants_12_15",
    "12.16": "multi_lemma_algebra_chain_12_16",
    "13.9": "weighted_am_gm_13_9",
    "13.10": "holder_generalized_cauchy_13_10",
    "13.11": "jensen_tangent_bounds_13_11",
    "13.12": "schur_uvw_lite_13_12",
    "13.13": "sos_decomposition_13_13",
    "13.14": "homogenization_13_14",
    "13.15": "boundary_equality_audit_13_15",
    "13.16": "inequality_family_recognition_13_16",
    "14.9": "substitution_dependency_graph_14_9",
    "14.10": "surjective_preimage_picking_14_10",
    "14.11": "constant_zero_identity_degeneracy_14_11",
    "14.12": "composition_iteration_14_12",
    "14.13": "domain_specific_fe_14_13",
    "14.14": "existence_uniqueness_fe_14_14",
    "14.15": "multi_branch_fe_parameters_14_15",
    "14.16": "fe_recognition_distractors_14_16",
}

STAGE12_TRACE_LABELS = {
    "identity_construction",
    "polynomial_root_constraints",
    "symmetric_expression",
    "substitution_choice",
    "parameter_cases",
    "invariant_strategy",
    "vieta_transform",
}


def _surface(problem) -> str:
    return "\n".join([problem.question_template, problem.answer, *(step.content for step in problem.steps)])


def _parse_int(value: str) -> int:
    return int(value.replace(",", ""))


def _parse_finite_domain(content: str) -> set[int] | None:
    match = re.search(r"domain: finite=\{([^}]*)\}", content)
    if not match:
        return None
    raw_values = [item.strip() for item in match.group(1).split(",") if item.strip()]
    return {_parse_int(item) for item in raw_values}


def _has_trace_label(text: str, label: str) -> bool:
    normalized = text.lower()
    return label in normalized or label.replace("_", " ") in normalized


def test_stage12_14_expansion_generators_register_exact_substages():
    for stage_id, name in STAGE12_14_GENERATORS.items():
        assert GeneratorRegistry.for_stage(stage_id, instantiate=False) == [name]


def test_stage12_14_expansion_generators_emit_valid_strategy_traces():
    for stage_id, name in STAGE12_14_GENERATORS.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(40):
            problem = gen.generate(difficulty=0.2, _rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)
            surface = _surface(problem)

            assert problem.stage == stage_id
            assert problem.domain == Domain.ALGEBRA
            assert problem.difficulty == 1.0
            assert problem.problem_type in gen.problem_types
            if stage_id.startswith("14."):
                # 14.9-16 rewrite: compact executed traces (5-8 lines) with a route:.
                assert 4 <= len(problem.steps) <= 10
                assert any(step.content.startswith(("use:", "route:")) for step in problem.steps)
            elif stage_id.startswith("12."):
                assert 5 <= len(problem.steps) <= 13
                assert "strategy=" not in surface
                assert "key=" not in surface
                assert report.strategy_key is None
                assert not any(_has_trace_label(surface, label) for label in STAGE12_TRACE_LABELS)
            else:
                # 13.9-16 rewrite: compact trace_dsl traces (6-10 lines) that
                # execute the named theorem and compute a numeric answer.
                assert 6 <= len(problem.steps) <= 11
                assert any(step.content.startswith(("use:", "route:")) for step in problem.steps)
            assert report.valid, report.errors
            assert "{{" not in surface
            assert "}}" not in surface
            assert "TODO" not in surface
            assert "placeholder" not in surface.lower()


def test_stage12_14_problem_types_are_reachable():
    for name in STAGE12_14_GENERATORS.values():
        gen = GeneratorRegistry.get(name)
        for seed, problem_type in enumerate(gen.problem_types, start=1214):
            problem = gen.generate(problem_type=problem_type, _rng=random.Random(seed))
            report = verify_strategy_trace(problem.steps)

            assert problem.problem_type == problem_type
            assert report.valid, report.errors


def test_stage12_14_edge_and_legality_markers_surface():
    combined = "\n".join(
        _surface(GeneratorRegistry.get(name).generate(_rng=random.Random(seed)))
        for name in STAGE12_14_GENERATORS.values()
        for seed in range(80)
    )

    assert "0" in combined
    # 12.9-16 rewrite: magnitudes capped; new executed surfaces below.
    assert "conj_root" in combined          # 12.12 conjugate-root structure
    assert "min moves" in combined          # 12.15 rebuilt move-count invariant
    assert "f(0)=0" in combined
    assert "status=certified" not in combined
    # 14.9-16 rewrite: the fe_candidate/codomain/claim prose liturgy became eight
    # distinct executed surfaces with computed answers + honest reject strata.
    assert "no preimage" in combined          # 14.10 surjective reject
    assert "undefined" in combined            # 14.13 domain-gate reject
    assert "survivor at" in combined          # 14.11 candidate testing
    assert "each value forced" in combined    # 14.14 forcing chain
    assert "route: iterate_base" in combined or "route: table_lookup" in combined  # 14.16
    # 13.9-16 rewrite: the boundary/equality liturgy became a computed slack audit.
    assert "slack at" in combined
    assert "r⁴+s⁴" in combined              # 12.16 two-lemma symmetric chain


def test_stage14_expansion_answers_computed_and_certified():
    """14.9-16 rewrite: each stage EXECUTES its own surface (no shared +marker
    liturgy) with a computed, C2-certifiable answer that varies with the data."""
    from olympiad_data.certification import CertificationLevel, build_certification_report

    fe_exp = {
        "14.9": "substitution_dependency_graph_14_9",
        "14.10": "surjective_preimage_picking_14_10",
        "14.11": "constant_zero_identity_degeneracy_14_11",
        "14.12": "composition_iteration_14_12",
        "14.13": "domain_specific_fe_14_13",
        "14.14": "existence_uniqueness_fe_14_14",
        "14.15": "multi_branch_fe_parameters_14_15",
        "14.16": "fe_recognition_distractors_14_16",
    }
    lowcard = {"14.10", "14.16"}
    for stage_id, name in fe_exp.items():
        gen = GeneratorRegistry.get(name)
        answers = [gen.generate(_rng=random.Random(s)).answer for s in range(120)]
        top = max(answers.count(a) for a in set(answers))
        cap = 0.45 if stage_id in lowcard else 0.25
        assert top / len(answers) <= cap, (stage_id, top, len(set(answers)))
        assert len(set(answers)) >= (3 if stage_id in lowcard else 5), (stage_id, len(set(answers)))

        for seed in range(16):
            p = gen.generate(_rng=random.Random(seed))
            report = build_certification_report(p, required_level="C2")
            assert report.accepted, (stage_id, report.checks)
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF
            assert any(
                c.backend == "python-algebra-oracle" and c.id.startswith("fe_") and c.status.value == "verified"
                for c in report.checks
            ), (stage_id, p.answer)


# --- 13.9-13.16 trace-grammar rewrite (band A): diversity + certification -----

_INEQ_EXPANSION = {
    "13.9": "weighted_am_gm_13_9",
    "13.10": "holder_generalized_cauchy_13_10",
    "13.11": "jensen_tangent_bounds_13_11",
    "13.12": "schur_uvw_lite_13_12",
    "13.13": "sos_decomposition_13_13",
    "13.14": "homogenization_13_14",
    "13.15": "boundary_equality_audit_13_15",
    "13.16": "inequality_family_recognition_13_16",
}
_INEQ_LANES = ("core", "edge", "denominator", "equality", "boundary", "zero_scale", "distractor")


def test_stage13_expansion_answers_are_computed_not_lane_constants():
    """Every 13.9-16 lane must vary its answer with the DATA (the old 5/8
    stages returned one constant verdict string per stage)."""
    for stage_id, name in _INEQ_EXPANSION.items():
        gen = GeneratorRegistry.get(name)
        for lane in _INEQ_LANES:
            answers = [gen.generate(problem_type=lane, _rng=random.Random(s)).answer for s in range(120)]
            top = max(answers.count(a) for a in set(answers))
            # 13.14 is a bounded-label classification stage (degree in {1,2,3} + reject).
            cap = 0.45 if stage_id == "13.14" else 0.25
            assert top / len(answers) <= cap, (stage_id, lane, top, len(set(answers)))
            assert len(set(answers)) >= (4 if stage_id == "13.14" else 5), (stage_id, lane, len(set(answers)))


def test_stage13_expansion_certifies_c2_and_refutes_wrong_answer():
    from dataclasses import replace

    from olympiad_data.certification import CertificationLevel, build_certification_report

    for stage_id, name in _INEQ_EXPANSION.items():
        gen = GeneratorRegistry.get(name)
        for seed in range(24):
            p = gen.generate(_rng=random.Random(seed))
            report = build_certification_report(p, required_level="C2")
            assert report.accepted, (stage_id, report.checks)
            assert report.achieved_level is CertificationLevel.C2_PROOF_LEAF, stage_id
            assert any(
                c.backend == "python-algebra-oracle" and c.id.startswith("ineq_") and c.status.value == "verified"
                for c in report.checks
            ), (stage_id, p.answer)

            digits = "".join(ch for ch in p.answer if ch.isdigit()) or "0"
            bad = replace(p, answer=str(int(digits) + 13), symbolic_answer=str(int(digits) + 13))
            bad_report = build_certification_report(bad, required_level="C2")
            assert any(
                c.backend == "python-algebra-oracle" and c.id.startswith("ineq_") and c.status.value == "refuted"
                for c in bad_report.checks
            ), (stage_id, p.answer)
