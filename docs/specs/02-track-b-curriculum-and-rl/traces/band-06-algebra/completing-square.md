# Trace family: algebra.completing_square (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build); the lanes of the diversity generators added at v2.3 (2026-09-28, leaf W2B, STYLE.md §6.5). The lint and admission results are in the L6B leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Authors: L6B, W2B (the diversity lanes). Date: 2026-09-27, 2026-09-28. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200; the bind lines were also checked on seeds 1-8000).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family solves a quadratic equation `p = 0` that the stage solves by
completing the square. The program states the equation and prints
`sympy.solve`; it performs none of the completing-square steps (STYLE.md
§4.3: the program transcribes the question, not the hand algorithm).

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/completing_square.py`.

| id | name | generator |
|---|---|---|
| 6.3.7 | Completing Square (a=1) | `completing_square_simple` (`CompletingSquareSimpleGenerator`, `completing_square.py:62`) |
| 6.3.8 | Completing Square (a>1) | `completing_square_leading` (`CompletingSquareLeadingGenerator`, `completing_square.py:162`) |

Each substage also registers `poly_factor_diversity_a_6_3_N` and
`poly_factor_diversity_b_6_3_N` (`generators/algebra/polynomials.py:1405`),
which solve by completing the square as well (`_complete_square`,
`polynomials.py:1324`). Training draws every generator a substage registers,
and so does the tool path (STYLE.md §6.5). The diversity generators draw 2
lanes each (`integer_center`, `zero_offset`; `fraction_center`,
`boundary_center`), named in the question. The coverage block lists the lanes
of all three generators; §5 holds one block per substage for the 4 diversity
lanes.

Coverage (every lane of every generator over seeds 1-400):

```coverage
module: algebra/completing_square.py
stages: 6.3.7 6.3.8
stage | lane | tool | status | note
6.3.7 | completing_square_simple | python | record | 400/400 admitted, 165 distinct answers
6.3.7 | boundary_center | python | record | 191/191 admitted, 187 distinct answers; `poly_factor_diversity_b_6_3_7`
6.3.7 | fraction_center | python | record | 209/209 admitted, 207 distinct answers; `poly_factor_diversity_b_6_3_7`
6.3.7 | integer_center | python | record | 209/209 admitted, 208 distinct answers; `poly_factor_diversity_a_6_3_7`
6.3.7 | zero_offset | python | record | 191/191 admitted, 56 distinct answers; `poly_factor_diversity_a_6_3_7`
6.3.8 | completing_square_leading | python | record | 400/400 admitted, 79 distinct answers
6.3.8 | boundary_center | python | record | 191/191 admitted, 190 distinct answers; `poly_factor_diversity_b_6_3_8`
6.3.8 | fraction_center | python | record | 209/209 admitted, 209 distinct answers; `poly_factor_diversity_b_6_3_8`
6.3.8 | integer_center | python | record | 209/209 admitted, 209 distinct answers; `poly_factor_diversity_a_6_3_8`
6.3.8 | zero_offset | python | record | 191/191 admitted, 57 distinct answers; `poly_factor_diversity_a_6_3_8`
```

Counts: 10 rows, all `record`: 2 lanes of generator 0 and 8 lanes of the
diversity generators.

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.3.7 Completing Square (a=1)

```text
  (also registered: ['poly_factor_diversity_a_6_3_7', 'poly_factor_diversity_b_6_3_7'])

===== seed 1  tokens 109  answer 'x = 11 or x = −1'
Find the root of $x² − 10x − 11 = 0$?
<|S|>
<|0|> $x² − 10x = 11$
<|1|> $(-10/2)² = 25$
<|2|> $(x + −5)² = 36$
<|3|> $x = 5 ± 6$
<|4|> $x = 11 or x = −1$
<|/S|>
<|A|>
x = 11 or x = −1
<|/A|>

===== seed 2  tokens 78  answer '−2'
Solve for the unknown in $x² + 4x + 4 = 0$?
<|S|>
<|0|> $x² + 4x = −4$
<|1|> $(4/2)² = 4$
<|2|> $(x + 2)² = 0$
<|3|> $x = −2$
<|/S|>
<|A|>
−2
<|/A|>
```

### 6.3.8 Completing Square (a>1)

```text
  (also registered: ['poly_factor_diversity_a_6_3_8', 'poly_factor_diversity_b_6_3_8'])

