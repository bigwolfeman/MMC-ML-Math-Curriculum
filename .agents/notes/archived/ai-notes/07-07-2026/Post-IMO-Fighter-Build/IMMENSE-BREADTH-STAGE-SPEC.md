# Post-IMO Fighter Build: Immense Breadth Stage Spec

Date: 2026-07-07

## Purpose

This spec defines the broad non-IMO mathematical "fighter build" after the
current olympiad curriculum. The goal is not partial exposure. The goal is a
training block that gives the model wide transfer machinery for unknown hard
math: statistics/probability, optimization, linear algebra, abstract algebra,
real analysis, discrete structures, complex methods, Boolean/formal logic, and
bridges between them.

## Live Baseline

The repo already has a first-pass post-IMO block:

- `31`: Probability and statistics.
- `32-33`: Linear algebra I-II.
- `34`: Boolean algebra and finite logic.
- `35`: Sets, relations, finite maps, graph/DFA basics.
- `36`: Calculus and analysis foundations.
- `37`: Information theory and ML math bridge.
- `38-40`: Finite group/ring/field/abstract algebra.
- `41-57`: rounded closure for combinatorics, inequalities, FE, geometry,
  number theory, analysis, stats, linear algebra, algorithms, algebra depth,
  and proof atoms.
- `58-62`: cross-domain validator/handoff hardening.

So the next pass should not duplicate these labels. It should deepen and widen
them into a second broad post-IMO arc.

## Design Rules

- Questions carry diversity; traces stay canonical, compact, and predictable.
- Do not spin trace prose for entropy.
- Every substage should correspond to a real mathematical operation, object
  family, theorem precondition, proof atom, or edge case.
- Prefer exact finite/rational cases with validators.
- Use Z3/Lean only for offline pregeneration/certification, never training-time
  solver calls.
- Edge cases must be explicit: `0`, `1`, empty/full sets, singular matrices,
  zero probability, probability one, non-coprime moduli, zero divisors,
  boundary extrema, non-attained suprema, degenerate geometry.
- Include magnitude borders where arithmetic appears: `9/10`, `99/100`,
  `999/1000`, powers of ten, near-zero decimals, large exact integers.

## Stage Arc Overview

Keep existing `31-62` as the substrate. Add stages `63-84` as the immense
breadth expansion.

Priority order for implementation:

1. Optimization and statistics/probability.
2. Linear algebra and matrix methods.
3. Abstract algebra and algebraic structures.
4. Real analysis and infinite processes.
5. Discrete math, algorithms, automata, and formal logic.
6. Complex methods and transforms.
7. Cross-domain synthesis.

## Stage 63: Probability Models and Conditioning

Purpose: move beyond finite probability arithmetic into model selection,
conditioning, support management, and distribution mechanics.

Substages:

- `63.1` sample spaces from structured objects: words, subsets, paths, dice,
  cards, finite maps.
- `63.2` conditional probability with zero-denominator rejection.
- `63.3` Bayes by odds, likelihood ratios, and normalized tables.
- `63.4` independence, conditional independence, and disjointness separation.
- `63.5` law of total probability over partitions.
- `63.6` expectation by indicators and linearity without independence.
- `63.7` variance, covariance, correlation, and affine transforms.
- `63.8` binomial, geometric, negative-binomial-lite, hypergeometric.
- `63.9` Poisson-lite and rare-event approximation arithmetic.
- `63.10` Markov and Chebyshev inequality atoms.
- `63.11` probability generating functions for finite distributions.
- `63.12` probability model assembly.

Validators: exact finite enumeration, probability mass sum, denominator gates,
support checks, exact fraction comparison.

## Stage 64: Statistics and Inference Mechanics

Purpose: give the model the operational mechanics of data, estimators, tests,
and intervals without pretending it has learned full measure-theoretic
statistics.

Substages:

- `64.1` sample mean, weighted mean, trimmed/pooled summaries.
- `64.2` sample variance versus population variance.
- `64.3` covariance matrix from data tables.
- `64.4` z-scores, t-score-lite arithmetic, standard error.
- `64.5` confidence interval endpoint mechanics and interpretation rejection.
- `64.6` hypothesis decision logic: reject/fail-to-reject, one/two-sided.
- `64.7` p-value threshold comparisons and multiple-test-lite corrections.
- `64.8` linear regression slope/intercept with residual checks.
- `64.9` ANOVA-lite sum-of-squares decomposition.
- `64.10` bootstrap/resampling finite toy examples.
- `64.11` confusion metrics, calibration bins, ROC threshold tables.
- `64.12` statistics assembly.

