# Trace family: algebra.advanced symbolic constants and radicals (band 6)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L6A); the lanes of the diversity generators added at v2.3 (2026-09-28, lane leaf W2A). `lint_records.py --jobs 2` over the seven L6A band-6 files and quadratic.md: SUMMARY PASS (v2 rules), 126 admissible records pass, 49 beside exemplars pass, 0 violations (2026-09-27).

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6A (bands 2-6 wave, band 6 part A). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

This family answers with **an exact value** in π, e, φ, ω or radicals. The program prints the question's expression with sympy (`sympy.sqrt`, `sympy.cbrt`, `sympy.pi`); sympy simplifies radicals and rationalizes `a/√b` on construction.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 6.11.1 | Symbolic constants | `alg_symbolic_pi` (algebra/algebra_advanced.py:1596) | like terms in π, e, φ or ω |
| 6.11.2 | Radical simplify | `alg_radical_simplify` (algebra/algebra_advanced.py:1687) | square and cube roots of integers |
| 6.11.3 | Radical arithmetic | `alg_radical_arith` (algebra/algebra_advanced.py:1753) | like radicals added, subtracted or multiplied |
| 6.11.4 | Rationalize a denominator | `alg_rationalize` (algebra/algebra_advanced.py:1904) | `a/√b` |

`algebra/algebra_advanced.py` registers 25 band-6 substages. They are split over five family files by the shape of the tool program: [algebra-advanced-polynomials.md](algebra-advanced-polynomials.md) (6.1.4, 6.1.5, 6.4.1-6.4.3), [algebra-advanced-rational.md](algebra-advanced-rational.md) (6.7.1-6.8.3), [algebra-advanced-exponents-logs.md](algebra-advanced-exponents-logs.md) (6.9.1-6.10.3), [algebra-advanced-radicals.md](algebra-advanced-radicals.md) (6.11.1-6.11.4) and [algebra-advanced-inequalities.md](algebra-advanced-inequalities.md) (6.12.1-6.12.3). Each coverage block lists its `stages:`.

6.11.2-6.11.4 also register two diversity generators each: `radical_diversity_a_<id>` and `radical_diversity_b_<id>`, class `_Stage6RadicalDiversityGenerator` (algebra/roots.py:294, registered at :565), two lanes each (6.11.2 perfect_square, small_extract, mixed_extract, large_radicand; 6.11.3 add_like, subtract_like, multiply_radicals, multiply_to_integer; 6.11.4 unit_numerator, integer_numerator, multiple_numerator, conjugate_denominator). Training assigns each sample a generator by `rng.choice(GeneratorRegistry.for_stage(stage))` (`datasets/shard_manager.py`), and the tool path, the linter and admission draw every generator too (STYLE.md §6.5). Until 2026-09-27 the tool path drew only the first registered name, and this file said so; that was a tool bug, not training's behaviour. A substage has one coverage block, in the file of its generator 0's module (L77), so the diversity lanes are in the coverage block below, and their lane blocks follow each substage's own lane in §5. Every diversity question names its lane in prose (`Rationalize unit-numerator $\frac{1}{\sqrt{61}}$`), and every diversity answer is LaTeX (`37\sqrt{57}`, `\frac{\sqrt{61}}{61}`), where the old lanes write `√` (§8 B-3).

Coverage (every lane of every generator the substage registers, over seeds 1-400, STYLE.md §6.5):

```coverage
module: algebra/algebra_advanced.py
stages: 6.11.1 6.11.2 6.11.3 6.11.4
stage | lane | tool | status | note
6.11.1 | symbolic_const | python | record | φ and ω are not defined in the question; like-term collection does not need their values (§8 B-1)
6.11.2 | radical_simplify | python | record | the question writes `\sqrt[3]{…}`, the DSL answer `∛` (§8 B-2)
6.11.2 | mixed_extract | python | record |
6.11.2 | perfect_square | python | record |
6.11.2 | large_radicand | python | record |
6.11.2 | small_extract | python | record |
6.11.3 | radical_arith | python | record |
6.11.3 | add_like | python | record |
6.11.3 | multiply_radicals | python | record |
6.11.3 | multiply_to_integer | python | record |
6.11.3 | subtract_like | python | record |
6.11.4 | rationalize | python | record |
6.11.4 | integer_numerator | python | record |
6.11.4 | unit_numerator | python | record |
6.11.4 | conjugate_denominator | python | record |
6.11.4 | multiple_numerator | python | record |
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 6.11.4 --seeds 1`:

```text
===== seed 1  tokens 79  answer '2√5/5'
Reduce $\frac{2}{\sqrt{5}}$ exactly.
<|S|>
<|0|> $\frac{2}{\sqrt{5}}$
<|1|> $\frac{2}{\sqrt{5}} × \frac{\sqrt{5}}{\sqrt{5}}$
<|2|> $\frac{2\sqrt{5}}{5}$
<|/S|>
<|A|>
2√5/5
<|/A|>
```

## 4. Instance and IR

```text
facts:     coefficients and radicands (int), the constant symbol
relations: r0 := the expression
query:     r0 in simplest radical form
answer_type: expr
```

Comparator type `expr`. `e`, `φ`, `ω` and `∛` in answers need `read:` lines (the expression reader knows `√` and `π`). Values at algebra_advanced.py:1596-1990.

**Sweep.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l6a/gen.py`, not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its predicates to every draw of seeds 1-1200, filled every kept draw with `lane_spec.fill_python`, emitted it with `tool_records.emit.emit`, ran the body, and compared the output with the guess through `tool_records.comparator`. Result: 4 lane blocks over 4 record lanes, 4800 draws, 0 dropped by a predicate, 4800 filled, emitted, run and compared, 0 mismatches, 0 fill errors. No beside lanes.

## 5. Tool records

`print(E)`, with `sympy.sqrt`, `sympy.cbrt`, and the constants `sympy.pi`, `sympy.E`, `sympy.GoldenRatio`; ω is a free symbol.

### Substage 6.11.1

Largest admitted record of seeds 1-400: seed 64, 58 tokens.

Records: seeds 1, 64 and 340 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 64: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.11.1
lane: symbolic_const
tool: python
type: expr
read: e => E
read: $0e => $0 * E
read: φ => GoldenRatio
read: $0φ => $0 * GoldenRatio
read: $0ω => $0 * ω
declare: euler=yes golden=yes
op: evaluate(m1)
```

```record
stage: 6.11.1
lane: symbolic_const
seed: 1
source: sampler
tool: python
kind: value
tokens: 45
---
Work out $9e + 4e$?
<|tool|>python
import sympy
print(9 * sympy.E + 4 * sympy.E)
<|/tool|>
<|A|>13e<|/A|><|endoftext|>
```

```record
stage: 6.11.1
lane: symbolic_const
seed: 340
source: sampler
tool: python
kind: value
tokens: 57
---
Determine the value of $17ω + 18ω$?
<|tool|>python
import sympy
ω = sympy.symbols('ω')
print(17 * ω + 18 * ω)
<|/tool|>
<|A|>35ω<|/A|><|endoftext|>
```

```record
stage: 6.11.1
lane: symbolic_const
seed: 64
source: sampler
tool: python
kind: value
tokens: 58
---
What is the value of $20ω + 13ω$?
<|tool|>python
import sympy
ω = sympy.symbols('ω')
print(20 * ω + 13 * ω)
<|/tool|>
<|A|>33ω<|/A|><|endoftext|>
```

### Substage 6.11.2

Largest admitted record of seeds 1-400: seed 11, 47 tokens.

