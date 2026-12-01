# Trace family: algebra.advanced inequalities and absolute value (band 6)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L6A); the lanes of the diversity generators added at v2.3 (2026-09-28, lane leaf W2A). `lint_records.py --jobs 2` over the seven L6A band-6 files and quadratic.md: SUMMARY PASS (v2 rules), 126 admissible records pass, 49 beside exemplars pass, 0 violations (2026-09-27).

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6A (bands 2-6 wave, band 6 part A). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

This family answers with **a solution set** of one variable: a half-line (6.12.1), two roots (6.12.2) or an interval or a union of two half-lines (6.12.3). The program builds the relation in sympy and prints `.as_set()`; see §9 for how an interval is printed.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 6.12.1 | Linear inequality | `alg_inequality_linear` (algebra/algebra_advanced.py:1993) | `ax + b < c`, sign flip when a < 0 |
| 6.12.2 | Absolute value equation | `alg_absval_eq` (algebra/algebra_advanced.py:2111) | `abs(ax + b) = c`, two roots |
| 6.12.3 | Absolute value inequality | `alg_absval_ineq` (algebra/algebra_advanced.py:2199) | `abs(x + b) < c` (an interval) or `> c` (a union) |

`algebra/algebra_advanced.py` registers 25 band-6 substages. They are split over five family files by the shape of the tool program: [algebra-advanced-polynomials.md](algebra-advanced-polynomials.md) (6.1.4, 6.1.5, 6.4.1-6.4.3), [algebra-advanced-rational.md](algebra-advanced-rational.md) (6.7.1-6.8.3), [algebra-advanced-exponents-logs.md](algebra-advanced-exponents-logs.md) (6.9.1-6.10.3), [algebra-advanced-radicals.md](algebra-advanced-radicals.md) (6.11.1-6.11.4) and [algebra-advanced-inequalities.md](algebra-advanced-inequalities.md) (6.12.1-6.12.3). Each coverage block lists its `stages:`.

6.12.1 also registers two diversity generators, `linear_ineq_diversity_6_12_1` and `linear_ineq_diversity_b_6_12_1` (algebra/inequalities.py:248, :426; four lanes each), and 6.12.2 and 6.12.3 register `abs_value_diversity_a_<id>` and `abs_value_diversity_b_<id>` (class `_Stage6AbsoluteValueDiversityGenerator`, algebra/absolute_value.py:253, registered at :556; four and three lanes each). Training assigns each sample a generator by `rng.choice(GeneratorRegistry.for_stage(stage))` (`datasets/shard_manager.py`), and the tool path, the linter and admission draw every generator too (STYLE.md §6.5). Until 2026-09-27 the tool path drew only the first registered name, and this file said so; that was a tool bug, not training's behaviour. A substage has one coverage block, in the file of its generator 0's module (L77), so the diversity lanes are in the coverage block below, and their lane blocks follow each substage's own lane in §5. Every diversity question names its lane in prose (`Solve inequality-divide-negative-flip $\frac{x}{-4} < 52$`), and every diversity answer is LaTeX (`x \geq −311`, `x = 94 \text{ or } x = −94`) where the old lanes write `≥` and a comma (§8 B-5).

Coverage (every lane of every generator the substage registers, over seeds 1-400, STYLE.md §6.5):

```coverage
module: algebra/algebra_advanced.py
stages: 6.12.1 6.12.2 6.12.3
stage | lane | tool | status | note
6.12.1 | inequality_linear | python | record |
6.12.1 | add_shift | python | record |
6.12.1 | fraction_coefficient | python | record |
6.12.1 | multiply_negative_flip | python | record |
6.12.1 | multiply_positive | python | record |
6.12.1 | decimal_coefficient | python | record |
6.12.1 | divide_negative_flip | python | record |
6.12.1 | divide_positive | python | record |
6.12.1 | subtract_shift | python | record |
6.12.2 | absval_eq | python | record | degenerate: a bare variable inside the absolute value, the answer is `c, −c`, 175/400 draws of seeds 1-400 (378/800 of 401-1200) (§8 B-1)
6.12.2 | decimal_center | python | record |
6.12.2 | integer_center | python | record |
6.12.2 | minus_one_coefficient | python | record |
6.12.2 | zero_radius | python | none | §8 B-3: copy, `abs(x − c) = 0` answers `x = c`, the question's number (310/310 draws of seeds 1-1200); these are the degenerate draws of the other lanes, no sibling fixes them (STYLE §6.2)
6.12.2 | center_zero | python | none | §8 B-3: copy, `abs(x) = c` answers `x = c or x = −c`, the question's number and its negative (310/310 draws of seeds 1-1200); these are the degenerate draws of the other lanes, no sibling fixes them (STYLE §6.2)
6.12.2 | fraction_center | python | record |
6.12.2 | negative_center | python | record |
6.12.2 | scaled_coefficient | python | record |
6.12.3 | absval_ineq | python | record | the DSL answer writes a union with a comma, `x < 3, x > 9` (§8 B-2)
6.12.3 | geq_shift | python | record |
6.12.3 | leq_shift | python | record |
6.12.3 | less_than_center_zero | python | none | §8 B-4: copy, `abs(x) < c` answers `−c < x < c`, the question's number and its negative (414/414 draws of seeds 1-1200); these are the degenerate draws of the other lanes, no sibling fixes them (STYLE §6.2)
6.12.3 | greater_than_center_zero | python | none | §8 B-4: copy, `abs(x) > c` answers `x < −c or x > c`, the question's number and its negative (389/389 draws of seeds 1-1200); these are the degenerate draws of the other lanes, no sibling fixes them (STYLE §6.2)
6.12.3 | greater_than_shift | python | record |
6.12.3 | less_than_shift | python | record |
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 6.12.3 --seeds 1`:

