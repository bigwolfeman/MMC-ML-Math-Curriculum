# Trace family: arithmetic.mixed_v2 (band 2)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L2); 2.14's second generator added at v2.3 (2026-09-28, lane leaf W2A). Lint: §11.

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for every lane. The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

One-step cap (W-GRP, Spec 03, 2026-10-05; STYLE §0 maintainer ruling W1): a tool record's weighted response must be predictable in one step, so a `degenerate:` line drops the draws whose operands are too large (one operation: an addend over 4 digits, or a product, quotient or remainder past 2-by-2 or 1-by-4 digits; several operations: an operand over 2 digits). A lane with every draw over the cap is `none`. The coverage rows give the counts; the DSL pass still teaches these instances step by step. Sampler records were re-seeded inside the cap.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L2 (bands 2-6 wave, band 2). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

## 1. Substages covered

Both substages share `MixedOpsGenerator` (`generators/arithmetic/mixed_v2.py:46`), which draws one operation
per instance and writes it in the question. The operands carry thousands separators (`9,425 + 1,133`).

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 2.14 | mixed add and subtract | `mixed_add_sub_3digit_2n` (`MixedAddSub2n`, `:357`) | `+` and `-` only |
| 2.15 | mixed all operations | `mixed_all_ops_4digit` (`MixedAllOps4Digit`, `:385`) | `+`, `-`, `×`, `÷`, each in several glyphs |

2.14 has a second registered generator, `mixed_all_ops_3digit` (`:371`, `MixedAllOps3Digit`). Training
assigns each sample a generator by `rng.choice(GeneratorRegistry.for_stage(stage))`
(`datasets/shard_manager.py`), and the tool path, the linter and admission draw every generator (STYLE.md §6.5),
so 2.14 has two lanes: `mixed_add_sub_3digit` (generator 0, `+` and `-`, 4-digit operands) and
`mixed_all_ops_3digit` (generator 1, all four operations in several glyphs, 3-digit operands and exact
quotients). The two lanes share question templates (`What is $# + #$?`), so they share one lane block (L53).
The mismatch between the stage's name and generator 1's operations is §8 B-1. Coverage (seeds 1-400):

```coverage
module: arithmetic/mixed_v2.py
stage | lane | tool | status | note
2.14 | mixed_add_sub_3digit | python | record | one block with mixed_all_ops_3digit, a shared question template; 4-digit operands (§8 B-2)
2.14 | mixed_all_ops_3digit | python | record | generator 1; all four operations under a stage named add and subtract (§8 B-1); degenerate: an operand over the band-2 one-step cap, 85/400 draws (maintainer ruling W1)
2.15 | mixed_all_ops_4digit | python | record | degenerate: an operand over the band-2 one-step cap, 93/400 draws (maintainer ruling W1)
```

## 2. Tool

