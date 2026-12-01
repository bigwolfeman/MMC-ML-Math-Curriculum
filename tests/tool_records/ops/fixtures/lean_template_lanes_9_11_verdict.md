# Lean verdict template lanes of bands 9-11 before the verdict routing (fixture)

The lane blocks below are the verdict template lanes (`verdict:` tables, `signature:`/`proof:`) that W-GEO replaced
with verdict op lanes when the verdict routing landed (2026-10-01), copied from `git show 4a5ff38:<file>`.
`lean_templates.family()` puts them in place of the op lanes for the builder and check tests. Do not edit: a change
here is a change to the reference, not to the corpus.

<!-- foundations-strategy.md:983 -->
```lane
stage: 9.1
lane: validate_triangle_sum
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3
verdict: valid triangle angles => theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = #1 * π / 180 ∧ ∠ A B C = #2 * π / 180 ∧ ∠ A C B = #3 * π / 180 := by
verdict: reject triangle claim => theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = #1 * π / 180 ∧ ∠ A B C = #2 * π / 180 ∧ ∠ A C B = #3 * π / 180 := by
proof: reject triangle claim => rintro ⟨A, B, C, h1, h2, h3, h4⟩
proof: reject triangle claim => linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
proof: valid triangle angles => have h1 : ∀ a s : ℝ, 0 < s → InnerProductGeometry.angle !₂[1, 0] (s • !₂[Real.cos a, Real.sin a]) = Real.arccos (Real.cos a) := by
proof: valid triangle angles =>   intro a s h2
proof: valid triangle angles =>   rw [InnerProductGeometry.angle_smul_right_of_pos _ _ h2, InnerProductGeometry.angle]
proof: valid triangle angles =>   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
proof: valid triangle angles => have h2 : ∀ x y : ℝ, 0 < x → 0 < y → x + y < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = x ∧ ∠ A B C = y := by
proof: valid triangle angles =>   intro x y h3 h4 h5
proof: valid triangle angles =>   have h6 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
proof: valid triangle angles =>   have h7 : (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] - !₂[1, 0] = (Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
proof: valid triangle angles =>     ext i; fin_cases i <;> simp <;> field_simp; rw [Real.sin_add]; ring
proof: valid triangle angles =>   refine ⟨0, !₂[1, 0], (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], Ne.symm (by simp), ?_, ?_⟩
proof: valid triangle angles =>   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)) h6), Real.arccos_cos h3.le (by linarith)]
proof: valid triangle angles =>   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, h7, zero_sub, InnerProductGeometry.angle_neg_left, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)) h6), Real.arccos_cos (by linarith) (by linarith), sub_sub_cancel]
proof: valid triangle angles => obtain ⟨A, B, C, h3, h4, h5⟩ := h2 (#1 * π / 180) (#2 * π / 180) (by positivity) (by positivity) (by linarith [Real.pi_pos])
proof: valid triangle angles => exact ⟨A, B, C, h3, h4, h5, by linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h3.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
```

<!-- foundations-strategy.md:1063 -->
```lane
stage: 9.1
lane: reject_triangle_sum
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3
verdict: valid triangle angles => theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = #1 * π / 180 ∧ ∠ A B C = #2 * π / 180 ∧ ∠ A C B = #3 * π / 180 := by
verdict: reject triangle claim => theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = #1 * π / 180 ∧ ∠ A B C = #2 * π / 180 ∧ ∠ A C B = #3 * π / 180 := by
proof: reject triangle claim => rintro ⟨A, B, C, h1, h2, h3, h4⟩
proof: reject triangle claim => linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
proof: valid triangle angles => have h1 : ∀ a s : ℝ, 0 < s → InnerProductGeometry.angle !₂[1, 0] (s • !₂[Real.cos a, Real.sin a]) = Real.arccos (Real.cos a) := by
proof: valid triangle angles =>   intro a s h2
proof: valid triangle angles =>   rw [InnerProductGeometry.angle_smul_right_of_pos _ _ h2, InnerProductGeometry.angle]
proof: valid triangle angles =>   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
proof: valid triangle angles => have h2 : ∀ x y : ℝ, 0 < x → 0 < y → x + y < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = x ∧ ∠ A B C = y := by
proof: valid triangle angles =>   intro x y h3 h4 h5
proof: valid triangle angles =>   have h6 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
proof: valid triangle angles =>   have h7 : (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] - !₂[1, 0] = (Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
proof: valid triangle angles =>     ext i; fin_cases i <;> simp <;> field_simp; rw [Real.sin_add]; ring
proof: valid triangle angles =>   refine ⟨0, !₂[1, 0], (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], Ne.symm (by simp), ?_, ?_⟩
proof: valid triangle angles =>   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)) h6), Real.arccos_cos h3.le (by linarith)]
proof: valid triangle angles =>   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, h7, zero_sub, InnerProductGeometry.angle_neg_left, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)) h6), Real.arccos_cos (by linarith) (by linarith), sub_sub_cancel]
proof: valid triangle angles => obtain ⟨A, B, C, h3, h4, h5⟩ := h2 (#1 * π / 180) (#2 * π / 180) (by positivity) (by positivity) (by linarith [Real.pi_pos])
proof: valid triangle angles => exact ⟨A, B, C, h3, h4, h5, by linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h3.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
```

<!-- foundations-strategy.md:1671 -->
```lane
stage: 9.2
lane: converse_parallel_check
tool: lean
kind: verdict
bind: #1=s1 #2=s2
verdict: parallel => theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ D C F = #2 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
verdict: not parallel => theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ D C F = #2 * π / 180) : ¬ line[ℝ, A, B].Parallel line[ℝ, C, D] := by
proof: not parallel => intro h5
proof: not parallel => rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h5
proof: not parallel => obtain ⟨r, h6⟩ := Submodule.mem_span_singleton.1 (h5 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))
proof: not parallel => have h7 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h6, neg_vsub_eq_vsub_rev]
proof: not parallel => rcases lt_trichotomy (-r) 0 with h8 | h8 | h8
proof: not parallel => · have h9 := AffineSubspace.sOppSide_smul_vsub_vadd_left h2.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h8
proof: not parallel =>   rw [← h7, vsub_vadd] at h9
proof: not parallel =>   exact h2.not_sOppSide h9.symm
proof: not parallel => · rw [h8, zero_smul, vsub_eq_zero_iff_eq] at h7
proof: not parallel =>   exact h2.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B C)
proof: not parallel => · have h9 : ∠ D C B = π - ∠ A B C := by
proof: not parallel =>     unfold EuclideanGeometry.angle
proof: not parallel =>     rw [h7, InnerProductGeometry.angle_smul_left_of_pos _ _ h8, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
proof: not parallel =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h1.angle₁₂₃_eq_pi, Real.pi_pos]
proof: parallel => have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
proof: parallel => have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
proof: parallel => have h7 : A ≠ B := fun h8 => h2.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
proof: parallel => have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
proof: parallel => have h9 : ∡ D C B = ∡ D C F + π := h1.oangle_eq_add_pi_right h8
proof: parallel => have h10 : ∡ A B C = ∡ D C F := by
proof: parallel =>   refine EuclideanGeometry.oangle_eq_of_angle_eq_of_sign_eq (by rw [h3, h4]) ?_
proof: parallel =>   have h11 := h2.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
proof: parallel =>   rw [EuclideanGeometry.oangle_rotate_sign C A B, ← EuclideanGeometry.oangle_swap₁₃_sign B A C, ← h11, ← EuclideanGeometry.oangle_rotate_sign B D C, h9, Real.Angle.sign_add_pi, neg_neg]
proof: parallel => unfold EuclideanGeometry.oangle at h9 h10
proof: parallel => rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h1.left_ne.symm), add_left_inj, ← h10] at h9
proof: parallel => have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h1.left_ne.symm) (vsub_ne_zero.2 h8)
proof: parallel => rw [Orientation.oangle_rev _ (D -ᵥ C) (C -ᵥ B), h9, add_neg_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
proof: parallel => obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
proof: parallel => rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
witness: have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
witness:   intro x y r s h2 h3
witness:   rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
witness:   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
witness:   ring_nf
witness: have h2 : ∀ a b : ℝ, 0 < a → a < π → 0 < b → b < π → ∃ A B C D F : EuclideanSpace ℝ (Fin 2), Sbtw ℝ B C F ∧ line[ℝ, B, C].SSameSide A D ∧ ∠ A B C = a ∧ ∠ D C F = b ∧ ∠ B C D = π - b := by
witness:   intro a b h3 h4 h5 h6
witness:   have h7 := Real.sin_pos_of_pos_of_lt_pi h3 h4
witness:   have h8 := Real.sin_pos_of_pos_of_lt_pi h5 h6
witness:   set B : EuclideanSpace ℝ (Fin 2) := 0
witness:   set C : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos 0, Real.sin 0]
witness:   set A : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos a, Real.sin a]
witness:   set D : EuclideanSpace ℝ (Fin 2) := C + (1 : ℝ) • !₂[Real.cos b, Real.sin b]
witness:   set F : EuclideanSpace ℝ (Fin 2) := (2 : ℝ) • !₂[Real.cos 0, Real.sin 0]
witness:   have h9 : C = AffineMap.lineMap B F (1 / 2 : ℝ) := by
witness:     ext i; fin_cases i <;> simp [C, B, F, AffineMap.lineMap_apply]
witness:   have h10 : ∀ r : ℝ, AffineMap.lineMap B C r ∈ line[ℝ, B, C] := fun r => AffineMap.lineMap_mem_affineSpan_pair r B C
witness:   have h11 : A ∉ line[ℝ, B, C] := by
witness:     intro h12
witness:     have h13 := AffineSubspace.vsub_mem_direction h12 (left_mem_affineSpan_pair ℝ B C)
witness:     rw [direction_affineSpan, mem_vectorSpan_pair_rev] at h13
witness:     obtain ⟨r, h14⟩ := h13
witness:     have h15 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h14
witness:     simp [A, B, C] at h15
witness:     linarith
witness:   have h12 : D = (Real.sin b / Real.sin a) • (A -ᵥ AffineMap.lineMap B C (Real.cos a)) +ᵥ AffineMap.lineMap B C (1 + Real.cos b) := by
witness:     ext i; fin_cases i
witness:     · simp [A, B, C, D, AffineMap.lineMap_apply]
witness:     · simp [A, B, C, D, AffineMap.lineMap_apply]; field_simp
witness:   refine ⟨A, B, C, D, F, ?_, ?_, ?_, ?_, ?_⟩
witness:   · rw [h9]
witness:     refine sbtw_lineMap_iff.2 ⟨fun h13 => ?_, by norm_num⟩
witness:     have h14 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h13
witness:     simp [B, F] at h14
witness:   · rw [h12]
witness:     exact (AffineSubspace.sSameSide_smul_vsub_vadd_left h11 (h10 _) (h10 _) (by positivity)).symm
witness:   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h3.le h4.le]
witness:   · have h13 : F -ᵥ C = (1 : ℝ) • !₂[Real.cos 0, Real.sin 0] := by
witness:       ext i; fin_cases i <;> simp [F, C]; norm_num
witness:     rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h5.le h6.le]
witness:   · have h13 : B -ᵥ C = (1 : ℝ) • !₂[Real.cos π, Real.sin π] := by
witness:       ext i; fin_cases i <;> simp [B, C]
witness:     rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, Real.arccos_cos (by linarith) (by linarith)]
witness: obtain ⟨A, B, C, D, F, h3, h4, h5, h6, -⟩ := h2 (#1 * π / 180) (#2 * π / 180) (by positivity) (by linarith [Real.pi_pos]) (by positivity) (by linarith [Real.pi_pos])
witness: exact ⟨A, B, C, D, F, h3, h4, h5, h6⟩
```