```text
===== seed 1  tokens 87  answer '−4 < x < 2'
Find the root of $|x + 1| < 3$?
<|S|>
<|0|> $|x + 1| < 3$
<|1|> $−3 < x + 1 < 3$
<|2|> $−3 − 1 < x < 3 − 1$
<|3|> $−4 < x < 2$
<|/S|>
<|A|>
−4 < x < 2
<|/A|>
```

## 4. Instance and IR

```text
facts:     a, b, c of the linear or absolute-value relation (int)
relations: the relation over one real variable
query:     the solution set
answer_type: interval (6.12.1, 6.12.3), set (6.12.2)
```

Comparator types `tuple` (a half-line or interval as `(left, right, left_open, right_open)`), `list` (a union, as a list of those tuples) and `set` (6.12.2). `read:` lines map each DSL answer form to that tuple. Values at algebra_advanced.py:2009-2290.

**Sweep.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l6a/gen.py`, not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its predicates to every draw of seeds 1-1200, filled every kept draw with `lane_spec.fill_python`, emitted it with `tool_records.emit.emit`, ran the body, and compared the output with the guess through `tool_records.comparator`. Result: 3 lane blocks over 3 record lanes, 3600 draws, 553 dropped by a predicate, 3047 filled, emitted, run and compared, 0 mismatches, 0 fill errors. No beside lanes.

## 5. Tool records

6.12.1 and 6.12.3 print `(L REL R).as_set().args` (an interval) or a list of the args of each union part. 6.12.2 prints `sympy.Eq(abs(L), c).as_set()`, a finite set.

### Substage 6.12.1

Largest admitted record of seeds 1-400: seed 132, 81 tokens.

Records: seeds 1, 132 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.12.1
lane: inequality_linear
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.1
lane: inequality_linear
seed: 1
source: sampler
tool: python
kind: value
tokens: 76
---
Find the root of $3x − 16 > −37$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(3 * x - 16 > -37, x, relational=False))
<|/tool|>
<|A|>x > −7<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: inequality_linear
seed: 132
source: sampler
tool: python
kind: value
tokens: 81
---
Work out the solution to $−7x − 17 < −108$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(-7 * x - 17 < -108, x, relational=False))
<|/tool|>
<|A|>x > 13<|/A|><|endoftext|>
```

#### `add_shift` (`linear_ineq_diversity_6_12_1`)

Largest admitted record of seeds 1-400: seed 246, 86 tokens.

Records: seeds 2, 160 and 246 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 246: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 109; dropped by a predicate: 0.

```lane
stage: 6.12.1
lane: add_shift
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.1
lane: add_shift
seed: 2
source: sampler
tool: python
kind: value
tokens: 66
---
Solve inequality-add-shift $x + 87 < -260$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((x + 87 < -260).as_set())
<|/tool|>
<|A|>x < −347<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: add_shift
seed: 160
source: sampler
tool: python
kind: value
tokens: 73
---
Solve inequality-add-shift $x + 410 \leq -642$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((x + 410 <= -642).as_set())
<|/tool|>
<|A|>x \leq −1052<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: add_shift
seed: 246
source: sampler
tool: python
kind: value
tokens: 86
---
Solve inequality-add-shift $x + 738 \geq -269$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(x + 738 >= -269, x, relational=False))
<|/tool|>
<|A|>x \geq −1007<|/A|><|endoftext|>
```

#### `fraction_coefficient` (`linear_ineq_diversity_6_12_1`)

Largest admitted record of seeds 1-400: seed 251, 98 tokens.

Records: seeds 9, 251 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.12.1
lane: fraction_coefficient
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.1
lane: fraction_coefficient
seed: 9
source: sampler
tool: python
kind: value
tokens: 94
---
Solve inequality-fraction-coefficient $\frac{6}{5}x \leq -312$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Rational(6, 5) * x <= -312, x, relational=False))
<|/tool|>
<|A|>x \leq −260<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: fraction_coefficient
seed: 251
source: sampler
tool: python
kind: value
tokens: 98
---
Solve inequality-fraction-coefficient $\frac{11}{12}x \geq 187$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Rational(11, 12) * x >= 187, x, relational=False))
<|/tool|>
<|A|>x \geq 204<|/A|><|endoftext|>
```

#### `multiply_negative_flip` (`linear_ineq_diversity_6_12_1`)

Largest admitted record of seeds 1-400: seed 5, 87 tokens.

Records: seeds 5, 16 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.12.1
lane: multiply_negative_flip
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.1
lane: multiply_negative_flip
seed: 5
source: sampler
tool: python
kind: value
tokens: 87
---
Solve inequality-multiply-negative-flip $-90x \leq -83790$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(-90 * x <= -83790, x, relational=False))
<|/tool|>
<|A|>x \geq 931<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: multiply_negative_flip
seed: 16
source: sampler
tool: python
kind: value
tokens: 86
---
Solve inequality-multiply-negative-flip $-63x \geq 26208$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(-63 * x >= 26208, x, sympy.S.Reals))
<|/tool|>
<|A|>x \leq −416<|/A|><|endoftext|>
```

