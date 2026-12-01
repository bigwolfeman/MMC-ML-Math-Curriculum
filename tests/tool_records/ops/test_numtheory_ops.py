"""The number-theory ops (Spec 03 T-304, op-table.md §2.4) on real draws.

`LANES` is the lane block a migration would write for every lane the op table
maps to a number-theory op: its typing (`type:`/`read:`), `wording:`, and op
lines, one per question template, selected by the template's words (no family
file migrates in this wave). The real-draw harness
(`ignored/spec03/s3-3n/real_draws.py`, T-306) runs the same blocks over seeds
1-400. Each case below admits every emitter variant of four real draws the way
admission does (`op_draws.judge_every_variant`).
"""
from __future__ import annotations

import pytest
from op_draws import judge_every_variant, op_lane

from olympiad_data.tool_records.ops import compile as OC
from olympiad_data.tool_records.ops import (
    numtheory,  # noqa: F401  (registers the ops until compile.py imports it)
)
from olympiad_data.tool_records.ops import registry as R
from olympiad_data.tool_records.pyexec import PyExecutor

SOLVABLE = ("type: label", "read: no integer solutions => 'no solution'")
CRT_CLASS = ("type: expr", "type: no solution => label", "read: $0 mod $1 => ($0, $1)")
RESIDUES = ("type: set", "read: no inverse => EmptySet", "read: no solution => EmptySet", "read: {$0} => {$0}",
            "read: $0 => {$0}")
# 16.1 prints the label the question names when the congruence has no root (W-OPFIX 2026-11-07)
ROOTS = ("type: set", "type: no solution => label", "read: {$0} => {$0}", "read: $0 => {$0}")

