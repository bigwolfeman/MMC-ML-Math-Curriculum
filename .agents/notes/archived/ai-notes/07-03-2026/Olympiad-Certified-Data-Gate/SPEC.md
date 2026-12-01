# Olympiad Certified Data Gate

Date: 2026-07-03
Status: build-ready design for the next implementation pass.

## Position

The late olympiad stages must not be treated as trainable truth data just
because their traces are high-SNR and DSL-valid. Shape-valid data can still be
mathematically false, and false math traces are poisoned data.

The next implementation should add a fail-closed certification layer between
problem generation and tokenization:

```text
generator -> Problem -> certification -> CertifiedProblem -> spinner/formatter/tokenizer
```

The model still sees compact trace DSL. Z3, brute force, SymPy, and Lean are
offline generation-time certifiers, not training-time tutors and not trace
authors.

## Non-Negotiable Rules

1. No late-stage generated sample enters training without a certification
   report.
2. Structural trace validation is never sufficient for Stages 20-24.
3. `unknown`, `unavailable`, and `error` verifier statuses are not success.
4. Failed generation/certification must fail closed. No padding-only sample, no
   empty trace, no fallback "ok" answer.
5. Every accepted sample must record exactly what was checked, by which backend,
   and at what certification level.
6. No solver transcript goes into the training trace unless explicitly designed
   as a future formal-language stage. Current training traces stay compact.
7. If a generator family cannot be certified yet, quarantine it instead of
   weakening the gate.

## Certification Levels

Use a small explicit lattice. Higher levels imply lower levels only where the
certificate report says the relevant checks actually ran.

```text
C0 shape_valid
   Trace DSL parses and passes structural validation.
   Not trainable for new olympiad stages.

C1 answer_oracle
   Final answer and local branches are checked by an independent oracle:
   Python arithmetic, SymPy, brute force, finite table, exact rational math, or
   Z3 side-condition checks.

C2 proof_leaf
   Each mathematical leaf in the trace has a verifier obligation and every
   required obligation is verified or intentionally refuted when the trace is a
   rejection proof.

C3 proof_assembly
   Dependency graph is checked, all referenced leaves are certified, branch
   coverage is certified, and assembly does not omit required lemmas.

C4 kernel_checked
   A Lean or equivalent kernel accepts a formal statement/proof corresponding
   to the generated problem or proof leaf.
```

### Training Policy

Initial policy should be conservative:

```text
Stage 0-4:   legacy allowed; existing tested substrate.
Stage 5-11:  require C0 plus current per-stage validator tests; upgrade over time.
Stage 12-16: require C1 for numeric/algebraic leaves, C2 for proof-like leaves.
Stage 17-19: require C2 for formalization/proof assembly families.
Stage 20-24: require C2 minimum; require C3 for assembly/capstone families.
Lean families: require C4 once they are declared Lean-backed.
```

Until those gates are implemented, Stages 20-24 should be considered
quarantined for truth-training. They are generator/spec substrates, not
certified data.

## Core Data Model

Add a certification module:

```text
src/olympiad_data/certification/
  __init__.py
  levels.py
  report.py
  obligations.py
  policy.py
  certifier.py
  registry.py
  errors.py
```

### Levels

```python
class CertificationLevel(StrEnum):
    C0_SHAPE_VALID = "C0_shape_valid"
    C1_ANSWER_ORACLE = "C1_answer_oracle"
    C2_PROOF_LEAF = "C2_proof_leaf"
    C3_PROOF_ASSEMBLY = "C3_proof_assembly"
    C4_KERNEL_CHECKED = "C4_kernel_checked"
```

### Report Types

```python
@dataclass(frozen=True, slots=True)
class CertificationCheck:
    id: str
    backend: str
    kind: str
    status: VerificationStatus
    message: str
    details: tuple[str, ...] = ()
    elapsed_ms: float | None = None


@dataclass(frozen=True, slots=True)
class CertificationReport:
    problem_type: str
    stage: int | str
    required_level: CertificationLevel
    achieved_level: CertificationLevel
    accepted: bool
    checks: tuple[CertificationCheck, ...]
    trace_report: StrategyTraceValidationReport | None = None
    policy_name: str = "default"
    certifier_version: str = "v1"

    def raise_for_rejection(self) -> None:
        ...


@dataclass(frozen=True, slots=True)
class CertifiedProblem:
    problem: Problem
    report: CertificationReport
```

Do not mutate the existing frozen `Problem` dataclass during the first pass.
Wrapping avoids a broad compatibility edit.

## Fail-Closed Integration Points

