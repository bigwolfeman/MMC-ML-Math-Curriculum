# Trace family: algebra.strategy_bridge (band 7, algebraic strategy)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-B7); the lint result is in §11.

Op lanes: migrated (Spec 03 STYLE §8.5, W-B7, 2026-10-08). Every lane block states `op:` lines; there is no raw lane.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-B7. Date: 2026-10-08. Measured at `a5a25a8` plus the W-B7 patch, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

Band 7 is the algebraic-strategy bridge: each substage names a method (a
substitution, a hidden factorization, a symmetric reduction, Vieta, a bound, a
parameter case split, a recurrence) and asks for its result. The tool program
is the sympy call that does the method: `sympy.solveset` or `sympy.roots` for
an equation, `sympy.symmetrize`/`sympy.solve` for a symmetric value,
`sympy.resultant` or `sympy.roots` for the image equation, `sympy.minimum` or
the derivative for a bound, a `while` loop or `sympy.summation` for a
recurrence.

## 1. Substages covered

| id | name | generator | lanes | how it differs from the others |
|---|---|---|---|---|
| 7.1 | Substitution strategy | `strategy_substitution_7_1` | 4 | an equation in a repeated inner expression; the set of real solutions |
| 7.2 | Hidden factorization | `hidden_factorization_7_2` | 4 | a polynomial equation that factors by grouping or a difference of squares |
| 7.3 | Symmetric expressions | `symmetric_expression_7_3` | 1 | x³ + y³ and kin from x + y and xy |
| 7.4 | Vieta transform | `vieta_transform_7_4` | 4 | the monic quadratic whose roots are an image of the roots of a given quadratic |
| 7.5 | Bounding inequality | `bounding_inequality_7_5` | 4 | the extremum of a quadratic and its point |
| 7.6 | Parameter cases | `parameter_cases_7_6` | 4 | the solution of an equation for every value of a parameter |
| 7.7 | Functional equation | `functional_equation_7_7` | 5 | a value of a recurrence or an additive functional equation on ℤ≥0 |

The module is `src/olympiad_data/generators/algebra/strategy_bridge.py`. Each
substage registers one generator (`GeneratorRegistry.for_stage`, checked
2026-10-08), so the rows below are every lane the tool path draws (STYLE §6.5).

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/strategy_bridge.py
stages: 7.1 7.2 7.3 7.4 7.5 7.6 7.7
stage | lane | tool | status | note
7.1 | strategy_substitution_7_1 | python | record |
7.1 | strategy_substitution_affine_7_1 | python | record |
7.1 | strategy_substitution_square_inner_7_1 | python | record |
7.1 | strategy_substitution_square_reject_7_1 | python | record | excluded: a question with no "real" (the domain that rejects the complex roots is not stated), 21/94 (§8 B-1)
7.2 | hidden_factorization_7_2 | python | record |
7.2 | hidden_factorization_grouping_7_2 | python | record |
7.2 | hidden_factorization_difference_squares_7_2 | python | record |
7.2 | hidden_factorization_domain_cancel_7_2 | python | none | copyable: every number of the answer is a question number in 94/94 draws and the label-stripped answer is a substring of the question in 57/94 (35 distinct answers); `sympy` cancels the removable factor before it solves, so no program shows the domain step (§8 B-2)
7.3 | symmetric_expression_7_3 | python | record |
7.4 | vieta_transform_7_4 | python | record |
7.4 | vieta_transform_affine_image_7_4 | python | record |
7.4 | vieta_transform_square_image_7_4 | python | record |
7.4 | vieta_transform_inverse_roots_7_4 | python | record | the question writes a zero shift `1/(α + 0)` in 9/400 draws of the stage (§8 B-3)
7.5 | bounding_inequality_7_5 | python | record |
7.5 | bounding_inequality_two_squares_7_5 | python | record |
7.5 | bounding_inequality_upper_7_5 | python | none | copyable: the question writes the maximum value k (`k − (x − h)²`), every answer number is a question number in 83/100 draws (§8 B-4)
7.5 | bounding_inequality_fixed_sum_product_7_5 | python | record | degenerate: the sum is 0, so the answer is `max = 0 at x = y = 0` whatever the method, 18/94 (§8 B-5)
7.6 | parameter_cases_7_6 | python | none | the answer is a case split on m (`m ≠ −999: x = 0; m = −999: x ∈ ℝ`) that no comparator type reads (`int`, `expr`, `lexpr`, `set`, `realset`, `record` all refuse it); every answer number is a question number in 83/109 draws (§8 B-6)
7.6 | parameter_cases_denominator_7_6 | python | none | a case split no comparator type reads; malformed answers `x = 7(m)` in 100/100 draws; every answer number is a question number in 85/100 (§8 B-6)
7.6 | parameter_cases_zero_factor_7_6 | python | none | a case split no comparator type reads; every answer number is a question number in 97/97 draws (§8 B-6)
7.6 | parameter_cases_quadratic_drop_7_6 | python | none | a case split no comparator type reads; malformed answers `0 + 99/(m)` in 16/94; every answer number is a question number in 94/94 draws (§8 B-6)
7.7 | functional_equation_7_7 | python | record | degenerate: the target is the given f(1), 7/89, or `+0xy` with f(1) = 0 (f is 0 everywhere), 2/89 (§8 B-7); zero coefficients in the question (§8 B-8)
7.7 | functional_equation_arithmetic_difference_7_7 | python | record | degenerate: the step is `0n+0`, so the answer is the given f(0), 3/81 (§8 B-7); zero coefficients in the question (§8 B-8)
7.7 | functional_equation_geometric_step_7_7 | python | record | zero coefficients in the question (§8 B-8); a fixed point in 5/79 draws (§8 B-9)
7.7 | functional_equation_second_difference_7_7 | python | record |
7.7 | functional_equation_parity_step_7_7 | python | record | degenerate: the target is a given value f(0) or f(1), or the step is `+0`, 21/79 (§8 B-7)
```

## 2. Tool

`python` for every lane. Band 7 is in bands 0-8, where STYLE §6.1 fixes
Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 7.3 --seeds 1`:

```text
===== seed 1  generator 0 symmetric_expression_7_3  lane symmetric_expression_7_3  tokens 101  answer '64'
The pair $x,y$ has sum $4$ and product $0$. Obtain the value of $x³ + y³$?
<|S|>
<|0|> $s = x + y = 4, p = xy = 0$
<|1|> $x³ + y³ = s³ − 3ps$
<|2|> $x³ + y³ = (4)³ − 3(0)(4) = 64$
<|/S|>
<|A|>
64
<|/A|>
```

## 4. Instance and IR

```text
facts:     the coefficients of the question's equation, expression or recurrence (int)
relations: r0 := the method the substage names, applied to the facts
query:     r0 (a solution set, a value, a monic equation in z, an extremum and its point)
answer_type: set | int | lexpr | record
```

