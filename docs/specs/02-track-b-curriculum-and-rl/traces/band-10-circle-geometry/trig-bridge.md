# Trace family: geometry.trig_bridge (band 10: trig function values, trig in geometry)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-G10); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G10 (Spec 03 stage building, T-703). Date: 2026-10-08. Measured at `a5a25a8` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5) over the
trig ops of `ops/lean_geometry.py` (exact values, `toIcoMod`, inverse values on
a stated interval) and its triangle ops (law of sines, chord, right triangle,
area as `|o.areaForm …| / 2`).

**Result.** 23 lanes. 15 `record`, 1 `beside`, 7 `none`.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 10.12 | trig function density | `trig_function_density_10_12` (`TrigFunctionDensityGenerator`) | values of sin, cos, tan, the inverse functions and coterminal angles, many templates per lane |
| 10.13 | trig geometry applications | `trig_geometry_applications_10_13` (`TrigGeometryApplicationsGenerator`) | arc, sector, chord, slope and triangle quantities from an angle |

```coverage
module: geometry/trig_bridge.py
stage | lane | tool | status | note
10.12 | cos_pi_axis | lean | record | 2 answers (−1, 1), modal 55% (§8 B-5)
10.12 | coterminal_negative | lean | record | 3 answers, modal 41%
10.12 | degree_radian_value | lean | record | `degenerate:` drops the angle 0°, where sin is 0 (6/28, §8 B-7); 3 answers, modal 41%
10.12 | inverse_arccos_range | lean | record | `degenerate:` drops `arccos(1)` (6/31, §8 B-6) and `cos(t)=1` (2/31, §8 B-7); 2 answers, modal 57% (§8 B-5)
10.12 | inverse_arcsin_range | lean | record | `degenerate:` drops `sin^{-1}(0)` (11/36, §8 B-6) and `sin(t)=0` (4/36, §8 B-7; 15/36 in all); 2 answers, modal 52% (§8 B-5)
10.12 | tan_defined_ratio | lean | record | `degenerate:` drops the angle 0, where tan is 0 (12/32, §8 B-7); 2 answers, modal 65% (§8 B-5)
10.12 | sin_zero_axis | lean | none | constant answer 0 on 38/38 draws (sin of 0, π, 2π); fold into cos_pi_axis (§8 B-1)
10.12 | coterminal_full_turn | lean | none | constant answer 0 on 38/38 draws (2π, 4π mod 2π); fold into coterminal_negative (§8 B-1)
10.12 | identity_unit_circle | lean | none | constant answer 1 on 35/35 draws: `sin² t + cos² t = 1` for every t (`Real.sin_sq_add_cos_sq`, lean/ev/none_rows.lean) (§8 B-1)
10.12 | identity_tan_sec | lean | none | constant label `true` on 38/38 draws; with Mathlib's total `tan`, `1 + tan² t = 1 / cos² t` is false at π/2 (lean/ev/none_rows.lean `e3`), so the general identity has no faithful statement and the instance is a constant (§8 B-1, B-2)
10.12 | tan_undefined_pi_half | lean | none | cannot state: the answer `undefined` (43/43) has no statement, because Mathlib's `Real.tan` is total and `Real.tan (π / 2) = 0` (`Real.tan_pi_div_two`; lean/ev/none_rows.lean `e1`, `e2` for 3π/2) (§8 B-2)
10.13 | angle_between_lines | lean | record | 2 answers, modal 70% (§8 B-5)
10.13 | arc_length_full_turn | lean | record | 3 answers, modal 40%
10.13 | chord_length | lean | record | 2 answers, modal 52% (§8 B-5)
10.13 | law_sines_radian | lean | beside | two instances; A = B (a=6, A=B=π/6) answers the given a=6 on 17/36 draws and is dropped by `degenerate:` (§8 B-7); the rest answer 10 on 19/19 draws, a constant (§8 B-8)
10.13 | right_triangle_exact | lean | record | 2 answers, modal 52% (§8 B-5)
10.13 | sector_area_radian | lean | record | 3 answers, modal 43%
10.13 | slope_angle_defined | lean | record | `degenerate:` drops the angle 0, where the slope is 0 (7/31, §8 B-7); 2 answers, modal 62% (§8 B-5)
10.13 | triangle_area_degree_convert | lean | record | 2 answers, modal 55% (§8 B-5)
10.13 | triangle_area_radian | lean | record | 2 answers, modal 51% (§8 B-5)
10.13 | arc_length_zero | lean | none | constant answer 0 on 39/39 draws (zero angle); fold into arc_length_full_turn (§8 B-1)
10.13 | slope_angle_vertical | lean | none | cannot state: the answer `undefined` (35/35) has no statement, as tan_undefined_pi_half (§8 B-2)
10.13 | reject_degenerate_triangle | lean | beside | one label on 24/24 draws, two instances (4, 7, 0 and 5, 9, π) (§8 B-3); over 512: the accept polarity builds the triangle on the unit circle and proves it is not collinear through the sign of an oriented angle; Mathlib has no lemma that two sides and an included angle strictly between 0 and π form a triangle
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1).

**Mathlib faithfulness, per lane.**

| lane | statement | faithful? |
|---|---|---|
| cos_pi_axis, degree_radian_value | `Real.cos Real.pi = -1`, `Real.sin (30 * Real.pi / 180) = 1 / 2` | yes (a degree is the factor `π / 180`) |
| tan_defined_ratio, slope_angle_defined | `Real.tan (7 * Real.pi / 6) = √3 / 3` | yes at the drawn angles: all have `cos t ≠ 0`. Mathlib's `tan` is total, so the same statement at π/2 would be a junk value (`tan_undefined_pi_half` is `none`) |
| coterminal_negative | `toIcoMod Real.two_pi_pos 0 (-π / 6) = 11 * π / 6` | yes |
| inverse_arccos_range, inverse_arcsin_range | `{t \| Real.cos t = 0 ∧ 0 ≤ t ∧ t ≤ π} = {π / 2}` | yes: the solution set on the principal range, which is what `arccos`/`sin⁻¹` names |
| chord_length | `dist O A = r`, `dist O B = r`, `∠ A O B = t` ⊢ `dist A B = c` | yes |
| law_sines_radian | `dist B C = a`, `∠ B A C = A`, `∠ A B C = B` ⊢ `dist A C = b` | yes |
| right_triangle_exact | `∠ A C B = π / 2`, `dist A B = h`, `∠ B A C = t` ⊢ `dist B C = opp` | yes |
| angle_between_lines | `InnerProductGeometry.angle !₂[1, m₁] !₂[1, m₂] = θ` | yes for the drawn slopes: the angle between direction vectors equals the acute line angle when it is at most π/2, which holds for every draw (answers π/4 and π/3) |
| triangle_area_radian, triangle_area_degree_convert | `\|o.areaForm (A -ᵥ C) (B -ᵥ C)\| / 2 = S` | yes: `areaForm` is the signed parallelogram area; Mathlib has no `triangle area` definition |
| arc_length_full_turn, sector_area_radian | `6 * (2 * π) = 12 * π`, or the formula the question states | the formula only: Mathlib has no circular arc length or sector area in this form |
| tan_undefined_pi_half, slope_angle_vertical | none | no: `Real.tan (π / 2) = 0` |
| identity_tan_sec | none | no: the identity is false at π/2 with the total `tan` |
| reject_degenerate_triangle | `∃ A B C, ¬ Collinear ℝ {A, B, C} ∧ dist C A = a ∧ dist C B = b ∧ ∠ A C B = θ` (or its negation) | yes: "a triangle with these data exists" |

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1` (working tree on `a5a25a8`).

