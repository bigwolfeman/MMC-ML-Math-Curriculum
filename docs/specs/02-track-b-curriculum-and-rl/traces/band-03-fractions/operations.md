# Trace family: fractions.operations (stage 3.2)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L34); the lane of the second generator added at v2.3 (2026-09-28, lane leaf W2A). `lint_records.py` on this file with the band-3 pilot file: see §11.

Op lanes: migrated (W-23, Spec 03 T-601, 2026-10-01). Every Python lane block below is an op lane (Spec 03 §3.4, STYLE §8.5): `evaluate(m1)` for every lane. The op compiler writes each program from the question's math span; the lane keeps its `type:`/`read:` and its `degenerate:`/`exclude:` lines. Prose below that quotes a template program (`#q1`, `@1`, `bind:`) predates the migration; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L34 (bands 2-6 first wave). Date: 2026-09-27. SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record and program in this file is
checked by `./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

Stage 3.2 adds or subtracts two fractions with the same denominator. It
registers two generators, and training draws both (STYLE.md §6.5). The first,
`fraction_addition_same_denom`, wrote its answer in LaTeX (`\frac{4}{5}`) on
279 of 400 draws until 2026-11-06. Since then (W-DSLB, Q-DSL W3) it writes the
trace and the answer of the second, `fraction_same_denom_add_sub`: `p/q` or an
integer. Both lanes are `record`, in one lane block.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 3.2 | same-denominator addition | `fraction_addition_same_denom` (`operations.py:209`), generator 0 | `\frac{a}{d} + \frac{b}{d}` |
| 3.2 | same-denominator add/sub | `fraction_same_denom_add_sub` (`core_v2.py:280`), generator 1 | `a/d ± b/d`, each fraction as `a/d` or `\frac{a}{d}`, the operator in five glyphs |

`dump_lanes.py --list-module fractions/operations.py` lists exactly 3.2. The
module registers four more generators (`fraction_addition`,
`fraction_subtraction`, `fraction_multiplication`, `fraction_division`) whose
`stage` is the parent id `3`, so the sampler never draws them for a substage. `fraction_same_denom_add_sub` (`core_v2.py:280`) is also
registered for 3.2, second. Training assigns each sample a generator by
`rng.choice(GeneratorRegistry.for_stage(stage))` (`datasets/shard_manager.py`),
and the tool path, the linter and admission draw every generator (STYLE.md
§6.5), so its lane is in the coverage block below. A substage has one coverage
block, in the file of its generator 0's module (L77), so the lane is here and
not in [core.md](core.md).

The two lanes share a question template (`\frac{a}{d} + \frac{b}{d}`, template
key equal, STYLE.md §6.1). They answered it in two spellings, `\frac{4}{5}` and
`4/5`, until 2026-11-06 (§8 B-5); now both write `4/5`. One lane block covers the
template group (L53); in bands 0-8 the tool is Python for both.

```coverage
module: fractions/operations.py
stage | lane | tool | status | note
3.2 | fraction_addition_same_denom | python | record | answers p/q since 2026-11-06 (§8 B-1 and B-5 met by the old generator); one lane block with fraction_same_denom_add_sub; 121/400 answer 1 (§8 B-2)
3.2 | fraction_same_denom_add_sub | python | record | degenerate: a fraction minus itself, the answer is 0 by the structure, 61/400 draws of seeds 1-400 (§8 B-4)
```

## 2. Tool

`python` (band 3, STYLE.md §6.1).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 3.2 --seeds 1 2`
(2026-09-27, when the script printed only generator 0). Generator 1's draw of
seed 1, verbatim from `sample_stage.py 3.2 --seeds 1` (2026-09-28):

```text
===== seed 1  generator 1 fraction_same_denom_add_sub  lane fraction_same_denom_add_sub  tokens 87  answer '1'
Work out $2/3 \+ 1/3$?
<|S|>
<|0|> 2/3 + 1/3
<|1|> = (2 + 1)/3
<|2|> = 3/3
<|3|> $\gcd(3, 3) = 3$
<|4|> = 1
<|5|> $\gcd(1, 1) = 1$
<|/S|>
<|A|>
1
<|/A|>
```

Generator 0 (as of 2026-09-27; since 2026-11-06 it writes generator 1's trace
and answer, `4/5` for seed 4):

```text

===== seed 1  tokens 78  answer '1'
Work out $\frac{3}{4} + \frac{1}{4}$?
<|S|>
<|0|> $\frac{3}{4} + \frac{1}{4}$
<|1|> $= \frac{4}{4}$
<|2|> $\gcd(4, 4) = 4$
<|3|> $= 1$
<|/S|>
<|A|>
1
<|/A|>

===== seed 2  tokens 78  answer '1'
Evaluate $\frac{1}{2} + \frac{1}{2}$?
<|S|>
<|0|> $\frac{1}{2} + \frac{1}{2}$
<|1|> $= \frac{2}{2}$
<|2|> $\gcd(2, 2) = 2$
<|3|> $= 1$
<|/S|>
<|A|>
1
<|/A|>
```

