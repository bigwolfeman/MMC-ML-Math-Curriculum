# Lean template lanes of bands 9-11 and 13 before Spec 03 T-604 (fixture)

The lane blocks below are the template lanes (`signature:`/`proof:`/`bind:`) that W-GEO replaced with op lanes on
2026-10-01, copied from `git show 29984ba:<file>`. `test_lean_builders.py`, `test_lean_recipes.py` and
`test_lean_op_checks.py` compare the builders and recipes with these fills, as they did before the migration;
`lean_templates.family()` puts them in place of the op lanes. Do not edit: a change here is a change to the
reference, not to the corpus.

<!-- foundations-strategy.md:599 -->
```lane
stage: 9.1
lane: remote_from_exterior
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search('°', q) => #1=s1 #2=s2 surface=1
bind: search(r'\$π/\d+\$.*\$π/\d+\$', q) => #1=q1 #2=q2 surface=2
bind: search(r'\$\d+π/\d+\$.*\$π/\d+\$', q) => #1=q1 #2=q2 #3=q3 surface=3
bind: search(r'\$π/\d+\$.*\$\d+π/\d+\$', q) => #1=q1 #2=q2 #3=q3 surface=4
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = #1 * π / 180) (h3 : ∠ B A C = #2 * π / 180) : ∠ A B C = ?1 * π / 180 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = π / #1) (h3 : ∠ B A C = π / #2) : ∠ A B C = ?1 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = #1 * π / #2) (h3 : ∠ B A C = π / #3) : ∠ A B C = ?1 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B C D = π / #1) (h3 : ∠ B A C = #2 * π / #3) : ∠ A B C = ?1 := by
proof: (value) => linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ X Y : EuclideanSpace ℝ (Fin 2), X ≠ Y → Sbtw ℝ X Y (Y + (Y - X)) := by
    intro X Y h
    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, h.symm, ?_⟩
    · rw [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
      module
    · intro h'
      apply h
      have h'' : Y - X = 0 := by
        have := congrArg (fun v => v - Y) h'
        simpa using this.symm
      exact (sub_eq_zero.1 h'').symm
  have h3 : ∀ X a z w : ℝ, 0 < a → a < X → X < π → (∀ A B C D : EuclideanSpace ℝ (Fin 2), Sbtw ℝ A C D → ∠ B C D = X → ∠ B A C = a → ∠ A B C = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), Sbtw ℝ A C D → ∠ B C D = X → ∠ B A C = a → ∠ A B C = w) → z = w := by
    intro X a z w h3 h4 h5 h6 h7
    obtain ⟨A, B, C, -, h8, -, h9, h10, -⟩ := h1 a (X - a) 1 h3 (by linarith) (by linarith) one_pos
    have h11 := h2 A C h8
    have h12 : ∠ B C (C + (C - A)) = X := by
      linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) (C + (C - A)) h11.symm, EuclideanGeometry.angle_comm A B C]
    exact (h6 A B C _ h11 h12 h9).symm.trans (h7 A B C _ h11 h12 h9)
  have h4 := h3 _ _ _ _ (by positivity) (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:760 -->
```lane
stage: 9.1
lane: triangle_sum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ B A C = #1 * π / 180) (h3 : ∠ A B C = #2 * π / 180) : ∠ A C B = ?1 * π / 180 := by
proof: (value) => linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y z w : ℝ, 0 < x → 0 < y → x + y < π → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → ∠ B A C = x → ∠ A B C = y → ∠ A C B = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → ∠ B A C = x → ∠ A B C = y → ∠ A C B = w) → z = w := by
    intro x y z w h3 h4 h5 h6 h7
    obtain ⟨A, B, C, h8, -, -, h9, h10, -⟩ := h1 x y 1 h3 h4 h5 one_pos
    exact (h6 A B C h8 h9 h10).symm.trans (h7 A B C h8 h9 h10)
  have h3 := h2 _ _ _ _ (by positivity) (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:882 -->
```lane
stage: 9.1
lane: right_complement
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search('°', q) => #1=s1 #2=s2 surface=1
bind: search('π', q) => #1=q1 #2=q2 surface=2
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ A C B = #1 * π / 180) (h3 : ∠ B A C = #2 * π / 180) : ∠ A B C = ?1 * π / 180 := by
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ A C B = π / #1) (h3 : ∠ B A C = π / #2) : ∠ A B C = ?1 := by
proof: (value) => linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ c x z w : ℝ, 0 < x → 0 < π - c - x → 0 < c → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → ∠ A C B = c → ∠ B A C = x → ∠ A B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → ∠ A C B = c → ∠ B A C = x → ∠ A B C = w) → z = w := by
    intro c x z w h3 h4 h5 h6 h7
    obtain ⟨A, B, C, h8, -, -, h9, -, h10, -⟩ := h1 x (π - c - x) 1 h3 h4 (by linarith) one_pos
    have h11 : ∠ A C B = c := by rw [h10]; ring
    exact (h6 A B C h8 h11 h9).symm.trans (h7 A B C h8 h11 h9)
  have h3 := h2 _ _ _ _ (by positivity) (by linarith [Real.pi_pos]) (by positivity) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:1007 -->
```lane
stage: 9.1
lane: exterior_angle
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search('°', q) => #1=s1 #2=s2 surface=1
bind: search(r'\$π/\d+\$.*\$π/\d+\$', q) => #1=q1 #2=q2 surface=2
bind: search(r'\$\d+π/\d+\$.*\$π/\d+\$', q) => #1=q1 #2=q2 #3=q3 surface=3
bind: search(r'\$π/\d+\$.*\$\d+π/\d+\$', q) => #1=q1 #2=q2 #3=q3 surface=4
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = #1 * π / 180) (h3 : ∠ A B C = #2 * π / 180) : ∠ B C D = ?1 * π / 180 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = π / #1) (h3 : ∠ A B C = π / #2) : ∠ B C D = ?1 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = #1 * π / #2) (h3 : ∠ A B C = π / #3) : ∠ B C D = ?1 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ A C D) (h2 : ∠ B A C = π / #1) (h3 : ∠ A B C = #2 * π / #3) : ∠ B C D = ?1 := by
proof: (value) => linarith [EuclideanGeometry.exterior_angle_eq_angle_add_angle (p₃ := B) D h1.symm, EuclideanGeometry.angle_comm A B C]
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ X Y : EuclideanSpace ℝ (Fin 2), X ≠ Y → Sbtw ℝ X Y (Y + (Y - X)) := by
    intro X Y h
    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, h.symm, ?_⟩
    · rw [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
      module
    · intro h'
      apply h
      have h'' : Y - X = 0 := by
        have := congrArg (fun v => v - Y) h'
        simpa using this.symm
      exact (sub_eq_zero.1 h'').symm
  have h3 : ∀ a b z w : ℝ, 0 < a → 0 < b → a + b < π → (∀ A B C D : EuclideanSpace ℝ (Fin 2), Sbtw ℝ A C D → ∠ B A C = a → ∠ A B C = b → ∠ B C D = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), Sbtw ℝ A C D → ∠ B A C = a → ∠ A B C = b → ∠ B C D = w) → z = w := by
    intro a b z w h3 h4 h5 h6 h7
    obtain ⟨A, B, C, -, h8, -, h9, h10, -⟩ := h1 a b 1 h3 h4 h5 one_pos
    have h11 := h2 A C h8
    exact (h6 A B C _ h11 h9 h10).symm.trans (h7 A B C _ h11 h9 h10)
  have h4 := h3 _ _ _ _ (by positivity) (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:1166 -->
```lane
stage: 9.1
lane: near_degenerate_angle
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : ∠ B A C = #1 * π / 180) (h3 : ∠ A B C = #2 * π / 180) : ∠ A C B = ?1 * π / 180 := by
proof: (value) => linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y z w : ℝ, 0 < x → 0 < y → x + y < π → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → ∠ B A C = x → ∠ A B C = y → ∠ A C B = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → ∠ B A C = x → ∠ A B C = y → ∠ A C B = w) → z = w := by
    intro x y z w h3 h4 h5 h6 h7
    obtain ⟨A, B, C, h8, -, -, h9, h10, -⟩ := h1 x y 1 h3 h4 h5 one_pos
    exact (h6 A B C h8 h9 h10).symm.trans (h7 A B C h8 h9 h10)
  have h3 := h2 _ _ _ _ (by positivity) (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:1433 -->
```lane
stage: 9.2
lane: alternate_interior
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search(r'\dπ', q) => #1=q2 #2=q3 surface=3
bind: search('π', q) => #1=q2 surface=2
bind: search('°', q) => #1=s2 surface=1
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = #1 * π / 180) : ∠ B C D = ?1 * π / 180 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = π / #1) : ∠ B C D = ?1 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = #1 * π / #2) : ∠ B C D = ?1 := by
proof: (value) => rw [← h3]
proof: (value) => unfold EuclideanGeometry.angle
proof: (value) => rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]
wording: 1 2
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ X Y : EuclideanSpace ℝ (Fin 2), X ≠ Y → Sbtw ℝ X Y (Y + (Y - X)) := by
    intro X Y h
    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, h.symm, ?_⟩
    · rw [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
      module
    · intro h'
      apply h
      have h'' : Y - X = 0 := by
        have := congrArg (fun v => v - Y) h'
        simpa using this.symm
      exact (sub_eq_zero.1 h'').symm
  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), x < 0 → D -ᵥ C = x • (A -ᵥ B) → ∠ A B C = θ → ∠ B C D = z) → (∀ (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), x < 0 → D -ᵥ C = x • (A -ᵥ B) → ∠ A B C = θ → ∠ B C D = w) → z = w := by
    intro θ z w h3 h4 h5 h6
    obtain ⟨A, B, C, -, -, -, -, h7, -⟩ := h1 ((π - θ) / 2) θ 1 (by linarith) h3 (by linarith) one_pos
    exact (h5 A B C _ (-1) (by norm_num) (vadd_vsub _ _) h7).symm.trans (h6 A B C _ (-1) (by norm_num) (vadd_vsub _ _) h7)
  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:1600 -->
```lane
stage: 9.2
lane: corresponding
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search(r'\dπ', q) => #1=q2 #2=q3 surface=3
bind: search('π', q) => #1=q2 surface=2
bind: search('°', q) => #1=s2 surface=1
signature: theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ B C F) (h4 : ∠ A B C = #1 * π / 180) : ∠ D C F = ?1 * π / 180 := by
signature: theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ B C F) (h4 : ∠ A B C = π / #1) : ∠ D C F = ?1 := by
signature: theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ B C F) (h4 : ∠ A B C = #1 * π / #2) : ∠ D C F = ?1 := by
proof: (value) => have h5 : ∠ D C B = π - ∠ A B C := by
proof: (value) =>   unfold EuclideanGeometry.angle
proof: (value) =>   rw [h2, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
proof: (value) => linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h3.angle₁₂₃_eq_pi]
wording: 1 2
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ X Y : EuclideanSpace ℝ (Fin 2), X ≠ Y → Sbtw ℝ X Y (Y + (Y - X)) := by
    intro X Y h
    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, h.symm, ?_⟩
    · rw [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
      module
    · intro h'
      apply h
      have h'' : Y - X = 0 := by
        have := congrArg (fun v => v - Y) h'
        simpa using this.symm
      exact (sub_eq_zero.1 h'').symm
  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ B C F → ∠ A B C = θ → ∠ D C F = z) → (∀ (A B C D F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ B C F → ∠ A B C = θ → ∠ D C F = w) → z = w := by
    intro θ z w h3 h4 h5 h6
    obtain ⟨A, B, C, -, -, h7, -, h8, -⟩ := h1 ((π - θ) / 2) θ 1 (by linarith) h3 (by linarith) one_pos
    exact (h5 A B C _ _ 1 one_pos (vadd_vsub _ _) (h2 B C h7) h8).symm.trans (h6 A B C _ _ 1 one_pos (vadd_vsub _ _) (h2 B C h7) h8)
  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:1750 -->
```lane
stage: 9.2
lane: alternate_exterior
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search(r'\dπ', q) => #1=q2 #2=q3 surface=3
bind: search('π', q) => #1=q2 surface=2
bind: search('°', q) => #1=s2 surface=1
signature: theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ C B E) (h4 : Sbtw ℝ B C F) (h5 : ∠ A B E = #1 * π / 180) : ∠ D C F = ?1 * π / 180 := by
signature: theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ C B E) (h4 : Sbtw ℝ B C F) (h5 : ∠ A B E = π / #1) : ∠ D C F = ?1 := by
signature: theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : x < 0) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ C B E) (h4 : Sbtw ℝ B C F) (h5 : ∠ A B E = #1 * π / #2) : ∠ D C F = ?1 := by
proof: (value) => have h6 : ∠ D C B = ∠ A B C := by
proof: (value) =>   unfold EuclideanGeometry.angle
proof: (value) =>   rw [h2, InnerProductGeometry.angle_smul_left_of_neg _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_neg]
proof: (value) => linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h3.angle₁₂₃_eq_pi]
wording: 1 2
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ X Y : EuclideanSpace ℝ (Fin 2), X ≠ Y → Sbtw ℝ X Y (Y + (Y - X)) := by
    intro X Y h
    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, h.symm, ?_⟩
    · rw [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
      module
    · intro h'
      apply h
      have h'' : Y - X = 0 := by
        have := congrArg (fun v => v - Y) h'
        simpa using this.symm
      exact (sub_eq_zero.1 h'').symm
  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), x < 0 → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ C B E → Sbtw ℝ B C F → ∠ A B E = θ → ∠ D C F = z) → (∀ (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), x < 0 → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ C B E → Sbtw ℝ B C F → ∠ A B E = θ → ∠ D C F = w) → z = w := by
    intro θ z w h3 h4 h5 h6
    obtain ⟨A, B, C, -, -, h7, -, h8, -⟩ := h1 (θ / 2) (π - θ) 1 (by linarith) (by linarith) (by linarith) one_pos
    have h9 := h2 C B h7.symm
    have h10 : ∠ A B (B + (B - C)) = θ := by
      linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A (EuclideanGeometry.angle_eq_pi_iff_sbtw.2 h9)]
    exact (h5 A B C _ _ _ (-1) (by norm_num) (vadd_vsub _ _) h9 (h2 B C h7) h10).symm.trans (h6 A B C _ _ _ (-1) (by norm_num) (vadd_vsub _ _) h9 (h2 B C h7) h10)
  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:1925 -->
