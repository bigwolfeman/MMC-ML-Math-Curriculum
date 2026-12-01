theorem stage24_15_full_trace_false (a b c : Nat) (h1 : a = b) (h2 : b = c) : a + 0 = c * 2 := by
  rw [Nat.add_zero, h1, h2]