===== seed 1  tokens 93  answer '−1'
Find the root of $2x² + 4x + 2 = 0$?
<|S|>
<|0|> $x² + 2x + 1 = 0$
<|1|> $x² + 2x = −1$
<|2|> $(2/2)² = 1$
<|3|> $(x + 1)² = 0$
<|4|> $x = −1$
<|/S|>
<|A|>
−1
<|/A|>

===== seed 2  tokens 121  answer 'x = 5 or x = 1'
Solve for the unknown in $2x² − 12x + 10 = 0$?
<|S|>
<|0|> $x² − 6x + 5 = 0$
<|1|> $x² − 6x = −5$
<|2|> $(-6/2)² = 9$
<|3|> $(x + −3)² = 4$
<|4|> $x = 3 ± 2$
<|5|> $x = 5 or x = 1$
<|/S|>
<|A|>
x = 5 or x = 1
<|/A|>
```

### The diversity generators (6.3.7, 6.3.8)

Seed 1 of generators 1 and 2 of each substage, from `sample_stage.py`. The question is the unspun template: it names the lane and writes the equation with ASCII `-` and `x^2`.

```text
===== seed 1  generator 1 poly_factor_diversity_a_6_3_7  lane integer_center  tokens 119  answer 'x = 19 \\pm \\sqrt{392}'
Solve the integer-center case by completing the square $x^2 - 38x - 31 = 0$
<|S|>
<|0|> $x^2 − 38x − 31 = 0$
<|1|> $(x − 19)^2=392$
<|2|> $x − 19=\pm\sqrt{392}$
<|3|> $x = 19 \pm \sqrt{392}$
<|/S|>
<|A|>
x = 19 \pm \sqrt{392}
<|/A|>

===== seed 1  generator 2 poly_factor_diversity_b_6_3_7  lane fraction_center  tokens 139  answer 'x = 37/2 \\pm \\sqrt{1569/4}'
Solve the fraction-center case by completing the square $x^2 - 37x - 50 = 0$
<|S|>
<|0|> $x^2 − 37x − 50 = 0$
<|1|> $(x − 37/2)^2=1569/4$
<|2|> $x − 37/2=\pm\sqrt{1569/4}$
<|3|> $x = 37/2 \pm \sqrt{1569/4}$
<|/S|>
<|A|>
x = 37/2 \pm \sqrt{1569/4}
<|/A|>

===== seed 1  generator 1 poly_factor_diversity_a_6_3_8  lane integer_center  tokens 139  answer 'x = 28 \\pm \\sqrt{3}'
Solve the integer-center case by completing the square $11x^2 - 616x + 8591 = 0$
<|S|>
<|0|> $11(x^2 − 56x) + 8591 = 0$
<|1|> $11(x − 28)^2=33$
<|2|> $(x − 28)^2=3$
<|3|> $x − 28=\pm\sqrt{3}$
<|4|> $x = 28 \pm \sqrt{3}$
<|/S|>
<|A|>
x = 28 \pm \sqrt{3}
<|/A|>

