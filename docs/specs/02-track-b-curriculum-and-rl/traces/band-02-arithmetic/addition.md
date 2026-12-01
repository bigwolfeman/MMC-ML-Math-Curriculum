# Trace family: arithmetic.addition_v2 (band 2)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L2). `lint_records.py --jobs 2` over this file, multiplication.md and the other L2 band-2 files: SUMMARY PASS (v2 rules), 0 violations (2026-09-27).

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for every lane. The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L2 (bands 2-6 wave, band 2). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

## 1. Substages covered

All three substages share `AdditionGenerator` (`generators/arithmetic/addition_v2.py:43`), a
`BinaryOpGenerator` subclass, and one question template, `{COMPUTE_QUERY} $a + b$?`. They differ only in
operand digit counts. The tool record is `print(a + b)` in every lane.

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 2.1 | 1-2 digit addition | `addition_substage_2a` (`Addition2aV2`, `:153`) | operands of 1-2 digits |
| 2.6 | 3-digit addition | `addition_3digit_2f` (`Addition2fV2`, `:165`) | a 3-digit operand with a 1-3 digit partner, both orders |
| 2.8 | 4-digit addition | `addition_4digit_2h` (`Addition2hV2`, `:177`) | a 4-digit operand with a 1-4 digit partner, both orders |

The module has no other band-2 substage. Coverage (every lane over seeds 1-400; each substage has one lane):

```coverage
module: arithmetic/addition_v2.py
stage | lane | tool | status | note
2.1 | addition_1_2_digit | python | record |
2.6 | addition_3digit | python | record |
2.8 | addition_4digit | python | record |
```

## 2. Tool

