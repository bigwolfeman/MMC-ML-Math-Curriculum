# Trace family: algebra.pre_algebra, linear equations

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L5 of the bands 2-6 build). The lint result is in the L5 leaf report (§11).

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L5. Date: 2026-09-27.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family solves one linear equation in `x` with an integer solution. The tool
record is three lines: `import sympy`, the symbol, and
`print(sympy.solve(sympy.Eq(<left>, <right>), x)[0])`. Four lanes are `beside`
because every draw is a copy: the `zero_rhs` lanes of 5.2.1/5.2.2
(`$x + 99 = 0$` → `−99`) and the `unit` lanes of 5.2.3/5.2.4 (`$1x = 629$` →
`629`), §8 B-5. In the other lanes, admission drops the draws whose answer is
a stated number or its negative for any values (`86 ÷ x = 1` → `86`, §8 B-1).
The large stages' answers are skewed to the boundary values ±1,000, 9,999 and
10,000 (§8 B-2); that does not block a record.

## 1. Substages covered

The 16 substages are the equation half of `src/olympiad_data/generators/algebra/pre_algebra.py`.
Its substitution substages 5.1.1-5.1.4 are in
[pre-algebra-substitution.md](pre-algebra-substitution.md); the two files split
the module by `stages:` (STYLE.md §8.3, L77).

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 5.2.1 | One-Step Add/Sub Small | `alg_one_addsub_sm` (`AlgOneAddSubSmGenerator`, `pre_algebra.py:595`) | `x ± a = b`, `a ± x = b`, numbers to three digits |
| 5.2.2 | One-Step Add/Sub Large | `alg_one_addsub_lg` (`AlgOneAddSubLgGenerator`, `pre_algebra.py:692`) | same shapes, numbers to five digits |
| 5.2.3 | One-Step Mul/Div Small | `alg_one_muldiv_sm` (`AlgOneMulDivSmGenerator`, `pre_algebra.py:836`) | `ax = b`, `x ÷ a = b`, `a ÷ x = b`, small |
| 5.2.4 | One-Step Mul/Div Large | `alg_one_muldiv_lg` (`AlgOneMulDivLgGenerator`, `pre_algebra.py:923`) | same shapes, large |
| 5.3.1 | Two-Step Small | `alg_two_step_sm` (`AlgTwoStepSmGenerator`, `pre_algebra.py:1065`) | `ax ± b = c`, small; `unit_coeff` writes `b + x`, `b + −x`, `x + b` |
| 5.3.2 | Two-Step Large | `alg_two_step_lg` (`AlgTwoStepLgGenerator`, `pre_algebra.py:1131`) | same, large |
| 5.4.1 | Both Sides Small | `alg_both_sides_sm` (`AlgBothSidesSmGenerator`, `pre_algebra.py:1250`) | `ax ± b = cx ± d`, small |
| 5.4.2 | Both Sides Large | `alg_both_sides_lg` (`AlgBothSidesLgGenerator`, `pre_algebra.py:1314`) | same, large |
| 5.5.1 | Distribution Small | `alg_distrib_sm` (`AlgDistribSmGenerator`, `pre_algebra.py:1443`) | `a(x ± b) = c`, small; `zero_offset` writes `a(x)` |
| 5.5.2 | Distribution Large | `alg_distrib_lg` (`AlgDistribLgGenerator`, `pre_algebra.py:1507`) | same, large |
| 5.6.1 | Multi-Dist Single Small | `alg_mdist_single_sm` (`AlgMDistSingleSmGenerator`, `pre_algebra.py:1620`) | `a(x ± b) ± c = d`, small; one lane |
| 5.6.2 | Multi-Dist Single Large | `alg_mdist_single_lg` (`AlgMDistSingleLgGenerator`, `pre_algebra.py:1672`) | same, large |
| 5.6.3 | Multi-Dist Double Small | `alg_mdist_double_sm` (`AlgMDistDoubleSmGenerator`, `pre_algebra.py:1819`) | `a(x ± b) ± c(x ± d) = e`, small |
| 5.6.4 | Multi-Dist Double Large | `alg_mdist_double_lg` (`AlgMDistDoubleLgGenerator`, `pre_algebra.py:1894`) | same, large |
| 5.7.1 | Fraction Coefficients | `alg_frac_coeff` (`AlgFracCoeffGenerator`, `pre_algebra.py:1981`) | `\frac{{p}}{{q}}x ± b = c` in four term orders |
| 5.7.2 | Decimal Coefficients | `alg_dec_coeff` (`AlgDecCoeffGenerator`, `pre_algebra.py:2122`) | `d.dx ± b = c` in three term orders |

Question shape: `<query> $<left> = <right>$?`, one variable `x` in every draw.

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/pre_algebra.py
stages: 5.2.1 5.2.2 5.2.3 5.2.4 5.3.1 5.3.2 5.4.1 5.4.2 5.5.1 5.5.2 5.6.1 5.6.2 5.6.3 5.6.4 5.7.1 5.7.2
stage | lane | tool | status | note
5.2.1 | one_addsub_sm_x_minus | python | record | 69/70 admitted, 41 distinct answers; degenerate: structural copies 1/70 (§8 B-1)
5.2.1 | one_addsub_sm_x_plus | python | record | 79/79 admitted, 49 distinct answers
5.2.1 | one_addsub_sm_zero_rhs | python | beside | §8 B-5: the right side is 0 on every draw (73/73), so the answer is a stated number or its negative
5.2.1 | one_addsub_sm_const_plus | python | record | 65/65 admitted, 39 distinct answers
5.2.1 | one_addsub_sm_const_minus | python | record | 65/66 admitted, 46 distinct answers; degenerate: structural copies 1/66 (§8 B-1)
5.2.1 | one_addsub_sm_boundary | python | record | 42/47 admitted, 9 distinct answers; degenerate: structural copies 5/47 (§8 B-1)
5.2.2 | one_addsub_lg_x_minus | python | record | 70/70 admitted, 67 distinct answers
5.2.2 | one_addsub_lg_x_plus | python | record | 79/79 admitted, 70 distinct answers
5.2.2 | one_addsub_lg_zero_rhs | python | beside | §8 B-5: the right side is 0 on every draw (73/73), so the answer is a stated number or its negative
5.2.2 | one_addsub_lg_const_plus | python | record | 65/65 admitted, 62 distinct answers
5.2.2 | one_addsub_lg_const_minus | python | record | 66/66 admitted, 65 distinct answers
5.2.2 | one_addsub_lg_boundary | python | record | 45/47 admitted, 29 distinct answers; degenerate: structural copies 2/47 (§8 B-1)
5.2.3 | one_muldiv_sm_x_over_a | python | record | 46/70 admitted, 39 distinct answers; degenerate: structural copies 24/70 (§8 B-1)
5.2.3 | one_muldiv_sm_ax | python | record | 74/79 admitted, 52 distinct answers; degenerate: structural copies 5/79 (§8 B-1)
5.2.3 | one_muldiv_sm_unit | python | beside | §8 B-5: the coefficient is ±1 on every draw (73/73), so the answer is a stated number or its negative
5.2.3 | one_muldiv_sm_a_over_x | python | record | 48/65 admitted, 25 distinct answers; degenerate: structural copies 17/65 (§8 B-1)
5.2.3 | one_muldiv_sm_negative | python | record | 59/66 admitted, 42 distinct answers; degenerate: structural copies 7/66 (§8 B-1)
5.2.3 | one_muldiv_sm_boundary | python | record | 31/47 admitted, 10 distinct answers; degenerate: structural copies 16/47 (§8 B-1)
5.2.4 | one_muldiv_lg_x_over_a | python | record | 45/70 admitted, 34 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 25/70 draws (maintainer ruling W2)
5.2.4 | one_muldiv_lg_ax | python | record | 79/79 admitted, 47 distinct answers
5.2.4 | one_muldiv_lg_unit | python | beside | §8 B-5: the coefficient is ±1 on every draw (73/73), so the answer is a stated number or its negative
5.2.4 | one_muldiv_lg_a_over_x | python | record | 52/65 admitted, 39 distinct answers; degenerate: structural copies 13/65 (§8 B-1)
5.2.4 | one_muldiv_lg_negative | python | record | 66/66 admitted, 44 distinct answers
5.2.4 | one_muldiv_lg_boundary | python | record | 36/47 admitted, 13 distinct answers; degenerate: structural copies 8/47 (§8 B-1); answers concentrate at ±1,000 / 9,999 / 10,000 (§8 B-2); degenerate: a response numeral over 5 digits (the one-step cap), 3/47 draws (maintainer ruling W2)
5.3.1 | two_step_sm_negative_coeff | python | record | 81/81 admitted, 47 distinct answers
5.3.1 | two_step_sm_positive_coeff | python | record | 88/89 admitted, 54 distinct answers; degenerate: structural copies 1/89 (§8 B-1)
5.3.1 | two_step_sm_boundary | python | record | 79/79 admitted, 9 distinct answers
5.3.1 | two_step_sm_zero_const | python | record | 69/72 admitted, 45 distinct answers; degenerate: structural copies 3/72 (§8 B-1)
5.3.1 | two_step_sm_unit_coeff | python | record | 75/79 admitted, 53 distinct answers; degenerate: structural copies 4/79 (§8 B-1)
5.3.2 | two_step_lg_negative_coeff | python | record | 81/81 admitted, 37 distinct answers
5.3.2 | two_step_lg_positive_coeff | python | record | 89/89 admitted, 49 distinct answers
5.3.2 | two_step_lg_boundary | python | record | 79/79 admitted, 6 distinct answers; answers concentrate at ±1,000 / 9,999 / 10,000 (§8 B-2)
5.3.2 | two_step_lg_zero_const | python | record | 72/72 admitted, 47 distinct answers
5.3.2 | two_step_lg_unit_coeff | python | record | 79/79 admitted, 46 distinct answers
5.4.1 | both_sides_sm_net_negative | python | record | 81/81 admitted, 47 distinct answers
5.4.1 | both_sides_sm_net_positive | python | record | 89/89 admitted, 54 distinct answers
5.4.1 | both_sides_sm_boundary | python | record | 79/79 admitted, 9 distinct answers
5.4.1 | both_sides_sm_unit_net | python | record | 72/72 admitted, 46 distinct answers
5.4.1 | both_sides_sm_zero_const | python | record | 79/79 admitted, 53 distinct answers
5.4.2 | both_sides_lg_net_negative | python | record | 81/81 admitted, 46 distinct answers
5.4.2 | both_sides_lg_net_positive | python | record | 89/89 admitted, 55 distinct answers
5.4.2 | both_sides_lg_boundary | python | record | 79/79 admitted, 6 distinct answers; answers concentrate at ±1,000 / 9,999 / 10,000 (§8 B-2)
5.4.2 | both_sides_lg_unit_net | python | record | 72/72 admitted, 44 distinct answers
5.4.2 | both_sides_lg_zero_const | python | record | 79/79 admitted, 42 distinct answers
5.5.1 | distrib_sm_negative_offset | python | record | 64/70 admitted, 41 distinct answers; degenerate: structural copies 6/70 (§8 B-1)
5.5.1 | distrib_sm_positive_offset | python | record | 78/79 admitted, 49 distinct answers; degenerate: structural copies 1/79 (§8 B-1)
5.5.1 | distrib_sm_unit_factor | python | record | 70/73 admitted, 41 distinct answers; degenerate: structural copies 3/73 (§8 B-1)
5.5.1 | distrib_sm_negative_factor | python | record | 62/65 admitted, 39 distinct answers; degenerate: structural copies 3/65 (§8 B-1)
5.5.1 | distrib_sm_zero_offset | python | record | 64/66 admitted, 45 distinct answers; degenerate: structural copies 2/66 (§8 B-1)
5.5.1 | distrib_sm_boundary | python | record | 40/47 admitted, 9 distinct answers; degenerate: structural copies 7/47 (§8 B-1)
5.5.2 | distrib_lg_negative_offset | python | record | 70/70 admitted, 40 distinct answers
5.5.2 | distrib_lg_positive_offset | python | record | 79/79 admitted, 49 distinct answers
5.5.2 | distrib_lg_unit_factor | python | record | 73/73 admitted, 48 distinct answers
5.5.2 | distrib_lg_negative_factor | python | record | 65/65 admitted, 41 distinct answers
5.5.2 | distrib_lg_zero_offset | python | record | 66/66 admitted, 44 distinct answers
5.5.2 | distrib_lg_boundary | python | record | 47/47 admitted, 6 distinct answers; answers concentrate at ±1,000 / 9,999 / 10,000 (§8 B-2)
5.6.1 | mdist_single_sm | python | record | 400/400 admitted, 324 distinct answers
5.6.2 | mdist_single_lg_zero_inner | python | record | 72/81 admitted, 72 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 9/81 draws (maintainer ruling W2)
5.6.2 | mdist_single_lg | python | record | 82/89 admitted, 82 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 7/89 draws (maintainer ruling W2)
5.6.2 | mdist_single_lg_boundary_solution | python | record | 79/79 admitted, 6 distinct answers; answers concentrate at ±1,000 / 9,999 / 10,000 (§8 B-2)
5.6.2 | mdist_single_lg_zero_outer | python | record | 67/72 admitted, 67 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 5/72 draws (maintainer ruling W2)
5.6.2 | mdist_single_lg_negative_solution | python | record | 72/79 admitted, 72 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 7/79 draws (maintainer ruling W2)
5.6.3 | mdist_double_sm_mixed_offsets | python | record | 81/81 admitted, 47 distinct answers
5.6.3 | mdist_double_sm_positive_offsets | python | record | 88/89 admitted, 54 distinct answers; degenerate: structural copies 1/89 (§8 B-1)
5.6.3 | mdist_double_sm_boundary | python | record | 79/79 admitted, 9 distinct answers
5.6.3 | mdist_double_sm_negative_group | python | record | 72/72 admitted, 46 distinct answers
5.6.3 | mdist_double_sm_zero_offset | python | record | 77/79 admitted, 52 distinct answers; degenerate: structural copies 2/79 (§8 B-1)
5.6.4 | mdist_double_lg_mixed_offsets | python | record | 79/81 admitted, 42 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 2/81 draws (maintainer ruling W2)
5.6.4 | mdist_double_lg_positive_offsets | python | record | 89/89 admitted, 59 distinct answers
5.6.4 | mdist_double_lg_boundary | python | record | 79/79 admitted, 6 distinct answers; answers concentrate at ±1,000 / 9,999 / 10,000 (§8 B-2)
5.6.4 | mdist_double_lg_negative_group | python | record | 52/72 admitted, 25 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 20/72 draws (maintainer ruling W2)
5.6.4 | mdist_double_lg_zero_offset | python | record | 79/79 admitted, 54 distinct answers
5.7.1 | frac_coeff_negative | python | record | 70/70 admitted, 63 distinct answers
5.7.1 | frac_coeff_positive | python | record | 79/79 admitted, 73 distinct answers
5.7.1 | frac_coeff_const_first | python | record | 73/73 admitted, 65 distinct answers
5.7.1 | frac_coeff_zero_const | python | record | 65/65 admitted, 59 distinct answers
5.7.1 | frac_coeff_boundary_x | python | record | 66/66 admitted, 6 distinct answers; degenerate: `\frac{1}{d}x − 1 = 0` answers the stated d, held-out seed 1013 (none in seeds 1-400)
5.7.1 | frac_coeff_rhs_first | python | record | 47/47 admitted, 45 distinct answers
5.7.2 | dec_coeff_hundredths | python | record | 70/70 admitted, 32 distinct answers
5.7.2 | dec_coeff_tenths | python | record | 79/79 admitted, 53 distinct answers
5.7.2 | dec_coeff_boundary_x | python | record | 73/73 admitted, 18 distinct answers
5.7.2 | dec_coeff_negative | python | record | 65/65 admitted, 45 distinct answers
5.7.2 | dec_coeff_zero_const | python | record | 66/66 admitted, 51 distinct answers
5.7.2 | dec_coeff_rhs_first | python | record | 47/47 admitted, 36 distinct answers
```

## 2. Tool

`python` for every lane. Band 5 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 5.2.1 One-Step Add/Sub Small

```text
===== seed 1  tokens 87  answer '644'
Find the root of $x − 262 = 382$?
<|S|>
<|0|> $x − 262 = 382$
<|1|> $x = 382 + 262$
<|2|> $x = 644$
<|3|> $644 − 262 = 382$
<|/S|>
<|A|>
644
<|/A|>

