# Trace family: fractions.negative_v2

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L34). `lint_records.py` on this file with the band-3 pilot file: see §11.

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for 3.15.1-3.15.3.3; `relation(m1, m2)` or `fill_relation(m1)` for 3.15.4 (DESIGN-GUIDE N-30). The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L34 (bands 2-6 first wave). Date: 2026-09-27. SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record and program in this file is
checked by `./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

The six substages are the signed versions of the band-3 operations: add/sub,
mul/div, two- and three-operator expressions, and comparison. The program is
the transcription of `advanced.md` with one addition: a negative operand, which
the question writes `(-n/d)` or `(-\frac{n}{d})`, is `Fraction(-n, d)` in both
spellings.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 3.15.1 | signed add/sub | `negative_fraction_add_sub` (`negative_v2.py:1135`) | two operands, `+` or `−` |
| 3.15.2 | signed mul/div | `negative_fraction_mul_div` (`:1143`) | two operands, `×` or `÷` |
| 3.15.3.1 | signed, two operators, small | `negative_fraction_mixed_2op_small` (`:1151`) | three operands |
| 3.15.3.2 | signed, two operators | `negative_fraction_mixed_2op` (`:1159`) | three operands, larger denominators |
| 3.15.3.3 | signed, three operators | `negative_fraction_mixed_3op` (`:1167`) | four operands |
| 3.15.4 | signed comparison | `negative_fraction_compare` (`:1175`) | answer `a/b < c/d` (or `>`, `=`) with signs |

`dump_lanes.py --list-module fractions/negative_v2.py` lists exactly these six.
3.15 and 3.15.3 are parent ids with no generator. Each substage has one lane.

```coverage
module: fractions/negative_v2.py
stage | lane | tool | status | note
3.15.1 | negative_fraction_add_sub | python | record | degenerate: a fraction plus or minus the same fraction as written, 1/400 draws (§8 B-1)
3.15.2 | negative_fraction_mul_div | python | record | degenerate: a factor or divisor ±k/k, 31/400 draws (§8 B-1)
3.15.3.1 | negative_fraction_mixed_2op_small | python | record |
3.15.3.2 | negative_fraction_mixed_2op | python | record |
3.15.3.3 | negative_fraction_mixed_3op | python | record |
3.15.4 | negative_fraction_comparison | python | record | verdict with its operands, printed as a tuple (§5)
```

## 2. Tool

`python` for every lane (band 3, STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2`
(difficulty 1.0). Token counts are the sampler's and exclude the EOS id.

### 3.15.1

```text
===== seed 1  tokens 128  answer '-37/60'
Work out $(-1/6) - 9/20$?
<|S|>
<|0|> −1/6 − 9/20
<|1|> $\operatorname{lcm}(6, 20) = 60$
<|2|> −1/6 = -10/60
<|3|> 9/20 = 27/60
<|4|> = -10/60 − 27/60
<|5|> = (-10 − 27)/60
<|6|> = -37/60
<|/S|>
<|A|>
-37/60
<|/A|>

===== seed 2  tokens 142  answer '-5/6'
Evaluate $(-1/3) - \frac{2}{4}$?
<|S|>
<|0|> −1/3 − 2/4
<|1|> $\operatorname{lcm}(3, 4) = 12$
<|2|> −1/3 = -4/12
<|3|> 2/4 = 6/12
<|4|> = -4/12 − 6/12
<|5|> = (-4 − 6)/12
<|6|> = -10/12
<|7|> $\gcd(10, 12) = 2$
<|8|> = -5/6
<|/S|>
<|A|>
-5/6
<|/A|>
```

### 3.15.2

```text
===== seed 1  tokens 93  answer '-3/40'
Work out $5/20 \times (-3/10)$?
<|S|>
<|0|> 5/20 × −3/10
<|1|> $\gcd(5, 10) = 5$ → 1/20 × 3/2
<|2|> = (1 × 3)/(20 × 2)
<|3|> = -3/40
<|/S|>
<|A|>
-3/40
<|/A|>

===== seed 2  tokens 105  answer '13/6'
Evaluate $(-2/4) \div (-3/13)$?
<|S|>
<|0|> −2/4 ÷ −3/13
<|1|> = 2/4 × 13/3
<|2|> = (2 × 13)/(4 × 3)
<|3|> = 26/12
<|4|> $\gcd(26, 12) = 2$
<|5|> = 13/6
<|/S|>
<|A|>
13/6
<|/A|>
```

### 3.15.3.1