<!-- foundations-strategy.md:1822 -->
```lane
stage: 9.2
lane: reject_parallel_claim
tool: lean
kind: verdict
bind: #1=s1 #2=s2
verdict: parallel => theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ D C F = #2 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
verdict: not parallel => theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ D C F = #2 * π / 180) : ¬ line[ℝ, A, B].Parallel line[ℝ, C, D] := by
proof: not parallel => intro h5
proof: not parallel => rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h5
proof: not parallel => obtain ⟨r, h6⟩ := Submodule.mem_span_singleton.1 (h5 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))
proof: not parallel => have h7 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h6, neg_vsub_eq_vsub_rev]
proof: not parallel => rcases lt_trichotomy (-r) 0 with h8 | h8 | h8
proof: not parallel => · have h9 := AffineSubspace.sOppSide_smul_vsub_vadd_left h2.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h8
proof: not parallel =>   rw [← h7, vsub_vadd] at h9
proof: not parallel =>   exact h2.not_sOppSide h9.symm
proof: not parallel => · rw [h8, zero_smul, vsub_eq_zero_iff_eq] at h7
proof: not parallel =>   exact h2.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B C)
proof: not parallel => · have h9 : ∠ D C B = π - ∠ A B C := by
proof: not parallel =>     unfold EuclideanGeometry.angle
proof: not parallel =>     rw [h7, InnerProductGeometry.angle_smul_left_of_pos _ _ h8, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
proof: not parallel =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h1.angle₁₂₃_eq_pi, Real.pi_pos]
proof: parallel => have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
proof: parallel => have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
proof: parallel => have h7 : A ≠ B := fun h8 => h2.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
proof: parallel => have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
proof: parallel => have h9 : ∡ D C B = ∡ D C F + π := h1.oangle_eq_add_pi_right h8
proof: parallel => have h10 : ∡ A B C = ∡ D C F := by
proof: parallel =>   refine EuclideanGeometry.oangle_eq_of_angle_eq_of_sign_eq (by rw [h3, h4]) ?_
proof: parallel =>   have h11 := h2.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
proof: parallel =>   rw [EuclideanGeometry.oangle_rotate_sign C A B, ← EuclideanGeometry.oangle_swap₁₃_sign B A C, ← h11, ← EuclideanGeometry.oangle_rotate_sign B D C, h9, Real.Angle.sign_add_pi, neg_neg]
proof: parallel => unfold EuclideanGeometry.oangle at h9 h10
proof: parallel => rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h1.left_ne.symm), add_left_inj, ← h10] at h9
proof: parallel => have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h1.left_ne.symm) (vsub_ne_zero.2 h8)
proof: parallel => rw [Orientation.oangle_rev _ (D -ᵥ C) (C -ᵥ B), h9, add_neg_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
proof: parallel => obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
proof: parallel => rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
witness: have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
witness:   intro x y r s h2 h3
witness:   rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
witness:   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
witness:   ring_nf
witness: have h2 : ∀ a b : ℝ, 0 < a → a < π → 0 < b → b < π → ∃ A B C D F : EuclideanSpace ℝ (Fin 2), Sbtw ℝ B C F ∧ line[ℝ, B, C].SSameSide A D ∧ ∠ A B C = a ∧ ∠ D C F = b ∧ ∠ B C D = π - b := by
witness:   intro a b h3 h4 h5 h6
witness:   have h7 := Real.sin_pos_of_pos_of_lt_pi h3 h4
witness:   have h8 := Real.sin_pos_of_pos_of_lt_pi h5 h6
witness:   set B : EuclideanSpace ℝ (Fin 2) := 0
witness:   set C : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos 0, Real.sin 0]
witness:   set A : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos a, Real.sin a]
witness:   set D : EuclideanSpace ℝ (Fin 2) := C + (1 : ℝ) • !₂[Real.cos b, Real.sin b]
witness:   set F : EuclideanSpace ℝ (Fin 2) := (2 : ℝ) • !₂[Real.cos 0, Real.sin 0]
witness:   have h9 : C = AffineMap.lineMap B F (1 / 2 : ℝ) := by
witness:     ext i; fin_cases i <;> simp [C, B, F, AffineMap.lineMap_apply]
witness:   have h10 : ∀ r : ℝ, AffineMap.lineMap B C r ∈ line[ℝ, B, C] := fun r => AffineMap.lineMap_mem_affineSpan_pair r B C
witness:   have h11 : A ∉ line[ℝ, B, C] := by
witness:     intro h12
witness:     have h13 := AffineSubspace.vsub_mem_direction h12 (left_mem_affineSpan_pair ℝ B C)
witness:     rw [direction_affineSpan, mem_vectorSpan_pair_rev] at h13
witness:     obtain ⟨r, h14⟩ := h13
witness:     have h15 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h14
witness:     simp [A, B, C] at h15
witness:     linarith
witness:   have h12 : D = (Real.sin b / Real.sin a) • (A -ᵥ AffineMap.lineMap B C (Real.cos a)) +ᵥ AffineMap.lineMap B C (1 + Real.cos b) := by
witness:     ext i; fin_cases i
witness:     · simp [A, B, C, D, AffineMap.lineMap_apply]
witness:     · simp [A, B, C, D, AffineMap.lineMap_apply]; field_simp
witness:   refine ⟨A, B, C, D, F, ?_, ?_, ?_, ?_, ?_⟩
witness:   · rw [h9]
witness:     refine sbtw_lineMap_iff.2 ⟨fun h13 => ?_, by norm_num⟩
witness:     have h14 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h13
witness:     simp [B, F] at h14
witness:   · rw [h12]
witness:     exact (AffineSubspace.sSameSide_smul_vsub_vadd_left h11 (h10 _) (h10 _) (by positivity)).symm
witness:   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h3.le h4.le]
witness:   · have h13 : F -ᵥ C = (1 : ℝ) • !₂[Real.cos 0, Real.sin 0] := by
witness:       ext i; fin_cases i <;> simp [F, C]; norm_num
witness:     rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h5.le h6.le]
witness:   · have h13 : B -ᵥ C = (1 : ℝ) • !₂[Real.cos π, Real.sin π] := by
witness:       ext i; fin_cases i <;> simp [B, C]
witness:     rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, Real.arccos_cos (by linarith) (by linarith)]
witness: obtain ⟨A, B, C, D, F, h3, h4, h5, h6, -⟩ := h2 (#1 * π / 180) (#2 * π / 180) (by positivity) (by linarith [Real.pi_pos]) (by positivity) (by linarith [Real.pi_pos])
witness: exact ⟨A, B, C, D, F, h3, h4, h5, h6⟩
```

