# Trace family: algebra.literal_equations

Status: written at [STYLE.md](../STYLE.md) v2.3 (2026-09-27, leaf L5 of the bands 2-6 build; lane blocks and records by leaf LET with the v2.3 letter slot). The lint result is in the LET leaf report.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Authors: L5 (§1-§4), LET (§5 on). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family solves a literal equation (every quantity a letter) for one named
letter. The answer is an expression in the other letters, `G − i` or
`p/(i − G)`. Every lane is `record`: the program declares the question's
letters as sympy symbols through the v2.3 letter slot (`%k` bound to `vN`,
STYLE.md §8.4.3), states the question's equation, and solves it for the letter
the question names (§9 C-1). The generator draws the letters fresh on every
draw from 68 (Latin and Greek), so no fixed template could state them.

## 1. Substages covered

All five substages of `src/olympiad_data/generators/algebra/literal_equations.py`.

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 5.8.1 | Literal Eq: Add/Sub | `literal_addsub` (`LiteralAddSubGenerator`, `literal_equations.py:157`) | `a + b = c`, `a − b = c` solved for one letter |
| 5.8.2 | Literal Eq: Mul/Div | `literal_muldiv` (`LiteralMulDivGenerator`, `literal_equations.py:220`) | `ab = c`, `a/b = c` solved for one letter |
| 5.8.3 | Literal Eq: Two-Step | `literal_two_step` (`LiteralTwoStepGenerator`, `literal_equations.py:293`) | `ab ± c = d`, `a/b ± c = d` solved for one letter |
| 5.8.4 | Literal Eq: Denominator | `literal_denominator` (`LiteralDenominatorGenerator`, `literal_equations.py:379`) | the target in a denominator: `a ± b/c = d`, `b/c ± a = d` |
| 5.8.5 | Literal Eq: Distribution | `literal_distribution` (`LiteralDistributionGenerator`, `literal_equations.py:464`) | `a(b ± c) = d` solved for the outer factor or an inner term |

Question shape: `<query> $<equation in letters>$ for $<letter>$?`.

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/literal_equations.py
stage | lane | tool | status | note
5.8.1 | literal_add_target_left | python | record | 91/91 admitted, 88 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.1 | literal_sub_minuend | python | record | 103/103 admitted, 102 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.1 | literal_sub_subtrahend | python | record | 95/95 admitted, 95 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.1 | literal_add_target_right | python | record | 111/111 admitted, 110 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.2 | literal_product_target_left | python | record | 91/91 admitted, 88 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.2 | literal_quotient_numerator | python | record | 103/103 admitted, 102 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.2 | literal_quotient_denominator | python | record | 95/95 admitted, 95 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.2 | literal_product_target_right | python | record | 111/111 admitted, 110 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.3 | literal_two_step_product_sub_right | python | record | 66/66 admitted, 66 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.3 | literal_two_step_product_add_right | python | record | 88/88 admitted, 88 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.3 | literal_two_step_quotient_sub | python | record | 67/67 admitted, 67 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.3 | literal_two_step_product_add_left | python | record | 59/59 admitted, 59 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.3 | literal_two_step_product_sub_left | python | record | 63/63 admitted, 63 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.3 | literal_two_step_quotient_add | python | record | 57/57 admitted, 57 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.4 | literal_denominator_minus_fraction | python | record | 93/93 admitted, 93 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.4 | literal_denominator_fraction_minus | python | record | 120/120 admitted, 120 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.4 | literal_denominator_fraction_plus | python | record | 83/83 admitted, 83 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.4 | literal_denominator_plus_fraction | python | record | 104/104 admitted, 104 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.5 | literal_distribution_sub_outer_factor | python | record | 66/66 admitted, 66 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.5 | literal_distribution_add_inner_first | python | record | 88/88 admitted, 88 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.5 | literal_distribution_sub_inner_second | python | record | 67/67 admitted, 67 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.5 | literal_distribution_add_outer_factor | python | record | 59/59 admitted, 59 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.5 | literal_distribution_add_inner_second | python | record | 63/63 admitted, 63 distinct answers; letters by the v2.3 letter slot (§9 C-1)
5.8.5 | literal_distribution_sub_inner_first | python | record | 57/57 admitted, 57 distinct answers; letters by the v2.3 letter slot (§9 C-1)
```

## 2. Tool

`python` for every lane. Band 5 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 5.8.1 Literal Eq: Add/Sub

```text
===== seed 1  tokens 59  answer 'G − i'
Find the root of $r + i = G$ for $r$?
<|S|>
<|0|> $r + i = G$
<|1|> $r + i − i = G − i$
<|2|> $r = G − i$
<|/S|>
<|A|>
G − i
<|/A|>

