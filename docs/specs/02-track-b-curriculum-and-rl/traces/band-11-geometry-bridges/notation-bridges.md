# Trace family: geometry notation bridges (band 11: theorem recognition, coordinate and set notation, the complex plane, vectors and matrices)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-G11); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G11 (Spec 03 stage building, T-703). Date: 2026-10-08. Measured at `94d1225` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5) over the band-11 notation ops of
`ops/lean_geometry.py`: distances, midpoints and vectors of `EuclideanSpace ℝ (Fin 2)`, polar
coordinates, intervals and integer sets, complex numbers (`Complex.ext`, `Complex.arg`, `‖z‖`) and
2×2 matrices (`Matrix.det_fin_two_of`, `Matrix.mulVec`). The 11.18 questions print complex numbers as
plain text (z=2-3i) with no math span; the op lines read the numbers and pick the sign of the imaginary
part by the question's text.

**Result.** 44 lanes. 22 `record`, 7 `beside`, 15 `none`. Admission at seeds 1-400 kernel-checks every admitted draw of every record lane on the 3070 (the numbers are in the W-G11 gate file, N4).

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 11.14 | theorem recognition | `theorem_recognition_11_14` (`TheoremRecognitionGenerator`) | name the theorem a configuration calls for |
| 11.17 | coordinate and set notation | `coordinate_set_notation_bridge_11_17` (`CoordinateSetNotationBridgeGenerator`) | points, vectors, polar form, intervals, set-builder sets |
| 11.18 | the complex plane | `complex_plane_notation_bridge_11_18` (`ComplexPlaneNotationBridgeGenerator`) | a + b i as a point: conjugate, modulus, argument, polar form |
| 11.19 | vectors and matrices | `vector_matrix_geometry_bridge_11_19` (`VectorMatrixGeometryBridgeGenerator`) | determinants, M v, norms, inner products, projections |

```coverage
module: geometry/question_variants.py
stage | lane | tool | status | note
11.14 | angle_bisector_ratio | lean | none | a theorem name on 57/57 draws (§8 B-3)
11.14 | ceva_concurrency | lean | none | a theorem name on 59/59 draws (§8 B-3)
11.14 | cyclic_quadrilateral_opposite_angles | lean | none | a theorem name on 69/69 draws (§8 B-3)
11.14 | intersecting_chords_power | lean | none | a theorem name on 52/52 draws (§8 B-3)
11.14 | menelaus_collinearity | lean | none | a theorem name on 61/61 draws (§8 B-3)
11.14 | radical_axis_equal_powers | lean | none | a theorem name on 61/61 draws (§8 B-3)
11.14 | similarity | lean | none | a theorem name on 41/41 draws (§8 B-3)
```

```coverage
module: geometry/coordinate_notation_bridge.py
stage | lane | tool | status | note
11.17 | cartesian_to_polar | lean | beside | 21/32 draws print the answer or need an unstated range (§8 B-7)
11.17 | distance | lean | record | 4 answers, 4 instances, modal 35% over 26 draws; small instance pool (§8 B-11)
11.17 | interval_empty | lean | none | constant answer ∅ on 24/24 draws, and a non-empty interval is printed (§8 B-5)
11.17 | interval_endpoint | lean | record | 2 answers, 10 instances, modal 64% over 28 draws; modal over 50% (§8 B-11)
11.17 | locus_circle | lean | none | an equation answer: every equivalent equation proves (§8 B-6)
11.17 | locus_line | lean | none | the answer is the stated equation on 18/18 draws (§8 B-5)
11.17 | midpoint | lean | record | 4 answers, 4 instances, modal 36% over 22 draws; small instance pool (§8 B-11)
11.17 | point_plus_vector | lean | record | `degenerate:` drops 8/30; 3 answers, 3 instances, modal 55% over 22 draws; the dropped draws are (0,0)+(0,0); small instance pool, modal over 50% (§8 B-11)
11.17 | polar_to_cartesian | lean | record | `degenerate:` drops 9/24; 10 answers, 10 instances, modal 27% over 15 draws; the dropped draws have r = 0 or t = 0, whose image is printed
11.17 | real_membership | lean | none | Lean cannot state the false outcome: a pair in R is a type error (§8 B-4)
11.17 | rn_membership_gate | lean | none | Lean cannot state the false outcome: a 2-vector in R^4 is a type error (§8 B-4)
11.17 | set_builder_empty | lean | record | 1 answers, 3 instances, modal 100% over 30 draws; one answer ∅, but its template group with set_builder_roster mixes answers (STYLE §6.3)
11.17 | set_builder_roster | lean | record | 3 answers, 4 instances, modal 50% over 32 draws; modal 50% (§8 B-11)
11.17 | vector_from_points | lean | record | `degenerate:` drops 7/34; 3 answers, 3 instances, modal 44% over 27 draws; the dropped draws are (0,0) to (0,0); small instance pool (§8 B-11)
11.17 | zero_vector_gate | lean | record | 2 answers, 8 instances, modal 67% over 24 draws; modal over 50% (§8 B-11)
```

```coverage
module: geometry/complex_plane_bridge.py
stage | lane | tool | status | note
11.18 | argument_gate | lean | record | `degenerate:` drops 16/45; 5 answers, 8 instances, modal 31% over 29 draws; the dropped draws are z = 0 or need a range the question does not state
11.18 | conjugate_bridge | lean | record | `degenerate:` drops 15/46; 4 answers, 4 instances, modal 42% over 31 draws; the dropped draws are real (b = 0), so the conjugate is the printed z (§8 B-5); small instance pool (§8 B-11)
11.18 | modulus_bridge | lean | beside | 19/36 draws lie on an axis, so the modulus is printed (§8 B-7)
11.18 | multiply_by_i | lean | record | `degenerate:` drops 6/32; 5 answers, 5 instances, modal 27% over 26 draws; the dropped draws are z = 0 (§8 B-11)
11.18 | multiply_by_minus_i | lean | record | `degenerate:` drops 9/40; 5 answers, 5 instances, modal 29% over 31 draws; the dropped draws are z = 0 (§8 B-11)
11.18 | plane_distance | lean | record | 5 answers, 5 instances, modal 27% over 41 draws; small instance pool (§8 B-11)
11.18 | plane_midpoint | lean | record | 4 answers, 10 instances, modal 39% over 38 draws
11.18 | polar_conversion | lean | record | 6 answers, 12 instances, modal 23% over 39 draws
11.18 | rect_components | lean | none | Re or Im of a printed a ± b i: the answer is printed on 43/43 draws (§8 B-5)
11.18 | roots_unity_mod | lean | record | 4 answers, 11 instances, modal 40% over 40 draws; (§8 B-12)
```