Validators: exact table recomputation, denominator gates, interval ordering,
residual sums, confusion-matrix identities.

## Stage 65: Convexity and Optimization I

Purpose: make optimization a core build stat, not a side effect of calculus.

Substages:

- `65.1` finite objective tables and argmin/argmax with tie handling.
- `65.2` interval optimization: endpoints, critical points, excluded endpoints.
- `65.3` convex/concave function checks from second derivative or slopes.
- `65.4` Jensen/tangent lower and upper bounds with equality ledgers.
- `65.5` quadratic optimization and completing the square.
- `65.6` constrained linear optimization over small polytopes.
- `65.7` Lagrange multiplier atoms with constraint checks.
- `65.8` KKT-lite sign/complementarity gates for tiny cases.
- `65.9` projected gradient one-step arithmetic.
- `65.10` coordinate descent and block update traces.
- `65.11` duality-lite for finite linear programs.
- `65.12` optimization assembly.

Validators: exact objective comparison, derivative sign checks, equality
attainment, feasible-set membership, KKT residual checks.

## Stage 66: Optimization II and Numerical Methods

Purpose: train algorithmic optimization dynamics and stability.

Substages:

- `66.1` gradient descent step on quadratic objectives.
- `66.2` momentum and EMA update arithmetic.
- `66.3` Newton step and Hessian/inverse gates.
- `66.4` line search finite candidate comparison.
- `66.5` least-squares normal equations versus gradient condition.
- `66.6` regularization: L1/L2 penalties and proximal soft-threshold-lite.
- `66.7` constrained projection onto box/simplex-lite sets.
- `66.8` saddle/min/max classification from Hessian signs.
- `66.9` conditioning and scale sensitivity examples.
- `66.10` optimization path assembly.

Validators: exact rational/decimal update arithmetic, feasible projection,
loss decrease where claimed, denominator/non-singular Hessian gates.

## Stage 67: Linear Algebra III, Subspaces and Maps

Purpose: deepen linear algebra from computation into structure.

Substages:

- `67.1` span, independence, basis, dimension with rank witness.
- `67.2` rank-nullity proof atoms.
- `67.3` column space, row space, nullspace, left nullspace.
- `67.4` linear map kernel/image and injective/surjective gates.
- `67.5` change of basis and coordinate transformations.
- `67.6` invariant subspaces and restriction to a subspace.
- `67.7` affine subspaces and solution-set parameterization.
- `67.8` block matrices and Schur complement-lite gates.
- `67.9` determinant as volume/orientation for 2D/3D.
- `67.10` subspace assembly.

Validators: exact RREF, rank checks, matrix-vector image checks, determinant
and inverse gates.

## Stage 68: Linear Algebra IV, Spectral and Inner Product Methods

Purpose: teach the spectral geometry used across analysis, optimization, ML,
and differential equations.

Substages:

- `68.1` eigenvalue/eigenvector verification.
- `68.2` diagonalization gates, repeated eigenvalues, defective cases.
- `68.3` symmetric matrices and orthogonal eigenvectors.
- `68.4` projections, residuals, orthogonal complements.
- `68.5` Gram-Schmidt with zero-vector rejection.
- `68.6` least squares by projection and normal equations.
- `68.7` quadratic forms and positive/negative/semi-definite classification.
- `68.8` SVD-lite for diagonal/small symmetric cases.
- `68.9` Markov transition matrices and stationary vector checks.
- `68.10` spectral assembly.

Validators: exact eigenspace equations, orthogonality checks, projection
residual dot products, principal minors for small matrices.

## Stage 69: Abstract Algebra III, Groups and Actions

Purpose: go beyond finite table checking into transferable structure.

Substages:

- `69.1` cyclic groups, generators, orders, subgroup lattice in `Z/nZ`.
- `69.2` permutation groups, cycle notation, parity, conjugacy.
- `69.3` cosets, index, Lagrange, quotient preconditions.
- `69.4` normal subgroups and conjugation closure.
- `69.5` group homomorphisms, kernels, images.
- `69.6` first isomorphism theorem finite instances.
- `69.7` group actions, orbits, stabilizers.
- `69.8` Burnside as group action bridge.
- `69.9` Sylow-lite divisibility and congruence constraints.
- `69.10` group theory assembly.

