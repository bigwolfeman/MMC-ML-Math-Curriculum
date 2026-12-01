# Trace family: linear algebra I, rank and row reduction (band 32)

Status: migrated to [STYLE.md](../STYLE.md) v2.2 (2026-09-26, S22 migration and hand fixes W-LA); `lint_records.py` on the three band-32 files prints `SUMMARY FAIL` with one violation, the 32.8 L66 count that needs a maintainer ruling (REVIEW-2 M-14; §11 gives the run).

Op lanes: migrated (W-LA, Spec 03 T-607, 2026-10-01). Every lane block below states `op:` lines (STYLE §8.5; Lean value ops in `ops/lean_analysis.py`, Lean verdict ops in `ops/lean_analysis_verdict.py`) or `why-raw:` naming the op it misses, except a `beside` lane (§6.3: not admissible data). A statement, proof or program quoted in the prose below describes the template lane the op lane replaced; the records are re-rendered from the op lanes.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Pilot author: Design-11-linear-algebra (2026-09-25). Standardized by: Std-32 (2026-09-26, v1). Migrated to v2 by: G7 (2026-09-26); to v2.1 by: W2E (2026-09-26). Measured at `3aecfb7`, SmolLM2-135M tokenizer.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file.

Band-wide material (the probe table for all 24 lanes, requirements B-1 to B-5,
B-12, B-13, conventions F-1 to F-4) lives in [linear-algebra-1.md](linear-algebra-1.md).
This file adds what is specific to rank and rref.

## 1. Substages covered

| id | name | generator | how it differs from the others |
|---|---|---|---|
| 32.6 | Row Reduction Operations | `stage32_row_reduction_32_6` (`_b_row_reduction`, `linear_algebra.py:366`) | answer is `rref(A)` for a 2×2; rank 1 in 170/325 standard and 31/75 edge draws (seeds 1-400) |
| 32.9 | Rank and Nullity | `stage32_rank_nullity_32_9` (`_b_rank_nullity`, `:538`) | 2×3 A; answer `rank=r,nullity=3−r`; rank 2 / 1 / 0 in 140 / 134 / 51 standard and 41 / 29 / 5 edge draws |
| 32.12 | Computational Linear Algebra Assembly | `stage32_linear_assembly_32_12` (`_b_stage32_assembly`, `:1326`) | 2×2 A; answer `det=d,rank=r`; rank 1 only when a random draw is singular (9/325 standard, 4/75 edge) |

They share one object: rank, or the echelon form that exposes it.

Admission predicates (STYLE.md §6.4), seeds 1-400: 32.6 drops the `Solve this`
template in 44/325 standard and 7/75 edge draws (B-1); 32.12 drops it in 36/325
and 5/75 (B-1); 32.9 declares none (its `Solve this rank and Nullity.` subject
names the target).

```coverage
stages: 32.6 32.9 32.12
stage | lane | tool | status | note
32.6 | stage32_row_reduction | python | record | Mathlib has no rref; excluded: `Solve this {subject}. Values:` template (linear-algebra-1.md §8 B-1)
32.6 | stage32_row_reduction_edge | python | record | Mathlib has no rref; excluded: `Solve this {subject}. Values:` template (linear-algebra-1.md §8 B-1)
32.9 | stage32_rank_nullity | lean | record |
32.9 | stage32_rank_nullity | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `rank_nullity_columns(d1, n1)`; 325 draws, 3 answers, 275 instances, modal 43%
32.9 | stage32_rank_nullity_edge | lean | record |
32.9 | stage32_rank_nullity_edge | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `rank_nullity_columns(d1, n1)`; 75 draws, 3 answers, 71 instances, modal 55%
32.12 | stage32_linear_assembly | lean | record | excluded: `Solve this {subject}. Values:` template (linear-algebra-1.md §8 B-1)
32.12 | stage32_linear_assembly | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `det_rank(d1)`; 325 draws, 79 answers, 323 instances, modal 4%
32.12 | stage32_linear_assembly_edge | lean | record | excluded: `Solve this {subject}. Values:` template (linear-algebra-1.md §8 B-1)
32.12 | stage32_linear_assembly_edge | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `det_rank(d1)`; 75 draws, 44 answers, 74 instances, modal 7%
```

## 2. Tool

