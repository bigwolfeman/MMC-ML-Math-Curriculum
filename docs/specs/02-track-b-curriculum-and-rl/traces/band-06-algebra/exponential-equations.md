# Trace family: algebra.exponential_equations (band 6)

Status: written to [STYLE.md](../STYLE.md) v2.2 (2026-09-27, lane leaf L6A); the lanes of the diversity generators added at v2.3 (2026-09-28, lane leaf W2A). `lint_records.py --jobs 2` over the seven L6A band-6 files and quadratic.md: SUMMARY PASS (v2 rules), 126 admissible records pass, 49 beside exemplars pass, 0 violations (2026-09-27).

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L6A (bands 2-6 wave, band 6 part A). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. One family, one file. Every record, program and admission
predicate in this file is checked by `lint_records.py`.

This family answers with **the solution of an exponential equation**: an integer (6.10.4), a logarithm (6.10.5) or a natural logarithm (6.10.6). The program is `sympy.solve`. Two of three substages are `beside`: their answer rewrites the question with no arithmetic.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 6.10.4 | Exponential equation, integer solution | `exp_eq_integer` (algebra/exponential_equations.py:61) | `b^x = b^k`, k may be negative |
| 6.10.5 | Exponential equation, logarithm answer | `exp_eq_log` (algebra/exponential_equations.py:134) | `b^x = c`, c not a power of b |
| 6.10.6 | Natural exponential equation | `exp_eq_natural` (algebra/exponential_equations.py:194) | `a·ℯ^(kx) = c` |

Each substage also registers two diversity generators, `exp_equation_diversity_a_<id>` and `exp_equation_diversity_b_<id>` (class `_Stage6ExponentialEquationDiversityGenerator`, algebra/exponents.py:588, registered at :790; lanes from `_STAGE6_EXP_EQUATION_TYPES`, :547). Training assigns each sample a generator by `rng.choice(GeneratorRegistry.for_stage(stage))` (`datasets/shard_manager.py`), and the tool path, the linter and admission draw every generator too (STYLE.md §6.5). Until 2026-09-27 the tool path drew only the first registered name, and this file said so; that was a tool bug, not training's behaviour. A substage has one coverage block, in the file of its generator 0's module (L77), so the diversity lanes are in the coverage block below, and their lane blocks follow each substage's own lane in §5. Every diversity question names its lane in prose (`Solve natural-boundary-1000 $e^{96x}=6874$`).

Coverage (every lane of every generator the substage registers, over seeds 1-400, STYLE.md §6.5):

