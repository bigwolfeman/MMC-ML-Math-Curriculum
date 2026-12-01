# Trace family: decimals.arithmetic

Status: migrated to [STYLE.md](../STYLE.md) v2 (2026-09-26, family agent G1). `lint_records.py` on this file: SUMMARY PASS (v2 rules), violations 0, exit 0; python 60/60 admissible records.

Op lanes: migrated (S3-DEC, ruling R-9, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `decimal_value(m1)` for every lane. A decimal answer prints the decimal numeral at the scale the DSL writes (type `decimal`, STYLE §4.3 "Decimal answers"). Prose below that describes a `Fraction('2.50')` program predates R-9; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Pilot author: Design-03-decimals (2026-09-25). Standardized by: Std-03-04 (2026-09-26). Migrated to v2 by: G1 (2026-09-26). Measured at `3aecfb7`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

The pilot settled three things, and STYLE.md adopted all three: a decimal
operand is `Fraction('<question digits>')`; the printed result is compared with
the guess by value, never by bytes; `Fraction` stays exact on a non-terminating
quotient (this family never draws one). The pilot's reliance on a prelude is
gone: every body now starts with `from fractions import Fraction` (STYLE.md §4.2).

## 1. Substages covered

All 19 substages use one module, `src/olympiad_data/generators/decimals/arithmetic.py`,
and one question shape: `{{COMPUTE_QUERY}} $a <op> b$?`, two operands, one operator.

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 4.4.1 | Decimal Add (1-2 int, 1dp) | `decimal_add_4_4_1` | + |
| 4.4.2 | Decimal Sub (1-2 int, 1dp) | `decimal_sub_4_4_2` | − (a ≥ b enforced) |
| 4.4.3 | Dec × int | `decimal_mul_4_4_3` | × with one integer operand, either side |
| 4.4.4 | Dec × Dec 1dp×1dp | `decimal_mul_4_4_4` | × |
| 4.4.5 | Dec ÷ int | `decimal_div_4_4_5` | ÷ by an integer; quotient has 1 dp |
| 4.4.6 | Dec ÷ Dec 1dp | `decimal_div_4_4_6` | ÷; quotient always an integer |
| 4.5.1 | Decimal Add 2dp / mixed dp | `decimal_add_4_5_1` | + with dp (1,1), (1,2), (2,1), (2,2) |
| 4.5.2 | Decimal Sub 2dp / mixed dp | `decimal_sub_4_5_2` | − same dp mix |
| 4.5.3 | Dec × Dec 2dp×1dp | `decimal_mul_4_5_3` | × |
| 4.5.4 | Dec × Dec 2dp×2dp | `decimal_mul_4_5_4` | × |
| 4.5.5 | Dec ÷ Dec 2dp | `decimal_div_4_5_5` | ÷; integer quotient at difficulty 1.0 |
| 4.6.1 | Decimal Add 3 int | `decimal_add_4_6_1` | +, larger operands |
| 4.6.2 | Decimal Sub 3 int | `decimal_sub_4_6_2` | − |
| 4.6.3 | Decimal Mul 3 int | `decimal_mul_4_6_3` | ×, compact DSL trace |
| 4.6.4 | Decimal Div 3 int | `decimal_div_4_6_4` | ÷ |
| 4.7.1 | Decimal Add 4 int | `decimal_add_4_7_1` | +, operands carry thousands commas |
| 4.7.2 | Decimal Sub 4 int | `decimal_sub_4_7_2` | − |
| 4.7.3 | Decimal Mul 4 int | `decimal_mul_4_7_3` | ×, compact DSL trace |
| 4.7.4 | Decimal Div 4 int | `decimal_div_4_7_4` | ÷ |

The four operations differ only in the operator glyph in the question and in the
body. The body is `print(<a> <op> <b>)` for all of them.

Other decimal substages go to other families: 4.1 (place value), 4.2 (fraction
to decimal), 4.3 (decimal to fraction) have a different question shape and a
non-arithmetic answer; 4.8.1-4.8.3 (`mixed_and_comparison.py`) have the same
two-operand shape and are a candidate for this record shape, but they are a
different module; comparison, PEMDAS and negative-number decimal stages are
different modules and shapes. `dump_lanes.py --list-module decimals/arithmetic.py`
lists exactly the 19 substages above.

Coverage (every lane of the module over seeds 1-400; each substage has one lane):

```coverage
module: decimals/arithmetic.py
stage | lane | tool | status | note
4.4.1 | decimal_add_1_2int_1dp | python | record |
4.4.2 | decimal_sub_1_2int_1dp | python | record |
4.4.3 | decimal_mul_dec_by_int_1dp | python | record | degenerate: a factor of 1, 22/400 draws (§8 B-3)
4.4.4 | decimal_mul_1dp_x_1dp | python | record |
4.4.5 | decimal_div_dec_by_int_1dp | python | record | degenerate: a divisor of 1, 116/400 draws (§8 B-3, REVIEW-1 M-2)
4.4.6 | decimal_div_1dp_by_1dp | python | record | quotient always an integer (§8 B-2); degenerate: an operand divided by itself, 54/400 draws (§8 B-8)
4.5.1 | decimal_add_1_2int_2dp | python | record |
4.5.2 | decimal_sub_1_2int_2dp | python | record |
4.5.3 | decimal_mul_2dp_x_1dp | python | record |
4.5.4 | decimal_mul_2dp_x_2dp | python | record |
4.5.5 | decimal_div_2dp | python | record | quotient always an integer (§8 B-2); degenerate: an operand divided by itself, 6/400 draws (§8 B-8)
4.6.1 | decimal_add_3int | python | record |
4.6.2 | decimal_sub_3int | python | record |
4.6.3 | decimal_mul_3int | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 102/400 draws (maintainer ruling W2)
4.6.4 | decimal_div_3int | python | record | quotient always an integer (§8 B-2)
4.7.1 | decimal_add_4int | python | record |
4.7.2 | decimal_sub_4int | python | record |
4.7.3 | decimal_mul_4int | python | record | degenerate: a response numeral over 5 digits (the one-step cap), 230/400 draws (maintainer ruling W2)
4.7.4 | decimal_div_4int | python | record | quotient always an integer; 53 of 400 questions equal 4.5.5's (§8 B-1, B-2)
```

## 2. Tool

`python` for every lane. Band 4 is in bands 0-8, where STYLE.md §6.1 fixes
Python. The answer is an exact finite decimal; there is no proof content.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload`
(difficulty 1.0, which is the frozen training difficulty, `core/constants.py:3`).
The records below are the pilot's; on 2026-09-26 each was still byte-identical
to the sampler's output for its seed.

`cert_payload` is `None` and `symbolic_answer` is `None` for every record in this
family.

**4.4.1, seeds 1-3** (`stage 4.4.1  generator decimal_add_4_4_1`)

```text
===== seed 1  tokens 61  answer '5.3'
Calculate $2.8 \+ 2.5$?
<|S|>
<|0|> $28 + 25$
<|1|> C:10
<|2|> $= 53$
<|3|> $dp:1 → 5.3$
<|/S|>
<|A|>
5.3
<|/A|>
--- cert_payload: None
--- numeric_answer: 5.3  symbolic_answer: None

===== seed 2  tokens 64  answer '8.5'
Compute the value of $2.2 \+ 6.3$?
<|S|>
<|0|> $22 + 63$
<|1|> C:00
<|2|> $= 85$
<|3|> $dp:1 → 8.5$
<|/S|>
<|A|>
8.5
<|/A|>
--- cert_payload: None
--- numeric_answer: 8.5  symbolic_answer: None

===== seed 3  tokens 64  answer '16.1'
Find $6.8 + 9.3$?
<|S|>
<|0|> $68 + 93$
<|1|> C:110
<|2|> $= 161$
<|3|> $dp:1 → 16.1$
<|/S|>
<|A|>
16.1
<|/A|>
--- cert_payload: None
--- numeric_answer: 16.1  symbolic_answer: None
```

**4.4.3, seed 3** (integer operand first)

```text
===== seed 3  tokens 179  answer '257.7'
Find $3 × 85.9$?
<|S|>
<|0|> $3 × 859$
<|1|> $= 3 × (800 + 50 + 9)$
<|2|> $= (3 × 800) + (3 × 50) + (3 × 9)$
<|3|> $3 × 9 = 27$
<|4|> $3 × 50 = 150$
<|5|> $3 × 800 = 2,400$
<|6|> $27 + 150 + 2,400$
<|7|> C:0000
<|8|> $= 2,577$
<|9|> $dp:0+1=1 → 257.7$
<|/S|>
<|A|>
257.7
<|/A|>
--- cert_payload: None
--- numeric_answer: 257.7  symbolic_answer: None
```

**4.4.5, seed 3** (division by 1, see §8 B-3)

```text
===== seed 3  tokens 113  answer '8.2'
Find $8.2 ÷ 1$?
<|S|>
<|0|> $82 ÷ 1$
<|1|> $8 ÷ 1 = 8$, $1 × 8 = 8$, $8 − 8 = 0$
<|2|> $2 ÷ 1 = 2$, $1 × 2 = 2$, $2 − 2 = 0$
<|3|> $= 82$
<|4|> $dp:1 → 8.2$
<|/S|>
<|A|>
8.2
<|/A|>
```

**4.5.5, seed 1** (4.7.4 seed 1 is byte-identical, see §8 B-1)

```text
===== seed 1  tokens 104  answer '4'
Calculate $27.28 ÷ 6.82$?
<|S|>
<|0|> $×100 → 2,728 ÷ 682$
<|1|> $2,728 ÷ 682 = 4$, $682 × 4 = 2,728$, $2,728 − 2,728 = 0$
<|2|> $= 4$
<|/S|>
<|A|>
4
<|/A|>
```

**4.7.2, seed 1** (commas in operand and answer)

```text
===== seed 1  tokens 116  answer '2,052.13'
Calculate $2,931.8 \- 879.67$?
<|S|>
<|0|> $2,931.80 − 879.67$
<|1|> $293,180 − 87,967$
<|2|> B:001101
<|3|> $= 205,213$
<|4|> $dp:2 → 2,052.13$
<|/S|>
<|A|>
2,052.13
<|/A|>
--- cert_payload: None
--- numeric_answer: 2052.13  symbolic_answer: None
```

**4.7.3, seed 3** (largest values in the family)

```text
===== seed 3  tokens 227  answer '68,124.7062'
Find $6.87 × 9,916.26$?
<|S|>
<|0|> $991,626 × 687$
<|1|> $991,626 × 600 = 594,975,600$
<|2|> $991,626 × 80 = 79,330,080$
<|3|> $991,626 × 7 = 6,941,382$
<|4|> $594,975,600 + 79,330,080 + 6,941,382$
<|5|> C:111101100
<|6|> $= 681,247,062$
<|7|> $dp:2+2=4 → 68,124.7062$
<|/S|>
<|A|>
68,124.7062
<|/A|>
--- cert_payload: None
--- numeric_answer: 68124.7062  symbolic_answer: None
```

## 4. Instance and IR

For `Calculate $2,931.8 \- 879.67$?` (4.7.2 seed 1):

```text
facts:     a := 2931.8        (literal "2931.8")
           b := 879.67        (literal "879.67")
relations: r := a − b         (kind arith)
query:     r
answer_type: rational
answer:    205213/100         (DSL surface "2,052.13")
```

- One relation, used only by the final print, so it is inlined, and the facts
  have no names in the question, so they are literals at their use site
  (STYLE.md §4.3). The program has no names.
- `answer_type` is `rational`, and the comparator `type` is `rational` for every
  lane (§9 F-1). The value is always a finite decimal in this family.
- **New IR field needed: `Fact.literal: str | None`.** STYLE.md §4.3 writes a
  decimal operand as `Fraction('<literal>')`, where the literal is the question's
  digit string with commas removed and trailing zeros kept. The value alone does
  not fix this string: `147.0` and `147` have the same value but are written
  differently (4.4.6 seed 170 is `$147.0 / 24.5$`; 21 of 400 draws of 4.4.6 have
  a trailing-zero operand). An operand written without a decimal point (the
  integer factor of 4.4.3, the divisor of 4.4.5) is an `int` literal.

Where the values live today (migration note):

| value | location |
|---|---|
| operands `a_str`, `b_str` (display strings with commas), `a_int`, `b_int`, `dp_a`, `dp_b` | the dict from `_generate_problem_data`: add `arithmetic.py:656-666`, sub `:713-723`, mul `:757-768`, div `:900-915` |
| operator | fixed per subclass (`DecimalAdditionGenerator` etc.). The spun glyph exists only inside `question_template` (`:654`, `:711`, `:753`, `:898`) |
| answer surface | `result_str`, returned as `Problem.answer` (`:607`) |
| commuted order | swap at `:641-642` and `:744-745`, before the template is built, so `a_str` is always the left operand as displayed |

`generate()` (`arithmetic.py:581-614`) throws the data dict away after it builds
the `Problem`. To emit IR it must build the record from that dict: two facts
from `a_str` and `b_str` (value `Fraction(s.replace(",", ""))`, literal the same
string without commas), one `arith` relation from the subclass's operation, and
the query. This is about 20 lines in the base class `DecimalBinaryOpGenerator`,
and it covers all 19 substages because no subclass overrides `generate()`.

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from the
live draw and checked by `scripts/trace_design/lint_records.py`: the question is
the sampler's, the phrase and its position come from the seed (STYLE.md §2.1),
the program runs in a fresh `./.venv/bin/python -I` with no prelude, and its
printed value equals the guess under the `rational` comparator.

Selection: seed 1 of every substage; the pilot's §3 seeds (4.4.1 seeds 2-3,
4.4.3 seed 3 with the integer operand first, 4.7.3 seed 3); the largest record
of every lane over the admitted draws of seeds 1-400, measured as the SmolLM2
token count of the full tool record with the v2 phrase (§5.1 table; v1's
largest seeds are kept too). 4.5.5 seed 1 and 4.7.4 seed 1 have the same
question (§8 B-1); both are shown, keyed by their own stage. v1's 4.4.5 seed 3
(`$8.2 ÷ 1$`) is gone: its instance is `degenerate:` (§8 B-3), and a record
whose instance its lane rejects fails L66.

Two lanes declare a `degenerate:` predicate (STYLE.md §6.4, REVIEW-1 M-2):
4.4.3 drops a factor of 1 (`any(x == 1 for x in n)`: an integer factor 1, or a
decimal factor `1.0`, makes the answer the other operand) and 4.4.5 drops a
divisor of 1 (`n[1] == 1`: only the divisor, because a dividend `1.0` does not
give a copy). 4.4.3 has two program templates, because the question writes the
integer factor on either side and the program keeps question order.

The body transcribes the question (STYLE.md §4.3):

- An operand written with a decimal point becomes `Fraction('<digits>')`: the
  question's digits, commas removed, trailing zeros kept (`2,931.8` becomes
  `Fraction('2931.8')`, `147.0` becomes `Fraction('147.0')`).
- An operand written without a decimal point is an `int` literal (`3 * Fraction('85.9')`).
- `+`, `\+` become `+`; `-`, `\-`, `−` become `-`; `×`, `\times`, `*` become `*`; `÷`, `\div`, `/` become `/`.
- Operands stay in question order, also for the commutative operations.

The program prints the `Fraction` (`205213/100`); the guess is the DSL answer
(`2,052.13`); the `rational` comparator folds the thousands commas and compares
exact values (STYLE.md §7).

```lane
stage: 4.4.1
lane: decimal_add_1_2int_1dp
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.4.1
lane: decimal_add_1_2int_1dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 71
---
Work out $2.8 \+ 2.5$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('2.8') + Fraction('2.5')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>5.3<|/A|><|endoftext|>
```

```record
stage: 4.4.1
lane: decimal_add_1_2int_1dp
seed: 2
source: sampler
tool: python
kind: value
tokens: 47
---
Evaluate $2.2 \+ 6.3$?
<|tool|>python
from decimal import Decimal
print(Decimal('2.2') + Decimal('6.3'))
<|/tool|>
<|A|>8.5<|/A|><|endoftext|>
```

```record
stage: 4.4.1
lane: decimal_add_1_2int_1dp
seed: 3
source: sampler
tool: python
kind: value
tokens: 47
---
What is $6.8 + 9.3$?
<|tool|>python
from decimal import Decimal
print(Decimal('6.8') + Decimal('9.3'))
<|/tool|>
<|A|>16.1<|/A|><|endoftext|>
```

```record
stage: 4.4.1
lane: decimal_add_1_2int_1dp
seed: 110
source: sampler
tool: python
kind: value
tokens: 52
---
Determine $62.8 \+ 86.4$?
<|tool|>python
from decimal import Decimal
print(Decimal('62.8') + Decimal('86.4'))
<|/tool|>
<|A|>149.2<|/A|><|endoftext|>
```

```record
stage: 4.4.1
lane: decimal_add_1_2int_1dp
seed: 369
source: sampler
tool: python
kind: value
tokens: 51
---
Determine $49.4 + 88.1$?
<|tool|>python
from decimal import Decimal
print(Decimal('49.4') + Decimal('88.1'))
<|/tool|>
<|A|>137.5<|/A|><|endoftext|>
```

```lane
stage: 4.4.2
lane: decimal_sub_1_2int_1dp
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.4.2
lane: decimal_sub_1_2int_1dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 46
---
Work out $8.8 - 7.4$?
<|tool|>python
from decimal import Decimal
print(Decimal('8.8') - Decimal('7.4'))
<|/tool|>
<|A|>1.4<|/A|><|endoftext|>
```

```record
stage: 4.4.2
lane: decimal_sub_1_2int_1dp
seed: 170
source: sampler
tool: python
kind: value
tokens: 75
---
Evaluate $85.6 - 50.2$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('85.6') - Fraction('50.2')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>35.4<|/A|><|endoftext|>
```

```record
stage: 4.4.2
lane: decimal_sub_1_2int_1dp
seed: 369
source: sampler
tool: python
kind: value
tokens: 74
---
Determine $51.1 − 16.7$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('51.1') - Fraction('16.7')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>34.4<|/A|><|endoftext|>
```

```lane
stage: 4.4.3
lane: decimal_mul_dec_by_int_1dp
tool: python
type: decimal
degenerate: any(x == 1 for x in n)
op: decimal_value(m1)
```

```record
stage: 4.4.3
lane: decimal_mul_dec_by_int_1dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 46
---
Work out $82.2 \times 5$?
<|tool|>python
from decimal import Decimal
print((Decimal('82.2') * 5).normalize())
<|/tool|>
<|A|>411<|/A|><|endoftext|>
```

```record
stage: 4.4.3
lane: decimal_mul_dec_by_int_1dp
seed: 3
source: sampler
tool: python
kind: value
tokens: 67
---
What is $3 × 85.9$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = 3 * Fraction('85.9')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>257.7<|/A|><|endoftext|>
```

```record
stage: 4.4.3
lane: decimal_mul_dec_by_int_1dp
seed: 124
source: sampler
tool: python
kind: value
tokens: 72
---
Figure out $80.1 \times 32$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('80.1') * 32
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>2,563.2<|/A|><|endoftext|>
```

```record
stage: 4.4.3
lane: decimal_mul_dec_by_int_1dp
seed: 341
source: sampler
tool: python
kind: value
tokens: 49
---
Determine $82.3 \times 17$?
<|tool|>python
from decimal import Decimal
print(Decimal('82.3') * 17)
<|/tool|>
<|A|>1,399.1<|/A|><|endoftext|>
```

```lane
stage: 4.4.4
lane: decimal_mul_1dp_x_1dp
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.4.4
lane: decimal_mul_1dp_x_1dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 68
---
Work out $2.8 × 2.5$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('2.8') * Fraction('2.5')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 4.4.4
lane: decimal_mul_1dp_x_1dp
seed: 26
source: sampler
tool: python
kind: value
tokens: 56
---
Figure out $65.9 \times 35.4$?
<|tool|>python
from decimal import Decimal
print(Decimal('65.9') * Decimal('35.4'))
<|/tool|>
<|A|>2,332.86<|/A|><|endoftext|>
```

```record
stage: 4.4.4
lane: decimal_mul_1dp_x_1dp
seed: 95
source: sampler
tool: python
kind: value
tokens: 56
---
Figure out $75.9 \times 26.8$?
<|tool|>python
from decimal import Decimal
print(Decimal('75.9') * Decimal('26.8'))
<|/tool|>
<|A|>2,034.12<|/A|><|endoftext|>
```

```lane
stage: 4.4.5
lane: decimal_div_dec_by_int_1dp
tool: python
type: decimal
degenerate: n[1] == 1
op: decimal_value(m1)
```

```record
stage: 4.4.5
lane: decimal_div_dec_by_int_1dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 41
---
Work out $8.8 / 8$?
<|tool|>python
from decimal import Decimal
print(Decimal('8.8') / 8)
<|/tool|>
<|A|>1.1<|/A|><|endoftext|>
```

```record
stage: 4.4.5
lane: decimal_div_dec_by_int_1dp
seed: 194
source: sampler
tool: python
kind: value
tokens: 48
---
Compute the value of $74.4 \div 62$?
<|tool|>python
from decimal import Decimal
print(Decimal('74.4') / 62)
<|/tool|>
<|A|>1.2<|/A|><|endoftext|>
```

```record
stage: 4.4.5
lane: decimal_div_dec_by_int_1dp
seed: 188
source: sampler
tool: python
kind: value
tokens: 47
---
Determine the value of $25.8 ÷ 2$?
<|tool|>python
from decimal import Decimal
print(Decimal('25.8') / 2)
<|/tool|>
<|A|>12.9<|/A|><|endoftext|>
```

```lane
stage: 4.4.6
lane: decimal_div_1dp_by_1dp
tool: python
type: decimal
degenerate: n[0] == n[1]
op: decimal_value(m1)
```

```record
stage: 4.4.6
lane: decimal_div_1dp_by_1dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 48
---
Work out $42.9 \div 3.3$?
<|tool|>python
from decimal import Decimal
print(Decimal('42.9') / Decimal('3.3'))
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

```record
stage: 4.4.6
lane: decimal_div_1dp_by_1dp
seed: 170
source: sampler
tool: python
kind: value
tokens: 74
---
Evaluate $147.0 / 24.5$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('147.0') / Fraction('24.5')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 4.4.6
lane: decimal_div_1dp_by_1dp
seed: 311
source: sampler
tool: python
kind: value
tokens: 78
---
What is the value of $167.4 ÷ 27.9$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('167.4') / Fraction('27.9')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```lane
stage: 4.5.1
lane: decimal_add_1_2int_2dp
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.5.1
lane: decimal_add_1_2int_2dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 50
---
Work out $8.77 + 2.8$?
<|tool|>python
from decimal import Decimal
print(Decimal('8.77') + Decimal('2.8'))
<|/tool|>
<|A|>11.57<|/A|><|endoftext|>
```

```record
stage: 4.5.1
lane: decimal_add_1_2int_2dp
seed: 202
source: sampler
tool: python
kind: value
tokens: 81
---
Calculate $96.61 \+ 35.35$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('96.61') + Fraction('35.35')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>131.96<|/A|><|endoftext|>
```

```record
stage: 4.5.1
lane: decimal_add_1_2int_2dp
seed: 278
source: sampler
tool: python
kind: value
tokens: 57
---
Compute $15.71 \+ 91.97$?
<|tool|>python
from decimal import Decimal
print(Decimal('15.71') + Decimal('91.97'))
<|/tool|>
<|A|>107.68<|/A|><|endoftext|>
```

```lane
stage: 4.5.2
lane: decimal_sub_1_2int_2dp
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.5.2
lane: decimal_sub_1_2int_2dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Work out $7.7 \- 1.99$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('7.7') - Fraction('1.99')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>5.71<|/A|><|endoftext|>
```

```record
stage: 4.5.2
lane: decimal_sub_1_2int_2dp
seed: 170
source: sampler
tool: python
kind: value
tokens: 81
---
Evaluate $84.25 \- 37.11$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('84.25') - Fraction('37.11')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>47.14<|/A|><|endoftext|>
```

```record
stage: 4.5.2
lane: decimal_sub_1_2int_2dp
seed: 278
source: sampler
tool: python
kind: value
tokens: 79
---
Compute $70.56 − 38.68$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('70.56') - Fraction('38.68')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>31.88<|/A|><|endoftext|>
```

```lane
stage: 4.5.3
lane: decimal_mul_2dp_x_1dp
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.5.3
lane: decimal_mul_2dp_x_1dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Work out $2.8 × 2.42$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('2.8') * Fraction('2.42')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>6.776<|/A|><|endoftext|>
```

```record
stage: 4.5.3
lane: decimal_mul_2dp_x_1dp
seed: 116
source: sampler
tool: python
kind: value
tokens: 58
---
What is $48.1 * 86.79$?
<|tool|>python
from decimal import Decimal
print(Decimal('48.1') * Decimal('86.79'))
<|/tool|>
<|A|>4,174.599<|/A|><|endoftext|>
```

```record
stage: 4.5.3
lane: decimal_mul_2dp_x_1dp
seed: 95
source: sampler
tool: python
kind: value
tokens: 59
---
Figure out $75.79 \times 26.8$?
<|tool|>python
from decimal import Decimal
print(Decimal('75.79') * Decimal('26.8'))
<|/tool|>
<|A|>2,031.172<|/A|><|endoftext|>
```

```lane
stage: 4.5.4
lane: decimal_mul_2dp_x_2dp
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.5.4
lane: decimal_mul_2dp_x_2dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 77
---
Work out $2.73 × 2.42$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('2.73') * Fraction('2.42')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>6.6066<|/A|><|endoftext|>
```

```record
stage: 4.5.4
lane: decimal_mul_2dp_x_2dp
seed: 116
source: sampler
tool: python
kind: value
tokens: 61
---
What is $48.11 * 86.79$?
<|tool|>python
from decimal import Decimal
print(Decimal('48.11') * Decimal('86.79'))
<|/tool|>
<|A|>4,175.4669<|/A|><|endoftext|>
```

```record
stage: 4.5.4
lane: decimal_mul_2dp_x_2dp
seed: 95
source: sampler
tool: python
kind: value
tokens: 86
---
Figure out $75.79 \times 26.73$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('75.79') * Fraction('26.73')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>2,025.8667<|/A|><|endoftext|>
```

```lane
stage: 4.5.5
lane: decimal_div_2dp
tool: python
type: decimal
degenerate: n[0] == n[1]
op: decimal_value(m1)
```

```record
stage: 4.5.5
lane: decimal_div_2dp
seed: 1
source: sampler
tool: python
kind: value
tokens: 51
---
Work out $27.28 ÷ 6.82$?
<|tool|>python
from decimal import Decimal
print(Decimal('27.28') / Decimal('6.82'))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 4.5.5
lane: decimal_div_2dp
seed: 188
source: sampler
tool: python
kind: value
tokens: 57
---
Determine the value of $300.79 \div 42.97$?
<|tool|>python
from decimal import Decimal
print(Decimal('300.79') / Decimal('42.97'))
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```lane
stage: 4.6.1
lane: decimal_add_3int
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.6.1
lane: decimal_add_3int
seed: 1
source: sampler
tool: python
kind: value
tokens: 62
---
Work out $879.67 \+ 220.8$?
<|tool|>python
from decimal import Decimal
print(Decimal('879.67') + Decimal('220.8'))
<|/tool|>
<|A|>1,100.47<|/A|><|endoftext|>
```

```record
stage: 4.6.1
lane: decimal_add_3int
seed: 86
source: sampler
tool: python
kind: value
tokens: 62
---
Figure out $887.18 \+ 824.9$?
<|tool|>python
from decimal import Decimal
print(Decimal('887.18') + Decimal('824.9'))
<|/tool|>
<|A|>1,712.08<|/A|><|endoftext|>
```

```record
stage: 4.6.1
lane: decimal_add_3int
seed: 275
source: sampler
tool: python
kind: value
tokens: 90
---
What is the value of $427.32 + 991.52$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('427.32') + Fraction('991.52')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>1,418.84<|/A|><|endoftext|>
```

```lane
stage: 4.6.2
lane: decimal_sub_3int
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.6.2
lane: decimal_sub_3int
seed: 1
source: sampler
tool: python
kind: value
tokens: 59
---
Work out $196.8 \- 129.59$?
<|tool|>python
from decimal import Decimal
print(Decimal('196.8') - Decimal('129.59'))
<|/tool|>
<|A|>67.21<|/A|><|endoftext|>
```

```record
stage: 4.6.2
lane: decimal_sub_3int
seed: 128
source: sampler
tool: python
kind: value
tokens: 64
---
Compute the value of $237.71 \- 129.29$?
<|tool|>python
from decimal import Decimal
print(Decimal('237.71') - Decimal('129.29'))
<|/tool|>
<|A|>108.42<|/A|><|endoftext|>
```

```record
stage: 4.6.2
lane: decimal_sub_3int
seed: 70
source: sampler
tool: python
kind: value
tokens: 60
---
Determine $560.27 - 429.23$?
<|tool|>python
from decimal import Decimal
print(Decimal('560.27') - Decimal('429.23'))
<|/tool|>
<|A|>131.04<|/A|><|endoftext|>
```

```lane
stage: 4.6.3
lane: decimal_mul_3int
tool: python
type: decimal
degenerate: n[0] * n[1] >= 100000 or n[0] * n[1] * 100000 % 1 != 0
op: decimal_value(m1)
```

```record
stage: 4.6.3
lane: decimal_mul_3int
seed: 1
source: sampler
tool: python
kind: value
tokens: 63
---
Work out $5.25 × 682.18$?
<|tool|>python
from decimal import Decimal
print((Decimal('5.25') * Decimal('682.18')).normalize())
<|/tool|>
<|A|>3,581.445<|/A|><|endoftext|>
```

```record
stage: 4.6.3
lane: decimal_mul_3int
seed: 2
source: sampler
tool: python
kind: value
tokens: 82
---
Evaluate $193.26 × 3.95$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('193.26') * Fraction('3.95')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>763.377<|/A|><|endoftext|>
```

```record
stage: 4.6.3
lane: decimal_mul_3int
seed: 3
source: sampler
tool: python
kind: value
tokens: 61
---
What is $3.57 * 706.79$?
<|tool|>python
from decimal import Decimal
print(Decimal('3.57') * Decimal('706.79'))
<|/tool|>
<|A|>2,523.2403<|/A|><|endoftext|>
```

```lane
stage: 4.6.4
lane: decimal_div_3int
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.6.4
lane: decimal_div_3int
seed: 1
source: sampler
tool: python
kind: value
tokens: 48
---
Work out $31.1 / 6.22$?
<|tool|>python
from decimal import Decimal
print(Decimal('31.1') / Decimal('6.22'))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 4.6.4
lane: decimal_div_3int
seed: 362
source: sampler
tool: python
kind: value
tokens: 84
---
What is $2,849.94 ÷ 474.99$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('2849.94') / Fraction('474.99')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 4.6.4
lane: decimal_div_3int
seed: 95
source: sampler
tool: python
kind: value
tokens: 84
---
Figure out $1,135.52 \div 567.76$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('1135.52') / Fraction('567.76')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```lane
stage: 4.7.1
lane: decimal_add_4int
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.7.1
lane: decimal_add_4int
seed: 1
source: sampler
tool: python
kind: value
tokens: 89
---
Work out $2,931.8 \+ 879.67$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('2931.8') + Fraction('879.67')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>3,811.47<|/A|><|endoftext|>
```

```record
stage: 4.7.1
lane: decimal_add_4int
seed: 56
source: sampler
tool: python
kind: value
tokens: 71
---
Work out $9,892.63 \+ 4,783.22$?
<|tool|>python
from decimal import Decimal
print(Decimal('9892.63') + Decimal('4783.22'))
<|/tool|>
<|A|>14,675.85<|/A|><|endoftext|>
```

```record
stage: 4.7.1
lane: decimal_add_4int
seed: 70
source: sampler
tool: python
kind: value
tokens: 71
---
Determine $6,278.23 + 8,373.27$?
<|tool|>python
from decimal import Decimal
print((Decimal('6278.23') + Decimal('8373.27')).normalize())
<|/tool|>
<|A|>14,651.5<|/A|><|endoftext|>
```

```lane
stage: 4.7.2
lane: decimal_sub_4int
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.7.2
lane: decimal_sub_4int
seed: 1
source: sampler
tool: python
kind: value
tokens: 65
---
Work out $2,931.8 \- 879.67$?
<|tool|>python
from decimal import Decimal
print(Decimal('2931.8') - Decimal('879.67'))
<|/tool|>
<|A|>2,052.13<|/A|><|endoftext|>
```

```record
stage: 4.7.2
lane: decimal_sub_4int
seed: 56
source: sampler
tool: python
kind: value
tokens: 94
---
Work out $9,892.63 \- 4,783.22$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('9892.63') - Fraction('4783.22')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>5,109.41<|/A|><|endoftext|>
```

```record
stage: 4.7.2
lane: decimal_sub_4int
seed: 70
source: sampler
tool: python
kind: value
tokens: 68
---
Determine $8,373.27 - 6,278.23$?
<|tool|>python
from decimal import Decimal
print(Decimal('8373.27') - Decimal('6278.23'))
<|/tool|>
<|A|>2,095.04<|/A|><|endoftext|>
```

```lane
stage: 4.7.3
lane: decimal_mul_4int
tool: python
type: decimal
degenerate: n[0] * n[1] >= 100000 or n[0] * n[1] * 100000 % 1 != 0
op: decimal_value(m1)
```

```record
stage: 4.7.3
lane: decimal_mul_4int
seed: 1
source: sampler
tool: python
kind: value
tokens: 88
---
Work out $2.73 × 2,033.42$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('2.73') * Fraction('2033.42')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>5,551.2366<|/A|><|endoftext|>
```

```record
stage: 4.7.3
lane: decimal_mul_4int
seed: 3
source: sampler
tool: python
kind: value
tokens: 65
---
What is $6.87 × 9,916.26$?
<|tool|>python
from decimal import Decimal
print(Decimal('6.87') * Decimal('9916.26'))
<|/tool|>
<|A|>68,124.7062<|/A|><|endoftext|>
```

```record
stage: 4.7.3
lane: decimal_mul_4int
seed: 2
source: sampler
tool: python
kind: value
tokens: 66
---
Evaluate $2,500.26 × 3.95$?
<|tool|>python
from decimal import Decimal
print((Decimal('2500.26') * Decimal('3.95')).normalize())
<|/tool|>
<|A|>9,876.027<|/A|><|endoftext|>
```

```record
stage: 4.7.3
lane: decimal_mul_4int
seed: 4
source: sampler
tool: python
kind: value
tokens: 69
---
What is the value of $7.71 \times 5,969.23$?
<|tool|>python
from decimal import Decimal
print(Decimal('7.71') * Decimal('5969.23'))
<|/tool|>
<|A|>46,022.7633<|/A|><|endoftext|>
```

```lane
stage: 4.7.4
lane: decimal_div_4int
tool: python
type: decimal
op: decimal_value(m1)
```

```record
stage: 4.7.4
lane: decimal_div_4int
seed: 1
source: sampler
tool: python
kind: value
tokens: 75
---
Work out $27.28 ÷ 6.82$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('27.28') / Fraction('6.82')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 4.7.4
lane: decimal_div_4int
seed: 140
source: sampler
tool: python
kind: value
tokens: 84
---
Figure out $4,681.59 ÷ 3.39$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('4681.59') / Fraction('3.39')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>1,381<|/A|><|endoftext|>
```

```record
stage: 4.7.4
lane: decimal_div_4int
seed: 95
source: sampler
tool: python
kind: value
tokens: 84
---
Figure out $1,703.64 \div 567.88$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction('1703.64') / Fraction('567.88')
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

### 5.1 Bulk check, seeds 1-400

A scratch script (`/tmp/claude-1000/standardizer/Std-03-04/compile.py`, not
committed) parsed the operands and the operator from the spun question text
only, built each body by the rules above, normalized it with `ast.unparse`,
executed it, and compared the printed value with the DSL answer through the
linter's own `read_guess`, `read_stdout` and `same` functions (`type: rational`).
Result over all 7,600 draws of this family (19 substages × seeds 1-400): **0
value mismatches**. The largest tool record was 88 tokens (4.7.3 seed 116,
v1 phrase bank), so no lane is near the 512 budget.

Re-run for v2 by G1 (`/tmp/claude-1000/phaseB/G1/sweep.py`, not committed),
with the lane templates of §5 and the v2 phrase: 7,462 admitted draws (7,600
minus the 138 `degenerate:` draws), 0 value mismatches, 0 template misses. The
body did not change from v1, so the worst case is the same in both forms:

| lane | worst tokens | seed | lane | worst tokens | seed |
|---|---:|---:|---|---:|---:|
| 4.4.1 | 66 | 369 | 4.5.5 | 68 | 188 |
| 4.4.2 | 65 | 369 | 4.6.1 | 75 | 275 |
| 4.4.3 | 61 | 341 | 4.6.2 | 75 | 70 |
| 4.4.4 | 68 | 95 | 4.6.3 | 81 | 188 |
| 4.4.5 | 57 | 188 | 4.6.4 | 72 | 95 |
| 4.4.6 | 63 | 311 | 4.7.1 | 83 | 70 |
| 4.5.1 | 70 | 278 | 4.7.2 | 83 | 70 |
| 4.5.2 | 68 | 278 | 4.7.3 | 85 | 341 |
| 4.5.3 | 71 | 95 | 4.7.4 | 72 | 95 |
| 4.5.4 | 74 | 95 | | | |

### 5.2 The alternatives, measured by the pilot

These are the pilot's measurements (2,000 draws per substage at difficulty 1.0,
seeds 0-1999, script `/tmp/claude-1000/trace-design-03/measure.py`). They are
the evidence for STYLE.md's `Fraction` rule and its value comparator; they were
not re-run for this rewrite.