```lane
stage: 9.2
lane: same_side
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search(r'\dπ', q) => #1=q2 #2=q3 surface=3
bind: search('π', q) => #1=q2 surface=2
bind: search('°', q) => #1=s2 surface=1
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = #1 * π / 180) : ∠ B C D = ?1 * π / 180 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = π / #1) : ∠ B C D = ?1 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = #1 * π / #2) : ∠ B C D = ?1 := by
proof: (value) => have h4 : ∠ B C D = π - ∠ A B C := by
proof: (value) =>   unfold EuclideanGeometry.angle
proof: (value) =>   rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
proof: (value) => linarith
wording: 1 2
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ X Y : EuclideanSpace ℝ (Fin 2), X ≠ Y → Sbtw ℝ X Y (Y + (Y - X)) := by
    intro X Y h
    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, h.symm, ?_⟩
    · rw [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
      module
    · intro h'
      apply h
      have h'' : Y - X = 0 := by
        have := congrArg (fun v => v - Y) h'
        simpa using this.symm
      exact (sub_eq_zero.1 h'').symm
  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → ∠ A B C = θ → ∠ B C D = z) → (∀ (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → ∠ A B C = θ → ∠ B C D = w) → z = w := by
    intro θ z w h3 h4 h5 h6
    obtain ⟨A, B, C, -, -, -, -, h7, -⟩ := h1 ((π - θ) / 2) θ 1 (by linarith) h3 (by linarith) one_pos
    exact (h5 A B C _ 1 one_pos (vadd_vsub _ _) h7).symm.trans (h6 A B C _ 1 one_pos (vadd_vsub _ _) h7)
  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:2075 -->
```lane
stage: 9.2
lane: near_right_same_side
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search('π', q) => #1=q1 surface=2
bind: search('°', q) => #1=s1 surface=1
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = #1 * π / 180) : ∠ B C D = ?1 * π / 180 := by
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : ∠ A B C = π / #1) : ∠ B C D = ?1 := by
proof: (value) => have h4 : ∠ B C D = π - ∠ A B C := by
proof: (value) =>   unfold EuclideanGeometry.angle
proof: (value) =>   rw [h2, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
proof: (value) => linarith
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ X Y : EuclideanSpace ℝ (Fin 2), X ≠ Y → Sbtw ℝ X Y (Y + (Y - X)) := by
    intro X Y h
    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, h.symm, ?_⟩
    · rw [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
      module
    · intro h'
      apply h
      have h'' : Y - X = 0 := by
        have := congrArg (fun v => v - Y) h'
        simpa using this.symm
      exact (sub_eq_zero.1 h'').symm
  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → ∠ A B C = θ → ∠ B C D = z) → (∀ (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → ∠ A B C = θ → ∠ B C D = w) → z = w := by
    intro θ z w h3 h4 h5 h6
    obtain ⟨A, B, C, -, -, -, -, h7, -⟩ := h1 ((π - θ) / 2) θ 1 (by linarith) h3 (by linarith) one_pos
    exact (h5 A B C _ 1 one_pos (vadd_vsub _ _) h7).symm.trans (h6 A B C _ 1 one_pos (vadd_vsub _ _) h7)
  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:2222 -->
```lane
stage: 9.2
lane: vertical_then_corresponding
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search(r'\dπ', q) => #1=q2 #2=q3 surface=3
bind: search('π', q) => #1=q2 surface=2
bind: search('°', q) => #1=s2 surface=1
signature: theorem t (A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ A B G) (h4 : Sbtw ℝ C B E) (h5 : Sbtw ℝ B C F) (h6 : ∠ G B E = #1 * π / 180) : ∠ D C F = ?1 * π / 180 := by
signature: theorem t (A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ A B G) (h4 : Sbtw ℝ C B E) (h5 : Sbtw ℝ B C F) (h6 : ∠ G B E = π / #1) : ∠ D C F = ?1 := by
signature: theorem t (A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : 0 < x) (h2 : D -ᵥ C = x • (A -ᵥ B)) (h3 : Sbtw ℝ A B G) (h4 : Sbtw ℝ C B E) (h5 : Sbtw ℝ B C F) (h6 : ∠ G B E = #1 * π / #2) : ∠ D C F = ?1 := by
proof: (value) => have h7 : ∠ D C B = π - ∠ A B C := by
proof: (value) =>   unfold EuclideanGeometry.angle
proof: (value) =>   rw [h2, InnerProductGeometry.angle_smul_left_of_pos _ _ h1, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
proof: (value) => linarith [EuclideanGeometry.angle_eq_angle_of_angle_eq_pi_of_angle_eq_pi h3.angle₁₂₃_eq_pi h4.angle₁₂₃_eq_pi, EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h5.angle₁₂₃_eq_pi]
wording: 1 2 3
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ X Y : EuclideanSpace ℝ (Fin 2), X ≠ Y → Sbtw ℝ X Y (Y + (Y - X)) := by
    intro X Y h
    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, h.symm, ?_⟩
    · rw [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
      module
    · intro h'
      apply h
      have h'' : Y - X = 0 := by
        have := congrArg (fun v => v - Y) h'
        simpa using this.symm
      exact (sub_eq_zero.1 h'').symm
  have h3 : ∀ θ z w : ℝ, 0 < θ → θ < π → (∀ (A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ A B G → Sbtw ℝ C B E → Sbtw ℝ B C F → ∠ G B E = θ → ∠ D C F = z) → (∀ (A B C D E F G : EuclideanSpace ℝ (Fin 2)) (x : ℝ), 0 < x → D -ᵥ C = x • (A -ᵥ B) → Sbtw ℝ A B G → Sbtw ℝ C B E → Sbtw ℝ B C F → ∠ G B E = θ → ∠ D C F = w) → z = w := by
    intro θ z w h3 h4 h5 h6
    obtain ⟨A, B, C, h7, -, h8, -, h9, -⟩ := h1 ((π - θ) / 2) θ 1 (by linarith) h3 (by linarith) one_pos
    have h10 := h2 A B h7
    have h11 := h2 C B h8.symm
    have h12 : ∠ (B + (B - A)) B (B + (B - C)) = θ := by
      linarith [EuclideanGeometry.angle_eq_angle_of_angle_eq_pi_of_angle_eq_pi (EuclideanGeometry.angle_eq_pi_iff_sbtw.2 h10) (EuclideanGeometry.angle_eq_pi_iff_sbtw.2 h11)]
    exact (h5 A B C _ _ _ _ 1 one_pos (vadd_vsub _ _) h10 h11 (h2 B C h8) h12).symm.trans (h6 A B C _ _ _ _ 1 one_pos (vadd_vsub _ _) h10 h11 (h2 B C h8) h12)
  have h4 := h3 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:2984 -->
```lane
stage: 9.3
lane: apex_from_exterior
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : Sbtw ℝ A B D) (h4 : ∠ C B D = #1 * π / 180) : ∠ B A C = ?1 * π / 180 := by
proof: (value) => linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h3.angle₁₂₃_eq_pi, EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm C B A, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ X Y : EuclideanSpace ℝ (Fin 2), X ≠ Y → Sbtw ℝ X Y (Y + (Y - X)) := by
    intro X Y h
    refine ⟨⟨1 / 2, ⟨by norm_num, by norm_num⟩, ?_⟩, h.symm, ?_⟩
    · rw [AffineMap.lineMap_apply, vsub_eq_sub, vadd_eq_add]
      module
    · intro h'
      apply h
      have h'' : Y - X = 0 := by
        have := congrArg (fun v => v - Y) h'
        simpa using this.symm
      exact (sub_eq_zero.1 h'').symm
  have h3 : ∀ X z w : ℝ, 0 < 2 * X - π → X < π → (∀ A B C D : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → Sbtw ℝ A B D → ∠ C B D = X → ∠ B A C = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → Sbtw ℝ A B D → ∠ C B D = X → ∠ B A C = w) → z = w := by
    intro X z w h3 h4 h5 h6
    obtain ⟨A, B, C, h7, -, -, h8, h9, h10, -⟩ := h1 (2 * X - π) (π - X) 1 h3 (by linarith) (by linarith) one_pos
    have h11 : dist A B = dist A C := EuclideanGeometry.dist_eq_of_angle_eq_angle_of_angle_ne_pi (by rw [h9, h10]; ring) (by rw [h8]; linarith)
    have h12 := h2 A B h7
    have h13 : ∠ C B (B + (B - A)) = X := by
      linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C (EuclideanGeometry.angle_eq_pi_iff_sbtw.2 h12), EuclideanGeometry.angle_comm C B A]
    exact (h5 A B C _ h7 h11 h12 h13).symm.trans (h6 A B C _ h7 h11 h12 h13)
  have h4 := h3 _ _ _ (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:3102 -->
```lane
stage: 9.3
lane: base_from_vertex
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search(r'\dπ', q) => #1=q1 #2=q2 surface=3
bind: search('π', q) => #1=q1 surface=2
bind: search('°', q) => #1=s1 surface=1
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = #1 * π / 180) : ∠ A B C = ?1 * π / 180 ∧ ∠ A C B = ?1 * π / 180 := by
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = π / #1) : ∠ A B C = ?1 ∧ ∠ A C B = ?1 := by
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = #1 * π / #2) : ∠ A B C = ?1 ∧ ∠ A C B = ?1 := by
proof: (value) => constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ V z w : ℝ, 0 < V → V < π → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → ∠ B A C = V → ∠ A B C = z ∧ ∠ A C B = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → ∠ B A C = V → ∠ A B C = w ∧ ∠ A C B = w) → z = w := by
    intro V z w h3 h4 h5 h6
    obtain ⟨A, B, C, h7, -, -, h8, h9, h10, -⟩ := h1 V ((π - V) / 2) 1 h3 (by linarith) (by linarith) one_pos
    have h11 : dist A B = dist A C := EuclideanGeometry.dist_eq_of_angle_eq_angle_of_angle_ne_pi (by rw [h9, h10]; ring) (by rw [h8]; exact ne_of_lt h4)
    exact (h5 A B C h7 h11 h8).1.symm.trans (h6 A B C h7 h11 h8).1
  have h3 := h2 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:3229 -->
```lane
stage: 9.3
lane: base_from_other_base
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search('π', q) => #1=q1 surface=2
bind: search('°', q) => #1=s1 surface=1
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : ∠ A C B = #1 * π / 180) : ∠ A B C = ?1 * π / 180 := by
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = dist A C) (h2 : ∠ A C B = π / #1) : ∠ A B C = ?1 := by
proof: (value) => linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h1]
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ c z w : ℝ, 0 < c → 0 < π - 2 * c → (∀ A B C : EuclideanSpace ℝ (Fin 2), dist A B = dist A C → ∠ A C B = c → ∠ A B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), dist A B = dist A C → ∠ A C B = c → ∠ A B C = w) → z = w := by
    intro c z w h3 h4 h5 h6
    obtain ⟨A, B, C, -, -, -, h7, h8, h9, -⟩ := h1 (π - 2 * c) c 1 h4 h3 (by linarith) one_pos
    have h10 : ∠ A C B = c := by rw [h9]; ring
    have h11 : dist A B = dist A C := EuclideanGeometry.dist_eq_of_angle_eq_angle_of_angle_ne_pi (by rw [h8, h10]) (by rw [h7]; linarith)
    exact (h5 A B C h11 h10).symm.trans (h6 A B C h11 h10)
  have h3 := h2 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:3355 -->
```lane
stage: 9.3
lane: vertex_from_base
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: search('π', q) => #1=q1 surface=2
bind: search('°', q) => #1=s1 surface=1
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ A B C = #1 * π / 180) : ∠ B A C = ?1 * π / 180 := by
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ A B C = π / #1) : ∠ B A C = ?1 := by
proof: (value) => linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ b z w : ℝ, 0 < b → 0 < π - 2 * b → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → ∠ A B C = b → ∠ B A C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → ∠ A B C = b → ∠ B A C = w) → z = w := by
    intro b z w h3 h4 h5 h6
    obtain ⟨A, B, C, h7, -, -, h8, h9, h10, -⟩ := h1 (π - 2 * b) b 1 h4 h3 (by linarith) one_pos
    have h11 : dist A B = dist A C := EuclideanGeometry.dist_eq_of_angle_eq_angle_of_angle_ne_pi (by rw [h9, h10]; ring) (by rw [h8]; linarith)
    exact (h5 A B C h7 h11 h9).symm.trans (h6 A B C h7 h11 h9)
  have h3 := h2 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:3499 -->
```lane
stage: 9.3
lane: near_flat_vertex
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A ≠ B) (h2 : dist A B = dist A C) (h3 : ∠ B A C = #1 * π / 180) : ∠ A B C = ?1 * π / 180 ∧ ∠ A C B = ?1 * π / 180 := by
proof: (value) => constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm B A C, EuclideanGeometry.angle_comm A C B]
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ V z w : ℝ, 0 < V → V < π → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → ∠ B A C = V → ∠ A B C = z ∧ ∠ A C B = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B → dist A B = dist A C → ∠ B A C = V → ∠ A B C = w ∧ ∠ A C B = w) → z = w := by
    intro V z w h3 h4 h5 h6
    obtain ⟨A, B, C, h7, -, -, h8, h9, h10, -⟩ := h1 V ((π - V) / 2) 1 h3 (by linarith) (by linarith) one_pos
    have h11 : dist A B = dist A C := EuclideanGeometry.dist_eq_of_angle_eq_angle_of_angle_ne_pi (by rw [h9, h10]; ring) (by rw [h8]; exact ne_of_lt h4)
    exact (h5 A B C h7 h11 h8).1.symm.trans (h6 A B C h7 h11 h8).1
  have h3 := h2 _ _ _ (by positivity) (by linarith [Real.pi_pos]) h t
  nlinarith [Real.pi_pos]
```

<!-- foundations-strategy.md:3739 -->
```lane
stage: 9.4
lane: recover_hypotenuse_segment
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist C D = #1) (h5 : dist A D = #2) : dist B D = ?1 := by
proof: (value) => have h6 : ∠ B D C = π / 2 := by
proof: (value) =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
proof: (value) => nlinarith [(EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1, EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi, dist_nonneg (x := B) (y := D)]
---
  intro v1 h
  have h1 : ∀ p q h : ℝ, 0 < p → 0 < q → 0 < h → h ^ 2 = p * q → ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = p ∧ dist B D = q ∧ dist C D = h := by
    intro p q h h2 h3 h4 h5
    refine ⟨!₂[-p, 0], !₂[q, 0], !₂[0, h], !₂[0, 0], ?_, ?_, ?_, ?_, ?_, ?_⟩
    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
      nlinarith
    · have h6 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) = AffineMap.lineMap !₂[-p, 0] !₂[q, 0] (p / (p + q)) := by
        ext i; fin_cases i
        · simp [AffineMap.lineMap_apply]; field_simp; ring
        · simp [AffineMap.lineMap_apply]
      rw [h6]
      refine sbtw_lineMap_iff.2 ⟨fun h7 => ?_, by positivity, ?_⟩
      · have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7
        simp at h8
        linarith
      · rw [div_lt_one (by positivity)]; linarith
    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h2.le]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h3.le]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h4.le]
  have h2 : ∀ c p z w : ℝ, 0 < c → 0 < p → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist C D = c → dist A D = p → dist B D = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist C D = c → dist A D = p → dist B D = w) → z = w := by
    intro c p z w h3 h4 h5 h6
    obtain ⟨A, B, C, D, h7, h8, h9, h10, -, h11⟩ := h1 p (c ^ 2 / p) c h4 (by positivity) h3 (by field_simp)
    exact (h5 A B C D h7 h8 h9 h11 h10).symm.trans (h6 A B C D h7 h8 h9 h11 h10)
  exact h2 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:3846 -->
