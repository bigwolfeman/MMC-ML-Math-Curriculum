# Trace family: arithmetic.pemdas_v2 (band 2)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L2). `lint_records.py --jobs 2` over this file, multiplication.md and the other L2 band-2 files: SUMMARY PASS (v2 rules), 0 violations (2026-09-27).

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for every lane. The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

One-step cap (W-GRP, Spec 03, 2026-10-05; STYLE §0 maintainer ruling W1): a tool record's weighted response must be predictable in one step, so a `degenerate:` line drops the draws whose operands are too large (one operation: an addend over 4 digits, or a product, quotient or remainder past 2-by-2 or 1-by-4 digits; several operations: an operand over 2 digits). A lane with every draw over the cap is `none`. The coverage rows give the counts; the DSL pass still teaches these instances step by step. Sampler records were re-seeded inside the cap.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L2 (bands 2-6 wave, band 2). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

## 1. Substages covered

All fifteen substages share `PEMDASGenerator` (`generators/arithmetic/pemdas_v2.py:104`). A substage is a
configuration (`generators/config/arithmetic_stages/other.py`): operand ranges, whether division,
three-operation chains and parentheses are drawn. Each problem type is a lane with one expression shape:

| lane | shape | program |
|---|---|---|
| `add_multiply` | `a + b × c` | `print(a + b * c)` |
| `multiply_add` | `a × b + c` | `print(a * b + c)` |
| `three_operations` | `a + b × c − d` | `print(a + b * c - d)` |
| `div_add` | `a ÷ b + c` | `print(Fraction(a, b) + c)` |
| `add_div` | `a + b ÷ c` | `print(a + Fraction(b, c))` |
| `left_to_right` | `a × b ÷ c` | `print(Fraction(a * b, c))` |
| `parentheses` | `(a + b) × c` or `a × (b + c)` | one program per shape |

| id | lanes drawn | operand range at difficulty 1.0 | how it differs |
|---|---|---|---|
| 2.16 | add_multiply, multiply_add, three_operations | 10-99, factors to 15 | |
| 2.16.1 | add_multiply, multiply_add | 1-20, factors to 10 | 2 operations, no division |
| 2.16.2 | add_multiply, multiply_add, div_add, add_div, left_to_right | 1-50, factors to 12 | adds division |
| 2.16.3 | all seven | 1-99, factors to 15 | adds parentheses and 3 operations |
| 2.17 | add_multiply, multiply_add, three_operations | 100-9,999, factors to 50 | |
| 2.17.1 | add_multiply, multiply_add | 100-500, factors to 20 | |
| 2.17.2 | add_multiply, multiply_add, div_add, add_div, left_to_right | 100-2,000, factors to 30 | adds division |
| 2.17.3 | 2.17.2's five + parentheses | as 2.17.2 | its config is 2.17.2's plus parentheses (§8 B-3) |
| 2.17.4 | 2.17.2's five + three_operations (weight 3) | 100-2,000, factors to 30 | |
| 2.17.5 | all seven | 100-9,999, factors to 50 | |
| 2.18 | add_multiply, multiply_add, three_operations | 10,000-999,999, factors to 99 | |
| 2.18.1 | add_multiply, multiply_add | 10,000-50,000, factors to 50 | |
| 2.18.2 | add_multiply, multiply_add | 10,000-200,000, factors to 50 | the docstring says it adds division; the config does not (§8 B-4) |
| 2.18.3 | add_multiply, multiply_add, three_operations | 10,000-999,999, factors to 50 | the docstring says all operations and parentheses (§8 B-4) |
| 2.19 | add_multiply, multiply_add, three_operations | 1,000,000-99,999,999, factors to 150 | |

The module has no other band-2 substage. Coverage (seeds 1-400):

