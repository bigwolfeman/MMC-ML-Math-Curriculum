# Generator-Repetition Audit

- **Timestamp:** 2026-07-16T02:13:58
- **Runtime:** 6.56s  ·  **workers:** 6
- **Base seed:** 20260716  ·  **difficulty:** 1.0
- **Coverage:** 885 stages · 945 generators · 4585 problem-type surfaces · 155400 samples
- **Certification:** 33168/33180 accepted, 12 rejected  ·  levels {'C1_answer_oracle': 11179, 'C0_shape_valid': 1651, 'C2_proof_leaf': 16316, 'C3_proof_assembly': 3854, 'C4_kernel_checked': 180}
- **Gate:** 🔴 FAIL — 90 finding(s) at/above `CRITICAL` (allowed 0)

## Findings by severity

| Severity | Count |
|---|---|
| CRITICAL | 90 |
| HIGH | 15561 |
| MEDIUM | 33412 |
| LOW | 0 |
| INFO | 1159 |
| **Total** | **50222** |

## Findings by detector

| Detector | Count |
|---|---|
| `repeated_full_trace` | 9548 |
| `repeated_full_question` | 9061 |
| `repeated_question_trace_pair` | 8863 |
| `low_unique_trace_ratio` | 8230 |
| `dominant_template` | 5650 |
| `low_unique_question_ratio` | 3703 |
| `requested_type_ignored` | 1695 |
| `step_count_violation` | 1584 |
| `semantic_noop` | 1159 |
| `declared_type_never_produced` | 339 |
| `nonadjacent_exact_duplicate_line` | 194 |
| `adjacent_exact_duplicate_line` | 180 |
| `non_deterministic_generation` | 10 |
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
| 5.7.1 | 6 | 10 | 7 | 0 | 12 | 35 |
| 70.3 | 5 | 20 | 43 | 0 | 5 | 73 |
| 5.7.2 | 5 | 5 | 5 | 0 | 10 | 25 |
| 10.11 | 4 | 28 | 54 | 0 | 6 | 92 |
| 11.10 | 3 | 30 | 68 | 0 | 6 | 107 |
| 6.21.1 | 3 | 27 | 62 | 0 | 14 | 106 |
| 4.10.4 | 3 | 5 | 2 | 0 | 14 | 24 |
| 5.6.2 | 3 | 3 | 0 | 0 | 6 | 12 |
| 6.12.1 | 2 | 56 | 158 | 0 | 4 | 220 |
| 6.2.3 | 2 | 56 | 154 | 0 | 20 | 232 |
| 6.3.8 | 2 | 45 | 97 | 0 | 2 | 146 |
| 11.19 | 2 | 36 | 91 | 0 | 11 | 140 |
| 64.8 | 2 | 29 | 79 | 0 | 7 | 117 |
| 9.6 | 2 | 26 | 45 | 0 | 13 | 86 |
| 10.4 | 2 | 23 | 46 | 0 | 9 | 80 |
| 10.7 | 2 | 18 | 42 | 0 | 9 | 71 |
| 2.16.2 | 2 | 12 | 21 | 0 | 9 | 44 |
| 2.17.4 | 2 | 8 | 12 | 0 | 10 | 32 |
| 4.10.5 | 2 | 6 | 7 | 0 | 13 | 28 |
| 2.31 | 2 | 5 | 4 | 0 | 4 | 15 |
| 4.10.3 | 2 | 4 | 4 | 0 | 13 | 23 |
| 4.9.1 | 2 | 4 | 4 | 0 | 2 | 12 |
| 3.13.3 | 2 | 4 | 3 | 0 | 4 | 13 |
| 4.4.5 | 2 | 3 | 5 | 0 | 6 | 16 |
| 2.32 | 2 | 3 | 2 | 0 | 4 | 11 |

