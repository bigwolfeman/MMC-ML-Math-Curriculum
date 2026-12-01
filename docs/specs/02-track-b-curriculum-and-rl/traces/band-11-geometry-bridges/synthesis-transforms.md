# Trace family: geometry.synthesis_strategy, coordinates and transformations (band 11: lines, reflections and rotations, the shoelace area, homothety, inversion, constructions, complex rotations)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-G11); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G11 (Spec 03 stage building, T-703). Date: 2026-10-08. Measured at `94d1225` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5) over the band-11 ops of
`ops/lean_geometry.py`: line intersections as solution sets, the reflections and rotations of the
plane, the shoelace area (`Orientation.areaForm`), homotheties (`AffineMap.homothety`), inversions
(`EuclideanGeometry.inversion`) and rotations in ℂ (`Complex.exp`, `Complex.arg`).

**Result.** 55 lanes. 31 `record`, 5 `beside`, 19 `none`. Admission at seeds 1-400 kernel-checks every admitted draw of every record lane on the 3070 (the numbers are in the W-G11 gate file, N4).

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 11.4 | lines in the plane | `coordinate_line_intersection_11_4` (`CoordinateLineIntersectionGenerator`) | where two lines y = a x + b meet; intercepts |
| 11.6 | reflections and rotations | `reflection_rotation_11_6` (`ReflectionRotationGenerator`) | images of a point; directed angles mod 2π; roots of unity |
| 11.7 | shoelace area | `shoelace_area_11_7` (`ShoelaceAreaGenerator`) | the area of a triangle from coordinates |
| 11.11 | homothety | `homothety_scale_11_11` (`HomothetyScaleGenerator`) | OX' = k·OX, compositions |
| 11.12 | inversion | `inversion_power_11_12` (`InversionPowerGenerator`) | OP·OP' = R² |
| 11.15 | auxiliary constructions | `auxiliary_construction_discovery_11_15` (`AuxiliaryConstructionDiscoveryGenerator`) | which construction to add (a label) |
| 11.16 | complex rotations | `complex_radian_rotation_bridge_11_16` (`ComplexRadianRotationBridgeGenerator`) | i·z, e^{it}, arguments of roots of unity |

```coverage
module: geometry/synthesis_strategy.py
stages: 11.4 11.6 11.7 11.11 11.12 11.15 11.16
stage | lane | tool | status | note
11.4 | coordinate_validation | lean | beside | the lines are not stated; one label on 47/47 draws (§8 B-2)
11.4 | intersection | lean | record | 51 answers, 52 instances, modal 4% over 53 draws
11.4 | origin_boundary_case | lean | none | constant answer (0, 0) on 47/47 draws; fold into intersection (§8 B-5)
11.4 | parallel_reject | lean | beside | one label on 56/56 draws (§8 B-1)
11.4 | same_line_infinite_reject | lean | beside | one label on 53/53 draws; the question says the lines are identical (§8 B-1)
11.4 | vertical_horizontal_intersection | lean | none | the answer is the two stated constants on 47/47 draws (§8 B-4)
11.4 | x_axis_intercept | lean | record | 25 answers, 32 instances, modal 10% over 42 draws
11.4 | y_axis_intercept | lean | beside | the intercept is printed in y = a x + b on 55/55 draws (§8 B-3)
11.6 | complex_unit_rotation | lean | none | z = 1 on 22/32 draws, so w is the stated unit; the rest are 2 instances (§8 B-4)
11.6 | directed_angle_mod_2pi | lean | record | 6 answers, 6 instances, modal 32% over 22 draws; small instance pool (§8 B-11)
11.6 | inverse_rotation | lean | record | 22 answers, 22 instances, modal 5% over 22 draws
11.6 | reflect_x | lean | record | `degenerate:` drops 1/34; 32 answers, 32 instances, modal 6% over 33 draws; the dropped draw is on the x-axis, its own image (§8 B-12)
11.6 | reflect_y | lean | record | `degenerate:` drops 7/38; 31 answers, 31 instances, modal 3% over 31 draws; the dropped draws are on the y-axis, their own image (§8 B-12)
11.6 | reflect_y_eq_x | lean | record | `degenerate:` drops 1/29; 27 answers, 27 instances, modal 7% over 28 draws; the dropped draw is on y = x, its own image (§8 B-12)
11.6 | reject_nonorigin_rotation | lean | none | a method label on 32/32 draws (§8 B-6)
11.6 | root_of_unity_trace | lean | record | 3 answers, 4 instances, modal 41% over 34 draws; small instance pool (§8 B-11); the answer is ±1 or i, printed in the question (§8 B-13)
11.6 | rotate_180 | lean | record | 30 answers, 30 instances, modal 6% over 31 draws
11.6 | rotate_270 | lean | record | 27 answers, 27 instances, modal 4% over 27 draws
11.6 | rotate_360 | lean | none | rotation by 2π returns P: the answer is printed on 35/35 draws (§8 B-4)
11.6 | rotate_90 | lean | record | 37 answers, 37 instances, modal 5% over 38 draws
11.6 | rotate_negative_90 | lean | record | 25 answers, 25 instances, modal 8% over 26 draws
11.7 | oriented_area | lean | record | 42 answers, 100 instances, modal 8% over 100 draws
11.7 | recover_height | lean | record | 23 answers, 97 instances, modal 29% over 97 draws; over 512: the height is `Metric.infDist` to the base line; the proof puts the foot on the line and bounds every other point (no Mathlib lemma gives the distance to a line)
11.7 | reject_collinear_area | lean | beside | one label on 94/94 draws (§8 B-1)
11.7 | triangle_area | lean | record | 52 answers, 109 instances, modal 13% over 109 draws
11.11 | compose_scales | lean | record | `degenerate:` drops 4/47; 16 answers, 20 instances, modal 21% over 43 draws; the dropped draws compose to scale 1, so OX'' = OX is printed (§8 B-4)
11.11 | identity_scale | lean | none | k = 1 is stated, so OX' = OX is printed on 55/55 draws (§8 B-4)
11.11 | image_distance | lean | record | `degenerate:` drops 10/53; 5 answers, 5 instances, modal 23% over 43 draws; the dropped draws map radius r to r (scale 1), so OX' = OX is printed (§8 B-4); small instance pool (§8 B-11)
11.11 | inverse_scale | lean | record | `degenerate:` drops 10/47; 5 answers, 5 instances, modal 27% over 37 draws; the dropped draws map radius 1 to 1, so the inverse scale 1 is printed (§8 B-4); small instance pool (§8 B-11); over 512: the inverse map is stated by its action on every point; the proof gets k'·k = 1 from two distinct points
11.11 | negative_orientation | lean | record | 5 answers, 6 instances, modal 34% over 53 draws; small instance pool (§8 B-11)
11.11 | preimage_distance | lean | record | `degenerate:` drops 10/56; 3 answers, 5 instances, modal 59% over 46 draws; the dropped draws map radius 1 to 1, so OX = OX' is printed (§8 B-4); modal over 50% (§8 B-10)
11.11 | reject_unmatched_centers | lean | none | a method label on 47/47 draws, one instance (§8 B-6)
11.11 | reject_zero_radius | lean | none | Lean cannot state an undefined scale: 100/0 = 0 (§8 B-7)
11.12 | fixed_point | lean | none | constant answer P'=P on 47/47 draws; fold into inside_outside_case (§8 B-8)
11.12 | image_distance | lean | record | `degenerate:` drops 7/53; 4 answers, 4 instances, modal 28% over 46 draws; the dropped draws have OP = R, a fixed point whose OP' is printed (§8 B-8); small instance pool (§8 B-11)
11.12 | inside_outside_case | lean | record | 2 answers, 9 instances, modal 66% over 47 draws; two answers, modal over 50% (§8 B-10)
11.12 | radius_from_pair | lean | record | `degenerate:` drops 6/56; 4 answers, 4 instances, modal 30% over 50 draws; the dropped draws have OP = OP', so R is printed (§8 B-8); small instance pool (§8 B-11)
11.12 | radius_variant | lean | record | 14 answers, 15 instances, modal 17% over 42 draws
11.12 | recover_preimage | lean | record | `degenerate:` drops 14/55; 4 answers, 4 instances, modal 32% over 41 draws; the dropped draws have OP' = R, a fixed point whose OP is printed (§8 B-8); small instance pool (§8 B-11)
11.12 | reject_negative_radius | lean | none | Lean's inversion takes any real radius: inversion O (−R) = inversion O R (§8 B-7)
11.12 | reject_zero_center | lean | none | Lean's inversion sends the center to itself, so a non-finite image cannot be stated (§8 B-7)
11.15 | altitude_witness | lean | none | a construction label on 53/53 draws (§8 B-6)
11.15 | angle_bisector_witness | lean | none | a construction label on 47/47 draws (§8 B-6)
11.15 | angle_chase_parallel_witness | lean | none | a construction label on 56/56 draws (§8 B-6)
11.15 | circumcircle_witness | lean | none | a construction label on 47/47 draws (§8 B-6)
11.15 | median_parallel_witness | lean | none | a construction label on 53/53 draws (§8 B-6)
11.15 | perpendicular_bisector_witness | lean | none | a construction label on 55/55 draws (§8 B-6)
11.15 | reject_unneeded_circle | lean | none | a construction label on 47/47 draws, one instance (§8 B-6)
11.15 | reject_wrong_construction | lean | none | a construction label on 42/42 draws, one instance (§8 B-6)
11.16 | complex_mul_i | lean | record | 5 answers, 5 instances, modal 25% over 79 draws; small instance pool (§8 B-11)
11.16 | complex_mul_neg_i | lean | record | 5 answers, 5 instances, modal 24% over 70 draws; small instance pool (§8 B-11)
11.16 | directed_mod_2pi | lean | record | 4 answers, 5 instances, modal 38% over 73 draws; small instance pool (§8 B-11)
11.16 | root_angle | lean | record | `degenerate:` drops 13/65; 5 answers, 10 instances, modal 25% over 52 draws; the dropped draws need a [0, 2π) range the question does not state (§8 B-9)
11.16 | root_wrap_index | lean | record | `degenerate:` drops 17/66; 4 answers, 4 instances, modal 33% over 49 draws; the dropped draws need a [0, 2π) range the question does not state (§8 B-9)
11.16 | unit_rotation_seed | lean | record | `degenerate:` drops 13/47; 3 answers, 3 instances, modal 38% over 34 draws; the dropped draws have t = 0, whose statement has no π and so no `open Real` line (L48); small instance pool (§8 B-11)
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1). Points are `EuclideanSpace ℝ (Fin 2)`, written `!₂[x, y]`; complex numbers are `ℂ`, a value `⟨re, im⟩`; matrices are `Matrix (Fin m) (Fin n) ℝ`.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1` (working tree on `94d1225`).

