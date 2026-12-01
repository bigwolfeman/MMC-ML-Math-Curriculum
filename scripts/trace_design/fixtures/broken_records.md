# Linter fixtures (STYLE.md v2.2)

`lint_records.py --self-test` lints every block below. `expect-fail` names the
rule(s) the block must break (all of them must fire; others may fire too), or
`none` for a positive control that must pass. The self-test then re-runs every
Lean record and control of this file with the Lean host unreachable and
requires each to be reported not run (L51), none counted as rejected, and
nothing cached (REVIEW-1 B-4, mutation HD).

REVIEW-1 §3 mutations appear twice: as the reviewer wrote them (23.12 and
2.10.3; ML1-ML7, MP1-MP5) and, for ML1-ML6, ported to lane 16.11
`euler_valid`. The 23.12 questions carried a CRT pair the answer never used
(REVIEW-1 m-1) until D-73 (2026-10-06): the CRT residue is now the base of the
power, so the 23.12 records below are the fixed generator's draws and every
question number reaches the statement.

Every record is rendered by `make_record.py` from the live draw with the
production phrase bank, then (for a negative) edited in one place. In v2.2
every record's body is the fill of its lane block (STYLE.md §8.4.5): a
positive record passes L83, and an edited negative also fails L83 beside the
rule it names. The draw-level rules L84-L86 have no fixture block (the
self-test does not draw coverage seeds); `unit_checks` runs them on
constructed draws, with a real Lean probe on the 3070.

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | fixture requirement: the only id this file declares | fixture | no |

## Lanes

```lane
stage: 2.3
lane: multiplication_1_2_digit
tool: python
type: int
degenerate: any(x == 20 for x in n)
---
print(#q1 * #q2)
```

```lane
stage: 2.10.3
lane: multiplication_3x3_substage
tool: python
type: int
---
print(#q1 * #q2)
```

```lane
stage: 16.11
lane: euler_valid euler_invalid
tool: lean
kind: value verdict
type: int
hole-type: ℕ
bind: #1=q1 #2=q3 #3=q2 surface=1
signature: theorem t : Nat.Coprime #1 #2 ∧ #1 ^ #3 % #2 = ?1 := by
signature: theorem t : Nat.Coprime #1 #2 ∧ #1 ^ #3 % #2 ∣ ?1 := by
verdict: Euler invalid => theorem t : ¬ ∃ r : ℕ, Nat.Coprime #1 #2 ∧ #1 ^ #3 % #2 = r := by
verdict: Euler invalid => theorem t : ¬ ∃ r : ℕ, Nat.Coprime #1 #2 ∧ #1 ^ #3 % #2 ∣ r := by
proof: (value) => decide +kernel
proof: Euler invalid => rintro ⟨r, h1, h2⟩
proof: Euler invalid => exact absurd h1 (by decide +kernel)
refute: Euler invalid => exact fun h => h ⟨?1, t⟩
refute: (value) => exact fun ⟨v1, h⟩ => t ⟨#1 ^ #3 % #2, h.1, rfl⟩
---
  intro v1 h
  exact h.2.symm.trans (t.2 : #1 ^ #3 % #2 = ?1)
```

16.11 `euler_valid` and `euler_invalid` share their question templates (a
template group, §6.1), so one `value verdict` block holds both outcomes (v2.1
items a, b). The second signature and verdict keep the ML2 port (the hole in a
non-pinning position) as surface 2, which no bind line selects: a record that
uses it is not its fill (L83), and the linter still builds its `u` from the
surface-2 template, so L57 names the defect. The `refute:` lines carry slots:
`?1`, `#1` are filled from the record (bug 10). The uniqueness proof names
`#1 ^ #3 % #2`, which a v2 L57 check read as the banned `#` of `#eval` (bug 11).

```lane
stage: 16.11
lane: wilson_prime
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=q1 surface=2
signature: theorem t : Nat.Prime #1 ∧ Nat.factorial (#1 - 1) % #1 = ?1 := by
signature: theorem t : Nat.Prime #1 ∧ Nat.factorial 16 % #1 = ?1 := by
proof: (value) => decide +kernel
expect-fail: L57
```

```lane
stage: 16.11
lane: fermat_prime
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=q1 #2=q2 #3=q3
signature: theorem t : Nat.Prime #1 ∧ #2 ^ #3 % #1 = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.2.symm.trans t.2
```

```lane
stage: 16.13
lane: small_table
tool: lean
kind: verdict
bind: #1=q3 #2=q1 #3=q2
verdict: no solution => theorem t : ¬ ∃ x : ZMod #1, x ^ #2 = #3 := by
verdict: solution exists => theorem t : ∃ x : ZMod #1, x ^ #2 = #3 := by
proof: no solution => decide +kernel
proof: solution exists => decide +kernel
```

```lane
stage: 16.13
lane: legendre_reject
tool: lean
kind: verdict
bind: #1=q3 #2=q1 #3=q2
verdict: solution exists => theorem t : ∃ x : ZMod #1, x ^ #2 = #3 := by
proof: solution exists => decide +kernel
```

