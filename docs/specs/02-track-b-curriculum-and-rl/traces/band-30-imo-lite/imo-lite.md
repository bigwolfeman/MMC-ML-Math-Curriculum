# Trace family: `imo_lite` (band 30)

Status: new family (Spec 03 stage building, W-P30, 2026-10-16), STYLE.md v3.0 op lanes. Lint: see §11.

Op lanes: migrated (Spec 03 STYLE §8.5, W-P30, 2026-10-16). Every lane block states `op:` lines (`tool_records/ops/lean_imo.py`; `triangle_area2` of `ops/lean.py`; `origin_distance_sq` of `ops/lean_meta.py`; `square_value_count_refutation` and `line_inversion_radius` of `ops/lean_assembly.py`; `crt_system` of the band-16 module); there is no raw lane.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-P30. Measured at 4a2e379 plus this change, seeds 1-400, difficulty 1.0, SmolLM2-135M tokenizer for trained tokens. Lean `v4.31.0` with Mathlib on the 3070 through `scripts/trace_design/lean_check.sh` and the admission runner.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. Every record in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

**Result.** Band 30 is 12 substages of one generator module,
`imo_lite_stage30.py`. Each stage registers one generator with one lane. Each
question asks to "assemble" or "certify" a proof object from leaves and then
reports one value that one leaf computes. Where the question names that value
and its data, the record states it as a Mathlib user writes it, with the value
in the statement, and proves it. Of the 12 lanes, 6 are `record` (30.1, 30.2,
30.3, 30.4, 30.6, 30.11) and 6 are `beside` (30.5, 30.7, 30.8, 30.9, 30.10,
30.12); none is `none`. The evidence is in each row.

## 1. Substages covered

| id | generator | what the record states |
|---|---|---|
| 30.1 | `imo_lite_algebra_30_1` | f(p) + f(q) of f(x) = ax + b on ℤ |
| 30.2 | `imo_lite_inequality_30_2` | a² + b² = v and (a − b)² + 2ab = v |
| 30.3 | `imo_lite_fe_30_3` | the image of the domain under x ↦ sx + i, a `Finset ℕ` |
| 30.4 | `imo_lite_geometry_30_4` | AB² + AC² for three points of the plane |
| 30.5 | `imo_lite_number_theory_30_5` | beside: the merged CRT class (band-16 T-CRT) |
| 30.6 | `imo_lite_combinatorics_30_6` | a d-regular graph and its complement have C(V, 2) edges, C(V, 2) = v |
| 30.7 | `imo_lite_two_domain_30_7` | beside: AB² for A = (0, 0) |
| 30.8 | `imo_lite_three_domain_30_8` | beside: AB² for A = (0, 0) |
| 30.9 | `imo_lite_contradiction_30_9` | beside: the count of values of x² mod M, and x² ≢ t |
| 30.10 | `imo_lite_construction_30_10` | beside: the radius of the image of a line under an inversion |
| 30.11 | `imo_lite_proof_repair_30_11` | the area2 witness: \|det(B − A, C − A)\| = v and det ≠ 0 |
| 30.12 | `imo_lite_full_mixed_30_12` | beside: AB² for A = (0, 0) |