===== seed 1  generator 2 poly_factor_diversity_b_6_3_8  lane fraction_center  tokens 163  answer 'x = −17/2 \\pm \\sqrt{521/4}'
Solve the fraction-center case by completing the square $3x^2 + 51x - 174 = 0$
<|S|>
<|0|> $3(x^2 + 17x) − 174 = 0$
<|1|> $3(x + 17/2)^2=1563/4$
<|2|> $(x + 17/2)^2=521/4$
<|3|> $x + 17/2=\pm\sqrt{521/4}$
<|4|> $x = −17/2 \pm \sqrt{521/4}$
<|/S|>
<|A|>
x = −17/2 \pm \sqrt{521/4}
<|/A|>
```

## 4. Instance and IR

```text
6.3.7   p := x^2 + b·x + c (letter x, y or z)       query := roots(p = 0)   type set
6.3.8   p := a·x^2 + b·x + c                          query := roots(p = 0)   type set
diversity   p := a·x^2 + b·x + c, a = 1 (6.3.7), a ≥ 2 (6.3.8), letter x   query := roots(p = 0)   type set
```

## 5. Tool records

The program writes `p` in the question's order and prints
`sympy.solve(p, v)`; the `= 0` is `wording: 0`. The question's letter is one of
`x`, `y`, `z`, so each letter has its own template and `read:` line.

The diversity lanes of a substage share one block (§9 U-3). Their questions
always write `x` and `x^2`, and their DSL answers write the roots as
`x = h \pm \sqrt{r}` (one root: `x = h`), which two `read:` lines read (§9 U-2).

### 6.3.7 Completing Square (a=1)

Largest admitted record of seeds 1-400: seed 84, 90 tokens.

Records: seeds 1, 84 and 98 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 84: the largest admitted op-lane record (T-602)).

```lane
stage: 6.3.7
lane: completing_square_simple
tool: python
type: set
read: x = $0 or x = $1 => {$0, $1}
read: y = $0 or y = $1 => {$0, $1}
read: z = $0 or z = $1 => {$0, $1}
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.3.7
lane: completing_square_simple
seed: 1
source: sampler
tool: python
kind: value
tokens: 79
---
Find the root of $x² − 10x − 11 = 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 10 * x - 11, x))
<|/tool|>
<|A|>x = 11 or x = −1<|/A|><|endoftext|>
```

```record
stage: 6.3.7
lane: completing_square_simple
seed: 98
source: sampler
tool: python
kind: value
tokens: 81
---
Solve for the unknown in $y² − 10y − 11 = 0$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.solve(y ** 2 - 10 * y - 11, y))
<|/tool|>
<|A|>y = 11 or y = −1<|/A|><|endoftext|>
```

```record
stage: 6.3.7
lane: completing_square_simple
seed: 84
source: sampler
tool: python
kind: value
tokens: 90
---
Solve for the unknown in $z² + 10z − 11 = 0$?
<|tool|>python
import sympy
z = sympy.symbols('z')
print(sympy.solve(sympy.Eq(z ** 2 + 10 * z - 11, 0), z))
<|/tool|>
<|A|>z = 1 or z = −11<|/A|><|endoftext|>
```

### 6.3.7 Completing Square (a=1): the diversity generators

`poly_factor_diversity_a_6_3_7` draws `integer_center`, `zero_offset`; `poly_factor_diversity_b_6_3_7` draws `boundary_center`, `fraction_center` (`_Stage6FactoringDiversityGenerator._complete_square`, `polynomials.py:1324`). The question names the lane and writes the equation; one block serves all 4 lanes, with one template per written shape, each selected by its own `bind:` line (§9 U-3). Template 3 (the shape `x^# @ #x = #`, where `#` is a number and `@` is `+` or `-`) is first drawn at seed 448.

Largest admitted record of seeds 1-400: seed 11, 106 tokens.

Records: seeds 1, 5, 11 and 70 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 11: the largest admitted op-lane record (T-602)).

```lane
stage: 6.3.7
lane: boundary_center fraction_center integer_center zero_offset
tool: python
type: set
read: x = $0 \pm \sqrt{$1} => {$0 - sqrt($1), $0 + sqrt($1)}
read: x = $0 => {$0}
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.3.7
lane: fraction_center
seed: 1
source: sampler
tool: python
kind: value
tokens: 95
---
Solve the fraction-center case by completing the square $x^2 - 37x - 50 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 37 * x - 50, x))
<|/tool|>
<|A|>x = 37/2 \pm \sqrt{1569/4}<|/A|><|endoftext|>
```

```record
stage: 6.3.7
lane: integer_center
seed: 1
source: sampler
tool: python
kind: value
tokens: 90
---
Solve the integer-center case by completing the square $x^2 - 38x - 31 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 38 * x - 31, x))
<|/tool|>
<|A|>x = 19 \pm \sqrt{392}<|/A|><|endoftext|>
```

```record
stage: 6.3.7
lane: boundary_center
seed: 5
source: sampler
tool: python
kind: value
tokens: 105
---
Solve the boundary-center case by completing the square $x^2 - 198x + 9447 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 198 * x + 9447, 0), x))
<|/tool|>
<|A|>x = 99 \pm \sqrt{354}<|/A|><|endoftext|>
```

```record
stage: 6.3.7
lane: zero_offset
seed: 5
source: sampler
tool: python
kind: value
tokens: 83
---
Solve the zero-offset case by completing the square $x^2 + 48x + 576 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 + 48 * x + 576, x))
<|/tool|>
<|A|>x = −24<|/A|><|endoftext|>
```