`python` for every lane. Band 2 is in bands 0-8, where Spec 02 C-10 fixes Python (STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 2.15 --seeds 1`:

```text
===== seed 1  tokens 66  answer '3,146'
Work out $5,179 - 2,033$?
<|S|>
<|0|> $5,179 − 2,033$
<|1|> B:0000
<|2|> $= 3,146$
<|/S|>
<|A|>
3,146
<|/A|>
```

## 4. Instance and IR

```text
facts:     f0 = a, f1 = b        (int, question order)
relations: r0 := f0 <op> f1      kind=arith, op in {+, −, ×, ÷} as the question writes it
query:     r0
answer_type: int
```

Comparator type `int`. `#q1` is the merged reading of `9,425` (9425), so the literal carries no comma
(STYLE.md §4.3; a comma would make a tuple in Python).

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes it in Python, each integer as its merged reading, each `÷`, `/`, `\div` between integers as an exact quotient, and a sign the question doubles folded (`a + (−b)` prints `a - b`, DESIGN-GUIDE N-38). A span with an exact quotient has two emitters, `int/Fraction` (`Fraction(a, b)`) and `sympy numbers` (`sympy.Rational(a, b)`); the draw key picks one (§8.4.3), and both print the same response. The `bind:` slots, predicates and per-shape templates the text below describes are retired; the `degenerate:`/`exclude:` lines are kept. Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

The operator is a bind slot, `@1=o1`: the question's `+`, `-`, `×`, `*`, `\times` map to `+`,
`-`, `*` by the STYLE.md §4.3 glyph table. A division (`÷`, `/`, `\div`) is the second program, `Fraction(a,
b)`, selected by a `bind:` predicate on the question's glyph: the question's expression changes shape, so a
second template is allowed (STYLE.md §4.4).

**Sweep, seeds 1-400.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l2/harness.py`,
not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its
`exclude:`/`degenerate:` predicates to every draw of seeds 1-400, emitted every kept draw with
`tool_records.emit.emit` (the admission emitter), ran the body, and compared the printed value with the
guess through `tool_records.comparator`. Result: 2 record lanes, 800 draws, 0 dropped by a predicate, 800 emitted, run and compared, 0 mismatches, 0 fill errors. Admission (`admission admit --bands 2-2
--seeds 1-400 --tools python`) re-checks the same draws in the pyexec sandbox; its counts are in §11.

### Substage 2.14

One block for both lanes (a shared question template, L53). It is the 2.15 block: the operator is `@1=o1`, and
a division is `Fraction(a, b)`, selected by the question's glyph. Generator 0 draws no division, so its draws
all take the first program. Records: generator 0 seeds 1, 160; generator 1 seeds 1, 9 (the first division)
and 340 (its largest, 57 tokens, tied with generator 0's seed 160). Admitted draws of seeds 1-400: 800 (400 per
lane); dropped by a predicate: 0. Op lane (W-23): the largest record is generator 1's seed 41 (a division the `sympy numbers` emitter writes); seed 27 is a division the `int/Fraction` emitter writes.

Largest admitted record of seeds 1-400: seed 49, 49 tokens.

```lane
stage: 2.14
lane: mixed_add_sub_3digit mixed_all_ops_3digit
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.14
lane: mixed_add_sub_3digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 46
---
Work out $9,425 + 1,133$?
<|tool|>python
print(9425 + 1133)
<|/tool|>
<|A|>10,558<|/A|><|endoftext|>
```

```record
stage: 2.14
lane: mixed_add_sub_3digit
seed: 160
source: sampler
tool: python
kind: value
tokens: 48
---
Find the value of $8,362 + 5,722$?
<|tool|>python
print(8362 + 5722)
<|/tool|>
<|A|>14,084<|/A|><|endoftext|>
```

```record
stage: 2.14
lane: mixed_all_ops_3digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 37
---
Work out $967 - 682$?
<|tool|>python
print(967 - 682)
<|/tool|>
<|A|>285<|/A|><|endoftext|>
```

```record
stage: 2.14
lane: mixed_add_sub_3digit
seed: 49
source: sampler
tool: python
kind: value
tokens: 49
---
What is the value of $5,741 + 6,870$?
<|tool|>python
print(5741 + 6870)
<|/tool|>
<|A|>12,611<|/A|><|endoftext|>
```

```record
stage: 2.14
lane: mixed_all_ops_3digit
seed: 2
source: sampler
tool: python
kind: value
tokens: 37
---
Evaluate $193 + 186$?
<|tool|>python
print(193 + 186)
<|/tool|>
<|A|>379<|/A|><|endoftext|>
```

```record
stage: 2.14
lane: mixed_all_ops_3digit
seed: 3
source: sampler
tool: python
kind: value
tokens: 36
---
What is $706 - 657$?
<|tool|>python
print(706 - 657)
<|/tool|>
<|A|>49<|/A|><|endoftext|>
```

```record
stage: 2.14
lane: mixed_all_ops_3digit
seed: 4
source: sampler
tool: python
kind: value
tokens: 40
---
What is the value of $410 - 205$?
<|tool|>python
print(410 - 205)
<|/tool|>
<|A|>205<|/A|><|endoftext|>
```

```record
stage: 2.14
lane: mixed_all_ops_3digit
seed: 5
source: sampler
tool: python
kind: value
tokens: 35
---
What is $859 * 7$?
<|tool|>python
print(859 * 7)
<|/tool|>
<|A|>6,013<|/A|><|endoftext|>
```

### Substage 2.15

Largest admitted record of seeds 1-400: seed 49, 49 tokens.

```lane
stage: 2.15
lane: mixed_all_ops_4digit
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.15
lane: mixed_all_ops_4digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 45
---
Work out $5,179 - 2,033$?
<|tool|>python
print(5179 - 2033)
<|/tool|>
<|A|>3,146<|/A|><|endoftext|>
```

```record
stage: 2.15
lane: mixed_all_ops_4digit
seed: 49
source: sampler
tool: python
kind: value
tokens: 49
---
What is the value of $6,641 + 7,770$?
<|tool|>python
print(6641 + 7770)
<|/tool|>
<|A|>14,411<|/A|><|endoftext|>
```

```record
stage: 2.15
lane: mixed_all_ops_4digit
seed: 2
source: sampler
tool: python
kind: value
tokens: 45
---
Evaluate $2,500 + 2,390$?
<|tool|>python
print(2500 + 2390)
<|/tool|>
<|A|>4,890<|/A|><|endoftext|>
```

```record
stage: 2.15
lane: mixed_all_ops_4digit
seed: 3
source: sampler
tool: python
kind: value
tokens: 45
---
What is $9,916 - 3,136$?
<|tool|>python
print(9916 - 3136)
<|/tool|>
<|A|>6,780<|/A|><|endoftext|>
```

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| choice | fixed by | status |
|---|---|---|
| operation | the question's operator glyph | fixed by the question |
| program for a division | STYLE.md §4.3 `Fraction(a, b)`, chosen by the question's glyph (`bind:` predicate, never the answer) | fixed by the question |
| literals | the merged reading of each comma group | fixed by rule |

No hidden choice.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies (45 Python phrases, position on
`seed % 2`). Every lane of this file has one program shape per question
expression, so no phrase can select another program.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each row is a requirement on a corrected sibling stage; `blocks?` says whether it keeps a lane from `record`.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | One operation set and one operand size per stage id. 2.14 is "mixed add and subtract" and registers two generators; training draws both (STYLE.md §6.5). `mixed_add_sub_3digit_2n` draws `+` and `-` with 4-digit operands, `mixed_all_ops_3digit` all four operations with 3-digit operands and exact quotients, so about a quarter of 2.14's samples (half of generator 1's draws) multiply or divide. (Until 2026-09-27 this row said the second generator was never drawn; that was the tool path's single-generator bug, not training's behaviour.) | `mixed_v2.py:357`, `:371`; generator 1 over seeds 1-1200: 298 multiplications (`×`, `*`, `\times`) and 303 divisions (`÷`, `/`, `\div`) of 1,200 draws (seed 5 `$859 * 7$`, seed 9 `$4,560 ÷ 80$`) | no |
| B-2 | The stage name matches the operand size. 2.14 is named 3-digit and draws 4-digit operands on 399 of 400 draws; 2.15's divisions draw 5- and 6-digit dividends. | 2.14 seed 1 `9,425 + 1,133`; 2.15 seed 9 `246,568 ÷ 629` | no |
| B-3 | An imperative query does not end in `?` (multiplication.md §8 B-3). | 2.15 seed 1 `Work out $5,179 - 2,033$?` | no |

## 9. Conventions

None beyond STYLE.md.

## 10. Open questions for the maintainer

None for this family.

## 11. Not verified

- Lint: `lint_records.py --jobs 2` over multiplication.md and the nine band-2 files of lane leaf L2 printed `SUMMARY PASS (v2 rules)`, 0 violations (2026-09-27). It ran every distinct filled program of every admitted draw (L84, L85), not only the records shown here.
- Admission: `admission admit --bands 2-2 --stages <the 49 L2 stages> --seeds 1-400 --tools python --workers 2` (output `/tmp/claude-1000/b26/adm/L2`, 2026-09-27). For this file's stages (2.14, 2.15): 800 draws, 800 admitted, no other code. No family-side reject, no collision, no exemplar mismatch in the whole run. That run drew generator 0 only; 2.14's generator 1 is admitted in the W2A runs (`/tmp/claude-1000/b26/adm/W2A`, seeds 1-400, and `W2A_heldout`, seeds 401-1200; counts in `/tmp/claude-1000/b26/gates/W2A.md`).
- Generator 1's lane was also checked by a scratch harness (W2A, not committed) on every draw of seeds 1-1200: 1,200 draws filled with `emit.emit`, run and compared by value, 0 mismatches.
- Every admitted body of the run (18,596) was also checked by a scratch structural test: the body's numbers are the question's numbers in question order, and the body and the question's expression agree under 8 random substitutions of those numbers (an equal pair on every second try for a relation). 0 failures. A mis-bound `>` for `>=` passes the value check on unequal operands; this test is what excludes it.
- Only difficulty 1.0 is measured. Another difficulty draws other operand ranges, so the predicate counts of §1 can change.
- The DSL defects of §8 are read from draws and generator code; no DSL trace was checked line by line beyond the quoted samples.
- The learnability of the no-scratch guess is not measured (multiplication.md §5 discusses it for products).
- Review-only rules this file relies on (STYLE.md §10): the program transcribes the question (§4.3), names (§4.3), shortest faithful form (§9).
