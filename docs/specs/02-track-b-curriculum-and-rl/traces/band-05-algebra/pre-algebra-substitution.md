# Trace family: algebra.pre_algebra, substitution

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L5 of the bands 2-6 build). The lint result is in the L5 leaf report (§11).

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: L5. Date: 2026-09-27.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family evaluates a polynomial in `x` at a given integer. The tool record is
one `print` of the substituted expression. The finding that shapes it: the
generator has lanes whose every draw is a copy (`zero_x`: `$2x^2$, $x = 0$`
answers `0`), and every lane draws some instances whose answer is a number the
question already writes (`x = 0` returns the constant term; `ax^2` at `x = ±1`
returns `a`; `$2x^2 − 1$`, `$x = 0$` returns `−1`, the constant term with the
sign the question writes). Admission drops those draws (`degenerate:`, §8 B-2).
The two `zero_x` lanes are `beside` (§8 B-1), and so are three 5.1.3 lanes
whose draws are copies more often than not (§8 B-3).

## 1. Substages covered

The four substages are the substitution half of `src/olympiad_data/generators/algebra/pre_algebra.py`.
Its other 16 substages (5.2.1-5.7.2, equation solving) are in
[pre-algebra-equations.md](pre-algebra-equations.md); the two files split the
module by `stages:` (STYLE.md §8.3, L77).

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 5.1.1 | Substitution Linear Small | `alg_sub_linear_sm` (`AlgSubLinearSmGenerator`, `pre_algebra.py:323`) | `ax + b` at an integer `x`, one-digit numbers; one lane |
| 5.1.2 | Substitution Linear Large | `alg_sub_linear_lg` (`AlgSubLinearLgGenerator`, `pre_algebra.py:367`) | `ax + b` at an integer `x`, two-digit numbers; one lane |
| 5.1.3 | Substitution Quadratic Small | `alg_sub_quad_sm` (`AlgSubQuadSmGenerator`, `pre_algebra.py:411`) | `ax^2 + bx + c` at an integer `x`, small numbers; six lanes (zero terms, negative leading coefficient, boundary `x` in {0, ±1}) |
| 5.1.4 | Substitution Quadratic Large | `alg_sub_quad_lg` (`AlgSubQuadLgGenerator`, `pre_algebra.py:465`) | `ax^2 + bx + c`, larger numbers (to three digits, `x` to ±100); same six lanes |

Question shape: `<query> $<polynomial in x>$, $x = <v>$?`. The polynomial is in
descending degree, with a zero coefficient's term dropped and a coefficient 1 or
−1 written `x` or `−x`.

Coverage (every lane of the four substages over seeds 1-400; lane counts from
the training draw path, `tool_records.draw.Drawer`):