The ops read the question through `ops/transcribe.py`; every number of the
question reaches the program (grounding) except the `2` of the second
difference in `f(n+2)`, which the 7.7 second-difference block names in
`wording:` (the loop steps one index at a time and carries the first
difference).

## 5. Tool records

Every lane block is an op lane (STYLE §8.5). The ops are in
`src/olympiad_data/tool_records/ops/algebra.py` (band 7 section) and
`ops/equations.py` (recurrences section). Each op has two emitters with
different honest shapes, picked per draw by the draw key, a parity generator in
the lanes' ranges and a reference oracle by another route
(`tests/tool_records/ops/test_parity.py`, `OPS_PARITY_N=1000`).

### Substage 7.1

`solution_set` writes `sympy.solveset(…, x, sympy.S.Reals)` when the question
asks for real solutions; `roots` writes `sympy.roots` otherwise. The
square_reject lane is its own block: a question with no "real" hides the
domain that rejects the complex roots (§8 B-1).

```lane
stage: 7.1
lane: strategy_substitution_affine_7_1 strategy_substitution_7_1 strategy_substitution_square_inner_7_1
tool: python
op: search('^[^$]*\\$[a-z]\\$', q) => solution_set(m2, v1)
op: search('real', q) => solution_set(m1, v1)
op: roots(m1, v1)
```

```record
stage: 7.1
lane: strategy_substitution_affine_7_1
seed: 1
source: sampler
tool: python
kind: value
tokens: 136
---
What number makes $(3x − 99)² − 1,999(3x − 99) + 999,000 = 0$ hold over the reals?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq((3 * x - 99) ** 2 - 1999 * (3 * x - 99) + 999000, 0).as_set())
<|/tool|>
<|A|>x = 366, 1,099/3<|/A|><|endoftext|>
```

```record
stage: 7.1
lane: strategy_substitution_7_1
seed: 2
source: sampler
tool: python
kind: value
tokens: 89
---
Over the reals, solve for the unknown in $(x + 18)² = 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq((x + 18) ** 2, 0), x, sympy.S.Reals))
<|/tool|>
<|A|>x = −18<|/A|><|endoftext|>
```

```record
stage: 7.1
lane: strategy_substitution_7_1
seed: 6
source: sampler
tool: python
kind: value
tokens: 98
---
Determine the value in $(x + 24)² − 7(x + 24) + 10 = 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve((x + 24) ** 2 - 7 * (x + 24) + 10, x))
<|/tool|>
<|A|>x = −22, −19<|/A|><|endoftext|>
```

```record
stage: 7.1
lane: strategy_substitution_square_inner_7_1
seed: 5
source: sampler
tool: python
kind: value
tokens: 131
---
What makes $((x + 99)²)² − 10((x + 99)²) + 9 = 0$ a true statement over the reals?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(((x + 99) ** 2) ** 2 - 10 * (x + 99) ** 2 + 9, 0).as_set())
<|/tool|>
<|A|>x = −102, −100, −98, −96<|/A|><|endoftext|>
```

```record
stage: 7.1
lane: strategy_substitution_square_inner_7_1
seed: 13
source: sampler
tool: python
kind: value
tokens: 136
---
Real $x$ satisfies $(x²)² − 10,001(x²) + 10,000 = 0$. Determine the complete solution set?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq((x ** 2) ** 2 - 10001 * x ** 2 + 10000, 0), x, sympy.S.Reals))
<|/tool|>
<|A|>x = −100, −1, 1, 100<|/A|><|endoftext|>
```

```record
stage: 7.1
lane: strategy_substitution_square_inner_7_1
seed: 150
source: sampler
tool: python
kind: value
tokens: 168
---
Real $x$ satisfies $((x − 100)²)² − 10,100((x − 100)²) + 1,000,000 = 0$. Calculate the complete solution set?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(((x - 100) ** 2) ** 2 - 10100 * (x - 100) ** 2 + 1000000, 0), x, sympy.S.Reals))
<|/tool|>
<|A|>x = 0, 90, 110, 200<|/A|><|endoftext|>
```

```lane
stage: 7.1
lane: strategy_substitution_square_reject_7_1
tool: python
exclude: not search('real', q)
op: search('^[^$]*\\$[a-z]\\$', q) => solution_set(m2, v1)
op: solution_set(m1, v1)
```

```record
stage: 7.1
lane: strategy_substitution_square_reject_7_1
seed: 9
source: sampler
tool: python
kind: value
tokens: 155
---
Suppose $((x + 1,000)²)² + 984((x + 1,000)²) − 16,000 = 0$, list every real $x$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(((x + 1000) ** 2) ** 2 + 984 * (x + 1000) ** 2 - 16000, 0), x, sympy.S.Reals))
<|/tool|>
<|A|>x = −1,004, −996<|/A|><|endoftext|>
```

```record
stage: 7.1
lane: strategy_substitution_square_reject_7_1
seed: 27
source: sampler
tool: python
kind: value
tokens: 118
---
Figure out the set of real $x$ with $((x + 1)²)² + 16((x + 1)²) − 80 = 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(((x + 1) ** 2) ** 2 + 16 * (x + 1) ** 2 - 80, 0).as_set())
<|/tool|>
<|A|>x = −3, 1<|/A|><|endoftext|>
```

```record
stage: 7.1
lane: strategy_substitution_square_reject_7_1
seed: 93
source: sampler
tool: python
kind: value
tokens: 153
---
Figure out the set of real $x$ with $((x − 99)²)² − 9,001((x − 99)²) − 9,990,000 = 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(((x - 99) ** 2) ** 2 - 9001 * (x - 99) ** 2 - 9990000, 0), x, sympy.S.Reals))
<|/tool|>
<|A|>x = −1, 199<|/A|><|endoftext|>
```

### Substage 7.2

```lane
stage: 7.2
lane: hidden_factorization_grouping_7_2 hidden_factorization_7_2 hidden_factorization_difference_squares_7_2
tool: python
op: search('^[^$]*\\$[a-z]\\$', q) => solution_set(m2, v1)
op: search('real', q) => solution_set(m1, v1)
op: roots(m1, v1)
```

```record
stage: 7.2
lane: hidden_factorization_grouping_7_2
seed: 1
source: sampler
tool: python
kind: value
tokens: 127
---
Obtain the real solution set of $(x − 6)(x − 1) + (x − 6)(x − 100) = 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq((x - 6) * (x - 1) + (x - 6) * (x - 100), 0), x, sympy.S.Reals))
<|/tool|>
<|A|>x = 6, 101/2<|/A|><|endoftext|>
```