LANES = {
    # square_mod_solvable
    ("8.1", "converse_residue"): ("type: label",  # yes/no, as the question asks (W-NT, T-603)
                                  "op: search('does residue', q) => is_square_residue(n1, n3)",
                                  "op: search('square residue modulo', q) => is_square_residue(n1, n2)",
                                  "op: is_square_residue(n2, n3)"),
    ("8.2", "single_square_impossible"): ("type: label",
                                          "op: search('square-residue table', q) => square_mod_solvable(n2, n1)",
                                          "op: square_mod_solvable(n2, n3)"),
    ("8.9", "square_congruence"): ("type: label", "op: square_mod_solvable(n2, n3)"),
    ("16.20", "square_target"): ("type: label", "wording: 2", "op: square_mod_verdict(n2, n3)"),  # W-B3
    # linear_mod_solvable
    ("8.2", "linear_congruence_impossible"): ("type: label", "op: linear_mod_solvable(n1, n2, n3)"),
    ("8.9", "linear_congruence"): ("type: label", "op: linear_mod_solvable(n1, n2, n3)"),
    # residue_set, square_residues
    ("8.1", "square_residue_set"): ("type: set", "op: search('square residues modulo', q) => square_residues(n1)",
                                    "op: residue_set(m1, n2)"),
    # congruence_solutions
    ("16.1", "legendre_lite_nonresidue"): (*ROOTS, "op: search('quadratic residue modulo', q) => square_roots_mod(m1, n5)",
                                           "op: square_roots_mod(m1, n3)"),
    ("16.1", "square_obstruction"): (*ROOTS, "op: search('^Find every', q) => square_roots_mod(m2, n3)",
                                     "op: square_roots_mod(m1, n3)"),
    ("16.10", "inverse_blocked"): (*RESIDUES, "op: congruence_solutions(m1, n3)"),
    ("16.10", "inverse_exists"): (*RESIDUES, "op: congruence_solutions(m1, n3)"),
    ("16.10", "linear_congruence_many"): (*RESIDUES, "op: congruence_solutions(m1, n3)"),
    ("8.5", "linear_factor_constraint"): ("read: \\{$0\\} => {$0}", *RESIDUES, "op: search('^Find', q) => congruence_solutions(m2, n2)",
                                          "op: congruence_solutions(m1, n1)"),
    ("8.5", "zero_boundary_constraint"): ("read: \\{$0\\} => {$0}", *RESIDUES, "op: search('^Find', q) => congruence_solutions(m2, n2)",
                                          "op: congruence_solutions(m1, n1)"),
    # gcd_on_class, gcd_on_class_is
    ("8.3", "controlled_gap_gcd"): ("type: int", "op: search('^If', q) => gcd_on_class(n3, n4, n1, n2)",
                                    "op: gcd_on_class(n1, n2, n3, n4)"),
    ("8.3", "target_gcd_check"): ("type: label", "op: search('^Can', q) => gcd_on_class_is(n3, n1, n2, n4, n5)",
                                  "op: gcd_on_class_is(n1, n2, n3, n4, n5)"),
    # CRT
    ("16.7", "compatible_non_coprime_crt"): (*CRT_CLASS, "op: crt_merge(n1, n2, n3, n4)"),
    ("16.7", "two_modulus_crt"): (*CRT_CLASS, "op: crt_merge(n1, n2, n3, n4)"),
    ("16.9", "compatible_pair"): (*CRT_CLASS, "op: crt_merge(n1, n2, n3, n4)"),
    ("16.9", "incompatible_pair"): (*CRT_CLASS, "op: crt_merge(n1, n2, n3, n4)"),
    ("16.9", "same_modulus_conflict"): (*CRT_CLASS, "op: search('modulo [0-9]+ are compatible', q) => crt_merge(n1, n3, n2, n3)",
                                        "op: crt_merge(n1, n2, n3, n4)"),
    ("23.13", "compatible_graph"): (*CRT_CLASS, "op: crt_merge3(n1, n2, n3, n4, n5, n6)"),
    ("23.13", "duplicate_node"): (*CRT_CLASS, "op: crt_merge3(n1, n2, n3, n4, n5, n6)"),
    ("23.13", "incompatible_graph"): (*CRT_CLASS, "op: crt_merge3(n1, n2, n3, n4, n5, n6)"),
    ("23.13", "shared_gcd_chain"): (*CRT_CLASS, "op: crt_merge3(n1, n2, n3, n4, n5, n6)"),
    ("8.2", "incompatible_crt_pair"): ("type: label", "op: search('shared gcd of', q) => crt_solvable(n3, n1, n4, n2)",
                                       "op: crt_solvable(n1, n2, n3, n4)"),
    ("8.9", "crt_pair"): ("type: label", "op: crt_solvable(n1, n2, n3, n4)"),
    ("23.14", "crt_then_euler"): ("type: int", "op: crt_then_power(n1, n2, n3, n4, n5, n6)"),
    # valuations and divisibility
    ("8.4", "divisibility_threshold"): ("type: label", "op: search('divides', q) => divides(m1, m2)",
                                        "op: search('adic exponent', q) => valuation_at_least(n1, m1, n6)"),
    # the `the p-adic valuation of $26,411^19^1$` template drops the `\\cdot` between factors (a generator
    # defect: 9^25^1 reads as a tower and can even match the answer by luck), so no op line serves it
    ("8.4", "product_power_valuation"): ("type: int", "op: search('v_[0-9]', q) => valuation(n1, m1)"),
    ("16.2", "lte_minus_one"): ("type: int", "op: search('LTE branch', q) => valuation(n2, m2)", "op: valuation(n1, m1)"),
    ("16.2", "lte_p2_minus_one"): ("type: int", "op: search('LTE branch', q) => valuation(n2, m2)", "op: valuation(n1, m1)"),
    ("16.19", "valuation_or_undefined"): ("type: int", "type: undefined => label",  # n = 0 draws (W-NT, T-603)
                                          "op: search('^Find', q) => valuation_or_undefined(n1, n3)",
                                          "op: valuation_or_undefined(n1, n2)"),
    ("8.5", "candidate_accept"): ("type: label", "op: search('modulo [0-9]+[.]$', q) => divides_at_class(m1, n1, n5)",
                                  "op: search('equiv', q) => divides_at_class(m2, n1, n2)", "op: divides_at_class(m1, n1, n2)"),
    ("8.5", "candidate_reject"): ("type: label", "op: search('modulo [0-9]+[.]$', q) => divides_at_class(m1, n1, n5)",
                                  "op: search('equiv', q) => divides_at_class(m2, n1, n2)", "op: divides_at_class(m1, n1, n2)"),
    ("8.10", "candidate_class"): ("type: label", "op: search('^Is', q) => divides_at_class(m1, n4, n5)",
                                  "op: divides_at_class(m2, n1, n2)"),
    # residue_at_class
    ("8.1", "boundary_residue"): ("type: int",  # the §8 B-1 beside exemplars write a linear coefficient (N-36; W-NT)
                                  "op: search('2[+][0-9]+n[$]', q) => residue_at_class(m1, n4, n3)",
                                  "op: search('^Reduce', q) => residue_at_class(m1, n3, n2)",
                                  "op: residue_at_class(m2, n1, n2)"),
    ("8.1", "negative_residue"): ("type: int", "op: search('^Reduce', q) => residue_at_class(m1, n3, n2)",
                                  "op: search('^If', q) => residue_at_class(m2, n1, n2)",
                                  "op: search('^Normalize', q) => square_of_class(n1, n2)"),  # W-NT, T-603
    ("8.8", "boundary_residue_linear"): ("type: int", "op: search('^Reduce', q) => residue_at_class(m1, n4, n3)",
                                         "op: residue_at_class(m2, n1, n2)"),
    # powers, orders, inverses
    ("16.3", "euler_phi_reduction"): ("type: int", "op: search('varphi', q) => powmod(n2, n3, n4)", "op: powmod(n1, n2, n3)"),
    ("16.3", "fermat_little_theorem"): ("type: int", "op: powmod(n1, n2, n3)"),
    ("16.3", "multiplicative_order"): ("type: int", "op: search('least positive', q) => order(n1, n3)", "op: order(n1, n2)"),
    ("16.3", "phi_divisor_count"): ("type: int", "op: totient(n1)"),
    ("16.7", "modular_inverse_exists"): ("type: int", "op: search('^Solve', q) => mod_inverse(n1, n3)", "op: mod_inverse(n1, n2)"),
    ("16.3", "wilson_factorial"): ("type: int", "op: search('Wilson factorial', q) => factorial_mod(n1, n1)",
                                   "op: factorial_mod(n1, n3)"),
    # linear Diophantine
    ("16.6", "linear_diophantine_normalize"): ("type: expr", "read: $0x+$1y=$2 => ($0, $1, $2)", "op: normalize_by_gcd(n1, n2, n3)"),
    # c = 0: gcd(a, b, 0) and 0 // g are no-op steps (N-45); the family file's typing (W-NT, T-603)
    ("16.6", "zero_rhs_normalize"): ("type: tuple", "read: $1x+$2y=0 => ($1, $2)", "wording: 0", "op: normalize_homogeneous(n1, n2)"),
    # 8.6 bezout_family (S3-CG): the `family` comparator reads `x = a + bt, y = c - dt` against diophantine's t_0 family
    ("8.6", "integer_family"): ("read: no integer solutions => set()", "op: bezout_family(m1)"),
    ("8.6", "no_solution"): ("read: no integer solutions => set()", "op: bezout_family(m1)"),
    ("8.6", "zero_rhs_family"): ("read: no integer solutions => set()", "op: bezout_family(m1)"),
    ("8.6", "particular_solution"): ("type: expr", "read: ($0, $1) => ($0, $1)", "op: bezout_particular(n1, n2, n3)"),
    # Pell, factor pairs, exponential
    ("16.8", "pell_first_solution"): ("type: expr", "op: search('D=', q) => pell_first(n1)", "op: pell_first(n2)"),
    ("16.8", "factor_pair_bound"): ("type: set", "op: factor_pairs(n1)"),
    ("16.8", "exponential_diophantine_bound"): ("type: set", "read: ($0, $1) => {($0, $1)}", "op: exp_diophantine(n1, n2, n3)"),
    # Euclid's formula
    ("8.7", "generate_primitive"): ("type: expr", "read: ($0, $1, $2) => [$0, $1, $2]", "op: euclid_triple(n1, n2)"),
    ("8.7", "boundary_gap_generate"): ("type: expr", "read: ($0, $1, $2) => [$0, $1, $2]",
                                       "op: search('boundary case', q) => euclid_triple_gap(n1, n2)", "op: euclid_triple(n1, n2)"),
    ("8.7", "validate_primitive"): ("type: label", "op: is_primitive_triple(n1, n2, n3)"),
    ("8.7", "reject_nonprimitive"): ("type: label", "op: is_primitive_triple(n1, n2, n3)"),
    ("8.7", "reject_non_coprime_params"): ("type: label", "op: euclid_params_primitive(n1, n2)"),
    ("8.7", "reject_same_parity_params"): ("type: label", "op: euclid_params_primitive(n1, n2)"),
    ("8.11", "euclid_param_check"): ("type: label", "op: search('Is the triple', q) => euclid_params_primitive(n6, n7)",
                                     "op: euclid_params_primitive(n1, n2)"),
    ("8.7", "recover_params"): ("type: expr", "read: m = $0, n = $1 => ($0, $1)", "op: euclid_recover(n1, n2, n3)"),
    ("8.7", "recover_from_even_leg"): ("type: expr", "read: m = $0, n = $1 => ($0, $1)",
                                       "op: search('^Use the even leg', q) => euclid_from_even_leg(n1, n2)",
                                       "op: euclid_recover(n1, n2, n3)"),
    ("8.7", "recover_n_from_leg_hyp"): ("type: int", "read: n = $0 => $0", "op: search('^Use', q) => euclid_n_from(n2, n3)",
                                        "op: euclid_n_from(n1, n2)"),
    # sum of two squares
    ("8.2", "sum_two_squares_impossible"): (*SOLVABLE, "wording: 4", "op: sum_two_squares(m1)"),
    ("8.9", "sum_two_squares"): ("type: label", "op: sum_two_squares(m1)"),
    # W-B3 (B3 pass 3 and the API-map hosts of bands 16, 23): the Python halves of dual lanes
    ("16.11", "euler_valid"): ("type: int", "type: Euler invalid => label", "op: euler_residue(n1, n2, n3)"),
    ("16.11", "euler_invalid"): ("type: int", "type: Euler invalid => label", "op: euler_residue(n1, n2, n3)"),
    ("16.12", "coprime_product"): ("type: record", "read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)",
                                   "op: phi_tau_sigma_product(n1, n2)"),
    ("16.12", "noncoprime_product_gate"): ("type: record", "read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)",
                                           "op: phi_tau_sigma_product(n1, n2)"),
    ("16.21", "pell_first_solution"): ("type: record", "read: ($0, $1) => ($0, $1)", "type: no solution => label",
                                       "op: pell_first_or_none(n2)"),
    ("16.24", "two_square_pairs"): ("type: set", "type: no solution => label", "op: two_square_pairs(n4)"),
    ("16.25", "zero_term_square"): ("type: tuple", "type: no solution => label",
                                    "op: search('y=0', q) => zero_term_square_x(n3)", "op: zero_term_square_y(n3)"),
    ("23.10", "factor_3mod4_obstruct"): ("type: int", "op: search('^Show', q) => blocking_prime(n1, n2, n3)",
                                         "op: blocking_prime(n3, n1, n2)"),
    ("23.14", "lte_then_order"): ("type: int", "op: search('For b', q) => power_order_mod_two_power(n4, n5, n1)",
                                  "op: search('is the', q) => power_order_mod_two_power(n4, n5, n2)",
                                  "op: power_order_mod_two_power(n1, n2, n3)"),
    ("23.14", "pell_then_residue"): ("type: tuple", "op: pell_residues(n2, n6)"),
    ("16.13", "full_residue_table"): ("type: set", "op: square_residue_table(n1)"),
}


