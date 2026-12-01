# Lean verdict template lanes of bands 24-27 before Spec 03 T-606 (fixture)

The lane blocks below are the template lanes (`signature:`/`verdict:`/`proof:`/`bind:`) that W-VD replaced with op lanes on 2026-10-01 (Spec 03 T-606 verdict lanes, T-608 band 15), copied from HEAD 06882b4. `lean_templates.family()` puts them in place of the op lanes for the builder, recipe and check tests. Do not edit: a change here is a change to the reference, not to the corpus.

<!-- band-24-27-proof-machinery/proof-machinery-siblings.md:581 -->
```lane
stage: 27.16
lane: incidence_on_circle
tool: lean
kind: verdict
bind: search('^For O=', q) => #1=s4 #2=s5 #3=s1 #4=s2 #5=q3
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=q5
verdict: on_circle(P, O) => theorem t : dist (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[#3, #4] ^ 2 = #5 := by
verdict: ¬on_circle(P, O) => theorem t : ¬ dist (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[#3, #4] ^ 2 = #5 := by
proof: on_circle(P, O) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
proof: ¬on_circle(P, O) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
```

<!-- band-24-27-proof-machinery/proof-machinery-siblings.md:648 -->
```lane
stage: 27.16
lane: incidence_foot
tool: lean
kind: verdict
bind: search('^(Is|Decide whether) F=', q) => #1=s5 #2=s6 #3=s7 #4=s8 #5=s3 #6=s4 #7=s1 #8=s2
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6 #7=s7 #8=s8
verdict: foot(F, Q, AB) => theorem t (A B Q F : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : B = !₂[#3, #4]) (h3 : Q = !₂[#5, #6]) (h4 : F = !₂[#7, #8]) : (F 0 - A 0) * (B 1 - A 1) - (F 1 - A 1) * (B 0 - A 0) = 0 ∧ (Q 0 - F 0) * (B 0 - A 0) + (Q 1 - F 1) * (B 1 - A 1) = 0 := by
verdict: ¬foot(F, Q, AB) => theorem t (A B Q F : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : B = !₂[#3, #4]) (h3 : Q = !₂[#5, #6]) (h4 : F = !₂[#7, #8]) : ¬ ((F 0 - A 0) * (B 1 - A 1) - (F 1 - A 1) * (B 0 - A 0) = 0 ∧ (Q 0 - F 0) * (B 0 - A 0) + (Q 1 - F 1) * (B 1 - A 1) = 0) := by
proof: foot(F, Q, AB) => subst h1 h2 h3 h4
proof: foot(F, Q, AB) => norm_num
proof: ¬foot(F, Q, AB) => subst h1 h2 h3 h4
proof: ¬foot(F, Q, AB) => norm_num
```

<!-- band-24-27-proof-machinery/proof-machinery-siblings.md:720 -->
```lane
stage: 27.16
lane: incidence_midpoint
tool: lean
kind: verdict
bind: search('^(Is|Does) M=', q) => #1=s3 #2=s4 #3=s5 #4=s6 #5=s1 #6=s2
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6
verdict: midpoint(M, A, B) => theorem t : (!₂[#5, #6] : EuclideanSpace ℝ (Fin 2)) = midpoint ℝ !₂[#1, #2] !₂[#3, #4] := by
verdict: ¬midpoint(M, A, B) => theorem t : ¬ (!₂[#5, #6] : EuclideanSpace ℝ (Fin 2)) = midpoint ℝ !₂[#1, #2] !₂[#3, #4] := by
proof: midpoint(M, A, B) => norm_num [PiLp.ext_iff, Fin.forall_fin_two, midpoint_eq_smul_add]
proof: ¬midpoint(M, A, B) => norm_num [PiLp.ext_iff, Fin.forall_fin_two, midpoint_eq_smul_add]
```