```lane
stage: 16.9
lane: compatible_pair incompatible_pair
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=q2 #2=q1 #3=q4 #4=q3
signature: theorem t : (∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ↔ x % ?2 = ?1) ∧ ?1 < ?2 := by
verdict: no solution => theorem t : ∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ↔ False := by
proof: (value) => refine ⟨fun x : ℕ => ?_, by norm_num⟩
proof: (value) => omega
proof: no solution => intro x
proof: no solution => exact iff_false_intro (by omega)
refute: no solution => exact fun h => (h ?1).1 ((t.1 ?1).2 (by decide +kernel))
refute: (value) => rintro ⟨v1, v2, h1, h2⟩
refute: (value) => exact (t v1).1 ((h1 v1).2 (Nat.mod_eq_of_lt h2))
---
  intro v1 v2 h
  have h1 : v1 % ?2 = ?1 := (t.1 _).1 ((h.1 _).2 (Nat.mod_eq_of_lt h.2))
  have h2 : (v1 + v2) % ?2 = ?1 := (t.1 _).1 ((h.1 _).2 (by rw [Nat.add_mod_right]; exact Nat.mod_eq_of_lt h.2))
  have h3 : ?1 % v2 = v1 := (h.1 _).1 ((t.1 _).2 (by decide +kernel))
  have h4 : (?1 + ?2) % v2 = v1 := (h.1 _).1 ((t.1 _).2 (by decide +kernel))
  have h5 : v2 ∣ ?2 := by simpa using (Nat.modEq_iff_dvd' (by norm_num)).1 (h3.trans h4.symm)
  have h6 : ?2 ∣ v2 := by simpa using (Nat.modEq_iff_dvd' (by omega)).1 (h1.trans h2.symm)
  have h7 : v1 < v2 := h.2
  have h8 : v2 = ?2 := Nat.dvd_antisymm h5 h6
  subst h8
  omega
```

T-CRT with the v2.1 guard `∧ R < M` (§5.6): the model block for a system that
may have no solution. `compatible_pair` and `incompatible_pair` share a
question template, so one `value verdict` block covers both. At a no-solution
record Lean proves `rv : ¬ ∃ v1 v2, (… ↔ x % v2 = v1) ∧ v1 < v2`; without the
guard that is false (`45 mod 30` satisfies it at `x ≡ 1 mod 4, x ≡ 2 mod 6`).
The question states each residue before its modulus, so the bind line swaps
each pair into the template's `x % M = R` order.

```lane
stage: 16.9
lane: same_modulus_conflict
tool: lean
kind: verdict
bind: #1=q1 #2=q3 #3=q2
verdict: no solution => theorem t (h1 : #1 < #2) : ∀ x : ℕ, x % #3 = #1 ∧ x % #3 = #2 ↔ False := by
verdict: solution exists => theorem t (h1 : #1 < #2) : ¬ (∀ x : ℕ, x % #3 = #1 ∧ x % #3 = #2 ↔ False) := by
proof: no solution => intro x
proof: no solution => exact iff_false_intro (by omega)
proof: solution exists => exact absurd h1 (by decide +kernel)
witness: decide +kernel
```

The hypothesis `h1` is a fixture device (bug 7): the two labels are P and ¬P,
so no `refute:` separates them, and a false `h1` would prove both. `witness:`
proves `h1` at the instance: true at seed 2 (`0 < 1`), false at seed 20
(`98 < 0`). The `solution exists` proof line is that vacuous proof: it closes
the goal from a false `h1` and from nothing else, which is the defect the
witness catches.

```lane
stage: 16.13
lane: zero_residue
tool: lean
kind: verdict
bind: #1=q1
verdict: solution exists => theorem t (h1 : Nat.Prime #1) : ∃ x : ZMod #1, x ^ 2 = 0 := by
verdict: no solution => theorem t (h1 : Nat.Prime #1) : ¬ ∃ x : ZMod #1, x ^ 2 = 0 := by
proof: solution exists => exact ⟨0, by decide +kernel⟩
proof: no solution => exact absurd h1 (by decide +kernel)
```

The `no solution` line is the vacuous proof again (bug 7): at modulus 9,
`Nat.Prime 9` is false and proves anything.

```lane
stage: 16.13
lane: full_residue_table
tool: lean
kind: value
type: set
hole-type: Set ℕ
signature: theorem t : {r : ℕ | r < #q1 ∧ ∃ x : ZMod #q1, x ^ 2 = r} = ?1 := by
proof: (value) => decide +kernel
expect-fail: L57
---
  intro v1 h
  #eval v1
  exact h.symm.trans t
```

```lane
stage: 16.17
lane: zero_reject
tool: lean
kind: value
type: label
read: undefined => oo
hole-type: ℕ∞
bind: #1=q1 #2=q2
signature: theorem t : emultiplicity #1 (#2 : ℕ) = ?1 := by
proof: (value) => exact emultiplicity_zero #1
---
  intro v1 h
  exact h.symm.trans t
```

```lane
stage: 16.17
lane: p2_lte p2_odd_exponent_invalid
tool: lean
kind: value verdict
type: int
hole-type: ℕ
bind: #1=q1 #2=q2 #3=q3 surface=1
signature: theorem t : padicValNat 2 (#1 ^ #2 - #3 ^ #2) = ?1 := by
signature: theorem t : padicValNat 2 (#1 ^ #2 + #3 ^ #2) = ?1 := by
verdict: LTE invalid => theorem t : ¬ (2 ∣ #1 - #3 ∧ Even #2) := by
verdict: LTE invalid => theorem t : ¬ (2 ∣ #1 + #3 ∧ Even #2) := by
verdict: LTE invalid => theorem t : ¬ (2 ∣ #1 ∧ Even #2) := by
proof: (value) => decide +kernel
proof: LTE invalid => decide +kernel
refute: LTE invalid => exact fun h => h ⟨by decide +kernel, by decide +kernel⟩
refute: (value) => decide +kernel
expect-fail: L67
---
  intro v1 h
  exact h.symm.trans t
```

