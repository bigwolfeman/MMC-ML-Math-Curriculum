# Lean template lanes of bands 65-66 before the transcriber read `\max e`, `\arg\max e` and `\{z : ...\}` (fixture)

The lane blocks below are the template lanes (`bind:`, `signature:`/`proof:`) of 65.1 reciprocal_min_gate, 65.2
finite_negative_max and finite_tie_argmax, 65.3 quadratic_vertex_interval_endpoint, 65.5 decreasing_endpoint_max and
increasing_endpoint_max, and 66.1 halfspace_membership_in and halfspace_membership_out, which W-TR replaced with op
lanes on 2026-10-06 (T-608: the transcriber reads the extremum atom, the set-builder, finite sets, closed intervals
and membership; `ops/lean_analysis.py`, `ops/lean_analysis_verdict.py`), copied from HEAD 2458b1b.
`lean_templates.family()` puts them in place of the op lanes for the builder, recipe and check tests. Do not edit:
a change here is a change to the reference, not to the corpus.

<!-- convex-sets-functions.md:523 -->
```lane
stage: 66.1
lane: halfspace_membership_in halfspace_membership_out
tool: lean
why-raw: in 42 of the 111 draws this lane emits (seeds 1-400) the question writes the halfspace as `D=\{z:ax+by\le c\}`: transcriber residue `set-brace`, so no op can take the inequality as a span, and number refs cannot carry the operator before the y term (the template's `@1=oN`). The lane moves to a `halfspace_margin` verdict op (ops/lean_analysis_verdict.py) when the transcriber reads a set-builder span (W-LA, 2026-10-01)
kind: value verdict
type: rational
hole-type: ℝ
bind: search('^Report', q) and search('(?:\\$|:)−?\\d+x[+−]\\d+y', q) => #8=s1 #9=s2 #1=s3 #2=q4 #3=s5 @1=o1 surface=1
bind: search('^For \\$D', q) and search('(?:\\$|:)−?\\d+x[+−]\\d+y', q) => #1=s1 #2=q2 #3=s3 #8=s4 #9=s5 @1=o2 surface=1
bind: search('^For the halfspace', q) and search('(?:\\$|:)−?\\d+x[+−]\\d+y', q) => #1=s1 #2=q2 #3=s3 #8=s4 #9=s5 @1=o1 surface=1
bind: search('^Report', q) and search('(?:\\$|:)−?\\d+x[+−]y\\\\le', q) => #8=s1 #9=s2 #1=s3 #3=s4 @1=o1 surface=2
bind: search('^For \\$D', q) and search('(?:\\$|:)−?\\d+x[+−]y\\\\le', q) => #1=s1 #3=s2 #8=s3 #9=s4 @1=o2 surface=2
bind: search('^For the halfspace', q) and search('(?:\\$|:)−?\\d+x[+−]y\\\\le', q) => #1=s1 #3=s2 #8=s3 #9=s4 @1=o1 surface=2
bind: search('^Report', q) and search('(?:\\$|:)x[+−]\\d+y', q) => #8=s1 #9=s2 #2=q3 #3=s4 @1=o1 surface=3
bind: search('^For \\$D', q) and search('(?:\\$|:)x[+−]\\d+y', q) => #2=q1 #3=s2 #8=s3 #9=s4 @1=o2 surface=3
bind: search('^For the halfspace', q) and search('(?:\\$|:)x[+−]\\d+y', q) => #2=q1 #3=s2 #8=s3 #9=s4 @1=o1 surface=3
bind: search('^Report', q) and search('(?:\\$|:)x[+−]y\\\\le', q) => #8=s1 #9=s2 #3=s3 @1=o1 surface=4
bind: search('^For \\$D', q) and search('(?:\\$|:)x[+−]y\\\\le', q) => #3=s1 #8=s2 #9=s3 @1=o2 surface=4
bind: search('^For the halfspace', q) and search('(?:\\$|:)x[+−]y\\\\le', q) => #3=s1 #8=s2 #9=s3 @1=o1 surface=4
bind: search('^Report', q) and search('(?:\\$|:)−x[+−]\\d+y', q) => #8=s1 #9=s2 #2=q3 #3=s4 @1=o1 surface=5
bind: search('^For \\$D', q) and search('(?:\\$|:)−x[+−]\\d+y', q) => #2=q1 #3=s2 #8=s3 #9=s4 @1=o2 surface=5
bind: search('^For the halfspace', q) and search('(?:\\$|:)−x[+−]\\d+y', q) => #2=q1 #3=s2 #8=s3 #9=s4 @1=o1 surface=5
bind: search('^Report', q) and search('(?:\\$|:)−x[+−]y\\\\le', q) => #8=s1 #9=s2 #3=s3 @1=o1 surface=6
bind: search('^For \\$D', q) and search('(?:\\$|:)−x[+−]y\\\\le', q) => #3=s1 #8=s2 #9=s3 @1=o2 surface=6
bind: search('^For the halfspace', q) and search('(?:\\$|:)−x[+−]y\\\\le', q) => #3=s1 #8=s2 #9=s3 @1=o1 surface=6
verdict: margin=$0, not in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (#1 * z.1 @1 #2 * z.2) = ?1 ∧ z ∉ {(x, y) : ℝ × ℝ | #1 * x @1 #2 * y ≤ #3} := by
verdict: margin=$0, not in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (#1 * z.1 @1 z.2) = ?1 ∧ z ∉ {(x, y) : ℝ × ℝ | #1 * x @1 y ≤ #3} := by
verdict: margin=$0, not in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (z.1 @1 #2 * z.2) = ?1 ∧ z ∉ {(x, y) : ℝ × ℝ | x @1 #2 * y ≤ #3} := by
verdict: margin=$0, not in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (z.1 @1 z.2) = ?1 ∧ z ∉ {(x, y) : ℝ × ℝ | x @1 y ≤ #3} := by
verdict: margin=$0, not in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (-z.1 @1 #2 * z.2) = ?1 ∧ z ∉ {(x, y) : ℝ × ℝ | -x @1 #2 * y ≤ #3} := by
verdict: margin=$0, not in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (-z.1 @1 z.2) = ?1 ∧ z ∉ {(x, y) : ℝ × ℝ | -x @1 y ≤ #3} := by
verdict: margin=$0, in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (#1 * z.1 @1 #2 * z.2) = ?1 ∧ z ∈ {(x, y) : ℝ × ℝ | #1 * x @1 #2 * y ≤ #3} := by
verdict: margin=$0, in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (#1 * z.1 @1 z.2) = ?1 ∧ z ∈ {(x, y) : ℝ × ℝ | #1 * x @1 y ≤ #3} := by
verdict: margin=$0, in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (z.1 @1 #2 * z.2) = ?1 ∧ z ∈ {(x, y) : ℝ × ℝ | x @1 #2 * y ≤ #3} := by
verdict: margin=$0, in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (z.1 @1 z.2) = ?1 ∧ z ∈ {(x, y) : ℝ × ℝ | x @1 y ≤ #3} := by
verdict: margin=$0, in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (-z.1 @1 #2 * z.2) = ?1 ∧ z ∈ {(x, y) : ℝ × ℝ | -x @1 #2 * y ≤ #3} := by
verdict: margin=$0, in D => theorem t (z : ℝ × ℝ) (h1 : z = (#8, #9)) : #3 - (-z.1 @1 z.2) = ?1 ∧ z ∈ {(x, y) : ℝ × ℝ | -x @1 y ≤ #3} := by
proof: margin=$0, not in D => subst h1
proof: margin=$0, not in D => norm_num
proof: margin=$0, in D => subst h1
proof: margin=$0, in D => norm_num
refute: margin=$0, in D => rintro ⟨v1, h2⟩
refute: margin=$0, in D => exact (t _ rfl).2 (h2 _ rfl).2
refute: margin=$0, not in D => rintro ⟨v1, h2⟩
refute: margin=$0, not in D => exact (h2 _ rfl).2 (t _ rfl).2
---
  intro v1 h
  exact (h _ rfl).1.symm.trans (t _ rfl).1
```

