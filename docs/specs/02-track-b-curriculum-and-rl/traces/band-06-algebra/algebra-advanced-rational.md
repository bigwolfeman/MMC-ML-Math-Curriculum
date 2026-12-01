# Trace family: algebra.advanced rational expressions and equations (band 6)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L6A). `lint_records.py --jobs 2` over the seven L6A band-6 files and quadratic.md: SUMMARY PASS (v2 rules), 126 admissible records pass, 49 beside exemplars pass, 0 violations (2026-09-27).

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6A (bands 2-6 wave, band 6 part A). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

This family answers with **a rational expression** (6.7.x) or **one integer root** (6.8.x). The 6.7 program is `sympy.cancel` on the question's expression; the 6.8 program is `sympy.solve` on the equation. Six lanes are `beside`: their answer can be written from the question with no arithmetic, or the instance is fixed.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 6.7.1 | Rational expression simplify | `alg_rational_simplify` (algebra/algebra_advanced.py:207) | cancel one common factor; gcf, difference-of-squares and trinomial lanes |
| 6.7.2 | Rational multiply and divide | `alg_rational_muldiv` (algebra/algebra_advanced.py:335) | two linear-over-linear fractions, × or ÷ |
| 6.7.3 | Rational add and subtract, same denominator | `alg_rational_addsub_same` (algebra/algebra_advanced.py:419) | two fractions over one linear denominator |
| 6.7.4 | Rational add and subtract, different denominators | `alg_rational_addsub_diff` (algebra/algebra_advanced.py:527) | two constant-over-linear fractions, product denominator |
| 6.8.1 | Radical equation | `alg_radical_eq` (algebra/algebra_advanced.py:653) | `√(ax + b) = c` or `√x + a = b` |
| 6.8.2 | Rational equation, one fraction | `alg_rational_eq_simple` (algebra/algebra_advanced.py:762) | `a/x = b` or `a/(x + c) = b` |
| 6.8.3 | Rational equation with a constant term | `alg_rational_eq_complex` (algebra/algebra_advanced.py:868) | `a/x + c = d` |

`algebra/algebra_advanced.py` registers 25 band-6 substages. They are split over five family files by the shape of the tool program: [algebra-advanced-polynomials.md](algebra-advanced-polynomials.md) (6.1.4, 6.1.5, 6.4.1-6.4.3), [algebra-advanced-rational.md](algebra-advanced-rational.md) (6.7.1-6.8.3), [algebra-advanced-exponents-logs.md](algebra-advanced-exponents-logs.md) (6.9.1-6.10.3), [algebra-advanced-radicals.md](algebra-advanced-radicals.md) (6.11.1-6.11.4) and [algebra-advanced-inequalities.md](algebra-advanced-inequalities.md) (6.12.1-6.12.3). Each coverage block lists its `stages:`.

Training draws every generator a substage registers, and since 2026-09-28 so does the tool path (STYLE.md §6.5; until then it drew only the first name). The substages of this file (6.7.1-6.8.3) register one generator each (`GeneratorRegistry.for_stage`, checked 2026-09-28 by W2B), so the coverage rows below are every lane the tool path draws. The diversity generators of `algebra_advanced.py`'s other substages (6.9-6.12, from `exponents.py`, `logarithms.py`, `roots.py`, `inequalities.py`, `absolute_value.py` and `exp_equation_diversity_*`) belong to those substages' family files.

Coverage (every lane over seeds 1-400; each substage has one generator):