```coverage
module: imo_lite_stage30.py
stages: 30.1 30.2 30.3 30.4 30.5 30.6 30.7 30.8 30.9 30.10 30.11 30.12
stage | lane | tool | status | note
30.1 | imo_lite_algebra_proof | lean | record | excluded: the four frames that name no sum (`Certify the … using the two affine leaves at p=…, q=…`, `Assemble the two affine dependency leaves at p=… and q=… for …`), 141/400 (§8 B-1), and a point written `f(1,000)`, which the transcriber reads as a comma run, 9/400: 150/400 together; 250/400 admitted, 223 distinct answers, modal `336` 3/250; the op line reads s, i, p, q in the two frames that write f before p and q, and p, q, s, i in the rest; the statement keeps the `1x`, `0x` and `+0` the question writes (`1 * x + 0`)
30.2 | imo_lite_inequality_proof | lean | record | 400/400 admitted, 133 distinct answers, modal `2` 31/400; the identity's four 2s are references the op checks (400/400 draws write them); the hole stands on both sides of the identity, and a = b in 66/400 draws
30.3 | imo_lite_fe_proof | lean | record | 400/400 admitted, 62 distinct answers, modal `[10,15]` 21/400; 62 distinct instances; the image is a `Finset ℕ` and the DSL answer's list is strictly increasing in 400/400 draws, so the set reads it with no order lost; `codomain` in 44/400 draws is the frame's focus phrase (`codomain boundary`), no stated set
30.4 | imo_lite_geometry_proof | lean | record | excluded: a point written `(a,bbb)` (`B=(9,100)`), which reads as one number, 67/400 (§8 B-8); 333/400 admitted, 199 distinct answers, modal `7` 48/333; A = (0, 0) in 400/400 draws and B = A in 8 of the 333 kept draws (AB² = 0, kept: the question states it, §9)
30.5 | imo_lite_number_theory_proof | lean | beside | 3 instances in 400 draws, three fixed CRT pairs: (2 mod 6, 8 mod 9) 223/400, modal share 55.8%; (1 mod 5, 3 mod 7) 89/400; (8 mod 10, 18 mod 100) 88/400, where the second congruence implies the first and the answer `18 mod 100` copies it (§8 B-2); the beside record draws a pair from a range and uses the band-16 op `crt_system`
30.6 | imo_lite_combinatorics_proof | lean | record | 400/400 admitted, 6 distinct answers, modal `15` 108/400; 13 distinct (V, d), the answer C(V, 2) is a function of V alone, 6 values (§10); the witness graph of `u` is the cycle graph for d = 2 and a circulant graph for d = 1, 3
30.7 | imo_lite_two_domain_proof | lean | beside | the question names no quantity (0/400 draws name AB, a distance or a square outside the frames' focus phrases) and states no second domain; the answer is AB² of B = (dx, dy) from A = (0, 0) in 400/400; B=(a,bbb) reads as one number in 28/400 (§8 B-3)
30.8 | imo_lite_three_domain_proof | lean | beside | as 30.7: no quantity named (0/400), no second or third domain stated, the answer is AB² in 400/400; B=(a,bbb) in 53/400 (§8 B-4)
30.9 | imo_lite_contradiction_proof | lean | beside | the answer counts the values of x² mod M with 0 included (3 for M = 5) in 400/400 draws; the question asks `quadratic residues`, which exclude 0 (2 for M = 5); the answer is a function of M alone, 4 values over 16 instances (§8 B-6)
30.10 | imo_lite_construction_proof | lean | beside | the question names no quantity (0/400 name a radius, a circle or an image outside the frames' focus phrases) and places no line; the answer is R²/(2d) in 400/400 and copies R or d in 215/400; 9 distinct (R, d) (§8 B-7)
30.11 | imo_lite_proof_repair | lean | record | degenerate: a coordinate 1, so the witness copies the other coordinate, 111/400 (§8 B-9); 289/400 admitted, 31 distinct answers, modal `81` 23/289; A = (0, 0), B on the x-axis and C on the y-axis in 400/400 draws; the `cyclic-theorem repair` the question also names carries no value and no data (§8 B-9); the op is `triangle_area2`, as 28.13
30.12 | imo_lite_full_mixed_trace | lean | beside | as 30.7: no quantity named (0/400); the question also states a and b in 400/400 draws, which the answer (AB², 400/400) never reads (§8 B-5)
```

## 2. Tool

`lean` for every lane (STYLE §6.1: bands 9-30). The "proof graph" words
(`L_p`, `depends_on:`, `verified_by:`, `assemble:`, `leaf graph`, `proof
object`) are DSL wording and are not in any statement. Each question is one of
about 90 frames: a title (`IMO-Lite Geometry`), a focus phrase (`large distance
leaf`, `edge-case proof object`) and one sentence that holds the data. The
focus phrase never names the value; the sentence does or does not.

- 30.1: `f : ℤ → ℤ` with the hypothesis `∀ x : ℤ, f x = a * x + b`, and the
  value `f p + f q`. `norm_num [h1]` proves it. The question writes `1x`, `0x`
  and `+0`; the hypothesis keeps them (N-45 amendment, N-58).
- 30.2: the question writes the identity `a^2+b^2 = (a-b)^2 + 2ab`; the
  statement is `a ^ 2 + b ^ 2 = v ∧ (a - b) ^ 2 + 2 * a * b = v` over ℤ, so
  the value is the same on both sides and `u` pins it by the first conjunct.