def lane_of(stage: str, lane: str):
    return op_lane(stage, lane, *LANES[(stage, lane)])


# (op, stage, lane, seeds): draws of seeds 1-400 whose question selects the op, one per question template
# where the lane has several (ignored/spec03/s3-3n/pick_seeds.py). 8.4 `product_power_valuation` has no
# case: one template writes `v_p(...)` (transcriber residue) and the other drops the `\cdot` between the
# factors (`$26,411^19^1$` for 26,411^1 · 9^1, a generator defect), so no draw can be admitted.
CASES = [
    ("is_square_residue", "8.1", "converse_residue", (5, 7, 13, 16)),
    ("square_mod_solvable", "8.2", "single_square_impossible", (2, 6, 10, 31)),
    ("square_mod_solvable", "8.9", "square_congruence", (1, 3, 4, 21)),
    ("square_mod_verdict", "16.20", "square_target", (1, 2, 3, 4)),  # W-B3: 16.20 moved off the band-8 op
    ("linear_mod_solvable", "8.2", "linear_congruence_impossible", (5, 7, 13, 23)),
    ("linear_mod_solvable", "8.9", "linear_congruence", (5, 7, 16, 23)),
    ("residue_set", "8.1", "square_residue_set", (2, 14, 19, 28)),
    ("square_residues", "8.1", "square_residue_set", (6, 10, 49, 66)),
    ("square_roots_mod", "16.1", "legendre_lite_nonresidue", (5, 17, 19, 24)),  # `no solution` draws; the solvable
    ("square_roots_mod", "16.1", "square_obstruction", (8, 21, 59, 86)),  # `{1, 3} mod 4` ones: test_cg_ops.py
    ("congruence_solutions", "16.10", "inverse_exists", (1, 2, 3, 4)),
    ("congruence_solutions", "16.10", "inverse_blocked", (7, 9, 11, 12)),
    ("congruence_solutions", "16.10", "linear_congruence_many", (5, 6, 17, 19)),
    ("congruence_solutions", "8.5", "linear_factor_constraint", (2, 6, 10, 37)),
    ("congruence_solutions", "8.5", "zero_boundary_constraint", (1, 3, 4, 21)),
    ("gcd_on_class", "8.3", "controlled_gap_gcd", (7, 9, 12, 13)),
    ("gcd_on_class_is", "8.3", "target_gcd_check", (5, 6, 10, 24)),
    ("crt_merge", "16.7", "two_modulus_crt", (2, 14, 28, 49)),
    ("crt_merge", "16.9", "same_modulus_conflict", (2, 15, 22, 74)),
    ("crt_merge", "16.9", "incompatible_pair", (5, 6, 26, 38)),
    ("crt_merge3", "23.13", "compatible_graph", (2, 6, 10, 14)),
    ("crt_merge3", "23.13", "incompatible_graph", (1, 3, 8, 18)),
    ("crt_solvable", "8.2", "incompatible_crt_pair", (9, 11, 12, 24)),
    ("crt_solvable", "8.9", "crt_pair", (9, 11, 17, 27)),
    ("crt_then_power", "23.14", "crt_then_euler", (2, 6, 10, 19)),
    # D-76 (2026-10-06): one threshold lane, both verdicts in each case (yes 1, 8 / no 5, 7; yes 4, 9 / no 3, 16)
    ("divides", "8.4", "divisibility_threshold", (1, 5, 7, 8)),
    ("valuation_at_least", "8.4", "divisibility_threshold", (3, 4, 9, 16)),
    ("valuation_or_undefined", "16.19", "valuation_or_undefined", (5, 6, 19, 33)),
    ("valuation", "16.2", "lte_minus_one", (14, 19, 29, 37)),
    ("divides_at_class", "8.5", "candidate_accept", (5, 7, 13, 36)),
    ("divides_at_class", "8.10", "candidate_class", (1, 2, 3, 4)),
    ("residue_at_class", "8.1", "boundary_residue", (1, 3, 8, 21)),
    ("residue_at_class", "8.8", "boundary_residue_linear", (1, 2, 4, 7)),
    ("powmod", "16.3", "euler_phi_reduction", (1, 3, 4, 8)),
    ("powmod", "16.3", "fermat_little_theorem", (7, 13, 16, 36)),
    ("order", "16.3", "multiplicative_order", (2, 14, 19, 43)),
    ("totient", "16.3", "phi_divisor_count", (5, 6, 30, 35)),
    ("mod_inverse", "16.7", "modular_inverse_exists", (9, 11, 24, 25)),
    ("factorial_mod", "16.3", "wilson_factorial", (9, 11, 25, 27)),
    ("normalize_by_gcd", "16.6", "linear_diophantine_normalize", (2, 6, 14, 19)),
    ("normalize_homogeneous", "16.6", "zero_rhs_normalize", (9, 11, 12, 17)),
    ("square_of_class", "8.1", "negative_residue", (9, 12, 17, 50)),
    ("bezout_particular", "8.6", "particular_solution", (5, 7, 13, 16)),
    ("bezout_family", "8.6", "integer_family", (2, 6, 10, 14)),
    ("bezout_family", "8.6", "zero_rhs_family", (9, 11, 12, 17)),
    ("pell_first", "16.8", "pell_first_solution", (1, 3, 4, 15)),
    ("factor_pairs", "16.8", "factor_pair_bound", (2, 6, 14, 28)),
    ("exp_diophantine", "16.8", "exponential_diophantine_bound", (9, 11, 12, 24)),
    ("euclid_triple", "8.7", "generate_primitive", (2, 10, 31, 69)),
    ("euclid_triple_gap", "8.7", "boundary_gap_generate", (32, 46, 55, 91)),
    ("is_primitive_triple", "8.7", "validate_primitive", (71, 98, 348, 350)),
    ("is_primitive_triple", "8.7", "reject_nonprimitive", (88, 110, 152, 250)),
    ("euclid_recover", "8.7", "recover_params", (312, 319, 357, 363)),
    ("euclid_params_primitive", "8.11", "euclid_param_check", (1, 2, 4, 5)),
    ("euclid_params_primitive", "8.7", "reject_same_parity_params", (17, 29, 35, 48)),
    ("euclid_from_even_leg", "8.7", "recover_from_even_leg", (4, 8, 85, 97)),
    ("euclid_n_from", "8.7", "recover_n_from_leg_hyp", (5, 13, 23, 52)),
    ("sum_two_squares", "8.2", "sum_two_squares_impossible", (1, 3, 8, 21)),
    ("sum_two_squares", "8.9", "sum_two_squares", (2, 6, 28, 29)),
    # W-B3: one draw per template where the lane has several (both Euler outcomes, both 16.25 surfaces)
    ("euler_residue", "16.11", "euler_valid", (2, 6, 10, 19)),
    ("euler_residue", "16.11", "euler_invalid", (1, 8, 20, 26)),
    ("phi_tau_sigma_product", "16.12", "coprime_product", (5, 7, 13, 16)),
    ("phi_tau_sigma_product", "16.12", "noncoprime_product_gate", (9, 11, 24, 41)),
    ("pell_first_or_none", "16.21", "pell_first_solution", (1, 2, 4, 5)),
    ("two_square_pairs", "16.24", "two_square_pairs", (1, 2, 6, 7)),
    ("zero_term_square_x", "16.25", "zero_term_square", (1, 3, 10, 20)),
    ("zero_term_square_y", "16.25", "zero_term_square", (2, 4, 6, 7)),
    ("blocking_prime", "23.10", "factor_3mod4_obstruct", (5, 7, 13, 30)),
    ("power_order_mod_two_power", "23.14", "lte_then_order", (1, 4, 8, 39)),
    ("pell_residues", "23.14", "pell_then_residue", (5, 7, 13, 16)),
    ("square_residue_table", "16.13", "full_residue_table", (2, 5, 6, 10)),
]