```coverage
module: algebra/exponential_equations.py
stage | lane | tool | status | note
6.10.4 | exp_eq_integer | python | record | degenerate: `b^x = b`, the answer is 1 by the wording, 52/400 draws of seeds 1-400 (103/800 of 401-1200) (§8 B-1)
6.10.4 | integer_solution | python | record |
6.10.4 | log_symbolic | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.4 | negative_solution | python | record | degenerate: `b^x=1/b`, the answer is −1 by the structure, 9/81 draws of seeds 1-400 (§8 B-7)
6.10.4 | scaled_exponent | python | record |
6.10.4 | unit_coefficient | python | none | §8 B-6: constant, every answer is 1 by the wording `b^x=b` (246/246 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2)
6.10.4 | boundary_base10 | python | record | degenerate: `b^x=b` or `b^x=1/b`, the answer is ±1 by the structure, 17/81 draws of seeds 1-400 (§8 B-7)
6.10.4 | minus_unit_coefficient | python | none | §8 B-6: constant, every answer is −1 by the wording `b^x=1/b` (244/244 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2)
6.10.4 | natural_log_symbolic | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.4 | shifted_exponent | python | record |
6.10.4 | zero_solution | python | none | §8 B-6: constant, every answer is 0 by the wording `b^x=1` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2)
6.10.5 | exp_eq_log | python | beside | §8 B-2: the answer `log_{b}(c)` copies the two numbers of `b^x = c` in every draw
6.10.5 | log_boundary_hundred | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.5 | log_decimal_target | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.5 | log_prime_value | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.5 | log_symbolic | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.5 | log_boundary_thousand | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.5 | log_boundary_two_digit | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.5 | log_fraction_target | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.5 | log_large_value | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.6 | exp_eq_natural | python | beside | §8 B-3: no leading coefficient in 270/400 draws, where the answer rewrites the question with no arithmetic; over half, so no predicate may drop them
6.10.6 | natural_boundary_1000 | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.6 | natural_large_k | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.6 | natural_log_symbolic | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.6 | natural_minus_unit_k | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.6 | natural_boundary_10 | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.6 | natural_decimal_value | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.6 | natural_fraction_k | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
6.10.6 | natural_unit_k | python | beside | §8 B-5: the answer rewrites the question's two numbers with no arithmetic (LEAK), every draw
```

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 6.10.6 --seeds 1`:

```text
===== seed 1  tokens 76  answer 'ln(5)/2'
Find the root of $2ℯ^(2y) = 10$?
<|S|>
<|0|> $ℯ^(2y) = 10/2 = 5$
<|1|> $2y = ln(5)$
<|2|> $y = ln(5)/2$
<|/S|>
<|A|>
ln(5)/2
<|/A|>
```

## 4. Instance and IR

```text
facts:     base b, coefficient a, exponent factor k, right side c (int)
relations: a·b^(kx) = c
query:     x
answer_type: int (6.10.4), expr (6.10.5, 6.10.6)
```

Comparator types `int` and `expr`. The generator holds `base`, `exp`, `c`, `k`, `a` at exponential_equations.py:80-261.

**Sweep.** A scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/l6a/gen.py`, not committed) parsed every lane block below with `lane_spec.parse_lane`, applied its predicates to every draw of seeds 1-1200, filled every kept draw with `lane_spec.fill_python`, emitted it with `tool_records.emit.emit`, ran the body, and compared the output with the guess through `tool_records.comparator`. Result: 1 lane block over 1 record lane, 1200 draws, 155 dropped by a predicate, 1045 filled, emitted, run and compared, 0 mismatches, 0 fill errors. 2 beside blocks were each checked the same way on its one corrected question.

## 5. Tool records

`print(sympy.solve(sympy.Eq(L, R), x)[0])`. 6.10.4 has one real root. The 6.10.6 sibling declares the variable `real=True`, so sympy returns only the real root.

### Substage 6.10.4

Largest admitted record of seeds 1-400: seed 367, 84 tokens.

Records: seeds 1, 129 and 367 (the first admitted seed of each lane, and the largest before the Spec 03 op migration; seed 367: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 348; dropped by a predicate: 52.

```lane
stage: 6.10.4
lane: exp_eq_integer
tool: python
type: int
degenerate: search(r'\$(\d+)\^[a-z] = \1\$', q)
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.4
lane: exp_eq_integer
seed: 1
source: sampler
tool: python
kind: value
tokens: 79
---
Find the root of $3^y = 1/27$?
<|tool|>python
import sympy
y = sympy.symbols('y', real=True)
print(sympy.solve(sympy.Eq(3 ** y, sympy.Rational(1, 27)), y)[0])
<|/tool|>
<|A|>−3<|/A|><|endoftext|>
```

```record
stage: 6.10.4
lane: exp_eq_integer
seed: 129
source: sampler
tool: python
kind: value
tokens: 80
---
Find every solution of $10^t = 1/1,000$?
<|tool|>python
import sympy
t = sympy.symbols('t', real=True)
print(sympy.solve(10 ** t - sympy.Rational(1, 1000), t)[0])
<|/tool|>
<|A|>−3<|/A|><|endoftext|>
```

```record
stage: 6.10.4
lane: exp_eq_integer
seed: 367
source: sampler
tool: python
kind: value
tokens: 84
---
Solve for the unknown in $10^x = 1,000,000$?
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(10 ** x, 1000000), x)[0])
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

#### `integer_solution` (`exp_equation_diversity_a_6_10_4`)

Largest admitted record of seeds 1-400: seed 66, 83 tokens.

Records: seeds 2, 66 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 89; dropped by a predicate: 0.

```lane
stage: 6.10.4
lane: integer_solution
tool: python
type: int
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.4
lane: integer_solution
seed: 2
source: sampler
tool: python
kind: value
tokens: 75
---
Solve integer-solution $8^x=262144$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(8 ** x, 262144), x)[0])
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 6.10.4
lane: integer_solution
seed: 66
source: sampler
tool: python
kind: value
tokens: 83
---
Solve integer-solution $27^x=387420489$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(27 ** x, 387420489), x)[0])
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