- 30.3: `Finset.image (fun x : ℕ => s * x + i) {domain} = v`; `decide +kernel`.
- 30.4: A is a binder `A : EuclideanSpace ℝ (Fin 2)` with `h1 : A = !₂[ax, ay]`
  (it is used twice, L68); B and C are written in place.
  `EuclideanSpace.dist_eq` and `Real.sq_sqrt` give each square.
- 30.6: for every d-regular simple graph G on `Fin V`, the edges of G and of
  its complement count C(V, 2), and C(V, 2) = v. The handshake lemma
  (`sum_degrees_eq_twice_card_edges`) on G and on Gᶜ (degree V − 1 − d) gives
  both counts; `omega` adds them. `u` instantiates the statement at a real
  d-regular graph (the cycle graph for d = 2, a circulant graph otherwise), so
  the value is pinned by a graph that exists.
- 30.11: as 28.13 after W-DUP: `triangle_area2` of `ops/lean.py`, the absolute
  determinant of B − A and C − A, nonzero.

The beside lanes use the ops of their band-28 twins (28.4, 28.5, 28.10, 28.11),
with the corrected questions of §8.

## 3. Current DSL record

`./.venv/bin/python scripts/trace_design/sample_stage.py 30.1 --seeds 1`, 360
tokens:

```text
Build the two affine proof leaves and sum them for f(x)=38x+0, p=6, q=18.
<|S|>
<|0|> given: preconditions={P0}; f(x)=38x+0; p=6; q=18
<|1|> goal: assemble f(p)+f(q) <- {L_p,L_q}
<|2|> route: imo_lite_algebra_proof
<|3|> claim: P0 f(x)=38x+0; p=6; q=18
<|4|> lemma: L_p affine_value f(6)
<|5|> depends_on: L_p <- {P0}
<|6|> prove_leaf: L_p affine_value f(x)=38x+0 target=6 value=228
<|7|> verified_by: L_p <- algebra_affine_value
<|8|> lemma: L_q affine_value f(18)
<|9|> depends_on: L_q <- {P0}
<|0|> prove_leaf: L_q affine_value f(x)=38x+0 target=18 value=684
<|1|> verified_by: L_q <- algebra_affine_value_second
<|2|> assemble: target <- {L_p,L_q}
<|3|> check: f(p)+f(q)=228+684=912
<|4|> check: deps={L_p,L_q}; branches_exhaustive=single
<|5|> answer: 912
<|/S|>
<|A|>
912
<|/A|>
```

The DSL trace states each leaf value in `prove_leaf:` with no step that
computes it (a magic jump, §10). The tool record computes it: `norm_num [h1]`
evaluates `38 * 6 + 0 + (38 * 18 + 0)`.

## 4. Instance and IR

`imo_lite_stage30.py` carries no structured instance; every number of a record
comes from the question. The measurements that decide each row are
`ignored/spec03/w-p30/tools/measure.py` over `draws.jsonl` (census.py, seeds
1-400), output `ignored/spec03/w-p30/logs/measure.txt`:

```text
30.1: answer == f(p)+f(q): 400/400; no-sum frames 141/400; f(a,bbb) 9/400 (9 outside the no-sum frames); slope 0: 41/400
30.2: answer == a²+b²: 400/400; a == b: 66/400; the first four numbers are the identity's 2s: 400/400
30.3: answer == the image list in domain order: 400/400; the list is strictly increasing (equal to its set): 400/400
30.4: points (a,bbb) 67/400; of the rest: answer == AB²+AC²: 333/333; B = A (AB² = 0): 8
30.5: x≡2 mod 6, x≡8 mod 9: 223/400; x≡1 mod 5, x≡3 mod 7: 89/400; x≡8 mod 10, x≡18 mod 100: 88/400 (the second implies the first)
30.6: answer == C(V,2): 400/400; distinct (V, d) 13, distinct answers 6
30.7: names a quantity (outside the frames' focus phrases) 0/400; states a CRT pair 0/400; answer == AB² 400/400; B=(a,bbb) 28/400
30.8: names a quantity 0/400; states a CRT pair 0/400; answer == AB² 400/400; B=(a,bbb) 53/400
30.12: names a quantity 0/400; states a, b 400/400; answer == AB² 400/400; B=(a,bbb) 0/400
30.9: answer == |values of x² mod M| (0 counted): 400/400; == nonzero quadratic residues: 0/400; answer per M {5: 3, 7: 4, 11: 6, 13: 7}; distinct (t, M) 16
30.10: answer == R²/(2d): 400/400; copies R or d: 215/400; distinct (R, d) 9; names radius/circle/image 0/400
30.11: answer == bx*cy: 400/400; bx or cy == 1: 111/400; distinct (bx, cy) without a 1: 64
```