@pytest.fixture(scope="module")
def drawer():
    from olympiad_data.tool_records.draw import Drawer

    return Drawer(1.0)


@pytest.fixture(scope="module")
def ex():
    with PyExecutor(2) as x:
        yield x


def test_every_lane_block_parses_and_names_registered_ops():
    for stage, lane in LANES:
        assert OC.static_problems(lane_of(stage, lane)) == [], (stage, lane)


def test_every_numtheory_op_has_a_real_draw_case():
    assert {c[0] for c in CASES} == {op.name for op in R.all_ops() if op.module == "numtheory"}


@pytest.mark.parametrize("case", CASES, ids=[f"{c[0]}-{c[1]}-{c[2]}" for c in CASES])
def test_every_variant_of_the_op_is_admitted_on_real_draws(drawer, ex, case):
    _, stage, lane_name, seeds = case
    judged = judge_every_variant(drawer, ex, lane_of(stage, lane_name), stage, lane_name, seeds)
    for j in judged:
        assert j.admitted, (j.seed, j.question, j.answer, j.variants)


def _programs(question: str, op_line: str) -> list:
    lane = op_lane("x.1", "pinned", f"op: {op_line}")
    return [c.filled.body for c in OC.fill_variants(lane, question)]


def test_crt_merge_calls_the_library_inside_its_contract():
    """Caution C-2: crt assumes coprime moduli; crt([15, 10], [4, 4]) returns (4, 150), the product of the moduli, and
    the class is mod 30. Moduli that share a factor get solve_congruence alone (the least residue and the lcm, or
    None), with the label branch; coprime moduli get crt as it returns and solve_congruence with no dead branch.
    No program repairs crt by `% lcm` or searches one lcm (W-LIBFIRST, Q-PY audit W6)."""
    shared = "Merge $x\\equiv 4 \\pmod{15}$ and $x\\equiv 4 \\pmod{10}$ into one class."
    assert _programs(shared, "crt_merge(n1, n2, n3, n4)") == [
        "import sympy\nc = sympy.ntheory.modular.solve_congruence((4, 15), (4, 10))\n"
        "print(c if c is not None else 'no solution')"]
    coprime = "Merge $x\\equiv 2 \\pmod{7}$ and $x\\equiv 3 \\pmod{9}$ into one class."
    assert _programs(coprime, "crt_merge(n1, n2, n3, n4)") == [
        "import sympy\nprint(sympy.ntheory.modular.crt([7, 9], [2, 3]))",
        "import sympy\nprint(sympy.ntheory.modular.solve_congruence((2, 7), (3, 9)))"]
    three = ("Find all x with $x\\equiv 3\\pmod{4}$, $x\\equiv 11\\pmod{12}$, $x\\equiv 14\\pmod{15}$, as one residue "
             "class, or show there is none.")
    assert _programs(three, "crt_merge3(n1, n2, n3, n4, n5, n6)") == [
        "import sympy\nc = sympy.ntheory.modular.solve_congruence((3, 4), (11, 12), (14, 15))\n"
        "print(c if c is not None else 'no solution')"]