```text
stage 10.12  generator 0 trig_function_density_10_12  class olympiad_data.generators.geometry.trig_bridge.TrigFunctionDensityGenerator

===== seed 1  generator 0 trig_function_density_10_12  lane tan_defined_ratio  tokens 134  answer '√3/3'
Compute $tan(7π/6)$.
<|S|>
<|0|> given: case=tan_defined_ratio
<|1|> goal: solve(tan_defined_ratio)
<|2|> use: unit_circle_exact
<|3|> $sin(7π/6)=−1/2$
<|4|> $cos(7π/6)=−√3/2$
<|5|> $tan(t)=sin(t)/cos(t)$
<|6|> $gate: cos(t)≠0 = true$
<|7|> $tan(7π/6)=√3/3$
<|/S|>
<|A|>
√3/3
<|/A|>
```

```text
stage 10.13  generator 0 trig_geometry_applications_10_13  class olympiad_data.generators.geometry.trig_bridge.TrigGeometryApplicationsGenerator

===== seed 1  generator 0 trig_geometry_applications_10_13  lane chord_length  tokens 117  answer '8'
$r=8$ and $t=π/3$. Compute chord length $c$.
<|S|>
<|0|> given: case=chord_length
<|1|> goal: solve(chord_length)
<|2|> use: chord_length_rad
<|3|> $c=2r·sin(t/2)$
<|4|> $t/2=π/6$
<|5|> $sin(π/6)=1/2$
<|6|> $c=2(8)(1/2)$
<|7|> $c=8$
<|/S|>
<|A|>
8
<|/A|>
```

## 4. Instance and IR

- An angle from the exact table (multiples of π/6 and π/4, 0 and π) and small side lengths. The generator draws few instances per lane (2-4 answers), which §8 B-5 quotes.
- `answer_type` is an exact real (STYLE §7).

## 5. Tool records

```lane
stage: 10.12
lane: cos_pi_axis
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'^\$x=', q) => cos_value_m(m1)
op: search(r'when \$t=', q) => cos_value_m(m2)
op: search(r'cos\(\dπ\)', q) => cos_value_kpi(n1)
op: search(r'cos\(π\)', q) => cos_value_pi()
```

```record
stage: 10.12
lane: cos_pi_axis
seed: 14
source: sampler
tool: lean
kind: value
tokens: 54
---
$x=π$. Compute $cos(x)$.
<|tool|>lean
import Mathlib
theorem t : Real.cos Real.pi = -1 := by
  rw [Real.cos_pi]
<|/tool|>
<|A|>−1<|/A|><|endoftext|>
```