```coverage
module: geometry/vector_matrix_bridge.py
stage | lane | tool | status | note
11.19 | cauchy_schwarz_check | lean | none | true on 23/23 draws: the inequality is a theorem, so no draw is false (§8 B-8)
11.19 | cauchy_schwarz_equality | lean | beside | one label on 24/24 draws (§8 B-1, B-10)
11.19 | determinant_orientation | lean | record | `degenerate:` drops 7/35; 3 answers, 8 instances, modal 46% over 28 draws; `exclude:` drops the sgn template, whose answer is the determinant (§8 B-9)
11.19 | dot_perpendicular | lean | beside | one label on 42/42 draws (§8 B-1)
11.19 | inverse_matrix_gate | lean | beside | one label on 37/37 draws (§8 B-1, B-10)
11.19 | matrix_transform | lean | record | 12 answers, 19 instances, modal 13% over 31 draws
11.19 | norm_compute | lean | record | `degenerate:` drops 9/31; 4 answers, 4 instances, modal 36% over 22 draws; the dropped draws lie on an axis, the norm is printed; small instance pool (§8 B-11)
11.19 | parametric_line_point | lean | beside | 23/36 draws print the answer (§8 B-7)
11.19 | projection_exact | lean | beside | u is parallel to v on 39/39 draws, so the answer is u (§8 B-2)
11.19 | projection_zero_reject | lean | none | Lean cannot state undefined: the projection on v = 0 is 0 (§8 B-8)
11.19 | rotation_matrix_quadrant | lean | record | 4 answers, 8 instances, modal 37% over 35 draws
11.19 | vector_displacement | lean | record | `degenerate:` drops 10/37; 27 answers, 27 instances, modal 4% over 27 draws; the dropped draws have a merged comma run (§8 B-10)
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1). Points are `EuclideanSpace ℝ (Fin 2)`, written `!₂[x, y]`; complex numbers are `ℂ`, a value `⟨re, im⟩`; matrices are `Matrix (Fin m) (Fin n) ℝ`.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1` (working tree on `94d1225`).

```text
stage 11.18  generator 0 complex_plane_notation_bridge_11_18  class olympiad_data.generators.geometry.complex_plane_bridge.ComplexPlaneNotationBridgeGenerator

===== seed 1  generator 0 complex_plane_notation_bridge_11_18  lane modulus_bridge  tokens 109  answer '10'
For z=-8-6i, compute modulus.
<|S|>
<|0|> given: P0
<|1|> goal: |z|
<|2|> use: complex_modulus
<|3|> $z=a+bi$
<|4|> $a=-8, b=-6$
<|5|> $|z|^2=a^2+b^2$
<|6|> $|z|^2=64+36=100$
<|7|> $|z|=10$
<|/S|>
<|A|>
10
<|/A|>
```

## 4. Instance and IR

- A point or vector is `!₂[x, y]`; a complex number `⟨?1, ?2⟩ : ℂ` or `a ± b * Complex.I`; a matrix `!![a, b; c, d]`.
- A set answer is a `Set ℤ` literal (`{-2, -1, 0, 1, 2}`, `∅`).
- `answer_type` is an exact real, a pair, a set or a label (`true`/`false`).

## 5. Tool records

**11.17 statement.** Points are `!₂[x, y]`: `dist`, `midpoint ℝ`, `+ᵥ` and `-ᵥ`. Polar to cartesian is `(r * Real.cos t, r * Real.sin t)` at angles where cos and sin are exact. An interval check is `x ∈ Set.Icc a b` (or `Ico`, `Ioc`, `Ioo`) and its negation; an integer set is `{x : ℤ | …} = {…}` (`omega`, `interval_cases`).

```lane
stage: 11.17
lane: distance
tool: lean
kind: value
type: expr
hole-type: ℝ
op: pt_distance(n1, n2, n3, n4)
```

```record
stage: 11.17
lane: distance
seed: 5
source: sampler
tool: lean
kind: value
tokens: 164
---
What is the coordinate distance between $(1,1)$ and $(3,3)$?
<|tool|>lean
import Mathlib
theorem t : dist (!₂[1, 1] : EuclideanSpace ℝ (Fin 2)) !₂[3, 3] = 2 * √2 := by
  rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by positivity)]
  norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  nlinarith [Real.sq_sqrt (show (0 : ℝ) ≤ 2 by norm_num)]
<|/tool|>
<|A|>2√2<|/A|><|endoftext|>
```

```record
stage: 11.17
lane: distance
seed: 285
source: sampler
tool: lean
kind: value
tokens: 166
---
$A=(1,1)$, $B=(3,3)$. Compute $AB$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[1, 1] : EuclideanSpace ℝ (Fin 2)) !₂[3, 3] = 2 * √2 := by
  rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by positivity)]
  norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  nlinarith [Real.sq_sqrt (show (0 : ℝ) ≤ 2 by norm_num)]
<|/tool|>
<|A|>2√2<|/A|><|endoftext|>
```

```lane
stage: 11.17
lane: interval_endpoint
tool: lean
kind: verdict
type: true => label
type: false => label
op: search('^Check endpoint', q) and search('\\[-?\\d+,-?\\d+\\]', q) => interval_member_cc(n2, n3, n1)
op: search('^Check endpoint', q) and search('\\[-?\\d+,-?\\d+\\)', q) => interval_member_co(n2, n3, n1)
op: search('^Check endpoint', q) and search('\\(-?\\d+,-?\\d+\\]', q) => interval_member_oc(n2, n3, n1)
op: search('^Check endpoint', q) => interval_member_oo(n2, n3, n1)
op: search('\\[-?\\d+,-?\\d+\\]', q) => interval_member_cc(n1, n2, n3)
op: search('\\[-?\\d+,-?\\d+\\)', q) => interval_member_co(n1, n2, n3)
op: search('\\(-?\\d+,-?\\d+\\]', q) => interval_member_oc(n1, n2, n3)
op: interval_member_oo(n1, n2, n3)
```

```record
stage: 11.17
lane: interval_endpoint
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 57
---
Check endpoint membership: $3 in [-2,3)$.
<|tool|>lean
import Mathlib
theorem t : (3 : ℝ) ∉ Set.Ico (-2) 3 := by
  norm_num
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```record
stage: 11.17
lane: interval_endpoint
seed: 36
source: sampler
tool: lean
kind: verdict
tokens: 61
---
For interval $[-2,3)$, is $x=-2$ included?
<|tool|>lean
import Mathlib
theorem t : (-2 : ℝ) ∈ Set.Ico (-2) 3 := by
  norm_num
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```lane
stage: 11.17
lane: midpoint
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: pt_midpoint(n1, n2, n3, n4)
```

```record
stage: 11.17
lane: midpoint
seed: 19
source: sampler
tool: lean
kind: value
tokens: 110
---
What coordinate is halfway from $(0,0)$ to $(4,6)$?
<|tool|>lean
import Mathlib
theorem t : midpoint ℝ (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[4, 6] = !₂[2, 3] := by
  ext i
  fin_cases i <;> norm_num [midpoint_eq_smul_add]
<|/tool|>
<|A|>(2,3)<|/A|><|endoftext|>
```

