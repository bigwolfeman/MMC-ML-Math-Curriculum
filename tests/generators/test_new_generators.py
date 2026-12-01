import random
import re
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import olympiad_data.generators  # noqa: F401
from olympiad_data.core.types import Domain
from olympiad_data.curriculum.stages import MAX_STAGE, get_stage_config
from olympiad_data.generators.registry import GeneratorRegistry


def _parse_int_tuple(text: str) -> tuple[int, ...]:
    return tuple(int(value.replace(",", "")) for value in re.findall(r"-?\d[\d,]*", text))


def test_new_stage_configs_exist():
    # 85 = the typed-IR bridge over real NL datasets, the last band (2026-08-10).
    assert MAX_STAGE == 85
    assert get_stage_config(12).name == "Algebraic Strategy II"
    assert get_stage_config(13).name == "Inequalities and Bounding"
    assert get_stage_config(14).name == "Functional Equations"
    assert get_stage_config(15).name == "Combinatorics Strategy"
    assert get_stage_config(16).name == "Advanced Number Theory Strategy"
    assert get_stage_config(17).name == "Mixed Strategy Recognition"
    assert get_stage_config(18).name == "Formalization Bridge"
    assert get_stage_config(19).name == "AIME / Olympiad Mixed Assembly"
    assert get_stage_config("7.1").name == "Strategic Substitution"
    assert get_stage_config("7.7").name == "Functional Equations"
    assert get_stage_config("8.1").name == "Residue Class Cases"
    assert get_stage_config("8.7").name == "Pythagorean Parametrization"
    assert get_stage_config("12.1").name == "Hidden Factorization"
    assert get_stage_config("12.8").name == "Identity Construction"
    assert get_stage_config("13.1").name == "AM-GM Direct"
    assert get_stage_config("13.8").name == "Prove Min / Prove Max"
    assert get_stage_config("14.1").name == "Plug Identity Values"
    assert get_stage_config("14.8").name == "Prove Uniqueness"
    assert get_stage_config("15.1").name == "Complement Counting"
    assert get_stage_config("15.9").name == "Inclusion-Exclusion Overcount Audit"
    assert get_stage_config("16.1").name == "Modular Obstruction"
    assert get_stage_config("16.8").name == "Bounding Integer Solutions"
    assert get_stage_config("17.1").name == "Algebra vs Inequality"
    assert get_stage_config("17.7").name == "Theorem Recognition Mixed Review"
    assert get_stage_config("18.1").name == "Claim Extraction"
    assert get_stage_config("18.8").name == "Final Proof Assembly"
    assert get_stage_config("19.1").name == "AIME Algebra"
    assert get_stage_config("19.9").name == "Proof-Style Olympiad Geometry"
    assert get_stage_config(20).name == "Combinatorics Strategy II"
    assert get_stage_config(21).name == "Geometry Synthesis II"
    assert get_stage_config(22).name == "Inequality and Functional Equation Proofs"
    assert get_stage_config(23).name == "Number Theory Theorem Families"
    assert get_stage_config(28).name == "IMO-Style Multi-Lemma Proof Assembly"
    assert get_stage_config(30).name == "IMO-Lite Certified Proofs"
    assert get_stage_config(31).name == "Probability and Statistics"
    assert get_stage_config(40).name == "Abstract Algebra Proof Assembly"
    assert get_stage_config(41).name == "Combinatorial Modeling"
    assert get_stage_config(57).name == "Formal Proof Atom Bootcamp"
    assert get_stage_config(58).name == "Verified Geometry Synthesis"
    assert get_stage_config(59).name == "Verified Inequalities and Extremal Algebra"
    assert get_stage_config(60).name == "Verified Functional Equations and Algebraic Laws"
    assert get_stage_config(61).name == "Verified Combinatorics and Discrete Structures"
    assert get_stage_config(62).name == "Mixed Verified Proof Assembly"
    assert get_stage_config(63).name == "Radian-Native Geometry Bridge"
    assert get_stage_config(64).name == "Non-Euclidean and Surface Geometry Bridge"
    assert get_stage_config("20.1").name == "Rook Polynomials and Board IE"
    assert get_stage_config("21.15").name == "Geometry Multi-Lemma Assembly"
    assert get_stage_config("22.12").name == "Multi-Branch Proof Assembly"
    assert get_stage_config("23.12").name == "NT Multi-Lemma Proof Assembly"
    assert get_stage_config("28.15").name == "IMO-Lite Full Trace"
    assert get_stage_config("30.12").name == "IMO-Lite Full Mixed Trace"
    assert get_stage_config("31.15").name == "Probability and Statistics Assembly"
    assert get_stage_config("40.12").name == "Mixed Abstract Algebra Assembly"
    assert get_stage_config("41.1").name == "Bijection and Inverse Maps"
    assert get_stage_config("57.7").name == "Lean-Friendly Normal Forms"
    assert get_stage_config("58.2.1").name == "Cyclic Nondegeneracy Gate"
    assert get_stage_config("62.7").name == "Three-Leaf Mixed Assembly"
    assert get_stage_config("63.7").name == "Angular Velocity Exact Radians"
    assert get_stage_config("64.1").name == "Homogeneous Coordinates and Incidence"
    assert get_stage_config("64.8").name == "Hyperbolic Disk and Half-Plane Computations"
    assert get_stage_config("64.13").name == "Projective Curved Geometry Assembly"
    assert get_stage_config("10.11").name == "Exact Trig and Radian Triangle Bridge"
    assert get_stage_config("10.12").name == "Trig Function Density"
    assert get_stage_config("10.13").name == "Trig Geometry Applications"
    assert get_stage_config("11.16").name == "Complex Radian Rotation Bridge"
    assert get_stage_config("11.17").name == "Coordinate and Set Notation Bridge"
    assert get_stage_config("11.18").name == "Complex Plane Notation Bridge"
    assert get_stage_config("11.19").name == "Vector and Matrix Geometry Bridge"


