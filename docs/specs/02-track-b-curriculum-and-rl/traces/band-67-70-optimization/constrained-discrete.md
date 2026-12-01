# Trace family: constrained and combinatorial optimization (band 67: Lagrange, KKT, LP vertices, dual bounds, strong duality, assembly; band 68: greedy, shortest path, MST, matching, integer programming, combinatorial assembly)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-17, W-OPT67); the `lint_records.py` result is in the W-OPT67 gate file (N5).

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-OPT67 (Spec 03 stage building, T-703). Date: 2026-10-17. Measured at `d8278a3` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean ops
are in `ops/lean_optimization_b.py` and the one Python op in
`ops/optimization_b.py` (both W-OPT67). Each op computes the optimum from the
question's numbers and refuses a guess that is not that optimum
(`value_disagrees`); each op refuses an instance its statement does not
describe (`op_arg_type`).

**Result.** 48 lanes. 11 `record` (10 Lean, 1 Python), 0 `beside`, 37 `none`.
The admission numbers are in the W-OPT67 gate file (N4).

## 1. Substages covered

All in `src/olympiad_data/generators/optimization/constrained_discrete.py`.
Every stage registers one generator with four lanes.

| id | name | generator | tool | what the record states or prints |
|---|---|---|---|---|
| 67.1 | Lagrange equality constraints | `optimization_lagrange_67_1` | Lean | the least (greatest) value of x²+y² (xy) on x+y=s and the set of points that attain it |
| 67.2 | KKT inequality gates | `optimization_kkt_67_2` | Lean | the least value of (x−t)² on x ≥ b, or of x² on [lo, hi], and its argmin set |
| 67.3 | LP vertices | `optimization_lp_vertices_67_3` | Lean | the greatest value of c₁x+c₂y on the polygon and its argmax set |
| 67.4 | dual bounds | `optimization_dual_bounds_67_4` | Lean | b·u + t·v and the weak-duality inequality for every feasible (x, y) |
| 67.5 | strong duality lite | `optimization_strong_duality_67_5` | Lean | the greatest value of c₁x+c₂y on x ≤ a, y ≤ b |
| 67.6 | constrained optimization assembly | `optimization_constrained_assembly_67_6` | Lean | the least value and argmin set, as 67.1 and 67.2 |
| 68.1 | greedy choice gates | `optimization_greedy_68_1` | Lean | the least number of coins of 1, 5, 10 that make the amount |
| 68.2 | shortest path | `optimization_shortest_path_68_2` | Python | the least (cost, path) pair over the three S→T paths |
| 68.3 | minimum spanning tree | `optimization_mst_68_3` | none | |
| 68.4 | matching and assignment | `optimization_matching_68_4` | none | |
| 68.5 | integer programming tiny cases | `optimization_integer_programming_68_5` | none | |
| 68.6 | combinatorial optimization assembly | `optimization_combinatorial_assembly_68_6` | none | |