Records: seeds 1, 11 and 160 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 11: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.11.2
lane: radical_simplify
tool: python
type: expr
read: $0∛$1 => $0 * cbrt($1)
op: evaluate(m1)
```

```record
stage: 6.11.2
lane: radical_simplify
seed: 1
source: sampler
tool: python
kind: value
tokens: 43
---
Simplify $\sqrt[3]{40}$.
<|tool|>python
import sympy
print(sympy.root(40, 3))
<|/tool|>
<|A|>2∛5<|/A|><|endoftext|>
```

```record
stage: 6.11.2
lane: radical_simplify
seed: 160
source: sampler
tool: python
kind: value
tokens: 46
---
Write $\sqrt[3]{384}$ in simplified form.
<|tool|>python
import sympy
print(sympy.root(384, 3))
<|/tool|>
<|A|>4∛6<|/A|><|endoftext|>
```

```record
stage: 6.11.2
lane: radical_simplify
seed: 11
source: sampler
tool: python
kind: value
tokens: 47
---
Put $\sqrt{2,300}$ into canonical radical form.
<|tool|>python
import sympy
print(sympy.sqrt(2300))
<|/tool|>
<|A|>10√23<|/A|><|endoftext|>
```

#### `mixed_extract` (`radical_diversity_a_6_11_2`)

Largest admitted record of seeds 1-400: seed 5, 50 tokens.

Records: seeds 5, 251 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 191; dropped by a predicate: 0.

```lane
stage: 6.11.2
lane: mixed_extract
tool: python
type: expr
read: -\sqrt{$0} => -sqrt($0)
read: \sqrt{$0} => sqrt($0)
read: $0\sqrt{$1} => $0 * sqrt($1)
op: evaluate(m1)
```

```record
stage: 6.11.2
lane: mixed_extract
seed: 5
source: sampler
tool: python
kind: value
tokens: 50
---
Simplify mixed-extract $\sqrt{25137}$
<|tool|>python
import sympy
print(sympy.sqrt(25137))
<|/tool|>
<|A|>21\sqrt{57}<|/A|><|endoftext|>
```

```record
stage: 6.11.2
lane: mixed_extract
seed: 251
source: sampler
tool: python
kind: value
tokens: 50
---
Simplify mixed-extract $\sqrt{22748}$
<|tool|>python
import sympy
print(sympy.sqrt(22748))
<|/tool|>
<|A|>22\sqrt{47}<|/A|><|endoftext|>
```

#### `perfect_square` (`radical_diversity_a_6_11_2`)

Largest admitted record of seeds 1-400: seed 1, 47 tokens.

Records: seeds 1, 160 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 209; dropped by a predicate: 0.

```lane
stage: 6.11.2
lane: perfect_square
tool: python
type: expr
read: -\sqrt{$0} => -sqrt($0)
read: \sqrt{$0} => sqrt($0)
read: $0\sqrt{$1} => $0 * sqrt($1)
op: evaluate(m1)
```

```record
stage: 6.11.2
lane: perfect_square
seed: 1
source: sampler
tool: python
kind: value
tokens: 47
---
Simplify perfect-square $\sqrt{341056}$
<|tool|>python
import sympy
print(sympy.sqrt(341056))
<|/tool|>
<|A|>584<|/A|><|endoftext|>
```

```record
stage: 6.11.2
lane: perfect_square
seed: 160
source: sampler
tool: python
kind: value
tokens: 47
---
Simplify perfect-square $\sqrt{268324}$
<|tool|>python
import sympy
print(sympy.sqrt(268324))
<|/tool|>
<|A|>518<|/A|><|endoftext|>
```

#### `large_radicand` (`radical_diversity_b_6_11_2`)

Largest admitted record of seeds 1-400: seed 40, 54 tokens.

Records: seeds 5, 40 and 250 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 40: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 191; dropped by a predicate: 0.

```lane
stage: 6.11.2
lane: large_radicand
tool: python
type: expr
read: -\sqrt{$0} => -sqrt($0)
read: \sqrt{$0} => sqrt($0)
read: $0\sqrt{$1} => $0 * sqrt($1)
op: evaluate(m1)
```

```record
stage: 6.11.2
lane: large_radicand
seed: 5
source: sampler
tool: python
kind: value
tokens: 52
---
Simplify large-radicand $\sqrt{78033}$
<|tool|>python
import sympy
print(sympy.sqrt(78033))
<|/tool|>
<|A|>37\sqrt{57}<|/A|><|endoftext|>
```

```record
stage: 6.11.2
lane: large_radicand
seed: 250
source: sampler
tool: python
kind: value
tokens: 52
---
Simplify large-radicand $\sqrt{24548}$
<|tool|>python
import sympy
print(sympy.sqrt(24548))
<|/tool|>
<|A|>38\sqrt{17}<|/A|><|endoftext|>
```

```record
stage: 6.11.2
lane: large_radicand
seed: 40
source: sampler
tool: python
kind: value
tokens: 54
---
Simplify large-radicand $\sqrt{110352}$
<|tool|>python
import sympy
print(sympy.sqrt(110352))
<|/tool|>
<|A|>44\sqrt{57}<|/A|><|endoftext|>
```

#### `small_extract` (`radical_diversity_b_6_11_2`)

Largest admitted record of seeds 1-400: seed 56, 50 tokens.

Records: seeds 1, 56 and 70 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 56: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 209; dropped by a predicate: 0.

```lane
stage: 6.11.2
lane: small_extract
tool: python
type: expr
read: -\sqrt{$0} => -sqrt($0)
read: \sqrt{$0} => sqrt($0)
read: $0\sqrt{$1} => $0 * sqrt($1)
op: evaluate(m1)
```

```record
stage: 6.11.2
lane: small_extract
seed: 1
source: sampler
tool: python
kind: value
tokens: 45
---
Simplify small-extract $\sqrt{495}$
<|tool|>python
import sympy
print(sympy.sqrt(495))
<|/tool|>
<|A|>3\sqrt{55}<|/A|><|endoftext|>
```

```record
stage: 6.11.2
lane: small_extract
seed: 70
source: sampler
tool: python
kind: value
tokens: 48
---
Simplify small-extract $\sqrt{5256}$
<|tool|>python
import sympy
print(sympy.sqrt(5256))
<|/tool|>
<|A|>6\sqrt{146}<|/A|><|endoftext|>
```

```record
stage: 6.11.2
lane: small_extract
seed: 56
source: sampler
tool: python
kind: value
tokens: 50
---
Simplify small-extract $\sqrt{11178}$
<|tool|>python
import sympy
print(sympy.sqrt(11178))
<|/tool|>
<|A|>9\sqrt{138}<|/A|><|endoftext|>
```

### Substage 6.11.3

Largest admitted record of seeds 1-400: seed 376, 63 tokens.

Records: seeds 1, 376 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.11.3
lane: radical_arith
tool: python
type: expr
op: evaluate(m1)
```

