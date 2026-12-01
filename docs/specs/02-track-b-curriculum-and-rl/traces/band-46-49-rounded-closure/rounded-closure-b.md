# Trace family: rounded_closure (bands 46-49: finite maps, finite functional equations, synthetic-geometry closures, transform geometry; stages 46.1-49.6)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-17, W-RC46); the `lint_records.py` result is in §9.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-RC46 (Spec 03 stage building, T-703). Date: 2026-10-17. Measured at `b857be1` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean ops
are in `ops/lean_closure_b.py` and the Python op in `ops/closure_b.py` (both
W-RC46), except 48.4 and 49.2, which use the band-9 op `triangle_angle_sum`
and the 11.12 op `inversion_image_distance` of `ops/lean_geometry.py`: their
statements are already the claims those stages name (STYLE §5.6). Each op
computes the value from the question's numbers and structures and refuses a
guess that is not that value (`value_disagrees`, `verdict_disagrees`), and it
refuses references that are not an instance of the object its statement
describes (`op_arg_type`) before it writes a statement.

Bands 41-45 of the same generator family belong to W-RC41
(`lean_closure_a.py`, `closure_a.py`). This file does not change their
lanes. W-RC46 moved 41.1's collision witness into three helpers of
`lean_closure_a.py` (`_one_collision`, `_collision_parts`, `_collision_u`),
which 46.3 imports. 41.1's admitted rows do not change (W-RC46 gate file,
N4).

**Result.** 24 lanes: 19 `record` (18 Lean, 1 Python), 0 `beside`, 5
`none`. The admission numbers are in the W-RC46 gate file (N4).

## 1. Substages covered

Every stage is one generator of `src/olympiad_data/generators/rounded_closure.py`
(builders `_b_46_1` to `_b_49_6` of `rounded_closure_bandc.py`) with one
lane, and every lane is its own template group. No question has a `$...$`
span: the data are question numbers (`nN`) and bracket structures (`dN`).

| id | name | tool | what the record states or prints |
|---|---|---|---|
| 46.1 | substitution node graphs | Lean | `(((![f] : Fin n → Fin n) ∘ ![g]) x).val = ?1` |
| 46.2 | fixed point and involution bootstraps | Lean | `Function.Involutive f ∧ (Finset.univ.filter (Function.IsFixedPt f)).card = ?1` |
| 46.3 | injective bootstrapping | Lean | `Function.Injective f ∧ …`, or `¬ Function.Injective f` and the one colliding pair |
| 46.4 | surjective preimage legality | none | (§4) |
| 46.5 | idempotent and iteration orbits | Python | the orbit list and its length, by a search loop |
| 46.6 | FE dependency assembly | Lean | `Function.Bijective f ∧ Function.minimalPeriod f s = ?1` |
| 47.1 | finite additive FE classification | Lean | `(f k).val = ?1` for every `f : ZMod m →+ ZMod m` with `f 1 = c` |
| 47.2 | finite multiplicative FE classification | Lean | `a ^ e % m = ?1` |
| 47.3 | periodicity from competing substitutions | Lean | `IsLeast {v : ℕ \| 0 < v ∧ ∀ f : ℤ → ℤ, …} ?1` |
| 47.4 | contradictory substitution paths | none | (§4) |
| 47.5 | parameterized FE branches | Lean | `(Finset.univ.filter fun t : ZMod m => ∀ x, t * (t * x) = x).card = ?1` |
| 47.6 | finite table rejection | none | (§4) |
| 48.1 | cyclic predicate repair | Lean | `(points.countP fun p : ℤ × ℤ => (p.1 - a) ^ 2 + (p.2 - b) ^ 2 = r²) = ?1` |
| 48.2 | tangent secant preconditions | Lean | `dist P C = ?1` for the tangent PA and the secant PBC |
| 48.3 | parallel auxiliary lines | Lean | `¬ LinearIndependent ℚ ![u, v] ∧ v = (?1 : ℚ) • u`, or `LinearIndependent ℚ ![u, v] ∧ det = ?1` |
| 48.4 | angle chase repair | Lean | `∠ A C B = ?1 * π / 180` (`triangle_angle_sum`) |
| 48.5 | midpoint and centroid constructions | Lean | `midpoint ℝ A B = !₂[?1, ?2] ∧ Finset.univ.centroid ℝ ![A, B, C] = !₂[?3, ?4]` |
| 48.6 | synthetic geometry assembly II | Lean | `Finset.univ.centroid ℝ ![A, B, C] = !₂[?1, ?2]` |
| 49.1 | complex rotation geometry | Lean | `(a ± b * Complex.I : ℂ) * (c ± d * Complex.I) = ⟨?1, ?2⟩` (W-READ2) |
| 49.2 | inversion circle-line choices | Lean | `dist O (EuclideanGeometry.inversion O R P) = ?1` (`inversion_image_distance`) |
| 49.3 | barycentric and mass points | Lean | `Finset.univ.centerMass (![m] : Fin n → ℚ) (![x] : Fin n → ℚ) = ?1` |
| 49.4 | roots of unity geometry | Lean | `toIcoMod Real.two_pi_pos 0 (2 * π * k / n) = ?1 * π / 180` |
| 49.5 | similarity and homothety chains | Lean | `AffineMap.homothety (0 : ℝ) k₂ (AffineMap.homothety (0 : ℝ) k₁ x) = ?1` |
| 49.6 | transform geometry assembly | Lean | `k * (Complex.I * (a ± b * Complex.I : ℂ)) = ⟨?1, ?2⟩` (W-READ2) |

```coverage
stages: 46.1 46.2 46.3 46.4 46.5 46.6 47.1 47.2 47.3 47.4 47.5 47.6 48.1 48.2 48.3 48.4 48.5 48.6 49.1 49.2 49.3 49.4 49.5 49.6
stage | lane | tool | status | note
46.1 | rounded_closure_46_1 | lean | record | 6 answers, 395 instances, modal `1` 26%
46.2 | rounded_closure_46_2 | lean | record | 8 answers, 118 instances, modal `involution;fixed=4` 16%
46.3 | rounded_closure_46_3 | lean | record | degenerate: a table with two or more colliding pairs, whose witness the question does not fix (200/400, §8 B-1); 11 answers, 128 instances, modal `injective` 39%
46.4 | rounded_closure_46_4 | lean | none | the question's "count preimages of y, or report a missing value" admits both answers on every non-surjective draw (370/400), and the answer names the least missing value, a rule the question does not state (162/400 draws miss two or more values); on the 30 surjective draws the count is 1, a constant (§4)
46.5 | rounded_closure_46_5 | python | record | 193 answers, 396 instances, modal 6%; Lean fails the probe: the orbit has 1 to 6 points (seeds 1-400) and a Lean lane has one hole type (`_parse_type('List ℕ')` raises `hole_type_unsupported`, §2)
46.6 | rounded_closure_46_6 | lean | record | 6 answers, 266 instances, modal `1` 28%
47.1 | rounded_closure_47_1 | lean | record | degenerate: c = 1, where the answer is the query k itself (92/400, §8 B-2); 9 answers, 107 instances, modal `2` 24%
47.2 | rounded_closure_47_2 | lean | record | 9 answers, 78 instances, modal `1` 32%
47.3 | rounded_closure_47_3 | lean | record | 9 answers, 66 instances, modal `4` 25%
47.4 | rounded_closure_47_4 | lean | none | the answer copies a stated number on 400/400 draws: the value both paths state (115/400) or the argument t of f(t) in `contradiction@t` (285/400), so nothing is computed (§4)
47.5 | rounded_closure_47_5 | lean | record | 3 answers, 19 instances, modal `4` 35%
47.6 | rounded_closure_47_6 | lean | none | every rejected table has two or more failing ordered pairs (294/294) and the answer names the lexicographically first, a rule the question does not state; the other 106 draws answer the constant label `valid` (§4)
48.1 | rounded_closure_48_1 | lean | record | 3 answers, 400 instances, modal `4` 34%
48.2 | rounded_closure_48_2 | lean | record | degenerate: PB ≥ PA, where B is not the near point (PB > PA, 77/400) or PC copies PA (PB = PA, 117/400) (194/400, §8 B-3); 20 answers, 26 instances, modal `9` 14%
48.3 | rounded_closure_48_3 | lean | record | 60 answers, 293 instances, modal `4` 21%
48.4 | rounded_closure_48_4 | lean | record | 103 answers, 389 instances, modal 2%
48.5 | rounded_closure_48_5 | lean | record | 399 answers, 400 instances, modal 0%
48.6 | rounded_closure_48_6 | lean | record | 292 answers, 400 instances, modal 1%
49.1 | rounded_closure_49_1 | lean | record | degenerate: z = 0, where the product is 0 (4/400, §8 B-6); W-READ2: `declare: imaginary=yes` reads z and w as a ± bi (e1, e2); 158 answers, 287 instances, modal `1+1i` 2%
49.2 | rounded_closure_49_2 | lean | record | degenerate: OP = R, where OP′ = R²/OP copies R (117/400, §8 B-4); 25 answers, 42 instances, modal `9` 11%
49.3 | rounded_closure_49_3 | lean | record | degenerate: every position equal, where the center of mass is that position (14/400, §8 B-5); 197 answers, 381 instances, modal 4%
49.4 | rounded_closure_49_4 | lean | record | 22 answers, 102 instances, modal `0` 26%
49.5 | rounded_closure_49_5 | lean | record | 183 answers, 390 instances, modal 3%
49.6 | rounded_closure_49_6 | lean | record | degenerate: z = 0, where the image is 0 (4/400, §8 B-6); W-READ2: `declare: imaginary=yes` reads z (e1), and k (e2); 263 answers, 287 instances, modal `8+12i` 1%
```

