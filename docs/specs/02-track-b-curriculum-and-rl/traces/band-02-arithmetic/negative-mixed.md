# Trace family: arithmetic.substage_basic, signed stages (band 2)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L2). `lint_records.py --jobs 2` over this file, multiplication.md and the other L2 band-2 files: SUMMARY PASS (v2 rules), 0 violations (2026-09-27).

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for every lane. The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

One-step cap (W-GRP, Spec 03, 2026-10-05; STYLE §0 maintainer ruling W1): a tool record's weighted response must be predictable in one step, so a `degenerate:` line drops the draws whose operands are too large (one operation: an addend over 4 digits, or a product, quotient or remainder past 2-by-2 or 1-by-4 digits; several operations: an operand over 2 digits). A lane with every draw over the cap is `none`. The coverage rows give the counts; the DSL pass still teaches these instances step by step. Sampler records were re-seeded inside the cap.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L2 (bands 2-6 wave, band 2). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

## 1. Substages covered

The module's band-2 substages are signed arithmetic: one operation per draw (2.27, 2.29-2.30.4) or a signed
order-of-operations expression (2.28, 2.31, 2.32). 2.30 is a parent id with no generator and is not a lane.

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 2.27 | signed mixed, 2-3 digit | `negative_mixed_2v` (`NegativeMixed2zb`, `substage_basic.py:484`) | `+ − × ÷`; at difficulty 1.0 every factor and quotient is ±100 (§8 B-1) |
| 2.28 | signed PEMDAS, 1-2 digit | `pemdas_negative_2w` (`PemdasNegative2zc`, `:649`) | six expression shapes |
| 2.29 | signed mixed, 4-5 digit | `negative_mixed_2x` (`NegativeMixed2zd`, `:936`) | `+ − × ÷` |
| 2.29.1 | signed add and subtract, 4-5 digit | `negative_mixed_2.29.1` (`NegativeMixed229_1`, `:1075`) | `+ −` |
| 2.29.2 | signed multiply, 4-5 digit | `negative_mixed_2.29.2` (`NegativeMixed229_2`, `:1160`) | `×` |
| 2.29.3 | signed mixed with division, 4-5 digit | `negative_mixed_2.29.3` (`NegativeMixed229_3`, `:1251`) | `+ − × ÷`; dividends capped at 99,999 |
| 2.30.1 | signed add and subtract, 6-7 digit | `negative_mixed_2.30.1` (`NegativeMixed230_1`, `:1399`) | `+ −` |
| 2.30.2 | signed multiply, 6 digit | `negative_mixed_2.30.2` (`NegativeMixed230_2`, `:1477`) | `×` |
| 2.30.3 | signed divide, 6-7 digit | `negative_mixed_2.30.3` (`NegativeMixed230_3`, `:1560`) | `÷` |
| 2.30.4 | signed mixed, 6-7 digit | `negative_mixed_2y` (`NegativeMixed2ze`, `:1652`) | `+ − × ÷` |
| 2.31 | signed PEMDAS, 3-4 digit | `pemdas_negative_2z` (`PemdasNegative2zf`, `:1803`) | the six shapes of 2.28 |
| 2.32 | signed PEMDAS, 5-6 digit | `pemdas_negative_2za` (`PemdasNegative2zg`) | the six shapes of 2.28 |

Each substage has one lane. Coverage (seeds 1-400):

```coverage
module: arithmetic/substage_basic.py
stage | lane | tool | status | note
2.27 | negative_mixed_ops | python | record | degenerate: a ±100 factor, 97/400 draws; a ±100 quotient, 94/400 draws (§8 B-1); the kept draws are the add and subtract templates; degenerate: an operand over the band-2 one-step cap, 131/400 draws (maintainer ruling W1)
2.28 | pemdas_negative | python | record | degenerate: `(−a) ÷ (−a) × c`, 6/400 draws (§8 B-2); DSL trace jump (§8 B-5)
2.29 | negative_mixed_ops_4_5digit | python | record | degenerate: an operand over the band-2 one-step cap, 391/400 draws (maintainer ruling W1)
2.29.1 | negative_addsub_4_5digit | python | record | degenerate: an operand over the band-2 one-step cap, 397/400 draws (maintainer ruling W1)
2.29.2 | negative_mul_4_5digit | python | record | degenerate: an operand over the band-2 one-step cap, 366/400 draws (maintainer ruling W1)
2.29.3 | negative_mixed_all_4_5digit | python | record | not a duplicate of 2.29: the division draw differs; 306/400 draws share 2.29's code (§8 B-3); COVERAGE-2 DUPLICATE re-judged; degenerate: an operand over the band-2 one-step cap, 391/400 draws (maintainer ruling W1)
2.30.1 | negative_addsub_6_7digit | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 400/400 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.30.2 | negative_mul_6digit | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 400/400 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.30.3 | negative_div_6_7digit | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 400/400 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.30.4 | negative_mixed_ops_6_7digit | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 400/400 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.31 | pemdas_negative_3_4digit | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 400/400 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.32 | pemdas_negative_5_6digit | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 400/400 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
```