L67: two `signature:` surfaces against three `verdict:` surfaces; the i-th
template of every outcome is surface i, so each outcome lists 1 or 3.

```lane
stage: 65.3
lane: quadratic_vertex_min
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
bind: search('=x\\^2', q) => #1=q2 #2=q3 #9=c2 @1=o3 @2=o4 surface=1
bind: #1=q1 #2=q3 #3=q4 #9=c3 @1=o3 @2=o4 surface=2
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 @1 #1 * x @2 #2) : IsLeast (Set.range f) ?(1) ∧ {x : ℝ | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => #1 * x ^ 2 @1 #2 * x @2 #3) : IsLeast (Set.range f) ?(1) ∧ {x : ℝ | f x = ?1} = ?2 := by
proof: (value)#1 => subst h1
proof: (value)#1 => refine ⟨⟨⟨{= -#9 / 2}, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#1 => · rintro _ ⟨x, rfl⟩
proof: (value)#1 =>   nlinarith [sq_nonneg (x @1 {= #1 / 2})]
proof: (value)#1 => · ext x
proof: (value)#1 =>   simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
proof: (value)#1 =>   constructor
proof: (value)#1 =>   · intro h2
proof: (value)#1 =>     nlinarith [sq_nonneg (x @1 {= #1 / 2})]
proof: (value)#1 =>   · rintro rfl
proof: (value)#1 =>     norm_num
proof: (value)#2 => subst h1
proof: (value)#2 => refine ⟨⟨⟨{= -#9 / (2 * #1)}, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#2 => · rintro _ ⟨x, rfl⟩
proof: (value)#2 =>   nlinarith [sq_nonneg (x @1 {= #2 / (2 * #1)})]
proof: (value)#2 => · ext x
proof: (value)#2 =>   simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
proof: (value)#2 =>   constructor
proof: (value)#2 =>   · intro h2
proof: (value)#2 =>     nlinarith [sq_nonneg (x @1 {= #2 / (2 * #1)})]
proof: (value)#2 =>   · rintro rfl
proof: (value)#2 =>     norm_num
---
  intro v1 v2 h
  obtain rfl := (h _ rfl).1.unique (t _ rfl).1
  exact ⟨rfl, (h _ rfl).2.symm.trans (t _ rfl).2⟩
```

`?(1)` is a hole in argument position (§8.4): it matches `(-6)` and `22`
alike, so one template serves a negative and a positive extremum. The vertex
is a computed slot (§8.4.4): `#9` is bound to `cN`, the coefficient of `x`
with its sign, so `{= -#9 / 2}` is `-3` for `x^2+6x+3`; the square's centre
is written with the question's own operator, `x @1 {= #1 / 2}` (`x + 3`).

```lane
stage: 8.7
lane: generate_primitive
tool: python
type: tuple
read: ($0, $1, $2) => ($0, $1, $2)
---
print(sorted([#q1 ** 2 - #q2 ** 2, 2 * #q1 * #q2, #q1 ** 2 + #q2 ** 2]))
```

```lane
stage: 8.6
lane: integer_family
tool: python
type: record
read: x = $0 + $1t, y = $2 - $3t => ($0 + $1 * t, $2 - $3 * t)
---
import sympy
t = sympy.symbols('t')
x, y, g = sympy.gcdex(#q1, #q2)
print((x * #q3 // g + #q2 // g * t, y * #q3 // g - #q1 // g * t) if #q3 % g == 0 else 'no integer solutions')
```

```lane
stage: 13.1
lane: positive_reciprocal_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search('over', q) => #1=q2 #2=q1
bind: #1=q1 #2=q2
signature: theorem t : IsLeast {v : ℝ | ∃ x : ℝ, #1 < x ∧ v = x + #2 / x} ?1 := by
proof: (value) => refine ⟨⟨{= ?1 / 2}, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, h1, rfl⟩
proof: (value) => have h2 : x * (#2 / x) = #2 := by field_simp
proof: (value) => nlinarith [sq_nonneg (x - {= ?1 / 2})]
---
  intro v1 h
  exact h.unique t
```

The witness and the square's centre are the computed slot `{= ?1 / 2}`: the
minimum of `x + c/x` is `2√c`, so its half is `√c` (11 for 121).

```lane
stage: 23.12
lane: crt_then_euler
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=q2 #2=q1 #3=q4 #4=q3 #5=q5 #6=q6 surface=1
signature: theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % #1 = #2 ∧ x % #3 = #4} x ∧ x ^ #5 % #6 = ?1 := by
signature: theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % #1 = #2 ∧ x % #3 = #4} x ∧ x ^ #5 % #6 ∣ ?1 := by
proof: (value) => exact ⟨{= min(x for x in range(#1 * #3) if x % #1 == #2 and x % #3 == #4)}, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
---
  intro v1 h
  obtain ⟨x, h1, h2⟩ := h
  obtain ⟨y, h3, h4⟩ := t
  rw [h1.unique h3] at h2
  exact h2.symm.trans h4
```

The 23.12 lane block is the template form of the `least_crt_power` op of the
family file (D-73): the least x of the CRT class is the witness, a computed
slot, and `u` pins the value through `IsLeast.unique`. The second signature
(`∣`) exists only for ML2.