Probe results for the band are in [the main file §2](linear-algebra-1.md#2-tool).
The standard and edge lanes of each substage share their templates, so each
substage is one template group and takes one tool (STYLE.md §6.1).

| id | Lean | tool |
|---|---|---|
| 32.6 | No statement. Mathlib defines no reduced row echelon form (a search of `Mathlib/` for `rowechelon`, `row_echelon` and `rref` finds nothing relevant). `∃ E, IsUnit E.det ∧ E * A = R` would not pin R: any invertible E gives another R. (STYLE.md §6.2, pilot C-23 adopted.) | **python** |
| 32.9 | `A.rank = r ∧ finrank ker = ?1`, one pattern outcome per rank r (v2.2, §5.2); the nullity hole in pinning form 1; `u` checks on every record, every rank and certificate shape | **lean** |
| 32.12 | `A.det = ?1 ∧ A.rank = r`, one pattern outcome per rank r (v2.2, §5.3); `u` checks on every record, both ranks | **lean** |

Length (reported, does not fail the probe, STYLE.md §9): the Lean record is
2.2-3.5 times the Python record of the same instance (v1 measurement, pilot
R-4). Most of the Lean tokens are certificate lines that are the same on every
draw of a rank shape. Largest record of the band: 374 tokens (32.9 seed 286,
rank 1). No record exceeds 512.

## 3. Current DSL record

Verbatim from `sample_stage.py` (cert_payload lines omitted), with the printed
token counts. Re-drawn at `451bb92`: every record is byte-identical to the
pilot's.

32.6, seed 1 (edge lane, rank 2), 342 tokens:

```text
Compute exactly. Row-reduce A to reduced row echelon form. Inputs: A=[[−7,−1],[−6,6]].
<|S|>
<|0|> given: A=[[−7,−1],[−6,6]]
<|1|> goal: rref(A)
<|2|> route: row_reduce
<|3|> eval: k=−6÷(−7)=6/7
<|4|> eval: R2←R2−(6/7)·R1=[−6−(6/7)·(−7),6−(6/7)·(−1)]=[0,48/7]
<|5|> eval: R1←R1÷(−7)=[−7÷(−7),−1÷(−7)]=[1,1/7]
<|6|> gate: [0,48/7]≠[0,0] → rank=2
<|7|> eval: R2←R2÷48/7=[0,1]
<|8|> eval: R1←R1−(1/7)·R2=[1,1/7−(1/7)·1]=[1,0]
<|9|> rw: rref=[[1,0],[0,1]]
<|0|> check: det=−7·6−(−1)·(−6)=−48≠0 → rref=I ✓
<|1|> answer: [[1,0],[0,1]]
<|/S|>
<|A|>
[[1,0],[0,1]]
<|/A|>
```

32.6, seed 4 (standard lane, rank 1), 250 tokens:

```text
Row Reduction Operations. Row-reduce A to reduced row echelon form. Given A=[[1,−4],[−3,12]].
<|S|>
<|0|> given: A=[[1,−4],[−3,12]]
<|1|> goal: rref(A)
<|2|> route: row_reduce
<|3|> eval: k=−3÷1=−3
<|4|> eval: R2←R2−(−3)·R1=[−3−(−3)·1,12−(−3)·(−4)]=[0,0]
<|5|> eval: R1←R1÷1=[1÷1,−4÷1]=[1,−4]
<|6|> gate: [0,0]=[0,0] → rank=1
<|7|> rw: rref=[[1,−4],[0,0]]
<|8|> check: 1·[1,−4]=[1,−4]=R1 ✓
<|9|> answer: [[1,−4],[0,0]]
<|/S|>
<|A|>
[[1,−4],[0,0]]
<|/A|>
```

32.9, seed 1 (edge lane, rank 2), 282 tokens:

```text
Compute the rank and nullity of A (3 columns). Use the stated data: A=[[−7,−1,−6],[6,5,6]].
<|S|>
<|0|> given: A=[[−7,−1,−6],[6,5,6]]
<|1|> goal: rank,nullity
<|2|> route: rank_nullity
<|3|> eval: m₀₁=−7·5−(−1)·6=−29
<|4|> eval: m₀₂=−7·6−(−6)·6=−6
<|5|> eval: m₁₂=−1·6−(−6)·5=24
<|6|> gate: m₀₁=−29≠0 → rank=2
<|7|> rw: nullity=3−2=1
<|8|> rw: n=[m₁₂,−m₀₂,m₀₁]
<|9|> check: An=[−7·24+(−1)·6+(−6)·(−29),6·24+5·6+6·(−29)]=[0,0] ✓
<|0|> answer: rank=2,nullity=1
<|/S|>
<|A|>
rank=2,nullity=1
<|/A|>
```

32.9, seed 3 (standard lane, rank 1), 262 tokens:

```text
Rank and Nullity. Compute the rank and nullity of A (3 columns). Given A=[[−1,3,1],[−2,6,2]].
<|S|>
<|0|> given: A=[[−1,3,1],[−2,6,2]]
<|1|> goal: rank,nullity
<|2|> route: rank_nullity
<|3|> eval: m₀₁=−1·6−3·(−2)=0
<|4|> eval: m₀₂=−1·2−1·(−2)=0
<|5|> eval: m₁₂=3·2−1·6=0
<|6|> gate: m₀₁=m₀₂=m₁₂=0 → rank≤1
<|7|> gate: A≠0 → rank=1
<|8|> rw: nullity=3−1=2
<|9|> eval: k=−2÷(−1)=2
<|0|> check: R2=[2·(−1),2·3,2·1]=[−2,6,2] ✓
<|1|> answer: rank=1,nullity=2
<|/S|>
<|A|>
rank=1,nullity=2
<|/A|>
```

32.9, seed 4 (standard lane, rank 0), 226 tokens:

```text
Compute the rank and nullity of A (3 columns). Use the stated data: A=[[0,0,0],[0,0,0]].
<|S|>
<|0|> given: A=[[0,0,0],[0,0,0]]
<|1|> goal: rank,nullity
<|2|> route: rank_nullity
<|3|> eval: m₀₁=0·0−0·0=0
<|4|> eval: m₀₂=0·0−0·0=0
<|5|> eval: m₁₂=0·0−0·0=0
<|6|> gate: m₀₁=m₀₂=m₁₂=0 → rank≤1
<|7|> gate: A=0 → rank=0
<|8|> rw: nullity=3−0=3
<|9|> check: A=[[0,0,0],[0,0,0]]=0 ✓
<|0|> answer: rank=0,nullity=3
<|/S|>
<|A|>
rank=0,nullity=3
<|/A|>
```

32.12, seed 1 (edge lane, rank 2), 192 tokens:

```text
Computational Linear Algebra Assembly. Assemble det and rank of A. Given A=[[6,6],[−5,−2]].
<|S|>
<|0|> given: A=[[6,6],[−5,−2]]
<|1|> goal: det,rank
<|2|> route: assembly
<|3|> lemma: L_det det=6·(−2)−6·(−5)=18
<|4|> lemma: L_rank det=18≠0 → rank=2
<|5|> verified_by: L_det <- linear_det_leaf
<|6|> verified_by: L_rank <- linear_rank_leaf
<|7|> assemble: target <- {L_det,L_rank}
<|8|> qed: assembled L_det,L_rank
<|9|> answer: det=18,rank=2
<|/S|>
<|A|>
det=18,rank=2
<|/A|>
```

32.12, seed 67 (edge lane, rank 1), 176 tokens:

```text
Work the exact case. Assemble det and rank of A. Data: A=[[6,0],[1,0]].
<|S|>
<|0|> given: A=[[6,0],[1,0]]
<|1|> goal: det,rank
<|2|> route: assembly
<|3|> lemma: L_det det=6·0−0·1=0
<|4|> lemma: L_rank det=0 → rank=1
<|5|> verified_by: L_det <- linear_det_leaf
<|6|> verified_by: L_rank <- linear_rank_leaf
<|7|> assemble: target <- {L_det,L_rank}
<|8|> qed: assembled L_det,L_rank
<|9|> answer: det=0,rank=1
<|/S|>
<|A|>
det=0,rank=1
<|/A|>
```

## 4. Instance and IR

| id | facts | relations | query | `answer_type` |
|---|---|---|---|---|
| 32.6 | `A: mat2x2` | `R := sym.rref(A)` | `R` | `matrix` |
| 32.9 | `A: mat2x3` | `rank := sym.rank(A)`, `nullity := dim ker(A)` | `rank=…,nullity=…` | `record` |
| 32.12 | `A: mat2x2` | `det := sym.det(A)`, `rank := sym.rank(A)` | `det=…,rank=…` | `record` |

For the Lean records the compiler also needs the rank **certificate**, a
canonical function of A (F-9 to F-11): the column pair of the first nonzero
2×2 minor in the order (0,1), (0,2), (1,2); or the base row (the first nonzero
row), the pivot column (its first nonzero entry) and the multiplier vector
`w` with `w[base] = 1`, `w[other] = A[other][pivot] ÷ A[base][pivot]`. These
are the DSL trace's own numbers where it computes them (`m₀₁`, `m₀₂`, `m₁₂`,
and `k` for 32.9).

