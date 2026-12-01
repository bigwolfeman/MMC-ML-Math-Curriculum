# Trace family: geometry.beside_claims_9

Status: new sibling family, written to [STYLE.md](../STYLE.md) v2.2 (2026-09-26); the lint result is in §11.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: SIB-BESIDE-G9. Date: 2026-09-26.

Op lanes: migrated

The eight lanes are Lean op lanes (Spec 03 T-604, W-GEO): 9.13
`short_leg_sides` uses the figure op `thirty_sixty_sides`, the seven verdict
lanes the verdict figures of `ops/lean_geometry.py`. The verdict ops (`VERDICTS` in `ops/lean_geometry.py`) state the decided proposition and its negation (`¬`, or `≠`/`∉`), so no refutation is written beside `t` (T-405 L-2). For seeds 1-400 every
record is the template lane's, except the 9.10 refutation, which states each
fact on its own `have` line (lean-recipes.md §4 F-3: one `nlinarith` line of
164 SmolLM2 tokens). The hypotenuse figure reads the three angles from the
question and refuses a triangle other than 30°-60°-90°. Its statement states
`∠ A B C` and the right angle, not the 30° at `A`, which they fix: an unused
angle hypothesis made the kernel print `unused variable` for all 400 admitted
rows of 9.13, and R-1 trained it as the response (W-WARN 2026-10-05,
[foundations-strategy.md §9 F-11](foundations-strategy.md#9-conventions-decided)).
Both 9.13 lanes declare `wording: 30`.

This family holds the corrected siblings of the band-9 verdict lanes of all
seven band-9 substages (maintainer ruling R1: the old stages are not edited). Each
old verdict lane drew one verdict, and several old templates stated it. Each
sibling asks one template bank for both verdicts, draws the verdict 50/50
independently of the template, and states every value its statement needs
([foundations-strategy.md §8 B-1, B-2](foundations-strategy.md#8-beside-stage-requirements)).
The verdict tables, proof texts and witness blocks are the beside exemplars of
foundations-strategy.md §5.1-§5.7, now emitted by generators.

## 1. Substages covered

| id | name | generator | beside_of | lanes | requirement |
|---|---|---|---|---|---|
| 9.10 | Right-Triangle Altitude Claim | `altitude_claim_9_10` | 9.4 `validate_altitude`, `reject_altitude_claim` | `altitude_claim` | B-1, B-2, B-4 |
| 9.11 | Common-Height Area Claim | `common_height_claim_9_11` | 9.6 `validate_common_height`, `reject_height_mismatch` | `common_height_claim` | B-1, B-2 |
| 9.12 | Similarity Correspondence Claim | `correspondence_claim_9_12` | 9.5 `reject_correspondence`, `validate_similarity_ratios` | `correspondence_claim` | B-1, B-2, B-17 |
| 9.13 | 30-60-90 Hypotenuse Claim and Sides | `special_right_claim_9_13` | 9.7 `validate_special_ratio`, `reject_hypotenuse_claim`, `unit_short_boundary` | `hypotenuse_claim`, `short_leg_sides` | B-1, B-3, B-7 |
| 9.14 | Isosceles Angle Claim | `isosceles_claim_9_14` | 9.3 `validate_isosceles_angles`, `reject_isosceles_angles` | `isosceles_claim` | B-1, B-2, B-13, B-16 |
| 9.15 | Triangle Angle Claim | `triangle_claim_9_15` | 9.1 `validate_triangle_sum`, `reject_triangle_sum` | `triangle_claim` | B-1, B-2, B-16 |
| 9.16 | Parallel Converse Claim | `parallel_claim_9_16` | 9.2 `converse_parallel_check`, `reject_parallel_claim` | `parallel_claim` | B-1, B-14, B-15 |

All seven generators are in `generators/beside_siblings/geometry_09.py`.
Instances: 9.10 p = k·a², q = k·b², h = k·a·b with k in [1, 12] and coprime
a, b in [1, 9] (B-4: generated, not the old 3-4 fixed triples); 9.11 and 9.12
a coprime ratio m/n with m, n in [1, 12] and a unit u in [1, 60]; 9.13 a short
leg s in [1, 999]; 9.14 a base angle in [1, 89]; 9.15 two angles a, b with
a + b ≤ 179; 9.16 an angle in [1, 179]. A reject draw moves the claimed value
by 1 to 3. A 9.14 reject draw either splits the base angles (the sum stays
180°) or moves the apex (the base angles stay equal), so neither test alone
decides the verdict.

The 9.2 same-side lanes (`same_side_converse`, `reject_same_side_sum`) have no
sibling here: 9.16 covers the corresponding-angle converse only (§11).

```coverage
module: beside_siblings/geometry_09.py
stage | lane | tool | status | note
9.10 | altitude_claim | lean | record | verdict table P / ¬ P; `valid altitude` by a rational coordinate witness, `reject altitude claim` by the Pythagorean identities and `nlinarith` (foundations-strategy.md §6.3)
9.11 | common_height_claim | lean | record | verdict table P / ¬ P over an orientation; `witness:` proves the `[Fact]` hypothesis satisfiable (STYLE.md §5.3)
9.12 | correspondence_claim | lean | record | verdict table P / ¬ P; the statement asserts a nondegenerate triangle ABC (B-17); the witness is a scaled right isosceles triangle
9.13 | hypotenuse_claim | lean | record | verdict table P / ¬ P with the angle hypotheses in binders; `witness:` is the NONE-LANES-1 §2 variant (b) construction
9.13 | short_leg_sides | lean | record | value lane, holes BC ; AC ; AB (the answer triple, REVIEW-2 B-4), uniqueness proof from foundations-strategy.md §5.7 `unit_short_boundary`
9.14 | isosceles_claim | lean | record | verdict table ∃ / ¬ ∃; the valid polarity is the apex construction of foundations-strategy.md §5.3 (ruling P1)
9.15 | triangle_claim | lean | record | verdict table ∃ / ¬ ∃, over 512: the valid polarity builds a triangle with two given angles by the law-of-sines construction lemma (866-867 tokens in foundations-strategy.md §5.1, the shortest faithful form found there; ruling P1); the reject polarity is about 225 tokens
9.16 | parallel_claim | lean | record | verdict table `Parallel` / `¬ Parallel` (B-15) with `witness:`, over 512: the oriented-angle proof of the converse (about 950 tokens) and the not-parallel proof (about 655 tokens) have no shorter Mathlib route found (foundations-strategy.md §5.2)
```

## 2. Tool

`lean` (band 9; STYLE.md §6.1 bands 9-30). Every outcome has a statement: the
valid label is an existence statement proved by a witness (ruling P1: the real
construction, not a shadow), the reject label is its negation proved from the
defining facts. 9.13's claim lane and 9.16 keep the old lanes' signature form (the
hypotheses in binders, the claim as the conclusion), whose
exclusivity needs the `witness:` block of the old lane block.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds <s>`
(SmolLM2 token counts as printed).

`sample_stage.py 9.10 --seeds 1 3`:

```text
stage 9.10  generator altitude_claim_9_10  class olympiad_data.generators.beside_siblings.geometry_09.AltitudeClaimGenerator

===== seed 1  tokens 188  answer 'valid altitude'
The altitude from the right angle $C$ of triangle $ABC$ meets $AB$ at $D$. Given $AD=40$ and $DB=250$, decide whether $CD=100$ is possible.
<|S|>
<|0|> given: right_triangle(ACB), altitude(CD), AD=40, DB=250, claim(CD=100)
<|1|> goal: accept_or_reject
<|2|> use: right_triangle_altitude_precondition
<|3|> fact: CD²=AD·DB
<|4|> $CD²=100×100=10,000$
<|5|> $AD·DB=40×250=10,000$
<|6|> check: 10,000=10,000
<|/S|>
<|A|>
valid altitude
<|/A|>

===== seed 3  tokens 172  answer 'reject altitude claim'
The altitude from the right angle $C$ of triangle $ABC$ meets $AB$ at $D$. Given $AD=40$ and $DB=10$, decide whether $CD=21$ is possible.
<|S|>
<|0|> given: right_triangle(ACB), altitude(CD), AD=40, DB=10, claim(CD=21)
<|1|> goal: accept_or_reject
<|2|> use: right_triangle_altitude_precondition
<|3|> fact: CD²=AD·DB
<|4|> $CD²=21×21=441$
<|5|> $AD·DB=40×10=400$
<|6|> check: 441≠400
<|/S|>
<|A|>
reject altitude claim
<|/A|>
```

`sample_stage.py 9.11 --seeds 1 2`:

```text
stage 9.11  generator common_height_claim_9_11  class olympiad_data.generators.beside_siblings.geometry_09.CommonHeightClaimGenerator

===== seed 1  tokens 190  answer 'reject common-height claim'
$B$ divides segment $AC$ so that $AB:BC=5:2$. For a point $D$, is it possible that $[ABD]=161$ and $[CBD]=64$?
<|S|>
<|0|> given: B∈AC, AB:BC=5:2, [ABD]=161, [CBD]=64, common_height(D,AC)
<|1|> goal: accept_or_reject
<|2|> use: area_ratio_common_height_precondition
<|3|> fact: [ABD]/[CBD]=AB/BC
<|4|> $[ABD]·2=161×2=322$
<|5|> $[CBD]·5=64×5=320$
<|6|> check: 322≠320
<|/S|>
<|A|>
reject common-height claim
<|/A|>

===== seed 2  tokens 206  answer 'consistent equal heights'
$B$ divides segment $AC$ so that $AB:BC=12:11$. For a point $D$, is it possible that $[ABD]=660$ and $[CBD]=605$?
<|S|>
<|0|> given: B∈AC, AB:BC=12:11, [ABD]=660, [CBD]=605, common_height(D,AC)
<|1|> goal: accept_or_reject
<|2|> use: area_ratio_common_height_precondition
<|3|> fact: [ABD]/[CBD]=AB/BC
<|4|> $[ABD]·11=660×11=7,260$
<|5|> $[CBD]·12=605×12=7,260$
<|6|> check: 7,260=7,260
<|/S|>
<|A|>
consistent equal heights
<|/A|>
```

`sample_stage.py 9.12 --seeds 1 3`:

```text
stage 9.12  generator correspondence_claim_9_12  class olympiad_data.generators.beside_siblings.geometry_09.CorrespondenceClaimGenerator

===== seed 1  tokens 181  answer 'valid correspondence'
Triangle $ABC$ is claimed similar to triangle $DEF$ with $A$, $B$, $C$ matched to $D$, $E$, $F$. Given $AB:DE=2:5$, $BC=74$ and $EF=185$, decide whether the correspondence is valid.
<|S|>
<|0|> given: ABC→DEF, AB:DE=2:5, BC=74, EF=185
<|1|> goal: BC/EF=AB/DE?
<|2|> use: similar_triangle_precondition
<|3|> fact: BC/EF=AB/DE
<|4|> $BC·5=74×5=370$
<|5|> $EF·2=185×2=370$
<|6|> check: 370=370
<|/S|>
<|A|>
valid correspondence
<|/A|>

===== seed 3  tokens 187  answer 'reject correspondence'
A proposed similarity of triangles sends $A$, $B$, $C$ to $D$, $E$, $F$. If $AB:DE=8:11$, $BC=306$, and $EF=418$, is the correspondence valid?
<|S|>
<|0|> given: ABC→DEF, AB:DE=8:11, BC=306, EF=418
<|1|> goal: BC/EF=AB/DE?
<|2|> use: similar_triangle_precondition
<|3|> fact: BC/EF=AB/DE
<|4|> $BC·11=306×11=3,366$
<|5|> $EF·8=418×8=3,344$
<|6|> check: 3,366≠3,344
<|/S|>
<|A|>
reject correspondence
<|/A|>
```

`sample_stage.py 9.13 --seeds 1 2 5`:

```text
stage 9.13  generator special_right_claim_9_13  class olympiad_data.generators.beside_siblings.geometry_09.SpecialRightClaimGenerator

===== seed 1  tokens 191  answer 'reject hypotenuse claim'
Triangle $ABC$ has angles $\angle A=30°$, $\angle B=60°$, $\angle C=90°$ and short leg $BC=583$. Decide whether $AB=1,163$ is a valid hypotenuse.
<|S|>
<|0|> given: triangle(ABC), ∠A=30°, ∠B=60°, ∠C=90°, BC=583, claim(AB=1,163)
<|1|> goal: accept_or_reject
<|2|> use: thirty_sixty_ninety_precondition
<|3|> fact: AB=2·BC
<|4|> $2·BC=2×583=1,166$
<|5|> check: 1,163≠1,166
<|/S|>
<|A|>
reject hypotenuse claim
<|/A|>

===== seed 2  tokens 181  answer 'valid hypotenuse claim'
In triangle $ABC$, $\angle A=30°$, $\angle B=60°$ and $\angle C=90°$. The short leg is $BC=94$, and the hypotenuse is claimed to be $AB=188$. Does the claim hold?
<|S|>
<|0|> given: triangle(ABC), ∠A=30°, ∠B=60°, ∠C=90°, BC=94, claim(AB=188)
<|1|> goal: accept_or_reject
<|2|> use: thirty_sixty_ninety_precondition
<|3|> fact: AB=2·BC
<|4|> $2·BC=2×94=188$
<|5|> check: 188=188
<|/S|>
<|A|>
valid hypotenuse claim
<|/A|>

===== seed 5  tokens 248  answer '(760, 760√3, 1,520)'
Triangle $ABC$ has $\angle A=30°$, $\angle B=60°$, $\angle C=90°$ and $BC=760$. Find the side lengths as $(BC, AC, AB)$.
<|S|>
<|0|> given: triangle(ABC), ∠A=30°, ∠B=60°, ∠C=90°, BC=760
<|1|> goal: (BC, AC, AB)
<|2|> use: thirty_sixty_ninety_ratio
<|3|> fact: BC:AC:AB=1:√3:2
<|4|> $AC=√3·BC=760√3$
<|5|> $AB=2·BC=2×760=1,520$
<|6|> check: AC²+BC²=3·760²+760²=4·577,600=2,310,400=1,520²=AB²
<|/S|>
<|A|>
(760, 760√3, 1,520)
<|/A|>
```

`sample_stage.py 9.14 --seeds 1 2`:

```text
stage 9.14  generator isosceles_claim_9_14  class olympiad_data.generators.beside_siblings.geometry_09.IsoscelesClaimGenerator

===== seed 1  tokens 230  answer 'reject isosceles claim'
In triangle $ABC$, $AB=AC$. Decide whether $\angle A=34°$, $\angle B=74°$, $\angle C=72°$ is possible.
<|S|>
<|0|> given: isosceles(ABC,AB=AC), claim(∠A=34°, ∠B=74°, ∠C=72°)
<|1|> goal: accept_or_reject
<|2|> use: isosceles_base_angle_precondition
<|3|> fact: AB=AC⇒∠B=∠C,∠A+∠B+∠C=180°
<|4|> $∠B−∠C=74°−72°=2°$
<|5|> $∠A+∠B+∠C=34°+74°+72°=180°$
<|6|> check: 2°≠0°,180°=180°
<|/S|>
<|A|>
reject isosceles claim
<|/A|>

===== seed 2  tokens 236  answer 'consistent isosceles angles'
Triangle $ABC$ with $AB=AC$ is claimed to have $\angle A=156°$, $\angle B=12°$, $\angle C=12°$. Is it consistent?
<|S|>
<|0|> given: isosceles(ABC,AB=AC), claim(∠A=156°, ∠B=12°, ∠C=12°)
<|1|> goal: accept_or_reject
<|2|> use: isosceles_base_angle_precondition
<|3|> fact: AB=AC⇒∠B=∠C,∠A+∠B+∠C=180°
<|4|> $∠B−∠C=12°−12°=0°$
<|5|> $∠A+∠B+∠C=156°+12°+12°=180°$
<|6|> check: 0°=0°,180°=180°
<|/S|>
<|A|>
consistent isosceles angles
<|/A|>
```

`sample_stage.py 9.15 --seeds 1 4`:

```text
stage 9.15  generator triangle_claim_9_15  class olympiad_data.generators.beside_siblings.geometry_09.TriangleClaimGenerator

===== seed 1  tokens 169  answer 'valid triangle angles'
Decide whether a triangle $ABC$ can have $\angle A=146°$, $\angle B=5°$ and $\angle C=29°$.
<|S|>
<|0|> given: triangle(ABC), claim(∠A=146°, ∠B=5°, ∠C=29°)
<|1|> goal: accept_or_reject
<|2|> use: triangle_angle_sum_precondition
<|3|> fact: ∠A+∠B+∠C=180°
<|4|> $∠A+∠B+∠C=146°+5°+29°=180°$
<|5|> check: 180°=180°
<|/S|>
<|A|>
valid triangle angles
<|/A|>

===== seed 4  tokens 175  answer 'reject triangle claim'
A triangle $ABC$ is claimed to have $\angle A=78°$, $\angle B=14°$ and $\angle C=89°$. Is the claim valid?
<|S|>
<|0|> given: triangle(ABC), claim(∠A=78°, ∠B=14°, ∠C=89°)
<|1|> goal: accept_or_reject
<|2|> use: triangle_angle_sum_precondition
<|3|> fact: ∠A+∠B+∠C=180°
<|4|> $∠A+∠B+∠C=78°+14°+89°=181°$
<|5|> check: 181°≠180°
<|/S|>
<|A|>
reject triangle claim
<|/A|>
```

`sample_stage.py 9.16 --seeds 1 2`:

```text
stage 9.16  generator parallel_claim_9_16  class olympiad_data.generators.beside_siblings.geometry_09.ParallelClaimGenerator

===== seed 1  tokens 228  answer 'not parallel'
Line $BC$ crosses line $l$ at $B$ and line $m$ at $C$; $F$ is on ray $BC$ beyond $C$. With $A$ on $l$ and $D$ on $m$ on one side of $BC$, $\angle ABC=146°$ and $\angle DCF=143°$. Decide whether $l∥m$.
<|S|>
<|0|> given: transversal(BC), B∈l, C∈m, Sbtw(B,C,F), same_side(A,D), ∠ABC=146°, ∠DCF=143°
<|1|> goal: l∥m?
<|2|> use: corresponding_angles_converse
<|3|> fact: l∥m⇔∠ABC=∠DCF
<|4|> $∠ABC−∠DCF=146°−143°=3°$
<|5|> check: 3°≠0°
<|/S|>
<|A|>
not parallel
<|/A|>

===== seed 2  tokens 222  answer 'parallel'
A transversal meets line $l$ at $B$ and line $m$ at $C$, and $F$ lies on it beyond $C$. Points $A$ on $l$ and $D$ on $m$ are on the same side of the transversal, with $\angle ABC=24°$ and $\angle DCF=24°$. Is $l∥m$?
<|S|>
<|0|> given: transversal(BC), B∈l, C∈m, Sbtw(B,C,F), same_side(A,D), ∠ABC=24°, ∠DCF=24°
<|1|> goal: l∥m?
<|2|> use: corresponding_angles_converse
<|3|> fact: l∥m⇔∠ABC=∠DCF
<|4|> $∠ABC−∠DCF=24°−24°=0°$
<|5|> check: 0°=0°
<|/S|>
<|A|>
parallel
<|/A|>
```

## 4. Instance and IR

- 9.10: `p, q, h : ℕ⁺`; `ans := valid altitude` iff `h² = p·q`. The statement
  fixes the configuration: right angle at C, D strictly between A and B, CD ⟂ AB.
- 9.11: `m, n, x, y : ℕ⁺`; `ans := consistent equal heights` iff `x·n = y·m`.
- 9.12: `m, n, b, e : ℕ⁺`; `ans := valid correspondence` iff `b·n = e·m`.
- 9.13: `s, c : ℕ⁺`; claim lane `ans := valid hypotenuse claim` iff `c = 2s`;
  sides lane `ans := (s, s√3, 2s)`, `read: ($0, $1, $2) => ($1, $2)`.
- 9.14: `a, b, c : ℕ⁺` (angles at A, B, C in degrees); `ans := consistent
  isosceles angles` iff `b = c` and `a + b + c = 180`.
- 9.15: `a, b, c : ℕ⁺`; `ans := valid triangle angles` iff `a + b + c = 180`.
- 9.16: `t, u : ℕ⁺` (`∠ABC`, `∠DCF`); `ans := parallel` iff `t = u`.
- `answer_type`: label (all claim lanes), record (sides lane).
- `cert_payload` carries the drawn numbers, `branch` (the label) and
  `sibling_family`; the oracle
  `certification/oracles/beside_families_g9.py` recomputes each verdict by
  cross-multiplication, squaring or an angle sum and binds the trace's `check:` line (C2).

## 5. Tool records

Each lane block is the old lane's verdict table (or value block) with the
sibling's stage and lane. The proof texts are the exemplars' texts with the
instance's numbers.

### 5.1 Stage 9.10, right-triangle altitude claim

```lane
stage: 9.10
lane: altitude_claim
tool: lean
kind: verdict
type: reject altitude claim => label
type: valid altitude => label
op: altitude_verdict(n1, n2, n3)
```

```record
stage: 9.10
lane: altitude_claim
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 422
---
The altitude from the right angle $C$ of triangle $ABC$ meets $AB$ at $D$. Given $AD=40$ and $DB=250$, decide whether $CD=100$ is possible.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = 40 ∧ dist B D = 250 ∧ dist C D = 100 := by
  refine ⟨!₂[-40, 0], !₂[250, 0], !₂[0, 100], 0, ?_, ⟨⟨40 / 290, ⟨by norm_num, by norm_num⟩, ?_⟩, ?_, ?_⟩, ?_, ?_, ?_, ?_⟩
  all_goals first
    | rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]; norm_num [PiLp.inner_apply, Fin.sum_univ_two]
    | ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]
    | intro h1; simpa using congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h1
    | rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]; norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>valid altitude<|/A|><|endoftext|>
```

```record
stage: 9.10
lane: altitude_claim
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 467
---
The altitude from the right angle $C$ of triangle $ABC$ meets $AB$ at $D$. Given $AD=40$ and $DB=10$, decide whether $CD=21$ is possible.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = 40 ∧ dist B D = 10 ∧ dist C D = 21 := by
  rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6⟩
  have h7 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h7
  have h10 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h11 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h8, h9, h10, h11, dist_comm D B]