#### `multiply_positive` (`linear_ineq_diversity_6_12_1`)

Largest admitted record of seeds 1-400: seed 20, 84 tokens.

Records: seeds 1, 8 and 20 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 20: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 100; dropped by a predicate: 0.

```lane
stage: 6.12.1
lane: multiply_positive
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.1
lane: multiply_positive
seed: 1
source: sampler
tool: python
kind: value
tokens: 67
---
Solve inequality-multiply-positive $34x < -25772$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((34 * x < -25772).as_set())
<|/tool|>
<|A|>x < −758<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: multiply_positive
seed: 8
source: sampler
tool: python
kind: value
tokens: 83
---
Solve inequality-multiply-positive $50x \leq -37050$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(50 * x <= -37050, x, sympy.S.Reals))
<|/tool|>
<|A|>x \leq −741<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: multiply_positive
seed: 20
source: sampler
tool: python
kind: value
tokens: 84
---
Solve inequality-multiply-positive $88x \leq 26576$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(88 * x <= 26576, x, relational=False))
<|/tool|>
<|A|>x \leq 302<|/A|><|endoftext|>
```

#### `decimal_coefficient` (`linear_ineq_diversity_b_6_12_1`)

Largest admitted record of seeds 1-400: seed 11, 90 tokens.

Records: seeds 9, 11 and 250 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 11: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.12.1
lane: decimal_coefficient
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.1
lane: decimal_coefficient
seed: 9
source: sampler
tool: python
kind: value
tokens: 89
---
Solve inequality-decimal-coefficient $0.5x \leq -320$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Rational('0.5') * x <= -320, x, sympy.S.Reals))
<|/tool|>
<|A|>x \leq −640<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: decimal_coefficient
seed: 250
source: sampler
tool: python
kind: value
tokens: 77
---
Solve inequality-decimal-coefficient $0.3x \geq 132$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((sympy.Rational('0.3') * x >= 132).as_set())
<|/tool|>
<|A|>x \geq 440<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: decimal_coefficient
seed: 11
source: sampler
tool: python
kind: value
tokens: 90
---
Solve inequality-decimal-coefficient $0.8x \geq 248$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Rational('0.8') * x >= 248, x, relational=False))
<|/tool|>
<|A|>x \geq 310<|/A|><|endoftext|>
```

#### `divide_negative_flip` (`linear_ineq_diversity_b_6_12_1`)

Largest admitted record of seeds 1-400: seed 13, 87 tokens.

Records: seeds 5, 13 and 16 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 13: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.12.1
lane: divide_negative_flip
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.1
lane: divide_negative_flip
seed: 5
source: sampler
tool: python
kind: value
tokens: 74
---
Solve inequality-divide-negative-flip $\frac{x}{-90} \leq 90$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((x / -90 <= 90).as_set())
<|/tool|>
<|A|>x \geq −8100<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: divide_negative_flip
seed: 16
source: sampler
tool: python
kind: value
tokens: 86
---
Solve inequality-divide-negative-flip $\frac{x}{-63} \geq -27$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(x / -63 >= -27, x, sympy.S.Reals))
<|/tool|>
<|A|>x \leq 1701<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: divide_negative_flip
seed: 13
source: sampler
tool: python
kind: value
tokens: 87
---
Solve inequality-divide-negative-flip $\frac{x}{-89} \leq 76$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(x / -89 <= 76, x, relational=False))
<|/tool|>
<|A|>x \geq −6764<|/A|><|endoftext|>
```

#### `divide_positive` (`linear_ineq_diversity_b_6_12_1`)

Largest admitted record of seeds 1-400: seed 79, 84 tokens.

Records: seeds 1, 8 and 79 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 79: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 100; dropped by a predicate: 0.

```lane
stage: 6.12.1
lane: divide_positive
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.1
lane: divide_positive
seed: 1
source: sampler
tool: python
kind: value
tokens: 67
---
Solve inequality-divide-positive $\frac{x}{34} < -69$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((x / 34 < -69).as_set())
<|/tool|>
<|A|>x < −2346<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: divide_positive
seed: 8
source: sampler
tool: python
kind: value
tokens: 83
---
Solve inequality-divide-positive $\frac{x}{50} \leq -67$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(x / 50 <= -67, x, sympy.S.Reals))
<|/tool|>
<|A|>x \leq −3350<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: divide_positive
seed: 79
source: sampler
tool: python
kind: value
tokens: 84
---
Solve inequality-divide-positive $\frac{x}{46} \geq 53$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(x / 46 >= 53, x, relational=False))
<|/tool|>
<|A|>x \geq 2438<|/A|><|endoftext|>
```

