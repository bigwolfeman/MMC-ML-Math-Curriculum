# Trace family: algebra.advanced polynomial operations and division (band 6)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L6A). `lint_records.py --jobs 2` over the seven L6A band-6 files and quadratic.md: SUMMARY PASS (v2 rules), 126 admissible records pass, 49 beside exemplars pass, 0 violations (2026-09-27).

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6A (bands 2-6 wave, band 6 part A). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

This family answers with **a polynomial** (or a quotient plus a remainder fraction). The tool program is one sympy call on the question's expression: `sympy.expand` for products and sums, `sympy.div` for long division. The guess is the DSL answer, read as a sympy expression and compared by `expr`.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 6.1.4 | Monomial times polynomial | `alg_mono_mult` (algebra/algebra_advanced.py:2362) | a monomial times a trinomial or binomial; lanes: negative, unit, cubic, zero term, boundary coefficients |
| 6.1.5 | Polynomial add and subtract, large coefficients | `alg_poly_ops_lg` (algebra/algebra_advanced.py:2428) | two cubics with coefficients up to 1,000; three of five lanes are fixed instances (§8 B-1) |
| 6.4.1 | Polynomial divided by a monomial | `alg_polydiv_mono` (algebra/algebra_advanced.py:2493) | exact division by `c·x` or a constant |
| 6.4.2 | Polynomial divided by a linear factor | `alg_polydiv_linear` (algebra/algebra_advanced.py:2542) | divisor `x ± r`; one lane has a remainder |
| 6.4.3 | Polynomial divided by a quadratic | `alg_polydiv_higher` (algebra/algebra_advanced.py:2600) | a quartic over a quadratic; one lane has a remainder |

`algebra/algebra_advanced.py` registers 25 band-6 substages. They are split over five family files by the shape of the tool program: [algebra-advanced-polynomials.md](algebra-advanced-polynomials.md) (6.1.4, 6.1.5, 6.4.1-6.4.3), [algebra-advanced-rational.md](algebra-advanced-rational.md) (6.7.1-6.8.3), [algebra-advanced-exponents-logs.md](algebra-advanced-exponents-logs.md) (6.9.1-6.10.3), [algebra-advanced-radicals.md](algebra-advanced-radicals.md) (6.11.1-6.11.4) and [algebra-advanced-inequalities.md](algebra-advanced-inequalities.md) (6.12.1-6.12.3). Each coverage block lists its `stages:`.

Training draws every generator a substage registers, and since 2026-09-28 so does the tool path (STYLE.md §6.5; until then it drew only the first name). The substages of this file (6.1.4, 6.1.5 and 6.4.1-6.4.3) register one generator each (`GeneratorRegistry.for_stage`, checked 2026-09-28 by W2B), so the coverage rows below are every lane the tool path draws. The diversity generators of `algebra_advanced.py`'s other substages (6.9-6.12, from `exponents.py`, `logarithms.py`, `roots.py`, `inequalities.py`, `absolute_value.py` and `exp_equation_diversity_*`) belong to those substages' family files.

Coverage (every lane over seeds 1-400; each substage has one generator):

```coverage
module: algebra/algebra_advanced.py
stages: 6.1.4 6.1.5 6.4.1 6.4.2 6.4.3
stage | lane | tool | status | note
6.1.4 | mono_mult_negative | python | record |
6.1.4 | mono_mult_unit | python | record |
6.1.4 | mono_mult_cubic | python | record |
6.1.4 | mono_mult_zero_term | python | record | 38 distinct answers in 72 draws (§8 B-4)
6.1.4 | mono_mult_boundary | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 10/79 draws (maintainer ruling W2)
6.1.5 | large_subtract | python | record |
6.1.5 | large_add | python | record |
6.1.5 | negative_lead | python | beside | §8 B-1: one fixed instance up to the letter, 3 distinct answers in 79 draws (the letters x, y, t)
6.1.5 | boundary_cancel | python | beside | §8 B-1: one fixed instance up to the letter, 3 distinct answers in 72 draws (the letters x, y, t)
6.1.5 | zero_middle | python | beside | §8 B-1: one fixed instance up to the letter, 3 distinct answers in 79 draws (the letters x, y, t)
6.4.1 | mono_div_negative | python | record |
6.4.1 | mono_div_unit | python | record | degenerate: divisor 1, the answer is the dividend, 22/109 draws of seeds 1-400 (39/201 of 401-1200) (§8 B-2)
6.4.1 | mono_div_boundary | python | record |
6.4.1 | mono_div_zero_term | python | record | 9 distinct answers in 94 draws (§8 B-4)
6.4.2 | linear_div_negative_root | python | record |
6.4.2 | linear_div_zero_root | python | record |
6.4.2 | linear_div_cubic | python | record |
6.4.2 | linear_div_boundary_root | python | record |
6.4.2 | linear_div_remainder | python | record | the DSL answer writes a negative remainder as `+ −1/(…)` (§8 B-3)
6.4.3 | higher_div_difference_squares | python | record |
6.4.3 | higher_div_square | python | record |
6.4.3 | higher_div_boundary | python | record |
6.4.3 | higher_div_remainder | python | record | the DSL answer writes a negative remainder as `+ −1/(…)` (§8 B-3)
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 6.4.2 --seeds 1`:

```text
===== seed 1  tokens 96  answer '2t − 9'
Resolve $(2t^2 − 7t − 9)/(t + 1)$.
<|S|>
<|0|> $(2t^2 − 7t − 9)/(t + 1)$
<|1|> $root = −1$
<|2|> $quotient = 2t − 9$
<|3|> $remainder = 0$
<|4|> $2t − 9$
<|/S|>
<|A|>
2t − 9
<|/A|>
```

## 4. Instance and IR

```text
facts:     the polynomial coefficients and exponents, in question order (int)
relations: r0 := product, sum, difference or quotient of the given polynomials
query:     r0 in expanded form; for division, quotient + remainder/divisor
answer_type: expr
```

Comparator type `expr` (sympy equality after `simplify` of the difference). The generators build the coefficient lists `p`, `q`, `quotient`, `dividend` (algebra_advanced.py:2444-2460, 2513-2516, 2570, 2629-2641) and print them; a sibling emits those lists as the IR facts.

**Sweep.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l6a/gen.py`, not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its predicates to every draw of seeds 1-1200, filled every kept draw with `lane_spec.fill_python`, emitted it with `tool_records.emit.emit`, ran the body, and compared the output with the guess through `tool_records.comparator`. Result: 15 lane blocks over 20 record lanes, 5286 draws, 61 dropped by a predicate, 5225 filled, emitted, run and compared, 0 mismatches, 0 fill errors. 3 beside blocks were each checked the same way on its one corrected question.

## 5. Tool records

The body is the question's expression with implicit products written `*` and powers `**`. A lane block has one program alternative per question shape (which terms are present, their signs), and `bind:` lines select the alternative by a regex over the question and bind each `@k` operator slot to the question's k-th operator glyph. Division binds the divisor to `d` first, so the program reads `q + r / d`.

### Substage 6.1.4

Largest admitted record of seeds 1-400: seed 201, 76 tokens.

Records: seeds 2, 160 and 201 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 201: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 89; dropped by a predicate: 0.

```lane
stage: 6.1.4
lane: mono_mult_unit
tool: python
type: expr
declare: functions=none divisor_product=yes
op: expand(m1)
```

```record
stage: 6.1.4
lane: mono_mult_unit
seed: 2
source: sampler
tool: python
kind: value
tokens: 74
---
Find the value of $x(9x^2 − x + 1)$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand(x * (9 * x ** 2 - x + 1)))
<|/tool|>
<|A|>9x^3 − x^2 + x<|/A|><|endoftext|>
```

```record
stage: 6.1.4
lane: mono_mult_unit
seed: 160
source: sampler
tool: python
kind: value
tokens: 74
---
Resolve $−t(9t^2 − t + 1)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.expand(-t * (9 * t ** 2 - t + 1)))
<|/tool|>
<|A|>−9t^3 + t^2 − t<|/A|><|endoftext|>
```

```record
stage: 6.1.4
lane: mono_mult_unit
seed: 201
source: sampler
tool: python
kind: value
tokens: 76
---
Find the value of $−t(9t^2 − t + 1)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.expand(-t * (9 * t ** 2 - t + 1)))
<|/tool|>
<|A|>−9t^3 + t^2 − t<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 53, 87 tokens.

