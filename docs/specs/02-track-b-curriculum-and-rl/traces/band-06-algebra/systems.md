# Trace family: algebra.systems (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build). The lint and admission results are in the L6B leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6B. Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200; the bind lines were also checked on seeds 1-8000).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family solves a linear system of two equations with large
coefficients (6.6.4). The program states both equations and prints the
`sympy.linsolve` set; it performs no elimination.

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/systems.py`.

| id | name | generator |
|---|---|---|
| 6.6.4 | Systems Large Coefficients | `alg_system_lg` (`ResidualSystemLargeGenerator`, `systems.py:488`) |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/systems.py
stages: 6.6.4
stage | lane | tool | status | note
6.6.4 | system_large_eliminate_y | python | record | 81/81 admitted, 12 distinct answers
6.6.4 | system_large_eliminate_x | python | record | 89/89 admitted, 12 distinct answers
6.6.4 | system_large_boundary_coefficients | python | record | 79/79 admitted, 12 distinct answers
6.6.4 | system_large_negative_solution | python | record | 72/72 admitted, 6 distinct answers
6.6.4 | system_large_zero_solution | python | record | 79/79 admitted, 3 distinct answers
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.6.4 Systems Large Coefficients

```text
===== seed 1  tokens 175  answer 'x = 9, y = 1'
Solve the system $10x + 100y = 190$ and $100x − 100y = 800$.
<|S|>
<|0|> $10x + 100y = 190$
<|1|> $100x − 100y = 800$
<|2|> $(10x + 100y = 190) + (100x − 100y = 800)$
<|3|> $110x = 990$
<|4|> $x = 9$
<|5|> $100y = 190 − 90$
<|6|> $y = 1$
<|/S|>
<|A|>
x = 9, y = 1
<|/A|>

===== seed 2  tokens 191  answer 'x = 9, y = −10'
Solve the system $100x − 10y = 1,000$ and $−100x + 99y = −1,890$.
<|S|>
<|0|> $100x − 10y = 1,000$
<|1|> $−100x + 99y = −1,890$
<|2|> $(100x − 10y = 1,000) + (−100x + 99y = −1,890)$
<|3|> $89y = −890$
<|4|> $y = −10$
<|5|> $100x + 100 = 1,000$
<|6|> $x = 9$
<|/S|>
<|A|>
x = 9, y = −10
<|/A|>
```

## 4. Instance and IR

```text
6.6.4   E1, E2 := a·x + b·y = c (large a, b, c)       query := (x, y)   type set
```

## 5. Tool records

One block serves the five lanes of 6.6.4: they differ only in the instance
(which variable the stage eliminates, boundary or negative values), and the
program is the same for all of them.

### 6.6.4 Systems Large Coefficients

Largest admitted record of seeds 1-400: seed 198, 173 tokens.

Records: seeds 1, 2, 5, 7, 9, 198 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.6.4
lane: system_large_eliminate_y system_large_eliminate_x system_large_boundary_coefficients system_large_negative_solution system_large_zero_solution
tool: python
type: set
read: x = $0, y = $1 => {($0, $1)}
op: linsolve(m1, m2, v1, v2)
```

```record
stage: 6.6.4
lane: system_large_eliminate_y
seed: 1
source: sampler
tool: python
kind: value
tokens: 134
---
Solve the system $10x + 100y = 190$ and $100x − 100y = 800$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.linsolve([sympy.Eq(10 * x + 100 * y, 190), sympy.Eq(100 * x - 100 * y, 800)], [x, y]))
<|/tool|>
<|A|>x = 9, y = 1<|/A|><|endoftext|>
```

```record
stage: 6.6.4
lane: system_large_eliminate_x
seed: 2
source: sampler
tool: python
kind: value
tokens: 165
---
Solve the system $100x − 10y = 1,000$ and $−100x + 99y = −1,890$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
A, b = sympy.linear_eq_to_matrix([sympy.Eq(100 * x - 10 * y, 1000), sympy.Eq(-100 * x + 99 * y, -1890)], [x, y])
print(sympy.linsolve((A, b), [x, y]))
<|/tool|>
<|A|>x = 9, y = −10<|/A|><|endoftext|>
```

```record
stage: 6.6.4
lane: system_large_boundary_coefficients
seed: 5
source: sampler
tool: python
kind: value
tokens: 137
---
Solve the system $99x + 100y = 19,701$ and $100x − 99y = 99$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.linsolve([sympy.Eq(99 * x + 100 * y, 19701), sympy.Eq(100 * x - 99 * y, 99)], [x, y]))
<|/tool|>
<|A|>x = 99, y = 99<|/A|><|endoftext|>
```

```record
stage: 6.6.4
lane: system_large_negative_solution
seed: 7
source: sampler
tool: python
kind: value
tokens: 124
---
Solve the system $100x + 9y = 791$ and $−100x + 99y = 9,901$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
print(sympy.linsolve([100 * x + 9 * y - 791, -100 * x + 99 * y - 9901], [x, y]))
<|/tool|>
<|A|>x = −1, y = 99<|/A|><|endoftext|>
```

```record
stage: 6.6.4
lane: system_large_zero_solution
seed: 9
source: sampler
tool: python
kind: value
tokens: 164
---
Solve the system $100x − 10y = −990$ and $−100x + 100y = 9,900$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
A, b = sympy.linear_eq_to_matrix([sympy.Eq(100 * x - 10 * y, -990), sympy.Eq(-100 * x + 100 * y, 9900)], [x, y])
print(sympy.linsolve((A, b), [x, y]))
<|/tool|>
<|A|>x = 0, y = 99<|/A|><|endoftext|>
```

```record
stage: 6.6.4
lane: system_large_eliminate_x
seed: 198
source: sampler
tool: python
kind: value
tokens: 173
---
Solve the system $100x − 10y = 10,100$ and $−100x + 100y = −11,000$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
A, b = sympy.linear_eq_to_matrix([sympy.Eq(100 * x - 10 * y, 10100), sympy.Eq(-100 * x + 100 * y, -11000)], [x, y])
print(sympy.linsolve((A, b), [x, y]))
<|/tool|>
<|A|>x = 100, y = −10<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | one; the equations' written shape |
| slot values | the coefficients and right-hand sides with their signs |
| names | `x`, `y` |
| output | the `linsolve` set |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

None: every lane is `record` and no predicate drops a draw.

## 9. Conventions

No convention beyond STYLE.md.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- Lint and admission results: see the L6B leaf report (gates file
  `/tmp/claude-1000/b26/gates/L6B.md`); this file does not restate a count that can go stale.
- 6.6.4 draws 12 distinct answers per lane over seeds 1-400 (few distinct solutions, many distinct systems); the record data repeats answers.
