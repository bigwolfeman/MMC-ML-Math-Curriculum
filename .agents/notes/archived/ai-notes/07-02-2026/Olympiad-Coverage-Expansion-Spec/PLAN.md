# Olympiad Coverage Expansion Spec

Date: 2026-07-02

Status: planning spec for the next IMO-coverage buildout. This document assumes the current live curriculum has Stage 0-19 wired, with one registered generator for every Stage 12-19 dotted substage. The next task is not label coverage; it is semantic depth, transition bridges, edge-case pressure, and proof assembly.

## Core Read

The current curriculum is strong through the school-algebra substrate and now has a credible AIME-to-early-olympiad skeleton:

- Stage 5-6: broad Algebra 1 / Algebra 2 tools.
- Stage 7: first algebraic strategy bridge.
- Stage 8: number theory strategy bridge.
- Stage 9-11: Euclidean/circle/synthetic geometry ladder.
- Stage 12-16: single-domain olympiad strategy layers.
- Stage 17: mixed first-move recognition.
- Stage 18: formalization/proof-state bridge.
- Stage 19: AIME and proof-style mixed assembly.

The remaining deficit is depth:

- Many late substages are one-family prototypes.
- Stage 17 still needs hard distractor discrimination.
- Stage 18 needs semantic validators, not only proof-state shape.
- Stage 19 needs multi-lemma proof assembly, not one-leaf proof shapes.
- Combinatorics is still the weakest pillar.
- Geometry has topic breadth but not enough construction synthesis.
- Inequalities and functional equations need legality pressure.
- Number theory needs theorem-family breadth and non-coprime/p-adic edge cases.

## Trace Principles

Traces stay canonical and compact. Question text can be heavily spun; trace text should not be word-spun into prose.

Allowed trace growth must expose semantic state:

- givens and goal normalization
- selected move or theorem
- precondition checks
- branch partition and branch exhaustiveness
- algebraic transformation legality
- equality-case attainability
- construction witness
- dependency between lemmas
- final verification or contradiction discharge

Avoid:

- strategy names that are too specific or contest-coaching flavored
- "since ..." narration when a `given:` / `use:` / `fact:` atom is cleaner
- magic theorem applications without preconditions
- traces that end every spun phrase the same way
- reverse-order numeric shortcuts that help AR NTP but do not generalize

Step tokens should use the wrapped numbered-step scheme already planned: `<|0|>` through `<|9|>`, then wrap for longer traces.

## Edge-Case Weighting Policy

Every generator added or deepened should deliberately sample:

- `0`, `1`, `-1`
- empty / singleton / full set cases where meaningful
- equality cases in inequalities
- strict vs non-strict boundaries
- repeated roots and zero discriminant
- zero leading coefficient and denominator exclusions
- non-coprime moduli, incompatible congruences
- `p=2` valuation branches
- invalid inverse branches when `gcd(a,n) != 1`
- degenerate geometry: collinear, equal points, zero radius, tangent vs secant boundary
- graph edge bounds: degree <= n-1 for simple graphs unless multigraph is explicit
- magnitude borders: 9/10, 99/100, 999/1000, 9999/10000, and sign changes around 0

Default target: 15-25% edge/boundary cases in each strategy generator. If the generator has a known historic bug class, weight that class closer to 25-35% until tests prove stable.

## Validator / Oracle Layer

Before broad expansion, add or extend semantic validators in parallel with generators.

### Z3-Backed Checks

Use Z3 offline at generation/validation time, never at training time.

Initial Z3 scopes:

- linear and quadratic algebra leaves
- polynomial identity equivalence over sampled or symbolic integer domains
- branch satisfiability and excluded-case witnesses
- CRT compatibility for bounded integer variables
- finite functional-equation tables
- small graph/counting feasibility encodings
- inequality counterexample search over bounded integer/rational grids

Do not use Z3 as a trace author yet. Use it as a prefilter, verifier, and adversarial mutator.

### Lightweight Non-Z3 Validators

- Functional equations: domain/codomain legality, substitution dependency graph, branch coverage, constant/zero/oddness constraints.
- Number theory: modulus validity, gcd/inverse legality, CRT compatibility, `v_p(0)` rejection unless explicitly handled.
- Inequalities: domain positivity, equality-case attainability, monotonic interval correctness, boundary inclusion.
- Geometry: nondegenerate triangles, cyclic/parallel/tangent predicate consistency, signed ratio convention, auxiliary object definition.
- Combinatorics: brute-force oracle for small `n`, graph feasibility, inclusion-exclusion audit, recurrence initial-value checks.

## Stage Topology

Keep existing Stage 12-19 names, but deepen them. Add Stage 20-24 for the proof-depth layer that does not fit cleanly into AIME-style mixed assembly.

Recommended final shape:

- Stage 12: Algebraic Strategy II, expanded.
- Stage 13: Inequalities and Bounding, expanded.
- Stage 14: Functional Equations, expanded.
- Stage 15: Combinatorics Strategy I, expanded.
- Stage 16: Number Theory Strategy II, expanded.
- Stage 17: Mixed Strategy Recognition, rebuilt around distractors.
- Stage 18: Formalization Bridge, semantic-validator aware.
- Stage 19: AIME / Olympiad Mixed Assembly, numeric and short proof assembly.
- Stage 20: Combinatorics Strategy II, new deep enumerative/graph stage.
- Stage 21: Geometry Synthesis II, new advanced synthetic construction stage.
- Stage 22: Inequality and Functional Equation Proofs, new legality-heavy proof stage.
- Stage 23: Number Theory Theorem Families, new advanced NT proof stage.
- Stage 24: IMO-Style Multi-Lemma Proof Assembly, new cross-domain capstone.

