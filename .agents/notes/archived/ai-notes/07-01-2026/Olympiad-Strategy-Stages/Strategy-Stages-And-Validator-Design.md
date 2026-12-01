# Olympiad Strategy Stages and Validator Design

Date: 2026-07-01

## Current State

Stages 9-11 now have a canonical geometry trace surface:

- Questions carry natural-language spin.
- Traces use stable proof-state DSL lines plus symbolic equations.
- Difficulty is fixed at `1.0`.
- The first geometry validator slice exists in `src/olympiad_data/traces/geometry.py`.

The validator is intentionally bounded. It is not Lean, Z3, or full theorem proving. It checks that the DSL surface is structurally honest and recomputes selected numeric invariants for current generated traces.

Verified after audit:

- `PYTHONPATH=src pytest -q tests/traces/test_geometry_validator.py` -> `51 passed`
- `PYTHONPATH=src pytest -q tests/generators/test_stage9_10_11_geometry_strategy.py tests/traces/test_geometry_validator.py` -> `56 passed`
- `PYTHONPATH=src pytest -q tests/generators` -> `189 passed`
- `PYTHONPATH=src pytest -q tests/curriculum/test_stage_migration.py tests/runs` -> `266 passed`
- Explicit validator sweep over all active Stage 9-11 generators -> `checked=640 failures=0`

The validator exposed two real Stage 11 trace defects during review:

- `reflection_rotation_11_6` lacked a `use:` theorem/action line.
- `ptolemy_cyclic_11_8` emitted `fact:` before `goal:` and `use:`.

Both were corrected before accepting the validator.

## Guiding Decision

Do not jump straight to Lean or Z3 for all traces.

The right order is:

1. Keep the training trace DSL optimized for model SNR.
2. Add lightweight validators for local lies and formatting drift.
3. Add symbolic/numeric checkers where cheap.
4. Use Z3/Lean later for selected high-value formal leaves and proof skeletons.

This avoids letting formal syntax dominate the trace language before the model has learned the intended proof moves.

## Build-Time Sub-Substage Rule

The stage and substage lists below are a planning scaffold, not a prohibition
against finer curriculum steps.

During implementation, the builder may introduce sub-substages such as
`12.1.1`, `12.1.2`, `13.4.1`, etc. when a concept transition is too steep for
one generator family. This is expected for olympiad strategy work, where the
same named topic often contains several distinct cognitive moves.

These sub-substages do not need to be completely known at planning time. They
may be determined during the build after sampling traces, reviewing edge-case
coverage, and checking whether the transition between concepts is smooth enough
for training. If a planned substage produces traces with a hidden intermediate
skill, the correct move is to split it and register the split, not to hide the
jump inside a longer trace.

Use sub-substages when any of these are true:

- The trace needs a new DSL move before the main tactic is learnable.
- The same theorem/tactic has a recognition-only phase and an execution phase.
- A numeric edge case changes the reasoning pattern, not just the arithmetic.
- A later variant introduces branches, signs, equality cases, or degeneracy.
- The generated traces differ enough that one substage would hide multiple
  skills under one label.

Do not use sub-substages merely to organize files. They should represent a real
learning transition.

Every build-time sub-substage must be fully registered and verified:

- Add a `SubStageConfig`.
- Add it to the relevant run YAML.
- Register exactly one generator unless there is a deliberate reason not to.
- Add generator tests for trace shape, problem type reachability, rendered spin,
  and no trace slots.
- Add diversity and edge-case checks.
- Include it in render/validator sweeps.

Examples:

```text
12.1 Hidden Factorization
12.1.1 recognize common factor / grouping
12.1.2 recognize difference of squares
12.1.3 recognize symmetric factorization
12.1.4 execute hidden factorization with parameter boundary

13.5 Equality Case Tracking
13.5.1 identify equality condition
13.5.2 verify equality is attainable
13.5.3 prove bound and equality together

15.4 Recurrence State Selection
15.4.1 choose state variables
15.4.2 derive transition
15.4.3 verify initial/boundary states
```