```record
stage: 7.2
lane: hidden_factorization_grouping_7_2
seed: 3
source: sampler
tool: python
kind: value
tokens: 84
---
Solve $(x)(x) + (x)(x + 16) = 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x * x + x * (x + 16), 0), x))
<|/tool|>
<|A|>x = −8, 0<|/A|><|endoftext|>
```

```record
stage: 7.2
lane: hidden_factorization_grouping_7_2
seed: 4
source: sampler
tool: python
kind: value
tokens: 133
---
Real $x$ satisfies $(x − 100)(x − 5) + (x − 100)(x + 9) = 0$. Figure out the complete solution set?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq((x - 100) * (x - 5) + (x - 100) * (x + 9), 0), x, sympy.S.Reals))
<|/tool|>
<|A|>x = −2, 100<|/A|><|endoftext|>
```

```record
stage: 7.2
lane: hidden_factorization_grouping_7_2
seed: 335
source: sampler
tool: python
kind: value
tokens: 149
---
Real $x$ satisfies $(x − 999)(x − 1,000) + (x − 999)(x − 999) = 0$. Discover the complete solution set?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq((x - 999) * (x - 1000) + (x - 999) * (x - 999), 0), x, sympy.S.Reals))
<|/tool|>
<|A|>x = 999, 1,999/2<|/A|><|endoftext|>
```

```record
stage: 7.2
lane: hidden_factorization_7_2
seed: 2
source: sampler
tool: python
kind: value
tokens: 77
---
Given that $(x + 19)(x) = 0$, list every real $x$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq((x + 19) * x, 0).as_set())
<|/tool|>
<|A|>x = −19, 0<|/A|><|endoftext|>
```

```record
stage: 7.2
lane: hidden_factorization_difference_squares_7_2
seed: 5
source: sampler
tool: python
kind: value
tokens: 71
---
Find the set of real $x$ with $(x)² = 81$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(x ** 2, 81).as_set())
<|/tool|>
<|A|>x = −9, 9<|/A|><|endoftext|>
```

### Substage 7.3

`symmetric_value` takes the target and the two given equations; it substitutes
the solution of the system (`sympy.solve(..., dict=True)` or the unpacked first
solution). `symmetric_value_sp` reads "sum s and product p" from the words and
writes the two equations itself.

```lane
stage: 7.3
lane: symmetric_expression_7_3
tool: python
op: search('has sum', q) => symmetric_value_sp(m4, m2, m3)
op: search('the sum of', q) => symmetric_value_sp(m5, m3, m4)
op: search('^Real numbers', q) => symmetric_value(m4, m2, m3)
op: search('value of \\$[^$]*\\$ when', q) => symmetric_value(m1, m2, m3)
op: symmetric_value(m3, m1, m2)
```

```record
stage: 7.3
lane: symmetric_expression_7_3
seed: 1
source: sampler
tool: python
kind: value
tokens: 130
---
The pair $x,y$ has sum $4$ and product $0$. Obtain the value of $x³ + y³$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
a, b = sympy.solve([sympy.Eq(x + y, 4), sympy.Eq(x * y, 0)], [x, y])[0]
print(sympy.simplify((x ** 3 + y ** 3).subs({x: a, y: b})))
<|/tool|>
<|A|>64<|/A|><|endoftext|>
```

```record
stage: 7.3
lane: symmetric_expression_7_3
seed: 2
source: sampler
tool: python
kind: value
tokens: 125
---
Discover the value of $x² + y²$ when $x + y = −28$ and $xy = 195$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.expand((x ** 2 + y ** 2).subs(sympy.solve([sympy.Eq(x + y, -28), sympy.Eq(x * y, 195)], [x, y], dict=True)[0])))
<|/tool|>
<|A|>394<|/A|><|endoftext|>
```

```record
stage: 7.3
lane: symmetric_expression_7_3
seed: 3
source: sampler
tool: python
kind: value
tokens: 136
---
If $x + y = −32$ and $xy = 256$, what exactly does $x² + y²$ equal?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
a, b = sympy.solve([sympy.Eq(x + y, -32), sympy.Eq(x * y, 256)], [x, y])[0]
print(sympy.simplify((x ** 2 + y ** 2).subs({x: a, y: b})))
<|/tool|>
<|A|>512<|/A|><|endoftext|>
```

```record
stage: 7.3
lane: symmetric_expression_7_3
seed: 4
source: sampler
tool: python
kind: value
tokens: 134
---
When the sum of $x$ and $y$ is $200$ while their product is $10,000$, discover the value of $(x − y)²$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.expand(((x - y) ** 2).subs(sympy.solve([sympy.Eq(x + y, 200), sympy.Eq(x * y, 10000)], [x, y], dict=True)[0])))
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 7.3
lane: symmetric_expression_7_3
seed: 9
source: sampler
tool: python
kind: value
tokens: 131
---
Real numbers $x,y$ satisfy $x + y = −19$ and $xy = 90$. Derive the value of $x² + y²$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.expand((x ** 2 + y ** 2).subs(sympy.solve([sympy.Eq(x + y, -19), sympy.Eq(x * y, 90)], [x, y], dict=True)[0])))
<|/tool|>
<|A|>181<|/A|><|endoftext|>
```

```record
stage: 7.3
lane: symmetric_expression_7_3
seed: 343
source: sampler
tool: python
kind: value
tokens: 170
---
Given that the sum of $x$ and $y$ is $−2,000$ while their product is $1,000,000$, calculate the value of $x³ + y³$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
a, b = sympy.solve([sympy.Eq(x + y, -2000), sympy.Eq(x * y, 1000000)], [x, y])[0]
print(sympy.simplify((x ** 3 + y ** 3).subs({x: a, y: b})))
<|/tool|>
<|A|>−2,000,000,000<|/A|><|endoftext|>
```

### Substage 7.4

`root_image_equation` names the image letter `z` (`declare: letters=z`); one
emitter expands `(z − T(r1))(z − T(r2))` over `sympy.roots`, the other takes
`sympy.resultant(p, z − T(x), x)` (made monic with `sympy.monic` for `1/x`).

```lane
stage: 7.4
lane: vieta_transform_affine_image_7_4 vieta_transform_7_4 vieta_transform_square_image_7_4 vieta_transform_inverse_roots_7_4
tool: python
declare: letters=z
op: search('where \\$α,β\\$', q) => root_image_equation(m4, m1, m2)
op: search('roots of \\$[^$]*\\$ are', q) => root_image_equation(m1, m4, m5)
op: search('\\$α\\$ and \\$β\\$ are the', q) => root_image_equation(m3, m4, m5)
op: search('has (nonzero )?roots \\$α,β\\$', q) => root_image_equation(m1, m3, m4)
op: root_image_equation(m2, m3, m4)
```

