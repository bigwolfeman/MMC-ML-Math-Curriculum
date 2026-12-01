# Band D — Stages 54.x (Linear Algebra), 55.x (Algorithms), 56.x (Abstract Algebra)

Builders: `_build_linear_algebra_data` (rounded_closure.py:1765),
`_build_algorithms_data` (:1897), `_build_abstract_algebra_data` (:2043).
Shared defects apply.

## 1. Diagnosis

### 54.x — triage highlight "7/11 constant" confirmed
| Stage | Title | Ans | Defect beyond shared |
|---|---|---|---|
| 54.1 | Rank Nullity | 3 | `rank=`, `nullity=` printed in question (D2) |
| 54.2 | Diagonalization Gate | 1 | constant `diagonal`; matrix is BUILT diagonal from the printed eigenvalues — nothing gated |
| 54.2.1 | Diagonal Eigenbasis | 1 | constant `diagonalizable`; `diagonalizable=True` hardcoded in item |
| 54.2.2 | Eigenbasis Size Gate | 2 | `basis_size=`, `diagonalizable=` printed |
| 54.2.3 | PDP Reconstruction | 1 | constant `reconstructed`; A printed alongside P,D,P⁻¹ |
| 54.2.4 | Repeated Eigen Gate | 1 | `diagonalizable=` printed |
| 54.2.5 | Nondiagonalizable Block | 1 | constant `blocked` — the lane exists to say "blocked" |
| 54.3 | Projection Orthogonality | 1 | constant `orthogonal`; u restricted to x-axis so projection is trivially [v0,0] |
| 54.4 | Definiteness | 3 | `class=` printed in question (verdict copy) |
| 54.5 | Change of Basis | 1 | constant `coordinates_valid`; `vector=` (the actual answer) printed |
| 54.6 | Matrix Factorization | 1 | constant `factorized`; A, L, U all printed |
| 55.1 | Recurrence Induction | 3 | `triangular=` printed (D2) |
| 55.2 | BFS Reachability | 3 | `reachable=[...]` printed; answer = its length |
| 55.3 | Topological Ordering | 1 | constant `acyclic`; `order=` printed and never validated in trace |
| 55.4 | Shortest Path | 3 | `distances=` printed; answer = last entry (copy) |
| 55.5/.1 | Coin Change DP | 3/4 | `ways=` printed (D2) |
| 55.5.2 | Grid Path DP | 4 | `ways=` printed |
| 55.5.3 | Bounded Knapsack | 4 | `best=` printed |
| 55.5.4 | LCS Table | 3 | `length=` printed |
| 55.6 | Finite Automata | 2 | `accepted=` printed (verdict copy) |
| 56.1 | Orbit Stabilizer II | 3 | `orbit=[...]` printed; answer = its length |
| 56.2 | Sylow-Lite | 1 | constant `valid`; the claimed `count=` is stated but never tested against n≡1 mod p ∧ n∣cofactor |
| 56.3 | Quotient Groups II | 3 | `cosets=` printed; answer derivable by counting printed list |
| 56.4 | Ideals/Quotient Rings | 3 | `quotient_size=` printed = answer (copy) |
| 56.5 | Toy Field Extensions | 1 | constant `reduced`; `product_reduced=` printed |
| 56.6 | Irreducibility II | 3 | `roots=` printed; verdict = emptiness of printed list |

Sample quote (band_54/stage_54.2.md): three different matrices, answer
`diagonal` every time; the "singular gate" flavor word in the question is
hash-chosen noise.

## 2. Lane redesign

### 54.x
- **54.2 family (6 substages → 2).** The six lanes are one decision
  procedure: for a 2×2 upper-triangular A, read eigenvalues off the
  diagonal; if distinct → diagonalizable; if repeated → diagonalizable iff
  the off-diagonal entry is 0. Answer = eigenvalues + verdict, e.g. `2,3`
  or `2,2:blocked`. Keep TWO substages: (a) eigen-decision (absorbs 54.2,
  .1, .2, .4, .5 — the Jordan-block reject is the ≤15% lane, on data);
  (b) 54.2.3 PDP reconstruction, answer = the four entries of A computed
  by two shown matrix multiplications (P unitriangular so P⁻¹ is exact).
- **54.1**: question states the matrix ONLY; answer = `rank,nullity` pair.
- **54.3**: general small u (not axis-aligned): answer = projection vector
  as exact fractions; orthogonality is the `check:` (residual·u=0).
- **54.4**: keep 3-way verdict (varies, real skill); question states
  matrix only; trace computes a₁₁, det, applies the sign rules.
- **54.5**: answer = the mapped vector (B·coords), computed by two dot
  products.
- **54.6**: answer = solve Ly=b by forward substitution (y varies), or
  reconstruct A entries; either way computed in-trace.

