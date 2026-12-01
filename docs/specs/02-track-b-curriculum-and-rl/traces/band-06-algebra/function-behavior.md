# Trace family: algebra.function_behavior (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build). The lint and admission results are in the L6B leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6B. Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200; the bind lines were also checked on seeds 1-8000).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family reads features of a quadratic (6.17.1: axis, vertex,
intercepts, range), of a transformed function (6.17.2) and of a rational
function (6.17.3: asymptotes, domain restriction, hole). Each program states
the function and computes the feature from its definition with sympy.

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/function_behavior.py`.

| id | name | generator |
|---|---|---|
| 6.17.1 | Quadratic Features | `quadratic_features` (`QuadraticFeaturesGenerator`, `function_behavior.py:216`) |
| 6.17.2 | Function Transformations | `function_transformations` (`FunctionTransformationsGenerator`, `function_behavior.py:321`) |
| 6.17.3 | Rational Function Features | `rational_function_features` (`RationalFunctionFeaturesGenerator`, `function_behavior.py:447`) |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/function_behavior.py
stages: 6.17.1 6.17.2 6.17.3
stage | lane | tool | status | note
6.17.1 | quadratic_features | python | record | 342/400 admitted, 225 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 58/400 draws (maintainer ruling W2)
6.17.2 | function_transformations_vertical_shift | python | beside | §8 B-2: the answer is the printed `k` (113/113 draws of seeds 1-400)
6.17.2 | function_transformations_horizontal_shift | python | beside | §8 B-2: the answer is the printed shift with its sign flipped (92/92 draws of seeds 1-400)
6.17.2 | function_transformations_scale | python | beside | §8 B-2: the answer is the printed `a` (99/99 draws of seeds 1-400)
6.17.2 | function_transformations_point | python | record | 77/96 admitted, 76 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 19/96 draws (maintainer ruling W2)
6.17.3 | rational_function_features | python | record | 387/400 admitted, 176 distinct answers; degenerate: two holes, 5/400 draws of seeds 1-400 (0/800 of 401-1200) (§8 B-1); the hole question's division needs parentheses (§8 B-3); degenerate: a response numeral over 5 digits (the one-step cap), 8/400 draws (maintainer ruling W2)
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.17.1 Quadratic Features

```text
===== seed 1  tokens 133  answer 'x = 99'
Obtain the axis of symmetry of $q(x) = 10(x − 99)² − 1,000,000$?
<|S|>
<|0|> $q(x) = 10(x − 99)² − 1,000,000$
<|1|> $q(x) = a(x − h)² + k$
<|2|> $h = 99, k = −1,000,000$
<|3|> $axis: x = 99$
<|/S|>
<|A|>
x = 99
<|/A|>

===== seed 2  tokens 126  answer '(10, 0)'
Discover the vertex of $q(x) = −7x² + 140x − 700$?
<|S|>
<|0|> $q(x) = −7x² + 140x − 700$
<|1|> $h = −b/(2a)$
<|2|> $h = −(140)/(2×(−7)) = 10$
<|3|> $k = q(10) = 0$
<|4|> $V = (10, 0)$
<|/S|>
<|A|>
(10, 0)
<|/A|>
```

### 6.17.2 Function Transformations

```text
===== seed 1  tokens 88  answer '0'
Obtain $k$ in $g(x)=−9f(x)=a f(x-h)+k$?
<|S|>
<|0|> $f(x) = x²$
<|1|> $g(x) = −9f(x)$
<|2|> $g(x) = a f(x − h) + k$
<|3|> $k = 0$
<|/S|>
<|A|>
0
<|/A|>

===== seed 2  tokens 120  answer '−10'
Discover $h$ in $g(x)=9f(x + 10) + 60=a f(x-h)+k$?
<|S|>
<|0|> $f(x) = x²$
<|1|> $g(x) = 9f(x + 10) + 60$
<|2|> $g(x) = a f(x − h) + k$
<|3|> $x − h = x + 10$
<|4|> $h = −10$
<|/S|>
<|A|>
−10
<|/A|>
```

### 6.17.3 Rational Function Features

```text
===== seed 1  tokens 119  answer 'y = −1'
Obtain the horizontal asymptote of $r(x) = (9x + 100)/(−9x)$?
<|S|>
<|0|> $r(x) = (9x + 100)/(−9x)$
<|1|> $den = −9x$
<|2|> $−9x = 0$
<|3|> $x = 0$
<|4|> $deg(num)=deg(den)=1$
<|5|> $HA: y = 9/(−9) = −1$
<|/S|>
<|A|>
y = −1
<|/A|>

