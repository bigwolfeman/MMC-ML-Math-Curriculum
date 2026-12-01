# Trace family: algebra.formula_substitution

Status: written at [STYLE.md](../STYLE.md) v2.3 (2026-09-27, leaf L5 of the bands 2-6 build; the 5.9.3 `phi_boundary` lane by leaf LET with the v2.3 letter slot). The lint result is in the LET leaf report.

Op lanes: migrated (Spec 03 T-602, W-56, 2026-10-01). Every Python lane block states `op:` lines (STYLE §8.5) or `why-raw:`; a program quoted in the prose below describes the template the op lane replaced.

5.9.3 (maintainer ruling 2026-10-05, W-SM): the question writes π and φ as symbols, never an assigned value (`π = 3.14`,
`φ = 1.62`), and the answer keeps the symbol (`198π`, `100φ`). The generator change was approved by the maintainer under R1;
its diff is in `ignored/spec03/w-sm/needs/` and in W-SM's report. The five π lanes are `eval_at(m1, m2)` op lanes and
the φ lane is `solve_at(m1, m2)` (`ops/arith.py`). `g = 9.8` and `√3 = 1.73` still state values (both lanes `beside`).

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Authors: L5, LET (`phi_boundary`). Date: 2026-09-27. Measured at `592f5fc`, SmolLM2-135M tokenizer, difficulty 1.0, seeds 1-400.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file. Every record
and program in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

This family substitutes given values into a named formula and evaluates it.
The tool record is one `print` of the formula with each letter replaced by its
value, exact with `Fraction`. The findings that shape it: five lanes are
copies by construction (a factor 1 or 0 on every draw, §8 B-1), one lane's
DSL answer is a rounded value (§8 B-2), and one lane solves an equation for
the question's unknown letter, which the program names through the v2.3
letter slot (§8 B-5, §9 N-1). Most other lanes draw very few distinct
instances (§8 B-4), which does not block a record.

## 1. Substages covered

All four substages of `src/olympiad_data/generators/algebra/formula_substitution.py`.

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 5.9.1 | Formula Sub: Geometry | `formula_sub_geometry` (`FormulaSubGeometryGenerator`, `formula_substitution.py:648`) | area, perimeter and volume formulas (rectangle, triangle, box, trapezoid) |
| 5.9.2 | Formula Sub: Physics | `formula_sub_physics` (`FormulaSubPhysicsGenerator`, `formula_substitution.py:677`) | physics formulas (force, power, distance, work, velocity) |
| 5.9.3 | Formula Sub: Constants | `formula_sub_pi` (`FormulaSubPiGenerator`, `formula_substitution.py:714`) | formulas with a constant: π and φ stay symbols (`198π`, `100φ`; maintainer 2026-10-05), `g = 9.8` and `√3 = 1.73` are stated values |
| 5.9.4 | Formula Sub: Multi-Step | `formula_sub_multi` (`FormulaSubMultiStepGenerator`, `formula_substitution.py:736`) | one lane over four multi-step formula shapes |

Question shape: `<query> $<letter> = <formula>$, $<letter> = <value>, …$?`.

Coverage (every lane over seeds 1-400):

