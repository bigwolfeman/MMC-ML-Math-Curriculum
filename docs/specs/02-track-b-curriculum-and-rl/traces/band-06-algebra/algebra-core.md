# Trace family: algebra.algebra_core (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build); the lanes of the diversity generators of 6.2.x and 6.3.1-6.3.6 added at v2.3 (2026-09-28, leaf W2B, STYLE.md §6.5). The lint and admission results are in the L6B leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Authors: L6B, W2B (the diversity lanes). Date: 2026-09-27, 2026-09-28. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200; the bind lines were also checked on seeds 1-8000).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family simplifies, expands and factors one polynomial (6.1.x, 6.2.x,
6.3.1-6.3.6) and solves a linear system of two equations (6.6.1-6.6.3). Every
program transcribes the question's expression once and calls the sympy
function the question asks for: nothing for a simplification (sympy combines
like terms when it builds the expression), `sympy.expand`, `sympy.factor`, or
`sympy.linsolve` over the two equations.

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/algebra_core.py`.

| id | name | generator |
|---|---|---|
| 6.1.1 | Combine Like Terms Linear | `alg_combine_linear` (`AlgCombineLinearGenerator`, `algebra_core.py:235`) |
| 6.1.2 | Combine Like Terms Quadratic | `alg_combine_quad` (`AlgCombineQuadGenerator`, `algebra_core.py:327`) |
| 6.1.3 | Polynomial Add/Sub | `alg_poly_addsub` (`AlgPolyAddSubGenerator`, `algebra_core.py:441`) |
| 6.2.1 | Basic FOIL | `alg_foil_basic` (`AlgFoilBasicGenerator`, `algebra_core.py:854`) |
| 6.2.2 | FOIL Negatives | `alg_foil_neg` (`AlgFoilNegGenerator`, `algebra_core.py:891`) |
| 6.2.3 | General FOIL | `alg_foil_general` (`AlgFoilGeneralGenerator`, `algebra_core.py:932`) |
| 6.2.4 | Special Products | `alg_foil_special` (`AlgFoilSpecialGenerator`, `algebra_core.py:975`) |
| 6.2.5 | FOIL Large Coefficients | `alg_foil_lg` (`AlgFoilLgGenerator`, `algebra_core.py:1029`) |
| 6.3.1 | GCF Factoring | `alg_factor_gcf` (`AlgFactorGcfGenerator`, `algebra_core.py:1072`) |
| 6.3.2 | Trinomial Factoring Positive | `alg_factor_trinomial_pos` (`AlgFactorTrinomialPosGenerator`, `algebra_core.py:1165`) |
| 6.3.3 | Trinomial Factoring Mixed | `alg_factor_trinomial_mix` (`AlgFactorTrinomialMixGenerator`, `algebra_core.py:1217`) |
| 6.3.4 | Leading Coefficient Factoring | `alg_factor_leading` (`AlgFactorLeadingGenerator`, `algebra_core.py:1302`) |
| 6.3.5 | Special Factoring | `alg_factor_special` (`AlgFactorSpecialGenerator`, `algebra_core.py:1427`) |
| 6.3.6 | Sum/Difference of Cubes | `alg_factor_cubes` (`AlgFactorCubesGenerator`, `algebra_core.py:1508`) |
| 6.6.1 | Systems Substitution | `alg_system_sub` (`AlgSystemSubGenerator`, `algebra_core.py:2370`) |
| 6.6.2 | Systems Elimination | `alg_system_elim` (`AlgSystemElimGenerator`, `algebra_core.py:2469`) |
| 6.6.3 | Systems General | `alg_system_general` (`AlgSystemGeneralGenerator`, `algebra_core.py:2540`) |

Each 6.2.x substage also registers `poly_foil_diversity_a_6_2_N` and
`poly_foil_diversity_b_6_2_N`, and each 6.3.1-6.3.6 substage
`poly_factor_diversity_a_6_3_N` and `poly_factor_diversity_b_6_3_N`
(`generators/algebra/polynomials.py:1405`). Training draws every generator a
substage registers, and so does the tool path (STYLE.md §6.5): generator 0
above, then the two diversity generators. They draw disjoint lanes, 4 each,
named after the shape of the instance (`zero_constant`, `gcf_fraction`, ...),
and every question names its lane. The coverage block lists the lanes of all
three generators; §5 holds one block per substage for the 8 diversity lanes.

Coverage (every lane of every generator over seeds 1-400):

```coverage
module: algebra/algebra_core.py
stages: 6.1.1 6.1.2 6.1.3 6.2.1 6.2.2 6.2.3 6.2.4 6.2.5 6.3.1 6.3.2 6.3.3 6.3.4 6.3.5 6.3.6 6.6.1 6.6.2 6.6.3
stage | lane | tool | status | note
6.1.1 | combine_linear | python | record | 400/400 admitted, 297 distinct answers
6.1.2 | combine_quad | python | record | 400/400 admitted, 396 distinct answers
6.1.3 | poly_addsub | python | record | 400/400 admitted, 400 distinct answers
6.2.1 | foil_basic | python | record | 400/400 admitted, 45 distinct answers
6.2.1 | boundary_coefficients | python | record | 94/94 admitted, 93 distinct answers; `poly_foil_diversity_b_6_2_1`
6.2.1 | cancelling_middle | python | record | 97/97 admitted, 44 distinct answers; `poly_foil_diversity_a_6_2_1`
6.2.1 | decimal_constants | python | record | 94/94 admitted, 94 distinct answers; `poly_foil_diversity_a_6_2_1`
6.2.1 | fraction_constants | python | record | 97/97 admitted, 95 distinct answers; `poly_foil_diversity_b_6_2_1`
6.2.1 | minus_unit_coefficient | python | record | 100/100 admitted, 96 distinct answers; `poly_foil_diversity_a_6_2_1`
6.2.1 | repeated_factor | python | record | 100/100 admitted, 42 distinct answers; `poly_foil_diversity_b_6_2_1`
6.2.1 | unit_coefficient | python | record | 109/109 admitted, 101 distinct answers; `poly_foil_diversity_b_6_2_1`
6.2.1 | zero_constant | python | record | 109/109 admitted, 58 distinct answers; `poly_foil_diversity_a_6_2_1`
6.2.2 | foil_neg | python | record | 400/400 admitted, 121 distinct answers
6.2.2 | boundary_coefficients | python | record | 94/94 admitted, 94 distinct answers; `poly_foil_diversity_b_6_2_2`
6.2.2 | cancelling_middle | python | record | 97/97 admitted, 58 distinct answers; `poly_foil_diversity_a_6_2_2`
6.2.2 | decimal_constants | python | record | 94/94 admitted, 94 distinct answers; `poly_foil_diversity_a_6_2_2`; the same draw as 6.2.1 `decimal_constants` at every seed (§8 B-3)
6.2.2 | fraction_constants | python | record | 97/97 admitted, 95 distinct answers; `poly_foil_diversity_b_6_2_2`; the same draw as 6.2.1 `fraction_constants` at every seed (§8 B-3)
6.2.2 | minus_unit_coefficient | python | record | 100/100 admitted, 99 distinct answers; `poly_foil_diversity_a_6_2_2`
6.2.2 | repeated_factor | python | record | 100/100 admitted, 67 distinct answers; `poly_foil_diversity_b_6_2_2`
6.2.2 | unit_coefficient | python | record | 109/109 admitted, 107 distinct answers; `poly_foil_diversity_b_6_2_2`
6.2.2 | zero_constant | python | record | 109/109 admitted, 88 distinct answers; `poly_foil_diversity_a_6_2_2`
6.2.3 | foil_general | python | record | 400/400 admitted, 367 distinct answers
6.2.3 | boundary_coefficients | python | record | 94/94 admitted, 94 distinct answers; `poly_foil_diversity_b_6_2_3`
6.2.3 | cancelling_middle | python | record | 97/97 admitted, 51 distinct answers; `poly_foil_diversity_a_6_2_3`
6.2.3 | decimal_constants | python | record | 94/94 admitted, 94 distinct answers; `poly_foil_diversity_a_6_2_3`; the same draw as 6.2.1 `decimal_constants` at every seed (§8 B-3)
6.2.3 | fraction_constants | python | record | 97/97 admitted, 95 distinct answers; `poly_foil_diversity_b_6_2_3`; the same draw as 6.2.1 `fraction_constants` at every seed (§8 B-3)
6.2.3 | minus_unit_coefficient | python | record | 100/100 admitted, 99 distinct answers; `poly_foil_diversity_a_6_2_3`
6.2.3 | repeated_factor | python | record | 100/100 admitted, 78 distinct answers; `poly_foil_diversity_b_6_2_3`
6.2.3 | unit_coefficient | python | record | 109/109 admitted, 108 distinct answers; `poly_foil_diversity_b_6_2_3`
6.2.3 | zero_constant | python | record | 109/109 admitted, 105 distinct answers; `poly_foil_diversity_a_6_2_3`
6.2.4 | foil_special | python | record | 400/400 admitted, 341 distinct answers
6.2.4 | boundary_coefficients | python | record | 94/94 admitted, 94 distinct answers; `poly_foil_diversity_b_6_2_4`; the same draw as 6.2.2 `boundary_coefficients` at every seed (§8 B-3)
6.2.4 | cancelling_middle | python | record | 97/97 admitted, 67 distinct answers; `poly_foil_diversity_a_6_2_4`
6.2.4 | decimal_constants | python | record | 94/94 admitted, 94 distinct answers; `poly_foil_diversity_a_6_2_4`; the same draw as 6.2.1 `decimal_constants` at every seed (§8 B-3)
6.2.4 | fraction_constants | python | record | 97/97 admitted, 95 distinct answers; `poly_foil_diversity_b_6_2_4`; the same draw as 6.2.1 `fraction_constants` at every seed (§8 B-3)
6.2.4 | minus_unit_coefficient | python | record | 100/100 admitted, 100 distinct answers; `poly_foil_diversity_a_6_2_4`
6.2.4 | repeated_factor | python | record | 100/100 admitted, 84 distinct answers; `poly_foil_diversity_b_6_2_4`
6.2.4 | unit_coefficient | python | record | 109/109 admitted, 109 distinct answers; `poly_foil_diversity_b_6_2_4`
6.2.4 | zero_constant | python | record | 109/109 admitted, 101 distinct answers; `poly_foil_diversity_a_6_2_4`
6.2.5 | foil_lg | python | record | 400/400 admitted, 400 distinct answers
6.2.5 | boundary_coefficients | python | record | 92/94 admitted, 92 distinct answers; `poly_foil_diversity_b_6_2_5`; degenerate: a response numeral over 5 digits (the one-step cap), 2/94 draws (maintainer ruling W2)
6.2.5 | cancelling_middle | python | record | 81/97 admitted, 77 distinct answers; `poly_foil_diversity_a_6_2_5`; degenerate: a response numeral over 5 digits (the one-step cap), 16/97 draws (maintainer ruling W2)
6.2.5 | decimal_constants | python | record | 94/94 admitted, 94 distinct answers; `poly_foil_diversity_a_6_2_5`; the same draw as 6.2.1 `decimal_constants` at every seed (§8 B-3)
6.2.5 | fraction_constants | python | record | 97/97 admitted, 95 distinct answers; `poly_foil_diversity_b_6_2_5`; the same draw as 6.2.1 `fraction_constants` at every seed (§8 B-3)
6.2.5 | minus_unit_coefficient | python | record | 100/100 admitted, 100 distinct answers; `poly_foil_diversity_a_6_2_5`
6.2.5 | repeated_factor | python | record | 100/100 admitted, 100 distinct answers; `poly_foil_diversity_b_6_2_5`
6.2.5 | unit_coefficient | python | record | 109/109 admitted, 109 distinct answers; `poly_foil_diversity_b_6_2_5`
6.2.5 | zero_constant | python | record | 109/109 admitted, 109 distinct answers; `poly_foil_diversity_a_6_2_5`
6.3.1 | factor_gcf | python | record | 400/400 admitted, 360 distinct answers
6.3.1 | gcf_decimal | python | record | 94/94 admitted, 93 distinct answers; `poly_factor_diversity_b_6_3_1`
6.3.1 | gcf_fraction | python | record | 94/94 admitted, 93 distinct answers; `poly_factor_diversity_a_6_3_1`
6.3.1 | leading_grouping | python | record | 97/97 admitted, 93 distinct answers; `poly_factor_diversity_a_6_3_1`
6.3.1 | minus_one_root | python | record | 100/100 admitted, 40 distinct answers; `poly_factor_diversity_a_6_3_1`
6.3.1 | opposite_boundary_roots | python | record | 100/100 admitted, 15 distinct answers; `poly_factor_diversity_b_6_3_1`
6.3.1 | repeated_root | python | record | 109/109 admitted, 62 distinct answers; `poly_factor_diversity_b_6_3_1`
6.3.1 | square_boundary | python | record | 97/97 admitted, 18 distinct answers; `poly_factor_diversity_b_6_3_1`
6.3.1 | zero_root | python | record | 109/109 admitted, 37 distinct answers; `poly_factor_diversity_a_6_3_1`
6.3.2 | factor_trinomial_pos | python | record | 345/400 admitted, 36 distinct answers; degenerate: a perfect square, also drawn by 6.3.5, 55/400 draws of seeds 1-400 (93/800 of 401-1200) (§8 B-1)
6.3.2 | gcf_decimal | python | record | 94/94 admitted, 93 distinct answers; `poly_factor_diversity_b_6_3_2`; the same draw as 6.3.1 `gcf_decimal` at every seed (§8 B-3)
6.3.2 | gcf_fraction | python | record | 94/94 admitted, 93 distinct answers; `poly_factor_diversity_a_6_3_2`; the same draw as 6.3.1 `gcf_fraction` at every seed (§8 B-3)
6.3.2 | leading_grouping | python | record | 97/97 admitted, 96 distinct answers; `poly_factor_diversity_a_6_3_2`
6.3.2 | minus_one_root | python | record | 100/100 admitted, 40 distinct answers; `poly_factor_diversity_a_6_3_2`; the same draw as 6.3.1 `minus_one_root` at every seed (§8 B-3)
6.3.2 | opposite_boundary_roots | python | record | 100/100 admitted, 15 distinct answers; `poly_factor_diversity_b_6_3_2`; the same draw as 6.3.1 `opposite_boundary_roots` at every seed (§8 B-3)
6.3.2 | repeated_root | python | record | 109/109 admitted, 69 distinct answers; `poly_factor_diversity_b_6_3_2`
6.3.2 | square_boundary | python | record | 97/97 admitted, 26 distinct answers; `poly_factor_diversity_b_6_3_2`
6.3.2 | zero_root | python | record | 109/109 admitted, 37 distinct answers; `poly_factor_diversity_a_6_3_2`; the same draw as 6.3.1 `zero_root` at every seed (§8 B-3)
6.3.3 | factor_trinomial_mix | python | record | 345/400 admitted, 104 distinct answers; degenerate: a perfect square or a difference of squares, also drawn by 6.3.5, 55/400 draws of seeds 1-400 (93/800 of 401-1200) (§8 B-1)
6.3.3 | gcf_decimal | python | record | 94/94 admitted, 94 distinct answers; `poly_factor_diversity_b_6_3_3`
6.3.3 | gcf_fraction | python | record | 94/94 admitted, 94 distinct answers; `poly_factor_diversity_a_6_3_3`
6.3.3 | leading_grouping | python | record | 97/97 admitted, 97 distinct answers; `poly_factor_diversity_a_6_3_3`
6.3.3 | minus_one_root | python | record | 100/100 admitted, 47 distinct answers; `poly_factor_diversity_a_6_3_3`
6.3.3 | opposite_boundary_roots | python | record | 100/100 admitted, 15 distinct answers; `poly_factor_diversity_b_6_3_3`; the same draw as 6.3.1 `opposite_boundary_roots` at every seed (§8 B-3)
6.3.3 | repeated_root | python | record | 109/109 admitted, 78 distinct answers; `poly_factor_diversity_b_6_3_3`
6.3.3 | square_boundary | python | record | 97/97 admitted, 36 distinct answers; `poly_factor_diversity_b_6_3_3`
6.3.3 | zero_root | python | record | 109/109 admitted, 43 distinct answers; `poly_factor_diversity_a_6_3_3`
6.3.4 | factor_leading | python | record | 390/400 admitted, 348 distinct answers; degenerate: a perfect square or a difference of squares, also drawn by 6.3.2 or 6.3.5, 10/400 draws of seeds 1-400 (28/800 of 401-1200) (§8 B-1)
6.3.4 | gcf_decimal | python | record | 94/94 admitted, 93 distinct answers; `poly_factor_diversity_b_6_3_4`; the same draw as 6.3.1 `gcf_decimal` at every seed (§8 B-3)
6.3.4 | gcf_fraction | python | record | 94/94 admitted, 93 distinct answers; `poly_factor_diversity_a_6_3_4`; the same draw as 6.3.1 `gcf_fraction` at every seed (§8 B-3)
6.3.4 | leading_grouping | python | record | 97/97 admitted, 96 distinct answers; `poly_factor_diversity_a_6_3_4`
6.3.4 | minus_one_root | python | record | 100/100 admitted, 40 distinct answers; `poly_factor_diversity_a_6_3_4`; the same draw as 6.3.1 `minus_one_root` at every seed (§8 B-3)
6.3.4 | opposite_boundary_roots | python | record | 100/100 admitted, 15 distinct answers; `poly_factor_diversity_b_6_3_4`; the same draw as 6.3.1 `opposite_boundary_roots` at every seed (§8 B-3)
6.3.4 | repeated_root | python | record | 109/109 admitted, 87 distinct answers; `poly_factor_diversity_b_6_3_4`
6.3.4 | square_boundary | python | record | 97/97 admitted, 52 distinct answers; `poly_factor_diversity_b_6_3_4`
6.3.4 | zero_root | python | record | 109/109 admitted, 37 distinct answers; `poly_factor_diversity_a_6_3_4`; the same draw as 6.3.1 `zero_root` at every seed (§8 B-3)
6.3.5 | factor_special | python | record | 400/400 admitted, 299 distinct answers
6.3.5 | gcf_decimal | python | record | 94/94 admitted, 94 distinct answers; `poly_factor_diversity_b_6_3_5`
6.3.5 | gcf_fraction | python | record | 94/94 admitted, 94 distinct answers; `poly_factor_diversity_a_6_3_5`
6.3.5 | leading_grouping | python | record | 97/97 admitted, 96 distinct answers; `poly_factor_diversity_a_6_3_5`
6.3.5 | minus_one_root | python | record | 100/100 admitted, 49 distinct answers; `poly_factor_diversity_a_6_3_5`
6.3.5 | opposite_boundary_roots | python | record | 100/100 admitted, 15 distinct answers; `poly_factor_diversity_b_6_3_5`; the same draw as 6.3.1 `opposite_boundary_roots` at every seed (§8 B-3)
6.3.5 | repeated_root | python | record | 109/109 admitted, 88 distinct answers; `poly_factor_diversity_b_6_3_5`
6.3.5 | square_boundary | python | record | 97/97 admitted, 43 distinct answers; `poly_factor_diversity_b_6_3_5`
6.3.5 | zero_root | python | record | 109/109 admitted, 49 distinct answers; `poly_factor_diversity_a_6_3_5`
6.3.6 | factor_cubes | python | record | 400/400 admitted, 287 distinct answers
6.3.6 | gcf_decimal | python | record | 94/94 admitted, 94 distinct answers; `poly_factor_diversity_b_6_3_6`; the same draw as 6.3.3 `gcf_decimal` at every seed (§8 B-3)
6.3.6 | gcf_fraction | python | record | 94/94 admitted, 94 distinct answers; `poly_factor_diversity_a_6_3_6`; the same draw as 6.3.3 `gcf_fraction` at every seed (§8 B-3)
6.3.6 | leading_grouping | python | record | 97/97 admitted, 97 distinct answers; `poly_factor_diversity_a_6_3_6`
6.3.6 | minus_one_root | python | record | 100/100 admitted, 47 distinct answers; `poly_factor_diversity_a_6_3_6`; the same draw as 6.3.3 `minus_one_root` at every seed (§8 B-3)
6.3.6 | opposite_boundary_roots | python | record | 100/100 admitted, 15 distinct answers; `poly_factor_diversity_b_6_3_6`; the same draw as 6.3.1 `opposite_boundary_roots` at every seed (§8 B-3)
6.3.6 | repeated_root | python | record | 109/109 admitted, 83 distinct answers; `poly_factor_diversity_b_6_3_6`
6.3.6 | square_boundary | python | record | 97/97 admitted, 38 distinct answers; `poly_factor_diversity_b_6_3_6`
6.3.6 | zero_root | python | record | 109/109 admitted, 43 distinct answers; `poly_factor_diversity_a_6_3_6`; the same draw as 6.3.3 `zero_root` at every seed (§8 B-3)
6.6.1 | system_sub | python | record | 400/400 admitted, 205 distinct answers
6.6.2 | system_elim | python | record | 400/400 admitted, 205 distinct answers
6.6.3 | system_general_eliminate_y | python | record | 81/81 admitted, 66 distinct answers
6.6.3 | system_general_eliminate_x | python | record | 89/89 admitted, 73 distinct answers
6.6.3 | system_general_boundary_coefficients | python | record | 79/79 admitted, 67 distinct answers
6.6.3 | system_general_zero_solution | python | record | 72/72 admitted, 18 distinct answers
6.6.3 | system_general_negative_solution | python | record | 79/79 admitted, 61 distinct answers
```

Counts: 109 rows, all `record`: 21 lanes of generator 0 and 88 lanes of the
diversity generators (8 per substage).

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.1.1 Combine Like Terms Linear

```text
===== seed 1  tokens 68  answer '6x + 7'
Express more simply $−2x + 8x + 7$?
<|S|>
<|0|> $−2x + 8x + 7$
<|1|> $x: −2 + 8 = 6$
<|2|> $6x + 7$
<|/S|>
<|A|>
6x + 7
<|/A|>

