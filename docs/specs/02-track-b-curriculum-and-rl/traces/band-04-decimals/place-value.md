# Trace family: decimals.place_value (stage 4.1)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L34). `lint_records.py` on this file with the band-4 pilot file: see §11.

Op lanes: migrated (S3-DEC, ruling R-9, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `digit_at(n1, n2, n3)` for 4.1. A decimal answer prints the decimal numeral at the scale the DSL writes (type `decimal`, STYLE §4.3 "Decimal answers"). Prose below that describes a `Fraction('2.50')` program predates R-9; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L34 (bands 2-6 first wave). Date: 2026-09-27. SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record and program in this file is
checked by `./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

Stage 4.1 asks for the digit of a decimal in a given place. Its question never
says so: it prints the number and the power of ten side by side
("Work out $29.417$ $10^{-2}$?"), which reads as the product `0.29417`, while
the answer is the digit `1`. The question does not state the task, so the old
stage keeps no tool variant; this file designs the corrected sibling.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 4.1 | decimal place value | `decimal_place_value` (`place_value.py:141`) | a digit of a decimal, by power of ten |

`dump_lanes.py --list-module decimals/place_value.py` lists exactly 4.1.

```coverage
module: decimals/place_value.py
stage | lane | tool | status | note
4.1 | decimal_place_value | python | beside | §8 B-1: the question never names the task (the digit in the 10^k place); read as written it is a product
```

## 2. Tool

`python` (band 4, STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 4.1 --seeds 1 2`.

```text
===== seed 1  tokens 51  answer '1'
Work out $29.417$ $10^{-2}$?
<|S|>
<|0|> $29.417$
<|1|> $10^{-2} → 1$
<|/S|>
<|A|>
1
<|/A|>

===== seed 2  tokens 49  answer '5'
Evaluate $2.152$ $10^{-2}$?
<|S|>
<|0|> $2.152$
<|1|> $10^{-2} → 5$
<|/S|>
<|A|>
5
<|/A|>
```

## 4. Instance and IR

```text
facts:     x := 29.417, k := −2               (4.1 seed 1)
relations: ans := floor(x ÷ 10^k) mod 10
query:     ans
answer_type: int
```

The question is `{{COMPUTE_QUERY}} ${number_str}$ ${exp_str}$?`
(`place_value.py:209-211`). The place is drawn from the digits the number has
(`_pick_place`, `place_value.py:103-123`), so every answer is a written digit
(0 of 400 draws ask for a place beyond the number).

## 5. Tool records

The sibling's program states the definition of "the digit in the `10^k` place":
the integer part of `x / 10^k`, modulo 10. `Fraction(10) ** k` keeps the power
exact for a negative `k` (`10 ** -2` is a float in Python), and `#(3)` writes
the exponent in parentheses when it is negative, which is how the canonical
printer writes a negative power (`Fraction(10) ** (-2)`).

```lane
stage: 4.1
lane: decimal_place_value
tool: python
op: digit_at(n1, n2, n3)
```

```record
stage: 4.1
lane: decimal_place_value
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: the question names the task (the digit in the 10^k place); the origin draw's number and place
tokens: 75
---
Which digit of $29.417$ is in the $10^{-2}$ place?
<|tool|>python
from fractions import Fraction
import math
print(math.floor(Fraction('29.417') / Fraction(10) ** (-2)) % 10)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 4.1
lane: decimal_place_value
seed: 4
source: beside
tool: python
kind: value
note: §8 B-1: the question names the task; the origin draw's number and place (10^0, the ones digit)
tokens: 74
---
Which digit of $24.672$ is in the $10^{0}$ place?
<|tool|>python
from fractions import Fraction
import math
print(math.floor(Fraction('24.672') / Fraction(10) ** 0) % 10)
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

## 6. Contract check

Re-judged from the draws of seeds 1-400 (COVERAGE-2 filed 4.1 UNGROUNDED; the
draws agree). All 400 questions have the one shape "<query> $x$ $10^{k}$?", and
the query is a compute verb ("Work out", "Evaluate", "What is the value of").
Nothing in the question says "digit" or "place". Read as written, seed 1 asks
for `29.417 · 10^{-2} = 0.29417`; the DSL answer is `1`, the hundredths digit.
A program that transcribes the question computes the product, not the answer,
so no faithful record exists for the old stage (UNGROUNDED).

The sibling's question fixes the program: the number, the base 10 and the
exponent are its three numbers, in question order. The answer is an integer
0-9 (`type: int`).

Rejected program forms for the sibling: `int(str(x)[i])` (string indexing is
output-format logic, and the index is a hand step), `int(Fraction('29.417') *
100) % 10` (the program negates the exponent itself, a hand step, and truncates
with `int` where the definition is the floor).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | The question names the task: "Which digit of $x$ is in the $10^{k}$ place?" (or a place name: tenths, hundreds). | seeds 1-400: 400/400 questions are "<compute verb> $x$ $10^{k}$?"; seed 1 "Work out $29.417$ $10^{-2}$?" → `1` | blocks: `beside` |
| B-2 | The answer set is the ten digits with no strong mode. The old stage is close (modal `6` on 50/400). | answer distribution, seeds 1-400 | does not block |

## 9. Conventions

None beyond STYLE.md.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- The beside records are design exemplars (STYLE.md §6.3); no sibling
  generator exists yet.
- The lint and admission runs are in the L34 gates file
  (`/tmp/claude-1000/b26/gates/L34.md`).