Records: seeds 5, 53 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.1.4
lane: mono_mult_cubic
tool: python
type: expr
declare: functions=none divisor_product=yes
op: expand(m1)
```

```record
stage: 6.1.4
lane: mono_mult_cubic
seed: 5
source: sampler
tool: python
kind: value
tokens: 77
---
Resolve $10y^2(−y^3 + y)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.expand(10 * y ** 2 * (-y ** 3 + y)))
<|/tool|>
<|A|>−10y^5 + 10y^3<|/A|><|endoftext|>
```

```record
stage: 6.1.4
lane: mono_mult_cubic
seed: 53
source: sampler
tool: python
kind: value
tokens: 87
---
Find the value of $−2x^2(9x^3 + 10x)$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.expand(-2 * x ** 2 * (9 * x ** 3 + 10 * x)))
<|/tool|>
<|A|>−18x^5 − 20x^3<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 80, 75 tokens.

Records: seeds 7, 16 and 80 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 80: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 72; dropped by a predicate: 0.

```lane
stage: 6.1.4
lane: mono_mult_zero_term
tool: python
type: expr
declare: functions=none divisor_product=yes
op: search(r'\$[−-]?[\d,]+\(', q) => evaluate(m1)
op: expand(m1)
```

```record
stage: 6.1.4
lane: mono_mult_zero_term
seed: 7
source: sampler
tool: python
kind: value
tokens: 63
---
Find the value of $10(x^2 − 1)$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(10 * (x ** 2 - 1))
<|/tool|>
<|A|>10x^2 − 10<|/A|><|endoftext|>
```

```record
stage: 6.1.4
lane: mono_mult_zero_term
seed: 16
source: sampler
tool: python
kind: value
tokens: 73
---
Resolve $10y(9y^2 − 1)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.expand(10 * y * (9 * y ** 2 - 1)))
<|/tool|>
<|A|>90y^3 − 10y<|/A|><|endoftext|>
```

```record
stage: 6.1.4
lane: mono_mult_zero_term
seed: 80
source: sampler
tool: python
kind: value
tokens: 75
---
Find the value of $10y(9y^2 + 1)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.expand(10 * y * (9 * y ** 2 + 1)))
<|/tool|>
<|A|>90y^3 + 10y<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 133, 111 tokens.

Records: seeds 1, 9, 349 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 150; dropped by a predicate: 10. W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draw of seed 349 (`mono_mult_boundary`); the records of seed 133 (`mono_mult_boundary`) replace it.

```lane
stage: 6.1.4
lane: mono_mult_boundary mono_mult_negative
tool: python
type: expr
declare: functions=none divisor_product=yes
degenerate: any(n[0] * x >= 100000 for x in n[1:])
op: search(r'\$[−-]?[\d,]+\(', q) => evaluate(m1)
op: expand(m1)
```

```record
stage: 6.1.4
lane: mono_mult_negative
seed: 1
source: sampler
tool: python
kind: value
tokens: 87
---
Resolve $−2t(t^2 − 9t + 10)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.expand(-2 * t * (t ** 2 - 9 * t + 10)))
<|/tool|>
<|A|>−2t^3 + 18t^2 − 20t<|/A|><|endoftext|>
```

```record
stage: 6.1.4
lane: mono_mult_boundary
seed: 9
source: sampler
tool: python
kind: value
tokens: 105
---
Find the value of $99t(9t^2 − 99t + 999)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.expand(99 * t * (9 * t ** 2 - 99 * t + 999)))
<|/tool|>
<|A|>891t^3 − 9,801t^2 + 98,901t<|/A|><|endoftext|>
```

```record
stage: 6.1.4
lane: mono_mult_boundary
seed: 133
source: sampler
tool: python
kind: value
tokens: 111
---
Find the value of $100y(10y^2 − 99y + 999)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.expand(100 * y * (10 * y ** 2 - 99 * y + 999)))
<|/tool|>
<|A|>1,000y^3 − 9,900y^2 + 99,900y<|/A|><|endoftext|>
```

### Substage 6.1.5

Largest admitted record of seeds 1-400: seed 85, 133 tokens.

Records: seeds 1, 3 and 85 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 85: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 81; dropped by a predicate: 0.

```lane
stage: 6.1.5
lane: large_subtract
tool: python
type: expr
declare: functions=none divisor_product=yes
op: evaluate(m1)
```

```record
stage: 6.1.5
lane: large_subtract
seed: 1
source: sampler
tool: python
kind: value
tokens: 119
---
Resolve $(99t^3 + 100t^2 + 9) − (99t^3 + 999t + 1)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(99 * t ** 3 + 100 * t ** 2 + 9 - (99 * t ** 3 + 999 * t + 1))
<|/tool|>
<|A|>100t^2 − 999t + 8<|/A|><|endoftext|>
```

```record
stage: 6.1.5
lane: large_subtract
seed: 3
source: sampler
tool: python
kind: value
tokens: 132
---
Resolve $(999t^3 − 100t^2 + 10) − (99t^3 − 999t − 1)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(999 * t ** 3 - 100 * t ** 2 + 10 - (99 * t ** 3 - 999 * t - 1))
<|/tool|>
<|A|>900t^3 − 100t^2 + 999t + 11<|/A|><|endoftext|>
```

```record
stage: 6.1.5
lane: large_subtract
seed: 85
source: sampler
tool: python
kind: value
tokens: 133
---
Find the value of $(999t^3 − 100t^2 + 10) − (10t^3 − 999t + 1)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(999 * t ** 3 - 100 * t ** 2 + 10 - (10 * t ** 3 - 999 * t + 1))
<|/tool|>
<|A|>989t^3 − 100t^2 + 999t + 9<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 255, 136 tokens.