def test_new_generators_are_registered_by_stage():
    assert GeneratorRegistry.for_stage("7.1", instantiate=False) == ["strategy_substitution_7_1"]
    assert GeneratorRegistry.for_stage("7.7", instantiate=False) == ["functional_equation_7_7"]
    assert GeneratorRegistry.for_stage("8.1", instantiate=False) == ["residue_class_cases_8_1"]
    assert GeneratorRegistry.for_stage("8.7", instantiate=False) == ["pythagorean_param_8_7"]
    assert GeneratorRegistry.for_stage("12.1", instantiate=False) == ["hidden_factorization_12_1"]
    assert GeneratorRegistry.for_stage("12.8", instantiate=False) == ["identity_construction_12_8"]
    assert GeneratorRegistry.for_stage("13.1", instantiate=False) == ["am_gm_direct_13_1"]
    assert GeneratorRegistry.for_stage("13.8", instantiate=False) == ["prove_extremum_13_8"]
    assert GeneratorRegistry.for_stage("14.1", instantiate=False) == ["plug_identity_values_14_1"]
    assert GeneratorRegistry.for_stage("14.8", instantiate=False) == ["prove_uniqueness_14_8"]
    assert GeneratorRegistry.for_stage("15.1", instantiate=False) == ["complement_counting_15_1"]
    assert GeneratorRegistry.for_stage("15.9", instantiate=False) == ["inclusion_exclusion_audit_15_9"]
    assert GeneratorRegistry.for_stage("16.1", instantiate=False) == ["modular_obstruction_16_1"]
    assert GeneratorRegistry.for_stage("16.8", instantiate=False) == ["bounding_integer_solutions_16_8"]
    assert GeneratorRegistry.for_stage("17.1", instantiate=False) == ["algebra_vs_inequality_17_1"]
    assert GeneratorRegistry.for_stage("17.7", instantiate=False) == ["theorem_recognition_mixed_17_7"]
    assert GeneratorRegistry.for_stage("18.1", instantiate=False) == ["claim_extraction_18_1"]
    assert GeneratorRegistry.for_stage("18.8", instantiate=False) == ["proof_assembly_18_8"]
    assert GeneratorRegistry.for_stage("19.1", instantiate=False) == ["aime_algebra_19_1"]
    assert GeneratorRegistry.for_stage("19.9", instantiate=False) == ["proof_olympiad_geometry_19_9"]
    assert GeneratorRegistry.for_stage("20.1", instantiate=False) == ["rook_polynomials_board_ie_20_1"]
    assert GeneratorRegistry.for_stage("21.15", instantiate=False) == ["geometry_multi_lemma_assembly_21_15"]
    assert GeneratorRegistry.for_stage("22.12", instantiate=False) == ["multi_branch_proof_assembly_22_12"]
    assert GeneratorRegistry.for_stage("23.12", instantiate=False) == ["nt_multi_lemma_assembly_23_12"]
    assert GeneratorRegistry.for_stage("28.15", instantiate=False) == ["imo_lite_full_trace_28_15"]
    assert GeneratorRegistry.for_stage("30.12", instantiate=False) == ["imo_lite_full_mixed_30_12"]
    assert GeneratorRegistry.for_stage("58.1", instantiate=False) == ["verified_goal_58_1"]
    assert GeneratorRegistry.for_stage("58.2.1", instantiate=False) == ["verified_goal_58_2_1"]
    assert GeneratorRegistry.for_stage("62.7", instantiate=False) == ["verified_goal_62_7"]
    assert GeneratorRegistry.for_stage("10.12", instantiate=False) == ["trig_function_density_10_12"]
    assert GeneratorRegistry.for_stage("10.13", instantiate=False) == ["trig_geometry_applications_10_13"]
    assert GeneratorRegistry.for_stage("11.17", instantiate=False) == ["coordinate_set_notation_bridge_11_17"]
    assert GeneratorRegistry.for_stage("11.18", instantiate=False) == ["complex_plane_notation_bridge_11_18"]
    assert GeneratorRegistry.for_stage("11.19", instantiate=False) == ["vector_matrix_geometry_bridge_11_19"]
    assert GeneratorRegistry.for_stage("64.1", instantiate=False) == ["homogeneous_incidence_64_1"]
    assert GeneratorRegistry.for_stage("64.2", instantiate=False) == ["projective_lines_duality_64_2"]
    assert GeneratorRegistry.for_stage("64.3", instantiate=False) == ["cross_ratio_harmonic_64_3"]
    assert GeneratorRegistry.for_stage("64.4", instantiate=False) == ["affine_invariants_64_4"]
    assert GeneratorRegistry.for_stage("64.5", instantiate=False) == ["inversive_geometry_system_64_5"]
    assert GeneratorRegistry.for_stage("64.6", instantiate=False) == ["mobius_transform_seeds_64_6"]
    assert GeneratorRegistry.for_stage("64.7", instantiate=False) == ["spherical_radian_geometry_64_7"]
    assert GeneratorRegistry.for_stage("64.8", instantiate=False) == ["hyperbolic_disk_half_plane_64_8"]
    assert GeneratorRegistry.for_stage("64.9", instantiate=False) == ["lorentz_klein_model_64_9"]
    assert GeneratorRegistry.for_stage("64.10", instantiate=False) == ["hyperbolic_model_conversion_64_10"]
    assert GeneratorRegistry.for_stage("64.11", instantiate=False) == ["sphere_cone_calculus_geometry_64_11"]
    assert GeneratorRegistry.for_stage("64.12", instantiate=False) == ["transform_selection_bridge_64_12"]
    assert GeneratorRegistry.for_stage("64.13", instantiate=False) == ["curved_geometry_assembly_64_13"]
    assert GeneratorRegistry.for_stage(13, instantiate=False) == []
    assert GeneratorRegistry.for_stage(14, instantiate=False) == []
    assert GeneratorRegistry.for_stage(15, instantiate=False) == []
    assert GeneratorRegistry.for_stage(16, instantiate=False) == []
    assert GeneratorRegistry.for_stage(17, instantiate=False) == []
    assert GeneratorRegistry.for_stage(18, instantiate=False) == []
    assert GeneratorRegistry.for_stage(19, instantiate=False) == []
    assert GeneratorRegistry.for_stage(20, instantiate=False) == []
    assert GeneratorRegistry.for_stage(21, instantiate=False) == []
    assert GeneratorRegistry.for_stage(22, instantiate=False) == []
    assert GeneratorRegistry.for_stage(23, instantiate=False) == []
    assert GeneratorRegistry.for_stage(24, instantiate=False) == []
    assert GeneratorRegistry.for_stage(30, instantiate=False) == []


