# Trace family: algebra.functions (band 5)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L5 of the bands 2-6 build); 5.11.3 re-judged and the 5.11.1/5.11.2 bind lines extended at v2.3 (2026-09-27, leaf LET). The lint and admission results are in the LET leaf report.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Authors: L5, LET. Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family evaluates function notation (5.11.1, 5.11.2) and states a domain
(5.11.3). The evaluation lanes have records: one `print` of the body at the
arguments. The domain lanes are `none`: the answer is a condition (`x ≠ −99`,
`y ≠ ±8`), which no comparator type reads, and five of the eight lanes are also
a LEAK (§8 B-2, B-4). The v2.3 letter slot does not change this: the letter is
not what blocks them.

## 1. Substages covered

The band-5 substages of `src/olympiad_data/generators/algebra/functions.py`.
The module's band-6 substages (6.14.x) belong to another family file; this file
declares `stages:` (STYLE.md §8.3, L77).

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 5.11.1 | Function Eval | `func_notation` (`FuncNotationGenerator`, `functions.py:94`) | `f(x) = <polynomial>`, evaluate `f(v)`; one lane |
| 5.11.2 | Multi-Variable Functions | `func_multi_var` (`FuncMultiVarGenerator`, `functions.py:212`) | `g(y, z) = ay + bz + c`, evaluate `g(u, v)`; one lane |
| 5.11.3 | Function Domain | `func_domain` (`FuncDomainGenerator`, `functions.py:302`) | the domain of `a/(x ± b)`, `a/(x² − b²)` or `√(x ± b)` |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/functions.py
stages: 5.11.1 5.11.2 5.11.3
stage | lane | tool | status | note
5.11.1 | func_notation | python | record | 375/400 admitted, 153 distinct answers; degenerate: structural copies 25/400 (§8 B-1)
5.11.2 | func_multi_var | python | record | 399/400 admitted, 150 distinct answers; degenerate: structural copies 1/400 (§8 B-1)
5.11.3 | func_domain_simple_boundary | python | none | §6.2 the tool cannot state it: the answer is a condition (`x ≠ −99`), which no comparator type reads (§8 B-2); and the boundary is the stated number's negative in 47/47 draws, a LEAK (§8 B-4)
5.11.3 | func_domain_simple_positive | python | none | §6.2 the tool cannot state it: the answer is a condition (`x ≠ 3`), which no comparator type reads (§8 B-2); and the boundary is the stated number's negative in 53/53 draws, a LEAK (§8 B-4)
5.11.3 | func_domain_squared_small | python | none | §6.2 the tool cannot state it: the answer is a condition with a ± (`y ≠ ±8`); a program prints no ±, and no comparator type reads a condition (§8 B-2)
5.11.3 | func_domain_squared_boundary | python | none | §6.2 the tool cannot state it: the answer is a condition with a ± (`y ≠ ±99`); a program prints no ±, and no comparator type reads a condition (§8 B-2)
5.11.3 | func_domain_simple_negative | python | none | §6.2 the tool cannot state it: the answer is a condition (`z ≠ −1`), which no comparator type reads (§8 B-2); and the boundary is the stated number's negative in 56/56 draws, a LEAK (§8 B-4)
5.11.3 | func_domain_sqrt_positive | python | none | §6.2 the tool cannot state it: the answer is a condition (`t ≥ 11`), which no comparator type reads (§8 B-2); and the boundary is the stated number's negative in 55/55 draws, a LEAK (§8 B-4); 'excluded inputs' questions get the allowed set (§8 B-5)
5.11.3 | func_domain_sqrt_zero | python | none | §6.2 a constant no sibling of this shape can fix: `√(z + 0)` always answers `<letter> ≥ 0` (4 distinct answers in 47 draws, one per letter), and the answer is a condition no comparator type reads (§8 B-2, B-3)
5.11.3 | func_domain_sqrt_negative | python | none | §6.2 the tool cannot state it: the answer is a condition (`z ≥ −5`), which no comparator type reads (§8 B-2); and the boundary is the stated number's negative in 47/47 draws, a LEAK (§8 B-4); 'excluded inputs' questions get the allowed set (§8 B-5)
```

## 2. Tool

`python` for every lane. Band 5 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 5.11.1 Function Eval

```text
===== seed 1  tokens 72  answer '4'
Work out $h(n) = 2n − 6$, $h(5)$?
<|S|>
<|0|> $h(5) = 2(5) − 6$
<|1|> $2 × 5 = 10$
<|2|> $10 − 6 = 4$
<|/S|>
<|A|>
4
<|/A|>

