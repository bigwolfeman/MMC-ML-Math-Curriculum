# Trace DSL Architecture

The Trace DSL is a **layered stack**, not one grammar. Training always wraps lines in the same formatter envelope; what those lines *say* depends on curriculum band and generator family.

## Layer stack

```mermaid
flowchart TB
  Envelope[Formatter_envelope]
  Steps[ReasoningStep_lines]

  subgraph dialects [Content_dialects]
    Bare[Early_arithmetic]
    Stage5[Stage5_TraceOp]
    Teens[Teens_op_colon]
    StratGeo[Strategy_Geometry_prefixes]
    IRSurface[IR_given_derive_goal]
  end

  subgraph backends [Typed_IR_backends]
    IRArith[ir_IRRecord]
    IRProof[ir_proof_ProofRecord]
  end

  IRArith --> IRSurface
  IRProof -.->|in_progress| Teens
  Bare --> Steps
  Stage5 --> Steps
  Teens --> Steps
  StratGeo --> Steps
  IRSurface --> Steps
  Steps --> Envelope
```

| Layer | Location | What it is |
|-------|----------|------------|
| **Envelope** | `core/tokens.py`, `core/formatter.py` | `` `<|S|>` ``, `` `<|0|>` ``…`` `<|9|>` ``, `` `<|/S|>` ``, `` `<|A|>` ``, `` `<|/A|>` `` |
| **Carrier** | `core/types.py` | `ReasoningStep(content, operation?, justification?)` |
| **Content dialects** | Generators + `traces/` + `ir/render.py` | Line text inside each step |
| **Typed IR** | `ir/schema.py`, `ir/proof/` | Structured records that render into dialect surfaces |

Typed IRs are **producers**, not alternate scratchpad formats. Proof IR explicitly does not introduce a new surface (`ir/proof/CLAUDE.md`).

## Content dialects by band

| Band / family | Dialect | Example line shape | Primary source |
|---------------|---------|-------------------|----------------|
| Stages 0–2 | Bare math | `$345 × 23$`, `$= 7{,}935$` | Arithmetic generators + reasoning strategies |
| Stage 5 | Structured ops | `$7x - 18 = 3x + 14$` + `operation=move_terms` | `traces/dsl.py` `TraceOp`, `traces/stage5.py` |
| Stages 12+ | Teens `op:` | `given: …`, `eval: …=…`, `check: …` | `generators/trace_dsl.py` `Trace` builder |
| Strategy olympiad | Prefix liturgy | `recognize:`, `route:`, `prove_leaf:` | Direct emit + `traces/strategy.py` accept-list |
| Geometry bridge | Proof-state lines | `given:`, `use:`, `fact:`, `equation:` | `traces/geometry.py` |
| IR-native | Semantic view | `given:`, `derive:`, `goal:`, `answer:` | `ir/render.py` |

Stages 12+ should use the `Trace` builder rather than ad-hoc `_step()` helpers. API details: [Trace DSL API](trace-dsl-api.md).

## Production fan-out

All paths converge on `tuple[ReasoningStep, ...]` → formatter.

```mermaid
flowchart TD
  subgraph emit [Emit_paths]
    Direct[Direct_ReasoningStep]
    TraceBuild[Trace.build]
    Stage5Render[Stage5_render_reasoning_steps]
    VGRender[verified_goal_renderers]
    IRRender[ir.render_trace]
  end

  Steps[ReasoningStep_tuple]
  Spin[WordSpinner_question_only]
  Fmt[ProblemFormatter]

  Direct --> Steps
  TraceBuild --> Steps
  Stage5Render --> Steps
  VGRender --> Steps
  IRRender --> Steps
  Steps --> Spin
  Spin --> Fmt
```

| Path | When | Key module |
|------|------|------------|
| Direct `ReasoningStep` | Early arithmetic, simple algebra | Domain generators |
| `Trace.build()` | Stages 12+ canonical | `generators/trace_dsl.py` |
| Stage‑5 render | Linear equation invariant traces | `traces/stage5.py`, `traces/render.py` |
| Verified-goal renderers | Bands 58–62, 71–84 structured checks/leaves | `verified_goal_steps.py`, `verified_goal_leaf_steps.py` |
| IR render | IR-native word problems | `ir/render.py`, `ir/views.py` |

`cert_payload` on generator `Problem` feeds certification oracles but is **not** automatically copied into `steps` — renderers must explicitly map structured records to visible lines.

## Verification fan-out

Certification mode is chosen by stage band in `certification/certifier.py::build_certification_report`. Each mode expects a specific dialect; cross-wiring fails closed.

```mermaid
flowchart TD
  Problem[Problem_with_steps] --> Policy[policy.py_level]
  Policy --> Router{stage_band}

  Router -->|stages_0_5| Elem[verify_elementary_trace]
  Router -->|stages_6_8_63_70| Comp[verify_computational_trace]
  Router -->|geometry_bridge| Geo[verify_geometry_trace]
  Router -->|band_85_IR| IR[verify_ir_trace_certify_ir]
  Router -->|default| Strat[verify_strategy_trace]

  Elem --> Oracles[domain_oracles]
  Comp --> Done[Certified_or_reject]
  Geo --> Oracles
  IR --> Done
  Strat --> Oracles
  Oracles --> Done
```

| Mode | Expects | Cannot verify |
|------|---------|---------------|
| Elementary | Stage‑5 op labels or shape rules | Strategy prefix grammar |
| Computational | `$…$` lines + non-empty `operation` | IR `derive:` lines |
| Geometry | `GEOMETRY_DSL_PREFIXES` proof-state order | Bare arithmetic |
| IR | IR record via `certify_ir` | Strategy DSL (by design) |
| Strategy | `given:`/`goal:` + tactic line + `check:`; optional Z3 | IR grammar |

Full routing detail: [Certification](certification.md).

## Pretraining contract

Given the question, there must be **zero ambiguity** about trace shape. Every line must follow logically; the question discloses method selection where needed. Naming the technique in the question is correct; leaking the answer is not.

Certification proves **answer/trace consistency**, not **learnability**. A stage can be certified correct and still be unlearnable (e.g. constant trace bodies). Learnability gates live in tests like `tests/generators/test_verified_goal_steps_coverage.py`.

## Design history

Teens grammar proposal (canonical op vocabulary and groundedness rules):

`.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/trace-grammar-proposal.md`

Package README at `src/olympiad_data/traces/README.md` covers **Stage‑5 only** — do not treat it as the full DSL story.

## Related

- [Trace DSL API](trace-dsl-api.md) — op catalogs, `Trace` methods, tokens
- [Sample pipeline](sample-pipeline.md) — where traces enter training
- [Certification](certification.md) — oracle path after trace validation