```record
stage: 7.4
lane: vieta_transform_affine_image_7_4
seed: 1
source: sampler
tool: python
kind: value
tokens: 150
---
Let $α,β$ be roots of $x² − 1,100x + 100,000 = 0$. Obtain the monic equation with roots $−5α$ and $−5β$?
<|tool|>python
import sympy
x, z = sympy.symbols('x z')
print(sympy.Eq(sympy.resultant(x ** 2 - 1100 * x + 100000, z + 5 * x, x), 0))
<|/tool|>
<|A|>z² + 5,500z + 2,500,000 = 0<|/A|><|endoftext|>
```

```record
stage: 7.4
lane: vieta_transform_affine_image_7_4
seed: 3
source: sampler
tool: python
kind: value
tokens: 157
---
Suppose $x² + 109x + 900 = 0$ has roots $α,β$. Find the monic equation with roots $3α$ and $3β$?
<|tool|>python
import sympy
x, z = sympy.symbols('x z')
r1, r2 = sympy.roots(x ** 2 + 109 * x + 900, x, multiple=True)
print(sympy.Eq(sympy.expand((z - 3 * r1) * (z - 3 * r2)), 0))
<|/tool|>
<|A|>z² + 327z + 8,100 = 0<|/A|><|endoftext|>
```

```record
stage: 7.4
lane: vieta_transform_affine_image_7_4
seed: 4
source: sampler
tool: python
kind: value
tokens: 172
---
When $α$ and $β$ are the roots of $x² − 21x + 110 = 0$, discover the monic equation whose roots are $−3α + 1$ and $−3β + 1$?
<|tool|>python
import sympy
x, z = sympy.symbols('x z')
r1, r2 = sympy.roots(x ** 2 - 21 * x + 110, x, multiple=True)
print(sympy.Eq(sympy.expand((z - (-3 * r1 + 1)) * (z - (-3 * r2 + 1))), 0))
<|/tool|>
<|A|>z² + 61z + 928 = 0<|/A|><|endoftext|>
```

```record
stage: 7.4
lane: vieta_transform_7_4
seed: 2
source: sampler
tool: python
kind: value
tokens: 191
---
The roots of $x² + 8x = 0$ are $α$ and $β$. Discover the monic quadratic with roots $1/(α − 1,000)$ and $1/(β − 1,000)$?
<|tool|>python
import sympy
x, z = sympy.symbols('x z')
r1, r2 = sympy.roots(x ** 2 + 8 * x, x, multiple=True)
print(sympy.Eq(sympy.expand((z - 1 / (r1 - 1000)) * (z - 1 / (r2 - 1000))), 0))
<|/tool|>
<|A|>z² + 251/126,000z + 1/1,008,000 = 0<|/A|><|endoftext|>
```

```record
stage: 7.4
lane: vieta_transform_7_4
seed: 57
source: sampler
tool: python
kind: value
tokens: 221
---
Given $α$ and $β$ are the roots of $x² − 1,997x + 997,002 = 0$, find the monic equation whose roots are $1/(α + 1,000)$ and $1/(β + 1,000)$?
<|tool|>python
import sympy
x, z = sympy.symbols('x z')
r1, r2 = sympy.roots(x ** 2 - 1997 * x + 997002, x, multiple=True)
print(sympy.Eq(sympy.expand((z - 1 / (r1 + 1000)) * (z - 1 / (r2 + 1000))), 0))
<|/tool|>
<|A|>z² − 3,997/3,994,002z + 1/3,994,002 = 0<|/A|><|endoftext|>
```

```record
stage: 7.4
lane: vieta_transform_square_image_7_4
seed: 5
source: sampler
tool: python
kind: value
tokens: 157
---
Find the monic equation whose roots are $α²$ and $β²$, where $α,β$ are the roots of $x² + 2x − 255 = 0$?
<|tool|>python
import sympy
x, z = sympy.symbols('x z')
r1, r2 = sympy.roots(x ** 2 + 2 * x - 255, x, multiple=True)
print(sympy.Eq(sympy.expand((z - r1 ** 2) * (z - r2 ** 2)), 0))
<|/tool|>
<|A|>z² − 514z + 65,025 = 0<|/A|><|endoftext|>
```

```record
stage: 7.4
lane: vieta_transform_inverse_roots_7_4
seed: 9
source: sampler
tool: python
kind: value
tokens: 174
---
Suppose $α$ and $β$ are the nonzero roots of $x² + 110x + 1,000 = 0$, identify the monic equation whose roots are $1/α$ and $1/β$?
<|tool|>python
import sympy
x, z = sympy.symbols('x z')
r1, r2 = sympy.roots(x ** 2 + 110 * x + 1000, x, multiple=True)
print(sympy.Eq(sympy.expand((z - 1 / r1) * (z - 1 / r2)), 0))
<|/tool|>
<|A|>z² + 11/100z + 1/1,000 = 0<|/A|><|endoftext|>
```

### Substage 7.5

The answer is a record `min = v at x = p`, read as the pair `(v, p)`; the
program prints the pair (`sympy.minimum` and the point where f equals it, or the
critical point of the derivative).

```lane
stage: 7.5
lane: bounding_inequality_7_5 bounding_inequality_two_squares_7_5
tool: python
type: record
read: min = $0 at x = $1 => ($0, $1)
op: search('^[^$]*\\$[a-z]\\$', q) => quadratic_min(m2)
op: quadratic_min(m1)
```

```record
stage: 7.5
lane: bounding_inequality_7_5
seed: 2
source: sampler
tool: python
kind: value
tokens: 112
---
Over all real $x$, discover the minimum of $x² − 60x + 900$?
<|tool|>python
import sympy
x = sympy.symbols('x')
f = x ** 2 - 60 * x + 900
m = sympy.minimum(f, x)
print((m, sympy.solve(sympy.Eq(f, m), x)[0]))
<|/tool|>
<|A|>min = 0 at x = 30<|/A|><|endoftext|>
```

```record
stage: 7.5
lane: bounding_inequality_two_squares_7_5
seed: 5
source: sampler
tool: python
kind: value
tokens: 117
---
Find the minimum value of $(x)² + (x + 8)² − 23$ over real $x$?
<|tool|>python
import sympy
x = sympy.symbols('x')
f = x ** 2 + (x + 8) ** 2 - 23
m = sympy.minimum(f, x)
print((m, sympy.solve(sympy.Eq(f, m), x)[0]))
<|/tool|>
<|A|>min = 9 at x = −4<|/A|><|endoftext|>
```

