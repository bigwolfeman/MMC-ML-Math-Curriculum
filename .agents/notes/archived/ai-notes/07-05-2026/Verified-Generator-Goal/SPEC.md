# Verified Generator Buildout Goal Spec

Date: 2026-07-05
Status: Goal-ready implementation plan

## Objective

Build the next verified generator layer after the rounded-closure stages. The target is not more surface labels. The target is certifiable IMO-adjacent proof practice with predictable high-SNR traces, broad question/payload diversity, and fail-closed Z3/Lean certification where it is appropriate.

This goal should add new generator stages, not merely split existing rounded substages again. Current curriculum maximum is `MAX_STAGE = 57`, so the planned extension should start at Stage 58 unless the repository has changed before implementation.

Solvers are generation/certification tools only. Do not use Z3, Lean, or proof search at training time.

## Current Verified Surfaces

The repo already has the correct foundation:

- `src/olympiad_data/traces/tools/obligations.py`
  - Defines `VerificationObligation`, `VerificationResult`, and `VerificationStatus`.
  - Existing obligation families include CRT compatibility, simple graph degree, modular branch exhaustiveness, and finite function table consistency.
- `src/olympiad_data/traces/tools/z3_backend.py`
  - Lazily imports Z3 and returns `UNAVAILABLE` if it is absent.
  - Existing backend is appropriate to extend, but `unknown` or unavailable must never be treated as certified.
- `src/olympiad_data/certification/artifact_builder.py`
  - Builds and verifies Z3 artifacts and Lean artifacts.
  - Real Lean artifacts execute `lean` or `lake env lean`; nonzero exit is a real failure.
- `src/olympiad_data/certification/formal_artifacts.py`
  - Validates formal artifacts fail-closed.
  - Promotes to `C4_KERNEL_CHECKED` only when artifact hashes, fingerprints, status, and tool metadata match.
- `src/olympiad_data/generators/formal_bridge.py`
  - Stage 29 already consumes prechecked formal artifacts and emits compact `formal_artifact:` trace lines.
  - This should be reused as the C4 pattern, not replaced.

Observed local tool state at spec time:

- `.venv/bin/python` has Z3 available: `z3 4.16.0`.
- `python` on PATH did not have Z3.
- `~/.elan/bin/lean --version` worked and reported Lean 4.31.0.
- `~/.elan/bin/lake --version` worked and reported Lake 5.0.0.
- `lean` and `lake` were not on the default shell PATH.

Implementation commands should therefore prefer `.venv/bin/python` and set:

```bash
export PATH="$HOME/.elan/bin:$PATH"
```

before Lean/Lake checks.

## Non-Negotiables

1. No theater.
   - No stubs, placeholders, fake verification, or tests that only assert shape.
   - Do not mark any sample C4 unless the checker artifact really verified and the artifact is bound to the problem fingerprint.
2. Fail closed.
   - `UNAVAILABLE`, `UNKNOWN`, missing artifacts, stale hashes, and checker errors are not certified.
   - If a branch cannot be verified, reduce the fragment, switch to an exact Python oracle, or leave that family out.
3. Traces stay predictable.
   - Trace diversity must stay lower than question/payload diversity.
   - Do not put solver transcripts, verbose natural language proof prose, theorem marketing names, or strategy labels into the trace.
   - Prefer compact DSL-like lines with stable slots.
4. Question and payload diversity carry the variety.
   - Vary object type, numeric regime, edge cases, branch structure, and theorem preconditions.
   - Avoid turning trace wording into a spin engine.
5. Certification is tied to the generated sample.
   - A verified theorem schema is not enough if the instantiated side conditions are not checked.
   - A Lean or Z3 artifact must bind to the sample's fingerprint or to a deterministic theorem/template instance that the sample references unambiguously.
6. Difficulty remains deprecated.
   - Keep `difficulty` defaulted to `1.0`; do not build progression logic around it.

## Target Stage Map

Use these as concrete stage IDs if still free. If `MAX_STAGE` or existing stages changed, preserve the order and update numbering.

### Stage 58: Verified Geometry Synthesis