```text
stage 11.6  generator 0 reflection_rotation_11_6  class olympiad_data.generators.geometry.synthesis_strategy.ReflectionRotationGenerator

===== seed 1  generator 0 reflection_rotation_11_6  lane reflect_y_eq_x  tokens 93  answer '(−1, −99)'
What is the reflection of $P=(−99, −1)$ across $y=x$.
<|S|>
<|0|> given: point(P)
<|1|> goal: image(P)
<|2|> use: coordinate_transform
<|3|> $orientation_swap_across_diagonal$
<|4|> $(−99,−1)→(−1,−99)$
<|/S|>
<|A|>
(−1, −99)
<|/A|>
```

## 4. Instance and IR

- A point is `!₂[x, y]`; an image or intersection is a pair of holes. A complex value is `⟨?1, ?2⟩ : ℂ`, read from the DSL forms `i`, `−i`, `a+bi`, `a`.
- Angles are reals in radians; a degree angle is `θ * π / 180`; an angle mod 2π is `toIcoMod Real.two_pi_pos 0 θ`.
- `answer_type` is an exact real, a pair, a complex number or a label.

## 5. Tool records

**11.4 statement.** A line is its question equation in x and y; an intersection is the solution set `{(x, y) : ℝ × ℝ | … ∧ …} = {(?1, ?2)}`, proved by `ext` and `linarith`. `unique_intersection_verdict` states `∃! p : ℝ × ℝ, p ∈ {…}`: the crossing point, no common point (parallel), or two common points (the same line).

```lane
stage: 11.4
lane: intersection
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
op: line_intersection(m1, m2)
```

```record
stage: 11.4
lane: intersection
seed: 2
source: sampler
tool: lean
kind: value
tokens: 196
---
Recover the intersection of $y=−2x + 9$ and $y=1/2x − 27/2$.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℝ × ℝ | y = -2 * x + 9 ∧ y = 1 / 2 * x - 27 / 2} = {(9, -9)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor
  · rintro ⟨h1, h2⟩
    constructor <;> linarith
  · rintro ⟨rfl, rfl⟩
    norm_num
<|/tool|>
<|A|>(9, −9)<|/A|><|endoftext|>
```

```record
stage: 11.4
lane: intersection
seed: 316
source: sampler
tool: lean
kind: value
tokens: 220
---
Compute the intersection of $y=−2x − 3,000$ and $y=−1/2x − 1,500$.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℝ × ℝ | y = -2 * x - 3000 ∧ y = -(1 / 2) * x - 1500} = {(-1000, -1000)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor
  · rintro ⟨h1, h2⟩
    constructor <;> linarith
  · rintro ⟨rfl, rfl⟩
    norm_num
<|/tool|>
<|A|>(−1,000, −1,000)<|/A|><|endoftext|>
```

```lane
stage: 11.4
lane: x_axis_intercept
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
op: x_axis_intercept(m2)
```

```record
stage: 11.4
lane: x_axis_intercept
seed: 5
source: sampler
tool: lean
kind: value
tokens: 190
---
Recover the $x$-axis intercept of $y=−1/2x + 47/2$.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℝ × ℝ | y = -(1 / 2) * x + 47 / 2 ∧ y = 0} = {(47, 0)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor
  · rintro ⟨h1, h2⟩
    constructor <;> linarith
  · rintro ⟨rfl, rfl⟩
    norm_num
<|/tool|>
<|A|>(47, 0)<|/A|><|endoftext|>
```

```record
stage: 11.4
lane: x_axis_intercept
seed: 208
source: sampler
tool: lean
kind: value
tokens: 192
---
Solve for the $x$-axis intercept of $y=−1/2x − 53/2$.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℝ × ℝ | y = -(1 / 2) * x - 53 / 2 ∧ y = 0} = {(-53, 0)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor
  · rintro ⟨h1, h2⟩
    constructor <;> linarith
  · rintro ⟨rfl, rfl⟩
    norm_num
<|/tool|>
<|A|>(−53, 0)<|/A|><|endoftext|>
```

```lane
stage: 11.4
lane: coordinate_validation
tool: lean
kind: verdict
type: valid intersection => label
type: reject intersection => label
op: intersection_point_verdict(n1, n2, m2, m3)
```

```record
stage: 11.4
lane: coordinate_validation
seed: 17
source: beside
tool: lean
kind: verdict
note: §8 B-2: the old question omits the lines; the two lines are stated, and the point (−14, 100) is changed to (−14, 101)
tokens: 132
---
Point $(−14, 101)$ is proposed as the intersection of $y=2x + 128$ and $y=−1x + 86$. Calculate the coordinate check.
<|tool|>lean
import Mathlib
theorem t : ((-14 : ℝ), (101 : ℝ)) ∉ {(x, y) : ℝ × ℝ | y = 2 * x + 128 ∧ y = -1 * x + 86} := by
  norm_num
<|/tool|>
<|A|>reject intersection<|/A|><|endoftext|>
```

```lane
stage: 11.4
lane: parallel_reject
tool: lean
kind: verdict
type: unique intersection => label
type: reject unique intersection => label
op: unique_intersection_verdict(m1, m2)
```

```record
stage: 11.4
lane: parallel_reject
seed: 6
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws crossing lines; the second slope 2 is changed to 3
tokens: 182
---
Lines $y=2x − 888$ and $y=3x − 878$ are proposed to meet. Compute the intersection claim.
<|tool|>lean
import Mathlib
theorem t : ∃! p : ℝ × ℝ, p ∈ {(x, y) : ℝ × ℝ | y = 2 * x - 888 ∧ y = 3 * x - 878} := by
  refine ⟨(-10, -908), by norm_num, ?_⟩
  rintro ⟨x, y⟩ ⟨h1, h2⟩
  simp only [Prod.mk.injEq]
  constructor <;> linarith
<|/tool|>
<|A|>unique intersection<|/A|><|endoftext|>
```

```lane
stage: 11.4
lane: same_line_infinite_reject
tool: lean
kind: verdict
type: unique intersection => label
type: reject unique intersection => label
op: unique_intersection_verdict(m1, m2)
```

```record
stage: 11.4
lane: same_line_infinite_reject
seed: 158
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old question says "two identical lines", which fixes the label; the sibling writes both lines and the verdict follows from them
tokens: 202
---
Lines $y=2x − 10$ and $y=2x − 10$ are proposed to meet. Compute the intersection claim.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃! p : ℝ × ℝ, p ∈ {(x, y) : ℝ × ℝ | y = 2 * x - 10 ∧ y = 2 * x - 10} := by
  rintro ⟨p, -, h1⟩
  have h2 := h1 (0, -10) (by norm_num)
  have h3 := h1 (1, -8) (by norm_num)
  rw [← h3] at h2
  have h4 := congrArg Prod.fst h2
  norm_num at h4
<|/tool|>
<|A|>reject unique intersection<|/A|><|endoftext|>
```

```lane
stage: 11.4
lane: y_axis_intercept
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
op: y_axis_intercept(m2)
```

```record
stage: 11.4
lane: y_axis_intercept
seed: 150
source: beside
tool: lean
kind: value
note: §8 B-3: y = a x + b prints the intercept; the line y=2x + 9 is replaced by 2x + 3y = 6
tokens: 177
---
Calculate the $y$-axis intercept of $2x + 3y = 6$.
<|tool|>lean
import Mathlib
theorem t : {(x, y) : ℝ × ℝ | 2 * x + 3 * y = 6 ∧ x = 0} = {(0, 2)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor
  · rintro ⟨h1, h2⟩
    constructor <;> linarith
  · rintro ⟨rfl, rfl⟩
    norm_num
<|/tool|>
<|A|>(0, 2)<|/A|><|endoftext|>
```

**11.6 statement.** A rotation is `Orientation.rotation` of the standard orientation by the stated angle (a degree angle as `θ * π / 180`), a reflection the coordinate map; the image is the point `!₂[?1, ?2]`. A power of a root of unity z (z = i or −1 with z^n = 1) is reduced by k = n·q + r: z^k = (z^n)^q·z^r = z^r.

```lane
stage: 11.6
lane: directed_angle_mod_2pi
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 2
op: angle_sum_mod_2pi(m1, m2)
```

```record
stage: 11.6
lane: directed_angle_mod_2pi
seed: 19
source: sampler
tool: lean
kind: value
tokens: 142
---
A directed angle has start $5π/3$ and add $2π/3$. Recover $mod_2π$.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 ((5 * π / 3) + (2 * π / 3)) = π / 3 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 1, by ring⟩
<|/tool|>
<|A|>π/3<|/A|><|endoftext|>
```


```lane
stage: 11.6
lane: inverse_rotation
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
op: rotate_preimage_ccw_deg(n1, n2, n3)
```

