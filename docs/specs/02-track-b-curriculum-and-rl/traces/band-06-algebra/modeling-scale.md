# Trace family: algebra.modeling_scale (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build). The lint and admission results are in the L6B leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6B. Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200; the bind lines were also checked on seeds 1-8000).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family models a word problem as one linear equation (6.21.1), evaluates
an exponential model (6.21.2), does scientific-notation and
significant-figure arithmetic (6.22.1, 6.22.2) and evaluates or solves with
large numbers (6.22.3-6.22.5). 6.21.2, 6.22.1 and 6.22.2 answer a rounded
value, which an exact program cannot state: their lanes are `beside` or
`none`.

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/modeling_scale.py`.

| id | name | generator |
|---|---|---|
| 6.21.1 | Equation Modeling | `algebra_modeling_6_21_1` (`AlgebraModelingGenerator`, `modeling_scale.py:448`) |
| 6.21.2 | Exponential Modeling | `exponential_modeling_6_21_2` (`ExponentialModelingGenerator`, `modeling_scale.py:654`) |
| 6.22.1 | Scientific Notation Arithmetic | `scientific_notation_arithmetic_6_22_1` (`ScientificNotationArithmeticGenerator`, `modeling_scale.py:749`) |
| 6.22.2 | Significant Figures | `significant_figures_6_22_2` (`SignificantFiguresGenerator`, `modeling_scale.py:828`) |
| 6.22.3 | Large Formula Evaluation | `large_formula_evaluation_6_22_3` (`LargeFormulaEvaluationGenerator`, `modeling_scale.py:1093`) |
| 6.22.4 | Large Quadratic Evaluation | `large_quadratic_evaluation_6_22_4` (`LargeQuadraticEvaluationGenerator`, `modeling_scale.py:1144`) |
| 6.22.5 | Large Linear Equations | `large_linear_equations_6_22_5` (`LargeLinearEquationGenerator`, `modeling_scale.py:1220`) |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/modeling_scale.py
stages: 6.21.1 6.21.2 6.22.1 6.22.2 6.22.3 6.22.4 6.22.5
stage | lane | tool | status | note
6.21.1 | model_age | python | record | 32/32 admitted, 15 distinct answers
6.21.1 | model_mixture | python | beside | §8 B-1: the target is the midpoint of the two concentrations on 36/38 draws of seeds 1-400, so `x` copies the other volume
6.21.1 | model_age_zero_years | python | record | 43/43 admitted, 17 distinct answers
6.21.1 | model_percent_zero_rate | python | none | fold into model_percent (§8 B-2): a 0% change, the answer copies the value (37/37 draws of seeds 1-400)
6.21.1 | model_distance_boundary_rates | python | record | 31/36 admitted, 19 distinct answers; degenerate: rates that sum to 1, the answer copies the distance, 5/36 draws of seeds 1-400 (6/69 of 401-1200) (§8 B-3)
6.21.1 | model_work_boundary_pair | python | none | fold into model_work (§8 B-2): one instance, `99 h and 100 h` → `9,900/199`, on 38/38 draws of seeds 1-400
6.21.1 | model_distance | python | record | 31/31 admitted, 19 distinct answers
6.21.1 | model_mixture_zero_percent | python | none | fold into model_mixture (§8 B-2): the answer copies the stated volume (44/44 draws of seeds 1-400)
6.21.1 | model_percent | python | record | 38/38 admitted, 37 distinct answers
6.21.1 | model_percent_boundary_rate | python | record | 28/28 admitted, 26 distinct answers
6.21.1 | model_work | python | record | 35/35 admitted, 8 distinct answers
6.21.2 | exp_growth_zero_rate | python | none | fold into exp_growth_decay (§8 B-6): `r=0%`, the answer copies `P` (81/81 draws of seeds 1-400)
6.21.2 | exp_growth_decay | python | beside | §8 B-4: the DSL answer is computed from a rounded power; 56/89 draws of seeds 1-400 differ from the exact `P(1 ± r)^t`
6.21.2 | exp_decay_time_zero | python | none | fold into exp_growth_decay (§8 B-6): `t=0`, the answer copies `P` (79/79 draws of seeds 1-400)
6.21.2 | exp_decay_boundary_rate | python | beside | §8 B-5: the answer is rounded to 2 places, which the question never states; 45/72 draws of seeds 1-400 differ from the exact value
6.21.2 | exp_growth_sci_large | python | beside | §8 B-4: the DSL answer is computed from a rounded power; 53/79 draws of seeds 1-400 differ from the exact `P(1 + r)^t`
6.22.1 | sci_product | python | none | §6.2 the tool cannot state it: the answer is the product rounded to 3 significant figures (84/149 draws of seeds 1-400 differ from the exact product), a rounding the question never states and a Python record cannot write (§8 B-7)
6.22.1 | sci_power | python | none | §6.2 the tool cannot state it: the answer is the power rounded to 3 significant figures (85/120 draws of seeds 1-400 differ from the exact power), a rounding the question never states and a Python record cannot write (§8 B-7)
6.22.1 | sci_quotient | python | none | §6.2 the tool cannot state it: the answer is the quotient rounded to 3 significant figures (82/131 draws of seeds 1-400 differ from the exact quotient), a rounding the question never states and a Python record cannot write (§8 B-7)
6.22.2 | measurement_add_boundary | python | none | §6.2 the tool cannot state it: the answer's written precision is its content (`100.00`, `3 × 10^2`), which no comparator type reads (70 draws of seeds 1-400) (§8 B-8)
6.22.2 | measurement_add_sub | python | none | §6.2 the tool cannot state it: the answer's written precision is its content (`100.00`, `3 × 10^2`), which no comparator type reads (79 draws of seeds 1-400) (§8 B-8)
6.22.2 | measurement_mul_boundary | python | none | §6.2 the tool cannot state it: the answer's written precision is its content (`100.00`, `3 × 10^2`), which no comparator type reads (73 draws of seeds 1-400) (§8 B-8)
6.22.2 | measurement_sub_decimal | python | none | §6.2 the tool cannot state it: the answer's written precision is its content (`100.00`, `3 × 10^2`), which no comparator type reads (65 draws of seeds 1-400) (§8 B-8)
6.22.2 | measurement_mul_div | python | none | §6.2 the tool cannot state it: the answer's written precision is its content (`100.00`, `3 × 10^2`), which no comparator type reads (66 draws of seeds 1-400) (§8 B-8)
6.22.2 | measurement_div_boundary | python | none | §6.2 the tool cannot state it: the answer's written precision is its content (`100.00`, `3 × 10^2`), which no comparator type reads (47 draws of seeds 1-400) (§8 B-8)
6.22.3 | large_formula_eval | python | record | 7/400 admitted, 7 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 393/400 draws (maintainer ruling W2)
6.22.4 | large_quadratic_eval | python | record | 84/400 admitted, 84 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 316/400 draws (maintainer ruling W2)
6.22.5 | large_linear | python | record | 400/400 admitted, 371 distinct answers
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.21.1 Equation Modeling

```text
===== seed 1  tokens 96  answer '4'
A parent is 220 and a child is $x$. In 50 years the parent is 5 times the child. Find $x$.
<|S|>
<|0|> $220 + 50 = 5(x + 50)$
<|1|> $270 = 5x + 250$
<|2|> $20 = 5x$
<|3|> $x = 4$
<|/S|>
<|A|>
4
<|/A|>