```lane
stage: 9.4
lane: altitude_geometric_mean
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = #1) (h5 : dist B D = #2) : dist C D = ?1 := by
proof: (value) => have h6 : ∠ B D C = π / 2 := by
proof: (value) =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
proof: (value) => nlinarith [(EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1, EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi, dist_nonneg (x := C) (y := D)]
---
  intro v1 h
  have h1 : ∀ p q h : ℝ, 0 < p → 0 < q → 0 < h → h ^ 2 = p * q → ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = p ∧ dist B D = q ∧ dist C D = h := by
    intro p q h h2 h3 h4 h5
    refine ⟨!₂[-p, 0], !₂[q, 0], !₂[0, h], !₂[0, 0], ?_, ?_, ?_, ?_, ?_, ?_⟩
    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
      nlinarith
    · have h6 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) = AffineMap.lineMap !₂[-p, 0] !₂[q, 0] (p / (p + q)) := by
        ext i; fin_cases i
        · simp [AffineMap.lineMap_apply]; field_simp; ring
        · simp [AffineMap.lineMap_apply]
      rw [h6]
      refine sbtw_lineMap_iff.2 ⟨fun h7 => ?_, by positivity, ?_⟩
      · have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7
        simp at h8
        linarith
      · rw [div_lt_one (by positivity)]; linarith
    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h2.le]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h3.le]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h4.le]
  have h2 : ∀ p q z w : ℝ, 0 < p → 0 < q → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist C D = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist C D = w) → z = w := by
    intro p q z w h3 h4 h5 h6
    obtain ⟨A, B, C, D, h7, h8, h9, h10, h11, -⟩ := h1 p q √(p * q) h3 h4 (by positivity) (Real.sq_sqrt (by positivity))
    exact (h5 A B C D h7 h8 h9 h10 h11).symm.trans (h6 A B C D h7 h8 h9 h10 h11)
  exact h2 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:3953 -->
```lane
stage: 9.4
lane: leg_projection
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = #1) (h5 : dist B D = #2) : dist A C = ?1 := by
proof: (value) => have h6 : ∠ B D C = π / 2 := by
proof: (value) =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
proof: (value) => nlinarith [(EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1, EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi, dist_nonneg (x := A) (y := C)]
---
  intro v1 h
  have h1 : ∀ p q h : ℝ, 0 < p → 0 < q → 0 < h → h ^ 2 = p * q → ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = p ∧ dist B D = q ∧ dist C D = h := by
    intro p q h h2 h3 h4 h5
    refine ⟨!₂[-p, 0], !₂[q, 0], !₂[0, h], !₂[0, 0], ?_, ?_, ?_, ?_, ?_, ?_⟩
    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
      nlinarith
    · have h6 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) = AffineMap.lineMap !₂[-p, 0] !₂[q, 0] (p / (p + q)) := by
        ext i; fin_cases i
        · simp [AffineMap.lineMap_apply]; field_simp; ring
        · simp [AffineMap.lineMap_apply]
      rw [h6]
      refine sbtw_lineMap_iff.2 ⟨fun h7 => ?_, by positivity, ?_⟩
      · have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7
        simp at h8
        linarith
      · rw [div_lt_one (by positivity)]; linarith
    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h2.le]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h3.le]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h4.le]
  have h2 : ∀ p q z w : ℝ, 0 < p → 0 < q → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist A C = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist A C = w) → z = w := by
    intro p q z w h3 h4 h5 h6
    obtain ⟨A, B, C, D, h7, h8, h9, h10, h11, -⟩ := h1 p q √(p * q) h3 h4 (by positivity) (Real.sq_sqrt (by positivity))
    exact (h5 A B C D h7 h8 h9 h10 h11).symm.trans (h6 A B C D h7 h8 h9 h10 h11)
  exact h2 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:4039 -->
```lane
stage: 9.4
lane: solve_other_leg_projection
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = #1) (h5 : dist B D = #2) : dist B C = ?1 := by
proof: (value) => have h6 : ∠ B D C = π / 2 := by
proof: (value) =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
proof: (value) => nlinarith [(EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1, EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi, dist_nonneg (x := B) (y := C)]
---
  intro v1 h
  have h1 : ∀ p q h : ℝ, 0 < p → 0 < q → 0 < h → h ^ 2 = p * q → ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = p ∧ dist B D = q ∧ dist C D = h := by
    intro p q h h2 h3 h4 h5
    refine ⟨!₂[-p, 0], !₂[q, 0], !₂[0, h], !₂[0, 0], ?_, ?_, ?_, ?_, ?_, ?_⟩
    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
      nlinarith
    · have h6 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) = AffineMap.lineMap !₂[-p, 0] !₂[q, 0] (p / (p + q)) := by
        ext i; fin_cases i
        · simp [AffineMap.lineMap_apply]; field_simp; ring
        · simp [AffineMap.lineMap_apply]
      rw [h6]
      refine sbtw_lineMap_iff.2 ⟨fun h7 => ?_, by positivity, ?_⟩
      · have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7
        simp at h8
        linarith
      · rw [div_lt_one (by positivity)]; linarith
    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h2.le]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h3.le]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h4.le]
  have h2 : ∀ p q z w : ℝ, 0 < p → 0 < q → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist B C = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist B C = w) → z = w := by
    intro p q z w h3 h4 h5 h6
    obtain ⟨A, B, C, D, h7, h8, h9, h10, h11, -⟩ := h1 p q √(p * q) h3 h4 (by positivity) (Real.sq_sqrt (by positivity))
    exact (h5 A B C D h7 h8 h9 h10 h11).symm.trans (h6 A B C D h7 h8 h9 h10 h11)
  exact h2 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:4146 -->
```lane
stage: 9.4
lane: equal_segment_boundary
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s1
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ A C B = π / 2) (h2 : Sbtw ℝ A D B) (h3 : ∠ A D C = π / 2) (h4 : dist A D = #1) (h5 : dist B D = #2) : dist C D = ?1 := by
proof: (value) => have h6 : ∠ B D C = π / 2 := by
proof: (value) =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
proof: (value) => nlinarith [(EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h6, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1, EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi, dist_nonneg (x := C) (y := D)]
---
  intro v1 h
  have h1 : ∀ p q h : ℝ, 0 < p → 0 < q → 0 < h → h ^ 2 = p * q → ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = p ∧ dist B D = q ∧ dist C D = h := by
    intro p q h h2 h3 h4 h5
    refine ⟨!₂[-p, 0], !₂[q, 0], !₂[0, h], !₂[0, 0], ?_, ?_, ?_, ?_, ?_, ?_⟩
    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
      nlinarith
    · have h6 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) = AffineMap.lineMap !₂[-p, 0] !₂[q, 0] (p / (p + q)) := by
        ext i; fin_cases i
        · simp [AffineMap.lineMap_apply]; field_simp; ring
        · simp [AffineMap.lineMap_apply]
      rw [h6]
      refine sbtw_lineMap_iff.2 ⟨fun h7 => ?_, by positivity, ?_⟩
      · have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7
        simp at h8
        linarith
      · rw [div_lt_one (by positivity)]; linarith
    · rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h2.le]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h3.le]
    · simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sqrt_sq h4.le]
  have h2 : ∀ p q z w : ℝ, 0 < p → 0 < q → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist C D = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 → Sbtw ℝ A D B → ∠ A D C = π / 2 → dist A D = p → dist B D = q → dist C D = w) → z = w := by
    intro p q z w h3 h4 h5 h6
    obtain ⟨A, B, C, D, h7, h8, h9, h10, h11, -⟩ := h1 p q √(p * q) h3 h4 (by positivity) (Real.sq_sqrt (by positivity))
    exact (h5 A B C D h7 h8 h9 h10 h11).symm.trans (h6 A B C D h7 h8 h9 h10 h11)
  exact h2 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:4393 -->
```lane
stage: 9.5
lane: parallel_auxiliary_scale
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 surface=1
bind: #1=q1 #2=q2 surface=2
signature: theorem t (A B C D E : EuclideanSpace ℝ (Fin 2)) (h1 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A]) (h2 : ∃ x : ℝ, E -ᵥ D = x • (C -ᵥ B)) (h3 : ∃ y : ℝ, E -ᵥ A = y • (C -ᵥ A)) (h4 : D -ᵥ A = (#1 / #2 : ℝ) • (B -ᵥ A)) (h5 : dist D E = #3) : dist B C = ?1 := by
signature: theorem t (A B C D E : EuclideanSpace ℝ (Fin 2)) (h1 : LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A]) (h2 : ∃ x : ℝ, E -ᵥ D = x • (C -ᵥ B)) (h3 : ∃ y : ℝ, E -ᵥ A = y • (C -ᵥ A)) (h4 : D -ᵥ A = (#1 : ℝ) • (B -ᵥ A)) (h5 : dist D E = #2) : dist B C = ?1 := by
proof: (value)#1 => obtain ⟨x, h6⟩ := h2
proof: (value)#1 => obtain ⟨y, h7⟩ := h3
proof: (value)#1 => have h8 : (x - #1 / #2) • (B -ᵥ A) + (y - x) • (C -ᵥ A) = 0 := by
proof: (value)#1 =>   rw [← vsub_sub_vsub_cancel_right E D A, ← vsub_sub_vsub_cancel_right C B A, h7, h4] at h6
proof: (value)#1 =>   linear_combination (norm := module) h6
proof: (value)#1 => have h9 := (LinearIndependent.pair_iff.1 h1 _ _ h8).1
proof: (value)#1 => rw [dist_comm D E, dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h6, norm_smul, ← dist_eq_norm_vsub, show x = #1 / #2 by linarith, dist_comm C B] at h5
proof: (value)#1 => norm_num at h5
proof: (value)#1 => linarith
proof: (value)#2 => obtain ⟨x, h6⟩ := h2
proof: (value)#2 => obtain ⟨y, h7⟩ := h3
proof: (value)#2 => have h8 : (x - #1) • (B -ᵥ A) + (y - x) • (C -ᵥ A) = 0 := by
proof: (value)#2 =>   rw [← vsub_sub_vsub_cancel_right E D A, ← vsub_sub_vsub_cancel_right C B A, h7, h4] at h6
proof: (value)#2 =>   linear_combination (norm := module) h6
proof: (value)#2 => have h9 := (LinearIndependent.pair_iff.1 h1 _ _ h8).1
proof: (value)#2 => rw [dist_comm D E, dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h6, norm_smul, ← dist_eq_norm_vsub, show x = #1 by linarith, dist_comm C B] at h5
proof: (value)#2 => norm_num at h5
proof: (value)#2 => linarith
---
  intro v1 h
  have h1 : ∀ k d z w : ℝ, 0 < k → 0 < d → (∀ A B C D E : EuclideanSpace ℝ (Fin 2), LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] → (∃ x : ℝ, E -ᵥ D = x • (C -ᵥ B)) → (∃ y : ℝ, E -ᵥ A = y • (C -ᵥ A)) → D -ᵥ A = k • (B -ᵥ A) → dist D E = d → dist B C = z) → (∀ A B C D E : EuclideanSpace ℝ (Fin 2), LinearIndependent ℝ ![B -ᵥ A, C -ᵥ A] → (∃ x : ℝ, E -ᵥ D = x • (C -ᵥ B)) → (∃ y : ℝ, E -ᵥ A = y • (C -ᵥ A)) → D -ᵥ A = k • (B -ᵥ A) → dist D E = d → dist B C = w) → z = w := by
    intro k d z w h2 h3 h4 h5
    have h6 : LinearIndependent ℝ ![!₂[1, 0] -ᵥ (0 : EuclideanSpace ℝ (Fin 2)), !₂[1, d / k] -ᵥ (0 : EuclideanSpace ℝ (Fin 2))] := by
      rw [LinearIndependent.pair_iff]
      intro s u h7
      have h8 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h7
      have h9 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h7
      simp at h8 h9
      have h10 : u = 0 := by
        rcases h9 with h9 | h9 | h9 <;> first | exact h9 | (exfalso; linarith)
      subst h10
      simp at h8
      exact ⟨h8, rfl⟩
    have h7 : ∃ x : ℝ, k • !₂[1, d / k] -ᵥ k • !₂[1, 0] = x • (!₂[1, d / k] -ᵥ (!₂[1, 0] : EuclideanSpace ℝ (Fin 2))) := ⟨k, by rw [vsub_eq_sub, vsub_eq_sub, smul_sub]⟩
    have h8 : ∃ y : ℝ, k • !₂[1, d / k] -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = y • (!₂[1, d / k] -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := ⟨k, by simp⟩
    have h9 : k • !₂[1, 0] -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = k • (!₂[1, 0] -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by simp
    have h10 : dist (k • !₂[1, 0]) (k • !₂[1, d / k] : EuclideanSpace ℝ (Fin 2)) = d := by
      rw [dist_smul₀, Real.norm_of_nonneg h2.le]
      simp [EuclideanSpace.dist_eq, Fin.sum_univ_two]
      rw [Real.sqrt_sq (by positivity)]
      field_simp
      rw [abs_of_pos h2, abs_of_pos h3]
    exact (h4 0 _ _ _ _ h6 h7 h8 h9 h10).symm.trans (h5 0 _ _ _ _ h6 h7 h8 h9 h10)
  exact h1 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:4504 -->
```lane
stage: 9.5
lane: side_scale
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 surface=1
bind: #1=q1 #2=q2 surface=2
signature: theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = #1 / #2 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist E F = #3) : dist B C = ?1 := by
signature: theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = #1 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist E F = #2) : dist B C = ?1 := by
proof: (value) => have h3 := h1 1 2
proof: (value) => simp at h3
proof: (value) => linarith
---
  intro v1 h
  have h1 : ∀ k : ℝ, 0 < k → ∀ D E F : EuclideanSpace ℝ (Fin 2), ∀ i j : Fin 3, dist (![k • D, k • E, k • F] i) (![k • D, k • E, k • F] j) = k * dist (![D, E, F] i) (![D, E, F] j) := by
    intro k hk D E F i j
    fin_cases i <;> fin_cases j <;> simp [dist_smul₀, abs_of_pos hk]
  have h2 : ∀ e : ℝ, 0 < e → dist (0 : EuclideanSpace ℝ (Fin 2)) (EuclideanSpace.single 0 e) = e := by
    intro e he
    simp [abs_of_pos he]
  have h3 : ∀ k e z w : ℝ, 0 < k → 0 < e → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = k * dist (![D, E, F] i) (![D, E, F] j)) → dist E F = e → dist B C = z) → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = k * dist (![D, E, F] i) (![D, E, F] j)) → dist E F = e → dist B C = w) → z = w := by
    intro k e z w h4 h5 h6 h7
    have h8 := h1 k h4 0 0 (EuclideanSpace.single 0 e)
    exact (h6 _ _ _ 0 0 _ h8 (h2 e h5)).symm.trans (h7 _ _ _ 0 0 _ h8 (h2 e h5))
  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:4575 -->