Purpose: close the geometry synthesis gap with exact predicates and precondition legality.

Core idea: generate geometry problems whose proof leaves are checked by exact coordinate predicates, symbolic algebra, or curated formal artifacts. The trace should expose the needed construction and lemma chain without verbose prose.

Substages:

- `58.1`: Coordinate predicate atoms
  - Collinearity, midpoint, perpendicular, parallel, equal lengths, slope legality.
  - Include vertical/horizontal lines, zero coordinates, negative coordinates, repeated-coordinate rejection, and near magnitude boundaries.
- `58.2`: Angle and circle preconditions
  - Cyclic quadrilaterals, equal angles, tangent-radius, chord angles, diameter right angle.
  - Explicitly reject nondegenerate failures before constructing the problem.
- `58.3`: Similarity and power leaves
  - Similar triangles, ratio chains, power of a point, tangent-secant products.
  - Include direct and inverse ratio forms, unit ratios, and sign/order edge cases.
- `58.4`: Auxiliary construction discovery
  - Add altitude, midpoint, angle bisector, parallel through a point, circle through three points.
  - Trace should name the construction slot compactly, not narrate why it is clever.
- `58.5`: Two-to-four-leaf geometry assemblies
  - Chain 2-4 verified leaves into a proof.
  - Include distractor-free first-move discrimination: the problem should require choosing the correct construction or predicate, but not require natural-language distraction robustness.

Verification:

- Python exact rational geometry oracle is required for every generated sample.
- Add Z3 support only for algebraic predicate closure where it is simpler and deterministic.
- Lean is optional for initial Stage 58 unless a small curated theorem artifact is straightforward; if included, it must be real C4 through the existing artifact pipeline.

### Stage 59: Verified Inequalities and Extremal Algebra

Purpose: handle inequality legality, equality cases, normalization, and parameter domains without poisoning data.

Substages:

- `59.1`: Domain and sign legality
  - Positive-only transformations, nonzero denominators, square roots, reciprocal flips, squaring conditions.
  - Include zero, one, negative, and boundary values that decide branch legality.
- `59.2`: Equality case certification
  - AM-GM, Cauchy, rearrangement-like finite cases, quadratic discriminant bounds.
  - Every equality claim must include an attained witness or a proof that no witness exists.
- `59.3`: Normalization and substitution
  - Sum/product fixed, scale normalization, symmetric substitution, `x+y+z` style constraints.
  - Include degenerate normalization blockers and recoverable alternate normalizations.
- `59.4`: Bounded extremal search for small domains
  - Finite integer domains and bounded rational grids where brute force can certify the target.
  - Z3 may refute counterexamples for linear/quadratic fragments.
- `59.5`: Multi-lemma inequality proof assembly
  - 2-4 verified leaves, stable trace skeleton, explicit equality branch.

Verification:

- Add Z3 obligations for equality witness/refutation and bounded counterexample search.
- Use exact Python enumeration for finite domains.
- Do not use floating-point comparisons as certification.

### Stage 60: Verified Functional Equations and Algebraic Laws

Purpose: fix semantic legality in FE traces and bridge toward abstract algebra without overloading the model with prose.

Substages:

- `60.1`: Domain/codomain and substitution legality
  - Every substitution must be legal in the declared domain.
  - Include `0`, `1`, negatives, nonzero-only domains, and modular finite domains.
- `60.2`: Dependency graph atoms
  - Track which prior equations justify each derived value or identity.
  - Avoid magic jumps such as using oddness at zero without proving `f(0)=0`.
- `60.3`: Finite-domain FE tables
  - Group/table functions over small finite sets with complete consistency checks.
  - Existing finite table obligation can be generalized here.
- `60.4`: Candidate classification
  - Linear, affine, multiplicative, constant, parity-like candidates.
  - Include false candidate rejection by a checked counterexample.
- `60.5`: Multi-branch parameter proofs
  - Branches for constants, zero divisors, injective/surjective gates, and exceptional parameters.

Verification:

- Extend `VerificationObligation` for substitution legality and finite branch coverage.
- Use Z3 for finite-domain consistency and branch exhaustiveness where practical.
- Use exact Python table checks for small structures.