```record
stage: 11.6
lane: inverse_rotation
seed: 20
source: sampler
tool: lean
kind: value
tokens: 211
---
Calculate the preimage of $P'=(1, 10)$ under a $90°$ counterclockwise rotation.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : (Complex.orientation.rotation ↑(90 * π / 180)).symm ⟨1, 10⟩ = ⟨10, -1⟩ := by
  rw [Complex.orientation.rotation_symm, Complex.rotation, ← Real.Angle.coe_neg, Real.Angle.toCircle_coe, Circle.coe_exp, show (-(90 * π / 180) : ℝ) = -(π / 2) by ring]
  apply Complex.ext <;> simp [Complex.exp_re, Complex.exp_im]
<|/tool|>
<|A|>(10, −1)<|/A|><|endoftext|>
```

```record
stage: 11.6
lane: inverse_rotation
seed: 219
source: sampler
tool: lean
kind: value
tokens: 224
---
Obtain the preimage of $P'=(−99, −999)$ under a $90°$ counterclockwise rotation.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : (Complex.orientation.rotation ↑(90 * π / 180)).symm ⟨-99, -999⟩ = ⟨-999, 99⟩ := by
  rw [Complex.orientation.rotation_symm, Complex.rotation, ← Real.Angle.coe_neg, Real.Angle.toCircle_coe, Circle.coe_exp, show (-(90 * π / 180) : ℝ) = -(π / 2) by ring]
  apply Complex.ext <;> simp [Complex.exp_re, Complex.exp_im]
<|/tool|>
<|A|>(−999, 99)<|/A|><|endoftext|>
```

```lane
stage: 11.6
lane: reflect_x reflect_y
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
degenerate: (search('\\$x\\$-axis', q) and search(', 0\\)', q)) or (search('\\$y\\$-axis', q) and search('\\(0, ', q))
op: search('\\$x\\$-axis', q) => reflect_x_axis(n1, n2)
op: reflect_y_axis(n1, n2)
```

```record
stage: 11.6
lane: reflect_x
seed: 2
source: sampler
tool: lean
kind: value
tokens: 285
---
Recover the reflection of $P=(9, −9)$ across the $x$-axis.
<|tool|>lean
import Mathlib
theorem t : EuclideanGeometry.reflection line[ℝ, (0 : ℂ), 1] ⟨9, -9⟩ = ⟨9, 9⟩ := by
  rw [show (⟨9, -9⟩ : ℂ) = (⟨0, -9⟩ : ℂ) +ᵥ (⟨9, 0⟩ : ℂ) by apply Complex.ext <;> norm_num]
  rw [EuclideanGeometry.reflection_orthogonal_vadd]
  · apply Complex.ext <;> norm_num
  · rw [mem_affineSpan_pair_iff_exists_lineMap_eq]
    exact ⟨9, by apply Complex.ext <;> norm_num [AffineMap.lineMap_apply]⟩
  · rw [direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]
    norm_num [Complex.inner]
<|/tool|>
<|A|>(9, 9)<|/A|><|endoftext|>
```

```record
stage: 11.6
lane: reflect_x
seed: 316
source: sampler
tool: lean
kind: value
tokens: 334
---
Compute the reflection of $P=(−1,000, −1,000)$ across the $x$-axis.
<|tool|>lean
import Mathlib
theorem t : EuclideanGeometry.reflection line[ℝ, (0 : ℂ), 1] ⟨-1000, -1000⟩ = ⟨-1000, 1000⟩ := by
  rw [show (⟨-1000, -1000⟩ : ℂ) = (⟨0, -1000⟩ : ℂ) +ᵥ (⟨-1000, 0⟩ : ℂ) by apply Complex.ext <;> norm_num]
  rw [EuclideanGeometry.reflection_orthogonal_vadd]
  · apply Complex.ext <;> norm_num
  · rw [mem_affineSpan_pair_iff_exists_lineMap_eq]
    exact ⟨-1000, by apply Complex.ext <;> norm_num [AffineMap.lineMap_apply]⟩
  · rw [direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]
    norm_num [Complex.inner]
<|/tool|>
<|A|>(−1,000, 1,000)<|/A|><|endoftext|>
```

```record
stage: 11.6
lane: reflect_y
seed: 49
source: sampler
tool: lean
kind: value
tokens: 293
---
Find the reflection of $P=(59, 1)$ across the $y$-axis.
<|tool|>lean
import Mathlib
theorem t : EuclideanGeometry.reflection line[ℝ, (0 : ℂ), Complex.I] ⟨59, 1⟩ = ⟨-59, 1⟩ := by
  rw [show (⟨59, 1⟩ : ℂ) = (⟨59, 0⟩ : ℂ) +ᵥ (⟨0, 1⟩ : ℂ) by apply Complex.ext <;> norm_num]
  rw [EuclideanGeometry.reflection_orthogonal_vadd]
  · apply Complex.ext <;> norm_num
  · rw [mem_affineSpan_pair_iff_exists_lineMap_eq]
    exact ⟨1, by apply Complex.ext <;> norm_num [AffineMap.lineMap_apply]⟩
  · rw [direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]
    norm_num [Complex.inner]
<|/tool|>
<|A|>(−59, 1)<|/A|><|endoftext|>
```

```record
stage: 11.6
lane: reflect_y
seed: 203
source: sampler
tool: lean
kind: value
tokens: 334
---
What is the reflection of $P=(−1,000, −1,000)$ across the $y$-axis.
<|tool|>lean
import Mathlib
theorem t : EuclideanGeometry.reflection line[ℝ, (0 : ℂ), Complex.I] ⟨-1000, -1000⟩ = ⟨1000, -1000⟩ := by
  rw [show (⟨-1000, -1000⟩ : ℂ) = (⟨-1000, 0⟩ : ℂ) +ᵥ (⟨0, -1000⟩ : ℂ) by apply Complex.ext <;> norm_num]
  rw [EuclideanGeometry.reflection_orthogonal_vadd]
  · apply Complex.ext <;> norm_num
  · rw [mem_affineSpan_pair_iff_exists_lineMap_eq]
    exact ⟨-1000, by apply Complex.ext <;> norm_num [AffineMap.lineMap_apply]⟩
  · rw [direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]
    norm_num [Complex.inner]
<|/tool|>
<|A|>(1,000, −1,000)<|/A|><|endoftext|>
```

```lane
stage: 11.6
lane: reflect_y_eq_x
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
degenerate: search('\\(([−-]?[\\d,]+), \\1\\)', q)
op: reflect_y_eq_x(n1, n2)
```

```record
stage: 11.6
lane: reflect_y_eq_x
seed: 1
source: sampler
tool: lean
kind: value
tokens: 309
---
What is the reflection of $P=(−99, −1)$ across $y=x$.
<|tool|>lean
import Mathlib
theorem t : EuclideanGeometry.reflection line[ℝ, (0 : ℂ), ⟨1, 1⟩] ⟨-99, -1⟩ = ⟨-1, -99⟩ := by
  rw [show (⟨-99, -1⟩ : ℂ) = (⟨-49, 49⟩ : ℂ) +ᵥ (⟨-50, -50⟩ : ℂ) by apply Complex.ext <;> norm_num]
  rw [EuclideanGeometry.reflection_orthogonal_vadd]
  · apply Complex.ext <;> norm_num
  · rw [mem_affineSpan_pair_iff_exists_lineMap_eq]
    exact ⟨-50, by apply Complex.ext <;> norm_num [AffineMap.lineMap_apply]⟩
  · rw [direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]
    norm_num [Complex.inner]
<|/tool|>
<|A|>(−1, −99)<|/A|><|endoftext|>
```

```record
stage: 11.6
lane: reflect_y_eq_x
seed: 335
source: sampler
tool: lean
kind: value
tokens: 349
---
Recover the reflection of $P=(−999, −1,000)$ across $y=x$.
<|tool|>lean
import Mathlib
theorem t : EuclideanGeometry.reflection line[ℝ, (0 : ℂ), ⟨1, 1⟩] ⟨-999, -1000⟩ = ⟨-1000, -999⟩ := by
  rw [show (⟨-999, -1000⟩ : ℂ) = (⟨1 / 2, -1 / 2⟩ : ℂ) +ᵥ (⟨-1999 / 2, -1999 / 2⟩ : ℂ) by apply Complex.ext <;> norm_num]
  rw [EuclideanGeometry.reflection_orthogonal_vadd]
  · apply Complex.ext <;> norm_num
  · rw [mem_affineSpan_pair_iff_exists_lineMap_eq]
    exact ⟨-1999 / 2, by apply Complex.ext <;> norm_num [AffineMap.lineMap_apply]⟩
  · rw [direction_affineSpan, vectorSpan_pair, Submodule.mem_orthogonal_singleton_iff_inner_right]
    norm_num [Complex.inner]
<|/tool|>
<|A|>(−1,000, −999)<|/A|><|endoftext|>
```

```lane
stage: 11.6
lane: root_of_unity_trace
tool: lean
kind: value
type: record
read: i => (0, 1)
read: −i => (0, -1)
read: $0 => ($0, 0)
hole-type: ℝ ; ℝ
op: search('root=i', q) => unit_root_power_i(n1, n2, n3, n4)
op: unit_root_power_neg_one(n1, n2, n3, n4, n5)
```

```record
stage: 11.6
lane: root_of_unity_trace
seed: 5
source: sampler
tool: lean
kind: value
tokens: 146
---
Let $root=i$ with $root^4=1$. For $n=4,k=2$, recover $root^k$.
<|tool|>lean
import Mathlib
theorem t (h1 : Complex.I ^ 4 = 1) : Complex.I ^ 2 = ⟨-1, 0⟩ := by
  rw [show (2 : ℕ) = 4 * 0 + 2 by norm_num, pow_add, pow_mul, h1, one_pow, one_mul]
  apply Complex.ext <;> simp [pow_succ]
<|/tool|>
<|A|>−1<|/A|><|endoftext|>
```

