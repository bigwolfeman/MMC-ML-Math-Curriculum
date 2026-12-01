# Trace family: linear_algebra (band 33: independence, bases, eigenvalues and eigenvectors, diagonalization, projections, Gram-Schmidt, least squares, quadratic forms, positive definiteness)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-16, W-LA33); the `lint_records.py` result is in §10.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-LA33 (Spec 03 stage building, T-703). Date: 2026-10-16. Measured at `4a2e379` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is a Lean op lane (STYLE v3.0 §8.5). The ops
are in `ops/lean_linalg.py` (W-LA33). An op reads the question's matrices
and vectors (`dN`) and numbers (`nN`), computes the value or the verdict
itself, and refuses a guess that is not that value (`value_disagrees`) or
that names the other verdict (`verdict_disagrees`). It refuses an instance
the statement does not describe (`op_arg_type`: a singular basis, a P with
no inverse, a D that is not diagonal, a characteristic polynomial with no
two distinct rational roots) before it writes a statement. Band 33 is in
bands 31-84, so a lane is Lean when it passes the probe of STYLE §6.1; all
13 record template groups do (§2), so there is no Python lane here.

**Result.** 30 lanes. 25 `record`, 2 `beside`, 3 `none`. The admission
numbers are in the W-LA33 gate file (N4).

## 1. Substages covered

| id | name | generator | what the statement says |
|---|---|---|---|
| 33.1 | linear independence | `stage33_linear_independence_33_1` (`Stage33LinearIndependenceGenerator`) | `LinearIndependent ℚ ![c1, c2]` with the determinant, or its negation with c2 = k • c1 |
| 33.2 | basis and dimension | `stage33_basis_dimension_33_2` | `Module.finrank ℝ (Submodule.span ℝ (Set.range ![c1, c2]))` is 2 (with independence) or 1 |
| 33.3 | change of basis | `stage33_change_basis_33_3` | `B.mulVec c = x` for the coordinate vector c |
| 33.4 | eigenvalues | `stage33_eigenvalues_33_4` | `spectrum ℚ A = {λ₁, λ₂}` |
| 33.5 | eigenvectors | `stage33_eigenvector_33_5` | `Module.End.HasEigenvector (Matrix.toLin' A) λ v` with A v, or its negation with A v − λ v |
| 33.6 | diagonalization | `stage33_diagonalization_33_6` | `A = P * D * P⁻¹` with A P, or `¬A = P * D * P⁻¹` with A P − P D |
| 33.7 | projections | `stage33_projection_33_7` | `(ℝ ∙ u).starProjection v` read back to `Fin 2 → ℝ` |
| 33.8 | Gram-Schmidt | `stage33_gram_schmidt_33_8` | `InnerProductSpace.gramSchmidt ℝ ![u1, u2]` as the rows of a matrix |
| 33.9 | least squares | `stage33_least_squares_33_9` | the normal equation `(Aᵀ A) x̂ = Aᵀ b` for a one-column A |
| 33.10 | quadratic forms | `stage33_quadratic_form_33_10` | `x ⬝ᵥ A.mulVec x` over ℤ |
| 33.11 | positive definiteness | `stage33_positive_definite_33_11` | `A.PosDef` or `¬ A.PosDef`, with `A 0 0` and `A.det` |
| 33.12 | concept assembly | `stage33_concept_assembly_33_12` | beside: `A.rank` and `spectrum ℚ A` (§4) |
| 33.13 | symmetric eigenvalues | `stage33_symmetric_eigenvalues_33_13` | as 33.4 |
| 33.14 | rational eigenvalues in [0,1] | `stage33_rational_eigenvalues_33_14` | as 33.4 |
| 33.15 | normalized eigenvectors | `stage33_normalized_eigenvector_33_15` | none (§5) |

```coverage
stages: 33.1 33.2 33.3 33.4 33.5 33.6 33.7 33.8 33.9 33.10 33.11 33.12 33.13 33.14 33.15
stage | lane | tool | status | note
33.1 | stage33_linear_independence | lean | record | 71 answers, 314 instances, modal 5%
33.1 | stage33_linear_independence | python | none | W-API2 (ruling 6): the question asks only whether c1, c2 are independent; the DSL answer appends det or k (`yes,det=$0`, `no,k=$0`), a field it does not ask for (W-AA39: an answer with unasked fields is none for Python); the Lean statement carries it as the proof's certificate
33.1 | stage33_linear_independence_edge | lean | record | 42 answers, 74 instances, modal 11%
33.1 | stage33_linear_independence_edge | python | none | W-API2 (ruling 6): the question asks only whether c1, c2 are independent; the DSL answer appends det or k (`yes,det=$0`, `no,k=$0`), a field it does not ask for (W-AA39: an answer with unasked fields is none for Python); the Lean statement carries it as the proof's certificate
33.2 | stage33_basis_dimension | lean | record | 2 answers (a binary verdict), 304 instances, modal `not_basis,dim=1` 52%; no frame predicts the verdict (§6)
33.2 | stage33_basis_dimension | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `basis_dimension(d1, d2)`; 325 draws, 2 answers, 304 instances, modal 52%
33.2 | stage33_basis_dimension_edge | lean | record | 2 answers, 75 instances, modal 53% (as stage33_basis_dimension)
33.2 | stage33_basis_dimension_edge | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `basis_dimension(d1, d2)`; 75 draws, 2 answers, 75 instances, modal 53%
33.3 | stage33_change_basis | lean | record | excluded: the `Solve this change of Basis. Values:` frame, which does not say coordinates in which basis (37/325); 80 answers, 288 instances, modal 3%
33.3 | stage33_change_basis | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `basis_coordinates(d1, d2)`; 325 draws, 80 answers, 325 instances, modal 3%
33.3 | stage33_change_basis_edge | lean | record | excluded: as stage33_change_basis (8/75); 49 answers, 67 instances, modal 4%
33.3 | stage33_change_basis_edge | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `basis_coordinates(d1, d2)`; 75 draws, 55 answers, 75 instances, modal 4%
33.4 | stage33_eigenvalues | lean | record | 110 answers, 322 instances, modal 3%
33.4 | stage33_eigenvalues | python | record | dual lane (W-API2, maintainer ruling 6): `eigenvalue_list(d1)`; 325 draws, 110 answers, 322 instances, modal 3%
33.4 | stage33_eigenvalues_edge | lean | record | 48 answers, 73 instances, modal 5%
33.4 | stage33_eigenvalues_edge | python | record | dual lane (W-API2, maintainer ruling 6): `eigenvalue_list(d1)`; 75 draws, 48 answers, 73 instances, modal 5%
33.5 | stage33_eigenvector | lean | record | excluded: the `Solve this` frame, which states no λ role and no question (33/325); 246 answers, 290 instances, modal 4%
33.5 | stage33_eigenvector | python | none | W-API2 (ruling 6): the question asks only whether v is an eigenvector; the DSL answer appends A v or the residual (`yes,Av=[$0,$1]`, `no,r=[$0,$1]`), a field it does not ask for (W-AA39); `.eigenvects` has no honest host here
33.5 | stage33_eigenvector_edge | lean | record | excluded: as stage33_eigenvector (3/75); 69 answers, 72 instances, modal 3%
33.5 | stage33_eigenvector_edge | python | none | W-API2 (ruling 6): the question asks only whether v is an eigenvector; the DSL answer appends A v or the residual (`yes,Av=[$0,$1]`, `no,r=[$0,$1]`), a field it does not ask for (W-AA39); `.eigenvects` has no honest host here
33.6 | stage33_diagonalization | lean | record | excluded: the `Solve this` frame, which does not say which claim to verify (34/325); 291 answers, 291 instances, modal 0%
33.6 | stage33_diagonalization | python | none | W-API2 (ruling 6): the question asks only to verify A = P D P⁻¹; the DSL answer appends A P or the residual (`yes,AP=..`, `no,R=..`), a field it does not ask for (W-AA39); `.diagonalize` has no honest host here
33.6 | stage33_diagonalization_edge | lean | record | excluded: as stage33_diagonalization (5/75); 69 answers, 70 instances, modal 3%
33.6 | stage33_diagonalization_edge | python | none | W-API2 (ruling 6): the question asks only to verify A = P D P⁻¹; the DSL answer appends A P or the residual (`yes,AP=..`, `no,R=..`), a field it does not ask for (W-AA39); `.diagonalize` has no honest host here
33.7 | stage33_projection | lean | record | excluded: the `Solve this` frame, which does not say which vector goes onto which (30/325); 223 answers, 290 instances, modal 5%
33.7 | stage33_projection | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `vector_projection(d1, d2)`; 325 draws, 241 answers, 320 instances, modal 5%
33.7 | stage33_projection_edge | lean | record | excluded: as stage33_projection (3/75); 65 answers, 72 instances, modal 6%
33.7 | stage33_projection_edge | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `vector_projection(d1, d2)`; 75 draws, 68 answers, 75 instances, modal 5%
33.8 | stage33_gram_schmidt | lean | record | excluded: the `Solve this` frame, which does not say the order or that the result is not normalized (30/325); 282 answers, 290 instances, modal 1%
33.8 | stage33_gram_schmidt | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `gram_schmidt_pair(d1, d2)`; 325 draws, 309 answers, 320 instances, modal 1%
33.8 | stage33_gram_schmidt_edge | lean | record | excluded: as stage33_gram_schmidt (3/75); 71 answers, 72 instances, modal 3%
33.8 | stage33_gram_schmidt_edge | python | record | excluded: the bare `Solve this {subject}. Values:` template (see the Python block); dual lane (W-API2, maintainer ruling 6): `gram_schmidt_pair(d1, d2)`; 75 draws, 74 answers, 75 instances, modal 3%
33.9 | stage33_least_squares | lean | record | 246 answers, 324 instances, modal 2%
33.9 | stage33_least_squares | python | record | dual lane (W-API2, maintainer ruling 6): `least_squares_one_column(d1, d2)`; 325 draws, 246 answers, 324 instances, modal 2%
33.9 | stage33_least_squares_edge | lean | record | 67 answers, 75 instances, modal 4%
33.9 | stage33_least_squares_edge | python | record | dual lane (W-API2, maintainer ruling 6): `least_squares_one_column(d1, d2)`; 75 draws, 67 answers, 75 instances, modal 4%
33.10 | stage33_quadratic_form | lean | record | 139 answers, 324 instances, modal 4%
33.10 | stage33_quadratic_form | python | record | dual lane (W-API2, maintainer ruling 6): `quadratic_form_value(d1, d2)`; 325 draws, 139 answers, 324 instances, modal 4%
33.10 | stage33_quadratic_form_edge | lean | record | 58 answers, 75 instances, modal 4%
33.10 | stage33_quadratic_form_edge | python | record | dual lane (W-API2, maintainer ruling 6): `quadratic_form_value(d1, d2)`; 75 draws, 58 answers, 75 instances, modal 4%
33.11 | stage33_positive_definite | lean | record | 168 answers, 270 instances, modal 2%; wording: none (the `2×2` of the question is a matrix dimension, which `Matrix (Fin 2) (Fin 2) ℚ` states)
33.11 | stage33_positive_definite | python | none | W-API2 (ruling 6): the question asks only whether A is positive definite; the DSL answer appends the leading minors (`yes,m=($0,$1)`), a field it does not ask for (W-AA39)
33.11 | stage33_positive_definite_edge | lean | record | 65 answers, 72 instances, modal 4%
33.11 | stage33_positive_definite_edge | python | none | W-API2 (ruling 6): the question asks only whether A is positive definite; the DSL answer appends the leading minors (`yes,m=($0,$1)`), a field it does not ask for (W-AA39)
33.12 | stage33_concept_assembly | lean | beside | "the dimension of A" is not a defined quantity of a 2x2 matrix; the DSL answer is its rank (`dim=1` on every singular draw), which the question never names (§4, §8 B-1); over 512: the sibling asks two facts with two Mathlib routes, the rank (`Matrix.rank_of_isUnit`, or a factorisation u vᵀ and a nonzero entry) and the spectrum (the characteristic-polynomial proof of 33.4); Mathlib has no shorter route to either
33.12 | stage33_concept_assembly | python | none | W-API2 (ruling 6): as the Lean row: "the dimension of A" is not a defined quantity of a 2x2 matrix (§4, §8 B-1)
33.12 | stage33_concept_assembly_edge | lean | beside | as stage33_concept_assembly (§4, §8 B-1)
33.12 | stage33_concept_assembly_edge | python | none | W-API2 (ruling 6): as the Lean row: "the dimension of A" is not a defined quantity of a 2x2 matrix (§4, §8 B-1)
33.13 | stage33_symmetric_eigenvalues | lean | record | 48 answers, 48 instances, modal 17%; the instance A=[[1,3/4],[3/4,1]] of the edge lane is 15 of these draws
33.13 | stage33_symmetric_eigenvalues | python | record | dual lane (W-API2, maintainer ruling 6): `eigenvalue_list(d1)`; 325 draws, 48 answers, 48 instances, modal 17%
33.13 | stage33_symmetric_eigenvalues_edge | lean | none | one instance on 75/75 draws (A=[[1,3/4],[3/4,1]], answer `1/4,7/4`): a copy target, and the standard lane already draws it 15 times (§5)
33.13 | stage33_symmetric_eigenvalues_edge | python | none | W-API2 (ruling 6): as the Lean row: one instance on 75/75 draws (§5)
33.14 | stage33_rational_eigenvalues | lean | record | 21 answers, 146 instances, modal 6%; wording: the `0` and `1` of the title `in [0,1]` (§7)
33.14 | stage33_rational_eigenvalues | python | record | dual lane (W-API2, maintainer ruling 6): `eigenvalue_list(d1)`; 325 draws, 21 answers, 146 instances, modal 6%
33.14 | stage33_rational_eigenvalues_edge | lean | record | 21 answers, 61 instances, modal 9%; wording: as stage33_rational_eigenvalues
33.14 | stage33_rational_eigenvalues_edge | python | record | dual lane (W-API2, maintainer ruling 6): `eigenvalue_list(d1)`; 75 draws, 21 answers, 61 instances, modal 9%
33.15 | stage33_normalized_eigenvector | lean | none | "a unit eigenvector" has two answers ±v; the DSL answer takes the one whose first nonzero entry is positive, which no template states (§5)
33.15 | stage33_normalized_eigenvector | python | none | W-API2 (ruling 6): as the Lean row: "a unit eigenvector" has two answers ±v and the DSL's sign rule is stated by no template (§5); `.eigenvects` prints sympy's scaling, not a unit vector
33.15 | stage33_normalized_eigenvector_edge | lean | none | as stage33_normalized_eigenvector (§5)
33.15 | stage33_normalized_eigenvector_edge | python | none | W-API2 (ruling 6): as the Lean row: "a unit eigenvector" has two answers ±v and the DSL's sign rule is stated by no template (§5); `.eigenvects` prints sympy's scaling, not a unit vector
```

