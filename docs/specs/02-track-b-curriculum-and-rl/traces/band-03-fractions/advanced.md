# Trace family: fractions.advanced_v2

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L34). `lint_records.py` on this file with the band-3 pilot file: see §11.

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for 3.7.2-3.11.4 and 3.13.x; `relation(m1, m2)` or `fill_relation(m1)` for 3.12 (DESIGN-GUIDE N-30: the record prints sympy numbers, not the Fraction repr); `to_decimal(m1)` for 3.14 (S3-DEC). The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L34 (bands 2-6 first wave). Date: 2026-09-27. SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record and program in this file is
checked by `./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

Every lane transcribes the question's fraction expression into exact Python:
each fraction literal `n/d` or `\frac{n}{d}` becomes `Fraction(n, d)`
unreduced, each operator glyph becomes its Python operator, and the vendored
canonical printer (STYLE.md §4.1) fixes the parentheses. The program performs
no step of the hand algorithm (no LCD, no reciprocal, no cross-multiplication).
Two lanes differ in their output: 3.12 prints the comparison verdict with its
two operands (§5, 3.12), and 3.14 prints the `Fraction` whose decimal the guess
states.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 3.7.2 | small 2-digit denominators, add/sub | `fraction_small_2digit_denom_add_sub` (`advanced_v2.py:587`) | `a/b ± c/d` |
| 3.8 | 2-digit denominators, add/sub | `fraction_2digit_denom_add_sub` (`:596`) | larger denominators, improper operands |
| 3.9 | 2-digit denominators, mul/div | `fraction_2digit_denom_mul_div` (`:605`) | `×` or `÷` (also `/` between two fractions) |
| 3.10.1 | 3-digit denominators, add/sub, 1-digit numerators | `fraction_3digit_denom_add_sub_1d_num` (`:621`) | |
| 3.10.2 | same, 2-digit numerators | `fraction_3digit_denom_add_sub_2d_num` (`:661`) | |
| 3.10.3 | same, 3-digit numerators | `fraction_3digit_denom_add_sub_3d_num` (`:701`) | |
| 3.11.1 | mixed-size denominators, mul/div | `fraction_mixed_denom_mul_div` (`:747`) | |
| 3.11.2 | 3-digit denominators, mul/div, 1-digit numerators | `fraction_3digit_denom_mul_div_1d_num` (`:847`) | |
| 3.11.3 | same, 2-digit numerators | `fraction_3digit_denom_mul_div_2d_num` (`:856`) | |
| 3.11.4 | same, 3-digit numerators | `fraction_3digit_denom_mul_div_3d_num` (`:865`) | |
| 3.12 | comparison | `fraction_comparison` (`:874`) | answer `a/b < c/d` (or `>`, `=`) |
| 3.13 | multistep, three operators, parentheses | `fraction_multistep` (`:994`) | four operands, `(A o B) o C o D` or `A o B o (C o D)` on 147/400 |
| 3.13.1 | multistep, two add/sub operators | `fraction_multistep_2op_addsub` (`:1706`) | three operands |
| 3.13.2 | multistep, two mixed operators | `fraction_multistep_2op_mixed` (`:1716`) | three operands, precedence |
| 3.13.3 | multistep, three operators | `fraction_multistep_3op` (`:1726`) | four operands, no parentheses |
| 3.13.4 | multistep with parentheses | `fraction_multistep_parens` (`:1736`) | four operands, parentheses on 152/400 |
| 3.14 | fraction to decimal | `fraction_to_decimal` (`:1558`) | answer is a decimal; repeating ones carry U+0304 overlines |

`dump_lanes.py --list-module fractions/advanced_v2.py` lists exactly these 17
substages. Each has one lane.

```coverage
module: fractions/advanced_v2.py
stage | lane | tool | status | note
3.7.2 | fraction_small_2digit_denom_add_sub | python | record |
3.8 | fraction_2digit_denom_add_sub | python | record |
3.9 | fraction_2digit_denom_mul_div | python | record | degenerate: a factor or divisor k/k, 6/400 draws (§8 B-2)
3.10.1 | fraction_3digit_denom_add_sub_1d_num | python | record |
3.10.2 | fraction_3digit_denom_add_sub_2d_num | python | record |
3.10.3 | fraction_3digit_denom_add_sub_3d_num | python | record |
3.11.1 | fraction_mixed_denom_mul_div | python | record |
3.11.2 | fraction_3digit_denom_mul_div_1d_num | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 71/400 draws (maintainer ruling W2)
3.11.3 | fraction_3digit_denom_mul_div_2d_num | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 69/400 draws (maintainer ruling W2)
3.11.4 | fraction_3digit_denom_mul_div_3d_num | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 188/400 draws (maintainer ruling W2)
3.12 | fraction_comparison | python | record | verdict with its operands, printed as a tuple (§5)
3.13 | fraction_multistep | python | record | redundant question parentheses are dropped by the canonical printer (§6); 74/147 parenthesized draws
3.13.1 | fraction_multistep_2op_addsub | python | record | 26/400 same-seed instances equal 3.13.2's (§8 B-5)
3.13.2 | fraction_multistep_2op_mixed | python | record |
3.13.3 | fraction_multistep_3op | python | record |
3.13.4 | fraction_multistep_parens | python | record | parentheses on 152/400 draws, redundant on 66 of them; 189/400 same-seed instances equal 3.13.3's (§8 B-5, B-6, B-7); degenerate: the two-fraction fallback draw, 0/400 draws of seeds 1-400, fires on held-out seed 944 and held-out seed 1093 (§8 B-7)
3.14 | fraction_to_decimal | python | record | degenerate: a repeating decimal, whose DSL answer no comparator reads, 184/400 draws (§8 B-4); degenerate: a response numeral over 5 digits (the one-step cap), 13/400 draws (maintainer ruling W2)
```

## 2. Tool

`python` for every lane (band 3, STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2`
(difficulty 1.0). Token counts are the sampler's and exclude the EOS id.

### 3.7.2

```text
===== seed 1  tokens 230  answer '19/18'
Work out $8/12 + \frac{7}{18}$?
<|S|>
<|0|> 8/12 + 7/18
<|1|> $\gcd(12, 18)$: 18 = 1 × 12 + 6, 12 = 2 × 6 → 6
<|2|> 18 ÷ 6 = 3, 12 ÷ 6 = 2
<|3|> $\operatorname{lcm} = 12 × 3 = 36$
<|4|> 8/12 = (8 × 3)/(12 × 3) = 24/36
<|5|> 7/18 = (7 × 2)/(18 × 2) = 14/36
<|6|> = (24 + 14)/36
<|7|> = 38/36
<|8|> $\gcd(38, 36) = 2$
<|9|> = 19/18
<|/S|>
<|A|>
19/18
<|/A|>

===== seed 2  tokens 231  answer '7/6'
Evaluate $\frac{5}{10} + 10/15$?
<|S|>
<|0|> 5/10 + 10/15
<|1|> $\gcd(10, 15)$: 15 = 1 × 10 + 5, 10 = 2 × 5 → 5
<|2|> 15 ÷ 5 = 3, 10 ÷ 5 = 2
<|3|> $\operatorname{lcm} = 10 × 3 = 30$
<|4|> 5/10 = (5 × 3)/(10 × 3) = 15/30
<|5|> 10/15 = (10 × 2)/(15 × 2) = 20/30
<|6|> = (15 + 20)/30
<|7|> = 35/30
<|8|> $\gcd(35, 30) = 5$
<|9|> = 7/6
<|/S|>
<|A|>
7/6
<|/A|>
```

### 3.8

```text
===== seed 1  tokens 253  answer '37/14'
Work out $13/18 \+ \frac{121}{63}$?
<|S|>
<|0|> 13/18 + 121/63
<|1|> $\gcd(18, 63)$: 63 = 3 × 18 + 9, 18 = 2 × 9 → 9
<|2|> 63 ÷ 9 = 7, 18 ÷ 9 = 2
<|3|> $\operatorname{lcm} = 18 × 7 = 126$
<|4|> 13/18 = (13 × 7)/(18 × 7) = 91/126
<|5|> 121/63 = (121 × 2)/(63 × 2) = 242/126
<|6|> = (91 + 242)/126
<|7|> = 333/126
<|8|> $\gcd(333, 126) = 9$
<|9|> = 37/14
<|/S|>
<|A|>
37/14
<|/A|>

===== seed 2  tokens 239  answer '323/84'
Evaluate $\frac{11}{12} + 123/42$?
<|S|>
<|0|> 11/12 + 123/42
<|1|> $\gcd(12, 42)$: 42 = 3 × 12 + 6, 12 = 2 × 6 → 6
<|2|> 42 ÷ 6 = 7, 12 ÷ 6 = 2
<|3|> $\operatorname{lcm} = 12 × 7 = 84$
<|4|> 11/12 = (11 × 7)/(12 × 7) = 77/84
<|5|> 123/42 = (123 × 2)/(42 × 2) = 246/84
<|6|> = (77 + 246)/84
<|7|> = 323/84
<|8|> $\gcd(323, 84) = 1$
<|/S|>
<|A|>
323/84
<|/A|>
```

### 3.9