```coverage
module: algebra/pre_algebra.py
stages: 5.1.1 5.1.2 5.1.3 5.1.4
stage | lane | tool | status | note
5.1.1 | sub_linear_sm | python | record | 363/400 admitted, 122 distinct answers; degenerate: structural copies 37/400 (§8 B-2)
5.1.2 | sub_linear_lg | python | record | 392/400 admitted, 381 distinct answers; degenerate: structural copies 8/400 (§8 B-2)
5.1.3 | sub_quad_sm_zero_x | python | beside | §8 B-1: x = 0 on every draw, so the answer 0 restates the given x = 0 (70/70 draws)
5.1.3 | sub_quad_sm_general | python | record | 61/79 admitted, 40 distinct answers; degenerate: structural copies 18/79 (§8 B-2)
5.1.3 | sub_quad_sm_negative_a | python | record | 50/73 admitted, 41 distinct answers; degenerate: structural copies 23/73 (§8 B-2)
5.1.3 | sub_quad_sm_zero_linear | python | beside | §8 B-3: 39/65 draws are structural copies (x in {0, ±1}), over the half floor of STYLE §6.4
5.1.3 | sub_quad_sm_zero_const | python | beside | §8 B-3: 36/66 draws are structural copies (x in {0, ±1}), over the half floor of STYLE §6.4
5.1.3 | sub_quad_sm_boundary | python | beside | §8 B-3: 37/47 draws are structural copies (x in {0, ±1}), over the half floor of STYLE §6.4
5.1.4 | sub_quad_lg_zero_x | python | beside | §8 B-1: x = 0 on every draw, so the answer 0 restates the given x = 0 (70/70 draws)
5.1.4 | sub_quad_lg_general | python | record | 66/79 admitted, 66 distinct answers; degenerate: structural copies 7/79 (§8 B-2); degenerate: a response numeral over 5 digits (the one-step cap), 6/79 draws (maintainer ruling W2)
5.1.4 | sub_quad_lg_negative_a | python | record | 63/73 admitted, 63 distinct answers; degenerate: structural copies 6/73 (§8 B-2); degenerate: a response numeral over 5 digits (the one-step cap), 4/73 draws (maintainer ruling W2)
5.1.4 | sub_quad_lg_zero_linear | python | record | 39/65 admitted, 32 distinct answers; degenerate: structural copies 17/65 (§8 B-2); degenerate: a response numeral over 5 digits (the one-step cap), 9/65 draws (maintainer ruling W2)
5.1.4 | sub_quad_lg_zero_const | python | record | 51/66 admitted, 44 distinct answers; degenerate: structural copies 9/66 (§8 B-2); degenerate: a response numeral over 5 digits (the one-step cap), 6/66 draws (maintainer ruling W2)
5.1.4 | sub_quad_lg_boundary | python | record | 37/47 admitted, 37 distinct answers; degenerate: structural copies 7/47 (§8 B-2); degenerate: a response numeral over 5 digits (the one-step cap), 3/47 draws (maintainer ruling W2)
```

## 2. Tool

`python` for every lane. Band 5 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path (`sample_stage.training_draw`, difficulty
1.0), seeds 1 and 2 of each substage, with the SmolLM2 token count of the
formatted text (no EOS).

### 5.1.1 Substitution Linear Small

```text
===== seed 1  tokens 60  answer '62'
Work out $8x + 6$, $x = 7$?
<|S|>
<|0|> $x = 7$
<|1|> $8 × 7 = 56$
<|2|> $56 + 6 = 62$
<|/S|>
<|A|>
62
<|/A|>

===== seed 2  tokens 52  answer '48'
Evaluate $6x$, $x = 8$?
<|S|>
<|0|> $x = 8$
<|1|> $6 × 8 = 48$
<|2|> $→ 48$
<|/S|>
<|A|>
48
<|/A|>
```

### 5.1.2 Substitution Linear Large

```text
===== seed 1  tokens 81  answer '−1,616'
Work out $17x + 16$, $x = −96$?
<|S|>
<|0|> $x = −96$
<|1|> $17 × −96 = −1,632$
<|2|> $−1,632 + 16 = −1,616$
<|/S|>
<|A|>
−1,616
<|/A|>

===== seed 2  tokens 79  answer '4,169'
Evaluate $48x + 89$, $x = 85$?
<|S|>
<|0|> $x = 85$
<|1|> $48 × 85 = 4,080$
<|2|> $4,080 + 89 = 4,169$
<|/S|>
<|A|>
4,169
<|/A|>
```

### 5.1.3 Substitution Quadratic Small

```text
===== seed 1  tokens 60  answer '0'
Work out $2x^2$, $x = 0$?
<|S|>
<|0|> $x = 0$
<|1|> $x^2 = 0$
<|2|> $2x^2 → 2 × 0 = 0$
<|/S|>
<|A|>
0
<|/A|>

===== seed 2  tokens 76  answer '14'
Evaluate $5x^2 + 9$, $x = 1$?
<|S|>
<|0|> $x = 1$
<|1|> $x^2 = 1$
<|2|> $5x^2 → 5 × 1 = 5$
<|3|> $5 + 9 = 14$
<|/S|>
<|A|>
14
<|/A|>
```

### 5.1.4 Substitution Quadratic Large