## 2. Tool

All 13 record template groups pass the probe of STYLE §6.1. Each statement
states the question's property in Mathlib's own terms, not an arithmetic
shadow of it: `LinearIndependent`, `Module.finrank` of a span, `spectrum`,
`Module.End.HasEigenvector`, `P⁻¹`, `Submodule.starProjection`,
`InnerProductSpace.gramSchmidt`, `Matrix.PosDef`. The uniqueness theorem
`u` kernel-checks on each sampled draw, and the kernel time of each record is
under 1 s on the 3070 (the gate file has the per-file times).

The answer of a verdict lane (33.1, 33.5, 33.6, 33.11) carries a certificate
beside the verdict: the determinant or the multiplier k, A v or the residual
A v − λ v, A P or the residual A P − P D, and the two leading minors. Each
outcome is a pattern (`yes,det=$0`); a pattern capture reads as one scalar
(`lane_spec.outcome_typing`), so a vector or matrix certificate is one capture
per entry (`yes,Av=[$0,$1]`) and the statement writes `![?1, ?2]` or
`!![?1, ?2; ?3, ?4]`. The op decides the verdict from the question's numbers;
the refutation `rv` proves that the other outcome's statement has no
witness.

## 3. Tool records

**33.1.** Independent pairs state the determinant of the matrix whose rows
are c1 and c2; dependent pairs state `c2 = k • c1`. Both lanes keep every
frame: the bare frame `Solve this linear Independence. Values: c1=…, c2=…`
names the property.

Largest admitted record of seeds 1-400: seed 62, 226 tokens

```lane
stage: 33.1
lane: stage33_linear_independence stage33_linear_independence_edge
tool: lean
kind: value verdict
type: rational
type: yes,det=$0 => pattern
type: no,k=$0 => pattern
hole-type: ℚ
op: independence_witness(d1, d2)
```

```record
stage: 33.1
lane: stage33_linear_independence
seed: 2
source: sampler
tool: lean
kind: value
tokens: 223
---
Work the exact case. Are the vectors c1, c2 linearly independent? Data: c1=[−5,−4], c2=[20,16].
<|tool|>lean
import Mathlib
theorem t (c1 c2 : Fin 2 → ℚ) (h1 : c1 = ![-5, -4]) (h2 : c2 = ![20, 16]) : ¬ LinearIndependent ℚ ![c1, c2] ∧ c2 = (-4 : ℚ) • c1 := by
  subst h1 h2
  refine ⟨fun h3 => ?_, by ext i; fin_cases i <;> norm_num⟩
  rw [LinearIndependent.pair_iff] at h3
  have h4 := h3 (-4) (-1) (by ext i; fin_cases i <;> norm_num)
  norm_num at h4
<|/tool|>
<|A|>no,k=−4<|/A|><|endoftext|>
```
```record
stage: 33.1
lane: stage33_linear_independence
seed: 62
source: sampler
tool: lean
kind: value
tokens: 226
---
Work the exact case. Are the vectors c1, c2 linearly independent? Data: c1=[−3,−4], c2=[−2,2].
<|tool|>lean
import Mathlib
theorem t (c1 c2 : Fin 2 → ℚ) (h1 : c1 = ![-3, -4]) (h2 : c2 = ![-2, 2]) : LinearIndependent ℚ ![c1, c2] ∧ (Matrix.of ![c1, c2]).det = -14 := by
  subst h1 h2
  refine ⟨?_, by norm_num [Matrix.det_fin_two_of]⟩
  rw [LinearIndependent.pair_iff]
  intro s u h3
  have h4 := congrFun h3 0
  have h5 := congrFun h3 1
  simp at h4 h5
  constructor <;> linarith
<|/tool|>
<|A|>yes,det=−14<|/A|><|endoftext|>
```
```record
stage: 33.1
lane: stage33_linear_independence_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 220
---
Compute exactly. Are the vectors c1, c2 linearly independent? Inputs: c1=[−4,−1], c2=[−20,−5].
<|tool|>lean
import Mathlib
theorem t (c1 c2 : Fin 2 → ℚ) (h1 : c1 = ![-4, -1]) (h2 : c2 = ![-20, -5]) : ¬ LinearIndependent ℚ ![c1, c2] ∧ c2 = (5 : ℚ) • c1 := by
  subst h1 h2
  refine ⟨fun h3 => ?_, by ext i; fin_cases i <;> norm_num⟩
  rw [LinearIndependent.pair_iff] at h3
  have h4 := h3 5 (-1) (by ext i; fin_cases i <;> norm_num)
  norm_num at h4
<|/tool|>
<|A|>no,k=5<|/A|><|endoftext|>
```
```record
stage: 33.1
lane: stage33_linear_independence_edge
seed: 146
source: sampler
tool: lean
kind: value
tokens: 226
---
Degenerate linear Independence: Are the vectors c1, c2 linearly independent? Data: c1=[4,0], c2=[−4,−3].
<|tool|>lean
import Mathlib
theorem t (c1 c2 : Fin 2 → ℚ) (h1 : c1 = ![4, 0]) (h2 : c2 = ![-4, -3]) : LinearIndependent ℚ ![c1, c2] ∧ (Matrix.of ![c1, c2]).det = -12 := by
  subst h1 h2
  refine ⟨?_, by norm_num [Matrix.det_fin_two_of]⟩
  rw [LinearIndependent.pair_iff]
  intro s u h3
  have h4 := congrFun h3 0
  have h5 := congrFun h3 1
  simp at h4 h5
  constructor <;> linarith
<|/tool|>
<|A|>yes,det=−12<|/A|><|endoftext|>
```

**33.2.** The span is stated over ℝ, as the question writes ℝ². A basis is a
pair with a nonzero determinant; a dependent pair spans a line
(`Submodule.span_insert_eq_span` drops the multiple, `finrank_span_singleton`).

Largest admitted record of seeds 1-400: seed 204, 363 tokens

```lane
stage: 33.2
lane: stage33_basis_dimension stage33_basis_dimension_edge
tool: lean
kind: verdict
type: basis,dim=2 => label
type: not_basis,dim=1 => label
op: basis_dimension(d1, d2)
```

```record
stage: 33.2
lane: stage33_basis_dimension
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 346
---
Solve this basis and Dimension. Values: c1=[−5,−4], c2=[−15,−12].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (c1 c2 : Fin 2 → ℝ) (h1 : c1 = ![-5, -4]) (h2 : c2 = ![-15, -12]) : ¬ LinearIndependent ℝ ![c1, c2] ∧ Module.finrank ℝ (Submodule.span ℝ (Set.range ![c1, c2])) = 1 := by
  subst h1 h2
  refine ⟨fun h3 => ?_, ?_⟩
  · rw [LinearIndependent.pair_iff] at h3
    have h4 := h3 3 (-1) (by ext i; fin_cases i <;> norm_num)
    norm_num at h4
  · rw [Matrix.range_cons, Matrix.range_cons, Matrix.range_empty, Set.union_empty, Set.singleton_union,
      Submodule.span_insert_eq_span (Submodule.mem_span_singleton.2 ⟨1 / 3, by ext i; fin_cases i <;> norm_num⟩)]
    exact finrank_span_singleton (by intro h4; have h5 := congrFun h4 0; norm_num at h5)
<|/tool|>
<|A|>not_basis,dim=1<|/A|><|endoftext|>
```
```record
stage: 33.2
lane: stage33_basis_dimension
seed: 145
source: sampler
tool: lean
kind: verdict
tokens: 361
---
Task (basis and Dimension): Do c1, c2 form a basis of R²? Give the dimension of their span. Setup: c1=[1,3], c2=[−3,−9].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (c1 c2 : Fin 2 → ℝ) (h1 : c1 = ![1, 3]) (h2 : c2 = ![-3, -9]) : ¬ LinearIndependent ℝ ![c1, c2] ∧ Module.finrank ℝ (Submodule.span ℝ (Set.range ![c1, c2])) = 1 := by
  subst h1 h2
  refine ⟨fun h3 => ?_, ?_⟩
  · rw [LinearIndependent.pair_iff] at h3
    have h4 := h3 (-3) (-1) (by ext i; fin_cases i <;> norm_num)
    norm_num at h4
  · rw [Matrix.range_cons, Matrix.range_cons, Matrix.range_empty, Set.union_empty, Set.singleton_union,
      Submodule.span_insert_eq_span (Submodule.mem_span_singleton.2 ⟨-1 / 3, by ext i; fin_cases i <;> norm_num⟩)]
    exact finrank_span_singleton (by intro h4; have h5 := congrFun h4 0; norm_num at h5)
<|/tool|>
<|A|>not_basis,dim=1<|/A|><|endoftext|>
```
```record
stage: 33.2
lane: stage33_basis_dimension_edge
seed: 31
source: sampler
tool: lean
kind: verdict
tokens: 344
---
Solve this basis and Dimension. Values: c1=[−4,1], c2=[12,−3].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (c1 c2 : Fin 2 → ℝ) (h1 : c1 = ![-4, 1]) (h2 : c2 = ![12, -3]) : ¬ LinearIndependent ℝ ![c1, c2] ∧ Module.finrank ℝ (Submodule.span ℝ (Set.range ![c1, c2])) = 1 := by
  subst h1 h2
  refine ⟨fun h3 => ?_, ?_⟩
  · rw [LinearIndependent.pair_iff] at h3
    have h4 := h3 (-3) (-1) (by ext i; fin_cases i <;> norm_num)
    norm_num at h4
  · rw [Matrix.range_cons, Matrix.range_cons, Matrix.range_empty, Set.union_empty, Set.singleton_union,
      Submodule.span_insert_eq_span (Submodule.mem_span_singleton.2 ⟨-1 / 3, by ext i; fin_cases i <;> norm_num⟩)]
    exact finrank_span_singleton (by intro h4; have h5 := congrFun h4 0; norm_num at h5)
<|/tool|>
<|A|>not_basis,dim=1<|/A|><|endoftext|>
```
```record
stage: 33.2
lane: stage33_basis_dimension_edge
seed: 180
source: sampler
tool: lean
kind: verdict
tokens: 362
---
Edge case — Do c1, c2 form a basis of R²? Give the dimension of their span. Check the data: c1=[5,−5], c2=[−4,4].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (c1 c2 : Fin 2 → ℝ) (h1 : c1 = ![5, -5]) (h2 : c2 = ![-4, 4]) : ¬ LinearIndependent ℝ ![c1, c2] ∧ Module.finrank ℝ (Submodule.span ℝ (Set.range ![c1, c2])) = 1 := by
  subst h1 h2
  refine ⟨fun h3 => ?_, ?_⟩
  · rw [LinearIndependent.pair_iff] at h3
    have h4 := h3 (-4 / 5) (-1) (by ext i; fin_cases i <;> norm_num)
    norm_num at h4
  · rw [Matrix.range_cons, Matrix.range_cons, Matrix.range_empty, Set.union_empty, Set.singleton_union,
      Submodule.span_insert_eq_span (Submodule.mem_span_singleton.2 ⟨-5 / 4, by ext i; fin_cases i <;> norm_num⟩)]
    exact finrank_span_singleton (by intro h4; have h5 := congrFun h4 0; norm_num at h5)
<|/tool|>
<|A|>not_basis,dim=1<|/A|><|endoftext|>
```