<|/tool|>
<|A|>reject altitude claim<|/A|><|endoftext|>
```

```record
stage: 9.10
lane: altitude_claim
seed: 196
source: sampler
tool: lean
kind: verdict
tokens: 479
---
Triangle $ABC$ has a right angle at $C$, and $D$ is the foot of the altitude from $C$, with $AD=196$ and $DB=144$. Can the altitude $CD$ be $167$?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = 196 ∧ dist B D = 144 ∧ dist C D = 167 := by
  rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6⟩
  have h7 : ∠ B D C = π / 2 := by
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
  have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3
  have h9 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h7
  have h10 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1
  have h11 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi
  nlinarith [h8, h9, h10, h11, dist_comm D B]
<|/tool|>
<|A|>reject altitude claim<|/A|><|endoftext|>
```

### 5.2 Stage 9.11, common-height area claim

```lane
stage: 9.11
lane: common_height_claim
tool: lean
kind: verdict
type: consistent equal heights => label
type: reject common-height claim => label
op: common_height_ratio_verdict(n1, n2, n3, n4)
```

```record
stage: 9.11
lane: common_height_claim
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 364
---
$B$ divides segment $AC$ so that $AB:BC=5:2$. For a point $D$, is it possible that $[ABD]=161$ and $[CBD]=64$?
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (5 / 2 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 161 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 64 := by
  rintro ⟨A, B, C, D, h1, h2, h3⟩
  rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul, ← neg_vsub_eq_vsub_rev C B, map_neg, LinearMap.neg_apply, abs_neg] at h2
  generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 h3
  norm_num at h2
  linarith