Do not add a numbered Lean/Z3 stage in this phase. Z3 and Lean are verifier
infrastructure, not training objectives. They should produce accept/reject
signals for generation, mutation tests, and trace validators while the training
surface remains the compact DSL.

## Build-Ready Stage Contracts

This section is the implementation contract. The individual generator author is
allowed to split any dotted substage into build-time sub-substages when the
transition is too abrupt, but those sub-substages should stay internal to the
generator module unless they become stable curriculum units after training.

Sub-substages are appropriate when:

- a theorem has multiple preconditions that need separate acquisition;
- an edge case changes the valid first move;
- a single named family hides two different proof shapes;
- trace length jumps by more than 3 meaningful steps between adjacent samples;
- the validator can reject one branch but not another.

Sub-substage names must not leak into traces. Traces should expose mathematical
state, not curriculum labels.

Common generator contract:

- `difficulty` remains `1.0`.
- Question templates may be heavily spun.
- Trace templates stay canonical and sparse.
- Every generated trace has a `given:` or `normalize:` entry, a target/goal
  entry, at least one precondition/legal-transform check when a theorem or
  division is used, and a final `check:`/`result:`/`assemble:` line.
- Every generator owns a small local edge-case sampler instead of relying on
  uniform random integers.
- At least 15% of generated samples hit a boundary/degenerate case. Use 25-35%
  for families with known foot guns.
- Numeric magnitudes should deliberately include `9/10`, `99/100`, `999/1000`,
  `9999/10000`, sign changes around zero, and occasional 4-7 digit arithmetic
  when the trace includes enough intermediate state to make the arithmetic
  learnable.

### Stage 12 Contract: Algebraic Strategy II

Stage role: algebraic transformation choice and degeneracy discipline.

Transition shape:

1. Existing `12.1`-`12.8` teach single tactic recognition.
2. `12.9`-`12.15` add missing theorem families and branch legality.
3. `12.16` assembles two algebra leaves before Stage 19.

Validator obligations:

- symbolic expansion equivalence for coefficient comparison and SOS-like
  algebra leaves;
- denominator/nonzero exclusions before rational substitution;
- leading coefficient split before quadratic/cubic root claims;
- discriminant/repeated-root branch coverage;
- root candidate verification by substitution.

Build-time sub-substage suggestions:

- `12.11a`: linear fallback when leading coefficient is zero.
- `12.11b`: discriminant taxonomy.
- `12.11c`: rational/integer root filtering after taxonomy.
- `12.14a`: parameter value creates invalid denominator.
- `12.14b`: parameter value creates repeated root.
- `12.16a`: factorization then substitution.
- `12.16b`: Vieta then symmetric expression.

### Stage 13 Contract: Inequalities and Bounding

Stage role: legal inequality transformations and equality-case literacy.

Transition shape:

1. Current `13.1`-`13.8` cover first theorem families.
2. `13.9`-`13.14` add stronger theorem families and normalization.
3. `13.15` audits equality/boundary attainability.
4. `13.16` becomes the first-move recognition bridge for Stage 22.

Validator obligations:

- positive/nonnegative domain check before AM-GM, Holder, Engel, Jensen, or
  normalization;
- denominator positivity before Cauchy/Engel;
- interval membership before convexity/tangent-line claims;
- expansion equivalence for SOS claims;
- equality candidate satisfies all original constraints;
- unattained infimum/supremum is not marked as an attained min/max.

Build-time sub-substage suggestions:

- `13.9a`: zero allowed with nonnegative AM-GM.
- `13.9b`: strict positive weighted AM-GM.
- `13.11a`: Jensen on a closed interval.
- `13.11b`: tangent-line bound at a selected contact point.
- `13.15a`: equality attained.
- `13.15b`: boundary approached but excluded.

### Stage 14 Contract: Functional Equations

Stage role: substitution planning, domain legality, and existence/uniqueness.

Transition shape:

1. Current `14.1`-`14.8` cover basic substitution lanes.
2. `14.9`-`14.13` make dependency/domain/codomain legality explicit.
3. `14.14`-`14.15` add proof branches.
4. `14.16` teaches first-substitution recognition with distractors.

Validator obligations:

- every use of `P(a,b)` must respect the declared domain;
- subtraction/division steps are legal only in compatible domains;
- surjective preimage picking requires a prior range/surjectivity fact;
- oddness with input `0` forces `f(0)=0`;
- multiplicative FE branches handle `0` separately when the domain contains
  zero;
- finite maps are closed under the declared domain/codomain.

Build-time sub-substage suggestions:

- `14.9a`: one substitution gives a constant.
- `14.9b`: compare two substitutions to cancel terms.
- `14.10a`: surjective preimage after surjectivity is proven.
- `14.10b`: invalid preimage distractor rejection.
- `14.12a`: involution/fixed point.
- `14.12b`: finite orbit table.
- `14.14a`: candidate generation.
- `14.14b`: candidate verification plus uniqueness.

### Stage 15 Contract: Combinatorics Strategy I

Stage role: repair the weak pillar by covering active enumerative and proof
families before the deeper Stage 20.

Transition shape:

1. Current `15.1`-`15.9` keep representation-choice basics.
2. `15.10`-`15.14` add core enumerative machinery.
3. `15.15`-`15.17` add graph/probability tools.
4. `15.18` forces construction witness discipline.

Validator obligations:

- brute-force oracle for small restricted permutation/stars-and-bars cases;
- derangement recurrence and inclusion-exclusion agree for small `n`;
- graph degree is never greater than `n-1` for simple graphs;
- edge count satisfies handshaking parity;
- recurrence initial values are explicitly present;
- extremal upper bound has a construction witness when equality is claimed.