<!-- foundations-strategy.md:1973 -->
```lane
stage: 9.2
lane: same_side_converse
tool: lean
kind: verdict
bind: #1=s1 #2=s2
verdict: parallel => theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B ≠ C) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ B C D = #2 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
verdict: not parallel => theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B ≠ C) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ B C D = #2 * π / 180) : ¬ line[ℝ, A, B].Parallel line[ℝ, C, D] := by
proof: not parallel => intro h5
proof: not parallel => rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h5
proof: not parallel => obtain ⟨r, h6⟩ := Submodule.mem_span_singleton.1 (h5 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))
proof: not parallel => have h7 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h6, neg_vsub_eq_vsub_rev]
proof: not parallel => rcases lt_trichotomy (-r) 0 with h8 | h8 | h8
proof: not parallel => · have h9 := AffineSubspace.sOppSide_smul_vsub_vadd_left h2.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h8
proof: not parallel =>   rw [← h7, vsub_vadd] at h9
proof: not parallel =>   exact h2.not_sOppSide h9.symm
proof: not parallel => · rw [h8, zero_smul, vsub_eq_zero_iff_eq] at h7
proof: not parallel =>   exact h2.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B C)
proof: not parallel => · have h9 : ∠ B C D = π - ∠ A B C := by
proof: not parallel =>     unfold EuclideanGeometry.angle
proof: not parallel =>     rw [h7, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h8, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
proof: not parallel =>   linarith [Real.pi_pos]
proof: parallel => have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
proof: parallel => have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
proof: parallel => have h7 : A ≠ B := fun h8 => h2.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
proof: parallel => have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
proof: parallel => have h9 := h2.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
proof: parallel => rw [← EuclideanGeometry.oangle_rotate_sign B D C, ← EuclideanGeometry.oangle_rotate_sign B A C, ← EuclideanGeometry.oangle_rotate_sign A C B] at h9
proof: parallel => unfold EuclideanGeometry.oangle at h9
proof: parallel => unfold EuclideanGeometry.angle at h3 h4
proof: parallel => rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h1.symm), Real.Angle.sign_add_pi, Orientation.oangle_rev _ (C -ᵥ B) (D -ᵥ C), Real.Angle.sign_neg, neg_neg] at h9
proof: parallel => rw [← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_left] at h4
proof: parallel => have h10 := positiveOrientation.oangle_eq_of_angle_eq_of_sign_eq (by rw [InnerProductGeometry.angle_comm] at h3; linarith) h9.symm
proof: parallel => have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h1.symm) (vsub_ne_zero.2 h8)
proof: parallel => rw [Orientation.oangle_rev _ (C -ᵥ B) (A -ᵥ B), h10, neg_add_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
proof: parallel => obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
proof: parallel => rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
witness: have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
witness:   intro x y r s h2 h3
witness:   rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
witness:   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
witness:   ring_nf
witness: have h2 : ∀ a b : ℝ, 0 < a → a < π → 0 < b → b < π → ∃ A B C D F : EuclideanSpace ℝ (Fin 2), Sbtw ℝ B C F ∧ line[ℝ, B, C].SSameSide A D ∧ ∠ A B C = a ∧ ∠ D C F = b ∧ ∠ B C D = π - b := by
witness:   intro a b h3 h4 h5 h6
witness:   have h7 := Real.sin_pos_of_pos_of_lt_pi h3 h4
witness:   have h8 := Real.sin_pos_of_pos_of_lt_pi h5 h6
witness:   set B : EuclideanSpace ℝ (Fin 2) := 0
witness:   set C : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos 0, Real.sin 0]
witness:   set A : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos a, Real.sin a]
witness:   set D : EuclideanSpace ℝ (Fin 2) := C + (1 : ℝ) • !₂[Real.cos b, Real.sin b]
witness:   set F : EuclideanSpace ℝ (Fin 2) := (2 : ℝ) • !₂[Real.cos 0, Real.sin 0]
witness:   have h9 : C = AffineMap.lineMap B F (1 / 2 : ℝ) := by
witness:     ext i; fin_cases i <;> simp [C, B, F, AffineMap.lineMap_apply]
witness:   have h10 : ∀ r : ℝ, AffineMap.lineMap B C r ∈ line[ℝ, B, C] := fun r => AffineMap.lineMap_mem_affineSpan_pair r B C
witness:   have h11 : A ∉ line[ℝ, B, C] := by
witness:     intro h12
witness:     have h13 := AffineSubspace.vsub_mem_direction h12 (left_mem_affineSpan_pair ℝ B C)
witness:     rw [direction_affineSpan, mem_vectorSpan_pair_rev] at h13
witness:     obtain ⟨r, h14⟩ := h13
witness:     have h15 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h14
witness:     simp [A, B, C] at h15
witness:     linarith
witness:   have h12 : D = (Real.sin b / Real.sin a) • (A -ᵥ AffineMap.lineMap B C (Real.cos a)) +ᵥ AffineMap.lineMap B C (1 + Real.cos b) := by
witness:     ext i; fin_cases i
witness:     · simp [A, B, C, D, AffineMap.lineMap_apply]
witness:     · simp [A, B, C, D, AffineMap.lineMap_apply]; field_simp
witness:   refine ⟨A, B, C, D, F, ?_, ?_, ?_, ?_, ?_⟩
witness:   · rw [h9]
witness:     refine sbtw_lineMap_iff.2 ⟨fun h13 => ?_, by norm_num⟩
witness:     have h14 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h13
witness:     simp [B, F] at h14
witness:   · rw [h12]
witness:     exact (AffineSubspace.sSameSide_smul_vsub_vadd_left h11 (h10 _) (h10 _) (by positivity)).symm
witness:   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h3.le h4.le]
witness:   · have h13 : F -ᵥ C = (1 : ℝ) • !₂[Real.cos 0, Real.sin 0] := by
witness:       ext i; fin_cases i <;> simp [F, C]; norm_num
witness:     rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h5.le h6.le]
witness:   · have h13 : B -ᵥ C = (1 : ℝ) • !₂[Real.cos π, Real.sin π] := by
witness:       ext i; fin_cases i <;> simp [B, C]
witness:     rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, Real.arccos_cos (by linarith) (by linarith)]
witness: obtain ⟨A, B, C, D, F, h3, h4, h5, -, h6⟩ := h2 (#1 * π / 180) (π - #2 * π / 180) (by positivity) (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
witness: exact ⟨A, B, C, D, h3.left_ne, h4, h5, by rw [h6]; ring⟩
```

<!-- foundations-strategy.md:2124 -->
```lane
stage: 9.2
lane: reject_same_side_sum
tool: lean
kind: verdict
bind: #1=s1 #2=s2
verdict: parallel => theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B ≠ C) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ B C D = #2 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
verdict: not parallel => theorem t (A B C D : EuclideanSpace ℝ (Fin 2)) (h1 : B ≠ C) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ B C D = #2 * π / 180) : ¬ line[ℝ, A, B].Parallel line[ℝ, C, D] := by
proof: not parallel => intro h5
proof: not parallel => rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h5
proof: not parallel => obtain ⟨r, h6⟩ := Submodule.mem_span_singleton.1 (h5 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))
proof: not parallel => have h7 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h6, neg_vsub_eq_vsub_rev]
proof: not parallel => rcases lt_trichotomy (-r) 0 with h8 | h8 | h8
proof: not parallel => · have h9 := AffineSubspace.sOppSide_smul_vsub_vadd_left h2.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h8
proof: not parallel =>   rw [← h7, vsub_vadd] at h9
proof: not parallel =>   exact h2.not_sOppSide h9.symm
proof: not parallel => · rw [h8, zero_smul, vsub_eq_zero_iff_eq] at h7
proof: not parallel =>   exact h2.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B C)
proof: not parallel => · have h9 : ∠ B C D = π - ∠ A B C := by
proof: not parallel =>     unfold EuclideanGeometry.angle
proof: not parallel =>     rw [h7, InnerProductGeometry.angle_comm, InnerProductGeometry.angle_smul_left_of_pos _ _ h8, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
proof: not parallel =>   linarith [Real.pi_pos]
proof: parallel => have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
proof: parallel => have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
proof: parallel => have h7 : A ≠ B := fun h8 => h2.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
proof: parallel => have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
proof: parallel => have h9 := h2.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
proof: parallel => rw [← EuclideanGeometry.oangle_rotate_sign B D C, ← EuclideanGeometry.oangle_rotate_sign B A C, ← EuclideanGeometry.oangle_rotate_sign A C B] at h9
proof: parallel => unfold EuclideanGeometry.oangle at h9
proof: parallel => unfold EuclideanGeometry.angle at h3 h4
proof: parallel => rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h1.symm), Real.Angle.sign_add_pi, Orientation.oangle_rev _ (C -ᵥ B) (D -ᵥ C), Real.Angle.sign_neg, neg_neg] at h9
proof: parallel => rw [← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_left] at h4
proof: parallel => have h10 := positiveOrientation.oangle_eq_of_angle_eq_of_sign_eq (by rw [InnerProductGeometry.angle_comm] at h3; linarith) h9.symm
proof: parallel => have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h1.symm) (vsub_ne_zero.2 h8)
proof: parallel => rw [Orientation.oangle_rev _ (C -ᵥ B) (A -ᵥ B), h10, neg_add_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
proof: parallel => obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
proof: parallel => rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
witness: have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
witness:   intro x y r s h2 h3
witness:   rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
witness:   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
witness:   ring_nf
witness: have h2 : ∀ a b : ℝ, 0 < a → a < π → 0 < b → b < π → ∃ A B C D F : EuclideanSpace ℝ (Fin 2), Sbtw ℝ B C F ∧ line[ℝ, B, C].SSameSide A D ∧ ∠ A B C = a ∧ ∠ D C F = b ∧ ∠ B C D = π - b := by
witness:   intro a b h3 h4 h5 h6
witness:   have h7 := Real.sin_pos_of_pos_of_lt_pi h3 h4
witness:   have h8 := Real.sin_pos_of_pos_of_lt_pi h5 h6
witness:   set B : EuclideanSpace ℝ (Fin 2) := 0
witness:   set C : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos 0, Real.sin 0]
witness:   set A : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos a, Real.sin a]
witness:   set D : EuclideanSpace ℝ (Fin 2) := C + (1 : ℝ) • !₂[Real.cos b, Real.sin b]
witness:   set F : EuclideanSpace ℝ (Fin 2) := (2 : ℝ) • !₂[Real.cos 0, Real.sin 0]
witness:   have h9 : C = AffineMap.lineMap B F (1 / 2 : ℝ) := by
witness:     ext i; fin_cases i <;> simp [C, B, F, AffineMap.lineMap_apply]
witness:   have h10 : ∀ r : ℝ, AffineMap.lineMap B C r ∈ line[ℝ, B, C] := fun r => AffineMap.lineMap_mem_affineSpan_pair r B C
witness:   have h11 : A ∉ line[ℝ, B, C] := by
witness:     intro h12
witness:     have h13 := AffineSubspace.vsub_mem_direction h12 (left_mem_affineSpan_pair ℝ B C)
witness:     rw [direction_affineSpan, mem_vectorSpan_pair_rev] at h13
witness:     obtain ⟨r, h14⟩ := h13
witness:     have h15 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h14
witness:     simp [A, B, C] at h15
witness:     linarith
witness:   have h12 : D = (Real.sin b / Real.sin a) • (A -ᵥ AffineMap.lineMap B C (Real.cos a)) +ᵥ AffineMap.lineMap B C (1 + Real.cos b) := by
witness:     ext i; fin_cases i
witness:     · simp [A, B, C, D, AffineMap.lineMap_apply]
witness:     · simp [A, B, C, D, AffineMap.lineMap_apply]; field_simp
witness:   refine ⟨A, B, C, D, F, ?_, ?_, ?_, ?_, ?_⟩
witness:   · rw [h9]
witness:     refine sbtw_lineMap_iff.2 ⟨fun h13 => ?_, by norm_num⟩
witness:     have h14 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h13
witness:     simp [B, F] at h14
witness:   · rw [h12]
witness:     exact (AffineSubspace.sSameSide_smul_vsub_vadd_left h11 (h10 _) (h10 _) (by positivity)).symm
witness:   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h3.le h4.le]
witness:   · have h13 : F -ᵥ C = (1 : ℝ) • !₂[Real.cos 0, Real.sin 0] := by
witness:       ext i; fin_cases i <;> simp [F, C]; norm_num
witness:     rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h5.le h6.le]
witness:   · have h13 : B -ᵥ C = (1 : ℝ) • !₂[Real.cos π, Real.sin π] := by
witness:       ext i; fin_cases i <;> simp [B, C]
witness:     rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, Real.arccos_cos (by linarith) (by linarith)]
witness: obtain ⟨A, B, C, D, F, h3, h4, h5, -, h6⟩ := h2 (#1 * π / 180) (π - #2 * π / 180) (by positivity) (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos]) (by linarith [Real.pi_pos])
witness: exact ⟨A, B, C, D, h3.left_ne, h4, h5, by rw [h6]; ring⟩
```