Records: seeds 2, 70 and 255 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 255: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 89; dropped by a predicate: 0.

```lane
stage: 6.1.5
lane: large_add
tool: python
type: expr
declare: functions=none divisor_product=yes
op: evaluate(m1)
```

```record
stage: 6.1.5
lane: large_add
seed: 2
source: sampler
tool: python
kind: value
tokens: 126
---
Compute $(99x^3 + 100x^2 + 9) + (99x^3 + 999x − 1)$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(99 * x ** 3 + 100 * x ** 2 + 9 + (99 * x ** 3 + 999 * x - 1))
<|/tool|>
<|A|>198x^3 + 100x^2 + 999x + 8<|/A|><|endoftext|>
```

```record
stage: 6.1.5
lane: large_add
seed: 70
source: sampler
tool: python
kind: value
tokens: 134
---
Evaluate $(999y^3 + 100y^2 + 10) + (10y^3 + 999y − 1)$ exactly.
<|tool|>python
import sympy
y = sympy.symbols('y')
print(999 * y ** 3 + 100 * y ** 2 + 10 + (10 * y ** 3 + 999 * y - 1))
<|/tool|>
<|A|>1,009y^3 + 100y^2 + 999y + 9<|/A|><|endoftext|>
```

```record
stage: 6.1.5
lane: large_add
seed: 255
source: sampler
tool: python
kind: value
tokens: 136
---
Find the value of $(999y^3 − 100y^2 + 10) + (10y^3 + 999y + 1)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
print(999 * y ** 3 - 100 * y ** 2 + 10 + (10 * y ** 3 + 999 * y + 1))
<|/tool|>
<|A|>1,009y^3 − 100y^2 + 999y + 11<|/A|><|endoftext|>
```

`negative_lead` is `beside` (§8 B-1). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.1.5
lane: negative_lead
tool: python
type: expr
declare: functions=none divisor_product=yes
op: evaluate(m1)
```

```record
stage: 6.1.5
lane: negative_lead
seed: 5
source: beside
tool: python
kind: value
note: §8 B-1: the origin draw is the fixed instance (−1,000y^3 + 99y^2 − 10) + (999y^3 − 100y^2 + 1); the coefficients 99 and 1 change to 97 and 3
tokens: 132
---
Find the value of $(−1,000y^3 + 97y^2 − 10) + (999y^3 − 100y^2 + 3)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
print(-1000 * y ** 3 + 97 * y ** 2 - 10 + (999 * y ** 3 - 100 * y ** 2 + 3))
<|/tool|>
<|A|>−y^3 − 3y^2 − 7<|/A|><|endoftext|>
```

`boundary_cancel` is `beside` (§8 B-1). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.1.5
lane: boundary_cancel
tool: python
type: expr
declare: functions=none divisor_product=yes
op: evaluate(m1)
```

