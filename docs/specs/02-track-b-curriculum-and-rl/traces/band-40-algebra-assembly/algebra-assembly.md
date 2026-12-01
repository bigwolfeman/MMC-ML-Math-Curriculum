# Trace family: abstract_algebra_assembly (band 40: element orders, kernels and images, quotient groups and rings, a CRT system, kernels of ring maps)

Status: new family (Spec 03 stage building, W-AA39, 2026-10-17), STYLE.md v3.0 op lanes. Lint result in §7.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-AA39. Measured at `3f1db34` plus this change, seeds 1-400, difficulty 1.0, SmolLM2-135M tokenizer for trained tokens. Lean `v4.31.0` with Mathlib on the 3070 through `scripts/trace_design/lean_check.sh` and the admission runner.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The W-AA39
lanes are Lean; the verdict lanes W-GFIX39 added on 2026-11-06 are Python
(40.1, 40.4, 40.8, ops in `tool_records/ops/rings.py`) and Lean (40.11). The
Lean ops are in `tool_records/ops/lean_rings.py` (W-AA39), the
same module as band 39 ([band-39-rings/rings.md](../band-39-rings/rings.md)):
40.9 uses the quotient-ring op of 39.9 and 40.3 the kernel-and-image op of
39.15. Each op computes its value from the question's numbers and refuses a
guess that is not that value (`value_disagrees`), and refuses references
that are not an instance of the object it states (`op_arg_type`). No lane
is raw.

**Result.** `abstract_algebra/assembly.py` registers 12 substages, one
generator each, two lanes per generator (the standard lane and its `_edge`
lane): 24 lanes. 20 lanes are `record` lanes (14 Lean, 6 Python), 0 `beside`, 4 `none`. The `none` lanes copy the question or answer a constant (40.6, 40.7). Since the generator fix of 2026-11-06 (maintainer ruling 4, W-GFIX39) 40.1, 40.4, 40.8 and 40.11 answer the verdict alone and their eight lanes are records (§4.7-§4.10); before it they appended fields the question does not ask for (40.1, 40.4, 40.8) or answered a verdict the question stated with a witness by an unstated rule (40.11).

## 1. Substages covered

The builders of 40.1-40.6, 40.8 and 40.9 are imported from
`abstract_algebra/groups.py` and `abstract_algebra/rings.py` (the module
docstring: "the content genuinely duplicates 38/39"). The edge lane of each
substage is the same builder with two more question frames
(`assembly._spin`), so the two lanes share their other templates and form
one template group (L53; census.md). Each substage has one lane block for
both lanes.

| id | builder | question | tool | what the record states |
|---|---|---|---|---|
| 40.1 | `groups._b_subgroup` (verdict only) | is H a subgroup of Z_n | Python | the bool of the subgroup test, `read:` maps the labels |
| 40.2 | `groups._b_order_enum` | the order of an element of Z_n | Lean | `addOrderOf (e : ZMod n) = ?` |
| 40.3 | `groups._b_kernel_image` | ker f and im f of x ↦ x mod d | Lean | as 39.15 |
| 40.4 | `groups._b_hom` (verdict only) | is f a homomorphism | Python | the bool of the homomorphism test, `read:` maps the labels |
| 40.5 | `groups._b_quotient_order` | the order of Z_n ⧸ H | Lean | `Nat.card (ZMod n ⧸ H) = ?` for the subgroup H with the listed carrier |
| 40.6 | `groups._b_orbit_stab` | orbit and stabilizer of the regular action | none | the answer copies n, and stab = 1 on every draw |
| 40.7 | `_b_class_equation` | the class equation | none | a constant answer or a copy of n |
| 40.8 | `rings._b_ideal` | is S an ideal of Z_n | Python | as 39.8 |
| 40.9 | `rings._b_quotient_ring` | the order of Z_n ⧸ I | Lean | as 39.9 |
| 40.10 | `_b_crt` | the solution of two congruences in 0 ≤ x < M | Lean | T-CRT, `(∀ x : ℕ, x % m₁ = r₁ ∧ x % m₂ = r₂ ↔ x % M = ?) ∧ ? < M` with M the stated range |
| 40.11 | `_b_field_refutation` | refute or certify that Z_n is a field | Lean | `IsField (ZMod n)` or its negation (verdict), as 39.6 |
| 40.12 | `_b_mixed_assembly` | ker f of x ↦ x mod d on Z_n | Lean | `(Finset.range n).filter (fun x : ℕ => x % d = 0) = ?` |