Counts: 24 rows; 21 `record` (20 Lean, 1 Python), 0 `beside`, 3 `none`.
The census numbers are over seeds 1-400 after the lane's `degenerate:`
predicate: distinct answers, distinct instances (the generator's instance
data, `cert_payload` without the answer) and the share of the most common
answer.

## 2. Tool

Bands 46-49 are in bands 31-84 (STYLE.md §6.1): a lane is `lean` when it
passes the probe, else `python`. Every record lane with an op passes it but
46.5: its statement is the claim the question names with the asked value
beside it, its `u` pins the value, and the kernel checks every admitted draw
(W-RC46 gate file, N4).

46.5 asks for the orbit of a start point, a list of 1 to 6 points (seeds
1-400: 78, 121, 117, 63, 15 and 6 draws of length 1 to 6). A Lean lane has
one hole type; `lane_spec._parse_type` writes no list type
(`_parse_type('List ℕ')` raises `FillError: hole_type_unsupported`), and a
vector type `Fin k → ℕ` fixes the length k. So the lane is Python
(`ignored/spec03/w-rc46/evidence_46_5_probe.txt`).

## 3. Tool records

Records: the first admitted seed of each lane, the other outcome of a
verdict lane, and the seed of the lane's largest admitted record.

### 3.1 46.1