```lane
stage: 9.5
lane: solve_scale_from_sides
tool: lean
kind: value
type: rational
hole-type: ℝ
bind: #1=s1 #2=s2
signature: theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = #1) (h3 : dist E F = #2) : x = ?1 := by
proof: (value) => have h4 := h1 1 2
proof: (value) => simp [h2, h3] at h4
proof: (value) => linarith
---
  intro v1 h
  have h1 : ∀ k : ℝ, 0 < k → ∀ D E F : EuclideanSpace ℝ (Fin 2), ∀ i j : Fin 3, dist (![k • D, k • E, k • F] i) (![k • D, k • E, k • F] j) = k * dist (![D, E, F] i) (![D, E, F] j) := by
    intro k hk D E F i j
    fin_cases i <;> fin_cases j <;> simp [dist_smul₀, abs_of_pos hk]
  have h2 : ∀ e : ℝ, 0 < e → dist (0 : EuclideanSpace ℝ (Fin 2)) (EuclideanSpace.single 0 e) = e := by
    intro e he
    simp [abs_of_pos he]
  have h3 : ∀ b e z w : ℝ, 0 < b → 0 < e → (∀ (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)) → dist B C = b → dist E F = e → x = z) → (∀ (A B C D E F : EuclideanSpace ℝ (Fin 2)) (x : ℝ), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j)) → dist B C = b → dist E F = e → x = w) → z = w := by
    intro b e z w h4 h5 h6 h7
    have h8 := h1 (b / e) (by positivity) 0 0 (EuclideanSpace.single 0 e)
    have h9 : dist ((b / e) • (0 : EuclideanSpace ℝ (Fin 2))) ((b / e) • EuclideanSpace.single 0 e) = b := by
      rw [dist_smul₀, Real.norm_of_nonneg (by positivity), h2 _ h5]
      field_simp
    exact (h6 _ _ _ 0 0 _ _ h8 h9 (h2 e h5)).symm.trans (h7 _ _ _ 0 0 _ _ h8 h9 (h2 e h5))
  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:4667 -->
```lane
stage: 9.5
lane: aa_scale
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 surface=1
bind: #1=q1 #2=q2 surface=2
signature: theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ≠ E) (h3 : ∠ B A C = ∠ E D F) (h4 : ∠ A B C = ∠ D E F) (h5 : dist A B = #1 / #2 * dist D E) (h6 : dist E F = #3) : dist B C = ?1 := by
signature: theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ¬ Collinear ℝ {A, B, C}) (h2 : D ≠ E) (h3 : ∠ B A C = ∠ E D F) (h4 : ∠ A B C = ∠ D E F) (h5 : dist A B = #1 * dist D E) (h6 : dist E F = #2) : dist B C = ?1 := by
proof: (value)#1 => have h7 := EuclideanGeometry.similar_of_angle_angle (by rwa [Set.insert_comm, Set.pair_comm]) (by rw [EuclideanGeometry.angle_comm C A B, h3, EuclideanGeometry.angle_comm E D F]) h4
proof: (value)#1 => obtain ⟨x, -, h8⟩ := similar_iff_exists_pos_dist_eq.1 h7
proof: (value)#1 => have h9 := h8 1 2
proof: (value)#1 => have h10 := h8 2 0
proof: (value)#1 => simp at h9 h10
proof: (value)#1 => have h11 : x = #1 / #2 := mul_right_cancel₀ (dist_ne_zero.2 h2) (by linarith)
proof: (value)#1 => rw [h10, h11, h6]
proof: (value)#1 => norm_num
proof: (value)#2 => have h7 := EuclideanGeometry.similar_of_angle_angle (by rwa [Set.insert_comm, Set.pair_comm]) (by rw [EuclideanGeometry.angle_comm C A B, h3, EuclideanGeometry.angle_comm E D F]) h4
proof: (value)#2 => obtain ⟨x, -, h8⟩ := similar_iff_exists_pos_dist_eq.1 h7
proof: (value)#2 => have h9 := h8 1 2
proof: (value)#2 => have h10 := h8 2 0
proof: (value)#2 => simp at h9 h10
proof: (value)#2 => have h11 : x = #1 := mul_right_cancel₀ (dist_ne_zero.2 h2) (by linarith)
proof: (value)#2 => rw [h10, h11, h6]
proof: (value)#2 => norm_num
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < Real.pi → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = Real.pi - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos Real.pi, Real.sin Real.pi] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (Real.pi - y), Real.sin (Real.pi - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ (k : ℝ) (X Y Z : EuclideanSpace ℝ (Fin 2)), 0 < k → ∠ (k • X) (k • Y) (k • Z) = ∠ X Y Z := by
    intro k X Y Z hk
    simp only [EuclideanGeometry.angle, vsub_eq_sub, ← smul_sub, InnerProductGeometry.angle_smul_smul hk.ne']
  have h3 : ∀ k e z w : ℝ, 0 < k → 0 < e → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} → D ≠ E → ∠ B A C = ∠ E D F → ∠ A B C = ∠ D E F → dist A B = k * dist D E → dist E F = e → dist B C = z) → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} → D ≠ E → ∠ B A C = ∠ E D F → ∠ A B C = ∠ D E F → dist A B = k * dist D E → dist E F = e → dist B C = w) → z = w := by
    intro k e z w h4 h5 h6 h7
    obtain ⟨P0, Q0, R0, h8, h9, h10, h11, -, -, h12, -⟩ := h1 (Real.pi / 3) (Real.pi / 3) e (by positivity) (by positivity) (by linarith [Real.pi_pos]) h5
    have h13 : ¬ Collinear ℝ {k • R0, k • P0, k • Q0} := by
      rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_angle_eq_zero_or_angle_eq_pi, h2 k R0 P0 Q0 h4, EuclideanGeometry.angle_comm R0 P0 Q0, h11]
      rintro (h14 | h14 | h14 | h14)
      · exact h9 ((smul_right_injective _ h4.ne') h14).symm
      · exact h8 ((smul_right_injective _ h4.ne') h14).symm
      · linarith [Real.pi_pos]
      · linarith [Real.pi_pos]
    have h14 : ∠ (k • P0) (k • R0) (k • Q0) = ∠ P0 R0 Q0 := h2 k P0 R0 Q0 h4
    have h15 : ∠ (k • R0) (k • P0) (k • Q0) = ∠ R0 P0 Q0 := h2 k R0 P0 Q0 h4
    have h16 : dist (k • R0) (k • P0) = k * dist R0 P0 := by rw [dist_smul₀, Real.norm_of_nonneg h4.le]
    exact (h6 _ _ _ R0 P0 Q0 h13 h9.symm h14 h15 h16 h12).symm.trans (h7 _ _ _ R0 P0 Q0 h13 h9.symm h14 h15 h16 h12)
  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:4813 -->
```lane
stage: 9.5
lane: recover_reference_side
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 surface=1
bind: #1=q1 #2=q2 surface=2
signature: theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = #1 / #2 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = #3) : dist E F = ?1 := by
signature: theorem t (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = #1 * dist (![D, E, F] i) (![D, E, F] j)) (h2 : dist B C = #2) : dist E F = ?1 := by
proof: (value) => have h3 := h1 1 2
proof: (value) => simp at h3
proof: (value) => linarith
---
  intro v1 h
  have h1 : ∀ k : ℝ, 0 < k → ∀ D E F : EuclideanSpace ℝ (Fin 2), ∀ i j : Fin 3, dist (![k • D, k • E, k • F] i) (![k • D, k • E, k • F] j) = k * dist (![D, E, F] i) (![D, E, F] j) := by
    intro k hk D E F i j
    fin_cases i <;> fin_cases j <;> simp [dist_smul₀, abs_of_pos hk]
  have h2 : ∀ e : ℝ, 0 < e → dist (0 : EuclideanSpace ℝ (Fin 2)) (EuclideanSpace.single 0 e) = e := by
    intro e he
    simp [abs_of_pos he]
  have h3 : ∀ k b z w : ℝ, 0 < k → 0 < b → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = k * dist (![D, E, F] i) (![D, E, F] j)) → dist B C = b → dist E F = z) → (∀ A B C D E F : EuclideanSpace ℝ (Fin 2), (∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = k * dist (![D, E, F] i) (![D, E, F] j)) → dist B C = b → dist E F = w) → z = w := by
    intro k b z w h4 h5 h6 h7
    have h8 := h1 k h4 0 0 (EuclideanSpace.single 0 (b / k))
    have h9 : dist (k • (0 : EuclideanSpace ℝ (Fin 2))) (k • EuclideanSpace.single 0 (b / k)) = b := by
      rw [dist_smul₀, Real.norm_of_nonneg h4.le, h2 _ (by positivity)]
      field_simp
    exact (h6 _ _ _ 0 0 _ h8 h9).symm.trans (h7 _ _ _ 0 0 _ h8 h9)
  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:4887 -->
```lane
stage: 9.5
lane: construct_midline_similarity
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist (midpoint ℝ A B) (midpoint ℝ A C) = #1) : dist B C = ?1 := by
proof: (value) => rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), midpoint_vsub_midpoint_same_left, norm_smul, ← dist_eq_norm_vsub] at h1
proof: (value) => norm_num at h1
proof: (value) => linarith
---
  intro v1 h
  have h1 : ∀ d z w : ℝ, 0 < d → (∀ A B C : EuclideanSpace ℝ (Fin 2), dist (midpoint ℝ A B) (midpoint ℝ A C) = d → dist B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), dist (midpoint ℝ A B) (midpoint ℝ A C) = d → dist B C = w) → z = w := by
    intro d z w h2 h3 h4
    have h5 : dist (midpoint ℝ (0 : EuclideanSpace ℝ (Fin 2)) 0) (midpoint ℝ 0 (EuclideanSpace.single 0 (2 * d))) = d := by
      rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), midpoint_vsub_midpoint_same_left, norm_smul, ← dist_eq_norm_vsub]
      simp [abs_of_pos h2]
    exact (h3 0 0 _ h5).symm.trans (h4 0 0 _ h5)
  exact h1 _ _ _ (by norm_num) h t
```

<!-- foundations-strategy.md:5110 -->
```lane
stage: 9.6
lane: find_other_area
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 surface=1
bind: #1=q1 #2=q2 surface=2
signature: theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(#1 / #2) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #3) : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = ?1 := by
signature: theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-#1 : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #2) : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = ?1 := by
proof: (value) => rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h2
proof: (value) => generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
proof: (value) => norm_num at h2
proof: (value) => linarith
---
  intro v1 h
  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  have h2 : ∀ (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (a : ℝ), o.areaForm (a • EuclideanSpace.single 0 1) (o.rightAngleRotation (EuclideanSpace.single 0 1)) = a := by
    intro o a
    rw [map_smul, LinearMap.smul_apply, o.areaForm_rightAngleRotation_right, real_inner_self_eq_norm_sq]
    simp
  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h3 : ∀ k S z w : ℝ, 0 < k → 0 < S → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-k) • (C -ᵥ B) → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = S → |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-k) • (C -ᵥ B) → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = S → |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = w) → z = w := by
    intro k S z w h4 h5 h6 h7
    have h8 : (-k * (2 * S / k)) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = (-k) • ((2 * S / k) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, smul_smul]
    have h9 : |o.areaForm ((-k * (2 * S / k)) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = S := by
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2]
      rw [show -k * (2 * S / k) = -(2 * S) by field_simp, abs_neg, abs_of_pos (by positivity)]
      ring
    exact (h6 o _ 0 _ _ h8 h9).symm.trans (h7 o _ 0 _ _ h8 h9)
  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:5210 -->
```lane
stage: 9.6
lane: common_height
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 surface=1
bind: #1=q1 #2=q2 surface=2
signature: theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(#1 / #2) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #3) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = ?1 := by
signature: theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-#1 : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #2) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = ?1 := by
proof: (value) => rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]
proof: (value) => generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
proof: (value) => norm_num
proof: (value) => linarith
---
  intro v1 h
  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  have h2 : ∀ (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (a : ℝ), o.areaForm (a • EuclideanSpace.single 0 1) (o.rightAngleRotation (EuclideanSpace.single 0 1)) = a := by
    intro o a
    rw [map_smul, LinearMap.smul_apply, o.areaForm_rightAngleRotation_right, real_inner_self_eq_norm_sq]
    simp
  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h3 : ∀ k S z w : ℝ, 0 < k → 0 < S → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-k) • (C -ᵥ B) → |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = S → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-k) • (C -ᵥ B) → |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = S → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = w) → z = w := by
    intro k S z w h4 h5 h6 h7
    have h8 : |o.areaForm ((2 * S) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = S := by
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2, abs_of_pos (by positivity)]
      ring
    have h9 : (-k * (2 * S)) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = (-k) • ((2 * S) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, smul_smul]
    exact (h6 o _ 0 _ _ h9 h8).symm.trans (h7 o _ 0 _ _ h9 h8)
  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:5309 -->
```lane
stage: 9.6
lane: common_base_height_ratio
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 surface=1
bind: #1=q1 #2=q2 surface=2
signature: theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : C -ᵥ A = (#1 / #2 : ℝ) • (D -ᵥ A) + x • (B -ᵥ A)) (h2 : |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = #3) : |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = ?1 := by
signature: theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : C -ᵥ A = (#1 : ℝ) • (D -ᵥ A) + x • (B -ᵥ A)) (h2 : |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = #2) : |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = ?1 := by
proof: (value) => rw [h1, map_add, map_smul, map_smul, o.areaForm_apply_self, smul_zero, add_zero, smul_eq_mul, abs_mul]
proof: (value) => generalize |o.areaForm (B -ᵥ A) (D -ᵥ A)| = y at h2 ⊢
proof: (value) => norm_num
proof: (value) => linarith
---
  intro v1 h
  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  have h2 : ∀ (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (a : ℝ), o.areaForm (a • EuclideanSpace.single 0 1) (o.rightAngleRotation (EuclideanSpace.single 0 1)) = a := by
    intro o a
    rw [map_smul, LinearMap.smul_apply, o.areaForm_rightAngleRotation_right, real_inner_self_eq_norm_sq]
    simp
  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h3 : ∀ k S z w : ℝ, 0 < S → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), C -ᵥ A = k • (D -ᵥ A) + x • (B -ᵥ A) → |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = S → |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), C -ᵥ A = k • (D -ᵥ A) + x • (B -ᵥ A) → |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = S → |o.areaForm (B -ᵥ A) (C -ᵥ A)| / 2 = w) → z = w := by
    intro k S z w h5 h6 h7
    have h8 : |o.areaForm ((2 * S) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = S := by
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2, abs_of_pos (by positivity)]
      ring
    have h9 : k • o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = k • (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0) + (0 : ℝ) • ((2 * S) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by
      rw [vsub_eq_sub, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, zero_smul, add_zero]
    exact (h6 o 0 _ _ _ 0 h9 h8).symm.trans (h7 o 0 _ _ _ 0 h9 h8)
  exact h3 _ _ _ _ (by norm_num) h t
```

<!-- foundations-strategy.md:5387 -->
```lane
stage: 9.6
lane: recover_base_ratio
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 surface=1
bind: #1=q1 #2=q2 surface=2
signature: theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0) (h2 : A -ᵥ B = x • (C -ᵥ B)) (h3 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #1 / #2 * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2)) (h4 : dist B C = #3) : dist A B = ?1 := by
signature: theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ) (h1 : o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0) (h2 : A -ᵥ B = x • (C -ᵥ B)) (h3 : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #1 * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2)) (h4 : dist B C = #2) : dist A B = ?1 := by
proof: (value)#1 => rw [h2, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h3
proof: (value)#1 => have h5 : |x| = #1 / #2 := mul_right_cancel₀ (abs_ne_zero.2 h1) (by linarith)
proof: (value)#1 => rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h2, norm_smul, ← dist_eq_norm_vsub, dist_comm C B, h4, Real.norm_eq_abs, h5]
proof: (value)#1 => norm_num
proof: (value)#2 => rw [h2, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul] at h3
proof: (value)#2 => have h5 : |x| = #1 := mul_right_cancel₀ (abs_ne_zero.2 h1) (by linarith)
proof: (value)#2 => rw [dist_eq_norm_vsub (EuclideanSpace ℝ (Fin 2)), h2, norm_smul, ← dist_eq_norm_vsub, dist_comm C B, h4, Real.norm_eq_abs, h5]
proof: (value)#2 => norm_num
---
  intro v1 h
  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  have h2 : ∀ (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (a : ℝ), o.areaForm (a • EuclideanSpace.single 0 1) (o.rightAngleRotation (EuclideanSpace.single 0 1)) = a := by
    intro o a
    rw [map_smul, LinearMap.smul_apply, o.areaForm_rightAngleRotation_right, real_inner_self_eq_norm_sq]
    simp
  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h3 : ∀ k b z w : ℝ, 0 < k → 0 < b → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0 → A -ᵥ B = x • (C -ᵥ B) → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = k * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2) → dist B C = b → dist A B = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (x : ℝ), o.areaForm (C -ᵥ B) (D -ᵥ B) ≠ 0 → A -ᵥ B = x • (C -ᵥ B) → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = k * (|o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2) → dist B C = b → dist A B = w) → z = w := by
    intro k b z w h4 h5 h6 h7
    have h8 : o.areaForm (b • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0) ≠ 0 := by
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2]
      exact h5.ne'
    have h9 : (k * b) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = k • (b • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, smul_smul]
    have h10 : |o.areaForm ((k * b) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = k * (|o.areaForm (b • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2) := by
      simp only [vsub_eq_sub, sub_zero]
      rw [h2, h2, abs_of_pos (by positivity), abs_of_pos h5]
      ring
    have h11 : dist (0 : EuclideanSpace ℝ (Fin 2)) (b • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2))) = b := by
      simp [norm_smul, abs_of_pos h5]
    exact (h6 o _ 0 _ _ k h8 h9 h10 h11).symm.trans (h7 o _ 0 _ _ k h8 h9 h10 h11)
  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:5496 -->
