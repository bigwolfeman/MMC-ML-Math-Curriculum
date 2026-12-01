# Lean / Z3 Validator Design

Date: 2026-07-01
Status: Design for next implementation pass.

## Position

Z3 and Lean should verify proof leaves and generator side conditions. They should not become the training trace language.

Training traces stay in the compact DSL:

```text
given:
goal:
signals:
recognize:
normalize:
case:
lemma:
depends_on:
assemble:
check:
```

Solver-native output is too verbose and too syntactically alien for the current high-SNR trace style. The model should see the chosen mathematical move, not a solver transcript.

## Current Local Tool State

Checked on 2026-07-01:

- `z3` Python import failed: `ModuleNotFoundError("No module named 'z3'")`
- `lean` was not found on PATH.
- `lake` was not found on PATH.
- Repo dependency surface is `requirements.txt` plus a minimal `pixi.toml`; there is no root `pyproject.toml`.

The implementation must therefore include explicit capability checks. No backend may silently claim verification if the dependency is missing.

## Architecture

Add a small formal backend layer under:

```text
src/olympiad_data/traces/tools/
  __init__.py
  obligations.py
  z3_backend.py
  lean_backend.py
```

Keep existing structural validators in:

```text
src/olympiad_data/traces/strategy.py
src/olympiad_data/traces/geometry.py
```

The validator flow should become:

```text
generator -> compact trace DSL -> structural validator -> optional semantic obligations -> backend result
```

### Core Types

`obligations.py` should define:

```python
@dataclass(frozen=True, slots=True)
class Obligation:
    id: str
    domain: str
    kind: str
    givens: tuple[str, ...]
    goal: str
    constraints: tuple[str, ...] = ()
    expected: str | None = None

@dataclass(frozen=True, slots=True)
class BackendResult:
    status: Literal["verified", "refuted", "unknown", "unavailable", "error"]
    obligation_id: str
    backend: str
    details: tuple[str, ...] = ()
    counterexample: dict[str, str] | None = None
```

Rules:

- `verified`: backend proved the obligation.
- `refuted`: backend found a counterexample or contradiction to the claimed leaf.
- `unknown`: backend ran but the problem is outside the selected fragment or timed out.
- `unavailable`: dependency/toolchain missing.
- `error`: malformed obligation or backend crash.

No generator should treat `unknown`, `unavailable`, or `error` as success.

## Z3 First Slice

Z3 is the immediate backend because it can cheaply validate the exact semantic foot-guns we are now generating.

Add `z3-solver` to `requirements.txt` under a clearly marked optional/dev verification section. Tests that require Z3 should be marked or skipped only when they are explicitly backend-availability tests. Generator semantic tests should use pure-Python oracles unless the backend is installed.

### Z3 Scope

Use Z3 for:

- integer/rational linear constraints;
- CRT compatibility and modular residue systems;
- finite-domain branch exhaustiveness;
- inequality equality-case feasibility over linear/rational fragments;
- bounded integer searches for small combinatorics/number-theory leaves;
- counterexample checks for false universal claims in small domains.

Avoid pretending Z3 solves:

- arbitrary nonlinear integer olympiad proofs;
- real transcendental inequalities;
- synthetic geometry;
- induction;
- theorem-backed proof assembly.

For nonlinear arithmetic, use bounded or curated obligations only, with timeout and `unknown` surfaced honestly.

### Z3 Obligation Families

1. `crt_compatibility`
   - Inputs: residues and moduli.
   - Verify `x == a mod m`, `x == b mod n` is satisfiable iff `(a-b) % gcd(m,n) == 0`.
   - Return counterexample/residue witness when satisfiable.

2. `linear_diophantine_gate`
   - Inputs: `ax + by = c`.
   - Verify `gcd(a,b) | c` for satisfiability over integers.

3. `branch_exhaustive_mod`
   - Inputs: modulus and listed residue branches.
   - Verify branches cover `{0, ..., m-1}` and are disjoint.

4. `finite_table_function`
   - Inputs: finite map and iterate/compose claim.
   - Verify table closure, surjectivity/injectivity where claimed, and output value.

5. `simple_graph_degree`
   - Inputs: vertices and degree.
   - Verify `0 <= degree <= vertices-1` and even incidence count.

6. `inequality_equality_case`
   - Inputs: constraints and equality assignment.
   - Verify equality assignment satisfies domain constraints and attains the claimed bound.

7. `bounded_counterexample_search`
   - Inputs: finite variable bounds and predicate.
   - Find a counterexample to bad universal claims in small generated cases.

### Z3 Integration Points

Do not wire Z3 into every generator immediately.

First implementation targets:

- `src/olympiad_data/traces/strategy.py`
  - Add optional `semantic_backend` argument or sibling function `verify_strategy_trace_semantic`.
- `tests/traces/test_strategy_validator.py`
  - Add backend result tests with intentionally false obligations.
- `tests/generators/test_stage14_functional_equation_strategy.py`
  - FE finite-map and odd-zero obligations.
- `tests/generators/test_stage15_combinatorics_strategy.py`
  - simple graph and finite formula obligations.
- `tests/generators/test_stage16_number_theory_strategy.py`
  - CRT/modular inverse/valuation gate obligations.

Acceptance gates:

- Missing Z3 returns `BackendResult(status="unavailable")`.
- Installed Z3 verifies true obligations and refutes at least one mutation per family.
- No generator test passes by accepting `unavailable`.
- Existing pure-Python semantic tests remain, so basic CI is not hostage to Z3.