```record
stage: 11.6
lane: root_of_unity_trace
seed: 58
source: sampler
tool: lean
kind: value
tokens: 155
---
Let $root=−1$ with $root^2=1$. For $n=2,k=5$, determine $root^k$.
<|tool|>lean
import Mathlib
theorem t (h1 : (-1 : ℂ) ^ 2 = 1) : (-1 : ℂ) ^ 5 = ⟨-1, 0⟩ := by
  rw [show (5 : ℕ) = 2 * 2 + 1 by norm_num, pow_add, pow_mul, h1, one_pow, one_mul]
  apply Complex.ext <;> simp [pow_succ]
<|/tool|>
<|A|>−1<|/A|><|endoftext|>
```

```lane
stage: 11.6
lane: rotate_180
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
op: rotate_ccw_deg(n1, n2, n3)
```

```record
stage: 11.6
lane: rotate_180
seed: 7
source: sampler
tool: lean
kind: value
tokens: 173
---
Calculate the image of $P=(23, −1)$ after a $180°$ rotation about the origin.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : Complex.orientation.rotation ↑(180 * π / 180) ⟨23, -1⟩ = ⟨-23, 1⟩ := by
  rw [Complex.rotation, Real.Angle.toCircle_coe, Circle.coe_exp, show (180 * π / 180 : ℝ) = π by ring]
  apply Complex.ext <;> simp
<|/tool|>
<|A|>(−23, 1)<|/A|><|endoftext|>
```

```record
stage: 11.6
lane: rotate_180
seed: 187
source: sampler
tool: lean
kind: value
tokens: 197
---
Give the image of $P=(−1,000, 1,000)$ after a $180°$ rotation about the origin.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : Complex.orientation.rotation ↑(180 * π / 180) ⟨-1000, 1000⟩ = ⟨1000, -1000⟩ := by
  rw [Complex.rotation, Real.Angle.toCircle_coe, Circle.coe_exp, show (180 * π / 180 : ℝ) = π by ring]
  apply Complex.ext <;> simp
<|/tool|>
<|A|>(1,000, −1,000)<|/A|><|endoftext|>
```

```lane
stage: 11.6
lane: rotate_270
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
op: rotate_kpi_n(n1, n2, n3, n4)
```

```record
stage: 11.6
lane: rotate_270
seed: 25
source: sampler
tool: lean
kind: value
tokens: 204
---
What is the image of $P=(9, −999)$ after $rot=3π/2$ about the origin.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : Complex.orientation.rotation ↑(3 * π / 2) ⟨9, -999⟩ = ⟨-999, -9⟩ := by
  rw [Complex.rotation, Real.Angle.toCircle_coe, Circle.coe_exp, show (3 * π / 2 : ℝ) = π / 2 + π by ring]
  apply Complex.ext <;> simp [Complex.exp_re, Complex.exp_im, Real.cos_add_pi, Real.sin_add_pi]
<|/tool|>
<|A|>(−999, −9)<|/A|><|endoftext|>
```

```record
stage: 11.6
lane: rotate_270
seed: 248
source: sampler
tool: lean
kind: value
tokens: 221
---
Give the image of $P=(1,000, 1,000)$ after $rot=3π/2$ about the origin.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : Complex.orientation.rotation ↑(3 * π / 2) ⟨1000, 1000⟩ = ⟨1000, -1000⟩ := by
  rw [Complex.rotation, Real.Angle.toCircle_coe, Circle.coe_exp, show (3 * π / 2 : ℝ) = π / 2 + π by ring]
  apply Complex.ext <;> simp [Complex.exp_re, Complex.exp_im, Real.cos_add_pi, Real.sin_add_pi]
<|/tool|>
<|A|>(1,000, −1,000)<|/A|><|endoftext|>
```

```lane
stage: 11.6
lane: rotate_90
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
op: rotate_ccw_deg(n1, n2, n3)
```

```record
stage: 11.6
lane: rotate_90
seed: 3
source: sampler
tool: lean
kind: value
tokens: 178
---
Find the image of $P=(15, 20)$ after a $90°$ counterclockwise rotation about the origin.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : Complex.orientation.rotation ↑(90 * π / 180) ⟨15, 20⟩ = ⟨-20, 15⟩ := by
  rw [Complex.rotation, Real.Angle.toCircle_coe, Circle.coe_exp, show (90 * π / 180 : ℝ) = π / 2 by ring]
  apply Complex.ext <;> simp
<|/tool|>
<|A|>(−20, 15)<|/A|><|endoftext|>
```

```record
stage: 11.6
lane: rotate_90
seed: 298
source: sampler
tool: lean
kind: value
tokens: 188
---
Find the image of $P=(10, 1,000)$ after a $90°$ counterclockwise rotation about the origin.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : Complex.orientation.rotation ↑(90 * π / 180) ⟨10, 1000⟩ = ⟨-1000, 10⟩ := by
  rw [Complex.rotation, Real.Angle.toCircle_coe, Circle.coe_exp, show (90 * π / 180 : ℝ) = π / 2 by ring]
  apply Complex.ext <;> simp
<|/tool|>
<|A|>(−1,000, 10)<|/A|><|endoftext|>
```

```lane
stage: 11.6
lane: rotate_negative_90
tool: lean
kind: value
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℝ ; ℝ
op: rotate_cw_deg(n1, n2, n3)
```

```record
stage: 11.6
lane: rotate_negative_90
seed: 13
source: sampler
tool: lean
kind: value
tokens: 195
---
Determine the image of $P=(−9, −32)$ after a $90°$ clockwise rotation about the origin.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : Complex.orientation.rotation ↑(-(90 * π / 180)) ⟨-9, -32⟩ = ⟨-32, 9⟩ := by
  rw [Complex.rotation, Real.Angle.toCircle_coe, Circle.coe_exp, show (-(90 * π / 180) : ℝ) = -(π / 2) by ring]
  apply Complex.ext <;> simp [Complex.exp_re, Complex.exp_im]
<|/tool|>
<|A|>(−32, 9)<|/A|><|endoftext|>
```

```record
stage: 11.6
lane: rotate_negative_90
seed: 45
source: sampler
tool: lean
kind: value
tokens: 209
---
Give the image of $P=(−1,000, −99)$ after a $90°$ clockwise rotation about the origin.
<|tool|>lean
import Mathlib
open Real
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : Complex.orientation.rotation ↑(-(90 * π / 180)) ⟨-1000, -99⟩ = ⟨-99, 1000⟩ := by
  rw [Complex.rotation, Real.Angle.toCircle_coe, Circle.coe_exp, show (-(90 * π / 180) : ℝ) = -(π / 2) by ring]
  apply Complex.ext <;> simp [Complex.exp_re, Complex.exp_im]
<|/tool|>
<|A|>(−99, 1,000)<|/A|><|endoftext|>
```

**11.7 statement.** The area of a triangle is `|o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2` under the standard orientation (the shoelace formula); the oriented area drops the absolute value. `collinear_points_verdict` states `Collinear ℝ {P1, P2, P3}` or its negation.

```lane
stage: 11.7
lane: oriented_area
tool: lean
kind: value
type: expr
hole-type: ℝ
op: triangle_signed_area_coords(n1, n2, n3, n4, n5, n6)
```

```record
stage: 11.7
lane: oriented_area
seed: 1
source: sampler
tool: lean
kind: value
tokens: 195
---
Vertices $A=(−99, −1)$, $B=(1, −1)$, $C=(−99, 99)$ are listed in order. Recover the oriented (signed) area of $ABC$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : Complex.orientation.areaForm ((⟨1, -1⟩ : ℂ) - (⟨-99, -1⟩ : ℂ)) ((⟨-99, 99⟩ : ℂ) - (⟨-99, -1⟩ : ℂ)) / 2 = 5000 := by
  rw [Complex.areaForm]
  norm_num
<|/tool|>
<|A|>5,000<|/A|><|endoftext|>
```

```record
stage: 11.7
lane: oriented_area
seed: 298
source: sampler
tool: lean
kind: value
tokens: 225
---
Vertices $A=(10, 1,000)$, $B=(1,009, 1,000)$, $C=(10, 1,099)$ are listed in order. Determine the oriented (signed) area of $ABC$.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : Complex.orientation.areaForm ((⟨1009, 1000⟩ : ℂ) - (⟨10, 1000⟩ : ℂ)) ((⟨10, 1099⟩ : ℂ) - (⟨10, 1000⟩ : ℂ)) / 2 = 98901 / 2 := by
  rw [Complex.areaForm]
  norm_num
<|/tool|>
<|A|>98,901/2<|/A|><|endoftext|>
```

```lane
stage: 11.7
lane: recover_height
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 6 => triangle_height_horizontal(n1, n2, n3, n4, n5, n6)
op: triangle_height_horizontal(n1, n2, n3, n4, n5)
```