<!-- foundations-convex.md:617 -->
```lane
stage: 65.1
lane: reciprocal_min_gate
tool: lean
why-raw: in 37 of the 109 draws this lane emits (seeds 1-400) the question writes the objective as `\min(e)` or `\min e`, the minimum over a domain it states elsewhere: transcriber residue `extremum-over-domain`, so no op can take the function. The lane moves to `finite_min_punctured` (ops/lean_analysis.py) when the transcriber reads that span as the objective (needs/transcribe-extremum-objective.md; W-LA, 2026-10-01)
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
bind: search('^For', q) and search('x\\+', q) => #3=s1 #4=s2 #5=s3 #1=s4 #2=q5 surface=4
bind: search('^For', q) and search('x[−-]', q) => #3=s1 #4=s2 #5=s3 #1=s4 #2=q5 surface=5
bind: search('^For', q) => #3=s1 #4=s2 #5=s3 #1=s4 surface=6
bind: search('x\\+', q) => #1=s1 #2=q2 #3=s3 #4=s4 #5=s5 surface=1
bind: search('x[−-]', q) => #1=s1 #2=q2 #3=s3 #4=s4 #5=s5 surface=2
bind: #1=s1 #3=s2 #4=s3 #5=s4 surface=3
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => #1 / (x + #2)) (D : Set ℝ) (h2 : D = {#3, #4, #5}) : IsLeast (f '' (D \ {-#2})) ?(1) ∧ {x ∈ D \ {-#2} | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => #1 / (x - #2)) (D : Set ℝ) (h2 : D = {#3, #4, #5}) : IsLeast (f '' (D \ {#2})) ?(1) ∧ {x ∈ D \ {#2} | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => #1 / (x)) (D : Set ℝ) (h2 : D = {#3, #4, #5}) : IsLeast (f '' (D \ {0})) ?(1) ∧ {x ∈ D \ {0} | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = {#3, #4, #5}) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => #1 / (x + #2)) : IsLeast (f '' (D \ {-#2})) ?(1) ∧ {x ∈ D \ {-#2} | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = {#3, #4, #5}) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => #1 / (x - #2)) : IsLeast (f '' (D \ {#2})) ?(1) ∧ {x ∈ D \ {#2} | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = {#3, #4, #5}) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => #1 / (x)) : IsLeast (f '' (D \ {0})) ?(1) ∧ {x ∈ D \ {0} | f x = ?1} = ?2 := by
proof: (value)#1 => subst h1 h2
proof: (value)#1 => refine ⟨⟨⟨{= #1 / ?1 - #2}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#1 => · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
proof: (value)#1 => · ext x
proof: (value)#1 =>   constructor
proof: (value)#1 =>   · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
proof: (value)#1 =>   · rintro rfl
proof: (value)#1 =>     norm_num
proof: (value)#2 => subst h1 h2
proof: (value)#2 => refine ⟨⟨⟨{= #1 / ?1 + #2}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#2 => · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
proof: (value)#2 => · ext x
proof: (value)#2 =>   constructor
proof: (value)#2 =>   · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
proof: (value)#2 =>   · rintro rfl
proof: (value)#2 =>     norm_num
proof: (value)#3 => subst h1 h2
proof: (value)#3 => refine ⟨⟨⟨{= #1 / ?1}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#3 => · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
proof: (value)#3 => · ext x
proof: (value)#3 =>   constructor
proof: (value)#3 =>   · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
proof: (value)#3 =>   · rintro rfl
proof: (value)#3 =>     norm_num
proof: (value)#4 => subst h1 h2
proof: (value)#4 => refine ⟨⟨⟨{= #1 / ?1 - #2}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#4 => · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
proof: (value)#4 => · ext x
proof: (value)#4 =>   constructor
proof: (value)#4 =>   · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
proof: (value)#4 =>   · rintro rfl
proof: (value)#4 =>     norm_num
proof: (value)#5 => subst h1 h2
proof: (value)#5 => refine ⟨⟨⟨{= #1 / ?1 + #2}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#5 => · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
proof: (value)#5 => · ext x
proof: (value)#5 =>   constructor
proof: (value)#5 =>   · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
proof: (value)#5 =>   · rintro rfl
proof: (value)#5 =>     norm_num
proof: (value)#6 => subst h1 h2
proof: (value)#6 => refine ⟨⟨⟨{= #1 / ?1}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#6 => · rintro _ ⟨x, ⟨rfl | rfl | rfl, h3⟩, rfl⟩ <;> norm_num at *
proof: (value)#6 => · ext x
proof: (value)#6 =>   constructor
proof: (value)#6 =>   · rintro ⟨⟨rfl | rfl | rfl, h4⟩, h5⟩ <;> norm_num at *
proof: (value)#6 =>   · rintro rfl
proof: (value)#6 =>     norm_num
---
  intro v1 v2 h
  obtain rfl := (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1
  exact ⟨rfl, (h _ rfl _ rfl).2.symm.trans (t _ rfl _ rfl).2⟩
```

