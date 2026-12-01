# Trace family: geometry.radian_bridge (band 63: radians, coterminal angles, arcs, sectors, the unit circle)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-11-06, W-G63); the `lint_records.py` result is in the W-G63 gate file.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-G63 (Spec 03 stage building, T-703). Date: 2026-11-06. Measured at `d8278a3` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean lanes
use the band-10 trig ops of `ops/lean_geometry.py` (`degrees_to_radians`,
`radians_to_degrees_m`, `coterminal_m` over `toIcoMod`, `tan_value_m`) and two
ops of `ops/lean_curved.py` (`unit_circle_point`, `reference_angle_signs`). An
angle past one turn reduces by one period lemma per turn
(`Real.cos_add_two_pi`, `Real.tan_add_pi`): W-G63 adds that step to the
band-10 reduction in `ops/lean_geometry.py` (`_period`), and the band-10 and
band-11 admitted rows do not change (W-G63 gate N4). Arc length, sector area and the three rotation lanes are Python
(`ops/curved.py`), because Mathlib defines none of those quantities (§2).

**Result.** 24 lanes. 21 `record` (14 Lean, 7 Python), 3 `none`.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 63.1 | radian conversion | `RadianConversionGenerator` | degrees to radians and back, one factor π/180 |
| 63.2 | coterminal radian | `CoterminalRadianGenerator` | an angle of several turns, reduced into [0, 2π) |
| 63.3 | arc length | `ArcLengthRadianGenerator` | s = r t, t in radians |
| 63.4 | sector area | `SectorAreaRadianGenerator` | A = r² t / 2 |
| 63.5 | unit-circle exact values | `UnitCircleExactGenerator` | (cos t, sin t) and tan t at a table angle |
| 63.6 | reference angle and signs | `ReferenceAngleSignGenerator` | the reference angle and the sign pattern of (cos t, sin t) |
| 63.7 | angular velocity | `AngularVelocityGenerator` | w = x / t and its two inverses |

```coverage
module: geometry/radian_bridge.py
stages: 63.1 63.2 63.3 63.4 63.5 63.6 63.7
stage | lane | tool | status | note
63.1 | degree_to_radian | lean | record | `degenerate:` drops 0°, whose answer 0 is the given angle (6/209, §8 B-3); 203 admitted, 42 answers, 42 instances, modal 5%
63.1 | radian_to_degree | lean | record | 191 admitted, 59 answers, 59 instances, modal 5%
63.2 | positive_wrap | lean | record | 149 admitted, 32 answers, 110 instances, modal 7%; template group with negative_wrap and boundary_wrap (none)
63.2 | negative_wrap | lean | record | 131 admitted, 30 answers, 93 instances, modal 9%; template group with positive_wrap and boundary_wrap (none)
63.2 | boundary_wrap | lean | none | copy: t is already in [0, 2π) on 120/120 draws and the answer is t on 120/120; template group with positive_wrap and negative_wrap (records); fold into positive_wrap (§8 B-2)
63.3 | arc_length_exact | python | record | Python: Mathlib defines no arc length, so a Lean statement is the formula s = rt, an arithmetic shadow (§2; STYLE A.2 C-14); 207 admitted, 127 answers, 167 instances, modal 3%; one block with arc_length_pi_multiple (one template group)
63.3 | arc_length_pi_multiple | python | record | Python: Mathlib defines no arc length, so a Lean statement is the formula s = rt, an arithmetic shadow (§2; STYLE A.2 C-14); 143 admitted, 36 answers, 93 instances, modal 6%; one block with arc_length_exact
63.3 | arc_length_zero | python | none | constant answer 0 on 50/50 draws (t = 0; its own template group) (§8 B-1)
63.4 | sector_area_exact | python | record | Python: Mathlib defines no sector area, so a Lean statement is the formula A = r²t/2, an arithmetic shadow (§2; STYLE A.2 C-14); 207 admitted, 148 answers, 183 instances, modal 2%; one block with sector_area_pi_multiple (one template group)
63.4 | sector_area_pi_multiple | python | record | Python: Mathlib defines no sector area, so a Lean statement is the formula A = r²t/2, an arithmetic shadow (§2; STYLE A.2 C-14); 143 admitted, 57 answers, 94 instances, modal 5%; one block with sector_area_exact
63.4 | sector_area_zero | python | none | constant answer 0 on 50/50 draws (t = 0; its own template group) (§8 B-1)
63.5 | first_quadrant | lean | record | 100 admitted, 3 answers, 18 instances, modal 41% (§8 B-5); template group with axis_coordinate and quadrant_signs
63.5 | axis_coordinate | lean | record | 109 admitted, 4 answers, 24 instances, modal 42% (§8 B-5); template group with first_quadrant and quadrant_signs
63.5 | quadrant_signs | lean | record | 97 admitted, 9 answers, 41 instances, modal 16%; template group with first_quadrant and axis_coordinate
63.5 | tangent_exact | lean | record | `degenerate:` drops t = π/2, 3π/2, whose answer `undefined` has no statement (13/94, §8 B-3), and t = 0 (8/94, §8 B-3); 21/94 in all; 73 admitted, 7 answers, 31 instances, modal 23%
63.6 | quadrant_i | lean | record | 79 admitted, 7 answers, 21 instances, modal 24% (§8 B-5); one block with the other five lanes (one template group)
63.6 | quadrant_ii | lean | record | 70 admitted, 7 answers, 23 instances, modal 29% (§8 B-5); one block with the other five lanes
63.6 | quadrant_iii | lean | record | 65 admitted, 7 answers, 23 instances, modal 29% (§8 B-5); one block with the other five lanes
63.6 | quadrant_iv | lean | record | 66 admitted, 7 answers, 22 instances, modal 36% (§8 B-5); one block with the other five lanes
63.6 | axis_angle | lean | record | `degenerate:` drops t = 0, which has no turn or quadrant (12/73, §8 B-4); 61 admitted, 4 answers, 13 instances, modal 43% (§8 B-5)
63.6 | negative_angle | lean | record | 47 admitted, 18 answers, 40 instances, modal 13%; one block with the other five lanes
63.7 | angular_velocity_exact | python | record | Python: Mathlib defines no angular velocity, so a Lean statement is the formula w = x/t, an arithmetic shadow (§2; STYLE A.2 C-14); 149 admitted, 105 answers, 140 instances, modal 3%
63.7 | angle_from_omega | python | record | Python: Mathlib defines no angular velocity, so a Lean statement is the formula x = wt, an arithmetic shadow (§2; STYLE A.2 C-14); 131 admitted, 77 answers, 105 instances, modal 5%
63.7 | time_from_angle | python | record | Python: Mathlib defines no angular velocity, so a Lean statement is the formula t = x/w, an arithmetic shadow (§2; STYLE A.2 C-14); 120 admitted, 80 answers, 111 instances, modal 5%
```

