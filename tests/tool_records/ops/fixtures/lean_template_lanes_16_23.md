# Lean template lanes of bands 16 and 23 before Spec 03 T-608 (fixture)

The lane blocks below are the template lanes (`signature:`/`verdict:`/`proof:`/`bind:`) that W-L2 replaced with op
lanes on 2026-10-05 (Spec 03 T-608, `tool_records/ops/lean_numtheory.py`), copied from HEAD 4e7a01c.
`lean_templates.family()` puts them in place of the op lanes for the builder, recipe and check tests. Do not edit:
a change here is a change to the reference, not to the corpus.

<!-- arithmetic-functions.md:242 -->
```lane
stage: 16.12
lane: phi_tau_sigma
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
bind: #1=s1
signature: theorem t : Nat.totient #1 = ?1 ∧ (Nat.divisors #1).card = ?2 ∧ ∑ d ∈ Nat.divisors #1, d = ?3 := by
proof: (value) => decide +kernel
---
  intro v1 v2 v3 h
  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1, h.2.2.symm.trans t.2.2⟩
```

<!-- arithmetic-functions.md:294 -->
```lane
stage: 16.12
lane: coprime_product
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
bind: len(n) == 1 => #1=q1.1 #2=q1.2
bind: #1=s1 #2=s2
signature: theorem t (n : ℕ) (h1 : n = #1 * #2) : Nat.totient n = ?1 ∧ (Nat.divisors n).card = ?2 ∧ ∑ d ∈ Nat.divisors n, d = ?3 := by
proof: (value) => subst h1
proof: (value) => decide +kernel
---
  intro v1 v2 v3 h
  have h2 := h _ rfl
  have h3 := t _ rfl
  exact ⟨h2.1.symm.trans h3.1, h2.2.1.symm.trans h3.2.1, h2.2.2.symm.trans h3.2.2⟩
```

<!-- arithmetic-functions.md:352 -->
```lane
stage: 16.12
lane: noncoprime_product_gate
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
bind: #1=s1 #2=s2
signature: theorem t (n : ℕ) (h1 : n = #1 * #2) : Nat.totient n = ?1 ∧ (Nat.divisors n).card = ?2 ∧ ∑ d ∈ Nat.divisors n, d = ?3 := by
proof: (value) => subst h1
proof: (value) => decide +kernel
---
  intro v1 v2 v3 h
  have h2 := h _ rfl
  have h3 := t _ rfl
  exact ⟨h2.1.symm.trans h3.1, h2.2.1.symm.trans h3.2.1, h2.2.2.symm.trans h3.2.2⟩
```

<!-- arithmetic-functions.md:409 -->
```lane
stage: 23.4
lane: phi_tau_sigma
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
bind: #1=s1
signature: theorem t : Nat.totient #1 = ?1 ∧ (Nat.divisors #1).card = ?2 ∧ ∑ d ∈ Nat.divisors #1, d = ?3 := by
proof: (value) => decide +kernel
---
  intro v1 v2 v3 h
  exact ⟨h.1.symm.trans t.1, h.2.1.symm.trans t.2.1, h.2.2.symm.trans t.2.2⟩
```

<!-- arithmetic-functions.md:443 -->
```lane
stage: 23.4
lane: coprime_product
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
bind: len(n) == 1 => #1=q1.1 #2=q1.2
bind: #1=s1 #2=s2
signature: theorem t (n : ℕ) (h1 : n = #1 * #2) : Nat.totient n = ?1 ∧ (Nat.divisors n).card = ?2 ∧ ∑ d ∈ Nat.divisors n, d = ?3 := by
proof: (value) => subst h1
proof: (value) => decide +kernel
---
  intro v1 v2 v3 h
  have h2 := h _ rfl
  have h3 := t _ rfl
  exact ⟨h2.1.symm.trans h3.1, h2.2.1.symm.trans h3.2.1, h2.2.2.symm.trans h3.2.2⟩
```

<!-- arithmetic-functions.md:482 -->
```lane
stage: 23.4
lane: noncoprime_product_gate
tool: lean
kind: value
type: record
read: phi=$0, tau=$1, sigma=$2 => ($0, $1, $2)
hole-type: ℕ ; ℕ ; ℕ
bind: #1=s1 #2=s2
signature: theorem t (n : ℕ) (h1 : n = #1 * #2) : Nat.totient n = ?1 ∧ (Nat.divisors n).card = ?2 ∧ ∑ d ∈ Nat.divisors n, d = ?3 := by
proof: (value) => subst h1
proof: (value) => decide +kernel
---
  intro v1 v2 v3 h
  have h2 := h _ rfl
  have h3 := t _ rfl
  exact ⟨h2.1.symm.trans h3.1, h2.2.1.symm.trans h3.2.1, h2.2.2.symm.trans h3.2.2⟩
```

<!-- arithmetic-functions.md:535 -->
```lane
stage: 16.17
lane: p2_lte
tool: lean
kind: value
type: int
hole-type: ℕ
bind: len(n) == 4 => #1=s3 #2=s4 #3=s2
bind: #1=s2 #2=s3 #3=s1
signature: theorem t : Odd #1 ∧ Even #2 ∧ padicValNat #3 (#1 ^ #2 - 1) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.2.2.symm.trans t.2.2
```

<!-- arithmetic-functions.md:587 -->
```lane
stage: 23.6
lane: p2_lte
tool: lean
kind: value
type: int
hole-type: ℕ
bind: len(n) == 4 => #1=s3 #2=s4 #3=s2
bind: #1=s2 #2=s3 #3=s1
signature: theorem t : Odd #1 ∧ Even #2 ∧ padicValNat #3 (#1 ^ #2 - 1) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.2.2.symm.trans t.2.2
```

<!-- arithmetic-functions.md:636 -->
```lane
stage: 16.17
lane: p2_odd_exponent_invalid
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s2 #2=s3 #3=s1
signature: theorem t : Odd #1 ∧ Odd #2 ∧ padicValNat #3 (#1 ^ #2 - 1) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.2.2.symm.trans t.2.2
```

<!-- arithmetic-functions.md:670 -->
```lane
stage: 23.6
lane: p2_odd_exponent_invalid
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s2 #2=s3 #3=s1
signature: theorem t : Odd #1 ∧ Odd #2 ∧ padicValNat #3 (#1 ^ #2 - 1) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.2.2.symm.trans t.2.2
```