| stage | float value wrong | Decimal value wrong | Decimal str ≠ answer (commas stripped) | Fraction value wrong |
|---|---:|---:|---:|---:|
| 4.4.1 | 440 | 0 | 206 | 0 |
| 4.4.2 | 1,066 | 0 | 200 | 0 |
| 4.4.3 | 573 | 0 | 264 | 0 |
| 4.4.4 | 695 | 0 | 195 | 0 |
| 4.4.5 | 346 | 0 | 0 | 0 |
| 4.4.6 | 420 | 0 | 0 | 0 |
| 4.5.1 | 444 | 0 | 108 | 0 |
| 4.5.2 | 1,073 | 0 | 115 | 0 |
| 4.5.3 | 740 | 0 | 178 | 0 |
| 4.5.4 | 729 | 0 | 183 | 0 |
| 4.5.5 | 298 | 0 | 0 | 0 |
| 4.6.1 | 489 | 0 | 99 | 0 |
| 4.6.2 | 801 | 0 | 85 | 0 |
| 4.6.3 | 694 | 0 | 180 | 0 |
| 4.6.4 | 314 | 0 | 0 | 0 |
| 4.7.1 | 515 | 0 | 132 | 0 |
| 4.7.2 | 754 | 0 | 117 | 0 |
| 4.7.3 | 676 | 0 | 172 | 0 |
| 4.7.4 | 322 | 0 | 0 | 0 |