===== seed 2  tokens 86  answer '99'
Solve for the unknown in $x + 754 = 853$?
<|S|>
<|0|> $x + 754 = 853$
<|1|> $x = 853 − 754$
<|2|> $x = 99$
<|3|> $99 + 754 = 853$
<|/S|>
<|A|>
99
<|/A|>
```

### 5.2.2 One-Step Add/Sub Large

```text
===== seed 1  tokens 115  answer '−9,271'
Find the root of $x − 7,365 = −16,636$?
<|S|>
<|0|> $x − 7,365 = −16,636$
<|1|> $x = −16,636 + 7,365$
<|2|> $x = −9,271$
<|3|> $−9,271 − 7,365 = −16,636$
<|/S|>
<|A|>
−9,271
<|/A|>

===== seed 2  tokens 118  answer '10,000'
Solve for the unknown in $x + 5,049 = 15,049$?
<|S|>
<|0|> $x + 5,049 = 15,049$
<|1|> $x = 15,049 − 5,049$
<|2|> $x = 10,000$
<|3|> $10,000 + 5,049 = 15,049$
<|/S|>
<|A|>
10,000
<|/A|>
```

### 5.2.3 One-Step Mul/Div Small

```text
===== seed 1  tokens 75  answer '20'
Find the root of $x ÷ 2 = 10$?
<|S|>
<|0|> $x ÷ 2 = 10$
<|1|> $x = 10 × 2$
<|2|> $x = 20$
<|3|> $20 ÷ 2 = 10$
<|/S|>
<|A|>
20
<|/A|>

===== seed 2  tokens 79  answer '88'
Solve for the unknown in $10x = 880$?
<|S|>
<|0|> $10x = 880$
<|1|> $x = 880 ÷ 10$
<|2|> $x = 88$
<|3|> $10 × 88 = 880$
<|/S|>
<|A|>
88
<|/A|>
```

### 5.2.4 One-Step Mul/Div Large

```text
===== seed 1  tokens 103  answer '98,000'
Find the root of $x ÷ 98 = 1,000$?
<|S|>
<|0|> $x ÷ 98 = 1,000$
<|1|> $x = 1,000 × 98$
<|2|> $x = 98,000$
<|3|> $98,000 ÷ 98 = 1,000$
<|/S|>
<|A|>
98,000
<|/A|>

===== seed 2  tokens 103  answer '−6,048'
Solve for the unknown in $10x = −60,480$?
<|S|>
<|0|> $10x = −60,480$
<|1|> $x = −60,480 ÷ 10$
<|2|> $x = −6,048$
<|3|> $10 × (−6,048) = −60,480$
<|/S|>
<|A|>
−6,048
<|/A|>
```

### 5.3.1 Two-Step Small

```text
===== seed 1  tokens 131  answer '644'
Find the root of $−5x − 10 = −3,230$?
<|S|>
<|0|> $−5x − 10 = −3,230$
<|1|> $−5x = −3,230 + 10$
<|2|> $−5x = −3,220$
<|3|> $x = −3,220 ÷ (−5)$
<|4|> $x = 644$
<|5|> $−3,220 − 10 = −3,230$
<|/S|>
<|A|>
644
<|/A|>

===== seed 2  tokens 130  answer '99'
Solve for the unknown in $12x + 21 = 1,209$?
<|S|>
<|0|> $12x + 21 = 1,209$
<|1|> $12x = 1,209 − 21$
<|2|> $12x = 1,188$
<|3|> $x = 1,188 ÷ 12$
<|4|> $x = 99$
<|5|> $1,188 + 21 = 1,209$
<|/S|>
<|A|>
99
<|/A|>
```

### 5.3.2 Two-Step Large

```text
===== seed 1  tokens 151  answer '1,000'
Find the root of $−98x − 100 = −98,100$?
<|S|>
<|0|> $−98x − 100 = −98,100$
<|1|> $−98x = −98,100 + 100$
<|2|> $−98x = −98,000$
<|3|> $x = −98,000 ÷ (−98)$
<|4|> $x = 1,000$
<|5|> $−98,000 − 100 = −98,100$
<|/S|>
<|A|>
1,000
<|/A|>

===== seed 2  tokens 102  answer '−6,048'
Solve for the unknown in $10x = −60,480$?
<|S|>
<|0|> $10x = −60,480$
<|1|> $x = −60,480 ÷ 10$
<|2|> $x = −6,048$
<|3|> $−60,480 + 0 = −60,480$
<|/S|>
<|A|>
−6,048
<|/A|>
```

### 5.4.1 Both Sides Small

```text
===== seed 1  tokens 135  answer '644'
Find the root of $2x − 10 = 7x − 3,230$?
<|S|>
<|0|> $2x − 10 = 7x − 3,230$
<|1|> $2x − 7x = −3,230 + 10$
<|2|> $−5x = −3,220$
<|3|> $x = −3,220 ÷ (−5)$
<|4|> $x = 644$
<|5|> $1,278 = 1,278$
<|/S|>
<|A|>
644
<|/A|>