```coverage
module: algebra/formula_substitution.py
stage | lane | tool | status | note
5.9.1 | formula_geometry_rectangle_area_large | python | record | 48/70 admitted, 3 distinct answers; few distinct instances (§8 B-4); degenerate: a response numeral over 5 digits (the one-step cap), 22/70 draws (maintainer ruling W2)
5.9.1 | formula_geometry_rectangle_area_one | python | beside | §8 B-1: one factor is 1 on every draw, so the answer is the other factor, a number the question states (79/79)
5.9.1 | formula_geometry_triangle_area_half | python | record | 73/73 admitted, 9 distinct answers
5.9.1 | formula_geometry_rectangle_perimeter_boundary | python | record | 65/65 admitted, 3 distinct answers; few distinct instances (§8 B-4)
5.9.1 | formula_geometry_box_volume_large | python | record | 66/66 admitted, 8 distinct answers
5.9.1 | formula_geometry_trapezoid_area_half_boundary | python | record | 47/47 admitted, 3 distinct answers; few distinct instances (§8 B-4)
5.9.2 | formula_physics_force_one_mass | python | beside | §8 B-1: the mass is 1 on every draw, so the answer copies the acceleration (70/70)
5.9.2 | formula_physics_force_zero_acceleration | python | beside | §8 B-1: one factor is 0 on every draw, so the answer is 0 (79/79)
5.9.2 | formula_physics_power_exact_boundary | python | record | 73/73 admitted, 3 distinct answers; few distinct instances (§8 B-4)
5.9.2 | formula_physics_distance_boundary | python | record | 65/65 admitted, 7 distinct answers
5.9.2 | formula_physics_work_large_product | python | record | 48/66 admitted, 3 distinct answers; few distinct instances (§8 B-4); degenerate: a response numeral over 5 digits (the one-step cap), 18/66 draws (maintainer ruling W2)
5.9.2 | formula_physics_velocity_zero_initial | python | record | 47/47 admitted, 5 distinct answers
5.9.3 | formula_pi_circumference_boundary | python | record | 47/47 admitted, 2 distinct answers; few distinct instances (§8 B-4)
5.9.3 | formula_pi_circle_area_one | python | beside | §8 B-1: the radius is 1 on every draw, so the answer is the constant itself, π (53/53)
5.9.3 | formula_pi_cylinder_volume_large | python | record | 53/53 admitted, 4 distinct answers; few distinct instances (§8 B-4)
5.9.3 | formula_pi_sphere_volume_fraction | python | record | 42/42 admitted, 3 distinct answers; few distinct instances (§8 B-4)
5.9.3 | formula_pi_circle_area_boundary | python | record | 56/56 admitted, 2 distinct answers; few distinct instances (§8 B-4)
5.9.3 | formula_constant_gravity_zero_time | python | beside | §8 B-1: the time is 0 on every draw, so the answer is 0 (55/55)
5.9.3 | formula_constant_sqrt3_half_decimal | python | beside | §8 B-2: the DSL answer is the product rounded to 2 places, a value the question never asks for (27/47 draws differ from the exact product)
5.9.3 | formula_constant_phi_boundary | python | record | 47/47 admitted, 2 distinct answers; few distinct instances (§8 B-4); the unknown's letter by the v2.3 letter slot (§9 N-1, §8 B-5)
5.9.4 | formula_sub_multi | python | record | 398/400 admitted, 266 distinct answers; degenerate: structural copies 2/400 (§8 B-3)
```

## 2. Tool

`python` for every lane. Band 5 is in bands 0-8, where STYLE.md §6.1 fixes Python.

## 3. Current DSL record

Verbatim from the training draw path, seeds 1 and 2 of each substage, with the
SmolLM2 token count of the formatted text (no EOS).

### 5.9.1 Formula Sub: Geometry

```text
===== seed 1  tokens 118  answer '99,900'
Work out $p = ρη$, $ρ = 999, η = 100$?
<|S|>
<|0|> $p = ρ × η$
<|1|> $ρ = 999, η = 100$
<|2|> $p = 999 × 100$
<|3|> $999 × 100 = 99,900$
<|4|> $p = 99,900$
<|/S|>
<|A|>
99,900
<|/A|>

===== seed 2  tokens 82  answer '9'
Evaluate $k = Uv$, $U = 1, v = 9$?
<|S|>
<|0|> $k = U × v$
<|1|> $U = 1, v = 9$
<|2|> $k = 1 × 9$
<|3|> $1 × 9 = 9$
<|4|> $k = 9$
<|/S|>
<|A|>
9
<|/A|>
```

### 5.9.2 Formula Sub: Physics

```text
===== seed 1  tokens 85  answer '9'
Work out $G = pρ$, $p = 1, ρ = 9$?
<|S|>
<|0|> $G = p × ρ$
<|1|> $p = 1, ρ = 9$
<|2|> $G = 1 × 9$
<|3|> $1 × 9 = 9$
<|4|> $G = 9$
<|/S|>
<|A|>
9
<|/A|>

===== seed 2  tokens 82  answer '0'
Evaluate $k = Uv$, $U = 9, v = 0$?
<|S|>
<|0|> $k = U × v$
<|1|> $U = 9, v = 0$
<|2|> $k = 9 × 0$
<|3|> $9 × 0 = 0$
<|4|> $k = 0$
<|/S|>
<|A|>
0
<|/A|>
```

### 5.9.3 Formula Sub: Constants

```text
===== seed 1  tokens 94  answer '198π'
Work out $G = 2πp$, $p = 99$?
<|S|>
<|0|> $G = 2 × π × p$
<|1|> $p = 99$
<|2|> $G = 2 × π × 99$
<|3|> $2 × π × 99 = 198π$
<|4|> $G = 198π$
<|/S|>
<|A|>
198π
<|/A|>

===== seed 2  tokens 73  answer 'π'
Evaluate $l = πk²$, $k = 1$?
<|S|>
<|0|> $l = π × k²$
<|1|> $k = 1$
<|2|> $l = π × 1²$
<|3|> $π × 1² = π$
<|4|> $l = π$
<|/S|>
<|A|>
π
<|/A|>
```

### 5.9.4 Formula Sub: Multi-Step

