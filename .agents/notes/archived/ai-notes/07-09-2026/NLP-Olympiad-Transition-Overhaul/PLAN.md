# MORPH d512 NLP + Olympiad Transition Overhaul

**Owner:** Codex  
**Date:** 2026-07-09  
**Status:** Proposed production plan; implementation not started

## Decision

Stop treating GSM8K as a standalone post-training bridge. Natural-language grounding becomes a
first-class data view of the remaining olympiad curriculum, trained together with general language
and verified mathematical traces. Return to the clean pre-wordbridge checkpoint; do not continue
from v2/v3/v4/PaD-arm weights.

The target is one serious capability-acquisition run, not another chain of 1,000-step trace-format
experiments. The only pre-launch gates are correctness gates: evaluator semantics, executable data,
checkpoint loading, and source-mixture realization.

## Claims we must prove separately

1. **Math execution:** question + `<|S|>` -> unseen trace + answer, with no gold scratchpad in the
   prompt.
2. **NL grounding:** prose -> typed facts, relations, query, and executable operation DAG.
3. **Math preservation:** the true free-running olympiad score does not regress during NLP training.
4. **LLM transition:** held-out language perplexity and general-language task performance improve.
5. **Trace uplift:** verified traces improve held-out reasoning versus a matched answer-only control.

The existing answer-given-gold-reasoning `gen_em`, `dsl_engaged`, and numeric parse rate are not
accepted proof surfaces.

## Training record contract

Every paired reasoning example must have a structured source record independent of its renderer:

```text
problem_id
natural_question
facts[]          # typed entity, attribute, value, unit, provenance
relations[]      # target := executable expression over prior facts/relations
query            # one target
proof_steps[]    # canonical symbolic transformations
answer
```

> **Implemented 2026-07-10** as `src/olympiad_data/ir/` (schema, safe expression
> executor, validators, split keys; tests in `tests/ir/`). Spec refinements made
> during implementation, each to remove an ambiguity found while building:
>
> - Fact `provenance` is typed: `question_span(start, end, text)` — a literal span of
>   `natural_question` that must contain a number equal to the fact value — or
>   `world_constant(note)`. Without span offsets, "grounded in the question" is not
>   machine-checkable.
> - Values are exact `Fraction`s end to end (floats rejected at construction);
>   otherwise the execute-recovers-answer check inherits float tolerance theater.
> - `query` must be a relation *target* (a derived quantity), not a bare fact —
>   a query answerable by copying an input is not a reasoning record.
> - `proof_steps[]` is pinned to exactly the executor-derived numeric compute lines
>   (one per relation, in order). This makes "no dead proof step" decidable by
>   equality instead of heuristics.

Required certification:

- execute the relation DAG and recover the answer;
- every relation input is defined before use;
- every non-world-constant fact is grounded in the question;
- no intermediate result is mislabeled as an input fact;
- no dead relation or proof step;
- perturb numeric leaves and re-execute successfully; the answer must respond
  (constant/cancelled structure is rejected — reachability alone misses algebraic
  cancellation like `(x + 3) − x`);
- render -> parse round-trip recovers the same typed IR (defined over the renderable
  projection: entity/attribute/provenance are source-side metadata the trace
  intentionally omits, so they are certified by the grounding check, not the
  round-trip check);
- train/dev/test splits are disjoint by base problem, operation DAG, and paraphrase family where
  required by the evaluation lane.

The primary trace renderer is a low-entropy semantic IR followed by the existing canonical compute
trace (operator glyphs follow the production trace DSL — `× ÷ −`, proper minus — not
ASCII, per `generators/CLAUDE.md`; the parser accepts ASCII aliases and normalizes):

```text
given: april_clips = 48 clips
derive: may_clips := april_clips ÷ 2
derive: total_clips := april_clips + may_clips
goal: total_clips
48 ÷ 2 = 24
48 + 24 = 72
answer: 72
```