===== seed 2  tokens 100  answer '2'
Mix $x$ L of 20% solution with 2 L of 0% solution to make 10%. Find $x$.
<|S|>
<|0|> $20x + 0(2) = 10(x + 2)$
<|1|> $20x + 0 = 10x + 20$
<|2|> $10x = 20$
<|3|> $x = 2$
<|/S|>
<|A|>
2
<|/A|>
```

### 6.21.2 Exponential Modeling

```text
===== seed 1  tokens 181  answer '100,000.00'
Evaluate zero-rate model $A=P(1 + r)^t$ with $P=1.000 × 10^5$, $r=0%$, $t=2$.
<|S|>
<|0|> $A = P(1 + r)^t$
<|1|> $P = 100,000 = 1.000 × 10^5$
<|2|> $A = (1.000 × 10^5)(1 + 0/100)^2$
<|3|> $A = (1.000 × 10^5)(1)^2$
<|4|> $(1)^2 = 1$
<|5|> $A = 100,000.00$
<|/S|>
<|A|>
100,000.00
<|/A|>

===== seed 2  tokens 326  answer '594,402.00'
$A = P(1 + r)^t$, $P=5.326 × 10^5$, $r=1%$, $t=11$. Find $A$.
<|S|>
<|0|> $A = P(1 + r)^t$
<|1|> $P = 532,600 = 5.326 × 10^5$
<|2|> $A = (5.326 × 10^5)(1 + 1/100)^11$
<|3|> $A = (5.326 × 10^5)(1.01)^11$
<|4|> $(1.01)^2 = 1.02$
<|5|> $(1.01)^5 = 1.02 × 1.02 × 1.01 = 1.051$
<|6|> $(1.01)^11 = 1.051^2 × 1.01 = 1.116$
<|7|> $m = 1.116(5.3 + 0.026)$
<|8|> $m = 5.915 + 0.02902 = 5.94402$
<|9|> $A = 5.94402 × 10^5 = 594,402.00$
<|/S|>
<|A|>
594,402.00
<|/A|>
```

### 6.22.1 Scientific Notation Arithmetic

```text
===== seed 1  tokens 120  answer '3.61 × 10^1'
Compute $(9.99 × 10^−6)(3.61 × 10^6)$.
<|S|>
<|0|> $(9.99 × 3.61) × 10^{−6 + 6}$
<|1|> $m = 36.1, e = 0$
<|2|> $raw = 36.1 × 10^0$
<|3|> $N = 3.61 × 10^1$
<|/S|>
<|A|>
3.61 × 10^1
<|/A|>