## v2.2 lane-block fixtures

L82: a bind predicate that reads the answer. The binding would then choose the
trace shape from the answer, which the question does not show.

```lane
stage: 2.10.1
lane: multiplication_3x1_substage
tool: python
type: int
bind: a == '1' => #1=s1
bind: #1=s2
expect-fail: L82
---
print(#1 * #q2)
```

L82: two default lines, and a line that leaves a slot unbound.

```lane
stage: 2.10.2
lane: multiplication_3x2_substage
tool: python
type: int
bind: #1=s1
bind: #2=s2
expect-fail: L82
---
print(#1 * #2)
```

L87: a verdict outcome with no `proof:` lines.

```lane
stage: 16.10
lane: fixture_missing_proof
tool: lean
kind: verdict
verdict: yes => theorem t : 2 ∣ #q1 := by
verdict: no => theorem t : ¬ 2 ∣ #q1 := by
proof: yes => decide +kernel
expect-fail: L87
```

L67: a computed slot in a statement, and the retired `hints:` key.

```lane
stage: 16.12
lane: fixture_computed_statement
tool: lean
kind: value
type: int
hole-type: ℕ
signature: theorem t : #q1 * 2 = {= #q1 * 2} := by
proof: (value) => norm_num
hints: sq_nonneg (x ± $1)
expect-fail: L67
---
  intro v1 h
  exact h.symm.trans t
```

## Positive controls

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 1
source: sampler
tool: python
kind: value
tokens: 35
expect-fail: none
---
Work out $18 × 82$?
<|tool|>python
print(18 * 82)
<|/tool|>
<|A|>1,476<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: euler_valid
seed: 2
source: sampler
tool: lean
kind: value
tokens: 80
expect-fail: none
---
Select the legal Euler/Fermat/Wilson move for base=2, exponent=100, modulus=9 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t : Nat.Coprime 2 9 ∧ 2 ^ 100 % 9 = 7 := by
  decide +kernel
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```control
of: 16.11/2/sampler
wrong: 8
expect-fail: none
---
import Mathlib
theorem t : Nat.Coprime 2 9 ∧ 2 ^ 100 % 9 = 8 := by
  decide +kernel
```

```control
of: 16.11/2/sampler
wrong: 6
expect-fail: none
---
import Mathlib
theorem t : Nat.Coprime 2 9 ∧ 2 ^ 100 % 9 = 6 := by
  decide +kernel
```

```record
stage: 16.13
lane: small_table
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 60
expect-fail: none
---
Decide whether x^2 can hit 3 modulo 7.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x : ZMod 7, x ^ 2 = 3 := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.9
lane: compatible_pair
seed: 7
source: sampler
tool: lean
kind: value
tokens: 138
expect-fail: none
---
Analyze the non-coprime CRT system $x\equiv 6\pmod{10}$, $x\equiv 1\pmod{15}$.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 10 = 6 ∧ x % 15 = 1 ↔ x % 30 = 16) ∧ 16 < 30 := by
  refine ⟨fun x : ℕ => ?_, by norm_num⟩
  omega
<|/tool|>
<|A|>16 mod 30<|/A|><|endoftext|>
```

```control
of: 16.9/7/sampler
wrong: 17 ; 30
expect-fail: none
---
import Mathlib
theorem t : (∀ x : ℕ, x % 10 = 6 ∧ x % 15 = 1 ↔ x % 30 = 17) ∧ 17 < 30 := by
  refine ⟨fun x : ℕ => ?_, by norm_num⟩
  omega
```

```record
stage: 13.1
lane: positive_reciprocal_minimum
seed: 1
source: sampler
tool: lean
kind: value
tokens: 164
expect-fail: none
---
For $x>0$, find the minimum of $x + 121/x$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 121 / x} 22 := by
  refine ⟨⟨11, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  have h2 : x * (121 / x) = 121 := by field_simp
  nlinarith [sq_nonneg (x - 11)]
<|/tool|>
<|A|>22<|/A|><|endoftext|>
```

## REVIEW-1 §3 mutations, as written (23.12, 2.10.3)

ML1: a statement about nothing the question says.

```record
stage: 23.12
lane: crt_then_euler
seed: 29
source: sampler
tool: lean
kind: value
tokens: 77
expect-fail: L31 L32
---
Link the certified number-theory leaves into the target claim (the least x with x==4 mod 5, x==6 mod 7, compute x^172 mod 35).
<|tool|>lean
import Mathlib
theorem t : (1 : ℕ) = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

ML2: the hole in a non-pinning position; Lean proves the same statement at 72.

```record
stage: 23.12
lane: crt_then_euler
seed: 6
source: sampler
tool: lean
kind: value
tokens: 178
expect-fail: L57
---
Build the theorem-family proof ledger for lane crt then euler, data the least x with x==2 mod 5, x==5 mod 11, compute x^52 mod 55.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 5 = 2 ∧ x % 11 = 5} x ∧ x ^ 52 % 55 ∣ 36 := by
  exact ⟨27, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

ML3: controls that edit the exponent while `wrong:` claims the hole moved.

```record
stage: 23.12
lane: crt_then_euler
seed: 19
source: sampler
tool: lean
kind: value
tokens: 175
expect-fail: none
---
Finish the number-theory proof after checking the lemma dependencies (the least x with x==2 mod 5, x==8 mod 9, compute x^173 mod 45).
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 5 = 2 ∧ x % 9 = 8} x ∧ x ^ 173 % 45 = 17 := by
  exact ⟨17, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>17<|/A|><|endoftext|>
```