Build-time sub-substage suggestions:

- `15.10a`: forbidden positions.
- `15.10b`: circular arrangement quotient.
- `15.11a`: derangement IE.
- `15.11b`: derangement recurrence.
- `15.12a`: nonnegative solutions.
- `15.12b`: upper bounds via complement/IE.
- `15.16a`: tree edge/degree facts.
- `15.16b`: simple graph feasibility.

### Stage 16 Contract: Advanced Number Theory Strategy

Stage role: theorem-family breadth with legality gates.

Transition shape:

1. Current `16.1`-`16.8` cover core olympiad NT tactics.
2. `16.9`-`16.12` add congruence and arithmetic-function families.
3. `16.13`-`16.17` add deeper theorem families and p-adic edge cases.
4. `16.18` becomes theorem-choice recognition before Stage 23.

Validator obligations:

- positive modulus on every congruence;
- CRT compatibility for non-coprime moduli;
- inverse use requires gcd `1`;
- linear congruence solution count matches `gcd(a,m)`;
- Euler/Fermat/Wilson preconditions are checked before use;
- valuation never silently evaluates `v_p(0)`;
- `p=2` branches are separate where LTE formulas require them.

Build-time sub-substage suggestions:

- `16.9a`: compatible non-coprime CRT.
- `16.9b`: incompatible CRT contradiction.
- `16.10a`: inverse exists.
- `16.10b`: inverse rejected, divide by gcd.
- `16.11a`: Euler/Fermat.
- `16.11b`: Wilson.
- `16.17a`: odd prime LTE.
- `16.17b`: `p=2` special branch.

### Stage 17 Contract: Mixed Strategy Recognition

Stage role: first-move discrimination under hard distractors.

Transition shape:

1. Keep current `17.1`-`17.7` as domain-pair recognizers.
2. Add `17.8`-`17.14` for the newly deepened domain families.
3. `17.15` asks for a two-move plan, not a full solution.

Trace contract:

- Must include at least one `reject:` line.
- Must cite a cue in the problem statement.
- Must state why the rejected move is illegal or low-SNR.
- Must stop after `next:` or the first checked leaf.

Validator obligations:

- `reject:` line cannot reject the chosen strategy key;
- rejected theorem must name a missing precondition or bad representation;
- if a theorem is selected, required preconditions must appear before `use:`.

Build-time sub-substage suggestions:

- `17.8a`: valid AM-GM vs invalid Jensen.
- `17.8b`: valid SOS vs invalid monotonic endpoint.
- `17.11a`: IE/complement.
- `17.11b`: recurrence/generating function.
- `17.14a`: auxiliary construction over coordinate bash.
- `17.14b`: coordinate bash over synthetic construction.

### Stage 18 Contract: Formalization Bridge

Stage role: proof-state normalization and checked proof leaves.

Transition shape:

1. Current `18.1`-`18.8` teach proof structure.
2. `18.9`-`18.14` add semantic ledgers.
3. `18.15` creates Lean-shaped atoms without Lean syntax.
4. `18.16` validates dependency assembly over 2-3 leaves.

Validator obligations:

- every lemma used in `assemble:` is declared;
- every dependency edge points to an existing lemma/claim;
- branch coverage is exhaustive for finite branch lists;
- theorem precondition ledger includes all required facts;
- checker-owned leaves cannot be marked verified if backend is unavailable.

Build-time sub-substage suggestions:

- `18.9a`: theorem preconditions already known.
- `18.9b`: missing precondition must be proven first.
- `18.10a`: finite branch coverage.
- `18.10b`: sign/domain branch coverage.
- `18.16a`: two leaves with one dependency.
- `18.16b`: three leaves with one fork and one join.

### Stage 19 Contract: AIME / Olympiad Mixed Assembly

Stage role: numeric synthesis and short proof assembly after the domain
substrate is available.

Transition shape:

1. Current `19.1`-`19.5` remain numeric/AIME mixed assembly.
2. Current `19.6`-`19.9` remain proof-style single-domain assembly.
3. `19.10`-`19.16` add multi-lemma and domain-handoff problems.
4. `19.17` introduces distractor repair.
5. `19.18` trains long high-SNR numeric traces.

Validator obligations:

- each lemma has a checked leaf or explicitly marked unchecked proof gap;
- no orphan lemma appears in the dependency graph;
- numeric final answer is recomputed from the trace leaves where feasible;
- domain handoff has a stated interface, such as polynomial root -> congruence
  class or geometry predicate -> algebraic equation.

Build-time sub-substage suggestions:

- `19.10a`: two algebra leaves.
- `19.10b`: three algebra leaves with parameter split.
- `19.14a`: recurrence-to-congruence.
- `19.14b`: polynomial-to-divisibility.
- `19.18a`: 4-digit arithmetic with full intermediate trace.
- `19.18b`: 5-7 digit arithmetic with chunked intermediate trace.

### Stage 20 Contract: Combinatorics Strategy II

Stage role: full IMO combinatorics depth, with construction and audit habits.

Substage details:

- `20.1` Rook Polynomials and Board IE
  - Forbidden-position boards, small rook polynomials, IE coefficient use.
  - Validator: brute-force board placements for small boards.
- `20.2` Burnside Fixed-Point Counting
  - Rotations/reflections on necklaces, grids, or polygons.
  - Validator: enumerate group actions for tiny cases.
- `20.3` Polya-Lite Color Orbits
  - Cycle index only in tiny explicit cases.
  - Trace must show cycles before color-count expression.