```coverage
module: abstract_algebra/assembly.py
stage | lane | tool | status | note
40.1 | abstract_algebra_assembly_40_1 | python | record | verdict only since 2026-11-06 (W-GFIX39): 325/325 admitted by the predicates, 2 answers, 55 distinct instances, modal `subgroup` 173/325 = 53%
40.1 | abstract_algebra_assembly_40_1_edge | python | record | verdict only since 2026-11-06 (W-GFIX39): 75/75 admitted by the predicates, 2 answers, 35 distinct instances, modal `subgroup` 40/75 = 53%
40.2 | abstract_algebra_assembly_40_2 | lean | record | 325/325 admitted by the predicates, 11 distinct answers, 50 distinct instances (the question's number tuples), modal `2` 85/325 = 26%
40.2 | abstract_algebra_assembly_40_2_edge | lean | record | 75/75 admitted by the predicates, 9 distinct answers, 27 distinct instances (the question's number tuples), modal `3` 19/75 = 25%
40.3 | abstract_algebra_assembly_40_3 | lean | record | 325/325 admitted by the predicates, 6 distinct answers, 6 distinct instances (the question's number tuples), modal `kernel={0,4};image={0,1,2,3}` 59/325 = 18%; 6 instances (§5); the image is all of Z_d on every draw by construction (d ∣ n)
40.3 | abstract_algebra_assembly_40_3_edge | lean | record | 75/75 admitted by the predicates, 6 distinct answers, 6 distinct instances (the question's number tuples), modal `kernel={0,3,6};image={0,1,2}` 20/75 = 27%; 6 instances (§5); the image is all of Z_d on every draw by construction (d ∣ n)
40.4 | abstract_algebra_assembly_40_4 | python | record | verdict only since 2026-11-06 (W-GFIX39): 325/325 admitted by the predicates, 2 answers, 114 distinct instances, modal `homomorphism` 163/325 = 50%
40.4 | abstract_algebra_assembly_40_4_edge | python | record | verdict only since 2026-11-06 (W-GFIX39): 75/75 admitted by the predicates, 2 answers, 35 distinct instances, modal `homomorphism` 41/75 = 55%
40.5 | abstract_algebra_assembly_40_5 | lean | record | degenerate: H is all of Z_n (n prime) and the order is 1, 102/325; 223/325 admitted by the predicates, 5 distinct answers, 11 distinct instances (the question's number tuples), modal `order=3` 82/223 = 37%; as 39.9: the answer is the least nonzero element of H
40.5 | abstract_algebra_assembly_40_5_edge | lean | record | degenerate: H is all of Z_n (n prime) and the order is 1, 24/75; 51/75 admitted by the predicates, 5 distinct answers, 11 distinct instances (the question's number tuples), modal `order=3` 15/51 = 29%; as 39.9: the answer is the least nonzero element of H
40.6 | abstract_algebra_assembly_40_6 | lean | none | the answer is `orbit=n;stab=1` for the stated Z_n on 325/325 draws: the orbit copies n and the stabilizer is constant (§6 B-3)
40.6 | abstract_algebra_assembly_40_6_edge | lean | none | the answer is `orbit=n;stab=1` for the stated Z_n on 75/75 draws: the orbit copies n and the stabilizer is constant (§6 B-3)
40.7 | abstract_algebra_assembly_40_7 | lean | none | the answer is the constant `6=1+3+2` (S_3) on 129/325 draws and `n=n·1`, a copy of the stated order of Z_n, on 196/325 (§6 B-3)
40.7 | abstract_algebra_assembly_40_7_edge | lean | none | the answer is the constant `6=1+3+2` (S_3) on 23/75 draws and `n=n·1`, a copy of the stated order of Z_n, on 52/75 (§6 B-3)
40.8 | abstract_algebra_assembly_40_8 | python | record | verdict only since 2026-11-06 (W-GFIX39): 325/325 admitted by the predicates, 2 answers, 55 distinct instances, modal `ideal` 173/325 = 53%; the same builder and the same draws as 39.8
40.8 | abstract_algebra_assembly_40_8_edge | python | record | verdict only since 2026-11-06 (W-GFIX39): 75/75 admitted by the predicates, 2 answers, 35 distinct instances, modal `ideal` 40/75 = 53%; the same builder as 39.8
40.9 | abstract_algebra_assembly_40_9 | lean | record | degenerate: I is all of Z_n (n prime) and the order is 1, 102/325; 223/325 admitted by the predicates, 5 distinct answers, 11 distinct instances (the question's number tuples), modal `order=3` 82/223 = 37%; the same builder as 39.9 (`rings._b_quotient_ring`)
40.9 | abstract_algebra_assembly_40_9_edge | lean | record | degenerate: I is all of Z_n (n prime) and the order is 1, 24/75; 51/75 admitted by the predicates, 5 distinct answers, 11 distinct instances (the question's number tuples), modal `order=3` 15/51 = 29%; the same builder as 39.9 (`rings._b_quotient_ring`)
40.10 | abstract_algebra_assembly_40_10 | lean | record | degenerate: r₁ = r₂, so the solution is the stated residue, 52/325; 273/325 admitted by the predicates, 30 distinct answers, 140 distinct instances (the question's number tuples), modal `10` 22/273 = 8%; M is stated (0≤x<M) and written in the statement; the one hole is R
40.10 | abstract_algebra_assembly_40_10_edge | lean | record | degenerate: r₁ = r₂, so the solution is the stated residue, 8/75; 67/75 admitted by the predicates, 24 distinct answers, 57 distinct instances (the question's number tuples), modal `7` 7/67 = 10%; M is stated (0≤x<M) and written in the statement; the one hole is R
40.11 | abstract_algebra_assembly_40_11 | lean | record | refute-or-certify verdict since 2026-11-06 (W-GFIX39): 325/325 admitted by the predicates, 2 answers, 23 distinct instances (the question's n), modal `field` 176/325 = 54%
40.11 | abstract_algebra_assembly_40_11_edge | lean | record | refute-or-certify verdict since 2026-11-06 (W-GFIX39): 75/75 admitted by the predicates, 2 answers, 21 distinct instances, modal `field` 40/75 = 53%
40.12 | abstract_algebra_assembly_40_12 | lean | record | degenerate: f(x)=x mod 1 (n prime): the kernel is all of Z_n, 102/325; 223/325 admitted by the predicates, 11 distinct answers, 11 distinct instances (the question's number tuples), modal `kernel={0,3,6}` 49/223 = 22%; the instance is (n, d), 11 after the predicate
40.12 | abstract_algebra_assembly_40_12_edge | lean | record | degenerate: f(x)=x mod 1 (n prime): the kernel is all of Z_n, 24/75; 51/75 admitted by the predicates, 11 distinct answers, 11 distinct instances (the question's number tuples), modal `kernel={0,3,6}` 9/51 = 18%; the instance is (n, d), 11 after the predicate
```