```record
stage: 33.2
lane: stage33_basis_dimension
seed: 204
source: sampler
tool: lean
kind: verdict
tokens: 363
---
Task (basis and Dimension): Do c1, c2 form a basis of R²? Give the dimension of their span. Setup: c1=[−4,4], c2=[−12,12].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (c1 c2 : Fin 2 → ℝ) (h1 : c1 = ![-4, 4]) (h2 : c2 = ![-12, 12]) : ¬ LinearIndependent ℝ ![c1, c2] ∧ Module.finrank ℝ (Submodule.span ℝ (Set.range ![c1, c2])) = 1 := by
  subst h1 h2
  refine ⟨fun h3 => ?_, ?_⟩
  · rw [LinearIndependent.pair_iff] at h3
    have h4 := h3 3 (-1) (by ext i; fin_cases i <;> norm_num)
    norm_num at h4
  · rw [Matrix.range_cons, Matrix.range_cons, Matrix.range_empty, Set.union_empty, Set.singleton_union,
      Submodule.span_insert_eq_span (Submodule.mem_span_singleton.2 ⟨1 / 3, by ext i; fin_cases i <;> norm_num⟩)]
    exact finrank_span_singleton (by intro h4; have h5 := congrFun h4 0; norm_num at h5)
<|/tool|>
<|A|>not_basis,dim=1<|/A|><|endoftext|>
```

W-API2 (maintainer ruling 6, 2026-11-06) makes this lane dual. The Python op `basis_dimension` (`ops/linalg_b.py`) takes the rank of the matrix whose rows are c1 and c2 (`.rank()`, the length of `.rowspace()`, or the length of `.columnspace()` of its transpose) and prints `('basis', 2)` or `('not_basis', r)`: c1, c2 form a basis of R² exactly when the rank is 2, the 2 of `R²`. The bare `Solve this basis and Dimension. Values:` frame states no R², so the Python block excludes it (the Lean block keeps it: its statement names ℝ² by the type).

```lane
stage: 33.2
lane: stage33_basis_dimension stage33_basis_dimension_edge
tool: python
type: record
read: basis,dim=$0 => ('basis', $0)
read: not_basis,dim=$0 => ('not_basis', $0)
exclude: search('^Solve this', q)
op: basis_dimension(d1, d2)
```

```record
stage: 33.2
lane: stage33_basis_dimension
seed: 5
source: sampler
tool: python
kind: value
tokens: 104
---
Do c1, c2 form a basis of R²? Give the dimension of their span. Here c1=[5,3], c2=[15,9].
Use Python.
<|tool|>python
import sympy
r = len(sympy.Matrix([[5, 3], [15, 9]]).rowspace())
print(('basis' if r == 2 else 'not_basis', r))
<|/tool|>
<|A|>not_basis,dim=1<|/A|><|endoftext|>
```

```record
stage: 33.2
lane: stage33_basis_dimension
seed: 10
source: sampler
tool: python
kind: value
tokens: 108
---
Compute exactly. Do c1, c2 form a basis of R²? Give the dimension of their span. Inputs: c1=[1,2], c2=[−2,2].
Use Python.
<|tool|>python
import sympy
r = len(sympy.Matrix([[1, 2], [-2, 2]]).T.columnspace())
print(('basis' if r == 2 else 'not_basis', r))
<|/tool|>
<|A|>basis,dim=2<|/A|><|endoftext|>
```

```record
stage: 33.2
lane: stage33_basis_dimension_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 111
---
Compute exactly. Do c1, c2 form a basis of R²? Give the dimension of their span. Inputs: c1=[−4,−1], c2=[−12,−3].
Use Python.
<|tool|>python
import sympy
r = sympy.Matrix([[-4, -1], [-12, -3]]).rank()
print(('basis' if r == 2 else 'not_basis', r))
<|/tool|>
<|A|>not_basis,dim=1<|/A|><|endoftext|>
```

```record
stage: 33.2
lane: stage33_basis_dimension_edge
seed: 91
source: sampler
tool: python
kind: value
tokens: 107
---
Compute exactly. Do c1, c2 form a basis of R²? Give the dimension of their span. Inputs: c1=[−3,5], c2=[1,2].
Use Python.
<|tool|>python
import sympy
r = len(sympy.Matrix([[-3, 5], [1, 2]]).rowspace())
print(('basis' if r == 2 else 'not_basis', r))
<|/tool|>
<|A|>basis,dim=2<|/A|><|endoftext|>
```

**33.3.** The coordinates c of x in the basis of B's columns solve B c = x.
The op refuses a singular B.

Largest admitted record of seeds 1-400: seed 377, 160 tokens

```lane
stage: 33.3
lane: stage33_change_basis stage33_change_basis_edge
tool: lean
kind: value
type: vector
hole-type: Fin 2 → ℚ
op: basis_coordinates(d1, d2)
exclude: search('^Solve this', q)
```

```record
stage: 33.3
lane: stage33_change_basis
seed: 2
source: sampler
tool: lean
kind: value
tokens: 156
---
Work the exact case. Find the coordinates of x in the basis given by the columns of B. Data: B=[[−8,−7],[−7,2]], x=[16,14].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (!![-8, -7; -7, 2] : Matrix (Fin 2) (Fin 2) ℚ).mulVec ![-2, 0] = ![16, 14] := by
  ext i
  fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[−2,0]<|/A|><|endoftext|>
```
```record
stage: 33.3
lane: stage33_change_basis
seed: 377
source: sampler
tool: lean
kind: value
tokens: 160
---
Task (change of Basis): Find the coordinates of x in the basis given by the columns of B. Setup: B=[[−6,−2],[−7,−9]], x=[−16,−12].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (!![-6, -2; -7, -9] : Matrix (Fin 2) (Fin 2) ℚ).mulVec ![3, -1] = ![-16, -12] := by
  ext i
  fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[3,−1]<|/A|><|endoftext|>
```
```record
stage: 33.3
lane: stage33_change_basis_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 152
---
Find the coordinates of x in the basis given by the columns of B. Use the stated data: B=[[−7,−1],[−6,6]], x=[−24,0].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (!![-7, -1; -6, 6] : Matrix (Fin 2) (Fin 2) ℚ).mulVec ![3, 3] = ![-24, 0] := by
  ext i
  fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[3,3]<|/A|><|endoftext|>
```
```record
stage: 33.3
lane: stage33_change_basis_edge
seed: 89
source: sampler
tool: lean
kind: value
tokens: 157
---
Task (change of Basis): Find the coordinates of x in the basis given by the columns of B. Setup: B=[[−1,−5],[2,−7]], x=[−8,−18].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (!![-1, -5; 2, -7] : Matrix (Fin 2) (Fin 2) ℚ).mulVec ![-2, 2] = ![-8, -18] := by
  ext i
  fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[−2,2]<|/A|><|endoftext|>
```

W-API2 (ruling 6): the Python half `basis_coordinates` solves B c = x with `B.solve(x)` or `B.inv() * x` and prints the column `Matrix([[c1], [c2]])`, which type `vector` reads flattened.

```lane
stage: 33.3
lane: stage33_change_basis stage33_change_basis_edge
tool: python
type: vector
exclude: search('^Solve this', q)
op: basis_coordinates(d1, d2)
```

```record
stage: 33.3
lane: stage33_change_basis
seed: 6
source: sampler
tool: python
kind: value
tokens: 103
---
Compute exactly. Find the coordinates of x in the basis given by the columns of B. Inputs: B=[[−7,6],[−1,−8]], x=[16,20].
Use Python.
<|tool|>python
import sympy
print(sympy.Matrix([[-7, 6], [-1, -8]]).inv() * sympy.Matrix([16, 20]))
<|/tool|>
<|A|>[−4,−2]<|/A|><|endoftext|>
```

```record
stage: 33.3
lane: stage33_change_basis
seed: 7
source: sampler
tool: python
kind: value
tokens: 106
---
Task (change of Basis): Find the coordinates of x in the basis given by the columns of B. Setup: B=[[−5,3],[−8,−7]], x=[−29,−11].
Use Python.
<|tool|>python
import sympy
print(sympy.Matrix([[-5, 3], [-8, -7]]).inv() * sympy.Matrix([-29, -11]))
<|/tool|>
<|A|>[4,−3]<|/A|><|endoftext|>
```

```record
stage: 33.3
lane: stage33_change_basis_edge
seed: 32
source: sampler
tool: python
kind: value
tokens: 96
---
Find the coordinates of x in the basis given by the columns of B. Data: B=[[−3,−5],[0,−2]], x=[11,8].
Use Python.
<|tool|>python
import sympy
print(sympy.Matrix([[-3, -5], [0, -2]]).inv() * sympy.Matrix([11, 8]))
<|/tool|>
<|A|>[3,−4]<|/A|><|endoftext|>
```

```record
stage: 33.3
lane: stage33_change_basis_edge
seed: 55
source: sampler
tool: python
kind: value
tokens: 96
---
Change of Basis. Find the coordinates of x in the basis given by the columns of B. Given B=[[−3,−5],[0,−7]], x=[6,0].
Use Python.
<|tool|>python
import sympy
print(sympy.Matrix([[-3, -5], [0, -7]]).solve(sympy.Matrix([6, 0])))
<|/tool|>
<|A|>[−2,0]<|/A|><|endoftext|>
```

**33.4, 33.13, 33.14.** One op, `matrix_eigenvalues`: x is in the spectrum
iff it is a root of x² − tr(A) x + det(A); the two distinct rational roots
factor the polynomial in the order the set literal lists them.

Largest admitted record of seeds 1-400: seed 43, 411 tokens

```lane
stage: 33.4
lane: stage33_eigenvalues stage33_eigenvalues_edge
tool: lean
kind: value
type: set
read: $0,$1 => {$0, $1}
hole-type: Set ℚ
op: matrix_eigenvalues(d1)
```

