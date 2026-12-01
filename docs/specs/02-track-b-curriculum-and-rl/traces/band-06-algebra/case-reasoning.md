# Trace family: algebra.case_reasoning (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build). The lint and admission results are in the L6B leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6B. Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200; the bind lines were also checked on seeds 1-8000).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family solves a quadratic or rational sign-chart inequality (6.18.x),
finds the discriminant condition on `k` (6.19.1), builds a quadratic from
its roots or transforms its roots (6.19.2), and simplifies an identity
(6.20.1). The inequality programs print the solution set's interval
arguments (`(a, b, left_open, right_open)`), since the comparator reads
no sympy set.

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/case_reasoning.py`.

| id | name | generator |
|---|---|---|
| 6.18.1 | Quadratic Sign Charts | `quadratic_sign_chart_ineq` (`QuadraticSignChartInequalityGenerator`, `case_reasoning.py:230`) |
| 6.18.2 | Rational Sign Charts | `rational_sign_chart_ineq` (`RationalSignChartInequalityGenerator`, `case_reasoning.py:338`) |
| 6.19.1 | Discriminant Parameter Cases | `discriminant_parameter_cases` (`DiscriminantParameterCasesGenerator`, `case_reasoning.py:464`) |
| 6.19.2 | Vieta Root Transformations | `vieta_root_transform` (`VietaRootTransformGenerator`, `case_reasoning.py:557`) |
| 6.20.1 | Identity Verification | `algebra_identity_simplify` (`AlgebraIdentitySimplificationGenerator`, `case_reasoning.py:655`) |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/case_reasoning.py
stages: 6.18.1 6.18.2 6.19.1 6.19.2 6.20.1
stage | lane | tool | status | note
6.18.1 | quadratic_sign_negative_between | python | record | 70/70 admitted, 58 distinct answers
6.18.1 | quadratic_sign_positive_outside | python | record | 79/79 admitted, 63 distinct answers
6.18.1 | quadratic_sign_repeated_empty | python | record | 73/73 admitted, 1 distinct answers; one answer (`∅`); the group-mate quadratic_sign_negative_between answers otherwise (§8 B-1)
6.18.1 | quadratic_sign_closed_outside | python | record | 65/65 admitted, 55 distinct answers
6.18.1 | quadratic_sign_closed_between | python | record | 66/66 admitted, 52 distinct answers
6.18.1 | quadratic_sign_repeated_point | python | record | 47/47 admitted, 27 distinct answers
6.18.2 | rational_sign_negative | python | record | 70/70 admitted, 45 distinct answers
6.18.2 | rational_sign_positive | python | record | 79/79 admitted, 47 distinct answers
6.18.2 | rational_sign_zero_denominator | python | record | 73/73 admitted, 35 distinct answers
6.18.2 | rational_sign_closed_positive | python | record | 65/65 admitted, 54 distinct answers
6.18.2 | rational_sign_closed_negative | python | record | 66/66 admitted, 51 distinct answers
6.18.2 | rational_sign_boundary_points | python | record | 47/47 admitted, 39 distinct answers
6.19.1 | discriminant_repeated_root | python | record | 81/81 admitted, 21 distinct answers
6.19.1 | discriminant_two_roots | python | record | 89/89 admitted, 23 distinct answers
6.19.1 | discriminant_large_boundary | python | record | 79/79 admitted, 4 distinct answers
6.19.1 | discriminant_no_real_roots | python | record | 72/72 admitted, 20 distinct answers
6.19.1 | discriminant_zero_boundary | python | record | 79/79 admitted, 1 distinct answers; one answer (`k = 0`); the group-mate discriminant_repeated_root answers otherwise (§8 B-1)
6.19.2 | vieta_root_transform | python | record | 386/400 admitted, 313 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 14/400 draws (maintainer ruling W2)
6.20.1 | identity_binomial_square_plus | python | record | 70/70 admitted, 59 distinct answers
6.20.1 | identity_difference_squares | python | record | 79/79 admitted, 57 distinct answers
6.20.1 | identity_difference_cubes | python | record | 73/73 admitted, 28 distinct answers
6.20.1 | identity_binomial_square_minus | python | record | 65/65 admitted, 55 distinct answers
6.20.1 | identity_sum_cubes | python | record | 66/66 admitted, 26 distinct answers
6.20.1 | identity_boundary_coefficients | python | record | 21/47 admitted, 8 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 26/47 draws (maintainer ruling W2)
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.18.1 Quadratic Sign Charts

```text
===== seed 1  tokens 123  answer '(−14, −2)'
Find all values satisfying $(n + 14)(n + 2) < 0$?
<|S|>
<|0|> $(n + 14)(n + 2) = 0 → n = −14, −2$
<|1|> $(−∞, −14): +, (−14, −2): −, (−2, ∞): +$
<|2|> $(n + 14)(n + 2) < 0 → (−14, −2)$
<|/S|>
<|A|>
(−14, −2)
<|/A|>

