# Optimization Theory Coverage Spec

Goal: add broad optimization-theory coverage without turning traces into prose-heavy explanations. Questions can vary naturally; traces should remain symbolic, low-entropy, and validator-friendly.

This should be treated as post-IMO / broader-math coverage, but it has unusually high leverage because it connects algebra, inequalities, calculus, linear algebra, statistics, ML, and RL.

## Placement

Recommended placement: after the current post-IMO foundations around probability/statistics, linear algebra, calculus, and ML math.

Possible stage block:

- Stage 65: Optimization Foundations
- Stage 66: Convex Optimization
- Stage 67: Constrained Optimization and Duality
- Stage 68: Discrete and Combinatorial Optimization
- Stage 69: Numerical Optimization and ML Loss Geometry
- Stage 70: Dynamic / Sequential Optimization

If we want a smaller first pass, implement only Stages 65-67 first. Those form the substrate for the rest.

## Trace Style

Keep traces mostly symbolic:

- identify objective and domain
- compute candidate set
- check feasibility / boundary / stationarity
- compare values or certify inequality
- return optimizer and optimum value

Avoid trace phrases like long explanations of why an algorithm works. Good trace atoms:

- `$f'(x)=0$`
- `$x in [a,b]$`
- `$f''(x)>0$`
- `$KKT: grad f + lambda grad g=0$`
- `$lambda >= 0, lambda g(x)=0$`
- `$A^T(Ax-b)=0$`
- `$c^T x = y^T b$`

Question diversity can use application surfaces. Trace diversity should stay controlled.

## Stage 65: Optimization Foundations

Purpose: teach objective/domain/candidate/boundary structure before advanced convexity.

Substages:

65.1 Objective and Domain Gates
- Identify objective, variable, feasible domain.
- Reject impossible domains and denominator/root exclusions.
- Edge cases: empty domain, singleton domain, open endpoint not attained.

Trace skeleton:
```text
<|0|> obj=f(x), D=[a,b]
<|1|> gate: x in D
<|2|> candidates={...}
<|3|> min/max compare
```

65.2 Finite Candidate Optimization
- Optimize over finite integer/rational sets by exact enumeration.
- Edge cases: ties, singleton, negative values, zero values.

65.3 Quadratic Vertex Optimization
- Complete square / vertex formula.
- Include upward/downward parabolas, shifted vertices, domain-limited cases.

65.4 Boundary vs Interior
- Candidate set from derivative plus endpoints.
- Include open/closed interval gates.

65.5 Monotonicity Optimization
- Use sign of derivative over interval to choose endpoint.
- Include constant objective and piecewise monotone cases.

65.6 Optimization Assembly I
- Combine domain gate, candidate generation, value comparison.

## Stage 66: Convex Optimization

Purpose: make convexity a computational predicate, not a vague word.

Substages:

66.1 Convex Set Membership
- Intervals, halfspaces, boxes, simple polytopes.
- Check convex combination closure for exact pairs.

66.2 Convex Function Gates
- Verify convexity by second derivative, Hessian PSD, or finite discrete midpoint gate.
- Edge cases: affine functions, nonconvex quadratics, domain restrictions.

66.3 First-Order Optimality
- For differentiable convex functions: `grad f(x*)=0 => global min`.
- Include no-stationary-point boundary cases.

66.4 Subgradient Lite
- Absolute value, max of affine functions, hinge loss.
- Exact subgradient interval checks.

66.5 Projection Onto Convex Sets
- Projection onto interval, box, line, affine hyperplane.
- Trace: clamp / normal equation / residual orthogonality.

66.6 Convex Optimization Assembly
- Certify global optimum from convexity + stationarity or boundary gate.

## Stage 67: Constrained Optimization and Duality

Purpose: bridge calculus constraints, linear programming, and KKT.

Substages:

67.1 Equality Constraints / Lagrange Multipliers
- Small exact problems: line/circle/simple polynomial constraints.
- Edge cases: constraint gradient zero, multiple candidates.

67.2 Inequality Constraints / KKT Gates
- Feasibility, stationarity, dual feasibility, complementary slackness.
- Keep small 1D/2D examples.

67.3 Linear Programming Vertices
- Optimize linear objective over polygon/polytope vertices.
- Exact vertex enumeration from line intersections.
- Edge cases: unbounded, infeasible, multiple optima.