Counts: 24 rows; 20 `record`, 0 `beside`, 4 `none`.

## 2. Tool

Band 40 is in bands 31-84: Lean when the lane passes the probe of STYLE
§6.1, else Python. Every record lane passes it:

- 40.2: the order of an element of the additive group Z_n is Mathlib's
  `addOrderOf`, proved by its definition, `addOrderOf_eq_iff`: the multiple
  `k • e` is 0 and no smaller positive multiple is, each part decided by the
  kernel. `decide +kernel` on `addOrderOf (4 : ZMod 6) = 3` alone gets stuck,
  and `ZMod.addOrderOf_coe` does not rewrite a numeral (probe
  `ignored/spec03/w-aa39/lean/p1.lean`); `addOrderOf_eq_iff` works for every
  draw (p2.lean, the admission run).
- 40.5, 40.9: `Nat.card` of Mathlib's quotient by the subgroup or the ideal
  whose carrier is the listed set, by Lagrange
  (`AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup`,
  `Submodule.card_eq_card_quotient_mul_card`), as 39.9.
- 40.3, 40.12: the map the question writes, x ↦ x mod d, on the
  representatives 0 … n − 1 (as 39.15).
- 40.10: a congruence system with a solution has one statement form,
  T-CRT (STYLE §5.6): `(∀ x : ℕ, x % m₁ = r₁ ∧ x % m₂ = r₂ ↔ x % M = R) ∧
  R < M`. The question states the range 0 ≤ x < M, so M is written from the
  question and R, the answer, is the one hole; `R < M` with the
  characterization says R is the unique solution in the range. The
  existing op `crt_system` reads a guess `R mod M` with two holes, and
  `crt_least` states `IsLeast` with no range, so the op `crt_in_range` is
  new; it writes the `crt_system` form.

**None lanes.** §1 and the coverage rows give each reason with its
measurement; §6 lists the question defects behind them.

## 3. Instance and IR

No generator of band 40 carries a structured instance that the ops read;
every number of a record comes from the question. The questions write no
`$…$` span: `Z_6`, `element=4`, `H={0,4,8}`, `f:Z_6→Z_3, f(x)=x mod 3` and
`x≡1 (mod 2)` are question numbers (`nN`) and question structures (`dN`).

Measured on census.json (seeds 1-400, every generator):

- 40.5 and 40.9 draw the same (n, H) and (n, I) as 39.9 at every seed
  (325/325 standard-lane seeds equal; §6 B-4 of band 39): 13 instances, 11
  after the `degenerate:` predicate drops H = Z_n and I = Z_n (n prime).
- 40.3 draws 6 (n, d) pairs: (6, 3), (8, 4), (12, 3), (12, 4), (10, 5),
  (9, 3) (`groups._b_kernel_image`), so 6 instances and 6 answers (§6 B-5).
  The image is all of Z_d on every draw (x ↦ x mod d is onto for d ∣ n), so
  half of each answer follows from d alone.
- 40.12: n in 6-12 and d a divisor of n below n; for n prime the divisor is
  1 and the kernel of x ↦ x mod 1 is all of Z_n (126/400 draws), which the
  lane drops. 11 instances remain.
- 40.10: 12 modulus pairs, residues uniform; 60/400 draws have r₁ = r₂, so
  the solution is that residue (dropped).
- 40.2: `groups._draw_order_pair` draws the order first (a proper divisor of
  n, or n prime at 15%), so the answer is rarely n.

## 4. Tool records

Every sampler record is the first admitted seed of its lane, rendered by
`make_record.py` from the lane block (`ignored/spec03/w-aa39/tools/assemble.py`).

### 4.1 40.2

```lane
stage: 40.2
lane: abstract_algebra_assembly_40_2 abstract_algebra_assembly_40_2_edge
tool: lean
kind: value
type: int
hole-type: ℕ
op: zmod_add_order(n1, n2)
```

```record
stage: 40.2
lane: abstract_algebra_assembly_40_2
seed: 2
source: sampler
tool: lean
kind: value
tokens: 89
---
Compute exactly. Compute the order of the stated element. Values: Z_6, element=2.
<|tool|>lean
import Mathlib
theorem t : addOrderOf (2 : ZMod 6) = 3 := by
  exact (addOrderOf_eq_iff (by norm_num)).2 ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 40.2
lane: abstract_algebra_assembly_40_2_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 93
---
Finite-model task. Compute the order of the stated element. Inputs: Z_6, element=4.
<|tool|>lean
import Mathlib
theorem t : addOrderOf (4 : ZMod 6) = 3 := by
  exact (addOrderOf_eq_iff (by norm_num)).2 ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

### 4.2 40.3

```lane
stage: 40.3
lane: abstract_algebra_assembly_40_3 abstract_algebra_assembly_40_3_edge
tool: lean
kind: value
type: record
read: kernel={$0};image={$1} => ({$0}, {$1})
hole-type: Finset ℕ ; Finset ℕ
op: mod_map_kernel_image(n1, n2, n3)
```

```record
stage: 40.3
lane: abstract_algebra_assembly_40_3
seed: 2
source: sampler
tool: lean
kind: value
tokens: 148
---
Kernel and Image. Enumerate ker(f) and im(f) for the stated map. Given f:Z_6→Z_3, f(x)=x mod 3.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 6).filter (fun x : ℕ => x % 3 = 0) = {0, 3} ∧ (Finset.range 6).image (fun x : ℕ => x % 3) = {0, 1, 2} := by
  decide +kernel
