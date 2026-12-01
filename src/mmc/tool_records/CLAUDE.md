# tool_records: tool-channel record emitter and admission

- Before designing any lane, read `docs/specs/02-track-b-curriculum-and-rl/traces/DESIGN-GUIDE.md` (record shape,
  procedure, positive/negative examples) and add a negative example for every mistake a review finds.

- Design: `.agents/notes/implemented/architecture/2026-09-29-tool-program-op-compiler.md`; history and early measurements:
  `.agents/notes/archived/architecture/2026-09-26-tool-record-emitter-and-admission.md`.
- The lane block (STYLE.md §8.4, v2.2) is the only per-lane source: `bind:` (slot binding), `type:`/`read:`
  (answer typing), `hole-type:` (holes derived from the guess), `proof:` (Lean tactic lines). Never add
  per-family emitter code here. Admission reads nothing else: no lock file, no interim proof file.
- Letters (STYLE v2.3): a template's `%k` slot is bound to `vN`, the N-th letter of the question's `$...$` spans
  (`lane_spec.question_letters`, repeats counted). A missing letter is a `fill_error`, never a default. The emitter
  rejects a program whose sympy symbol is not a question letter (`ungrounded_name`, L93,
  `lane_spec.symbol_name_problems`). Answers in those letters use the comparator type `lexpr`, which reads `E`/`I` as letters.
- Structures (STYLE v2.6): a template's `&k` slot is bound to `dN` (`dN:list`), the N-th bracket structure the
  question states after `=`, `:` or `∈` (`lane_spec.question_structures`), filled as a Python literal by
  `structure_literal` (names are `str`, `[...]` a set). The emitter rejects a program that drops a question structure
  or holds a foreign one (`ungrounded_structure`, L97, `lane_spec.structure_problems`). In a `read:` list or map slot a
  bare name reads as a string (`comparator.quote_names`); `program_shape` folds a constant data literal to `&`.
- Formulas (STYLE v2.7): a template's `~k` slot is bound to `fN`, the N-th propositional formula the question states
  after a Greek letter and `=` (`lane_spec.question_formulas`, the precedence of `core.boolean_expr`), filled as a
  Python expression over 0/1 (`formula_python`; `->` is `<=`, never `not a or b`, or a material question's φ and ψ
  print alike). Python only. The emitter rejects `ungrounded_formula` (L97, `lane_spec.formula_problems`);
  `program_shape` folds a formula expression to `~`.
- `lane_spec.py` and `canon_printer.py` belong to the STYLE owner (S22); `lane_spec.fill_record_body` is THE fill,
  shared with the linter (L83), so emitter and linter cannot disagree about a body.
- Draw key (STYLE v2.4): `lane_spec.DrawKey(stage, lane, seed, dual)` is the ONE source of every per-draw pick:
  a bind line's program variant (`alt=1|2|3`, `sha256("stage|lane|seed") % k`; `(hash // 2) % k` in a dual lane)
  and a dual lane's tool (`hash % 2` over `DUAL_TOOL_ORDER` = lean, python). Never pick by the answer or by a
  run-level RNG. `fill_record_body(..., key)` needs the key for a variant list (`no_draw_key` otherwise);
  `fill_variants` returns every variant for the linter (L83 any variant, L84/L85 every variant on every draw).
- Dual lanes (bands 15, 16, 20, 23, 31, 35, `LS.DUAL_BANDS`, and stages 65.5, 66.3, 66.4, `LS.DUAL_STAGES`, the
  sympy.Max/Min ruling of 2026-10-06, plus 17.3, 25.16, 26.15, 32.9, 32.12, 33.1-33.15, 50.2.3, 51.4, maintainer ruling 6
  of 2026-11-06; ask `LS.dual_allowed(stage)`, never the band set alone): `family.Family.blocks`/`coverage_rows` are keyed
  (stage, lane) -> {tool: ...}; `Family.lanes`/`.coverage` are views of single-tool lanes only, so code that does
  not know about dual lanes finds nothing rather than one of two. Admission picks the block by the key and
  rejects a picked tool outside `--tools` as `tool_not_in_run`; rows get `dual: true`, rejects carry `tool`.
- API surface (`api_surface.py`): `configs/api_surface/manifest.yaml` is the contract (keep/drop per public name of
  sympy, math, itertools, fractions, plus members and bucket builtins). `uses` resolves what a body uses,
  `l94_problems` is L94 (emitter reject `api_not_kept`), `program_shape` is the coverage shape key
  (`scripts/trace_design/api_coverage.py`, a gate: exit 1 on BELOW/NOTKEPT); it folds numerals and number
  constructors to `#`, data displays to `&` and arithmetic over numbers and names (a polynomial) to `E` (W-OPFIX). A new sympy version changes the
  public names: `api_coverage.py --check-manifest` fails until the manifest is redrafted
  (`scripts/trace_design/api_manifest_draft.py`, then hand-edit).
