# Trace family: geometry.projective_affine_bridge (band 64.1-64.6: homogeneous coordinates, cross ratio, affine maps, inversion, Möbius maps)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-11-06, W-G63); the `lint_records.py` result is in the W-G63 gate file.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G63 (Spec 03 stage building, T-703). Date: 2026-11-06. Measured at `d8278a3` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean ops are
in `ops/lean_curved.py` (incidence, projective equivalence and scale, the image
dot product, |det A|, the area scale factor and the image area, the pole and the
value of a Möbius map) and in other modules where the concept already has an op
(STYLE §5.6): `invertible_matrix_verdict` (band 11), `inversion_image_distance`
and `inversion_radius` (band 10), `synth_inversion_circle_line_distance`
(band 21). The Python ops are in `ops/curved.py`.

**Result.** 28 lanes. 18 `record` (11 Lean, 7 Python), 10 `none`.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 64.1 | homogeneous coordinates | `HomogeneousIncidenceGenerator` | points [x:y:z], incidence l(P), P ~ Q and its scale |
| 64.2 | projective lines and duality | `ProjectiveLinesDualityGenerator` | the meet l × m and the join P × Q |
| 64.3 | cross ratio | `CrossRatioHarmonicGenerator` | CR(a,b;c,d), the harmonic test, invariance under a map |
| 64.4 | affine invariants | `AffineInvariantsGenerator` | ratios on a line, the image dot product, area scaling, invertibility |
| 64.5 | inversion | `InversiveGeometrySystemGenerator` | OP·OP′ = R², the image of a circle through O |
| 64.6 | Möbius maps | `MobiusTransformSeedsGenerator` | a value, the pole, the image of ∞, composition by matrices |

```coverage
module: geometry/projective_affine_bridge.py
stages: 64.1 64.2 64.3 64.4 64.5 64.6
stage | lane | tool | status | note
64.1 | incidence_value | lean | record | `exclude:` drops the frame `Compute $l(P)$ …`, which answers a number here and a label in line_incidence (30/96, §8 B-3); 66 admitted, 35 answers, 66 instances, modal 11%; template group with line_incidence (none)
64.1 | point_equivalence | lean | record | 61 admitted, 2 answers, 59 instances, modal 72% (`true`, §8 B-7)
64.1 | scale_factor | lean | record | 94 admitted, 8 answers, 92 instances, modal 17%; k is a coordinate of P on 24/94 draws, where Q has the coordinate 1 (§8 B-8)
64.1 | line_incidence | lean | none | a read: the answer is `l(P) = 0` on 51/51 draws, `true` 70%; template group with incidence_value (record), and a label and a value cannot share one block (§8 B-2)
64.1 | infinity_point | lean | none | a read: the answer is `third coordinate = 0` on 54/54 draws, `true` 55% (§8 B-2)
64.1 | zero_point_reject | lean | none | constant label `false` on 44/44 draws, one instance [0:0:0] (§8 B-1)
64.2 | line_intersection | python | record | `exclude:` drops `Find $l×m$ …`, whose answer is not the product it asks for on 25/37 (37/124, §8 B-4); 87 admitted, 84 answers, 87 instances, modal 2%; one block with parallel_intersection (one template group)
64.2 | parallel_intersection | python | record | `exclude:` drops `Find $l×m$ …` (25/98, the answer is the product on 1/25, §8 B-4); 73 admitted, 32 answers, 73 instances, modal 15%
64.2 | line_through_points | python | record | `exclude:` drops `Compute $P×Q$ …` (38/137, the answer is the product on 6/38, §8 B-4); 99 admitted, 91 answers, 99 instances, modal 3%
64.2 | coincident_reject | python | none | constant answer `undefined` on 41/41 draws: proportional lines, whose cross product is the zero triple (lean/ev/none_rows.lean `e5`) (§8 B-1)
64.3 | finite_cross_ratio | python | record | Python: Mathlib defines no cross ratio, so a Lean statement is the formula ((a − c)(b − d))/((a − d)(b − c)), an arithmetic shadow (§2; STYLE A.2 C-14); 109 admitted, 90 answers, 107 instances, modal 3%; template group with duplicate_undefined (none)
64.3 | duplicate_undefined | python | none | constant answer `undefined` on 97/97 draws (B = C); template group with finite_cross_ratio (record) (§8 B-1)
64.3 | infinity_harmonic | lean | none | no reader: all 100/100 questions write ∞ as a point, which no `$…$` reading takes; `false` 54% (§8 B-2)
64.3 | projective_invariant | lean | none | a read: the answer is `f has no square, power or quotient` on 94/94 draws, `true` 81% (§8 B-2)
64.4 | angle_gate | lean | record | 78 admitted, 41 answers, 78 instances, modal 38%
64.4 | area_scale | lean | record | 139 admitted, 109 answers, 139 instances, modal 4%
64.4 | invertible_gate | lean | record | the band-11 op `invertible_matrix_verdict` (`IsUnit`, STYLE §5.6); 46 admitted, 2 answers, 46 instances, modal 52% (`true`, §8 B-7)
64.4 | line_ratio | python | record | 137 admitted, 122 answers, 137 instances, modal 3%
64.5 | point_inversion | lean | record | `degenerate:` drops OP = R, whose image is P (5/148, §8 B-5); 143 admitted, 129 answers, 138 instances, modal 1%
64.5 | radius_from_distances | lean | record | `degenerate:` drops OP = OP′, whose R is the given distance (19/80, §8 B-5); 61 admitted, 14 answers, 51 instances, modal 13%
64.5 | circle_image_line | lean | record | the band-21 op `synth_inversion_circle_line_distance` (one op per concept, STYLE §5.6): `EuclideanGeometry.image_inversion_sphere_dist_center` and the line's distance from O; `wording: 0` (the centre's 0); 69 admitted, 58 answers, 66 instances, modal 6%; over 512: the band-21 op's proof shows the image of the whole circle is the line (both inclusions, `EuclideanGeometry.inversion` unfolded per coordinate); a shorter statement would name only the far point, not the image the question asks
64.5 | center_undefined | python | none | cannot state: constant answer `undefined` on 37/37 draws (the image of O); Lean states R²·0/‖0‖² = 0 (lean/ev/none_rows.lean `e3`) (§8 B-1)
64.5 | classify_image | python | none | no reader: 42/66 questions write the circle as `c: (x−…)²+…`, a labelled equation no reading takes; the 24 line questions are a read of `c = 0`; `circle` 53% (§8 B-2)
64.6 | evaluate_finite | lean | record | 117 admitted, 85 answers, 117 instances, modal 5%; template group with pole_infinity (none)
64.6 | pole_point | lean | record | 72 admitted, 34 answers, 72 instances, modal 7%
64.6 | infinity_image | python | record | `exclude:` drops `… for $a=…$, $c=…$`, which states a and c and not the map (11/69, §8 B-6); `degenerate:` drops a map with a constant denominator or none, w(∞) = ∞ (3/69, §8 B-6); 55 admitted, 29 answers, 55 instances, modal 9%
64.6 | matrix_composition | python | record | 103 admitted, 103 answers, 103 instances, modal 1%
64.6 | pole_infinity | lean | none | cannot state: constant answer `∞` on 39/39 draws; Lean's x / 0 = 0 gives the value 0 (lean/ev/none_rows.lean `e2`); template group with evaluate_finite (record) (§8 B-1)
```

