# Trace family: arithmetic.multiplication_v2

Status: migrated to [STYLE.md](../STYLE.md) v2 (2026-09-26, family agent G1). `lint_records.py` on this file: SUMMARY PASS (v2 rules), violations 0, exit 0; python 25/25 admissible records.

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for every lane. The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

One-step cap (W-GRP, Spec 03, 2026-10-05; STYLE §0 maintainer ruling W1): a tool record's weighted response must be predictable in one step, so a `degenerate:` line drops the draws whose operands are too large (one operation: an addend over 4 digits, or a product, quotient or remainder past 2-by-2 or 1-by-4 digits; several operations: an operand over 2 digits). A lane with every draw over the cap is `none`. The coverage rows give the counts; the DSL pass still teaches these instances step by step. Sampler records were re-seeded inside the cap.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Pilot author: Design-01-multiplication (2026-09-25). Standardized by: Standardizer (2026-09-26). Migrated to v2 by: G1 (2026-09-26). Measured at `3aecfb7`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file.

## 1. Substages covered

All substages share one generator base (`BinaryOpGenerator`, `generators/arithmetic/binary_op.py`) and one question template, `{COMPUTE_QUERY} $a <×> b$?`. They differ only in operand shapes. The tool record is the same shape for all of them: `print(a * b)`.

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 2.3 | 1-2 digit | `multiplication_substage_2c` (`Multiplication2cV2`) | shapes 2×2, 2×1, 1×1 (both orders) |
| 2.10 | 3-digit, deprecated | `multiplication_3digit_2j` | the pre-split 3-digit stage; the class emits a `DeprecationWarning` |
| 2.10.1 | 3×1 | `multiplication_3x1_2j1` | shape 3×1, both orders |
| 2.10.2 | 3×2 | `multiplication_3x2_2j2` | 3×2 (85%), 3×1 review (15%) |
| 2.10.3 | 3×3 | `multiplication_3x3_2j3` | 3×3 (70%), 3×2 (15%), 3×1 (15%) |
| 2.12 | 4-digit, deprecated | `multiplication_4digit_2l` | 4×4, 4×3, 4×2, 4×1 uniform; split into 2.12.1-2.12.4 |
| 2.12.1 | 4×1 | `multiplication_4x1_2l1` | 4×1, both orders |
| 2.12.2 | 4×2 | `multiplication_4x2_2l2` | 4×2 (85%), 4×1 (15%) |
| 2.12.3 | 4×3 | `multiplication_4x3_2l3` | 4×3 (70%), 4×2, 4×1 (15% each) |
| 2.12.4 | 4×4 | `multiplication_4x4_2l4` | 4×4 (60%), 4×3 (20%), 4×2, 4×1 (10% each) |

The deprecated 2.10 and 2.12 are still registered in the module, so they are
covered; their record shape is the same. Not in this family, same module:
`multiplication_2x2_2c2`, `multiplication_3x1_2c3`, `multiplication_2x3_2c4`
register with non-decimal ids `2c2`, `2c3`, `2c4`, which no config schedules.

Coverage (every lane of the module over seeds 1-400; each substage has one lane).
Every lane drops the draws with an operand of 1 at admission (`degenerate:`,
STYLE.md §6.4): on those draws the answer is the other operand, a copy (§8 B-5).
The counts are over seeds 1-400.

```coverage
module: arithmetic/multiplication_v2.py
stage | lane | tool | status | note
2.3 | multiplication_1_2_digit | python | record | degenerate: an operand of 1, 43/400 draws (§8 B-5)
2.10 | multiplication_3digit | python | record | deprecated stage, still registered; degenerate: an operand of 1, 11/400 draws (§8 B-5); degenerate: an operand over the band-2 one-step cap, 280/400 draws (maintainer ruling W1)
2.10.1 | multiplication_3x1_substage | python | record | degenerate: an operand of 1, 40/400 draws (§8 B-5)
2.10.2 | multiplication_3x2_substage | python | record | degenerate: an operand of 1, 8/400 draws (§8 B-5); degenerate: an operand over the band-2 one-step cap, 340/400 draws (maintainer ruling W1)
2.10.3 | multiplication_3x3_substage | python | record | degenerate: an operand of 1, 8/400 draws (§8 B-5); degenerate: an operand over the band-2 one-step cap, 340/400 draws (maintainer ruling W1)
2.12 | multiplication_4digit | python | record | deprecated stage, still registered; degenerate: an operand of 1, 11/400 draws (§8 B-5); degenerate: an operand over the band-2 one-step cap, 306/400 draws (maintainer ruling W1)
2.12.1 | multiplication_4x1_substage | python | record | degenerate: an operand of 1, 47/400 draws (§8 B-5)
2.12.2 | multiplication_4x2_substage | python | record | degenerate: an operand of 1, 7/400 draws (§8 B-5); degenerate: an operand over the band-2 one-step cap, 340/400 draws (maintainer ruling W1)
2.12.3 | multiplication_4x3_substage | python | record | degenerate: an operand of 1, 7/400 draws (§8 B-5); degenerate: an operand over the band-2 one-step cap, 340/400 draws (maintainer ruling W1)
2.12.4 | multiplication_4x4_substage | python | record | degenerate: an operand of 1, 4/400 draws (§8 B-5); degenerate: an operand over the band-2 one-step cap, 356/400 draws (maintainer ruling W1)
```

