# IMO Coverage Gap Closure Plan

Date: 07-01-2026
Status: Planning synthesis from six read-only subagent audits plus live registry inspection.

## Current Read

The curriculum now has a coherent Stage 0-19 shape. The live registry shows every dotted substage from Stage 7 through Stage 19 has a registered generator. The problem is no longer empty stage slots. The problem is that many later stages are strategy-label complete but not yet proof-search complete.

The repeated pattern across domains:

- Early/substrate stages are broad enough to train manipulation.
- Strategy stages expose good first-move labels.
- Validators are mostly structural, not semantic.
- Stage 17 recognition and Stage 19 assembly are too shallow for full IMO transfer.
- The highest-value next work is bridging and validation, not simply adding more named topics.

## Priority Order

1. Fix likely semantic correctness issues found during audit.
2. Add domain-specific semantic validators/oracles for the worst foot guns.
3. Inject transition substages where later traces currently assume preconditions magically.
4. Expand topic families only after the trace validator can reject bad traces.
5. Deepen Stage 17 and Stage 19 into multi-lemma selection and assembly.

## Cross-Domain Validator Needs

The current strategy validator catches DSL shape, unresolved slots, required prefixes, supported strategy keys, and basic ordering. It does not validate most mathematical truth.

Add richer validation fields before large expansion:

- `domain:` / `codomain:` / `constraints:`
- `legal_transform:`
- `precondition_check:`
- `branch_exhaustive:`
- `dependency:`
- `verified_by:`
- `construction_witness:`
- `equality_attainable:`
- `excluded_cases:`

These fields should remain compact and canonical. They should not become natural-language prose.

## Algebra Deficits

Existing coverage is broad through Algebra 2 and has Stage 7/12 tactic layers. The deficit is multi-lemma olympiad algebra.

Top gaps:

- Multi-lemma polynomial methods.
- Coefficient comparison.
- Parameter loci and classification problems.
- Complex-number algebra/root geometry.
- Trig algebra identities in contest form.
- Recurrence/induction algebra.
- Degenerate branches: zero leading coefficient, repeated roots, all-real/no-solution, removable holes.

Proposed injections:

- Stage 5.12 or 5.11.4: equation invariant trace bridge.
- Stage 6.23: degeneracy and root taxonomy.
- Stage 7.8: hidden structure with distractors.
- Stage 12.9-12.12: coefficient comparison, polynomial theorem chains, inequality equality-case leaves, FE substitution plans.
- Stage 19.10+: multi-lemma algebra proof assembly.

## Inequality Deficits

Stage 13 has useful entry points but is mostly one/two-variable and structurally checked.

Top gaps:

- Holder, Jensen/convexity, Karamata, Muirhead, Schur, Chebyshev, power mean.
- Homogenization and normalization.
- UVW/PQR-lite.
- SOS decomposition.
- Tangent-line bounds.
- Positive/nonnegative domain legality.
- Equality-case attainability.

Proposed injections:

- Stage 7.8 sign-aware transformations if not covered by algebra bridge.
- Stage 12 bridge: homogenize, normalize, reciprocal substitution, symmetric reduction.
- Stage 13 expansion: weighted AM-GM, 3-variable Engel, Jensen tangent, Schur/Muirhead, SOS, UVW, boundary/equality audit.
- Stage 17 inequality-family recognition: AM-GM vs Cauchy vs Jensen vs SOS vs UVW.
- Stage 19 inequality proof assembly: normalize, select lemma, verify equality/boundary.

## Functional Equation Deficits

Stage 14 has the right labels but lacks deep FE proof machinery.

Top gaps:

- `P(x,y)` substitution dependency graphs.
- Surjective preimage picking.
- Domain/codomain restrictions across N/Z/Q/R/R+.
- Constant/zero/affine degeneracy.
- Composition and iteration: `f(f(x))`, involution, idempotent, orbits, fixed points.
- Existence/uniqueness proof branches.

Likely correctness risk:

- Odd-function branch can sample `value=0` with arbitrary `f(0)=given`; oddness forces `f(0)=0`.

Proposed injections:

- Stage 7 FE bridge: choose substitution pair before telescoping.
- Stage 14 lane expansion: surjective preimage, constant/zero degeneracy, finite-map non-permutation, multi-branch parameters.
- Stage 17 FE recognition lane.
- Stage 19 AIME/proof FE assembly lane.

## Number Theory Deficits

Stage 8 and Stage 16 are good strategy skeletons. Missing depth is theorem families and non-coprime branches.

Top gaps:

- Non-coprime CRT compatible/incompatible branches.
- Active prime theory, beyond legacy stage `-2` modules.
- Euler/Fermat/Wilson, phi, divisor functions.
- Quadratic residues beyond small obstruction.
- Pell, sum of two squares, exponential Diophantine, stronger descent.
- p-adic edge cases, especially `p=2` and invalid `v_p(0)`.