## 2. Tool

Band 64 is past band 30: STYLE §6.1 makes a lane Lean when its template
states the question's property and the kernel accepts it, else Python, and
Appendix A.2 (C-14) fails an arithmetic shadow there. A template group shares
one tool (L53).

| lane | tool | statement or program | why |
|---|---|---|---|
| incidence_value | lean | `![(-4 : ℤ), -3, -3] ⬝ᵥ ![2, 1, -5] = 4` | the incidence value is the dot product (`dotProduct`) |
| point_equivalence | lean | `∃ k : ℚ, k ≠ 0 ∧ P = k • Q`, or its negation | the relation that defines a point of the projective plane |
| scale_factor | lean | `P = (k : ℚ) • Q` | the scale of that relation |
| line_intersection, parallel_intersection, line_through_points | python | `sympy.Matrix(l).cross(sympy.Matrix(m))`, normalized | the hole is not unique: every nonzero multiple of the answer meets l and m (`ignored/spec03/w-g63/lean/ev/probe642.lean`, t1-t3 all check); the DSL picks the representative with gcd 1 and a positive first entry, a convention no statement fixes |
| finite_cross_ratio | python | `Fraction((5 - 4) * (6 + 2), (5 + 2) * (6 - 4))` | Mathlib defines no cross ratio: a Lean statement is the formula, an arithmetic shadow |
| angle_gate | lean | `Matrix.mulVec A u ⬝ᵥ Matrix.mulVec A v = 0` | the image dot product |
| area_scale | lean | `∀ s, volume s = 35 → (volume (Matrix.toLin' A '' s)).toReal = 1085` | `MeasureTheory.Measure.addHaar_image_linearMap` |
| invertible_gate | lean | `IsUnit (!![…] : Matrix (Fin 2) (Fin 2) ℝ)` | the band-11 op (one op per concept) |
| line_ratio | python | T(A) + t·(T(B) − T(A)) | the affine image of a point of the line AB; Lean would restate T at P, a shadow of the ratio property the stage teaches |
| point_inversion, radius_from_distances | lean | `EuclideanGeometry.dist_center_inversion` | the band-10 ops |
| circle_image_line | lean | the image of the circle through O is the perpendicular bisector of O and Y′, at distance R²/(2c) | the band-21 op `synth_inversion_circle_line_distance` |
| evaluate_finite | lean | the map's body at z, `norm_num` over ℚ | the value of a map the question defines |
| pole_point | lean | `{z : ℝ \| cz + d = 0 ∧ az + b ≠ 0} = {v}` | the pole is where the denominator vanishes and the numerator does not |
| infinity_image | python | `sympy.limit(w, z, sympy.oo)` | a faithful statement is the limit over `Filter.cocompact ℂ`; two attempts did not close (`ignored/spec03/w-g63/lean/p8/j.lean`, `k.lean`), so the lane does not pass the probe (§10) |
| matrix_composition | python | the product of the coefficient matrices | the composed map's coefficients are fixed only up to a common factor (`lean/ev/probe64.lean` g1, g2): no unique hole |

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 64.5 --seeds 1` (working tree on `d8278a3`).

```text
stage 64.5  generator 0 inversive_geometry_system_64_5  class olympiad_data.generators.geometry.projective_affine_bridge.InversiveGeometrySystemGenerator