===== seed 2  tokens 66  answer 'x − 4'
Reduce to simplest form $−2x + 3x − 4$?
<|S|>
<|0|> $−2x + 3x − 4$
<|1|> $x: −2 + 3 = 1$
<|2|> $x − 4$
<|/S|>
<|A|>
x − 4
<|/A|>
```

### 6.1.2 Combine Like Terms Quadratic

```text
===== seed 1  tokens 119  answer 'x^2 + 14x − 3'
Express more simply $3x^2 + 7x − 2x^2 + 7x − 3$?
<|S|>
<|0|> $3x^2 + 7x − 2x^2 + 7x − 3$
<|1|> $x^2: 3 − 2 = 1$
<|2|> $x: 7 + 7 = 14$
<|3|> $x^2 + 14x − 3$
<|/S|>
<|A|>
x^2 + 14x − 3
<|/A|>

===== seed 2  tokens 118  answer '5x^2 − 1x + 9'
Reduce to simplest form $−x^2 − 4x + 6x^2 + 3x + 9$?
<|S|>
<|0|> $−x^2 − 4x + 6x^2 + 3x + 9$
<|1|> $x^2: −1 + 6 = 5$
<|2|> $x: −4 + 3 = −1$
<|3|> $5x^2 − 1x + 9$
<|/S|>
<|A|>
5x^2 − 1x + 9
<|/A|>
```

### 6.1.3 Polynomial Add/Sub

```text
===== seed 1  tokens 145  answer '−3x^2 + 15x + 8'
Work out $(−5x^2 + 8x + 7) + (2x^2 + 7x + 1)$?
<|S|>
<|0|> $(−5x^2 + 8x + 7) + (2x^2 + 7x + 1)$
<|1|> $x^2: −5 + 2 = −3$
<|2|> $x: 8 + 7 = 15$
<|3|> $c: 7 + 1 = 8$
<|4|> $−3x^2 + 15x + 8$
<|/S|>
<|A|>
−3x^2 + 15x + 8
<|/A|>

===== seed 2  tokens 138  answer '6x^2 + 6x + 2'
Evaluate $(2x^2 + 3x − 5) + (4x^2 + 3x + 7)$?
<|S|>
<|0|> $(2x^2 + 3x − 5) + (4x^2 + 3x + 7)$
<|1|> $x^2: 2 + 4 = 6$
<|2|> $x: 3 + 3 = 6$
<|3|> $c: −5 + 7 = 2$
<|4|> $6x^2 + 6x + 2$
<|/S|>
<|A|>
6x^2 + 6x + 2
<|/A|>
```

### 6.2.1 Basic FOIL

```text
  (also registered: ['poly_foil_diversity_a_6_2_1', 'poly_foil_diversity_b_6_2_1'])

===== seed 1  tokens 126  answer 'x^2 + 5x + 6'
Write $(x + 3)(x + 2)$ in standard polynomial form.
<|S|>
<|0|> $(x + 3)(x + 2)$
<|1|> $x × x = x^2$
<|2|> $x × 2 = 2x$
<|3|> $3 × x = 3x$
<|4|> $3 × 2 = 6$
<|5|> $x^2 + 2x + 3x + 6$
<|6|> $x^2 + 5x + 6$
<|/S|>
<|A|>
x^2 + 5x + 6
<|/A|>

===== seed 2  tokens 121  answer 'x^2 + 3x + 2'
Expand $(x + 1)(x + 2)$.
<|S|>
<|0|> $(x + 1)(x + 2)$
<|1|> $x × x = x^2$
<|2|> $x × 2 = 2x$
<|3|> $1 × x = x$
<|4|> $1 × 2 = 2$
<|5|> $x^2 + 2x + 1x + 2$
<|6|> $x^2 + 3x + 2$
<|/S|>
<|A|>
x^2 + 3x + 2
<|/A|>
```

### 6.2.2 FOIL Negatives

```text
  (also registered: ['poly_foil_diversity_a_6_2_2', 'poly_foil_diversity_b_6_2_2'])

===== seed 1  tokens 127  answer 'x^2 + 1x − 6'
Work out $(x + 3)(x − 2)$?
<|S|>
<|0|> $(x + 3)(x − 2)$
<|1|> $x × x = x^2$
<|2|> $x × (−2) = −2x$
<|3|> $3 × x = 3x$
<|4|> $3 × (−2) = −6$
<|5|> $x^2 − 2x + 3x − 6$
<|6|> $x^2 + 1x − 6$
<|/S|>
<|A|>
x^2 + 1x − 6
<|/A|>

===== seed 2  tokens 126  answer 'x^2 + 1x − 2'
Evaluate $(x − 1)(x + 2)$?
<|S|>
<|0|> $(x − 1)(x + 2)$
<|1|> $x × x = x^2$
<|2|> $x × 2 = 2x$
<|3|> $(−1) × x = −x$
<|4|> $(−1) × 2 = −2$
<|5|> $x^2 + 2x − 1x − 2$
<|6|> $x^2 + 1x − 2$
<|/S|>
<|A|>
x^2 + 1x − 2
<|/A|>
```

### 6.2.3 General FOIL

```text
  (also registered: ['poly_foil_diversity_a_6_2_3', 'poly_foil_diversity_b_6_2_3'])

===== seed 1  tokens 150  answer '6x^2 − 20x + 6'
Work out $(3x − 1)(2x − 6)$?
<|S|>
<|0|> $(3x − 1)(2x − 6)$
<|1|> $3x × 2x = 6x^2$
<|2|> $3x × (−6) = −18x$
<|3|> $(−1) × 2x = −2x$
<|4|> $(−1) × (−6) = 6$
<|5|> $6x^2 − 18x − 2x + 6$
<|6|> $6x^2 − 20x + 6$
<|/S|>
<|A|>
6x^2 − 20x + 6
<|/A|>

===== seed 2  tokens 148  answer '4x^2 − 8x − 21'
Evaluate $(2x − 7)(2x + 3)$?
<|S|>
<|0|> $(2x − 7)(2x + 3)$
<|1|> $2x × 2x = 4x^2$
<|2|> $2x × 3 = 6x$
<|3|> $(−7) × 2x = −14x$
<|4|> $(−7) × 3 = −21$
<|5|> $4x^2 + 6x − 14x − 21$
<|6|> $4x^2 − 8x − 21$
<|/S|>
<|A|>
4x^2 − 8x − 21
<|/A|>
```

### 6.2.4 Special Products

```text
  (also registered: ['poly_foil_diversity_a_6_2_4', 'poly_foil_diversity_b_6_2_4'])

===== seed 1  tokens 176  answer '100x^2 + 200x + 100'
Work out $(10x + 10)^2$?
<|S|>
<|0|> $(10x + 10)(10x + 10)$
<|1|> $10x × 10x = 100x^2$
<|2|> $10x × 10 = 100x$
<|3|> $10 × 10x = 100x$
<|4|> $10 × 10 = 100$
<|5|> $100x^2 + 100x + 100x + 100$
<|6|> $100x^2 + 200x + 100$
<|/S|>
<|A|>
100x^2 + 200x + 100
<|/A|>

===== seed 2  tokens 144  answer '4x^2 + 20x + 25'
Evaluate $(2x + 5)^2$?
<|S|>
<|0|> $(2x + 5)(2x + 5)$
<|1|> $2x × 2x = 4x^2$
<|2|> $2x × 5 = 10x$
<|3|> $5 × 2x = 10x$
<|4|> $5 × 5 = 25$
<|5|> $4x^2 + 10x + 10x + 25$
<|6|> $4x^2 + 20x + 25$
<|/S|>
<|A|>
4x^2 + 20x + 25
<|/A|>
```

### 6.2.5 FOIL Large Coefficients

```text
  (also registered: ['poly_foil_diversity_a_6_2_5', 'poly_foil_diversity_b_6_2_5'])

===== seed 1  tokens 172  answer '81x^2 + 81x − 486'
Work out $(9x + 27)(9x − 18)$?
<|S|>
<|0|> $(9x + 27)(9x − 18)$
<|1|> $9x × 9x = 81x^2$
<|2|> $9x × (−18) = −162x$
<|3|> $27 × 9x = 243x$
<|4|> $27 × (−18) = −486$
<|5|> $81x^2 − 162x + 243x − 486$
<|6|> $81x^2 + 81x − 486$
<|/S|>
<|A|>
81x^2 + 81x − 486
<|/A|>