```text
===== seed 1  tokens 169  answer '-23/63'
Work out $(-3/3) + (-\frac{8}{9}) ÷ (-7/5)$?
<|S|>
<|0|> −3/3 + −8/9 ÷ −7/5
<|1|> 8/9 × 5/7
<|2|> (8 × 5)/(9 × 7) = 40/63
<|3|> = 40/63
<|4|> $\gcd(3, 63) = 3$
<|5|> $\operatorname{lcm} = 3 × 21 = 63$
<|6|> -3/3 → -63/63
<|7|> -63/63 + 40/63 = -23/63
<|/S|>
<|A|>
-23/63
<|/A|>

===== seed 2  tokens 209  answer '-1/12'
Evaluate $(-1/3) - (-3/6) ÷ 4/2$?
<|S|>
<|0|> −1/3 − −3/6 ÷ 4/2
<|1|> 3/6 × 2/4
<|2|> $\gcd(2, 6) = 2$ → 3/3 × 1/4
<|3|> (3 × 1)/(3 × 4) = 3/12
<|4|> $\gcd(3, 12) = 3$
<|5|> = -1/4
<|6|> $\gcd(3, 4) = 1$
<|7|> $\operatorname{lcm} = 3 × 4 = 12$
<|8|> -1/3 → -4/12
<|9|> -1/4 → -3/12
<|0|> -4/12 − -3/12 = -1/12
<|/S|>
<|A|>
-1/12
<|/A|>
```

### 3.15.3.2

```text
===== seed 1  tokens 236  answer '487/340'
Work out $5/20 - (-\frac{3}{10}) + 15/17$?
<|S|>
<|0|> 5/20 − −3/10 + 15/17
<|1|> $\gcd(20, 10) = 10$
<|2|> $\operatorname{lcm} = 20 × 1 = 20$
<|3|> -3/10 → -6/20
<|4|> 5/20 − -6/20 = 11/20
<|5|> $\gcd(20, 17) = 1$
<|6|> $\operatorname{lcm} = 20 × 17 = 340$
<|7|> 11/20 → 187/340
<|8|> 15/17 → 300/340
<|9|> 187/340 + 300/340 = 487/340
<|/S|>
<|A|>
487/340
<|/A|>

===== seed 2  tokens 222  answer '-41/154'
Evaluate $(-2/4) - (-6/11) ÷ 7/3$?
<|S|>
<|0|> −2/4 − −6/11 ÷ 7/3
<|1|> 6/11 × 3/7
<|2|> (6 × 3)/(11 × 7) = 18/77
<|3|> = -18/77
<|4|> $\gcd(4, 77) = 1$
<|5|> $\operatorname{lcm} = 4 × 77 = 308$
<|6|> -2/4 → -154/308
<|7|> -18/77 → -72/308
<|8|> -154/308 − -72/308 = -82/308
<|9|> $\gcd(82, 308) = 2$
<|0|> = -41/154
<|/S|>
<|A|>
-41/154
<|/A|>
```

### 3.15.3.3

```text
===== seed 1  tokens 306  answer '-211/90'
Work out $5/20 ÷ (-\frac{3}{10}) \div 15/17 + (-\frac{7}{5})$?
<|S|>
<|0|> 5/20 ÷ −3/10 ÷ 15/17 + −7/5
<|1|> 5/20 × 10/3
<|2|> $\gcd(10, 20) = 10$ → 5/2 × 1/3
<|3|> (5 × 1)/(2 × 3) = 5/6
<|4|> = -5/6
<|5|> 5/6 × 17/15
<|6|> $\gcd(5, 15) = 5$ → 1/6 × 17/3
<|7|> (1 × 17)/(6 × 3) = 17/18
<|8|> = -17/18
<|9|> $\gcd(18, 5) = 1$
<|0|> $\operatorname{lcm} = 18 × 5 = 90$
<|1|> -17/18 → -85/90
<|2|> -7/5 → -126/90
<|3|> -85/90 + -126/90 = -211/90
<|/S|>
<|A|>
-211/90
<|/A|>

===== seed 2  tokens 241  answer '18/385'
Evaluate $(-\frac{2}{4}) \times (-6/11) ÷ 7/3 × 6/15$?
<|S|>
<|0|> −2/4 × −6/11 ÷ 7/3 × 6/15
<|1|> $\gcd(6, 4) = 2$ → 2/2 × 3/11
<|2|> (2 × 3)/(2 × 11) = 6/22
<|3|> $\gcd(6, 22) = 2$
<|4|> = 3/11
<|5|> 3/11 × 3/7
<|6|> (3 × 3)/(11 × 7) = 9/77
<|7|> = 9/77
<|8|> $\gcd(9, 15) = 3$ → 3/77 × 6/5
<|9|> (3 × 6)/(77 × 5) = 18/385
<|0|> = 18/385
<|/S|>
<|A|>
18/385
<|/A|>
```

### 3.15.4