```text
===== seed 1  tokens 105  answer '833/1,476'
Work out $\frac{49}{82} × 17/18$?
<|S|>
<|0|> 49/82 × 17/18
<|1|> = (49 × 17)/(82 × 18)
<|2|> = 833/1,476
<|3|> $\gcd(833, 1,476) = 1$
<|/S|>
<|A|>
833/1,476
<|/A|>

===== seed 2  tokens 148  answer '11/196'
Evaluate $6/21 * 11/56$?
<|S|>
<|0|> 6/21 × 11/56
<|1|> $\gcd(6, 56) = 2$ → 3/21 × 11/28
<|2|> = (3 × 11)/(21 × 28)
<|3|> = 33/588
<|4|> $\gcd(33, 588) = 3$
<|5|> = (33 ÷ 3)/(588 ÷ 3)
<|6|> = 11/196
<|/S|>
<|A|>
11/196
<|/A|>
```

### 3.10.1

```text
===== seed 1  tokens 275  answer '18/287'
Work out $\frac{8}{164} \+ \frac{8}{574}$?
<|S|>
<|0|> 8/164 + 8/574
<|1|> $\gcd(164, 574)$: 574 = 3 × 164 + 82, 164 = 2 × 82 → 82
<|2|> 574 ÷ 82 = 7, 164 ÷ 82 = 2
<|3|> $\operatorname{lcm} = 164 × 7 = 1,148$
<|4|> 8/164 = (8 × 7)/(164 × 7) = 56/1,148
<|5|> 8/574 = (8 × 2)/(574 × 2) = 16/1,148
<|6|> = (56 + 16)/1,148
<|7|> = 72/1,148
<|8|> $\gcd(72, 1,148) = 4$
<|9|> = 18/287
<|/S|>
<|A|>
18/287
<|/A|>

===== seed 2  tokens 252  answer '31/840'
Evaluate $\frac{3}{120} + \frac{5}{420}$?
<|S|>
<|0|> 3/120 + 5/420
<|1|> $\gcd(120, 420)$: 420 = 3 × 120 + 60, 120 = 2 × 60 → 60
<|2|> 420 ÷ 60 = 7, 120 ÷ 60 = 2
<|3|> $\operatorname{lcm} = 120 × 7 = 840$
<|4|> 3/120 = (3 × 7)/(120 × 7) = 21/840
<|5|> 5/420 = (5 × 2)/(420 × 2) = 10/840
<|6|> = (21 + 10)/840
<|7|> = 31/840
<|8|> $\gcd(31, 840) = 1$
<|/S|>
<|A|>
31/840
<|/A|>
```

### 3.10.2

```text
===== seed 1  tokens 291  answer '285/574'
Work out $\frac{64}{164} \+ \frac{61}{574}$?
<|S|>
<|0|> 64/164 + 61/574
<|1|> $\gcd(164, 574)$: 574 = 3 × 164 + 82, 164 = 2 × 82 → 82
<|2|> 574 ÷ 82 = 7, 164 ÷ 82 = 2
<|3|> $\operatorname{lcm} = 164 × 7 = 1,148$
<|4|> 64/164 = (64 × 7)/(164 × 7) = 448/1,148
<|5|> 61/574 = (61 × 2)/(574 × 2) = 122/1,148
<|6|> = (448 + 122)/1,148
<|7|> = 570/1,148
<|8|> $\gcd(570, 1,148) = 2$
<|9|> = 285/574
<|/S|>
<|A|>
285/574
<|/A|>

===== seed 2  tokens 273  answer '11/42'
Evaluate $\frac{22}{120} + \frac{33}{420}$?
<|S|>
<|0|> 22/120 + 33/420
<|1|> $\gcd(120, 420)$: 420 = 3 × 120 + 60, 120 = 2 × 60 → 60
<|2|> 420 ÷ 60 = 7, 120 ÷ 60 = 2
<|3|> $\operatorname{lcm} = 120 × 7 = 840$
<|4|> 22/120 = (22 × 7)/(120 × 7) = 154/840
<|5|> 33/420 = (33 × 2)/(420 × 2) = 66/840
<|6|> = (154 + 66)/840
<|7|> = 220/840
<|8|> $\gcd(220, 840) = 20$
<|9|> = 11/42
<|/S|>
<|A|>
11/42
<|/A|>
```

### 3.10.3

```text
===== seed 1  tokens 296  answer '1,857/1,148'
Work out $\frac{127}{164} \+ \frac{484}{574}$?
<|S|>
<|0|> 127/164 + 484/574
<|1|> $\gcd(164, 574)$: 574 = 3 × 164 + 82, 164 = 2 × 82 → 82
<|2|> 574 ÷ 82 = 7, 164 ÷ 82 = 2
<|3|> $\operatorname{lcm} = 164 × 7 = 1,148$
<|4|> 127/164 = (127 × 7)/(164 × 7) = 889/1,148
<|5|> 484/574 = (484 × 2)/(574 × 2) = 968/1,148
<|6|> = (889 + 968)/1,148
<|7|> = 1,857/1,148
<|8|> $\gcd(1,857, 1,148) = 1$
<|/S|>
<|A|>
1,857/1,148
<|/A|>

===== seed 2  tokens 288  answer '501/280'
Evaluate $107/120 \+ \frac{377}{420}$?
<|S|>
<|0|> 107/120 + 377/420
<|1|> $\gcd(120, 420)$: 420 = 3 × 120 + 60, 120 = 2 × 60 → 60
<|2|> 420 ÷ 60 = 7, 120 ÷ 60 = 2
<|3|> $\operatorname{lcm} = 120 × 7 = 840$
<|4|> 107/120 = (107 × 7)/(120 × 7) = 749/840
<|5|> 377/420 = (377 × 2)/(420 × 2) = 754/840
<|6|> = (749 + 754)/840
<|7|> = 1,503/840
<|8|> $\gcd(1,503, 840) = 3$
<|9|> = 501/280
<|/S|>
<|A|>
501/280
<|/A|>
```

### 3.11.1

```text
===== seed 1  tokens 147  answer '2/14,801'
Work out $2/82 * 2/361$?
<|S|>
<|0|> 2/82 × 2/361
<|1|> $\gcd(2, 82) = 2$ → 2/41 × 1/361
<|2|> 2 × 1 = 2
<|3|> 41 × 361
<|4|> C:00100
<|5|> = 14,801
<|6|> = 2/14,801
<|7|> $\gcd(2, 14,801) = 1$
<|/S|>
<|A|>
2/14,801
<|/A|>

===== seed 2  tokens 130  answer '2/3,283'
Evaluate $3/469 * 2/21$?
<|S|>
<|0|> 3/469 × 2/21
<|1|> $\gcd(3, 21) = 3$ → 1/469 × 2/7
<|2|> 1 × 2 = 2
<|3|> 469 × 7 = 3,283
<|4|> = 2/3,283
<|5|> $\gcd(2, 3,283) = 1$
<|/S|>
<|A|>
2/3,283
<|/A|>
```

### 3.11.2

```text
===== seed 1  tokens 157  answer '2/123,101'
Work out $2/682 × 2/361$?
<|S|>
<|0|> 2/682 × 2/361
<|1|> $\gcd(2, 682) = 2$ → 2/341 × 1/361
<|2|> 2 × 1 = 2
<|3|> 341 × 361
<|4|> C:011100
<|5|> = 123,101
<|6|> = 2/123,101
<|7|> $\gcd(2, 123,101) = 1$
<|/S|>
<|A|>
2/123,101
<|/A|>

===== seed 2  tokens 121  answer '6/90,517'
Evaluate $2/193 * 3/469$?
<|S|>
<|0|> 2/193 × 3/469
<|1|> 2 × 3 = 6
<|2|> 193 × 469
<|3|> C:11000
<|4|> = 90,517
<|5|> = 6/90,517
<|6|> $\gcd(6, 90,517) = 1$
<|/S|>
<|A|>
6/90,517
<|/A|>
```

### 3.11.3

```text
===== seed 1  tokens 185  answer '147/5,084'
Work out $\frac{98}{682} × 33/164$?
<|S|>
<|0|> 98/682 × 33/164
<|1|> $\gcd(98, 164) = 2$ → 49/682 × 33/82
<|2|> $\gcd(33, 682) = 11$ → 49/62 × 3/82
<|3|> 49 × 3 = 147
<|4|> 62 × 82 = 5,084
<|5|> = 147/5,084
<|6|> $\gcd(147, 5,084) = 1$
<|/S|>
<|A|>
147/5,084
<|/A|>

===== seed 2  tokens 135  answer '242/90,517'
Evaluate $11/193 * 22/469$?
<|S|>
<|0|> 11/193 × 22/469
<|1|> 11 × 22 = 242
<|2|> 193 × 469
<|3|> C:11000
<|4|> = 90,517
<|5|> = 242/90,517
<|6|> $\gcd(242, 90,517) = 1$
<|/S|>
<|A|>
242/90,517
<|/A|>
```

### 3.11.4

```text
===== seed 1  tokens 223  answer '3,654/3,377'
Work out $\frac{868}{682} \times 783/921$?
<|S|>
<|0|> 868/682 × 783/921
<|1|> 868 × 783
<|2|> C:011000
<|3|> = 679,644
<|4|> 682 × 921
<|5|> C:101100
<|6|> = 628,122
<|7|> = 679,644/628,122
<|8|> $\gcd(679,644, 628,122) = 186$
<|9|> = (679,644 ÷ 186)/(628,122 ÷ 186)
<|0|> = 3,654/3,377
<|/S|>
<|A|>
3,654/3,377
<|/A|>

===== seed 2  tokens 164  answer '74,472/90,517'
Evaluate $\frac{87}{193} × 856/469$?
<|S|>
<|0|> 87/193 × 856/469
<|1|> 87 × 856
<|2|> C:11100
<|3|> = 74,472
<|4|> 193 × 469
<|5|> C:11000
<|6|> = 90,517
<|7|> = 74,472/90,517
<|8|> $\gcd(74,472, 90,517) = 1$
<|/S|>
<|A|>
74,472/90,517
<|/A|>
```