```record
stage: 10.12
lane: cos_pi_axis
seed: 70
source: sampler
tool: lean
kind: value
tokens: 62
---
What is $cos(t)$ when $t=2π$?
<|tool|>lean
import Mathlib
theorem t : Real.cos (2 * Real.pi) = 1 := by
  rw [Real.cos_two_pi]
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```lane
stage: 10.12
lane: coterminal_negative
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 2
op: search(r'^Find positive', q) => coterminal_m(m2)
op: coterminal_m(m1)
```

```record
stage: 10.12
lane: coterminal_negative
seed: 5
source: sampler
tool: lean
kind: value
tokens: 127
---
$t=−π/6$. Compute $t$ mod $2π$.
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
stage: 10.12
lane: degree_radian_value
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == 0
op: search(r'sin', q) => sin_value_deg(n1)
op: search(r'cos', q) => cos_value_deg(n1)
op: search(r'tan', q) => tan_value_deg(n1)
```

```record
stage: 10.12
lane: degree_radian_value
seed: 19
source: sampler
tool: lean
kind: value
tokens: 97
---
$x=30°$. Find $sin(x)$.
<|tool|>lean
import Mathlib
theorem t : Real.sin (30 * Real.pi / 180) = 1 / 2 := by
  rw [show 30 * Real.pi / 180 = Real.pi / 6 by ring, Real.sin_pi_div_six]
<|/tool|>
<|A|>1/2<|/A|><|endoftext|>
```


```lane
stage: 10.12
lane: inverse_arccos_range
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: search(r'arccos\(1\)', q)
degenerate: search('cos\\(t\\)=1(?![0-9/])', q)
op: search(r'^\$cos\(t\)=−?\d+/\d+', q) => cos_solve_frac(m2, n1, n2)
op: search(r'^\$cos\(t\)=−?\d+\$', q) => cos_solve_int(m2, n1)
op: search(r'arccos\(−?\d+/\d+\)', q) => arccos_frac(n1, n2)
op: search(r'arccos\(−?\d+\)', q) => arccos_int(n1)
```

```record
stage: 10.12
lane: inverse_arccos_range
seed: 13
source: sampler
tool: lean
kind: value
tokens: 270
---
$cos(t)=0$ and $0≤t≤π$. Find $t$.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | Real.cos t = 0 ∧ 0 ≤ t ∧ t ≤ π} = {π / 2} := by
  have h1 : Real.cos (π / 2) = 0 := by
    rw [Real.cos_pi_div_two]
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h4, h2, h3⟩
    exact Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨h1, by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
<|/tool|>
<|A|>π/2<|/A|><|endoftext|>
```

```record
stage: 10.12
lane: inverse_arccos_range
seed: 52
source: sampler
tool: lean
kind: value
tokens: 312
---
$cos(t)=−1/2$ and $0≤t≤π$. Find $t$.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | Real.cos t = -1 / 2 ∧ 0 ≤ t ∧ t ≤ π} = {2 * π / 3} := by
  have h1 : Real.cos (2 * π / 3) = -1 / 2 := by
    rw [show 2 * π / 3 = π - π / 3 by ring, Real.cos_pi_sub, Real.cos_pi_div_three]
    ring
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h4, h2, h3⟩
    exact Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨h1, by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
<|/tool|>
<|A|>2π/3<|/A|><|endoftext|>
```

```lane
stage: 10.12
lane: inverse_arcsin_range
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 1
degenerate: search(r'sin\^\{-1\}\(0\)', q)
degenerate: search('sin\\(t\\)=0(?![0-9/])', q)
op: search(r'^\$sin\(t\)=−?\d+/\d+', q) => sin_solve_frac(m2, n1, n2)
op: search(r'^\$sin\(t\)=−?\d+\$', q) => sin_solve_int(m2, n1)
op: search(r'sin\^\{-1\}\(−?\d+/\d+\)', q) => arcsin_frac(n2, n3)
op: search(r'sin\^\{-1\}\(−?\d+\)', q) => arcsin_int(n2)
```

```record
stage: 10.12
lane: inverse_arcsin_range
seed: 7
source: sampler
tool: lean
kind: value
tokens: 317
---
$sin(t)=−1/2$ and $−π/2≤t≤π/2$. Find $t$.
<|tool|>lean
import Mathlib
open Real
theorem t : {t : ℝ | Real.sin t = -1 / 2 ∧ -π / 2 ≤ t ∧ t ≤ π / 2} = {-π / 6} := by
  have h1 : Real.sin (-π / 6) = -1 / 2 := by
    rw [show -π / 6 = -(π / 6) by ring, Real.sin_neg, Real.sin_pi_div_six]
    ring
  ext t
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
  constructor
  · rintro ⟨h4, h2, h3⟩
    exact Real.injOn_sin ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ (h4.trans h1.symm)
  · rintro rfl
    exact ⟨h1, by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
<|/tool|>
<|A|>−π/6<|/A|><|endoftext|>
```


```lane
stage: 10.12
lane: tan_defined_ratio
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == 0
op: search(r'tan\(\d+π/\d+\)', q) => tan_value_kpi_n(n1, n2)
op: search(r'tan\(π/\d+\)', q) => tan_value_pi_n(n1)
op: tan_value_m(m1)
```

```record
stage: 10.12
lane: tan_defined_ratio
seed: 1
source: sampler
tool: lean
kind: value
tokens: 111
---
Compute $tan(7π/6)$.
<|tool|>lean
import Mathlib
theorem t : Real.tan (7 * Real.pi / 6) = √3 / 3 := by
  rw [show 7 * Real.pi / 6 = Real.pi / 6 + Real.pi by ring, Real.tan_add_pi, Real.tan_pi_div_six]
  field_simp
  norm_num