```record
stage: 11.17
lane: midpoint
seed: 236
source: sampler
tool: lean
kind: value
tokens: 125
---
$A=(1,1)$, $B=(2,2)$. Compute midpoint $M$.
<|tool|>lean
import Mathlib
theorem t : midpoint ℝ (!₂[1, 1] : EuclideanSpace ℝ (Fin 2)) !₂[2, 2] = !₂[3 / 2, 3 / 2] := by
  ext i
  fin_cases i <;> norm_num [midpoint_eq_smul_add]
<|/tool|>
<|A|>(3/2,3/2)<|/A|><|endoftext|>
```

```lane
stage: 11.17
lane: point_plus_vector
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
degenerate: all(x == 0 for x in n)
op: pt_add_vector(n1, n2, n3, n4)
```

```record
stage: 11.17
lane: point_plus_vector
seed: 31
source: sampler
tool: lean
kind: value
tokens: 102
---
Let $P=(7,0)$ and $v=(-2,6)$. Find $P+v$.
<|tool|>lean
import Mathlib
theorem t : (!₂[7, 0] : EuclideanSpace ℝ (Fin 2)) + !₂[-2, 6] = !₂[5, 6] := by
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>(5,6)<|/A|><|endoftext|>
```

```record
stage: 11.17
lane: point_plus_vector
seed: 43
source: sampler
tool: lean
kind: value
tokens: 106
---
$P=(-3,5)$, $v=(3,-5)$. What coordinate is $Q=P+v$?
<|tool|>lean
import Mathlib
theorem t : (!₂[-3, 5] : EuclideanSpace ℝ (Fin 2)) + !₂[3, -5] = !₂[0, 0] := by
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>(0,0)<|/A|><|endoftext|>
```

```lane
stage: 11.17
lane: polar_to_cartesian
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
degenerate: search('r=0', q) or search('t=0\\$', q)
op: polar_to_cartesian(n1, m2)
```

```record
stage: 11.17
lane: polar_to_cartesian
seed: 111
source: sampler
tool: lean
kind: value
tokens: 127
---
For $r=2$ and $t=π/4$, find $(x,y)$.
<|tool|>lean
import Mathlib
open Real
theorem t : (2 * Real.cos (π / 4), 2 * Real.sin (π / 4)) = (√2, √2) := by
  rw [Real.cos_pi_div_four, Real.sin_pi_div_four, Prod.mk.injEq]
  constructor <;> ring
<|/tool|>
<|A|>(√2,√2)<|/A|><|endoftext|>
```

```record
stage: 11.17
lane: polar_to_cartesian
seed: 331
source: sampler
tool: lean
kind: value
tokens: 164
---
Convert $r=4$, $t=3π/2$ to $(x,y)$.
<|tool|>lean
import Mathlib
open Real
theorem t : (4 * Real.cos (3 * π / 2), 4 * Real.sin (3 * π / 2)) = (0, -4) := by
  rw [show (3 * π / 2 : ℝ) = π / 2 + π by ring, Real.cos_add_pi, Real.cos_pi_div_two, Real.sin_add_pi, Real.sin_pi_div_two, Prod.mk.injEq]
  constructor <;> ring
<|/tool|>
<|A|>(0,−4)<|/A|><|endoftext|>
```

```lane
stage: 11.17
lane: set_builder_empty set_builder_roster
tool: lean
kind: value
type: set
hole-type: Set ℤ
op: search('x\\^2<=', q) => int_set_square_le(n1, n2)
op: search('x\\^2=', q) => int_set_square_eq_neg(n1, n2)
op: search('<=x<=', q) => int_set_cc(n1, n2)
op: search('<=x<', q) => int_set_co(n1, n2)
op: search('<x<=', q) => int_set_oc(n1, n2)
op: int_set_oo(n1, n2)
```

```record
stage: 11.17
lane: set_builder_empty
seed: 17
source: sampler
tool: lean
kind: value
tokens: 102
---
Write the list for $S={x in Z | x^2=-1}$.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 2 = -1} = ∅ := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_empty_iff_false, iff_false]
  nlinarith [sq_nonneg x]
<|/tool|>
<|A|>∅<|/A|><|endoftext|>
```


```record
stage: 11.17
lane: set_builder_roster
seed: 9
source: sampler
tool: lean
kind: value
tokens: 112
---
Write the list for $S={x in Z | -1<x<=2}$.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | -1 < x ∧ x ≤ 2} = {0, 1, 2} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  omega
<|/tool|>
<|A|>{0,1,2}<|/A|><|endoftext|>
```

```record
stage: 11.17
lane: set_builder_roster
seed: 11
source: sampler
tool: lean
kind: value
tokens: 191
---
Write the list for $S={x in Z | x^2<=4}$.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 2 ≤ 4} = {-2, -1, 0, 1, 2} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : x ≤ 2 := by nlinarith
    have h3 : -2 ≤ x := by nlinarith
    interval_cases x <;> simp
  · rintro (rfl | rfl | rfl | rfl | rfl) <;> norm_num
<|/tool|>
<|A|>{−2,−1,0,1,2}<|/A|><|endoftext|>
```

```lane
stage: 11.17
lane: vector_from_points
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
degenerate: all(x == 0 for x in n)
op: pt_vector_between(n1, n2, n3, n4)
```

```record
stage: 11.17
lane: vector_from_points
seed: 14
source: sampler
tool: lean
kind: value
tokens: 103
---
$A=(1,2)$, $B=(5,-1)$. Write vector $AB$.
<|tool|>lean
import Mathlib
theorem t : (!₂[5, -1] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[1, 2] = !₂[4, -3] := by
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>(4,−3)<|/A|><|endoftext|>
```

```record
stage: 11.17
lane: vector_from_points
seed: 32
source: sampler
tool: lean
kind: value
tokens: 104
---
Find vector $AB$ for $A=(1,2)$ and $B=(5,-1)$.
<|tool|>lean
import Mathlib
theorem t : (!₂[5, -1] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[1, 2] = !₂[4, -3] := by
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>(4,−3)<|/A|><|endoftext|>
```

```lane
stage: 11.17
lane: zero_vector_gate
tool: lean
kind: verdict
type: true => label
type: false => label
op: len(n) == 3 => zero_vector_verdict_eq(n1, n2, n3)
op: zero_vector_verdict(n1, n2)
```