===== seed 2  tokens 138  answer '99'
Solve for the unknown in $15x + 35 = 3x + 1,223$?
<|S|>
<|0|> $15x + 35 = 3x + 1,223$
<|1|> $15x − 3x = 1,223 − 35$
<|2|> $12x = 1,188$
<|3|> $x = 1,188 ÷ 12$
<|4|> $x = 99$
<|5|> $1,520 = 1,520$
<|/S|>
<|A|>
99
<|/A|>
```

### 5.4.2 Both Sides Large

```text
===== seed 1  tokens 150  answer '1,000'
Find the root of $37x − 222 = 40x − 3,222$?
<|S|>
<|0|> $37x − 222 = 40x − 3,222$
<|1|> $37x − 40x = −3,222 + 222$
<|2|> $−3x = −3,000$
<|3|> $x = −3,000 ÷ (−3)$
<|4|> $x = 1,000$
<|5|> $36,778 = 36,778$
<|/S|>
<|A|>
1,000
<|/A|>

===== seed 2  tokens 136  answer '1,000'
Solve for the unknown in $7x + 368 = x + 6,368$?
<|S|>
<|0|> $7x + 368 = x + 6,368$
<|1|> $7x − x = 6,368 − 368$
<|2|> $6x = 6,000$
<|3|> $x = 6,000 ÷ 6$
<|4|> $x = 1,000$
<|5|> $7,368 = 7,368$
<|/S|>
<|A|>
1,000
<|/A|>
```

### 5.5.1 Distribution Small

```text
===== seed 1  tokens 154  answer '644'
Find the root of $−5(x − 10) = −3,170$?
<|S|>
<|0|> $−5(x − 10) = −3,170$
<|1|> $−5x + 50 = −3,170$
<|2|> $−5x = −3,170 − 50$
<|3|> $−5x = −3,220$
<|4|> $x = −3,220 ÷ (−5)$
<|5|> $x = 644$
<|6|> $−5(644 − 10) = −3,170$
<|/S|>
<|A|>
644
<|/A|>

===== seed 2  tokens 150  answer '99'
Solve for the unknown in $12(x + 1) = 1,200$?
<|S|>
<|0|> $12(x + 1) = 1,200$
<|1|> $12x + 12 = 1,200$
<|2|> $12x = 1,200 − 12$
<|3|> $12x = 1,188$
<|4|> $x = 1,188 ÷ 12$
<|5|> $x = 99$
<|6|> $12(99 + 1) = 1,200$
<|/S|>
<|A|>
99
<|/A|>
```

### 5.5.2 Distribution Large

```text
===== seed 1  tokens 171  answer '1,920'
Find the root of $−49(x − 1) = −94,031$?
<|S|>
<|0|> $−49(x − 1) = −94,031$
<|1|> $−49x + 49 = −94,031$
<|2|> $−49x = −94,031 − 49$
<|3|> $−49x = −94,080$
<|4|> $x = −94,080 ÷ (−49)$
<|5|> $x = 1,920$
<|6|> $−49(1,920 − 1) = −94,031$
<|/S|>
<|A|>
1,920
<|/A|>

===== seed 2  tokens 173  answer '−6,048'
Solve for the unknown in $10(x + 89) = −59,590$?
<|S|>
<|0|> $10(x + 89) = −59,590$
<|1|> $10x + 890 = −59,590$
<|2|> $10x = −59,590 − 890$
<|3|> $10x = −60,480$
<|4|> $x = −60,480 ÷ 10$
<|5|> $x = −6,048$
<|6|> $10(−6,048 + 89) = −59,590$
<|/S|>
<|A|>
−6,048
<|/A|>
```

### 5.6.1 Multi-Dist Single Small

```text
===== seed 1  tokens 177  answer '736'
Find the root of $3(x − 4) − 35 = 2,161$?
<|S|>
<|0|> $3(x − 4) − 35 = 2,161$
<|1|> $3x − 12 − 35 = 2,161$
<|2|> $3x − 47 = 2,161$
<|3|> $3x = 2,161 + 47$
<|4|> $3x = 2,208$
<|5|> $x = 2,208 ÷ 3$
<|6|> $x = 736$
<|7|> $3(736 − 4) − 35 = 2,161$
<|/S|>
<|A|>
736
<|/A|>

===== seed 2  tokens 178  answer '942'
Solve for the unknown in $3(x − 15) − 4 = 2,777$?
<|S|>
<|0|> $3(x − 15) − 4 = 2,777$
<|1|> $3x − 45 − 4 = 2,777$
<|2|> $3x − 49 = 2,777$
<|3|> $3x = 2,777 + 49$
<|4|> $3x = 2,826$
<|5|> $x = 2,826 ÷ 3$
<|6|> $x = 942$
<|7|> $3(942 − 15) − 4 = 2,777$
<|/S|>
<|A|>
942
<|/A|>
```

### 5.6.2 Multi-Dist Single Large

```text
===== seed 1  tokens 206  answer '26,027'
Find the root of $38(x) + 736 = 989,762$?
<|S|>
<|0|> $38(x) + 736 = 989,762$
<|1|> $38x + 0 + 736 = 989,762$
<|2|> $38x + 736 = 989,762$
<|3|> $38x = 989,762 − 736$
<|4|> $38x = 989,026$
<|5|> $x = 989,026 ÷ 38$
<|6|> $x = 26,027$
<|7|> $38(26,027) + 736 = 989,762$
<|/S|>
<|A|>
26,027
<|/A|>

===== seed 2  tokens 214  answer '45,324'
Solve for the unknown in $7(x − 78) − 260 = 316,462$?
<|S|>
<|0|> $7(x − 78) − 260 = 316,462$
<|1|> $7x − 546 − 260 = 316,462$
<|2|> $7x − 806 = 316,462$
<|3|> $7x = 316,462 + 806$
<|4|> $7x = 317,268$
<|5|> $x = 317,268 ÷ 7$
<|6|> $x = 45,324$
<|7|> $7(45,324 − 78) − 260 = 316,462$
<|/S|>
<|A|>
45,324
<|/A|>
```

### 5.6.3 Multi-Dist Double Small

```text
===== seed 1  tokens 201  answer '644'
Find the root of $3(x + 10) + 6(x − 3) = 5,808$?
<|S|>
<|0|> $3(x + 10) + 6(x − 3) = 5,808$
<|1|> $3x + 30 + 6x − 18 = 5,808$
<|2|> $9x + 12 = 5,808$
<|3|> $9x = 5,808 − 12$
<|4|> $9x = 5,796$
<|5|> $x = 5,796 ÷ 9$
<|6|> $x = 644$
<|7|> $3(644 + 10) + 6(644 − 3) = 5,808$
<|/S|>
<|A|>
644
<|/A|>

===== seed 2  tokens 195  answer '99'
Solve for the unknown in $4(x + 1) + 6(x + 3) = 1,012$?
<|S|>
<|0|> $4(x + 1) + 6(x + 3) = 1,012$
<|1|> $4x + 4 + 6x + 18 = 1,012$
<|2|> $10x + 22 = 1,012$
<|3|> $10x = 1,012 − 22$
<|4|> $10x = 990$
<|5|> $x = 990 ÷ 10$
<|6|> $x = 99$
<|7|> $4(99 + 1) + 6(99 + 3) = 1,012$
<|/S|>
<|A|>
99
<|/A|>
```

### 5.6.4 Multi-Dist Double Large

```text
===== seed 1  tokens 246  answer '−14,759'
Find the root of $20(x + 10) + 4(x − 10) = −354,056$?
<|S|>
<|0|> $20(x + 10) + 4(x − 10) = −354,056$
<|1|> $20x + 200 + 4x − 40 = −354,056$
<|2|> $24x + 160 = −354,056$
<|3|> $24x = −354,056 − 160$
<|4|> $24x = −354,216$
<|5|> $x = −354,216 ÷ 24$
<|6|> $x = −14,759$
<|7|> $20(−14,759 + 10) + 4(−14,759 − 10) = −354,056$
<|/S|>
<|A|>
−14,759
<|/A|>

===== seed 2  tokens 233  answer '33,975'
Solve for the unknown in $4(x + 1) + 4(x + 35) = 271,944$?
<|S|>
<|0|> $4(x + 1) + 4(x + 35) = 271,944$
<|1|> $4x + 4 + 4x + 140 = 271,944$
<|2|> $8x + 144 = 271,944$
<|3|> $8x = 271,944 − 144$
<|4|> $8x = 271,800$
<|5|> $x = 271,800 ÷ 8$
<|6|> $x = 33,975$
<|7|> $4(33,975 + 1) + 4(33,975 + 35) = 271,944$
<|/S|>
<|A|>
33,975
<|/A|>
```

### 5.7.1 Fraction Coefficients

```text
===== seed 1  tokens 173  answer '693'
Find the root of $\frac{-10}{3}x + 1 = −2,309$?
<|S|>
<|0|> $\frac{-10}{3}x + 1 = −2,309$
<|1|> $\frac{-10}{3}x = −2,309 − 1$
<|2|> $\frac{-10}{3}x = −2,310$
<|3|> $x = −2,310 × \frac{3}{-10}$
<|4|> $x = \frac{−6,930}{-10}$
<|5|> $x = 693$
<|6|> $-2310 + 1 = −2,309$
<|/S|>
<|A|>
693
<|/A|>

===== seed 2  tokens 152  answer '750'
Solve for the unknown in $\frac{1}{10}x + 64 = 139$?
<|S|>
<|0|> $\frac{1}{10}x + 64 = 139$
<|1|> $\frac{1}{10}x = 139 − 64$
<|2|> $\frac{1}{10}x = 75$
<|3|> $x = 75 × \frac{10}{1}$
<|4|> $x = \frac{750}{1}$
<|5|> $x = 750$
<|6|> $75 + 64 = 139$
<|/S|>
<|A|>
750
<|/A|>
```

### 5.7.2 Decimal Coefficients

```text
===== seed 1  tokens 149  answer '500'
Find the root of $0.18x − 222 = −132$?
<|S|>
<|0|> $0.18x − 222 = −132$
<|1|> $0.18x = −132 + 222$
<|2|> $0.18x = 90$
<|3|> $× 100 → 18x = 9,000$
<|4|> $x = 9,000 ÷ 18$
<|5|> $x = 500$
<|6|> $90 − 222 = −132$
<|/S|>
<|A|>
500
<|/A|>

