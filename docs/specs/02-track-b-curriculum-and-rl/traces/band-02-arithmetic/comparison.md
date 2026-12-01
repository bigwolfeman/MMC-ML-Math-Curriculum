# Trace family: arithmetic.comparison_v2 (band 2)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L2). `lint_records.py --jobs 2` over this file, multiplication.md and the other L2 band-2 files: SUMMARY PASS (v2 rules), 0 violations (2026-09-27).

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `truth(m1)` for every lane (DESIGN-GUIDE N-29: the program prints the relation's bool; the `read:` lines map the DSL's 1/0 to True/False). The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L2 (bands 2-6 wave, band 2). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

## 1. Substages covered

All four substages share `ComparisonGenerator` (`generators/arithmetic/comparison_v2.py:76`). The question
states a relation between two numbers; the answer is `1` when it is true and `0` when it is false. The
relation is written in 15 ways (`<`, `\lt`, `>`, `\gt`, `<=`, `≤`, `\leq`, `>=`, `≥`, `\geq`, `=`, `==`,
`!=`, `≠`, `\neq`).

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 2.20 | 1-2 digit comparison | `comparison_2u` (`Comparison2u`, `:458`) | 1-2 digit operands |
| 2.21 | 3-4 digit comparison | `comparison_2v` (`Comparison2v`, `:467`) | 3-4 digit operands |
| 2.22 | 5-6 digit comparison | `comparison_2w` (`Comparison2w`) | 5-6 digit operands |
| 2.23 | 7-8 digit comparison | `comparison_2x` (`Comparison2x`) | 7-8 digit operands |

The module has no other band-2 substage. Every lane excludes its `≠` templates at admission (§8 B-1).
Coverage (seeds 1-400; each substage has one lane):

```coverage
module: arithmetic/comparison_v2.py
stage | lane | tool | status | note
2.20 | comparison_2digit | python | record | excluded: the `≠` templates, which answer `1` on every draw, 47/400 draws (§8 B-1)
2.21 | comparison_3_4digit | python | record | excluded: the `≠` templates, which answer `1` on every draw, 47/400 draws (§8 B-1)
2.22 | comparison_5_6digit | python | record | excluded: the `≠` templates, which answer `1` on every draw, 47/400 draws (§8 B-1)
2.23 | comparison_7_8digit | python | record | excluded: the `≠` templates, which answer `1` on every draw, 47/400 draws (§8 B-1)
```

## 2. Tool