Migration note. `data` holds `"A"` in all three (`:383`, `:558`, `:1345`). The
generator computes rref and rank with `utils/exact_linear.py` (`xl.rref`,
`xl.rank`). The parity test for `sym.rref` and `sym.rank` compares those with
`sympy.Matrix.rref()[0]` and `.rank()`; the v1 sweep did it for every clean
draw of 32.6 in seeds 1-400 (349/349), and the v1 Lean sweep checked every 32.9
and 32.12 rank against the kernel.

## 5. Tool records

Records per lane: the v1 seeds that are still admitted, the first draw of every
rank and certificate shape the lane reaches (32.9: rank 0; rank 1 with pivot
column 0 and 1; rank 2 with the first nonzero minor on columns (0,1), (0,2) and,
in the edge lane, (1,2)), and the admitted draw with the largest record token
count in seeds 1-400 (STYLE.md §9). No v1 record was dropped. No controls
(optional in v2, and `u` carries R8).

Tokens per lane, worst case over the admitted draws of seeds 1-400 ("before" is
the v2 body on the same draw with the same phrase; v1 counts are in the last column):

| lane | before | after | largest seed | what changed |
|---|---|---|---|---|
| 32.6 standard / edge | 97 / 98 | 93 / 94 | 105 / 200 | A is used once, so it is inline (names rule) |
| 32.9 standard / edge | 385 / 378 | 374 / 367 | 286 / 87 | v2.1: the lower bound `(Matrix.rank_of_isUnit _ …).symm.trans_le (Matrix.rank_submatrix_le …)` is a term (rank 1), the rank-2 certificate is one `exact`; v2 (from v1 389 / 382): `trans_le` for `le_trans (le_of_eq …)`, one nullity `rw` |
| 32.12 standard / edge | 288 / 285 | 279 / 276 | 182 / 164 | v2.1: the det and the rank are one anonymous constructor (`exact ⟨…, …⟩` at rank 2, `refine ⟨…, le_antisymm …⟩` at rank 1) in place of `constructor` and two bullets; v2 (from v1 295 / 292): the same `trans_le` form |

A stays a binder in 32.9 and 32.12: the statement uses it twice (`A.rank` and
`A.mulVecLin`; `A.det` and `A.rank`). Why no shorter faithful form exists for
the largest records (374 tokens): the rank-1 certificate needs an upper bound
(A as an outer product, `Matrix.rank_vecMulVec_le`) and a lower bound (a
nonzero 1×1 minor); Mathlib has no lemma that gives the rank of a concrete
matrix by evaluation, and `Matrix.rank_eq_zero_iff` does not exist (checked on
the 3070), so a nonzero entry cannot give `1 ≤ rank` in one step. The
v2.1 rank-1 and rank-2 forms of 32.9 and 32.12 were kernel-checked on every
admitted draw of seeds 1-400 (§11).

### 5.1 32.6 (python)

The program prints `rref()[0]` of the question's matrix, the reduced matrix
(`rref()` returns the matrix and the pivot columns). A is used once, so the
`sympy.Matrix` literal is written in place. The printed `Matrix` is compared
with the guess as rows (`type: matrix`).

```lane
stage: 32.6
lane: stage32_row_reduction stage32_row_reduction_edge
tool: python
type: matrix
kind: value
op: rref(d1)
exclude: search('^Solve this', q)
```

```record
stage: 32.6
lane: stage32_row_reduction
seed: 3
source: sampler
tool: python
kind: value
tokens: 74
---
Row-reduce A to reduced row echelon form. Data: A=[[2,6],[9,−7]].
<|tool|>python
import sympy
print(sympy.Matrix([[2, 6], [9, -7]]).rref()[0])
<|/tool|>
<|A|>[[1,0],[0,1]]<|/A|><|endoftext|>
```

```record
stage: 32.6
lane: stage32_row_reduction
seed: 4
source: sampler
tool: python
kind: value
tokens: 81
---
Row Reduction Operations. Row-reduce A to reduced row echelon form. Given A=[[1,−4],[−3,12]].
<|tool|>python
import sympy
print(sympy.Matrix([[1, -4], [-3, 12]]).rref()[0])
<|/tool|>
<|A|>[[1,−4],[0,0]]<|/A|><|endoftext|>
```

```record
stage: 32.6
lane: stage32_row_reduction
seed: 38
source: sampler
tool: python
kind: value
tokens: 90
---
Task (row Reduction Operations): Row-reduce A to reduced row echelon form. Setup: A=[[5,−5],[−15,15]].
<|tool|>python
import sympy
print(sympy.Matrix([[5, -5], [-15, 15]]).rref(pivots=False))
<|/tool|>
<|A|>[[1,−1],[0,0]]<|/A|><|endoftext|>
```

```record
stage: 32.6
lane: stage32_row_reduction
seed: 105
source: sampler
tool: python
kind: value
tokens: 91
---
Work the exact case. Row-reduce A to reduced row echelon form. Data: A=[[6,−5],[−18,15]].
<|tool|>python
import sympy
print(sympy.Matrix([[6, -5], [-18, 15]]).rref(pivots=False))
<|/tool|>
<|A|>[[1,−5/6],[0,0]]<|/A|><|endoftext|>
```

```record
stage: 32.6
lane: stage32_row_reduction_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 85
---
Compute exactly. Row-reduce A to reduced row echelon form. Inputs: A=[[−7,−1],[−6,6]].
<|tool|>python
import sympy
print(sympy.Matrix([[-7, -1], [-6, 6]]).rref(pivots=False))
<|/tool|>
<|A|>[[1,0],[0,1]]<|/A|><|endoftext|>
```