```text
===== seed 1  tokens 60  answer '0'
Work out $3x^2$, $x = 0$?
<|S|>
<|0|> $x = 0$
<|1|> $x^2 = 0$
<|2|> $3x^2 → 3 × 0 = 0$
<|/S|>
<|A|>
0
<|/A|>

===== seed 2  tokens 110  answer '98,300'
Evaluate $10x^2 + x + 191$, $x = 99$?
<|S|>
<|0|> $x = 99$
<|1|> $x^2 = 9,801$
<|2|> $10 × 9,801 = 98,010$
<|3|> $98,010 + 99 + 191 = 98,300$
<|/S|>
<|A|>
98,300
<|/A|>
```

## 4. Instance and IR

```text
x     := v                         Fact.value, the question's integer
p     := a·x^2 + b·x + c           the question's polynomial (a = 0 in 5.1.1, 5.1.2)
query := p(v)
answer_type = int                  comparator type `int` (STYLE.md §7)
```

Where the values are today: each generator draws the coefficients and `x` from
lane-specific ranges and renders the question with `_format_linear` or
`_format_quadratic` (see the class lines in §1). To emit IR, the generator
exposes `(a, b, c, v)`; the program is the polynomial with `x` replaced by `v`.

## 5. Tool records

Every program substitutes the question's value of `x` into the question's
expression and prints the integer. The value is a numeral, so it is written in
place at each use and never bound (STYLE.md §4.3). A negative value is the base
of a power only in parentheses: the slot `#(k)` writes `(-8) ** 2` and `5 ** 2`
(STYLE.md §8.4.2). `@k` carries the question's binary `+` or `−`; the sign of a
coefficient or of `x` stays with its number (`sN`), so `$−9x + 5$, $x = −7$`
fills `-9 * -7 + 5`.

The question drops a term whose coefficient is 0 and writes a coefficient 1 as
`x` or `−x`, so one lane block lists one program template per expression shape,
separated by `====` (STYLE.md §8.4.2). Each `bind:` line selects its shape by a
regex over the question's `$…$` spans; the regexes are exclusive, and every
admitted draw of seeds 1-400 is selected by exactly the line of its own shape
(checked by a scratch sweep through `lane_spec.fill_python`, and by L84 in the
linter). There is no default line: a shape no line names is rejected at
admission (`unbound_template`), never filled by a wrong template.

One record per `record` lane: the lane's largest admitted record over seeds
1-400 (STYLE.md §9). The beside lanes carry one exemplar each. 5.1.4's beside
lane sits in the record block of its template group, whose templates fill its
exemplar; 5.1.3's four beside lanes have a block of their own, because the
shapes of their exemplars (`ax^2`, `x^2 − x`) are shapes no 5.1.3 record lane
draws.
### 5.1.1 Substitution Linear Small

Largest admitted record of seeds 1-400: seed 125, 62 tokens.

```lane
stage: 5.1.1
lane: sub_linear_sm
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\$[^$]*\$x = 1\$', q) or search(r'\$x\$[^$]*\$x = [−-]?[\d,.]+\$', q) or search(r'\$[−-]?[\d,.]+x\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]?[\d,.]+x \+ 1\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$x \+ 1\$[^$]*\$x = 0\$', q) or search(r'\$x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x [−-] 1\$[^$]*\$x = 0\$', q)
op: eval_at(m1, m2)
```

```record
stage: 5.1.1
lane: sub_linear_sm
seed: 340
source: sampler
tool: python
kind: value
tokens: 61
---
Determine the value of $−9x − 1$, $x = −6$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((-9 * x - 1).subs(x, -6))
<|/tool|>
<|A|>53<|/A|><|endoftext|>
```

```record
stage: 5.1.1
lane: sub_linear_sm
seed: 4
source: sampler
tool: python
kind: value
tokens: 42
---
What is the value of $8x − 7$, $x = −6$?
<|tool|>python
print(8 * -6 - 7)
<|/tool|>
<|A|>−55<|/A|><|endoftext|>
```

```record
stage: 5.1.1
lane: sub_linear_sm
seed: 125
source: sampler
tool: python
kind: value
tokens: 62
---
What is the value of $5x − 4$, $x = −2$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((5 * x - 4).subs(x, -2))
<|/tool|>
<|A|>−14<|/A|><|endoftext|>
```

