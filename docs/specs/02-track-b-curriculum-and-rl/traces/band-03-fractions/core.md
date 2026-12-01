# Trace family: fractions.core_v2

Status: migrated to [STYLE.md](../STYLE.md) v2 (2026-09-26, family agent G1). `lint_records.py` on this file: SUMMARY PASS (v2 rules), violations 0, exit 0; python 29/29 admissible records.

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for every lane. The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Pilot author: Design-02-fractions (2026-09-25). Standardized by: Std-03-04 (2026-09-26). Migrated to v2 by: G1 (2026-09-26). Measured at `3aecfb7`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

Every lane has one program shape: `from fractions import Fraction`, then one
`print` of the question's expression with each fraction or mixed literal
transcribed. The pilot's three-line `divmod` epilogue for mixed answers is gone
(STYLE.md §4.4, R2): a mixed-number answer is printed as the `Fraction`
(`122/9`), the guess stays the DSL answer (`13 5/9`), and the `rational`
comparator reads both.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 3.3 | different-denominator add/sub | `fraction_diff_denom_add_sub` (`core_v2.py:399`) | `a/b ± c/d`, answer `p/q` or integer |
| 3.4 | fraction multiplication | `fraction_multiplication_v2` (`core_v2.py:546`) | `a/b × c/d`, proper operands, answer always `p/q` |
| 3.5 | fraction division | `fraction_division_v2` (`core_v2.py:660`) | `a/b ÷ c/d`, answer `p/q` or integer |
| 3.6 | mixed-number add/sub | `mixed_number_add_sub` (`core_v2.py:780`) | mixed operands, answer mixed, integer or proper |
| 3.7.1 | mixed-number mul/div | `mixed_number_mul_div` (`core_v2.py:942`) | mixed operands, `×` or `÷`, answer mixed, integer or proper |