## 2. Tool

Band 63 is past band 30, so STYLE §6.1 applies: a lane is Lean when its
template states the question's property, `u` checks, and the kernel accepts
its draws; otherwise it is Python. Appendix A.2 (C-14) fails an arithmetic
shadow in bands 31+: a statement that only restates the formula a solver
would compute with, for a quantity Mathlib does not define.

The line this file draws: a lane is Lean when its left side is the asked
quantity in Mathlib's own terms (`Real.cos`, `Real.sin`, `Real.tan`,
`Real.arccos`, `toIcoMod`) or in a convention STYLE fixes (a degree is the
factor `π / 180`, geometry C-03). A lane whose only statement is the formula
of a quantity Mathlib does not define is Python: arc length (s = rt), sector
area (A = r²t/2) and the rotation rates (w = x/t, x = wt, t = x/w). Band 10
records arc length and sector area in Lean; that is the band 9-30 half of
C-14 (a shadow is a `record` there, with the shadow named).

**Mathlib faithfulness, per lane.**

| lane | tool | statement or program | faithful? |
|---|---|---|---|
| degree_to_radian, radian_to_degree | lean | `315 * π / 180 = 7 * π / 4`, `-π / 3 * 180 / π = -60` | yes (a degree is the factor `π / 180`, C-03) |
| positive_wrap, negative_wrap | lean | `toIcoMod Real.two_pi_pos 0 (37 * π / 6) = π / 6` | yes: `toIcoMod` is the representative in [0, 2π) |
| arc_length_* | python | `print(22 * (7 * sympy.pi / 4))` | the formula s = rt the question names |
| sector_area_* | python | `print(sympy.Rational(1, 2) * 14 ** 2 * (7 * sympy.pi / 4))` | the formula A = (1/2)r²t the question names |
| first_quadrant, axis_coordinate, quadrant_signs | lean | `Real.cos (π / 6) = √3 / 2 ∧ Real.sin (π / 6) = 1 / 2` | yes |
| tangent_exact | lean | `Real.tan (5 * π / 6) = -√3 / 3` | yes at the kept angles (cos t ≠ 0); at π/2 the total `tan` is 0, so those draws leave (§8 B-3) |
| quadrant_*, axis_angle, negative_angle | lean | `Real.arccos \|Real.cos t\| = α ∧ <sign of cos t> ∧ <sign of sin t>` | yes: the reference angle of t is `arccos \|cos t\|`, and each sign is a relation with 0 |
| angular_velocity_exact, angle_from_omega, time_from_angle | python | `print(13 * sympy.pi / 6 / 3)` | the formula the question names |

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py 63.5 --seeds 1` (working tree on `d8278a3`).

```text
stage 63.5  generator 0 unit_circle_exact_63_5  class olympiad_data.generators.geometry.radian_bridge.UnitCircleExactGenerator

===== seed 1  generator 0 unit_circle_exact_63_5  lane first_quadrant  tokens 134  answer '(√3/2,1/2)'
Determine the unit-circle coordinate $(cos t,sin t)$ at $t=π/6$.
<|S|>
<|0|> $t=π/6$
<|1|> $2·1=2, 0=0·6<2<6=1·6$
<|2|> $α=t=π/6$
<|3|> $(cos α,sin α)=(√3/2,1/2)$
<|4|> $signs=(+ +)$
<|5|> $(cos t,sin t)=(√3/2,1/2)$
<|/S|>
<|A|>
(√3/2,1/2)
<|/A|>
```

## 4. Instance and IR

- An angle that is a rational multiple of π (63.1-63.4, 63.6-63.7) or from the exact table (63.5), and a radius, a time or an angular velocity.
- `answer_type` is an exact real: π stays a symbol and a surd stays `√n` (STYLE §7).

## 5. Tool records

```lane
stage: 63.1
lane: degree_to_radian
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: n[0] == 0
op: degrees_to_radians(n1)
```

```record
stage: 63.1
lane: degree_to_radian
seed: 1
source: sampler
tool: lean
kind: value
tokens: 59
---
Convert $315°$ to rad.
<|tool|>lean
import Mathlib
open Real
theorem t : 315 * π / 180 = 7 * π / 4 := by
  ring
<|/tool|>
<|A|>7π/4<|/A|><|endoftext|>
```

```record
stage: 63.1
lane: degree_to_radian
seed: 62
source: sampler
tool: lean
kind: value
tokens: 67
---
Change the angle $−330°$ into radian measure.
<|tool|>lean
import Mathlib
open Real
theorem t : -330 * π / 180 = -11 * π / 6 := by
  ring