def test_linear_congruence_divides_by_the_gcd():
    search = "import sympy\nprint(sympy.FiniteSet(*(x for x in range(18) if (24 * x - 12) % 18 == 0)))"
    by_gcd = ("import math\nimport sympy\ng = math.gcd(24, 18)\n"
              "print(sympy.FiniteSet(*({(pow(24 // g, -1, 18 // g) * (12 // g) + k * (18 // g)) % 18 for k in range(g)} "
              "if 12 % g == 0 else set())))")
    gcdex = ("import sympy\ns, _, g = sympy.gcdex(24, 18)\n"  # W-B3: the API map's 16.10 host
             "print(sympy.FiniteSet(*({(s * (12 // g) + k * (18 // g)) % 18 for k in range(g)} if 12 % g == 0 else set())))")
    question = "Check whether $24x\\equiv 12$ has zero, one, or many classes modulo 18."
    assert _programs(question, "congruence_solutions(m1, n3)") == [search, by_gcd, gcdex]


def test_euclid_triple_prints_ascending():
    """N-3/N-20: the formula order (21, 20, 29) is not the triple's order; the program sorts."""
    assert _programs("Generate the primitive triple from $m=5$, $n=2$.", "euclid_triple(n1, n2)") == [
        "print(sorted([5 ** 2 - 2 ** 2, 2 * 5 * 2, 5 ** 2 + 2 ** 2]))"]


def test_valuation_of_a_huge_number_does_not_factor_it():
    """factorint(99^100 - 1) runs past the sandbox's 10 s (16.2 seed 21); the valuation shapes do not factor."""
    assert _programs("Find the 2-adic valuation of $99^{100}-1$.", "valuation(n1, m1)") == [
        "import sympy\nprint(sympy.multiplicity(2, 99 ** 100 - 1))",
        "import itertools\nprint(next(k for k in itertools.count() if (99 ** 100 - 1) % 2 ** (k + 1) != 0))",
    ]
