# Trace family: geometry.missing_topics, band 9 (Heron, angle bisector)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-08, W-G10); the `lint_records.py` result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G10 (Spec 03 stage building, T-703). Date: 2026-10-08. Measured at `a5a25a8` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5) over the
Heron, bisector and triangle ops of `ops/lean_geometry.py`. The module
`geometry/missing_topics.py` also registers 10.8-10.11; those stages are in
[band-10-circle-geometry/missing-topics.md](../band-10-circle-geometry/missing-topics.md)
(STYLE §8.3: one coverage block per module and band).

**Result.** 16 lanes. 8 `record`, 7 `beside`, 1 `none`. Every record lane
was emitted for every admitted draw of seeds 1-400 and every emitted record
was checked by the Lean kernel (empty response) on the 3070.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 9.8 | Heron's formula | `heron_exact_area_9_8` (`HeronExactAreaGenerator`) | three side lengths; the area is `|ω(B − A, C − A)| / 2` |
| 9.9 | angle bisector theorem | `angle_bisector_theorem_9_9` (`AngleBisectorTheoremGenerator`) | a cevian `AD` with `∠BAD = ∠DAC`; `BD · AC = DC · AB` |

```coverage
module: geometry/missing_topics.py
stages: 9.8 9.9
stage | lane | tool | status | note
9.8 | semiperimeter | lean | record | 3 instances, modal 38%
9.8 | perimeter_from_semiperimeter | lean | record | 3 instances, modal 36%; `u` uses the equilateral triangle of side 2s/3
9.8 | area_squared | lean | record | 3 instances, modal 38%
9.8 | integer_area | lean | record | 3 instances, modal 38%
9.8 | surd_area | lean | record | 3 instances, modal 43%
9.8 | near_boundary_surd | lean | none | constant answer 1,500√83,333 on 47/47 draws; fold into surd_area (§8 B-3)
9.8 | validate_sides | lean | beside | one label on 42/42 draws (§8 B-1); over 512: the valid polarity builds the triangle (C from three distances, a square root) and proves it is not collinear; Mathlib has no lemma that three lengths with the strict triangle inequality form a triangle
9.8 | reject_degenerate_sides | lean | beside | one label on 55/55 draws, all equality cases (§8 B-1, B-2); over 512: as validate_sides, the valid polarity builds the triangle
9.9 | recover_whole_side | lean | record | 4 instances, modal 34%; the bisector is not a hypothesis (§8 B-6)
9.9 | equal_sides_midpoint | lean | record | 3 instances, modal 34%
9.9 | fractional_split_from_ratio | lean | record | 3 instances, modal 36%; over 512: Mathlib has no angle-bisector ratio lemma (`Angle/Bisector.lean` proves only equal distances to the two lines), so the proof is two laws of sines and the supplementary angles at D
9.9 | split_opposite_side | lean | beside | no draw is a triangle (§8 B-4); over 512: the bisector theorem from two laws of sines, as fractional_split_from_ratio
9.9 | recover_ab | lean | beside | no draw is a triangle (§8 B-4); over 512: the bisector theorem from two laws of sines, as fractional_split_from_ratio
9.9 | recover_side | lean | beside | no draw is a triangle (§8 B-4); over 512: the bisector theorem from two laws of sines, as fractional_split_from_ratio
9.9 | bisector_check | lean | beside | one label on 42/42 draws, no draw is a triangle, the DSL answer is false (§8 B-4, B-5); over 512: the valid polarity builds the triangle and the bisector point with the half-angle construction (no Mathlib lemma gives a point with ∠BAD = ∠DAC)
9.9 | reject_bad_split | lean | beside | one label on 55/55 draws, no draw is a triangle (§8 B-4, B-5); over 512: as bisector_check
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1). The statements are about
points of `EuclideanSpace ℝ (Fin 2)`: distances, `Sbtw`, unoriented angles
`∠`, `Collinear`, and the area form of an orientation for the area.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 2` (working tree on `a5a25a8`).

```text
stage 9.8  generator 0 heron_exact_area_9_8  class olympiad_data.generators.geometry.missing_topics.HeronExactAreaGenerator

===== seed 1  generator 0 heron_exact_area_9_8  lane semiperimeter  tokens 126  answer '150'
Before applying Heron's formula to sides $99$, $100$, $101$, what is the semiperimeter.
<|S|>
<|0|> given: triangle_sides(a,b,c)
<|1|> goal: semiperimeter
<|2|> use: heron_formula_setup
<|3|> fact: s=(a+b+c)/2
<|4|> $s=(a+b+c)/2$
<|5|> $s=(99+100+101)/2$
<|6|> $s=150$
<|/S|>
<|A|>
150
<|/A|>

===== seed 2  generator 0 heron_exact_area_9_8  lane integer_area  tokens 149  answer '84'
Triangle $ABC$ has integer-area side lengths $13$, $14$, and $15$. Recover its exact area.
<|S|>
<|0|> given: triangle_sides(a,b,c)
<|1|> goal: area(ABC)
<|2|> use: heron_formula
<|3|> fact: integer-area_case_uses_K^2=s(s-a)(s-b)(s-c)
<|4|> $K²=s(s−a)(s−b)(s−c)$
<|5|> $s=(13+14+15)/2=21$
<|6|> $K=84$
<|/S|>
<|A|>
84
<|/A|>
```

```text
stage 9.9  generator 0 angle_bisector_theorem_9_9  class olympiad_data.generators.geometry.missing_topics.AngleBisectorTheoremGenerator

===== seed 1  generator 0 angle_bisector_theorem_9_9  lane recover_ab  tokens 119  answer '9'
Angle bisector $AD$ gives $BD=18$, $DC=20$, and $AC=10$. Solve for $AB$.
<|S|>
<|0|> given: angle_bisector(AD), BD/DC known
<|1|> goal: AB
<|2|> use: angle_bisector_theorem
<|3|> fact: AB/AC=BD/DC
<|4|> $x/10=18/20$
<|5|> $x=10·18/20$
<|6|> $AB=9$
<|/S|>
<|A|>
9
<|/A|>

===== seed 2  generator 0 angle_bisector_theorem_9_9  lane split_opposite_side  tokens 147  answer '18, 20'
In triangle $ABC$, angle bisector $AD$ meets $BC$. If $AB=9$, $AC=10$, and $BC=38$. Recover $BD$ and $DC$.
<|S|>
<|0|> given: angle_bisector(AD)
<|1|> goal: BD, DC
<|2|> use: angle_bisector_theorem
<|3|> fact: BD/DC=AB/AC
<|4|> $BD/DC=AB/AC$
<|5|> $BD=38·9/(9+10)=18$
<|6|> $DC=38·10/(9+10)=20$
<|/S|>
<|A|>
18, 20
<|/A|>
```