```coverage
stages: 67.1 67.2 67.3 67.4 67.5 67.6 68.1 68.2 68.3 68.4 68.5 68.6
stage | lane | tool | status | note
67.1 | line_quadratic_min | lean | record | 19 answers, 19 instances (x+y=s, s in 2-20), modal 11%
67.1 | product_line_max | lean | record | 19 answers, 19 instances, modal 8%
67.1 | singular_constraint_gate | lean | none | constant: `0 at x=0; singular` on 94/94 draws, and `singular` is a label no template asks for (§4)
67.1 | two_candidate_constraint | lean | none | copy: `min x^2, x^2=49` answers `49 at x=-7,7`; the value is the constraint's right side on 97/97 draws and the points are its square roots; 8 instances (§4)
67.2 | active_lower_bound | lean | record | 49 answers, 49 instances, modal 6%; the argmin is the bound b on every draw (the value (b−t)² is computed), see §5
67.2 | box_left_active | lean | record | 6 answers, 33 instances, modal 21%; the argmin is lo and the value lo² on every draw, see §5
67.2 | inactive_upper_bound | lean | none | copy: `min (x-9)^2, x<=10` answers `0 at x=9`; the value is 0 on 100/100 draws and the point is the shift the question writes (§4)
67.2 | infeasible_gate | lean | none | constant: `no feasible x` on 94/94 draws, a label (§4)
67.3 | infeasible_polytope | lean | none | constant: `no feasible point` on 97/97 draws, a label (§4)
67.3 | polygon_max | lean | record | degenerate: c₁ = c₂ (16/109), where the objective is parallel to x+y ≤ s and the argmax can be a segment; 69 answers, 87 instances, modal 4%
67.3 | tie_edge | lean | none | `max x+y, x>=0,y>=0,x+y<=12` answers `12 at (0,12),(12,0)`, two vertices, while the optimal set is the whole segment; the question does not say the answer is the optimal vertices (§4); 10 instances
67.3 | unbounded_ray | lean | none | constant: `unbounded` on 94/94 draws, a label (§4)
67.4 | dual_infeasible_gate | lean | none | constant: `dual infeasible` on 94/94 draws, a label (§4)
67.4 | lp_upper_bound | lean | record | excluded: the `Return the exact optimum` frame (28/109), which asks for the optimum while the answer is the dual bound; 54 answers, 81 instances, modal 5%
67.4 | min_lower_bound | lean | none | the question does not state x, y ≥ 0, and without it the dual u gives no bound: `min 6x+3y, x+y>=10; dual u=3` answers `lower bound 30`, but (x, y) = (−100, 110) is feasible with value −270 (§4)
67.4 | tight_upper_bound | lean | none | `max 1x+4y; x=(2,5), y=(1,4)` states no primal constraint, so the bound `upper bound 22` is not a function of a stated problem; the answer is c·x of the given point (§4)
67.5 | degenerate_face | lean | none | copy: `max x+y, x+y<=7` answers `7` on 97/97 draws (the right side), 11 instances (§4)
67.5 | max_lp_match | lean | record | 48 answers, 107 instances, modal 6%
67.5 | min_lp_match | lean | none | the question does not state x, y ≥ 0: `min 5x+1y, x+y>=6` is unbounded below ((x, y) = (−t, t + 6) has value 6 − 4t), while the answer is `6` (§4)
67.5 | zero_objective | lean | none | constant: `0` on 94/94 draws (§4)
67.6 | equality_nonnegative_assembly | lean | record | 19 answers, 19 instances, modal 9%
67.6 | infeasible_assembly | lean | none | constant: `no feasible point` on 94/94 draws, a label (§4)
67.6 | lp_dual_vertex_assembly | lean | none | `LP vertex plus dual certificate, x<=2,y<=5, obj 1x+4y` states no objective sense (max or min) and no sign constraint; the answer `22 at (2,5)` is the max with the point a copy of the bounds (§4)
67.6 | quadratic_kkt_assembly | lean | record | 100 answers, 100 instances, modal 2%; over 512: 86/109 admitted rows in the trained form (max 539 tokens): the statement holds the domain, the function, the value and the full argmin set (the 65.1 form), and each of the three `nlinarith` calls names the two squares the bound needs
68.1 | canonical_coin | lean | record | 5 answers, 14 instances, modal 24%
68.1 | coin_counterexample | lean | none | 2 instances (`coins 1,3,4; amount 6` and `amount 10`) on 100/100 draws, and the answer `greedy=3; opt=2` adds the greedy count, which the question does not ask for (§4)
68.1 | interval_schedule | lean | none | `intervals A[0,1],B[0,1],C[0,3],D[2,4],E[2,3]` answers `2: A,E`, but A,D, B,D and B,E are optimal too: the answer picks one by a tie rule the question does not state (§4)
68.1 | weight_independence | lean | none | `unit-time tasks weights 11,7,6 with 1 slots` answers `11: A`: the task names A, B, C are not in the question (§4)
68.2 | dijkstra_nonnegative | python | record | degenerate: two S→T paths tie at the least cost (10/109), and the answer names one by a tie rule the question does not state; 27 answers, 98 instances, modal 8%; the path is written `S->A->T` (maintainer ruling 2026-11-06, §4)
68.2 | negative_cycle | python | none | constant: `negative cycle` on 97/97 draws, a label (§4)
68.2 | negative_edge_no_cycle | python | none | reader gap: the transcriber reads `A->B -1` (an ASCII hyphen after a letter) as 1, so no op gets the negative weight (§4)
68.2 | unreachable_target | python | none | constant: `no path` on 94/94 draws, a label (§4)
68.3 | cycle_property | python | none | reader gap: `triangle AB12,BC9,AC5` gives the transcriber no number (the census reads 1 number tuple over 94 draws) (§4); the `cycle=` line writes `->` since 2026-11-06 (W-GFIX39)
68.3 | disconnected_graph | python | none | constant: `no spanning tree` on 97/97 draws, a label (§4)
68.3 | kruskal_tie | python | none | reader gap, as cycle_property; and `AB2,BC2,CD2,DA2,AC7` has four minimum spanning trees while the answer names `AB,BC,CD` (§4)
68.3 | kruskal_unique | python | none | reader gap, as cycle_property (§4)
68.4 | assignment_3x3 | python | none | `costs [[1, 1, 5], [2, 4, 4], [9, 3, 9]]` answers `8: A,C,B`: the column names A, B, C are not in the question (§4)
68.4 | assignment_tie | python | none | the answer `9; ties=2` adds a count of optimal assignments, which the question does not ask for (§4)
68.4 | impossible_perfect | python | none | constant: `no perfect matching` on 97/97 draws, a label (§4); its maximum-matching line writes `L1→R2` since 2026-11-06 (W-GFIX39)
68.4 | perfect_matching | python | none | 2 instances (`edges L1R1,L1R2,L2R1` and `edges L1R1,L1R2,L2R2`) and 2 answers on 100/100 draws (§4); the answer writes `L1→R2` as the ledger does since 2026-11-06 (W-GFIX39)
68.5 | binary_infeasible | python | none | constant: `no feasible binary vector` on 94/94 draws, a label (§4)
68.5 | binary_knapsack | python | none | `weights 1,1,3; values 3,5,5; cap 3` does not state x ∈ {0,1}; the integer optimum with repeats differs from the answer on 86/109 draws (§4)
68.5 | lp_relaxation_gap | python | none | the answer `IP=6; LP=21/2` adds the LP relaxation, which the question (`Return the exact optimum`) does not ask for (§4)
68.5 | set_cover | python | none | reader gap: `U={1,2,3,4}; A3,B4,C1234,D4` gives the transcriber the set names glued to their members (§4)
68.6 | exact_cover_infeasible | python | none | constant: `no exact cover` on 94/94 draws, a label (§4)
68.6 | max_cut | python | none | `triangle weights 01=6,12=9,02=1` answers `15: mask=010`, but the complement mask 101 is the same cut: the mask convention is not stated (§4)
68.6 | tsp_cycle | python | none | reader gap: `AB2,AC5,AD2,BC8,BD8,CD8` gives the transcriber no number (§4); the question states the tour's form (`give the alphabetically first optimal tour`) since 2026-11-06 (W-GFIX39)
68.6 | vertex_cover_matching_bound | python | none | 4 instances (paths of 3-6 vertices) and 4 answers on 109/109 draws (§4)
```

## 2. Tool

Band 67 passes the probe of STYLE §6.1. Each record states the property the
question asks for, not the arithmetic that finds it:

- 67.1, 67.2, 67.6 and 67.3 state the optimum the way 65.1 does:
  `IsLeast (f '' D) ?1 ∧ {p ∈ D | f p = ?1} = ?2` (or `IsGreatest`), with D
  and f as hypotheses. The value and the full optimal set are holes, so the
  guess cannot leave out a point or add one.
- 67.4 states weak duality: the dual objective b·u + t·v is `?1`, and every
  primal-feasible (x, y) has c₁x + c₂y ≤ `?1`. The op checks dual
  feasibility (u + v ≥ c₁, u ≥ c₂, u, v ≥ 0) before it writes the
  statement.
- 67.5 states `IsGreatest {v : ℝ | ∃ x y : ℝ, x ≤ a ∧ y ≤ b ∧ v = c₁x + c₂y} ?1`.
- 68.1 states `IsLeast {v : ℕ | ∃ a b c : ℕ, a + 5b + 10c = n ∧ v = a + b + c} ?1`:
  the least number of coins, a property Mathlib states directly.

68.2 is Python. The answer names a path (`S->A->T`), and no Lean hole
holds a path name; a Lean statement of "the least of three sums" would be
the arithmetic, a shadow of the question (§6.1).

## 3. Tool records

**67.1.** x² + y² on x + y = s is least at (s/2, s/2); the proof is
(x − y)² ≥ 0, and the argmin set is the points with (x − y)² = 0.

Largest admitted record of seeds 1-400: seed 31, 458 tokens

```lane
stage: 67.1
lane: line_quadratic_min
tool: lean
kind: value
type: record
read: $0 at ($1,$2) => ($0, {($1, $2)})
hole-type: ℝ ; Set (ℝ × ℝ)
op: search('min x\\^2[+]y\\^2, x[+]y=[0-9]+[.]', q) => sum_squares_line_min(n1, n2, n3)
```

```record
stage: 67.1
lane: line_quadratic_min
seed: 2
source: sampler
tool: lean
kind: value
tokens: 419
---
Lagrange equality constraints. Data: min x^2+y^2, x+y=4. Return the exact optimum.
<|tool|>lean
import Mathlib
theorem t (D : Set (ℝ × ℝ)) (h1 : D = {(x, y) : ℝ × ℝ | x + y = 4}) (f : ℝ × ℝ → ℝ) (h2 : f = fun ((x, y) : ℝ × ℝ) => x ^ 2 + y ^ 2) : IsLeast (f '' D) 8 ∧ {p ∈ D | f p = 8} = {(2, 2)} := by
  subst h1 h2
  refine ⟨⟨⟨(2, 2), by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨⟨x, y⟩, h3, rfl⟩
    simp only [Set.mem_setOf_eq] at h3
    nlinarith [sq_nonneg (x - y)]
  · ext ⟨x, y⟩
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
    constructor
    · rintro ⟨h3, h4⟩
      have h5 : (x - y) ^ 2 = 0 := by nlinarith
      have h6 : x - y = 0 := pow_eq_zero_iff two_ne_zero |>.1 h5
      constructor <;> linarith
    · rintro ⟨rfl, rfl⟩
      norm_num
<|/tool|>
<|A|>8 at (2,2)<|/A|><|endoftext|>
```
```record
stage: 67.1
lane: line_quadratic_min
seed: 31
source: sampler
tool: lean
kind: value
tokens: 458
---
Lagrange equality constraints. Data: min x^2+y^2, x+y=17. Return the exact optimum.
<|tool|>lean
import Mathlib
theorem t (D : Set (ℝ × ℝ)) (h1 : D = {(x, y) : ℝ × ℝ | x + y = 17}) (f : ℝ × ℝ → ℝ) (h2 : f = fun ((x, y) : ℝ × ℝ) => x ^ 2 + y ^ 2) : IsLeast (f '' D) (289 / 2) ∧ {p ∈ D | f p = 289 / 2} = {(17 / 2, 17 / 2)} := by
  subst h1 h2
  refine ⟨⟨⟨(17 / 2, 17 / 2), by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨⟨x, y⟩, h3, rfl⟩
    simp only [Set.mem_setOf_eq] at h3
    nlinarith [sq_nonneg (x - y)]
  · ext ⟨x, y⟩
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
    constructor
    · rintro ⟨h3, h4⟩
      have h5 : (x - y) ^ 2 = 0 := by nlinarith
      have h6 : x - y = 0 := pow_eq_zero_iff two_ne_zero |>.1 h5
      constructor <;> linarith
    · rintro ⟨rfl, rfl⟩
      norm_num
<|/tool|>
<|A|>289/2 at (17/2,17/2)<|/A|><|endoftext|>
```

**67.1.** xy on x + y = s is greatest at (s/2, s/2).

Largest admitted record of seeds 1-400: seed 4, 446 tokens

```lane
stage: 67.1
lane: product_line_max
tool: lean
kind: value
type: record
read: $0 at ($1,$2) => ($0, {($1, $2)})
hole-type: ℝ ; Set (ℝ × ℝ)
op: search('max xy, x[+]y=[0-9]+[.]', q) => product_line_max(n1)
```