```coverage
module: algebra/algebra_advanced.py
stages: 6.7.1 6.7.2 6.7.3 6.7.4 6.8.1 6.8.2 6.8.3
stage | lane | tool | status | note
6.7.1 | negative_diff_squares_cancel | python | beside | §8 B-2: the answer is the denominator with its sign flipped in every draw
6.7.1 | diff_squares_cancel | python | beside | §8 B-2: the answer is the denominator with its sign flipped in every draw
6.7.1 | trinomial_cancel | python | record | degenerate: numerator `x^2 − c` with no middle term, the answer is the denominator re-signed, 5/73 draws of seeds 1-400 (8/139 of 401-1200) (§8 B-3)
6.7.1 | gcf_cancel | python | beside | §8 B-1: the answer is the first number of the question in every draw
6.7.1 | boundary_gcf_cancel | python | beside | §8 B-1: the answer is the first number of the question in every draw
6.7.1 | mixed_trinomial_cancel | python | record |
6.7.2 | rational_muldiv | python | record |
6.7.3 | same_den_subtract | python | record | degenerate: a fraction minus itself, 0/70 draws of seeds 1-400, fires on held-out seed 1150 (§8 B-4)
6.7.3 | same_den_add | python | record |
6.7.3 | same_den_boundary_coefficients | python | record |
6.7.3 | same_den_zero_numerator | python | beside | §8 B-4: every draw subtracts a fraction from itself, the answer is 0 over the copied denominator
6.7.3 | same_den_negative_constant | python | record |
6.7.3 | same_den_unit_coefficients | python | record | the question writes the coefficient 1 as `1x` (§8 B-8)
6.7.4 | rational_addsub_diff | python | record |
6.8.1 | sqrt_linear_zero_solution | python | record | 1 distinct answer in 70 draws; not constant over its template group (the other sqrt_linear lanes), and the question needs 11² = 121 (§8 B-10)
6.8.1 | sqrt_linear_positive_solution | python | record |
6.8.1 | sqrt_isolated_unit | python | beside | §8 B-5: the fixed instance `\sqrt{x} + 0 = 1`, 1 distinct answer in 73 draws
6.8.1 | sqrt_linear_boundary_solution | python | record |
6.8.1 | sqrt_isolated_square | python | record |
6.8.1 | sqrt_isolated_boundary | python | record |
6.8.2 | rational_eq_a_over_x_negative | python | record |
6.8.2 | rational_eq_a_over_x_positive | python | record |
6.8.2 | rational_eq_shift_negative | python | record | degenerate: numerator 0, no solution, the DSL answer is the pole (wrong), 2/73 draws of seeds 1-400 (2/139 of 401-1200) (§8 B-7)
6.8.2 | rational_eq_a_over_x_boundary | python | record | degenerate: `\frac{a}{x} = 1`, the answer is a, 11/65 draws of seeds 1-400 (33/128 of 401-1200) (§8 B-6)
6.8.2 | rational_eq_shift_positive | python | record | degenerate: numerator 0, no solution, the DSL answer is the pole (wrong), 0/66 draws of seeds 1-400, fires on held-out seed 861 (§8 B-7)
6.8.2 | rational_eq_shift_boundary | python | record | degenerate: numerator 0, no solution, the DSL answer is the pole (wrong), 1/47 draws of seeds 1-400 (14/130 of 401-1200) (§8 B-7)
6.8.3 | rational_eq_complex | python | record | 24 distinct answers in 400 draws (§8 B-10); `+ 0` terms in 30 questions (§8 B-9)
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 6.8.2 --seeds 1`:

```text
===== seed 1  tokens 79  answer '−3'
Determine the value satisfying $\frac{−33}{x} = 11$.
<|S|>
<|0|> $\frac{−33}{x} = 11$
<|1|> $−33 = 11x$
<|2|> $x = −33 ÷ 11$
<|3|> $x = −3$
<|/S|>
<|A|>
−3
<|/A|>
```

## 4. Instance and IR

```text
facts:     numerator and denominator coefficients (int)
relations: r0 := the rational expression, or the equation L = R
query:     r0 in lowest terms (6.7.x); the root x (6.8.x)
answer_type: expr (6.7.x), int (6.8.x)
```

Comparator types `expr` and `int`. 6.7.2-6.7.4 answers are LaTeX `\frac{…}{…}`; a `read:` line turns them into a quotient. The generators hold the factors (`a`, `b`, `c`, `x`) at algebra_advanced.py:242-330, 448-500, 684-730, 790-820.

