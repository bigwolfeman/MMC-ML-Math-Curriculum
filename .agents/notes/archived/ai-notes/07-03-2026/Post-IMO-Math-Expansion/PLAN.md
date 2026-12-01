# Post-IMO Math Expansion Plan

Date: 2026-07-03

Purpose: define the next autonomous `/goal` loop after the IMO/certification
phase. The current curriculum reaches Stage 30 with IMO-lite certified proof
assembly and a real Lean/Z3 bridge. This plan adds important non-IMO substrate:
probability/statistics, linear algebra, Boolean logic, discrete structures,
calculus/analysis foundations, ML math, and finite abstract algebra.

This is not "more olympiad." The target is a well-rounded mathematical model
that can reason across contest math, formal proof, science, CS, and ML.

## Current State

Live stage map before this plan:

- Stage 0-6: arithmetic through school algebra.
- Stage 7-8: algebra / number theory strategy bridge.
- Stage 9-11: geometry.
- Stage 12-24: olympiad strategy, proof assembly, and certified domain depth.
- Stage 29: Lean/Z3 bridge with real Stage 29 Lean artifacts.
- Stage 30: IMO-lite certified proofs.

Important certification facts:

- Verified Lean artifacts now use `checker.tool=lean`, not `lean-fixture`.
- Z3/Lean are offline artifact/certification tools, not training-time tools.
- Difficulty is deprecated; new generators should default `difficulty=1.0`.
- Training traces should stay compact high-SNR DSL, not solver transcripts.
- Do not certify prose-only traces. Every new family needs exact validators or
  explicit quarantine.

## Design Rules

1. Build from executable finite cases upward.
2. Prefer exact arithmetic over floating point.
3. Use `fractions.Fraction`, integer arithmetic, brute force enumeration, or Z3
   before any numeric tolerance.
4. Use tolerances only when the concept is inherently approximate, and then make
   the tolerance visible in the validator result, not in the trace.
5. Keep trace text stable and compact:
   - `given:`
   - `goal:`
   - `signals:`
   - `recognize:`
   - `claim:`
   - `compute:`
   - `table:`
   - `check:`
   - `verified_by:`
   - `answer:`
6. Avoid natural-language filler in traces. Spin questions, not proof atoms.
7. Edge cases must be sampled deliberately:
   - `0`, `1`, empty set, singleton set;
   - identity matrices and zero matrices;
   - singular vs invertible matrices;
   - prime vs composite moduli;
   - degenerate probability events;
   - Boolean tautology/contradiction/balanced formulas;
   - group identity/inverse/order boundaries;
   - rings with zero divisors.
8. Every new oracle needs:
   - positive generated-sample test;
   - falsifying negative test;
   - edge-case test;
   - histogram or stage certification sample.
9. Do not call something C3/C4 because it looks like a proof. C3 requires bound
   verified leaves. C4 requires a pinned verified formal artifact.
10. If a concept cannot be validated cleanly in this pass, explicitly quarantine
    the substage rather than promoting fake green status.

## Stage 31: Probability and Statistics

Goal: exact probability and basic statistics with verifier-owned arithmetic.

This stage should teach finite sample spaces before continuous or approximate
statistics. Use exact fractions in traces where possible.

### Substages

31.1 finite sample space enumeration

- Count outcomes in a finite set.
- Edge cases: empty favorable set, all favorable, singleton sample space.
- Validator: enumerate sample space and recompute `|A|/|S|`.

31.2 complements and union probability

- `P(A^c)`, `P(A union B)`, overlap accounting.
- Edge cases: disjoint, nested, identical, full overlap.
- Validator: set enumeration.

31.3 conditional probability

- `P(A|B)=|A cap B|/|B|`.
- Edge cases: `B` singleton; reject `|B|=0`.
- Validator: finite set enumeration and denominator nonzero.

31.4 Bayes updates

- Two-hypothesis and three-hypothesis finite Bayes.
- Edge cases: equal priors, zero likelihood branch, normalization boundary.
- Validator: exact Fraction recomputation.

31.5 independence and dependence