===== seed 2  tokens 131  answer '(−∞, 0) ∪ (22, ∞)'
Determine the solution set of $(x)(x − 22) > 0$?
<|S|>
<|0|> $(x)(x − 22) = 0 → x = 0, 22$
<|1|> $(−∞, 0): +, (0, 22): −, (22, ∞): +$
<|2|> $(x)(x − 22) > 0 → (−∞, 0) ∪ (22, ∞)$
<|/S|>
<|A|>
(−∞, 0) ∪ (22, ∞)
<|/A|>
```

### 6.18.2 Rational Sign Charts

```text
===== seed 1  tokens 132  answer '(−11, −2)'
Find all values satisfying $(n + 2)/(n + 11) < 0$?
<|S|>
<|0|> $n + 2 = 0 → n = −2$
<|1|> $(n + 11) = 0 → n ≠ −11$
<|2|> $(−∞, −11): +, (−11, −2): −, (−2, ∞): +$
<|3|> $(n + 2)/(n + 11) < 0 → (−11, −2)$
<|/S|>
<|A|>
(−11, −2)
<|/A|>

===== seed 2  tokens 140  answer '(−∞, 0) ∪ (22, ∞)'
Determine the solution set of $(x − 22)/(x) > 0$?
<|S|>
<|0|> $x − 22 = 0 → x = 22$
<|1|> $(x) = 0 → x ≠ 0$
<|2|> $(−∞, 0): +, (0, 22): −, (22, ∞): +$
<|3|> $(x − 22)/(x) > 0 → (−∞, 0) ∪ (22, ∞)$
<|/S|>
<|A|>
(−∞, 0) ∪ (22, ∞)
<|/A|>
```

### 6.19.1 Discriminant Parameter Cases

```text
===== seed 1  tokens 114  answer 'k = 529/4'
For which $k$ does $n^2 + 23n + k = 0$ have one repeated real root?
<|S|>
<|0|> $D = b^2 − 4ac$
<|1|> $D = (23)^2 − 4(1)(k) = 529 − 4k$
<|2|> $D = 0 → 529 = 4k$
<|3|> $k = 529/4$
<|/S|>
<|A|>
k = 529/4
<|/A|>

===== seed 2  tokens 108  answer 'k < 25'
For which $k$ does $x^2 − 10x + k = 0$ have two real roots?
<|S|>
<|0|> $D = b^2 − 4ac$
<|1|> $D = (−10)^2 − 4(1)(k) = 100 − 4k$
<|2|> $D > 0 → 100 > 4k$
<|3|> $k < 25$
<|/S|>
<|A|>
k < 25
<|/A|>
```

### 6.19.2 Vieta Root Transformations

```text
===== seed 1  tokens 89  answer 'y^2 − y = 0'
Construct the monic quadratic in $y$ with roots $0$ and $1$.
<|S|>
<|0|> $s = 0 + 1 = 1$
<|1|> $p = 0 × 1 = 0$
<|2|> $y^2 − sy + p = 0$
<|3|> $y^2 − y = 0$
<|/S|>
<|A|>
y^2 − y = 0
<|/A|>

===== seed 2  tokens 100  answer 'x^2 − 22x = 0'
Construct the monic quadratic in $x$ with roots $0$ and $22$.
<|S|>
<|0|> $s = 0 + 22 = 22$
<|1|> $p = 0 × 22 = 0$
<|2|> $x^2 − sx + p = 0$
<|3|> $x^2 − 22x = 0$
<|/S|>
<|A|>
x^2 − 22x = 0
<|/A|>
```

### 6.20.1 Identity Verification

```text
===== seed 1  tokens 103  answer 'n^2 − 18n + 81'
Express more simply $(−n + 9)^2$?
<|S|>
<|0|> $A = −n, B = 9$
<|1|> $(A + B)^2 = A^2 + 2AB + B^2$
<|2|> $(−n)^2 − 18n + (9)^2$
<|3|> $n^2 − 18n + 81$
<|/S|>
<|A|>
n^2 − 18n + 81
<|/A|>