### 55.x
- **55.1**: answer = n(n+1)/2 with the induction skeleton instantiated:
  base P(1), step P(k)→P(k+1) with the actual algebra line, then eval at
  the sampled n.
- **55.2**: answer = |reachable|; trace = frontier ledger (one line per
  BFS level). Question gives edges + start only.
- **55.3**: answer = a topological order (canonical: Kahn with min-vertex
  tie-break, so the answer is unique and checkable), or `cycle` for the
  reject lane. Fixes the constant `acyclic`.
- **55.4**: answer = dist(target); trace = per-vertex relaxation ledger.
- **55.5 family**: keep all four DP lanes (real, varied) — the fix is
  purely (a) strip answers from surfaces, (b) show the DP row(s) as
  `eval:` lines. Grid/LCS tables can exceed the line budget — show only
  the final row (grid) or the running best (LCS) plus the recurrence line;
  cap sizes so one row fits (cols ≤ 6).
- **55.6**: answer = the final state AND accept verdict (`q0:accepted`);
  trace = state ledger over the word.

### 56.x
- **56.1**: answer = |orbit| via orbit-stabilizer: enumerate stabilizer
  (small), divide. Question gives the action data only.
- **56.2**: becomes a real Sylow filter: answer = the SET of admissible
  n_p (divisors of the cofactor that are ≡1 mod p). Varies: |G|=12,p=2 →
  `1,3`; |G|=45,p=3 → `1`. Reject-style lane: claimed count fails a
  condition, answer names the failed gate value.
- **56.3/56.4**: answer = quotient size, computed as n/|subgroup| with the
  subgroup enumerated in-trace (n≤12 so it fits); question states n and d
  only.
- **56.5**: answer = reduced product coefficients, with the polynomial
  multiplication and the x²≡−1 reduction shown.
- **56.6**: answer = the roots found (`1` or `0,2`) or `irreducible`;
  root scan shown as one eval line per candidate (p≤5).
- **Dies:** 54.2.1/.2/.4/.5 (absorbed), 55.5 vs 55.5.1 duplicate coin
  lanes (identical code — merge).

## 3. Exemplar traces (arithmetic verified)

### 54.1 rank/nullity

Q: "A = [[1,2],[2,4]]. Give rank and nullity."
```text
<|0|> given: A=[[1,2],[2,4]]
<|1|> goal: rank(A), nullity(A)
<|2|> eval: det=1·4−2·2=4−4=0
<|3|> gate: det=0 → rank<2
<|4|> gate: row1=(1,2)≠(0,0) → rank≥1
<|5|> rw: rank=1, nullity=2−1=1
<|6|> check: 2·(1,2)=(2,4) ✓
<|7|> answer: 1,1
```
Second: A=[[1,2],[0,3]]: det=3≠0 → rank 2, nullity 0, answer `2,0`.

### 54.2 eigen-decision (merged family)

Q: "A = [[2,1],[0,2]]. Give the eigenvalues and state whether A is
diagonalizable."
```text
<|0|> given: A=[[2,1],[0,2]]
<|1|> goal: eigenvalues; diagonalizable?
<|2|> rw: triangular → λ=2,2
<|3|> gate: repeated λ=2 → need 2 eigenvectors
<|4|> eval: A−2I=[[0,1],[0,0]], rank=1
<|5|> rw: dim ker(A−2I)=2−1=1<2
<|6|> check: (A−2I)·(1,0)=(0,0) ✓, only 1 independent
<|7|> answer: 2,2:blocked
```
Diagonalizable sample: A=[[2,1],[0,3]] → λ=2,3 distinct →
`gate: 2≠3 → diagonalizable`, answer `2,3`.

### 54.2.3 PDP reconstruction

Q: "P=[[1,1],[0,1]], D=diag(2,3). Compute A = P·D·P⁻¹."
```text
<|0|> given: P=[[1,1],[0,1]], D=[[2,0],[0,3]]
<|1|> goal: A=PDP⁻¹
<|2|> rw: P⁻¹=[[1,−1],[0,1]]
<|3|> eval: PD=[[1·2,1·3],[0,3]]=[[2,3],[0,3]]
<|4|> eval: (PD)P⁻¹=[[2,−2+3],[0,3]]=[[2,1],[0,3]]
<|5|> check: P·P⁻¹=[[1,0],[0,1]] ✓
<|6|> answer: 2,1,0,3
```
(Verified: A=[[2,1],[0,3]].)

### 54.3 projection