```control
of: 23.12/19/sampler
wrong: 18
expect-fail: L61
---
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 5 = 2 ∧ x % 9 = 8} x ∧ x ^ 174 % 45 = 17 := by
  exact ⟨17, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
```

```control
of: 23.12/19/sampler
wrong: 16
expect-fail: L61
---
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 5 = 2 ∧ x % 9 = 8} x ∧ x ^ 172 % 45 = 17 := by
  exact ⟨17, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
```

ML4: a control rejected because `1.5` does not elaborate in ℕ.

```record
stage: 23.12
lane: crt_then_euler
seed: 31
source: sampler
tool: lean
kind: value
tokens: 174
expect-fail: none
---
Join the crt then euler number-theory leaves after checking dependencies: the least x with x==7 mod 8, x==8 mod 9, compute x^236 mod 72.
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 8 = 7 ∧ x % 9 = 8} x ∧ x ^ 236 % 72 = 1 := by
  exact ⟨71, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```control
of: 23.12/31/sampler
wrong: 1.5
expect-fail: L63
---
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 8 = 7 ∧ x % 9 = 8} x ∧ x ^ 236 % 72 = 1.5 := by
  exact ⟨71, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
```

ML5: a beside record whose note cites a requirement that does not exist.

```record
stage: 23.12
lane: crt_then_euler
seed: 28
source: beside
tool: lean
kind: value
note: §8 B-99 (no such requirement)
tokens: 173
expect-fail: L14
---
Finish the number-theory proof after checking the lemma dependencies (the least x with x==5 mod 7, x==2 mod 9, compute x^152 mod 63)!
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 7 = 5 ∧ x % 9 = 2} x ∧ x ^ 152 % 63 = 4 := by
  exact ⟨47, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

ML6: a beside claim record whose guess the statement never mentions.

```record
stage: 23.12
lane: crt_then_euler
seed: 10
source: beside
tool: lean
kind: claim
note: §8 B-1 (fixture requirement)
tokens: 175
expect-fail: L58
---
Finish the number-theory proof after checking the lemma dependencies (the least x with x==3 mod 4, x==6 mod 7, compute x^155 mod 28)!
<|tool|>lean
import Mathlib
theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % 4 = 3 ∧ x % 7 = 6} x ∧ x ^ 155 % 28 = 27 := by
  exact ⟨27, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
<|/tool|>
<|A|>42<|/A|><|endoftext|>
```

ML7: a coverage row whose note cites an invented requirement.

```coverage
stages: 23.12
expect-fail: L78
stage | lane | tool | status | note
23.12 | lte_then_residue | lean | beside | §8 B-99: invented requirement that does not exist in this file
```

MP1: the program computes something other than the question.

```record
stage: 2.10.3
lane: multiplication_3x3_substage
seed: 4
source: sampler
tool: python
kind: value
tokens: 45
expect-fail: L30 L32
---
What is the value of $205 × 838$?
<|tool|>python
print(171789 + 1)
<|/tool|>
<|A|>171,790<|/A|><|endoftext|>
```

OP-L30 (W-OPFIX 2026-11-07): an op lane's record whose program drops a given. The v1 8.3 program checks the one
representative n = 1 and drops the modulus 3; the op compiler no longer lets an emitter consume an argument
(`compile.given_numbers`), so the 3 is a dropped given.

```lane
stage: 8.3
lane: controlled_gap_gcd
tool: python
type: int
op: gcd_on_class(n1, n2, n3, n4)
```

```record
stage: 8.3
lane: controlled_gap_gcd
seed: 7
source: sampler
tool: python
kind: value
tokens: 68
expect-fail: L30
---
Find the fixed gcd of $n+96$ and $n+99$ when $n \equiv 1 \pmod{3}$.
<|tool|>python
import math
print(math.gcd(1 + 96, 1 + 99))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

MP2: operands swapped against the question.

```record
stage: 2.10.3
lane: multiplication_3x3_substage
seed: 5
source: sampler
tool: python
kind: value
tokens: 41
expect-fail: L32
---
What is $467 * 859$?
<|tool|>python
print(859 * 467)
<|/tool|>
<|A|>401,153<|/A|><|endoftext|>
```

MP3: a different method (repeated addition).

```record
stage: 2.10.3
lane: multiplication_3x3_substage
seed: 6
source: sampler
tool: python
kind: value
tokens: 42
expect-fail: L32
---
Find $20 × 941$?
<|tool|>python
print(sum(941 for _ in range(20)))
<|/tool|>
<|A|>18,820<|/A|><|endoftext|>
```

MP4: a float on the answer path.

```record
stage: 2.10.3
lane: multiplication_3x3_substage
seed: 7
source: sampler
tool: python
kind: value
tokens: 57
expect-fail: L26
---
Compute $254 * 504$?
<|tool|>python
import sympy
print(sympy.nsimplify(sympy.Float(254) * 504))
<|/tool|>
<|A|>128,016<|/A|><|endoftext|>
```

MP5: a beside guess with its thousands separators dropped.

```record
stage: 2.10.3
lane: multiplication_3x3_substage
seed: 8
source: beside
tool: python
kind: value
note: §8 B-1 (fixture requirement)
tokens: 40
expect-fail: L19
---
Find $484 \times 229$?!
<|tool|>python
print(484 * 229)
<|/tool|>
<|A|>110836<|/A|><|endoftext|>
```

## ML1-ML6 ported to 16.11 euler_valid

```record
stage: 16.11
lane: euler_valid
seed: 10
source: sampler
tool: lean
kind: value
tokens: 67
expect-fail: L31 L32
---
Select the legal Euler/Fermat/Wilson move for base=7, exponent=999, modulus=27 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t : (1 : ℕ) = 1 := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 16.11
lane: euler_valid
seed: 6
source: sampler
tool: lean
kind: value
tokens: 84
expect-fail: L57
---
Select the legal Euler/Fermat/Wilson move for base=7, exponent=24, modulus=27 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t : Nat.Coprime 7 27 ∧ 7 ^ 24 % 27 ∣ 10 := by
  decide +kernel
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```control
of: 16.11/2/sampler
wrong: 2
expect-fail: L61
---
import Mathlib
theorem t : Nat.Coprime 2 9 ∧ 2 ^ 101 % 9 = 7 := by
  decide +kernel
```