## 2. Tool

`python`. Band 2 is in bands 0-8, where Spec 02 C-10 fixes Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2 3 --payload` at difficulty 1.0. The printed text ends at `<|/A|>`; the counts do not include EOS. `cert_payload` is `None` for every draw.

Stage 2.3, seed 1 (101 tokens, answer `'1,476'`):

```text
Calculate $18 × 82$?
<|S|>
<|0|> $18 × 82$
<|1|> $= (10 + 8) × 82$
<|2|> $= 10 × 82 + 8 × 82$
<|3|> $= 820 + 656$
<|4|> C:1000
<|5|> $= 1476$
<|/S|>
<|A|>
1,476
<|/A|>
```

Stage 2.10.3, seed 1 (197 tokens, answer `'890,607'`):

```text
Calculate $967 \times 921$?
<|S|>
<|0|> $967 × 921$
<|1|> $= 967 × (900 + 20 + 1)$
<|2|> $= (967 × 900) + (967 × 20) + (967 × 1)$
<|3|> $967 × 1 = 967$
<|4|> $967 × 20 = 19,340$
<|5|> $967 × 900 = 870,300$
<|6|> $967 + 19,340 + 870,300$
<|7|> C:011100
<|8|> $= 890,607$
<|/S|>
<|A|>
890,607
<|/A|>
```

Stage 2.12.4, seed 3 (294 tokens, answer `'31,096,576'`):

```text
Find $9916 × 3136$?
<|S|>
<|0|> $9,916 × 3,136$
<|1|> $= 9,916 × (3,000 + 100 + 30 + 6)$
<|2|> $= (9,916 × 3,000) + (9,916 × 100) + (9,916 × 30) + (9,916 × 6)$
<|3|> $9,916 × 6 = 59,496$
<|4|> $9,916 × 30 = 297,480$
<|5|> $9,916 × 100 = 991,600$
<|6|> $9,916 × 3,000 = 29,748,000$
<|7|> $59,496 + 297,480 + 991,600 + 29,748,000$
<|8|> C:11111100
<|9|> $= 31,096,576$
<|/S|>
<|A|>
31,096,576
<|/A|>
```

All 27 draws (9 substages × seeds 1-3), questions and answers verbatim, DSL token counts:

| stage | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| 2.3 | `Calculate $18 × 82$?` → 1,476 (101) | `Compute the value of $21 × 20$?` → 420 (99) | `Find $79 \times 85$?` → 6,715 (103) |
| 2.10.1 | `Calculate $682 × 2$?` → 1,364 (159) | `Compute the value of $193 × 2$?` → 386 (153) | `Find $706 \times 9$?` → 6,354 (131) |
| 2.10.2 | `Calculate $967 × 18$?` → 17,406 (147) | `Compute the value of $1 \times 969$?` → 969 (151) | `Find $657 × 26$?` → 17,082 (149) |
| 2.10.3 | `Calculate $967 \times 921$?` → 890,607 (197) | `Compute the value of $1 \times 969$?` → 969 (151) | `Find $657 × 233$?` → 153,081 (200) |
| 2.12 | `Calculate $2033 \times 361$?` → 733,913 (220) | `Compute the value of $2500 × 2390$?` → 5,975,000 (250) | `Find $233 × 9916$?` → 2,310,428 (262) |
| 2.12.1 | `Calculate $2033 \times 5$?` → 10,165 (176) | `Compute the value of $2500 × 2$?` → 5,000 (154) | `Find $9916 × 3$?` → 29,748 (211) |
| 2.12.2 | `Calculate $2033 \times 42$?` → 85,386 (163) | `Compute the value of $2 \times 1926$?` → 3,852 (209) | `Find $9916 × 26$?` → 257,816 (169) |
| 2.12.3 | `Calculate $2033 \times 361$?` → 733,913 (220) | `Compute the value of $2 \times 1926$?` → 3,852 (209) | `Find $9916 × 233$?` → 2,310,428 (230) |
| 2.12.4 | `Calculate $2033 \times 5179$?` → 10,528,907 (295) | `Compute the value of $2 \times 1926$?` → 3,852 (209) | `Find $9916 × 3136$?` → 31,096,576 (294) |

Largest DSL record seen: 295 tokens. The DSL channel fits 512 in this family with room.

## 4. Instance and IR

```
facts:     f0 = a        (int, the left operand as written in the question)
           f1 = b        (int, the right operand as written in the question)