```record
stage: 32.6
lane: stage32_row_reduction_edge
seed: 28
source: sampler
tool: python
kind: value
tokens: 82
---
Row-reduce A to reduced row echelon form. Here A=[[3,5],[−6,−10]].
<|tool|>python
import sympy
print(sympy.Matrix([[3, 5], [-6, -10]]).rref(pivots=False))
<|/tool|>
<|A|>[[1,5/3],[0,0]]<|/A|><|endoftext|>
```

```record
stage: 32.6
lane: stage32_row_reduction_edge
seed: 200
source: sampler
tool: python
kind: value
tokens: 93
---
Degenerate row Reduction Operations: Row-reduce A to reduced row echelon form. Data: A=[[5,−6],[−10,12]].
<|tool|>python
import sympy
print(sympy.Matrix([[5, -6], [-10, 12]]).rref(pivots=False))
<|/tool|>
<|A|>[[1,−6/5],[0,0]]<|/A|><|endoftext|>
```

### 5.2 32.9 (lean)

Template: `theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![…]) : A.rank = ?1 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = ?2`.
Nullity is the dimension of the kernel of `A.mulVecLin`, not `3 - rank`, which
would make the second conjunct true by arithmetic alone (pilot C-22, adopted).
**Pattern outcomes (v2.2).** The rank certificate is a different proof text
for each rank (the table below), and the rank is in the answer, not in the
question. v2.1 let each record carry its own tactic lines; v2.2 makes the
tactic lines lane text (STYLE.md §8.4.4), and a `bind:` line cannot choose
them, because it never reads the answer. So each rank is a pattern outcome
(STYLE.md §5.3): `verdict: rank=2,nullity=$0 => … A.rank = 2 ∧ … = ?1`, and
likewise for ranks 1 and 0. The guess selects the outcome, the capture `$0`
is the nullity hole (`hole-type: ℕ`), and the rank is a literal of the
outcome's statement. Exclusivity: at each record the linter refutes the other
two rank outcomes as `¬ ∃ v, …` (`refute:` from the rank conjuncts of the
assumed statement and of `t`). The uniqueness proof `u` equates the nullity
conjunct of the statement at the instance (`h _ rfl`) with that of `t`.

Proof skeleton: `subst h1`, then `refine (fun h2 => ⟨h2, ?_⟩) ?_`, which leaves
two goals: the rank (first) and the nullity with `h2 : rank = r` in context
(second). The nullity step is the same for every instance:
`rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]`, `simp`.
The rank step is one of three certificate shapes, chosen by the data exactly as
the DSL `gate:` lines choose:

| rank | certificate |
|---|---|
| 2 | one `exact`: `le_antisymm (Matrix.rank_le_height _)` and `Eq.trans_le (Eq.symm (Matrix.rank_of_isUnit _ …))` on the 2×2 minor `Matrix.rank_submatrix_le _ id ![i, j]`, the minor a unit by `norm_num [Matrix.det_fin_two, Matrix.cons_val_two]`. `Eq.symm (…)` and not `(…).symm`: with the dot form Lean elaborates the `norm_num` before the minor is known and fails (checked on the 3070) |
| 1 | one `refine`: upper bound A equals `Matrix.vecMulVec w base` and `Matrix.rank_vecMulVec_le`, joined by `(congrArg Matrix.rank ?_).trans_le`; lower bound the term `(Matrix.rank_of_isUnit _ …).symm.trans_le (Matrix.rank_submatrix_le _ ![base] ![pivot])`, the 1×1 minor a unit by `norm_num [Matrix.det_unique, Matrix.cons_val_two]`; the one goal left, A equals the outer product, by `ext` and `fin_cases … <;> norm_num [Matrix.vecMulVec]` |
| 0 | `(congrArg Matrix.rank ?_).trans Matrix.rank_zero`, the literal equals 0 by `ext`, `fin_cases`, `norm_num` (unchanged from v2: the one-line `Matrix.ext fun i j => …` form checks but needs typed binders `(i : Fin 2) (j : Fin 3)`, L46) |

```lane
stage: 32.9
lane: stage32_rank_nullity stage32_rank_nullity_edge
tool: lean
kind: value verdict
type: int
hole-type: ℕ
type: rank=2,nullity=$0 => pattern
type: rank=1,nullity=$0 => pattern
type: rank=0,nullity=$0 => pattern
op: rank_nullity(d1)
```

