# Lean template lanes of bands 24-27 before Spec 03 T-606 (fixture)

The lane blocks below are the template lanes (`signature:`/`proof:`/`bind:`) that S3-LQ replaced with op lanes on
2026-10-01, copied from `git show 3c282ab:<file>`. `test_lean_builders.py`, `test_lean_recipes.py` and
`test_lean_op_checks.py` compare the builders and recipes with these fills, as they did before the migration;
`lean_templates.family()` puts them in place of the op lanes. Do not edit: a change here is a change to the
reference, not to the corpus.

<!-- core-wide-siblings.md:268 -->
```lane
stage: 24.17
lane: core
tool: lean
kind: claim
type: record
read: $0 ∣ n^2 => $0
hole-type: ℤ
signature: theorem t (n : ℤ) (h1 : #q1 ∣ n) : #q1 ^ 2 ∣ n ^ 2 := by
proof: (claim) => have h2 : (#q1 : ℤ) ^ 2 = ?1 := by norm_num
proof: (claim) => rw [h2]
proof: (claim) => exact h2 ▸ pow_dvd_pow_of_dvd h1 2
witness: exact ⟨0, dvd_zero #q1⟩
```

<!-- core-wide-siblings.md:326 -->
```lane
stage: 24.18
lane: core
tool: lean
kind: claim
type: record
read: n^2 = $0·m^2 => $0
hole-type: ℤ
signature: theorem t (n : ℤ) (h1 : #q1 ∣ n) : #q1 ^ 2 ∣ n ^ 2 := by
proof: (claim) => obtain ⟨m, h2⟩ := h1
proof: (claim) => have h3 : n ^ 2 = ?1 * m ^ 2 := by rw [h2]; ring
proof: (claim) => exact ⟨m ^ 2, by rw [h3]; norm_num⟩
witness: exact ⟨0, dvd_zero #q1⟩
```

<!-- core-wide-siblings.md:384 -->
```lane
stage: 24.19
lane: core
tool: lean
kind: value
type: record
read: $0ab => $0
hole-type: ℤ
signature: theorem t (a b : ℤ) : (a + #q1 * b) ^ 2 - (a - #q1 * b) ^ 2 = ?1 * a * b := by
proof: (value) => ring
---
  intro v1 h
  have h1 := h 1 1
  norm_num at h1
  linarith
```

<!-- core-wide-siblings.md:440 -->
```lane
stage: 24.20
lane: core
tool: lean
kind: claim
type: record
read: n^2 ≥ $0, n^3 ≥ $1 => ($0, $1)
hole-type: ℤ ; ℤ
signature: theorem t (n : ℤ) (h1 : n ≥ #q1) : n ^ 2 ≥ #q1 ^ 2 ∧ n ^ 3 ≥ #q1 ^ 3 := by
proof: (claim) => have h2 : (#q1 : ℤ) ^ 2 = ?1 := by norm_num
proof: (claim) => have h3 : (#q1 : ℤ) ^ 3 = ?2 := by norm_num
proof: (claim) => rw [h2, h3]
proof: (claim) => have h4 : n ^ 2 ≥ ?1 := by nlinarith
proof: (claim) => exact ⟨h4, by nlinarith⟩
witness: exact ⟨#q1, le_refl #q1⟩
```

<!-- core-wide-siblings.md:504 -->
```lane
stage: 24.21
lane: core
tool: lean
kind: claim
type: label
bind: search('n[*^]', q) => #1=q1 surface=1
bind: search('m[*^]', q) => #1=q1 surface=2
bind: search('x[*^]', q) => #1=q1 surface=3
bind: search('t[*^]', q) => #1=q1 surface=4
bind: search('k[*^]', q) => #1=q1 surface=5
bind: search('y[*^]', q) => #1=q1 surface=6
signature: theorem t : ∀ n : ℤ, n ^ #1 ≥ 0 := by
signature: theorem t : ∀ m : ℤ, m ^ #1 ≥ 0 := by
signature: theorem t : ∀ x : ℤ, x ^ #1 ≥ 0 := by
signature: theorem t : ∀ t : ℤ, t ^ #1 ≥ 0 := by
signature: theorem t : ∀ k : ℤ, k ^ #1 ≥ 0 := by
signature: theorem t : ∀ y : ℤ, y ^ #1 ≥ 0 := by
proof: (claim)#1 => intro n
proof: (claim)#1 => have h1 : (#1 : ℕ) = {= #1 // 2} + {= #1 // 2} := by decide +kernel
proof: (claim)#1 => exact Even.pow_nonneg ⟨{= #1 // 2}, h1⟩ n
proof: (claim)#2 => intro m
proof: (claim)#2 => have h1 : (#1 : ℕ) = {= #1 // 2} + {= #1 // 2} := by decide +kernel
proof: (claim)#2 => exact Even.pow_nonneg ⟨{= #1 // 2}, h1⟩ m
proof: (claim)#3 => intro x
proof: (claim)#3 => have h1 : (#1 : ℕ) = {= #1 // 2} + {= #1 // 2} := by decide +kernel
proof: (claim)#3 => exact Even.pow_nonneg ⟨{= #1 // 2}, h1⟩ x
proof: (claim)#4 => intro t
proof: (claim)#4 => have h1 : (#1 : ℕ) = {= #1 // 2} + {= #1 // 2} := by decide +kernel
proof: (claim)#4 => exact Even.pow_nonneg ⟨{= #1 // 2}, h1⟩ t
proof: (claim)#5 => intro k
proof: (claim)#5 => have h1 : (#1 : ℕ) = {= #1 // 2} + {= #1 // 2} := by decide +kernel
proof: (claim)#5 => exact Even.pow_nonneg ⟨{= #1 // 2}, h1⟩ k
proof: (claim)#6 => intro y
proof: (claim)#6 => have h1 : (#1 : ℕ) = {= #1 // 2} + {= #1 // 2} := by decide +kernel
proof: (claim)#6 => exact Even.pow_nonneg ⟨{= #1 // 2}, h1⟩ y
```