===== seed 2  tokens 118  answer '2.13 × 10^1'
Compute $(2.50 × 10^0)(8.53 × 10^0)$.
<|S|>
<|0|> $(2.50 × 8.53) × 10^{0 + 0}$
<|1|> $m = 21.3, e = 0$
<|2|> $raw = 21.3 × 10^0$
<|3|> $N = 2.13 × 10^1$
<|/S|>
<|A|>
2.13 × 10^1
<|/A|>
```

### 6.22.2 Significant Figures

```text
===== seed 1  tokens 84  answer '100.00'
Round the measured result of $99.95 + 0.05$.
<|S|>
<|0|> $99.95 + 0.05 = 100.00$
<|1|> $least decimal places = 2$
<|2|> $100.00 = 100.00$
<|/S|>
<|A|>
100.00
<|/A|>

===== seed 2  tokens 88  answer '10,000'
Compute $10000 + 0.05$ with measurement rounding.
<|S|>
<|0|> $10000 + 0.05 = 10000.05$
<|1|> $least decimal places = 0$
<|2|> $10000.05 = 10,000$
<|/S|>
<|A|>
10,000
<|/A|>
```

### 6.22.3 Large Formula Evaluation

```text
===== seed 1  tokens 396  answer '1,827,341'
Evaluate $V = lw + h$ for $l=18,271$, $w=100$, $h=241$.
<|S|>
<|0|> $V = 18,271 × 100 + 241$
<|1|> $18,271 × 100$
<|2|> $= (10,000 + 8,000 + 200 + 70 + 1) × 100$
<|3|> $= (10,000 × 100) + (8,000 × 100) + (200 × 100) + (70 × 100) + (1 × 100)$
<|4|> $1 × 100 = 100$
<|5|> $70 × 100 = 7,000$
<|6|> $200 × 100 = 20,000$
<|7|> $8,000 × 100 = 800,000$
<|8|> $10,000 × 100 = 1,000,000$
<|9|> $100 + 7,000 + 20,000 + 800,000 + 1,000,000$
<|0|> $C:0000000$
<|1|> $= 1,827,100$
<|2|> $V = 1,827,100 + 241$
<|3|> $V = 1,827,341$
<|/S|>
<|A|>
1,827,341
<|/A|>

===== seed 2  tokens 325  answer '3,360,689'
Evaluate $V = lw + h$ for $l=17,412$, $w=193$, $h=173$.
<|S|>
<|0|> $V = 17,412 × 193 + 173$
<|1|> $17,412 × 193$
<|2|> $= 17,412 × (100 + 90 + 3)$
<|3|> $= (17,412 × 100) + (17,412 × 90) + (17,412 × 3)$
<|4|> $17,412 × 3 = 52,236$
<|5|> $17,412 × 90 = 1,567,080$
<|6|> $17,412 × 100 = 1,741,200$
<|7|> $52,236 + 1,567,080 + 1,741,200$
<|8|> $C:1110100$
<|9|> $= 3,360,516$
<|0|> $V = 3,360,516 + 173$
<|1|> $V = 3,360,689$
<|/S|>
<|A|>
3,360,689
<|/A|>
```

### 6.22.4 Large Quadratic Evaluation

```text
===== seed 1  tokens 159  answer '62,241'
Evaluate $f(k) = 3k² − 100k + 62,898$ at $k=9$.
<|S|>
<|0|> $f(9) = 3(9)² − 100(9) + 62,898$
<|1|> $9 × 9$
<|2|> $= 81$
<|3|> $3 × 81 = 243$
<|4|> $−100 × 9 = −900$
<|5|> $f(9) = 243 − 900 + 62,898 = 62,241$
<|/S|>
<|A|>
62,241
<|/A|>

===== seed 2  tokens 323  answer '744,596'
Evaluate $f(t) = t² − 100t − 97,465$ at $t=969$.
<|S|>
<|0|> $f(969) = (969)² − 100(969) − 97,465$
<|1|> $969 × 969$
<|2|> $= 969 × (900 + 60 + 9)$
<|3|> $= (969 × 900) + (969 × 60) + (969 × 9)$
<|4|> $969 × 9 = 8,721$
<|5|> $969 × 60 = 58,140$
<|6|> $969 × 900 = 872,100$
<|7|> $8,721 + 58,140 + 872,100$
<|8|> $C:110000$
<|9|> $= 938,961$
<|0|> $−100 × 969 = −96,900$
<|1|> $f(969) = 938,961 − 96,900 − 97,465 = 744,596$
<|/S|>
<|A|>
744,596
<|/A|>
```

### 6.22.5 Large Linear Equations

```text
===== seed 1  tokens 384  answer '18,271'
Solve $10n − 520,501 = −337,791$.
<|S|>
<|0|> $10n − 520,501 = −337,791$
<|1|> $10n = −337,791 + 520,501$
<|2|> $10n = 182,710$
<|3|> $n = 182,710 ÷ 10$
<|4|> $182,710 → 18$
<|5|> $1 × 10 = 10$
<|6|> $18 − 10 = 8; Q = 1$
<|7|> $8 × 10 + 2 = 82$
<|8|> $8 × 10 = 80$
<|9|> $82 − 80 = 2; Q = 18$
<|0|> $2 × 10 + 7 = 27$
<|1|> $2 × 10 = 20$
<|2|> $27 − 20 = 7; Q = 182$
<|3|> $7 × 10 + 1 = 71$
<|4|> $7 × 10 = 70$
<|5|> $71 − 70 = 1; Q = 1,827$
<|6|> $1 × 10 + 0 = 10$
<|7|> $1 × 10 = 10$
<|8|> $10 − 10 = 0; Q = 18,271$
<|9|> $n = 18,271$
<|/S|>
<|A|>
18,271
<|/A|>

