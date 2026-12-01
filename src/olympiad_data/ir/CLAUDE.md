# olympiad_data.ir — Typed Semantic IR

The data contract from `.agents/notes/archived/ai-notes/07-09-2026/NLP-Olympiad-Transition-Overhaul/PLAN.md`
("Training record contract"). Every paired NL-reasoning example gets a structured,
executable, certified source record independent of any renderer. This supersedes the
regex-over-prose PaD conversion in `generators/react_bridge.py` (`_parse_arith_chain`
/ `_pad_dsl_steps`), whose failure modes (derived values mislabeled as `given:`,
generic `vN` names, missing goals) each map to a validator here.

## Schema (`schema.py`)

- `Fact(name, value, unit, entity, attribute, provenance)` — typed input binding.
  `value` is always an exact `Fraction` (floats are REJECTED at construction).
  `provenance` is `Provenance(kind=QUESTION_SPAN, start, end, text)` — a literal span
  of `natural_question` — or `Provenance(kind=WORLD_CONSTANT, note=...)`.
  entity/attribute/provenance are source-side metadata: they never appear in the
  rendered trace.
- `Relation(target, expression)` — `target := expression` over facts and PRIOR
  relation targets. The expression is canonicalized at construction (safe parser +
  re-render), so equality is over canonical form and syntax errors fail fast.
- `IRRecord(problem_id, natural_question, facts, relations, query, proof_steps,
  answer)` — `query` must be one relation target; `proof_steps` are the canonical
  numeric compute lines (one per relation, produced by `derive_proof_steps`);
  `answer` is a canonical numeric literal.
- Construction fails fast on SYNTAX; all SEMANTIC certification is in `validators.py`
  (fail-closed, non-throwing).

## Expressions (`expr.py`)

Recursive-descent parser -> immutable node trees (`Num/Var/Neg/BinOp/Call`). No
`eval()`, no `ast` execution surface. Ops `+ − × ÷ % ^` (ASCII `- * / **` accepted,
normalized). Functions: `gcd lcm min max abs floor ceil`. Evaluation is exact over
`Fraction`. ONE canonical rendering (minimal parens, UTF-8 glyphs) — `canonicalize_
expression` is a fixed point.

Gotcha fixed 2026-07-10: non-terminating fractions substituted into compute lines
render as explicit division (`2 ÷ 3`), never the literal `2/3`, which would re-parse
as division and break round-trip stability. In VALUE positions (given/answer lines)
`format_number` still emits `2/3` — that grammar is unambiguous. Negative signs
render as proper minus `−` (U+2212) everywhere, matching the trace DSL.

## Executor (`executor.py`)

`execute_record(record) -> ExecutionResult` — runs relations in listed order over a
`Fraction` env; listed order must already be topological (defined-before-use). Never
raises; fail-closed with the exact offending relation. Each step yields its numeric
compute line (`48 ÷ 2 = 24`) — the single source of truth for `proof_steps` via
`derive_proof_steps(record)`.

## Renderer / parser (`render.py`)

Canonical trace (given* derive* goal compute* answer), exactly the PLAN.md contract:

```
given: april_clips = 48 clips
derive: may_clips := april_clips ÷ 2
derive: total_clips := april_clips + may_clips
goal: total_clips
48 ÷ 2 = 24
48 + 24 = 72
answer: 72
```

`render_prefix(record, OraclePrefixLevel.X)` emits the nested prefixes for the
oracle-prefix evaluator ladder (QUESTION_ONLY="" / FACTS / FACTS_RELATIONS /
FIRST_STEP / FULL). `parse_trace` is strict (unknown lines and out-of-order sections
raise) and recovers the renderable projection — parsed facts carry no provenance, so
a parsed record passes round-trip but not grounding on its own.

## Validators (`validators.py`)

Each PLAN.md certification check is a separate `IRRecord -> IRCheck` function;
`certify_ir` runs the battery into an `IRValidationReport` (`accepted`,
`raise_for_rejection()`, `.to_certification_checks()` bridges lazily into
`certification.report.CertificationCheck` with backend="ir").

| check id | catches |
|---|---|
| `ir_defined_before_use` | forward refs, duplicate names, query not a target |
| `ir_execute_recovers_answer` | DAG failures, stated answer != executed |
| `ir_facts_grounded` | non-world-constant fact without a real question span containing its value |
| `ir_no_derived_as_given` | react_bridge failure mode: DAG intermediate re-injected as ungrounded given; fact/target name collision |
| `ir_no_dead_steps` | relations/facts off the query path; proof_steps != executor-derived lines |
| `ir_perturbation` | spurious/constant structure — perturbs each live fact (+1,+2,+5), answer must respond. Also catches ALGEBRAIC cancellation ((x+3)−x) that reachability cannot |
| `ir_round_trip` | render->parse->render must be textually stable and recover `semantic_signature()` |

## Paired views (`views.py`) — item 4

