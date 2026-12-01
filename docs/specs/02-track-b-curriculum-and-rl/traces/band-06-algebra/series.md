# Trace family: algebra.series (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build). The lint and admission results are in the L6B leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6B. Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200; the bind lines were also checked on seeds 1-8000).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family sums an arithmetic (6.15.2) or a geometric (6.15.4) series. The
arithmetic program sums the terms themselves (`sum(range(a1, an + d, d))`),
the term a1 + k d over `range(n)`, or the term a1 + (k - 1) d by
`sympy.summation` over the declared index k; the geometric program sums
`a_1·r^k` over `range(n)`, with `r` read from the first two terms.

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/series.py`.

| id | name | generator |
|---|---|---|
| 6.15.2 | Arithmetic Series | `arith_series` (`ResidualArithSeriesGenerator`, `series.py:67`) |
| 6.15.4 | Geometric Series | `geom_series` (`ResidualGeomSeriesGenerator`, `series.py:109`) |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/series.py
stages: 6.15.2 6.15.4
stage | lane | tool | status | note
6.15.2 | arith_series_negative_d | python | record | 81/81 admitted, 48 distinct answers
6.15.2 | arith_series_positive | python | record | 89/89 admitted, 61 distinct answers
6.15.2 | arith_series_find_last | python | record | 79/79 admitted, 56 distinct answers
6.15.2 | arith_series_zero_start | python | record | 72/72 admitted, 28 distinct answers
6.15.2 | arith_series_boundary_n | python | record | 79/79 admitted, 38 distinct answers
6.15.4 | geom_series_negative_ratio | python | record | 81/81 admitted, 12 distinct answers
6.15.4 | geom_series_positive | python | record | 89/89 admitted, 31 distinct answers
6.15.4 | geom_series_boundary_ratio | python | record | 32/79 admitted, 5 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 47/79 draws (maintainer ruling W2)
6.15.4 | geom_series_ratio_one | python | record | 48/72 admitted, 8 distinct answers; degenerate: first term 1, the sum copies `n`, 24/72 draws of seeds 1-400 (56/152 of 401-1200) (§8 B-1)
6.15.4 | geom_series_boundary_n | python | record | 61/79 admitted, 24 distinct answers; degenerate: a response numeral over 5 digits (the one-step cap), 18/79 draws (maintainer ruling W2)
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.15.2 Arithmetic Series

```text
===== seed 1  tokens 96  answer '−129'
Return $S_{6}$ for $1 + −8 + ... + −44$.
<|S|>
<|0|> $a_{6} = 1 + (6 − 1)−9$
<|1|> $a_{6} = −44$
<|2|> $S_{6} = 6(1 + −44)/2$
<|3|> $S_{6} = −129$
<|/S|>
<|A|>
−129
<|/A|>

===== seed 2  tokens 99  answer '55'
Compute $S_{10}$ from $1 + 2 + ... + 10$.
<|S|>
<|0|> $a_{10} = 1 + (10 − 1)1$
<|1|> $a_{10} = 10$
<|2|> $S_{10} = 10(1 + 10)/2$
<|3|> $S_{10} = 55$
<|/S|>
<|A|>
55
<|/A|>
```

### 6.15.4 Geometric Series

```text
===== seed 1  tokens 101  answer '−50'
Determine the first 4-term sum of $10 + −20 + 40 + −80 + ...$.
<|S|>
<|0|> $r = −2, n = 4$
<|1|> $S_{4} = 10(1 − (−2)^4)/(1 − −2)$
<|2|> $(−2)^4 = 16$
<|3|> $S_{4} = −50$
<|/S|>
<|A|>
−50
<|/A|>

