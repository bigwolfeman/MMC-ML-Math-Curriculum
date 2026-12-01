"""`max_digits` must not be a parameter that is accepted and then ignored.

The per-stage numeric-width hook is fully plumbed and almost entirely inert.
`SUBSTAGE_CONFIGS` sets `max_digits` on 306 substages; `shard_manager` reads it
and passes it to `generate(max_digits=..., min_digits=...)` on every draw; and
131 generator classes name it -- **in their signature only**.

This is a trap rather than a mere defect. Setting `max_digits: 6` on a stage
config is a one-line change that reads as a successful number-space widening,
produces byte-identical training data, and fails silently: no error, no warning,
and until this file, no test. Anyone attacking number space the obvious way will
"fix" it and change nothing.

**Measured 2026-08-01, and it corrects the record.** The tracking entry (D-10)
says the hook is inert above band 11 but "populated and honored" in bands 1-11.
It is not. Capping a generator at ONE digit and asking for its largest numeral
-- the decisive direction, since widening a non-binding cap legitimately changes
nothing -- leaves **344 of 348 (stage, generator) pairs completely unaffected**,
across every band that sets the parameter at all:

    10.1  inscribed_angle_10_1   max_digits=4 -> largest numeral 358
    10.2  cyclic_quadrilateral   max_digits=4 -> largest numeral 179

For many of these the parameter is not merely ignored but *meaningless* -- a
degree measure is not an operand width, and clamping an inscribed-angle stage to
one-digit angles would be nonsense. That is the point: **the config can ask for
something the generator has no way to provide, and nothing says so.** The fix
recorded in D-10 is "honor the keyword or delete it from the signatures"; until
one of those happens, this gate makes the silence loud.

It is a two-way ledger on purpose. Adding a new inert config FAILS, and so does
repairing one without shrinking the list -- a known-defect list that silently
absorbs a fix is how debt becomes permanent.
"""
from __future__ import annotations

import random
import re

import olympiad_data.generators  # noqa: F401  registers every generator
from olympiad_data.curriculum.stages import SUBSTAGE_CONFIGS
from olympiad_data.generators.registry import GeneratorRegistry

DRAWS = 12