```record
stage: 6.1.5
lane: boundary_cancel
seed: 7
source: beside
tool: python
kind: value
note: §8 B-1: the origin draw is the fixed instance (100x^3 + 999x^2 − 1,000x) − (100x^3 + 99x^2 − x); three coefficients change to 997, 7 and the answer, the drawn instance the sibling needs
tokens: 136
---
Resolve $(100x^3 + 997x^2 − 1,000x) − (100x^3 + 99x^2 − 7x)$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(100 * x ** 3 + 997 * x ** 2 - 1000 * x - (100 * x ** 3 + 99 * x ** 2 - 7 * x))
<|/tool|>
<|A|>898x^2 − 993x<|/A|><|endoftext|>
```

`zero_middle` is `beside` (§8 B-1). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.1.5
lane: zero_middle
tool: python
type: expr
declare: functions=none divisor_product=yes
op: evaluate(m1)
```

```record
stage: 6.1.5
lane: zero_middle
seed: 9
source: beside
tool: python
kind: value
note: §8 B-1: the origin draw is the fixed instance (999t^3 + 10) + (t^3 − 10); the coefficient 999 changes to 987 and the constant 10 to 13, so the constants no longer cancel by construction
tokens: 85
---
Find the value of $(987t^3 + 10) + (t^3 − 13)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(987 * t ** 3 + 10 + (t ** 3 - 13))
<|/tool|>
<|A|>988t^3 − 3<|/A|><|endoftext|>
```

### Substage 6.4.1

Largest admitted record of seeds 1-400: seed 298, 78 tokens.

Records: seeds 1, 298 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 100; dropped by a predicate: 0.

```lane
stage: 6.4.1
lane: mono_div_negative
tool: python
type: expr
declare: functions=none divisor_product=yes
op: cancel(m1)
```

```record
stage: 6.4.1
lane: mono_div_negative
seed: 1
source: sampler
tool: python
kind: value
tokens: 60
---
Compute $(−t^3 − t)/−t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.cancel((-t ** 3 - t) / -t))
<|/tool|>
<|A|>t^2 + 1<|/A|><|endoftext|>
```

```record
stage: 6.4.1
lane: mono_div_negative
seed: 298
source: sampler
tool: python
kind: value
tokens: 78
---
Evaluate $(−10t^3 − 99t)/−t$ exactly.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.cancel((-10 * t ** 3 - 99 * t) / -t))
<|/tool|>
<|A|>10t^2 + 99<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 196, 82 tokens.

Records: seeds 6, 196 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 87; dropped by a predicate: 22.

```lane
stage: 6.4.1
lane: mono_div_unit
tool: python
type: expr
degenerate: search(r'\)/1\$', q)
declare: divisor_product=yes
op: evaluate(m1)
```

```record
stage: 6.4.1
lane: mono_div_unit
seed: 6
source: sampler
tool: python
kind: value
tokens: 67
---
Evaluate $(10y^2 − 10)/10$ exactly.
<|tool|>python
import sympy
y = sympy.symbols('y')
print((10 * y ** 2 - 10) / 10)
<|/tool|>
<|A|>y^2 − 1<|/A|><|endoftext|>
```

```record
stage: 6.4.1
lane: mono_div_unit
seed: 196
source: sampler
tool: python
kind: value
tokens: 82
---
Find the value of $(1,000x^2 + 9,900)/100$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print((1000 * x ** 2 + 9900) / 100)
<|/tool|>
<|A|>10x^2 + 99<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 155, 91 tokens.

Records: seeds 5, 155 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.4.1
lane: mono_div_boundary
tool: python
type: expr
declare: functions=none divisor_product=yes
op: cancel(m1)
```

```record
stage: 6.4.1
lane: mono_div_boundary
seed: 5
source: sampler
tool: python
kind: value
tokens: 82
---
Compute $(100t^3 + 990t)/10t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.cancel((100 * t ** 3 + 990 * t) / (10 * t)))
<|/tool|>
<|A|>10t^2 + 99<|/A|><|endoftext|>
```

```record
stage: 6.4.1
lane: mono_div_boundary
seed: 155
source: sampler
tool: python
kind: value
tokens: 91
---
Resolve $(1,000t^3 + 9,900t)/100t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.cancel((1000 * t ** 3 + 9900 * t) / (100 * t)))
<|/tool|>
<|A|>10t^2 + 99<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 248, 67 tokens.

Records: seeds 9, 248 and 251 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 248: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.4.1
lane: mono_div_zero_term
tool: python
type: expr
declare: divisor_product=yes
op: evaluate(m1)
```