===== seed 2  tokens 91  answer 'x^2 − 81'
Reduce to simplest form $(−x + 9)(−x − 9)$?
<|S|>
<|0|> $A = −x, B = 9$
<|1|> $(A + B)(A − B) = A^2 − B^2$
<|2|> $(−x)^2 − (9)^2$
<|3|> $x^2 − 81$
<|/S|>
<|A|>
x^2 − 81
<|/A|>
```

## 4. Instance and IR

```text
6.18.x  P(x) rel 0 (P a product or quotient of two factors)   query := solution set   type tuple | list
6.19.1  x^2 + b·x + k = 0, root condition                    query := k               type set | tuple
6.19.2  roots r1, r2 | s, p and a transform                   query := poly | (s', p') type record
6.20.1  (a·x ± b)^2 | (a·x + b)(a·x − b) | (x^3 ± c)/(x ± d)  query := simplified     type expr
```

## 5. Tool records

6.18.x: `((P) rel 0).as_set().args` is `(a, b, left_open, right_open)` for
an interval, `()` for ∅ and `(c,)` for `{c}`; a union prints the list of its
intervals' arguments. The `read:` lines map the DSL notation (`(−14, −2)`,
`[−11, −10)`, `(−∞, 0) ∪ (22, ∞)`, `∅`, `{8}`) onto the same values. 6.19.1
solves `discriminant = 0` for `k`, or prints the interval of `k` where the
discriminant is positive (two roots) or negative (no roots). 6.19.2 builds
`expand((x − r1)(x − r2))`, or finds the roots `α, β` of `t² − s·t + p` and
prints the new sum and product. 6.20.1 prints `sympy.expand` (squares,
products) or `sympy.cancel` (cube quotients).

### 6.18.1 Quadratic Sign Charts

Largest admitted record of seeds 1-400: seed 274, 99 tokens.

Records: seeds 1, 5, 274 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.18.1
lane: quadratic_sign_negative_between quadratic_sign_repeated_empty
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.18.1
lane: quadratic_sign_negative_between
seed: 1
source: sampler
tool: python
kind: value
tokens: 89
---
Find all values satisfying $(n + 14)(n + 2) < 0$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.solve_univariate_inequality((n + 14) * (n + 2) < 0, n, relational=False))
<|/tool|>
<|A|>(−14, −2)<|/A|><|endoftext|>
```

```record
stage: 6.18.1
lane: quadratic_sign_repeated_empty
seed: 5
source: sampler
tool: python
kind: value
tokens: 70
---
Solve $(t − 25)(t − 25) < 0$?
<|tool|>python
import sympy
t = sympy.symbols('t')
print(((t - 25) * (t - 25) < 0).as_set())
<|/tool|>
<|A|>∅<|/A|><|endoftext|>
```

```record
stage: 6.18.1
lane: quadratic_sign_negative_between
seed: 274
source: sampler
tool: python
kind: value
tokens: 99
---
Give the interval solution for $(m + 101)(m + 100) < 0$?
<|tool|>python
import sympy
m = sympy.symbols('m')
print(sympy.solve_univariate_inequality((m + 101) * (m + 100) < 0, m, relational=False))
<|/tool|>
<|A|>(−101, −100)<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 152, 93 tokens.

Records: seeds 9, 19, 152 and 286 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 152: the largest admitted op-lane record (T-602)).

```lane
stage: 6.18.1
lane: quadratic_sign_closed_between quadratic_sign_repeated_point
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.18.1
lane: quadratic_sign_closed_between
seed: 9
source: sampler
tool: python
kind: value
tokens: 79
---
Find all values satisfying $(n + 11)(n + 10) ≤ 0$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(((n + 11) * (n + 10) <= 0).as_set())
<|/tool|>
<|A|>[−11, −10]<|/A|><|endoftext|>
```

```record
stage: 6.18.1
lane: quadratic_sign_repeated_point
seed: 19
source: sampler
tool: python
kind: value
tokens: 82
---
Give the interval solution for $(x − 8)(x − 8) ≤ 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset((x - 8) * (x - 8) <= 0, x, sympy.S.Reals))
<|/tool|>
<|A|>{8}<|/A|><|endoftext|>
```

```record
stage: 6.18.1
lane: quadratic_sign_closed_between
seed: 286
source: sampler
tool: python
kind: value
tokens: 83
---
Solve $(x + 101)(x + 100) ≤ 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(((x + 101) * (x + 100) <= 0).as_set())
<|/tool|>
<|A|>[−101, −100]<|/A|><|endoftext|>
```

```record
stage: 6.18.1
lane: quadratic_sign_closed_between
seed: 152
source: sampler
tool: python
kind: value
tokens: 93
---
Find the solution set for $(y + 11)(y + 10) ≤ 0$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.solve_univariate_inequality((y + 11) * (y + 10) <= 0, y, relational=False))
<|/tool|>
<|A|>[−11, −10]<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 277, 108 tokens.

Records: seeds 2, 277 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.18.1
lane: quadratic_sign_positive_outside
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.18.1
lane: quadratic_sign_positive_outside
seed: 2
source: sampler
tool: python
kind: value
tokens: 91
---
Determine the solution set of $(x)(x − 22) > 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(x * (x - 22) > 0, x, sympy.S.Reals))
<|/tool|>
<|A|>(−∞, 0) ∪ (22, ∞)<|/A|><|endoftext|>
```

```record
stage: 6.18.1
lane: quadratic_sign_positive_outside
seed: 277
source: sampler
tool: python
kind: value
tokens: 108
---
Find all values satisfying $(y + 101)(y + 100) > 0$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.solve_univariate_inequality((y + 101) * (y + 100) > 0, y, relational=False))
<|/tool|>
<|A|>(−∞, −101) ∪ (−100, ∞)<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 170, 109 tokens.

Records: seeds 7, 170 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 170: the largest admitted op-lane record (T-602)).

```lane
stage: 6.18.1
lane: quadratic_sign_closed_outside
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.18.1
lane: quadratic_sign_closed_outside
seed: 7
source: sampler
tool: python
kind: value
tokens: 108
---
Find the solution set for $(y + 101)(y + 100) ≥ 0$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.solveset((y + 101) * (y + 100) >= 0, y, sympy.S.Reals))
<|/tool|>
<|A|>(−∞, −101] ∪ [−100, ∞)<|/A|><|endoftext|>
```