This is neither free-form CoT nor a monolithic algebra expression. It preserves entity and unit
bindings until the handoff to arithmetic.

## Data production

Generate multiple synchronized views from each certified underlying problem:

1. natural question -> semantic IR -> canonical proof -> answer;
2. alternate natural question -> the identical IR/proof;
3. concise natural explanation -> answer, generated only from the certified proof;
4. formal question -> canonical proof -> answer, for compute replay;
5. direct-answer/instruction view for normal assistant behavior.

The teacher may paraphrase or verbalize a certified proof. It may not invent the program. Accept a
teacher rendering only when the round-trip parser and source oracle recover the original IR.

Use the DGX Spark for teacher generation and certification while the 5090 trains. Keep each GPU to
one model at a time.

## Main transition schedule

Measured throughput is approximately 98K token positions/second at sequence length 512. Commit to a
5B-token joint midtrain first: 152,588 optimizer steps and approximately 14.2 hours on the 5090. The
schedule may extend toward 10B only if the frozen validation curves are still improving and enough
unique certified data exists; do not commit in advance to repeating the current materialization.

### Phase A: joint language + olympiad midtrain - 5B tokens

- 55% certified olympiad, natural question -> semantic IR -> canonical proof -> answer
- 30% expanded FineWeb-Edu or equivalent high-quality educational/general text
- 10% FineMath/MathPile-style natural mathematical prose
- 5% StackExchange/QA discourse

At the user's estimate that the completed data is about one tenth of the intended curriculum, the
55% olympiad share is approximately one pass over 2.6-2.75B remaining tokens. Freeze the exact
schedule only after measuring the certified inventory.

Within the olympiad share of each band:

- 70% current certified stage band;
- 20% previously completed late bands;
- 10% stages 2-10 replay.

Advance through bands approximately 11-24, 25-44, 45-64, then the certified optimization/capstone
tail. Change shard weights at band boundaries without resetting model topology. Do not train a late
band before its certification gate accepts it.

Purpose: make the remaining olympiad curriculum itself the vehicle for NL grounding while adding
approximately 2.25B fresh general/NL-math tokens. This resumes the main research objective instead
of spending another isolated phase on GSM8K.

### Phase B: instruction and response shaping - 100-150M tokens

Run the real response-masked SFT path, not full-document NTP:

- general instruction/assistant responses;
- natural math explanations derived from certified proofs;
- semantic-IR/proof responses;
- direct-answer examples so the model can answer normally when a trace is not requested.

Keep canonical proof traces in the corpus; expose their natural-language explanation as a separate
renderer, not as an unverified replacement.

## Training configuration

- clean pre-wordbridge `step_46000` checkpoint, fresh optimizer;
- bf16 activations/weights where supported; fp32 optimizer reductions/grad-sensitive state;
- ternary QAT and int6 embedding path unchanged for the main target;
- pruning, carve, routing, and TST disabled during the transition run so the language/trace data
  contract is the only new capability variable; architecture curricula resume after this gate;
- sequence length 512 for this target;
- Hydra is the only configuration surface;
- W&B logs the fully resolved Hydra config, model constructor defaults, quantization manifest,
  dataset manifests/hashes, evaluator version, checkpoint hash, realized source token fractions,
  and every validation lane;
- checkpoint every approximately 300M tokens and evaluate every approximately 150M tokens.

Use a continuation-scale LR around `1e-4`, a 500-step warmup, and cosine decay toward `2e-5` over the
full committed 5B-token run, subject to confirmation from the clean checkpoint's optimizer/weight
geometry. Do not inherit either the near-cold-start `3e-4` schedule or the 1,000-step bridge cosine.

## Evaluation gates

Before launch:

1. true olympiad free-run from question + `<|S|>`;
2. oracle-prefix ladder: question only, facts, facts+relations, first compute step;
3. NL -> IR component metrics;
4. language validation perplexity;
5. GSM8K/SVAMP/ASDiv-style external sets, stratified by operation count;
6. benchmark the completed fresh-init d512 46K-step control on this corrected suite;
7. counterfactual pairs: same DAG/different surface, same numbers/different relation, swapped
   entities, and held-out DAG families.

