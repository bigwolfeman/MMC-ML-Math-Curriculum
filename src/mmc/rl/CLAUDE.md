# rl/

- `answers.py` is THE answer reader of the RL stack. Every reward route that judges an answer reads through it:
  the `answer_exact` gate (`final_answer_exactness`, `retry_improvement`, `reflection_usefulness`) and
  `numeric_distance_signal` (`numeric_verifier_distance`). Do not add a second reader or a second equality.
- It reads a DSL record (`\boxed{}`), a Python tool record (the `<tool_response>` content, read as program output),
  a Lean tool record (the program, read at the gold answer spans) and an observe-then-answer record (a `\boxed{}`
  after the last response block). A box before or inside a response is never the answer.
- Equality is `tool_records/comparator.py` with admission's reads (`admission.judge_python`): `same` and
  `same_form`. `tests/rl/test_answers.py::test_rl_and_admission_agree` fails if the two drift.
- A task carries its typing in `RolloutTask.answer_key` (`AnswerKey.from_admitted_row`). Without a key the gate
  keeps `normalize_answer`, and refuses a tool-record answer (ERROR), because nothing says how to read it.
- A Lean answer needs a `ToolObservation` of the kernel run among the gate's inputs. None, or a tool that did not
  run, is `UNAVAILABLE` (never refuted, never verified). Refused, or accepted with any message, is `tool_failed`
  (R-1: empty response on success). No rollout phase produces an observation yet.
- `LeanGold` places each hole in the answer spans by text (a hole, `(hole)`, or merged with a parting point). A hole
  with two possible places is `pinned`: its span stays fixed text, so a candidate must write it as the gold does.
- `numeric_distance_signal`: an unequal answer inside the tolerance (a value-equal answer in another form) is not
  applicable, so the shaping route never pays what the exact route refuses.