```record
stage: 6.18.1
lane: quadratic_sign_closed_outside
seed: 170
source: sampler
tool: python
kind: value
tokens: 109
---
Determine the solution set of $(n + 101)(n + 100) ≥ 0$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.solve_univariate_inequality((n + 101) * (n + 100) >= 0, n, relational=False))
<|/tool|>
<|A|>(−∞, −101] ∪ [−100, ∞)<|/A|><|endoftext|>
```

### 6.18.2 Rational Sign Charts

Largest admitted record of seeds 1-400: seed 274, 99 tokens.

Records: seeds 1, 274 and 335 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 274: the largest admitted op-lane record (T-602)).

```lane
stage: 6.18.2
lane: rational_sign_negative
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.18.2
lane: rational_sign_negative
seed: 1
source: sampler
tool: python
kind: value
tokens: 76
---
Find all values satisfying $(n + 2)/(n + 11) < 0$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(((n + 2) / (n + 11) < 0).as_set())
<|/tool|>
<|A|>(−11, −2)<|/A|><|endoftext|>
```

```record
stage: 6.18.2
lane: rational_sign_negative
seed: 335
source: sampler
tool: python
kind: value
tokens: 98
---
Determine the solution set of $(x + 100)/(x − 100) < 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset((x + 100) / (x - 100) < 0, x, sympy.S.Reals))
<|/tool|>
<|A|>(−100, 100)<|/A|><|endoftext|>
```

```record
stage: 6.18.2
lane: rational_sign_negative
seed: 274
source: sampler
tool: python
kind: value
tokens: 99
---
Give the interval solution for $(m + 101)/(m + 100) < 0$?
<|tool|>python
import sympy
m = sympy.symbols('m')
print(sympy.solve_univariate_inequality((m + 101) / (m + 100) < 0, m, relational=False))
<|/tool|>
<|A|>(−101, −100)<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 219, 96 tokens.

Records: seeds 9, 19, 75, 219 and 250 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seeds 75, 219: the largest admitted op-lane record (T-602)).

```lane
stage: 6.18.2
lane: rational_sign_boundary_points rational_sign_closed_negative
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.18.2
lane: rational_sign_closed_negative
seed: 9
source: sampler
tool: python
kind: value
tokens: 92
---
Find all values satisfying $(n + 11)/(n + 10) ≤ 0$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.solve_univariate_inequality((n + 11) / (n + 10) <= 0, n, relational=False))
<|/tool|>
<|A|>[−11, −10)<|/A|><|endoftext|>
```

```record
stage: 6.18.2
lane: rational_sign_boundary_points
seed: 19
source: sampler
tool: python
kind: value
tokens: 93
---
Give the interval solution for $(x − 10)/(x + 99) ≤ 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality((x - 10) / (x + 99) <= 0, x, relational=False))
<|/tool|>
<|A|>(−99, 10]<|/A|><|endoftext|>
```

```record
stage: 6.18.2
lane: rational_sign_closed_negative
seed: 250
source: sampler
tool: python
kind: value
tokens: 82
---
Find all values satisfying $(m + 99)/(m + 100) ≤ 0$?
<|tool|>python
import sympy
m = sympy.symbols('m')
print(((m + 99) / (m + 100) <= 0).as_set())
<|/tool|>
<|A|>(−100, −99]<|/A|><|endoftext|>
```

```record
stage: 6.18.2
lane: rational_sign_closed_negative
seed: 75
source: sampler
tool: python
kind: value
tokens: 95
---
Give the interval solution for $(n + 100)/(n − 10) ≤ 0$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.solveset((n + 100) / (n - 10) <= 0, n, sympy.S.Reals))
<|/tool|>
<|A|>[−100, 10)<|/A|><|endoftext|>
```

```record
stage: 6.18.2
lane: rational_sign_boundary_points
seed: 219
source: sampler
tool: python
kind: value
tokens: 96
---
Determine the solution set of $(t − 10)/(t + 100) ≤ 0$?
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solve_univariate_inequality((t - 10) / (t + 100) <= 0, t, relational=False))
<|/tool|>
<|A|>(−100, 10]<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 86, 108 tokens.

Records: seeds 2, 5, 86 and 277 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 86: the largest admitted op-lane record (T-602)).

```lane
stage: 6.18.2
lane: rational_sign_positive rational_sign_zero_denominator
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.18.2
lane: rational_sign_positive
seed: 2
source: sampler
tool: python
kind: value
tokens: 78
---
Determine the solution set of $(x − 22)/(x) > 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(((x - 22) / x > 0).as_set())
<|/tool|>
<|A|>(−∞, 0) ∪ (22, ∞)<|/A|><|endoftext|>
```