<|/tool|>
<|A|>√3/3<|/A|><|endoftext|>
```

```record
stage: 10.12
lane: tan_defined_ratio
seed: 102
source: sampler
tool: lean
kind: value
tokens: 112
---
Find the tangent value at $7π/6$.
<|tool|>lean
import Mathlib
theorem t : Real.tan (7 * Real.pi / 6) = √3 / 3 := by
  rw [show 7 * Real.pi / 6 = Real.pi / 6 + Real.pi by ring, Real.tan_add_pi, Real.tan_pi_div_six]
  field_simp
  norm_num
<|/tool|>
<|A|>√3/3<|/A|><|endoftext|>
```

```lane
stage: 10.13
lane: angle_between_lines
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 2
op: search(r'm_1=', q) => slopes_angle(n2, n4)
op: slopes_angle(n1, n2)
```

```record
stage: 10.13
lane: angle_between_lines
seed: 17
source: sampler
tool: lean
kind: value
tokens: 189
---
Find the angle between slopes $1$ and $0$.
<|tool|>lean
import Mathlib
open Real
theorem t : InnerProductGeometry.angle (!₂[1, 1] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] = π / 4 := by
  rw [InnerProductGeometry.angle]
  norm_num [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
  rw [show (√2)⁻¹ = Real.cos (π / 4) by rw [Real.cos_pi_div_four]; field_simp; norm_num]
  exact Real.arccos_cos (by positivity) (by linarith [Real.pi_pos])
<|/tool|>
<|A|>π/4<|/A|><|endoftext|>
```

```record
stage: 10.13
lane: angle_between_lines
seed: 35
source: sampler
tool: lean
kind: value
tokens: 198
---
Lines have slopes $m_1=1$ and $m_2=0$. Find angle.
<|tool|>lean
import Mathlib
open Real
theorem t : InnerProductGeometry.angle (!₂[1, 1] : EuclideanSpace ℝ (Fin 2)) !₂[1, 0] = π / 4 := by
  rw [InnerProductGeometry.angle]
  norm_num [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
  rw [show (√2)⁻¹ = Real.cos (π / 4) by rw [Real.cos_pi_div_four]; field_simp; norm_num]
  exact Real.arccos_cos (by positivity) (by linarith [Real.pi_pos])
<|/tool|>
<|A|>π/4<|/A|><|endoftext|>
```

```lane
stage: 10.13
lane: arc_length_full_turn
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'^\$s=rt\$', q) => given_formula(m1, m2, m3)
op: search(r'for \$t=', q) => arc_length(m2, m1)
op: arc_length(m1, m2)
```

```record
stage: 10.13
lane: arc_length_full_turn
seed: 13
source: sampler
tool: lean
kind: value
tokens: 59
---
Find arc length for $t=2π$ and $r=6$.
<|tool|>lean
import Mathlib
open Real
theorem t : 6 * (2 * π) = 12 * π := by
  ring
<|/tool|>
<|A|>12π<|/A|><|endoftext|>
```

```record
stage: 10.13
lane: arc_length_full_turn
seed: 295
source: sampler
tool: lean
kind: value
tokens: 65
---
$s=rt$, $r=10$, $t=2π$. Find $s$.
<|tool|>lean
import Mathlib
open Real
theorem t : 10 * (2 * π) = 20 * π := by
  ring
<|/tool|>
<|A|>20π<|/A|><|endoftext|>
```

```lane
stage: 10.13
lane: chord_length
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'^Find \$c\$', q) => central_chord_m(n1, m3)
op: central_chord_m(n1, m2)
```

```record
stage: 10.13
lane: chord_length
seed: 1
source: sampler
tool: lean
kind: value
tokens: 175
---
$r=8$ and $t=π/3$. Compute chord length $c$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (O A B : EuclideanSpace ℝ (Fin 2)) (h1 : dist O A = 8) (h2 : dist O B = 8) (h3 : ∠ A O B = π / 3) : dist A B = 8 := by
  have h4 := EuclideanGeometry.law_cos A O B
  rw [dist_comm A O, dist_comm B O, h1, h2, h3, Real.cos_pi_div_three] at h4
  nlinarith [dist_nonneg (x := A) (y := B)]
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 10.13
lane: chord_length
seed: 18
source: sampler
tool: lean
kind: value
tokens: 176
---
Find $c$ for chord formula with $r=8$, $t=π/3$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (O A B : EuclideanSpace ℝ (Fin 2)) (h1 : dist O A = 8) (h2 : dist O B = 8) (h3 : ∠ A O B = π / 3) : dist A B = 8 := by
  have h4 := EuclideanGeometry.law_cos A O B
  rw [dist_comm A O, dist_comm B O, h1, h2, h3, Real.cos_pi_div_three] at h4
  nlinarith [dist_nonneg (x := A) (y := B)]
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```lane
stage: 10.13
lane: law_sines_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[1] == n[2]
op: search(r'law of sines', q) => law_sines(n1, m3, m4)
op: law_sines(n1, m2, m3)
```