def test_new_generators_produce_valid_problems():
    expected = [
        ("strategy_substitution_7_1", "7.1", Domain.ALGEBRA),
        ("functional_equation_7_7", "7.7", Domain.ALGEBRA),
        ("residue_class_cases_8_1", "8.1", Domain.NUMBER_THEORY),
        ("pythagorean_param_8_7", "8.7", Domain.NUMBER_THEORY),
        ("hidden_factorization_12_1", "12.1", Domain.ALGEBRA),
        ("identity_construction_12_8", "12.8", Domain.ALGEBRA),
        ("am_gm_direct_13_1", "13.1", Domain.ALGEBRA),
        ("prove_extremum_13_8", "13.8", Domain.ALGEBRA),
        ("plug_identity_values_14_1", "14.1", Domain.ALGEBRA),
        ("prove_uniqueness_14_8", "14.8", Domain.ALGEBRA),
        ("complement_counting_15_1", "15.1", Domain.COMBINATORICS),
        ("inclusion_exclusion_audit_15_9", "15.9", Domain.COMBINATORICS),
        ("modular_obstruction_16_1", "16.1", Domain.NUMBER_THEORY),
        ("bounding_integer_solutions_16_8", "16.8", Domain.NUMBER_THEORY),
        ("algebra_vs_inequality_17_1", "17.1", Domain.ALGEBRA),
        ("theorem_recognition_mixed_17_7", "17.7", Domain.GEOMETRY),
        ("claim_extraction_18_1", "18.1", Domain.ALGEBRA),
        ("proof_assembly_18_8", "18.8", Domain.ALGEBRA),
        ("aime_algebra_19_1", "19.1", Domain.ALGEBRA),
        ("proof_olympiad_geometry_19_9", "19.9", Domain.GEOMETRY),
        ("homogeneous_incidence_64_1", "64.1", Domain.GEOMETRY),
        ("hyperbolic_disk_half_plane_64_8", "64.8", Domain.GEOMETRY),
        ("curved_geometry_assembly_64_13", "64.13", Domain.GEOMETRY),
        ("inclusion_exclusion_8e", -2, Domain.COMBINATORICS),
        ("volume_3d_9h", -2, Domain.GEOMETRY),  # circle_equation_9m deleted 2026-08-01 (D-17)
    ]

    for seed, (name, stage, domain) in enumerate(expected, start=1):
        gen = GeneratorRegistry.get(name)
        problem = gen.generate(difficulty=0.5, _rng=random.Random(seed))
        assert problem.question_template
        assert isinstance(problem.steps, tuple)
        assert problem.steps
        assert problem.answer
        assert problem.stage == stage
        assert problem.domain == domain