```record
stage: 33.4
lane: stage33_eigenvalues
seed: 2
source: sampler
tool: lean
kind: value
tokens: 402
---
Task (eigenvalues): Find the eigenvalues of A. Setup: A=[[−4,0],[4,0]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![-4, 0; 4, 0] : Matrix (Fin 2) (Fin 2) ℚ) = {-4, 0} := by
  have h1 : (!![-4, 0; 4, 0] : Matrix (Fin 2) (Fin 2) ℚ).trace = -4 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![-4, 0; 4, 0] : Matrix (Fin 2) (Fin 2) ℚ).det = 0 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : (x + 4) * x = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>−4,0<|/A|><|endoftext|>
```
```record
stage: 33.4
lane: stage33_eigenvalues
seed: 209
source: sampler
tool: lean
kind: value
tokens: 404
---
Find the eigenvalues of A. Here A=[[−3,0],[−1,−4]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![-3, 0; -1, -4] : Matrix (Fin 2) (Fin 2) ℚ) = {-4, -3} := by
  have h1 : (!![-3, 0; -1, -4] : Matrix (Fin 2) (Fin 2) ℚ).trace = -7 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![-3, 0; -1, -4] : Matrix (Fin 2) (Fin 2) ℚ).det = 12 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : (x + 4) * (x + 3) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>−4,−3<|/A|><|endoftext|>
```
```record
stage: 33.4
lane: stage33_eigenvalues_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 397
---
Find the eigenvalues of A. Here A=[[1,4],[0,6]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![1, 4; 0, 6] : Matrix (Fin 2) (Fin 2) ℚ) = {1, 6} := by
  have h1 : (!![1, 4; 0, 6] : Matrix (Fin 2) (Fin 2) ℚ).trace = 7 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![1, 4; 0, 6] : Matrix (Fin 2) (Fin 2) ℚ).det = 6 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : (x - 1) * (x - 6) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>1,6<|/A|><|endoftext|>
```
```record
stage: 33.4
lane: stage33_eigenvalues_edge
seed: 43
source: sampler
tool: lean
kind: value
tokens: 411
---
Degenerate eigenvalues: Find the eigenvalues of A. Data: A=[[−4,0],[−5,−6]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![-4, 0; -5, -6] : Matrix (Fin 2) (Fin 2) ℚ) = {-6, -4} := by
  have h1 : (!![-4, 0; -5, -6] : Matrix (Fin 2) (Fin 2) ℚ).trace = -10 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![-4, 0; -5, -6] : Matrix (Fin 2) (Fin 2) ℚ).det = 24 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : (x + 6) * (x + 4) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>−6,−4<|/A|><|endoftext|>
```

W-API2 (ruling 6): the Python half of 33.4, 33.13 and 33.14 is `eigenvalue_list`: `sorted(A.eigenvals())`, `sorted(A.eigenvals(multiple=True))` or `sorted(sympy.roots(A.charpoly(), multiple=True))`, printed as the ascending list the DSL writes (`−3,4` reads as `[-3, 4]`). The dict-keys emitter steps aside on a repeated eigenvalue, which no draw of seeds 1-400 has. A fraction entry is `sympy.Rational(p, q)`.

```lane
stage: 33.4
lane: stage33_eigenvalues stage33_eigenvalues_edge
tool: python
type: list
read: $0,$1 => [$0, $1]
op: eigenvalue_list(d1)
```

```record
stage: 33.4
lane: stage33_eigenvalues
seed: 5
source: sampler
tool: python
kind: value
tokens: 70
---
Eigenvalues. Find the eigenvalues of A. Given A=[[1,−3],[0,2]].
Use Python.
<|tool|>python
import sympy
print(sorted(sympy.Matrix([[1, -3], [0, 2]]).eigenvals()))
<|/tool|>
<|A|>1,2<|/A|><|endoftext|>
```

```record
stage: 33.4
lane: stage33_eigenvalues
seed: 6
source: sampler
tool: python
kind: value
tokens: 75
---
Compute exactly. Find the eigenvalues of A. Inputs: A=[[−6,−6],[−4,4]].
Use Python.
<|tool|>python
import sympy
print(sorted(sympy.Matrix([[-6, -6], [-4, 4]]).eigenvals()))
<|/tool|>
<|A|>−8,6<|/A|><|endoftext|>
```

```record
stage: 33.4
lane: stage33_eigenvalues_edge
seed: 28
source: sampler
tool: python
kind: value
tokens: 67
---
Find the eigenvalues of A. Here A=[[1,6],[0,−3]].
Use Python.
<|tool|>python
import sympy
print(sorted(sympy.Matrix([[1, 6], [0, -3]]).eigenvals()))
<|/tool|>
<|A|>−3,1<|/A|><|endoftext|>
```

```record
stage: 33.4
lane: stage33_eigenvalues_edge
seed: 31
source: sampler
tool: python
kind: value
tokens: 80
---
Find the eigenvalues of A. Data: A=[[−5,6],[0,−4]].
Use Python.
<|tool|>python
import sympy
print(sorted(sympy.roots(sympy.Matrix([[-5, 6], [0, -4]]).charpoly(), multiple=True)))
<|/tool|>
<|A|>−5,−4<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 291, 477 tokens

```lane
stage: 33.13
lane: stage33_symmetric_eigenvalues
tool: lean
kind: value
type: set
read: $0,$1 => {$0, $1}
hole-type: Set ℚ
op: matrix_eigenvalues(d1)
```

```record
stage: 33.13
lane: stage33_symmetric_eigenvalues
seed: 15
source: sampler
tool: lean
kind: value
tokens: 445
---
Solve this symmetric Eigenvalues (Correlation Form). Values: A=[[1,1/2],[1/2,1]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![1, 1 / 2; 1 / 2, 1] : Matrix (Fin 2) (Fin 2) ℚ) = {1 / 2, 3 / 2} := by
  have h1 : (!![1, 1 / 2; 1 / 2, 1] : Matrix (Fin 2) (Fin 2) ℚ).trace = 2 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![1, 1 / 2; 1 / 2, 1] : Matrix (Fin 2) (Fin 2) ℚ).det = 3 / 4 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : (x - 1 / 2) * (x - 3 / 2) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>1/2,3/2<|/A|><|endoftext|>
```
```record
stage: 33.13
lane: stage33_symmetric_eigenvalues
seed: 291
source: sampler
tool: lean
kind: value
tokens: 477
---
Symmetric Eigenvalues (Correlation Form). Find the eigenvalues of A. Given A=[[1,17/20],[17/20,1]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![1, 17 / 20; 17 / 20, 1] : Matrix (Fin 2) (Fin 2) ℚ) = {3 / 20, 37 / 20} := by
  have h1 : (!![1, 17 / 20; 17 / 20, 1] : Matrix (Fin 2) (Fin 2) ℚ).trace = 2 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![1, 17 / 20; 17 / 20, 1] : Matrix (Fin 2) (Fin 2) ℚ).det = 111 / 400 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : (x - 3 / 20) * (x - 37 / 20) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>3/20,37/20<|/A|><|endoftext|>
```

```lane
stage: 33.13
lane: stage33_symmetric_eigenvalues
tool: python
type: list
read: $0,$1 => [$0, $1]
op: eigenvalue_list(d1)
```

```record
stage: 33.13
lane: stage33_symmetric_eigenvalues
seed: 2
source: sampler
tool: python
kind: value
tokens: 100
---
Symmetric Eigenvalues (Correlation Form). Find the eigenvalues of A. Given A=[[1,1/2],[1/2,1]].
Use Python.
<|tool|>python
import sympy
print(sorted(sympy.Matrix([[1, sympy.Rational(1, 2)], [sympy.Rational(1, 2), 1]]).eigenvals()))
<|/tool|>
<|A|>1/2,3/2<|/A|><|endoftext|>
```

Largest admitted record of seeds 1-400: seed 396, 488 tokens

```lane
stage: 33.14
lane: stage33_rational_eigenvalues stage33_rational_eigenvalues_edge
tool: lean
kind: value
type: set
read: $0,$1 => {$0, $1}
hole-type: Set ℚ
wording: 0 1
op: matrix_eigenvalues(d1)
```

```record
stage: 33.14
lane: stage33_rational_eigenvalues
seed: 2
source: sampler
tool: lean
kind: value
tokens: 405
---
Rational Eigenvalues in [0,1]. Find the eigenvalues of A. Given A=[[−1,1],[−2,2]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![-1, 1; -2, 2] : Matrix (Fin 2) (Fin 2) ℚ) = {0, 1} := by
  have h1 : (!![-1, 1; -2, 2] : Matrix (Fin 2) (Fin 2) ℚ).trace = 1 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![-1, 1; -2, 2] : Matrix (Fin 2) (Fin 2) ℚ).det = 0 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : x * (x - 1) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>0,1<|/A|><|endoftext|>
```
```record
stage: 33.14
lane: stage33_rational_eigenvalues
seed: 250
source: sampler
tool: lean
kind: value
tokens: 480
---
Find the eigenvalues of A. Data: A=[[−1/6,5/12],[−5/6,13/12]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![-1 / 6, 5 / 12; -5 / 6, 13 / 12] : Matrix (Fin 2) (Fin 2) ℚ) = {1 / 4, 2 / 3} := by
  have h1 : (!![-1 / 6, 5 / 12; -5 / 6, 13 / 12] : Matrix (Fin 2) (Fin 2) ℚ).trace = 11 / 12 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![-1 / 6, 5 / 12; -5 / 6, 13 / 12] : Matrix (Fin 2) (Fin 2) ℚ).det = 1 / 6 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : (x - 1 / 4) * (x - 2 / 3) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>1/4,2/3<|/A|><|endoftext|>
```
```record
stage: 33.14
lane: stage33_rational_eigenvalues_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 405
---
Rational Eigenvalues in [0,1]. Find the eigenvalues of A. Given A=[[2,−2],[1,−1]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![2, -2; 1, -1] : Matrix (Fin 2) (Fin 2) ℚ) = {0, 1} := by
  have h1 : (!![2, -2; 1, -1] : Matrix (Fin 2) (Fin 2) ℚ).trace = 1 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![2, -2; 1, -1] : Matrix (Fin 2) (Fin 2) ℚ).det = 0 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : x * (x - 1) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>0,1<|/A|><|endoftext|>
```
```record
stage: 33.14
lane: stage33_rational_eigenvalues_edge
seed: 396
source: sampler
tool: lean
kind: value
tokens: 488
---
Task (rational Eigenvalues in [0,1]): Find the eigenvalues of A. Setup: A=[[−1/12,5/6],[−5/12,7/6]].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : spectrum ℚ (!![-1 / 12, 5 / 6; -5 / 12, 7 / 6] : Matrix (Fin 2) (Fin 2) ℚ) = {1 / 3, 3 / 4} := by
  have h1 : (!![-1 / 12, 5 / 6; -5 / 12, 7 / 6] : Matrix (Fin 2) (Fin 2) ℚ).trace = 13 / 12 := by norm_num [Matrix.trace_fin_two]
  have h2 : (!![-1 / 12, 5 / 6; -5 / 12, 7 / 6] : Matrix (Fin 2) (Fin 2) ℚ).det = 1 / 4 := by norm_num [Matrix.det_fin_two_of]
  ext x
  rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
  simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · intro h3
    have h4 : (x - 1 / 3) * (x - 3 / 4) = 0 := by linear_combination h3
    rcases mul_eq_zero.1 h4 with h5 | h5
    · left
      linarith
    · right
      linarith
  · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>1/3,3/4<|/A|><|endoftext|>