- `20.4` Graph Coloring with Constraints
  - Paths, cycles, complete graphs, forbidden adjacency.
  - Edge cases: one color, two colors, odd/even cycles.
- `20.5` Matchings and Hall-Lite Conditions
  - Small bipartite matching existence/nonexistence.
  - Trace must expose deficient subset when rejecting.
- `20.6` Trees, Prüfer-Lite, and Degree Sequences
  - Tree edge counts, degree sequences, small Prüfer encoding.
  - Validator: degree sum equals `2n-2`.
- `20.7` Ramsey / Turan Seeds
  - `R(3,3)`-style arguments and extremal no-triangle edge bounds.
  - Trace requires extremal witness or forced contradiction.
- `20.8` Generating Functions II
  - Product decompositions, recurrence extraction, coefficient audits.
- `20.9` Partitions and q-lite Products
  - Distinct/odd partition bijection in controlled sizes.
- `20.10` Catalan II and Reflection Principle
  - Ballot/reflection proof shapes, not just formula recall.
- `20.11` Probabilistic Method Seeds
  - Expectation/probability existence arguments.
- `20.12` Extremal Combinatorics Proofs
  - Upper bound plus construction/counterexample.
- `20.13` Invariant + Coloring Proofs
  - Coloring invariants, parity, monovariants.
- `20.14` Bijection Construction Proofs
  - Explicit forward/inverse maps.
- `20.15` Combinatorics Multi-Lemma Assembly
  - 2-4 combinatorics leaves with dependency graph.

### Stage 21 Contract: Geometry Synthesis II

Stage role: construction discovery and theorem precondition proofs.

Substage details:

- `21.1` Directed Angles Mod 180
  - Normalize angle statements and avoid orientation mistakes.
- `21.2` Prove Cyclic Before Use
  - Equal angles/opposite angles/power criterion before cyclic theorem.
- `21.3` Prove Tangent / Parallel Before Use
  - Tangent-chord and alternate-angle preconditions.
- `21.4` Auxiliary Point on Line/Circle
  - Construct witness and state incidence predicate.
- `21.5` Auxiliary Parallel/Perpendicular Construction
  - Build helper line and verify relation.
- `21.6` Spiral Similarity
  - Identify centers and pair correspondences.
- `21.7` Miquel Configurations
  - Cyclic quadrilaterals and shared point construction.
- `21.8` Simson Line / Pedal Seeds
  - Controlled cases with explicit foot construction.
- `21.9` Euler / Nine-Point / Orthocenter Relations
  - Line/circle relationships with nondegenerate triangle check.
- `21.10` Incenter / Excenter Relations
  - Angle bisectors, touchpoints, excentral relations.
- `21.11` Inversion Circle-Line Images
  - Center/radius, image type, and excluded center cases.
- `21.12` Homothety Centers and Scale Chains
  - Center, scale, image predicates.
- `21.13` Barycentric / Mass Point Synthesis
  - Ratio conservation and coordinate normalization.
- `21.14` Complex Plane Geometry Seeds
  - Unit circle and conjugation identities in curated cases.
- `21.15` Geometry Multi-Lemma Assembly
  - Establish predicate, apply theorem, assemble target.

Validator obligations:

- nondegenerate triangle/circle checks;
- incidence predicates exist before theorem use;
- cyclic/parallel/tangent predicates are proven or given;
- directed-angle convention appears before angle chase;
- constructed object has a witness definition.

### Stage 22 Contract: Inequality and Functional Equation Proofs

Stage role: proof-level legality for the two most brittle algebraic domains.

Substage details:

- `22.1` Homogenize then Inequality
- `22.2` Normalize then uvw/Symmetric Reduction
- `22.3` Jensen/Tangent Proof with Domain Ledger
- `22.4` SOS Proof Assembly
- `22.5` Equality Case Prove or Reject
- `22.6` FE Existence + Uniqueness Proof
- `22.7` FE Domain-Specific Proof on N/Z/Q/R
- `22.8` FE Composition / Orbit Proof
- `22.9` FE Parameter Classification
- `22.10` Inequality + FE Mixed Functional Bound
- `22.11` Invalid Theorem Distractor Rejection
- `22.12` Multi-Branch Proof Assembly

Validator obligations:

- inequality domain ledger;
- equality candidate satisfiability;
- FE substitution dependency graph;
- branch exhaustiveness and candidate verification;
- invalid theorem distractor has a concrete missing precondition.

### Stage 23 Contract: Number Theory Theorem Families

Stage role: advanced NT theorem choice and proof assembly.

Substage details:

- `23.1` Euler/Fermat/Wilson Proof Selection
- `23.2` Non-Coprime Linear Congruences
- `23.3` CRT Systems with Compatibility Graph
- `23.4` Multiplicative Functions in Proofs
- `23.5` Quadratic Residue Contradictions
- `23.6` LTE and p-adic Proofs
- `23.7` Infinite Descent II
- `23.8` Vieta Jumping II
- `23.9` Pell and Recurrence Solutions
- `23.10` Sum of Two Squares Obstructions
- `23.11` Exponential Diophantine Assembly
- `23.12` NT Multi-Lemma Proof Assembly

Validator obligations:

- theorem precondition ledger;
- compatible congruence graph;
- p-adic legality;
- residue table verification for small moduli;
- descent/jump produces a smaller positive object;
- construction witness for existence claims.

### Stage 24 Contract: IMO-Style Multi-Lemma Proof Assembly

Stage role: capstone traces with real proof planning, dependency management,
and validator-aware leaves.

Substage details:

- `24.1` Algebra Proof Assembly
- `24.2` Inequality Proof Assembly
- `24.3` Functional Equation Proof Assembly
- `24.4` Number Theory Proof Assembly
- `24.5` Geometry Proof Assembly
- `24.6` Combinatorics Proof Assembly
- `24.7` Two-Domain Proof Assembly
- `24.8` Three-Domain Proof Assembly
- `24.9` Case Split Heavy Proof
- `24.10` Contradiction Heavy Proof
- `24.11` Construction Heavy Proof
- `24.12` Theorem-Distractor Rejection Proof
- `24.13` Proof Repair / Missing Lemma Detection
- `24.14` Formalization-Ready Proof State
- `24.15` IMO-Lite Full Trace

Validator obligations:

- normalized statement and typed variables;
- lemma list and dependency graph;
- leaf statuses from structural/semantic validators;
- no unchecked leaf labeled verified;
- branch/case coverage;
- final assembly cites only known lemma IDs.

Stage 24 is implementation-gated. It should not be marked complete until Stage
18 validators can reject bad leaves and Stage 19 can assemble 2-3 lemma traces
without orphan dependencies.

## Stage 12 Expansion: Algebraic Strategy II

Purpose: deepen contest algebra beyond one-step tactics. Existing Stage 12 should remain algebra-focused but split into smoother sub-substages where needed.

Existing substages to keep:

- `12.1` Hidden Factorization
- `12.2` Substitution Choice
- `12.3` Vieta Transforms
- `12.4` Symmetric Expressions
- `12.5` Parameter Cases
- `12.6` Rationalization and Conjugates
- `12.7` Polynomial Root Constraints
- `12.8` Identity Construction

Add:

- `12.9` Coefficient Comparison
  - Build identities by expanding both sides and equating coefficients.
  - Edge cases: zero coefficient, missing term, leading coefficient degeneracy.
  - Trace atoms: `expand:`, `coeff: x^k`, `equate:`, `solve:`, `check:`.

- `12.10` Polynomial Division / Remainder Theorem Chains
  - Remainder theorem, factor theorem, multiple remainder conditions.
  - Edge cases: repeated roots, zero remainder, divisor degree 1 vs 2.
  - Validator: symbolic substitution and remainder equality.

- `12.11` Root Taxonomy and Degeneracy
  - Classify no/one/two roots, repeated roots, all-real, integer roots, rational roots.
  - Edge cases: `a=0`, discriminant `0`, denominator exclusions.
  - Trace must branch before solving if leading coefficient can vanish.

- `12.12` Complex Root Structure
  - Conjugate pairs, roots of unity, modulus of roots, geometric sums.
  - Edge cases: real root among complex pair, zero root, repeated complex root.
  - Keep trace symbolic; avoid long natural-language explanations.

- `12.13` Recurrence Algebra
  - Linear recurrences, telescoping products/sums, characteristic roots in controlled cases.
  - Edge cases: repeated characteristic root, zero initial value, index shift.

- `12.14` Parameter Loci
  - Determine parameter values satisfying root/expression constraints.
  - Requires branch exhaustiveness and invalid-branch rejection.

- `12.15` Algebraic Invariants
  - Expression preserved under transformation or operation.
  - Bridge to combinatorics/NT invariants without changing domain.

- `12.16` Multi-Lemma Algebra Chain
  - Combine two algebraic leaves, such as substitution + Vieta or factorization + parameter split.
  - This is the Stage 19 precursor.

## Stage 13 Expansion: Inequalities and Bounding

Purpose: make inequality moves legal and equality-aware. Current Stage 13 has good first coverage; it needs more families and more domain/equality checks.

Existing substages to keep:

- `13.1` AM-GM Direct
- `13.2` Cauchy Engel Form
- `13.3` Rearrangement and Ordering
- `13.4` Bounding by Monotonicity
- `13.5` Equality Case Tracking
- `13.6` Symmetric Reductions
- `13.7` Interval Splitting
- `13.8` Prove Min / Prove Max

Add:

- `13.9` Weighted AM-GM
  - Weighted terms, exponent weights, normalization.
  - Edge cases: zero variables, equality ratio, nonpositive invalid domain.

- `13.10` Holder / Generalized Cauchy
  - Controlled 3-term Holder and Cauchy variants.
  - Trace must show denominator positivity and equality condition.

- `13.11` Jensen / Tangent Line Bounds
  - Convex/concave function recognition on explicit interval.
  - Validator: interval membership and tangent contact point.

- `13.12` Schur and uvw-lite
  - Symmetric 3-variable inequalities where reduction to two equal variables is legitimate.
  - Trace must include normalization and equality candidates.

- `13.13` SOS Decomposition
  - Rewrite target as sum of squares/nonnegative terms.
  - Validator: expansion equivalence and nonnegativity domains.

- `13.14` Homogenization
  - Add scale normalization such as `x+y+z=1` or `xyz=1`.
  - Edge cases: zero scale, negative variables, invalid division.

- `13.15` Boundary and Equality Audit
  - Explicitly test whether bound is attained, approached, or excluded.
  - Needed before Stage 19 proof assembly.

- `13.16` Inequality Family Recognition
  - Distinguish AM-GM vs Cauchy vs Jensen vs SOS vs monotonic endpoint.
  - Include distractors where the obvious theorem has an invalid precondition.

## Stage 14 Expansion: Functional Equations

Purpose: move from substitution templates to substitution planning and proof legality.

Existing substages to keep:

- `14.1` Plug Identity Values
- `14.2` Compare Two Substitutions
- `14.3` Injective and Surjective Recognition
- `14.4` Parity, Additivity, Multiplicativity
- `14.5` Constrained Cauchy Domains
- `14.6` Finite-Domain Function Tables
- `14.7` Branch Constraints
- `14.8` Prove Uniqueness

Add:

- `14.9` Substitution Dependency Graph
  - Select `P(x,y)`, derive node facts, track dependencies.
  - Trace atoms: `P(a,b):`, `depends:`, `derive:`.

- `14.10` Surjective Preimage Picking
  - Use range facts to choose `t` with `f(t)=c`.
  - Validator: surjectivity stated before preimage use.

- `14.11` Constant / Zero / Identity Degeneracy
  - Test constant solutions, zero solution, identity solution before assuming affine/nonconstant.
  - Edge case: oddness forces `f(0)=0`.

- `14.12` Composition and Iteration
  - `f(f(x))`, involution, idempotent, fixed points, finite orbits.
  - Validator: orbit table for finite cases.

- `14.13` Domain-Specific FE
  - Separate `N`, `Z`, `Q`, `R`, `R+`, finite domains.
  - Trace must not use subtraction/division unless domain permits it.

- `14.14` Existence plus Uniqueness
  - Candidate function found, then verified and uniqueness proved.
  - Requires final substitution check.

- `14.15` Multi-Branch FE Parameters
  - Parameterized equations with different function families by parameter case.

- `14.16` FE Recognition with Distractors
  - Distinguish plug-zero, compare substitutions, surjectivity, induction-on-N, and finite-table approaches.

## Stage 15 Expansion: Combinatorics Strategy I

Purpose: repair the weakest pillar by turning current strategy labels into a stepped combinatorics core.

Existing substages to keep:

- `15.1` Complement Counting
- `15.2` Double Counting
- `15.3` Bijections
- `15.4` Recurrence State Selection
- `15.5` Invariants
- `15.6` Extremal Principle
- `15.7` Pigeonhole
- `15.8` Graph Interpretation
- `15.9` Inclusion-Exclusion Overcount Audit

Add:

- `15.10` Restricted Permutations
  - Fixed positions, forbidden positions, circular arrangements.
  - Edge cases: zero forbidden, all forbidden, duplicate objects.

- `15.11` Derangements
  - Inclusion-exclusion derivation and recurrence forms.
  - Edge cases: `n=0`, `n=1`, `n=2`.

- `15.12` Stars and Bars with Bounds
  - Nonnegative and positive solutions, upper bounds via complement/IE.
  - Validator: brute force for small totals.

- `15.13` Catalan and Lattice Paths
  - Ballot paths, Dyck paths, reflection principle seeds.
  - Edge cases: boundary touching vs crossing.

- `15.14` Generating Function Basics
  - Coefficient extraction from small products.
  - Trace must show generating object before coefficient.

- `15.15` Graph Coloring Basics
  - Color paths/cycles/complete graphs and simple constraints.
  - Edge cases: one color, two colors, odd/even cycle.

- `15.16` Trees and Graph Counts
  - Degree sums, trees have `n-1` edges, handshaking, connectedness.
  - Validator must reject simple graph degree > `n-1`.

- `15.17` Expectation / Indicator Variables
  - Linearity of expectation in simple settings.
  - Avoid probability prose in trace; use `indicator:` and `E:`.

- `15.18` Extremal Construction Witness
  - Prove upper bound and exhibit construction meeting it.
  - Required for olympiad combinatorics.

## Stage 16 Expansion: Advanced Number Theory Strategy

Purpose: add theorem-family breadth and illegal-branch pressure.

Existing substages to keep:

- `16.1` Modular Obstruction
- `16.2` Valuation Lifting
- `16.3` Order Modulo n
- `16.4` Infinite Descent
- `16.5` Vieta Jumping
- `16.6` GCD Normalization
- `16.7` CRT Construction
- `16.8` Bounding Integer Solutions

Add:

- `16.9` Non-Coprime CRT
  - Compatible and incompatible branches.
  - Validator: `a_i ≡ a_j mod gcd(m_i,m_j)`.

- `16.10` Modular Inverses with gcd Branches
  - Inverse exists iff gcd is 1; solve linear congruence otherwise.

- `16.11` Euler / Fermat / Wilson
  - Theorem selection with precondition checks.
  - Edge cases: composite modulus, non-coprime base.

- `16.12` Multiplicative Functions
  - `phi`, `tau`, `sigma`, prime factorization, divisor counts.
  - Edge cases: prime power, square, one.

- `16.13` Quadratic Residues
  - Small residue tables, Legendre-like controlled problems, contradiction by residues.

- `16.14` Pell-Type Equations
  - Small Pell families and recurrence generation of solutions.
  - Keep numeric sizes bounded.

- `16.15` Sum of Two Squares
  - Controlled prime factor obstruction and construction.

- `16.16` Exponential Diophantine
  - Parity, mod cycles, valuation split, bounding.

- `16.17` p-adic Edge Cases
  - `p=2`, zero inputs, invalid valuation, LTE preconditions.

- `16.18` NT Recognition with Distractors
  - Residue obstruction vs Euler cycle vs valuation vs descent vs CRT.

## Stage 17 Rebuild: Mixed Strategy Recognition

Purpose: train first-move discrimination under distractors. This stage should not solve full problems deeply; it should choose the right opening and reject tempting wrong openings.

Keep current lanes but add harder variants:

- `17.1` Algebra vs Inequality
- `17.2` Geometry vs Algebraization
- `17.3` Counting vs Recurrence
- `17.4` Number Theory vs Bounding
- `17.5` Invariant Recognition
- `17.6` Substitution Recognition
- `17.7` Theorem Recognition Mixed Review