- Test `P(A cap B)=P(A)P(B)`.
- Include false independence distractors.
- Validator: exact Fraction comparison.

31.6 expectation by indicator sum

- Compute expected value from distribution or indicator decomposition.
- Edge cases: zero-valued variable, constant variable, sparse support.
- Validator: exact weighted sum.

31.7 variance and standard deviation

- Use `Var(X)=E[X^2]-E[X]^2`.
- Keep answers as exact rational variance when possible; avoid irrational std
  unless the answer is intentionally symbolic.
- Validator: exact Fraction recomputation.

31.8 binomial distribution

- `P(X=k) = C(n,k)p^k(1-p)^(n-k)`.
- Edge cases: `k=0`, `k=n`, `p=0`, `p=1`, small `n`.
- Validator: exact combinatorial formula.

31.9 geometric / negative-binomial-lite

- First success and count-until-success.
- Edge cases: first trial success, delayed success, `p=1`.
- Validator: exact formula, bounded finite checks for tiny cases.

31.10 descriptive statistics

- Mean, median, mode, range, quartile-lite.
- Edge cases: repeated values, even/odd length, negative values, zero.
- Validator: exact recomputation from list.

31.11 z-scores and normalization

- Compute `z=(x-mu)/sigma` for simple exact sigma values.
- Edge cases: reject `sigma=0`.
- Validator: exact rational or Decimal recomputation.

31.12 confidence interval interpretation

- Keep arithmetic tiny and explicit; focus on endpoint calculation and
  interpretation shape.
- Validator: endpoint recomputation; reject claims that reverse meaning.

31.13 hypothesis-test arithmetic

- p-value threshold comparison and reject/fail-to-reject decision.
- No deep statistical inference prose.
- Validator: numeric threshold comparison with explicit inequality direction.

31.14 correlation and covariance

- Small datasets, exact means, exact covariance numerator.
- Edge cases: zero variance variable.
- Validator: exact rational recomputation; optional approximate correlation.

31.15 probability/statistics proof assembly

- 2-3 leaves: sample-space count, conditional probability, expectation.
- Validator: C3 only through bound probability/statistics leaves.

### Stage 31 Foot-Guns

- Do not teach "accept the null." Use "fail_to_reject".
- Do not use floating approximations where exact fractions are possible.
- Do not let `P(A|B)` through when `P(B)=0`.
- Avoid prose probability traces; use `event:`, `sample:`, `count:`, `P:`,
  `E:`, `Var:`.

## Stage 32: Linear Algebra I

Goal: exact computational linear algebra over integers/rationals.

### Substages

32.1 vector addition and scalar multiplication

- Validator: coordinate-wise exact recomputation.

32.2 dot product and norm squared

- Keep norm squared exact; avoid square roots unless symbolic.
- Validator: integer/Fraction recomputation.

32.3 matrix addition and scalar multiplication

- Validator: element-wise exact recomputation.

32.4 matrix multiplication

- Edge cases: identity, zero matrix, incompatible dimensions rejected.
- Validator: exact matrix multiply.

32.5 linear systems by substitution

- 2x2 systems, exact integer/rational solutions.
- Validator: plug solution into equations.

32.6 row reduction operations

- Trace row operation ledger.
- Validator: replay row operations with Fractions.

32.7 determinant 2x2 / 3x3

- Edge cases: zero determinant, repeated rows.
- Validator: exact determinant.

32.8 inverse 2x2

- Edge cases: singular rejected.
- Validator: multiply `A*A^-1=I`.

32.9 rank and nullity

- Small matrices only.
- Validator: RREF rank and nullity theorem.

32.10 linear transformation images

- Matrix times vector; composition.
- Validator: exact matrix-vector multiplication.

32.11 span membership

- Solve small linear system.
- Edge cases: no solution, infinite solutions.
- Validator: exact row reduction.

32.12 computational linear algebra assembly

- 2-3 leaves: determinant, inverse/rank, solution verification.
- Validator: bound leaves.

## Stage 33: Linear Algebra II

Goal: conceptual linear algebra with exact small matrices.

### Substages

33.1 linear independence

- Validator: RREF pivot count.