===== seed 2  tokens 444  answer '17,412'
Solve $193y − 379,596 = 2,980,920$.
<|S|>
<|0|> $193y − 379,596 = 2,980,920$
<|1|> $193y = 2,980,920 + 379,596$
<|2|> $193y = 3,360,516$
<|3|> $y = 3,360,516 ÷ 193$
<|4|> $3,360,516 → 336$
<|5|> $1 × 193 = 193$
<|6|> $336 − 193 = 143; Q = 1$
<|7|> $143 × 10 + 0 = 1,430$
<|8|> $7 × 193 = 1,351$
<|9|> $1,430 − 1,351 = 79; Q = 17$
<|0|> $79 × 10 + 5 = 795$
<|1|> $4 × 193 = 772$
<|2|> $795 − 772 = 23; Q = 174$
<|3|> $23 × 10 + 1 = 231$
<|4|> $1 × 193 = 193$
<|5|> $231 − 193 = 38; Q = 1,741$
<|6|> $38 × 10 + 6 = 386$
<|7|> $2 × 193 = 386$
<|8|> $386 − 386 = 0; Q = 17,412$
<|9|> $y = 17,412$
<|/S|>
<|A|>
17,412
<|/A|>
```

## 4. Instance and IR

```text
6.21.1  age | mixture | percent | distance | work    query := the unknown       type rational
6.21.2  A = P(1 ± r)^t                            query := A (rounded)       no exact type
6.22.1  (m1 × 10^e1) op (m2 × 10^e2)              query := 3 s.f. mantissa   no exact type
6.22.2  measured a op b                           query := sig. figures      no value
6.22.3  V = lw + h at l, w, h                     query := V                 type int
6.22.4  f(k) = a·k² + b·k + c at k                query := f(k)              type int
6.22.5  a·v + b = c                               query := v                 type int
```

## 5. Tool records

6.21.1 states the model as `sympy.Eq` and solves for the question's unknown
(percent lanes compute `P·(1 + r/100)` directly). 6.22.3 and 6.22.4
substitute the given values; 6.22.5 solves the equation.

### 6.21.1 Equation Modeling

Largest admitted record of seeds 1-400: seed 230, 93 tokens.

Records: seeds 1, 230 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.21.1
lane: model_age
tool: python
why-raw: NOT: the equation is the lane's reading of prose (ages, mixtures, rates, pipes); no op reads prose into an equation (op table §NOT). Restated by W-RES, 2026-10-01: the question states the quantities in words, so an op line would carry the lane's equation, which is the template this block already is
type: rational
bind: #1=s1 #2=s2 #3=s3
---
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(#1 + #2, #3 * (x + #2)), x)[0])
```

```record
stage: 6.21.1
lane: model_age
seed: 1
source: sampler
tool: python
kind: value
tokens: 92
---
A parent is 220 and a child is $x$. In 50 years the parent is 5 times the child. Find $x$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(220 + 50, 5 * (x + 50)), x)[0])
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 6.21.1
lane: model_age
seed: 230
source: sampler
tool: python
kind: value
tokens: 93
---
A parent is 248 and a child is $x$. In 50 years the parent is 2 times the child. Find $x$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(248 + 50, 2 * (x + 50)), x)[0])
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 337, 82 tokens.

Records: seeds 3, 337 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.21.1
lane: model_age_zero_years
tool: python
why-raw: NOT: the equation is the lane's reading of prose (ages, mixtures, rates, pipes); no op reads prose into an equation (op table §NOT). Restated by W-RES, 2026-10-01: the question states the quantities in words, so an op line would carry the lane's equation, which is the template this block already is
type: rational
bind: #1=s1 #2=s2
---
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(#1, #2 * x), x)[0])
```