===== seed 2  tokens 106  answer 'x = −10'
Discover the vertical asymptote of $r(x) = (−2x)/(9x + 90)$?
<|S|>
<|0|> $r(x) = (−2x)/(9x + 90)$
<|1|> $den = 9x + 90$
<|2|> $9x + 90 = 0$
<|3|> $x = −10$
<|4|> $VA: x = −10$
<|/S|>
<|A|>
x = −10
<|/A|>
```

## 4. Instance and IR

```text
6.17.1  q(x) quadratic, feature                  query := feature(q)           type record
6.17.2  g(x) = a·f(x − h) + k, point (X, Y)      query := (X + h, a·Y + k)     type tuple
6.17.3  r(x) = N/D, feature                      query := feature(r)           type record
```

## 5. Tool records

6.17.1: the axis is the root of `q'` (`solveset`), the intercepts
`solveset(q)` and `nonlinsolve([x, y − q])`, the vertex
`nonlinsolve([q', y − q])`, the range `function_range(q)` as its interval
arguments. 6.17.3: the vertical asymptote and the domain restriction are
`sympy.singularities(r)`, the horizontal asymptote `limit(r, x, oo)`, the
hole the root of `gcd(N, D)` and the limit there. One lane answers several
kinds, so the block is `type: record` with one `read:` line per answer form,
and each `bind:` line matches the feature's name in the question.

### 6.17.1 Quadratic Features

Largest admitted record of seeds 1-400: seed 190, 140 tokens.

Records: seeds 1, 309 (the first admitted seed of each lane, and the largest). W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draw of seed 309; the records of seed 190 replace it.

```lane
stage: 6.17.1
lane: quadratic_features
tool: python
declare: functions=all
degenerate: search('\\(x [+−]', q) and any((search('vertex of|range of', q) and k >= 100000) or (search('y-intercept', q) and abs(sa * a * h * h + sk * k) >= 100000) for pa in [search('= −?[\\d,]+\\(', q)] for a in [pa * n[0] + 1 - pa] for h in [n[pa]] for k in [search('² [+−] ', q) * n[-1]] for sa in [(1 - 2 * search('= −', q))] for sk in [(1 - 2 * search('² − ', q))])
degenerate: not search('\\(x [+−]', q) and any((search('y-intercept', q) and c >= 100000) or (search('vertex of|range of', q) and max(abs(4 * sa * a * sc * c - b * b), 4 * a) >= 100000 * gcd(4 * sa * a * sc * c - b * b, 4 * a)) for pa in [search('= −?[\\d,]+x²', q)] for a in [pa * (n + [0])[0] + 1 - pa] for pb in [search('[+−] [\\d,]+x', q)] for b in [pb * (n + [0])[pa] + search('[+−] x', q)] for c in [search('[+−] [\\d,]+\\$', q) * ([0] + n)[-1]] for sa in [(1 - 2 * search('= −', q))] for sc in [(1 - 2 * search('− [\\d,]+\\$', q))])
op: search('the vertex of', q) => vertex(m1)
op: search('the y-intercept of', q) => y_intercept(m1)
op: search('the range of', q) => function_range(m1)
op: search('the axis of symmetry of', q) => critical_x(m1)
op: search('the x-intercepts of', q) => zeros(m1)
```

```record
stage: 6.17.1
lane: quadratic_features
seed: 1
source: sampler
tool: python
kind: value
tokens: 107
---
Obtain the axis of symmetry of $q(x) = 10(x − 99)² − 1,000,000$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.diff(10 * (x - 99) ** 2 - 1000000, x), x)[0])
<|/tool|>
<|A|>x = 99<|/A|><|endoftext|>
```

```record
stage: 6.17.1
lane: quadratic_features
seed: 190
source: sampler
tool: python
kind: value
tokens: 140
---
Derive the vertex of $q(x) = −9x² − 17,982x − 8,972,009$?
<|tool|>python
import sympy
x = sympy.symbols('x')
a, b, c = sympy.Poly(-9 * x ** 2 - 17982 * x - 8972009, x).all_coeffs()
print((-b / (2 * a), c - b ** 2 / (4 * a)))
<|/tool|>
<|A|>(−999, 10,000)<|/A|><|endoftext|>
```

### 6.17.2 Function Transformations

Largest admitted record of seeds 1-400: seed 325, 130 tokens.