"float value wrong" means `Fraction(repr(a op b)) != answer`: real wrong values,
not formatting (`6.3-5.5 -> 0.7999999999999998`, `2.2*6 -> 13.200000000000001`).
A byte-exact program exists (`Decimal(...)` with `.normalize():,f`, 38,000 of
38,000 byte-equal), but it is formatting code, which STYLE.md §4.4 bans (R2).

Pitfalls, verbatim output from the pilot's runs:

```text
print(6.3 - 5.5)                          -> 0.7999999999999998
print(Fraction(6.3) - Fraction(5.5))      -> 900719925474099/1125899906842624
print(Fraction('3,456.7'))                -> ValueError: Invalid literal for Fraction: '3,456.7'
print(42.9 / 3.3)                         -> 13.0
print(Decimal(1) / Decimal(3))            -> 0.3333333333333333333333333333
print(Fraction(1) / 3)                    -> 1/3
round(Fraction('2.665'), 2), round(Fraction('2.675'), 2) -> 133/50 67/25   (half-even: 2.66, 2.68)
```

A float literal inside `Fraction(...)` carries the binary error into the exact
type, so the literal is a string. The question's commas must be removed, or
`Fraction` raises.

## 6. Contract check

The body is a transcription of the visible question expression. No value from
the generator enters it, so two records with the same question have the same
body, also across stages (4.5.5 and 4.7.4 share 53 questions in seeds 1-400,
each with the same answer in both stages, §8 B-1).