Add:

- `17.8` Inequality Family Choice
  - AM-GM/Cauchy/Jensen/SOS/endpoint with invalid-precondition distractors.

- `17.9` FE First Substitution Choice
  - `P(0,y)` vs `P(x,0)` vs compare `P(x,y),P(y,x)` vs surjective preimage.

- `17.10` Geometry Theorem Preconditions
  - Cyclic vs parallel vs tangent vs similarity; theorem cannot be used until predicate is known.

- `17.11` Counting Representation Choice
  - Complement vs IE vs recurrence vs generating function vs graph model.

- `17.12` NT Theorem Choice
  - CRT vs inverse vs Euler vs residue obstruction vs valuation.

- `17.13` Algebra Degeneracy First
  - Notice zero leading coefficient, denominator exclusion, repeated root before standard solve.

- `17.14` Auxiliary Construction Choice
  - Add line/point/circle vs coordinate setup vs inversion/homothety.

- `17.15` Two-Move Strategy Plan
  - Choose first and second move only, not full proof.
  - Trace: `goal:`, `cue:`, `reject:`, `use:`, `next:`.

## Stage 18 Expansion: Formalization Bridge

Purpose: make proof-state atoms and validator checks native before full IMO assembly.

Keep:

- `18.1` Claim Extraction
- `18.2` Lemma Dependency Graph
- `18.3` Givens / Goal Normalization
- `18.4` Algebra Leaf Verification
- `18.5` Geometry Leaf Verification
- `18.6` Contradiction Skeletons
- `18.7` Case-Proof Skeletons
- `18.8` Final Proof Assembly

Add:

- `18.9` Theorem Precondition Ledger
  - Every `use:` theorem must list required facts and current known facts.

- `18.10` Branch Exhaustiveness Audit
  - Cases cover domain, disjointness stated when needed.

- `18.11` Counterexample Search Leaf
  - Z3/brute-force finds or refutes small counterexample.

- `18.12` Construction Witness Leaf
  - Geometry/combinatorics object is explicitly constructed and checked.

- `18.13` Equality Attainment Leaf
  - Inequality equality condition is realized or marked unattained.

- `18.14` Domain and Type Normalization
  - Variables typed as integer, natural, positive real, point, line, circle, graph vertex.

- `18.15` Lean-Shaped Statement Normalization
  - No Lean dependency yet; produce stable atoms that can later map to Lean.

- `18.16` Verified Dependency Assembly
  - Combine 2-3 checked leaves with dependency order validation.

## Stage 19 Expansion: AIME / Olympiad Mixed Assembly

Purpose: bridge from strategy atoms to full numeric-answer and short proof traces.

Keep:

- `19.1` AIME Algebra
- `19.2` AIME Number Theory
- `19.3` AIME Geometry
- `19.4` AIME Combinatorics
- `19.5` Mixed Two-Domain Problems
- `19.6` Proof-Style Olympiad Algebra
- `19.7` Proof-Style Olympiad Number Theory
- `19.8` Proof-Style Olympiad Combinatorics
- `19.9` Proof-Style Olympiad Geometry

Add:

- `19.10` Multi-Lemma Algebra Assembly
  - 2-3 algebra lemmas, root/parameter/equality checks.

- `19.11` Multi-Lemma Number Theory Assembly
  - Combine modular obstruction, gcd, CRT, valuation, or descent.

- `19.12` Multi-Lemma Geometry Assembly
  - Establish predicate, apply theorem, compute or prove target.

- `19.13` Multi-Lemma Combinatorics Assembly
  - Representation, count/prove, audit overcount or construct extremal witness.

- `19.14` Algebra + Number Theory Handoff
  - Polynomial/sequence expression reduced to congruence/divisibility.

- `19.15` Geometry + Algebra Handoff
  - Synthetic setup then coordinate/metric algebra or vice versa.

- `19.16` Counting + Number Theory Handoff
  - Count modulo, recurrence modulo, divisibility of enumerative formula.

- `19.17` Short Proof with Distractor
  - Include one plausible rejected move before correct proof plan.

- `19.18` AIME Hard Numeric Synthesis
  - 3-5 step numeric problems with high-SNR long arithmetic traces where needed.

## New Stage 20: Combinatorics Strategy II

Purpose: dedicate a full stage to the weakest IMO pillar.

Substages:

- `20.1` Rook Polynomials and Board IE
- `20.2` Burnside Fixed-Point Counting
- `20.3` Polya-Lite Color Orbits
- `20.4` Graph Coloring with Constraints
- `20.5` Matchings and Hall-Lite Conditions
- `20.6` Trees, Prüfer-Lite, and Degree Sequences
- `20.7` Ramsey / Turan Seeds
- `20.8` Generating Functions II
- `20.9` Partitions and q-lite Products
- `20.10` Catalan II and Reflection Principle
- `20.11` Probabilistic Method Seeds
- `20.12` Extremal Combinatorics Proofs
- `20.13` Invariant + Coloring Proofs
- `20.14` Bijection Construction Proofs
- `20.15` Combinatorics Multi-Lemma Assembly

Trace requirements:

- explicit object set
- representation choice
- case partition or recurrence state
- overcount audit
- small-n brute-force check where feasible
- construction witness for extremal claims

## New Stage 21: Geometry Synthesis II

Purpose: move from theorem execution to theorem discovery and construction synthesis.

Substages:

- `21.1` Directed Angles Mod 180
- `21.2` Prove Cyclic Before Use
- `21.3` Prove Tangent / Parallel Before Use
- `21.4` Auxiliary Point on Line/Circle
- `21.5` Auxiliary Parallel/Perpendicular Construction
- `21.6` Spiral Similarity
- `21.7` Miquel Configurations
- `21.8` Simson Line / Pedal Seeds
- `21.9` Euler / Nine-Point / Orthocenter Relations
- `21.10` Incenter / Excenter Relations
- `21.11` Inversion Circle-Line Images
- `21.12` Homothety Centers and Scale Chains
- `21.13` Barycentric / Mass Point Synthesis
- `21.14` Complex Plane Geometry Seeds
- `21.15` Geometry Multi-Lemma Assembly

Trace requirements:

- `given:` incidence/predicate atoms
- `construct:` object with witness
- `precondition:` before theorem use
- directed-angle convention stated
- nondegeneracy check
- final metric/proof target verified

## New Stage 22: Inequality and Functional Equation Proofs

Purpose: combine the two legality-heavy algebraic domains into proof-level tasks.

Substages:

- `22.1` Homogenize then Inequality
- `22.2` Normalize then uvw/Symmetric Reduction
- `22.3` Jensen/Tangent Proof with Domain Ledger
- `22.4` SOS Proof Assembly
- `22.5` Equality Case Prove or Reject
- `22.6` FE Existence + Uniqueness Proof
- `22.7` FE Domain-Specific Proof on N/Z/Q/R
- `22.8` FE Composition / Orbit Proof
- `22.9` FE Parameter Classification
- `22.10` Inequality + FE Mixed Functional Bound
- `22.11` Invalid Theorem Distractor Rejection
- `22.12` Multi-Branch Proof Assembly

Trace requirements:

- every division/normalization states nonzero/positive condition
- theorem precondition ledger
- equality attainability
- branch exhaustiveness
- candidate verification

## New Stage 23: Number Theory Theorem Families

Purpose: give number theory the same depth as algebra and geometry.

Substages:

- `23.1` Euler/Fermat/Wilson Proof Selection
- `23.2` Non-Coprime Linear Congruences
- `23.3` CRT Systems with Compatibility Graph
- `23.4` Multiplicative Functions in Proofs
- `23.5` Quadratic Residue Contradictions
- `23.6` LTE and p-adic Proofs
- `23.7` Infinite Descent II
- `23.8` Vieta Jumping II
- `23.9` Pell and Recurrence Solutions
- `23.10` Sum of Two Squares Obstructions
- `23.11` Exponential Diophantine Assembly
- `23.12` NT Multi-Lemma Proof Assembly

Trace requirements:

- modulus choice reason
- gcd/inverse legality
- p-adic preconditions
- finite residue table when small
- contradiction discharge
- construction witness when existence is claimed

## New Stage 24: IMO-Style Multi-Lemma Proof Assembly

Purpose: capstone proof construction with 2-4 lemmas, distractors, and validator-aware leaves.

Substages:

- `24.1` Algebra Proof Assembly
- `24.2` Inequality Proof Assembly
- `24.3` Functional Equation Proof Assembly
- `24.4` Number Theory Proof Assembly
- `24.5` Geometry Proof Assembly
- `24.6` Combinatorics Proof Assembly
- `24.7` Two-Domain Proof Assembly
- `24.8` Three-Domain Proof Assembly
- `24.9` Case Split Heavy Proof
- `24.10` Contradiction Heavy Proof
- `24.11` Construction Heavy Proof
- `24.12` Theorem-Distractor Rejection Proof
- `24.13` Proof Repair / Missing Lemma Detection
- `24.14` Formalization-Ready Proof State
- `24.15` IMO-Lite Full Trace

Trace requirements:

- normalized statement
- lemma list
- dependency graph
- checked proof leaves
- explicit rejected distractor if present
- final assembly line that cites lemma IDs

This stage should not be implemented until Stage 18 validator infrastructure rejects bad leaves and orphan dependencies.

## Build Order

Recommended implementation order:

1. Add validator hooks first:
   - FE legality
   - CRT/modular legality
   - inequality domain/equality
   - geometry predicate/nondegeneracy
   - combinatorics brute force / graph feasibility

2. Deepen current stages where gaps are clearest:
   - Stage 15 combinatorics additions
   - Stage 17 distractor recognition
   - Stage 18 validator-aware proof leaves
   - Stage 19 multi-lemma assembly

3. Add new Stage 20 for combinatorics.

4. Add new Stage 21 for advanced geometry synthesis.

5. Add Stage 22 and Stage 23 for inequality/FE and NT proof depth.

6. Add Stage 24 only after Stage 18 and 19 are visibly training well.

## Implementation Acceptance Gates

For each new or changed substage:

- registered generator name exists
- stage config exists
- exact registry test for stage ID
- 500-1000 seed sweep with no generation exceptions
- format validator passes every sampled trace
- semantic validator passes supported leaves
- mutation tests reject at least one wrong trace per validator-supported family
- edge-case sample assertions for zero/one/boundary values
- no unresolved slots or placeholder prose
- example traces reviewed manually before training

For stage-level completion:

- all substages have at least one generator
- each stage has a small trace gallery committed or printed by a script
- stage smoke run can generate mixed samples across all substages
- `pytest tests/traces tests/generators` passes
- full suite passes before push

## Notes for Future Lean Integration

Lean should not be in the hot training loop and should not block generation at first.

Near-term use:

- design traces to be Lean-shaped
- normalize givens/goals/types
- map proof leaves to future theorem names
- use Lean later as an offline checker for selected proof leaves or generated formal statements

Z3 is the immediate practical checker for bounded algebra/NT/finite combinatorics/FE leaves. Lean is the longer-term proof correctness target.