**Sweep.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l6a/gen.py`, not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its predicates to every draw of seeds 1-1200, filled every kept draw with `lane_spec.fill_python`, emitted it with `tool_records.emit.emit`, ran the body, and compared the output with the guess through `tool_records.comparator`. Result: 10 lane blocks over 21 record lanes, 7184 draws, 78 dropped by a predicate, 7106 filled, emitted, run and compared, 0 mismatches, 0 fill errors. 6 beside blocks were each checked the same way on its one corrected question.

## 5. Tool records

6.7.x: `print(sympy.cancel(E))`, E the question's expression. 6.8.x: `print(sympy.solve(sympy.Eq(L, R), x)[0])`; every 6.8 draw has exactly one root, so `[0]` is the root.

### Substage 6.7.1

Largest admitted record of seeds 1-400: seed 282, 95 tokens.

Records: seeds 5, 19, 196 and 282 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 282: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 115; dropped by a predicate: 5.

```lane
stage: 6.7.1
lane: mixed_trinomial_cancel trinomial_cancel
tool: python
type: expr
degenerate: search(r'\\frac\{x\^2 [−-] [\d,]+\}', q)
declare: functions=none divisor_product=yes
op: cancel(m1)
```

```record
stage: 6.7.1
lane: trinomial_cancel
seed: 5
source: sampler
tool: python
kind: value
tokens: 82
---
Remove the removable factor from $\frac{x^2 + 9x + 18}{x + 3}$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((x ** 2 + 9 * x + 18) / (x + 3)))
<|/tool|>
<|A|>x + 6<|/A|><|endoftext|>
```

```record
stage: 6.7.1
lane: mixed_trinomial_cancel
seed: 19
source: sampler
tool: python
kind: value
tokens: 88
---
Write $\frac{x^2 + 89x − 990}{x − 10}$ in lowest terms.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((x ** 2 + 89 * x - 990) / (x - 10)))
<|/tool|>
<|A|>x + 99<|/A|><|endoftext|>
```

```record
stage: 6.7.1
lane: mixed_trinomial_cancel
seed: 196
source: sampler
tool: python
kind: value
tokens: 93
---
Cancel the common factor and simplify $\frac{x^2 + 109x + 990}{x + 10}$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((x ** 2 + 109 * x + 990) / (x + 10)))
<|/tool|>
<|A|>x + 99<|/A|><|endoftext|>
```

```record
stage: 6.7.1
lane: mixed_trinomial_cancel
seed: 282
source: sampler
tool: python
kind: value
tokens: 95
---
Remove the removable factor from $\frac{x^2 − 110x + 1,000}{x − 10}$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((x ** 2 - 110 * x + 1000) / (x - 10)))
<|/tool|>
<|A|>x − 100<|/A|><|endoftext|>
```

`negative_diff_squares_cancel` is `beside` (§8 B-2). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.7.1
lane: negative_diff_squares_cancel
tool: python
type: expr
declare: functions=none divisor_product=yes
op: cancel(m1)
```

```record
stage: 6.7.1
lane: negative_diff_squares_cancel
seed: 1
source: beside
tool: python
kind: value
note: §8 B-2: the origin draw answers x + 10 for x^2 − 100 over x − 10; the sibling denominator 2x − 20 makes the answer (x + 10)/2
tokens: 83
---
Express more simply $\frac{x^2 − 100}{2x − 20}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((x ** 2 - 100) / (2 * x - 20)))
<|/tool|>
<|A|>(x + 10)/2<|/A|><|endoftext|>
```

`diff_squares_cancel` is `beside` (§8 B-2). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.7.1
lane: diff_squares_cancel
tool: python
type: expr
declare: functions=none divisor_product=yes
op: cancel(m1)
```

```record
stage: 6.7.1
lane: diff_squares_cancel
seed: 2
source: beside
tool: python
kind: value
note: §8 B-2: the origin draw answers x − 1 for x^2 − 1 over x + 1, the denominator re-signed; the sibling denominator x^2 + x leaves (x − 1)/x
tokens: 76
---
Reduce to simplest form $\frac{x^2 − 1}{x^2 + x}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((x ** 2 - 1) / (x ** 2 + x)))
<|/tool|>
<|A|>(x − 1)/x<|/A|><|endoftext|>
```

`gcf_cancel` is `beside` (§8 B-1). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.7.1
lane: gcf_cancel
tool: python
type: expr
declare: functions=none divisor_product=yes
op: cancel(m1)
```

```record
stage: 6.7.1
lane: gcf_cancel
seed: 7
source: beside
tool: python
kind: value
note: §8 B-1: the origin draw answers 4 for 4x + 28 over x + 7, the first number of the question; the sibling denominator has its own factor 6, so the answer 2/3 needs a gcd
tokens: 74
---
Write in lowest terms $\frac{4x + 28}{6x + 42}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((4 * x + 28) / (6 * x + 42)))
<|/tool|>
<|A|>2/3<|/A|><|endoftext|>
```