33.2 basis and dimension

- Validator: span + independence.

33.3 change of basis

- Validator: exact coordinate solve.

33.4 eigenvalues for 2x2 matrices

- Use matrices with integer eigenvalues.
- Validator: characteristic polynomial and plug check.

33.5 eigenvectors and eigenspaces

- Validator: `(A-lambda I)v=0`, nonzero vector.

33.6 diagonalization small cases

- Validator: `A=PDP^-1`.

33.7 orthogonality and projections

- Use exact dot products, simple denominators.
- Validator: projection formula and residual orthogonality.

33.8 Gram-Schmidt-lite

- Tiny 2-vector cases only at first.
- Validator: orthogonal output and span equivalence.

33.9 least squares 2x1 / 3x1

- Validator: normal equations `A^T A x = A^T b`.

33.10 quadratic forms

- Compute `x^T A x`.
- Validator: exact multiplication.

33.11 positive definiteness small criteria

- 2x2 Sylvester criterion, diagonal cases.
- Validator: exact minors/eigenvalue check for small matrices.

33.12 conceptual linear algebra assembly

- Combine basis, eigen, projection, or least-squares leaves.

## Stage 34: Boolean Algebra and Logic

Goal: executable logic for CS, formal proof, and verifier thinking.

### Substages

34.1 truth-table evaluation

- Validator: brute truth table.

34.2 De Morgan and negation normal form

- Validator: truth-table equivalence.

34.3 implication, converse, inverse, contrapositive

- Validator: truth-table equivalence/non-equivalence.

34.4 CNF conversion small formulas

- Validator: truth-table equivalence and syntactic CNF shape.

34.5 DNF conversion small formulas

- Validator: truth-table equivalence and syntactic DNF shape.

34.6 tautology / contradiction / satisfiable

- Validator: brute truth table; Z3 optional.

34.7 Boolean simplification

- Validator: equivalence plus smaller expression metric, not proof of minimality
  unless brute-force minimal search is used.

34.8 finite predicates and quantifiers

- `forall x in S`, `exists x in S`.
- Edge cases: empty-domain vacuous truth.
- Validator: finite enumeration.

34.9 quantifier negation

- Validator: finite-domain equivalence.

34.10 simple circuit equivalence

- AND/OR/NOT/XOR gates.
- Validator: truth-table or circuit evaluator.

34.11 SAT/UNSAT with Z3 artifact

- Offline Z3 artifact for small formulas.
- Validator: Z3 or brute truth table.

34.12 logic proof assembly

- 2-3 leaves: equivalence, quantifier, SAT/UNSAT.

### Stage 34 Foot-Guns

- Empty-domain quantifier cases must be deliberately sampled.
- Do not conflate implication with converse.
- If using Z3, `unknown` is not success.

## Stage 35: Sets, Relations, and Discrete Structures

Goal: finite set and relation reasoning that supports algebra, CS, and proof.

### Substages

35.1 set union/intersection/difference

- Validator: finite set operations.

35.2 Cartesian products and relation enumeration

- Validator: exact enumeration.

35.3 functions as finite maps

- Domain/codomain ledger; totality check.
- Validator: every domain element maps to exactly one codomain element.

35.4 injective / surjective / bijective

- Edge cases: domain/codomain size mismatch.
- Validator: finite map checks.

35.5 function composition and inverse

- Validator: map composition and inverse check.

35.6 equivalence relations

- Reflexive, symmetric, transitive.
- Validator: relation enumeration.

35.7 equivalence classes and partitions

- Validator: classes disjoint, cover domain.

35.8 partial orders

- Reflexive, antisymmetric, transitive.
- Validator: relation enumeration.

35.9 Hasse diagram reconstruction-lite

- Validator: cover relation from poset.

35.10 closure operations

- Transitive/reflexive closure for tiny relations.
- Validator: Floyd-Warshall or iterative closure.

35.11 graph basics

- Degree sequence, connectedness, paths.
- Validator: adjacency enumeration.

35.12 finite automata-lite

- DFA transition table, accepted/rejected word.
- Validator: simulate DFA.