```record
stage: 11.7
lane: recover_height
seed: 5
source: sampler
tool: lean
kind: value
tokens: 904
---
If a coordinate triangle has base from $(47, 0)$ to $(57, 0)$ and area $495$, calculate its height.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ ℂ = 2)] (C : ℂ) (h1 : |Complex.orientation.areaForm ((⟨57, 0⟩ : ℂ) - (⟨47, 0⟩ : ℂ)) (C - (⟨47, 0⟩ : ℂ))| / 2 = 495) : Metric.infDist C (line[ℝ, (⟨47, 0⟩ : ℂ), (⟨57, 0⟩ : ℂ)] : Set ℂ) = 99 := by
  have h2 : Complex.orientation.areaForm ((⟨57, 0⟩ : ℂ) - (⟨47, 0⟩ : ℂ)) (C - (⟨47, 0⟩ : ℂ)) = (57 - 47) * (C.im - 0) := by
    rw [Complex.areaForm]
    simp
  have h3 : |C.im - 0| = 99 := by
    rw [h2, abs_mul] at h1
    norm_num at h1 ⊢
    linarith
  have h4 : Metric.infDist C (line[ℝ, (⟨47, 0⟩ : ℂ), (⟨57, 0⟩ : ℂ)] : Set ℂ) = |C.im - 0| := by
    apply le_antisymm
    · have h5 : (⟨C.re, 0⟩ : ℂ) ∈ line[ℝ, (⟨47, 0⟩ : ℂ), (⟨57, 0⟩ : ℂ)] := mem_affineSpan_pair_iff_exists_lineMap_eq.2 ⟨((C.re - 47) / (57 - 47) : ℝ), Complex.ext (by simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add, Complex.add_re, Complex.smul_re, Complex.sub_re, smul_eq_mul]; rw [div_mul_cancel₀ _ (by norm_num : (57 - 47 : ℝ) ≠ 0), sub_add_cancel]) (by simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add, Complex.add_im, Complex.smul_im, Complex.sub_im, smul_eq_mul]; rw [sub_self, mul_zero, zero_add])⟩
      refine (Metric.infDist_le_dist_of_mem h5).trans_eq ?_
      rw [Complex.dist_of_re_eq (z := C) (w := ⟨C.re, 0⟩) rfl, Real.dist_eq]
    · rw [Metric.le_infDist ⟨_, left_mem_affineSpan_pair ℝ _ _⟩]
      intro y h5
      obtain ⟨r, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h5
      rw [Complex.dist_eq]
      refine le_trans ?_ (Complex.abs_im_le_norm _)
      simp [AffineMap.lineMap_apply]
  rw [h4, h3]
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 11.7
lane: recover_height
seed: 187
source: sampler
tool: lean
kind: value
tokens: 1003
---
A coordinate triangle has base from $(−1,000, 1,000)$ to $(−1, 1,000)$ and area $98,901/2$. Give its height.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ ℂ = 2)] (C : ℂ) (h1 : |Complex.orientation.areaForm ((⟨-1, 1000⟩ : ℂ) - (⟨-1000, 1000⟩ : ℂ)) (C - (⟨-1000, 1000⟩ : ℂ))| / 2 = 98901 / 2) : Metric.infDist C (line[ℝ, (⟨-1000, 1000⟩ : ℂ), (⟨-1, 1000⟩ : ℂ)] : Set ℂ) = 99 := by
  have h2 : Complex.orientation.areaForm ((⟨-1, 1000⟩ : ℂ) - (⟨-1000, 1000⟩ : ℂ)) (C - (⟨-1000, 1000⟩ : ℂ)) = (-1 - (-1000)) * (C.im - 1000) := by
    rw [Complex.areaForm]
    simp
  have h3 : |C.im - 1000| = 99 := by
    rw [h2, abs_mul] at h1
    norm_num at h1 ⊢
    linarith
  have h4 : Metric.infDist C (line[ℝ, (⟨-1000, 1000⟩ : ℂ), (⟨-1, 1000⟩ : ℂ)] : Set ℂ) = |C.im - 1000| := by
    apply le_antisymm
    · have h5 : (⟨C.re, 1000⟩ : ℂ) ∈ line[ℝ, (⟨-1000, 1000⟩ : ℂ), (⟨-1, 1000⟩ : ℂ)] := mem_affineSpan_pair_iff_exists_lineMap_eq.2 ⟨((C.re - (-1000)) / (-1 - (-1000)) : ℝ), Complex.ext (by simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add, Complex.add_re, Complex.smul_re, Complex.sub_re, smul_eq_mul]; rw [div_mul_cancel₀ _ (by norm_num : (-1 - (-1000) : ℝ) ≠ 0), sub_add_cancel]) (by simp only [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add, Complex.add_im, Complex.smul_im, Complex.sub_im, smul_eq_mul]; rw [sub_self, mul_zero, zero_add])⟩
      refine (Metric.infDist_le_dist_of_mem h5).trans_eq ?_
      rw [Complex.dist_of_re_eq (z := C) (w := ⟨C.re, 1000⟩) rfl, Real.dist_eq]
    · rw [Metric.le_infDist ⟨_, left_mem_affineSpan_pair ℝ _ _⟩]
      intro y h5
      obtain ⟨r, rfl⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h5
      rw [Complex.dist_eq]
      refine le_trans ?_ (Complex.abs_im_le_norm _)
      simp [AffineMap.lineMap_apply]
  rw [h4, h3]
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```lane
stage: 11.7
lane: triangle_area
tool: lean
kind: value
type: expr
hole-type: ℝ
op: triangle_area_coords(n1, n2, n3, n4, n5, n6)
```

```record
stage: 11.7
lane: triangle_area
seed: 2
source: sampler
tool: lean
kind: value
tokens: 189
---
Triangle $ABC$ has vertices $A=(9, −9)$, $B=(1,009, −9)$, $C=(9, 44)$. Recover its area.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : |Complex.orientation.areaForm ((⟨1009, -9⟩ : ℂ) - (⟨9, -9⟩ : ℂ)) ((⟨9, 44⟩ : ℂ) - (⟨9, -9⟩ : ℂ))| / 2 = 26500 := by
  rw [Complex.areaForm]
  norm_num
<|/tool|>
<|A|>26,500<|/A|><|endoftext|>
```

```record
stage: 11.7
lane: triangle_area
seed: 178
source: sampler
tool: lean
kind: value
tokens: 220
---
Triangle $ABC$ has vertices $A=(10, 1,000)$, $B=(1,009, 1,000)$, $C=(10, 1,099)$. Obtain its area.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ ℂ = 2)] : |Complex.orientation.areaForm ((⟨1009, 1000⟩ : ℂ) - (⟨10, 1000⟩ : ℂ)) ((⟨10, 1099⟩ : ℂ) - (⟨10, 1000⟩ : ℂ))| / 2 = 98901 / 2 := by
  rw [Complex.areaForm]
  norm_num
<|/tool|>
<|A|>98,901/2<|/A|><|endoftext|>
```

```lane
stage: 11.7
lane: reject_collinear_area
tool: lean
kind: verdict
type: reject nondegenerate triangle => label
type: valid triangle => label
op: collinear_points_verdict(n1, n2, n3, n4, n5, n6)
```

```record
stage: 11.7
lane: reject_collinear_area
seed: 9
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a triangle; (998, 10) is changed to (998, 11)
tokens: 345
---
Points $(−1,000, 10)$, $(−1, 10)$, and $(998, 11)$ are proposed as a triangle. Give the area claim.
<|tool|>lean
import Mathlib
theorem t : ¬ Collinear ℝ {(!₂[-1000, 10] : EuclideanSpace ℝ (Fin 2)), !₂[-1, 10], !₂[998, 11]} := by
  intro h1
  have h2 := h1.mem_affineSpan_of_mem_of_ne (p₁ := (!₂[-1000, 10] : EuclideanSpace ℝ (Fin 2))) (p₂ := !₂[-1, 10]) (p₃ := !₂[998, 11]) (by simp) (by simp) (by simp) (fun h3 => by have h4 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) h3; norm_num at h4)
  obtain ⟨r, h3⟩ := mem_affineSpan_pair_iff_exists_lineMap_eq.1 h2
  have h4 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) h3
  norm_num [AffineMap.lineMap_apply_module] at h4
  linarith
<|/tool|>
<|A|>valid triangle<|/A|><|endoftext|>
```

**11.11 statement.** `AffineMap.homothety O k`; `dist_center_homothety` gives OX' = |k|·OX. A composition of two homotheties with one center multiplies the scales; the directed form keeps the sign of k.

```lane
stage: 11.11
lane: compose_scales
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: len(n) == 5 and n[0] * n[2] == n[1] * n[3]
op: len(n) == 5 => homothety_compose(n1, n2, n3, n4, n5)
op: len(n) == 4 => homothety_compose(n1, n2, n3, n4)
op: homothety_compose(n1, n2, n3)
```

```record
stage: 11.11
lane: compose_scales
seed: 17
source: sampler
tool: lean
kind: value
tokens: 179
---
Provided two homotheties share center $O$ with scales $2/3$ and $99/100$, and $OX=99$, calculate $OX''$.
<|tool|>lean
import Mathlib
theorem t (O X : EuclideanSpace ℝ (Fin 2)) (h1 : dist O X = 99) : dist O (AffineMap.homothety O (99 / 100 : ℝ) (AffineMap.homothety O (2 / 3 : ℝ) X)) = 3267 / 50 := by
  rw [dist_center_homothety, dist_center_homothety, h1]
  norm_num
<|/tool|>
<|A|>3,267/50<|/A|><|endoftext|>
```

```record
stage: 11.11
lane: compose_scales
seed: 92
source: sampler
tool: lean
kind: value
tokens: 195
---
A pair of homotheties centered at $O$ apply scales $99/100$ then $99/100$ to a point with $OX=100$. Calculate the final distance $OX''$.
<|tool|>lean
import Mathlib
theorem t (O X : EuclideanSpace ℝ (Fin 2)) (h1 : dist O X = 100) : dist O (AffineMap.homothety O (99 / 100 : ℝ) (AffineMap.homothety O (99 / 100 : ℝ) X)) = 9801 / 100 := by
  rw [dist_center_homothety, dist_center_homothety, h1]
  norm_num