```record
stage: 6.21.1
lane: model_age_zero_years
seed: 3
source: sampler
tool: python
kind: value
tokens: 79
---
A parent is 32 now, a child is $x$, and the parent is 4 times the child now. Find $x$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(32, 4 * x), x)[0])
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 6.21.1
lane: model_age_zero_years
seed: 337
source: sampler
tool: python
kind: value
tokens: 82
---
A parent is 132 now, a child is $x$, and the parent is 4 times the child now. Find $x$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(132, 4 * x), x)[0])
<|/tool|>
<|A|>33<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 81, 71 tokens.

Records: seeds 17, 30, 81 and 161 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seeds 30, 81: the largest admitted op-lane record (T-602)).

```lane
stage: 6.21.1
lane: model_percent
tool: python
exclude: search(r'by 0%', q)
op: decimal_percent_change(n1, n2)
```

```record
stage: 6.21.1
lane: model_percent
seed: 17
source: sampler
tool: python
kind: value
tokens: 62
---
A value 9,510 increases by 2%. Find final value $F$.
<|tool|>python
from decimal import Decimal
print(9510 * (1 + 2 * Decimal('0.01')))
<|/tool|>
<|A|>9,700.20<|/A|><|endoftext|>
```

```record
stage: 6.21.1
lane: model_percent
seed: 161
source: sampler
tool: python
kind: value
tokens: 62
---
A value 10,000 increases by 1%. Find final value $F$.
<|tool|>python
from decimal import Decimal
print(10000 * (1 + Decimal('0.01')))
<|/tool|>
<|A|>10,100.00<|/A|><|endoftext|>
```

```record
stage: 6.21.1
lane: model_percent
seed: 30
source: sampler
tool: python
kind: value
tokens: 67
---
A value 10,000 increases by 78%. Find final value $F$.
<|tool|>python
from decimal import Decimal
print(10000 * (1 + 78 * Decimal('0.01')))
<|/tool|>
<|A|>17,800.00<|/A|><|endoftext|>
```

```record
stage: 6.21.1
lane: model_percent
seed: 81
source: sampler
tool: python
kind: value
tokens: 71
---
A value 12,610 increases by 43%. Find final value $F$.
<|tool|>python
from decimal import Decimal
print(12610 + 12610 * 43 * Decimal('0.01'))
<|/tool|>
<|A|>18,032.30<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 389, 73 tokens.

Records: seeds 19, 389 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.21.1
lane: model_percent_boundary_rate
tool: python
op: decimal_percent_change(n1, n2)
```

```record
stage: 6.21.1
lane: model_percent_boundary_rate
seed: 19
source: sampler
tool: python
kind: value
tokens: 67
---
A value 17,074 increases by boundary rate 99%. Find $F$.
<|tool|>python
from decimal import Decimal
print(17074 * (1 + 99 * Decimal('0.01')))
<|/tool|>
<|A|>33,977.26<|/A|><|endoftext|>
```

```record
stage: 6.21.1
lane: model_percent_boundary_rate
seed: 389
source: sampler
tool: python
kind: value
tokens: 73
---
A value 13,616 increases by boundary rate 100%. Find $F$.
<|tool|>python
from decimal import Decimal
print(13616 + 13616 * 100 * Decimal('0.01'))
<|/tool|>
<|A|>27,232.00<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 400, 95 tokens.

Records: seeds 13, 400 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.21.1
lane: model_distance
tool: python
why-raw: NOT: the equation is the lane's reading of prose (ages, mixtures, rates, pipes); no op reads prose into an equation (op table §NOT). Restated by W-RES, 2026-10-01: the question states the quantities in words, so an op line would carry the lane's equation, which is the template this block already is
type: rational
bind: #1=s1 #2=s2 #3=s3
---
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.Eq((#1 + #2) * t, #3), t)[0])
```

```record
stage: 6.21.1
lane: model_distance
seed: 13
source: sampler
tool: python
kind: value
tokens: 84
---
Two movers separate at 1 and 86 km/h. Distance is 174 km. Find time $t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.Eq((1 + 86) * t, 174), t)[0])
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 6.21.1
lane: model_distance
seed: 400
source: sampler
tool: python
kind: value
tokens: 95
---
Two movers separate at 100 and 73 km/h. Distance is 17,300 km. Find time $t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.Eq((100 + 73) * t, 17300), t)[0])
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 248, 89 tokens.

Records: seeds 24, 248 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.21.1
lane: model_work
tool: python
why-raw: NOT: the equation is the lane's reading of prose (ages, mixtures, rates, pipes); no op reads prose into an equation (op table §NOT). Restated by W-RES, 2026-10-01: the question states the quantities in words, so an op line would carry the lane's equation, which is the template this block already is
type: rational
bind: #1=s1 #2=s2
---
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.Eq(t / #1 + t / #2, 1), t)[0])
```

```record
stage: 6.21.1
lane: model_work
seed: 24
source: sampler
tool: python
kind: value
tokens: 75
---
One pipe fills in 3 h, another in 6 h. Find together time $t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.Eq(t / 3 + t / 6, 1), t)[0])
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 6.21.1
lane: model_work
seed: 248
source: sampler
tool: python
kind: value
tokens: 89
---
One pipe fills in 99 h, another in 100 h. Find together time $t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.Eq(t / 99 + t / 100, 1), t)[0])
<|/tool|>
<|A|>9,900/199<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 299, 94 tokens.

Records: seeds 7, 71 and 299 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 299: the largest admitted op-lane record (T-602)).

```lane
stage: 6.21.1
lane: model_distance_boundary_rates
tool: python
why-raw: NOT: the equation is the lane's reading of prose (ages, mixtures, rates, pipes); no op reads prose into an equation (op table §NOT). Restated by W-RES, 2026-10-01: the question states the quantities in words, so an op line would carry the lane's equation, which is the template this block already is
type: rational
bind: #1=s1 #2=s2 #3=s3
degenerate: n[0] + n[1] == 1
---
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.Eq((#1 + #2) * t, #3), t)[0])
```