```record
stage: 7.5
lane: bounding_inequality_two_squares_7_5
seed: 276
source: sampler
tool: python
kind: value
tokens: 134
---
Figure out the smallest value attained by $(x − 1)² + (x + 1)² − 1,000$ for real $x$?
<|tool|>python
import sympy
x = sympy.symbols('x')
f = (x - 1) ** 2 + (x + 1) ** 2 - 1000
m = sympy.minimum(f, x)
print((m, sympy.solve(sympy.Eq(f, m), x)[0]))
<|/tool|>
<|A|>min = −998 at x = 0<|/A|><|endoftext|>
```

```lane
stage: 7.5
lane: bounding_inequality_fixed_sum_product_7_5
tool: python
type: record
read: max = $0 at x = y = $1 => ($0, $1)
degenerate: search('x \\+ y = 0\\$', q) or search('sum \\$0\\$', q)
op: search('^Real numbers', q) => max_product_fixed_sum(m3, m2)
op: search('^For real', q) => max_product_fixed_sum(m3, m2)
op: search('subject to', q) => max_product_fixed_sum(m1, m2)
op: search('when \\$', q) => max_product_fixed_sum(m1, m3)
op: max_product_fixed_sum(m3, m1)
```

```record
stage: 7.5
lane: bounding_inequality_fixed_sum_product_7_5
seed: 9
source: sampler
tool: python
kind: value
tokens: 146
---
Derive the maximum of $xy$ when $x,y$ are real and $x + y = 1,000$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
f = (x * y).subs(y, sympy.solve(sympy.Eq(x + y, 1000), y)[0])
p = sympy.solve(sympy.diff(f, x), x)[0]
print((f.subs(x, p), p))
<|/tool|>
<|A|>max = 250,000 at x = y = 500<|/A|><|endoftext|>
```

```record
stage: 7.5
lane: bounding_inequality_fixed_sum_product_7_5
seed: 12
source: sampler
tool: python
kind: value
tokens: 138
---
Figure out the greatest value of $xy$ subject to $x + y = 1$ with $x,y$ real?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
f = (x * y).subs(y, sympy.solve(sympy.Eq(x + y, 1), y)[0])
m = sympy.maximum(f, x)
print((m, sympy.solve(sympy.Eq(f, m), x)[0]))
<|/tool|>
<|A|>max = 1/4 at x = y = 1/2<|/A|><|endoftext|>
```

```record
stage: 7.5
lane: bounding_inequality_fixed_sum_product_7_5
seed: 24
source: sampler
tool: python
kind: value
tokens: 135
---
Real numbers $x,y$ have sum $−21$. Locate the maximum of $xy$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
f = (x * y).subs(y, sympy.solve(sympy.Eq(x + y, -21), y)[0])
p = sympy.solve(sympy.diff(f, x), x)[0]
print((f.subs(x, p), p))
<|/tool|>
<|A|>max = 441/4 at x = y = −21/2<|/A|><|endoftext|>
```

```record
stage: 7.5
lane: bounding_inequality_fixed_sum_product_7_5
seed: 38
source: sampler
tool: python
kind: value
tokens: 132
---
Suppose $x + y = 6$ for real $x,y$, figure out the largest possible value of $xy$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
f = (x * y).subs(y, sympy.solve(sympy.Eq(x + y, 6), y)[0])
p = sympy.solve(sympy.diff(f, x), x)[0]
print((f.subs(x, p), p))
<|/tool|>
<|A|>max = 9 at x = y = 3<|/A|><|endoftext|>
```

```record
stage: 7.5
lane: bounding_inequality_fixed_sum_product_7_5
seed: 132
source: sampler
tool: python
kind: value
tokens: 148
---
When $x + y = −1,000$ for real $x,y$, obtain the largest possible value of $xy$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
f = (x * y).subs(y, sympy.solve(sympy.Eq(x + y, -1000), y)[0])
m = sympy.maximum(f, x)
print((m, sympy.solve(sympy.Eq(f, m), x)[0]))
<|/tool|>
<|A|>max = 250,000 at x = y = −500<|/A|><|endoftext|>
```

```record
stage: 7.5
lane: bounding_inequality_fixed_sum_product_7_5
seed: 133
source: sampler
tool: python
kind: value
tokens: 139
---
For real $x,y$ with $x + y = 29$, figure out the maximum of $xy$?
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
f = (x * y).subs(y, sympy.solve(sympy.Eq(x + y, 29), y)[0])
p = sympy.solve(sympy.diff(f, x), x)[0]
print((f.subs(x, p), p))
<|/tool|>
<|A|>max = 841/4 at x = y = 29/2<|/A|><|endoftext|>
```

### Substage 7.7

Each recurrence op has a loop emitter (one `while` loop over the index,
`Emitter(loop=True)`) and a closed-form emitter (`sympy.summation`, or the
parity of the index). `declare: functions=f` reads `f(n)` as a function
letter; the program never reads the letter (it writes the step).

```lane
stage: 7.7
lane: functional_equation_arithmetic_difference_7_7
tool: python
declare: functions=f
degenerate: search('=0n\\+0\\$', q)
op: search('^Let \\$f\\$ on', q) => difference_recurrence(m3, m4, m5)
op: search('^[^$]*\\$f\\([0-9,]+\\)\\$', q) => difference_recurrence(m4, m5, m1)
op: search('function \\$f\\$ on the nonnegative integers has', q) => difference_recurrence(m2, m3, m4)
op: search('^For nonnegative integers', q) => difference_recurrence(m2, m3, m4)
op: search('\\$ for nonnegative integers \\$', q) => difference_recurrence(m1, m2, m4)
op: difference_recurrence(m1, m2, m3)
```

