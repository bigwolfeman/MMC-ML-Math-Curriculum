# Trace family: arithmetic.negative_v2 (band 2)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L2). `lint_records.py --jobs 2` over this file, multiplication.md and the other L2 band-2 files: SUMMARY PASS (v2 rules), 0 violations (2026-09-27).

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for 2.24 and 2.25; `truth(m1)` for 2.26 (DESIGN-GUIDE N-29). The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

One-step cap (W-GRP, Spec 03, 2026-10-05; STYLE §0 maintainer ruling W1): a tool record's weighted response must be predictable in one step, so a `degenerate:` line drops the draws whose operands are too large (one operation: an addend over 4 digits, or a product, quotient or remainder past 2-by-2 or 1-by-4 digits; several operations: an operand over 2 digits). A lane with every draw over the cap is `none`. The coverage rows give the counts; the DSL pass still teaches these instances step by step. Sampler records were re-seeded inside the cap.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L2 (bands 2-6 wave, band 2). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 2.24 | signed add and subtract | `negative_add_sub_2s` (`NegativeAddSub2s`, `generators/arithmetic/negative_v2.py:708`) | six patterns, negatives in parentheses: `147 + (−592)` |
| 2.25 | signed multiply and divide | `negative_mul_div_2t` (`NegativeMulDiv2t`, `:717`) | products and exact quotients: `67 × (−607)`, `1,848 \div (−56)` |
| 2.26 | signed comparison | `negative_comparison_2u` (`NegativeComparison2u`, `:726`) | the comparison lane of comparison.md with signed operands |

Each substage has one lane. 2.26 excludes its `≠` templates at admission (§8 B-1). Coverage (seeds 1-400):

```coverage
module: arithmetic/negative_v2.py
stage | lane | tool | status | note
2.24 | negative_add_sub | python | record |
2.25 | negative_mul_div | python | record | degenerate: an operand over the band-2 one-step cap, 352/400 draws (maintainer ruling W1)
2.26 | negative_comparison | python | record | excluded: the `≠` templates, which answer `1` on every draw, 47/400 draws (§8 B-1)
```

## 2. Tool