<|/tool|>
<|A|>9,801/100<|/A|><|endoftext|>
```

```lane
stage: 11.11
lane: image_distance
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: homothety_image_distance(n1, n2, n3)
```

```record
stage: 11.11
lane: image_distance
seed: 10
source: sampler
tool: lean
kind: value
tokens: 309
---
Given a homothety centered at $O$ sends radius $99$ to radius $100$, and $OX=99$, obtain $OX'$.
<|tool|>lean
import Mathlib
theorem t (O X c Y : EuclideanSpace ℝ (Fin 2)) (k : ℝ) (h1 : dist c Y = 99) (h2 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = 100) (h3 : dist O X = 99) : dist O (AffineMap.homothety O k X) = 100 := by
  have h4 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = ‖k‖ * dist c Y := by
    rw [AffineMap.homothety_apply, AffineMap.homothety_apply, dist_vadd_cancel_right, dist_eq_norm, ← smul_sub, norm_smul, vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub]
  rw [h4, h1] at h2
  rw [dist_center_homothety, h3]
  linarith
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 11.11
lane: image_distance
seed: 113
source: sampler
tool: lean
kind: value
tokens: 321
---
A homothety at center $O$ maps radius $10$ to radius $100$. Given $OX=1,000$, determine the image distance $OX'$.
<|tool|>lean
import Mathlib
theorem t (O X c Y : EuclideanSpace ℝ (Fin 2)) (k : ℝ) (h1 : dist c Y = 10) (h2 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = 100) (h3 : dist O X = 1000) : dist O (AffineMap.homothety O k X) = 10000 := by
  have h4 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = ‖k‖ * dist c Y := by
    rw [AffineMap.homothety_apply, AffineMap.homothety_apply, dist_vadd_cancel_right, dist_eq_norm, ← smul_sub, norm_smul, vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub]
  rw [h4, h1] at h2
  rw [dist_center_homothety, h3]
  linarith