```record
stage: 11.17
lane: zero_vector_gate
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 71
---
Check whether $(0,0)$ equals the zero vector.
<|tool|>lean
import Mathlib
theorem t : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) = 0 := by
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```record
stage: 11.17
lane: zero_vector_gate
seed: 357
source: sampler
tool: lean
kind: verdict
tokens: 102
---
$v=(-3,0)$. Is $v=0$?
<|tool|>lean
import Mathlib
theorem t : (!₂[-3, 0] : EuclideanSpace ℝ (Fin 2)) ≠ 0 := by
  intro h1
  have h2 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) h1
  norm_num at h2
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```lane
stage: 11.17
lane: cartesian_to_polar
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: cartesian_to_polar(n1, n2)
```

```record
stage: 11.17
lane: cartesian_to_polar
seed: 46
source: beside
tool: lean
kind: value
note: §8 B-7: 21/32 draws print the answer or need an unstated angle range; P=(0,0) is changed to (0,3)
tokens: 148
---
For $P=(0,3)$, find $(r,t)$.
<|tool|>lean
import Mathlib
open Real
theorem t : (‖(⟨0, 3⟩ : ℂ)‖, Complex.arg (⟨0, 3⟩ : ℂ)) = (3, π / 2) := by
  rw [Complex.arg_eq_pi_div_two_iff.2 ⟨rfl, by norm_num⟩, Complex.norm_def, Complex.normSq_mk]
  norm_num
<|/tool|>
<|A|>(3, π/2)<|/A|><|endoftext|>
```

**11.18 statement.** z = a ± b i is `(z : ℂ) (h1 : z = a - b * Complex.I)`; the conjugate is `(starRingEnd ℂ) z`, the modulus `‖z‖` (`Complex.norm_def`), the argument `Complex.arg z` (principal, or `toIcoMod` where the question says [0,2pi)). A polar form r(cos t + i sin t) is proved by `Complex.ext` at exact angles.

```lane
stage: 11.18
lane: argument_gate
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 2
degenerate: (n[0] == 0 and n[1] == 0) or (not search('2pi', q) and search('\\d-\\d+i', q))
op: search('2pi', q) and search('\\d-\\d+i', q) => cx_arg_02pi_m(n1, n2, n3)
op: search('2pi', q) => cx_arg_02pi_p(n1, n2, n3)
op: cx_arg_p(n1, n2)
```

```record
stage: 11.18
lane: argument_gate
seed: 4
source: sampler
tool: lean
kind: value
tokens: 299
---
Find arg(0+1i) in [0,2pi).
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (Complex.arg (0 + 1 * Complex.I)) = π / 2 := by
  have h1 : (0 + 1 * Complex.I : ℂ) = ↑(1 : ℝ) * (Complex.cos ↑(π / 2 : ℝ) + Complex.sin ↑(π / 2 : ℝ) * Complex.I) := by
    rw [← Complex.ofReal_cos, ← Complex.ofReal_sin, Real.cos_pi_div_two, Real.sin_pi_div_two]
    norm_num [Complex.ext_iff]
  rw [h1, Complex.arg_mul_cos_add_sin_mul_I (by positivity) ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 0, by ring⟩
<|/tool|>
<|A|>pi/2<|/A|><|endoftext|>
```

```record
stage: 11.18
lane: argument_gate
seed: 26
source: sampler
tool: lean
kind: value
tokens: 392
---
Find arg(-1-1i) in [0,2pi).
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (Complex.arg (-1 - 1 * Complex.I)) = 5 * π / 4 := by
  have h1 : (-1 - 1 * Complex.I : ℂ) = ↑(√2 : ℝ) * (Complex.cos ↑(-3 * π / 4 : ℝ) + Complex.sin ↑(-3 * π / 4 : ℝ) * Complex.I) := by
    rw [← Complex.ofReal_cos, ← Complex.ofReal_sin, show (-3 * π / 4 : ℝ) = -(π - π / 4) by ring, Real.cos_neg, Real.cos_pi_sub, Real.cos_pi_div_four, Real.sin_neg, Real.sin_pi_sub, Real.sin_pi_div_four]
    norm_num [Complex.ext_iff]
    nlinarith [Real.mul_self_sqrt (show (0 : ℝ) ≤ 2 by norm_num)]
  rw [h1, Complex.arg_mul_cos_add_sin_mul_I (by positivity) ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩]
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, -1, by ring⟩
<|/tool|>
<|A|>5pi/4<|/A|><|endoftext|>
```

```lane
stage: 11.18
lane: conjugate_bridge
tool: lean
kind: value
type: record
read: $0+$1i => ($0, $1)
read: $0-$1i => ($0, -$1)
hole-type: ℝ ; ℝ
degenerate: n[1] == 0
op: search('\\d-\\d+i', q) => cx_conj_m(n1, n2)
op: cx_conj_p(n1, n2)
```

```record
stage: 11.18
lane: conjugate_bridge
seed: 32
source: sampler
tool: lean
kind: value
tokens: 80
---
Find the conjugate of z=2-3i.
<|tool|>lean
import Mathlib
theorem t : (starRingEnd ℂ) (2 - 3 * Complex.I : ℂ) = ⟨2, 3⟩ := by
  norm_num [Complex.ext_iff]
<|/tool|>
<|A|>2+3i<|/A|><|endoftext|>
```

```record
stage: 11.18
lane: conjugate_bridge
seed: 49
source: sampler
tool: lean
kind: value
tokens: 84
---
For z=-4+5i, compute conj(z).
<|tool|>lean
import Mathlib
theorem t : (starRingEnd ℂ) (-4 + 5 * Complex.I : ℂ) = ⟨-4, -5⟩ := by
  norm_num [Complex.ext_iff]
<|/tool|>
<|A|>−4−5i<|/A|><|endoftext|>
```

```lane
stage: 11.18
lane: multiply_by_i
tool: lean
kind: value
type: record
read: $0+$1i => ($0, $1)
read: $0-$1i => ($0, -$1)
hole-type: ℝ ; ℝ
degenerate: n[0] == 0 and n[1] == 0
op: search('\\d-\\d+i', q) => cx_times_i_m(n1, n2)
op: cx_times_i_p(n1, n2)
```

```record
stage: 11.18
lane: multiply_by_i
seed: 13
source: sampler
tool: lean
kind: value
tokens: 80
---
Rotate z=0+1i by the factor i.
<|tool|>lean
import Mathlib
theorem t : Complex.I * (0 + 1 * Complex.I : ℂ) = ⟨-1, 0⟩ := by
  norm_num [Complex.ext_iff]
<|/tool|>
<|A|>−1+0i<|/A|><|endoftext|>
```


```lane
stage: 11.18
lane: multiply_by_minus_i
tool: lean
kind: value
type: record
read: $0+$1i => ($0, $1)
read: $0-$1i => ($0, -$1)
hole-type: ℝ ; ℝ
degenerate: n[0] == 0 and n[1] == 0
op: search('\\d-\\d+i', q) => cx_times_neg_i_m(n1, n2)
op: cx_times_neg_i_p(n1, n2)
```

