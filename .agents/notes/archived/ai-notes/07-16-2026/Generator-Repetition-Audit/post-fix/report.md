# Generator-Repetition Audit

- **Timestamp:** 2026-07-16T08:03:11
- **Runtime:** 6.69s  ·  **workers:** 6
- **Base seed:** 20260716  ·  **difficulty:** 1.0
- **Coverage:** 885 stages · 945 generators · 4585 problem-type surfaces · 155400 samples
- **Certification:** 33168/33180 accepted, 12 rejected  ·  levels {'C1_answer_oracle': 11179, 'C0_shape_valid': 1651, 'C2_proof_leaf': 16316, 'C3_proof_assembly': 3854, 'C4_kernel_checked': 180}
- **Gate:** 🔴 FAIL — 25 finding(s) at/above `CRITICAL` (allowed 0)

## Findings by severity

| Severity | Count |
|---|---|
| CRITICAL | 25 |
| HIGH | 15464 |
| MEDIUM | 33373 |
| LOW | 0 |
| INFO | 1092 |
| **Total** | **49954** |

## Findings by detector

| Detector | Count |
|---|---|
| `repeated_full_trace` | 9546 |
| `repeated_full_question` | 9059 |
| `repeated_question_trace_pair` | 8861 |
| `low_unique_trace_ratio` | 8230 |
| `dominant_template` | 5650 |
| `low_unique_question_ratio` | 3703 |
| `requested_type_ignored` | 1695 |
| `step_count_violation` | 1580 |
| `semantic_noop` | 1092 |
| `declared_type_never_produced` | 339 |
| `nonadjacent_exact_duplicate_line` | 132 |
| `adjacent_exact_duplicate_line` | 50 |
| `non_deterministic_generation` | 11 |
| `contract_violation` | 4 |
| `certification_failure` | 2 |

## Exclusions (reported, not silently skipped)

- **Curriculum config:** `<repo>/configs/curriculum/stage1_joint_then_full.yaml`
- **Bundle / aggregate stages:** ['bundle.10.circle_geometry', 'bundle.11.geometry_synthesis', 'bundle.12.algebra_strategy', 'bundle.13.inequality_strategy', 'bundle.14.functional_equations', 'bundle.15.combinatorics_strategy', 'bundle.16.number_theory_strategy', 'bundle.17.first_move_recognition', 'bundle.18.formal_atoms', 'bundle.19.mixed_assembly', 'bundle.20.combinatorics_proof', 'bundle.21.geometry_proof', 'bundle.22.algebra_inequality_fe_proof', 'bundle.23.number_theory_proof', 'bundle.28.formal_bridge', 'bundle.29.formal_artifacts', 'bundle.30.imo_lite', 'bundle.31.probability_stats', 'bundle.32.linear_algebra_computation', 'bundle.33.linear_algebra_concepts', 'bundle.34.boolean_logic', 'bundle.35.discrete_structures', 'bundle.36.calculus', 'bundle.37.machine_learning', 'bundle.38.group_theory', 'bundle.39.ring_theory', 'bundle.40.abstract_algebra_assembly', 'bundle.41.combinatorial_modeling', 'bundle.42.combinatorial_counting_proofs', 'bundle.43.generating_functions_orbits', 'bundle.44.inequality_method_selection', 'bundle.45.inequality_equality_smoothing', 'bundle.46.functional_equation_dependency_graphs', 'bundle.47.functional_equation_classification', 'bundle.48.geometry_auxiliary_construction', 'bundle.49.geometry_transform_synthesis', 'bundle.50.number_theory_selection', 'bundle.51.number_theory_proof_assembly', 'bundle.52.real_analysis_proof_calculus', 'bundle.53.probability_statistics_ii', 'bundle.54.linear_algebra_proofs', 'bundle.55.discrete_algorithms_invariants', 'bundle.56.abstract_algebra_ii', 'bundle.57.formal_proof_atoms', 'bundle.58.verified_geometry_synthesis', 'bundle.59.verified_inequalities', 'bundle.60.verified_functional_equations', 'bundle.61.verified_combinatorics', 'bundle.62.mixed_verified_assembly', 'bundle.63.radian_geometry', 'bundle.64.surface_geometry', 'bundle.65.optimization_foundations', 'bundle.66.convex_optimization', 'bundle.67.constrained_duality', 'bundle.68.discrete_optimization', 'bundle.69.ml_loss_geometry', 'bundle.70.sequential_optimization', 'bundle.9.geometry_foundations', 'bundle.stage1_joint_prior_v1']
- **Reserved skeleton parents:** {'24': 'ATOMS skeleton - stage config exists, no generators yet', '25': 'REFUTE skeleton - stage config exists, no generators yet', '26': 'DESCENT skeleton - stage config exists, no generators yet', '27': 'GEO skeleton - stage config exists, no generators yet'}
- **Deprecated stages (24):** ['2.11', '2.12', '2.16', '2.17', '2.18', '2.29', '2.30', '3.1', '3.13', '3.15', '3.15.3', '50.2', '50.3', '51.2', '51.3', '51.5', '52.6', '54.2', '55.5', '58.2', '59.2', '60.2', '61.2', '62.2']
- **Registered but not in production (180):** ['24.1', '24.2', '24.3', '24.4', '24.5', '24.6', '24.7', '24.8', '24.9', '24.10', '24.11', '24.12', '24.13', '24.14', '24.15', '25.1', '25.2', '25.3', '25.4', '25.5', '25.6', '25.7', '25.8', '25.9', '25.10', '25.11', '25.12', '25.13', '25.14', '25.15', '26.1', '26.2', '26.3', '26.4', '26.5', '26.6', '26.7', '26.8', '26.9', '26.10'] …

