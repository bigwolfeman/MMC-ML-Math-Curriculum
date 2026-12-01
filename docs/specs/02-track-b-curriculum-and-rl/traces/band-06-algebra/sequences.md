# Trace family: algebra.sequences (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build). The lint and admission results are in the L6B leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6B. Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200; the bind lines were also checked on seeds 1-8000).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family finds a term, the difference, the index or the ratio of an
arithmetic (6.15.1) or geometric (6.15.3) sequence. A find-term program
lists the four given terms and applies the definition
`a_k = a_1 + (k − 1)d` or `a_k = a_1·r^(k−1)` with `d` and `r` read from
the first two terms. A find-`d`, find-`n` or find-`r` program states the
definition as an equation and solves it.

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/sequences.py`.

| id | name | generator |
|---|---|---|
| 6.15.1 | Arithmetic Sequences | `arith_seq` (`ResidualArithSeqGenerator`, `sequences.py:68`) |
| 6.15.3 | Geometric Sequences | `geom_seq` (`ResidualGeomSeqGenerator`, `sequences.py:127`) |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/sequences.py
stages: 6.15.1 6.15.3
stage | lane | tool | status | note
6.15.1 | arith_find_term_negative_d | python | record | 81/81 admitted, 63 distinct answers; a DSL trace line drops a `×` (§8 B-4)
6.15.1 | arith_find_term_positive | python | record | 89/89 admitted, 61 distinct answers
6.15.1 | arith_boundary_values | python | record | 79/79 admitted, 37 distinct answers
6.15.1 | arith_find_d | python | record | 72/72 admitted, 4 distinct answers
6.15.1 | arith_find_n | python | record | 79/79 admitted, 11 distinct answers
6.15.3 | geom_find_term_negative_ratio | python | record | 69/81 admitted, 28 distinct answers; degenerate: the asked term is listed (k ≤ 4), 12/81 draws of seeds 1-400 (33/153 of 401-1200) (§8 B-1)
6.15.3 | geom_find_term_positive | python | record | 46/89 admitted, 21 distinct answers; degenerate: the asked term is listed (k ≤ 4), 26/89 draws of seeds 1-400 (34/163 of 401-1200) (§8 B-1); degenerate: a response numeral over 5 digits (the one-step cap), 17/89 draws (maintainer ruling W2)
6.15.3 | geom_boundary_values | python | record | 38/79 admitted, 18 distinct answers; degenerate: the asked term is listed (k ≤ 4), 15/79 draws of seeds 1-400 (48/165 of 401-1200) (§8 B-1); degenerate: a response numeral over 5 digits (the one-step cap), 26/79 draws (maintainer ruling W2)
6.15.3 | geom_find_ratio | python | beside | §8 B-3: `r` and `−r` both fit when `k − 1` is even (37/72 draws of seeds 1-400, over half), and the question does not state the sign
6.15.3 | geom_ratio_one | python | none | fold into geom_find_term_positive (§8 B-2): every answer copies the listed first term (79/79 draws of seeds 1-400)
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.15.1 Arithmetic Sequences

```text
===== seed 1  tokens 76  answer '0'
Find $a_{9}$ for $8, 7, 6, 5, ...$.
<|S|>
<|0|> $d = 7 − 8 = −1$
<|1|> $a_{9} = 8 + (9 − 1)−1$
<|2|> $a_{9} = 0$
<|/S|>
<|A|>
0
<|/A|>

===== seed 2  tokens 80  answer '1'
Compute $a_{10}$ from $−8, −7, −6, −5, ...$.
<|S|>
<|0|> $d = −7 − −8 = 1$
<|1|> $a_{10} = −8 + (10 − 1)1$
<|2|> $a_{10} = 1$
<|/S|>
<|A|>
1
<|/A|>
```

### 6.15.3 Geometric Sequences

```text
===== seed 1  tokens 81  answer '−160'
Find $a_{6}$ for $5, −10, 20, −40, ...$.
<|S|>
<|0|> $r = −10/5 = −2$
<|1|> $a_{6} = 5 × (−2)^5$
<|2|> $a_{6} = −160$
<|/S|>
<|A|>
−160
<|/A|>