===== seed 2  tokens 96  answer '25'
Evaluate $f(x) = 2x² − x − 3$, $f(4)$?
<|S|>
<|0|> $f(4) = 2(4)² − (4) − 3$
<|1|> $x² = 16$
<|2|> $2 × 16 = 32$
<|3|> $32 − 4 − 3 = 25$
<|/S|>
<|A|>
25
<|/A|>
```

### 5.11.2 Multi-Variable Functions

```text
===== seed 1  tokens 110  answer '−41'
Work out $g(y, z) = 2y + 8z + 3$, $g(−2, −5)$?
<|S|>
<|0|> $g(−2, −5) = 2 × −2 + 8 × −5 + 3$
<|1|> $2 × −2 = −4$
<|2|> $8 × −5 = −40$
<|3|> $−4 − 40 + 3 = −41$
<|/S|>
<|A|>
−41
<|/A|>

===== seed 2  tokens 111  answer '24'
Evaluate $f(y, x) = −6y + 5x − 3$, $f(−7, −3)$?
<|S|>
<|0|> $f(−7, −3) = −6 × −7 + 5 × −3 − 3$
<|1|> $−6 × −7 = 42$
<|2|> $5 × −3 = −15$
<|3|> $42 − 15 − 3 = 24$
<|/S|>
<|A|>
24
<|/A|>
```

### 5.11.3 Function Domain

```text
===== seed 1  tokens 67  answer 'x ≠ −99'
Determine all valid inputs for $G(x) = 5/(x + 99)$?
<|S|>
<|0|> $x + 99 = 0$
<|1|> $x = −99$
<|2|> $x ≠ −99$
<|/S|>
<|A|>
x ≠ −99
<|/A|>

===== seed 2  tokens 62  answer 'x ≠ 3'
Find all allowed inputs for $f(x) = 6/(x − 3)$?
<|S|>
<|0|> $x − 3 = 0$
<|1|> $x = 3$
<|2|> $x ≠ 3$
<|/S|>
<|A|>
x ≠ 3
<|/A|>
```


## 4. Instance and IR

```text
5.11.1  f(t) := a·t^2 + b·t + c (terms dropped when 0), arg v    query := f(v)   type int
5.11.2  g(u, w) := a·u + b·w + c, args (p, q)                     query := g(p, q) type int
5.11.3  f(t) := a/(t ± b) | a/(t^2 − b^2) | √(t ± b)              query := domain  (no type)
```

Class lines in §1. The generator draws the function and parameter letters per
draw.

## 5. Tool records

Every program evaluates the function's body at the question's arguments: the
body is transcribed in its own order, and each parameter is replaced by the
argument in the same position. The function and parameter letters change per
draw, so each `bind:` line captures them (`([^\W\d_])`) and matches the call
by back-reference; the program writes no letter. The question drops a zero
term and writes a coefficient ±1 as `x` or `−x`, so the block lists one
template per body shape (`====`), selected by its own `bind:` line. A negative
argument is the base of a power only in parentheses (`#(k)`).
### 5.11.1 Function Eval

Largest admitted record of seeds 1-400: seed 376, 86 tokens.

```lane
stage: 5.11.1
lane: func_notation
tool: python
type: int
degenerate: search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2 [−-] [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2² \+ [−-]?[\d,.]+\2 \+ [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]\2\$[^$]*\$\1\([−-]?[\d,.]+\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]\2 \+ [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2\$[^$]*\$\1\(1\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2² [−-] [−-]?[\d,.]+\2\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2 \+ [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = \2² \+ [−-]?[\d,.]+\2 [−-] [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = \2\$[^$]*\$\1\([−-]?[\d,.]+\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2² [−-] [−-]?[\d,.]+\2 \+ [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = \2² [−-] [−-]?[\d,.]+\2 [−-] 1\$[^$]*\$\1\(1\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2² [−-] [−-]?[\d,.]+\2 [−-] [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = \2 \+ 1\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = \2 \+ [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]\2 [−-] [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2² \+ [−-]?[\d,.]+\2 [−-] [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]\2 [−-] 1\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2² [−-] [−-]?[\d,.]+\2 [−-] 1\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = \2² [−-] \2 [−-] 1\$[^$]*\$\1\(1\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2² \+ [−-]?[\d,.]+\2 [−-] 1\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2\$[^$]*\$\1\([−-]1\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2 \+ 1\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]\2² [−-] [−-]?[\d,.]+\2 [−-] [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_])\) = [−-]?[\d,.]+\2² [−-] \2 \+ [−-]?[\d,.]+\$[^$]*\$\1\(0\)\$', q)
declare: functions=all
op: eval_at(m1, m2)
```

