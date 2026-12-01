# Trace family: arithmetic.modulus_v2 (band 2)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L2). `lint_records.py --jobs 2` over this file, multiplication.md and the other L2 band-2 files: SUMMARY PASS (v2 rules), 0 violations (2026-09-27).

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for every lane. The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L2 (bands 2-6 wave, band 2). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 2.5 | 1-2 digit modulus | `modulus_substage_2e` (`_ModulusGenerator2e`, `generators/arithmetic/modulus_v2.py`) | the only substage of the module |

The question writes the operator two ways (`mod`, `\mod`). The tool record is `print(a % b)`. Coverage
(seeds 1-400):

```coverage
module: arithmetic/modulus_v2.py
stage | lane | tool | status | note
2.5 | modulus_1_2_digit | python | record |
```

## 2. Tool

`python` for every lane. Band 2 is in bands 0-8, where Spec 02 C-10 fixes Python (STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 2.5 --seeds 1`:

```text
===== seed 1  tokens 57  answer '0'
Work out $98 \mod 14$?
<|S|>
<|0|> $98 \bmod 14$
<|1|> $98 = 14 × 7 + 0$
<|2|> $= 0$
<|/S|>
<|A|>
0
<|/A|>
```

## 4. Instance and IR

```text
facts:     f0 = a, f1 = b        (int, a >= b > 1 in seeds 1-400)
relations: r0 := f0 mod f1       kind=arith
query:     r0
answer_type: int
```

Comparator type `int`. The answer takes 15 values in seeds 1-400; the most frequent, 0, on 51 draws
(b divides a). No draw has a < b (where the answer would copy a) or b = 1, so the lane needs no predicate.

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes it in Python, each integer as its merged reading (no comma). The span holds no exact non-integer number, so one emitter applies and the program is the one the text below describes (`print(18 + 82)`). Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

The body is `a % b`: Python's `%` on nonnegative integers is the question's `mod`.

**Sweep, seeds 1-400.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l2/harness.py`,
not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its
`exclude:`/`degenerate:` predicates to every draw of seeds 1-400, emitted every kept draw with
`tool_records.emit.emit` (the admission emitter), ran the body, and compared the printed value with the
guess through `tool_records.comparator`. Result: 1 record lanes, 400 draws, 0 dropped by a predicate, 400 emitted, run and compared, 0 mismatches, 0 fill errors. Admission (`admission admit --bands 2-2
--seeds 1-400 --tools python`) re-checks the same draws in the pyexec sandbox; its counts are in §11.

### Substage 2.5

Largest admitted record of seeds 1-400: seed 248, 36 tokens.

```lane
stage: 2.5
lane: modulus_1_2_digit
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.5
lane: modulus_1_2_digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 32
---
Work out $98 \mod 14$?
<|tool|>python
print(98 % 14)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.5
lane: modulus_1_2_digit
seed: 340
source: sampler
tool: python
kind: value
tokens: 34
---
Determine the value of $56 \mod 14$?
<|tool|>python
print(56 % 14)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.5
lane: modulus_1_2_digit
seed: 248
source: sampler
tool: python
kind: value
tokens: 36
---
What is the value of $95 \mod 12$?
<|tool|>python
print(95 % 12)
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| choice | fixed by | status |
|---|---|---|
| operand order | the question's order | fixed by the question |
| operator | `%` for `mod` and `\mod` (both operands are nonnegative, so Python's sign convention never shows) | fixed by the question |

No hidden choice.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies (45 Python phrases, position on
`seed % 2`). Every lane of this file has one program shape per question
expression, so no phrase can select another program.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each row is a requirement on a corrected sibling stage; `blocks?` says whether it keeps a lane from `record`.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | An imperative query does not end in `?` (multiplication.md §8 B-3). | 2.5 seed 1 `Work out $98 \mod 14$?` | no |

## 9. Conventions

`%` stands for `mod` only while both operands are nonnegative. A later family with a negative dividend
must check the DSL's residue convention against Python's before it writes `%`.

## 10. Open questions for the maintainer

None for this family.

## 11. Not verified

- Lint: `lint_records.py --jobs 2` over multiplication.md and the nine band-2 files of lane leaf L2 printed `SUMMARY PASS (v2 rules)`, 0 violations (2026-09-27). It ran every distinct filled program of every admitted draw (L84, L85), not only the records shown here.
- Admission: `admission admit --bands 2-2 --stages <the 49 L2 stages> --seeds 1-400 --tools python --workers 2` (output `/tmp/claude-1000/b26/adm/L2`, 2026-09-27). For this file's stages (2.5): 400 draws, 400 admitted, no other code. No family-side reject, no collision, no exemplar mismatch in the whole run.
- Every admitted body of the run (18,596) was also checked by a scratch structural test: the body's numbers are the question's numbers in question order, and the body and the question's expression agree under 8 random substitutions of those numbers (an equal pair on every second try for a relation). 0 failures. A mis-bound `>` for `>=` passes the value check on unequal operands; this test is what excludes it.
- Only difficulty 1.0 is measured. Another difficulty draws other operand ranges, so the predicate counts of §1 can change.
- The DSL defects of §8 are read from draws and generator code; no DSL trace was checked line by line beyond the quoted samples.
- The learnability of the no-scratch guess is not measured (multiplication.md §5 discusses it for products).
- Review-only rules this file relies on (STYLE.md §10): the program transcribes the question (§4.3), names (§4.3), shortest faithful form (§9).
