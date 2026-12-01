# Agent Note: tool channels as variant questions beside the DSL curriculum

Status: proposed

Date: 2026-09-25. Owner: the maintainer. Author: Claude. Spec:
[Spec 02, tool channels on a SmolLM2 base](../../../../docs/specs/02-track-b-curriculum-and-rl.md).
Supersedes in part: [the Track B note](2026-09-05-track-b-rl-preparation-curriculum.md)
(base model, trace format, stage design) and the Track B section of
[the scratchpad channels note](2026-09-05-v2-scratchpad-channels.md). vlt thread
`trackb-trace-shape`.

## Problem

The model must be good at math in its weights and good at math through tools.
The 2026-09-05 design (Spec 02, first version) put every computation in an
executed Python cell inside one trace on a Qwen3 base. That design has two
defects:

1. It teaches translation into code, not knowing the value. Python computes
   everything, so nothing in the trace asks the model to predict a result.
2. Its answer was a copy target. The trace ended with the cell, the
   observation, then `\boxed{answer}` at 5x weight, and the boxed value
   repeats the observation just above it.

It also assumed a base (Qwen3-0.6B) too large to iterate on.

## Proposal

- Keep the DSL curriculum unchanged, including answer upweight and the grokking
  gate. It carries the math.
- For each instance, emit **variant questions** in a tool channel: the same
  spun question plus an instruction from a phrase class ("Solve it
  programmatically.", "Prove the result in Lean."). Each phrase class selects
  exactly one tool, which keeps the pretraining contract.
- Tool record: `<|tool|>name`, raw body, `<|/tool|>`, `<|A|>guess<|/A|>`, EOS.
  The guess comes before any tool output exists, so it is a prediction. There
  is no upweight on tool records.
- Python in bands 0-8. Lean replaces Python in bands 9-30. From band 31 up, a
  probe decides for each generator. A Lean record states the computed value,
  so the model must predict it to write the theorem.
- Nothing runs in pretraining. Admission runs each compiled program once as a
  data test. Evaluation and RL run the tool bodies.
- Base: SmolLM2-135M with its own tokenizer, resized.

## Alternatives considered

- **One trace with scratch, prediction and execution** (a DSL derivation, then
  `assert s == <value>` in a cell). It teaches prediction and fixes the copy
  target. Rejected by the maintainer: it pushes records past the 512-token budget, and
  it asks a small model to learn everything in one shape at once.
- **Every computation executed (the first version of Spec 02).** Rejected: it
  drops prediction, and its weighted answer is a copy.
- **The model writes the answer after reading tool output.** Rejected: that is
  the same copy target.
- **Code in the question, model predicts its output (the CodeI/O
  direction).** Rejected by the maintainer as the wrong objective: the model must write
  code, not read given code.
- **JSON tool calls, Hermes or Qwen style.** Rejected: the code becomes an
  escaped string, so the model learns code in a form it never sees anywhere
  else. The base has no tool format of its own to match.
- **Four cell and observation tokens (`<|py|>`, `<|/py|>`, `<|obs|>`,
  `<|/obs|>`).** Replaced by one generic envelope whose first line names the
  tool, so Lean replacing Python is a name change, not a new token. The
  observation tokens return with the RL repair loop.
- **A global Python-to-Lean cutoff at band 7 or 12.** Rejected on measurement:
  the band map found value answers nearly everywhere and proof-state traces
  from band 9. Where Lean works above band 30 depends on Mathlib support per
  domain, so a per-generator probe decides.
- **Qwen3-0.6B-Base.** Rejected by the maintainer as too large for testing.

## Acceptance criteria

The work-package exits of Spec 02 §10, in particular: the identity gate on
SmolLM2 (G-01); stage 0 graduating on SmolLM2 under the unchanged gate; zero
byte differences under the determinism replay (G-02); every §5.5 verifier rule
with a positive and a negative case; a committed Lean probe report; tool
metrics logged on a real checkpoint.

## Risks

- Only the nine word-problem families emit IR, so tool variants exist for
  almost nothing until generators migrate. Migration is most of the work.
- Geometry in bands 9-30 may not state cleanly in Lean. Under the ruling those
  generators get no tool variant, and that is an open ruling (Spec 02 O-3).
- A guess with no derivation in front of it may never become accurate for
  large values. `tool/pred_acc` measures it.
- Tool variants may slow DSL graduation. The pilot measures it before the
  mixing fraction is trusted.