67.4 Dual Bounds
- Weak duality as exact inequality certificate.
- `dual feasible => lower/upper bound`.

67.5 Strong Duality Lite
- Tiny LP primal/dual matching optimum values.
- No proof prose; just primal feasible, dual feasible, values match.

67.6 Constrained Optimization Assembly
- Combine feasibility, KKT/vertex candidates, and dual certificate.

## Stage 68: Discrete and Combinatorial Optimization

Purpose: bridge algorithms/discrete structures with optimization language.

Substages:

68.1 Greedy Choice Gates
- Interval scheduling, coin systems with canonical/noncanonical gate, simple matroid-like independent sets.
- Include greedy-fails counterexamples.

68.2 Shortest Path Optimization
- Dijkstra-lite with nonnegative edge gate.
- Bellman-Ford-lite with negative edge / negative cycle detection in tiny graphs.

68.3 Minimum Spanning Tree
- Kruskal/Prim exact ledgers.
- Cut/cycle property atoms.

68.4 Matching and Assignment Tiny Cases
- Bipartite matching by exhaustive check or Hungarian-lite 2x2/3x3.
- Edge cases: ties, impossible perfect matching.

68.5 Integer Programming Tiny Cases
- Binary variables, knapsack, set cover tiny enumeration.
- LP relaxation gap examples.

68.6 Combinatorial Optimization Assembly
- Bound plus construction / certificate.

## Stage 69: Numerical Optimization and ML Loss Geometry

Purpose: teach algorithmic update rules and loss landscapes without relying on floating noise.

Substages:

69.1 Gradient Descent Updates
- Exact rational or rounded decimal updates for quadratics.
- Edge cases: step size zero, too-large step, convergence in one step.

69.2 Newton Method Updates
- Exact symbolic updates for simple functions.
- Edge cases: zero second derivative / invalid update.

69.3 Conditioning and Curvature
- Hessian eigenvalues for diagonal/2x2 cases.
- Condition number and step-size bounds.

69.4 Least Squares Optimization
- Normal equations, projection residual, rank gate.

69.5 Logistic / Cross-Entropy Loss Atoms
- One-step gradient for tiny logistic/softmax examples.
- Denominator/log-domain gates.

69.6 Regularization
- L1 soft-thresholding lite, L2 ridge closed form, penalty comparison.

69.7 ML Optimization Assembly
- Objective + gradient + update + value decrease gate.

## Stage 70: Dynamic / Sequential Optimization

Purpose: connect recurrence, control, RL, and planning.

Substages:

70.1 Bellman Recurrence Basics
- Finite horizon value tables.
- Exact max/min recurrence.

70.2 Policy Evaluation Tiny MDPs
- Deterministic or rational transition probabilities.
- Exact finite-horizon expected return.

70.3 Policy Improvement
- Compare actions by Q-values.
- Edge cases: tied actions, dominated actions.

70.4 Dynamic Programming Optimization
- Knapsack/edit-distance/grid path as objective recurrences.

70.5 Minimax Optimization
- Tiny game trees, alpha/beta-style bound atoms.

70.6 Sequential Optimization Assembly
- State, action, transition, value recurrence, optimal action.

## Verification Strategy

Use exact validators wherever possible:

- SymPy for derivatives, Hessians, stationary points, exact comparisons.
- Z3 for linear/integer feasibility and Boolean/binary constraints.
- Brute force for finite/discrete tiny cases.
- Rational arithmetic for LP vertices, KKT checks, and DP tables.
- Optional SciPy only for offline cross-checks, not trace truth.

Do not use unverifiable floating approximate optima as ground truth unless the answer is explicitly rounded and independently bounded.

## Edge-Case Requirements

Every stage should deliberately include:

- zero objective coefficients
- flat objectives and tied optima
- boundary-only optima
- infeasible feasible sets
- unbounded objectives
- open endpoint non-attainment
- singular/rank-deficient matrices
- negative or zero denominators where relevant
- large but exact integer/rational values near magnitude boundaries

## First Implementation Recommendation

Start with Stage 65 and Stage 66 only.

Reason: they establish the language of objective, domain, candidate, convexity, stationarity, and boundary gates. Stages 67-70 can then reuse these traces without re-teaching the meaning of an optimum.