===== seed 2  tokens 91  answer '63'
Compute $S_{6}$ from $1 + 2 + 4 + 8 + ...$.
<|S|>
<|0|> $r = 2, n = 6$
<|1|> $S_{6} = 1(1 − (2)^6)/(1 − 2)$
<|2|> $(2)^6 = 64$
<|3|> $S_{6} = 63$
<|/S|>
<|A|>
63
<|/A|>
```

## 4. Instance and IR

```text
6.15.2  a_1, a_2, ..., a_n and n           query := S_n     type int
6.15.2  a_1, a_m (and n)                   query := S_n     type int
6.15.4  a_1..a_4 listed, n                 query := S_n     type int
```

## 5. Tool records

The arithmetic question gives `a_1`, `a_2` and the last term `a_n`. The
range program uses all three (`sum(range(a1, an + d, d))`, d = a2 - a1); the
term programs use a_1, a_2 and n, and declare a_n as consumed (the op checks
that a_n is the n-th term first, so it is a given the instance agrees with,
not a dropped one). The summation index k is no letter the question writes,
so the lanes declare it (`declare: letters=k`, STYLE §8.5) and
`sympy.summation(a1 + (k - 1) * d, (k, 1, n))` names it.

W-LIBFIRST (2026-11-07): the summation program replaces
`sum(sympy.interpolate([a1, a2], k) for k in range(1, n + 1))` (and, for the
a_1, a_m lane, the interpolation through `(1, a_1)` and `(m, a_m)`). That
program fitted a polynomial through two points once per term to read one value
of a line: an odd use of `interpolate` where the definition is the program
(Q-PY audit W6, 286 rows with 6.15.1).

### 6.15.2 Arithmetic Series

Largest admitted record of seeds 1-400: seed 250, 95 tokens.

Records: seeds 1, 2, 7, 9, 250 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.15.2
lane: arith_series_negative_d arith_series_positive arith_series_zero_start arith_series_boundary_n
tool: python
type: int
declare: letters=k
op: arith_series(n1, n2, n3, n4)
```

```record
stage: 6.15.2
lane: arith_series_negative_d
seed: 1
source: sampler
tool: python
kind: value
tokens: 57
---
Return $S_{6}$ for $1 + −8 + ... + −44$.
<|tool|>python
d = -8 - 1
print(sum(range(1, -44 + d, d)))
<|/tool|>
<|A|>−129<|/A|><|endoftext|>
```

```record
stage: 6.15.2
lane: arith_series_positive
seed: 2
source: sampler
tool: python
kind: value
tokens: 54
---
Compute $S_{10}$ from $1 + 2 + ... + 10$.
<|tool|>python
print(sum(1 + k * (2 - 1) for k in range(10)))
<|/tool|>
<|A|>55<|/A|><|endoftext|>
```

```record
stage: 6.15.2
lane: arith_series_zero_start
seed: 7
source: sampler
tool: python
kind: value
tokens: 54
---
Find $S_{11}$ for the arithmetic series $0 + 2 + ... + 20$.
<|tool|>python
print(sum(0 + k * 2 for k in range(11)))
<|/tool|>
<|A|>110<|/A|><|endoftext|>
```

```record
stage: 6.15.2
lane: arith_series_boundary_n
seed: 9
source: sampler
tool: python
kind: value
tokens: 58
---
Compute $S_{9}$ from $10 + 19 + ... + 82$.
<|tool|>python
print(sum(10 + k * (19 - 10) for k in range(9)))
<|/tool|>
<|A|>414<|/A|><|endoftext|>
```