At 500M tokens (approximately 1.4 hours), apply one production kill gate: held-out language loss must
fall, current-band free-running trace/answer performance must rise, and legacy free-running math must
not materially regress. Thereafter evaluate at band boundaries. Do not stop because a single GSM8K
EM point is noisy.

## Trace-uplift causal control

Make the production run the trace treatment and fork the same clean checkpoint into matched shadow
arms:

- **Trace:** question + verified semantic IR/proof + answer.
- **Answer-only:** the same questions and answers without reasoning; replace the removed trace-token
  budget with the same general-language mixture used by the main run.

Hold total tokens, optimizer updates, packing, source questions, answer exposure count, common data
order, LR schedule, and paired seed fixed. The decision-relevant estimand is whether aligned trace
tokens are a better fixed-compute allocation than additional non-trace pretraining tokens; it does
not claim to isolate a latent reasoning circuit.

One treatment/control pair is an engineering screen only. Preregister three paired seeds/data
orders for a causal claim. Use 50-100M tokens as the screen and a fixed 200-250M-token checkpoint as
the confirmation point rather than optional-stopping. At measured throughput, six 250M-token arms
are approximately 4.25 aggregate GPU-hours and can run on separate GPUs without sharing a device.

Primary causal outcomes:

- held-out operation-DAG accuracy;
- counterfactual consistency;
- true free-running olympiad trace/answer accuracy;
- transfer to unseen NL math sets;
- general reasoning benchmarks;
- language perplexity and math-preservation regressions.

Preregister non-inferiority margins for legacy math and general-language loss. The claim is
supported only if the trace-control mean delta has a 95% interval excluding zero across at least
three paired seeds on two untouched structural-OOD suites, while passing both non-inferiority gates.
Do not use shuffled or incorrect traces as the primary control; that poisons the control rather than
isolating the value of aligned traces.

## Immediate build order

1. Replace the invalid answer-conditioned math `gen_em` with true free-running and oracle-prefix
   evaluators; preserve the old metric under an honest `answer_given_gold_reasoning` name.
2. Add the typed IR schema, executor, validators, and split keys.
   **DONE 2026-07-10:** `src/olympiad_data/ir/` (see module CLAUDE.md); 49 tests in
   `tests/ir/test_typed_ir.py`. `render_prefix(record, OraclePrefixLevel.*)` emits
   the item-1 oracle-prefix ladder rungs directly.
3. Convert GSM8K calculator annotations and current synthetic word problems into certified IR;
   reject incomplete chains rather than appending the gold answer.
   **INVALIDATED AFTER STEP-61000 EVAL (2026-07-10):** the first GSM8K conversion
   passed the structural validators but did not establish semantic grounding. In
   `convert_gsm8k.py`, every calculator operand that is neither a previous result nor
   a numeric question span becomes a bare relation literal. This admits hidden prose
   intermediates as if they were world constants (for example, a target relation
   `60 + 50` when neither value appears in the question). The resulting records are
   executable but can be impossible to infer from the supplied question. The prior
   **DONE** claim below is retained as implementation history, not as a valid data gate.

   **IMPLEMENTED (2026-07-10), but semantic certification is incomplete:**
   `src/olympiad_data/ir/convert_gsm8k.py` lifts each
   `<<expr=result>>` (n-ary, leading-`+`, leading-dot decimals handled) into an IRRecord;
   operands resolve prior-result > grounded-fact > literal (number-words like "half"/"per hour"
   stay literals, never ungrounded facts). Materializer `scripts/convert_gsm8k_to_ir.py` ->
   `data/ir/gsm8k/gsm8k_ir.{train,dev,test}.jsonl` (split by paraphrase-invariant base key);
   `serialize.py` gives exact-Fraction round-trip. **Yield 6254/7473 = 83.7% certified**; every
   rejection is a real reason (algebraic-coefficient / unannotated-final-step / equal-intermediate
   ambiguity / rounding / ungrounded) — NO gold appended. Tests: tests/ir/test_convert_gsm8k.py
   (8, incl. all 4 reject classes). These tests do not reject hidden-intermediate
   literals and therefore are not sufficient evidence of semantic correctness.
   **REASSIGNED:** synthetic word_problems -> IR moves to item 4
   (native generator emission — reverse-engineering our own generator's text would duplicate the
   math logic item 4 forbids).