<!-- core-wide-siblings.md:585 -->
```lane
stage: 25.17
lane: core
tool: lean
kind: claim
type: label
bind: search('≡ 0', q) => #1=q4
bind: #1=q3
signature: theorem t (n : ℤ) : (n ^ 2 + 1) % #1 ≠ 0 := by
proof: (claim) => have h1 : 0 ≤ n % #1 := Int.emod_nonneg n (by norm_num)
proof: (claim) => have h2 : n % #1 < #1 := Int.emod_lt_of_pos n (by norm_num)
proof: (claim) => have h3 : (n ^ 2 + 1) % #1 = ((n % #1) ^ 2 + 1) % #1 := by simp [pow_two, Int.add_emod, Int.mul_emod]
proof: (claim) => rw [h3]
proof: (claim) => generalize n % #1 = r at h1 h2 ⊢
proof: (claim) => interval_cases r <;> norm_num
```

<!-- core-wide-siblings.md:651 -->
```lane
stage: 25.18
lane: core
tool: lean
kind: claim
type: label
bind: search('≡', q) => #1=q3 #2=q2
bind: search('is not a square residue', q) => #1=q2 #2=q1
bind: #1=q2 #2=q3
signature: theorem t (x : ℤ) : x ^ 2 % #1 ≠ #2 := by
proof: (claim) => apply Classical.byContradiction
proof: (claim) => intro h1
proof: (claim) => have h2 : x ^ 2 % #1 = #2 := not_not.1 h1
proof: (claim) => have h3 : 0 ≤ x % #1 := Int.emod_nonneg x (by norm_num)
proof: (claim) => have h4 : x % #1 < #1 := Int.emod_lt_of_pos x (by norm_num)
proof: (claim) => have h5 : x ^ 2 % #1 = (x % #1) ^ 2 % #1 := by simp [pow_two, Int.mul_emod]
proof: (claim) => rw [h5] at h2
proof: (claim) => generalize x % #1 = r at h2 h3 h4
proof: (claim) => interval_cases r <;> norm_num at h2
```

<!-- core-wide-siblings.md:727 -->
```lane
stage: 25.19
lane: core
tool: lean
kind: claim
type: label
bind: search('2 divides', q) => #1=q2
bind: #1=q1
signature: theorem t (n : ℤ) : 2 ∣ n * (n + #1) := by
proof: (claim) => have h1 : n % 2 = 0 ∨ n % 2 = 1 := by omega
proof: (claim) => rcases h1 with h2 | h2 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h2]
```

<!-- core-wide-siblings.md:781 -->
```lane
stage: 25.20
lane: core
tool: lean
kind: claim
type: label
bind: search('≡|divisible', q) => #1=q3 #2=q2
bind: search('remainder', q) => #1=q2 #2=q1
bind: search('List the squares', q) => #1=q1 #2=q4
bind: #1=q2 #2=q3
signature: theorem t (x : ℤ) : x ^ 2 % #1 ≠ #2 := by
proof: (claim) => have h1 : 0 ≤ x % #1 := Int.emod_nonneg x (by norm_num)
proof: (claim) => have h2 : x % #1 < #1 := Int.emod_lt_of_pos x (by norm_num)
proof: (claim) => have h3 : x ^ 2 % #1 = (x % #1) ^ 2 % #1 := by simp [pow_two, Int.mul_emod]
proof: (claim) => rw [h3]
proof: (claim) => generalize x % #1 = r at h1 h2 ⊢
proof: (claim) => interval_cases r <;> norm_num
```

<!-- core-wide-siblings.md:849 -->
```lane
stage: 26.17
lane: core
tool: lean
kind: claim
type: label
wording: 0
bind: search('Σ', q) => #1=q3
bind: #1=q1
signature: theorem t : ∀ n : ℕ, ∑ i ∈ Finset.range n, #1 * (2 * i + 1) = #1 * n ^ 2 := by
proof: (claim) => intro n
proof: (claim) => induction n using Nat.strong_induction_on with
proof: (claim) => | _ n ih =>
proof: (claim) =>   rcases n with _ | k
proof: (claim) =>   · simp
proof: (claim) =>   · rw [Finset.sum_range_succ, ih k (Nat.lt_succ_self k)]; ring
```

<!-- halfdrop-siblings-hd-a.md:163 -->
```lane
stage: 25.21
lane: vieta_root_flip
tool: lean
kind: value
type: int
hole-type: ℤ
bind: search('^\\(a, b\\)|^Assume', q) and search('root in a', q) => #1=q1 #2=q2 #3=q6 surface=1
bind: search('^\\(a, b\\)|^Assume', q) => #1=q1 #2=q2 #3=q6 surface=2
bind: search('root in a', q) => #1=q5 #2=q6 #3=q4 surface=1
bind: #1=q5 #2=q6 #3=q4 surface=2
signature: theorem t : {a : ℤ | a ≠ #1 ∧ a ^ 2 + #2 ^ 2 = #3 * (a * #2 + 1)} = {?1} := by
signature: theorem t : {b : ℤ | b ≠ #2 ∧ #1 ^ 2 + b ^ 2 = #3 * (#1 * b + 1)} = {?1} := by
proof: (value)#1 => ext a
proof: (value)#1 => simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
proof: (value)#1 => constructor
proof: (value)#1 => · rintro ⟨h1, h2⟩
proof: (value)#1 =>   have h3 : (a - ?1) * (a - #1) = 0 := by linear_combination h2
proof: (value)#1 =>   rcases mul_eq_zero.1 h3 with h4 | h4
proof: (value)#1 =>   · linarith
proof: (value)#1 =>   · exact absurd (by linarith) h1
proof: (value)#1 => · rintro rfl
proof: (value)#1 =>   decide +kernel
proof: (value)#2 => ext b
proof: (value)#2 => simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
proof: (value)#2 => constructor
proof: (value)#2 => · rintro ⟨h1, h2⟩
proof: (value)#2 =>   have h3 : (b - ?1) * (b - #2) = 0 := by linear_combination h2
proof: (value)#2 =>   rcases mul_eq_zero.1 h3 with h4 | h4
proof: (value)#2 =>   · linarith
proof: (value)#2 =>   · exact absurd (by linarith) h1
proof: (value)#2 => · rintro rfl
proof: (value)#2 =>   decide +kernel
---
  intro v1 h
  exact Set.singleton_eq_singleton_iff.1 (h.symm.trans t)
```