<|/tool|>
<|A|>−11π/6<|/A|><|endoftext|>
```

```lane
stage: 63.1
lane: radian_to_degree
tool: lean
kind: value
type: int
hole-type: ℝ
op: radians_to_degrees_m(m1)
```

```record
stage: 63.1
lane: radian_to_degree
seed: 5
source: sampler
tool: lean
kind: value
tokens: 80
---
Given $t=−π/3$ rad, calculate the angle in degrees.
<|tool|>lean
import Mathlib
open Real
theorem t : -π / 3 * 180 / π = -60 := by
  rw [div_eq_iff Real.pi_ne_zero]
  ring
<|/tool|>
<|A|>−60°<|/A|><|endoftext|>
```

```record
stage: 63.1
lane: radian_to_degree
seed: 288
source: sampler
tool: lean
kind: value
tokens: 88
---
Given $t=23π/4$ rad, work out the angle in degrees.
<|tool|>lean
import Mathlib
open Real
theorem t : 23 * π / 4 * 180 / π = 1035 := by
  rw [div_eq_iff Real.pi_ne_zero]
  ring
<|/tool|>
<|A|>1035°<|/A|><|endoftext|>
```

```lane
stage: 63.2
lane: positive_wrap negative_wrap
tool: lean
kind: value
type: expr
hole-type: ℝ
wording: 2
op: search('coterminal angle \\$u∈', q) => coterminal_m(m2)
op: coterminal_m(m1)
```

```record
stage: 63.2
lane: positive_wrap
seed: 1
source: sampler
tool: lean
kind: value
tokens: 133
---
Determine the coterminal angle $u∈[0,2π)$ for $t=37π/6$.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (37 * π / 6) = π / 6 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 3, by ring⟩
<|/tool|>
<|A|>π/6<|/A|><|endoftext|>
```

```record
stage: 63.2
lane: positive_wrap
seed: 104
source: sampler
tool: lean
kind: value
tokens: 147
---
Reduce $t=107π/12$ to its coterminal angle $u$ in $[0,2π)$.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (107 * π / 12) = 11 * π / 12 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 4, by ring⟩
<|/tool|>
<|A|>11π/12<|/A|><|endoftext|>
```

```record
stage: 63.2
lane: negative_wrap
seed: 7
source: sampler
tool: lean
kind: value
tokens: 144
---
Determine the coterminal angle $u∈[0,2π)$ for $t=−77π/12$.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (-77 * π / 12) = 19 * π / 12 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, -4, by ring⟩
<|/tool|>
<|A|>19π/12<|/A|><|endoftext|>
```

```record
stage: 63.2
lane: negative_wrap
seed: 227
source: sampler
tool: lean
kind: value
tokens: 146
---
Reduce $t=−79π/12$ to its coterminal angle $u$ in $[0,2π)$.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (-79 * π / 12) = 17 * π / 12 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, -4, by ring⟩
<|/tool|>
<|A|>17π/12<|/A|><|endoftext|>
```

```lane
stage: 63.3
lane: arc_length_exact arc_length_pi_multiple
tool: python
kind: value
type: expr
op: search('\\$s=rt\\$', q) => arc_length(m2, m3)
op: arc_length(m1, m2)
```

```record
stage: 63.3
lane: arc_length_exact
seed: 1
source: sampler
tool: python
kind: value
tokens: 61
---
$s=rt$, $r=22$, $t=7π/4$ rad. Work out $s$.
<|tool|>python
import sympy
print(22 * (7 * sympy.pi / 4))
<|/tool|>
<|A|>77π/2<|/A|><|endoftext|>
```

```record
stage: 63.3
lane: arc_length_exact
seed: 357
source: sampler
tool: python
kind: value
tokens: 72
---
A circular arc has radius $r=23$ and central angle $t=13π/12$ rad. Find the arc length $s$.
<|tool|>python
import sympy
print(23 * (13 * sympy.pi / 12))
<|/tool|>
<|A|>299π/12<|/A|><|endoftext|>
```

```record
stage: 63.3
lane: arc_length_pi_multiple
seed: 2
source: sampler
tool: python
kind: value
tokens: 56
---
Give the arc length $s=rt$ when $r=18$ and $t=π/3$ rad.
<|tool|>python
import sympy
print(18 * (sympy.pi / 3))
<|/tool|>
<|A|>6π<|/A|><|endoftext|>
```

```record
stage: 63.3
lane: arc_length_pi_multiple
seed: 124
source: sampler
tool: python
kind: value
tokens: 68
---
A circular arc has radius $r=12$ and central angle $t=11π/12$ rad. Compute the arc length $s$.
<|tool|>python
import sympy
print(12 * (11 * sympy.pi / 12))
<|/tool|>
<|A|>11π<|/A|><|endoftext|>
```

```lane
stage: 63.4
lane: sector_area_exact sector_area_pi_multiple
tool: python
kind: value
type: expr
op: search('\\$A=\\(1/2\\)r²t\\$', q) => sector_area(m2, m3)
op: sector_area(m1, m2)
```

```record
stage: 63.4
lane: sector_area_exact
seed: 1
source: sampler
tool: python
kind: value
tokens: 83
---
$A=(1/2)r²t$, $r=14$, $t=7π/4$ rad. Calculate $A$.
<|tool|>python
import sympy
print(sympy.Rational(1, 2) * 14 ** 2 * (7 * sympy.pi / 4))
<|/tool|>
<|A|>343π/2<|/A|><|endoftext|>
```

```record
stage: 63.4
lane: sector_area_exact
seed: 310
source: sampler
tool: python
kind: value
tokens: 92
---
Work out the sector area $A=(1/2)r²t$ for $r=17$ and $t=11π/12$ rad.
<|tool|>python
import sympy
print(sympy.Rational(1, 2) * 17 ** 2 * (11 * sympy.pi / 12))
<|/tool|>
<|A|>3179π/24<|/A|><|endoftext|>
```

```record
stage: 63.4
lane: sector_area_pi_multiple
seed: 2
source: sampler
tool: python
kind: value
tokens: 83
---
Give the sector area $A=(1/2)r²t$ for $r=18$ and $t=3π/2$ rad.
<|tool|>python
import sympy
print(sympy.Rational(1, 2) * 18 ** 2 * (3 * sympy.pi / 2))
<|/tool|>
<|A|>243π<|/A|><|endoftext|>
```

```record
stage: 63.4
lane: sector_area_pi_multiple
seed: 331
source: sampler
tool: python
kind: value
tokens: 86
---
Work out the sector area $A=(1/2)r²t$ for $r=12$ and $t=15π/8$ rad.
<|tool|>python
import sympy
print(sympy.Rational(1, 2) * 12 ** 2 * (15 * sympy.pi / 8))
<|/tool|>
<|A|>135π<|/A|><|endoftext|>
```

```lane
stage: 63.5
lane: first_quadrant axis_coordinate quadrant_signs
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: search('^At angle', q) => unit_circle_point(m1)
op: unit_circle_point(m2)
```

```record
stage: 63.5
lane: first_quadrant
seed: 1
source: sampler
tool: lean
kind: value
tokens: 122
---
Determine the unit-circle coordinate $(cos t,sin t)$ at $t=π/6$.
<|tool|>lean
import Mathlib
theorem t : Real.cos (Real.pi / 6) = √3 / 2 ∧ Real.sin (Real.pi / 6) = 1 / 2 := by
  constructor
  · rw [Real.cos_pi_div_six]
  · rw [Real.sin_pi_div_six]