```

```lane
stage: 33.14
lane: stage33_rational_eigenvalues stage33_rational_eigenvalues_edge
tool: python
type: list
read: $0,$1 => [$0, $1]
wording: 0 1
op: eigenvalue_list(d1)
```

```record
stage: 33.14
lane: stage33_rational_eigenvalues
seed: 4
source: sampler
tool: python
kind: value
tokens: 115
---
Compute exactly. Find the eigenvalues of A. Inputs: A=[[−9/4,9/2],[−3/2,3]].
Use Python.
<|tool|>python
import sympy
print(sorted(sympy.roots(sympy.Matrix([[sympy.Rational(-9, 4), sympy.Rational(9, 2)], [sympy.Rational(-3, 2), 3]]).charpoly(), multiple=True)))
<|/tool|>
<|A|>0,3/4<|/A|><|endoftext|>
```

```record
stage: 33.14
lane: stage33_rational_eigenvalues
seed: 5
source: sampler
tool: python
kind: value
tokens: 127
---
Compute exactly. Find the eigenvalues of A. Inputs: A=[[−1/12,5/12],[−5/6,7/6]].
Use Python.
<|tool|>python
import sympy
print(sorted(sympy.Matrix([[sympy.Rational(-1, 12), sympy.Rational(5, 12)], [sympy.Rational(-5, 6), sympy.Rational(7, 6)]]).eigenvals(multiple=True)))
<|/tool|>
<|A|>1/3,3/4<|/A|><|endoftext|>
```

```record
stage: 33.14
lane: stage33_rational_eigenvalues_edge
seed: 28
source: sampler
tool: python
kind: value
tokens: 124
---
Find the eigenvalues of A. Here A=[[−1/6,5/6],[−5/12,13/12]].
Use Python.
<|tool|>python
import sympy
print(sorted(sympy.Matrix([[sympy.Rational(-1, 6), sympy.Rational(5, 6)], [sympy.Rational(-5, 12), sympy.Rational(13, 12)]]).eigenvals(multiple=True)))
<|/tool|>
<|A|>1/4,2/3<|/A|><|endoftext|>
```

```record
stage: 33.14
lane: stage33_rational_eigenvalues_edge
seed: 31
source: sampler
tool: python
kind: value
tokens: 96
---
Find the eigenvalues of A. Data: A=[[−1/2,1],[−1/2,1]].
Use Python.
<|tool|>python
import sympy
print(sorted(sympy.Matrix([[sympy.Rational(-1, 2), 1], [sympy.Rational(-1, 2), 1]]).eigenvals(multiple=True)))
<|/tool|>
<|A|>0,1/2<|/A|><|endoftext|>
```

**33.5.** An eigenvector is nonzero and satisfies A v = λ v. The DSL writes A v
when v is one and the residual A v − λ v when it is not; v = 0 (3 draws of
400) is not an eigenvector, and its residual is 0.

Largest admitted record of seeds 1-400: seed 285, 337 tokens

```lane
stage: 33.5
lane: stage33_eigenvector stage33_eigenvector_edge
tool: lean
kind: value verdict
type: rational
type: yes,Av=[$0,$1] => pattern
type: no,r=[$0,$1] => pattern
hole-type: ℚ
op: eigenvector_check(d1, n5, d2)
exclude: search('^Solve this', q)
```

```record
stage: 33.5
lane: stage33_eigenvector
seed: 2
source: sampler
tool: lean
kind: value
tokens: 319
---
Compute exactly. Is v an eigenvector of A for eigenvalue λ? Inputs: A=[[−4,0],[4,0]], λ=0, v=[0,4].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (v : Fin 2 → ℚ) (h1 : A = !![-4, 0; 4, 0]) (h2 : v = ![0, 4]) : Module.End.HasEigenvector (Matrix.toLin' A) 0 v ∧ A.mulVec v = ![0, 0] := by
  subst h1 h2
  refine ⟨Module.End.hasEigenvector_iff.2 ⟨?_, ?_⟩, ?_⟩
  · rw [Module.End.mem_eigenspace_iff, Matrix.toLin'_apply]
    ext i
    fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
  · intro h3
    have h4 := congrFun h3 1
    norm_num at h4
  · ext i
    fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>yes,Av=[0,0]<|/A|><|endoftext|>
```
```record
stage: 33.5
lane: stage33_eigenvector
seed: 285
source: sampler
tool: lean
kind: value
tokens: 337
---
Task (eigenvectors and Eigenspaces): Is v an eigenvector of A for eigenvalue λ? Setup: A=[[−4,4],[5,4]], λ=−6, v=[5,−5].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (v : Fin 2 → ℚ) (h1 : A = !![-4, 4; 5, 4]) (h2 : v = ![5, -5]) : ¬ Module.End.HasEigenvector (Matrix.toLin' A) (-6) v ∧ A.mulVec v + (6 : ℚ) • v = ![-10, -25] := by
  subst h1 h2
  refine ⟨fun h3 => ?_, ?_⟩
  · have h4 := Module.End.mem_eigenspace_iff.1 (Module.End.hasEigenvector_iff.1 h3).1
    rw [Matrix.toLin'_apply] at h4
    have h5 := congrFun h4 0
    norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h5
  · ext i
    fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>no,r=[−10,−25]<|/A|><|endoftext|>
```
```record
stage: 33.5
lane: stage33_eigenvector_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 323
---
Is v an eigenvector of A for eigenvalue λ? Use the stated data: A=[[1,4],[0,6]], λ=1, v=[5,−2].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (v : Fin 2 → ℚ) (h1 : A = !![1, 4; 0, 6]) (h2 : v = ![5, -2]) : ¬ Module.End.HasEigenvector (Matrix.toLin' A) 1 v ∧ A.mulVec v - (1 : ℚ) • v = ![-8, -10] := by
  subst h1 h2
  refine ⟨fun h3 => ?_, ?_⟩
  · have h4 := Module.End.mem_eigenspace_iff.1 (Module.End.hasEigenvector_iff.1 h3).1
    rw [Matrix.toLin'_apply] at h4
    have h5 := congrFun h4 0
    norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h5
  · ext i
    fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>no,r=[−8,−10]<|/A|><|endoftext|>
```
```record
stage: 33.5
lane: stage33_eigenvector_edge
seed: 49
source: sampler
tool: lean
kind: value
tokens: 336
---
Task (eigenvectors and Eigenspaces): Is v an eigenvector of A for eigenvalue λ? Setup: A=[[−1,0],[−6,−3]], λ=−3, v=[3,−4].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (v : Fin 2 → ℚ) (h1 : A = !![-1, 0; -6, -3]) (h2 : v = ![3, -4]) : ¬ Module.End.HasEigenvector (Matrix.toLin' A) (-3) v ∧ A.mulVec v + (3 : ℚ) • v = ![6, -18] := by
  subst h1 h2
  refine ⟨fun h3 => ?_, ?_⟩
  · have h4 := Module.End.mem_eigenspace_iff.1 (Module.End.hasEigenvector_iff.1 h3).1
    rw [Matrix.toLin'_apply] at h4
    have h5 := congrFun h4 0
    norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h5
  · ext i
    fin_cases i <;> norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>no,r=[6,−18]<|/A|><|endoftext|>
```

**33.6.** For an invertible P, A = P D P⁻¹ iff A P = P D
(`Matrix.mul_nonsing_inv_cancel_right`, `Matrix.nonsing_inv_mul_cancel_right`).
A false claim is refuted at one nonzero entry of A P − P D.

Largest admitted record of seeds 1-400: seed 393, 429 tokens

```lane
stage: 33.6
lane: stage33_diagonalization stage33_diagonalization_edge
tool: lean
kind: value verdict
type: rational
type: yes,AP=[[$0,$1],[$2,$3]] => pattern
type: no,R=[[$0,$1],[$2,$3]] => pattern
hole-type: ℚ
op: diagonalization_check(d1, d2, d3)
exclude: search('^Solve this', q)
```

```record
stage: 33.6
lane: stage33_diagonalization
seed: 2
source: sampler
tool: lean
kind: value
tokens: 381
---
Verify the claimed diagonalization A=PDP⁻¹. Data: A=[[6,−2],[6,−2]], P=[[4,1],[4,3]], D=[[4,0],[0,0]].
<|tool|>lean
import Mathlib
theorem t (A P : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![6, -2; 6, -2]) (h2 : P = !![4, 1; 4, 3]) : A = P * !![4, 0; 0, 0] * P⁻¹ ∧ A * P = !![16, 0; 16, 0] := by
  have h3 : IsUnit P.det := by
    rw [h2]
    norm_num [Matrix.det_fin_two_of]
  have h4 : A * P = P * !![4, 0; 0, 0] := by
    rw [h1, h2]
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.mul_apply, Fin.sum_univ_two]
  refine ⟨?_, ?_⟩
  · rw [← h4, Matrix.mul_nonsing_inv_cancel_right _ _ h3]
  · subst h1 h2
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.mul_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>yes,AP=[[16,0],[16,0]]<|/A|><|endoftext|>
```
```record
stage: 33.6
lane: stage33_diagonalization
seed: 393
source: sampler
tool: lean
kind: value
tokens: 429
---
Verify the claimed diagonalization A=PDP⁻¹. Here A=[[−23,−28],[21,26]], P=[[−2,−4],[2,3]], D=[[−2,0],[0,5]].
<|tool|>lean
import Mathlib
theorem t (A P : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![-23, -28; 21, 26]) (h2 : P = !![-2, -4; 2, 3]) : ¬A = P * !![-2, 0; 0, 5] * P⁻¹ ∧ A * P - P * !![-2, 0; 0, 5] = !![-14, 28; 14, -21] := by
  have h4 : IsUnit P.det := by
    rw [h2]
    norm_num [Matrix.det_fin_two_of]
  refine ⟨fun h5 => ?_, ?_⟩
  · have h6 : A * P = P * !![-2, 0; 0, 5] := by rw [h5, Matrix.nonsing_inv_mul_cancel_right _ _ h4]
    have h7 := congrFun (congrFun h6 0) 0
    rw [h1, h2] at h7
    norm_num [Matrix.mul_apply, Fin.sum_univ_two] at h7
  · subst h1 h2
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.mul_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>no,R=[[−14,28],[14,−21]]<|/A|><|endoftext|>
```
```record
stage: 33.6
lane: stage33_diagonalization_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 420
---
Verify the claimed diagonalization A=PDP⁻¹. Data: A=[[−10,−4],[18,8]], P=[[2,−1],[−3,3]], D=[[2,0],[0,−4]].
<|tool|>lean
import Mathlib
theorem t (A P : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![-10, -4; 18, 8]) (h2 : P = !![2, -1; -3, 3]) : ¬A = P * !![2, 0; 0, -4] * P⁻¹ ∧ A * P - P * !![2, 0; 0, -4] = !![-12, -6; 18, 18] := by
  have h4 : IsUnit P.det := by
    rw [h2]
    norm_num [Matrix.det_fin_two_of]
  refine ⟨fun h5 => ?_, ?_⟩
  · have h6 : A * P = P * !![2, 0; 0, -4] := by rw [h5, Matrix.nonsing_inv_mul_cancel_right _ _ h4]
    have h7 := congrFun (congrFun h6 0) 0
    rw [h1, h2] at h7
    norm_num [Matrix.mul_apply, Fin.sum_univ_two] at h7
  · subst h1 h2
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.mul_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>no,R=[[−12,−6],[18,18]]<|/A|><|endoftext|>
```
```record
stage: 33.6
lane: stage33_diagonalization_edge
seed: 239
source: sampler
tool: lean
kind: value
tokens: 427
---
Work the exact case. Verify the claimed diagonalization A=PDP⁻¹. Data: A=[[11,−10],[15,−14]], P=[[−2,2],[−3,2]], D=[[1,0],[0,−4]].
<|tool|>lean
import Mathlib
theorem t (A P : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![11, -10; 15, -14]) (h2 : P = !![-2, 2; -3, 2]) : ¬A = P * !![1, 0; 0, -4] * P⁻¹ ∧ A * P - P * !![1, 0; 0, -4] = !![10, 10; 15, 10] := by
  have h4 : IsUnit P.det := by
    rw [h2]
    norm_num [Matrix.det_fin_two_of]
  refine ⟨fun h5 => ?_, ?_⟩
  · have h6 : A * P = P * !![1, 0; 0, -4] := by rw [h5, Matrix.nonsing_inv_mul_cancel_right _ _ h4]
    have h7 := congrFun (congrFun h6 0) 0
    rw [h1, h2] at h7
    norm_num [Matrix.mul_apply, Fin.sum_univ_two] at h7
  · subst h1 h2
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.mul_apply, Fin.sum_univ_two]
<|/tool|>
<|A|>no,R=[[10,10],[15,10]]<|/A|><|endoftext|>
```

**33.7.** The orthogonal projection of v onto the line ℝ u in
`EuclideanSpace ℝ (Fin 2)` (`Submodule.starProjection_singleton`), read back to
`Fin 2 → ℝ` through `EuclideanSpace.equiv`.

Largest admitted record of seeds 1-400: seed 84, 218 tokens

```lane
stage: 33.7
lane: stage33_projection stage33_projection_edge
tool: lean
kind: value
type: vector
hole-type: Fin 2 → ℝ
op: vector_projection(d1, d2)
exclude: search('^Solve this', q)
```

```record
stage: 33.7
lane: stage33_projection
seed: 3
source: sampler
tool: lean
kind: value
tokens: 192
---
Compute exactly. Compute the orthogonal projection of v onto u. Inputs: u=[3,−3], v=[0,4].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (EuclideanSpace.equiv (Fin 2) ℝ) ((ℝ ∙ (!₂[3, -3] : EuclideanSpace ℝ (Fin 2))).starProjection !₂[0, 4]) = ![-2, 2] := by
  rw [Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)]
  ext i
  fin_cases i <;> norm_num [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[−2,2]<|/A|><|endoftext|>
```
```record
stage: 33.7
lane: stage33_projection
seed: 171
source: sampler
tool: lean
kind: value
tokens: 207
---
Compute exactly. Compute the orthogonal projection of v onto u. Inputs: u=[3,1], v=[1,−4].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (EuclideanSpace.equiv (Fin 2) ℝ) ((ℝ ∙ (!₂[3, 1] : EuclideanSpace ℝ (Fin 2))).starProjection !₂[1, -4]) = ![-3 / 10, -1 / 10] := by
  rw [Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)]
  ext i
  fin_cases i <;> norm_num [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[−3/10,−1/10]<|/A|><|endoftext|>
```
```record
stage: 33.7
lane: stage33_projection_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 213
---
Compute exactly. Compute the orthogonal projection of v onto u. Inputs: u=[−4,−1], v=[−4,2].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (EuclideanSpace.equiv (Fin 2) ℝ) ((ℝ ∙ (!₂[-4, -1] : EuclideanSpace ℝ (Fin 2))).starProjection !₂[-4, 2]) = ![-56 / 17, -14 / 17] := by
  rw [Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)]
  ext i
  fin_cases i <;> norm_num [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[−56/17,−14/17]<|/A|><|endoftext|>
```
```record
stage: 33.7
lane: stage33_projection_edge
seed: 201
source: sampler
tool: lean
kind: value
tokens: 207
---
Compute exactly. Compute the orthogonal projection of v onto u. Inputs: u=[1,−5], v=[−1,0].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (EuclideanSpace.equiv (Fin 2) ℝ) ((ℝ ∙ (!₂[1, -5] : EuclideanSpace ℝ (Fin 2))).starProjection !₂[-1, 0]) = ![-1 / 26, 5 / 26] := by
  rw [Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)]
  ext i
  fin_cases i <;> norm_num [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[−1/26,5/26]<|/A|><|endoftext|>
```

```record
stage: 33.7
lane: stage33_projection
seed: 84
source: sampler
tool: lean
kind: value
tokens: 218
---
Task (orthogonality and Projections): Compute the orthogonal projection of v onto u. Setup: u=[−5,2], v=[−5,3].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (EuclideanSpace.equiv (Fin 2) ℝ) ((ℝ ∙ (!₂[-5, 2] : EuclideanSpace ℝ (Fin 2))).starProjection !₂[-5, 3]) = ![-155 / 29, 62 / 29] := by
  rw [Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)]
  ext i
  fin_cases i <;> norm_num [EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[−155/29,62/29]<|/A|><|endoftext|>
```

W-API2 (ruling 6): the Python half `vector_projection` prints `v.project(u)`, the same as (v·u / u·u) u, or the projection matrix u uᵀ / (u·u) applied to v, as a column `Matrix` (type `vector`).

```lane
stage: 33.7
lane: stage33_projection stage33_projection_edge
tool: python
type: vector
exclude: search('^Solve this', q)
op: vector_projection(d1, d2)
```

```record
stage: 33.7
lane: stage33_projection
seed: 4
source: sampler
tool: python
kind: value
tokens: 87
---
Orthogonality and Projections. Compute the orthogonal projection of v onto u. Given u=[−4,1], v=[2,−3].
Use Python.
<|tool|>python
import sympy
print(sympy.Matrix([2, -3]).project(sympy.Matrix([-4, 1])))
<|/tool|>
<|A|>[44/17,−11/17]<|/A|><|endoftext|>
```

```record
stage: 33.7
lane: stage33_projection
seed: 5
source: sampler
tool: python
kind: value
tokens: 94
---
Compute the orthogonal projection of v onto u. Here u=[5,3], v=[−5,2].
Use Python.
<|tool|>python
import sympy
u = sympy.Matrix([5, 3])
print(u * u.T * sympy.Matrix([-5, 2]) / u.dot(u))
<|/tool|>
<|A|>[−95/34,−57/34]<|/A|><|endoftext|>
```

```record
stage: 33.7
lane: stage33_projection_edge
seed: 14
source: sampler
tool: python
kind: value
tokens: 102
---
Work the exact case. Compute the orthogonal projection of v onto u. Data: u=[5,3], v=[−2,−1].
Use Python.
<|tool|>python
import sympy
u = sympy.Matrix([5, 3])
print(sympy.Matrix([-2, -1]).dot(u) / u.dot(u) * u)
<|/tool|>
<|A|>[−65/34,−39/34]<|/A|><|endoftext|>
```

```record
stage: 33.7
lane: stage33_projection_edge
seed: 28
source: sampler
tool: python
kind: value
tokens: 76
---
Compute the orthogonal projection of v onto u. Here u=[−3,3], v=[4,−3].
Use Python.
<|tool|>python
import sympy
print(sympy.Matrix([4, -3]).project(sympy.Matrix([-3, 3])))
<|/tool|>
<|A|>[7/2,−7/2]<|/A|><|endoftext|>
```

**33.8.** Mathlib's `InnerProductSpace.gramSchmidt` does not normalize, which is
what the DSL answer is (its first row is u1). The two vectors are the rows of
the stated matrix.

Largest admitted record of seeds 1-400: seed 69, 423 tokens

```lane
stage: 33.8
lane: stage33_gram_schmidt stage33_gram_schmidt_edge
tool: lean
kind: value
type: matrix
hole-type: Matrix (Fin 2) (Fin 2) ℝ
op: gram_schmidt_pair(d1, d2)
exclude: search('^Solve this', q)
```

```record
stage: 33.8
lane: stage33_gram_schmidt
seed: 4
source: sampler
tool: lean
kind: value
tokens: 417
---
Gram-Schmidt Lite. Orthogonalize v2 against u1 (Gram-Schmidt). Given u1=[−4,1], v2=[2,−3].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Matrix.of (fun i : Fin 2 => (EuclideanSpace.equiv (Fin 2) ℝ) (InnerProductSpace.gramSchmidt ℝ ![(!₂[-4, 1] : EuclideanSpace ℝ (Fin 2)), !₂[2, -3]] i)) = !![-4, 1; -10 / 17, -40 / 17] := by
  have h1 : InnerProductSpace.gramSchmidt ℝ ![(!₂[-4, 1] : EuclideanSpace ℝ (Fin 2)), !₂[2, -3]] 0 = !₂[-4, 1] := InnerProductSpace.gramSchmidt_bot ℝ _
  have h2 := InnerProductSpace.gramSchmidt_def ℝ ![(!₂[-4, 1] : EuclideanSpace ℝ (Fin 2)), !₂[2, -3]] 1
  rw [show Finset.Iio (1 : Fin 2) = {0} by decide +kernel, Finset.sum_singleton, h1, Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)] at h2
  ext i j
  fin_cases i <;> fin_cases j <;> norm_num [h1, h2, EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[[−4,1],[−10/17,−40/17]]<|/A|><|endoftext|>
```
```record
stage: 33.8
lane: stage33_gram_schmidt
seed: 69
source: sampler
tool: lean
kind: value
tokens: 423
---
Task (gram-Schmidt Lite): Orthogonalize v2 against u1 (Gram-Schmidt). Setup: u1=[−4,−3], v2=[−4,4].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Matrix.of (fun i : Fin 2 => (EuclideanSpace.equiv (Fin 2) ℝ) (InnerProductSpace.gramSchmidt ℝ ![(!₂[-4, -3] : EuclideanSpace ℝ (Fin 2)), !₂[-4, 4]] i)) = !![-4, -3; -84 / 25, 112 / 25] := by
  have h1 : InnerProductSpace.gramSchmidt ℝ ![(!₂[-4, -3] : EuclideanSpace ℝ (Fin 2)), !₂[-4, 4]] 0 = !₂[-4, -3] := InnerProductSpace.gramSchmidt_bot ℝ _
  have h2 := InnerProductSpace.gramSchmidt_def ℝ ![(!₂[-4, -3] : EuclideanSpace ℝ (Fin 2)), !₂[-4, 4]] 1
  rw [show Finset.Iio (1 : Fin 2) = {0} by decide +kernel, Finset.sum_singleton, h1, Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)] at h2
  ext i j
  fin_cases i <;> fin_cases j <;> norm_num [h1, h2, EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[[−4,−3],[−84/25,112/25]]<|/A|><|endoftext|>
```
```record
stage: 33.8
lane: stage33_gram_schmidt_edge
seed: 176
source: sampler
tool: lean
kind: value
tokens: 412
---
Task (gram-Schmidt Lite): Orthogonalize v2 against u1 (Gram-Schmidt). Setup: u1=[−2,−4], v2=[1,5].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Matrix.of (fun i : Fin 2 => (EuclideanSpace.equiv (Fin 2) ℝ) (InnerProductSpace.gramSchmidt ℝ ![(!₂[-2, -4] : EuclideanSpace ℝ (Fin 2)), !₂[1, 5]] i)) = !![-2, -4; -6 / 5, 3 / 5] := by
  have h1 : InnerProductSpace.gramSchmidt ℝ ![(!₂[-2, -4] : EuclideanSpace ℝ (Fin 2)), !₂[1, 5]] 0 = !₂[-2, -4] := InnerProductSpace.gramSchmidt_bot ℝ _
  have h2 := InnerProductSpace.gramSchmidt_def ℝ ![(!₂[-2, -4] : EuclideanSpace ℝ (Fin 2)), !₂[1, 5]] 1
  rw [show Finset.Iio (1 : Fin 2) = {0} by decide +kernel, Finset.sum_singleton, h1, Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)] at h2
  ext i j
  fin_cases i <;> fin_cases j <;> norm_num [h1, h2, EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[[−2,−4],[−6/5,3/5]]<|/A|><|endoftext|>
```
```record
stage: 33.8
lane: stage33_gram_schmidt_edge
seed: 224
source: sampler
tool: lean
kind: value
tokens: 402
---
Orthogonalize v2 against u1 (Gram-Schmidt). Here u1=[−2,2], v2=[−4,3].
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Matrix.of (fun i : Fin 2 => (EuclideanSpace.equiv (Fin 2) ℝ) (InnerProductSpace.gramSchmidt ℝ ![(!₂[-2, 2] : EuclideanSpace ℝ (Fin 2)), !₂[-4, 3]] i)) = !![-2, 2; -1 / 2, -1 / 2] := by
  have h1 : InnerProductSpace.gramSchmidt ℝ ![(!₂[-2, 2] : EuclideanSpace ℝ (Fin 2)), !₂[-4, 3]] 0 = !₂[-2, 2] := InnerProductSpace.gramSchmidt_bot ℝ _
  have h2 := InnerProductSpace.gramSchmidt_def ℝ ![(!₂[-2, 2] : EuclideanSpace ℝ (Fin 2)), !₂[-4, 3]] 1
  rw [show Finset.Iio (1 : Fin 2) = {0} by decide +kernel, Finset.sum_singleton, h1, Submodule.starProjection_singleton, EuclideanSpace.norm_eq, Real.sq_sqrt (by positivity)] at h2
  ext i j
  fin_cases i <;> fin_cases j <;> norm_num [h1, h2, EuclideanSpace.inner_eq_star_dotProduct, dotProduct, Fin.sum_univ_two]
<|/tool|>
<|A|>[[−2,2],[−1/2,−1/2]]<|/A|><|endoftext|>
```

W-API2 (ruling 6): the Python half `gram_schmidt_pair` stacks u1 and the orthogonalized v2 as the rows of a `Matrix`: by `sympy.GramSchmidt` (not normalized, as the question and the DSL), by `v2 - v2.project(u1)`, or by the dot-product coefficient. `sympy.GramSchmidt` refuses a dependent pair, so that emitter steps aside where v2 is a multiple of u1.

```lane
stage: 33.8
lane: stage33_gram_schmidt stage33_gram_schmidt_edge
tool: python
type: matrix
exclude: search('^Solve this', q)
op: gram_schmidt_pair(d1, d2)
```

```record
stage: 33.8
lane: stage33_gram_schmidt
seed: 3
source: sampler
tool: python
kind: value
tokens: 105
---
Compute exactly. Orthogonalize v2 against u1 (Gram-Schmidt). Inputs: u1=[3,−3], v2=[0,4].
Use Python.
<|tool|>python
import sympy
print(sympy.Matrix([w.T for w in sympy.GramSchmidt([sympy.Matrix([3, -3]), sympy.Matrix([0, 4])])]))
<|/tool|>
<|A|>[[3,−3],[2,2]]<|/A|><|endoftext|>
```

```record
stage: 33.8
lane: stage33_gram_schmidt
seed: 5
source: sampler
tool: python
kind: value
tokens: 109
---
Orthogonalize v2 against u1 (Gram-Schmidt). Here u1=[5,3], v2=[−5,2].
Use Python.
<|tool|>python
import sympy
print(sympy.Matrix([w.T for w in sympy.GramSchmidt([sympy.Matrix([5, 3]), sympy.Matrix([-5, 2])])]))
<|/tool|>
<|A|>[[5,3],[−75/34,125/34]]<|/A|><|endoftext|>
```

```record
stage: 33.8
lane: stage33_gram_schmidt_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 129
---
Compute exactly. Orthogonalize v2 against u1 (Gram-Schmidt). Inputs: u1=[−4,−1], v2=[−4,2].
Use Python.
<|tool|>python
import sympy
u1 = sympy.Matrix([-4, -1])
v2 = sympy.Matrix([-4, 2])
print(sympy.Matrix([u1.T, (v2 - v2.project(u1)).T]))
<|/tool|>
<|A|>[[−4,−1],[−12/17,48/17]]<|/A|><|endoftext|>
```

```record
stage: 33.8
lane: stage33_gram_schmidt_edge
seed: 14
source: sampler
tool: python
kind: value
tokens: 113
---
Work the exact case. Orthogonalize v2 against u1 (Gram-Schmidt). Data: u1=[5,3], v2=[−2,−1].
Use Python.
<|tool|>python
import sympy
print(sympy.Matrix([w.T for w in sympy.GramSchmidt([sympy.Matrix([5, 3]), sympy.Matrix([-2, -1])])]))
<|/tool|>
<|A|>[[5,3],[−3/34,5/34]]<|/A|><|endoftext|>
```

**33.9.** The question asks for the solution of the normal equations, so the
statement is the normal equation `(Aᵀ A) x̂ = Aᵀ b`; its uniqueness theorem
needs Aᵀ A ≠ 0, which a nonzero column gives.

Largest admitted record of seeds 1-400: seed 313, 250 tokens

```lane
stage: 33.9
lane: stage33_least_squares stage33_least_squares_edge
tool: lean
kind: value
type: rational
hole-type: ℚ
op: normal_equation_solution(d1, d2)
```

```record
stage: 33.9
lane: stage33_least_squares
seed: 13
source: sampler
tool: lean
kind: value
tokens: 232
---
Solve this least Squares. Values: A=[[2],[2],[2]], b=[−1,6,−2].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 1) ℚ) (h1 : A = !![2; 2; 2]) : (A.transpose * A).mulVec ![1 / 2] = A.transpose.mulVec ![-1, 6, -2] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>1/2<|/A|><|endoftext|>
```
```record
stage: 33.9
lane: stage33_least_squares
seed: 313
source: sampler
tool: lean
kind: value
tokens: 250
---
Task (least Squares): Solve the least-squares normal equations for x̂. Setup: A=[[4],[4],[1]], b=[−1,−2,−4].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 1) ℚ) (h1 : A = !![4; 4; 1]) : (A.transpose * A).mulVec ![-16 / 33] = A.transpose.mulVec ![-1, -2, -4] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>−16/33<|/A|><|endoftext|>
```
```record
stage: 33.9
lane: stage33_least_squares_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 244
---
Solve the least-squares normal equations for x̂. Use the stated data: A=[[1],[3],[1]], b=[3,3,3].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 1) ℚ) (h1 : A = !![1; 3; 1]) : (A.transpose * A).mulVec ![15 / 11] = A.transpose.mulVec ![3, 3, 3] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>15/11<|/A|><|endoftext|>
```
```record
stage: 33.9
lane: stage33_least_squares_edge
seed: 149
source: sampler
tool: lean
kind: value
tokens: 238
---
Solve this least Squares. Values: A=[[3],[4],[2]], b=[−2,−4,−4].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 3) (Fin 1) ℚ) (h1 : A = !![3; 4; 2]) : (A.transpose * A).mulVec ![-30 / 29] = A.transpose.mulVec ![-2, -4, -4] := by
  subst h1
  ext i
  fin_cases i
  simp only [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply, Matrix.cons_val', Matrix.cons_val_zero, Matrix.cons_val_succ, Matrix.empty_val', Matrix.cons_val_fin_one, add_zero]
  norm_num
