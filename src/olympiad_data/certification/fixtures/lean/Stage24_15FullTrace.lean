theorem stage24_15_full_trace (a b c : Nat) (h1 : a = b) (h2 : b = c) : a + 0 = c * 1 := by
  rw [Nat.add_zero, Nat.mul_one, h1, h2]