<|/tool|>
<|A|>kernel={0,3};image={0,1,2}<|/A|><|endoftext|>
```

```record
stage: 40.3
lane: abstract_algebra_assembly_40_3_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 147
---
Compute exactly. Enumerate ker(f) and im(f) for the stated map. Values: f:Z_6→Z_3, f(x)=x mod 3.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 6).filter (fun x : ℕ => x % 3 = 0) = {0, 3} ∧ (Finset.range 6).image (fun x : ℕ => x % 3) = {0, 1, 2} := by
  decide +kernel
<|/tool|>
<|A|>kernel={0,3};image={0,1,2}<|/A|><|endoftext|>
```

### 4.3 40.5

```lane
stage: 40.5
lane: abstract_algebra_assembly_40_5 abstract_algebra_assembly_40_5_edge
tool: lean
kind: value
type: int
read: order=$0 => $0
hole-type: ℕ
op: quotient_group_order(n1, d1)
degenerate: len(n) == n[0] + 1
```

```record
stage: 40.5
lane: abstract_algebra_assembly_40_5
seed: 2
source: sampler
tool: lean
kind: value
tokens: 247
---
Quotient Construction. Find the order of the quotient G/H. Given Z_12, H={0,2,4,6,8,10}.
<|tool|>lean
import Mathlib
theorem t (H : AddSubgroup (ZMod 12)) (h1 : (H : Set (ZMod 12)) = {0, 2, 4, 6, 8, 10}) : Nat.card (ZMod 12 ⧸ H) = 2 := by
  have h2 := AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup H
  rw [Nat.card_zmod, ← SetLike.coe_sort_coe, h1, Nat.card_eq_card_toFinset] at h2
  rw [show ({0, 2, 4, 6, 8, 10} : Set (ZMod 12)).toFinset.card = 6 by decide +kernel] at h2
  omega
<|/tool|>
<|A|>order=2<|/A|><|endoftext|>
```

```record
stage: 40.5
lane: abstract_algebra_assembly_40_5_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 246
---
Compute exactly. Find the order of the quotient G/H. Values: Z_12, H={0,2,4,6,8,10}.
<|tool|>lean
import Mathlib
theorem t (H : AddSubgroup (ZMod 12)) (h1 : (H : Set (ZMod 12)) = {0, 2, 4, 6, 8, 10}) : Nat.card (ZMod 12 ⧸ H) = 2 := by
  have h2 := AddSubgroup.card_eq_card_quotient_mul_card_addSubgroup H
  rw [Nat.card_zmod, ← SetLike.coe_sort_coe, h1, Nat.card_eq_card_toFinset] at h2
  rw [show ({0, 2, 4, 6, 8, 10} : Set (ZMod 12)).toFinset.card = 6 by decide +kernel] at h2
  omega
<|/tool|>
<|A|>order=2<|/A|><|endoftext|>
```

### 4.4 40.9

```lane
stage: 40.9
lane: abstract_algebra_assembly_40_9 abstract_algebra_assembly_40_9_edge
tool: lean
kind: value
type: int
read: order=$0 => $0
hole-type: ℕ
op: quotient_ring_order(n1, d1)
degenerate: len(n) == n[0] + 1
```

```record
stage: 40.9
lane: abstract_algebra_assembly_40_9
seed: 2
source: sampler
tool: lean
kind: value
tokens: 241
---
Quotient Ring. Find the order of the quotient ring R/I. Given Z_12, I={0,2,4,6,8,10}.
<|tool|>lean
import Mathlib
theorem t (I : Ideal (ZMod 12)) (h1 : (I : Set (ZMod 12)) = {0, 2, 4, 6, 8, 10}) : Nat.card (ZMod 12 ⧸ I) = 2 := by
  have h2 := Submodule.card_eq_card_quotient_mul_card I
  rw [Nat.card_zmod, ← SetLike.coe_sort_coe, h1, Nat.card_eq_card_toFinset] at h2
  rw [show ({0, 2, 4, 6, 8, 10} : Set (ZMod 12)).toFinset.card = 6 by decide +kernel] at h2
  omega
<|/tool|>
<|A|>order=2<|/A|><|endoftext|>
```

```record
stage: 40.9
lane: abstract_algebra_assembly_40_9_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 240
---
Compute exactly. Find the order of the quotient ring R/I. Values: Z_12, I={0,2,4,6,8,10}.
<|tool|>lean
import Mathlib
theorem t (I : Ideal (ZMod 12)) (h1 : (I : Set (ZMod 12)) = {0, 2, 4, 6, 8, 10}) : Nat.card (ZMod 12 ⧸ I) = 2 := by
  have h2 := Submodule.card_eq_card_quotient_mul_card I
  rw [Nat.card_zmod, ← SetLike.coe_sort_coe, h1, Nat.card_eq_card_toFinset] at h2
  rw [show ({0, 2, 4, 6, 8, 10} : Set (ZMod 12)).toFinset.card = 6 by decide +kernel] at h2
  omega
