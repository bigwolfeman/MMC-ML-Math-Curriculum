# Trace family: algebra.literal_equations_advanced (band 6)

Status: written at [STYLE.md](../STYLE.md) v2.2 (2026-09-27, leaf L6B of the bands 2-6 build); lanes redone at v2.3 (2026-09-28, leaf W2C: the letter slot); 6.13.4 re-enabled for π and cube-root formulas (2026-09-28, leaf W2B, after the `lexpr` reader fix). The lint and admission results are in the W2C leaf report; this file does not restate a count that can go stale.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Authors: L6B (§3), W2C (the rest), W2B (the 6.13.4 π and cube templates). Date: 2026-09-28. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400 (held-out 401-1200).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family solves a literal equation for one of its letters. The program
declares the question's letters as sympy symbols through the v2.3 letter slot
(`%k` bound to `vN`, STYLE.md §8.4.3), states the question's equation with
`sympy.Eq`, and prints the one solution for the letter the question names, as
`band-05-algebra/literal-equations.md` does for band 5 (§9 C-1). 6.13.1 and
6.13.3 are `record` on every draw. 6.13.2 is `beside`: its answer is one of
two roots and the question does not say which (§8 B-2). 6.13.4 is `record`
with four admission predicates: a copied letter (§8 B-4), two wrong DSL
answers (§8 B-3) and a dropped root (§8 B-2). Its π formulas and cubed targets
are admitted since the `lexpr` reader reads `π` and `∛` (§8 B-5).

## 1. Substages covered

The band-6 substages of `src/olympiad_data/generators/algebra/literal_equations_advanced.py`.

| id | name | generator |
|---|---|---|
| 6.13.1 | Literal Eq: Both Sides | `literal_both_sides` (`LiteralBothSidesGenerator`, `literal_equations_advanced.py:75`) |
| 6.13.2 | Literal Eq: With Roots | `literal_with_roots` (`LiteralWithRootsGenerator`, `literal_equations_advanced.py:154`) |
| 6.13.3 | Literal Eq: Multi-Step | `literal_multi_step` (`LiteralMultiStepGenerator`, `literal_equations_advanced.py:230`) |
| 6.13.4 | Formula Rearrangement | `literal_formula_rearrange` (`LiteralFormulaRearrangeGenerator`, `literal_equations_advanced.py:327`) |

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/literal_equations_advanced.py
stages: 6.13.1 6.13.2 6.13.3 6.13.4
stage | lane | tool | status | note
6.13.1 | literal_both_no_rhs_const | python | record | 100/100 admitted, 100 distinct answers; letters by the v2.3 letter slot (§9 C-1)
6.13.1 | literal_both_full | python | record | 109/109 admitted, 109 distinct answers; letters by the v2.3 letter slot (§9 C-1)
6.13.1 | literal_both_no_lhs_const | python | record | 97/97 admitted, 97 distinct answers; letters by the v2.3 letter slot (§9 C-1)
6.13.1 | literal_both_swapped_symbols | python | record | 94/94 admitted, 94 distinct answers; the same equation shape as `literal_both_full`; letters by the v2.3 letter slot (§9 C-1)
6.13.2 | literal_root_difference | python | beside | the answer is one of two roots and the question does not say which: 100/100 draws answer `√(c − b)` for `a² + b = c` (§8 B-2)
6.13.2 | literal_root_product | python | beside | the answer is one of two roots and the question does not say which: 109/109 draws answer `√(bc)` for `a² = bc` (§8 B-2)
6.13.2 | literal_root_quotient | python | beside | the answer is one of two roots and the question does not say which: 97/97 draws answer `√(c/a)` for `ab² = c` (§8 B-2)
6.13.2 | literal_root_unit | python | none | fold into literal_root_product (§8 B-2): the right side is the constant 1, so 94/94 draws answer `√(1)`, and with the sibling's positive letters the answer is 1 on every draw
6.13.3 | literal_multi_distribute | python | record | 100/100 admitted, 100 distinct answers; letters by the v2.3 letter slot (§9 C-1)
6.13.3 | literal_multi_fraction | python | record | 109/109 admitted, 109 distinct answers; letters by the v2.3 letter slot (§9 C-1)
6.13.3 | literal_multi_nested_fraction | python | record | 97/97 admitted, 97 distinct answers; letters by the v2.3 letter slot (§9 C-1)
6.13.3 | literal_multi_zero_offset | python | record | 94/94 admitted, 94 distinct answers; the constant term is the number 0, which the program states (§9 C-3)
6.13.4 | literal_formula_rearrange | python | record | 282/400 admitted, 279 distinct answers; one template per formula shape (§9 C-2); excluded: a squared target 30/400 (§8 B-2; §8 B-3 for the linear-solved quadratic `d = v₀t + (1/2)at²`); excluded: the last of three summands 3/400 (§8 B-3); excluded: the target inside its own parentheses, `A = 2πr(r + h)` for `r`, 2/400 (§8 B-3); degenerate: the target is already alone on the left 83/400 (§8 B-4); each count is the predicate alone, and a draw can match two: 118/400 rejected in all; π formulas and cubed targets admitted (§8 B-5)
```

Counts: 13 rows; 9 `record`, 3 `beside`, 1 `none`. Status changes from the
v2.2 file (L6B, 2026-09-27, 13 `none`): the 8 lanes of 6.13.1 and 6.13.3 and
the one lane of 6.13.4 are `record`, the three root lanes of 6.13.2 are
`beside`, and `literal_root_unit` stays `none` with a new reason. The letter
reason is gone: the v2.3 letter slot names every letter the generator draws.

## 2. Tool

`python` for every lane. Band 6 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 6.13.1 Literal Eq: Both Sides

```text
===== seed 1  tokens 76  answer '−p/(i − ρ)'
Find the root of $iG + p = ρG$ for $G$?
<|S|>
<|0|> $iG − ρG = −p$
<|1|> $G(i − ρ) = −p$
<|2|> $G = −p/(i − ρ)$
<|/S|>
<|A|>
−p/(i − ρ)
<|/A|>