```text
===== seed 1  tokens 74  answer '9/38 > −49/6'
Fill in the relation: $\frac{9}{38} ? (-49/6)$.
<|S|>
<|0|> 9/38 ? −49/6
<|1|> (+) > (−)
<|2|> 9/38 > −49/6
<|/S|>
<|A|>
9/38 > −49/6
<|/A|>

===== seed 2  tokens 65  answer '−4/7 < 6/25'
Order $(-4/7)$ and $6/25$.
<|S|>
<|0|> −4/7 ? 6/25
<|1|> (−) < (+)
<|2|> −4/7 < 6/25
<|/S|>
<|A|>
−4/7 < 6/25
<|/A|>
```

## 4. Instance and IR

```text
facts:     n1 := 5, d1 := 20, n2 := 3, d2 := 10, n3 := 15, d3 := 17, n4 := 7, d4 := 5   (3.15.3.3 seed 1)
relations: f1 := n1 ÷ d1,  f2 := −(n2 ÷ d2),  f3 := n3 ÷ d3,  f4 := −(n4 ÷ d4)
           ans := f1 ÷ f2 ÷ f3 + f4
query:     ans
answer_type: rational
```

- A negative operand is a relation `f := −(n ÷ d)`, whatever the spelling. The
  generator writes it `(-{spin_frac(n, d)})` (`negative_v2.py:294`, `:528`,
  `:729`, `:1012`), so the sign sits outside the fraction in both spellings.
- Comparator `type: rational` for the expression lanes (the DSL writes `-7/15`
  with ASCII minus, the guess with U+2212, STYLE.md §3); 3.15.4 `type: record`
  with three `read:` lines.
- Migration note: emit the IR after any operand swap, from the variables that
  build `question_str` (`negative_v2.py:271`, `:507`, `:705`).

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every arithmetic lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes each `n/d` or `\frac{n}{d}` as an unreduced exact fraction, a mixed literal as `w + Fraction(n, d)`, and the operators with their brackets. Two emitters apply, `int/Fraction` (`Fraction(n, d)`) and `sympy numbers` (`sympy.Rational(n, d)`); the draw key picks one (§8.4.3), and both print the same response. The `bind:` slots, predicates and per-spelling templates the text below describes are retired; the `degenerate:` lines are kept. A negative operand written `(-n/d)` or `(-\frac{n}{d})` compiles to `-Fraction(n, d)` in both spellings (the minus of the bracketed fraction), so the spelling no longer changes the program; the rejection of `-Fraction(1, 6)` in §6 predates the op lane. 3.12 and 3.15.4 are `op: search('Fill in', q) => fill_relation(m1)` / `op: relation(m1, m2)`: the program binds both operands as sympy numbers and prints the record `(3/19, '<', 33/74)`, where the template printed the `Fraction` repr (DESIGN-GUIDE N-30). Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

**Signs.** `lane_spec.QuestionAtoms` gives a number its sign only when the
minus stands right before the digits. In `(-1/6)` it does, so `#q1` is `-1`
and `Fraction(#q1, #q2)` fills `Fraction(-1, 6)`. In `(-\frac{3}{9})` the minus
stands before `\frac`, so `#q1` is `3`; the template writes the sign,
`Fraction(-#q1, #q2)`, and fills `Fraction(-3, 9)`. Both spellings give the same
program. So a lane has one program template per pattern of `(-\frac…)`
operands, and its bind lines name the pattern (`\(-\\frac[{}\d]+\)`).

**Operator positions.** As in `advanced.md` §5: the bar of `n/d` and of
`(-n/d)` is an operator token for `oN`, `\frac` has none. The bind lines select
by the exact spelling pattern of the `$...$` span (an operand is `\d+/\d+`,
`\\frac[{}\d]+`, `\(-\d+/\d+\)` or `\(-\\frac[{}\d]+\)`) and name `alt=` and
`@k=oN` for it. A lane with `n` operands has `3^(n-1) · 2` lines. They were
generated by a scratch script from this rule and checked on every draw of seeds
1-400 (§5.1); the lint re-checks every draw (L84, L85).

Largest admitted record of seeds 1-400: seed 133, 78 tokens.

```lane
stage: 3.15.1
lane: negative_fraction_add_sub
tool: python
type: rational
degenerate: n[0] == n[2] and n[1] == n[3]
op: evaluate(m1)
```

```record
stage: 3.15.1
lane: negative_fraction_add_sub
seed: 1
source: sampler
tool: python
kind: value
tokens: 62
---
Work out $(-1/6) - 9/20$?
<|tool|>python
import sympy
print(sympy.Rational(-1, 6) - sympy.Rational(9, 20))
<|/tool|>
<|A|>−37/60<|/A|><|endoftext|>
```

```record
stage: 3.15.1
lane: negative_fraction_add_sub
seed: 2
source: sampler
tool: python
kind: value
tokens: 56
---
Evaluate $(-1/3) - \frac{2}{4}$?
<|tool|>python
from fractions import Fraction
print(Fraction(-1, 3) - Fraction(2, 4))
<|/tool|>
<|A|>−5/6<|/A|><|endoftext|>
```