## Worst stages

| Stage | CRITICAL | HIGH | MEDIUM | LOW | INFO | Total |
|---|---|---|---|---|---|---|
| 4.10.4 | 3 | 5 | 2 | 0 | 14 | 24 |
| 2.16.2 | 2 | 12 | 21 | 0 | 9 | 44 |
| 2.17.4 | 2 | 8 | 12 | 0 | 10 | 32 |
| 4.10.5 | 2 | 6 | 7 | 0 | 13 | 28 |
| 4.10.3 | 2 | 4 | 4 | 0 | 13 | 23 |
| 4.9.1 | 2 | 4 | 4 | 0 | 2 | 12 |
| 4.4.5 | 2 | 3 | 5 | 0 | 6 | 16 |
| 2.16.3 | 1 | 7 | 16 | 0 | 8 | 32 |
| 2.17.3 | 1 | 7 | 12 | 0 | 8 | 28 |
| 2.17.2 | 1 | 6 | 10 | 0 | 9 | 26 |
| 2.17.5 | 1 | 4 | 9 | 0 | 9 | 23 |
| 4.10.2 | 1 | 3 | 7 | 0 | 4 | 15 |
| 2.32 | 1 | 3 | 2 | 0 | 3 | 9 |
| 2.11.1 | 1 | 2 | 5 | 0 | 3 | 11 |
| 4.9.2 | 1 | 2 | 3 | 0 | 1 | 7 |
| 2.13 | 1 | 2 | 1 | 0 | 5 | 9 |
| 2.11.2 | 1 | 1 | 0 | 0 | 3 | 5 |
| 6.3.6 | 0 | 60 | 158 | 0 | 0 | 218 |
| 6.9.2 | 0 | 60 | 146 | 0 | 0 | 206 |
| 6.2.4 | 0 | 60 | 145 | 0 | 18 | 223 |
| 6.3.2 | 0 | 59 | 167 | 0 | 0 | 226 |
| 6.9.4 | 0 | 59 | 167 | 0 | 0 | 226 |
| 6.10.1 | 0 | 59 | 161 | 0 | 7 | 227 |
| 6.11.4 | 0 | 59 | 159 | 0 | 1 | 219 |
| 6.10.2 | 0 | 58 | 170 | 0 | 7 | 235 |