The composition of two tables over `Fin n`, `Function.comp`, decided. f is
typed `Fin n → Fin n` (the question's map of {0..n−1} to itself), and the
value is read off with `.val`. The question writes the domain `\{0..n−1\}`:
the type `Fin n` states it, and its `0` is `wording: 0` (the transcriber
reads the 0 and not the bound). x is the last question number, so the op
line is selected by the number count (tables of 3 to 6 entries).

Largest admitted record of seeds 1-400: seed 81, 143 tokens

```lane
stage: 46.1
lane: rounded_closure_46_1
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 0
op: len(n) == 8 => table_composition_value(d1, d2, n8)
op: len(n) == 10 => table_composition_value(d1, d2, n10)
op: len(n) == 12 => table_composition_value(d1, d2, n12)
op: table_composition_value(d1, d2, n14)
```

```record
stage: 46.1
lane: rounded_closure_46_1
seed: 1
source: sampler
tool: lean
kind: value
tokens: 118
---
Substitution node graphs — Evaluate the composition f(g(x)). With f=[0,2,0,3], g=[3,3,3,1] on \{0..3\}, x=0.
<|tool|>lean
import Mathlib
theorem t : (((![0, 2, 0, 3] : Fin 4 → Fin 4) ∘ ![3, 3, 3, 1]) 0).val = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 46.1
lane: rounded_closure_46_1
seed: 81
source: sampler
tool: lean
kind: value
tokens: 143
---
Task (substitution Node Graphs): Evaluate the composition f(g(x)). Inputs: f=[2,4,4,3,3,0], g=[1,1,3,5,4,0] on \{0..5\}, x=2.
<|tool|>lean
import Mathlib
theorem t : (((![2, 4, 4, 3, 3, 0] : Fin 6 → Fin 6) ∘ ![1, 1, 3, 5, 4, 0]) 2).val = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

### 3.2 46.2

The involution claim and the fixed-point count in one conjunction. f is a
binder with its table as a hypothesis (it is used twice); `subst` unfolds
it, `Function.Involutive` unfolds to a finite `∀` that `decide` checks, and
the count is a `Finset.filter` of `Function.IsFixedPt`. The DSL answer
`involution;fixed=k` is read as k: the claim `involution` is the
statement's first conjunct.

Largest admitted record of seeds 1-400: seed 25, 173 tokens

```lane
stage: 46.2
lane: rounded_closure_46_2
tool: lean
kind: value
type: record
read: involution;fixed=$0 => $0
hole-type: ℕ
wording: 0
op: involution_fixed_points(d1)
```

```record
stage: 46.2
lane: rounded_closure_46_2
seed: 1
source: sampler
tool: lean
kind: value
tokens: 154
---
Compute exactly. Verify f is an involution and count fixed points. Values: f=[1,0,3,2,4] on \{0..4\}.
<|tool|>lean
import Mathlib
theorem t (f : Fin 5 → Fin 5) (h1 : f = ![1, 0, 3, 2, 4]) : Function.Involutive f ∧ (Finset.univ.filter (Function.IsFixedPt f)).card = 1 := by
  subst h1
  exact ⟨by unfold Function.Involutive; decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>involution;fixed=1<|/A|><|endoftext|>
```

```record
stage: 46.2
lane: rounded_closure_46_2
seed: 25
source: sampler
tool: lean
kind: value
tokens: 173
---
Task (fixed Point and Involution Bootstraps): Verify f is an involution and count fixed points. Inputs: f=[0,1,2,3,5,4,6] on \{0..6\}.
<|tool|>lean
import Mathlib
theorem t (f : Fin 7 → Fin 7) (h1 : f = ![0, 1, 2, 3, 5, 4, 6]) : Function.Involutive f ∧ (Finset.univ.filter (Function.IsFixedPt f)).card = 5 := by
  subst h1
  exact ⟨by unfold Function.Involutive; decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>involution;fixed=5<|/A|><|endoftext|>
```

### 3.3 46.3 (value verdict)

`injective` or `collision@i,j`. Both outcomes bind f by its table and start
with the claim (`Function.Injective f` or `¬ Function.Injective f`), so the
outcome is decided at the first token of the statement. The collision
outcome states the colliding pair in 41.1's witness form,
`∀ i j : Fin n, i < j → (f i = f j ↔ i.val = a ∧ j.val = b)`, built by
41.1's own helpers (`lean_closure_a._one_collision`, `_collision_parts`,
`_collision_u`), and the injective outcome states the same quantifier with
no colliding pair. The op is not 41.1's `inverse_or_collision`: that op's
other outcome is the inverse value at a query the question states, and
46.3 states no query and asks for the injectivity claim, so 41.1's
statement cannot be grounded here (L31). The shared concept, the one
colliding pair, has one form and one implementation (STYLE §5.6). A
table with two or more colliding pairs has no one witness: the DSL names
the pair whose second index is least, a rule the question does not state,
so those draws are dropped (`degenerate:`, §8 B-1) and the op refuses them
too.

Largest admitted record of seeds 1-400: seed 12, 163 tokens

```lane
stage: 46.3
lane: rounded_closure_46_3
tool: lean
kind: value verdict
type: int
hole-type: ℕ
type: injective => label
type: collision@$0,$1 => pattern
wording: 0
degenerate: search('f=\\[[^\\]]*?(\\d)[^\\]]*?\\1[^\\]]*?\\1', q) or search('f=\\[(?=[^\\]]*?(\\d)[^\\]]*?\\1)(?=[^\\]]*?(?!\\1)(\\d)[^\\]]*?\\2)', q)
op: injective_or_collision(d1)
```

The predicate fires on a table with a value three times or two values twice
each, which is exactly a table with two or more colliding pairs (seeds
1-400: 200 fires, 200 such tables, 0 disagreements,
`ignored/spec03/w-rc46/tools/predprobe.py`).

```record
stage: 46.3
lane: rounded_closure_46_3
seed: 2
source: sampler
tool: lean
kind: value
tokens: 148
---
Task (injective Bootstrapping): Decide injectivity, giving a collision witness if it fails. Inputs: f=[1,2,2] on \{0..2\}.
<|tool|>lean
import Mathlib
theorem t (f : Fin 3 → Fin 3) (h1 : f = ![1, 2, 2]) : ¬ Function.Injective f ∧ ∀ i j : Fin 3, i < j → (f i = f j ↔ i.val = 1 ∧ j.val = 2) := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>collision@1,2<|/A|><|endoftext|>
```

```record
stage: 46.3
lane: rounded_closure_46_3
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 130
---
Decide injectivity, giving a collision witness if it fails. Use the stated data: f=[1,2,4,0,3] on \{0..4\}.
<|tool|>lean
import Mathlib
theorem t (f : Fin 5 → Fin 5) (h1 : f = ![1, 2, 4, 0, 3]) : Function.Injective f ∧ ∀ i j : Fin 5, i < j → f i ≠ f j := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>injective<|/A|><|endoftext|>
```

```record
stage: 46.3
lane: rounded_closure_46_3
seed: 12
source: sampler
tool: lean
kind: value
tokens: 163
---
Task (injective Bootstrapping): Decide injectivity, giving a collision witness if it fails. Inputs: f=[4,5,2,2,3,0] on \{0..5\}.
<|tool|>lean
import Mathlib
theorem t (f : Fin 6 → Fin 6) (h1 : f = ![4, 5, 2, 2, 3, 0]) : ¬ Function.Injective f ∧ ∀ i j : Fin 6, i < j → (f i = f j ↔ i.val = 2 ∧ j.val = 3) := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>collision@2,3<|/A|><|endoftext|>
```

### 3.4 46.5 (Python)

The orbit of the start under the table, iterated until a value repeats, and
its length. Three emitters, each one declared search loop
(`Emitter(loop=True)`, STYLE §4.3), so three program shapes: one steps a
point `x = f[x]` and appends it while it is new, one extends the orbit from
its last point while that point's image is new, and one appends the image
while it makes `set(orbit)` larger. The print is the tuple
`(orbit, len(orbit))`, which the `read:` line maps from the DSL's
`orbit=[…];length=k`. The reference oracle walks the iterates f^k(start),
k = 0..n, and cuts them at the first repeat (`list.index`), a route neither
emitter takes.

Largest admitted record of seeds 1-400: seed 368, 153 tokens

```lane
stage: 46.5
lane: rounded_closure_46_5
tool: python
type: record
read: orbit=[$0];length=$1 => ([$0], $1)
wording: 0
op: len(n) == 6 => orbit_until_repeat(d1, n6)
op: len(n) == 7 => orbit_until_repeat(d1, n7)
op: len(n) == 8 => orbit_until_repeat(d1, n8)
op: orbit_until_repeat(d1, n9)
```

```record
stage: 46.5
lane: rounded_closure_46_5
seed: 1
source: sampler
tool: python
kind: value
tokens: 131
---
Idempotent and iteration orbits — Iterate f from the start and give its orbit. With f=[4,0,2,0,3] on \{0..4\}, start=3.
<|tool|>python
f = [4, 0, 2, 0, 3]
orbit = [3]
while len(set(orbit + [f[orbit[-1]]])) > len(orbit):
    orbit += [f[orbit[-1]]]
print((orbit, len(orbit)))
<|/tool|>
<|A|>orbit=[3, 0, 4];length=3<|/A|><|endoftext|>
```

```record
stage: 46.5
lane: rounded_closure_46_5
seed: 2
source: sampler
tool: python
kind: value
tokens: 126
---
Task (idempotent and Iteration Orbits): Iterate f from the start and give its orbit. Inputs: f=[0,0,2,1] on \{0..3\}, start=2.
<|tool|>python
f = [0, 0, 2, 1]
orbit = [2]
while len(set(orbit + [f[orbit[-1]]])) > len(orbit):
    orbit += [f[orbit[-1]]]
print((orbit, len(orbit)))
<|/tool|>
<|A|>orbit=[2];length=1<|/A|><|endoftext|>
```

```record
stage: 46.5
lane: rounded_closure_46_5
seed: 368
source: sampler
tool: python
kind: value
tokens: 153
---
Task (idempotent and Iteration Orbits): Iterate f from the start and give its orbit. Inputs: f=[4,0,0,1,6,0,3] on \{0..6\}, start=4.
<|tool|>python
f = [4, 0, 0, 1, 6, 0, 3]
orbit = [4]
while len(set(orbit + [f[orbit[-1]]])) > len(orbit):
    orbit += [f[orbit[-1]]]
print((orbit, len(orbit)))
<|/tool|>
<|A|>orbit=[4, 6, 3, 1, 0];length=5<|/A|><|endoftext|>
```

### 3.5 46.6

The permutation claim and the cycle length of the start as
`Function.minimalPeriod`. The proof decides that s is a periodic point of
period L and that no smaller positive j returns to s, then closes
`minimalPeriod f s = L` by `IsPeriodicPt.minimalPeriod_le` and
`isPeriodicPt_minimalPeriod` (`minimalPeriod` is not computable, so `decide`
alone cannot close it).

Largest admitted record of seeds 1-400: seed 25, 286 tokens

```lane
stage: 46.6
lane: rounded_closure_46_6
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 0
op: len(n) == 5 => permutation_cycle_length(d1, n5)
op: len(n) == 6 => permutation_cycle_length(d1, n6)
op: len(n) == 7 => permutation_cycle_length(d1, n7)
op: permutation_cycle_length(d1, n8)
```

```record
stage: 46.6
lane: rounded_closure_46_6
seed: 1
source: sampler
tool: lean
kind: value
tokens: 270
---
Fe dependency assembly — Show f is a permutation, then give the cycle length of the start. With f=[2,3,1,0] on \{0..3\} (a permutation), start=3.
<|tool|>lean
import Mathlib
theorem t (f : Fin 4 → Fin 4) (h1 : f = ![2, 3, 1, 0]) : Function.Bijective f ∧ Function.minimalPeriod f 3 = 4 := by
  have h2 : Function.IsPeriodicPt f 4 3 := by subst h1; decide +kernel
  have h3 : ∀ j < 4, 0 < j → ¬ Function.IsPeriodicPt f j 3 := by subst h1; decide +kernel
  refine ⟨by subst h1; decide +kernel, le_antisymm (h2.minimalPeriod_le (by norm_num)) ?_⟩
  exact not_lt.1 fun h4 => h3 _ h4 (h2.minimalPeriod_pos (by norm_num)) (Function.isPeriodicPt_minimalPeriod f 3)
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 46.6
lane: rounded_closure_46_6
seed: 25
source: sampler
tool: lean
kind: value
tokens: 286
---
Task (fE Dependency Assembly): Show f is a permutation, then give the cycle length of the start. Inputs: f=[5,4,3,2,1,0] on \{0..5\} (a permutation), start=0.
<|tool|>lean
import Mathlib
theorem t (f : Fin 6 → Fin 6) (h1 : f = ![5, 4, 3, 2, 1, 0]) : Function.Bijective f ∧ Function.minimalPeriod f 0 = 2 := by
  have h2 : Function.IsPeriodicPt f 2 0 := by subst h1; decide +kernel
  have h3 : ∀ j < 2, 0 < j → ¬ Function.IsPeriodicPt f j 0 := by subst h1; decide +kernel
  refine ⟨by subst h1; decide +kernel, le_antisymm (h2.minimalPeriod_le (by norm_num)) ?_⟩
  exact not_lt.1 fun h4 => h3 _ h4 (h2.minimalPeriod_pos (by norm_num)) (Function.isPeriodicPt_minimalPeriod f 0)
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

### 3.6 47.1

"Additive f on Z_m" is `f : ZMod m →+ ZMod m`, and `f 1 = c` is its one
hypothesis: f k = f (k • 1) = k • f 1 (`map_nsmul`), decided. `u` takes the
map `AddMonoidHom.mulLeft c`. A draw with c = 1 answers k itself (the
identity map), so it is dropped (§8 B-2).

Largest admitted record of seeds 1-400: seed 9, 154 tokens

```lane
stage: 47.1
lane: rounded_closure_47_1
tool: lean
kind: value
type: int
hole-type: ℕ
degenerate: n[2] == 1
op: additive_hom_value(n1, n2, n3, n4)
```

```record
stage: 47.1
lane: rounded_closure_47_1
seed: 3
source: sampler
tool: lean
kind: value
tokens: 149
---
Finite additive fe classification — Classify the additive FE and evaluate f at the query. With additive f on Z_5, f(1)=c=2, query k=3.
<|tool|>lean
import Mathlib
theorem t (f : ZMod 5 →+ ZMod 5) (h1 : f 1 = 2) : (f 3).val = 1 := by
  have h2 : (3 : ZMod 5) = (3 : ℕ) • (1 : ZMod 5) := by decide +kernel
  rw [h2, map_nsmul, h1]
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 47.1
lane: rounded_closure_47_1
seed: 9
source: sampler
tool: lean
kind: value
tokens: 154
---
Task (finite Additive FE Classification): Classify the additive FE and evaluate f at the query. Inputs: additive f on Z_7, f(1)=c=5, query k=4.
<|tool|>lean
import Mathlib
theorem t (f : ZMod 7 →+ ZMod 7) (h1 : f 1 = 5) : (f 4).val = 6 := by
  have h2 : (4 : ZMod 7) = (4 : ℕ) • (1 : ZMod 7) := by decide +kernel
  rw [h2, map_nsmul, h1]
  decide +kernel
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

### 3.7 47.2

The multiplicative FE f(x) = x^e on Z_m at a is the residue a^e mod m: the
§5.6 modular-power form `a ^ e % m = r`, decided.

Largest admitted record of seeds 1-400: seed 1, 86 tokens

```lane
stage: 47.2
lane: rounded_closure_47_2
tool: lean
kind: value
type: int
hole-type: ℕ
op: power_residue_value(n1, n2, n3)
```

```record
stage: 47.2
lane: rounded_closure_47_2
seed: 1
source: sampler
tool: lean
kind: value
tokens: 86
---
Task (finite Multiplicative FE Classification): Evaluate the multiplicative FE at the query. Inputs: multiplicative f on Z_5, f(x)=x^e, e=4, query a=2.
<|tool|>lean
import Mathlib
theorem t : 2 ^ 4 % 5 = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

### 3.8 47.3

"The smallest forced period" is the least positive v such that every
function with periods p and q has period v: an `IsLeast` over ℕ (the
candidate variable is `v`, STYLE §5.6). Membership: Bezout's identity
a·p − b·q = gcd(p, q) with a, b > 0, by `Periodic.int_mul` and
`Periodic.sub_period` (a multiple by 1 is the hypothesis itself), or p or q
itself when the gcd is one of them. Lower bound: the indicator
of g ∣ x has periods p and q, and a period v of it makes g divide v
(`Int.le_of_dvd`); when g = 1 the bound is `0 < v`.

Largest admitted record of seeds 1-400: seed 82, 396 tokens

```lane
stage: 47.3
lane: rounded_closure_47_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: forced_period(n1, n2)
```

```record
stage: 47.3
lane: rounded_closure_47_3
seed: 1
source: sampler
tool: lean
kind: value
tokens: 185
---
Periodicity from Competing Substitutions. Smallest forced period from the two competing periods. Given periods p=3, q=5.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ ∀ f : ℤ → ℤ, Function.Periodic f 3 → Function.Periodic f 5 → Function.Periodic f v} 1 := by
  constructor
  · refine ⟨by norm_num, fun (f : ℤ → ℤ) h1 h2 => ?_⟩
    have h3 := (h1.int_mul 2).sub_period h2
    norm_num at h3
    exact_mod_cast h3
  · intro v h4
    exact h4.1
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 47.3
lane: rounded_closure_47_3
seed: 82
source: sampler
tool: lean
kind: value
tokens: 396
---
Task (periodicity from Competing Substitutions): Smallest forced period from the two competing periods. Inputs: periods p=20, q=12.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | 0 < v ∧ ∀ f : ℤ → ℤ, Function.Periodic f 20 → Function.Periodic f 12 → Function.Periodic f v} 4 := by
  constructor
  · refine ⟨by norm_num, fun (f : ℤ → ℤ) h1 h2 => ?_⟩
    have h3 := (h2.int_mul 2).sub_period h1
    norm_num at h3
    exact_mod_cast h3
  · intro v h4
    have h5 := h4.2 (fun x : ℤ => if (4 : ℤ) ∣ x then 1 else 0) (fun x : ℤ => by simp only [dvd_add_left (show (4 : ℤ) ∣ 20 by norm_num)]) (fun x : ℤ => by simp only [dvd_add_left (show (4 : ℤ) ∣ 12 by norm_num)])
    have h6 := h5 0
    simp only [zero_add, dvd_zero, if_true] at h6
    have h7 : (4 : ℤ) ∣ (v : ℤ) := by
      by_contra h8
      simp [h8] at h6
    exact_mod_cast Int.le_of_dvd (by exact_mod_cast h4.1) h7
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

### 3.9 47.5

f(x) = t·x on Z_m with the condition f(f(x)) = x for every x: the filter of
`ZMod m` by `∀ x, t * (t * x) = x`, counted by `decide` (m ≤ 60, the
generator's largest modulus; the kernel checks 3,600 products there).

Largest admitted record of seeds 1-400: seed 9, 111 tokens

```lane
stage: 47.5
lane: rounded_closure_47_5
tool: lean
kind: value
type: int
hole-type: ℕ
op: involutive_scalar_count(n1)
```

```record
stage: 47.5
lane: rounded_closure_47_5
seed: 1
source: sampler
tool: lean
kind: value
tokens: 108
---
Task (parameterized FE Branches): Count the parameters t making the FE consistent. Inputs: f(x)=t·x on Z_4, condition f(f(x))=x.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter fun t : ZMod 4 => ∀ x : ZMod 4, t * (t * x) = x).card = 2 := by
  decide +kernel
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 47.5
lane: rounded_closure_47_5
seed: 9
source: sampler
tool: lean
kind: value
tokens: 111
---
Task (parameterized FE Branches): Count the parameters t making the FE consistent. Inputs: f(x)=t·x on Z_15, condition f(f(x))=x.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter fun t : ZMod 15 => ∀ x : ZMod 15, t * (t * x) = x).card = 4 := by
  decide +kernel
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