```record
stage: 32.9
lane: stage32_rank_nullity
seed: 2
source: sampler
tool: lean
kind: value
tokens: 311
---
Work the exact case. Compute the rank and nullity of A (3 columns). Data: A=[[−8,−7,−7],[2,−4,0]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![-8, -7, -7; 2, -4, 0]) : A.rank = 2 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 1 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · exact le_antisymm (Matrix.rank_le_height _) (Eq.trans_le (Eq.symm (Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two, Matrix.cons_val_two])))) (Matrix.rank_submatrix_le _ id ![0, 1]))
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=2,nullity=1<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity
seed: 7
source: sampler
tool: lean
kind: value
tokens: 366
---
Rank and Nullity. Compute the rank and nullity of A (3 columns). Given A=[[4,−6,−5],[12,−18,−15]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![4, -6, -5; 12, -18, -15]) : A.rank = 1 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 2 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · refine le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, 3] ![4, -6, -5])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique, Matrix.cons_val_two]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![0]))
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=1,nullity=2<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity
seed: 4
source: sampler
tool: lean
kind: value
tokens: 248
---
Compute the rank and nullity of A (3 columns). Use the stated data: A=[[0,0,0],[0,0,0]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![0, 0, 0; 0, 0, 0]) : A.rank = 0 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 3 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · refine (congrArg Matrix.rank ?_).trans Matrix.rank_zero
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=0,nullity=3<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity
seed: 9
source: sampler
tool: lean
kind: value
tokens: 369
---
Task (rank and Nullity): Compute the rank and nullity of A (3 columns). Setup: A=[[−4,−4,4],[12,12,−12]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![-4, -4, 4; 12, 12, -12]) : A.rank = 1 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 2 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · refine le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, -3] ![-4, -4, 4])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique, Matrix.cons_val_two]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![0]))
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=1,nullity=2<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity
seed: 26
source: sampler
tool: lean
kind: value
tokens: 354
---
Compute the rank and nullity of A (3 columns). Data: A=[[−3,0,3],[−3,0,3]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![-3, 0, 3; -3, 0, 3]) : A.rank = 1 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 2 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · refine le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, 1] ![-3, 0, 3])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique, Matrix.cons_val_two]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![0]))
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=1,nullity=2<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity
seed: 286
source: sampler
tool: lean
kind: value
tokens: 369
---
Task (rank and Nullity): Compute the rank and nullity of A (3 columns). Setup: A=[[−5,−5,5],[10,10,−10]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![-5, -5, 5; 10, 10, -10]) : A.rank = 1 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 2 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · refine le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, -2] ![-5, -5, 5])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique, Matrix.cons_val_two]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![0]))
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=1,nullity=2<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity
seed: 298
source: sampler
tool: lean
kind: value
tokens: 304
---
Compute the rank and nullity of A (3 columns). Data: A=[[−4,−4,1],[5,5,5]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![-4, -4, 1; 5, 5, 5]) : A.rank = 2 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 1 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · exact le_antisymm (Matrix.rank_le_height _) (Eq.trans_le (Eq.symm (Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two, Matrix.cons_val_two])))) (Matrix.rank_submatrix_le _ id ![0, 2]))
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=2,nullity=1<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity_edge
seed: 14
source: sampler
tool: lean
kind: value
tokens: 309
---
Compute exactly. Compute the rank and nullity of A (3 columns). Inputs: A=[[7,−2,−1],[−1,0,−7]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![7, -2, -1; -1, 0, -7]) : A.rank = 2 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 1 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · exact le_antisymm (Matrix.rank_le_height _) (Eq.trans_le (Eq.symm (Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two, Matrix.cons_val_two])))) (Matrix.rank_submatrix_le _ id ![0, 1]))
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=2,nullity=1<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity_edge
seed: 28
source: sampler
tool: lean
kind: value
tokens: 254
---
Degenerate rank and Nullity: Compute the rank and nullity of A (3 columns). Data: A=[[0,0,0],[0,0,0]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![0, 0, 0; 0, 0, 0]) : A.rank = 0 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 3 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · refine (congrArg Matrix.rank ?_).trans Matrix.rank_zero
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=0,nullity=3<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity_edge
seed: 32
source: sampler
tool: lean
kind: value
tokens: 357
---
Compute the rank and nullity of A (3 columns). Data: A=[[−2,5,−3],[6,−15,9]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![-2, 5, -3; 6, -15, 9]) : A.rank = 1 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 2 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · refine le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, -3] ![-2, 5, -3])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique, Matrix.cons_val_two]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![0]))
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=1,nullity=2<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity_edge
seed: 127
source: sampler
tool: lean
kind: value
tokens: 309
---
Compute the rank and nullity of A (3 columns). Use the stated data: A=[[9,−6,−9],[−9,−1,−3]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![9, -6, -9; -9, -1, -3]) : A.rank = 2 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 1 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · exact le_antisymm (Matrix.rank_le_height _) (Eq.trans_le (Eq.symm (Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two, Matrix.cons_val_two])))) (Matrix.rank_submatrix_le _ id ![0, 1]))
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=2,nullity=1<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity_edge
seed: 91
source: sampler
tool: lean
kind: value
tokens: 363
---
Compute exactly. Compute the rank and nullity of A (3 columns). Inputs: A=[[4,4,−4],[12,12,−12]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![4, 4, -4; 12, 12, -12]) : A.rank = 1 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 2 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · refine le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, 3] ![4, 4, -4])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique, Matrix.cons_val_two]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![0]))
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=1,nullity=2<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity_edge
seed: 183
source: sampler
tool: lean
kind: value
tokens: 310
---
Rank and Nullity. Compute the rank and nullity of A (3 columns). Given A=[[−9,2,0],[−2,−7,7]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![-9, 2, 0; -2, -7, 7]) : A.rank = 2 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 1 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · exact le_antisymm (Matrix.rank_le_height _) (Eq.trans_le (Eq.symm (Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two, Matrix.cons_val_two])))) (Matrix.rank_submatrix_le _ id ![0, 1]))
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=2,nullity=1<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity_edge
seed: 259
source: sampler
tool: lean
kind: value
tokens: 350
---
Compute the rank and nullity of A (3 columns). Here A=[[0,3,1],[0,6,2]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![0, 3, 1; 0, 6, 2]) : A.rank = 1 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 2 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · refine le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, 2] ![0, 3, 1])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique, Matrix.cons_val_two]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![1]))
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=1,nullity=2<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity_edge
seed: 296
source: sampler
tool: lean
kind: value
tokens: 308
---
Rank and Nullity. Compute the rank and nullity of A (3 columns). Given A=[[2,7,−8],[9,4,−4]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 3) ℚ) (h1 : A = !![2, 7, -8; 9, 4, -4]) : A.rank = 2 ∧ Module.finrank ℚ (LinearMap.ker A.mulVecLin) = 1 := by
  subst h1
  refine (fun h2 => ⟨h2, ?_⟩) ?_
  · exact le_antisymm (Matrix.rank_le_height _) (Eq.trans_le (Eq.symm (Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two, Matrix.cons_val_two])))) (Matrix.rank_submatrix_le _ id ![0, 1]))
  · rw [← Nat.add_left_cancel_iff, LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]
    simp
<|/tool|>
<|A|>rank=2,nullity=1<|/A|><|endoftext|>
```