### Generator Certification Function

Add:

```python
def certify_problem(
    problem: Problem,
    *,
    required_level: CertificationLevel | None = None,
    policy: CertificationPolicy | None = None,
) -> CertifiedProblem:
    ...
```

Behavior:

- Runs `verify_strategy_trace(problem.steps)` for C0.
- Dispatches problem-specific oracle checks by `problem.problem_type`.
- Dispatches domain/stage checks from the stage policy.
- Returns `CertifiedProblem` only when `accepted=True`.
- Raises `CertificationError` otherwise.

### Curriculum Sampler

Current risk surface:

```text
src/olympiad_data/curriculum/sampler.py
```

`_generate_problem(...)` currently catches exceptions and returns `None`.
That is acceptable for exploratory generation, but not for certified training.

Add a mode:

```python
certification_required: bool = False
min_certification_level: CertificationLevel | None = None
```

When `certification_required=True`:

- Generate problem.
- Certify problem.
- Return only the wrapped or underlying certified problem.
- Do not fallback to adjacent stages after a certification failure unless the
  fallback stage independently satisfies its own policy.
- Surface certification failures with stage/problem_type context.

### Shard Manager

Current risk surface:

```text
src/olympiad_data/datasets/shard_manager.py
```

`generate_single_sample(...)` catches exceptions and returns a padding sample
with `problem_type="error"`. That is banned for certified math data.

Add config:

```python
require_certification: bool = False
min_certification_level: str | None = None
certification_manifest: bool = True
quarantine_dir: Path | None = None
```

When certification is required:

- No padding fallback on generation or certification failure.
- Retry with a new seed/generator up to a bounded count.
- If the shard cannot fill with certified samples, raise.
- Persist a per-shard manifest containing certification summaries.
- Optionally write rejected samples and reports to quarantine for debugging.

Manifest shape:

```json
{
  "stage": "24",
  "required_level": "C3_proof_assembly",
  "samples": [
    {
      "index": 0,
      "problem_type": "imo_lite_full_trace_24_15",
      "achieved_level": "C3_proof_assembly",
      "checks": [
        {"backend": "strategy", "kind": "trace_shape", "status": "verified"},
        {"backend": "python", "kind": "dependency_graph", "status": "verified"}
      ]
    }
  ]
}
```

### Synthetic Dataset Entrances

Also inspect and gate:

```text
src/olympiad_data/datasets/synthetic.py
src/olympiad_data/datasets/curriculum_sampler.py
src/olympiad_data/curriculum/mixer.py
```

Any path that can generate and tokenize a `Problem` must either:

- call certification when configured, or
- explicitly reject certified stages with a clear error.

No hidden legacy entrance should be able to bypass the gate.

## Backend Strategy

### Python Exact Oracles

Use these first because they are deterministic, cheap, and easy to mutation
test.

Implement in:

```text
src/olympiad_data/certification/oracles/
  arithmetic.py
  algebra.py
  combinatorics.py
  number_theory.py
  functional_equations.py
  geometry_predicates.py
  proof_graph.py
```

Use exact integer/rational math. Avoid floats unless the problem explicitly
requires numerical approximation and a tolerance is part of the oracle.

Core checks:

- final answer recomputation;
- branch exhaustiveness;
- equality-case attainability;
- denominator and domain exclusions;
- discriminant/root taxonomy;
- finite function table consistency;
- graph feasibility for simple graph claims;
- small-n brute force for combinatorics formulas;
- proof dependency graph integrity.

### SymPy

Use SymPy for:

- polynomial expansion/factor equivalence;
- rational expression equivalence under explicit nonzero assumptions;
- exact solving for small algebraic systems;
- SOS identity expansion checks.

SymPy is not a proof of inequalities over arbitrary domains unless the domain
and transformation are reduced to a checked algebraic certificate.

### Z3

Existing backend:

```text
src/olympiad_data/traces/tools/z3_backend.py
```

Existing obligation kinds:

- `crt_compatibility`
- `simple_graph_degree`
- `modular_branch_exhaustive`
- `finite_function_table_consistency`

Extend with:

- `linear_diophantine_gate`
- `linear_constraint_feasibility`
- `bounded_integer_counterexample`
- `inequality_equality_case`
- `finite_set_partition`
- `small_graph_coloring`

Rules:

- Z3 import remains lazy.
- `UNAVAILABLE` is a real status, never accepted when Z3 is required.
- Timeouts return `UNKNOWN`, never accepted.
- Refutation is accepted only when the trace is explicitly a rejection proof
  and the obligation kind matches the rejection.