`boundary_gcf_cancel` is `beside` (§8 B-1). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.7.1
lane: boundary_gcf_cancel
tool: python
type: expr
declare: functions=none divisor_product=yes
op: cancel(m1)
```

```record
stage: 6.7.1
lane: boundary_gcf_cancel
seed: 9
source: beside
tool: python
kind: value
note: §8 B-1: the origin draw answers 100 for 100x + 100 over x + 1; the sibling denominator 10x + 10 makes the answer the quotient 10
tokens: 81
---
Reduce the rational expression $\frac{100x + 100}{10x + 10}$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((100 * x + 100) / (10 * x + 10)))
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

### Substage 6.7.2

Largest admitted record of seeds 1-400: seed 4, 99 tokens.

Records: seeds 1, 4 and 160 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 4: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.7.2
lane: rational_muldiv
tool: python
type: expr
read: \frac{$0}{$1} => $0 / $1
op: evaluate(m1)
```

```record
stage: 6.7.2
lane: rational_muldiv
seed: 1
source: sampler
tool: python
kind: value
tokens: 96
---
Work out $\frac{x + 2}{x + 5} ÷ \frac{x + 8}{x + 5}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((x + 2) / (x + 5) / ((x + 8) / (x + 5)))
<|/tool|>
<|A|>\frac{x + 2}{x + 8}<|/A|><|endoftext|>
```

```record
stage: 6.7.2
lane: rational_muldiv
seed: 160
source: sampler
tool: python
kind: value
tokens: 98
---
Find the value of $\frac{x + 6}{x + 7} ÷ \frac{x + 3}{x + 7}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((x + 6) / (x + 7) / ((x + 3) / (x + 7)))
<|/tool|>
<|A|>\frac{x + 6}{x + 3}<|/A|><|endoftext|>
```

```record
stage: 6.7.2
lane: rational_muldiv
seed: 4
source: sampler
tool: python
kind: value
tokens: 99
---
What is the value of $\frac{x − 2}{x − 7} ÷ \frac{x + 8}{x − 7}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((x - 2) / (x - 7) / ((x + 8) / (x - 7)))
<|/tool|>
<|A|>\frac{x − 2}{x + 8}<|/A|><|endoftext|>
```

### Substage 6.7.3

Largest admitted record of seeds 1-400: seed 4, 111 tokens.

Records: seeds 1, 4 and 377 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 4: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 68; dropped by a predicate: 0.

```lane
stage: 6.7.3
lane: same_den_subtract
tool: python
type: expr
read: \frac{$0}{$1} => $0 / $1
degenerate: search(r'(\\frac\{[^}]*\}\{[^}]*\}) − \1', q)
form-reject: D-38 same_den_subtract=85,337
declare: functions=none divisor_product=yes
op: cancel(m1)
```

```record
stage: 6.7.3
lane: same_den_subtract
seed: 1
source: sampler
tool: python
kind: value
tokens: 103
---
Work out $\frac{4x + 5}{x − 2} − \frac{4x + 3}{x − 2}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((4 * x + 5) / (x - 2) - (4 * x + 3) / (x - 2)))
<|/tool|>
<|A|>\frac{2}{x − 2}<|/A|><|endoftext|>
```

```record
stage: 6.7.3
lane: same_den_subtract
seed: 377
source: sampler
tool: python
kind: value
tokens: 110
---
Compute the value of $\frac{2x − 7}{x + 2} − \frac{1x + 6}{x + 2}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((2 * x - 7) / (x + 2) - (1 * x + 6) / (x + 2)))
<|/tool|>
<|A|>\frac{1x − 13}{x + 2}<|/A|><|endoftext|>
```

```record
stage: 6.7.3
lane: same_den_subtract
seed: 4
source: sampler
tool: python
kind: value
tokens: 111
---
What is the value of $\frac{4x + 6}{x − 5} − \frac{2x − 7}{x − 5}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((4 * x + 6) / (x - 5) - (2 * x - 7) / (x - 5)))
<|/tool|>
<|A|>\frac{2x + 13}{x − 5}<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 129, 134 tokens.

Records: seeds 2, 5, 9, 19, 129 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 263; dropped by a predicate: 0.