#### `log_symbolic` (`exp_equation_diversity_a_6_10_4`), beside

`log_symbolic` is `beside` (§8 B-5). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.4
lane: log_symbolic
tool: python
type: set
read: log_{$0}($1) => {log($1, $0)}
declare: euler=yes
op: solution_set(m1, v1)
```

```record
stage: 6.10.4
lane: log_symbolic
seed: 7
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \log_{4}52 for 4^x=52, the question's numbers rewritten; the sibling adds the leading coefficient 3, so the answer needs 156/3 = 52 first; the lane label leaves the question (§8 B-9)
tokens: 81
---
Solve $3 × 4^x=156$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(3 * 4 ** x, 156), x, sympy.S.Reals))
<|/tool|>
<|A|>log_{4}(52)<|/A|><|endoftext|>
```

#### `negative_solution` (`exp_equation_diversity_a_6_10_4`)

Largest admitted record of seeds 1-400: seed 312, 92 tokens.

Records: seeds 1, 312 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 72; dropped by a predicate: 9.

```lane
stage: 6.10.4
lane: negative_solution
tool: python
type: int
degenerate: n[0] == n[2]
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.4
lane: negative_solution
seed: 1
source: sampler
tool: python
kind: value
tokens: 90
---
Solve negative-solution $14^x=1/7529536$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(14 ** x, sympy.Rational(1, 7529536)), x)[0])
<|/tool|>
<|A|>−6<|/A|><|endoftext|>
```

```record
stage: 6.10.4
lane: negative_solution
seed: 312
source: sampler
tool: python
kind: value
tokens: 92
---
Solve negative-solution $16^x=1/16777216$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(16 ** x, sympy.Rational(1, 16777216)), x)[0])
<|/tool|>
<|A|>−6<|/A|><|endoftext|>
```

#### `scaled_exponent` (`exp_equation_diversity_a_6_10_4`)

Largest admitted record of seeds 1-400: seed 5, 89 tokens.

Records: seeds 5, 194 (the first admitted seed of the lane, and the largest). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.10.4
lane: scaled_exponent
tool: python
type: int
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.4
lane: scaled_exponent
seed: 5
source: sampler
tool: python
kind: value
tokens: 89
---
Solve scaled-exponent $13^{4x}=815730721$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(13 ** (4 * x), 815730721), x)[0])
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 6.10.4
lane: scaled_exponent
seed: 194
source: sampler
tool: python
kind: value
tokens: 84
---
Solve scaled-exponent $11^{2x}=214358881$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(11 ** (2 * x) - 214358881, x)[0])
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

#### `unit_coefficient` (`exp_equation_diversity_a_6_10_4`), none

`unit_coefficient` is `none`: §8 B-6: constant, every answer is 1 by the wording `b^x=b` (246/246 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2).

#### `boundary_base10` (`exp_equation_diversity_b_6_10_4`)

Largest admitted record of seeds 1-400: seed 216, 102 tokens.

Records: seeds 1, 166 and 216 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 216: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 64; dropped by a predicate: 17.

```lane
stage: 6.10.4
lane: boundary_base10
tool: python
type: int
degenerate: n[0] == n[-1]
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.4
lane: boundary_base10
seed: 1
source: sampler
tool: python
kind: value
tokens: 83
---
Solve boundary-base10 $100^x=1000000$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(100 ** x, 1000000), x)[0])
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 6.10.4
lane: boundary_base10
seed: 166
source: sampler
tool: python
kind: value
tokens: 96
---
Solve boundary-base10 $1000^x=1/1000000000$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(1000 ** x - sympy.Rational(1, 1000000000), x)[0])
<|/tool|>
<|A|>−3<|/A|><|endoftext|>
```

```record
stage: 6.10.4
lane: boundary_base10
seed: 216
source: sampler
tool: python
kind: value
tokens: 102
---
Solve boundary-base10 $1000^x=1/1000000000$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(1000 ** x, sympy.Rational(1, 1000000000)), x)[0])
<|/tool|>
<|A|>−3<|/A|><|endoftext|>
```

#### `minus_unit_coefficient` (`exp_equation_diversity_b_6_10_4`), none

`minus_unit_coefficient` is `none`: §8 B-6: constant, every answer is −1 by the wording `b^x=1/b` (244/244 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2).

#### `natural_log_symbolic` (`exp_equation_diversity_b_6_10_4`), beside

`natural_log_symbolic` is `beside` (§8 B-5). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.4
lane: natural_log_symbolic
tool: python
type: set
read: -ln($0) => {-log($0)}
read: ln($0)/$1 => {log($0) / $1}
read: $0ln($1) => {$0 * log($1)}
read: ln($0) => {log($0)}
declare: euler=yes
op: solution_set(m1, v2)
```