# (substage_id)::(generator_name) pairs whose drawn numerals are provably
# unaffected by `max_digits`. Frozen 2026-08-01. This list should only ever
# SHRINK.
KNOWN_INERT = frozenset({
    "10.10::radian_native_bridge_10_10",
    "10.11::trig_radian_triangle_bridge_10_11",
    "10.12::trig_function_density_10_12",
    "10.13::trig_geometry_applications_10_13",
    "10.1::inscribed_angle_10_1",
    "10.2::cyclic_quadrilateral_10_2",
    "10.3::tangent_chord_angle_10_3",
    "10.4::chord_intersection_power_10_4",
    "10.5::secant_tangent_power_10_5",
    "10.6::tangent_lengths_equal_10_6",
    "10.7::radical_axis_power_10_7",
    "10.8::external_secant_tangent_angle_10_8",
    "10.9::line_circle_strategy_10_9",
    "11.10::mass_points_11_10",
    "11.11::homothety_scale_11_11",
    "11.12::inversion_power_11_12",
    "11.13::angle_bisector_ratio_11_13",
    "11.15::auxiliary_construction_discovery_11_15",
    "11.16::complex_radian_rotation_bridge_11_16",
    "11.17::coordinate_set_notation_bridge_11_17",
    "11.18::complex_plane_notation_bridge_11_18",
    "11.19::vector_matrix_geometry_bridge_11_19",
    "11.1::ceva_ratio_11_1",
    "11.2::menelaus_ratio_11_2",
    "11.3::centroid_median_ratio_11_3",
    "11.4::coordinate_line_intersection_11_4",
    "11.5::affine_section_ratio_11_5",
    "11.6::reflection_rotation_11_6",
    "11.7::shoelace_area_11_7",
    "11.8::ptolemy_cyclic_11_8",
    "11.9::stewart_median_11_9",
    "2.10.1::multiplication_3x1_2j1",
    "2.10.2::multiplication_3x2_2j2",
    "2.10.3::multiplication_3x3_2j3",
    "2.11.1::division_3div1_2k1",
    "2.11.2::division_3div2_2k2",
    "2.11.3::division_3div3_2k3",
    "2.11::division_3digit_2k",
    "2.12.1::multiplication_4x1_2l1",
    "2.12.2::multiplication_4x2_2l2",
    "2.12.3::multiplication_4x3_2l3",
    "2.12.4::multiplication_4x4_2l4",
    "2.12::multiplication_4digit_2l",
    "2.13::division_4digit_2m",
    "2.14::mixed_add_sub_3digit_2n",
    "2.14::mixed_all_ops_3digit",
    "2.15::mixed_all_ops_4digit",
    "2.16.1::pemdas_1_2digit_1",
    "2.16.2::pemdas_1_2digit_2",
    "2.16.3::pemdas_1_2digit_3",
    "2.16::pemdas_1_2digit",
    "2.17.1::pemdas_3_4digit_1",
    "2.17.2::pemdas_3_4digit_2",
    "2.17.3::pemdas_3_4digit_3",
    "2.17.4::pemdas_3_4digit_4",
    "2.17.5::pemdas_3_4digit_5",
    "2.17::pemdas_3_4digit",
    "2.18.1::pemdas_5_6digit_1",
    "2.18.2::pemdas_5_6digit_2",
    "2.18.3::pemdas_5_6digit_3",
    "2.18::pemdas_5_6digit",
    "2.19::pemdas_7_8digit",
    "2.1::addition_substage_2a",
    "2.20::comparison_2u",
    "2.21::comparison_2v",
    "2.22::comparison_2w",
    "2.23::comparison_2x",
    "2.24::negative_add_sub_2s",
    "2.25::negative_mul_div_2t",
    "2.26::negative_comparison_2u",
    "2.27::negative_mixed_2v",
    "2.28::pemdas_negative_2w",
    "2.29.1::negative_mixed_2.29.1",
    "2.29.2::negative_mixed_2.29.2",
    "2.29.3::negative_mixed_2.29.3",
    "2.29::negative_mixed_2x",
    "2.2::subtraction_substage_2b",
    "2.30.1::negative_mixed_2.30.1",
    "2.30.2::negative_mixed_2.30.2",
    "2.30.3::negative_mixed_2.30.3",
    "2.30.4::negative_mixed_2y",
    "2.31::pemdas_negative_2z",
    "2.32::pemdas_negative_2za",
    "2.3::multiplication_substage_2c",
    "2.4::division_substage_2d",
    "2.5::modulus_substage_2e",
    "2.6::addition_3digit_2f",
    "2.7::subtraction_3digit_2g",
    "2.8::addition_4digit_2h",
    "2.9::subtraction_4digit_2i",
    "3.1.1::fraction_simplification_2digit",
    "3.1.2::fraction_simplification_3digit",
    "3.1.3::fraction_simplification_4digit",
    "3.10.1::fraction_3digit_denom_add_sub_1d_num",
    "3.10.2::fraction_3digit_denom_add_sub_2d_num",
    "3.10.3::fraction_3digit_denom_add_sub_3d_num",
    "3.11.1::fraction_mixed_denom_mul_div",
    "3.11.2::fraction_3digit_denom_mul_div_1d_num",
    "3.11.3::fraction_3digit_denom_mul_div_2d_num",
    "3.11.4::fraction_3digit_denom_mul_div_3d_num",
    "3.12::fraction_comparison",
    "3.13.1::fraction_multistep_2op_addsub",
    "3.13.2::fraction_multistep_2op_mixed",
    "3.13.3::fraction_multistep_3op",
    "3.13.4::fraction_multistep_parens",
    "3.13::fraction_multistep",
    "3.14::fraction_to_decimal",
    "3.15.1::negative_fraction_add_sub",
    "3.15.2::negative_fraction_mul_div",
    "3.15.3.2::negative_fraction_mixed_2op",
    "3.15.3.3::negative_fraction_mixed_3op",
    "3.15.4::negative_fraction_compare",
    "3.2::fraction_addition_same_denom",
    "3.3::fraction_diff_denom_add_sub",
    "3.4::fraction_multiplication_v2",
    "3.6::mixed_number_add_sub",
    "3.7.1::mixed_number_mul_div",
    "3.7.2::fraction_small_2digit_denom_add_sub",
    "3.8::fraction_2digit_denom_add_sub",
    "3.9::fraction_2digit_denom_mul_div",
    "4.10.1::decimal_pemdas_add_sub_chain",
    "4.10.2::decimal_pemdas_mixed_2op",
    "4.10.3::decimal_pemdas_mul_first",
    "4.10.4::decimal_pemdas_parens",
    "4.10.5::decimal_pemdas_3op_full",
    "4.11.1::decimal_negative_add_sub",
    "4.11.2::decimal_negative_mul_div",
    "4.11.3::decimal_negative_pemdas",
    "4.1::decimal_place_value",
    "4.2::decimal_frac_to_dec",
    "4.3::decimal_dec_to_frac",
    "4.4.1::decimal_add_4_4_1",
    "4.4.2::decimal_sub_4_4_2",
    "4.4.3::decimal_mul_4_4_3",
    "4.4.4::decimal_mul_4_4_4",
    "4.4.5::decimal_div_4_4_5",
    "4.4.6::decimal_div_4_4_6",
    "4.5.1::decimal_add_4_5_1",
    "4.5.2::decimal_sub_4_5_2",
    "4.5.3::decimal_mul_4_5_3",
    "4.5.4::decimal_mul_4_5_4",
    "4.5.5::decimal_div_4_5_5",
    "4.6.1::decimal_add_4_6_1",
    "4.6.2::decimal_sub_4_6_2",
    "4.6.3::decimal_mul_4_6_3",
    "4.6.4::decimal_div_4_6_4",
    "4.7.1::decimal_add_4_7_1",
    "4.7.2::decimal_sub_4_7_2",
    "4.7.3::decimal_mul_4_7_3",
    "4.7.4::decimal_div_4_7_4",
    "4.8.1::decimal_add_sub_mixed",
    "4.8.2::decimal_mul_mixed",
    "4.8.3::decimal_div_mixed",
    "4.9.1::decimal_compare_small",
    "4.9.2::decimal_compare_large",
    "5.1.1::alg_sub_linear_sm",
    "5.1.2::alg_sub_linear_lg",
    "5.1.3::alg_sub_quad_sm",
    "5.1.4::alg_sub_quad_lg",
    "5.10.1::slope_from_points",
    "5.10.2::slope_intercept_form",
    "5.10.3::write_line_equation",
    "5.10.4::parallel_perpendicular",
    "5.11.1::func_notation",
    "5.11.2::func_multi_var",
    "5.11.3::func_domain",
    "5.2.1::alg_one_addsub_sm",
    "5.2.2::alg_one_addsub_lg",
    "5.2.3::alg_one_muldiv_sm",
    "5.2.4::alg_one_muldiv_lg",
    "5.3.1::alg_two_step_sm",
    "5.3.2::alg_two_step_lg",
    "5.4.1::alg_both_sides_sm",
    "5.4.2::alg_both_sides_lg",
    "5.5.1::alg_distrib_sm",
    "5.5.2::alg_distrib_lg",
    "5.6.1::alg_mdist_single_sm",
    "5.6.2::alg_mdist_single_lg",
    "5.6.3::alg_mdist_double_sm",
    "5.6.4::alg_mdist_double_lg",
    "5.7.1::alg_frac_coeff",
    "5.7.2::alg_dec_coeff",
    "5.9.1::formula_sub_geometry",
    "5.9.2::formula_sub_physics",
    "5.9.3::formula_sub_pi",
    "5.9.4::formula_sub_multi",
    "6.1.2::alg_combine_quad",
    "6.1.3::alg_poly_addsub",
    "6.1.4::alg_mono_mult",
    "6.1.5::alg_poly_ops_lg",
    "6.10.1::alg_log_basic",
    "6.10.1::log_diversity_a_6_10_1",
    "6.10.1::log_diversity_b_6_10_1",
    "6.10.2::alg_log_properties",
    "6.10.2::log_diversity_a_6_10_2",
    "6.10.2::log_diversity_b_6_10_2",
    "6.10.3::alg_log_equations",
    "6.10.3::log_diversity_a_6_10_3",
    "6.10.3::log_diversity_b_6_10_3",
    "6.10.4::exp_eq_integer",
    "6.10.4::exp_equation_diversity_a_6_10_4",
    "6.10.4::exp_equation_diversity_b_6_10_4",
    "6.10.5::exp_eq_log",
    "6.10.5::exp_equation_diversity_a_6_10_5",
    "6.10.5::exp_equation_diversity_b_6_10_5",
    "6.10.6::exp_eq_natural",
    "6.10.6::exp_equation_diversity_a_6_10_6",
    "6.10.6::exp_equation_diversity_b_6_10_6",
    "6.11.1::alg_symbolic_pi",
    "6.11.2::alg_radical_simplify",
    "6.11.2::radical_diversity_a_6_11_2",
    "6.11.2::radical_diversity_b_6_11_2",
    "6.11.3::alg_radical_arith",
    "6.11.3::radical_diversity_a_6_11_3",
    "6.11.3::radical_diversity_b_6_11_3",
    "6.11.4::alg_rationalize",
    "6.11.4::radical_diversity_a_6_11_4",
    "6.11.4::radical_diversity_b_6_11_4",
    "6.12.1::alg_inequality_linear",
    "6.12.1::linear_ineq_diversity_6_12_1",
    "6.12.1::linear_ineq_diversity_b_6_12_1",
    "6.12.2::abs_value_diversity_a_6_12_2",
    "6.12.2::abs_value_diversity_b_6_12_2",
    "6.12.2::alg_absval_eq",
    "6.12.3::abs_value_diversity_a_6_12_3",
    "6.12.3::abs_value_diversity_b_6_12_3",
    "6.12.3::alg_absval_ineq",
    "6.12.4::compound_ineq_and",
    "6.12.5::compound_ineq_or",
    "6.14.1::func_composition",
    "6.14.3::func_inverse_rational",
    "6.15.1::arith_seq",
    "6.15.2::arith_series",
    "6.15.3::geom_seq",
    "6.15.4::geom_series",
    "6.16.1::piecewise_eval",
    "6.16.2::piecewise_solve",
    "6.17.1::quadratic_features",
    "6.17.2::function_transformations",
    "6.17.3::rational_function_features",
    "6.18.1::quadratic_sign_chart_ineq",
    "6.18.2::rational_sign_chart_ineq",
    "6.19.1::discriminant_parameter_cases",
    "6.19.2::vieta_root_transform",
    "6.2.1::alg_foil_basic",
    "6.2.1::poly_foil_diversity_a_6_2_1",
    "6.2.1::poly_foil_diversity_b_6_2_1",
    "6.2.2::alg_foil_neg",
    "6.2.2::poly_foil_diversity_a_6_2_2",
    "6.2.2::poly_foil_diversity_b_6_2_2",
    "6.2.3::alg_foil_general",
    "6.2.3::poly_foil_diversity_a_6_2_3",
    "6.2.3::poly_foil_diversity_b_6_2_3",
    "6.2.4::alg_foil_special",
    "6.2.4::poly_foil_diversity_a_6_2_4",
    "6.2.4::poly_foil_diversity_b_6_2_4",
    "6.2.5::alg_foil_lg",
    "6.2.5::poly_foil_diversity_a_6_2_5",
    "6.2.5::poly_foil_diversity_b_6_2_5",
    "6.20.1::algebra_identity_simplify",
    "6.21.1::algebra_modeling_6_21_1",
    "6.21.2::exponential_modeling_6_21_2",
    "6.22.1::scientific_notation_arithmetic_6_22_1",
    "6.22.2::significant_figures_6_22_2",
    "6.22.3::large_formula_evaluation_6_22_3",
    "6.22.4::large_quadratic_evaluation_6_22_4",
    "6.22.5::large_linear_equations_6_22_5",
    "6.3.1::alg_factor_gcf",
    "6.3.1::poly_factor_diversity_a_6_3_1",
    "6.3.1::poly_factor_diversity_b_6_3_1",
    "6.3.2::alg_factor_trinomial_pos",
    "6.3.2::poly_factor_diversity_a_6_3_2",
    "6.3.2::poly_factor_diversity_b_6_3_2",
    "6.3.3::alg_factor_trinomial_mix",
    "6.3.3::poly_factor_diversity_a_6_3_3",
    "6.3.3::poly_factor_diversity_b_6_3_3",
    "6.3.4::alg_factor_leading",
    "6.3.4::poly_factor_diversity_a_6_3_4",
    "6.3.4::poly_factor_diversity_b_6_3_4",
    "6.3.5::alg_factor_special",
    "6.3.5::poly_factor_diversity_a_6_3_5",
    "6.3.5::poly_factor_diversity_b_6_3_5",
    "6.3.6::alg_factor_cubes",
    "6.3.6::poly_factor_diversity_a_6_3_6",
    "6.3.6::poly_factor_diversity_b_6_3_6",
    "6.3.7::completing_square_simple",
    "6.3.7::poly_factor_diversity_a_6_3_7",
    "6.3.7::poly_factor_diversity_b_6_3_7",
    "6.3.8::completing_square_leading",
    "6.3.8::poly_factor_diversity_a_6_3_8",
    "6.3.8::poly_factor_diversity_b_6_3_8",
    "6.4.1::alg_polydiv_mono",
    "6.4.2::alg_polydiv_linear",
    "6.4.3::alg_polydiv_higher",
    "6.5.1::alg_quad_factor_simple",
    "6.5.2::alg_quad_factor_lead",
    "6.5.3::alg_quad_formula_rational",
    "6.5.4::alg_quad_formula_irrational",
    "6.5.5::alg_quad_lg",
    "6.6.1::alg_system_sub",
    "6.6.2::alg_system_elim",
    "6.6.3::alg_system_general",
    "6.6.4::alg_system_lg",
    "6.7.1::alg_rational_simplify",
    "6.7.3::alg_rational_addsub_same",
    "6.7.4::alg_rational_addsub_diff",
    "6.8.1::alg_radical_eq",
    "6.8.2::alg_rational_eq_simple",
    "6.8.3::alg_rational_eq_complex",
    "6.9.1::alg_exp_prod_quot",
    "6.9.1::exp_diversity_a_6_9_1",
    "6.9.1::exp_diversity_b_6_9_1",
    "6.9.2::alg_exp_power_zero_neg",
    "6.9.2::exp_diversity_a_6_9_2",
    "6.9.2::exp_diversity_b_6_9_2",
    "6.9.3::alg_exp_mixed",
    "6.9.3::exp_diversity_a_6_9_3",
    "6.9.3::exp_diversity_b_6_9_3",
    "6.9.4::alg_exp_lg",
    "6.9.4::exp_diversity_a_6_9_4",
    "6.9.4::exp_diversity_b_6_9_4",
    "7.1::strategy_substitution_7_1",
    "7.2::hidden_factorization_7_2",
    "7.3::symmetric_expression_7_3",
    "7.4::vieta_transform_7_4",
    "7.5::bounding_inequality_7_5",
    "7.6::parameter_cases_7_6",
    "7.7::functional_equation_7_7",
    "8.1::residue_class_cases_8_1",
    "8.2::modular_contradiction_8_2",
    "8.3::gcd_euclidean_structure_8_3",
    "8.4::prime_valuation_8_4",
    "8.5::divisibility_constraints_8_5",
    "8.6::diophantine_family_8_6",
    "8.7::pythagorean_param_8_7",
    "9.1::angle_chase_triangle_9_1",
    "9.2::parallel_angle_chase_9_2",
    "9.3::isosceles_angle_chase_9_3",
    "9.4::right_triangle_altitude_9_4",
    "9.5::similar_triangle_ratio_9_5",
    "9.6::area_ratio_common_height_9_6",
    "9.7::special_right_triangle_9_7",
    "9.8::heron_exact_area_9_8",
    "9.9::angle_bisector_theorem_9_9",
})