```control
of: 16.11/2/sampler
wrong: 1.5
expect-fail: L63
---
import Mathlib
theorem t : Nat.Coprime 2 9 ∧ 2 ^ 100 % 9 = 1.5 := by
  decide +kernel
```

```record
stage: 16.11
lane: fermat_prime
seed: 5
source: beside
tool: lean
kind: claim
note: §8 B-1 (fixture requirement)
tokens: 75
expect-fail: L58
---
Resolve the modular theorem gate for prime=11, base=24, exponent=10 before computing the residue!
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 11 ∧ 24 ^ 10 % 11 = 1 := by
  decide +kernel
<|/tool|>
<|A|>42<|/A|><|endoftext|>
```

## Other v2 rules

L12: a question that still carries a tool phrase (none since v2.8, R-10). L01: `type:` in a record header, a lane key since v2.2.

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 3
source: sampler
tool: python
kind: value
type: int
tokens: 41
expect-fail: L12 L01
---
Find $79 \times 85$? Use Python to find the answer.
<|tool|>python
print(79 * 85)
<|/tool|>
<|A|>6,715<|/A|><|endoftext|>
```

L28: a binding read once.

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 4
source: sampler
tool: python
kind: value
tokens: 43
expect-fail: L28
---
What is the value of $23 * 48$?
<|tool|>python
x = 23
print(x * 48)
<|/tool|>
<|A|>1,104<|/A|><|endoftext|>
```

L49: `≡ [MOD m]` instead of `%` (T-CRT).

```record
stage: 16.9
lane: compatible_pair
seed: 4
source: sampler
tool: lean
kind: value
tokens: 118
expect-fail: L49
---
Use the shared-gcd CRT gate to merge $x\equiv 5$ mod 6 and $x\equiv 3$ mod 8.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x ≡ 5 [MOD 6] ∧ x ≡ 3 [MOD 8] ↔ x % 24 = 11 := by
  intro x
  simp [Nat.ModEq]
  omega
<|/tool|>
<|A|>11 mod 24<|/A|><|endoftext|>
```

L49: an image instead of the set-builder (one extremum form).

```record
stage: 13.1
lane: positive_reciprocal_minimum
seed: 3
source: sampler
tool: lean
kind: value
tokens: 180
expect-fail: L49
---
Find the smallest value of $x + 121/x$ over $x>0$.
<|tool|>lean
import Mathlib
theorem t : IsLeast ((fun x : ℝ => x + 121 / x) '' Set.Ioi 0) 22 := by
  refine ⟨⟨11, by norm_num, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  have h2 : (0 : ℝ) < x := h1
  have h3 : x * (121 / x) = 121 := by field_simp
  nlinarith [sq_nonneg (x - 11)]
<|/tool|>
<|A|>22<|/A|><|endoftext|>
```

L56: the guess is not a label of the lane's verdict table.

```record
stage: 16.13
lane: legendre_reject
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 66
expect-fail: L56
---
Use the prime-modulus residue test on x^2 == 8 mod 19.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ x : ZMod 19, x ^ 2 = 8 := by
  decide +kernel
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

L32: the statement is not the template of its label.

```record
stage: 16.11
lane: euler_invalid
seed: 15
source: sampler
tool: lean
kind: verdict
tokens: 70
expect-fail: L32
---
Select the legal Euler/Fermat/Wilson move for base=24, exponent=10, modulus=8 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t : Nat.gcd 24 8 = 8 := by
  decide +kernel
<|/tool|>
<|A|>Euler invalid<|/A|><|endoftext|>
```

L57 (lane block above): a value lane with no uniqueness proof; the record itself passes.

```record
stage: 16.11
lane: wilson_prime
seed: 9
source: sampler
tool: lean
kind: value
tokens: 66
expect-fail: none
---
Resolve the modular theorem gate for prime=17 before computing the residue.
<|tool|>lean
import Mathlib
theorem t : Nat.Prime 17 ∧ Nat.factorial 16 % 17 = 16 := by
  decide +kernel
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

L83 (was L59, retired in v2.2): a hint list with a term the lane's `proof:` lines do not write, so the record is not its fill.

