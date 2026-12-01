"""Synthetic STYLE v2.2 lane blocks shared by the tool_records tests. CRT_LANE is\nthe 16.9 block of theorem-families.md (HEAD d231276) with its v2.2 keys\nwritten by hand: `type:`, `read:`, `bind:` and `proof:`."""

CRT_LANE = """stage: 16.9
lane: compatible_pair incompatible_pair
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
bind: #1=q2 #2=q1 #3=q4 #4=q3
signature: theorem t : (∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ↔ x % ?2 = ?1) ∧ ?1 < ?2 := by
verdict: no solution => theorem t : ∀ x : ℕ, x % #1 = #2 ∧ x % #3 = #4 ↔ False := by
refute: no solution => exact fun h => (h ?1).1 ((t.1 ?1).2 (by decide +kernel))
refute: (value) => rintro ⟨v1, v2, h1, h2⟩
refute: (value) => exact (t v1).1 ((h1 v1).2 (Nat.mod_eq_of_lt h2))
proof: (value) => constructor <;> omega
proof: no solution => intro x
proof: no solution => exact iff_false_intro (by omega)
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
  omega"""
Q = r"Analyze the non-coprime CRT system $x\equiv 6\pmod{10}$, $x\equiv 1\pmod{15}$."