### 5.1.2 Substitution Linear Large

Largest admitted record of seeds 1-400: seed 4, 71 tokens.

```lane
stage: 5.1.2
lane: sub_linear_lg
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q)
op: eval_at(m1, m2)
```

```record
stage: 5.1.2
lane: sub_linear_lg
seed: 279
source: sampler
tool: python
kind: value
tokens: 51
---
What is the value of $25x − 22$, $x = −86$?
<|tool|>python
print(25 * -86 - 22)
<|/tool|>
<|A|>−2,172<|/A|><|endoftext|>
```

```record
stage: 5.1.2
lane: sub_linear_lg
seed: 12
source: sampler
tool: python
kind: value
tokens: 52
---
What is the value of $−46x − 97$, $x = 69$?
<|tool|>python
print(-46 * 69 - 97)
<|/tool|>
<|A|>−3,271<|/A|><|endoftext|>
```

```record
stage: 5.1.2
lane: sub_linear_lg
seed: 4
source: sampler
tool: python
kind: value
tokens: 71
---
What is the value of $63x − 82$, $x = −73$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((63 * x - 82).subs(x, -73))
<|/tool|>
<|A|>−4,681<|/A|><|endoftext|>
```

### 5.1.3 Substitution Quadratic Small

Largest admitted record of seeds 1-400: seed 141, 78 tokens.

```lane
stage: 5.1.3
lane: sub_quad_sm_general sub_quad_sm_negative_a
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] x [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] x [−-] 1\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] x \+ 1\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] x [−-] 1\$[^$]*\$x = [−-]1\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] x \+ 1\$[^$]*\$x = 1\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] x \+ [−-]?[\d,.]+\$[^$]*\$x = 1\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ x [−-] 1\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] 1\$[^$]*\$x = 1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] 1\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] x [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] x [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] x\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] x \+ 1\$[^$]*\$x = 1\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ 1\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+\$[^$]*\$x = 1\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ x\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] x\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ x [−-] [−-]?[\d,.]+\$[^$]*\$x = [−-]1\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] x\$[^$]*\$x = 1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ \+ x [−-] 1\$[^$]*\$x = 1\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x [−-] 1\$[^$]*\$x = [−-]1\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] x [−-] 1\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x \+ 1\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x \+ 1\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] x [−-] [−-]?[\d,.]+\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] x\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ x \+ [−-]?[\d,.]+\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] x [−-] 1\$[^$]*\$x = 1\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q)
op: eval_at(m1, m2)
```

```record
stage: 5.1.3
lane: sub_quad_sm_general
seed: 70
source: sampler
tool: python
kind: value
tokens: 71
---
Determine $6x^2 − 5x − 3$, $x = 1$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((6 * x ** 2 - 5 * x - 3).subs(x, 1))
<|/tool|>
<|A|>−2<|/A|><|endoftext|>
```

```record
stage: 5.1.3
lane: sub_quad_sm_negative_a
seed: 30
source: sampler
tool: python
kind: value
tokens: 60
---
What is the value of $−4x^2 − 8x − 1$, $x = −9$?
<|tool|>python
print(-4 * (-9) ** 2 - 8 * -9 - 1)
<|/tool|>
<|A|>−253<|/A|><|endoftext|>
```

```record
stage: 5.1.3
lane: sub_quad_sm_negative_a
seed: 141
source: sampler
tool: python
kind: value
tokens: 78
---
What is the value of $−3x^2 − 5x − 1$, $x = 9$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((-3 * x ** 2 - 5 * x - 1).subs(x, 9))
<|/tool|>
<|A|>−289<|/A|><|endoftext|>
```

```lane
stage: 5.1.3
lane: sub_quad_sm_boundary sub_quad_sm_zero_const sub_quad_sm_zero_linear sub_quad_sm_zero_x
tool: python
type: int
op: eval_at(m1, m2)
```

```record
stage: 5.1.3
lane: sub_quad_sm_boundary
seed: 19
source: beside
tool: python
kind: value
note: §8 B-3: 37/47 old draws are copies (x in {0, ±1}); the sibling puts x at the ends of the range (x changed from 0 to 5)
tokens: 40
---
Determine the value of $x^2 − x$, $x = 5$?
<|tool|>python
print(5 ** 2 - 5)
<|/tool|>
<|A|>20<|/A|><|endoftext|>
```