- `emit.py`: fill + static checks (Python: canonical print, floats, grounding; Lean: grounding) + record bytes.
- Op lanes (Spec 03, STYLE §8.5 draft): a Python block with `op:` lines (`op: expand(m1)`, no template, no `bind:`)
  is compiled by `ops/compile.py`: `ops/transcribe.py` reads the question, `ops/registry.py` holds the typed ops (`Op`,
  `@register`, `lookup`, named errors with reject codes), the draw key picks the emitter variant, `ops/printer.py`
  wraps the result in the canonical print (sets of numbers via `sympy.FiniteSet`, of names via `sorted`, dicts in
  sorted key order). `emit.emit` routes op lanes to `emit_op` and runs the same `python_checks`; a raw lane of a
  family file headed `Op lanes: migrated` needs `why-raw:` (`raw_lane_unexplained`). The linter uses
  `ops.compile.fill_variants` for op lanes (L83-L85, L98) and checks L99 (op lanes) and L100 (raw-lane count vs
  `docs/specs/03-tool-program-compiler/raw-lanes.tsv`, keyed by (stage, lane), may only go down).
- An emitter never prints and never holds a literal the question does not state; a question number it assumes and
  does not write goes in `Prog.consumed` (the `= 0` of `sympy.solve(lhs, x)`), which counts as `wording:` for that
  variant only. An ARGUMENT is a given: `consumed` never exempts an `nN` argument's number (`compile.given_numbers`,
  L30) unless the op declares the parameter `determined` (a value the other arguments fix, which the emitter checks;
  `tests/tool_records/ops/test_determined.py`). W-OPFIX 2026-11-07: 8.3 had consumed its class modulus. Every op has `parity` (a seeded question generator) and a `reference` oracle; add both with the op
  (`tests/tool_records/ops/test_parity.py` runs every registered seed op).
- `ops/printer.py` prints RESULTS canonically; `canon_printer.py` prints PROGRAM TEXT canonically. Two different jobs.
- No-op steps (DESIGN-GUIDE N-45): `noop_steps.py` is the one home of what a no-op step is (`x * 1`, `x + 0`,
  `x - 0`, `x ** 1`, `1 ** k`, `x // 1`, `x / 1`) and of how a question writes one (`10^{1}`, `1x`). `compile.assemble`
  folds every no-op step the question does not write out of every op program and counts the folded 0/1 as consumed;
  a fold that drops another question number or leaves a bare printed value makes that variant NotApplicable.
  `scripts/trace_design/check_programs.py` imports the same module, so detector and fixer cannot drift. A product
  with 0 is not folded (the other factor would stop reaching the program): the emitter must step aside (`_pfr_vieta`,
  `arith._at_inline` at a value 0).
- The theorems checked beside `t` (`u`/`ht`, `rK`, `rv…`/`htrv…`, witness `w`) are `lane_spec.check_theorems`, the one source
  the linter also calls; `emit.check_theorems` only maps its errors to reject codes.
- Drafting tools, never read at admission: `binding.py` (`admission bind --lock OUT`, drafts `bind:` lines by
  execution) and `lean_proofs.py` (`admission proofs --out F`, drafts `proof:` lines from exemplars).
- Python bodies run in forked children of warm zygotes under bwrap (`pyexec.py`; admission refuses the
  `unshare -rn` fallback unless `--allow-partial-sandbox`). The typed comparator (`comparator.py`) is a grader:
  strict numerals for int/rational, size-bounded `seval`, every read error is a reject. S3-CG: `rational` reads
  `\frac{p}{q}`; a plain `expr` guess with LaTeX reads as the DSL it spells (`latex_to_dsl`); type `power` keeps
  `b^{e}` unevaluated so `same_form` refuses the value (N-42); type `family` compares integer families
  (`sympy.diophantine`'s t_0 against the DSL's t) as sets of points. Every new equality has a near-miss test
  (`tests/tool_records/test_comparator_cg.py`). Type `decimals` (W-SM, 6.12.2): the DSL guess needs a `read:` line
  whose template is the captures one space apart (`=> $0 $1`); the stdout is split on single spaces (two or more
  parts); each part is read as type `decimal`, and the sides are equal as multisets of (sign, digits, scale). Lean runs batched
  on the 3070 through the shared `lean_check.sh` slots (`lean_batch.py`), per band, at most 2 batches in flight.
  A Lean or executor run that did not run aborts the job; it is never a reject. Lean verdicts go through
  `lean_batch.VerdictCache` (key: the exact body, the theorems beside it and the names; salt: runner version and
  remote environment); `--cache <dir>` keeps them in `<dir>/lean`, and the trainer's `tool_eval_lean_cache` reads
  the same files, so a 15.9 rook statement (up to 20 s of kernel time) is checked once (W-15).
- The admitted pool (`<out>/admitted/<stage>.jsonl`) is what the trainer's `tool_variant_fraction` reads.
- Every draw goes through `datasets/sample_draw.draw_sample`, the function the training shards call, so a
  record's question is the DSL channel's question for the same sample seed.
