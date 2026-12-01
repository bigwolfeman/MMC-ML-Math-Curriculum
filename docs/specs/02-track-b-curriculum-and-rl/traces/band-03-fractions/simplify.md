# Trace family: fractions.simplify_v2

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L34). `lint_records.py` on this file with the band-3 pilot file: see §11 for the run and its result.

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for every lane. The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L34 (bands 2-6 first wave). Date: 2026-09-27. SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record and program in this file is
checked by `./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

The three substages reduce one fraction to lowest terms. The program is the
`Fraction` constructor on the question's numerator and denominator: `Fraction`
reduces by definition, so the program states the question and performs no step
of the hand algorithm (no Euclid, no gcd division). The model learns the reduced
value in the guess.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 3.1.1 | 2-digit simplification | `fraction_simplification_2digit` (`simplify_v2.py:562`) | numerator and denominator up to 2 digits (3 in a few draws) |
| 3.1.2 | 3-digit simplification | `fraction_simplification_3digit` (`simplify_v2.py:571`) | up to 3 digits |
| 3.1.3 | 4-digit simplification | `fraction_simplification_4digit` (`simplify_v2.py:580`) | up to 4 digits (5 in a few denominators) |

`dump_lanes.py --list-module fractions/simplify_v2.py` lists exactly 3.1.1,
3.1.2, 3.1.3. Stage 3.1 is a parent id with no generator; its data lives in
these three substages. Each substage has one lane.

```coverage
module: fractions/simplify_v2.py
stage | lane | tool | status | note
3.1.1 | fraction_simplification_2digit | python | record |
3.1.2 | fraction_simplification_3digit | python | record |
3.1.3 | fraction_simplification_4digit | python | record |
```

## 2. Tool

`python` for every lane: band 3 is in bands 0-8 (STYLE.md §6.1). The answer is
an exact rational, which `fractions.Fraction` computes exactly.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2`
(difficulty 1.0). The token counts are the sampler's and exclude the EOS id.

### 3.1.1

```text
===== seed 1  tokens 126  answer '9/46'
Express more simply $18/92$?
<|S|>
<|0|> 92 = 5 × 18 + 2
<|1|> 18 = 9 × 2 + 0
<|2|> $\gcd(18, 92) = 2$
<|3|> 18 ÷ 2 = 9
<|4|> 92 ÷ 2 = 46
<|5|> 18/92 = 9/46
<|6|> $\gcd(9, 46) = 1$
<|/S|>
<|A|>
9/46
<|/A|>

===== seed 2  tokens 116  answer '2/5'
Reduce to simplest form $8/20$?
<|S|>
<|0|> 20 = 2 × 8 + 4
<|1|> 8 = 2 × 4 + 0
<|2|> $\gcd(8, 20) = 4$
<|3|> 8 ÷ 4 = 2
<|4|> 20 ÷ 4 = 5
<|5|> 8/20 = 2/5
<|6|> $\gcd(2, 5) = 1$
<|/S|>
<|A|>
2/5
<|/A|>
```

### 3.1.2

```text
===== seed 1  tokens 177  answer '69/361'
Express more simply $138/722$?
<|S|>
<|0|> 722 = 5 × 138 + 32
<|1|> 138 = 4 × 32 + 10
<|2|> 32 = 3 × 10 + 2
<|3|> 10 = 5 × 2 + 0
<|4|> $\gcd(138, 722) = 2$
<|5|> 138 ÷ 2 = 69
<|6|> 722 ÷ 2 = 361
<|7|> 138/722 = 69/361
<|8|> $\gcd(69, 361) = 1$
<|/S|>
<|A|>
69/361
<|/A|>

===== seed 2  tokens 153  answer '490/491'
Reduce to simplest form $\frac{980}{982}$?
<|S|>
<|0|> 982 = 1 × 980 + 2
<|1|> 980 = 490 × 2 + 0
<|2|> $\gcd(980, 982) = 2$
<|3|> 980 ÷ 2 = 490
<|4|> 982 ÷ 2 = 491
<|5|> 980/982 = 490/491
<|6|> $\gcd(490, 491) = 1$
<|/S|>
<|A|>
490/491
<|/A|>
```

### 3.1.3