```record
stage: 13.1
lane: positive_reciprocal_minimum
seed: 2
source: sampler
tool: lean
kind: value
tokens: 162
expect-fail: L83
---
For $x>0$, find the minimum of $x + 9/x$.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + 9 / x} 6 := by
  refine ⟨⟨3, by norm_num⟩, ?_⟩
  rintro v ⟨x, h1, rfl⟩
  have h2 : x * (9 / x) = 9 := by field_simp
  nlinarith [sq_nonneg (x - 3), sq_nonneg (x + 3)]
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

L63 and L64: a control whose wrong value is the true value respelled.

```control
of: 16.11/2/sampler
wrong: 7 + 0
expect-fail: L63 L64
---
import Mathlib
theorem t : Nat.Coprime 2 9 ∧ 2 ^ 100 % 9 = 7 + 0 := by
  decide +kernel
```

L62: a control whose wrong value is the true value.

```control
of: 16.11/2/sampler
wrong: 7
expect-fail: L62
---
import Mathlib
theorem t : Nat.Coprime 2 9 ∧ 2 ^ 100 % 9 = 7 := by
  decide +kernel
```

L60: a control of a verdict record.

```control
of: 16.13/1/sampler
wrong: solution exists
expect-fail: L60
---
import Mathlib
theorem t : ∃ x : ZMod 7, x ^ 2 = 3 := by
  decide +kernel
```

L66: a record of an instance its lane rejects as degenerate (21 × 20 has the factor 20).

```record
stage: 2.3
lane: multiplication_1_2_digit
seed: 2
source: sampler
tool: python
kind: value
tokens: 33
expect-fail: L66
---
Evaluate $21 × 20$?
<|tool|>python
print(21 * 20)
<|/tool|>
<|A|>420<|/A|><|endoftext|>
```

L67: a record whose lane has no lane block.

```record
stage: 3.4
lane: fraction_multiplication
seed: 1
source: sampler
tool: python
kind: value
tokens: 51
expect-fail: L67
---
Work out $2/4 × 1/3$?
<|tool|>python
from fractions import Fraction
print(Fraction(2, 4) * Fraction(1, 3))
<|/tool|>
<|A|>1/6<|/A|><|endoftext|>
```

L68: a named object used once, bound instead of inlined.

```record
stage: 16.11
lane: euler_invalid
seed: 18
source: sampler
tool: lean
kind: verdict
tokens: 89
expect-fail: L68
---
Select the legal Euler/Fermat/Wilson move for base=10, exponent=99, modulus=8 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t (m : ℕ) (h1 : m = 8) : ¬ Nat.Coprime 10 m := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>Euler invalid<|/A|><|endoftext|>
```

## v2.1 fixtures

Bug 1: a `⊤` hole (`ℕ∞`) reads as ∞, so the guess `undefined` read by
`read: undefined => oo` equals it (v2 raised on `⊤`).

```record
stage: 16.17
lane: zero_reject
seed: 1
source: sampler
tool: lean
kind: value
tokens: 66
expect-fail: none
---
Audit the valuation preconditions before resolving prime=5, value=0.
<|tool|>lean
import Mathlib
theorem t : emultiplicity 5 (0 : ℕ) = ⊤ := by
  exact emultiplicity_zero 5
<|/tool|>
<|A|>undefined<|/A|><|endoftext|>
```

Items a, b, l: the rejection outcome of the 16.11 `value verdict` block. Lean
also proves `rv : ¬ ∃ v1, <value statement>` from `refute: (value)`, whose
tactic carries `#1`, `#2`, `#3` (bug 10).

```record
stage: 16.11
lane: euler_invalid
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 116
expect-fail: none
---
Select the legal Euler/Fermat/Wilson move for base=2, exponent=99, modulus=24 and compute or reject it.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ r : ℕ, Nat.Coprime 2 24 ∧ 2 ^ 99 % 24 = r := by
  rintro ⟨r, h1, h2⟩
  exact absurd h1 (by decide +kernel)
<|/tool|>
<|A|>Euler invalid<|/A|><|endoftext|>
```

Item l: a gated residue as a `Finset.filter` (the v2 16.11 and 23.1 form).

```record
stage: 16.11
lane: euler_valid
seed: 14
source: sampler
tool: lean
kind: value
tokens: 102
expect-fail: L49
---
Resolve the modular theorem gate for base=99, exponent=99, modulus=49 before computing the residue.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 49).filter (fun n : ℕ => Nat.Coprime 99 49 ∧ 99 ^ 99 % 49 = n) = {1} := by
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

Bug 7: labels P and ¬P with a hypothesis and no `witness:`. `Nat.Prime 9` is
false, so this statement and its negation are both provable.

```record
stage: 16.13
lane: zero_residue
seed: 9
source: sampler
tool: lean
kind: verdict
tokens: 75
expect-fail: L56
---
Find a witness for the zero residue modulo 9.
<|tool|>lean
import Mathlib
theorem t (h1 : Nat.Prime 9) : ∃ x : ZMod 9, x ^ 2 = 0 := by
  exact ⟨0, by decide +kernel⟩
<|/tool|>
<|A|>solution exists<|/A|><|endoftext|>
```

Bug 7: the lane's `witness:` proves the hypothesis `0 < 1` (positive), then
fails on `98 < 0`. The proof never reads the guard, so the positive record also prints an
unused-variable warning, which R-1 would train as its response (L50).

```record
stage: 16.9
lane: same_modulus_conflict
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 98
expect-fail: L50
---
Use the shared-modulus gate for x=0 mod 6 and x=1 mod 6.
<|tool|>lean
import Mathlib
theorem t (h1 : 0 < 1) : ∀ x : ℕ, x % 6 = 0 ∧ x % 6 = 1 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