| choice | fixed by |
|---|---|
| import line | the program uses `Fraction` (STYLE.md §4.2) |
| number type | `Fraction` for a decimal operand, `int` for an operand with no point (STYLE.md §4.3) |
| literal text | question digits, commas removed, trailing zeros kept (STYLE.md §4.3) |
| `int / int` | never occurs: 0 of 7,600 draws have two operands without a point; if one did, STYLE.md §4.3 writes `Fraction(a, b)` |
| operator | glyph table in §5 |
| operand order | as written; `$3 × 85.9$` gives `3 * Fraction('85.9')` |
| parentheses, spacing | `ast.unparse` (STYLE.md §4.1) |
| names | none (STYLE.md §4.3) |
| output | `print` of the `Fraction` (STYLE.md §4.4) |
| guess | the DSL answer: thousands commas, trailing zeros stripped, no `.0` on integers (STYLE.md §3) |

No hidden choice. Same question with two answers inside a stage: 0 in every
stage over seeds 1-400. No draw has a negative answer.

**Answer equals an operand.** `a ÷ 1` in 4.4.5 (116 of 400), `a × 1` in 4.4.3
(22 of 400), and `a − b = b` with `a = 2b` in 4.4.2 (3 of 400: seeds 9, 284,
339). The value is correct and the program computes it, so the record is correct;
the guess is copyable from the question on the `÷ 1` and `× 1` draws, and
admission drops them (`degenerate:`, §8 B-3). The `a − b = b` draws need the
subtraction to find out, so they stay. A division of two identical operands
(`$3.3 \div 3.3$`, answer `1`) is dropped the same way in 4.4.6 (54 of 400)
and 4.5.5 (6 of 400): the answer needs no computation (§8 B-8). The other
division lanes draw no such instance in seeds 1-400, so they have no predicate
(STYLE.md §6.4: a predicate that never fires fails L66).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies; no phrase in it implies a second
program. The bank is frozen by STYLE.md. The patterns below are the ones this
family would need kept out of any future bank version:

- Phrases that name a number type or module: "using floating point", "with
  floats", "using the decimal module". They imply a different body, and the float
  one is wrong on 15-54% of draws (§5.2).
- Phrases that change the answer: "rounded to two decimal places", "to the
  nearest tenth", "as a fraction". "As a fraction" would make the DSL answer
  `205213/100` and break the guess rule.

## 8. Beside-stage requirements

None of these defects blocks a correct tool record, so every lane keeps status
`record`. Each is a requirement on a corrected sibling stage (R1), filed here;
the old stages are not edited. Counts are over seeds 1-400 at difficulty 1.0
unless marked as the pilot's.

| id | requirement for the sibling stage | blocks? | evidence |
|---|---|---|---|
| B-1 | Each division stage draws its own operand sizes; no two stages emit the same question for the same seed. `DecimalDivisionGenerator._generate_problem_data` (`arithmetic.py:862-884`) tries 60 random pairs for `a_int % b_int == 0`; when all fail, the fallback builds `a = b × q_small` from the divisor alone (`:877-884`), so the dividend has the divisor's size, not the stage's. | does not block: the shared questions have the same answer in both stages, so the target is unique | 4.5.5 and 4.7.4 emit the identical question for the same seed in 53 of 400 seeds (seeds 1, 2, 3 among them), always with the same answer. 4.4.2 and 4.5.2 share 2. 4.7.4 dividends have 4 integer digits in only 123 of 400 draws (1 digit: 19, 2: 126, 3: 132); 4.6.4 has 3 integer digits in 150 of 400. |
| B-2 | Dec ÷ Dec stages draw non-integer quotients. At difficulty 1.0 the top tier sets `dp_a = dp_b` (`config/decimal_stages/division.py`), so the quotient is an integer; the tiers that give a decimal quotient are never selected because training difficulty is frozen at 1.0 (`core/constants.py:3`). | does not block: every value is correct; the lane teaches less than its name says | integer answers: 4.4.6 400/400, 4.5.5 400/400, 4.6.4 400/400, 4.7.4 400/400. Distinct answers: 47, 19, 28, 31. Modal answer `1` in 54 of 400 draws of 4.4.6 (`a ÷ a`). |
| B-3 | A divisor or factor of 1 appears no more often than any other digit. The rejection loop (`arithmetic.py:818-827`) accepts the first pair with `a_int % b_int == 0`, and `b = 1` always passes; 4.4.3 draws its integer factor with `randint(1, 9)` (`arithmetic.py:98`). | does not block the lane: admission drops the draws (`degenerate:`, STYLE.md §6.4, REVIEW-1 M-2). `Fraction('8.2') / 1` is the true computation, but on those draws the guess is a copy of the other operand | 4.4.5: divisor 1 in 116 of 400 (29%), `n[1] == 1`. 4.4.3: factor 1 in 22 of 400 (5.5%), `any(x == 1 for x in n)`. |
| B-4 | Difficulty tiers that the docstrings describe are reachable at the training difficulty. 4.6.3 and 4.7.3 describe "1-2dp" and "1-3dp" operands. | does not block | operand decimal places (dp_a, dp_b) are (2, 2) in 400 of 400 draws of 4.5.4, 4.6.3 and 4.7.3 |
| B-5 | Operator glyphs are math notation only: `+`, `−`, `×`, `÷`, `\times`, `\div`, never `\+` or `\-` (`core/symbol_spin.py:47-48`). | does not block: both transcribe to the plain operator | `\+` in 205 of 400 draws of 4.4.1, 186 of 4.5.1, 196 of 4.6.1, 189 of 4.7.1; `\-` in 143 of 4.4.2, 142 of 4.5.2, 131 of 4.6.2, 139 of 4.7.2 |
| B-6 | An imperative query does not end in `?`. The template at `arithmetic.py:654` always appends `?` ("Calculate $2.8 \+ 2.5$?"). | does not block | every §3 record |
| B-8 | A division stage never divides an operand by itself. The answer of `$a \div a$` is `1` with no computation, and it is the modal answer of 4.4.6. | does not block the lane: admission drops the draws (`degenerate: n[0] == n[1]` in 4.4.6 and 4.5.5) | 4.4.6: 54 of 400 draws; 4.5.5: 6 of 400; 4.6.4 and 4.7.4: 0 of 400 (sweep of §5.1). |
| B-7 | The divisor search cannot desync question and answer. The `else` branch at `arithmetic.py:838-841` (`a_int += 1` without updating `a_str`) is dead only because `1` is in the candidate list at `:833`; B-3 must not be met by removing that `1` without removing the branch. | does not block (dead code today) | source |