- 30.7 and 30.8 are titled `Two-Domain` and `Three-Domain`, and their DSL
  traces combine a CRT leaf and a distance leaf, but the question states only
  A and B; the answer is AB² alone.
- 30.11's DSL trace (seed 1) carries `claim: P0 cyclic(ABCD)`: D is never
  given, and the `cyclic-theorem repair` is a precondition step with no value.
  The answer is the area2 witness, which the question names and the record
  states.

## 5. Tool records

### 5.1 30.1

```lane
stage: 30.1
lane: imo_lite_algebra_proof
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^Build the two affine proof leaves|^Check both declared affine values', q) => affine_pair_sum(n1, n2, n3, n4)
op: affine_pair_sum(n3, n4, n1, n2)
exclude: search('using the two affine leaves at|Close the algebra proof graph for|Assemble the two affine dependency leaves|two-leaf algebra assembly', q)
exclude: search('\\(\\d+,\\d{3}\\)', q)
```

```record
stage: 30.1
lane: imo_lite_algebra_proof
seed: 1
source: sampler
tool: lean
kind: value
tokens: 110
---
Build the two affine proof leaves and sum them for f(x)=38x+0, p=6, q=18.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 38 * x + 0) : f 6 + f 18 = 912 := by
  norm_num [h1]
<|/tool|>
<|A|>912<|/A|><|endoftext|>
```

### 5.2 30.2

```lane
stage: 30.2
lane: imo_lite_inequality_proof
tool: lean
kind: value
type: int
hole-type: ℤ
op: square_sum_identity(n1, n2, n3, n4, n5, n6)
```

```record
stage: 30.2
lane: imo_lite_inequality_proof
seed: 1
source: sampler
tool: lean
kind: value
tokens: 115
---
Certify the equality case in IMO-Lite Inequality. Assemble a^2+b^2 = (a-b)^2 + 2ab with a=1, b=1.
<|tool|>lean
import Mathlib
theorem t : (1 : ℤ) ^ 2 + 1 ^ 2 = 2 ∧ ((1 : ℤ) - 1) ^ 2 + 2 * 1 * 1 = 2 := by
  norm_num
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

### 5.3 30.3

```lane
stage: 30.3
lane: imo_lite_fe_proof
tool: lean
kind: value
type: set
hole-type: Finset ℕ
op: affine_finite_image(n1, n2, d1)
```

```record
stage: 30.3
lane: imo_lite_fe_proof
seed: 1
source: sampler
tool: lean
kind: value
tokens: 105
---
IMO-Lite Functional Equation: recompute the finite-domain image of f(x)=2x+3 over domain=(0,1). Use the two-point finite domain.
<|tool|>lean
import Mathlib
theorem t : Finset.image (fun x : ℕ => 2 * x + 3) {0, 1} = {3, 5} := by
  decide +kernel
<|/tool|>
<|A|>[3,5]<|/A|><|endoftext|>
```

### 5.4 30.4

```lane
stage: 30.4
lane: imo_lite_geometry_proof
tool: lean
kind: value
type: int
hole-type: ℝ
op: squared_distance_sum(n1, n2, n3, n4, n5, n6, n7, n8)
exclude: search('\\(\\d+,\\d{3}\\)', q)
```

```record
stage: 30.4
lane: imo_lite_geometry_proof
seed: 1
source: sampler
tool: lean
kind: value
tokens: 195
---
Use IMO-Lite Geometry to verify the axis-aligned vector. Assemble AB^2+AC^2 for A=(0,0), B=(38,0), C=(18,0).
<|tool|>lean
import Mathlib
theorem t (A : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) : dist A !₂[38, 0] ^ 2 + dist A !₂[18, 0] ^ 2 = 1768 := by
  subst h1
  simp only [EuclideanSpace.dist_eq, Real.sq_sqrt (Finset.sum_nonneg fun _ _ => sq_nonneg _)]
  norm_num [Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>1,768<|/A|><|endoftext|>
```

### 5.5 30.5

```lane
stage: 30.5
lane: imo_lite_number_theory_proof
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: crt_system(n1, n2, n3, n4)
```

```record
stage: 30.5
lane: imo_lite_number_theory_proof
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-2: the pair is drawn from a range, not one of the three fixtures; the values changed (x==4 mod 6, x==7 mod 9 is no fixture) because the requirement is about the instance distribution
tokens: 112
---
IMO-Lite Number Theory: assemble the solvability lemma and CRT residue for x==4 mod 6, x==7 mod 9.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 6 = 4 ∧ x % 9 = 7 ↔ x % 18 = 16) ∧ 16 < 18 := by
  constructor <;> omega