<|/tool|>
<|A|>reject common-height claim<|/A|><|endoftext|>
```

```record
stage: 9.11
lane: common_height_claim
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 463
---
$B$ divides segment $AC$ so that $AB:BC=12:11$. For a point $D$, is it possible that $[ABD]=660$ and $[CBD]=605$?
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (12 / 11 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 660 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 605 := by
  have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, 1210]| = |x| * 1210 := by
    intro x
    rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
    simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]
  refine ⟨!₂[12 / 11, 0], 0, !₂[-1, 0], !₂[0, 1210], by ext i; fin_cases i <;> simp, ?_, ?_⟩
  · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
  · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
<|/tool|>
<|A|>consistent equal heights<|/A|><|endoftext|>
```

```record
stage: 9.11
lane: common_height_claim
seed: 28
source: sampler
tool: lean
kind: verdict
tokens: 467
---
Triangles $ABD$ and $CBD$ share vertex $D$, and $B$ lies on segment $AC$ with $AB:BC=9:10$. Can their areas be $[ABD]=414$ and $[CBD]=460$?
<|tool|>lean
import Mathlib
theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (9 / 10 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = 414 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = 460 := by
  have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, 920]| = |x| * 920 := by
    intro x
    rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
    simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]
  refine ⟨!₂[9 / 10, 0], 0, !₂[-1, 0], !₂[0, 920], by ext i; fin_cases i <;> simp, ?_, ?_⟩
  · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
  · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
