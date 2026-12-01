# Certification

Fail-closed gate that validates trace structure and answer consistency before a sample enters certified training shards. Certification **≠ learnability** — a trace can pass cert and still be a poor pretraining target.

## Pipeline placement

```mermaid
flowchart LR
  Gen[generator.generate] --> Prob[Problem]
  Prob --> Gate{require_certification}
  Gate -->|no| Spin[WordSpinner]
  Gate -->|yes| Cert[certify_problem]
  Cert -->|fail| Reject[raise_or_discard]
  Cert -->|pass| Spin
  Spin --> Fmt[Formatter]
```

Primary hook: `ShardManager` with `require_certification=True` (`datasets/shard_manager.py`). Live draws through `SyntheticMathDataset` may skip cert unless configured.

Entry: `certification/certifier.py::certify_problem` / `build_certification_report`.

## Mode router

Stage band selects trace verifier. Wrong mode for the dialect always fails.

```mermaid
flowchart TD
  Problem[Problem] --> Policy[policy.py_required_level]
  Policy --> Router{stage_band}

  Router -->|0_5| Elem[verify_elementary_trace]
  Router -->|6_8_63_70| Comp[verify_computational_trace]
  Router -->|geometry_bridge| Geo[verify_geometry_trace]
  Router -->|band_85_IR| IR[verify_ir_trace]
  Router -->|default| Strat[verify_strategy_trace]

  Elem --> Oracles{domain_oracles}
  Comp --> Done[CertifiedProblem_or_reject]
  Geo --> Oracles
  IR --> Done
  Strat --> Oracles
  Oracles --> Done
```

| Mode | Stage bands | Verifier | Domain oracles |
|------|-------------|----------|----------------|
| Elementary | 0–5 | `certification/elementary.py` | Skipped (trace verifier sufficient) |
| Computational | 6–8, 63–70 | `traces/computational.py` | Skipped |
| Geometry | Geometry bridge parent stages | `traces/geometry.py` | Yes |
| IR | Band 85 (deprecated generator) | `certification/ir_trace.py` → `ir.validators.certify_ir` | Skipped — `certify_ir` is the oracle |
| Strategy | Most olympiad bands | `traces/strategy.py` (+ optional Z3) | Yes — `certification/oracles/*` |

IR mode **cannot** use strategy verifiers: IR grammar is not strategy prefix grammar (`certification/ir_trace.py` documents this explicitly).

## Certification levels

`certification/policy.py` maps stage / `problem_type` → required `CertificationLevel` (C1…C4). Domain oracles promote tier based on structured `cert_payload` recomputation.

## Strategy trace requirements (default path)

`verify_strategy_trace` expects:

- Lines parseable under `STRATEGY_DSL_PREFIXES` (see [Trace DSL API](trace-dsl-api.md))
- `given:` and `goal:` present
- A tactic line (`recognize:`, `route:`, `use:`, …)
- Structural ordering checks
- `check:` (or equivalent closure)
- Optional Z3 backend via `traces/tools/z3_isolated.py` (`UNKNOWN` ≠ verified)

## Geometry trace requirements

`verify_geometry_trace` expects `GEOMETRY_DSL_PREFIXES` with proof-state ordering (`given:` → `goal:` → `use:` → `fact:` …).

## Computational trace requirements

Non-empty `ReasoningStep.operation` and `$…$` mathematical content per step.

## cert_payload

Generator `Problem` may carry `cert_payload` — structured data for oracles, never rendered into supervised text unless a renderer maps it into `steps`. Verified-goal bands use dedicated renderers (`verified_goal_steps.py`, `verified_goal_leaf_steps.py`).

## What cert does not check

- Trace-shape determinism across seeds (same question → same trace shape) — separate audit harness
- Answer leak / guessability — separate quality detectors
- Ceremony (constant trace bodies) — separate audit

See `scripts/audit_trace_quality.py` and defect ledger in `.agents/notes/archived/ai-notes/07-24-2026/Curriculum-Trace-Audit/`.

## Related

- [Trace DSL architecture](trace-dsl-architecture.md) — dialect ↔ verifier mapping
- [Sample pipeline](sample-pipeline.md) — where cert sits in shard build
- [ai-notes/07-03-2026/Olympiad-Certified-Data-Gate/SPEC.md](../../.agents/notes/archived/ai-notes/07-03-2026/Olympiad-Certified-Data-Gate/SPEC.md) — gate design spec
