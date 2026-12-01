# Family 32/33 — linear_algebra.py (stages 32.1–32.12, 33.1–33.12)

## 1. Family map

One shared skeleton `_LinearAlgebraBase.generate` (linear_algebra.py:107-146);
24 per-substage builders `_b_*` (lines 154-559); specs 562-587.
- 32.x computational: vector ops, dot/norm, matrix affine, matmul, linear
  system, rref, determinant, inverse, rank-nullity, image, span, assembly.
- 33.x conceptual: independence, basis/dim, change of basis, eigenvalues,
  eigenvector, diagonalization, projection, Gram-Schmidt, least squares,
  quadratic form, positive definite, assembly.
- Oracle: `certification/oracles/linear_algebra.py` — parses
  `given: family=...` k=v pairs, recomputes with `utils/exact_linear`,
  reads claimed answer from the `prove_leaf: ... answer=` line.

## 2. Diagnosis

**`_rng` is literally unused in every builder** — the parameter is named
`_rng` and never touched. Data is hardcoded per case branch
(edge/zero/singular/boundary/wide/standard): ≤6 fixed instances per substage.
INDEX: 4-5 distinct answers/20 for most; 33.5=1, 33.6=1, 32.11=2, 33.1=2,
33.11=2.

**The answer is delivered by `prove_leaf`, not derived.** Trace shape
(quoting stage 33.6 sample 0):

```text
<|0|> given: family=diagonalization; A=(('3', '0'), ('0', '1')); P=(('1', '0'), ('0', '1')); D=(('3', '0'), ('0', '1'))
<|2|> signals: exact_fraction_arithmetic check=linear_diagonalization
<|5|> claim: P0 structured givens are machine-readable
<|6|> prove_leaf: L_alg linear_diagonalization answer=yes
<|9|> check: linear_diagonalization independently recomputes the answer
<|0|> answer: yes            ← step-token wrap past <|9|>
```

No arithmetic anywhere. The `check:` line is a *promise* that someone else
computes ("independently recomputes the answer" — 4+ word prose, fails the
DSL prose guard).

**Tautological/degenerate math:**
- 33.6 diagonalization (line 462-463): `a = P·D·P⁻¹` is *constructed*, then
  `result = P·D·P⁻¹ == a` — always True. Answer constant "yes". The lane
  verifies nothing.
- 33.5 eigenvector: every hardcoded (A,λ,v) triple is valid → answer constant
  "yes". No falsifying instance exists.
- 33.4 eigenvalues: only diagonal matrices — the "eigenvalue computation" is
  reading the diagonal. No characteristic polynomial is ever exercised.
- 32.12/33.12 assemblies recompute det/rank/eigen of the same fixed matrices.

**Serialization noise:** answers like `(('3', '0'), ('0', '1'))` — nested
Python-repr tuples of strings. High token cost, zero math signal.

## 3. Exemplar traces (new grammar)

Matrix literal convention: `[[a,b],[c,d]]` rows; fractions `p/q`. All
arithmetic verified (50/50 script pass).

### 32.4 matrix multiplication (2×2, entries shown)

Q: `A=[[1,2],[0,−1]], B=[[3,1],[2,4]]. Compute AB.`
```text
<|0|> given: A=[[1,2],[0,−1]], B=[[3,1],[2,4]]
<|1|> goal: AB
<|2|> gate: cols(A)=2=rows(B) ✓
<|3|> eval: r1=[1·3+2·2, 1·1+2·4]=[7,9]
<|4|> eval: r2=[0·3−1·2, 0·1−1·4]=[−2,−4]
<|5|> check: AB[0][0]=3+4=7 ✓
<|6|> answer: [[7,9],[−2,−4]]
```
Reject draw (≤15%): `gate: cols(A)=3≠rows(B)=1 ✗` → `answer: rejected:incompatible_dimensions`.

### 32.5 linear system (elimination shown)

Q: `Solve 2x+y=7, x−y=2.`
```text
<|0|> given: 2x+y=7, x−y=2
<|1|> goal: (x,y)
<|2|> rw: add → 3x=9
<|3|> rw: x=9÷3=3
<|4|> sub: x=3 → 3−y=2
<|5|> rw: y=3−2=1
<|6|> check: 2(3)+1=7 ✓, 3−1=2 ✓
<|7|> answer: (3,1)
```
Inconsistent draw: `rw: subtract → 0=1 ✗` → `answer: rejected:inconsistent_system`.
Underdetermined draw: `rw: subtract → 0=0` + `gate: rank=1<2` → `rejected:nonunique_system`.