<|/tool|>
<|A|>consistent equal heights<|/A|><|endoftext|>
```

### 5.3 Stage 9.12, similarity correspondence claim

```lane
stage: 9.12
lane: correspondence_claim
tool: lean
kind: verdict
type: reject correspondence => label
type: valid correspondence => label
op: correspondence_ratio_verdict(n1, n2, n3, n4)
```

```record
stage: 9.12
lane: correspondence_claim
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 456
---
Triangle $ABC$ is claimed similar to triangle $DEF$ with $A$, $B$, $C$ matched to $D$, $E$, $F$. Given $AB:DE=2:5$, $BC=74$ and $EF=185$, decide whether the correspondence is valid.
<|tool|>lean
import Mathlib
theorem t : ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = 2 / 5 ∧ dist B C = 74 ∧ dist E F = 185 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
  refine ⟨(2 / 5 : ℝ) • !₂[0, 185], (2 / 5 : ℝ) • 0, (2 / 5 : ℝ) • !₂[185, 0], !₂[0, 185], 0, !₂[185, 0], ?_, ?_, ?_, ?_, 2 / 5, ?_⟩
  · rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
    norm_num
  all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]
<|/tool|>
<|A|>valid correspondence<|/A|><|endoftext|>
```

```record
stage: 9.12
lane: correspondence_claim
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 370
---
A proposed similarity of triangles sends $A$, $B$, $C$ to $D$, $E$, $F$. If $AB:DE=8:11$, $BC=306$, and $EF=418$, is the correspondence valid?
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = 8 / 11 ∧ dist B C = 306 ∧ dist E F = 418 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
  rintro ⟨A, B, C, D, E, F, -, h1, h2, h3, x, h4⟩
  have h5 := h4 0 1
  have h6 := h4 1 2
  simp at h5 h6
  have h7 : dist D E ≠ 0 := fun h8 => by rw [h8, div_zero] at h1; norm_num at h1
  rw [h5, mul_div_assoc, div_self h7, mul_one] at h1
  rw [h1, h2, h3] at h6
  norm_num at h6