===== seed 2  tokens 73  answer '32'
Compute $a_{6}$ from $1, 2, 4, 8, ...$.
<|S|>
<|0|> $r = 2/1 = 2$
<|1|> $a_{6} = 1 × (2)^5$
<|2|> $a_{6} = 32$
<|/S|>
<|A|>
32
<|/A|>
```

## 4. Instance and IR

```text
6.15.1  a_1..a_4 listed, k                 query := a_k          type int
6.15.1  a_1, a_k                           query := d            type int
6.15.1  a_1, d, a_n                        query := n            type int
6.15.3  a_1..a_4 listed, k                 query := a_k          type int
6.15.3  a_1, a_k                           query := r            type int
```

## 5. Tool records

The listed terms are bound once as `a` (used twice or more). The subscript
`1` of `a_1` is a question number, so a program that states `a_1 + (k − 1)d`
writes it from the question (`#1`).

### 6.15.1 Arithmetic Sequences

Largest admitted record of seeds 1-400: seed 163, 66 tokens.

Records: seeds 1, 2, 5, 74 and 163 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 74: the largest admitted op-lane record (T-602)).

W-LIBFIRST (2026-11-07): `arith_term` has one emitter, the definition `a_1 + (k − 1)(a_2 − a_1)`. Its second one,
`sympy.interpolate([a_1, a_2, a_3, a_4], k)`, fitted a polynomial through the four listed terms to read one term of
a line (Q-PY audit W6); the definition is the program a skilled user writes, and `a_3`, `a_4` are declared, not
parked (N-32).

```lane
stage: 6.15.1
lane: arith_find_term_negative_d arith_find_term_positive arith_boundary_values
tool: python
type: int
op: arith_term(n1, n2, n3, n4, n5)
```

```record
stage: 6.15.1
lane: arith_find_term_negative_d
seed: 1
source: sampler
tool: python
kind: value
tokens: 49
---
Find $a_{9}$ for $8, 7, 6, 5, ...$.
<|tool|>python
print(8 + (9 - 1) * (7 - 8))
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 6.15.1
lane: arith_find_term_positive
seed: 2
source: sampler
tool: python
kind: value
tokens: 52
---
Compute $a_{10}$ from $−8, −7, −6, −5, ...$.
<|tool|>python
print(-8 + (10 - 1) * (-7 + 8))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 6.15.1
lane: arith_boundary_values
seed: 5
source: sampler
tool: python
kind: value
tokens: 57
---
Find $a_{99}$ for $9, 18, 27, 36, ...$.
<|tool|>python
print(9 + (99 - 1) * (18 - 9))
<|/tool|>
<|A|>891<|/A|><|endoftext|>
```

```record
stage: 6.15.1
lane: arith_boundary_values
seed: 163
source: sampler
tool: python
kind: value
tokens: 66
---
Compute $a_{99}$ from $99, 109, 119, 129, ...$.
<|tool|>python
print(99 + (99 - 1) * (109 - 99))
<|/tool|>
<|A|>1,079<|/A|><|endoftext|>
```

```record
stage: 6.15.1
lane: arith_boundary_values
seed: 74
source: sampler
tool: python
kind: value
tokens: 64
---
Find $a_{10}$ for $99, 100, 101, 102, ...$.
<|tool|>python
print(99 + (10 - 1) * (100 - 99))
<|/tool|>
<|A|>108<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 109, 85 tokens.

Records: seeds 7, 109 and 187 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 109: the largest admitted op-lane record (T-602)).

```lane
stage: 6.15.1
lane: arith_find_d
tool: python
type: int
wording: 1
op: arith_find_d(v1, n2, n3, n4)
```

```record
stage: 6.15.1
lane: arith_find_d
seed: 7
source: sampler
tool: python
kind: value
tokens: 60
---
Find $d$ if $a_1=20$ and $a_{11}=40$.
<|tool|>python
from fractions import Fraction
print(Fraction(40 - 20, 11 - 1))
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 6.15.1
lane: arith_find_d
seed: 187
source: sampler
tool: python
kind: value
tokens: 63
---
Find $d$ if $a_1=16$ and $a_{14}=146$.
<|tool|>python
from fractions import Fraction
print(Fraction(146 - 16, 14 - 1))
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 6.15.1
lane: arith_find_d
seed: 109
source: sampler
tool: python
kind: value
tokens: 85
---
Find $d$ if $a_1=−3$ and $a_{12}=107$.
<|tool|>python
import sympy
d = sympy.symbols('d')
print(sympy.solve(sympy.Eq(-3 + (12 - 1) * d, 107), d)[0])
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 106, 91 tokens.