<!-- halfdrop-siblings-hd-a.md:314 -->
```lane
stage: 25.22
lane: euclid_witness
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('\\[\\d+, \\d+\\]', q) => #1=q1 #2=q2 surface=1
bind: search('\\[\\d+, \\d+, \\d+\\]', q) => #1=q1 #2=q2 #3=q3 surface=2
bind: #1=q1 #2=q2 #3=q3 #4=q4 surface=3
signature: theorem t : #1 * #2 + 1 = ?1 ∧ ∀ p ∈ ({#1, #2} : Finset ℕ), ?1 % p = 1 := by
signature: theorem t : #1 * #2 * #3 + 1 = ?1 ∧ ∀ p ∈ ({#1, #2, #3} : Finset ℕ), ?1 % p = 1 := by
signature: theorem t : #1 * #2 * #3 * #4 + 1 = ?1 ∧ ∀ p ∈ ({#1, #2, #3, #4} : Finset ℕ), ?1 % p = 1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.1.symm.trans t.1
```

<!-- halfdrop-siblings-hd-b.md:183 -->
```lane
stage: 24.22
lane: square_nonneg_bound
tool: lean
kind: value
type: record
read: $0 ≥ $1 => ($0, $1)
hole-type: ℝ ; ℝ
wording: 0
signature: theorem t : (#q1 : ℝ) ^ 2 + #q2 ^ 2 = ?1 ∧ (2 : ℝ) * #q1 * #q2 = ?2 ∧ (2 : ℝ) * #q1 * #q2 ≤ #q1 ^ 2 + #q2 ^ 2 := by
proof: (value) => norm_num
---
  intro v1 v2 h
  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1⟩
```

<!-- halfdrop-siblings-hd-b.md:240 -->
```lane
stage: 24.23
lane: exists_witness_value
tool: lean
kind: value
type: int
hole-type: ℕ
signature: theorem t : #q3 ^ 2 + #q3 + #q2 = ?1 ∧ ∃ n : ℕ, 1 < n ^ 2 + n + #q2 ∧ ¬ Nat.Prime (n ^ 2 + n + #q2) := by
proof: (value) => refine ⟨by decide +kernel, #q3, by decide +kernel, ?_⟩
proof: (value) => have h1 : #q3 ^ 2 + #q3 + #q2 = #q2 * {= (#q3 * #q3 + #q3 + #q2) // #q2} := by decide +kernel
proof: (value) => rw [h1]
proof: (value) => exact Nat.not_prime_mul (by decide +kernel) (by decide +kernel)
---
  intro v1 h
  exact h.1.symm.trans t.1
```

<!-- halfdrop-siblings-hd-b.md:304 -->
```lane
stage: 24.24
lane: linear_normal_form
tool: lean
kind: value
type: record
read: x = $0 => (1, $0)
read: $0x = $1 => ($0, $1)
hole-type: ℤ ; ℤ
bind: @1=o1 @2=o3
signature: theorem t : (∀ x : ℚ, #q1 * x @1 #q2 = #q3 * x @2 #q4 ↔ (?1 : ℤ) * x = (?2 : ℤ)) ∧ (?2 : ℤ).gcd ?1 = 1 ∧ (0 : ℤ) < ?1 := by
proof: (value) => refine ⟨fun x : ℚ => ⟨fun h1 => by push_cast; linarith, fun h1 => by push_cast at h1; linarith⟩, by decide +kernel, by decide +kernel⟩
---
  intro v1 v2 h
  have h1 := (h.1 (?2 / ?1)).1 ((t.1 _).2 (by norm_num))
  have h2 : v1 * ?2 = v2 * ?1 := by
    field_simp at h1
    exact_mod_cast (by linarith : (v1 : ℚ) * ?2 = v2 * ?1)
  have h3 : v1 ∣ ?1 := Int.dvd_of_dvd_mul_right_of_gcd_one (h2 ▸ dvd_mul_right v1 (?2)) ((Int.gcd_comm _ _).trans h.2.1)
  have h4 : (?1 : ℤ) ∣ v1 := Int.dvd_of_dvd_mul_left_of_gcd_one (h2.symm ▸ dvd_mul_left ?1 v2) (by decide +kernel)
  have h5 : v1 = ?1 := Int.dvd_antisymm (by omega) (by norm_num) h3 h4
  subst h5
  omega
```

<!-- halfdrop-siblings-hd-b.md:388 -->
```lane
stage: 26.19
lane: arith_sum_closed_form
tool: lean
kind: value
type: record
read: S(n) = $0n^2 + $1n => ($0, $1)
read: S(n) = $0n^2 - $1n => ($0, -$1)
hole-type: ℤ ; ℤ
wording: 0
signature: theorem t : ∀ n : ℕ, 1 ≤ n → ∑ i ∈ Finset.range n, (#q1 + #q2 * (i : ℤ)) = ?1 * n ^ 2 + ?2 * n := by
proof: (value) => intro n h1
proof: (value) => induction n, h1 using Nat.le_induction with
proof: (value) => | base => norm_num
proof: (value) => | succ k h2 ih => rw [Finset.sum_range_succ, ih]; push_cast; ring
---
  intro v1 v2 h
  have h1 := h 1 le_rfl
  have h2 := h 2 (by norm_num)
  have h3 := t 1 le_rfl
  have h4 := t 2 (by norm_num)
  simp [Finset.sum_range_succ] at h1 h2 h3 h4
  constructor <;> linarith
```