<|/tool|>
<|A|>reject correspondence<|/A|><|endoftext|>
```

```record
stage: 9.12
lane: correspondence_claim
seed: 135
source: sampler
tool: lean
kind: verdict
tokens: 470
---
Triangle $ABC$ is claimed similar to triangle $DEF$ with $A$, $B$, $C$ matched to $D$, $E$, $F$. Given $AB:DE=11:10$, $BC=451$ and $EF=410$, decide whether the correspondence is valid.
<|tool|>lean
import Mathlib
theorem t : ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = 11 / 10 ∧ dist B C = 451 ∧ dist E F = 410 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
  refine ⟨(11 / 10 : ℝ) • !₂[0, 410], (11 / 10 : ℝ) • 0, (11 / 10 : ℝ) • !₂[410, 0], !₂[0, 410], 0, !₂[410, 0], ?_, ?_, ?_, ?_, 11 / 10, ?_⟩
  · rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
    norm_num
  all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]
<|/tool|>
<|A|>valid correspondence<|/A|><|endoftext|>
```

### 5.4 Stage 9.13, 30-60-90 hypotenuse claim and sides

```lane
stage: 9.13
lane: hypotenuse_claim
tool: lean
kind: verdict
type: reject hypotenuse claim => label
type: valid hypotenuse claim => label
op: thirty_sixty_hypotenuse_verdict(n1, n2, n3, n4, n5)
wording: 30
```

```record
stage: 9.13
lane: hypotenuse_claim
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 286
---
Triangle $ABC$ has angles $\angle A=30°$, $\angle B=60°$, $\angle C=90°$ and short leg $BC=583$. Decide whether $AB=1,163$ is a valid hypotenuse.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 583) : ¬ dist A B = 1163 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  intro h6
  linarith
