# Trace family: algebra.functions (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build). The lint and admission results are in the L6B leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6B. Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200; the bind lines were also checked on seeds 1-8000).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family composes two linear functions at a number (6.14.1) and inverts a
linear or a Möbius function (6.14.2, 6.14.3). The module's band-5 substages
(5.11.x) are in `band-05-algebra/functions.md`; this file declares
`stages:` (STYLE.md §8.3, L77).

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/functions.py`.

| id | name | generator |
|---|---|---|
| 6.14.1 | Function Composition | `func_composition` (`FuncCompositionGenerator`, `functions.py:405`) |
| 6.14.2 | Inverse (Linear) | `func_inverse_linear` (`FuncInverseLinearGenerator`, `functions.py:469`) |
| 6.14.3 | Inverse (Rational) | `func_inverse_rational` (`FuncInverseRationalGenerator`, `functions.py:569`) |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/functions.py
stages: 6.14.1 6.14.2 6.14.3
stage | lane | tool | status | note
6.14.1 | func_composition | python | record | 400/400 admitted, 143 distinct answers
6.14.2 | func_inverse_linear | python | record | 400/400 admitted, 322 distinct answers
6.14.3 | func_inverse_rational_zero_num_shift | python | record | 81/81 admitted, 12 distinct answers; the DSL answer is not simplified (§8 B-1)
6.14.3 | func_inverse_rational_general | python | record | 89/89 admitted, 81 distinct answers
6.14.3 | func_inverse_rational_boundary_shift | python | record | 79/79 admitted, 53 distinct answers
6.14.3 | func_inverse_rational_zero_den_shift | python | record | 72/72 admitted, 11 distinct answers; the DSL answer is not simplified (§8 B-1)
6.14.3 | func_inverse_rational_negative_shift | python | record | 79/79 admitted, 29 distinct answers
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.14.1 Function Composition

```text
===== seed 1  tokens 104  answer '−36'
Work out $f(x) = −5x − 1$, $g(x) = x + 5$, $f(g(2))$?
<|S|>
<|0|> $g(2) = (2) + 5$
<|1|> $g(2) = 7$
<|2|> $f(7) = −5(7) − 1$
<|3|> $f(g(2)) = −36$
<|/S|>
<|A|>
−36
<|/A|>

===== seed 2  tokens 104  answer '−5'
Evaluate $f(x) = −x + 2$, $g(x) = 2x − 1$, $f(g(4))$?
<|S|>
<|0|> $g(4) = 2(4) − 1$
<|1|> $g(4) = 7$
<|2|> $f(7) = −(7) + 2$
<|3|> $f(g(4)) = −5$
<|/S|>
<|A|>
−5
<|/A|>
```

### 6.14.2 Inverse (Linear)

```text
===== seed 1  tokens 103  answer 'f⁻¹(x) = (x + 6)/2'
Swap variables, isolate the input, and invert $f(x) = 2x − 6$.
<|S|>
<|0|> $x = 2y − 6$
<|1|> $x + 6 = 2y$
<|2|> $y = (x + 6)/2$
<|3|> $f⁻¹(x) = (x + 6)/2$
<|/S|>
<|A|>
f⁻¹(x) = (x + 6)/2
<|/A|>

===== seed 2  tokens 101  answer 'f⁻¹(x) = (x − 2)/−2'
Find the inverse function for $f(x) = −2x + 2$.
<|S|>
<|0|> $x = −2y + 2$
<|1|> $x − 2 = −2y$
<|2|> $y = (x − 2)/−2$
<|3|> $f⁻¹(x) = (x − 2)/−2$
<|/S|>
<|A|>
f⁻¹(x) = (x − 2)/−2
<|/A|>
```

### 6.14.3 Inverse (Rational)

```text
===== seed 1  tokens 171  answer 'f⁻¹(z) = (0 − −10z)/(z − 1)'
Determine f⁻¹ for $f(z) = (z)/(z − 10)$?
<|S|>
<|0|> $z = (y)/(y − 10)$
<|1|> $z(y − 10) = y$
<|2|> $zy + −10z = y + 0$
<|3|> $zy − y = 0 − −10z$
<|4|> $y(z − 1) = 0 − −10z$
<|5|> $y = (0 − −10z)/(z − 1)$
<|6|> $f⁻¹(z) = (0 − −10z)/(z − 1)$
<|/S|>
<|A|>
f⁻¹(z) = (0 − −10z)/(z − 1)
<|/A|>