<|/tool|>
<|A|>order=2<|/A|><|endoftext|>
```

### 4.5 40.10

```lane
stage: 40.10
lane: abstract_algebra_assembly_40_10 abstract_algebra_assembly_40_10_edge
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 0
op: crt_in_range(n1, n2, n3, n4, n5, n6)
degenerate: n[0] == n[2]
```

```record
stage: 40.10
lane: abstract_algebra_assembly_40_10
seed: 3
source: sampler
tool: lean
kind: value
tokens: 126
---
Finite-model task. Solve the simultaneous congruence system for the unique residue in the stated range. Inputs: x≡0 (mod 3), x≡5 (mod 8), 0≤x<24.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 3 = 0 ∧ x % 8 = 5 ↔ x % 24 = 21) ∧ 21 < 24 := by
  constructor <;> omega
<|/tool|>
<|A|>21<|/A|><|endoftext|>
```

```record
stage: 40.10
lane: abstract_algebra_assembly_40_10_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 123
---
Finite-model task. Solve the simultaneous congruence system for the unique residue in the stated range. Inputs: x≡1 (mod 2), x≡0 (mod 5), 0≤x<10.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 2 = 1 ∧ x % 5 = 0 ↔ x % 10 = 5) ∧ 5 < 10 := by
  constructor <;> omega
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

### 4.6 40.12

```lane
stage: 40.12
lane: abstract_algebra_assembly_40_12 abstract_algebra_assembly_40_12_edge
tool: lean
kind: value
type: set
read: kernel={$0} => {$0}
hole-type: Finset ℕ
op: mod_map_kernel(n1, n2)
degenerate: n[1] == 1
```

```record
stage: 40.12
lane: abstract_algebra_assembly_40_12
seed: 2
source: sampler
tool: lean
kind: value
tokens: 132
---
Mixed Algebra Assembly. For the stated ring map f, assemble that its kernel is both a subgroup and an ideal, and give ker(f). Given Z_12, f(x)=x mod 2.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 12).filter (fun x : ℕ => x % 2 = 0) = {0, 2, 4, 6, 8, 10} := by
  decide +kernel
<|/tool|>
<|A|>kernel={0,2,4,6,8,10}<|/A|><|endoftext|>
```

```record
stage: 40.12
lane: abstract_algebra_assembly_40_12_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 131
---
Compute exactly. For the stated ring map f, assemble that its kernel is both a subgroup and an ideal, and give ker(f). Values: Z_12, f(x)=x mod 2.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 12).filter (fun x : ℕ => x % 2 = 0) = {0, 2, 4, 6, 8, 10} := by
  decide +kernel
<|/tool|>
<|A|>kernel={0,2,4,6,8,10}<|/A|><|endoftext|>
```


### 4.7 40.1 (verdict, W-GFIX39)

Since the generator fix of 2026-11-06 (maintainer ruling 4) the yes/no stages of
band 40 answer the verdict alone. 40.1 asks whether the listed H is a subgroup
of Z_n. `zmod_subgroup_test` (`ops/rings.py`) prints the bool by the subgroup
axioms (0 ∈ H, H + H ⊆ H, −H ⊆ H) or by the theorem that the subgroups of the
cyclic group Z_n are the multiples of a divisor of n
(`H == set(range(0, n, math.gcd(n, *H)))`); the `read:` lines map the labels.

```lane
stage: 40.1
lane: abstract_algebra_assembly_40_1 abstract_algebra_assembly_40_1_edge
tool: python
type: record
read: subgroup => True
read: not_subgroup => False
op: zmod_subgroup_test(n1, d1)
```

```record
stage: 40.1
lane: abstract_algebra_assembly_40_1
seed: 2
source: sampler
tool: python
kind: value
tokens: 94
---
Task (subgroup Criterion): Is H a subgroup of the ambient group? Data: Z_12, H={0,3}.
<|tool|>python
H = {0, 3}
print(0 in H and all((a + b) % 12 in H for a in H for b in H) and all(-a % 12 in H for a in H))
<|/tool|>
<|A|>not_subgroup<|/A|><|endoftext|>
```
```record
stage: 40.1
lane: abstract_algebra_assembly_40_1
seed: 4
source: sampler
tool: python
kind: value
tokens: 87
---
Execute the theorem. Is H a subgroup of the ambient group? Setup: Z_6, H={0,3}.
<|tool|>python
H = {0, 3}
print(0 in H and all((a + b) % 6 in H for a in H for b in H) and all(-a % 6 in H for a in H))
<|/tool|>
<|A|>subgroup<|/A|><|endoftext|>
```
```record
stage: 40.1
lane: abstract_algebra_assembly_40_1_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 110
---
Compute exactly. Is H a subgroup of the ambient group? Values: Z_12, H={0,2,4,6,8,10}.
<|tool|>python
H = {0, 2, 4, 6, 8, 10}
print(0 in H and all((a + b) % 12 in H for a in H for b in H) and all(-a % 12 in H for a in H))
<|/tool|>
<|A|>subgroup<|/A|><|endoftext|>
```

### 4.8 40.4 (verdict, W-GFIX39)

The group-side homomorphism test: f(a + b) = f(a) + f(b) over every pair, by
nested generators or `itertools.product`, or the theorem that an additive map
from Z_n is x ↦ x·f(1) with n·f(1) ≡ 0 (mod d) (`zmod_group_hom_test`).

```lane
stage: 40.4
lane: abstract_algebra_assembly_40_4 abstract_algebra_assembly_40_4_edge
tool: python
type: record
read: homomorphism => True
read: not_homomorphism => False
op: zmod_group_hom_test(n1, n2, d1)
```

