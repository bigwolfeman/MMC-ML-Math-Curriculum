# Trace family: geometry.curved_geometry_bridge and geometry.transform_selection_bridge (band 64.7-64.13: spherical and hyperbolic geometry, the sphere and the cone, map selection)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-11-06, W-G63); the `lint_records.py` result is in the W-G63 gate file.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G63 (Spec 03 stage building, T-703). Date: 2026-11-06. Measured at `d8278a3` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean ops
are in `ops/lean_curved.py` (`unit_disk_verdict`, `half_plane_distance`,
`cone_section_area`, `cone_volume`, `similarity_ratio`, `length_family`,
`abs_det`, `area_scale_factor`, `map_value`); the Python ops are in `ops/curved.py`.

**Result.** 39 lanes. 31 `record` (8 Lean, 23 Python), 8 `none`.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 64.7 | spherical geometry | `SphericalRadianGeometryGenerator` | arc length on a sphere, the excess E = α + β + γ − π, Girard's area R²E |
| 64.8 | the Poincaré disk and the upper half-plane | `HyperbolicDiskHalfPlaneGenerator` | distances in D and in H, the defect, the area δ/\|K\|, geodesics as orthogonal circles |
| 64.9 | the Klein disk and the hyperboloid | `LorentzKleinModelGenerator` | membership, chords, the Lorentz form B, the light cone |
| 64.10 | model conversions | `HyperbolicModelConversionGenerator` | D → L, L → D, D → K, and a round trip |
| 64.11 | the sphere and the cone | `SphereConeCalculusGeometryGenerator` | surface area and volume, a section of the cone, its lateral area |
| 64.12 | map selection | `TransformSelectionBridgeGenerator` | the right map family for a question: similarity, affine, projective, Möbius |
| 64.13 | assembly | `CurvedGeometryAssemblyGenerator` | the volume of a cone by sections, a disk distance by the hyperboloid, a spherical area |

```coverage
module: geometry/curved_geometry_bridge.py
stages: 64.7 64.8 64.9 64.10 64.11 64.13
stage | lane | tool | status | note
64.7 | arc_length_radian | python | record | Python: Mathlib defines no arc length, so a Lean statement is the formula s = Rθ, an arithmetic shadow (§2; STYLE A.2 C-14); 111 admitted, 47 answers, 74 instances, modal 5%
64.7 | area_from_excess | python | record | 103 admitted, 56 answers, 73 instances, modal 4%
64.7 | excess_from_degrees | python | record | 117 admitted, 19 answers, 116 instances, modal 11%
64.7 | antipodal_not_unique | python | none | a read: the answer is `Q ≠ −P` on 69/69 draws, `false` 50% (§8 B-2)
64.8 | area_from_defect | python | record | 47 admitted, 28 answers, 40 instances, modal 9%
64.8 | disk_boundary_reject | lean | record | `Metric.ball 0 1` of `EuclideanSpace ℝ (Fin 2)`; 53 admitted, 2 answers, 51 instances, modal 57% (`true`, §8 B-8)
64.8 | disk_diameter_distance | python | record | 47 admitted, 11 answers, 21 instances, modal 15% (§8 B-7)
64.8 | disk_radial_distance | python | record | 56 admitted, 11 answers, 25 instances, modal 14%
64.8 | hyperbolic_defect | python | record | 47 admitted, 5 answers, 35 instances, modal 34%
64.8 | orthogonal_circle_geodesic | python | record | 53 admitted, 2 answers, 39 instances, modal 51% (`true`, §8 B-8)
64.8 | upper_half_plane_distance | lean | record | Mathlib's metric on `UpperHalfPlane` (`UpperHalfPlane.dist_of_re_eq`), stated as exp d = b/a so the hole is unique; `exclude:` drops a bare `i`, whose 1 is not written (5/42, §8 B-5); 37 admitted, 11 answers, 35 instances, modal 16%
64.8 | upper_half_plane_boundary | python | none | a read: the answer is the sign of the written imaginary part on 55/55 draws, `false` 54% (§8 B-2)
64.9 | hyperboloid_distance | python | record | 118 admitted, 11 answers, 22 instances, modal 14% (§8 B-7)
64.9 | hyperboloid_membership | python | record | 50 admitted, 2 answers, 35 instances, modal 64% (`true`, §8 B-8); one block with klein_boundary (one template group)
64.9 | klein_boundary | python | record | 32 admitted, 2 answers, 26 instances, modal 59% (`true`, §8 B-8); one block with hyperboloid_membership; `degenerate:` drops a bare point span whose comma is followed by 3 digits, which reads as a thousands group (1/33, §8 B-10)
64.9 | klein_center_distance | python | record | 110 admitted, 11 answers, 97 instances, modal 15%
64.9 | klein_chord | python | record | `exclude:` drops `Is chord $PQ$ …`, which does not state P (16/47, §8 B-4); 31 admitted, 2 answers, 20 instances, modal 65% (`false`, §8 B-8)
64.9 | light_cone | python | record | 42 admitted, 2 answers, 19 instances, modal 50% (`true`, §8 B-8)
64.10 | hyperboloid_to_poincare | python | record | 89 admitted, 68 answers, 76 instances, modal 4%; one block with the other two conversions (one template group)
64.10 | poincare_to_hyperboloid | python | record | 102 admitted, 78 answers, 86 instances, modal 3%; one block with the other two conversions
64.10 | poincare_to_klein | python | record | 97 admitted, 73 answers, 82 instances, modal 4%; one block with the other two conversions
64.10 | round_trip_check | python | record | the question asks d after the map D→K, so the program maps p to the Klein point q = 2p/(1 + p·p) and prints its Klein distance; the op's reference is the Poincaré distance of p, the other side of the round trip; 82 admitted, 11 answers, 32 instances, modal 12%
64.10 | boundary_conversion_reject | python | none | constant answer `undefined` on 30/30 draws (a point on the unit circle) (§8 B-1)
64.11 | cone_lateral_area | python | record | `degenerate:` drops r = 0, area 0 (27/65, §8 B-6); 38 admitted, 10 answers, 10 instances, modal 21% (§8 B-7)
64.11 | cone_section_area | lean | record | `MeasureTheory.volume` of the disk x² + y² ≤ h² (`EuclideanSpace.volume_closedBall_fin_two`); `exclude:` drops `Find section area at …`, which does not state the cone (32/83, §8 B-4); `degenerate:` drops z = 0 (§8 B-6); 47 admitted, 14 answers, 14 instances, modal 13% (§8 B-7)
64.11 | sphere_area_volume | python | record | `degenerate:` drops R = 0 (4/71, §8 B-6); 67 admitted, 11 answers, 21 instances, modal 15% (§8 B-7)
64.11 | sphere_parameter_point | python | none | hidden choice: the question never says which angle is the polar one; the physics convention (θ from the z axis, φ around it) gives another point on 54/75 draws, so the target is not a function of the question (§8 B-9)
64.11 | degenerate_cone | python | none | constant answer 0 on 21/21 draws (h = 0 or r = 0) (§8 B-1)
64.11 | sphere_tangent_plane | python | none | copy: the answer's coefficients are P's coordinates on 85/85 draws and its right side is the stated R² (§8 B-2)
64.13 | cone_section_volume | lean | record | `MeasureTheory.volume` of the solid cone in ℝ × ℝ² by slices; `exclude:` drops `Use section at height …`, which does not state the cone (32/97, §8 B-4); `degenerate:` drops z = 0 (§8 B-6); 56 admitted, 9 answers, 18 instances, modal 18% (§8 B-7); over 512: Mathlib has no volume formula for a cone, so the proof slices the solid by z (`Measure.prod_apply`), which is the stage's own method; each slice step (set equality, the indicator, the integral) is one fact Mathlib does not give in one lemma
64.13 | poincare_to_distance | python | record | 109 admitted, 7 answers, 21 instances, modal 19% (§8 B-7)
64.13 | sphere_excess_area | python | record | 100 admitted, 59 answers, 98 instances, modal 4%
64.13 | projective_parallel_verdict | python | none | wrong under the band's convention: the 48 point answers solve ax + by = c (48/48), not l·[x:y:1] = 0 of 64.2 (0/48), and the question does not state which (§8 B-3)
```