===== seed 2  tokens 173  answer 'f⁻¹(x) = (−6 − −2x)/(x − 1)'
Find the inverse function for $f(x) = (x − 6)/(x − 2)$?
<|S|>
<|0|> $x = (y − 6)/(y − 2)$
<|1|> $x(y − 2) = y − 6$
<|2|> $xy + −2x = y + −6$
<|3|> $xy − y = −6 − −2x$
<|4|> $y(x − 1) = −6 − −2x$
<|5|> $y = (−6 − −2x)/(x − 1)$
<|6|> $f⁻¹(x) = (−6 − −2x)/(x − 1)$
<|/S|>
<|A|>
f⁻¹(x) = (−6 − −2x)/(x − 1)
<|/A|>
```

## 4. Instance and IR

```text
6.14.1  f(t) := a·t + b, g(t) := c·t + d, v    query := f(g(v))    type int
6.14.2  f(t) := a·t + b                       query := f⁻¹(t)     type expr
6.14.3  f(t) := (t + b)/(t + d)               query := f⁻¹(t)     type expr
```

## 5. Tool records

6.14.1 writes `g`'s body with the argument in place of the parameter, and
`f`'s body with that value in place of its parameter: one `print`, no letter
(the letters vary per draw, so the `bind:` lines capture them). 6.14.2 and
6.14.3 swap the variables (`x = f(w)`) and solve for `w` with `sympy.solve`;
the question's letter is one of `x`, `y`, `z`, and `w` is the lane's fixed
name for the swapped input. The inverse is one expression, so the program
prints the one solution (`[0]`) and the lane reads it as `expr`.

### 6.14.1 Function Composition

Largest admitted record of seeds 1-400: seed 4, 105 tokens.

Records: seeds 1, 4 and 340 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 4: the largest admitted op-lane record (T-602)).

```lane
stage: 6.14.1
lane: func_composition
tool: python
type: int
declare: functions=f,g
op: compose_at(m1, m2, m3)
```

```record
stage: 6.14.1
lane: func_composition
seed: 1
source: sampler
tool: python
kind: value
tokens: 88
---
Work out $f(x) = −5x − 1$, $g(x) = x + 5$, $f(g(2))$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((-5 * x - 1).subs(x, (x + 5).subs(x, 2)))
<|/tool|>
<|A|>−36<|/A|><|endoftext|>
```

```record
stage: 6.14.1
lane: func_composition
seed: 340
source: sampler
tool: python
kind: value
tokens: 104
---
Determine the value of $f(y) = −5y + 7$, $g(y) = −5y + 9$, $f(g(−1))$?
<|tool|>python
import sympy
y = sympy.symbols('y')
print(sympy.Lambda(y, -5 * y + 7)(sympy.Lambda(y, -5 * y + 9)(-1)))
<|/tool|>
<|A|>−63<|/A|><|endoftext|>
```

```record
stage: 6.14.1
lane: func_composition
seed: 4
source: sampler
tool: python
kind: value
tokens: 105
---
What is the value of $f(x) = −3x + 3$, $g(x) = −4x − 7$, $f(g(−4))$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Lambda(x, -3 * x + 3)(sympy.Lambda(x, -4 * x - 7)(-4)))
<|/tool|>
<|A|>−24<|/A|><|endoftext|>
```

### 6.14.2 Inverse (Linear)

Largest admitted record of seeds 1-400: seed 23, 99 tokens.

Records: seeds 1, 23 and 340 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 23: the largest admitted op-lane record (T-602)).

```lane
stage: 6.14.2
lane: func_inverse_linear
tool: python
type: expr
read: f⁻¹(x) = $0 => $0
read: f⁻¹(y) = $0 => $0
read: f⁻¹(z) = $0 => $0
declare: functions=f letters=w
op: search('[$]f⁻¹', q) => inverse_function(m2)
op: inverse_function(m1)
```

```record
stage: 6.14.2
lane: func_inverse_linear
seed: 1
source: sampler
tool: python
kind: value
tokens: 92
---
Swap variables, isolate the input, and invert $f(x) = 2x − 6$.
<|tool|>python
import sympy
x, w = sympy.symbols('x w')
print(sympy.solve(sympy.Eq(x, 2 * w - 6), w)[0])
<|/tool|>
<|A|>f⁻¹(x) = (x + 6)/2<|/A|><|endoftext|>
```

```record
stage: 6.14.2
lane: func_inverse_linear
seed: 340
source: sampler
tool: python
kind: value
tokens: 92
---
Solve for the input and write $f⁻¹(y)$ when $f(y) = −2y + 9$.
<|tool|>python
import sympy
w, y = sympy.symbols('w y')
print(sympy.solve(-2 * w + 9 - y, w)[0])
<|/tool|>
<|A|>f⁻¹(y) = (y − 9)/−2<|/A|><|endoftext|>
```

```record
stage: 6.14.2
lane: func_inverse_linear
seed: 23
source: sampler
tool: python
kind: value
tokens: 99
---
Solve for the input and write $f⁻¹(y)$ when $f(y) = −2y + 9$.
<|tool|>python
import sympy
y, w = sympy.symbols('y w')
print(sympy.solve(sympy.Eq(y, -2 * w + 9), w)[0])
<|/tool|>
<|A|>f⁻¹(y) = (y − 9)/−2<|/A|><|endoftext|>
```

### 6.14.3 Inverse (Rational)

Largest admitted record of seeds 1-400: seed 325, 121 tokens.

Records: seeds 1, 2, 5, 7, 9, 325 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.14.3
lane: func_inverse_rational_zero_num_shift func_inverse_rational_general func_inverse_rational_boundary_shift func_inverse_rational_zero_den_shift func_inverse_rational_negative_shift
tool: python
type: expr
read: f⁻¹(x) = $0 => $0
read: f⁻¹(y) = $0 => $0
read: f⁻¹(z) = $0 => $0
declare: functions=f letters=w
op: search('[$]f⁻¹', q) => inverse_function(m2)
op: inverse_function(m1)
```