===== seed 1  generator 0 inversive_geometry_system_64_5  lane point_inversion  tokens 147  answer '45'
$R=15$, $OP=5$. Find $OP'$ under inversion.
<|S|>
<|0|> $R=15,OP=5$
<|1|> $OP·OP'=R²$
<|2|> $R²=15·15=225$
<|3|> $5·OP'=225$
<|4|> $gate: OP≠0 = true$
<|5|> $OP'=225÷5=225/5$
<|6|> $\gcd(225,5)=5$
<|7|> $OP'=(225÷5)/(5÷5)=45$
<|/S|>
<|A|>
45
<|/A|>
```

## 4. Instance and IR

- Integer homogeneous triples, integer 2×2 matrices written `(a,b;c,d)` or `[[a,b],[c,d]]`, Möbius maps with integer coefficients, integer inversion radii and distances.
- The questions write `[x:y:z]`, `(a,b;c,d)` and `CR(a,b;c,d)`, which no `$…$` reading takes, so most op lines read the question's numbers (`nN`, with their signs) in the order the op names.

## 5. Tool records

```lane
stage: 64.1
lane: incidence_value
tool: lean
kind: value
type: int
hole-type: ℤ
exclude: search('^Compute \\$l\\(P\\)\\$', q)
op: incidence_value(n1, n2, n3, n4, n5, n6)
```

```record
stage: 64.1
lane: incidence_value
seed: 2
source: sampler
tool: lean
kind: value
tokens: 107
---
Evaluate the incidence value $l(P)$ for $P=[1:−2:0]$, $l=(−4,−3,−3)$.
<|tool|>lean
import Mathlib
theorem t : ![(-4 : ℤ), -3, -3] ⬝ᵥ ![1, -2, 0] = 2 := by
  simp [dotProduct, Fin.sum_univ_three]
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 64.1
lane: incidence_value
seed: 143
source: sampler
tool: lean
kind: value
tokens: 113
---
Find $l(P)=ax+by+cz$ for $P=[−2:−1:−3]$, $l=(−4,−4,−1)$.
<|tool|>lean
import Mathlib
theorem t : ![(-4 : ℤ), -4, -1] ⬝ᵥ ![-2, -1, -3] = 15 := by
  simp [dotProduct, Fin.sum_univ_three]
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```lane
stage: 64.1
lane: point_equivalence
tool: lean
kind: verdict
type: true => label
type: false => label
op: projective_equivalent(n1, n2, n3, n4, n5, n6)
```

```record
stage: 64.1
lane: point_equivalence
seed: 14
source: sampler
tool: lean
kind: verdict
tokens: 116
---
Find truth value of $[6:9:6]~[2:3:2]$.
<|tool|>lean
import Mathlib
theorem t : ∃ k : ℚ, k ≠ 0 ∧ ![(6 : ℚ), 9, 6] = k • ![2, 3, 2] := by
  refine ⟨3, by norm_num, ?_⟩
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```record
stage: 64.1
lane: point_equivalence
seed: 309
source: sampler
tool: lean
kind: verdict
tokens: 214
---
For $P=[−10:−6:−6]$, $Q=[−3:−2:−2]$, compute $P~Q$.
<|tool|>lean
import Mathlib
theorem t : ¬ (∃ k : ℚ, k ≠ 0 ∧ ![(-10 : ℚ), -6, -6] = k • ![-3, -2, -2]) := by
  rintro ⟨k, h2, h3⟩
  have h4 : (-10 : ℚ) = k * (-3) := by simpa using congrFun h3 0
  have h5 : (-6 : ℚ) = k * (-2) := by simpa using congrFun h3 1
  have h6 : (-6 : ℚ) = k * (-2) := by simpa using congrFun h3 2
  linarith
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```lane
stage: 64.1
lane: scale_factor
tool: lean
kind: value
type: rational
hole-type: ℚ
op: projective_scale(n1, n2, n3, n4, n5, n6)
```

```record
stage: 64.1
lane: scale_factor
seed: 5
source: sampler
tool: lean
kind: value
tokens: 110
---
Find $k$ with $P=kQ$ for $P=[−5:−20:20]$, $Q=[1:4:−4]$.
<|tool|>lean
import Mathlib
theorem t : ![(-5 : ℚ), -20, 20] = (-5 : ℚ) • ![1, 4, -4] := by
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>−5<|/A|><|endoftext|>
```