```record
stage: 6.11.3
lane: radical_arith
seed: 1
source: sampler
tool: python
kind: value
tokens: 59
---
Work out $2\sqrt{7} − 5\sqrt{7}$?
<|tool|>python
import sympy
print(2 * sympy.sqrt(7) - 5 * sympy.sqrt(7))
<|/tool|>
<|A|>−3√7<|/A|><|endoftext|>
```

```record
stage: 6.11.3
lane: radical_arith
seed: 376
source: sampler
tool: python
kind: value
tokens: 63
---
What is the value of $7\sqrt{6} × 5\sqrt{5}$?
<|tool|>python
import sympy
print(7 * sympy.sqrt(6) * 5 * sympy.sqrt(5))
<|/tool|>
<|A|>35√30<|/A|><|endoftext|>
```

#### `add_like` (`radical_diversity_a_6_11_3`)

Largest admitted record of seeds 1-400: seed 70, 73 tokens.

Records: seeds 1, 70 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 209; dropped by a predicate: 0.

```lane
stage: 6.11.3
lane: add_like
tool: python
type: expr
read: -\sqrt{$0} => -sqrt($0)
read: \sqrt{$0} => sqrt($0)
read: $0\sqrt{$1} => $0 * sqrt($1)
op: evaluate(m1)
```

```record
stage: 6.11.3
lane: add_like
seed: 1
source: sampler
tool: python
kind: value
tokens: 68
---
Combine add-like $73\sqrt{7} + 98\sqrt{7}$
<|tool|>python
import sympy
print(73 * sympy.sqrt(7) + 98 * sympy.sqrt(7))
<|/tool|>
<|A|>171\sqrt{7}<|/A|><|endoftext|>
```

```record
stage: 6.11.3
lane: add_like
seed: 70
source: sampler
tool: python
kind: value
tokens: 73
---
Combine add-like $38\sqrt{47} + 90\sqrt{47}$
<|tool|>python
import sympy
print(38 * sympy.sqrt(47) + 90 * sympy.sqrt(47))
<|/tool|>
<|A|>128\sqrt{47}<|/A|><|endoftext|>
```

#### `multiply_radicals` (`radical_diversity_a_6_11_3`)

Largest admitted record of seeds 1-400: seed 5, 62 tokens.

Records: seeds 5, 340 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 191; dropped by a predicate: 0.

```lane
stage: 6.11.3
lane: multiply_radicals
tool: python
type: expr
read: -\sqrt{$0} => -sqrt($0)
read: \sqrt{$0} => sqrt($0)
read: $0\sqrt{$1} => $0 * sqrt($1)
op: evaluate(m1)
```