35.13 discrete structures assembly

- Combine finite map, relation, graph/DFA leaves.

## Stage 36: Calculus and Analysis Foundations

Goal: core calculus substrate without pretending numeric samples prove theorems.

### Substages

36.1 slope and difference quotient

- Validator: exact arithmetic for linear/quadratic examples.

36.2 limits by simplification

- Factor/cancel simple rational expressions.
- Validator: symbolic simplification or exact nearby-independent formula check.

36.3 derivative power rule

- Validator: symbolic derivative for polynomials.

36.4 product and chain rule

- Validator: symbolic derivative.

36.5 tangent line

- Validator: derivative plus point substitution.

36.6 monotonicity intervals

- Simple polynomial derivatives with integer roots.
- Validator: sign chart over intervals.

36.7 optimization on interval

- Critical points plus endpoints.
- Validator: evaluate finite candidate set.

36.8 antiderivatives

- Polynomial/simple exponential/trig-safe cases.
- Validator: differentiate answer.

36.9 definite integrals

- Fundamental theorem with simple antiderivatives.
- Validator: exact endpoint arithmetic.

36.10 sequences and convergence intuition

- Monotone/bounded simple sequences; finite computation with symbolic bound.
- Validator: formula-specific, not generic theorem.

36.11 geometric series

- Validator: finite/closed form exact checks.

36.12 epsilon inequality atoms

- Tiny cases like `|x-a|<delta -> |mx+b-(ma+b)|<epsilon`.
- Validator: symbolic inequality algebra or Z3 real arithmetic for linear cases.

36.13 calculus assembly

- Combine derivative, critical point, endpoint, answer leaf.

### Stage 36 Foot-Guns

- Do not validate identities with sampled floats alone.
- Avoid hard transcendental simplification until a real CAS/formal path exists.
- For limits, state exactly what transformation is certified.

## Stage 37: Information Theory and ML Math Bridge

Goal: math directly relevant to ML training and model reasoning.

### Substages

37.1 logits and softmax normalization

- Validator: numeric recomputation with stable log-sum-exp.

37.2 cross entropy for one-hot labels

- Validator: `-log p_y`.

37.3 entropy of finite distribution

- Validator: exact formula with Decimal/float tolerance; base specified.

37.4 KL divergence

- Edge cases: zero probability handling.
- Validator: finite distribution formula; reject undefined branches.

37.5 covariance matrix small data

- Validator: exact or Decimal recomputation.

37.6 correlation and standardization

- Validator: finite dataset recomputation.

37.7 linear regression one variable

- Validator: closed-form slope/intercept.

37.8 least squares matrix form

- Validator: normal equations; reuse Stage 33 oracle.

37.9 gradient of simple losses

- Squared error, logistic-lite.
- Validator: symbolic derivative for tiny formulas.

37.10 regularization

- L2 penalty arithmetic and gradient.
- Validator: exact derivative.

37.11 confusion matrix metrics

- Accuracy, precision, recall, F1.
- Edge cases: zero denominator explicitly rejected or defined by policy.
- Validator: integer count recomputation.

37.12 ML math assembly

- Combine normalization, loss, gradient, metric leaves.

## Stage 38: Group Theory I

Goal: concrete finite group theory with brute-force validators.

This stage must not begin with abstract theorem prose. It begins with finite
tables and permutations because those are executable.

### Substages

38.1 binary operation table lookup

- Validator: table lookup.

38.2 closure and magma check

- Validator: every table entry belongs to carrier set.

38.3 associativity check

- Small carrier only.
- Validator: brute triple enumeration.

38.4 identity element

- Edge cases: no identity, left-only/right-only identity distractors.
- Validator: brute check.

38.5 inverses

- Validator: identity plus each element has inverse.

38.6 group table certification

- Combine closure, associativity, identity, inverse.
- Validator: brute group axioms.

38.7 cyclic groups `Z/nZ`

- Addition mod n, generator/order.
- Validator: modular arithmetic enumeration.

38.8 element order

- Edge cases: identity order 1, maximal order, non-generator.
- Validator: repeated operation.

38.9 subgroup test