```record
stage: 6.21.1
lane: model_distance_boundary_rates
seed: 7
source: sampler
tool: python
kind: value
tokens: 83
---
At boundary rates 0 and 99 km/h, total separation is 990 km. Find $t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.Eq((0 + 99) * t, 990), t)[0])
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 6.21.1
lane: model_distance_boundary_rates
seed: 71
source: sampler
tool: python
kind: value
tokens: 92
---
At boundary rates 100 and 100 km/h, total separation is 6,800 km. Find $t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.Eq((100 + 100) * t, 6800), t)[0])
<|/tool|>
<|A|>34<|/A|><|endoftext|>
```

```record
stage: 6.21.1
lane: model_distance_boundary_rates
seed: 299
source: sampler
tool: python
kind: value
tokens: 94
---
At boundary rates 100 and 100 km/h, total separation is 19,800 km. Find $t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solve(sympy.Eq((100 + 100) * t, 19800), t)[0])
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```lane
stage: 6.21.1
lane: model_mixture
tool: python
why-raw: NOT: the equation is the lane's reading of prose (ages, mixtures, rates, pipes); no op reads prose into an equation (op table §NOT). Restated by W-RES, 2026-10-01: the question states the quantities in words, so an op line would carry the lane's equation, which is the template this block already is
type: rational
bind: #1=s1 #2=s2 #3=s3 #4=s4
---
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(#1 * x + #3 * #2, #4 * (x + #2)), x)[0])
```

```record
stage: 6.21.1
lane: model_mixture
seed: 2
source: beside
tool: python
kind: value
note: §8 B-1: the target changed from 10% (the midpoint of 20% and 0%, whose answer copies the 2 L) to 15%; answer in §3.1 integer notation
tokens: 93
---
Mix $x$ L of 20% solution with 2 L of 0% solution to make 15%. Find $x$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(20 * x + 0 * 2, 15 * (x + 2)), x)[0])
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

### 6.21.2 Exponential Modeling

```lane
stage: 6.21.2
lane: exp_growth_decay exp_decay_boundary_rate
tool: python
type: rational
declare: functions=none
op: search(r'^[^$]*\$P=', q) => eval_at3(m2, m1, m3, m4)
op: eval_at3(m1, m2, m3, m4)
```

```record
stage: 6.21.2
lane: exp_growth_decay
seed: 2
source: beside
tool: python
kind: value
note: §8 B-4: the question asks for the exact value; the old answer 594,402.00 came from a rounded power; answer in §3.1 rational notation
tokens: 195
---
$A = P(1 + r)^t$, $P=5.326 × 10^5$, $r=1%$, $t=11$. Find the exact value of $A$.
<|tool|>python
import sympy
P, r, t = sympy.symbols('P r t')
print((P * (1 + r) ** t).subs({P: sympy.Rational('5.326') * 10 ** 5, r: sympy.Rational(1, 100), t: 11}))
<|/tool|>
<|A|>29,710,248,071,697,379,862,581,963/50,000,000,000,000,000,000<|/A|><|endoftext|>
```

```record
stage: 6.21.2
lane: exp_decay_boundary_rate
seed: 7
source: beside
tool: python
kind: value
note: §8 B-5: the question asks for the exact value; the old answer 0.00 was rounded to 2 places; answer in §3.1 rational notation
tokens: 127
---
Evaluate boundary decay $A=P(1 − r)^t$ with $P=1.569 × 10^5$, $r=99%$, $t=7$. Find the exact value of $A$.
<|tool|>python
from fractions import Fraction
print(Fraction('1.569') * 10 ** 5 * (1 - Fraction(99, 100)) ** 7)
<|/tool|>
<|A|>1,569/1,000,000,000,000<|/A|><|endoftext|>
```

```lane
stage: 6.21.2
lane: exp_growth_sci_large
tool: python
type: rational
declare: functions=none
op: search(r'^[^$]*\$P=', q) => eval_at3(m2, m1, m3, m4)
op: eval_at3(m1, m2, m3, m4)
```

```record
stage: 6.21.2
lane: exp_growth_sci_large
seed: 9
source: beside
tool: python
kind: value
note: §8 B-4: the question asks for the exact value; the old answer 33,510,000.00 came from a rounded power; answer in §3.1 rational notation
tokens: 152
---
For $P=1.000 × 10^6$ in $A=P(1 + r)^t$, $r=34%$, $t=12$, find the exact value of $A$.
<|tool|>python
from fractions import Fraction
print(Fraction('1.000') * 10 ** 6 * (1 + Fraction(34, 100)) ** 12)
<|/tool|>
<|A|>8,182,718,904,632,857,144,561/244,140,625,000,000<|/A|><|endoftext|>
```

### 6.22.1 Scientific Notation Arithmetic

No lane of this substage has a tool record (§1, §8).

### 6.22.2 Significant Figures