```lane
stage: 9.6
lane: equal_base_boundary
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1
signature: theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-1 : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #1) : |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = ?1 := by
proof: (value) => rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]
proof: (value) => generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 ⊢
proof: (value) => norm_num
proof: (value) => linarith
---
  intro v1 h
  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  have h2 : ∀ (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (a : ℝ), o.areaForm (a • EuclideanSpace.single 0 1) (o.rightAngleRotation (EuclideanSpace.single 0 1)) = a := by
    intro o a
    rw [map_smul, LinearMap.smul_apply, o.areaForm_rightAngleRotation_right, real_inner_self_eq_norm_sq]
    simp
  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h3 : ∀ k S z w : ℝ, 0 < k → 0 < S → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-k) • (C -ᵥ B) → |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = S → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-k) • (C -ᵥ B) → |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = S → |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = w) → z = w := by
    intro k S z w h4 h5 h6 h7
    have h8 : |o.areaForm ((2 * S) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = S := by
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2, abs_of_pos (by positivity)]
      ring
    have h9 : (-k * (2 * S)) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2)) = (-k) • ((2 * S) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) := by
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, smul_smul]
    exact (h6 o _ 0 _ _ h9 h8).symm.trans (h7 o _ 0 _ _ h9 h8)
  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:5572 -->
```lane
stage: 9.6
lane: total_area_partition
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2 #3=s3
signature: theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : A -ᵥ B = (-(#1 / #2) : ℝ) • (C -ᵥ B)) (h2 : |o.areaForm (C -ᵥ A) (D -ᵥ A)| / 2 = #3) : |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = ?1 := by
proof: (value) => have h3 : B -ᵥ A = (#1 / {= #1 + #2} : ℝ) • (C -ᵥ A) := by
proof: (value) =>   rw [← vsub_sub_vsub_cancel_right C B A, ← neg_vsub_eq_vsub_rev A B] at h1
proof: (value) =>   rw [← neg_vsub_eq_vsub_rev A B]
proof: (value) =>   linear_combination (norm := module) (-(#2 / {= #1 + #2}) : ℝ) • h1
proof: (value) => rw [h3, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul]
proof: (value) => generalize |o.areaForm (C -ᵥ A) (D -ᵥ A)| = x at h2 ⊢
proof: (value) => norm_num
proof: (value) => linarith
---
  intro v1 h
  have h1 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨finrank_euclideanSpace_fin⟩
  have h2 : ∀ (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (a : ℝ), o.areaForm (a • EuclideanSpace.single 0 1) (o.rightAngleRotation (EuclideanSpace.single 0 1)) = a := by
    intro o a
    rw [map_smul, LinearMap.smul_apply, o.areaForm_rightAngleRotation_right, real_inner_self_eq_norm_sq]
    simp
  obtain ⟨o⟩ : Nonempty (Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) := ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation⟩
  have h3 : ∀ r T z w : ℝ, 0 < r → 0 < T → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-r) • (C -ᵥ B) → |o.areaForm (C -ᵥ A) (D -ᵥ A)| / 2 = T → |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = z) → (∀ [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) (A B C D : EuclideanSpace ℝ (Fin 2)), A -ᵥ B = (-r) • (C -ᵥ B) → |o.areaForm (C -ᵥ A) (D -ᵥ A)| / 2 = T → |o.areaForm (B -ᵥ A) (D -ᵥ A)| / 2 = w) → z = w := by
    intro r T z w h4 h5 h6 h7
    have h8 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ (r / (1 + r)) • ((2 * T) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2))) = (-r) • ((2 * T) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (r / (1 + r)) • ((2 * T) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)))) := by
      rw [vsub_eq_sub, vsub_eq_sub, smul_smul, zero_sub, ← sub_smul, smul_smul, ← neg_smul]
      congr 1
      field_simp
      ring
    have h9 : |o.areaForm ((2 * T) • (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ (0 : EuclideanSpace ℝ (Fin 2))) (o.rightAngleRotation (EuclideanSpace.single 0 1 : EuclideanSpace ℝ (Fin 2)) -ᵥ 0)| / 2 = T := by
      rw [vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h2, abs_of_pos (by positivity)]
      ring
    exact (h6 o 0 _ _ _ h8 h9).symm.trans (h7 o 0 _ _ _ h8 h9)
  exact h3 _ _ _ _ (by norm_num) (by norm_num) h t
```

<!-- foundations-strategy.md:5829 -->
```lane
stage: 9.7
lane: fortyfive
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: #1=s4
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 45 * π / 180) (h2 : ∠ A B C = 45 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist A C = #1) : dist A B = ?1 := by
proof: (value) => have h5 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h2, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h4] at h6
proof: (value) => have h7 := Real.mul_self_sqrt zero_le_two
proof: (value) => linear_combination √2 * h6 - dist A B / 2 * h7
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A B = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A B = w) → z = w := by
    intro x y c a z w h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, h11, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin y) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist A C = a := by
      rw [h15]
      field_simp
    exact (h18 A B C h11 h12 h13 h17).symm.trans (h19 A B C h11 h12 h13 h17)
  exact h2 _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

<!-- foundations-strategy.md:5950 -->
```lane
stage: 9.7
lane: fortyfive_perimeter
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: #1=s4
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 45 * π / 180) (h2 : ∠ A B C = 45 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist A C = #1) : dist A B + dist A C + dist B C = ?1 := by
proof: (value) => have h5 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => have h7 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h2, show (45 : ℝ) * π / 180 = π / 4 by ring] at h6 h7
proof: (value) => rw [Real.sin_pi_div_four] at h6
proof: (value) => rw [Real.cos_pi_div_four] at h7
proof: (value) => have h8 := Real.mul_self_sqrt zero_le_two
proof: (value) => linear_combination (√2 + 1) * h6 - h7 - dist A B / 2 * h8 + (√2 + 2) * h4
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A B + dist A C + dist B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A B + dist A C + dist B C = w) → z = w := by
    intro x y c a z w h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, h11, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin y) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist A C = a := by
      rw [h15]
      field_simp
    exact (h18 A B C h11 h12 h13 h17).symm.trans (h19 A B C h11 h12 h13 h17)
  exact h2 _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

<!-- foundations-strategy.md:6080 -->
```lane
stage: 9.7
lane: fortyfive_leg_from_hypotenuse
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s4
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 45 * π / 180) (h2 : ∠ A B C = 45 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist A B = #1 * √2) : dist A C = ?1 := by
proof: (value) => have h5 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h2, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h4] at h6
proof: (value) => have h7 := Real.mul_self_sqrt zero_le_two
proof: (value) => nlinarith
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A B = a → dist A C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A B = a → dist A C = w) → z = w := by
    intro x y c a z w h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, h11, h12, h13, h14, h15, h16⟩ := h1 x y (a) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist A B = a := by
      rw [h14]
    exact (h18 A B C h11 h12 h13 h17).symm.trans (h19 A B C h11 h12 h13 h17)
  exact h2 _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

<!-- foundations-strategy.md:6200 -->
```lane
stage: 9.7
lane: inverse_scale_triangle
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s4
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 45 * π / 180) (h2 : ∠ A B C = 45 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist A B = #1 * √2) : dist A C = ?1 := by
proof: (value) => have h5 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h2, show (45 : ℝ) * π / 180 = π / 4 by ring, Real.sin_pi_div_four, h4] at h6
proof: (value) => have h7 := Real.mul_self_sqrt zero_le_two
proof: (value) => nlinarith
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A B = a → dist A C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A B = a → dist A C = w) → z = w := by
    intro x y c a z w h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, h11, h12, h13, h14, h15, h16⟩ := h1 x y (a) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist A B = a := by
      rw [h14]
    exact (h18 A B C h11 h12 h13 h17).symm.trans (h19 A B C h11 h12 h13 h17)
  exact h2 _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

<!-- foundations-strategy.md:6320 -->
```lane
stage: 9.7
lane: scale_ratio_table
tool: lean
kind: value
type: record
read: $0, $1, $2 => ($0, $1, $2)
hole-type: ℝ ; ℝ ; ℝ
bind: #1=s4
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 45 * π / 180) (h2 : ∠ A B C = 45 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist A C = #1) : dist A C = ?1 ∧ dist B C = ?2 ∧ dist A B = ?3 := by
proof: (value) => have h5 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h6 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => have h7 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h2, show (45 : ℝ) * π / 180 = π / 4 by ring] at h6 h7
proof: (value) => rw [Real.sin_pi_div_four] at h6
proof: (value) => rw [Real.cos_pi_div_four] at h7
proof: (value) => have h8 := Real.mul_self_sqrt zero_le_two
proof: (value) => refine ⟨h4, ?_, ?_⟩
proof: (value) => · linear_combination h6 - h7 + h4
proof: (value) => · linear_combination √2 * h6 - dist A B / 2 * h8 + √2 * h4
---
  intro v1 v2 v3 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z1 z2 z3 w1 w2 w3 : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A C = z1 ∧ dist B C = z2 ∧ dist A B = z3) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A C = a → dist A C = w1 ∧ dist B C = w2 ∧ dist A B = w3) → z1 = w1 ∧ z2 = w2 ∧ z3 = w3 := by
    intro x y c a z1 z2 z3 w1 w2 w3 h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, h11, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin y) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist A C = a := by
      rw [h15]
      field_simp
    exact ⟨(h18 A B C h11 h12 h13 h17).1.symm.trans (h19 A B C h11 h12 h13 h17).1, (h18 A B C h11 h12 h13 h17).2.1.symm.trans (h19 A B C h11 h12 h13 h17).2.1, (h18 A B C h11 h12 h13 h17).2.2.symm.trans (h19 A B C h11 h12 h13 h17).2.2⟩
  exact h2 _ _ _ _ _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

<!-- foundations-strategy.md:6457 -->
```lane
stage: 9.7
lane: thirty_sixty
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s4
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist B C = #1) : dist A B = ?1 := by
proof: (value) => have h5 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h4] at h6
proof: (value) => linarith
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist B C = a → dist A B = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist B C = a → dist A B = w) → z = w := by
    intro x y c a z w h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, h11, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin x) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist B C = a := by
      rw [h16]
      field_simp
    exact (h18 A B C h11 h12 h13 h17).symm.trans (h19 A B C h11 h12 h13 h17)
  exact h2 _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

<!-- foundations-strategy.md:6575 -->
```lane
stage: 9.7
lane: thirty_sixty_short_from_hypotenuse
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s4
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist A B = #1) : dist B C = ?1 := by
proof: (value) => have h5 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h4] at h6
proof: (value) => linarith
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A B = a → dist B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A B = a → dist B C = w) → z = w := by
    intro x y c a z w h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, h11, h12, h13, h14, h15, h16⟩ := h1 x y (a) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist A B = a := by
      rw [h14]
    exact (h18 A B C h11 h12 h13 h17).symm.trans (h19 A B C h11 h12 h13 h17)
  exact h2 _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

<!-- foundations-strategy.md:6714 -->
```lane
stage: 9.7
lane: thirty_sixty_long_from_short
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: #1=s4
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist B C = #1) : dist A C = ?1 := by
proof: (value) => have h5 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => have h7 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring] at h6 h7
proof: (value) => rw [Real.cos_pi_div_three, h4] at h6
proof: (value) => rw [Real.sin_pi_div_three] at h7
proof: (value) => linear_combination -h7 + √3 * h6
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist B C = a → dist A C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist B C = a → dist A C = w) → z = w := by
    intro x y c a z w h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, h11, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin x) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist B C = a := by
      rw [h16]
      field_simp
    exact (h18 A B C h11 h12 h13 h17).symm.trans (h19 A B C h11 h12 h13 h17)
  exact h2 _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

<!-- foundations-strategy.md:6841 -->
```lane
stage: 9.7
lane: thirty_sixty_short_from_long
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s4
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist A C = #1 * √3) : dist B C = ?1 := by
proof: (value) => have h5 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => have h7 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring] at h6 h7
proof: (value) => rw [Real.cos_pi_div_three] at h6
proof: (value) => rw [Real.sin_pi_div_three, h4] at h7
proof: (value) => have h8 : (0 : ℝ) < √3 := by positivity
proof: (value) => nlinarith
---
  intro v1 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z w : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A C = a → dist B C = z) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist A C = a → dist B C = w) → z = w := by
    intro x y c a z w h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, h11, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin y) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist A C = a := by
      rw [h15]
      field_simp
    exact (h18 A B C h11 h12 h13 h17).symm.trans (h19 A B C h11 h12 h13 h17)
  exact h2 _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

<!-- foundations-strategy.md:6971 -->
```lane
stage: 9.7
lane: construct_equilateral_altitude
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: #1=s1
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = #1) (h2 : dist A C = #1) (h3 : dist B C = #1) (h4 : Sbtw ℝ B D C) (h5 : ∠ A D B = π / 2) : dist A D = ?1 := by
proof: (value) => have h6 : ∠ A D C = π / 2 := by
proof: (value) =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi A h4.angle₁₂₃_eq_pi]
proof: (value) => have h7 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D B).2 h5
proof: (value) => have h8 := (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h6
proof: (value) => have h9 := EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h4.angle₁₂₃_eq_pi
proof: (value) => have h10 : dist B D = {= #1 / 2} := by nlinarith
proof: (value) => have h11 := Real.mul_self_sqrt zero_le_three
proof: (value) => nlinarith [dist_nonneg (x := A) (y := D), Real.sqrt_nonneg 3]
---
  intro v1 h
  have h1 : ∀ s z w : ℝ, 0 < s → (∀ A B C D : EuclideanSpace ℝ (Fin 2), dist A B = s → dist A C = s → dist B C = s → Sbtw ℝ B D C → ∠ A D B = π / 2 → dist A D = z) → (∀ A B C D : EuclideanSpace ℝ (Fin 2), dist A B = s → dist A C = s → dist B C = s → Sbtw ℝ B D C → ∠ A D B = π / 2 → dist A D = w) → z = w := by
    intro s z w h2 h3 h4
    have h5 : (0 : ℝ) ≤ 3 := by norm_num
    have h6 : dist (!₂[0, s / 2 * √3] : EuclideanSpace ℝ (Fin 2)) (!₂[-(s / 2), 0] : EuclideanSpace ℝ (Fin 2)) = s := by
      simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, abs_of_pos h2, abs_of_nonneg (Real.sqrt_nonneg 3)]
      rw [Real.sqrt_eq_iff_mul_self_eq_of_pos h2]
      nlinarith [Real.sq_sqrt h5]
    have h7 : dist (!₂[0, s / 2 * √3] : EuclideanSpace ℝ (Fin 2)) (!₂[s / 2, 0] : EuclideanSpace ℝ (Fin 2)) = s := by
      simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, abs_of_pos h2, abs_of_nonneg (Real.sqrt_nonneg 3)]
      rw [Real.sqrt_eq_iff_mul_self_eq_of_pos h2]
      nlinarith [Real.sq_sqrt h5]
    have h8 : dist (!₂[-(s / 2), 0] : EuclideanSpace ℝ (Fin 2)) (!₂[s / 2, 0] : EuclideanSpace ℝ (Fin 2)) = s := by
      simp [EuclideanSpace.dist_eq, Fin.sum_univ_two]
      rw [Real.dist_eq, show -(s / 2) - s / 2 = -s by ring, abs_neg, abs_of_pos h2]
    have h9 : Sbtw ℝ (!₂[-(s / 2), 0] : EuclideanSpace ℝ (Fin 2)) (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) (!₂[s / 2, 0] : EuclideanSpace ℝ (Fin 2)) := by
      have h10 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) = midpoint ℝ (!₂[-(s / 2), 0] : EuclideanSpace ℝ (Fin 2)) (!₂[s / 2, 0] : EuclideanSpace ℝ (Fin 2)) := by
        ext i; fin_cases i <;> simp [midpoint_eq_smul_add]
      rw [h10]
      refine sbtw_midpoint_of_ne ℝ (fun h11 => ?_)
      have h12 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h11
      simp at h12
      linarith
    have h10 : ∠ (!₂[0, s / 2 * √3] : EuclideanSpace ℝ (Fin 2)) (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) (!₂[-(s / 2), 0] : EuclideanSpace ℝ (Fin 2)) = π / 2 := by
      rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
      simp [PiLp.inner_apply, Fin.sum_univ_two]
    exact (h3 _ _ _ _ h6 h7 h8 h9 h10).symm.trans (h4 _ _ _ _ h6 h7 h8 h9 h10)
  exact h1 _ _ _ (by norm_num) h t
```