```record
stage: 3.15.1
lane: negative_fraction_add_sub
seed: 3
source: sampler
tool: python
kind: value
tokens: 65
---
What is $(-\frac{3}{9}) - (-\frac{12}{20})$?
<|tool|>python
from fractions import Fraction
print(Fraction(-3, 9) + Fraction(12, 20))
<|/tool|>
<|A|>4/15<|/A|><|endoftext|>
```

```record
stage: 3.15.1
lane: negative_fraction_add_sub
seed: 4
source: sampler
tool: python
kind: value
tokens: 66
---
What is the value of $\frac{2}{9} + (-\frac{7}{11})$?
<|tool|>python
from fractions import Fraction
print(Fraction(2, 9) - Fraction(7, 11))
<|/tool|>
<|A|>−41/99<|/A|><|endoftext|>
```

```record
stage: 3.15.1
lane: negative_fraction_add_sub
seed: 6
source: sampler
tool: python
kind: value
tokens: 65
---
Find $(-\frac{16}{20}) + 2/4$?
<|tool|>python
import sympy
print(sympy.Rational(-16, 20) + sympy.Rational(2, 4))
<|/tool|>
<|A|>−3/10<|/A|><|endoftext|>
```

```record
stage: 3.15.1
lane: negative_fraction_add_sub
seed: 133
source: sampler
tool: python
kind: value
tokens: 78
---
What is the value of $(-\frac{16}{17}) - (-\frac{6}{13})$?
<|tool|>python
import sympy
print(sympy.Rational(-16, 17) + sympy.Rational(6, 13))
<|/tool|>
<|A|>−106/221<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 133, 77 tokens.

```lane
stage: 3.15.2
lane: negative_fraction_mul_div
tool: python
type: rational
degenerate: n[0] == n[1] or n[2] == n[3]
op: evaluate(m1)
```

```record
stage: 3.15.2
lane: negative_fraction_mul_div
seed: 1
source: sampler
tool: python
kind: value
tokens: 62
---
Work out $5/20 \times (-3/10)$?
<|tool|>python
import sympy
print(sympy.Rational(5, 20) * sympy.Rational(-3, 10))
<|/tool|>
<|A|>−3/40<|/A|><|endoftext|>
```

```record
stage: 3.15.2
lane: negative_fraction_mul_div
seed: 2
source: sampler
tool: python
kind: value
tokens: 61
---
Evaluate $(-2/4) \div (-3/13)$?
<|tool|>python
import sympy
print(sympy.Rational(-2, 4) / sympy.Rational(-3, 13))
<|/tool|>
<|A|>13/6<|/A|><|endoftext|>
```

```record
stage: 3.15.2
lane: negative_fraction_mul_div
seed: 3
source: sampler
tool: python
kind: value
tokens: 65
---
What is $(-8/20) * (-\frac{18}{6})$?
<|tool|>python
import sympy
print(sympy.Rational(-8, 20) * sympy.Rational(-18, 6))
<|/tool|>
<|A|>6/5<|/A|><|endoftext|>
```

```record
stage: 3.15.2
lane: negative_fraction_mul_div
seed: 4
source: sampler
tool: python
kind: value
tokens: 68
---
What is the value of $(-\frac{8}{11}) × \frac{4}{14}$?
<|tool|>python
from fractions import Fraction
print(Fraction(-8, 11) * Fraction(4, 14))
<|/tool|>
<|A|>−16/77<|/A|><|endoftext|>
```

```record
stage: 3.15.2
lane: negative_fraction_mul_div
seed: 11
source: sampler
tool: python
kind: value
tokens: 76
---
Find the value of $(-\frac{15}{19}) / (-\frac{15}{16})$?
<|tool|>python
import sympy
print(sympy.Rational(-15, 19) / sympy.Rational(-15, 16))
<|/tool|>
<|A|>16/19<|/A|><|endoftext|>
```

```record
stage: 3.15.2
lane: negative_fraction_mul_div
seed: 133
source: sampler
tool: python
kind: value
tokens: 77
---
What is the value of $\frac{16}{13} ÷ (-\frac{16}{12})$?
<|tool|>python
import sympy
print(sympy.Rational(16, 13) / sympy.Rational(-16, 12))
<|/tool|>
<|A|>−12/13<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 376, 91 tokens.

```lane
stage: 3.15.3.1
lane: negative_fraction_mixed_2op_small
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.15.3.1
lane: negative_fraction_mixed_2op_small
seed: 1
source: sampler
tool: python
kind: value
tokens: 75
---
Work out $(-3/3) + (-\frac{8}{9}) ÷ (-7/5)$?
<|tool|>python
from fractions import Fraction
print(Fraction(-3, 3) - Fraction(8, 9) / Fraction(-7, 5))
<|/tool|>
<|A|>−23/63<|/A|><|endoftext|>
```