```record
stage: 6.3.7
lane: fraction_center
seed: 70
source: sampler
tool: python
kind: value
tokens: 96
---
Solve the fraction-center case by completing the square $x^2 - 19x - 141 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(x ** 2 - 19 * x - 141, x))
<|/tool|>
<|A|>x = 19/2 \pm \sqrt{925/4}<|/A|><|endoftext|>
```

```record
stage: 6.3.7
lane: boundary_center
seed: 11
source: sampler
tool: python
kind: value
tokens: 106
---
Solve the boundary-center case by completing the square $x^2 - 200x + 9600 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(x ** 2 - 200 * x + 9600, 0), x))
<|/tool|>
<|A|>x = 100 \pm \sqrt{400}<|/A|><|endoftext|>
```

### 6.3.8 Completing Square (a>1)

Largest admitted record of seeds 1-400: seed 8, 92 tokens.

Records: seeds 1, 2, 8 and 340 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seeds 2, 8: the largest admitted op-lane record (T-602)).

```lane
stage: 6.3.8
lane: completing_square_leading
tool: python
type: set
read: x = $0 or x = $1 => {$0, $1}
read: y = $0 or y = $1 => {$0, $1}
read: z = $0 or z = $1 => {$0, $1}
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.3.8
lane: completing_square_leading
seed: 1
source: sampler
tool: python
kind: value
tokens: 70
---
Find the root of $2x² + 4x + 2 = 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(2 * x ** 2 + 4 * x + 2, x))
<|/tool|>
<|A|>−1<|/A|><|endoftext|>
```

```record
stage: 6.3.8
lane: completing_square_leading
seed: 340
source: sampler
tool: python
kind: value
tokens: 81
---
Give the solution of $2y² − 12y + 10 = 0$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.solve(2 * y ** 2 - 12 * y + 10, y))
<|/tool|>
<|A|>y = 5 or y = 1<|/A|><|endoftext|>
```

```record
stage: 6.3.8
lane: completing_square_leading
seed: 2
source: sampler
tool: python
kind: value
tokens: 83
---
Solve for the unknown in $2x² − 12x + 10 = 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(2 * x ** 2 - 12 * x + 10, x))
<|/tool|>
<|A|>x = 5 or x = 1<|/A|><|endoftext|>
```

```record
stage: 6.3.8
lane: completing_square_leading
seed: 8
source: sampler
tool: python
kind: value
tokens: 92
---
Solve for the unknown in $4x² + 24x + 32 = 0$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(4 * x ** 2 + 24 * x + 32, 0), x))
<|/tool|>
<|A|>x = −2 or x = −4<|/A|><|endoftext|>
```

### 6.3.8 Completing Square (a>1): the diversity generators

`poly_factor_diversity_a_6_3_8` draws `integer_center`, `zero_offset`; `poly_factor_diversity_b_6_3_8` draws `boundary_center`, `fraction_center` (`_Stage6FactoringDiversityGenerator._complete_square`, `polynomials.py:1324`). The question names the lane and writes the equation; one block serves all 4 lanes, with one template per written shape, each selected by its own `bind:` line (§9 U-3). Template 2 (the shape `#x^# @ #x = #`, where `#` is a number and `@` is `+` or `-`) is first drawn at seed 2651.

Largest admitted record of seeds 1-400: seed 144, 120 tokens.