<|/tool|>
<|A|>reject hypotenuse claim<|/A|><|endoftext|>
```

```record
stage: 9.13
lane: hypotenuse_claim
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 279
---
In triangle $ABC$, $\angle A=30°$, $\angle B=60°$ and $\angle C=90°$. The short leg is $BC=94$, and the hypotenuse is claimed to be $AB=188$. Does the claim hold?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 94) : dist A B = 188 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  linarith
<|/tool|>
<|A|>valid hypotenuse claim<|/A|><|endoftext|>
```

```record
stage: 9.13
lane: hypotenuse_claim
seed: 143
source: sampler
tool: lean
kind: verdict
tokens: 291
---
In triangle $ABC$, $\angle A=30°$, $\angle B=60°$ and $\angle C=90°$. The short leg is $BC=872$, and the hypotenuse is claimed to be $AB=1,741$. Does the claim hold?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 872) : ¬ dist A B = 1741 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h3] at h5
  intro h6
  linarith
<|/tool|>
<|A|>reject hypotenuse claim<|/A|><|endoftext|>
```

```lane
stage: 9.13
lane: short_leg_sides
tool: lean
kind: value
type: record
read: ($0, $1, $2) => ($0, $1, $2)
hole-type: ℝ ; ℝ ; ℝ
op: thirty_sixty_sides(n4, n1, n2, n3)
wording: 30
```

```record
stage: 9.13
lane: short_leg_sides
seed: 5
source: sampler
tool: lean
kind: value
tokens: 392
---
Triangle $ABC$ has $\angle A=30°$, $\angle B=60°$, $\angle C=90°$ and $BC=760$. Find the side lengths as $(BC, AC, AB)$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 760) : dist B C = 760 ∧ dist A C = 760 * √3 ∧ dist A B = 1520 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6
  rw [Real.cos_pi_div_three, h3] at h5
  rw [Real.sin_pi_div_three] at h6
  exact ⟨h3, by linear_combination -h6 + √3 * h5, by linarith⟩
<|/tool|>
<|A|>(760, 760√3, 1,520)<|/A|><|endoftext|>
```

```record
stage: 9.13
lane: short_leg_sides
seed: 289
source: sampler
tool: lean
kind: value
tokens: 393
---
For triangle $ABC$ with $\angle A=30°$, $\angle B=60°$, $\angle C=90°$ and short leg $BC=830$, write the sides as $(BC, AC, AB)$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A B C = 60 * π / 180) (h2 : ∠ A C B = 90 * π / 180) (h3 : dist B C = 830) : dist B C = 830 ∧ dist A C = 830 * √3 ∧ dist A B = 1660 := by
  have h4 : ∠ A C B = π / 2 := by linarith
  have h5 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h4
  have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h4
  rw [EuclideanGeometry.angle_comm C B A, h1, show (60 : ℝ) * π / 180 = π / 3 by ring] at h5 h6
  rw [Real.cos_pi_div_three, h3] at h5
  rw [Real.sin_pi_div_three] at h6
  exact ⟨h3, by linear_combination -h6 + √3 * h5, by linarith⟩
<|/tool|>
<|A|>(830, 830√3, 1,660)<|/A|><|endoftext|>
```

### 5.5 Stage 9.14, isosceles angle claim

```lane
stage: 9.14
lane: isosceles_claim
tool: lean
kind: verdict
type: consistent isosceles angles => label
type: reject isosceles claim => label
op: isosceles_angles_verdict(n1, n2, n3)
```

```record
stage: 9.14
lane: isosceles_claim
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 259
---
In triangle $ABC$, $AB=AC$. Decide whether $\angle A=34°$, $\angle B=74°$, $\angle C=72°$ is possible.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = 34 * π / 180 ∧ ∠ A B C = 74 * π / 180 ∧ ∠ A C B = 72 * π / 180 := by
  rintro ⟨A, B, C, h1, h2, h3, h4, h5⟩
  linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
<|/tool|>
<|A|>reject isosceles claim<|/A|><|endoftext|>
```

```record
stage: 9.14
lane: isosceles_claim
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 502
---
Triangle $ABC$ with $AB=AC$ is claimed to have $\angle A=156°$, $\angle B=12°$, $\angle C=12°$. Is it consistent?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = 156 * π / 180 ∧ ∠ A B C = 12 * π / 180 ∧ ∠ A C B = 12 * π / 180 := by
  have h1 : ∀ x : ℝ, 0 < x → x < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = x := by
    intro x h2 h3
    refine ⟨0, !₂[1, 0], !₂[Real.cos x, Real.sin x], Ne.symm (by simp), by simp [EuclideanSpace.dist_eq, Fin.sum_univ_two], ?_⟩
    rw [EuclideanGeometry.angle, InnerProductGeometry.angle]
    simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two, Real.arccos_cos h2.le h3.le]
  obtain ⟨A, B, C, h4, h5, h6⟩ := h1 (156 * π / 180) (by positivity) (by linarith [Real.pi_pos])
  exact ⟨A, B, C, h4, h5, h6, by constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h5, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h4.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
<|/tool|>
<|A|>consistent isosceles angles<|/A|><|endoftext|>
```

```record
stage: 9.14
lane: isosceles_claim
seed: 286
source: sampler
tool: lean
kind: verdict
tokens: 502
---
Triangle $ABC$ with $AB=AC$ is claimed to have $\angle A=160°$, $\angle B=10°$, $\angle C=10°$. Is it consistent?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = 160 * π / 180 ∧ ∠ A B C = 10 * π / 180 ∧ ∠ A C B = 10 * π / 180 := by
  have h1 : ∀ x : ℝ, 0 < x → x < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = x := by
    intro x h2 h3
    refine ⟨0, !₂[1, 0], !₂[Real.cos x, Real.sin x], Ne.symm (by simp), by simp [EuclideanSpace.dist_eq, Fin.sum_univ_two], ?_⟩
    rw [EuclideanGeometry.angle, InnerProductGeometry.angle]
    simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two, Real.arccos_cos h2.le h3.le]
  obtain ⟨A, B, C, h4, h5, h6⟩ := h1 (160 * π / 180) (by positivity) (by linarith [Real.pi_pos])
  exact ⟨A, B, C, h4, h5, h6, by constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h5, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h4.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