```record
stage: 11.18
lane: multiply_by_minus_i
seed: 7
source: sampler
tool: lean
kind: value
tokens: 78
---
For z=1+0i, compute -iz.
<|tool|>lean
import Mathlib
theorem t : -Complex.I * (1 + 0 * Complex.I : ℂ) = ⟨0, -1⟩ := by
  norm_num [Complex.ext_iff]
<|/tool|>
<|A|>0−1i<|/A|><|endoftext|>
```

```record
stage: 11.18
lane: multiply_by_minus_i
seed: 135
source: sampler
tool: lean
kind: value
tokens: 82
---
Rotate z=6-2i by the factor -i.
<|tool|>lean
import Mathlib
theorem t : -Complex.I * (6 - 2 * Complex.I : ℂ) = ⟨-2, -6⟩ := by
  norm_num [Complex.ext_iff]
<|/tool|>
<|A|>−2−6i<|/A|><|endoftext|>
```

```lane
stage: 11.18
lane: plane_distance
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('\\|w-z\\|', q) and search('\\d-\\d+i.*\\d-\\d+i', q) => cx_sub_norm_mm(n1, n2, n3, n4)
op: search('\\|w-z\\|', q) and search('\\d-\\d+i.*\\d\\+\\d+i', q) => cx_sub_norm_mp(n1, n2, n3, n4)
op: search('\\|w-z\\|', q) and search('\\d\\+\\d+i.*\\d-\\d+i', q) => cx_sub_norm_pm(n1, n2, n3, n4)
op: search('\\|w-z\\|', q) => cx_sub_norm_pp(n1, n2, n3, n4)
op: search('\\d-\\d+i.*\\d-\\d+i', q) => cx_dist_mm(n1, n2, n3, n4)
op: search('\\d-\\d+i.*\\d\\+\\d+i', q) => cx_dist_mp(n1, n2, n3, n4)
op: search('\\d\\+\\d+i.*\\d-\\d+i', q) => cx_dist_pm(n1, n2, n3, n4)
op: cx_dist_pp(n1, n2, n3, n4)
```

```record
stage: 11.18
lane: plane_distance
seed: 17
source: sampler
tool: lean
kind: value
tokens: 132
---
In the complex plane, compute |w-z| for z=-3+4i, w=3-4i.
<|tool|>lean
import Mathlib
theorem t : ‖(3 - 4 * Complex.I : ℂ) - (-3 + 4 * Complex.I)‖ = 10 := by
  rw [Complex.norm_def, Real.sqrt_eq_iff_mul_self_eq (Complex.normSq_nonneg _) (by positivity), Complex.normSq_apply]
  norm_num
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 11.18
lane: plane_distance
seed: 193
source: sampler
tool: lean
kind: value
tokens: 134
---
Find the distance between z=-3+4i and w=3-4i.
<|tool|>lean
import Mathlib
theorem t : dist (-3 + 4 * Complex.I : ℂ) (3 - 4 * Complex.I) = 10 := by
  rw [dist_comm, dist_eq_norm]
  rw [Complex.norm_def, Real.sqrt_eq_iff_mul_self_eq (Complex.normSq_nonneg _) (by positivity), Complex.normSq_apply]
  norm_num
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```lane
stage: 11.18
lane: plane_midpoint
tool: lean
kind: value
type: record
read: $0+$1i => ($0, $1)
read: $0-$1i => ($0, -$1)
hole-type: ℝ ; ℝ
op: search('\\(z\\+w\\)/2', q) and search('\\d-\\d+i.*\\d-\\d+i', q) => cx_half_sum_mm(n1, n2, n3, n4, n5)
op: search('\\(z\\+w\\)/2', q) and search('\\d-\\d+i.*\\d\\+\\d+i', q) => cx_half_sum_mp(n1, n2, n3, n4, n5)
op: search('\\(z\\+w\\)/2', q) and search('\\d\\+\\d+i.*\\d-\\d+i', q) => cx_half_sum_pm(n1, n2, n3, n4, n5)
op: search('\\(z\\+w\\)/2', q) => cx_half_sum_pp(n1, n2, n3, n4, n5)
op: search('\\d-\\d+i.*\\d-\\d+i', q) => cx_midpoint_mm(n1, n2, n3, n4)
op: search('\\d-\\d+i.*\\d\\+\\d+i', q) => cx_midpoint_mp(n1, n2, n3, n4)
op: search('\\d\\+\\d+i.*\\d-\\d+i', q) => cx_midpoint_pm(n1, n2, n3, n4)
op: cx_midpoint_pp(n1, n2, n3, n4)
```

```record
stage: 11.18
lane: plane_midpoint
seed: 5
source: sampler
tool: lean
kind: value
tokens: 102
---
Compute (z+w)/2 for z=0-2i, w=0+5i.
<|tool|>lean
import Mathlib
theorem t : ((0 - 2 * Complex.I : ℂ) + (0 + 5 * Complex.I)) / 2 = ⟨0, 3 / 2⟩ := by
  norm_num [Complex.ext_iff]
<|/tool|>
<|A|>0+3/2i<|/A|><|endoftext|>
```

```record
stage: 11.18
lane: plane_midpoint
seed: 129
source: sampler
tool: lean
kind: value
tokens: 116
---
In the complex plane, average z=1+2i and w=4+5i.
<|tool|>lean
import Mathlib
theorem t : midpoint ℝ (1 + 2 * Complex.I : ℂ) (4 + 5 * Complex.I) = ⟨5 / 2, 7 / 2⟩ := by
  norm_num [Complex.ext_iff, midpoint_eq_smul_add]
<|/tool|>
<|A|>5/2+7/2i<|/A|><|endoftext|>
```

```lane
stage: 11.18
lane: polar_conversion
tool: lean
kind: value
type: record
read: $0+$1i => ($0, $1)
read: $0-$1i => ($0, -$1)
hole-type: ℝ ; ℝ
op: search('cos 0', q) => cx_polar_zero_cs(n1, n2, n3)
op: search('cos pi\\+', q) => cx_polar_pi_cs(n1)
op: search('cos pi/', q) => cx_polar_pi_n_cs(n1, n2, n3)
op: search('cos \\d+pi/', q) => cx_polar_kpi_n_cs(n1, n2, n3, n4, n5)
op: search('t=0', q) => cx_polar_zero(n1, n2)
op: search('t=pi/', q) => cx_polar_pi_n(n1, n2)
op: search('t=\\d+pi/', q) => cx_polar_kpi_n(n1, n2, n3)
op: cx_polar_pi(n1)
```

```record
stage: 11.18
lane: polar_conversion
seed: 24
source: sampler
tool: lean
kind: value
tokens: 139
---
Convert 2(cos pi/3+i sin pi/3) to a+bi form.
<|tool|>lean
import Mathlib
open Real
theorem t : (2 : ℂ) * (↑(Real.cos (π / 3)) + ↑(Real.sin (π / 3)) * Complex.I) = ⟨1, √3⟩ := by
  rw [Real.cos_pi_div_three, Real.sin_pi_div_three]
  norm_num [Complex.ext_iff]
  ring