## 4. Instance and IR

- 9.8: `a := BC`, `b := CA`, `c := AB`, `s := (a + b + c) / 2`, `K² := s(s − a)(s − b)(s − c)`. `answer_type`: an exact real (`expr`), compared by STYLE §7 `expr`.
- 9.9: `AB`, `AC`, `BC`, `BD`, `DC` with `BD + DC = BC` and `BD · AC = DC · AB`. Pair answers (`BD, DC`) are `record` with `read: $0, $1 => ($0, $1)`.
- The generator draws each lane from 3 or 4 fixed instances (`missing_topics.py`, the `_choice` tuples of each lane). §8 B-4 is the migration note for 9.9.

## 5. Tool records

**9.8 statement.** The triangle is three points with the three distances as
hypotheses (`h1 : dist B C = a`, `h2 : dist C A = b`, `h3 : dist A B = c`).
The area is `|o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2` for an orientation `o` (the
area form is the plane's signed area; Mathlib has no triangle-area constant).
The proof is Heron's identity in the form Mathlib proves:
`o.inner_sq_add_areaForm_sq` gives `⟪B − A, C − A⟫² + ω² = |AB|²|AC|²`, and
`norm_sub_sq_real` gives the inner product from the three distances. `u`
places `A = 0`, `B = (c, 0)` and `C` at the point the three distances fix.

```lane
stage: 9.8
lane: semiperimeter
tool: lean
kind: value
type: expr
hole-type: ℝ
op: triangle_semiperimeter(n1, n2, n3)
```

```record
stage: 9.8
lane: semiperimeter
seed: 1
source: sampler
tool: lean
kind: value
tokens: 144
---
Before applying Heron's formula to sides $99$, $100$, $101$, what is the semiperimeter.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 99) (h2 : dist C A = 100) (h3 : dist A B = 101) : (dist B C + dist C A + dist A B) / 2 = 150 := by
  rw [h1, h2, h3]
  norm_num
<|/tool|>
<|A|>150<|/A|><|endoftext|>
```


```lane
stage: 9.8
lane: perimeter_from_semiperimeter
tool: lean
kind: value
type: expr
hole-type: ℝ
op: perimeter_from_semiperimeter(n1)
```

```record
stage: 9.8
lane: perimeter_from_semiperimeter
seed: 9
source: sampler
tool: lean
kind: value
tokens: 102
---
A Heron setup has semiperimeter $150$. Give the triangle perimeter.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : (dist B C + dist C A + dist A B) / 2 = 150) : dist B C + dist C A + dist A B = 300 := by
  linarith
<|/tool|>
<|A|>300<|/A|><|endoftext|>
```

```record
stage: 9.8
lane: perimeter_from_semiperimeter
seed: 11
source: sampler
tool: lean
kind: value
tokens: 103
---
A Heron setup has semiperimeter $150$. Solve for the triangle perimeter.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : (dist B C + dist C A + dist A B) / 2 = 150) : dist B C + dist C A + dist A B = 300 := by
  linarith
<|/tool|>
<|A|>300<|/A|><|endoftext|>
```

```lane
stage: 9.8
lane: area_squared
tool: lean
kind: value
type: expr
hole-type: ℝ
op: heron_area_squared(n1, n2, n3)
```

```record
stage: 9.8
lane: area_squared
seed: 3
source: sampler
tool: lean
kind: value
tokens: 436
---
For a triangle with sides $99$, $100$, and $101$, find $K²$ from Heron's formula.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 99) (h2 : dist C A = 100) (h3 : dist A B = 101) : (|o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2) ^ 2 = 18742500 := by
  have h4 := o.inner_sq_add_areaForm_sq (B -ᵥ A) (C -ᵥ A)
  have h5 := norm_sub_sq_real (B -ᵥ A) (C -ᵥ A)
  rw [vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h1, h2, dist_comm B A, h3] at h5
  rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h2, dist_comm B A, h3] at h4
  have h6 : inner ℝ (B -ᵥ A) (C -ᵥ A) = 5200 := by linarith
  rw [h6] at h4
  rw [div_pow, sq_abs]
  linarith
<|/tool|>
<|A|>18,742,500<|/A|><|endoftext|>
```

```record
stage: 9.8
lane: area_squared
seed: 114
source: sampler
tool: lean
kind: value
tokens: 437
---
For a triangle with sides $99$, $100$, and $101$, what is $K²$ from Heron's formula.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 99) (h2 : dist C A = 100) (h3 : dist A B = 101) : (|o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2) ^ 2 = 18742500 := by
  have h4 := o.inner_sq_add_areaForm_sq (B -ᵥ A) (C -ᵥ A)
  have h5 := norm_sub_sq_real (B -ᵥ A) (C -ᵥ A)
  rw [vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h1, h2, dist_comm B A, h3] at h5
  rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h2, dist_comm B A, h3] at h4
  have h6 : inner ℝ (B -ᵥ A) (C -ᵥ A) = 5200 := by linarith
  rw [h6] at h4
  rw [div_pow, sq_abs]
  linarith
<|/tool|>
<|A|>18,742,500<|/A|><|endoftext|>
```

```lane
stage: 9.8
lane: integer_area
tool: lean
kind: value
type: expr
hole-type: ℝ
op: heron_area(n1, n2, n3)
```

```record
stage: 9.8
lane: integer_area
seed: 2
source: sampler
tool: lean
kind: value
tokens: 440
---
Triangle $ABC$ has integer-area side lengths $13$, $14$, and $15$. Recover its exact area.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 13) (h2 : dist C A = 14) (h3 : dist A B = 15) : |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = 84 := by
  have h4 := o.inner_sq_add_areaForm_sq (B -ᵥ A) (C -ᵥ A)
  have h5 := norm_sub_sq_real (B -ᵥ A) (C -ᵥ A)
  rw [vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h1, h2, dist_comm B A, h3] at h5
  rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h2, dist_comm B A, h3] at h4
  have h6 : inner ℝ (B -ᵥ A) (C -ᵥ A) = 126 := by linarith
  rw [h6] at h4
  rw [div_eq_iff two_ne_zero, ← sq_eq_sq₀ (abs_nonneg _) (by positivity), sq_abs]
  linarith
<|/tool|>
<|A|>84<|/A|><|endoftext|>
```

```record
stage: 9.8
lane: integer_area
seed: 215
source: sampler
tool: lean
kind: value
tokens: 484
---
Triangle $ABC$ has integer-area side lengths $99$, $100$, and $101$. What is its exact area.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 99) (h2 : dist C A = 100) (h3 : dist A B = 101) : |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = 1050 * √17 := by
  have h4 := o.inner_sq_add_areaForm_sq (B -ᵥ A) (C -ᵥ A)
  have h5 := norm_sub_sq_real (B -ᵥ A) (C -ᵥ A)
  rw [vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h1, h2, dist_comm B A, h3] at h5
  rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h2, dist_comm B A, h3] at h4
  have h6 : inner ℝ (B -ᵥ A) (C -ᵥ A) = 5200 := by linarith
  rw [h6] at h4
  rw [div_eq_iff two_ne_zero, ← sq_eq_sq₀ (abs_nonneg _) (by positivity), sq_abs]
  nlinarith [Real.sq_sqrt (show (0 : ℝ) ≤ 17 by norm_num)]
<|/tool|>
<|A|>1,050√17<|/A|><|endoftext|>
```

```lane
stage: 9.8
lane: surd_area
tool: lean
kind: value
type: expr
hole-type: ℝ
op: heron_area(n1, n2, n3)
```

```record
stage: 9.8
lane: surd_area
seed: 6
source: sampler
tool: lean
kind: value
tokens: 460
---
Triangle $ABC$ has side lengths $5$, $6$, and $7$. Compute its exact surd area.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 5) (h2 : dist C A = 6) (h3 : dist A B = 7) : |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = 6 * √6 := by
  have h4 := o.inner_sq_add_areaForm_sq (B -ᵥ A) (C -ᵥ A)
  have h5 := norm_sub_sq_real (B -ᵥ A) (C -ᵥ A)
  rw [vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h1, h2, dist_comm B A, h3] at h5
  rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h2, dist_comm B A, h3] at h4
  have h6 : inner ℝ (B -ᵥ A) (C -ᵥ A) = 30 := by linarith
  rw [h6] at h4
  rw [div_eq_iff two_ne_zero, ← sq_eq_sq₀ (abs_nonneg _) (by positivity), sq_abs]
  nlinarith [Real.sq_sqrt (show (0 : ℝ) ≤ 6 by norm_num)]
<|/tool|>
<|A|>6√6<|/A|><|endoftext|>
```

```record
stage: 9.8
lane: surd_area
seed: 28
source: sampler
tool: lean
kind: value
tokens: 503
---
Triangle $ABC$ has side lengths $999$, $1,000$, and $1,001$. Recover its exact surd area.
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist B C = 999) (h2 : dist C A = 1000) (h3 : dist A B = 1001) : |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = 1500 * √83333 := by
  have h4 := o.inner_sq_add_areaForm_sq (B -ᵥ A) (C -ᵥ A)
  have h5 := norm_sub_sq_real (B -ᵥ A) (C -ᵥ A)
  rw [vsub_sub_vsub_cancel_right, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h1, h2, dist_comm B A, h3] at h5
  rw [← dist_eq_norm_vsub, ← dist_eq_norm_vsub, h2, dist_comm B A, h3] at h4
  have h6 : inner ℝ (B -ᵥ A) (C -ᵥ A) = 502000 := by linarith
  rw [h6] at h4
  rw [div_eq_iff two_ne_zero, ← sq_eq_sq₀ (abs_nonneg _) (by positivity), sq_abs]
  nlinarith [Real.sq_sqrt (show (0 : ℝ) ≤ 83333 by norm_num)]
<|/tool|>
<|A|>1,500√83,333<|/A|><|endoftext|>
```

**9.8 verdicts (beside).** The proposition is "a triangle with these sides
exists": `∃ A B C : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ …`.
`valid` builds it with the 9.8 figure; `reject` takes the longest side, and
shows the triangle inequality is violated strictly or, on equality,
that `dist_add_dist_eq_iff` makes the three points collinear.

```lane
stage: 9.8
lane: validate_sides
tool: lean
kind: verdict
type: valid triangle sides => label
type: reject triangle sides => label
op: triangle_sides_verdict(n1, n2, n3)
```

```record
stage: 9.8
lane: validate_sides
seed: 13
source: beside
tool: lean
kind: verdict
note: §8 B-1, B-2: the old lane never draws a reject; 29 is changed to 42 (20 + 21 < 42), a strict violation
tokens: 164
---
Sides $20$, $21$, and $42$ are proposed before Heron's formula. Find whether they form a triangle.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist B C = 20 ∧ dist C A = 21 ∧ dist A B = 42 := by
  rintro ⟨A, B, C, -, h1, h2, h3⟩
  linarith [dist_triangle A C B, dist_comm A C, dist_comm C B]
<|/tool|>
<|A|>reject triangle sides<|/A|><|endoftext|>
```

```lane
stage: 9.8
lane: reject_degenerate_sides
tool: lean
kind: verdict
type: valid triangle sides => label
type: reject triangle sides => label
op: triangle_sides_verdict(n1, n2, n3)
```

```record
stage: 9.8
lane: reject_degenerate_sides
seed: 34
source: beside
tool: lean
kind: verdict
note: §8 B-1: the old lane never draws a valid triple; 12 is changed to 11 (5 + 7 > 11)
tokens: 711
---
Sides $5$, $7$, and $11$ are proposed for a Heron-area problem. Determine the precondition.
<|tool|>lean
import Mathlib
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist B C = 5 ∧ dist C A = 7 ∧ dist A B = 11 := by
  obtain ⟨y, k1, k2⟩ : ∃ y : ℝ, 0 < y ∧ y ^ 2 = 2691 / 484 := ⟨√(2691 / 484), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩
  have k3 : ∀ (p q : EuclideanSpace ℝ (Fin 2)) (r : ℝ), 0 ≤ r → (p 0 - q 0) ^ 2 + (p 1 - q 1) ^ 2 = r ^ 2 → dist p q = r := by
    intro p q r k4 k5
    rw [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, Real.dist_eq, sq_abs, sq_abs, k5, Real.sqrt_sq k4]
  refine ⟨0, !₂[11, 0], !₂[145 / 22, y], ?_, k3 _ _ _ (by norm_num) (by simp; nlinarith [k2]), k3 _ _ _ (by norm_num) (by simp; nlinarith [k2]), k3 _ _ _ (by norm_num) (by simp)⟩
  intro k6
  obtain ⟨v, k7⟩ := (collinear_iff_of_mem (p₀ := (0 : EuclideanSpace ℝ (Fin 2))) (by simp)).1 k6
  obtain ⟨m, k8⟩ := k7 !₂[11, 0] (by simp)
  obtain ⟨n, k9⟩ := k7 !₂[145 / 22, y] (by simp)
  have e1 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k8
  have e2 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k8
  have e3 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k9
  have e4 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k9
  simp at e1 e2 e3 e4
  rcases e2 with e2 | e2
  · simp [e2] at e1
  · rw [e2, mul_zero] at e4; linarith [k1]
<|/tool|>
<|A|>valid triangle sides<|/A|><|endoftext|>
```

**9.9 statement.** `A B C D` with `¬ Collinear ℝ {A, B, C}`, `Sbtw ℝ B D C`
(D strictly between B and C) and `∠ B A D = ∠ D A C` (AD bisects the angle
at A). The proof is the bisector theorem from the law of sines in the
triangles ABD and ADC (`EuclideanGeometry.law_sin`, with
`∠ADB + ∠ADC = π` from `Sbtw`), `h : dist B D * dist A C = dist D C * dist A B`.
`u` builds the triangle with the half-angle construction and the given sides.
`recover_whole_side` needs only `Sbtw`: the bisector plays no part in
`BC = BD + DC`, so it is not stated (no unused hypotheses).

```lane
stage: 9.9
lane: recover_whole_side
tool: lean
kind: value
type: expr
hole-type: ℝ
op: segment_sum(n1, n2)
```

```record
stage: 9.9
lane: recover_whole_side
seed: 3
source: sampler
tool: lean
kind: value
tokens: 140
---
An angle bisector cuts $BC$ into $99$ and $100$. Find the whole side $BC$.
<|tool|>lean
import Mathlib
theorem t (B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B D C) (h2 : dist B D = 99) (h3 : dist D C = 100) : dist B C = 199 := by
  rw [← h1.wbtw.dist_add_dist, h2, h3]
  norm_num
<|/tool|>
<|A|>199<|/A|><|endoftext|>
```

```record
stage: 9.9
lane: recover_whole_side
seed: 4
source: sampler
tool: lean
kind: value
tokens: 149
---
An angle bisector cuts $BC$ into $999$ and $1,000$. Recover the whole side $BC$.
<|tool|>lean
import Mathlib
theorem t (B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B D C) (h2 : dist B D = 999) (h3 : dist D C = 1000) : dist B C = 1999 := by
  rw [← h1.wbtw.dist_add_dist, h2, h3]
  norm_num
<|/tool|>
<|A|>1,999<|/A|><|endoftext|>
```

```lane
stage: 9.9
lane: equal_sides_midpoint
tool: lean
kind: value
type: record
read: $0, $1 => ($0, $1)
hole-type: ℝ ; ℝ
op: bisector_isosceles_split(n1)
```

```record
stage: 9.9
lane: equal_sides_midpoint
seed: 17
source: sampler
tool: lean
kind: value
tokens: 280
---
If $AB=AC$ and angle bisector $AD$ meets $BC=200$, calculate $BD$ and $DC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : ∠ B A D = ∠ D A C) (h3 : Sbtw ℝ B D C) (h4 : dist B C = 200) : dist B D = 100 ∧ dist D C = 100 := by
  have h5 := EuclideanGeometry.law_cos B A D
  have h6 := EuclideanGeometry.law_cos D A C
  rw [dist_comm B A, h1, h2] at h5
  rw [dist_comm C A] at h6
  have h7 : dist B D = dist D C := by nlinarith [dist_nonneg (x := B) (y := D), dist_nonneg (x := D) (y := C)]
  have h8 := h3.wbtw.dist_add_dist
  constructor <;> linarith
<|/tool|>
<|A|>100, 100<|/A|><|endoftext|>
```

```record
stage: 9.9
lane: equal_sides_midpoint
seed: 212
source: sampler
tool: lean
kind: value
tokens: 290
---
If $AB=AC$ and angle bisector $AD$ meets $BC=2,000$, what is $BD$ and $DC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : ∠ B A D = ∠ D A C) (h3 : Sbtw ℝ B D C) (h4 : dist B C = 2000) : dist B D = 1000 ∧ dist D C = 1000 := by
  have h5 := EuclideanGeometry.law_cos B A D
  have h6 := EuclideanGeometry.law_cos D A C
  rw [dist_comm B A, h1, h2] at h5
  rw [dist_comm C A] at h6
  have h7 : dist B D = dist D C := by nlinarith [dist_nonneg (x := B) (y := D), dist_nonneg (x := D) (y := C)]
  have h8 := h3.wbtw.dist_add_dist
  constructor <;> linarith
<|/tool|>
<|A|>1,000, 1,000<|/A|><|endoftext|>
```

```lane
stage: 9.9
lane: fractional_split_from_ratio
tool: lean
kind: value
type: record
read: $0, $1 => ($0, $1)
hole-type: ℝ ; ℝ
op: bisector_ratio_split(n1, n2, n3)
```

```record
stage: 9.9
lane: fractional_split_from_ratio
seed: 9
source: sampler
tool: lean
kind: value
tokens: 758
---
An angle bisector has adjacent-side ratio $5:7$ and $BC=100$. Give the two split lengths.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : Sbtw ℝ B D C) (h3 : ∠ B A D = ∠ D A C) (h4 : dist A B * 7 = dist A C * 5) (h5 : dist B C = 100) : dist B D = 125 / 3 ∧ dist D C = 175 / 3 := by
  have h6 : ¬ Collinear ℝ {A, D, B} := fun h7 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h7.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h7 := EuclideanGeometry.law_sin A D B
  have h8 := EuclideanGeometry.law_sin A D C
  have h9 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = π - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h8
  have h10 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h7 - dist B A * h8
  have h11 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h10 with h12 | h12
    · exact absurd h12 (EuclideanGeometry.sin_pos_of_not_collinear h6).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  have h13 : A ≠ C := fun h14 => h1 (by rw [h14, Set.insert_eq_of_mem (by simp)]; exact collinear_pair ℝ B C)
  have h14 : dist A C * (7 * dist B D - 5 * dist D C) = 0 := by linear_combination 7 * h11 + dist D C * h4
  have h15 := h2.wbtw.dist_add_dist
  rcases mul_eq_zero.1 h14 with h16 | h16
  · exact absurd h16 (dist_pos.2 h13).ne'
  · constructor <;> linarith
<|/tool|>
<|A|>125/3, 175/3<|/A|><|endoftext|>
```

```record
stage: 9.9
lane: fractional_split_from_ratio
seed: 64
source: sampler
tool: lean
kind: value
tokens: 793
---
An angle bisector has adjacent-side ratio $99:100$ and $BC=1,000$. What is the two split lengths.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : Sbtw ℝ B D C) (h3 : ∠ B A D = ∠ D A C) (h4 : dist A B * 100 = dist A C * 99) (h5 : dist B C = 1000) : dist B D = 99000 / 199 ∧ dist D C = 100000 / 199 := by
  have h6 : ¬ Collinear ℝ {A, D, B} := fun h7 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h7.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h7 := EuclideanGeometry.law_sin A D B
  have h8 := EuclideanGeometry.law_sin A D C
  have h9 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = π - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h8
  have h10 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h7 - dist B A * h8
  have h11 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h10 with h12 | h12
    · exact absurd h12 (EuclideanGeometry.sin_pos_of_not_collinear h6).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  have h13 : A ≠ C := fun h14 => h1 (by rw [h14, Set.insert_eq_of_mem (by simp)]; exact collinear_pair ℝ B C)
  have h14 : dist A C * (100 * dist B D - 99 * dist D C) = 0 := by linear_combination 100 * h11 + dist D C * h4
  have h15 := h2.wbtw.dist_add_dist
  rcases mul_eq_zero.1 h14 with h16 | h16
  · exact absurd h16 (dist_pos.2 h13).ne'
  · constructor <;> linarith
<|/tool|>
<|A|>99,000/199, 100,000/199<|/A|><|endoftext|>
```

**9.9 beside lanes.** Every draw of these five lanes states sides that are
not a triangle (§8 B-4), so a faithful statement is vacuous and its `u`
cannot hold. The beside records keep the template and change one number so
the sides make a real triangle; each note says which.

```lane
stage: 9.9
lane: split_opposite_side
tool: lean
kind: value
type: record
read: $0, $1 => ($0, $1)
hole-type: ℝ ; ℝ
op: bisector_split(n1, n2, n3)
```

```record
stage: 9.9
lane: split_opposite_side
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-4: BC=38 is changed to BC=15, so AB=9, AC=10, BC=15 is a triangle
tokens: 656
---
In triangle $ABC$, angle bisector $AD$ meets $BC$. If $AB=9$, $AC=10$, and $BC=15$. Recover $BD$ and $DC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : Sbtw ℝ B D C) (h3 : ∠ B A D = ∠ D A C) (h4 : dist A B = 9) (h5 : dist A C = 10) (h6 : dist B C = 15) : dist B D = 135 / 19 ∧ dist D C = 150 / 19 := by
  have h7 : ¬ Collinear ℝ {A, D, B} := fun h8 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h8.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h8 := EuclideanGeometry.law_sin A D B
  have h9 := EuclideanGeometry.law_sin A D C
  have h10 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = π - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h9
  have h11 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h8 - dist B A * h9
  have h12 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h11 with h13 | h13
    · exact absurd h13 (EuclideanGeometry.sin_pos_of_not_collinear h7).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  rw [h4, h5] at h12
  have h14 := h2.wbtw.dist_add_dist
  constructor <;> linarith
<|/tool|>
<|A|>135/19, 150/19<|/A|><|endoftext|>
```

```lane
stage: 9.9
lane: recover_ab
tool: lean
kind: value
type: expr
hole-type: ℝ
op: bisector_recover_ab(n1, n2, n3)
```

```record
stage: 9.9
lane: recover_ab
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-4: AC=10 is changed to AC=30, so AB=27, AC=30, BC=38 is a triangle
tokens: 596
---
Angle bisector $AD$ gives $BD=18$, $DC=20$, and $AC=30$. Solve for $AB$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : Sbtw ℝ B D C) (h3 : ∠ B A D = ∠ D A C) (h4 : dist B D = 18) (h5 : dist D C = 20) (h6 : dist A C = 30) : dist A B = 27 := by
  have h7 : ¬ Collinear ℝ {A, D, B} := fun h8 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h8.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h8 := EuclideanGeometry.law_sin A D B
  have h9 := EuclideanGeometry.law_sin A D C
  have h10 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = π - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h9
  have h11 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h8 - dist B A * h9
  have h12 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h11 with h13 | h13
    · exact absurd h13 (EuclideanGeometry.sin_pos_of_not_collinear h7).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  rw [h4, h5, h6] at h12
  linarith
<|/tool|>
<|A|>27<|/A|><|endoftext|>
```

```lane
stage: 9.9
lane: recover_side
tool: lean
kind: value
type: expr
hole-type: ℝ
op: bisector_recover_ac(n1, n2, n3)
```

```record
stage: 9.9
lane: recover_side
seed: 6
source: beside
tool: lean
kind: value
note: §8 B-4: AB=15 is changed to AB=45, so AB=45, AC=75, BC=64 is a triangle
tokens: 600
---
Angle bisector $AD$ meets $BC$ with $BD=24$ and $DC=40$. If $AB=45$, determine $AC$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : Sbtw ℝ B D C) (h3 : ∠ B A D = ∠ D A C) (h4 : dist B D = 24) (h5 : dist D C = 40) (h6 : dist A B = 45) : dist A C = 75 := by
  have h7 : ¬ Collinear ℝ {A, D, B} := fun h8 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h8.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h8 := EuclideanGeometry.law_sin A D B
  have h9 := EuclideanGeometry.law_sin A D C
  have h10 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = π - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h9
  have h11 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h8 - dist B A * h9
  have h12 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h11 with h13 | h13
    · exact absurd h13 (EuclideanGeometry.sin_pos_of_not_collinear h7).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  rw [h4, h5, h6] at h12
  linarith
<|/tool|>
<|A|>75<|/A|><|endoftext|>
```

**9.9 verdicts (beside).** The proposition is "a triangle ABC with a point D
strictly between B and C, `∠BAD = ∠DAC`, and the four given lengths exists".
`valid` builds it with the half-angle construction; `reject` derives
`BD · AC = DC · AB` from the bisector theorem and shows the four lengths break
it. The op refuses lengths that are not a triangle (§8 B-4).

```lane
stage: 9.9
lane: bisector_check
tool: lean
kind: verdict
type: valid angle bisector => label
type: reject claim => label
op: bisector_verdict(n1, n2, n3, n4)
```

```record
stage: 9.9
lane: bisector_check
seed: 23
source: beside
tool: lean
kind: verdict
note: §8 B-4, B-5: the old draw (AB=9, AC=10, BC=38) is not a triangle; it is changed to BD=9, DC=10, AB=18, AC=20, so BC=19 and the triangle 18, 20, 19 exists
tokens: 2071
---
A cevian $AD$ splits $BC$ as $BD=9$, $DC=10$. Given $AB=18$ and $AC=20$, compute whether $AD$ can be an angle bisector.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t : ∃ A B C D : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ Sbtw ℝ B D C ∧ ∠ B A D = ∠ D A C ∧ dist A B = 18 ∧ dist A C = 20 ∧ dist B D = 9 ∧ dist D C = 10 := by
  obtain ⟨c, k1, k2⟩ : ∃ c : ℝ, 0 < c ∧ c ^ 2 = 361 / 480 := ⟨√(361 / 480), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩
  obtain ⟨s, k3, k4⟩ : ∃ s : ℝ, 0 < s ∧ s ^ 2 = 119 / 480 := ⟨√(119 / 480), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩
  have k5 : ∀ x y : ℝ, ‖(!₂[x, y] : EuclideanSpace ℝ (Fin 2))‖ = √(x ^ 2 + y ^ 2) := by
    intro x y
    simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
  have k6 : ∀ x y z w : ℝ, inner ℝ (!₂[x, y] : EuclideanSpace ℝ (Fin 2)) !₂[z, w] = x * z + y * w := by
    intro x y z w
    simp [PiLp.inner_apply, Fin.sum_univ_two]
    ring
  have k7 : (!₂[18 * c, 18 * s] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[20 * c, -(20 * s)] := by
    intro k8
    have k9 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) k8
    simp at k9
    nlinarith
  have k8 : (!₂[2 * 18 * 20 * c / (18 + 20), 0] : EuclideanSpace ℝ (Fin 2)) = AffineMap.lineMap !₂[18 * c, 18 * s] !₂[20 * c, -(20 * s)] (9 / 19 : ℝ) := by
    ext i
    fin_cases i <;> simp [AffineMap.lineMap_apply] <;> ring
  have g1 : ¬ Collinear ℝ {(0 : EuclideanSpace ℝ (Fin 2)), !₂[18 * c, 18 * s], !₂[20 * c, -(20 * s)]} := by
    intro k9
    obtain ⟨v, k10⟩ := (collinear_iff_of_mem (p₀ := (0 : EuclideanSpace ℝ (Fin 2))) (by simp)).1 k9
    obtain ⟨m, k11⟩ := k10 !₂[18 * c, 18 * s] (by simp)
    obtain ⟨n, k12⟩ := k10 !₂[20 * c, -(20 * s)] (by simp)
    have e1 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k11
    have e2 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k11
    have e3 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k12
    have e4 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k12
    simp at e1 e2 e3 e4
    have e5 : 18 * c * -(20 * s) - 18 * s * (20 * c) = 0 := by
      rw [e1, e2, e3, e4]
      ring
    nlinarith [mul_pos k1 k3]
  have g2 : Sbtw ℝ (!₂[18 * c, 18 * s] : EuclideanSpace ℝ (Fin 2)) !₂[2 * 18 * 20 * c / (18 + 20), 0] !₂[20 * c, -(20 * s)] := by
    rw [k8]
    exact sbtw_lineMap_iff.2 ⟨k7, by norm_num, by norm_num⟩
  have g3 : ∠ (!₂[18 * c, 18 * s] : EuclideanSpace ℝ (Fin 2)) 0 !₂[2 * 18 * 20 * c / (18 + 20), 0] = ∠ (!₂[2 * 18 * 20 * c / (18 + 20), 0] : EuclideanSpace ℝ (Fin 2)) 0 !₂[20 * c, -(20 * s)] := by
    simp only [EuclideanGeometry.angle, vsub_eq_sub, sub_zero, InnerProductGeometry.angle, k5, k6]
    congr 1
    rw [show (18 * c) ^ 2 + (18 * s) ^ 2 = 18 ^ 2 by nlinarith, show (20 * c) ^ 2 + (-(20 * s)) ^ 2 = 20 ^ 2 by nlinarith, Real.sqrt_sq (by norm_num), Real.sqrt_sq (by norm_num), show (2 * 18 * 20 * c / (18 + 20)) ^ 2 + 0 ^ 2 = (2 * 18 * 20 * c / (18 + 20)) ^ 2 by ring, Real.sqrt_sq (by positivity)]
    field_simp
    ring
  have dAB : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[18 * c, 18 * s] = 18 := by
    rw [dist_comm, dist_zero_right, k5, show (18 * c) ^ 2 + (18 * s) ^ 2 = 18 ^ 2 by nlinarith, Real.sqrt_sq (by norm_num)]
  have dAC : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[20 * c, -(20 * s)] = 20 := by
    rw [dist_comm, dist_zero_right, k5, show (20 * c) ^ 2 + (-(20 * s)) ^ 2 = 20 ^ 2 by nlinarith, Real.sqrt_sq (by norm_num)]
  have dBC : dist (!₂[18 * c, 18 * s] : EuclideanSpace ℝ (Fin 2)) !₂[20 * c, -(20 * s)] = 19 := by
    rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]
    nlinarith [k2, k4]
  have dBD : dist (!₂[18 * c, 18 * s] : EuclideanSpace ℝ (Fin 2)) !₂[2 * 18 * 20 * c / (18 + 20), 0] = 9 := by
    rw [k8, dist_left_lineMap, dBC]
    norm_num
  have dDC : dist (!₂[2 * 18 * 20 * c / (18 + 20), 0] : EuclideanSpace ℝ (Fin 2)) !₂[20 * c, -(20 * s)] = 10 := by
    rw [k8, dist_lineMap_right, dBC]
    norm_num
  exact ⟨0, _, _, _, g1, g2, g3, dAB, dAC, dBD, dDC⟩
<|/tool|>
<|A|>valid angle bisector<|/A|><|endoftext|>
```

```record
stage: 9.9
lane: bisector_check
seed: 5
source: beside
tool: lean
kind: verdict
note: §8 B-4, B-5: the old lane never draws a reject; BD=999, DC=1,000, AB=999, AC=1,000 is changed to BD=9, DC=10, AB=9, AC=11, a triangle whose split breaks BD·AC = DC·AB
tokens: 648
---
A cevian $AD$ splits $BC$ as $BD=9$, $DC=10$. Given $AB=9$ and $AC=11$, determine whether $AD$ can be an angle bisector.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ Sbtw ℝ B D C ∧ ∠ B A D = ∠ D A C ∧ dist A B = 9 ∧ dist A C = 11 ∧ dist B D = 9 ∧ dist D C = 10 := by
  rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6, h7⟩
  have h8 : ¬ Collinear ℝ {A, D, B} := fun h9 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h9.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h9 := EuclideanGeometry.law_sin A D B
  have h10 := EuclideanGeometry.law_sin A D C
  have h11 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = Real.pi - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h10
  have h12 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h9 - dist B A * h10
  have h13 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h12 with h14 | h14
    · exact absurd h14 (EuclideanGeometry.sin_pos_of_not_collinear h8).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  rw [h4, h5, h6, h7] at h13
  norm_num at h13
<|/tool|>
<|A|>reject claim<|/A|><|endoftext|>
```

```lane
stage: 9.9
lane: reject_bad_split
tool: lean
kind: verdict
type: valid angle bisector => label
type: reject claim => label
op: bisector_verdict(n3, n4, n1, n2)
```

```record
stage: 9.9
lane: reject_bad_split
seed: 34
source: beside
tool: lean
kind: verdict
note: §8 B-4, B-5: AB=9, AC=10 with BD=19, DC=20 is not a triangle; it is changed to AB=18, AC=20, BD=9, DC=11 (the triangle 18, 20, 20 exists and 9·20 ≠ 11·18)
tokens: 643
---
Suppose $AD$ is claimed to bisect angle $A$, with $AB=18$, $AC=20$, $BD=9$, and $DC=11$. Determine the claim.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ Sbtw ℝ B D C ∧ ∠ B A D = ∠ D A C ∧ dist A B = 18 ∧ dist A C = 20 ∧ dist B D = 9 ∧ dist D C = 11 := by
  rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6, h7⟩
  have h8 : ¬ Collinear ℝ {A, D, B} := fun h9 => h1 (collinear_insert_of_mem_affineSpan_pair (affineSpan_pair_le_of_mem_of_mem h2.wbtw.mem_affineSpan (left_mem_affineSpan_pair ℝ B C) (h9.mem_affineSpan_of_mem_of_ne (by simp) (by simp) (by simp) h2.ne_left)))
  have h9 := EuclideanGeometry.law_sin A D B
  have h10 := EuclideanGeometry.law_sin A D C
  have h11 := EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h2.angle₁₂₃_eq_pi
  rw [show ∠ A D C = Real.pi - ∠ A D B by linarith [EuclideanGeometry.angle_comm B D A], Real.sin_pi_sub, EuclideanGeometry.angle_comm C A D, ← h3] at h10
  have h12 : Real.sin (∠ A D B) * (dist D B * dist C A - dist D C * dist B A) = 0 := by linear_combination dist C A * h9 - dist B A * h10
  have h13 : dist B D * dist A C = dist D C * dist A B := by
    rcases mul_eq_zero.1 h12 with h14 | h14
    · exact absurd h14 (EuclideanGeometry.sin_pos_of_not_collinear h8).ne'
    · rw [dist_comm B D, dist_comm A C, dist_comm A B]
      linarith
  rw [h4, h5, h6, h7] at h13
  norm_num at h13
<|/tool|>
<|A|>reject claim<|/A|><|endoftext|>
```

```record
stage: 9.9
lane: reject_bad_split
seed: 16
source: beside
tool: lean
kind: verdict
note: §8 B-5: the old lane never draws a valid split; AB=15, AC=25, BD=25, DC=40 is changed to AB=15, AC=25, BD=6, DC=10 (BC=16, a triangle, and 6·25 = 10·15)
tokens: 2061
---
Suppose $AD$ is claimed to bisect angle $A$, with $AB=15$, $AC=25$, $BD=6$, and $DC=10$. Determine the claim.
<|tool|>lean
import Mathlib
open EuclideanGeometry
theorem t : ∃ A B C D : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ Sbtw ℝ B D C ∧ ∠ B A D = ∠ D A C ∧ dist A B = 15 ∧ dist A C = 25 ∧ dist B D = 6 ∧ dist D C = 10 := by
  obtain ⟨c, k1, k2⟩ : ∃ c : ℝ, 0 < c ∧ c ^ 2 = 112 / 125 := ⟨√(112 / 125), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩
  obtain ⟨s, k3, k4⟩ : ∃ s : ℝ, 0 < s ∧ s ^ 2 = 13 / 125 := ⟨√(13 / 125), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩
  have k5 : ∀ x y : ℝ, ‖(!₂[x, y] : EuclideanSpace ℝ (Fin 2))‖ = √(x ^ 2 + y ^ 2) := by
    intro x y
    simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
  have k6 : ∀ x y z w : ℝ, inner ℝ (!₂[x, y] : EuclideanSpace ℝ (Fin 2)) !₂[z, w] = x * z + y * w := by
    intro x y z w
    simp [PiLp.inner_apply, Fin.sum_univ_two]
    ring
  have k7 : (!₂[15 * c, 15 * s] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[25 * c, -(25 * s)] := by
    intro k8
    have k9 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) k8
    simp at k9
    nlinarith
  have k8 : (!₂[2 * 15 * 25 * c / (15 + 25), 0] : EuclideanSpace ℝ (Fin 2)) = AffineMap.lineMap !₂[15 * c, 15 * s] !₂[25 * c, -(25 * s)] (3 / 8 : ℝ) := by
    ext i
    fin_cases i <;> simp [AffineMap.lineMap_apply] <;> ring
  have g1 : ¬ Collinear ℝ {(0 : EuclideanSpace ℝ (Fin 2)), !₂[15 * c, 15 * s], !₂[25 * c, -(25 * s)]} := by
    intro k9
    obtain ⟨v, k10⟩ := (collinear_iff_of_mem (p₀ := (0 : EuclideanSpace ℝ (Fin 2))) (by simp)).1 k9
    obtain ⟨m, k11⟩ := k10 !₂[15 * c, 15 * s] (by simp)
    obtain ⟨n, k12⟩ := k10 !₂[25 * c, -(25 * s)] (by simp)
    have e1 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k11
    have e2 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k11
    have e3 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 0) k12
    have e4 := congrArg (fun w : EuclideanSpace ℝ (Fin 2) => w 1) k12
    simp at e1 e2 e3 e4
    have e5 : 15 * c * -(25 * s) - 15 * s * (25 * c) = 0 := by
      rw [e1, e2, e3, e4]
      ring
    nlinarith [mul_pos k1 k3]
  have g2 : Sbtw ℝ (!₂[15 * c, 15 * s] : EuclideanSpace ℝ (Fin 2)) !₂[2 * 15 * 25 * c / (15 + 25), 0] !₂[25 * c, -(25 * s)] := by
    rw [k8]
    exact sbtw_lineMap_iff.2 ⟨k7, by norm_num, by norm_num⟩
  have g3 : ∠ (!₂[15 * c, 15 * s] : EuclideanSpace ℝ (Fin 2)) 0 !₂[2 * 15 * 25 * c / (15 + 25), 0] = ∠ (!₂[2 * 15 * 25 * c / (15 + 25), 0] : EuclideanSpace ℝ (Fin 2)) 0 !₂[25 * c, -(25 * s)] := by
    simp only [EuclideanGeometry.angle, vsub_eq_sub, sub_zero, InnerProductGeometry.angle, k5, k6]
    congr 1
    rw [show (15 * c) ^ 2 + (15 * s) ^ 2 = 15 ^ 2 by nlinarith, show (25 * c) ^ 2 + (-(25 * s)) ^ 2 = 25 ^ 2 by nlinarith, Real.sqrt_sq (by norm_num), Real.sqrt_sq (by norm_num), show (2 * 15 * 25 * c / (15 + 25)) ^ 2 + 0 ^ 2 = (2 * 15 * 25 * c / (15 + 25)) ^ 2 by ring, Real.sqrt_sq (by positivity)]
    field_simp
    ring
  have dAB : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[15 * c, 15 * s] = 15 := by
    rw [dist_comm, dist_zero_right, k5, show (15 * c) ^ 2 + (15 * s) ^ 2 = 15 ^ 2 by nlinarith, Real.sqrt_sq (by norm_num)]
  have dAC : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[25 * c, -(25 * s)] = 25 := by
    rw [dist_comm, dist_zero_right, k5, show (25 * c) ^ 2 + (-(25 * s)) ^ 2 = 25 ^ 2 by nlinarith, Real.sqrt_sq (by norm_num)]
  have dBC : dist (!₂[15 * c, 15 * s] : EuclideanSpace ℝ (Fin 2)) !₂[25 * c, -(25 * s)] = 16 := by
    rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]
    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]
    nlinarith [k2, k4]
  have dBD : dist (!₂[15 * c, 15 * s] : EuclideanSpace ℝ (Fin 2)) !₂[2 * 15 * 25 * c / (15 + 25), 0] = 6 := by
    rw [k8, dist_left_lineMap, dBC]
    norm_num
  have dDC : dist (!₂[2 * 15 * 25 * c / (15 + 25), 0] : EuclideanSpace ℝ (Fin 2)) !₂[25 * c, -(25 * s)] = 10 := by
    rw [k8, dist_lineMap_right, dBC]
    norm_num
  exact ⟨0, _, _, _, g1, g2, g3, dAB, dAC, dBD, dDC⟩
<|/tool|>
<|A|>valid angle bisector<|/A|><|endoftext|>
```

## 6. Contract check

The question fixes the statement: the lane's template names which lengths are
given and which is asked, and the op reads the numbers in question order. The
proof shape is fixed per lane (one op per lane, one proof text per op). No
choice of the generator is hidden: each lane has one template.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 9.8 `validate_sides` and `reject_degenerate_sides` each draw one label under their own template (42/42 `valid triangle sides`, 55/55 `reject triangle sides`). The sibling draws both labels under one template. | census seeds 1-400 | blocks |
| B-2 | 9.8 `reject_degenerate_sides` draws only equality cases (99, 100, 199 x20; 5, 7, 12 x19; 1, 999, 1,000 x16). The sibling also draws strict violations (a + b < c). | census seeds 1-400 | blocks |
| B-3 | 9.8 `near_boundary_surd` answers `1,500√83,333` on 47/47 draws (one triangle, 999, 1,000, 1,001). `surd_area` draws the same triangle on 18/56 draws, so the lane folds into `surd_area`. | census seeds 1-400 | blocks |
| B-4 | 9.9 `split_opposite_side`, `recover_ab`, `recover_side`, `bisector_check` and `reject_bad_split` never draw a triangle: AB, AC, BC are 9, 10, 38 and 15, 25, 64 (AB + AC < BC) or 99, 100, 199 and 999, 1,000, 1,999 (AB + AC = BC). A faithful statement is vacuous: `u` cannot hold. The sibling draws AB, AC, BC with \|AB − AC\| < BC < AB + AC. | census seeds 1-400; the triples above | blocks |
| B-5 | 9.9 `bisector_check` draws one label (42/42 `valid angle bisector`, which is false for its non-triangles) and `reject_bad_split` one (55/55 `reject claim`). The sibling mixes both labels under one template. | census seeds 1-400 | blocks |
| B-6 | 9.9 `recover_whole_side` names an angle bisector that takes no part in `BC = BD + DC`. The record states `Sbtw ℝ B D C` only. The sibling question may drop the bisector. | the question template | does not block |
| B-7 | Query-bank grammar: "what is the semiperimeter." and "What is the two split lengths." end a question with a full stop or break agreement (STYLE §2.1 bank, `GEOMETRY_FIND_QUERY`). | seeds 1, 11 | does not block |

## 9. Conventions

- The triangle's area is `|o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2` under a data binder `o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)`. Rejected: a measure of `convexHull` (the proof would be a measure-theory argument, not Heron).
- The angle bisector is `∠ B A D = ∠ D A C` with `Sbtw ℝ B D C`. Rejected: `EuclideanGeometry.oangle` halves, which need an orientation the question does not give.

## 10. Open questions for the maintainer

None.

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G10).
- Lean: every admitted draw's record and its `u`/`ht` were checked on the 3070 by `lean_check.sh`; the beside records were checked as probes (both polarities).
- Review-only rules of STYLE §10 that this file relies on: the faithfulness of the area form as "area" and of `∠BAD = ∠DAC` as "AD bisects angle A" (a reviewer reads them).