```lane
stage: 6.7.3
lane: same_den_add same_den_boundary_coefficients same_den_negative_constant same_den_unit_coefficients
tool: python
type: expr
read: \frac{$0}{$1} => $0 / $1
form-reject: D-38 same_den_add=266 same_den_unit_coefficients=69
declare: functions=none divisor_product=yes
op: search(r'(\\frac\{[^}]*\}\{[^}]*\}) \+ \1', q) => evaluate(m1)
op: cancel(m1)
```

```record
stage: 6.7.3
lane: same_den_add
seed: 2
source: sampler
tool: python
kind: value
tokens: 100
---
Evaluate $\frac{2x}{x − 2} + \frac{3x − 3}{x − 2}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel(2 * x / (x - 2) + (3 * x - 3) / (x - 2)))
<|/tool|>
<|A|>\frac{5x − 3}{x − 2}<|/A|><|endoftext|>
```

```record
stage: 6.7.3
lane: same_den_boundary_coefficients
seed: 5
source: sampler
tool: python
kind: value
tokens: 120
---
What is $\frac{99x + 99}{x + 1} + \frac{100x − 10}{x + 1}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((99 * x + 99) / (x + 1) + (100 * x - 10) / (x + 1)))
<|/tool|>
<|A|>\frac{199x + 89}{x + 1}<|/A|><|endoftext|>
```

```record
stage: 6.7.3
lane: same_den_negative_constant
seed: 9
source: sampler
tool: python
kind: value
tokens: 108
---
Figure out $\frac{2x − 1}{x − 6} + \frac{3x − 9}{x − 6}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((2 * x - 1) / (x - 6) + (3 * x - 9) / (x - 6)))
<|/tool|>
<|A|>\frac{5x − 10}{x − 6}<|/A|><|endoftext|>
```

```record
stage: 6.7.3
lane: same_den_unit_coefficients
seed: 19
source: sampler
tool: python
kind: value
tokens: 106
---
Determine the value of $\frac{1x + 1}{x + 1} + \frac{1x − 1}{x + 1}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((1 * x + 1) / (x + 1) + (1 * x - 1) / (x + 1)))
<|/tool|>
<|A|>\frac{2x}{x + 1}<|/A|><|endoftext|>
```

```record
stage: 6.7.3
lane: same_den_boundary_coefficients
seed: 129
source: sampler
tool: python
kind: value
tokens: 134
---
Find the value of $\frac{10x − 100}{x + 100} + \frac{100x + 10}{x + 100}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((10 * x - 100) / (x + 100) + (100 * x + 10) / (x + 100)))
<|/tool|>
<|A|>\frac{110x − 90}{x + 100}<|/A|><|endoftext|>
```

`same_den_zero_numerator` is `beside` (§8 B-4). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.7.3
lane: same_den_zero_numerator
tool: python
type: expr
op: search(r'\\frac\{0\}', q) => evaluate(m1)
op: cancel(m1)
```

```record
stage: 6.7.3
lane: same_den_zero_numerator
seed: 7
source: beside
tool: python
kind: value
note: §8 B-4: the origin draw subtracts (1x − 10)/(x + 3) from itself; the sibling second numerator x − 12 differs, so the answer 2/(x + 3) needs the subtraction
tokens: 97
---
Compute $\frac{x − 10}{x + 3} − \frac{x − 12}{x + 3}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel((x - 10) / (x + 3) - (x - 12) / (x + 3)))
<|/tool|>
<|A|>2/(x + 3)<|/A|><|endoftext|>
```

### Substage 6.7.4

Largest admitted record of seeds 1-400: seed 142, 103 tokens.

Records: seeds 1, 19 and 142 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 142: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.7.4
lane: rational_addsub_diff
tool: python
type: expr
read: \frac{$0}{$1} => $0 / $1
declare: functions=none divisor_product=yes
op: cancel(m1)
```

```record
stage: 6.7.4
lane: rational_addsub_diff
seed: 1
source: sampler
tool: python
kind: value
tokens: 90
---
Work out $\frac{8}{x − 7} − \frac{8}{x + 1}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel(8 / (x - 7) - 8 / (x + 1)))
<|/tool|>
<|A|>\frac{64}{x^2 − 6x − 7}<|/A|><|endoftext|>
```