def _largest_numeral(problem) -> int:
    text = f"{problem.question_template or ''} {problem.answer}"
    numerals = [abs(int(match)) for match in re.findall(r"-?\d+", text)]
    return max(numerals) if numerals else 0


def _largest_at_one_digit(generator) -> int | None:
    """Largest numeral drawn when the generator is capped at a single digit.

    Returns None if the generator does not accept the keyword at all, which is a
    different (and more honest) situation than accepting and ignoring it.
    """
    largest, drew = 0, False
    for seed in range(DRAWS):
        # Seed the GLOBAL rng as well as passing `_rng`. Several generators reach
        # for `random.*` directly for part of the draw (the lane choice, most
        # often), so `_rng` alone does not pin the sample and this ledger would
        # flake between runs. Found while building this file.
        random.seed(seed)
        try:
            problem = generator.generate(_rng=random.Random(seed), max_digits=1, min_digits=1)
        except TypeError:
            return None
        except Exception:  # noqa: BLE001 - a generator that cannot draw is another test's problem
            continue
        drew = True
        largest = max(largest, _largest_numeral(problem))
    return largest if drew else None


def _measure_inert() -> set[str]:
    inert = set()
    for substage_id, config in SUBSTAGE_CONFIGS.items():
        declared = getattr(config, "max_digits", None)
        if declared is None or declared <= 1:
            continue
        names = GeneratorRegistry._by_stage.get(str(substage_id)) or []
        names = [names] if isinstance(names, str) else list(names)
        for name in names:
            largest = _largest_at_one_digit(GeneratorRegistry.get(name))
            if largest is not None and largest > 9:
                inert.add(f"{substage_id}::{name}")
    return inert