```record
stage: 3.15.3.1
lane: negative_fraction_mixed_2op_small
seed: 2
source: sampler
tool: python
kind: value
tokens: 78
---
Evaluate $(-1/3) - (-3/6) ÷ 4/2$?
<|tool|>python
import sympy
print(sympy.Rational(-1, 3) + sympy.Rational(3, 6) / sympy.Rational(4, 2))
<|/tool|>
<|A|>−1/12<|/A|><|endoftext|>
```

```record
stage: 3.15.3.1
lane: negative_fraction_mixed_2op_small
seed: 4
source: sampler
tool: python
kind: value
tokens: 77
---
What is the value of $(-\frac{4}{6}) * (-7/9) + (-2/2)$?
<|tool|>python
from fractions import Fraction
print(Fraction(-4, 6) * Fraction(-7, 9) - Fraction(2, 2))
<|/tool|>
<|A|>−13/27<|/A|><|endoftext|>
```

```record
stage: 3.15.3.1
lane: negative_fraction_mixed_2op_small
seed: 9
source: sampler
tool: python
kind: value
tokens: 80
---
Figure out $(-\frac{8}{7}) + (-3/2) ÷ (-\frac{8}{3})$?
<|tool|>python
from fractions import Fraction
print(Fraction(-8, 7) - Fraction(3, 2) / Fraction(-8, 3))
<|/tool|>
<|A|>−65/112<|/A|><|endoftext|>
```

```record
stage: 3.15.3.1
lane: negative_fraction_mixed_2op_small
seed: 13
source: sampler
tool: python
kind: value
tokens: 74
---
Calculate $\frac{5}{6} - 3/5 \times (-\frac{4}{4})$?
<|tool|>python
from fractions import Fraction
print(Fraction(5, 6) - Fraction(3, 5) * Fraction(-4, 4))
<|/tool|>
<|A|>43/30<|/A|><|endoftext|>
```

```record
stage: 3.15.3.1
lane: negative_fraction_mixed_2op_small
seed: 25
source: sampler
tool: python
kind: value
tokens: 82
---
Work out $(-\frac{7}{2}) / (-\frac{5}{9}) + (-5/2)$?
<|tool|>python
import sympy
print(sympy.Rational(-7, 2) / sympy.Rational(-5, 9) - sympy.Rational(5, 2))
<|/tool|>
<|A|>19/5<|/A|><|endoftext|>
```

```record
stage: 3.15.3.1
lane: negative_fraction_mixed_2op_small
seed: 376
source: sampler
tool: python
kind: value
tokens: 91
---
What is the value of $(-\frac{7}{9}) - (-\frac{9}{3}) × (-\frac{3}{2})$?
<|tool|>python
import sympy
print(sympy.Rational(-7, 9) + sympy.Rational(9, 3) * sympy.Rational(-3, 2))
<|/tool|>
<|A|>−95/18<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 390, 102 tokens.

```lane
stage: 3.15.3.2
lane: negative_fraction_mixed_2op
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.15.3.2
lane: negative_fraction_mixed_2op
seed: 1
source: sampler
tool: python
kind: value
tokens: 88
---
Work out $5/20 - (-\frac{3}{10}) + 15/17$?
<|tool|>python
import sympy
print(sympy.Rational(5, 20) + sympy.Rational(3, 10) + sympy.Rational(15, 17))
<|/tool|>
<|A|>487/340<|/A|><|endoftext|>
```

```record
stage: 3.15.3.2
lane: negative_fraction_mixed_2op
seed: 2
source: sampler
tool: python
kind: value
tokens: 82
---
Evaluate $(-2/4) - (-6/11) ÷ 7/3$?
<|tool|>python
import sympy
print(sympy.Rational(-2, 4) + sympy.Rational(6, 11) / sympy.Rational(7, 3))
<|/tool|>
<|A|>−41/154<|/A|><|endoftext|>
```

```record
stage: 3.15.3.2
lane: negative_fraction_mixed_2op
seed: 4
source: sampler
tool: python
kind: value
tokens: 92
---
What is the value of $(-\frac{8}{11}) * (-13/17) + (-3/2)$?
<|tool|>python
import sympy
print(sympy.Rational(-8, 11) * sympy.Rational(-13, 17) - sympy.Rational(3, 2))
<|/tool|>
<|A|>−353/374<|/A|><|endoftext|>
```

```record
stage: 3.15.3.2
lane: negative_fraction_mixed_2op
seed: 9
source: sampler
tool: python
kind: value
tokens: 92
---
Figure out $(-\frac{15}{13}) + (-6/2) ÷ (-\frac{15}{4})$?
<|tool|>python
import sympy
print(sympy.Rational(-15, 13) - sympy.Rational(6, 2) / sympy.Rational(-15, 4))
<|/tool|>
<|A|>−23/65<|/A|><|endoftext|>
```

```record
stage: 3.15.3.2
lane: negative_fraction_mixed_2op
seed: 11
source: sampler
tool: python
kind: value
tokens: 89
---
Find the value of $\frac{15}{19} ÷ 15/16 - (-\frac{19}{8})$?
<|tool|>python
from fractions import Fraction
print(Fraction(15, 19) / Fraction(15, 16) + Fraction(19, 8))
<|/tool|>
<|A|>489/152<|/A|><|endoftext|>
```

```record
stage: 3.15.3.2
lane: negative_fraction_mixed_2op
seed: 25
source: sampler
tool: python
kind: value
tokens: 90
---
Work out $(-\frac{13}{2}) / (-\frac{10}{17}) + (-9/3)$?
<|tool|>python
import sympy
print(sympy.Rational(-13, 2) / sympy.Rational(-10, 17) - sympy.Rational(9, 3))
<|/tool|>
<|A|>161/20<|/A|><|endoftext|>
```

```record
stage: 3.15.3.2
lane: negative_fraction_mixed_2op
seed: 278
source: sampler
tool: python
kind: value
tokens: 94
---
Compute $(-\frac{10}{17}) × (-\frac{16}{17}) * (-15/19)$?
<|tool|>python
from fractions import Fraction
print(Fraction(-10, 17) * Fraction(-16, 17) * Fraction(-15, 19))
<|/tool|>
<|A|>−2,400/5,491<|/A|><|endoftext|>
```

```record
stage: 3.15.3.2
lane: negative_fraction_mixed_2op
seed: 390
source: sampler
tool: python
kind: value
tokens: 102
---
Determine the value of $(-\frac{19}{20}) × \frac{17}{19} × (-\frac{17}{16})$?
<|tool|>python
import sympy
print(sympy.Rational(-19, 20) * sympy.Rational(17, 19) * sympy.Rational(-17, 16))
<|/tool|>
<|A|>289/320<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 272, 125 tokens.