<!-- foundations-strategy.md:2609 -->
```lane
stage: 9.3
lane: validate_isosceles_angles
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3
verdict: consistent isosceles angles => theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = #1 * π / 180 ∧ ∠ A B C = #2 * π / 180 ∧ ∠ A C B = #3 * π / 180 := by
verdict: reject isosceles claim => theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = #1 * π / 180 ∧ ∠ A B C = #2 * π / 180 ∧ ∠ A C B = #3 * π / 180 := by
proof: consistent isosceles angles => have h1 : ∀ x : ℝ, 0 < x → x < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = x := by
proof: consistent isosceles angles =>   intro x h2 h3
proof: consistent isosceles angles =>   refine ⟨0, !₂[1, 0], !₂[Real.cos x, Real.sin x], Ne.symm (by simp), by simp [EuclideanSpace.dist_eq, Fin.sum_univ_two], ?_⟩
proof: consistent isosceles angles =>   rw [EuclideanGeometry.angle, InnerProductGeometry.angle]
proof: consistent isosceles angles =>   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two, Real.arccos_cos h2.le h3.le]
proof: consistent isosceles angles => obtain ⟨A, B, C, h4, h5, h6⟩ := h1 (#1 * π / 180) (by positivity) (by linarith [Real.pi_pos])
proof: consistent isosceles angles => exact ⟨A, B, C, h4, h5, h6, by constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h5, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h4.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
proof: reject isosceles claim => rintro ⟨A, B, C, h1, h2, h3, h4, h5⟩
proof: reject isosceles claim => linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
```

<!-- foundations-strategy.md:2675 -->
```lane
stage: 9.3
lane: reject_isosceles_angles
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3
verdict: consistent isosceles angles => theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = #1 * π / 180 ∧ ∠ A B C = #2 * π / 180 ∧ ∠ A C B = #3 * π / 180 := by
verdict: reject isosceles claim => theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = #1 * π / 180 ∧ ∠ A B C = #2 * π / 180 ∧ ∠ A C B = #3 * π / 180 := by
proof: consistent isosceles angles => have h1 : ∀ x : ℝ, 0 < x → x < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = x := by
proof: consistent isosceles angles =>   intro x h2 h3
proof: consistent isosceles angles =>   refine ⟨0, !₂[1, 0], !₂[Real.cos x, Real.sin x], Ne.symm (by simp), by simp [EuclideanSpace.dist_eq, Fin.sum_univ_two], ?_⟩
proof: consistent isosceles angles =>   rw [EuclideanGeometry.angle, InnerProductGeometry.angle]
proof: consistent isosceles angles =>   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two, Real.arccos_cos h2.le h3.le]
proof: consistent isosceles angles => obtain ⟨A, B, C, h4, h5, h6⟩ := h1 (#1 * π / 180) (by positivity) (by linarith [Real.pi_pos])
proof: consistent isosceles angles => exact ⟨A, B, C, h4, h5, h6, by constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h5, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h4.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
proof: reject isosceles claim => rintro ⟨A, B, C, h1, h2, h3, h4, h5⟩
proof: reject isosceles claim => linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
```

<!-- foundations-strategy.md:3155 -->
```lane
stage: 9.4
lane: validate_altitude
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3
verdict: valid altitude => theorem t : ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = #1 ∧ dist B D = #2 ∧ dist C D = #3 := by
verdict: reject altitude claim => theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = #1 ∧ dist B D = #2 ∧ dist C D = #3 := by
proof: reject altitude claim => rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6⟩
proof: reject altitude claim => have h7 : ∠ B D C = π / 2 := by
proof: reject altitude claim =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
proof: reject altitude claim => nlinarith [(EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h7, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1, EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi, dist_comm D B]
proof: valid altitude => refine ⟨!₂[-#1, 0], !₂[#2, 0], !₂[0, #3], 0, ?_, ⟨⟨#1 / {= #1 + #2}, ⟨by norm_num, by norm_num⟩, ?_⟩, ?_, ?_⟩, ?_, ?_, ?_, ?_⟩
proof: valid altitude => all_goals first
proof: valid altitude =>   | rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]; norm_num [PiLp.inner_apply, Fin.sum_univ_two]
proof: valid altitude =>   | ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]
proof: valid altitude =>   | intro h1; simpa using congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h1
proof: valid altitude =>   | rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]; norm_num [Fin.sum_univ_two]
```

<!-- foundations-strategy.md:3223 -->
```lane
stage: 9.4
lane: reject_altitude_claim
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3
verdict: valid altitude => theorem t : ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = #1 ∧ dist B D = #2 ∧ dist C D = #3 := by
verdict: reject altitude claim => theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = #1 ∧ dist B D = #2 ∧ dist C D = #3 := by
proof: reject altitude claim => rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6⟩
proof: reject altitude claim => have h7 : ∠ B D C = π / 2 := by
proof: reject altitude claim =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
proof: reject altitude claim => nlinarith [(EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h7, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1, EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi, dist_comm D B]
proof: valid altitude => refine ⟨!₂[-#1, 0], !₂[#2, 0], !₂[0, #3], 0, ?_, ⟨⟨#1 / {= #1 + #2}, ⟨by norm_num, by norm_num⟩, ?_⟩, ?_, ?_⟩, ?_, ?_, ?_, ?_⟩
proof: valid altitude => all_goals first
proof: valid altitude =>   | rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]; norm_num [PiLp.inner_apply, Fin.sum_univ_two]
proof: valid altitude =>   | ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]
proof: valid altitude =>   | intro h1; simpa using congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h1
proof: valid altitude =>   | rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]; norm_num [Fin.sum_univ_two]
```

<!-- foundations-strategy.md:3655 -->
```lane
stage: 9.5
lane: reject_correspondence
tool: lean
kind: verdict
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 #4=q4 surface=1
bind: #1=q1 #2=q2 #3=q3 surface=2
verdict: valid correspondence => theorem t : ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #1 / #2 ∧ dist B C = #3 ∧ dist E F = #4 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
verdict: valid correspondence => theorem t : ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #1 ∧ dist B C = #2 ∧ dist E F = #3 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
verdict: reject correspondence => theorem t : ¬ ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #1 / #2 ∧ dist B C = #3 ∧ dist E F = #4 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
verdict: reject correspondence => theorem t : ¬ ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #1 ∧ dist B C = #2 ∧ dist E F = #3 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
proof: reject correspondence => rintro ⟨A, B, C, D, E, F, -, h1, h2, h3, x, h4⟩
proof: reject correspondence => have h5 := h4 0 1
proof: reject correspondence => have h6 := h4 1 2
proof: reject correspondence => simp at h5 h6
proof: reject correspondence => have h7 : dist D E ≠ 0 := fun h8 => by rw [h8, div_zero] at h1; norm_num at h1
proof: reject correspondence => rw [h5, mul_div_assoc, div_self h7, mul_one] at h1
proof: reject correspondence => rw [h1, h2, h3] at h6
proof: reject correspondence => norm_num at h6
proof: valid correspondence#1 => refine ⟨(#1 / #2 : ℝ) • !₂[0, #4], (#1 / #2 : ℝ) • 0, (#1 / #2 : ℝ) • !₂[#4, 0], !₂[0, #4], 0, !₂[#4, 0], ?_, ?_, ?_, ?_, #1 / #2, ?_⟩
proof: valid correspondence#1 => · rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
proof: valid correspondence#1 =>   norm_num
proof: valid correspondence#1 => all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]
proof: valid correspondence#2 => refine ⟨(#1 : ℝ) • !₂[0, #3], (#1 : ℝ) • 0, (#1 : ℝ) • !₂[#3, 0], !₂[0, #3], 0, !₂[#3, 0], ?_, ?_, ?_, ?_, #1, ?_⟩
proof: valid correspondence#2 => · rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
proof: valid correspondence#2 =>   norm_num
proof: valid correspondence#2 => all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]
```