<|/tool|>
<|A|>16 mod 18<|/A|><|endoftext|>
```

### 5.6 30.6

```lane
stage: 30.6
lane: imo_lite_combinatorics_proof
tool: lean
kind: value
type: int
hole-type: ℕ
op: regular_complement_choose(n1, n2, n3)
```

```record
stage: 30.6
lane: imo_lite_combinatorics_proof
seed: 1
source: sampler
tool: lean
kind: value
tokens: 275
---
Certify the cycle-graph count in IMO-Lite Combinatorics. Assemble C(V,2) from the regular graph and its complement for vertices=6, degree=2.
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 6)) [DecidableRel G.Adj] (h1 : G.IsRegularOfDegree 2) : G.edgeFinset.card + Gᶜ.edgeFinset.card = Nat.choose 6 2 ∧ Nat.choose 6 2 = 15 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  have h3 := Gᶜ.sum_degrees_eq_twice_card_edges
  rw [Finset.sum_congr rfl fun (x : Fin 6) _ => h1.degree_eq x] at h2
  rw [Finset.sum_congr rfl fun (x : Fin 6) _ => h1.compl.degree_eq x] at h3
  simp at h2 h3
  rw [Nat.choose_two_right]
  omega
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

### 5.7 30.7

```lane
stage: 30.7
lane: imo_lite_two_domain_proof
tool: lean
kind: value
type: int
hole-type: ℝ
op: origin_distance_sq(n3, n4)
```

```record
stage: 30.7
lane: imo_lite_two_domain_proof
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-3: AB² is named and B has a space after its comma; the old question names no quantity and no CRT pair
tokens: 128
---
IMO-Lite Two-Domain: for A=(0,0), B=(5, 12), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[5, 12] ^ 2 = 169 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>169<|/A|><|endoftext|>
```

### 5.8 30.8

```lane
stage: 30.8
lane: imo_lite_three_domain_proof
tool: lean
kind: value
type: int
hole-type: ℝ
op: origin_distance_sq(n3, n4)
```

```record
stage: 30.8
lane: imo_lite_three_domain_proof
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-4: AB² is named and B has a space after its comma; the old question names no quantity, no CRT pair and no gap
tokens: 133
---
IMO-Lite Three-Domain: for A=(0,0), B=(25, 25), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[25, 25] ^ 2 = 1250 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>1,250<|/A|><|endoftext|>
```

### 5.9 30.9

```lane
stage: 30.9
lane: imo_lite_contradiction_proof
tool: lean
kind: value
type: int
hole-type: ℕ
op: square_value_count_refutation(n1, n2, n3)
```