```record
stage: 6.7.4
lane: rational_addsub_diff
seed: 19
source: sampler
tool: python
kind: value
tokens: 102
---
Determine the value of $\frac{−6}{x − 7} + \frac{−9}{x − 5}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel(-6 / (x - 7) + -9 / (x - 5)))
<|/tool|>
<|A|>\frac{−15x + 93}{x^2 − 12x + 35}<|/A|><|endoftext|>
```

```record
stage: 6.7.4
lane: rational_addsub_diff
seed: 142
source: sampler
tool: python
kind: value
tokens: 103
---
What is the value of $\frac{−6}{x − 6} + \frac{−5}{x − 4}$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.cancel(-6 / (x - 6) + -5 / (x - 4)))
<|/tool|>
<|A|>\frac{−11x + 54}{x^2 − 10x + 24}<|/A|><|endoftext|>
```

### Substage 6.8.1

Largest admitted record of seeds 1-400: seed 80, 90 tokens.

Records: seeds 1, 2, 7, 80 and 173 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 80: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 214; dropped by a predicate: 0.

```lane
stage: 6.8.1
lane: sqrt_linear_boundary_solution sqrt_linear_positive_solution sqrt_linear_zero_solution
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 6.8.1
lane: sqrt_linear_zero_solution
seed: 1
source: sampler
tool: python
kind: value
tokens: 76
---
Determine the value satisfying $\sqrt{x + 121} = 11$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.sqrt(x + 121) - 11, x)[0])
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 6.8.1
lane: sqrt_linear_positive_solution
seed: 2
source: sampler
tool: python
kind: value
tokens: 73
---
Find the solution to $\sqrt{x − 38} = 3$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.sqrt(x - 38) - 3, x)[0])
<|/tool|>
<|A|>47<|/A|><|endoftext|>
```

```record
stage: 6.8.1
lane: sqrt_linear_boundary_solution
seed: 7
source: sampler
tool: python
kind: value
tokens: 73
---
Solve $\sqrt{2x + 79} = 9$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.sqrt(2 * x + 79) - 9, x)[0])
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 6.8.1
lane: sqrt_linear_boundary_solution
seed: 173
source: sampler
tool: python
kind: value
tokens: 86
---
Determine the value satisfying $\sqrt{10x + 8,801} = 99$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.sqrt(10 * x + 8801) - 99, x)[0])
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 6.8.1
lane: sqrt_linear_boundary_solution
seed: 80
source: sampler
tool: python
kind: value
tokens: 90
---
Determine the value satisfying $\sqrt{10x + 8,811} = 99$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.sqrt(10 * x + 8811), 99), x)[0])
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 27, 87 tokens.

Records: seeds 9, 19, 27 and 376 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 27: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 113; dropped by a predicate: 0.

```lane
stage: 6.8.1
lane: sqrt_isolated_boundary sqrt_isolated_square
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 6.8.1
lane: sqrt_isolated_square
seed: 9
source: sampler
tool: python
kind: value
tokens: 79
---
Find the solution to $\sqrt{x} + 6 = 11$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.sqrt(x) + 6, 11), x)[0])
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 6.8.1
lane: sqrt_isolated_boundary
seed: 19
source: sampler
tool: python
kind: value
tokens: 79
---
Find the solution to $\sqrt{x} + 9 = 109$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.sqrt(x) + 9 - 109, x)[0])
<|/tool|>
<|A|>10,000<|/A|><|endoftext|>
```

```record
stage: 6.8.1
lane: sqrt_isolated_boundary
seed: 376
source: sampler
tool: python
kind: value
tokens: 80
---
Convert and solve $\sqrt{x} + 99 = 199$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.sqrt(x) + 99 - 199, x)[0])
<|/tool|>
<|A|>10,000<|/A|><|endoftext|>
```

```record
stage: 6.8.1
lane: sqrt_isolated_boundary
seed: 27
source: sampler
tool: python
kind: value
tokens: 87
---
Determine the value satisfying $\sqrt{x} + 10 = 199$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.sqrt(x) + 10, 199), x)[0])
<|/tool|>
<|A|>35,721<|/A|><|endoftext|>
```

`sqrt_isolated_unit` is `beside` (§8 B-5). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.8.1
lane: sqrt_isolated_unit
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 6.8.1
lane: sqrt_isolated_unit
seed: 5
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw is the fixed instance √x + 0 = 1; the sibling draws the constants, here 3 and 8
tokens: 77
---
Determine the value satisfying $\sqrt{x} + 3 = 8$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(sympy.sqrt(x) + 3, 8), x)[0])
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

### Substage 6.8.2

Largest admitted record of seeds 1-400: seed 71, 83 tokens.

Records: seeds 1, 2, 7, 71 and 249 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 249: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 203; dropped by a predicate: 11.

```lane
stage: 6.8.2
lane: rational_eq_a_over_x_boundary rational_eq_a_over_x_negative rational_eq_a_over_x_positive
tool: python
type: int
degenerate: search(r'\\frac\{[−-]?[\d,]+\}\{x\} = 1\$', q)
op: solve_for(m1, v1)
```

```record
stage: 6.8.2
lane: rational_eq_a_over_x_negative
seed: 1
source: sampler
tool: python
kind: value
tokens: 68
---
Determine the value satisfying $\frac{−33}{x} = 11$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(-33 / x - 11, x)[0])
<|/tool|>
<|A|>−3<|/A|><|endoftext|>
```

```record
stage: 6.8.2
lane: rational_eq_a_over_x_positive
seed: 2
source: sampler
tool: python
kind: value
tokens: 62
---
Find the solution to $\frac{9}{x} = 3$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(9 / x - 3, x)[0])
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 6.8.2
lane: rational_eq_a_over_x_boundary
seed: 7
source: sampler
tool: python
kind: value
tokens: 65
---
Solve $\frac{891}{x} = 9$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(891 / x - 9, x)[0])
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 6.8.2
lane: rational_eq_a_over_x_boundary
seed: 71
source: sampler
tool: python
kind: value
tokens: 83
---
Determine the value satisfying $\frac{10,000}{x} = 100$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(10000 / x, 100), x)[0])
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 6.8.2
lane: rational_eq_a_over_x_boundary
seed: 249
source: sampler
tool: python
kind: value
tokens: 78
---
Convert and solve $\frac{−10,000}{x} = 100$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(-10000 / x - 100, x)[0])
<|/tool|>
<|A|>−100<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 116, 92 tokens.