```record
stage: 5.1.3
lane: sub_quad_sm_zero_const
seed: 9
source: beside
tool: python
kind: value
note: §8 B-3: 36/66 old draws are copies (x in {0, ±1}); the sibling draws |x| ≥ 2 (x changed from −1 to −6)
tokens: 34
---
Figure out $x^2$, $x = −6$?
<|tool|>python
print((-6) ** 2)
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

```record
stage: 5.1.3
lane: sub_quad_sm_zero_linear
seed: 13
source: beside
tool: python
kind: value
note: §8 B-3: 39/65 old draws are copies (x in {0, ±1}); the sibling draws |x| ≥ 2 (x changed from −1 to 4)
tokens: 36
---
Calculate $3x^2$, $x = 4$?
<|tool|>python
print(3 * 4 ** 2)
<|/tool|>
<|A|>48<|/A|><|endoftext|>
```

```record
stage: 5.1.3
lane: sub_quad_sm_zero_x
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: the old lane draws x = 0 only; the sibling draws x ≠ 0 (x changed from 0 to 3)
tokens: 37
---
Work out $2x^2$, $x = 3$?
<|tool|>python
print(2 * 3 ** 2)
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

### 5.1.4 Substitution Quadratic Large

Largest admitted record of seeds 1-400: seed 193, 90 tokens.

```lane
stage: 5.1.4
lane: sub_quad_lg_boundary sub_quad_lg_general sub_quad_lg_negative_a sub_quad_lg_zero_const sub_quad_lg_zero_linear sub_quad_lg_zero_x
tool: python
type: int
degenerate: search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+\$[^$]*\$x = 1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+\$[^$]*\$x = [−-]1\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ x \+ 1\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+\$[^$]*\$x = [−-]1\$', q) or search(r'\$x\^[−-]?[\d,.]+\$[^$]*\$x = 1\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ \+ x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x [−-] 1\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] x\$[^$]*\$x = 1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x \+ 1\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ x [−-] [−-]?[\d,.]+\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ \+ [−-]?[\d,.]+x [−-] 1\$[^$]*\$x = 1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] x [−-] 1\$[^$]*\$x = 0\$', q) or search(r'\$[−-]x\^[−-]?[\d,.]+ [−-] x [−-] [−-]?[\d,.]+\$[^$]*\$x = [−-]1\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ \+ x\$[^$]*\$x = 0\$', q) or search(r'\$[−-]?[\d,.]+x\^[−-]?[\d,.]+ [−-] x\$[^$]*\$x = 0\$', q) or search(r'\$x\^[−-]?[\d,.]+ [−-] x \+ [−-]?[\d,.]+\$[^$]*\$x = 0\$', q)
degenerate: any(abs(sa * a * x * x + sb * b * sx * x + sc * c) >= 100000 for pa in [search('\\$−?[\\d,]+x\\^', q)] for a in [pa * n[0] + 1 - pa] for pb in [search('[+−] [\\d,]+x[ $]', q)] for b in [pb * n[pa + 1] + search('[+−] [\\d,]*x[ $]', q) - pb] for c in [search('[+−] [\\d,]+\\$', q) * n[-2]] for x in [n[-1]] for sa in [(1 - 2 * search('\\$−', q))] for sb in [(1 - 2 * search('− [\\d,]*x[ $]', q))] for sc in [(1 - 2 * search('− [\\d,]+\\$', q))] for sx in [(1 - 2 * search('x = −', q))])
op: eval_at(m1, m2)
```

```record
stage: 5.1.4
lane: sub_quad_lg_boundary
seed: 244
source: sampler
tool: python
kind: value
tokens: 71
---
Evaluate $10x^2 − 10x − 100$, $x = 100$?
<|tool|>python
print(10 * 100 ** 2 - 10 * 100 - 100)
<|/tool|>
<|A|>98,900<|/A|><|endoftext|>
```