## Top 60 findings (severity, then repetition rate)

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 10.11 · `trig_radian_triangle_bridge_10_11` (raw lane, type inverse_cos_exact, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$t=0$ ⏎ $t=0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 10.11 · `trig_radian_triangle_bridge_10_11` (raw lane, type inverse_sin_exact, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$t=π/3$ ⏎ $t=π/3$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 10.11 · `trig_radian_triangle_bridge_10_11` (raw lane, type law_sines_radian, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$b=20$ ⏎ $b=20$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 10.7 · `radical_axis_power_10_7` (raw lane, type fractional_power_segment, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$x=15/2$ ⏎ $x=15/2$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 11.19 · `vector_matrix_geometry_bridge_11_19` (raw lane, type rotation_matrix_quadrant, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$R(99,1)=(−1,99)$ ⏎ $R(99,1)=(−1,99)$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 5.6.2 · `alg_mdist_single_lg` (raw lane, type mdist_single_lg_zero_inner, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$19x + 607 = 649,704$ ⏎ $19x + 607 = 649,704$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 5.7.1 · `alg_frac_coeff` (raw lane, type frac_coeff_zero_const, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$\frac{3}{5}x = 588$ ⏎ $\frac{3}{5}x = 588$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 5.7.2 · `alg_dec_coeff` (raw lane, type dec_coeff_zero_const, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$5.1x = −3,009$ ⏎ $5.1x = −3,009$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.21.1 · `algebra_modeling_6_21_1` (raw lane, type model_work_boundary_pair, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$t = 9,900/199$ ⏎ $t = 9,900/199$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 64.8 · `hyperbolic_disk_half_plane_64_8` (raw lane, type disk_radial_distance, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$d=ln(2)$ ⏎ $d=ln(2)$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 70.3 · `stage70_policy_improvement_70_3` (raw lane, type <mixture>, rate 1.00)

48/48 samples contain adjacent byte-identical trace lines.

> `$pi_new={a}$ ⏎ $pi_new={a}$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 70.3 · `stage70_policy_improvement_70_3` (raw lane, type stage70_policy_improvement, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$pi_new={a}$ ⏎ $pi_new={a}$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 70.3 · `stage70_policy_improvement_70_3` (raw lane, type stage70_policy_improvement_dominated_old, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$pi_new={a}$ ⏎ $pi_new={a}$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 70.3 · `stage70_policy_improvement_70_3` (raw lane, type stage70_policy_improvement_negative, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$pi_new={a}$ ⏎ $pi_new={a}$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 70.3 · `stage70_policy_improvement_70_3` (raw lane, type stage70_policy_improvement_tie, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$pi_new={a,b}$ ⏎ $pi_new={a,b}$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 9.6 · `area_ratio_common_height_9_6` (raw lane, type total_area_partition, rate 1.00)

24/24 samples contain adjacent byte-identical trace lines.

> `$[first]=4,975×99/199$ ⏎ $[first]=4,975×99/199$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 10.4 · `chord_intersection_power_10_4` (raw lane, type fractional_segment, rate 0.67)

16/24 samples contain adjacent byte-identical trace lines.

> `$x=15/2$ ⏎ $x=15/2$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 11.10 · `mass_points_11_10` (raw lane, type balance_check, rate 0.54)

13/24 samples contain adjacent byte-identical trace lines.

> `$AP/PD=199/99$ ⏎ $AP/PD=199/99$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 11.10 · `mass_points_11_10` (raw lane, type recover_side_ratio, rate 0.46)

11/24 samples contain adjacent byte-identical trace lines.

> `$BD/DC=99/100$ ⏎ $BD/DC=99/100$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 10.11 · `trig_radian_triangle_bridge_10_11` (raw lane, type <mixture>, rate 0.44)

21/48 samples contain adjacent byte-identical trace lines.

> `$b=6√3$ ⏎ $b=6√3$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.12.4 · `compound_ineq_and` (raw lane, type <mixture>, rate 0.42)

20/48 samples contain adjacent byte-identical trace lines.

> `$−6 ≤ w ≤ −3$ ⏎ $−6 ≤ w ≤ −3$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.12.4 · `compound_ineq_and` (raw lane, type compound_ineq_and, rate 0.42)

10/24 samples contain adjacent byte-identical trace lines.

> `$−6 ≤ w ≤ −1$ ⏎ $−6 ≤ w ≤ −1$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.21.1 · `algebra_modeling_6_21_1` (raw lane, type model_work, rate 0.33)

8/24 samples contain adjacent byte-identical trace lines.

> `$t = 6/5$ ⏎ $t = 6/5$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.6.2 · `alg_system_elim` (raw lane, type system_elim, rate 0.33)

8/24 samples contain adjacent byte-identical trace lines.

> `$y = 8$ ⏎ $y = 8$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.6.2 · `alg_system_elim` (raw lane, type <mixture>, rate 0.29)

14/48 samples contain adjacent byte-identical trace lines.

> `$y = 9$ ⏎ $y = 9$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.9.1 · `decimal_compare_small` (raw lane, type <mixture>, rate 0.27)

13/48 samples contain adjacent byte-identical trace lines.

> `$5 = 5$ ⏎ $5 = 5$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.9.1 · `decimal_compare_small` (raw lane, type decimal_compare_same_dp, rate 0.25)

6/24 samples contain adjacent byte-identical trace lines.

> `$0 = 0$ ⏎ $0 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.3.8 · `completing_square_leading` (raw lane, type <mixture>, rate 0.25)

12/48 samples contain adjacent byte-identical trace lines.

> `$z² − 4z = 0$ ⏎ $z² − 4z = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 5.7.1 · `alg_frac_coeff` (raw lane, type <mixture>, rate 0.23)

11/48 samples contain adjacent byte-identical trace lines.

> `$\frac{9}{10}x = −63$ ⏎ $\frac{9}{10}x = −63$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 5.7.2 · `alg_dec_coeff` (raw lane, type <mixture>, rate 0.23)

11/48 samples contain adjacent byte-identical trace lines.

> `$9.3x = 8,463$ ⏎ $9.3x = 8,463$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 10.3 · `tangent_chord_angle_10_3` (raw lane, type near_diameter_tangent, rate 0.21)

5/24 samples contain adjacent byte-identical trace lines.

> `$angle=π/2$ ⏎ $angle=π/2$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.4.5 · `decimal_div_4_4_5` (raw lane, type <mixture>, rate 0.17)

8/48 samples contain adjacent byte-identical trace lines.

> `$7 ÷ 7 = 1$, $7 × 1 = 7$, $7 − 7 = 0$ ⏎ $7 ÷ 7 = 1$, $7 × 1 = 7$, $7 − 7 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 5.7.1 · `alg_frac_coeff` (raw lane, type frac_coeff_boundary_x, rate 0.17)

4/24 samples contain adjacent byte-identical trace lines.

> `$\frac{1}{10}x = 1$ ⏎ $\frac{1}{10}x = 1$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.2.3 · `alg_foil_general` (raw lane, type foil_general, rate 0.17)

4/24 samples contain adjacent byte-identical trace lines.

> `$9x^2$ ⏎ $9x^2$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 11.10 · `mass_points_11_10` (raw lane, type <mixture>, rate 0.15)

7/48 samples contain adjacent byte-identical trace lines.

> `$BD/DC=99/100$ ⏎ $BD/DC=99/100$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.31 · `pemdas_negative_2z` (raw lane, type pemdas_negative_3_4digit, rate 0.12)

3/24 samples contain adjacent byte-identical trace lines.

> `$= 98,642$ ⏎ $= 98,642$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.4.5 · `decimal_div_4_4_5` (raw lane, type decimal_div_dec_by_int_1dp, rate 0.12)

3/24 samples contain adjacent byte-identical trace lines.

> `$9 ÷ 1 = 9$, $1 × 9 = 9$, $9 − 9 = 0$ ⏎ $9 ÷ 1 = 9$, $1 × 9 = 9$, $9 − 9 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 5.6.2 · `alg_mdist_single_lg` (raw lane, type <mixture>, rate 0.12)

6/48 samples contain adjacent byte-identical trace lines.

> `$7x − 362 = 495,763$ ⏎ $7x − 362 = 495,763$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 5.6.2 · `alg_mdist_single_lg` (raw lane, type mdist_single_lg_boundary_solution, rate 0.12)

3/24 samples contain adjacent byte-identical trace lines.

> `$50x − 999 = 49,051$ ⏎ $50x − 999 = 49,051$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.12.1 · `alg_inequality_linear` (raw lane, type inequality_linear, rate 0.12)

3/24 samples contain adjacent byte-identical trace lines.

> `$x ≥ −9$ ⏎ $x ≥ −9$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.3.8 · `completing_square_leading` (raw lane, type completing_square_leading, rate 0.12)

3/24 samples contain adjacent byte-identical trace lines.

> `$y² − 6y = 0$ ⏎ $y² − 6y = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 64.8 · `hyperbolic_disk_half_plane_64_8` (raw lane, type <mixture>, rate 0.12)

6/48 samples contain adjacent byte-identical trace lines.

> `$d=ln(3)$ ⏎ $d=ln(3)$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 9.6 · `area_ratio_common_height_9_6` (raw lane, type <mixture>, rate 0.12)

6/48 samples contain adjacent byte-identical trace lines.

> `$[first]=9,950×100/199$ ⏎ $[first]=9,950×100/199$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.31 · `pemdas_negative_2z` (raw lane, type <mixture>, rate 0.10)

5/48 samples contain adjacent byte-identical trace lines.

> `$= 408,030$ ⏎ $= 408,030$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.32 · `pemdas_negative_2za` (raw lane, type <mixture>, rate 0.10)

5/48 samples contain adjacent byte-identical trace lines.

> `$40 ÷ 6 = 6$, $6 × 6 = 36$, $40 − 36 = 4$ ⏎ $40 ÷ 6 = 6$, $6 × 6 = 36$, $40 − 36 = 4$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.9.2 · `decimal_compare_large` (raw lane, type <mixture>, rate 0.10)

5/48 samples contain adjacent byte-identical trace lines.

> `$8 = 8$ ⏎ $8 = 8$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 10.4 · `chord_intersection_power_10_4` (raw lane, type <mixture>, rate 0.08)

4/48 samples contain adjacent byte-identical trace lines.

> `$x=15/2$ ⏎ $x=15/2$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 10.7 · `radical_axis_power_10_7` (raw lane, type <mixture>, rate 0.08)

4/48 samples contain adjacent byte-identical trace lines.

> `$x=15/2$ ⏎ $x=15/2$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.3 · `decimal_pemdas_mul_first` (raw lane, type a-b/c, rate 0.08)

2/24 samples contain adjacent byte-identical trace lines.

> `$3 ÷ 1 = 3$, $1 × 3 = 3$, $3 − 3 = 0$ ⏎ $3 ÷ 1 = 3$, $1 × 3 = 3$, $3 − 3 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.4 · `decimal_pemdas_parens` (raw lane, type (a-b)/c, rate 0.08)

2/24 samples contain adjacent byte-identical trace lines.

> `$5 ÷ 1 = 5$, $1 × 5 = 5$, $5 − 5 = 0$ ⏎ $5 ÷ 1 = 5$, $1 × 5 = 5$, $5 − 5 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 5.7.1 · `alg_frac_coeff` (raw lane, type frac_coeff_negative, rate 0.08)

2/24 samples contain adjacent byte-identical trace lines.

> `$\frac{-1}{10}x = −50$ ⏎ $\frac{-1}{10}x = −50$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.12.1 · `alg_inequality_linear` (raw lane, type <mixture>, rate 0.08)

4/48 samples contain adjacent byte-identical trace lines.

> `$x ≤ −2$ ⏎ $x ≤ −2$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 11.19 · `vector_matrix_geometry_bridge_11_19` (raw lane, type <mixture>, rate 0.06)

3/48 samples contain adjacent byte-identical trace lines.

> `$R(99,1)=(−1,99)$ ⏎ $R(99,1)=(−1,99)$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.11.1 · `division_3div1_2k1` (raw lane, type <mixture>, rate 0.06)

3/48 samples contain adjacent byte-identical trace lines.

> `$9 ÷ 9 = 1$, $9 × 1 = 9$, $9 − 9 = 0$ ⏎ $9 ÷ 9 = 1$, $9 × 1 = 9$, $9 − 9 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.13 · `division_4digit_2m` (raw lane, type <mixture>, rate 0.06)

3/48 samples contain adjacent byte-identical trace lines.

> `$46 ÷ 7 = 6$, $7 × 6 = 42$, $46 − 42 = 4$ ⏎ $46 ÷ 7 = 6$, $7 × 6 = 42$, $46 − 42 = 4$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 4.10.4 · `decimal_pemdas_parens` (raw lane, type <mixture>, rate 0.06)

3/48 samples contain adjacent byte-identical trace lines.

> `$8 ÷ 8 = 1$, $8 × 1 = 8$, $8 − 8 = 0$ ⏎ $8 ÷ 8 = 1$, $8 × 1 = 8$, $8 − 8 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.14.2 · `func_inverse_linear` (raw lane, type <mixture>, rate 0.06)

3/48 samples contain adjacent byte-identical trace lines.

> `$z = 9y$ ⏎ $z = 9y$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 6.2.3 · `alg_foil_general` (raw lane, type <mixture>, rate 0.06)

3/48 samples contain adjacent byte-identical trace lines.

> `$12x^2 − 28x$ ⏎ $12x^2 − 28x$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.11.2 · `division_3div2_2k2` (raw lane, type division_3div2_substage, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$8 ÷ 8 = 1$, $8 × 1 = 8$, $8 − 8 = 0$ ⏎ $8 ÷ 8 = 1$, $8 × 1 = 8$, $8 − 8 = 0$`

### [CRITICAL] `adjacent_exact_duplicate_line` — stage 2.16.2 · `pemdas_1_2digit_2` (raw lane, type add_div, rate 0.04)

1/24 samples contain adjacent byte-identical trace lines.

> `$4 ÷ 4 = 1$, $4 × 1 = 4$, $4 − 4 = 0$ ⏎ $4 ÷ 4 = 1$, $4 × 1 = 4$, $4 − 4 = 0$`