===== seed 2  tokens 158  answer '860'
Solve for the unknown in $2.3x + 10 = 1,988$?
<|S|>
<|0|> $2.3x + 10 = 1,988$
<|1|> $2.3x = 1,988 − 10$
<|2|> $2.3x = 1,978$
<|3|> $× 10 → 23x = 19,780$
<|4|> $x = 19,780 ÷ 23$
<|5|> $x = 860$
<|6|> $1,978 + 10 = 1,988$
<|/S|>
<|A|>
860
<|/A|>
```


## 4. Instance and IR

```text
x      : symbol                    the unknown; always `x` in these substages
lhs    := <expression in x>        the question's left side, literals inlined
rhs    := <expression or integer>  the question's right side
root   := sym solve(lhs = rhs, x)  one element (the coefficient of x is nonzero)
answer_type = int                  comparator type `int` (STYLE.md §7)
```

Where the values are: each generator draws the solution first and builds the
equation around it (see the class lines in §1). To emit IR it exposes the two
sides as expressions; the program transcribes them.

## 5. Tool records

Every program states the question's equation with `sympy.Eq(<left>, <right>)`
and prints `sympy.solve(…, x)[0]`, the one solution. The left and right sides
are the question's expressions, transcribed by STYLE.md §4.3: implicit products
become `*`, `÷` becomes `/` (the operand is the sympy symbol `x`, so no
`int / int` occurs), `\frac{p}{q}` becomes `sympy.Rational(p, q)` unreduced, a
decimal `0.18` becomes `sympy.Rational('0.18')`, and the question's redundant
parentheses around `x` (`38(x)`) are dropped by the canonical printer. The
operands keep the question's order. The program performs none of the hand
algorithm (no inverse operation, no distribution, no collecting of terms).

`[0]` selects the solution: a linear equation with a nonzero coefficient of
`x` has exactly one, so the list `sympy.solve` returns has one element. Printing
the element keeps the comparator type `int`, whose reader accepts a numeral
only (REVIEW-2 M-7); printing the list would need type `set`, whose reader
evaluates expressions, so a guess `382 + 262` would read as `644`.

`@k` carries the question's binary `+` or `−`; a number's sign stays with it
(`sN`). A template per expression shape, as in the substitution file. One record
per `record` lane: its largest admitted record over seeds 1-400. A beside lane
sits in the block of its template group and carries one exemplar, filled by
the block's templates.
### 5.2.1 One-Step Add/Sub Small

Largest admitted record of seeds 1-400: seed 108, 78 tokens.

```lane
stage: 5.2.1
lane: one_addsub_sm_boundary one_addsub_sm_const_minus one_addsub_sm_const_plus one_addsub_sm_x_minus one_addsub_sm_x_plus one_addsub_sm_zero_rhs
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+ [−-] x = 0\$', q) or search(r'\$x [−-] [−-]?[\d,.]+ = 0\$', q) or search(r'\$[−-]?[\d,.]+ \+ x = 0\$', q) or search(r'\$x \+ 1 = 0\$', q) or search(r'\$x \+ [−-]?[\d,.]+ = 0\$', q) or search(r'\$x [−-] 1 = 0\$', q) or search(r'\$1 [−-] x = 0\$', q)
op: solve_for(m1, v1)
```

```record
stage: 5.2.1
lane: one_addsub_sm_boundary
seed: 219
source: sampler
tool: python
kind: value
tokens: 78
---
Solve for the unknown in $x + 999 = 1,098$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x + 999, 1098), x)[0])
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 5.2.1
lane: one_addsub_sm_const_minus
seed: 189
source: sampler
tool: python
kind: value
tokens: 70
---
Find the root of $999 − x = 1,436$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(999 - x - 1436, x)[0])
<|/tool|>
<|A|>−437<|/A|><|endoftext|>
```

```record
stage: 5.2.1
lane: one_addsub_sm_const_plus
seed: 374
source: sampler
tool: python
kind: value
tokens: 77
---
Solve for the unknown in $135 + x = 1,134$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(135 + x, 1134), x)[0])
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```record
stage: 5.2.1
lane: one_addsub_sm_x_minus
seed: 108
source: sampler
tool: python
kind: value
tokens: 78
---
Determine the unknown in $x − 395 = −1,221$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x - 395, -1221), x)[0])
<|/tool|>
<|A|>−826<|/A|><|endoftext|>
```

```record
stage: 5.2.1
lane: one_addsub_sm_x_plus
seed: 70
source: sampler
tool: python
kind: value
tokens: 69
---
Find all solutions to $x + 330 = 230$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x + 330 - 230, x)[0])
<|/tool|>
<|A|>−100<|/A|><|endoftext|>
```

```record
stage: 5.2.1
lane: one_addsub_sm_zero_rhs
seed: 5
source: beside
tool: python
kind: value
note: §8 B-5: every old draw has right side 0, so the answer is ± a stated number; the sibling draws a nonzero right side (0 changed to 45)
tokens: 62
---
Solve $x + 99 = 45$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x + 99 - 45, x)[0])
<|/tool|>
<|A|>−54<|/A|><|endoftext|>
```

### 5.2.2 One-Step Add/Sub Large

Largest admitted record of seeds 1-400: seed 367, 89 tokens.

```lane
stage: 5.2.2
lane: one_addsub_lg_boundary one_addsub_lg_const_minus one_addsub_lg_const_plus one_addsub_lg_x_minus one_addsub_lg_x_plus one_addsub_lg_zero_rhs
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+ [−-] x = 0\$', q) or search(r'\$x \+ [−-]?[\d,.]+ = 0\$', q) or search(r'\$[−-]?[\d,.]+ \+ x = 0\$', q) or search(r'\$x [−-] [−-]?[\d,.]+ = 0\$', q)
op: solve_for(m1, v1)
```

```record
stage: 5.2.2
lane: one_addsub_lg_boundary
seed: 219
source: sampler
tool: python
kind: value
tokens: 88
---
Solve for the unknown in $x + 1,000 = −69,121$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x + 1000, -69121), x)[0])
<|/tool|>
<|A|>−70,121<|/A|><|endoftext|>
```

```record
stage: 5.2.2
lane: one_addsub_lg_const_minus
seed: 99
source: sampler
tool: python
kind: value
tokens: 84
---
Find the solution to $9,999 − x = 89,568$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(9999 - x, 89568), x)[0])
<|/tool|>
<|A|>−79,569<|/A|><|endoftext|>
```

```record
stage: 5.2.2
lane: one_addsub_lg_const_plus
seed: 71
source: sampler
tool: python
kind: value
tokens: 77
---
Solve for the unknown in $9,999 + x = 7,888$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(9999 + x - 7888, x)[0])
<|/tool|>
<|A|>−2,111<|/A|><|endoftext|>
```

```record
stage: 5.2.2
lane: one_addsub_lg_x_minus
seed: 8
source: sampler
tool: python
kind: value
tokens: 88
---
Solve for the unknown in $x − 1,396 = −51,596$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x - 1396, -51596), x)[0])
<|/tool|>
<|A|>−50,200<|/A|><|endoftext|>
```

```record
stage: 5.2.2
lane: one_addsub_lg_x_plus
seed: 160
source: sampler
tool: python
kind: value
tokens: 86
---
Find every solution of $x + 8,575 = −44,784$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x + 8575, -44784), x)[0])
<|/tool|>
<|A|>−53,359<|/A|><|endoftext|>
```

```record
stage: 5.2.2
lane: one_addsub_lg_zero_rhs
seed: 5
source: beside
tool: python
kind: value
note: §8 B-5: every old draw has right side 0, so the answer is ± a stated number; the sibling draws a nonzero right side (0 changed to 12,408)
tokens: 86
---
Solve $x + 47,993 = 12,408$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x + 47993, 12408), x)[0])
<|/tool|>
<|A|>−35,585<|/A|><|endoftext|>
```

```record
stage: 5.2.2
lane: one_addsub_lg_x_plus
seed: 367
source: sampler
tool: python
kind: value
tokens: 89
---
Solve for the unknown in $x + 9,999 = 101,700$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x + 9999, 101700), x)[0])
<|/tool|>
<|A|>91,701<|/A|><|endoftext|>
```

### 5.2.3 One-Step Mul/Div Small

Largest admitted record of seeds 1-400: seed 223, 78 tokens.

```lane
stage: 5.2.3
lane: one_muldiv_sm_a_over_x one_muldiv_sm_ax one_muldiv_sm_boundary one_muldiv_sm_negative one_muldiv_sm_unit one_muldiv_sm_x_over_a
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+x = 0\$', q) or search(r'\$[−-]?[\d,.]+ ÷ x = 1\$', q) or search(r'\$x ÷ [−-]?[\d,.]+ = 1\$', q) or search(r'\$1 ÷ x = 1\$', q) or search(r'\$x ÷ [−-]?[\d,.]+ = 0\$', q) or search(r'\$[−-]?[\d,.]+ ÷ x = [−-]1\$', q) or search(r'\$x ÷ [−-]?[\d,.]+ = [−-]1\$', q) or search(r'\$[−-]1 ÷ x = [−-]1\$', q)
op: solve_for(m1, v1)
```

```record
stage: 5.2.3
lane: one_muldiv_sm_a_over_x
seed: 223
source: sampler
tool: python
kind: value
tokens: 78
---
Determine the solution of $−1,089 ÷ x = −11$?
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(-1089 / x, -11), x)[0])
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 5.2.3
lane: one_muldiv_sm_ax
seed: 70
source: sampler
tool: python
kind: value
tokens: 69
---
Find all solutions to $10x = −180$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(10 * x, -180), x)[0])
<|/tool|>
<|A|>−18<|/A|><|endoftext|>
```

```record
stage: 5.2.3
lane: one_muldiv_sm_boundary
seed: 244
source: sampler
tool: python
kind: value
tokens: 74
---
Solve for the unknown in $x ÷ 10 = −10$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x / 10, -10), x)[0])
<|/tool|>
<|A|>−100<|/A|><|endoftext|>
```

```record
stage: 5.2.3
lane: one_muldiv_sm_negative
seed: 159
source: sampler
tool: python
kind: value
tokens: 68
---
Find all solutions to $−10x = 1,000$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(-10 * x - 1000, x)[0])
<|/tool|>
<|A|>−100<|/A|><|endoftext|>
```

```record
stage: 5.2.3
lane: one_muldiv_sm_unit
seed: 5
source: beside
tool: python
kind: value
note: §8 B-5: every old draw has coefficient ±1, so the answer is ± a stated number; the sibling draws |a| ≥ 2 (1 changed to 17)
tokens: 60
---
Solve $17x = 629$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(17 * x - 629, x)[0])
<|/tool|>
<|A|>37<|/A|><|endoftext|>
```

```record
stage: 5.2.3
lane: one_muldiv_sm_x_over_a
seed: 8
source: sampler
tool: python
kind: value
tokens: 67
---
Solve for the unknown in $x ÷ 10 = 99$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x / 10 - 99, x)[0])
<|/tool|>
<|A|>990<|/A|><|endoftext|>
```