`python` for every lane. Band 2 is in bands 0-8, where Spec 02 C-10 fixes Python (STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 2.20 --seeds 1`. The empty entry of
the `COMPARE_QUERY` bank leaves the question with a leading space and no verb (§8 B-3):

```text
===== seed 1  tokens 37  answer '0'
 $25 \gt 73$?
<|S|>
<|0|> $25 > 73$
<|1|> $= 0$
<|/S|>
<|A|>
0
<|/A|>
```

## 4. Instance and IR

```text
facts:     f0 = a, f1 = b          (int, question order)
relations: r0 := (f0 <rel> f1)     kind=relation, rel as the question writes it
query:     r0, encoded 1 (true) / 0 (false)
answer_type: int
```

Comparator type `int`. The generator (`comparison_v2.py:130-240`) picks the relation, then draws the pair
with an edge-case mix per relation: `=` draws an equal pair about 40% of the time, `≤`/`≥` about 15%, and
`≠` never (`:192`, "never equal").

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** `op: truth(m1)` for the comparison lanes: the program prints the relation itself (`print(25 > 73)` prints `False`), and the lane's `read: 1 => True`, `read: 0 => False` lines map the DSL label to it (comparator `expr`; DESIGN-GUIDE N-29). The verdict-form conditional `1 if <relation> else 0` and its five bind templates described below are retired, and §6's rejection of `print(a > b)` is reversed by N-29. Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

The body is STYLE.md §4.4's verdict form over the DSL's two labels, `1` and `0`: a conditional
expression, positive label first, the predicate never negated. One program per relation: the question's
expression changes shape with the relation, and the relation glyph selects it through a `bind:` predicate
(the question, never the answer). `\gt`, `\lt`, `≤`, `≥` and `=` are not Python operators, so an `@k` slot
cannot carry them; the five templates write the Python relation as fixed text.

Bind order matters: the two-character relations (`>=`, `≤`, `\geq`, then `<=`, `≥`, `\leq`) are tested
before `=`, and `=` before `>` and `<`, so `>=` never falls to the `>` line. The `≠` templates never reach a
bind line: admission excludes them first (§8 B-1).

**Sweep, seeds 1-400.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l2/harness.py`,
not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its
`exclude:`/`degenerate:` predicates to every draw of seeds 1-400, emitted every kept draw with
`tool_records.emit.emit` (the admission emitter), ran the body, and compared the printed value with the
guess through `tool_records.comparator`. Result: 4 record lanes, 1600 draws, 188 dropped by a predicate, 1412 emitted, run and compared, 0 mismatches, 0 fill errors. Admission (`admission admit --bands 2-2
--seeds 1-400 --tools python`) re-checks the same draws in the pyexec sandbox; its counts are in §11.

### Substage 2.20

Largest admitted record of seeds 1-400: seed 93, 44 tokens.

```lane
stage: 2.20
lane: comparison_2digit
tool: python
type: expr
read: 1 => True
read: 0 => False
exclude: search('!=|≠|\\\\neq', q)
op: truth(m1)
```

```record
stage: 2.20
lane: comparison_2digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 39
---
 $25 \gt 73$? Answer one if true, zero if false.
<|tool|>python
print(25 > 73)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.20
lane: comparison_2digit
seed: 2
source: sampler
tool: python
kind: value
tokens: 42
---
True or false: $96 < 95$? Answer one if true, zero if false.
<|tool|>python
print(96 < 95)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.20
lane: comparison_2digit
seed: 5
source: sampler
tool: python
kind: value
tokens: 39
---
Is $69 = 69$? Answer one if true, zero if false.
<|tool|>python
print(69 == 69)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 2.20
lane: comparison_2digit
seed: 7
source: sampler
tool: python
kind: value
tokens: 40
---
Evaluate $78 <= 19$? Answer one if true, zero if false.
<|tool|>python
print(78 <= 19)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.20
lane: comparison_2digit
seed: 9
source: sampler
tool: python
kind: value
tokens: 38
---
 $96 >= 33$? Answer one if true, zero if false.
<|tool|>python
print(96 >= 33)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 2.20
lane: comparison_2digit
seed: 70
source: sampler
tool: python
kind: value
tokens: 42
---
True or false: $27 < 51$? Answer one if true, zero if false.
<|tool|>python
print(27 < 51)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 2.20
lane: comparison_2digit
seed: 93
source: sampler
tool: python
kind: value
tokens: 44
---
True or false: $55 \geq 21$? Answer one if true, zero if false.
<|tool|>python
print(55 >= 21)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

### Substage 2.21

Largest admitted record of seeds 1-400: seed 133, 54 tokens.

```lane
stage: 2.21
lane: comparison_3_4digit
tool: python
type: expr
read: 1 => True
read: 0 => False
exclude: search('!=|≠|\\\\neq', q)
op: truth(m1)
```

```record
stage: 2.21
lane: comparison_3_4digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 46
---
 $220 \gt 9,117$? Answer one if true, zero if false.
<|tool|>python
print(220 > 9117)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.21
lane: comparison_3_4digit
seed: 70
source: sampler
tool: python
kind: value
tokens: 52
---
True or false: $3,234 < 6,278$? Answer one if true, zero if false.
<|tool|>python
print(3234 < 6278)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 2.21
lane: comparison_3_4digit
seed: 133
source: sampler
tool: python
kind: value
tokens: 54
---
True or false: $9,929 \geq 1,529$? Answer one if true, zero if false.
<|tool|>python
print(9929 >= 1529)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

### Substage 2.22

Largest admitted record of seeds 1-400: seed 172, 62 tokens.

```lane
stage: 2.22
lane: comparison_5_6digit
tool: python
type: expr
read: 1 => True
read: 0 => False
exclude: search('!=|≠|\\\\neq', q)
op: truth(m1)
```

```record
stage: 2.22
lane: comparison_5_6digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 55
---
 $25,455 \gt 619,501$? Answer one if true, zero if false.
<|tool|>python
print(25455 > 619501)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.22
lane: comparison_5_6digit
seed: 70
source: sampler
tool: python
kind: value
tokens: 60
---
True or false: $242,982 < 437,815$? Answer one if true, zero if false.
<|tool|>python
print(242982 < 437815)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 2.22
lane: comparison_5_6digit
seed: 172
source: sampler
tool: python
kind: value
tokens: 62
---
True or false: $876,668 \leq 876,667$? Answer one if true, zero if false.
<|tool|>python
print(876668 <= 876667)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

### Substage 2.23

Largest admitted record of seeds 1-400: seed 172, 72 tokens.

```lane
stage: 2.23
lane: comparison_7_8digit
tool: python
type: expr
read: 1 => True
read: 0 => False
exclude: search('!=|≠|\\\\neq', q)
op: truth(m1)
```

```record
stage: 2.23
lane: comparison_7_8digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 65
---
 $2,978,347 \gt 76,496,171$? Answer one if true, zero if false.
<|tool|>python
print(2978347 > 76496171)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 2.23
lane: comparison_7_8digit
seed: 70
source: sampler
tool: python
kind: value
tokens: 70
---
True or false: $28,301,756 < 53,240,446$? Answer one if true, zero if false.
<|tool|>python
print(28301756 < 53240446)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 2.23
lane: comparison_7_8digit
seed: 172
source: sampler
tool: python
kind: value
tokens: 72
---
True or false: $16,562,390 \leq 16,562,389$? Answer one if true, zero if false.
<|tool|>python
print(16562390 <= 16562389)
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `truth`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| choice | fixed by | status |
|---|---|---|
| relation | the question's glyph | fixed by the question |
| operand order | the question's order | fixed by the question |
| output | STYLE.md §4.4 verdict form, `1 if <relation> else 0` | fixed by rule |

No hidden choice on the kept draws. Rejected: `print(int(a > b))` (2 tokens shorter, but `int()` turns a
truth value into the DSL's encoding, which is output formatting under STYLE.md §4.4, and the verdict row of
§4.4 fixes the conditional form); `print(a > b)` (prints `True`, which the `int` comparator cannot read and
which is not the DSL's label).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies (45 Python phrases, position on
`seed % 2`). Every lane of this file has one program shape per question
expression, so no phrase can select another program.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each row is a requirement on a corrected sibling stage; `blocks?` says whether it keeps a lane from `record`.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Every relation is drawn with both verdicts. The `≠` templates answer `1` on every draw, because the generator never draws an equal pair for `≠` (`comparison_v2.py:192`); the relation glyph states the verdict. Admission drops those templates now (`exclude:`); the sibling draws equal pairs under `≠` as it does under `=`. | `≠`/`!=`/`\neq`: 47/47 draws answer `1` in each of 2.20-2.23; 2.20 seeds 19 `$60 \neq 61$`, 20 `$96 ≠ 91$`, 24 `$34 != 31$` | no (excluded) |
| B-2 | Strictness is taught for both strict relations. In 2.20-2.23 `<` draws no equal pair and `>` draws one (2.20 seed 314 `$90 \gt 90$`) in about 149 strict draws per stage, while `≤` and `≥` draw 18-19 equal pairs in about 131. | 2.20-2.23 seeds 1-400, per-relation counts from the harness of §5 | no |
| B-3 | Every query has a verb. The empty `COMPARE_QUERY` entry (`language/banks/queries.py:264`) gives a question that starts with a space and states only the expression; `True or false:` asks for a word and gets `0`/`1`. | 2.20 seed 1 ` $25 \gt 73$?`; seed 2 `True or false: $96 < 95$?` answers `0` | no |

## 9. Conventions

| choice | reason | rejected |
|---|---|---|
| the verdict literals are the ints `1` and `0`, not the strings `'1'` and `'0'` | the DSL answer is a number; the `int` comparator reads both sides; 2 tokens shorter per record | strings: §4.4 says "label strings", but a string would make the output a label that the value type cannot compare |

## 10. Open questions for the maintainer

1. The DSL encodes truth as `1`/`0`, and no question states the encoding (§8 B-3). The tool channel inherits
   it by STYLE.md §3 (R3). A sibling could answer `true`/`false`; that is a DSL-notation choice, not a tool
   choice, so it is listed here and not decided.

## 11. Not verified

- Lint: `lint_records.py --jobs 2` over multiplication.md and the nine band-2 files of lane leaf L2 printed `SUMMARY PASS (v2 rules)`, 0 violations (2026-09-27). It ran every distinct filled program of every admitted draw (L84, L85), not only the records shown here.
- Admission: `admission admit --bands 2-2 --stages <the 49 L2 stages> --seeds 1-400 --tools python --workers 2` (output `/tmp/claude-1000/b26/adm/L2`, 2026-09-27). For this file's stages (2.20, 2.21, 2.22, 2.23): 1600 draws, 1412 admitted, template_excluded 188. No family-side reject, no collision, no exemplar mismatch in the whole run.
- Every admitted body of the run (18,596) was also checked by a scratch structural test: the body's numbers are the question's numbers in question order, and the body and the question's expression agree under 8 random substitutions of those numbers (an equal pair on every second try for a relation). 0 failures. A mis-bound `>` for `>=` passes the value check on unequal operands; this test is what excludes it.
- Only difficulty 1.0 is measured. Another difficulty draws other operand ranges, so the predicate counts of §1 can change.
- The DSL defects of §8 are read from draws and generator code; no DSL trace was checked line by line beyond the quoted samples.
- The learnability of the no-scratch guess is not measured (multiplication.md §5 discusses it for products).
- The leading space and double space that the empty `COMPARE_QUERY` entry puts into a quarter of the questions (§8 B-3) are kept: they are the live question bytes (L12).
- Review-only rules this file relies on (STYLE.md §10): the program transcribes the question (§4.3), names (§4.3), shortest faithful form (§9).