```record
stage: 6.10.4
lane: natural_log_symbolic
seed: 7
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \ln(52)/21 for e^{21x}=52, the question's numbers rewritten; the sibling adds the leading coefficient 2, so the answer needs 104/2 = 52 first; the lane label leaves the question (§8 B-9)
tokens: 88
---
Solve $2e^{21x}=104$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(2 * sympy.E ** (21 * x), 104), x, sympy.S.Reals))
<|/tool|>
<|A|>ln(52)/21<|/A|><|endoftext|>
```

#### `shifted_exponent` (`exp_equation_diversity_b_6_10_4`)

Largest admitted record of seeds 1-400: seed 134, 95 tokens.

Records: seeds 9, 38 and 134 (the first admitted seed of the lane, and the largest before the Spec 03 op migration; seed 134: the largest admitted op-lane record (T-602)). Admitted draws of seeds 1-400: 79; dropped by a predicate: 0.

```lane
stage: 6.10.4
lane: shifted_exponent
tool: python
type: int
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.4
lane: shifted_exponent
seed: 9
source: sampler
tool: python
kind: value
tokens: 88
---
Solve shifted-exponent $65^{x+48}=17850625$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(65 ** (x + 48) - 17850625, x)[0])
<|/tool|>
<|A|>−44<|/A|><|endoftext|>
```

```record
stage: 6.10.4
lane: shifted_exponent
seed: 38
source: sampler
tool: python
kind: value
tokens: 90
---
Solve shifted-exponent $41^{x+97}=115856201$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(41 ** (x + 97) - 115856201, x)[0])
<|/tool|>
<|A|>−92<|/A|><|endoftext|>
```

```record
stage: 6.10.4
lane: shifted_exponent
seed: 134
source: sampler
tool: python
kind: value
tokens: 95
---
Solve shifted-exponent $53^{x+26}=418195493$
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(53 ** (x + 26), 418195493), x)[0])
<|/tool|>
<|A|>−21<|/A|><|endoftext|>
```

#### `zero_solution` (`exp_equation_diversity_b_6_10_4`), none

`zero_solution` is `none`: §8 B-6: constant, every answer is 0 by the wording `b^x=1` (252/252 draws of seeds 1-1200); no sibling fixes it (STYLE §6.2).

### Substage 6.10.5

`exp_eq_log` is `beside` (§8 B-2). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.5
lane: exp_eq_log
tool: python
type: expr
read: log_{$0}($1) => log($1, $0)
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.5
lane: exp_eq_log
seed: 2
source: beside
tool: python
kind: value
note: §8 B-2: the origin draw answers log_{2}(96) for 2^x = 96, the two numbers of the question; the sibling adds the coefficient 3, so the answer 5 needs 96/3 = 32 = 2^5
tokens: 76
---
Solve for the unknown in $3 × 2^x = 96$?
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(sympy.Eq(3 * 2 ** x, 96), x)[0])
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

#### `log_boundary_hundred` (`exp_equation_diversity_a_6_10_5`), beside

`log_boundary_hundred` is `beside` (§8 B-5); its sibling program is the block above `log_symbolic`.

```record
stage: 6.10.5
lane: log_boundary_hundred
seed: 1
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \log_{20}200 for 20^x=200, the question's numbers rewritten; the sibling adds the leading coefficient 2, so the answer needs 400/2 = 200 first
tokens: 73
---
Solve $2 × 20^x=400$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(2 * 20 ** x, 400).as_set())
<|/tool|>
<|A|>log_{20}(200)<|/A|><|endoftext|>
```

#### `log_decimal_target` (`exp_equation_diversity_a_6_10_5`), beside

`log_decimal_target` is `beside` (§8 B-5); its sibling program is the block above `log_symbolic`.