4. Add paired renderers to the common data path so remaining olympiad generators can emit natural,
   semantic-IR, explanation, and formal views without duplicating mathematical logic.
   **DONE 2026-07-10:** `src/olympiad_data/ir/views.py` — the 5 synchronized views as renderers
   over a certified IRRecord (NATURAL / NATURAL_ALT / EXPLANATION / FORMAL / DIRECT), plus the
   matched answer-only control projection. `word_problems.py::build_ir_problem` emits IR NATIVELY
   (9 families; facts carry exact interpolation-time spans; answers/proof_steps from the executor
   only). Measured: 1.2M/1.2M records certified, alt surfaces share the primary's semantic
   signature by construction. EXPLANATION prose renders OUTSIDE `<|S|>` so the trace-DSL region
   stays canonical. **Proof-stage generators intentionally NOT converted** — the executor is
   arithmetic-only; a proof IR does not exist yet, so stages 11+ cannot be certified. Tests:
   `tests/ir/test_views.py` (15, incl. a byte-level format-identity lock to ProblemFormatter).
5. Materialize enough unique general/NL-math data for the 10B-token run while the DGX Spark produces
   verified paraphrases.
   **DONE (RIGHT-SIZED) 2026-07-10:** committed budget is **2.0B tokens, not 5B/10B** — sized to
   the MEASURED certified inventory (item-4 limit: no proof IR ⇒ the 55% olympiad share is
   wp-IR-views 612.7M + GSM8K-IR-views 3.08M + stages-2-10 replay 291.4M unique tokens; general =
   fineweb_edu 450.8M, math prose = finemath 382.0M + mathpile 203.0M, QA = stackexchange 152.6M).
   At 2.0B max repetition is ~3.2x on the tiny GSM8K source and ≤1.4x on every bulk source; at 5B
   fineweb would run 3.3x and olympiad ~3.9x (memorization, not acquisition). Shards:
   `data/morph_shards/{wp,gsm8k}_ir_views_v1` (+ `_answeronly_v1` controls), blended via
   `data/transition_mix/`. The DGX teacher-paraphrase pipeline is NOT built; alternate surfaces
   exist only where the generator produces them natively (wp yes, GSM8K no).
6. Run one pipeline smoke that verifies checkpoint load, one optimizer update, exact source shares,
   W&B config completeness, evaluator execution, and checkpoint reload.
   **DONE 2026-07-10:** `<MORPH>/morph/configs/transition_phase_a_d512.yaml` (launch config,
   61,000 steps = 2.0B tok), `..._smoke.yaml` (the executed 60-step smoke), `..._answeronly.yaml`
   (prepared, unlaunched shadow control). train.py now logs per-source dataset manifests +
   sha256 content hashes into the wandb config and realized per-source token fractions
   (`data/frac_*`) every step. Smoke result recorded in the transition-launch-prep vlt thread.
7. Launch Phase A on the 5090; start trace-uplift controls on separate GPUs.

## Explicitly stopped

- no more v5/v6 trace-format arms on the old PaD shard;
- no RL until supervised structural accuracy and pass@k expose real correct routes;
- no use of the official GSM8K test set for method selection;
- no claims based on `parsed`, `dsl_engaged`, or answer generation after a gold scratchpad;
- no claim that 130M GPT-2 evidence transfers directly to this 28.5M-block/100M-embedding parameter
  allocation.