===== seed 2  tokens 61  answer 'k + l'
Solve for the unknown in $h − l = k$ for $h$?
<|S|>
<|0|> $h − l = k$
<|1|> $h − l + l = k + l$
<|2|> $h = k + l$
<|/S|>
<|A|>
k + l
<|/A|>
```

### 5.8.2 Literal Eq: Mul/Div

```text
===== seed 1  tokens 53  answer 'G/i'
Find the root of $ri = G$ for $r$?
<|S|>
<|0|> $ri = G$
<|1|> $ri/i = G/i$
<|2|> $r = G/i$
<|/S|>
<|A|>
G/i
<|/A|>

===== seed 2  tokens 57  answer 'kl'
Solve for the unknown in $h/l = k$ for $h$?
<|S|>
<|0|> $h/l = k$
<|1|> $h/l × l = kl$
<|2|> $h = kl$
<|/S|>
<|A|>
kl
<|/A|>
```

### 5.8.3 Literal Eq: Two-Step

```text
===== seed 1  tokens 61  answer '(p + G)/r'
Find the root of $ri − G = p$ for $i$?
<|S|>
<|0|> $ri − G = p$
<|1|> $ri = p + G$
<|2|> $i = (p + G)/r$
<|/S|>
<|A|>
(p + G)/r
<|/A|>

===== seed 2  tokens 63  answer '(U − k)/h'
Solve for the unknown in $hl + k = U$ for $l$?
<|S|>
<|0|> $hl + k = U$
<|1|> $hl = U − k$
<|2|> $l = (U − k)/h$
<|/S|>
<|A|>
(U − k)/h
<|/A|>
```

### 5.8.4 Literal Eq: Denominator

```text
===== seed 1  tokens 90  answer 'r/(G − p)'
Find the root of $G − r/i = p$ for $i$?
<|S|>
<|0|> $G − r/i = p$
<|1|> $−r/i = p − G$
<|2|> $r/i = G − p$
<|3|> $r = (G − p)i$
<|4|> $i = r/(G − p)$
<|/S|>
<|A|>
r/(G − p)
<|/A|>

===== seed 2  tokens 80  answer 'h/(U + k)'
Solve for the unknown in $h/l − k = U$ for $l$?
<|S|>
<|0|> $h/l − k = U$
<|1|> $h/l = U + k$
<|2|> $h = (U + k)l$
<|3|> $l = h/(U + k)$
<|/S|>
<|A|>
h/(U + k)
<|/A|>
```

### 5.8.5 Literal Eq: Distribution

```text
===== seed 1  tokens 77  answer 'p/(i − G)'
Find the root of $r(i − G) = p$ for $r$?
<|S|>
<|0|> $r(i − G) = p$
<|1|> $r(i − G)/(i − G) = p/(i − G)$
<|2|> $r = p/(i − G)$
<|/S|>
<|A|>
p/(i − G)
<|/A|>