relations: r0 := f0 × f1          kind=arith
query:     r0
answer_type: int
```

The facts are literals that appear in the question. The one relation is used only by the final print, so the compiler inlines it (§6.3 one-relation rule), and the facts compile to literals at the use site. The program has no names at all.

Where the values live today (`generators/arithmetic/binary_op.py`):

- `a`, `b` are drawn at `:222`-`:223`, swapped at `:226`-`:227` when the shape is commuted, and `result = self._compute(a, b)` at `:230`.
- The question is built at `:250` as `f"{{{{COMPUTE_QUERY}}}} ${a} {symbol} {b}$?"`, so the question digits are `str(a)` and `str(b)`, without separators.
- Nothing is exported: `cert_payload` is `None`, `numeric_answer=float(result)` (`:261`), and `answer` is `format_answer(result)`, which inserts commas.

Migration note: emit the IR once in `BinaryOpGenerator.generate`, after the commutation swap, with the operator taken from the subclass (`_compute` is the only op-specific code). Five modules subclass this base (`addition_v2`, `subtraction_v2`, `multiplication_v2`, `division_v2`, `modulus_v2`), so one change migrates all five binary-op families. Two requirements: the facts must be in the post-swap order (the order the question prints), and the answer must be carried as an `int`, not as the comma string or the float.

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes it in Python, each integer as its merged reading (no comma). The span holds no exact non-integer number, so one emitter applies and the program is the one the text below describes (`print(18 + 82)`). Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

Every record below is rendered by `scripts/trace_design/make_record.py` from the
live draw and checked by `scripts/trace_design/lint_records.py`: the question is
the sampler's, the phrase and its position come from the seed (STYLE.md §2.1),
the program runs in a fresh `./.venv/bin/python -I` with no prelude, and its
printed value equals the guess under the `int` comparator. Seeds 1-3 for the
three representative substages of §3, seed 1 for the others, and per lane the
record with the largest token count over the admitted draws of seeds 1-400
(STYLE.md §9). v1's 2.10.3 seed 2 (`1 \times 969`) is gone: its instance is
`degenerate:` and admission drops it.

**Sweep, seeds 1-400.** A scratch script
(`/tmp/claude-1000/phaseB/G1/sweep.py`, not committed) built the body of every
draw of every lane from the question text alone, checked it against the lane
template with the linter's matcher, ran it, and compared the printed value with
the guess through the linter's own `read_guess`, `read_stdout` and `same`: 3,814
admitted draws, 0 mismatches, 0 template misses. The same script counted the
tokens of every admitted record:

| lane | worst-case tokens, v1 form | v2 form | seed |
|---|---:|---:|---:|
| 2.3 | 46 | 46 | 70 |
| 2.10 | 52 | 52 | 70 |
| 2.10.1 | 46 | 46 | 70 |
| 2.10.2 | 49 | 49 | 369 |
| 2.10.3 | 51 | 51 | 161 |
| 2.12 | 59 | 59 | 70 |
| 2.12.1 | 49 | 49 | 70 |
| 2.12.2 | 52 | 52 | 188 |
| 2.12.3 | 54 | 54 | 69 |
| 2.12.4 | 57 | 57 | 160 |

The body did not change from v1; both columns use the v2 phrase bank. The
body is the shortest faithful form: one call, no name, no import.

The body is `print(a * b)` with the operands in question order, whatever glyph
the question shows (`×`, `\times`). The guess is the DSL answer, commas kept
(STYLE.md §3). The program prints `31096576`; the comparator folds the guess's
commas, so the two agree by value.

```lane
stage: 2.3
lane: multiplication_1_2_digit
tool: python
type: int
degenerate: any(x == 1 for x in n)
op: evaluate(m1)
```

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 35
---
Work out $18 × 82$?
<|tool|>python
print(18 * 82)
<|/tool|>
<|A|>1,476<|/A|><|endoftext|>
```

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 2
source: sampler
tool: python
kind: value
tokens: 33
---
Evaluate $21 × 20$?
<|tool|>python
print(21 * 20)
<|/tool|>
<|A|>420<|/A|><|endoftext|>
```

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 3
source: sampler
tool: python
kind: value
tokens: 36
---
What is $79 \times 85$?
<|tool|>python
print(79 * 85)
<|/tool|>
<|A|>6,715<|/A|><|endoftext|>
```

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 70
source: sampler
tool: python
kind: value
tokens: 34
---
Determine $47 × 99$?
<|tool|>python
print(47 * 99)
<|/tool|>
<|A|>4,653<|/A|><|endoftext|>
```

```lane
stage: 2.10
lane: multiplication_3digit
tool: python
type: int
degenerate: any(x == 1 for x in n)
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.10
lane: multiplication_3digit
seed: 5
source: sampler
tool: python
kind: value
tokens: 35
---
What is $361 * 6$?
<|tool|>python
print(361 * 6)
<|/tool|>
<|A|>2,166<|/A|><|endoftext|>
```

```record
stage: 2.10
lane: multiplication_3digit
seed: 6
source: sampler
tool: python
kind: value
tokens: 34
---
Find $941 × 2$?
<|tool|>python
print(941 * 2)
<|/tool|>
<|A|>1,882<|/A|><|endoftext|>
```

```lane
stage: 2.10.1
lane: multiplication_3x1_substage
tool: python
type: int
degenerate: any(x == 1 for x in n)
op: evaluate(m1)
```

```record
stage: 2.10.1
lane: multiplication_3x1_substage
seed: 1
source: sampler
tool: python
kind: value
tokens: 35
---
Work out $682 × 2$?
<|tool|>python
print(682 * 2)
<|/tool|>
<|A|>1,364<|/A|><|endoftext|>
```

```record
stage: 2.10.1
lane: multiplication_3x1_substage
seed: 70
source: sampler
tool: python
kind: value
tokens: 34
---
Determine $401 × 8$?
<|tool|>python
print(401 * 8)
<|/tool|>
<|A|>3,208<|/A|><|endoftext|>
```

```lane
stage: 2.10.2
lane: multiplication_3x2_substage
tool: python
type: int
degenerate: any(x == 1 for x in n)
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.10.2
lane: multiplication_3x2_substage
seed: 15
source: sampler
tool: python
kind: value
tokens: 35
---
Compute the value of $9 * 111$?
<|tool|>python
print(9 * 111)
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```record
stage: 2.10.2
lane: multiplication_3x2_substage
seed: 20
source: sampler
tool: python
kind: value
tokens: 34
---
Determine $802 × 3$?
<|tool|>python
print(802 * 3)
<|/tool|>
<|A|>2,406<|/A|><|endoftext|>
```