Records: seeds 12, 243 and 367 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 243: the largest admitted op-lane record (T-602)). W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draws of seeds 243, 367; the records of seeds 19, 325 replace them.

```lane
stage: 6.17.2
lane: function_transformations_point
tool: python
type: tuple
read: ($0, $1) => ($0, $1)
declare: functions=all pairs=tuple
degenerate: any(abs(sa * a * n[-1] + sk * k) >= 100000 for pa in [search('=−?[\\d,]+f', q)] for a in [pa * n[0] + 1 - pa] for k in [search('\\) [+−] \\d', q) * ([0] + n[:-2])[-1]] for sa in [(1 - 2 * search('=−', q))] for sk in [(1 - 2 * search('\\) − \\d', q))])
op: transformed_point(m2, m3)
```

```record
stage: 6.17.2
lane: function_transformations_point
seed: 12
source: sampler
tool: python
kind: value
tokens: 115
---
Figure out the transformed point for $f(x)=|x|$, $g(x)=9f(x + 1) + 100$ from $(17, 17)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((sympy.solve(sympy.Eq(x + 1, 17), x)[0], 9 * 17 + 100))
<|/tool|>
<|A|>(16, 253)<|/A|><|endoftext|>
```

```record
stage: 6.17.2
lane: function_transformations_point
seed: 325
source: sampler
tool: python
kind: value
tokens: 130
---
Identify the transformed point for $f(x)=x²$, $g(x)=2f(x + 99) − 100,000$ from $(−10, 100)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((sympy.solve(sympy.Eq(x + 99, -10), x)[0], 2 * 100 - 100000))
<|/tool|>
<|A|>(−109, −99,800)<|/A|><|endoftext|>
```

```record
stage: 6.17.2
lane: function_transformations_point
seed: 19
source: sampler
tool: python
kind: value
tokens: 81
---
Calculate the transformed point for $f(x)=x²$, $g(x)=4f(x − 10) + 1,000$ from $(1, 1)$?
<|tool|>python
print((1 + 10, 4 + 1000))
<|/tool|>
<|A|>(11, 1,004)<|/A|><|endoftext|>
```

```lane
stage: 6.17.2
lane: function_transformations_vertical_shift function_transformations_horizontal_shift function_transformations_scale
tool: python
why-raw: coverage `beside`: the old question prints its answer (`g(x)=−9f(x)=a f(x-h)+k`, §8 B-2), so admission draws none of these lanes. The sibling question (g given expanded) reads under `declare: functions=f,g`, and `critical_x(m2)` serves h, but no op prints the vertex value k alone or the leading coefficient a, and one block cannot hold op lines for one lane and a template for another; no declaration fixes that (W-RES, 2026-10-01)
type: int
bind: search(r'\$k\$ when', q) => #1=s1 #2=s2 #3=s3 @2=o2 @3=o3 alt=1
bind: search(r'\$h\$ when', q) => #1=s1 #2=s2 #3=s3 @2=o2 @3=o3 alt=2
bind: search(r'\$a\$ when', q) => #1=s1 #2=s2 #3=s3 @2=o2 @3=o3 alt=3
---
import sympy
x = sympy.symbols('x')
g = #1 * x ** 2 @2 #2 * x @3 #3
print(g.subs(x, sympy.solve(sympy.diff(g, x), x)[0]))
====
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.diff(#1 * x ** 2 @2 #2 * x @3 #3, x), x)[0])
====
import sympy
x = sympy.symbols('x')
print(sympy.LC(#1 * x ** 2 @2 #2 * x @3 #3, x))
```

```record
stage: 6.17.2
lane: function_transformations_vertical_shift
seed: 3
source: beside
tool: python
kind: value
note: §8 B-2: g is given expanded, so k is not printed (same instance as the old g(x)=−8f(x + 999) + 10); answer in §3.1 integer notation
tokens: 138
---
Find $k$ when $g(x)=−8x² − 15,984x − 7,983,998$ is written as $a f(x-h)+k$ with $f(x)=x²$?
<|tool|>python
import sympy
x = sympy.symbols('x')
g = -8 * x ** 2 - 15984 * x - 7983998
print(g.subs(x, sympy.solve(sympy.diff(g, x), x)[0]))
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 6.17.2
lane: function_transformations_horizontal_shift
seed: 2
source: beside
tool: python
kind: value
note: §8 B-2: g is given expanded, so h is not printed (same instance as the old g(x)=9f(x + 10) + 60); answer in §3.1 integer notation
tokens: 112
---
Discover $h$ when $g(x)=9x² + 180x + 960$ is written as $a f(x-h)+k$ with $f(x)=x²$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.diff(9 * x ** 2 + 180 * x + 960, x), x)[0])
<|/tool|>
<|A|>−10<|/A|><|endoftext|>
```