<!-- halfdrop-siblings-hd-b.md:460 -->
```lane
stage: 26.20
lane: lpd_move_count
tool: lean
kind: value
type: int
hole-type: ℕ
signature: theorem t : IsLeast {v : ℕ | (fun n : ℕ => n - n / Nat.minFac n)^[v] #q1 = 1} ?1 := by
proof: (value) => constructor
proof: (value) => · decide +kernel
proof: (value) => · intro v h1
proof: (value) =>   by_contra h2
proof: (value) =>   rw [not_le] at h2
proof: (value) =>   interval_cases v <;> exact absurd h1 (by decide +kernel)
---
  intro v1 h
  exact h.unique t
```

<!-- proof-machinery-siblings.md:197 -->
```lane
stage: 24.16
lane: triangle_area2
tool: lean
kind: value
type: int
hole-type: ℝ
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#q1, #q2]) (h2 : B = !₂[#q3, #q4]) (h3 : C = !₂[#q5, #q6]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = ?1 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
proof: (value) => subst h1 h2 h3
proof: (value) => norm_num
---
  intro v1 h
  exact (h _ _ _ rfl rfl rfl).1.symm.trans (t _ _ _ rfl rfl rfl).1
```

<!-- proof-machinery-siblings.md:252 -->
```lane
stage: 25.16
lane: least_composite_witness
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search(r'\^2\+n\+', q) => #1=q2 surface=2
bind: #1=q2 #2=q3 surface=1
signature: theorem t : IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + #1 * n + #2)} ?1 := by
signature: theorem t : IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + n + #1)} ?1 := by
proof: (value) => constructor
proof: (value) => · norm_num
proof: (value) => · intro n h1
proof: (value) =>   by_contra h2
proof: (value) =>   rw [not_le] at h2
proof: (value) =>   interval_cases n
proof: (value) =>   all_goals exact absurd h1 (by norm_num)
---
  intro v1 h
  exact h.unique t
```

<!-- proof-machinery-siblings.md:373 -->
```lane
stage: 26.15
lane: smallest_prime_factor
tool: lean
kind: value
type: int
hole-type: ℕ
signature: theorem t : Nat.minFac #q1 = ?1 ∧ ?1 < #q1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.1.symm.trans t.1
```