### 3.12

```text
===== seed 1  tokens 107  answer '3/19 < 33/74'
Fill in the relation: $\frac{3}{19} ? 33/74$.
<|S|>
<|0|> 3/19 ? 33/74
<|1|> 3 × 74 = 222
<|2|> 19 × 33 = 627
<|3|> 222 < 627
<|4|> 3/19 < 33/74
<|/S|>
<|A|>
3/19 < 33/74
<|/A|>

===== seed 2  tokens 93  answer '2/9 < 6/13'
Which relation holds between $\frac{2}{9}$ and $6/13$?
<|S|>
<|0|> 2/9 ? 6/13
<|1|> 2 × 13 = 26
<|2|> 9 × 6 = 54
<|3|> 26 < 54
<|4|> 2/9 < 6/13
<|/S|>
<|A|>
2/9 < 6/13
<|/A|>
```

### 3.13

```text
===== seed 1  tokens 346  answer '3,915/1,204'
Work out $1/2 ÷ \frac{14}{45} ÷ (\frac{24}{29} - 1/3)$?
<|S|>
<|0|> 1/2 ÷ 14/45 ÷ (24/29 − 1/3)
<|1|> (24/29 − 1/3)
<|2|> = 24/29 − 1/3
<|3|> $\gcd(29, 3) = 1$
<|4|> $\text{lcm} = 29 × 3 = 87$
<|5|> 24/29 = 72/87, 1/3 = 29/87
<|6|> = (72 − 29)/87 = 43/87
<|7|> $\gcd(43, 87) = 1$
<|8|> 1/2 ÷ 14/45 = 1/2 × 45/14
<|9|> 1/2 × 45/14 = (1 × 45)/(2 × 14) = 45/28
<|0|> 45/28 ÷ 43/87 = 45/28 × 87/43
<|1|> 45/28 × 87/43 = (45 × 87)/(28 × 43) = 3,915/1,204
<|/S|>
<|A|>
3,915/1,204
<|/A|>

===== seed 2  tokens 234  answer '3,264/11,375'
Evaluate $17/25 \times 36/45 * 8/13 * \frac{24}{28}$?
<|S|>
<|0|> 17/25 × 36/45 × 8/13 × 24/28
<|1|> 36/45 → 4/5
<|2|> 24/28 → 6/7
<|3|> 17/25 × 4/5 = (17 × 4)/(25 × 5) = 68/125
<|4|> 68/125 × 8/13 = (68 × 8)/(125 × 13) = 544/1,625
<|5|> 544/1,625 × 6/7 = (544 × 6)/(1,625 × 7) = 3,264/11,375
<|/S|>
<|A|>
3,264/11,375
<|/A|>
```

### 3.13.1

```text
===== seed 1  tokens 289  answer '-7/15'
Work out $5/6 - \frac{2}{4} \- \frac{4}{5}$?
<|S|>
<|0|> 5/6 − 2/4 − 4/5
<|1|> 2/4 → 1/2
<|2|> = 5/6 − 1/2 − 4/5
<|3|> = 5/6 − 1/2
<|4|> $\gcd(6, 2) = 2$
<|5|> $\text{lcm} = 3 × 2 = 6$
<|6|> 5/6 = 5/6, 1/2 = 3/6
<|7|> = (5 − 3)/6 = 2/6
<|8|> $\gcd(2, 6) = 2$
<|9|> = 1/3
<|0|> = 1/3 − 4/5
<|1|> $\gcd(3, 5) = 1$
<|2|> $\text{lcm} = 3 × 5 = 15$
<|3|> 1/3 = 5/15, 4/5 = 12/15
<|4|> = (5 − 12)/15 = -7/15
<|5|> $\gcd(7, 15) = 1$
<|/S|>
<|A|>
-7/15
<|/A|>

===== seed 2  tokens 287  answer '-43/42'
Evaluate $\frac{1}{3} − \frac{2}{4} − \frac{6}{7}$?
<|S|>
<|0|> 1/3 − 2/4 − 6/7
<|1|> 2/4 → 1/2
<|2|> = 1/3 − 1/2 − 6/7
<|3|> = 1/3 − 1/2
<|4|> $\gcd(3, 2) = 1$
<|5|> $\text{lcm} = 3 × 2 = 6$
<|6|> 1/3 = 2/6, 1/2 = 3/6
<|7|> = (2 − 3)/6 = -1/6
<|8|> $\gcd(1, 6) = 1$
<|9|> = -1/6 − 6/7
<|0|> $\gcd(6, 7) = 1$
<|1|> $\text{lcm} = 6 × 7 = 42$
<|2|> -1/6 = -7/42, 6/7 = 36/42
<|3|> = (-7 − 36)/42 = -43/42
<|4|> $\gcd(43, 42) = 1$
<|/S|>
<|A|>
-43/42
<|/A|>
```

### 3.13.2

```text
===== seed 1  tokens 170  answer '25/12'
Work out $5/6 \div \frac{2}{4} ÷ \frac{4}{5}$?
<|S|>
<|0|> 5/6 ÷ 2/4 ÷ 4/5
<|1|> 2/4 → 1/2
<|2|> 5/6 ÷ 1/2 = 5/6 × 2
<|3|> $\gcd(2, 6) = 2$ → 5/3 × 1
<|4|> = 5/3
<|5|> 5/3 ÷ 4/5 = 5/3 × 5/4
<|6|> 5/3 × 5/4 = (5 × 5)/(3 × 4) = 25/12
<|/S|>
<|A|>
25/12
<|/A|>

===== seed 2  tokens 123  answer '1/7'
Evaluate $\frac{1}{3} * \frac{2}{4} * \frac{6}{7}$?
<|S|>
<|0|> 1/3 × 2/4 × 6/7
<|1|> 2/4 → 1/2
<|2|> 1/3 × 1/2 = (1 × 1)/(3 × 2) = 1/6
<|3|> $\gcd(6, 6) = 6$ → 1 × 1/7
<|4|> = 1/7
<|/S|>
<|A|>
1/7
<|/A|>
```

### 3.13.3

```text
===== seed 1  tokens 353  answer '9/8'
Work out $3/4 \div 2/3 \- \frac{2}{3} \+ 8/12$?
<|S|>
<|0|> 3/4 ÷ 2/3 − 2/3 + 8/12
<|1|> 8/12 → 2/3
<|2|> 3/4 ÷ 2/3 = 3/4 × 3/2
<|3|> 3/4 × 3/2 = (3 × 3)/(4 × 2) = 9/8
<|4|> = 9/8 − 2/3 + 2/3
<|5|> = 9/8 − 2/3
<|6|> $\gcd(8, 3) = 1$
<|7|> $\text{lcm} = 8 × 3 = 24$
<|8|> 9/8 = 27/24, 2/3 = 16/24
<|9|> = (27 − 16)/24 = 11/24
<|0|> $\gcd(11, 24) = 1$
<|1|> = 11/24 + 2/3
<|2|> $\gcd(24, 3) = 3$
<|3|> 11/24 = 11/24, 2/3 = 16/24
<|4|> = (11 + 16)/24 = 27/24
<|5|> $\gcd(27, 24) = 3$
<|6|> = 9/8
<|/S|>
<|A|>
9/8
<|/A|>

===== seed 2  tokens 338  answer '4/3'
Evaluate $1/2 − 2/3 \+ 3/4 \div \frac{3}{6}$?
<|S|>
<|0|> 1/2 − 2/3 + 3/4 ÷ 3/6
<|1|> 3/6 → 1/2
<|2|> 3/4 ÷ 1/2 = 3/4 × 2
<|3|> $\gcd(2, 4) = 2$ → 3/2 × 1
<|4|> = 3/2
<|5|> = 1/2 − 2/3 + 3/2
<|6|> = 1/2 − 2/3
<|7|> $\gcd(2, 3) = 1$
<|8|> $\text{lcm} = 2 × 3 = 6$
<|9|> 1/2 = 3/6, 2/3 = 4/6
<|0|> = (3 − 4)/6 = -1/6
<|1|> $\gcd(1, 6) = 1$
<|2|> = -1/6 + 3/2
<|3|> $\gcd(6, 2) = 2$
<|4|> $\text{lcm} = 3 × 2 = 6$
<|5|> -1/6 = -1/6, 3/2 = 9/6
<|6|> = (-1 + 9)/6 = 8/6
<|7|> $\gcd(8, 6) = 2$
<|8|> = 4/3
<|/S|>
<|A|>
4/3
<|/A|>
```

### 3.13.4