Records: seeds 5, 9, 19, 116 and 151 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 116: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 183; dropped by a predicate: 3.

```lane
stage: 6.8.2
lane: rational_eq_shift_boundary rational_eq_shift_negative rational_eq_shift_positive
tool: python
type: int
degenerate: search(r'\\frac\{0\}', q)
op: solve_for(m1, v1)
```

```record
stage: 6.8.2
lane: rational_eq_shift_negative
seed: 5
source: sampler
tool: python
kind: value
tokens: 73
---
Solve $\frac{−66}{x + 6} = 6$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(-66 / (x + 6) - 6, x)[0])
<|/tool|>
<|A|>−17<|/A|><|endoftext|>
```

```record
stage: 6.8.2
lane: rational_eq_shift_positive
seed: 9
source: sampler
tool: python
kind: value
tokens: 77
---
Convert and solve $\frac{−28}{x − 5} = 7$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(-28 / (x - 5), 7), x)[0])
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 6.8.2
lane: rational_eq_shift_boundary
seed: 19
source: sampler
tool: python
kind: value
tokens: 73
---
Convert and solve $\frac{10}{x + 10} = 1$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(10 / (x + 10) - 1, x)[0])
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 6.8.2
lane: rational_eq_shift_boundary
seed: 151
source: sampler
tool: python
kind: value
tokens: 87
---
Determine the value satisfying $\frac{19,800}{x + 100} = 99$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(19800 / (x + 100) - 99, x)[0])
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 6.8.2
lane: rational_eq_shift_boundary
seed: 116
source: sampler
tool: python
kind: value
tokens: 92
---
Find the solution to $\frac{−2,000}{x − 100} = 10$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(-2000 / (x - 100), 10), x)[0])
<|/tool|>
<|A|>−100<|/A|><|endoftext|>
```

### Substage 6.8.3

Largest admitted record of seeds 1-400: seed 219, 89 tokens.