<|/tool|>
<|A|>(√3/2,1/2)<|/A|><|endoftext|>
```

```record
stage: 63.5
lane: first_quadrant
seed: 346
source: sampler
tool: lean
kind: value
tokens: 229
---
At angle $t=−11π/6$, work out the point $(cos t,sin t)$ on the unit circle.
<|tool|>lean
import Mathlib
theorem t : Real.cos (-11 * Real.pi / 6) = √3 / 2 ∧ Real.sin (-11 * Real.pi / 6) = 1 / 2 := by
  constructor
  · rw [show -11 * Real.pi / 6 = -(2 * Real.pi - Real.pi / 6) by ring, Real.cos_neg, Real.cos_two_pi_sub, Real.cos_pi_div_six]
  · rw [show -11 * Real.pi / 6 = -(2 * Real.pi - Real.pi / 6) by ring, Real.sin_neg, Real.sin_two_pi_sub, Real.sin_pi_div_six]
    ring
<|/tool|>
<|A|>(√3/2,1/2)<|/A|><|endoftext|>
```

```record
stage: 63.5
lane: axis_coordinate
seed: 2
source: sampler
tool: lean
kind: value
tokens: 87
---
Compute the unit-circle coordinate $(cos t,sin t)$ at $t=0$.
<|tool|>lean
import Mathlib
theorem t : Real.cos 0 = 1 ∧ Real.sin 0 = 0 := by
  constructor
  · rw [Real.cos_zero]
  · rw [Real.sin_zero]
<|/tool|>
<|A|>(1,0)<|/A|><|endoftext|>
```

```record
stage: 63.5
lane: axis_coordinate
seed: 356
source: sampler
tool: lean
kind: value
tokens: 218
---
At angle $t=7π/2$, calculate the point $(cos t,sin t)$ on the unit circle.
<|tool|>lean
import Mathlib
theorem t : Real.cos (7 * Real.pi / 2) = 0 ∧ Real.sin (7 * Real.pi / 2) = -1 := by
  constructor
  · rw [show 7 * Real.pi / 2 = Real.pi / 2 + Real.pi + 2 * Real.pi by ring, Real.cos_add_two_pi, Real.cos_add_pi, Real.cos_pi_div_two]
    ring
  · rw [show 7 * Real.pi / 2 = Real.pi / 2 + Real.pi + 2 * Real.pi by ring, Real.sin_add_two_pi, Real.sin_add_pi, Real.sin_pi_div_two]
<|/tool|>
<|A|>(0,−1)<|/A|><|endoftext|>
```

```record
stage: 63.5
lane: quadrant_signs
seed: 5
source: sampler
tool: lean
kind: value
tokens: 184
---
At angle $t=−π/3$, calculate the point $(cos t,sin t)$ on the unit circle.
<|tool|>lean
import Mathlib
theorem t : Real.cos (-Real.pi / 3) = 1 / 2 ∧ Real.sin (-Real.pi / 3) = -√3 / 2 := by
  constructor
  · rw [show -Real.pi / 3 = -(Real.pi / 3) by ring, Real.cos_neg, Real.cos_pi_div_three]
  · rw [show -Real.pi / 3 = -(Real.pi / 3) by ring, Real.sin_neg, Real.sin_pi_div_three]
    ring
<|/tool|>
<|A|>(1/2,−√3/2)<|/A|><|endoftext|>
```

```record
stage: 63.5
lane: quadrant_signs
seed: 288
source: sampler
tool: lean
kind: value
tokens: 251
---
At angle $t=15π/4$, work out the point $(cos t,sin t)$ on the unit circle.
<|tool|>lean
import Mathlib
theorem t : Real.cos (15 * Real.pi / 4) = √2 / 2 ∧ Real.sin (15 * Real.pi / 4) = -√2 / 2 := by
  constructor
  · rw [show 15 * Real.pi / 4 = 2 * Real.pi - Real.pi / 4 + 2 * Real.pi by ring, Real.cos_add_two_pi, Real.cos_two_pi_sub, Real.cos_pi_div_four]
  · rw [show 15 * Real.pi / 4 = 2 * Real.pi - Real.pi / 4 + 2 * Real.pi by ring, Real.sin_add_two_pi, Real.sin_two_pi_sub, Real.sin_pi_div_four]
    ring