<|/tool|>
<|A|>consistent isosceles angles<|/A|><|endoftext|>
```

### 5.6 Stage 9.15, triangle angle claim

```lane
stage: 9.15
lane: triangle_claim
tool: lean
kind: verdict
type: reject triangle claim => label
type: valid triangle angles => label
op: triangle_angles_verdict(n1, n2, n3)
```

```record
stage: 9.15
lane: triangle_claim
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 864
---
Decide whether a triangle $ABC$ can have $\angle A=146°$, $\angle B=5°$ and $\angle C=29°$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = 146 * π / 180 ∧ ∠ A B C = 5 * π / 180 ∧ ∠ A C B = 29 * π / 180 := by
  have h1 : ∀ a s : ℝ, 0 < s → InnerProductGeometry.angle !₂[1, 0] (s • !₂[Real.cos a, Real.sin a]) = Real.arccos (Real.cos a) := by
    intro a s h2
    rw [InnerProductGeometry.angle_smul_right_of_pos _ _ h2, InnerProductGeometry.angle]
    simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
  have h2 : ∀ x y : ℝ, 0 < x → 0 < y → x + y < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = x ∧ ∠ A B C = y := by
    intro x y h3 h4 h5
    have h6 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h7 : (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] - !₂[1, 0] = (Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i <;> simp <;> field_simp; rw [Real.sin_add]; ring
    refine ⟨0, !₂[1, 0], (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], Ne.symm (by simp), ?_, ?_⟩
    · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)) h6), Real.arccos_cos h3.le (by linarith)]
    · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, h7, zero_sub, InnerProductGeometry.angle_neg_left, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)) h6), Real.arccos_cos (by linarith) (by linarith), sub_sub_cancel]
  obtain ⟨A, B, C, h3, h4, h5⟩ := h2 (146 * π / 180) (5 * π / 180) (by positivity) (by positivity) (by linarith [Real.pi_pos])
  exact ⟨A, B, C, h3, h4, h5, by linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h3.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
<|/tool|>
<|A|>valid triangle angles<|/A|><|endoftext|>
```

```record
stage: 9.15
lane: triangle_claim
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 227
---
A triangle $ABC$ is claimed to have $\angle A=78°$, $\angle B=14°$ and $\angle C=89°$. Is the claim valid?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = 78 * π / 180 ∧ ∠ A B C = 14 * π / 180 ∧ ∠ A C B = 89 * π / 180 := by
  rintro ⟨A, B, C, h1, h2, h3, h4⟩
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
<|/tool|>
<|A|>reject triangle claim<|/A|><|endoftext|>
```

```record
stage: 9.15
lane: triangle_claim
seed: 120
source: sampler
tool: lean
kind: verdict
tokens: 871
---
A triangle $ABC$ is claimed to have $\angle A=49°$, $\angle B=119°$ and $\angle C=12°$. Is the claim valid?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = 49 * π / 180 ∧ ∠ A B C = 119 * π / 180 ∧ ∠ A C B = 12 * π / 180 := by
  have h1 : ∀ a s : ℝ, 0 < s → InnerProductGeometry.angle !₂[1, 0] (s • !₂[Real.cos a, Real.sin a]) = Real.arccos (Real.cos a) := by
    intro a s h2
    rw [InnerProductGeometry.angle_smul_right_of_pos _ _ h2, InnerProductGeometry.angle]
    simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
  have h2 : ∀ x y : ℝ, 0 < x → 0 < y → x + y < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = x ∧ ∠ A B C = y := by
    intro x y h3 h4 h5
    have h6 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h7 : (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] - !₂[1, 0] = (Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i <;> simp <;> field_simp; rw [Real.sin_add]; ring
    refine ⟨0, !₂[1, 0], (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], Ne.symm (by simp), ?_, ?_⟩
    · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)) h6), Real.arccos_cos h3.le (by linarith)]
    · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, h7, zero_sub, InnerProductGeometry.angle_neg_left, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)) h6), Real.arccos_cos (by linarith) (by linarith), sub_sub_cancel]
  obtain ⟨A, B, C, h3, h4, h5⟩ := h2 (49 * π / 180) (119 * π / 180) (by positivity) (by positivity) (by linarith [Real.pi_pos])
  exact ⟨A, B, C, h3, h4, h5, by linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h3.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
<|/tool|>
<|A|>valid triangle angles<|/A|><|endoftext|>
```

### 5.7 Stage 9.16, parallel converse claim

```lane
stage: 9.16
lane: parallel_claim
tool: lean
kind: verdict
type: not parallel => label
type: parallel => label
op: corresponding_parallel_verdict(n1, n2)
```

```record
stage: 9.16
lane: parallel_claim
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 679
---
Line $BC$ crosses line $l$ at $B$ and line $m$ at $C$; $F$ is on ray $BC$ beyond $C$. With $A$ on $l$ and $D$ on $m$ on one side of $BC$, $\angle ABC=146°$ and $\angle DCF=143°$. Decide whether $l∥m$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = 146 * π / 180) (h4 : ∠ D C F = 143 * π / 180) : ¬ line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  intro h5
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h5
  obtain ⟨r, h6⟩ := Submodule.mem_span_singleton.1 (h5 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))
  have h7 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h6, neg_vsub_eq_vsub_rev]
  rcases lt_trichotomy (-r) 0 with h8 | h8 | h8
  · have h9 := AffineSubspace.sOppSide_smul_vsub_vadd_left h2.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h8
    rw [← h7, vsub_vadd] at h9
    exact h2.not_sOppSide h9.symm
  · rw [h8, zero_smul, vsub_eq_zero_iff_eq] at h7
    exact h2.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B C)
  · have h9 : ∠ D C B = π - ∠ A B C := by
      unfold EuclideanGeometry.angle
      rw [h7, InnerProductGeometry.angle_smul_left_of_pos _ _ h8, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
    linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h1.angle₁₂₃_eq_pi, Real.pi_pos]