```record
stage: 40.4
lane: abstract_algebra_assembly_40_4
seed: 2
source: sampler
tool: python
kind: value
tokens: 121
---
Compute exactly. Is the stated map f a homomorphism? Values: f:Z_6→Z_3, f=[0,2,1,0,1,2].
<|tool|>python
import itertools
f = [0, 2, 1, 0, 1, 2]
print(all(f[(a + b) % 6] == (f[a] + f[b]) % 3 for a, b in itertools.product(range(6), repeat=2)))
<|/tool|>
<|A|>not_homomorphism<|/A|><|endoftext|>
```
```record
stage: 40.4
lane: abstract_algebra_assembly_40_4
seed: 4
source: sampler
tool: python
kind: value
tokens: 115
---
Finite-model task. Is the stated map f a homomorphism? Inputs: f:Z_6→Z_3, f=[0,1,2,0,1,2].
<|tool|>python
f = [0, 1, 2, 0, 1, 2]
print(all(f[x] == x * f[1] % 3 for x in range(6)) and 6 * f[1] % 3 == 0)
<|/tool|>
<|A|>homomorphism<|/A|><|endoftext|>
```
```record
stage: 40.4
lane: abstract_algebra_assembly_40_4_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 115
---
Is the stated map f a homomorphism? Use the stated data: f:Z_6→Z_3, f=[0,1,2,2,1,0].
<|tool|>python
f = [0, 1, 2, 2, 1, 0]
print(all(f[(a + b) % 6] == (f[a] + f[b]) % 3 for a in range(6) for b in range(6)))
<|/tool|>
<|A|>not_homomorphism<|/A|><|endoftext|>
```

### 4.9 40.8 (verdict, W-GFIX39)

The builder of 39.8 (`rings._b_ideal`); the op of 39.8 (`zmod_ideal_test`).

```lane
stage: 40.8
lane: abstract_algebra_assembly_40_8 abstract_algebra_assembly_40_8_edge
tool: python
type: record
read: ideal => True
read: not_ideal => False
op: zmod_ideal_test(n1, d1)
```

```record
stage: 40.8
lane: abstract_algebra_assembly_40_8
seed: 2
source: sampler
tool: python
kind: value
tokens: 78
---
Task (ideal Criterion): Is S an ideal of the stated ring? Data: Z_12, S={0,3}.
<|tool|>python
import math
S = {0, 3}
print(S == set(range(0, 12, math.gcd(12, *S))))
<|/tool|>
<|A|>not_ideal<|/A|><|endoftext|>
```
```record
stage: 40.8
lane: abstract_algebra_assembly_40_8
seed: 4
source: sampler
tool: python
kind: value
tokens: 95
---
Execute the theorem. Is S an ideal of the stated ring? Setup: Z_6, S={0,3}.
<|tool|>python
S = {0, 3}
print(0 in S and all((a + b) % 6 in S for a in S for b in S) and all(r * a % 6 in S for r in range(6) for a in S))
<|/tool|>
<|A|>ideal<|/A|><|endoftext|>
```
```record
stage: 40.8
lane: abstract_algebra_assembly_40_8_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 95
---
Compute exactly. Is S an ideal of the stated ring? Values: Z_12, S={0,2,4,6,8,10}.
<|tool|>python
import math
S = {0, 2, 4, 6, 8, 10}
print(S == set(range(0, 12, math.gcd(12, *S))))
<|/tool|>
<|A|>ideal<|/A|><|endoftext|>
```

### 4.10 40.11 (verdict, W-GFIX39)