```text
===== seed 1  tokens 120  answer '399'
Work out $p = ρηλ$, $ρ = 19, η = 1, λ = 21$?
<|S|>
<|0|> $p = ρ × η × λ$
<|1|> $ρ = 19, η = 1, λ = 21$
<|2|> $p = 19 × 1 × 21$
<|3|> $19 × 1 × 21 = 399$
<|4|> $p = 399$
<|/S|>
<|A|>
399
<|/A|>

===== seed 2  tokens 112  answer '18'
Evaluate $U = (1/2)vN²$, $v = 4, N = 3$?
<|S|>
<|0|> $U = (1/2) × v × N²$
<|1|> $v = 4, N = 3$
<|2|> $U = (1/2) × 4 × 3²$
<|3|> $(1/2) × 4 × 3² = 18$
<|4|> $U = 18$
<|/S|>
<|A|>
18
<|/A|>
```

## 4. Instance and IR

```text
formula := target = expr(letters)     a fixed expression per lane
values  := {letter: number}          the listing, integers or 2-place decimals
query   := expr(values)
answer_type = rational                 comparator type `rational` (STYLE.md §7)
```

Since 2026-10-05 the 5.9.3 π and φ lanes answer an exact multiple of the symbol (`198π`, `972π`, `100φ`),
comparator type `expr`; the other lanes keep `rational`.

The generator keeps each lane's formula as a template and computes the answer
with `float` and `round(…, 2)` (`formula_substitution.py:194-319`; the √3 lane
at `:319`). To emit IR it exposes the formula and the value map; the program
is the formula with the map applied.

## 5. Tool records

Every program evaluates the question's formula at the question's values. The
formula is transcribed in its own operand order, and each letter is replaced
by the value the question lists for it. A letter's value is a numeral, so it
is written in place (STYLE.md §4.3). The listing order of the values differs
from the formula's order in some lanes (5.9.3 before 2026-10-05: `$l = πk²$, $k = 5, π = 3.14$`), so
each `bind:` line captures the formula's letters and matches the listing by
back-reference: the line holds only when the letter-to-value map is the one
its slots assume. The formula's own letters change per draw, so the line
captures them as `([^\W\d_])`; no letter is written in the program. The one
exception is `phi_boundary` (5.9.3), whose unknown has no value: its program
declares the unknown by the question's letter (§9 N-1), as
[literal-equations.md](literal-equations.md) does.

Exactness: a question decimal (`9.8`, `1.73`) is `Fraction('9.8')`, and the
formula's `(1/2)` or `(4/3)` is `Fraction(1, 2)` (STYLE.md §4.3). A division of
two integers is `Fraction(a, b)`. The generator computes with `float` and
`round(…, 2)` (§8 B-6); every admitted draw's DSL answer equals the exact
value, checked on seeds 1-400 by the comparator (`type: rational`).

The beside lanes that share a template group with a record lane sit in that
lane block (`lane:` lists them); the two beside lanes with their own template
group (gravity, √3) have a block of their own, which only their exemplar
fills.
### 5.9.1 Formula Sub: Geometry

Largest admitted record of seeds 1-400: seed 317, 101 tokens.

```lane
stage: 5.9.1
lane: formula_geometry_box_volume_large
tool: python
type: rational
op: eval_at(m1, m2)
```

```record
stage: 5.9.1
lane: formula_geometry_box_volume_large
seed: 133
source: sampler
tool: python
kind: value
tokens: 63
---
What is the value of $R = ekK$, $e = 99, k = 100, K = 10$?
<|tool|>python
print(99 * 100 * 10)
<|/tool|>
<|A|>99,000<|/A|><|endoftext|>
```

```record
stage: 5.9.1
lane: formula_geometry_box_volume_large
seed: 256
source: sampler
tool: python
kind: value
tokens: 64
---
What is the value of $W = fιδ$, $f = 99, ι = 100, δ = 10$?
<|tool|>python
print(99 * 100 * 10)
<|/tool|>
<|A|>99,000<|/A|><|endoftext|>
```

```record
stage: 5.9.1
lane: formula_geometry_box_volume_large
seed: 317
source: sampler
tool: python
kind: value
tokens: 101
---
What is the value of $z = Fηλ$, $F = 10, η = 100, λ = 9$?
<|tool|>python
import sympy
F, η, λ = sympy.symbols('F η λ')
print((F * η * λ).subs({F: 10, η: 100, λ: 9}))
<|/tool|>
<|A|>9,000<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 1, 86 tokens.

```lane
stage: 5.9.1
lane: formula_geometry_rectangle_area_large formula_geometry_rectangle_area_one
tool: python
type: rational
degenerate: n[0] * n[1] >= 100000
op: eval_at(m1, m2)
```

```record
stage: 5.9.1
lane: formula_geometry_rectangle_area_one
seed: 2
source: beside
tool: python
kind: value
note: §8 B-1: the old lane always has a factor 1; the sibling draws both factors from 2 up (U changed from 1 to 7)
tokens: 68
---
Evaluate $k = Uv$, $U = 7, v = 9$?
<|tool|>python
import sympy
U, v = sympy.symbols('U v')
print((U * v).subs({U: 7, v: 9}))
<|/tool|>
<|A|>63<|/A|><|endoftext|>
```

```record
stage: 5.9.1
lane: formula_geometry_rectangle_area_large
seed: 1
source: sampler
tool: python
kind: value
tokens: 86
---
Work out $p = ρη$, $ρ = 999, η = 100$?
<|tool|>python
import sympy
ρ, η = sympy.symbols('ρ η')
print((ρ * η).subs({ρ: 999, η: 100}))
<|/tool|>
<|A|>99,900<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 242, 89 tokens.