Records: seeds 9, 106 and 251 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 106: the largest admitted op-lane record (T-602)).

```lane
stage: 6.15.1
lane: arith_find_n
tool: python
type: int
wording: 1
op: arith_find_n(v1, n2, n3, n4)
```

```record
stage: 6.15.1
lane: arith_find_n
seed: 9
source: sampler
tool: python
kind: value
tokens: 83
---
Find $n$ if $a_1=9$, $d=9$, $a_n=81$.
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.solve(sympy.Eq(9 + (n - 1) * 9, 81), n)[0])
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 6.15.1
lane: arith_find_n
seed: 251
source: sampler
tool: python
kind: value
tokens: 70
---
Locate the index $n$ with $a_1=11$, $d=10$, $a_n=141$.
<|tool|>python
from fractions import Fraction
print(Fraction(141 - 11, 10) + 1)
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 6.15.1
lane: arith_find_n
seed: 106
source: sampler
tool: python
kind: value
tokens: 91
---
Locate the index $n$ with $a_1=−10$, $d=10$, $a_n=30$.
<|tool|>python
import sympy
n = sympy.symbols('n')
print(sympy.solve(sympy.Eq(-10 + (n - 1) * 10, 30), n)[0])
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

### 6.15.3 Geometric Sequences

Largest admitted record of seeds 1-400: seed 142, 76 tokens.

Records: seeds 1, 2, 5, 155 (the first admitted seed of each lane, and the largest). W-CAP (2026-10-06, maintainer ruling W2): the one-step cap drops the draws of seeds 5 (`geom_boundary_values`), 155 (`geom_boundary_values`); the records of seeds 6 (`geom_boundary_values`), 142 (`geom_boundary_values`) replace them.

```lane
stage: 6.15.3
lane: geom_find_term_negative_ratio geom_find_term_positive geom_boundary_values
tool: python
type: int
degenerate: n[0] <= 4
degenerate: any(any(n[0] == e[0] and e[1] >= 100000 for e in p) for r in [2, 3, 4, 5, 6, 7, 8, 9, 10] if n[1] * r == n[2] for t1 in [n[1]] for t4 in [n[4]] for t5 in [t4 * r] for t6 in [t5 * r] for t7 in [t6 * r] for t8 in [t7 * r] for t9 in [t8 * r] for t10 in [t9 * r] for t11 in [t10 * r] for t12 in [t11 * r] for t13 in [t12 * r] for p in [[(1, t1), (2, n[2]), (3, n[3]), (4, t4), (5, t5), (6, t6), (7, t7), (8, t8), (9, t9), (10, t10), (11, t11), (12, t12), (13, t13)]])
op: geom_term(n1, n2, n3, n4, n5)
```

```record
stage: 6.15.3
lane: geom_find_term_negative_ratio
seed: 1
source: sampler
tool: python
kind: value
tokens: 64
---
Find $a_{6}$ for $5, −10, 20, −40, ...$.
<|tool|>python
from fractions import Fraction
print(5 * Fraction(-10, 5) ** (6 - 1))
<|/tool|>
<|A|>−160<|/A|><|endoftext|>
```

```record
stage: 6.15.3
lane: geom_find_term_positive
seed: 2
source: sampler
tool: python
kind: value
tokens: 56
---
Compute $a_{6}$ from $1, 2, 4, 8, ...$.
<|tool|>python
from fractions import Fraction
print(Fraction(2, 1) ** (6 - 1))
<|/tool|>
<|A|>32<|/A|><|endoftext|>
```

```record
stage: 6.15.3
lane: geom_boundary_values
seed: 142
source: sampler
tool: python
kind: value
tokens: 76
---
Determine $a_{10}$ using $99, 198, 396, 792, ...$.
<|tool|>python
import sympy
print(99 * sympy.Rational(198, 99) ** (10 - 1))
<|/tool|>
<|A|>50,688<|/A|><|endoftext|>
```

```record
stage: 6.15.3
lane: geom_boundary_values
seed: 6
source: sampler
tool: python
kind: value
tokens: 61
---
Find $a_{9}$ for $1, 3, 9, 27, ...$.
<|tool|>python
import sympy
print(sympy.Rational(3, 1) ** (9 - 1))
<|/tool|>
<|A|>6,561<|/A|><|endoftext|>
```

```lane
stage: 6.15.3
lane: geom_find_ratio
tool: python
type: int
wording: 1
op: geom_find_ratio(v1, n2, n3, n4)
```

```record
stage: 6.15.3
lane: geom_find_ratio
seed: 13
source: beside
tool: python
kind: value
note: §8 B-3: the question now says the ratio is positive (at k = 5, r = −10 fits too); answer in §3.1 integer notation
tokens: 73
---
Find the positive ratio $r$ if $a_1=3$ and $a_{5}=30,000$.
<|tool|>python
import sympy
print(sympy.root(sympy.Rational(30000, 3), 5 - 1))
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | one per lane block |
| slot values | the listed terms, the index, the given values |
| names | `a` (the listed terms); `d`, `n`, `r` (the unknown) |
| output | an `int` (an integer `Fraction` prints as one) |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **Ask for a term the question does not list.** The geometric find-term lanes ask for `a_k` with `k ≤ 4`, a term the question prints: the answer is a copy. The sibling draws `k ≥ 5`. | 6.15.3 seed 49 `Determine $a_{4}$ using $3, 9, 27, 81, ...$.` → 81; seed 57 `$a_{4}$ from $3, 30, 300, 3,000, ...$` → 3,000. Dropped by `degenerate:` (`n[0] <= 4`): negative_ratio 12/81, positive 26/89, boundary_values 15/79 of seeds 1-400 | no |
| B-2 | **No constant sequence.** `geom_ratio_one` lists `5, 5, 5, 5, ...` and asks for a later term: every answer is the listed term (79/79). Its instances fold into `geom_find_term_positive` as a small share of `r = 1` draws. | seed 9 `Determine $a_{6}$ using $5, 5, 5, 5, ...$.` → 5; 79/79 draws of seeds 1-400 copy the first term | **yes**: `none`, fold |
| B-3 | **State the sign of the ratio.** `geom_find_ratio` gives `a_1` and `a_k` and asks for `r`. When `k − 1` is even, `−r` fits too, and the question does not say `r > 0` (37/72 draws of seeds 1-400, over half). The sibling says "the positive ratio" (or draws odd `k − 1` only). | seed 13 `Find $r$ if $a_1=3$ and $a_{5}=30,000$.` → 10, where `r = −10` also gives `3·r^4 = 30,000`; `sympy.solve` over the reals returns `[−10, 10]` | **yes**: `beside` |
| B-4 | 6.15.1 trace line `a_{9} = 8 + (9 − 1)−1` drops the `×` before `−1` (a DSL-only defect); the sibling writes `8 + (9 − 1)(−1)`. | 6.15.1 seed 1 | no |

## 9. Conventions

- **U-1. The definition, not the formula for the answer.** A find-`d`,
  find-`n` or find-`r` program states `a_1 + (k − 1)d = a_k` (or
  `a_1·r^(k−1) = a_k`) and calls `sympy.solve`; it does not write the solved form
  `(a_k − a_1)/(k − 1)`. `r` is declared `positive=True` only in the sibling of
  B-3, where the question says so.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- Lint and admission results: see the L6B leaf report (gates file
  `/tmp/claude-1000/b26/gates/L6B.md`); this file does not restate a count that can go stale.
- The copy check of B-1 compares the answer with the listed terms; a copy of another question number (the index) is not a structural copy and is kept.