No lane of this substage has a tool record (§1, §8).

### 6.22.3 Large Formula Evaluation

Largest admitted record of seeds 1-400: seed 180, 103 tokens.

Records: seeds 1, 12 and 340 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 12: the largest admitted op-lane record (T-602)). W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draws of seeds 1, 12, 340; the records of seeds 55, 123, 180 replace them.

```lane
stage: 6.22.3
lane: large_formula_eval
tool: python
type: int
degenerate: n[0] * n[1] + n[2] >= 100000
op: eval_at3(m1, m2, m3, m4)
```

```record
stage: 6.22.3
lane: large_formula_eval
seed: 180
source: sampler
tool: python
kind: value
tokens: 103
---
Evaluate $V = lw + h$ for $l=98,392$, $w=1$, $h=1,266$.
<|tool|>python
import sympy
l, w, h = sympy.symbols('l w h')
print((l * w + h).subs({l: 98392, w: 1, h: 1266}))
<|/tool|>
<|A|>99,658<|/A|><|endoftext|>
```

```record
stage: 6.22.3
lane: large_formula_eval
seed: 55
source: sampler
tool: python
kind: value
tokens: 64
---
Evaluate $V = lw + h$ for $l=35,722$, $w=1$, $h=1,514$.
<|tool|>python
print(35722 + 1514)
<|/tool|>
<|A|>37,236<|/A|><|endoftext|>
```

```record
stage: 6.22.3
lane: large_formula_eval
seed: 123
source: sampler
tool: python
kind: value
tokens: 61
---
Evaluate $V = lw + h$ for $l=21,427$, $w=1$, $h=834$.
<|tool|>python
print(21427 + 834)
<|/tool|>
<|A|>22,261<|/A|><|endoftext|>
```

### 6.22.4 Large Quadratic Evaluation

Largest admitted record of seeds 1-400: seed 87, 101 tokens.

Records: seeds 1, 340 and 379 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 379: the largest admitted op-lane record (T-602)). W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draws of seeds 340, 379; the records of seeds 21, 87 replace them.

```lane
stage: 6.22.4
lane: large_quadratic_eval
tool: python
type: int
declare: functions=f
degenerate: any(abs(sa * a * t * t + sb * b * st * t + sc * c) >= 100000 for pa in [search('= −?[\\d,]+[a-z]²', q)] for a in [pa * n[0] + 1 - pa] for pb in [search('[+−] [\\d,]+[a-z][ $]', q)] for b in [pb * n[pa] + search('[+−] [\\d,]*[a-z][ $]', q) - pb] for c in [search('[+−] [\\d,]+\\$', q) * ([0] + n)[-2]] for t in [n[-1]] for sa in [(1 - 2 * search('= −', q))] for sb in [(1 - 2 * search('− [\\d,]*[a-z][ $]', q))] for sc in [(1 - 2 * search('− [\\d,]+\\$', q))] for st in [(1 - 2 * search('[a-z]=−', q))])
op: eval_at(m1, m2)
```

```record
stage: 6.22.4
lane: large_quadratic_eval
seed: 1
source: sampler
tool: python
kind: value
tokens: 93
---
Evaluate $f(k) = 3k² − 100k + 62,898$ at $k=9$.
<|tool|>python
import sympy
k = sympy.symbols('k')
print((3 * k ** 2 - 100 * k + 62898).subs(k, 9))
<|/tool|>
<|A|>62,241<|/A|><|endoftext|>
```

```record
stage: 6.22.4
lane: large_quadratic_eval
seed: 87
source: sampler
tool: python
kind: value
tokens: 101
---
Evaluate $f(t) = 10t² − 100t + 85,503$ at $t=10$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.Lambda(t, 10 * t ** 2 - 100 * t + 85503)(10))
<|/tool|>
<|A|>85,503<|/A|><|endoftext|>
```

```record
stage: 6.22.4
lane: large_quadratic_eval
seed: 21
source: sampler
tool: python
kind: value
tokens: 84
---
Evaluate $f(n) = 3n² + 68,168$ at $n=100$.
<|tool|>python
import sympy
n = sympy.symbols('n')
print((3 * n ** 2 + 68168).subs(n, 100))
<|/tool|>
<|A|>98,168<|/A|><|endoftext|>
```

### 6.22.5 Large Linear Equations

Largest admitted record of seeds 1-400: seed 4, 100 tokens.

Records: seeds 1, 4 and 340 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 4: the largest admitted op-lane record (T-602)).

```lane
stage: 6.22.5
lane: large_linear
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 6.22.5
lane: large_linear
seed: 1
source: sampler
tool: python
kind: value
tokens: 93
---
Solve $10n − 520,501 = −337,791$.
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.solve(sympy.Eq(10 * n - 520501, -337791), n)[0])
<|/tool|>
<|A|>18,271<|/A|><|endoftext|>
```

```record
stage: 6.22.5
lane: large_linear
seed: 340
source: sampler
tool: python
kind: value
tokens: 94
---
Solve $640z − 595,038 = 13,765,922$.
<|tool|>python
import sympy
z = sympy.symbols('z')
print(sympy.solve(640 * z - 595038 - 13765922, z)[0])
<|/tool|>
<|A|>22,439<|/A|><|endoftext|>
```