def test_stage8_diophantine_family_solution_satisfies_equation():
    gen = GeneratorRegistry.get("diophantine_family_8_6")
    problem = gen.generate(problem_type="integer_family", difficulty=0.5, _rng=random.Random(11))
    a, b, c = (
        int(value.replace(",", ""))
        for value in re.search(r"([\d,]+)x\+([\d,]+)y=([\d,]+)", problem.question_template).groups()
    )
    x0, dx, y0, dy = _parse_int_tuple(problem.answer)
    assert a * x0 + b * y0 == c
    assert a * (x0 + dx) + b * (y0 - dy) == c


def test_stage8_pythagorean_generated_triple_is_valid():
    gen = GeneratorRegistry.get("pythagorean_param_8_7")
    problem = gen.generate(problem_type="generate_triple", difficulty=0.5, _rng=random.Random(17))
    a, b, c = _parse_int_tuple(problem.answer)
    assert a * a + b * b == c * c


def test_stage12_identity_construction_uses_correct_reciprocal_square():
    gen = GeneratorRegistry.get("identity_construction_12_8")
    problem = gen.generate(
        problem_type="reciprocal_square",
        difficulty=0.5,
        _rng=random.Random(19),
    )
    given = problem.steps[0].content.replace("−", "-")
    s = int(re.search(r"x\+1/x=(-?[\d,]+)", given).group(1).replace(",", ""))
    expected = s * s - 2

    assert int(problem.answer.replace(",", "")) == expected