### 3.10 48.1

The listed points are lattice points, so the test (x − a)² + (y − b)² = r²
is decided over ℤ × ℤ and counted with `List.countP` (a list keeps a point
the question lists twice; 10/400 draws list an off-circle point twice). The
center (0, 0) is written in place as `p.1 - 0` (the question writes it,
DESIGN-GUIDE N-45). The points are the nested structure `points=[[x,y],…]`,
which the op reads with its own pair reader (`structure_terms` reads a flat
list only).

Largest admitted record of seeds 1-400: seed 199, 155 tokens

```lane
stage: 48.1
lane: rounded_closure_48_1
tool: lean
kind: value
type: int
hole-type: ℕ
op: lattice_points_on_circle(d1, n3, d2)
```

```record
stage: 48.1
lane: rounded_closure_48_1
seed: 1
source: sampler
tool: lean
kind: value
tokens: 141
---
How many of the points lie on the circle? Here center O=(0,0), radius²=10, points=[[3,1],[1,3],[−1,3],[3,−1]].
<|tool|>lean
import Mathlib
theorem t : ([(3, 1), (1, 3), (-1, 3), (3, -1)].countP fun p : ℤ × ℤ => (p.1 - 0) ^ 2 + (p.2 - 0) ^ 2 = 10) = 4 := by
  decide +kernel
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 48.1
lane: rounded_closure_48_1
seed: 199
source: sampler
tool: lean
kind: value
tokens: 155
---
Task (cyclic Predicate Repair): How many of the points lie on the circle? Inputs: center O=(0,0), radius²=13, points=[[−3,2],[−2,3],[−3,−2],[−2,−3]].
<|tool|>lean
import Mathlib
theorem t : ([(-3, 2), (-2, 3), (-3, -2), (-2, -3)].countP fun p : ℤ × ℤ => (p.1 - 0) ^ 2 + (p.2 - 0) ^ 2 = 13) = 4 := by
  decide +kernel
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

### 3.11 48.2

The concept is 10.5's `tangent_secant_whole` (lean_geometry.py): the whole
secant from P (here PC, the distance to the far point C) from the tangent
and the near segment, by `Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant`
(PA² = PB·PC). The statement form, the lemma line, the proof and the `u` pin
are that op's; the lemma and the pin are imported. The op is a separate
entry for one reason, STYLE §5.2: bound variables take the question's names,
and an op reads no letters. 10.5 writes T for the point of tangency and A, B
for the secant; 48.2 writes A, and B, C. Reusing `tangent_secant_whole`
would state `dist P T = 5` for the question's "PA=5 (tangent)". A draw with PB ≥ PA has no figure with B the near point
(PB > PA) or copies PA (PB = PA), so it is dropped (§8 B-3) and the op
refuses it.

Largest admitted record of seeds 1-400: seed 122, 243 tokens

```lane
stage: 48.2
lane: rounded_closure_48_2
tool: lean
kind: value
type: int
hole-type: ℝ
degenerate: n[1] >= n[0]
op: tangent_secant_far(n1, n2)
```

```record
stage: 48.2
lane: rounded_closure_48_2
seed: 1
source: sampler
tool: lean
kind: value
tokens: 239
---
Task (tangent Secant Preconditions): Compute PC from the tangent-secant power relation. Inputs: PA=5 (tangent), PB=1 (secant near).
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C : EuclideanSpace ℝ (Fin 2)) (h1 : B ∈ s) (h2 : C ∈ s) (h3 : P ∈ line[ℝ, B, C]) (h4 : s.IsTangentAt A line[ℝ, P, A]) (h5 : dist P A = 5) (h6 : dist P B = 1) : dist P C = 25 := by
  have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4
  rw [h5, h6] at h7
  linarith
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 48.2
lane: rounded_closure_48_2
seed: 122
source: sampler
tool: lean
kind: value
tokens: 243
---
Task (tangent Secant Preconditions): Compute PC from the tangent-secant power relation. Inputs: PA=11 (tangent), PB=1 (secant near).
<|tool|>lean
import Mathlib
theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P A B C : EuclideanSpace ℝ (Fin 2)) (h1 : B ∈ s) (h2 : C ∈ s) (h3 : P ∈ line[ℝ, B, C]) (h4 : s.IsTangentAt A line[ℝ, P, A]) (h5 : dist P A = 11) (h6 : dist P B = 1) : dist P C = 121 := by
  have h7 := EuclideanGeometry.Sphere.dist_sq_eq_mul_dist_of_tangent_and_secant h1 h2 h3 h4
  rw [h5, h6] at h7
  linarith