```coverage
module: arithmetic/pemdas_v2.py
stage | lane | tool | status | note
2.16 | add_multiply | python | record |
2.16 | three_operations | python | record |
2.16 | multiply_add | python | record |
2.16.1 | add_multiply | python | record |
2.16.1 | multiply_add | python | record |
2.16.2 | multiply_add | python | record |
2.16.2 | add_multiply | python | record |
2.16.2 | left_to_right | python | beside | §8 B-1, B-2: copies 48/79 and wrong DSL answers 3/79 together are 51/79 draws, over the half that a predicate may drop (STYLE.md §6.4); 4 distinct answers
2.16.2 | div_add | python | record |
2.16.2 | add_div | python | record | degenerate: an operand over the band-2 one-step cap, 8/79 draws (maintainer ruling W1)
2.16.3 | multiply_add | python | record |
2.16.3 | parentheses | python | record |
2.16.3 | left_to_right | python | beside | §8 B-1, B-2: copies 31/61 and wrong DSL answers 5/61 together are 36/61 draws, over the half that a predicate may drop (STYLE.md §6.4)
2.16.3 | div_add | python | record | degenerate: an operand over the band-2 one-step cap, 3/52 draws (maintainer ruling W1)
2.16.3 | add_div | python | record | degenerate: an operand over the band-2 one-step cap, 15/59 draws (maintainer ruling W1)
2.16.3 | add_multiply | python | record |
2.16.3 | three_operations | python | record |
2.17 | add_multiply | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 149/149 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17 | three_operations | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 120/120 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17 | multiply_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 131/131 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.1 | add_multiply | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 209/209 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.1 | multiply_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 191/191 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.2 | multiply_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 81/81 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.2 | add_multiply | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 89/89 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.2 | left_to_right | python | record | degenerate: `c` equals `a` or `b` (a copy), 18/79 draws (§8 B-1); `c` does not divide `a × b` (wrong DSL answer), 6/79 draws (§8 B-2); degenerate: an operand over the band-2 one-step cap, 47/79 draws (maintainer ruling W1)
2.17.2 | div_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 72/72 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.2 | add_div | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 79/79 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.3 | multiply_add | python | beside | §8 B-3: DUPLICATE of 2.17.2 multiply_add (same generator code and parameters)
2.17.3 | add_multiply | python | beside | §8 B-3: DUPLICATE of 2.17.2 add_multiply (same generator code and parameters)
2.17.3 | left_to_right | python | beside | §8 B-3: DUPLICATE of 2.17.2 left_to_right (same generator code and parameters)
2.17.3 | div_add | python | beside | §8 B-3: DUPLICATE of 2.17.2 div_add (same generator code and parameters)
2.17.3 | add_div | python | beside | §8 B-3: DUPLICATE of 2.17.2 add_div (same generator code and parameters)
2.17.3 | parentheses | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 47/47 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.4 | multiply_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 51/51 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.4 | three_operations | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 135/135 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.4 | left_to_right | python | record | degenerate: `c` equals `a` or `b` (a copy), 17/55 draws (§8 B-1); `c` does not divide `a × b` (wrong DSL answer), 2/55 draws (§8 B-2); degenerate: an operand over the band-2 one-step cap, 34/55 draws (maintainer ruling W1)
2.17.4 | div_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 44/44 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.4 | add_div | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 54/54 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.4 | add_multiply | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 61/61 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.5 | multiply_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 61/61 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.5 | parentheses | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 57/57 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.5 | left_to_right | python | record | degenerate: `c` equals `a` or `b` (a copy), 17/61 draws (§8 B-1); `c` does not divide `a × b` (wrong DSL answer), 0/61 draws of seeds 1-400, fires on held-out seed 445 and held-out seed 1061 (§8 B-2); degenerate: an operand over the band-2 one-step cap, 53/61 draws (maintainer ruling W1)
2.17.5 | div_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 52/52 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.5 | add_div | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 59/59 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.5 | add_multiply | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 69/69 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.17.5 | three_operations | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 41/41 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.18 | add_multiply | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 149/149 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.18 | three_operations | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 120/120 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.18 | multiply_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 131/131 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.18.1 | add_multiply | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 209/209 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.18.1 | multiply_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 191/191 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.18.2 | add_multiply | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 209/209 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.18.2 | multiply_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 191/191 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.18.3 | add_multiply | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 149/149 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.18.3 | three_operations | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 120/120 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.18.3 | multiply_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 131/131 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.19 | add_multiply | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 149/149 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.19 | three_operations | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 120/120 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
2.19 | multiply_add | python | none | no tool variant: every draw has an operand over the band-2 one-step cap, 131/131 draws (maintainer ruling W1, STYLE §6.2); the DSL pass teaches it
```

## 2. Tool