<|/tool|>
<|A|>(√2/2,−√2/2)<|/A|><|endoftext|>
```

```lane
stage: 63.5
lane: tangent_exact
tool: lean
kind: value
type: expr
hole-type: ℝ
degenerate: search('π/2\\$', q)
degenerate: search('t=0\\$', q)
op: search('^At angle', q) => tan_value_m(m1)
op: tan_value_m(m2)
```

```record
stage: 63.5
lane: tangent_exact
seed: 9
source: sampler
tool: lean
kind: value
tokens: 118
---
At angle $t=5π/6$, compute $tan t$.
<|tool|>lean
import Mathlib
theorem t : Real.tan (5 * Real.pi / 6) = -√3 / 3 := by
  rw [show 5 * Real.pi / 6 = Real.pi - Real.pi / 6 by ring, Real.tan_pi_sub, Real.tan_pi_div_six]
  field_simp
  norm_num
<|/tool|>
<|A|>−√3/3<|/A|><|endoftext|>
```

```record
stage: 63.5
lane: tangent_exact
seed: 112
source: sampler
tool: lean
kind: value
tokens: 147
---
Work out the exact value of $tan t$ at $t=11π/3$.
<|tool|>lean
import Mathlib
theorem t : Real.tan (11 * Real.pi / 3) = -√3 := by
  rw [show 11 * Real.pi / 3 = Real.pi - Real.pi / 3 + Real.pi + Real.pi + Real.pi by ring, Real.tan_add_pi, Real.tan_add_pi, Real.tan_add_pi, Real.tan_pi_sub, Real.tan_pi_div_three]