```record
stage: 7.7
lane: functional_equation_arithmetic_difference_7_7
seed: 1
source: sampler
tool: python
kind: value
tokens: 118
---
Obtain $f(1)$ for the function $f$ on $ℤ_{≥0}$ with $f(0)=−1,000$ and $f(n+1)-f(n)=0n−17$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(-1000 + sympy.summation(0 * n - 17, (n, 0, 1 - 1)))
<|/tool|>
<|A|>−1,017<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_arithmetic_difference_7_7
seed: 3
source: sampler
tool: python
kind: value
tokens: 102
---
A function $f$ on the nonnegative integers has $f(0)=100$ and $f(n+1)-f(n)=−100n+0$. Find the value of $f(2)$?
<|tool|>python
v, n = (100, 0)
while n < 2:
    v += -100 * n + 0
    n += 1
print(v)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_arithmetic_difference_7_7
seed: 4
source: sampler
tool: python
kind: value
tokens: 116
---
On the nonnegative integers, $f(0)=−9$ and $f(n+1)-f(n)=−1,000n+1$. Figure out the value of $f(99)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(-9 + sympy.summation(-1000 * n + 1, (n, 0, 99 - 1)))
<|/tool|>
<|A|>−4,850,910<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_arithmetic_difference_7_7
seed: 20
source: sampler
tool: python
kind: value
tokens: 109
---
For nonnegative integers $n$, $f(0)=0$ and $f(n+1)-f(n)=999n−1$. Locate $f(999)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.summation(999 * n - 1, (n, 0, 999 - 1)))
<|/tool|>
<|A|>498,001,500<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_arithmetic_difference_7_7
seed: 21
source: sampler
tool: python
kind: value
tokens: 94
---
Given $f(0)=−16$ and $f(n+1)-f(n)=3n+14$ for nonnegative integers $n$, what is $f(1)$?
<|tool|>python
v, n = (-16, 0)
while n < 1:
    v += 3 * n + 14
    n += 1
print(v)
<|/tool|>
<|A|>−2<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_arithmetic_difference_7_7
seed: 22
source: sampler
tool: python
kind: value
tokens: 94
---
Let $f$ on $ℤ_{≥0}$ satisfy $f(0)=−1$ and $f(n+1)-f(n)=7n−1$. Discover $f(2)$?
<|tool|>python
v, n = (-1, 0)
while n < 2:
    v += 7 * n - 1
    n += 1
print(v)
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_arithmetic_difference_7_7
seed: 294
source: sampler
tool: python
kind: value
tokens: 122
---
A function $f$ on the nonnegative integers has $f(0)=1,000$ and $f(n+1)-f(n)=−11n+1,000$. What is the value of $f(9)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(1000 + sympy.summation(-11 * n + 1000, (n, 0, 9 - 1)))
<|/tool|>
<|A|>9,604<|/A|><|endoftext|>
```

```lane
stage: 7.7
lane: functional_equation_geometric_step_7_7
tool: python
declare: functions=f
op: search('^Let \\$f\\$ on', q) => affine_recurrence(m3, m4, m5)
op: search('^[^$]*\\$f\\([0-9,]+\\)\\$', q) => affine_recurrence(m4, m5, m1)
op: search('function \\$f\\$ on the nonnegative integers has', q) => affine_recurrence(m2, m3, m4)
op: search('^For nonnegative integers', q) => affine_recurrence(m2, m3, m4)
op: search('\\$ for nonnegative integers \\$', q) => affine_recurrence(m1, m2, m4)
op: affine_recurrence(m1, m2, m3)
```

```record
stage: 7.7
lane: functional_equation_geometric_step_7_7
seed: 5
source: sampler
tool: python
kind: value
tokens: 95
---
For nonnegative integers $n$, $f(0)=−12$ and $f(n+1)=2f(n)+100$. Find $f(5)$?
<|tool|>python
v, n = (-12, 0)
while n < 5:
    v = 2 * v + 100
    n += 1
print(v)
<|/tool|>
<|A|>2,716<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_geometric_step_7_7
seed: 6
source: sampler
tool: python
kind: value
tokens: 104
---
On the nonnegative integers, $f(0)=0$ and $f(n+1)=−2f(n)+3$. What is the value of $f(2)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(0 * (-2) ** 2 + sympy.summation(3 * (-2) ** n, (n, 0, 2 - 1)))
<|/tool|>
<|A|>−3<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_geometric_step_7_7
seed: 10
source: sampler
tool: python
kind: value
tokens: 108
---
Identify $f(1)$ for the function $f$ on $ℤ_{≥0}$ with $f(0)=6$ and $f(n+1)=−2f(n)+99$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(6 * -2 + sympy.summation(99 * (-2) ** n, (n, 0, 1 - 1)))
<|/tool|>
<|A|>87<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_geometric_step_7_7
seed: 17
source: sampler
tool: python
kind: value
tokens: 97
---
Provided $f(0)=−7$ and $f(n+1)=3f(n)+0$ for nonnegative integers $n$, figure out $f(10)$?
<|tool|>python
v, n = (-7, 0)
while n < 10:
    v = 3 * v + 0
    n += 1
print(v)
<|/tool|>
<|A|>−413,343<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_geometric_step_7_7
seed: 29
source: sampler
tool: python
kind: value
tokens: 101
---
Let $f$ on $ℤ_{≥0}$ satisfy $f(0)=999$ and $f(n+1)=−2f(n)+0$. Determine $f(3)$?
<|tool|>python
v, n = (999, 0)
while n < 3:
    v = -2 * v + 0
    n += 1
print(v)
<|/tool|>
<|A|>−7,992<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_geometric_step_7_7
seed: 34
source: sampler
tool: python
kind: value
tokens: 103
---
A function $f$ on the nonnegative integers has $f(0)=9$ and $f(n+1)=2f(n)−9$. Derive the value of $f(1)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(9 * 2 + sympy.summation(-9 * 2 ** n, (n, 0, 1 - 1)))
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_geometric_step_7_7
seed: 37
source: sampler
tool: python
kind: value
tokens: 123
---
A function $f$ on the nonnegative integers has $f(0)=1,000$ and $f(n+1)=−2f(n)+999$. Determine the value of $f(4)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(1000 * (-2) ** 4 + sympy.summation(999 * (-2) ** n, (n, 0, 4 - 1)))
<|/tool|>
<|A|>11,005<|/A|><|endoftext|>
```

```lane
stage: 7.7
lane: functional_equation_second_difference_7_7
tool: python
declare: functions=f
wording: 2
op: search('^Let \\$f\\$ on', q) => second_difference_recurrence(m3, m4, m5, m6)
op: search('^[^$]*\\$f\\([0-9,]+\\)\\$', q) => second_difference_recurrence(m4, m5, m6, m1)
op: search('function \\$f\\$ on the nonnegative integers has', q) => second_difference_recurrence(m2, m3, m4, m5)
op: search('^For nonnegative integers', q) => second_difference_recurrence(m2, m3, m4, m5)
op: search('\\$ for nonnegative integers \\$', q) => second_difference_recurrence(m1, m2, m3, m5)
op: second_difference_recurrence(m1, m2, m3, m4)
```