## Top 60 findings (severity, then repetition rate)

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.9.1 · `decimal_compare_small` (raw lane, type <mixture>, rate 0.27)

13/48 samples contain adjacent byte-identical trace lines.

> `$5 = 5$ ⏎ $5 = 5$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.9.1 · `decimal_compare_small` (raw lane, type decimal_compare_same_dp, rate 0.25)

6/24 samples contain adjacent byte-identical trace lines.

> `$0 = 0$ ⏎ $0 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.4.5 · `decimal_div_4_4_5` (raw lane, type <mixture>, rate 0.17)

8/48 samples contain adjacent byte-identical trace lines.

> `$7 ÷ 7 = 1$, $7 × 1 = 7$, $7 − 7 = 0$ ⏎ $7 ÷ 7 = 1$, $7 × 1 = 7$, $7 − 7 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.4.5 · `decimal_div_4_4_5` (raw lane, type decimal_div_dec_by_int_1dp, rate 0.12)

3/24 samples contain adjacent byte-identical trace lines.

> `$9 ÷ 1 = 9$, $1 × 9 = 9$, $9 − 9 = 0$ ⏎ $9 ÷ 1 = 9$, $1 × 9 = 9$, $9 − 9 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.9.2 · `decimal_compare_large` (raw lane, type <mixture>, rate 0.10)

5/48 samples contain adjacent byte-identical trace lines.

> `$8 = 8$ ⏎ $8 = 8$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.2 · `decimal_pemdas_mixed_2op` (raw lane, type a*b/c, rate 0.08)

2/24 samples contain adjacent byte-identical trace lines.

> `$6 ÷ 2 = 3$, $2 × 3 = 6$, $6 − 6 = 0$ ⏎ $6 ÷ 2 = 3$, $2 × 3 = 6$, $6 − 6 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.3 · `decimal_pemdas_mul_first` (raw lane, type a-b/c, rate 0.08)

2/24 samples contain adjacent byte-identical trace lines.

> `$3 ÷ 1 = 3$, $1 × 3 = 3$, $3 − 3 = 0$ ⏎ $3 ÷ 1 = 3$, $1 × 3 = 3$, $3 − 3 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.4 · `decimal_pemdas_parens` (raw lane, type (a-b)/c, rate 0.08)

2/24 samples contain adjacent byte-identical trace lines.

> `$5 ÷ 1 = 5$, $1 × 5 = 5$, $5 − 5 = 0$ ⏎ $5 ÷ 1 = 5$, $1 × 5 = 5$, $5 − 5 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.11.1 · `division_3div1_2k1` (raw lane, type <mixture>, rate 0.06)

3/48 samples contain adjacent byte-identical trace lines.

> `$9 ÷ 9 = 1$, $9 × 1 = 9$, $9 − 9 = 0$ ⏎ $9 ÷ 9 = 1$, $9 × 1 = 9$, $9 − 9 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.13 · `division_4digit_2m` (raw lane, type <mixture>, rate 0.06)

3/48 samples contain adjacent byte-identical trace lines.

> `$46 ÷ 7 = 6$, $7 × 6 = 42$, $46 − 42 = 4$ ⏎ $46 ÷ 7 = 6$, $7 × 6 = 42$, $46 − 42 = 4$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.4 · `decimal_pemdas_parens` (raw lane, type <mixture>, rate 0.06)

3/48 samples contain adjacent byte-identical trace lines.