The overnight build instruction should explicitly authorize these build-time
splits. The final audit should report any sub-substages created and why they
were necessary.

The final audit must also report where no split was made after inspection. This
prevents "flat because planned flat" from becoming silent curriculum debt.

## Stage 12: Algebraic Strategy II

Purpose: teach the model to choose the transformation that unlocks the problem.

Substages:

- `12.1` Hidden factorization
- `12.2` Substitution choice
- `12.3` Vieta transforms
- `12.4` Symmetric expressions
- `12.5` Parameter and discriminant cases
- `12.6` Rationalization and conjugates
- `12.7` Polynomial root constraints
- `12.8` Identity construction

Trace DSL additions:

```text
given:
goal:
recognize:
choose_substitution:
rewrite:
factor:
case:
check:
```

SNR foot-guns:

- Do not emit magic factorization. The trace must expose the recognition cue before the factorization.
- Do not reverse-order numbers for AR convenience if it weakens later generalization.
- Parameter cases must show the branch condition before solving the branch.
- Include zero and magnitude-border cases: `0`, `1`, `-1`, `99/100`, `100/99`, `999`, `1,000`.

Validator direction:

- Parse factored forms with SymPy or a local polynomial helper.
- Check substitution equivalence.
- Check discriminant branch boundaries.

## Stage 13: Inequalities and Bounding

Purpose: teach sufficient bounds, equality cases, and when exact solving is unnecessary.

Substages:

- `13.1` AM-GM direct
- `13.2` Cauchy / Engel form
- `13.3` Rearrangement and ordering
- `13.4` Bounding by monotonicity
- `13.5` Equality case tracking
- `13.6` Symmetric reductions
- `13.7` Interval splitting
- `13.8` Prove-min/prove-max traces

Trace DSL additions:

```text
given:
goal:
sufficient_to_show:
bound:
equality_case:
reduce_to:
check_endpoint:
conclude:
```

SNR foot-guns:

- Avoid training "throw AM-GM at everything." Include examples where AM-GM is not the selected move.
- Equality cases must be explicit, not an afterthought.
- Bounds must state what they are sufficient for.
- Interval splits must show why the split point matters.

Validator direction:

- Check equality-case substitution.
- Check endpoint arithmetic.
- Use SymPy for simple inequality reductions when exact rational arithmetic is enough.

## Stage 14: Functional Equations

Purpose: teach substitution strategy and global property extraction.

Substages:

- `14.1` Plug identity values
- `14.2` Compare two substitutions
- `14.3` Injective/surjective recognition
- `14.4` Parity/additivity/multiplicativity
- `14.5` Cauchy-style constrained domains
- `14.6` Finite-domain function tables
- `14.7` Branch constraints
- `14.8` Prove uniqueness

Trace DSL additions:

```text
given:
goal:
set:
substitute:
compare:
derive_property:
branch:
verify_solution:
```

SNR foot-guns:

- Do not use `x=0` or `y=0` as a magic move. Say what term it kills or what invariant it reveals.
- Domain restrictions must be visible in the trace.
- Branch proofs must verify every branch.
- If a solution family is proposed, verify it back into the original equation.

Validator direction:

- Evaluate candidate functions on sampled finite domains.
- Check special substitutions against the original equation.
- Detect missing verification of proposed solution families.

## Stage 15: Combinatorics Strategy

Purpose: teach representation choice, not just formula recall.

Substages:

- `15.1` Complement counting
- `15.2` Double counting
- `15.3` Bijections
- `15.4` Recurrence state selection
- `15.5` Invariants
- `15.6` Extremal principle
- `15.7` Pigeonhole
- `15.8` Graph interpretation
- `15.9` Inclusion-exclusion with overcount audit

Trace DSL additions:

```text
given:
goal:
model_as:
count_total:
subtract_bad:
bijection:
invariant:
recurrence_state:
check_overcount:
```

SNR foot-guns:

- Do not say "use stars and bars" without mapping objects to bins and separators.
- Inclusion-exclusion must show the overcount audit.
- Recurrences must define the state before writing the recurrence.
- Invariant traces must state what operation preserves the invariant.

Validator direction:

- Check small finite cases by brute force.
- Check recurrence values against enumerated small cases.
- Check inclusion-exclusion terms for sign and coverage on small universes.

## Stage 16: Advanced Number Theory Strategy

Purpose: lift Stage 8 number theory from substrate to olympiad strategy.

Substages:

- `16.1` Modular obstruction
- `16.2` Valuation lifting
- `16.3` Order modulo `n`
- `16.4` Infinite descent
- `16.5` Vieta jumping
- `16.6` GCD normalization
- `16.7` CRT construction
- `16.8` Bounding integer solutions

Trace DSL additions:

```text
given:
goal:
choose_modulus:
normalize:
valuation:
descent_step:
jump:
construct:
check:
```

SNR foot-guns:

- Modulus choice must be explained by residue collapse, parity, square classes, or divisibility pressure.
- Descent traces must exhibit a smaller positive solution.
- Vieta jumping must show the second root and positivity/integrality checks.
- CRT construction must verify each congruence.

Validator direction:

- Brute-force modular residues.
- Check gcd normalization.
- Check CRT outputs.
- Check descent decreases the selected measure.

## Stage 17: Mixed Strategy Recognition

Purpose: teach first-move selection across domains.

Substages:

- `17.1` Algebra vs inequality
- `17.2` Geometry vs algebraization
- `17.3` Counting vs recurrence
- `17.4` Number theory vs bounding
- `17.5` Invariant recognition
- `17.6` Substitution recognition
- `17.7` Theorem recognition mixed review

Trace DSL additions:

```text
given:
goal:
signals:
reject:
choose_strategy:
first_move:
check_fit:
```

SNR foot-guns:

- These traces should often be short. The goal is strategy recognition, not full execution.
- Include near-miss distractors so the model learns why a strategy is rejected.
- Do not let classification labels replace mathematical cues.

Validator direction:

- Mostly structural at first.
- Check that every `reject:` line has a mathematical reason.
- Check selected strategy is in the known strategy catalog.

## Stage 18: Formalization Bridge

Purpose: prepare for Lean/Z3/validator-backed traces without making every training trace formal.

Substages:

- `18.1` Claim extraction
- `18.2` Lemma dependency graph
- `18.3` Givens/goal normalization
- `18.4` Algebra leaf verification
- `18.5` Geometry leaf verification
- `18.6` Contradiction skeletons
- `18.7` Case-proof skeletons
- `18.8` Final proof assembly

Trace DSL additions:

```text
given:
goal:
claim:
lemma:
depends_on:
prove_leaf:
verified_by:
assemble:
```

SNR foot-guns:

- Formalization bridge traces should not become verbose natural-language proofs.
- Leaf verification should be explicit about which checker owns the leaf.
- Dependency graphs must not contain orphan claims.
- Case splits must show coverage and disjointness when relevant.

Validator direction:

- Validate dependency graph shape.
- Validate every `depends_on:` target exists.
- Use local symbolic validators first.
- Add Z3 for algebra/inequality leaves where encoding is cheap.
- Add Lean only for curated proof skeletons with stable formal statements.

## Stage 19: AIME / Olympiad Mixed Assembly

Purpose: assemble the strategy substrate into full mixed-problem solving.

Substages:

- `19.1` AIME algebra
- `19.2` AIME number theory
- `19.3` AIME geometry
- `19.4` AIME combinatorics
- `19.5` Mixed two-domain problems
- `19.6` Proof-style olympiad algebra
- `19.7` Proof-style olympiad number theory
- `19.8` Proof-style olympiad combinatorics
- `19.9` Proof-style olympiad geometry