<!-- arithmetic-functions.md:732 -->
```lane
stage: 16.17
lane: lte_invalid
tool: lean
kind: verdict
bind: #1=s2 #2=s3 #3=s4
verdict: LTE applies => theorem t : Nat.Prime #1 ∧ Odd #1 ∧ #1 ∣ #2 - 1 ∧ ¬ #1 ∣ #2 ∧ #3 ≠ 0 := by
verdict: LTE invalid => theorem t : ¬ (Nat.Prime #1 ∧ Odd #1 ∧ #1 ∣ #2 - 1 ∧ ¬ #1 ∣ #2 ∧ #3 ≠ 0) := by
proof: LTE applies => decide +kernel
proof: LTE invalid => decide +kernel
```

<!-- arithmetic-functions.md:782 -->
```lane
stage: 23.6
lane: lte_invalid
tool: lean
kind: verdict
bind: #1=s2 #2=s3 #3=s4
verdict: LTE applies => theorem t : Nat.Prime #1 ∧ Odd #1 ∧ #1 ∣ #2 - 1 ∧ ¬ #1 ∣ #2 ∧ #3 ≠ 0 := by
verdict: LTE invalid => theorem t : ¬ (Nat.Prime #1 ∧ Odd #1 ∧ #1 ∣ #2 - 1 ∧ ¬ #1 ∣ #2 ∧ #3 ≠ 0) := by
proof: LTE applies => decide +kernel
proof: LTE invalid => decide +kernel
```

<!-- arithmetic-functions.md:843 -->
```lane
stage: 16.17
lane: zero_reject
tool: lean
kind: value
type: expr
read: undefined => oo
hole-type: ℕ∞
bind: n[1] == 0 => #1=s1 #2=s2 surface=1
bind: #1=s1 #2=s2 surface=2
signature: theorem t : emultiplicity #1 (#2 : ℕ) = ?1 := by
signature: theorem t : emultiplicity #1 (#2 : ℕ) = ?1 := by
proof: (value)#1 => exact emultiplicity_zero #1
proof: (value)#2 => exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩
---
  intro v1 h
  exact h.symm.trans t
```