```record
stage: 6.4.1
lane: mono_div_zero_term
seed: 9
source: sampler
tool: python
kind: value
tokens: 59
---
Evaluate $(90t^3)/10t$ exactly.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(90 * t ** 3 / (10 * t))
<|/tool|>
<|A|>9t^2<|/A|><|endoftext|>
```

```record
stage: 6.4.1
lane: mono_div_zero_term
seed: 251
source: sampler
tool: python
kind: value
tokens: 65
---
Resolve $(1,000t^3)/100t$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(1000 * t ** 3 / (100 * t))
<|/tool|>
<|A|>10t^2<|/A|><|endoftext|>
```

```record
stage: 6.4.1
lane: mono_div_zero_term
seed: 248
source: sampler
tool: python
kind: value
tokens: 67
---
Evaluate $(1,000t^3)/100t$ exactly.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(1000 * t ** 3 / (100 * t))
<|/tool|>
<|A|>10t^2<|/A|><|endoftext|>
```

### Substage 6.4.2

Largest admitted record of seeds 1-400: seed 230, 109 tokens.

Records: seeds 1, 107 and 230 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 230: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 81; dropped by a predicate: 0.

```lane
stage: 6.4.2
lane: linear_div_negative_root
tool: python
type: expr
declare: functions=none divisor_product=yes
op: divide(m1)
```

```record
stage: 6.4.2
lane: linear_div_negative_root
seed: 1
source: sampler
tool: python
kind: value
tokens: 92
---
Resolve $(2t^2 − 7t − 9)/(t + 1)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
d = t + 1
q, r = sympy.div(2 * t ** 2 - 7 * t - 9, d)
print(q + r / d)
<|/tool|>
<|A|>2t − 9<|/A|><|endoftext|>
```

```record
stage: 6.4.2
lane: linear_div_negative_root
seed: 107
source: sampler
tool: python
kind: value
tokens: 92
---
Resolve $(10t^2 + 109t + 90)/(t + 10)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.apart((10 * t ** 2 + 109 * t + 90) / (t + 10), t))
<|/tool|>
<|A|>10t + 9<|/A|><|endoftext|>
```

```record
stage: 6.4.2
lane: linear_div_negative_root
seed: 230
source: sampler
tool: python
kind: value
tokens: 109
---
Resolve $(10y^2 + 91y − 90)/(y + 10)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
p = 10 * y ** 2 + 91 * y - 90
d = y + 10
print(sympy.quo(p, d) + sympy.rem(p, d) / d)
<|/tool|>
<|A|>10y − 9<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 255, 93 tokens.

Records: seeds 2, 70, 183 and 255 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seeds 183, 255: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 89; dropped by a predicate: 0.

```lane
stage: 6.4.2
lane: linear_div_zero_root
tool: python
type: expr
declare: functions=none divisor_product=yes
op: divide(m1)
```

```record
stage: 6.4.2
lane: linear_div_zero_root
seed: 2
source: sampler
tool: python
kind: value
tokens: 79
---
Evaluate $(x^2 + x)/(x)$ exactly.
<|tool|>python
import sympy
x = sympy.symbols('x')
p = x ** 2 + x
d = x
print(sympy.quo(p, d) + sympy.rem(p, d) / d)
<|/tool|>
<|A|>x + 1<|/A|><|endoftext|>
```

```record
stage: 6.4.2
lane: linear_div_zero_root
seed: 70
source: sampler
tool: python
kind: value
tokens: 91
---
Resolve $(10y^2 + 9y)/(y)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
p = 10 * y ** 2 + 9 * y
d = y
print(sympy.quo(p, d) + sympy.rem(p, d) / d)
<|/tool|>
<|A|>10y + 9<|/A|><|endoftext|>
```

```record
stage: 6.4.2
lane: linear_div_zero_root
seed: 183
source: sampler
tool: python
kind: value
tokens: 73
---
Find the value of $(10x^2 − 9x)/(x)$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.apart((10 * x ** 2 - 9 * x) / x, x))
<|/tool|>
<|A|>10x − 9<|/A|><|endoftext|>
```

```record
stage: 6.4.2
lane: linear_div_zero_root
seed: 255
source: sampler
tool: python
kind: value
tokens: 93
---
Find the value of $(10y^2 − 9y)/(y)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
p = 10 * y ** 2 - 9 * y
d = y
print(sympy.quo(p, d) + sympy.rem(p, d) / d)
<|/tool|>
<|A|>10y − 9<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 53, 129 tokens.