## 4. Instance and IR

```text
facts:     a := 3, b := 1, d := 5                 (3.2 seed 4)
relations: ans := a ÷ d + b ÷ d
query:     ans
answer_type: rational
```

The answer string comes from `core_v2.format_fraction` (since 2026-11-06; it was
`latex_frac`, which wrote `\frac{p}{q}`): `p/q` in lowest terms, or the integer.

## 5. Tool records

**Op lane (W-23, Spec 03 T-601, 2026-10-01).** Every arithmetic lane block below is `op: evaluate(m1)` (STYLE §8.5): the compiler reads the question's math span and writes each `n/d` or `\frac{n}{d}` as an unreduced exact fraction, a mixed literal as `w + Fraction(n, d)`, and the operators with their brackets. Two emitters apply, `int/Fraction` (`Fraction(n, d)`) and `sympy numbers` (`sympy.Rational(n, d)`); the draw key picks one (§8.4.3), and both print the same response. The `bind:` slots, predicates and per-spelling templates the text below describes are retired; the `degenerate:` lines are kept. Equivalence with the template lanes: `ignored/spec03/w-23/compare-23.md` (35,311 keys, 0 lost, 0 answers changed).

The program is the pilot 3.3 program (`core.md`): two `Fraction` literals and the
question's operator. The lane shares generator 1's lane block (below): the two
lanes are one template group (L53).

```record
stage: 3.2
lane: fraction_addition_same_denom
seed: 4
source: sampler
tool: python
kind: value
tokens: 63
---
What is the value of $\frac{3}{5} + \frac{1}{5}$?
<|tool|>python
import sympy
print(sympy.Rational(3, 5) + sympy.Rational(1, 5))
<|/tool|>
<|A|>4/5<|/A|><|endoftext|>
```

```record
stage: 3.2
lane: fraction_addition_same_denom
seed: 5
source: sampler
tool: python
kind: value
tokens: 56
---
What is $\frac{3}{6} + \frac{5}{6}$?
<|tool|>python
from fractions import Fraction
print(Fraction(3, 6) + Fraction(5, 6))
<|/tool|>
<|A|>4/3<|/A|><|endoftext|>
```

```record
stage: 3.2
lane: fraction_addition_same_denom
seed: 193
source: sampler
tool: python
kind: value
note: the largest record over the admitted draws of seeds 1-400 of the shared lane block (STYLE §9)
tokens: 68
---
Find the value of $\frac{8}{10} + \frac{3}{10}$?
<|tool|>python
import sympy
print(sympy.Rational(8, 10) + sympy.Rational(3, 10))
<|/tool|>
<|A|>11/10<|/A|><|endoftext|>
```

### Lane `fraction_same_denom_add_sub` (generator 1, `core_v2.py:280`)

The program is the 3.3 program ([core.md](core.md)): two `Fraction` literals and
the question's operator. The bind lines are 3.3's: a question that opens with
`\frac` takes its first operator (`o1`); a question that opens with `a/d` writes
that `/` as an operator, so the sum's operator is `o2`. The five operator glyphs
(`+`, `\+`, `-`, `\-`, `−`) map to `+` and `-` by the STYLE.md §4.3 table.

Largest admitted record of seeds 1-400: seed 193, 68 tokens.