```record
stage: 10.13
lane: law_sines_radian
seed: 33
source: beside
tool: lean
kind: value
note: §8 B-8: the old lane draws one instance after B-7; a=5 is changed to a=7
tokens: 190
---
Find side $b$ from law of sines with $a=7$, $A=π/6$, $B=π/2$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 7) (h2 : ∠ B A C = π / 6) (h3 : ∠ A B C = π / 2) : dist A C = 14 := by
  have h4 := EuclideanGeometry.law_sin A B C
  rw [h3, h1, EuclideanGeometry.angle_comm C A B, h2, dist_comm C A, Real.sin_pi_div_two, Real.sin_pi_div_six] at h4
  linarith
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 10.13
lane: law_sines_radian
seed: 6
source: beside
tool: lean
kind: value
note: §8 B-8: the old lane draws one instance after B-7; a=5 is changed to a=4 and B=π/2 to B=π/4
tokens: 234
---
$a=4$, angles $A=π/6$ and $B=π/4$. Compute side $b$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 4) (h2 : ∠ B A C = π / 6) (h3 : ∠ A B C = π / 4) : dist A C = 4 * √2 := by
  have h4 := EuclideanGeometry.law_sin A B C
  rw [h3, h1, EuclideanGeometry.angle_comm C A B, h2, dist_comm C A, Real.sin_pi_div_four, Real.sin_pi_div_six] at h4
  have h5 : √2 * √2 = 2 := Real.mul_self_sqrt (by norm_num)
  nlinarith [h5, Real.sqrt_nonneg 2]
<|/tool|>
<|A|>4√2<|/A|><|endoftext|>
```

```lane
stage: 10.13
lane: right_triangle_exact
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'opp=h', q) => right_opposite(n1, m3)
op: right_opposite(n1, m2)
```

```record
stage: 10.13
lane: right_triangle_exact
seed: 19
source: sampler
tool: lean
kind: value
tokens: 204
---
Find opposite length from $opp=h sin(t)$ with $h=10$, $t=π/6$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : dist A B = 10) (h3 : ∠ B A C = π / 6) : dist B C = 5 := by
  have h4 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two ((EuclideanGeometry.angle_comm B C A).trans h1)
  rw [EuclideanGeometry.angle_comm C A B, h3, dist_comm B A, h2, Real.sin_pi_div_six] at h4
  linarith
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 10.13
lane: right_triangle_exact
seed: 27
source: sampler
tool: lean
kind: value
tokens: 209
---
Find opposite length from $opp=h sin(t)$ with $h=6$, $t=π/3$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : dist A B = 6) (h3 : ∠ B A C = π / 3) : dist B C = 3 * √3 := by
  have h4 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two ((EuclideanGeometry.angle_comm B C A).trans h1)
  rw [EuclideanGeometry.angle_comm C A B, h3, dist_comm B A, h2, Real.sin_pi_div_three] at h4
  linarith
<|/tool|>
<|A|>3√3<|/A|><|endoftext|>
```

```lane
stage: 10.13
lane: sector_area_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'^\$A=', q) => given_formula(m1, m2, m3)
op: sector_area(m1, m2)
```

```record
stage: 10.13
lane: sector_area_radian
seed: 7
source: sampler
tool: lean
kind: value
tokens: 79
---
$A=(1/2)r^2t$, $r=4$, $t=π/2$. Compute $A$.
<|tool|>lean
import Mathlib
open Real
theorem t : 1 / 2 * 4 ^ 2 * (π / 2) = 4 * π := by
  ring
<|/tool|>
<|A|>4π<|/A|><|endoftext|>
```


```lane
stage: 10.13
lane: slope_angle_defined
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == 0
op: search(r'm=tan', q) => tan_value_m(m2)
op: tan_value_m(m1)
```

```record
stage: 10.13
lane: slope_angle_defined
seed: 41
source: sampler
tool: lean
kind: value
tokens: 69
---
A line makes angle $π/4$ with the positive x-axis. Find slope.
<|tool|>lean
import Mathlib
theorem t : Real.tan (Real.pi / 4) = 1 := by
  rw [Real.tan_pi_div_four]
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 10.13
lane: slope_angle_defined
seed: 110
source: sampler
tool: lean
kind: value
tokens: 121
---
A line makes angle $7π/6$ with the positive x-axis. Find slope.
<|tool|>lean
import Mathlib
theorem t : Real.tan (7 * Real.pi / 6) = √3 / 3 := by
  rw [show 7 * Real.pi / 6 = Real.pi / 6 + Real.pi by ring, Real.tan_add_pi, Real.tan_pi_div_six]
  field_simp
  norm_num
<|/tool|>
<|A|>√3/3<|/A|><|endoftext|>
```

```lane
stage: 10.13
lane: triangle_area_degree_convert
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'^\$C=', q) => sas_area_deg(n2, n3, n1)
op: sas_area_deg(n1, n2, n3)
```