```record
stage: 5.11.1
lane: func_notation
seed: 340
source: sampler
tool: python
kind: value
tokens: 80
---
Determine the value of $φ(n) = −5n² + 9n − 1$, $φ(−3)$?
<|tool|>python
import sympy
n = sympy.symbols('n')
print((-5 * n ** 2 + 9 * n - 1).subs(n, -3))
<|/tool|>
<|A|>−73<|/A|><|endoftext|>
```

```record
stage: 5.11.1
lane: func_notation
seed: 216
source: sampler
tool: python
kind: value
tokens: 81
---
What is the value of $F(k) = 4k² − 9k + 3$, $F(−4)$?
<|tool|>python
import sympy
k = sympy.symbols('k')
print((4 * k ** 2 - 9 * k + 3).subs(k, -4))
<|/tool|>
<|A|>103<|/A|><|endoftext|>
```

```record
stage: 5.11.1
lane: func_notation
seed: 376
source: sampler
tool: python
kind: value
tokens: 86
---
What is the value of $φ(t) = −5t² + 4t + 3$, $φ(−3)$?
<|tool|>python
import sympy
t = sympy.symbols('t')
print(sympy.Lambda(t, -5 * t ** 2 + 4 * t + 3)(-3))
<|/tool|>
<|A|>−54<|/A|><|endoftext|>
```

### 5.11.2 Multi-Variable Functions

Largest admitted record of seeds 1-400: seed 4, 95 tokens.

```lane
stage: 5.11.2
lane: func_multi_var
tool: python
type: int
degenerate: search(r'\$([^\W\d_])\(([^\W\d_]), ([^\W\d_])\) = [−-]?[\d,.]+\2 \+ \3\$[^$]*\$\1\(0, [−-]?[\d,.]+\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_]), ([^\W\d_])\) = [−-]?[\d,.]+\2 [−-] \3 [−-] [−-]?[\d,.]+\$[^$]*\$\1\(0, 0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_]), ([^\W\d_])\) = [−-]?[\d,.]+\2 \+ \3 \+ 1\$[^$]*\$\1\([−-]1, [−-]1\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_]), ([^\W\d_])\) = [−-]?[\d,.]+\2 \+ [−-]?[\d,.]+\3 \+ [−-]?[\d,.]+\$[^$]*\$\1\(0, 0\)\$', q) or search(r'\$([^\W\d_])\(([^\W\d_]), ([^\W\d_])\) = [−-]?[\d,.]+\2 [−-] [−-]?[\d,.]+\3 \+ [−-]?[\d,.]+\$[^$]*\$\1\(0, 0\)\$', q)
op: eval_at(m1, m2)
```

```record
stage: 5.11.2
lane: func_multi_var
seed: 340
source: sampler
tool: python
kind: value
tokens: 90
---
Determine the value of $F(y, t) = −9y − 5t + 1$, $F(−1, 8)$?
<|tool|>python
import sympy
y, t = sympy.symbols('y t')
print((-9 * y - 5 * t + 1).subs({y: -1, t: 8}))
<|/tool|>
<|A|>−30<|/A|><|endoftext|>
```

```record
stage: 5.11.2
lane: func_multi_var
seed: 4
source: sampler
tool: python
kind: value
tokens: 95
---
What is the value of $g(t, x) = 7t − 3x − 7$, $g(−8, 4)$?
<|tool|>python
import sympy
t, x = sympy.symbols('t x')
print(sympy.Lambda((t, x), 7 * t - 3 * x - 7)(-8, 4))
<|/tool|>
<|A|>−75<|/A|><|endoftext|>
```