- Closure, identity, inverse for subset.
- Validator: brute subset checks.

38.10 cosets and index

- Validator: compute cosets, disjoint cover.

38.11 Lagrange theorem finite check

- Do not claim theorem proof yet; verify `|H| divides |G|` in finite instance.
- Validator: group/subgroup/coset partition.

38.12 permutation groups

- Compose permutations, identity, inverse.
- Validator: permutation composition.

38.13 homomorphism finite tables

- Check `f(ab)=f(a)f(b)` for all pairs.
- Validator: brute pair enumeration.

38.14 kernel and image

- Validator: enumerate preimage of identity and image set.

38.15 normal subgroup small cases

- Check `gH=Hg` or conjugation closure.
- Validator: brute enumeration.

38.16 quotient group tiny cases

- Only when normal subgroup is verified.
- Validator: coset operation well-defined.

38.17 group action orbit/stabilizer finite check

- Validator: action law, orbit set, stabilizer subgroup, size relation.

38.18 group theory assembly

- 2-4 leaves: group axioms, subgroup, cosets, homomorphism/kernel.

### Stage 38 Foot-Guns

- Associativity cannot be inferred from closure.
- A Latin square is not automatically a group unless associativity and identity
  are verified.
- Cosets require a subgroup first.
- Quotients require normality.
- Avoid theorem names as magic steps. Use exact finite checks first.

## Stage 39: Rings, Fields, and Modular Algebra

Goal: concrete finite rings/fields and polynomial arithmetic.

### Substages

39.1 ring operation tables

- Addition and multiplication tables.
- Validator: table lookup and closure.

39.2 ring axioms finite check

- Additive abelian group, multiplication associativity, distributivity.
- Validator: brute enumeration.

39.3 `Z/nZ` arithmetic

- Validator: modular arithmetic.

39.4 units in `Z/nZ`

- Validator: gcd or brute inverse.

39.5 zero divisors and nilpotents

- Validator: enumerate products/powers.

39.6 field test for `Z/nZ`

- Prime modulus field, composite non-field.
- Validator: every nonzero element has inverse.

39.7 integral domain finite check

- Validator: no zero divisors and commutative ring with one.

39.8 ideals in `Z/nZ`

- Validator: additive subgroup and absorption.

39.9 quotient rings tiny cases

- Validator: ideal first, coset operation well-defined.

39.10 polynomial addition/multiplication

- Over `F_p` with small p.
- Validator: coefficient arithmetic mod p.

39.11 polynomial division algorithm

- Validator: `f=qg+r` and `deg r < deg g`.

39.12 irreducibility small polynomials

- Degree 2/3 over finite fields; root test is enough for degree 2/3.
- Validator: enumerate roots or factors.

39.13 finite field arithmetic via quotient

- Example `F_2[x]/(irreducible quadratic)`.
- Validator: polynomial reduction.

39.14 ring homomorphism finite check

- Addition/multiplication preservation.
- Validator: brute pair enumeration.

39.15 kernel/image of ring homomorphism

- Validator: finite map enumeration.

39.16 ring/field assembly

- 2-4 leaves: units, zero divisors, ideal, quotient/polynomial.

### Stage 39 Foot-Guns

- Fields require every nonzero element invertible.
- A ring can have zero divisors even when addition looks group-like.
- Quotient ring claims require an ideal.
- Polynomial irreducibility tests must state the degree condition.

## Stage 40: Abstract Algebra Proof Assembly

Goal: theorem-style abstract algebra only after finite validators exist.

This is the bridge from executable finite algebra to proof patterns. It should
be conservative. C3 requires bound finite-algebra leaves or formal artifacts.

### Substages

40.1 subgroup criterion proof atom

- Validator: finite subset check first.

40.2 cyclic group structure

- Validator: enumerate generated subgroup/order.

40.3 kernel is normal finite instance

- Validator: homomorphism + normality enumeration.

40.4 image is subgroup finite instance

- Validator: homomorphism + subgroup check.

40.5 first isomorphism theorem finite instance

- Validator: kernel/image/quotient size and operation compatibility.