<!-- beside-claims.md:763 -->
```lane
stage: 9.13
lane: short_leg_sides
tool: lean
kind: value
type: record
read: ($0, $1, $2) => ($0, $1, $2)
hole-type: ℝ ; ℝ ; ℝ
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist B C = #q4) : dist B C = ?1 ∧ dist A C = ?2 ∧ dist A B = ?3 := by
proof: (value) => have h5 : ∠ A C B = π / 2 := by linarith
proof: (value) => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => have h7 := EuclideanGeometry.sin_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: (value) => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring] at h6 h7
proof: (value) => rw [Real.cos_pi_div_three, h4] at h6
proof: (value) => rw [Real.sin_pi_div_three] at h7
proof: (value) => exact ⟨h4, by linear_combination -h7 + √3 * h6, by linarith⟩
---
  intro v1 v2 v3 h
  have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
    have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
      intro x y r s h2 h3
      rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
      simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
      ring_nf
    have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
      intro x r h3
      rw [norm_smul, Real.norm_of_nonneg h3.le]
      simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
    intro x y r h3 h4 h5 h11
    have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
    have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
      ext i; fin_cases i <;> simp
    have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
      ext i; fin_cases i
      · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
      · simp [Real.sin_pi_sub]; field_simp
    have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
    have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
    have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
    have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
      intro h
      rw [← h, dist_self] at h12
      linarith
    have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h13
      have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
      linarith
    have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
      intro h
      rw [← h, dist_self] at h14
      have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
      linarith
    have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
      rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
    have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
      rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
    refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
    linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
  have h2 : ∀ x y c a z0 z1 z2 w0 w1 w2 : ℝ, 0 < x → 0 < y → 0 < c → x + y + c = π → 0 < a → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist B C = a → dist B C = z0 ∧ dist A C = z1 ∧ dist A B = z2) → (∀ A B C : EuclideanSpace ℝ (Fin 2), ∠ B A C = x → ∠ A B C = y → ∠ A C B = c → dist B C = a → dist B C = w0 ∧ dist A C = w1 ∧ dist A B = w2) → z0 = w0 ∧ z1 = w1 ∧ z2 = w2 := by
    intro x y c a z0 z1 z2 w0 w1 w2 h3 h4 h5 h6 h7 h18 h19
    have h8 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
    have h9 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
    have h10 := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith : x + y < π)
    obtain ⟨A, B, C, -, -, -, h11, h12, h13, h14, h15, h16⟩ := h1 x y (a * Real.sin (x + y) / Real.sin x) h3 h4 (by linarith) (by positivity)
    replace h13 : ∠ A C B = c := by rw [h13]; linarith
    have h17 : dist B C = a := by
      rw [h16]
      field_simp
    exact ⟨(h18 A B C h11 h12 h13 h17).1.symm.trans (h19 A B C h11 h12 h13 h17).1, (h18 A B C h11 h12 h13 h17).2.1.symm.trans (h19 A B C h11 h12 h13 h17).2.1, (h18 A B C h11 h12 h13 h17).2.2.symm.trans (h19 A B C h11 h12 h13 h17).2.2⟩
  exact h2 _ _ _ _ _ _ _ _ _ _ (by positivity) (by positivity) (by positivity) (by ring) (by positivity) h t
```

<!-- euclidea-circles.md:319 -->
```lane
stage: 10.14
lane: tangent_length_from_point
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search('^Point', q) => #1=s2 #2=s1
bind: #1=s1 #2=s2
signature: theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (P T : EuclideanSpace ℝ (Fin 2)) (h1 : s.radius = #1) (h2 : dist P s.center = #2) (h3 : s.IsTangentAt T line[ℝ, P, T]) : dist P T = ?1 := by
proof: (value) => have h4 := h3.power_eq_dist_sq
proof: (value) => rw [EuclideanGeometry.Sphere.power, h1, h2] at h4
proof: (value) => nlinarith [dist_nonneg (x := P) (y := T)]
---
  intro v1 h
  have h1 : dist (!₂[?1, 0] : EuclideanSpace ℝ (Fin 2)) (EuclideanGeometry.Sphere.mk (!₂[0, #1] : EuclideanSpace ℝ (Fin 2)) #1).center = #2 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h2 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) ∈ EuclideanGeometry.Sphere.mk (!₂[0, #1] : EuclideanSpace ℝ (Fin 2)) #1 := by
    rw [EuclideanGeometry.mem_sphere]
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h3 : (EuclideanGeometry.Sphere.mk (!₂[0, #1] : EuclideanSpace ℝ (Fin 2)) #1).IsTangentAt !₂[0, 0] line[ℝ, !₂[?1, 0], !₂[0, 0]] := by
    rw [EuclideanGeometry.Sphere.isTangentAt_iff_dist_sq_eq_power h2, EuclideanGeometry.Sphere.power]
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  exact (h (EuclideanGeometry.Sphere.mk !₂[0, #1] #1) !₂[?1, 0] !₂[0, 0] rfl h1 h3).symm.trans (t (EuclideanGeometry.Sphere.mk !₂[0, #1] #1) !₂[?1, 0] !₂[0, 0] rfl h1 h3)
```

<!-- euclidea-circles.md:386 -->
```lane
stage: 10.15
lane: chord_from_center_distance
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search('^The midpoint', q) => #1=s2 #2=s1
bind: #1=s1 #2=s2
signature: theorem t (O A B : EuclideanSpace ℝ (Fin 2)) (h1 : dist O A = #1) (h2 : dist O B = #1) (h3 : dist O (midpoint ℝ A B) = #2) : dist A B = ?1 := by
proof: (value) => have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq O A B
proof: (value) => rw [h1, h2, h3] at h4
proof: (value) => nlinarith [dist_nonneg (x := A) (y := B)]
---
  intro v1 h
  have h1 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[-?1 / 2, #2] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h2 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[?1 / 2, #2] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h3 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) (midpoint ℝ !₂[-?1 / 2, #2] !₂[?1 / 2, #2]) = #2 := by norm_num [midpoint_eq_smul_add, EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  exact (h _ _ _ h1 h2 h3).symm.trans (t _ _ _ h1 h2 h3)
```

<!-- euclidea-circles.md:449 -->
```lane
stage: 10.16
lane: thales_third_side
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : dist A B = #1) (h2 : dist C (midpoint ℝ A B) = dist A B / 2) (h3 : dist C A = #2) : dist C B = ?1 := by
proof: (value) => have h4 := EuclideanGeometry.dist_sq_add_dist_sq_eq_two_mul_dist_midpoint_sq_add_half_dist_sq C A B
proof: (value) => rw [h2, h1, h3] at h4
proof: (value) => nlinarith [dist_nonneg (x := C) (y := B)]
---
  intro v1 h
  have h1 : dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h2 : dist (!₂[#2 ^ 2 / #1 - #1 / 2, #2 * ?1 / #1] : EuclideanSpace ℝ (Fin 2)) (midpoint ℝ !₂[-#1 / 2, 0] !₂[#1 / 2, 0]) = dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] / 2 := by norm_num [midpoint_eq_smul_add, EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h3 : dist (!₂[#2 ^ 2 / #1 - #1 / 2, #2 * ?1 / #1] : EuclideanSpace ℝ (Fin 2)) !₂[-#1 / 2, 0] = #2 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  exact (h _ _ _ h1 h2 h3).symm.trans (t _ _ _ h1 h2 h3)
```

<!-- euclidea-circles.md:511 -->
```lane
stage: 10.17
lane: incircle_vertex_tangent
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2 #3=s3
signature: theorem t (s : EuclideanGeometry.Sphere (EuclideanSpace ℝ (Fin 2))) (A B C D E F : EuclideanSpace ℝ (Fin 2)) (h1 : Wbtw ℝ B D C) (h2 : Wbtw ℝ C E A) (h3 : Wbtw ℝ A F B) (h4 : s.IsTangentAt D line[ℝ, B, C]) (h5 : s.IsTangentAt E line[ℝ, C, A]) (h6 : s.IsTangentAt F line[ℝ, A, B]) (h7 : dist B C = #1) (h8 : dist C A = #2) (h9 : dist A B = #3) : dist A F = ?1 := by
proof: (value) => have h10 := h5.dist_eq_of_mem_of_mem h6 (right_mem_affineSpan_pair ℝ C A) (left_mem_affineSpan_pair ℝ A B)
proof: (value) => have h11 := h4.dist_eq_of_mem_of_mem h6 (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ A B)
proof: (value) => have h12 := h4.dist_eq_of_mem_of_mem h5 (right_mem_affineSpan_pair ℝ B C) (left_mem_affineSpan_pair ℝ C A)
proof: (value) => linarith [h1.dist_add_dist, h2.dist_add_dist, h3.dist_add_dist, dist_comm D C, dist_comm E A, dist_comm F B]
---
  intro v1 h
  obtain ⟨y, h1, h2⟩ : ∃ y : ℝ, 0 < y ∧ y ^ 2 = #3 ^ 2 - ((#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1)) ^ 2 := ⟨√(#3 ^ 2 - ((#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1)) ^ 2), Real.sqrt_pos.2 (by norm_num), Real.sq_sqrt (by norm_num)⟩
  have h3 : ∀ (p q : EuclideanSpace ℝ (Fin 2)) (r : ℝ), 0 ≤ r → (p 0 - q 0) ^ 2 + (p 1 - q 1) ^ 2 = r ^ 2 → dist p q = r := by
    intro p q r h4 h5
    rw [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, Real.dist_eq, sq_abs, sq_abs, h5, Real.sqrt_sq h4]
  have h4 : ∀ (c p q r : EuclideanSpace ℝ (Fin 2)) (ρ : ℝ), dist p c = ρ → Wbtw ℝ q p r → (q 0 - p 0) * (p 0 - c 0) + (q 1 - p 1) * (p 1 - c 1) = 0 → (r 0 - p 0) * (p 0 - c 0) + (r 1 - p 1) * (p 1 - c 1) = 0 → (EuclideanGeometry.Sphere.mk c ρ).IsTangentAt p line[ℝ, q, r] := by
    intro c p q r ρ h5 h6 h7 h8
    refine ⟨EuclideanGeometry.mem_sphere.2 h5, h6.mem_affineSpan, affineSpan_le.2 ?_⟩
    rintro z (rfl | rfl) <;> simpa [EuclideanGeometry.Sphere.mem_orthRadius_iff_inner_left, PiLp.inner_apply, Fin.sum_univ_two, mul_comm] using by linarith
  have w1 : Wbtw ℝ (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 + #3 - #2) / 2, 0] !₂[#1, 0] := ⟨(#1 + #3 - #2) / (2 * #1), ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩
  have w2 : Wbtw ℝ (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 + (#1 + #2 - #3) / (2 * #2) * ((#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1) - #1), (#1 + #2 - #3) / (2 * #2) * y] !₂[(#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1), y] := ⟨(#1 + #2 - #3) / (2 * #2), ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩
  have w3 : Wbtw ℝ (!₂[(#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1), y] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 + #3 - #2) / (2 * #3) * ((#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1)), (#1 + #3 - #2) / (2 * #3) * y] !₂[0, 0] := Wbtw.symm ⟨(#1 + #3 - #2) / (2 * #3), ⟨by norm_num, by norm_num⟩, by ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]⟩
  have k1 := h4 !₂[(#1 + #3 - #2) / 2, #1 * y / (#1 + #2 + #3)] _ _ _ (#1 * y / (#1 + #2 + #3)) (h3 _ _ _ (by positivity) (by simp)) w1 (by simp) (by simp)
  have k2 := h4 !₂[(#1 + #3 - #2) / 2, #1 * y / (#1 + #2 + #3)] _ _ _ (#1 * y / (#1 + #2 + #3)) (h3 _ _ _ (by positivity) (by simp; nlinarith [h2])) w2 (by simp; nlinarith [h2]) (by simp; nlinarith [h2])
  have k3 := h4 !₂[(#1 + #3 - #2) / 2, #1 * y / (#1 + #2 + #3)] _ _ _ (#1 * y / (#1 + #2 + #3)) (h3 _ _ _ (by positivity) (by simp; nlinarith [h2])) w3 (by simp; nlinarith [h2]) (by simp; nlinarith [h2])
  have d1 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1, 0] = #1 := h3 _ _ _ (by norm_num) (by simp)
  have d2 : dist (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1), y] = #2 := h3 _ _ _ (by norm_num) (by simp; nlinarith [h2])
  have d3 : dist (!₂[(#1 ^ 2 + #3 ^ 2 - #2 ^ 2) / (2 * #1), y] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] = #3 := h3 _ _ _ (by norm_num) (by simp; nlinarith [h2])
  exact (h _ _ _ _ _ _ _ w1 w2 w3 k1 k2 k3 d1 d2 d3).symm.trans (t _ _ _ _ _ _ _ w1 w2 w3 k1 k2 k3 d1 d2 d3)
```

<!-- euclidea-circles.md:669 -->
```lane
stage: 10.19
lane: chord_segment_product
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2 #3=s3
signature: theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : ∠ A P B = π) (h3 : ∠ C P D = π) (h4 : dist A P = #1) (h5 : dist B P = #2) (h6 : dist C P = #3) : dist D P = ?1 := by
proof: (value) => have h7 := EuclideanGeometry.mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h1 h2 h3
proof: (value) => rw [h4, h5, h6] at h7
proof: (value) => linarith
---
  intro v1 h
  have c1 : EuclideanGeometry.Cospherical {(!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)), !₂[#2, 0], !₂[0, -#3], !₂[0, ?1]} := by
    refine ⟨!₂[(#2 - #1) / 2, (?1 - #3) / 2], dist (!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#2 - #1) / 2, (?1 - #3) / 2], ?_⟩
    simp only [Set.mem_insert_iff, Set.mem_singleton_iff]
    rintro p (rfl | rfl | rfl | rfl) <;> norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have a1 : ∠ (!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)) 0 !₂[#2, 0] = π := by
    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]
    refine ⟨by simp, -(#2 / #1), by norm_num, by ext i; fin_cases i <;> norm_num⟩
  have a2 : ∠ (!₂[0, -#3] : EuclideanSpace ℝ (Fin 2)) 0 !₂[0, ?1] = π := by
    rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, InnerProductGeometry.angle_eq_pi_iff]
    refine ⟨by simp, -(?1 / #3), by norm_num, by ext i; fin_cases i <;> norm_num⟩
  have d1 : dist (!₂[-#1, 0] : EuclideanSpace ℝ (Fin 2)) 0 = #1 := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have d2 : dist (!₂[#2, 0] : EuclideanSpace ℝ (Fin 2)) 0 = #2 := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have d3 : dist (!₂[0, -#3] : EuclideanSpace ℝ (Fin 2)) 0 = #3 := by norm_num [dist_zero_right, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  exact (h _ _ _ _ _ c1 a1 a2 d1 d2 d3).symm.trans (t _ _ _ _ _ c1 a1 a2 d1 d2 d3)
```