<|/tool|>
<|A|>10,000<|/A|><|endoftext|>
```

```lane
stage: 11.11
lane: inverse_scale
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: homothety_inverse_scale(n1, n2)
```

```record
stage: 11.11
lane: inverse_scale
seed: 1
source: sampler
tool: lean
kind: value
tokens: 668
---
A homothety centered at $O$ scales radius $100$ to $99$. Solve for the inverse scale factor.
<|tool|>lean
import Mathlib
theorem t (O c Y : EuclideanSpace ℝ (Fin 2)) (k k' : ℝ) (h1 : dist c Y = 100) (h2 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = 99) (h3 : ∀ P : EuclideanSpace ℝ (Fin 2), AffineMap.homothety O k' (AffineMap.homothety O k P) = P) : ‖k'‖ = 100 / 99 := by
  have h4 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = ‖k‖ * dist c Y := by
    rw [AffineMap.homothety_apply, AffineMap.homothety_apply, dist_vadd_cancel_right, dist_eq_norm, ← smul_sub, norm_smul, vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub]
  rw [h4, h1] at h2
  have h5 : ∀ P : EuclideanSpace ℝ (Fin 2), (k' * k - 1) • (P -ᵥ O) = 0 := fun (P : EuclideanSpace ℝ (Fin 2)) => by
    have h6 := h3 P
    rw [← AffineMap.homothety_mul_apply, AffineMap.homothety_apply] at h6
    rw [sub_smul, one_smul, sub_eq_zero]
    exact ((eq_vadd_iff_vsub_eq _ _ _).1 h6.symm).symm
  have h7 : k' * k = 1 := by
    by_contra h8
    have h9 := (smul_eq_zero.1 (h5 c)).resolve_left (sub_ne_zero.2 h8)
    have h10 := (smul_eq_zero.1 (h5 Y)).resolve_left (sub_ne_zero.2 h8)
    rw [vsub_eq_zero_iff_eq] at h9 h10
    rw [h9, h10, dist_self] at h1
    norm_num at h1
  have h11 : ‖k'‖ * ‖k‖ = 1 := by rw [← norm_mul, h7, norm_one]
  have h12 : ‖k‖ = 99 / 100 := by linarith
  rw [h12] at h11
  linarith
<|/tool|>
<|A|>100/99<|/A|><|endoftext|>
```

```record
stage: 11.11
lane: inverse_scale
seed: 21
source: sampler
tool: lean
kind: value
tokens: 671
---
A homothety at center $O$ maps radius $99$ into radius $100$. Compute the scale factor of the inverse map.
<|tool|>lean
import Mathlib
theorem t (O c Y : EuclideanSpace ℝ (Fin 2)) (k k' : ℝ) (h1 : dist c Y = 99) (h2 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = 100) (h3 : ∀ P : EuclideanSpace ℝ (Fin 2), AffineMap.homothety O k' (AffineMap.homothety O k P) = P) : ‖k'‖ = 99 / 100 := by
  have h4 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = ‖k‖ * dist c Y := by
    rw [AffineMap.homothety_apply, AffineMap.homothety_apply, dist_vadd_cancel_right, dist_eq_norm, ← smul_sub, norm_smul, vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub]
  rw [h4, h1] at h2
  have h5 : ∀ P : EuclideanSpace ℝ (Fin 2), (k' * k - 1) • (P -ᵥ O) = 0 := fun (P : EuclideanSpace ℝ (Fin 2)) => by
    have h6 := h3 P
    rw [← AffineMap.homothety_mul_apply, AffineMap.homothety_apply] at h6
    rw [sub_smul, one_smul, sub_eq_zero]
    exact ((eq_vadd_iff_vsub_eq _ _ _).1 h6.symm).symm
  have h7 : k' * k = 1 := by
    by_contra h8
    have h9 := (smul_eq_zero.1 (h5 c)).resolve_left (sub_ne_zero.2 h8)
    have h10 := (smul_eq_zero.1 (h5 Y)).resolve_left (sub_ne_zero.2 h8)
    rw [vsub_eq_zero_iff_eq] at h9 h10
    rw [h9, h10, dist_self] at h1
    norm_num at h1
  have h11 : ‖k'‖ * ‖k‖ = 1 := by rw [← norm_mul, h7, norm_one]
  have h12 : ‖k‖ = 100 / 99 := by linarith
  rw [h12] at h11
  linarith
<|/tool|>
<|A|>99/100<|/A|><|endoftext|>
```

```lane
stage: 11.11
lane: negative_orientation
tool: lean
kind: value
type: expr
hole-type: ℝ
op: len(n) == 3 => homothety_directed(n1, n2, n3)
op: homothety_directed(n1, n2)
```

```record
stage: 11.11
lane: negative_orientation
seed: 3
source: sampler
tool: lean
kind: value
tokens: 156
---
A homothety at $O$ with negative scale $-99/100$ acts on a point with directed $OX=100$. Find the directed result $OX'$.
<|tool|>lean
import Mathlib
theorem t (O X : ℝ) (h1 : X - O = 100) : AffineMap.homothety O (-99 / 100 : ℝ) X - O = -99 := by
  rw [AffineMap.homothety_apply, vsub_eq_sub, vadd_eq_add, smul_eq_mul, h1]
  ring
<|/tool|>
<|A|>−99<|/A|><|endoftext|>
```

```record
stage: 11.11
lane: negative_orientation
seed: 273
source: sampler
tool: lean
kind: value
tokens: 158
---
A homothety at $O$ with negative scale $-10$ acts on a point with directed $OX=1,000$. What is the directed result $OX'$.
<|tool|>lean
import Mathlib
theorem t (O X : ℝ) (h1 : X - O = 1000) : AffineMap.homothety O (-10 : ℝ) X - O = -10000 := by
  rw [AffineMap.homothety_apply, vsub_eq_sub, vadd_eq_add, smul_eq_mul, h1]
  ring
<|/tool|>
<|A|>−10,000<|/A|><|endoftext|>
```

```lane
stage: 11.11
lane: preimage_distance
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: homothety_preimage_distance(n1, n2, n3)
```

```record
stage: 11.11
lane: preimage_distance
seed: 6
source: sampler
tool: lean
kind: value
tokens: 342
---
Given a homothety centered at $O$ sends radius $99$ to radius $100$, and the image distance is $OX'=100$, calculate the original distance $OX$.
<|tool|>lean
import Mathlib
theorem t (O X c Y : EuclideanSpace ℝ (Fin 2)) (k : ℝ) (h1 : dist c Y = 99) (h2 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = 100) (h3 : dist O (AffineMap.homothety O k X) = 100) : dist O X = 99 := by
  have h4 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = ‖k‖ * dist c Y := by
    rw [AffineMap.homothety_apply, AffineMap.homothety_apply, dist_vadd_cancel_right, dist_eq_norm, ← smul_sub, norm_smul, vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub]
  rw [h4, h1] at h2
  have h5 : ‖k‖ = 100 / 99 := by linarith
  rw [dist_center_homothety, h5] at h3
  linarith
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```record
stage: 11.11
lane: preimage_distance
seed: 370
source: sampler
tool: lean
kind: value
tokens: 348
---
Given a homothety centered at $O$ sends radius $10$ to radius $100$, and the image distance is $OX'=10,000$, solve for the original distance $OX$.
<|tool|>lean
import Mathlib
theorem t (O X c Y : EuclideanSpace ℝ (Fin 2)) (k : ℝ) (h1 : dist c Y = 10) (h2 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = 100) (h3 : dist O (AffineMap.homothety O k X) = 10000) : dist O X = 1000 := by
  have h4 : dist (AffineMap.homothety O k c) (AffineMap.homothety O k Y) = ‖k‖ * dist c Y := by
    rw [AffineMap.homothety_apply, AffineMap.homothety_apply, dist_vadd_cancel_right, dist_eq_norm, ← smul_sub, norm_smul, vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub]
  rw [h4, h1] at h2
  have h5 : ‖k‖ = 10 := by linarith
  rw [dist_center_homothety, h5] at h3
  linarith
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

**11.12 statement.** `EuclideanGeometry.inversion O R`; `EuclideanGeometry.dist_center_inversion` gives OP' = R²/OP. `inversion_location` states three outcomes, each its own statement: `R < dist O P'` (outside), `dist O P' < R` (inside), `inversion O R P = P` (fixed, `EuclideanGeometry.inversion_of_mem_sphere`); the other two outcomes are refuted beside `t`.

```lane
stage: 11.12
lane: image_distance
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: inversion_image_distance(n1, n2)
```

```record
stage: 11.12
lane: image_distance
seed: 2
source: sampler
tool: lean
kind: value
tokens: 117
---
An inversion centered at $O$ has radius $R=10$. If $OP=4$, obtain $OP'$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O P = 4) : dist O (EuclideanGeometry.inversion O 10 P) = 25 := by
  rw [EuclideanGeometry.dist_center_inversion, h1]
  norm_num
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 11.12
lane: image_distance
seed: 198
source: sampler
tool: lean
kind: value
tokens: 138
---
An inversion at center $O$ with radius $R=1,000$ acts on a point where $OP=100$. Recover $OP'$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O P = 100) : dist O (EuclideanGeometry.inversion O 1000 P) = 10000 := by
  rw [EuclideanGeometry.dist_center_inversion, h1]
  norm_num
<|/tool|>
<|A|>10,000<|/A|><|endoftext|>
```

```lane
stage: 11.12
lane: inside_outside_case
tool: lean
kind: verdict
type: P' is outside => label
type: P' is inside => label
type: P' is fixed => label
op: search('^Point', q) => inversion_location(n2, n1)
op: inversion_location(n1, n2)
```

```record
stage: 11.12
lane: inside_outside_case
seed: 17
source: sampler
tool: lean
kind: verdict
tokens: 135
---
Provided an inversion has radius $100$ and point $P$ satisfies $OP=25$, calculate whether $P'$ lands inside, outside, or on the circle.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O P = 25) : 100 < dist O (EuclideanGeometry.inversion O 100 P) := by
  rw [EuclideanGeometry.dist_center_inversion, h1]
  norm_num
<|/tool|>
<|A|>P' is outside<|/A|><|endoftext|>
```

```record
stage: 11.12
lane: inside_outside_case
seed: 349
source: sampler
tool: lean
kind: verdict
tokens: 141
---
Given that an inversion has radius $1,000$ and point $P$ satisfies $OP=100$, recover whether $P'$ lands inside, outside, or on the circle.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O P = 100) : 1000 < dist O (EuclideanGeometry.inversion O 1000 P) := by
  rw [EuclideanGeometry.dist_center_inversion, h1]
  norm_num
<|/tool|>
<|A|>P' is outside<|/A|><|endoftext|>
```

```lane
stage: 11.12
lane: radius_from_pair
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: inversion_radius(n1, n2)
```

```record
stage: 11.12
lane: radius_from_pair
seed: 14
source: sampler
tool: lean
kind: value
tokens: 217
---
An inversion centered at $O$ sends $P$ to $P'$, where $OP=100$ and $OP'=10,000$. Find its radius $R$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (R : ℝ) (h1 : 0 < R) (h2 : dist O P = 100) (h3 : dist O (EuclideanGeometry.inversion O R P) = 10000) : R = 1000 := by
  rw [EuclideanGeometry.dist_center_inversion, h2] at h3
  have h4 : R ^ 2 = 1000 ^ 2 := by linarith
  exact (pow_left_inj₀ h1.le (by norm_num) two_ne_zero).1 h4
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```record
stage: 11.12
lane: radius_from_pair
seed: 168
source: sampler
tool: lean
kind: value
tokens: 219
---
Suppose an inversion centered at $O$ maps $P$ to $P'$ with $OP=100$ and $OP'=10,000$, solve for the radius $R$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (R : ℝ) (h1 : 0 < R) (h2 : dist O P = 100) (h3 : dist O (EuclideanGeometry.inversion O R P) = 10000) : R = 1000 := by
  rw [EuclideanGeometry.dist_center_inversion, h2] at h3
  have h4 : R ^ 2 = 1000 ^ 2 := by linarith
  exact (pow_left_inj₀ h1.le (by norm_num) two_ne_zero).1 h4
<|/tool|>
<|A|>1,000<|/A|><|endoftext|>
```

```lane
stage: 11.12
lane: radius_variant
tool: lean
kind: value
type: expr
hole-type: ℝ
op: inversion_image_distance(n1, n2)
```

```record
stage: 11.12
lane: radius_variant
seed: 5
source: sampler
tool: lean
kind: value
tokens: 113
---
For inversion radius $R=20$ and $OP=100$, find $OP'$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O P = 100) : dist O (EuclideanGeometry.inversion O 20 P) = 4 := by
  rw [EuclideanGeometry.dist_center_inversion, h1]
  norm_num
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 11.12
lane: radius_variant
seed: 73
source: sampler
tool: lean
kind: value
tokens: 132
---
Given an inversion has radius $R=1,000$ and $OP=10$, compute the image distance $OP'$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O P = 10) : dist O (EuclideanGeometry.inversion O 1000 P) = 100000 := by
  rw [EuclideanGeometry.dist_center_inversion, h1]
  norm_num
<|/tool|>
<|A|>100,000<|/A|><|endoftext|>
```

```lane
stage: 11.12
lane: recover_preimage
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == n[1]
op: inversion_preimage_distance(n1, n2)
```

```record
stage: 11.12
lane: recover_preimage
seed: 7
source: sampler
tool: lean
kind: value
tokens: 174
---
Given an inversion has radius $R=30$ and the image distance is $OP'=100$, recover the original distance $OP$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O (EuclideanGeometry.inversion O 30 P) = 100) : dist O P = 9 := by
  rw [EuclideanGeometry.dist_center_inversion] at h1
  have h2 : dist O P ≠ 0 := fun h3 => by rw [h3, div_zero] at h1; norm_num at h1
  rw [div_eq_iff h2] at h1
  linarith
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 11.12
lane: recover_preimage
seed: 71
source: sampler
tool: lean
kind: value
tokens: 189
---
An inversion of radius $R=1,000$ sends a point to image distance $OP'=10,000$. Obtain the preimage distance $OP$.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O (EuclideanGeometry.inversion O 1000 P) = 10000) : dist O P = 100 := by
  rw [EuclideanGeometry.dist_center_inversion] at h1
  have h2 : dist O P ≠ 0 := fun h3 => by rw [h3, div_zero] at h1; norm_num at h1
  rw [div_eq_iff h2] at h1
  linarith
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

**11.16 statement.** Multiplying by i or −i rotates by ±π/2 (`Complex.ext`); e^{it} is `Complex.exp (↑t * Complex.I)` (`Complex.exp_mul_I`); an angle mod 2π is `toIcoMod Real.two_pi_pos 0`; the argument of a root of unity is `Complex.arg` (principal, in (−π, π]).

```lane
stage: 11.16
lane: complex_mul_i
tool: lean
kind: value
type: record
read: i => (0, 1)
read: -i => (0, -1)
read: $0+$1i => ($0, $1)
read: $0-$1i => ($0, -$1)
read: $0 => ($0, 0)
hole-type: ℝ ; ℝ
op: complex_times_i(m2)
```

```record
stage: 11.16
lane: complex_mul_i
seed: 2
source: sampler
tool: lean
kind: value
tokens: 65
---
Recover $iz$ for $z=1$.
<|tool|>lean
import Mathlib
theorem t : Complex.I * (1 : ℂ) = ⟨0, 1⟩ := by
  apply Complex.ext <;> simp
<|/tool|>
<|A|>i<|/A|><|endoftext|>
```

```record
stage: 11.16
lane: complex_mul_i
seed: 89
source: sampler
tool: lean
kind: value
tokens: 92
---
Obtain $iz$ for $z=99+100i$.
<|tool|>lean
import Mathlib
theorem t : Complex.I * (99 + 100 * Complex.I : ℂ) = ⟨-100, 99⟩ := by
  apply Complex.ext <;> simp
<|/tool|>
<|A|>−100+99i<|/A|><|endoftext|>
```

```lane
stage: 11.16
lane: complex_mul_neg_i
tool: lean
kind: value
type: record
read: i => (0, 1)
read: -i => (0, -1)
read: $0+$1i => ($0, $1)
read: $0-$1i => ($0, -$1)
read: $0 => ($0, 0)
hole-type: ℝ ; ℝ
op: complex_times_neg_i(m2)
```

```record
stage: 11.16
lane: complex_mul_neg_i
seed: 1
source: sampler
tool: lean
kind: value
tokens: 92
---
What is $−iz$ for $z=99+100i$.
<|tool|>lean
import Mathlib
theorem t : -Complex.I * (99 + 100 * Complex.I : ℂ) = ⟨100, -99⟩ := by
  apply Complex.ext <;> simp
<|/tool|>
<|A|>100−99i<|/A|><|endoftext|>
```


```lane
stage: 11.16
lane: directed_mod_2pi
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 2
op: angle_mod_2pi(m3)
```

```record
stage: 11.16
lane: directed_mod_2pi
seed: 5
source: sampler
tool: lean
kind: value
tokens: 128
---
Find $u$ mod $2π$ for directed angle $t=17π/4$.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (17 * π / 4) = π / 4 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 2, by ring⟩
<|/tool|>
<|A|>π/4<|/A|><|endoftext|>
```

```record
stage: 11.16
lane: directed_mod_2pi
seed: 122
source: sampler
tool: lean
kind: value
tokens: 131
---
Recover $u$ mod $2π$ for directed angle $t=−π/6$.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (-π / 6) = 11 * π / 6 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, -1, by ring⟩
<|/tool|>
<|A|>11π/6<|/A|><|endoftext|>
```

```lane
stage: 11.16
lane: root_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: (search('^Let', q) and 2 * n[0] > n[1]) or (not search('^Let', q) and 2 * n[1] > n[0])
op: search('^Let', q) => root_unity_arg(n2, n1)
op: root_unity_arg(n1, n2)
```

```record
stage: 11.16
lane: root_angle
seed: 7
source: sampler
tool: lean
kind: value
tokens: 151
---
For the $n=4$ roots of unity, calculate the argument $arg(w_k)$ of the $k=1$ root.
<|tool|>lean
import Mathlib
open Real
theorem t : Complex.arg (Complex.exp (↑(2 * π * 1 / 4) * Complex.I)) = π / 2 := by
  rw [Complex.arg_exp_mul_I, toIocMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 0, by ring⟩
<|/tool|>
<|A|>π/2<|/A|><|endoftext|>
```

```record
stage: 11.16
lane: root_angle
seed: 52
source: sampler
tool: lean
kind: value
tokens: 158
---
Let $w_k$ be the $k=1$ of the $n=3$ roots of unity. Determine $arg(w_k)$.
<|tool|>lean
import Mathlib
open Real
theorem t : Complex.arg (Complex.exp (↑(2 * π * 1 / 3) * Complex.I)) = 2 * π / 3 := by
  rw [Complex.arg_exp_mul_I, toIocMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 0, by ring⟩
<|/tool|>
<|A|>2π/3<|/A|><|endoftext|>
```

```lane
stage: 11.16
lane: root_wrap_index
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: 2 * (n[1] % n[0]) > n[0]
op: root_unity_arg(n1, n2)
```

```record
stage: 11.16
lane: root_wrap_index
seed: 12
source: sampler
tool: lean
kind: value
tokens: 150
---
With $n=6$ and wrapped index $k=8$, recover the argument $arg(w_k)$.
<|tool|>lean
import Mathlib
open Real
theorem t : Complex.arg (Complex.exp (↑(2 * π * 8 / 6) * Complex.I)) = 2 * π / 3 := by
  rw [Complex.arg_exp_mul_I, toIocMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 1, by ring⟩
<|/tool|>
<|A|>2π/3<|/A|><|endoftext|>
```

```record
stage: 11.16
lane: root_wrap_index
seed: 265
source: sampler
tool: lean
kind: value
tokens: 159
---
Among the $n=8$ roots of unity, index $k=11$ wraps past $n$. Recover $arg(w_k)$.
<|tool|>lean
import Mathlib
open Real
theorem t : Complex.arg (Complex.exp (↑(2 * π * 11 / 8) * Complex.I)) = 3 * π / 4 := by
  rw [Complex.arg_exp_mul_I, toIocMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 1, by ring⟩
<|/tool|>
<|A|>3π/4<|/A|><|endoftext|>
```

```lane
stage: 11.16
lane: unit_rotation_seed
tool: lean
kind: value
type: record
read: i => (0, 1)
read: -i => (0, -1)
read: $0 => ($0, 0)
hole-type: ℝ ; ℝ
degenerate: search('t=0\\$', q)
op: exp_i_angle(m2)
```

```record
stage: 11.16
lane: unit_rotation_seed
seed: 20
source: sampler
tool: lean
kind: value
tokens: 128
---
Obtain $e^{it}$ for $t=π/2$.
<|tool|>lean
import Mathlib
open Real
theorem t : Complex.exp (↑(π / 2) * Complex.I) = ⟨0, 1⟩ := by
  rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin, Real.cos_pi_div_two, Real.sin_pi_div_two]
  apply Complex.ext <;> simp
<|/tool|>
<|A|>i<|/A|><|endoftext|>
```

```record
stage: 11.16
lane: unit_rotation_seed
seed: 24
source: sampler
tool: lean
kind: value
tokens: 171
---
Obtain $e^{it}$ for $t=3π/2$.
<|tool|>lean
import Mathlib
open Real
theorem t : Complex.exp (↑(3 * π / 2) * Complex.I) = ⟨0, -1⟩ := by
  rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin, show (3 * π / 2 : ℝ) = π / 2 + π by ring, Real.cos_add_pi, Real.cos_pi_div_two, Real.sin_add_pi, Real.sin_pi_div_two]
  apply Complex.ext <;> simp
<|/tool|>
<|A|>−i<|/A|><|endoftext|>
```

## 6. Contract check

Each op reads the question's numbers or spans in order; the op lines pick the op by the question's wording (the axis
named, the angle form). No lane has a hidden choice: a range for an angle is in the statement (`toIcoMod`) only where
the question states it, and draws that need an unstated range are dropped (§8 B-9).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Single-label verdict lanes: 11.4 `parallel_reject` (56/56) and `same_line_infinite_reject` (53/53, the question says the lines are identical), 11.7 `reject_collinear_area` (94/94). The sibling draws crossing, parallel and identical lines, or collinear and non-collinear points, under one template; `unique_intersection_verdict` and `collinear_points_verdict` state every outcome. | census seeds 1-400; W-G11 harness: every census draw and the exemplars kernel-checked | blocks |
| B-2 | 11.4 `coordinate_validation` proposes a point as "the intersection of two lines" and never states the lines (47/47, one label): the question omits the fact the check needs. The sibling states both lines; `intersection_point_verdict` checks the point against them. | census seeds 1-400 | blocks |
| B-3 | 11.4 `y_axis_intercept` writes every line as y = a x + b, so the intercept (0, b) is printed in the question (55/55). The sibling writes the line as a x + b y = c; `y_axis_intercept` reads any linear form. | census seeds 1-400 (the answer's y equals the printed constant on 55/55) | blocks |
| B-4 | Copies: 11.4 `vertical_horizontal_intersection` (x = a and y = b give (a, b), 47/47), 11.6 `rotate_360` (rotation by 2π returns P, 35/35), 11.11 `identity_scale` (k = 1 stated, OX' = OX, 55/55), 11.6 `complex_unit_rotation` (z = 1 on 22/32, so w is the stated unit; the other 10 draws are 2 instances). No sibling of these questions has an answer that is not printed. | census seeds 1-400 | blocks |
| B-5 | 11.4 `origin_boundary_case` answers (0, 0) on 47/47 draws (two lines through the origin, 2 instances). The instances belong to `intersection`. | census seeds 1-400 | blocks |
| B-6 | Label lanes: 11.6 `reject_nonorigin_rotation` (32/32), 11.11 `reject_unmatched_centers` (47/47), and every 11.15 lane (a construction name, 42-56 draws each). No Lean statement pins a method or construction name (STYLE §6.2). | census seeds 1-400 | blocks |
| B-7 | Lean's functions are total, so "undefined" and "not admissible" cannot be stated: 11.11 `reject_zero_radius` (the scale 100/0 is 0), 11.12 `reject_zero_center` (`inversion O R O = O`, `EuclideanGeometry.inversion_self`) and `reject_negative_radius` (`inversion O (−R) = inversion O R`). | lean/p/none_evidence.lean N4, N5, N6 prove these (errors=0 on those lines) | blocks |
| B-8 | 11.12 `fixed_point` answers P'=P on 47/47 draws (OP = R stated). Its instances belong to `inside_outside_case`, whose template asks inside, outside or fixed. | census seeds 1-400 | blocks |
| B-9 | 11.16 `root_angle` (13/65) and `root_wrap_index` (17/66) answer an angle in [0, 2π) (5π/3, 9π/5) where the question asks for the argument without a range; the principal argument is in (−π, π]. Dropped by `degenerate:`; the sibling states the range. | census seeds 1-400; the op refuses those draws | does not block |
| B-10 | 11.12 `inside_outside_case` never draws OP > R (two answers, modal 66%); 11.11 `preimage_distance` modal 59% after its `degenerate:` drop (3 answers). The sibling draws all three cases and more scales. | census seeds 1-400 | does not block |
| B-11 | Small instance pools (D-83): 11.6 `root_of_unity_trace` (4 instances), `directed_angle_mod_2pi` (6), 11.11 and 11.12 lanes (3-15), 11.16 lanes (4-10). The sibling draws more instances. | census seeds 1-400 | does not block |
| B-12 | Query-bank grammar ("Compute the rule.", "Give the boundary intersection", 11.6 "A directed angle has start $5π/3$ and add $2π/3$. Recover $mod_2π$.") and 11.6 `reflect_*`/`rotate_*` draws that print P on an axis (dropped by `degenerate:` where the image is P itself). | census seeds 1-400 | does not block |
| B-13 | Kept coincidences: the computed answer equals a printed number. 11.7 `recover_height` 12/97 (the height equals a printed coordinate), 11.6 `root_of_unity_trace` 14/34 (the answers ±1 and i are the root or the 1 of root^n = 1), 11.11 `image_distance` and `preimage_distance` (99 → 100 with OX = 99 gives OX' = 100, a printed radius). The value is computed; the sibling draws more instances. | AFTER admission seeds 1-400, compare_admission.py leak column, hand-read | does not block |

## 9. Conventions

- A reflection or rotation answer is a point, `!₂[?1, ?2]`, not a complex number, except in 11.16 where the question writes complex numbers.
- An inversion outcome is one of three statements (outside, inside, fixed); the other two are refuted beside `t` (`r1`, `r2`).

## 10. Open questions for the maintainer

- Small instance pools and modal shares over 50% (§8 B-10, B-11) are kept as records and reported.

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G11).
- Lean: every admitted draw's record and its `u`/`ht` (and `w`, `r1`, `r2` where the op writes them) were checked on the 3070 by admission; the beside records were checked by the linter's Lean pass and by the W-G11 harness.
- Review-only rules of STYLE §10: that each statement says what the question says (the faithfulness of a hypothesis such as `Wbtw ℝ A G M` for "G lies on median AM") is read by a reviewer, not checked.
- No sibling generator exists for any `beside` row; each beside record is a design exemplar (STYLE §6.3).