```record
stage: 67.1
lane: product_line_max
seed: 1
source: sampler
tool: lean
kind: value
tokens: 421
---
Lagrange equality constraints. Data: max xy, x+y=20. Return the exact optimum.
<|tool|>lean
import Mathlib
theorem t (D : Set (ℝ × ℝ)) (h1 : D = {(x, y) : ℝ × ℝ | x + y = 20}) (f : ℝ × ℝ → ℝ) (h2 : f = fun ((x, y) : ℝ × ℝ) => x * y) : IsGreatest (f '' D) 100 ∧ {p ∈ D | f p = 100} = {(10, 10)} := by
  subst h1 h2
  refine ⟨⟨⟨(10, 10), by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨⟨x, y⟩, h3, rfl⟩
    simp only [Set.mem_setOf_eq] at h3
    nlinarith [sq_nonneg (x - y)]
  · ext ⟨x, y⟩
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
    constructor
    · rintro ⟨h3, h4⟩
      have h5 : (x - y) ^ 2 = 0 := by nlinarith
      have h6 : x - y = 0 := pow_eq_zero_iff two_ne_zero |>.1 h5
      constructor <;> linarith
    · rintro ⟨rfl, rfl⟩
      norm_num
<|/tool|>
<|A|>100 at (10,10)<|/A|><|endoftext|>
```
```record
stage: 67.1
lane: product_line_max
seed: 4
source: sampler
tool: lean
kind: value
tokens: 446
---
Lagrange equality constraints. Data: max xy, x+y=11. Return the exact optimum.
<|tool|>lean
import Mathlib
theorem t (D : Set (ℝ × ℝ)) (h1 : D = {(x, y) : ℝ × ℝ | x + y = 11}) (f : ℝ × ℝ → ℝ) (h2 : f = fun ((x, y) : ℝ × ℝ) => x * y) : IsGreatest (f '' D) (121 / 4) ∧ {p ∈ D | f p = 121 / 4} = {(11 / 2, 11 / 2)} := by
  subst h1 h2
  refine ⟨⟨⟨(11 / 2, 11 / 2), by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨⟨x, y⟩, h3, rfl⟩
    simp only [Set.mem_setOf_eq] at h3
    nlinarith [sq_nonneg (x - y)]
  · ext ⟨x, y⟩
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
    constructor
    · rintro ⟨h3, h4⟩
      have h5 : (x - y) ^ 2 = 0 := by nlinarith
      have h6 : x - y = 0 := pow_eq_zero_iff two_ne_zero |>.1 h5
      constructor <;> linarith
    · rintro ⟨rfl, rfl⟩
      norm_num
<|/tool|>
<|A|>121/4 at (11/2,11/2)<|/A|><|endoftext|>
```

**67.2.** (x − t)² on x ≥ b with t < b: the bound is active, so the least
value is (b − t)² at x = b. The op refuses t ≥ b (an inactive bound).

Largest admitted record of seeds 1-400: seed 29, 290 tokens

```lane
stage: 67.2
lane: active_lower_bound
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
op: search('min [(]x-[0-9]+[)]\\^2, x>=[0-9]+[.]', q) => shifted_square_min_ray(n1, n2, n3)
```

```record
stage: 67.2
lane: active_lower_bound
seed: 2
source: sampler
tool: lean
kind: value
tokens: 282
---
Resolve KKT inequality gates with the finite/exact data min (x-1)^2, x>=2.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = Set.Ici 2) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => (x - 1) ^ 2) : IsLeast (f '' D) 1 ∧ {x ∈ D | f x = 1} = {2} := by
  subst h1 h2
  refine ⟨⟨⟨2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨x, h3, rfl⟩
    simp only [Set.mem_Ici] at h3
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Ici, Set.mem_singleton_iff]
    constructor
    · rintro ⟨h3, h4⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>1 at x=2<|/A|><|endoftext|>
```
```record
stage: 67.2
lane: active_lower_bound
seed: 29
source: sampler
tool: lean
kind: value
tokens: 290
---
Resolve KKT inequality gates with the finite/exact data min (x-5)^2, x>=10.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = Set.Ici 10) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => (x - 5) ^ 2) : IsLeast (f '' D) 25 ∧ {x ∈ D | f x = 25} = {10} := by
  subst h1 h2
  refine ⟨⟨⟨10, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨x, h3, rfl⟩
    simp only [Set.mem_Ici] at h3
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Ici, Set.mem_singleton_iff]
    constructor
    · rintro ⟨h3, h4⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>25 at x=10<|/A|><|endoftext|>
```

**67.2.** x² on [lo, hi] with 0 < lo: the left bound is active.

Largest admitted record of seeds 1-400: seed 135, 289 tokens

```lane
stage: 67.2
lane: box_left_active
tool: lean
kind: value
type: record
read: $0 at x=$1 => ($0, {$1})
hole-type: ℝ ; Set ℝ
op: search('min x\\^2, [0-9]+<=x<=[0-9]+[.]', q) => square_min_box(n1, n2, n3)
```

```record
stage: 67.2
lane: box_left_active
seed: 5
source: sampler
tool: lean
kind: value
tokens: 286
---
KKT inequality gates. Data: min x^2, 6<=x<=9. Return the exact optimum.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = Set.Icc 6 9) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x ^ 2) : IsLeast (f '' D) 36 ∧ {x ∈ D | f x = 36} = {6} := by
  subst h1 h2
  refine ⟨⟨⟨6, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h3, h4⟩, h5⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>36 at x=6<|/A|><|endoftext|>
```
```record
stage: 67.2
lane: box_left_active
seed: 135
source: sampler
tool: lean
kind: value
tokens: 289
---
Resolve KKT inequality gates with the finite/exact data min x^2, 6<=x<=12.
<|tool|>lean
import Mathlib
theorem t (D : Set ℝ) (h1 : D = Set.Icc 6 12) (f : ℝ → ℝ) (h2 : f = fun x : ℝ => x ^ 2) : IsLeast (f '' D) 36 ∧ {x ∈ D | f x = 36} = {6} := by
  subst h1 h2
  refine ⟨⟨⟨6, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨x, ⟨h3, h4⟩, rfl⟩
    nlinarith
  · ext x
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h3, h4⟩, h5⟩
      nlinarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>36 at x=6<|/A|><|endoftext|>
```