<|/tool|>
<|A|>−30/29<|/A|><|endoftext|>
```

W-API2 (ruling 6): the Python half `least_squares_one_column` prints x̂ by `A.solve_least_squares(b)`, by the normal equations (`(A.T * A).inv() * A.T * b` or `(A.T * A).solve(A.T * b)`), or by `A.QRdecomposition()` and R x̂ = Qᵀ b; each is a 1x1 `Matrix`, and `[0]` is x̂.

```lane
stage: 33.9
lane: stage33_least_squares stage33_least_squares_edge
tool: python
type: rational
op: least_squares_one_column(d1, d2)
```

```record
stage: 33.9
lane: stage33_least_squares
seed: 2
source: sampler
tool: python
kind: value
tokens: 106
---
Work the exact case. Solve the least-squares normal equations for x̂. Data: A=[[1],[1],[1]], b=[1,−2,6].
Use Python.
<|tool|>python
import sympy
A = sympy.Matrix([[1], [1], [1]])
print(((A.T * A).inv() * A.T * sympy.Matrix([1, -2, 6]))[0])
<|/tool|>
<|A|>5/3<|/A|><|endoftext|>
```

```record
stage: 33.9
lane: stage33_least_squares
seed: 4
source: sampler
tool: python
kind: value
tokens: 99
---
Solve the least-squares normal equations for x̂. Data: A=[[1],[4],[4]], b=[−2,−3,−3].
Use Python.
<|tool|>python
import sympy
print(sympy.Matrix([[1], [4], [4]]).solve_least_squares(sympy.Matrix([-2, -3, -3]))[0])
<|/tool|>
<|A|>−26/33<|/A|><|endoftext|>
```

```record
stage: 33.9
lane: stage33_least_squares_edge
seed: 14
source: sampler
tool: python
kind: value
tokens: 107
---
Compute exactly. Solve the least-squares normal equations for x̂. Inputs: A=[[5],[2],[3]], b=[0,0,−3].
Use Python.
<|tool|>python
import sympy
A = sympy.Matrix([[5], [2], [3]])
print(((A.T * A).inv() * A.T * sympy.Matrix([0, 0, -3]))[0])
<|/tool|>
<|A|>−9/38<|/A|><|endoftext|>
```

```record
stage: 33.9
lane: stage33_least_squares_edge
seed: 57
source: sampler
tool: python
kind: value
tokens: 109
---
Compute exactly. Solve the least-squares normal equations for x̂. Inputs: A=[[5],[5],[1]], b=[−1,4,1].
Use Python.
<|tool|>python
import sympy
Q, R = sympy.Matrix([[5], [5], [1]]).QRdecomposition()
print(R.solve(Q.T * sympy.Matrix([-1, 4, 1]))[0])
<|/tool|>
<|A|>16/51<|/A|><|endoftext|>
```

**33.10.** xᵀ A x over ℤ, by `decide +kernel`.

Largest admitted record of seeds 1-400: seed 157, 146 tokens

```lane
stage: 33.10
lane: stage33_quadratic_form stage33_quadratic_form_edge
tool: lean
kind: value
type: int
hole-type: ℤ
op: quadratic_form_value(d1, d2)
```

```record
stage: 33.10
lane: stage33_quadratic_form
seed: 2
source: sampler
tool: lean
kind: value
tokens: 142
---
Work the exact case. Compute the quadratic form xᵀAx. Data: A=[[−5,−4],[−4,−4]], x=[1,−2].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (x : Fin 2 → ℤ) (h1 : x = ![1, -2]) : x ⬝ᵥ (!![-5, -4; -4, -4] : Matrix (Fin 2) (Fin 2) ℤ).mulVec x = -5 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>−5<|/A|><|endoftext|>
```
```record
stage: 33.10
lane: stage33_quadratic_form
seed: 157
source: sampler
tool: lean
kind: value
tokens: 146
---
Task (quadratic Forms): Compute the quadratic form xᵀAx. Setup: A=[[−2,−3],[−3,−5]], x=[−4,1].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (x : Fin 2 → ℤ) (h1 : x = ![-4, 1]) : x ⬝ᵥ (!![-2, -3; -3, -5] : Matrix (Fin 2) (Fin 2) ℤ).mulVec x = -13 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>−13<|/A|><|endoftext|>
```
```record
stage: 33.10
lane: stage33_quadratic_form_edge
seed: 31
source: sampler
tool: lean
kind: value
tokens: 142
---
Quadratic Forms. Compute the quadratic form xᵀAx. Given A=[[−4,1],[1,−3]], x=[−4,−2].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (x : Fin 2 → ℤ) (h1 : x = ![-4, -2]) : x ⬝ᵥ (!![-4, 1; 1, -3] : Matrix (Fin 2) (Fin 2) ℤ).mulVec x = -60 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>−60<|/A|><|endoftext|>
```
```record
stage: 33.10
lane: stage33_quadratic_form_edge
seed: 55
source: sampler
tool: lean
kind: value
tokens: 145
---
Work the exact case. Compute the quadratic form xᵀAx. Data: A=[[−2,−3],[−3,−1]], x=[−3,−2].
Use Lean.
<|tool|>lean
import Mathlib
theorem t (x : Fin 2 → ℤ) (h1 : x = ![-3, -2]) : x ⬝ᵥ (!![-2, -3; -3, -1] : Matrix (Fin 2) (Fin 2) ℤ).mulVec x = -58 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>−58<|/A|><|endoftext|>
```

W-API2 (ruling 6): the Python half `quadratic_form_value` prints `(x.T * A * x)[0]` or `x.dot(A * x)`.

```lane
stage: 33.10
lane: stage33_quadratic_form stage33_quadratic_form_edge
tool: python
type: int
op: quadratic_form_value(d1, d2)
```

```record
stage: 33.10
lane: stage33_quadratic_form
seed: 4
source: sampler
tool: python
kind: value
tokens: 98
---
Quadratic Forms. Compute the quadratic form xᵀAx. Given A=[[−4,1],[1,2]], x=[−2,−3].
Use Python.
<|tool|>python
import sympy
x = sympy.Matrix([-2, -3])
print((x.T * sympy.Matrix([[-4, 1], [1, 2]]) * x)[0])
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 33.10
lane: stage33_quadratic_form
seed: 8
source: sampler
tool: python
kind: value
tokens: 91
---
Solve this quadratic Forms. Values: A=[[1,−3],[−3,−2]], x=[−4,−3].
Use Python.
<|tool|>python
import sympy
x = sympy.Matrix([-4, -3])
print((x.T * sympy.Matrix([[1, -3], [-3, -2]]) * x)[0])
<|/tool|>
<|A|>−74<|/A|><|endoftext|>
```

```record
stage: 33.10
lane: stage33_quadratic_form_edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 98
---
Compute exactly. Compute the quadratic form xᵀAx. Inputs: A=[[−4,−1],[−1,−4]], x=[3,3].
Use Python.
<|tool|>python
import sympy
x = sympy.Matrix([3, 3])
print(x.dot(sympy.Matrix([[-4, -1], [-1, -4]]) * x))
<|/tool|>
<|A|>−90<|/A|><|endoftext|>
```

```record
stage: 33.10
lane: stage33_quadratic_form_edge
seed: 14
source: sampler
tool: python
kind: value
tokens: 95
---
Work the exact case. Compute the quadratic form xᵀAx. Data: A=[[5,3],[3,−2]], x=[0,0].
Use Python.
<|tool|>python
import sympy
x = sympy.Matrix([0, 0])
print((x.T * sympy.Matrix([[5, 3], [3, -2]]) * x)[0])
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