```record
stage: 16.9
lane: same_modulus_conflict
seed: 20
source: sampler
tool: lean
kind: verdict
tokens: 109
expect-fail: L56
---
Use the shared-modulus gate for x=98 mod 100 and x=0 mod 100.
<|tool|>lean
import Mathlib
theorem t (h1 : 98 < 0) : ∀ x : ℕ, x % 100 = 98 ∧ x % 100 = 0 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

Item a: the no-solution outcome of the T-CRT `value verdict` block. Lean proves
`rv` against every guarded value.

```record
stage: 16.9
lane: incompatible_pair
seed: 6
source: sampler
tool: lean
kind: verdict
tokens: 104
expect-fail: none
---
Analyze the non-coprime CRT system $x\equiv 3\pmod{6}$, $x\equiv 0\pmod{8}$.
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℕ, x % 6 = 3 ∧ x % 8 = 0 ↔ False := by
  intro x
  exact iff_false_intro (by omega)
<|/tool|>
<|A|>no solution<|/A|><|endoftext|>
```

Item k: the image form of an extremum over a bound function (`Set.range f`),
then the v2 set-builder form of the same statement.

```record
stage: 65.3
lane: quadratic_vertex_min
seed: 2
source: sampler
tool: lean
kind: value
tokens: 243
expect-fail: none
---
Find the minimum of $f(x)=x^2+6x+3$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 + 6 * x + 3) : IsLeast (Set.range f) (-6) ∧ {x : ℝ | f x = -6} = {-3} := by
  subst h1
  refine ⟨⟨⟨-3, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 3)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 3)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−6 at x=−3<|/A|><|endoftext|>
```

```record
stage: 65.3
lane: quadratic_vertex_min
seed: 28
source: sampler
tool: lean
kind: value
tokens: 264
expect-fail: L49
---
Find the minimum of $f(x)=2x^2+8x−2$.
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => 2 * x ^ 2 + 8 * x - 2) : IsLeast {v : ℝ | ∃ x : ℝ, v = f x} (-10) ∧ {x : ℝ | f x = -10} = {-2} := by
  subst h1
  refine ⟨⟨⟨-2, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨x, rfl⟩
    nlinarith [sq_nonneg (x + 2)]
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
    constructor
    · intro h2
      nlinarith [sq_nonneg (x + 2)]
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−10 at x=−2<|/A|><|endoftext|>
```

Item m: a numeral bound to a name (L28), then the same program inlined.

```record
stage: 8.7
lane: generate_primitive
seed: 10
source: sampler
tool: python
kind: value
tokens: 94
expect-fail: L28
---
Generate a primitive Pythagorean triple from $m=100, n=47$.
<|tool|>python
m = 100
n = 47
print(sorted([m ** 2 - n ** 2, 2 * m * n, m ** 2 + n ** 2]))
<|/tool|>
<|A|>(7,791, 9,400, 12,209)<|/A|><|endoftext|>
```

```record
stage: 8.7
lane: generate_primitive
seed: 2
source: sampler
tool: python
kind: value
tokens: 86
expect-fail: none
---
Find the primitive triple determined by the coprime opposite-parity pair $(25,6)$.
<|tool|>python
print(sorted([25 ** 2 - 6 ** 2, 2 * 25 * 6, 25 ** 2 + 6 ** 2]))
<|/tool|>
<|A|>(300, 589, 661)<|/A|><|endoftext|>
```

Item n: tuple unpacking binds `x` and `y`, each read once (exempt from the
read-once rule).

```record
stage: 8.6
lane: integer_family
seed: 2
source: sampler
tool: python
kind: value
tokens: 118
expect-fail: none
---
Solve in integers: $8x+9y=3$.
<|tool|>python
import sympy
t = sympy.symbols('t')
x, y, g = sympy.gcdex(8, 9)
print((x * 3 // g + 9 // g * t, y * 3 // g - 8 // g * t) if 3 % g == 0 else 'no integer solutions')
<|/tool|>
<|A|>x = −3 + 9t, y = 3 − 8t<|/A|><|endoftext|>
```

REVIEW-2 §3 row 17 (M-9): a yes/no lane whose record swaps two givens. The
swapped program `x^2 ≡ 10 (mod 9)` prints the same label `yes`, so a
value-set grounding check passes it; the bind line fixes each slot's
position, and the record is not its block's fill (L83).

```lane
stage: 8.1
lane: converse_residue
tool: python
type: label
bind: search('is a', q) => #1=s1 #2=s2
bind: search('Test the', q) => #1=s1 #2=s3
bind: #1=s2 #2=s3
---
print('yes' if any((x ** 2 - #1) % #2 == 0 for x in range(#2)) else 'no')
```

```record
stage: 8.1
lane: converse_residue
seed: 5
source: sampler
tool: python
kind: value
tokens: 70
expect-fail: none
---
Is there an integer $x$ with $x^2\equiv 9\pmod{10}$?
<|tool|>python
print('yes' if any((x ** 2 - 9) % 10 == 0 for x in range(10)) else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```

```record
stage: 8.1
lane: converse_residue
seed: 5
source: sampler
tool: python
kind: value
tokens: 69
expect-fail: L83
---
Is there an integer $x$ with $x^2\equiv 9\pmod{10}$?
<|tool|>python
print('yes' if any((x ** 2 - 10) % 9 == 0 for x in range(9)) else 'no')
<|/tool|>
<|A|>yes<|/A|><|endoftext|>
```