<!-- foundations-strategy.md:3732 -->
```lane
stage: 9.5
lane: validate_similarity_ratios
tool: lean
kind: verdict
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 #4=q4 surface=1
bind: #1=q1 #2=q2 #3=q3 surface=2
verdict: valid correspondence => theorem t : ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #1 / #2 ∧ dist B C = #3 ∧ dist E F = #4 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
verdict: valid correspondence => theorem t : ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #1 ∧ dist B C = #2 ∧ dist E F = #3 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
verdict: reject correspondence => theorem t : ¬ ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #1 / #2 ∧ dist B C = #3 ∧ dist E F = #4 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
verdict: reject correspondence => theorem t : ¬ ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #1 ∧ dist B C = #2 ∧ dist E F = #3 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
proof: reject correspondence => rintro ⟨A, B, C, D, E, F, -, h1, h2, h3, x, h4⟩
proof: reject correspondence => have h5 := h4 0 1
proof: reject correspondence => have h6 := h4 1 2
proof: reject correspondence => simp at h5 h6
proof: reject correspondence => have h7 : dist D E ≠ 0 := fun h8 => by rw [h8, div_zero] at h1; norm_num at h1
proof: reject correspondence => rw [h5, mul_div_assoc, div_self h7, mul_one] at h1
proof: reject correspondence => rw [h1, h2, h3] at h6
proof: reject correspondence => norm_num at h6
proof: valid correspondence#1 => refine ⟨(#1 / #2 : ℝ) • !₂[0, #4], (#1 / #2 : ℝ) • 0, (#1 / #2 : ℝ) • !₂[#4, 0], !₂[0, #4], 0, !₂[#4, 0], ?_, ?_, ?_, ?_, #1 / #2, ?_⟩
proof: valid correspondence#1 => · rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
proof: valid correspondence#1 =>   norm_num
proof: valid correspondence#1 => all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]
proof: valid correspondence#2 => refine ⟨(#1 : ℝ) • !₂[0, #3], (#1 : ℝ) • 0, (#1 : ℝ) • !₂[#3, 0], !₂[0, #3], 0, !₂[#3, 0], ?_, ?_, ?_, ?_, #1, ?_⟩
proof: valid correspondence#2 => · rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
proof: valid correspondence#2 =>   norm_num
proof: valid correspondence#2 => all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]
```

<!-- foundations-strategy.md:4212 -->
```lane
stage: 9.6
lane: validate_common_height
tool: lean
kind: verdict
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 #4=q4 surface=1
bind: #1=q1 #2=q2 #3=q3 surface=2
verdict: consistent equal heights => theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#1 / #2 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #3 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #4 := by
verdict: consistent equal heights => theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#1 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #2 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #3 := by
verdict: reject common-height claim => theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#1 / #2 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #3 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #4 := by
verdict: reject common-height claim => theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#1 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #2 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #3 := by
proof: reject common-height claim => rintro ⟨A, B, C, D, h1, h2, h3⟩
proof: reject common-height claim => rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul, ← neg_vsub_eq_vsub_rev C B, map_neg, LinearMap.neg_apply, abs_neg] at h2
proof: reject common-height claim => generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 h3
proof: reject common-height claim => norm_num at h2
proof: reject common-height claim => linarith
proof: consistent equal heights#1 => have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, {= 2 * #4}]| = |x| * {= 2 * #4} := by
proof: consistent equal heights#1 =>   intro x
proof: consistent equal heights#1 =>   rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
proof: consistent equal heights#1 =>   simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]
proof: consistent equal heights#1 => refine ⟨!₂[#1 / #2, 0], 0, !₂[-1, 0], !₂[0, {= 2 * #4}], by ext i; fin_cases i <;> simp, ?_, ?_⟩
proof: consistent equal heights#1 => · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
proof: consistent equal heights#1 => · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
proof: consistent equal heights#2 => have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, {= 2 * #3}]| = |x| * {= 2 * #3} := by
proof: consistent equal heights#2 =>   intro x
proof: consistent equal heights#2 =>   rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
proof: consistent equal heights#2 =>   simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]
proof: consistent equal heights#2 => refine ⟨!₂[#1, 0], 0, !₂[-1, 0], !₂[0, {= 2 * #3}], by ext i; fin_cases i <;> simp, ?_, ?_⟩
proof: consistent equal heights#2 => · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
proof: consistent equal heights#2 => · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
witness: exact ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation, by simp⟩
```

<!-- foundations-strategy.md:4293 -->
```lane
stage: 9.6
lane: reject_height_mismatch
tool: lean
kind: verdict
bind: search(r'\d/\d', q) => #1=q1 #2=q2 #3=q3 #4=q4 surface=1
bind: #1=q1 #2=q2 #3=q3 surface=2
verdict: consistent equal heights => theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#1 / #2 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #3 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #4 := by
verdict: consistent equal heights => theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#1 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #2 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #3 := by
verdict: reject common-height claim => theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#1 / #2 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #3 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #4 := by
verdict: reject common-height claim => theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#1 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #2 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #3 := by
proof: reject common-height claim => rintro ⟨A, B, C, D, h1, h2, h3⟩
proof: reject common-height claim => rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul, ← neg_vsub_eq_vsub_rev C B, map_neg, LinearMap.neg_apply, abs_neg] at h2
proof: reject common-height claim => generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 h3
proof: reject common-height claim => norm_num at h2
proof: reject common-height claim => linarith
proof: consistent equal heights#1 => have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, {= 2 * #4}]| = |x| * {= 2 * #4} := by
proof: consistent equal heights#1 =>   intro x
proof: consistent equal heights#1 =>   rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
proof: consistent equal heights#1 =>   simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]
proof: consistent equal heights#1 => refine ⟨!₂[#1 / #2, 0], 0, !₂[-1, 0], !₂[0, {= 2 * #4}], by ext i; fin_cases i <;> simp, ?_, ?_⟩
proof: consistent equal heights#1 => · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
proof: consistent equal heights#1 => · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
proof: consistent equal heights#2 => have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, {= 2 * #3}]| = |x| * {= 2 * #3} := by
proof: consistent equal heights#2 =>   intro x
proof: consistent equal heights#2 =>   rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
proof: consistent equal heights#2 =>   simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]
proof: consistent equal heights#2 => refine ⟨!₂[#1, 0], 0, !₂[-1, 0], !₂[0, {= 2 * #3}], by ext i; fin_cases i <;> simp, ?_, ?_⟩
proof: consistent equal heights#2 => · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
proof: consistent equal heights#2 => · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
witness: exact ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation, by simp⟩
```

<!-- foundations-strategy.md:5035 -->
```lane
stage: 9.7
lane: validate_special_ratio
tool: lean
kind: verdict
bind: #1=s4 #2=s5
verdict: valid hypotenuse claim => theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist B C = #1) : dist A B = #2 := by
verdict: reject hypotenuse claim => theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist B C = #1) : ¬ dist A B = #2 := by
proof: reject hypotenuse claim => have h5 : ∠ A C B = π / 2 := by linarith
proof: reject hypotenuse claim => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: reject hypotenuse claim => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h4] at h6
proof: reject hypotenuse claim => intro h7
proof: reject hypotenuse claim => linarith
proof: valid hypotenuse claim => have h5 : ∠ A C B = π / 2 := by linarith
proof: valid hypotenuse claim => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: valid hypotenuse claim => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h4] at h6
proof: valid hypotenuse claim => linarith
witness: have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
witness:   have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
witness:     intro x y r s h2 h3
witness:     rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
witness:     simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
witness:     ring_nf
witness:   have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
witness:     intro x r h3
witness:     rw [norm_smul, Real.norm_of_nonneg h3.le]
witness:     simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
witness:   intro x y r h3 h4 h5 h11
witness:   have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
witness:   have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
witness:   have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
witness:   have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
witness:     ext i; fin_cases i <;> simp
witness:   have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
witness:     ext i; fin_cases i
witness:     · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
witness:     · simp [Real.sin_pi_sub]; field_simp
witness:   have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
witness:   have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
witness:   have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
witness:   have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
witness:     intro h
witness:     rw [← h, dist_self] at h12
witness:     linarith
witness:   have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
witness:     intro h
witness:     rw [← h, dist_self] at h13
witness:     have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
witness:     linarith
witness:   have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
witness:     intro h
witness:     rw [← h, dist_self] at h14
witness:     have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
witness:     linarith
witness:   have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
witness:     rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
witness:   have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
witness:     rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
witness:   refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
witness:   linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
witness: have h2 : Real.sin (30 * π / 180 + 60 * π / 180) = 1 := by rw [show 30 * π / 180 + 60 * π / 180 = π / 2 by ring, Real.sin_pi_div_two]
witness: have h3 : Real.sin (30 * π / 180) = 1 / 2 := by rw [show (30 : ℝ) * π / 180 = π / 6 by ring, Real.sin_pi_div_six]
witness: obtain ⟨A, B, C, -, -, -, h4, h5, h6, -, -, h7⟩ := h1 (30 * π / 180) (60 * π / 180) (2 * #1) (by positivity) (by positivity) (by linarith [Real.pi_pos]) (by norm_num)
witness: refine ⟨A, B, C, h4, h5, by rw [h6]; ring, ?_⟩
witness: rw [h7, h2, h3]; norm_num
```

<!-- foundations-strategy.md:5149 -->
```lane
stage: 9.7
lane: reject_hypotenuse_claim
tool: lean
kind: verdict
bind: #1=s4 #2=s5
verdict: valid hypotenuse claim => theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist B C = #1) : dist A B = #2 := by
verdict: reject hypotenuse claim => theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist B C = #1) : ¬ dist A B = #2 := by
proof: reject hypotenuse claim => have h5 : ∠ A C B = π / 2 := by linarith
proof: reject hypotenuse claim => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: reject hypotenuse claim => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h4] at h6
proof: reject hypotenuse claim => intro h7
proof: reject hypotenuse claim => linarith
proof: valid hypotenuse claim => have h5 : ∠ A C B = π / 2 := by linarith
proof: valid hypotenuse claim => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: valid hypotenuse claim => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h4] at h6
proof: valid hypotenuse claim => linarith
witness: have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
witness:   have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
witness:     intro x y r s h2 h3
witness:     rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
witness:     simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
witness:     ring_nf
witness:   have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
witness:     intro x r h3
witness:     rw [norm_smul, Real.norm_of_nonneg h3.le]
witness:     simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
witness:   intro x y r h3 h4 h5 h11
witness:   have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
witness:   have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
witness:   have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
witness:   have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
witness:     ext i; fin_cases i <;> simp
witness:   have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
witness:     ext i; fin_cases i
witness:     · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
witness:     · simp [Real.sin_pi_sub]; field_simp
witness:   have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
witness:   have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
witness:   have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
witness:   have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
witness:     intro h
witness:     rw [← h, dist_self] at h12
witness:     linarith
witness:   have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
witness:     intro h
witness:     rw [← h, dist_self] at h13
witness:     have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
witness:     linarith
witness:   have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
witness:     intro h
witness:     rw [← h, dist_self] at h14
witness:     have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
witness:     linarith
witness:   have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
witness:     rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
witness:   have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
witness:     rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
witness:   refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
witness:   linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
witness: have h2 : Real.sin (30 * π / 180 + 60 * π / 180) = 1 := by rw [show 30 * π / 180 + 60 * π / 180 = π / 2 by ring, Real.sin_pi_div_two]
witness: have h3 : Real.sin (30 * π / 180) = 1 / 2 := by rw [show (30 : ℝ) * π / 180 = π / 6 by ring, Real.sin_pi_div_six]
witness: obtain ⟨A, B, C, -, -, -, h4, h5, h6, -, -, h7⟩ := h1 (30 * π / 180) (60 * π / 180) (2 * #1) (by positivity) (by positivity) (by linarith [Real.pi_pos]) (by norm_num)
witness: refine ⟨A, B, C, h4, h5, by rw [h6]; ring, ?_⟩
witness: rw [h7, h2, h3]; norm_num
```