```record
stage: 7.7
lane: functional_equation_second_difference_7_7
seed: 7
source: sampler
tool: python
kind: value
tokens: 118
---
For nonnegative integers $n$, $f(0)=0$, $f(1)=7$, and $f(n+2)-2f(n+1)+f(n)=−6$. Identify $f(1,000)$?
<|tool|>python
v, d, n = (0, 7, 0)
while n < 1000:
    v += d
    d += -6
    n += 1
print(v)
<|/tool|>
<|A|>−2,990,000<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_second_difference_7_7
seed: 13
source: sampler
tool: python
kind: value
tokens: 134
---
Let $f$ on $ℤ_{≥0}$ satisfy $f(0)=−1,000$, $f(1)=99$, and $f(n+2)-2f(n+1)+f(n)=−10$. Determine $f(17)$?
<|tool|>python
v, d, n = (-1000, 99 + 1000, 0)
while n < 17:
    v += d
    d += -10
    n += 1
print(v)
<|/tool|>
<|A|>16,323<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_second_difference_7_7
seed: 16
source: sampler
tool: python
kind: value
tokens: 122
---
Obtain $f(4)$ for the function $f$ on $ℤ_{≥0}$ with $f(0)=−6$, $f(1)=−10$, and $f(n+2)-2f(n+1)+f(n)=3$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(-6 + sympy.summation(-10 + 6 + 3 * n, (n, 0, 4 - 1)))
<|/tool|>
<|A|>−4<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_second_difference_7_7
seed: 45
source: sampler
tool: python
kind: value
tokens: 124
---
A function $f$ on the nonnegative integers has $f(0)=−10$, $f(1)=−16$, and $f(n+2)-2f(n+1)+f(n)=0$. Derive the value of $f(2)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(-10 + sympy.summation(-16 + 10 + 0 * n, (n, 0, 2 - 1)))
<|/tool|>
<|A|>−22<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_second_difference_7_7
seed: 60
source: sampler
tool: python
kind: value
tokens: 123
---
Provided $f(0)=999$, $f(1)=0$, and $f(n+2)-2f(n+1)+f(n)=−999$ for nonnegative integers $n$, find $f(9)$?
<|tool|>python
v, d, n = (999, 0 - 999, 0)
while n < 9:
    v += d
    d += -999
    n += 1
print(v)
<|/tool|>
<|A|>−43,956<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_second_difference_7_7
seed: 80
source: sampler
tool: python
kind: value
tokens: 122
---
On the nonnegative integers, $f(0)=0$, $f(1)=99$, and $f(n+2)-2f(n+1)+f(n)=−1,000$. Determine the value of $f(10)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.summation(99 - 1000 * n, (n, 0, 10 - 1)))
<|/tool|>
<|A|>−44,010<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_second_difference_7_7
seed: 234
source: sampler
tool: python
kind: value
tokens: 133
---
A function $f$ on the nonnegative integers has $f(0)=−16$, $f(1)=−99$, and $f(n+2)-2f(n+1)+f(n)=99$. Calculate the value of $f(100)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print(-16 + sympy.summation(-99 + 16 + 99 * n, (n, 0, 100 - 1)))
<|/tool|>
<|A|>481,734<|/A|><|endoftext|>
```

```lane
stage: 7.7
lane: functional_equation_parity_step_7_7
tool: python
declare: functions=f
degenerate: search('\\$f\\([01]\\)\\$', q) or search('f\\(n\\)\\+0\\$', q)
op: search('^Let \\$f\\$ on', q) => step_two_recurrence(m3, m4, m5, m6)
op: search('^[^$]*\\$f\\([0-9,]+\\)\\$', q) => step_two_recurrence(m4, m5, m6, m1)
op: search('function \\$f\\$ on the nonnegative integers has', q) => step_two_recurrence(m2, m3, m4, m5)
op: search('^For nonnegative integers', q) => step_two_recurrence(m2, m3, m4, m5)
op: search('\\$ for nonnegative integers \\$', q) => step_two_recurrence(m1, m2, m3, m5)
op: step_two_recurrence(m1, m2, m3, m4)
```

```record
stage: 7.7
lane: functional_equation_parity_step_7_7
seed: 11
source: sampler
tool: python
kind: value
tokens: 87
---
For nonnegative integers $n$, $f(0)=0$, $f(1)=0$, and $f(n+2)=f(n)−1$. Calculate $f(18)$?
<|tool|>python
print({0: 0, 1: 0}[18 % 2] + 18 // 2 * -1)
<|/tool|>
<|A|>−9<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_parity_step_7_7
seed: 24
source: sampler
tool: python
kind: value
tokens: 102
---
On the nonnegative integers, $f(0)=−11$, $f(1)=−9$, and $f(n+2)=f(n)+9$. Locate the value of $f(1,000)$?
<|tool|>python
print({0: -11, 1: -9}[1000 % 2] + 1000 // 2 * 9)
<|/tool|>
<|A|>4,489<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_parity_step_7_7
seed: 27
source: sampler
tool: python
kind: value
tokens: 83
---
When $f(0)=1$, $f(1)=3$, and $f(n+2)=f(n)+1$ for nonnegative integers $n$, calculate $f(11)$?
<|tool|>python
print({0: 1, 1: 3}[11 % 2] + 11 // 2)
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_parity_step_7_7
seed: 41
source: sampler
tool: python
kind: value
tokens: 128
---
A function $f$ on the nonnegative integers has $f(0)=100$, $f(1)=−9$, and $f(n+2)=f(n)+2$. Figure out the value of $f(999)$?
<|tool|>python
v, n = ({0: 100, 1: -9}[999 % 2], 999 % 2)
while n < 999:
    v = v + 2
    n += 2
print(v)
<|/tool|>
<|A|>989<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_parity_step_7_7
seed: 63
source: sampler
tool: python
kind: value
tokens: 137
---
Determine $f(1,000)$ for the function $f$ on $ℤ_{≥0}$ with $f(0)=10$, $f(1)=20$, and $f(n+2)=f(n)−6$?
<|tool|>python
v, n = ({0: 10, 1: 20}[1000 % 2], 1000 % 2)
while n < 1000:
    v = v - 6
    n += 2
print(v)
<|/tool|>
<|A|>−2,990<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_parity_step_7_7
seed: 65
source: sampler
tool: python
kind: value
tokens: 121
---
Let $f$ on $ℤ_{≥0}$ satisfy $f(0)=0$, $f(1)=−1$, and $f(n+2)=f(n)−6$. Calculate $f(99)$?
<|tool|>python
v, n = ({0: 0, 1: -1}[99 % 2], 99 % 2)
while n < 99:
    v = v - 6
    n += 2
print(v)
<|/tool|>
<|A|>−295<|/A|><|endoftext|>
```

```lane
stage: 7.7
lane: functional_equation_7_7
tool: python
declare: functions=f
degenerate: search('\\$f\\(1\\)\\$', q) or (search('\\+0xy\\$', q) and search('f\\(1\\)=0\\$', q))
op: search('^Let \\$f\\$ on', q) => additive_recurrence(m3, m4, m5, m6)
op: search('^[^$]*\\$f\\([0-9,]+\\)\\$', q) => additive_recurrence(m4, m5, m6, m1)
op: search('function \\$f\\$ on the nonnegative integers has', q) => additive_recurrence(m2, m3, m4, m5)
op: search('^For nonnegative integers', q) => additive_recurrence(m2, m3, m4, m5)
op: search('\\$ for nonnegative integers \\$', q) => additive_recurrence(m1, m2, m3, m5)
op: additive_recurrence(m1, m2, m3, m4)
```