```record
stage: 6.10.5
lane: log_decimal_target
seed: 9
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \log_{11}6.3 for 11^x=6.3, the question's numbers rewritten; the sibling adds the leading coefficient 2, so the answer needs 12.6/2 = 63/10 first
tokens: 94
---
Solve $2 × 11^x=12.6$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(2 * 11 ** x, sympy.Rational('12.6')), x, sympy.S.Reals))
<|/tool|>
<|A|>log_{11}(63/10)<|/A|><|endoftext|>
```

#### `log_prime_value` (`exp_equation_diversity_a_6_10_5`), beside

`log_prime_value` is `beside` (§8 B-5); its sibling program is the block above `log_symbolic`.

```record
stage: 6.10.5
lane: log_prime_value
seed: 5
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \log_{7}991 for 7^x=991, the question's numbers rewritten; the sibling adds the leading coefficient 2, so the answer needs 1982/2 = 991 first
tokens: 72
---
Solve $2 × 7^x=1982$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(2 * 7 ** x, 1982).as_set())
<|/tool|>
<|A|>log_{7}(991)<|/A|><|endoftext|>
```

#### `log_symbolic` (`exp_equation_diversity_a_6_10_5`), beside

Every lane of this generator pair is `beside` (§8 B-5). One block is the sibling's program for all 8 lanes (`log_symbolic`, `log_boundary_two_digit`, `log_boundary_hundred`, `log_boundary_thousand`, `log_prime_value`, `log_fraction_target`, `log_decimal_target`, `log_large_value`); each lane's record below is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.5
lane: log_symbolic log_boundary_two_digit log_boundary_hundred log_boundary_thousand log_prime_value log_fraction_target log_decimal_target log_large_value
tool: python
type: set
read: log_{$0}($1) => {log($1, $0)}
declare: euler=yes
op: solution_set(m1, v1)
```

```record
stage: 6.10.5
lane: log_symbolic
seed: 2
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \log_{3}12 for 3^x=12, the question's numbers rewritten; the sibling adds the leading coefficient 5, so the answer needs 60/5 = 12 first
tokens: 67
---
Solve $5 × 3^x=60$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(5 * 3 ** x, 60).as_set())
<|/tool|>
<|A|>log_{3}(12)<|/A|><|endoftext|>
```

#### `log_boundary_thousand` (`exp_equation_diversity_b_6_10_5`), beside

`log_boundary_thousand` is `beside` (§8 B-5); its sibling program is the block above `log_symbolic`.

```record
stage: 6.10.5
lane: log_boundary_thousand
seed: 1
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \log_{11}967 for 11^x=967, the question's numbers rewritten; the sibling adds the leading coefficient 3, so the answer needs 2901/3 = 967 first
tokens: 75
---
Solve $3 × 11^x=2901$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(3 * 11 ** x, 2901).as_set())
<|/tool|>
<|A|>log_{11}(967)<|/A|><|endoftext|>
```

#### `log_boundary_two_digit` (`exp_equation_diversity_b_6_10_5`), beside

`log_boundary_two_digit` is `beside` (§8 B-5); its sibling program is the block above `log_symbolic`.

```record
stage: 6.10.5
lane: log_boundary_two_digit
seed: 2
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \log_{3}20 for 3^x=20, the question's numbers rewritten; the sibling adds the leading coefficient 4, so the answer needs 80/4 = 20 first
tokens: 67
---
Solve $4 × 3^x=80$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(4 * 3 ** x, 80).as_set())
<|/tool|>
<|A|>log_{3}(20)<|/A|><|endoftext|>
```

#### `log_fraction_target` (`exp_equation_diversity_b_6_10_5`), beside

`log_fraction_target` is `beside` (§8 B-5); its sibling program is the block above `log_symbolic`.

```record
stage: 6.10.5
lane: log_fraction_target
seed: 5
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \log_{7}1/90 for 7^x=1/90, the question's numbers rewritten; the sibling adds the leading coefficient 2, so the answer needs (1/45)/2 = 1/90 first; the argument is written in parentheses (§8 B-8)
tokens: 79
---
Solve $2 × 7^x=1/45$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(2 * 7 ** x, sympy.Rational(1, 45)).as_set())
<|/tool|>
<|A|>log_{7}(1/90)<|/A|><|endoftext|>
```

#### `log_large_value` (`exp_equation_diversity_b_6_10_5`), beside

`log_large_value` is `beside` (§8 B-5); its sibling program is the block above `log_symbolic`.

```record
stage: 6.10.5
lane: log_large_value
seed: 9
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \log_{11}7116 for 11^x=7116, the question's numbers rewritten; the sibling adds the leading coefficient 3, so the answer needs 21348/3 = 7116 first
tokens: 79
---
Solve $3 × 11^x=21348$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(3 * 11 ** x, 21348).as_set())
<|/tool|>
<|A|>log_{11}(7,116)<|/A|><|endoftext|>
```

### Substage 6.10.6

`exp_eq_natural` is `beside` (§8 B-3). The block is the sibling's program; its record is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.6
lane: exp_eq_natural
tool: python
type: expr
read: ln($0) => log($0)
declare: euler=yes
op: solve_for(m1, v1)
```