Validators: finite operation tables, permutation composition, orbit/stabilizer
enumeration, subgroup/coset partitions.

## Stage 70: Abstract Algebra IV, Rings, Fields, and Polynomials

Purpose: connect number systems, modular arithmetic, polynomials, and quotient
objects.

Substages:

- `70.1` ring axioms and distributivity finite checks.
- `70.2` units, zero divisors, nilpotents, idempotents.
- `70.3` ideals and quotient rings.
- `70.4` ring homomorphisms, kernels, images.
- `70.5` Euclidean algorithm for polynomials over finite fields.
- `70.6` irreducibility tests for low-degree polynomials.
- `70.7` finite field construction by quotient.
- `70.8` field extension arithmetic and conjugates-lite.
- `70.9` Chinese remainder as ring product decomposition.
- `70.10` ring/field assembly.

Validators: finite ring tables, modular arithmetic, polynomial division,
irreducibility by exact root/factor checks.

## Stage 71: Real Analysis I, Sequences and Limits

Purpose: teach proof discipline around infinity and approximation.

Substages:

- `71.1` sequence monotonicity and boundedness.
- `71.2` explicit `N` witnesses for rational limits.
- `71.3` squeeze theorem finite witness atoms.
- `71.4` subsequences and divergent counterexamples.
- `71.5` Cauchy sequence witness atoms.
- `71.6` limsup/liminf finite-window intuition.
- `71.7` series convergence: geometric, p-series, comparison.
- `71.8` alternating series error bound-lite.
- `71.9` power series radius in simple coefficient patterns.
- `71.10` sequence/series assembly.

Validators: exact inequality witnesses, monotonicity algebra, counterexample
terms, partial-sum bounds.

## Stage 72: Real Analysis II, Functions and Topology-lite

Purpose: make continuity, compactness, extrema, and uniform behavior explicit.

Substages:

- `72.1` epsilon-delta witnesses for linear/quadratic local cases.
- `72.2` continuity, removable discontinuity, jump discontinuity.
- `72.3` supremum/infimum and attained/not-attained boundaries.
- `72.4` closed/open interval membership and compactness-lite.
- `72.5` intermediate value theorem finite sign-change atoms.
- `72.6` extreme value theorem precondition gates.
- `72.7` uniform continuity toy examples.
- `72.8` differentiability implies continuity atoms.
- `72.9` Riemann sum partitions and refinement arithmetic.
- `72.10` analysis assembly.

Validators: exact boundary checks, interval membership, witness deltas, endpoint
and counterexample values.

## Stage 73: Complex Methods I

Purpose: cover complex numbers as a representation language for geometry,
polynomials, signals, and algebra.

Substages:

- `73.1` complex arithmetic, conjugates, modulus, argument.
- `73.2` polar form and De Moivre.
- `73.3` roots of unity and regular polygons.
- `73.4` complex plane rotations, translations, scalings.
- `73.5` circle and line equations in complex form.
- `73.6` polynomial roots and conjugate pairs.
- `73.7` Mobius transform-lite: simple fractional linear maps.
- `73.8` complex geometry assembly.

Validators: exact integer/Gaussian rational arithmetic, modulus squared,
root-of-unity powers, line/circle membership.

## Stage 74: Discrete Math and Algorithms I

Purpose: add algorithmic invariants as math objects.

Substages:

- `74.1` induction over recurrences and closed forms.
- `74.2` graph reachability, BFS frontiers, DFS discovery.
- `74.3` topological ordering and cycle rejection.
- `74.4` shortest-path relaxation invariants.
- `74.5` minimum spanning tree cut/cycle property-lite.
- `74.6` dynamic programming state definitions and boundary rows.
- `74.7` coin change, grid paths, knapsack, LCS tiny tables.
- `74.8` recurrence solving by characteristic roots-lite.
- `74.9` asymptotic comparison and big-O witness constants.
- `74.10` algorithmic invariant assembly.

Validators: brute graph traversal, exact DP tables, recurrence checks, finite
asymptotic witness examples.

## Stage 75: Automata, Languages, and Boolean Structure

Purpose: deepen Boolean algebra into computation, languages, and symbolic
state.

Substages:

- `75.1` DFA simulation and transition table traces.
- `75.2` NFA subset construction for tiny automata.
- `75.3` regular expression to DFA-lite examples.
- `75.4` grammar derivation trees for simple languages.
- `75.5` Boolean circuits: NAND/NOR bases and XOR/parity.
- `75.6` CNF/DNF/SAT with Tseitin-lite variable introduction.
- `75.7` resolution proof atoms for tiny CNF.
- `75.8` automata/logic assembly.

Validators: brute language membership, truth tables, SAT enumeration, transition
table checks.

## Stage 76: Differential Equations and Dynamical Systems Lite

Purpose: cover core models that appear everywhere without requiring heavy
analysis.

Substages:

- `76.1` separable ODE arithmetic.
- `76.2` first-order linear ODE integrating-factor-lite examples.
- `76.3` discrete recurrence dynamics and fixed points.
- `76.4` stability from derivative/eigenvalue signs.
- `76.5` phase-line one-dimensional flows.
- `76.6` matrix recurrence `x_{t+1}=Ax_t`.
- `76.7` logistic growth discrete/continuous toy cases.
- `76.8` dynamical systems assembly.

Validators: derivative checks, recurrence substitution, exact fixed-point and
stability inequalities.

## Stage 77: Numerical and Approximation Methods

Purpose: teach approximation as controlled error, not fuzzy arithmetic.

Substages:

- `77.1` floating/decimal rounding and significant figures.
- `77.2` absolute and relative error propagation.
- `77.3` bisection method interval invariants.
- `77.4` Newton method step with derivative/nonzero gates.
- `77.5` trapezoid and midpoint rule arithmetic.
- `77.6` finite difference derivative estimates.
- `77.7` condition number-lite and sensitivity.
- `77.8` approximation assembly.

Validators: interval containment, exact rational error bounds, rounding-mode
checks, nonzero denominator gates.

## Stage 78: Information Theory and Statistical Learning Theory Lite

Purpose: raise the ML-math bridge beyond formula evaluation.

Substages:

- `78.1` entropy, cross-entropy, KL, JS divergence with support gates.
- `78.2` mutual information from finite joint tables.
- `78.3` maximum likelihood finite examples.
- `78.4` bias-variance arithmetic toy cases.
- `78.5` regularized empirical risk objectives.
- `78.6` logistic regression gradient atoms.
- `78.7` calibration and proper scoring rules-lite.
- `78.8` statistical learning theory lite: VC dimension / shattering of finite point
  sets, and finite-hypothesis-class generalization-gap plug-ins.
- `78.9` information/learning assembly.

Validators: table normalization, zero-probability gates, exact finite objective
comparison, gradient recomputation.

## Stage 79: Mathematical Modeling and Dimensional Reasoning

Purpose: strengthen translation from structured natural problem objects into
equations while keeping traces canonical.

Substages:

- `79.1` units and dimensional consistency.
- `79.2` rate, flow, density, and scale laws.
- `79.3` nondimensionalization and normalized variables.
- `79.4` conservation equations.
- `79.5` equilibrium and balance equations.
- `79.6` sensitivity to parameters.
- `79.7` model selection among linear, exponential, logistic, inverse-square.
- `79.8` modeling assembly.

Validators: unit algebra, exact substitution checks, parameter boundary cases,
dimensionless variable checks.

## Stage 80: Measure/Integration and Probability Bridge Lite

Purpose: bridge real analysis and probability without overreaching into full
graduate measure theory.

Substages:

- `80.1` finite measure spaces and additivity.
- `80.2` simple functions and weighted sums.
- `80.3` expectation as integral over finite support.
- `80.4` CDF and survival function arithmetic.
- `80.5` continuous density normalization for simple intervals.
- `80.6` change of variable for affine transforms.
- `80.7` law of total expectation.
- `80.8` measure/probability assembly.

Validators: exact integrals for polynomials/constants, support intervals,
normalization, finite partition additivity.

## Stage 81: Topology and Geometry of Spaces Lite

Purpose: add vocabulary for spaces, maps, continuity, and invariants.

Substages:

- `81.1` metric spaces finite examples.
- `81.2` open/closed balls in finite and real-line cases.
- `81.3` connectedness toy examples.
- `81.4` compactness finite/interval examples.
- `81.5` continuous map preimage gates.
- `81.6` graph topology/path connectedness analogy.
- `81.7` invariants under homeomorphism-lite finite cases.
- `81.8` topology assembly.

Validators: finite set membership, interval operations, metric inequality,
preimage checks.

## Stage 82: Category and Structure-Preserving Maps Lite