<!-- beside-claims.md:363 -->
```lane
stage: 9.10
lane: altitude_claim
tool: lean
kind: verdict
verdict: valid altitude => theorem t : ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = #q1 ∧ dist B D = #q2 ∧ dist C D = #q3 := by
verdict: reject altitude claim => theorem t : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), ∠ A C B = π / 2 ∧ Sbtw ℝ A D B ∧ ∠ A D C = π / 2 ∧ dist A D = #q1 ∧ dist B D = #q2 ∧ dist C D = #q3 := by
proof: valid altitude => refine ⟨!₂[-#q1, 0], !₂[#q2, 0], !₂[0, #q3], 0, ?_, ⟨⟨#q1 / {= #q1 + #q2}, ⟨by norm_num, by norm_num⟩, ?_⟩, ?_, ?_⟩, ?_, ?_, ?_, ?_⟩
proof: valid altitude => all_goals first
proof: valid altitude =>   | rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]; norm_num [PiLp.inner_apply, Fin.sum_univ_two]
proof: valid altitude =>   | ext i; fin_cases i <;> norm_num [AffineMap.lineMap_apply]
proof: valid altitude =>   | intro h1; simpa using congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h1
proof: valid altitude =>   | rw [EuclideanSpace.dist_eq, Real.sqrt_eq_iff_mul_self_eq_of_pos (by norm_num)]; norm_num [Fin.sum_univ_two]
proof: reject altitude claim => rintro ⟨A, B, C, D, h1, h2, h3, h4, h5, h6⟩
proof: reject altitude claim => have h7 : ∠ B D C = π / 2 := by
proof: reject altitude claim =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi C h2.angle₁₂₃_eq_pi, EuclideanGeometry.angle_comm C D A, EuclideanGeometry.angle_comm C D B]
proof: reject altitude claim => nlinarith [(EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A D C).2 h3, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two B D C).2 h7, (EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two A C B).2 h1, EuclideanGeometry.dist_eq_add_dist_of_angle_eq_pi h2.angle₁₂₃_eq_pi, dist_comm D B]
```

<!-- beside-claims.md:452 -->
```lane
stage: 9.11
lane: common_height_claim
tool: lean
kind: verdict
verdict: consistent equal heights => theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#q1 / #q2 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #q3 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #q4 := by
verdict: reject common-height claim => theorem t [Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2)] (o : Orientation ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2)) : ¬ ∃ A B C D : EuclideanSpace ℝ (Fin 2), A -ᵥ B = (#q1 / #q2 : ℝ) • (B -ᵥ C) ∧ |o.areaForm (A -ᵥ B) (D -ᵥ B)| / 2 = #q3 ∧ |o.areaForm (C -ᵥ B) (D -ᵥ B)| / 2 = #q4 := by
proof: consistent equal heights => have h1 : ∀ x : ℝ, |o.areaForm !₂[x, 0] !₂[0, {= 2 * #q4}]| = |x| * {= 2 * #q4} := by
proof: consistent equal heights =>   intro x
proof: consistent equal heights =>   rw [o.abs_areaForm_of_orthogonal (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
proof: consistent equal heights =>   simp [EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.sqrt_sq_eq_abs]
proof: consistent equal heights => refine ⟨!₂[#q1 / #q2, 0], 0, !₂[-1, 0], !₂[0, {= 2 * #q4}], by ext i; fin_cases i <;> simp, ?_, ?_⟩
proof: consistent equal heights => · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
proof: consistent equal heights => · simp only [vsub_eq_sub, sub_zero, h1]; norm_num
proof: reject common-height claim => rintro ⟨A, B, C, D, h1, h2, h3⟩
proof: reject common-height claim => rw [h1, map_smul, LinearMap.smul_apply, smul_eq_mul, abs_mul, ← neg_vsub_eq_vsub_rev C B, map_neg, LinearMap.neg_apply, abs_neg] at h2
proof: reject common-height claim => generalize |o.areaForm (C -ᵥ B) (D -ᵥ B)| = x at h2 h3
proof: reject common-height claim => norm_num at h2
proof: reject common-height claim => linarith
witness: exact ⟨(EuclideanSpace.basisFun (Fin 2) ℝ).toBasis.orientation, by simp⟩
```

<!-- beside-claims.md:546 -->
```lane
stage: 9.12
lane: correspondence_claim
tool: lean
kind: verdict
verdict: valid correspondence => theorem t : ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #q1 / #q2 ∧ dist B C = #q3 ∧ dist E F = #q4 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
verdict: reject correspondence => theorem t : ¬ ∃ A B C D E F : EuclideanSpace ℝ (Fin 2), ¬ Collinear ℝ {A, B, C} ∧ dist A B / dist D E = #q1 / #q2 ∧ dist B C = #q3 ∧ dist E F = #q4 ∧ ∃ x : ℝ, ∀ i j : Fin 3, dist (![A, B, C] i) (![A, B, C] j) = x * dist (![D, E, F] i) (![D, E, F] j) := by
proof: valid correspondence => refine ⟨(#q1 / #q2 : ℝ) • !₂[0, #q4], (#q1 / #q2 : ℝ) • 0, (#q1 / #q2 : ℝ) • !₂[#q4, 0], !₂[0, #q4], 0, !₂[#q4, 0], ?_, ?_, ?_, ?_, #q1 / #q2, ?_⟩
proof: valid correspondence => · rw [EuclideanGeometry.collinear_iff_eq_or_eq_or_sin_eq_zero, EuclideanGeometry.angle, (InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two _ _).1 (by simp [PiLp.inner_apply, Fin.sum_univ_two])]
proof: valid correspondence =>   norm_num
proof: valid correspondence => all_goals norm_num [dist_smul₀, norm_smul, EuclideanSpace.norm_eq, Fin.sum_univ_two, Fin.forall_fin_succ]
proof: reject correspondence => rintro ⟨A, B, C, D, E, F, -, h1, h2, h3, x, h4⟩
proof: reject correspondence => have h5 := h4 0 1
proof: reject correspondence => have h6 := h4 1 2
proof: reject correspondence => simp at h5 h6
proof: reject correspondence => have h7 : dist D E ≠ 0 := fun h8 => by rw [h8, div_zero] at h1; norm_num at h1
proof: reject correspondence => rw [h5, mul_div_assoc, div_self h7, mul_one] at h1
proof: reject correspondence => rw [h1, h2, h3] at h6
proof: reject correspondence => norm_num at h6
```