Records: seeds 1, 219 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.8.3
lane: rational_eq_complex
tool: python
type: int
op: solve_for(m1, v1)
```

```record
stage: 6.8.3
lane: rational_eq_complex
seed: 1
source: sampler
tool: python
kind: value
tokens: 71
---
Clear the denominator and solve: $\frac{−6}{x} + 6 = 4$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(-6 / x + 6 - 4, x)[0])
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 6.8.3
lane: rational_eq_complex
seed: 219
source: sampler
tool: python
kind: value
tokens: 89
---
Solve the rational equation $\frac{−108}{x} − 6 = −15$ with x in the denominator.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(-108 / x - 6, -15), x)[0])
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

## 6. Contract check

The question is one expression or one equation; the program is that expression in `sympy.cancel` or `sympy.solve`. The generator's lane (gcf, difference of squares, trinomial) is a hidden draw, but the program does not depend on it. No hidden choice reaches the trace.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | In the gcf lanes, give the denominator its own coefficient, so the answer is not the numerator's first number. | algebra_advanced.py:262-275 (`ans = _fmt(a)`); 65/65 and 66/66 draws | blocks |
| B-2 | In the difference-of-squares lanes, the denominator must not be a bare factor of the numerator. | algebra_advanced.py:242-255 (`ans = _linear_factor(1, -a)`); 79/79 and 70/70 draws | blocks |
| B-3 | The trinomial lanes must draw a middle term (a missing one is a difference of squares, B-2). | 5/73 trinomial_cancel draws of seeds 1-400 | does not block |
| B-4 | Never subtract a fraction from itself. | same_den_zero_numerator: 65 of 65 draws; same_den_subtract: held-out seed 1150 | blocks |
| B-5 | Draw the constants of `sqrt_isolated_unit`. | algebra_advanced.py:723-724; 1 distinct answer in 73 draws | blocks |
| B-6 | Never draw `b = 1` in `a/x = b` (the answer is a). | algebra_advanced.py:792; 11/65 a_over_x_boundary draws | does not block |
| B-7 | Never draw `x = −c` in `a/(x + c) = b`: the numerator is 0, the equation has no solution, and the DSL answers the pole. | algebra_advanced.py:810-816 (`a = b * (x + c)`); seeds 34, 196, 330 of 1-400; 17 more in 401-1200 (for example 523, 587, 861) | does not block |
| B-8 | Write answers in canonical notation: `(−8x + 32)/(x^2 − 6x − 7)`, not `\frac{-8x + 32}{…}`; no coefficient `1x`; U+2212 minus. | 6.7.2-6.7.4 `\frac` in 1200/1200 answers; ASCII `-` in 26 (6.7.3) and 124 (6.7.4) answers; `1x` in 167 6.7.3 questions | does not block |
| B-9 | Do not print a `+ 0` term in the question. | 6.8.1 73/400 (all of sqrt_isolated_unit), 6.8.3 30/400 | does not block |
| B-10 | Widen the answer range. | 6.8.3 24 distinct answers in 400 draws; 6.8.1 sqrt_linear_zero_solution 1 distinct answer in 70 draws | does not block |

## 9. Conventions

- A copy draw is one whose DSL answer can be written from the question with no arithmetic on its numbers (a move, a re-sign, or a constant). A whole lane of copy draws is `beside`; fewer than half is dropped with `degenerate:`. Rejected: keeping them, because the answer tokens carry the most loss weight and a copy teaches no computation.
- 6.8.x prints `sympy.solve(...)[0]`: each draw has one root. Rejected: printing the list, which the `int` comparator does not read.

## 10. Open questions for the maintainer

- Is the copy-draw test of §9 the right line? It drops `(…)^0`-style draws and sends whole copy lanes to `beside`. A looser line would keep 6.7.1's gcf lanes as `record`.

## 11. Not verified

- Beside records are design exemplars. No sibling generator exists, so no generator emits their bytes.
- The review-only rules of STYLE.md §10 (shortest faithful form, §9) were read by hand, not checked by a tool.
- Admission (`admission admit --bands 6-6 --tools python`, this file's stages, run with all seven L6A files and quadratic.md): seeds 1-400: admitted 2363, degenerate_instance 19, status_beside 418; held-out seeds 401-1200: admitted 4743, degenerate_instance 59, status_beside 798. No family-side reject in either run; `check_leaf.py` prints LEAF OK on both.
