# Difficulty Freeze and Solver Tooling Refactor Spec

Date: 2026-06-30
Status: design spec, not implemented

## Summary

`difficulty` is deprecated as a curriculum concept. The project should treat
generation difficulty as always `1.0`, preserve the argument only for backward
compatibility, and move all real curriculum control into explicit stage IDs,
substage IDs, trace contracts, shape matrices, and verifier policies.

Do not try to delete difficulty everywhere in one pass. It is wired into run
configs, schedulers, samplers, shard generation, generator signatures, tests,
goldens, and documentation. The safe refactor is to freeze and quarantine it.

The same refactor should create the seam for SymPy, Z3, and later Lean to verify
or synthesize traces without ever exposing solver-native traces to training.

## Non-Negotiables

1. All new generated `Problem.difficulty` values must be `1.0`.
2. All active generation call sites must pass `difficulty=1.0` or omit it after
   the default is changed to `1.0`.
3. Non-`1.0` difficulty in legacy config should not silently change generated
   complexity. It should be ignored, normalized, or warned about at load time.
4. Stage/substage config is the curriculum. Difficulty is not curriculum.
5. Solver tooling may certify, constrain, or synthesize traces, but training
   data must use our high-SNR trace DSL.

## Why Freeze Instead of Remove

Difficulty appears in:

- generator signatures: `generate(..., difficulty=0.5, ...)`;
- `Problem` metadata;
- run schema fields: `default_difficulty`, per-stage `difficulty`,
  `difficulty_schedule`;
- `DifficultyScheduler`;
- samplers and shard warmup;
- tests and golden metadata;
- documentation and CLI examples.

Deleting it all at once would churn unrelated surfaces and create avoidable
regressions. Freezing it makes the behavior principled immediately while leaving
mechanical cleanup for later.

## Target Architecture

### Generation API

Keep the public signature initially:

```python
generate(problem_type=None, difficulty=1.0, *, max_digits=None, min_digits=None, _rng=None)
```

But semantically:

- `difficulty` is ignored or normalized to `1.0`;
- stage/substage determines the problem family and parameter range;
- trace policy determines how much reasoning is exposed;
- verifier policy determines which generated samples are accepted.

Longer term, introduce an explicit generation context:

```python
GenerationContext(
    stage_id="5.3.1",
    rng=random.Random(seed),
    trace_policy="stage5_v1",
    verifier_policy="sympy_numeric_equation_v1",
)
```

The context replaces hidden implicit controls. `difficulty` remains only as a
compatibility shim until every generator accepts context.

### Trace Tooling Layer

Add a new package:

```text
src/olympiad_data/traces/
  __init__.py
  dsl.py
  policies.py
  verifier.py
  render.py
  tools/
    __init__.py
    sympy_backend.py
    z3_backend.py
    lean_backend.py
```

Responsibilities:

- `dsl.py`: canonical trace operation labels and typed trace steps;
- `policies.py`: stage-specific trace contracts, starting with Stage 5;
- `verifier.py`: common verifier interface and result objects;
- `render.py`: convert verified trace objects into `ReasoningStep`;
- `sympy_backend.py`: expression equivalence, simplification, substitution,
  equation checks;
- `z3_backend.py`: finite/domain constraints, counterexamples, inequalities,
  branch/case validity;
- `lean_backend.py`: later proof template verification, theorem-backed traces,
  induction, number theory lemmas.

The solver backends are helpers. They are not the trace format.

## Refactor Phases

### Phase 0: Baseline Audit

Goal: record the current state before changing behavior.

Actions:

- list all active generation call sites that pass difficulty;
- list all run configs with `default_difficulty` or stage `difficulty`;
- sample every generator at `difficulty=1.0`;
- compare failures against existing known failures;
- record which tests currently assume non-`1.0`.

Acceptance gate:

- produce a read-only audit note with exact commands and outputs.

### Phase 1: Canonical Constant

Goal: create one source of truth.

Add a constant:

```python
DEFAULT_GENERATION_DIFFICULTY = 1.0
DEPRECATED_DIFFICULTY = 1.0
```

Possible location:

```text
src/olympiad_data/core/generation.py
```

or, if we want to keep it closer to generator code:

```text
src/olympiad_data/generators/constants.py
```

Acceptance gate:

- no generator default should remain `difficulty=0.5` after the phase;
- no active sampler default should remain `difficulty=0.5`;
- tests that intentionally pass non-`1.0` should be marked compatibility tests.

### Phase 2: Normalize Active Call Sites

Goal: all runtime generation uses `1.0`.

Change active paths:

- `src/train_olympiad.py`;
- `src/training/curriculum/system.py`;
- `src/olympiad_data/curriculum/sampler.py`;
- `src/olympiad_data/curriculum/mixer.py`;
- `src/olympiad_data/datasets/shard_manager.py`;
- `src/olympiad_data/datasets/curriculum_sampler.py`;
- `src/olympiad_data/datasets/synthetic.py`;
- tests and scripts that are intended to represent current behavior.

Policy:

- runtime should call generators with `difficulty=1.0`;
- if a config contains non-`1.0`, runtime logs or records a normalization note;
- generation output metadata should say `difficulty=1.0`.

Acceptance gate:

- `rg "difficulty=0\\.5|difficulty: 0\\.|default_difficulty: 0\\."` has no
  active runtime/config hits except archived examples, docs, or compatibility
  tests;
- a smoke script confirms every registered generator can be called at
  `difficulty=1.0`.

### Phase 3: Quarantine Run Scheduler

Goal: stop difficulty scheduling from influencing training while preserving old
objects until they can be deleted cleanly.

Current relevant surfaces:

- `DifficultyScheduler`;
- `get_difficulty_at_progress`;
- `StageContext.get_difficulty`;
- `StageSpec.difficulty`;
- `StageSpec.difficulty_schedule`;
- `RunConfig.default_difficulty`.

Policy:

- `StageContext.get_difficulty(step)` always returns `1.0`;
- `difficulty_schedule` is accepted but ignored with a deprecation warning;
- `RunConfig.get_stage_difficulty(stage_id)` returns `1.0`;
- schema can still parse old fields to avoid breaking old YAML.

Acceptance gate:

- scheduler tests are changed from behavior-contract tests to deprecation or
  compatibility tests;
- no training code makes branching decisions from difficulty.

### Phase 4: Generator Internal Cleanup

Goal: remove actual parameter dependence on difficulty.

For each generator:

- replace difficulty-tier selection with explicit stage/substage shapes;
- remove difficulty branches or make them select the final/full tier only;
- keep signature compatibility;
- set `Problem.difficulty=1.0`.

Do this by domain, not globally:

1. Stage 5 algebra generators;
2. Stage 2/4 verified paths only after golden expectations are understood;
3. Stage 6 algebra;
4. Stage 7+ domains.

Acceptance gate per domain:

- per-generator smoke at `1.0` passes;
- mathematical verifier passes for generated samples;
- golden tests either pass or are intentionally regenerated after contract
  approval;
- no new placeholder traces.

### Phase 5: Stage 5 Trace DSL and SymPy Verifier

Goal: make Stage 5 trace quality machine-checkable before training.

Implement:

- typed trace steps with canonical operation labels;
- Stage 5 trace policy from `TRACE_CONTRACT.md`;
- SymPy verifier for:
  - expression substitution,
  - equation equivalence,
  - solve result,
  - check/check_symbolic lines.

Acceptance gate:

- every Stage 5 substage emits only approved operation labels;
- every Stage 5 solve trace includes `check` or `check_symbolic`;
- verifier rejects at least one intentionally broken trace per operation family;
- verifier accepts current-good examples.

### Phase 6: Z3 Backend

Goal: add constraint/counterexample checking where SymPy is weak or too
permissive.

Initial Z3 use cases:

- ensure denominators are nonzero;
- ensure generated branches are satisfiable;
- verify inequalities over integer domains;
- find counterexamples to invalid symbolic transformations;
- validate piecewise/domain cases;
- constrain generated parameters to avoid degenerate or ambiguous problems.

Do not use Z3 to produce training traces directly.

Acceptance gate:

- Z3-backed checks can reject invalid denominator/domain/case examples;
- Z3 is optional at import time or clearly listed as a dev/data-generation
  dependency;
- generation fails loudly if a requested verifier backend is unavailable.

### Phase 7: Lean Backend

Goal: prepare for proof-heavy olympiad traces, not Stage 5 arithmetic algebra.

Lean should enter when we have:

- induction templates;
- divisibility lemmas;
- modular arithmetic lemmas;
- inequality proof templates;
- synthetic proof skeletons where formal theorem checks matter.

Initial design:

- Lean backend verifies small theorem templates offline;
- generated training traces use our tactic labels, not Lean proof terms;
- Lean source files live outside hot training paths;
- dependency detection is explicit.

Acceptance gate:

- one toy theorem-backed template compiles;
- the compiled result maps to a high-SNR trace DSL example;
- failure to compile blocks dataset generation for that template.

## Dependency Policy

Immediate:

- Add `sympy` for Stage 5 verifier work.

Near term:

- Add `z3-solver` for data-generation/dev verification.

Later:

- Add Lean through the system toolchain, not as a Python runtime dependency.
  Verify the current `elan`/`lake` workflow at implementation time.

Dependency grouping should distinguish runtime training from data-generation
verification. Training should not import Z3 or Lean unless explicitly requested.

## Test Plan

No GPU required.

Core checks:

```bash
PYTHONPATH=src pytest tests/generators -q
PYTHONPATH=src pytest tests/runs -q
PYTHONPATH=src python scripts/verify_stage5_traces.py --samples 100 --difficulty 1.0
```

New tests to add:

- `tests/traces/test_stage5_policy.py`
- `tests/traces/test_sympy_verifier.py`
- `tests/traces/test_difficulty_freeze.py`
- `tests/runs/test_difficulty_deprecated.py`

Test cases:

- non-`1.0` difficulty inputs normalize to `1.0`;
- current runtime call sites generate `Problem.difficulty == 1.0`;
- Stage 5 equation traces include checks;
- broken equation transformation is rejected;
- invalid denominator case is rejected by Z3 when backend is enabled;
- missing optional solver backend raises an explicit error.

## Migration Rules

Do not rewrite old goldens until the trace contract is accepted.

Do not remove run-schema fields yet. Parse them, normalize them, and make the
runtime behavior `1.0`.

Do not train on any Stage 5 trace changes until:

- Stage 5 verifier exists;
- Stage 5 trace policy tests pass;
- a small generated sample set is manually inspected;
- The maintainer approves the trace grammar.

## Open Questions

1. Should `difficulty` stay in `Problem` metadata as always `1.0`, or be replaced
   later by `generation_contract_version`?
2. Should verifier failures be retryable during generation, or should they fail
   immediately in early development?
3. Should Stage 5 trace policy be strict per substage or shared across all
   algebra equation stages?
4. Should NLP variants be controlled by a new `language_surface_level` field
   rather than overloaded into stage IDs?
5. Should solver-backed generation happen online during shard generation, or
   offline into a checked fixture corpus?

## Recommended First Implementation Slice

Smallest useful non-training slice:

1. Add canonical difficulty constant.
2. Change active Stage 5 sampling scripts/tests to use `1.0`.
3. Add `src/olympiad_data/traces/dsl.py`.
4. Add a SymPy verifier for one equation family: `ax+b=c`.
5. Convert one Stage 5 generator family (`5.3.1`/`5.3.2`) to emit check lines
   through the trace DSL.
6. Add tests that prove:
   - non-`1.0` difficulty is ignored;
   - verifier accepts a valid trace;
   - verifier rejects a wrong move;
   - generated `Problem.difficulty` is `1.0`.

This gives us a real executable slice without touching GPU training.