Trace DSL additions:

```text
given:
goal:
strategy:
subgoal:
lemma:
execute:
check:
answer:
```

SNR foot-guns:

- Do not jump to Stage 19 immediately after geometry. The model needs strategy substrates first.
- Mixed traces should identify domain handoff points explicitly.
- Long traces should be high-SNR, not verbose.

## Implementation Order

Recommended order:

1. Land and keep expanding the geometry validator.
2. Implement Stage 12 Algebraic Strategy II.
3. Implement Stage 13 Inequalities.
4. Implement Stage 14 Functional Equations.
5. Implement Stage 15 Combinatorics Strategy.
6. Reassess training behavior before Stage 16.
7. Add Stage 18 formalization bridge before leaning hard on Lean/Z3.
8. Move AIME mixed assembly to Stage 19.

## Validator Roadmap

Immediate:

- Keep `verify_geometry_trace()` as the shape contract for Stage 9-11 traces.
- Add explicit tests for every active geometry generator.
- Keep warnings for structural-only theorem checks.

Near term:

- Add numeric checkers for Ptolemy, Stewart, shoelace, inversion, homothety, and coordinate transforms.
- Add shared DSL helpers so new stages can reuse validation patterns.
- Add trace sweeps to CI-style generator tests.

Medium term:

- Add a small symbolic arithmetic layer for rational/radical equality.
- Use SymPy where it removes real complexity.
- Use brute force for finite combinatorics and modular number theory checks.

Later:

- Use Z3 for bounded algebra/inequality leaves.
- Use Lean for curated formal proof skeletons and stable theorem statements.
- Do not let formal backends dictate the training trace surface prematurely.

## Implementation Status: Stage 12-19 Slice

Current worktree now contains a real implementation slice for the
post-geometry strategy roadmap through the mixed assembly layer.

Implemented:

- Stage 12 `Algebraic Strategy II`
  - `12.1` hidden factorization
  - `12.2` substitution choice
  - `12.3` Vieta transforms
  - `12.4` symmetric expressions
  - `12.5` parameter cases
  - `12.6` rationalization and conjugates
  - `12.7` polynomial root constraints
  - `12.8` identity construction
- Stage 13 `Inequalities and Bounding`
  - `13.1` AM-GM direct
  - `13.2` Cauchy / Engel form
  - `13.3` rearrangement and ordering
  - `13.4` monotonic bounds
  - `13.5` equality case tracking
  - `13.6` symmetric reductions
  - `13.7` interval splitting
  - `13.8` prove-min/prove-max traces
- Stage 14 `Functional Equations`
  - `14.1` plug identity values
  - `14.2` compare substitutions
  - `14.3` injective/surjective recognition
  - `14.4` parity/additivity
  - `14.5` constrained Cauchy domains
  - `14.6` finite-domain function tables
  - `14.7` branch constraints
  - `14.8` prove uniqueness
- Stage 15 `Combinatorics Strategy`
  - `15.1` complement counting
  - `15.2` double counting
  - `15.3` bijections
  - `15.4` recurrence state selection
  - `15.5` invariants
  - `15.6` extremal principle
  - `15.7` pigeonhole
  - `15.8` graph interpretation
  - `15.9` inclusion-exclusion overcount audit
- Stage 16 `Advanced Number Theory Strategy`
  - `16.1` modular obstruction
  - `16.2` valuation lifting
  - `16.3` order modulo n
  - `16.4` infinite descent
  - `16.5` Vieta jumping
  - `16.6` gcd normalization
  - `16.7` CRT construction
  - `16.8` bounding integer solutions
- Stage 17 `Mixed Strategy Recognition`
  - `17.1` algebra vs inequality
  - `17.2` geometry vs algebraization
  - `17.3` counting vs recurrence
  - `17.4` number theory vs bounding
  - `17.5` invariant recognition
  - `17.6` substitution recognition
  - `17.7` theorem recognition mixed review