### 32.7 determinant (3×3 cofactor expansion)

Q: `A=[[2,−1,0],[1,3,2],[0,5,1]]. Compute det(A).`
```text
<|0|> given: A=[[2,−1,0],[1,3,2],[0,5,1]]
<|1|> goal: det(A)
<|2|> eval: M11=3·1−2·5=−7
<|3|> eval: M12=1·1−2·0=1
<|4|> eval: M13=1·5−3·0=5
<|5|> rw: det=2(−7)−(−1)(1)+0(5)
<|6|> eval: det=−14+1+0=−13
<|7|> check: −14+1=−13 ✓
<|8|> answer: −13
```
2×2 variant: `det=4·5−7·2=20−14=6`.

### 32.8 inverse (via det + adjugate, product check)

Q: `A=[[2,1],[5,3]]. Compute A⁻¹.`
```text
<|0|> given: A=[[2,1],[5,3]]
<|1|> goal: A⁻¹
<|2|> eval: det=2·3−1·5=1
<|3|> gate: det=1≠0 → invertible
<|4|> rw: A⁻¹=(1/1)[[3,−1],[−5,2]]
<|5|> check: A·A⁻¹ r1=[2·3−1·5, −2+2]=[1,0] ✓
<|6|> answer: [[3,−1],[−5,2]]
```
Singular draw: `eval: det=1·4−2·2=0` + `gate: det=0 ✗` → `rejected:singular_matrix`.

### 33.4 eigenvalues (characteristic polynomial, non-diagonal A)

Q: `A=[[4,2],[1,3]]. Find the eigenvalues.`
```text
<|0|> given: A=[[4,2],[1,3]]
<|1|> goal: eigenvalues of A
<|2|> eval: tr=4+3=7
<|3|> eval: det=4·3−2·1=10
<|4|> rw: λ²−7λ+10=0
<|5|> rw: (λ−2)(λ−5)=0
<|6|> check: 2+5=7 ✓, 2·5=10 ✓
<|7|> answer: 2,5
```

### 33.5 eigenvector verification (both verdicts reachable)

Q: `A=[[4,2],[1,3]], λ=5, v=[2,1]. Is v an eigenvector for λ?`
```text
<|0|> given: A=[[4,2],[1,3]], λ=5, v=[2,1]
<|1|> goal: Av=λv?
<|2|> eval: Av=[4·2+2·1, 1·2+3·1]=[10,5]
<|3|> eval: λv=[5·2,5·1]=[10,5]
<|4|> eq_iff: eigenvector ← [10,5]=[10,5] ✓
<|5|> gate: v≠[0,0] ✓
<|6|> check: Av−λv=[0,0] ✓
<|7|> answer: yes
```
No-draw: v=[1,1] → `Av=[6,4]` vs `λv=[5,5]`, `eq_iff ... ✗` → `answer: no`.

### 33.6 diagonalization — REDESIGN (kill the tautology)

Question gives A and *claimed* P, D (sometimes wrong, sampled); trace checks
AP = PD column-wise (avoids computing P⁻¹):