```lane
stage: 2.10.3
lane: multiplication_3x3_substage
tool: python
type: int
degenerate: any(x == 1 for x in n)
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.10.3
lane: multiplication_3x3_substage
seed: 15
source: sampler
tool: python
kind: value
tokens: 35
---
Compute the value of $9 * 111$?
<|tool|>python
print(9 * 111)
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```record
stage: 2.10.3
lane: multiplication_3x3_substage
seed: 20
source: sampler
tool: python
kind: value
tokens: 34
---
Determine $802 × 3$?
<|tool|>python
print(802 * 3)
<|/tool|>
<|A|>2,406<|/A|><|endoftext|>
```

```record
stage: 2.10.3
lane: multiplication_3x3_substage
seed: 22
source: sampler
tool: python
kind: value
tokens: 36
---
Compute the value of $4 \times 243$?
<|tool|>python
print(4 * 243)
<|/tool|>
<|A|>972<|/A|><|endoftext|>
```

```lane
stage: 2.12
lane: multiplication_4digit
tool: python
type: int
degenerate: any(x == 1 for x in n)
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.12
lane: multiplication_4digit
seed: 9
source: sampler
tool: python
kind: value
tokens: 39
---
Figure out $5 \times 7116$?
<|tool|>python
print(5 * 7116)
<|/tool|>
<|A|>35,580<|/A|><|endoftext|>
```

```record
stage: 2.12
lane: multiplication_4digit
seed: 11
source: sampler
tool: python
kind: value
tokens: 40
---
Find the value of $8 * 8629$?
<|tool|>python
print(8 * 8629)
<|/tool|>
<|A|>69,032<|/A|><|endoftext|>
```

```lane
stage: 2.12.1
lane: multiplication_4x1_substage
tool: python
type: int
degenerate: any(x == 1 for x in n)
op: evaluate(m1)
```

```record
stage: 2.12.1
lane: multiplication_4x1_substage
seed: 1
source: sampler
tool: python
kind: value
tokens: 39
---
Work out $2033 \times 5$?
<|tool|>python
print(2033 * 5)
<|/tool|>
<|A|>10,165<|/A|><|endoftext|>
```

```record
stage: 2.12.1
lane: multiplication_4x1_substage
seed: 70
source: sampler
tool: python
kind: value
tokens: 37
---
Determine $5818 × 8$?
<|tool|>python
print(5818 * 8)
<|/tool|>
<|A|>46,544<|/A|><|endoftext|>
```

```lane
stage: 2.12.2
lane: multiplication_4x2_substage
tool: python
type: int
degenerate: any(x == 1 for x in n)
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.12.2
lane: multiplication_4x2_substage
seed: 2
source: sampler
tool: python
kind: value
tokens: 38
---
Evaluate $2 \times 1926$?
<|tool|>python
print(2 * 1926)
<|/tool|>
<|A|>3,852<|/A|><|endoftext|>
```

```record
stage: 2.12.2
lane: multiplication_4x2_substage
seed: 15
source: sampler
tool: python
kind: value
tokens: 40
---
Compute the value of $9 * 1190$?
<|tool|>python
print(9 * 1190)
<|/tool|>
<|A|>10,710<|/A|><|endoftext|>
```

```lane
stage: 2.12.3
lane: multiplication_4x3_substage
tool: python
type: int
degenerate: any(x == 1 for x in n)
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.12.3
lane: multiplication_4x3_substage
seed: 2
source: sampler
tool: python
kind: value
tokens: 38
---
Evaluate $2 \times 1926$?
<|tool|>python
print(2 * 1926)
<|/tool|>
<|A|>3,852<|/A|><|endoftext|>
```

```record
stage: 2.12.3
lane: multiplication_4x3_substage
seed: 15
source: sampler
tool: python
kind: value
tokens: 40
---
Compute the value of $9 * 1190$?
<|tool|>python
print(9 * 1190)
<|/tool|>
<|A|>10,710<|/A|><|endoftext|>
```

```lane
stage: 2.12.4
lane: multiplication_4x4_substage
tool: python
type: int
degenerate: any(x == 1 for x in n)
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.12.4
lane: multiplication_4x4_substage
seed: 2
source: sampler
tool: python
kind: value
tokens: 38
---
Evaluate $2 \times 1926$?
<|tool|>python
print(2 * 1926)
<|/tool|>
<|A|>3,852<|/A|><|endoftext|>
```

```record
stage: 2.12.4
lane: multiplication_4x4_substage
seed: 15
source: sampler
tool: python
kind: value
tokens: 40
---
Compute the value of $9 * 1190$?
<|tool|>python
print(9 * 1190)
<|/tool|>
<|A|>10,710<|/A|><|endoftext|>
```

```record
stage: 2.12.4
lane: multiplication_4x4_substage
seed: 20
source: sampler
tool: python
kind: value
tokens: 37
---
Determine $3477 * 5$?
<|tool|>python
print(3477 * 5)
<|/tool|>
<|A|>17,385<|/A|><|endoftext|>
```

```record
stage: 2.12.4
lane: multiplication_4x4_substage
seed: 22
source: sampler
tool: python
kind: value
tokens: 41
---
Compute the value of $4 \times 3299$?
<|tool|>python
print(4 * 3299)
<|/tool|>
<|A|>13,196<|/A|><|endoftext|>
```

The largest record is 59 tokens (2.12 seed 70). The 512 budget is not a concern for this family.

### What guessing a large product means

The body is a copy of the question. Every token in it is predictable from the question plus the fixed rule of §9. After the model learns the rule, the body carries almost no loss. **All the learning in this record is in the guess**, and the guess is a product written left to right with no scratch. Under STYLE.md §3 the guess carries the DSL's thousands commas (`31,096,576`), so the model also places a comma every three digits from the right: that needs the digit count, which is the magnitude estimate below.

Guess length by substage, from a pure-Python replica of the operand draw (config shapes and weights, both orders, 20,000 draws each; a replica, not the real generator):

The last column is the replica's rate. The measured counts over seeds 1-400
are in the coverage notes of §1; admission drops those draws (§8 B-5).

| stage | guess digits, mean / max | instances with an operand equal to 1 (replica) |
|---|---|---|
| 2.3 | 2.76 / 4 | 11.0% |
| 2.10.1 | 3.76 / 4 | 11.2% |
| 2.10.2 | 4.66 / 5 | 1.7% |
| 2.10.3 | 5.37 / 6 | 1.8% |
| 2.12.1 | 4.76 / 5 | 11.5% |
| 2.12.2 | 5.66 / 6 | 1.8% |
| 2.12.3 | 6.36 / 7 | 1.6% |
| 2.12.4 | 7.11 / 8 | 1.1% |

The digits of the guess are not equally hard:

- The **last digit** is `(a mod 10)·(b mod 10) mod 10`. It depends on two question digits.
- The **length and leading digit** need an estimate of magnitude.
- The **middle digits** depend on every digit of both operands through the full carry chain. The model gets no scratch for this. Its only scratch is the DSL sibling record, and that record is a separate sequence.

The DSL channel never trains a no-scratch product. Its `<|A|>` comes after the trace, so the answer there can be copied from the trace's last line. The tool guess is therefore a new task: implicit multi-digit multiplication. From general knowledge of the literature (not measured here), small transformers trained without a scratchpad do poorly on 4×4 multiplication. So I expect `tool/pred_acc` to be high on 2.3, falling through 2.10.x, and near zero on 2.12.4 as whole-string exact match, with the last digit and the leading digit much better than the middle.

This is not a contract violation. The guess is a deterministic function of the question, so the target is unique. It is a learnability question, and C-08 (weight 1.0) limits how much loss the unlearnable middle digits contribute. I recommend keeping the guess in every substage and measuring it per digit position (§9, §10). Dropping or truncating the guess would change C-06, and it would hide the thing Spec 02 §11 ("Prediction without derivation") says to measure.

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

The question fixes the program exactly, given STYLE.md.

| choice | fixed by | status |
|---|---|---|
| operand order in the program | the question's order (after the generator's commutation swap) | fixed by the question |
| operand literals | the question's digit strings, which are `str(a)` and `str(b)` | fixed by the question |
| operator glyph | STYLE.md §4.3: ASCII `*`, whatever of `×`, `\times`, `*` the question shows | fixed by rule |
| spacing, parentheses | STYLE.md §4.1: `ast.unparse` | fixed by rule |
| one line versus `x = ...; print(x)` | STYLE.md §4.3 names rule: each operand is used once, so it is written where it is used; no name is bound | fixed by rule |
| output | STYLE.md §4.4: `print` of the `int` | fixed by rule |
| guess format | STYLE.md §3: the DSL answer, commas kept | fixed by rule |

No hidden choice. The generator's two random choices (commutation, question symbol) both surface in the question.

Rejected program forms, each a second valid program for the same question: `print(82 * 18)` for `18 × 82`, `print(18*82)`, `result = 18 * 82` then `print(result)`, `print(math.prod([18, 82]))`, `print(f"{18 * 82:,}")`, `print(18_000 ...)`.

A literal with a comma is silently wrong in Python: `print(2,500 * 2)` prints `2 1000` (measured by the pilot). STYLE.md §4.3 writes the IR value, never the question's surface string.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies (45 Python phrases, position on `seed % 2`). The program has one shape, so no phrase can select another here. Most `COMPUTE_QUERY` openers are imperatives followed by `?` (§8, B-3), so a suffix phrase reads `Compute the value of $21 × 20$? Solve it in Python.` (2.3 seed 2). That is readable and does not block the family.

## 8. Beside-stage requirements

None of these defects blocks a correct tool record, so every lane keeps status `record`. Each is a requirement on a corrected sibling stage (R1), filed here; the old stages are not edited.

| id | requirement for the sibling stage | evidence |
|---|---|---|
| B-1 | The carry line shows the carry value per column, not a binary mask. `_compute_carry_pattern_multi` (`reasoning/arithmetic.py:115-146`) writes `1` for any carry, so a carry of 2 is hidden state. | 2.12.4 seed 3 shows `C:11111100`; the column sums from 10^3 to 10^5 are 26, 29, 20, so each carries 2 (direct column sum). Replica rate of a carry ≥ 2 in tallies of 3+ addends: 14.2% (2.10.3), 24.0% (2.12.3), 41.1% (2.12.4). |
| B-2 | Difficulty changes the operand ranges as the docstrings say. `_generate_operand` (`binary_op.py`) never reads `params`. | `sample_stage.py 2.3 --seeds 1 3 --difficulty 0.1` gives `18 × 82` and `79 × 85`, the same as difficulty 1.0. |
| B-3 | An imperative query does not end in `?`. The template appends `$?` after `Calculate`, `Find`, `Compute the value of`. | `Find $79 \times 85$?`. Same class as the position-unaware query banks in the root `CLAUDE.md`. |
| B-4 | One number format across the family: 2.3's `DistributiveStrategy` writes `1476`, 2.10+ writes `1,364` in the trace. | §3 records. |
| B-5 | An operand of 1 is drawn at most as often as other digits need; today about 11% of 1-digit operands are 1 and the trace decomposes `1 × 969` into partial products. On those draws the answer is the other operand, so the tool guess is a copy (REVIEW-1 M-2 class). Admission drops them now: every lane declares `degenerate: any(x == 1 for x in n)` (STYLE.md §6.4); the sibling fixes the rate. | Seeds 1-400: 2.3 43, 2.10 11, 2.10.1 40, 2.10.2 8, 2.10.3 8, 2.12 11, 2.12.1 47, 2.12.2 7, 2.12.3 7, 2.12.4 4 draws (sweep of §5). Example: 2.10.2 and 2.10.3 seed 2, `1 \times 969`. |
| B-6 | The IR carries the answer as an `int`; `numeric_answer=float(result)` (`binary_op.py:261`) loses digits above 2^53 in a later family. | code |

## 9. Conventions decided

The pilot's conventions are resolved in [STYLE.md Appendix A.1](../STYLE.md#a1-python-bands) (multiplication 1-9). Family-specific, beyond STYLE.md: none. This family needs no import, no name and no intermediate. The lane blocks of §5 have no `wording:` number: every question number is an operand and reaches the program.

## 10. Open questions for the maintainer

1. **Near-zero `pred_acc` on 2.12.4.** The guess is an 8-digit product with commas and no scratch. R5 keeps the tool variant at every size; the per-digit metrics of the pilot (§5) are how the result gets read. Nothing to decide unless the pilot shows it harms DSL graduation.
2. **B-1 (binary carry mask).** A carry of 2 is common from 2.12.3 on. The corrected sibling needs a digit mask (`C:12210...`).
3. Are `2c2`, `2c3` and `2c4` dead? They are registered but no config schedules them.
4. **REVIEW-1 M-10 (the body copies the question).** Answered for this family, design unchanged (the maintainer ruled full weight): the body is `print(a * b)`, a transcription with one glyph change (`×` or `\times` to `*`). It teaches the question-to-Python mapping once; after that, the body carries almost no loss, and the only new content beyond the DSL record is the no-scratch guess (§5, "What guessing a large product means"). The DSL record already holds the question and the answer, so these ten lanes teach nothing beyond the DSL record except the transcription and the implicit product. That is by design; `tool/pred_acc` per digit position is how to read it.

## 11. Not verified

- The phrase comes from the production bank by the seed rule; no spinner that places tool phrases in the shard builder exists yet.
- The `degenerate:` predicates are the contract for admission; the admission code that applies them is not written (STYLE.md §6.4), so today nothing drops those draws.
- The sweep of §5 runs every body in one Python process, not in the linter's fresh `-I` subprocess; the linter runs the documented records that way.
- No `compile()` exists. The bodies are rendered from the question by a script for this file, not by the Spec 02 compiler; the linter proves each one runs and prints the guessed value.
- The guess-length and carry-2 rates in §5 and §8 come from a replica of the operand draw, not the real generator (except 2.12.4 seed 3, checked by column sums).
- The low-`pred_acc` expectation for 4×4 is from general knowledge of no-scratch multiplication, not a measurement.