```record
stage: 5.1.4
lane: sub_quad_lg_negative_a
seed: 324
source: sampler
tool: python
kind: value
tokens: 74
---
Figure out $−10x^2 − 81x − 999$, $x = −100$?
<|tool|>python
print(-10 * (-100) ** 2 - 81 * -100 - 999)
<|/tool|>
<|A|>−92,899<|/A|><|endoftext|>
```

```record
stage: 5.1.4
lane: sub_quad_lg_zero_const
seed: 340
source: sampler
tool: python
kind: value
tokens: 67
---
Determine the value of $18x^2$, $x = 35$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((18 * x ** 2).subs(x, 35))
<|/tool|>
<|A|>22,050<|/A|><|endoftext|>
```

```record
stage: 5.1.4
lane: sub_quad_lg_zero_x
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: the old lane draws x = 0 only; the sibling draws x ≠ 0 (x changed from 0 to 7)
tokens: 38
---
Work out $3x^2$, $x = 7$?
<|tool|>python
print(3 * 7 ** 2)
<|/tool|>
<|A|>147<|/A|><|endoftext|>
```

```record
stage: 5.1.4
lane: sub_quad_lg_negative_a
seed: 193
source: sampler
tool: python
kind: value
tokens: 90
---
Find the value of $−10x^2 − 35x − 950$, $x = 95$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((-10 * x ** 2 - 35 * x - 950).subs(x, 95))
<|/tool|>
<|A|>−94,525<|/A|><|endoftext|>
```

```record
stage: 5.1.4
lane: sub_quad_lg_general
seed: 2
source: sampler
tool: python
kind: value
tokens: 61
---
Evaluate $10x^2 + x + 191$, $x = 99$?
<|tool|>python
print(10 * 99 ** 2 + 99 + 191)
<|/tool|>
<|A|>98,300<|/A|><|endoftext|>
```

```record
stage: 5.1.4
lane: sub_quad_lg_zero_linear
seed: 16
source: sampler
tool: python
kind: value
tokens: 64
---
Work out $10x^2$, $x = −28$?
<|tool|>python
import sympy
x = sympy.symbols('x')
print((10 * x ** 2).subs(x, -28))
<|/tool|>
<|A|>7,840<|/A|><|endoftext|>
```

## 6. Contract check

The program is a transcription of the visible question: the polynomial as the
question writes it, with `x` replaced by the question's value. No value from the
generator enters it, so the question fixes the program.

| choice | fixed by |
|---|---|
| template | the expression shape the question writes (which terms, a coefficient written or implied); one `bind:` line per shape, selected by a regex over the `$…$` spans |
| slot values | question numbers with their signs (`sN`); `@k` = the question's binary operator (`oN`) |
| negative base | `#(k)` parenthesizes a negative value before `**` (STYLE.md §8.4.2) |
| names | none: `x` is a numeral given by the question and is written in place (STYLE.md §4.3) |
| output | `print` of an `int` (STYLE.md §4.4) |
| guess | the DSL answer, U+2212 minus, thousands commas (STYLE.md §3) |