W-API2 (maintainer ruling 6, 2026-11-06) makes this lane dual. The Python op `rank_nullity_columns` prints the rank and nullity of A by `.rank()` and `len(.nullspace())`, by the rank and 3 − rank (the question's column count), or by the length of `.rowspace()` or `.columnspace()` beside `len(.nullspace())`. The bare `Solve this rank and Nullity. Values:` frame does not state the column count the op reads, so the Python block excludes it.

```lane
stage: 32.9
lane: stage32_rank_nullity stage32_rank_nullity_edge
tool: python
type: record
read: rank=$0,nullity=$1 => ($0, $1)
exclude: search('^Solve this', q)
op: rank_nullity_columns(d1, n1)
```

```record
stage: 32.9
lane: stage32_rank_nullity
seed: 3
source: sampler
tool: python
kind: value
tokens: 106
---
Rank and Nullity. Compute the rank and nullity of A (3 columns). Given A=[[−1,3,1],[−2,6,2]].
Use Python.
<|tool|>python
import sympy
A = sympy.Matrix([[-1, 3, 1], [-2, 6, 2]])
print((len(A.rowspace()), len(A.nullspace())))
<|/tool|>
<|A|>rank=1,nullity=2<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity
seed: 5
source: sampler
tool: python
kind: value
tokens: 107
---
Rank and Nullity. Compute the rank and nullity of A (3 columns). Given A=[[7,−9,5],[−2,−8,−4]].
Use Python.
<|tool|>python
import sympy
A = sympy.Matrix([[7, -9, 5], [-2, -8, -4]])
print((len(A.columnspace()), len(A.nullspace())))
<|/tool|>
<|A|>rank=2,nullity=1<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 100
---
Compute the rank and nullity of A (3 columns). Use the stated data: A=[[−7,−1,−6],[6,5,6]].
Use Python.
<|tool|>python
import sympy
r = sympy.Matrix([[-7, -1, -6], [6, 5, 6]]).rank()
print((r, 3 - r))
<|/tool|>
<|A|>rank=2,nullity=1<|/A|><|endoftext|>
```

```record
stage: 32.9
lane: stage32_rank_nullity_edge
seed: 66
source: sampler
tool: python
kind: value
tokens: 107
---
Work the exact case. Compute the rank and nullity of A (3 columns). Data: A=[[−3,6,1],[3,−6,−1]].
Use Python.
<|tool|>python
import sympy
A = sympy.Matrix([[-3, 6, 1], [3, -6, -1]])
print((len(A.columnspace()), len(A.nullspace())))
<|/tool|>
<|A|>rank=1,nullity=2<|/A|><|endoftext|>
```

### 5.3 32.12 (lean)

Template: `theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![…]) : A.det = ?1 ∧ A.rank = ?2`.
Proof: `subst h1`, then one anonymous constructor: the det by `by norm_num
[Matrix.det_fin_two]`, the rank by one of two certificates. Rank 2:
`Matrix.rank_of_isUnit` on A itself (A is square), whose `Fintype.card (Fin 2)`
Lean accepts as `2` by evaluation, so `exact ⟨…, …⟩` closes both; rank 1: the
same vecMulVec certificate as 32.9 (a 2×2 needs no `Matrix.cons_val_two`) in
`refine ⟨…, le_antisymm …⟩`, then `ext` and `fin_cases`. As in 32.9 (v2.2),
the rank picks the proof text, so each rank is a pattern outcome
(`det=$0,rank=2`, `det=$0,rank=1`) whose capture is the det hole
(`hole-type: ℚ`); `u` equates the det conjuncts, and `refute:` rules out the
other rank from the rank conjuncts.

```lane
stage: 32.12
lane: stage32_linear_assembly stage32_linear_assembly_edge
tool: lean
kind: value verdict
type: int
hole-type: ℚ
type: det=$0,rank=2 => pattern
type: det=$0,rank=1 => pattern
op: det_rank(d1)
exclude: search('^Solve this', q)
```

```record
stage: 32.12
lane: stage32_linear_assembly
seed: 223
source: sampler
tool: lean
kind: value
tokens: 174
---
Computational Linear Algebra Assembly. Assemble det and rank of A. Given A=[[1,−3],[0,2]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![1, -3; 0, 2]) : A.det = 2 ∧ A.rank = 2 := by
  subst h1
  exact ⟨by norm_num [Matrix.det_fin_two], Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two]))⟩
<|/tool|>
<|A|>det=2,rank=2<|/A|><|endoftext|>
```

```record
stage: 32.12
lane: stage32_linear_assembly
seed: 157
source: sampler
tool: lean
kind: value
tokens: 182
---
Task (computational Linear Algebra Assembly): Assemble det and rank of A. Setup: A=[[−3,−4],[−6,−6]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![-3, -4; -6, -6]) : A.det = -6 ∧ A.rank = 2 := by
  subst h1
  exact ⟨by norm_num [Matrix.det_fin_two], Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two]))⟩
<|/tool|>
<|A|>det=−6,rank=2<|/A|><|endoftext|>
```

```record
stage: 32.12
lane: stage32_linear_assembly
seed: 182
source: sampler
tool: lean
kind: value
tokens: 276
---
Work the exact case. Assemble det and rank of A. Data: A=[[−3,−3],[−1,−1]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![-3, -3; -1, -1]) : A.det = 0 ∧ A.rank = 1 := by
  subst h1
  refine ⟨by norm_num [Matrix.det_fin_two], le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, 1 / 3] ![-3, -3])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![0]))⟩
  ext i j
  fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
<|/tool|>
<|A|>det=0,rank=1<|/A|><|endoftext|>
```

```record
stage: 32.12
lane: stage32_linear_assembly_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 177
---
Computational Linear Algebra Assembly. Assemble det and rank of A. Given A=[[6,6],[−5,−2]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![6, 6; -5, -2]) : A.det = 18 ∧ A.rank = 2 := by
  subst h1
  exact ⟨by norm_num [Matrix.det_fin_two], Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two]))⟩
<|/tool|>
<|A|>det=18,rank=2<|/A|><|endoftext|>
```

```record
stage: 32.12
lane: stage32_linear_assembly_edge
seed: 91
source: sampler
tool: lean
kind: value
tokens: 269
---
Assemble det and rank of A. Use the stated data: A=[[−4,4],[4,−4]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![-4, 4; 4, -4]) : A.det = 0 ∧ A.rank = 1 := by
  subst h1
  refine ⟨by norm_num [Matrix.det_fin_two], le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, -1] ![-4, 4])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![0]))⟩
  ext i j
  fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
<|/tool|>
<|A|>det=0,rank=1<|/A|><|endoftext|>
```

```record
stage: 32.12
lane: stage32_linear_assembly_edge
seed: 359
source: sampler
tool: lean
kind: value
tokens: 176
---
Degenerate computational Linear Algebra Assembly: Assemble det and rank of A. Data: A=[[2,0],[3,1]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![2, 0; 3, 1]) : A.det = 2 ∧ A.rank = 2 := by
  subst h1
  exact ⟨by norm_num [Matrix.det_fin_two], Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two]))⟩
<|/tool|>
<|A|>det=2,rank=2<|/A|><|endoftext|>
```

```record
stage: 32.12
lane: stage32_linear_assembly_edge
seed: 164
source: sampler
tool: lean
kind: value
tokens: 277
---
Degenerate computational Linear Algebra Assembly: Assemble det and rank of A. Data: A=[[−2,−2],[1,1]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![-2, -2; 1, 1]) : A.det = 0 ∧ A.rank = 1 := by
  subst h1
  refine ⟨by norm_num [Matrix.det_fin_two], le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, -1 / 2] ![-2, -2])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![0]))⟩
  ext i j
  fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
<|/tool|>
<|A|>det=0,rank=1<|/A|><|endoftext|>
```

W-API2 (ruling 6): the Python half `det_rank` prints `(A.det(), A.rank())`, or the rank as the length of `.rowspace()` or `.columnspace()`.

```lane
stage: 32.12
lane: stage32_linear_assembly stage32_linear_assembly_edge
tool: python
type: record
read: det=$0,rank=$1 => ($0, $1)
exclude: search('^Solve this', q)
op: det_rank(d1)
```

```record
stage: 32.12
lane: stage32_linear_assembly
seed: 3
source: sampler
tool: python
kind: value
tokens: 82
---
Compute exactly. Assemble det and rank of A. Inputs: A=[[2,−4],[−1,3]].
Use Python.
<|tool|>python
import sympy
A = sympy.Matrix([[2, -4], [-1, 3]])
print((A.det(), A.rank()))
<|/tool|>
<|A|>det=2,rank=2<|/A|><|endoftext|>
```

```record
stage: 32.12
lane: stage32_linear_assembly
seed: 9
source: sampler
tool: python
kind: value
tokens: 86
---
Assemble det and rank of A. Data: A=[[−1,−2],[−4,−4]].
Use Python.
<|tool|>python
import sympy
A = sympy.Matrix([[-1, -2], [-4, -4]])
print((A.det(), len(A.columnspace())))
<|/tool|>
<|A|>det=−4,rank=2<|/A|><|endoftext|>
```

```record
stage: 32.12
lane: stage32_linear_assembly_edge
seed: 32
source: sampler
tool: python
kind: value
tokens: 85
---
Assemble det and rank of A. Here A=[[−3,−4],[−2,5]].
Use Python.
<|tool|>python
import sympy
A = sympy.Matrix([[-3, -4], [-2, 5]])
print((A.det(), len(A.rowspace())))
<|/tool|>
<|A|>det=−23,rank=2<|/A|><|endoftext|>
```

```record
stage: 32.12
lane: stage32_linear_assembly_edge
seed: 55
source: sampler
tool: python
kind: value
tokens: 90
---
Computational Linear Algebra Assembly. Assemble det and rank of A. Given A=[[−3,−4],[5,−2]].
Use Python.
<|tool|>python
import sympy
A = sympy.Matrix([[-3, -4], [5, -2]])
print((A.det(), len(A.rowspace())))
<|/tool|>
<|A|>det=26,rank=2<|/A|><|endoftext|>
```

## 6. Contract check

**Python.** One line of computation. The question fixes it.

**Lean.** The statement is fixed per substage. The proof has one certificate
shape per rank, chosen by the data exactly as the DSL `gate:` lines choose, and
inside a shape every constant is a canonical function of A (F-9 to F-11). So
nothing in the proof is a hidden choice.

Hidden choices found:

1. B-1: `Solve this computational Linear Algebra Assembly. Values: A=…` never
   says the answer is det and rank (32.12), and `Solve this row Reduction
   Operations. Values: A=…` does not say reduced (32.6: REF is not unique).
   `exclude:`. In 32.9 (`Solve this rank and Nullity.`) the subject names the
   target, so the template stays.
2. Nullity: `A.shape[1] - rank` (the DSL's `3−r`) and the kernel dimension
   (Lean) agree by the rank-nullity theorem, which the Lean proof uses. Two
   spellings of one value, not a choice.

Template groups (STYLE.md §6.1): each substage is one group of two lanes with
one tool; no group mixes a tool lane with a `none` or `beside` lane.

## 7. Phrase classes

The production bank of STYLE.md §2.1 applies. If the bank grows, exclude
"without sympy's rref" or "by Gaussian elimination in code" (32.6 calls
`rref()`), and for Lean "using `decide`" (ℚ, F-1).

## 8. Beside-stage requirements

Band-wide B-1 to B-5, B-12 and B-13 are in [the main file](linear-algebra-1.md#8-beside-stage-requirements).
Specific to this family:

| id | requirement for the sibling stage | blocks the tool record? | evidence |
|---|---|---|---|
| B-3 | 32.12 never draws the zero matrix (or answers it with rank 0). The redraw guard `if a != [[0, 0], [0, 0]]` (`:1333`) compares the tuple of tuples from `_rmat` with a list of lists, so it is always true; a zero draw reaches `assert rank == (2 if det != 0 else 1)` (`:1342`) and raises. | No (the crash drops the draw; no record is wrong) | Pilot reproduced `AssertionError (((0, 0), (0, 0)), 0, 0)` with an RNG whose `randint` returns 0. Rate about (1/13)⁴ ≈ 3.5e-5 per draw; none in seeds 1-400. |
| B-8 | 32.6 brackets a rational divisor: `R2←R2÷48/7=[0,1]` reads as `(R2÷48)/7`. `_par` (`:56-64`) brackets only negatives; the line at `:405` needs `_grp`. | No (DSL trace only) | §3 seed 1 |
| B-9 | 32.6's identity answer is a minority. | No: the answer is not in the question; the modal answer is a guessability risk for both channels, not a wrong record. | Seeds 1-400: `[[1,0],[0,1]]` is 155/325 standard (47.7%) and 44/75 edge (58.7%) answers. The generator comment (`:367-369`) targets "identity a MINORITY (<0.55)". |
| B-10 | 32.12's rank-1 lemma shows why A ≠ 0 (`lemma: L_rank det=0 → rank=1` asserts it; B-3 shows the generator can draw 0), and the trace carries no constant lines. | No (DSL trace only) | §3 seed 67: the `verified_by`, `assemble` and `qed` lines are identical on every draw. |

## 9. Conventions

The pilot's C-19 to C-23 are resolved in [STYLE.md Appendix A.3](../STYLE.md#a3-bands-31)
(all adopted). Family-specific conventions beyond STYLE.md:

- **F-9. Rank-2 certificate (2×3).** The first nonzero minor in the order (0,1),
  (0,2), (1,2), the DSL's order (pilot C-19). The `norm_num` list carries
  `Matrix.cons_val_two` on every 2×3 record. Reason: without it a minor that
  uses column 2 leaves `![-4, 0, -7] 2` unreduced (measured: 32.9 edge seed 55
  failed the first v1 sweep with `unsolved goals ⊢ ¬-(5 * ![-4, 0, -7] 2) + ![-5, 0, -7] 2 * 4 = 0`);
  one lemma list per lane, so it is always present. Rejected: a lemma list that
  depends on the minor (a hidden choice), and a 3×2 right inverse (a rational
  matrix the model must compute).
- **F-10. Rank-1 certificate.** `Matrix.vecMulVec w base` with `w[base] = 1`,
  `w[other] = A[other][pivot] ÷ A[base][pivot]` (pilot C-20), joined to the
  bound by `(congrArg Matrix.rank ?_).trans_le` (v2; v1 wrote
  `le_trans (le_of_eq (congrArg Matrix.rank ?_))`, 4-7 tokens longer). Lower
  bound: the 1×1 submatrix `![base] ![pivot]`, written as the term
  `(Matrix.rank_of_isUnit _ …).symm.trans_le (Matrix.rank_submatrix_le _ ![base] ![pivot])`
  inside the same `refine` (v2.1; v2 left it as a second goal with `rw` and
  `simp`, 11 tokens longer).
- **F-11. The rank fact is shared by `refine (fun h2 => ⟨h2, ?_⟩) ?_`.**
  Reason: the proof begins with `subst h1`, after which A has no name;
  `have h2 : A.rank = r` is then impossible without writing the literal again.
  The lambda keeps the rank proof once and hands its result to the nullity
  goal. Rejected: the pilot's `have r : A.rank = 2` before any `subst`, and
  repeating the matrix literal with a type ascription (about 40 more tokens,
  and the literal twice).
- **F-12. 32.12 rank 2 on A itself.** `Matrix.rank_of_isUnit` applies to the
  square A directly, and its `Fintype.card (Fin 2)` is accepted as `2` by
  evaluation, so no `simp` follows (v2.1). Rejected: the pilot's
  `Matrix.rank_submatrix_le A id ![0, 1]` detour (the identity submatrix of a
  2×2); v2's `constructor` with two bullets (9 tokens longer than one
  anonymous constructor).
- **F-14. Nullity in one rewrite.** `rw [← Nat.add_left_cancel_iff,
  LinearMap.finrank_range_add_finrank_ker, ← Matrix.rank, h2]` then `simp`.
  Rejected: v1's `apply Nat.add_left_cancel` plus the same `rw` (one line more);
  `linarith` over `LinearMap.finrank_range_add_finrank_ker` (does not
  elaborate without the matrix literal written again).

## 10. Open questions for the maintainer

1. **Lean length for rank.** Lean records are 2.2-3.5 times the Python record,
   and most of the added tokens are certificate lines that do not change
   between draws of one rank. STYLE.md §6.1 says length does not fail the probe
   (R5, R9), so both substages are Lean. Nothing to decide unless the pilot
   shows the certificate lines crowd out the value.
2. **32.12 rank-1 instances are rare** (13 of 400 draws). The Lean records for
   them are the long shape.

## 11. Not verified

- Lint run, v2.2, 2026-09-26 (W-LA), with Lean on the 3070:
  `OMP_NUM_THREADS=1 flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py band-32-linear-algebra/linear-algebra-1.md band-32-linear-algebra/linear-algebra-1-rank.md band-32-linear-algebra/linear-algebra-1-decision-lanes.md --jobs 1`
  printed `SUMMARY FAIL (v2 rules): admissible records 87 (87 pass, 0 fail;
  python 12/12, lean 75/75), beside design exemplars (NOT admissible) 10/10,
  controls 0/0, violations 1`, exit 1. It kernel-checked 186 Lean bodies with
  their `u`, exclusivity and hole-type theorems, and 719 L86 probes (one
  emitted record per outcome, bind line and question template). The one
  violation is L66 on 32.8: `exclude: search('Compute the inverse', q)`
  rejects 352/400 draws, and REVIEW-2 M-14 needs a maintainer ruling in STYLE §0
  for that. None exists; S22 escalates it (decision-lanes §10 item 1). The
  v2.1 runs below are history.
- Lint run, the gate for the three band-32 files, v2.1, 2026-09-26 (W2E):
  `OMP_NUM_THREADS=1 flock /tmp/olympiad-phaseB-local.lock ./.venv/bin/python scripts/trace_design/lint_records.py --jobs 2 --no-cache`
  on the three files together printed `SUMMARY PASS (v2 rules): admissible
  records 95 (95 pass, 0 fail; python 20/20, lean 75/75), beside design
  exemplars (NOT admissible) 0/0, controls 0/0, violations 0`, exit 0. The run
  kernel-checks every Lean body, every `u` theorem and every `refute:` theorem
  on the 3070, and runs every program twice. What it proves is the records; it
  does not prove the claims marked unverified below.
- The v2.1 proof forms of 32.9 and 32.12 were kernel-checked on every admitted
  draw of seeds 1-400 (400 and 359 draws; 19 probe files of at most 40
  theorems on the 3070, no error, no warning, clean axioms). The rank-0 form
  of that probe was the one-line `Matrix.ext` variant, which L46 then
  rejected (untyped `fun i j`); the rank-0 records keep the v2 form, which
  was checked on the rank-0 records only (51 + 5 rank-0 draws in the seeds).
- No drawn 32.9 instance has a zero first row (base row 1), and no rank-1
  instance in seeds 1-400 has its pivot in column 2. Both follow the same
  rules; a hand-made `!![0, 0, 3; 0, 0, -6]` body closed in v1 exploration, not
  in v2 form.
- B-9's rate is from seeds 1-400 at difficulty 1.0 only.
- Everything in the main file's §11 applies here too.