```lane
stage: 5.9.1
lane: formula_geometry_rectangle_perimeter_boundary
tool: python
type: rational
op: eval_at(m1, m2)
```

```record
stage: 5.9.1
lane: formula_geometry_rectangle_perimeter_boundary
seed: 45
source: sampler
tool: python
kind: value
tokens: 59
---
Compute the value of $G = 2k + 2M$, $k = 10, M = 100$?
<|tool|>python
print(2 * 10 + 2 * 100)
<|/tool|>
<|A|>220<|/A|><|endoftext|>
```

```record
stage: 5.9.1
lane: formula_geometry_rectangle_perimeter_boundary
seed: 242
source: sampler
tool: python
kind: value
tokens: 89
---
Figure out $ω = 2ν + 2υ$, $ν = 9, υ = 100$?
<|tool|>python
import sympy
ν, υ = sympy.symbols('ν υ')
print((2 * ν + 2 * υ).subs({ν: 9, υ: 100}))
<|/tool|>
<|A|>218<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 27, 98 tokens.

```lane
stage: 5.9.1
lane: formula_geometry_trapezoid_area_half_boundary
tool: python
type: decimal
op: decimal_eval_at(m1, m2)
```

```record
stage: 5.9.1
lane: formula_geometry_trapezoid_area_half_boundary
seed: 376
source: sampler
tool: python
kind: value
tokens: 79
---
What is the value of $L = (1/2)(u + χ)m$, $u = 10, χ = 100, m = 1$?
<|tool|>python
from decimal import Decimal
print((Decimal(1) / 2 * (10 + 100)).normalize())
<|/tool|>
<|A|>55<|/A|><|endoftext|>
```

```record
stage: 5.9.1
lane: formula_geometry_trapezoid_area_half_boundary
seed: 27
source: sampler
tool: python
kind: value
tokens: 98
---
What is the value of $K = (1/2)(z + j)i$, $z = 10, j = 100, i = 1$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction(1, 2) * (10 + 100)
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>55<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 142, 87 tokens.

```lane
stage: 5.9.1
lane: formula_geometry_triangle_area_half
tool: python
type: decimal
op: decimal_eval_at(m1, m2)
```

```record
stage: 5.9.1
lane: formula_geometry_triangle_area_half
seed: 17
source: sampler
tool: python
kind: value
tokens: 65
---
Compute the value of $U = (1/2)Lw$, $L = 99, w = 5$?
<|tool|>python
from decimal import Decimal
print(Decimal(1) / 2 * 99 * 5)
<|/tool|>
<|A|>247.5<|/A|><|endoftext|>
```

```record
stage: 5.9.1
lane: formula_geometry_triangle_area_half
seed: 193
source: sampler
tool: python
kind: value
tokens: 66
---
Find the value of $M = (1/2)Iω$, $I = 99, ω = 3$?
<|tool|>python
from decimal import Decimal
print(Decimal(1) / 2 * 99 * 3)
<|/tool|>
<|A|>148.5<|/A|><|endoftext|>
```

```record
stage: 5.9.1
lane: formula_geometry_triangle_area_half
seed: 142
source: sampler
tool: python
kind: value
tokens: 87
---
What is the value of $ν = (1/2)KS$, $K = 99, S = 3$?
<|tool|>python
from decimal import Decimal
from fractions import Fraction
x = Fraction(1, 2) * 99 * 3
print(Decimal(x.numerator) / x.denominator)
<|/tool|>
<|A|>148.5<|/A|><|endoftext|>
```

### 5.9.2 Formula Sub: Physics

Largest admitted record of seeds 1-400: seed 398, 85 tokens.

```lane
stage: 5.9.2
lane: formula_physics_distance_boundary formula_physics_force_one_mass formula_physics_force_zero_acceleration formula_physics_work_large_product
tool: python
type: rational
degenerate: n[0] * n[1] >= 100000
op: eval_at(m1, m2)
```