#### `subtract_shift` (`linear_ineq_diversity_b_6_12_1`)

Largest admitted record of seeds 1-400: seed 43, 87 tokens.

Records: seeds 2, 29, 43 and 160 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seeds 29, 43: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 109; dropped by a predicate: 0.

```lane
stage: 6.12.1
lane: subtract_shift
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.1
lane: subtract_shift
seed: 2
source: sampler
tool: python
kind: value
tokens: 79
---
Solve inequality-subtract-shift $x - 87 < -260$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(x - 87 < -260, x, sympy.S.Reals))
<|/tool|>
<|A|>x < −173<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: subtract_shift
seed: 160
source: sampler
tool: python
kind: value
tokens: 85
---
Solve inequality-subtract-shift $x - 410 \leq -642$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(x - 410 <= -642, x, sympy.S.Reals))
<|/tool|>
<|A|>x \leq −232<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: subtract_shift
seed: 29
source: sampler
tool: python
kind: value
tokens: 86
---
Solve inequality-subtract-shift $x - 613 \leq 731$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(x - 613 <= 731, x, sympy.S.Reals))
<|/tool|>
<|A|>x \leq 1344<|/A|><|endoftext|>
```

```record
stage: 6.12.1
lane: subtract_shift
seed: 43
source: sampler
tool: python
kind: value
tokens: 87
---
Solve inequality-subtract-shift $x - 713 \leq 562$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(x - 713 <= 562, x, relational=False))
<|/tool|>
<|A|>x \leq 1275<|/A|><|endoftext|>
```

### Substage 6.12.2

Largest admitted record of seeds 1-400: seed 189, 91 tokens.

Records: seeds 1, 189 (the first admitted seed of each lane, and the largest). Admitted draws of seeds 1-400: 225; dropped by a predicate: 175.

```lane
stage: 6.12.2
lane: absval_eq
tool: python
type: set
degenerate: search(r'\$\|[a-z]\| = ', q)
op: solution_set(m1, v1)
```

```record
stage: 6.12.2
lane: absval_eq
seed: 1
source: sampler
tool: python
kind: value
tokens: 90
---
Find the root of $|2x + 14| = 10$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(2 * x + 14), 10), x, sympy.S.Reals))
<|/tool|>
<|A|>−2, −12<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: absval_eq
seed: 189
source: sampler
tool: python
kind: value
tokens: 91
---
Find the root of $|4x + 62| = 14$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(4 * x + 62), 14), x, sympy.S.Reals))
<|/tool|>
<|A|>−12, −19<|/A|><|endoftext|>
```

#### `decimal_center` (`abs_value_diversity_a_6_12_2`)

The answer is two decimal numerals (`x = 640.1 \text{ or } x = 585.3`). maintainer
ruled on 2026-10-05 that the print is the most natural print of a two-decimal
answer (W-SM's choice): `print(c - r, c + r)` in `Decimal`, which writes the
two numerals on one line, ascending (`585.3 640.1`). Every one-argument print
of two Decimals writes their repr (`[Decimal('585.3'), Decimal('640.1')]`,
N-30) or a fraction (`{5853/10, 6401/10}`, N-61), so this is the one print a
strong Python user writes for "the two solutions" (DESIGN-GUIDE N-114,
STYLE §4.4). Decimal arithmetic keeps the question's one place, which is the
DSL's scale on 94 of 94 draws (`918.2 + 87.8` prints `1006.0`). The op is
`decimal_abs_roots(m1)` (`ops/arith.py`); the comparator type `decimals`
reads the line as numerals and compares them with the DSL's as a set, each
with its scale.

Largest admitted record of seeds 1-400: seed 11, 99 tokens.

Records: seeds 9, 11 and 250 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 11: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.12.2
lane: decimal_center
tool: python
type: decimals
read: x = $0 \text{ or } x = $1 => $0 $1
op: decimal_abs_roots(m1)
```

```record
stage: 6.12.2
lane: decimal_center
seed: 9
source: sampler
tool: python
kind: value
tokens: 98
---
Solve absolute-equation-decimal-center $|x - 612.7| = 27.4$
<|tool|>python
from decimal import Decimal
print(Decimal('612.7') - Decimal('27.4'), Decimal('612.7') + Decimal('27.4'))
<|/tool|>
<|A|>x = 640.1 \text{ or } x = 585.3<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: decimal_center
seed: 250
source: sampler
tool: python
kind: value
tokens: 98
---
Solve absolute-equation-decimal-center $|x - 659.4| = 95.6$
<|tool|>python
from decimal import Decimal
print(Decimal('659.4') - Decimal('95.6'), Decimal('659.4') + Decimal('95.6'))
<|/tool|>
<|A|>x = 755.0 \text{ or } x = 563.8<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: decimal_center
seed: 11
source: sampler
tool: python
kind: value
tokens: 99
---
Solve absolute-equation-decimal-center $|x - 918.2| = 87.8$
<|tool|>python
from decimal import Decimal
print(Decimal('918.2') - Decimal('87.8'), Decimal('918.2') + Decimal('87.8'))
<|/tool|>
<|A|>x = 1006.0 \text{ or } x = 830.4<|/A|><|endoftext|>
```

#### `integer_center` (`abs_value_diversity_a_6_12_2`)

Largest admitted record of seeds 1-400: seed 1, 105 tokens.

Records: seeds 1, 95 and 161 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 95: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 100; dropped by a predicate: 0.

```lane
stage: 6.12.2
lane: integer_center
tool: python
type: set
read: x = $0 \text{ or } x = $1 => {$0, $1}
read: x = $0 => {$0}
op: solution_set(m1, v1)
```

```record
stage: 6.12.2
lane: integer_center
seed: 1
source: sampler
tool: python
kind: value
tokens: 105
---
Solve absolute-equation-integer-center $|x - 583| = 98$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(x - 583), 98), x, sympy.S.Reals))
<|/tool|>
<|A|>x = 681 \text{ or } x = 485<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: integer_center
seed: 161
source: sampler
tool: python
kind: value
tokens: 105
---
Solve absolute-equation-integer-center $|x - 564| = 22$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(x - 564), 22), x, sympy.S.Reals))
<|/tool|>
<|A|>x = 586 \text{ or } x = 542<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: integer_center
seed: 95
source: sampler
tool: python
kind: value
tokens: 94
---
Solve absolute-equation-integer-center $|x - 970| = 64$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(sympy.Abs(x - 970), 64).as_set())
<|/tool|>
<|A|>x = 1034 \text{ or } x = 906<|/A|><|endoftext|>
```

#### `minus_one_coefficient` (`abs_value_diversity_a_6_12_2`)

Largest admitted record of seeds 1-400: seed 5, 108 tokens.

Records: seeds 5, 71 and 170 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 170: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.12.2
lane: minus_one_coefficient
tool: python
type: set
read: x = $0 \text{ or } x = $1 => {$0, $1}
read: x = $0 => {$0}
op: solution_set(m1, v1)
```