<!-- arithmetic-functions.md:900 -->
```lane
stage: 23.6
lane: zero_reject
tool: lean
kind: value
type: expr
read: undefined => oo
hole-type: ℕ∞
bind: n[1] == 0 => #1=s1 #2=s2 surface=1
bind: #1=s1 #2=s2 surface=2
signature: theorem t : emultiplicity #1 (#2 : ℕ) = ?1 := by
signature: theorem t : emultiplicity #1 (#2 : ℕ) = ?1 := by
proof: (value)#1 => exact emultiplicity_zero #1
proof: (value)#2 => exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-23-siblings.md:281 -->
```lane
stage: 23.13
lane: compatible_graph incompatible_graph duplicate_node shared_gcd_chain
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=s2 #2=s1 #3=s4 #4=s3 #5=s6 #6=s5
signature: theorem t : (∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ∧ x % #5 = #6 ↔ x % ?2 = ?1) ∧ ?1 < ?2 := by
verdict: no solution => theorem t : ∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ∧ x % #5 = #6 ↔ False := by
proof: (value) => constructor <;> omega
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

<!-- band-23-siblings.md:627 -->
```lane
stage: 23.14
lane: crt_then_euler
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s2 #2=s1 #3=s4 #4=s3 #5=s5 #6=s6
signature: theorem t : ∃ x : ℕ, IsLeast {x : ℕ | x % #1 = #2 ∧ x % #3 = #4} x ∧ x ^ #5 % #6 = ?1 := by
proof: (value) => exact ⟨{= min(x for x in range(#1 * #3) if x % #1 == #2 and x % #3 == #4)}, ⟨by decide +kernel, fun (n : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩, by decide +kernel⟩
---
  intro v1 h
  obtain ⟨x, h1, h2⟩ := h
  obtain ⟨y, h3, h4⟩ := t
  rw [h1.unique h3] at h2
  exact h2.symm.trans h4
```

<!-- band-23-siblings.md:820 -->
```lane
stage: 23.14
lane: lte_then_order
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('For b', q) => #1=s5 #2=s1
bind: search('is the', q) => #1=s5 #2=s2
bind: #1=s2 #2=s3
signature: theorem t : IsLeast {e : ℕ | 0 < e ∧ 2 ^ #1 ∣ #2 ^ e - 1} ?1 := by
proof: (value) => refine ⟨by decide +kernel, fun (e : ℕ) h1 => ?_⟩
proof: (value) => have h2 : ∀ e < ?1, 0 < e → ¬ 2 ^ #1 ∣ #2 ^ e - 1 := by decide +kernel
proof: (value) => exact not_lt.1 fun h3 => h2 e h3 h1.1 h1.2
---
  intro v1 h
  exact h.unique t
```

<!-- band-23-siblings.md:945 -->
```lane
stage: 23.14
lane: pell_then_residue
tool: lean
kind: value
type: tuple
hole-type: ℕ × ℕ
bind: #1=s2 #2=s6
signature: theorem t : ∃ x y : ℕ, IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2 + 1} (x, y) ∧ (x % #2, y % #2) = ?(1) := by
proof: (value) => refine ⟨{= isqrt(#1 * min(y for y in range(1, #1 + 1) if isqrt(#1 * y * y + 1) ** 2 == #1 * y * y + 1) ** 2 + 1)}, {= min(y for y in range(1, #1 + 1) if isqrt(#1 * y * y + 1) ** 2 == #1 * y * y + 1)}, ⟨by norm_num, ?_⟩, by decide +kernel⟩
proof: (value) => rintro ⟨x, y⟩ ⟨h1, h2⟩
proof: (value) => have h3 : ∀ y < {= min(y for y in range(1, #1 + 1) if isqrt(#1 * y * y + 1) ** 2 == #1 * y * y + 1)}, 0 < y → ¬ IsSquare (#1 * y ^ 2 + 1) := by decide +kernel
proof: (value) => have h4 : {= min(y for y in range(1, #1 + 1) if isqrt(#1 * y * y + 1) ** 2 == #1 * y * y + 1)} ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
proof: (value) => exact ⟨by nlinarith, h4⟩
---
  intro v1 h
  obtain ⟨x, y, h1, h2⟩ := h
  obtain ⟨x', y', h3, h4⟩ := t
  obtain ⟨rfl, rfl⟩ := Prod.mk.inj (h1.unique h3)
  exact h2.symm.trans h4
```

<!-- band-23-siblings.md:1066 -->
```lane
stage: 23.14
lane: square_multiplier
tool: lean
kind: value verdict
type: record
read: x = $0y => $0
hole-type: ℕ
bind: #1=s2
signature: theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2} = {(x, y) : ℕ × ℕ | 0 < y ∧ x = ?1 * y} := by
verdict: no solution => theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2} = ∅ := by
proof: (value) => ext ⟨x, y⟩
proof: (value) => simp only [Set.mem_setOf_eq]
proof: (value) => constructor
proof: (value) => · rintro ⟨h1, h2⟩
proof: (value) =>   exact ⟨h1, Nat.pow_left_injective (by norm_num : 2 ≠ 0) (h2.trans (by ring))⟩
proof: (value) => · rintro ⟨h1, rfl⟩
proof: (value) =>   exact ⟨h1, by ring⟩
proof: no solution => ext ⟨x, y⟩
proof: no solution => constructor
proof: no solution => · rintro ⟨h1, h2⟩
proof: no solution =>   apply irrational_sqrt_natCast_iff.2 (by decide +kernel : ¬ IsSquare #1) ⟨(x : ℚ) / y, ?_⟩
proof: no solution =>   have h3 : (x : ℝ) ^ 2 = #1 * (y : ℝ) ^ 2 := by exact_mod_cast h2
proof: no solution =>   push_cast
proof: no solution =>   rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]
proof: no solution =>   field_simp
proof: no solution => · intro h4
proof: no solution =>   aesop
refute: no solution => intro h1
refute: no solution => have h2 : ((?1, 1) : ℕ × ℕ) ∈ {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2} := ⟨by norm_num, by norm_num⟩
refute: no solution => rw [h1] at h2
refute: no solution => exact h2
refute: (value) => rintro ⟨v1, h1⟩
refute: (value) => have h2 : ((v1, 1) : ℕ × ℕ) ∈ {(x, y) : ℕ × ℕ | 0 < y ∧ x = v1 * y} := ⟨by norm_num, by ring⟩
refute: (value) => rw [← h1, t] at h2
refute: (value) => exact h2
---
  intro v1 h
  have h1 : ((?1, 1) : ℕ × ℕ) ∈ {(x, y) : ℕ × ℕ | 0 < y ∧ x = v1 * y} := by
    rw [← h, t]
    exact ⟨by norm_num, by ring⟩
  simp only [Set.mem_setOf_eq] at h1
  omega
```

<!-- band-23-siblings.md:1300 -->
```lane
stage: 23.15
lane: noncoprime_linear_congruence
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Finset ℕ
bind: search('divides', q) => #1=s1 #2=s3 #3=s4
bind: search('^Solve', q) => #1=s3 #2=s1 #3=s2
bind: #1=s1 #2=s2 #3=s3
signature: theorem t : (Finset.range #1).filter (fun x : ℕ => #2 * x % #1 = #3 % #1) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band16-beside-siblings.md:302 -->
```lane
stage: 16.19
lane: v2_power_difference
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s6 #2=s7
signature: theorem t : padicValNat 2 (#1 ^ #2 - 1) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band16-beside-siblings.md:359 -->
```lane
stage: 16.19
lane: lte_branch
tool: lean
kind: verdict
bind: search('For p', q) => #1=s1 #2=s2 #3=s3
bind: #1=s3 #2=s4 #3=s5
verdict: LTE applies => theorem t : Nat.Prime #1 ∧ Odd #1 ∧ #1 ∣ #2 - 1 ∧ ¬ #1 ∣ #2 ∧ #3 ≠ 0 := by
verdict: LTE invalid => theorem t : ¬ (Nat.Prime #1 ∧ Odd #1 ∧ #1 ∣ #2 - 1 ∧ ¬ #1 ∣ #2 ∧ #3 ≠ 0) := by
proof: LTE applies => decide +kernel
proof: LTE invalid => decide +kernel
```

<!-- band16-beside-siblings.md:446 -->
```lane
stage: 16.19
lane: valuation_or_undefined
tool: lean
kind: value
type: expr
read: undefined => oo
hole-type: ℕ∞
bind: search('undefined if', q) and any(x == 0 for x in n) => #1=s1 #2=s2 surface=2
bind: search('undefined if', q) => #1=s1 #2=s2 surface=1
bind: any(x == 0 for x in n) => #1=s1 #2=s3 surface=2
bind: #1=s1 #2=s3 surface=1
signature: theorem t : emultiplicity #1 (#2 : ℕ) = ?1 := by
signature: theorem t : emultiplicity #1 (#2 : ℕ) = ?1 := by
proof: (value)#1 => exact emultiplicity_eq_coe.2 ⟨by decide +kernel, by decide +kernel⟩
proof: (value)#2 => exact emultiplicity_zero #1
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band16-beside-siblings.md:533 -->
```lane
stage: 16.20
lane: square_target
tool: lean
kind: verdict
bind: #1=s2 #2=s3
verdict: solution exists => theorem t : ∃ x : ZMod #2, x ^ 2 = #1 := by
verdict: no solution => theorem t : ¬ ∃ x : ZMod #2, x ^ 2 = #1 := by
proof: no solution => decide +kernel
proof: solution exists => decide +kernel
```

<!-- band16-beside-siblings.md:613 -->
```lane
stage: 16.21
lane: pell_first_solution
tool: lean
kind: value verdict
type: record
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=s2
signature: theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2 + 1} (?1, ?2) := by
verdict: no solution => theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2 + 1} = ∅ := by
proof: (value) => refine ⟨by norm_num, ?_⟩
proof: (value) => rintro ⟨x, y⟩ ⟨h1, h2⟩
proof: (value) => have h3 : ∀ y < ?2, 0 < y → ¬ IsSquare (#1 * y ^ 2 + 1) := by decide +kernel
proof: (value) => have h4 : ?2 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
proof: (value) => exact ⟨by nlinarith, h4⟩
proof: no solution => ext ⟨x, y⟩
proof: no solution => constructor
proof: no solution => · rintro ⟨h1, h2⟩
proof: no solution =>   have h3 : {= isqrt(#1)} * y < x := by nlinarith
proof: no solution =>   nlinarith
proof: no solution => · intro h4
proof: no solution =>   aesop
refute: no solution => exact fun h => h.subset t.1
refute: (value) => rintro ⟨v1, v2, h1⟩
refute: (value) => exact t.subset h1.1
---
  intro v1 v2 h
  exact Prod.mk.inj (h.unique t)
```

<!-- band16-beside-siblings.md:739 -->
```lane
stage: 16.22
lane: factorial_mod_n
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('for n', q) => #1=s2
bind: #1=s1
signature: theorem t : Nat.factorial (#1 - 1) % #1 = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band16-beside-siblings.md:833 -->
```lane
stage: 16.23
lane: congruence_pair
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=s2 #2=s1 #3=s4 #4=s3
signature: theorem t : (∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ↔ x % ?2 = ?1) ∧ ?1 < ?2 := by
verdict: no solution => theorem t : ∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ↔ False := by
proof: (value) => constructor <;> omega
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

<!-- band16-beside-siblings.md:944 -->
```lane
stage: 16.24
lane: two_square_pairs
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Set (ℕ × ℕ)
wording: 0
bind: #1=s4
signature: theorem t : {(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = #1} = ?1 := by
proof: (value) => ext ⟨x, y⟩
proof: (value) => constructor
proof: (value) => · rintro ⟨h1, h2⟩
proof: (value) =>   have h3 : y ≤ {= isqrt(#1)} := by nlinarith
proof: (value) =>   interval_cases y <;> interval_cases x <;> simp_all
proof: (value) => · intro h4
proof: (value) =>   aesop
---
  intro v1 h
  exact h.symm.trans t
```

<!-- diophantine.md:452 -->
```lane
stage: 16.14
lane: first_solution square_d_reject
tool: lean
kind: value verdict
type: tuple
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=s2
signature: theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2 + 1} (?1, ?2) := by
verdict: no solution => theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2 + 1} = ∅ := by
proof: (value) => refine ⟨by norm_num, ?_⟩
proof: (value) => rintro ⟨x, y⟩ ⟨h1, h2⟩
proof: (value) => have h3 : ∀ y < ?2, 0 < y → ¬ IsSquare (#1 * y ^ 2 + 1) := by decide +kernel
proof: (value) => have h4 : ?2 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
proof: (value) => exact ⟨by nlinarith, h4⟩
proof: no solution => ext ⟨x, y⟩
proof: no solution => constructor
proof: no solution => · rintro ⟨h1, h2⟩
proof: no solution =>   have h3 : {= isqrt(#1)} * y < x := by nlinarith
proof: no solution =>   nlinarith
proof: no solution => · intro h4
proof: no solution =>   aesop
refute: no solution => exact fun h => h.subset t.1
refute: (value) => rintro ⟨v1, v2, h1⟩
refute: (value) => exact t.subset h1.1
---
  intro v1 v2 h
  exact Prod.mk.inj (h.unique t)
```

<!-- diophantine.md:540 -->
```lane
stage: 23.9
lane: first_solution square_d_reject
tool: lean
kind: value verdict
type: tuple
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=s2
signature: theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2 + 1} (?1, ?2) := by
verdict: no solution => theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2 + 1} = ∅ := by
proof: (value) => refine ⟨by norm_num, ?_⟩
proof: (value) => rintro ⟨x, y⟩ ⟨h1, h2⟩
proof: (value) => have h3 : ∀ y < ?2, 0 < y → ¬ IsSquare (#1 * y ^ 2 + 1) := by decide +kernel
proof: (value) => have h4 : ?2 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
proof: (value) => exact ⟨by nlinarith, h4⟩
proof: no solution => ext ⟨x, y⟩
proof: no solution => constructor
proof: no solution => · rintro ⟨h1, h2⟩
proof: no solution =>   have h3 : {= isqrt(#1)} * y < x := by nlinarith
proof: no solution =>   nlinarith
proof: no solution => · intro h4
proof: no solution =>   aesop
refute: no solution => exact fun h => h.subset t.1
refute: (value) => rintro ⟨v1, v2, h1⟩
refute: (value) => exact t.subset h1.1
---
  intro v1 v2 h
  exact Prod.mk.inj (h.unique t)
```

<!-- diophantine.md:651 -->
```lane
stage: 16.14
lane: next_solution
tool: lean
kind: value
type: tuple
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
bind: search('for D', q) => #1=s1 #2=s2 #3=s3
bind: search('Given the fundamental', q) => #1=s1 #2=s2 #3=s4
bind: #1=s5 #2=s6 #3=s2
signature: theorem t : IsLeast {(x, y) : ℕ × ℕ | #1 < x ∧ #2 < y ∧ x ^ 2 = #3 * y ^ 2 + 1} (?1, ?2) := by
proof: (value) => refine ⟨by norm_num, ?_⟩
proof: (value) => rintro ⟨x, y⟩ ⟨h1, h2, h3⟩
proof: (value) => have h4 : ∀ y < #2, 0 < y → ¬ IsSquare (#3 * y ^ 2 + 1) := by decide +kernel
proof: (value) => have h5 : ?2 ≤ y := by
proof: (value) =>   by_contra h6
proof: (value) =>   have h7 : #2 * x < #1 * y := by nlinarith
proof: (value) =>   have h8 : #3 * #2 * y < #1 * x := by nlinarith
proof: (value) =>   have h9 : #1 * y < #2 * x + #2 := by nlinarith
proof: (value) =>   exact h4 (#1 * y - #2 * x) (by omega) (by omega) ⟨#1 * x - #3 * #2 * y, by zify [h7.le, h8.le] at h3 ⊢; linear_combination -h3⟩
proof: (value) => exact ⟨by nlinarith, h5⟩
---
  intro v1 v2 h
  exact Prod.mk.inj (h.unique t)
```

<!-- diophantine.md:750 -->
```lane
stage: 23.9
lane: next_solution
tool: lean
kind: value
type: tuple
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
bind: search('for D', q) => #1=s1 #2=s2 #3=s3
bind: search('Given the fundamental', q) => #1=s1 #2=s2 #3=s4
bind: #1=s5 #2=s6 #3=s2
signature: theorem t : IsLeast {(x, y) : ℕ × ℕ | #1 < x ∧ #2 < y ∧ x ^ 2 = #3 * y ^ 2 + 1} (?1, ?2) := by
proof: (value) => refine ⟨by norm_num, ?_⟩
proof: (value) => rintro ⟨x, y⟩ ⟨h1, h2, h3⟩
proof: (value) => have h4 : ∀ y < #2, 0 < y → ¬ IsSquare (#3 * y ^ 2 + 1) := by decide +kernel
proof: (value) => have h5 : ?2 ≤ y := by
proof: (value) =>   by_contra h6
proof: (value) =>   have h7 : #2 * x < #1 * y := by nlinarith
proof: (value) =>   have h8 : #3 * #2 * y < #1 * x := by nlinarith
proof: (value) =>   have h9 : #1 * y < #2 * x + #2 := by nlinarith
proof: (value) =>   exact h4 (#1 * y - #2 * x) (by omega) (by omega) ⟨#1 * x - #3 * #2 * y, by zify [h7.le, h8.le] at h3 ⊢; linear_combination -h3⟩
proof: (value) => exact ⟨by nlinarith, h5⟩
---
  intro v1 v2 h
  exact Prod.mk.inj (h.unique t)
```

<!-- diophantine.md:808 -->
```lane
stage: 16.15
lane: zero_construct
tool: lean
kind: value
type: set
read: no solution => set()
read: ($0, 0) => {$0}
read: (0, $0) => {$0}
hole-type: Set ℕ
bind: search('y=0', q) => #1=q3 surface=1
bind: #1=q3 surface=2
signature: theorem t : {x : ℕ | x ^ 2 + 0 ^ 2 = #1} = ?1 := by
signature: theorem t : {y : ℕ | 0 ^ 2 + y ^ 2 = #1} = ?1 := by
proof: (value)#1 => ext x
proof: (value)#1 => constructor
proof: (value)#1 => · intro h1
proof: (value)#1 =>   have h2 : x ^ 2 + 0 ^ 2 = #1 := h1
proof: (value)#1 =>   have h3 : x ≤ {= isqrt(#1)} := by nlinarith
proof: (value)#1 =>   have h4 : {= isqrt(#1 - 1) + 1} ≤ x := by nlinarith
proof: (value)#1 =>   simp
proof: (value)#1 =>   omega
proof: (value)#1 => · intro h1
proof: (value)#1 =>   simp_all
proof: (value)#2 => ext y
proof: (value)#2 => constructor
proof: (value)#2 => · intro h1
proof: (value)#2 =>   have h2 : 0 ^ 2 + y ^ 2 = #1 := h1
proof: (value)#2 =>   have h3 : y ≤ {= isqrt(#1)} := by nlinarith
proof: (value)#2 =>   have h4 : {= isqrt(#1 - 1) + 1} ≤ y := by nlinarith
proof: (value)#2 =>   simp
proof: (value)#2 =>   omega
proof: (value)#2 => · intro h1
proof: (value)#2 =>   simp_all
---
  intro v1 h
  exact h.symm.trans t
```

<!-- diophantine.md:912 -->
```lane
stage: 16.15
lane: construct obstruct prime_3_mod4_obstruct
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Set (ℕ × ℕ)
wording: 0
bind: #1=s4
signature: theorem t : {(x, y) : ℕ × ℕ | x ≤ y ∧ x ^ 2 + y ^ 2 = #1} = ?1 := by
proof: (value) => ext ⟨x, y⟩
proof: (value) => constructor
proof: (value) => · rintro ⟨h1, h2⟩
proof: (value) =>   have h3 : y ≤ {= isqrt(#1)} := by nlinarith
proof: (value) =>   interval_cases y <;> interval_cases x <;> simp_all
proof: (value) => · intro h4
proof: (value) =>   aesop
---
  intro v1 h
  exact h.symm.trans t
```

<!-- diophantine.md:1009 -->
```lane
stage: 16.16
lane: bounded_unique parity_reject mod3_reject
tool: lean
kind: value
type: set
read: no solution => set()
read: [$0] => {$0}
read: $0 => {$0}
hole-type: Set (ℕ × ℕ)
wording: 0
bind: search('2\\^x\\+3\\^y', q) and n[3] == 0 => #1=s3 surface=1
bind: #1=s4 #2=s4 #3=s1 #4=s2 #5=s3 surface=2
signature: theorem t : {(x, y) : ℕ × ℕ | 2 ^ x + 3 ^ y = #1} = ?1 := by
signature: theorem t : {(x, y) : ℕ × ℕ | #1 ≤ x ∧ #2 ≤ y ∧ #3 ^ x + #4 ^ y = #5} = ?1 := by
proof: (value)#1 => ext ⟨x, y⟩
proof: (value)#1 => constructor
proof: (value)#1 => · intro h1
proof: (value)#1 =>   simp only [Set.mem_setOf_eq] at h1
proof: (value)#1 =>   have h2 : x < {= min(k for k in range(64) if 2 ** k > #1)} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (3 ^ y)] : 2 ^ x < 2 ^ {= min(k for k in range(64) if 2 ** k > #1)})
proof: (value)#1 =>   have h3 : y < {= min(k for k in range(64) if 3 ** k > #1)} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (2 ^ x)] : 3 ^ y < 3 ^ {= min(k for k in range(64) if 3 ** k > #1)})
proof: (value)#1 =>   interval_cases x <;> interval_cases y <;> simp_all
proof: (value)#1 => · intro h4
proof: (value)#1 =>   aesop
proof: (value)#2 => ext ⟨x, y⟩
proof: (value)#2 => constructor
proof: (value)#2 => · rintro ⟨h1, h2, h3⟩
proof: (value)#2 =>   obtain ⟨n, rfl⟩ := Nat.exists_eq_add_of_le h1
proof: (value)#2 =>   obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le h2
proof: (value)#2 =>   rw [pow_add, pow_add] at h3
proof: (value)#2 =>   omega
proof: (value)#2 => · intro h4
proof: (value)#2 =>   aesop
---
  intro v1 h
  exact h.symm.trans t
```

<!-- diophantine.md:1116 -->
```lane
stage: 23.11
lane: bounded_unique parity_reject mod3_reject
tool: lean
kind: value
type: set
read: no solution => set()
read: [$0] => {$0}
read: $0 => {$0}
hole-type: Set (ℕ × ℕ)
wording: 0
bind: search('2\\^x\\+3\\^y', q) and n[3] == 0 => #1=s3 surface=1
bind: #1=s4 #2=s4 #3=s1 #4=s2 #5=s3 surface=2
signature: theorem t : {(x, y) : ℕ × ℕ | 2 ^ x + 3 ^ y = #1} = ?1 := by
signature: theorem t : {(x, y) : ℕ × ℕ | #1 ≤ x ∧ #2 ≤ y ∧ #3 ^ x + #4 ^ y = #5} = ?1 := by
proof: (value)#1 => ext ⟨x, y⟩
proof: (value)#1 => constructor
proof: (value)#1 => · intro h1
proof: (value)#1 =>   simp only [Set.mem_setOf_eq] at h1
proof: (value)#1 =>   have h2 : x < {= min(k for k in range(64) if 2 ** k > #1)} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (3 ^ y)] : 2 ^ x < 2 ^ {= min(k for k in range(64) if 2 ** k > #1)})
proof: (value)#1 =>   have h3 : y < {= min(k for k in range(64) if 3 ** k > #1)} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (2 ^ x)] : 3 ^ y < 3 ^ {= min(k for k in range(64) if 3 ** k > #1)})
proof: (value)#1 =>   interval_cases x <;> interval_cases y <;> simp_all
proof: (value)#1 => · intro h4
proof: (value)#1 =>   aesop
proof: (value)#2 => ext ⟨x, y⟩
proof: (value)#2 => constructor
proof: (value)#2 => · rintro ⟨h1, h2, h3⟩
proof: (value)#2 =>   obtain ⟨n, rfl⟩ := Nat.exists_eq_add_of_le h1
proof: (value)#2 =>   obtain ⟨m, rfl⟩ := Nat.exists_eq_add_of_le h2
proof: (value)#2 =>   rw [pow_add, pow_add] at h3
proof: (value)#2 =>   omega
proof: (value)#2 => · intro h4
proof: (value)#2 =>   aesop
---
  intro v1 h
  exact h.symm.trans t
```

<!-- diophantine.md:1249 -->
```lane
stage: 16.16
lane: mod4_reject
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Set (ℕ × ℕ)
bind: #1=s4 #2=s5 #3=s1 #4=s2 #5=s3
signature: theorem t : {(x, y) : ℕ × ℕ | #1 ≤ x ∧ #2 ≤ y ∧ #3 ^ x + #4 ^ y = #5} = ?1 := by
proof: (value) => ext ⟨x, y⟩
proof: (value) => constructor
proof: (value) => · rintro ⟨h1, h2, h3⟩
proof: (value) =>   have h4 : x < {= min(k for k in range(64) if #3 ** k > #5)} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (#4 ^ y)] : #3 ^ x < #3 ^ {= min(k for k in range(64) if #3 ** k > #5)})
proof: (value) =>   have h5 : y < {= min(k for k in range(64) if #4 ** k > #5)} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (#3 ^ x)] : #4 ^ y < #4 ^ {= min(k for k in range(64) if #4 ** k > #5)})
proof: (value) =>   interval_cases x
proof: (value) =>   all_goals interval_cases y
proof: (value) =>   all_goals simp_all
proof: (value) => · intro h6
proof: (value) =>   aesop
---
  intro v1 h
  exact h.symm.trans t
```

<!-- diophantine.md:1395 -->
```lane
stage: 23.11
lane: mod4_reject
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Set (ℕ × ℕ)
bind: #1=s4 #2=s5 #3=s1 #4=s2 #5=s3
signature: theorem t : {(x, y) : ℕ × ℕ | #1 ≤ x ∧ #2 ≤ y ∧ #3 ^ x + #4 ^ y = #5} = ?1 := by
proof: (value) => ext ⟨x, y⟩
proof: (value) => constructor
proof: (value) => · rintro ⟨h1, h2, h3⟩
proof: (value) =>   have h4 : x < {= min(k for k in range(64) if #3 ** k > #5)} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (#4 ^ y)] : #3 ^ x < #3 ^ {= min(k for k in range(64) if #3 ** k > #5)})
proof: (value) =>   have h5 : y < {= min(k for k in range(64) if #4 ** k > #5)} := (Nat.pow_lt_pow_iff_right (by norm_num)).1 (by linarith [Nat.zero_le (#3 ^ x)] : #4 ^ y < #4 ^ {= min(k for k in range(64) if #4 ** k > #5)})
proof: (value) =>   interval_cases x
proof: (value) =>   all_goals interval_cases y
proof: (value) =>   all_goals simp_all
proof: (value) => · intro h6
proof: (value) =>   aesop
---
  intro v1 h
  exact h.symm.trans t
```

<!-- diophantine.md:1479 -->
```lane
stage: 23.8
lane: positive_gate second_root_descent integrality_gate minimality_contradiction
tool: lean
kind: value
type: int
hole-type: ℤ
bind: search('paired with', q) => #1=s2 #2=s1 surface=2
bind: search('root of', q) => #1=s2 #2=s3 surface=3
bind: search('Check the|for sum|move from root', q) => #1=s1 #2=s2 surface=2
bind: #1=s1 #2=s2 #3=s3 surface=1
signature: theorem t : IsLeast {v : ℤ | v ^ 2 - #1 * v + #2 = 0 ∧ v ≠ #3} ?1 := by
signature: theorem t : IsLeast {v : ℤ | v ^ 2 - #1 * v + (#1 * #2 - #2 ^ 2) = 0 ∧ v ≠ #2} ?1 := by
signature: theorem t : IsLeast {t : ℤ | t ^ 2 - #1 * t + #2 = 0} ?1 := by
proof: (value)#1 => refine ⟨by norm_num, ?_⟩
proof: (value)#1 => rintro v ⟨h1, h2⟩
proof: (value)#1 => have h3 : (v - ?1) * (v - #3) = 0 := by linear_combination h1
proof: (value)#1 => rcases mul_eq_zero.1 h3 with h4 | h4 <;> omega
proof: (value)#2 => refine ⟨by norm_num, ?_⟩
proof: (value)#2 => rintro v ⟨h1, h2⟩
proof: (value)#2 => have h3 : (v - ?1) * (v - #2) = 0 := by linear_combination h1
proof: (value)#2 => rcases mul_eq_zero.1 h3 with h4 | h4 <;> omega
proof: (value)#3 => refine ⟨by norm_num, ?_⟩
proof: (value)#3 => rintro t h1
proof: (value)#3 => have h2 : (t - ?1) * (t - {= #1 - ?1}) = 0 := by linear_combination h1.out
proof: (value)#3 => rcases mul_eq_zero.1 h2 with h3 | h3 <;> omega
---
  intro v1 h
  exact h.unique t
```

<!-- diophantine.md:1653 -->
```lane
stage: 23.10
lane: obstruct
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('^Show', q) => #1=s1 #2=s2
bind: #1=s2 #2=s1
signature: theorem t : #1 % #2 = ?1 ∧ ¬ ∃ x y : ZMod #2, x ^ 2 + y ^ 2 = #1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.1.symm.trans t.1
```

<!-- diophantine.md:1705 -->
```lane
stage: 23.10
lane: factor_3mod4_obstruct
tool: lean
kind: value
type: set
read: $0 => {$0}
hole-type: Finset ℕ
bind: search('^Show', q) => #1=s1
bind: #1=s3
signature: theorem t : {p ∈ Nat.primeFactors #1 | p % 4 = 3 ∧ Odd (padicValNat p #1)} = ?1 ∧ ¬ ∃ x y : ℕ, #1 = x ^ 2 + y ^ 2 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.1.symm.trans t.1
```

<!-- diophantine.md:1879 -->
```lane
stage: 16.14
lane: negative_d_reject
tool: lean
kind: verdict
bind: #1=s2
verdict: no solution => theorem t : {(x, y) : ℤ × ℤ | 0 < x ∧ 0 < y ∧ x ^ 2 - (#1) * y ^ 2 = 1} = ∅ := by
proof: no solution => ext ⟨x, y⟩
proof: no solution => constructor
proof: no solution => · rintro ⟨h1, h2, h3⟩
proof: no solution =>   nlinarith
proof: no solution => · intro h4
proof: no solution =>   aesop
```

<!-- diophantine.md:1918 -->
```lane
stage: 23.9
lane: negative_d_reject
tool: lean
kind: verdict
bind: #1=s2
verdict: no solution => theorem t : {(x, y) : ℤ × ℤ | 0 < x ∧ 0 < y ∧ x ^ 2 - (#1) * y ^ 2 = 1} = ∅ := by
proof: no solution => ext ⟨x, y⟩
proof: no solution => constructor
proof: no solution => · rintro ⟨h1, h2, h3⟩
proof: no solution =>   nlinarith
proof: no solution => · intro h4
proof: no solution =>   aesop
```

<!-- recognition-descent-assembly.md:329 -->
```lane
stage: 23.12
lane: crt_then_euler
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s2 #2=s1 #3=s4 #4=s3 #5=s7 #6=s5 #7=s6
signature: theorem t : (∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ↔ x % #5 = 17) ∧ 17 < #5 ∧ Nat.Coprime #6 #5 ∧ #6 ^ #7 % #5 = ?1 := by
proof: (value) => exact ⟨by omega, by decide +kernel⟩
---
  intro v1 h
  exact h.2.2.2.symm.trans t.2.2.2
```

<!-- recognition-descent-assembly.md:398 -->
```lane
stage: 23.12
lane: lte_then_residue
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s2 #2=s3 #3=s1 #4=s7
signature: theorem t : Odd #1 ∧ Even #2 ∧ padicValNat #3 (#1 ^ #2 - #4) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.2.2.symm.trans t.2.2
```

<!-- recognition-descent-assembly.md:442 -->
```lane
stage: 23.12
lane: pell_then_modular
tool: lean
kind: value
type: tuple
read: ($0, $1) => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=s2
signature: theorem t : IsLeast {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2 + 1} (?1, ?2) := by
proof: (value) => refine ⟨by norm_num, ?_⟩
proof: (value) => rintro ⟨x, y⟩ ⟨h1, h2⟩
proof: (value) => have h3 : ∀ y < ?2, 0 < y → ¬ IsSquare (#1 * y ^ 2 + 1) := by decide +kernel
proof: (value) => have h4 : ?2 ≤ y := not_lt.1 fun h5 => h3 y h5 h1 ⟨x, h2.symm.trans (sq x)⟩
proof: (value) => exact ⟨by nlinarith, h4⟩
---
  intro v1 v2 h
  exact Prod.mk.inj (h.unique t)
```

<!-- recognition-descent-assembly.md:537 -->
```lane
stage: 23.12
lane: residue_then_descent
tool: lean
kind: value
type: set
read: no solution => set()
hole-type: Set (ℕ × ℕ)
bind: #1=s2
signature: theorem t : {(x, y) : ℕ × ℕ | 0 < y ∧ x ^ 2 = #1 * y ^ 2} = ?1 := by
proof: (value) => ext ⟨x, y⟩
proof: (value) => constructor
proof: (value) => · rintro ⟨h1, h2⟩
proof: (value) =>   apply Nat.Prime.irrational_sqrt (by norm_num : Nat.Prime #1) ⟨(x : ℚ) / y, ?_⟩
proof: (value) =>   have h3 : (x : ℝ) ^ 2 = #1 * (y : ℝ) ^ 2 := by exact_mod_cast h2
proof: (value) =>   push_cast
proof: (value) =>   rw [← Real.sqrt_sq (by positivity : (0 : ℝ) ≤ x / y), div_pow, h3]
proof: (value) =>   field_simp
proof: (value) => · intro h4
proof: (value) =>   aesop
---
  intro v1 h
  exact h.symm.trans t
```

<!-- theorem-families.md:647 -->
```lane
stage: 16.9
lane: compatible_pair incompatible_pair same_modulus_conflict
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
bind: search('Merge the', q) => #1=s2 #2=s1 #3=s4 #4=s3 surface=2
bind: #1=s2 #2=s1 #3=s4 #4=s3 surface=1
signature: theorem t : (∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ↔ x % ?2 = ?1) ∧ ?1 < ?2 := by
signature: theorem t : (∀ n : ℕ, n % #1 = #2 ∧ n % #3 = #4 ↔ n % ?2 = ?1) ∧ ?1 < ?2 := by
verdict: no solution => theorem t : ∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ↔ False := by
verdict: no solution => theorem t : ∀ n : ℕ, n % #1 = #2 ∧ n % #3 = #4 ↔ False := by
proof: (value) => constructor <;> omega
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

<!-- theorem-families.md:885 -->
```lane
stage: 23.3
lane: compatible_graph incompatible_graph duplicate_node shared_gcd_chain
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=s2 #2=s1 #3=s4 #4=s3 #5=s6 #6=s5
signature: theorem t : (∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ∧ x % #5 = #6 ↔ x % ?2 = ?1) ∧ ?1 < ?2 := by
verdict: no solution => theorem t : ∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ∧ x % #5 = #6 ↔ False := by
proof: (value) => constructor <;> omega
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

<!-- theorem-families.md:1074 -->
```lane
stage: 16.10
lane: inverse_exists inverse_blocked linear_congruence_many
tool: lean
kind: value
type: set
read: no inverse => set()
read: {$0} => {$0}
read: $0 => {$0}
hole-type: Finset ℕ
bind: #1=s3 #2=s1 #3=s2
signature: theorem t : (Finset.range #1).filter (fun x : ℕ => #2 * x % #1 = #3 % #1) = ?1 := by
proof: (value) => decide +kernel
exclude: search('zero, one, or many', q)
---
  intro v1 h
  exact h.symm.trans t
```

<!-- theorem-families.md:1206 -->
```lane
stage: 23.2
lane: inverse_exists inverse_blocked linear_congruence_many linear_congruence_none
tool: lean
kind: value
type: set
read: no inverse => set()
read: no solution => set()
read: {$0} => {$0}
read: $0 => {$0}
hole-type: Finset ℕ
bind: #1=s3 #2=s1 #3=s2
signature: theorem t : (Finset.range #1).filter (fun x : ℕ => #2 * x % #1 = #3 % #1) = ?1 := by
proof: (value) => decide +kernel
exclude: search('zero, one, or many', q)
---
  intro v1 h
  exact h.symm.trans t
```

<!-- theorem-families.md:1614 -->
```lane
stage: 16.11
lane: euler_valid euler_invalid
tool: lean
kind: value verdict
type: int
hole-type: ℕ
bind: #1=s1 #2=s3 #3=s2
signature: theorem t : Nat.Coprime #1 #2 ∧ #1 ^ #3 % #2 = ?1 := by
verdict: Euler invalid => theorem t : ¬ ∃ r : ℕ, Nat.Coprime #1 #2 ∧ #1 ^ #3 % #2 = r := by
proof: (value) => decide +kernel
proof: Euler invalid => rintro ⟨r, h1, h2⟩
proof: Euler invalid => exact absurd h1 (by decide +kernel)
refute: Euler invalid => exact fun h => h ⟨?1, t⟩
refute: (value) => exact fun ⟨v1, h⟩ => t ⟨#1 ^ #3 % #2, h.1, rfl⟩
exclude: search('before computing the residue', q)
---
  intro v1 h
  exact h.2.symm.trans t.2
```

<!-- theorem-families.md:1709 -->
```lane
stage: 16.11
lane: fermat_prime
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s2 #3=s3
signature: theorem t : Nat.Prime #1 ∧ #2 ^ #3 % #1 = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.2.symm.trans t.2
```

<!-- theorem-families.md:1764 -->
```lane
stage: 16.11
lane: wilson_prime
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s3
signature: theorem t : Nat.Prime #1 ∧ Nat.factorial (#1 - #2) % #1 = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.2.symm.trans t.2
```

<!-- theorem-families.md:1817 -->
```lane
stage: 23.1
lane: euler_valid euler_invalid
tool: lean
kind: value verdict
type: int
hole-type: ℕ
bind: #1=s1 #2=s3 #3=s2
signature: theorem t : Nat.Coprime #1 #2 ∧ #1 ^ #3 % #2 = ?1 := by
verdict: Euler invalid => theorem t : ¬ ∃ r : ℕ, Nat.Coprime #1 #2 ∧ #1 ^ #3 % #2 = r := by
proof: (value) => decide +kernel
proof: Euler invalid => rintro ⟨r, h1, h2⟩
proof: Euler invalid => exact absurd h1 (by decide +kernel)
refute: Euler invalid => exact fun h => h ⟨?1, t⟩
refute: (value) => exact fun ⟨v1, h⟩ => t ⟨#1 ^ #3 % #2, h.1, rfl⟩
exclude: search('before computing the residue', q)
---
  intro v1 h
  exact h.2.symm.trans t.2
```

<!-- theorem-families.md:1875 -->
```lane
stage: 23.1
lane: fermat_prime
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s2 #3=s3
signature: theorem t : Nat.Prime #1 ∧ #2 ^ #3 % #1 = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.2.symm.trans t.2
```

<!-- theorem-families.md:1908 -->
```lane
stage: 23.1
lane: wilson_prime
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s3
signature: theorem t : Nat.Prime #1 ∧ Nat.factorial (#1 - #2) % #1 = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.2.symm.trans t.2
```

<!-- theorem-families.md:1959 -->
```lane
stage: 16.13
lane: full_residue_table
tool: lean
kind: value
type: set
hole-type: Finset ℕ
bind: #1=s1
signature: theorem t : (Finset.range #1).image (fun n : ℕ => n ^ 2 % #1) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- theorem-families.md:2010 -->
```lane
stage: 16.13
lane: small_table legendre_reject zero_residue
tool: lean
kind: verdict
bind: #1=s3 #2=s2
verdict: solution exists => theorem t : ∃ x : ZMod #1, x ^ 2 = #2 := by
verdict: no solution => theorem t : ¬ ∃ x : ZMod #1, x ^ 2 = #2 := by
proof: no solution => decide +kernel
proof: solution exists => decide +kernel
```

<!-- theorem-families.md:2117 -->
```lane
stage: 23.5
lane: full_residue_table
tool: lean
kind: value
type: set
hole-type: Finset ℕ
bind: #1=s1
signature: theorem t : (Finset.range #1).image (fun n : ℕ => n ^ 2 % #1) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- theorem-families.md:2150 -->
```lane
stage: 23.5
lane: small_table legendre_reject zero_residue
tool: lean
kind: verdict
bind: #1=s3 #2=s2
verdict: solution exists => theorem t : ∃ x : ZMod #1, x ^ 2 = #2 := by
verdict: no solution => theorem t : ¬ ∃ x : ZMod #1, x ^ 2 = #2 := by
proof: no solution => decide +kernel
proof: solution exists => decide +kernel
```

<!-- zero-term-square.md:104 -->
```lane
stage: 16.25
lane: zero_term_square
tool: lean
kind: value
type: set
read: no solution => set()
read: ($0, 0) => {$0}
read: (0, $0) => {$0}
hole-type: Set ℕ
bind: search('y=0', q) => #1=q3 surface=1
bind: #1=q3 surface=2
signature: theorem t : {x : ℕ | x ^ 2 + 0 ^ 2 = #1} = ?1 := by
signature: theorem t : {y : ℕ | 0 ^ 2 + y ^ 2 = #1} = ?1 := by
proof: (value)#1 => ext x
proof: (value)#1 => constructor
proof: (value)#1 => · intro h1
proof: (value)#1 =>   have h2 : x ^ 2 + 0 ^ 2 = #1 := h1
proof: (value)#1 =>   have h3 : x ≤ {= isqrt(#1)} := by nlinarith
proof: (value)#1 =>   have h4 : {= isqrt(#1 - 1) + 1} ≤ x := by nlinarith
proof: (value)#1 =>   simp
proof: (value)#1 =>   omega
proof: (value)#1 => · intro h1
proof: (value)#1 =>   simp_all
proof: (value)#2 => ext y
proof: (value)#2 => constructor
proof: (value)#2 => · intro h1
proof: (value)#2 =>   have h2 : 0 ^ 2 + y ^ 2 = #1 := h1
proof: (value)#2 =>   have h3 : y ≤ {= isqrt(#1)} := by nlinarith
proof: (value)#2 =>   have h4 : {= isqrt(#1 - 1) + 1} ≤ y := by nlinarith
proof: (value)#2 =>   simp
proof: (value)#2 =>   omega
proof: (value)#2 => · intro h1
proof: (value)#2 =>   simp_all
---
  intro v1 h
  exact h.symm.trans t
```