- Stage 18 `Formalization Bridge`
  - `18.1` claim extraction
  - `18.2` lemma dependency graph
  - `18.3` givens/goal normalization
  - `18.4` algebra leaf verification
  - `18.5` geometry leaf verification
  - `18.6` contradiction skeletons
  - `18.7` case-proof skeletons
  - `18.8` final proof assembly
- Stage 19 `AIME / Olympiad Mixed Assembly`
  - `19.1` AIME algebra
  - `19.2` AIME number theory
  - `19.3` AIME geometry
  - `19.4` AIME combinatorics
  - `19.5` mixed two-domain problems
  - `19.6` proof-style olympiad algebra
  - `19.7` proof-style olympiad number theory
  - `19.8` proof-style olympiad combinatorics
  - `19.9` proof-style olympiad geometry

Stage 19 trace strategy names deliberately remain generic:

- `solution_assembly`
- `domain_handoff`
- `proof_assembly`

Do not put curriculum labels such as `aime_algebra`,
`proof_olympiad_geometry`, or `mixed_two_domain` in trace `strategy=` fields.
Those names belong in generator names, run configs, tests, and metadata, not in
the training trace surface.

Implementation files:

- `src/olympiad_data/generators/algebra/strategy_advanced.py`
- `src/olympiad_data/generators/algebra/inequality_strategy.py`
- `src/olympiad_data/generators/algebra/functional_equation_strategy.py`
- `src/olympiad_data/generators/combinatorics/strategy.py`
- `src/olympiad_data/generators/number_theory/advanced_strategy.py`
- `src/olympiad_data/generators/strategy_recognition.py`
- `src/olympiad_data/generators/formalization_bridge.py`
- `src/olympiad_data/generators/mixed_assembly.py`
- `src/olympiad_data/traces/strategy.py`
- `configs/runs/stage12_full.yaml`
- `configs/runs/stage13_full.yaml`
- `configs/runs/stage14_full.yaml`
- `configs/runs/stage15_full.yaml`
- `configs/runs/stage16_full.yaml`
- `configs/runs/stage17_full.yaml`
- `configs/runs/stage18_full.yaml`
- `configs/runs/stage19_full.yaml`

Verification run in this worktree:

- `PYTHONPATH=src pytest -q tests/traces/test_strategy_validator.py tests/generators/test_stage19_mixed_assembly.py`
  -> `12 passed, 2 warnings`
- `PYTHONPATH=src pytest -q tests/generators`
  -> `240 passed, 4 warnings`
- `PYTHONPATH=src pytest -q tests/curriculum/test_stage_migration.py tests/runs`
  -> `266 passed, 2 warnings`
- Explicit Stage 12-19 render/validator sweep, including a Stage 19 guard that
  rejects curriculum-label strategy leakage
  -> `generated=9750 failures=0 strategies=65 problem_types=82 questions=5164`
- `PYTHONPATH=src python -m compileall -q ...`
  -> exit code `0`
- `git diff --check`
  -> exit code `0`

Full-suite caveat:

- Current full-suite run:
  `PYTHONPATH=src pytest -q`
  -> `22 failed, 869 passed, 5 skipped, 232 warnings`
- The failures are outside the new Stage 12-19 trace surface and include
  standalone answer-token weighting, curriculum/dynamic-padding/training-state
  assumptions, memory args, old golden contracts, shape coverage, and spectral
  metric tests. Do not report the whole repo as green until these are addressed
  or intentionally excluded.

Remaining roadmap:

- Sub-substages were inspected but not introduced for Stages 16-19 in this
  implementation slice. The generated traces stayed within one clean move per
  substage after edge-case sampling and validator sweeps.
- The next quality step is trace review with sampled examples during training,
  not adding more Stage 12-19 taxonomy.