```record
stage: 64.1
lane: scale_factor
seed: 197
source: sampler
tool: lean
kind: value
tokens: 114
---
For $P=[−10:−10:−20]$, $Q=[−2:−2:−4]$, find $k$ in $P=kQ$.
<|tool|>lean
import Mathlib
theorem t : ![(-10 : ℚ), -10, -20] = (5 : ℚ) • ![-2, -2, -4] := by
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```lane
stage: 64.2
lane: line_intersection parallel_intersection
tool: python
kind: value
type: tuple
read: [$0:$1:$2] => ($0, $1, $2)
exclude: search('^Find \\$l×m\\$', q)
op: search('\\$l=\\(', q) => homogeneous_cross(d1, d2)
op: homogeneous_cross(m1, m2)
```

```record
stage: 64.2
lane: line_intersection
seed: 2
source: sampler
tool: python
kind: value
tokens: 173
---
Compute intersection of $(−5,−4,−4)$ and $(0,−3,5)$.
<|tool|>python
import math
import sympy
u, v = ((-5, -4, -4), (0, -3, 5))
c = sympy.Matrix([u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]])
print(tuple(c * sympy.sign(next(x for x in c if x != 0)) / math.gcd(*c)))
<|/tool|>
<|A|>[32:−25:−15]<|/A|><|endoftext|>
```

```record
stage: 64.2
lane: line_intersection
seed: 143
source: sampler
tool: python
kind: value
tokens: 178
---
Intersect lines $l=(−5,−5,−2)$ and $m=(−3,−2,−4)$.
<|tool|>python
import math
import sympy
u, v = ((-5, -5, -2), (-3, -2, -4))
c = sympy.Matrix([u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]])
print(tuple(c * sympy.sign(next(x for x in c if x != 0)) / math.gcd(*c)))
<|/tool|>
<|A|>[16:−14:−5]<|/A|><|endoftext|>
```

```record
stage: 64.2
lane: parallel_intersection
seed: 9
source: sampler
tool: python
kind: value
tokens: 171
---
For parallel lines $(0,−1,−5)$ and $(0,−1,−4)$, find $P$.
<|tool|>python
import math
import sympy
u, v = ((0, -1, -5), (0, -1, -4))
c = sympy.Matrix([u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]])
print(tuple(c * sympy.sign(next(x for x in c if x != 0)) / math.gcd(*c)))
<|/tool|>
<|A|>[1:0:0]<|/A|><|endoftext|>
```

```record
stage: 64.2
lane: parallel_intersection
seed: 261
source: sampler
tool: python
kind: value
tokens: 174
---
For parallel lines $(−5,−3,−8)$ and $(−5,−3,8)$, find $P$.
<|tool|>python
import math
import sympy
u, v = ((-5, -3, -8), (-5, -3, 8))
c = sympy.Matrix([u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]])
print(tuple(c * sympy.sign(next(x for x in c if x != 0)) / math.gcd(*c)))
<|/tool|>
<|A|>[3:−5:0]<|/A|><|endoftext|>
```

```lane
stage: 64.2
lane: line_through_points
tool: python
kind: value
type: tuple
exclude: search('^Compute \\$P×Q\\$', q)
op: homogeneous_cross_points(n1, n2, n3, n4, n5, n6)
```

```record
stage: 64.2
lane: line_through_points
seed: 1
source: sampler
tool: python
kind: value
tokens: 115
---
Give line $l$ through $[−3:0:−3]$ and $[3:3:3]$.
<|tool|>python
import math
import sympy
c = sympy.Matrix((-3, 0, -3)).cross(sympy.Matrix((3, 3, 3)))
print(tuple(c * sympy.sign(next(x for x in c if x != 0)) / math.gcd(*c)))
<|/tool|>
<|A|>(1,0,−1)<|/A|><|endoftext|>
```

```record
stage: 64.2
lane: line_through_points
seed: 31
source: sampler
tool: python
kind: value
tokens: 178
---
Give line $l$ through $[−3:2:−2]$ and $[−4:−2:−3]$.
<|tool|>python
import math
import sympy
u, v = ((-3, 2, -2), (-4, -2, -3))
c = sympy.Matrix([u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]])
print(tuple(c * sympy.sign(next(x for x in c if x != 0)) / math.gcd(*c)))
<|/tool|>
<|A|>(10,1,−14)<|/A|><|endoftext|>
```

```lane
stage: 64.3
lane: finite_cross_ratio
tool: python
kind: value
type: rational
op: cross_ratio(n1, n2, n3, n4)
```

```record
stage: 64.3
lane: finite_cross_ratio
seed: 2
source: sampler
tool: python
kind: value
tokens: 76
---
Find the cross-ratio $CR(A,B;C,D)$ for $5,6,4,−2$.
<|tool|>python
from fractions import Fraction
print(Fraction((5 - 4) * (6 + 2), (5 + 2) * (6 - 4)))
<|/tool|>
<|A|>4/7<|/A|><|endoftext|>
```

```record
stage: 64.3
lane: finite_cross_ratio
seed: 183
source: sampler
tool: python
kind: value
tokens: 81
---
Find the cross-ratio $CR(A,B;C,D)$ for $−5,5,−6,−1$.
<|tool|>python
import sympy
print(sympy.Rational((-5 + 6) * (5 + 1), (-5 + 1) * (5 + 6)))
<|/tool|>
<|A|>−3/22<|/A|><|endoftext|>
```

```lane
stage: 64.4
lane: angle_gate
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^Check the right angle', q) => image_dot(n5, n6, n7, n8, n1, n2, n3, n4)
op: image_dot(n1, n2, n3, n4, n5, n6, n7, n8)
```

```record
stage: 64.4
lane: angle_gate
seed: 6
source: sampler
tool: lean
kind: value
tokens: 159
---
Check the right angle between $u=(1,1)$ and $v=(−1,1)$ under $A=(0,−4;−4,−2)$: give $T(u)·T(v)$.
<|tool|>lean
import Mathlib
theorem t : Matrix.mulVec !![(0 : ℤ), -4; -4, -2] ![1, 1] ⬝ᵥ Matrix.mulVec !![(0 : ℤ), -4; -4, -2] ![-1, 1] = 4 := by
  simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 64.4
lane: angle_gate
seed: 145
source: sampler
tool: lean
kind: value
tokens: 163
---
Check the right angle between $u=(3,1)$ and $v=(−1,3)$ under $A=(−4,3;−4,1)$: give $T(u)·T(v)$.
<|tool|>lean
import Mathlib
theorem t : Matrix.mulVec !![(-4 : ℤ), 3; -4, 1] ![3, 1] ⬝ᵥ Matrix.mulVec !![(-4 : ℤ), 3; -4, 1] ![-1, 3] = -194 := by
  simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>−194<|/A|><|endoftext|>