```record
stage: 5.9.2
lane: formula_physics_distance_boundary
seed: 45
source: sampler
tool: python
kind: value
tokens: 50
---
Compute the value of $G = kM$, $k = 100, M = 10$?
<|tool|>python
print(100 * 10)
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```record
stage: 5.9.2
lane: formula_physics_force_one_mass
seed: 1
source: beside
tool: python
kind: value
note: §8 B-1: the old lane always has a factor 1; the sibling draws both factors from 2 up (p changed from 1 to 6)
tokens: 73
---
Work out $G = pρ$, $p = 6, ρ = 9$?
<|tool|>python
import sympy
p, ρ = sympy.symbols('p ρ')
print((p * ρ).subs({p: 6, ρ: 9}))
<|/tool|>
<|A|>54<|/A|><|endoftext|>
```

```record
stage: 5.9.2
lane: formula_physics_force_zero_acceleration
seed: 2
source: beside
tool: python
kind: value
note: §8 B-1: the old lane always has a factor 0; the sibling draws both factors from 2 up (v changed from 0 to 4)
tokens: 39
---
Evaluate $k = Uv$, $U = 9, v = 4$?
<|tool|>python
print(9 * 4)
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

```record
stage: 5.9.2
lane: formula_physics_work_large_product
seed: 398
source: sampler
tool: python
kind: value
tokens: 85
---
Calculate $η = Vι$, $V = 1,000, ι = 99$?
<|tool|>python
import sympy
V, ι = sympy.symbols('V ι')
print((V * ι).subs({V: 1000, ι: 99}))
<|/tool|>
<|A|>99,000<|/A|><|endoftext|>
```

```record
stage: 5.9.2
lane: formula_physics_work_large_product
seed: 25
source: sampler
tool: python
kind: value
tokens: 49
---
Work out $N = λf$, $λ = 999, f = 99$?
<|tool|>python
print(999 * 99)
<|/tool|>
<|A|>98,901<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 129, 85 tokens.

```lane
stage: 5.9.2
lane: formula_physics_power_exact_boundary
tool: python
type: rational
op: eval_at(m1, m2)
```

```record
stage: 5.9.2
lane: formula_physics_power_exact_boundary
seed: 129
source: sampler
tool: python
kind: value
tokens: 85
---
Find the value of $f = Z/C$, $Z = 10,000, C = 100$?
<|tool|>python
import sympy
Z, C = sympy.symbols('Z C')
print((Z / C).subs({Z: 10000, C: 100}))
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 5.9.2
lane: formula_physics_power_exact_boundary
seed: 142
source: sampler
tool: python
kind: value
tokens: 66
---
What is the value of $ν = v/K$, $v = 99,900, K = 100$?
<|tool|>python
from fractions import Fraction
print(Fraction(99900, 100))
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 376, 99 tokens.

```lane
stage: 5.9.2
lane: formula_physics_velocity_zero_initial
tool: python
type: rational
op: eval_at(m1, m2)
```

```record
stage: 5.9.2
lane: formula_physics_velocity_zero_initial
seed: 376
source: sampler
tool: python
kind: value
tokens: 99
---
What is the value of $L = u + χm$, $u = 0, χ = 10, m = 10$?
<|tool|>python
import sympy
u, χ, m = sympy.symbols('u χ m')
print((u + χ * m).subs({u: 0, χ: 10, m: 10}))
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

### 5.9.3 Formula Sub: Constants

Largest admitted record of seeds 1-400: seed 275, 68 tokens.

```lane
stage: 5.9.3
lane: formula_pi_circle_area_boundary formula_pi_circle_area_one
tool: python
type: expr
declare: euler=no
op: eval_at(m1, m2)
```

```record
stage: 5.9.3
lane: formula_pi_circle_area_boundary
seed: 160
source: sampler
tool: python
kind: value
tokens: 67
---
Find the value of $Z = πw²$, $w = 10$?
<|tool|>python
import sympy
w = sympy.symbols('w')
print((sympy.pi * w ** 2).subs(w, 10))
<|/tool|>
<|A|>100π<|/A|><|endoftext|>
```

```record
stage: 5.9.3
lane: formula_pi_circle_area_one
seed: 2
source: beside
tool: python
kind: value
note: §8 B-1: the old lane always has k = 1; the sibling draws k from 2 up (k changed from 1 to 5); π stays a symbol (maintainer 2026-10-05)
tokens: 62
---
Evaluate $l = πk²$, $k = 5$?
<|tool|>python
import sympy
k = sympy.symbols('k')
print((sympy.pi * k ** 2).subs(k, 5))
<|/tool|>
<|A|>25π<|/A|><|endoftext|>
```

```record
stage: 5.9.3
lane: formula_pi_circle_area_boundary
seed: 353
source: sampler
tool: python
kind: value
tokens: 65
---
What is the value of $W = πl²$, $l = 9$?
<|tool|>python
import sympy
l = sympy.symbols('l')
print((sympy.pi * l ** 2).subs(l, 9))
<|/tool|>
<|A|>81π<|/A|><|endoftext|>
```

```record
stage: 5.9.3
lane: formula_pi_circle_area_boundary
seed: 275
source: sampler
tool: python
kind: value
tokens: 68
---
What is the value of $L = πO²$, $O = 10$?
<|tool|>python
import sympy
O = sympy.symbols('O')
print((sympy.pi * O ** 2).subs(O, 10))
<|/tool|>
<|A|>100π<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 82, 70 tokens.

