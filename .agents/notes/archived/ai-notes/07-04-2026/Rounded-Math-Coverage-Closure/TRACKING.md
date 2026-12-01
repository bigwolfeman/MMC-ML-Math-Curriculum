# Rounded Math Coverage Closure

Date: 2026-07-04

## Purpose

This is the next tracking/spec doc for a `/goal` loop after the stage-diversity cleanup. The current dataset is much healthier: question/object diversity has been pushed back into the problem surface, traces are mostly canonical again, and the latest broad audit had zero trace-policy or strategy leaks.

The remaining work is not "more random diversity." It is topic closure: add the important math families that make the training set feel rounded beyond the current IMO/post-IMO skeleton.

## Guiding Rules

- Put diversity in question objects, legal operations, edge cases, branch families, and mathematical goals.
- Keep traces canonical, compact, and low-prose. Do not spin trace wording to satisfy an entropy metric.
- Do not add fake branches. A branch must correspond to a real mathematical object family, theorem precondition, proof method, or edge case.
- Every new trace family must be validator-friendly when possible.
- Second depth-pass implementation handoff: [DEPTH-PASS-2-GOAL.md](DEPTH-PASS-2-GOAL.md).
- No generated trace text should contain control metadata:
  - `lane=`
  - `route=`
  - `stage=`
  - `selected=`
  - `choose_strategy:`
  - `reject-invalid lane`
  - `recognition_signal(`
  - `matched_key=`
  - `strategy=`
  - `recognize:`
  - `cue=`
- Do not chase audit warnings blindly. Low trace-signature warnings are often correct for proof/formal stages.

## Current Baseline

Recent verified pass:

- Audit: `524` substages, `41,920` samples.
- `trace_policy_leaks=0`.
- `strategy_leaks=0`.
- Full non-GPU tests: `1361 passed, 6 skipped, 1 deselected, 2 xpassed`.
- CUDA smoke was not verified because the GPU was busy.

Remaining warning shape:

- Most residual warnings are canonical trace/top-trace warnings in proof/formal stages.
- Small branch-skew rows remain, but they should only be changed when there is a real semantic gap.

## Worst Remaining Topic Gaps

### 1. Combinatorics Depth

Status: weakest olympiad domain.

We have counting, graph/coloring, recurrence-ish cases, and proof assembly, but not enough real combinatorial strategy.

Needed families:

- Bijections and encoding/decoding maps.
- Involutions and parity-reversing pairings.
- Double counting with non-obvious counted objects.
- Extremal combinatorics: choose maximal/minimal object, derive constraints.
- Graph extremal arguments: degree sums, Turan-lite, coloring obstructions.
- Generating functions: coefficient extraction, product construction, recurrence from denominator.
- Catalan structures: balanced strings, lattice paths, triangulations.
- Burnside / orbit counting: small group actions, fixed-point table.
- Pigeonhole beyond direct boxes: residues, intervals, graph degrees.
- Probabilistic method-lite: expectation witness, union-bound avoidance.

Suggested stages:

- Stage 41: combinatorial object modeling and bijection/involution atoms.
- Stage 42: double counting, extremal graph/counting, and pigeonhole variants.
- Stage 43: generating functions, Catalan, Burnside, and recurrence assembly.

Substage requirements:

- Each substage needs at least 4-6 true object families, not just wording variants.
- Include zero/one/empty/full-set boundary cases.
- Include near magnitude borders: 9/10, 99/100, 999/1000 where arithmetic is involved.
- Add brute-force validators for small `n` where possible.

### 2. Inequality Strategy

Status: present but not yet olympiad-complete.

Needed families:

- Normalization choices: set sum/product/scale to a useful constant.
- Equality-case discovery before proof method.
- AM-GM/Cauchy/Jensen/rearrangement theorem selection with legality checks.
- Tangent-line method and convexity preconditions.
- Smoothing and uvw/pqr-style symmetric reductions.
- Sign-aware transformations and denominator positivity gates.
- Sum-of-squares decompositions with exact residual check.
- Boundary/equality attainability and non-attainability.