def test_max_digits_is_not_silently_ignored() -> None:
    inert = _measure_inert()

    newly_inert = sorted(inert - KNOWN_INERT)
    assert not newly_inert, (
        f"{len(newly_inert)} substage config(s) set `max_digits` on a generator "
        f"that ignores it, so the setting produces byte-identical training data "
        f"and nothing reports it: {newly_inert[:10]}\n"
        f"Either make the generator honour the cap, or drop `max_digits` from "
        f"that stage's config. Do NOT add it to KNOWN_INERT to get green -- that "
        f"list is a record of existing debt, not a suppression mechanism."
    )

    now_honoured = sorted(KNOWN_INERT - inert)
    assert not now_honoured, (
        f"{len(now_honoured)} pair(s) in KNOWN_INERT now respect `max_digits`. "
        f"Remove them from the list: {now_honoured[:10]}"
    )


def test_the_measurement_still_has_reach() -> None:
    """Tripwire: the ledger above is meaningless if the probe stops finding anything."""
    probed = 0
    for substage_id, config in SUBSTAGE_CONFIGS.items():
        if getattr(config, "max_digits", None):
            probed += 1
    assert probed > 250, (
        f"only {probed} substage configs set max_digits; the frozen ledger was "
        f"built against 306 and is no longer describing the same curriculum"
    )