Hidden choices: none. Two draws with the same question have the same answer
(the answer is a function of the question). The degenerate draws are selected by
the question alone (the predicates never read the answer, STYLE.md §6.4).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **The `zero_x` lanes draw `x ≠ 0`, or the sibling drops them.** At `x = 0` every term of `ax^2` vanishes, so every draw answers `0`, the given value of `x`. The corrected lane is the `zero_linear` lane's shape at a nonzero `x`. | 5.1.3 `sub_quad_sm_zero_x` 70/70 draws answer `0` (seed 1 `$2x^2$, $x = 0$`); 5.1.4 `sub_quad_lg_zero_x` 70/70 (seed 1 `$3x^2$, $x = 0$`) | **yes**: both lanes are `beside` |
| B-2 | **No structural copy.** The sibling draws no instance whose answer is a number the question writes, or its negative, for every value of its other numbers: `x = 0` (the answer is the constant term with its sign), `ax` at `x = ±1`, `ax^2` at `x = ±1` (the answer is `a`), a bare `x` or `−x`. | Found by perturbation (§9 D-1): 5.1.1 37/400, 5.1.2 8/400, 5.1.3 41/152 record-lane draws, 5.1.4 46/330. Seeds: 5.1.1 seed 17 `$5x + 8$, $x = 0$` → 8; seed 28 `$9x − 4$, $x = 0$` → −4. Admission drops them (`degenerate:`). | no: the lanes keep their other draws |
| B-3 | **Most draws of a lane are not copies.** Three 5.1.3 lanes evaluate at `x ∈ {0, ±1}` so often that B-2 would drop more than half of their draws, over the floor of STYLE.md §6.4 (L66): `zero_linear` 39/65, `zero_const` 36/66, `boundary` 37/47. The sibling draws `|x| ≥ 2` (the boundary lane: `x` at the ends of its range). | seed 13 `$3x^2$, $x = −1$` → 3; seed 9 `$x^2$, $x = −1$` → 1; seed 19 `$x^2 − x$, $x = 0$` → 0. The `zero_const` lane never writes a linear term either (66/66 draws are `ax^2`), so it duplicates `zero_linear`. | **yes**: the three lanes are `beside` |
| B-4 | The DSL trace of `x = 0` and of a bare `x` is a one-line copy; with B-1 and B-2 it no longer occurs. | seed 98 of 5.1.1 `$x$`, `$x = −8$` → `−8` | no (DSL trace only) |

## 9. Conventions

- **D-1. Structural copies are degenerate (§8 B-2).** A draw is degenerate when
  its answer is one of the numbers the question writes, or the negative of
  one, for every value of the question's other numbers. The sign clause
  matters: without it, `$x + 99 = 0$` → `−99` stayed while `$x − 99 = 0$` → `99`
  went, and the tool channel would keep a lane whose every kept answer is a
  sign flip of a given. The predicates were found mechanically: each draw's
  question had every number other than 0, 1 and an exponent replaced by a random
  value 8 times, the lane's program was filled and run on each, and a draw whose
  8 answers were all numbers of their questions is a structural copy. The
  `degenerate:` line is the disjunction of the question shapes (with their 0/1
  literals and operators) of those draws. It extends the band-4 precedent
  (`a × 1`, `a ÷ 1`, `a ÷ a` are degenerate) to polynomials. Rejected: dropping
  every draw whose answer happens to equal a question number (a coincidence such
  as `$x^2 + 4$`, `$x = −1$` → `5` is real work); keeping the copies (the guess
  is copyable, and CLAUDE.md's leak audit counts them).
- **D-2. One template per expression shape.** The question's own expression
  changes shape when a coefficient is 0 or ±1 (STYLE.md §8.4.2), so the lane
  block lists the shapes the lanes draw. A sign is not a shape: `sN` carries it.
  Rejected: signed coefficients `cN` with one template (`8 * 7 + -7` is not the
  question's `8x − 7`).
- **D-3. No default bind line.** Every `bind:` line has a predicate, so a shape
  that seeds 1-400 never drew is rejected at admission instead of being filled
  by the most common template.

## 10. Open questions for the maintainer

1. B-3 makes three 5.1.3 lanes `beside` because B-2 would drop more than half
   of each lane's draws. STYLE.md §6.4 states the floor per lane; the linter's
   L66 measures it per lane block (all the lanes one block lists), under which
   the old block of all six lanes passed at 178/400. I applied the per-lane
   reading. A maintainer ruling that names L66 and 5.1.3 would let the three lanes
   stay `record` with their clean draws (26, 30 and 10 draws).

## 11. Not verified

- The degenerate predicates rest on 8 random perturbations per draw; a shape
  whose copy property fails only for rare values could be misclassified. No
  such shape was seen when the predicates were re-checked against the draws.
- The beside records are my design of the sibling lanes; no sibling generator
  exists.
- Review-only rules this file relies on (STYLE.md §10): the program transcribes
  the question (§4.3); shortest faithful form (§9).
- Lint and admission results: see the leaf report of L5 (gates file
  `/tmp/claude-1000/b26/gates/L5.md`); this file does not restate a count that
  can go stale.