Suggested stages:

- Stage 44: inequality theorem selection and normalization.
- Stage 45: equality cases, smoothing, uvw/pqr, tangent/convexity.

Substage requirements:

- Every inequality branch should explicitly surface domain/equality legality.
- Add validators for exact equality cases and denominator/sign preconditions.
- Avoid natural-language proof explanations in traces; use compact proof atoms.

### 3. Functional Equations

Status: legality/domain work exists, but deeper olympiad FE patterns are still thin.

Needed families:

- Substitution dependency graphs.
- Fixed points and idempotent/involution behavior.
- Injective/surjective bootstrapping.
- Additive/multiplicative Cauchy variants with finite/discrete constraints.
- Periodicity from competing substitutions.
- Contradiction from two incompatible substitution paths.
- Parameter classification.
- Finite-domain table validators and partial-table rejection.

Suggested stages:

- Stage 46: FE substitution graph and property bootstrapping.
- Stage 47: FE classification, periodicity, contradiction, and finite-domain validators.

Substage requirements:

- Every substitution must show domain legality.
- Use small finite-table validators where feasible.
- Keep proof traces as canonical dependency graphs, not prose.

### 4. Geometry Synthesis

Status: topic breadth is decent, but true proof discovery is still shallow.

Needed families:

- Auxiliary construction discovery: pick the construction, not just apply theorem.
- Diagram-state branches: cyclic/noncyclic, tangent/secant, parallel/perpendicular, collinear/noncollinear.
- Multi-lemma synthetic proof assembly.
- Complex-number geometry: roots of unity, rotations, similarity, circle/line equations.
- Inversion construction choices.
- Barycentric / mass points / affine geometry proof branches.
- Theorem precondition repair.

Suggested stages:

- Stage 48: auxiliary construction discovery and theorem precondition repair.
- Stage 49: complex/inversion/barycentric geometry synthesis.

Substage requirements:

- Use geometry predicate checks for nondegenerate/cyclic/parallel/tangent where possible.
- Include exact coordinate/complex validators for synthetic theorem leaves when feasible.
- Avoid trace prose; branch through compact theorem/precondition atoms.

### 5. Number Theory Higher Strategy

Status: okay, but could use more theorem strategy depth.

Needed families:

- Valuations and LTE variants.
- Orders modulo `n`, primitive-root-lite cases, Euler/Fermat/Wilson selection.
- Modulus-selection strategy: choose `mod 3/4/5/8/9/11/p`.
- Quadratic residues and Legendre-symbol-lite tables.
- Infinite descent and Vieta jumping.
- CRT compatibility/incompatibility with non-coprime moduli.
- Multiplicative functions: `phi`, `sigma`, divisor count/product.

Suggested stages:

- Stage 50: NT theorem selection, valuations, orders, residues.
- Stage 51: descent, Vieta jumping, multiplicative functions, CRT assembly.

Substage requirements:

- Add exact small validators for CRT, residues, gcd gates, divisor functions.
- Include non-coprime and impossible branches.
- Include 0/1 and magnitude-border values.

### 6. Real Analysis / Proof Calculus

Status: mostly missing outside light calculus foundations.

Needed families:

- Sequence limits and monotone/bounded convergence.
- Epsilon arguments with explicit witness `N` or `delta`.
- Continuity/discontinuity classification.
- Supremum/infimum and bounding proofs.
- Compactness intuition on finite/closed intervals.
- Series convergence tests at an introductory proof level.

Suggested stages:

- Stage 52: sequences, limits, epsilon witnesses, and continuity.

Substage requirements:

- Prefer exact rational examples and symbolic witness checks.
- Add validators for proposed `N`, `delta`, or counterexample values.

### 7. Probability / Statistics Depth

Status: post-IMO layer exists but should deepen.

Needed families:

- Conditional probability and Bayes.
- Independence vs disjointness.
- Expectation/variance/covariance.
- Common distributions: Bernoulli, binomial, geometric, Poisson-lite, normal z-score.
- Estimators, sample mean/variance, confidence interval mechanics.
- CLT intuition through standardized sums.

Suggested stages:

- Stage 53: probability/statistics depth and expectation proof atoms.

Substage requirements:

- Use exact fractions for probability where possible.
- Validate probability mass sums to 1.
- Include zero-probability, probability-one, and support-boundary cases.

### 8. Linear Algebra Depth

Status: post-IMO layer exists but should deepen.

Needed families:

- Rank-nullity proofs.
- Eigenspaces/eigenvalues and diagonalization gates.
- Projections and orthogonality.
- Quadratic forms and definiteness.
- Change of basis.
- Matrix factorizations at a light level.

Suggested stages:

- Stage 54: linear algebra proof and spectral geometry.

Substage requirements:

- Validate dimensions, rank, determinant, nullity.
- Include singular/non-singular and zero/identity matrices.

### 9. Discrete Math / Algorithms

Status: partial discrete structures exist, but algorithmic proof patterns are thin.

Needed families:

- Recurrence solving and induction proof atoms.
- Graph algorithms: BFS/DFS reachability, topological ordering, shortest-path invariants.
- Dynamic programming recurrence derivation.
- Asymptotics and bounding.
- Finite automata and regular-language construction.

Suggested stages:

- Stage 55: discrete algorithms and recurrence proof patterns.

Substage requirements:

- Add small brute-force validators for graph reachability/topological order.
- Keep traces as state transitions / invariants, not code-like explanations.

### 10. Abstract Algebra Depth

Status: current group/ring layer is now respectable intro coverage, not deep algebra.

Needed families:

- Group actions and orbit-stabilizer.
- Sylow-lite finite group examples.
- Product/quotient group proofs.
- Ring ideals, quotient rings, PID-lite examples.
- Field extensions at a toy level.
- Polynomial rings and irreducibility checks.

Suggested stages:

- Stage 56: abstract algebra depth beyond intro groups/rings.

Substage requirements:

- Keep examples finite/small enough to validate.
- Use Cayley/table/finite map validators where possible.

### 11. Formal Proof Atoms / Lean Bridge

Status: bridge exists, but more proof atoms would help.

Needed families:

- Statement decomposition into hypotheses, variables, target.
- Rewrite chains.
- Induction skeletons.
- Case split skeletons.
- Theorem precondition matching.
- Counterexample rejection.
- Lean-friendly normalized statement variants.

Suggested stages:

- Stage 57: formal proof atom bootcamp.

Substage requirements:

- Use Lean/Z3 artifact generation offline only.
- Never require solver calls at training time.
- Keep formal artifacts provenance-checked and fingerprinted.

## Suggested Subagent Split For `/goal`

Use one subagent per topic lane at first, then run a second pass on weak audit rows.

Suggested lanes:

1. Combinatorics: stages 41-43.
2. Inequalities: stages 44-45.
3. Functional equations: stages 46-47.
4. Geometry synthesis: stages 48-49.
5. Number theory: stages 50-51.
6. Real analysis + proof calculus: stage 52.
7. Probability/statistics + linear algebra: stages 53-54.
8. Discrete algorithms + abstract algebra depth: stages 55-56.
9. Formal proof atoms / Lean bridge: stage 57.

Implementation order:

1. Add or revise stage specs and generator registrations.
2. Build minimal validators before mass expansion where correctness risk is high.
3. Implement generators with canonical traces.
4. Add targeted tests per lane.
5. Run audit pass and inspect warnings by category:
   - policy leak: must fix.
   - strategy leak: must fix.
   - low question/branch: usually fix unless stage is intentionally single-purpose.
   - low trace/top trace: only fix if real semantic branch is missing.
6. Run broad tests and selected certification checks.
7. Commit only after integrated verification.

## Acceptance Gates

Required before calling a lane done:

- `git diff --check` exits 0.
- Targeted generator tests pass.
- Relevant certification/validator tests pass.
- `scripts/audit_trace_diversity.py` shows:
  - `trace_policy_leaks=0`.
  - `strategy_leaks=0`.
  - no new low-question or low-branch rows unless explicitly justified.
- At least a sampled trace review confirms:
  - no randomized trace prose,
  - no fake branch labels,
  - edge cases include 0/1 and magnitude boundaries when relevant.

Broad final gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q -k 'not test_seed_dims_forward_backward_cuda'
PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 5-57 --samples-per-substage 80 --out /tmp/rounded_math_coverage_audit
```

CUDA smoke should be run only when the GPU is not occupied.

## Draft `/goal` Prompt

Use this as the seed for the next autonomous loop:

```text
Use Ai-notes/07-04-2026/Rounded-Math-Coverage-Closure/TRACKING.md as the source plan.

Build the rounded math coverage closure end to end with subagents. Start by splitting the work into disjoint stage/topic lanes. For each lane, implement real mathematical topic coverage, not trace prose diversity. Keep traces canonical and compact. Add validators where correctness risk is high and use offline Lean/Z3 artifacts only where appropriate.

Prioritize combinatorics, inequalities, functional equations, geometry synthesis, number theory, real analysis, probability/statistics, linear algebra, discrete algorithms, abstract algebra depth, and formal proof atoms.

For every new or changed stage:
- include real semantic branch/object diversity,
- cover edge cases including 0/1 and magnitude boundaries where relevant,
- avoid trace-policy leaks,
- add targeted tests,
- run trace diversity audits,
- inspect sample traces manually.

Do not call the work done until the integrated audit and tests pass. If a topic cannot be safely generated or verified, document the blocker instead of faking diversity.
```

## Open Questions For the maintainer

- Should these be added after Stage 40 as new stages `41-57`, or should some be inserted earlier to improve transitions?
- How much of real analysis/probability/linear algebra should be considered core training versus post-IMO rounding?
- For formal proof atoms, should we prefer Lean-first proof skeletons or informal proof-state skeletons with optional Lean artifacts?

## Implementation Pass 1

Status: implemented as new stages `41-57` after Stage 40.

Implemented artifacts:

- `src/olympiad_data/curriculum/stages.py`
  - Raised `MAX_STAGE` to `57`.
  - Added parent `StageConfig` entries for stages `41-57`.
  - Added `103` substages across rounded coverage closure.
- `src/olympiad_data/generators/rounded_closure.py`
  - Registers one generator per `41.x-57.x` substage.
  - Uses finite structured payloads, canonical compact strategy traces, and case families for `standard`, `zero`, `one`, `boundary`, `wide`, and `reject`.
- `src/olympiad_data/certification/oracles/rounded_closure.py`
  - Decodes `check: rounded_closure data=b64:...`.
  - Recomputes finite primitive checks: sum, equality, intervals, fractions, sign gates, mod, gcd, and set equality.
  - Emits `certifies_leaf=L_rc` so assembly substages can be promoted through the existing proof graph oracle.
- `src/olympiad_data/certification/policy.py`
  - Adds C2 policy for stages `41-57`.
  - Promotes explicit rounded assembly substages to C3.
- `configs/runs/stage41_57_rounded_closure_bundled.yaml`
  - Adds a bundled training/eval config for all new substages.
- `tests/generators/test_stage41_57_rounded_closure.py`
  - Covers registration, trace policy cleanliness, certification, reachable case families, question-surface variety, and tamper rejection.

Verified commands:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/generators/test_stage41_57_rounded_closure.py tests/generators/test_new_generators.py tests/runs/test_schema.py
# 104 passed, 2 warnings

PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 41-57 --samples-per-substage 80 --out /tmp/rounded_closure_41_57_audit --base-seed 7701
# audited 103 substages, 8240 samples, 0 stages with warnings

PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 5-57 --samples-per-substage 80 --out /tmp/rounded_math_coverage_5_57_audit --base-seed 7701
# audited 627 substages, 50160 samples, 71 stages with warnings
# inspected metrics: new_warnings=0, new_leaks=0, all_leak_rows=0

PYTHONPATH=src .venv/bin/python -m pytest -q -k 'not test_seed_dims_forward_backward_cuda'
# 1369 passed, 6 skipped, 1 deselected, 2 xpassed, 250 warnings
```