<!-- proof-machinery-siblings.md:443 -->
```lane
stage: 26.16
lane: vieta_integer_roots
tool: lean
kind: value
type: set
hole-type: Set ℤ
signature: theorem t : {x : ℤ | x ^ 2 - #q2 * x + #q3 = 0} = ?1 := by
proof: (value) => ext x
proof: (value) => simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
proof: (value) => constructor
proof: (value) => · intro h1
proof: (value) =>   have h2 : (x - {= (#q2 - isqrt(#q2 * #q2 - 4 * #q3)) // 2}) * (x - {= (#q2 + isqrt(#q2 * #q2 - 4 * #q3)) // 2}) = 0 := by linear_combination h1
proof: (value) =>   rcases mul_eq_zero.1 h2 with h3 | h3
proof: (value) =>   · left; linarith
proof: (value) =>   · right; linarith
proof: (value) => · rintro (rfl | rfl) <;> decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- proof-machinery-siblings.md:519 -->
```lane
stage: 26.18
lane: vieta_root_flip
tool: lean
kind: value
type: tuple
hole-type: ℤ × ℤ
bind: search('with the solution', q) => #1=q5 #2=q6 #3=q3 #4=s4
bind: #1=q1 #2=q2 #3=q5 #4=s6
signature: theorem t : {p : ℤ × ℤ | p.1 = #2 ∧ p.2 ≠ #1 ∧ p.2 ^ 2 + #2 ^ 2 - #3 * p.2 * #2 = #4} = {?1} := by
proof: (value) => ext ⟨x, y⟩
proof: (value) => simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
proof: (value) => constructor
proof: (value) => · rintro ⟨h1, h2, h3⟩
proof: (value) =>   have h4 : (y - {= #3 * #2 - #1}) * (y - #1) = 0 := by linear_combination h3
proof: (value) =>   rcases mul_eq_zero.1 h4 with h5 | h5
proof: (value) =>   · exact ⟨h1, by linarith⟩
proof: (value) =>   · exact absurd (by linarith) h2
proof: (value) => · rintro ⟨rfl, rfl⟩
proof: (value) =>   decide +kernel
---
  intro v1 h
  exact Set.singleton_eq_singleton_iff.1 (h.symm.trans t)
```

<!-- proof-machinery.md:642 -->
```lane
stage: 24.4
lane: core
tool: lean
kind: value
type: record
read: $0*a*b => $0
hole-type: ℤ
bind: #1=q1
signature: theorem t (a b : ℤ) : (a + #1 * b) ^ 2 - (a - #1 * b) ^ 2 = ?1 * a * b := by
proof: (value) => ring
---
  intro v1 h
  have h1 := h 1 1
  norm_num at h1
  linarith
```

<!-- proof-machinery.md:699 -->
```lane
stage: 24.5
lane: core
tool: lean
kind: claim
type: record
read: n^2>=$0, n^3>=$1 => ($0, $1)
bind: search('close each', q) => #1=s5 #2=s2 #3=s4
bind: #1=s1 #2=s3 #3=s5
signature: theorem t (n : ℤ) (h1 : n ≥ #1) : n ^ 2 ≥ #2 ∧ n ^ 3 ≥ #3 := by
proof: (claim) => have h2 : n ^ 2 ≥ #2 := by nlinarith
proof: (claim) => have h3 : n ^ 3 ≥ #3 := by nlinarith
proof: (claim) => exact ⟨h2, h3⟩
witness: exact ⟨#1, le_refl #1⟩
exclude: search('Spawn and close', q)
```

<!-- proof-machinery.md:759 -->
```lane
stage: 24.6
lane: core
tool: lean
kind: claim
type: label
bind: search('==n mod', q) and search('mod \\d+ that|mod-\\d+ case', q) => #1=q2 #2=q3 surface=1
bind: search('==n mod', q) => #1=q1 #2=q2 surface=1
bind: search(' in \\{\\d+,\\d+\\} ', q) and search('mod \\d+ that|mod-\\d+ case', q) => #1=q2 #2=q3 #3=q4 #4=q5 surface=2
bind: search(' in \\{\\d+,\\d+\\} ', q) => #1=q1 #2=q2 #3=q3 #4=q4 surface=2
bind: search(' in \\{\\d+,\\d+,\\d+\\} ', q) and search('mod \\d+ that|mod-\\d+ case', q) => #1=q2 #2=q3 #3=q4 #4=q5 #5=q6 surface=3
bind: search(' in \\{\\d+,\\d+,\\d+\\} ', q) => #1=q1 #2=q2 #3=q3 #4=q4 #5=q5 surface=3
bind: search('\\)\\(n\\+', q) and search('mod \\d+ that|mod-\\d+ case', q) => #1=q2 #2=q3 #3=q4 surface=4
bind: search('\\)\\(n\\+', q) => #1=q1 #2=q2 #3=q3 surface=4
bind: search('mod \\d+ that|mod-\\d+ case', q) => #1=q2 #2=q3 surface=5
bind: #1=q1 #2=q2 surface=5
signature: theorem t (n : ℤ) : n ^ #1 % #2 = n % #2 := by
signature: theorem t (n : ℤ) : n ^ #1 % #2 ∈ ({#3, #4} : Finset ℤ) := by
signature: theorem t (n : ℤ) : n ^ #1 % #2 ∈ ({#3, #4, #5} : Finset ℤ) := by
signature: theorem t (n : ℤ) : #1 ∣ n * (n + #2) * (n + #3) := by
signature: theorem t (n : ℤ) : #1 ∣ n * (n + #2) := by
proof: (claim)#1 => have h1 : 0 ≤ n % #2 := Int.emod_nonneg n (by norm_num)
proof: (claim)#1 => have h2 : n % #2 < #2 := Int.emod_lt_of_pos n (by norm_num)
proof: (claim)#1 => interval_cases h3 : n % #2 <;> simp [pow_succ, Int.mul_emod, h3]
proof: (claim)#2 => have h1 : 0 ≤ n % #2 := Int.emod_nonneg n (by norm_num)
proof: (claim)#2 => have h2 : n % #2 < #2 := Int.emod_lt_of_pos n (by norm_num)
proof: (claim)#2 => interval_cases h3 : n % #2 <;> simp [pow_succ, Int.mul_emod, h3]
proof: (claim)#3 => have h1 : 0 ≤ n % #2 := Int.emod_nonneg n (by norm_num)
proof: (claim)#3 => have h2 : n % #2 < #2 := Int.emod_lt_of_pos n (by norm_num)
proof: (claim)#3 => interval_cases h3 : n % #2 <;> simp [pow_succ, Int.mul_emod, h3]
proof: (claim)#4 => have h1 : 0 ≤ n % #1 := Int.emod_nonneg n (by norm_num)
proof: (claim)#4 => have h2 : n % #1 < #1 := Int.emod_lt_of_pos n (by norm_num)
proof: (claim)#4 => interval_cases h3 : n % #1 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
proof: (claim)#5 => have h1 : 0 ≤ n % #1 := Int.emod_nonneg n (by norm_num)
proof: (claim)#5 => have h2 : n % #1 < #1 := Int.emod_lt_of_pos n (by norm_num)
proof: (claim)#5 => interval_cases h3 : n % #1 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
```

<!-- proof-machinery.md:920 -->
```lane
stage: 24.7
lane: core
tool: lean
kind: claim
type: label
bind: search('(?<![a-z])n\\^', q) => #1=q1 #2=q2 surface=1
bind: search('(?<![a-z])m\\^', q) => #1=q1 #2=q2 surface=2
bind: search('(?<![a-z])x\\^', q) => #1=q1 #2=q2 surface=3
bind: #1=q1 #2=q2 surface=4
signature: theorem t : ∀ n : ℤ, n ^ #1 ≥ #2 := by
signature: theorem t : ∀ m : ℤ, m ^ #1 ≥ #2 := by
signature: theorem t : ∀ x : ℤ, x ^ #1 ≥ #2 := by
signature: theorem t : ∀ t : ℤ, t ^ #1 ≥ #2 := by
proof: (claim)#1 => intro n
proof: (claim)#1 => have h1 : (#1 : ℕ) = {= #1 // 2} + {= #1 // 2} := by decide +kernel
proof: (claim)#1 => exact Even.pow_nonneg ⟨{= #1 // 2}, h1⟩ n
proof: (claim)#2 => intro m
proof: (claim)#2 => have h1 : (#1 : ℕ) = {= #1 // 2} + {= #1 // 2} := by decide +kernel
proof: (claim)#2 => exact Even.pow_nonneg ⟨{= #1 // 2}, h1⟩ m
proof: (claim)#3 => intro x
proof: (claim)#3 => have h1 : (#1 : ℕ) = {= #1 // 2} + {= #1 // 2} := by decide +kernel
proof: (claim)#3 => exact Even.pow_nonneg ⟨{= #1 // 2}, h1⟩ x
proof: (claim)#4 => intro t
proof: (claim)#4 => have h1 : (#1 : ℕ) = {= #1 // 2} + {= #1 // 2} := by decide +kernel
proof: (claim)#4 => exact Even.pow_nonneg ⟨{= #1 // 2}, h1⟩ t
exclude: not search('Int|integers', q)
```

<!-- proof-machinery.md:1117 -->
```lane
stage: 24.10
lane: core
tool: lean
kind: value
type: record
read: 3+$0+x+$0 => $0
hole-type: ℤ
bind: search(':=n\\+\\d+.*\\(3\\)', q) => #1=q1
bind: #1=q2
signature: theorem t (add#1 : ℤ → ℤ) (h1 : ∀ n : ℤ, add#1 n = n + #1) (x : ℤ) : add#1 3 + add#1 x = 3 + ?1 + x + ?1 := by
proof: (value) => rw [h1 3, h1 x]
proof: (value) => ring
exclude: not search(':=|with body', q)
---
  intro v1 h
  have h2 := h (fun n : ℤ => n + ?1) (fun n => rfl) 0
  norm_num at h2
  linarith
```

<!-- proof-machinery.md:1179 -->
```lane
stage: 24.11
lane: core
tool: lean
kind: value
type: record
read: $0>=$1 => ($0, $1)
hole-type: ℝ ; ℝ
bind: search('with a', q) => #1=s2 #2=s3
bind: #1=s1 #2=s2
signature: theorem t : (#1 : ℝ) + #2 = ?1 ∧ 2 * √(#1 * #2) = ?2 ∧ 2 * √(#1 * #2) ≤ #1 + #2 := by
proof: (value) => rw [show (#1 : ℝ) * #2 = {= isqrt(#1 * #2)} ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
proof: (value) => norm_num
---
  intro v1 v2 h
  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1⟩
```

<!-- proof-machinery.md:1315 -->
```lane
stage: 24.14
lane: core
tool: lean
kind: claim
type: label
bind: search('residue leaves', q) and search('\\(n\\+\\d+\\)\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => #1=q2 #2=q3 #3=q4 #4=q5 surface=1
bind: search('micro-proof', q) and search('\\(n\\+\\d+\\)\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => #1=q4 #2=q1 #3=q2 #4=q3 surface=1
bind: search('\\(n\\+\\d+\\)\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => #1=q1 #2=q2 #3=q3 #4=q4 surface=1
bind: search('residue leaves', q) and search('\\(n[-−]\\d+\\)\\(n[-−]\\d+\\)n', q) => #1=q2 #2=q3 #3=q4 surface=2
bind: search('micro-proof', q) and search('\\(n[-−]\\d+\\)\\(n[-−]\\d+\\)n', q) => #1=q3 #2=q1 #3=q2 surface=2
bind: search('\\(n[-−]\\d+\\)\\(n[-−]\\d+\\)n', q) => #1=q1 #2=q2 #3=q3 surface=2
bind: search('residue leaves', q) and search('(?<![\\d)])n\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => #1=q2 #2=q3 #3=q4 surface=3
bind: search('micro-proof', q) and search('(?<![\\d)])n\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => #1=q3 #2=q1 #3=q2 surface=3
bind: search('(?<![\\d)])n\\(n\\+\\d+\\)\\(n\\+\\d+\\)', q) => #1=q1 #2=q2 #3=q3 surface=3
bind: search('residue leaves', q) and search('n\\(n\\+\\d+\\)\\(\\d+n\\+\\d+\\)', q) => #1=q2 #2=q3 #3=q4 #4=q5 surface=4
bind: search('micro-proof', q) and search('n\\(n\\+\\d+\\)\\(\\d+n\\+\\d+\\)', q) => #1=q4 #2=q1 #3=q2 #4=q3 surface=4
bind: search('n\\(n\\+\\d+\\)\\(\\d+n\\+\\d+\\)', q) => #1=q1 #2=q2 #3=q3 #4=q4 surface=4
bind: search('residue leaves', q) and search('\\(n[-−]\\d+\\)n\\(n\\+\\d+\\)', q) => #1=q2 #2=q3 #3=q4 surface=5
bind: search('micro-proof', q) and search('\\(n[-−]\\d+\\)n\\(n\\+\\d+\\)', q) => #1=q3 #2=q1 #3=q2 surface=5
bind: search('\\(n[-−]\\d+\\)n\\(n\\+\\d+\\)', q) => #1=q1 #2=q2 #3=q3 surface=5
signature: theorem t (n : ℤ) : #1 ∣ (n + #2) * (n + #3) * (n + #4) := by
signature: theorem t (n : ℤ) : #1 ∣ (n - #2) * (n - #3) * n := by
signature: theorem t (n : ℤ) : #1 ∣ n * (n + #2) * (n + #3) := by
signature: theorem t (n : ℤ) : #1 ∣ n * (n + #2) * (#3 * n + #4) := by
signature: theorem t (n : ℤ) : #1 ∣ (n - #2) * n * (n + #3) := by
proof: (claim)#1 => have h1 : 2 ∣ (n + #2) * (n + #3) * (n + #4) := by
proof: (claim)#1 =>   have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
proof: (claim)#1 =>   rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
proof: (claim)#1 => have h4 : 3 ∣ (n + #2) * (n + #3) * (n + #4) := by
proof: (claim)#1 =>   have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
proof: (claim)#1 =>   rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]
proof: (claim)#1 => omega
proof: (claim)#2 => have h1 : 2 ∣ (n - #2) * (n - #3) * n := by
proof: (claim)#2 =>   have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
proof: (claim)#2 =>   rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.sub_emod, h3]
proof: (claim)#2 => have h4 : 3 ∣ (n - #2) * (n - #3) * n := by
proof: (claim)#2 =>   have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
proof: (claim)#2 =>   rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.sub_emod, h6]
proof: (claim)#2 => omega
proof: (claim)#3 => have h1 : 2 ∣ n * (n + #2) * (n + #3) := by
proof: (claim)#3 =>   have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
proof: (claim)#3 =>   rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
proof: (claim)#3 => have h4 : 3 ∣ n * (n + #2) * (n + #3) := by
proof: (claim)#3 =>   have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
proof: (claim)#3 =>   rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]
proof: (claim)#3 => omega
proof: (claim)#4 => have h1 : 2 ∣ n * (n + #2) * (#3 * n + #4) := by
proof: (claim)#4 =>   have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
proof: (claim)#4 =>   rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h3]
proof: (claim)#4 => have h4 : 3 ∣ n * (n + #2) * (#3 * n + #4) := by
proof: (claim)#4 =>   have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
proof: (claim)#4 =>   rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]
proof: (claim)#4 => omega
proof: (claim)#5 => have h1 : 2 ∣ (n - #2) * n * (n + #3) := by
proof: (claim)#5 =>   have h2 : n % 2 = 0 ∨ n % 2 = 1 := by omega
proof: (claim)#5 =>   rcases h2 with h3 | h3 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, Int.sub_emod, h3]
proof: (claim)#5 => have h4 : 3 ∣ (n - #2) * n * (n + #3) := by
proof: (claim)#5 =>   have h5 : n % 3 = 0 ∨ n % 3 = 1 ∨ n % 3 = 2 := by omega
proof: (claim)#5 =>   rcases h5 with h6 | h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, Int.sub_emod, h6]
proof: (claim)#5 => omega
wording: 3
```

<!-- proof-machinery.md:1593 -->
```lane
stage: 25.1
lane: core
tool: lean
kind: claim
type: label
bind: search('Reduce to|reducing to', q) => #1=q4 #2=q6 surface=2
bind: search('not a square residue', q) => #1=q4 #2=q5 surface=2
bind: search('non-residue mod \\d+, so', q) => #1=q2 surface=1
bind: #1=q4 surface=1
signature: theorem t (n : ℤ) : (n ^ 2 + 1) % #1 ≠ 0 := by
signature: theorem t (n : ℤ) : (n ^ 2 + 1) % #1 ≠ 0 ∧ n ^ 2 % #1 ≠ #2 := by
proof: (claim)#1 => intro h1
proof: (claim)#1 => have h2 : n ^ 2 % #1 = {= #1 - 1} := by omega
proof: (claim)#1 => have h3 : 0 ≤ n % #1 := Int.emod_nonneg n (by norm_num)
proof: (claim)#1 => have h4 : n % #1 < #1 := Int.emod_lt_of_pos n (by norm_num)
proof: (claim)#1 => interval_cases h5 : n % #1 <;> simp [pow_succ, Int.mul_emod, h5] at h2
proof: (claim)#2 => have h1 : n ^ 2 % #1 ≠ #2 := by
proof: (claim)#2 =>   intro h2
proof: (claim)#2 =>   have h3 : 0 ≤ n % #1 := Int.emod_nonneg n (by norm_num)
proof: (claim)#2 =>   have h4 : n % #1 < #1 := Int.emod_lt_of_pos n (by norm_num)
proof: (claim)#2 =>   interval_cases h5 : n % #1 <;> simp [pow_succ, Int.mul_emod, h5] at h2
proof: (claim)#2 => exact ⟨by omega, h1⟩
```

<!-- proof-machinery.md:1688 -->
```lane
stage: 25.3
lane: core
tool: lean
kind: claim
type: label
bind: search('non-residue', q) => #1=q2 #2=q1
bind: #1=q3 #2=q2
signature: theorem t (x : ℤ) : x ^ 2 % #1 ≠ #2 := by
proof: (claim) => apply Classical.byContradiction
proof: (claim) => intro h1
proof: (claim) => have h2 : x ^ 2 % #1 = #2 := not_not.1 h1
proof: (claim) => have h3 : 0 ≤ x % #1 := Int.emod_nonneg x (by norm_num)
proof: (claim) => have h4 : x % #1 < #1 := Int.emod_lt_of_pos x (by norm_num)
proof: (claim) => interval_cases h5 : x % #1 <;> simp [pow_succ, Int.mul_emod, h5] at h2
```

<!-- proof-machinery.md:1914 -->
```lane
stage: 25.7
lane: core
tool: lean
kind: claim
type: label
bind: search('Split on', q) => #1=q2
bind: #1=q1
signature: theorem t (n : ℤ) : 2 ∣ n * (n + #1) := by
proof: (claim) => have h1 : n % 2 = 0 ∨ n % 2 = 1 := by omega
proof: (claim) => rcases h1 with h2 | h2 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h2]
wording: 1
```

<!-- proof-machinery.md:1969 -->
```lane
stage: 25.8
lane: core
tool: lean
kind: claim
type: label
bind: search('unreachable', q) => #1=q2 #2=q1
bind: search('table mod', q) => #1=q1 #2=q3
bind: #1=q3 #2=q2
signature: theorem t (x : ℤ) : x ^ 2 % #1 ≠ #2 := by
proof: (claim) => intro h1
proof: (claim) => have h2 : 0 ≤ x % #1 := Int.emod_nonneg x (by norm_num)
proof: (claim) => have h3 : x % #1 < #1 := Int.emod_lt_of_pos x (by norm_num)
proof: (claim) => interval_cases h4 : x % #1 <;> simp [pow_succ, Int.mul_emod, h4] at h1
```

<!-- proof-machinery.md:2030 -->
```lane
stage: 25.9
lane: core
tool: lean
kind: claim
type: label
bind: search('square land|non-residue', q) => #1=q2 #2=q1
bind: search('larger modulus', q) => #1=q1 #2=q3
bind: #1=q3 #2=q2
signature: theorem t (x : ℤ) : x ^ 2 % #1 ≠ #2 := by
proof: (claim) => intro h1
proof: (claim) => have h2 : 0 ≤ x % #1 := Int.emod_nonneg x (by norm_num)
proof: (claim) => have h3 : x % #1 < #1 := Int.emod_lt_of_pos x (by norm_num)
proof: (claim) => interval_cases h4 : x % #1 <;> simp [pow_succ, Int.mul_emod, h4] at h1
```

<!-- proof-machinery.md:2091 -->
```lane
stage: 25.10
lane: some_box_at_least
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s2
signature: theorem t : IsLeast {v : ℕ | ∃ f : Fin #1 → Fin #2, ∀ j : Fin #2, (Finset.univ.filter (fun i : Fin #1 => f i = j)).card ≤ v} ?1 := by
proof: (value) => constructor
proof: (value) => · refine ⟨fun i : Fin #1 => ⟨i.val % #2, Nat.mod_lt _ (by decide +kernel)⟩, ?_⟩
proof: (value) =>   decide +kernel
proof: (value) => · rintro v ⟨f, h1⟩
proof: (value) =>   by_contra h2
proof: (value) =>   rw [not_le] at h2
proof: (value) =>   obtain ⟨j, h3⟩ := Fintype.exists_lt_card_fiber_of_mul_lt_card f (n := v) (by simp; omega)
proof: (value) =>   exact absurd (h1 j) (by omega)
wording: 1
---
  intro v1 h
  exact h.unique t
```

<!-- proof-machinery.md:2169 -->
```lane
stage: 25.12
lane: second_root_descent
tool: lean
kind: value
type: int
hole-type: ℤ
bind: search('^\\(a, b\\)|^Assume', q) and search('root in a', q) => #1=q1 #2=q2 #3=q6 surface=1
bind: search('^\\(a, b\\)|^Assume', q) => #1=q1 #2=q2 #3=q6 surface=2
bind: search('root in a', q) => #1=q5 #2=q6 #3=q4 surface=1
bind: #1=q5 #2=q6 #3=q4 surface=2
signature: theorem t : {a : ℤ | a ≠ #1 ∧ a ^ 2 + #2 ^ 2 = #3 * (a * #2 + 1)} = {?1} := by
signature: theorem t : {b : ℤ | b ≠ #2 ∧ #1 ^ 2 + b ^ 2 = #3 * (#1 * b + 1)} = {?1} := by
proof: (value)#1 => ext a
proof: (value)#1 => simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
proof: (value)#1 => constructor
proof: (value)#1 => · rintro ⟨h1, h2⟩
proof: (value)#1 =>   have h3 : (a - ?1) * (a - #1) = 0 := by linear_combination h2
proof: (value)#1 =>   rcases mul_eq_zero.1 h3 with h4 | h4
proof: (value)#1 =>   · linarith
proof: (value)#1 =>   · exact absurd (by linarith) h1
proof: (value)#1 => · rintro rfl
proof: (value)#1 =>   decide +kernel
proof: (value)#2 => ext b
proof: (value)#2 => simp only [Set.mem_setOf_eq, Set.mem_singleton_iff]
proof: (value)#2 => constructor
proof: (value)#2 => · rintro ⟨h1, h2⟩
proof: (value)#2 =>   have h3 : (b - ?1) * (b - #2) = 0 := by linear_combination h2
proof: (value)#2 =>   rcases mul_eq_zero.1 h3 with h4 | h4
proof: (value)#2 =>   · linarith
proof: (value)#2 =>   · exact absurd (by linarith) h1
proof: (value)#2 => · rintro rfl
proof: (value)#2 =>   decide +kernel
---
  intro v1 h
  exact Set.singleton_eq_singleton_iff.1 (h.symm.trans t)
```

<!-- proof-machinery.md:2431 -->
```lane
stage: 25.15
lane: core
tool: lean
kind: claim
type: label
bind: search('and merge', q) => #1=q3 #2=q2 #3=q5
bind: #1=q3 #2=q2 #3=q4
signature: theorem t (x : ℤ) : x ^ 2 % #1 ≠ #2 ∧ 2 ∣ x * (x + #3) := by
proof: (claim) => constructor
proof: (claim) => · intro h1
proof: (claim) =>   have h2 : 0 ≤ x % #1 := Int.emod_nonneg x (by norm_num)
proof: (claim) =>   have h3 : x % #1 < #1 := Int.emod_lt_of_pos x (by norm_num)
proof: (claim) =>   interval_cases h4 : x % #1 <;> simp [pow_succ, Int.mul_emod, h4] at h1
proof: (claim) => · have h5 : x % 2 = 0 ∨ x % 2 = 1 := by omega
proof: (claim) =>   rcases h5 with h6 | h6 <;> simp [Int.dvd_iff_emod_eq_zero, Int.mul_emod, Int.add_emod, h6]
wording: 1
```

<!-- proof-machinery.md:3639 -->
```lane
stage: 27.4
lane: core
tool: lean
kind: value
type: int
hole-type: ℤ
bind: search('mod 180°:|directed angle x=', q) and search('\\)-angle', q) => #1=q2 #2=q3 surface=2
bind: search('mod 180°:|directed angle x=', q) => #1=q2 #2=q3 surface=1
bind: search('\\)-angle|° - ', q) => #1=q1 #2=q2 surface=2
bind: #1=q1 #2=q2 surface=1
signature: theorem t : (#1 + #2 : ℤ) % 180 = ?1 := by
signature: theorem t : (#1 - #2 : ℤ) % 180 = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- proof-machinery.md:3843 -->
```lane
stage: 27.8
lane: core
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s2 #3=s3 #4=s4
signature: theorem t : #1 * #2 = ?1 ∧ #3 * #4 = ?1 := by
proof: (value) => decide +kernel
degenerate: n[0] * n[1] in n
---
  intro v1 h
  exact h.1.symm.trans t.1
```

<!-- proof-machinery.md:3898 -->
```lane
stage: 27.13
lane: core
tool: lean
kind: value
type: record
read: (t1,t2;t3,t4)=$0 => $0
hole-type: ℚ
bind: #1=s1 #2=s2 #3=s3 #4=s4
signature: theorem t : ((#1 - #3 : ℚ) * (#2 - #4)) / ((#1 - #4) * (#2 - #3)) = ?1 := by
proof: (value) => norm_num
wording: 1 2 3 4
---
  intro v1 h
  exact h.symm.trans t
```