```coverage
module: geometry/transform_selection_bridge.py
stages: 64.12
stage | lane | tool | status | note
64.12 | area_scale_affine | lean | record | 47 admitted, 23 answers, 47 instances, modal 9%
64.12 | cross_ratio_pgl | python | record | Python: Mathlib defines no cross ratio, so a Lean statement is the formula ((a − c)(b − d))/((a − d)(b − c)), an arithmetic shadow (§2; STYLE A.2 C-14); 79 admitted, 72 answers, 79 instances, modal 3%
64.12 | general_circle_mobius | lean | record | 72 admitted, 57 answers, 72 instances, modal 4%; `degenerate:` drops z = 0 at a map whose denominator is cz, the pole, answer `∞` (1/73, §8 B-11)
64.12 | angle_similarity | lean | record | ‖A x‖ = k‖x‖ for every x (`Matrix.toEuclideanLin`, the norm of `EuclideanSpace ℝ (Fin 2)`); 66 admitted, 15 answers, 33 instances, modal 12%
64.12 | distance_euclidean | lean | record | three verdicts on ‖A x‖: = ‖x‖, = k‖x‖ with k ≠ 1, no k; 65 admitted, 3 answers, 46 instances, modal 38%
64.12 | parallel_affine | python | none | a read: the answer is `the last row starts 0, 0` on 70/70 draws, `projective` 51% (§8 B-2)
```

## 2. Tool