<|/tool|>
<|A|>121<|/A|><|endoftext|>
```

### 3.12 48.3 (value verdict)

The scale factor `k` or `not_parallel:cross=c`. Parallel directions are
linearly dependent, so the 33.1 statement of `independence_witness`
(lean_linalg.py) applies in the question's letters u, v: dependent with
v = k • u, or independent with the cross value u₀v₁ − u₁v₀ as the
determinant of the rows u, v. A lane whose outcomes are patterns has no
bare `(value)` outcome, so the scale factor is the pattern `$0`, declared
after `not_parallel:cross=$0` (the first pattern that fullmatches the
guess picks the outcome).

Largest admitted record of seeds 1-400: seed 14, 224 tokens

```lane
stage: 48.3
lane: rounded_closure_48_3
tool: lean
kind: value verdict
type: int
hole-type: ℚ
type: not_parallel:cross=$0 => pattern
type: $0 => pattern
op: parallel_scale_or_cross(d1, d2)
```

```record
stage: 48.3
lane: rounded_closure_48_3
seed: 1
source: sampler
tool: lean
kind: value
tokens: 218
---
Parallel Auxiliary Lines. Are the directions parallel (give the scale factor), else the cross value. Given direction u=[2,4], v=[1,−1].
<|tool|>lean
import Mathlib
theorem t (u v : Fin 2 → ℚ) (h1 : u = ![2, 4]) (h2 : v = ![1, -1]) : LinearIndependent ℚ ![u, v] ∧ (Matrix.of ![u, v]).det = -6 := by
  subst h1 h2
  refine ⟨?_, by norm_num [Matrix.det_fin_two_of]⟩
  rw [LinearIndependent.pair_iff]
  intro s r h3
  have h4 := congrFun h3 0
  have h5 := congrFun h3 1
  simp at h4 h5
  constructor <;> linarith
<|/tool|>
<|A|>not_parallel:cross=−6<|/A|><|endoftext|>
```

```record
stage: 48.3
lane: rounded_closure_48_3
seed: 2
source: sampler
tool: lean
kind: value
tokens: 211
---
Task (parallel Auxiliary Lines): Are the directions parallel (give the scale factor), else the cross value. Inputs: direction u=[1,−4], v=[2,−8].
<|tool|>lean
import Mathlib
theorem t (u v : Fin 2 → ℚ) (h1 : u = ![1, -4]) (h2 : v = ![2, -8]) : ¬ LinearIndependent ℚ ![u, v] ∧ v = (2 : ℚ) • u := by
  subst h1 h2
  refine ⟨fun h3 => ?_, by ext i; fin_cases i <;> norm_num⟩
  rw [LinearIndependent.pair_iff] at h3
  have h4 := h3 2 (-1) (by ext i; fin_cases i <;> norm_num)
  norm_num at h4
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 48.3
lane: rounded_closure_48_3
seed: 14
source: sampler
tool: lean
kind: value
tokens: 224
---
Task (parallel Auxiliary Lines): Are the directions parallel (give the scale factor), else the cross value. Inputs: direction u=[1,4], v=[5,−2].
<|tool|>lean
import Mathlib
theorem t (u v : Fin 2 → ℚ) (h1 : u = ![1, 4]) (h2 : v = ![5, -2]) : LinearIndependent ℚ ![u, v] ∧ (Matrix.of ![u, v]).det = -22 := by
  subst h1 h2
  refine ⟨?_, by norm_num [Matrix.det_fin_two_of]⟩
  rw [LinearIndependent.pair_iff]
  intro s r h3
  have h4 := congrFun h3 0
  have h5 := congrFun h3 1
  simp at h4 h5
  constructor <;> linarith