Five synchronized training views over ONE certified record; the executor is the
only computer (renderers never do math): `NATURAL` (question + semantic-IR trace),
`NATURAL_ALT` (alternate surface, IDENTICAL semantic signature — enforced),
`EXPLANATION` (deterministic NL verbalization of facts + executed relation values,
rendered OUTSIDE `<|S|>` so prose never enters the trace-DSL region), `FORMAL`
(the given/derive/goal header AS the question + compute tail), `DIRECT` (question +
answer, no scratch section). `render_answer_only_views` = the matched trace-uplift
CONTROL projection (natural/alt/formal questions + answers, zero reasoning tokens).
Doc text is byte-identical to `ProblemFormatter` structured mode — locked by a
format-identity test in `tests/ir/test_views.py`. Step tokens wrap mod 10
(`<|0|>`..`<|9|>`), max 40 lines. With `record_format=` (a bound think_boxed
`RecordFormat`) every view renders through `RecordFormat.render_dsl` instead
(trace in `<think>`, no numbering, `\boxed{answer}`, base EOS); answer-only
views are DSL records with an empty `<think>\n</think>`. `eval_ladder` takes the
same argument: prompt = `RecordFormat.dsl_prompt`, answer = last balanced box.
Tag output is byte-identical to HEAD 58a0a0d (golden digests in
`tests/datasets/test_record_format_readers.py`).

IR-NATIVE emitter: `generators/word_problems.py::build_ir_problem(rng, pid)` →
`IRSurfaces(record, alt)` — 9 relationship families construct facts (exact spans
recorded at interpolation via `_QB`, never re-searched), relations, query; answer +
proof_steps come from the executor. Measured 1.2M/1.2M certified. Number-word
quantities ("half", "triples", 12 months/yr) stay relation literals, never
ungrounded facts. Proof-stage generators are NOT IR-emitting (no proof IR exists;
the executor is arithmetic-only — do not fake it).

**MEASURED DEFECT 2026-08-21: those 9 families emit EIGHT distinct DAG shapes
between them — one each.** 1.2M certified records over 8 structures. Against
GSM8K's 2,162 shapes that is **5 covered, 0.2%**; by GSM8K base rows,
17/3,512 = 0.5%; depth-2 problems alone are **99% uncovered**. The
distinct-shape count saturates at 8 after 25k draws and does not move at 50k.
Harness `scripts/audit_shape_coverage.py`, ranked worklist
`.agents/notes/archived/ai-notes/08-21-2026/NL-Curriculum-Phase/shape_worklist.json`. **Never quote 1.2M as coverage** — it is a row
count, and a family that emits one shape is a fixture wearing a generator's
name. Fixing this is task C2 in
`.agents/notes/archived/ai-notes/08-21-2026/NL-Curriculum-Phase/01-task-list.md`.

Exporter: `scripts/export_ir_views_shards.py` → MORPH pretok shards
(`data/morph_shards/{wp,gsm8k}_ir_views_v1` + `_answeronly_v1` controls +
eval_holdout.jsonl). Every record re-passes `certify_ir` at export; reject reasons
land in meta.json.

## D-20 / D-21 — the v3 rebuild (2026-08-11). USE `gsm8k_v3`.

`data/ir/gsm8k` (v1) and `gsm8k_v2` are superseded and must not be used.

**D-20, `convert_gsm8k.py` operand grounding.** An operand was resolved to a
prior step's result whenever the values coincided, ahead of grounding it on the
question. `gsm8k_train_1830`: ice at "$3.00 for a pack of 10", 15 people x 2 lb
= 3 packs, and because 3 packs equalled the $3 price the converter emitted
`r2 := r1 × r1` — packs times packs. 3 x 3 = 9 is the gold answer, so nothing
caught it; the counterfactual pass then perturbed 15 -> 16 and shipped **10.24
where the answer is 9.60**. `ir_perturbation` requires the answer to RESPOND to
a perturbation, not to respond correctly.

Three changes: an unclaimed question span outranks a coincidental prior result;
facts are keyed by SPAN not by value (so "7 books" and "$7 each" stay distinct,
which is what makes perturbation sound); and a row that leaves a question number
unconsumed is rejected — the "every given consumed" property the design called
for. `ir/normalize.py::derivation_defect` remains as a residual net.

**Provenance allowlist widened** at the same time, because `ungrounded relation
literal` was the dominant rejection (3,543 rows, 47%): spelled cardinals
(`one`..`twenty`, `hundred`, `thousand`) as `LEXICAL_CONSTANTS`, and a
`percent_fraction` contract so "20% commission" grounds the `0.2` the chain
multiplies by. Rejections fell to 2,242.

Net on the base pool: **certified 3,353 -> 3,891 (44.9% -> 52.1%)**, defect rate
**21.0% -> 4.4%**, clean records **2,394 -> 3,358 (+40%)**. All answers still
match the GSM8K `####` gold exactly.