```record
stage: 5.2.3
lane: one_muldiv_sm_x_over_a
seed: 216
source: sampler
tool: python
kind: value
tokens: 75
---
Work out the solution to $x ÷ 12 = −95$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x / 12, -95), x)[0])
<|/tool|>
<|A|>−1,140<|/A|><|endoftext|>
```

### 5.2.4 One-Step Mul/Div Large

Largest admitted record of seeds 1-400: seed 374, 92 tokens.

```lane
stage: 5.2.4
lane: one_muldiv_lg_a_over_x one_muldiv_lg_ax one_muldiv_lg_boundary one_muldiv_lg_negative one_muldiv_lg_unit one_muldiv_lg_x_over_a
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+ ÷ x = [−-]1\$', q) or search(r'\$[−-]?[\d,.]+ ÷ x = 1\$', q)
degenerate: (search('x ÷', q) and n[0] * n[1] >= 100000) or (not search('x ÷', q) and n[1] >= 100000 * gcd(n[0], n[1]))
op: solve_for(m1, v1)
```

```record
stage: 5.2.4
lane: one_muldiv_lg_a_over_x
seed: 374
source: sampler
tool: python
kind: value
tokens: 92
---
Solve for the unknown in $−1,201,200 ÷ x = 66$?
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(-1201200 / x, 66), x)[0])
<|/tool|>
<|A|>−18,200<|/A|><|endoftext|>
```

```record
stage: 5.2.4
lane: one_muldiv_lg_ax
seed: 28
source: sampler
tool: python
kind: value
tokens: 79
---
Solve for the unknown in $70x = −76,370$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(70 * x, -76370), x)[0])
<|/tool|>
<|A|>−1,091<|/A|><|endoftext|>
```

```record
stage: 5.2.4
lane: one_muldiv_lg_boundary
seed: 282
source: sampler
tool: python
kind: value
tokens: 82
---
Find all solutions to $9,899,901 ÷ x = 99$?
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(9899901 / x - 99, x)[0])
<|/tool|>
<|A|>99,999<|/A|><|endoftext|>
```

```record
stage: 5.2.4
lane: one_muldiv_lg_negative
seed: 251
source: sampler
tool: python
kind: value
tokens: 72
---
Determine the value in $−94x = 99,452$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(-94 * x - 99452, x)[0])
<|/tool|>
<|A|>−1,058<|/A|><|endoftext|>
```

```record
stage: 5.2.4
lane: one_muldiv_lg_unit
seed: 5
source: beside
tool: python
kind: value
note: §8 B-5: every old draw has coefficient ±1, so the answer is ± a stated number; the sibling draws |a| ≥ 2 (1 changed to 2)
tokens: 67
---
Solve $2x = 91,498$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(2 * x - 91498, x)[0])
<|/tool|>
<|A|>45,749<|/A|><|endoftext|>
```

```record
stage: 5.2.4
lane: one_muldiv_lg_x_over_a
seed: 8
source: sampler
tool: python
kind: value
tokens: 82
---
Solve for the unknown in $x ÷ 10 = −1,000$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x / 10, -1000), x)[0])
<|/tool|>
<|A|>−10,000<|/A|><|endoftext|>
```

### 5.3.1 Two-Step Small

Largest admitted record of seeds 1-400: seed 230, 83 tokens.

```lane
stage: 5.3.1
lane: two_step_sm_boundary two_step_sm_negative_coeff two_step_sm_positive_coeff two_step_sm_zero_const
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+x = 0\$', q)
op: solve_for(m1, v1)
```

```record
stage: 5.3.1
lane: two_step_sm_boundary
seed: 155
source: sampler
tool: python
kind: value
tokens: 76
---
Find all solutions to $10x + 99 = 10,089$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(10 * x + 99 - 10089, x)[0])
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```record
stage: 5.3.1
lane: two_step_sm_negative_coeff
seed: 230
source: sampler
tool: python
kind: value
tokens: 83
---
Determine the value in $−10x − 25 = −10,015$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-10 * x - 25, -10015), x)[0])
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```record
stage: 5.3.1
lane: two_step_sm_positive_coeff
seed: 160
source: sampler
tool: python
kind: value
tokens: 81
---
Find every solution of $10x + 34 = −1,776$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(10 * x + 34, -1776), x)[0])
<|/tool|>
<|A|>−181<|/A|><|endoftext|>
```

```record
stage: 5.3.1
lane: two_step_sm_zero_const
seed: 278
source: sampler
tool: python
kind: value
tokens: 74
---
What value satisfies $11x = −10,076$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(11 * x, -10076), x)[0])
<|/tool|>
<|A|>−916<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 65, 76 tokens.

```lane
stage: 5.3.1
lane: two_step_sm_unit_coeff
tool: python
type: int
degenerate: search(r'\$x [−-] [−-]?[\d,.]+ = 0\$', q) or search(r'\$x \+ [−-]?[\d,.]+ = 0\$', q) or search(r'\$[−-]x [−-] 1 = 0\$', q) or search(r'\$[−-]?[\d,.]+ \+ [−-]x = 0\$', q)
exclude: search(r'[+−-] [−-]x', q)
op: solve_for(m1, v1)
```

```record
stage: 5.3.1
lane: two_step_sm_unit_coeff
seed: 189
source: sampler
tool: python
kind: value
tokens: 68
---
Find the root of $−x − 70 = 367$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(-x - 70 - 367, x)[0])
<|/tool|>
<|A|>−437<|/A|><|endoftext|>
```

```record
stage: 5.3.1
lane: two_step_sm_unit_coeff
seed: 12
source: sampler
tool: python
kind: value
tokens: 70
---
Work out the solution to $x + 62 = 1,061$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x + 62 - 1061, x)[0])
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```record
stage: 5.3.1
lane: two_step_sm_unit_coeff
seed: 65
source: sampler
tool: python
kind: value
tokens: 76
---
Find every solution of $−x − 10 = −1,009$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-x - 10, -1009), x)[0])
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

### 5.3.2 Two-Step Large

Largest admitted record of seeds 1-400: seed 28, 89 tokens.

```lane
stage: 5.3.2
lane: two_step_lg_boundary two_step_lg_negative_coeff two_step_lg_positive_coeff two_step_lg_zero_const
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.3.2
lane: two_step_lg_boundary
seed: 161
source: sampler
tool: python
kind: value
tokens: 86
---
Find the solution to $2x − 100 = −20,100$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(2 * x - 100, -20100), x)[0])
<|/tool|>
<|A|>−10,000<|/A|><|endoftext|>
```

```record
stage: 5.3.2
lane: two_step_lg_negative_coeff
seed: 107
source: sampler
tool: python
kind: value
tokens: 89
---
Find all solutions to $−99x − 960 = −100,950$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-99 * x - 960, -100950), x)[0])
<|/tool|>
<|A|>1,010<|/A|><|endoftext|>
```

```record
stage: 5.3.2
lane: two_step_lg_positive_coeff
seed: 28
source: sampler
tool: python
kind: value
tokens: 89
---
Solve for the unknown in $70x + 564 = −75,806$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(70 * x + 564, -75806), x)[0])
<|/tool|>
<|A|>−1,091<|/A|><|endoftext|>
```

```record
stage: 5.3.2
lane: two_step_lg_zero_const
seed: 374
source: sampler
tool: python
kind: value
tokens: 79
---
Solve for the unknown in $99x = −99,198$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(99 * x, -99198), x)[0])
<|/tool|>
<|A|>−1,002<|/A|><|endoftext|>
```

```record
stage: 5.3.2
lane: two_step_lg_boundary
seed: 81
source: sampler
tool: python
kind: value
tokens: 84
---
Solve for the unknown in $10x + 100 = 100,090$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(10 * x + 100 - 100090, x)[0])
<|/tool|>
<|A|>9,999<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 83, 85 tokens.

```lane
stage: 5.3.2
lane: two_step_lg_unit_coeff
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.3.2
lane: two_step_lg_unit_coeff
seed: 247
source: sampler
tool: python
kind: value
tokens: 78
---
Find all solutions to $x + 273 = 100,272$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x + 273 - 100272, x)[0])
<|/tool|>
<|A|>99,999<|/A|><|endoftext|>
```

```record
stage: 5.3.2
lane: two_step_lg_unit_coeff
seed: 291
source: sampler
tool: python
kind: value
tokens: 80
---
Find the solution to $−x + 529 = 100,528$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(-x + 529 - 100528, x)[0])
<|/tool|>
<|A|>−99,999<|/A|><|endoftext|>
```

```record
stage: 5.3.2
lane: two_step_lg_unit_coeff
seed: 83
source: sampler
tool: python
kind: value
tokens: 85
---
Find every solution of $x − 565 = −100,564$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x - 565, -100564), x)[0])
<|/tool|>
<|A|>−99,999<|/A|><|endoftext|>
```

### 5.4.1 Both Sides Small

Largest admitted record of seeds 1-400: seed 374, 93 tokens.

```lane
stage: 5.4.1
lane: both_sides_sm_boundary both_sides_sm_net_negative both_sides_sm_net_positive both_sides_sm_unit_net both_sides_sm_zero_const
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.4.1
lane: both_sides_sm_boundary
seed: 74
source: sampler
tool: python
kind: value
tokens: 89
---
Determine the value in $15x − 1 = 2x + 12,986$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(15 * x - 1, 2 * x + 12986), x)[0])
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```record
stage: 5.4.1
lane: both_sides_sm_net_negative
seed: 107
source: sampler
tool: python
kind: value
tokens: 91
---
Find all solutions to $12x − 11 = 16x − 2,291$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(12 * x - 11, 16 * x - 2291), x)[0])
<|/tool|>
<|A|>570<|/A|><|endoftext|>
```

```record
stage: 5.4.1
lane: both_sides_sm_net_positive
seed: 2
source: sampler
tool: python
kind: value
tokens: 84
---
Solve for the unknown in $15x + 35 = 3x + 1,223$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(15 * x + 35 - (3 * x + 1223), x)[0])
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 5.4.1
lane: both_sides_sm_unit_net
seed: 374
source: sampler
tool: python
kind: value
tokens: 93
---
Solve for the unknown in $12x − 10 = 13x − 1,009$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(12 * x - 10, 13 * x - 1009), x)[0])
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```record
stage: 5.4.1
lane: both_sides_sm_zero_const
seed: 376
source: sampler
tool: python
kind: value
tokens: 77
---
Work out the solution to $12x = 9x − 2,001$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(12 * x - (9 * x - 2001), x)[0])
<|/tool|>
<|A|>−667<|/A|><|endoftext|>
```