===== seed 2  tokens 81  answer '(N − U)/(l − v)'
Solve for the unknown in $lk + U = vk + N$ for $k$?
<|S|>
<|0|> $lk − vk = N − U$
<|1|> $k(l − v) = N − U$
<|2|> $k = (N − U)/(l − v)$
<|/S|>
<|A|>
(N − U)/(l − v)
<|/A|>
```

### 6.13.2 Literal Eq: With Roots

```text
===== seed 1  tokens 55  answer '√(p − G)'
Find the root of $i² + G = p$ for $i$?
<|S|>
<|0|> $i² = p − G$
<|1|> $i = √(p − G)$
<|/S|>
<|A|>
√(p − G)
<|/A|>

===== seed 2  tokens 44  answer '√(kU)'
Solve for the unknown in $l² = kU$ for $l$?
<|S|>
<|0|> $l = √(kU)$
<|/S|>
<|A|>
√(kU)
<|/A|>
```

### 6.13.3 Literal Eq: Multi-Step

```text
===== seed 1  tokens 73  answer '(η + ρ)/(G + p)'
Find the root of $i(G + p) − ρ = η$ for $i$?
<|S|>
<|0|> $i(G + p) = η + ρ$
<|1|> $i = (η + ρ)/(G + p)$
<|/S|>
<|A|>
(η + ρ)/(G + p)
<|/A|>

===== seed 2  tokens 72  answer '(vN − U)/k'
Solve for the unknown in $(lk + U)/v = N$ for $l$?
<|S|>
<|0|> $lk + U = vN$
<|1|> $lk = vN − U$
<|2|> $l = (vN − U)/k$
<|/S|>
<|A|>
(vN − U)/k
<|/A|>
```

### 6.13.4 Formula Rearrangement

```text
===== seed 1  tokens 44  answer 'i − G + p'
Find the root of $i = G + p + ρ$ for $ρ$?
<|S|>
<|0|> $ρ = i − G + p$
<|/S|>
<|A|>
i − G + p
<|/A|>