<|/tool|>
<|A|>1+sqrt(3)i<|/A|><|endoftext|>
```

```record
stage: 11.18
lane: polar_conversion
seed: 152
source: sampler
tool: lean
kind: value
tokens: 199
---
Convert 2(cos 11pi/6+i sin 11pi/6) to a+bi form.
<|tool|>lean
import Mathlib
open Real
theorem t : (2 : ℂ) * (↑(Real.cos (11 * π / 6)) + ↑(Real.sin (11 * π / 6)) * Complex.I) = ⟨√3, -1⟩ := by
  rw [show (11 * π / 6 : ℝ) = 2 * π - π / 6 by ring, Real.cos_two_pi_sub, Real.cos_pi_div_six, Real.sin_two_pi_sub, Real.sin_pi_div_six]
  norm_num [Complex.ext_iff]
  ring
<|/tool|>
<|A|>sqrt(3)−1i<|/A|><|endoftext|>
```

```lane
stage: 11.18
lane: roots_unity_mod
tool: lean
kind: value
type: expr
read: cos($0)+i sin($0) => $0
hole-type: ℝ
wording: 2
op: search('^For n=', q) => root_angle_mod_2pi(n2, n1, n3)
op: root_angle_mod_2pi_nz(n1, n2)
```

```record
stage: 11.18
lane: roots_unity_mod
seed: 9
source: sampler
tool: lean
kind: value
tokens: 133
---
For n=3, k=0, give the root angle in [0,2pi).
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (2 * π * 0 / 3) = 0 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 0, by ring⟩
<|/tool|>
<|A|>cos(0)+i sin(0)<|/A|><|endoftext|>
```

```record
stage: 11.18
lane: roots_unity_mod
seed: 50
source: sampler
tool: lean
kind: value
tokens: 139
---
For n=6, k=7, give the root angle in [0,2pi).
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (2 * π * 7 / 6) = π / 3 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 1, by ring⟩
<|/tool|>
<|A|>cos(pi/3)+i sin(pi/3)<|/A|><|endoftext|>
```

```lane
stage: 11.18
lane: modulus_bridge
tool: lean
kind: value
type: expr
hole-type: ℝ
op: search('distance from 0', q) and search('\\d-\\d+i', q) => cx_dist_zero_m(n1, n2, n3)
op: search('distance from 0', q) => cx_dist_zero_p(n1, n2, n3)
op: search('\\d-\\d+i', q) => cx_norm_m(n1, n2)
op: cx_norm_p(n1, n2)
```

```record
stage: 11.18
lane: modulus_bridge
seed: 20
source: beside
tool: lean
kind: value
note: §8 B-7: 19/36 draws lie on an axis, so the modulus is printed; z=5+0i is changed to 5+12i
tokens: 126
---
What is the distance from 0 to z=5+12i?
<|tool|>lean
import Mathlib
theorem t : dist (0 : ℂ) (5 + 12 * Complex.I) = 13 := by
  rw [dist_comm, dist_zero_right]
  rw [Complex.norm_def, Real.sqrt_eq_iff_mul_self_eq (Complex.normSq_nonneg _) (by positivity), Complex.normSq_apply]
  norm_num
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

**11.19 statement.** A matrix is `!![a, b; c, d]`, its determinant `Matrix.det` (`Matrix.det_fin_two_of`), a product `Matrix.mulVec M ![x, y]`; a vector norm is `‖!₂[x, y]‖`; inner products are `inner ℝ u v` (`PiLp.inner_apply`). Verdicts state the relation (`= 0`, `IsUnit`) or its negation.

```lane
stage: 11.19
lane: determinant_orientation
tool: lean
kind: value
type: expr
hole-type: ℝ
exclude: search('sgn', q)
op: search('2 by 2', q) => mat_det_dims(n1, n2, n3, n4, n5, n6)
op: mat_det(n1, n2, n3, n4)
```

```record
stage: 11.19
lane: determinant_orientation
seed: 7
source: sampler
tool: lean
kind: value
tokens: 99
---
Evaluate the determinant of the 2 by 2 transform $(1,2;3,4)$.
<|tool|>lean
import Mathlib
theorem t : Matrix.det (!![1, 2; 3, 4] : Matrix (Fin 2) (Fin 2) ℝ) = -2 := by
  rw [Matrix.det_fin_two_of]
  norm_num
<|/tool|>
<|A|>−2<|/A|><|endoftext|>
```

```record
stage: 11.19
lane: determinant_orientation
seed: 96
source: sampler
tool: lean
kind: value
tokens: 106
---
Evaluate the determinant of the 2 by 2 transform $(99,1;100,2)$.
<|tool|>lean
import Mathlib
theorem t : Matrix.det (!![99, 1; 100, 2] : Matrix (Fin 2) (Fin 2) ℝ) = 98 := by
  rw [Matrix.det_fin_two_of]
  norm_num
<|/tool|>
<|A|>98<|/A|><|endoftext|>
```

```lane
stage: 11.19
lane: matrix_transform
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: search('2 by 2', q) => mat_mulvec_dims_vfirst(n1, n2, n3, n4, n5, n6, n7, n8)
op: search('image of vector', q) => mat_mulvec_vfirst(n1, n2, n3, n4, n5, n6)
op: mat_mulvec(n1, n2, n3, n4, n5, n6)
```

```record
stage: 11.19
lane: matrix_transform
seed: 25
source: sampler
tool: lean
kind: value
tokens: 121
---
Compute the image of vector $(3,4)$ under $(−1,0;0,1)$.
<|tool|>lean
import Mathlib
theorem t : Matrix.mulVec (!![-1, 0; 0, 1] : Matrix (Fin 2) (Fin 2) ℝ) ![3, 4] = ![-3, 4] := by
  ext i
  fin_cases i <;> norm_num [Matrix.mulVec, dotProduct]
<|/tool|>
<|A|>(−3,4)<|/A|><|endoftext|>
```

```record
stage: 11.19
lane: matrix_transform
seed: 92
source: sampler
tool: lean
kind: value
tokens: 133
---
Evaluate the 2 by 2 transform $M(99,1)$ where $M=(2,0;0,3)$.
<|tool|>lean
import Mathlib
theorem t : Matrix.mulVec (!![2, 0; 0, 3] : Matrix (Fin 2) (Fin 2) ℝ) ![99, 1] = ![198, 3] := by
  ext i
  fin_cases i <;> norm_num [Matrix.mulVec, dotProduct]
<|/tool|>
<|A|>(198,3)<|/A|><|endoftext|>
```

```lane
stage: 11.19
lane: norm_compute
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == 0 or n[1] == 0
op: vec_norm(n1, n2)
```