**67.3.** The polygon x, y ≥ 0, x + y ≤ s, x ≤ t has the vertices (0, 0),
(t, 0), (t, s − t) and (0, s); the op takes the best vertex and the proof is
`linarith` over the four constraints. A draw with c₁ = c₂ is dropped
(`degenerate:`): the objective is then parallel to the edge x + y = s and
the argmax is a segment, which the generator answers with one vertex.

Largest admitted record of seeds 1-400: seed 72, 408 tokens

```lane
stage: 67.3
lane: polygon_max
tool: lean
kind: value
type: record
read: $0 at ($1,$2) => ($0, {($1, $2)})
hole-type: ℝ ; Set (ℝ × ℝ)
degenerate: n[0] == n[1]
op: search('max [0-9]+x[+][0-9]+y, x>=0,y>=0,x[+]y<=[0-9]+,x<=[0-9]+[.]', q) => lp_polygon_max(n1, n2, n3, n4, n5, n6)
```

```record
stage: 67.3
lane: polygon_max
seed: 2
source: sampler
tool: lean
kind: value
tokens: 403
---
Resolve linear programming vertices with the finite/exact data max 3x+2y, x>=0,y>=0,x+y<=4,x<=2.
<|tool|>lean
import Mathlib
theorem t (D : Set (ℝ × ℝ)) (h1 : D = {(x, y) : ℝ × ℝ | x ≥ 0 ∧ y ≥ 0 ∧ x + y ≤ 4 ∧ x ≤ 2}) (f : ℝ × ℝ → ℝ) (h2 : f = fun ((x, y) : ℝ × ℝ) => 3 * x + 2 * y) : IsGreatest (f '' D) 10 ∧ {p ∈ D | f p = 10} = {(2, 2)} := by
  subst h1 h2
  refine ⟨⟨⟨(2, 2), by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨⟨x, y⟩, ⟨h3, h4, h5, h6⟩, rfl⟩
    linarith
  · ext ⟨x, y⟩
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
    constructor
    · rintro ⟨⟨h3, h4, h5, h6⟩, h7⟩
      constructor <;> linarith
    · rintro ⟨rfl, rfl⟩
      norm_num
<|/tool|>
<|A|>10 at (2,2)<|/A|><|endoftext|>
```
```record
stage: 67.3
lane: polygon_max
seed: 72
source: sampler
tool: lean
kind: value
tokens: 408
---
Resolve linear programming vertices with the finite/exact data max 3x+6y, x>=0,y>=0,x+y<=10,x<=4.
<|tool|>lean
import Mathlib
theorem t (D : Set (ℝ × ℝ)) (h1 : D = {(x, y) : ℝ × ℝ | x ≥ 0 ∧ y ≥ 0 ∧ x + y ≤ 10 ∧ x ≤ 4}) (f : ℝ × ℝ → ℝ) (h2 : f = fun ((x, y) : ℝ × ℝ) => 3 * x + 6 * y) : IsGreatest (f '' D) 60 ∧ {p ∈ D | f p = 60} = {(0, 10)} := by
  subst h1 h2
  refine ⟨⟨⟨(0, 10), by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨⟨x, y⟩, ⟨h3, h4, h5, h6⟩, rfl⟩
    linarith
  · ext ⟨x, y⟩
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
    constructor
    · rintro ⟨⟨h3, h4, h5, h6⟩, h7⟩
      constructor <;> linarith
    · rintro ⟨rfl, rfl⟩
      norm_num
<|/tool|>
<|A|>60 at (0,10)<|/A|><|endoftext|>
```

**67.4.** Weak duality: the dual point (u, v) is feasible, so b·u + t·v
bounds c₁x + c₂y on the primal polygon.

Largest admitted record of seeds 1-400: seed 37, 175 tokens

```lane
stage: 67.4
lane: lp_upper_bound
tool: lean
kind: value
type: rational
read: upper bound $0 => $0
hole-type: ℝ
exclude: search('Return the exact optimum', q)
op: search('max [0-9]+x[+][0-9]+y, x[+]y<=[0-9]+, x<=[0-9]+, x,y>=0; dual u=[0-9]+,v=[0-9]+[.]', q) => lp_dual_bound(n1, n2, n3, n4, n5, n6, n7)
```

```record
stage: 67.4
lane: lp_upper_bound
seed: 2
source: sampler
tool: lean
kind: value
tokens: 164
---
Compute the exact dual bounds result for max 3x+2y, x+y<=2, x<=1, x,y>=0; dual u=4,v=2.
<|tool|>lean
import Mathlib
theorem t : (2 : ℝ) * 4 + 1 * 2 = 10 ∧ ∀ x y : ℝ, x + y ≤ 2 → x ≤ 1 → x ≥ 0 → y ≥ 0 → 3 * x + 2 * y ≤ 10 := by
  refine ⟨by norm_num, ?_⟩
  intro x y h1 h2 h3 h4
  linarith
<|/tool|>
<|A|>upper bound 10<|/A|><|endoftext|>
```
```record
stage: 67.4
lane: lp_upper_bound
seed: 37
source: sampler
tool: lean
kind: value
tokens: 175
---
Resolve dual bounds with the finite/exact data max 6x+6y, x+y<=11, x<=5, x,y>=0; dual u=10,v=0.
<|tool|>lean
import Mathlib
theorem t : (11 : ℝ) * 10 + 5 * 0 = 110 ∧ ∀ x y : ℝ, x + y ≤ 11 → x ≤ 5 → x ≥ 0 → y ≥ 0 → 6 * x + 6 * y ≤ 110 := by
  refine ⟨by norm_num, ?_⟩
  intro x y h1 h2 h3 h4
  linarith
<|/tool|>
<|A|>upper bound 110<|/A|><|endoftext|>
```

**67.5.** c₁x + c₂y on the quadrant x ≤ a, y ≤ b with c₁, c₂ > 0 is greatest
at (a, b).