### Lean

Lean is for curated theorem leaves and proof assembly, not broad random
generation at first.

Add:

```text
formal/
  lakefile.lean
  lean-toolchain
  Olympiad/
    Basic.lean
    AlgebraLeaves.lean
    NumberTheoryLeaves.lean
    CombinatoricsLeaves.lean
    InequalityLeaves.lean
```

Generated files:

```text
formal/.generated/
```

Add a backend:

```text
src/olympiad_data/traces/tools/lean_backend.py
```

Backend contract:

- detect `lake` and `lean`;
- write generated snippets only under `formal/.generated/`;
- run `lake env lean <file>`;
- capture stderr/stdout;
- return `VERIFIED`, `REFUTED`/`ERROR`, `UNAVAILABLE`, or `UNKNOWN`;
- never swallow failures.

First Lean templates:

- `(a - b)^2 >= 0` over ordered rings already supported by Mathlib;
- `a^2 + b^2 >= 2ab`;
- square residues mod `4`;
- parity branch exhaustiveness;
- simple induction skeletons where generated values are small and statements
  are stable.

Do not start with synthetic Euclidean geometry in Lean. Keep geometry on
predicate/oracle checks until we decide on a geometry formalization path.

## Stage-Specific Certification Plan

### Stage 12 Algebraic Strategy II

Minimum: C1 for computational leaves, C2 for proof leaves.

Required oracles:

- expansion/factor equivalence;
- root candidate substitution;
- denominator exclusion;
- leading-coefficient split;
- repeated-root/discriminant branch coverage.

Mutation tests:

- wrong sign in expansion fails;
- denominator-zero parameter fails;
- missing linear fallback fails;
- stated root that does not substitute to zero fails.

### Stage 13 Inequalities and Bounding

Minimum: C2.

Required oracles:

- positivity/nonnegativity ledger;
- equality candidate satisfies original constraints;
- SOS expansion certificate;
- bounded counterexample search for generated universal claims;
- monotonic interval or convexity precondition check.

Mutation tests:

- equality candidate outside domain fails;
- denominator sign omitted fails;
- lower bound marked attained when only an infimum exists fails.

### Stage 14 Functional Equations

Minimum: C2.

Required oracles:

- domain/codomain legality before substitution;
- finite table consistency for finite-domain samples;
- odd/even/constant constraints such as `f(0)=0` when legally forced;
- substitution dependency graph;
- branch coverage for parameter cases.

Mutation tests:

- preimage chosen before surjectivity fails;
- `f(0)` incorrectly left unconstrained in oddness case fails;
- substitution outside declared domain fails.

### Stage 15 and 20 Combinatorics

Minimum: C1 for numeric counts, C2 for proof leaves, C3 for multi-lemma
assembly.

Required oracles:

- brute force for small `n`;
- recurrence initial values;
- inclusion-exclusion overcount audit;
- graph feasibility and degree bounds;
- Burnside orbit count on small groups;
- Catalan/generating-function coefficient check for small cases.

Mutation tests:

- impossible simple graph degree fails;
- off-by-one derangement count fails;
- missing inclusion-exclusion intersection fails;
- recurrence with wrong initial condition fails.

### Stage 16 and 23 Number Theory

Minimum: C2.

Required oracles:

- CRT compatibility including non-coprime moduli;
- inverse existence iff gcd is one;
- linear Diophantine solvability;
- valuation branch legality, especially `p=2` and `v_p(0)`;
- residue table coverage;
- divisor/sigma/tau formula recomputation for generated factorizations.

Mutation tests:

- incompatible CRT accepted fails;
- inverse used with non-coprime base fails;
- missing `p=2` branch fails;
- wrong divisor count fails.

### Stage 17 Mixed Strategy Recognition

Minimum: C2 for accepted generated labels.

Required oracles:

- selected strategy preconditions are true;
- distractor strategy preconditions are false or lower priority for a concrete
  reason;
- final answer/leaf check matches selected strategy.

Mutation tests:

- distractor with satisfied preconditions but rejected without reason fails;
- selected theorem with false precondition fails.

### Stage 18 Formalization Bridge

Minimum: C2 now, C4 for Lean-backed templates later.

Required oracles:

- typed variable ledger;
- claim extraction references only declared variables;
- dependency graph has no unknown, duplicate, or orphan ids;
- finite/checkable atoms discharge with Python/Z3/Lean where available.

Mutation tests:

- undeclared variable fails;
- omitted dependency fails;
- duplicate lemma id fails.

### Stage 19 and 24 Proof Assembly