```record
stage: 6.10.6
lane: exp_eq_natural
seed: 2
source: beside
tool: python
kind: value
note: §8 B-3: the origin draw answers ln(12) for ℯ^x = 12, the question rewritten; the sibling adds the coefficient 3, so the answer ln(4) needs 12/3
tokens: 72
---
Find the real solution of $3ℯ^x = 12$.
<|tool|>python
import sympy
x = sympy.symbols('x', real=True)
print(sympy.solve(3 * sympy.E ** x - 12, x)[0])
<|/tool|>
<|A|>ln(4)<|/A|><|endoftext|>
```

#### `natural_boundary_1000` (`exp_equation_diversity_a_6_10_6`), beside

`natural_boundary_1000` is `beside` (§8 B-5); its sibling program is the block above `natural_log_symbolic`.

```record
stage: 6.10.6
lane: natural_boundary_1000
seed: 5
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \ln(6874)/96 for e^{96x}=6874, the question's numbers rewritten; the sibling adds the leading coefficient 3, so the answer needs 20622/3 = 6874 first
tokens: 83
---
Solve $3e^{96x}=20622$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(3 * sympy.E ** (96 * x), 20622).as_set())
<|/tool|>
<|A|>ln(6,874)/96<|/A|><|endoftext|>
```

#### `natural_large_k` (`exp_equation_diversity_a_6_10_6`), beside

`natural_large_k` is `beside` (§8 B-5); its sibling program is the block above `natural_log_symbolic`.

```record
stage: 6.10.6
lane: natural_large_k
seed: 9
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \ln(384)/727 for e^{727x}=384, the question's numbers rewritten; the sibling adds the leading coefficient 2, so the answer needs 768/2 = 384 first
tokens: 80
---
Solve $2e^{727x}=768$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(2 * sympy.E ** (727 * x), 768).as_set())
<|/tool|>
<|A|>ln(384)/727<|/A|><|endoftext|>
```

#### `natural_log_symbolic` (`exp_equation_diversity_a_6_10_6`), beside

Every lane of this generator pair is `beside` (§8 B-5). One block is the sibling's program for all 8 lanes (`natural_log_symbolic`, `natural_unit_k`, `natural_minus_unit_k`, `natural_boundary_10`, `natural_boundary_1000`, `natural_fraction_k`, `natural_large_k`, `natural_decimal_value`); each lane's record below is a design exemplar with a corrected question, not admissible data (STYLE.md §6.3).

```lane
stage: 6.10.6
lane: natural_log_symbolic natural_unit_k natural_minus_unit_k natural_boundary_10 natural_boundary_1000 natural_fraction_k natural_large_k natural_decimal_value
tool: python
type: set
read: -ln($0) => {-log($0)}
read: ln($0)/$1 => {log($0) / $1}
read: $0ln($1) => {$0 * log($1)}
read: ln($0) => {log($0)}
wording: 10 1000
declare: euler=yes
op: solution_set(m1, v2)
```

```record
stage: 6.10.6
lane: natural_log_symbolic
seed: 2
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \ln(12)/13 for e^{13x}=12, the question's numbers rewritten; the sibling adds the leading coefficient 4, so the answer needs 48/4 = 12 first
tokens: 74
---
Solve $4e^{13x}=48$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(4 * sympy.E ** (13 * x), 48).as_set())
<|/tool|>
<|A|>ln(12)/13<|/A|><|endoftext|>
```

