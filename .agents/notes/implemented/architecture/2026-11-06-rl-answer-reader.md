# Agent Note: one answer reader for RL, shared by DSL and tool records

Status: implemented

## Problem

The RL stack in `src/olympiad_data/rl/` could not score a tool record. It read answers only through
`math_answer_v1` and a `\boxed{}` parser, and the tool records (Spec 03) have no box: the answer target of a Python
record is its `<tool_response>`, and the answer of a Lean record is a value inside its theorem statement. Under the
old RL normalizer, 54,824 of 123,417 admitted Python responses (44.4%) did not equal their own DSL answer
(`False` against `0`, `41/30` against `1 11/30`, the tuple `(3/19, '<', 33/74)`). The typed comparator in
`tool_records/comparator.py` reads these forms, but RL did not use it. Found by the 2026-11-06 data audit (Q-MIX,
W8; `ignored/spec03/audit/q-mix/report.md`).

## Decision

`src/olympiad_data/rl/answers.py` is the one answer reader for every RL route that judges an answer.

- `read_answer` reads four shapes: a DSL record's `\boxed{}`; a Python tool record's `<tool_response>`; a Lean tool
  record's program; and a possible observe-then-answer record's final `\boxed{}` after the last response block. A
  box inside a response is never the answer.
- `AnswerKey.from_admitted_row` holds the gold (DSL answer, the lane's `type` and `read`, the tool, the dual-lane
  flag, and for Lean the gold program). It refuses a row whose own answer does not judge equal, so a bad row fails
  when the task is built.
- `judge` uses the comparator with the reads admission uses (`read_guess`, `read_stdout`, `same`, `same_form`). A
  Lean answer needs the kernel's run: with none it is "unavailable" (never a pass, never a refutation); a refused
  program or an accepted program with any kernel output is a failure (R-1). Holes are read with `lean_hole_value`
  in the lane's hole order (the relation lint L54 checks); verdict characters must match exactly.
- `rollout.py`: `RolloutTask.answer_key` (optional), a `tool_record_v1` parser, and the `answer_exact` gate judges
  through the key; a task without a key keeps `normalize_answer` as before.

Measured over all 305,856 admitted rows of the 2026-11-06 pools: Python 123,417/123,417 and Lean 182,439/182,439
judge equal to their own DSL answer. Of 5,000 sampled rows mutated two ways (a sibling value; one numeral +1),
0 judge equal. 94 tests in `tests/rl/test_answers.py`, falsified nine ways, including a parity test against
`admission.judge_python` so RL and admission cannot drift.

## Alternatives considered

- **Adopt the observe-then-answer record first, so RL reads one `\boxed{}` format.** Rejected for now: today's
  records have no box and the reader must hold for both shapes. The reader already reads the final box, so that
  format change needs no RL change.
- **Call `admission.judge_python` from RL.** Rejected: it takes an executor result and a draw, and reads no boxes and
  no Lean. Parity is enforced by a test instead.
- **Lean answer as exact span text (the `tool_eval` rule).** Rejected for holes (an evaluated hole is what the
  kernel proves); kept for verdict parting points.
- **The comparator's numeric value for every type.** Rejected: scalars only; structured answers keep their typed
  equality.

## Consequences

- final_answer_exactness, retry_improvement and reflection_usefulness can score tool records through the
  `answer_exact` gate.
- numeric_verifier_distance has `numeric_distance_signal` for single-number answers, but nothing in RL builds
  signals for that route yet (for any record); syntax_quality likewise.
- Lean answers in a live rollout stay "unavailable" until RL has a tool-run phase that produces a kernel
  observation; proof_partial_credit needs per-`have` kernel checks.
- Known leniency: holes are read by evaluation, so `-45 + 0` in place of `-45` judges equal (the kernel still proves
  the statement). 29 rows (32.12: 11, 45.4: 18) have a hole whose text equals a verdict character and must be
  written exactly as the gold writes it.