```record
stage: 6.17.2
lane: function_transformations_scale
seed: 5
source: beside
tool: python
kind: value
note: §8 B-2: g is given expanded, so a is not printed as a factor (same instance as the old g(x)=−10f(x − 999) − 170); answer in §3.1 integer notation
tokens: 121
---
Find $a$ when $g(x)=−10x² + 19,980x − 9,980,180$ is written as $a f(x-h)+k$ with $f(x)=x²$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.LC(-10 * x ** 2 + 19980 * x - 9980180, x))
<|/tool|>
<|A|>−10<|/A|><|endoftext|>
```

### 6.17.3 Rational Function Features

Largest admitted record of seeds 1-400: seed 175, 184 tokens.

Records: seeds 1, 175 and 247 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 175: the largest admitted op-lane record (T-602)).

```lane
stage: 6.17.3
lane: rational_function_features
tool: python
degenerate: search(r'hole of ', q) and (search(r'hole of \$[^$]*\)\([−-]?[\d,]*x\)/[^$]*\([−-]?[\d,]*x\)\$', q) or search(r'x [+−-] [\d,]+\)/[^$]*x [+−-] [\d,]+\)\$', q) and any(B * E == C * D for m in [[0, 0, 0] + n] for pD in [search(r'\([−-]?[\d,]+x [+−-] [\d,]+\)\$', q)] for pB in [search(r'\([−-]?[\d,]+x [+−-] [\d,]+\)/', q)] for pA in [search(r'/\(x [+−-] [\d,]+\)', q)] for E in [(1 - 2 * search(r'[−-] [\d,]+\)\$', q)) * m[-1]] for D in [(1 - 2 * search(r'\([−-][\d,]*x [+−-] [\d,]+\)\$', q)) * (pD * m[-2] + 1 - pD)] for C in [(1 - 2 * search(r'[−-] [\d,]+\)/', q)) * m[-2 - pD - pA]] for B in [(1 - 2 * search(r'\([−-][\d,]*x [+−-] [\d,]+\)/', q)) * (pB * m[-3 - pD - pA] + 1 - pB)]))
degenerate: search('hole', q) and any(max(abs(N), abs(D)) >= 100000 * gcd(N, D) for hx in [search('= \\(x [+−] [\\d,]+\\)\\(', q)] for pa in [search('\\(−?[\\d,]+x[^()]*\\)/', q)] for a in [pa * (n + [0])[hx] + 1 - pa] for pb in [search('\\(−?[\\d,]*x [+−] [\\d,]+\\)/', q)] for b in [pb * (n + [0])[hx + pa]] for pc in [search('\\(−?[\\d,]+x[^()]*\\)\\$', q)] for c in [pc * (n + [0])[hx + pa + pb + hx] + 1 - pc] for d in [search('\\(−?[\\d,]*x [+−] [\\d,]+\\)\\$', q) * n[-1]] for x0 in [hx * (1 - 2 * search('= \\(x \\+', q)) * n[0]] for N in [(1 - 2 * search('\\(−[\\d,]*x[^()]*\\)/', q)) * a * x0 + (1 - 2 * search('\\(−?[\\d,]*x − [\\d,]+\\)/', q)) * b] for D in [(1 - 2 * search('\\(−[\\d,]*x[^()]*\\)\\$', q)) * c * x0 + (1 - 2 * search('\\(−?[\\d,]*x − [\\d,]+\\)\\$', q)) * d])
declare: functions=r divisor_product=yes
op: search('the domain restriction of', q) => domain(m1)
op: search('the vertical asymptote of', q) => vertical_asymptotes(m1)
op: search('the horizontal asymptote of', q) => horizontal_asymptote(m1)
op: search('the hole of', q) => hole(m1)
```

```record
stage: 6.17.3
lane: rational_function_features
seed: 1
source: sampler
tool: python
kind: value
tokens: 86
---
Obtain the horizontal asymptote of $r(x) = (9x + 100)/(−9x)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.limit((9 * x + 100) / (-9 * x), x, -sympy.oo))
<|/tool|>
<|A|>y = −1<|/A|><|endoftext|>
```