```record
stage: 30.9
lane: imo_lite_contradiction_proof
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-6: the count says what it counts (every value of x² mod M, 0 included); the old question says quadratic residues, which exclude 0
tokens: 135
---
IMO-Lite Contradiction: x is an integer. Refute $x^2\equiv 3\pmod{7}$ and count the distinct values of $x^2$ modulo 7.
<|tool|>lean
import Mathlib
theorem t : ((Finset.range 7).image (fun n : ℕ => n ^ 2 % 7)).card = 4 ∧ ∀ x : ZMod 7, x ^ 2 ≠ 3 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

### 5.10 30.10

```lane
stage: 30.10
lane: imo_lite_construction_proof
tool: lean
kind: value
type: int
hole-type: ℝ
op: line_inversion_radius(n1, n2, n3, n4)
```

```record
stage: 30.10
lane: imo_lite_construction_proof
seed: 6
source: beside
tool: lean
kind: value
note: §8 B-7: the line is placed (x = d) and the image circle's radius is asked; the old question names no quantity
tokens: 362
---
IMO-Lite Construction: the inversion with centre O=(0, 0) and radius R=12 maps the line l: x=8, at distance 8 from O, onto a circle through O; give its radius.
<|tool|>lean
import Mathlib
theorem t : ∀ p : EuclideanSpace ℝ (Fin 2), p 0 = 8 → dist (EuclideanGeometry.inversion 0 12 p) !₂[9, 0] = 9 := by
  intro p h1
  have h2 : ‖p‖ ^ 2 = 64 + p 1 ^ 2 := by
    rw [EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity), Fin.sum_univ_two, h1]
    norm_num
  have h3 : 0 < ‖p‖ ^ 2 := by rw [h2]; positivity
  rw [EuclideanGeometry.inversion, dist_zero_right, EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq (by positivity) (by norm_num), Fin.sum_univ_two]
  simp only [vsub_eq_sub, sub_zero, vadd_eq_add, add_zero, PiLp.smul_apply, smul_eq_mul, Real.dist_eq, sq_abs, h1, div_pow]
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one, h2]
  field_simp
  ring
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

### 5.11 30.11

```lane
stage: 30.11
lane: imo_lite_proof_repair
tool: lean
kind: value
type: int
hole-type: ℝ
op: triangle_area2(n1, n2, n3, n4, n5, n6)
degenerate: any(x == 1 for x in n)
```