```record
stage: 6.18.2
lane: rational_sign_zero_denominator
seed: 5
source: sampler
tool: python
kind: value
tokens: 75
---
Solve $(t − 25)/(t) > 0$?
<|tool|>python
import sympy
t = sympy.symbols('t')
print(((t - 25) / t > 0).as_set())
<|/tool|>
<|A|>(−∞, 0) ∪ (25, ∞)<|/A|><|endoftext|>
```

```record
stage: 6.18.2
lane: rational_sign_positive
seed: 277
source: sampler
tool: python
kind: value
tokens: 95
---
Find all values satisfying $(y + 101)/(y + 100) > 0$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(((y + 101) / (y + 100) > 0).as_set())
<|/tool|>
<|A|>(−∞, −101) ∪ (−100, ∞)<|/A|><|endoftext|>
```

```record
stage: 6.18.2
lane: rational_sign_positive
seed: 86
source: sampler
tool: python
kind: value
tokens: 108
---
Find all values satisfying $(n + 100)/(n + 101) > 0$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.solve_univariate_inequality((n + 100) / (n + 101) > 0, n, relational=False))
<|/tool|>
<|A|>(−∞, −101) ∪ (−100, ∞)<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 7, 109 tokens.

Records: seeds 7, 369 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.18.2
lane: rational_sign_closed_positive
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.18.2
lane: rational_sign_closed_positive
seed: 7
source: sampler
tool: python
kind: value
tokens: 109
---
Find the solution set for $(y + 101)/(y + 100) ≥ 0$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.solve_univariate_inequality((y + 101) / (y + 100) >= 0, y, relational=False))
<|/tool|>
<|A|>(−∞, −101] ∪ (−100, ∞)<|/A|><|endoftext|>
```

```record
stage: 6.18.2
lane: rational_sign_closed_positive
seed: 369
source: sampler
tool: python
kind: value
tokens: 108
---
Determine the solution set of $(t + 100)/(t + 101) ≥ 0$?
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.solveset((t + 100) / (t + 101) >= 0, t, sympy.S.Reals))
<|/tool|>
<|A|>(−∞, −101) ∪ [−100, ∞)<|/A|><|endoftext|>
```

### 6.19.1 Discriminant Parameter Cases

Largest admitted record of seeds 1-400: seed 314, 103 tokens.

Records: seeds 1, 9, 314 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.19.1
lane: discriminant_repeated_root discriminant_zero_boundary
tool: python
wording: 0
op: k_repeated_root(m2, v1)
```

```record
stage: 6.19.1
lane: discriminant_repeated_root
seed: 1
source: sampler
tool: python
kind: value
tokens: 92
---
For which $k$ does $n^2 + 23n + k = 0$ have one repeated real root?
<|tool|>python
import sympy
n, k = sympy.symbols('n k')
print(sympy.solve(sympy.discriminant(n ** 2 + 23 * n + k, n), k))
<|/tool|>
<|A|>k = 529/4<|/A|><|endoftext|>
```

```record
stage: 6.19.1
lane: discriminant_zero_boundary
seed: 9
source: sampler
tool: python
kind: value
tokens: 77
---
For which $k$ does $n^2 + k = 0$ have one repeated real root?
<|tool|>python
import sympy
n, k = sympy.symbols('n k')
print(sympy.solve(sympy.discriminant(n ** 2 + k, n), k))
<|/tool|>
<|A|>k = 0<|/A|><|endoftext|>
```

```record
stage: 6.19.1
lane: discriminant_repeated_root
seed: 314
source: sampler
tool: python
kind: value
tokens: 103
---
For which $k$ does $m^2 − 100m + k = 0$ have one repeated real root?
<|tool|>python
import sympy
m, k = sympy.symbols('m k')
print(sympy.solve(sympy.Eq(sympy.discriminant(m ** 2 - 100 * m + k, m), 0), k))
<|/tool|>
<|A|>k = 2,500<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 5, 107 tokens.