```record
stage: 10.13
lane: triangle_area_degree_convert
seed: 14
source: sampler
tool: lean
kind: value
tokens: 484
---
Compute area for $a=4$, $b=7$, $C=30°$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist C B = 4) (h2 : dist C A = 7) (h3 : ∠ A C B = 30 * π / 180) : |o.areaForm (A -ᵥ C) (B -ᵥ C)| / 2 = 7 := by
  have h4 := o.inner_sq_add_areaForm_sq (A -ᵥ C) (B -ᵥ C)
  have h5 := InnerProductGeometry.cos_angle_mul_norm_mul_norm (A -ᵥ C) (B -ᵥ C)
  rw [← EuclideanGeometry.angle, h3, show 30 * π / 180 = π / 6 by ring, Real.cos_pi_div_six, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, dist_comm A C, dist_comm B C, h1, h2] at h5
  rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, dist_comm A C, dist_comm B C, h1, h2, ← h5] at h4
  have h6 : (o.areaForm (A -ᵥ C)) (B -ᵥ C) ^ 2 = 14 ^ 2 := by nlinarith [Real.sq_sqrt (show (0 : ℝ) ≤ 3 by norm_num)]
  rw [(sq_eq_sq_iff_abs_eq_abs _ _).1 h6]
  norm_num
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 10.13
lane: triangle_area_degree_convert
seed: 32
source: sampler
tool: lean
kind: value
tokens: 489
---
Triangle sides $a=4$, $b=7$, angle $C=30°$. Find $A$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist C B = 4) (h2 : dist C A = 7) (h3 : ∠ A C B = 30 * π / 180) : |o.areaForm (A -ᵥ C) (B -ᵥ C)| / 2 = 7 := by
  have h4 := o.inner_sq_add_areaForm_sq (A -ᵥ C) (B -ᵥ C)
  have h5 := InnerProductGeometry.cos_angle_mul_norm_mul_norm (A -ᵥ C) (B -ᵥ C)
  rw [← EuclideanGeometry.angle, h3, show 30 * π / 180 = π / 6 by ring, Real.cos_pi_div_six, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, dist_comm A C, dist_comm B C, h1, h2] at h5
  rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, dist_comm A C, dist_comm B C, h1, h2, ← h5] at h4
  have h6 : (o.areaForm (A -ᵥ C)) (B -ᵥ C) ^ 2 = 14 ^ 2 := by nlinarith [Real.sq_sqrt (show (0 : ℝ) ≤ 3 by norm_num)]
  rw [(sq_eq_sq_iff_abs_eq_abs _ _).1 h6]
  norm_num
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```lane
stage: 10.13
lane: triangle_area_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search(r'^In a triangle', q) => sas_area_m(n1, n2, m3)
op: search(r'^Find triangle', q) => sas_area_m(n1, n2, m2)
op: sas_area_m(n1, n2, m3)
```

```record
stage: 10.13
lane: triangle_area_radian
seed: 2
source: sampler
tool: lean
kind: value
tokens: 470
---
In a triangle, $a=6$, $b=5$, $C=π/6$. Find area.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist C B = 6) (h2 : dist C A = 5) (h3 : ∠ A C B = π / 6) : |o.areaForm (A -ᵥ C) (B -ᵥ C)| / 2 = 15 / 2 := by
  have h4 := o.inner_sq_add_areaForm_sq (A -ᵥ C) (B -ᵥ C)
  have h5 := InnerProductGeometry.cos_angle_mul_norm_mul_norm (A -ᵥ C) (B -ᵥ C)
  rw [← EuclideanGeometry.angle, h3, Real.cos_pi_div_six, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, dist_comm A C, dist_comm B C, h1, h2] at h5
  rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, dist_comm A C, dist_comm B C, h1, h2, ← h5] at h4
  have h6 : (o.areaForm (A -ᵥ C)) (B -ᵥ C) ^ 2 = 15 ^ 2 := by nlinarith [Real.sq_sqrt (show (0 : ℝ) ≤ 3 by norm_num)]
  rw [(sq_eq_sq_iff_abs_eq_abs _ _).1 h6]
  norm_num