Q: `A=[[4,2],[1,3]]. Claimed P=[[2,−1],[1,1]], D=[[5,0],[0,2]]. Verify A=PDP⁻¹.`
```text
<|0|> given: A=[[4,2],[1,3]], P=[[2,−1],[1,1]], D=[[5,0],[0,2]]
<|1|> goal: AP=PD?
<|2|> eval: AP c1=[4·2+2·1, 1·2+3·1]=[10,5]
<|3|> eval: PD c1=[2·5, 1·5]=[10,5]
<|4|> eval: AP c2=[−4+2, −1+3]=[−2,2]
<|5|> eval: PD c2=[−1·2, 1·2]=[−2,2]
<|6|> gate: det(P)=2+1=3≠0 ✓
<|7|> eq_iff: A=PDP⁻¹ ← AP=PD ✓
<|8|> check: AP−PD=[[0,0],[0,0]] ✓
<|9|> answer: yes
```
Wrong-D draw (swap eigenvalue order against P's columns) yields a column
mismatch and `answer: no`.

### 33.9 least squares

Q: `A=[[1],[2],[3]], b=[1,2,2]. Solve the normal equations.`
```text
<|0|> given: A=[[1],[2],[3]], b=[1,2,2]
<|1|> goal: x̂ minimizing |Ax−b|
<|2|> eval: AᵀA=1+4+9=14
<|3|> eval: Aᵀb=1+4+6=11
<|4|> gate: 14≠0 → ÷14
<|5|> rw: x̂=11/14
<|6|> check: 14·(11/14)=11 ✓
<|7|> answer: 11/14
```

### 33.11 positive definiteness (Sylvester, both verdicts)

Q: `A=[[2,1],[1,3]]. Positive definite?`
```text
<|0|> given: A=[[2,1],[1,3]]
<|1|> goal: A≻0?
<|2|> eval: m1=2
<|3|> eval: m2=2·3−1·1=5
<|4|> gate: 2>0 ✓, 5>0 ✓
<|5|> qed: sylvester(m1,m2)>0 → A≻0
<|6|> answer: yes
```
No-draw: `A=[[1,2],[2,1]]` → `m2=1−4=−3`, `gate: −3>0 ✗` → `answer: no`.

Remaining lanes follow directly: 32.1/32.3 componentwise eval lines;
32.2 dot+norm² with per-term products; 32.6 rref with one row-op per `rw:`
line (2×2 or 2×3 only — 10-line budget); 32.9 rank via rref citation
(`fact F1: rref pivots=(0,1) [rw]` → `rank=2, nullity=1`); 32.10 matvec;
32.11 span membership = solve small system (reuses 32.5 shape); 33.1
independence = rank vs count; 33.2 basis = independence + span; 33.3 = solve
Bc=x; 33.7 projection with `residual·u=0` check; 33.8 = 33.7 + subtraction;
33.10 xᵀAx two-step eval.

## 4. Lane redesign

- **Sample real matrices.** Small integer entries (|a|≤9 default, boundary
  draws to ±99), rejection-sample for the lane's needs (invertible /
  singular-by-construction / integer eigenvalues via choosing λ₁,λ₂ and P
  first, then A=PDP⁻¹ — construct forward, ask backward).
- 33.4: build A from sampled integer eigenpairs so the quadratic factors over
  Z; the char-poly trace is then exact.
- 33.6: keep the AP=PD verification form above; sample invalid (P,D) claims
  at ~40% so the verdict carries information.
- 33.5: sample invalid v (not in eigenspace) at ~40%.
- 32.12/33.12 assemblies: answer = the computed pair (e.g. `det=6,rank=2`)
  from a *sampled* matrix, with each leaf computed on its own eval line and
  cited: `fact F1: det=6 [eval]`, `fact F2: rank=2 [rref]`,
  `answer: det=6,rank=2`. No constant strings.
- Kill Python-repr tuple-of-strings serialization; use `[[..],[..]]`.
- `check: <check_id> independently recomputes the answer` (prose, no
  computation) dies everywhere; every check becomes a numeric back-substitution.

## 5. Coverage report

- POOR: no 3×3 systems anywhere; no elementary-row-operation lane that names
  the operation (`R2←R2−2R1`) — that is THE core rref skill; no
  transpose/symmetry lane; no orthogonal-matrix check lane.
- 33.4 diagonal-only eigenvalues means the eigen concept is currently
  untaught — highest-value fix in the family.
- 32.1/32.3 (componentwise add/scale) are near-duplicates of stage-2 skills
  in vector clothing; keep but thin (they converge instantly).
- 33.8 Gram-Schmidt with 2 vectors ≡ 33.7 projection + one subtraction;
  consider folding 33.8 into 33.7 as a deeper draw.
- Assemblies 32.12/33.12 as currently built duplicate 32.7/32.9/33.2/33.4
  on fixed data — after redesign they become the only multi-leaf citation
  traces in the family, which is worth keeping.

## 6. Cert-oracle notes

- `oracles/linear_algebra.py:136-148` parses `given: family=...` semicolon
  k=v pairs and `linear_algebra.py:164` reads the claimed answer from
  `prove_leaf: ... answer=...`; recomputation is real (uses
  `utils/exact_linear`).
- **ORACLE-UPDATE (two mechanical changes):**
  1. answer extraction moves from the `prove_leaf:` line (dies) to the
     `answer:` line or `problem.answer` (already available — prefer it).
  2. the `given:` parser must accept the new matrix literal `[[1,2],[0,−1]]`
     and named scalars, or (preferred) read a structured data dict from
     Problem metadata as proposed for family 31.
- New verdict lanes (33.5/33.6 with sampled invalid claims) give the oracle
  its first refutation-bearing instances in this family — extend
  `_expected_answer`-equivalents to recompute the verdict, not just accept it.
- KEEP-PARSEABLE constraint: `family=` token stays the dispatch key.