===== seed 2  tokens 52  answer 'l/(1/2×k)'
Solve for the unknown in $l = (1/2)kU$ for $U$?
<|S|>
<|0|> $U = l/(1/2×k)$
<|/S|>
<|A|>
l/(1/2×k)
<|/A|>
```

## 4. Instance and IR

```text
letters := 3-5 distinct symbols drawn per draw from 68 (Latin and Greek, both cases; π excluded)
eq      := lhs = rhs            a fixed shape per lane (6.13.1-6.13.3), or a bank formula (6.13.4)
target  := one letter of eq     named by the question ("for $b$")
answer  := sym solve(eq, target)
answer_type = lexpr
```

The question writes the equation in one `$...$` span and the target in a
second: `$iG + p = ρG$ for $G$`. Its letters in question order (STYLE.md
§8.4.3 `vN`) are the equation's letters, a repeated letter counted at each
place, then the target, so the target is always the last letter.

6.13.4 draws one of 139 (formula, target) pairs of `formula_bank.py`
(52 formulas; `_init_formula_paths`, `literal_equations_advanced.py:314-324`,
keeps the targets of solve difficulty 2 or more) and renames the formula's letters. The pair
decides everything about the answer, and the question shows the pair: the
formula's shape and which of its letters the question names.

## 5. Tool records

Every substage has one lane block that covers all its lanes. The program
declares the equation's letters as sympy symbols, in question order, states
the question's equation with `sympy.Eq`, and prints the one solution for the
target letter (`sympy.solve(...)[0]`). It solves the equation as written: it
does not collect, factor or divide, which is the DSL channel's hand
algorithm. The answer type is `lexpr` (STYLE.md §7, v2.3): the DSL writes a
product of letters by juxtaposition (`xa`, `(F − κ)d`), and `lexpr` reads
each letter as a symbol. Each bind line checks the whole equation shape, and
a repeated letter through a regex back-reference (`\2`), so a question of
another shape is `unbound_template`, never a wrong fill. The letter class of
the bind regexes is `[^\W\d_²³]`: Python's `\w` matches the superscripts `²`
and `³`, and `[^\W\d_]` alone read `o²w` as three letters (§9 C-2).

Records: the first draw of each lane in seeds 1-400, and the largest record
of each block; for 6.13.4 also one draw of each of four more formula shapes,
and two of the π and cube shapes re-enabled by W2B (seeds 14 and 18, §8 B-5).

### 6.13.1 Literal Eq: Both Sides

Largest admitted record of seeds 1-400: seed 65, 103 tokens.

```lane
stage: 6.13.1
lane: literal_both_full literal_both_no_lhs_const literal_both_no_rhs_const literal_both_swapped_symbols
tool: python
type: lexpr
op: solve_for(m1, m2)
```

```record
stage: 6.13.1
lane: literal_both_no_rhs_const
seed: 1
source: sampler
tool: python
kind: value
tokens: 84
---
Find the root of $iG + p = ρG$ for $G$?
<|tool|>python
import sympy
i, G, p, ρ = sympy.symbols('i G p ρ')
print(sympy.solve(i * G + p - ρ * G, G)[0])
<|/tool|>
<|A|>−p/(i − ρ)<|/A|><|endoftext|>
```

```record
stage: 6.13.1
lane: literal_both_full
seed: 2
source: sampler
tool: python
kind: value
tokens: 91
---
Solve for the unknown in $lk + U = vk + N$ for $k$?
<|tool|>python
import sympy
l, k, U, v, N = sympy.symbols('l k U v N')
print(sympy.solve(l * k + U - (v * k + N), k)[0])
<|/tool|>
<|A|>(N − U)/(l − v)<|/A|><|endoftext|>
```

```record
stage: 6.13.1
lane: literal_both_no_lhs_const
seed: 5
source: sampler
tool: python
kind: value
tokens: 82
---
Solve $Tω = κω + F$ for $ω$?
<|tool|>python
import sympy
T, ω, κ, F = sympy.symbols('T ω κ F')
print(sympy.solve(T * ω - (κ * ω + F), ω)[0])
<|/tool|>
<|A|>F/(T − κ)<|/A|><|endoftext|>
```

```record
stage: 6.13.1
lane: literal_both_swapped_symbols
seed: 9
source: sampler
tool: python
kind: value
tokens: 93
---
Determine the solution of $xI + r = VI + a$ for $I$?
<|tool|>python
import sympy
x, I, r, V, a = sympy.symbols('x I r V a')
print(sympy.solve(sympy.Eq(x * I + r, V * I + a), I)[0])
<|/tool|>
<|A|>(a − r)/(x − V)<|/A|><|endoftext|>
```

```record
stage: 6.13.1
lane: literal_both_full
seed: 70
source: sampler
tool: python
kind: value
tokens: 99
---
Find all solutions to $Lι + η = rι + P$ for $ι$?
<|tool|>python
import sympy
L, ι, η, r, P = sympy.symbols('L ι η r P')
print(sympy.solve(L * ι + η - (r * ι + P), ι)[0])
<|/tool|>
<|A|>(P − η)/(L − r)<|/A|><|endoftext|>
```

```record
stage: 6.13.1
lane: literal_both_swapped_symbols
seed: 65
source: sampler
tool: python
kind: value
tokens: 103
---
Find every solution of $ευ + C = Kυ + ι$ for $υ$?
<|tool|>python
import sympy
ε, υ, C, K, ι = sympy.symbols('ε υ C K ι')
print(sympy.solve(sympy.Eq(ε * υ + C, K * υ + ι), υ)[0])
<|/tool|>
<|A|>(ι − C)/(ε − K)<|/A|><|endoftext|>
```

### 6.13.2 Literal Eq: With Roots

The three root lanes are `beside` (§8 B-2): their records are beside
records, the old seed's equation with the sibling's clause "with every letter
positive". The block's bind lines read that clause, so no old question binds.

```lane
stage: 6.13.2
lane: literal_root_difference literal_root_product literal_root_quotient
tool: python
why-raw: the question hides which root to give: the unknown is squared (`F² + S = B` for F), so the equation has two solutions, and the DSL answer is the principal root `√(B − S)`. 0 of 306 draws (seeds 1-400) state a sign or `positive`, and 55 of them ask for every solution (`Find all solutions to`, `Find every solution of`) while answering one root (THE PRETRAINING CONTRACT; W-RES, 2026-10-01). The lanes are beside: the sibling question adds `with every letter positive`, which this template's bind lines read. An op lane for the sibling needs the positive reading in the symbol declaration the compiler writes (`sympy.symbols(..., positive=True)`), which no `declare:` key gives; solve_for steps aside (N-46)
type: lexpr
bind: search(r'\$([^\W\d_²³])² \+ ([^\W\d_²³]) = ([^\W\d_²³])\$ for \$\1\$, with every letter positive', q) => %1=v1 %2=v2 %3=v3 %4=v4 alt=1
bind: search(r'\$([^\W\d_²³])² = ([^\W\d_²³])([^\W\d_²³])\$ for \$\1\$, with every letter positive', q) => %1=v1 %2=v2 %3=v3 %4=v4 alt=2
bind: search(r'\$([^\W\d_²³])([^\W\d_²³])² = ([^\W\d_²³])\$ for \$\2\$, with every letter positive', q) => %1=v1 %2=v2 %3=v3 %4=v4 alt=3
---
import sympy
%1, %2, %3 = sympy.symbols('%1 %2 %3', positive=True)
print(sympy.solve(sympy.Eq(%1 ** 2 + %2, %3), %4)[0])
====
import sympy
%1, %2, %3 = sympy.symbols('%1 %2 %3', positive=True)
print(sympy.solve(sympy.Eq(%1 ** 2, %2 * %3), %4)[0])
====
import sympy
%1, %2, %3 = sympy.symbols('%1 %2 %3', positive=True)
print(sympy.solve(sympy.Eq(%1 * %2 ** 2, %3), %4)[0])
```

```record
stage: 6.13.2
lane: literal_root_difference
seed: 1
source: beside
tool: python
kind: value
note: §8 B-2: the old seed's equation with the sibling's clause "with every letter positive", so the answer is the one positive root
tokens: 88
---
Find the root of $i² + G = p$ for $i$, with every letter positive?
<|tool|>python
import sympy
i, G, p = sympy.symbols('i G p', positive=True)
print(sympy.solve(sympy.Eq(i ** 2 + G, p), i)[0])
<|/tool|>
<|A|>√(p − G)<|/A|><|endoftext|>
```

```record
stage: 6.13.2
lane: literal_root_product
seed: 2
source: beside
tool: python
kind: value
note: §8 B-2: the old seed's equation with the sibling's clause "with every letter positive", so the answer is the one positive root, written as a product of roots
tokens: 92
---
Solve for the unknown in $l² = kU$ for $l$, with every letter positive?
<|tool|>python
import sympy
l, k, U = sympy.symbols('l k U', positive=True)
print(sympy.solve(sympy.Eq(l ** 2, k * U), l)[0])
<|/tool|>
<|A|>√(k)√(U)<|/A|><|endoftext|>
```

```record
stage: 6.13.2
lane: literal_root_quotient
seed: 5
source: beside
tool: python
kind: value
note: §8 B-2: the old seed's equation with the sibling's clause "with every letter positive", so the answer is the one positive root, written as a quotient of roots
tokens: 92
---
Solve $Tω² = d$ for $ω$, with every letter positive?
<|tool|>python
import sympy
T, ω, d = sympy.symbols('T ω d', positive=True)
print(sympy.solve(sympy.Eq(T * ω ** 2, d), ω)[0])
<|/tool|>
<|A|>√(d)/√(T)<|/A|><|endoftext|>
```

### 6.13.3 Literal Eq: Multi-Step

Largest admitted record of seeds 1-400: seed 242, 105 tokens.

```lane
stage: 6.13.3
lane: literal_multi_distribute literal_multi_fraction literal_multi_nested_fraction literal_multi_zero_offset
tool: python
type: lexpr
declare: functions=none
op: solve_for(m1, m2)
```

```record
stage: 6.13.3
lane: literal_multi_distribute
seed: 1
source: sampler
tool: python
kind: value
tokens: 98
---
Find the root of $i(G + p) − ρ = η$ for $i$?
<|tool|>python
import sympy
i, G, p, ρ, η = sympy.symbols('i G p ρ η')
print(sympy.solve(i * (G + p) - ρ - η, i)[0])
<|/tool|>
<|A|>(η + ρ)/(G + p)<|/A|><|endoftext|>
```

```record
stage: 6.13.3
lane: literal_multi_fraction
seed: 2
source: sampler
tool: python
kind: value
tokens: 92
---
Solve for the unknown in $(lk + U)/v = N$ for $l$?
<|tool|>python
import sympy
l, k, U, v, N = sympy.symbols('l k U v N')
print(sympy.solve(sympy.Eq((l * k + U) / v, N), l)[0])
<|/tool|>
<|A|>(vN − U)/k<|/A|><|endoftext|>
```

```record
stage: 6.13.3
lane: literal_multi_nested_fraction
seed: 5
source: sampler
tool: python
kind: value
tokens: 91
---
Solve $Tω/d + κ = F$ for $T$?
<|tool|>python
import sympy
T, ω, d, κ, F = sympy.symbols('T ω d κ F')
print(sympy.solve(sympy.Eq(T * ω / d + κ, F), T)[0])
<|/tool|>
<|A|>(F − κ)d/ω<|/A|><|endoftext|>
```

```record
stage: 6.13.3
lane: literal_multi_zero_offset
seed: 9
source: sampler
tool: python
kind: value
tokens: 88
---
Determine the solution of $(VI + 0)/x = a$ for $V$?
<|tool|>python
import sympy
V, I, x, a = sympy.symbols('V I x a')
print(sympy.solve(sympy.Eq((V * I + 0) / x, a), V)[0])
<|/tool|>
<|A|>(xa − 0)/I<|/A|><|endoftext|>
```

```record
stage: 6.13.3
lane: literal_multi_nested_fraction
seed: 242
source: sampler
tool: python
kind: value
tokens: 105
---
Determine the solution of $dρ/ω + ν = υ$ for $d$?
<|tool|>python
import sympy
d, ρ, ω, ν, υ = sympy.symbols('d ρ ω ν υ')
print(sympy.solve(sympy.Eq(d * ρ / ω + ν, υ), d)[0])
<|/tool|>
<|A|>(υ − ν)ω/ρ<|/A|><|endoftext|>
```

### 6.13.4 Formula Rearrangement

Largest admitted record of seeds 1-400: seed 259, 110 tokens.

```lane
stage: 6.13.4
lane: literal_formula_rearrange
tool: python
type: lexpr
degenerate: search(r'\$([^\W\d_²³]) = [^$]*\$ for \$\1\$', q)
exclude: search(r'([^\W\d_²³])²[^$]*\$ for \$\1\$', q)
exclude: search(r'\$[^\W\d_²³] = [^\W\d_²³] \+ [^\W\d_²³] \+ ([^\W\d_²³])\$ for \$\1\$', q)
exclude: search(r'([^\W\d_²³])\(\1 \+ [^\W\d_²³]\)\$ for \$\1\$', q)
form-reject: D-38 literal_formula_rearrange=13,19,77,95,127,184,200,215,241,253,268,302,321
exclude: search(r'([^\W\d_²³])³[^$]*\$ for \$\1\$', q)
declare: functions=none
op: solve_for(m1, m2)
```

```record
stage: 6.13.4
lane: literal_formula_rearrange
seed: 2
source: sampler
tool: python
kind: value
tokens: 89
---
Solve for the unknown in $l = (1/2)kU$ for $U$?
<|tool|>python
import sympy
l, k, U = sympy.symbols('l k U')
print(sympy.solve(l - sympy.Rational(1, 2) * k * U, U)[0])
<|/tool|>
<|A|>l/(1/2×k)<|/A|><|endoftext|>
```

```record
stage: 6.13.4
lane: literal_formula_rearrange
seed: 3
source: sampler
tool: python
kind: value
tokens: 73
---
Solve $q = V + λi$ for $V$?
<|tool|>python
import sympy
q, V, λ, i = sympy.symbols('q V λ i')
print(sympy.solve(q - (V + λ * i), V)[0])
<|/tool|>
<|A|>q − λ×i<|/A|><|endoftext|>
```

```record
stage: 6.13.4
lane: literal_formula_rearrange
seed: 259
source: sampler
tool: python
kind: value
tokens: 110
---
Give the solution of $l = (1/2)(δ + ρ)E$ for $ρ$?
<|tool|>python
import sympy
l, δ, ρ, E = sympy.symbols('l δ ρ E')
print(sympy.solve(sympy.Eq(l, sympy.Rational(1, 2) * (δ + ρ) * E), ρ)[0])
<|/tool|>
<|A|>l/(1/2×E) − δ<|/A|><|endoftext|>
```

```record
stage: 6.13.4
lane: literal_formula_rearrange
seed: 14
source: sampler
tool: python
kind: value
tokens: 89
---
Find the solution to $ω = 2πF(F + I)$ for $I$?
<|tool|>python
import sympy
ω, F, I = sympy.symbols('ω F I')
print(sympy.solve(ω - 2 * sympy.pi * F * (F + I), I)[0])
<|/tool|>
<|A|>ω/(2×π×F) − F<|/A|><|endoftext|>
```

```record
stage: 6.13.4
lane: literal_formula_rearrange
seed: 23
source: sampler
tool: python
kind: value
tokens: 84
---
Determine the value in $k = (c − N)/γ$ for $c$?
<|tool|>python
import sympy
k, c, N, γ = sympy.symbols('k c N γ')
print(sympy.solve(sympy.Eq(k, (c - N) / γ), c)[0])
<|/tool|>
<|A|>k×γ + N<|/A|><|endoftext|>
```

```record
stage: 6.13.4
lane: literal_formula_rearrange
seed: 30
source: sampler
tool: python
kind: value
tokens: 91
---
Work out the solution to $L = d + (A − 1)G$ for $G$?
<|tool|>python
import sympy
L, d, A, G = sympy.symbols('L d A G')
print(sympy.solve(L - (d + (A - 1) * G), G)[0])
<|/tool|>
<|A|>(L − d)/(A − 1)<|/A|><|endoftext|>
```

## 6. Contract check

The question fixes the trace shape: it writes the equation and names the
target letter, and each program is the equation as written plus a solve for
that letter. The letters come from the question (`vN`), the numbers of 6.13.3
and 6.13.4 from the question (`qN`), and the program template from the
equation's shape (one bind line per shape). The answer is not in the
question: it is the equation solved for the target, which no letter of the
question states, except where the target is already alone on the left side
(6.13.4, `degenerate:`, §8 B-4).

6.13.4's predicates read only the question: the formula's shape and which of
its letters the question names. The answer is a function of that pair, so a
predicate that drops a pair removes questions and never conditions the
answer on them (STYLE.md §6.4). Over seeds 1-1200 every (formula, target)
pair is either admitted on all its draws or rejected on all of them (§9 C-2).

| choice | fixed by |
|---|---|
| template | the equation's shape (bind regex) |
| slot values | the question's letters (`vN`) and numbers (`qN`) |
| names | the question's letters (68-letter pool) |
| output | `sympy.solve(...)[0]`, one solution for every admitted shape |

Hidden choices: none.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Closed by STYLE v2.3 (the letter slot `%k` = `vN`, §9 C-1). L6B asked for a letter slot or fixed letters because a v2.2 template could not name a question letter. No sibling is needed for it. | 6.13.1 seed 2 `$lk + U = vk + N$ for $k$` → `(N − U)/(l − v)`; seed 5 `$Tω = κω + F$ for $ω$` → `F/(T − κ)`: no letter in common; 66-68 distinct letters per lane in seeds 1-400 | no |
| B-2 | **Say which root.** A square has two roots, and the DSL answer is the positive one while the question never says so: `a² + b = c` for `a` answers `√(c − b)` and drops `−√(c − b)`. The sibling states that every letter is positive (`…, with every letter positive?`), and the program declares the symbols `positive=True`, so `sympy.solve` returns the one root (for `a² + b = c` that root is real only when `c > b`; sympy returns `√(c − b)` without the condition, and the sibling may state it). The sibling writes the root of a product or quotient as a product or quotient of roots (`√(k)√(U)`, `√(d)/√(T)`): the typed comparator simplifies without the positivity assumption, so it does not equate `√(kU)` with the program's `sqrt(U)*sqrt(k)` (checked: `comparator.same` is False for that pair, True for `√(p − G)` and `sqrt(-G + p)`). `literal_root_unit` (`V² = 1`) answers `√(1)`, the constant 1 once the letters are positive, so it folds into the product lane with a right side that is a product of two letters. The same defect is in 6.13.4 where the target is squared (`admission` drops it, `exclude:`). | 6.13.2: 400/400 draws of seeds 1-400 answer one of two roots (sympy solves each question; seed 1 `$i² + G = p$ for $i$` → `√(p − G)`; seed 9 `$V² = 1$ for $V$` → `√(1)`, 94/94). 6.13.4: 28/400 draws answer one of two roots (seed 31 `$λ = o²$ for $o$` → `√(λ)`; seed 81 `$ι² + R² = X²$ for $R$` → `√(X² − ι²)`) | **yes**: 6.13.2 `beside`; 6.13.4 `exclude:` |
| B-3 | **A correct rearrangement.** 6.13.4's precomputed solve paths are wrong for three (formula, target) pairs. The sibling checks each answer against `sympy.solve` of the question's equation. | seeds 1-400, 7 draws: sign, `P = a + b + c` for `c` (seed 1 `$i = G + p + ρ$ for $ρ$` → `i − G + p`, true `i − G − p`; seeds 146, 304); the target left in the answer, `d = v₀t + (1/2)at²` for `t` (seed 5 `$T = ωd + (1/2)κd²$ for $d$` → `(T − 1/2×κ×d²)/ω`; seed 169); a quadratic solved as linear, `A = 2πr(r + h)` for `r` (seed 181 `$h = 2πQ(Q + R)$ for $Q$` → `h/(2×π)`; seed 326). Seeds 1-1200: 21 draws. Repair queue D-31 | no: `exclude:` (the squared-target predicate also drops the second pair; the third pair has its own predicate since W2B removed the π predicate that dropped it) |
| B-4 | **A target that is not already alone.** When the question names the formula's left-hand letter, the answer is the right side as written. | 6.13.4 seed 10 `$γ = (1/2)(μ + b)A$ for $γ$` → `1/2×(μ + b)×A`; 83/400 draws of seeds 1-400 (76 after the `exclude:` lines) | no: `degenerate:` |
| B-5 | **Closed (2026-09-28): the comparator reads `π` and `∛`.** W2C found two answer shapes `lexpr` could not read: `π` read as a letter (its letter class `α-ω` contains U+03C0), so `2×π` never equalled a program's `2*pi`, and `∛` was unreadable. The orchestrator fixed the reader (`tool_records/comparator.py`, `tests/tool_records/test_lexpr_constants.py`), and W2B removed the two `exclude:` lines (`search('π', q)` and the cubed-target predicate) and added one template per shape of the 8 (formula, target) pairs they had dropped (§9 C-2): `A = πab` for `a` and for `b`, `A = 2πr(r + h)` for `h`, `V = πr²h` and `V = (1/3)πr²h` for `h`, `V = s³` for `s`, `V = (4/3)πr³` and `V = (2/3)πr³` for `r`. The DSL answers are right (a cubed target has one real root, which `sympy.solve(...)[0]` prints first). `A = 2πr(r + h)` for `r` stays out: its DSL answer is wrong (§8 B-3), and it has its own `exclude:` now. No sibling is needed. | `comparator.same(read_guess('∛(p/(4/3×π))', 'lexpr'), read_stdout('6**(1/3)*p**(1/3)/(2*pi**(1/3))', 'lexpr'), 'lexpr')` is True. Seeds 1-1200, by pair (W2B scan): each of the 8 pairs admitted on every draw (G7 `a` 6, G7 `b` 12, G12 `h` 11, V3 `h` 9, V4 `h` 10, V2 `s` 10, V5 `r` 7, V10 `r` 10 draws), 0 wrong; seeds 1-400: 25 draws admitted that were excluded before | no |

## 9. Conventions

- **C-1. The program names each symbol by the question's letter (STYLE.md
  v2.3 §8.4.3).** A letter slot `%k` is bound to `vN`, the N-th letter of the
  question's `$...$` spans, repeats counted. The equation's letters are `v1`,
  `v2`, ... in question order and the target is the last letter. A letter the
  equation repeats (`b` in `ab + c = db + e`) is declared once: its second
  place is skipped in the binding (`%5=v6` after `%4=v4`), and the bind regex
  checks by a back-reference that it is the same letter. `E` and `I` are
  question letters here, not Euler's number and the imaginary unit:
  `sympy.symbols` makes them symbols, and `lexpr` reads them as symbols on both
  sides. L93 checks that every declared symbol is a letter the question writes.
- **C-2. 6.13.4 has one template per formula shape.** The formula bank has 52
  formulas; formulas of one shape share a template (`{0} = {1}{2}` is 14
  formulas: rectangle area, uniform motion, Ohm's law, …). The block has 23
  templates, one per shape that has an admissible target. A shape whose every
  target is rejected (`{0} = {1}²`, `{0} = π{1}²`, `{0} = 4π{1}²`, the
  Pythagorean theorem) has no template. The six π and cube templates (18-23,
  W2B, §8 B-5) have their bind lines first, because the letter class below
  matches `π` too: `$S = παo$ for $o$` also matches the three-letter product
  shape of template 7, whose fill would fail (the question has 4 letters, not
  5). Each of them states `π` as `sympy.pi`, the exact constant. The letter class of the bind regexes is
  `[^\W\d_²³]`, because Python's `\w` matches `²` and `³`: with `[^\W\d_]`,
  `$χ = o²w$ for $w$` matched the three-letter product shape and the fill
  failed loudly (the question has 4 letters, the shape binds 5). A scan of
  seeds 1-1200 by (formula, target) pair (W2B, after the π and cube
  templates): 139 pairs, 96 admitted on every draw (845 draws), 43 rejected
  on every draw (355), none split, and every admitted draw's program prints
  its DSL answer. The same scan over seeds 1-20,000 splits no pair either.
  W2C's scan before the change: 88 admitted (770 draws), 51 rejected (430).
- **C-3. A zero written in the question is written in the program.**
  `literal_multi_zero_offset` writes `$(VI + 0)/x = a$`, and its DSL answer
  keeps the zero (`(xa − 0)/I`). The program states `(V * I + 0) / x`: the 0
  is a question number (L30), and `lexpr` reads the guess's `− 0` as nothing.

## 10. Open questions for the maintainer

1. Q-1. B-2's sibling writes `√(k)√(U)` for the positive root of `l² = kU`,
   because the comparator does not know the letters are positive. The other
   way is a comparator that reads `lexpr` letters as positive when a lane
   declares it, which lets the sibling keep the DSL's `√(kU)`. Which one?

## 11. Not verified

- The 6.13.2 beside records are designs: no sibling generator exists, and no
  generator has emitted their questions.
- The records are checked by the linter and by admission over seeds 1-400 and
  401-1200 (W2C leaf report). Draws past seed 1200 are not checked. The
  (formula, target) pairs of 6.13.4 are checked on the pairs that seeds
  1-1200 draw; the scan in §9 C-2 found every one of the 139 pairs.
- `sympy.solve` returns one solution for every admitted shape that is linear
  in its target. For a cubed target it returns three (one real, two complex),
  and `[0]` is the real cube root, which the DSL answer states (checked on
  every cubed draw of seeds 1-20,000). The squared targets, where `[0]` would
  pick one of two real roots, are dropped by `exclude:`.
- The 6.13.4 wrong-answer counts (§8 B-3) and the dropped-root counts (§8 B-2)
  come from a sympy solve of each question's equation over seeds 1-1200, not
  from the generator's solve paths.
