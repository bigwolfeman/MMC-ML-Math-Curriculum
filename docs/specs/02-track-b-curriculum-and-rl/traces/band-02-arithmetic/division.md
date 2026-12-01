# Trace family: arithmetic.division_v2 (band 2)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L2). `lint_records.py --jobs 2` over this file, multiplication.md and the other L2 band-2 files: SUMMARY PASS (v2 rules), 0 violations (2026-09-27).

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for every lane. The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

One-step cap (W-GRP, Spec 03, 2026-10-05; STYLE §0 maintainer ruling W1): a tool record's weighted response must be predictable in one step, so a `degenerate:` line drops the draws whose operands are too large (one operation: an addend over 4 digits, or a product, quotient or remainder past 2-by-2 or 1-by-4 digits; several operations: an operand over 2 digits). A lane with every draw over the cap is `none`. The coverage rows give the counts; the DSL pass still teaches these instances step by step. Sampler records were re-seeded inside the cap.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L2 (bands 2-6 wave, band 2). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

## 1. Substages covered

All six substages share `DivisionGenerator` (`generators/arithmetic/division_v2.py:39`), a
`BinaryOpGenerator` subclass that draws exact quotients only. The question writes the operator three ways
(`÷`, `/`, `\div`). The tool record is `print(Fraction(a, b))` in every lane: STYLE.md §4.3 writes a
division between two integers as `Fraction(a, b)`, never `a / b` (a float) and never `a // b` (a different
operation that agrees only on exact draws).

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 2.4 | 1-2 digit division | `division_substage_2d` (`Division2dV2`, `:336`) | 1-2 digit divisor, dividend up to 3 digits; 8 distinct answers in seeds 1-400 |
| 2.11 | 3-digit division | `division_3digit_2k` (`Division2kV2`, `:351`) | 3-digit dividend, 1-3 digit divisor |
| 2.11.1 | 3 by 1 digit | `division_3div1_2k1` (`Division2k1V2`, `:366`) | 1-digit divisor |
| 2.11.2 | 3 by 2 digit | `division_3div2_2k2` (`Division2k2V2`, `:381`) | 2-digit divisor (340/400), 1-digit review (60/400) |
| 2.11.3 | 3 by 3 digit | `division_3div3_2k3` (`Division2k3V2`, `:396`) | 3-digit divisor, with review (§8 B-2) |
| 2.13 | 4-digit division | `division_4digit_2m` (`Division2mV2`, `:411`) | 4-digit dividend, 1-4 digit divisor |

The module has no other band-2 substage. Coverage (seeds 1-400; each substage has one lane):

```coverage
module: arithmetic/division_v2.py
stage | lane | tool | status | note
2.4 | division_1_2_digit | python | record | degenerate: an operand over the band-2 one-step cap, 70/400 draws (maintainer ruling W1)
2.11 | multidigit_division_3digit | python | record | quotient 2 on 92/400 draws, guessable, not copyable (§8 B-1); COVERAGE-2 LEAK re-judged; degenerate: an operand over the band-2 one-step cap, 280/400 draws (maintainer ruling W1)
2.11.1 | division_3div1_substage | python | record |
2.11.2 | division_3div2_substage | python | record | degenerate: an operand over the band-2 one-step cap, 340/400 draws (maintainer ruling W1)
2.11.3 | division_3div3_substage | python | record | quotient 2 on 180/400 draws, guessable, not copyable (§8 B-1); 110/400 divisors under 3 digits (§8 B-2); COVERAGE-2 LEAK re-judged; degenerate: an operand over the band-2 one-step cap, 340/400 draws (maintainer ruling W1)
2.13 | multidigit_division_4digit | python | record | quotient 2 on 59/400 draws (§8 B-1); degenerate: an operand over the band-2 one-step cap, 306/400 draws (maintainer ruling W1)
```

## 2. Tool