```lane
stage: 5.9.3
lane: formula_pi_circumference_boundary
tool: python
type: expr
declare: euler=no
op: eval_at(m1, m2)
```

```record
stage: 5.9.3
lane: formula_pi_circumference_boundary
seed: 18
source: sampler
tool: python
kind: value
tokens: 67
---
Compute the value of $η = 2πQ$, $Q = 99$?
<|tool|>python
import sympy
Q = sympy.symbols('Q')
print((2 * sympy.pi * Q).subs(Q, 99))
<|/tool|>
<|A|>198π<|/A|><|endoftext|>
```

```record
stage: 5.9.3
lane: formula_pi_circumference_boundary
seed: 82
source: sampler
tool: python
kind: value
tokens: 70
---
What is the value of $τ = 2πL$, $L = 100$?
<|tool|>python
import sympy
L = sympy.symbols('L')
print((2 * sympy.pi * L).subs(L, 100))
<|/tool|>
<|A|>200π<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 337, 98 tokens.

```lane
stage: 5.9.3
lane: formula_pi_cylinder_volume_large
tool: python
type: expr
declare: euler=no
op: eval_at(m1, m2)
```

```record
stage: 5.9.3
lane: formula_pi_cylinder_volume_large
seed: 337
source: sampler
tool: python
kind: value
tokens: 98
---
What is the value of $b = πυ²ω$, $υ = 10, ω = 100$?
<|tool|>python
import sympy
υ, ω = sympy.symbols('υ ω')
print((sympy.pi * υ ** 2 * ω).subs({υ: 10, ω: 100}))
<|/tool|>
<|A|>10,000π<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 365, 83 tokens.

```lane
stage: 5.9.3
lane: formula_pi_sphere_volume_fraction
tool: python
type: expr
declare: euler=no
op: eval_at(m1, m2)
```

```record
stage: 5.9.3
lane: formula_pi_sphere_volume_fraction
seed: 365
source: sampler
tool: python
kind: value
tokens: 83
---
What is the value of $t = (4/3)πK³$, $K = 9$?
<|tool|>python
import sympy
K = sympy.symbols('K')
print((sympy.Rational(4, 3) * sympy.pi * K ** 3).subs(K, 9))
<|/tool|>
<|A|>972π<|/A|><|endoftext|>
```

```lane
stage: 5.9.3
lane: formula_constant_gravity_zero_time
tool: python
type: rational
declare: euler=no
op: eval_at(m1, m2)
```

```record
stage: 5.9.3
lane: formula_constant_gravity_zero_time
seed: 7
source: beside
tool: python
kind: value
note: §8 B-1: the old lane always has Z = 0; the sibling draws Z from 1 up (Z changed from 0 to 3); answer in §3.1 rational notation
tokens: 80
---
Compute $u = gZ$, $Z = 3, g = 9.8$?
<|tool|>python
import sympy
g, Z = sympy.symbols('g Z')
print((g * Z).subs({Z: 3, g: sympy.Rational('9.8')}))
<|/tool|>
<|A|>147/5<|/A|><|endoftext|>
```

```lane
stage: 5.9.3
lane: formula_constant_sqrt3_half_decimal
tool: python
type: rational
wording: 3
declare: euler=no
op: eval_at(m1, m2)
```

```record
stage: 5.9.3
lane: formula_constant_sqrt3_half_decimal
seed: 9
source: beside
tool: python
kind: value
note: §8 B-2: the old answer 85.64 is (99/2)·1.73 = 85.635 rounded, which the question never asks; the sibling answers the exact product in §3.1 rational notation
tokens: 108
---
Figure out $I = (r/2)√3$, $r = 99, √3 = 1.73$?
<|tool|>python
import sympy
r = sympy.symbols('r')
print((r / 2 * sympy.sqrt(3)).subs({r: 99, sympy.sqrt(3): sympy.Rational('1.73')}))
<|/tool|>
<|A|>17,127/200<|/A|><|endoftext|>
```

`formula_constant_phi_boundary` states an equation, not a formula to
evaluate: `$U/L = φ$` with the value of `L`, and the unknown `U` has no
value. φ is the golden ratio (`declare: golden=yes`), which the question
writes as a symbol since 2026-10-05, so the answer keeps it (`100φ`). The op
`solve_at(m1, m2)` writes the value in (or `.subs` it) and solves the linear
equation for the one letter left, `sympy.solve(sympy.Eq(U / 100,
sympy.GoldenRatio), U)[0]`. It does not multiply both sides, which is the DSL
channel's hand step. sympy prints `100*GoldenRatio`; the `read:` line reads
the DSL's `100φ` as the same product.

Largest admitted record of seeds 1-400: seed 279, 93 tokens.