===== seed 2  tokens 179  answer '−30x^2 − 421x − 952'
Evaluate $(−6x − 17)(5x + 56)$?
<|S|>
<|0|> $(−6x − 17)(5x + 56)$
<|1|> $−6x × 5x = −30x^2$
<|2|> $−6x × 56 = −336x$
<|3|> $(−17) × 5x = −85x$
<|4|> $(−17) × 56 = −952$
<|5|> $−30x^2 − 336x − 85x − 952$
<|6|> $−30x^2 − 421x − 952$
<|/S|>
<|A|>
−30x^2 − 421x − 952
<|/A|>
```

### 6.3.1 GCF Factoring

```text
  (also registered: ['poly_factor_diversity_a_6_3_1', 'poly_factor_diversity_b_6_3_1'])

===== seed 1  tokens 85  answer '4x^2(5x + 7)'
Decompose $20x^3 + 28x^2$?
<|S|>
<|0|> $20x^3 + 28x^2$
<|1|> $\gcd(20, 28) = 4$
<|2|> $4x^2(5x + 7)$
<|/S|>
<|A|>
4x^2(5x + 7)
<|/A|>

===== seed 2  tokens 65  answer '2(3x + 5)'
Factor fully $6x + 10$?
<|S|>
<|0|> $6x + 10$
<|1|> $\gcd(6, 10) = 2$
<|2|> $2(3x + 5)$
<|/S|>
<|A|>
2(3x + 5)
<|/A|>
```

### 6.3.2 Trinomial Factoring Positive

```text
  (also registered: ['poly_factor_diversity_a_6_3_2', 'poly_factor_diversity_b_6_3_2'])

===== seed 1  tokens 98  answer '(x + 2)(x + 3)'
Find the polynomial factorization of $x^2 + 5x + 6$.
<|S|>
<|0|> $x^2 + 5x + 6$
<|1|> $p × q = 6$
<|2|> $p + q = 5$
<|3|> $p = 2, q = 3$
<|4|> $(x + 2)(x + 3)$
<|/S|>
<|A|>
(x + 2)(x + 3)
<|/A|>

===== seed 2  tokens 93  answer '(x + 1)(x + 2)'
Factor $x^2 + 3x + 2$.
<|S|>
<|0|> $x^2 + 3x + 2$
<|1|> $p × q = 2$
<|2|> $p + q = 3$
<|3|> $p = 1, q = 2$
<|4|> $(x + 1)(x + 2)$
<|/S|>
<|A|>
(x + 1)(x + 2)
<|/A|>
```

### 6.3.3 Trinomial Factoring Mixed

```text
  (also registered: ['poly_factor_diversity_a_6_3_3', 'poly_factor_diversity_b_6_3_3'])

===== seed 1  tokens 89  answer '(x − 2)(x + 3)'
Factor $x^2 + x − 6$.
<|S|>
<|0|> $x^2 + x − 6$
<|1|> $p × q = −6$
<|2|> $p + q = 1$
<|3|> $p = −2, q = 3$
<|4|> $(x − 2)(x + 3)$
<|/S|>
<|A|>
(x − 2)(x + 3)
<|/A|>

===== seed 2  tokens 94  answer '(x − 1)(x + 2)'
Find the polynomial factorization of $x^2 + x − 2$.
<|S|>
<|0|> $x^2 + x − 2$
<|1|> $p × q = −2$
<|2|> $p + q = 1$
<|3|> $p = −1, q = 2$
<|4|> $(x − 1)(x + 2)$
<|/S|>
<|A|>
(x − 1)(x + 2)
<|/A|>
```

### 6.3.4 Leading Coefficient Factoring

```text
  (also registered: ['poly_factor_diversity_a_6_3_4', 'poly_factor_diversity_b_6_3_4'])

===== seed 1  tokens 136  answer '(x − 8)(x + 7)'
Rewrite $x^2 − 1x − 56$ as a product.
<|S|>
<|0|> $x^2 − 1x − 56$
<|1|> $a × c = 1 × −56 = −56$
<|2|> $p × q = −56, p + q = −1$
<|3|> $p = 7, q = −8$
<|4|> $x^2 + 7x − 8x − 56$
<|5|> $(x − 8)(x + 7)$
<|/S|>
<|A|>
(x − 8)(x + 7)
<|/A|>

===== seed 2  tokens 141  answer '(x − 2)(2x − 5)'
Rewrite $2x^2 − 9x + 10$ as a product.
<|S|>
<|0|> $2x^2 − 9x + 10$
<|1|> $a × c = 2 × 10 = 20$
<|2|> $p × q = 20, p + q = −9$
<|3|> $p = −4, q = −5$
<|4|> $2x^2 − 4x − 5x + 10$
<|5|> $(x − 2)(2x − 5)$
<|/S|>
<|A|>
(x − 2)(2x − 5)
<|/A|>
```

### 6.3.5 Special Factoring

```text
  (also registered: ['poly_factor_diversity_a_6_3_5', 'poly_factor_diversity_b_6_3_5'])

===== seed 1  tokens 109  answer '(2x + 29)^2'
Factor $4x^2 + 116x + 841$.
<|S|>
<|0|> $4x^2 + 116x + 841$
<|1|> $4x^2 = (2x)^2, 841 = 29^2$
<|2|> $2 × 2 × 29 = 116$
<|3|> $(2x + 29)^2$
<|/S|>
<|A|>
(2x + 29)^2
<|/A|>

===== seed 2  tokens 73  answer '(x + 29)(x − 29)'
Factor $x^2 − 841$.
<|S|>
<|0|> $x^2 − 841$
<|1|> $(x)^2 − 29^2$
<|2|> $(x + 29)(x − 29)$
<|/S|>
<|A|>
(x + 29)(x − 29)
<|/A|>
```

### 6.3.6 Sum/Difference of Cubes

```text
  (also registered: ['poly_factor_diversity_a_6_3_6', 'poly_factor_diversity_b_6_3_6'])

===== seed 1  tokens 96  answer '(5x + 3)(25x^2 − 15x + 9)'
Split $125x^3 + 27$ into factors.
<|S|>
<|0|> $125x^3 + 27$
<|1|> $(5x)^3 + 3^3$
<|2|> $(5x + 3)(25x^2 − 15x + 9)$
<|/S|>
<|A|>
(5x + 3)(25x^2 − 15x + 9)
<|/A|>

===== seed 2  tokens 89  answer '(20 + x)(400 − 20x + x^2)'
Split $8,000 + x^3$ into factors.
<|S|>
<|0|> $8,000 + x^3$
<|1|> $20^3 + x^3$
<|2|> $(20 + x)(400 − 20x + x^2)$
<|/S|>
<|A|>
(20 + x)(400 − 20x + x^2)
<|/A|>
```

### 6.6.1 Systems Substitution

```text
===== seed 1  tokens 163  answer 'x = 3, y = −2'
Find $(x,y)$ satisfying $y = 4x − 14$ and $4x + 4y = 4$.
<|S|>
<|0|> $y = 4x − 14$
<|1|> $4x + 4y = 4$
<|2|> $4x + 4(4x − 14) = 4$
<|3|> $4x + 16x − 56 = 4$
<|4|> $20x + −56 = 4$
<|5|> $20x = 60$
<|6|> $x = 3$
<|7|> $y = 4 × 3 + −14 = −2$
<|/S|>
<|A|>
x = 3, y = −2
<|/A|>

===== seed 2  tokens 163  answer 'x = −1, y = 6'
Solve the system $y = −3x + 3$, $2x + 5y = 28$.
<|S|>
<|0|> $y = −3x + 3$
<|1|> $2x + 5y = 28$
<|2|> $2x + 5(−3x + 3) = 28$
<|3|> $2x + −15x + 15 = 28$
<|4|> $−13x + 15 = 28$
<|5|> $−13x = 13$
<|6|> $x = −1$
<|7|> $y = −3 × −1 + 3 = 6$
<|/S|>
<|A|>
x = −1, y = 6
<|/A|>
```

### 6.6.2 Systems Elimination

```text
===== seed 1  tokens 139  answer 'x = 3, y = −2'
Determine the solution pair for $4x + 4y = 4$, $4x − 4y = 20$.
<|S|>
<|0|> $4x + 4y = 4$
<|1|> $4x − 4y = 20$
<|2|> $+ → 8x = 24$
<|3|> $x = 24 ÷ 8$
<|4|> $x = 3$
<|5|> $4(3) + 4y = 4$
<|6|> $4y = −8$
<|7|> $y = −2$
<|/S|>
<|A|>
x = 3, y = −2
<|/A|>

===== seed 2  tokens 145  answer 'x = −1, y = 6'
Find $(x,y)$ satisfying $3x + 3y = 15$ and $5x − 3y = −23$.
<|S|>
<|0|> $3x + 3y = 15$
<|1|> $5x − 3y = −23$
<|2|> $+ → 8x = −8$
<|3|> $x = −8 ÷ 8$
<|4|> $x = −1$
<|5|> $3(−1) + 3y = 15$
<|6|> $3y = 18$
<|7|> $y = 6$
<|/S|>
<|A|>
x = −1, y = 6
<|/A|>
```

### 6.6.3 Systems General

```text
===== seed 1  tokens 170  answer 'x = −2, y = 8'
Solve $4x + 4y = 24$ and $2x + 1y = 4$, eliminating $y$ first.
<|S|>
<|0|> $4x + 4y = 24$
<|1|> $2x + 1y = 4$
<|2|> $×1 → 4x + 4y = 24$
<|3|> $×4 → 8x + 4y = 16$
<|4|> $− → −4x = 8$
<|5|> $x = 8 ÷ −4$
<|6|> $x = −2$
<|7|> $4(−2) + 4y = 24$
<|8|> $y = 8$
<|/S|>
<|A|>
x = −2, y = 8
<|/A|>

===== seed 2  tokens 171  answer 'x = −2, y = 3'
Solve the system $3x + 3y = 3$, $5x + 2y = −4$ by eliminating $x$.
<|S|>
<|0|> $3x + 3y = 3$
<|1|> $5x + 2y = −4$
<|2|> $×5 → 15x + 15y = 15$
<|3|> $×3 → 15x + 6y = −12$
<|4|> $− → 9y = 27$
<|5|> $y = 27 ÷ 9$
<|6|> $y = 3$
<|7|> $3x + 3(3) = 3$
<|8|> $x = −2$
<|/S|>
<|A|>
x = −2, y = 3
<|/A|>
```

### The diversity generators (6.2.x, 6.3.1-6.3.6)

Seed 1 of generators 1 and 2 of 6.2.1 and 6.3.1, from `sample_stage.py`. The other substages differ in the coefficient and constant ranges (`_FOIL_RANGES`, `_FACTOR_RANGES`, `polynomials.py:1039`, `:1054`). The question is the unspun template: it names the lane and writes the expression with ASCII `-`.

```text
===== seed 1  generator 1 poly_foil_diversity_a_6_2_1  lane minus_unit_coefficient  tokens 131  answer '−x^2 + 15x − 50'
Expand the minus-unit-coefficient product $(-x + 10)(x - 5)$
<|S|>
<|0|> $(−x + 10)(x − 5)$
<|1|> $ac=−1\cdot1=−1$
<|2|> $ad+bc=−1\cdot−5+10\cdot1=15$
<|3|> $bd=10\cdot−5=−50$
<|4|> $= −x^2 + 15x − 50$
<|/S|>
<|A|>
−x^2 + 15x − 50
<|/A|>

===== seed 1  generator 2 poly_foil_diversity_b_6_2_1  lane repeated_factor  tokens 119  answer 'x^2 − 10x + 25'
Expand the repeated-factor product $(x - 5)(x - 5)$
<|S|>
<|0|> $(x − 5)(x − 5)$
<|1|> $ac=1\cdot1=1$
<|2|> $ad+bc=1\cdot−5+−5\cdot1=−10$
<|3|> $bd=−5\cdot−5=25$
<|4|> $= x^2 − 10x + 25$
<|/S|>
<|A|>
x^2 − 10x + 25
<|/A|>

===== seed 1  generator 1 poly_factor_diversity_a_6_3_1  lane minus_one_root  tokens 93  answer '(x + 1)(x + 19)'
Factor the minus-one-root polynomial $x^2 + 20x + 19$
<|S|>
<|0|> $ac=1,\ bd=19$
<|1|> $ad+bc=1\cdot19+1\cdot1=20$
<|2|> $= (x + 1)(x + 19)$
<|/S|>
<|A|>
(x + 1)(x + 19)
<|/A|>

===== seed 1  generator 2 poly_factor_diversity_b_6_3_1  lane opposite_boundary_roots  tokens 96  answer '(x − 99)(x + 99)'
Factor the opposite-boundary-roots polynomial $x^2 - 9801$
<|S|>
<|0|> $ac=1,\ bd=−9801$
<|1|> $ad+bc=1\cdot99+−99\cdot1=0$
<|2|> $= (x − 99)(x + 99)$
<|/S|>
<|A|>
(x − 99)(x + 99)
<|/A|>
```

## 4. Instance and IR

```text
6.1.x   p := sum of monomials (as written)           query := p              type expr
6.2.x   p := (a·x + b)(c·x + d) | (a·x ± b)^2         query := expand(p)      type expr
6.3.x   p := polynomial in x                           query := factor(p)      type expr
6.2.x diversity   p := (a·x + b)(c·x + d), a, c ∈ ℤ ∪ {1/q}, b, d ∈ ℚ    query := expand(p)   type expr
6.3.x diversity   p := a·x^2 + b·x + c, a, b ∈ ℚ, c ∈ ℤ                     query := factor(p)   type expr
6.6.x   E1, E2 := linear equations in x, y             query := solution (x, y) type set
```

## 5. Tool records

Each program writes the question's polynomial in the question's order, with
the question's operators as `@k` slots, and prints it (6.1.x) or its
`sympy.factor` (6.3.x). The question writes a
coefficient ±1 as `x` or `−x` and drops a zero term, so a block lists one
template per written shape (`====`), selected by its own `bind:` line. The
system programs state both equations with `sympy.Eq` and print the
`sympy.linsolve` set; the guess `x = 3, y = −2` reads as `{(3, -2)}`.

The diversity lanes of a substage share one block, after the substage's own
records (§9 U-3). A coefficient or constant `p/q` of the question is
`sympy.Rational(p, q)` (§9 U-4).

6.2.x are op lanes (Spec 03 T-504, STYLE §8.5): one block per substage,
`op: expand(m1)`, serves the substage's own lane and its 8 diversity lanes.
The op compiler reads the product the question writes and writes the program
itself, so these blocks hold no template, no `bind:` line and no `type:`
(the op's comparator type is `expr`). Since Spec 03 T-602 (W-56) every other
substage of this file is an op lane too (6.1.x `evaluate` or `expand`, 6.3.x
`factor`, 6.6.x `linsolve`), so the file is headed `Op lanes: migrated`.

### 6.1.1 Combine Like Terms Linear

Largest admitted record of seeds 1-400: seed 157, 81 tokens.

Records: seeds 1, 157 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.1.1
lane: combine_linear
tool: python
type: expr
op: evaluate(m1)
```