Known limits:

- Stage `57` is formal proof atom bootcamp, not Lean C4 certification. It uses finite rounded-closure certification and does not fake Lean-kernel proof artifacts.
- Rounded closure payload checks are exact finite checks, not full theorem proving for every named mathematical family. They are validator-backed training atoms intended to close topic coverage, with deeper domain-specific validators still desirable as a future hardening layer.
- CUDA smoke was not run in this pass.

## Implementation Pass 2

Status: completed the topic-specific payload hardening pass for stages `41-57`.

What changed:

- Replaced the generic fraction-counting scaffold for stages `41-43` with combinatorics payloads:
  - bijections, involutions, encodings, Catalan counts, lattice reflection, incidence counts, graph degree feasibility, pigeonhole, coloring, expectation, coefficient products, recurrences, Burnside, and partitions.
- Replaced the generic binomial-square scaffold for stages `44-47` with:
  - inequality normalization, AM-GM, Cauchy/Engel, Jensen/tangent gates, sign-aware multiplication, SOS expansion, equality ledgers, symmetric invariants, smoothing, boundary attainment, rearrangement;
  - finite FE substitution graphs, involution/fixed-point tables, injective/surjective gates, iteration orbits, additive/multiplicative finite classifications, period compatibility, contradiction paths, parameter branch coverage, and table rejection.
- Replaced generic geometry/number/vector/path/formal shells for stages `48-57` with topic payload keys:
  - `geometry_closure`, `number_theory_closure`, `analysis`, `probability_stats`, `linear_algebra`, `algorithms`, `abstract_algebra`, and `formal_atom`.
- Extended `rounded_closure` oracle with exact finite recomputation for every new operation used by the hardened payloads.
- Extended generator tests to decode payloads and assert domain-specific payload keys/op names are present, while old fallback keys such as `identity`, `counting`, `geometry`, `number_theory`, and `graph` are absent where relevant.

Verified commands:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q tests/generators/test_stage41_57_rounded_closure.py
# 10 passed, 2 warnings

PYTHONPATH=src .venv/bin/python - <<'PY'
# certified every advertised problem_type for every stage 41-57 substage
PY
# certified 103 substages across 721 problem types

PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 41-57 --samples-per-substage 80 --out /tmp/rounded_closure_41_57_topic_audit --base-seed 417570
# audited 103 substages, 8240 samples, 0 stages with warnings

PYTHONPATH=src .venv/bin/python -m pytest -q tests/generators/test_stage41_57_rounded_closure.py tests/generators/test_new_generators.py tests/runs/test_schema.py
# 107 passed, 2 warnings

PYTHONPATH=src .venv/bin/python -m pytest -q -k 'not test_seed_dims_forward_backward_cuda'
# 1372 passed, 6 skipped, 1 deselected, 2 xpassed, 250 warnings

git diff --check
# exit 0

PYTHONPATH=src .venv/bin/python scripts/audit_trace_diversity.py --stages 5-57 --samples-per-substage 80 --out /tmp/rounded_closure_5_57_post_topic_audit --base-seed 557570
# audited 627 substages, 50160 samples, 71 stages with warnings
# inspected metrics: trace_policy_leaks=0, strategy_leaks=0, stages 41-57 warnings=[]
```

Known limits after pass 2:

- Stage `57` remains Lean-friendly finite proof-atom certification, not Lean-kernel certification.
- These are exact finite training atoms. They are much less generic than pass 1, but still not a replacement for deeper, domain-native theorem generators in future passes.
- CUDA smoke was not run.