Purpose: make "preserve structure" an explicit transferable skill without
turning the curriculum into category theory theater.

Substages:

- `82.1` objects and morphisms in finite categories.
- `82.2` identity and composition laws.
- `82.3` commutative diagrams as equality constraints.
- `82.4` products/coproducts in finite-set cases.
- `82.5` functor-lite maps preserving composition.
- `82.6` naturality square-lite finite checks.
- `82.7` universal-property recognition in products/quotients.
- `82.8` structure-preserving assembly.

Validators: finite composition tables, diagram path equality, function/map
preservation.

## Stage 83: Cross-Domain Synthesis II

Purpose: force transfer among the broad tools.

Substages:

- `83.1` probability plus linear algebra: covariance/eigen/projection.
- `83.2` optimization plus linear algebra: least squares, quadratic forms.
- `83.3` algebra plus number theory: finite fields, CRT, polynomials.
- `83.4` analysis plus optimization: convexity, extrema, witnesses.
- `83.5` discrete plus algebra: group actions, Burnside, automata.
- `83.6` complex plus geometry: rotations, roots of unity, circle predicates.
- `83.7` statistics plus optimization: MLE, regularized objective.
- `83.8` three-domain synthesis assembly.

Validators: dependency binding between leaf outputs and downstream inputs,
exact finite leaf certification.

## Stage 84: Broad Proof and Verification Capstone

Purpose: teach the model to assemble broad mathematical arguments with typed
state, edge-case audit, and optional offline formal artifacts.

Substages:

- `84.1` typed statement decomposition across domains.
- `84.2` hypothesis ledger and precondition matching.
- `84.3` rewrite/equality chain certification.
- `84.4` induction and recursion proof skeletons.
- `84.5` contradiction and counterexample skeletons.
- `84.6` construction/witness proofs.
- `84.7` proof repair with missing lemma insertion.
- `84.8` Lean/Z3 artifact consumption and provenance check.
- `84.9` mixed proof graph assembly.
- `84.10` broad capstone trace.

Validators: finite proof graph checks, exact leaf oracles, artifact hashes for
offline formal leaves, no training-time solver calls.

## Bundling Strategy

Do not train one substage at a time for this arc unless a stage is failing badly.
These topics have many tiny object families, and overexposing a single substage
will collapse OOD evals.

Suggested bundles:

- `bundle.63_64.stats_core`: stages `63-64`.
- `bundle.65_66.optimization_core`: stages `65-66`.
- `bundle.67_68.linear_depth`: stages `67-68`.
- `bundle.69_70.abstract_algebra_depth`: stages `69-70`.
- `bundle.71_72.analysis_depth`: stages `71-72`.
- `bundle.73_75.symbolic_discrete_complex`: stages `73-75`.
- `bundle.76_80.modeling_numerical_info_measure`: stages `76-80`.
- `bundle.81_82.structural_math`: stages `81-82`.
- `bundle.83_84.synthesis_capstone`: stages `83-84`.

## Implementation Phases

1. Schema/register only: add `StageConfig`/`SubStageConfig`, bundles, and empty
   tests that fail if any generator is missing.
2. Build validators first for stats/probability, optimization, linear algebra,
   finite algebra, automata, and exact finite analysis atoms.
3. Implement generators in lanes with subagents, but keep trace contracts
   centralized.
4. Audit trace canonicality and question/object diversity.
5. Add certification policies only when validators actually certify the claim.
6. Run broad tests and sampled trace review.

## Acceptance Gates

For each lane:

- Registration test covers every substage.
- Every generated payload has an exact validator or a documented reason it is
  C0/C1 only.
- No trace-policy leaks or strategy-name leaks.
- Samples include edge families, not just wording variants.
- At least 80 samples per substage pass trace diversity audit.
- Manual sample review confirms traces stay predictable.

Broad gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/generators tests/certification tests/runs
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 63-84 --samples-per-substage 80 --out /tmp/post_imo_fighter_63_84_audit
git diff --check
```

CUDA smoke is optional for generator-only work and should wait until the GPU is
not running an active training job.

## Notes on Scope

This is large. It should be implemented in lanes. The first lane should be
`63-66` because the maintainer ranks optimization and statistics higher than the earlier
ordering, and those stages also strengthen RL/reward/modeling work directly.

The second lane should be `67-70` because linear algebra and abstract algebra
are the broadest structural transfer tools.

The third lane should be `71-84` in smaller slices.