===== seed 2  tokens 69  answer 'U/h − k'
Solve for the unknown in $h(l + k) = U$ for $l$?
<|S|>
<|0|> $h(l + k) = U$
<|1|> $l + k = U/h$
<|2|> $l = U/h − k$
<|/S|>
<|A|>
U/h − k
<|/A|>
```


## 4. Instance and IR

```text
letters := 3-4 distinct symbols drawn from 68 (Latin and Greek, both cases)
eq      := lhs = rhs                a fixed shape per lane, over those letters
target  := one letter of eq         named by the question ("for $r$")
answer  := sym solve(eq, target)    an expression in the other letters
answer_type = lexpr
```

The generator holds the letters and the shape per lane (class lines in §1).
The question writes the equation in one `$...$` span and the target in a
second: `$r + i = G$ for $r$`. Its letters in question order (STYLE.md §8.4.3
`vN`) are the equation's letters, then the target, so the target is always the
last letter and a lane never needs to know which side it stands on.

## 5. Tool records

Every substage has one lane block that covers all its lanes. The program
declares the equation's letters as sympy symbols, in question order, states
the question's equation with `sympy.Eq`, and prints the one solution for the
target letter (`sympy.solve(...)[0]`). It solves the equation as written: it
does not move terms or divide, which is the DSL channel's hand algorithm
(§8 B-2). The answer type is `lexpr` (STYLE.md §7, v2.3): the DSL writes a
product of letters by juxtaposition (`kl`, `(P − m)H`), and `lexpr` reads each
letter as a symbol. Every lane's shape is fixed, so each bind line checks the
whole equation shape and a question of another shape is `unbound_template`,
never a wrong fill. A substage whose lanes write two shapes (a product and a
quotient) has two program templates.

Records: the first draw of each lane in seeds 1-400, and the largest record
of each block.

### 5.8.1 Literal Eq: Add/Sub

Largest admitted record of seeds 1-400: seed 301, 81 tokens.

```lane
stage: 5.8.1
lane: literal_add_target_left literal_add_target_right literal_sub_minuend literal_sub_subtrahend
tool: python
type: lexpr
op: solve_for(m1, m2)
```

```record
stage: 5.8.1
lane: literal_add_target_left
seed: 1
source: sampler
tool: python
kind: value
tokens: 72
---
Find the root of $r + i = G$ for $r$?
<|tool|>python
import sympy
r, i, G = sympy.symbols('r i G')
print(sympy.solve(sympy.Eq(r + i, G), r)[0])
<|/tool|>
<|A|>G − i<|/A|><|endoftext|>
```

```record
stage: 5.8.1
lane: literal_sub_minuend
seed: 2
source: sampler
tool: python
kind: value
tokens: 74
---
Solve for the unknown in $h − l = k$ for $h$?
<|tool|>python
import sympy
h, l, k = sympy.symbols('h l k')
print(sympy.solve(sympy.Eq(h - l, k), h)[0])
<|/tool|>
<|A|>k + l<|/A|><|endoftext|>
```

```record
stage: 5.8.1
lane: literal_sub_subtrahend
seed: 3
source: sampler
tool: python
kind: value
tokens: 70
---
Solve $E − q = V$ for $q$?
<|tool|>python
import sympy
E, q, V = sympy.symbols('E q V')
print(sympy.solve(sympy.Eq(E - q, V), q)[0])
<|/tool|>
<|A|>E − V<|/A|><|endoftext|>
```

```record
stage: 5.8.1
lane: literal_add_target_right
seed: 8
source: sampler
tool: python
kind: value
tokens: 68
---
Solve for the unknown in $D + V = W$ for $V$?
<|tool|>python
import sympy
D, V, W = sympy.symbols('D V W')
print(sympy.solve(D + V - W, V)[0])
<|/tool|>
<|A|>W − D<|/A|><|endoftext|>
```

```record
stage: 5.8.1
lane: literal_sub_minuend
seed: 337
source: sampler
tool: python
kind: value
tokens: 76
---
Work out the solution to $z − ρ = χ$ for $z$?
<|tool|>python
import sympy
z, ρ, χ = sympy.symbols('z ρ χ')
print(sympy.solve(z - ρ - χ, z)[0])
<|/tool|>
<|A|>χ + ρ<|/A|><|endoftext|>
```

```record
stage: 5.8.1
lane: literal_add_target_left
seed: 367
source: sampler
tool: python
kind: value
tokens: 77
---
Solve for the unknown in $e + ω = ν$ for $e$?
<|tool|>python
import sympy
e, ω, ν = sympy.symbols('e ω ν')
print(sympy.solve(e + ω - ν, e)[0])
<|/tool|>
<|A|>ν − ω<|/A|><|endoftext|>
```

```record
stage: 5.8.1
lane: literal_add_target_right
seed: 301
source: sampler
tool: python
kind: value
tokens: 81
---
Give the solution of $Z + ρ = ι$ for $ρ$?
<|tool|>python
import sympy
Z, ρ, ι = sympy.symbols('Z ρ ι')
print(sympy.solve(sympy.Eq(Z + ρ, ι), ρ)[0])
<|/tool|>
<|A|>ι − Z<|/A|><|endoftext|>
```

### 5.8.2 Literal Eq: Mul/Div

Largest admitted record of seeds 1-400: seed 332, 89 tokens.

```lane
stage: 5.8.2
lane: literal_product_target_left literal_product_target_right literal_quotient_denominator literal_quotient_numerator
tool: python
type: lexpr
exclude: search(r'\$or ', q)
op: solve_for(m1, m2)
```

```record
stage: 5.8.2
lane: literal_product_target_left
seed: 1
source: sampler
tool: python
kind: value
tokens: 70
---
Find the root of $ri = G$ for $r$?
<|tool|>python
import sympy
r, i, G = sympy.symbols('r i G')
print(sympy.solve(sympy.Eq(r * i, G), r)[0])
<|/tool|>
<|A|>G/i<|/A|><|endoftext|>
```

```record
stage: 5.8.2
lane: literal_quotient_numerator
seed: 2
source: sampler
tool: python
kind: value
tokens: 66
---
Solve for the unknown in $h/l = k$ for $h$?
<|tool|>python
import sympy
h, l, k = sympy.symbols('h l k')
print(sympy.solve(h / l - k, h)[0])
<|/tool|>
<|A|>kl<|/A|><|endoftext|>
```

```record
stage: 5.8.2
lane: literal_quotient_denominator
seed: 3
source: sampler
tool: python
kind: value
tokens: 81
---
Solve $E/q = V$ for $q$?
<|tool|>python
import sympy
E, V = sympy.symbols('E V')
q = sympy.symbols('q', real=True)
print(sympy.solve(sympy.Eq(E / q, V), q)[0])
<|/tool|>
<|A|>E/V<|/A|><|endoftext|>
```

```record
stage: 5.8.2
lane: literal_product_target_right
seed: 8
source: sampler
tool: python
kind: value
tokens: 73
---
Solve for the unknown in $DV = W$ for $V$?
<|tool|>python
import sympy
D, V, W = sympy.symbols('D V W')
print(sympy.solve(sympy.Eq(D * V, W), V)[0])
<|/tool|>
<|A|>W/D<|/A|><|endoftext|>
```

```record
stage: 5.8.2
lane: literal_quotient_numerator
seed: 337
source: sampler
tool: python
kind: value
tokens: 73
---
Work out the solution to $z/ρ = χ$ for $z$?
<|tool|>python
import sympy
z, ρ, χ = sympy.symbols('z ρ χ')
print(sympy.solve(z / ρ - χ, z)[0])
<|/tool|>
<|A|>χρ<|/A|><|endoftext|>
```

```record
stage: 5.8.2
lane: literal_quotient_denominator
seed: 332
source: sampler
tool: python
kind: value
tokens: 89
---
Find the root of $F/χ = ω$ for $χ$?
<|tool|>python
import sympy
F, ω = sympy.symbols('F ω')
χ = sympy.symbols('χ', real=True)
print(sympy.solve(sympy.Eq(F / χ, ω), χ)[0])
<|/tool|>
<|A|>F/ω<|/A|><|endoftext|>
```

### 5.8.3 Literal Eq: Two-Step

Largest admitted record of seeds 1-400: seed 109, 91 tokens.

```lane
stage: 5.8.3
lane: literal_two_step_product_add_left literal_two_step_product_add_right literal_two_step_product_sub_left literal_two_step_product_sub_right literal_two_step_quotient_add literal_two_step_quotient_sub
tool: python
type: lexpr
op: solve_for(m1, m2)
```

```record
stage: 5.8.3
lane: literal_two_step_product_sub_right
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Find the root of $ri − G = p$ for $i$?
<|tool|>python
import sympy
r, i, G, p = sympy.symbols('r i G p')
print(sympy.solve(r * i - G - p, i)[0])
<|/tool|>
<|A|>(p + G)/r<|/A|><|endoftext|>
```

```record
stage: 5.8.3
lane: literal_two_step_product_add_right
seed: 2
source: sampler
tool: python
kind: value
tokens: 76
---
Solve for the unknown in $hl + k = U$ for $l$?
<|tool|>python
import sympy
h, l, k, U = sympy.symbols('h l k U')
print(sympy.solve(h * l + k - U, l)[0])
<|/tool|>
<|A|>(U − k)/h<|/A|><|endoftext|>
```

```record
stage: 5.8.3
lane: literal_two_step_quotient_sub
seed: 3
source: sampler
tool: python
kind: value
tokens: 80
---
Solve $E/q − V = λ$ for $E$?
<|tool|>python
import sympy
E, q, V, λ = sympy.symbols('E q V λ')
print(sympy.solve(sympy.Eq(E / q - V, λ), E)[0])
<|/tool|>
<|A|>(λ + V)q<|/A|><|endoftext|>
```

```record
stage: 5.8.3
lane: literal_two_step_product_add_left
seed: 6
source: sampler
tool: python
kind: value
tokens: 78
---
Determine the value in $kν + H = e$ for $k$?
<|tool|>python
import sympy
k, ν, H, e = sympy.symbols('k ν H e')
print(sympy.solve(k * ν + H - e, k)[0])
<|/tool|>
<|A|>(e − H)/ν<|/A|><|endoftext|>
```

```record
stage: 5.8.3
lane: literal_two_step_product_sub_left
seed: 17
source: sampler
tool: python
kind: value
tokens: 82
---
Determine the unknown in $χβ − M = U$ for $χ$?
<|tool|>python
import sympy
χ, β, M, U = sympy.symbols('χ β M U')
print(sympy.solve(sympy.Eq(χ * β - M, U), χ)[0])
<|/tool|>
<|A|>(U + M)/β<|/A|><|endoftext|>
```

```record
stage: 5.8.3
lane: literal_two_step_quotient_add
seed: 20
source: sampler
tool: python
kind: value
tokens: 82
---
Find all solutions to $t/H + m = P$ for $t$?
<|tool|>python
import sympy
t, H, m, P = sympy.symbols('t H m P')
print(sympy.solve(sympy.Eq(t / H + m, P), t)[0])
<|/tool|>
<|A|>(P − m)H<|/A|><|endoftext|>
```

```record
stage: 5.8.3
lane: literal_two_step_product_add_right
seed: 70
source: sampler
tool: python
kind: value
tokens: 90
---
Find all solutions to $pL + ι = η$ for $L$?
<|tool|>python
import sympy
p, L, ι, η = sympy.symbols('p L ι η')
print(sympy.solve(sympy.Eq(p * L + ι, η), L)[0])
<|/tool|>
<|A|>(η − ι)/p<|/A|><|endoftext|>
```

```record
stage: 5.8.3
lane: literal_two_step_quotient_add
seed: 109
source: sampler
tool: python
kind: value
tokens: 91
---
Determine the value in $J/D + ι = η$ for $J$?
<|tool|>python
import sympy
J, D, ι, η = sympy.symbols('J D ι η')
print(sympy.solve(sympy.Eq(J / D + ι, η), J)[0])
<|/tool|>
<|A|>(η − ι)D<|/A|><|endoftext|>
```

### 5.8.4 Literal Eq: Denominator

Largest admitted record of seeds 1-400: seed 109, 102 tokens.

```lane
stage: 5.8.4
lane: literal_denominator_fraction_minus literal_denominator_fraction_plus literal_denominator_minus_fraction literal_denominator_plus_fraction
tool: python
type: lexpr
op: solve_for(m1, m2)
```

```record
stage: 5.8.4
lane: literal_denominator_minus_fraction
seed: 1
source: sampler
tool: python
kind: value
tokens: 93
---
Find the root of $G − r/i = p$ for $i$?
<|tool|>python
import sympy
G, r, p = sympy.symbols('G r p')
i = sympy.symbols('i', real=True)
print(sympy.solve(sympy.Eq(G - r / i, p), i)[0])
<|/tool|>
<|A|>r/(G − p)<|/A|><|endoftext|>
```

```record
stage: 5.8.4
lane: literal_denominator_fraction_minus
seed: 2
source: sampler
tool: python
kind: value
tokens: 95
---
Solve for the unknown in $h/l − k = U$ for $l$?
<|tool|>python
import sympy
h, k, U = sympy.symbols('h k U')
l = sympy.symbols('l', real=True)
print(sympy.solve(sympy.Eq(h / l - k, U), l)[0])
<|/tool|>
<|A|>h/(U + k)<|/A|><|endoftext|>
```

```record
stage: 5.8.4
lane: literal_denominator_fraction_plus
seed: 3
source: sampler
tool: python
kind: value
tokens: 85
---
Solve $E/q + V = λ$ for $q$?
<|tool|>python
import sympy
E, V, λ = sympy.symbols('E V λ')
q = sympy.symbols('q', real=True)
print(sympy.solve(E / q + V - λ, q)[0])
<|/tool|>
<|A|>E/(λ − V)<|/A|><|endoftext|>
```

```record
stage: 5.8.4
lane: literal_denominator_plus_fraction
seed: 14
source: sampler
tool: python
kind: value
tokens: 95
---
Find the solution to $F + n/ω = I$ for $ω$?
<|tool|>python
import sympy
F, n, I = sympy.symbols('F n I')
ω = sympy.symbols('ω', real=True)
print(sympy.solve(sympy.Eq(F + n / ω, I), ω)[0])
<|/tool|>
<|A|>n/(I − F)<|/A|><|endoftext|>
```

```record
stage: 5.8.4
lane: literal_denominator_fraction_minus
seed: 70
source: sampler
tool: python
kind: value
tokens: 96
---
Find all solutions to $p/L − ι = η$ for $L$?
<|tool|>python
import sympy
p, ι, η = sympy.symbols('p ι η')
L = sympy.symbols('L', real=True)
print(sympy.solve(p / L - ι - η, L)[0])
<|/tool|>
<|A|>p/(η + ι)<|/A|><|endoftext|>
```

```record
stage: 5.8.4
lane: literal_denominator_fraction_plus
seed: 337
source: sampler
tool: python
kind: value
tokens: 95
---
Work out the solution to $z/ρ + χ = U$ for $ρ$?
<|tool|>python
import sympy
z, χ, U = sympy.symbols('z χ U')
ρ = sympy.symbols('ρ', real=True)
print(sympy.solve(z / ρ + χ - U, ρ)[0])
<|/tool|>
<|A|>z/(U − χ)<|/A|><|endoftext|>
```

```record
stage: 5.8.4
lane: literal_denominator_fraction_plus
seed: 109
source: sampler
tool: python
kind: value
tokens: 102
---
Determine the value in $J/D + ι = η$ for $D$?
<|tool|>python
import sympy
J, ι, η = sympy.symbols('J ι η')
D = sympy.symbols('D', real=True)
print(sympy.solve(sympy.Eq(J / D + ι, η), D)[0])
<|/tool|>
<|A|>J/(η − ι)<|/A|><|endoftext|>
```

### 5.8.5 Literal Eq: Distribution

Largest admitted record of seeds 1-400: seed 70, 92 tokens.

```lane
stage: 5.8.5
lane: literal_distribution_add_inner_first literal_distribution_add_inner_second literal_distribution_add_outer_factor literal_distribution_sub_inner_first literal_distribution_sub_inner_second literal_distribution_sub_outer_factor
tool: python
type: lexpr
declare: functions=none
op: solve_for(m1, m2)
```

```record
stage: 5.8.5
lane: literal_distribution_sub_outer_factor
seed: 1
source: sampler
tool: python
kind: value
tokens: 84
---
Find the root of $r(i − G) = p$ for $r$?
<|tool|>python
import sympy
r, i, G, p = sympy.symbols('r i G p')
print(sympy.solve(sympy.Eq(r * (i - G), p), r)[0])
<|/tool|>
<|A|>p/(i − G)<|/A|><|endoftext|>
```

```record
stage: 5.8.5
lane: literal_distribution_add_inner_first
seed: 2
source: sampler
tool: python
kind: value
tokens: 80
---
Solve for the unknown in $h(l + k) = U$ for $l$?
<|tool|>python
import sympy
h, l, k, U = sympy.symbols('h l k U')
print(sympy.solve(h * (l + k) - U, l)[0])
<|/tool|>
<|A|>U/h − k<|/A|><|endoftext|>
```

```record
stage: 5.8.5
lane: literal_distribution_sub_inner_second
seed: 3
source: sampler
tool: python
kind: value
tokens: 81
---
Solve $E(q − V) = λ$ for $V$?
<|tool|>python
import sympy
E, q, V, λ = sympy.symbols('E q V λ')
print(sympy.solve(sympy.Eq(E * (q - V), λ), V)[0])
<|/tool|>
<|A|>q − λ/E<|/A|><|endoftext|>
```

```record
stage: 5.8.5
lane: literal_distribution_add_outer_factor
seed: 6
source: sampler
tool: python
kind: value
tokens: 86
---
Determine the value in $k(ν + H) = e$ for $k$?
<|tool|>python
import sympy
k, ν, H, e = sympy.symbols('k ν H e')
print(sympy.solve(sympy.Eq(k * (ν + H), e), k)[0])
<|/tool|>
<|A|>e/(ν + H)<|/A|><|endoftext|>
```

```record
stage: 5.8.5
lane: literal_distribution_add_inner_second
seed: 17
source: sampler
tool: python
kind: value
tokens: 78
---
Determine the unknown in $χ(β + M) = U$ for $M$?
<|tool|>python
import sympy
χ, β, M, U = sympy.symbols('χ β M U')
print(sympy.solve(χ * (β + M) - U, M)[0])
<|/tool|>
<|A|>U/χ − β<|/A|><|endoftext|>
```

```record
stage: 5.8.5
lane: literal_distribution_sub_inner_first
seed: 20
source: sampler
tool: python
kind: value
tokens: 78
---
Find all solutions to $t(H − m) = P$ for $H$?
<|tool|>python
import sympy
t, H, m, P = sympy.symbols('t H m P')
print(sympy.solve(t * (H - m) - P, H)[0])
<|/tool|>
<|A|>P/t + m<|/A|><|endoftext|>
```

```record
stage: 5.8.5
lane: literal_distribution_add_inner_first
seed: 70
source: sampler
tool: python
kind: value
tokens: 92
---
Find all solutions to $p(L + ι) = η$ for $L$?
<|tool|>python
import sympy
p, L, ι, η = sympy.symbols('p L ι η')
print(sympy.solve(sympy.Eq(p * (L + ι), η), L)[0])
<|/tool|>
<|A|>η/p − ι<|/A|><|endoftext|>
```

```record
stage: 5.8.5
lane: literal_distribution_add_inner_second
seed: 367
source: sampler
tool: python
kind: value
tokens: 88
---
Solve for the unknown in $e(ω + ν) = c$ for $ν$?
<|tool|>python
import sympy
e, ω, ν, c = sympy.symbols('e ω ν c')
print(sympy.solve(e * (ω + ν) - c, ν)[0])
<|/tool|>
<|A|>c/e − ω<|/A|><|endoftext|>
```

## 6. Contract check

The question fixes the trace shape: it writes the equation and names the
target letter, and each substage's program is the equation as written plus a
solve for that letter. The letters come from the question (`vN`), the
operator from the question (`oN`), and the product or quotient form from the
equation's own shape (one bind line per shape). The answer is not in the
question: it is the equation solved for the target, which no letter or
operator of the question states. The answer type reads a DSL product by
juxtaposition, so `kl` and the program's `k*l` compare equal and `kl` never
reads as a two-letter name.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Closed by STYLE v2.3 (the letter slot `%k` = `vN`, §9 C-1). L5 asked for a letter slot or a fixed-letter sibling because a v2.2 template could not name a question letter. No sibling is needed. | seed 1 of 5.8.1 `$r + i = G$ for $r$` → `G − i`; seed 2 `$h − l = k$ for $h$` → `k + l`: no letter in common. Letter sets in 400 draws: 5.8.1 397, 5.8.2 397, 5.8.3 400, 5.8.4 400, 5.8.5 400; 68 distinct letters. | no |
| B-2 | The DSL trace writes the inverse operation on both sides (`r + i − i = G − i`), which is the hand algorithm; the tool record solves the equation as written. No change asked of the DSL channel. | seed 1 of 5.8.1 (§3) | no |

## 9. Conventions

- **C-1. The program names each symbol by the question's letter (STYLE.md v2.3
  §8.4.3).** A letter slot `%k` is bound to `vN`, the N-th letter of the
  question's `$...$` spans, repeats counted. The equation's letters are
  `v1`, `v2`, ... in question order and the target is the last letter, so
  `%1, %2, %3 = sympy.symbols('%1 %2 %3')` declares the equation's letters and
  `sympy.solve(..., %4)` reads the target from the question. Greek letters are
  Python identifiers (`λ, I, ω = sympy.symbols('λ I ω')`). `E` and `I` are
  question letters here, not Euler's number and the imaginary unit: `sympy.symbols`
  makes them symbols, and `lexpr` reads them as symbols on both sides. L93
  checks that every declared symbol is a letter the question writes.
- **C-2. The target is not bound by lane.** The v2.2 proposal of L5 counted
  distinct letters (`vN` = the N-th distinct letter). Under that count the
  target of `$D + V = W$ for $V$` is `v2` and of `$r + i = G$ for $r$` is
  `v1`, so the lanes of one template group would need a predicate that
  compares letters. Counting every occurrence, as `qN` counts numbers, makes
  the target the last letter in every lane.

## 10. Open questions for the maintainer

None for this family.

## 11. Not verified

- The records are checked by the linter and by admission over seeds 1-400 and
  401-1200 (LET leaf report). Draws past seed 1200 are not checked.
- `sympy.solve` returns one solution for every shape here (each shape is
  linear in its target). A shape with two solutions would make `[0]` pick one;
  no lane of this family has one.