<|/tool|>
<|A|>15/2<|/A|><|endoftext|>
```


**10.13 verdict (beside).** `accept` proves the witness: the triangle with
`C = 0`, `A = a • v`, `B = b • o.rotation θ v` (`v = !₂[1, 0]`) is not
collinear because `θ` is strictly between 0 and π. `reject` proves no triangle exists: an angle of 0 or π makes
the three points collinear (`collinear_of_angle_eq_zero`,
`collinear_of_angle_eq_pi`).

```lane
stage: 10.13
lane: reject_degenerate_triangle
tool: lean
kind: verdict
type: accept => label
type: reject => label
op: search(r'(angle \$|C=)π\$', q) => triangle_sas_verdict_pi(n1, n2)
op: search(r'(angle \$|C=)0\$', q) => triangle_sas_verdict_zero(n1, n2, n3)
op: search(r'π/', q) => triangle_sas_verdict_pi_n(n1, n2, n3)
op: triangle_sas_verdict_deg(n1, n2, n3)
```

```record
stage: 10.13
lane: reject_degenerate_triangle
seed: 20
source: beside
tool: lean
kind: verdict
note: §8 B-3: the old lane draws only degenerate angles; the angle 0 is changed to π/3
tokens: 1975
---
$a=4$, $b=7$, included angle $π/3$. Accept or reject?
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist C A = 4 ∧ dist C B = 7 ∧ ∠ A C B = Real.pi / 3 := by
  have i1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  letI : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨o⟩
  set v : EuclideanSpace ℝ (Fin 2) := !₂[1, 0]
  have k1 : v ≠ 0 := by
    intro k
    have k2 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k
    simp [v] at k2
  have k2 : ‖v‖ = 1 := by simp [v, EuclideanSpace.norm_eq]
  have K1 : ∀ a b : ℝ, o.rotation (↑b) v - o.rotation (↑a) v = (2 * Real.sin ((b - a) / 2)) • o.rotation (↑((a + b) / 2 + Real.pi / 2)) v := by
    intro a b
    obtain ⟨m, d, rfl, rfl⟩ : ∃ m d : ℝ, a = m - d ∧ b = m + d := ⟨(a + b) / 2, (b - a) / 2, by ring, by ring⟩
    rw [show (m + d - (m - d)) / 2 = d by ring, show (m - d + (m + d)) / 2 = m by ring]
    simp only [o.rotation_apply, Real.Angle.cos_coe, Real.Angle.sin_coe, Real.cos_add, Real.cos_sub, Real.sin_add, Real.sin_sub, Real.cos_pi_div_two, Real.sin_pi_div_two]
    module
  have K2 : ∀ a b : ℝ, o.oangle (o.rotation (↑a) v) (o.rotation (↑b) v) = ↑(b - a) := by
    intro a b
    rw [o.oangle_rotation_left (by simpa using k1) (by simpa using k1), o.oangle_rotation_right k1 (by simpa using k1), o.oangle_self, zero_add, ← Real.Angle.coe_sub]
  have K3 : ∀ a : ℝ, o.rotation (↑a) v ∈ EuclideanGeometry.Sphere.mk (0 : EuclideanSpace ℝ (Fin 2)) 1 := by
    intro a
    rw [EuclideanGeometry.mem_sphere, dist_zero_right, LinearIsometryEquiv.norm_map, k2]
  have K4 : ∀ a p r : ℝ, 0 < Real.sin ((p - a) / 2) → 0 < Real.sin ((r - a) / 2) → o.oangle (o.rotation (↑p) v -ᵥ o.rotation (↑a) v) (o.rotation (↑r) v -ᵥ o.rotation (↑a) v) = ↑((r - p) / 2) := by
    intro a p r k3 k4
    rw [vsub_eq_sub, vsub_eq_sub, K1, K1, o.oangle_smul_left_of_pos _ _ (by linarith), o.oangle_smul_right_of_pos _ _ (by linarith), K2]
    congr 1
    ring
  have K5 : ∀ a b : ℝ, 0 < Real.sin ((b - a) / 2) → o.rotation (↑b) v ≠ o.rotation (↑a) v := by
    intro a b k3 k4
    have k5 := K1 a b
    rw [k4, sub_self, eq_comm, smul_eq_zero] at k5
    rcases k5 with k5 | k5
    · linarith
    · exact k1 ((LinearIsometryEquiv.map_eq_zero_iff _).1 k5)
  have S : ∀ x : ℝ, 0 < x → x < Real.pi → 0 < Real.sin x := fun _ => Real.sin_pos_of_pos_of_lt_pi
  have SG : ∀ x : ℝ, 0 < x → x < Real.pi → (↑x : Real.Angle).sign = 1 := by
    intro x k3 k4
    apply Real.Angle.toReal_mem_Ioo_iff_sign_pos.1
    rw [Real.Angle.toReal_coe_eq_self_iff.2 ⟨by linarith, k4.le⟩]
    exact ⟨k3, k4⟩
  have m1 : o.oangle ((4 : ℝ) • v) ((7 : ℝ) • o.rotation (↑(Real.pi / 3 : ℝ)) v) = ↑(Real.pi / 3) := by
    rw [o.oangle_smul_left_of_pos _ _ (by norm_num), o.oangle_smul_right_of_pos _ _ (by norm_num), o.oangle_rotation_self_right k1]
  have m2 : ((4 : ℝ) • v) ≠ 0 := smul_ne_zero (by norm_num) k1
  have m3 : ((7 : ℝ) • o.rotation (↑(Real.pi / 3 : ℝ)) v) ≠ 0 := smul_ne_zero (by norm_num) (by simpa using k1)
  refine ⟨((4 : ℝ) • v), ((7 : ℝ) • o.rotation (↑(Real.pi / 3 : ℝ)) v), 0, ?_, ?_, ?_, ?_⟩
  · rw [Set.pair_comm, ← EuclideanGeometry.oangle_sign_eq_zero_iff_collinear]
    have m4 : ∡ ((4 : ℝ) • v) (0 : EuclideanSpace ℝ (Fin 2)) ((7 : ℝ) • o.rotation (↑(Real.pi / 3 : ℝ)) v) = ↑(Real.pi / 3) := by
      show o.oangle (_ -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (_ -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) = _
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, m1]
    rw [m4, SG _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
    decide +kernel
  · rw [dist_zero_left, norm_smul, k2, mul_one, Real.norm_of_nonneg (by norm_num)]
  · rw [dist_zero_left, norm_smul, LinearIsometryEquiv.norm_map, k2, mul_one, Real.norm_of_nonneg (by norm_num)]
  · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, o.angle_eq_abs_oangle_toReal m2 m3, m1, Real.Angle.abs_toReal_coe_eq_self_iff.2 ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]