```record
stage: 6.1.1
lane: combine_linear
seed: 1
source: sampler
tool: python
kind: value
tokens: 60
---
Express more simply $−2x + 8x + 7$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(-2 * x + 8 * x + 7)
<|/tool|>
<|A|>6x + 7<|/A|><|endoftext|>
```

```record
stage: 6.1.1
lane: combine_linear
seed: 157
source: sampler
tool: python
kind: value
tokens: 81
---
Express in simplest form $−8x − 1x − 6x − 3x + 3$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(-8 * x - 1 * x - 6 * x - 3 * x + 3)
<|/tool|>
<|A|>−18x + 3<|/A|><|endoftext|>
```

### 6.1.2 Combine Like Terms Quadratic

Largest admitted record of seeds 1-400: seed 58, 97 tokens.

Records: seeds 1, 58 and 340 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 58: the largest admitted op-lane record (T-602)).

```lane
stage: 6.1.2
lane: combine_quad
tool: python
type: expr
op: evaluate(m1)
```

```record
stage: 6.1.2
lane: combine_quad
seed: 1
source: sampler
tool: python
kind: value
tokens: 93
---
Express more simply $3x^2 + 7x − 2x^2 + 7x − 3$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(3 * x ** 2 + 7 * x - 2 * x ** 2 + 7 * x - 3)
<|/tool|>
<|A|>x^2 + 14x − 3<|/A|><|endoftext|>
```

```record
stage: 6.1.2
lane: combine_quad
seed: 340
source: sampler
tool: python
kind: value
tokens: 95
---
Put in simplest form $7x^2 − 8x + 9x^2 − 4x + 3$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(7 * x ** 2 - 8 * x + 9 * x ** 2 - 4 * x + 3)
<|/tool|>
<|A|>16x^2 − 12x + 3<|/A|><|endoftext|>
```

```record
stage: 6.1.2
lane: combine_quad
seed: 58
source: sampler
tool: python
kind: value
tokens: 97
---
Express in simplest form $−4x^2 + 7x − 4x^2 + 4x + 4$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(-4 * x ** 2 + 7 * x - 4 * x ** 2 + 4 * x + 4)
<|/tool|>
<|A|>−8x^2 + 11x + 4<|/A|><|endoftext|>
```

### 6.1.3 Polynomial Add/Sub

Largest admitted record of seeds 1-400: seed 101, 141 tokens.

Records: seeds 1, 101 and 160 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 101: the largest admitted op-lane record (T-602)).

```lane
stage: 6.1.3
lane: poly_addsub
tool: python
type: expr
op: evaluate(m1)
```

```record
stage: 6.1.3
lane: poly_addsub
seed: 1
source: sampler
tool: python
kind: value
tokens: 101
---
Work out $(−5x^2 + 8x + 7) + (2x^2 + 7x + 1)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(-5 * x ** 2 + 8 * x + 7 + (2 * x ** 2 + 7 * x + 1))
<|/tool|>
<|A|>−3x^2 + 15x + 8<|/A|><|endoftext|>
```

```record
stage: 6.1.3
lane: poly_addsub
seed: 160
source: sampler
tool: python
kind: value
tokens: 139
---
Find the value of $(−7x^3 + 6x^2 + 9x + 4) + (−8x^3 − 2x^2 − 4x + 7)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(-7 * x ** 3 + 6 * x ** 2 + 9 * x + 4 + (-8 * x ** 3 - 2 * x ** 2 - 4 * x + 7))
<|/tool|>
<|A|>−15x^3 + 4x^2 + 5x + 11<|/A|><|endoftext|>
```

```record
stage: 6.1.3
lane: poly_addsub
seed: 101
source: sampler
tool: python
kind: value
tokens: 141
---
What is the value of $(−8x^3 − 9x^2 + 4x + 8) + (−4x^3 − 8x^2 − 4x + 8)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(-8 * x ** 3 - 9 * x ** 2 + 4 * x + 8 + (-4 * x ** 3 - 8 * x ** 2 - 4 * x + 8))
<|/tool|>
<|A|>−12x^3 − 17x^2 − 0x + 16<|/A|><|endoftext|>
```

### 6.2.1 Basic FOIL

Largest admitted record of seeds 1-400: seed 205, 138 tokens.

Records: seeds 1, 160 (the first admitted seed of `foil_basic`, and its largest). The block's largest admitted record is one of the diversity records below.

One op lane serves every lane of 6.2.1: `foil_basic` and the 8 diversity lanes below (Spec 03 §3.4, STYLE §8.5). The op compiler reads the product the question writes (`m1`) and prints its `sympy.expand`.

```lane
stage: 6.2.1
lane: foil_basic boundary_coefficients cancelling_middle decimal_constants fraction_constants minus_unit_coefficient repeated_factor unit_coefficient zero_constant
tool: python
op: expand(m1)
```

```record
stage: 6.2.1
lane: foil_basic
seed: 1
source: sampler
tool: python
kind: value
tokens: 70
---
Write $(x + 3)(x + 2)$ in standard polynomial form.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x + 3) * (x + 2)))
<|/tool|>
<|A|>x^2 + 5x + 6<|/A|><|endoftext|>
```

```record
stage: 6.2.1
lane: foil_basic
seed: 160
source: sampler
tool: python
kind: value
tokens: 72
---
Write $(x + 2)(x + 9)$ in standard polynomial form.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x + 2) * (x + 9)))
<|/tool|>
<|A|>x^2 + 11x + 18<|/A|><|endoftext|>
```

### 6.2.1 Basic FOIL: the diversity generators

`poly_foil_diversity_a_6_2_1` draws `cancelling_middle`, `decimal_constants`, `minus_unit_coefficient`, `zero_constant`; `poly_foil_diversity_b_6_2_1` draws `boundary_coefficients`, `fraction_constants`, `repeated_factor`, `unit_coefficient` (`_Stage6FoilDiversityGenerator`, `polynomials.py:1084`). The question names the lane and writes the product of two linear factors; the op lane of 6.2.1 (the block above) serves these 8 lanes: `expand(m1)` compiles any written product, so there is no template per written shape (§9 U-3).

Records: seeds 1, 2, 5, 9, 205 (the first admitted seed of each lane, and the largest).

```record
stage: 6.2.1
lane: minus_unit_coefficient
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Expand the minus-unit-coefficient product $(-x + 10)(x - 5)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((-x + 10) * (x - 5)))
<|/tool|>
<|A|>−x^2 + 15x − 50<|/A|><|endoftext|>
```

```record
stage: 6.2.1
lane: repeated_factor
seed: 1
source: sampler
tool: python
kind: value
tokens: 73
---
Expand the repeated-factor product $(x - 5)(x - 5)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 5) * (x - 5)))
<|/tool|>
<|A|>x^2 − 10x + 25<|/A|><|endoftext|>
```

```record
stage: 6.2.1
lane: unit_coefficient
seed: 2
source: sampler
tool: python
kind: value
tokens: 79
---
Expand the unit-coefficient product $(x - 2)(2x + 12)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 2) * (2 * x + 12)))
<|/tool|>
<|A|>2x^2 + 8x − 24<|/A|><|endoftext|>
```

```record
stage: 6.2.1
lane: zero_constant
seed: 2
source: sampler
tool: python
kind: value
tokens: 61
---
Expand the zero-constant product $(x)(x + 6)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand(x * (x + 6)))
<|/tool|>
<|A|>x^2 + 6x<|/A|><|endoftext|>
```

```record
stage: 6.2.1
lane: cancelling_middle
seed: 5
source: sampler
tool: python
kind: value
tokens: 76
---
Expand the cancelling-middle product $(x - 48)(x + 48)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 48) * (x + 48)))
<|/tool|>
<|A|>x^2 − 2304<|/A|><|endoftext|>
```

```record
stage: 6.2.1
lane: fraction_constants
seed: 5
source: sampler
tool: python
kind: value
tokens: 97
---
Expand the fraction-constants product $(x + 1/4)(x + 2/3)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x + sympy.Rational(1, 4)) * (x + sympy.Rational(2, 3))))
<|/tool|>
<|A|>x^2 + 11/12x + 1/6<|/A|><|endoftext|>
```

```record
stage: 6.2.1
lane: boundary_coefficients
seed: 9
source: sampler
tool: python
kind: value
tokens: 91
---
Expand the boundary-coefficients product $(2x - 100)(2x + 101)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((2 * x - 100) * (2 * x + 101)))
<|/tool|>
<|A|>4x^2 + 2x − 10100<|/A|><|endoftext|>
```

```record
stage: 6.2.1
lane: decimal_constants
seed: 9
source: sampler
tool: python
kind: value
tokens: 125
---
Expand the decimal-constants product $(1/5x - 7/2)(5x + 111/10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 5) * x - sympy.Rational(7, 2)) * (5 * x + sympy.Rational(111, 10))))
<|/tool|>
<|A|>x^2 − 382/25x − 777/20<|/A|><|endoftext|>
```

```record
stage: 6.2.1
lane: decimal_constants
seed: 205
source: sampler
tool: python
kind: value
tokens: 138
---
Expand the decimal-constants product $(1/10x - 93/10)(10x - 109/10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 10) * x - sympy.Rational(93, 10)) * (10 * x - sympy.Rational(109, 10))))
<|/tool|>
<|A|>x^2 − 9409/100x + 10137/100<|/A|><|endoftext|>
```

### 6.2.2 FOIL Negatives

Largest admitted record of seeds 1-400: seed 205, 138 tokens.

Records: seeds 1, 340 (the first admitted seed of `foil_neg`, and its largest). The block's largest admitted record is one of the diversity records below.

One op lane serves every lane of 6.2.2: `foil_neg` and the 8 diversity lanes below (Spec 03 §3.4, STYLE §8.5). The op compiler reads the product the question writes (`m1`) and prints its `sympy.expand`.

```lane
stage: 6.2.2
lane: foil_neg boundary_coefficients cancelling_middle decimal_constants fraction_constants minus_unit_coefficient repeated_factor unit_coefficient zero_constant
tool: python
op: expand(m1)
```

```record
stage: 6.2.2
lane: foil_neg
seed: 1
source: sampler
tool: python
kind: value
tokens: 67
---
Work out $(x + 3)(x − 2)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x + 3) * (x - 2)))
<|/tool|>
<|A|>x^2 + 1x − 6<|/A|><|endoftext|>
```

```record
stage: 6.2.2
lane: foil_neg
seed: 340
source: sampler
tool: python
kind: value
tokens: 70
---
Determine the value of $(x − 7)(x − 2)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 7) * (x - 2)))
<|/tool|>
<|A|>x^2 − 9x + 14<|/A|><|endoftext|>
```

### 6.2.2 FOIL Negatives: the diversity generators

`poly_foil_diversity_a_6_2_2` draws `cancelling_middle`, `decimal_constants`, `minus_unit_coefficient`, `zero_constant`; `poly_foil_diversity_b_6_2_2` draws `boundary_coefficients`, `fraction_constants`, `repeated_factor`, `unit_coefficient` (`_Stage6FoilDiversityGenerator`, `polynomials.py:1084`). The question names the lane and writes the product of two linear factors; the op lane of 6.2.2 (the block above) serves these 8 lanes: `expand(m1)` compiles any written product, so there is no template per written shape (§9 U-3).

Records: seeds 1, 2, 5, 9, 205 (the first admitted seed of each lane, and the largest).

```record
stage: 6.2.2
lane: minus_unit_coefficient
seed: 1
source: sampler
tool: python
kind: value
tokens: 81
---
Expand the minus-unit-coefficient product $(-x + 19)(x - 9)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((-x + 19) * (x - 9)))
<|/tool|>
<|A|>−x^2 + 28x − 171<|/A|><|endoftext|>
```

```record
stage: 6.2.2
lane: repeated_factor
seed: 1
source: sampler
tool: python
kind: value
tokens: 79
---
Expand the repeated-factor product $(3x - 3)(3x - 3)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((3 * x - 3) * (3 * x - 3)))
<|/tool|>
<|A|>9x^2 − 18x + 9<|/A|><|endoftext|>
```

```record
stage: 6.2.2
lane: unit_coefficient
seed: 2
source: sampler
tool: python
kind: value
tokens: 80
---
Expand the unit-coefficient product $(x - 3)(2x - 10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 3) * (2 * x - 10)))
<|/tool|>
<|A|>2x^2 − 16x + 30<|/A|><|endoftext|>
```

```record
stage: 6.2.2
lane: zero_constant
seed: 2
source: sampler
tool: python
kind: value
tokens: 64
---
Expand the zero-constant product $(x)(x + 12)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand(x * (x + 12)))
<|/tool|>
<|A|>x^2 + 12x<|/A|><|endoftext|>
```

```record
stage: 6.2.2
lane: cancelling_middle
seed: 5
source: sampler
tool: python
kind: value
tokens: 76
---
Expand the cancelling-middle product $(x + 46)(x - 46)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x + 46) * (x - 46)))
<|/tool|>
<|A|>x^2 − 2116<|/A|><|endoftext|>
```

```record
stage: 6.2.2
lane: fraction_constants
seed: 5
source: sampler
tool: python
kind: value
tokens: 97
---
Expand the fraction-constants product $(x + 1/4)(x + 2/3)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x + sympy.Rational(1, 4)) * (x + sympy.Rational(2, 3))))
<|/tool|>
<|A|>x^2 + 11/12x + 1/6<|/A|><|endoftext|>
```

```record
stage: 6.2.2
lane: boundary_coefficients
seed: 9
source: sampler
tool: python
kind: value
tokens: 91
---
Expand the boundary-coefficients product $(2x - 100)(2x + 101)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((2 * x - 100) * (2 * x + 101)))
<|/tool|>
<|A|>4x^2 + 2x − 10100<|/A|><|endoftext|>
```

```record
stage: 6.2.2
lane: decimal_constants
seed: 9
source: sampler
tool: python
kind: value
tokens: 125
---
Expand the decimal-constants product $(1/5x - 7/2)(5x + 111/10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 5) * x - sympy.Rational(7, 2)) * (5 * x + sympy.Rational(111, 10))))
<|/tool|>
<|A|>x^2 − 382/25x − 777/20<|/A|><|endoftext|>
```

```record
stage: 6.2.2
lane: decimal_constants
seed: 205
source: sampler
tool: python
kind: value
tokens: 138
---
Expand the decimal-constants product $(1/10x - 93/10)(10x - 109/10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 10) * x - sympy.Rational(93, 10)) * (10 * x - sympy.Rational(109, 10))))
<|/tool|>
<|A|>x^2 − 9409/100x + 10137/100<|/A|><|endoftext|>
```

### 6.2.3 General FOIL

Largest admitted record of seeds 1-400: seed 205, 138 tokens.

Records: seeds 1, 340 (the first admitted seed of `foil_general`, and its largest). The block's largest admitted record is one of the diversity records below.

One op lane serves every lane of 6.2.3: `foil_general` and the 8 diversity lanes below (Spec 03 §3.4, STYLE §8.5). The op compiler reads the product the question writes (`m1`) and prints its `sympy.expand`.