<|/tool|>
<|A|>not parallel<|/A|><|endoftext|>
```

```record
stage: 9.16
lane: parallel_claim
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 971
---
A transversal meets line $l$ at $B$ and line $m$ at $C$, and $F$ lies on it beyond $C$. Points $A$ on $l$ and $D$ on $m$ are on the same side of the transversal, with $\angle ABC=24°$ and $\angle DCF=24°$. Is $l∥m$?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = 24 * π / 180) (h4 : ∠ D C F = 24 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := fun h8 => h2.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
  have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
  have h9 : ∡ D C B = ∡ D C F + π := h1.oangle_eq_add_pi_right h8
  have h10 : ∡ A B C = ∡ D C F := by
    refine EuclideanGeometry.oangle_eq_of_angle_eq_of_sign_eq (by rw [h3, h4]) ?_
    have h11 := h2.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
    rw [EuclideanGeometry.oangle_rotate_sign C A B, ← EuclideanGeometry.oangle_swap₁₃_sign B A C, ← h11, ← EuclideanGeometry.oangle_rotate_sign B D C, h9, Real.Angle.sign_add_pi, neg_neg]
  unfold EuclideanGeometry.oangle at h9 h10
  rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h1.left_ne.symm), add_left_inj, ← h10] at h9
  have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h1.left_ne.symm) (vsub_ne_zero.2 h8)
  rw [Orientation.oangle_rev _ (D -ᵥ C) (C -ᵥ B), h9, add_neg_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
  obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
<|/tool|>
<|A|>parallel<|/A|><|endoftext|>
```

```record
stage: 9.16
lane: parallel_claim
seed: 34
source: sampler
tool: lean
kind: verdict
tokens: 975
---
A transversal meets line $l$ at $B$ and line $m$ at $C$, and $F$ lies on it beyond $C$. Points $A$ on $l$ and $D$ on $m$ are on the same side of the transversal, with $\angle ABC=150°$ and $\angle DCF=150°$. Is $l∥m$?
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = 150 * π / 180) (h4 : ∠ D C F = 150 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := fun h8 => h2.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
  have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
  have h9 : ∡ D C B = ∡ D C F + π := h1.oangle_eq_add_pi_right h8
  have h10 : ∡ A B C = ∡ D C F := by
    refine EuclideanGeometry.oangle_eq_of_angle_eq_of_sign_eq (by rw [h3, h4]) ?_
    have h11 := h2.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
    rw [EuclideanGeometry.oangle_rotate_sign C A B, ← EuclideanGeometry.oangle_swap₁₃_sign B A C, ← h11, ← EuclideanGeometry.oangle_rotate_sign B D C, h9, Real.Angle.sign_add_pi, neg_neg]
  unfold EuclideanGeometry.oangle at h9 h10
  rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h1.left_ne.symm), add_left_inj, ← h10] at h9
  have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h1.left_ne.symm) (vsub_ne_zero.2 h8)
  rw [Orientation.oangle_rev _ (D -ᵥ C) (C -ᵥ B), h9, add_neg_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
  obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
  rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
<|/tool|>
<|A|>parallel<|/A|><|endoftext|>
```

## 6. Contract check

Each question states every number its statement uses, names every point the
trace names (B-10), and asks for a verdict in words that do not decide it
("Is ... possible?", "decide whether", "Does the claim hold?"). The trace is
fixed: two products (or one doubling) and one comparison, whose relation
(`=` or `≠`) is computed. No template is drawn per verdict: the template index
and the verdict are independent draws (B-1), tested in
`tests/generators/test_beside_siblings_g9.py`. Degrees only (B-16).

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

This family is the sibling of foundations-strategy.md §8 B-1, B-2, B-3, B-4,
B-7, B-13, B-14, B-15, B-16 and B-17. It has no defect that needs a further sibling.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|

## 9. Conventions

- The claimed value is a near miss (±1 to ±3) on a reject draw, so the
  comparison, not the size of the numbers, decides the verdict.
- An angle claim names the vertex of every angle (`∠A`, `∠ABC`), and the Lean
  statement uses the same vertex (F-1 role map of foundations-strategy.md §9).
- 9.16 writes the relation as the glyph `∥` in the question, so neither label
  word occurs in the question text.

## 10. Open questions for the maintainer

None.

## 11. Not verified

Lint: `./.venv/bin/python scripts/trace_design/lint_records.py band-09-geometry/beside-claims.md --jobs 1`,
run with the v2.2 linter of the working tree at HEAD `d231276`, printed `SUMMARY PASS (v2 rules):
admissible records 23 (23 pass, 0 fail; python 0/0, lean 23/23), beside design
exemplars (NOT admissible) 0/0, controls 0/0, violations 0`.

Not verified:
- L86 kernel-checks one emitted record per (outcome, bind line, question
  template). The other draws of seeds 1-400 are fills of the same lane blocks
  but were not each kernel-checked.
- The 9.15 valid proof and both 9.16 proofs are the shortest faithful forms
  found in foundations-strategy.md §5.1 and §5.2; this family did not search
  for shorter ones.
- `lane_spec.fill_proof` leaves `#qN` unfilled in `witness:` lines, so the two
  witness lanes (9.13 `hypotenuse_claim`, 9.16 `parallel_claim`) bind `#k`
  slots with one `bind:` line. The filler was not changed (S22 owns it).
- 9.16 covers the corresponding-angle converse only. The 9.2 same-side lanes
  (`same_side_converse`, `reject_same_side_sum`) have no sibling yet.
- No training run has used these stages.
