# Agent Note: the tool program op compiler and admission

Status: implemented

Date: 2026-09-29 (proposed as Spec 03), implemented 2026-09-30 to 2026-10-06 (Spec 03 Phases 1-6). Owner: the maintainer.
Author: Claude (orchestrator). Spec: [Spec 03](../../../../docs/specs/03-tool-program-compiler.md) and its
[tasks](../../../../docs/specs/03-tool-program-compiler/tasks.md); the built pool:
[pool-T609.md](../../../../docs/specs/03-tool-program-compiler/pool-T609.md). Design guide:
[DESIGN-GUIDE.md](../../../../docs/specs/02-track-b-curriculum-and-rl/traces/DESIGN-GUIDE.md). vlt thread
`tool-records-bands-2-6`. Supersedes the admission note
[tool-record emitter and admission](../../archived/architecture/2026-09-26-tool-record-emitter-and-admission.md)
(archived 2026-10-06; its measurements and wave history stay there).

## Problem

A tool record's program was a text template an agent wrote per lane, per question template and per variant:
4,827 templates over 1,342 lane blocks, 1,055 distinct program shapes but only 111 API call patterns (HEAD
`42dcba9`, 2026-09-29). The lint caught mistakes after an agent made them; DESIGN-GUIDE §5 grew by 19 negatives in
one day, and a hash-order defect (sets printed in table order) passed every lint rule. The record shape makes every
printed byte a training target (maintainer 2026-09-29: the `<tool_response>` is the answer, no `\boxed{}`), so a quirk in
one template is a quirk the model learns. Lean records had a second problem: a template statement could state the
solver's closed form instead of the object the question counts, and its answer weight could sit on text copied from
the question.

## Decision

A lane block names operations, not programs (`op: expand(m1)`), and one admission pass turns every curriculum draw
into an admitted record or one reject code.

**Python.** Question, then the transcriber (`ops/transcribe.py`: typed atoms `m` math spans, `n` numbers, `v`
letters, `d` structures, `f` formulas; since W-TR also `Extremum`, `FiniteSet`, `Member`, closed `Interval`,
`SetBuilder`), then the op (`ops/registry.py`, typed parameters, several emitters), then the emitter the draw key
picks, then `compile.assemble` (canonical text through `canon_printer`, the no-op fold of `noop_steps.py`), then
the result printer (`ops/printer.py`: sorted sets and keys, `sympy.FiniteSet`, `Bool`, `Line`, `Decimal`), then
pyexec, then the typed comparator. 142 Python ops (numtheory 40, arith 35, algebra 22, counting 20, equations 19,
discrete 6). Every op has a parity generator and a reference oracle; every emitter prints the same canonical
stdout on 1,000 seeded inputs (`tests/tool_records/ops/test_parity.py`), and the inputs must reach 80% of the
distinct questions the generator's own measured distribution reaches (`diversity_bar`, AU-3).

**Lean.** 322 Lean ops (`ops/lean.py` and `lean_*.py`) write a statement and proof from the transcribed question;
each computes the value or verdict itself and refuses a guess that disagrees (`value_disagrees`, `op_arg_type`).
The response is the real kernel output of the body checked alone and must be empty (R-1; admission
`lean_response_not_empty`, lint L50). The answer weight sits on the value in the theorem line or, for verdicts and
patterns, on the one character where the outcomes part (`record_format._parting_span`, W-PD; rules in
`LEAN_ANSWER_RULES`). A statement counts the objects the question names (F-8). Kernel verdicts are cached by the
exact body text (`lean_batch.VerdictCache`, shared by admission and the trainer's `LeanChecker`); a lane may raise
its kernel-time budget only by a named `kernel-budget:` line that lint allows per lane (15.9 only).

**Admission** (`admission.py`). Draw every generator of a stage at every seed, keyed `(stage, lane, seed)`; lane
block and coverage status (a dual lane's draw key picks the tool); `exclude:` and `degenerate:` predicates; compile;
run once (Python executor, or batched Lean on the 3070); typed comparator; response; token count; collision gate;
manifest. A dual-lane question ends with `Use Python.` or `Use Lean.` (T-012); a single-tool question is bare
(R-10). A tool that did not run aborts the job; it is never a rejection.

**Escape hatch.** A raw template lane stays only with `why-raw:`; L100 counts them against `raw-lanes.tsv`, and the
count may only fall. Today: 39 Python raw lane keys (27 trained, 12 `beside`) and 37 Lean raw lane keys (1
trained, 15.8 `tree_colorings`, accepted debt, maintainer 2026-10-05; 36 `beside`). L100 and `why-raw:` cover Python
only: nothing yet stops the Lean raw count from growing.

## Alternatives considered

- **Compile each generator's typed IR (Spec 02 §6.3).** Only 9 generator families emit IR; the other ~1,000 would
  each need an IR emitter, which edits old generators (against R1 and the run-first policy) and couples every record
  to generator code. Rejected.
- **Keep text templates and add lint.** The path before Spec 03. Each lint rule catches a mistake after it is made,
  and the hash-order defect passed every rule. Rejected as the main path; kept as the escape hatch.
- **An op table over a question transcriber.** Chosen: the 111 call patterns bound the Python table, and the
  transcriber reuses `comparator.dsl_to_python`, `lane_spec.question_structures` and the v2.7 formula reader.
- **Lean: weigh the whole statement, or the span that differs between outcomes.** Whole statement trains the copy
  of the question; a difflib span of differing text weighed 36-45 copied characters on 71.14. Rejected for the
  one-character parting point (W-PD: 71.14 21.7 -> 5.7 weighted tokens).
- **Lean: keep a closed-form statement where a counting statement is slow (15.9).** Rejected (maintainer 2026-10-05):
  the honest count plus the verdict cache costs about 20 s once per distinct statement.

## Consequences

- A mistake in an emitter is fixed once for every lane that uses the op; parity at N=1,000 finds emitter bugs
  before a lane uses them.
- The op layer cannot repair a question. Defects in old generators surface during migration and go to the repair
  queue (D-58 to D-75), not into op code.
- The comparator's equality decides what the model learns, so new comparator types are form-sensitive and every
  new equality has near-miss negative tests (R-9: a decimal question answers in decimals).
- The pool is `data/tool_pool/spec03_b2-84` (T-609): 164,191 rows of 214,000 draws, Python 109,566, Lean 54,625;
  every T-101 baseline key is admitted or has a cause; both SmolLM2 schedules read it. Rows over 512 trained tokens
  (2,297, max 1,003) fit SmolLM2's 8,192 context; the trainer refuses to start only past the model context.
- Not yet measured: training on this pool. A pilot is the first evidence that the op-layer records teach.