```lane
stage: 6.2.3
lane: foil_general boundary_coefficients cancelling_middle decimal_constants fraction_constants minus_unit_coefficient repeated_factor unit_coefficient zero_constant
tool: python
op: expand(m1)
```

```record
stage: 6.2.3
lane: foil_general
seed: 1
source: sampler
tool: python
kind: value
tokens: 75
---
Work out $(3x − 1)(2x − 6)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((3 * x - 1) * (2 * x - 6)))
<|/tool|>
<|A|>6x^2 − 20x + 6<|/A|><|endoftext|>
```

```record
stage: 6.2.3
lane: foil_general
seed: 340
source: sampler
tool: python
kind: value
tokens: 79
---
Determine the value of $(5x + 8)(2x + 9)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((5 * x + 8) * (2 * x + 9)))
<|/tool|>
<|A|>10x^2 + 61x + 72<|/A|><|endoftext|>
```

### 6.2.3 General FOIL: the diversity generators

`poly_foil_diversity_a_6_2_3` draws `cancelling_middle`, `decimal_constants`, `minus_unit_coefficient`, `zero_constant`; `poly_foil_diversity_b_6_2_3` draws `boundary_coefficients`, `fraction_constants`, `repeated_factor`, `unit_coefficient` (`_Stage6FoilDiversityGenerator`, `polynomials.py:1084`). The question names the lane and writes the product of two linear factors; the op lane of 6.2.3 (the block above) serves these 8 lanes: `expand(m1)` compiles any written product, so there is no template per written shape (§9 U-3).

Records: seeds 1, 2, 5, 9, 205 (the first admitted seed of each lane, and the largest).

```record
stage: 6.2.3
lane: minus_unit_coefficient
seed: 1
source: sampler
tool: python
kind: value
tokens: 84
---
Expand the minus-unit-coefficient product $(-x + 10)(2x - 5)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((-x + 10) * (2 * x - 5)))
<|/tool|>
<|A|>−2x^2 + 25x − 50<|/A|><|endoftext|>
```

```record
stage: 6.2.3
lane: repeated_factor
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Expand the repeated-factor product $(2x - 5)(2x - 5)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((2 * x - 5) * (2 * x - 5)))
<|/tool|>
<|A|>4x^2 − 20x + 25<|/A|><|endoftext|>
```

```record
stage: 6.2.3
lane: unit_coefficient
seed: 2
source: sampler
tool: python
kind: value
tokens: 79
---
Expand the unit-coefficient product $(x - 2)(4x + 12)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 2) * (4 * x + 12)))
<|/tool|>
<|A|>4x^2 + 4x − 24<|/A|><|endoftext|>
```

```record
stage: 6.2.3
lane: zero_constant
seed: 2
source: sampler
tool: python
kind: value
tokens: 69
---
Expand the zero-constant product $(2x)(2x + 6)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand(2 * x * (2 * x + 6)))
<|/tool|>
<|A|>4x^2 + 12x<|/A|><|endoftext|>
```

```record
stage: 6.2.3
lane: cancelling_middle
seed: 5
source: sampler
tool: python
kind: value
tokens: 76
---
Expand the cancelling-middle product $(x - 48)(x + 48)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 48) * (x + 48)))
<|/tool|>
<|A|>x^2 − 2304<|/A|><|endoftext|>
```

```record
stage: 6.2.3
lane: fraction_constants
seed: 5
source: sampler
tool: python
kind: value
tokens: 97
---
Expand the fraction-constants product $(x + 1/4)(x + 2/3)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x + sympy.Rational(1, 4)) * (x + sympy.Rational(2, 3))))
<|/tool|>
<|A|>x^2 + 11/12x + 1/6<|/A|><|endoftext|>
```

```record
stage: 6.2.3
lane: boundary_coefficients
seed: 9
source: sampler
tool: python
kind: value
tokens: 91
---
Expand the boundary-coefficients product $(3x - 100)(3x + 101)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((3 * x - 100) * (3 * x + 101)))
<|/tool|>
<|A|>9x^2 + 3x − 10100<|/A|><|endoftext|>
```

```record
stage: 6.2.3
lane: decimal_constants
seed: 9
source: sampler
tool: python
kind: value
tokens: 125
---
Expand the decimal-constants product $(1/5x - 7/2)(5x + 111/10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 5) * x - sympy.Rational(7, 2)) * (5 * x + sympy.Rational(111, 10))))
<|/tool|>
<|A|>x^2 − 382/25x − 777/20<|/A|><|endoftext|>
```

```record
stage: 6.2.3
lane: decimal_constants
seed: 205
source: sampler
tool: python
kind: value
tokens: 138
---
Expand the decimal-constants product $(1/10x - 93/10)(10x - 109/10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 10) * x - sympy.Rational(93, 10)) * (10 * x - sympy.Rational(109, 10))))
<|/tool|>
<|A|>x^2 − 9409/100x + 10137/100<|/A|><|endoftext|>
```

### 6.2.4 Special Products

Largest admitted record of seeds 1-400: seed 205, 138 tokens.

Records: seeds 1, 93 (the first admitted seed of `foil_special`, and its largest). The block's largest admitted record is one of the diversity records below.

One op lane serves every lane of 6.2.4: `foil_special` and the 8 diversity lanes below (Spec 03 §3.4, STYLE §8.5). The op compiler reads the product the question writes (`m1`) and prints its `sympy.expand`. A square is a power of a sum, so `expand` has two emitters for it, `sympy.expand` and `sympy.expand_multinomial`, and the draw key picks one (STYLE §8.5, §8.4.3); a product of two factors has one.

```lane
stage: 6.2.4
lane: foil_special boundary_coefficients cancelling_middle decimal_constants fraction_constants minus_unit_coefficient repeated_factor unit_coefficient zero_constant
tool: python
op: expand(m1)
```

```record
stage: 6.2.4
lane: foil_special
seed: 1
source: sampler
tool: python
kind: value
tokens: 79
---
Work out $(10x + 10)^2$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand_multinomial((10 * x + 10) ** 2))
<|/tool|>
<|A|>100x^2 + 200x + 100<|/A|><|endoftext|>
```

```record
stage: 6.2.4
lane: foil_special
seed: 93
source: sampler
tool: python
kind: value
tokens: 87
---
What is the value of $(10x + 33)(10x − 33)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((10 * x + 33) * (10 * x - 33)))
<|/tool|>
<|A|>100x^2 − 1,089<|/A|><|endoftext|>
```

### 6.2.4 Special Products: the diversity generators

`poly_foil_diversity_a_6_2_4` draws `cancelling_middle`, `decimal_constants`, `minus_unit_coefficient`, `zero_constant`; `poly_foil_diversity_b_6_2_4` draws `boundary_coefficients`, `fraction_constants`, `repeated_factor`, `unit_coefficient` (`_Stage6FoilDiversityGenerator`, `polynomials.py:1084`). The question names the lane and writes the product of two linear factors; the op lane of 6.2.4 (the block above) serves these 8 lanes: `expand(m1)` compiles any written product, so there is no template per written shape (§9 U-3).

Records: seeds 1, 2, 5, 9, 205 (the first admitted seed of each lane, and the largest).

```record
stage: 6.2.4
lane: minus_unit_coefficient
seed: 1
source: sampler
tool: python
kind: value
tokens: 81
---
Expand the minus-unit-coefficient product $(-x + 19)(x - 9)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((-x + 19) * (x - 9)))
<|/tool|>
<|A|>−x^2 + 28x − 171<|/A|><|endoftext|>
```

```record
stage: 6.2.4
lane: repeated_factor
seed: 1
source: sampler
tool: python
kind: value
tokens: 87
---
Expand the repeated-factor product $(5x - 25)(5x - 25)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((5 * x - 25) * (5 * x - 25)))
<|/tool|>
<|A|>25x^2 − 250x + 625<|/A|><|endoftext|>
```

```record
stage: 6.2.4
lane: unit_coefficient
seed: 2
source: sampler
tool: python
kind: value
tokens: 80
---
Expand the unit-coefficient product $(x - 3)(3x + 24)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 3) * (3 * x + 24)))
<|/tool|>
<|A|>3x^2 + 15x − 72<|/A|><|endoftext|>
```

```record
stage: 6.2.4
lane: zero_constant
seed: 2
source: sampler
tool: python
kind: value
tokens: 64
---
Expand the zero-constant product $(x)(x + 12)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand(x * (x + 12)))
<|/tool|>
<|A|>x^2 + 12x<|/A|><|endoftext|>
```

```record
stage: 6.2.4
lane: cancelling_middle
seed: 5
source: sampler
tool: python
kind: value
tokens: 76
---
Expand the cancelling-middle product $(x - 95)(x + 95)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 95) * (x + 95)))
<|/tool|>
<|A|>x^2 − 9025<|/A|><|endoftext|>
```

```record
stage: 6.2.4
lane: fraction_constants
seed: 5
source: sampler
tool: python
kind: value
tokens: 97
---
Expand the fraction-constants product $(x + 1/4)(x + 2/3)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x + sympy.Rational(1, 4)) * (x + sympy.Rational(2, 3))))
<|/tool|>
<|A|>x^2 + 11/12x + 1/6<|/A|><|endoftext|>
```

```record
stage: 6.2.4
lane: boundary_coefficients
seed: 9
source: sampler
tool: python
kind: value
tokens: 91
---
Expand the boundary-coefficients product $(2x - 100)(2x + 101)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((2 * x - 100) * (2 * x + 101)))
<|/tool|>
<|A|>4x^2 + 2x − 10100<|/A|><|endoftext|>
```

```record
stage: 6.2.4
lane: decimal_constants
seed: 9
source: sampler
tool: python
kind: value
tokens: 125
---
Expand the decimal-constants product $(1/5x - 7/2)(5x + 111/10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 5) * x - sympy.Rational(7, 2)) * (5 * x + sympy.Rational(111, 10))))
<|/tool|>
<|A|>x^2 − 382/25x − 777/20<|/A|><|endoftext|>
```

```record
stage: 6.2.4
lane: decimal_constants
seed: 205
source: sampler
tool: python
kind: value
tokens: 138
---
Expand the decimal-constants product $(1/10x - 93/10)(10x - 109/10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 10) * x - sympy.Rational(93, 10)) * (10 * x - sympy.Rational(109, 10))))
<|/tool|>
<|A|>x^2 − 9409/100x + 10137/100<|/A|><|endoftext|>
```

### 6.2.5 FOIL Large Coefficients

Largest admitted record of seeds 1-400: seed 205, 138 tokens.

Records: seeds 1, 287 (the first admitted seed of `foil_lg`, and its largest). The block's largest admitted record is one of the diversity records below. W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draw of seed 5 (`cancelling_middle`); the records of seed 7 (`cancelling_middle`) replace it.

One op lane serves every lane of 6.2.5: `foil_lg` and the 8 diversity lanes below (Spec 03 §3.4, STYLE §8.5). The op compiler reads the product the question writes (`m1`) and prints its `sympy.expand`.

```lane
stage: 6.2.5
lane: foil_lg boundary_coefficients cancelling_middle decimal_constants fraction_constants minus_unit_coefficient repeated_factor unit_coefficient zero_constant
tool: python
degenerate: not search('/', q) and any(a * c >= 100000 or abs(sa * a * sd * d + sb * b * sc * c) >= 100000 or b * d >= 100000 for pa in [search('\\$\\([−-]?\\d+x', q)] for a in [pa * n[0] + 1 - pa] for pb in [search('\\$\\([−-]?\\d*x [+−-]', q)] for b in [pb * n[pa]] for pc in [search('\\)\\([−-]?\\d+x', q)] for c in [pc * (n + [0])[pa + pb] + 1 - pc] for d in [search('\\)\\([−-]?\\d*x [+−-] \\d', q) * n[-1]] for sa in [(1 - 2 * search('\\$\\([−-]', q))] for sb in [(1 - 2 * search('\\$\\([−-]?\\d*x [−-] ', q))] for sc in [(1 - 2 * search('\\)\\([−-]', q))] for sd in [(1 - 2 * search('\\)\\([−-]?\\d*x [−-] ', q))])
op: expand(m1)
```

```record
stage: 6.2.5
lane: foil_lg
seed: 1
source: sampler
tool: python
kind: value
tokens: 82
---
Work out $(9x + 27)(9x − 18)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((9 * x + 27) * (9 * x - 18)))
<|/tool|>
<|A|>81x^2 + 81x − 486<|/A|><|endoftext|>
```

```record
stage: 6.2.5
lane: foil_lg
seed: 287
source: sampler
tool: python
kind: value
tokens: 90
---
What is the value of $(4x − 81)(−5x − 43)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((4 * x - 81) * (-5 * x - 43)))
<|/tool|>
<|A|>−20x^2 + 233x + 3,483<|/A|><|endoftext|>
```

```record
stage: 6.2.5
lane: cancelling_middle
seed: 7
source: sampler
tool: python
kind: value
tokens: 76
---
Expand the cancelling-middle product $(x - 78)(x + 78)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 78) * (x + 78)))
<|/tool|>
<|A|>x^2 − 6084<|/A|><|endoftext|>
```

### 6.2.5 FOIL Large Coefficients: the diversity generators

`poly_foil_diversity_a_6_2_5` draws `cancelling_middle`, `decimal_constants`, `minus_unit_coefficient`, `zero_constant`; `poly_foil_diversity_b_6_2_5` draws `boundary_coefficients`, `fraction_constants`, `repeated_factor`, `unit_coefficient` (`_Stage6FoilDiversityGenerator`, `polynomials.py:1084`). The question names the lane and writes the product of two linear factors; the op lane of 6.2.5 (the block above) serves these 8 lanes: `expand(m1)` compiles any written product, so there is no template per written shape (§9 U-3).

Records: seeds 1, 2, 5, 9, 205 (the first admitted seed of each lane, and the largest).

```record
stage: 6.2.5
lane: minus_unit_coefficient
seed: 1
source: sampler
tool: python
kind: value
tokens: 89
---
Expand the minus-unit-coefficient product $(-x + 73)(3x - 33)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((-x + 73) * (3 * x - 33)))
<|/tool|>
<|A|>−3x^2 + 252x − 2409<|/A|><|endoftext|>
```

```record
stage: 6.2.5
lane: repeated_factor
seed: 1
source: sampler
tool: python
kind: value
tokens: 94
---
Expand the repeated-factor product $(19x - 98)(19x - 98)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((19 * x - 98) * (19 * x - 98)))
<|/tool|>
<|A|>361x^2 − 3724x + 9604<|/A|><|endoftext|>
```

```record
stage: 6.2.5
lane: unit_coefficient
seed: 2
source: sampler
tool: python
kind: value
tokens: 84
---
Expand the unit-coefficient product $(x - 12)(7x + 95)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x - 12) * (7 * x + 95)))
<|/tool|>
<|A|>7x^2 + 11x − 1140<|/A|><|endoftext|>
```

```record
stage: 6.2.5
lane: zero_constant
seed: 2
source: sampler
tool: python
kind: value
tokens: 72
---
Expand the zero-constant product $(3x)(3x + 47)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand(3 * x * (3 * x + 47)))
<|/tool|>
<|A|>9x^2 + 141x<|/A|><|endoftext|>
```