<!-- beside-claims.md:636 -->
```lane
stage: 9.13
lane: hypotenuse_claim
tool: lean
kind: verdict
bind: #1=q4 #2=q5
verdict: valid hypotenuse claim => theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist B C = #1) : dist A B = #2 := by
verdict: reject hypotenuse claim => theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : ∠ B A C = 30 * π / 180) (h2 : ∠ A B C = 60 * π / 180) (h3 : ∠ A C B = 90 * π / 180) (h4 : dist B C = #1) : ¬ dist A B = #2 := by
proof: valid hypotenuse claim => have h5 : ∠ A C B = π / 2 := by linarith
proof: valid hypotenuse claim => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: valid hypotenuse claim => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h4] at h6
proof: valid hypotenuse claim => linarith
proof: reject hypotenuse claim => have h5 : ∠ A C B = π / 2 := by linarith
proof: reject hypotenuse claim => have h6 := EuclideanGeometry.cos_angle_mul_dist_of_angle_eq_pi_div_two h5
proof: reject hypotenuse claim => rw [EuclideanGeometry.angle_comm C B A, h2, show (60 : ℝ) * π / 180 = π / 3 by ring, Real.cos_pi_div_three, h4] at h6
proof: reject hypotenuse claim => intro h7
proof: reject hypotenuse claim => linarith
witness: have h1 : ∀ x y r : ℝ, 0 < x → 0 < y → x + y < π → 0 < r → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ A ≠ C ∧ B ≠ C ∧ ∠ B A C = x ∧ ∠ A B C = y ∧ ∠ A C B = π - x - y ∧ dist A B = r ∧ dist A C = r * Real.sin y / Real.sin (x + y) ∧ dist B C = r * Real.sin x / Real.sin (x + y) := by
witness:   have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
witness:     intro x y r s h2 h3
witness:     rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
witness:     simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
witness:     ring_nf
witness:   have h2 : ∀ x r : ℝ, 0 < r → ‖r • !₂[Real.cos x, Real.sin x]‖ = r := by
witness:     intro x r h3
witness:     rw [norm_smul, Real.norm_of_nonneg h3.le]
witness:     simp [EuclideanSpace.norm_eq, Fin.sum_univ_two]
witness:   intro x y r h3 h4 h5 h11
witness:   have h6 := Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)
witness:   have h7 := Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)
witness:   have h8 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
witness:   have h9 : (0 : EuclideanSpace ℝ (Fin 2)) -ᵥ r • !₂[Real.cos 0, Real.sin 0] = r • !₂[Real.cos π, Real.sin π] := by
witness:     ext i; fin_cases i <;> simp
witness:   have h10 : (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] -ᵥ r • !₂[Real.cos 0, Real.sin 0] = (r * Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
witness:     ext i; fin_cases i
witness:     · simp [Real.cos_pi_sub]; field_simp; rw [Real.sin_add]; ring
witness:     · simp [Real.sin_pi_sub]; field_simp
witness:   have h12 : dist (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) = r := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ h11]
witness:   have h13 : dist (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin y / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, sub_zero, h2 _ _ (by positivity)]
witness:   have h14 : dist (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = r * Real.sin x / Real.sin (x + y) := by rw [dist_comm, dist_eq_norm, ← vsub_eq_sub, h10, h2 _ _ (by positivity)]
witness:   have h15 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ r • !₂[Real.cos 0, Real.sin 0] := by
witness:     intro h
witness:     rw [← h, dist_self] at h12
witness:     linarith
witness:   have h16 : (0 : EuclideanSpace ℝ (Fin 2)) ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
witness:     intro h
witness:     rw [← h, dist_self] at h13
witness:     have : 0 < r * Real.sin y / Real.sin (x + y) := by positivity
witness:     linarith
witness:   have h17 : r • !₂[Real.cos 0, Real.sin 0] ≠ (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] := by
witness:     intro h
witness:     rw [← h, dist_self] at h14
witness:     have : 0 < r * Real.sin x / Real.sin (x + y) := by positivity
witness:     linarith
witness:   have h18 : ∠ (r • !₂[Real.cos 0, Real.sin 0]) 0 ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = x := by
witness:     rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ h11 (by positivity), zero_sub, Real.cos_neg, Real.arccos_cos h3.le (by linarith)]
witness:   have h19 : ∠ (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0]) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) = y := by
witness:     rw [EuclideanGeometry.angle, h9, h10, h1 _ _ _ _ h11 (by positivity), sub_sub_cancel, Real.arccos_cos h4.le (by linarith)]
witness:   refine ⟨0, r • !₂[Real.cos 0, Real.sin 0], (r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], h15, h16, h17, h18, h19, ?_, h12, h13, h14⟩
witness:   linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) h15.symm, EuclideanGeometry.angle_comm (0 : EuclideanSpace ℝ (Fin 2)) ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (r • !₂[Real.cos 0, Real.sin 0]), EuclideanGeometry.angle_comm ((r * Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x]) (0 : EuclideanSpace ℝ (Fin 2)) (r • !₂[Real.cos 0, Real.sin 0])]
witness: have h2 : Real.sin (30 * π / 180 + 60 * π / 180) = 1 := by rw [show 30 * π / 180 + 60 * π / 180 = π / 2 by ring, Real.sin_pi_div_two]
witness: have h3 : Real.sin (30 * π / 180) = 1 / 2 := by rw [show (30 : ℝ) * π / 180 = π / 6 by ring, Real.sin_pi_div_six]
witness: obtain ⟨A, B, C, -, -, -, h4, h5, h6, -, -, h7⟩ := h1 (30 * π / 180) (60 * π / 180) (2 * #1) (by positivity) (by positivity) (by linarith [Real.pi_pos]) (by norm_num)
witness: refine ⟨A, B, C, h4, h5, by rw [h6]; ring, ?_⟩
witness: rw [h7, h2, h3]; norm_num
```

<!-- beside-claims.md:834 -->
```lane
stage: 9.14
lane: isosceles_claim
tool: lean
kind: verdict
verdict: consistent isosceles angles => theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = #q1 * π / 180 ∧ ∠ A B C = #q2 * π / 180 ∧ ∠ A C B = #q3 * π / 180 := by
verdict: reject isosceles claim => theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = #q1 * π / 180 ∧ ∠ A B C = #q2 * π / 180 ∧ ∠ A C B = #q3 * π / 180 := by
proof: consistent isosceles angles => have h1 : ∀ x : ℝ, 0 < x → x < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ dist A B = dist A C ∧ ∠ B A C = x := by
proof: consistent isosceles angles =>   intro x h2 h3
proof: consistent isosceles angles =>   refine ⟨0, !₂[1, 0], !₂[Real.cos x, Real.sin x], Ne.symm (by simp), by simp [EuclideanSpace.dist_eq, Fin.sum_univ_two], ?_⟩
proof: consistent isosceles angles =>   rw [EuclideanGeometry.angle, InnerProductGeometry.angle]
proof: consistent isosceles angles =>   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two, Real.arccos_cos h2.le h3.le]
proof: consistent isosceles angles => obtain ⟨A, B, C, h4, h5, h6⟩ := h1 (#q1 * π / 180) (by positivity) (by linarith [Real.pi_pos])
proof: consistent isosceles angles => exact ⟨A, B, C, h4, h5, h6, by constructor <;> linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h5, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h4.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
proof: reject isosceles claim => rintro ⟨A, B, C, h1, h2, h3, h4, h5⟩
proof: reject isosceles claim => linarith [EuclideanGeometry.angle_eq_angle_of_dist_eq h2, EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
```

<!-- beside-claims.md:924 -->
```lane
stage: 9.15
lane: triangle_claim
tool: lean
kind: verdict
verdict: valid triangle angles => theorem t : ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = #q1 * π / 180 ∧ ∠ A B C = #q2 * π / 180 ∧ ∠ A C B = #q3 * π / 180 := by
verdict: reject triangle claim => theorem t : ¬ ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = #q1 * π / 180 ∧ ∠ A B C = #q2 * π / 180 ∧ ∠ A C B = #q3 * π / 180 := by
proof: valid triangle angles => have h1 : ∀ a s : ℝ, 0 < s → InnerProductGeometry.angle !₂[1, 0] (s • !₂[Real.cos a, Real.sin a]) = Real.arccos (Real.cos a) := by
proof: valid triangle angles =>   intro a s h2
proof: valid triangle angles =>   rw [InnerProductGeometry.angle_smul_right_of_pos _ _ h2, InnerProductGeometry.angle]
proof: valid triangle angles =>   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
proof: valid triangle angles => have h2 : ∀ x y : ℝ, 0 < x → 0 < y → x + y < π → ∃ A B C : EuclideanSpace ℝ (Fin 2), A ≠ B ∧ ∠ B A C = x ∧ ∠ A B C = y := by
proof: valid triangle angles =>   intro x y h3 h4 h5
proof: valid triangle angles =>   have h6 := Real.sin_pos_of_pos_of_lt_pi (by linarith) h5
proof: valid triangle angles =>   have h7 : (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x] - !₂[1, 0] = (Real.sin x / Real.sin (x + y)) • !₂[Real.cos (π - y), Real.sin (π - y)] := by
proof: valid triangle angles =>     ext i; fin_cases i <;> simp <;> field_simp; rw [Real.sin_add]; ring
proof: valid triangle angles =>   refine ⟨0, !₂[1, 0], (Real.sin y / Real.sin (x + y)) • !₂[Real.cos x, Real.sin x], Ne.symm (by simp), ?_, ?_⟩
proof: valid triangle angles =>   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h4 (by linarith)) h6), Real.arccos_cos h3.le (by linarith)]
proof: valid triangle angles =>   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, h7, zero_sub, InnerProductGeometry.angle_neg_left, h1 _ _ (div_pos (Real.sin_pos_of_pos_of_lt_pi h3 (by linarith)) h6), Real.arccos_cos (by linarith) (by linarith), sub_sub_cancel]
proof: valid triangle angles => obtain ⟨A, B, C, h3, h4, h5⟩ := h2 (#q1 * π / 180) (#q2 * π / 180) (by positivity) (by positivity) (by linarith [Real.pi_pos])
proof: valid triangle angles => exact ⟨A, B, C, h3, h4, h5, by linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h3.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C]⟩
proof: reject triangle claim => rintro ⟨A, B, C, h1, h2, h3, h4⟩
proof: reject triangle claim => linarith [EuclideanGeometry.angle_add_angle_add_angle_eq_pi C h1.symm, EuclideanGeometry.angle_comm A C B, EuclideanGeometry.angle_comm B A C, Real.pi_pos]
```