<!-- euclidea-coordinates.md:292 -->
```lane
stage: 11.20
lane: circumcentre_point
tool: lean
kind: value
type: tuple
hole-type: ℝ ; ℝ
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6
signature: theorem t : dist !₂[?1, ?2] !₂[(#1 : ℝ), #(2)] = dist (!₂[?1, ?2] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] ∧ dist !₂[?1, ?2] !₂[(#3 : ℝ), #(4)] = dist (!₂[?1, ?2] : EuclideanSpace ℝ (Fin 2)) !₂[#(5), #(6)] := by
proof: (value) => norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
---
  intro v1 v2 h
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h
  constructor <;> nlinarith [h.1, h.2]
```

<!-- euclidea-coordinates.md:344 -->
```lane
stage: 11.20
lane: circumradius
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6
signature: theorem t : ∃ O : EuclideanSpace ℝ (Fin 2), dist O !₂[#(1), #(2)] = ?1 ∧ dist O !₂[#(3), #(4)] = ?1 ∧ dist O !₂[#(5), #(6)] = ?1 := by
proof: (value) => refine ⟨!₂[{= ((#3 ** 2 + #4 ** 2 - #1 ** 2 - #2 ** 2) * (2 * (#6 - #4)) - (2 * (#4 - #2)) * (#5 ** 2 + #6 ** 2 - #3 ** 2 - #4 ** 2)) / ((2 * (#3 - #1)) * (2 * (#6 - #4)) - (2 * (#4 - #2)) * (2 * (#5 - #3)))}, {= ((2 * (#3 - #1)) * (#5 ** 2 + #6 ** 2 - #3 ** 2 - #4 ** 2) - (#3 ** 2 + #4 ** 2 - #1 ** 2 - #2 ** 2) * (2 * (#5 - #3))) / ((2 * (#3 - #1)) * (2 * (#6 - #4)) - (2 * (#4 - #2)) * (2 * (#5 - #3)))}], ?_, ?_, ?_⟩ <;> rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by positivity)] <;> norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs, mul_mul_mul_comm]
---
  rintro v1 ⟨O, h1, h2, h3⟩
  have h4 : v1 ^ 2 = (O.ofLp 0 - #(1)) ^ 2 + (O.ofLp 1 - #(2)) ^ 2 := by
    rw [← h1, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h5 : v1 ^ 2 = (O.ofLp 0 - #(3)) ^ 2 + (O.ofLp 1 - #(4)) ^ 2 := by
    rw [← h2, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h6 : v1 ^ 2 = (O.ofLp 0 - #(5)) ^ 2 + (O.ofLp 1 - #(6)) ^ 2 := by
    rw [← h3, EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
    simp [Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h7 : 0 ≤ v1 := by rw [← h1]; exact dist_nonneg
  have h8 : O.ofLp 0 = ((#(3) ^ 2 + #(4) ^ 2 - #(1) ^ 2 - #(2) ^ 2) * (2 * (#(6) - #(4))) - (2 * (#(4) - #(2))) * (#(5) ^ 2 + #(6) ^ 2 - #(3) ^ 2 - #(4) ^ 2)) / ((2 * (#(3) - #(1))) * (2 * (#(6) - #(4))) - (2 * (#(4) - #(2))) * (2 * (#(5) - #(3)))) := by
    rw [eq_div_iff (by norm_num)]
    linear_combination (2 * (#(6) - #(4))) * (h5 - h4) - (2 * (#(4) - #(2))) * (h6 - h5)
  have h9 : O.ofLp 1 = ((2 * (#(3) - #(1))) * (#(5) ^ 2 + #(6) ^ 2 - #(3) ^ 2 - #(4) ^ 2) - (#(3) ^ 2 + #(4) ^ 2 - #(1) ^ 2 - #(2) ^ 2) * (2 * (#(5) - #(3)))) / ((2 * (#(3) - #(1))) * (2 * (#(6) - #(4))) - (2 * (#(4) - #(2))) * (2 * (#(5) - #(3)))) := by
    rw [eq_div_iff (by norm_num)]
    linear_combination (2 * (#(3) - #(1))) * (h6 - h5) - (2 * (#(5) - #(3))) * (h5 - h4)
  rw [h8, h9] at h4
  have h10 : v1 ^ 2 = ?(1) ^ 2 := by
    rw [h4]
    norm_num [mul_pow]
  exact (pow_left_inj₀ h7 (by positivity) two_ne_zero).1 h10
```

<!-- euclidea-coordinates.md:417 -->
```lane
stage: 11.21
lane: bisector_axis_point
tool: lean
kind: value
type: rational
hole-type: ℝ
bind: search('on the', q) => #1=s2 #2=s3 #3=s4 #4=s5
bind: #1=s1 #2=s2 #3=s3 #4=s4
signature: theorem t : !₂[?1, 0] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] := by
proof: (value) => rw [AffineSubspace.mem_perpBisector_iff_dist_eq]
proof: (value) => norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
---
  intro v1 h
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq] at h
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_inj, add_nonneg, sq_nonneg] at h
  nlinarith [h]
```

<!-- euclidea-coordinates.md:550 -->
```lane
stage: 11.22
lane: reflect_point_in_line
tool: lean
kind: value
type: tuple
hole-type: ℝ ; ℝ
bind: search('^The line', q) => #1=s5 #2=s6 #3=s1 #4=s2 #5=s3 #6=s4
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6
signature: theorem t : !₂[#(3), #(4)] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[?1, ?2] ∧ !₂[#(5), #(6)] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[?1, ?2] ∧ (!₂[?1, ?2] : EuclideanSpace ℝ (Fin 2)) ≠ !₂[#(1), #(2)] := by
proof: (value) => simp only [AffineSubspace.mem_perpBisector_iff_dist_eq]
proof: (value) => refine ⟨by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs], by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs], by norm_num⟩
---
  rintro v1 v2 ⟨h1, h2, h3⟩
  rw [AffineSubspace.mem_perpBisector_iff_dist_eq] at h1 h2
  have h4 := congrArg (fun r : ℝ => r ^ 2) h1
  have h5 := congrArg (fun r : ℝ => r ^ 2) h2
  simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sq_sqrt, add_nonneg, sq_nonneg] at h4 h5
  have h6 : (v1 - #1) * (#5 - #3) + (v2 - #2) * (#6 - #4) = 0 := by nlinarith
  have h7 : (v1 - #1) ^ 2 + (v2 - #2) ^ 2 + 2 * ((v1 - #1) * (#1 - #3) + (v2 - #2) * (#2 - #4)) = 0 := by nlinarith
  have h8 : ((v2 - #2) * (#5 - #3) - (v1 - #1) * (#6 - #4)) * ((v2 - #2) * (#5 - #3) - (v1 - #1) * (#6 - #4) + 2 * ((#2 - #4) * (#5 - #3) - (#1 - #3) * (#6 - #4))) = 0 := by
    linear_combination ((#5 - #3) ^ 2 + (#6 - #4) ^ 2) * h7 - ((v1 - #1) * (#5 - #3) + (v2 - #2) * (#6 - #4) + 2 * ((#1 - #3) * (#5 - #3) + (#2 - #4) * (#6 - #4))) * h6
  rcases mul_eq_zero.1 h8 with h9 | h9
  · exfalso
    have h10 : ((v1 - #1) ^ 2 + (v2 - #2) ^ 2) * ((#5 - #3) ^ 2 + (#6 - #4) ^ 2) = 0 := by
      linear_combination ((v1 - #1) * (#5 - #3) + (v2 - #2) * (#6 - #4)) * h6 + ((v2 - #2) * (#5 - #3) - (v1 - #1) * (#6 - #4)) * h9
    have h11 : (v1 - #1) ^ 2 + (v2 - #2) ^ 2 = 0 := by
      rcases mul_eq_zero.1 h10 with h12 | h12
      · exact h12
      · norm_num at h12
    apply h3
    have h12 : v1 = #1 := by nlinarith [sq_nonneg (v1 - #1), sq_nonneg (v2 - #2)]
    have h13 : v2 = #2 := by nlinarith [sq_nonneg (v1 - #1), sq_nonneg (v2 - #2)]
    rw [h12, h13]
  · constructor <;> nlinarith
```

<!-- euclidea-coordinates.md:627 -->
```lane
stage: 11.23
lane: parallelogram_other_diagonal
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: #1=s1 #2=s2 #3=s3
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B -ᵥ A = C -ᵥ D) (h2 : dist A B = #1) (h3 : dist B C = #2) (h4 : dist A C = #3) : dist B D = ?1 := by
proof: (value) => rw [vsub_eq_sub, vsub_eq_sub] at h1
proof: (value) => have h5 := parallelogram_law_with_norm ℝ (C - B) (B - A)
proof: (value) => rw [sub_add_sub_cancel, show C - B - (B - A) = -(B - D) by rw [h1]; abel, norm_neg, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, dist_comm C B, dist_comm B A, dist_comm C A, h2, h3, h4] at h5
proof: (value) => nlinarith [dist_nonneg (x := B) (y := D), Real.sq_sqrt (show (0 : ℝ) ≤ {= (2 * (#1 ** 2 + #2 ** 2) - #3 ** 2) // max(k * k for k in range(1, isqrt((2 * (#1 ** 2 + #2 ** 2) - #3 ** 2)) + 1) if (2 * (#1 ** 2 + #2 ** 2) - #3 ** 2) % (k * k) == 0)} by norm_num), Real.sqrt_nonneg {= (2 * (#1 ** 2 + #2 ** 2) - #3 ** 2) // max(k * k for k in range(1, isqrt((2 * (#1 ** 2 + #2 ** 2) - #3 ** 2)) + 1) if (2 * (#1 ** 2 + #2 ** 2) - #3 ** 2) % (k * k) == 0)}]
---
  intro v1 h
  have h0 : (0 : ℝ) ≤ #2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2 := by norm_num
  have h1 : (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[#1, 0] = !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1), √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] -ᵥ !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1) + #1, √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] := by
    ext i; fin_cases i <;> simp
  have h2 : dist (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h3 : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1), √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] = #2 := by
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sq_sqrt h0, div_pow, mul_pow, Real.sq_sqrt, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  have h4 : dist (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) !₂[(#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1), √(#2 ^ 2 - ((#1 ^ 2 + #2 ^ 2 - #3 ^ 2) / (2 * #1)) ^ 2)] = #3 := by
    norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sq_sqrt h0, div_pow, mul_pow, Real.sq_sqrt, Real.sqrt_eq_iff_mul_self_eq_of_pos]
  exact (h _ _ _ _ h1 h2 h3 h4).symm.trans (t _ _ _ _ h1 h2 h3 h4)
```

<!-- euclidea-coordinates.md:695 -->
```lane
stage: 11.23
lane: rhombus_side
tool: lean
kind: value
type: expr
hole-type: ℝ
bind: #1=s1 #2=s2
signature: theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B -ᵥ A = C -ᵥ D) (h2 : dist A B = dist B C) (h3 : dist A C = #1) (h4 : dist B D = #2) : dist A B = ?1 := by
proof: (value) => rw [vsub_eq_sub, vsub_eq_sub] at h1
proof: (value) => have h5 := parallelogram_law_with_norm ℝ (C - B) (B - A)
proof: (value) => rw [sub_add_sub_cancel, show C - B - (B - A) = -(B - D) by rw [h1]; abel, norm_neg, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, ← dist_eq_norm, dist_comm C B, dist_comm B A, dist_comm C A, ← h2, h3, h4] at h5
proof: (value) => nlinarith [dist_nonneg (x := A) (y := B), Real.sq_sqrt (show (0 : ℝ) ≤ {= ((#1 ** 2 + #2 ** 2) / 4) / max(k * k for k in range(1, isqrt(((#1 ** 2 + #2 ** 2) / 4)) + 1) if ((#1 ** 2 + #2 ** 2) / 4) % (k * k) == 0)} by norm_num), Real.sqrt_nonneg {= ((#1 ** 2 + #2 ** 2) / 4) / max(k * k for k in range(1, isqrt(((#1 ** 2 + #2 ** 2) / 4)) + 1) if ((#1 ** 2 + #2 ** 2) / 4) % (k * k) == 0)}]
---
  intro v1 h
  have h1 : (!₂[0, -#2 / 2] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[-#1 / 2, 0] = (!₂[#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) -ᵥ !₂[0, #2 / 2] := by
    ext i; fin_cases i <;> norm_num
  have h2 : dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[0, -#2 / 2] = dist (!₂[0, -#2 / 2] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h3 : dist (!₂[-#1 / 2, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#1 / 2, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h4 : dist (!₂[0, -#2 / 2] : EuclideanSpace ℝ (Fin 2)) !₂[0, #2 / 2] = #2 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  exact (h _ _ _ _ h1 h2 h3 h4).symm.trans (t _ _ _ _ h1 h2 h3 h4)
```

<!-- euclidea-coordinates.md:762 -->
```lane
stage: 11.24
lane: shortest_path_via_axis
tool: lean
kind: value
type: int
hole-type: ℝ
bind: #1=s1 #2=s2 #3=s3 #4=s4
signature: theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = dist (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] + dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)]} ?1 := by
proof: (value) => refine ⟨⟨{= #1 + (#3 - #1) * #2 / (#2 + #4)}, ?_⟩, ?_⟩
proof: (value) => · have h1 : √{(= ((#3 - #1) * #2 / (#2 + #4)) ** 2 + #2 ** 2)} = {= ?1 * #2 / (#2 + #4)} := by rw [Real.sqrt_eq_iff_mul_self_eq_of_pos] <;> norm_num
proof: (value) =>   have h2 : √{(= ((#3 - #1) * #4 / (#2 + #4)) ** 2 + #4 ** 2)} = {= ?1 * #4 / (#2 + #4)} := by rw [Real.sqrt_eq_iff_mul_self_eq_of_pos] <;> norm_num
proof: (value) =>   norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, h1, h2]
proof: (value) => · rintro v ⟨x, rfl⟩
proof: (value) =>   have h1 : dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] = dist (!₂[x, 0] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), {(= -#4)}] := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
proof: (value) =>   have h2 : dist (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), {(= -#4)}] = ?1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, Real.sqrt_eq_iff_mul_self_eq_of_pos]
proof: (value) =>   linarith [dist_triangle (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[x, 0] !₂[#(3), {(= -#4)}]]
---
  intro v1 h
  exact h.unique t
```

<!-- euclidea-triangles.md:83 -->
```lane
stage: 9.17
lane: sixty_degree_opposite_side
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search('^In ', q) => #1=s2 #2=s3
bind: #1=s1 #2=s2
signature: theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 60 * π / 180) (h2 : dist A B = #1) (h3 : dist A C = #2) : dist B C = ?1 := by
proof: (value) => have h4 := EuclideanGeometry.law_cos B A C
proof: (value) => rw [h1, show 60 * π / 180 = π / 3 by ring, Real.cos_pi_div_three, dist_comm B A, dist_comm C A, h2, h3] at h4
proof: (value) => nlinarith [dist_nonneg (x := B) (y := C)]
---
  intro v1 h
  have h1 : ∠ (!₂[#1, 0] : EuclideanSpace ℝ (Fin 2)) 0 !₂[#2 * Real.cos (60 * π / 180), #2 * Real.sin (60 * π / 180)] = 60 * π / 180 := by
    rw [EuclideanGeometry.angle, InnerProductGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, EuclideanSpace.norm_eq, EuclideanSpace.norm_eq]
    have h2 : (#2 * Real.cos (60 * π / 180)) ^ 2 + (#2 * Real.sin (60 * π / 180)) ^ 2 = #2 ^ 2 := by nlinarith [Real.cos_sq_add_sin_sq (60 * π / 180)]
    simp [Fin.sum_univ_two, PiLp.inner_apply, h2]
    rw [show #2 * Real.cos (60 * π / 180) * #1 / (#1 * #2) = Real.cos (60 * π / 180) by field_simp]
    exact Real.arccos_cos (by positivity) (by nlinarith [Real.pi_pos])
  have h3 : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[#1, 0] = #1 := by norm_num [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]
  have h4 : dist (0 : EuclideanSpace ℝ (Fin 2)) !₂[#2 * Real.cos (60 * π / 180), #2 * Real.sin (60 * π / 180)] = #2 := by
    have h2 : (#2 * Real.cos (60 * π / 180)) ^ 2 + (#2 * Real.sin (60 * π / 180)) ^ 2 = #2 ^ 2 := by nlinarith [Real.cos_sq_add_sin_sq (60 * π / 180)]
    simp [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs, h2]
  exact (h _ _ _ h1 h3 h4).symm.trans (t _ _ _ h1 h3 h4)
```