```record
stage: 6.2.5
lane: fraction_constants
seed: 5
source: sampler
tool: python
kind: value
tokens: 97
---
Expand the fraction-constants product $(x + 1/4)(x + 2/3)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((x + sympy.Rational(1, 4)) * (x + sympy.Rational(2, 3))))
<|/tool|>
<|A|>x^2 + 11/12x + 1/6<|/A|><|endoftext|>
```

```record
stage: 6.2.5
lane: boundary_coefficients
seed: 9
source: sampler
tool: python
kind: value
tokens: 86
---
Expand the boundary-coefficients product $(9x - 1)(-12x + 3)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((9 * x - 1) * (-12 * x + 3)))
<|/tool|>
<|A|>−108x^2 + 39x − 3<|/A|><|endoftext|>
```

```record
stage: 6.2.5
lane: decimal_constants
seed: 9
source: sampler
tool: python
kind: value
tokens: 125
---
Expand the decimal-constants product $(1/5x - 7/2)(5x + 111/10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 5) * x - sympy.Rational(7, 2)) * (5 * x + sympy.Rational(111, 10))))
<|/tool|>
<|A|>x^2 − 382/25x − 777/20<|/A|><|endoftext|>
```

```record
stage: 6.2.5
lane: decimal_constants
seed: 205
source: sampler
tool: python
kind: value
tokens: 138
---
Expand the decimal-constants product $(1/10x - 93/10)(10x - 109/10)$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((sympy.Rational(1, 10) * x - sympy.Rational(93, 10)) * (10 * x - sympy.Rational(109, 10))))
<|/tool|>
<|A|>x^2 − 9409/100x + 10137/100<|/A|><|endoftext|>
```

### 6.3.1 GCF Factoring

Largest admitted record of seeds 1-400: seed 160, 102 tokens.

Records: seeds 1, 160 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.1
lane: factor_gcf
tool: python
type: expr
read: $0x($1) => $0 * x * ($1)
form-reject: D-38 factor_gcf=8,39,76,258,317,326,394
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.1
lane: factor_gcf
seed: 1
source: sampler
tool: python
kind: value
tokens: 77
---
Decompose $20x^3 + 28x^2$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(20 * x ** 3 + 28 * x ** 2))
<|/tool|>
<|A|>4x^2(5x + 7)<|/A|><|endoftext|>
```

```record
stage: 6.3.1
lane: factor_gcf
seed: 160
source: sampler
tool: python
kind: value
tokens: 102
---
Find the prime factorization of $21x^4 + 24x^3 + 12x^2$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(21 * x ** 4 + 24 * x ** 3 + 12 * x ** 2))
<|/tool|>
<|A|>3x^2(7x^2 + 8x + 4)<|/A|><|endoftext|>
```

### 6.3.1 GCF Factoring: the diversity generators

`poly_factor_diversity_a_6_3_1` draws `gcf_fraction`, `leading_grouping`, `minus_one_root`, `zero_root`; `poly_factor_diversity_b_6_3_1` draws `gcf_decimal`, `opposite_boundary_roots`, `repeated_root`, `square_boundary` (`_Stage6FactoringDiversityGenerator`, `polynomials.py:1179`). The question names the lane and writes the polynomial; one block serves all 8 lanes, with one template per written shape, each selected by its own `bind:` line (§9 U-3).

Largest admitted record of seeds 1-400: seed 251, 105 tokens.

Records: seeds 1, 2, 5, 9, 251 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.1
lane: gcf_decimal gcf_fraction leading_grouping minus_one_root opposite_boundary_roots repeated_root square_boundary zero_root
tool: python
type: expr
read: $0x($1) => $0 * x * ($1)
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.1
lane: minus_one_root
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Factor the minus-one-root polynomial $x^2 + 20x + 19$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 + 20 * x + 19))
<|/tool|>
<|A|>(x + 1)(x + 19)<|/A|><|endoftext|>
```

```record
stage: 6.3.1
lane: opposite_boundary_roots
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Factor the opposite-boundary-roots polynomial $x^2 - 9801$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 9801))
<|/tool|>
<|A|>(x − 99)(x + 99)<|/A|><|endoftext|>
```

```record
stage: 6.3.1
lane: repeated_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 73
---
Factor the repeated-root polynomial $x^2 - 6x + 9$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 6 * x + 9))
<|/tool|>
<|A|>(x − 3)(x − 3)<|/A|><|endoftext|>
```

```record
stage: 6.3.1
lane: zero_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 64
---
Factor the zero-root polynomial $x^2 - 3x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 3 * x))
<|/tool|>
<|A|>(x − 3)(x)<|/A|><|endoftext|>
```

```record
stage: 6.3.1
lane: leading_grouping
seed: 5
source: sampler
tool: python
kind: value
tokens: 86
---
Factor the leading-grouping polynomial $9x^2 - 27x - 136$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(9 * x ** 2 - 27 * x - 136))
<|/tool|>
<|A|>(3x − 17)(3x + 8)<|/A|><|endoftext|>
```

```record
stage: 6.3.1
lane: square_boundary
seed: 5
source: sampler
tool: python
kind: value
tokens: 81
---
Factor the square-boundary polynomial $9x^2 - 10000$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(9 * x ** 2 - 10000))
<|/tool|>
<|A|>(3x − 100)(3x + 100)<|/A|><|endoftext|>
```

```record
stage: 6.3.1
lane: gcf_decimal
seed: 9
source: sampler
tool: python
kind: value
tokens: 100
---
Factor the gcf-decimal polynomial $59/5x^2 - 19/5x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(59, 5) * x ** 2 - sympy.Rational(19, 5) * x))
<|/tool|>
<|A|>1/5x(59x − 19)<|/A|><|endoftext|>
```

```record
stage: 6.3.1
lane: gcf_fraction
seed: 9
source: sampler
tool: python
kind: value
tokens: 100
---
Factor the gcf-fraction polynomial $46/3x^2 + 29/3x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(46, 3) * x ** 2 + sympy.Rational(29, 3) * x))
<|/tool|>
<|A|>1/3x(46x + 29)<|/A|><|endoftext|>
```

```record
stage: 6.3.1
lane: gcf_decimal
seed: 251
source: sampler
tool: python
kind: value
tokens: 105
---
Factor the gcf-decimal polynomial $47/25x^2 + 37/25x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(47, 25) * x ** 2 + sympy.Rational(37, 25) * x))
<|/tool|>
<|A|>1/25x(47x + 37)<|/A|><|endoftext|>
```

### 6.3.2 Trinomial Factoring Positive

Largest admitted record of seeds 1-400: seed 161, 78 tokens.

Records: seeds 1, 161 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.2
lane: factor_trinomial_pos
tool: python
type: expr
degenerate: len(n) == 3 and n[1] * n[1] == 4 * n[2]
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.2
lane: factor_trinomial_pos
seed: 1
source: sampler
tool: python
kind: value
tokens: 73
---
Find the polynomial factorization of $x^2 + 5x + 6$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 + 5 * x + 6))
<|/tool|>
<|A|>(x + 2)(x + 3)<|/A|><|endoftext|>
```

```record
stage: 6.3.2
lane: factor_trinomial_pos
seed: 161
source: sampler
tool: python
kind: value
tokens: 78
---
Rewrite $x^2 + 13x + 36$ as a product.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 + 13 * x + 36))
<|/tool|>
<|A|>(x + 4)(x + 9)<|/A|><|endoftext|>
```

### 6.3.2 Trinomial Factoring Positive: the diversity generators

`poly_factor_diversity_a_6_3_2` draws `gcf_fraction`, `leading_grouping`, `minus_one_root`, `zero_root`; `poly_factor_diversity_b_6_3_2` draws `gcf_decimal`, `opposite_boundary_roots`, `repeated_root`, `square_boundary` (`_Stage6FactoringDiversityGenerator`, `polynomials.py:1179`). The question names the lane and writes the polynomial; one block serves all 8 lanes, with one template per written shape, each selected by its own `bind:` line (§9 U-3). Template 9 (the shape `#x^# @ x @ #`, where `#` is a number and `@` is `+` or `-`) is first drawn at seed 632.

Largest admitted record of seeds 1-400: seed 251, 105 tokens.

Records: seeds 1, 2, 5, 9, 251 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.2
lane: gcf_decimal gcf_fraction leading_grouping minus_one_root opposite_boundary_roots repeated_root square_boundary zero_root
tool: python
type: expr
read: $0x($1) => $0 * x * ($1)
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.2
lane: minus_one_root
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Factor the minus-one-root polynomial $x^2 + 20x + 19$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 + 20 * x + 19))
<|/tool|>
<|A|>(x + 1)(x + 19)<|/A|><|endoftext|>
```

```record
stage: 6.3.2
lane: opposite_boundary_roots
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Factor the opposite-boundary-roots polynomial $x^2 - 9801$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 9801))
<|/tool|>
<|A|>(x − 99)(x + 99)<|/A|><|endoftext|>
```

```record
stage: 6.3.2
lane: repeated_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 73
---
Factor the repeated-root polynomial $x^2 - 6x + 9$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 6 * x + 9))
<|/tool|>
<|A|>(x − 3)(x − 3)<|/A|><|endoftext|>
```

```record
stage: 6.3.2
lane: zero_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 64
---
Factor the zero-root polynomial $x^2 - 3x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 3 * x))
<|/tool|>
<|A|>(x − 3)(x)<|/A|><|endoftext|>
```

```record
stage: 6.3.2
lane: leading_grouping
seed: 5
source: sampler
tool: python
kind: value
tokens: 88
---
Factor the leading-grouping polynomial $12x^2 - 19x - 136$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(12 * x ** 2 - 19 * x - 136))
<|/tool|>
<|A|>(3x + 8)(4x − 17)<|/A|><|endoftext|>
```

```record
stage: 6.3.2
lane: square_boundary
seed: 5
source: sampler
tool: python
kind: value
tokens: 79
---
Factor the square-boundary polynomial $16x^2 - 2401$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(16 * x ** 2 - 2401))
<|/tool|>
<|A|>(4x − 49)(4x + 49)<|/A|><|endoftext|>
```

```record
stage: 6.3.2
lane: gcf_decimal
seed: 9
source: sampler
tool: python
kind: value
tokens: 100
---
Factor the gcf-decimal polynomial $59/5x^2 - 19/5x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(59, 5) * x ** 2 - sympy.Rational(19, 5) * x))
<|/tool|>
<|A|>1/5x(59x − 19)<|/A|><|endoftext|>
```

```record
stage: 6.3.2
lane: gcf_fraction
seed: 9
source: sampler
tool: python
kind: value
tokens: 100
---
Factor the gcf-fraction polynomial $46/3x^2 + 29/3x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(46, 3) * x ** 2 + sympy.Rational(29, 3) * x))
<|/tool|>
<|A|>1/3x(46x + 29)<|/A|><|endoftext|>
```

```record
stage: 6.3.2
lane: gcf_decimal
seed: 251
source: sampler
tool: python
kind: value
tokens: 105
---
Factor the gcf-decimal polynomial $47/25x^2 + 37/25x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(47, 25) * x ** 2 + sympy.Rational(37, 25) * x))
<|/tool|>
<|A|>1/25x(47x + 37)<|/A|><|endoftext|>
```

### 6.3.3 Trinomial Factoring Mixed

Largest admitted record of seeds 1-400: seed 161, 78 tokens.

Records: seeds 1, 161 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.3
lane: factor_trinomial_mix
tool: python
type: expr
degenerate: search(r'\^2 [+−-] [\d,]+x \+ [\d,]+\$', q) and n[1] * n[1] == 4 * n[2] or search(r'x\^2 [−-] [\d,]+\$', q)
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.3
lane: factor_trinomial_mix
seed: 1
source: sampler
tool: python
kind: value
tokens: 63
---
Factor $x^2 + x − 6$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 + x - 6))
<|/tool|>
<|A|>(x − 2)(x + 3)<|/A|><|endoftext|>
```

```record
stage: 6.3.3
lane: factor_trinomial_mix
seed: 161
source: sampler
tool: python
kind: value
tokens: 78
---
Rewrite $x^2 − 13x + 36$ as a product.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 13 * x + 36))
<|/tool|>
<|A|>(x − 9)(x − 4)<|/A|><|endoftext|>
```

### 6.3.3 Trinomial Factoring Mixed: the diversity generators

`poly_factor_diversity_a_6_3_3` draws `gcf_fraction`, `leading_grouping`, `minus_one_root`, `zero_root`; `poly_factor_diversity_b_6_3_3` draws `gcf_decimal`, `opposite_boundary_roots`, `repeated_root`, `square_boundary` (`_Stage6FactoringDiversityGenerator`, `polynomials.py:1179`). The question names the lane and writes the polynomial; one block serves all 8 lanes, with one template per written shape, each selected by its own `bind:` line (§9 U-3).

Largest admitted record of seeds 1-400: seed 9, 105 tokens.

Records: seeds 1, 2, 5, 9, 250 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.3
lane: gcf_decimal gcf_fraction leading_grouping minus_one_root opposite_boundary_roots repeated_root square_boundary zero_root
tool: python
type: expr
read: $0x($1) => $0 * x * ($1)
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.3
lane: minus_one_root
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Factor the minus-one-root polynomial $x^2 + 20x + 19$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 + 20 * x + 19))
<|/tool|>
<|A|>(x + 1)(x + 19)<|/A|><|endoftext|>
```

```record
stage: 6.3.3
lane: opposite_boundary_roots
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Factor the opposite-boundary-roots polynomial $x^2 - 9801$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 9801))
<|/tool|>
<|A|>(x − 99)(x + 99)<|/A|><|endoftext|>
```

```record
stage: 6.3.3
lane: repeated_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 73
---
Factor the repeated-root polynomial $x^2 - 6x + 9$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 6 * x + 9))
<|/tool|>
<|A|>(x − 3)(x − 3)<|/A|><|endoftext|>
```

```record
stage: 6.3.3
lane: zero_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 64
---
Factor the zero-root polynomial $x^2 - 3x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 3 * x))
<|/tool|>
<|A|>(x − 3)(x)<|/A|><|endoftext|>
```

```record
stage: 6.3.3
lane: leading_grouping
seed: 5
source: sampler
tool: python
kind: value
tokens: 89
---
Factor the leading-grouping polynomial $8x^2 + 106x + 345$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(8 * x ** 2 + 106 * x + 345))
<|/tool|>
<|A|>(2x + 15)(4x + 23)<|/A|><|endoftext|>
```

```record
stage: 6.3.3
lane: square_boundary
seed: 5
source: sampler
tool: python
kind: value
tokens: 77
---
Factor the square-boundary polynomial $4x^2 - 9801$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(4 * x ** 2 - 9801))
<|/tool|>
<|A|>(2x − 99)(2x + 99)<|/A|><|endoftext|>
```

```record
stage: 6.3.3
lane: gcf_decimal
seed: 9
source: sampler
tool: python
kind: value
tokens: 105
---
Factor the gcf-decimal polynomial $11/50x^2 + 43/50x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(11, 50) * x ** 2 + sympy.Rational(43, 50) * x))
<|/tool|>
<|A|>1/50x(11x + 43)<|/A|><|endoftext|>
```

```record
stage: 6.3.3
lane: gcf_fraction
seed: 9
source: sampler
tool: python
kind: value
tokens: 100
---
Factor the gcf-fraction polynomial $11/8x^2 + 43/8x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(11, 8) * x ** 2 + sympy.Rational(43, 8) * x))
<|/tool|>
<|A|>1/8x(11x + 43)<|/A|><|endoftext|>
```

```record
stage: 6.3.3
lane: gcf_fraction
seed: 250
source: sampler
tool: python
kind: value
tokens: 105
---
Factor the gcf-fraction polynomial $55/12x^2 + 59/12x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(55, 12) * x ** 2 + sympy.Rational(59, 12) * x))
<|/tool|>
<|A|>1/12x(55x + 59)<|/A|><|endoftext|>
```

### 6.3.4 Leading Coefficient Factoring

Largest admitted record of seeds 1-400: seed 340, 85 tokens.

Records: seeds 1, 340 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.4
lane: factor_leading
tool: python
type: expr
degenerate: search(r'\$[\d,]+x\^2 [+−-] [\d,]+x \+ [\d,]+\$', q) and n[2] * n[2] == 4 * n[0] * n[3] or search(r'\$x\^2 [+−-] [\d,]+x \+ [\d,]+\$', q) and n[1] * n[1] == 4 * n[2] or search(r'x\^2 [+−-] [\d,]+\$', q)
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.4
lane: factor_leading
seed: 1
source: sampler
tool: python
kind: value
tokens: 76
---
Rewrite $x^2 − 1x − 56$ as a product.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 1 * x - 56))
<|/tool|>
<|A|>(x − 8)(x + 7)<|/A|><|endoftext|>
```

