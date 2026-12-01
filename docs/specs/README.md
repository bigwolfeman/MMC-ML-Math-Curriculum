# Specifications

Three implementation specifications, confirmed with the maintainer on 2026-09-05; Spec 02 was rewritten on 2026-09-25. Read in order.

| Spec | Owns | Precedes |
|---|---|---|
| [01 code cleanup](01-code-cleanup.md) | Removing the Titans engine, experimental optimizers, adversarial and free-running training, JEPA, diffusion and the legacy `src/training/` framework, in an order that never breaks the core | Spec 02 |
| [02 tool channels on a SmolLM2 base](02-track-b-curriculum-and-rl.md) | Rewritten 2026-09-25. SmolLM2-135M trained on the unchanged DSL curriculum plus tool-channel variant questions (`<|tool|>python` / `<|tool|>lean` blocks followed by the model's guess), the IR compiler to Python and Lean, the Lean probe that assigns tools per band, the Python environment and Lean pool, evaluation, RL, work packages | RL runs |
| [03 tool program compiler](03-tool-program-compiler.md) | Proposed 2026-09-29; Phases 1-7 landed by 2026-10-06 (open: T-005, T-210, T-505, T-606), pool `data/tool_pool/spec03_b2-84`, freeze lifted. The op layer: a question transcriber and an op table that write the Python/Lean programs of tool records, the record shape `<tool_call>` (XML parameters) + `<tool_response>`, and the migration of all 1,342 lane blocks. [Tasks](03-tool-program-compiler/tasks.md) | the tool-record pool |

Planned experiments: the [format pilot](../experiments/planned/2026-09-05-track-b-format-pilot.md) is withdrawn (it tested the Qwen design); the [Lean pool pilot](../experiments/planned/2026-09-05-track-b-lean-pool-pilot.md) needs re-scoping before it runs. The new pilot is Spec 02 work package P-07.

The seed-track contract in [docs/v2](../v2/README.md) stays as Track A's record; Spec 02 §1.4 lists which of its sections are shared.