Band 64 is past band 30: STYLE §6.1 makes a lane Lean when its template states
the question's property and the kernel accepts it, else Python, and Appendix A.2
(C-14) fails an arithmetic shadow there. Most of this band studies objects
Mathlib does not define. `Complex.UnitDisc` has no `Dist` instance
(`ignored/spec03/w-g63/lean/p8/disc.lean`: "failed to synthesize instance of
type class Dist Complex.UnitDisc"), and Mathlib has no Klein disk, no hyperboloid
model, no Lorentz form, no spherical excess, no cone lateral area and no sphere
surface area. A Lean statement of those lanes is the formula: they are Python.
Mathlib does state the upper half-plane metric, the unit ball, Lebesgue measure
and the operator norm of a matrix, and those lanes are Lean.

| lane | tool | statement or program | why |
|---|---|---|---|
| arc_length_radian | python | `print(9 * (5 * sympy.pi / 27))` | no arc length in Mathlib |
| excess_from_degrees, area_from_excess | python | `sympy.rad(…)` sum minus π; R²E | no spherical excess |
| disk_radial_distance, disk_diameter_distance | python | `sympy.log((1 + r)/(1 - r))` | no metric on `Complex.UnitDisc` |
| hyperbolic_defect, area_from_defect | python | π − (α + β + γ); δ/\|K\| | no hyperbolic triangle |
| orthogonal_circle_geodesic | python | `c.dot(c) == rho**2 + 1` | no geodesics of D |
| disk_boundary_reject | lean | `!₂[(1 : ℝ) / 2, 2 / 3] ∈ Metric.ball 0 1` | the open unit disk is `Metric.ball 0 1` |
| upper_half_plane_distance | lean | `Real.exp (dist (UpperHalfPlane.mk (42 * Complex.I) _) (UpperHalfPlane.mk (6 * Complex.I) _)) = 7` | Mathlib's metric on `UpperHalfPlane`; exp makes the hole unique, because `Real.log` is not injective (`Real.log (-7) = Real.log 7`) |
| klein_*, hyperboloid_*, light_cone | python | `P.dot(P) < 1`; `2*U[0]*V[0] - U.dot(V)` | no Klein disk, no Lorentz form |
| poincare_to_hyperboloid, hyperboloid_to_poincare, poincare_to_klein | python | the coordinate maps | no models to map between |
| round_trip_check | python | `s = (2*p/(1 + p.dot(p))).norm()`, then `sympy.log(sympy.sqrt((1 + s)/(1 - s)))` | the question asks d after D→K: the program makes the map and takes the Klein distance |
| sphere_area_volume, cone_lateral_area | python | `4*sympy.pi*R**2`; `pi*r*sqrt(r**2 + h**2)` | no surface area |
| cone_section_area | lean | `MeasureTheory.volume {p : EuclideanSpace ℝ (Fin 2) \| p 0 ^ 2 + p 1 ^ 2 ≤ 5 ^ 2} = ENNReal.ofReal (25 * π)` | the section is the closed disk, and its area is its Lebesgue measure (`EuclideanSpace.volume_closedBall_fin_two`) |
| cone_section_volume | lean | `MeasureTheory.volume {p : ℝ × EuclideanSpace ℝ (Fin 2) \| p.2 0 ^ 2 + p.2 1 ^ 2 ≤ p.1 ^ 2 ∧ 0 ≤ p.1 ∧ p.1 ≤ 9} = ENNReal.ofReal (243 * π)` | the solid cone's Lebesgue measure, by slices (`Measure.prod_apply`, `integral_pow`): the stage's own method |
| angle_similarity | lean | `∀ x : EuclideanSpace ℝ (Fin 2), ‖Matrix.toEuclideanLin !![(30 : ℝ), -16; 16, 30] x‖ = 34 * ‖x‖` | the ratio a similarity scales every length by |
| distance_euclidean | lean | `∀ x, ‖A x‖ = ‖x‖`; `∃ k ≠ 1, ∀ x, ‖A x‖ = k * ‖x‖`; `¬ ∃ k, ∀ x, ‖A x‖ = k * ‖x‖` | the three families are three statements about lengths |
| area_scale_affine | lean | `\|Matrix.det A\| = c`, or: every set s has `volume (A '' s) = c · volume s` | `Matrix.det`; `MeasureTheory.Measure.addHaar_image_linearMap` |
| general_circle_mobius | lean | the map's body at z, `norm_num` over ℚ | the value of a map the question defines |
| cross_ratio_pgl | python | `Fraction((a - c) * (b - d), (a - d) * (b - c))` | no cross ratio in Mathlib |
| hyperboloid_distance, poincare_to_distance | python | `sympy.acosh` of B; the log ratio | no hyperboloid model |
| sphere_excess_area | python | R²(α + β + γ − π) | no spherical triangle |

The two lanes of 64.9 that share one template group (`hyperboloid_membership`,
`klein_boundary`) share one block and one tool (L53).

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 64.8 --seeds 1` (working tree on `d8278a3`).

```text
stage 64.8  generator 0 hyperbolic_disk_half_plane_64_8  class olympiad_data.generators.geometry.curved_geometry_bridge.HyperbolicDiskHalfPlaneGenerator

===== seed 1  generator 0 hyperbolic_disk_half_plane_64_8  lane disk_diameter_distance  tokens 188  answer 'ln(121)'
In $D$, find distance from $−5/6$ to $5/6$.
<|S|>
<|0|> $u=−5/6,v=5/6$
<|1|> $t=|u−v|/|1−uv|$
<|2|> $|u−v|=5/3,|1−uv|=1+25/36=61/36$
<|3|> $t=5/3·36/61=60/61$
<|4|> $d=ln((1+t)/(1−t))$
<|5|> $1+t=121/61,1−t=1/61$
<|6|> $d=ln(121/61·61)$
<|7|> $d=ln(121)$
<|/S|>
<|A|>
ln(121)
<|/A|>
```

## 4. Instance and IR

- Points of D and K are pairs of rationals inside the unit circle; points of L are triples with B(X, X) = 1; angles are integer degrees or rational multiples of π; radii and heights are small integers.
- A distance answer is `ln(q)` or `ln(q)/2`. `lane_spec` has no Lean spelling for `ln`, so a Lean statement holds `Real.exp d = q` and the record reads q from the answer (`read: ln($0) => $0`).

## 5. Tool records

```lane
stage: 64.7
lane: arc_length_radian
tool: python
kind: value
type: expr
op: search('^\\$R=', q) => arc_length(m1, m2)
op: arc_length(m2, m3)
```

```record
stage: 64.7
lane: arc_length_radian
seed: 7
source: sampler
tool: python
kind: value
tokens: 52
---
Find $s=Rθ$ for $R=3$, $θ=2π/3$.
<|tool|>python
import sympy
print(3 * (2 * sympy.pi / 3))
<|/tool|>
<|A|>2π<|/A|><|endoftext|>
```

```record
stage: 64.7
lane: arc_length_radian
seed: 207
source: sampler
tool: python
kind: value
tokens: 60
---
Find $s=Rθ$ for $R=11$, $θ=5π/12$.
<|tool|>python
import sympy
print(11 * (5 * sympy.pi / 12))
<|/tool|>
<|A|>55π/12<|/A|><|endoftext|>
```

```lane
stage: 64.7
lane: area_from_excess
tool: python
kind: value
type: expr
op: search('^\\$R=', q) => girard_area(m1, m2)
op: girard_area(m2, m3)
```

```record
stage: 64.7
lane: area_from_excess
seed: 5
source: sampler
tool: python
kind: value
tokens: 54
---
On $S$ radius $6$, find area for $E=5π/6$.
<|tool|>python
import sympy
print(6 ** 2 * 5 * sympy.pi / 6)
<|/tool|>
<|A|>30π<|/A|><|endoftext|>
```

```record
stage: 64.7
lane: area_from_excess
seed: 263
source: sampler
tool: python
kind: value
tokens: 63
---
Use $area=R²E$ with $R=7$, $E=7π/12$.
<|tool|>python
import sympy
print(7 ** 2 * 7 * sympy.pi / 12)
<|/tool|>
<|A|>343π/12<|/A|><|endoftext|>
```

```lane
stage: 64.7
lane: excess_from_degrees
tool: python
kind: value
type: expr
wording: 1
op: spherical_excess_degrees(n1, n2, n3)
```

```record
stage: 64.7
lane: excess_from_degrees
seed: 1
source: sampler
tool: python
kind: value
tokens: 74
---
Convert $120°,120°,120°$ and compute $E$.
<|tool|>python
import sympy
print(sympy.rad(120) + sympy.rad(120) + sympy.rad(120) - sympy.pi)
<|/tool|>
<|A|>π<|/A|><|endoftext|>
```

```record
stage: 64.7
lane: excess_from_degrees
seed: 91
source: sampler
tool: python
kind: value
tokens: 84
---
On $S$, angles are $45°,165°,165°$. Find $E$ in rad.
<|tool|>python
import sympy
print(sympy.rad(45) + sympy.rad(165) + sympy.rad(165) - sympy.pi)
<|/tool|>
<|A|>13π/12<|/A|><|endoftext|>
```

```lane
stage: 64.8
lane: area_from_defect
tool: python
kind: value
type: expr
op: search('^Use', q) => hyperbolic_area(m2, m3)
op: hyperbolic_area(m2, m1)
```

```record
stage: 64.8
lane: area_from_defect
seed: 9
source: sampler
tool: python
kind: value
tokens: 55
---
$K=−5$, $δ=7π/12$. Compute area.
<|tool|>python
import sympy
print(-(7 * sympy.pi / 12) / -5)
<|/tool|>
<|A|>7π/60<|/A|><|endoftext|>
```

```record
stage: 64.8
lane: area_from_defect
seed: 271
source: sampler
tool: python
kind: value
tokens: 63
---
Use $area=δ/|K|$ with $δ=7π/12$, $K=−3$.
<|tool|>python
import sympy
print(-(7 * sympy.pi / 12) / -3)
<|/tool|>
<|A|>7π/36<|/A|><|endoftext|>
```

```lane
stage: 64.8
lane: disk_boundary_reject
tool: lean
kind: verdict
type: true => label
type: false => label
op: unit_disk_verdict(d1)
```

```record
stage: 64.8
lane: disk_boundary_reject
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 114
---
Check $D$ membership for $P=(1/2,2/3)$.
<|tool|>lean
import Mathlib
theorem t : !₂[(1 : ℝ) / 2, 2 / 3] ∈ Metric.ball 0 1 := by
  rw [mem_ball_zero_iff, EuclideanSpace.norm_eq, Real.sqrt_lt' (by norm_num)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```record
stage: 64.8
lane: disk_boundary_reject
seed: 19
source: sampler
tool: lean
kind: verdict
tokens: 140
---
Evaluate $x²+y²<1$ for $P=(−20/39,−16/13)$.
<|tool|>lean
import Mathlib
theorem t : ¬ !₂[(-20 : ℝ) / 39, -16 / 13] ∈ Metric.ball 0 1 := by
  rw [mem_ball_zero_iff, not_lt, EuclideanSpace.norm_eq, Real.le_sqrt (by norm_num) (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```lane
stage: 64.8
lane: disk_diameter_distance
tool: python
kind: value
type: expr
op: search('^Compute diameter distance', q) => poincare_segment_distance(m1, m2)
op: search('for points', q) => poincare_segment_distance_list(m2)
op: poincare_segment_distance(m2, m3)
```

```record
stage: 64.8
lane: disk_diameter_distance
seed: 1
source: sampler
tool: python
kind: value
tokens: 100
---
In $D$, find distance from $−5/6$ to $5/6$.
<|tool|>python
import sympy
a, b = (sympy.Rational(-5, 6), sympy.Rational(5, 6))
print(sympy.log((b + 1) * (a - 1) / ((b - 1) * (a + 1))))
<|/tool|>
<|A|>ln(121)<|/A|><|endoftext|>
```

```record
stage: 64.8
lane: disk_diameter_distance
seed: 33
source: sampler
tool: python
kind: value
tokens: 108
---
In $D$, find distance from $−11/13$ to $11/13$.
<|tool|>python
import sympy
a, b = (sympy.Rational(-11, 13), sympy.Rational(11, 13))
print(sympy.log((b + 1) * (a - 1) / ((b - 1) * (a + 1))))
<|/tool|>
<|A|>ln(144)<|/A|><|endoftext|>
```

```lane
stage: 64.8
lane: disk_radial_distance
tool: python
kind: value
type: expr
wording: 0
op: search('distance from \\$0\\$ to', q) => poincare_center_distance(m3)
op: poincare_center_distance(m2)
```

```record
stage: 64.8
lane: disk_radial_distance
seed: 6
source: sampler
tool: python
kind: value
tokens: 98
---
Compute $D$ distance from $0$ to $4/5$.
<|tool|>python
import sympy
x0 = (1 + sympy.Rational(4, 5) ** 2) / (1 - sympy.Rational(4, 5) ** 2)
print(sympy.log(x0 + sympy.sqrt(x0 ** 2 - 1)))
<|/tool|>
<|A|>ln(9)<|/A|><|endoftext|>
```

```record
stage: 64.8
lane: disk_radial_distance
seed: 370
source: sampler
tool: python
kind: value
tokens: 105
---
Compute $D$ distance from $0$ to $11/13$.
<|tool|>python
import sympy
x0 = (1 + sympy.Rational(11, 13) ** 2) / (1 - sympy.Rational(11, 13) ** 2)
print(sympy.log(x0 + sympy.sqrt(x0 ** 2 - 1)))
<|/tool|>
<|A|>ln(12)<|/A|><|endoftext|>
```

```lane
stage: 64.8
lane: hyperbolic_defect
tool: python
kind: value
type: expr
op: hyperbolic_defect(m2)
```

```record
stage: 64.8
lane: hyperbolic_defect
seed: 17
source: sampler
tool: python
kind: value
tokens: 79
---
Compute $δ=π−sum$ for angles $π/4,π/6,5π/12$.
<|tool|>python
import sympy
print(sympy.pi - sum((sympy.pi / 4, sympy.pi / 6, 5 * sympy.pi / 12)))
<|/tool|>
<|A|>π/6<|/A|><|endoftext|>
```

```record
stage: 64.8
lane: hyperbolic_defect
seed: 38
source: sampler
tool: python
kind: value
tokens: 81
---
An $H$ triangle has angles $π/3,π/6,5π/12$. Find $δ$.
<|tool|>python
import sympy
print(sympy.pi - sum((sympy.pi / 3, sympy.pi / 6, 5 * sympy.pi / 12)))
<|/tool|>
<|A|>π/12<|/A|><|endoftext|>
```

```lane
stage: 64.8
lane: orthogonal_circle_geodesic
tool: python
kind: value
type: expr
declare: pairs=tuple
read: true => True
read: false => False
op: search('^In \\$D\\$', q) => orthogonal_to_unit_circle(m2, m3)
op: orthogonal_to_unit_circle(m1, m2)
```

```record
stage: 64.8
lane: orthogonal_circle_geodesic
seed: 3
source: sampler
tool: python
kind: value
tokens: 80
---
Is circle $c=61/11$, $rho=71/11$ a $D$ geo?
<|tool|>python
import sympy
print(sympy.Rational(61, 11) ** 2 == sympy.Rational(71, 11) ** 2 + 1)
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```record
stage: 64.8
lane: orthogonal_circle_geodesic
seed: 51
source: sampler
tool: python
kind: value
tokens: 101
---
In $D$, check circle center $(101/20,0)$ radius $109/20$.
<|tool|>python
import sympy
C = sympy.Matrix((sympy.Rational(101, 20), 0))
print(sympy.Eq(C.dot(C), sympy.Rational(109, 20) ** 2 + 1))
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```lane
stage: 64.8
lane: upper_half_plane_distance
tool: lean
kind: value
type: rational
read: ln($0) => $0
hole-type: ℝ
exclude: search('(\\$|=)i\\$', q)
op: half_plane_distance(n1, n2)
```

```record
stage: 64.8
lane: upper_half_plane_distance
seed: 5
source: sampler
tool: lean
kind: value
tokens: 199
---
Use $H$ formula for $z1=42i$, $z2=6i$.
<|tool|>lean
import Mathlib
theorem t : Real.exp (dist (UpperHalfPlane.mk (42 * Complex.I) (by simp)) (UpperHalfPlane.mk (6 * Complex.I) (by simp))) = 7 := by
  rw [UpperHalfPlane.dist_of_re_eq (by simp), Real.dist_eq, ← Real.log_div (by simp) (by simp)]
  simp only [UpperHalfPlane.im, Complex.mul_im, Complex.I_re, Complex.I_im]
  norm_num
  rw [abs_of_pos (Real.log_pos (by norm_num)), Real.exp_log (by norm_num)]
<|/tool|>
<|A|>ln(7)<|/A|><|endoftext|>
```

```record
stage: 64.8
lane: upper_half_plane_distance
seed: 169
source: sampler
tool: lean
kind: value
tokens: 205
---
Use $H$ formula for $z1=5i$, $z2=50i$.
<|tool|>lean
import Mathlib
theorem t : Real.exp (dist (UpperHalfPlane.mk (5 * Complex.I) (by simp)) (UpperHalfPlane.mk (50 * Complex.I) (by simp))) = 10 := by
  rw [dist_comm, UpperHalfPlane.dist_of_re_eq (by simp), Real.dist_eq, ← Real.log_div (by simp) (by simp)]
  simp only [UpperHalfPlane.im, Complex.mul_im, Complex.I_re, Complex.I_im]
  norm_num
  rw [abs_of_pos (Real.log_pos (by norm_num)), Real.exp_log (by norm_num)]
<|/tool|>
<|A|>ln(10)<|/A|><|endoftext|>
```

```lane
stage: 64.9
lane: hyperboloid_distance
tool: python
kind: value
type: expr
op: lorentz_distance(d1, d2)
```

```record
stage: 64.9
lane: hyperboloid_distance
seed: 1
source: sampler
tool: python
kind: value
tokens: 141
---
Compute Lorentz distance for $U=(1,0,0)$, $V=(5/3,4/3,0)$.
<|tool|>python
from fractions import Fraction
import sympy
U = sympy.Matrix((1, 0, 0))
V = sympy.Matrix((Fraction(5, 3), Fraction(4, 3), 0))
B = 2 * U[0] * V[0] - U.dot(V)
print(sympy.log(B + sympy.sqrt(B ** 2 - 1)))
<|/tool|>
<|A|>ln(3)<|/A|><|endoftext|>
```

```record
stage: 64.9
lane: hyperboloid_distance
seed: 14
source: sampler
tool: python
kind: value
tokens: 172
---
Use $cosh(d)=B(U,V)$ for $U=(1,0,0)$, $V=(145/24,143/24,0)$.
<|tool|>python
from fractions import Fraction
import sympy
U = sympy.Matrix((1, 0, 0))
V = sympy.Matrix((Fraction(145, 24), Fraction(143, 24), 0))
B = U[0] * V[0] - U[1] * V[1] - U[2] * V[2]
print(sympy.log(B + sympy.sqrt(B ** 2 - 1)))
<|/tool|>
<|A|>ln(12)<|/A|><|endoftext|>
```

```lane
stage: 64.9
lane: hyperboloid_membership klein_boundary
tool: python
kind: value
type: expr
declare: pairs=tuple
read: true => True
read: false => False
degenerate: search('\\$\\([^$]*\\d,\\d{3}\\b', q)
op: search('Lorentz membership|\\$X∈L\\$|\\$B\\(X,X\\)=1\\$', q) => on_hyperboloid(d1)
op: search('^Check \\$Q∈K\\$', q) => in_unit_disk(d1)
op: search('^Evaluate \\$x²', q) => in_unit_disk(m3)
op: in_unit_disk(m1)
```

```record
stage: 64.9
lane: hyperboloid_membership
seed: 31
source: sampler
tool: python
kind: value
tokens: 107
---
Check $X∈L$ for $X=(65/16,79/16,0)$.
<|tool|>python
from fractions import Fraction
import sympy
X = sympy.Matrix((Fraction(65, 16), Fraction(79, 16), 0))
print(X[0] ** 2 - X[1] ** 2 - X[2] ** 2 == 1)
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```record
stage: 64.9
lane: hyperboloid_membership
seed: 121
source: sampler
tool: python
kind: value
tokens: 110
---
Check $B(X,X)=1$ for $X=(65/16,63/16,0)$.
<|tool|>python
from fractions import Fraction
import sympy
X = sympy.Matrix((Fraction(65, 16), Fraction(63, 16), 0))
print(X[0] ** 2 - X[1] ** 2 - X[2] ** 2 == 1)
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```record
stage: 64.9
lane: klein_boundary
seed: 5
source: sampler
tool: python
kind: value
tokens: 85
---
Evaluate $x²+y²<1$ in $K$ for $(6/41,80/123)$.
<|tool|>python
import sympy
print(sympy.Matrix((sympy.Rational(6, 41), sympy.Rational(80, 123))).norm() < 1)
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```record
stage: 64.9
lane: klein_boundary
seed: 389
source: sampler
tool: python
kind: value
tokens: 91
---
Evaluate $x²+y²<1$ in $K$ for $(10/29,21/58)$.
<|tool|>python
import sympy
P = sympy.Matrix((sympy.Rational(10, 29), sympy.Rational(21, 58)))
print(P.dot(P) < 1)
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```lane
stage: 64.9
lane: klein_center_distance
tool: python
kind: value
type: expr
wording: 0
op: klein_center_distance(d1)
```

```record
stage: 64.9
lane: klein_center_distance
seed: 2
source: sampler
tool: python
kind: value
tokens: 100
---
Use $d=ln((1+|Q|)/(1−|Q|))/2$ for $Q=(−1/3,0)$.
<|tool|>python
from fractions import Fraction
import sympy
r = sympy.Matrix((Fraction(-1, 3), 0)).norm()
print(sympy.log((1 + r) / (1 - r)) / 2)
<|/tool|>
<|A|>ln(2)/2<|/A|><|endoftext|>
```

```record
stage: 64.9
lane: klein_center_distance
seed: 151
source: sampler
tool: python
kind: value
tokens: 123
---
Use $d=ln((1+|Q|)/(1−|Q|))/2$ for $Q=(−132/169,55/169)$.
<|tool|>python
from fractions import Fraction
import sympy
r = sympy.Matrix((Fraction(-132, 169), Fraction(55, 169))).norm()
print(sympy.log((1 + r) / (1 - r)) / 2)
<|/tool|>
<|A|>ln(12)/2<|/A|><|endoftext|>
```

```lane
stage: 64.9
lane: klein_chord
tool: python
kind: value
type: expr
declare: pairs=tuple
exclude: search('^Is chord', q)
read: true => True
read: false => False
op: search('^Check Klein', q) => klein_chord(d1, d2)
op: klein_chord(m2, m3)
```

```record
stage: 64.9
lane: klein_chord
seed: 10
source: sampler
tool: python
kind: value
tokens: 111
---
In $K$, check segment from $(0,0)$ to $(20/29,21/29)$.
<|tool|>python
import sympy
P = sympy.Matrix((0, 0))
Q = sympy.Matrix((sympy.Rational(20, 29), sympy.Rational(21, 29)))
print(P.dot(P) < 1 and Q.dot(Q) < 1)
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```record
stage: 64.9
lane: klein_chord
seed: 130
source: sampler
tool: python
kind: value
tokens: 113
---
Check Klein chord gate for $P=(0,0)$, $Q=(27/82,60/41)$.
<|tool|>python
from fractions import Fraction
import sympy
P = sympy.Matrix((0, 0))
Q = sympy.Matrix((Fraction(27, 82), Fraction(60, 41)))
print(P.dot(P) < 1 and Q.dot(Q) < 1)
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```lane
stage: 64.9
lane: light_cone
tool: python
kind: value
type: expr
read: true => True
read: false => False
op: on_light_cone(d1)
```

```record
stage: 64.9
lane: light_cone
seed: 9
source: sampler
tool: python
kind: value
tokens: 78
---
Check $B(L,L)=0$ for $L=(13,5,12)$.
<|tool|>python
import sympy
X = sympy.Matrix((13, 5, 12))
print(2 * X[0] ** 2 - X.dot(X) == 0)
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```record
stage: 64.9
lane: light_cone
seed: 50
source: sampler
tool: python
kind: value
tokens: 85
---
Check $B(L,L)=0$ for $L=(41,9,40)$.
<|tool|>python
import sympy
X = sympy.Matrix((41, 9, 40))
print(X[0] ** 2 - X[1] ** 2 - X[2] ** 2 == 0)
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```lane
stage: 64.10
lane: hyperboloid_to_poincare poincare_to_hyperboloid poincare_to_klein
tool: python
kind: value
type: tuple
op: search('L→D|from \\$L\\$ to \\$D\\$|^Find \\$p\\$', q) => hyperboloid_to_poincare(d1)
op: search('D→K|to \\$K\\$|^Find \\$k\\$', q) => poincare_to_klein(d1)
op: poincare_to_hyperboloid(d1)
```

```record
stage: 64.10
lane: hyperboloid_to_poincare
seed: 3
source: sampler
tool: python
kind: value
tokens: 120
---
Compute $L→D$ for $X=(17/8,−75/104,45/26)$.
<|tool|>python
from fractions import Fraction
import sympy
X = sympy.Matrix((Fraction(17, 8), Fraction(-75, 104), Fraction(45, 26)))
print(tuple(X[1:, 0] / (1 + X[0])))
<|/tool|>
<|A|>(−3/13,36/65)<|/A|><|endoftext|>
```

```record
stage: 64.10
lane: hyperboloid_to_poincare
seed: 306
source: sampler
tool: python
kind: value
tokens: 137
---
Map $X=(61/11,300/143,−720/143)$ from $L$ to $D$.
<|tool|>python
from fractions import Fraction
import sympy
X = sympy.Matrix((Fraction(61, 11), Fraction(300, 143), Fraction(-720, 143)))
print((X[1] / (1 + X[0]), X[2] / (1 + X[0])))
<|/tool|>
<|A|>(25/78,−10/13)<|/A|><|endoftext|>
```

```record
stage: 64.10
lane: poincare_to_hyperboloid
seed: 1
source: sampler
tool: python
kind: value
tokens: 111
---
Find $X$ for $p=(−3/5,0)$.
<|tool|>python
from fractions import Fraction
import sympy
p = sympy.Matrix((Fraction(-3, 5), 0))
s = p.dot(p)
print(tuple(sympy.Matrix([1 + s, 2 * p[0], 2 * p[1]]) / (1 - s)))
<|/tool|>
<|A|>(17/8,−15/8,0)<|/A|><|endoftext|>
```

```record
stage: 64.10
lane: poincare_to_hyperboloid
seed: 303
source: sampler
tool: python
kind: value
tokens: 141
---
Find $X$ for $p=(−10/13,25/78)$.
<|tool|>python
from fractions import Fraction
import sympy
p = sympy.Matrix((Fraction(-10, 13), Fraction(25, 78)))
s = p.dot(p)
print(((1 + s) / (1 - s), 2 * p[0] / (1 - s), 2 * p[1] / (1 - s)))
<|/tool|>
<|A|>(61/11,−720/143,300/143)<|/A|><|endoftext|>
```

```record
stage: 64.10
lane: poincare_to_klein
seed: 5
source: sampler
tool: python
kind: value
tokens: 103
---
Map $p=(−2/13,5/78)$ from $D$ to $K$.
<|tool|>python
from fractions import Fraction
import sympy
p = sympy.Matrix((Fraction(-2, 13), Fraction(5, 78)))
print(tuple(2 * p / (1 + p.dot(p))))
<|/tool|>
<|A|>(−144/481,60/481)<|/A|><|endoftext|>
```

```record
stage: 64.10
lane: poincare_to_klein
seed: 12
source: sampler
tool: python
kind: value
tokens: 125
---
Map $p=(24/65,−2/13)$ from $D$ to $K$.
<|tool|>python
from fractions import Fraction
import sympy
p = sympy.Matrix((Fraction(24, 65), Fraction(-2, 13)))
s = p.dot(p)
print((2 * p[0] / (1 + s), 2 * p[1] / (1 + s)))
<|/tool|>
<|A|>(240/377,−100/377)<|/A|><|endoftext|>
```

```lane
stage: 64.10
lane: round_trip_check
tool: python
kind: value
type: expr
wording: 0
op: klein_round_trip(d1)
```

```record
stage: 64.10
lane: round_trip_check
seed: 6
source: sampler
tool: python
kind: value
tokens: 115
---
For $p=(1/2,0)$, compute $d$ in $D$ and in $K$ after $D→K$.
<|tool|>python
from fractions import Fraction
import sympy
p = sympy.Matrix((Fraction(1, 2), 0))
s = (2 * p / (1 + p.dot(p))).norm()
print(sympy.log(sympy.sqrt((1 + s) / (1 - s))))
<|/tool|>
<|A|>ln(3)<|/A|><|endoftext|>
```

```record
stage: 64.10
lane: round_trip_check
seed: 151
source: sampler
tool: python
kind: value
tokens: 147
---
Find $d(0,p)$ from both the $D$ and the $K$ formula for $p=(11/13,0)$.
<|tool|>python
from fractions import Fraction
import sympy
p = sympy.Matrix((Fraction(11, 13), 0))
q = [2 * x / (1 + p.dot(p)) for x in p]
s = sympy.sqrt(q[0] ** 2 + q[1] ** 2)
print(sympy.log(sympy.sqrt((1 + s) / (1 - s))))
<|/tool|>
<|A|>ln(12)<|/A|><|endoftext|>
```

```lane
stage: 64.11
lane: cone_lateral_area
tool: python
kind: value
type: expr
degenerate: search('r=0\\$', q)
op: cone_lateral_area(m1, m2)
```

```record
stage: 64.11
lane: cone_lateral_area
seed: 10
source: sampler
tool: python
kind: value
tokens: 61
---
$r=15$, $h=8$. Compute lateral area.
<|tool|>python
import sympy
print(sympy.pi * 15 * sympy.sqrt(15 ** 2 + 8 ** 2))
<|/tool|>
<|A|>255π<|/A|><|endoftext|>
```

```record
stage: 64.11
lane: cone_lateral_area
seed: 24
source: sampler
tool: python
kind: value
tokens: 64
---
Find lateral area with $r=20$ and $h=21$.
<|tool|>python
import sympy
print(sympy.pi * 20 * sympy.sqrt(20 ** 2 + 21 ** 2))
<|/tool|>
<|A|>580π<|/A|><|endoftext|>
```

```lane
stage: 64.11
lane: cone_section_area
tool: lean
kind: value
type: expr
hole-type: ℝ
exclude: search('^Find section area', q)
degenerate: search('z=0\\$', q)
op: cone_section_area(n1)
```

```record
stage: 64.11
lane: cone_section_area
seed: 9
source: sampler
tool: lean
kind: value
tokens: 281
---
Cut $x²+y²=z²$ by plane $z=5$. Find area.
<|tool|>lean
import Mathlib
open Real
theorem t : MeasureTheory.volume {p : EuclideanSpace ℝ (Fin 2) | p 0 ^ 2 + p 1 ^ 2 ≤ 5 ^ 2} = ENNReal.ofReal (25 * π) := by
  have h1 : {p : EuclideanSpace ℝ (Fin 2) | p 0 ^ 2 + p 1 ^ 2 ≤ 5 ^ 2} = Metric.closedBall 0 5 := by
    ext p
    simp only [Set.mem_setOf_eq, Metric.mem_closedBall, dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two,
      Real.norm_eq_abs, sq_abs]
    rw [Real.sqrt_le_left (by norm_num)]
  rw [h1, EuclideanSpace.volume_closedBall_fin_two, ← ENNReal.ofReal_pow (by norm_num), ← ENNReal.ofReal_mul (by positivity)]
  norm_num
<|/tool|>
<|A|>25π<|/A|><|endoftext|>
```

```record
stage: 64.11
lane: cone_section_area
seed: 17
source: sampler
tool: lean
kind: value
tokens: 287
---
Cut $x²+y²=z²$ by plane $z=12$. Find area.
<|tool|>lean
import Mathlib
open Real
theorem t : MeasureTheory.volume {p : EuclideanSpace ℝ (Fin 2) | p 0 ^ 2 + p 1 ^ 2 ≤ 12 ^ 2} = ENNReal.ofReal (144 * π) := by
  have h1 : {p : EuclideanSpace ℝ (Fin 2) | p 0 ^ 2 + p 1 ^ 2 ≤ 12 ^ 2} = Metric.closedBall 0 12 := by
    ext p
    simp only [Set.mem_setOf_eq, Metric.mem_closedBall, dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two,
      Real.norm_eq_abs, sq_abs]
    rw [Real.sqrt_le_left (by norm_num)]
  rw [h1, EuclideanSpace.volume_closedBall_fin_two, ← ENNReal.ofReal_pow (by norm_num), ← ENNReal.ofReal_mul (by positivity)]
  norm_num
<|/tool|>
<|A|>144π<|/A|><|endoftext|>
```

```lane
stage: 64.11
lane: sphere_area_volume
tool: python
kind: value
type: record
degenerate: search('R=0\\$', q)
read: S=$0,V=$1 => ($0, $1)
op: search('^\\$R=', q) => sphere_area_volume(m1)
op: sphere_area_volume(m2)
```

```record
stage: 64.11
lane: sphere_area_volume
seed: 3
source: sampler
tool: python
kind: value
tokens: 70
---
Find $S,V$ for $R=8$.
<|tool|>python
import sympy
S = 4 * sympy.pi * 8 ** 2
print((S, S * 8 / 3))
<|/tool|>
<|A|>S=256π,V=2048π/3<|/A|><|endoftext|>
```

```record
stage: 64.11
lane: sphere_area_volume
seed: 13
source: sampler
tool: python
kind: value
tokens: 78
---
Use $S,V$ formula for $R=10$.
<|tool|>python
import sympy
print((4 * sympy.pi * 10 ** 2, 4 * sympy.pi * 10 ** 3 / 3))
<|/tool|>
<|A|>S=400π,V=4000π/3<|/A|><|endoftext|>
```

```lane
stage: 64.12
lane: angle_similarity
tool: lean
kind: value
type: int
hole-type: ℝ
op: similarity_ratio(d1)
```

```record
stage: 64.12
lane: angle_similarity
seed: 9
source: sampler
tool: lean
kind: value
tokens: 276
---
$A=[[30,−16],[16,30]]$ fixes angles. Find its length ratio $k$.
<|tool|>lean
import Mathlib
theorem t : ∀ x : EuclideanSpace ℝ (Fin 2), ‖Matrix.toEuclideanLin !![(30 : ℝ), -16; 16, 30] x‖ = 34 * ‖x‖ := by
  intro x
  rw [EuclideanSpace.norm_eq, EuclideanSpace.norm_eq, ← Real.sqrt_sq (show (0 : ℝ) ≤ 34 by norm_num), ← Real.sqrt_mul (by norm_num)]
  congr 1
  simp only [Matrix.toEuclideanLin, Matrix.ofLp_toLpLin, Matrix.toLin'_apply, Matrix.mulVec, dotProduct, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_fin_one, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one, Real.norm_eq_abs, sq_abs]
  ring
<|/tool|>
<|A|>34<|/A|><|endoftext|>
```

```record
stage: 64.12
lane: angle_similarity
seed: 63
source: sampler
tool: lean
kind: value
tokens: 284
---
Find $k$ with $|A·v|=k|v|$ for $A=[[40,−42],[42,40]]$.
<|tool|>lean
import Mathlib
theorem t : ∀ x : EuclideanSpace ℝ (Fin 2), ‖Matrix.toEuclideanLin !![(40 : ℝ), -42; 42, 40] x‖ = 58 * ‖x‖ := by
  intro x
  rw [EuclideanSpace.norm_eq, EuclideanSpace.norm_eq, ← Real.sqrt_sq (show (0 : ℝ) ≤ 58 by norm_num), ← Real.sqrt_mul (by norm_num)]
  congr 1
  simp only [Matrix.toEuclideanLin, Matrix.ofLp_toLpLin, Matrix.toLin'_apply, Matrix.mulVec, dotProduct, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_fin_one, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one, Real.norm_eq_abs, sq_abs]
  ring
<|/tool|>
<|A|>58<|/A|><|endoftext|>
```

```lane
stage: 64.12
lane: area_scale_affine
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('compute \\$\\|det\\(A\\)\\|\\$', q) => abs_det(n1, n2, n3, n4)
op: area_scale_factor(n1, n2, n3, n4)
```

```record
stage: 64.12
lane: area_scale_affine
seed: 19
source: sampler
tool: lean
kind: value
tokens: 91
---
For $A=[[−6,6],[2,−5]]$, compute $|det(A)|$.
<|tool|>lean
import Mathlib
theorem t : |Matrix.det !![(-6 : ℝ), 6; 2, -5]| = 18 := by
  rw [Matrix.det_fin_two_of]
  norm_num
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 64.12
lane: area_scale_affine
seed: 38
source: sampler
tool: lean
kind: value
tokens: 162
---
$area'=|det(A)|area$ with $A=[[−5,−5],[−1,5]]$. Compute the factor.
<|tool|>lean
import Mathlib
theorem t : ∀ s : Set (Fin 2 → ℝ), MeasureTheory.volume (Matrix.toLin' !![(-5 : ℝ), -5; -1, 5] '' s) = ENNReal.ofReal 30 * MeasureTheory.volume s := by
  intro s
  rw [MeasureTheory.Measure.addHaar_image_linearMap, LinearMap.det_toLin', Matrix.det_fin_two_of]
  norm_num
<|/tool|>
<|A|>30<|/A|><|endoftext|>
```

```lane
stage: 64.12
lane: cross_ratio_pgl
tool: python
kind: value
type: rational
op: search('^Find \\$CR', q) => cross_ratio(n1, n2, n3, n4)
op: cross_ratio_list(d1)
```

```record
stage: 64.12
lane: cross_ratio_pgl
seed: 2
source: sampler
tool: python
kind: value
tokens: 77
---
$(x1,x2,x3,x4)=(1,0,−2,−7)$. Compute the cross-ratio.
<|tool|>python
from fractions import Fraction
print(Fraction((1 + 2) * 7, (1 + 7) * 2))
<|/tool|>
<|A|>21/16<|/A|><|endoftext|>
```

```record
stage: 64.12
lane: cross_ratio_pgl
seed: 399
source: sampler
tool: python
kind: value
tokens: 90
---
Compute the $PGL$ invariant $CR$ for $(x1,x2,x3,x4)=(−3,−8,−1,−5)$.
<|tool|>python
import sympy
print(sympy.Rational((-3 + 1) * (-8 + 5), (-3 + 5) * (-8 + 1)))
<|/tool|>
<|A|>−3/7<|/A|><|endoftext|>
```

```lane
stage: 64.12
lane: distance_euclidean
tool: lean
kind: verdict
type: Euclidean => label
type: similarity => label
type: affine => label
op: length_family(d1)
```

```record
stage: 64.12
lane: distance_euclidean
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 329
---
Use $AᵀA$ to name the family of $A=[[0,4],[−6,−5]]$.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ k : ℝ, ∀ x : EuclideanSpace ℝ (Fin 2), ‖Matrix.toEuclideanLin !![(0 : ℝ), 4; -6, -5] x‖ = k * ‖x‖ := by
  rintro ⟨k, h1⟩
  have h2 := congrArg (· ^ 2) (h1 !₂[1, 0])
  have h3 := congrArg (· ^ 2) (h1 !₂[0, 1])
  have h4 := congrArg (· ^ 2) (h1 !₂[1, 1])
  simp only [mul_pow, EuclideanSpace.norm_sq_eq, Matrix.toEuclideanLin, Matrix.toLpLin_toLp, Matrix.toLin'_apply, Matrix.mulVec_cons, Matrix.mulVec_empty, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, Real.norm_eq_abs, sq_abs] at h2 h3 h4
  norm_num at h2 h3 h4
  linarith
<|/tool|>
<|A|>affine<|/A|><|endoftext|>
```

```record
stage: 64.12
lane: distance_euclidean
seed: 23
source: sampler
tool: lean
kind: verdict
tokens: 333
---
$A=[[−5,−6],[3,−2]]$. Classify it by what it does to $dist(P,Q)$.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ k : ℝ, ∀ x : EuclideanSpace ℝ (Fin 2), ‖Matrix.toEuclideanLin !![(-5 : ℝ), -6; 3, -2] x‖ = k * ‖x‖ := by
  rintro ⟨k, h1⟩
  have h2 := congrArg (· ^ 2) (h1 !₂[1, 0])
  have h3 := congrArg (· ^ 2) (h1 !₂[0, 1])
  have h4 := congrArg (· ^ 2) (h1 !₂[1, 1])
  simp only [mul_pow, EuclideanSpace.norm_sq_eq, Matrix.toEuclideanLin, Matrix.toLpLin_toLp, Matrix.toLin'_apply, Matrix.mulVec_cons, Matrix.mulVec_empty, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_fin_one, Real.norm_eq_abs, sq_abs] at h2 h3 h4
  norm_num at h2 h3 h4
  linarith
<|/tool|>
<|A|>affine<|/A|><|endoftext|>
```

```lane
stage: 64.12
lane: general_circle_mobius
tool: lean
kind: value
type: rational
hole-type: ℚ
declare: functions=m
degenerate: search('/\\(−?\\d*z\\)\\$.*(\\$z=0\\$|image of \\$0\\$|m\\(0\\))', q)
op: map_value(m1, m2)
```

```record
stage: 64.12
lane: general_circle_mobius
seed: 5
source: sampler
tool: lean
kind: value
tokens: 78
---
For $m(z)=(−2z+5)/(−z+6)$, compute the image of $5$.
<|tool|>lean
import Mathlib
theorem t : ((-2 : ℚ) * 5 + 5) / (-5 + 6) = -5 := by
  norm_num
<|/tool|>
<|A|>−5<|/A|><|endoftext|>
```

```record
stage: 64.12
lane: general_circle_mobius
seed: 6
source: sampler
tool: lean
kind: value
tokens: 96
---
$m(z)=(−5z+1)/(6z−2)$ maps generalized circles to generalized circles. Find $m(−6)$.
<|tool|>lean
import Mathlib
theorem t : ((-5 : ℚ) * -6 + 1) / (6 * -6 - 2) = -31 / 38 := by
  norm_num
<|/tool|>
<|A|>−31/38<|/A|><|endoftext|>
```

```lane
stage: 64.13
lane: cone_section_volume
tool: lean
kind: value
type: expr
hole-type: ℝ
exclude: search('^Use section', q)
degenerate: search('(cut at|below) \\$z=0\\$', q)
op: cone_volume(n1)
```

```record
stage: 64.13
lane: cone_section_volume
seed: 5
source: sampler
tool: lean
kind: value
tokens: 1213
---
$x²+y²=z²$ is cut at $z=9$; find $V$ from $z=0$ to $z=9$.
<|tool|>lean
import Mathlib
open Real
theorem t : MeasureTheory.volume {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.2 0 ^ 2 + p.2 1 ^ 2 ≤ p.1 ^ 2 ∧ 0 ≤ p.1 ∧ p.1 ≤ 9} = ENNReal.ofReal (243 * π) := by
  have h1 : {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.2 0 ^ 2 + p.2 1 ^ 2 ≤ p.1 ^ 2 ∧ 0 ≤ p.1 ∧ p.1 ≤ 9} = {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.1 ∈ Set.Icc 0 9 ∧ p.2 ∈ Metric.closedBall 0 p.1} := by
    ext ⟨z, q⟩
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Metric.mem_closedBall, dist_zero_right]
    constructor
    · rintro ⟨h2, h3, h4⟩
      refine ⟨⟨h3, h4⟩, ?_⟩
      rw [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_le_left h3]
      simpa [sq_abs] using h2
    · rintro ⟨⟨h3, h4⟩, h2⟩
      rw [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_le_left h3] at h2
      exact ⟨by simpa [sq_abs] using h2, h3, h4⟩
  rw [h1, MeasureTheory.Measure.volume_eq_prod, MeasureTheory.Measure.prod_apply]
  · have h2 : ∀ z : ℝ, MeasureTheory.volume ((fun q : EuclideanSpace ℝ (Fin 2) => (z, q)) ⁻¹' {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.1 ∈ Set.Icc 0 9 ∧ p.2 ∈ Metric.closedBall 0 p.1}) =
        (Set.Icc (0 : ℝ) 9).indicator (fun z : ℝ => ENNReal.ofReal (π * z ^ 2)) z := by
      intro z
      by_cases h3 : z ∈ Set.Icc (0 : ℝ) 9
      · rw [Set.indicator_of_mem h3]
        have h4 : (fun q : EuclideanSpace ℝ (Fin 2) => (z, q)) ⁻¹' {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.1 ∈ Set.Icc 0 9 ∧ p.2 ∈ Metric.closedBall 0 p.1} = Metric.closedBall 0 z := by
          ext q
          simp [h3.1, h3.2]
        rw [h4, EuclideanSpace.volume_closedBall_fin_two, ← ENNReal.ofReal_pow h3.1,
          ← ENNReal.ofReal_mul (by positivity), mul_comm]
      · rw [Set.indicator_of_notMem h3]
        have h4 : (fun q : EuclideanSpace ℝ (Fin 2) => (z, q)) ⁻¹' {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.1 ∈ Set.Icc 0 9 ∧ p.2 ∈ Metric.closedBall 0 p.1} = ∅ := by
          ext q
          simp only [Set.mem_preimage, Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false, not_and]
          intro h5
          exact absurd h5 h3
        rw [h4, MeasureTheory.measure_empty]
    simp_rw [h2]
    rw [MeasureTheory.lintegral_indicator measurableSet_Icc, ← MeasureTheory.ofReal_integral_eq_lintegral_ofReal]
    · congr 1
      rw [MeasureTheory.integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le (by norm_num),
        intervalIntegral.integral_const_mul, integral_pow]
      ring
    · exact (continuous_const.mul (continuous_pow 2)).integrableOn_Icc
    · exact Filter.Eventually.of_forall (fun z : ℝ => by positivity)
  · exact (measurable_fst measurableSet_Icc).inter (measurableSet_le (measurable_snd.dist measurable_const) measurable_fst)
<|/tool|>
<|A|>243π<|/A|><|endoftext|>
```

```record
stage: 64.13
lane: cone_section_volume
seed: 45
source: sampler
tool: lean
kind: value
tokens: 1218
---
$x²+y²=z²$ is cut at $z=5$; find $V$ from $z=0$ to $z=5$.
<|tool|>lean
import Mathlib
open Real
theorem t : MeasureTheory.volume {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.2 0 ^ 2 + p.2 1 ^ 2 ≤ p.1 ^ 2 ∧ 0 ≤ p.1 ∧ p.1 ≤ 5} = ENNReal.ofReal (125 * π / 3) := by
  have h1 : {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.2 0 ^ 2 + p.2 1 ^ 2 ≤ p.1 ^ 2 ∧ 0 ≤ p.1 ∧ p.1 ≤ 5} = {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.1 ∈ Set.Icc 0 5 ∧ p.2 ∈ Metric.closedBall 0 p.1} := by
    ext ⟨z, q⟩
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Metric.mem_closedBall, dist_zero_right]
    constructor
    · rintro ⟨h2, h3, h4⟩
      refine ⟨⟨h3, h4⟩, ?_⟩
      rw [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_le_left h3]
      simpa [sq_abs] using h2
    · rintro ⟨⟨h3, h4⟩, h2⟩
      rw [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_le_left h3] at h2
      exact ⟨by simpa [sq_abs] using h2, h3, h4⟩
  rw [h1, MeasureTheory.Measure.volume_eq_prod, MeasureTheory.Measure.prod_apply]
  · have h2 : ∀ z : ℝ, MeasureTheory.volume ((fun q : EuclideanSpace ℝ (Fin 2) => (z, q)) ⁻¹' {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.1 ∈ Set.Icc 0 5 ∧ p.2 ∈ Metric.closedBall 0 p.1}) =
        (Set.Icc (0 : ℝ) 5).indicator (fun z : ℝ => ENNReal.ofReal (π * z ^ 2)) z := by
      intro z
      by_cases h3 : z ∈ Set.Icc (0 : ℝ) 5
      · rw [Set.indicator_of_mem h3]
        have h4 : (fun q : EuclideanSpace ℝ (Fin 2) => (z, q)) ⁻¹' {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.1 ∈ Set.Icc 0 5 ∧ p.2 ∈ Metric.closedBall 0 p.1} = Metric.closedBall 0 z := by
          ext q
          simp [h3.1, h3.2]
        rw [h4, EuclideanSpace.volume_closedBall_fin_two, ← ENNReal.ofReal_pow h3.1,
          ← ENNReal.ofReal_mul (by positivity), mul_comm]
      · rw [Set.indicator_of_notMem h3]
        have h4 : (fun q : EuclideanSpace ℝ (Fin 2) => (z, q)) ⁻¹' {p : ℝ × EuclideanSpace ℝ (Fin 2) | p.1 ∈ Set.Icc 0 5 ∧ p.2 ∈ Metric.closedBall 0 p.1} = ∅ := by
          ext q
          simp only [Set.mem_preimage, Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false, not_and]
          intro h5
          exact absurd h5 h3
        rw [h4, MeasureTheory.measure_empty]
    simp_rw [h2]
    rw [MeasureTheory.lintegral_indicator measurableSet_Icc, ← MeasureTheory.ofReal_integral_eq_lintegral_ofReal]
    · congr 1
      rw [MeasureTheory.integral_Icc_eq_integral_Ioc, ← intervalIntegral.integral_of_le (by norm_num),
        intervalIntegral.integral_const_mul, integral_pow]
      ring
    · exact (continuous_const.mul (continuous_pow 2)).integrableOn_Icc
    · exact Filter.Eventually.of_forall (fun z : ℝ => by positivity)
  · exact (measurable_fst measurableSet_Icc).inter (measurableSet_le (measurable_snd.dist measurable_const) measurable_fst)
<|/tool|>
<|A|>125π/3<|/A|><|endoftext|>
```

```lane
stage: 64.13
lane: poincare_to_distance
tool: python
kind: value
type: expr
declare: pairs=tuple
op: search('^Map', q) => disk_point_lorentz_distance(d1, d2)
op: search('^Find', q) => poincare_center_distance(m3)
op: poincare_center_distance(d1)
```

```record
stage: 64.13
lane: poincare_to_distance
seed: 2
source: sampler
tool: python
kind: value
tokens: 172
---
Map $p=(1/3,0)$ to $L$, then find distance from $O=(1,0,0)$.
<|tool|>python
from fractions import Fraction
import sympy
p = sympy.Matrix((Fraction(1, 3), 0))
s = p.dot(p)
X = sympy.Matrix([1 + s, 2 * p[0], 2 * p[1]]) / (1 - s)
O = sympy.Matrix((1, 0, 0))
B = 2 * O[0] * X[0] - O.dot(X)
print(sympy.log(B + sympy.sqrt(B ** 2 - 1)))
<|/tool|>
<|A|>ln(2)<|/A|><|endoftext|>
```

```record
stage: 64.13
lane: poincare_to_distance
seed: 28
source: sampler
tool: python
kind: value
tokens: 182
---
Map $p=(3/4,0)$ to $L$, then find distance from $O=(1,0,0)$.
<|tool|>python
from fractions import Fraction
import sympy
p = sympy.Matrix((Fraction(3, 4), 0))
s = p.dot(p)
X = sympy.Matrix([1 + s, 2 * p[0], 2 * p[1]]) / (1 - s)
O = sympy.Matrix((1, 0, 0))
B = O[0] * X[0] - O[1] * X[1] - O[2] * X[2]
print(sympy.log(B + sympy.sqrt(B ** 2 - 1)))
<|/tool|>
<|A|>ln(7)<|/A|><|endoftext|>
```

```lane
stage: 64.13
lane: sphere_excess_area
tool: python
kind: value
type: expr
op: search('^Find', q) => spherical_triangle_area(m3, m2)
op: spherical_triangle_area(m2, m3)
```

```record
stage: 64.13
lane: sphere_excess_area
seed: 1
source: sampler
tool: python
kind: value
tokens: 86
---
Compute $S$ area for $R=1$ and angles $2π/3,5π/6,5π/6$.
<|tool|>python
import sympy
print(2 * sympy.pi / 3 + 5 * sympy.pi / 6 + 5 * sympy.pi / 6 - sympy.pi)
<|/tool|>
<|A|>4π/3<|/A|><|endoftext|>
```

```record
stage: 64.13
lane: sphere_excess_area
seed: 51
source: sampler
tool: python
kind: value
tokens: 99
---
On $S$ radius $2$, angles $5π/6,2π/3,2π/3$ form a triangle. Find area.
<|tool|>python
import sympy
print(2 ** 2 * (sum((5 * sympy.pi / 6, 2 * sympy.pi / 3, 2 * sympy.pi / 3)) - sympy.pi))
<|/tool|>
<|A|>14π/3<|/A|><|endoftext|>
```


## 6. Contract check

Each op computes its value or verdict from the question's numbers and refuses a
guess that names another (`value_disagrees`, `verdict_disagrees`); the Lean
tests run that refusal on every pinned record, and the sympy oracle test checks
each Lean op's value by another route (the distance formula arccosh(1 + |z − w|²/(2 Im z Im w))
for ℍ, `sympy.integrate` for the cone, the column norm for a similarity, the Gram
matrix AᵀA for the length family). The proof shape of each Lean op is a function
of the op, except `unit_disk_verdict` and `length_family`, whose outcome the
question's point or matrix decides. A Python op's program shape is fixed by its
op; where an op has two emitters, the draw key picks one.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Constant-answer lanes: 64.10 `boundary_conversion_reject` (`undefined`, 30/30), 64.11 `degenerate_cone` (0, 21/21). An `undefined` conversion is a number in Lean, because division is total (`ignored/spec03/w-g63/lean/ev/none_rows.lean` e4). Each lane folds into the value lane of its stage, as a draw that lane's op refuses, or leaves the curriculum. | census seeds 1-400 | blocks |
| B-2 | Lanes whose answer is read off the question's surface: 64.7 `antipodal_not_unique` (the answer is `Q ≠ −P`, 69/69), 64.8 `upper_half_plane_boundary` (the sign of the written imaginary part, 55/55), 64.11 `sphere_tangent_plane` (the plane's coefficients are P's coordinates and its right side is the stated R², 85/85), 64.12 `parallel_affine` (the last row starts `0, 0`, 70/70). The sibling states a computation the answer depends on. | census seeds 1-400 | blocks |
| B-3 | 64.13 `projective_parallel_verdict`: the 48 point answers solve ax + by = c (48/48), not l·[x:y:1] = 0, the convention of 64.2 (0/48), and the question does not say which. The generator must state the convention, or follow 64.2's. | census seeds 1-400 | blocks |
| B-4 | Frames that do not state the object: 64.9 `klein_chord` `Is chord $PQ$ …` names Q only (16/47); 64.11 `cone_section_area` `Find section area at …` and 64.13 `cone_section_volume` `Use section at height …` do not state the cone (32/83, 32/97). `exclude:` drops them. | census seeds 1-400 | does not block |
| B-5 | 64.8 `upper_half_plane_distance`: a point written as a bare `i` has an unwritten 1, which no reading takes (5/42, `exclude:`). | census seeds 1-400 | does not block |
| B-6 | Instance drops by `degenerate:`: 64.11 `cone_lateral_area` at r = 0 (27/65), `sphere_area_volume` at R = 0 (4/71), `cone_section_area` at z = 0, 64.13 `cone_section_volume` at z = 0. Each answers 0 whatever else the question states. | census seeds 1-400 | does not block |
| B-7 | Lanes with 30 or fewer distinct instances among the admitted draws, which repeat their questions: 64.8 `disk_diameter_distance` (21), `disk_radial_distance` (25); 64.9 `hyperboloid_distance` (22), `klein_boundary` (26), `klein_chord` (20), `light_cone` (19); 64.11 `cone_lateral_area` (10), `cone_section_area` (14), `sphere_area_volume` (21); 64.13 `cone_section_volume` (18), `poincare_to_distance` (21). The sibling draws wider ranges. | W-G63 AFTER admission | does not block |
| B-8 | Two-label verdict lanes with a modal share of 50% or more: 64.8 `disk_boundary_reject` (`true` 57%), `orthogonal_circle_geodesic` (`true` 51%); 64.9 `hyperboloid_membership` (`true` 64%), `klein_boundary` (`true` 59%), `klein_chord` (`false` 65%), `light_cone` (`true` 50%). The sibling balances the labels. | census seeds 1-400 | does not block |
| B-9 | 64.11 `sphere_parameter_point` has a hidden choice: the question never says which angle is the polar one. The physics convention (θ from the z axis, φ around it) gives another point on 54/75 draws, so the target is not a function of the question. The frame must name the convention. | census seeds 1-400 | blocks |
| B-10 | The notation writes a thousands mark and a coordinate separator with the same comma. A bare tuple span `$(12/41,160/123)$` reads as 12/41160/123 (64.9 `klein_boundary`, seed 307; 1/33 draws), so the lane drops it (`degenerate:`). The same text inside a labelled structure `Q=(…)` reads as a pair. The generator should write the point as a labelled structure, or a space after the comma. | census seeds 1-400 | does not block |
| B-11 | 64.12 `general_circle_mobius`: a question that evaluates a Möbius map at its pole answers `∞` (1/73, `Apply the Mobius map $m(z)=(−4z+5)/(6z)$ to $z=0$.`). The lane drops a denominator cz at z = 0 (`degenerate:`); a `q`-only predicate cannot find a pole z = −d/c with d ≠ 0, which seeds 1-400 never draw. The generator should not draw z at the pole in a value lane. | census seeds 1-400 | does not block |

## 9. Conventions

- A point of the plane is `!₂[x, y]` of `EuclideanSpace ℝ (Fin 2)`; a 2×2 matrix acts by `Matrix.toEuclideanLin`, so `‖·‖` is the Euclidean norm.
- A distance in ℍ is stated as `Real.exp d = q`. Rejected: `d = Real.log q`; it holds for −q as well, so `u` cannot pin the hole.
- The solid cone is a set of `ℝ × EuclideanSpace ℝ (Fin 2)` with z first, so `Measure.prod_apply` slices it by z. Rejected: a set of `EuclideanSpace ℝ (Fin 3)`; its volume has no slice lemma in Mathlib.
- A Python distance answer stays `sympy.log(q)`, never a float.

## 10. Open questions for the maintainer

- The Poincaré disk, the Klein disk and the hyperboloid are Python because Mathlib has none of them. A ruling that a Lean definition local to the record (for example `def poincareDist`) is acceptable would move about 12 lanes to Lean; STYLE §5 does not allow a local definition today.
- 64.12 `distance_euclidean` answers one of three labels. The `affine` statement `¬ ∃ k, ∀ x, ‖A x‖ = k * ‖x‖` says the map is no similarity; it does not say it is affine (every 2×2 matrix of the draws is nonsingular, 65/65, so it is).

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G63).
- Review-only rules of STYLE §10: the faithfulness column of §2 is a reading, not a check.