`python` for every lane. Band 2 is in bands 0-8, where Spec 02 C-10 fixes Python (STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 2.1 --seeds 1`
(the count excludes EOS):

```text
===== seed 1  tokens 49  answer '100'
Work out $18 + 82$?
<|S|>
<|0|> $18 + 82$
<|1|> C:110
<|2|> $= 100$
<|/S|>
<|A|>
100
<|/A|>
```

## 4. Instance and IR

```text
facts:     f0 = a        (int, the left operand as the question writes it)
           f1 = b        (int, the right operand)
relations: r0 := f0 + f1          kind=arith
query:     r0
answer_type: int
```

Comparator type `int`. The values live in `BinaryOpGenerator.generate` (`generators/arithmetic/binary_op.py`),
the base the multiplication pilot documents (multiplication.md §4); the migration note there covers this
module too.

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes it in Python, each integer as its merged reading (no comma). The span holds no exact non-integer number, so one emitter applies and the program is the one the text below describes (`print(18 + 82)`). Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

The body is the question's expression with the operands in question order. The question writes
the operands without thousands separators (`2033 + 361`), so the literals are the question digits. The guess
is the DSL answer, commas kept (`2,394`); the comparator folds them.

**Sweep, seeds 1-400.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l2/harness.py`,
not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its
`exclude:`/`degenerate:` predicates to every draw of seeds 1-400, emitted every kept draw with
`tool_records.emit.emit` (the admission emitter), ran the body, and compared the printed value with the
guess through `tool_records.comparator`. Result: 3 record lanes, 1200 draws, 0 dropped by a predicate, 1200 emitted, run and compared, 0 mismatches, 0 fill errors. Admission (`admission admit --bands 2-2
--seeds 1-400 --tools python`) re-checks the same draws in the pyexec sandbox; its counts are in §11.

### Substage 2.1

Largest admitted record of seeds 1-400: seed 49, 36 tokens.

```lane
stage: 2.1
lane: addition_1_2_digit
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.1
lane: addition_1_2_digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 33
---
Work out $18 + 82$?
<|tool|>python
print(18 + 82)
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 2.1
lane: addition_1_2_digit
seed: 160
source: sampler
tool: python
kind: value
tokens: 35
---
Find the value of $74 + 53$?
<|tool|>python
print(74 + 53)
<|/tool|>
<|A|>127<|/A|><|endoftext|>
```

```record
stage: 2.1
lane: addition_1_2_digit
seed: 49
source: sampler
tool: python
kind: value
tokens: 36
---
What is the value of $54 + 62$?
<|tool|>python
print(54 + 62)
<|/tool|>
<|A|>116<|/A|><|endoftext|>
```

### Substage 2.6

Largest admitted record of seeds 1-400: seed 82, 42 tokens.

```lane
stage: 2.6
lane: addition_3digit
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.6
lane: addition_3digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 39
---
Work out $967 + 682$?
<|tool|>python
print(967 + 682)
<|/tool|>
<|A|>1,649<|/A|><|endoftext|>
```

```record
stage: 2.6
lane: addition_3digit
seed: 160
source: sampler
tool: python
kind: value
tokens: 41
---
Find the value of $616 + 451$?
<|tool|>python
print(616 + 451)
<|/tool|>
<|A|>1,067<|/A|><|endoftext|>
```

```record
stage: 2.6
lane: addition_3digit
seed: 82
source: sampler
tool: python
kind: value
tokens: 42
---
What is the value of $601 + 887$?
<|tool|>python
print(601 + 887)
<|/tool|>
<|A|>1,488<|/A|><|endoftext|>
```

### Substage 2.8

Largest admitted record of seeds 1-400: seed 49, 47 tokens.

```lane
stage: 2.8
lane: addition_4digit
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.8
lane: addition_4digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 41
---
Work out $2033 + 361$?
<|tool|>python
print(2033 + 361)
<|/tool|>
<|A|>2,394<|/A|><|endoftext|>
```

```record
stage: 2.8
lane: addition_4digit
seed: 160
source: sampler
tool: python
kind: value
tokens: 46
---
Find the value of $6622 + 9262$?
<|tool|>python
print(6622 + 9262)
<|/tool|>
<|A|>15,884<|/A|><|endoftext|>
```

```record
stage: 2.8
lane: addition_4digit
seed: 49
source: sampler
tool: python
kind: value
tokens: 47
---
What is the value of $7770 + 6641$?
<|tool|>python
print(7770 + 6641)
<|/tool|>
<|A|>14,411<|/A|><|endoftext|>
```

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| choice | fixed by | status |
|---|---|---|
| operand order | the question's order | fixed by the question |
| operand literals | the question's digit strings | fixed by the question |
| spacing, parentheses | STYLE.md §4.1 canonical printer | fixed by rule |
| names | STYLE.md §4.3: each operand is used once, so nothing is bound | fixed by rule |
| output | STYLE.md §4.4: `print` of the `int` | fixed by rule |

No hidden choice: the generator's two random choices (operand order and the query phrase) both show in the question.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies (45 Python phrases, position on
`seed % 2`). Every lane of this file has one program shape per question
expression, so no phrase can select another program.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each row is a requirement on a corrected sibling stage; `blocks?` says whether it keeps a lane from `record`.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | An imperative query does not end in `?`: the template appends `$?` after `Work out`, `Calculate`, `Find`. Same class as multiplication.md §8 B-3. | 2.1 seed 1 `Work out $18 + 82$?` | no |

## 9. Conventions

None beyond STYLE.md. No `wording:` number: every question number is an operand and reaches the program.

## 10. Open questions for the maintainer

None for this family.

## 11. Not verified

- Lint: `lint_records.py --jobs 2` over multiplication.md and the nine band-2 files of lane leaf L2 printed `SUMMARY PASS (v2 rules)`, 0 violations (2026-09-27). It ran every distinct filled program of every admitted draw (L84, L85), not only the records shown here.
- Admission: `admission admit --bands 2-2 --stages <the 49 L2 stages> --seeds 1-400 --tools python --workers 2` (output `/tmp/claude-1000/b26/adm/L2`, 2026-09-27). For this file's stages (2.1, 2.6, 2.8): 1200 draws, 1200 admitted, no other code. No family-side reject, no collision, no exemplar mismatch in the whole run.
- Every admitted body of the run (18,596) was also checked by a scratch structural test: the body's numbers are the question's numbers in question order, and the body and the question's expression agree under 8 random substitutions of those numbers (an equal pair on every second try for a relation). 0 failures. A mis-bound `>` for `>=` passes the value check on unequal operands; this test is what excludes it.
- Only difficulty 1.0 is measured. Another difficulty draws other operand ranges, so the predicate counts of §1 can change.
- The DSL defects of §8 are read from draws and generator code; no DSL trace was checked line by line beyond the quoted samples.
- The learnability of the no-scratch guess is not measured (multiplication.md §5 discusses it for products).
- Review-only rules this file relies on (STYLE.md §10): the program transcribes the question (§4.3), names (§4.3), shortest faithful form (§9).