```text
===== seed 1  tokens 354  answer '9/8'
Work out $3/4 ÷ \frac{2}{3} − 2/3 \+ \frac{8}{12}$?
<|S|>
<|0|> 3/4 ÷ 2/3 − 2/3 + 8/12
<|1|> 8/12 → 2/3
<|2|> 3/4 ÷ 2/3 = 3/4 × 3/2
<|3|> 3/4 × 3/2 = (3 × 3)/(4 × 2) = 9/8
<|4|> = 9/8 − 2/3 + 2/3
<|5|> = 9/8 − 2/3
<|6|> $\gcd(8, 3) = 1$
<|7|> $\text{lcm} = 8 × 3 = 24$
<|8|> 9/8 = 27/24, 2/3 = 16/24
<|9|> = (27 − 16)/24 = 11/24
<|0|> $\gcd(11, 24) = 1$
<|1|> = 11/24 + 2/3
<|2|> $\gcd(24, 3) = 3$
<|3|> 11/24 = 11/24, 2/3 = 16/24
<|4|> = (11 + 16)/24 = 27/24
<|5|> $\gcd(27, 24) = 3$
<|6|> = 9/8
<|/S|>
<|A|>
9/8
<|/A|>

===== seed 2  tokens 354  answer '4/3'
Evaluate $1/2 − 2/3 \+ (\frac{3}{4} \div 3/6)$?
<|S|>
<|0|> 1/2 − 2/3 + (3/4 ÷ 3/6)
<|1|> 3/6 → 1/2
<|2|> (3/4 ÷ 1/2)
<|3|> 3/4 ÷ 1/2 = 3/4 × 2
<|4|> $\gcd(2, 4) = 2$ → 3/2 × 1
<|5|> = 3/2
<|6|> = 1/2 − 2/3 + 3/2
<|7|> = 1/2 − 2/3
<|8|> $\gcd(2, 3) = 1$
<|9|> $\text{lcm} = 2 × 3 = 6$
<|0|> 1/2 = 3/6, 2/3 = 4/6
<|1|> = (3 − 4)/6 = -1/6
<|2|> $\gcd(1, 6) = 1$
<|3|> = -1/6 + 3/2
<|4|> $\gcd(6, 2) = 2$
<|5|> $\text{lcm} = 3 × 2 = 6$
<|6|> -1/6 = -1/6, 3/2 = 9/6
<|7|> = (-1 + 9)/6 = 8/6
<|8|> $\gcd(8, 6) = 2$
<|9|> = 4/3
<|/S|>
<|A|>
4/3
<|/A|>
```

### 3.14

```text
===== seed 1  tokens 52  answer '0.98'
Change $\frac{49}{50}$ to decimal?
<|S|>
<|0|> 49/50 → decimal
<|1|> 49 ÷ 50 = 0.98
<|/S|>
<|A|>
0.98
<|/A|>

===== seed 2  tokens 78  answer '0.1̄4̄2̄8̄5̄7̄'
Write $\frac{1}{7}$ to decimal?
<|S|>
<|0|> 1/7 → decimal
<|1|> 1 ÷ 7 = 0.1̄4̄2̄8̄5̄7̄
<|/S|>
<|A|>
0.1̄4̄2̄8̄5̄7̄
<|/A|>
```

## 4. Instance and IR

Two-operand and multistep lanes (`op_k` ∈ {`+`, `−`, `×`, `÷`}; a bracket in
the question is a bracket in the expression):

```text
facts:     n1 := 1, d1 := 2, n2 := 14, d2 := 45, n3 := 24, d3 := 29, n4 := 1, d4 := 3   (3.13 seed 1)
relations: f_k := n_k ÷ d_k
           ans := f1 ÷ f2 ÷ (f3 − f4)
query:     ans
answer_type: rational
```

3.12: `ans := rel(f1, f2)` with `rel` ∈ {`<`, `>`, `=`}; the DSL answer writes
`f1 rel f2` with the operands as the question writes them (`18/32 > 17/77`).
3.14: `ans := n ÷ d`, rendered as a decimal (`0.98`, or `0.1̄4̄2̄8̄5̄7̄` with a
combining overline on each repeating digit).