## 2. Tool

`python` for every lane. Band 2 is in bands 0-8, where Spec 02 C-10 fixes Python (STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 2.28 --seeds 1` and `2.30.3 --seeds 1`:

```text
===== seed 1  tokens 65  answer '384'
Work out $(82 + (−18)) \times 6$?
<|S|>
<|0|> $(82 + (−18)) × 6$
<|1|> $= (64) × 6$
<|2|> $= 384$
<|/S|>
<|A|>
384
<|/A|>
```

```text
===== seed 1  tokens 313  answer '1,941'
Work out $8,305,539 ÷ 4,279$?
<|S|>
<|0|> $8,305,539 ÷ 4,279$
<|1|> $(+) ÷ (+) = (+)$
<|2|> $8,305 ÷ 4,279 = 1$, $4,279 × 1 = 4,279$, $8,305 − 4,279 = 4,026$
<|3|> $40,265 ÷ 4,279 = 9$, $4,279 × 9 = 38,511$, $40,265 − 38,511 = 1,754$
<|4|> $17,543 ÷ 4,279 = 4$, $4,279 × 4 = 17,116$, $17,543 − 17,116 = 427$
<|5|> $4,279 ÷ 4,279 = 1$, $4,279 × 1 = 4,279$, $4,279 − 4,279 = 0$
<|6|> $= 1,941$
<|/S|>
<|A|>
1,941
<|/A|>
```

## 4. Instance and IR

```text
single operation (2.27, 2.29-2.30.4):
facts:     f0 = a, f1 = b             (int with sign, question order)
relations: r0 := f0 <op> f1           op in {+, −, ×, ÷}
signed PEMDAS (2.28, 2.31, 2.32), one of six shapes:
relations: (a + b) × c | a × b + c | a × (b − c) | −(a + b) × c | a × (b + c) | a ÷ b × c
answer_type: int
```

Comparator type `int`. The operands are signed question numbers (`sN`). The shapes of 2.28/2.31/2.32 are the
generator's six patterns (`substage_basic.py:649-930`); the question shows which one was drawn.

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes it in Python, each integer as its merged reading, each `÷`, `/`, `\div` between integers as an exact quotient, and a sign the question doubles folded (`a + (−b)` prints `a - b`, DESIGN-GUIDE N-38). A span with an exact quotient has two emitters, `int/Fraction` (`Fraction(a, b)`) and `sympy numbers` (`sympy.Rational(a, b)`); the draw key picks one (§8.4.3), and both print the same response. The `bind:` slots, predicates and per-shape templates the text below describes are retired; the `degenerate:`/`exclude:` lines are kept. Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

The single-operation lanes use the two programs of mixed.md: the question's operator in an `@1`
slot, and `Fraction(a, b)` for a division, chosen by the question's glyph. The signed PEMDAS lanes transcribe
each of the six shapes; the `bind:` predicates read the shape from the question text: a division glyph
(shape 6), a leading `−(` (shape 4), `+ (` (shape 1), `) +` (shape 2), two parenthesized groups (shape 3), and
the rest (shape 5, `a × (−b + c)`). The harness of this section checks that every draw of seeds 1-400
selects the program of its own shape: a wrong selection prints a different value and fails the comparison.

**Sweep, seeds 1-400.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l2/harness.py`,
not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its
`exclude:`/`degenerate:` predicates to every draw of seeds 1-400, emitted every kept draw with
`tool_records.emit.emit` (the admission emitter), ran the body, and compared the printed value with the
guess through `tool_records.comparator`. Result: 12 record lanes, 4800 draws, 197 dropped by a predicate, 4603 emitted, run and compared, 0 mismatches, 0 fill errors. Admission (`admission admit --bands 2-2
--seeds 1-400 --tools python`) re-checks the same draws in the pyexec sandbox; its counts are in §11.

### Substage 2.27

Largest admitted record of seeds 1-400: seed 4, 44 tokens.

```lane
stage: 2.27
lane: negative_mixed_ops
tool: python
type: int
degenerate: search('×|\\*|\\\\times', q) and any(x == 100 for x in n)
degenerate: search('÷|/|\\\\div', q) and n[0] == 100 * n[1]
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.27
lane: negative_mixed_ops
seed: 1
source: sampler
tool: python
kind: value
tokens: 37
---
Work out $220 − −607$?
<|tool|>python
print(220 + 607)
<|/tool|>
<|A|>827<|/A|><|endoftext|>
```

```record
stage: 2.27
lane: negative_mixed_ops
seed: 160
source: sampler
tool: python
kind: value
tokens: 41
---
Find the value of $−701 + −278$?
<|tool|>python
print(-701 - 278)
<|/tool|>
<|A|>−979<|/A|><|endoftext|>
```

```record
stage: 2.27
lane: negative_mixed_ops
seed: 4
source: sampler
tool: python
kind: value
tokens: 44
---
What is the value of $−838 − 505$?
<|tool|>python
print(-838 - 505)
<|/tool|>
<|A|>−1,343<|/A|><|endoftext|>
```

### Substage 2.28

Largest admitted record of seeds 1-400: seed 228, 59 tokens.

```lane
stage: 2.28
lane: pemdas_negative
tool: python
type: int
degenerate: search('÷|/|\\\\div', q) and n[0] == n[1]
op: evaluate(m1)
```

```record
stage: 2.28
lane: pemdas_negative
seed: 1
source: sampler
tool: python
kind: value
tokens: 43
---
Work out $(82 + (−18)) \times 6$?
<|tool|>python
print((82 - 18) * 6)
<|/tool|>
<|A|>384<|/A|><|endoftext|>
```

```record
stage: 2.28
lane: pemdas_negative
seed: 2
source: sampler
tool: python
kind: value
tokens: 41
---
Evaluate $(−3) \times (−3) + 56$?
<|tool|>python
print(-3 * -3 + 56)
<|/tool|>
<|A|>65<|/A|><|endoftext|>
```

```record
stage: 2.28
lane: pemdas_negative
seed: 5
source: sampler
tool: python
kind: value
tokens: 41
---
What is $(−6) * (55 − 98)$?
<|tool|>python
print(-6 * (55 - 98))
<|/tool|>
<|A|>258<|/A|><|endoftext|>
```

```record
stage: 2.28
lane: pemdas_negative
seed: 7
source: sampler
tool: python
kind: value
tokens: 46
---
Compute $−(16 + 19) * 15$?
<|tool|>python
print(-(16 + 19) * 15)
<|/tool|>
<|A|>−525<|/A|><|endoftext|>
```

```record
stage: 2.28
lane: pemdas_negative
seed: 9
source: sampler
tool: python
kind: value
tokens: 44
---
Figure out $11 \times (−57 + 44)$?
<|tool|>python
print(11 * (-57 + 44))
<|/tool|>
<|A|>−143<|/A|><|endoftext|>
```

```record
stage: 2.28
lane: pemdas_negative
seed: 19
source: sampler
tool: python
kind: value
tokens: 54
---
Determine the value of $(−18) \div (−2) * 3$?
<|tool|>python
import sympy
print(sympy.Rational(-18, -2) * 3)
<|/tool|>
<|A|>27<|/A|><|endoftext|>
```

```record
stage: 2.28
lane: pemdas_negative
seed: 188
source: sampler
tool: python
kind: value
tokens: 57
---
Determine the value of $(−60) \div (−15) \times 6$?
<|tool|>python
import sympy
print(sympy.Rational(-60, -15) * 6)
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 2.28
lane: pemdas_negative
seed: 228
source: sampler
tool: python
kind: value
tokens: 59
---
Find the value of $(−48) \div (−12) \times 11$?
<|tool|>python
import sympy
print(sympy.Rational(-48, -12) * 11)
<|/tool|>
<|A|>44<|/A|><|endoftext|>
```

### Substage 2.29

Largest admitted record of seeds 1-400: seed 6, 46 tokens.

```lane
stage: 2.29
lane: negative_mixed_ops_4_5digit
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.29
lane: negative_mixed_ops_4_5digit
seed: 6
source: sampler
tool: python
kind: value
tokens: 46
---
Find $−1,059 + −5,826$?
<|tool|>python
print(-1059 - 5826)
<|/tool|>
<|A|>−6,885<|/A|><|endoftext|>
```

```record
stage: 2.29
lane: negative_mixed_ops_4_5digit
seed: 30
source: sampler
tool: python
kind: value
tokens: 42
---
What is the value of $8 × 5,215$?
<|tool|>python
print(8 * 5215)
<|/tool|>
<|A|>41,720<|/A|><|endoftext|>
```

### Substage 2.29.1

Largest admitted record of seeds 1-400: seed 6, 46 tokens.

```lane
stage: 2.29.1
lane: negative_addsub_4_5digit
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.29.1
lane: negative_addsub_4_5digit
seed: 6
source: sampler
tool: python
kind: value
tokens: 46
---
Find $−1,059 + −5,826$?
<|tool|>python
print(-1059 - 5826)
<|/tool|>
<|A|>−6,885<|/A|><|endoftext|>
```

```record
stage: 2.29.1
lane: negative_addsub_4_5digit
seed: 157
source: sampler
tool: python
kind: value
tokens: 45
---
Find $3,152 − 4,891$?
<|tool|>python
print(3152 - 4891)
<|/tool|>
<|A|>−1,739<|/A|><|endoftext|>
```

```record
stage: 2.29.1
lane: negative_addsub_4_5digit
seed: 364
source: sampler
tool: python
kind: value
tokens: 46
---
Determine $−4,577 + 2,053$?
<|tool|>python
print(-4577 + 2053)
<|/tool|>
<|A|>−2,524<|/A|><|endoftext|>
```

### Substage 2.29.2

Largest admitted record of seeds 1-400: seed 141, 44 tokens.

```lane
stage: 2.29.2
lane: negative_mul_4_5digit
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.29.2
lane: negative_mul_4_5digit
seed: 141
source: sampler
tool: python
kind: value
tokens: 44
---
What is the value of $−9,475 × 5$?
<|tool|>python
print(-9475 * 5)
<|/tool|>
<|A|>−47,375<|/A|><|endoftext|>
```

```record
stage: 2.29.2
lane: negative_mul_4_5digit
seed: 15
source: sampler
tool: python
kind: value
tokens: 42
---
Compute the value of $4,423 \times 3$?
<|tool|>python
print(4423 * 3)
<|/tool|>
<|A|>13,269<|/A|><|endoftext|>
```

### Substage 2.29.3

Largest admitted record of seeds 1-400: seed 6, 46 tokens.

```lane
stage: 2.29.3
lane: negative_mixed_all_4_5digit
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.29.3
lane: negative_mixed_all_4_5digit
seed: 6
source: sampler
tool: python
kind: value
tokens: 46
---
Find $−1,059 + −5,826$?
<|tool|>python
print(-1059 - 5826)
<|/tool|>
<|A|>−6,885<|/A|><|endoftext|>
```

```record
stage: 2.29.3
lane: negative_mixed_all_4_5digit
seed: 30
source: sampler
tool: python
kind: value
tokens: 42
---
What is the value of $8 × 5,215$?
<|tool|>python
print(8 * 5215)
<|/tool|>
<|A|>41,720<|/A|><|endoftext|>
```

```record
stage: 2.29.3
lane: negative_mixed_all_4_5digit
seed: 98
source: sampler
tool: python
kind: value
tokens: 41
---
Evaluate $−9 × 7,851$?
<|tool|>python
print(-9 * 7851)
<|/tool|>
<|A|>−70,659<|/A|><|endoftext|>
```

### Substage 2.30.1

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.30.2

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.30.3

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.30.4

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.31

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.32

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| choice | fixed by | status |
|---|---|---|
| operation or shape | the question's operators and parentheses | fixed by the question |
| signs | the question's unary minus, kept on the number | fixed by the question |
| program for a division | STYLE.md §4.3 `Fraction(a, b)` | fixed by rule |
| parentheses | the canonical printer keeps only the ones precedence needs | fixed by rule |

No hidden choice on the kept draws.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies (45 Python phrases, position on
`seed % 2`). Every lane of this file has one program shape per question
expression, so no phrase can select another program.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each row is a requirement on a corrected sibling stage; `blocks?` says whether it keeps a lane from `record`.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | At every difficulty the factors and quotients of 2.27 vary. At difficulty 1.0 `_get_range` returns (100, 999), so `mul_a_max = max(min_val, min(max_val, 50))` is 100 and every product has a factor ±100 (`substage_basic.py:546`), and `quot_max` is 100 so every quotient is ±100 (`:559`). The product is the other factor with `00` appended, and the quotient's magnitude is a constant. Admission drops both now (`degenerate:`); the kept draws are the add and subtract templates. | 2.27: 97/400 products with a ±100 factor, 94/400 quotients of ±100; seeds 5 `$−100 \times 26$`, 9 `$−600 / −6$` → `100` | no (degenerate) |
| B-2 | `(−a) ÷ (−a) × c` is not drawn: its answer is `c`, a copy of the last operand. | 2.28: 6/400 draws; seeds 42 `$(−3) \div (−3) × 13$` → `13`, 84, 106 | no (degenerate) |
| B-3 | 2.29.3 differs from 2.29 in more than its division draw. Its add, subtract and multiply code is 2.29's (`:936` against `:1251`), so 306 of 400 draws share 2.29's distribution and COVERAGE-2 measured 71% equal (question, answer) pairs at equal seeds. The division part differs (dividend at most 99,999), so the lane is its own distribution, not a duplicate (below the 90% redundancy line of the 07-24 audit); it stays `record`. | 2.29 and 2.29.3 seeds 1-3 print the same questions | no |
| B-4 | The sign rule line states the question's order. 2.30.2 swaps the operands after it fixes the sign rule (`:1519` swap, `:1529-1536` rule from `sign_a`, `sign_b`), so `−74 × 240,891` shows `(+) × (−) = (−)` (a DSL-only trace defect). | 2.30.2 seed 1 | no |
| B-5 | No magic jump in the signed PEMDAS trace: `(82 + (−18)) × 6` goes to `(64) × 6` in one line (a DSL-only trace defect). | 2.28 seed 1 | no |

## 9. Conventions

None beyond STYLE.md. The six-shape `bind:` list is shared verbatim by 2.28, 2.31 and 2.32.

## 10. Open questions for the maintainer

None for this family.

## 11. Not verified

- Lint: `lint_records.py --jobs 2` over multiplication.md and the nine band-2 files of lane leaf L2 printed `SUMMARY PASS (v2 rules)`, 0 violations (2026-09-27). It ran every distinct filled program of every admitted draw (L84, L85), not only the records shown here.
- Admission: `admission admit --bands 2-2 --stages <the 49 L2 stages> --seeds 1-400 --tools python --workers 2` (output `/tmp/claude-1000/b26/adm/L2`, 2026-09-27). For this file's stages (2.27, 2.28, 2.29, 2.29.1, 2.29.2, 2.29.3, 2.30.1, 2.30.2, 2.30.3, 2.30.4, 2.31, 2.32): 4800 draws, 4603 admitted, degenerate_instance 197. No family-side reject, no collision, no exemplar mismatch in the whole run.
- Every admitted body of the run (18,596) was also checked by a scratch structural test: the body's numbers are the question's numbers in question order, and the body and the question's expression agree under 8 random substitutions of those numbers (an equal pair on every second try for a relation). 0 failures. A mis-bound `>` for `>=` passes the value check on unequal operands; this test is what excludes it.
- Only difficulty 1.0 is measured. Another difficulty draws other operand ranges, so the predicate counts of §1 can change.
- The DSL defects of §8 are read from draws and generator code; no DSL trace was checked line by line beyond the quoted samples.
- The learnability of the no-scratch guess is not measured (multiplication.md §5 discusses it for products).
- 2.27 keeps only its add and subtract templates at difficulty 1.0 (§8 B-1). At a difficulty below 0.8 `_get_range` returns smaller ranges and the ±100 constants may not occur; the predicates are measured at 1.0 only.
- Review-only rules this file relies on (STYLE.md §10): the program transcribes the question (§4.3), names (§4.3), shortest faithful form (§9).