### 5.4.2 Both Sides Large

Largest admitted record of seeds 1-400: seed 308, 100 tokens.

```lane
stage: 5.4.2
lane: both_sides_lg_boundary both_sides_lg_net_negative both_sides_lg_net_positive both_sides_lg_unit_net both_sides_lg_zero_const
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.4.2
lane: both_sides_lg_boundary
seed: 129
source: sampler
tool: python
kind: value
tokens: 92
---
Find every solution of $52x + 100 = 34x − 17,900$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(52 * x + 100 - (34 * x - 17900), x)[0])
<|/tool|>
<|A|>−1,000<|/A|><|endoftext|>
```

```record
stage: 5.4.2
lane: both_sides_lg_net_negative
seed: 308
source: sampler
tool: python
kind: value
tokens: 100
---
Find every solution of $10x − 100 = 36x + 259,874$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(10 * x - 100, 36 * x + 259874), x)[0])
<|/tool|>
<|A|>−9,999<|/A|><|endoftext|>
```

```record
stage: 5.4.2
lane: both_sides_lg_net_positive
seed: 160
source: sampler
tool: python
kind: value
tokens: 91
---
Find every solution of $34x + 104 = 22x + 12,104$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(34 * x + 104 - (22 * x + 12104), x)[0])
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```record
stage: 5.4.2
lane: both_sides_lg_unit_net
seed: 71
source: sampler
tool: python
kind: value
tokens: 91
---
Solve for the unknown in $32x − 460 = 33x − 1,460$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(32 * x - 460 - (33 * x - 1460), x)[0])
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```record
stage: 5.4.2
lane: both_sides_lg_zero_const
seed: 251
source: sampler
tool: python
kind: value
tokens: 81
---
Determine the value in $44x = 25x + 41,819$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(44 * x - (25 * x + 41819), x)[0])
<|/tool|>
<|A|>2,201<|/A|><|endoftext|>
```

```record
stage: 5.4.2
lane: both_sides_lg_net_negative
seed: 319
source: sampler
tool: python
kind: value
tokens: 95
---
Determine the value in $3x − 280 = 54x − 1,356,676$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(3 * x - 280 - (54 * x - 1356676), x)[0])
<|/tool|>
<|A|>26,596<|/A|><|endoftext|>
```

### 5.5.1 Distribution Small

Largest admitted record of seeds 1-400: seed 59, 87 tokens.

```lane
stage: 5.5.1
lane: distrib_sm_boundary distrib_sm_negative_factor distrib_sm_negative_offset distrib_sm_positive_offset distrib_sm_unit_factor
tool: python
type: int
degenerate: search(r'\$1\(x \+ [−-]?[\d,.]+\) = 0\$', q) or search(r'\$[−-]?[\d,.]+\(x \+ 1\) = 0\$', q) or search(r'\$[−-]?[\d,.]+\(x [−-] [−-]?[\d,.]+\) = 0\$', q) or search(r'\$[−-]1\(x [−-] [−-]?[\d,.]+\) = 0\$', q) or search(r'\$[−-]?[\d,.]+\(x [−-] 1\) = 0\$', q) or search(r'\$[−-]?[\d,.]+\(x \+ [−-]?[\d,.]+\) = 0\$', q) or search(r'\$[−-]1\(x \+ [−-]?[\d,.]+\) = 0\$', q) or search(r'\$1\(x [−-] [−-]?[\d,.]+\) = 0\$', q) or search(r'\$[−-]1\(x \+ 1\) = 0\$', q) or search(r'\$1\(x \+ 1\) = 0\$', q)
op: solve_for(m1, v1)
```

```record
stage: 5.5.1
lane: distrib_sm_boundary
seed: 376
source: sampler
tool: python
kind: value
tokens: 84
---
Work out the solution to $10(x + 10) = 1,100$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(10 * (x + 10), 1100), x)[0])
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 5.5.1
lane: distrib_sm_negative_factor
seed: 16
source: sampler
tool: python
kind: value
tokens: 85
---
Find the root of $−10(x − 10) = 4,260$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-10 * (x - 10), 4260), x)[0])
<|/tool|>
<|A|>−416<|/A|><|endoftext|>
```

```record
stage: 5.5.1
lane: distrib_sm_negative_offset
seed: 59
source: sampler
tool: python
kind: value
tokens: 87
---
Solve for the unknown in $−10(x − 19) = 1,190$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-10 * (x - 19), 1190), x)[0])
<|/tool|>
<|A|>−100<|/A|><|endoftext|>
```

```record
stage: 5.5.1
lane: distrib_sm_positive_offset
seed: 160
source: sampler
tool: python
kind: value
tokens: 84
---
Find every solution of $10(x + 13) = −1,680$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(10 * (x + 13), -1680), x)[0])
<|/tool|>
<|A|>−181<|/A|><|endoftext|>
```

```record
stage: 5.5.1
lane: distrib_sm_unit_factor
seed: 157
source: sampler
tool: python
kind: value
tokens: 75
---
Determine the value in $−1(x + 10) = 661$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(-1 * (x + 10) - 661, x)[0])
<|/tool|>
<|A|>−671<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 88, 77 tokens.

```lane
stage: 5.5.1
lane: distrib_sm_zero_offset
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+\(x\) = 0\$', q)
op: solve_for(m1, v1)
```

```record
stage: 5.5.1
lane: distrib_sm_zero_offset
seed: 145
source: sampler
tool: python
kind: value
tokens: 75
---
Find all solutions to $10(x) = −9,960$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(10 * x, -9960), x)[0])
<|/tool|>
<|A|>−996<|/A|><|endoftext|>
```

```record
stage: 5.5.1
lane: distrib_sm_zero_offset
seed: 88
source: sampler
tool: python
kind: value
tokens: 77
---
Solve for the unknown in $11(x) = −3,498$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(11 * x, -3498), x)[0])
<|/tool|>
<|A|>−318<|/A|><|endoftext|>
```

### 5.5.2 Distribution Large

Largest admitted record of seeds 1-400: seed 244, 92 tokens.

```lane
stage: 5.5.2
lane: distrib_lg_boundary distrib_lg_negative_factor distrib_lg_negative_offset distrib_lg_positive_offset distrib_lg_unit_factor
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.5.2
lane: distrib_lg_boundary
seed: 376
source: sampler
tool: python
kind: value
tokens: 91
---
Work out the solution to $10(x − 10) = −100,090$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(10 * (x - 10), -100090), x)[0])
<|/tool|>
<|A|>−9,999<|/A|><|endoftext|>
```

```record
stage: 5.5.2
lane: distrib_lg_negative_factor
seed: 45
source: sampler
tool: python
kind: value
tokens: 86
---
Determine the unknown in $−10(x − 10) = 100,090$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(-10 * (x - 10) - 100090, x)[0])
<|/tool|>
<|A|>−9,999<|/A|><|endoftext|>
```

```record
stage: 5.5.2
lane: distrib_lg_negative_offset
seed: 308
source: sampler
tool: python
kind: value
tokens: 91
---
Find every solution of $−10(x − 99) = 100,980$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-10 * (x - 99), 100980), x)[0])
<|/tool|>
<|A|>−9,999<|/A|><|endoftext|>
```

```record
stage: 5.5.2
lane: distrib_lg_positive_offset
seed: 70
source: sampler
tool: python
kind: value
tokens: 82
---
Find all solutions to $10(x + 17) = 35,500$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(10 * (x + 17) - 35500, x)[0])
<|/tool|>
<|A|>3,533<|/A|><|endoftext|>
```

```record
stage: 5.5.2
lane: distrib_lg_unit_factor
seed: 161
source: sampler
tool: python
kind: value
tokens: 87
---
Find the solution to $−1(x − 41) = −84,433$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-1 * (x - 41), -84433), x)[0])
<|/tool|>
<|A|>84,474<|/A|><|endoftext|>
```

```record
stage: 5.5.2
lane: distrib_lg_boundary
seed: 244
source: sampler
tool: python
kind: value
tokens: 92
---
Solve for the unknown in $10(x − 10) = −100,090$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(10 * (x - 10), -100090), x)[0])
<|/tool|>
<|A|>−9,999<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 88, 81 tokens.

```lane
stage: 5.5.2
lane: distrib_lg_zero_offset
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.5.2
lane: distrib_lg_zero_offset
seed: 251
source: sampler
tool: python
kind: value
tokens: 79
---
Determine the value in $47(x) = −90,945$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(47 * x, -90945), x)[0])
<|/tool|>
<|A|>−1,935<|/A|><|endoftext|>
```

```record
stage: 5.5.2
lane: distrib_lg_zero_offset
seed: 88
source: sampler
tool: python
kind: value
tokens: 81
---
Solve for the unknown in $22(x) = −78,364$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(22 * x, -78364), x)[0])
<|/tool|>
<|A|>−3,562<|/A|><|endoftext|>
```

### 5.6.1 Multi-Dist Single Small

Largest admitted record of seeds 1-400: seed 250, 95 tokens.

```lane
stage: 5.6.1
lane: mdist_single_sm
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.6.1
lane: mdist_single_sm
seed: 250
source: sampler
tool: python
kind: value
tokens: 95
---
Determine the solution of $12(x − 16) + 40 = −11,084$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(12 * (x - 16) + 40, -11084), x)[0])
<|/tool|>
<|A|>−911<|/A|><|endoftext|>
```

### 5.6.2 Multi-Dist Single Large

Largest admitted record of seeds 1-400: seed 88, 104 tokens.

```lane
stage: 5.6.2
lane: mdist_single_lg mdist_single_lg_boundary_solution mdist_single_lg_negative_solution mdist_single_lg_zero_inner mdist_single_lg_zero_outer
tool: python
type: int
degenerate: abs((1 - 2 * search('= −', q)) * n[-1] - (1 - 2 * search('\\) − ', q)) * n[-2] - search('x [+−] \\d', q) * (1 - 2 * search('x − ', q)) * n[0] * n[1]) >= 100000 * n[0]
op: solve_for(m1, v1)
```

```record
stage: 5.6.2
lane: mdist_single_lg
seed: 336
source: sampler
tool: python
kind: value
tokens: 103
---
Solve for the unknown in $49(x + 37) + 874 = −359,129$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(49 * (x + 37) + 874, -359129), x)[0])
<|/tool|>
<|A|>−7,384<|/A|><|endoftext|>
```

```record
stage: 5.6.2
lane: mdist_single_lg_boundary_solution
seed: 35
source: sampler
tool: python
kind: value
tokens: 97
---
Find every solution of $10(x + 100) − 999 = 999,991$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(10 * (x + 100) - 999 - 999991, x)[0])
<|/tool|>
<|A|>99,999<|/A|><|endoftext|>
```

