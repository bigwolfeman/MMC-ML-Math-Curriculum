# Trace family: decimals.mixed_and_comparison

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L34). `lint_records.py` on this file with the band-4 pilot file: see §11.

Op lanes: migrated (S3-DEC, ruling R-9, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `decimal_value(m1)` for 4.8.x, `compare(m1, m2)` for 4.9.x. A decimal answer prints the decimal numeral at the scale the DSL writes (type `decimal`, STYLE §4.3 "Decimal answers"). Prose below that describes a `Fraction('2.50')` program predates R-9; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L34 (bands 2-6 first wave). Date: 2026-09-27. SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record and program in this file is
checked by `./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

4.8.1-4.8.3 are two-operand decimal arithmetic with operands of different sizes
and decimal places; their record is the pilot `arithmetic.md` shape,
`print(Fraction('a') op Fraction('b'))`. 4.9.1 and 4.9.2 compare two decimals;
the answer is one of `<`, `>`, `=`, and the program prints it from an exact
comparison of the two `Fraction` values.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 4.8.1 | mixed-scale add/sub | `decimal_add_sub_mixed` (`mixed_and_comparison.py:174`) | `+` or `−`, operands of different sizes (seed 1 `2,931.78 − 73.8`) |
| 4.8.2 | mixed-scale multiplication | `decimal_mul_mixed` (`:372`) | `×` |
| 4.8.3 | mixed-scale division | `decimal_div_mixed` (`:554`) | `÷` or ` / `; an integer dividend on 18/400 draws |
| 4.9.1 | compare, same integer digits | `decimal_compare_small` (`:932`) | answer `<`, `>` or `=` |
| 4.9.2 | compare, mixed digits | `decimal_compare_large` (`:997`) | the first operand may have more integer digits |

`dump_lanes.py --list-module decimals/mixed_and_comparison.py` lists exactly
these five. Each has one lane.

```coverage
module: decimals/mixed_and_comparison.py
stage | lane | tool | status | note
4.8.1 | decimal_add_sub_mixed | python | record |
4.8.2 | decimal_mul_mixed_scale | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 97/400 draws (maintainer ruling W2)
4.8.3 | decimal_div_mixed_scale | python | record |
4.9.1 | decimal_compare_same_dp | python | record | excluded: the "True or false:" query asks for a truth value, 113/400 draws (§8 B-1); degenerate: the same string twice, 26/400 (§8 B-2)
4.9.2 | decimal_compare_mixed_dp | python | record | excluded: "True or false:", 113/400 (§8 B-1); degenerate: the same string twice, 24/400 (§8 B-2); 156/400 same-seed questions equal 4.9.1's (§8 B-3)
```

## 2. Tool

`python` (band 4, STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2`.

### 4.8.1

```text
===== seed 1  tokens 130  answer '2,857.98'
Work out $2,931.78 \- 73.8$?
<|S|>
<|0|> $2,931.780 − 73.800$
<|1|> $2,931,780 − 73,800$
<|2|> $B:0|0|1|1|1|0|0$
<|3|> $= 2,857,980$
<|4|> $dp:3 → 2,857.98$
<|/S|>
<|A|>
2,857.98
<|/A|>

===== seed 2  tokens 106  answer '3,765.1'
Evaluate $3,770.5 − 5.4$?
<|S|>
<|0|> $3,770.5 − 5.4$
<|1|> $37,705 − 54$
<|2|> $B:0|0|0|1|0$
<|3|> $= 37,651$
<|4|> $dp:1 → 3,765.1$
<|/S|>
<|A|>
3,765.1
<|/A|>
```

### 4.8.2

```text
===== seed 1  tokens 250  answer '133,631.3064'
Work out $5,179.508 × 25.8$?
<|S|>
<|0|> $5,179,508 × 258$
<|1|> $5,179,508 × 200 = 1,035,901,600$
<|2|> $5,179,508 × 50 = 258,975,400$
<|3|> $5,179,508 × 8 = 41,436,064$
<|4|> $1,035,901,600 + 258,975,400 + 41,436,064$
<|5|> C:0111111000
<|6|> $= 1,336,313,064$
<|7|> $dp:3+1=4 → 133,631.3064$
<|/S|>
<|A|>
133,631.3064
<|/A|>

===== seed 2  tokens 166  answer '24,204.25'
Evaluate $6,915.5 * 3.5$?
<|S|>
<|0|> $69,155 × 35$
<|1|> $69,155 × 30 = 2,074,650$
<|2|> $69,155 × 5 = 345,775$
<|3|> $2,074,650 + 345,775$
<|4|> C:0111100
<|5|> $= 2,420,425$
<|6|> $dp:1+1=2 → 24,204.25$
<|/S|>
<|A|>
24,204.25
<|/A|>
```

### 4.8.3

```text
===== seed 1  tokens 297  answer '607.98'
Work out $25,656.756 ÷ 42.2$?
<|S|>
<|0|> $×10^{1} → 256,567.56 ÷ 422$
<|1|> $2,565 ÷ 422 = 6$, $422 × 6 = 2,532$, $2,565 − 2,532 = 33$
<|2|> $3,367 ÷ 422 = 7$, $422 × 7 = 2,954$, $3,367 − 2,954 = 413$
<|3|> $4,135 ÷ 422 = 9$, $422 × 9 = 3,798$, $4,135 − 3,798 = 337$
<|4|> $3,376 ÷ 422 = 8$, $422 × 8 = 3,376$, $3,376 − 3,376 = 0$
<|5|> $= 60,798$
<|6|> $dp:2 → 607.98$
<|/S|>
<|A|>
607.98
<|/A|>

===== seed 2  tokens 189  answer '6,048'
Evaluate $38,102.4 ÷ 6.3$?
<|S|>
<|0|> $×10^{1} → 381,024 ÷ 63$
<|1|> $381 ÷ 63 = 6$, $63 × 6 = 378$, $381 − 378 = 3$
<|2|> $302 ÷ 63 = 4$, $63 × 4 = 252$, $302 − 252 = 50$
<|3|> $504 ÷ 63 = 8$, $63 × 8 = 504$, $504 − 504 = 0$
<|4|> $= 6,048$
<|/S|>
<|A|>
6,048
<|/A|>
```

### 4.9.1

```text
===== seed 1  tokens 85  answer '<'
 $42.508$ ? $42.9$
<|S|>
<|0|> $42.508$ vs $\ 42.900$
<|1|> $4 = 4$
<|2|> $2 = 2$
<|3|> $5 < 9$
<|4|> $42.508 < 42.9$
<|/S|>
<|A|>
<
<|/A|>

===== seed 2  tokens 79  answer '='
True or false: $6.5$ ? $6.50$
<|S|>
<|0|> $6.50$ vs $\ 6.50$
<|1|> $6 = 6$
<|2|> $5 = 5$
<|3|> $0 = 0$
<|4|> $6.5 = 6.50$
<|/S|>
<|A|>
=
<|/A|>
```

### 4.9.2

```text
===== seed 1  tokens 85  answer '<'
 $42.508$ ? $42.9$
<|S|>
<|0|> $42.508$ vs $\ 42.900$
<|1|> $4 = 4$
<|2|> $2 = 2$
<|3|> $5 < 9$
<|4|> $42.508 < 42.9$
<|/S|>
<|A|>
<
<|/A|>

===== seed 2  tokens 67  answer '<'
True or false: $6.5$ ? $6.6$
<|S|>
<|0|> $6.5$ vs $\ 6.6$
<|1|> $6 = 6$
<|2|> $5 < 6$
<|3|> $6.5 < 6.6$
<|/S|>
<|A|>
<
<|/A|>
```

## 4. Instance and IR

```text
4.8.x  facts: a := 2,931.78 (literal), b := 73.8 (literal)    relations: ans := a op b     answer_type: rational (decimal)
4.9.x  facts: a := 42.508 (literal), b := 42.9 (literal)      relations: ans := rel(a, b)  answer_type: label {<, >, =}
```

- 4.8.x: `type: rational` (the pilot's F-1); the guess is the DSL decimal with
  thousands commas, the program prints `p/q`.
- 4.9.x: `type: label`. The question is `{{COMPARE_QUERY}} $a$ ? $b$`
  (`mixed_and_comparison.py:911-913`); the operands are written without commas.
- Migration note: emit each literal with the question's digits (trailing zeros
  kept: `6.50` is not `6.5` as text, and 4.9's `=` draws depend on that).

## 5. Tool records

4.8.x: a decimal operand is `Fraction('<digits>')`, an operand written without
a point is an `int` (pilot `arithmetic.md` §5). Each lane has one template per
pattern of integer operands (4.8.3 draws `25656 ÷ 42.2`-style integer
dividends); the bind lines tell a decimal token (`[^\s$]*\.[^\s$]*`) from an
integer one (`[^\s.$]+`). An integer divided by an integer is never written
(it would be a float); no draw has one.

Largest admitted record of seeds 1-400: seed 275, 95 tokens.

```lane
stage: 4.8.1
lane: decimal_add_sub_mixed
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.8.1
lane: decimal_add_sub_mixed
seed: 1
source: sampler
tool: python
kind: value
tokens: 87
---
Work out $2,931.78 \- 73.8$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('2931.78') - Fraction('73.8')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>2,857.98<|/A|><|endoftext|>
```

```record
stage: 4.8.1
lane: decimal_add_sub_mixed
seed: 2
source: sampler
tool: python
kind: value
tokens: 57
---
Evaluate $3,770.5 − 5.4$?
<|tool|>python
from decimal import Decimal
print(Decimal('3770.5') - Decimal('5.4'))
<|/tool|>
<|A|>3,765.1<|/A|><|endoftext|>
```

```record
stage: 4.8.1
lane: decimal_add_sub_mixed
seed: 160
source: sampler
tool: python
kind: value
tokens: 68
---
Find the value of $3,857.729 \- 6.67$?
<|tool|>python
from decimal import Decimal
print(Decimal('3857.729') - Decimal('6.67'))
<|/tool|>
<|A|>3,851.059<|/A|><|endoftext|>
```

```record
stage: 4.8.1
lane: decimal_add_sub_mixed
seed: 85
source: sampler
tool: python
kind: value
tokens: 72
---
Find the value of $6,257.228 \+ 34.473$?
<|tool|>python
from decimal import Decimal
print(Decimal('6257.228') + Decimal('34.473'))
<|/tool|>
<|A|>6,291.701<|/A|><|endoftext|>
```

```record
stage: 4.8.1
lane: decimal_add_sub_mixed
seed: 275
source: sampler
tool: python
kind: value
tokens: 95
---
What is the value of $5,844.184 \- 6.892$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('5844.184') - Fraction('6.892')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>5,837.292<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 93, 98 tokens.

```lane
stage: 4.8.2
lane: decimal_mul_mixed_scale
tool: python
type: decimal
degenerate: n[0] * n[1] >= 100000 or n[0] * n[1] * 100000 % 1 != 0
op: decimal_value(m1)
```

```record
stage: 4.8.2
lane: decimal_mul_mixed_scale
seed: 2
source: sampler
tool: python
kind: value
tokens: 83
---
Evaluate $6,915.5 * 3.5$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('6915.5') * Fraction('3.5')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>24,204.25<|/A|><|endoftext|>
```

```record
stage: 4.8.2
lane: decimal_mul_mixed_scale
seed: 93
source: sampler
tool: python
kind: value
tokens: 98
---
What is the value of $6.095 \times 2,861.364$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('6.095') * Fraction('2861.364')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>17,440.01358<|/A|><|endoftext|>
```

```record
stage: 4.8.2
lane: decimal_mul_mixed_scale
seed: 5
source: sampler
tool: python
kind: value
tokens: 64
---
What is $6.89 * 914.966$?
<|tool|>python
from decimal import Decimal
print(Decimal('6.89') * Decimal('914.966'))
<|/tool|>
<|A|>6,304.11574<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 275, 93 tokens.

```lane
stage: 4.8.3
lane: decimal_div_mixed_scale
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.8.3
lane: decimal_div_mixed_scale
seed: 1
source: sampler
tool: python
kind: value
tokens: 65
---
Work out $25,656.756 ÷ 42.2$?
<|tool|>python
from decimal import Decimal
print(Decimal('25656.756') / Decimal('42.2'))
<|/tool|>
<|A|>607.98<|/A|><|endoftext|>
```

```record
stage: 4.8.3
lane: decimal_div_mixed_scale
seed: 2
source: sampler
tool: python
kind: value
tokens: 58
---
Evaluate $38,102.4 ÷ 6.3$?
<|tool|>python
from decimal import Decimal
print(Decimal('38102.4') / Decimal('6.3'))
<|/tool|>
<|A|>6,048<|/A|><|endoftext|>
```

```record
stage: 4.8.3
lane: decimal_div_mixed_scale
seed: 7
source: sampler
tool: python
kind: value
tokens: 69
---
Compute $1,034 / 1.1$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = 1034 / Fraction('1.1')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>940<|/A|><|endoftext|>
```

```record
stage: 4.8.3
lane: decimal_div_mixed_scale
seed: 160
source: sampler
tool: python
kind: value
tokens: 92
---
Find the value of $48,866.847 ÷ 7.23$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('48866.847') / Fraction('7.23')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>6,758.9<|/A|><|endoftext|>
```

```record
stage: 4.8.3
lane: decimal_div_mixed_scale
seed: 82
source: sampler
tool: python
kind: value
tokens: 69
---
What is the value of $45,305.392 \div 47.993$?
<|tool|>python
from decimal import Decimal
print(Decimal('45305.392') / Decimal('47.993'))
<|/tool|>
<|A|>944<|/A|><|endoftext|>
```

```record
stage: 4.8.3
lane: decimal_div_mixed_scale
seed: 275
source: sampler
tool: python
kind: value
tokens: 93
---
What is the value of $38,400.924 ÷ 6.571$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('38400.924') / Fraction('6.571')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>5,844<|/A|><|endoftext|>
```

4.9.x: the two operands are each read three times, so they are bound (`x`,
`y`; STYLE.md §4.3). The output is a conditional expression over the three
labels, `<` first (STYLE.md §4.4). `Fraction('6.50') == Fraction('6.5')`, so a
trailing-zero tie prints `=`.

Largest admitted record of seeds 1-400: seed 251, 90 tokens.

```lane
stage: 4.9.1
lane: decimal_compare_same_dp
tool: python
exclude: search('True or false', q)
degenerate: search(r'\$([\d.]+)\$ \? \$\1\$', q)
op: compare(m1, m2)
```

```record
stage: 4.9.1
lane: decimal_compare_same_dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
 $42.508$ ? $42.9$
<|tool|>python
from fractions import Fraction
x = Fraction('42.508')
y = Fraction('42.9')
print('<' if x < y else '>' if x > y else '=')
<|/tool|>
<|A|><<|/A|><|endoftext|>
```

```record
stage: 4.9.1
lane: decimal_compare_same_dp
seed: 5
source: sampler
tool: python
kind: value
tokens: 81
---
Is $914.966$ ? $914.99$
<|tool|>python
from fractions import Fraction
x = Fraction('914.966')
y = Fraction('914.99')
print('<' if x < y else '>' if x > y else '=')
<|/tool|>
<|A|><<|/A|><|endoftext|>
```

```record
stage: 4.9.1
lane: decimal_compare_same_dp
seed: 251
source: sampler
tool: python
kind: value
tokens: 90
---
Evaluate $8487.421$ ? $8487.4210$
<|tool|>python
from fractions import Fraction
x = Fraction('8487.421')
y = Fraction('8487.4210')
print('<' if x < y else '>' if x > y else '=')
<|/tool|>
<|A|>=<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 249, 84 tokens.

```lane
stage: 4.9.2
lane: decimal_compare_mixed_dp
tool: python
exclude: search('True or false', q)
degenerate: search(r'\$([\d.]+)\$ \? \$\1\$', q)
op: compare(m1, m2)
```

```record
stage: 4.9.2
lane: decimal_compare_mixed_dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
 $42.508$ ? $42.9$
<|tool|>python
from fractions import Fraction
x = Fraction('42.508')
y = Fraction('42.9')
print('<' if x < y else '>' if x > y else '=')
<|/tool|>
<|A|><<|/A|><|endoftext|>
```

```record
stage: 4.9.2
lane: decimal_compare_mixed_dp
seed: 5
source: sampler
tool: python
kind: value
tokens: 79
---
Is $467.95$ ? $98.668$
<|tool|>python
from fractions import Fraction
x = Fraction('467.95')
y = Fraction('98.668')
print('<' if x < y else '>' if x > y else '=')
<|/tool|>
<|A|>><|/A|><|endoftext|>
```

```record
stage: 4.9.2
lane: decimal_compare_mixed_dp
seed: 135
source: sampler
tool: python
kind: value
tokens: 83
---
Is $696.500$ ? $696.501$
<|tool|>python
from fractions import Fraction
x = Fraction('696.500')
y = Fraction('696.501')
print('<' if x < y else '>' if x > y else '=')
<|/tool|>
<|A|><<|/A|><|endoftext|>
```

```record
stage: 4.9.2
lane: decimal_compare_mixed_dp
seed: 249
source: sampler
tool: python
kind: value
tokens: 84
---
Evaluate $384.883$ ? $384.884$
<|tool|>python
from fractions import Fraction
x = Fraction('384.883')
y = Fraction('384.884')
print('<' if x < y else '>' if x > y else '=')
<|/tool|>
<|A|><<|/A|><|endoftext|>
```

### 5.1 Bulk check, seeds 1-400

A scratch script filled every draw of the five lanes that the predicates keep
(4.8.x: 1,200; 4.9.1: 269; 4.9.2: 269), checked the fill against the canonical
printer, ran it and compared its output with the DSL answer: 0 mismatches. The
lint repeats it (L84, L85).

## 6. Contract check

| Program element | Determined by |
|---|---|
| import line | `Fraction` is used |
| literals | the question's digits, commas removed (`Fraction('2931.78')`); an integer operand as `int` |
| operator | the glyph (`+`, `\+`, `-`, `\-`, `−`, `×`, `\times`, `*`, `÷`, `\div`, ` / `) |
| 4.9 names | `x`, `y` (block constants) |
| output | the `Fraction` (4.8), the relation label (4.9) |
| guess | the DSL answer |

No hidden choice. Same question with two answers: 0 in every stage (4.9.1 and
4.9.2 share 156 questions of the same seed, and they have the same answer in
both stages).

**4.9 re-judged from the draws.** COVERAGE-2 filed 4.9.1 as READY-PY with a
LEAK hint and 4.9.2 as LEAK. The draws say:

- The answer is never written in the question; it is a comparison of the two
  values. Not a leak.
- The "True or false:" query (113/400 in each stage, seed 2 "True or false:
  $6.5$ ? $6.50$" → `=`) asks for a truth value while the answer is a relation
  symbol. The question does not state the task on those draws, so admission
  drops that query form (`exclude:`, §8 B-1). The other three forms (no query,
  "Is", "Evaluate") put the `?` where the relation goes, the same convention as
  3.12's "Fill in the relation".
- The same string on both sides (seed 3 "Is $26.938$ ? $26.938$" → `=`) needs
  no comparison, so admission drops it (`degenerate:`, §8 B-2). A trailing-zero
  tie (seed 7 "Evaluate $766.2$ ? $766.20$" → `=`) is kept: it is the lesson
  the stage names.
- Kept answers: 4.9.1 `=` 106, `>` 83, `<` 80 of 269; 4.9.2 `>` 193, `<` 76.
  4.9.2's skew comes from its shapes (§8 B-4); both labels are drawn, so the
  group is not constant (L53).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies. Phrases that change the answer
("rounded to", "as a fraction") must stay out of any future bank.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | The comparison query states the task ("Fill in the relation: $a$ ? $b$"). The `COMPARE_QUERY` bank gives "True or false:" (a truth-value question answered with `=`) and an empty query (a question that starts with a space and has no verb). | 113/400 "True or false:" and 105/400 empty in each of 4.9.1 and 4.9.2 (seed 2, seed 1) | "True or false:" blocks those draws: `exclude: search('True or false', q)`; the empty query does not block |
| B-2 | A comparison stage never compares a string with itself. | 4.9.1: 26/400 (seeds 3, 10, 17, 37, 63, …); 4.9.2: 24/400 (seeds 3, 14, 69, 100, 107, …) | does not block: `degenerate:` with a back-reference on the operand text |
| B-3 | 4.9.2 draws its own instances. 156 of its 400 questions equal 4.9.1's question of the same seed (the two stages draw from one builder, `_build_comparison_problem`, `mixed_and_comparison.py:832`). | same-seed comparison, seeds 1-400 | does not block |
| B-4 | 4.9.2 puts the operand with more integer digits first and second equally often. Its shapes `(2, 1)` and `(3, 2)` (`config/decimal_stages/comparison.py`) always put the longer one first, so those draws always answer `>`: 193 of 269 kept draws answer `>`. | kept answers, seeds 1-400 | does not block: the answer is still computed and both labels occur |
| B-5 | 4.9.1 ("same dp") keeps its operands at one number of decimal places, or is renamed. 234 of its 269 kept draws have two different numbers of places. | seeds 1-400 | does not block |
| B-6 | An imperative query does not end in `?` (4.8.x "Work out $...$?"). | every 4.8.x §3 record | does not block |

## 9. Conventions

| ID | Convention | Reason | Rejected alternative |
|---|---|---|---|
| F-1 | `type: rational` for 4.8.x, `type: label` for 4.9.x. | 4.8's answers are exact decimals (pilot F-1); 4.9's are three labels. | `type: int` for 4.8.3's integer quotients (the type would depend on the draw). |

## 10. Open questions for the maintainer

None.

## 11. Not verified

- The lint and admission runs are in the L34 gates file
  (`/tmp/claude-1000/b26/gates/L34.md`).
- Difficulties other than 1.0 were not sampled.
- A 4.8.x draw with two integer operands and `÷` has no bind line (it would
  need `Fraction(a, b)`); seeds 1-400 draw none, and admission would reject one
  as a fill error.