**D-21, the paraphrase build had no fidelity gate.** 38.9% of accepted
paraphrases carried the model's own scaffold inside the question ("Here's a
rewritten problem in natural English: ..."), and 33.1% no longer stated the same
numbers as the problem they claim to restate — while shipping the ORIGINAL's IR
unchanged. Certification cannot see it: the IR is correct, and
`ir_facts_grounded` only asks that each fact value appear somewhere in the
prose. `scripts/build_stage1_paraphrases.py` now strips the scaffold family and
requires the question's number multiset to match the source exactly, which also
catches invented numbers that an anchor check passes by construction.

## Curriculum consumer — band 85 (`generators/ir_bridge.py`) — **DEPRECATED 2026-08-21**

> **Maintainer ruling 2026-08-21: band 85 leaves the stage path.** NL-heavy questions
> get their own curriculum, own run, own schedule, own namespace, under teacher
> forcing. Read the root `CLAUDE.md` section "THE NL CURRICULUM IS A SEPARATE
> RUN" and `.agents/notes/archived/ai-notes/08-21-2026/NL-Curriculum-Phase/00-the-understanding.md`
> before changing anything here.
>
> **Keep the 26,523 records** — the only real human-written prose we have paired
> with certified IR, and the shape reference itself. **Retire this generator as
> a stage generator**: it is file-backed, drawing from a fixed pool instead of
> generating, which is why it can never exceed the pool's **2,162 distinct DAG
> shapes**. The unwiring checklist and its resume-safety risk are in the phase
> doc; `certification/ir_trace.py`'s logic is sound and should be re-keyed, not
> rewritten.
>
> Two things went wrong purely because the band sat in the stage path: the
> 70-20-10 review mixer pulls GSM8K prose backward into arithmetic-stage
> reviews, and position 85 encodes "hardest, last" for something orthogonal.

The description below is retained as the record of what was built.



Added 2026-08-10. The first time this IR reaches the *curriculum* rather than a
MORPH shard build. Five substages over the v3 pool (base + value counterfactuals
+ gated teacher paraphrases; `compiler_augmented` and `paraphrase_pairs` are
deliberately NOT loaded — they are unions of the others and would double-count
every base record). 85.1-85.4 split on chain depth (1-2 / 3 / 4 / 5+ relations)
over `ViewKind.NATURAL`; 85.5 is `FORMAL` compute-replay. `EXPLANATION` and
`DIRECT` are excluded on purpose: one puts prose where the trace circuit should
fire, the other teaches answering with no trace at all. Both remain the
paired-view/control projections they were built as.

Records are normalized before the curriculum sees them (`ir/normalize.py`):
English fact names become canonical symbols in question order, and compound
relations split so each compute line does one operation.

**Certification does NOT go through the strategy DSL** — `verify_strategy_trace`
requires a tactic line and a `check:` line that this grammar does not have, so it
refutes every band-85 trace on shape alone. `certification/ir_trace.py` routes
band 85 to `certify_ir` instead and verifies the SHIPPED TRACE by re-parsing it
and requiring the identical `semantic_signature()`. Policy floor is C1 and the IR
battery is the only route to it: `numeric_answer`/`symbolic_answer` are left
unset so `_symbolic_answer_check` cannot grant a tier by comparing the
generator's answer to the generator's own metadata.

Measured over the full pool with the 17 special tokens registered and the
dataset's trailing EOS counted: natural max 463, formal max 319 against the 512
ceiling — **zero overflow, no exclusion filter needed**. Adding a longer source
(MATH, AIME) is what would change that;
`tests/generators/test_ir_bridge.py::test_no_record_loses_its_answer_block_to_truncation`
is the gate.

## Split keys (`split.py`)

sha256 (never salted `hash()`), 16-hex keys with disjoint prefixes:
`base_problem_key` (content hash, paraphrase-invariant — question/problem_id
excluded), `dag_shape_key` (names -> f0../r0.., literals -> `#`),
`paraphrase_family_key` (base key + normalized question). `assign_split(key)` for
deterministic bucketing.

## Tests

`tests/ir/test_typed_ir.py` — every validator has a crafted BAD input it must reject
and a good input it must pass, plus a seeded fuzz (200 random DAGs certify; mutations
reject). Run: `./.venv/bin/python -m pytest tests/ir/ -v`.

## Downstream (items 3-4 of the build order)

- GSM8K calculator-annotation -> IRRecord conversion consumes this schema; reject
  incomplete chains rather than appending the gold answer.
- Paired renderers (natural / semantic-IR / explanation / formal views) go on the
  common data path; `render_trace` here is the semantic-IR view. Keep mathematical
  logic in the IRRecord, never in a renderer.
- Digit-grouped numbers (`6,900`) are NOT yet emitted by this renderer (production
  elementary traces use them); if item 4 needs them, add a renderer option — do not
  change the canonical parse.