Q: "Project v=(3,4) onto u=(2,0); give the projection vector."
```text
<|0|> given: u=(2,0), v=(3,4)
<|1|> goal: proj_u(v)
<|2|> eval: v·u=3·2+4·0=6
<|3|> eval: u·u=2·2=4
<|4|> rw: coeff=6/4=3/2
<|5|> eval: proj=(3/2)·(2,0)=(3,0)
<|6|> check: (v−proj)·u=(0,4)·(2,0)=0 ✓
<|7|> answer: 3,0
```

### 54.4 definiteness (verdict lane)

Q: "Classify the quadratic form of A=[[2,0],[0,−3]]: positive definite,
semidefinite, or indefinite."
```text
<|0|> given: A=[[2,0],[0,−3]]
<|1|> goal: definiteness class
<|2|> eval: a11=2>0
<|3|> eval: det=2·(−3)−0=−6
<|4|> gate: det=−6<0 → mixed signs
<|5|> check: q(1,0)=2>0, q(0,1)=−3<0 ✓
<|6|> answer: indefinite
```
The `check:` exhibits WITNESS VECTORS for both signs — that is the actual
certificate of indefiniteness, and it varies with the sample.

### 55.1 induction with instantiation

Q: "Using 1+2+⋯+k = k(k+1)/2, compute 1+2+⋯+6."
```text
<|0|> given: T(k)=k(k+1)/2, n=6
<|1|> goal: T(6)
<|2|> use: base: T(1)=1·2/2=1
<|3|> use: step: T(k+1)=T(k)+(k+1)=k(k+1)/2+(k+1)=(k+1)(k+2)/2
<|4|> eval: T(6)=6·7/2=42/2=21
<|5|> check: 21−15=6, T(5)=5·6/2=15 ✓
<|6|> answer: 21
```

### 55.2 BFS frontier ledger

Q: "Undirected graph on {0,1,2,3} with edges {0−1, 0−2, 2−3}. How many
vertices are reachable from 0?"
```text
<|0|> given: V={0,1,2,3}, E={0−1,0−2,2−3}, start=0
<|1|> goal: |reach(0)|
<|2|> eval: level0={0}
<|3|> eval: level1={1,2}  [0−1,0−2]
<|4|> eval: level2={3}  [2−3]
<|5|> rw: reach={0,1,2}∪{3}, |reach|=4
<|6|> check: frontier empty ✓
<|7|> answer: 4
```
Second: edges {1−2, 2−3}, start 1 → levels {1},{2},{3} → answer 3 (vertex
0 isolated).

### 55.4 shortest path with competing routes

Q: "Directed edges 0→1 (w=5), 0→2 (w=3), 2→1 (w=1). Shortest distance
0→1?"
```text
<|0|> given: 0→1 w=5, 0→2 w=3, 2→1 w=1, source=0
<|1|> goal: d(1)
<|2|> eval: d(0)=0
<|3|> eval: d(2)=0+3=3
<|4|> eval: direct d(1)=5; via 2: 3+1=4
<|5|> gate: 4<5 → relax
<|6|> check: no edge improves 4 ✓
<|7|> answer: 4
```

### 55.5 coin-change DP (row shown)

Q: "How many ways to make 6 from unlimited coins {1,2} (order
irrelevant)?"
```text
<|0|> given: coins={1,2}, target=6
<|1|> goal: ways(6)
<|2|> eval: coin 1: ways=1,1,1,1,1,1,1  (0..6)
<|3|> eval: coin 2: ways(t)+=ways(t−2)
<|4|> eval: ways=1,1,2,2,3,3,4  (0..6)
<|5|> check: #twos∈{0,1,2,3} → 4 ✓
<|6|> answer: 4
```
The `check:` line is an independent bijection argument, not a restatement.

### 55.5.2 grid paths with a blocked cell

Q: "Count monotone lattice paths in a 3×3 grid from (0,0) to (2,2)
avoiding (1,1)."
```text
<|0|> given: grid 3×3, block=(1,1)
<|1|> goal: paths (0,0)→(2,2)
<|2|> eval: row0=(1,1,1)
<|3|> eval: row1=(1,0,1)  [block]
<|4|> eval: row2=(1,1,2)
<|5|> check: unblocked total=C(4,2)=6, blocked route count 6−4=2 ✓
<|6|> answer: 2
```
(6 total, 4 pass through (1,1)=C(2,1)·C(2,1); 6−4=2 ✓.)

### 55.6 DFA state ledger

Q: "DFA over {a,b}: states {q0,q1}, start q0, accept {q0}, every symbol
toggles the state. Run it on 'aba'."
```text
<|0|> given: start=q0, accept={q0}, δ toggles, w=aba
<|1|> goal: final state; accept?
<|2|> eval: q0 →a q1
<|3|> eval: q1 →b q0
<|4|> eval: q0 →a q1
<|5|> gate: q1∉{q0}
<|6|> check: |w|=3 odd ✓
<|7|> answer: q1:rejected
```