```record
stage: 11.19
lane: norm_compute
seed: 18
source: sampler
tool: lean
kind: value
tokens: 120
---
Evaluate the vector length for coordinates $(3,4)$.
<|tool|>lean
import Mathlib
theorem t : ‖(!₂[3, 4] : EuclideanSpace ℝ (Fin 2))‖ = 5 := by
  rw [EuclideanSpace.norm_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by positivity)]
  norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 11.19
lane: norm_compute
seed: 102
source: sampler
tool: lean
kind: value
tokens: 126
---
What is the length of $v=(20,21)$?
<|tool|>lean
import Mathlib
theorem t : ‖(!₂[20, 21] : EuclideanSpace ℝ (Fin 2))‖ = 29 := by
  rw [EuclideanSpace.norm_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by positivity)]
  norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
<|/tool|>
<|A|>29<|/A|><|endoftext|>
```

```lane
stage: 11.19
lane: rotation_matrix_quadrant
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: search('^Compute|^Use the', q) => rotation_matrix_mulvec(n1, n2, n3)
op: rotation_matrix_mulvec(n3, n1, n2)
```

```record
stage: 11.19
lane: rotation_matrix_quadrant
seed: 9
source: sampler
tool: lean
kind: value
tokens: 155
---
Find the image of $(99,1)$ under $π/2$ rotation.
<|tool|>lean
import Mathlib
open Real
theorem t : Matrix.mulVec !![Real.cos (π / 2), -Real.sin (π / 2); Real.sin (π / 2), Real.cos (π / 2)] ![99, 1] = ![-1, 99] := by
  rw [Real.cos_pi_div_two, Real.sin_pi_div_two]
  ext i
  fin_cases i <;> simp [Matrix.mulVec, dotProduct]
<|/tool|>
<|A|>(−1,99)<|/A|><|endoftext|>
```

```record
stage: 11.19
lane: rotation_matrix_quadrant
seed: 83
source: sampler
tool: lean
kind: value
tokens: 156
---
Rotate point $(0,10)$ by $π/2$ about the origin.
<|tool|>lean
import Mathlib
open Real
theorem t : Matrix.mulVec !![Real.cos (π / 2), -Real.sin (π / 2); Real.sin (π / 2), Real.cos (π / 2)] ![0, 10] = ![-10, 0] := by
  rw [Real.cos_pi_div_two, Real.sin_pi_div_two]
  ext i
  fin_cases i <;> simp [Matrix.mulVec, dotProduct]
<|/tool|>
<|A|>(−10,0)<|/A|><|endoftext|>
```

```lane
stage: 11.19
lane: vector_displacement
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
degenerate: len(n) != 4 or any(x >= 999 for x in n)
op: search('adding', q) => pt_add_vector(n3, n4, n1, n2)
op: pt_add_vector(n1, n2, n3, n4)
```

```record
stage: 11.19
lane: vector_displacement
seed: 2
source: sampler
tool: lean
kind: value
tokens: 108
---
What point results from adding $v=(9,−10)$ to $P=(9,−9)$?
<|tool|>lean
import Mathlib
theorem t : (!₂[9, -9] : EuclideanSpace ℝ (Fin 2)) + !₂[9, -10] = !₂[18, -19] := by
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>(18,−19)<|/A|><|endoftext|>
```

```record
stage: 11.19
lane: vector_displacement
seed: 336
source: sampler
tool: lean
kind: value
tokens: 119
---
Point $P=(−9,−100)$ moves by vector $v=(9,−10)$. Find $Q=P+v$.
<|tool|>lean
import Mathlib
theorem t : (!₂[-9, -100] : EuclideanSpace ℝ (Fin 2)) + !₂[9, -10] = !₂[0, -110] := by
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>(0,−110)<|/A|><|endoftext|>
```

```lane
stage: 11.19
lane: cauchy_schwarz_equality
tool: lean
kind: verdict
type: true => label
type: false => label
op: cauchy_schwarz_equality_verdict(n1, n2, n3, n4)
```

```record
stage: 11.19
lane: cauchy_schwarz_equality
seed: 20
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws false; u=(−1,0), v=(1,0) are changed to (1,2), (2,1)
tokens: 176
---
Check equality in Cauchy-Schwarz for $u=(1,2)$, $v=(2,1)$.
<|tool|>lean
import Mathlib
theorem t : inner ℝ (!₂[1, 2] : EuclideanSpace ℝ (Fin 2)) !₂[2, 1] ^ 2 ≠ inner ℝ (!₂[1, 2] : EuclideanSpace ℝ (Fin 2)) !₂[1, 2] * inner ℝ (!₂[2, 1] : EuclideanSpace ℝ (Fin 2)) !₂[2, 1] := by
  simp only [PiLp.inner_apply, Fin.sum_univ_two]
  norm_num
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```lane
stage: 11.19
lane: dot_perpendicular
tool: lean
kind: verdict
type: true => label
type: false => label
op: perpendicular_verdict(n1, n2, n3, n4)
```

```record
stage: 11.19
lane: dot_perpendicular
seed: 140
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws false; v=(−4,3) is changed to (4,3)
tokens: 103
---
Are vectors $u=(3,4)$ and $v=(4,3)$ perpendicular?
<|tool|>lean
import Mathlib
theorem t : inner ℝ (!₂[3, 4] : EuclideanSpace ℝ (Fin 2)) !₂[4, 3] ≠ 0 := by
  simp only [PiLp.inner_apply, Fin.sum_univ_two]
  norm_num
<|/tool|>
<|A|>false<|/A|><|endoftext|>
```

```lane
stage: 11.19
lane: inverse_matrix_gate
tool: lean
kind: verdict
type: true => label
type: false => label
op: invertible_matrix_verdict(n1, n2, n3, n4)
```

```record
stage: 11.19
lane: inverse_matrix_gate
seed: 30
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws an invertible matrix; M=(0,0;1,9) is changed to (2,1;1,1)
tokens: 108
---
Is $M=(2,1;1,1)$ invertible?
<|tool|>lean
import Mathlib
theorem t : IsUnit (!![2, 1; 1, 1] : Matrix (Fin 2) (Fin 2) ℝ) := by
  rw [Matrix.isUnit_iff_isUnit_det, Matrix.det_fin_two_of, isUnit_iff_ne_zero]
  norm_num