Records: seeds 1, 5, 144 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.3.8
lane: boundary_center fraction_center integer_center zero_offset
tool: python
type: set
read: x = $0 \pm \sqrt{$1} => {$0 - sqrt($1), $0 + sqrt($1)}
read: x = $0 => {$0}
wording: 0
op: roots(m1, v1)
```

```record
stage: 6.3.8
lane: fraction_center
seed: 1
source: sampler
tool: python
kind: value
tokens: 108
---
Solve the fraction-center case by completing the square $3x^2 + 51x - 174 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(3 * x ** 2 + 51 * x - 174, 0), x))
<|/tool|>
<|A|>x = −17/2 \pm \sqrt{521/4}<|/A|><|endoftext|>
```

```record
stage: 6.3.8
lane: integer_center
seed: 1
source: sampler
tool: python
kind: value
tokens: 99
---
Solve the integer-center case by completing the square $11x^2 - 616x + 8591 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(11 * x ** 2 - 616 * x + 8591, x))
<|/tool|>
<|A|>x = 28 \pm \sqrt{3}<|/A|><|endoftext|>
```

```record
stage: 6.3.8
lane: boundary_center
seed: 5
source: sampler
tool: python
kind: value
tokens: 112
---
Solve the boundary-center case by completing the square $12x^2 + 288x + 1330 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(12 * x ** 2 + 288 * x + 1330, 0), x))
<|/tool|>
<|A|>x = −12 \pm \sqrt{199/6}<|/A|><|endoftext|>
```

```record
stage: 6.3.8
lane: zero_offset
seed: 5
source: sampler
tool: python
kind: value
tokens: 99
---
Solve the zero-offset case by completing the square $7x^2 - 364x + 4732 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(7 * x ** 2 - 364 * x + 4732, 0), x))
<|/tool|>
<|A|>x = 26<|/A|><|endoftext|>
```

```record
stage: 6.3.8
lane: boundary_center
seed: 144
source: sampler
tool: python
kind: value
tokens: 120
---
Solve the boundary-center case by completing the square $11x^2 + 2200x + 109630 = 0$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(11 * x ** 2 + 2200 * x + 109630, 0), x))
<|/tool|>
<|A|>x = −100 \pm \sqrt{370/11}<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | the polynomial's written shape and letter |
| slot values | the coefficients with their signs, the operators |
| names | the question's letter, a sympy symbol |
| output | the `sympy.solve` list, read as a set |
| diversity lanes | the lane is named in the question; the program is the written equation's shape only |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

Every lane is `record` and no predicate drops a draw. One requirement for a
sibling does not block a record:

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **Roots in the canonical notation.** The diversity answers write LaTeX (`x = 19 \pm \sqrt{392}`) and leave the radical unsimplified, also when it is a whole number (`x = 100 \pm \sqrt{400}` is `{80, 120}`). The sibling writes the root set in STYLE.md §3.1 notation. The comparator reads both forms by value, so this blocks nothing. | 6.3.7 seed 1 `x = 19 \pm \sqrt{392}`; seed 11 `x = 100 \pm \sqrt{400}`; 6.3.8 seed 7 `x = 2 \pm \sqrt{25}` | no |

## 9. Conventions

- **U-1. `= 0` is wording.** The program solves `p`, which sympy reads as
  `p = 0`; the `0` of the question is declared `wording: 0`.
- **U-2. Two `read:` lines for the diversity answers.** `x = $0 \pm \sqrt{$1}`
  reads as the set `{$0 - sqrt($1), $0 + sqrt($1)}` and `x = $0` (`zero_offset`,
  one double root) as `{$0}`; the first line that matches the whole guess
  applies, so the `\pm` line comes first.
- **U-3. One block per substage for the diversity lanes.** The 4 lanes of a
  substage's diversity generators differ in how the centre and the offset are
  drawn, not in what the question asks (algebra-core.md §9 U-3 has the same
  rule). The shapes and bind lines come from a scan of seeds 1-20,000: 3
  written shapes in 6.3.7 (a middle coefficient 1 when the centre is `±1/2`,
  seed 15 `$x^2 - x - 19 = 0$`; no constant term when the offset is `a·h²`)
  and 2 in 6.3.8. Two templates are first drawn after seed 400: 6.3.7
  template 3 (seed 448 `$x^2 + 18x = 0$`, reached by admission of seeds
  401-1200) and 6.3.8 template 2 (seed 2651 `$2x^2 + 36x = 0$`, reached by no
  admission run). Both are kept
  because the generator draws them and training uses every seed; the in-process
  scan (§11) fills and runs every draw of both.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- Lint and admission results: see the L6B leaf report (gates file
  `/tmp/claude-1000/b26/gates/L6B.md`); this file does not restate a count that can go stale.
- The DSL answer lists the roots `x = a or x = b`; the comparator reads the pair as a set, so a guess that lists a root twice is not distinguished.
- The diversity blocks: admission and lint cover seeds 1-1200 (W2B leaf report, `/tmp/claude-1000/b26/gates/W2B.md`). A scan filled and ran every draw of seeds 1-20,000 in process (exec, not the sandbox) and compared by the typed comparator; 6.3.8 template 2 is checked only there (seeds 2651-20,000, 11 draws).
