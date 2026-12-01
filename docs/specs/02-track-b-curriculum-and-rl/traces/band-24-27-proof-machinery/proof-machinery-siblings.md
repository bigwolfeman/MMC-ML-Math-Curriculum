# Trace family: proof_machinery.beside_siblings

Status: new sibling family, written to [STYLE.md](../STYLE.md) v2.1 (2026-09-26); the lint result is in §11.

Lean op lanes (Spec 03 T-606, S3-LQ and W-VD, 2026-10-01): every value and claim lane block below states `op:` lines (`tool_records/ops/lean.py`), and so do the three 27.16 verdict lanes (W-VD: `tool_records/ops/lean_proof.py`; each op decides the label from the question's numbers). Their records are the template lane's, except the F-11 fix (lean-recipes.md §4) of `incidence_on_circle` and `incidence_midpoint`: the negative verdict is `x ≠ y`, not `¬ x = y`, and the answer weight of both verdicts sits on the `=` / `≠`. A proof quoted in the prose below describes the template the op lane replaced.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: SIB-BESIDE-P2. Date: 2026-09-26.

This family holds the corrected siblings of five `beside` lanes of bands 24-27
(maintainer ruling R1: the old stages are not edited). Each meets one requirement of
[proof-machinery.md §8](proof-machinery.md#8-beside-stage-requirements), and its
lane block starts from that file's beside exemplar in §5, now emitted by a
generator (`generators/beside_siblings/proof_machinery_24_27.py`).

## 1. Substages covered

| id | name | generator | beside_of | requirement | lanes |
|---|---|---|---|---|---|
| 24.16 | Triangle Area2 Nondegeneracy | `triangle_area2_24_16` | 24.12 | proof-machinery.md §8 B-3: the question states A | `triangle_area2` |
| 25.16 | Least Composite Witness | `least_composite_witness_25_16` | 25.5 | proof-machinery.md §8 B-5: the question fixes the witness (the least n) | `least_composite_witness` |
| 26.15 | Smallest Prime Factor Descent | `smallest_prime_factor_26_15` | 26.14 | proof-machinery.md §8 B-9: the question does not state the factor | `smallest_prime_factor` |
| 26.16 | Integer Roots by Vieta | `vieta_integer_roots_26_16` | 26.11 | proof-machinery.md §8 B-7: the question gives the quadratic and asks for its roots | `vieta_integer_roots` |
| 26.18 | Vieta Root Flip | `vieta_root_flip_26_18` | 26.12 | proof-machinery.md §8 B-8: the question names the new pair's order; wide instances (H4) | `vieta_root_flip` |
| 27.16 | Incidence Verdicts | `incidence_verdicts_27_16` | 27.2 | proof-machinery.md §8 B-30, B-31, B-32: one question per relation, both verdicts drawn | `incidence_on_circle`, `incidence_foot`, `incidence_midpoint` |

No two lanes share a question template, so no template group mixes lanes.

```coverage
module: beside_siblings/proof_machinery_24_27.py
stage | lane | tool | status | note
24.16 | triangle_area2 | lean | record | value, the absolute determinant with det ≠ 0; every draw is nondegenerate by construction
25.16 | least_composite_witness | lean | record | value, `IsLeast`; the witness is drawn uniformly from 1..6 (§6)
25.16 | least_composite_witness | python | record | dual lane (W-API2, maintainer ruling 6): `least_nonprime_witness(m1)`; 400 draws, 6 answers, 352 instances, modal 20%
26.15 | smallest_prime_factor | lean | record | value, `Nat.minFac N = v ∧ v < N`
26.15 | smallest_prime_factor | python | record | dual lane (W-API2, maintainer ruling 6): `smallest_prime_factor(n1)`; 400 draws, 15 answers, 294 instances, modal 8%
26.16 | vieta_integer_roots | lean | record | value, the set of integer roots (STYLE §5.6 all solutions)
26.18 | vieta_root_flip | lean | record | value, the set of pairs (b, a') that the flip can give is `{(b, a')}`
27.16 | incidence_on_circle | lean | record | verdict table P / ¬ P
27.16 | incidence_foot | lean | record | verdict table P / ¬ P; the binders carry only defining hypotheses
27.16 | incidence_midpoint | lean | record | verdict table P / ¬ P
```

## 2. Tool

`lean` for every lane (bands 9-30, STYLE.md §6.1). Each value lane pins its
hole in a §5.4 form (`e = v` with `e` closed, or `IsLeast`), and its
uniqueness theorem `u` is in the lane block. Each verdict lane's table is
`P` / `¬ P`, so the record's own proof refutes the other label.

## 3. Current DSL record

Verbatim from `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds 1 --payload`
(cert_payload lines omitted), SmolLM2 token counts as printed.

24.16, seed 1 (tokens 232  answer '117'):

```text
Compute the nondegeneracy value area2=|det(B−A, C−A)| of the triangle with A=(9, −7), B=(−1, −6), C=(6, 5).
<|S|>
<|0|> given: A=(9, −7), B=(−1, −6), C=(6, 5)
<|1|> goal: area2=|det(B−A,C−A)|
<|2|> route: shoelace_det
<|3|> eval: B−A=(−1−9, −6−(−7))=(−10, 1)
<|4|> eval: C−A=(6−9, 5−(−7))=(−3, 12)
<|5|> eval: det=(−10)·12−1·(−3)=−117
<|6|> eval: |−117|=117
<|7|> check: 117≠0 → nondegenerate ✓
<|8|> answer: 117
<|/S|>
<|A|>
117
<|/A|>
```

25.16, seed 1 (tokens 293  answer '5'):

```text
What is the smallest natural n such that $n^2+7n+149$ is not prime?
<|S|>
<|0|> given: f(n)=n²+7·n+149, n∈ℕ
<|1|> goal: min{n : f(n)∉ℙ}
<|2|> route: least_counterexample
<|3|> eval: f(0)=0²+7·0+149=149 ∈ ℙ
<|4|> eval: f(1)=1²+7·1+149=157 ∈ ℙ
<|5|> eval: f(2)=2²+7·2+149=167 ∈ ℙ
<|6|> eval: f(3)=3²+7·3+149=179 ∈ ℙ
<|7|> eval: f(4)=4²+7·4+149=193 ∈ ℙ
<|8|> eval: f(5)=5²+7·5+149=209=11·19
<|9|> check: f(5)=11·19 ∉ ℙ, f(n)∈ℙ ∀n<5 → n=5 ✓
<|0|> answer: 5
<|/S|>
<|A|>
5
<|/A|>
```

26.15, seed 1 (tokens 316  answer '29'):

```text
Descend from the composite 1,711 to its smallest prime factor: which prime is it?
<|S|>
<|0|> given: N=1,711
<|1|> goal: min{p∈ℙ : p∣N}
<|2|> route: trial_division
<|3|> eval: 1,711 \bmod 2=1≠0
<|4|> eval: 1,711 \bmod 3=1≠0
<|5|> eval: 1,711 \bmod 5=1≠0
<|6|> eval: 1,711 \bmod 7=3≠0
<|7|> eval: 1,711 \bmod 11=6≠0
<|8|> eval: 1,711 \bmod 13=8≠0
<|9|> eval: 1,711 \bmod 17=11≠0
<|0|> eval: 1,711 \bmod 19=1≠0
<|1|> eval: 1,711 \bmod 23=9≠0
<|2|> eval: 1,711=29·59 → 29∣1,711
<|3|> check: 29∣1,711, no prime <29 divides → 29 ✓
<|4|> answer: 29
<|/S|>
<|A|>
29
<|/A|>
```

26.16, seed 1 (tokens 258  answer '{38, 56}'):

```text
Use Vieta's formulas to find the set of integer roots of $x^2-94x+2,128=0$.
<|S|>
<|0|> given: x²−94x+2,128=0
<|1|> goal: {x∈ℤ : x²−94x+2,128=0}
<|2|> route: vieta
<|3|> eval: r₁+r₂=94, r₁·r₂=2,128
<|4|> eval: Δ=94²−4·2,128=8,836−8,512=324
<|5|> eval: √324=18
<|6|> eval: r=(94±18)÷2 → r₁=(94−18)÷2=38, r₂=(94+18)÷2=56
<|7|> check: 38+56=94, 38·56=2,128 ✓
<|8|> answer: {38, 56}
<|/S|>
<|A|>
{38, 56}
<|/A|>
```

26.18, seed 1 (tokens 255  answer '(10, 1)'):

```text
(a, b)=(29, 10) solves $a^2+b^2-3ab=71$. The quadratic in a has a second root a'. What is the pair (b, a')?
<|S|>
<|0|> given: a²+b²−3·a·b=71; (a,b)=(29,10)
<|1|> goal: (b,a'): a'≠29, a'²+b²−3·a'·b=71
<|2|> route: vieta_jump
<|3|> rw: a²−3·10·a+(10²−71)=0
<|4|> eval: a+a'=3·10=30
<|5|> eval: a'=30−29=1
<|6|> check: 29·1=29=10²−71=29 ✓
<|7|> eval: a+b=29+10=39 → b+a'=10+1=11
<|8|> answer: (10, 1)
<|/S|>
<|A|>
(10, 1)
<|/A|>
```

27.16, seed 1 (tokens 183  answer '¬on_circle(P, O)'):

```text
Is the point P=[−13, 5] on the circle with center O=[−7, −1] and squared radius r²=85?
<|S|>
<|0|> given: O=[−7, −1], r²=85, P=[−13, 5]
<|1|> goal: |PO|²=r²?
<|2|> route: distance_formula
<|3|> eval: P−O=[−13−(−7), 5−(−1)]=[−6, 6]
<|4|> eval: |PO|²=(−6)²+6²=36+36=72
<|5|> check: 72≠85 → off ✓
<|6|> answer: ¬on_circle(P, O)
<|/S|>
<|A|>
¬on_circle(P, O)
<|/A|>
```

## 4. Instance and IR

- 24.16: `A, B, C : ℤ²` drawn in [−9, 9]², redrawn until `det := (B−A)×(C−A) ≠ 0`; `ans := |det|`; `answer_type` int.
- 25.16: `b ∈ {1, 3, …, 49}`, `k` an odd prime below 5,000, `f(n) := n² + b·n + k`; `ans := min {n : f(n) ∉ ℙ}`. The generator draws `w` uniformly from 1..6, then `(b, k)` uniformly among the pairs whose least witness is `w`; answer_type int.
- 26.15: `N := p·q`, `p` uniform over the primes up to 47, `p ≤ q ≤ 211` with no prime factor below `p`; `ans := p`; answer_type int.
- 26.16: roots `2 ≤ r₁ < r₂ ≤ 60`; the question states `x² − s·x + p = 0` with `s := r₁ + r₂`, `p := r₁·r₂`; `ans := {r₁, r₂}`; answer_type set.
- 26.18: `2 ≤ k ≤ 9`, `2 ≤ b ≤ 30`, `0 ≤ a' < b`, `a := k·b − a'`, `c := a'² + b² − k·a'·b`; the question states (a, b), k, c; `ans := (b, a')`; answer_type tuple. 26.12's equation (a² + b²)/(ab + 1) = k is the case c = k; its solutions lie on a few Vieta chains, so the sibling keeps the root-flip step and widens the family.
- 27.16: on_circle `O ∈ [−9, 9]²`, `P := O + (dx, dy)`, `r²` equal to `|PO|²` on half the draws, else a nearby value or another sum of two squares; foot `A`, `B := A + d`, `F := A + k·d`, `Q := F + n·rot(d)`, and on the negative half either `Q` gets a component along `d` (not perpendicular) or `F` moves off the line (still perpendicular); midpoint `A`, `B` of one parity, `M` the midpoint or a shift of it. answer_type label.
- The data is on `cert_payload` (`instance`, `branch` and the fields above). The oracle `certification/oracles/beside_families_p2.py` recomputes each answer with its own code and binds the trace's `check:` line (C2).

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from a
real draw of the new stage (`source: sampler`). For each lane: one record per
outcome, and the record with the longest body over seeds 1-400 (STYLE §9); for
26.15 and 25.16 also the draw with the largest kernel work (the largest N; the
largest k with witness 6).

### 5.1 24.16 (value)

```lane
stage: 24.16
lane: triangle_area2
tool: lean
kind: value
type: int
hole-type: ℝ
op: triangle_area2(n1, n2, n3, n4, n5, n6)
```

```record
stage: 24.16
lane: triangle_area2
seed: 1
source: sampler
tool: lean
kind: value
tokens: 230
---
Compute the nondegeneracy value area2=|det(B−A, C−A)| of the triangle with A=(9, −7), B=(−1, −6), C=(6, 5).
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[9, -7]) (h2 : B = !₂[-1, -6]) (h3 : C = !₂[6, 5]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 117 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>117<|/A|><|endoftext|>
```

```record
stage: 24.16
lane: triangle_area2
seed: 42
source: sampler
tool: lean
kind: value
tokens: 229
---
For A=(−9, −1), B=(−2, −2), C=(−5, −6), compute area2=|det(B−A, C−A)|, twice the area of triangle ABC.
<|tool|>lean
import Mathlib
theorem t (A B C : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-9, -1]) (h2 : B = !₂[-2, -2]) (h3 : C = !₂[-5, -6]) : |(B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0)| = 31 ∧ (B 0 - A 0) * (C 1 - A 1) - (B 1 - A 1) * (C 0 - A 0) ≠ 0 := by
  subst h1 h2 h3
  norm_num
<|/tool|>
<|A|>31<|/A|><|endoftext|>
```

### 5.2 25.16 (value)

```lane
stage: 25.16
lane: least_composite_witness
tool: lean
kind: value
type: int
hole-type: ℕ
op: least_not_prime(m1)
```

```record
stage: 25.16
lane: least_composite_witness
seed: 1
source: sampler
tool: lean
kind: value
tokens: 134
---
What is the smallest natural n such that $n^2+7n+149$ is not prime?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + 7 * n + 149)} 5 := by
  constructor
  · norm_num
  · intro n h1
    by_contra h2
    rw [not_le] at h2
    interval_cases n
    all_goals exact absurd h1 (by norm_num)
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 25.16
lane: least_composite_witness
seed: 7
source: sampler
tool: lean
kind: value
tokens: 138
---
Find the least natural number n for which $n^2+29n+1,163$ is composite.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + 29 * n + 1163)} 2 := by
  constructor
  · norm_num
  · intro n h1
    by_contra h2
    rw [not_le] at h2
    interval_cases n
    all_goals exact absurd h1 (by norm_num)
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 25.16
lane: least_composite_witness
seed: 23
source: sampler
tool: lean
kind: value
tokens: 133
---
What is the smallest natural n such that $n^2+n+2,377$ is not prime?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + n + 2377)} 1 := by
  constructor
  · norm_num
  · intro n h1
    by_contra h2
    rw [not_le] at h2
    interval_cases n
    all_goals exact absurd h1 (by norm_num)
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 25.16
lane: least_composite_witness
seed: 90
source: sampler
tool: lean
kind: value
tokens: 140
---
Refute "$n^2+5n+563$ is prime for all natural n" by the least counterexample n.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {n : ℕ | ¬ Nat.Prime (n ^ 2 + 5 * n + 563)} 6 := by
  constructor
  · norm_num
  · intro n h1
    by_contra h2
    rw [not_le] at h2
    interval_cases n
    all_goals exact absurd h1 (by norm_num)
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

W-API2 (maintainer ruling 6, 2026-11-06) makes this lane dual. The Python op `least_nonprime_witness` (`ops/numtheory_b.py`) searches n = 0, 1, 2, ... (`itertools.count()`) for the first f(n) that is not prime, by `sympy.isprime` or by `sympy.divisor_count(f(n)) != 2`. Every instance has f(0) = k prime, so the answer does not depend on whether the natural numbers start at 0 or 1.

```lane
stage: 25.16
lane: least_composite_witness
tool: python
type: int
op: least_nonprime_witness(m1)
```

```record
stage: 25.16
lane: least_composite_witness
seed: 3
source: sampler
tool: python
kind: value
tokens: 88
---
What is the smallest natural n such that $n^2+13n+983$ is not prime?
Use Python.
<|tool|>python
import itertools
import sympy
print(next(n for n in itertools.count() if sympy.divisor_count(n ** 2 + 13 * n + 983) != 2))
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

### 5.3 26.15 (value)

```lane
stage: 26.15
lane: smallest_prime_factor
tool: lean
kind: value
type: int
hole-type: ℕ
op: smallest_prime_factor(n1)
```

```record
stage: 26.15
lane: smallest_prime_factor
seed: 9
source: sampler
tool: lean
kind: value
tokens: 68
---
What is the least prime dividing 2,813?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Nat.minFac 2813 = 29 ∧ 29 < 2813 := by
  decide +kernel
<|/tool|>
<|A|>29<|/A|><|endoftext|>
```

```record
stage: 26.15
lane: smallest_prime_factor
seed: 2
source: sampler
tool: lean
kind: value
tokens: 61
---
What is the least prime dividing 285?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Nat.minFac 285 = 3 ∧ 3 < 285 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 26.15
lane: smallest_prime_factor
seed: 365
source: sampler
tool: lean
kind: value
tokens: 72
---
The number 9,353 is composite. Give its smallest prime factor.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Nat.minFac 9353 = 47 ∧ 47 < 9353 := by
  decide +kernel
<|/tool|>
<|A|>47<|/A|><|endoftext|>
```

W-API2 (ruling 6): the Python half `smallest_prime_factor` prints `sympy.primefactors(N)[0]`, `min(sympy.factorint(N))`, or `sympy.divisors(N)[1]` (the least divisor above 1 is prime). W-LIBFIRST (2026-11-07) removed its two scans, the first prime of `sympy.primerange(N)` that divides N and the first d = 2, 3, ... with `sympy.isprime(d)` that divides N: the question asks for the least prime factor, not for a search, and the factorization calls return it. No variant enumerates.

```lane
stage: 26.15
lane: smallest_prime_factor
tool: python
type: int
op: smallest_prime_factor(n1)
```

```record
stage: 26.15
lane: smallest_prime_factor
seed: 1
source: sampler
tool: python
kind: value
tokens: 57
---
Descend from the composite 1,711 to its smallest prime factor: which prime is it?
Use Python.
<|tool|>python
import sympy
print(sympy.divisors(1711)[1])
<|/tool|>
<|A|>29<|/A|><|endoftext|>
```

### 5.4 26.16 (value)

```lane
stage: 26.16
lane: vieta_integer_roots
tool: lean
kind: value
type: set
hole-type: Set ℤ
op: vieta_integer_roots(m1, n2, n3)
```

```record
stage: 26.16
lane: vieta_integer_roots
seed: 1
source: sampler
tool: lean
kind: value
tokens: 215
---
Use Vieta's formulas to find the set of integer roots of $x^2-94x+2,128=0$.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 2 - 94 * x + 2128 = 0} = {38, 56} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 38) * (x - 56) = 0 := by linear_combination h1
    rcases mul_eq_zero.1 h2 with h3 | h3
    · left; linarith
    · right; linarith
  · rintro (rfl | rfl) <;> decide +kernel
<|/tool|>
<|A|>{38, 56}<|/A|><|endoftext|>
```

```record
stage: 26.16
lane: vieta_integer_roots
seed: 19
source: sampler
tool: lean
kind: value
tokens: 217
---
Use Vieta's formulas to find the set of integer roots of $x^2-111x+3,068=0$.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | x ^ 2 - 111 * x + 3068 = 0} = {52, 59} := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h1
    have h2 : (x - 52) * (x - 59) = 0 := by linear_combination h1
    rcases mul_eq_zero.1 h2 with h3 | h3
    · left; linarith
    · right; linarith
  · rintro (rfl | rfl) <;> decide +kernel
<|/tool|>
<|A|>{52, 59}<|/A|><|endoftext|>
```

### 5.6 26.18 (value)

```lane
stage: 26.18
lane: vieta_root_flip
tool: lean
kind: value
type: tuple
hole-type: ℤ × ℤ
op: search('with the solution', q) => vieta_flip_pair(n5, n6, n3, n4)
op: vieta_flip_pair(n1, n2, n5, n6)
```

```record
stage: 26.18
lane: vieta_root_flip
seed: 1
source: sampler
tool: lean
kind: value
tokens: 303
---
(a, b)=(29, 10) solves $a^2+b^2-3ab=71$. The quadratic in a has a second root a'. What is the pair (b, a')?
<|tool|>lean
import Mathlib
theorem t : {p : ℤ × ℤ | p.1 = 10 ∧ p.2 ≠ 29 ∧ p.2 ^ 2 + 10 ^ 2 - 3 * p.2 * 10 = 71} = {(10, 1)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor
  · rintro ⟨h1, h2, h3⟩
    have h4 : (y - 1) * (y - 29) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · exact ⟨h1, by linarith⟩
    · exact absurd (by linarith) h2
  · rintro ⟨rfl, rfl⟩
    decide +kernel
<|/tool|>
<|A|>(10, 1)<|/A|><|endoftext|>
```

```record
stage: 26.18
lane: vieta_root_flip
seed: 10
source: sampler
tool: lean
kind: value
tokens: 315
---
For $a^2+b^2-8ab=289$ with the solution (a, b)=(136, 17), replace a by the second root a' of the quadratic in a and write the new pair as (b, a').
<|tool|>lean
import Mathlib
theorem t : {p : ℤ × ℤ | p.1 = 17 ∧ p.2 ≠ 136 ∧ p.2 ^ 2 + 17 ^ 2 - 8 * p.2 * 17 = 289} = {(17, 0)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor
  · rintro ⟨h1, h2, h3⟩
    have h4 : (y - 0) * (y - 136) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · exact ⟨h1, by linarith⟩
    · exact absurd (by linarith) h2
  · rintro ⟨rfl, rfl⟩
    decide +kernel
<|/tool|>
<|A|>(17, 0)<|/A|><|endoftext|>
```

```record
stage: 26.18
lane: vieta_root_flip
seed: 288
source: sampler
tool: lean
kind: value
tokens: 314
---
(a, b)=(220, 27) solves $a^2+b^2-9ab=-4,331$. The quadratic in a has a second root a'. What is the pair (b, a')?
<|tool|>lean
import Mathlib
theorem t : {p : ℤ × ℤ | p.1 = 27 ∧ p.2 ≠ 220 ∧ p.2 ^ 2 + 27 ^ 2 - 9 * p.2 * 27 = -4331} = {(27, 23)} := by
  ext ⟨x, y⟩
  simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
  constructor
  · rintro ⟨h1, h2, h3⟩
    have h4 : (y - 23) * (y - 220) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · exact ⟨h1, by linarith⟩
    · exact absurd (by linarith) h2
  · rintro ⟨rfl, rfl⟩
    decide +kernel
<|/tool|>
<|A|>(27, 23)<|/A|><|endoftext|>
```

### 5.5 27.16 (verdict)

```lane
stage: 27.16
lane: incidence_on_circle
tool: lean
kind: verdict
type: on_circle(P, O) => label
type: ¬on_circle(P, O) => label
op: search('^For O=', q) => point_on_circle(n4, n5, n1, n2, n3)
op: point_on_circle(n1, n2, n3, n4, n5)
```

```record
stage: 27.16
lane: incidence_on_circle
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 133
---
Is the point P=[−13, 5] on the circle with center O=[−7, −1] and squared radius r²=85?
<|tool|>lean
import Mathlib
theorem t : dist (!₂[-13, 5] : EuclideanSpace ℝ (Fin 2)) !₂[-7, -1] ^ 2 ≠ 85 := by
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>¬on_circle(P, O)<|/A|><|endoftext|>
```

```record
stage: 27.16
lane: incidence_on_circle
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 125
---
Is the point P=[2, −5] on the circle with center O=[2, −4] and squared radius r²=1?
<|tool|>lean
import Mathlib
theorem t : dist (!₂[2, -5] : EuclideanSpace ℝ (Fin 2)) !₂[2, -4] ^ 2 = 1 := by
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>on_circle(P, O)<|/A|><|endoftext|>
```

```record
stage: 27.16
lane: incidence_on_circle
seed: 143
source: sampler
tool: lean
kind: verdict
tokens: 138
---
Does P=[−10, −14] satisfy |PO|²=r² for the circle with center O=[−8, −9], r²=35?
<|tool|>lean
import Mathlib
theorem t : dist (!₂[-10, -14] : EuclideanSpace ℝ (Fin 2)) !₂[-8, -9] ^ 2 ≠ 35 := by
  norm_num [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq]
<|/tool|>
<|A|>¬on_circle(P, O)<|/A|><|endoftext|>
```

```lane
stage: 27.16
lane: incidence_foot
tool: lean
kind: verdict
type: foot(F, Q, AB) => label
type: ¬foot(F, Q, AB) => label
op: search('^(Is|Decide whether) F=', q) => perpendicular_foot(n5, n6, n7, n8, n3, n4, n1, n2)
op: perpendicular_foot(n1, n2, n3, n4, n5, n6, n7, n8)
```

```record
stage: 27.16
lane: incidence_foot
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 253
---
For A=[−4, 4], B=[−8, 1], Q=[−13, −9], F=[−16, −5], decide whether F is the foot of the perpendicular from Q to line AB.
<|tool|>lean
import Mathlib
theorem t (A B Q F : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-4, 4]) (h2 : B = !₂[-8, 1]) (h3 : Q = !₂[-13, -9]) (h4 : F = !₂[-16, -5]) : (F 0 - A 0) * (B 1 - A 1) - (F 1 - A 1) * (B 0 - A 0) = 0 ∧ (Q 0 - F 0) * (B 0 - A 0) + (Q 1 - F 1) * (B 1 - A 1) = 0 := by
  subst h1 h2 h3 h4
  norm_num
<|/tool|>
<|A|>foot(F, Q, AB)<|/A|><|endoftext|>
```

```record
stage: 27.16
lane: incidence_foot
seed: 11
source: sampler
tool: lean
kind: verdict
tokens: 251
---
Is F=[−2, 8] the foot of the perpendicular from Q=[9, 18] to the line through A=[6, 6] and B=[10, 5]?
<|tool|>lean
import Mathlib
theorem t (A B Q F : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[6, 6]) (h2 : B = !₂[10, 5]) (h3 : Q = !₂[9, 18]) (h4 : F = !₂[-2, 8]) : ¬ ((F 0 - A 0) * (B 1 - A 1) - (F 1 - A 1) * (B 0 - A 0) = 0 ∧ (Q 0 - F 0) * (B 0 - A 0) + (Q 1 - F 1) * (B 1 - A 1) = 0) := by
  subst h1 h2 h3 h4
  norm_num
<|/tool|>
<|A|>¬foot(F, Q, AB)<|/A|><|endoftext|>
```

```record
stage: 27.16
lane: incidence_foot
seed: 276
source: sampler
tool: lean
kind: verdict
tokens: 257
---
Given A=[−6, −2], B=[−5, −6], Q=[−15, −17] and F=[−7, −15], is F on line AB with QF perpendicular to AB?
<|tool|>lean
import Mathlib
theorem t (A B Q F : EuclideanSpace ℝ (Fin 2)) (h1 : A = !₂[-6, -2]) (h2 : B = !₂[-5, -6]) (h3 : Q = !₂[-15, -17]) (h4 : F = !₂[-7, -15]) : ¬ ((F 0 - A 0) * (B 1 - A 1) - (F 1 - A 1) * (B 0 - A 0) = 0 ∧ (Q 0 - F 0) * (B 0 - A 0) + (Q 1 - F 1) * (B 1 - A 1) = 0) := by
  subst h1 h2 h3 h4
  norm_num
<|/tool|>
<|A|>¬foot(F, Q, AB)<|/A|><|endoftext|>
```

```lane
stage: 27.16
lane: incidence_midpoint
tool: lean
kind: verdict
type: midpoint(M, A, B) => label
type: ¬midpoint(M, A, B) => label
op: search('^(Is|Does) M=', q) => segment_midpoint(n3, n4, n5, n6, n1, n2)
op: segment_midpoint(n1, n2, n3, n4, n5, n6)
```

```record
stage: 27.16
lane: incidence_midpoint
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 149
---
Given A=[15, −17], B=[11, −3] and M=[11, −13], decide whether M is the midpoint of AB.
<|tool|>lean
import Mathlib
theorem t : (!₂[11, -13] : EuclideanSpace ℝ (Fin 2)) ≠ midpoint ℝ !₂[15, -17] !₂[11, -3] := by
  norm_num [PiLp.ext_iff, Fin.forall_fin_two, midpoint_eq_smul_add]
<|/tool|>
<|A|>¬midpoint(M, A, B)<|/A|><|endoftext|>
```

```record
stage: 27.16
lane: incidence_midpoint
seed: 10
source: sampler
tool: lean
kind: verdict
tokens: 141
---
Does M=[−3, 7] bisect the segment AB with A=[12, 19], B=[−18, −5]?
<|tool|>lean
import Mathlib
theorem t : (!₂[-3, 7] : EuclideanSpace ℝ (Fin 2)) = midpoint ℝ !₂[12, 19] !₂[-18, -5] := by
  norm_num [PiLp.ext_iff, Fin.forall_fin_two, midpoint_eq_smul_add]
<|/tool|>
<|A|>midpoint(M, A, B)<|/A|><|endoftext|>
```

```record
stage: 27.16
lane: incidence_midpoint
seed: 95
source: sampler
tool: lean
kind: verdict
tokens: 151
---
For A=[−18, −9], B=[−18, −13], M=[−15, −13], decide whether M is the midpoint of AB.
<|tool|>lean
import Mathlib
theorem t : (!₂[-15, -13] : EuclideanSpace ℝ (Fin 2)) ≠ midpoint ℝ !₂[-18, -9] !₂[-18, -13] := by
  norm_num [PiLp.ext_iff, Fin.forall_fin_two, midpoint_eq_smul_add]
<|/tool|>
<|A|>¬midpoint(M, A, B)<|/A|><|endoftext|>
```

## 6. Contract check

- 24.16: the question states A, B, C and names the value `|det(B − A, C − A)|`; the trace computes B − A, C − A, the determinant and its absolute value, one line each.
- 25.16: the question asks for the least n; the trace evaluates f(0), f(1), … in order and stops at the first composite value, whose factorization it writes. The order of evaluation is the definition of "least", so no step is a free choice. The primality of the earlier values is stated (`∈ ℙ`), not derived by trial division in the DSL; the Lean record proves it (`norm_num` per value). `decide +kernel` on `Nat.Prime` is not used here: at seed 87 (k = 4,877, witness 6) it took 42 s of kernel time and hit the heartbeat limit (L50, L52), while `norm_num`'s `Nat.Prime` extension checks the same record in 3.2 s wall, import included.
- 26.15: trial division by the primes in increasing order, one line each, until the first divisor.
- 26.16: the trace goes through the discriminant: Δ, √Δ, the two roots by (s ± √Δ)/2, then the Vieta check. The set is written ascending (STYLE §3.1).
- 26.18: the question names the new pair (b, a'); the trace writes the quadratic in a, the root sum a + a' = k·b, a' by subtraction, the product check a·a' = b² − c, and the measure a + b before and after.
- 27.16: each lane computes the quantity that decides the verdict (|PO|², the cross and dot products, A + B against 2M) and compares it. The verdict is not in the wording: every template of a lane asks the same yes-or-no question for both verdicts.
- Hidden choices: none. Every value the trace writes is computed from the question's numbers.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies, keyed on the seed.

## 8. Beside-stage requirements

Requirements that these siblings still carry, for a later sibling. None blocks
a tool record.

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 25.16: the instance space at large witnesses is small by nature. Pairs (b, k) with b odd below 50 and k an odd prime below 5,000 have least witness 6 for only 63 pairs (5: 131, 4: 326). A wider witness range needs a larger k range, and each extra value adds a `norm_num` primality check to the record. | count over the whole pool, 2026-09-26 | no |
| B-2 | 25.16: the DSL states `f(n) ∈ ℙ` for the values before the witness without a divisibility check. A primality line with its trial divisors would make the step visible and costs about 10 tokens per value. | §3 records | no (DSL only) |
| B-3 | 27.16: the labels keep the old stage's relation names (`on_circle(P, O)`, `¬on_circle(P, O)`), as the family's beside exemplars chose; a plain `yes` / `no` would match the question's wording. | proof-machinery.md §5 exemplars | no |

## 9. Conventions

- 25.16 has two signature templates: the question writes `n^2+n+k` when b = 1 and `n^2+bn+k` otherwise, a change of the question's own expression (STYLE §8.4.2).
- The 25.16 proof ends `interval_cases n` then `all_goals exact …`, not `<;>`: at witness 1 the case split leaves one goal, and `<;>` then raises Lean's unnecessary-`<;>` warning, which fails L50.

## 10. Open questions for the maintainer

- The five siblings do not cover 24.13, 26.10, 26.12 and 26.13 (the report of SIB-BESIDE-P2 gives the reasons). 26.13 as designed in proof-machinery.md §8 B-22 is readable without computation: among the nonnegative solutions of (a² + b²)/(ab + 1) = k, the minimal pairs are exactly the pairs with a zero coordinate, so "minimal" and "not minimal" are told apart by a 0 in the question.

## 11. Not verified

Lint: `./.venv/bin/python scripts/trace_design/lint_records.py docs/specs/02-track-b-curriculum-and-rl/traces/band-24-27-proof-machinery/proof-machinery-siblings.md --jobs 1` → SUMMARY PASS (v2 rules): admissible records 23 (23 pass, 0 fail; python 0/0, lean 23/23), beside design exemplars (NOT admissible) 0/0, controls 0/0, violations 0.

Not verified:

- Kernel time was measured on the records of §5 only (among them the largest N of 26.15, the largest k at witness 6 of 25.16 and the largest |c| of 26.18), not on every draw of seeds 1-400.
- The admission path that would emit these records from the sampler (the tool_records emitter) was not run on these stages; the records here are rendered by `make_record.py` with bodies built from the lane templates.
- The review-only rules of STYLE.md §10 (shortest faithful form, one proof text per lane, `decide +kernel` for decidable goals) were read, not checked by a tool.
- No training run has used these stages; the schedule fragment `configs/runs/beside_siblings_bundled.yaml` is not wired into a run config.