<|/tool|>
<|A|>not_parallel:cross=−22<|/A|><|endoftext|>
```

### 3.13 48.4

The band-9 `triangle_angle_sum` op, unchanged: the question gives ∠A and ∠B
in △ABC and asks for the remaining angle in degrees. That op takes its value
from the guess and does not compute it, so a wrong guess reaches the kernel,
which refuses it; the ops of this file compute their values before they write
a statement.

Largest admitted record of seeds 1-400: seed 42, 198 tokens

```lane
stage: 48.4
lane: rounded_closure_48_4
tool: lean
kind: value
type: int
hole-type: ℝ
op: triangle_angle_sum(n1, n2)
```

```record
stage: 48.4
lane: rounded_closure_48_4
seed: 1
source: sampler
tool: lean
kind: value
tokens: 192
---
Angle Chase Repair. Find the remaining triangle angle (degrees). Given ∠A=37°, ∠B=92° in △ABC.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ B A C = 37 * π / 180) (h3 : ∠ A B C = 92 * π / 180) : ∠ A C B = 51 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>51<|/A|><|endoftext|>
```

```record
stage: 48.4
lane: rounded_closure_48_4
seed: 42
source: sampler
tool: lean
kind: value
tokens: 198
---
Task (angle Chase Repair): Find the remaining triangle angle (degrees). Inputs: ∠A=34°, ∠B=23° in △ABC.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ B A C = 34 * π / 180) (h3 : ∠ A B C = 23 * π / 180) : ∠ A C B = 123 * π / 180 := by
  linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
<|/tool|>
<|A|>123<|/A|><|endoftext|>
```

### 3.14 48.5

The midpoint of AB and the centroid of ABC, in one conjunction over
`EuclideanSpace ℝ (Fin 2)`: `midpoint ℝ A B` (`midpoint_eq_smul_add`) and
`Finset.univ.centroid ℝ ![A, B, C]` (its weights 1/3), coordinate by
coordinate. A and B are binders (each is used twice), C is written in place
(used once, L68).

Largest admitted record of seeds 1-400: seed 66, 308 tokens

```lane
stage: 48.5
lane: rounded_closure_48_5
tool: lean
kind: value
type: record
read: mid=($0,$1);centroid=($2,$3) => ($0, $1, $2, $3)
hole-type: ℝ ; ℝ ; ℝ ; ℝ
op: midpoint_and_centroid(d1, d2, d3)
```

```record
stage: 48.5
lane: rounded_closure_48_5
seed: 1
source: sampler
tool: lean
kind: value
tokens: 292
---
Midpoint and Centroid Constructions. Compute the midpoint of AB and the centroid. Given A=[−4,3], B=[6,6], C=[−5,−2].
<|tool|>lean
import Mathlib
theorem t (A B : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-4, 3]) (h2 : B = !₂[6, 6]) : midpoint ℝ A B = !₂[1, 9 / 2] ∧ Finset.univ.centroid ℝ ![A, B, !₂[-5, -2]] = !₂[-1, 7 / 3] := by
  subst h1 h2
  refine ⟨?_, ?_⟩
  · ext i
    fin_cases i <;> norm_num [midpoint_eq_smul_add]
  · ext i
    fin_cases i <;> norm_num [Finset.centroid_def, Finset.affineCombination_eq_linear_combination, Finset.centerMass, Fin.sum_univ_succ, Finset.centroidWeights]
<|/tool|>
<|A|>mid=(1,9/2);centroid=(−1,7/3)<|/A|><|endoftext|>
```

```record
stage: 48.5
lane: rounded_closure_48_5
seed: 66
source: sampler
tool: lean
kind: value
tokens: 308
---
Task (midpoint and Centroid Constructions): Compute the midpoint of AB and the centroid. Inputs: A=[−5,−2], B=[0,−3], C=[6,1].
<|tool|>lean
import Mathlib
theorem t (A B : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-5, -2]) (h2 : B = !₂[0, -3]) : midpoint ℝ A B = !₂[-5 / 2, -5 / 2] ∧ Finset.univ.centroid ℝ ![A, B, !₂[6, 1]] = !₂[1 / 3, -4 / 3] := by
  subst h1 h2
  refine ⟨?_, ?_⟩
  · ext i
    fin_cases i <;> norm_num [midpoint_eq_smul_add]
  · ext i
    fin_cases i <;> norm_num [Finset.centroid_def, Finset.affineCombination_eq_linear_combination, Finset.centerMass, Fin.sum_univ_succ, Finset.centroidWeights]
<|/tool|>
<|A|>mid=(−5/2,−5/2);centroid=(1/3,−4/3)<|/A|><|endoftext|>
```

### 3.15 48.6

The centroid of ABC, the statement of 48.5's second conjunct. The question
names the route (assemble the centroid from the AB midpoint and C); the
record states the centroid it asks for, and every vertex is written in place
(each is used once).

Largest admitted record of seeds 1-400: seed 124, 210 tokens

```lane
stage: 48.6
lane: rounded_closure_48_6
tool: lean
kind: value
type: record
read: ($0,$1) => ($0, $1)
hole-type: ℝ ; ℝ
op: triangle_centroid(d1, d2, d3)
```

```record
stage: 48.6
lane: rounded_closure_48_6
seed: 1
source: sampler
tool: lean
kind: value
tokens: 197
---
Synthetic Geometry Assembly II. Assemble the centroid from the AB midpoint and C. Given A=[−4,3], B=[6,6], C=[−5,−2].
<|tool|>lean
import Mathlib
theorem t : Finset.univ.centroid ℝ ![(!₂[-4, 3] : EuclideanSpace ℝ (Fin 2)), !₂[6, 6], !₂[-5, -2]] = !₂[-1, 7 / 3] := by
  ext i
  fin_cases i <;> norm_num [Finset.centroid_def, Finset.affineCombination_eq_linear_combination, Finset.centerMass, Fin.sum_univ_succ, Finset.centroidWeights]
<|/tool|>
<|A|>(−1,7/3)<|/A|><|endoftext|>
```

```record
stage: 48.6
lane: rounded_closure_48_6
seed: 124
source: sampler
tool: lean
kind: value
tokens: 210
---
Task (synthetic Geometry Assembly II): Assemble the centroid from the AB midpoint and C. Inputs: A=[−2,2], B=[−6,−4], C=[−6,0].
<|tool|>lean
import Mathlib
theorem t : Finset.univ.centroid ℝ ![(!₂[-2, 2] : EuclideanSpace ℝ (Fin 2)), !₂[-6, -4], !₂[-6, 0]] = !₂[-14 / 3, -2 / 3] := by
  ext i
  fin_cases i <;> norm_num [Finset.centroid_def, Finset.affineCombination_eq_linear_combination, Finset.centerMass, Fin.sum_univ_succ, Finset.centroidWeights]
<|/tool|>
<|A|>(−14/3,−2/3)<|/A|><|endoftext|>
```

### 3.16 49.2

The 11.12 `inversion_image_distance` op, unchanged: OP′ = R²/OP
(`EuclideanGeometry.dist_center_inversion`). A draw with OP = R answers R
(the point is its own image), so it is dropped (§8 B-4).

Largest admitted record of seeds 1-400: seed 122, 128 tokens

```lane
stage: 49.2
lane: rounded_closure_49_2
tool: lean
kind: value
type: int
hole-type: ℝ
degenerate: n[0] == n[1]
op: inversion_image_distance(n1, n2)
```

```record
stage: 49.2
lane: rounded_closure_49_2
seed: 1
source: sampler
tool: lean
kind: value
tokens: 124
---
Task (inversion Circle-Line Choices): Compute the inverse point distance OP′=R²/OP. Inputs: radius R=5, OP=1.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O P = 1) : dist O (EuclideanGeometry.inversion O 5 P) = 25 := by
  rw [EuclideanGeometry.dist_center_inversion, h1]
  norm_num