- Comparator: `type: rational` for every value lane (an integer answer such as
  3.13.4 seed 5's `1` reads as a rational); `type: record` for 3.12 with three
  `read:` lines, one per relation.
- The generators build the question from the same variables as the answer
  (`advanced_v2.py:423`, `:556`, `:830`, `:965`, `:1260`, `:1672`). Migration
  note: emit the IR from the unreduced operands after any operand swap, as the
  pilot family `core.md` §4.2 says for 3.3-3.7.1.

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every arithmetic lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes each `n/d` or `\frac{n}{d}` as an unreduced exact fraction, a mixed literal as `w + Fraction(n, d)`, and the operators with their brackets. Two emitters apply, `int/Fraction` (`Fraction(n, d)`) and `sympy numbers` (`sympy.Rational(n, d)`); the draw key picks one (§8.4.3), and both print the same response. The `bind:` slots, predicates and per-spelling templates the text below describes are retired; the `degenerate:` lines are kept. 3.12 and 3.15.4 are `op: search('Fill in', q) => fill_relation(m1)` / `op: relation(m1, m2)`: the program binds both operands as sympy numbers and prints the record `(3/19, '<', 33/74)`, where the template printed the `Fraction` repr (DESIGN-GUIDE N-30). 3.14 is S3-DEC's `to_decimal(m1)`. Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

**Operator positions.** The question reader (`lane_spec.QuestionAtoms`) lists
every operator glyph inside `$...$`, and the bar of a fraction written `n/d`
is one of them; `\frac{n}{d}` has none. So the question position of the k-th
operator depends on how many operands before it are written with a bar. The
`bind:` lines of a lane select by that spelling: each is one exact pattern of
the `$...$` span (an operand is `\d+/\d+` or `\\frac[{}\d]+`, an operator
`\S+`), and names the operator positions `@k=oN` for it. The patterns are
disjoint, so exactly one line selects each question. A lane with `n` operands
has `2^(n-1)` lines (the last operand's spelling moves no operator).

**Parentheses.** 3.13 and 3.13.4 write `(A o1 B) o2 C o3 D` or
`A o1 B o2 (C o3 D)` on some draws. The canonical printer keeps a bracket only
where precedence needs it: the left group when `o1` is `+`/`−` and `o2` is
`×`/`÷`, the right group when `o3` does not bind tighter than `o2`. So each
bracket shape has two program templates (kept, dropped), and the bind lines of
that shape name the operator classes that decide it (`(?:\\?[+-]|−)` for
`+`/`−`, `(?:\\times|\\div|[×*÷/])` for `×`/`÷`). The bind lines were generated
from this rule by a scratch script and checked on every draw of seeds 1-400
(§5.1); the script is not part of the tree, and the lint re-checks every draw
(L84, L85).

Largest admitted record of seeds 1-400: seed 141, 73 tokens.

```lane
stage: 3.7.2
lane: fraction_small_2digit_denom_add_sub
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.7.2
lane: fraction_small_2digit_denom_add_sub
seed: 1
source: sampler
tool: python
kind: value
tokens: 59
---
Work out $8/12 + \frac{7}{18}$?
<|tool|>python
from fractions import Fraction
print(Fraction(8, 12) + Fraction(7, 18))
<|/tool|>
<|A|>19/18<|/A|><|endoftext|>
```

```record
stage: 3.7.2
lane: fraction_small_2digit_denom_add_sub
seed: 2
source: sampler
tool: python
kind: value
tokens: 60
---
Evaluate $\frac{5}{10} + 10/15$?
<|tool|>python
from fractions import Fraction
print(Fraction(5, 10) + Fraction(10, 15))
<|/tool|>
<|A|>7/6<|/A|><|endoftext|>
```

```record
stage: 3.7.2
lane: fraction_small_2digit_denom_add_sub
seed: 141
source: sampler
tool: python
kind: value
tokens: 73
---
What is the value of $\frac{23}{14} \+ 11/18$?
<|tool|>python
import sympy
print(sympy.Rational(23, 14) + sympy.Rational(11, 18))
<|/tool|>
<|A|>142/63<|/A|><|endoftext|>
```

```record
stage: 3.7.2
lane: fraction_small_2digit_denom_add_sub
seed: 177
source: sampler
tool: python
kind: value
tokens: 71
---
Compute the value of $\frac{13}{14} \+ \frac{38}{18}$?
<|tool|>python
from fractions import Fraction
print(Fraction(13, 14) + Fraction(38, 18))
<|/tool|>
<|A|>383/126<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 337, 80 tokens.

```lane
stage: 3.8
lane: fraction_2digit_denom_add_sub
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.8
lane: fraction_2digit_denom_add_sub
seed: 1
source: sampler
tool: python
kind: value
tokens: 70
---
Work out $13/18 \+ \frac{121}{63}$?
<|tool|>python
import sympy
print(sympy.Rational(13, 18) + sympy.Rational(121, 63))
<|/tool|>
<|A|>37/14<|/A|><|endoftext|>
```

```record
stage: 3.8
lane: fraction_2digit_denom_add_sub
seed: 2
source: sampler
tool: python
kind: value
tokens: 67
---
Evaluate $\frac{11}{12} + 123/42$?
<|tool|>python
from fractions import Fraction
print(Fraction(11, 12) + Fraction(123, 42))
<|/tool|>
<|A|>323/84<|/A|><|endoftext|>
```

```record
stage: 3.8
lane: fraction_2digit_denom_add_sub
seed: 337
source: sampler
tool: python
kind: value
tokens: 80
---
What is the value of $\frac{47}{70} \+ \frac{253}{90}$?
<|tool|>python
import sympy
print(sympy.Rational(47, 70) + sympy.Rational(253, 90))
<|/tool|>
<|A|>1,097/315<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 134, 78 tokens.

```lane
stage: 3.9
lane: fraction_2digit_denom_mul_div
tool: python
type: rational
degenerate: n[0] == n[1] or n[2] == n[3]
op: evaluate(m1)
```

```record
stage: 3.9
lane: fraction_2digit_denom_mul_div
seed: 1
source: sampler
tool: python
kind: value
tokens: 72
---
Work out $\frac{49}{82} × 17/18$?
<|tool|>python
import sympy
print(sympy.Rational(49, 82) * sympy.Rational(17, 18))
<|/tool|>
<|A|>833/1,476<|/A|><|endoftext|>
```

```record
stage: 3.9
lane: fraction_2digit_denom_mul_div
seed: 2
source: sampler
tool: python
kind: value
tokens: 64
---
Evaluate $6/21 * 11/56$?
<|tool|>python
import sympy
print(sympy.Rational(6, 21) * sympy.Rational(11, 56))
<|/tool|>
<|A|>11/196<|/A|><|endoftext|>
```

```record
stage: 3.9
lane: fraction_2digit_denom_mul_div
seed: 134
source: sampler
tool: python
kind: value
tokens: 78
---
Compute the value of $\frac{13}{76} / \frac{47}{81}$?
<|tool|>python
import sympy
print(sympy.Rational(13, 76) / sympy.Rational(47, 81))
<|/tool|>
<|A|>1,053/3,572<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 125, 77 tokens.

```lane
stage: 3.10.1
lane: fraction_3digit_denom_add_sub_1d_num
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.10.1
lane: fraction_3digit_denom_add_sub_1d_num
seed: 1
source: sampler
tool: python
kind: value
tokens: 68
---
Work out $\frac{8}{164} \+ \frac{8}{574}$?
<|tool|>python
from fractions import Fraction
print(Fraction(8, 164) + Fraction(8, 574))
<|/tool|>
<|A|>18/287<|/A|><|endoftext|>
```

```record
stage: 3.10.1
lane: fraction_3digit_denom_add_sub_1d_num
seed: 2
source: sampler
tool: python
kind: value
tokens: 67
---
Evaluate $\frac{3}{120} + \frac{5}{420}$?
<|tool|>python
from fractions import Fraction
print(Fraction(3, 120) + Fraction(5, 420))
<|/tool|>
<|A|>31/840<|/A|><|endoftext|>
```

```record
stage: 3.10.1
lane: fraction_3digit_denom_add_sub_1d_num
seed: 93
source: sampler
tool: python
kind: value
tokens: 73
---
What is the value of $\frac{6}{170} \- \frac{3}{272}$?
<|tool|>python
from fractions import Fraction
print(Fraction(6, 170) - Fraction(3, 272))
<|/tool|>
<|A|>33/1,360<|/A|><|endoftext|>
```

```record
stage: 3.10.1
lane: fraction_3digit_denom_add_sub_1d_num
seed: 125
source: sampler
tool: python
kind: value
tokens: 77
---
What is the value of $\frac{3}{524} \+ \frac{3}{917}$?
<|tool|>python
import sympy
print(sympy.Rational(3, 524) + sympy.Rational(3, 917))
<|/tool|>
<|A|>33/3,668<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 359, 83 tokens.

```lane
stage: 3.10.2
lane: fraction_3digit_denom_add_sub_2d_num
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.10.2
lane: fraction_3digit_denom_add_sub_2d_num
seed: 1
source: sampler
tool: python
kind: value
tokens: 77
---
Work out $\frac{64}{164} \+ \frac{61}{574}$?
<|tool|>python
import sympy
print(sympy.Rational(64, 164) + sympy.Rational(61, 574))
<|/tool|>
<|A|>285/574<|/A|><|endoftext|>
```

```record
stage: 3.10.2
lane: fraction_3digit_denom_add_sub_2d_num
seed: 2
source: sampler
tool: python
kind: value
tokens: 70
---
Evaluate $\frac{22}{120} + \frac{33}{420}$?
<|tool|>python
from fractions import Fraction
print(Fraction(22, 120) + Fraction(33, 420))
<|/tool|>
<|A|>11/42<|/A|><|endoftext|>
```

```record
stage: 3.10.2
lane: fraction_3digit_denom_add_sub_2d_num
seed: 376
source: sampler
tool: python
kind: value
tokens: 82
---
What is the value of $\frac{86}{364} \- \frac{55}{468}$?
<|tool|>python
import sympy
print(sympy.Rational(86, 364) - sympy.Rational(55, 468))
<|/tool|>
<|A|>389/3,276<|/A|><|endoftext|>
```

```record
stage: 3.10.2
lane: fraction_3digit_denom_add_sub_2d_num
seed: 359
source: sampler
tool: python
kind: value
tokens: 83
---
Find the value of $\frac{73}{512} \+ \frac{97}{576}$?
<|tool|>python
import sympy
print(sympy.Rational(73, 512) + sympy.Rational(97, 576))
<|/tool|>
<|A|>1,433/4,608<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 330, 86 tokens.

```lane
stage: 3.10.3
lane: fraction_3digit_denom_add_sub_3d_num
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.10.3
lane: fraction_3digit_denom_add_sub_3d_num
seed: 1
source: sampler
tool: python
kind: value
tokens: 85
---
Work out $\frac{127}{164} \+ \frac{484}{574}$?
<|tool|>python
import sympy
print(sympy.Rational(127, 164) + sympy.Rational(484, 574))
<|/tool|>
<|A|>1,857/1,148<|/A|><|endoftext|>
```

```record
stage: 3.10.3
lane: fraction_3digit_denom_add_sub_3d_num
seed: 2
source: sampler
tool: python
kind: value
tokens: 78
---
Evaluate $107/120 \+ \frac{377}{420}$?
<|tool|>python
import sympy
print(sympy.Rational(107, 120) + sympy.Rational(377, 420))
<|/tool|>
<|A|>501/280<|/A|><|endoftext|>
```

```record
stage: 3.10.3
lane: fraction_3digit_denom_add_sub_3d_num
seed: 376
source: sampler
tool: python
kind: value
tokens: 84
---
What is the value of $\frac{341}{364} \- \frac{218}{468}$?
<|tool|>python
from fractions import Fraction
print(Fraction(341, 364) - Fraction(218, 468))
<|/tool|>
<|A|>1,543/3,276<|/A|><|endoftext|>
```

```record
stage: 3.10.3
lane: fraction_3digit_denom_add_sub_3d_num
seed: 330
source: sampler
tool: python
kind: value
tokens: 86
---
Compute the value of $\frac{171}{304} + \frac{759}{760}$?
<|tool|>python
import sympy
print(sympy.Rational(171, 304) + sympy.Rational(759, 760))
<|/tool|>
<|A|>2,373/1,520<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 4, 75 tokens.

```lane
stage: 3.11.1
lane: fraction_mixed_denom_mul_div
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.11.1
lane: fraction_mixed_denom_mul_div
seed: 1
source: sampler
tool: python
kind: value
tokens: 66
---
Work out $2/82 * 2/361$?
<|tool|>python
import sympy
print(sympy.Rational(2, 82) * sympy.Rational(2, 361))
<|/tool|>
<|A|>2/14,801<|/A|><|endoftext|>
```

```record
stage: 3.11.1
lane: fraction_mixed_denom_mul_div
seed: 2
source: sampler
tool: python
kind: value
tokens: 61
---
Evaluate $3/469 * 2/21$?
<|tool|>python
from fractions import Fraction
print(Fraction(3, 469) * Fraction(2, 21))
<|/tool|>
<|A|>2/3,283<|/A|><|endoftext|>
```

```record
stage: 3.11.1
lane: fraction_mixed_denom_mul_div
seed: 250
source: sampler
tool: python
kind: value
tokens: 69
---
Figure out $\frac{2}{675} ÷ \frac{3}{61}$?
<|tool|>python
from fractions import Fraction
print(Fraction(2, 675) / Fraction(3, 61))
<|/tool|>
<|A|>122/2,025<|/A|><|endoftext|>
```

```record
stage: 3.11.1
lane: fraction_mixed_denom_mul_div
seed: 265
source: sampler
tool: python
kind: value
tokens: 72
---
What is the value of $\frac{9}{595} \div \frac{6}{71}$?
<|tool|>python
from fractions import Fraction
print(Fraction(9, 595) / Fraction(6, 71))
<|/tool|>
<|A|>213/1,190<|/A|><|endoftext|>
```

```record
stage: 3.11.1
lane: fraction_mixed_denom_mul_div
seed: 4
source: sampler
tool: python
kind: value
tokens: 75
---
What is the value of $\frac{2}{48} \times \frac{7}{838}$?
<|tool|>python
import sympy
print(sympy.Rational(2, 48) * sympy.Rational(7, 838))
<|/tool|>
<|A|>7/20,112<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 134, 78 tokens.

```lane
stage: 3.11.2
lane: fraction_3digit_denom_mul_div_1d_num
tool: python
type: rational
degenerate: not search('÷|\\\\div| / ', q) and max(abs(n[0] * n[2]), abs(n[1] * n[3])) >= 100000 * gcd(n[0] * n[2], n[1] * n[3])
op: evaluate(m1)
```

```record
stage: 3.11.2
lane: fraction_3digit_denom_mul_div_1d_num
seed: 2
source: sampler
tool: python
kind: value
tokens: 68
---
Evaluate $2/193 * 3/469$?
<|tool|>python
import sympy
print(sympy.Rational(2, 193) * sympy.Rational(3, 469))
<|/tool|>
<|A|>6/90,517<|/A|><|endoftext|>
```

```record
stage: 3.11.2
lane: fraction_3digit_denom_mul_div_1d_num
seed: 250
source: sampler
tool: python
kind: value
tokens: 77
---
Figure out $\frac{3}{511} \div \frac{2}{675}$?
<|tool|>python
import sympy
print(sympy.Rational(3, 511) / sympy.Rational(2, 675))
<|/tool|>
<|A|>2,025/1,022<|/A|><|endoftext|>
```

```record
stage: 3.11.2
lane: fraction_3digit_denom_mul_div_1d_num
seed: 134
source: sampler
tool: python
kind: value
tokens: 78
---
Compute the value of $\frac{4}{635} / \frac{9}{843}$?
<|tool|>python
import sympy
print(sympy.Rational(4, 635) / sympy.Rational(9, 843))
<|/tool|>
<|A|>1,124/1,905<|/A|><|endoftext|>
```

```record
stage: 3.11.2
lane: fraction_3digit_denom_mul_div_1d_num
seed: 3
source: sampler
tool: python
kind: value
tokens: 67
---
What is $9/706 * \frac{6}{233}$?
<|tool|>python
from fractions import Fraction
print(Fraction(9, 706) * Fraction(6, 233))
<|/tool|>
<|A|>27/82,249<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 64, 86 tokens.

```lane
stage: 3.11.3
lane: fraction_3digit_denom_mul_div_2d_num
tool: python
type: rational
degenerate: not search('÷|\\\\div| / ', q) and max(abs(n[0] * n[2]), abs(n[1] * n[3])) >= 100000 * gcd(n[0] * n[2], n[1] * n[3])
op: evaluate(m1)
```

```record
stage: 3.11.3
lane: fraction_3digit_denom_mul_div_2d_num
seed: 1
source: sampler
tool: python
kind: value
tokens: 76
---
Work out $\frac{98}{682} × 33/164$?
<|tool|>python
import sympy
print(sympy.Rational(98, 682) * sympy.Rational(33, 164))
<|/tool|>
<|A|>147/5,084<|/A|><|endoftext|>
```

```record
stage: 3.11.3
lane: fraction_3digit_denom_mul_div_2d_num
seed: 2
source: sampler
tool: python
kind: value
tokens: 74
---
Evaluate $11/193 * 22/469$?
<|tool|>python
import sympy
print(sympy.Rational(11, 193) * sympy.Rational(22, 469))
<|/tool|>
<|A|>242/90,517<|/A|><|endoftext|>
```

```record
stage: 3.11.3
lane: fraction_3digit_denom_mul_div_2d_num
seed: 64
source: sampler
tool: python
kind: value
tokens: 86
---
What is the value of $\frac{81}{227} ÷ \frac{52}{727}$?
<|tool|>python
import sympy
print(sympy.Rational(81, 227) / sympy.Rational(52, 727))
<|/tool|>
<|A|>58,887/11,804<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 49, 89 tokens.

```lane
stage: 3.11.4
lane: fraction_3digit_denom_mul_div_3d_num
tool: python
type: rational
degenerate: not search('÷|\\\\div| / ', q) and max(abs(n[0] * n[2]), abs(n[1] * n[3])) >= 100000 * gcd(n[0] * n[2], n[1] * n[3])
degenerate: search('÷|\\\\div| / ', q) and max(abs(n[0] * n[3]), abs(n[1] * n[2])) >= 100000 * gcd(n[0] * n[3], n[1] * n[2])
op: evaluate(m1)
```

```record
stage: 3.11.4
lane: fraction_3digit_denom_mul_div_3d_num
seed: 1
source: sampler
tool: python
kind: value
tokens: 79
---
Work out $\frac{868}{682} \times 783/921$?
<|tool|>python
from fractions import Fraction
print(Fraction(868, 682) * Fraction(783, 921))
<|/tool|>
<|A|>3,654/3,377<|/A|><|endoftext|>
```

```record
stage: 3.11.4
lane: fraction_3digit_denom_mul_div_3d_num
seed: 2
source: sampler
tool: python
kind: value
tokens: 78
---
Evaluate $\frac{87}{193} × 856/469$?
<|tool|>python
from fractions import Fraction
print(Fraction(87, 193) * Fraction(856, 469))
<|/tool|>
<|A|>74,472/90,517<|/A|><|endoftext|>
```

```record
stage: 3.11.4
lane: fraction_3digit_denom_mul_div_3d_num
seed: 49
source: sampler
tool: python
kind: value
tokens: 89
---
What is the value of $\frac{424}{452} * \frac{332}{213}$?
<|tool|>python
import sympy
print(sympy.Rational(424, 452) * sympy.Rational(332, 213))
<|/tool|>
<|A|>35,192/24,069<|/A|><|endoftext|>
```

```record
stage: 3.11.4
lane: fraction_3digit_denom_mul_div_3d_num
seed: 4
source: sampler
tool: python
kind: value
tokens: 83
---
What is the value of $106/410 \times \frac{406}{838}$?
<|tool|>python
from fractions import Fraction
print(Fraction(106, 410) * Fraction(406, 838))
<|/tool|>
<|A|>10,759/85,895<|/A|><|endoftext|>
```

3.12 prints a tuple of the DSL answer's fields in its order (STYLE.md §4.4,
"several fields"): the first fraction, the relation as a conditional
expression over the three labels, the second fraction. `x` and `y` are bound
because each is read three times (§4.3 names rule); the question names neither,
so the block fixes the names. `=` is reachable (the generator compares
`n1 * d2` with `d1 * n2`, `advanced_v2.py:935-940`) although seeds 1-400 draw
none, so the conditional carries it (STYLE.md §4.4: every branch the question
can reach).

Largest admitted record of seeds 1-400: seed 68, 105 tokens.

```lane
stage: 3.12
lane: fraction_comparison
tool: python
type: record
read: $0 < $1 => ($0, '<', $1)
read: $0 > $1 => ($0, '>', $1)
read: $0 = $1 => ($0, '=', $1)
op: search('Fill in', q) => fill_relation(m1)
op: relation(m1, m2)
```

```record
stage: 3.12
lane: fraction_comparison
seed: 1
source: sampler
tool: python
kind: value
tokens: 99
---
Fill in the relation: $\frac{3}{19} ? 33/74$.
<|tool|>python
import sympy
x = sympy.Rational(3, 19)
y = sympy.Rational(33, 74)
print((x, '<' if x < y else '>' if x > y else '=', y))
<|/tool|>
<|A|>3/19 < 33/74<|/A|><|endoftext|>
```

```record
stage: 3.12
lane: fraction_comparison
seed: 2
source: sampler
tool: python
kind: value
tokens: 93
---
Which relation holds between $\frac{2}{9}$ and $6/13$?
<|tool|>python
import sympy
x = sympy.Rational(2, 9)
y = sympy.Rational(6, 13)
print((x, '<' if x < y else '>' if x > y else '=', y))
<|/tool|>
<|A|>2/9 < 6/13<|/A|><|endoftext|>
```

```record
stage: 3.12
lane: fraction_comparison
seed: 341
source: sampler
tool: python
kind: value
tokens: 104
---
Which relation holds between $\frac{73}{76}$ and $\frac{10}{40}$?
<|tool|>python
import sympy
x = sympy.Rational(73, 76)
y = sympy.Rational(10, 40)
print((x, '<' if x < y else '>' if x > y else '=', y))
<|/tool|>
<|A|>73/76 > 10/40<|/A|><|endoftext|>
```

```record
stage: 3.12
lane: fraction_comparison
seed: 68
source: sampler
tool: python
kind: value
tokens: 105
---
Fill in the relation: $\frac{89}{96} ? \frac{48}{61}$.
<|tool|>python
import sympy
x = sympy.Rational(89, 96)
y = sympy.Rational(48, 61)
print((x, '<' if x < y else '>' if x > y else '=', y))
<|/tool|>
<|A|>89/96 > 48/61<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 193, 127 tokens.

```lane
stage: 3.13
lane: fraction_multistep
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.13
lane: fraction_multistep
seed: 1
source: sampler
tool: python
kind: value
tokens: 115
---
Work out $1/2 ÷ \frac{14}{45} ÷ (\frac{24}{29} - 1/3)$?
<|tool|>python
import sympy
print(sympy.Rational(1, 2) / sympy.Rational(14, 45) / (sympy.Rational(24, 29) - sympy.Rational(1, 3)))
<|/tool|>
<|A|>3,915/1,204<|/A|><|endoftext|>
```

```record
stage: 3.13
lane: fraction_multistep
seed: 2
source: sampler
tool: python
kind: value
tokens: 105
---
Evaluate $17/25 \times 36/45 * 8/13 * \frac{24}{28}$?
<|tool|>python
from fractions import Fraction
print(Fraction(17, 25) * Fraction(36, 45) * Fraction(8, 13) * Fraction(24, 28))
<|/tool|>
<|A|>3,264/11,375<|/A|><|endoftext|>
```

```record
stage: 3.13
lane: fraction_multistep
seed: 11
source: sampler
tool: python
kind: value
tokens: 110
---
Find the value of $(1/17 \- \frac{11}{31}) * 19/30 ÷ \frac{9}{14}$?
<|tool|>python
from fractions import Fraction
print((Fraction(1, 17) - Fraction(11, 31)) * Fraction(19, 30) / Fraction(9, 14))
<|/tool|>
<|A|>−6,916/23,715<|/A|><|endoftext|>
```

```record
stage: 3.13
lane: fraction_multistep
seed: 161
source: sampler
tool: python
kind: value
tokens: 115
---
Calculate $\frac{14}{35} ÷ \frac{11}{37} \+ \frac{15}{16} / 38/42$?
<|tool|>python
from fractions import Fraction
print(Fraction(14, 35) / Fraction(11, 37) + Fraction(15, 16) / Fraction(38, 42))
<|/tool|>
<|A|>39,821/16,720<|/A|><|endoftext|>
```

```record
stage: 3.13
lane: fraction_multistep
seed: 274
source: sampler
tool: python
kind: value
tokens: 119
---
Compute the value of $\frac{20}{23} + \frac{21}{22} ÷ \frac{33}{46} * \frac{5}{39}$?
<|tool|>python
from fractions import Fraction
print(Fraction(20, 23) + Fraction(21, 22) / Fraction(33, 46) * Fraction(5, 39))
<|/tool|>
<|A|>112,895/108,537<|/A|><|endoftext|>
```

```record
stage: 3.13
lane: fraction_multistep
seed: 193
source: sampler
tool: python
kind: value
tokens: 127
---
Find the value of $\frac{28}{50} + \frac{23}{43} * \frac{5}{7} ÷ \frac{17}{23}$?
<|tool|>python
import sympy
print(sympy.Rational(28, 50) + sympy.Rational(23, 43) * sympy.Rational(5, 7) / sympy.Rational(17, 23))
<|/tool|>
<|A|>137,763/127,925<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 112, 101 tokens.

```lane
stage: 3.13.1
lane: fraction_multistep_2op_addsub
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.13.1
lane: fraction_multistep_2op_addsub
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Work out $5/6 - \frac{2}{4} \- \frac{4}{5}$?
<|tool|>python
import sympy
print(sympy.Rational(5, 6) - sympy.Rational(2, 4) - sympy.Rational(4, 5))
<|/tool|>
<|A|>−7/15<|/A|><|endoftext|>
```

```record
stage: 3.13.1
lane: fraction_multistep_2op_addsub
seed: 2
source: sampler
tool: python
kind: value
tokens: 76
---
Evaluate $\frac{1}{3} − \frac{2}{4} − \frac{6}{7}$?
<|tool|>python
from fractions import Fraction
print(Fraction(1, 3) - Fraction(2, 4) - Fraction(6, 7))
<|/tool|>
<|A|>−43/42<|/A|><|endoftext|>
```

```record
stage: 3.13.1
lane: fraction_multistep_2op_addsub
seed: 112
source: sampler
tool: python
kind: value
tokens: 101
---
Find $\frac{10}{17} \+ \frac{15}{16} \- \frac{13}{15}$?
<|tool|>python
import sympy
print(sympy.Rational(10, 17) + sympy.Rational(15, 16) - sympy.Rational(13, 15))
<|/tool|>
<|A|>2,689/4,080<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 186, 98 tokens.

```lane
stage: 3.13.2
lane: fraction_multistep_2op_mixed
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.13.2
lane: fraction_multistep_2op_mixed
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Work out $5/6 \div \frac{2}{4} ÷ \frac{4}{5}$?
<|tool|>python
from fractions import Fraction
print(Fraction(5, 6) / Fraction(2, 4) / Fraction(4, 5))
<|/tool|>
<|A|>25/12<|/A|><|endoftext|>
```

```record
stage: 3.13.2
lane: fraction_multistep_2op_mixed
seed: 2
source: sampler
tool: python
kind: value
tokens: 80
---
Evaluate $\frac{1}{3} * \frac{2}{4} * \frac{6}{7}$?
<|tool|>python
import sympy
print(sympy.Rational(1, 3) * sympy.Rational(2, 4) * sympy.Rational(6, 7))
<|/tool|>
<|A|>1/7<|/A|><|endoftext|>
```

```record
stage: 3.13.2
lane: fraction_multistep_2op_mixed
seed: 186
source: sampler
tool: python
kind: value
tokens: 98
---
Determine $\frac{11}{12} + \frac{14}{15} ÷ \frac{15}{19}$?
<|tool|>python
import sympy
print(sympy.Rational(11, 12) + sympy.Rational(14, 15) / sympy.Rational(15, 19))
<|/tool|>
<|A|>1,889/900<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 171, 114 tokens.

```lane
stage: 3.13.3
lane: fraction_multistep_3op
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.13.3
lane: fraction_multistep_3op
seed: 1
source: sampler
tool: python
kind: value
tokens: 97
---
Work out $3/4 \div 2/3 \- \frac{2}{3} \+ 8/12$?
<|tool|>python
import sympy
print(sympy.Rational(3, 4) / sympy.Rational(2, 3) - sympy.Rational(2, 3) + sympy.Rational(8, 12))
<|/tool|>
<|A|>9/8<|/A|><|endoftext|>
```

```record
stage: 3.13.3
lane: fraction_multistep_3op
seed: 2
source: sampler
tool: python
kind: value
tokens: 93
---
Evaluate $1/2 − 2/3 \+ 3/4 \div \frac{3}{6}$?
<|tool|>python
import sympy
print(sympy.Rational(1, 2) - sympy.Rational(2, 3) + sympy.Rational(3, 4) / sympy.Rational(3, 6))
<|/tool|>
<|A|>4/3<|/A|><|endoftext|>
```

```record
stage: 3.13.3
lane: fraction_multistep_3op
seed: 160
source: sampler
tool: python
kind: value
tokens: 101
---
Find the value of $\frac{2}{3} \- \frac{3}{10} ÷ \frac{6}{8} \div \frac{8}{15}$?
<|tool|>python
from fractions import Fraction
print(Fraction(2, 3) - Fraction(3, 10) / Fraction(6, 8) / Fraction(8, 15))
<|/tool|>
<|A|>−1/12<|/A|><|endoftext|>
```

```record
stage: 3.13.3
lane: fraction_multistep_3op
seed: 171
source: sampler
tool: python
kind: value
tokens: 114
---
Determine $\frac{7}{15} \times \frac{2}{10} \times \frac{11}{12} − \frac{2}{4}$?
<|tool|>python
import sympy
print(sympy.Rational(7, 15) * sympy.Rational(2, 10) * sympy.Rational(11, 12) - sympy.Rational(2, 4))
<|/tool|>
<|A|>−373/900<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 11, 115 tokens.

```lane
stage: 3.13.4
lane: fraction_multistep_parens
tool: python
type: rational
degenerate: len(n) == 4
op: evaluate(m1)
```

```record
stage: 3.13.4
lane: fraction_multistep_parens
seed: 1
source: sampler
tool: python
kind: value
tokens: 98
---
Work out $3/4 ÷ \frac{2}{3} − 2/3 \+ \frac{8}{12}$?
<|tool|>python
import sympy
print(sympy.Rational(3, 4) / sympy.Rational(2, 3) - sympy.Rational(2, 3) + sympy.Rational(8, 12))
<|/tool|>
<|A|>9/8<|/A|><|endoftext|>
```

```record
stage: 3.13.4
lane: fraction_multistep_parens
seed: 2
source: sampler
tool: python
kind: value
tokens: 95
---
Evaluate $1/2 − 2/3 \+ (\frac{3}{4} \div 3/6)$?
<|tool|>python
import sympy
print(sympy.Rational(1, 2) - sympy.Rational(2, 3) + sympy.Rational(3, 4) / sympy.Rational(3, 6))
<|/tool|>
<|A|>4/3<|/A|><|endoftext|>
```

```record
stage: 3.13.4
lane: fraction_multistep_parens
seed: 3
source: sampler
tool: python
kind: value
tokens: 105
---
What is $2/5 ÷ \frac{5}{8} \times (\frac{11}{12} − 1/3)$?
<|tool|>python
import sympy
print(sympy.Rational(2, 5) / sympy.Rational(5, 8) * (sympy.Rational(11, 12) - sympy.Rational(1, 3)))
<|/tool|>
<|A|>28/75<|/A|><|endoftext|>
```

```record
stage: 3.13.4
lane: fraction_multistep_parens
seed: 19
source: sampler
tool: python
kind: value
tokens: 89
---
Determine the value of $(1/2 - 4/5) × \frac{5}{8} + \frac{5}{6}$?
<|tool|>python
from fractions import Fraction
print((Fraction(1, 2) - Fraction(4, 5)) * Fraction(5, 8) + Fraction(5, 6))
<|/tool|>
<|A|>31/48<|/A|><|endoftext|>
```

```record
stage: 3.13.4
lane: fraction_multistep_parens
seed: 18
source: sampler
tool: python
kind: value
tokens: 105
---
Compute the value of $\frac{1}{4} ÷ \frac{6}{12} \- (\frac{2}{5} \div \frac{11}{12})$?
<|tool|>python
from fractions import Fraction
print(Fraction(1, 4) / Fraction(6, 12) - Fraction(2, 5) / Fraction(11, 12))
<|/tool|>
<|A|>7/110<|/A|><|endoftext|>
```

```record
stage: 3.13.4
lane: fraction_multistep_parens
seed: 11
source: sampler
tool: python
kind: value
tokens: 115
---
Find the value of $(\frac{9}{12} − 8/12) \+ \frac{2}{5} \div \frac{11}{12}$?
<|tool|>python
import sympy
print(sympy.Rational(9, 12) - sympy.Rational(8, 12) + sympy.Rational(2, 5) / sympy.Rational(11, 12))
<|/tool|>
<|A|>343/660<|/A|><|endoftext|>
```

3.14 prints the `Fraction`. The guess is the DSL decimal (`0.98`), and the
`rational` comparator reads both as `49/50`. A repeating decimal is written with
U+0304 combining overlines (`0.8̄` for `8/9`), which `comparator.read_guess`
does not read under any type, so those draws are dropped by a `degenerate:`
predicate on the question's numbers: the fraction is already in lowest terms
(`advanced_v2.py:1659`), so it repeats exactly when `n * 10^20` is not a
multiple of `d` (every denominator of seeds 1-400 is at most 100, so 20 places
cover any terminating expansion). The predicate reads the question only
(STYLE.md §6.4); it removes the repeating questions from the tool channel and
never conditions the answer.

Largest admitted record of seeds 1-400: seed 44, 48 tokens.

```lane
stage: 3.14
lane: fraction_to_decimal
tool: python
type: decimal
degenerate: n[0] * 100000000000000000000 % n[1] != 0
degenerate: n[0] * 100000 % n[1] != 0 and n[0] * 100000000000000000000 % n[1] == 0
op: to_decimal(m1)
```

```record
stage: 3.14
lane: fraction_to_decimal
seed: 1
source: sampler
tool: python
kind: value
tokens: 44
---
Change $\frac{49}{50}$ to decimal?
<|tool|>python
from decimal import Decimal
print(Decimal(49) / 50)
<|/tool|>
<|A|>0.98<|/A|><|endoftext|>
```

```record
stage: 3.14
lane: fraction_to_decimal
seed: 3
source: sampler
tool: python
kind: value
tokens: 43
---
Convert $5/32$ to decimal?
<|tool|>python
from decimal import Decimal
print(Decimal(5) / 32)
<|/tool|>
<|A|>0.15625<|/A|><|endoftext|>
```

```record
stage: 3.14
lane: fraction_to_decimal
seed: 44
source: sampler
tool: python
kind: value
tokens: 48
---
Express $\frac{23}{32}$ to decimal?
<|tool|>python
from decimal import Decimal
print(Decimal(23) / 32)
<|/tool|>
<|A|>0.71875<|/A|><|endoftext|>
```

### 5.1 Bulk check, seeds 1-400

A scratch script filled every draw of the 17 lanes (6,800 draws) with
`lane_spec.fill_python` from the blocks above, checked each fill against the
vendored canonical printer, ran it in-process and compared the printed value
with the DSL answer (`rational`, or `record` through the `read:` lines for
3.12): 0 mismatches, 0 non-canonical fills, 0 draws without a bind line. The
lint repeats the check in the sandbox (L84, L85).

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`, `relation`, `fill_relation`, `to_decimal`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| Program element | Determined by |
|---|---|
| import line | `Fraction` is used (STYLE.md §4.2) |
| operands and order | the literals of the `$...$` span, left to right |
| each literal | `Fraction(n, d)` unreduced, for `n/d` and `\frac{n}{d}` alike |
| operators | the glyph at that position (`\+`, `\-`, `−`, `×`, `\times`, `*`, `÷`, `\div`, and ` / ` between two fractions) |
| brackets | the question's, minus the ones precedence makes redundant (canonical printer) |
| 3.12 names | `x`, `y`, fixed by the block |
| output | `print` of the value; 3.12 the tuple of the answer's fields |
| guess | the DSL answer (STYLE.md §3) |

No hidden choice: every draw is filled by exactly one bind line, and the
question's standard precedence gives the DSL answer on 6,000 of 6,000 expression
draws (checked by evaluating the transcription). Same question with two
answers inside a stage: 0 in every stage.

**Answer equals an operand.** 3.7.2 (3 draws, seeds 234, 237, 311), 3.10.1
(2), 3.13.1 (8), 3.13.2 (8), 3.13.3 (9) and 3.13.4 (11) have draws whose value
equals an operand's (`8/10 − 6/15 = 2/5`, `9/17 + 12/18 − 4/6 = 9/17`). Each
needs the computation to find out (`12/18 = 4/6` must be seen), so they stay,
as the pilot kept `a − b = b` in 3.3. 3.9's factor or divisor `k/k`
(`25/43 × 13/13`) makes the answer the other operand, so admission drops it
(§8 B-2), as the pilot dropped a factor of 1 in 4.4.3.

Rejected program forms: `Fraction(1, 2)` for `2/4` (hidden reduction), the
question's redundant brackets kept (not the canonical print), `sympy.Rational`
(a second spelling), a program that brings the fractions to a common
denominator (performs the hand step), for 3.12 `print('<' if ... else '>')`
alone (the guess carries both operands; L88 needs every captured field in the
comparison), for 3.14 any decimal-string formatting (STYLE.md §4.4).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies. Phrases that would change an
answer's form ("as a mixed number", "as a decimal" outside 3.14, "simplify
first") must stay out of any future bank.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Operator glyphs are math notation only: never `\+` or `\-` (`SYMBOL_VARIANTS` in `core/symbol_spin.py`, drawn by `spin_plus`/`spin_minus`, `advanced_v2.py:421`, `:1246-1248`). | seeds 1-400: 3.13 s3 `\+`, 3.7.2 s3 `\+` | does not block: both transcribe to `+`/`-` |
| B-2 | A mul/div stage never draws a factor or divisor `k/k`: the answer is then the other operand. | 3.9: 6/400 (seeds 39, 206, 343, 369, 379, 381; `25/43 × 13/13` → `25/43`) | does not block the lane: `degenerate: n[0] == n[1] or n[2] == n[3]` |
| B-3 | An imperative query does not end in `?` ("Work out $...$?"). | every §3 record | does not block |
| B-4 | Repeating decimals use a notation STYLE.md §3.1 defines and the comparator reads. The DSL marks the repetend with a U+0304 combining overline on each digit (`0.1̄4̄2̄8̄5̄7̄`); no comparator type reads it, so the tool channel of the old stage sees only terminating decimals. A notation for a repetend needs a STYLE.md version bump (for example `0.(142857)` read as a rational). | 184/400 draws repeat (seed 2 `1/7`, seed 5 `51/58`, seed 6 `8/9`) | blocks those draws: `degenerate:` keeps the 216 terminating ones; sibling request filed |
| B-5 | Each multistep stage draws its own instances. 3.13.4 repeats 3.13.3's instance of the same seed on 189/400 draws, and 3.13.2 repeats 3.13.1's on 26/400. | same-seed comparison of the transcribed programs, seeds 1-400 | does not block: the shared questions have one answer in both stages |
| B-6 | 3.13.4 ("multistep with parentheses") should put brackets on every draw, and only where they change the order. It brackets 152/400 draws, and on 66 of those the brackets are redundant (`(a × b) − c`). 3.13 is the same: 147/400, 74 redundant. | seeds 1-400 | does not block |
| B-7 | When the four-fraction expression raises `ZeroDivisionError` (a zero divisor after the bracketed part), `FractionMultiStepGenerator` falls back to a two-fraction `a + b` problem (`advanced_v2.py:1188-1197`), a shape the stage does not teach. Admission drops these draws (`degenerate: len(n) == 4`). Filed in the deferred-stage repair queue (D-32 d). | 3.13.4 seed 944 `$\frac{1}{2} \+ \frac{2}{5}$` → `9/10`; seed 1093 `$3/4 + 2/6$` → `13/12`; 0 of seeds 1-400, 2 of seeds 401-1200 | does not block |

## 9. Conventions

| ID | Convention | Reason | Rejected alternative |
|---|---|---|---|
| F-1 | Bind lines select by the exact spelling pattern of the `$...$` span, one line per pattern class, no default line. | A question the patterns do not cover fails the fill (a reject) instead of being filled with a wrong operator position. | One default line with `@k=o(2k)` (right only when every earlier operand is written with a bar). |
| F-2 | 3.12 binds its two fractions as `x`, `y`. | STYLE.md §4.3 names rule; the question names neither. | `a`, `b` (no difference in length; `x`, `y` match STYLE.md §5.2's first free names for values). |

## 10. Open questions for the maintainer

- **Q-1 (B-4).** The repeating decimals of 3.14 need a notation. The choice
  (`0.(142857)`, `0.1̅4̅…` kept and taught to the comparator, or a `p/q` answer)
  changes the DSL too, so it is a STYLE.md decision, not a family one.

## 11. Not verified

- The lint and admission runs are in the L34 gates file
  (`/tmp/claude-1000/b26/gates/L34.md`); this file does not restate them.
- Difficulties other than 1.0 were not sampled.
- The bind-line generator is a scratch script; its rule is §5, and the lint
  checks the result on seeds 1-400 only. A question spelling that seeds 1-400
  never draw (for example a bracket at a third position) has no bind line and is
  rejected at admission as a fill error, not filled wrongly.
- Review-only rules this file relies on (STYLE.md §10): the program transcribes
  the question (§4.3), the largest-instance record (§9).