```record
stage: 6.12.2
lane: minus_one_coefficient
seed: 5
source: sampler
tool: python
kind: value
tokens: 108
---
Solve absolute-equation-minus-one-coefficient $|-x + 760| = 46$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(-x + 760), 46), x, sympy.S.Reals))
<|/tool|>
<|A|>x = 806 \text{ or } x = 714<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: minus_one_coefficient
seed: 71
source: sampler
tool: python
kind: value
tokens: 96
---
Solve absolute-equation-minus-one-coefficient $|-x + 521| = 80$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(sympy.Abs(-x + 521), 80).as_set())
<|/tool|>
<|A|>x = 601 \text{ or } x = 441<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: minus_one_coefficient
seed: 170
source: sampler
tool: python
kind: value
tokens: 97
---
Solve absolute-equation-minus-one-coefficient $|-x + 932| = 76$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(sympy.Abs(-x + 932), 76).as_set())
<|/tool|>
<|A|>x = 1008 \text{ or } x = 856<|/A|><|endoftext|>
```

#### `zero_radius` (`abs_value_diversity_a_6_12_2`), none

`zero_radius` is `none`: §8 B-3: copy, `abs(x − c) = 0` answers `x = c`, the question's number (310/310 draws of seeds 1-1200); these are the degenerate draws of the other lanes, no sibling fixes them (STYLE §6.2).

#### `center_zero` (`abs_value_diversity_b_6_12_2`), none

`center_zero` is `none`: §8 B-3: copy, `abs(x) = c` answers `x = c or x = −c`, the question's number and its negative (310/310 draws of seeds 1-1200); these are the degenerate draws of the other lanes, no sibling fixes them (STYLE §6.2).

#### `fraction_center` (`abs_value_diversity_b_6_12_2`)

Largest admitted record of seeds 1-400: seed 205, 132 tokens.

Records: seeds 9, 99, 205 and 250 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seeds 99, 205: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 94; dropped by a predicate: 0.

```lane
stage: 6.12.2
lane: fraction_center
tool: python
type: set
read: x = $0 \text{ or } x = $1 => {$0, $1}
read: x = $0 => {$0}
op: solution_set(m1, v1)
```