```record
stage: 6.11.3
lane: multiply_radicals
seed: 5
source: sampler
tool: python
kind: value
tokens: 62
---
Multiply multiply-radicals $\sqrt{55} \cdot \sqrt{50}$
<|tool|>python
import sympy
print(sympy.sqrt(55) * sympy.sqrt(50))
<|/tool|>
<|A|>5\sqrt{110}<|/A|><|endoftext|>
```

```record
stage: 6.11.3
lane: multiply_radicals
seed: 340
source: sampler
tool: python
kind: value
tokens: 62
---
Multiply multiply-radicals $\sqrt{43} \cdot \sqrt{46}$
<|tool|>python
import sympy
print(sympy.sqrt(43) * sympy.sqrt(46))
<|/tool|>
<|A|>\sqrt{1978}<|/A|><|endoftext|>
```

#### `multiply_to_integer` (`radical_diversity_b_6_11_3`)

Largest admitted record of seeds 1-400: seed 250, 57 tokens.

Records: seeds 5, 250 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 191; dropped by a predicate: 0.

```lane
stage: 6.11.3
lane: multiply_to_integer
tool: python
type: int
op: evaluate(m1)
```

```record
stage: 6.11.3
lane: multiply_to_integer
seed: 5
source: sampler
tool: python
kind: value
tokens: 55
---
Multiply multiply-to-integer $\sqrt{24} \cdot \sqrt{6}$
<|tool|>python
import sympy
print(sympy.sqrt(24) * sympy.sqrt(6))
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 6.11.3
lane: multiply_to_integer
seed: 250
source: sampler
tool: python
kind: value
tokens: 57
---
Multiply multiply-to-integer $\sqrt{25} \cdot \sqrt{49}$
<|tool|>python
import sympy
print(sympy.sqrt(25) * sympy.sqrt(49))
<|/tool|>
<|A|>35<|/A|><|endoftext|>
```

#### `subtract_like` (`radical_diversity_b_6_11_3`)

Largest admitted record of seeds 1-400: seed 70, 73 tokens.

Records: seeds 1, 70 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 209; dropped by a predicate: 0.

```lane
stage: 6.11.3
lane: subtract_like
tool: python
type: expr
read: -\sqrt{$0} => -sqrt($0)
read: \sqrt{$0} => sqrt($0)
read: $0\sqrt{$1} => $0 * sqrt($1)
op: evaluate(m1)
```

```record
stage: 6.11.3
lane: subtract_like
seed: 1
source: sampler
tool: python
kind: value
tokens: 68
---
Combine subtract-like $73\sqrt{7} - 98\sqrt{7}$
<|tool|>python
import sympy
print(73 * sympy.sqrt(7) - 98 * sympy.sqrt(7))
<|/tool|>
<|A|>−25\sqrt{7}<|/A|><|endoftext|>
```

```record
stage: 6.11.3
lane: subtract_like
seed: 70
source: sampler
tool: python
kind: value
tokens: 73
---
Combine subtract-like $38\sqrt{47} - 90\sqrt{47}$
<|tool|>python
import sympy
print(38 * sympy.sqrt(47) - 90 * sympy.sqrt(47))
<|/tool|>
<|A|>−52\sqrt{47}<|/A|><|endoftext|>
```

### Substage 6.11.4

Largest admitted record of seeds 1-400: seed 251, 51 tokens.