- A stage trains on EVERY generator it registers, so every draw site draws them all (STYLE §6.5): generator j
  at seed n is `draw_sample(generator_j, sample_seed=n)`, j in `for_stage` order, generator 0 = the old draws.
  Key outcomes, exemplars and caches by (stage, lane, seed), never (stage, seed): two generators draw at one
  seed. `sample_draw.check_draw_keys` raises on a collision. `Drawer.draw(stage, seed)` alone is generator 0;
  use `draws_at` / `draw_lane` anywhere a stage's draws or a record's draw is meant.
- Lane predicates of `record` lanes compile at `build_context`; one that reads `a` stops the job and is named.
- The question of every record is the draw's question, byte for byte (Spec 03 R-10, STYLE v2.8 §2.1): no tool
  phrase, no phrase bank. Nothing in the question names the channel. Exception (T-012, maintainer 2026-10-05): a dual
  lane's question ends with `\nUse Python.` or `\nUse Lean.` (`core.record_format.tool_question`, written in
  `admission.base_row`), so one question has one tool token. The emitter, op compiler and predicates read the bare
  draw question; only the row's `question`/`record` carry the line.
- `emit.render_record` is the tag-format call of `core.record_format.render_tool_record`, the one tool-record
  grammar. Admission always writes tag-format bytes, and a Python row also carries `response`, the body's
  exact stdout with the final newline removed (Spec 03 T-201; `admission.judge_response` refuses a response
  that is not the stdout). The think_boxed SmolLM2 runs check that `question`/`tool`/`body`/`guess` rebuild
  `record` byte for byte, then render the Spec 03 §3.1 shape from `question`/`tool`/`body`/`response`
  (`RecordFormat.render_tool`); the answer mask is the response span (`last_response_span`). Keep all five
  fields in every admitted Python row. A Lean row (R-1) carries `response` = `lean_batch.lean_response` of the body's
  own messages (the output of the body checked alone as `Main.lean`; `check_alone` is the reference runtime and the
  batch equals it, `judge_lean_response` refuses anything else, and a non-empty response is refused as `lean_response_not_empty`, maintainer 2026-10-05) and `answer_spans`/`answer_rule` from
  `ops.lean.answer_marks`; `add_lean_answer` counts trained tokens; a token that cuts a span is weighed with it (S3-LQ: no `straddle` rule).
- Token counts: `tokens`/`over_512` count the stored tag form with the from-scratch tokenizer (STYLE §9, L17);
  `trained_tokens`/`trained_over_512` count the Spec 03 §3.1 render with the SmolLM2 run's tokenizer
  (`trained_form.trained_tokenizer()`, the trainer's own builder; T-210). Quote the trained count for SmolLM2
  budgets; the lint's L17/L91/L92 move to it band by band at migration.
- The trainer holds out admitted rows whose `split_key % holdout_modulus == 0`
  (`datasets/tool_variants.is_heldout_row`, `pool_rules.split_keys`: rows sharing a bare question, a program or an
  instance are one group, so no held-out question, program or instance trains anywhere; a pre-W-ADM pool splits by
  the bare-question hash). The phased schedule composer splits the same way (`phase_compose._pool_seeds` calls
  `tool_variants.admitted_stage_split`). Keep `seed`, `instance` and `split_key` in every admitted row.
- W-ADM pool rules (`pool_rules.py`, run by `admission.apply_pool_rules` after the collision gate; each removed row
  has one code): `over_model_context` (trained tokens over `trained_form.model_context_limit`, the HF config's
  `max_position_embeddings`, 8,192), `duplicate_row` (same question and program; the lowest stage, then seed, lane,
  tool keeps it); off by default and measured only: `one_step_response` (`--one-step-digits`, W1/W2 pool-wide),
  `body_cap` and `distinct_share_floor` (`--body-cap`, `--distinct-share`, decision D5). Weight rules on Lean rows
  write `weight_spans`/`weight_rule` and never touch `answer_spans` (the RL reader and the tool scorer read them):
  `hypothesis_restated` (a hole that is the right side of a hypothesis with the same left side) and `one_outcome`
  (parting points in a stage whose admitted Lean rows hold one outcome). The pool reader weighs `weight_spans`.
  Census of every rule and setting: `scripts/trace_design/pool_rule_census.py <pool>`.
- Pool rules (maintainer rulings 1 and 5, 2026-11-06, W-D83; `docs/specs/03-tool-program-compiler/pool-T609.md`, "Pool
  rules"): `admission.gate_lane` rejects `stage_untrained` first for a stage no production schedule trains
  (`phase_compose.production_trained_stages`, derived from the composer, never a hand list), and `admission.gate`
  adds `instance_floor` for a lane with fewer than `instances.INSTANCE_FLOOR` distinct instances over seeds 1-400.
  An instance is `instances.instance_key` (canonical scratchpad + answer as written), stamped on every `Draw`.
  `cmd_admit` counts each stage's floor draws (seeds 1-400, every generator) before gating its run seeds, so the
  rule does not depend on `--seeds`; the manifest's `pool_rules` names the held lanes, the untrained stages and
  every lane's count. `build_context` leaves both rules off (drafting tools see every lane).