<!-- foundations-convex.md:816 -->
```lane
stage: 65.2
lane: finite_negative_max
tool: lean
why-raw: in 36 of the 94 draws this lane emits (seeds 1-400) the question writes the objective as `\max(e)` or `\max e`, the maximum over a domain it states elsewhere: transcriber residue `extremum-over-domain`, so no op can take the function. The lane moves to `finite_max` (ops/lean_analysis.py) when the transcriber reads that span as the objective (needs/transcribe-extremum-objective.md; W-LA, 2026-10-01)
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
bind: search('^Over', q) => #2=s1 #3=s2 #4=s3 #1=q5 surface=2
bind: #1=q2 #2=s3 #3=s4 #4=s5 surface=1
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -x ^ 2 - #1) (D : Set ℝ) (h2 : D = {#2, #3, #4}) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = {#2, #3, #4}) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => -x ^ 2 - #1) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
proof: (value) => subst h1 h2
proof: (value) => refine ⟨⟨⟨{= #2 if -#2 ** 2 - #1 == ?1 else #3 if -#3 ** 2 - #1 == ?1 else #4}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value) => · rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num
proof: (value) => · ext x
proof: (value) =>   constructor
proof: (value) =>   · rintro ⟨rfl | rfl | rfl, h3⟩ <;> norm_num at *
proof: (value) =>   · rintro rfl
proof: (value) =>     norm_num
---
  intro v1 v2 h
  obtain rfl := (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1
  exact ⟨rfl, (h _ rfl _ rfl).2.symm.trans (t _ rfl _ rfl).2⟩
```