<|/tool|>
<|A|>−√3<|/A|><|endoftext|>
```

```lane
stage: 63.6
lane: quadrant_i quadrant_ii quadrant_iii quadrant_iv axis_angle negative_angle
tool: lean
kind: value verdict
type: expr
type: $0; (+ +) => pattern
type: $0; (− +) => pattern
type: $0; (− −) => pattern
type: $0; (+ −) => pattern
type: $0; (+ 0) => pattern
type: $0; (0 +) => pattern
type: $0; (− 0) => pattern
type: $0; (0 −) => pattern
hole-type: ℝ
degenerate: search('t=0\\$', q)
op: search('signs of \\$\\(cos', q) => reference_angle_signs(m2)
op: reference_angle_signs(m1)
```

```record
stage: 63.6
lane: quadrant_i
seed: 2
source: sampler
tool: lean
kind: value
tokens: 465
---
Give the reference angle and the signs of $(cos t,sin t)$ for $t=25π/12$.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (25 * π / 12)| = π / 12 ∧ 0 < Real.cos (25 * π / 12) ∧ 0 < Real.sin (25 * π / 12) := by
  have h1 : Real.cos (25 * π / 12) = Real.cos (π / 12) := by
    rw [show 25 * π / 12 = π / 12 + (1 : ℤ) * (2 * π) by push_cast; ring, Real.cos_add_int_mul_two_pi]
  have h2 : Real.sin (25 * π / 12) = Real.sin (π / 12) := by
    rw [show 25 * π / 12 = π / 12 + (1 : ℤ) * (2 * π) by push_cast; ring, Real.sin_add_int_mul_two_pi]
  have h3 : 0 < Real.cos (π / 12) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have h4 : 0 < Real.sin (π / 12) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨?_, by linarith, by linarith⟩
  rw [h1, abs_of_pos h3, Real.arccos_cos (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
<|/tool|>
<|A|>π/12; (+ +)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: quadrant_i
seed: 91
source: sampler
tool: lean
kind: value
tokens: 483
---
Give the reference angle and the signs of $(cos t,sin t)$ for $t=29π/12$.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (29 * π / 12)| = 5 * π / 12 ∧ 0 < Real.cos (29 * π / 12) ∧ 0 < Real.sin (29 * π / 12) := by
  have h1 : Real.cos (29 * π / 12) = Real.cos (5 * π / 12) := by
    rw [show 29 * π / 12 = 5 * π / 12 + (1 : ℤ) * (2 * π) by push_cast; ring, Real.cos_add_int_mul_two_pi]
  have h2 : Real.sin (29 * π / 12) = Real.sin (5 * π / 12) := by
    rw [show 29 * π / 12 = 5 * π / 12 + (1 : ℤ) * (2 * π) by push_cast; ring, Real.sin_add_int_mul_two_pi]
  have h3 : 0 < Real.cos (5 * π / 12) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have h4 : 0 < Real.sin (5 * π / 12) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨?_, by linarith, by linarith⟩
  rw [h1, abs_of_pos h3, Real.arccos_cos (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
<|/tool|>
<|A|>5π/12; (+ +)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: quadrant_ii
seed: 1
source: sampler
tool: lean
kind: value
tokens: 415
---
At $t=5π/8$, give the reference angle and the quadrant signs.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (5 * π / 8)| = 3 * π / 8 ∧ Real.cos (5 * π / 8) < 0 ∧ 0 < Real.sin (5 * π / 8) := by
  have h1 : Real.cos (5 * π / 8) = -Real.cos (3 * π / 8) := by
    rw [show 5 * π / 8 = π - 3 * π / 8 by ring, Real.cos_pi_sub]
  have h2 : Real.sin (5 * π / 8) = Real.sin (3 * π / 8) := by
    rw [show 5 * π / 8 = π - 3 * π / 8 by ring, Real.sin_pi_sub]
  have h3 : 0 < Real.cos (3 * π / 8) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have h4 : 0 < Real.sin (3 * π / 8) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨?_, by linarith, by linarith⟩
  rw [h1, abs_neg, abs_of_pos h3, Real.arccos_cos (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
<|/tool|>
<|A|>3π/8; (− +)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: quadrant_ii
seed: 85
source: sampler
tool: lean
kind: value
tokens: 503
---
At $t=31π/12$, obtain the reference angle and the quadrant signs.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (31 * π / 12)| = 5 * π / 12 ∧ Real.cos (31 * π / 12) < 0 ∧ 0 < Real.sin (31 * π / 12) := by
  have h1 : Real.cos (31 * π / 12) = -Real.cos (5 * π / 12) := by
    rw [show 31 * π / 12 = π - 5 * π / 12 + (1 : ℤ) * (2 * π) by push_cast; ring, Real.cos_add_int_mul_two_pi, Real.cos_pi_sub]
  have h2 : Real.sin (31 * π / 12) = Real.sin (5 * π / 12) := by
    rw [show 31 * π / 12 = π - 5 * π / 12 + (1 : ℤ) * (2 * π) by push_cast; ring, Real.sin_add_int_mul_two_pi, Real.sin_pi_sub]
  have h3 : 0 < Real.cos (5 * π / 12) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have h4 : 0 < Real.sin (5 * π / 12) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨?_, by linarith, by linarith⟩
  rw [h1, abs_neg, abs_of_pos h3, Real.arccos_cos (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
<|/tool|>
<|A|>5π/12; (− +)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: quadrant_iii
seed: 7
source: sampler
tool: lean
kind: value
tokens: 404
---
Find the reference angle and the signs of $(cos t,sin t)$ for $t=4π/3$.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (4 * π / 3)| = π / 3 ∧ Real.cos (4 * π / 3) < 0 ∧ Real.sin (4 * π / 3) < 0 := by
  have h1 : Real.cos (4 * π / 3) = -Real.cos (π / 3) := by
    rw [show 4 * π / 3 = π / 3 + π by ring, Real.cos_add_pi]
  have h2 : Real.sin (4 * π / 3) = -Real.sin (π / 3) := by
    rw [show 4 * π / 3 = π / 3 + π by ring, Real.sin_add_pi]
  have h3 : 0 < Real.cos (π / 3) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have h4 : 0 < Real.sin (π / 3) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨?_, by linarith, by linarith⟩
  rw [h1, abs_neg, abs_of_pos h3, Real.arccos_cos (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
<|/tool|>
<|A|>π/3; (− −)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: quadrant_iii
seed: 257
source: sampler
tool: lean
kind: value
tokens: 504
---
At $t=41π/12$, find the reference angle and the quadrant signs.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (41 * π / 12)| = 5 * π / 12 ∧ Real.cos (41 * π / 12) < 0 ∧ Real.sin (41 * π / 12) < 0 := by
  have h1 : Real.cos (41 * π / 12) = -Real.cos (5 * π / 12) := by
    rw [show 41 * π / 12 = 5 * π / 12 + π + (1 : ℤ) * (2 * π) by push_cast; ring, Real.cos_add_int_mul_two_pi, Real.cos_add_pi]
  have h2 : Real.sin (41 * π / 12) = -Real.sin (5 * π / 12) := by
    rw [show 41 * π / 12 = 5 * π / 12 + π + (1 : ℤ) * (2 * π) by push_cast; ring, Real.sin_add_int_mul_two_pi, Real.sin_add_pi]
  have h3 : 0 < Real.cos (5 * π / 12) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have h4 : 0 < Real.sin (5 * π / 12) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨?_, by linarith, by linarith⟩
  rw [h1, abs_neg, abs_of_pos h3, Real.arccos_cos (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
<|/tool|>
<|A|>5π/12; (− −)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: quadrant_iv
seed: 9
source: sampler
tool: lean
kind: value
tokens: 460
---
Determine the reference angle and the signs of $(cos t,sin t)$ for $t=5π/3$.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (5 * π / 3)| = π / 3 ∧ 0 < Real.cos (5 * π / 3) ∧ Real.sin (5 * π / 3) < 0 := by
  have h1 : Real.cos (5 * π / 3) = Real.cos (π / 3) := by
    rw [show 5 * π / 3 = -(π / 3) + (1 : ℤ) * (2 * π) by push_cast; ring, Real.cos_add_int_mul_two_pi, Real.cos_neg]
  have h2 : Real.sin (5 * π / 3) = -Real.sin (π / 3) := by
    rw [show 5 * π / 3 = -(π / 3) + (1 : ℤ) * (2 * π) by push_cast; ring, Real.sin_add_int_mul_two_pi, Real.sin_neg]
  have h3 : 0 < Real.cos (π / 3) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have h4 : 0 < Real.sin (π / 3) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨?_, by linarith, by linarith⟩
  rw [h1, abs_of_pos h3, Real.arccos_cos (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
<|/tool|>
<|A|>π/3; (+ −)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: quadrant_iv
seed: 92
source: sampler
tool: lean
kind: value
tokens: 500
---
Give the reference angle and the signs of $(cos t,sin t)$ for $t=19π/12$.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (19 * π / 12)| = 5 * π / 12 ∧ 0 < Real.cos (19 * π / 12) ∧ Real.sin (19 * π / 12) < 0 := by
  have h1 : Real.cos (19 * π / 12) = Real.cos (5 * π / 12) := by
    rw [show 19 * π / 12 = -(5 * π / 12) + (1 : ℤ) * (2 * π) by push_cast; ring, Real.cos_add_int_mul_two_pi, Real.cos_neg]
  have h2 : Real.sin (19 * π / 12) = -Real.sin (5 * π / 12) := by
    rw [show 19 * π / 12 = -(5 * π / 12) + (1 : ℤ) * (2 * π) by push_cast; ring, Real.sin_add_int_mul_two_pi, Real.sin_neg]
  have h3 : 0 < Real.cos (5 * π / 12) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have h4 : 0 < Real.sin (5 * π / 12) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨?_, by linarith, by linarith⟩
  rw [h1, abs_of_pos h3, Real.arccos_cos (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
<|/tool|>
<|A|>5π/12; (+ −)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: axis_angle
seed: 5
source: sampler
tool: lean
kind: value
tokens: 154
---
For $t=π$, find ref angle and signs.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos π| = 0 ∧ Real.cos π < 0 ∧ Real.sin π = 0 := by
  have h1 : Real.cos π = -1 := by
    rw [Real.cos_pi]
  have h2 : Real.sin π = 0 := by
    rw [Real.sin_pi]
  rw [h1, h2]
  norm_num [Real.arccos_zero, Real.arccos_one]
<|/tool|>
<|A|>0; (− 0)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: axis_angle
seed: 171
source: sampler
tool: lean
kind: value
tokens: 326
---
Obtain the reference angle and the signs of $(cos t,sin t)$ for $t=3π/2$.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (3 * π / 2)| = π / 2 ∧ Real.cos (3 * π / 2) = 0 ∧ Real.sin (3 * π / 2) < 0 := by
  have h1 : Real.cos (3 * π / 2) = 0 := by
    rw [show 3 * π / 2 = -(π / 2) + (1 : ℤ) * (2 * π) by push_cast; ring, Real.cos_add_int_mul_two_pi, Real.cos_neg, Real.cos_pi_div_two]
  have h2 : Real.sin (3 * π / 2) = -1 := by
    rw [show 3 * π / 2 = -(π / 2) + (1 : ℤ) * (2 * π) by push_cast; ring, Real.sin_add_int_mul_two_pi, Real.sin_neg, Real.sin_pi_div_two]
  rw [h1, h2]
  norm_num [Real.arccos_zero, Real.arccos_one]
<|/tool|>
<|A|>π/2; (0 −)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: negative_angle
seed: 19
source: sampler
tool: lean
kind: value
tokens: 478
---
Obtain the reference angle and the signs of $(cos t,sin t)$ for $t=−14π/3$.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (-14 * π / 3)| = π / 3 ∧ Real.cos (-14 * π / 3) < 0 ∧ Real.sin (-14 * π / 3) < 0 := by
  have h1 : Real.cos (-14 * π / 3) = -Real.cos (π / 3) := by
    rw [show -14 * π / 3 = π / 3 + π + (-3 : ℤ) * (2 * π) by push_cast; ring, Real.cos_add_int_mul_two_pi, Real.cos_add_pi]
  have h2 : Real.sin (-14 * π / 3) = -Real.sin (π / 3) := by
    rw [show -14 * π / 3 = π / 3 + π + (-3 : ℤ) * (2 * π) by push_cast; ring, Real.sin_add_int_mul_two_pi, Real.sin_add_pi]
  have h3 : 0 < Real.cos (π / 3) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have h4 : 0 < Real.sin (π / 3) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨?_, by linarith, by linarith⟩
  rw [h1, abs_neg, abs_of_pos h3, Real.arccos_cos (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
<|/tool|>
<|A|>π/3; (− −)<|/A|><|endoftext|>
```

```record
stage: 63.6
lane: negative_angle
seed: 356
source: sampler
tool: lean
kind: value
tokens: 511
---
Determine the reference angle and the signs of $(cos t,sin t)$ for $t=−31π/12$.
<|tool|>lean
import Mathlib
open Real
theorem t : Real.arccos |Real.cos (-31 * π / 12)| = 5 * π / 12 ∧ Real.cos (-31 * π / 12) < 0 ∧ Real.sin (-31 * π / 12) < 0 := by
  have h1 : Real.cos (-31 * π / 12) = -Real.cos (5 * π / 12) := by
    rw [show -31 * π / 12 = 5 * π / 12 + π + (-2 : ℤ) * (2 * π) by push_cast; ring, Real.cos_add_int_mul_two_pi, Real.cos_add_pi]
  have h2 : Real.sin (-31 * π / 12) = -Real.sin (5 * π / 12) := by
    rw [show -31 * π / 12 = 5 * π / 12 + π + (-2 : ℤ) * (2 * π) by push_cast; ring, Real.sin_add_int_mul_two_pi, Real.sin_add_pi]
  have h3 : 0 < Real.cos (5 * π / 12) := Real.cos_pos_of_mem_Ioo ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩
  have h4 : 0 < Real.sin (5 * π / 12) := Real.sin_pos_of_pos_of_lt_pi (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
  refine ⟨?_, by linarith, by linarith⟩
  rw [h1, abs_neg, abs_of_pos h3, Real.arccos_cos (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])]
<|/tool|>
<|A|>5π/12; (− −)<|/A|><|endoftext|>
```

```lane
stage: 63.7
lane: angle_from_omega
tool: python
kind: value
type: expr
op: search('x=wt', q) => swept_angle(m2, m3)
op: swept_angle(m1, m2)
```

```record
stage: 63.7
lane: angle_from_omega
seed: 7
source: sampler
tool: python
kind: value
tokens: 62
---
Determine the angle $x=wt$ when $w=π/12$ rad/s and $t=15$ s.
<|tool|>python
import sympy
print(sympy.pi / 12 * 15)
<|/tool|>
<|A|>5π/4<|/A|><|endoftext|>
```

```record
stage: 63.7
lane: angle_from_omega
seed: 145
source: sampler
tool: python
kind: value
tokens: 71
---
At angular velocity $w=23π/12$ rad/s for $t=11$ s, determine the swept angle $x$.
<|tool|>python
import sympy
print(23 * sympy.pi / 12 * 11)
<|/tool|>
<|A|>253π/12<|/A|><|endoftext|>
```

```lane
stage: 63.7
lane: angular_velocity_exact
tool: python
kind: value
type: expr
op: search('w=x/t', q) => angular_velocity(m2, m3)
op: angular_velocity(m1, m2)
```

```record
stage: 63.7
lane: angular_velocity_exact
seed: 1
source: sampler
tool: python
kind: value
tokens: 65
---
An object turns $x=13π/6$ rad in $t=3$ s. What is the angular velocity $w$.
<|tool|>python
import sympy
print(13 * sympy.pi / 6 / 3)
<|/tool|>
<|A|>13π/18<|/A|><|endoftext|>
```

```record
stage: 63.7
lane: angular_velocity_exact
seed: 259
source: sampler
tool: python
kind: value
tokens: 69
---
What is the angular velocity $w=x/t$ for $x=13π/6$ rad and $t=11$ s.
<|tool|>python
import sympy
print(13 * sympy.pi / 6 / 11)
<|/tool|>
<|A|>13π/66<|/A|><|endoftext|>
```

```lane
stage: 63.7
lane: time_from_angle
tool: python
kind: value
type: rational
op: search('t=x/w', q) => sweep_time(m2, m3)
op: sweep_time(m1, m2)
```

```record
stage: 63.7
lane: time_from_angle
seed: 5
source: sampler
tool: python
kind: value
tokens: 69
---
$x=11π/3$ rad, $w=3π/2$ rad/s. Find $t$.
<|tool|>python
import sympy
print(11 * sympy.pi / 3 / (3 * sympy.pi / 2))
<|/tool|>
<|A|>22/9<|/A|><|endoftext|>
```

```record
stage: 63.7
lane: time_from_angle
seed: 263
source: sampler
tool: python
kind: value
tokens: 78
---
An angle $x=21π/4$ rad is swept at $w=11π/6$ rad/s. Compute the time $t$.
<|tool|>python
import sympy
print(21 * sympy.pi / 4 / (11 * sympy.pi / 6))
<|/tool|>
<|A|>63/22<|/A|><|endoftext|>
```


## 6. Contract check

Each op line's `search(...)` names the template form it reads (`^At angle`,
`w=x/t`, `x=wt`, `t=x/w`, `coterminal angle $u∈`, `$s=rt$`, `$A=(1/2)r²t$`);
the other forms read the angle as the first `$…$` span. The proof shape is a
function of the op and of the quadrant and the number of turns, which the angle
in the question fixes. The 63.6 verdict (the sign pattern) is decided by the
op from the angle, and a guess that names another pattern is refused
(`verdict_disagrees`, test `test_the_reference_angle_op_refuses_every_other_sign_pattern`).
A Python program writes the formula the question names, with the question's
values in place: the program shape is fixed by the lane.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | Constant-answer lanes: 63.3 `arc_length_zero` (0, 50/50) and 63.4 `sector_area_zero` (0, 50/50), each its own template group. Each folds into the value lane of its stage or leaves the curriculum. | census seeds 1-400 | blocks |
| B-2 | 63.2 `boundary_wrap` draws t already in [0, 2π) (120/120), so the answer is t (120/120). Its templates are those of `positive_wrap` and `negative_wrap` (one template group, `ignored/spec03/w-g63/n1/census.md`). The sibling draws t outside [0, 2π) in these frames, or the lane folds into `positive_wrap`. | census seeds 1-400 (`ignored/spec03/w-g63/n1/census.md`) | blocks |
| B-3 | Instance-level drops by `degenerate:`: 63.1 `degree_to_radian` at 0° answers the given 0 (6/209); 63.5 `tangent_exact` at t = 0 answers 0 (8/94), and at t = π/2, 3π/2 answers `undefined` (13/94), which has no statement because Mathlib's `Real.tan` is total (`Real.tan_pi_div_two`, band-10 lean/ev/none_rows.lean `e1`, `e2`). 21/94 in all. | census seeds 1-400 | does not block |
| B-4 | 63.6 asks the reference angle of t = 0 on 12/73 `axis_angle` draws: t = 0 has no turn and no quadrant to reduce, and its answer `0; (+ 0)` is the given angle. `reference_angle_signs` refuses it (`op_arg_type`) and the lane drops it (`degenerate:`). | census seeds 1-400; test `test_an_op_refuses_an_instance_its_statement_does_not_describe` | does not block |
| B-5 | Few answers, from the exact-value table: 63.5 `first_quadrant` (18 instances, 3 answers, modal 41%), `axis_coordinate` (24 instances, 4 answers, modal 42%); 63.6 `axis_angle` (13 instances after B-4, 4 answers, modal 43%), `quadrant_i`..`quadrant_iv` (21-23 instances, 7 answers each). Counts are of admitted draws (W-G63 AFTER admission). There are only four axis directions and three table angles per quadrant. They are kept: each record proves the value from Mathlib's lemmas. | census seeds 1-400 | does not block |

## 9. Conventions

- Degrees in a statement are the factor `π / 180`.
- The 63.5 records write `Real.pi` (the band-10 trig ops), the other Lean stages `π` under `open Real`. Within one lane block the form is fixed, so the `open` line does not depend on the answer (L48).
- A zero angle or radius makes a Python op refuse the draw (`NotApplicable`): written in, `22 * 0` no longer depends on the other factor (N-45). The zero-angle lanes are `none` (§8 B-1).
- The reference angle is stated as `Real.arccos |Real.cos t|`, not as a "reference angle" definition (Mathlib has none). Rejected: stating only `|Real.cos t| = Real.cos α` with `0 ≤ α ≤ π/2`; it needs a second conjunct for the range and proves the same thing longer.

## 10. Open questions for the maintainer

- 63.6 `axis_angle` has 6 distinct instances. It is kept as a record (the sign pattern and the value come from Mathlib's lemmas); a ruling that six instances are too few would make it `beside`.

## 11. Not verified

- `lint_records.py` on this file: see the gate file EVIDENCE N5 (W-G63).
- Review-only rules of STYLE §10: the faithfulness column of §2 is a reading, not a check.