The generator fix of 2026-11-06 rewrote 40.11: the question asks to refute or
certify the claim that Z_n is a field, Z_n is a field on half the draws, and
the answer is the verdict (the old question stated it, "Show that the stated
ring is not a field", and the old answer added a witness by an unstated rule).
The op is 39.6's, `zmod_field_verdict`.

```lane
stage: 40.11
lane: abstract_algebra_assembly_40_11 abstract_algebra_assembly_40_11_edge
tool: lean
kind: verdict
type: field => label
type: not_field => label
op: zmod_field_verdict(n1)
```

```record
stage: 40.11
lane: abstract_algebra_assembly_40_11
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 102
---
Execute the theorem. Refute or certify the claim that the stated ring is a field. Setup: Z_13, claim=field.
<|tool|>lean
import Mathlib
theorem t : IsField (ZMod 13) := by
  have h1 : Fact (Nat.Prime 13) := ⟨by norm_num⟩
  exact Field.toIsField (ZMod 13)
<|/tool|>
<|A|>field<|/A|><|endoftext|>
```
```record
stage: 40.11
lane: abstract_algebra_assembly_40_11
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 120
---
Finite-model task. Refute or certify the claim that the stated ring is a field. Inputs: Z_21, claim=field.
<|tool|>lean
import Mathlib
theorem t : ¬ IsField (ZMod 21) := by
  intro h1
  obtain ⟨b, h2⟩ := h1.mul_inv_cancel (show (3 : ZMod 21) ≠ 0 by decide +kernel)
  revert b
  decide +kernel
<|/tool|>
<|A|>not_field<|/A|><|endoftext|>
```
```record
stage: 40.11
lane: abstract_algebra_assembly_40_11_edge
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 104
---
Finite-model task. Refute or certify the claim that the stated ring is a field. Inputs: Z_19, claim=field.
<|tool|>lean
import Mathlib
theorem t : IsField (ZMod 19) := by
  have h1 : Fact (Nat.Prime 19) := ⟨by norm_num⟩
  exact Field.toIsField (ZMod 19)
<|/tool|>
<|A|>field<|/A|><|endoftext|>
```


## 5. Learnability

Per admitted lane over the census draws (seeds 1-400) that no lane predicate
drops (`ignored/spec03/w-aa39/tools/build_family.py`): kept/all, distinct
answers, distinct instances, modal answer share, and two leak counts.

| stage | lane | kept | answers | instances | modal share | value leak (harness) | every answer number in the question |
|---|---|---|---|---|---|---|---|
| 40.2 | abstract_algebra_assembly_40_2 | 325/325 | 11 | 50 | 26% | 89/325 | 104/325 |
| 40.2 | abstract_algebra_assembly_40_2_edge | 75/75 | 9 | 27 | 25% | 13/75 | 17/75 |
| 40.3 | abstract_algebra_assembly_40_3 | 325/325 | 6 | 6 | 18% | 0/325 | 0/325 |
| 40.3 | abstract_algebra_assembly_40_3_edge | 75/75 | 6 | 6 | 27% | 0/75 | 0/75 |
| 40.5 | abstract_algebra_assembly_40_5 | 223/325 | 5 | 11 | 37% | 0/223 | 223/223 |
| 40.5 | abstract_algebra_assembly_40_5_edge | 51/75 | 5 | 11 | 29% | 0/51 | 51/51 |
| 40.9 | abstract_algebra_assembly_40_9 | 223/325 | 5 | 11 | 37% | 0/223 | 223/223 |
| 40.9 | abstract_algebra_assembly_40_9_edge | 51/75 | 5 | 11 | 29% | 0/51 | 51/51 |
| 40.10 | abstract_algebra_assembly_40_10 | 273/325 | 30 | 140 | 8% | 89/273 | 89/273 |
| 40.10 | abstract_algebra_assembly_40_10_edge | 67/75 | 24 | 57 | 10% | 19/67 | 19/67 |
| 40.12 | abstract_algebra_assembly_40_12 | 223/325 | 11 | 11 | 22% | 0/223 | 0/223 |
| 40.12 | abstract_algebra_assembly_40_12_edge | 51/75 | 11 | 11 | 18% | 0/51 | 0/51 |

The verdict lanes of the generator fix of 2026-11-06 (W-GFIX39; census of
seeds 1-400 at `ignored/spec03/w-gfix39/census.json`). Every draw is
admitted. The leak column counts draws whose answer label is a word of the
question; as in band 39 §5 that is the positive label of a yes/no question
(claim-echo), right exactly on the positive draws.

| stage | lane | kept | answers | instances | modal share | label is a word of the question | every answer number in the question |
|---|---|---|---|---|---|---|---|
| 40.1 | abstract_algebra_assembly_40_1 | 325/325 | 2 | 55 | 53% | 173/325 | 0/325 |
| 40.1 | abstract_algebra_assembly_40_1_edge | 75/75 | 2 | 35 | 53% | 40/75 | 0/75 |
| 40.4 | abstract_algebra_assembly_40_4 | 325/325 | 2 | 114 | 50% | 163/325 | 0/325 |
| 40.4 | abstract_algebra_assembly_40_4_edge | 75/75 | 2 | 35 | 55% | 41/75 | 0/75 |
| 40.8 | abstract_algebra_assembly_40_8 | 325/325 | 2 | 55 | 53% | 173/325 | 0/325 |
| 40.8 | abstract_algebra_assembly_40_8_edge | 75/75 | 2 | 35 | 53% | 40/75 | 0/75 |
| 40.11 | abstract_algebra_assembly_40_11 | 325/325 | 2 | 23 | 54% | 176/325 | 0/325 |
| 40.11 | abstract_algebra_assembly_40_11_edge | 75/75 | 2 | 21 | 53% | 40/75 | 0/75 |

Reading of the leak columns. The harness column (`compare_admission.py`) counts
admitted rows whose whole guess is a token of the question. The last column
counts rows where every number of the answer is also a number of the
question, which is much looser:

- 40.2: the order equals the stated n on 102/400 rows, the rows where
  gcd(e, n) = 1 (56 of them have n prime). That an element prime to n
  generates Z_n is the fact the stage teaches, so the rows are kept, but a
  model that copies n is right on 26% of the rows. The order equals the
  stated element on 19/400 rows (for example 2 in Z_4).
- 40.10: the answer equals the stated r₂ on 81/340 rows, the rows where
  r₂ mod m₁ = r₁; the record still states the full system, and the model has
  to reduce r₂ mod m₁ to know it. It equals a stated modulus on 55/340 rows
  (x ≡ 0 (mod m) with x = m). Both are kept and named here; the lane drops
  only r₁ = r₂, where the answer needs no computation.
- 40.5, 40.9: as 39.9, the answer is the least nonzero element of the listed
  subgroup or ideal (a theorem; kept).

## 6. Question defects (for the repair queue; generators are not edited, R1)

Counts over seeds 1-400 (census.json, `ignored/spec03/w-aa39/tools/measure.py`).

| id | stages | defect | count | example | blocks a record |
|---|---|---|---|---|---|
| B-1 | 40.1, 40.4, 40.8 | FIXED 2026-11-06 (maintainer ruling 4, W-GFIX39: the answer is the verdict alone; the lanes are records, §4.7-§4.9). Was: the answer appends fields the question does not ask for (`\|H\|=…,n=…`, `\|dom\|=…,\|cod\|=…`, `\|S\|=…,n=…`), copies of the question (as band 39 B-1) | 400/400 per stage | 40.1 s2 `Task (subgroup Criterion): Is H a subgroup of the ambient group? Data: Z_12, H={0,3}.` → `not_subgroup;\|H\|=2,n=12` | yes |
| B-2 | 40.11 | FIXED 2026-11-06 (maintainer ruling 4, W-GFIX39: the question asks to refute or certify, Z_n is prime on half the draws, the answer is the verdict and the witness stays in the trace; the lane is a record, §4.10). Was: the question states the verdict ("Show that the stated ring is not a field") and the answer adds the least non-unit k ≥ 2, a rule the question does not state; 382/400 draws have a second witness | 400/400 | s2 `Field Refutation. Show that the stated ring is not a field. Given Z_49, claim=field.` → `not_field:witness=7` | yes |
| B-3 | 40.6, 40.7 | 40.6 answers `orbit=n;stab=1` for the stated Z_n (400/400): the orbit copies n, the stabilizer is constant. 40.7 answers the constant `6=1+3+2` (152/400) or `n=n·1`, a copy of the stated `\|Z_n\|=n` (248/400) | as stated | 40.7 s2 `Class Equation. Write the class equation of the stated abelian group. Given Z_3, \|Z_3\|=3.` → `3=3·1` | yes |
| B-4 | 40.5, 40.9, 40.8, 40.3 | duplicates of band 39/38 stages: 40.5 and 40.9 draw 39.9's instances at every seed, 40.8 draws 39.8's, and 40.3 is 38.14's builder (115/325 seeds equal to 39.15) | 325/325 (40.5, 40.9, 40.8) | 40.9 s2 `Find the order of the quotient ring R/I. Given Z_12, I={0,2,4,6,8,10}.` → `order=2` | no (records admitted; the data repeats) |
| B-5 | 40.3 | 6 instances in 400 draws | 6 | `f:Z_9→Z_3, f(x)=x mod 3` | no (admitted, listed) |
| B-6 | 40.12, 40.5, 40.9 | about a third of the draws are degenerate (kernel of x mod 1, H = Z_n, I = Z_n) | 126/400 each | 40.12 `Z_7, f(x)=x mod 1` → the kernel is all of Z_7 | no (dropped by `degenerate:`) |
| B-7 | 40.12 | the question asks to "assemble that its kernel is both a subgroup and an ideal", which the answer (`kernel={…}`) does not hold | 400/400 | s1 `For the stated ring map f, assemble that its kernel is both a subgroup and an ideal, and give ker(f). Values: Z_12, f(x)=x mod 2.` → `kernel={0,2,4,6,8,10}` | no (the record states ker f, the value the question asks for) |
| B-8 | all of band 40 | the frame `Task (<title>):` lowercases only the first letter (`Task (cRT Solve):`, `Task (subgroup Criterion):`) | counted with band 39 B-8 | 40.10 s2 `Task (cRT Solve): Solve the simultaneous congruence system …` | no |

## 7. Lint

`./.venv/bin/python scripts/trace_design/lint_records.py --rules v2` on this file (Lean kernel checks on the 3070):

Run on 2026-10-17 over both W-AA39 files together (`--jobs 2`, Lean on the 3070), exit 0:

```text
SUMMARY PASS (v2 rules): admissible records 32 (32 pass, 0 fail; python 8/8, lean 24/24), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

Per file: `band-40-algebra-assembly/algebra-assembly.md: python 0/0 pass, lean 12/12 pass, beside exemplars 0/0 pass, controls 0/0 pass`.

`lint_records.py --self-test`: `SELF-TEST PASS (v2 rules): 79 fixture blocks + host-down`.

Admission (`admission admit --bands 39-40 --seeds 1-400 --tools python,lean`): 5358 of 6400 draws admitted, 1042 `degenerate_instance` rejects, 0 collisions, exemplars 32 match and 0 mismatch, 0 Lean rows with a non-empty response.

W-GFIX39 run on 2026-11-07 over the four files the generator fix touched (bands 39, 40, 50-52, 67-70; `--jobs 2`, Lean on the 3070), after the verdict lanes were added:

```text
SUMMARY PASS (v2 rules): admissible records 130 (130 pass, 0 fail; python 28/28, lean 102/102), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0
```

Per file: `band-39-rings/rings.md: python 17/17 pass, lean 18/18 pass`; `band-40-algebra-assembly/algebra-assembly.md: python 9/9 pass, lean 15/15 pass`. `--self-test`: `SELF-TEST PASS (v2 rules): 79 fixture blocks + host-down`.

Admission after the fix (`admission admit --bands 38-40 --seeds 1-400 --tools python,lean`): 9358 of 10400 draws admitted, 1042 `degenerate_instance` rejects, 0 collisions, exemplars 67 match and 0 mismatch, 0 Lean rows with a non-empty response; against the run before the fix, every row of the stages that had a record is the same outside `compiler_version`, and the nine verdict stages add 400 rows each.

## 8. Not verified

- The Lean statements were kernel-checked on the 3070 for the draws of seeds 1-400 that admission emits; larger moduli than the generator draws are not checked for kernel time.
- The maintainer ruled on B-1 and B-2 on 2026-11-06 (ruling 4: "fix those generators"); the generator fix and the verdict lanes are W-GFIX39's. The Python verdict lanes print a bool that `read:` maps to the label (DESIGN-GUIDE N-29 rules this for 35.3 and 35.11 only).
- 40.11 is now close to 39.6 (one n, the verdict field or not_field); the composite pool differs (`rings._draw_composite_n`), so the seeds draw different n.
- No training run used these records.