```text
===== seed 1  tokens 274  answer '1101/3433'
Express more simply $\frac{4404}{13732}$?
<|S|>
<|0|> 13732 = 3 × 4404 + 520
<|1|> 4404 = 8 × 520 + 244
<|2|> 520 = 2 × 244 + 32
<|3|> 244 = 7 × 32 + 20
<|4|> 32 = 1 × 20 + 12
<|5|> 20 = 1 × 12 + 8
<|6|> 12 = 1 × 8 + 4
<|7|> 8 = 2 × 4 + 0
<|8|> $\gcd(4404, 13732) = 4$
<|9|> 4404 ÷ 4 = 1101
<|0|> 13732 ÷ 4 = 3433
<|1|> 4404/13732 = 1101/3433
<|2|> $\gcd(1101, 3433) = 1$
<|/S|>
<|A|>
1101/3433
<|/A|>

===== seed 2  tokens 337  answer '464/1215'
Reduce to simplest form $\frac{3712}{9720}$?
<|S|>
<|0|> 9720 = 2 × 3712 + 2296
<|1|> 3712 = 1 × 2296 + 1416
<|2|> 2296 = 1 × 1416 + 880
<|3|> 1416 = 1 × 880 + 536
<|4|> 880 = 1 × 536 + 344
<|5|> 536 = 1 × 344 + 192
<|6|> 344 = 1 × 192 + 152
<|7|> 192 = 1 × 152 + 40
<|8|> 152 = 3 × 40 + 32
<|9|> 40 = 1 × 32 + 8
<|0|> 32 = 4 × 8 + 0
<|1|> $\gcd(3712, 9720) = 8$
<|2|> 3712 ÷ 8 = 464
<|3|> 9720 ÷ 8 = 1215
<|4|> 3712/9720 = 464/1215
<|5|> $\gcd(464, 1215) = 1$
<|/S|>
<|A|>
464/1215
<|/A|>
```

## 4. Instance and IR

```text
facts:     n := 18, d := 92                 (3.1.1 seed 1)
relations: ans := n ÷ d
query:     ans
answer_type: rational
```

- Comparator `type: rational` (STYLE.md §7). The DSL answer is `p/q` in lowest
  terms, never grouped with commas (`1101/3433`, `simplify_v2.py:448` keeps the
  family ungrouped on purpose), so the guess reads as a rational directly.
- Values: `unsimplified_num`, `unsimplified_den` at `simplify_v2.py:417-418`
  build the question (`:453-454`); `simple_num`, `simple_den` build the answer.
  The multiplier is at least 2 (`:416`), so no question fraction is already in
  lowest terms: 0 of 1,200 draws in seeds 1-400 has answer = question.
- Migration note: the generator must emit the IR from the two unsimplified
  integers, not from the simplified pair, so that the IR's literal is the
  question's `18/92`.

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every arithmetic lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes each `n/d` or `\frac{n}{d}` as an unreduced exact fraction, a mixed literal as `w + Fraction(n, d)`, and the operators with their brackets. Two emitters apply, `int/Fraction` (`Fraction(n, d)`) and `sympy numbers` (`sympy.Rational(n, d)`); the draw key picks one (§8.4.3), and both print the same response. The `bind:` slots, predicates and per-spelling templates the text below describes are retired; the `degenerate:` lines are kept. Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

The body is `from fractions import Fraction` and one `print` of
`Fraction(numerator, denominator)` with the question's two integers, in
question order. `n/d` and `\frac{n}{d}` compile to the same body.

Largest admitted record of seeds 1-400: seed 191, 51 tokens.

```lane
stage: 3.1.1
lane: fraction_simplification_2digit
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.1.1
lane: fraction_simplification_2digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 44
---
Express more simply $18/92$?
<|tool|>python
from fractions import Fraction
print(Fraction(18, 92))
<|/tool|>
<|A|>9/46<|/A|><|endoftext|>
```

```record
stage: 3.1.1
lane: fraction_simplification_2digit
seed: 2
source: sampler
tool: python
kind: value
tokens: 42
---
Reduce to simplest form $8/20$?
<|tool|>python
import sympy
print(sympy.Rational(8, 20))
<|/tool|>
<|A|>2/5<|/A|><|endoftext|>
```

```record
stage: 3.1.1
lane: fraction_simplification_2digit
seed: 250
source: sampler
tool: python
kind: value
tokens: 48
---
Put in simplest form $\frac{50}{76}$?
<|tool|>python
import sympy
print(sympy.Rational(50, 76))
<|/tool|>
<|A|>25/38<|/A|><|endoftext|>
```

```record
stage: 3.1.1
lane: fraction_simplification_2digit
seed: 152
source: sampler
tool: python
kind: value
tokens: 50
---
Express in simplest form $\frac{98}{102}$?
<|tool|>python
from fractions import Fraction
print(Fraction(98, 102))
<|/tool|>
<|A|>49/51<|/A|><|endoftext|>
```