<!-- foundations-convex.md:1083 -->
```lane
stage: 65.2
lane: finite_tie_argmax
tool: lean
why-raw: in 33 of the 100 draws this lane emits (seeds 1-400) the question writes the objective as `\arg\max e`: transcriber residue `unknown-command` (`\arg`), so no op can take the function. The lane moves to `finite_max_tie` (ops/lean_analysis.py) when the transcriber reads that span as the objective (needs/transcribe-extremum-objective.md; W-LA, 2026-10-01)
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
bind: search('^Over', q) => #2=s1 #3=s2 #4=s3 surface=2
bind: #2=s2 #3=s3 #4=s4 surface=1
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2) (D : Set ℝ) (h2 : D = {#2, #3, #4}) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = {#2, #3, #4}) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x ^ 2) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
proof: (value) => subst h1 h2
proof: (value) => refine ⟨⟨⟨{= max(#2, #3, #4)}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value) => · rintro _ ⟨x, rfl | rfl | rfl, rfl⟩ <;> norm_num
proof: (value) => · ext x
proof: (value) =>   constructor
proof: (value) =>   · rintro ⟨rfl | rfl | rfl, h3⟩ <;> norm_num at *
proof: (value) =>   · rintro (rfl | rfl) <;> norm_num
---
  intro v1 v2 h
  obtain rfl := (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1
  exact ⟨rfl, (h _ rfl _ rfl).2.symm.trans (t _ rfl _ rfl).2⟩
```