> `$8 ÷ 8 = 1$, $8 × 1 = 8$, $8 − 8 = 0$ ⏎ $8 ÷ 8 = 1$, $8 × 1 = 8$, $8 − 8 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.11.2 · `division_3div2_2k2` (raw lane, type division_3div2_substage, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$8 ÷ 8 = 1$, $8 × 1 = 8$, $8 − 8 = 0$ ⏎ $8 ÷ 8 = 1$, $8 × 1 = 8$, $8 − 8 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.16.2 · `pemdas_1_2digit_2` (raw lane, type add_div, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$4 ÷ 4 = 1$, $4 × 1 = 4$, $4 − 4 = 0$ ⏎ $4 ÷ 4 = 1$, $4 × 1 = 4$, $4 − 4 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.16.2 · `pemdas_1_2digit_2` (raw lane, type parentheses, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$3 ÷ 3 = 1$, $3 × 1 = 3$, $3 − 3 = 0$ ⏎ $3 ÷ 3 = 1$, $3 × 1 = 3$, $3 − 3 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.17.2 · `pemdas_3_4digit_2` (raw lane, type parentheses, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$2 ÷ 2 = 1$, $2 × 1 = 2$, $2 − 2 = 0$ ⏎ $2 ÷ 2 = 1$, $2 × 1 = 2$, $2 − 2 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.17.3 · `pemdas_3_4digit_3` (raw lane, type add_div, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$6 ÷ 6 = 1$, $6 × 1 = 6$, $6 − 6 = 0$ ⏎ $6 ÷ 6 = 1$, $6 × 1 = 6$, $6 − 6 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.17.4 · `pemdas_3_4digit_4` (raw lane, type add_div, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$9 ÷ 9 = 1$, $9 × 1 = 9$, $9 − 9 = 0$ ⏎ $9 ÷ 9 = 1$, $9 × 1 = 9$, $9 − 9 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.17.4 · `pemdas_3_4digit_4` (raw lane, type left_to_right, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$22 ÷ 20 = 1$, $20 × 1 = 20$, $22 − 20 = 2$ ⏎ $22 ÷ 20 = 1$, $20 × 1 = 20$, $22 − 20 = 2$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.17.5 · `pemdas_3_4digit_5` (raw lane, type left_to_right, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$13 ÷ 12 = 1$, $12 × 1 = 12$, $13 − 12 = 1$ ⏎ $13 ÷ 12 = 1$, $12 × 1 = 12$, $13 − 12 = 1$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.3 · `decimal_pemdas_mul_first` (raw lane, type a+b/c, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$8 ÷ 2 = 4$, $2 × 4 = 8$, $8 − 8 = 0$ ⏎ $8 ÷ 2 = 4$, $2 × 4 = 8$, $8 − 8 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.4 · `decimal_pemdas_parens` (raw lane, type (a+b)/c, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$8 ÷ 1 = 8$, $1 × 8 = 8$, $8 − 8 = 0$ ⏎ $8 ÷ 1 = 8$, $1 × 8 = 8$, $8 − 8 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.5 · `decimal_pemdas_3op_full` (raw lane, type <mixture>, rate 0.04)

2/48 samples contain adjacent byte-identical trace lines.

> `$10 ÷ 5 = 2$, $5 × 2 = 10$, $10 − 10 = 0$ ⏎ $10 ÷ 5 = 2$, $5 × 2 = 10$, $10 − 10 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.5 · `decimal_pemdas_3op_full` (raw lane, type (a+b)/c+d, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$3 ÷ 1 = 3$, $1 × 3 = 3$, $3 − 3 = 0$ ⏎ $3 ÷ 1 = 3$, $1 × 3 = 3$, $3 − 3 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.16.3 · `pemdas_1_2digit_3` (raw lane, type <mixture>, rate 0.02)

1/48 samples contain adjacent byte-identical trace lines.

> `$5 ÷ 5 = 1$, $5 × 1 = 5$, $5 − 5 = 0$ ⏎ $5 ÷ 5 = 1$, $5 × 1 = 5$, $5 − 5 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.32 · `pemdas_negative_2za` (raw lane, type <mixture>, rate 0.02)

1/48 samples contain adjacent byte-identical trace lines.

> `$40 ÷ 6 = 6$, $6 × 6 = 36$, $40 − 36 = 4$ ⏎ $40 ÷ 6 = 6$, $6 × 6 = 36$, $40 − 36 = 4$`

### [HIGH] `repeated_full_trace` — stage 10.1 · `inscribed_angle_10_1` (formatted lane, type diameter_right_angle, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: diameter(AC), point_B_on_circle ⏎ goal: angle(ABC) ⏎ use: inscribed_angle_theorem ⏎ fact: angle_subtending_a_diameter_is_90°`

### [HIGH] `repeated_full_trace` — stage 10.1 · `inscribed_angle_10_1` (raw lane, type diameter_right_angle, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: diameter(AC), point_B_on_circle ⏎ goal: angle(ABC) ⏎ use: inscribed_angle_theorem ⏎ fact: angle_subtending_a_diameter_is_90°`

### [HIGH] `repeated_full_trace` — stage 10.13 · `trig_geometry_applications_10_13` (formatted lane, type slope_angle_vertical, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: case=slope_angle_vertical ⏎ goal: solve(slope_angle_vertical) ⏎ use: slope_tangent ⏎ $m=tan(t)$`

### [HIGH] `repeated_full_trace` — stage 10.13 · `trig_geometry_applications_10_13` (raw lane, type slope_angle_vertical, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: case=slope_angle_vertical ⏎ goal: solve(slope_angle_vertical) ⏎ use: slope_tangent ⏎ $m=tan(t)$`

### [HIGH] `repeated_full_trace` — stage 10.5 · `secant_tangent_power_10_5` (formatted lane, type unit_near_segment, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: tangent_secant, PA=1, PB=100 ⏎ goal: PT ⏎ use: secant_tangent_power ⏎ fact: unit_near_segment_gives_PT^2=whole_secant`

### [HIGH] `repeated_full_trace` — stage 10.5 · `secant_tangent_power_10_5` (raw lane, type unit_near_segment, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: tangent_secant, PA=1, PB=100 ⏎ goal: PT ⏎ use: secant_tangent_power ⏎ fact: unit_near_segment_gives_PT^2=whole_secant`

### [HIGH] `repeated_full_trace` — stage 10.5 · `secant_tangent_power_10_5` (formatted lane, type whole_from_fractional_power, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: tangent_secant, PT=10, PA=4 ⏎ goal: PB ⏎ use: secant_tangent_power ⏎ fact: whole_secant_may_be_recovered_by_division`

### [HIGH] `repeated_full_trace` — stage 10.5 · `secant_tangent_power_10_5` (raw lane, type whole_from_fractional_power, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: tangent_secant, PT=10, PA=4 ⏎ goal: PB ⏎ use: secant_tangent_power ⏎ fact: whole_secant_may_be_recovered_by_division`

### [HIGH] `repeated_full_trace` — stage 10.7 · `radical_axis_power_10_7` (formatted lane, type fractional_power_segment, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: equal_powers, power_1=3*5, power_2=2*x ⏎ goal: fractional_x ⏎ use: radical_axis_equal_power ⏎ fact: equal_powers_may_force_a_fractional_segment`

### [HIGH] `repeated_full_trace` — stage 10.7 · `radical_axis_power_10_7` (raw lane, type fractional_power_segment, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: equal_powers, power_1=3*5, power_2=2*x ⏎ goal: fractional_x ⏎ use: radical_axis_equal_power ⏎ fact: equal_powers_may_force_a_fractional_segment`

### [HIGH] `repeated_full_trace` — stage 10.8 · `external_secant_tangent_angle_10_8` (formatted lane, type near_equal_arcs, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: near_equal_arcs ⏎ goal: small_exterior_angle ⏎ use: external_angle_arc_difference ⏎ fact: small_arc_difference_halves_to_tiny_angle`

### [HIGH] `repeated_full_trace` — stage 10.8 · `external_secant_tangent_angle_10_8` (raw lane, type near_equal_arcs, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: near_equal_arcs ⏎ goal: small_exterior_angle ⏎ use: external_angle_arc_difference ⏎ fact: small_arc_difference_halves_to_tiny_angle`

### [HIGH] `repeated_full_trace` — stage 10.8 · `external_secant_tangent_angle_10_8` (formatted lane, type semicircle_difference, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: semicircle_far_arc ⏎ goal: exterior_angle ⏎ use: external_angle_arc_difference ⏎ fact: semicircle_arc_can_be_the_far_intercepted_arc`

### [HIGH] `repeated_full_trace` — stage 10.8 · `external_secant_tangent_angle_10_8` (raw lane, type semicircle_difference, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: semicircle_far_arc ⏎ goal: exterior_angle ⏎ use: external_angle_arc_difference ⏎ fact: semicircle_arc_can_be_the_far_intercepted_arc`

### [HIGH] `repeated_full_trace` — stage 11.1 · `ceva_ratio_11_1` (formatted lane, type ceva_reject_sideline_precondition, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: claimed concurrent cevians ⏎ goal: validate_ceva_precondition ⏎ use: ceva_precondition ⏎ $point_D_is_not_on_sideline_BC$`

### [HIGH] `repeated_full_trace` — stage 11.1 · `ceva_ratio_11_1` (raw lane, type ceva_reject_sideline_precondition, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: claimed concurrent cevians ⏎ goal: validate_ceva_precondition ⏎ use: ceva_precondition ⏎ $point_D_is_not_on_sideline_BC$`

### [HIGH] `repeated_full_trace` — stage 11.1 · `ceva_ratio_11_1` (formatted lane, type ceva_unit_ratio_boundary, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: concurrent medians as cevians ⏎ goal: boundary ratio ⏎ use: ceva_boundary_case ⏎ $BD/DC=1_and_CE/EA=1$`

### [HIGH] `repeated_full_trace` — stage 11.1 · `ceva_ratio_11_1` (raw lane, type ceva_unit_ratio_boundary, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: concurrent medians as cevians ⏎ goal: boundary ratio ⏎ use: ceva_boundary_case ⏎ $BD/DC=1_and_CE/EA=1$`

### [HIGH] `repeated_full_trace` — stage 11.10 · `mass_points_11_10` (formatted lane, type equal_mass_boundary, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: equal masses at triangle vertices ⏎ goal: centroid boundary split ⏎ use: mass_points_boundary_case ⏎ $m_A=m_B=m_C=1$`

### [HIGH] `repeated_full_trace` — stage 11.10 · `mass_points_11_10` (raw lane, type equal_mass_boundary, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: equal masses at triangle vertices ⏎ goal: centroid boundary split ⏎ use: mass_points_boundary_case ⏎ $m_A=m_B=m_C=1$`

### [HIGH] `repeated_full_trace` — stage 11.10 · `mass_points_11_10` (formatted lane, type reject_zero_mass, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: proposed masses include zero ⏎ goal: validate_mass_points ⏎ use: mass_points_precondition ⏎ $m_A=0$`

### [HIGH] `repeated_full_trace` — stage 11.10 · `mass_points_11_10` (raw lane, type reject_zero_mass, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: proposed masses include zero ⏎ goal: validate_mass_points ⏎ use: mass_points_precondition ⏎ $m_A=0$`

### [HIGH] `repeated_full_trace` — stage 11.11 · `homothety_scale_11_11` (formatted lane, type reject_unmatched_centers, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: proposed composition of homotheties ⏎ goal: validate_single_scale ⏎ use: homothety_composition_precondition ⏎ $centers_O_and_P_are_distinct$`

### [HIGH] `repeated_full_trace` — stage 11.11 · `homothety_scale_11_11` (raw lane, type reject_unmatched_centers, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: proposed composition of homotheties ⏎ goal: validate_single_scale ⏎ use: homothety_composition_precondition ⏎ $centers_O_and_P_are_distinct$`

### [HIGH] `repeated_full_trace` — stage 11.11 · `homothety_scale_11_11` (formatted lane, type reject_zero_radius, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: proposed homothety between circles ⏎ goal: validate_scale ⏎ use: homothety_precondition ⏎ $source_radius_r=0$`

### [HIGH] `repeated_full_trace` — stage 11.11 · `homothety_scale_11_11` (raw lane, type reject_zero_radius, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: proposed homothety between circles ⏎ goal: validate_scale ⏎ use: homothety_precondition ⏎ $source_radius_r=0$`

### [HIGH] `repeated_full_trace` — stage 11.12 · `inversion_power_11_12` (formatted lane, type reject_zero_center, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: inversion(O,R), P=O ⏎ goal: validate_image ⏎ use: inversion_precondition ⏎ $OP=0$`

### [HIGH] `repeated_full_trace` — stage 11.12 · `inversion_power_11_12` (raw lane, type reject_zero_center, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: inversion(O,R), P=O ⏎ goal: validate_image ⏎ use: inversion_precondition ⏎ $OP=0$`

### [HIGH] `repeated_full_trace` — stage 11.13 · `angle_bisector_ratio_11_13` (formatted lane, type reject_zero_side, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: claimed angle-bisector ratio ⏎ goal: validate_side_lengths ⏎ use: angle_bisector_precondition ⏎ $AC=0$`

### [HIGH] `repeated_full_trace` — stage 11.13 · `angle_bisector_ratio_11_13` (raw lane, type reject_zero_side, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: claimed angle-bisector ratio ⏎ goal: validate_side_lengths ⏎ use: angle_bisector_precondition ⏎ $AC=0$`

### [HIGH] `repeated_full_trace` — stage 11.15 · `auxiliary_construction_discovery_11_15` (formatted lane, type reject_unneeded_circle, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: proposed auxiliary(construct(circumcircle_ABC)) ⏎ goal: validate_auxiliary_witness ⏎ use: auxiliary_construction_precondition ⏎ fact: target_predicate_requires_parallel_angle_transfer`

### [HIGH] `repeated_full_trace` — stage 11.15 · `auxiliary_construction_discovery_11_15` (raw lane, type reject_unneeded_circle, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: proposed auxiliary(construct(circumcircle_ABC)) ⏎ goal: validate_auxiliary_witness ⏎ use: auxiliary_construction_precondition ⏎ fact: target_predicate_requires_parallel_angle_transfer`

### [HIGH] `repeated_full_trace` — stage 11.15 · `auxiliary_construction_discovery_11_15` (formatted lane, type reject_wrong_construction, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: proposed auxiliary(construct(random_point_P)) ⏎ goal: validate_auxiliary_witness ⏎ use: auxiliary_construction_precondition ⏎ fact: target_predicate_requires_midpoint_or_parallel`

### [HIGH] `repeated_full_trace` — stage 11.15 · `auxiliary_construction_discovery_11_15` (raw lane, type reject_wrong_construction, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: proposed auxiliary(construct(random_point_P)) ⏎ goal: validate_auxiliary_witness ⏎ use: auxiliary_construction_precondition ⏎ fact: target_predicate_requires_midpoint_or_parallel`

### [HIGH] `repeated_full_trace` — stage 11.19 · `vector_matrix_geometry_bridge_11_19` (formatted lane, type projection_zero_reject, rate 1.00)

Full reasoning trace repeats across 24/24 samples.

> `given: vector_matrix_payload ⏎ goal: projection_zero_reject ⏎ use: vector_matrix_geometry_bridge ⏎ $v=(0,0)$`