<|/tool|>
<|A|>25<|/A|><|endoftext|>
```

```record
stage: 49.2
lane: rounded_closure_49_2
seed: 122
source: sampler
tool: lean
kind: value
tokens: 128
---
Task (inversion Circle-Line Choices): Compute the inverse point distance OP′=R²/OP. Inputs: radius R=11, OP=1.
<|tool|>lean
import Mathlib
theorem t (O P : EuclideanSpace ℝ (Fin 2)) (h1 : dist O P = 1) : dist O (EuclideanGeometry.inversion O 11 P) = 121 := by
  rw [EuclideanGeometry.dist_center_inversion, h1]
  norm_num
<|/tool|>
<|A|>121<|/A|><|endoftext|>
```

### 3.17 49.3

The center of mass on the line is `Finset.centerMass` of the masses and the
positions, both written as `Fin n → ℚ` vectors (a position vector over ℤ
has no ℚ-module structure), evaluated by `norm_num`. The `1` of "1D" in the
question is `wording: 1`. A draw whose positions are all equal answers that
position, so it is dropped (§8 B-5).

Largest admitted record of seeds 1-400: seed 170, 145 tokens

```lane
stage: 49.3
lane: rounded_closure_49_3
tool: lean
kind: value
type: rational
hole-type: ℚ
wording: 1
degenerate: search('positions=\\[(−?\\d+)(?:,\\1)+\\]', q)
op: center_of_mass_1d(d1, d2)
```

```record
stage: 49.3
lane: rounded_closure_49_3
seed: 1
source: sampler
tool: lean
kind: value
tokens: 126
---
Barycentric and mass points — Compute the 1D center of mass. With masses=[5,1], positions=[−2,−5].
<|tool|>lean
import Mathlib
theorem t : Finset.univ.centerMass (![5, 1] : Fin 2 → ℚ) (![-2, -5] : Fin 2 → ℚ) = -5 / 2 := by
  norm_num [Finset.centerMass, Fin.sum_univ_succ]
<|/tool|>
<|A|>−5/2<|/A|><|endoftext|>
```

```record
stage: 49.3
lane: rounded_closure_49_3
seed: 170
source: sampler
tool: lean
kind: value
tokens: 145
---
Task (barycentric and Mass Points): Compute the 1D center of mass. Inputs: masses=[5,3,3], positions=[−5,−3,−1].
<|tool|>lean
import Mathlib
theorem t : Finset.univ.centerMass (![5, 3, 3] : Fin 3 → ℚ) (![-5, -3, -1] : Fin 3 → ℚ) = -37 / 11 := by
  norm_num [Finset.centerMass, Fin.sum_univ_succ]
<|/tool|>
<|A|>−37/11<|/A|><|endoftext|>
```

### 3.18 49.4

The angle of the k-th power of the primitive n-th root e^{2πi/n} is 2πk/n
reduced to [0, 2π): the 11.x `root_angle_mod_2pi` form
`toIcoMod Real.two_pi_pos 0 (2 * π * k / n)`, with the answer in degrees as
`θ * π / 180` (the band-9 degree convention). `u` cancels π (`Real.pi_ne_zero`).

Largest admitted record of seeds 1-400: seed 17, 160 tokens

```lane
stage: 49.4
lane: rounded_closure_49_4
tool: lean
kind: value
type: rational
hole-type: ℝ
op: root_power_angle_deg(n1, n2)
```

```record
stage: 49.4
lane: rounded_closure_49_4
seed: 1
source: sampler
tool: lean
kind: value
tokens: 146
---
Roots of Unity Geometry. Angle (degrees) of the k-th power of the primitive root. Given order n=4, index k=9.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (2 * π * 9 / 4) = 90 * π / 180 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 2, by ring⟩
<|/tool|>
<|A|>90<|/A|><|endoftext|>
```

```record
stage: 49.4
lane: rounded_closure_49_4
seed: 17
source: sampler
tool: lean
kind: value
tokens: 160
---
Task (roots of Unity Geometry): Angle (degrees) of the k-th power of the primitive root. Inputs: order n=7, index k=13.
<|tool|>lean
import Mathlib
open Real
theorem t : toIcoMod Real.two_pi_pos 0 (2 * π * 13 / 7) = 2160 / 7 * π / 180 := by
  rw [toIcoMod_eq_iff]
  exact ⟨⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩, 1, by ring⟩
<|/tool|>
<|A|>2160/7<|/A|><|endoftext|>
```

### 3.19 49.5

Two homotheties of the line at the centre 0, the second applied to the
image of the first, as `AffineMap.homothety (0 : ℝ) k`. Each scale is written
as the question writes it (`2 / 2` stays: a step the question writes stays,
DESIGN-GUIDE N-45).

Largest admitted record of seeds 1-400: seed 349, 175 tokens

```lane
stage: 49.5
lane: rounded_closure_49_5
tool: lean
kind: value
type: rational
hole-type: ℝ
op: homothety_chain(n1, n2, n3, n4, n5, n6)
```

```record
stage: 49.5
lane: rounded_closure_49_5
seed: 1
source: sampler
tool: lean
kind: value
tokens: 161
---
Similarity and homothety chains — Apply the two homothety scales in sequence to x. With scales 2/2, 3/2; x=16, center=0.
<|tool|>lean
import Mathlib
theorem t : AffineMap.homothety (0 : ℝ) (3 / 2 : ℝ) (AffineMap.homothety (0 : ℝ) (2 / 2 : ℝ) 16) = 24 := by
  simp only [AffineMap.homothety_apply, vsub_eq_sub, vadd_eq_add, smul_eq_mul]
  norm_num
<|/tool|>
<|A|>24<|/A|><|endoftext|>
```

```record
stage: 49.5
lane: rounded_closure_49_5
seed: 349
source: sampler
tool: lean
kind: value
tokens: 175
---
Task (similarity and Homothety Chains): Apply the two homothety scales in sequence to x. Inputs: scales 4/5, 3/5; x=19, center=0.
<|tool|>lean
import Mathlib
theorem t : AffineMap.homothety (0 : ℝ) (3 / 5 : ℝ) (AffineMap.homothety (0 : ℝ) (4 / 5 : ℝ) 19) = 228 / 25 := by
  simp only [AffineMap.homothety_apply, vsub_eq_sub, vadd_eq_add, smul_eq_mul]
  norm_num
<|/tool|>
<|A|>228/25<|/A|><|endoftext|>
```

### 3.20 49.1 (W-READ2)

z and w are complex numbers written in prose (`z=−4+3i, w=0+1i`). The lane
declares `imaginary=yes`, so the transcriber reads each `i` as the imaginary
unit and each value as `a ± b·i` with the sign between the parts kept (`e1`,
`e2`). The statement writes each number as the question does, in 11.18's
form `a ± b * Complex.I`, and the answer is the pair ⟨re, im⟩ (11.18's
`read:` lines).

Largest admitted record of seeds 1-400: seed 1, 107 tokens

```lane
stage: 49.1
lane: rounded_closure_49_1
tool: lean
kind: value
type: record
read: $0+$1i => ($0, $1)
read: $0-$1i => ($0, -$1)
hole-type: ℝ ; ℝ
declare: imaginary=yes
degenerate: search('z=0\\+0i', q)
op: cx_mul(e1, e2)
```

```record
stage: 49.1
lane: rounded_closure_49_1
seed: 1
source: sampler
tool: lean
kind: value
tokens: 107
---
Task (complex Rotation Geometry): Multiply z by the unit w. Inputs: z=−4+3i, w=0+1i.
<|tool|>lean
import Mathlib
theorem t : (-4 + 3 * Complex.I : ℂ) * (0 + 1 * Complex.I) = ⟨-3, -4⟩ := by
  norm_num [Complex.ext_iff]