### Stage 61: Verified Combinatorics and Discrete Structures

Purpose: strengthen the weakest current domain with count/proof families that are semantically checked.

Substages:

- `61.1`: Active derangements and restricted permutations
  - Inclusion-exclusion leaves, forbidden positions, small-n brute-force oracle.
  - Include `n=0`, `n=1`, `n=2`, and transition to formula regime.
- `61.2`: Graph feasibility and handshaking
  - Simple graph degree constraints, bipartite edges, trees, connectedness for small n.
  - Current simple graph degree checks must reject degree greater than `n-1` and impossible parity.
- `61.3`: Coloring and case partitions
  - Small graph colorings, path/cycle colorings, board colorings, parity arguments.
  - Every case split must be exhaustive and disjoint.
- `61.4`: Burnside and orbit counting atoms
  - Small group actions only; exact enumeration oracle required.
  - Include fixed-point counts and identity/non-identity edge cases.
- `61.5`: Catalan/generating-function starter atoms
  - Parentheses, lattice paths, recurrence-to-coefficient checks for small n.
  - Keep traces symbolic and stable; do not turn this into prose explanation.
- `61.6`: Multi-leaf combinatorics assemblies
  - 2-4 verified leaves, with exact count oracle for final answer.

Verification:

- Use exact Python brute force as primary oracle for small n.
- Use Z3 for graph feasibility and branch partition checks where compact.
- Add formula-vs-enumeration cross-checks before accepting generated samples.

### Stage 62: Mixed Verified Proof Assembly

Purpose: make the model practice choosing and composing verified leaves across domains without introducing distractor-heavy language.

Substages:

- `62.1`: Algebra plus inequality
  - Substitution followed by bound/equality case.
- `62.2`: Number theory plus algebra
  - Modular/valuation condition followed by polynomial or parameter branch.
- `62.3`: Geometry plus algebra
  - Coordinate predicate followed by equation solving or ratio extraction.
- `62.4`: Combinatorics plus number theory
  - Counting modulo constraints, parity, divisibility of counts.
- `62.5`: Formal leaf stitching
  - A small number of C3/C4 leaves assembled into a predictable trace.

Verification:

- Each leaf must carry its own certificate.
- The assembly layer must check that leaf outputs match downstream leaf inputs.
- If any leaf is not certified, the whole problem cannot be labeled above the weakest leaf.

## Z3 Work Package

Extend `src/olympiad_data/traces/tools/obligations.py` and `z3_backend.py` with real obligation constructors and tests.

Required obligation families:

1. `linear_diophantine_gate`
   - Checks solvability and optional witness for `ax + by = c`.
   - Edge cases: `a=0`, `b=0`, `c=0`, negative coefficients, gcd boundary.
2. `finite_branch_partition`
   - Checks a set of finite cases is exhaustive and disjoint.
   - Edge cases: empty branch, overlapping branch, missing residue/value.
3. `inequality_equality_case`
   - Checks whether equality is attained under stated constraints, or refutes a false equality claim.
   - Keep fragment linear/quadratic over bounded integers or rationals unless Z3 behavior is stable.
4. `bounded_counterexample_search`
   - Refutes universal claims by searching bounded integer/rational domains.
   - `sat` with counterexample means refuted; `unsat` means verified only for the declared finite bound.
5. `substitution_legality`
   - Checks finite or symbolic domain membership for FE substitutions.
   - Must catch illegal zero/nonzero and type/domain mismatches.
6. `coordinate_predicate`
   - Optional if exact Python geometry oracle is cleaner.
   - If implemented, limit to rational coordinates and polynomial equalities.

Retry policy:

- If Z3 returns `unknown`, reduce the fragment or switch to exact Python. Do not accept the result.
- If Z3 is unavailable, tests that require Z3 must skip or fail honestly depending on test intent; generated certified samples must not silently downgrade without visible metadata.
- Every new obligation needs positive and negative tests that would fail if the backend returned tautological success.

Minimum Z3 test gate:

```bash
.venv/bin/python -m pytest -q tests/traces/test_z3_backend.py
```

Add focused tests for every new obligation family.

## Lean Work Package

Lean should be used for curated proof leaves and formal bridge artifacts, not for per-sample training-time checking.

Implementation shape:

1. Keep using `src/olympiad_data/certification/artifact_builder.py`.
2. Add or extend a checked artifact fixture directory if needed.
3. Generate Lean source for a small curated theorem/template instance.
4. Run Lean through the artifact builder with PATH fixed:

```bash
PATH="$HOME/.elan/bin:$PATH" .venv/bin/python -m olympiad_data.certification.artifact_builder build-lean ...
PATH="$HOME/.elan/bin:$PATH" .venv/bin/python -m olympiad_data.certification.artifact_builder verify ...
```

5. Bind artifacts to problem fingerprints and proof source hashes.

Lean targets for this goal:

- First priority: formal leaves that are simple and robust.
  - Algebraic identity leaves.
  - Modular arithmetic theorem leaves if imports are stable.
  - Finite table/property leaves if encoding is small.
- Second priority: small geometry or inequality facts only if they are low-friction in the available Lean environment.

Do not block Stage 58 geometry on Lean if exact rational geometry certification gives C3 correctness. Lean is required only for C4 claims.

Retry policy:

- If imports break, reduce to core Lean where possible.
- If a theorem needs large mathlib setup, do not fake it. Either add the required project setup properly or keep that family C3.
- If Lean passes locally but artifact verification fails due to hash/fingerprint mismatch, fix the binding rather than bypassing it.

Minimum Lean/formal artifact gate:

```bash
PATH="$HOME/.elan/bin:$PATH" .venv/bin/python -m pytest -q tests/certification/test_formal_artifacts.py tests/generators/test_stage29_formal_bridge.py
```

If Lean-specific tests are skipped because the executable cannot be found, the final report must say so and must not claim Lean verification.

## Generator Implementation Rules

For each new generator family:

1. Build the oracle first.
   - No generator should emit samples before its checker exists.
2. Generate only from verified construction paths.
   - Reject invalid random draws; do not repair them by hiding failed preconditions.
3. Keep trace skeleton stable.
   - Use compact fields like `given:`, `construct:`, `check:`, `derive:`, `branch:`, `cert:`, `answer:`.
   - Continue step-token wrapping policy if the repo has adopted `step 0` through `step 9`.
4. Put diversity in the question and payload.
   - Object classes, numeric values, branch regimes, edge cases, and legal preconditions should vary.
   - The same proof family may keep the same trace skeleton.
5. Include edge-case weighting.
   - Zero, one, negative one, sign flips, repeated/invalid geometry points, vertical/horizontal lines, degenerate graphs, empty/singleton sets, boundary `n`, and near magnitude changes must be intentionally sampled.
6. Avoid named-strategy leakage.
   - Do not emit labels like `recognize: strategy=...` in traces unless the existing stage already requires that vocabulary and the policy tests permit it.
7. Certifications must flow into metadata.
   - A problem with verified obligations should expose the certificate metadata consistently with the existing certification schema.

## Subagent Plan for the Goal Run

Use subagents for separable research/build slices, but keep final integration and acceptance in the orchestrator context.

Recommended split:

1. Z3 obligation subagent
   - Scope: obligations, backend, tests only.
   - Must report exact new obligation names and test results.
2. Geometry certification subagent
   - Scope: exact rational geometry oracle and Stage 58 generator design/implementation.
   - Must sample multiple substages and show rejected degenerate cases are really rejected.
3. Inequality/FE subagent
   - Scope: Stage 59 and 60 families plus relevant obligations.
   - Must prioritize legality and equality cases over topic count.
4. Combinatorics subagent
   - Scope: Stage 61 exact enumeration/formula cross-checks.
   - Must prove graph/permutation/coloring examples are not impossible instances.
5. Lean/artifact bridge subagent
   - Scope: C4 artifact fixtures, artifact builder usage, Stage 29 bridge reuse, and any new C4 leaves.
   - Must run real Lean commands or explicitly report why Lean was not usable.