<|/tool|>
<|A|>accept<|/A|><|endoftext|>
```

## 6. Contract check

10.12 and 10.13 lanes have 3-9 templates each; every op line's `search(...)`
names the template form it reads (`^\$x=`, `when \$t=`, `law of sines`, …),
and the numbers are read in question order. The proof shape is a function of
the op.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Constant-answer lanes: 10.12 `sin_zero_axis` (0, 38/38), `coterminal_full_turn` (0, 38/38), `identity_unit_circle` (1, 35/35), `identity_tan_sec` (`true`, 38/38); 10.13 `arc_length_zero` (0, 39/39). Each folds into the named value lane or leaves the curriculum. | census seeds 1-400 | blocks |
| B-2 | `undefined` answers (10.12 `tan_undefined_pi_half` 43/43, 10.13 `slope_angle_vertical` 35/35) have no Lean statement: Mathlib's `tan` is total (`Real.tan_pi_div_two`). A sibling that asks "is cos t = 0" states it. | lean/ev/none_rows.lean (errors=0) | blocks |
| B-3 | 10.13 `reject_degenerate_triangle` draws two instances (a=4, b=7, angle 0; a=5, b=9, angle π) and one label (24/24). The sibling draws angles strictly inside (0, π) too. | census seeds 1-400 | blocks |
| B-4 | 10.12 template wording predicts the lane: "Determine whether $tan(t)$ is defined" (tan_undefined_pi_half only) against "Find the tangent value at" (tan_defined_ratio only); "Find $tan(3π/2)$" exists only in tan_undefined_pi_half. A template shared by both lanes removes the cue. | census templates | does not block |
| B-5 | Few instances: 10.12 `cos_pi_axis` (2 answers, modal 55%), `inverse_arccos_range` (2 answers, modal 57% after B-6 and B-7), `inverse_arcsin_range` (2, 52%), `tan_defined_ratio` (2, 65% after B-7); 10.13 `angle_between_lines` (2 answers, modal 70%), `chord_length` (52%), `right_triangle_exact` (52%), `slope_angle_defined` (2, 62% after B-7), `triangle_area_degree_convert` (55%), `triangle_area_radian` (51%). With two instances a coincidence takes a large share: 10.13 `chord_length` r=8, t=π/3 answers c=8 (16/31, seed 1) and `triangle_area_degree_convert` a=4, b=7, C=30° answers 7 (23/42, seed 14). They are kept: the value needs the law of cosines or `ab·sin C / 2`, and a `degenerate:` drop would take more than half the lane (L66). The sibling draws more instances. | census seeds 1-400 | does not block |
| B-6 | 10.12 `inverse_arccos_range` asks `arccos(1)` on 6/31 draws and `inverse_arcsin_range` asks `sin^-1(0)` on 11/36: the answer is 0, so the record `Real.arccos 1 = 0` has no `π` and no `open Real` while the other records of the lane open `Real`. The `open` line would depend on the answer (L48, STYLE §5.1), and the instance is one lemma (`Real.arccos_one`, `Real.arcsin_zero`). The lanes drop it (`degenerate:`); the solution-set questions with answer 0 keep `π` in their domain and stay. | census seeds 1-400 | does not block |
| B-7 | Instance-level copies in record lanes, dropped by `degenerate:`: the angle 0 answers 0 in 10.12 `degree_radian_value` (`x=0°`, sin, 6/28), `tan_defined_ratio` (12/32, seed 18) and 10.13 `slope_angle_defined` (7/31); `cos(t)=1` and `sin(t)=0` answer 0 in 10.12 `inverse_arccos_range` (2/31) and `inverse_arcsin_range` (4/36); 10.13 `law_sines_radian` A = B answers the given a (17/36, seed 5). Each predicate drops exactly the draws whose answer is written in the question except the interval-end draws (`sin(t)=1` on `−π/2≤t≤π/2` answers π/2, 6/36), which are kept: the answer needs the inverse value. | census seeds 1-400 | does not block |
| B-8 | 10.13 `law_sines_radian` draws two instances (a=5, A=π/6, B=π/2; a=6, A=B=π/6). After B-7 one is left: the answer is 10 on 19/19 draws. The sibling draws other sides and angles (two design exemplars, a=7 and a=4 with B=π/4). | census seeds 1-400 | blocks |

## 9. Conventions

- Degrees in a statement are the factor `π / 180`; area is `|o.areaForm (A -ᵥ C) (B -ᵥ C)| / 2` under an orientation binder.
- The trig value ops (`sin_value_*`, `cos_value_*`, `tan_value_*`) and `triangle_sas_verdict_*` write `Real.pi`, not `π`: their lanes draw the angle 0 next to multiples of π, and with `π` the `open Real` line would differ between records of one lane (L48). Rejected: dropping the angle-0 draws (they are correct, and the question shows the angle, so they carry no look-ahead).

## 10. Open questions for the maintainer

- 10.13 `angle_between_lines` has a modal share of 70% over 2 answers. It is kept as a record (a value lane with a real computation); a ruling that a modal share over 50% makes a lane `beside` would move it and the six lanes of B-5.

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G10).
- Review-only rules of STYLE §10: the faithfulness column of §2 is a reading, not a check.