```record
stage: 6.3.4
lane: factor_leading
seed: 340
source: sampler
tool: python
kind: value
tokens: 85
---
Rewrite $25x^2 − 35x − 18$ as a product.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(25 * x ** 2 - 35 * x - 18))
<|/tool|>
<|A|>(5x − 9)(5x + 2)<|/A|><|endoftext|>
```

### 6.3.4 Leading Coefficient Factoring: the diversity generators

`poly_factor_diversity_a_6_3_4` draws `gcf_fraction`, `leading_grouping`, `minus_one_root`, `zero_root`; `poly_factor_diversity_b_6_3_4` draws `gcf_decimal`, `opposite_boundary_roots`, `repeated_root`, `square_boundary` (`_Stage6FactoringDiversityGenerator`, `polynomials.py:1179`). The question names the lane and writes the polynomial; one block serves all 8 lanes, with one template per written shape, each selected by its own `bind:` line (§9 U-3). Template 9 (the shape `#x^# @ x @ #`, where `#` is a number and `@` is `+` or `-`) is first drawn at seed 415.

Largest admitted record of seeds 1-400: seed 251, 105 tokens.

Records: seeds 1, 2, 5, 9, 251 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.4
lane: gcf_decimal gcf_fraction leading_grouping minus_one_root opposite_boundary_roots repeated_root square_boundary zero_root
tool: python
type: expr
read: $0x($1) => $0 * x * ($1)
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.4
lane: minus_one_root
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Factor the minus-one-root polynomial $x^2 + 20x + 19$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 + 20 * x + 19))
<|/tool|>
<|A|>(x + 1)(x + 19)<|/A|><|endoftext|>
```

```record
stage: 6.3.4
lane: opposite_boundary_roots
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Factor the opposite-boundary-roots polynomial $x^2 - 9801$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 9801))
<|/tool|>
<|A|>(x − 99)(x + 99)<|/A|><|endoftext|>
```

```record
stage: 6.3.4
lane: repeated_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 80
---
Factor the repeated-root polynomial $4x^2 - 12x + 9$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(4 * x ** 2 - 12 * x + 9))
<|/tool|>
<|A|>(2x − 3)(2x − 3)<|/A|><|endoftext|>
```

```record
stage: 6.3.4
lane: zero_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 64
---
Factor the zero-root polynomial $x^2 - 3x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 3 * x))
<|/tool|>
<|A|>(x − 3)(x)<|/A|><|endoftext|>
```

```record
stage: 6.3.4
lane: leading_grouping
seed: 5
source: sampler
tool: python
kind: value
tokens: 88
---
Factor the leading-grouping polynomial $63x^2 - 97x - 136$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(63 * x ** 2 - 97 * x - 136))
<|/tool|>
<|A|>(7x − 17)(9x + 8)<|/A|><|endoftext|>
```

```record
stage: 6.3.4
lane: square_boundary
seed: 5
source: sampler
tool: python
kind: value
tokens: 83
---
Factor the square-boundary polynomial $49x^2 - 10000$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(49 * x ** 2 - 10000))
<|/tool|>
<|A|>(7x − 100)(7x + 100)<|/A|><|endoftext|>
```

```record
stage: 6.3.4
lane: gcf_decimal
seed: 9
source: sampler
tool: python
kind: value
tokens: 100
---
Factor the gcf-decimal polynomial $59/5x^2 - 19/5x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(59, 5) * x ** 2 - sympy.Rational(19, 5) * x))
<|/tool|>
<|A|>1/5x(59x − 19)<|/A|><|endoftext|>
```

```record
stage: 6.3.4
lane: gcf_fraction
seed: 9
source: sampler
tool: python
kind: value
tokens: 100
---
Factor the gcf-fraction polynomial $46/3x^2 + 29/3x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(46, 3) * x ** 2 + sympy.Rational(29, 3) * x))
<|/tool|>
<|A|>1/3x(46x + 29)<|/A|><|endoftext|>
```

```record
stage: 6.3.4
lane: gcf_decimal
seed: 251
source: sampler
tool: python
kind: value
tokens: 105
---
Factor the gcf-decimal polynomial $47/25x^2 + 37/25x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(47, 25) * x ** 2 + sympy.Rational(37, 25) * x))
<|/tool|>
<|A|>1/25x(47x + 37)<|/A|><|endoftext|>
```

### 6.3.5 Special Factoring

Largest admitted record of seeds 1-400: seed 189, 88 tokens.

Records: seeds 1, 189 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.5
lane: factor_special
tool: python
type: expr
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.5
lane: factor_special
seed: 1
source: sampler
tool: python
kind: value
tokens: 77
---
Factor $4x^2 + 116x + 841$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(4 * x ** 2 + 116 * x + 841))
<|/tool|>
<|A|>(2x + 29)^2<|/A|><|endoftext|>
```

```record
stage: 6.3.5
lane: factor_special
seed: 189
source: sampler
tool: python
kind: value
tokens: 88
---
Rewrite $144x^2 + 408x + 289$ as a product.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(144 * x ** 2 + 408 * x + 289))
<|/tool|>
<|A|>(12x + 17)^2<|/A|><|endoftext|>
```

### 6.3.5 Special Factoring: the diversity generators

`poly_factor_diversity_a_6_3_5` draws `gcf_fraction`, `leading_grouping`, `minus_one_root`, `zero_root`; `poly_factor_diversity_b_6_3_5` draws `gcf_decimal`, `opposite_boundary_roots`, `repeated_root`, `square_boundary` (`_Stage6FactoringDiversityGenerator`, `polynomials.py:1179`). The question names the lane and writes the polynomial; one block serves all 8 lanes, with one template per written shape, each selected by its own `bind:` line (§9 U-3).

Largest admitted record of seeds 1-400: seed 9, 105 tokens.

Records: seeds 1, 2, 5, 9, 251 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.5
lane: gcf_decimal gcf_fraction leading_grouping minus_one_root opposite_boundary_roots repeated_root square_boundary zero_root
tool: python
type: expr
read: $0x($1) => $0 * x * ($1)
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.5
lane: minus_one_root
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Factor the minus-one-root polynomial $x^2 + 20x + 19$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 + 20 * x + 19))
<|/tool|>
<|A|>(x + 1)(x + 19)<|/A|><|endoftext|>
```

```record
stage: 6.3.5
lane: opposite_boundary_roots
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Factor the opposite-boundary-roots polynomial $x^2 - 9801$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 9801))
<|/tool|>
<|A|>(x − 99)(x + 99)<|/A|><|endoftext|>
```

```record
stage: 6.3.5
lane: repeated_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 73
---
Factor the repeated-root polynomial $x^2 - 6x + 9$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 6 * x + 9))
<|/tool|>
<|A|>(x − 3)(x − 3)<|/A|><|endoftext|>
```

```record
stage: 6.3.5
lane: zero_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 64
---
Factor the zero-root polynomial $x^2 - 3x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 3 * x))
<|/tool|>
<|A|>(x − 3)(x)<|/A|><|endoftext|>
```

```record
stage: 6.3.5
lane: leading_grouping
seed: 5
source: sampler
tool: python
kind: value
tokens: 91
---
Factor the leading-grouping polynomial $14x^2 - 165x - 324$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(14 * x ** 2 - 165 * x - 324))
<|/tool|>
<|A|>(2x − 27)(7x + 12)<|/A|><|endoftext|>
```

```record
stage: 6.3.5
lane: square_boundary
seed: 5
source: sampler
tool: python
kind: value
tokens: 77
---
Factor the square-boundary polynomial $4x^2 - 9801$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(4 * x ** 2 - 9801))
<|/tool|>
<|A|>(2x − 99)(2x + 99)<|/A|><|endoftext|>
```

```record
stage: 6.3.5
lane: gcf_decimal
seed: 9
source: sampler
tool: python
kind: value
tokens: 105
---
Factor the gcf-decimal polynomial $11/50x^2 + 43/50x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(11, 50) * x ** 2 + sympy.Rational(43, 50) * x))
<|/tool|>
<|A|>1/50x(11x + 43)<|/A|><|endoftext|>
```

```record
stage: 6.3.5
lane: gcf_fraction
seed: 9
source: sampler
tool: python
kind: value
tokens: 100
---
Factor the gcf-fraction polynomial $11/8x^2 + 43/8x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(11, 8) * x ** 2 + sympy.Rational(43, 8) * x))
<|/tool|>
<|A|>1/8x(11x + 43)<|/A|><|endoftext|>
```

```record
stage: 6.3.5
lane: gcf_decimal
seed: 251
source: sampler
tool: python
kind: value
tokens: 105
---
Factor the gcf-decimal polynomial $52/25x^2 + 31/25x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(52, 25) * x ** 2 + sympy.Rational(31, 25) * x))
<|/tool|>
<|A|>1/25x(52x + 31)<|/A|><|endoftext|>
```

### 6.3.6 Sum/Difference of Cubes

Largest admitted record of seeds 1-400: seed 196, 98 tokens.

Records: seeds 1, 196 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.6
lane: factor_cubes
tool: python
type: expr
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.6
lane: factor_cubes
seed: 1
source: sampler
tool: python
kind: value
tokens: 81
---
Split $125x^3 + 27$ into factors.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(125 * x ** 3 + 27))
<|/tool|>
<|A|>(5x + 3)(25x^2 − 15x + 9)<|/A|><|endoftext|>
```

```record
stage: 6.3.6
lane: factor_cubes
seed: 196
source: sampler
tool: python
kind: value
tokens: 98
---
Rewrite $4,913 + 1,728x^3$ as a product.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(4913 + 1728 * x ** 3))
<|/tool|>
<|A|>(17 + 12x)(289 − 204x + 144x^2)<|/A|><|endoftext|>
```

### 6.3.6 Sum/Difference of Cubes: the diversity generators

`poly_factor_diversity_a_6_3_6` draws `gcf_fraction`, `leading_grouping`, `minus_one_root`, `zero_root`; `poly_factor_diversity_b_6_3_6` draws `gcf_decimal`, `opposite_boundary_roots`, `repeated_root`, `square_boundary` (`_Stage6FactoringDiversityGenerator`, `polynomials.py:1179`). The question names the lane and writes the polynomial; one block serves all 8 lanes, with one template per written shape, each selected by its own `bind:` line (§9 U-3).

Largest admitted record of seeds 1-400: seed 9, 105 tokens.