#### `natural_minus_unit_k` (`exp_equation_diversity_a_6_10_6`), beside

`natural_minus_unit_k` is `beside` (§8 B-5); its sibling program is the block above `natural_log_symbolic`.

```record
stage: 6.10.6
lane: natural_minus_unit_k
seed: 1
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers -\ln(584) for e^{-x}=584, the question's numbers rewritten; the sibling adds the leading coefficient 2, so the answer needs 1168/2 = 584 first
tokens: 86
---
Solve $2e^{-x}=1168$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(2 * sympy.E ** (-x), 1168), x, sympy.S.Reals))
<|/tool|>
<|A|>−ln(584)<|/A|><|endoftext|>
```

#### `natural_boundary_10` (`exp_equation_diversity_b_6_10_6`), beside

`natural_boundary_10` is `beside` (§8 B-5); its sibling program is the block above `natural_log_symbolic`.

```record
stage: 6.10.6
lane: natural_boundary_10
seed: 1
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \ln(584)/10 for e^{10x}=584, the question's numbers rewritten; the sibling adds the leading coefficient 2, so the answer needs 1168/2 = 584 first
tokens: 79
---
Solve $2e^{10x}=1168$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(2 * sympy.E ** (10 * x), 1168).as_set())
<|/tool|>
<|A|>ln(584)/10<|/A|><|endoftext|>
```

#### `natural_decimal_value` (`exp_equation_diversity_b_6_10_6`), beside

`natural_decimal_value` is `beside` (§8 B-5); its sibling program is the block above `natural_log_symbolic`.

```record
stage: 6.10.6
lane: natural_decimal_value
seed: 9
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \ln(5.3)/80 for e^{80x}=5.3, the question's numbers rewritten; the sibling adds the leading coefficient 2, so the answer needs 10.6/2 = 53/10 first
tokens: 98
---
Solve $2e^{80x}=10.6$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(2 * sympy.E ** (80 * x), sympy.Rational('10.6')), x, sympy.S.Reals))
<|/tool|>
<|A|>ln(53/10)/80<|/A|><|endoftext|>
```

#### `natural_fraction_k` (`exp_equation_diversity_b_6_10_6`), beside

`natural_fraction_k` is `beside` (§8 B-5); its sibling program is the block above `natural_log_symbolic`.

```record
stage: 6.10.6
lane: natural_fraction_k
seed: 5
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers 96\ln(369) for e^{(1/96)x}=369, the question's numbers rewritten; the sibling adds the leading coefficient 3, so the answer needs 1107/3 = 369 first
tokens: 105
---
Solve $3e^{(1/96)x}=1107$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.solveset(sympy.Eq(3 * sympy.E ** (sympy.Rational(1, 96) * x), 1107), x, sympy.S.Reals))
<|/tool|>
<|A|>96ln(369)<|/A|><|endoftext|>
```

#### `natural_unit_k` (`exp_equation_diversity_b_6_10_6`), beside

`natural_unit_k` is `beside` (§8 B-5); its sibling program is the block above `natural_log_symbolic`.

```record
stage: 6.10.6
lane: natural_unit_k
seed: 2
source: beside
tool: python
kind: value
note: §8 B-5: the origin draw answers \ln(95) for e^{x}=95, the question's numbers rewritten; the sibling adds the leading coefficient 5, so the answer needs 475/5 = 95 first
tokens: 68
---
Solve $5e^{x}=475$
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.Eq(5 * sympy.E ** x, 475).as_set())
<|/tool|>
<|A|>ln(95)<|/A|><|endoftext|>
```

## 6. Contract check