```record
stage: 6.17.3
lane: rational_function_features
seed: 247
source: sampler
tool: python
kind: value
tokens: 182
---
Locate the hole of $r(x) = (x + 1,000)(−7x + 1,001)/(x + 1,000)(9x − 9,000)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
n = (x + 1000) * (-7 * x + 1001)
d = (x + 1000) * (9 * x - 9000)
h = sympy.solve(sympy.gcd(n, d), x)[0]
print((h, sympy.limit(n / d, x, h)))
<|/tool|>
<|A|>(−1,000, −889/2,000)<|/A|><|endoftext|>
```

```record
stage: 6.17.3
lane: rational_function_features
seed: 175
source: sampler
tool: python
kind: value
tokens: 184
---
Obtain the hole of $r(x) = (x + 1,000)(−11x + 10,000)/(x + 1,000)(10x − 1,000)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
n = (x + 1000) * (-11 * x + 10000)
d = (x + 1000) * (10 * x - 1000)
h = sympy.solve(sympy.gcd(n, d), x)[0]
print((h, sympy.limit(n / d, x, h)))
<|/tool|>
<|A|>(−1,000, −21/11)<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | the feature named in the question and the function's written shape |
| slot values | the coefficients with their signs, the operators |
| names | `x`, `y`, `q` (the question's name), `n`, `d`, `h` (hole) |
| output | a set, a tuple, or an interval's arguments, per feature |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **One hole.** The hole generator draws the second numerator factor and the second denominator factor independently (`function_behavior.py:535-536`), so they can be proportional: then `r` is constant with two holes and the question asks for "the hole". The sibling rejects `a·va_root + b = 0`. | 6.17.3 seed 106 `(x − 1)(−x + 1,000)/(x − 1)(2x − 2,000)` → `(1, −1/2)`, but `x = 1,000` is a hole too; 5/400 draws of seeds 1-400 (26/8,000). Dropped by `degenerate:` (exact on all 8,000) | no |
| B-2 | **Ask for a parameter the question does not print.** The shift and scale lanes print `g(x) = a f(x − h) + k` and ask for `k`, `h` or `a`: the answer is the printed number (or its negative for `h`). The sibling gives `g` expanded, with `f(x) = x²`, and asks for the same parameter. | seed 3 `Find $k$ in $g(x)=−8f(x + 999) + 10=a f(x-h)+k$?` → 10; the answer is the written parameter on 113/113, 92/92 and 99/99 draws (vertical, horizontal, scale) of seeds 1-400 | **yes**: 3 lanes `beside` |
| B-3 | The 6.17.3 question writes `(x − 1)(−x + 1,000)/(x − 1)(2x − 2,000)`: by precedence that is `((x − 1)(−x + 1,000)/(x − 1))·(2x − 2,000)`. The program follows the intended reading (numerator over denominator); the sibling writes the denominator in parentheses. | 6.17.3 seed 11 | no |
| B-4 | The 6.17.1 range answer writes `y >= −100` and `y <= 22`; §3.1 writes `≥` and `≤`. The block reads both ASCII forms; the sibling writes `≥`/`≤`. | 6.17.1 seed 223 `Derive the range of $q(x) = 8x² − 15,984x + 7,983,908$?` → `y >= −100` | no |

## 9. Conventions

- **U-1. Two label reads for `x = ±1,000`.** `lane_spec._pattern_rx` strips the
  spaces of a pattern's literal text, so `x = $0, $1` selects the guess
  `x = 1,000` (its thousands comma) and then fails to read it. The block reads
  `x = -1,000` and `x = 1,000` by label first (the only single values with a
  comma, 259/8,000 draws). A comparator fix would make them unnecessary
  (§10 Q-1).
- **U-2. The domain restriction reads as the excluded set.** `x ≠ 999` reads
  as `{999}`, the output of `sympy.singularities`. The read is relation-blind:
  the guess `x = 999` would also read as `{999}` under the vertical-asymptote
  line.

## 10. Open questions for the maintainer

1. Q-1. Should `lane_spec._pattern_rx` keep the spaces of a pattern's
   literal text? It strips them for selection while `comparator._read_through`
   keeps them, so `x = $0, $1` selects `x = 1,000` and then refuses it (U-1).

## 11. Not verified

- Lint and admission results: see the L6B leaf report (gates file
  `/tmp/claude-1000/b26/gates/L6B.md`); this file does not restate a count that can go stale.
- U-2: a relation-swapped guess (`x = c` for `x ≠ c`) is not rejected by the comparator.