```lane
stage: 3.15.3.3
lane: negative_fraction_mixed_3op
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.15.3.3
lane: negative_fraction_mixed_3op
seed: 1
source: sampler
tool: python
kind: value
tokens: 111
---
Work out $5/20 ÷ (-\frac{3}{10}) \div 15/17 + (-\frac{7}{5})$?
<|tool|>python
import sympy
print(sympy.Rational(5, 20) / sympy.Rational(-3, 10) / sympy.Rational(15, 17) - sympy.Rational(7, 5))
<|/tool|>
<|A|>−211/90<|/A|><|endoftext|>
```

```record
stage: 3.15.3.3
lane: negative_fraction_mixed_3op
seed: 2
source: sampler
tool: python
kind: value
tokens: 104
---
Evaluate $(-\frac{2}{4}) \times (-6/11) ÷ 7/3 × 6/15$?
<|tool|>python
import sympy
print(sympy.Rational(-2, 4) * sympy.Rational(-6, 11) / sympy.Rational(7, 3) * sympy.Rational(6, 15))
<|/tool|>
<|A|>18/385<|/A|><|endoftext|>
```

```record
stage: 3.15.3.3
lane: negative_fraction_mixed_3op
seed: 3
source: sampler
tool: python
kind: value
tokens: 113
---
What is $\frac{8}{20} \div (-\frac{12}{17}) / 3/2 \div \frac{16}{10}$?
<|tool|>python
import sympy
print(sympy.Rational(8, 20) / sympy.Rational(-12, 17) / sympy.Rational(3, 2) / sympy.Rational(16, 10))
<|/tool|>
<|A|>−17/72<|/A|><|endoftext|>
```

```record
stage: 3.15.3.3
lane: negative_fraction_mixed_3op
seed: 4
source: sampler
tool: python
kind: value
tokens: 107
---
What is the value of $(-\frac{8}{11}) × (-\frac{13}{17}) \times (-3/2) - (-10/3)$?
<|tool|>python
from fractions import Fraction
print(Fraction(-8, 11) * Fraction(-13, 17) * Fraction(-3, 2) + Fraction(10, 3))
<|/tool|>
<|A|>1,402/561<|/A|><|endoftext|>
```

```record
stage: 3.15.3.3
lane: negative_fraction_mixed_3op
seed: 5
source: sampler
tool: python
kind: value
tokens: 99
---
What is $\frac{9}{13} - \frac{17}{2} / \frac{8}{3} + (-4/13)$?
<|tool|>python
from fractions import Fraction
print(Fraction(9, 13) - Fraction(17, 2) / Fraction(8, 3) - Fraction(4, 13))
<|/tool|>
<|A|>−583/208<|/A|><|endoftext|>
```

