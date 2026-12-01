# Trace family: algebra.piecewise (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build). The lint and admission results are in the L6B leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6B. Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200; the bind lines were also checked on seeds 1-8000).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family evaluates a two-branch piecewise linear function (6.16.1) and
solves `f(x) = k` for it (6.16.2). The program states the function as
`sympy.Piecewise` with the question's two branches and conditions, then
substitutes the argument (6.16.1) or solves the equation (6.16.2).

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/piecewise.py`.

| id | name | generator |
|---|---|---|
| 6.16.1 | Piecewise Eval | `piecewise_eval` (`PiecewiseEvalGenerator`, `piecewise.py:111`) |
| 6.16.2 | Piecewise Solve | `piecewise_solve` (`PiecewiseSolveGenerator`, `piecewise.py:182`) |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/piecewise.py
stages: 6.16.1 6.16.2
stage | lane | tool | status | note
6.16.1 | piecewise_eval | python | record | 400/400 admitted, 95 distinct answers; ASCII `-` beside U+2212 in the question (§8 B-2)
6.16.2 | piecewise_solve | python | record | 310/400 admitted, 137 distinct answers; degenerate: the DSL answer drops a valid non-integer solution, 90/400 draws of seeds 1-400 (175/800 of 401-1200) (§8 B-1)
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.16.1 Piecewise Eval

```text
===== seed 1  tokens 88  answer '34'
Work out $f(x) = {x − 6, x < 4; 4x + 6, x ≥ 4}$, $f(7)$?
<|S|>
<|0|> $x = 7 → 7 ≥ 4$
<|1|> $f(7) = 4(7) + 6$
<|2|> $= 34$
<|/S|>
<|A|>
34
<|/A|>

===== seed 2  tokens 92  answer '−9'
What number does $f(x) = {x − 4, x < −4; 3x − 3, x ≥ −4}$, $f(−2)$ equal?
<|S|>
<|0|> $x = −2 → −2 ≥ −4$
<|1|> $f(−2) = 3(−2) − 3$
<|2|> $= −9$
<|/S|>
<|A|>
−9
<|/A|>
```

### 6.16.2 Piecewise Solve

```text
===== seed 1  tokens 103  answer 'x = −3'
Find the root of $f(x) = {x − 6, x < 4; 4x + 6, x ≥ 4}$, $f(x) = −9$?
<|S|>
<|0|> $x − 6 = −9$
<|1|> $x = −3$
<|2|> $−3 < 4 ✓$
<|3|> $f(−3) = −9 ✓$
<|/S|>
<|A|>
x = −3
<|/A|>