```lane
stage: 5.9.3
lane: formula_constant_phi_boundary
tool: python
type: expr
read: $0φ => $0 * GoldenRatio
declare: golden=yes
op: solve_at(m1, m2)
```

```record
stage: 5.9.3
lane: formula_constant_phi_boundary
seed: 17
source: sampler
tool: python
kind: value
tokens: 80
---
Compute the value of $U/L = φ$, $L = 100$?
<|tool|>python
import sympy
U = sympy.symbols('U')
print(sympy.solve(sympy.Eq(U / 100, sympy.GoldenRatio), U)[0])
<|/tool|>
<|A|>100φ<|/A|><|endoftext|>
```

```record
stage: 5.9.3
lane: formula_constant_phi_boundary
seed: 24
source: sampler
tool: python
kind: value
tokens: 83
---
Determine $B/v = φ$, $v = 99$?
<|tool|>python
import sympy
B, v = sympy.symbols('B v')
print(sympy.solve(sympy.Eq(B / v, sympy.GoldenRatio).subs(v, 99), B)[0])
<|/tool|>
<|A|>99φ<|/A|><|endoftext|>
```

```record
stage: 5.9.3
lane: formula_constant_phi_boundary
seed: 340
source: sampler
tool: python
kind: value
tokens: 87
---
Determine the value of $ω/p = φ$, $p = 99$?
<|tool|>python
import sympy
ω, p = sympy.symbols('ω p')
print(sympy.solve(sympy.Eq(ω / p, sympy.GoldenRatio).subs(p, 99), ω)[0])
<|/tool|>
<|A|>99φ<|/A|><|endoftext|>
```

```record
stage: 5.9.3
lane: formula_constant_phi_boundary
seed: 279
source: sampler
tool: python
kind: value
tokens: 93
---
What is the value of $g/ν = φ$, $ν = 100$?
<|tool|>python
import sympy
g, ν = sympy.symbols('g ν')
print(sympy.solve(sympy.Eq(g / ν, sympy.GoldenRatio).subs(ν, 100), g)[0])
<|/tool|>
<|A|>100φ<|/A|><|endoftext|>
```

### 5.9.4 Formula Sub: Multi-Step

Largest admitted record of seeds 1-400: seed 287, 120 tokens.

```lane
stage: 5.9.4
lane: formula_sub_multi
tool: python
type: rational
degenerate: search(r'\$([^\W\d_]) = ([^\W\d_])([^\W\d_])([^\W\d_])\$[^$]*\$\2 = [−-]?[\d,.]+, \3 = 1, \4 = 1\$', q) or search(r'\$([^\W\d_]) = ([^\W\d_])([^\W\d_])([^\W\d_])\$[^$]*\$\2 = 1, \3 = [−-]?[\d,.]+, \4 = 1\$', q)
declare: euler=no
op: eval_at(m1, m2)
```