```record
stage: 5.6.2
lane: mdist_single_lg_negative_solution
seed: 99
source: sampler
tool: python
kind: value
tokens: 102
---
Find the solution to $26(x − 48) + 228 = −331,662$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(26 * (x - 48) + 228, -331662), x)[0])
<|/tool|>
<|A|>−12,717<|/A|><|endoftext|>
```

```record
stage: 5.6.2
lane: mdist_single_lg_zero_inner
seed: 8
source: sampler
tool: python
kind: value
tokens: 93
---
Solve for the unknown in $25(x) + 971 = 640,971$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(25 * x + 971, 640971), x)[0])
<|/tool|>
<|A|>25,600<|/A|><|endoftext|>
```

```record
stage: 5.6.2
lane: mdist_single_lg_zero_outer
seed: 71
source: sampler
tool: python
kind: value
tokens: 99
---
Solve for the unknown in $34(x + 59) + 0 = 925,752$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(34 * (x + 59) + 0, 925752), x)[0])
<|/tool|>
<|A|>27,169<|/A|><|endoftext|>
```

```record
stage: 5.6.2
lane: mdist_single_lg_negative_solution
seed: 88
source: sampler
tool: python
kind: value
tokens: 104
---
Solve for the unknown in $14(x − 14) + 849 = −352,777$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(14 * (x - 14) + 849, -352777), x)[0])
<|/tool|>
<|A|>−25,245<|/A|><|endoftext|>
```

### 5.6.3 Multi-Dist Double Small

Largest admitted record of seeds 1-400: seed 18, 103 tokens.

```lane
stage: 5.6.3
lane: mdist_double_sm_boundary mdist_double_sm_mixed_offsets mdist_double_sm_positive_offsets mdist_double_sm_zero_offset
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+\(x\) \+ [−-]?[\d,.]+\(x\) = 0\$', q) or search(r'\$[−-]?[\d,.]+\(x \+ 1\) \+ [−-]?[\d,.]+\(x \+ 1\) = 0\$', q) or search(r'\$[−-]?[\d,.]+\(x [−-] 1\) \+ [−-]?[\d,.]+\(x [−-] 1\) = 0\$', q)
op: solve_for(m1, v1)
```

```record
stage: 5.6.3
lane: mdist_double_sm_boundary
seed: 155
source: sampler
tool: python
kind: value
tokens: 99
---
Find all solutions to $6(x − 10) + 8(x − 10) = 13,846$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(6 * (x - 10) + 8 * (x - 10) - 13846, x)[0])
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```record
stage: 5.6.3
lane: mdist_double_sm_mixed_offsets
seed: 18
source: sampler
tool: python
kind: value
tokens: 103
---
Determine the unknown in $7(x + 10) + 5(x − 10) = −1,180$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(7 * (x + 10) + 5 * (x - 10), -1180), x)[0])
<|/tool|>
<|A|>−100<|/A|><|endoftext|>
```

```record
stage: 5.6.3
lane: mdist_double_sm_positive_offsets
seed: 160
source: sampler
tool: python
kind: value
tokens: 101
---
Find every solution of $4(x + 1) + 7(x + 14) = −1,889$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(4 * (x + 1) + 7 * (x + 14), -1889), x)[0])
<|/tool|>
<|A|>−181<|/A|><|endoftext|>
```

```record
stage: 5.6.3
lane: mdist_double_sm_zero_offset
seed: 9
source: sampler
tool: python
kind: value
tokens: 84
---
Determine the solution of $4(x) + 4(x) = −3,616$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(4 * x + 4 * x, -3616), x)[0])
<|/tool|>
<|A|>−452<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 98, 101 tokens.

```lane
stage: 5.6.3
lane: mdist_double_sm_negative_group
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.6.3
lane: mdist_double_sm_negative_group
seed: 98
source: sampler
tool: python
kind: value
tokens: 101
---
Solve for the unknown in $7(x − 6) − 1(x − 6) = −5,502$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(7 * (x - 6) - 1 * (x - 6), -5502), x)[0])
<|/tool|>
<|A|>−911<|/A|><|endoftext|>
```

```record
stage: 5.6.3
lane: mdist_double_sm_negative_group
seed: 242
source: sampler
tool: python
kind: value
tokens: 97
---
Determine the solution of $9(x − 10) − 1(x − 10) = 7,912$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(9 * (x - 10) - 1 * (x - 10) - 7912, x)[0])
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

### 5.6.4 Multi-Dist Double Large

Largest admitted record of seeds 1-400: seed 178, 115 tokens.

```lane
stage: 5.6.4
lane: mdist_double_lg_boundary mdist_double_lg_mixed_offsets mdist_double_lg_positive_offsets mdist_double_lg_zero_offset
tool: python
type: int
degenerate: any(abs(sr * n[-1] - sb * n[0] * b - sc * sd * c * d) >= 100000 * abs(n[0] + sc * c) for hb in [search('\\$\\d+\\(x [+−]', q)] for b in [hb * n[1]] for c in [n[1 + hb]] for d in [search('\\) [+−] \\d+\\(x [+−]', q) * n[2 + hb]] for sb in [(1 - 2 * search('\\$\\d+\\(x −', q))] for sc in [(1 - 2 * search('\\) − \\d', q))] for sd in [(1 - 2 * search('\\) [+−] \\d+\\(x −', q))] for sr in [(1 - 2 * search('= −', q))])
op: solve_for(m1, v1)
```

```record
stage: 5.6.4
lane: mdist_double_lg_boundary
seed: 285
source: sampler
tool: python
kind: value
tokens: 113
---
Find the solution to $11(x − 10) + 14(x − 10) = −250,225$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(11 * (x - 10) + 14 * (x - 10), -250225), x)[0])
<|/tool|>
<|A|>−9,999<|/A|><|endoftext|>
```

```record
stage: 5.6.4
lane: mdist_double_lg_mixed_offsets
seed: 107
source: sampler
tool: python
kind: value
tokens: 112
---
Find all solutions to $20(x − 11) + 15(x − 4) = −900,375$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(20 * (x - 11) + 15 * (x - 4), -900375), x)[0])
<|/tool|>
<|A|>−25,717<|/A|><|endoftext|>
```

```record
stage: 5.6.4
lane: mdist_double_lg_positive_offsets
seed: 160
source: sampler
tool: python
kind: value
tokens: 108
---
Find every solution of $18(x + 10) + 12(x + 10) = 922,350$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(18 * (x + 10) + 12 * (x + 10) - 922350, x)[0])
<|/tool|>
<|A|>30,735<|/A|><|endoftext|>
```

```record
stage: 5.6.4
lane: mdist_double_lg_zero_offset
seed: 9
source: sampler
tool: python
kind: value
tokens: 95
---
Determine the solution of $13(x) + 10(x) = −230,000$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(13 * x + 10 * x, -230000), x)[0])
<|/tool|>
<|A|>−10,000<|/A|><|endoftext|>
```

```record
stage: 5.6.4
lane: mdist_double_lg_positive_offsets
seed: 178
source: sampler
tool: python
kind: value
tokens: 115
---
Work out the solution to $19(x + 46) + 16(x + 43) = −359,043$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(19 * (x + 46) + 16 * (x + 43), -359043), x)[0])
<|/tool|>
<|A|>−10,303<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 98, 115 tokens.

```lane
stage: 5.6.4
lane: mdist_double_lg_negative_group
tool: python
type: int
degenerate: any(abs(sr * n[-1] - sb * n[0] * b - sc * sd * c * d) >= 100000 * abs(n[0] + sc * c) for hb in [search('\\$\\d+\\(x [+−]', q)] for b in [hb * n[1]] for c in [n[1 + hb]] for d in [search('\\) [+−] \\d+\\(x [+−]', q) * n[2 + hb]] for sb in [(1 - 2 * search('\\$\\d+\\(x −', q))] for sc in [(1 - 2 * search('\\) − \\d', q))] for sd in [(1 - 2 * search('\\) [+−] \\d+\\(x −', q))] for sr in [(1 - 2 * search('= −', q))])
op: solve_for(m1, v1)
```

```record
stage: 5.6.4
lane: mdist_double_lg_negative_group
seed: 98
source: sampler
tool: python
kind: value
tokens: 115
---
Solve for the unknown in $20(x − 10) − 12(x − 10) = 799,912$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(20 * (x - 10) - 12 * (x - 10), 799912), x)[0])
<|/tool|>
<|A|>99,999<|/A|><|endoftext|>
```

### 5.7.1 Fraction Coefficients

Largest admitted record of seeds 1-400: seed 51, 96 tokens.

```lane
stage: 5.7.1
lane: frac_coeff_boundary_x frac_coeff_negative frac_coeff_positive
tool: python
type: int
degenerate: search(r'\$\\frac\{1\}\{[−-]?[\d,.]+\}x [−-] 1 = 0\$', q)
op: solve_for(m1, v1)
```

```record
stage: 5.7.1
lane: frac_coeff_boundary_x
seed: 251
source: sampler
tool: python
kind: value
tokens: 91
---
Determine the value in $\frac{7}{10}x + 10 = −60$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational(7, 10) * x + 10, -60), x)[0])
<|/tool|>
<|A|>−100<|/A|><|endoftext|>
```

```record
stage: 5.7.1
lane: frac_coeff_negative
seed: 8
source: sampler
tool: python
kind: value
tokens: 94
---
Solve for the unknown in $\frac{-1}{10}x + 30 = 41$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational(-1, 10) * x + 30, 41), x)[0])
<|/tool|>
<|A|>−110<|/A|><|endoftext|>
```

```record
stage: 5.7.1
lane: frac_coeff_positive
seed: 70
source: sampler
tool: python
kind: value
tokens: 92
---
Find all solutions to $\frac{3}{10}x + 99 = 360$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational(3, 10) * x + 99, 360), x)[0])
<|/tool|>
<|A|>870<|/A|><|endoftext|>
```

```record
stage: 5.7.1
lane: frac_coeff_negative
seed: 51
source: sampler
tool: python
kind: value
tokens: 96
---
Solve for the unknown in $\frac{-1}{10}x + 41 = 112$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational(-1, 10) * x + 41, 112), x)[0])
<|/tool|>
<|A|>−710<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 122, 93 tokens.

```lane
stage: 5.7.1
lane: frac_coeff_const_first
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.7.1
lane: frac_coeff_const_first
seed: 161
source: sampler
tool: python
kind: value
tokens: 85
---
Find the solution to $24 + \frac{1}{10}x = 121$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(24 + sympy.Rational(1, 10) * x - 121, x)[0])
<|/tool|>
<|A|>970<|/A|><|endoftext|>
```

```record
stage: 5.7.1
lane: frac_coeff_const_first
seed: 53
source: sampler
tool: python
kind: value
tokens: 88
---
Determine the value in $88 + \frac{12}{5}x = 1,576$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(88 + sympy.Rational(12, 5) * x - 1576, x)[0])
<|/tool|>
<|A|>620<|/A|><|endoftext|>
```

```record
stage: 5.7.1
lane: frac_coeff_const_first
seed: 122
source: sampler
tool: python
kind: value
tokens: 93
---
Solve for the unknown in $−38 + \frac{3}{10}x = −80$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-38 + sympy.Rational(3, 10) * x, -80), x)[0])
<|/tool|>
<|A|>−140<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 84, 95 tokens.