===== seed 2  tokens 144  answer 'x = −14'
At what value does $f(x) = {x − 4, x < −4; 3x − 3, x ≥ −4}$, $f(x) = −18$ hold?
<|S|>
<|0|> $x − 4 = −18$
<|1|> $x = −14$
<|2|> $−14 < −4 ✓$
<|3|> $3x − 3 = −18$
<|4|> $x = −5$
<|5|> $−5 < −4 ✗$
<|6|> $f(−14) = −18 ✓$
<|/S|>
<|A|>
x = −14
<|/A|>
```

## 4. Instance and IR

```text
6.16.1  f := {a·x + b, x < c; d·x + e, x ≥ c}, v    query := f(v)             type int
6.16.2  f as above, k                                query := {x : f(x) = k}   type set
```

## 5. Tool records

The question writes `x ≥ c` and the program `x >= c`. The letter is one of
`x`, `y`, `z` and each has its own template.

### 6.16.1 Piecewise Eval

Largest admitted record of seeds 1-400: seed 316, 118 tokens.

Records: seeds 1, 160 and 316 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 316: the largest admitted op-lane record (T-602)).

```lane
stage: 6.16.1
lane: piecewise_eval
tool: python
type: int
declare: functions=f
op: eval_at(m1, m2)
```

```record
stage: 6.16.1
lane: piecewise_eval
seed: 1
source: sampler
tool: python
kind: value
tokens: 107
---
Work out $f(x) = {x − 6, x < 4; 4x + 6, x ≥ 4}$, $f(7)$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Lambda(x, sympy.Piecewise((x - 6, x < 4), (4 * x + 6, x >= 4)))(7))
<|/tool|>
<|A|>34<|/A|><|endoftext|>
```

```record
stage: 6.16.1
lane: piecewise_eval
seed: 160
source: sampler
tool: python
kind: value
tokens: 116
---
What value does $f(x) = {3x − 4, x < 3; 5x + 7, x ≥ 3}$, $f(−2)$ work out to?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Lambda(x, sympy.Piecewise((3 * x - 4, x < 3), (5 * x + 7, x >= 3)))(-2))
<|/tool|>
<|A|>−10<|/A|><|endoftext|>
```

```record
stage: 6.16.1
lane: piecewise_eval
seed: 316
source: sampler
tool: python
kind: value
tokens: 118
---
What value does $f(x) = {-3x − 2, x < −5; 2x − 9, x ≥ −5}$, $f(−12)$ work out to?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Lambda(x, sympy.Piecewise((-3 * x - 2, x < -5), (2 * x - 9, x >= -5)))(-12))
<|/tool|>
<|A|>34<|/A|><|endoftext|>
```

### 6.16.2 Piecewise Solve

Largest admitted record of seeds 1-400: seed 28, 135 tokens.

Records: seeds 1, 28 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.16.2
lane: piecewise_solve
tool: python
type: set
read: x = $0 or x = $1 => {$0, $1}
read: y = $0 or y = $1 => {$0, $1}
read: z = $0 or z = $1 => {$0, $1}
read: x = $0 => {($0)}
read: y = $0 => {($0)}
read: z = $0 => {($0)}
degenerate: any((K - B) % A != 0 and (K - B) * A >= C * A * A for pa in [search(r'; [−-]?[\d,]+[a-z]', q)] for pb in [search(r'[+−-] [\d,]+, [a-z] ≥', q)] for A in [(1 - 2 * search(r'; [−-]', q)) * (pa * (pb * n[-4] + (1 - pb) * n[-3]) + 1 - pa)] for B in [(1 - 2 * search(r'[−-] [\d,]+, [a-z] ≥', q)) * pb * n[-3]] for C in [(1 - 2 * search(r'≥ [−-]', q)) * n[-2]] for K in [(1 - 2 * search(r'= [−-][\d,]+\$', q)) * n[-1]])
declare: functions=all
op: piecewise_solve(m1, m2)
```

```record
stage: 6.16.2
lane: piecewise_solve
seed: 1
source: sampler
tool: python
kind: value
tokens: 120
---
Find the root of $f(x) = {x − 6, x < 4; 4x + 6, x ≥ 4}$, $f(x) = −9$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Piecewise((x - 6, x < 4), (4 * x + 6, x >= 4)), -9), x))
<|/tool|>
<|A|>x = −3<|/A|><|endoftext|>
```

```record
stage: 6.16.2
lane: piecewise_solve
seed: 28
source: sampler
tool: python
kind: value
tokens: 135
---
Solve for the unknown in $f(x) = {-5x − 2, x < −3; 2x + 4, x ≥ −3}$, $f(x) = 48$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve(sympy.Eq(sympy.Piecewise((-5 * x - 2, x < -3), (2 * x + 4, x >= -3)), 48), x))
<|/tool|>
<|A|>x = −10 or x = 22<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | the two branches' written shapes and the letter |
| slot values | coefficients, constants, the boundary (twice), the argument or `k` |
| names | the question's letter |
| output | an `int` (6.16.1), the `solve` list read as a set (6.16.2) |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **Every solution of `f(x) = k`.** The generator accepts a branch-2 solution only when it is an integer (`piecewise.py:231`, `(k - b2) % a2 == 0`), so it drops a valid non-integer solution `x ≥ c`. The sibling solves each branch over the rationals. | 6.16.2 seed 12 `{5y − 5, y < −1; -4y + 2, y ≥ −1}`, `f(y) = −40` → `y = −7`, but `y = 21/2` also solves it; 90/400 draws of seeds 1-400 (1,826/8,000). Dropped by `degenerate:` (a question-only test of the same condition, exact on all 8,000) | no |
| B-2 | The question mixes ASCII `-` and U+2212 in one expression (`{-5x + 2, …; −x + 9, …}`); the sibling writes U+2212. | 6.16.1 seed 3 | no |

## 9. Conventions

- **U-1. The degenerate predicate recomputes branch 2.** It reads the signed
  coefficient, constant, boundary and `k` from the question (`n` and the sign
  glyphs) and fires when `(k − b)/a` is not an integer and lies at or past the
  boundary. It never reads the answer.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- Lint and admission results: see the L6B leaf report (gates file
  `/tmp/claude-1000/b26/gates/L6B.md`); this file does not restate a count that can go stale.