Largest admitted record of seeds 1-400: seed 2, 161 tokens

```lane
stage: 67.5
lane: max_lp_match
tool: lean
kind: value
type: rational
hole-type: ℝ
op: search('max [0-9]+x[+][0-9]+y, x<=[0-9]+,y<=[0-9]+[.]', q) => lp_box_max(n1, n2, n3, n4)
```

```record
stage: 67.5
lane: max_lp_match
seed: 2
source: sampler
tool: lean
kind: value
tokens: 161
---
Resolve strong duality lite with the finite/exact data max 3x+2y, x<=2,y<=2.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℝ | ∃ x y : ℝ, x ≤ 2 ∧ y ≤ 2 ∧ v = 3 * x + 2 * y} 10 := by
  refine ⟨⟨2, 2, by norm_num, by norm_num, by norm_num⟩, ?_⟩
  rintro v ⟨x, y, h1, h2, rfl⟩
  linarith
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

**67.6.** (x − a)² + (y − b)² on x + y ≥ s: when a + b < s the constraint is
active and the point is the projection of (a, b) onto x + y = s.

Largest admitted record of seeds 1-400: seed 29, 526 tokens

```lane
stage: 67.6
lane: quadratic_kkt_assembly
tool: lean
kind: value
type: record
read: $0 at ($1,$2) => ($0, {($1, $2)})
hole-type: ℝ ; Set (ℝ × ℝ)
op: search('min [(]x-[0-9]+[)]\\^2[+][(]y-[0-9]+[)]\\^2, x[+]y>=[0-9]+[.]', q) => halfplane_square_min(n1, n2, n3, n4, n5)
```

```record
stage: 67.6
lane: quadratic_kkt_assembly
seed: 2
source: sampler
tool: lean
kind: value
tokens: 485
---
Compute the exact constrained optimization assembly result for min (x-1)^2+(y-1)^2, x+y>=8.
<|tool|>lean
import Mathlib
theorem t (D : Set (ℝ × ℝ)) (h1 : D = {(x, y) : ℝ × ℝ | x + y ≥ 8}) (f : ℝ × ℝ → ℝ) (h2 : f = fun ((x, y) : ℝ × ℝ) => (x - 1) ^ 2 + (y - 1) ^ 2) : IsLeast (f '' D) 18 ∧ {p ∈ D | f p = 18} = {(4, 4)} := by
  subst h1 h2
  refine ⟨⟨⟨(4, 4), by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨⟨x, y⟩, h3, rfl⟩
    simp only [Set.mem_setOf_eq] at h3
    nlinarith [sq_nonneg (x - y - 0), sq_nonneg (x + y - 8)]
  · ext ⟨x, y⟩
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
    constructor
    · rintro ⟨h3, h4⟩
      have h5 : x - y - 0 = 0 := by nlinarith [sq_nonneg (x - y - 0), sq_nonneg (x + y - 8)]
      have h6 : x + y - 8 = 0 := by nlinarith [sq_nonneg (x - y - 0), sq_nonneg (x + y - 8)]
      constructor <;> linarith
    · rintro ⟨rfl, rfl⟩
      norm_num
<|/tool|>
<|A|>18 at (4,4)<|/A|><|endoftext|>
```
```record
stage: 67.6
lane: quadratic_kkt_assembly
seed: 29
source: sampler
tool: lean
kind: value
tokens: 526
---
constrained optimization assembly. Data: min (x-5)^2+(y-9)^2, x+y>=19. Return the exact optimum.
<|tool|>lean
import Mathlib
theorem t (D : Set (ℝ × ℝ)) (h1 : D = {(x, y) : ℝ × ℝ | x + y ≥ 19}) (f : ℝ × ℝ → ℝ) (h2 : f = fun ((x, y) : ℝ × ℝ) => (x - 5) ^ 2 + (y - 9) ^ 2) : IsLeast (f '' D) (25 / 2) ∧ {p ∈ D | f p = 25 / 2} = {(15 / 2, 23 / 2)} := by
  subst h1 h2
  refine ⟨⟨⟨(15 / 2, 23 / 2), by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨⟨x, y⟩, h3, rfl⟩
    simp only [Set.mem_setOf_eq] at h3
    nlinarith [sq_nonneg (x - y + 4), sq_nonneg (x + y - 19)]
  · ext ⟨x, y⟩
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
    constructor
    · rintro ⟨h3, h4⟩
      have h5 : x - y + 4 = 0 := by nlinarith [sq_nonneg (x - y + 4), sq_nonneg (x + y - 19)]
      have h6 : x + y - 19 = 0 := by nlinarith [sq_nonneg (x - y + 4), sq_nonneg (x + y - 19)]
      constructor <;> linarith
    · rintro ⟨rfl, rfl⟩
      norm_num