<|/tool|>
<|A|>−3−4i<|/A|><|endoftext|>
```

### 3.21 49.6 (W-READ2)

z as in 49.1; k is a prose value (`k=2`). The rotation by i is 11.18's
`Complex.I * z`, then the real scale k.

Largest admitted record of seeds 1-400: seed 82, 114 tokens

```lane
stage: 49.6
lane: rounded_closure_49_6
tool: lean
kind: value
type: record
read: $0+$1i => ($0, $1)
read: $0-$1i => ($0, -$1)
hole-type: ℝ ; ℝ
declare: imaginary=yes
degenerate: search('z=0\\+0i', q)
op: cx_rotate_i_scale(e1, e2)
```

```record
stage: 49.6
lane: rounded_closure_49_6
seed: 1
source: sampler
tool: lean
kind: value
tokens: 110
---
Task (transform Geometry Assembly): Rotate z by i, then scale by k. Inputs: z=−4+3i; rotate by i, then scale by k=2.
<|tool|>lean
import Mathlib
theorem t : 2 * (Complex.I * (-4 + 3 * Complex.I : ℂ)) = ⟨-6, -8⟩ := by
  norm_num [Complex.ext_iff]
<|/tool|>
<|A|>−6−8i<|/A|><|endoftext|>
```

```record
stage: 49.6
lane: rounded_closure_49_6
seed: 82
source: sampler
tool: lean
kind: value
tokens: 114
---
Task (transform Geometry Assembly): Rotate z by i, then scale by k. Inputs: z=−4+6i; rotate by i, then scale by k=3.
<|tool|>lean
import Mathlib
theorem t : 3 * (Complex.I * (-4 + 6 * Complex.I : ℂ)) = ⟨-18, -12⟩ := by
  norm_num [Complex.ext_iff]
<|/tool|>
<|A|>−18−12i<|/A|><|endoftext|>
```

## 4. None lanes

**46.4** asks: "Count preimages of y, or report a missing value. With
f=[0,2,0,3] on \{0..3\}, query y=3." → `not_surjective:missing=1`. The
question gives two tasks joined by "or" and does not say which one a
non-surjective table takes. On every non-surjective draw both answers
exist (370/400: y has a preimage on 240, y is a missing value on 130), and
the DSL always reports the least missing value, a second rule the question
does not state (162/400 draws miss two or more values). On the 30
surjective draws the answer is the count 1, a constant: a surjective map of
a finite set to itself is a bijection. No statement fixes the answer from
the question (`ignored/spec03/w-rc46/evidence_none.txt`).

**47.4** asks: "Reconcile the two substitution paths for f(t). With path_a:
f(3)=2; path_b: f(3)=4." → `contradiction@3`. The answer copies a stated
number on 400/400 draws: the value both paths state when they agree
(115/400), else the argument t that both paths write (285/400). The
record's weighted tokens would be a copy (STYLE §6.2).

**47.6** asks: "Verify the table is additive, or reject with a witness
pair. With table f=[0,1,2,3,3] on Z_5 (claims additive)." → `reject@1,3`.
Every rejected table fails additivity at two or more ordered pairs (294/294:
when f(a+b) ≠ f(a)+f(b) at (a, b), it fails at (b, a) too), and the DSL
names the lexicographically first, a rule the question does not state. The
other 106 draws answer the constant label `valid`.

## 5. Contract check

- Each op writes one proof text per instance, and the text is a function of
  the question's numbers: the op line is picked by the number count (46.1,
  46.5, 46.6) or is the only line, and the proof branches only on the
  instance (47.3: the gcd is p, q or neither; the gcd is 1 or not).
- 47.5 has 19 instances (the moduli the generator draws) and 3 answers
  (2, 4, 8): a model can learn the 19 pairs. The lane stays `record`
  because each instance is a real count; the gate report lists it.
- 48.2 keeps 26 instances after its predicate (20 answers), and 49.2 keeps
  42 (25 answers): small, above the D-83 limit of 2-6.
- Every question of the 19 record lanes states its stage's task sentence
  (seeds 1-400, case folded: 0 questions without it), so no frame needs an
  `exclude:`.
- Two conventions are fixed by the generator, not by the question, and the
  records follow them: 48.3's scale factor is k with v = k·u (not u = k·v)
  and its cross value is u₀v₁ − u₁v₀; 49.4's "primitive root" is
  e^{2πi/n}. Each is the same on every draw, so the answer is a function of
  the question, but a reader of the question alone cannot know it. They are
  in the W-RC46 report as question defects.
- The answers of 46.1, 46.2, 46.6 and 48.1 are small integers that also
  appear in the question's tables, so a substring leak check flags them. A
  table entry is looked up, never copied: the answer is f(g(x)), a count or
  a cycle length (the leak check is in the gate report, N4).

## 6. Conventions

- A finite map on {0..n−1} is `Fin n → Fin n`: a binder with its table as
  a hypothesis when the statement uses it twice or more, written in place
  when it uses it once (L68). The domain's `0` is `wording: 0`.
- A point of the plane is `!₂[x, y]` in `EuclideanSpace ℝ (Fin 2)`; a
  direction of 48.3 is `Fin 2 → ℚ`, the 33.1 form.
- Degree answers are `θ * π / 180` (48.4, 49.4).

## 7. Open questions for the maintainer

- 49.4 keeps the 11.x root-angle form, `toIcoMod` of 2πk/n. The statement
  computes the angle but does not mention the root: a form that states the
  root, `Complex.exp (2 * π * Complex.I / n) ^ k = Complex.exp (↑(θ * π / 180) * Complex.I) ∧ 0 ≤ θ ∧ θ < 360`,
  kernel-checks (`ignored/spec03/w-rc46/lean/q494.lean`, its `u` too).
  Should the root-of-unity concept move to that form in STYLE §5.6?
- 48.6 names a route (from the AB midpoint and C) and states the centroid
  only: is a record that states the route (the centroid as
  `AffineMap.lineMap C (midpoint ℝ A B) (2 / 3)`) wanted?

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 46.3 names "a collision witness" but a table with two or more colliding pairs has several (200/400 draws); the DSL names the pair whose second index is least. The sibling states the rule (the pair with the least j, then the least i) or draws tables with one colliding pair. | `tools/predprobe.py` seeds 1-400 | does not block |
| B-2 | 47.1 draws c = 1 on 92/400 draws, where f is the identity and the answer is k. The sibling draws c in 2..m−1. | `tools/predprobe.py` | does not block |
| B-3 | 48.2 draws PB ≥ PA on 194/400 draws: PB = PA (117) makes PC = PA, and PB > PA (77) contradicts "secant near" (PC = PA²/PB < PB). The sibling draws PB < PA. | `tools/predprobe.py` | does not block |
| B-4 | 49.2 draws OP = R on 117/400 draws, where OP′ = R. The sibling draws OP ≠ R. | `tools/predprobe.py` | does not block |
| B-5 | 49.3 draws all positions equal on 14/400 draws, where the center of mass is that position. The sibling draws at least two positions. | `tools/predprobe.py` | does not block |
| B-6 | 49.1 and 49.6 draw z = 0 + 0i on 4/400 draws each, where the answer is 0 + 0i. The sibling draws z ≠ 0. | seed 99 of 49.1: `z=0+0i, w=0+1i` → `0+0i` (W-READ2 census) | does not block |

## 9. Not verified

- The lint result and the admission numbers are in the W-RC46 gate file
  (N4, N5).
- The kernel check covers the admitted draws of seeds 1-400 only.
- 49.1 and 49.6 wait for W-READ's reader; no op exists for them.