**33.11.** Positive definite from xᵀ A x > 0 for every x ≠ 0: with a = A 0 0
and d the other diagonal entry, a·xᵀAx = (a x₀ + b x₁)² + det·x₁², and
`nlinarith` takes the two squares as hints. Not positive definite from one
vector x ≠ 0 with xᵀ A x ≤ 0 (`Matrix.PosDef.dotProduct_mulVec_pos`): e₁ when
a ≤ 0, else (−b, a).

Largest admitted record of seeds 1-400: seed 157, 389 tokens

```lane
stage: 33.11
lane: stage33_positive_definite stage33_positive_definite_edge
tool: lean
kind: value verdict
type: tuple
type: yes,m=($0,$1) => pattern
type: no,m=($0,$1) => pattern
hole-type: ℚ
op: positive_definite_minors(d1)
```

```record
stage: 33.11
lane: stage33_positive_definite
seed: 2
source: sampler
tool: lean
kind: value
tokens: 243
---
Task (positive Definiteness): Is A positive definite? (symmetric 2×2) Setup: A=[[−4,−3],[−3,−3]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![-4, -3; -3, -3]) : ¬ A.PosDef ∧ A 0 0 = -4 ∧ A.det = 3 := by
  subst h1
  refine ⟨fun h2 => ?_, by norm_num, by norm_num [Matrix.det_fin_two_of]⟩
  have h3 := h2.dotProduct_mulVec_pos (x := ![1, 0]) (by intro h4; have h5 := congrFun h4 0; norm_num at h5)
  norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h3
<|/tool|>
<|A|>no,m=(−4,3)<|/A|><|endoftext|>
```
```record
stage: 33.11
lane: stage33_positive_definite
seed: 157
source: sampler
tool: lean
kind: value
tokens: 389
---
Task (positive Definiteness): Is A positive definite? (symmetric 2×2) Setup: A=[[1,−3],[−3,12]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![1, -3; -3, 12]) : A.PosDef ∧ A 0 0 = 1 ∧ A.det = 3 := by
  subst h1
  refine ⟨Matrix.posDef_iff_dotProduct_mulVec.2 ⟨Matrix.IsHermitian.ext fun (i j : Fin 2) => ?_, fun (x : Fin 2 → ℚ) h2 => ?_⟩, by norm_num, by norm_num [Matrix.det_fin_two_of]⟩
  · fin_cases i <;> fin_cases j <;> rfl
  · have h3 : x 0 ≠ 0 ∨ x 1 ≠ 0 := by
      by_contra h3
      simp only [not_or, not_not] at h3
      exact h2 (by ext i; fin_cases i <;> simp [h3])
    simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
    rcases h3 with h3 | h3 <;> nlinarith [sq_nonneg (x 0 - 3 * x 1), sq_nonneg (-3 * x 0 + 12 * x 1), sq_pos_of_ne_zero h3]
<|/tool|>
<|A|>yes,m=(1,3)<|/A|><|endoftext|>
```
```record
stage: 33.11
lane: stage33_positive_definite_edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 238
---
Compute exactly. Is A positive definite? (symmetric 2×2) Inputs: A=[[−3,0],[0,−3]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![-3, 0; 0, -3]) : ¬ A.PosDef ∧ A 0 0 = -3 ∧ A.det = 9 := by
  subst h1
  refine ⟨fun h2 => ?_, by norm_num, by norm_num [Matrix.det_fin_two_of]⟩
  have h3 := h2.dotProduct_mulVec_pos (x := ![1, 0]) (by intro h4; have h5 := congrFun h4 0; norm_num at h5)
  norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_two] at h3
<|/tool|>
<|A|>no,m=(−3,9)<|/A|><|endoftext|>
```
```record
stage: 33.11
lane: stage33_positive_definite_edge
seed: 245
source: sampler
tool: lean
kind: value
tokens: 389
---
Degenerate positive Definiteness: Is A positive definite? (symmetric 2×2) Data: A=[[3,0],[0,6]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![3, 0; 0, 6]) : A.PosDef ∧ A 0 0 = 3 ∧ A.det = 18 := by
  subst h1
  refine ⟨Matrix.posDef_iff_dotProduct_mulVec.2 ⟨Matrix.IsHermitian.ext fun (i j : Fin 2) => ?_, fun (x : Fin 2 → ℚ) h2 => ?_⟩, by norm_num, by norm_num [Matrix.det_fin_two_of]⟩
  · fin_cases i <;> fin_cases j <;> rfl
  · have h3 : x 0 ≠ 0 ∨ x 1 ≠ 0 := by
      by_contra h3
      simp only [not_or, not_not] at h3
      exact h2 (by ext i; fin_cases i <;> simp [h3])
    simp [Matrix.mulVec, dotProduct, Fin.sum_univ_two]
    rcases h3 with h3 | h3 <;> nlinarith [sq_nonneg (3 * x 0 + 0 * x 1), sq_nonneg (0 * x 0 + 6 * x 1), sq_pos_of_ne_zero h3]
<|/tool|>
<|A|>yes,m=(3,18)<|/A|><|endoftext|>
```