Records: seeds 1, 2, 5, 9, 250 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.6
lane: gcf_decimal gcf_fraction leading_grouping minus_one_root opposite_boundary_roots repeated_root square_boundary zero_root
tool: python
type: expr
read: $0x($1) => $0 * x * ($1)
declare: functions=none divisor_product=yes
op: factor(m1)
```

```record
stage: 6.3.6
lane: minus_one_root
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Factor the minus-one-root polynomial $x^2 + 20x + 19$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 + 20 * x + 19))
<|/tool|>
<|A|>(x + 1)(x + 19)<|/A|><|endoftext|>
```

```record
stage: 6.3.6
lane: opposite_boundary_roots
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Factor the opposite-boundary-roots polynomial $x^2 - 9801$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 9801))
<|/tool|>
<|A|>(x − 99)(x + 99)<|/A|><|endoftext|>
```

```record
stage: 6.3.6
lane: repeated_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 73
---
Factor the repeated-root polynomial $x^2 - 6x + 9$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 6 * x + 9))
<|/tool|>
<|A|>(x − 3)(x − 3)<|/A|><|endoftext|>
```

```record
stage: 6.3.6
lane: zero_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 64
---
Factor the zero-root polynomial $x^2 - 3x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(x ** 2 - 3 * x))
<|/tool|>
<|A|>(x − 3)(x)<|/A|><|endoftext|>
```

```record
stage: 6.3.6
lane: leading_grouping
seed: 5
source: sampler
tool: python
kind: value
tokens: 88
---
Factor the leading-grouping polynomial $24x^2 + 142x + 23$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(24 * x ** 2 + 142 * x + 23))
<|/tool|>
<|A|>(4x + 23)(6x + 1)<|/A|><|endoftext|>
```

```record
stage: 6.3.6
lane: square_boundary
seed: 5
source: sampler
tool: python
kind: value
tokens: 81
---
Factor the square-boundary polynomial $9x^2 - 10201$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(9 * x ** 2 - 10201))
<|/tool|>
<|A|>(3x − 101)(3x + 101)<|/A|><|endoftext|>
```

```record
stage: 6.3.6
lane: gcf_decimal
seed: 9
source: sampler
tool: python
kind: value
tokens: 105
---
Factor the gcf-decimal polynomial $11/50x^2 + 43/50x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(11, 50) * x ** 2 + sympy.Rational(43, 50) * x))
<|/tool|>
<|A|>1/50x(11x + 43)<|/A|><|endoftext|>
```

```record
stage: 6.3.6
lane: gcf_fraction
seed: 9
source: sampler
tool: python
kind: value
tokens: 100
---
Factor the gcf-fraction polynomial $11/8x^2 + 43/8x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(11, 8) * x ** 2 + sympy.Rational(43, 8) * x))
<|/tool|>
<|A|>1/8x(11x + 43)<|/A|><|endoftext|>
```

```record
stage: 6.3.6
lane: gcf_fraction
seed: 250
source: sampler
tool: python
kind: value
tokens: 105
---
Factor the gcf-fraction polynomial $55/12x^2 + 59/12x$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.factor(sympy.Rational(55, 12) * x ** 2 + sympy.Rational(59, 12) * x))
<|/tool|>
<|A|>1/12x(55x + 59)<|/A|><|endoftext|>
```

### 6.6.1 Systems Substitution

Largest admitted record of seeds 1-400: seed 16, 141 tokens.

Records: seeds 1, 16 and 160 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 16: the largest admitted op-lane record (T-602)).

```lane
stage: 6.6.1
lane: system_sub
tool: python
type: set
read: x = $0, y = $1 => {($0, $1)}
declare: pairs=tuple
op: search(r'\$\(x,y\)\$', q) => linsolve(m2, m3, v1, v2)
op: linsolve(m1, m2, v2, v1)
```

```record
stage: 6.6.1
lane: system_sub
seed: 1
source: sampler
tool: python
kind: value
tokens: 139
---
Find $(x,y)$ satisfying $y = 4x − 14$ and $4x + 4y = 4$.
<|tool|>python
import sympy
y, x = sympy.symbols('y x')
A, b = sympy.linear_eq_to_matrix([sympy.Eq(y, 4 * x - 14), sympy.Eq(4 * x + 4 * y, 4)], [x, y])
print(sympy.linsolve((A, b), [x, y]))
<|/tool|>
<|A|>x = 3, y = −2<|/A|><|endoftext|>
```

```record
stage: 6.6.1
lane: system_sub
seed: 160
source: sampler
tool: python
kind: value
tokens: 116
---
Find $(x,y)$ satisfying $y = 5x − 17$ and $5x + 4y = −18$.
<|tool|>python
import sympy
y, x = sympy.symbols('y x')
print(sympy.linsolve([sympy.Eq(y, 5 * x - 17), sympy.Eq(5 * x + 4 * y, -18)], [x, y]))
<|/tool|>
<|A|>x = 2, y = −7<|/A|><|endoftext|>
```

```record
stage: 6.6.1
lane: system_sub
seed: 16
source: sampler
tool: python
kind: value
tokens: 141
---
Find $(x,y)$ satisfying $y = −4x + 29$ and $3x + 2y = 28$.
<|tool|>python
import sympy
y, x = sympy.symbols('y x')
A, b = sympy.linear_eq_to_matrix([sympy.Eq(y, -4 * x + 29), sympy.Eq(3 * x + 2 * y, 28)], [x, y])
print(sympy.linsolve((A, b), [x, y]))
<|/tool|>
<|A|>x = 6, y = 5<|/A|><|endoftext|>
```

### 6.6.2 Systems Elimination

Largest admitted record of seeds 1-400: seed 2, 144 tokens.

Records: seeds 1, 2 and 336 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 2: the largest admitted op-lane record (T-602)).

```lane
stage: 6.6.2
lane: system_elim
tool: python
type: set
read: x = $0, y = $1 => {($0, $1)}
declare: pairs=tuple
op: search(r'\$\(x,y\)\$', q) => linsolve(m2, m3, v1, v2)
op: linsolve(m1, m2, v1, v2)
```

```record
stage: 6.6.2
lane: system_elim
seed: 1
source: sampler
tool: python
kind: value
tokens: 103
---
Determine the solution pair for $4x + 4y = 4$, $4x − 4y = 20$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.linsolve([4 * x + 4 * y - 4, 4 * x - 4 * y - 20], [x, y]))
<|/tool|>
<|A|>x = 3, y = −2<|/A|><|endoftext|>
```

```record
stage: 6.6.2
lane: system_elim
seed: 336
source: sampler
tool: python
kind: value
tokens: 119
---
Find $(x,y)$ satisfying $2x + 5y = 47$ and $3x − 5y = −42$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.linsolve([sympy.Eq(2 * x + 5 * y, 47), sympy.Eq(3 * x - 5 * y, -42)], [x, y]))
<|/tool|>
<|A|>x = 1, y = 9<|/A|><|endoftext|>
```

```record
stage: 6.6.2
lane: system_elim
seed: 2
source: sampler
tool: python
kind: value
tokens: 144
---
Find $(x,y)$ satisfying $3x + 3y = 15$ and $5x − 3y = −23$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
A, b = sympy.linear_eq_to_matrix([sympy.Eq(3 * x + 3 * y, 15), sympy.Eq(5 * x - 3 * y, -23)], [x, y])
print(sympy.linsolve((A, b), [x, y]))
<|/tool|>
<|A|>x = −1, y = 6<|/A|><|endoftext|>
```

### 6.6.3 Systems General

Largest admitted record of seeds 1-400: seed 340, 146 tokens.

Records: seeds 1, 2, 5, 7, 9, 340 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.6.3
lane: system_general_eliminate_y system_general_eliminate_x system_general_boundary_coefficients system_general_zero_solution system_general_negative_solution
tool: python
type: set
read: x = $0, y = $1 => {($0, $1)}
declare: pairs=tuple
op: search(r'^[^$]*\$y\$', q) => linsolve(m2, m3, v2, v1)
op: search(r'^[^$]*\$x\$', q) => linsolve(m2, m3, v1, v3)
op: linsolve(m1, m2, v1, v2)
```

```record
stage: 6.6.3
lane: system_general_eliminate_y
seed: 1
source: sampler
tool: python
kind: value
tokens: 107
---
Solve $4x + 4y = 24$ and $2x + 1y = 4$, eliminating $y$ first.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.linsolve([4 * x + 4 * y - 24, 2 * x + 1 * y - 4], [x, y]))
<|/tool|>
<|A|>x = −2, y = 8<|/A|><|endoftext|>
```

```record
stage: 6.6.3
lane: system_general_eliminate_x
seed: 2
source: sampler
tool: python
kind: value
tokens: 105
---
Solve the system $3x + 3y = 3$, $5x + 2y = −4$ by eliminating $x$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.linsolve([3 * x + 3 * y - 3, 5 * x + 2 * y + 4], [x, y]))
<|/tool|>
<|A|>x = −2, y = 3<|/A|><|endoftext|>
```

```record
stage: 6.6.3
lane: system_general_boundary_coefficients
seed: 5
source: sampler
tool: python
kind: value
tokens: 140
---
Solve the system $x + 5y = −40$, $5x + 2y = 7$ by eliminating $x$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
A, b = sympy.linear_eq_to_matrix([sympy.Eq(x + 5 * y, -40), sympy.Eq(5 * x + 2 * y, 7)], [x, y])
print(sympy.linsolve((A, b), [x, y]))
<|/tool|>
<|A|>x = 5, y = −9<|/A|><|endoftext|>
```

```record
stage: 6.6.3
lane: system_general_zero_solution
seed: 7
source: sampler
tool: python
kind: value
tokens: 107
---
Solve the system $5x + 1y = 3$, $3x + 5y = 15$ by eliminating $x$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.linsolve([5 * x + 1 * y - 3, 3 * x + 5 * y - 15], [x, y]))
<|/tool|>
<|A|>x = 0, y = 3<|/A|><|endoftext|>
```

```record
stage: 6.6.3
lane: system_general_negative_solution
seed: 9
source: sampler
tool: python
kind: value
tokens: 120
---
Solve the system $3x + 5y = −43$, $4x + 5y = −49$ by eliminating $x$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.linsolve([sympy.Eq(3 * x + 5 * y, -43), sympy.Eq(4 * x + 5 * y, -49)], [x, y]))
<|/tool|>
<|A|>x = −6, y = −5<|/A|><|endoftext|>
```

```record
stage: 6.6.3
lane: system_general_negative_solution
seed: 340
source: sampler
tool: python
kind: value
tokens: 146
---
Use elimination on $5x + 3y = 17$ with $2x + 3y = 23$, removing $x$ first.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
A, b = sympy.linear_eq_to_matrix([sympy.Eq(5 * x + 3 * y, 17), sympy.Eq(2 * x + 3 * y, 23)], [x, y])
print(sympy.linsolve((A, b), [x, y]))
<|/tool|>
<|A|>x = −2, y = 9<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | the polynomial's written shape; one `bind:` line per shape |
| slot values | the question's numbers with their signs, and its `+`/`−` operators |
| names | `x`, `y`: the question's variables (sympy symbols) |
| output | a sympy expression (6.1-6.3) or the `linsolve` set (6.6) |
| diversity lanes | the lane is named in the question; the program is the written expression's shape only, so one block per substage serves its 8 lanes |
| 6.2.x program (op lane) | `expand(m1)`: the transcriber reads the question's product (numbers, signs, operators, `p/q` constants); for a square (6.2.4) the draw key picks `sympy.expand` or `sympy.expand_multinomial` |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **No cross-stage collision.** A perfect-square trinomial or a difference of squares is also drawn, with the same question text, by 6.3.5 `factor_special`, whose DSL answer writes `(x + 4)^2` where 6.3.2 writes `(x + 4)(x + 4)`. One question, two targets across the band. The sibling of 6.3.2-6.3.4 draws no perfect square and no difference of squares; 6.3.5 keeps them. | 6.3.2 seed 26 `Split $x^2 + 8x + 16$ into factors.` → `(x + 4)(x + 4)`, and 6.3.5 seed 3179 the same text → `(x + 4)^2`; 6.3.3 seed 13 `$x^2 − 10x + 25$` → `(x − 5)(x − 5)` vs 6.3.5 `(x − 5)^2`; 6.3.4 seed 49 `$x^2 + 12x + 36$` also drawn by 6.3.2. Admission drops them (`degenerate:`): 55/400, 55/400, 10/400 | no |
| B-2 | The 6.3.1 DSL answer writes a unit coefficient as `1x` (`4x^2(7x^2 + 1x + 1)`); the sibling writes `x`. The comparator reads by value, so this blocks nothing. | 6.3.1 seed 166 | no |
| B-3 | **Each substage draws its own instances.** 26 diversity lanes draw, at every seed, the same question and answer as the same lane of an earlier substage, because the substage's range reaches the draw only through a cap or a pool that leaves it unchanged: `frac_max = min(const_max, 12)` is 12 in every 6.2.x substage (`polynomials.py:1139`), `_rollover` draws from one fixed pool of boundary values (`:1003`; with `10 * const_max` ≥ 200 the pool has the same 15 values in 6.3.1-6.3.6, so `opposite_boundary_roots` has 15 distinct questions in all six substages), and 6.3.1, 6.3.2 and 6.3.4 share `const_max = 20`, 6.3.3 and 6.3.6 share 25 (`:1054`). The lanes: 6.2.2-6.2.5 `decimal_constants` and `fraction_constants` (= 6.2.1); 6.2.4 `boundary_coefficients` (= 6.2.2); 6.3.2-6.3.6 `opposite_boundary_roots` (= 6.3.1); 6.3.2 and 6.3.4 `zero_root`, `minus_one_root`, `gcf_fraction`, `gcf_decimal` (= 6.3.1); 6.3.6 the same four (= 6.3.3). The sibling grades these lanes by the substage's range. The records are right and the question fixes each program, so this blocks no record; the lanes stay `record` (§10 Q-1). | same question at every seed of 1-20,000 in each listed pair (W2B scan); 6.2.1 and 6.2.5 seed 9 both `Expand the decimal-constants product $(1/5x - 7/2)(5x + 111/10)$` | no |
| B-4 | **The lane name matches the numbers.** `decimal_constants` and `gcf_decimal` write fractions (`$(1/5x - 7/2)(5x + 111/10)$`, `$59/5x^2 - 19/5x$`), not decimals, and the diversity questions end without `?` or `.`. DSL-only: the factor trace writes a sign after a sign (`1\cdot99+−99\cdot1=0`). The question still fixes the program, so this blocks nothing. | 6.2.1 seed 9, 6.3.1 seeds 1, 9 | no |

## 9. Conventions

- **U-1. The simplification is sympy's own.** A 6.1.x program prints the
  expression as written; sympy combines like terms when it builds it. Rejected:
  `sympy.simplify` (it may factor), `sympy.expand` (the question does not ask to
  expand).
- **U-2. `5x(7x + 8)` needs a `read:` line.** The comparator reads a letter
  before `(` as a call, so 6.3.1 declares `read: $0x($1) => $0 * x * ($1)`
  (without it 2,673 of 8,000 guesses were unreadable). The diversity blocks of
  6.3.1-6.3.6 declare the same line for `gcf_fraction` and `gcf_decimal`
  (`1/3x(46x + 29)`); the other diversity answers read as plain `expr`.
- **U-3. One block per substage for the diversity lanes.** The 8 lanes of a
  substage's two diversity generators differ in how the numbers are drawn,
  not in what the question asks: each question writes one expression and
  names its lane. So one block serves them (STYLE.md §8.4.1 allows several
  lanes of a substage in one block; no two of them share a question
  template). It has one template per written shape: which factor has
  coefficient `1` (`x`), `−1` (`-x`), an integer or `1/q`, and which constant
  is absent, an integer or a fraction. The shapes and their bind lines come
  from a scan of seeds 1-20,000 of every diversity generator (19 shapes per
  6.2.x substage, 9 per 6.3.x substage); every scanned draw fills and prints
  its DSL answer (§11). Four templates are first drawn after seed 400 (the
  subsection names each with its seed: 6.2.3 and 6.2.5 at 987, 6.3.2 at 632,
  6.3.4 at 415); they are kept because the generator draws them and training
  uses every seed, and admission of seeds 401-1200 reaches each of them.
  Since Spec 03 T-504 this holds for 6.3.x only: 6.2.x is one op lane per
  substage (§5), which compiles any product the transcriber reads, so it
  lists no shapes and a new written shape is not an `unbound_template`.
- **U-4. A question fraction is `sympy.Rational`.** The question writes a
  rational coefficient before the letter (`1/5x`, `46/3x^2`) and means
  `(1/5)·x`, as the DSL answer does (`x^2 − 382/25x − 777/20`). The program
  writes `sympy.Rational(1, 5) * x` with the question's numerator and
  denominator (STYLE.md §4.3: a program with sympy uses sympy numbers).
  In the 6.2.x op lanes the transcriber reads `1/5` (two integer numerals,
  no spaces) as one fraction, which the letter after it multiplies, and
  prints the same `sympy.Rational(1, 5) * x`; no `declare:` line is needed
  (`ops/transcribe.py` module docstring).

## 10. Open questions for the maintainer

1. Q-1. The 26 diversity lanes of §8 B-3 replay another substage's lane seed
   for seed. They are `record` here: every record is right and the question
   fixes it, and the duplication reweights data the DSL channel reweights the
   same way. The other choice is `beside` with cause DUPLICATE, as band 2 did
   for 2.17.3 (pemdas.md §8 B-3), which removes them from the tool channel
   until a graded sibling exists. Which one?

## 11. Not verified

- Lint and admission results: see the L6B leaf report (gates file
  `/tmp/claude-1000/b26/gates/L6B.md`); this file does not restate a count that can go stale.
- The collision check covers bands 5-7 over seeds 1-4000 (qa567); a collision with a stage outside bands 5-7 is not checked.
- 6.2.x and 6.3.x answers are compared by value (`simplify(a − b) == 0`), so the comparator does not check that a factored guess is fully factored; the DSL answer is.
- The diversity blocks: admission and lint cover seeds 1-1200 (W2B leaf report, `/tmp/claude-1000/b26/gates/W2B.md`). The scan of §9 U-3 filled and ran every draw of seeds 1-20,000 in process (exec, not the sandbox) and compared by the typed comparator; past seed 20,000 a new written shape would be rejected `unbound_template`, not admitted wrong.