```

```lane
stage: 64.4
lane: area_scale
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^\\$area=', q) => image_area(n2, n3, n4, n5, n1)
op: image_area(n1, n2, n3, n4, n5)
```

```record
stage: 64.4
lane: area_scale
seed: 5
source: sampler
tool: lean
kind: value
tokens: 167
---
Matrix $A=(5,−1;6,5)$ maps a region of area $35$. Find the image area.
<|tool|>lean
import Mathlib
theorem t : ∀ s : Set (Fin 2 → ℝ), MeasureTheory.volume s = 35 → (MeasureTheory.volume (Matrix.toLin' !![(5 : ℝ), -1; 6, 5] '' s)).toReal = 1085 := by
  intro s h1
  rw [MeasureTheory.Measure.addHaar_image_linearMap, h1, LinearMap.det_toLin', Matrix.det_fin_two_of]
  norm_num
<|/tool|>
<|A|>1085<|/A|><|endoftext|>
```

```record
stage: 64.4
lane: area_scale
seed: 98
source: sampler
tool: lean
kind: value
tokens: 169
---
$area=32$ and the transform matrix is $(−6,−1;0,−6)$. Compute $area'$.
<|tool|>lean
import Mathlib
theorem t : ∀ s : Set (Fin 2 → ℝ), MeasureTheory.volume s = 32 → (MeasureTheory.volume (Matrix.toLin' !![(-6 : ℝ), -1; 0, -6] '' s)).toReal = 1152 := by
  intro s h1
  rw [MeasureTheory.Measure.addHaar_image_linearMap, h1, LinearMap.det_toLin', Matrix.det_fin_two_of]
  norm_num
<|/tool|>
<|A|>1152<|/A|><|endoftext|>
```

```lane
stage: 64.4
lane: invertible_gate
tool: lean
kind: verdict
type: true => label
type: false => label
op: invertible_matrix_verdict(n1, n2, n3, n4)
```

```record
stage: 64.4
lane: invertible_gate
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 117
---
Is $A=(−5,−4;−4,0)$ invertible as an affine linear part?
<|tool|>lean
import Mathlib
theorem t : IsUnit (!![-5, -4; -4, 0] : Matrix (Fin 2) (Fin 2) ℝ) := by
  rw [Matrix.isUnit_iff_isUnit_det, Matrix.det_fin_two_of, isUnit_iff_ne_zero]
  norm_num
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```record
stage: 64.4
lane: invertible_gate
seed: 15
source: sampler
tool: lean
kind: verdict
tokens: 122
---
Is $A=(−5,−3;−15,−9)$ invertible as an affine linear part?
<|tool|>lean
import Mathlib
theorem t : ¬ IsUnit (!![-5, -3; -15, -9] : Matrix (Fin 2) (Fin 2) ℝ) := by
  rw [Matrix.isUnit_iff_isUnit_det, Matrix.det_fin_two_of, isUnit_iff_ne_zero]
  norm_num
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```lane
stage: 64.4
lane: line_ratio
tool: python
kind: value
type: tuple
declare: functions=T pairs=tuple
op: search('^Compute', q) => affine_line_image(m5, d1, d2, d3)
op: search('^Map', q) => affine_line_image(m2, d2, d3, d1)
op: affine_line_image(m1, d2, d3, d1)
```

```record
stage: 64.4
lane: line_ratio
seed: 1
source: sampler
tool: python
kind: value
tokens: 210
---
Compute $T(P)$ for $A=(1,3)$, $B=(5,11)$, $P=(2,5)$ under $T(x,y)=(−x+2y,3x−2y)$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
F = sympy.Matrix((-x + 2 * y, 3 * x - 2 * y))
A, B = (sympy.Matrix((1, 3)), sympy.Matrix((5, 11)))
FA = F.subs({x: A[0], y: A[1]})
print(tuple(FA + (sympy.Matrix((2, 5)) - A)[0] / (B - A)[0] * (F.subs({x: B[0], y: B[1]}) - FA)))
<|/tool|>
<|A|>(8,−4)<|/A|><|endoftext|>
```

```record
stage: 64.4
lane: line_ratio
seed: 296
source: sampler
tool: python
kind: value
tokens: 212
---
Under $T(x,y)=(−2x+3y,−3x+3y)$, find the image of $P=(1,5)$ on $A=(−1,1)$, $B=(2,7)$.
<|tool|>python
import sympy
x, y = sympy.symbols('x y')
F = sympy.Matrix((-2 * x + 3 * y, -3 * x + 3 * y))
A, B = (sympy.Matrix((-1, 1)), sympy.Matrix((2, 7)))
FA = F.subs({x: A[0], y: A[1]})
print(tuple(FA + (sympy.Matrix((1, 5)) - A)[0] / (B - A)[0] * (F.subs({x: B[0], y: B[1]}) - FA)))
<|/tool|>
<|A|>(13,12)<|/A|><|endoftext|>
```

```lane
stage: 64.5
lane: circle_image_line
tool: lean
kind: value
type: rational
read: x=$0 => $0
hole-type: ℝ
wording: 0
op: search('circle of radius', q) => synth_inversion_circle_line_distance(n1, n3)
op: synth_inversion_circle_line_distance(n1, n2)
```

```record
stage: 64.5
lane: circle_image_line
seed: 5
source: sampler
tool: lean
kind: value
tokens: 522
---
Under inversion with $R=13$, find the image of the circle through $O$ whose center is $(6,0)$.
<|tool|>lean
import Mathlib
theorem t (O Y : EuclideanSpace ℝ (Fin 2)) (h1 : dist Y O = 6) : EuclideanGeometry.inversion O 13 '' Metric.sphere Y (dist Y O) = insert O (AffineSubspace.perpBisector O (EuclideanGeometry.inversion O 13 Y) : Set (EuclideanSpace ℝ (Fin 2))) ∧ Metric.infDist O (AffineSubspace.perpBisector O (EuclideanGeometry.inversion O 13 Y) : Set (EuclideanSpace ℝ (Fin 2))) = 169 / 12 := by
  have h2 : Y ≠ O := by
    rintro rfl
    rw [dist_self] at h1
    norm_num at h1
  have h3 : ∀ O Y : EuclideanSpace ℝ (Fin 2), Metric.infDist O (AffineSubspace.perpBisector O Y : Set (EuclideanSpace ℝ (Fin 2))) = dist O Y / 2 := by
    intro O Y
    apply le_antisymm
    · refine (Metric.infDist_le_dist_of_mem (AffineSubspace.midpoint_mem_perpBisector O Y)).trans (le_of_eq ?_)
      rw [dist_left_midpoint]
      norm_num
      ring
    · rw [Metric.le_infDist ⟨_, AffineSubspace.midpoint_mem_perpBisector O Y⟩]
      intro p k1
      have k2 := AffineSubspace.mem_perpBisector_iff_dist_eq.1 k1
      linarith [dist_triangle O p Y, dist_comm p O]
  refine ⟨EuclideanGeometry.image_inversion_sphere_dist_center (by norm_num) h2, ?_⟩
  rw [h3, EuclideanGeometry.dist_center_inversion, dist_comm, h1]
  norm_num
<|/tool|>
<|A|>x=169/12<|/A|><|endoftext|>
```

```record
stage: 64.5
lane: circle_image_line
seed: 126
source: sampler
tool: lean
kind: value
tokens: 529
---
For $R=11$, find the image of the circle of radius $10$ centered at $(10,0)$, which passes through $O$.
<|tool|>lean
import Mathlib
theorem t (O Y : EuclideanSpace ℝ (Fin 2)) (h1 : dist Y O = 10) : EuclideanGeometry.inversion O 11 '' Metric.sphere Y (dist Y O) = insert O (AffineSubspace.perpBisector O (EuclideanGeometry.inversion O 11 Y) : Set (EuclideanSpace ℝ (Fin 2))) ∧ Metric.infDist O (AffineSubspace.perpBisector O (EuclideanGeometry.inversion O 11 Y) : Set (EuclideanSpace ℝ (Fin 2))) = 121 / 20 := by
  have h2 : Y ≠ O := by
    rintro rfl
    rw [dist_self] at h1
    norm_num at h1
  have h3 : ∀ O Y : EuclideanSpace ℝ (Fin 2), Metric.infDist O (AffineSubspace.perpBisector O Y : Set (EuclideanSpace ℝ (Fin 2))) = dist O Y / 2 := by
    intro O Y
    apply le_antisymm
    · refine (Metric.infDist_le_dist_of_mem (AffineSubspace.midpoint_mem_perpBisector O Y)).trans (le_of_eq ?_)
      rw [dist_left_midpoint]
      norm_num
      ring
    · rw [Metric.le_infDist ⟨_, AffineSubspace.midpoint_mem_perpBisector O Y⟩]
      intro p k1
      have k2 := AffineSubspace.mem_perpBisector_iff_dist_eq.1 k1
      linarith [dist_triangle O p Y, dist_comm p O]
  refine ⟨EuclideanGeometry.image_inversion_sphere_dist_center (by norm_num) h2, ?_⟩
  rw [h3, EuclideanGeometry.dist_center_inversion, dist_comm, h1]
  norm_num
<|/tool|>
<|A|>x=121/20<|/A|><|endoftext|>
```

```lane
stage: 64.5
lane: point_inversion
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: inversion_image_distance(n1, n2)
```

```record
stage: 64.5
lane: point_inversion
seed: 1
source: sampler
tool: lean
kind: value
tokens: 110
---
$R=15$, $OP=5$. Find $OP'$ under inversion.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O P = 5) : dist O (EuclideanGeometry.inversion O 15 P) = 45 := by
  rw [EuclideanGeometry.dist_center_inversion, h1]
  norm_num
<|/tool|>
<|A|>45<|/A|><|endoftext|>
```

```record
stage: 64.5
lane: point_inversion
seed: 21
source: sampler
tool: lean
kind: value
tokens: 131
---
Use $OP·OP'=R²$ with $R=13$ and $OP=27$ to get $OP'$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O P = 27) : dist O (EuclideanGeometry.inversion O 13 P) = 169 / 27 := by
  rw [EuclideanGeometry.dist_center_inversion, h1]
  norm_num
<|/tool|>
<|A|>169/27<|/A|><|endoftext|>
```

```lane
stage: 64.5
lane: radius_from_distances
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: inversion_radius(n1, n2)
```

```record
stage: 64.5
lane: radius_from_distances
seed: 11
source: sampler
tool: lean
kind: value
tokens: 189
---
$OP=50$ and $OP'=2$ are inverse in a circle about $O$. Find $R$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (R : ℝ) (h1 : 0 < R) (h2 : dist O P = 50) (h3 : dist O (EuclideanGeometry.inversion O R P) = 2) : R = 10 := by
  rw [EuclideanGeometry.dist_center_inversion, h2] at h3
  have h4 : R ^ 2 = 10 ^ 2 := by linarith
  exact (pow_left_inj₀ h1.le (by norm_num) two_ne_zero).1 h4
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 64.5
lane: radius_from_distances
seed: 92
source: sampler
tool: lean
kind: value
tokens: 194
---
Use $OP·OP'=R²$ with $OP=121$ and $OP'=1$ to get $R$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (R : ℝ) (h1 : 0 < R) (h2 : dist O P = 121) (h3 : dist O (EuclideanGeometry.inversion O R P) = 1) : R = 11 := by
  rw [EuclideanGeometry.dist_center_inversion, h2] at h3
  have h4 : R ^ 2 = 11 ^ 2 := by linarith
  exact (pow_left_inj₀ h1.le (by norm_num) two_ne_zero).1 h4
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```lane
stage: 64.6
lane: evaluate_finite
tool: lean
kind: value
type: rational
hole-type: ℚ
op: search('^Find \\$w\\$ when', q) => eval_at_rational(m2, m3)
op: eval_at_rational(m1, m2)
```

```record
stage: 64.6
lane: evaluate_finite
seed: 1
source: sampler
tool: lean
kind: value
tokens: 86
---
Evaluate $w=(−4z−1)/(−4z+2)$ for $z=6$.
<|tool|>lean
import Mathlib
theorem t : ((-4 : ℚ) * 6 - 1) / (-4 * 6 + 2) = 25 / 22 := by
  norm_num
<|/tool|>
<|A|>25/22<|/A|><|endoftext|>
```

```record
stage: 64.6
lane: evaluate_finite
seed: 203
source: sampler
tool: lean
kind: value
tokens: 88
---
Find $w$ when $w=(2z+4)/(−2z−5)$ and $z=6$.
<|tool|>lean
import Mathlib
theorem t : ((2 : ℚ) * 6 + 4) / (-2 * 6 - 5) = -16 / 17 := by
  norm_num
<|/tool|>
<|A|>−16/17<|/A|><|endoftext|>
```

```lane
stage: 64.6
lane: infinity_image
tool: python
kind: value
type: expr
exclude: search('\\$a=', q)
degenerate: search('/−?\\d+\\$|w=[^/$]*\\$|for \\$[^/$]*\\$\\.$', q)
op: search('^For \\$w=', q) => mobius_at_infinity(m1)
op: mobius_at_infinity(m2)
```

```record
stage: 64.6
lane: infinity_image
seed: 2
source: sampler
tool: python
kind: value
tokens: 104
---
For $w=(−6z−5)/(−5z−1)$, find the image of $z=∞$.
<|tool|>python
import sympy
z = sympy.symbols('z')
w = sympy.together((-6 * z - 5) / (-5 * z - 1))
print(sympy.numer(w).coeff(z) / sympy.denom(w).coeff(z))
<|/tool|>
<|A|>6/5<|/A|><|endoftext|>
```


```lane
stage: 64.6
lane: matrix_composition
tool: python
kind: value
type: expr
declare: functions=f,g
op: search('^Compose', q) => mobius_compose(m1, m2)
op: mobius_compose(m2, m3)
```

```record
stage: 64.6
lane: matrix_composition
seed: 5
source: sampler
tool: python
kind: value
tokens: 273
---
Compose $f(z)=(2z−1)/(3z+2)$ and $g(z)=(3z+2)/(2z+1)$ by matrix: give $f(g(z))$.
<|tool|>python
import sympy
z = sympy.symbols('z')
a, b = sympy.fraction(sympy.together((2 * z - 1) / (3 * z + 2)))
c, d = sympy.fraction(sympy.together((3 * z + 2) / (2 * z + 1)))
M = sympy.Matrix([[a.coeff(z, 1), a.coeff(z, 0)], [b.coeff(z, 1), b.coeff(z, 0)]]) * sympy.Matrix([[c.coeff(z, 1), c.coeff(z, 0)], [d.coeff(z, 1), d.coeff(z, 0)]])
print((M[0, 0] * z + M[0, 1]) / (M[1, 0] * z + M[1, 1]))
<|/tool|>
<|A|>(4z+3)/(13z+8)<|/A|><|endoftext|>
```

```record
stage: 64.6
lane: matrix_composition
seed: 325
source: sampler
tool: python
kind: value
tokens: 278
---
Compose $f(z)=(−2z+1)/(−3z+2)$ and $g(z)=(2z−3)/(−2z−1)$ by matrix: give $f(g(z))$.
<|tool|>python
import sympy
z = sympy.symbols('z')
a, b = sympy.fraction(sympy.together((-2 * z + 1) / (-3 * z + 2)))
c, d = sympy.fraction(sympy.together((2 * z - 3) / (-2 * z - 1)))
M = sympy.Matrix([[a.coeff(z, 1), a.coeff(z, 0)], [b.coeff(z, 1), b.coeff(z, 0)]]) * sympy.Matrix([[c.coeff(z, 1), c.coeff(z, 0)], [d.coeff(z, 1), d.coeff(z, 0)]])
print((M[0, 0] * z + M[0, 1]) / (M[1, 0] * z + M[1, 1]))
<|/tool|>
<|A|>(−6z+5)/(−10z+7)<|/A|><|endoftext|>
```

```lane
stage: 64.6
lane: pole_point
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search('^Solve \\$den=0\\$', q) => mobius_pole(m2)
op: mobius_pole(m1)
```

```record
stage: 64.6
lane: pole_point
seed: 7
source: sampler
tool: lean
kind: value
tokens: 134
---
Find the pole of $w=(−4z)/(4z−6)$.
<|tool|>lean
import Mathlib
theorem t : {z : ℝ | 4 * z - 6 = 0 ∧ -4 * z ≠ 0} = {3 / 2} := by
  ext z
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h1, h2⟩
    linarith
  · rintro rfl
    norm_num
<|/tool|>
<|A|>3/2<|/A|><|endoftext|>
```

```record
stage: 64.6
lane: pole_point
seed: 204
source: sampler
tool: lean
kind: value
tokens: 151
---
For $w=(−5z+3)/(−3z−4)$, find the $z$ with $w=∞$.
<|tool|>lean
import Mathlib
theorem t : {z : ℝ | -3 * z - 4 = 0 ∧ -5 * z + 3 ≠ 0} = {-4 / 3} := by
  ext z
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h1, h2⟩
    linarith
  · rintro rfl
    norm_num
<|/tool|>
<|A|>−4/3<|/A|><|endoftext|>
```


## 6. Contract check

Each op computes its value or verdict from the question's numbers and refuses a
guess that names another (`value_disagrees`, `verdict_disagrees`); the Lean
tests run that refusal on every pinned record. A `search(...)` predicate names
the frame whose numbers come in another order (64.4 `^Check the right angle`,
64.5 `circle of radius`). The proof shape of each Lean op is a function of the
op alone, except `projective_equivalent`, whose two outcomes the question's
numbers decide. A Python program's shape is fixed by its op; where an op has two
emitters the draw key picks one.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Constant-answer lanes: 64.1 `zero_point_reject` (`false`, 44/44, one instance [0:0:0]), 64.2 `coincident_reject` (`undefined`, 41/41), 64.3 `duplicate_undefined` (`undefined`, 97/97), 64.5 `center_undefined` (`undefined`, 37/37), 64.6 `pole_infinity` (`∞`, 39/39). Each `undefined` is a number in Lean, because division is total (`ignored/spec03/w-g63/lean/ev/none_rows.lean` e1-e5 check). Each lane folds into the value lane of its stage, as a draw the value lane's op refuses, or leaves the curriculum. | census seeds 1-400 | blocks |
| B-2 | Lanes whose answer is read off the question's surface or that no reader takes: 64.1 `line_incidence` (the answer is `l(P) = 0`, 51/51), `infinity_point` (the answer is `third coordinate = 0`, 54/54); 64.3 `projective_invariant` (`true` exactly when f has no square, power or quotient, 94/94; `true` 81%), `infinity_harmonic` (all 100 questions write ∞ as a point, which no `$…$` reading takes); 64.5 `classify_image` (42/66 write the circle as a labelled equation `c: (x−…)²+…` that no reading takes, and the 24 line questions answer by c = 0). The sibling states a computation the answer depends on. | census seeds 1-400 | blocks |
| B-3 | 64.1 `incidence_value` and `line_incidence` share the frame `Compute $l(P)$ …`, which answers a number in one lane and `true`/`false` in the other (30/96 of incidence_value's draws). `exclude:` drops it from incidence_value. The frame should name what it asks. | census seeds 1-400 | does not block |
| B-4 | 64.2 frames `Find $l×m$ …` and `Compute $P×Q$ …` ask the cross product, but their answer is the product on 1/25 (`parallel_intersection`), 12/37 (`line_intersection`) and 6/38 (`line_through_points`) of their draws: the DSL answers the normalized point or line. `exclude:` drops them. | census seeds 1-400 | does not block |
| B-5 | 64.5 instance drops by `degenerate:`: `point_inversion` at OP = R answers the given OP (5/148); `radius_from_distances` at OP = OP′ answers the given distance (19/80). | census seeds 1-400 | does not block |
| B-6 | 64.6 `infinity_image`: the frame `… for $a=…$, $c=…$` states two coefficients and not the map (11/69, `exclude:`); a map with a constant denominator or no denominator (c = 0) sends ∞ to ∞ (3/69, `degenerate:`). | census seeds 1-400 | does not block |
| B-7 | Two-label verdict lanes with a modal share of 50% or more: 64.1 `point_equivalence` (`true` 72%), 64.4 `invertible_gate` (`true` 52%). The sibling balances the labels. | census seeds 1-400 | does not block |
| B-8 | 64.1 `scale_factor`: Q has a coordinate 1 on 24/94 admitted draws, so k is P's coordinate there (the division by 1 is the whole computation). The sibling draws Q without a unit coordinate. | W-G63 AFTER admission | does not block |

## 9. Conventions

- A homogeneous point is a vector of `Fin 3 → ℚ` (`![x, y, z]`); the first entry carries the type (STYLE §5.2).
- A 2×2 matrix is `!![a, b; c, d]` over ℝ for a measure statement and over ℤ for a dot product.
- The answer of `circle_image_line` is `x=R²/(2c)`; the statement holds the line's distance from O, read by `read: x=$0 => $0`. The centre's 0 is `wording: 0`: the band-21 statement places the centre at distance c from O, for every direction.

## 10. Open questions for the maintainer

- 64.6 `infinity_image` is Python because no Lean proof of the cocompact limit closed in two attempts. A longer proof (the eventual nonvanishing of cz + d) would make it Lean under §6.1.
- 64.1 `point_equivalence` is 72% `true`. It is kept as a record; a ruling could make it `beside` until a sibling balances the labels.

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G63).
- Review-only rules of STYLE §10: the faithfulness column of §2 is a reading, not a check.