<|/tool|>
<|A|>true<|/A|><|endoftext|>
```

```lane
stage: 11.19
lane: parametric_line_point
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: line_point(n1, n2, n3, n4, n5)
```

```record
stage: 11.19
lane: parametric_line_point
seed: 157
source: beside
tool: lean
kind: value
note: §8 B-7: 23/36 draws print the answer (t = 0, or P = 0 with t = 1); L(0) is changed to L(2)
tokens: 123
---
On line $L(t)=P+tv$, with $P=(1,−1)$, $v=(2,3)$, find $L(2)$.
<|tool|>lean
import Mathlib
theorem t : (!₂[1, -1] : EuclideanSpace ℝ (Fin 2)) + (2 : ℝ) • !₂[2, 3] = !₂[5, 5] := by
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>(5, 5)<|/A|><|endoftext|>
```

```lane
stage: 11.19
lane: projection_exact
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: vec_projection(n1, n2, n3, n4)
```

```record
stage: 11.19
lane: projection_exact
seed: 125
source: beside
tool: lean
kind: value
note: §8 B-2: u is parallel to v on every draw; u=(3,6) is changed to (3,1)
tokens: 184
---
Compute $p_v(u)$ for $u=(3,1)$, $v=(1,2)$.
<|tool|>lean
import Mathlib
theorem t : (inner ℝ (!₂[3, 1] : EuclideanSpace ℝ (Fin 2)) !₂[1, 2] / inner ℝ (!₂[1, 2] : EuclideanSpace ℝ (Fin 2)) !₂[1, 2]) • (!₂[1, 2] : EuclideanSpace ℝ (Fin 2)) = !₂[1, 2] := by
  simp only [PiLp.inner_apply, Fin.sum_univ_two]
  ext i
  fin_cases i <;> norm_num
<|/tool|>
<|A|>(1, 2)<|/A|><|endoftext|>
```

## 6. Contract check

Each op reads the numbers in question order. 11.18 prints complex numbers as plain text, so the transcriber gives
magnitudes only for the imaginary part; the op line picks the op whose name carries the sign (`cx_conj_m` for a − b i)
by the question's text (`search('\\d-\\d+i', q)`). The interval ops pick the bracket kind by the question's text.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Single-label verdict lanes: 11.19 `cauchy_schwarz_equality` (24/24), `dot_perpendicular` (42/42), `inverse_matrix_gate` (37/37). The sibling draws both labels under one template; the ops `cauchy_schwarz_equality_verdict`, `perpendicular_verdict` and `invertible_matrix_verdict` state both outcomes. | census seeds 1-400; W-G11 harness: every census draw and both exemplar polarities kernel-checked | blocks |
| B-2 | 11.19 `projection_exact` draws u parallel to v on 39/39 draws, so p_v(u) = u is printed. The sibling draws u not parallel to v. | census seeds 1-400 | blocks |
| B-3 | 11.14 lanes answer the name of a theorem (7 lanes, 41-69 draws each, 1-2 instances): a route name, not a value (STYLE §6.2; method selection is RL's job). | census seeds 1-400 | blocks |
| B-4 | 11.17 `real_membership` ("Is (0,0) in R?") and `rn_membership_gate` ("(7,-4) in R^4?") ask whether an object has a type. In Lean the `false` outcome is a type error, not a provable negation. | lean/p/none_evidence.lean N1, N2: `failed to synthesize Membership (ℝ × ℝ) (Set ℝ)` and `Membership (Fin 2 → ℝ) (Set (Fin 4 → ℝ))` | blocks |
| B-5 | Copies: 11.17 `locus_line` ("the locus y=5" answers y=5, 18/18), 11.18 `rect_components` (Re or Im of a printed a ± b i, 43/43), 11.17 `interval_empty` (constant ∅ on 24/24; a non-empty interval's set is the interval itself, also printed). | census seeds 1-400 | blocks |
| B-6 | 11.17 `locus_circle` answers an equation ((x-2)^2+(y+1)^2=9): every equivalent equation proves the same set, so no statement pins the printed form. | census seeds 1-400 | blocks |
| B-7 | More than half of a lane is degenerate (STYLE §6.4: no `degenerate:` predicate): 11.17 `cartesian_to_polar` (21/32: (4,0) and (0,0) print the answer, (0,-2) needs an angle range the question does not state), 11.18 `modulus_bridge` (19/36 on an axis, the modulus is printed), 11.19 `parametric_line_point` (23/36: t = 0 prints P, P = 0 and t = 1 print v). The sibling draws points off the axes and t ∉ {0, 1}. | census seeds 1-400 | blocks |
| B-8 | 11.19 `projection_zero_reject` answers `undefined` for v = 0 (30/30): Lean's division makes the projection 0, so `undefined` cannot be stated; `cauchy_schwarz_check` answers true on 23/23 draws (the inequality is a theorem, so no sibling draws false). | lean/p/none_evidence.lean N3 (errors=0 on that line); census seeds 1-400 | blocks |
| B-9 | 11.19 `determinant_orientation`: the sgn template answers the determinant, not its sign (7/35 draws). Dropped by `exclude:`. | census seeds 1-400 | does not block |
| B-10 | Comma-run lists read ambiguously: 11.19 `cauchy_schwarz_equality` 7/24, `inverse_matrix_gate` 9/37 (`(99,100)`), `vector_displacement` (`(−99,999)` merges). `vector_displacement` drops them by `degenerate:`. | W-G11 harness: unreadable on those draws | does not block |
| B-11 | Small instance pools and modal shares over 50% (D-83): 11.17 `distance` (4), `midpoint` (4), `point_plus_vector` (3, modal 55%), `vector_from_points` (3), `interval_endpoint` (modal 64%), `zero_vector_gate` (modal 67%), `set_builder_roster` (modal 50%); 11.18 lanes (4-12); 11.19 `norm_compute` (4). The sibling draws more instances. | census seeds 1-400 | does not block |
| B-12 | 11.18 `roots_unity_mod` writes "the 9-th 8-th roots" (garbled ordinal) on one template. | census seeds 1-400 | does not block |
| B-13 | Kept coincidences: 11.19 `matrix_transform` 3/31 (M = (1,0;3,1) fixes v = (0,9)), 11.18 `argument_gate` 6/29 (arg of a positive real is 0, the printed imaginary part). The value is computed. | AFTER admission seeds 1-400, compare_admission.py leak column, hand-read | does not block |

## 9. Conventions

- Polar coordinates are `(r * Real.cos t, r * Real.sin t)`; an argument is principal (`Complex.arg`) unless the question states [0, 2pi).
- The 11.17 interval and zero-vector verdicts use the labels `true`/`false` of the DSL.

## 10. Open questions for the maintainer

- 11.18 `conjugate_bridge`, `multiply_by_i` and `multiply_by_minus_i` change only signs and order of printed numbers; they are kept as records (one transformation each). A ruling that such lanes are copies would move them to `none`.

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G11).
- Lean: every admitted draw's record and its `u`/`ht` (and `w`, `r1`, `r2` where the op writes them) were checked on the 3070 by admission; the beside records were checked by the linter's Lean pass and by the W-G11 harness.
- Review-only rules of STYLE §10: that each statement says what the question says (the faithfulness of a hypothesis such as `Wbtw ℝ A G M` for "G lies on median AM") is read by a reviewer, not checked.
- No sibling generator exists for any `beside` row; each beside record is a design exemplar (STYLE §6.3).