Records: seeds 2, 5, 7, 341 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.19.1
lane: discriminant_two_roots discriminant_no_real_roots discriminant_large_boundary
tool: python
wording: 0
op: search(r'\$k\$[^$]*\$m\^[−-]?[\d,.]+ [+−-] [−-]?[\d,.]+m [+−-] k = [−-]?[\d,.]+\$ have two real roots', q) or search(r'\$k\$[^$]*\$t\^[−-]?[\d,.]+ [+−-] [−-]?[\d,.]+t [+−-] k = [−-]?[\d,.]+\$ have two real roots', q) or search(r'\$k\$[^$]*\$n\^[−-]?[\d,.]+ [+−-] [−-]?[\d,.]+n [+−-] k = [−-]?[\d,.]+\$ have two real roots', q) => k_two_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$x\^[−-]?[\d,.]+ [+−-] [−-]?[\d,.]+x [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) => k_no_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$x\^[−-]?[\d,.]+ [+−-] [−-]?[\d,.]+x [+−-] k = [−-]?[\d,.]+\$ have two real roots', q) => k_two_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$n\^[−-]?[\d,.]+ [+−-] [−-]?[\d,.]+n [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) => k_no_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$y\^[−-]?[\d,.]+ [+−-] [−-]?[\d,.]+y [+−-] k = [−-]?[\d,.]+\$ have two real roots', q) => k_two_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$m\^[−-]?[\d,.]+ [+−-] [−-]?[\d,.]+m [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) or search(r'\$k\$[^$]*\$t\^[−-]?[\d,.]+ [+−-] [−-]?[\d,.]+t [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) or search(r'\$k\$[^$]*\$y\^[−-]?[\d,.]+ [+−-] [−-]?[\d,.]+y [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) or search(r'\$k\$[^$]*\$n\^[−-]?[\d,.]+ [+−-] n [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) => k_no_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$t\^[−-]?[\d,.]+ [+−-] t [+−-] k = [−-]?[\d,.]+\$ have two real roots', q) => k_two_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$t\^[−-]?[\d,.]+ [+−-] t [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) or search(r'\$k\$[^$]*\$m\^[−-]?[\d,.]+ [+−-] m [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) => k_no_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$y\^[−-]?[\d,.]+ [+−-] y [+−-] k = [−-]?[\d,.]+\$ have two real roots', q) => k_two_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$x\^[−-]?[\d,.]+ [+−-] x [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) => k_no_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$m\^[−-]?[\d,.]+ [+−-] m [+−-] k = [−-]?[\d,.]+\$ have two real roots', q) => k_two_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$t\^[−-]?[\d,.]+ [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) or search(r'\$k\$[^$]*\$n\^[−-]?[\d,.]+ [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) => k_no_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$y\^[−-]?[\d,.]+ [+−-] k = [−-]?[\d,.]+\$ have two real roots', q) => k_two_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$y\^[−-]?[\d,.]+ [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) or search(r'\$k\$[^$]*\$x\^[−-]?[\d,.]+ [+−-] k = [−-]?[\d,.]+\$ have no real roots', q) => k_no_real_roots(m2, v1)
op: search(r'\$k\$[^$]*\$n\^[−-]?[\d,.]+ [+−-] k = [−-]?[\d,.]+\$ have two real roots', q) => k_two_real_roots(m2, v1)
```

```record
stage: 6.19.1
lane: discriminant_two_roots
seed: 2
source: sampler
tool: python
kind: value
tokens: 102
---
For which $k$ does $x^2 − 10x + k = 0$ have two real roots?
<|tool|>python
import sympy
x, k = sympy.symbols('x k')
print(sympy.solve_univariate_inequality(sympy.discriminant(x ** 2 - 10 * x + k, x) > 0, k, relational=False))
<|/tool|>
<|A|>k < 25<|/A|><|endoftext|>
```

```record
stage: 6.19.1
lane: discriminant_large_boundary
seed: 5
source: sampler
tool: python
kind: value
tokens: 107
---
For which $k$ does $t^2 − 100t + k = 0$ have no real roots?
<|tool|>python
import sympy
t, k = sympy.symbols('t k')
print(sympy.solve_univariate_inequality(sympy.discriminant(t ** 2 - 100 * t + k, t) < 0, k, relational=False))
<|/tool|>
<|A|>k > 2,500<|/A|><|endoftext|>
```

```record
stage: 6.19.1
lane: discriminant_no_real_roots
seed: 7
source: sampler
tool: python
kind: value
tokens: 107
---
For which $k$ does $y^2 − 100y + k = 0$ have no real roots?
<|tool|>python
import sympy
y, k = sympy.symbols('y k')
print(sympy.solve_univariate_inequality(sympy.discriminant(y ** 2 - 100 * y + k, y) < 0, k, relational=False))
<|/tool|>
<|A|>k > 2,500<|/A|><|endoftext|>
```

```record
stage: 6.19.1
lane: discriminant_large_boundary
seed: 341
source: sampler
tool: python
kind: value
tokens: 107
---
For which $k$ does $t^2 − 100t + k = 0$ have two real roots?
<|tool|>python
import sympy
t, k = sympy.symbols('t k')
print(sympy.solve_univariate_inequality(sympy.discriminant(t ** 2 - 100 * t + k, t) > 0, k, relational=False))
<|/tool|>
<|A|>k < 2,500<|/A|><|endoftext|>
```

### 6.19.2 Vieta Root Transformations

Largest admitted record of seeds 1-400: seed 331, 167 tokens.

Records: seeds 1, 157 and 331 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 331: the largest admitted op-lane record (T-602)).

```lane
stage: 6.19.2
lane: vieta_root_transform
tool: python
type: record
read: s' = $0, p' = $1 => ($0, $1)
read: $0 = 0 => $0
degenerate: search('α\\^2', q) and (abs(n[0] * n[0] - 2 * (1 - 2 * search('p = −', q)) * n[1]) >= 100000 or n[1] * n[1] >= 100000)
op: search('sum/product', q) => vieta_transform(m1, m2, m3, m4)
op: poly_from_roots(v1, m2, m3)
```

```record
stage: 6.19.2
lane: vieta_root_transform
seed: 1
source: sampler
tool: python
kind: value
tokens: 65
---
Construct the monic quadratic in $y$ with roots $0$ and $1$.
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.expand(y * (y - 1)))
<|/tool|>
<|A|>y^2 − y = 0<|/A|><|endoftext|>
```

```record
stage: 6.19.2
lane: vieta_root_transform
seed: 157
source: sampler
tool: python
kind: value
tokens: 122
---
If roots $α,β$ have $s = −201$, $p = 10,100$, find sum/product of $1/α, 1/β$.
<|tool|>python
import sympy
s, p = (-201, 10100)
print((sympy.Rational(s, p), sympy.Rational(1, p)))
<|/tool|>
<|A|>s' = −201/10,100, p' = 1/10,100<|/A|><|endoftext|>
```

```record
stage: 6.19.2
lane: vieta_root_transform
seed: 331
source: sampler
tool: python
kind: value
tokens: 167
---
If roots $α,β$ have $s = 197$, $p = 9,702$, find sum/product of $α + 10, β + 10$.
<|tool|>python
import sympy
α, β = sympy.symbols('α β')
a, b = sympy.solve([sympy.Eq(α + β, 197), sympy.Eq(α * β, 9702)], [α, β])[0]
print((a + 10 + (b + 10), (a + 10) * (b + 10)))
<|/tool|>
<|A|>s' = 217, p' = 11,772<|/A|><|endoftext|>
```

### 6.20.1 Identity Verification

Largest admitted record of seeds 1-400: seed 21, 88 tokens.

Records: seeds 1, 21 and 337 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 21: the largest admitted op-lane record (T-602)).

```lane
stage: 6.20.1
lane: identity_binomial_square_plus
tool: python
type: expr
declare: functions=none divisor_product=yes
op: expand(m1)
```

```record
stage: 6.20.1
lane: identity_binomial_square_plus
seed: 1
source: sampler
tool: python
kind: value
tokens: 70
---
Express more simply $(−n + 9)^2$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.expand_multinomial((-n + 9) ** 2))
<|/tool|>
<|A|>n^2 − 18n + 81<|/A|><|endoftext|>
```

```record
stage: 6.20.1
lane: identity_binomial_square_plus
seed: 337
source: sampler
tool: python
kind: value
tokens: 86
---
Convert to simplest form $(−9m + 100)^2$?
<|tool|>python
import sympy
m = sympy.symbols('m')
print(sympy.expand_multinomial((-9 * m + 100) ** 2))
<|/tool|>
<|A|>81m^2 − 1,800m + 10,000<|/A|><|endoftext|>
```

```record
stage: 6.20.1
lane: identity_binomial_square_plus
seed: 21
source: sampler
tool: python
kind: value
tokens: 88
---
Write in lowest terms $(10m + 100)^2$?
<|tool|>python
import sympy
m = sympy.symbols('m')
print(sympy.expand_multinomial((10 * m + 100) ** 2))
<|/tool|>
<|A|>100m^2 + 2,000m + 10,000<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 178, 93 tokens.

