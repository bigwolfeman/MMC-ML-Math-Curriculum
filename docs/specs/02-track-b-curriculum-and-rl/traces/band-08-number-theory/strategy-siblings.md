# Trace family: number_theory.strategy_siblings

Status: new sibling stages written to [STYLE.md](../STYLE.md) v2.1 (2026-09-26), migrated to v2.2 lane blocks (`type:`, `bind:`) by W-SMALL for S22 (2026-09-26); the lint result is in §11.

Op lanes: migrated (Spec 03 T-603, W-NT, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: SIB-BESIDE-B8 (fork of SIB-BESIDE). Date: 2026-09-26. Measured on `feature/new` at `d231276` plus the working tree, SmolLM2-135M tokenizer.

This file holds the four band-8 beside siblings. Each one is a new substage
built next to an old band-8 lane whose tool record the old family file
([strategy.md](strategy.md)) sets to `beside`. The old stages are not edited
(maintainer ruling R1). Each sibling meets one requirement of [strategy.md §8](strategy.md#8-beside-stage-requirements).

| id | beside of | requirement | what the sibling changes |
|---|---|---|---|
| 8.8 | 8.1 `boundary_residue` | strategy.md §8 B-1 | draws the linear coefficient k of n²+kn, so the answer (1−k) mod m is computed, not the constant 0 |
| 8.9 | 8.2, all four lanes | strategy.md §8 B-2 | one neutral question `Decide whether <equation> has an integer solution.`; every equation kind draws both verdicts |
| 8.10 | 8.5 `candidate_accept`, `candidate_reject` | strategy.md §8 B-5, B-5a | one neutral yes/no question for both verdicts; the shift r is never 0 |
| 8.11 | 8.7 `reject_non_coprime_params`, `reject_same_parity_params` | strategy.md §8 B-9, B-10 | valid and invalid Euclid pairs from ranges under one neutral question |

The four stages share one generator module and one tool (Python), and their
programs are the V-closed and E shapes of strategy.md §5.0. So they are one
family file.

## 1. Substages covered

| id | name | generator | lanes (`problem_type`) | how it differs from the others |
|---|---|---|---|---|
| 8.8 | Boundary Class with a Linear Term | `boundary_residue_linear_8_8` | `boundary_residue_linear` | a value (int) |
| 8.9 | Integer Solvability Verdicts | `integer_solvability_8_9` | `sum_two_squares`, `square_congruence`, `linear_congruence`, `crt_pair` | a verdict; four equation shapes, each its own question template |
| 8.10 | Candidate Class Divisibility Check | `candidate_class_8_10` | `candidate_class` | a yes/no verdict |
| 8.11 | Euclid Parameter Primitivity Check | `euclid_param_check_8_11` | `euclid_param_check` | a verdict with the labels of 8.7 |

No lane shares a question template with another lane (template keys differ by
the equation shape in 8.9; the other stages have one lane), so no template
group mixes lanes.

```coverage
module: beside_siblings/number_theory_08.py
stage | lane | tool | status | note
8.8 | boundary_residue_linear | python | record | sibling of 8.1 (strategy.md §8 B-1); k = 1, the old constant answer 0, is a minority draw
8.9 | sum_two_squares | python | record | sibling of 8.2 (strategy.md §8 B-2); both verdicts, no-instances include N ≢ 3 (mod 4)
8.9 | square_congruence | python | record | sibling of 8.2 (strategy.md §8 B-2); both verdicts
8.9 | linear_congruence | python | record | sibling of 8.2 (strategy.md §8 B-2); both verdicts
8.9 | crt_pair | python | record | sibling of 8.2 (strategy.md §8 B-2); both verdicts
8.10 | candidate_class | python | record | sibling of 8.5 (strategy.md §8 B-5); both verdicts under one wording
8.11 | euclid_param_check | python | record | sibling of 8.7 (strategy.md §8 B-9); valid and both kinds of invalid pairs
```

## 2. Tool

`python` for every lane: band 8 is in bands 0-8, where STYLE.md §6.1 fixes
Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds …` (the SmolLM2 counts it prints). The largest DSL records of seeds 1-400 are 182 (8.8), 319 (8.9, a `square_congruence` table at m = 24), 175 (8.10) and 183 (8.11) SmolLM2 tokens; 179, 303, 172 and 179 under the d512 StarCoder2 tokenizer (§11).

```text
stage 8.8  generator boundary_residue_linear_8_8  class olympiad_data.generators.beside_siblings.number_theory_08.BoundaryResidueLinearGenerator

===== seed 1  tokens 154  answer '40'
If $n \equiv 57 \pmod{58}$, find $n^2+19n \pmod{58}$.
<|S|>
<|0|> $57=58-1\equiv -1 \pmod{58}$
<|1|> $n^2+19n\equiv (-1)^2+19(-1) \pmod{58}$
<|2|> $(-1)^2+19(-1)=1-19=-18$
<|3|> $-18+58=40$
<|4|> $n^2+19n\equiv 40 \pmod{58}$
<|/S|>
<|A|>
40
<|/A|>

===== seed 4  tokens 180  answer '989'
If $n \equiv 999 \pmod{1,000}$, find $n^2+12n \pmod{1,000}$.
<|S|>
<|0|> $999=1,000-1\equiv -1 \pmod{1,000}$
<|1|> $n^2+12n\equiv (-1)^2+12(-1) \pmod{1,000}$
<|2|> $(-1)^2+12(-1)=1-12=-11$
<|3|> $-11+1,000=989$
<|4|> $n^2+12n\equiv 989 \pmod{1,000}$
<|/S|>
<|A|>
989
<|/A|>
```

```text
stage 8.9  generator integer_solvability_8_9  class olympiad_data.generators.beside_siblings.number_theory_08.IntegerSolvabilityGenerator

===== seed 1  tokens 155  answer 'no solution'
Decide whether $x^2\equiv 5\pmod{7}$ has an integer solution.
<|S|>
<|0|> $(7-x)^2\equiv x^2 \pmod{7}$
<|1|> $0^2\equiv 0, 1^2\equiv 1, 2^2\equiv 4, 3^2\equiv 2 \pmod{7}$
<|2|> $x^2 \bmod 7\in \{0, 1, 2, 4\}$
<|3|> $5\notin \{0, 1, 2, 4\} \Rightarrow \bot$
<|/S|>
<|A|>
no solution
<|/A|>

===== seed 2  tokens 132  answer 'solution exists'
Decide whether $x^2+y^2=1,721$ has an integer solution.
<|S|>
<|0|> $1,721\in \mathbb{P}$
<|1|> $p\equiv 3 \pmod{4}:\ \varnothing$
<|2|> $v_{p}\equiv 0 \pmod{2}\ \forall p\equiv 3 \pmod{4}$
<|3|> $11^2+40^2=121+1,600=1,721$
<|/S|>
<|A|>
solution exists
<|/A|>

===== seed 7  tokens 112  answer 'no solution'
Decide whether $430x\equiv 79\pmod{1,000}$ has an integer solution.
<|S|>
<|0|> $g=\gcd(430, 1,000)=10$
<|1|> $\exists x \Leftrightarrow 10\mid 79$
<|2|> $79=10\cdot 7+9$
<|3|> $10\nmid 79 \Rightarrow \bot$
<|/S|>
<|A|>
no solution
<|/A|>

===== seed 9  tokens 120  answer 'no solution'
Decide whether the system $x\equiv 5\pmod{21}$, $x\equiv 10\pmod{12}$ has an integer solution.
<|S|>
<|0|> $g=\gcd(21, 12)=3$
<|1|> $\exists x \Leftrightarrow 3\mid 10-5$
<|2|> $10-5=5=3\cdot 1+2$
<|3|> $3\nmid 5 \Rightarrow \bot$
<|/S|>
<|A|>
no solution
<|/A|>

===== seed 14  tokens 119  answer 'no solution'
Decide whether $x^2+y^2=1,935$ has an integer solution.
<|S|>
<|0|> $1,935=3^{2}\cdot 5\cdot 43$
<|1|> $p\equiv 3 \pmod{4}:\ v_{3}=2, v_{43}=1$
<|2|> $v_{43}(1,935)=1\equiv 1 \pmod{2} \Rightarrow \bot$
<|/S|>
<|A|>
no solution
<|/A|>
```

```text
stage 8.10  generator candidate_class_8_10  class olympiad_data.generators.beside_siblings.number_theory_08.CandidateClassGenerator

===== seed 1  tokens 130  answer 'no'
Is $10\mid 6(n-2)$ true for every $n\equiv 9\pmod{10}$?
<|S|>
<|0|> $g=\gcd(6, 10)=2$
<|1|> $10\div 2=5$
<|2|> $10\mid 6(n-2) \Leftrightarrow n\equiv 2 \pmod{5}$
<|3|> $9-2=7=5\cdot 1+2$
<|4|> $2\ne 0 \Rightarrow \bot$
<|/S|>
<|A|>
no
<|/A|>

===== seed 2  tokens 131  answer 'yes'
For $n\equiv 5\pmod{25}$, decide whether $25\mid 10(n-20)$.
<|S|>
<|0|> $g=\gcd(10, 25)=5$
<|1|> $25\div 5=5$
<|2|> $25\mid 10(n-20) \Leftrightarrow n\equiv 20 \pmod{5}$
<|3|> $5-20=-15=5\cdot (-3)+0$
<|4|> $0=0$
<|/S|>
<|A|>
yes
<|/A|>
```

```text
stage 8.11  generator euclid_param_check_8_11  class olympiad_data.generators.beside_siblings.number_theory_08.EuclidParamCheckGenerator

===== seed 1  tokens 118  answer 'not primitive'
Do Euclid parameters $m=6, n=3$ produce a primitive triple?
<|S|>
<|0|> $\gcd(6, 3)=3$
<|1|> $6-3=3\equiv 1 \pmod{2}$
<|2|> $(m^2-n^2, 2mn, m^2+n^2)=(27, 36, 45)$
<|3|> $3^2=9\mid 27, 36, 45$
<|/S|>
<|A|>
not primitive
<|/A|>

===== seed 2  tokens 155  answer 'primitive triple'
Decide whether $m=25, n=6$ in Euclid's formula give a primitive Pythagorean triple.
<|S|>
<|0|> $\gcd(25, 6)=1$
<|1|> $25-6=19\equiv 1 \pmod{2}$
<|2|> $(m^2-n^2, 2mn, m^2+n^2)=(589, 300, 661)$
<|3|> $g=1\wedge 19\equiv 1 \pmod{2} \Rightarrow \gcd(589, 300, 661)=1$
<|/S|>
<|A|>
primitive triple
<|/A|>
```

## 4. Instance and IR

| stage, lane | facts (question data) | computed | answer_type | comparator `type` |
|---|---|---|---|---|
| 8.8 | `m`, `r := m − 1`, `k` | `ans := (r² + k·r) mod m = (1 − k) mod m` | int | `int` |
| 8.9 `sum_two_squares` | `N` | `ok := ∃ x, y ∈ [0, isqrt N]: x² + y² = N` | label | `label` |
| 8.9 `square_congruence` | `t`, `m` | `ok := ∃ x ∈ [0, m): m ∣ x² − t` | label | `label` |
| 8.9 `linear_congruence` | `a`, `b`, `m` | `ok := ∃ x ∈ [0, m): m ∣ a·x − b` | label | `label` |
| 8.9 `crt_pair` | `a`, `m`, `b`, `n` | `ok := ∃ x ∈ [0, lcm(m, n)): x ≡ a (m) ∧ x ≡ b (n)` | label | `label` |
| 8.10 | `c`, `m`, `a`, `r` | `ok := m ∣ a·(c − r)` | label (`yes`/`no`) | `label` |
| 8.11 | `m`, `n` | `ok := gcd(m² − n², 2mn, m² + n²) = 1` | label | `label` |

The generator writes these facts to `Problem.cert_payload` (with
`sibling_family`, `instance`, `branch`, `beside_of`), and the independent
recompute in `certification/oracles/beside_families_b8.py` reads them. Band 8
is a computational certification stage (`traces/computational.py`), so the
certifier checks the trace shape and runs no domain oracle; the recompute runs
in `tests/generators/test_beside_siblings_b8.py`.

## 5. Tool records

Every program is a transcription of the question by its definition (STYLE.md
§4.3): a brute search over one period or the value itself, not the criterion
the DSL trace uses (the gcd gate, the two-squares theorem, the Euclid
parameter conditions). The verdict print is a conditional expression over the
DSL labels, positive label first (STYLE.md §4.4). Numerals are written at every
use (STYLE.md v2.1 §4.3). The search variables follow strategy.md §9 F-2 and
F-3.

#### 8.8 `boundary_residue_linear`

The value `(r² + k·r) mod m` by its definition, with the stated representative r (strategy.md §9 F-1). The records are the first draw and the largest record of seeds 1-400.

```lane
stage: 8.8
lane: boundary_residue_linear
tool: python
type: int
op: search('^Reduce', q) => residue_at_class(m1, n4, n3)
op: residue_at_class(m2, n1, n2)
```

```record
stage: 8.8
lane: boundary_residue_linear
seed: 1
source: sampler
tool: python
kind: value
tokens: 67
---
If $n \equiv 57 \pmod{58}$, find $n^2+19n \pmod{58}$.
<|tool|>python
print((57 ** 2 + 19 * 57) % 58)
<|/tool|>
<|A|>40<|/A|><|endoftext|>
```

```record
stage: 8.8
lane: boundary_residue_linear
seed: 130
source: sampler
tool: python
kind: value
tokens: 99
---
Given $n\equiv 999\pmod{1,000}$, compute the residue of $n^2+31n$ modulo 1,000.
<|tool|>python
import sympy
n = sympy.symbols('n')
print((n ** 2 + 31 * n).subs(n, 999) % 1000)
<|/tool|>
<|A|>970<|/A|><|endoftext|>
```

#### 8.9 `sum_two_squares`

The search over `0..isqrt(N)` (strategy.md §9 F-3). Records: one per verdict, a no-instance with N ≢ 3 (mod 4) (seed 32), and the largest record.

```lane
stage: 8.9
lane: sum_two_squares
tool: python
type: label
op: sum_two_squares(m1)
```

```record
stage: 8.9
lane: sum_two_squares
seed: 2
source: sampler
tool: python
kind: value
tokens: 95
---
Decide whether $x^2+y^2=1,721$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if all(sympy.multiplicity(p, 1721) % 2 == 0 for p in sympy.primefactors(1721) if p % 4 == 3) else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```record
stage: 8.9
lane: sum_two_squares
seed: 14
source: sampler
tool: python
kind: value
tokens: 101
---
Decide whether $x^2+y^2=1,935$ has an integer solution.
<|tool|>python
import math
print('solution exists' if any(math.isqrt(1935 - x ** 2) ** 2 == 1935 - x ** 2 for x in range(math.isqrt(1935) + 1)) else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.9
lane: sum_two_squares
seed: 32
source: sampler
tool: python
kind: value
tokens: 90
---
Is there an integer solution of $x^2+y^2=630$?
<|tool|>python
import sympy
print('solution exists' if all(sympy.multiplicity(p, 630) % 2 == 0 for p in sympy.primefactors(630) if p % 4 == 3) else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.9
lane: sum_two_squares
seed: 66
source: sampler
tool: python
kind: value
tokens: 101
---
Decide whether $x^2+y^2=1,901$ has an integer solution.
<|tool|>python
import math
print('solution exists' if any(math.isqrt(1901 - x ** 2) ** 2 == 1901 - x ** 2 for x in range(math.isqrt(1901) + 1)) else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

#### 8.9 `square_congruence`

The search over one period, `range(m)`. Records: one per verdict and the largest record.

```lane
stage: 8.9
lane: square_congruence
tool: python
type: label
op: square_mod_solvable(n2, n3)
```

```record
stage: 8.9
lane: square_congruence
seed: 1
source: sampler
tool: python
kind: value
tokens: 65
---
Decide whether $x^2\equiv 5\pmod{7}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if sympy.sqrt_mod(5, 7) is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.9
lane: square_congruence
seed: 4
source: sampler
tool: python
kind: value
tokens: 67
---
Decide whether $x^2\equiv 9\pmod{17}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if sympy.is_quad_residue(9, 17) else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```record
stage: 8.9
lane: square_congruence
seed: 161
source: sampler
tool: python
kind: value
tokens: 69
---
Decide whether $x^2\equiv 11\pmod{12}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if sympy.sqrt_mod(11, 12) is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

#### 8.9 `linear_congruence`

The search over one period, `range(m)`. Records: one per verdict and the largest record.

```lane
stage: 8.9
lane: linear_congruence
tool: python
type: label
op: linear_mod_solvable(n1, n2, n3)
```

```record
stage: 8.9
lane: linear_congruence
seed: 5
source: sampler
tool: python
kind: value
tokens: 70
---
Decide whether $3x\equiv 22\pmod{39}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if 22 % sympy.gcd(3, 39) == 0 else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.9
lane: linear_congruence
seed: 13
source: sampler
tool: python
kind: value
tokens: 70
---
Decide whether $56x\equiv 42\pmod{57}$ has an integer solution.
<|tool|>python
import math
print('solution exists' if 42 % math.gcd(56, 57) == 0 else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```record
stage: 8.9
lane: linear_congruence
seed: 234
source: sampler
tool: python
kind: value
tokens: 79
---
Decide whether $519x\equiv 893\pmod{1,000}$ has an integer solution.
<|tool|>python
import math
print('solution exists' if 893 % math.gcd(519, 1000) == 0 else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

#### 8.9 `crt_pair`

The search over one period, `range(math.lcm(m, n))`. Records: one per verdict and the largest record.

```lane
stage: 8.9
lane: crt_pair
tool: python
type: label
op: crt_solvable(n1, n2, n3, n4)
```

```record
stage: 8.9
lane: crt_pair
seed: 9
source: sampler
tool: python
kind: value
tokens: 103
---
Decide whether the system $x\equiv 5\pmod{21}$, $x\equiv 10\pmod{12}$ has an integer solution.
<|tool|>python
import math
print('solution exists' if any(x % 21 == 5 and x % 12 == 10 for x in range(math.lcm(21, 12))) else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 8.9
lane: crt_pair
seed: 12
source: sampler
tool: python
kind: value
tokens: 83
---
Decide whether the system $x\equiv 8\pmod{9}$, $x\equiv 1\pmod{5}$ has an integer solution.
<|tool|>python
import math
print('solution exists' if (8 - 1) % math.gcd(9, 5) == 0 else 'no solution')
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

```record
stage: 8.9
lane: crt_pair
seed: 251
source: sampler
tool: python
kind: value
tokens: 99
---
Decide whether the system $x\equiv 14\pmod{20}$, $x\equiv 12\pmod{16}$ has an integer solution.
<|tool|>python
import sympy
print('solution exists' if sympy.ntheory.modular.crt([20, 16], [14, 12]) is not None else 'no solution')
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

#### 8.10 `candidate_class`

`a·(n − r) mod m` depends only on n modulo m, so the stated representative c decides the class (strategy.md §9 F-1). Records: one per verdict and the largest record.

```lane
stage: 8.10
lane: candidate_class
tool: python
type: label
op: search('^Is', q) => divides_at_class(m1, n4, n5)
op: divides_at_class(m2, n1, n2)
```

```record
stage: 8.10
lane: candidate_class
seed: 1
source: sampler
tool: python
kind: value
tokens: 67
---
Is $10\mid 6(n-2)$ true for every $n\equiv 9\pmod{10}$?
<|tool|>python
print('yes' if 6 * (9 - 2) % 10 == 0 else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

```record
stage: 8.10
lane: candidate_class
seed: 2
source: sampler
tool: python
kind: value
tokens: 71
---
For $n\equiv 5\pmod{25}$, decide whether $25\mid 10(n-20)$.
<|tool|>python
print('yes' if 10 * (5 - 20) % 25 == 0 else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.10
lane: candidate_class
seed: 161
source: sampler
tool: python
kind: value
tokens: 108
---
For $n\equiv 947\pmod{1,000}$, decide whether $1,000\mid 3(n-773)$.
<|tool|>python
import sympy
n = sympy.symbols('n')
print('yes' if sympy.Mod(3 * (n - 773), 1000).subs(n, 947) == 0 else 'no')
<|/tool|>
<|A|>no<|/A|><|endoftext|>
```

#### 8.11 `euclid_param_check`

The gcd of the Euclid triple, the definition of primitive. Records: one per verdict, a same-parity pair (seed 7), and the largest record.

```lane
stage: 8.11
lane: euclid_param_check
tool: python
type: label
op: search('Is the triple', q) => euclid_params_primitive(n6, n7)
op: euclid_params_primitive(n1, n2)
```

```record
stage: 8.11
lane: euclid_param_check
seed: 1
source: sampler
tool: python
kind: value
tokens: 85
---
Do Euclid parameters $m=6, n=3$ produce a primitive triple?
<|tool|>python
import math
print('primitive triple' if math.gcd(6 ** 2 - 3 ** 2, 2 * 6 * 3, 6 ** 2 + 3 ** 2) == 1 else 'not primitive')
<|/tool|>
<|A|>not primitive<|/A|><|endoftext|>
```

```record
stage: 8.11
lane: euclid_param_check
seed: 2
source: sampler
tool: python
kind: value
tokens: 82
---
Decide whether $m=25, n=6$ in Euclid's formula give a primitive Pythagorean triple.
<|tool|>python
import sympy
print('primitive triple' if sympy.igcd(25, 6) == 1 and (25 - 6) % 2 == 1 else 'not primitive')
<|/tool|>
<|A|>primitive triple<|/A|><|endoftext|>
```

```record
stage: 8.11
lane: euclid_param_check
seed: 7
source: sampler
tool: python
kind: value
tokens: 81
---
Decide whether $m=5, n=1$ in Euclid's formula give a primitive Pythagorean triple.
<|tool|>python
import math
print('primitive triple' if math.gcd(5 ** 2 - 1, 2 * 5, 5 ** 2 + 1) == 1 else 'not primitive')
<|/tool|>
<|A|>not primitive<|/A|><|endoftext|>
```

```record
stage: 8.11
lane: euclid_param_check
seed: 70
source: sampler
tool: python
kind: value
tokens: 96
---
Is the triple $(m^2-n^2, 2mn, m^2+n^2)$ for $m=44, n=27$ primitive?
<|tool|>python
import math
print('primitive triple' if math.gcd(44, 27) == 1 and (44 - 27) % 2 == 1 else 'not primitive')
<|/tool|>
<|A|>primitive triple<|/A|><|endoftext|>
```

## 6. Contract check

- 8.8: the question states m, the class r = m − 1 and k; the trace is
  substitute n ≡ −1, evaluate 1 − k, add m once when 1 − k < 0 (branch `k>1`),
  conclude. The only data-dependent shape choice is the `reduce` line, and
  1 − k < 0 decides it.
- 8.9: the equation shape names the lane, and each lane has one trace
  procedure. `sum_two_squares`: factor N, list the primes p ≡ 3 (mod 4) with
  their exponents, then either the first odd exponent (no solution) or the
  criterion line and the witness with the smallest x (solution exists).
  `square_congruence`: the symmetry (m − x)² ≡ x², the table for
  x = 0..⌊m/2⌋, the residue set, membership (with the smallest witness) or
  non-membership. `linear_congruence` and `crt_pair`: the gcd, the
  divisibility gate, the division with remainder, accept or contradiction.
  Every branch is a function of the data.
- 8.10: gcd, reduced modulus m/g, the reduced gate n ≡ r (mod m/g), c − r
  divided by m/g, remainder zero or not.
- 8.11: gcd(m, n), the parity of m − n, the Euclid triple, then the criterion
  (valid) or a common factor: g² when gcd(m, n) = g > 1 (checked first), else 2
  when m − n is even.
- No choice is hidden: the generator draws the verdict first, then data that
  meet it, and the question shows every datum the trace and the program use.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

These stages are the siblings; they add no new requirement. A defect found in
them is a requirement for a later sibling:

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | none found | seeds 1-400 of 8.8-8.11, gates in §11 | no |

## 9. Conventions

- **S-1. Labels.** 8.9 keeps strategy.md §9 F-7 (`solution exists` / `no
  solution`); 8.10 keeps the old 8.5 labels `yes` / `no`, because the question
  is a yes/no question; 8.11 keeps the old 8.7 labels `primitive triple` /
  `not primitive`.
- **S-2. A draw whose answer equals a question number is redrawn in 8.8.**
  k = 2 gives the answer r (a copy), 2k ≡ 1 (mod m) gives k, and k = m − 1
  gives 2, the exponent. Rejected: keeping them and dropping them at admission
  with `degenerate:` (the sibling is new, so it does not draw them at all).
- **S-3. `sum_two_squares` no-instances are any non-representable N in
  [10, 2000].** The old lane drew only N ≡ 3 (mod 4), which a mod-4 rule
  decides; the sibling also draws N such as 21 = 3·7, so the lane teaches the
  whole criterion. Rejected: only N ≡ 3 (mod 4) (it teaches a false rule
  "N ≢ 3 (mod 4) ⇒ solvable").

## 10. Open questions for the maintainer

- Band 8 runs no domain oracle (computational certification mode). The
  independent recompute exists and is tested, but the training data path does
  not call it. Should computational stages run the sibling oracle too?

## 11. Not verified

Lint: `lint_records.py band-08-number-theory/strategy-siblings.md --jobs 1` from the STYLE v2.1 snapshot
(`/tmp/claude-1000/sib/SIB-BESIDE/lint21`), 2026-09-26:
`SUMMARY PASS (v2 rules): admissible records 22 (22 pass, 0 fail; python 22/22, lean 0/0), violations 0`.

- v2.2 (W-SMALL for S22, 2026-09-26): each lane block carries `type:` and `bind:` lines and no
  record header carries `type:`. The v2.2 linter passes the file with the other W-SMALL files;
  the command and its SUMMARY line are in the S22 hand-fix report. The v2.1 lint line above is
  kept as history.
- Band 8 is a computational certification stage. The certifier does not run domain oracles for
  it, so `beside_families_b8.py` runs only in `tests/generators/test_beside_siblings_b8.py`.
  Training-time certification of 8.8-8.11 checks the trace shape and not the answer.
- The old family file `strategy.md` is not edited. Its §8 B-1/B-2/B-5/B-9 rows do not yet point
  to these siblings.
- No training run has consumed 8.8-8.11. Learnability is not measured.