Records: seeds 5, 53 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.4.2
lane: linear_div_cubic
tool: python
type: expr
declare: functions=none divisor_product=yes
op: divide(m1)
```

```record
stage: 6.4.2
lane: linear_div_cubic
seed: 5
source: sampler
tool: python
kind: value
tokens: 115
---
Resolve $(10y^3 − 90y^2 − 9y + 81)/(y − 9)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
d = y - 9
q, r = sympy.div(10 * y ** 3 - 90 * y ** 2 - 9 * y + 81, d)
print(q + r / d)
<|/tool|>
<|A|>10y^2 − 9<|/A|><|endoftext|>
```

```record
stage: 6.4.2
lane: linear_div_cubic
seed: 53
source: sampler
tool: python
kind: value
tokens: 129
---
Find the value of $(10x^3 − 100x^2 + 9x − 90)/(x − 10)$.
<|tool|>python
import sympy
x = sympy.symbols('x')
p = 10 * x ** 3 - 100 * x ** 2 + 9 * x - 90
d = x - 10
print(sympy.quo(p, d) + sympy.rem(p, d) / d)
<|/tool|>
<|A|>10x^2 + 9<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 248, 123 tokens.

Records: seeds 7, 9, 248 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 151; dropped by a predicate: 0.

```lane
stage: 6.4.2
lane: linear_div_boundary_root linear_div_remainder
tool: python
type: expr
declare: functions=none divisor_product=yes
op: divide(m1)
```

```record
stage: 6.4.2
lane: linear_div_boundary_root
seed: 7
source: sampler
tool: python
kind: value
tokens: 98
---
Compute $(10x^2 − 1,009x + 900)/(x − 100)$.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.apart((10 * x ** 2 - 1009 * x + 900) / (x - 100), x))
<|/tool|>
<|A|>10x − 9<|/A|><|endoftext|>
```

```record
stage: 6.4.2
lane: linear_div_remainder
seed: 9
source: sampler
tool: python
kind: value
tokens: 110
---
Compute $(2t^2 − 19t + 8)/(t − 9)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
p = 2 * t ** 2 - 19 * t + 8
d = t - 9
print(sympy.quo(p, d) + sympy.rem(p, d) / d)
<|/tool|>
<|A|>2t − 1 + −1/(t − 9)<|/A|><|endoftext|>
```

```record
stage: 6.4.2
lane: linear_div_remainder
seed: 248
source: sampler
tool: python
kind: value
tokens: 123
---
Compute $(10t^2 − 101t + 109)/(t − 10)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
p = 10 * t ** 2 - 101 * t + 109
d = t - 10
print(sympy.quo(p, d) + sympy.rem(p, d) / d)
<|/tool|>
<|A|>10t − 1 + 99/(t − 10)<|/A|><|endoftext|>
```

### Substage 6.4.3

Largest admitted record of seeds 1-400: seed 392, 209 tokens.