<!-- band-24-27-proof-machinery/proof-machinery.md:1677 -->
```lane
stage: 25.6
lane: core
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
bind: search('it or', q) => #1=s3 #2=s1 #3=s5 #4=s2
bind: #1=s1 #2=s2 #3=s3 #4=s4
signature: theorem t : (∀ x : ℕ, x % #2 = #1 ∧ x % #4 = #3 ↔ x % ?2 = ?1) ∧ ?1 < ?2 := by
verdict: no solution => theorem t : ∀ x : ℕ, x % #2 = #1 ∧ x % #4 = #3 ↔ False := by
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

<!-- band-24-27-proof-machinery/proof-machinery.md:2094 -->
```lane
stage: 25.13
lane: coprime_descent square_multiplier_reject
tool: lean
kind: verdict
bind: search('multiplier', q) => #1=q1
bind: #1=q2
verdict: ∄ ℤ⁺ solution => theorem t : ¬ ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = #1 * y ^ 2 := by
verdict: descent invalid => theorem t : ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ Nat.gcd x y = 1 ∧ x ^ 2 = #1 * y ^ 2 := by
proof: descent invalid => exact ⟨{= isqrt(#1)}, 1, by decide +kernel⟩
proof: ∄ ℤ⁺ solution => rintro ⟨x, y, h1, h2, h3, h4⟩
proof: ∄ ℤ⁺ solution => have h5 : Nat.Prime #1 := by decide +kernel
proof: ∄ ℤ⁺ solution => obtain ⟨z, rfl⟩ := h5.dvd_of_dvd_pow (h4 ▸ dvd_mul_right #1 (y ^ 2))
proof: ∄ ℤ⁺ solution => have h6 : y ^ 2 = #1 * z ^ 2 := by nlinarith
proof: ∄ ℤ⁺ solution => have h7 : #1 ∣ y := h5.dvd_of_dvd_pow (h6 ▸ dvd_mul_right #1 (z ^ 2))
proof: ∄ ℤ⁺ solution => exact absurd (Nat.eq_one_of_dvd_coprimes h3 (dvd_mul_right #1 z) h7) (by norm_num)
exclude: not search('coprime|gcd|primitive', q)
```

<!-- band-24-27-proof-machinery/proof-machinery.md:2665 -->
```lane
stage: 26.9
lane: even_descent square_multiplier_reject
tool: lean
kind: verdict
bind: search('Is sqrt', q) => #1=s1
bind: #1=s2
verdict: ∄ ℤ⁺ solution => theorem t : ¬ ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ x ^ 2 = #1 * y ^ 2 := by
verdict: descent invalid => theorem t : ∃ x y : ℕ, 0 < x ∧ 0 < y ∧ x ^ 2 = #1 * y ^ 2 := by
proof: descent invalid => exact ⟨{= isqrt(#1)}, 1, by decide +kernel⟩
proof: ∄ ℤ⁺ solution => rintro ⟨x, y, -, h1, h2⟩
proof: ∄ ℤ⁺ solution => induction x using Nat.strong_induction_on generalizing y with
proof: ∄ ℤ⁺ solution => | _ x ih =>
proof: ∄ ℤ⁺ solution =>   obtain ⟨z, rfl⟩ := Nat.prime_two.dvd_of_dvd_pow (h2 ▸ dvd_mul_right #1 (y ^ 2))
proof: ∄ ℤ⁺ solution =>   have h3 : y ^ 2 = #1 * z ^ 2 := by nlinarith
proof: ∄ ℤ⁺ solution =>   exact ih y (by nlinarith) z (by nlinarith) h3
exclude: search('Classify x', q)
```

<!-- band-24-27-proof-machinery/proof-machinery.md:3073 -->
```lane
stage: 27.1
lane: core
tool: lean
kind: verdict
bind: #1=s1 #10=s10 #11=s11 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6 #7=s7 #8=s8 #9=s9
verdict: nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²) => theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : B = !₂[#3, #4]) (h3 : C = !₂[#5, #6]) : (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 ∧ B ≠ C ∧ dist (!₂[#10, #11] : EuclideanSpace ℝ (Fin 2)) !₂[#7, #8] ^ 2 = #9 := by
verdict: degenerate: A∈line(BC) => theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : B = !₂[#3, #4]) (h3 : C = !₂[#5, #6]) : (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) = 0 ∧ B ≠ C ∧ dist (!₂[#10, #11] : EuclideanSpace ℝ (Fin 2)) !₂[#7, #8] ^ 2 = #9 := by
verdict: degenerate: D∉circle(O,r²) => theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : B = !₂[#3, #4]) (h3 : C = !₂[#5, #6]) : (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 ∧ B ≠ C ∧ dist (!₂[#10, #11] : EuclideanSpace ℝ (Fin 2)) !₂[#7, #8] ^ 2 ≠ #9 := by
proof: degenerate: A∈line(BC) => subst h1 h2 h3
proof: degenerate: A∈line(BC) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq, PiLp.ext_iff, Fin.forall_fin_two]
proof: degenerate: D∉circle(O,r²) => subst h1 h2 h3
proof: degenerate: D∉circle(O,r²) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq, PiLp.ext_iff, Fin.forall_fin_two]
proof: nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²) => subst h1 h2 h3
proof: nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq, PiLp.ext_iff, Fin.forall_fin_two]
refute: nondeg: A∉line(BC) ∧ B≠C ∧ D∈circle(O,r²) => intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; tauto
refute: degenerate: A∈line(BC) => intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; tauto
refute: degenerate: D∉circle(O,r²) => intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; tauto
```

<!-- band-24-27-proof-machinery/proof-machinery.md:3172 -->
```lane
stage: 27.2
lane: on_line between
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6
verdict: on_line(P,A,B) => theorem t (A B P : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : B = !₂[#3, #4]) (h3 : P = !₂[#5, #6]) : (P 0 - A 0) * (B 1 - A 1) - (P 1 - A 1) * (B 0 - A 0) = 0 ∧ ((P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1) < 0 ∨ dist B A ^ 2 < (P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1)) := by
verdict: between(P,A,B) => theorem t (A B P : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : B = !₂[#3, #4]) (h3 : P = !₂[#5, #6]) : (P 0 - A 0) * (B 1 - A 1) - (P 1 - A 1) * (B 0 - A 0) = 0 ∧ 0 < (P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1) ∧ (P 0 - A 0) * (B 0 - A 0) + (P 1 - A 1) * (B 1 - A 1) < dist B A ^ 2 := by
proof: between(P,A,B) => subst h1 h2 h3
proof: between(P,A,B) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
proof: on_line(P,A,B) => subst h1 h2 h3
proof: on_line(P,A,B) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
refute: on_line(P,A,B) => exact fun h => absurd (h _ _ _ rfl rfl rfl) (by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq])
refute: between(P,A,B) => exact fun h => absurd (h _ _ _ rfl rfl rfl) (by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq])
```

<!-- band-24-27-proof-machinery/proof-machinery.md:3266 -->
```lane
stage: 27.2
lane: on_circle
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5
verdict: on_circle(P, O) => theorem t : dist (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[#3, #4] ^ 2 = #5 := by
verdict: ¬on_circle(P, O) => theorem t : ¬ dist (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) !₂[#3, #4] ^ 2 = #5 := by
proof: on_circle(P, O) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
proof: ¬on_circle(P, O) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
```

<!-- band-24-27-proof-machinery/proof-machinery.md:3297 -->
```lane
stage: 27.2
lane: foot
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s3 #6=s6 #7=s7 #8=s8
verdict: foot(F, Q, AB) => theorem t (A B Q F : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : B = !₂[#3, #4]) (h3 : Q = !₂[#5, #6]) (h4 : F = !₂[#7, #8]) : (F 0 - A 0) * (B 1 - A 1) - (F 1 - A 1) * (B 0 - A 0) = 0 ∧ (Q 0 - F 0) * (B 0 - A 0) + (Q 1 - F 1) * (B 1 - A 1) = 0 := by
verdict: ¬foot(F, Q, AB) => theorem t (A B Q F : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : B = !₂[#3, #4]) (h3 : Q = !₂[#5, #6]) (h4 : F = !₂[#7, #8]) : ¬ ((F 0 - A 0) * (B 1 - A 1) - (F 1 - A 1) * (B 0 - A 0) = 0 ∧ (Q 0 - F 0) * (B 0 - A 0) + (Q 1 - F 1) * (B 1 - A 1) = 0) := by
proof: foot(F, Q, AB) => subst h1 h2 h3 h4
proof: foot(F, Q, AB) => norm_num
proof: ¬foot(F, Q, AB) => subst h1 h2 h3 h4
proof: ¬foot(F, Q, AB) => norm_num
```

<!-- band-24-27-proof-machinery/proof-machinery.md:3331 -->
```lane
stage: 27.2
lane: midpoint
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3 #4=q2 #5=s5 #6=s6
verdict: midpoint(M, A, B) => theorem t : (!₂[#5, #6] : EuclideanSpace ℝ (Fin 2)) = midpoint ℝ !₂[#1, #2] !₂[#3, #4] := by
verdict: ¬midpoint(M, A, B) => theorem t : ¬ (!₂[#5, #6] : EuclideanSpace ℝ (Fin 2)) = midpoint ℝ !₂[#1, #2] !₂[#3, #4] := by
proof: midpoint(M, A, B) => norm_num [PiLp.ext_iff, Fin.forall_fin_two, midpoint_eq_smul_add]
proof: ¬midpoint(M, A, B) => norm_num [PiLp.ext_iff, Fin.forall_fin_two, midpoint_eq_smul_add]
```

<!-- band-24-27-proof-machinery/proof-machinery.md:3364 -->
```lane
stage: 27.3
lane: perpendicular parallel
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3 #4=s4
verdict: u⟂v => theorem t (u v : EuclideanSpace ℝ (Fin 2)) (h1 : u = !₂[#1, #2]) (h2 : v = !₂[#3, #4]) : u 0 * v 0 + u 1 * v 1 = 0 := by
verdict: u∥v => theorem t (u v : EuclideanSpace ℝ (Fin 2)) (h1 : u = !₂[#1, #2]) (h2 : v = !₂[#3, #4]) : u 0 * v 1 - u 1 * v 0 = 0 := by
proof: u∥v => subst h1 h2
proof: u∥v => norm_num
proof: u⟂v => subst h1 h2
proof: u⟂v => norm_num
refute: u⟂v => exact fun h => absurd (h _ _ rfl rfl) (by norm_num)
refute: u∥v => exact fun h => absurd (h _ _ rfl rfl) (by norm_num)
```

<!-- band-24-27-proof-machinery/proof-machinery.md:3512 -->
```lane
stage: 27.5
lane: core
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6 #7=s7 #8=s8
verdict: concyclic(A,B,C,D) => theorem t : ∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[#3, #4], !₂[#5, #6], !₂[#7, #8]], dist P Q = dist (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) Q := by
verdict: not_concyclic(A,B,C,D) => theorem t : ¬ ∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[#3, #4], !₂[#5, #6], !₂[#7, #8]], dist P Q = dist (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) Q := by
proof: concyclic(A,B,C,D) => refine ⟨!₂[{= ((#1 * #1 + #2 * #2) * (#4 - #6) + (#3 * #3 + #4 * #4) * (#6 - #2) + (#5 * #5 + #6 * #6) * (#2 - #4)) / (2 * (#1 * (#4 - #6) + #3 * (#6 - #2) + #5 * (#2 - #4)))}, {= ((#1 * #1 + #2 * #2) * (#5 - #3) + (#3 * #3 + #4 * #4) * (#1 - #5) + (#5 * #5 + #6 * #6) * (#3 - #1)) / (2 * (#1 * (#4 - #6) + #3 * (#6 - #2) + #5 * (#2 - #4)))}], ?_⟩
proof: concyclic(A,B,C,D) => norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq]
proof: not_concyclic(A,B,C,D) => rintro ⟨Q, h1⟩
proof: not_concyclic(A,B,C,D) => simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h1
proof: not_concyclic(A,B,C,D) => linarith [h1.1, h1.2.1, h1.2.2]
```

<!-- band-24-27-proof-machinery/proof-machinery.md:3589 -->
```lane
stage: 27.6
lane: core
tool: lean
kind: verdict
bind: #1=s1 #10=s10 #11=s11 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6 #7=s7 #8=s8 #9=s9
verdict: cyclic(ABCD) => theorem t : ∀ P ∈ [!₂[#4, #5], !₂[#6, #7], !₂[#8, #9], !₂[#10, #11]], dist P (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) ^ 2 = #3 := by
verdict: not_cyclic(ABCD) => theorem t : ¬ ∀ P ∈ [!₂[#4, #5], !₂[#6, #7], !₂[#8, #9], !₂[#10, #11]], dist P (!₂[#1, #2] : EuclideanSpace ℝ (Fin 2)) ^ 2 = #3 := by
proof: cyclic(ABCD) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
proof: not_cyclic(ABCD) => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
```

<!-- band-24-27-proof-machinery/proof-machinery.md:3759 -->
```lane
stage: 27.14
lane: core
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3 #4=s2 #5=s5 #6=s6 #7=s7
verdict: tangent => theorem t (p q center : EuclideanSpace ℝ (Fin 2)) (h1 : p = !₂[#1, #2]) (h2 : q = !₂[#3, #4]) (h3 : center = !₂[#5, #6]) : ((q 0 - p 0) * (center 1 - p 1) - (q 1 - p 1) * (center 0 - p 0)) ^ 2 - #7 * dist q p ^ 2 = 0 := by
verdict: secant => theorem t (p q center : EuclideanSpace ℝ (Fin 2)) (h1 : p = !₂[#1, #2]) (h2 : q = !₂[#3, #4]) (h3 : center = !₂[#5, #6]) : ((q 0 - p 0) * (center 1 - p 1) - (q 1 - p 1) * (center 0 - p 0)) ^ 2 - #7 * dist q p ^ 2 < 0 := by
verdict: disjoint => theorem t (p q center : EuclideanSpace ℝ (Fin 2)) (h1 : p = !₂[#1, #2]) (h2 : q = !₂[#3, #4]) (h3 : center = !₂[#5, #6]) : ((q 0 - p 0) * (center 1 - p 1) - (q 1 - p 1) * (center 0 - p 0)) ^ 2 - #7 * dist q p ^ 2 > 0 := by
proof: disjoint => subst h1 h2 h3
proof: disjoint => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
proof: secant => subst h1 h2 h3
proof: secant => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
proof: tangent => subst h1 h2 h3
proof: tangent => norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
refute: tangent => intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; linarith
refute: secant => intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; linarith
refute: disjoint => intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; linarith
```

<!-- band-24-27-proof-machinery/proof-machinery.md:3858 -->
```lane
stage: 27.15
lane: core
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6 #7=s7 #8=s8 #9=s9 #10=s10 #11=s11 #12=s12 #13=s13
verdict: cyclic(ABCD) ∧ tangent(A,⊙O) => theorem t (A O T : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : O = !₂[#9, #10]) (h3 : T = !₂[#12, #13]) : (∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[#3, #4], !₂[#5, #6], !₂[#7, #8]], dist P Q = dist A Q) ∧ ((T 0 - A 0) * (O 1 - A 1) - (T 1 - A 1) * (O 0 - A 0)) ^ 2 - #11 * dist T A ^ 2 = 0 := by
verdict: cyclic(ABCD) ∧ ¬tangent(A,⊙O) => theorem t (A O T : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : O = !₂[#9, #10]) (h3 : T = !₂[#12, #13]) : (∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[#3, #4], !₂[#5, #6], !₂[#7, #8]], dist P Q = dist A Q) ∧ ((T 0 - A 0) * (O 1 - A 1) - (T 1 - A 1) * (O 0 - A 0)) ^ 2 - #11 * dist T A ^ 2 ≠ 0 := by
verdict: ¬cyclic(ABCD) ∧ tangent(A,⊙O) => theorem t (A O T : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : O = !₂[#9, #10]) (h3 : T = !₂[#12, #13]) : (¬ ∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[#3, #4], !₂[#5, #6], !₂[#7, #8]], dist P Q = dist A Q) ∧ ((T 0 - A 0) * (O 1 - A 1) - (T 1 - A 1) * (O 0 - A 0)) ^ 2 - #11 * dist T A ^ 2 = 0 := by
verdict: ¬cyclic(ABCD) ∧ ¬tangent(A,⊙O) => theorem t (A O T : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[#1, #2]) (h2 : O = !₂[#9, #10]) (h3 : T = !₂[#12, #13]) : (¬ ∃ Q : EuclideanSpace ℝ (Fin 2), ∀ P ∈ [!₂[#3, #4], !₂[#5, #6], !₂[#7, #8]], dist P Q = dist A Q) ∧ ((T 0 - A 0) * (O 1 - A 1) - (T 1 - A 1) * (O 0 - A 0)) ^ 2 - #11 * dist T A ^ 2 ≠ 0 := by
proof: cyclic(ABCD) ∧ tangent(A,⊙O) => subst h1 h2 h3
proof: cyclic(ABCD) ∧ tangent(A,⊙O) => refine ⟨?_, by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]⟩
proof: cyclic(ABCD) ∧ tangent(A,⊙O) => refine ⟨!₂[{= ((#1 * #1 + #2 * #2) * (#4 - #6) + (#3 * #3 + #4 * #4) * (#6 - #2) + (#5 * #5 + #6 * #6) * (#2 - #4)) / (2 * (#1 * (#4 - #6) + #3 * (#6 - #2) + #5 * (#2 - #4)))}, {= ((#1 * #1 + #2 * #2) * (#5 - #3) + (#3 * #3 + #4 * #4) * (#1 - #5) + (#5 * #5 + #6 * #6) * (#3 - #1)) / (2 * (#1 * (#4 - #6) + #3 * (#6 - #2) + #5 * (#2 - #4)))}], ?_⟩
proof: cyclic(ABCD) ∧ tangent(A,⊙O) => norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq]
proof: cyclic(ABCD) ∧ ¬tangent(A,⊙O) => subst h1 h2 h3
proof: cyclic(ABCD) ∧ ¬tangent(A,⊙O) => refine ⟨?_, by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]⟩
proof: cyclic(ABCD) ∧ ¬tangent(A,⊙O) => refine ⟨!₂[{= ((#1 * #1 + #2 * #2) * (#4 - #6) + (#3 * #3 + #4 * #4) * (#6 - #2) + (#5 * #5 + #6 * #6) * (#2 - #4)) / (2 * (#1 * (#4 - #6) + #3 * (#6 - #2) + #5 * (#2 - #4)))}, {= ((#1 * #1 + #2 * #2) * (#5 - #3) + (#3 * #3 + #4 * #4) * (#1 - #5) + (#5 * #5 + #6 * #6) * (#3 - #1)) / (2 * (#1 * (#4 - #6) + #3 * (#6 - #2) + #5 * (#2 - #4)))}], ?_⟩
proof: cyclic(ABCD) ∧ ¬tangent(A,⊙O) => norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq]
proof: ¬cyclic(ABCD) ∧ tangent(A,⊙O) => subst h1 h2 h3
proof: ¬cyclic(ABCD) ∧ tangent(A,⊙O) => refine ⟨?_, by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]⟩
proof: ¬cyclic(ABCD) ∧ tangent(A,⊙O) => rintro ⟨Q, h4⟩
proof: ¬cyclic(ABCD) ∧ tangent(A,⊙O) => simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h4
proof: ¬cyclic(ABCD) ∧ tangent(A,⊙O) => linarith [h4.1, h4.2.1, h4.2.2]
proof: ¬cyclic(ABCD) ∧ ¬tangent(A,⊙O) => subst h1 h2 h3
proof: ¬cyclic(ABCD) ∧ ¬tangent(A,⊙O) => refine ⟨?_, by norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]⟩
proof: ¬cyclic(ABCD) ∧ ¬tangent(A,⊙O) => rintro ⟨Q, h4⟩
proof: ¬cyclic(ABCD) ∧ ¬tangent(A,⊙O) => simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h4
proof: ¬cyclic(ABCD) ∧ ¬tangent(A,⊙O) => linarith [h4.1, h4.2.1, h4.2.2]
refute: cyclic(ABCD) ∧ tangent(A,⊙O) => intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; tauto
refute: cyclic(ABCD) ∧ ¬tangent(A,⊙O) => intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; tauto
refute: ¬cyclic(ABCD) ∧ tangent(A,⊙O) => intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; tauto
refute: ¬cyclic(ABCD) ∧ ¬tangent(A,⊙O) => intro h9; have h10 := h9 _ _ _ rfl rfl rfl; have h11 := t _ _ _ rfl rfl rfl; tauto
```