<|/tool|>
<|A|>25/2 at (15/2,23/2)<|/A|><|endoftext|>
```

**67.6.** As 67.1, with x, y ≥ 0 in the domain.

Largest admitted record of seeds 1-400: seed 5, 482 tokens

```lane
stage: 67.6
lane: equality_nonnegative_assembly
tool: lean
kind: value
type: record
read: $0 at ($1,$2) => ($0, {($1, $2)})
hole-type: ℝ ; Set (ℝ × ℝ)
op: search('min x\\^2[+]y\\^2, x[+]y=[0-9]+, x,y>=0[.]', q) => sum_squares_line_min_nonneg(n1, n2, n3, n4)
```

```record
stage: 67.6
lane: equality_nonnegative_assembly
seed: 5
source: sampler
tool: lean
kind: value
tokens: 482
---
constrained optimization assembly. Data: min x^2+y^2, x+y=13, x,y>=0. Return the exact optimum.
<|tool|>lean
import Mathlib
theorem t (D : Set (ℝ × ℝ)) (h1 : D = {(x, y) : ℝ × ℝ | x + y = 13 ∧ x ≥ 0 ∧ y ≥ 0}) (f : ℝ × ℝ → ℝ) (h2 : f = fun ((x, y) : ℝ × ℝ) => x ^ 2 + y ^ 2) : IsLeast (f '' D) (169 / 2) ∧ {p ∈ D | f p = 169 / 2} = {(13 / 2, 13 / 2)} := by
  subst h1 h2
  refine ⟨⟨⟨(13 / 2, 13 / 2), by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro v ⟨⟨x, y⟩, ⟨h3, h4, h5⟩, rfl⟩
    nlinarith [sq_nonneg (x - y)]
  · ext ⟨x, y⟩
    simp only [Set.mem_setOf_eq, Set.mem_singleton_iff, Prod.mk.injEq]
    constructor
    · rintro ⟨⟨h3, h4, h5⟩, h6⟩
      have h7 : (x - y) ^ 2 = 0 := by nlinarith
      have h8 : x - y = 0 := pow_eq_zero_iff two_ne_zero |>.1 h7
      constructor <;> linarith
    · rintro ⟨rfl, rfl⟩
      norm_num
<|/tool|>
<|A|>169/2 at (13/2,13/2)<|/A|><|endoftext|>
```

**68.1.** The least number of coins 1, 5, 10 that make n. The op finds the
witness (a, b, c) by enumeration and the proof is `omega`.

Largest admitted record of seeds 1-400: seed 23, 159 tokens

```lane
stage: 68.1
lane: canonical_coin
tool: lean
kind: value
type: int
read: $0 coins => $0
hole-type: ℕ
op: search('coins 1,5,10; amount [0-9]+[.]', q) => min_coins(n1, n2, n3, n4)
```

```record
stage: 68.1
lane: canonical_coin
seed: 5
source: sampler
tool: lean
kind: value
tokens: 157
---
Resolve greedy choice gates with the finite/exact data coins 1,5,10; amount 22.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ a b c : ℕ, 1 * a + 5 * b + 10 * c = 22 ∧ v = a + b + c} 4 := by
  refine ⟨⟨2, 0, 2, by norm_num, by norm_num⟩, ?_⟩
  rintro v ⟨a, b, c, h1, rfl⟩
  omega
<|/tool|>
<|A|>4 coins<|/A|><|endoftext|>
```
```record
stage: 68.1
lane: canonical_coin
seed: 23
source: sampler
tool: lean
kind: value
tokens: 159
---
greedy choice gates. Data: coins 1,5,10; amount 24. Return the exact optimum.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ a b c : ℕ, 1 * a + 5 * b + 10 * c = 24 ∧ v = a + b + c} 6 := by
  refine ⟨⟨4, 0, 2, by norm_num, by norm_num⟩, ?_⟩
  rintro v ⟨a, b, c, h1, rfl⟩
  omega