### 56.1 orbit–stabilizer

Q: "Z₆ acts on Z₃ by g·x = x+g mod 3. Compute the orbit size of 0."
```text
<|0|> given: G=Z_6, X=Z_3, g·x=x+g mod 3, point=0
<|1|> goal: |orb(0)|
<|2|> eval: stab(0)={g: g≡0 mod 3}={0,3}
<|3|> rw: |stab|=2
<|4|> use: orbit_stabilizer: |orb|=|G|/|stab|=6/2=3
<|5|> check: orb(0)={0,1,2}, |{0,1,2}|=3 ✓
<|6|> answer: 3
```

### 56.2 Sylow filter (real constraints)

Q: "|G|=12, p=2. List all values n₂ can take."
```text
<|0|> given: |G|=12, p=2
<|1|> goal: admissible n_2
<|2|> rw: 12=4·3, cofactor m=3
<|3|> use: sylow: n_2∣3 ∧ n_2≡1 (mod 2)
<|4|> eval: divisors(3)={1,3}
<|5|> gate: 1≡1 ✓; 3≡1 (mod 2) ✓
<|6|> check: 1·4∣12 ✓
<|7|> answer: 1,3
```
Second: |G|=45, p=3 → cofactor 5, divisors 1,5; 5≡2 (mod 3) ✗ → answer 1.

### 56.5 toy field extension

Q: "Work in F_p[x]/(x²+1) with p=3. Multiply (x+2)(2x+1) and reduce."
```text
<|0|> given: p=3, modulus=x²+1, a=x+2, b=2x+1
<|1|> goal: a·b reduced
<|2|> eval: (x+2)(2x+1)=2x²+x+4x+2=2x²+5x+2
<|3|> rw: mod 3 → 2x²+2x+2
<|4|> sub: x²≡−1≡2 → 2·2+2x+2=2x+6
<|5|> rw: 6≡0 (mod 3) → 2x
<|6|> check: coeffs (0,2), deg<2 ✓
<|7|> answer: 2x
```
(Verified: product reduces to 2x.)

### 56.6 irreducibility by root scan

Q: "Is x²+1 irreducible over the field with p=3 elements?"
```text
<|0|> given: p=3, f(x)=x²+1
<|1|> goal: roots in F_3, or irreducible
<|2|> eval: f(0)=1≠0
<|3|> eval: f(1)=2≠0
<|4|> eval: f(2)=4+1=5≡2≠0
<|5|> gate: deg 2, no roots → no linear factor
<|6|> qed: 3 candidates exhausted
<|7|> answer: irreducible
```
Reducible sample: p=2, f=x²+1: f(1)=2≡0 → root 1 → answer `1` (the root),
with `check: (x+1)²=x²+2x+1≡x²+1 (mod 2) ✓`.

## 4. Coverage report (54–56)

- **54 missing:** eigenvector extraction from a char-poly (only reading
  diagonals now); 2×2 inverse/determinant as a standalone; linear-system
  solve (the most transferable LA skill — absent from the whole band).
- **55 missing:** binary search invariant, greedy exchange argument,
  simple complexity counting. 55.3's uniqueness convention (Kahn +
  min-tie-break) must be stated in the question or the answer is
  non-deterministic — same defect class as the stage-6.3 factoring-order
  bug.
- **56 missing:** homomorphism/kernel computation, cosets outside Z_n,
  group-order element arguments (Lagrange as a gate exists implicitly in
  56.1 only).
- **Duplicates:** 55.5 ≡ 55.5.1 (same code, same coin pools — merge);
  56.3 vs 56.4 differ only in the word group/ring — merge or
  differentiate by adding ring multiplication content to 56.4.
- **Teaches nothing (fold):** 54.2.1, 54.2.2, 54.2.4, 54.2.5.

## 5. Cert-oracle notes

All `la_*`, `alg_*`, `aa_*` ops in oracles/rounded_closure.py:
**ORACLE-UPDATE** (b64 → question recompute). Notable donors:
`alg_dp_coin_change`, `alg_dp_grid_paths`, `alg_shortest_path`,
`alg_topological_order`, `aa_orbit_stabilizer`, `aa_field_extension_poly_mul`
already contain full recomputation and can certify the new answers from
question parameters alone (C1) plus the trace's final `eval:` row (C2).
NEW-OP: `la_eigen_decision` (triangular 2×2 eigen + geometric-multiplicity
verdict), `alg_topo_canonical` (recompute Kahn-with-min-tie-break and
require exact order match), `aa_sylow_admissible_set` (recompute the
filtered divisor set — the current `aa_sylow_count_constraints` only
sanity-checks a HANDED count, it never derives the set).