```record
stage: 3.1.1
lane: fraction_simplification_2digit
seed: 191
source: sampler
tool: python
kind: value
tokens: 51
---
Express in simplest form $\frac{98}{100}$?
<|tool|>python
import sympy
print(sympy.Rational(98, 100))
<|/tool|>
<|A|>49/50<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 23, 55 tokens.

```lane
stage: 3.1.2
lane: fraction_simplification_3digit
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.1.2
lane: fraction_simplification_3digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 51
---
Express more simply $138/722$?
<|tool|>python
import sympy
print(sympy.Rational(138, 722))
<|/tool|>
<|A|>69/361<|/A|><|endoftext|>
```

```record
stage: 3.1.2
lane: fraction_simplification_3digit
seed: 2
source: sampler
tool: python
kind: value
tokens: 54
---
Reduce to simplest form $\frac{980}{982}$?
<|tool|>python
import sympy
print(sympy.Rational(980, 982))
<|/tool|>
<|A|>490/491<|/A|><|endoftext|>
```

```record
stage: 3.1.2
lane: fraction_simplification_3digit
seed: 250
source: sampler
tool: python
kind: value
tokens: 53
---
Put in simplest form $\frac{398}{810}$?
<|tool|>python
from fractions import Fraction
print(Fraction(398, 810))
<|/tool|>
<|A|>199/405<|/A|><|endoftext|>
```

```record
stage: 3.1.2
lane: fraction_simplification_3digit
seed: 23
source: sampler
tool: python
kind: value
tokens: 55
---
Express in simplest form $\frac{948}{998}$?
<|tool|>python
import sympy
print(sympy.Rational(948, 998))
<|/tool|>
<|A|>474/499<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 144, 64 tokens.

```lane
stage: 3.1.3
lane: fraction_simplification_4digit
tool: python
type: rational
op: evaluate(m1)
```

```record
stage: 3.1.3
lane: fraction_simplification_4digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 61
---
Express more simply $\frac{4404}{13732}$?
<|tool|>python
from fractions import Fraction
print(Fraction(4404, 13732))
<|/tool|>
<|A|>1101/3433<|/A|><|endoftext|>
```

```record
stage: 3.1.3
lane: fraction_simplification_4digit
seed: 2
source: sampler
tool: python
kind: value
tokens: 59
---
Reduce to simplest form $\frac{3712}{9720}$?
<|tool|>python
import sympy
print(sympy.Rational(3712, 9720))
<|/tool|>
<|A|>464/1215<|/A|><|endoftext|>
```

```record
stage: 3.1.3
lane: fraction_simplification_4digit
seed: 144
source: sampler
tool: python
kind: value
tokens: 64
---
Express in simplest form $\frac{18365}{18730}$?
<|tool|>python
from fractions import Fraction
print(Fraction(18365, 18730))
<|/tool|>
<|A|>3673/3746<|/A|><|endoftext|>
```

### 5.1 Bulk check, seeds 1-400

A scratch script filled every draw of the three lanes (1,200 draws) with
`lane_spec.fill_python`, checked the fill against the vendored canonical
printer, ran it in-process and compared the printed value with the DSL answer
under the `rational` comparator: 0 mismatches, 0 non-canonical fills. The lint
(L84, L85) repeats the check in the sandbox over the same draws.

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

| Program element | Determined by |
|---|---|
| import line | the program uses `Fraction` (STYLE.md §4.2) |
| the two integers and their order | the question's fraction, numerator first |
| output | `print` of the `Fraction`, which is in lowest terms by definition (STYLE.md §4.4) |
| guess | the DSL answer (`9/46`), STYLE.md §3 |

No hidden choice: one question template shape (`$n/d$` or `$\frac{n}{d}$` after
the query phrase), one program. Same question with two answers: 0 in every
stage over seeds 1-400.

Rejected program forms: `sympy.Rational(18, 92)` (a second spelling of the same
constructor), `Fraction(18 // math.gcd(18, 92), 92 // math.gcd(18, 92))`
(performs the hand algorithm; STYLE.md §4.3), `18 / 92` (float).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies. A phrase such as "as a decimal"
would change the answer form and must stay out of any future bank.

## 8. Beside-stage requirements

No defect blocks a tool record here; every lane is `record`.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | An imperative query does not end in `?` ("Simplify $\frac{48}{75}$?"). | every §3 record; template `simplify_v2.py:454` | does not block |
| B-2 | The difficulty tiers keep their digit counts: 3.1.1 draws a 3-digit denominator (`102`) and 3.1.3 a 5-digit denominator (`13732`) when the multiplier loop at `simplify_v2.py:423-431` gives up. | 3.1.1 largest denominator 102, 3.1.3 largest 24,770 (seeds 1-400) | does not block |

## 9. Conventions

None beyond STYLE.md. `type: rational` for every lane (the answer is always
`p/q`).

## 10. Open questions for the maintainer

None.

## 11. Not verified

- Difficulties other than 1.0 were not sampled.
- The lint and admission runs are listed in the L34 gates file
  (`/tmp/claude-1000/b26/gates/L34.md`); this file does not restate their
  output.
- Review-only rules this file relies on (STYLE.md §10): the program transcribes
  the question (§4.3) and the largest-instance record (§9).