```record
stage: 3.15.3.3
lane: negative_fraction_mixed_3op
seed: 7
source: sampler
tool: python
kind: value
tokens: 102
---
Compute $(-\frac{11}{6}) \div 2/4 \div \frac{4}{13} + (-\frac{17}{8})$?
<|tool|>python
from fractions import Fraction
print(Fraction(-11, 6) / Fraction(2, 4) / Fraction(4, 13) - Fraction(17, 8))
<|/tool|>
<|A|>−337/24<|/A|><|endoftext|>
```

```record
stage: 3.15.3.3
lane: negative_fraction_mixed_3op
seed: 278
source: sampler
tool: python
kind: value
tokens: 118
---
Compute $(-\frac{10}{17}) + (-16/17) ÷ (-\frac{15}{19}) + (-\frac{12}{13})$?
<|tool|>python
from fractions import Fraction
print(Fraction(-10, 17) - Fraction(16, 17) / Fraction(-15, 19) - Fraction(12, 13))
<|/tool|>
<|A|>−1,058/3,315<|/A|><|endoftext|>
```

```record
stage: 3.15.3.3
lane: negative_fraction_mixed_3op
seed: 17
source: sampler
tool: python
kind: value
tokens: 123
---
Compute the value of $17/15 \div (-\frac{12}{11}) \times (-\frac{18}{10}) \times (-\frac{1}{9})$?
<|tool|>python
import sympy
print(sympy.Rational(17, 15) / sympy.Rational(-12, 11) * sympy.Rational(-18, 10) * sympy.Rational(-1, 9))
<|/tool|>
<|A|>−187/900<|/A|><|endoftext|>
```

```record
stage: 3.15.3.3
lane: negative_fraction_mixed_3op
seed: 272
source: sampler
tool: python
kind: value
tokens: 125
---
Compute $(-\frac{16}{13}) - (-\frac{16}{12}) ÷ \frac{9}{19} + \frac{17}{12}$?
<|tool|>python
import sympy
print(sympy.Rational(-16, 13) + sympy.Rational(16, 12) / sympy.Rational(9, 19) + sympy.Rational(17, 12))
<|/tool|>
<|A|>4,213/1,404<|/A|><|endoftext|>
```

3.15.4 prints the tuple of the answer's fields, as 3.12 does (`advanced.md`
§5): the first fraction, the relation, the second fraction. The question has
two spellings of the pair, one `$...$` span with ` ? ` or two spans joined by
` and `. The four bind lines spell out the whole pair, one line per sign pattern
(each operand is `(-\frac…)` or one of the other three spellings), so exactly
one line matches each draw and no line is a default.

Largest admitted record of seeds 1-400: seed 38, 111 tokens.

```lane
stage: 3.15.4
lane: negative_fraction_comparison
tool: python
type: record
read: $0 < $1 => ($0, '<', $1)
read: $0 > $1 => ($0, '>', $1)
read: $0 = $1 => ($0, '=', $1)
op: search('Fill in', q) => fill_relation(m1)
op: relation(m1, m2)
```

```record
stage: 3.15.4
lane: negative_fraction_comparison
seed: 1
source: sampler
tool: python
kind: value
tokens: 97
---
Fill in the relation: $\frac{9}{38} ? (-49/6)$.
<|tool|>python
import sympy
x = sympy.Rational(9, 38)
y = sympy.Rational(-49, 6)
print((x, '<' if x < y else '>' if x > y else '=', y))
<|/tool|>
<|A|>9/38 > −49/6<|/A|><|endoftext|>
```

```record
stage: 3.15.4
lane: negative_fraction_comparison
seed: 2
source: sampler
tool: python
kind: value
tokens: 89
---
Order $(-4/7)$ and $6/25$.
<|tool|>python
import sympy
x = sympy.Rational(-4, 7)
y = sympy.Rational(6, 25)
print((x, '<' if x < y else '>' if x > y else '=', y))
<|/tool|>
<|A|>−4/7 < 6/25<|/A|><|endoftext|>
```

```record
stage: 3.15.4
lane: negative_fraction_comparison
seed: 3
source: sampler
tool: python
kind: value
tokens: 101
---
Compare $16/39$ and $(-\frac{35}{10})$.
<|tool|>python
import sympy
x = sympy.Rational(16, 39)
y = sympy.Rational(-35, 10)
print((x, '<' if x < y else '>' if x > y else '=', y))
<|/tool|>
<|A|>16/39 > −35/10<|/A|><|endoftext|>
```

```record
stage: 3.15.4
lane: negative_fraction_comparison
seed: 5
source: sampler
tool: python
kind: value
tokens: 104
---
Order $(-\frac{40}{18})$ and $(-48/24)$.
<|tool|>python
import sympy
x = sympy.Rational(-40, 18)
y = sympy.Rational(-48, 24)
print((x, '<' if x < y else '>' if x > y else '=', y))
<|/tool|>
<|A|>−40/18 < −48/24<|/A|><|endoftext|>
```