## 4. Beside lane: 33.12

The question asks to "assemble the dimension and eigenvalues of A". A 2x2
matrix has no dimension of its own (its column space has one, its kernel has
one, and the space it acts on is 2-dimensional). The DSL answer writes
`dim=1` on every draw with det A = 0 and `dim=2` otherwise: it is the rank.
So the question does not decide the first half of its answer. The sibling
asks for the rank by name; the statement is `A.rank = ?1 ∧ spectrum ℚ A = ?2`
(rank 2 from `Matrix.rank_of_isUnit`, rank 1 from a factorisation u vᵀ and a
nonzero entry, as band 32's `det_rank`).

```lane
stage: 33.12
lane: stage33_concept_assembly stage33_concept_assembly_edge
tool: lean
kind: value
type: record
read: rank=$0, eig={$1, $2} => ($0, {$1, $2})
hole-type: ℕ ; Set ℚ
op: rank_and_eigenvalues(d1)
```

```record
stage: 33.12
lane: stage33_concept_assembly
seed: 2
source: beside
tool: lean
kind: value
note: §8 B-1: the sibling asks for the rank, which is what the DSL writes as `dim`
tokens: 576
---
Find the rank of A and the eigenvalues of A. Data: A=[[−4,0],[4,0]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![-4, 0; 4, 0]) : A.rank = 1 ∧ spectrum ℚ A = {-4, 0} := by
  subst h1
  refine ⟨?_, ?_⟩
  · refine le_antisymm ((congrArg Matrix.rank ?_).trans_le (Matrix.rank_vecMulVec_le ![1, -1] ![-4, 0])) ((Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_unique]))).symm.trans_le (Matrix.rank_submatrix_le _ ![0] ![0]))
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [Matrix.vecMulVec]
  · have h1 : (!![-4, 0; 4, 0] : Matrix (Fin 2) (Fin 2) ℚ).trace = -4 := by norm_num [Matrix.trace_fin_two]
    have h2 : (!![-4, 0; 4, 0] : Matrix (Fin 2) (Fin 2) ℚ).det = 0 := by norm_num [Matrix.det_fin_two_of]
    ext x
    rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
    simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
    constructor
    · intro h3
      have h4 : (x + 4) * x = 0 := by linear_combination h3
      rcases mul_eq_zero.1 h4 with h5 | h5
      · left
        linarith
      · right
        linarith
    · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>rank=1, eig={−4, 0}<|/A|><|endoftext|>
```
```record
stage: 33.12
lane: stage33_concept_assembly_edge
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-1: as the standard lane; a rank-2 instance
tokens: 482
---
Find the rank of A and the eigenvalues of A. Data: A=[[2,1],[1,2]].
<|tool|>lean
import Mathlib
theorem t (A : Matrix (Fin 2) (Fin 2) ℚ) (h1 : A = !![2, 1; 1, 2]) : A.rank = 2 ∧ spectrum ℚ A = {1, 3} := by
  subst h1
  refine ⟨?_, ?_⟩
  · exact Matrix.rank_of_isUnit _ ((Matrix.isUnit_iff_isUnit_det _).2 (by norm_num [Matrix.det_fin_two]))
  · have h1 : (!![2, 1; 1, 2] : Matrix (Fin 2) (Fin 2) ℚ).trace = 4 := by norm_num [Matrix.trace_fin_two]
    have h2 : (!![2, 1; 1, 2] : Matrix (Fin 2) (Fin 2) ℚ).det = 3 := by norm_num [Matrix.det_fin_two_of]
    ext x
    rw [Matrix.mem_spectrum_iff_isRoot_charpoly, Matrix.charpoly_fin_two, h1, h2]
    simp only [Polynomial.IsRoot.def, Polynomial.eval_add, Polynomial.eval_sub, Polynomial.eval_mul, Polynomial.eval_pow, Polynomial.eval_X, Polynomial.eval_C, Set.mem_insert_iff, Set.mem_singleton_iff]
    constructor
    · intro h3
      have h4 : (x - 1) * (x - 3) = 0 := by linear_combination h3
      rcases mul_eq_zero.1 h4 with h5 | h5
      · left
        linarith
      · right
        linarith
    · rintro (h3 | h3) <;> subst h3 <;> norm_num
<|/tool|>
<|A|>rank=2, eig={1, 3}<|/A|><|endoftext|>
```

## 5. None lanes

**33.13 stage33_symmetric_eigenvalues_edge.** All 75 draws state one matrix,
A=[[1,3/4],[3/4,1]], with the answer `1/4,7/4`. A record would teach one
question-answer pair, and the standard lane already draws that matrix on 15
of its 325 draws.

**33.15 (both lanes).** "Find a unit eigenvector of A for eigenvalue λ" has
two answers, v and −v. The DSL answer is the one whose first nonzero entry is
positive (`[0,1]`, never `[0,−1]`, on the seed-2 matrix A=[[−4,0],[4,0]],
λ=0). None of the 32 templates states that convention, so the answer is not
a function of the question. A Lean statement that pins one vector must add a
sign condition the question does not give; that is a sibling, and the open
question in §9 asks whether to build one.

## 6. Contract check

- The verdict of 33.2 is binary (52% `not_basis`). The frames do not predict
  it: over seeds 1-400, every frame draws both verdicts.
- Leaks. The leak count of the lane statistics (every number of the answer is
  a number of the question) is high on 33.1 (106/325) and 33.2 (158/325).
  Hand-checked: 33.1's multiplier k is c2[i]/c1[i], which equals an entry of
  c2 when the matching entry of c1 is 1, and 33.2's `dim=1`/`dim=2` is the
  verdict. Neither is a copy of a given that decides the answer.
- 33.8's answer has u1 as its first row on every draw (Gram-Schmidt keeps the
  first vector). The second row is computed.

## 7. Conventions

- 33.14 `wording: 0 1`: the title "Rational Eigenvalues in [0,1]" names the
  range the generator draws the eigenvalues from. It is not a given of the
  question (the statement does not need it), so the two numbers are wording.
- A matrix that the statement uses once is written in place
  (`(!![…] : Matrix (Fin 2) (Fin 2) ℚ)`); one used twice is a binder with its
  hypothesis (STYLE §5.2, L68). 33.6 writes D in place in the `yes` statement
  and as a binder in the `no` statement, where the proof reads it.

## 8. Beside-stage requirements

| id | requirement | evidence | blocks? |
|---|---|---|---|
| B-1 | 33.12's sibling asks for "the rank of A" where 33.12 writes "the dimension of A", and writes its answer in the sibling notation (`rank=1, eig={−4, 0}`) | `dim` equals the rank on 400/400 draws (`dim=1` iff det A = 0), and no template defines "dimension" | yes: without it the first half of the answer is not a function of the question |

## 9. Open questions for the maintainer

- 33.15: build a sibling that states the sign convention ("the unit
  eigenvector whose first nonzero entry is positive")? Its statement needs
  `EuclideanSpace ℝ (Fin 2)` for the norm and a uniqueness proof that the
  eigenspace is a line; I did not build it.
- 33.1, 33.5, 33.6, 33.11: the certificate (det, k, A v, the residual, the
  minors) is a convention of the DSL answer that the question does not ask
  for. It is fixed by the verdict, so the trace shape is still a function of
  the question. Keep, or file the certificate as a question defect?

## 10. Not verified

- The lint result and the admission numbers are in the W-LA33 gate file.
- The kernel check covers the admitted draws of seeds 1-400 only.