`python` for every lane. Band 2 is in bands 0-8, where Spec 02 C-10 fixes Python (STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 2.4 --seeds 1`:

```text
===== seed 1  tokens 53  answer '6'
Work out $60 ÷ 10$?
<|S|>
<|0|> $60 ÷ 10$
<|1|> $10 × 6 = 60$
<|2|> $= 6$
<|/S|>
<|A|>
6
<|/A|>
```

## 4. Instance and IR

```text
facts:     f0 = a, f1 = b        (int, question order; b divides a)
relations: r0 := f0 ÷ f1         kind=arith
query:     r0
answer_type: int
```

Comparator type `int`. `Fraction(60, 10)` prints `6`, which reads as the integer 6; a non-exact
quotient would print `p/q`, which the `int` reader refuses, so a generator that stopped drawing exact
quotients would show up as `output_unreadable` at admission, not as a silent wrong value.

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes it in Python, each integer as its merged reading, each `÷`, `/`, `\div` between integers as an exact quotient, and a sign the question doubles folded (`a + (−b)` prints `a - b`, DESIGN-GUIDE N-38). A span with an exact quotient has two emitters, `int/Fraction` (`Fraction(a, b)`) and `sympy numbers` (`sympy.Rational(a, b)`); the draw key picks one (§8.4.3), and both print the same response. The `bind:` slots, predicates and per-shape templates the text below describes are retired; the `degenerate:`/`exclude:` lines are kept. Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

The body is `Fraction(a, b)` with the operands in question order, whatever glyph the question
shows. No lane needs a predicate: in seeds 1-400 no draw has a divisor of 1 or a dividend equal to its
divisor (the copy cases of the multiplication pilot's B-5).

**Sweep, seeds 1-400.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l2/harness.py`,
not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its
`exclude:`/`degenerate:` predicates to every draw of seeds 1-400, emitted every kept draw with
`tool_records.emit.emit` (the admission emitter), ran the body, and compared the printed value with the
guess through `tool_records.comparator`. Result: 6 record lanes, 2400 draws, 0 dropped by a predicate, 2400 emitted, run and compared, 0 mismatches, 0 fill errors. Admission (`admission admit --bands 2-2
--seeds 1-400 --tools python`) re-checks the same draws in the pyexec sandbox; its counts are in §11.

### Substage 2.4

Largest admitted record of seeds 1-400: seed 45, 45 tokens.

```lane
stage: 2.4
lane: division_1_2_digit
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.4
lane: division_1_2_digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 42
---
Work out $60 ÷ 10$?
<|tool|>python
import sympy
print(sympy.Rational(60, 10))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 2.4
lane: division_1_2_digit
seed: 45
source: sampler
tool: python
kind: value
tokens: 45
---
Compute the value of $108 ÷ 9$?
<|tool|>python
import sympy
print(sympy.Rational(108, 9))
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 2.4
lane: division_1_2_digit
seed: 2
source: sampler
tool: python
kind: value
tokens: 39
---
Evaluate $36 ÷ 6$?
<|tool|>python
from fractions import Fraction
print(Fraction(36, 6))
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 2.4
lane: division_1_2_digit
seed: 3
source: sampler
tool: python
kind: value
tokens: 41
---
What is $70 ÷ 10$?
<|tool|>python
from fractions import Fraction
print(Fraction(70, 10))
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

### Substage 2.11

Largest admitted record of seeds 1-400: seed 27, 47 tokens.

```lane
stage: 2.11
lane: multidigit_division_3digit
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.11
lane: multidigit_division_3digit
seed: 27
source: sampler
tool: python
kind: value
tokens: 47
---
What is the value of $909 ÷ 9$?
<|tool|>python
import sympy
print(sympy.Rational(909, 9))
<|/tool|>
<|A|>101<|/A|><|endoftext|>
```

```record
stage: 2.11
lane: multidigit_division_3digit
seed: 5
source: sampler
tool: python
kind: value
tokens: 42
---
What is $648 / 6$?
<|tool|>python
from fractions import Fraction
print(Fraction(648, 6))
<|/tool|>
<|A|>108<|/A|><|endoftext|>
```

```record
stage: 2.11
lane: multidigit_division_3digit
seed: 6
source: sampler
tool: python
kind: value
tokens: 43
---
Find $846 ÷ 3$?
<|tool|>python
import sympy
print(sympy.Rational(846, 3))
<|/tool|>
<|A|>282<|/A|><|endoftext|>
```

### Substage 2.11.1

Largest admitted record of seeds 1-400: seed 49, 47 tokens.

```lane
stage: 2.11.1
lane: division_3div1_substage
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 2.11.1
lane: division_3div1_substage
seed: 1
source: sampler
tool: python
kind: value
tokens: 43
---
Work out $492 \div 3$?
<|tool|>python
from fractions import Fraction
print(Fraction(492, 3))
<|/tool|>
<|A|>164<|/A|><|endoftext|>
```

```record
stage: 2.11.1
lane: division_3div1_substage
seed: 160
source: sampler
tool: python
kind: value
tokens: 45
---
Find the value of $819 \div 7$?
<|tool|>python
from fractions import Fraction
print(Fraction(819, 7))
<|/tool|>
<|A|>117<|/A|><|endoftext|>
```

```record
stage: 2.11.1
lane: division_3div1_substage
seed: 49
source: sampler
tool: python
kind: value
tokens: 47
---
What is the value of $840 \div 7$?
<|tool|>python
import sympy
print(sympy.Rational(840, 7))
<|/tool|>
<|A|>120<|/A|><|endoftext|>
```

### Substage 2.11.2

Largest admitted record of seeds 1-400: seed 125, 46 tokens.

```lane
stage: 2.11.2
lane: division_3div2_substage
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.11.2
lane: division_3div2_substage
seed: 125
source: sampler
tool: python
kind: value
tokens: 46
---
What is the value of $865 ÷ 5$?
<|tool|>python
from fractions import Fraction
print(Fraction(865, 5))
<|/tool|>
<|A|>173<|/A|><|endoftext|>
```

```record
stage: 2.11.2
lane: division_3div2_substage
seed: 2
source: sampler
tool: python
kind: value
tokens: 42
---
Evaluate $192 \div 2$?
<|tool|>python
from fractions import Fraction
print(Fraction(192, 2))
<|/tool|>
<|A|>96<|/A|><|endoftext|>
```

```record
stage: 2.11.2
lane: division_3div2_substage
seed: 15
source: sampler
tool: python
kind: value
tokens: 45
---
Compute the value of $632 / 2$?
<|tool|>python
import sympy
print(sympy.Rational(632, 2))
<|/tool|>
<|A|>316<|/A|><|endoftext|>
```

### Substage 2.11.3

Largest admitted record of seeds 1-400: seed 125, 47 tokens.

```lane
stage: 2.11.3
lane: division_3div3_substage
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.11.3
lane: division_3div3_substage
seed: 125
source: sampler
tool: python
kind: value
tokens: 47
---
What is the value of $865 ÷ 5$?
<|tool|>python
import sympy
print(sympy.Rational(865, 5))
<|/tool|>
<|A|>173<|/A|><|endoftext|>
```

```record
stage: 2.11.3
lane: division_3div3_substage
seed: 2
source: sampler
tool: python
kind: value
tokens: 42
---
Evaluate $192 \div 2$?
<|tool|>python
from fractions import Fraction
print(Fraction(192, 2))
<|/tool|>
<|A|>96<|/A|><|endoftext|>
```

```record
stage: 2.11.3
lane: division_3div3_substage
seed: 15
source: sampler
tool: python
kind: value
tokens: 44
---
Compute the value of $632 / 2$?
<|tool|>python
from fractions import Fraction
print(Fraction(632, 2))
<|/tool|>
<|A|>316<|/A|><|endoftext|>
```

```record
stage: 2.11.3
lane: division_3div3_substage
seed: 20
source: sampler
tool: python
kind: value
tokens: 40
---
Determine $364 / 4$?
<|tool|>python
from fractions import Fraction
print(Fraction(364, 4))
<|/tool|>
<|A|>91<|/A|><|endoftext|>
```

### Substage 2.13

Largest admitted record of seeds 1-400: seed 132, 51 tokens.

```lane
stage: 2.13
lane: multidigit_division_4digit
tool: python
type: int
degenerate: any(x >= 10000 for x in n) or (search('×|\\\\times|\\*|÷|\\\\div|/|mod', q) and not (max(n) < 100 or (min(n) < 10 and max(n) < 10000)))
op: evaluate(m1)
```

```record
stage: 2.13
lane: multidigit_division_4digit
seed: 132
source: sampler
tool: python
kind: value
tokens: 51
---
What is the value of $7680 \div 4$?
<|tool|>python
import sympy
print(sympy.Rational(7680, 4))
<|/tool|>
<|A|>1,920<|/A|><|endoftext|>
```

```record
stage: 2.13
lane: multidigit_division_4digit
seed: 9
source: sampler
tool: python
kind: value
tokens: 46
---
Figure out $4830 \div 7$?
<|tool|>python
import sympy
print(sympy.Rational(4830, 7))
<|/tool|>
<|A|>690<|/A|><|endoftext|>
```

```record
stage: 2.13
lane: multidigit_division_4digit
seed: 11
source: sampler
tool: python
kind: value
tokens: 47
---
Find the value of $5166 / 9$?
<|tool|>python
import sympy
print(sympy.Rational(5166, 9))
<|/tool|>
<|A|>574<|/A|><|endoftext|>
```

```record
stage: 2.13
lane: multidigit_division_4digit
seed: 12
source: sampler
tool: python
kind: value
tokens: 49
---
What is the value of $9078 / 6$?
<|tool|>python
from fractions import Fraction
print(Fraction(9078, 6))
<|/tool|>
<|A|>1,513<|/A|><|endoftext|>
```

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| choice | fixed by | status |
|---|---|---|
| operand order | the question's order | fixed by the question |
| operator | STYLE.md §4.3: `Fraction(a, b)` between two integers, for `÷`, `/` and `\div` | fixed by rule |
| import | STYLE.md §4.2: `from fractions import Fraction` | fixed by rule |

No hidden choice. Rejected: `print(a // b)` (a floor division that equals the quotient only because the
generator draws exact quotients; it states a different operation from the question's `÷`) and
`print(a / b)` (a float, L26).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies (45 Python phrases, position on
`seed % 2`). Every lane of this file has one program shape per question
expression, so no phrase can select another program.

## 8. Beside-stage requirements

Old stages are never edited (R1). Each row is a requirement on a corrected sibling stage; `blocks?` says whether it keeps a lane from `record`.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | The quotient is drawn with a flat distribution. Today quotient 2 dominates the multi-digit stages, so a constant guess scores that rate. The answer is not in the question (it is a computed value), so this is guessability, not a leak: COVERAGE-2 called 2.11 and 2.11.3 LEAK, and this file re-judges them `record`. | quotient 2 on 2.11 92/400, 2.11.3 180/400 (45%), 2.13 59/400; 2.11.3 seeds 1 `982 ÷ 491`, 3 `756 ÷ 378` | no |
| B-2 | A 3-by-3-digit stage draws 3-digit divisors only. 2.11.3 draws a 1- or 2-digit divisor on 110 of 400 draws (the generator's review mix), so the stage name and its content disagree. | 2.11.3: divisor digits 3: 290, 2: 50, 1: 60; seed 2 `192 \div 2` | no |
| B-3 | An imperative query does not end in `?` (multiplication.md §8 B-3). | 2.4 seed 1 `Work out $60 ÷ 10$?` | no |

## 9. Conventions

None beyond STYLE.md. `Fraction(a, b)` for an exact integer quotient is STYLE.md §4.3's rule applied as
written; the band-4 decimals pilot uses the same `Fraction` path for its divisions.

## 10. Open questions for the maintainer

None for this family.

## 11. Not verified

- Lint: `lint_records.py --jobs 2` over multiplication.md and the nine band-2 files of lane leaf L2 printed `SUMMARY PASS (v2 rules)`, 0 violations (2026-09-27). It ran every distinct filled program of every admitted draw (L84, L85), not only the records shown here.
- Admission: `admission admit --bands 2-2 --stages <the 49 L2 stages> --seeds 1-400 --tools python --workers 2` (output `/tmp/claude-1000/b26/adm/L2`, 2026-09-27). For this file's stages (2.4, 2.11, 2.11.1, 2.11.2, 2.11.3, 2.13): 2400 draws, 2400 admitted, no other code. No family-side reject, no collision, no exemplar mismatch in the whole run.
- Every admitted body of the run (18,596) was also checked by a scratch structural test: the body's numbers are the question's numbers in question order, and the body and the question's expression agree under 8 random substitutions of those numbers (an equal pair on every second try for a relation). 0 failures. A mis-bound `>` for `>=` passes the value check on unequal operands; this test is what excludes it.
- Only difficulty 1.0 is measured. Another difficulty draws other operand ranges, so the predicate counts of §1 can change.
- The DSL defects of §8 are read from draws and generator code; no DSL trace was checked line by line beyond the quoted samples.
- The learnability of the no-scratch guess is not measured (multiplication.md §5 discusses it for products).
- Review-only rules this file relies on (STYLE.md §10): the program transcribes the question (§4.3), names (§4.3), shortest faithful form (§9).