Minimum: C3.

Required oracles:

- every lemma has a certified leaf or explicit theorem certificate;
- `depends_on` graph is acyclic;
- `assemble:` references all required lemmas;
- branch coverage is certified;
- no unsupported magic theorem step.

Mutation tests:

- omit a lemma from assembly fails;
- cycle in dependency graph fails;
- branch split without exhaustive certificate fails;
- theorem use without precondition certificate fails.

### Stage 21 Geometry Synthesis II

Minimum: C2 initially.

Required oracles:

- nondegenerate point/line/circle predicates;
- construction witness existence in coordinate samples;
- theorem precondition truth before use;
- numeric conclusion recomputation for coordinate-backed variants;
- tangent/secant/cyclic/parallel predicate consistency.

Initial approach:

- Use coordinate-model generators for certifiable samples.
- Keep synthetic wording in questions, compact predicates in traces.
- Do not claim Lean geometry certification yet.

Mutation tests:

- tangent theorem used on secant configuration fails;
- cyclic theorem used without cyclic predicate fails;
- degenerate triangle accepted fails;
- coordinate conclusion mismatch fails.

## Certification Policy API

Add declarative policy:

```python
@dataclass(frozen=True, slots=True)
class CertificationPolicy:
    name: str
    stage_min_levels: Mapping[str, CertificationLevel]
    problem_type_min_levels: Mapping[str, CertificationLevel]
    required_backends: Mapping[str, tuple[str, ...]]
    allow_uncertified_stages: frozenset[str] = frozenset()
```

Default policy:

```text
legacy_default:
  no hard gate unless configured

olympiad_certified:
  12-16: C1/C2 by problem type
  17-19: C2/C3 by problem type
  20-24: C2 minimum, C3 for assembly
```

Training configs should opt into `olympiad_certified` before any late-stage
training.

## CLI / Audit Tools

Add scripts or module entry points:

```text
python -m olympiad_data.certification.audit --stage 24 --samples 1000 --min C3
python -m olympiad_data.certification.audit --range 12.9:24.15 --samples 100
python -m olympiad_data.certification.mutate --stage 23 --samples 200
```

Audit output:

- accepted count;
- rejected count by reason;
- achieved level histogram;
- backend status histogram;
- slowest obligations;
- first N rejected sample traces;
- JSONL report path.

Acceptance for implementation:

- audit command exits nonzero if any sample below required level is accepted;
- mutation command exits nonzero if an injected false sample passes.

## Tests Required

### Unit Tests

```text
tests/certification/test_levels.py
tests/certification/test_policy.py
tests/certification/test_report.py
tests/certification/test_fail_closed.py
tests/certification/test_stage_policy.py
```

Must prove:

- `UNKNOWN`, `UNAVAILABLE`, and `ERROR` reject when required.
- Stage 20-24 require C2/C3 under `olympiad_certified`.
- rejected reports include actionable backend messages.

### Oracle Tests

```text
tests/certification/oracles/
```

Each oracle family needs true and false fixtures. False fixtures are more
important than happy paths.

### Generator Certification Tests

Add focused tests for representative late substages:

```text
tests/certification/test_stage12_certification.py
tests/certification/test_stage13_certification.py
tests/certification/test_stage14_certification.py
tests/certification/test_stage15_20_certification.py
tests/certification/test_stage16_23_certification.py
tests/certification/test_stage21_certification.py
tests/certification/test_stage24_certification.py
```

Each test should:

- generate at least boundary seeds;
- certify at required level;
- mutate one relevant fact and prove certification rejects.

### Data Path Tests

```text
tests/datasets/test_certified_shard_manager.py
tests/curriculum/test_certified_sampler.py
```

Must prove:

- certified mode never emits `problem_type="error"`;
- certification failure raises;
- fallback stages do not bypass policy;
- manifest is written when enabled;
- tokenized samples correspond only to accepted reports.

## Implementation Order

### Phase 0: Quarantine Switch

Goal: prevent accidental training on uncertified late data immediately.

Tasks:

1. Add certification policy types and stage policy.
2. Add config flags to generation/sharding paths.
3. In certified mode, reject Stages 20-24 unless a certificate is present.
4. Add tests proving fail-closed behavior.

Acceptance:

- Attempting certified shard generation for Stage 24 without certifier support
  fails loudly.
- Legacy non-certified path still works for current experiments.

### Phase 1: C0/C1 Framework

Goal: make certification reports real and persistable.

Tasks:

1. Add `CertifiedProblem`, `CertificationReport`, `CertificationCheck`.
2. Wrap `verify_strategy_trace` as a C0 check.
3. Add exact final-answer oracles for easy numeric families.
4. Add JSONL manifest writer.

Acceptance:

- Stage 16.9 CRT samples can achieve C1/C2 where obligations exist.
- Bad CRT mutation is rejected.

### Phase 2: Domain Oracles

Goal: cover the strongest poison risks before training.

Tasks:

1. Algebra and inequality exact oracles.
2. FE finite table/domain legality oracles.
3. NT CRT/inverse/valuation oracles.
4. Combinatorics small-n brute force and graph oracles.
5. Geometry coordinate predicate oracles.
6. Proof graph assembly oracle.

Acceptance:

- Representative Stage 12-24 generated samples pass required policy or are
  quarantined.
- Each domain has mutation tests that fail for false claims.

### Phase 3: Z3 Expansion

Goal: discharge finite/logical obligations without bloating traces.

Tasks:

1. Add missing Z3 obligation kinds.
2. Add obligation extractors from trace atoms and/or generator metadata.
3. Require Z3 only where policy says it is required.
4. Add timeout handling and unavailable handling tests.

Acceptance:

- Z3-backed obligations verify/refute in tests.
- Missing Z3 does not create false success.

### Phase 4: Lean First Slice

Goal: establish C4 for small curated theorem leaves.

Tasks:

1. Add `formal/` Lean project.
2. Add `lean_backend.py`.
3. Add first theorem templates.
4. Link Stage 18/24 formalization-ready atoms to Lean snippets.

Acceptance:

- `lake env lean formal/Olympiad/Basic.lean` passes where Lean is installed.
- Backend returns `UNAVAILABLE` clearly where Lean is absent.
- No generated Lean failure is hidden.

### Phase 5: Training Gate Enablement

Goal: make certified late-stage data trainable.

Tasks:

1. Turn on `olympiad_certified` in the intended data-generation config.
2. Generate audit reports for target stages.
3. Review acceptance/rejection histograms.
4. Only then run training.

Acceptance:

- Every late-stage shard has a certification manifest.
- No C0-only Stage 20-24 sample is tokenized.
- Rejected samples are auditable.

## Build-Time Metadata Requirement

The current `Problem` fields are sometimes too lossy for independent
certification. Generators should gradually add structured metadata without
putting it in traces.

Preferred path:

- Keep `Problem` frozen unchanged for Phase 0.
- Add optional `certification_data` via sidecar registry keyed by problem id if
  a broad dataclass change is risky.
- Longer term, add a `metadata: Mapping[str, object]` field to `Problem` only
  after auditing all constructors.

Metadata examples:

```python
{
    "variables": {"a": 60, "b": 17},
    "constraints": ["a > 0", "b > 0"],
    "expected_answer": "assembled",
    "obligations": [
        {"kind": "crt_compatibility", "congruences": [(2, 6), (8, 9)]}
    ],
}
```

Do not parse all math back out of English question templates when the generator
already knows the source values.

## Open Questions For the maintainer

1. For Stage 12-19, should uncertified samples be allowed during exploratory
   training, or should the quarantine line move down to Stage 12 immediately?
2. Is C2 enough for the next training run on Stages 20-24, or do you want C3
   required for all proof-like traces before any exposure?
3. Should certified generation be mandatory only for pretokenization scripts, or
   also for live curriculum training paths?
4. Should we install/use Z3 as a normal project dependency now, or keep it
   optional with a hard requirement only in certified configs?
5. For Lean, do we want Mathlib-heavy theorem templates immediately, or a tiny
   local Lean project first to prove the backend path?

## Post-Compact Implementation Prompt

Use this as the next `/goal` if context is compacted:

```text
Implement Ai-notes/07-03-2026/Olympiad-Certified-Data-Gate/SPEC.md.

First priority is poison prevention, not broad theorem coverage:

1. Add certification package with levels, reports, policy, errors, certifier.
2. Add fail-closed certified mode to shard/sampler/data generation paths.
3. Add C0 trace validation wrapper and C1/C2 oracles for the existing Z3-backed
   obligations and proof dependency graph.
4. Add stage policy that quarantines Stage 20-24 unless required C2/C3
   certification is achieved.
5. Add audit CLI producing JSONL/summary reports.
6. Add tests proving failures do not tokenize padding/error samples and that
   false mutated obligations are rejected.

Do not claim late-stage data is trainable unless tests demonstrate the required
certification level. Do not use solver output in training traces. Keep legacy
non-certified paths available unless certified mode is requested.
```

