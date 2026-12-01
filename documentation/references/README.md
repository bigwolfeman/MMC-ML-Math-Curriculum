# Architecture & Trace DSL Reference

Core architecture for **data generation**, **training orchestration**, and the **Trace DSL** — the scratchpad language generators emit and certifiers check. Model internals, optimizers, and RL are out of scope here.

## Pages

| Page | Kind | What it answers |
|------|------|-----------------|
| [System overview](system-overview.md) | Architecture | How data generation and training connect; Model as black box |
| [Sample pipeline](sample-pipeline.md) | Architecture | Generator → spin → format → tokenize → shard → batch |
| [Curriculum control](curriculum-control.md) | Architecture | Run schedule, mixing, completion, graduation |
| [Config layers](config-layers.md) | Reference | Run vs curriculum vs generator vs model configs |
| [Certification](certification.md) | Architecture | Trace verification routing and domain oracles |
| [Trace DSL architecture](trace-dsl-architecture.md) | Architecture | Envelope vs dialects vs typed IR; emit and verify paths |
| [Trace DSL API](trace-dsl-api.md) | Reference | Tokens, ops, prefixes, `Trace` builder contract, notation |
| [Stage glossary](stages/README.md) | Reference | Eleven curriculum categories; ~10 sample docs per substage |

## Legend

- **Envelope** — formatter structure tokens (`` `<|S|>` ``, step markers, `` `<|A|>` ``) shared by every trace.
- **Content dialect** — what each `ReasoningStep.content` line looks like (bare math, Stage‑5 ops, Teens `op:`, strategy/geometry prefixes, IR surface).
- **Typed IR** — structured source records (`IRRecord`, Proof IR) that *render into* the envelope; not a separate scratchpad format.
- **Model (black box)** — any `OlympiadModel` from `ModelRegistry`; architecture and optimizer choice are not documented here.

## Diagram vs API split

| Kind | Use when | Lives in |
|------|----------|----------|
| Architecture (Mermaid) | Understanding layers, flows, routing | `*-architecture.md`, flow pages above |
| API / reference (tables) | Looking up ops, tokens, builder methods | `trace-dsl-api.md`, `config-layers.md` |

Do not put full op catalogs in architecture diagrams. See [Trace DSL API](trace-dsl-api.md) for enumerations.

## Explicitly out of scope

- Model variants (TitanMAC, Blueberry, HRM), optimizers, professor forcing / JEPA as primary flows
- RL stack (`src/olympiad_data/rl/`), MORPH, diffusion trainers
- Band‑85 `ir_bridge` as a stage generator (deprecated)
- NL-curriculum shape-coverage arc (separate run; see `.agents/notes/archived/ai-notes/08-21-2026/NL-Curriculum-Phase/`)
- Known curriculum defect ledger (see `.agents/notes/archived/ai-notes/07-24-2026/Curriculum-Trace-Audit/`)

## Related docs elsewhere

- [generators.md](../generators.md) — generator folder map and registration
- [docs/generator-architecture.md](../../docs/generator-architecture.md) — V2 `OperandShape` / `ShapeMatrix`
- [ai-notes/07-19-2026/Teens-Trace-Grammar/trace-grammar-proposal.md](../../.agents/notes/archived/ai-notes/07-19-2026/Teens-Trace-Grammar/trace-grammar-proposal.md) — Teens grammar design history
- Root [CLAUDE.md](../../CLAUDE.md) — pretraining contract (trace shape determinism)

## Entry point

Training starts at `src/train_olympiad.py` with an optional run config (`--run stage2_full` → `configs/runs/*.yaml`).