```record
stage: 30.11
lane: imo_lite_proof_repair
seed: 1
source: sampler
tool: lean
kind: value
tokens: 233
---
IMO-Lite Proof Repair: assemble the area2 nondegeneracy witness and the cyclic-theorem repair for A=(0,0), B=(2,0), C=(0,5). Use the nondegenerate repair.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[0, 0]) (h2 : B = !₂[2, 0]) (h3 : C = !₂[0, 5]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 10 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

### 5.12 30.12

```lane
stage: 30.12
lane: imo_lite_full_mixed_trace
tool: lean
kind: value
type: int
hole-type: ℝ
op: origin_distance_sq(n3, n4)
```

```record
stage: 30.12
lane: imo_lite_full_mixed_trace
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-5: AB² is named, B has a space after its comma, and a, b, which the answer never reads, are dropped; the old question names no quantity
tokens: 124
---
IMO-Lite Full Mixed Trace: for A=(0,0), B=(3, 6), compute $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[3, 6] ^ 2 = 45 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>45<|/A|><|endoftext|>
```

## 6. Contract check

- Each record lane's question names the value (f(p)+f(q), the identity, the
  image, AB²+AC², C(V,2), the area2 witness) and states all its data. The op
  line fixes the statement and the proof; the guess is the only free part, and
  the op refuses a guess the numbers do not give (`value_disagrees`).
- 30.1 has two op lines, picked by the frame (the frames that write f before p
  and q read the numbers in another order). Both are q-only predicates.
- The `exclude:` and `degenerate:` predicates read `q` or `n` only, never `a`.
  None rejects more than half of a lane (L66): 30.1 150/400, 30.4 67/400,
  30.11 111/400.
- The value leak check of S3-NEWSTAGE §6 is in §11 per admitted lane.

## 7. Phrase classes

None: the question is the draw's question (STYLE v2.8 §2.1, R-10).

## 8. Beside-stage requirements

| id | requirement | evidence | blocks the record |
|---|---|---|---|
| B-1 | 30.1: the four frames `Certify the … using the two affine leaves at p=…, q=…`, `Close the algebra proof graph for …`, `Assemble the two affine dependency leaves at p=… and q=… for …` and `Return the certified two-leaf algebra assembly for …` name the leaves but not their sum. A sibling frame says `f(p)+f(q)`. | 141/400 draws | no: the frames are excluded |
| B-2 | 30.5: draw the CRT pair from a range (as 28.4), not from three fixtures; drop pairs where one congruence implies the other. | 3 instances; (8 mod 10, 18 mod 100) → `18 mod 100` copies the second congruence in 88/400 | yes |
| B-3 | 30.7: name the quantity (`compute $AB^2$`) and write B with a space after its comma, or state the second domain the title names. | 0/400 name a quantity; B=(a,bbb) 28/400 | yes |
| B-4 | 30.8: as B-3, for three domains. | 0/400 name a quantity; B=(a,bbb) 53/400 | yes |
| B-5 | 30.12: as B-3, and drop a and b, which the answer never reads (or make the answer read them). | 0/400 name a quantity; a, b stated 400/400 | yes |
| B-6 | 30.9: say what is counted (every value of x² mod M, 0 included), or count the nonzero residues and change the answer. | the answer counts 0 in 400/400; the words exclude it | yes |
| B-7 | 30.10: place the line (`l: x=d`) and ask the radius of its image circle. | 0/400 name a radius, circle or image; the answer copies R or d in 215/400 | yes |
| B-8 | 30.4 (and 30.7, 30.8): write a point with a space after its comma: `B=(9,100)` reads as the number 9,100. | 30.4 67/400 | no: the draws are excluded |
| B-9 | 30.11: draw coordinates above 1 (a coordinate 1 makes the witness copy the other), and define D or drop `cyclic(ABCD)` from the DSL claim. | 111/400 have a coordinate 1 | no: the draws are degenerate |

## 9. Conventions

- 30.1 states f on ℤ: every number of 30.1 is a natural number and every
  answer an integer (400/400); the question names no domain. As 28.1.
- 30.4 keeps the 8 draws where B = A (AB² = 0): the question states the
  points, and the statement holds.
- 30.6's statement is about every d-regular graph, not one graph: the question
  gives V and d and no graph.

## 10. Open questions for the maintainer

- 30.6: the answer C(V, 2) depends on V alone (6 values over 13 instances);
  the degree d enters the proof, not the value. It is `record`: the record
  teaches the handshake lemma on a graph and its complement. If a value that
  ignores half the data is to be `beside`, 30.6 goes.
- 30.11 is `record` with `triangle_area2`, as W-DUP's 28.13. W-P19 made 19.17
  `beside` because the DSL word `area2` is not defined in the question. The two
  readings of the same question form disagree across bands.
- 30.5 is `beside` with 3 fixed instances (D-83). If 3 instances are to be a
  `record`, the beside record's op and lane block serve as they are.
- The DSL traces of band 30 state each leaf value in `prove_leaf:` with no step
  that computes it (§3); that is a DSL repair item, not a tool-record one.
- 120/4800 band-30 questions say `Treat it as a equality case` (`a` before a
  vowel); a frame defect for the repair queue.

## 11. Not verified

- Lint: `lint_records.py --jobs 2` with Lean on this file gives SUMMARY PASS
  (v2 rules), 0 violations, 6 of 6 admissible records and 6 of 6 beside
  exemplars (`ignored/spec03/w-p30/logs/` `after-30e-lint.log`).
- Admission (seeds 1-400, `--tools python,lean`): 4800 draws, 2072 admitted
  (30.1 250, 30.2 400, 30.3 400, 30.4 333, 30.6 400, 30.11 289), 217
  `template_excluded`, 111 `degenerate_instance`, 2400 `status_beside`, 0
  collisions, 0 non-empty Lean responses. Per admitted lane (labels and
  thousands commas stripped): 30.1 223 answers over 249 instances, modal 1.2%;
  30.2 133 over 145, modal 7.7%; 30.3 62 over 62, modal 5.2%; 30.4 199 over
  211, modal 14.4%; 30.6 6 over 13, modal 27%; 30.11 31 over 64, modal 8.0%.
  The only value leak is 30.2's 31 draws with a = b = 1: the answer 2 equals
  the identity's written 2s, and 1² + 1² = 2 is computed, not copied.
- Lean: `leanprover/lean4:v4.31.0` with Mathlib on the 3070 through the
  admission runner; every distinct admitted body was kernel-checked with its
  `u`. Seeds past 400 were not drawn.
- The first admission rejected 7 draws of 30.4 (`lean_rejected`) where B = C:
  `rw [EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, …]` rewrote both equal
  terms at once and the second rewrite found nothing. The proof is now one
  `simp only`; the rerun admits all 333.
- 30.6's `u` decides a circulant witness by the kernel for d = 1, 3 (about
  20 s at V = 100, measured once on the 3070); `u` is outside the L52 record
  budget. V > 100 with d ≠ 2 is refused by the op; no draw of seeds 1-400 has
  one.
- The beside ops (`crt_system`, `origin_distance_sq`,
  `square_value_count_refutation`, `line_inversion_radius`) are kernel-checked
  on the 6 beside records only. The beside records' questions are designs; no
  sibling generator exists.