```record
stage: 6.14.3
lane: func_inverse_rational_zero_num_shift
seed: 1
source: sampler
tool: python
kind: value
tokens: 98
---
Determine f⁻¹ for $f(z) = (z)/(z − 10)$?
<|tool|>python
import sympy
z, w = sympy.symbols('z w')
print(sympy.solve(sympy.Eq(z, w / (w - 10)), w)[0])
<|/tool|>
<|A|>f⁻¹(z) = (0 − −10z)/(z − 1)<|/A|><|endoftext|>
```

```record
stage: 6.14.3
lane: func_inverse_rational_general
seed: 2
source: sampler
tool: python
kind: value
tokens: 103
---
Find the inverse function for $f(x) = (x − 6)/(x − 2)$?
<|tool|>python
import sympy
x, w = sympy.symbols('x w')
print(sympy.solve(sympy.Eq(x, (w - 6) / (w - 2)), w)[0])
<|/tool|>
<|A|>f⁻¹(x) = (−6 − −2x)/(x − 1)<|/A|><|endoftext|>
```

```record
stage: 6.14.3
lane: func_inverse_rational_boundary_shift
seed: 5
source: sampler
tool: python
kind: value
tokens: 109
---
Find the inverse of $f(y) = (y + 99)/(y + 1,000)$?
<|tool|>python
import sympy
w, y = sympy.symbols('w y')
print(sympy.solve((w + 99) / (w + 1000) - y, w)[0])
<|/tool|>
<|A|>f⁻¹(y) = (99 − 1,000y)/(y − 1)<|/A|><|endoftext|>
```

```record
stage: 6.14.3
lane: func_inverse_rational_zero_den_shift
seed: 7
source: sampler
tool: python
kind: value
tokens: 99
---
Write f⁻¹ for $f(x) = (x + 10)/(x)$?
<|tool|>python
import sympy
x, w = sympy.symbols('x w')
print(sympy.solve(sympy.Eq(x, (w + 10) / w), w)[0])
<|/tool|>
<|A|>f⁻¹(x) = (10 − 0x)/(x − 1)<|/A|><|endoftext|>
```

```record
stage: 6.14.3
lane: func_inverse_rational_negative_shift
seed: 9
source: sampler
tool: python
kind: value
tokens: 101
---
Solve for the inverse of $f(z) = (z − 9)/(z − 10)$?
<|tool|>python
import sympy
w, z = sympy.symbols('w z')
print(sympy.solve((w - 9) / (w - 10) - z, w)[0])
<|/tool|>
<|A|>f⁻¹(z) = (−9 − −10z)/(z − 1)<|/A|><|endoftext|>
```

```record
stage: 6.14.3
lane: func_inverse_rational_boundary_shift
seed: 325
source: sampler
tool: python
kind: value
tokens: 121
---
Write f⁻¹ for $f(x) = (x − 100)/(x + 1,000)$?
<|tool|>python
import sympy
x, w = sympy.symbols('x w')
print(sympy.solve(sympy.Eq(x, (w - 100) / (w + 1000)), w)[0])
<|/tool|>
<|A|>f⁻¹(x) = (−100 − 1,000x)/(x − 1)<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | the bodies' written shapes (and the letter, 6.14.2-6.14.3) |
| slot values | the coefficients, constants and the argument, with signs |
| names | 6.14.1 none; 6.14.2-6.14.3 the question's letter and `w` |
| output | an `int` (6.14.1), a sympy expression (6.14.2, 6.14.3) |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **A simplified inverse.** The DSL writes `f⁻¹(z) = (0 − −10z)/(z − 1)` and `(10 − 0x)/(x − 1)`: a zero term and a double sign. The sibling writes the reduced form `10z/(z − 1)`. The comparator reads by value, so this blocks nothing. | 6.14.3 seed 1 `f(z) = (z)/(z − 10)` → `f⁻¹(z) = (0 − −10z)/(z − 1)`; seed 7 `f(x) = (x + 10)/(x)` → `(10 − 0x)/(x − 1)` | no |

## 9. Conventions

- **U-1. `w` is the swapped input.** "Swap the variables" is the stage's
  method, and it needs a second name. `w` never occurs in these questions
  (letters `x`, `y`, `z`).

## 10. Open questions for the maintainer

None.

## 11. Not verified

- Lint and admission results: see the L6B leaf report (gates file
  `/tmp/claude-1000/b26/gates/L6B.md`); this file does not restate a count that can go stale.