<|/tool|>
<|A|>6 coins<|/A|><|endoftext|>
```

**68.2.** The graph S->A, S->B, A->B, A->T, B->T has three S→T paths. The
program writes each path's cost as the sum of its edge weights, paired with
the path's name, and prints the least pair. The question writes the five
edges in one order on every draw, so the op line pins that order. A draw
whose two cheapest paths tie is dropped (`degenerate:`). The path is written
with `->`, as the question writes an edge (§4).

Largest admitted record of seeds 1-400: seed 224, 180 tokens

```lane
stage: 68.2
lane: dijkstra_nonnegative
tool: python
type: record
read: $0 via $1 => ($0, '$1')
degenerate: (n[0] + n[3] == n[1] + n[4] and n[0] + n[3] <= n[0] + n[2] + n[4]) or (n[0] + n[3] == n[0] + n[2] + n[4] and n[0] + n[3] <= n[1] + n[4]) or (n[1] + n[4] == n[0] + n[2] + n[4] and n[1] + n[4] <= n[0] + n[3])
op: search('S->A [0-9]+,S->B [0-9]+,A->B [0-9]+,A->T [0-9]+,B->T [0-9]+[.]', q) => shortest_path_sabt(n1, n2, n3, n4, n5)
```

```record
stage: 68.2
lane: dijkstra_nonnegative
seed: 2
source: sampler
tool: python
kind: value
tokens: 105
---
Resolve shortest path optimization with the finite/exact data S->A 2,S->B 2,A->B 6,A->T 3,B->T 5.
<|tool|>python
print(min((2 + 3, 'S->A->T'), (2 + 5, 'S->B->T'), (2 + 6 + 5, 'S->A->B->T')))
<|/tool|>
<|A|>5 via S->A->T<|/A|><|endoftext|>
```
```record
stage: 68.2
lane: dijkstra_nonnegative
seed: 224
source: sampler
tool: python
kind: value
tokens: 180
---
shortest path optimization. Data: S->A 4,S->B 8,A->B 2,A->T 9,B->T 4. Return the exact optimum.
<|tool|>python
w = {'S->A': 4, 'S->B': 8, 'A->B': 2, 'A->T': 9, 'B->T': 4}
print(min((w['S->A'] + w['A->T'], 'S->A->T'), (w['S->B'] + w['B->T'], 'S->B->T'), (w['S->A'] + w['A->B'] + w['B->T'], 'S->A->B->T')))
<|/tool|>
<|A|>10 via S->A->B->T<|/A|><|endoftext|>
```

## 4. None lanes

- **Labels.** 11 lanes answer a status label on every draw (`no feasible x`,
  `unbounded`, `dual infeasible`, `negative cycle`, `no path`, `no spanning
  tree`, `no perfect matching`, `no feasible binary vector`, `no exact
  cover`, `0 at x=0; singular`, the constant `0` of 67.5 zero_objective). No
  template states the label, and the answer does not vary.
- **Copies.** 67.1 two_candidate_constraint, 67.2 inactive_upper_bound and
  67.5 degenerate_face answer a number the question writes.
- **Unstated conditions.** 67.4 min_lower_bound and 67.5 min_lp_match do not
  state x, y ≥ 0; without it the stated LP is unbounded and the answer is
  false. 67.6 lp_dual_vertex_assembly states no objective sense. 68.5
  binary_knapsack does not state x ∈ {0,1} (measured: the integer optimum
  with repeats differs on 86/109 draws). 67.4 tight_upper_bound states no
  primal constraint.
- **Unstated tie rules and names.** 67.3 tie_edge, 68.1 interval_schedule,
  68.3 kruskal_tie and 68.6 max_cut answer one of several optima. 68.1
  weight_independence and 68.4 assignment_3x3 name objects (A, B, C) the
  question does not name.
- **Fields the question does not ask for.** 68.1 coin_counterexample
  (`greedy=`), 68.4 assignment_tie (`ties=`), 68.5 lp_relaxation_gap (`LP=`).
- **Few instances.** 68.4 perfect_matching (2), 68.1 coin_counterexample (2),
  68.6 vertex_cover_matching_bound (4).
- **Reader gaps.** 68.3 and 68.6 tsp_cycle write edge weights glued to edge
  names (`AB12`), which the transcriber does not read as numbers; 68.5
  set_cover glues set names to members (`A34`); 68.2 negative_edge_no_cycle
  writes `A->B -1`, which the transcriber reads as 1 (a minus after a
  one-letter name is binary, `lane_spec._is_unary_minus`). These lanes are
  `none` until the reader can state them; W-READ owns the reader. Checked
  again at `d8278a3`, which has W-READ's prose reader (`eN`): it reads no
  span in any draw of these six lanes (seeds 1-400), and the numbers read
  are unchanged (68.3, 68.5, 68.6: one number tuple per lane; 68.2: `-1`
  still reads as 1). `eN` reads `p(x)=…`, `x0=…` and integrals, not edge
  lists.
- **Paths are written with `->`.** The generator wrote a path as `S-A-T`,
  and a `-` after a one-letter word may be a minus (STYLE §3 m-5), so
  admission refused every 68.2 dijkstra_nonnegative draw
  (`ambiguous_hyphen`) and the linter failed the lane (L08). The maintainer ruled
  (2026-11-06) that the gate stays strict and the generator changes: the
  paths and cycles of `constrained_discrete.py` (68.2 answers and `path=`
  lines, the 68.2 `cycle=` line, the 68.6 tour answer and its trace lines)
  are written with `->`, the notation the question uses for an edge
  (`5 via S->A->T`). No number, order or choice moved (draw diff in the
  W-OPT67 gate file). 68.2 dijkstra_nonnegative is a record again (§3);
  negative_edge_no_cycle and 68.6 tsp_cycle stay `none` for the reader
  gap above.
- **W-GFIX39 (2026-11-06) fixed four notation and choice defects** that
  W-OPT67's path ruling left: the 68.3 cycle_property `cycle=` line wrote
  U+2212 between node names (`A−B−C−A`, 94/94 draws; the comparator's
  `fold_dashes` turns it into the ambiguous hyphen) and now writes `->`;
  68.4 perfect_matching answered `L1-R2` while its ledger wrote `L1→R2`
  (100/100), and impossible_perfect's `max|M|` line did the same (97/97),
  both now `→`; 68.6 tsp_cycle answered one of two or more equal tours
  (a tour and its reverse, 100/100) and the question now says
  "give the alphabetically first optimal tour", the rule the trace's `≺`
  line already applied. No lane became a record: cycle_property and
  tsp_cycle keep the reader gap, impossible_perfect is a constant label,
  perfect_matching has 2 instances. Draw diff and tests in the W-GFIX39
  gate file.

## 5. Contract check

- 67.2 active_lower_bound and box_left_active: the argmin is a number the
  question writes (b, or lo) on every draw. The value is computed ((b − t)²,
  lo²), and the record states that the bound is active, which is the
  stage's lesson (KKT: the constraint holds with equality). box_left_active
  has 6 answers over 33 instances (lo in 1-6): a model can learn the 6 pairs.
  Both stay `record`; the gate report lists them for the maintainer.
- 67.1 and 67.6 equality_nonnegative_assembly draw 19 instances each (s in
  2-20). The answer is a real computation, but the space is small.
- 68.1 canonical_coin: 14 instances, 5 answers.
- Leak check (every answer value is a number of the question): 68.1 on
  23/97 kept draws, 67.2 box_left_active on 24/97. Each is a coincidence of
  small numbers (a coin count equal to a coin value, a value lo² equal to a
  bound the question writes), not a copy; the argmin x = lo is the copy §5
  names.
- Trace shape: each op line's `search(...)` predicate pins one question
  shape, so the question fixes the statement.

## 6. Conventions

- "Return the exact optimum" means the optimal value and the optimal set,
  as 65.1 (`IsLeast … ∧ {p ∈ D | f p = v} = S`). The DSL answer writes
  `<value> at (<x>,<y>)`; the `read:` line maps it to the two holes.
- 68.2 prints a `(cost, 'S->A->T')` tuple; the `read:` line quotes the path.

## 7. Open questions for the maintainer

- 67.2 box_left_active (6 answers) and 67.1 (19 instances): keep, or ask for
  wider generators?
- 67.4's `Return the exact optimum` frame asks for the optimum while the
  answer is a dual bound (not the optimum, in general). Is the frame or the
  lane the defect?

## 8. Not verified

- The admission numbers and the lint result are in the W-OPT67 gate file.
- The kernel check covers the admitted draws of seeds 1-400 only.