40.6 orbit-stabilizer finite instance

- Validator: action law, orbit, stabilizer, size equation.

40.7 class equation tiny instance

- Validator: conjugacy class enumeration.

40.8 ring homomorphism kernel ideal

- Validator: ring homomorphism + ideal check.

40.9 quotient ring universal property-lite

- Keep finite and concrete.
- Validator: quotient map consistency.

40.10 direct product decomposition

- Validator: construct isomorphism between finite tables.

40.11 algebra proof repair

- Mutated false claims:
  - non-normal quotient;
  - subset not subgroup;
  - map not homomorphism;
  - composite `Z/nZ` called field.
- Validator: refutation leaves.

40.12 mixed abstract algebra assembly

- 3-4 verified leaves across group/ring/homomorphism.

### Stage 40 Foot-Guns

- Do not freehand theorem proofs over arbitrary groups yet.
- Use finite instances unless Lean/mathlib artifacts are available.
- Named theorem traces need precondition leaves, not just theorem names.
- Isomorphism claims require both bijection and operation preservation.

## Validator Modules To Add

Prefer small reusable pure-Python engines before generator-specific logic.

Suggested modules:

- `src/olympiad_data/certification/oracles/probability_stats.py`
- `src/olympiad_data/certification/oracles/linear_algebra.py`
- `src/olympiad_data/certification/oracles/boolean_logic.py`
- `src/olympiad_data/certification/oracles/discrete_structures.py`
- `src/olympiad_data/certification/oracles/calculus.py`
- `src/olympiad_data/certification/oracles/ml_math.py`
- `src/olympiad_data/certification/oracles/abstract_algebra.py`

Suggested utility modules:

- `src/olympiad_data/mathlib/rational_matrix.py`
- `src/olympiad_data/mathlib/finite_sets.py`
- `src/olympiad_data/mathlib/boolean_expr.py`
- `src/olympiad_data/mathlib/finite_groups.py`
- `src/olympiad_data/mathlib/finite_rings.py`
- `src/olympiad_data/mathlib/polynomials_mod.py`

If `mathlib` conflicts semantically with Lean Mathlib naming, use
`src/olympiad_data/math_tools/` instead. The key is to avoid duplicating exact
matrix/group/ring logic in generators and oracles.

## Generator Modules To Add

Suggested modules:

- `src/olympiad_data/generators/probability_stats.py`
- `src/olympiad_data/generators/linear_algebra.py`
- `src/olympiad_data/generators/boolean_logic.py`
- `src/olympiad_data/generators/discrete_structures.py`
- `src/olympiad_data/generators/calculus_foundations.py`
- `src/olympiad_data/generators/ml_math_bridge.py`
- `src/olympiad_data/generators/abstract_algebra/groups.py`
- `src/olympiad_data/generators/abstract_algebra/rings.py`
- `src/olympiad_data/generators/abstract_algebra/assembly.py`

Register all new generators in `src/olympiad_data/generators/__init__.py`.

Add curriculum config entries in `src/olympiad_data/curriculum/stages.py`:

- Stage 31: Probability and Statistics
- Stage 32: Linear Algebra I
- Stage 33: Linear Algebra II
- Stage 34: Boolean Algebra and Logic
- Stage 35: Sets, Relations, and Discrete Structures
- Stage 36: Calculus and Analysis Foundations
- Stage 37: Information Theory and ML Math Bridge
- Stage 38: Group Theory I
- Stage 39: Rings, Fields, and Modular Algebra
- Stage 40: Abstract Algebra Proof Assembly

## Certification Policy

Initial policy target:

- Stages 31-37: C2 for exact computational leaves; C3 for assembly substages.
- Stages 38-39: C2 for finite algebra exact leaves; C3 for assembly substages.
- Stage 40: C3 minimum. C4 only if backed by Lean/mathlib artifacts.

Do not set policy to C4 by default for these stages until real formal artifacts
exist. C2/C3 with exact finite validators is honest and high value.

## Edge Case Weighting

Each generator should intentionally overweight edge cases. Recommended starting
mixture:

- 20% boundary/degenerate cases.
- 20% near-boundary cases.
- 50% ordinary exact cases.
- 10% adversarial distractor/refutation cases, if the substage supports
  rejection traces.

Concrete edge pools:

Probability/statistics:

- empty event;
- full event;
- singleton sample space;
- zero variance;
- repeated data;
- even/odd list lengths;
- `p=0`, `p=1`, `k=0`, `k=n`.

Linear algebra:

- zero vector;
- identity matrix;
- zero matrix;
- singular matrix;
- repeated rows/columns;
- rank-deficient systems;
- integer eigenvalues at `0`, `1`, `-1`.

Logic/discrete:

- tautology;
- contradiction;
- satisfiable but not tautological;
- empty domain quantifier;
- singleton relation;
- non-transitive relation with one missing edge.

Calculus:

- zero derivative;
- endpoint optimum;
- critical point outside interval;
- removable discontinuity;
- denominator zero rejected.

ML math:

- one-hot distribution;
- uniform distribution;
- zero-count confusion matrix denominator;
- logits with equal values;
- KL undefined branch.

Groups/rings:

- identity element;
- singleton/trivial group;
- `Z/1Z` quarantine or explicit policy;
- prime vs composite modulus;
- zero divisors;
- non-normal subgroup;
- subset closed under operation but missing inverse;
- map bijective but not homomorphic;
- homomorphic but not injective.

## Trace Examples

Probability:

```text
given: S={1,2,3,4,5,6}; A={2,4,6}; B={4,5,6}
goal: compute P(A|B)
signals: finite sample space conditional probability denominator must be nonzero
recognize: strategy=conditional_probability, cue=finite_events
event: A_cap_B={4,6}; count=2
event: B_count=3
P: P(A|B)=count(A_cap_B)/count(B)=2/3
check: denominator=3 nonzero
answer: 2/3
```

Linear algebra:

```text
given: A=[[1,2],[3,4]]; x=[5,6]
goal: compute A*x
signals: matrix-vector dimensions 2x2 times 2x1
recognize: strategy=matrix_vector_product, cue=dimension_match
compute: row1=1*5+2*6=17
compute: row2=3*5+4*6=39
check: output_shape=2
answer: [17,39]
```

Boolean logic:

```text
given: formula=not(p and q)
goal: convert to equivalent De Morgan form
signals: negation distributes over conjunction
recognize: strategy=boolean_equivalence, cue=de_morgan
claim: candidate=(not p) or (not q)
table: p,q in {0,1}^2
check: truth_values_match for all 4 assignments
answer: (not p) or (not q)
```

Group theory:

```text
given: G=Z_6 under addition; a=2
goal: compute order(a)
signals: additive cyclic group repeated addition reaches identity 0
recognize: strategy=element_order, cue=finite_cyclic_group
compute: 1*a=2 mod 6
compute: 2*a=4 mod 6
compute: 3*a=0 mod 6
check: first_return_to_identity=3
answer: 3
```

Ring theory:

```text
given: R=Z_8; a=2; b=4
goal: decide if a is a zero divisor
signals: nonzero a has nonzero multiplier b with product 0
recognize: strategy=zero_divisor, cue=modular_ring
compute: 2*4=8 == 0 mod 8
check: a!=0 and b!=0 in Z_8
answer: yes
```

## Implementation Phasing

This plan is too large for one unbounded blind patch. Use subagents by domain.

### Phase A: Infrastructure

1. Add exact utility modules:
   - finite sets/maps;
   - rational matrices;
   - Boolean expressions;
   - finite group/ring helpers.
2. Add oracle loader registration for new oracle modules.
3. Add curriculum stages/substages 31-40.
4. Add one smoke generator per new stage to prove registration/policy plumbing.

Acceptance:

- `GeneratorRegistry.for_stage("31.1")` through `"40.1"` nonempty after the
  smoke slice.
- New utility tests pass.
- No full-stage claims yet.

### Phase B: Stages 31-34

Implement probability/statistics, linear algebra I/II, and Boolean logic.

Subagents:

- Probability/statistics worker.
- Linear algebra worker.
- Boolean logic worker.
- Main thread audits shared utility/oracle patterns.