Substages of the module in other families: none. `dump_lanes.py --list-module
fractions/core_v2.py` lists exactly 3.3, 3.4, 3.5, 3.6, 3.7.1. The class
`fraction_same_denom_add_sub` (`core_v2.py:280`) is defined in this file and
is stage 3.2's second registered generator. Training draws every generator a
substage registers, and so do the tool path, the linter and admission (STYLE.md
§6.5), so this class is drawn for 3.2. A substage has one coverage block, in
the file of its generator 0's module (L77); 3.2's generator 0 is
`fraction_addition_same_denom` in `fractions/operations.py`, so the lane
`fraction_same_denom_add_sub` is covered in [operations.md](operations.md), with
the 3.3 program shape. (Until 2026-09-27 this paragraph said the class was never
drawn for 3.2; that was the tool path's single-generator bug.)

Coverage (every lane of the module over seeds 1-400; each substage has one lane):

```coverage
module: fractions/core_v2.py
stage | lane | tool | status | note
3.3 | fraction_diff_denom_add_sub | python | record |
3.4 | fraction_multiplication | python | record |
3.5 | fraction_division | python | record | degenerate: a fraction divided by the same fraction as written, 16/400 draws (§8 B-7)
3.6 | mixed_number_add_sub | python | record | mixed answer printed as the Fraction; guess keeps the DSL mixed form
3.7.1 | mixed_number_mul_div | python | record | mixed answer printed as the Fraction; guess keeps the DSL mixed form
```

## 2. Tool

`python` for every lane. Band 3 is in bands 0-8, where STYLE.md §6.1 fixes
Python. The instances are exact rational arithmetic, which `fractions.Fraction`
does exactly.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload`
(difficulty 1.0, the sampler default). Token counts are the sampler's. They
exclude the EOS id that `shard_manager.py:1485` appends, so the shard row is one
token longer. `cert_payload` is `None` for all 15 records. On 2026-09-26 each record was still
byte-identical to the sampler's output for its seed.

### 3.3

```text
===== seed 1  tokens 112  answer '1'
Calculate $1/3 \+ 4/6$?
<|S|>
<|0|> 1/3 + 4/6
<|1|> $\operatorname{lcm}(3, 6) = 6$
<|2|> 1/3 = (1 × 2)/(3 × 2) = 2/6
<|3|> = (2 + 4)/6
<|4|> = 6/6
<|5|> $\gcd(6, 6) = 6$
<|6|> = 1
<|/S|>
<|A|>
1
<|/A|>

===== seed 2  tokens 146  answer '25/21'
Compute the value of $1/3 + 6/7$?
<|S|>
<|0|> 1/3 + 6/7
<|1|> $\operatorname{lcm}(3, 7) = 21$
<|2|> 1/3 = (1 × 7)/(3 × 7) = 7/21
<|3|> 6/7 = (6 × 3)/(7 × 3) = 18/21
<|4|> = (7 + 18)/21
<|5|> = 25/21
<|6|> $\gcd(25, 21) = 1$
<|/S|>
<|A|>
25/21
<|/A|>

===== seed 3  tokens 152  answer '27/20'
Find $6/10 + \frac{3}{4}$?
<|S|>
<|0|> 6/10 + 3/4
<|1|> $\operatorname{lcm}(10, 4) = 20$
<|2|> 6/10 = (6 × 2)/(10 × 2) = 12/20
<|3|> 3/4 = (3 × 5)/(4 × 5) = 15/20
<|4|> = (12 + 15)/20
<|5|> = 27/20
<|6|> $\gcd(27, 20) = 1$
<|/S|>
<|A|>
27/20
<|/A|>
```

### 3.4

```text
===== seed 1  tokens 97  answer '1/6'
Calculate $2/4 × 1/3$?
<|S|>
<|0|> 2/4 × 1/3
<|1|> = (2 × 1)/(4 × 3)
<|2|> = 2/12
<|3|> $\gcd(2, 12) = 2$
<|4|> = (2 ÷ 2)/(12 ÷ 2)
<|5|> = 1/6
<|/S|>
<|A|>
1/6
<|/A|>

===== seed 2  tokens 100  answer '1/3'
Compute the value of $\frac{1}{2} × 2/3$?
<|S|>
<|0|> 1/2 × 2/3
<|1|> $\gcd(2, 2) = 2$ → 1 × 1/3
<|2|> = (1 × 1)/(1 × 3)
<|3|> = 1/3
<|4|> $\gcd(1, 3) = 1$
<|/S|>
<|A|>
1/3
<|/A|>

===== seed 3  tokens 104  answer '6/25'
Find $2/5 * \frac{6}{10}$?
<|S|>
<|0|> 2/5 × 6/10
<|1|> $\gcd(2, 10) = 2$ → 1/5 × 6/5
<|2|> = (1 × 6)/(5 × 5)
<|3|> = 6/25
<|4|> $\gcd(6, 25) = 1$
<|/S|>
<|A|>
6/25
<|/A|>
```

### 3.5

```text
===== seed 1  tokens 106  answer '3/2'
Calculate $2/4 ÷ 1/3$?
<|S|>
<|0|> 2/4 ÷ 1/3
<|1|> = 2/4 × 3
<|2|> = (2 × 3)/(4 × 1)
<|3|> = 6/4
<|4|> $\gcd(6, 4) = 2$
<|5|> = (6 ÷ 2)/(4 ÷ 2)
<|6|> = 3/2
<|/S|>
<|A|>
3/2
<|/A|>

===== seed 2  tokens 91  answer '3/4'
Compute the value of $\frac{1}{2} ÷ 2/3$?
<|S|>
<|0|> 1/2 ÷ 2/3
<|1|> = 1/2 × 3/2
<|2|> = (1 × 3)/(2 × 2)
<|3|> = 3/4
<|4|> $\gcd(3, 4) = 1$
<|/S|>
<|A|>
3/4
<|/A|>

===== seed 3  tokens 140  answer '2/3'
Find $2/5 \div \frac{6}{10}$?
<|S|>
<|0|> 2/5 ÷ 6/10
<|1|> = 2/5 × 10/6
<|2|> $\gcd(2, 6) = 2$ → 1/5 × 10/3
<|3|> $\gcd(10, 5) = 5$ → 1 × 2/3
<|4|> = (1 × 2)/(1 × 3)
<|5|> = 2/3
<|6|> $\gcd(2, 3) = 1$
<|/S|>
<|A|>
2/3
<|/A|>
```

### 3.6

```text
===== seed 1  tokens 211  answer '13 5/9'
Calculate $10\frac{2}{3} \+ 2\frac{8}{9}$?
<|S|>
<|0|> 10 2/3 + 2 8/9
<|1|> 10 2/3 = (10 × 3 + 2)/3 = 32/3
<|2|> 2 8/9 = (2 × 9 + 8)/9 = 26/9
<|3|> $\operatorname{lcm}(3, 9) = 9$
<|4|> 32/3 = 96/9
<|5|> 26/9 = 26/9
<|6|> = (96 + 26)/9 = 122/9
<|7|> 122 ÷ 9 = 13 R 5
<|8|> = 13 5/9
<|9|> $\gcd(5, 9) = 1$
<|/S|>
<|A|>
13 5/9
<|/A|>

===== seed 2  tokens 202  answer '6 1/6'
Compute the value of $2\frac{2}{3} + 3\frac{3}{6}$?
<|S|>
<|0|> 2 2/3 + 3 3/6
<|1|> 2 2/3 = (2 × 3 + 2)/3 = 8/3
<|2|> 3 3/6 = (3 × 6 + 3)/6 = 21/6
<|3|> $\operatorname{lcm}(3, 6) = 6$
<|4|> 8/3 = 16/6
<|5|> 21/6 = 21/6
<|6|> = (16 + 21)/6 = 37/6
<|7|> 37 ÷ 6 = 6 R 1
<|8|> = 6 1/6
<|9|> $\gcd(1, 6) = 1$
<|/S|>
<|A|>
6 1/6
<|/A|>

===== seed 3  tokens 241  answer '16 47/90'
Find $10\frac{3}{10} + 6\frac{2}{9}$?
<|S|>
<|0|> 10 3/10 + 6 2/9
<|1|> 10 3/10 = (10 × 10 + 3)/10 = 103/10
<|2|> 6 2/9 = (6 × 9 + 2)/9 = 56/9
<|3|> $\operatorname{lcm}(10, 9) = 90$
<|4|> 103/10 = 927/90
<|5|> 56/9 = 560/90
<|6|> = (927 + 560)/90 = 1,487/90
<|7|> 1,487 ÷ 90 = 16 R 47
<|8|> = 16 47/90
<|9|> $\gcd(47, 90) = 1$
<|/S|>
<|A|>
16 47/90
<|/A|>
```

### 3.7.1

```text
===== seed 1  tokens 195  answer '30 22/27'
Calculate $10\frac{2}{3} × 2\frac{8}{9}$?
<|S|>
<|0|> 10 2/3 × 2 8/9
<|1|> 10 2/3 = (10 × 3 + 2)/3 = 32/3
<|2|> 2 8/9 = (2 × 9 + 8)/9 = 26/9
<|3|> = 32/3 × 26/9
<|4|> = (32 × 26)/(3 × 9)
<|5|> = 832/27
<|6|> 832 ÷ 27 = 30 R 22
<|7|> = 30 22/27
<|8|> $\gcd(22, 27) = 1$
<|/S|>
<|A|>
30 22/27
<|/A|>

===== seed 2  tokens 226  answer '9 1/3'
Compute the value of $2\frac{2}{3} * 3\frac{3}{6}$?
<|S|>
<|0|> 2 2/3 × 3 3/6
<|1|> 2 2/3 = (2 × 3 + 2)/3 = 8/3
<|2|> 3 3/6 = (3 × 6 + 3)/6 = 21/6
<|3|> = 8/3 × 21/6
<|4|> $\gcd(8, 6) = 2$ → 4/3 × 21/3
<|5|> $\gcd(21, 3) = 3$ → 4 × 7/3
<|6|> = (4 × 7)/(1 × 3)
<|7|> = 28/3
<|8|> 28 ÷ 3 = 9 R 1
<|9|> = 9 1/3
<|0|> $\gcd(1, 3) = 1$
<|/S|>
<|A|>
9 1/3
<|/A|>

===== seed 3  tokens 235  answer '64 4/45'
Find $10\frac{3}{10} * 6\frac{2}{9}$?
<|S|>
<|0|> 10 3/10 × 6 2/9
<|1|> 10 3/10 = (10 × 10 + 3)/10 = 103/10
<|2|> 6 2/9 = (6 × 9 + 2)/9 = 56/9
<|3|> = 103/10 × 56/9
<|4|> $\gcd(56, 10) = 2$ → 103/5 × 28/9
<|5|> = (103 × 28)/(5 × 9)
<|6|> = 2,884/45
<|7|> 2,884 ÷ 45 = 64 R 4
<|8|> = 64 4/45
<|9|> $\gcd(4, 45) = 1$
<|/S|>
<|A|>
64 4/45
<|/A|>
```

## 4. Instance and IR

### 4.1 Relations

A fraction literal in the question is **not** a `Fact`. `Fact.value` is a
`Fraction` (`ir/schema.py:143`), and `Fraction(2, 4)` is `1/2`, so a fact would
lose the question's surface `2/4`. A literal is a relation over two integer
facts. The compiler rule "`÷` between integer operands compiles to
`Fraction(a, b)`" (Spec 02 §6.3) then produces `Fraction(2, 4)`, which is the
unreduced literal STYLE.md §4.3 requires.

3.3, 3.4, 3.5 (`op` ∈ {`+`, `−`} in 3.3, `×` in 3.4, `÷` in 3.5):

```text
facts:     n1 := 1, d1 := 3, n2 := 4, d2 := 6            (3.3 seed 1)
relations: f1  := n1 ÷ d1
           f2  := n2 ÷ d2
           ans := f1 op f2
query:     ans
answer_type: rational
```

3.6, 3.7.1 (`op` ∈ {`+`, `−`} in 3.6, {`×`, `÷`} in 3.7.1):

```text
facts:     w1 := 10, n1 := 2, d1 := 3, w2 := 2, n2 := 8, d2 := 9   (3.6 seed 1)
relations: m1  := w1 + (n1 ÷ d1)
           m2  := w2 + (n2 ÷ d2)
           ans := m1 op m2
query:     ans
answer_type: rational
```

Changes from the pilot, each forced by STYLE.md:

- The pilot's `literal: mixed` flag is dropped. It existed to force uniform
  parentheses around a mixed literal (pilot C-4). STYLE.md §4.1 prints the
  expression with `ast.unparse`, which gives the parentheses precedence needs and
  no others, so the relation `w + (n ÷ d)` needs no flag.
- The pilot's `mixed` answer type is dropped. The comparator type is `rational`
  for every lane (STYLE.md §7 reads `3 11/12` as a rational), and the program
  prints the `Fraction`, so the IR renders no mixed form. The DSL answer string
  (`format_mixed`, `core_v2.py:164`) stays the guess.
- Every lane uses comparator `type: rational`, including answers that are
  integers (`1` in 3.3 seed 1) or proper fractions in the mixed stages
  (`22/45` in 3.6 seed 11).

### 4.2 Where the values live, and what the generator must expose

| Stage | Values (after any swap) | Swap that changes operand order | Question built |
|---|---|---|---|
| 3.3 | `n1, d1, n2, d2, op` | `core_v2.py:469-476` (subtraction made non-negative) | `core_v2.py:515-518` |
| 3.4 | `n1, d1, n2, d2` at `core_v2.py:592-597` | none | `core_v2.py:629-632` |
| 3.5 | `n1, d1, n2, d2` at `core_v2.py:708-713` | none | `core_v2.py:745-752` |
| 3.6 | `whole1, n1, d1, whole2, n2, d2, op` | `core_v2.py:855-863` | `core_v2.py:908-911` |
| 3.7.1 | same fields at `core_v2.py:990-996` | none | `core_v2.py:1048-1051` |

Migration note: each generator must emit the IR **after** the swap, from the
same variables that build `question_template`, so the IR operand order is the
question's order. The spun symbol (`\+`, `×`, `\div`, ...) and the literal
spelling (`n/d` or `\frac{n}{d}`) do not enter the IR; only the operator and the
integers do, because both spellings of one literal compile to the same
`Fraction(n, d)`. Today `ir/values.format_number` renders `6/25` as `0.24` and
`parse_number("3 11/12")` raises `IRValueError` (pilot measurement), so the IR
cannot carry these answers until `rational` renders `p/q` and the parser reads
a mixed number.

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every arithmetic lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes each `n/d` or `\frac{n}{d}` as an unreduced exact fraction, a mixed literal as `w + Fraction(n, d)`, and the operators with their brackets. Two emitters apply, `int/Fraction` (`Fraction(n, d)`) and `sympy numbers` (`sympy.Rational(n, d)`); the draw key picks one (§8.4.3), and both print the same response. The `bind:` slots, predicates and per-spelling templates the text below describes are retired; the `degenerate:` lines are kept. Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

Every record below is rendered by `scripts/trace_design/make_record.py` from the
live draw and checked by `scripts/trace_design/lint_records.py`: the question is
the sampler's, the phrase and its position come from the seed (STYLE.md §2.1),
the program runs in a fresh `./.venv/bin/python -I` with no prelude, and its
printed value equals the guess under the `rational` comparator.

Selection per substage: the §3 seeds 1-3; the largest record of the lane in
seeds 1-400, measured as the SmolLM2 token count of the full tool record with
the v2 phrase (3.3 seed 327, 3.4 seed 95, 3.5 seed 369, 3.6 seed 241, 3.7.1 seed
362; v1's largest seeds 230, 302, 290 and 362 are kept); and in 3.5,
3.6 and 3.7.1 one record for each answer form the lane emits (integer: 3.5 seed
12, 3.6 seed 10, 3.7.1 seed 19; proper fraction: 3.6 seed 11, 3.7.1 seed 5).

The body transcribes the question (STYLE.md §4.3):

- `n/d` and `\frac{n}{d}` both become `Fraction(n, d)`, unreduced (`Fraction(4, 6)`).
- A mixed literal `w\frac{n}{d}` becomes `w + Fraction(n, d)`.
- `+`, `\+` become `+`; `-`, `\-`, `−` become `-`; `×`, `\times`, `*` become `*`; `÷`, `\div`, `/` become `/`.
- The printer of STYLE.md §4.1 then fixes the parentheses. Under `+` and `-` the left mixed
  literal loses its parentheses and the right one keeps them
  (`10 + Fraction(2, 3) + (2 + Fraction(8, 9))`); under `*` and `/` both keep
  them (`(10 + Fraction(2, 3)) * (2 + Fraction(8, 9))`). This is the printer's
  output, not a choice.

```lane
stage: 3.3
lane: fraction_diff_denom_add_sub
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.3
lane: fraction_diff_denom_add_sub
seed: 1
source: sampler
tool: python
kind: value
tokens: 54
---
Work out $1/3 \+ 4/6$?
<|tool|>python
import sympy
print(sympy.Rational(1, 3) + sympy.Rational(4, 6))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 3.3
lane: fraction_diff_denom_add_sub
seed: 2
source: sampler
tool: python
kind: value
tokens: 53
---
Evaluate $1/3 + 6/7$?
<|tool|>python
from fractions import Fraction
print(Fraction(1, 3) + Fraction(6, 7))
<|/tool|>
<|A|>25/21<|/A|><|endoftext|>
```

```record
stage: 3.3
lane: fraction_diff_denom_add_sub
seed: 3
source: sampler
tool: python
kind: value
tokens: 57
---
What is $6/10 + \frac{3}{4}$?
<|tool|>python
from fractions import Fraction
print(Fraction(6, 10) + Fraction(3, 4))
<|/tool|>
<|A|>27/20<|/A|><|endoftext|>
```

```record
stage: 3.3
lane: fraction_diff_denom_add_sub
seed: 230
source: sampler
tool: python
kind: value
tokens: 62
---
Find $\frac{1}{6} \+ 7/10$?
<|tool|>python
import sympy
print(sympy.Rational(1, 6) + sympy.Rational(7, 10))
<|/tool|>
<|A|>13/15<|/A|><|endoftext|>
```

```record
stage: 3.3
lane: fraction_diff_denom_add_sub
seed: 327
source: sampler
tool: python
kind: value
tokens: 60
---
Find $\frac{6}{10} \+ \frac{3}{9}$?
<|tool|>python
from fractions import Fraction
print(Fraction(6, 10) + Fraction(3, 9))
<|/tool|>
<|A|>14/15<|/A|><|endoftext|>
```

```lane
stage: 3.4
lane: fraction_multiplication
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.4
lane: fraction_multiplication
seed: 1
source: sampler
tool: python
kind: value
tokens: 51
---
Work out $2/4 × 1/3$?
<|tool|>python
from fractions import Fraction
print(Fraction(2, 4) * Fraction(1, 3))
<|/tool|>
<|A|>1/6<|/A|><|endoftext|>
```

```record
stage: 3.4
lane: fraction_multiplication
seed: 2
source: sampler
tool: python
kind: value
tokens: 54
---
Evaluate $\frac{1}{2} × 2/3$?
<|tool|>python
from fractions import Fraction
print(Fraction(1, 2) * Fraction(2, 3))
<|/tool|>
<|A|>1/3<|/A|><|endoftext|>
```

```record
stage: 3.4
lane: fraction_multiplication
seed: 3
source: sampler
tool: python
kind: value
tokens: 56
---
What is $2/5 * \frac{6}{10}$?
<|tool|>python
from fractions import Fraction
print(Fraction(2, 5) * Fraction(6, 10))
<|/tool|>
<|A|>6/25<|/A|><|endoftext|>
```

```record
stage: 3.4
lane: fraction_multiplication
seed: 302
source: sampler
tool: python
kind: value
tokens: 60
---
Compute $9/10 \times \frac{7}{10}$?
<|tool|>python
from fractions import Fraction
print(Fraction(9, 10) * Fraction(7, 10))
<|/tool|>
<|A|>63/100<|/A|><|endoftext|>
```

```record
stage: 3.4
lane: fraction_multiplication
seed: 95
source: sampler
tool: python
kind: value
tokens: 61
---
Figure out $9/10 \times \frac{3}{10}$?
<|tool|>python
from fractions import Fraction
print(Fraction(9, 10) * Fraction(3, 10))
<|/tool|>
<|A|>27/100<|/A|><|endoftext|>
```

```lane
stage: 3.5
lane: fraction_division
tool: python
type: rational
degenerate: n[0] == n[2] and n[1] == n[3]
op: evaluate(m1)
```

```record
stage: 3.5
lane: fraction_division
seed: 1
source: sampler
tool: python
kind: value
tokens: 52
---
Work out $2/4 ÷ 1/3$?
<|tool|>python
from fractions import Fraction
print(Fraction(2, 4) / Fraction(1, 3))
<|/tool|>
<|A|>3/2<|/A|><|endoftext|>
```

```record
stage: 3.5
lane: fraction_division
seed: 2
source: sampler
tool: python
kind: value
tokens: 59
---
Evaluate $\frac{1}{2} ÷ 2/3$?
<|tool|>python
import sympy
print(sympy.Rational(1, 2) / sympy.Rational(2, 3))
<|/tool|>
<|A|>3/4<|/A|><|endoftext|>
```

```record
stage: 3.5
lane: fraction_division
seed: 3
source: sampler
tool: python
kind: value
tokens: 60
---
What is $2/5 \div \frac{6}{10}$?
<|tool|>python
import sympy
print(sympy.Rational(2, 5) / sympy.Rational(6, 10))
<|/tool|>
<|A|>2/3<|/A|><|endoftext|>
```

```record
stage: 3.5
lane: fraction_division
seed: 12
source: sampler
tool: python
kind: value
tokens: 59
---
What is the value of $6/9 ÷ \frac{2}{6}$?
<|tool|>python
import sympy
print(sympy.Rational(6, 9) / sympy.Rational(2, 6))
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 3.5
lane: fraction_division
seed: 290
source: sampler
tool: python
kind: value
tokens: 61
---
Work out $\frac{8}{10} \div \frac{5}{7}$?
<|tool|>python
from fractions import Fraction
print(Fraction(8, 10) / Fraction(5, 7))
<|/tool|>
<|A|>28/25<|/A|><|endoftext|>
```

```record
stage: 3.5
lane: fraction_division
seed: 369
source: sampler
tool: python
kind: value
tokens: 57
---
Determine $\frac{6}{7} ÷ \frac{2}{6}$?
<|tool|>python
from fractions import Fraction
print(Fraction(6, 7) / Fraction(2, 6))
<|/tool|>
<|A|>18/7<|/A|><|endoftext|>
```

```lane
stage: 3.6
lane: mixed_number_add_sub
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.6
lane: mixed_number_add_sub
seed: 1
source: sampler
tool: python
kind: value
tokens: 71
---
Work out $10\frac{2}{3} \+ 2\frac{8}{9}$?
<|tool|>python
from fractions import Fraction
print(10 + Fraction(2, 3) + (2 + Fraction(8, 9)))
<|/tool|>
<|A|>13 5/9<|/A|><|endoftext|>
```

```record
stage: 3.6
lane: mixed_number_add_sub
seed: 2
source: sampler
tool: python
kind: value
tokens: 71
---
Evaluate $2\frac{2}{3} + 3\frac{3}{6}$?
<|tool|>python
import sympy
print(2 + sympy.Rational(2, 3) + (3 + sympy.Rational(3, 6)))
<|/tool|>
<|A|>6 1/6<|/A|><|endoftext|>
```

```record
stage: 3.6
lane: mixed_number_add_sub
seed: 3
source: sampler
tool: python
kind: value
tokens: 74
---
What is $10\frac{3}{10} + 6\frac{2}{9}$?
<|tool|>python
from fractions import Fraction
print(10 + Fraction(3, 10) + (6 + Fraction(2, 9)))
<|/tool|>
<|A|>16 47/90<|/A|><|endoftext|>
```

```record
stage: 3.6
lane: mixed_number_add_sub
seed: 10
source: sampler
tool: python
kind: value
tokens: 64
---
Compute $7\frac{1}{9} \+ 4\frac{8}{9}$?
<|tool|>python
from fractions import Fraction
print(7 + Fraction(1, 9) + (4 + Fraction(8, 9)))
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 3.6
lane: mixed_number_add_sub
seed: 11
source: sampler
tool: python
kind: value
tokens: 69
---
Find the value of $9\frac{8}{9} − 9\frac{2}{5}$?
<|tool|>python
from fractions import Fraction
print(9 + Fraction(8, 9) - (9 + Fraction(2, 5)))
<|/tool|>
<|A|>22/45<|/A|><|endoftext|>
```

```record
stage: 3.6
lane: mixed_number_add_sub
seed: 362
source: sampler
tool: python
kind: value
tokens: 79
---
What is $10\frac{5}{10} \- 4\frac{6}{10}$?
<|tool|>python
import sympy
print(10 + sympy.Rational(5, 10) - (4 + sympy.Rational(6, 10)))
<|/tool|>
<|A|>5 9/10<|/A|><|endoftext|>
```

```record
stage: 3.6
lane: mixed_number_add_sub
seed: 241
source: sampler
tool: python
kind: value
tokens: 74
---
Determine $6\frac{1}{3} \+ 10\frac{3}{10}$?
<|tool|>python
from fractions import Fraction
print(6 + Fraction(1, 3) + (10 + Fraction(3, 10)))
<|/tool|>
<|A|>16 19/30<|/A|><|endoftext|>
```

```lane
stage: 3.7.1
lane: mixed_number_mul_div
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.7.1
lane: mixed_number_mul_div
seed: 1
source: sampler
tool: python
kind: value
tokens: 72
---
Work out $10\frac{2}{3} × 2\frac{8}{9}$?
<|tool|>python
from fractions import Fraction
print((10 + Fraction(2, 3)) * (2 + Fraction(8, 9)))
<|/tool|>
<|A|>30 22/27<|/A|><|endoftext|>
```

```record
stage: 3.7.1
lane: mixed_number_mul_div
seed: 2
source: sampler
tool: python
kind: value
tokens: 71
---
Evaluate $2\frac{2}{3} * 3\frac{3}{6}$?
<|tool|>python
import sympy
print((2 + sympy.Rational(2, 3)) * (3 + sympy.Rational(3, 6)))
<|/tool|>
<|A|>9 1/3<|/A|><|endoftext|>
```

```record
stage: 3.7.1
lane: mixed_number_mul_div
seed: 3
source: sampler
tool: python
kind: value
tokens: 77
---
What is $10\frac{3}{10} * 6\frac{2}{9}$?
<|tool|>python
import sympy
print((10 + sympy.Rational(3, 10)) * (6 + sympy.Rational(2, 9)))
<|/tool|>
<|A|>64 4/45<|/A|><|endoftext|>
```

```record
stage: 3.7.1
lane: mixed_number_mul_div
seed: 5
source: sampler
tool: python
kind: value
tokens: 74
---
What is $6\frac{1}{10} \div 8\frac{1}{5}$?
<|tool|>python
import sympy
print((6 + sympy.Rational(1, 10)) / (8 + sympy.Rational(1, 5)))
<|/tool|>
<|A|>61/82<|/A|><|endoftext|>
```

```record
stage: 3.7.1
lane: mixed_number_mul_div
seed: 19
source: sampler
tool: python
kind: value
tokens: 70
---
Determine the value of $9\frac{1}{3} × 7\frac{5}{7}$?
<|tool|>python
import sympy
print((9 + sympy.Rational(1, 3)) * (7 + sympy.Rational(5, 7)))
<|/tool|>
<|A|>72<|/A|><|endoftext|>
```

```record
stage: 3.7.1
lane: mixed_number_mul_div
seed: 362
source: sampler
tool: python
kind: value
tokens: 79
---
What is $4\frac{6}{10} ÷ 10\frac{5}{10}$?
<|tool|>python
import sympy
print((4 + sympy.Rational(6, 10)) / (10 + sympy.Rational(5, 10)))
<|/tool|>
<|A|>46/105<|/A|><|endoftext|>
```

### 5.1 Bulk check, seeds 1-400

A scratch script (`/tmp/claude-1000/standardizer/Std-03-04/compile.py`, not
committed) parsed the operands and the operator from the spun question text
only, built each body by the rules above, normalized it with `ast.unparse`,
executed it, and compared the printed value with the DSL answer through the
linter's own `read_guess`, `read_stdout` and `same` functions (`type: rational`).
It ran all 2,000 draws of this family (5 substages × seeds 1-400).

Re-run for v2 by G1 (`/tmp/claude-1000/phaseB/G1/sweep.py`, not committed): the
same check, plus a match of every body against its lane template with the
linter's matcher and a token count with the v2 phrase. 2,000 draws, 0
mismatches, 0 template misses. One lane has a `degenerate:` predicate: 3.5
drops a fraction divided by the same fraction as written (`$6/9 \div 6/9$`,
answer `1`, 16 of 400 draws; `n[0] == n[2] and n[1] == n[3]`), because the
answer needs no computation (§8 B-7). Equal values with different surfaces
(`2/4 ÷ 1/2`) stay: they need the reduction. No operand is a fraction equal to
0 or 1 in seeds 1-400 (checked), and the 14 draws whose answer equals an
operand (3.3: 8, 3.5: 5, 3.6: 1) are `a − b = b` or `a ÷ b = b` coincidences
that need the computation. The body did not change
from v1, so the worst case is the same in the v1 and v2 forms: 3.3 68 (seed
327), 3.4 70 (seed 95), 3.5 69 (seed 369), 3.6 83 (seed 241), 3.7.1 83 (seed
362). The last column of the table below is v1's count with the v1 phrase bank.

| Stage | draws | value mismatches | answer forms | escaped operators `\+` / `\-` | largest tool record (tokens, v1 phrase bank) |
|---|---:|---:|---|---:|---:|
| 3.3 | 400 | 0 | fraction 387, integer 13 | 152 | 70 |
| 3.4 | 400 | 0 | fraction 400 | 0 | 72 |
| 3.5 | 400 | 0 | fraction 341, integer 59 | 0 | 70 |
| 3.6 | 400 | 0 | mixed 325, integer 26, fraction 49 | 172 | 87 |
| 3.7.1 | 400 | 0 | mixed 303, integer 13, fraction 84 | 0 | 87 |

No draw has a negative answer, so the `rational` comparator never meets a
negative mixed number in this family (the pilot's C-8 `divmod` trap is moot
with no `divmod`). Same question with two answers inside a stage: 0 in every
stage. No lane is near the 512 budget; the largest record is 83 tokens (v2 phrase bank).

In 3.5 the operator `/` appears only between two `\frac{}{}` operands (34 of
400 draws), never next to an `n/d` literal, so no question reads `2/4 / 1/3`.
The body rule would still be fixed if it did (a spaced `/` is the operator).

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

The question fixes the program exactly, given STYLE.md.

| Program element | Determined by | Rule |
|---|---|---|
| import line | the program uses `Fraction` | STYLE.md §4.2 |
| operands and their order | the two literals in the `$...$` span, left to right | transcribe; the generator's subtraction swap is already in the question |
| each fraction literal | `n/d` or `\frac{n}{d}` in the question | `Fraction(n, d)`, unreduced (STYLE.md §4.3) |
| each mixed literal | `w\frac{n}{d}` in the question | `w + Fraction(n, d)` (STYLE.md §4.3) |
| operator | the spun symbol | one Python operator per glyph class (§5) |
| parentheses, spacing | the expression | `ast.unparse` (STYLE.md §4.1) |
| names | none | STYLE.md §4.3 names rule: every literal is used once, so none is bound |
| output | `print` of the `Fraction` | STYLE.md §4.4 |
| guess | the DSL answer (`13 5/9`, `25/21`, `1`) | STYLE.md §3 |

Choices the generator makes that the question does not show: none that reach
the program. The RNG draws and the subtraction swap are visible as the final
operand order. The DSL trace's own choices (cross-cancel before or after
multiplying, 3.4 seed 1 against seeds 2 and 3) do not reach the tool record,
because the program performs no step of the hand algorithm.

**Answer form in 3.6 and 3.7.1.** The question says `Compute ...?`, not "as a
mixed number". The guess form is still a function of the question inside band 3:
mixed operands give a mixed answer when the value is above 1 and not an integer,
fraction operands give `p/q` even above 1 (3.3 seed 2 `25/21`). The target is
unique; it is a stage convention the model must learn. §8 B-3 asks the sibling
stage to state the form.

**Answer equals an operand.** 5 of 400 draws of 3.3 answer with the right
operand (`3/6 \- 1/4` → `1/4`, seeds 60, 321, 341, 345, 350). Each is
`a − b = b` with `a = 2b`: the answer is computed, not copied. Not a leak.

Rejected program forms, each a second valid program for the same question:
`Fraction(1, 2)` for `2/4` (hidden reduction), `Fraction('2/4')` (a string where
the question has two integers), `2 / 4` (float), `sympy.Rational(2, 4)` (second
spelling), `Fraction(2, 4) * Fraction(3, 1)` for `2/4 ÷ 1/3` (performs the
flip), `Fraction(32, 3)` for `10\frac{2}{3}` (performs the improper conversion),
and the pilot's `divmod` epilogue (formatting code, STYLE.md §4.4).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies; no phrase in it implies a second
program. The bank is frozen by STYLE.md. The patterns below are the ones this
family would need kept out of any future bank version:

| Phrase pattern | Why |
|---|---|
| "as a decimal", "using floating point" | implies `float` output; the answer is `p/q` or mixed |
| "as a mixed number" in a 3.3-3.5 variant | the DSL answer there is `p/q` even above 1 |
| "simplify first", "find the common denominator" | implies performing a hand step the program does not perform |

## 8. Beside-stage requirements

None of these defects blocks a correct tool record, so every lane keeps status
`record`. Each is a requirement on a corrected sibling stage (R1), filed here;
the old stages are not edited.

| id | requirement for the sibling stage | blocks? | evidence |
|---|---|---|---|
| B-1 | Operator glyphs are math notation only: `+`, `−`, `×`, `÷`, `\times`, `\div`, never `\+` or `\-`. `spin_plus` and `spin_minus` (`core/symbol_spin.py:47-48`) draw `\+` and `\-`, which in LaTeX are a tabbing command and a discretionary hyphen. | does not block: both transcribe to the plain operator | seeds 1-400: `\+`/`\-` in 152 of 400 draws of 3.3 and 172 of 400 of 3.6 (§5.1) |
| B-2 | An imperative query does not end in `?`. The template `{{COMPUTE_QUERY}} $...$?` (`core_v2.py:371, 518, 632, 752, 911, 1051`) gives "Calculate $2/4 × 1/3$?". | does not block | every §3 record |
| B-3 | 3.6 and 3.7.1 state the answer form ("as a mixed number in lowest terms"), since the end model follows instructions and the form is otherwise a stage convention. | does not block: the form is a function of the value inside the stage | §6 |
| B-4 | The mixed add/sub trace never prints an identity conversion. `MixedNumberConvertStrategy` (`reasoning/fractions.py:815-822`) prints `26/9 = 26/9` when a denominator equals the LCD; `LCDAddSubStrategy` (`:485-495`) already skips it. DSL-only. | does not block | §3 3.6 seeds 1 and 2 (`26/9 = 26/9`, `21/6 = 21/6`) |
| B-5 | A reciprocal with numerator 1 keeps its denominator visible. `reasoning/fractions.py:664` renders `2/4 × 3`, and the next line reintroduces `(2 × 3)/(4 × 1)` with no source for the `1`. DSL-only. | does not block | §3 3.5 seed 1 |
| B-6 | Section banners match the registered stage (source cosmetics: "Stage 3.1: Same Denominator" sits above the 3.2 class, `core_v2.py:276, 395, 542, 656, 776, 938`). | does not block | source |
| B-7 | A division stage never divides a fraction by the same fraction as written. The answer of `$a/b \div a/b$` is `1` with no computation. | does not block the lane: admission drops the draws (`degenerate:`, STYLE.md §6.4, REVIEW-1 M-2 class) | 3.5: 16 of 400 draws, every one answers `1` (sweep of §5.1) |

## 9. Conventions

The pilot's conventions C-1 to C-9 and Q-1 are resolved in
[STYLE.md Appendix A.1](../STYLE.md#a1-python-bands): C-2, C-3 adopted; C-1
adopted as the printed form only; C-4 amended to `ast.unparse` parentheses; C-5
(divmod epilogue) and C-9 (ungrouped guess) rejected; C-6 amended (no `ans`,
`q`, `r` names remain); C-7 replaced by the seed-keyed position; C-8 moot; Q-1
decided (no whitespace inside `<|A|>`).

Family-specific, beyond STYLE.md:

| ID | Convention | Reason | Rejected alternative |
|---|---|---|---|
| F-1 | Comparator `type: rational` for every lane, including records whose answer is an integer or a mixed number. | The lane's answer type is the value of a rational expression; the answer form varies by value inside one lane (§5.1), and one type per lane keeps the header a function of the lane. | `int` on integer-answer draws (the type would depend on the value); a `mixed` type (the pilot's proposal; STYLE.md §7 `rational` already reads `3 11/12`). |

## 10. Open questions for the maintainer

- **Q-1 (from pilot Q-3).** Should the 3.6 and 3.7.1 sibling stages state "as a
  mixed number" (B-3)? This changes the DSL question too, so it is a beside-stage
  decision, not a tool-record one.
- **Q-2 (from pilot Q-4).** `\+` and `\-` (B-1) are filed as a sibling-stage
  requirement per R1. Confirm that the siblings drop them rather than keep them
  as robustness noise.

- **Q-3 (REVIEW-1 M-10).** Answered for this family, design unchanged (maintainer
  ruled full weight). The body is a transcription of the question: each literal
  becomes `Fraction(n, d)` or `w + Fraction(n, d)`, and the operator glyph
  becomes a Python operator. Beyond the DSL record it teaches that mapping and
  a no-scratch guess of the reduced result. It teaches no step of the hand
  algorithm (no LCD, no reciprocal), by STYLE.md §4.3. So no lane here teaches
  nothing: the transcription of `\frac{n}{d}`, `n/d` and mixed literals into
  exact Python is new content, but it is learned once and is the same in all
  five lanes.

Pilot Q-1 (whitespace in `<|A|>`) and Q-2 (answer types) are answered by
STYLE.md §2 and §7. Pilot Q-5 (stage 3.2) is answered in §1: 3.2's generator 0 is in
`fractions/operations.py`, so its coverage block (both of its lanes) is in
[operations.md](operations.md).

## 11. Not verified

- The phrase comes from the production bank by the seed rule; no spinner that
  places tool phrases in the shard builder exists yet.
- The v2 sweep runs every body in one Python process, not in the linter's
  fresh `-I` subprocess; the linter runs the documented records that way.
- No `compile()` exists. The bodies are built from the question text by a scratch
  script, not by the Spec 02 compiler from IR; the linter proves each shown
  record runs and prints the guessed value, and §5.1 extends the value check to
  all 2,000 draws of seeds 1-400 in one process (not the §5.2 sandbox).
- No IR record was built; §4 is a design.
- Difficulties other than 1.0 were not sampled.
- Review-only rules this file relies on (STYLE.md §10): the program transcribes
  the question (§4.3), one template per lane (§4.4), and the largest-instance
  record per lane (§9), here chosen by tool-record token count.