```record
stage: 7.7
lane: functional_equation_7_7
seed: 2
source: sampler
tool: python
kind: value
tokens: 107
---
Given that $f(0)=0$, $f(x+y)=f(x)+f(y)+0xy$, and $f(1)=−13$ for nonnegative integers $x,y$, find $f(31)$?
<|tool|>python
v, x = (0, 0)
while x < 31:
    v += -13 + 0 * x
    x += 1
print(v)
<|/tool|>
<|A|>−403<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_7_7
seed: 14
source: sampler
tool: python
kind: value
tokens: 121
---
On the nonnegative integers, $f(0)=0$, $f(x+y)=f(x)+f(y)+99xy$, and $f(1)=1,000$. Determine the value of $f(100)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.summation(1000 + 99 * x, (x, 0, 100 - 1)))
<|/tool|>
<|A|>590,050<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_7_7
seed: 19
source: sampler
tool: python
kind: value
tokens: 111
---
For nonnegative integers $x,y$, $f(0)=0$, $f(x+y)=f(x)+f(y)−99xy$, and $f(1)=15$. Calculate $f(99)$?
<|tool|>python
v, x = (0, 0)
while x < 99:
    v += 15 - 99 * x
    x += 1
print(v)
<|/tool|>
<|A|>−478,764<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_7_7
seed: 32
source: sampler
tool: python
kind: value
tokens: 119
---
Let $f$ on $ℤ_{≥0}$ satisfy $f(0)=0$, $f(x+y)=f(x)+f(y)−1,000xy$, and $f(1)=10$. Figure out $f(9)$?
<|tool|>python
v, x = (0, 0)
while x < 9:
    v += 10 - 1000 * x
    x += 1
print(v)
<|/tool|>
<|A|>−35,910<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_7_7
seed: 67
source: sampler
tool: python
kind: value
tokens: 113
---
Calculate $f(2)$ for the function $f$ on $ℤ_{≥0}$ with $f(0)=0$, $f(x+y)=f(x)+f(y)−9xy$, and $f(1)=−1$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.summation(-1 - 9 * x, (x, 0, 2 - 1)))
<|/tool|>
<|A|>−11<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_7_7
seed: 222
source: sampler
tool: python
kind: value
tokens: 123
---
A function $f$ on the nonnegative integers has $f(0)=0$, $f(x+y)=f(x)+f(y)−100xy$, and $f(1)=12$. Derive the value of $f(34)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.summation(12 - 100 * x, (x, 0, 34 - 1)))
<|/tool|>
<|A|>−55,692<|/A|><|endoftext|>
```

```record
stage: 7.7
lane: functional_equation_7_7
seed: 266
source: sampler
tool: python
kind: value
tokens: 124
---
A function $f$ on the nonnegative integers has $f(0)=0$, $f(x+y)=f(x)+f(y)−100xy$, and $f(1)=−99$. Locate the value of $f(99)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.summation(-99 - 100 * x, (x, 0, 99 - 1)))
<|/tool|>
<|A|>−494,901<|/A|><|endoftext|>
```

## 6. Contract check

The question fixes the method (the substage names it) and the op line fixes the
program shape from the question's spans; the draw key picks one of the op's
emitters, as in every op lane (DESIGN-GUIDE §2). The answer is computed: no
admitted lane has a modal answer share above 8% over seeds 1-400 (7.3
`symmetric_expression_7_3`, 30/400), and the copyable lanes are `none`
(7.2 domain_cancel, 7.5 upper, 7.6).

## 7. Phrase classes

The production bank of STYLE §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 7.1 square_reject: state the domain ("over the reals") in every template; without it the complex roots the DSL rejects are roots of the question. | 21/94 square_reject draws have no "real"; seed 11 `Find every solution of $(x²)² − 85(x²) − 1,500 = 0$?` → `x = −10, 10` (±√15 i are roots too) | does not block |
| B-2 | 7.2 domain_cancel: draw a cancelled factor whose root is not the answer, and write the domain step in the answer; today the surviving root is a question number. | nums_subset 94/94, strip 57/94, 35 distinct answers in 94 draws | blocks |
| B-3 | 7.4 inverse_roots: do not write a zero shift `1/(α + 0)`. | 9/400 draws of 7.4, seed 10 `$1/(α + 0)$ and $1/(β + 0)$` | does not block |
| B-4 | 7.5 upper: do not write the maximum in the question (`k − (x − h)²` states k). | nums_subset 83/100 | blocks |
| B-5 | 7.5 fixed_sum_product: never draw the sum 0. | 18/94 draws, seed 11 `x + y = 0` → `max = 0 at x = y = 0` | does not block |
| B-6 | 7.6: give the case split a typed form a comparator can read (a `cases` comparator type, the W-B7 needs item `ignored/spec03/w-b7/needs/cases-comparator.md`), write `x = 7m` not `x = 7(m)`, `x = 0` not `x = 0(m + 100)`, `99/m` not `0 + 99/(m)`; draw a coefficient that is not a question number. | denominator lane `x = 7(m)` 100/100; quadratic_drop `0 + 99/(m)` 16/94; nums_subset 83-97% per lane | blocks |
| B-7 | 7.7: do not ask for a given value (parity lane f(0), f(1); FE lane f(1)) and do not draw a zero step: `+0` in the parity lane, `0n+0` in the difference lane, `+0xy` with f(1) = 0 in the FE lane (each answers the given f(0)). | parity 21/79 (f(0) 4, f(1) 10, `+0` 11; a draw can have two), FE f(1) 7/89, FE `+0xy` and f(1) = 0 2/89 (seeds 201, 396), difference `0n+0` 3/81 (seeds 8, 87, 355) | does not block |
| B-8 | 7.7: do not write a zero coefficient (`0n−17`, `+0xy`, `+0`). | 54/400 draws of 7.7, seed 1 `f(n+1)-f(n)=0n−17`, seed 2 `f(x+y)=f(x)+f(y)+0xy` | does not block |
| B-9 | 7.7 geometric step: do not draw a fixed point (d = a(1 − c)), where f is constant and the answer is the given f(0). | 5/79 draws, seed 30 `f(0)=100` and `f(n+1)=2f(n)−100` → 100; kept as records (the step still has to be computed) | does not block |

## 9. Conventions

- A record answer `min = v at x = p` is read as the pair `(v, p)` and the
  program prints the pair; the point is a scalar, never a set, so a thousands
  separator in `−1,000` cannot split a list slot (comparator `read:` rule).
- A recurrence loop counts the index with `while n < N:` and updates the value
  and the counter on two lines; the closed form uses `sympy.summation` over
  `(n, 0, N − 1)`.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- The lint and admission results are in the W-B7 report (`ignored/spec03/w-b7/`); this file records the statuses.
- The 7.6 `none` rows wait on a `cases` comparator type; no record of a case split was written.
