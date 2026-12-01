# Trace family: algebra.slope_linear

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L5 of the bands 2-6 build); 5.10.3 and 5.10.4 redone at v2.3 (2026-09-27, leaf LET: the letter slot). The lint and admission results are in the LET leaf report.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Authors: L5, LET. Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family covers slope and line equations. Three substages have records:
5.10.1 (the slope through two points), 5.10.3 (the line through a point with
a slope, in the question's two letters) and 5.10.4 (two lines classified by
their slopes). 5.10.2 is `beside`: the question does not say which letter is
the dependent variable, and the generator always picks the second (§8 B-1).
Two lanes are `none` for a reason that no letter slot removes: 5.10.3's
slope-0 lane copies the stated y value (§8 B-6), and 5.10.4's
two-horizontal-lines lane always answers parallel and never names the
independent letter (§8 B-7).

## 1. Substages covered

All four substages of `src/olympiad_data/generators/algebra/slope_linear.py`.

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 5.10.1 | Slope From Points | `slope_from_points` (`SlopeFromPointsGenerator`, `slope_linear.py:108`) | slope through two points; one lane |
| 5.10.2 | Slope-Intercept Form | `slope_intercept_form` (`SlopeInterceptFormGenerator`, `slope_linear.py:182`) | standard form to slope-intercept form; one lane |
| 5.10.3 | Write Line Equation | `write_line_equation` (`WriteEquationGenerator`, `slope_linear.py:282`) | the line through a point with a slope, as `<y> = m<x> + b` |
| 5.10.4 | Parallel/Perpendicular | `parallel_perpendicular` (`ParallelPerpendicularGenerator`, `slope_linear.py:394`) | two lines classified parallel, perpendicular or neither |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/slope_linear.py
stage | lane | tool | status | note
5.10.1 | slope_from_points | python | record | 399/400 admitted, 93 distinct answers; degenerate: structural copies 1/400 (§8 B-2)
5.10.2 | slope_intercept_form | python | beside | §8 B-1: the question never names the dependent variable, and the generator always solves for the second letter (seed 1 `$9G + 3p = −16$` → `p = …`)
5.10.3 | write_line_integer_negative | python | record | 70/70 admitted, 70 distinct answers; the question's two letters by the v2.3 letter slot (§9 N-1)
5.10.3 | write_line_integer_positive | python | record | 72/79 admitted, 72 distinct answers; the question's two letters by the v2.3 letter slot (§9 N-1); degenerate: a point on the vertical axis copies the intercept 7/79 (§8 B-5)
5.10.3 | write_line_zero_intercept | python | record | 69/73 admitted, 69 distinct answers; the question's two letters by the v2.3 letter slot (§9 N-1); degenerate: a point on the vertical axis copies the intercept 4/73 (§8 B-5)
5.10.3 | write_line_fractional | python | record | 58/65 admitted, 58 distinct answers; the question's two letters by the v2.3 letter slot (§9 N-1); degenerate: a point on the vertical axis copies the intercept 7/65 (§8 B-5)
5.10.3 | write_line_zero_slope | python | none | §6.2 a copy no sibling can fix: slope 0 makes the answer `<y> = y0`, the number the question states (seed 9 `$(3, −2)$` with slope $0$ → `z = −2`); every slope-0 line through a stated point has this answer (§8 B-6)
5.10.3 | write_line_boundary_point | python | record | 39/47 admitted, 39 distinct answers; the question's two letters by the v2.3 letter slot (§9 N-1); degenerate: a point on the vertical axis copies the intercept 8/47 (§8 B-5)
5.10.4 | parallel_zero_slope | python | none | §6.2 a constant no sibling can fix: both lines are horizontal, so every draw answers parallel (70/70); and the question names only the dependent letter (seed 1 `$G = −5$ and $G = 7$`), so no program can take a slope in a letter the question writes (L93, §8 B-7)
5.10.4 | parallel_positive | python | record | 79/79 admitted, 1 distinct answer: the lane is the relation and the question does not show it (the stage's record lanes answer parallel 79, perpendicular 131, neither 120 of 330); one template per pair of line shapes (§5, §9 N-2)
5.10.4 | neither_close_slope | python | record | 73/73 admitted, 1 distinct answer: the lane is the relation and the question does not show it (the stage's record lanes answer parallel 79, perpendicular 131, neither 120 of 330); one template per pair of line shapes (§5, §9 N-2)
5.10.4 | perpendicular_integer | python | record | 65/65 admitted, 1 distinct answer: the lane is the relation and the question does not show it (the stage's record lanes answer parallel 79, perpendicular 131, neither 120 of 330); one template per pair of line shapes (§5, §9 N-2)
5.10.4 | perpendicular_fractional | python | record | 66/66 admitted, 1 distinct answer: the lane is the relation and the question does not show it (the stage's record lanes answer parallel 79, perpendicular 131, neither 120 of 330); one template per pair of line shapes (§5, §9 N-2)
5.10.4 | neither_boundary_intercepts | python | record | 47/47 admitted, 1 distinct answer: the lane is the relation and the question does not show it (the stage's record lanes answer parallel 79, perpendicular 131, neither 120 of 330); one template per pair of line shapes (§5, §9 N-2)
```

## 2. Tool

`python` for every lane. Band 5 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 5.10.1 Slope From Points

```text
===== seed 1  tokens 93  answer '−1'
Determine the rate of change from $(−6, −8)$ with $(8, −22)$?
<|S|>
<|0|> $m = (−22 − (−8))/(8 − (−6))$
<|1|> $\Delta y = −14, \Delta x = 14$
<|2|> $m = −14/14$
<|3|> $m = −1$
<|/S|>
<|A|>
−1
<|/A|>

===== seed 2  tokens 79  answer '1'
Find the slope determined by $(−9, −8)$ and $(−8, −7)$?
<|S|>
<|0|> $m = (−7 − (−8))/(−8 − (−9))$
<|1|> $\Delta y = 1, \Delta x = 1$
<|2|> $m = 1/1$
<|/S|>
<|A|>
1
<|/A|>
```

### 5.10.2 Slope-Intercept Form

```text
===== seed 1  tokens 84  answer 'p = −3G − 16/3'
Change $9G + 3p = −16$ to slope-intercept form?
<|S|>
<|0|> $3p = −16 − 9G$
<|1|> $p = (−16 − 9G)/3$
<|2|> $p = −3G − 16/3$
<|/S|>
<|A|>
p = −3G − 16/3
<|/A|>

===== seed 2  tokens 62  answer 'v = 7U − 15'
Transform $−7U + v = −15$ into slope-intercept form?
<|S|>
<|0|> $v = −15 + 7U$
<|1|> $v = 7U − 15$
<|/S|>
<|A|>
v = 7U − 15
<|/A|>
```

### 5.10.3 Write Line Equation

```text
===== seed 1  tokens 138  answer 'υ = −10r − 2'
Determine the linear equation passing through $(−6, 58)$ and slope $−10$ giving $υ$ as a function of $r$?
<|S|>
<|0|> $58 = −10(−6) + b_0$
<|1|> $58 = 60 + b_0$
<|2|> $b_0 = 58 − 60$
<|3|> $b_0 = −2$
<|4|> $υ = −10r − 2$
<|5|> $58 = −10(−6) − 2$
<|/S|>
<|A|>
υ = −10r − 2
<|/A|>

===== seed 2  tokens 122  answer 'P = x + 1'
Write the equation through $(−6, −5)$ using slope $1$ expressing $P$ in terms of $x$?
<|S|>
<|0|> $−5 = 1(−6) + b_0$
<|1|> $−5 = −6 + b_0$
<|2|> $b_0 = −5 − (−6)$
<|3|> $b_0 = 1$
<|4|> $P = x + 1$
<|5|> $−5 = 1(−6) + 1$
<|/S|>
<|A|>
P = x + 1
<|/A|>
```

### 5.10.4 Parallel/Perpendicular

```text
===== seed 1  tokens 68  answer 'parallel'
Choose the relation for $G = −5$ and $G = 7$ among parallel, perpendicular, and neither?
<|S|>
<|0|> $m_1 = 0$
<|1|> $m_2 = 0$
<|2|> $m_1 = m_2 → parallel$
<|/S|>
<|A|>
parallel
<|/A|>

===== seed 2  tokens 81  answer 'parallel'
Classify the pair $k = −3/2l$ and $k = −3/2l − 2$ as parallel, perpendicular, or neither?
<|S|>
<|0|> $m_1 = −3/2$
<|1|> $m_2 = −3/2$
<|2|> $m_1 = m_2 → parallel$
<|/S|>
<|A|>
parallel
<|/A|>
```


## 4. Instance and IR

```text
5.10.1  P1 := (x1, y1), P2 := (x2, y2)      query := (y2 − y1)/(x2 − x1)    type rational
5.10.2  a·u + b·w = c, dependent w           query := solve(eq, w)            type expr
5.10.3  point (x0, y0), slope m, letters u, w query := w = m·u + (y0 − m·x0)  type expr
5.10.4  two lines in letters u, w            query := parallel | perpendicular | neither
```

The generators draw the letters per draw from 68 (5.10.2-5.10.4) and the
numbers per lane (class lines in §1).

## 5. Tool records

5.10.1 prints the slope, `Fraction(y2 - y1, x2 - x1)`, from the two points
the question writes, in their order. It is the definition of the slope, a
quotient of two integers, so `Fraction` (STYLE.md §4.3). One `bind:` line
covers every draw. The substage 5.10.2 has one beside exemplar (§8 B-1).

5.10.3 prints the line in point-slope form, `sympy.Eq(<y>, m * (<x> - x0) + y0)`,
from the stated point and slope; sympy expands it to slope-intercept form,
which is the DSL answer. The two letters come from the question by the v2.3
letter slot (§9 N-1). One template per number shape: an integer or a
fraction slope, and an integer or a fraction y0. A fraction y0 with an
integer slope does not occur (y0 = m·x0 + b with integer x0 and b), so the
block has three templates, each with two bind lines for the two ways the
question names the letters. A point with x0 = 0 is `degenerate`: the
intercept is then the stated y0 (§8 B-5).

5.10.4 states both lines' right-hand sides as sympy expressions in the
question's independent letter and reads each slope with `.coeff`; the print
is the three-way verdict over the DSL's labels (STYLE.md §4.4). The block has
one template per pair of line shapes (§9 N-2).

### 5.10.1 Slope From Points

Largest admitted record of seeds 1-400: seed 56, 65 tokens.

```lane
stage: 5.10.1
lane: slope_from_points
tool: python
type: rational
degenerate: search(r'\$\(1, [−-]?[\d,.]+\)\$[^$]*\$\(0, 0\)\$', q) or search(r'\$\([−-]1, 0\)\$[^$]*\$\(0, [−-]?[\d,.]+\)\$', q)
op: slope(n1, n2, n3, n4)
```

```record
stage: 5.10.1
lane: slope_from_points
seed: 56
source: sampler
tool: python
kind: value
tokens: 65
---
Determine the rate of change from $(7, 5)$ and the point $(−10, 10)$?
<|tool|>python
import sympy
print(sympy.Rational(10 - 5, -10 - 7))
<|/tool|>
<|A|>−5/17<|/A|><|endoftext|>
```

### 5.10.2 Slope-Intercept Form

```lane
stage: 5.10.2
lane: slope_intercept_form
tool: python
op: slope_intercept(m1, v2)
```

```record
stage: 5.10.2
lane: slope_intercept_form
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: the question names the dependent variable, and the sibling fixes the letters x, y (§9 N-1)
tokens: 105
---
Change $9x + 3y = −16$ to slope-intercept form with $y$ in terms of $x$?
<|tool|>python
import sympy
y, x = sympy.symbols('y x')
print(sympy.Eq(y, sympy.solve(sympy.Eq(9 * x + 3 * y, -16), y)[0]))
<|/tool|>
<|A|>y = −3x − 16/3<|/A|><|endoftext|>
```

### 5.10.3 Write Line Equation

Largest admitted record of seeds 1-400: seed 365, 151 tokens.

```lane
stage: 5.10.3
lane: write_line_boundary_point write_line_fractional write_line_integer_negative write_line_integer_positive write_line_zero_intercept
tool: python
type: lexpr
degenerate: n[0] == 0
declare: pairs=tuple
op: search(r'\$\([−-]?[\d,]+, [−-]?[\d,]+\)\$[^$]*\$[−-]?[\d,]+\$[^$]*\$[^\W\d_]\$[^$]*\$[^\W\d_]\$', q) => line_point_slope(m1, m2, v1, v2)
op: search(r'\$\([−-]?[\d,]+, [−-]?[\d,]+\)\$[^$]*\$[−-]?[\d,]+\$[^$]*\$[^\W\d_] = m[^\W\d_] \+ b\$', q) => line_point_slope(m1, m2, v1, v3)
op: search(r'\$\([−-]?[\d,]+, [−-]?[\d,]+\)\$[^$]*\$[−-]?[\d,]+/[\d,]+\$[^$]*\$[^\W\d_]\$[^$]*\$[^\W\d_]\$', q) => line_point_slope(m1, m2, v1, v2)
op: search(r'\$\([−-]?[\d,]+, [−-]?[\d,]+\)\$[^$]*\$[−-]?[\d,]+/[\d,]+\$[^$]*\$[^\W\d_] = m[^\W\d_] \+ b\$', q) => line_point_slope(m1, m2, v1, v3)
op: search(r'\$\([−-]?[\d,]+, [−-]?[\d,]+/[\d,]+\)\$[^$]*\$[−-]?[\d,]+/[\d,]+\$[^$]*\$[^\W\d_]\$[^$]*\$[^\W\d_]\$', q) => line_point_slope(m1, m2, v1, v2)
op: search(r'\$\([−-]?[\d,]+, [−-]?[\d,]+/[\d,]+\)\$[^$]*\$[−-]?[\d,]+/[\d,]+\$[^$]*\$[^\W\d_] = m[^\W\d_] \+ b\$', q) => line_point_slope(m1, m2, v1, v3)
```

```record
stage: 5.10.3
lane: write_line_integer_negative
seed: 1
source: sampler
tool: python
kind: value
tokens: 111
---
Determine the linear equation passing through $(−6, 58)$ and slope $−10$ giving $υ$ as a function of $r$?
<|tool|>python
import sympy
υ, r = sympy.symbols('υ r')
x0, y0, m = (-6, 58, -10)
print(sympy.Eq(υ, m * r + y0 - m * x0))
<|/tool|>
<|A|>υ = −10r − 2<|/A|><|endoftext|>
```

```record
stage: 5.10.3
lane: write_line_integer_negative
seed: 4
source: sampler
tool: python
kind: value
tokens: 111
---
Write the equation that passes through $(−5, 17)$ and slope $−3$ in the form $v = mρ + b$?
<|tool|>python
import sympy
v, ρ = sympy.symbols('v ρ')
x0, y0, m = (-5, 17, -3)
print(sympy.Eq(v, m * ρ + y0 - m * x0))
<|/tool|>
<|A|>v = −3ρ + 2<|/A|><|endoftext|>
```

```record
stage: 5.10.3
lane: write_line_boundary_point
seed: 19
source: sampler
tool: python
kind: value
tokens: 139
---
Find the line passing through $(−99, 195)$ with slope $−5/3$ expressing $α$ in terms of $B$?
<|tool|>python
import sympy
α, B = sympy.symbols('α B')
x0, y0, m = (-99, 195, sympy.Rational(-5, 3))
print(sympy.Eq(α, sympy.solve(sympy.Eq(α - y0, m * (B - x0)), α)[0]))
<|/tool|>
<|A|>α = −5/3B + 30<|/A|><|endoftext|>
```

```record
stage: 5.10.3
lane: write_line_zero_intercept
seed: 56
source: sampler
tool: python
kind: value
tokens: 120
---
Determine the linear equation using the point $(8, −20)$ whose slope is $−5/2$ in slope-intercept form $δ = mO + b$?
<|tool|>python
import sympy
δ, O = sympy.symbols('δ O')
x0, y0, m = (8, -20, sympy.Rational(-5, 2))
print(sympy.Eq(δ, m * O + y0 - m * x0))
<|/tool|>
<|A|>δ = −5/2O<|/A|><|endoftext|>
```

```record
stage: 5.10.3
lane: write_line_zero_intercept
seed: 10
source: sampler
tool: python
kind: value
tokens: 126
---
Give an equation containing $(7, −35/2)$ if the slope is $−5/2$ giving $C$ as a function of $c$?
<|tool|>python
import sympy
C, c = sympy.symbols('C c')
x0, y0, m = (7, sympy.Rational(-35, 2), sympy.Rational(-5, 2))
print(sympy.Eq(C, m * c + y0 - m * x0))
<|/tool|>
<|A|>C = −5/2c<|/A|><|endoftext|>
```

```record
stage: 5.10.3
lane: write_line_zero_intercept
seed: 5
source: sampler
tool: python
kind: value
tokens: 135
---
Find the line containing $(3, −3/4)$ using slope $−1/4$ as $μ = me + b$?
<|tool|>python
import sympy
μ, e = sympy.symbols('μ e')
x0, y0, m = (3, sympy.Rational(-3, 4), sympy.Rational(-1, 4))
print(sympy.Eq(μ, sympy.solve(sympy.Eq(μ - y0, m * (e - x0)), μ)[0]))
<|/tool|>
<|A|>μ = −1/4e<|/A|><|endoftext|>
```

```record
stage: 5.10.3
lane: write_line_boundary_point
seed: 38
source: sampler
tool: python
kind: value
tokens: 136
---
Give the line equation using the point $(−99, −267/2)$ if the slope is $1/2$ expressing $μ$ in terms of $W$?
<|tool|>python
import sympy
μ, W = sympy.symbols('μ W')
x0, y0, m = (-99, sympy.Rational(-267, 2), sympy.Rational(1, 2))
print(sympy.Eq(μ, m * W + y0 - m * x0))
<|/tool|>
<|A|>μ = 1/2W − 84<|/A|><|endoftext|>
```

```record
stage: 5.10.3
lane: write_line_integer_positive
seed: 2
source: sampler
tool: python
kind: value
tokens: 116
---
Write the equation through $(−6, −5)$ using slope $1$ expressing $P$ in terms of $x$?
<|tool|>python
import sympy
P, x = sympy.symbols('P x')
x0, y0, m = (-6, -5, 1)
print(sympy.Eq(P, sympy.solve(sympy.Eq(P - y0, m * (x - x0)), P)[0]))
<|/tool|>
<|A|>P = x + 1<|/A|><|endoftext|>
```

```record
stage: 5.10.3
lane: write_line_fractional
seed: 13
source: sampler
tool: python
kind: value
tokens: 128
---
Write a line passing through $(−1, −21/4)$ whose slope is $−3/4$ as $z = mE + b$?
<|tool|>python
import sympy
z, E = sympy.symbols('z E')
x0, y0, m = (-1, sympy.Rational(-21, 4), sympy.Rational(-3, 4))
print(sympy.Eq(z, m * E + y0 - m * x0))
<|/tool|>
<|A|>z = −3/4E − 6<|/A|><|endoftext|>
```

```record
stage: 5.10.3
lane: write_line_boundary_point
seed: 365
source: sampler
tool: python
kind: value
tokens: 151
---
Determine the linear equation that passes through $(−10, −49/2)$ with slope $−1/4$ giving $ω$ as a function of $A$?
<|tool|>python
import sympy
ω, A = sympy.symbols('ω A')
x0, y0, m = (-10, sympy.Rational(-49, 2), sympy.Rational(-1, 4))
print(sympy.Eq(ω, sympy.solve(sympy.Eq(ω - y0, m * (A - x0)), ω)[0]))
<|/tool|>
<|A|>ω = −1/4A − 27<|/A|><|endoftext|>
```

### 5.10.4 Parallel/Perpendicular

Largest admitted record of seeds 1-400: seed 103, 156 tokens.

```lane
stage: 5.10.4
lane: neither_boundary_intercepts neither_close_slope parallel_positive perpendicular_fractional perpendicular_integer
tool: python
type: label
op: line_relation(m1, m2)
```

```record
stage: 5.10.4
lane: parallel_positive
seed: 2
source: sampler
tool: python
kind: value
tokens: 137
---
Classify the pair $k = −3/2l$ and $k = −3/2l − 2$ as parallel, perpendicular, or neither?
<|tool|>python
import sympy
l = sympy.symbols('l')
m1 = (sympy.Rational(-3, 2) * l).coeff(l)
m2 = (sympy.Rational(-3, 2) * l - 2).coeff(l)
print('parallel' if m1 == m2 else 'perpendicular' if m1 * m2 == -1 else 'neither')
<|/tool|>
<|A|>parallel<|/A|><|endoftext|>
```

```record
stage: 5.10.4
lane: neither_close_slope
seed: 5
source: sampler
tool: python
kind: value
tokens: 135
---
Classify $T = −5/3G − 7$ and $T = −2G − 3$ using parallel/perpendicular/neither?
<|tool|>python
import sympy
G = sympy.symbols('G')
m1 = sympy.diff(sympy.Rational(-5, 3) * G - 7, G)
m2 = sympy.diff(-2 * G - 3, G)
print('parallel' if m1 == m2 else 'perpendicular' if m1 * m2 == -1 else 'neither')
<|/tool|>
<|A|>neither<|/A|><|endoftext|>
```

```record
stage: 5.10.4
lane: neither_close_slope
seed: 6
source: sampler
tool: python
kind: value
tokens: 139
---
Identify the relationship between $ν = −3k + 7$ and $ν = −10/3k + 3$ using parallel/perpendicular/neither?
<|tool|>python
import sympy
k = sympy.symbols('k')
m1 = sympy.diff(-3 * k + 7, k)
m2 = sympy.diff(sympy.Rational(-10, 3) * k + 3, k)
print('parallel' if m1 == m2 else 'perpendicular' if m1 * m2 == -1 else 'neither')
<|/tool|>
<|A|>neither<|/A|><|endoftext|>
```

```record
stage: 5.10.4
lane: perpendicular_integer
seed: 7
source: sampler
tool: python
kind: value
tokens: 117
---
State the relationship between $Y = −t + 3$ and $Y = t − 7$ as parallel, perpendicular, or neither?
<|tool|>python
import sympy
t = sympy.symbols('t')
m1 = sympy.diff(-t + 3, t)
m2 = sympy.diff(t - 7, t)
print('parallel' if m1 == m2 else 'perpendicular' if m1 * m2 == -1 else 'neither')
<|/tool|>
<|A|>perpendicular<|/A|><|endoftext|>
```

```record
stage: 5.10.4
lane: perpendicular_fractional
seed: 11
source: sampler
tool: python
kind: value
tokens: 145
---
Choose the relation for $η = −2/3κ + 8$ and $η = 3/2κ + 7$ using parallel/perpendicular/neither?
<|tool|>python
import sympy
κ = sympy.symbols('κ')
m1 = (sympy.Rational(-2, 3) * κ + 8).coeff(κ)
m2 = (sympy.Rational(3, 2) * κ + 7).coeff(κ)
print('parallel' if m1 == m2 else 'perpendicular' if m1 * m2 == -1 else 'neither')
<|/tool|>
<|A|>perpendicular<|/A|><|endoftext|>
```

```record
stage: 5.10.4
lane: perpendicular_fractional
seed: 12
source: sampler
tool: python
kind: value
tokens: 116
---
Classify $ω = I + 4$ and $ω = −I − 8$ using parallel/perpendicular/neither?
<|tool|>python
import sympy
I = sympy.symbols('I')
m1 = sympy.LC(I + 4, I)
m2 = sympy.LC(-I - 8, I)
print('parallel' if m1 == m2 else 'perpendicular' if m1 * m2 == -1 else 'neither')
<|/tool|>
<|A|>perpendicular<|/A|><|endoftext|>
```

```record
stage: 5.10.4
lane: neither_boundary_intercepts
seed: 19
source: sampler
tool: python
kind: value
tokens: 123
---
Classify $χ = −1/3f$ and $χ = 100$ among parallel, perpendicular, and neither?
<|tool|>python
import sympy
f = sympy.symbols('f')
m1 = sympy.diff(sympy.Rational(-1, 3) * f, f)
m2 = sympy.diff(100, f)
print('parallel' if m1 == m2 else 'perpendicular' if m1 * m2 == -1 else 'neither')
<|/tool|>
<|A|>neither<|/A|><|endoftext|>
```

```record
stage: 5.10.4
lane: neither_boundary_intercepts
seed: 20
source: sampler
tool: python
kind: value
tokens: 110
---
Compare $H = t + 9$ and $H = −99$ as parallel, perpendicular, or neither?
<|tool|>python
import sympy
t = sympy.symbols('t')
m1 = sympy.diff(t + 9, t)
m2 = sympy.diff(-99, t)
print('parallel' if m1 == m2 else 'perpendicular' if m1 * m2 == -1 else 'neither')
<|/tool|>
<|A|>neither<|/A|><|endoftext|>
```

```record
stage: 5.10.4
lane: neither_boundary_intercepts
seed: 38
source: sampler
tool: python
kind: value
tokens: 152
---
Label the pair $γ = −1/2β − 100$ and $γ = 1/2β + 100$ as either parallel, perpendicular, or neither?
<|tool|>python
import sympy
β = sympy.symbols('β')
m1 = (sympy.Rational(-1, 2) * β - 100).coeff(β)
m2 = (sympy.Rational(1, 2) * β + 100).coeff(β)
print('parallel' if m1 == m2 else 'perpendicular' if m1 * m2 == -1 else 'neither')
<|/tool|>
<|A|>neither<|/A|><|endoftext|>
```

```record
stage: 5.10.4
lane: neither_boundary_intercepts
seed: 103
source: sampler
tool: python
kind: value
tokens: 156
---
Classify the pair $B = −1/3ι − 99$ and $B = 2/3ι + 10$ as parallel, perpendicular, or neither?
<|tool|>python
import sympy
ι = sympy.symbols('ι')
m1 = sympy.LC(sympy.Rational(-1, 3) * ι - 99, ι)
m2 = sympy.LC(sympy.Rational(2, 3) * ι + 10, ι)
print('parallel' if m1 == m2 else 'perpendicular' if m1 * m2 == -1 else 'neither')
<|/tool|>
<|A|>neither<|/A|><|endoftext|>
```


## 6. Contract check

5.10.1: the question states both points in order; the program is the slope's
definition over them. No hidden choice. 5.10.2 (old stage): the target letter
is a hidden choice, which is §8 B-1; the beside exemplar states it.

5.10.3: the question states the point, the slope and both letters, and the
form clause says which letter is the dependent one ("giving $υ$ as a function
of $r$", "in the form $v = mρ + b$"). The bind line that matches the form
clause picks the letters; the number shape picks the template. No hidden
choice.

5.10.4: the question states both lines; the line shapes pick the template. The
verdict's three branches are in every program (STYLE.md §4.4), so two
instances with different verdicts differ only in literals.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **The question names the dependent variable.** "Change $9G + 3p = −16$ to slope-intercept form" has two answers, `p = −3G − 16/3` and `G = −p/3 − 16/9`; the generator always gives the second letter. The sibling asks "with $y$ in terms of $x$". Its letters can be the drawn ones: the v2.3 letter slot states them (§9 N-1); the exemplar uses `x`, `y`. | seed 1 `$9G + 3p = −16$` → `p = −3G − 16/3`; seed 2 in §3; 368 letter sets in 400 draws | **yes**: `beside`, cause UNGROUNDED |
| B-2 | **No structural copy.** `$(1, y)$` with `$(0, 0)$` gives the slope `y`, a number the question writes. | 5.10.1, 1/400 draws: seed 96 `$(1, 2)$ paired with $(0, 0)$` → 2. Admission drops it (`degenerate:`). | no |
| B-3 | Closed at v2.3. It asked for a name the template can state: 5.10.3's answer is an equation in the question's letters, and 5.10.4's program writes both lines in them. The v2.3 letter slot states them (§9 N-1). | 5.10.3 seed 1 `υ = −10r − 2`; 5.10.4 seed 2 `$k = −3/2l$ and $k = −3/2l − 2$` | no |
| B-4 | 5.10.3 writes a slope `−1/4` times a letter as `−1/4e`, and a zero intercept is dropped (`μ = −1/4e`). The sibling writes `−(1/4)e` or `−e/4`. | 5.10.3 seed 5 | no (DSL notation) |
| B-5 | **No structural copy.** A point on the vertical axis, `$(0, y0)$`, makes the intercept the stated y0, so the answer is the stated slope and y0 in the form `<y> = m<x> + y0`. | 5.10.3 seed 20 `$(0, 72)$ … slope $5$` → `R = 5o + 72`; 26/334 draws of the record lanes in seeds 1-400. Admission drops them (`degenerate: n[0] == 0`). | no |
| B-6 | **A slope-0 line has nothing to compute.** Its answer is `<y> = y0`, the y value the question states, at every draw. No sibling fixes this without a different question. | 5.10.3 seed 9 `$(3, −2)$ with slope $0$` → `z = −2`; 66/66 draws of `write_line_zero_slope` in seeds 1-400 | **yes**: `none` |
| B-7 | **Two horizontal lines are always parallel, and the question names no independent letter.** Every draw answers parallel, and `$G = −5$ and $G = 7$` writes only the dependent letter, so a program has no question letter to take a slope in (L93). | 5.10.4 seed 1; 70/70 draws of `parallel_zero_slope` in seeds 1-400 answer parallel | **yes**: `none` |

## 9. Conventions

- **N-1. The program names each symbol by the question's letter (STYLE.md
  v2.3 §8.4.3).** A letter slot `%k` is bound to `vN`, the N-th letter of the
  question's `$...$` spans, repeats counted. In 5.10.3 the dependent letter is
  always `v1`; the independent letter is `v2` when the question says "$υ$ as a
  function of $r$" and `v3` when it says "the form $v = mρ + b$" (`m` is `v2`
  there; the generator never draws `m` or `b`). In 5.10.4 the independent
  letter is `v2`, the letter after line 1's dependent letter. L93 checks that
  every declared symbol is a letter the question writes. At v2.2 these lanes
  were `none` because a template had no letter slot; the rejected
  alternatives (fixed letters `x`, `y`; one lane block per letter set) are
  recorded in STYLE.md §13 v2.3.
- **N-2. 5.10.4 has one template per pair of line shapes.** A line's
  right-hand side has one of nine shapes (a constant; the letter, alone or
  with an intercept; minus the letter, alone or with one; an integer or a
  fraction times the letter, alone or with one). Line 1 is never a constant,
  so the shape table has 8 × 9 = 72 pairs. Two pairs cannot occur, and the
  block has the other 70 templates (W2C, 2026-09-28): `x` with `x` and `−x`
  with `−x`, both lines without an intercept. Equal slopes are parallel only
  (`neither` redraws while `m2 == m1`, `slope_linear.py:445-446`; a
  perpendicular slope of 1 is −1 and of −1 is 1, `:442`), and a parallel
  pair redraws while `b2 == b1` (`:455-456`), so two lines with slope 1, or
  two with slope −1, never both have intercept 0. The other 70 all occur:
  a scan of the generator over seeds 1-3,000,000 (2,501,085 draws of the
  five record lanes, 0 unbound) reaches every one, and the seven rarest
  (both intercepts 0) first occur at seeds 22305 (`$I = ρ$ and $I = −ρ$`),
  19492 (`$G = u$ and $G = −5u$`), 12028 (`$χ = −δ$ and $χ = −2δ$`), 11126
  (`$ν = −2c$ and $ν = −c$`), 103865 (`$w = 5/3T$ and $w = T$`), 25475
  (`$X = −3/2Z$ and $X = −Z$`) and 23705 (`$υ = 1/3c$ and $υ = −3c$`); at
  each the training draw fills the template and the program prints the DSL
  answer. The templates differ only in how each line is
  written, which is the case STYLE.md §4.4 allows a second template for
  ("where the question's own expression changes shape"). 50 of the 70 fire in
  seeds 1-1200 and 63 in 1-10,000. A slope-only program is not possible: every question number
  must reach the program (L30), so the intercepts are stated too. The block
  was generated from the shape table by a script; a check over seeds 1-1200
  compared each filled right-hand side with the question's (sympy
  difference 0 at 1000 of 1000 draws), because the verdict alone cannot see a
  wrong intercept or sign.

## 10. Open questions for the maintainer

1. 5.10.4's program is a three-way verdict over the labels the question lists
   (`print('parallel' if … else 'perpendicular' if … else 'neither')`,
   STYLE.md §4.4). Is that acceptable, or is it a VERDICT-TELL risk because
   the query lists them? The records exist now; this question decides whether
   they stay.

## 11. Not verified

- The 5.10.2 beside exemplar is my design; no sibling generator exists.
- 20 of the 70 templates of 5.10.4 fire at no seed in 1-1200, and 7 at no
  seed in 1-10,000. Every one fires in 1-3,000,000 (§9 N-2); the lint and
  admission runs (seeds 1-1200) do not run the other 20, and the seven
  rarest were run once each, at the seeds §9 N-2 names.
- Lint and admission results: see the LET leaf report (gates file
  `/tmp/claude-1000/b26/gates/LET.md`); this file does not restate a count
  that can go stale.