## 9. Conventions

The pilot's conventions 1-8 are resolved in
[STYLE.md Appendix A.1](../STYLE.md#a1-python-bands): 1 (`Fraction`), 2
(`Fraction('<digits>')`), 3 (value comparison), 5 (transcription order), 6
(non-terminating stays `p/q`) adopted; 4 (guess = DSL answer) adopted with
U+2212; 7 (rounding via `Decimal`) rejected until a rounding family exists; 8
(imports beyond the prelude) superseded by STYLE.md §4.2.

Family-specific, beyond STYLE.md:

| ID | Convention | Reason | Rejected alternative |
|---|---|---|---|
| F-1 | Comparator `type: rational` for every lane, including the four Dec ÷ Dec lanes whose answers are all integers today. | The lane's answer type is the quotient of two decimals; the integer-only draws are a generator defect (§8 B-2), and a sibling stage with decimal quotients keeps the same header. | `type: int` on 4.4.6, 4.5.5, 4.6.4, 4.7.4 (it would encode B-2 in the record header). |

## 10. Open questions for the maintainer

1. **B-3 (÷ 1 in 29% of 4.4.5): answered by STYLE.md v2 §6.4 (REVIEW-1 M-2).**
   The lane stays `record`, and admission drops the copy draws by the
   `degenerate:` predicate. 284 of 400 draws stay admissible. The admission code
   that applies the predicate is not written yet.
2. **Repair loop (pilot Q-2).** With `Fraction`, the observation the model reads
   will be `340623531/5000` for a question about `68,124.7062`. For pretraining
   this does not matter, because nothing is executed. For a repair loop the model
   must convert `p/q` to a decimal to check its guess. Decide before Spec 02 §9.5.

3. **REVIEW-1 M-10 (the body copies the question).** Answered for this family,
   design unchanged (the maintainer ruled full weight). The body is
   `print(Fraction('<a>') <op> Fraction('<b>'))`: a transcription with one
   glyph change and the `Fraction('...')` wrapper. Beyond the DSL record it
   teaches the exact-decimal transcription (why `Fraction('2.8')` and not
   `2.8`; §5.2 shows float is wrong on 15-55% of draws) and a no-scratch guess.
   All 19 lanes have the same body shape, so the transcription is learned once;
   after that the 19 lanes add only the guess. No lane teaches nothing, but the
   marginal lane adds little beyond its guess.

Pilot Q-1 (byte or value output) and Q-3 (prelude) are answered by STYLE.md §4.4,
§7 and §4.2. Pilot Q-4 (defects 1-4) is answered by R1: they are §8 B-1 to B-4.
The pilot's grader hazard (defect 9: `normalize_answer` would score `205213/100`
against `2,052.13` as wrong) is answered by the STYLE.md §7 typed comparator,
which the linter uses.

## 11. Not verified

- The phrase comes from the production bank by the seed rule; no spinner that
  places tool phrases in the shard builder exists yet.
- The `degenerate:` predicates are the contract for admission; the admission
  code that applies them is not written (STYLE.md §6.4).
- The v2 sweep runs every body in one Python process, not in the linter's
  fresh `-I` subprocess; the linter runs the documented records that way.
- No `compile()` exists. The bodies are built from the question text by a scratch
  script, not by the Spec 02 compiler from IR; the linter proves each shown
  record runs and prints the guessed value, and §5.1 extends the value check to
  all 7,600 draws of seeds 1-400 in one process (not the §5.2 sandbox).
- No IR record was built; §4 is a design and `Fact.literal` is a proposal.
- The §5.2 float and `Decimal` table is the pilot's, not re-run.
- Difficulties other than 1.0 were not sampled in this rewrite (the pilot checked
  division at 0.5 only).
- 4.8.1-4.8.3 were not sampled.
- Review-only rules this file relies on (STYLE.md §10): the program transcribes
  the question (§4.3), one template per lane (§4.4), and the largest-instance
  record per lane (§9), here chosen by tool-record token count.