Records: seeds 1, 2, 5, 9, 392 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.4.3
lane: higher_div_boundary higher_div_difference_squares higher_div_remainder higher_div_square
tool: python
type: expr
declare: functions=none divisor_product=yes
op: divide(m1)
```

```record
stage: 6.4.3
lane: higher_div_difference_squares
seed: 1
source: sampler
tool: python
kind: value
tokens: 145
---
Resolve $(t^4 + 10t^3 + 9t^2 + 80t − 100)/(t^2 + 9t − 10)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
d = t ** 2 + 9 * t - 10
q, r = sympy.div(t ** 4 + 10 * t ** 3 + 9 * t ** 2 + 80 * t - 100, d)
print(q + r / d)
<|/tool|>
<|A|>t^2 + t + 10<|/A|><|endoftext|>
```

```record
stage: 6.4.3
lane: higher_div_square
seed: 2
source: sampler
tool: python
kind: value
tokens: 151
---
Find the value of $(2x^4 − 13x^3 + 30x^2 − 29x + 10)/(x^2 − 2x + 1)$.
<|tool|>python
import sympy
x = sympy.symbols('x')
d = x ** 2 - 2 * x + 1
q, r = sympy.div(2 * x ** 4 - 13 * x ** 3 + 30 * x ** 2 - 29 * x + 10, d)
print(q + r / d)
<|/tool|>
<|A|>2x^2 − 9x + 10<|/A|><|endoftext|>
```

```record
stage: 6.4.3
lane: higher_div_boundary
seed: 5
source: sampler
tool: python
kind: value
tokens: 183
---
Evaluate $(2t^4 − 189t^3 − 1,189t^2 + 8,910t − 1,000)/(t^2 − 90t − 1,000)$ exactly.
<|tool|>python
import sympy
t = sympy.symbols('t')
p = 2 * t ** 4 - 189 * t ** 3 - 1189 * t ** 2 + 8910 * t - 1000
d = t ** 2 - 90 * t - 1000
print(sympy.quo(p, d) + sympy.rem(p, d) / d)
<|/tool|>
<|A|>2t^2 − 9t + 1<|/A|><|endoftext|>
```

```record
stage: 6.4.3
lane: higher_div_remainder
seed: 9
source: sampler
tool: python
kind: value
tokens: 168
---
Resolve $(t^4 + 2t^3 − 88t^2 − 79t + 9)/(t^2 + 11t + 10)$.
<|tool|>python
import sympy
t = sympy.symbols('t')
p = t ** 4 + 2 * t ** 3 - 88 * t ** 2 - 79 * t + 9
d = t ** 2 + 11 * t + 10
print(sympy.quo(p, d) + sympy.rem(p, d) / d)
<|/tool|>
<|A|>t^2 − 9t + 1 + −1/(t^2 + 11t + 10)<|/A|><|endoftext|>
```

```record
stage: 6.4.3
lane: higher_div_remainder
seed: 392
source: sampler
tool: python
kind: value
tokens: 209
---
Find the value of $(10y^4 − 1,089y^3 + 9,892y^2 − 9,099y + 8,911)/(y^2 − 108y + 891)$.
<|tool|>python
import sympy
y = sympy.symbols('y')
p = 10 * y ** 4 - 1089 * y ** 3 + 9892 * y ** 2 - 9099 * y + 8911
d = y ** 2 - 108 * y + 891
print(sympy.quo(p, d) + sympy.rem(p, d) / d)
<|/tool|>
<|A|>10y^2 − 9y + 10 + 1/(y^2 − 108y + 891)<|/A|><|endoftext|>
```

## 6. Contract check

The question is one expression. The program is that expression inside one sympy call, so its shape is fixed by the question's terms and signs, and `bind:` reads both from the question. The variable letter is in the question. No hidden choice.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Draw the coefficients of `boundary_cancel`, `zero_middle` and `negative_lead`; keep the property the lane is named for. | algebra_advanced.py:2449-2457 fixes p and q; boundary_cancel 3 distinct answers in 72 draws; zero_middle 3 distinct answers in 79 draws; negative_lead 3 distinct answers in 79 draws | blocks |
| B-2 | Never draw divisor 1 in `mono_div_unit` (the answer is the dividend). | algebra_advanced.py:2513 `rng.choice([1, 2, 10, 100])`; 22/109 draws, seed 2 `(9x^2 − 1)/1` | does not block |
| B-3 | Write a negative remainder as `− 1/(…)`, not `+ −1/(…)` (STYLE.md §3.1). | algebra_advanced.py:2576, 2641; 21/400 draws in 6.4.2 and 21/400 in 6.4.3, seed 9 `2t − 1 + −1/(t − 9)` | does not block |
| B-4 | Widen the coefficient pools: the lanes draw from 2-3 values per coefficient. | 6.4.1 mono_div_zero_term 9 distinct answers in 94 draws; 6.1.4 mono_mult_zero_term 38 distinct answers in 72 draws | does not block |

## 9. Conventions

- Polynomial division prints `q + r / d` with `q, r = sympy.div(N, d)`: one line that equals the DSL answer in both the exact and the remainder lanes. Rejected: `sympy.cancel(N / d)`, which prints a single fraction for the remainder lanes, so the program would not show the quotient.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- Beside records are design exemplars. No sibling generator exists, so no generator emits their bytes.
- The review-only rules of STYLE.md §10 (shortest faithful form, §9) were read by hand, not checked by a tool.
- Admission (`admission admit --bands 6-6 --tools python`, this file's stages, run with all seven L6A files and quadratic.md): seeds 1-400: admitted 1748, degenerate_instance 22, status_beside 230; held-out seeds 401-1200: admitted 3477, degenerate_instance 39, status_beside 484. No family-side reject in either run; `check_leaf.py` prints LEAF OK on both.