6. Audit subagent
   - Scope: sample generated traces across every new substage, inspect for templated questions, trace prose leakage, stale certifications, formatting errors, and missing edge cases.
   - Should not make broad edits unless asked; report findings for orchestrator fixes.

Each subagent should use a narrow write scope. Avoid overlapping edits in `stages.py` and registry files; the orchestrator should integrate those changes.

## Acceptance Gates

Do not call the goal complete until these checks have been run and reported with exact command summaries.

Required static and focused gates:

```bash
.venv/bin/python -m compileall -q src/olympiad_data tests
.venv/bin/python -m pytest -q tests/traces/test_z3_backend.py
PATH="$HOME/.elan/bin:$PATH" .venv/bin/python -m pytest -q tests/certification/test_formal_artifacts.py tests/generators/test_stage29_formal_bridge.py
.venv/bin/python -m pytest -q tests/generators/test_new_generators.py
git diff --check
```

Add and run new focused generator tests, likely:

```bash
.venv/bin/python -m pytest -q tests/generators/test_stage58_62_verified_generators.py
```

Run targeted sample/audit commands after implementation. If existing audit scripts changed, use the current names, but the audit must cover all new substages:

```bash
.venv/bin/python scripts/audit_trace_diversity.py --stages 58,59,60,61,62 --samples-per-substage 8
```

If the audit script does not support this exact CLI, update the command in the final report and name what was actually run.

Manual sample requirement:

- Show at least one generated trace from each new stage.
- Show at least one edge-case trace from each new stage.
- Show at least one rejected invalid construction path in logs or tests for geometry/combinatorics/FE legality.

Certification requirement:

- For C3 claims: name the oracle/checker and tests that exercise broken cases.
- For C4 claims: name the artifact file, checker command, fingerprint/hash validation, and test that fails on tampering.

## Known Failure Modes to Guard Against

- A generator emits an impossible graph because the count formula was right but feasibility was not checked.
- A geometry problem has coincident points or a vertical line but the trace assumes a slope formula with division.
- An FE trace substitutes a value outside the domain.
- An inequality trace squares or reciprocates without checking sign/domain.
- An equality case is named but not attained.
- Z3 proves only a bounded property and the question states an unbounded theorem.
- Lean artifacts verify a generic theorem but are not bound to the generated problem instance.
- Trace language gets spun so hard that the model sees broad logits instead of stable high-SNR tokens.
- Question language stays too templated while trace language is over-varied.

## Goal Prompt

Use this prompt for the implementation `/goal`:

```text
Implement Ai-notes/07-05-2026/Verified-Generator-Goal/SPEC.md end to end.

Use subagents with narrow scopes for Z3 obligations, Lean/artifacts, geometry, inequality/FE, combinatorics, and audit. Keep final integration in the orchestrator context. Add Stages 58-62 unless the current repo already uses those IDs; if numbering changed, preserve the planned order and update MAX_STAGE/config/tests accordingly.

Do not use Z3 or Lean at training time. Use them only for generation/certification-time obligations and artifacts. All verification must fail closed. Unknown/unavailable solver results are not certified. No stubs, no placeholder tests, no fake C4 claims.

Preserve high-SNR trace style: stable predictable trace skeletons, low trace prose diversity, compact DSL-like fields, no strategy-name leakage, no solver transcripts. Put diversity in the questions, payloads, object regimes, branch regimes, and edge cases.

Run and report exact acceptance gates from the spec, including focused Z3 tests, formal artifact tests, new generator tests, compileall, git diff --check, and targeted trace/sample audits. Show example traces from every new stage and at least one edge-case sample per stage. Name anything not verified.
```

## Completion Definition

The goal is complete only when:

- Stages 58-62 or their renumbered equivalents are registered and sampleable.
- New obligations/oracles have positive and negative tests.
- Every new generator has focused tests that exercise real semantic contracts, not only output shape.
- C3/C4 metadata is honest and fail-closed.
- The acceptance gates above are run and reported.
- Example traces are provided for human review.
- Any skipped Lean/C4 work is explicitly named as unverified, not implied complete.