```record
stage: 3.15.4
lane: negative_fraction_comparison
seed: 10
source: sampler
tool: python
kind: value
tokens: 106
---
Fill in the relation: $(-\frac{37}{4}) ? (-\frac{28}{32})$.
<|tool|>python
import sympy
x = sympy.Rational(-37, 4)
y = sympy.Rational(-28, 32)
print((x, '<' if x < y else '>' if x > y else '=', y))
<|/tool|>
<|A|>−37/4 < −28/32<|/A|><|endoftext|>
```

```record
stage: 3.15.4
lane: negative_fraction_comparison
seed: 38
source: sampler
tool: python
kind: value
tokens: 111
---
Which relation holds between $(-\frac{41}{28})$ and $(-\frac{28}{50})$?
<|tool|>python
import sympy
x = sympy.Rational(-41, 28)
y = sympy.Rational(-28, 50)
print((x, '<' if x < y else '>' if x > y else '=', y))
<|/tool|>
<|A|>−41/28 < −28/50<|/A|><|endoftext|>
```

### 5.1 Bulk check, seeds 1-400

A scratch script filled every draw of the six lanes (2,400 draws) from the
blocks above, checked each fill against the vendored canonical printer, ran it
in-process and compared the printed value with the DSL answer: 0 mismatches,
0 non-canonical fills, 0 draws without a bind line. The lint repeats it in the
sandbox (L84, L85).

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`, `relation`, `fill_relation`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| Program element | Determined by |
|---|---|
| import line | `Fraction` is used |
| operands, order, signs | the `$...$` span, left to right; `(-n/d)` and `(-\frac{n}{d})` both `Fraction(-n, d)` |
| operators | the glyph at that position (`+`, `\+`, `-`, `\-`, `×`, `\times`, `*`, `÷`, `\div`, ` / `) |
| brackets | none beyond the sign wrappers, which the printer drops (`Fraction(-1, 6) - Fraction(9, 20)`) |
| 3.15.4 names | `x`, `y` (`advanced.md` §9 F-2) |
| guess | the DSL answer with U+2212 minus (STYLE.md §3) |

No hidden choice: exactly one bind line selects each draw; the transcription
under standard precedence gives the DSL answer on 2,000 of 2,000 expression
draws. Same question with two answers inside a stage: 0.

**Sign alone decides many 3.15.4 verdicts.** 265 of 400 draws compare a
negative with a positive fraction (`neg_pos`, `pos_neg`,
`negative_v2.py:982-985`), so the sign decides the relation. That is the
mathematics the stage teaches (a negative number is less than a positive one),
not a tell: the answer is still computed from the question's values, and the
program is the same for every draw.

**Answer equals an operand, or an operand is ±1.** 3.15.3.x draws fractions
`k/k` inside longer expressions (98, 45 and 66 draws); the answer still needs
the other operations, so they stay. In 3.15.2 a factor or divisor `±k/k`
leaves the other operand up to sign (`14/15 × (-\frac{4}{4})` → `−14/15`), so
admission drops it (§8 B-1). 3.15.1 seed 316 `(-1/2) + \frac{1}{2}` → `0` is
dropped for the same reason as the pilot's `a ÷ a` (§8 B-1).

Rejected program forms: `-Fraction(1, 6)` for `(-1/6)` (the sign moves off the
literal in one spelling only, or `+ -Fraction` pairs), `Fraction(1, 6) * -1`
(a hand step), and any form that normalizes a double negative
(`- (-3/10)` to `+ 3/10`; the program keeps the question's subtraction).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | A signed mul/div stage never draws a factor or divisor `±k/k`, and an add/sub stage never pairs a fraction with itself. | 3.15.2: 31/400 (seeds 38, 42, 52, 53, 63, 73, 78, 83, …); 3.15.1: seed 316 | does not block the lanes: `degenerate:` predicates |
| B-2 | An imperative query does not end in `?`. | every §3 record of 3.15.1-3.15.3.3 | does not block |
| B-3 | A sign is written in one place. `(-\frac{3}{9})` and `(-3/9)` put the minus outside the fraction, which reads as `−(3/9)`; the answer writes `−1/3`. The sibling writes a negative fraction as `−3/9` or `\frac{-3}{9}` consistently. | template `negative_v2.py:294` | does not block: both spellings transcribe to `Fraction(-3, 9)` |

## 9. Conventions

None beyond STYLE.md and `advanced.md` §9 (F-1 bind lines, F-2 names).

## 10. Open questions for the maintainer

None.

## 11. Not verified

- The lint and admission runs are in the L34 gates file
  (`/tmp/claude-1000/b26/gates/L34.md`).
- Difficulties other than 1.0 were not sampled.
- A question spelling seeds 1-400 never draw (for example a positive operand
  in parentheses) has no bind line and is rejected at admission as a fill
  error, not filled wrongly.