```record
stage: 6.12.2
lane: fraction_center
seed: 9
source: sampler
tool: python
kind: value
tokens: 125
---
Solve absolute-equation-fraction-center $|x - 35/7| = 18/7$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(x - sympy.Rational(35, 7)), sympy.Rational(18, 7)), x, sympy.S.Reals))
<|/tool|>
<|A|>x = 53/7 \text{ or } x = 17/7<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: fraction_center
seed: 250
source: sampler
tool: python
kind: value
tokens: 119
---
Solve absolute-equation-fraction-center $|x - 21/11| = 72/11$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(sympy.Abs(x - sympy.Rational(21, 11)), sympy.Rational(72, 11)).as_set())
<|/tool|>
<|A|>x = 93/11 \text{ or } x = −51/11<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: fraction_center
seed: 99
source: sampler
tool: python
kind: value
tokens: 120
---
Solve absolute-equation-fraction-center $|x - 26/11| = 77/11$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(sympy.Abs(x - sympy.Rational(26, 11)), sympy.Rational(77, 11)).as_set())
<|/tool|>
<|A|>x = 103/11 \text{ or } x = −51/11<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: fraction_center
seed: 205
source: sampler
tool: python
kind: value
tokens: 132
---
Solve absolute-equation-fraction-center $|x - 93/11| = 13/11$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(x - sympy.Rational(93, 11)), sympy.Rational(13, 11)), x, sympy.S.Reals))
<|/tool|>
<|A|>x = 106/11 \text{ or } x = 80/11<|/A|><|endoftext|>
```

#### `negative_center` (`abs_value_diversity_b_6_12_2`)

Largest admitted record of seeds 1-400: seed 95, 106 tokens.

Records: seeds 1, 95 and 161 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 95: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 100; dropped by a predicate: 0.

```lane
stage: 6.12.2
lane: negative_center
tool: python
type: set
read: x = $0 \text{ or } x = $1 => {$0, $1}
read: x = $0 => {$0}
op: solution_set(m1, v1)
```

```record
stage: 6.12.2
lane: negative_center
seed: 1
source: sampler
tool: python
kind: value
tokens: 105
---
Solve absolute-equation-negative-center $|x + 583| = 98$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(x + 583), 98), x, sympy.S.Reals))
<|/tool|>
<|A|>x = −485 \text{ or } x = −681<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: negative_center
seed: 161
source: sampler
tool: python
kind: value
tokens: 105
---
Solve absolute-equation-negative-center $|x + 564| = 22$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(x + 564), 22), x, sympy.S.Reals))
<|/tool|>
<|A|>x = −542 \text{ or } x = −586<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: negative_center
seed: 95
source: sampler
tool: python
kind: value
tokens: 106
---
Solve absolute-equation-negative-center $|x + 970| = 64$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(x + 970), 64), x, sympy.S.Reals))
<|/tool|>
<|A|>x = −906 \text{ or } x = −1034<|/A|><|endoftext|>
```

#### `scaled_coefficient` (`abs_value_diversity_b_6_12_2`)

Largest admitted record of seeds 1-400: seed 299, 114 tokens.

Records: seeds 5, 299 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 97; dropped by a predicate: 0.

```lane
stage: 6.12.2
lane: scaled_coefficient
tool: python
type: set
read: x = $0 \text{ or } x = $1 => {$0, $1}
read: x = $0 => {$0}
op: solution_set(m1, v1)
```

```record
stage: 6.12.2
lane: scaled_coefficient
seed: 5
source: sampler
tool: python
kind: value
tokens: 98
---
Solve absolute-equation-scaled-coefficient $|7x - 623| = 336$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(sympy.Abs(7 * x - 623), 336).as_set())
<|/tool|>
<|A|>x = 137 \text{ or } x = 41<|/A|><|endoftext|>
```

```record
stage: 6.12.2
lane: scaled_coefficient
seed: 299
source: sampler
tool: python
kind: value
tokens: 114
---
Solve absolute-equation-scaled-coefficient $|11x - 1023| = 143$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(sympy.Abs(11 * x - 1023), 143), x, sympy.S.Reals))
<|/tool|>
<|A|>x = 106 \text{ or } x = 80<|/A|><|endoftext|>
```

### Substage 6.12.3

Largest admitted record of seeds 1-400: seed 244, 87 tokens.

Records: seeds 1, 179, 244 and 369 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seeds 179, 244: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 400; dropped by a predicate: 0.

```lane
stage: 6.12.3
lane: absval_ineq
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.3
lane: absval_ineq
seed: 1
source: sampler
tool: python
kind: value
tokens: 67
---
Find the root of $|x + 1| < 3$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((sympy.Abs(x + 1) < 3).as_set())
<|/tool|>
<|A|>−4 < x < 2<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: absval_ineq
seed: 369
source: sampler
tool: python
kind: value
tokens: 86
---
Find all solutions to $|x − 1| > 11$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Abs(x - 1) > 11, x, relational=False))
<|/tool|>
<|A|>x < −10, x > 12<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: absval_ineq
seed: 179
source: sampler
tool: python
kind: value
tokens: 74
---
Solve for the unknown in $|x − 7| ≥ 10$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((sympy.Abs(x - 7) >= 10).as_set())
<|/tool|>
<|A|>x ≤ −3, x ≥ 17<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: absval_ineq
seed: 244
source: sampler
tool: python
kind: value
tokens: 87
---
Solve for the unknown in $|x + 5| > 11$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Abs(x + 5) > 11, x, relational=False))
<|/tool|>
<|A|>x < −16, x > 6<|/A|><|endoftext|>
```

#### `geq_shift` (`abs_value_diversity_a_6_12_3`)

Largest admitted record of seeds 1-400: seed 323, 109 tokens.

Records: seeds 5, 161, 263 and 323 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seeds 263, 323: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 120; dropped by a predicate: 0.