```record
stage: 6.22.5
lane: large_linear
seed: 4
source: sampler
tool: python
kind: value
tokens: 100
---
Solve $838y + 503,140 = 20,214,576$.
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.solve(sympy.Eq(838 * y + 503140, 20214576), y)[0])
<|/tool|>
<|A|>23,522<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | one per lane (6.21.1), per written shape (6.22.x) |
| slot values | the question's numbers in its order |
| names | `x`, `t` (the question's unknown); the 6.22.5 letter |
| output | a rational or an `int` |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **No midpoint mixture.** `model_mixture` makes the target concentration the mean of the two given concentrations on most draws, so `x` equals the other volume (a copy). The sibling draws a target that is not the midpoint. | seed 2 `Mix $x$ L of 20% solution with 2 L of 0% solution to make 10%.` → 2; 36/38 draws of seeds 1-400 (616/763 of 1-8000), over half | **yes**: `beside` |
| B-2 | **No copy lanes.** `model_mixture_zero_percent` (`Dilute 97 L of 0% ... with x L of 100% to make 50%` → 97, 44/44), `model_percent_zero_rate` (`changes by 0%` → the value, 37/37) and `model_work_boundary_pair` (always `99 h and 100 h` → `9,900/199`, 38/38) state their answer or fix it. They fold into `model_mixture` (B-1 sibling), `model_percent` and `model_work`. | seeds 14, 5, 9 of seeds 1-400 | **yes**: 3 lanes `none`, fold |
| B-3 | **No rates that sum to 1.** `model_distance_boundary_rates` with rates `0` and `1` answers the distance (a copy). The sibling draws a rate sum of 2 or more. | seed 36 `At boundary rates 0 and 1 km/h, total separation is 37 km.` → 37. Dropped by `degenerate:` 5/36 of seeds 1-400 | no |
| B-4 | **The exact value of `P(1 ± r)^t`.** The generator rounds every intermediate power to a bounded number of significant figures (`modeling_scale.py:242-262`, `_round_bounded`) and answers from the rounded power, a value the question never asks for. The sibling asks for the exact value (a `p/q` in §3.1 notation). | seed 2 `$P=5.326 × 10^5$, $r=1%$, $t=11$` → `594,402.00`, exact `594,204.96…`; `exp_growth_decay` 56/89 and `exp_growth_sci_large` 53/79 draws of seeds 1-400 differ from the exact value by more than 0.005 | **yes**: 2 lanes `beside` |
| B-5 | **State the rounding, or ask for the exact value.** `exp_decay_boundary_rate` answers `A` rounded to 2 places (`0.00` for `1.569 × 10^5 · 0.01^7`), which the question never states. The sibling asks for the exact value. | seed 7 → `0.00`, exact `1569/1000000000000`; 45/72 draws of seeds 1-400 differ from the exact value | **yes**: `beside` |
| B-6 | **No copy lanes (exponential).** `exp_growth_zero_rate` (`r=0%`) and `exp_decay_time_zero` (`t=0`) answer `P` on every draw (81/81, 79/79). They fold into the B-4 sibling as a small share. | seeds 1, 5 | **yes**: 2 lanes `none`, fold |
| B-7 | **State the significant figures.** 6.22.1 answers the product, power or quotient rounded to 3 significant figures, and the question (`Compute …`) never says so. A Python record cannot state the rounding (STYLE.md §4.3 bans `round` and every float path), and §3.1 has no scientific-notation form. | seed 1 `Compute $(9.99 × 10^−6)(3.61 × 10^6)$.` → `3.61 × 10^1`, exact 36.0639; rounded on 84/149, 85/120, 82/131 draws (product, power, quotient) of seeds 1-400 | **yes**: 3 lanes `none` |
| B-8 | **A significant-figure answer is not a value.** 6.22.2 answers a measurement whose written precision is the content (`100.00`, `995`, `3 × 10^2`): `100.00` and `100` are one value to the comparator. No tool record can check the precision. | seed 1 `Round the measured result of $99.95 + 0.05$.` → `100.00`; seed 19 `$1000 ÷ 3.00$` → `3 × 10^2` | **yes**: 6 lanes `none` |

## 9. Conventions

- **U-1. Percent as `Fraction(p, 100)`.** `r%` is the question's number over
  100; the percent programs use no sympy, so they use `Fraction` (STYLE.md §4.3).

## 10. Open questions for the maintainer

1. Q-1. B-7/B-8: is a significant-figure answer a tool target at all? A
   comparator mode that checks written precision would be needed; until then
   these lanes stay `none`.

## 11. Not verified

- Lint and admission results: see the L6B leaf report (gates file
  `/tmp/claude-1000/b26/gates/L6B.md`); this file does not restate a count that can go stale.
- The 6.21.2 exact values were computed with `Fraction` from the question's own numbers; the generator's own rounding path was read (`modeling_scale.py:242-262`), not traced step by step.