Records: seeds 2, 178 and 378 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 178: the largest admitted op-lane record (T-602)).

```lane
stage: 6.20.1
lane: identity_difference_squares
tool: python
type: expr
declare: functions=none divisor_product=yes
op: expand(m1)
```

```record
stage: 6.20.1
lane: identity_difference_squares
seed: 2
source: sampler
tool: python
kind: value
tokens: 68
---
Reduce to simplest form $(−x + 9)(−x − 9)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand((-x + 9) * (-x - 9)))
<|/tool|>
<|A|>x^2 − 81<|/A|><|endoftext|>
```

```record
stage: 6.20.1
lane: identity_difference_squares
seed: 378
source: sampler
tool: python
kind: value
tokens: 91
---
Simplify completely $(10t + 100)(10t − 100)$?
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.expand((10 * t + 100) * (10 * t - 100)))
<|/tool|>
<|A|>100t^2 − 10,000<|/A|><|endoftext|>
```

```record
stage: 6.20.1
lane: identity_difference_squares
seed: 178
source: sampler
tool: python
kind: value
tokens: 93
---
Convert to simplest form $(−10n + 100)(−10n − 100)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.expand((-10 * n + 100) * (-10 * n - 100)))
<|/tool|>
<|A|>100n^2 − 10,000<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 347, 89 tokens.

Records: seeds 7, 347 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.20.1
lane: identity_binomial_square_minus
tool: python
type: expr
declare: functions=none divisor_product=yes
op: expand(m1)
```

```record
stage: 6.20.1
lane: identity_binomial_square_minus
seed: 7
source: sampler
tool: python
kind: value
tokens: 84
---
Write in lowest terms $(10y − 100)^2$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.expand((10 * y - 100) ** 2))
<|/tool|>
<|A|>100y^2 − 2,000y + 10,000<|/A|><|endoftext|>
```