The equation is in the question; `sympy.solve` takes it as written. No hidden choice.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Never draw exponent 1 in 6.10.4 (`b^x = b`, the answer is 1). | exponential_equations.py:83 `rng.randint(1, 6)`; 52/400 draws | does not block |
| B-2 | Add a leading coefficient so the answer needs a division before the logarithm. | exponential_equations.py:171; 400/400 answers copy the two numbers | blocks |
| B-3 | Always draw a leading coefficient a ≥ 2 in 6.10.6. | exponential_equations.py:215-242 (`simple` and `with_k` patterns); 270/400 draws have none | blocks |
| B-4 | Use U+2212 minus in `ℯ^(−2t)` and in the answer. | 6.10.6: 42/400 questions and answers, seed 5 `ln(47)/-2` | does not block |
| B-5 | The diversity logarithm lanes need arithmetic before the logarithm: add a leading coefficient, as B-2 and B-3 ask of the old lanes. Every draw of 6.10.4 `log_symbolic`, `natural_log_symbolic` and of all 16 diversity lanes of 6.10.5 and 6.10.6 answers `\log_{b}c` or `\ln(c)/k` (`k\ln(c)`, `−\ln(c)`), the question's numbers rewritten (LEAK). | exponents.py:614-651, :643 (`answer = f"\\log_{{{base}}}{value}"`), :665-719; 6.10.5 seed 2 `3^x=12` → `\log_{3}12`, 6.10.6 seed 1 `e^{10x}=584` → `\ln(584)/10` | blocks: `beside` |
| B-6 | Retire `zero_solution` (`b^x=1`), `unit_coefficient` (`b^x=b`) and `minus_unit_coefficient` (`b^x=1/b`): the answer is 0, 1 or −1 by the wording on every draw. Their instances are the degenerate draws B-7 and B-1 name, so no sibling of this shape has another answer. | exponents.py:753-788 (exponent fixed 0, 1, −1); 252/252, 246/246, 244/244 draws of seeds 1-1200 | blocks: `none` |
| B-7 | Never draw exponent ±1 in `negative_solution` (`b^x=1/b`) or `boundary_base10` (`10^x=10`, `100^x=1/100`): the answer is ±1 by the structure (B-1 for the diversity lanes). | `_NEGATIVE_SOLUTION_PAIRS`, `_BASE_TEN_PAIRS` include ±1 (exponents.py:528-531); 9/81 and 17/81 draws of seeds 1-400 | does not block |
| B-8 | Write the logarithm's argument in parentheses. `\log_{7}1/90` (6.10.5 `log_fraction_target`) also reads as `\log_{7}(1)/90` = 0; the sibling writes `log_{7}(1/90)`. | 6.10.5 seed 5 `7^x=1/90` → `\log_{7}1/90`; every `log_fraction_target` draw | blocks (with B-5) |
| B-9 | The question does not carry the generator's lane label: `natural-boundary-10` and `natural-boundary-1000` put 10 and 1000 in the question as numbers that are no givens, and the two lanes share a template key. The B-5 exemplars drop the label. | 6.10.6 seed 1 `Solve natural-boundary-10 $e^{10x}=584$` | does not block |

## 9. Conventions

- The 6.10.6 sibling declares `real=True`, because `sympy.solve` over the complex numbers lists complex roots of `ℯ^(kx) = c` first. Rejected: filtering roots in the program, a longer body.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- W2A (2026-09-28) checked every diversity lane block with a scratch harness (`/tmp/claude-1000/-mnt-sda1-Projects-00NN-Olympiad-AI/7fe67a2a-6ddd-4ca6-ae5d-5b1f701ca499/scratchpad/w2a/verify.py`, not committed): every draw of seeds 1-1200 through the block's predicates, `emit.emit` (the admission fill and static checks), the body run in-process, and the typed comparator. Result: 5 record lane blocks of 6.10.4, 1,210 draws, 84 dropped by a predicate, 1,126 filled, emitted, run and compared, 0 mismatches, 0 fill errors. Each beside block was checked the same way on its corrected question(s). The W2A admission runs are in `/tmp/claude-1000/b26/gates/W2A.md`.
- W2A judged the diversity lanes from their draws and the generator source; the `none` and `beside` calls are the maintainer-audit items in the same classes as L6A's (constant answers, copies, DUPLICATE stages).
- Beside records are design exemplars. No sibling generator exists, so no generator emits their bytes.
- The review-only rules of STYLE.md §10 (shortest faithful form, §9) were read by hand, not checked by a tool.
- Admission (`admission admit --bands 6-6 --tools python`, this file's stages, run with all seven L6A files and quadratic.md): seeds 1-400: admitted 348, degenerate_instance 52, status_beside 800; held-out seeds 401-1200: admitted 697, degenerate_instance 103, status_beside 1600. No family-side reject in either run; `check_leaf.py` prints LEAF OK on both.