```record
stage: 5.9.4
lane: formula_sub_multi
seed: 287
source: sampler
tool: python
kind: value
tokens: 120
---
What is the value of $p = vυ + (1/2)βυ²$, $v = 10, β = 6, υ = 1$?
<|tool|>python
import sympy
v, υ, β = sympy.symbols('v υ β')
print((v * υ + sympy.Rational(1, 2) * β * υ ** 2).subs({v: 10, β: 6, υ: 1}))
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

```record
stage: 5.9.4
lane: formula_sub_multi
seed: 346
source: sampler
tool: python
kind: value
tokens: 85
---
Find the value of $o = Oη + (1/2)ωη²$, $O = 19, ω = 10, η = 2$?
<|tool|>python
from fractions import Fraction
print(19 * 2 + Fraction(1, 2) * 10 * 2 ** 2)
<|/tool|>
<|A|>58<|/A|><|endoftext|>
```

## 6. Contract check

| choice | fixed by |
|---|---|
| template | the lane's formula as the question writes it; one `bind:` line per formula and listing order |
| slot values | the listed values, matched to the formula's letters by back-reference |
| exact numbers | a decimal `Fraction('d')`, a written fraction `Fraction(p, q)` (STYLE.md §4.3) |
| names | none in the program: each letter is replaced by its numeral |
| output | the exact value, type `rational` |
| guess | the DSL answer (STYLE.md §3) |

Hidden choices: none. The answer is a function of the question on every
admitted draw.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed. No phrase in
it names a method or a number type, so none implies a second program for these
questions. A family does not choose or exclude phrases.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | **No factor fixed at 0 or 1.** The sibling draws every factor from 2 up (a time from 1 up), so the answer is not one of the stated values or 0. | 5.9.1 `rectangle_area_one` seed 2 `$k = Uv$, $U = 1, v = 9$` → 9 (79/79 copy a factor); 5.9.2 `force_one_mass` seed 1 `$G = pρ$, $p = 1, ρ = 9$` → 9 (70/70); `force_zero_acceleration` seed 2 `$k = Uv$, $U = 9, v = 0$` → 0 (79/79); 5.9.3 `circle_area_one` seed 2 `$l = πk²$, $k = 1$` → π (53/53); `gravity_zero_time` seed 7 `$u = gZ$, $Z = 0, g = 9.8$` → 0 (55/55) | **yes**: the five lanes are `beside` |
| B-2 | **The answer is the exact value.** `(r/2)√3` with `√3 = 1.73` is `r·1.73/2`, which has three decimal places for odd `r`; the generator rounds it to two. The sibling answers the exact product (p/q, STYLE.md §3.1). | 5.9.3 `sqrt3_half_decimal` seed 9 `$I = (r/2)√3$, $r = 99, √3 = 1.73$` → `85.64`, exact 85.635 = 17,127/200; 27 of 47 draws differ | **yes**: `beside`, cause WRONG-ANSWER |
| B-3 | **No structural copy.** 5.9.4 draws `$p = ρηλ$` with two of the three values 1: the answer is the third value. | 5.9.4, 2/400 draws: seed 23 `$N = γWω$, $γ = 949, W = 1, ω = 1$` → 949; seed 317 → 10. Seed 1 (`η = 1` only) is real work and stays. Admission drops them (`degenerate:`). | no |
| B-4 | **Enough distinct instances.** Most 5.9.1-5.9.3 lanes draw a handful of value sets: 2 distinct answers in `circumference_boundary` (47 draws) and `circle_area_boundary` (56), 3 in `power_exact_boundary` (73), 4 in `rectangle_area_large` (70). A model can memorize them. | per-lane distinct answers in §5 token table | no: each draw is correct and the answer is computed |
| B-5 | **A name the template can state.** `formula_constant_phi_boundary` asks for the unknown of `U/L = φ`; a program solves for the question's letter, one of 33 letters over 47 draws. Closed by STYLE v2.3: the letter slot `%1` = `v1` names it (§9 N-1). The lane still draws only 2 answers (`100φ`, `99φ`; `162`, `160.38` before 2026-10-05), which is B-4 and does not block. | seed 17 `$U/L = φ$, $L = 100$` → `100φ`; seed 24 `$B/v = φ$, $v = 99$` → `99φ` | no: the lane is `record` |
| B-6 | The generator computes with `float` and `round(…, 2)`; the sibling computes with `Fraction`. It is the cause of B-2 and is harmless on the record lanes today (every admitted DSL answer equals the exact value, seeds 1-400). Since 2026-10-05 the π and φ formulas compute the exact coefficient of the symbol (`Fraction`), so B-6 stays only in the `g`, `ℯ`, `√2`, `√3` and 5.9.1/5.9.2/5.9.4 formulas. | `formula_substitution.py` (`compute` of each formula) | no |

## 9. Conventions

- **F-1. The listing is matched by back-reference.** A `bind:` line captures
  the formula's letters and requires the listing to name them in the order
  the slots assume. Rejected: binding by position alone (it would mis-fill a
  draw whose listing order differs from the formula's, which no seed of 1-400
  draws today but the generator does not forbid).
- **F-2. Beside answers in p/q.** STYLE.md §3.1 has no decimal row, so the
  beside exemplars write `157/2`, `147/5` and `17,127/200` (§10).
- **N-1. A question letter in the program is a letter slot (STYLE.md v2.3
  §8.4.3).** STYLE.md §4.3 names an object by the question's name for it, and
  a sympy symbol is how an unknown exists in a program. The generators draw
  every letter from a pool of 68 (Latin and Greek), so a fixed template
  could not name them; under v2.2 this lane was `none` (L5). v2.3 adds the
  slot `%k`, bound to `vN`, the N-th letter of the question's `$...$` spans
  (repeats counted). In `$U/L = φ$, $L = 100, φ = 1.62$` the letters were
  U, L, φ, L, φ, so the unknown was `v1`, and the bind line's back-reference
  `\2 = …` checked that the listed value belongs to the divisor. L93 checks
  that every declared symbol is a letter the question writes. Since
  2026-10-05 the lane is the op `solve_at(m1, m2)`: the unknown is the one
  letter of the formula the values do not give, so no slot names it.

## 10. Open questions for the maintainer

1. STYLE.md §3.1 gives no canonical decimal notation for a sibling answer.
   The DSL of 5.9 writes decimals (`40.5`, `3,052.08`). Should the siblings
   keep decimals (then the √3 sibling answers `85.635`) or use p/q as here?

## 11. Not verified

- The beside exemplars are my design of the sibling lanes; no sibling
  generator exists.
- B-4 is measured by distinct answers over seeds 1-400 only.
- Lint and admission results: see the leaf report of L5 (gates file
`/tmp/claude-1000/b26/gates/L5.md`); this file does not restate a count that
can go stale.