<!-- foundations-convex.md:1456 -->
```lane
stage: 65.3
lane: quadratic_vertex_interval_endpoint
tool: lean
why-raw: in 27 of the 72 draws this lane emits (seeds 1-400) the question writes the objective as `\max(e)` or `\max e`, the maximum over a domain it states elsewhere: transcriber residue `extremum-over-domain`, so no op can take the function. The lane moves to `quadratic_min_icc/quadratic_max_icc` (ops/lean_analysis.py) when the transcriber reads that span as the objective (needs/transcribe-extremum-objective.md; W-LA, 2026-10-01)
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
bind: search('^For', q) and search('\\(x[+−-]', q) and search('[Mm]ax', q) => #3=s1 #4=s2 #1=q3 #9=c3 #2=q5 #8=c5 @1=o1 @2=o3 surface=4
bind: search('=', q) and search('\\(x[+−-]', q) and search('[Mm]ax', q) => #1=q1 #9=c1 #2=q3 #8=c3 #3=s4 #4=s5 @1=o2 @2=o4 surface=2
bind: search('\\(x[+−-]', q) and search('[Mm]ax', q) => #1=q1 #9=c1 #2=q3 #8=c3 #3=s4 #4=s5 @1=o1 @2=o3 surface=2
bind: search('^For', q) and search('\\(x[+−-]', q) and not search('[Mm]ax', q) => #3=s1 #4=s2 #1=q3 #9=c3 #2=q5 #8=c5 @1=o1 @2=o3 surface=3
bind: search('=', q) and search('\\(x[+−-]', q) and not search('[Mm]ax', q) => #1=q1 #9=c1 #2=q3 #8=c3 #3=s4 #4=s5 @1=o2 @2=o4 surface=1
bind: search('\\(x[+−-]', q) and not search('[Mm]ax', q) => #1=q1 #9=c1 #2=q3 #8=c3 #3=s4 #4=s5 @1=o1 @2=o3 surface=1
bind: search('^For', q) and not search('\\(x[+−-]', q) and search('[Mm]ax', q) => #3=s1 #4=s2 #2=q4 #8=c4 @2=o2 surface=8
bind: search('=', q) and not search('\\(x[+−-]', q) and search('[Mm]ax', q) => #2=q2 #8=c2 #3=s3 #4=s4 @2=o3 surface=6
bind: not search('\\(x[+−-]', q) and search('[Mm]ax', q) => #2=q2 #8=c2 #3=s3 #4=s4 @2=o2 surface=6
bind: search('^For', q) and not search('\\(x[+−-]', q) and not search('[Mm]ax', q) => #3=s1 #4=s2 #2=q4 #8=c4 @2=o2 surface=7
bind: search('=', q) and not search('\\(x[+−-]', q) and not search('[Mm]ax', q) => #2=q2 #8=c2 #3=s3 #4=s4 @2=o3 surface=5
bind: #2=q2 #8=c2 #3=s3 #4=s4 @2=o2 surface=5
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x @1 #1) ^ 2 @2 #2) (D : Set ℝ) (h2 : D = Set.Icc #(3) #(4)) : IsLeast (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => (x @1 #1) ^ 2 @2 #2) (D : Set ℝ) (h2 : D = Set.Icc #(3) #(4)) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(3) #(4)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => (x @1 #1) ^ 2 @2 #2) : IsLeast (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(3) #(4)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => (x @1 #1) ^ 2 @2 #2) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 @2 #2) (D : Set ℝ) (h2 : D = Set.Icc #(3) #(4)) : IsLeast (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x ^ 2 @2 #2) (D : Set ℝ) (h2 : D = Set.Icc #(3) #(4)) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(3) #(4)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x ^ 2 @2 #2) : IsLeast (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(3) #(4)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x ^ 2 @2 #2) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
proof: (value)#1 => subst h1 h2
proof: (value)#1 => refine ⟨⟨⟨{= #3 if (#3 + #9) ** 2 + #8 == ?1 else #4}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#1 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#1 =>   nlinarith
proof: (value)#1 => · ext x
proof: (value)#1 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#1 =>   constructor
proof: (value)#1 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#1 =>     nlinarith
proof: (value)#1 =>   · rintro rfl
proof: (value)#1 =>     norm_num
proof: (value)#2 => subst h1 h2
proof: (value)#2 => refine ⟨⟨⟨{= #3 if (#3 + #9) ** 2 + #8 == ?1 else #4}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#2 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#2 =>   nlinarith
proof: (value)#2 => · ext x
proof: (value)#2 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#2 =>   constructor
proof: (value)#2 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#2 =>     nlinarith
proof: (value)#2 =>   · rintro rfl
proof: (value)#2 =>     norm_num
proof: (value)#3 => subst h1 h2
proof: (value)#3 => refine ⟨⟨⟨{= #3 if (#3 + #9) ** 2 + #8 == ?1 else #4}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#3 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#3 =>   nlinarith
proof: (value)#3 => · ext x
proof: (value)#3 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#3 =>   constructor
proof: (value)#3 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#3 =>     nlinarith
proof: (value)#3 =>   · rintro rfl
proof: (value)#3 =>     norm_num
proof: (value)#4 => subst h1 h2
proof: (value)#4 => refine ⟨⟨⟨{= #3 if (#3 + #9) ** 2 + #8 == ?1 else #4}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#4 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#4 =>   nlinarith
proof: (value)#4 => · ext x
proof: (value)#4 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#4 =>   constructor
proof: (value)#4 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#4 =>     nlinarith
proof: (value)#4 =>   · rintro rfl
proof: (value)#4 =>     norm_num
proof: (value)#5 => subst h1 h2
proof: (value)#5 => refine ⟨⟨⟨{= #3 if #3 ** 2 + #8 == ?1 else #4}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#5 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#5 =>   nlinarith
proof: (value)#5 => · ext x
proof: (value)#5 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#5 =>   constructor
proof: (value)#5 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#5 =>     nlinarith
proof: (value)#5 =>   · rintro rfl
proof: (value)#5 =>     norm_num
proof: (value)#6 => subst h1 h2
proof: (value)#6 => refine ⟨⟨⟨{= #3 if #3 ** 2 + #8 == ?1 else #4}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#6 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#6 =>   nlinarith
proof: (value)#6 => · ext x
proof: (value)#6 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#6 =>   constructor
proof: (value)#6 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#6 =>     nlinarith
proof: (value)#6 =>   · rintro rfl
proof: (value)#6 =>     norm_num
proof: (value)#7 => subst h1 h2
proof: (value)#7 => refine ⟨⟨⟨{= #3 if #3 ** 2 + #8 == ?1 else #4}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#7 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#7 =>   nlinarith
proof: (value)#7 => · ext x
proof: (value)#7 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#7 =>   constructor
proof: (value)#7 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#7 =>     nlinarith
proof: (value)#7 =>   · rintro rfl
proof: (value)#7 =>     norm_num
proof: (value)#8 => subst h1 h2
proof: (value)#8 => refine ⟨⟨⟨{= #3 if #3 ** 2 + #8 == ?1 else #4}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#8 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#8 =>   nlinarith
proof: (value)#8 => · ext x
proof: (value)#8 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#8 =>   constructor
proof: (value)#8 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#8 =>     nlinarith
proof: (value)#8 =>   · rintro rfl
proof: (value)#8 =>     norm_num
---
  intro v1 v2 h
  obtain rfl := (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1
  exact ⟨rfl, (h _ rfl _ rfl).2.symm.trans (t _ rfl _ rfl).2⟩
```