## Lean Later Slice

Lean should enter after Z3 because its setup cost is higher and its highest value is curated theorem-backed proof verification, not generator side-condition filtering.

### Lean Scope

Use Lean for:

- stable algebra proof templates;
- induction skeletons;
- number-theory theorem leaves;
- proof assembly dependencies that correspond to named theorem statements;
- formalization bridge examples for Stage 18 and proof-style Stage 19.

Do not use Lean for:

- every generated trace;
- random arithmetic leaves already covered by Python/SymPy/Z3;
- raw training traces;
- autoformalizing arbitrary natural-language questions in this phase.

### Lean Project Layout

Add a contained Lean area:

```text
formal/
  lakefile.lean
  lean-toolchain
  Olympiad/
    Basic.lean
    AlgebraLeaves.lean
    NumberTheoryLeaves.lean
    CombinatoricsLeaves.lean
```

Keep generated temporary Lean files out of source control:

```text
formal/.generated/
```

Add `.gitignore` entries if needed for generated Lean artifacts.

### Lean Backend

`lean_backend.py` should:

- detect `lake` and `lean`;
- expose `check_lean_snippet(name, imports, theorem_text, timeout_s)`;
- write generated snippets into `formal/.generated/`;
- run `lake env lean <file>`;
- parse success/failure without hiding stderr;
- return `BackendResult`.

No `try/except: pass`. Backend crashes are `status="error"` with stderr summary.

### First Lean Templates

Start with leaves already present in Stage 18/19:

1. Algebra:
   - `(a - b)^2 >= 0`
   - `(a - b)^2 = a^2 - 2ab + b^2`
   - `a^2 + b^2 >= 2ab`

2. Number theory:
   - square residues mod `4` are `{0, 1}`;
   - no square is `3 mod 4`;
   - parity invariant for even-step reachability.

3. Combinatorics/proof skeleton:
   - branch exhaustiveness over parity;
   - invariant mismatch implies unreachable, for a finite encoded state.

4. Geometry:
   - do not start with full Euclidean geometry in Lean.
   - Keep geometry on the existing Python predicate validator until we decide between Lean geometry, GeoCoq-style formalisms, or a custom predicate backend.

### Lean Acceptance Gates

- `lake env lean formal/Olympiad/Basic.lean` succeeds.
- Backend returns `verified` for one curated algebra leaf.
- Backend returns `error` or `refuted` for one intentionally false theorem.
- Stage 18/19 traces can attach `verified_by: lean:<template_id>` without exposing Lean syntax in the trace.
- If Lean is unavailable, tests that require Lean report unavailable explicitly; they do not call the trace verified.

## Trace Contract Changes

Allowed new compact fields:

```text
verified_by: z3:<obligation_id>
verified_by: lean:<template_id>
precondition_check: <id>
branch_exhaustive: <id>
equality_attainable: <id>
counterexample: <compact assignment>
```

Training traces should prefer:

```text
verified_by: z3:crt_compatibility
```

not:

```text
Z3 Solver says sat after asserting ...
```

If an obligation is refuted during generation, the generator should either:

- choose a new case, or
- emit a valid rejection trace if the problem type is explicitly about rejection.

It should not emit a false positive trace.

## Implementation Order For Tomorrow

1. Add backend package and result dataclasses.
2. Add Z3 dependency path:
   - update `requirements.txt`;
   - decide whether `pixi.toml` should include a Python Z3 package or remain Mojo-only.
3. Implement `z3_backend.py` with capability detection and three obligations:
   - CRT compatibility;
   - simple regular graph legality;
   - finite branch exhaustiveness.
4. Add tests for:
   - missing backend status if Z3 is absent;
   - true/false CRT obligations;
   - true/false regular graph obligations;
   - true/false branch coverage obligations.
5. Wire optional semantic verification into strategy validator without changing trace format.
6. Attach Z3 obligations to Stage 15/16 tests first.
7. Run:
   - `PYTHONPATH=src pytest -q tests/traces/test_strategy_validator.py`
   - `PYTHONPATH=src pytest -q tests/generators/test_stage15_combinatorics_strategy.py tests/generators/test_stage16_number_theory_strategy.py`
   - `PYTHONPATH=src pytest -q tests/generators tests/traces tests/curriculum/test_stage_migration.py tests/runs`
8. Only after Z3 is stable, add Lean skeleton:
   - `formal/lean-toolchain`
   - `formal/lakefile.lean`
   - one algebra leaf theorem
   - `lean_backend.py` capability and snippet check.

## Main Risks

- Z3 can return `unknown` on nonlinear arithmetic. Treat `unknown` as not verified.
- Lean setup can dominate the work. Keep it behind one curated theorem first.
- Solver-native terms can poison trace SNR. Keep solver output out of training traces.
- Optional dependencies can create fake green tests. Every backend test must distinguish `unavailable` from `verified`.

## Done Criteria For First Pass

The first implementation is complete only when:

- Z3 backend has real positive and negative tests.
- Missing Z3 is explicitly reported as unavailable.
- At least Stage 15 and 16 semantic obligations can be checked through the backend layer.
- Existing generator/trace gates remain green.
- No generated trace contains solver-native proof text.
- A short trace sample shows `verified_by: z3:<id>` only where the backend actually verified the leaf.
