# core/

- `formatter.py` renders a spun problem. `format_mode`: `structured` (the `<|S|>`/`<|k|>`/`<|A|>` record every run
  so far trained), `minimal`, or `think_boxed` (the SmolLM2 record: trace lines in `<think>` without numbering,
  `\boxed{answer}`, base EOS). `structured` and `minimal` output must stay byte-identical; the guard is
  `tests/datasets/test_record_format_identity.py` (golden digests plus a comparison against `formatter.py` at 58a0a0d).
- `record_format.py` owns everything about `think_boxed`: the config block (`data.record_format`), the DSL and tool
  record grammar, the `\boxed{}` scan (`find_boxed_spans`: LAST balanced span, nested braces counted, `\{` `\}` `\\`
  skipped), the per-token answer mask from offsets, and the tokenizer manifest. Token strings are config, never
  literals elsewhere; EOS comes from the base tokenizer.
- Tool records (Spec 03 §3.1, `RecordFormat.render_tool(question, tool, body, response)`): question, `<tool_call>`,
  `<function=python>`, `<parameter=code>`, raw program, closers, then `<tool_response>\n<response>\n</tool_response>`
  and EOS. No `\boxed{}`, no `<think>`. The call strings are config text (Qwen3-Coder defaults), NOT added tokens:
  the tokenizer still adds exactly the four record tokens. The answer span is the response content, read only by
  `last_response_span` (LAST opener; unclosed raises `ResponseSpanError`); `response_of_stdout` is the one rule for
  turning stdout into a response. A Lean tool record (R-1) has the kernel's output as its response (empty on success)
  and its answer spans inside the statement: `render_tool(..., answer_spans=)` is required for Lean and refused for
  Python. `lean_answer_marks` is the ONE rule that places them per statement kind (`LEAN_ANSWER_RULES`; a kind with
  nothing to weigh gets a rule with no spans, never a guess), `lean_answer_spans` the one reader, and
  `token_answer_mask_spans` the token mask (every token that overlaps a span is weighed, S3-LQ; a span no token covers raises).
  Where two outcomes' lines part (holes open as `v1`, `v2`, …), each weighs ONE character: its first non-whitespace
  character at or after the end of the common prefix (`_parting_span`, W-PD 2026-10-06). Everything after it is
  forced by that choice, so a copied run (71.14 weighed 36-45 characters of hypothesis text before) is never
  weighed. A verdict weighs its parting point with each other outcome (`verdict_diff`); a pattern outcome
  (`kind="pattern"`, T-013) or a value statement whose lane has other outcomes weighs its holes plus those points
  (`pattern_diff`, `value_diff`). A value alone in its lane is `value_hole`.
  Python responses do not use it: the pool refuses a token that straddles the response edge.
  `render_tool_record` is the STORED tag form admission writes, not a training form.
  `tool_question(question, tool, dual)` is the one writer of a tool record's question (T-012: a dual lane's ends
  with the `TOOL_IDENTIFIER` line, `\nUse Python.` / `\nUse Lean.`; every other question is bare); `bare_question`
  is its inverse. Admission, `make_record.py` and lint L12 all call it.
- `FormattedProblem.answer_end_idx` is set only by `think_boxed`; code that finds the answer must use it (or the
  tags) and never assume the answer runs to the end of the text.
- Readers of the answer (`training/grading.py`, `growth/math_eval.py`, `ir/views.py`, `ir/eval_ladder.py`, the RL
  parsers, `datasets/synthetic.py`, `training/token_weights.py`) take a bound `RecordFormat` and read `\boxed{}` only
  through `last_boxed_content` / `last_boxed_span`, and a tool record's response only through `last_response_span`
  (`RecordFormat.response_span` / `parse_tool_record`; scorer `training/tool_eval.py`); do not add another regex. `RecordFormat.dsl_prompt` is the one
  builder of a DSL record's prefix (question, `<think>`, known trace lines); `render_dsl` closes it.
