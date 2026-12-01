# Lean template lanes of band 15 before Spec 03 T-608 (fixture)

The lane blocks below are the template lanes (`signature:`/`verdict:`/`proof:`/`bind:`) that W-VD replaced with op lanes on 2026-10-01 (Spec 03 T-606 verdict lanes, T-608 band 15), copied from HEAD 06882b4. `lean_templates.family()` puts them in place of the op lanes for the builder, recipe and check tests. Do not edit: a change here is a change to the reference, not to the corpus.

<!-- band-15-combinatorics/deep-strategy.md:141 -->
```lane
stage: 15.10
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin #1) => σ 0 ≠ 0)).card = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/deep-strategy.md:305 -->
```lane
stage: 15.11
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin #1) => ∀ i : Fin #1, σ i ≠ i)).card = ?1 := by
proof: (value) => have h1 : (derangements (Fin #1)).toFinset = Finset.univ.filter (fun σ : Equiv.Perm (Fin #1) => ∀ i : Fin #1, σ i ≠ i) := by
proof: (value) =>   ext
proof: (value) =>   simp [derangements]
proof: (value) => rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/deep-strategy.md:489 -->
```lane
stage: 15.13
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
wording: 0
signature: theorem t : Nat.choose (2 * #1) #1 / (#1 + 1) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/deep-strategy.md:655 -->
```lane
stage: 15.14
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=q3
signature: theorem t : Nat.choose (#1 + #2 - 1) (#2 - 1) = ?1 := by
proof: (value) => decide +kernel
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/deep-strategy.md:822 -->
```lane
stage: 15.16
lane: formula edge small_oracle witness
tool: lean
kind: value verdict
type: int
hole-type: ℕ
bind: search('regular', q) => #1=s2 #2=s1
bind: #1=s1 #2=s2
signature: theorem t : ∃ (G : SimpleGraph (Fin #1)) (_ : DecidableRel G.Adj), (∀ i : Fin #1, G.degree i = #2) ∧ G.edgeFinset.card = ?1 := by
verdict: infeasible => theorem t : ¬ ∃ (G : SimpleGraph (Fin #1)) (_ : DecidableRel G.Adj), ∀ i : Fin #1, G.degree i = #2 := by
proof: (value) => refine ⟨SimpleGraph.fromRel (fun i j : Fin #1 => 2 * ((j.val + #1 - i.val) % #1) ≤ #2 ∨ (#2 % 2 = 1 ∧ i.val < #1 / 2 ∧ j.val = i.val + #1 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩
proof: infeasible => rintro ⟨G, _, h1⟩
proof: infeasible => have h2 := G.sum_degrees_eq_twice_card_edges
proof: infeasible => simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
proof: infeasible => omega
refute: infeasible => exact fun h => h ⟨SimpleGraph.fromRel (fun i j : Fin #1 => 2 * ((j.val + #1 - i.val) % #1) ≤ #2 ∨ (#2 % 2 = 1 ∧ i.val < #1 / 2 ∧ j.val = i.val + #1 / 2)), inferInstance, by decide +kernel⟩
refute: (value) => rintro ⟨v1, G, _, h1, -⟩
refute: (value) => have h2 := G.sum_degrees_eq_twice_card_edges
refute: (value) => simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
refute: (value) => omega
---
  intro v1 h
  obtain ⟨G, _, hdeg, hcard⟩ := h
  have h1 := G.sum_degrees_eq_twice_card_edges
  simp only [hdeg, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h1
  omega
```

<!-- band-15-combinatorics/deep-strategy.md:1004 -->
```lane
stage: 15.17
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t (G : SimpleGraph (Fin #1)) [DecidableRel G.Adj] (h1 : G.IsTree) : ∑ i : Fin #1, G.degree i = ?1 := by
proof: (value) => have h2 := h1.card_edgeFinset
proof: (value) => rw [G.sum_degrees_eq_twice_card_edges]
proof: (value) => simp only [Fintype.card_fin] at h2
proof: (value) => omega
---
  intro v1 h
  classical
  exact SimpleGraph.connected_top.exists_isTree_le.elim fun T h1 => (h T h1.2).symm.trans (t T h1.2)
```

<!-- band-15-combinatorics/deep-strategy.md:1183 -->
```lane
stage: 15.18
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : IsGreatest {v : ℕ | 2 * v ≤ #1} ?1 := by
proof: (value) => refine ⟨by simp only [Set.mem_setOf_eq]; omega, fun (v2 : ℕ) h1 => by simp only [Set.mem_setOf_eq] at h1; omega⟩
---
  intro v1 h
  exact h.unique t
```

<!-- band-15-combinatorics/domino-region-tiling.md:126 -->
```lane
stage: 15.19
lane: domino_region_tiling
tool: lean
kind: verdict
bind: search('from the board', q) => #1=s5 #2=s6 #3=s7 #4=s8 #5=s1 #6=s2 #7=s3 #8=s4
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5 #6=s6 #7=s7 #8=s8
verdict: possible => theorem t : ∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)) {e.1, e.1 + if e.2 then (1, 0) else (0, 1)}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {d.1, d.1 + if d.2 then (1, 0) else (0, 1)}) = (Finset.Icc #1 #2 ×ˢ Finset.Icc #3 #4) \ {(#5, #6), (#7, #8)} := by
verdict: not possible => theorem t : ¬ ∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)) {e.1, e.1 + if e.2 then (1, 0) else (0, 1)}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {d.1, d.1 + if d.2 then (1, 0) else (0, 1)}) = (Finset.Icc #1 #2 ×ˢ Finset.Icc #3 #4) \ {(#5, #6), (#7, #8)} := by
proof: not possible => have h1 : ∀ d : (ℤ × ℤ) × Bool, (({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => (c.1 + c.2) % 2 = 0)).card = 1 := by
proof: not possible =>   rintro ⟨⟨x, y⟩, (_ | _)⟩ <;> simp only [Bool.false_eq_true, ↓reduceIte, Prod.mk_add_mk, add_zero, Finset.filter_insert, Finset.filter_singleton] <;> split_ifs <;> simp_all <;> omega
proof: not possible => have h2 : ∀ d : (ℤ × ℤ) × Bool, (({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => ¬ (c.1 + c.2) % 2 = 0)).card = 1 := by
proof: not possible =>   rintro ⟨⟨x, y⟩, (_ | _)⟩ <;> simp only [Bool.false_eq_true, ↓reduceIte, Prod.mk_add_mk, add_zero, Finset.filter_insert, Finset.filter_singleton] <;> split_ifs <;> simp_all <;> omega
proof: not possible => have h3 : (((Finset.Icc #1 #2 ×ˢ Finset.Icc #3 #4) \ {(#5, #6), (#7, #8)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => (c.1 + c.2) % 2 = 0)).card = {= ((#2 - #1 + 1) * (#4 - #3 + 1) + 1) // 2 - (1 - (#5 + #6) % 2) - (1 - (#7 + #8) % 2)} := by decide +kernel
proof: not possible => have h4 : (((Finset.Icc #1 #2 ×ˢ Finset.Icc #3 #4) \ {(#5, #6), (#7, #8)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => ¬ (c.1 + c.2) % 2 = 0)).card = {= (#2 - #1 + 1) * (#4 - #3 + 1) // 2 - (#5 + #6) % 2 - (#7 + #8) % 2} := by decide +kernel
proof: not possible => rintro ⟨D, h5, h6⟩
proof: not possible => rw [← h6, Finset.filter_biUnion, Finset.card_biUnion (fun (d : (ℤ × ℤ) × Bool) h7 (e : (ℤ × ℤ) × Bool) h8 h9 => Finset.disjoint_filter_filter (h5 d h7 e h8 h9))] at h3 h4
proof: not possible => simp only [h1, h2, Finset.sum_const, smul_eq_mul, mul_one] at h3 h4
proof: not possible => omega
proof: possible => exact ⟨(((List.range {= #2 + 1}).flatMap fun x : ℕ => (List.range {= #4 + 1}).map fun y : ℕ => ((x : ℤ), (y : ℤ))).foldl (fun (s : Finset (ℤ × ℤ) × Finset ((ℤ × ℤ) × Bool)) (c : ℤ × ℤ) => if c ∉ s.1 then s else if c + (0, 1) ∈ s.1 then (s.1 \ {c, c + (0, 1)}, insert (c, false) s.2) else (s.1 \ {c, c + (1, 0)}, insert (c, true) s.2)) ((Finset.Icc #1 #2 ×ˢ Finset.Icc #3 #4) \ {(#5, #6), (#7, #8)}, ∅)).2, by decide +kernel⟩
```

<!-- band-15-combinatorics/regular-graph-handshake.md:122 -->
```lane
stage: 15.20
lane: regular_edges
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('^Every', q) => #1=q2 #2=q1
bind: #1=q1 #2=q2
signature: theorem t (G : SimpleGraph (Fin #1)) [DecidableRel G.Adj] (h1 : ∀ i : Fin #1, G.degree i = #2) : G.edgeFinset.card = ?1 := by
proof: (value) => have h2 := G.sum_degrees_eq_twice_card_edges
proof: (value) => simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
proof: (value) => omega
---
  intro v1 h
  have h1 : ∀ i : Fin #1, (SimpleGraph.fromRel (fun i j : Fin #1 => 2 * ((j.val + #1 - i.val) % #1) ≤ #2 ∨ (#2 % 2 = 1 ∧ i.val < #1 / 2 ∧ j.val = i.val + #1 / 2))).degree i = #2 := by decide +kernel
  exact (h _ h1).symm.trans (t _ h1)
```

<!-- band-15-combinatorics/regular-graph-handshake.md:207 -->
```lane
stage: 15.20
lane: regular_vertices
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('^A simple graph has|^How many', q) => #1=q2 #2=q1
bind: #1=q1 #2=q2
signature: theorem t (n : ℕ) (G : SimpleGraph (Fin n)) [DecidableRel G.Adj] (h1 : ∀ i : Fin n, G.degree i = #1) (h2 : G.edgeFinset.card = #2) : n = ?1 := by
proof: (value) => have h3 := G.sum_degrees_eq_twice_card_edges
proof: (value) => simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
proof: (value) => omega
---
  intro v1 h
  have h1 : ∀ i : Fin ?1, (SimpleGraph.fromRel (fun i j : Fin ?1 => 2 * ((j.val + ?1 - i.val) % ?1) ≤ #1 ∨ (#1 % 2 = 1 ∧ i.val < ?1 / 2 ∧ j.val = i.val + ?1 / 2))).degree i = #1 := by decide +kernel
  have h2 := (SimpleGraph.fromRel (fun i j : Fin ?1 => 2 * ((j.val + ?1 - i.val) % ?1) ≤ #1 ∨ (#1 % 2 = 1 ∧ i.val < ?1 / 2 ∧ j.val = i.val + ?1 / 2))).sum_degrees_eq_twice_card_edges
  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
  exact (h _ _ h1 (by omega)).symm
```

<!-- band-15-combinatorics/regular-graph-handshake.md:312 -->
```lane
stage: 15.20
lane: regular_degree
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('^A regular|^Find the common', q) => #1=q2 #2=q1
bind: #1=q1 #2=q2
signature: theorem t (G : SimpleGraph (Fin #1)) [DecidableRel G.Adj] (n : ℕ) (h1 : ∀ i : Fin #1, G.degree i = n) (h2 : G.edgeFinset.card = #2) : n = ?1 := by
proof: (value) => have h3 := G.sum_degrees_eq_twice_card_edges
proof: (value) => simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
proof: (value) => omega
---
  intro v1 h
  have h1 : ∀ i : Fin #1, (SimpleGraph.fromRel (fun i j : Fin #1 => 2 * ((j.val + #1 - i.val) % #1) ≤ ?1 ∨ (?1 % 2 = 1 ∧ i.val < #1 / 2 ∧ j.val = i.val + #1 / 2))).degree i = ?1 := by decide +kernel
  have h2 := (SimpleGraph.fromRel (fun i j : Fin #1 => 2 * ((j.val + #1 - i.val) % #1) ≤ ?1 ∨ (?1 % 2 = 1 ∧ i.val < #1 / 2 ∧ j.val = i.val + #1 / 2))).sum_degrees_eq_twice_card_edges
  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
  exact (h _ _ h1 (by omega)).symm
```

<!-- band-15-combinatorics/strategy.md:534 -->
```lane
stage: 15.1
lane: not_divisible_count
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s2 #3=s3
signature: theorem t : ((Finset.Icc #1 #2).filter (fun n : ℕ => ¬ #3 ∣ n)).card = ?1 := by
proof: (value) => decide +kernel
exclude: search('at most', q)
degenerate: len(n) > 2 and n[1] < n[2]
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:663 -->
```lane
stage: 15.1
lane: at_least_one_fixed_point
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin #1) => ∃ i : Fin #1, σ i = i)).card = ?1 := by
proof: (value) => have h1 : Finset.univ.filter (fun σ : Equiv.Perm (Fin #1) => ∃ i : Fin #1, σ i = i) = Finset.univ \ (derangements (Fin #1)).toFinset := by
proof: (value) =>   ext σ
proof: (value) =>   simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_sdiff, Set.mem_toFinset, derangements, Set.mem_setOf_eq, not_forall, not_not]
proof: (value) => rw [h1, Finset.card_sdiff_of_subset (Finset.subset_univ _), Set.toFinset_card, card_derangements_eq_numDerangements, Finset.card_univ, Fintype.card_perm, Fintype.card_fin]
proof: (value) => decide +kernel
degenerate: n[0] < 2
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:795 -->
```lane
stage: 15.1
lane: named_people_not_adjacent
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin #1) => ¬ ((σ 0).val + 1 = (σ 1).val ∨ (σ 1).val + 1 = (σ 0).val))).card = ?1 := by
proof: (value) => decide +kernel
degenerate: n[0] < 3
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:905 -->
```lane
stage: 15.2
lane: regular_graph_edges
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('^Every', q) => #1=q2 #2=q1
bind: #1=q1 #2=q2
signature: theorem t (G : SimpleGraph (Fin #1)) [DecidableRel G.Adj] (h1 : ∀ i : Fin #1, G.degree i = #2) : G.edgeFinset.card = ?1 := by
proof: (value) => have h2 := G.sum_degrees_eq_twice_card_edges
proof: (value) => simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
proof: (value) => omega
---
  intro v1 h
  have h1 : ∀ i : Fin #1, (SimpleGraph.fromRel (fun i j : Fin #1 => 2 * ((j.val + #1 - i.val) % #1) ≤ #2 ∨ (#2 % 2 = 1 ∧ i.val < #1 / 2 ∧ j.val = i.val + #1 / 2))).degree i = #2 := by decide +kernel
  exact (h _ h1).symm.trans (t _ h1)
```

<!-- band-15-combinatorics/strategy.md:970 -->
```lane
stage: 15.2
lane: tree_degree_sum
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t (G : SimpleGraph (Fin #1)) [DecidableRel G.Adj] (h1 : G.IsTree) : ∑ i : Fin #1, G.degree i = ?1 := by
proof: (value) => have h2 := h1.card_edgeFinset
proof: (value) => rw [G.sum_degrees_eq_twice_card_edges]
proof: (value) => simp only [Fintype.card_fin] at h2
proof: (value) => omega
degenerate: n[0] < 3
---
  intro v1 h
  classical
  exact SimpleGraph.connected_top.exists_isTree_le.elim fun T h1 => (h T h1.2).symm.trans (t T h1.2)
```

<!-- band-15-combinatorics/strategy.md:1069 -->
```lane
stage: 15.2
lane: committee_incidence
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s2 #3=s3
signature: theorem t (n : ℕ) (M : Finset (Fin #1 × Fin n)) (h1 : ∀ i : Fin #1, (M.filter (fun e : Fin #1 × Fin n => e.1 = i)).card = #2) (h2 : ∀ j : Fin n, (M.filter (fun e : Fin #1 × Fin n => e.2 = j)).card = #3) : n = ?1 := by
proof: (value) => have h3 := Finset.card_eq_sum_card_fiberwise (f := Prod.fst) (s := M) (t := Finset.univ) (by simp)
proof: (value) => have h4 := Finset.card_eq_sum_card_fiberwise (f := Prod.snd) (s := M) (t := Finset.univ) (by simp)
proof: (value) => simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3 h4
proof: (value) => omega
degenerate: n[1] == n[2] or n[0] == n[2]
---
  intro v1 h
  exact (h ?1 (Finset.univ.filter (fun e : Fin #1 × Fin ?1 => (e.2.val + ?1 - e.1.val * #2 % ?1) % ?1 < #2)) (by decide +kernel) (by decide +kernel)).symm
```

<!-- band-15-combinatorics/strategy.md:1167 -->
```lane
stage: 15.3
lane: subsets_containing_marked_element
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : ((Finset.Icc 1 #1).powerset.filter (fun s : Finset ℕ => 1 ∈ s)).card = ?1 := by
proof: (value) => decide +kernel
degenerate: n[0] < 3
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:1260 -->
```lane
stage: 15.3
lane: lattice_paths
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('the R', q) => #1=s1 #2=s2
bind: #1=s3 #2=s4
signature: theorem t : (Finset.univ.filter (fun f : Fin (#1 + #2) → Bool => (Finset.univ.filter (fun i : Fin (#1 + #2) => f i = true)).card = #1)).card = ?1 := by
proof: (value) => decide +kernel
wording: 0
degenerate: n[-1] == 0 or n[-2] == 0
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:1375 -->
```lane
stage: 15.3
lane: partition_conjugation
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s2
signature: theorem t : (Finset.univ.filter (fun f : Fin #2 → Fin (#1 + 1) => Antitone f ∧ ∑ i : Fin #2, (f i).val = #1)).card = ?1 := by
proof: (value) => decide +kernel
degenerate: n[0] == 1 or n[1] == 1
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:1476 -->
```lane
stage: 15.4
lane: monomer_domino_tilings
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('does a', q) => #1=q1
bind: #1=s2
signature: theorem t : ((Finset.Icc 0 #1).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ #1 ∈ s ∧ ∀ n ∈ s, n < #1 → n + 1 ∈ s ∨ n + 2 ∈ s)).card = ?1 := by
proof: (value) => decide +kernel
degenerate: search(r'(1×|length-)[01] (board|strip)', q)
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:1624 -->
```lane
stage: 15.4
lane: compositions_1_2_3
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : ((Finset.Icc 0 #1).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ #1 ∈ s ∧ ∀ n ∈ s, n < #1 → n + 1 ∈ s ∨ n + 2 ∈ s ∨ n + 3 ∈ s)).card = ?1 := by
proof: (value) => decide +kernel
degenerate: n[0] < 2
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:1707 -->
```lane
stage: 15.4
lane: generating_function_two_coin_partitions
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('of x', q) => #1=s5 #2=s1
bind: #1=s1 #2=s2
signature: theorem t : {(a, b) : ℕ × ℕ | a + #1 * b = #2}.ncard = ?1 := by
proof: (value) => have h1 : {(a, b) : ℕ × ℕ | a + #1 * b = #2} = (Finset.range ?1).image (fun b : ℕ => (#2 - #1 * b, b)) := by
proof: (value) =>   ext ⟨a, b⟩
proof: (value) =>   simp only [Set.mem_setOf_eq, Finset.coe_image, Finset.coe_range, Set.mem_image, Set.mem_Iio, Prod.mk.injEq]
proof: (value) =>   constructor
proof: (value) =>   · intro h2
proof: (value) =>     exact ⟨b, by omega, by omega, rfl⟩
proof: (value) =>   · rintro ⟨m, h3, rfl, rfl⟩
proof: (value) =>     omega
proof: (value) => rw [h1, Set.ncard_coe_finset, Finset.card_image_of_injective _ (fun (m k : ℕ) h4 => by simpa using congrArg Prod.snd h4)]
proof: (value) => exact Finset.card_range _
wording: 1
degenerate: n[-1] < 2
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:1837 -->
```lane
stage: 15.5
lane: parity_reachability
tool: lean
kind: verdict
bind: len(n) == 4 => #1=s1 #2=s4
bind: search('^Using', q) => #1=s3 #2=s2
bind: #1=s1 #2=s3
verdict: reachable => theorem t : Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) #1 #2 := by
verdict: not reachable => theorem t : ¬ Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) #1 #2 := by
proof: not reachable => intro h1
proof: not reachable => have h2 : ∀ k : ℤ, Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) #1 k → k % 2 = {= #1 % 2} := by
proof: not reachable =>   intro k h3
proof: not reachable =>   induction h3 with
proof: not reachable =>   | refl => decide +kernel
proof: not reachable =>   | tail _ h4 ih => rcases h4 with rfl | rfl <;> omega
proof: not reachable => have h5 := h2 #2 h1
proof: not reachable => omega
proof: reachable => have h1 : ∀ k : ℤ, Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) #1 (#1 + 2 * k) := by
proof: reachable =>   intro k
proof: reachable =>   refine Int.induction_on k ?_ ?_ ?_
proof: reachable =>   · rw [mul_zero, add_zero]
proof: reachable =>   · intro i ih
proof: reachable =>     exact ih.tail (Or.inl (by ring))
proof: reachable =>   · intro i ih
proof: reachable =>     exact ih.tail (Or.inr (by ring))
proof: reachable => simpa using h1 {(= (#2 - #1) / 2)}
degenerate: (search('^Using', q) and n[1] == n[2]) or (not search('^Using', q) and n[0] == n[-1])
```

<!-- band-15-combinatorics/strategy.md:2108 -->
```lane
stage: 15.5
lane: checker_jump_color
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s3 #4=s4
verdict: same color => theorem t : (#1 + #2) % 2 = (#3 + #4) % 2 := by
verdict: opposite color => theorem t : ¬ (#1 + #2) % 2 = (#3 + #4) % 2 := by
proof: opposite color => decide +kernel
proof: same color => decide +kernel
degenerate: n[0] == n[2] and n[1] == n[3]
```

<!-- band-15-combinatorics/strategy.md:2179 -->
```lane
stage: 15.6
lane: minimize_max_box_load
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s2 #2=s1
signature: theorem t : IsLeast {v : ℕ | ∃ f : Fin #1 → ℕ, ∑ i : Fin #1, f i = #2 ∧ ∀ i : Fin #1, f i ≤ v} ?1 := by
proof: (value) => refine ⟨⟨fun i : Fin #1 => (#2 + i.val) / #1, by decide +kernel, by decide +kernel⟩, ?_⟩
proof: (value) => rintro v ⟨f, h1, h2⟩
proof: (value) => have h3 := Finset.sum_le_sum (fun (i : Fin #1) (_ : i ∈ Finset.univ) => h2 i)
proof: (value) => simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
proof: (value) => omega
degenerate: n[0] == 0 or n[1] == 1
---
  intro v1 h
  exact h.unique t
```

<!-- band-15-combinatorics/strategy.md:2260 -->
```lane
stage: 15.6
lane: turan_triangle_free_edges
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : SimpleGraph.extremalNumber #1 (⊤ : SimpleGraph (Fin 3)) = ?1 := by
proof: (value) => rw [SimpleGraph.extremalNumber_top, SimpleGraph.card_edgeFinset_turanGraph]
proof: (value) => decide +kernel
degenerate: n[0] < 3
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:2348 -->
```lane
stage: 15.6
lane: max_edges_bounded_degree
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s2
signature: theorem t : IsGreatest {v : ℕ | ∃ (G : SimpleGraph (Fin #1)) (_ : DecidableRel G.Adj), (∀ i : Fin #1, G.degree i ≤ #2) ∧ v = G.edgeFinset.card} ?1 := by
proof: (value) => refine ⟨⟨SimpleGraph.fromRel (fun i j : Fin #1 => 2 * ((j.val + #1 - i.val) % #1) ≤ #2 ∨ (#2 % 2 = 1 ∧ i.val < #1 / 2 ∧ j.val = i.val + #1 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩, ?_⟩
proof: (value) => rintro v ⟨G, _, h1, rfl⟩
proof: (value) => have h2 := G.sum_degrees_eq_twice_card_edges
proof: (value) => have h3 := Finset.sum_le_sum (fun (i : Fin #1) (_ : i ∈ Finset.univ) => h1 i)
proof: (value) => simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
proof: (value) => omega
degenerate: n[1] == 0 or n[0] < 3
---
  intro v1 h
  exact h.unique t
```

<!-- band-15-combinatorics/strategy.md:2525 -->
```lane
stage: 15.7
lane: some_box_at_least
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s2 #2=s1
signature: theorem t : IsGreatest {v : ℕ | ∀ f : Fin #1 → ℕ, ∑ i : Fin #1, f i = #2 → ∃ i : Fin #1, v ≤ f i} ?1 := by
proof: (value) => refine ⟨fun (f : Fin #1 → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩
proof: (value) => · by_contra! h3
proof: (value) =>   have h4 := Finset.sum_le_sum (fun (i : Fin #1) (_ : i ∈ Finset.univ) => Nat.succ_le_of_lt (h3 i))
proof: (value) =>   simp only [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul, Nat.succ_eq_add_one] at h4
proof: (value) =>   omega
proof: (value) => · obtain ⟨i, h5⟩ := h2 (fun i : Fin #1 => (#2 + i.val) / #1) (by decide +kernel)
proof: (value) =>   omega
degenerate: n[0] == 0 or n[1] == 1
---
  intro v1 h
  exact h.unique t
```

<!-- band-15-combinatorics/strategy.md:2719 -->
```lane
stage: 15.7
lane: duplicate_residue
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : IsLeast {v : ℕ | ∀ f : Fin v → ℤ, ∃ i j : Fin v, i ≠ j ∧ f i % #1 = f j % #1} ?1 := by
proof: (value) => refine ⟨fun (f : Fin ?1 → ℤ) => ?_, fun (v : ℕ) h1 => ?_⟩
proof: (value) => · obtain ⟨i, -, j, -, h2, h3⟩ := Finset.exists_ne_map_eq_of_card_lt_of_maps_to (s := Finset.univ) (t := Finset.Ico (0 : ℤ) #1) (f := fun i : Fin ?1 => f i % #1) (by decide +kernel) (by intro i _; simp only [Finset.mem_coe, Finset.mem_Ico]; omega)
proof: (value) =>   exact ⟨i, j, h2, h3⟩
proof: (value) => · by_contra! h2
proof: (value) =>   obtain ⟨i, j, h3, h4⟩ := h1 (fun i : Fin v => (i.val : ℤ))
proof: (value) =>   exact h3 (Fin.ext (by omega))
---
  intro v1 h
  exact h.unique t
```

<!-- band-15-combinatorics/strategy.md:2893 -->
```lane
stage: 15.7
lane: force_box_at_least_k
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1 #2=s2
signature: theorem t : IsLeast {v : ℕ | ∀ f : Fin #1 → ℕ, ∑ i : Fin #1, f i = v → ∃ i : Fin #1, #2 ≤ f i} ?1 := by
proof: (value) => refine ⟨fun (f : Fin #1 → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩
proof: (value) => · by_contra! h3
proof: (value) =>   have h4 := Finset.sum_le_sum (fun (i : Fin #1) (_ : i ∈ Finset.univ) => Nat.le_of_lt_succ (h3 i))
proof: (value) =>   simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h4
proof: (value) =>   omega
proof: (value) => · by_contra! h3
proof: (value) =>   obtain ⟨i, h4⟩ := h2 (fun i : Fin #1 => min {= #2 - 1} (v - {= #2 - 1} * i.val)) (by interval_cases v <;> decide +kernel)
proof: (value) =>   omega
degenerate: n[0] == 1
---
  intro v1 h
  exact h.unique t
```

<!-- band-15-combinatorics/strategy.md:3033 -->
```lane
stage: 15.8
lane: complete_graph_edges
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : (⊤ : SimpleGraph (Fin #1)).edgeFinset.card = ?1 := by
proof: (value) => rw [SimpleGraph.card_edgeFinset_top_eq_card_choose_two, Fintype.card_fin]
proof: (value) => decide +kernel
degenerate: n[0] < 3
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:3128 -->
```lane
stage: 15.8
lane: tree_edges
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t (G : SimpleGraph (Fin #1)) [DecidableRel G.Adj] (h1 : G.IsTree) : G.edgeFinset.card = ?1 := by
proof: (value) => have h2 := h1.card_edgeFinset
proof: (value) => simp only [Fintype.card_fin] at h2
proof: (value) => omega
degenerate: n[0] < 3
---
  intro v1 h
  classical
  exact SimpleGraph.connected_top.exists_isTree_le.elim fun T h1 => (h T h1.2).symm.trans (t T h1.2)
```

<!-- band-15-combinatorics/strategy.md:3268 -->
```lane
stage: 15.8
lane: perfect_matchings
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : Nat.factorial #1 / (2 ^ (#1 / 2) * Nat.factorial (#1 / 2)) = ?1 := by
proof: (value) => decide +kernel
degenerate: n[0] == 2
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:3379 -->
```lane
stage: 15.9
lane: three_divisibility_sets
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search('of the', q) => #1=s4 #2=s5 #3=s1 #4=s2 #5=s3
bind: #1=s1 #2=s2 #3=s3 #4=s4 #5=s5
signature: theorem t : ((Finset.Icc #1 #2).filter (fun n : ℕ => #3 ∣ n ∨ #4 ∣ n ∨ #5 ∣ n)).card = ?1 := by
proof: (value) => decide +kernel
degenerate: search(r'to 0\b', q)
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:3531 -->
```lane
stage: 15.9
lane: derangements_inclusion_exclusion
tool: lean
kind: value
type: int
hole-type: ℕ
bind: #1=s1
signature: theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin #1) => ∀ i : Fin #1, σ i ≠ i)).card = ?1 := by
proof: (value) => have h1 : (derangements (Fin #1)).toFinset = Finset.univ.filter (fun σ : Equiv.Perm (Fin #1) => ∀ i : Fin #1, σ i ≠ i) := by
proof: (value) =>   ext
proof: (value) =>   simp [derangements]
proof: (value) => rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]
proof: (value) => decide +kernel
degenerate: n[0] < 2
---
  intro v1 h
  exact h.symm.trans t
```

<!-- band-15-combinatorics/strategy.md:3657 -->
```lane
stage: 15.9
lane: rook_forbidden_diagonal
tool: lean
kind: value
type: int
hole-type: ℤ
bind: search('on an', q) => #1=s4 #2=s1
bind: #1=s2 #2=s1
signature: theorem t : ∑ k ∈ Finset.range (#1 + 1), (-1 : ℤ) ^ k * (Nat.choose #1 k * Nat.factorial (#2 - k) : ℕ) = ?1 := by
proof: (value) => decide +kernel
degenerate: n[-1] == 0
---
  intro v1 h
  exact h.symm.trans t
```