```lane
stage: 6.12.3
lane: geq_shift
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.3
lane: geq_shift
seed: 5
source: sampler
tool: python
kind: value
tokens: 108
---
Solve absolute-inequality-geq-shift $|x - 262| \geq 95$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Abs(x - 262) >= 95, x, relational=False))
<|/tool|>
<|A|>x \leq 167 \text{ or } x \geq 357<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: geq_shift
seed: 161
source: sampler
tool: python
kind: value
tokens: 95
---
Solve absolute-inequality-geq-shift $|x - 210| \geq 71$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((sympy.Abs(x - 210) >= 71).as_set())
<|/tool|>
<|A|>x \leq 139 \text{ or } x \geq 281<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: geq_shift
seed: 263
source: sampler
tool: python
kind: value
tokens: 108
---
Solve absolute-inequality-geq-shift $|x - 909| \geq 97$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Abs(x - 909) >= 97, x, sympy.S.Reals))
<|/tool|>
<|A|>x \leq 812 \text{ or } x \geq 1006<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: geq_shift
seed: 323
source: sampler
tool: python
kind: value
tokens: 109
---
Solve absolute-inequality-geq-shift $|x - 917| \geq 93$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Abs(x - 917) >= 93, x, relational=False))
<|/tool|>
<|A|>x \leq 824 \text{ or } x \geq 1010<|/A|><|endoftext|>
```

#### `leq_shift` (`abs_value_diversity_a_6_12_3`)

Largest admitted record of seeds 1-400: seed 306, 102 tokens.

Records: seeds 7, 88, 250 and 306 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seeds 88, 306: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 131; dropped by a predicate: 0.

```lane
stage: 6.12.3
lane: leq_shift
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.3
lane: leq_shift
seed: 7
source: sampler
tool: python
kind: value
tokens: 88
---
Solve absolute-inequality-leq-shift $|x - 971| \leq 20$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((sympy.Abs(x - 971) <= 20).as_set())
<|/tool|>
<|A|>951 \leq x \leq 991<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: leq_shift
seed: 250
source: sampler
tool: python
kind: value
tokens: 88
---
Solve absolute-inequality-leq-shift $|x - 412| \leq 21$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((sympy.Abs(x - 412) <= 21).as_set())
<|/tool|>
<|A|>391 \leq x \leq 433<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: leq_shift
seed: 88
source: sampler
tool: python
kind: value
tokens: 89
---
Solve absolute-inequality-leq-shift $|x - 998| \leq 25$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((sympy.Abs(x - 998) <= 25).as_set())
<|/tool|>
<|A|>973 \leq x \leq 1023<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: leq_shift
seed: 306
source: sampler
tool: python
kind: value
tokens: 102
---
Solve absolute-inequality-leq-shift $|x - 939| \leq 68$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Abs(x - 939) <= 68, x, relational=False))
<|/tool|>
<|A|>871 \leq x \leq 1007<|/A|><|endoftext|>
```

#### `less_than_center_zero` (`abs_value_diversity_a_6_12_3`), none

`less_than_center_zero` is `none`: §8 B-4: copy, `abs(x) < c` answers `−c < x < c`, the question's number and its negative (414/414 draws of seeds 1-1200); these are the degenerate draws of the other lanes, no sibling fixes them (STYLE §6.2).

#### `greater_than_center_zero` (`abs_value_diversity_b_6_12_3`), none

`greater_than_center_zero` is `none`: §8 B-4: copy, `abs(x) > c` answers `x < −c or x > c`, the question's number and its negative (389/389 draws of seeds 1-1200); these are the degenerate draws of the other lanes, no sibling fixes them (STYLE §6.2).

#### `greater_than_shift` (`abs_value_diversity_b_6_12_3`)

Largest admitted record of seeds 1-400: seed 88, 104 tokens.

Records: seeds 7, 88 and 250 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 88: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 131; dropped by a predicate: 0.

```lane
stage: 6.12.3
lane: greater_than_shift
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.3
lane: greater_than_shift
seed: 7
source: sampler
tool: python
kind: value
tokens: 103
---
Solve absolute-inequality-greater-than-shift $|x - 971| > 20$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Abs(x - 971) > 20, x, relational=False))
<|/tool|>
<|A|>x < 951 \text{ or } x > 991<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: greater_than_shift
seed: 250
source: sampler
tool: python
kind: value
tokens: 102
---
Solve absolute-inequality-greater-than-shift $|x - 412| > 21$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Abs(x - 412) > 21, x, sympy.S.Reals))
<|/tool|>
<|A|>x < 391 \text{ or } x > 433<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: greater_than_shift
seed: 88
source: sampler
tool: python
kind: value
tokens: 104
---
Solve absolute-inequality-greater-than-shift $|x - 998| > 25$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Abs(x - 998) > 25, x, relational=False))
<|/tool|>
<|A|>x < 973 \text{ or } x > 1023<|/A|><|endoftext|>
```

#### `less_than_shift` (`abs_value_diversity_b_6_12_3`)

Largest admitted record of seeds 1-400: seed 231, 97 tokens.