Records: seeds 1, 160 (the first admitted seed of the lane, and the largest of the template lane) and 19 (the largest of generator 1's op lane, W-23: the `sympy numbers` emitter writes a longer program). Since 2026-11-06 the block also covers generator 0's lane, whose seed 193 (above) is the largest of the block. Admitted draws of generator 1, seeds 1-400: 339; dropped by a predicate: 61.

```lane
stage: 3.2
lane: fraction_addition_same_denom fraction_same_denom_add_sub
tool: python
type: rational
degenerate: n[0] == n[2] and n[1] == n[3] and not search('\\+', q)
op: evaluate(m1)
```

```record
stage: 3.2
lane: fraction_same_denom_add_sub
seed: 1
source: sampler
tool: python
kind: value
tokens: 54
---
Work out $2/3 \+ 1/3$?
<|tool|>python
import sympy
print(sympy.Rational(2, 3) + sympy.Rational(1, 3))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 3.2
lane: fraction_same_denom_add_sub
seed: 160
source: sampler
tool: python
kind: value
tokens: 63
---
Find the value of $\frac{6}{10} \+ 7/10$?
<|tool|>python
from fractions import Fraction
print(Fraction(6, 10) + Fraction(7, 10))
<|/tool|>
<|A|>13/10<|/A|><|endoftext|>
```

```record
stage: 3.2
lane: fraction_same_denom_add_sub
seed: 19
source: sampler
tool: python
kind: value
tokens: 67
---
Determine the value of $\frac{2}{10} \+ 9/10$?
<|tool|>python
import sympy
print(sympy.Rational(2, 10) + sympy.Rational(9, 10))
<|/tool|>
<|A|>11/10<|/A|><|endoftext|>
```

## 6. Contract check

**Op lane (W-23).** The rows below describe the template lanes. Under the op lane the program's choices are fixed by the op table (`ops/arith.py`: `evaluate`) and the emitter by the draw key; the question still fixes the operands, their order and the operators.

Why the old lane was `beside` until 2026-11-06, re-judged from the draws of seeds 1-400
(COVERAGE-2 filed it as READY-PY with a LEAK hint; the draws say otherwise). The
generator now answers `p/q` (B-1 met), so the lane is `record`:

- **Not a value (blocks).** 279 of 400 DSL answers are `\frac{p}{q}`. Seed 4:
  "What is the value of $\frac{3}{5} + \frac{1}{5}$?" answers `\frac{4}{5}`.
  `comparator.read_guess('\frac{4}{5}', 'rational')` raises "is not a rational
  numeral", and the `expr` reader cannot parse it either, so admission would
  reject every such draw as `guess_unreadable`. A tool record whose guess is
  LaTeX would also teach a second spelling of `4/5` beside every other band-3
  stage.
- **Not a leak.** The 121 draws that answer `1` (seeds 1, 2, 3: `3/4 + 1/4`,
  `1/2 + 1/2`, `2/5 + 3/5`) need the addition; the answer is not in the question.
  The modal share (30%) is a distribution defect for the sibling (§8 B-2), not a
  copy.

A `degenerate:` predicate cannot keep the readable draws: the readable draws are
exactly the integer answers, so the kept lane would answer `1` on every draw
(a constant group, L53).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | The DSL answer is written in STYLE.md §3.1 notation: `p/q` in lowest terms, an integer without a denominator. Never `\frac{p}{q}`. | 279/400 answers are `\frac{p}{q}` (seed 4 `\frac{4}{5}`, seed 5 `\frac{4}{3}`); the comparator cannot read them. Met by the old generator on 2026-11-06 (W-DSLB): `4/5`, `4/3` | blocked until 2026-11-06; the lane is `record` |
| B-2 | The sum is 1 on no more draws than any other value. The old stage answers `1` on 121 of 400 draws (30%): at difficulty 1.0 it draws `d` from 2-10 (`get_difficulty_params(1.0)` = `den_min 2, den_max 10, num_max 9`), so `n1 + n2 = d` is frequent. | answer `1` on 121/400; seeds 1, 2, 3 | does not block by itself |
| B-3 | An imperative query does not end in `?` ("Work out $...$?"). | template `operations.py:277` | does not block |
| B-4 | No draw subtracts a fraction from itself (`a/d − a/d`): the answer is 0 by the structure. Generator 1 draws it on 61 of 400 draws; admission drops them (`degenerate:`). | seed 34 `$1/2 - 1/2$` → 0; 61/400 draws of seeds 1-400, 200/1200 of seeds 1-1200 | does not block |
| B-5 | One answer spelling per question. Generators 0 and 1 of 3.2 both draw `$\frac{a}{d} + \frac{b}{d}$` (one template key), and 0 answers `\frac{p}{q}` where 1 answers `p/q`, so the DSL target's spelling is not a function of the question. The sibling of B-1 writes `p/q` like generator 1. | generator 0 seed 4 `$\frac{3}{5} + \frac{1}{5}$` → `\frac{4}{5}`; generator 1 seed 8 `$\frac{4}{7} + \frac{2}{7}$` → `6/7`. Met on 2026-11-06: both generators write `p/q` | does not block |

## 9. Conventions

None beyond STYLE.md.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- Generator 0's records were beside exemplars until 2026-11-06. The old generator
  now emits them, so they are re-rendered as `source: sampler` (STYLE.md §6.3).
- The lint and admission runs are in the L34 gates file
  (`/tmp/claude-1000/b26/gates/L34.md`) and, for generator 1's lane, in the
  W2A gates file (`/tmp/claude-1000/b26/gates/W2A.md`).
- Generator 1's lane block was checked on every draw of seeds 1-1200 by a
  scratch harness (W2A, not committed): 1,200 draws, 200 dropped by the
  predicate, 1,000 filled with `emit.emit`, run and compared by value, 0
  mismatches. The DSL trace of generator 1 ends with a redundant
  `$\gcd(1, 1) = 1$` line after the result (seed 1); not a tool-channel defect.
