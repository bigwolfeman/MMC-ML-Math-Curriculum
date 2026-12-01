# Lean template lanes of 26.1 and 26.7 before the dN param kind (fixture)

The lane blocks below are the template lanes (`bind: ##1=p…`, `signature:`/`proof:`) of 26.1 and 26.7 that W-L2
replaced with op lanes on 2026-10-05 (maintainer ruling dN: a Lean op line takes a set the question lists as one `dN`
reference; `least_of_set`, `greatest_of_set` in `tool_records/ops/lean.py`), copied from HEAD 4e7a01c.
`lean_templates.family()` puts them in place of the op lanes for the builder, recipe and check tests. Do not edit:
a change here is a change to the reference, not to the corpus.

<!-- proof-machinery.md:2283 -->
```lane
stage: 26.1
lane: core
tool: lean
kind: value
type: int
hole-type: ℤ
bind: ##1=p1..
signature: theorem t : IsLeast ({##1} : Set ℤ) ?(1) := by
proof: (value) => constructor <;> simp [lowerBounds]
---
  intro v1 h
  exact h.unique t
```

<!-- proof-machinery.md:2569 -->
```lane
stage: 26.7
lane: core
tool: lean
kind: value
type: record
read: max(S)=$0 => $0
hole-type: ℕ
bind: search('^Show y0', q) => ##1=p2..
bind: ##1=p1..-1
signature: theorem t : IsGreatest ({##1} : Set ℕ) ?1 := by
proof: (value) => constructor <;> simp [upperBounds]
exclude: search('z=', q)
---
  intro v1 h
  exact h.unique t
```