Records: seeds 1, 55, 70 and 231 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seeds 55, 231: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 149; dropped by a predicate: 0.

```lane
stage: 6.12.3
lane: less_than_shift
tool: python
op: solve_inequality(m1, v1)
```

```record
stage: 6.12.3
lane: less_than_shift
seed: 1
source: sampler
tool: python
kind: value
tokens: 95
---
Solve absolute-inequality-less-than-shift $|x - 583| < 98$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Abs(x - 583) < 98, x, sympy.S.Reals))
<|/tool|>
<|A|>485 < x < 681<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: less_than_shift
seed: 70
source: sampler
tool: python
kind: value
tokens: 96
---
Solve absolute-inequality-less-than-shift $|x - 302| < 90$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Abs(x - 302) < 90, x, relational=False))
<|/tool|>
<|A|>212 < x < 392<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: less_than_shift
seed: 55
source: sampler
tool: python
kind: value
tokens: 84
---
Solve absolute-inequality-less-than-shift $|x - 974| < 26$
<|tool|>python
import sympy
x = sympy.symbols('x')
print((sympy.Abs(x - 974) < 26).as_set())
<|/tool|>
<|A|>948 < x < 1000<|/A|><|endoftext|>
```

```record
stage: 6.12.3
lane: less_than_shift
seed: 231
source: sampler
tool: python
kind: value
tokens: 97
---
Solve absolute-inequality-less-than-shift $|x - 986| < 17$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solve_univariate_inequality(sympy.Abs(x - 986) < 17, x, relational=False))
<|/tool|>
<|A|>969 < x < 1003<|/A|><|endoftext|>
```

## 6. Contract check

The relation symbol is in the question and selects the program alternative (a `>` in 6.12.3 prints a union list). No hidden choice.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Never draw a bare variable inside the absolute value, `abs(x) = c` (the answer is `c, −c`). | 175/400 draws of seeds 1-400 | does not block |
| B-2 | Write a union with `or` (as 6.12.5 does), not a comma. | 6.12.3: 190/400 answers, seed 2 `x < 3, x > 9` | does not block |
| B-3 | Retire the 6.12.2 diversity lanes `center_zero` (`abs(x) = c` → `x = c or x = −c`) and `zero_radius` (`abs(x − c) = 0` → `x = c`): every answer is the question's number, or it and its negative. They are the degenerate instances of B-1; a lane with a center and a radius is `integer_center`. | absolute_value.py:380, :307; 310/310 draws each of seeds 1-1200 | blocks: `none` |
| B-4 | Retire the 6.12.3 diversity lanes `less_than_center_zero` (`abs(x) < c` → `−c < x < c`) and `greater_than_center_zero` (`abs(x) > c` → `x < −c or x > c`), for the reason of B-3. The shifted lanes keep the skill. | absolute_value.py:472, :483; 414/414 and 389/389 draws of seeds 1-1200 | blocks: `none` |
| B-5 | One notation per stage. The diversity lanes write `\geq`, `\leq` and `\text{ or }`; the old lanes write `≥`, `≤` and a comma. `read:` lines read both. | 6.12.1 seed 10 `x \geq −311`; 6.12.3 seed 5 `x \leq 167 \text{ or } x \geq 357` | does not block |

## 9. Conventions

- An interval prints as `.as_set().args`, the tuple `(left, right, left_open, right_open)`; a union prints as the list of those tuples. The comparator has no interval type and `same()` never equates two sympy `Interval` objects, so the program prints the args and `read:` lines map the DSL answer to the same tuple. Rejected: printing the `Interval`, which no comparator type reads. This is proposed for STYLE.md (§10).

## 10. Open questions for the maintainer

- Should the comparator get an interval type? Today every interval lane prints `.as_set().args` and reads the DSL answer with one `read:` line per relation form (§9).

## 11. Not verified

- W2A (2026-09-28) checked every diversity lane block with a scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/w2a/verify.py`, not committed): every draw of seeds 1-1200 through the block's predicates, `emit.emit` (the admission fill and static checks), the body run in-process, and the typed comparator. Result: 18 record lane blocks of 6.12.1-6.12.3, 5,777 draws, 0 dropped by a predicate, 5,777 filled, emitted, run and compared, 0 mismatches, 0 fill errors. Each beside block was checked the same way on its corrected question(s). The W2A admission runs are in `/tmp/claude-1000/b26/gates/W2A.md`.
- W2A judged the diversity lanes from their draws and the generator source; the `none` and `beside` calls are the maintainer-audit items in the same classes as L6A's (constant answers, copies, DUPLICATE stages).
- Beside records are design exemplars. No sibling generator exists, so no generator emits their bytes.
- The review-only rules of STYLE.md §10 (shortest faithful form, §9) were read by hand, not checked by a tool.
- Admission (`admission admit --bands 6-6 --tools python`, this file's stages, run with all seven L6A files and quadratic.md): seeds 1-400: admitted 1025, degenerate_instance 175; held-out seeds 401-1200: admitted 2022, degenerate_instance 378. No family-side reject in either run; `check_leaf.py` prints LEAF OK on both.