### 5.11.3 Function Domain

No lane of this substage has a record (§1 coverage, §8 B-2).

## 6. Contract check

| choice | fixed by |
|---|---|
| template | the body's shape as the question writes it; one `bind:` line per shape |
| slot values | the body's numbers and the call's arguments, with their signs |
| names | none in the program: each parameter is replaced by its argument |
| output | an `int` |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **No structural copy.** The sibling draws no call whose value is a number the question writes for any coefficients: `f(0)` (the answer is the constant term, or 0), `f(1)` of `ax`, `g(0, v)` of `ay + z`. | 5.11.1 15/400 draws: seed 23 `$G(x) = 3x² + 3x + 7$, $G(0)$` → 7; seed 62 `$h(x) = 4x$, $h(1)$` → 4. 5.11.2 1/400: seed 177 `$g(w, s) = 4w + s$, $g(0, −6)$` → −6. Admission drops them (`degenerate:`) | no |
| B-2 | **A domain answer the tool can check.** The answer is a set of reals written as a condition (`x ≠ −99`, `y ≠ ±8`, `t ≥ 11`). STYLE.md §7 has no condition or interval type, a program prints no `±`, and a `read:` line that drops the letter fails L88. The v2.3 letter slot states the letter in a program; it does not give the comparator a way to read the condition. The sibling asks for the excluded value(s) or the boundary (`{−8, 8}`, `11`), a value the `rational` or `set` type reads, or STYLE adds a condition type. | seed 1 `$G(x) = 5/(x + 99)$` → `x ≠ −99`; seed 3 `$G(y) = 3/(y² − 64)$` → `y ≠ ±8`; seed 7 `$g(t) = √(t − 11)$` → `t ≥ 11` | **yes**: 8 lanes `none` |
| B-3 | 5.11.3 `sqrt_zero` writes `√(z + 0)`: the sibling writes `√z`. Its answer is `<letter> ≥ 0` at every draw, so the sibling folds it into a sqrt lane with a non-zero shift. | seed 9 | no |
| B-4 | **No LEAK in the boundary.** In `a/(x ± b)` and `√(x ± b)` the boundary is the stated `b` or its negative at every draw, so a boundary-value sibling (B-2) still copies it. The sibling writes `a/(cx + d)` or `√(cx + d)` with `c ≠ ±1`, so the boundary `−d/c` is computed. | simple lanes 156/156, sqrt_positive 55/55, sqrt_negative 47/47 draws in seeds 1-400; seed 1 `x + 99` → `x ≠ −99` | **yes**, with B-2 |
| B-5 | **The question asks for what the answer states.** "Identify excluded inputs for $G(y) = √(y + 4)$" is answered `y ≥ −4`, the allowed inputs, not the excluded ones. The sibling asks "the domain" or answers the excluded set. | seed 24; 24 of 149 sqrt-lane draws in seeds 1-400 use an "excluded inputs" phrase | **yes**, with B-2 (a question/answer contradiction in the DSL stage too) |

## 9. Conventions

- **U-1. Parameters are replaced, not bound.** The function is used once, at
  one call, so STYLE.md §4.3 writes its body in place with each argument
  substituted. Rejected: `def`/`lambda` (banned, §4.3); binding the argument
  to the parameter name (a numeral is never bound).
- **N-1. The letter is not what blocks 5.11.3.** At v2.2 the domain lanes were
  `none` in part because a template had no letter slot. STYLE.md v2.3 adds one
  (`%k` bound to `vN`, §8.4.3), so a program can declare the question's
  letter. The lanes stay `none` for the comparator (B-2), and five of them are
  also a LEAK (B-4) and one a constant (B-3).

## 10. Open questions for the maintainer

1. Is a boundary value (B-2) an acceptable sibling for "find the domain", or
   should the comparator gain a condition type so the sibling can keep the
   DSL's answer form?

## 11. Not verified

- B-5's contradiction is measured on the DSL questions; it is filed in the LET
  leaf report, not fixed here (the generator is behind the repair policy).
- Lint and admission results: see the LET leaf report (gates file
  `/tmp/claude-1000/b26/gates/LET.md`); this file does not restate a count
  that can go stale.