```record
stage: 6.15.2
lane: arith_series_boundary_n
seed: 250
source: sampler
tool: python
kind: value
tokens: 95
---
Find $S_{99}$ for the arithmetic series $99 + 101 + ... + 295$.
<|tool|>python
import sympy
k = sympy.symbols('k')
print(sympy.summation(99 + (k - 1) * (101 - 99), (k, 1, 99)))
<|/tool|>
<|A|>19,503<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 17, 109 tokens.

Records: seeds 5, 17 (the first admitted seed of each lane, and the largest).

```lane
stage: 6.15.2
lane: arith_series_find_last
tool: python
type: int
wording: 1
declare: letters=k
op: search('^Find', q) => arith_sum(n3, n4, n5, n1)
op: arith_sum(n2, n3, n4, n5)
```

```record
stage: 6.15.2
lane: arith_series_find_last
seed: 5
source: sampler
tool: python
kind: value
tokens: 101
---
Compute the arithmetic sum with $a_1=10$, $a_{5}=46$, $n=5$.
<|tool|>python
import sympy
k = sympy.symbols('k')
print(sympy.summation(10 + (k - 1) * sympy.Rational(46 - 10, 5 - 1), (k, 1, 5)))
<|/tool|>
<|A|>140<|/A|><|endoftext|>
```

```record
stage: 6.15.2
lane: arith_series_find_last
seed: 17
source: sampler
tool: python
kind: value
tokens: 109
---
Compute the arithmetic sum with $a_1=99$, $a_{10}=180$, $n=10$.
<|tool|>python
import sympy
k = sympy.symbols('k')
print(sympy.summation(99 + (k - 1) * sympy.Rational(180 - 99, 10 - 1), (k, 1, 10)))
<|/tool|>
<|A|>1,395<|/A|><|endoftext|>
```

### 6.15.4 Geometric Series

Largest admitted record of seeds 1-400: seed 74, 85 tokens.

Records: seeds 1, 2, 5, 9, 13, 129 (the first admitted seed of each lane, and the largest). W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draws of seeds 5 (`geom_series_boundary_ratio`), 129 (`geom_series_boundary_ratio`); the records of seeds 30 (`geom_series_boundary_ratio`), 74 (`geom_series_boundary_ratio`) replace them.

```lane
stage: 6.15.4
lane: geom_series_negative_ratio geom_series_positive geom_series_boundary_ratio geom_series_ratio_one geom_series_boundary_n
tool: python
type: int
degenerate: n[1] == 1 and n[2] == 1
degenerate: any(any(n[0] + 1 == e[0] and e[1] - t1 >= 100000 * (r - 1) for e in p) for r in [2, 3, 4, 5, 6, 7, 8, 9, 10] if n[1] * r == n[2] for t1 in [n[1]] for t4 in [n[4]] for t5 in [t4 * r] for t6 in [t5 * r] for t7 in [t6 * r] for t8 in [t7 * r] for t9 in [t8 * r] for t10 in [t9 * r] for t11 in [t10 * r] for t12 in [t11 * r] for t13 in [t12 * r] for p in [[(1, t1), (2, n[2]), (3, n[3]), (4, t4), (5, t5), (6, t6), (7, t7), (8, t8), (9, t9), (10, t10), (11, t11), (12, t12), (13, t13)]])
op: geom_sum(n1, n2, n3, n4, n5)
```

```record
stage: 6.15.4
lane: geom_series_negative_ratio
seed: 1
source: sampler
tool: python
kind: value
tokens: 73
---
Determine the first 4-term sum of $10 + −20 + 40 + −80 + ...$.
<|tool|>python
import sympy
print(sum(10 * sympy.Rational(-20, 10) ** k for k in range(4)))
<|/tool|>
<|A|>−50<|/A|><|endoftext|>
```

```record
stage: 6.15.4
lane: geom_series_positive
seed: 2
source: sampler
tool: python
kind: value
tokens: 60
---
Compute $S_{6}$ from $1 + 2 + 4 + 8 + ...$.
<|tool|>python
from fractions import Fraction
print(sum(Fraction(2, 1) ** k for k in range(6)))
<|/tool|>
<|A|>63<|/A|><|endoftext|>
```

```record
stage: 6.15.4
lane: geom_series_boundary_n
seed: 9
source: sampler
tool: python
kind: value
tokens: 75
---
Compute $S_{9}$ from $10 + 30 + 90 + 270 + ...$.
<|tool|>python
import sympy
print(sum(10 * sympy.Rational(30, 10) ** k for k in range(9)))
<|/tool|>
<|A|>98,410<|/A|><|endoftext|>
```

```record
stage: 6.15.4
lane: geom_series_ratio_one
seed: 13
source: sampler
tool: python
kind: value
tokens: 63
---
Compute $S_{5}$ from $9 + 9 + 9 + 9 + ...$.
<|tool|>python
import sympy
print(sum(9 * sympy.Rational(9, 9) ** k for k in range(5)))
<|/tool|>
<|A|>45<|/A|><|endoftext|>
```

```record
stage: 6.15.4
lane: geom_series_boundary_ratio
seed: 74
source: sampler
tool: python
kind: value
tokens: 85
---
Determine the first 4-term sum of $10 + 100 + 1,000 + 10,000 + ...$.
<|tool|>python
import sympy
print(sum(10 * sympy.Rational(100, 10) ** k for k in range(4)))
<|/tool|>
<|A|>11,110<|/A|><|endoftext|>
```

```record
stage: 6.15.4
lane: geom_series_boundary_ratio
seed: 30
source: sampler
tool: python
kind: value
tokens: 74
---
Compute $S_{4}$ from $9 + 90 + 900 + 9,000 + ...$.
<|tool|>python
import sympy
print(sum(9 * sympy.Rational(90, 9) ** k for k in range(4)))
<|/tool|>
<|A|>9,999<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | one per lane block (two for `find_last`: `$n=…$` given or not) |
| slot values | the terms, `n`, the indices |
| names | `k` (summation index), `a` (the listed terms) |
| output | an `int` |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **No sum that copies `n`.** `geom_series_ratio_one` with first term 1 (`1 + 1 + 1 + 1 + ...`) answers `n`, a number the question writes. The sibling draws a first term from 2 up. | seed 7 `Find $S_{7}$ for the geometric series $1 + 1 + 1 + 1 + ...$.` → 7. Dropped by `degenerate:` 24/72 draws of seeds 1-400 | no |

## 9. Conventions

No convention beyond STYLE.md.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- Lint and admission results: see the L6B leaf report (gates file
  `/tmp/claude-1000/b26/gates/L6B.md`); this file does not restate a count that can go stale.