```lane
stage: 5.7.1
lane: frac_coeff_rhs_first
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.7.1
lane: frac_coeff_rhs_first
seed: 42
source: sampler
tool: python
kind: value
tokens: 93
---
Solve for the unknown in $−55 = \frac{1}{10}x + 40$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-55, sympy.Rational(1, 10) * x + 40), x)[0])
<|/tool|>
<|A|>−950<|/A|><|endoftext|>
```

```record
stage: 5.7.1
lane: frac_coeff_rhs_first
seed: 84
source: sampler
tool: python
kind: value
tokens: 95
---
Solve for the unknown in $−755 = \frac{9}{10}x + 10$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-755, sympy.Rational(9, 10) * x + 10), x)[0])
<|/tool|>
<|A|>−850<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 23, 87 tokens.

```lane
stage: 5.7.1
lane: frac_coeff_zero_const
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.7.1
lane: frac_coeff_zero_const
seed: 278
source: sampler
tool: python
kind: value
tokens: 86
---
What value satisfies $\frac{11}{2}x = 2,662$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational(11, 2) * x, 2662), x)[0])
<|/tool|>
<|A|>484<|/A|><|endoftext|>
```

```record
stage: 5.7.1
lane: frac_coeff_zero_const
seed: 23
source: sampler
tool: python
kind: value
tokens: 87
---
Determine the value in $\frac{10}{3}x = 2,170$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational(10, 3) * x, 2170), x)[0])
<|/tool|>
<|A|>651<|/A|><|endoftext|>
```

### 5.7.2 Decimal Coefficients

Largest admitted record of seeds 1-400: seed 380, 95 tokens.

```lane
stage: 5.7.2
lane: dec_coeff_boundary_x dec_coeff_hundredths dec_coeff_negative dec_coeff_tenths
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.7.2
lane: dec_coeff_boundary_x
seed: 287
source: sampler
tool: python
kind: value
tokens: 93
---
Work out the solution to $4.2x + 999 = −1,080$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational('4.2') * x + 999, -1080), x)[0])
<|/tool|>
<|A|>−495<|/A|><|endoftext|>
```

```record
stage: 5.7.2
lane: dec_coeff_hundredths
seed: 8
source: sampler
tool: python
kind: value
tokens: 87
---
Solve for the unknown in $0.99x + 999 = 900$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Rational('0.99') * x + 999 - 900, x)[0])
<|/tool|>
<|A|>−100<|/A|><|endoftext|>
```

```record
stage: 5.7.2
lane: dec_coeff_negative
seed: 16
source: sampler
tool: python
kind: value
tokens: 87
---
Find the root of $-3.8x + 457 = 2,357$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Rational('-3.8') * x + 457 - 2357, x)[0])
<|/tool|>
<|A|>−500<|/A|><|endoftext|>
```

```record
stage: 5.7.2
lane: dec_coeff_tenths
seed: 28
source: sampler
tool: python
kind: value
tokens: 94
---
Solve for the unknown in $7.1x + 564 = −1,069$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational('7.1') * x + 564, -1069), x)[0])
<|/tool|>
<|A|>−230<|/A|><|endoftext|>
```

```record
stage: 5.7.2
lane: dec_coeff_hundredths
seed: 78
source: sampler
tool: python
kind: value
tokens: 89
---
Solve for the unknown in $1.88x + 813 = 2,129$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Rational('1.88') * x + 813 - 2129, x)[0])
<|/tool|>
<|A|>700<|/A|><|endoftext|>
```

```record
stage: 5.7.2
lane: dec_coeff_hundredths
seed: 380
source: sampler
tool: python
kind: value
tokens: 95
---
Work out the solution to $1.06x − 585 = −1,380$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational('1.06') * x - 585, -1380), x)[0])
<|/tool|>
<|A|>−750<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 42, 94 tokens.

```lane
stage: 5.7.2
lane: dec_coeff_rhs_first
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.7.2
lane: dec_coeff_rhs_first
seed: 42
source: sampler
tool: python
kind: value
tokens: 94
---
Solve for the unknown in $−3,150 = 3.3x + 117$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(-3150, sympy.Rational('3.3') * x + 117), x)[0])
<|/tool|>
<|A|>−990<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 88, 84 tokens.

```lane
stage: 5.7.2
lane: dec_coeff_zero_const
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 5.7.2
lane: dec_coeff_zero_const
seed: 250
source: sampler
tool: python
kind: value
tokens: 82
---
Determine the solution of $7.3x = −6,643$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational('7.3') * x, -6643), x)[0])
<|/tool|>
<|A|>−910<|/A|><|endoftext|>
```

```record
stage: 5.7.2
lane: dec_coeff_zero_const
seed: 88
source: sampler
tool: python
kind: value
tokens: 84
---
Solve for the unknown in $4.4x = −3,542$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Rational('4.4') * x, -3542), x)[0])
<|/tool|>
<|A|>−805<|/A|><|endoftext|>
```


## 6. Contract check

The question fixes the program: the equation as written, the symbol `x`, the
call `sympy.solve(sympy.Eq(…), x)[0]`. No generator value enters the body.

| choice | fixed by |
|---|---|
| call | `sympy.solve(sympy.Eq(lhs, rhs), x)[0]`, one spelling for every lane (§9 E-1) |
| template | the expression shape of each side; one `bind:` line per shape |
| literals | question numbers with their signs; a fraction `sympy.Rational(p, q)`, a decimal `sympy.Rational('d')` (STYLE.md §4.3) |
| names | `x`, the question's variable, a sympy symbol (exempt from the names rule) |
| output | the solution, an integer (STYLE.md §4.4) |
| guess | the DSL answer (STYLE.md §3) |

Hidden choices: none. The answer is a function of the question in every stage.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **No structural copy.** The sibling draws no equation whose solution is a number the question writes, or its negative, for every value of its other numbers: `x ± a = 0`, `a − x = 0`, `b ÷ x = ±1`, `x ÷ a = ±1`, `ax = 0`, `x ÷ a = 0`, `a(x ± b) = 0`, `a(x) = 0`, `a(x) + c(x) = 0`, `x ± 10 = 0` in the two-step lanes. | Found by perturbation ([pre-algebra-substitution.md](pre-algebra-substitution.md) §9 D-1, sign clause included), counted over the record lanes: 5.2.1 7/327 (seed 26 `$10 − x = 0$` → 10), 5.2.2 2/327, 5.2.3 69/327 (seed 13 `$86 ÷ x = 1$` → 86), 5.2.4 21/327, 5.3.1 8/400, 5.5.1 22/400 (seed 17 `$1(x + 10) = 0$` → −10), 5.6.3 3/400. Admission drops them (`degenerate:`). | no: every lane keeps clean draws |
| B-2 | **The large stages draw the solution uniformly.** The boundary lanes put most answers on ±1,000, 9,999, 10,000, so the modal answer is guessable without solving. | 5.4.2: 1,000 on 113/400 draws, −1,000 on 48; `both_sides_lg_boundary` answers 1,000 on 48/79. 5.3.2: 1,000 on 82/400 (COVERAGE-2 row 5.3.2) | no: each draw is correct and the answer is a function of the question |
| B-3 | **Question notation.** A unit coefficient is written `1x` / `−1x` (5.2.3/5.2.4 `unit`, 5.5.x `unit_factor` `1(x − 1)`) and a zero offset `a(x)` (5.5.x, 5.6.x): the sibling writes `x`, `−x`, `ax`. | seed 5 of 5.2.3 `$1x = 629$`; seed 9 of 5.5.1 `$2(x) = −904$` | no: the program transcribes `1 * x`, `2 * x` |
| B-4 | The `zero_const` lanes of the two-step stages are one-step equations (`$2x = −382$` in 5.3.1); the sibling names the lane for what it draws. | 5.3.1 seed 7 | no |
| B-5 | **No lane whose every draw is a copy.** 5.2.1/5.2.2 `zero_rhs` draw `x ± a = 0` or `a − x = 0` on 73/73 draws; 5.2.3/5.2.4 `unit` draw `±1x = b` on 73/73. Each answer is a stated number or its negative. The sibling draws a nonzero right side, or a coefficient with `|a| ≥ 2`. | 5.2.1 seed 5 `$x + 99 = 0$` → −99; 5.2.2 seed 5 `$x + 47,993 = 0$`; 5.2.3 seed 5 `$1x = 629$` → 629, seed 6 `$−1x = 464$` → −464; 5.2.4 seed 5 `$1x = 91,498$` | **yes**: the four lanes are `beside` |

## 9. Conventions

- **E-1. `sympy.solve(sympy.Eq(lhs, rhs), x)[0]`.** One spelling for every lane,
  including a right side of 0 (`sympy.Eq(x + 99, 0)`): the `0` is a given of
  the question, and one form per stage keeps the question-to-program map simple.
  Rejected: `sympy.solve(lhs - rhs, x)` (it moves terms, a step of the hand
  algorithm, and changes the operand order); the quadratic pilot's `wording: 0`
  drop of `= 0` (there the right side is 0 in every draw of every lane; here it
  is 0 in a few draws of some lanes, and a second spelling per lane is a hidden
  choice); printing the list with type `set` (its reader evaluates expressions,
  §5).
- **E-2. Degenerate draws** follow D-1 of
  [pre-algebra-substitution.md](pre-algebra-substitution.md): a structural copy,
  found by perturbation, named by its question shape.

## 10. Open questions for the maintainer

1. B-1 and B-5 count a sign flip of a given (`$x + 99 = 0$` → `−99`,
   `$−1x = 464$` → `−464`) as a copy. That removes four whole lanes from the
   tool channel. Is "negate a stated number" trivial enough to drop, or is it
   practice worth keeping?

## 11. Not verified

- The degenerate predicates rest on 8 random perturbations per draw.
- No second tool form was compared; `[0]` is justified in §5 by the reader, not
  by a token measurement.
- Review-only rules this file relies on (STYLE.md §10): the program transcribes
  the question (§4.3); shortest faithful form (§9).
- Lint and admission results: see the leaf report of L5; this file does not
  restate a count that can go stale.
