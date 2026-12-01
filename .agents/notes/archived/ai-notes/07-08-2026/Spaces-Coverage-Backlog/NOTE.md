# Spaces Coverage Backlog

Context: after Stage 63/64 added radians, projective/affine, spherical, hyperbolic, Lorentz/Klein, and sphere/cone geometry, we checked for other "space" families that may matter later. This is a backlog, not immediate scope.

## Already Meaningfully Covered

- Euclidean geometry
- Coordinate/vector/matrix geometry
- Complex plane
- Affine and projective geometry
- Inversive and Mobius geometry
- Spherical geometry
- Hyperbolic geometry: Poincare disk, upper half-plane, Lorentz hyperboloid, Klein
- Sphere/cone surface geometry
- Finite probability sample spaces
- Finite vector spaces / linear algebra spaces
- Finite groups, rings, and fields
- Posets, graphs, and automata-style finite discrete spaces

## Missing Or Thin

Priority order if we return to this:

1. Metric spaces
   - Distance axioms, open/closed balls, convergence, Cauchy, completeness.
   - Bridge between analysis, topology, geometry, and ML embeddings.

2. Convex / optimization spaces
   - Convex sets, half-spaces, feasible regions, separating hyperplanes-lite, Lagrange/KKT-lite.
   - High priority because optimization/statistics are likely important post-IMO targets.

3. Measure / probability spaces
   - Sigma-algebras, measurable sets, expectation as integral, null sets.
   - Bridge between finite probability and analysis.

4. Function spaces
   - Polynomial spaces, sequence spaces, spaces of continuous functions, basis expansions.
   - Connects linear algebra, analysis, approximation, and formal proof.

5. Normed / inner-product / Hilbert spaces
   - Norms, induced metrics, orthogonality, projection theorem-lite, Cauchy sequences.
   - Hilbert spaces are likely later-stage only, but the finite-dimensional abstraction is valuable.

6. Markov / state spaces
   - Stochastic transition kernels, stationary distributions, absorbing states.
   - Useful bridge for RL, probability, and automata.

7. Topological spaces
   - Open sets, closure, interior, continuity, compactness-lite, connectedness-lite.
   - Not IMO-core, but useful for broad unknown-discipline coverage.

8. Manifolds / tangent spaces
   - Charts, tangent spaces as local linearizations, geodesic intuition.
   - Later than metric/convex/measure unless differential geometry becomes a target.

9. Modules / representation spaces
   - Modules over rings, group representations, invariant subspaces.
   - Higher-algebra bridge beyond current finite group/ring/field work.

10. Complex-analysis domains / Riemann sphere
    - Domains, analytic function gates, contour intuition, Riemann sphere.
    - Natural continuation from Mobius/projective geometry.

## Trace Design Constraint

If these become stages, keep them mostly exact finite or symbolic bridge stages first. Avoid prose-heavy topology. Traces should stay predictable:

- definition as symbolic predicate
- membership or legality gate
- exact computation/check
- result

Question diversity can carry the surface variation; trace variation should remain low enough for sharp logits.
