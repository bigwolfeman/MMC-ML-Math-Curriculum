# Trace family: decimals.conversions

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L34). `lint_records.py` on this file with the band-4 pilot file: see §11.

Op lanes: migrated (S3-DEC, ruling R-9, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `to_decimal(m1)` for 4.2; `to_fraction(m1)` for 4.3 (W-RES, 2026-10-01: `Fraction('9.2')`, the program the raw template wrote). A decimal answer prints the decimal numeral at the scale the DSL writes (type `decimal`, STYLE §4.3 "Decimal answers"). Prose below that describes a `Fraction('2.50')` program predates R-9; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L34 (bands 2-6 first wave). Date: 2026-09-27. SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record and program in this file is
checked by `./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

Two conversions: a fraction to a decimal (4.2) and a decimal to a fraction
(4.3). The value does not change in a conversion, only its written form, and
STYLE.md §4.4 bans output-formatting code. So each program prints the exact
value of the question's literal (`Fraction(5, 8)`, `Fraction('9.2')`), and the
guess carries the requested form (`0.625`, `46/5`). The typed comparator reads
both sides as the same rational (STYLE.md §7). The conversion itself is learned
in the guess.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 4.2 | fraction to decimal | `decimal_frac_to_dec` (`conversions.py:136`) | answer a terminating decimal |
| 4.3 | decimal to fraction | `decimal_dec_to_frac` (`conversions.py:338`) | answer `p/q` in lowest terms |

`dump_lanes.py --list-module decimals/conversions.py` lists exactly 4.2 and
4.3. Each has one lane.

```coverage
module: decimals/conversions.py
stage | lane | tool | status | note
4.2 | decimal_frac_to_dec | python | record | degenerate: denominator 1, the answer is the numerator, 41/400 draws (§8 B-1)
4.3 | decimal_dec_to_frac | python | record |
```

## 2. Tool

`python` (band 4, STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2`.

### 4.2

```text
===== seed 1  tokens 44  answer '2'
Work out $\frac{2}{1} →$ decimal?
<|S|>
<|0|> $2/1 → 2 ÷ 1$
<|1|> $→ 2$
<|/S|>
<|A|>
2
<|/A|>

===== seed 2  tokens 82  answer '0.5'
Evaluate $\frac{1}{2} →$ decimal?
<|S|>
<|0|> $1/2 → 1 ÷ 2$
<|1|> $10 ÷ 2 = 5$, $2 × 5 = 10$, $10 − 10 = 0$
<|2|> $→ 0.5$
<|/S|>
<|A|>
0.5
<|/A|>
```

### 4.3

```text
===== seed 1  tokens 61  answer '46/5'
Work out $9.2 →$ fraction?
<|S|>
<|0|> $9.2 → 92/10$
<|1|> $\gcd(92,10) = 2$
<|2|> $46/5$
<|/S|>
<|A|>
46/5
<|/A|>

===== seed 2  tokens 59  answer '6/5'
Evaluate $1.2 →$ fraction?
<|S|>
<|0|> $1.2 → 12/10$
<|1|> $\gcd(12,10) = 2$
<|2|> $6/5$
<|/S|>
<|A|>
6/5
<|/A|>
```

## 4. Instance and IR

```text
4.2   facts: n := 5, d := 8          relations: ans := n ÷ d       answer_type: rational (rendered as a decimal)
4.3   facts: x := 9.2 (literal)      relations: ans := x           answer_type: rational (rendered p/q)
```

- 4.2: the fraction is reduced before display (`conversions.py:201-203`) and
  at difficulty 1.0 its denominator is drawn from `[2, 4, 5, 8, 10, 16, 20, 25,
  40, 50, 100, 125, 200]` (all 2-5-smooth), so every answer terminates (0 of
  400 draws repeat). `allow_improper` is on, so a numerator that is a multiple
  of the denominator reduces to denominator 1 (§8 B-1).
  `type: rational` reads `0.625` and the printed `5/8` as one value.
- 4.3: `type: rational` reads `46/5` on both sides.
- Migration note: emit the IR literal as the question writes it (`2/1`,
  `9.2`), not the reduced value.

## 5. Tool records

Largest admitted record of seeds 1-400: seed 103, 54 tokens.

```lane
stage: 4.2
lane: decimal_frac_to_dec
tool: python
type: decimal
degenerate: n[1] == 1
op: to_decimal(m1)
```

```record
stage: 4.2
lane: decimal_frac_to_dec
seed: 2
source: sampler
tool: python
kind: value
tokens: 42
---
Evaluate $\frac{1}{2} →$ decimal?
<|tool|>python
from decimal import Decimal
print(Decimal(1) / Decimal(2))
<|/tool|>
<|A|>0.5<|/A|><|endoftext|>
```

```record
stage: 4.2
lane: decimal_frac_to_dec
seed: 3
source: sampler
tool: python
kind: value
tokens: 41
---
What is $5/8 →$ decimal?
<|tool|>python
from decimal import Decimal
print(Decimal(5) / Decimal(8))
<|/tool|>
<|A|>0.625<|/A|><|endoftext|>
```

```record
stage: 4.2
lane: decimal_frac_to_dec
seed: 118
source: sampler
tool: python
kind: value
tokens: 53
---
Find the value of $\frac{162}{125} →$ decimal?
<|tool|>python
from decimal import Decimal
print(Decimal(162) / 125)
<|/tool|>
<|A|>1.296<|/A|><|endoftext|>
```

```record
stage: 4.2
lane: decimal_frac_to_dec
seed: 103
source: sampler
tool: python
kind: value
tokens: 54
---
Compute the value of $\frac{117}{125} →$ decimal?
<|tool|>python
from decimal import Decimal
print(Decimal(117) / Decimal(125))
<|/tool|>
<|A|>0.936<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 27, 50 tokens.

```lane
stage: 4.3
lane: decimal_dec_to_frac
tool: python
type: rational
op: to_fraction(m1)
```

```record
stage: 4.3
lane: decimal_dec_to_frac
seed: 1
source: sampler
tool: python
kind: value
tokens: 39
---
Work out $9.2 →$ fraction?
<|tool|>python
from fractions import Fraction
print(Fraction('9.2'))
<|/tool|>
<|A|>46/5<|/A|><|endoftext|>
```

```record
stage: 4.3
lane: decimal_dec_to_frac
seed: 2
source: sampler
tool: python
kind: value
tokens: 38
---
Evaluate $1.2 →$ fraction?
<|tool|>python
from fractions import Fraction
print(Fraction('1.2'))
<|/tool|>
<|A|>6/5<|/A|><|endoftext|>
```

```record
stage: 4.3
lane: decimal_dec_to_frac
seed: 17
source: sampler
tool: python
kind: value
tokens: 49
---
Compute the value of $6.455 →$ fraction?
<|tool|>python
from fractions import Fraction
print(Fraction('6.455'))
<|/tool|>
<|A|>1291/200<|/A|><|endoftext|>
```

```record
stage: 4.3
lane: decimal_dec_to_frac
seed: 27
source: sampler
tool: python
kind: value
tokens: 50
---
What is the value of $7.444 →$ fraction?
<|tool|>python
from fractions import Fraction
print(Fraction('7.444'))
<|/tool|>
<|A|>1861/250<|/A|><|endoftext|>
```

### 5.1 Bulk check, seeds 1-400

A scratch script filled every draw of both lanes (800 draws), checked the fill
against the canonical printer, ran it and compared its output with the DSL
answer under `rational`: 0 mismatches. The lint repeats it (L84, L85).

## 6. Contract check

| Program element | Determined by |
|---|---|
| import line | `Fraction` is used |
| 4.2 literal | `n/d` or `\frac{n}{d}` → `Fraction(n, d)` |
| 4.3 literal | the question's decimal digits → `Fraction('9.2')` (STYLE.md §4.3) |
| output | `print` of the `Fraction` (no formatting, STYLE.md §4.4) |
| guess | the DSL answer (`0.625`, `46/5`) |

No hidden choice. Same question with two answers: 0 in both stages.

**Is the program a copy of the question?** Yes in the sense that the value is
the question's literal: a conversion changes no value. The record still
teaches the exact reading of the literal, and the guess teaches the requested
form. The alternative, a program that prints the decimal string, needs
formatting code (`str`, `f"{...}"`, division to a float), which STYLE.md §4.4
bans because it moves the answer's form into the program. 4.2's draws with
denominator 1 (`\frac{2}{1}` → `2`) make even the guess a copy of the question,
so admission drops them (§8 B-1).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies. A phrase such as "as a fraction"
would contradict 4.2's decimal answer and must stay out of any future bank.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | A fraction-to-decimal stage never draws denominator 1. | 4.2: 41/400 draws (seed 1 `\frac{2}{1}` → `2`) | does not block: `degenerate: n[1] == 1` |
| B-2 | The query phrase and the task agree: "Work out $5/8 →$ decimal?" puts the target inside the math span as an arrow. The sibling writes "Write $5/8$ as a decimal." The generator declares `CONVERT_QUERY` in `spin_slots` and uses `COMPUTE_QUERY` in the template (`conversions.py:221-229`, `:431-439`). | every §3 record | does not block |

## 9. Conventions

None beyond STYLE.md.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- The lint and admission runs are in the L34 gates file
  (`/tmp/claude-1000/b26/gates/L34.md`).
- Difficulties other than 1.0 were not sampled.