<!-- inequality-strategy.md:893 -->
```lane
stage: 13.1
lane: positive_reciprocal_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: n[0] == 0 => #1=s2
bind: #1=s1
signature: theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = x + #1 / x} ?1 := by
proof: (value) => refine ⟨⟨{= ?1 / 2}, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, h1, rfl⟩
proof: (value) => field_simp
proof: (value) => nlinarith [sq_nonneg (x - {= ?1 / 2})]
exclude: search('find where', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:1013 -->
```lane
stage: 13.1
lane: ratio_pair_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: n[0] == 0 => #1=s2
bind: #1=s1
signature: theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ v = x / y + y / x + #1} ?1 := by
proof: (value) => refine ⟨⟨1, 1, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, y, h1, h2, rfl⟩
proof: (value) => field_simp
proof: (value) => nlinarith [sq_nonneg (x - y)]
exclude: search('where is', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:1112 -->
```lane
stage: 13.1
lane: weighted_am_gm_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: n[0] == 0 => #1=s3
bind: #1=s2
signature: theorem t : IsLeast {v : ℝ | ∃ x : ℝ, 0 < x ∧ v = 2 * x + #1 / x ^ 2} ?1 := by
proof: (value) => refine ⟨⟨{= ?1 / 3}, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, h1, rfl⟩
proof: (value) => field_simp
proof: (value) => nlinarith [sq_nonneg (x - {= ?1 / 3})]
exclude: search('Determine where', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:1192 -->
```lane
stage: 13.2
lane: weighted_two_variable_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search('form to', q) => #1=s5 #2=s2 #3=s4 surface=2
bind: search('Find the', q) => #1=s5 #2=s2 #3=s4 surface=2
bind: #1=s1 #2=s3 #3=s5 surface=1
signature: theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, 0 < x ∧ 0 < y ∧ x + y = #1 ∧ v = x ^ 2 / #2 + y ^ 2 / #3} ?1 := by
signature: theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, x + y = #1 ∧ v = x ^ 2 / #2 + y ^ 2 / #3} ?1 := by
proof: (value)#1 => refine ⟨⟨{= #1 * #2 / (#2 + #3)}, {= #1 * #3 / (#2 + #3)}, by norm_num⟩, ?_⟩
proof: (value)#1 => rintro v ⟨x, y, h1, h2, h3, rfl⟩
proof: (value)#1 => nlinarith [sq_nonneg (#3 * x - #2 * y)]
proof: (value)#2 => refine ⟨⟨{= #1 * #2 / (#2 + #3)}, {= #1 * #3 / (#2 + #3)}, by norm_num⟩, ?_⟩
proof: (value)#2 => rintro v ⟨x, y, h1, rfl⟩
proof: (value)#2 => nlinarith [sq_nonneg (#3 * x - #2 * y)]
exclude: search('proportional equality', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:1331 -->
```lane
stage: 13.2
lane: three_variable_engel_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search('Find the', q) => #1=s7 #2=s2 #3=s4 #4=s6 surface=1
bind: search('form to', q) => #1=s8 #2=s3 #3=s5 #4=s7 surface=2
bind: #1=s1 #2=s3 #3=s5 #4=s7 surface=1
signature: theorem t : IsLeast {v : ℝ | ∃ x y z : ℝ, 0 < x ∧ 0 < y ∧ 0 < z ∧ x + y + z = #1 ∧ v = x ^ 2 / #2 + y ^ 2 / #3 + z ^ 2 / #4} ?1 := by
signature: theorem t : IsLeast {v : ℝ | ∃ x y z : ℝ, x + y + z = #1 ∧ v = x ^ 2 / #2 + y ^ 2 / #3 + z ^ 2 / #4} ?1 := by
proof: (value)#1 => refine ⟨⟨{= #1 * #2 / (#2 + #3 + #4)}, {= #1 * #3 / (#2 + #3 + #4)}, {= #1 * #4 / (#2 + #3 + #4)}, by norm_num⟩, ?_⟩
proof: (value)#1 => rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩
proof: (value)#1 => nlinarith [sq_nonneg (x - {= #1 * #2 / (#2 + #3 + #4)}), sq_nonneg (y - {= #1 * #3 / (#2 + #3 + #4)}), sq_nonneg (z - {= #1 * #4 / (#2 + #3 + #4)})]
proof: (value)#2 => refine ⟨⟨{= #1 * #2 / (#2 + #3 + #4)}, {= #1 * #3 / (#2 + #3 + #4)}, {= #1 * #4 / (#2 + #3 + #4)}, by norm_num⟩, ?_⟩
proof: (value)#2 => rintro v ⟨x, y, z, h1, rfl⟩
proof: (value)#2 => nlinarith [sq_nonneg (x - {= #1 * #2 / (#2 + #3 + #4)}), sq_nonneg (y - {= #1 * #3 / (#2 + #3 + #4)}), sq_nonneg (z - {= #1 * #4 / (#2 + #3 + #4)})]
wording: 3
exclude: search('proportional equality', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:1453 -->
```lane
stage: 13.3
lane: max_pairing
tool: lean
kind: value
type: int
hole-type: ℤ
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6
signature: theorem t : IsGreatest {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![#1, #2, #3] i * ![#4, #5, #6] (σ i)} ?(1) := by
proof: (value) => refine ⟨⟨1, by decide +kernel⟩, ?_⟩
proof: (value) => rintro v ⟨σ, rfl⟩
proof: (value) => revert σ
proof: (value) => decide +kernel
exclude: search('not brute force', q)
exclude: search('Choose the pairing', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:1594 -->
```lane
stage: 13.3
lane: min_pairing
tool: lean
kind: value
type: int
hole-type: ℤ
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6
signature: theorem t : IsLeast {v : ℤ | ∃ σ : Equiv.Perm (Fin 3), v = ∑ i, ![#1, #2, #3] i * ![#4, #5, #6] (σ i)} ?(1) := by
proof: (value) => refine ⟨⟨Equiv.swap 0 2, by decide +kernel⟩, ?_⟩
proof: (value) => rintro v ⟨σ, rfl⟩
proof: (value) => revert σ
proof: (value) => decide +kernel
exclude: search('not brute force', q)
exclude: search('Choose the pairing', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:1716 -->
```lane
stage: 13.4
lane: linear_endpoint_bound
tool: lean
kind: value
type: int
hole-type: ℝ
bind: search('^For', q) and search(r'\[', q) and len(n) == 4 => #1=s1 #2=s2 #3=s3 #4=s4 @1=o1 surface=1
bind: search('^For', q) and search(r'\[', q) => #1=s1 #2=s2 #3=s3 surface=2
bind: search('^For', q) and len(n) == 4 and search('<=.*<=', q) => #1=s1 #2=s2 #3=s3 #4=s4 @1=o5 surface=1
bind: search('^For', q) and len(n) == 4 and search('<=', q) => #1=s1 #2=s2 #3=s3 #4=s4 @1=o4 surface=1
bind: search('^For', q) and len(n) == 4 => #1=s1 #2=s2 #3=s3 #4=s4 @1=o3 surface=1
bind: search('^For', q) => #1=s1 #2=s2 #3=s3 surface=2
bind: len(n) == 4 => #1=s3 #2=s4 #3=s1 #4=s2 @1=o1 surface=1
bind: #1=s2 #2=s3 #3=s1 surface=2
signature: theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, #1 ≤ x ∧ x ≤ #2 ∧ v = #3 * x @1 #4} ?(1) := by
signature: theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, #1 ≤ x ∧ x ≤ #2 ∧ v = #3 * x} ?(1) := by
proof: (value) => refine ⟨⟨{= #2 if #3 > 0 else #1}, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, h1, h2, rfl⟩
proof: (value) => linarith
exclude: search('endpoint value controlling', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:1877 -->
```lane
stage: 13.4
lane: negative_reciprocal_endpoint
tool: lean
kind: value
type: rational
hole-type: ℝ
bind: n[0] == 0 => #1=s3 #2=s4
bind: n[0] == 1 => #1=s2 #2=s3
bind: #1=s1 #2=s2
signature: theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, #1 ≤ x ∧ x ≤ #2 ∧ v = 1 / x} ?(1) := by
proof: (value) => refine ⟨⟨#1, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, h1, h2, rfl⟩
proof: (value) => rw [div_le_iff_of_neg (by linarith)]
proof: (value) => linarith
wording: 0
exclude: search('endpoint controlling', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:2001 -->
```lane
stage: 13.5
lane: fixed_sum_square_minimum
tool: lean
kind: value
type: rational
hole-type: ℝ
bind: search(r'y\+z', q) and search(r'\^2[^=]*=', q) => #1=s4 surface=2
bind: search(r'y\+z', q) => #1=s1 surface=2
bind: search(r'\^2[^=]*=', q) => #1=s3 surface=1
bind: #1=s1 surface=1
signature: theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, x + y = #1 ∧ v = x ^ 2 + y ^ 2} ?(1) := by
signature: theorem t : IsLeast {v : ℝ | ∃ x y z : ℝ, x + y + z = #1 ∧ v = x ^ 2 + y ^ 2 + z ^ 2} ?(1) := by
proof: (value)#1 => refine ⟨⟨#1 / 2, #1 / 2, by norm_num⟩, ?_⟩
proof: (value)#1 => rintro v ⟨x, y, h1, rfl⟩
proof: (value)#1 => nlinarith [sq_nonneg (x - y)]
proof: (value)#2 => refine ⟨⟨#1 / 3, #1 / 3, #1 / 3, by norm_num⟩, ?_⟩
proof: (value)#2 => rintro v ⟨x, y, z, h1, rfl⟩
proof: (value)#2 => nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]
exclude: search('where is', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:2123 -->
```lane
stage: 13.6
lane: fixed_sum_product_maximum
tool: lean
kind: value
type: rational
hole-type: ℝ
bind: #1=s1
signature: theorem t : IsGreatest {v : ℝ | ∃ x y : ℝ, x + y = #1 ∧ v = x * y} ?(1) := by
proof: (value) => refine ⟨⟨#1 / 2, #1 / 2, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, y, h1, rfl⟩
proof: (value) => nlinarith [sq_nonneg (x - y)]
exclude: search('where is', q)
exclude: search('from above', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:2257 -->
```lane
stage: 13.6
lane: uvw_pairwise_sum_maximum
tool: lean
kind: value
type: rational
hole-type: ℝ
bind: #1=s1
signature: theorem t : IsGreatest {v : ℝ | ∃ x y z : ℝ, 0 ≤ x ∧ 0 ≤ y ∧ 0 ≤ z ∧ x + y + z = #1 ∧ v = x * y + y * z + z * x} ?(1) := by
proof: (value) => refine ⟨⟨#1 / 3, #1 / 3, #1 / 3, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, y, z, h1, h2, h3, h4, rfl⟩
proof: (value) => nlinarith [sq_nonneg (x - y), sq_nonneg (y - z), sq_nonneg (z - x)]
exclude: search('symmetric reduction to bound', q)
exclude: search('pairwise-product bound', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:2353 -->
```lane
stage: 13.7
lane: absolute_value_interval_maximum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: len(n) == 2 => #1=s1 #2=s2 surface=2
bind: search('^For', q) and search('<=.*<=', q) => #1=s1 #2=s2 #3=s3 #4=c3 @1=o5 surface=1
bind: search('^For', q) and search('<=', q) => #1=s1 #2=s2 #3=s3 #4=c3 @1=o4 surface=1
bind: search('^For', q) => #1=s1 #2=s2 #3=s3 #4=c3 @1=o3 surface=1
bind: #1=s2 #2=s3 #3=s1 #4=c1 @1=o1 surface=1
signature: theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, #1 ≤ x ∧ x ≤ #2 ∧ v = |x @1 #3|} ?1 := by
signature: theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, #1 ≤ x ∧ x ≤ #2 ∧ v = |x|} ?1 := by
proof: (value)#1 => refine ⟨⟨{= #1 if abs(#1 + #4) >= abs(#2 + #4) else #2}, by norm_num⟩, ?_⟩
proof: (value)#1 => rintro v ⟨x, h1, h2, rfl⟩
proof: (value)#1 => exact abs_le.2 ⟨by linarith, by linarith⟩
proof: (value)#2 => refine ⟨⟨{= #1 if abs(#1) >= abs(#2) else #2}, by norm_num⟩, ?_⟩
proof: (value)#2 => rintro v ⟨x, h1, h2, rfl⟩
proof: (value)#2 => exact abs_le.2 ⟨by linarith, by linarith⟩
exclude: search('select the endpoint', q)
exclude: search('interval splitting to bound', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:2497 -->
```lane
stage: 13.8
lane: completed_square_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: len(n) == 2 => #1=s2 #3=c2 @1=o2 surface=2
bind: #1=s2 #2=s3 #3=c2 @1=o2 @2=o3 surface=1
signature: theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = x ^ 2 @1 #1 * x @2 #2} ?(1) := by
signature: theorem t : IsLeast {v : ℝ | ∃ x : ℝ, v = x ^ 2 @1 #1 * x} ?(1) := by
proof: (value) => refine ⟨⟨{= -#3 / 2}, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, rfl⟩
proof: (value) => nlinarith [sq_nonneg (2 * x @1 #1)]
exclude: search('where it occurs', q)
exclude: search('equality point', q)
exclude: search('where equality holds', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:2614 -->
```lane
stage: 13.8
lane: completed_square_maximum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: len(n) == 2 => #1=s2 #3=c2 @1=o2 surface=2
bind: #1=s2 #2=s3 #3=c2 @1=o2 @2=o3 surface=1
signature: theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, v = -x ^ 2 @1 #1 * x @2 #2} ?(1) := by
signature: theorem t : IsGreatest {v : ℝ | ∃ x : ℝ, v = -x ^ 2 @1 #1 * x} ?1 := by
proof: (value) => refine ⟨⟨{= #3 / 2}, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, rfl⟩
proof: (value) => nlinarith [sq_nonneg ({= #3} - 2 * x)]
exclude: search('where it occurs', q)
exclude: search('equality point', q)
exclude: search('where equality holds', q)
---
  intro v1 h
  exact h.unique t
```

<!-- inequality-strategy.md:2731 -->
```lane
stage: 13.8
lane: sos_two_variable_minimum
tool: lean
kind: value
type: int
hole-type: ℝ
bind: len(n) == 4 => #1=s2 #2=s4 #4=c2 #5=c4 @1=o2 @2=o5 surface=2
bind: #1=s2 #2=s4 #3=s5 #4=c2 #5=c4 @1=o2 @2=o5 @3=o6 surface=1
signature: theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = x ^ 2 @1 #1 * x + y ^ 2 @2 #2 * y @3 #3} ?(1) := by
signature: theorem t : IsLeast {v : ℝ | ∃ x y : ℝ, v = x ^ 2 @1 #1 * x + y ^ 2 @2 #2 * y} ?1 := by
proof: (value) => refine ⟨⟨{= -#4 / 2}, {= -#5 / 2}, by norm_num⟩, ?_⟩
proof: (value) => rintro v ⟨x, y, rfl⟩
proof: (value) => nlinarith [sq_nonneg (2 * x @1 #1), sq_nonneg (2 * y @2 #2)]
exclude: search('where it occurs', q)
exclude: search('equality point', q)
exclude: search('where equality holds', q)
exclude: search('sum of squares and give', q)
---
  intro v1 h
  exact h.unique t
```