Proposed injections:

- Stage 8 bridges: primality traps, modular inverse with gcd branches, divisor-count basics, non-coprime CRT.
- Stage 16 expansion: Euler/Fermat/Wilson, quadratic residues, non-coprime CRT, multiplicative functions, Pell/sum-of-two-squares, p-adic lifting.
- Stage 17 recognition: CRT coprime vs non-coprime, residue obstruction vs Euler cycle, valuation vs brute factorization.
- Stage 19 assembly: Euler-cycle remainder, divisor-function count, quadratic-residue proof, non-coprime CRT proof.

## Geometry Deficits

Stage 9-11 now has strong topic breadth. Deficit is synthesis depth and theorem precondition checking.

Top gaps:

- Auxiliary construction discovery.
- Proving cyclicity/parallelism/tangency before use.
- Directed angles mod 180.
- Signed ratios in Menelaus/Ceva.
- Spiral similarity, Miquel, Simson, nine-point/Euler/incenter-excenter.
- Inversion with real circle/line images.
- Pole-polar/projective configurations.
- Barycentric/complex methods.

Proposed injections:

- Stage 11.15: auxiliary construction discovery.
- Stage 17 geometry recognizers: cyclic-or-parallel, angle-chase-or-power, similarity-or-mass-points, auxiliary-or-compute, inversion-or-homothety.
- Stage 18 geometry leaves: prove cyclic, prove parallel, prove tangent, nondegenerate triangle, directed-angle preconditions, auxiliary point defined.
- Stage 19 geometry assemblies: cyclic plus tangent trap, similarity plus angle bisector, power plus radical axis, inversion/homothety handoff.

## Combinatorics Deficits

This is likely the weakest IMO pillar by depth.

Top gaps:

- Restricted permutations, circular arrangements, derangements in active stages.
- Rook polynomials / board inclusion-exclusion.
- Burnside/Polya.
- Graph coloring, trees, matchings, Ramsey/Turan.
- Generating functions.
- Catalan objects.
- Partitions.
- Extremal constructions and counterexamples.
- Probabilistic method / expectation.

Likely correctness risk:

- Stage 15 double-counting can emit impossible simple graphs such as vertices=2, degree=10 unless the intended object is a multigraph.

Proposed injections:

- Stage 15 expansion: restricted permutations/derangements, upper-bound stars-and-bars, Catalan/lattice paths, graph coloring/trees, symmetry/Burnside.
- Stage 17 recognizers: inclusion-exclusion vs complement, generating function vs recurrence, bijection vs direct algebra, invariant vs exhaustive search, graph model vs set model, expectation vs case count.
- Stage 18 leaves: exhaustive/disjoint case proof, invariant preservation plus mismatch, double-count identity, extremal construction witness, counterexample minimality.
- Stage 19 combinatorics: multi-step AIME counting, recurrence plus mod reduction, graph coloring assembly, indicator expectation, extremal/invariant proof.

## Proof/Formalization Deficits

Stage 18 and 19 are structurally valuable but not yet proof-complete.

Top gaps:

- Lemma dependency correctness.
- Theorem preconditions.
- Branch exhaustiveness.
- Proof leaf validation beyond string markers.
- Contradictory givens.
- Invalid or orphan lemmas.

Recommended direction:

- Add small semantic validators first, not full Lean/Z3 integration immediately.
- Use Z3 for algebraic/linear/integer leaves where it is cheap and exact.
- Use a geometry predicate validator for nondegeneracy, cyclicity, parallel/perpendicular, tangent, and signed ratio checks.
- Keep Lean as the later formal proof target, but do not block trace generation on full autoformalization yet.

## First Implementation Slice

Do this before broad topic expansion:

1. Functional equation semantic bug audit and fix.
2. Combinatorics double-counting graph validity audit and fix.
3. Add first semantic validator extensions:
   - FE branch legality for zero/oddness/surjectivity.
   - NT CRT compatibility and modulus validity.
   - Inequality domain/equality attainability.
   - Geometry nondegeneracy and simple predicate checks.
   - Combinatorics brute-force oracle for small n.
4. Add Stage 17 bridge lanes for hidden first-move recognition.
5. Add Stage 19 multi-lemma assemblies only after validators can reject bad proof leaves.

## Verification Expectations

For each implemented expansion:

- Exact registry test for every new substage.
- Generator sweep over at least hundreds of seeds.
- Edge-case assertions for 0, 1, negative, boundary magnitudes, and invalid branches.
- Semantic oracle tests where feasible.
- Mutation tests that make a trace wrong and verify the validator rejects it.
- Example traces for human inspection before training.