Acceptance:

- Every substage 31.1-34.12 registered.
- Positive/negative oracle tests.
- Stage histograms show no missing substages.
- Focused tests pass.

### Phase C: Stages 35-37

Implement discrete structures, calculus foundations, and ML math bridge.

Acceptance:

- Every substage 35.1-37.12/13 registered.
- Calculus validators do not use sample-only identity checks.
- ML math handles zero denominator and zero-probability branches explicitly.

### Phase D: Stages 38-40

Implement finite abstract algebra.

Subagents:

- Finite group worker.
- Ring/field/polynomial worker.
- Algebra proof assembly worker.
- Main thread audits validators and theorem-precondition handling.

Acceptance:

- Every substage 38.1-40.12 registered.
- Group/ring validators have falsifying tests.
- Quotient stages require subgroup normality or ideal precondition.
- Homomorphism/isomorphism stages check operation preservation, not just map
  shape.

### Phase E: Final Quality Gate

Run:

```bash
git status --short --branch
PYTHONPATH=src uv run pytest -q tests/certification tests/generators
PYTHONPATH=src uv run pytest -q
git diff --check
```

Add a histogram script over stages 31-40:

```bash
PYTHONPATH=src uv run python - <<'PY'
import random
import olympiad_data.generators  # noqa
from olympiad_data.certification import build_certification_report
from olympiad_data.generators.registry import GeneratorRegistry

failed = []
total = 0
for major in range(31, 41):
    for sub in range(1, 25):
        stage = f"{major}.{sub}"
        names = GeneratorRegistry.for_stage(stage, instantiate=False)
        if not names:
            continue
        for name in names:
            gen = GeneratorRegistry.get(name)
            problem_types = list(getattr(gen, "problem_types", []) or [None])
            for offset, problem_type in enumerate(problem_types):
                problem = gen.generate(
                    problem_type=problem_type,
                    _rng=random.Random(310000 + major * 100 + sub + offset),
                )
                report = build_certification_report(problem, policy="olympiad_certified")
                total += 1
                if not report.accepted:
                    failed.append((stage, name, problem_type, report.achieved_level, report.required_level))
print("total", total)
print("failed_count", len(failed))
for item in failed:
    print("FAILED", item)
raise SystemExit(1 if failed else 0)
PY
```

## Suggested `/goal` Prompt

```text
/goal Implement Ai-notes/07-03-2026/Post-IMO-Math-Expansion/PLAN.md thoroughly.

Use subagents with disjoint write scopes. Start by building exact shared utility
modules and validators, then implement stages 31-40 in phases. Do not promote
any trace based on prose shape. Every new generator family must have positive
and falsifying tests, and every new C3 assembly must bind its leaves to concrete
verified checks.

Priority:
1. Infrastructure and stage registration.
2. Stages 31-34: probability/statistics, linear algebra, Boolean logic.
3. Stages 35-37: sets/relations/discrete structures, calculus foundations, ML math.
4. Stages 38-40: finite group theory, rings/fields, abstract algebra assembly.
5. Run focused tests, full pytest, histogram over stages 31-40, git diff check.

Keep all traces high-SNR DSL. Spin questions, not proof atoms. Use exact
validators, brute force finite checks, Z3 artifacts, or Lean artifacts where
appropriate. If a substage cannot be validated honestly, quarantine it with a
written reason and do not fake certification.

Commit and push only after verification passes. Report exact command summaries,
remaining quarantined surfaces, and example traces from each new stage.
```

## Expected End State

Completion means:

- Stage 31-40 configs exist with registered generators.
- Exact validators exist for probability, matrix arithmetic, logic, finite
  structures, and finite algebra.
- Stage 38-40 abstract algebra does not rely on unvalidated theorem prose.
- At least one focused test file exists per new domain.
- Falsifying tests prove that bad traces fail.
- Stage 31-40 histogram accepts all intended certified substages.
- The final report includes example traces from statistics, linear algebra,
  Boolean logic, group theory, and ring theory.

Non-completion is acceptable only if explicitly documented. Theater is not.