<!-- foundations-convex.md:2182 -->
```lane
stage: 65.5
lane: decreasing_endpoint_max increasing_endpoint_max
tool: lean
why-raw: in 71 of the 209 draws this lane emits (seeds 1-400) the question writes the objective as `\max(e)` or `\max e`, the maximum over a domain it states elsewhere: transcriber residue `extremum-over-domain`, so no op can take the function. The lane moves to `linear_max_icc` (ops/lean_analysis.py) when the transcriber reads that span as the objective (needs/transcribe-extremum-objective.md; W-LA, 2026-10-01)
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
bind: search('^For', q) and search('\\dx[+−]', q) => #8=s1 #9=s2 #1=s3 #2=q4 @1=o1 surface=1
bind: search('^For', q) and search('\\dx[$)]', q) => #8=s1 #9=s2 #1=s3 surface=2
bind: search('^For', q) and search('(=|\\$|max\\()x[+−]', q) => #8=s1 #9=s2 #2=q3 @1=o1 surface=3
bind: search('^For', q) and search('(=|\\$|max\\()−x[+−]', q) => #8=s1 #9=s2 #2=q3 @1=o1 surface=4
bind: search('^For', q) and search('(=|\\$|max\\()x[$)]', q) => #8=s1 #9=s2 surface=5
bind: search('^For', q) and search('(=|\\$|max\\()−x[$)]', q) => #8=s1 #9=s2 surface=6
bind: search('=', q) and search('\\dx[+−]', q) => #1=s1 #2=q2 #8=s3 #9=s4 @1=o2 surface=7
bind: not search('=', q) and search('\\dx[+−]', q) => #1=s1 #2=q2 #8=s3 #9=s4 @1=o1 surface=7
bind: search('=', q) and search('\\dx[$)]', q) => #1=s1 #8=s2 #9=s3 surface=8
bind: not search('=', q) and search('\\dx[$)]', q) => #1=s1 #8=s2 #9=s3 surface=8
bind: search('=', q) and search('(=|\\$|max\\()x[+−]', q) => #2=q1 #8=s2 #9=s3 @1=o2 surface=9
bind: not search('=', q) and search('(=|\\$|max\\()x[+−]', q) => #2=q1 #8=s2 #9=s3 @1=o1 surface=9
bind: search('=', q) and search('(=|\\$|max\\()−x[+−]', q) => #2=q1 #8=s2 #9=s3 @1=o2 surface=10
bind: not search('=', q) and search('(=|\\$|max\\()−x[+−]', q) => #2=q1 #8=s2 #9=s3 @1=o1 surface=10
bind: search('=', q) and search('(=|\\$|max\\()x[$)]', q) => #8=s1 #9=s2 surface=11
bind: not search('=', q) and search('(=|\\$|max\\()x[$)]', q) => #8=s1 #9=s2 surface=11
bind: search('=', q) and search('(=|\\$|max\\()−x[$)]', q) => #8=s1 #9=s2 surface=12
bind: #8=s1 #9=s2 surface=12
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(8) #(9)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => #1 * x @1 #2) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(8) #(9)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => #1 * x) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(8) #(9)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x @1 #2) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(8) #(9)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => -x @1 #2) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(8) #(9)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (D : Set ℝ) (h1 : D = Set.Icc #(8) #(9)) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => -x) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => #1 * x @1 #2) (D : Set ℝ) (h2 : D = Set.Icc #(8) #(9)) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => #1 * x) (D : Set ℝ) (h2 : D = Set.Icc #(8) #(9)) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x @1 #2) (D : Set ℝ) (h2 : D = Set.Icc #(8) #(9)) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -x @1 #2) (D : Set ℝ) (h2 : D = Set.Icc #(8) #(9)) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => x) (D : Set ℝ) (h2 : D = Set.Icc #(8) #(9)) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
signature: theorem t (f : ℝ → ℝ) (h1 : f = fun x : ℝ => -x) (D : Set ℝ) (h2 : D = Set.Icc #(8) #(9)) : IsGreatest (f '' D) ?(1) ∧ {x ∈ D | f x = ?1} = ?2 := by
proof: (value)#1 => subst h1 h2
proof: (value)#1 => refine ⟨⟨⟨{= #8 if #1 < 0 else #9}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#1 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#1 =>   linarith
proof: (value)#1 => · ext x
proof: (value)#1 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#1 =>   constructor
proof: (value)#1 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#1 =>     linarith
proof: (value)#1 =>   · rintro rfl
proof: (value)#1 =>     norm_num
proof: (value)#2 => subst h1 h2
proof: (value)#2 => refine ⟨⟨⟨{= #8 if #1 < 0 else #9}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#2 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#2 =>   linarith
proof: (value)#2 => · ext x
proof: (value)#2 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#2 =>   constructor
proof: (value)#2 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#2 =>     linarith
proof: (value)#2 =>   · rintro rfl
proof: (value)#2 =>     norm_num
proof: (value)#3 => subst h1 h2
proof: (value)#3 => refine ⟨⟨⟨#9, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#3 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#3 =>   linarith
proof: (value)#3 => · ext x
proof: (value)#3 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#3 =>   constructor
proof: (value)#3 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#3 =>     linarith
proof: (value)#3 =>   · rintro rfl
proof: (value)#3 =>     norm_num
proof: (value)#4 => subst h1 h2
proof: (value)#4 => refine ⟨⟨⟨#8, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#4 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#4 =>   linarith
proof: (value)#4 => · ext x
proof: (value)#4 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#4 =>   constructor
proof: (value)#4 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#4 =>     linarith
proof: (value)#4 =>   · rintro rfl
proof: (value)#4 =>     norm_num
proof: (value)#5 => subst h1 h2
proof: (value)#5 => refine ⟨⟨⟨#9, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#5 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#5 =>   linarith
proof: (value)#5 => · ext x
proof: (value)#5 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#5 =>   constructor
proof: (value)#5 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#5 =>     linarith
proof: (value)#5 =>   · rintro rfl
proof: (value)#5 =>     norm_num
proof: (value)#6 => subst h1 h2
proof: (value)#6 => refine ⟨⟨⟨#8, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#6 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#6 =>   linarith
proof: (value)#6 => · ext x
proof: (value)#6 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#6 =>   constructor
proof: (value)#6 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#6 =>     linarith
proof: (value)#6 =>   · rintro rfl
proof: (value)#6 =>     norm_num
proof: (value)#7 => subst h1 h2
proof: (value)#7 => refine ⟨⟨⟨{= #8 if #1 < 0 else #9}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#7 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#7 =>   linarith
proof: (value)#7 => · ext x
proof: (value)#7 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#7 =>   constructor
proof: (value)#7 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#7 =>     linarith
proof: (value)#7 =>   · rintro rfl
proof: (value)#7 =>     norm_num
proof: (value)#8 => subst h1 h2
proof: (value)#8 => refine ⟨⟨⟨{= #8 if #1 < 0 else #9}, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#8 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#8 =>   linarith
proof: (value)#8 => · ext x
proof: (value)#8 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#8 =>   constructor
proof: (value)#8 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#8 =>     linarith
proof: (value)#8 =>   · rintro rfl
proof: (value)#8 =>     norm_num
proof: (value)#9 => subst h1 h2
proof: (value)#9 => refine ⟨⟨⟨#9, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#9 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#9 =>   linarith
proof: (value)#9 => · ext x
proof: (value)#9 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#9 =>   constructor
proof: (value)#9 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#9 =>     linarith
proof: (value)#9 =>   · rintro rfl
proof: (value)#9 =>     norm_num
proof: (value)#10 => subst h1 h2
proof: (value)#10 => refine ⟨⟨⟨#8, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#10 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#10 =>   linarith
proof: (value)#10 => · ext x
proof: (value)#10 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#10 =>   constructor
proof: (value)#10 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#10 =>     linarith
proof: (value)#10 =>   · rintro rfl
proof: (value)#10 =>     norm_num
proof: (value)#11 => subst h1 h2
proof: (value)#11 => refine ⟨⟨⟨#9, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#11 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#11 =>   linarith
proof: (value)#11 => · ext x
proof: (value)#11 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#11 =>   constructor
proof: (value)#11 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#11 =>     linarith
proof: (value)#11 =>   · rintro rfl
proof: (value)#11 =>     norm_num
proof: (value)#12 => subst h1 h2
proof: (value)#12 => refine ⟨⟨⟨#8, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
proof: (value)#12 => · rintro _ ⟨x, ⟨h3, h4⟩, rfl⟩
proof: (value)#12 =>   linarith
proof: (value)#12 => · ext x
proof: (value)#12 =>   simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
proof: (value)#12 =>   constructor
proof: (value)#12 =>   · rintro ⟨⟨h5, h6⟩, h7⟩
proof: (value)#12 =>     linarith
proof: (value)#12 =>   · rintro rfl
proof: (value)#12 =>     norm_num
---
  intro v1 v2 h
  obtain rfl := (h _ rfl _ rfl).1.unique (t _ rfl _ rfl).1
  exact ⟨rfl, (h _ rfl _ rfl).2.symm.trans (t _ rfl _ rfl).2⟩
```