```record
stage: 6.20.1
lane: identity_binomial_square_minus
seed: 347
source: sampler
tool: python
kind: value
tokens: 89
---
Put in simplest form $(−10n − 100)^2$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.expand_multinomial((-10 * n - 100) ** 2))
<|/tool|>
<|A|>100n^2 + 2,000n + 10,000<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 58, 100 tokens.

Records: seeds 5, 19, 328 (the first admitted seed of each lane, and the largest). W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draw of seed 328 (`identity_boundary_coefficients`); the records of seeds 20 (`identity_boundary_coefficients`), 58 (`identity_difference_cubes`) replace it.

```lane
stage: 6.20.1
lane: identity_difference_cubes identity_boundary_coefficients
tool: python
type: expr
declare: functions=none divisor_product=yes
degenerate: n[-1] * n[-1] >= 100000
op: cancel(m1)
```

```record
stage: 6.20.1
lane: identity_difference_cubes
seed: 5
source: sampler
tool: python
kind: value
tokens: 98
---
Simplify $(t^3 − 1,000,000)/(t − 100)$?
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.cancel((t ** 3 - 1000000) / (t - 100)))
<|/tool|>
<|A|>t^2 + 100t + 10,000<|/A|><|endoftext|>
```

```record
stage: 6.20.1
lane: identity_boundary_coefficients
seed: 19
source: sampler
tool: python
kind: value
tokens: 97
---
Make simpler $(x^3 − 1,000,000)/(x − 100)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((x ** 3 - 1000000) / (x - 100)))
<|/tool|>
<|A|>x^2 + 100x + 10,000<|/A|><|endoftext|>
```

```record
stage: 6.20.1
lane: identity_difference_cubes
seed: 58
source: sampler
tool: python
kind: value
tokens: 100
---
Express in simplest form $(y^3 − 1,000,000)/(y − 100)$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.cancel((y ** 3 - 1000000) / (y - 100)))
<|/tool|>
<|A|>y^2 + 100y + 10,000<|/A|><|endoftext|>
```

```record
stage: 6.20.1
lane: identity_boundary_coefficients
seed: 20
source: sampler
tool: python
kind: value
tokens: 92
---
Simplify completely $(y^3 − 970,299)/(y − 99)$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.cancel((y ** 3 - 970299) / (y - 99)))
<|/tool|>
<|A|>y^2 + 99y + 9,801<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 112, 100 tokens.

Records: seeds 9, 112 and 286 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 112: the largest admitted op-lane record (T-602)).

```lane
stage: 6.20.1
lane: identity_sum_cubes
tool: python
type: expr
declare: functions=none divisor_product=yes
op: cancel(m1)
```

```record
stage: 6.20.1
lane: identity_sum_cubes
seed: 9
source: sampler
tool: python
kind: value
tokens: 79
---
Put in simplest form $(n^3 + 729)/(n + 9)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.cancel((n ** 3 + 729) / (n + 9)))
<|/tool|>
<|A|>n^2 − 9n + 81<|/A|><|endoftext|>
```

```record
stage: 6.20.1
lane: identity_sum_cubes
seed: 286
source: sampler
tool: python
kind: value
tokens: 98
---
Simplify $(x^3 + 1,000,000)/(x + 100)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((x ** 3 + 1000000) / (x + 100)))
<|/tool|>
<|A|>x^2 − 100x + 10,000<|/A|><|endoftext|>
```

```record
stage: 6.20.1
lane: identity_sum_cubes
seed: 112
source: sampler
tool: python
kind: value
tokens: 100
---
Express in simplest form $(n^3 + 1,000,000)/(n + 100)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.cancel((n ** 3 + 1000000) / (n + 100)))
<|/tool|>
<|A|>n^2 − 100n + 10,000<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | the expression's written shape, the relation, the letter |
| slot values | the numbers with signs, the operators |
| names | the question's letter; `k`; `α`, `β`, `t` (6.19.2) |
| output | interval arguments, the `solve` list, a tuple, an expression |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **Constant lanes inside a group.** 6.19.1 `discriminant_zero_boundary` answers `k = 0` on every draw (`$n^2 + k = 0$`, 79/79) and 6.18.1 `quadratic_sign_repeated_empty` answers `∅` on every draw (73/73). Each shares its question template with a lane that answers otherwise (`discriminant_repeated_root`, `quadratic_sign_negative_between`), so under STYLE.md §6.3 the group is not constant and the lanes stay `record`. The sibling folds them into their group-mates as a small share. | 6.19.1 seed 9 `For which $k$ does $n^2 + k = 0$ have one repeated real root?` → `k = 0`; 6.18.1 seed 5 `$(t − 25)(t − 25) < 0$` → `∅` | no |

## 9. Conventions

- **U-1. Interval arguments, not a sympy set.** The comparator reads no
  `Interval.open`/`Union` text (seval has no attribute calls), so a program
  prints `.args` of the solution set; the tuple type compares the endpoints and
  the two open flags. This is the form of `compound-inequalities.md` (L6A).

## 10. Open questions for the maintainer

None.

## 11. Not verified

- Lint and admission results: see the L6B leaf report (gates file
  `/tmp/claude-1000/b26/gates/L6B.md`); this file does not restate a count that can go stale.
- 6.19.2 1/α transforms: no draw of seeds 1-8000 has `p = 0` there; a sibling that draws it would divide by a zero root.