Records: seeds 1, 251 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.11.4
lane: rationalize
tool: python
type: expr
op: evaluate(m1)
```

```record
stage: 6.11.4
lane: rationalize
seed: 1
source: sampler
tool: python
kind: value
tokens: 44
---
Reduce $\frac{2}{\sqrt{5}}$ exactly.
<|tool|>python
import sympy
print(2 / sympy.sqrt(5))
<|/tool|>
<|A|>2√5/5<|/A|><|endoftext|>
```

```record
stage: 6.11.4
lane: rationalize
seed: 251
source: sampler
tool: python
kind: value
tokens: 51
---
Put $\frac{7}{\sqrt{13}}$ into canonical radical form.
<|tool|>python
import sympy
print(7 / sympy.sqrt(13))
<|/tool|>
<|A|>7√13/13<|/A|><|endoftext|>
```

#### `integer_numerator` (`radical_diversity_a_6_11_4`)

Largest admitted record of seeds 1-400: seed 5, 61 tokens.

Records: seeds 5, 250 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 191; dropped by a predicate: 0.

```lane
stage: 6.11.4
lane: integer_numerator
tool: python
type: expr
read: \frac{$0\sqrt{$1}}{$2} => $0 * sqrt($1) / $2
op: evaluate(m1)
```

```record
stage: 6.11.4
lane: integer_numerator
seed: 5
source: sampler
tool: python
kind: value
tokens: 61
---
Rationalize integer-numerator $\frac{70}{\sqrt{71}}$
<|tool|>python
import sympy
print(70 / sympy.sqrt(71))
<|/tool|>
<|A|>\frac{70\sqrt{71}}{71}<|/A|><|endoftext|>
```

```record
stage: 6.11.4
lane: integer_numerator
seed: 250
source: sampler
tool: python
kind: value
tokens: 61
---
Rationalize integer-numerator $\frac{77}{\sqrt{79}}$
<|tool|>python
import sympy
print(77 / sympy.sqrt(79))
<|/tool|>
<|A|>\frac{77\sqrt{79}}{79}<|/A|><|endoftext|>
```

#### `unit_numerator` (`radical_diversity_a_6_11_4`)

Largest admitted record of seeds 1-400: seed 1, 56 tokens.

Records: seeds 1, 70 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 209; dropped by a predicate: 0.

```lane
stage: 6.11.4
lane: unit_numerator
tool: python
type: expr
read: \frac{\sqrt{$0}}{$1} => sqrt($0) / $1
op: evaluate(m1)
```

```record
stage: 6.11.4
lane: unit_numerator
seed: 1
source: sampler
tool: python
kind: value
tokens: 56
---
Rationalize unit-numerator $\frac{1}{\sqrt{61}}$
<|tool|>python
import sympy
print(1 / sympy.sqrt(61))
<|/tool|>
<|A|>\frac{\sqrt{61}}{61}<|/A|><|endoftext|>
```

```record
stage: 6.11.4
lane: unit_numerator
seed: 70
source: sampler
tool: python
kind: value
tokens: 56
---
Rationalize unit-numerator $\frac{1}{\sqrt{31}}$
<|tool|>python
import sympy
print(1 / sympy.sqrt(31))
<|/tool|>
<|A|>\frac{\sqrt{31}}{31}<|/A|><|endoftext|>
```

#### `conjugate_denominator` (`radical_diversity_b_6_11_4`)

Largest admitted record of seeds 1-400: seed 19, 81 tokens.

Records: seeds 1, 19 and 161 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 19: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 209; dropped by a predicate: 0.

```lane
stage: 6.11.4
lane: conjugate_denominator
tool: python
type: expr
read: \frac{$0($1-\sqrt{$2})}{$3} => $0 * ($1 - sqrt($2)) / $3
op: rationalize(m1)
```

```record
stage: 6.11.4
lane: conjugate_denominator
seed: 1
source: sampler
tool: python
kind: value
tokens: 80
---
Rationalize conjugate-denominator $\frac{13}{11 + \sqrt{61}}$
<|tool|>python
import sympy
print(sympy.radsimp(13 / (11 + sympy.sqrt(61))))
<|/tool|>
<|A|>\frac{13(11−\sqrt{61})}{60}<|/A|><|endoftext|>
```

```record
stage: 6.11.4
lane: conjugate_denominator
seed: 161
source: sampler
tool: python
kind: value
tokens: 80
---
Rationalize conjugate-denominator $\frac{29}{11 + \sqrt{39}}$
<|tool|>python
import sympy
print(sympy.radsimp(29 / (11 + sympy.sqrt(39))))
<|/tool|>
<|A|>\frac{29(11−\sqrt{39})}{82}<|/A|><|endoftext|>
```

```record
stage: 6.11.4
lane: conjugate_denominator
seed: 19
source: sampler
tool: python
kind: value
tokens: 81
---
Rationalize conjugate-denominator $\frac{21}{11 + \sqrt{14}}$
<|tool|>python
import sympy
print(sympy.radsimp(21 / (11 + sympy.sqrt(14))))
<|/tool|>
<|A|>\frac{21(11−\sqrt{14})}{107}<|/A|><|endoftext|>
```

#### `multiple_numerator` (`radical_diversity_b_6_11_4`)

Largest admitted record of seeds 1-400: seed 250, 58 tokens.

Records: seeds 5, 250 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 191; dropped by a predicate: 0.

```lane
stage: 6.11.4
lane: multiple_numerator
tool: python
type: expr
read: -\sqrt{$0} => -sqrt($0)
read: \sqrt{$0} => sqrt($0)
read: $0\sqrt{$1} => $0 * sqrt($1)
op: evaluate(m1)
```

```record
stage: 6.11.4
lane: multiple_numerator
seed: 5
source: sampler
tool: python
kind: value
tokens: 56
---
Rationalize multiple-numerator $\frac{925}{\sqrt{37}}$
<|tool|>python
import sympy
print(925 / sympy.sqrt(37))
<|/tool|>
<|A|>25\sqrt{37}<|/A|><|endoftext|>
```

```record
stage: 6.11.4
lane: multiple_numerator
seed: 250
source: sampler
tool: python
kind: value
tokens: 58
---
Rationalize multiple-numerator $\frac{1358}{\sqrt{97}}$
<|tool|>python
import sympy
print(1358 / sympy.sqrt(97))
<|/tool|>
<|A|>14\sqrt{97}<|/A|><|endoftext|>
```

## 6. Contract check

The program is the question's expression. The constant symbols are named in the question. No hidden choice; φ and ω are undefined (§8 B-1) but the answer does not depend on their values.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Say what φ and ω are, or use only π and e. | 6.11.1: φ in 97/400 and ω in 94/400 questions; neither is defined | does not block |
| B-2 | Use one cube-root notation in question and answer. | 6.11.2: `\sqrt[3]{…}` in 92 questions, `∛` in the 92 answers | does not block |
| B-3 | One radical notation per stage. The diversity lanes answer in LaTeX (`37\sqrt{57}`, `\frac{13(11-\sqrt{61})}{60}`) where the old lanes answer `2√5/5`, so one stage teaches two spellings of a radical. `read:` lines read both. | 6.11.2 seed 5 `\sqrt{78033}` → `37\sqrt{57}`; 6.11.4 seed 1 `\frac{13}{11 + \sqrt{61}}` → `\frac{13(11-\sqrt{61})}{60}` | does not block |
| B-4 | Audit item: `unit_numerator` (`\frac{1}{\sqrt{n}}` → `\frac{\sqrt{n}}{n}`) and `integer_numerator` (`\frac{a}{\sqrt{n}}` → `\frac{a\sqrt{n}}{n}`) answer with the question's numbers in a fixed pattern. They stay `record` under the precedent of 6.11.4 `rationalize` (`2/√5` → `2√5/5`, record); if the maintainer rules such rewrites a copy, both lanes and `rationalize` move to `beside` together. | 6.11.4 seed 1 `\frac{1}{\sqrt{61}}` → `\frac{\sqrt{61}}{61}`; seed 5 `\frac{70}{\sqrt{71}}` → `\frac{70\sqrt{71}}{71}` | does not block |

## 9. Conventions

- ω is a free `sympy.symbols('ω')`; φ is `sympy.GoldenRatio`. Rejected: a numeric value for ω, which the question does not give.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- W2A (2026-09-28) checked every diversity lane block with a scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/w2a/verify.py`, not committed): every draw of seeds 1-1200 through the block's predicates, `emit.emit` (the admission fill and static checks), the body run in-process, and the typed comparator. Result: 12 record lane blocks of 6.11.2-6.11.4, 7,200 draws, 0 dropped by a predicate, 7,200 filled, emitted, run and compared, 0 mismatches, 0 fill errors. Each beside block was checked the same way on its corrected question(s). The W2A admission runs are in `/tmp/claude-1000/b26/gates/W2A.md`.
- W2A judged the diversity lanes from their draws and the generator source; the `none` and `beside` calls are the maintainer-audit items in the same classes as L6A's (constant answers, copies, DUPLICATE stages).
- Beside records are design exemplars. No sibling generator exists, so no generator emits their bytes.
- The review-only rules of STYLE.md §10 (shortest faithful form, §9) were read by hand, not checked by a tool.
- Admission (`admission admit --bands 6-6 --tools python`, this file's stages, run with all seven L6A files and quadratic.md): seeds 1-400: admitted 1600; held-out seeds 401-1200: admitted 3200. No family-side reject in either run; `check_leaf.py` prints LEAF OK on both.