`python` for every lane. Band 2 is in bands 0-8, where Spec 02 C-10 fixes Python (STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 2.16.3 --seeds 1`:

```text
===== seed 1  tokens 149  answer '263'
Work out $11 \times 15 + 98$?
<|S|>
<|0|> $11 × 15 + 98$
<|1|> $11 × 15$
<|2|> $= 11 × (10 + 5)$
<|3|> $11 × 5 = 55$
<|4|> $11 × 10 = 110$
<|5|> $55 + 110$
<|6|> C:000
<|7|> $= 165$
<|8|> $165 + 98$
<|9|> C:110
<|0|> $= 263$
<|/S|>
<|A|>
263
<|/A|>
```

## 4. Instance and IR

```text
facts:     f0..f3 = the operands, question order (int)
relations: the lane's shape (table of §1), evaluated by precedence, left to right within a level
query:     the value
answer_type: int
```

Comparator type `int`. Every division of the module is meant to be exact. `left_to_right` is exact only
when `c` divides `a × b`, and the generator breaks that on some draws (§8 B-2).

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes it in Python, each integer as its merged reading, each `÷`, `/`, `\div` between integers as an exact quotient, and a sign the question doubles folded (`a + (−b)` prints `a - b`, DESIGN-GUIDE N-38). A span with an exact quotient has two emitters, `int/Fraction` (`Fraction(a, b)`) and `sympy numbers` (`sympy.Rational(a, b)`); the draw key picks one (§8.4.3), and both print the same response. The `bind:` slots, predicates and per-shape templates the text below describes are retired; the `degenerate:`/`exclude:` lines are kept. Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

The body is the question's expression with the multiplication glyph written `*` and each
division written `Fraction(dividend, divisor)` (STYLE.md §4.3). In `left_to_right` the dividend is the
product `a * b`, an integer expression, so the division is `Fraction(a * b, c)`: the product is taken
first, as the question's left-to-right order says. A lane that draws one operator per shape needs no
`bind:` line; `parentheses` has two shapes and a predicate on `$(`.

`left_to_right` drops two kinds of draw at admission. A copy (`c` equal to `a` or `b`: the answer is the
other operand, §8 B-1) and a draw whose DSL answer is wrong (`c` does not divide `a × b`, §8 B-2). In 2.16.2
and 2.16.3 those two predicates would drop 51 of 79 and 36 of 61 draws, more than half (STYLE.md §6.4 floor),
so those two lanes are `beside`.

**Sweep, seeds 1-400.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l2/harness.py`,
not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its
`exclude:`/`degenerate:` predicates to every draw of seeds 1-400, emitted every kept draw with
`tool_records.emit.emit` (the admission emitter), ran the body, and compared the printed value with the
guess through `tool_records.comparator`. Result: 52 record lanes, 5507 draws, 60 dropped by a predicate, 5447 emitted, run and compared, 0 mismatches, 0 fill errors. Admission (`admission admit --bands 2-2
--seeds 1-400 --tools python`) re-checks the same draws in the pyexec sandbox; its counts are in §11.

### Substage 2.16

Largest admitted record of seeds 1-400: seed 337, 44 tokens.

```lane
stage: 2.16
lane: add_multiply
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16
lane: add_multiply
seed: 1
source: sampler
tool: python
kind: value
tokens: 42
---
Work out $82 + 15 \times 14$?
<|tool|>python
print(82 + 15 * 14)
<|/tool|>
<|A|>292<|/A|><|endoftext|>
```

```record
stage: 2.16
lane: add_multiply
seed: 337
source: sampler
tool: python
kind: value
tokens: 44
---
What is the value of $73 + 15 × 10$?
<|tool|>python
print(73 + 15 * 10)
<|/tool|>
<|A|>223<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 141, 53 tokens.

```lane
stage: 2.16
lane: three_operations
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16
lane: three_operations
seed: 5
source: sampler
tool: python
kind: value
tokens: 46
---
What is $42 + 13 * 7 - 89$?
<|tool|>python
print(42 + 13 * 7 - 89)
<|/tool|>
<|A|>44<|/A|><|endoftext|>
```

```record
stage: 2.16
lane: three_operations
seed: 141
source: sampler
tool: python
kind: value
tokens: 53
---
What is the value of $13 + 11 \times 14 - 61$?
<|tool|>python
print(13 + 11 * 14 - 61)
<|/tool|>
<|A|>106<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 93, 45 tokens.

```lane
stage: 2.16
lane: multiply_add
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16
lane: multiply_add
seed: 7
source: sampler
tool: python
kind: value
tokens: 37
---
Compute $4 \times 8 + 93$?
<|tool|>python
print(4 * 8 + 93)
<|/tool|>
<|A|>125<|/A|><|endoftext|>
```

```record
stage: 2.16
lane: multiply_add
seed: 93
source: sampler
tool: python
kind: value
tokens: 45
---
What is the value of $11 \times 13 + 55$?
<|tool|>python
print(11 * 13 + 55)
<|/tool|>
<|A|>198<|/A|><|endoftext|>
```

### Substage 2.16.1

Largest admitted record of seeds 1-400: seed 390, 43 tokens.

```lane
stage: 2.16.1
lane: add_multiply
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.1
lane: add_multiply
seed: 1
source: sampler
tool: python
kind: value
tokens: 37
---
Work out $19 + 3 \times 6$?
<|tool|>python
print(19 + 3 * 6)
<|/tool|>
<|A|>37<|/A|><|endoftext|>
```

```record
stage: 2.16.1
lane: add_multiply
seed: 160
source: sampler
tool: python
kind: value
tokens: 39
---
Find the value of $17 + 7 \times 8$?
<|tool|>python
print(17 + 7 * 8)
<|/tool|>
<|A|>73<|/A|><|endoftext|>
```

```record
stage: 2.16.1
lane: add_multiply
seed: 390
source: sampler
tool: python
kind: value
tokens: 43
---
Determine the value of $17 + 10 × 10$?
<|tool|>python
print(17 + 10 * 10)
<|/tool|>
<|A|>117<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 92, 43 tokens.

```lane
stage: 2.16.1
lane: multiply_add
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.1
lane: multiply_add
seed: 5
source: sampler
tool: python
kind: value
tokens: 36
---
What is $7 × 10 + 1$?
<|tool|>python
print(7 * 10 + 1)
<|/tool|>
<|A|>71<|/A|><|endoftext|>
```

```record
stage: 2.16.1
lane: multiply_add
seed: 340
source: sampler
tool: python
kind: value
tokens: 41
---
Determine the value of $3 \times 10 + 18$?
<|tool|>python
print(3 * 10 + 18)
<|/tool|>
<|A|>48<|/A|><|endoftext|>
```

```record
stage: 2.16.1
lane: multiply_add
seed: 92
source: sampler
tool: python
kind: value
tokens: 43
---
Compute the value of $10 * 10 + 18$?
<|tool|>python
print(10 * 10 + 18)
<|/tool|>
<|A|>118<|/A|><|endoftext|>
```

### Substage 2.16.2

Largest admitted record of seeds 1-400: seed 82, 43 tokens.

```lane
stage: 2.16.2
lane: multiply_add
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.2
lane: multiply_add
seed: 1
source: sampler
tool: python
kind: value
tokens: 39
---
Work out $11 \times 3 + 17$?
<|tool|>python
print(11 * 3 + 17)
<|/tool|>
<|A|>50<|/A|><|endoftext|>
```

```record
stage: 2.16.2
lane: multiply_add
seed: 337
source: sampler
tool: python
kind: value
tokens: 42
---
What is the value of $9 * 10 + 24$?
<|tool|>python
print(9 * 10 + 24)
<|/tool|>
<|A|>114<|/A|><|endoftext|>
```

```record
stage: 2.16.2
lane: multiply_add
seed: 82
source: sampler
tool: python
kind: value
tokens: 43
---
What is the value of $9 \times 10 + 19$?
<|tool|>python
print(9 * 10 + 19)
<|/tool|>
<|A|>109<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 379, 43 tokens.

```lane
stage: 2.16.2
lane: add_multiply
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.2
lane: add_multiply
seed: 2
source: sampler
tool: python
kind: value
tokens: 35
---
Evaluate $6 + 3 \times 7$?
<|tool|>python
print(6 + 3 * 7)
<|/tool|>
<|A|>27<|/A|><|endoftext|>
```

```record
stage: 2.16.2
lane: add_multiply
seed: 379
source: sampler
tool: python
kind: value
tokens: 43
---
Find the value of $13 + 10 × 10$?
<|tool|>python
print(13 + 10 * 10)
<|/tool|>
<|A|>113<|/A|><|endoftext|>
```

`left_to_right` is `beside` (§8 B-1, B-2). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 2.16.2
lane: left_to_right
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.2
lane: left_to_right
seed: 6
source: beside
tool: python
kind: value
note: §8 B-1: the origin draw is the copy 3 × 5 ÷ 3; the numbers change to 6, 14, 12 (12 divides 6 × 14 and equals neither factor), the instance the sibling draws
tokens: 47
---
Find $6 \times 14 \div 12$?
<|tool|>python
from fractions import Fraction
print(Fraction(6 * 14, 12))
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 311, 53 tokens.

```lane
stage: 2.16.2
lane: div_add
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.2
lane: div_add
seed: 7
source: sampler
tool: python
kind: value
tokens: 49
---
Compute $20 \div 4 + 42$?
<|tool|>python
import sympy
print(sympy.Rational(20, 4) + 42)
<|/tool|>
<|A|>47<|/A|><|endoftext|>
```

```record
stage: 2.16.2
lane: div_add
seed: 71
source: sampler
tool: python
kind: value
tokens: 51
---
Evaluate $20 \div 10 + 17$?
<|tool|>python
from fractions import Fraction
print(Fraction(20, 10) + 17)
<|/tool|>
<|A|>19<|/A|><|endoftext|>
```

```record
stage: 2.16.2
lane: div_add
seed: 311
source: sampler
tool: python
kind: value
tokens: 53
---
What is the value of $12 ÷ 6 + 28$?
<|tool|>python
import sympy
print(sympy.Rational(12, 6) + 28)
<|/tool|>
<|A|>30<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 320, 52 tokens.

```lane
stage: 2.16.2
lane: add_div
tool: python
type: int
degenerate: any(x >= 100 for x in n)
op: evaluate(m1)
```

```record
stage: 2.16.2
lane: add_div
seed: 9
source: sampler
tool: python
kind: value
tokens: 48
---
Figure out $40 + 42 \div 7$?
<|tool|>python
import sympy
print(40 + sympy.Rational(42, 7))
<|/tool|>
<|A|>46<|/A|><|endoftext|>
```

```record
stage: 2.16.2
lane: add_div
seed: 320
source: sampler
tool: python
kind: value
tokens: 52
---
Determine the value of $33 + 36 ÷ 12$?
<|tool|>python
import sympy
print(33 + sympy.Rational(36, 12))
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

### Substage 2.16.3

Largest admitted record of seeds 1-400: seed 108, 43 tokens.

```lane
stage: 2.16.3
lane: multiply_add
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.3
lane: multiply_add
seed: 1
source: sampler
tool: python
kind: value
tokens: 42
---
Work out $11 \times 15 + 98$?
<|tool|>python
print(11 * 15 + 98)
<|/tool|>
<|A|>263<|/A|><|endoftext|>
```

```record
stage: 2.16.3
lane: multiply_add
seed: 108
source: sampler
tool: python
kind: value
tokens: 43
---
Compute the value of $13 * 15 + 11$?
<|tool|>python
print(13 * 15 + 11)
<|/tool|>
<|A|>206<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 216, 48 tokens.

```lane
stage: 2.16.3
lane: parentheses
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.3
lane: parentheses
seed: 2
source: sampler
tool: python
kind: value
tokens: 42
---
Evaluate $(12 + 11) \times 7$?
<|tool|>python
print((12 + 11) * 7)
<|/tool|>
<|A|>161<|/A|><|endoftext|>
```

```record
stage: 2.16.3
lane: parentheses
seed: 23
source: sampler
tool: python
kind: value
tokens: 38
---
Find $11 × (3 + 11)$?
<|tool|>python
print(11 * (3 + 11))
<|/tool|>
<|A|>154<|/A|><|endoftext|>
```

```record
stage: 2.16.3
lane: parentheses
seed: 216
source: sampler
tool: python
kind: value
tokens: 48
---
What is the value of $(83 + 24) × 13$?
<|tool|>python
print((83 + 24) * 13)
<|/tool|>
<|A|>1,391<|/A|><|endoftext|>
```

`left_to_right` is `beside` (§8 B-1, B-2). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 2.16.3
lane: left_to_right
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.3
lane: left_to_right
seed: 17
source: beside
tool: python
kind: value
note: §8 B-1: the origin draw is the copy 6 × 8 ÷ 8; the numbers change to 6, 15, 9 (9 divides 6 × 15 and equals neither factor), the instance the sibling draws
tokens: 49
---
Compute the value of $6 × 15 \div 9$?
<|tool|>python
import sympy
print(sympy.Rational(6 * 15, 9))
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 192, 54 tokens.

```lane
stage: 2.16.3
lane: div_add
tool: python
type: int
degenerate: any(x >= 100 for x in n)
op: evaluate(m1)
```

```record
stage: 2.16.3
lane: div_add
seed: 7
source: sampler
tool: python
kind: value
tokens: 49
---
Compute $32 \div 4 + 84$?
<|tool|>python
import sympy
print(sympy.Rational(32, 4) + 84)
<|/tool|>
<|A|>92<|/A|><|endoftext|>
```

```record
stage: 2.16.3
lane: div_add
seed: 71
source: sampler
tool: python
kind: value
tokens: 52
---
Evaluate $20 \div 10 + 34$?
<|tool|>python
import sympy
print(sympy.Rational(20, 10) + 34)
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

```record
stage: 2.16.3
lane: div_add
seed: 192
source: sampler
tool: python
kind: value
tokens: 54
---
Determine the value of $90 ÷ 15 + 12$?
<|tool|>python
import sympy
print(sympy.Rational(90, 15) + 12)
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 279, 52 tokens.

```lane
stage: 2.16.3
lane: add_div
tool: python
type: int
degenerate: any(x >= 100 for x in n)
op: evaluate(m1)
```

```record
stage: 2.16.3
lane: add_div
seed: 9
source: sampler
tool: python
kind: value
tokens: 48
---
Figure out $79 + 42 \div 7$?
<|tool|>python
import sympy
print(79 + sympy.Rational(42, 7))
<|/tool|>
<|A|>85<|/A|><|endoftext|>
```

```record
stage: 2.16.3
lane: add_div
seed: 279
source: sampler
tool: python
kind: value
tokens: 52
---
What is the value of $46 + 28 ÷ 14$?
<|tool|>python
from fractions import Fraction
print(46 + Fraction(28, 14))
<|/tool|>
<|A|>48<|/A|><|endoftext|>
```

```record
stage: 2.16.3
lane: add_div
seed: 40
source: sampler
tool: python
kind: value
tokens: 48
---
Determine $75 + 20 \div 10$?
<|tool|>python
from fractions import Fraction
print(75 + Fraction(20, 10))
<|/tool|>
<|A|>77<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 43, 44 tokens.

```lane
stage: 2.16.3
lane: add_multiply
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.3
lane: add_multiply
seed: 14
source: sampler
tool: python
kind: value
tokens: 40
---
Calculate $79 + 13 * 14$?
<|tool|>python
print(79 + 13 * 14)
<|/tool|>
<|A|>261<|/A|><|endoftext|>
```

```record
stage: 2.16.3
lane: add_multiply
seed: 43
source: sampler
tool: python
kind: value
tokens: 44
---
Compute the value of $37 + 13 \times 14$?
<|tool|>python
print(37 + 13 * 14)
<|/tool|>
<|A|>219<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 365, 52 tokens.

```lane
stage: 2.16.3
lane: three_operations
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.16.3
lane: three_operations
seed: 19
source: sampler
tool: python
kind: value
tokens: 49
---
Determine the value of $6 + 14 * 10 - 16$?
<|tool|>python
print(6 + 14 * 10 - 16)
<|/tool|>
<|A|>130<|/A|><|endoftext|>
```

```record
stage: 2.16.3
lane: three_operations
seed: 365
source: sampler
tool: python
kind: value
tokens: 52
---
What is the value of $37 + 13 × 14 - 20$?
<|tool|>python
print(37 + 13 * 14 - 20)
<|/tool|>
<|A|>199<|/A|><|endoftext|>
```

### Substage 2.17

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.17.1

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.17.2

Largest admitted record of seeds 1-400: seed 105, 55 tokens.

```lane
stage: 2.17.2
lane: left_to_right
tool: python
type: int
degenerate: n[0] == n[2] or n[1] == n[2]
degenerate: n[0] * n[1] % n[2] != 0
degenerate: any(x >= 100 for x in n)
op: evaluate(m1)
```

```record
stage: 2.17.2
lane: left_to_right
seed: 6
source: sampler
tool: python
kind: value
tokens: 49
---
Find $14 × 44 \div 28$?
<|tool|>python
from fractions import Fraction
print(Fraction(14 * 44, 28))
<|/tool|>
<|A|>22<|/A|><|endoftext|>
```

```record
stage: 2.17.2
lane: left_to_right
seed: 105
source: sampler
tool: python
kind: value
tokens: 55
---
Find the value of $26 \times 75 \div 13$?
<|tool|>python
import sympy
print(sympy.Rational(26 * 75, 13))
<|/tool|>
<|A|>150<|/A|><|endoftext|>
```

### Substage 2.17.3

`multiply_add` is `beside` (§8 B-3). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 2.17.3
lane: multiply_add
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.17.3
lane: multiply_add
seed: 1
source: beside
tool: python
kind: value
note: §8 B-3: the origin numbers, with the parentheses that make the sum first; the sibling draws parenthesized shapes only
tokens: 50
---
Work out $20 \times (29 + 1,743)$?
<|tool|>python
print(20 * (29 + 1743))
<|/tool|>
<|A|>35,440<|/A|><|endoftext|>
```

`add_multiply` is `beside` (§8 B-3). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 2.17.3
lane: add_multiply
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.17.3
lane: add_multiply
seed: 2
source: beside
tool: python
kind: value
note: §8 B-3: the origin numbers, with the parentheses that make the sum first; the sibling draws parenthesized shapes only
tokens: 46
---
Evaluate $(287 + 4) \times 13$?
<|tool|>python
print((287 + 4) * 13)
<|/tool|>
<|A|>3,783<|/A|><|endoftext|>
```

`left_to_right` is `beside` (§8 B-3). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 2.17.3
lane: left_to_right
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.17.3
lane: left_to_right
seed: 30
source: beside
tool: python
kind: value
note: §8 B-3: the origin numbers (27 divides 108), with the parentheses that make the quotient first
tokens: 54
---
What is the value of $19 \times (108 / 27)$?
<|tool|>python
from fractions import Fraction
print(19 * Fraction(108, 27))
<|/tool|>
<|A|>76<|/A|><|endoftext|>
```

`div_add` is `beside` (§8 B-3). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 2.17.3
lane: div_add
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.17.3
lane: div_add
seed: 7
source: beside
tool: python
kind: value
note: §8 B-3: parentheses around the divisor sum; c changes from 1,433 to 200 so that 6 + 200 divides 618, as the sibling requires of an exact quotient
tokens: 51
---
Compute $618 \div (6 + 200)$?
<|tool|>python
import sympy
print(sympy.Rational(618, 6 + 200))
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

`add_div` is `beside` (§8 B-3). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 2.17.3
lane: add_div
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.17.3
lane: add_div
seed: 212
source: beside
tool: python
kind: value
note: §8 B-3: the origin numbers (3 divides 1,347 + 72), with the parentheses that make the sum first
tokens: 54
---
Work out $(1,347 + 72) / 3$?
<|tool|>python
from fractions import Fraction
print(Fraction(1347 + 72, 3))
<|/tool|>
<|A|>473<|/A|><|endoftext|>
```

### Substage 2.17.4

Largest admitted record of seeds 1-400: seed 35, 52 tokens.

```lane
stage: 2.17.4
lane: left_to_right
tool: python
type: int
degenerate: n[0] == n[2] or n[1] == n[2]
degenerate: n[0] * n[1] % n[2] != 0
degenerate: any(x >= 100 for x in n)
op: evaluate(m1)
```

```record
stage: 2.17.4
lane: left_to_right
seed: 35
source: sampler
tool: python
kind: value
tokens: 52
---
Find the value of $14 × 65 \div 26$?
<|tool|>python
from fractions import Fraction
print(Fraction(14 * 65, 26))
<|/tool|>
<|A|>35<|/A|><|endoftext|>
```

```record
stage: 2.17.4
lane: left_to_right
seed: 48
source: sampler
tool: python
kind: value
tokens: 51
---
Determine the value of $24 * 36 ÷ 6$?
<|tool|>python
from fractions import Fraction
print(Fraction(24 * 36, 6))
<|/tool|>
<|A|>144<|/A|><|endoftext|>
```

### Substage 2.17.5

Largest admitted record of seeds 1-400: seed 287, 54 tokens.

```lane
stage: 2.17.5
lane: left_to_right
tool: python
type: int
degenerate: n[0] == n[2] or n[1] == n[2]
degenerate: n[0] * n[1] % n[2] != 0
degenerate: any(x >= 100 for x in n)
op: evaluate(m1)
```

```record
stage: 2.17.5
lane: left_to_right
seed: 10
source: sampler
tool: python
kind: value
tokens: 49
---
Compute $28 * 63 \div 4$?
<|tool|>python
import sympy
print(sympy.Rational(28 * 63, 4))
<|/tool|>
<|A|>441<|/A|><|endoftext|>
```

```record
stage: 2.17.5
lane: left_to_right
seed: 287
source: sampler
tool: python
kind: value
tokens: 54
---
What is the value of $17 \times 57 \div 3$?
<|tool|>python
import sympy
print(sympy.Rational(17 * 57, 3))
<|/tool|>
<|A|>323<|/A|><|endoftext|>
```

```record
stage: 2.17.5
lane: left_to_right
seed: 29
source: sampler
tool: python
kind: value
tokens: 49
---
Calculate $24 * 89 ÷ 6$?
<|tool|>python
import sympy
print(sympy.Rational(24 * 89, 6))
<|/tool|>
<|A|>356<|/A|><|endoftext|>
```

### Substage 2.18

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.18.1

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.18.2

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.18.3

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

### Substage 2.19

No tool record: every draw of this substage's record lanes has an operand over the band-2 one-step cap (maintainer ruling W1, STYLE §6.2); the coverage rows give the counts. The DSL pass teaches it.

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| choice | fixed by | status |
|---|---|---|
| shape | the lane's question template, and `$(` for the two parentheses shapes | fixed by the question |
| operand order | the question's order | fixed by the question |
| division | STYLE.md §4.3 `Fraction(dividend, divisor)` | fixed by rule |
| parentheses in the program | the canonical printer: only where precedence needs them | fixed by rule |

No hidden choice on the kept draws. Rejected for `left_to_right`: `a * Fraction(b, c)` (it divides before it
multiplies, against the question's left-to-right order) and `Fraction(a) * b / c` (a constructor call that
only exists to reach `/`).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies (45 Python phrases, position on
`seed % 2`). Every lane of this file has one program shape per question
expression, so no phrase can select another program.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each row is a requirement on a corrected sibling stage; `blocks?` says whether it keeps a lane from `record`.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | `a × b ÷ c` never has `c = a` or `c = b`: then the answer is the other operand, a copy. The generator draws the quotient first and factors `product = quotient × c` (`pemdas_v2.py:524-536`), so `a = c` is common. The quotient also takes only 2-5 in 2.16.2 (4 distinct answers). Admission drops the copies in 2.17.x; 2.16.2 and 2.16.3 are `beside` (over half dropped with B-2). | copies: 2.16.2 48/79, 2.16.3 31/61, 2.17.2 18/79, 2.17.3 16/73, 2.17.4 17/55, 2.17.5 17/61; 2.16.2 seed 6 `$3 \times 5 \div 3$` → `5` | yes: 2.16.2, 2.16.3 left_to_right |
| B-2 | The DSL answer of `a × b ÷ c` is the value of the expression. When `product` is odd the factor search stops at `a = 2` without dividing it (`pemdas_v2.py:534`, `while product % a != 0 and a > 2`), `b = product // 2` floors (`:536`), and the answer is the intended quotient, not `a × b ÷ c` (a wrong answer). Admission drops these draws (`degenerate: n[0] * n[1] % n[2] != 0`). This also trains a wrong answer in the DSL channel today; it belongs in the deferred-stage repair queue. | 2.16.2 seed 211 `$2 × 10 / 7$` → `3` (true 20/7); 2.17.2 seed 34 `$2 \times 981 \div 13$` → `151` (true 1962/13). Counts: 2.16.2 3, 2.16.3 5, 2.17.2 6, 2.17.3 6, 2.17.4 2, 2.17.5 0 | yes, with B-1, in 2.16.2 and 2.16.3 |
| B-3 | 2.17.3 draws what its docstring says: parentheses only. `PEMDAS_3_4_DIGIT_3_CONFIG` is `PEMDAS_3_4_DIGIT_2_CONFIG` plus `allow_parentheses` (`config/arithmetic_stages/other.py:406`, `:442`; equal params at difficulty 1.0), so its `multiply_add`, `add_multiply`, `div_add`, `add_div` and `left_to_right` lanes are 2.17.2's lanes (DUPLICATE). The sibling puts every two-operation shape in the parentheses that change its order. | 2.17.3 seeds 1-400: 353 of 400 draws in the five shared lanes; same generator code and parameters as 2.17.2 | yes: 2.17.3's five shared lanes |
| B-4 | A substage draws the lanes its docstring names. 2.18.2's docstring says it adds division and 2.18.3's says all operations and parentheses; their configs enable neither, so 2.18.2 draws the lanes of 2.18.1 and 2.18.3 those of 2.18. | 2.18.2: add_multiply 209, multiply_add 191; 2.18.3: add_multiply 149, three_operations 120, multiply_add 131 | no |
| B-5 | An imperative query does not end in `?` (multiplication.md §8 B-3). | 2.16.3 seed 1 `Work out $11 \times 15 + 98$?` | no |

## 9. Conventions

| choice | reason | rejected |
|---|---|---|
| `Fraction(a * b, c)` for `a × b ÷ c` | STYLE.md §4.3 writes a division between two integers as `Fraction`; `a * b` is an integer expression and is the left operand of `÷` | `a * Fraction(b, c)`, which changes the order |

## 10. Open questions for the maintainer

1. §8 B-2 is a wrong DSL answer on 22 of 2,400 `left_to_right`-bearing draws of seeds 1-400 (the six
   stages above). The tool channel drops them; the DSL channel still trains them. The repair belongs in the
   deferred-stage repair queue, which this leaf does not edit.

## 11. Not verified

- Lint: `lint_records.py --jobs 2` over multiplication.md and the nine band-2 files of lane leaf L2 printed `SUMMARY PASS (v2 rules)`, 0 violations (2026-09-27). It ran every distinct filled program of every admitted draw (L84, L85), not only the records shown here.
- Admission: `admission admit --bands 2-2 --stages <the 49 L2 stages> --seeds 1-400 --tools python --workers 2` (output `/tmp/claude-1000/b26/adm/L2`, 2026-09-27). For this file's stages (2.16, 2.16.1, 2.16.2, 2.16.3, 2.17, 2.17.1, 2.17.2, 2.17.3, 2.17.4, 2.17.5, 2.18, 2.18.1, 2.18.2, 2.18.3, 2.19): 6000 draws, 5447 admitted, degenerate_instance 60, status_beside 493. No family-side reject, no collision, no exemplar mismatch in the whole run.
- Every admitted body of the run (18,596) was also checked by a scratch structural test: the body's numbers are the question's numbers in question order, and the body and the question's expression agree under 8 random substitutions of those numbers (an equal pair on every second try for a relation). 0 failures. A mis-bound `>` for `>=` passes the value check on unequal operands; this test is what excludes it.
- Only difficulty 1.0 is measured. Another difficulty draws other operand ranges, so the predicate counts of §1 can change.
- The DSL defects of §8 are read from draws and generator code; no DSL trace was checked line by line beyond the quoted samples.
- The learnability of the no-scratch guess is not measured (multiplication.md §5 discusses it for products).
- The two `beside` lanes and the five DUPLICATE lanes have design exemplars only; no sibling generator exists yet (the SIB leaf builds them from `/tmp/claude-1000/b26/sibreq/L2.csv`).
- The wrong DSL answers of §8 B-2 still train in the DSL channel; this file does not change that.
- Review-only rules this file relies on (STYLE.md §10): the program transcribes the question (§4.3), names (§4.3), shortest faithful form (§9).