`python` for every lane. Band 2 is in bands 0-8, where Spec 02 C-10 fixes Python (STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 2.24 --seeds 1` and `2.26 --seeds 1`:

```text
===== seed 1  tokens 63  answer '−445'
Work out $147 + (−592)$?
<|S|>
<|0|> $147 + (−592)$
<|1|> $= 147 − 592$
<|2|> $= −445$
<|/S|>
<|A|>
−445
<|/A|>
```

```text
===== seed 1  tokens 51  answer '0'
 $−1,133 \gt −1,133$?
<|S|>
<|0|> $−1,133 > −1,133$
<|1|> $= 0$
<|/S|>
<|A|>
0
<|/A|>
```

## 4. Instance and IR

```text
facts:     f0 = a, f1 = b        (int with sign, question order)
relations: r0 := f0 <op> f1      op in {+, −, ×, ÷} (2.24, 2.25) or a relation (2.26)
query:     r0
answer_type: int
```

Comparator type `int`. A slot `#qN` is the signed number (`sN`, STYLE.md §8.4.3): `(−592)` fills as `-592`.

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** The 2.24 and 2.25 lane blocks below are `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes it in Python, each integer as its merged reading, each `÷`, `/`, `\div` between integers as an exact quotient, and a sign the question doubles folded (`a + (−b)` prints `a - b`, DESIGN-GUIDE N-38). A span with an exact quotient has two emitters, `int/Fraction` (`Fraction(a, b)`) and `sympy numbers` (`sympy.Rational(a, b)`); the draw key picks one (§8.4.3), and both print the same response. The `bind:` slots, predicates and per-shape templates the text below describes are retired; the `degenerate:`/`exclude:` lines are kept. Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed). 2.26 is `op: truth(m1)`: the program prints the relation itself (`print(25 > 73)` prints `False`), and the lane's `read: 1 => True`, `read: 0 => False` lines map the DSL label to it (comparator `expr`; DESIGN-GUIDE N-29). The verdict-form conditional `1 if <relation> else 0` and its five bind templates described below are retired, and §6's rejection of `print(a > b)` is reversed by N-29.

2.24 binds the operator (`@1=o1`); a unary minus belongs to its number, so `$(−647) − (−271)$`
fills to `-647 - -271`. The question's parentheses around a negative number are not operators and the
canonical printer drops them (`147 + -592`). 2.25 has two programs, selected by the question's glyph: a
product, and `Fraction(a, b)` for a quotient (STYLE.md §4.3). 2.26 is the comparison lane of comparison.md
§5 with signed operands; its bind lines are the same.

**Sweep, seeds 1-400.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l2/harness.py`,
not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its
`exclude:`/`degenerate:` predicates to every draw of seeds 1-400, emitted every kept draw with
`tool_records.emit.emit` (the admission emitter), ran the body, and compared the printed value with the
guess through `tool_records.comparator`. Result: 3 record lanes, 1200 draws, 47 dropped by a predicate, 1153 emitted, run and compared, 0 mismatches, 0 fill errors. Admission (`admission admit --bands 2-2
--seeds 1-400 --tools python`) re-checks the same draws in the pyexec sandbox; its counts are in §11.

### Substage 2.24

Largest admitted record of seeds 1-400: seed 30, 46 tokens.

```lane
stage: 2.24
lane: negative_add_sub
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.24
lane: negative_add_sub
seed: 1
source: sampler
tool: python
kind: value
tokens: 39
---
Work out $147 + (−592)$?
<|tool|>python
print(147 - 592)
<|/tool|>
<|A|>−445<|/A|><|endoftext|>
```

```record
stage: 2.24
lane: negative_add_sub
seed: 160
source: sampler
tool: python
kind: value
tokens: 43
---
Find the value of $(−135) + (−526)$?
<|tool|>python
print(-135 - 526)
<|/tool|>
<|A|>−661<|/A|><|endoftext|>
```

```record
stage: 2.24
lane: negative_add_sub
seed: 30
source: sampler
tool: python
kind: value
tokens: 46
---
What is the value of $(−562) + (−837)$?
<|tool|>python
print(-562 - 837)
<|/tool|>
<|A|>−1,399<|/A|><|endoftext|>
```

### Substage 2.25

Largest admitted record of seeds 1-400: seed 357, 42 tokens.

```lane
stage: 2.25
lane: negative_mul_div
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.25
lane: negative_mul_div
seed: 357
source: sampler
tool: python
kind: value
tokens: 42
---
What is the value of $(−44) \times (−40)$?
<|tool|>python
print(-44 * -40)
<|/tool|>
<|A|>1,760<|/A|><|endoftext|>
```

```record
stage: 2.25
lane: negative_mul_div
seed: 8
source: sampler
tool: python
kind: value
tokens: 36
---
Evaluate $(−20) * 15$?
<|tool|>python
print(-20 * 15)
<|/tool|>
<|A|>−300<|/A|><|endoftext|>
```

```record
stage: 2.25
lane: negative_mul_div
seed: 13
source: sampler
tool: python
kind: value
tokens: 37
---
Calculate $(−95) * (−28)$?
<|tool|>python
print(-95 * -28)
<|/tool|>
<|A|>2,660<|/A|><|endoftext|>
```

```record
stage: 2.25
lane: negative_mul_div
seed: 28
source: sampler
tool: python
kind: value
tokens: 37
---
Evaluate $91 × (−26)$?
<|tool|>python
print(91 * -26)
<|/tool|>
<|A|>−2,366<|/A|><|endoftext|>
```

### Substage 2.26

Largest admitted record of seeds 1-400: seed 40, 55 tokens.

```lane
stage: 2.26
lane: negative_comparison
tool: python
type: expr
read: 1 => True
read: 0 => False
exclude: search('!=|≠|\\\\neq', q)
op: truth(m1)
```

```record
stage: 2.26
lane: negative_comparison
seed: 1
source: sampler
tool: python
kind: value
tokens: 50
---
 $−1,133 \gt −1,133$? Answer one if true, zero if false.
<|tool|>python
print(-1133 > -1133)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.26
lane: negative_comparison
seed: 2
source: sampler
tool: python
kind: value
tokens: 54
---
True or false: $−6,015 \lt 2,870$? Answer one if true, zero if false.
<|tool|>python
print(-6015 < 2870)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 2.26
lane: negative_comparison
seed: 5
source: sampler
tool: python
kind: value
tokens: 35
---
Is $0 = 0$? Answer one if true, zero if false.
<|tool|>python
print(0 == 0)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 2.26
lane: negative_comparison
seed: 7
source: sampler
tool: python
kind: value
tokens: 47
---
Evaluate $891 ≤ −1,286$? Answer one if true, zero if false.
<|tool|>python
print(891 <= -1286)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.26
lane: negative_comparison
seed: 9
source: sampler
tool: python
kind: value
tokens: 49
---
 $−4,476 >= −4,476$? Answer one if true, zero if false.
<|tool|>python
print(-4476 >= -4476)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 2.26
lane: negative_comparison
seed: 70
source: sampler
tool: python
kind: value
tokens: 53
---
True or false: $−7,473 < −7,627$? Answer one if true, zero if false.
<|tool|>python
print(-7473 < -7627)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.26
lane: negative_comparison
seed: 40
source: sampler
tool: python
kind: value
tokens: 55
---
True or false: $−8,684 \geq −8,684$? Answer one if true, zero if false.
<|tool|>python
print(-8684 >= -8684)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`, `truth`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| choice | fixed by | status |
|---|---|---|
| signs | the question's unary minus, kept on the number | fixed by the question |
| operation, relation | the question's glyph | fixed by the question |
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
| B-1 | Every relation is drawn with both verdicts. As in comparison.md §8 B-1, the `≠` templates answer `1` on every draw (`negative_v2.py:626`, 'avoid equal cases'). Admission drops them (`exclude:`). | 2.26: 47/47 `≠` draws answer `1`; seeds 19 `$−8,627 \neq 2,077$`, 20 `$0 != −2,577$` | no (excluded) |
| B-2 | Every query has a verb (comparison.md §8 B-3): the empty `COMPARE_QUERY` entry gives ` $−1,133 \gt −1,133$?`. | 2.26 seed 1 | no |

## 9. Conventions

None beyond STYLE.md and comparison.md §9.

## 10. Open questions for the maintainer

None beyond comparison.md §10.

## 11. Not verified

- Lint: `lint_records.py --jobs 2` over multiplication.md and the nine band-2 files of lane leaf L2 printed `SUMMARY PASS (v2 rules)`, 0 violations (2026-09-27). It ran every distinct filled program of every admitted draw (L84, L85), not only the records shown here.
- Admission: `admission admit --bands 2-2 --stages <the 49 L2 stages> --seeds 1-400 --tools python --workers 2` (output `/tmp/claude-1000/b26/adm/L2`, 2026-09-27). For this file's stages (2.24, 2.25, 2.26): 1200 draws, 1153 admitted, template_excluded 47. No family-side reject, no collision, no exemplar mismatch in the whole run.
- Every admitted body of the run (18,596) was also checked by a scratch structural test: the body's numbers are the question's numbers in question order, and the body and the question's expression agree under 8 random substitutions of those numbers (an equal pair on every second try for a relation). 0 failures. A mis-bound `>` for `>=` passes the value check on unequal operands; this test is what excludes it.
- Only difficulty 1.0 is measured. Another difficulty draws other operand ranges, so the predicate counts of §1 can change.
- The DSL defects of §8 are read from draws and generator code; no DSL trace was checked line by line beyond the quoted samples.
- The learnability of the no-scratch guess is not measured (multiplication.md §5 discusses it for products).
- As comparison.md §11: the empty `COMPARE_QUERY` entry's leading space is kept in the 2.26 questions.
- Review-only rules this file relies on (STYLE.md §10): the program transcribes the question (§4.3), names (§4.3), shortest faithful form (§9).