<!-- beside-claims.md:1035 -->
```lane
stage: 9.16
lane: parallel_claim
tool: lean
kind: verdict
bind: #1=q1 #2=q2
verdict: parallel => theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ D C F = #2 * π / 180) : line[ℝ, A, B].Parallel line[ℝ, C, D] := by
verdict: not parallel => theorem t (A B C D F : EuclideanSpace ℝ (Fin 2)) (h1 : Sbtw ℝ B C F) (h2 : line[ℝ, B, C].SSameSide A D) (h3 : ∠ A B C = #1 * π / 180) (h4 : ∠ D C F = #2 * π / 180) : ¬ line[ℝ, A, B].Parallel line[ℝ, C, D] := by
proof: parallel => have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
proof: parallel => have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
proof: parallel => have h7 : A ≠ B := fun h8 => h2.left_notMem (h8 ▸ left_mem_affineSpan_pair ℝ B C)
proof: parallel => have h8 : D ≠ C := fun h9 => h2.right_notMem (h9 ▸ right_mem_affineSpan_pair ℝ B C)
proof: parallel => have h9 : ∡ D C B = ∡ D C F + π := h1.oangle_eq_add_pi_right h8
proof: parallel => have h10 : ∡ A B C = ∡ D C F := by
proof: parallel =>   refine EuclideanGeometry.oangle_eq_of_angle_eq_of_sign_eq (by rw [h3, h4]) ?_
proof: parallel =>   have h11 := h2.oangle_sign_eq (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C)
proof: parallel =>   rw [EuclideanGeometry.oangle_rotate_sign C A B, ← EuclideanGeometry.oangle_swap₁₃_sign B A C, ← h11, ← EuclideanGeometry.oangle_rotate_sign B D C, h9, Real.Angle.sign_add_pi, neg_neg]
proof: parallel => unfold EuclideanGeometry.oangle at h9 h10
proof: parallel => rw [← neg_vsub_eq_vsub_rev C B, Orientation.oangle_neg_right _ (vsub_ne_zero.2 h8) (vsub_ne_zero.2 h1.left_ne.symm), add_left_inj, ← h10] at h9
proof: parallel => have h11 := positiveOrientation.oangle_add (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h1.left_ne.symm) (vsub_ne_zero.2 h8)
proof: parallel => rw [Orientation.oangle_rev _ (D -ᵥ C) (C -ᵥ B), h9, add_neg_cancel, eq_comm, Orientation.oangle_eq_zero_iff_sameRay] at h11
proof: parallel => obtain ⟨x, h12, h13⟩ := h11.exists_pos_left (vsub_ne_zero.2 h7) (vsub_ne_zero.2 h8)
proof: parallel => rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair, ← neg_vsub_eq_vsub_rev D C, ← h13, ← neg_smul, Submodule.span_singleton_smul_eq (isUnit_iff_ne_zero.2 (by linarith))]
proof: not parallel => intro h5
proof: not parallel => rw [AffineSubspace.affineSpan_pair_parallel_iff_vectorSpan_eq, vectorSpan_pair, vectorSpan_pair] at h5
proof: not parallel => obtain ⟨r, h6⟩ := Submodule.mem_span_singleton.1 (h5 ▸ Submodule.mem_span_singleton_self (C -ᵥ D))
proof: not parallel => have h7 : D -ᵥ C = (-r) • (A -ᵥ B) := by rw [neg_smul, h6, neg_vsub_eq_vsub_rev]
proof: not parallel => rcases lt_trichotomy (-r) 0 with h8 | h8 | h8
proof: not parallel => · have h9 := AffineSubspace.sOppSide_smul_vsub_vadd_left h2.left_notMem (left_mem_affineSpan_pair ℝ B C) (right_mem_affineSpan_pair ℝ B C) h8
proof: not parallel =>   rw [← h7, vsub_vadd] at h9
proof: not parallel =>   exact h2.not_sOppSide h9.symm
proof: not parallel => · rw [h8, zero_smul, vsub_eq_zero_iff_eq] at h7
proof: not parallel =>   exact h2.right_notMem (h7 ▸ right_mem_affineSpan_pair ℝ B C)
proof: not parallel => · have h9 : ∠ D C B = π - ∠ A B C := by
proof: not parallel =>     unfold EuclideanGeometry.angle
proof: not parallel =>     rw [h7, InnerProductGeometry.angle_smul_left_of_pos _ _ h8, ← neg_vsub_eq_vsub_rev C B, InnerProductGeometry.angle_neg_right]
proof: not parallel =>   linarith [EuclideanGeometry.angle_add_angle_eq_pi_of_angle_eq_pi D h1.angle₁₂₃_eq_pi, Real.pi_pos]
witness: have h1 : ∀ x y r s : ℝ, 0 < r → 0 < s → InnerProductGeometry.angle (r • !₂[Real.cos x, Real.sin x]) (s • !₂[Real.cos y, Real.sin y]) = Real.arccos (Real.cos (x - y)) := by
witness:   intro x y r s h2 h3
witness:   rw [InnerProductGeometry.angle_smul_left_of_pos _ _ h2, InnerProductGeometry.angle_smul_right_of_pos _ _ h3, InnerProductGeometry.angle, Real.cos_sub]
witness:   simp [EuclideanSpace.norm_eq, PiLp.inner_apply, Fin.sum_univ_two]
witness:   ring_nf
witness: have h2 : ∀ a b : ℝ, 0 < a → a < π → 0 < b → b < π → ∃ A B C D F : EuclideanSpace ℝ (Fin 2), Sbtw ℝ B C F ∧ line[ℝ, B, C].SSameSide A D ∧ ∠ A B C = a ∧ ∠ D C F = b ∧ ∠ B C D = π - b := by
witness:   intro a b h3 h4 h5 h6
witness:   have h7 := Real.sin_pos_of_pos_of_lt_pi h3 h4
witness:   have h8 := Real.sin_pos_of_pos_of_lt_pi h5 h6
witness:   set B : EuclideanSpace ℝ (Fin 2) := 0
witness:   set C : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos 0, Real.sin 0]
witness:   set A : EuclideanSpace ℝ (Fin 2) := (1 : ℝ) • !₂[Real.cos a, Real.sin a]
witness:   set D : EuclideanSpace ℝ (Fin 2) := C + (1 : ℝ) • !₂[Real.cos b, Real.sin b]
witness:   set F : EuclideanSpace ℝ (Fin 2) := (2 : ℝ) • !₂[Real.cos 0, Real.sin 0]
witness:   have h9 : C = AffineMap.lineMap B F (1 / 2 : ℝ) := by
witness:     ext i; fin_cases i <;> simp [C, B, F, AffineMap.lineMap_apply]
witness:   have h10 : ∀ r : ℝ, AffineMap.lineMap B C r ∈ line[ℝ, B, C] := fun r => AffineMap.lineMap_mem_affineSpan_pair r B C
witness:   have h11 : A ∉ line[ℝ, B, C] := by
witness:     intro h12
witness:     have h13 := AffineSubspace.vsub_mem_direction h12 (left_mem_affineSpan_pair ℝ B C)
witness:     rw [direction_affineSpan, mem_vectorSpan_pair_rev] at h13
witness:     obtain ⟨r, h14⟩ := h13
witness:     have h15 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 1) h14
witness:     simp [A, B, C] at h15
witness:     linarith
witness:   have h12 : D = (Real.sin b / Real.sin a) • (A -ᵥ AffineMap.lineMap B C (Real.cos a)) +ᵥ AffineMap.lineMap B C (1 + Real.cos b) := by
witness:     ext i; fin_cases i
witness:     · simp [A, B, C, D, AffineMap.lineMap_apply]
witness:     · simp [A, B, C, D, AffineMap.lineMap_apply]; field_simp
witness:   refine ⟨A, B, C, D, F, ?_, ?_, ?_, ?_, ?_⟩
witness:   · rw [h9]
witness:     refine sbtw_lineMap_iff.2 ⟨fun h13 => ?_, by norm_num⟩
witness:     have h14 := congrArg (fun v : EuclideanSpace ℝ (Fin 2) => v 0) h13
witness:     simp [B, F] at h14
witness:   · rw [h12]
witness:     exact (AffineSubspace.sSameSide_smul_vsub_vadd_left h11 (h10 _) (h10 _) (by positivity)).symm
witness:   · rw [EuclideanGeometry.angle, vsub_eq_sub, vsub_eq_sub, sub_zero, sub_zero, h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h3.le h4.le]
witness:   · have h13 : F -ᵥ C = (1 : ℝ) • !₂[Real.cos 0, Real.sin 0] := by
witness:       ext i; fin_cases i <;> simp [F, C]; norm_num
witness:     rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, sub_zero, Real.arccos_cos h5.le h6.le]
witness:   · have h13 : B -ᵥ C = (1 : ℝ) • !₂[Real.cos π, Real.sin π] := by
witness:       ext i; fin_cases i <;> simp [B, C]
witness:     rw [EuclideanGeometry.angle, h13, show D -ᵥ C = (1 : ℝ) • !₂[Real.cos b, Real.sin b] by simp [D], h1 _ _ _ _ one_pos one_pos, Real.arccos_cos (by linarith) (by linarith)]
witness: obtain ⟨A, B, C, D, F, h3, h4, h5, h6, -⟩ := h2 (#1 * π / 180) (#2 * π / 180) (by positivity) (by linarith [Real.pi_pos]) (by positivity) (by linarith [Real.pi_pos])
witness: exact ⟨A, B, C, D, F, h3, h4, h5, h6⟩
```

<!-- euclidea-circles.md:540 -->
```lane
stage: 10.18
lane: right_angle_at_c
tool: lean
kind: verdict
bind: search('on the', q) => #1=s3 #2=s4 #3=s5 #4=s6 #5=s1 #6=s2
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6
verdict: right angle => theorem t : ∠ (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(5), #(6)] !₂[#(3), #(4)] = π / 2 := by
verdict: not a right angle => theorem t : ∠ (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(5), #(6)] !₂[#(3), #(4)] ≠ π / 2 := by
proof: not a right angle => rw [EuclideanGeometry.angle, Ne, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
proof: not a right angle => norm_num [PiLp.inner_apply, Fin.sum_univ_two]
proof: right angle => rw [EuclideanGeometry.angle, ← InnerProductGeometry.inner_eq_zero_iff_angle_eq_pi_div_two]
proof: right angle => norm_num [PiLp.inner_apply, Fin.sum_univ_two]
refute: right angle => exact t
refute: not a right angle => exact fun h => h t
```

<!-- euclidea-coordinates.md:445 -->
```lane
stage: 11.21
lane: bisector_membership
tool: lean
kind: verdict
bind: search('^[$]A', q) => #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6
bind: #1=s3 #2=s4 #3=s5 #4=s6 #5=s1 #6=s2
verdict: on perpendicular bisector => theorem t : !₂[#(5), #(6)] ∈ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] := by
verdict: not on perpendicular bisector => theorem t : !₂[#(5), #(6)] ∉ AffineSubspace.perpBisector (!₂[#(1), #(2)] : EuclideanSpace ℝ (Fin 2)) !₂[#(3), #(4)] := by
proof: not on perpendicular bisector => rw [AffineSubspace.mem_perpBisector_iff_dist_eq, EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sqrt_inj (by positivity) (by positivity)]
proof: not on perpendicular bisector => norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
proof: on perpendicular bisector => rw [AffineSubspace.mem_perpBisector_iff_dist_eq, EuclideanSpace.dist_eq, EuclideanSpace.dist_eq, Real.sqrt_inj (by positivity) (by positivity)]
proof: on perpendicular bisector => norm_num [Fin.sum_univ_two, Real.dist_eq, sq_abs]
refute: on perpendicular bisector => exact t
refute: not on perpendicular bisector => exact fun h => h t
```
