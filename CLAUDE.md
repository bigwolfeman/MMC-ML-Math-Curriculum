# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

MMC generates a synthetic mathematics curriculum whose job is to **seed
the math ability of a general model**. A small seed is trained on this
curriculum and then **grown into a 1-4B parameter model that is fully trained on
NLP and instruction following**. The math ability planted here has to survive
that growth and that later training, and has to be usable by a model whose
primary mode is natural-language instruction following.

**Titans/TitanMAC is no longer the research target (ruling 2026-07-26), and as
of Spec 01 (2026-09-14) the code is gone.** The project was previously framed
around testing whether neural long-term memory accelerates mathematical
reasoning convergence versus a vanilla transformer. That hypothesis is dropped;
`src/titans_core/`, its duplicate, JEPA and the memory diagnostics were deleted
in Spec 01 Step 1. Do not justify a curriculum decision by appeal to the
memory-architecture experiment, and do not expect to find that code.

### What the pivot changes about curriculum design

This is not a relabel — several long-standing design justifications died with
the old hypothesis, and the current data still reflects them:

- **The 512-token ceiling is a property of the d512 SEED, not of the target
  model.** It is a real, hard constraint today (see
  `tests/generators/test_token_budget_repair.py`) and traces must respect it.
  But do not design a stage around 512 as if it were permanent, and do not
  destroy a good derivation to fit it when the honest answer is "this belongs
  at a later, larger stage."
- **Method selection is an RL job, not a pretraining job.** Pretraining teaches
  the pieces; RL teaches which pieces to pick for a broader question. Do not
  try to move selection into the corpus. Measured 2026-07-26: 613 stages carry
  a `route:` line and 169 (27.6%) have the question naming the technique
  outright (12.6 "by multiplying by the conjugate", 13.14 "Use the scale
  test") — **that is correct under the contract below, not a defect.** Median
  trace 8 lines, max 30.
- **Answers must be robust to a natural-language model.** The end model is
  instruction-following, so exact-match on a terse DSL answer is a weaker
  target than it looks.

Prior work on the growth path is in the vlt threads and Ai-notes for MORPH
seed growth, the NLP-forgetting sweep, and the math pre-pretraining experiment;
that line is now the spine, not a side branch.

### THE PRETRAINING CONTRACT (the maintainer, 2026-07-26) — read before designing a stage

**Given the question, there must be ZERO ambiguity about how the trace is
sampled. Every line must follow logically 100% of the time. The question has to
make clear exactly what the trace SHAPE will be.**

This is a pretraining corpus. At each position there is exactly one correct next
token. If a question admits two valid traces — two orderings, two methods, two
case-branches the question does not disclose — the target is non-unique at that
position and the stage is unlearnable, no matter how correct both traces are.

Two determinism requirements that pull in opposite directions, and both must
hold:

| | must be determined by the question? |
|---|---|
| **trace shape** (which steps, in which order) | **YES** — else non-unique target |
| **answer value** | **NO** — else there is nothing to learn |

So: **the question fixes the procedure; the computation produces the values.**
Naming the technique in the question is therefore correct and often necessary.
Leaking the *answer* is not. These are different things and it is easy to
conflate them — a stage that states its method is fine; a stage that states its
result is broken (see the leak section below).

**Selection lives in RL.** Learning to choose which pieces to apply to a broader,
under-specified question is what the RL stack is for. Pretraining seeds the
pieces themselves.

Corollaries:
- **No stochastic search traces in pretraining.** A branch that could have gone
  either way is exactly a non-unique target. Deterministic dead-ends — where
  the instance forces the failure and the recovery is canonical — are fine and
  already exist in ~4.2% of stages. Backtracking belongs to RL rollouts.
- **Any hidden choice must be disclosed in the question.** The known
  ungrounded-operator defect (27.4 drew `op=±` but a question template omitted
  the operator, so the trace committed to an unguessable bit) is the general
  case of this rule, not a one-off.
- **We do not yet have a detector for this.** The exact-question collision test
  catches same-question→different-*answer*. It does NOT catch
  same-question→different-*trace-shape*. That gate needs building.

### Two consumers, not one: pretraining AND the RL stack

The generators, certification oracles and trainer serve **both** a pretraining
corpus and a full RL system in **`src/mmc/rl/`** — a rollout-graph IR
with its own DSL (`rl/dsl/`), compiler, schema, gates, credit masks, phase
predicates, telemetry-driven curriculum controller, and seven reward routes in
`reward_routes.py`: `final_answer_exactness`, `proof_partial_credit`,
`numeric_verifier_distance`, `retry_improvement`, `reflection_usefulness`,
`syntax_quality`, `sanitized_failure_summary_use`. **Do not reason about this
project as pretraining-only.** A change to a generator or an oracle is a change
to the RL substrate as well.

This is why answer guessability and answer leaks (see the known-defects
section) are load-bearing for both, in different ways:

- **Pretraining:** answer tokens carry 10-15x weight, so if the answer is
  copyable from the question the cheapest way to cut loss is the copy, and the
  derivation never becomes causally necessary. The model free-runs a plausible
  scratchpad with an answer not conditioned on it — high `tf_accuracy`, low
  `gen_em`, the same signature as the GLA causality leak from a different
  cause.
- **RL:** `final_answer_exactness` is a live reward route. A copyable answer is
  directly reward-hackable, which is why the answer-distribution scan is a hard
  prerequisite for the RL experiments rather than a nice-to-have.

### Python tool records: teach the library API (maintainer rulings, 2026-09-29)

These amend the contract above for the **Python program** of a tool record
(Spec 02, `<tool_call>python … </tool_call>\boxed{…}`). They do not touch the
DSL traces, which keep the zero-ambiguity rule.

- **The program may be non-unique.** Sharp logits matter for the math traces.
  For the program, exposure to the library matters more. The maintainer is "not 100%
  confident" in giving up sharp logits here but judges it the right play, so
  treat it as a ruling that a pilot can overturn, not as settled physics.
  Not ruled: whether the **boxed answer** notation may also vary. The
  2026-09-29 pathology scan (6.11.2 `2√5` vs `2\sqrt{5}`, 6.9.4 `32,768` vs
  `32768`) is still open; do not read this ruling as permission for it.
- **Map the API surface, then cover it.** List every part of the API of the
  libraries we teach (`sympy`, `math`, `itertools`, `fractions`, STYLE §4.2).
  Give every remotely useful call at least **3** distinct trace shapes,
  preferably more. A shape is the program skeleton with numerals and names
  abstracted, not a row count. This adds sibling stages.
- **Number theory and counting are taught in Python.** This amends Spec 02
  C-10 (Python only in bands 0-8, Lean from band 9). We are not going to
  teach the proof of 1+1 in 512 tokens.
- **Solvers:** `sympy.solve(sympy.Eq(lhs, rhs), x)` is the canonical equation
  form. `linsolve` stays as its own API piece: it takes `(A, b)` and augmented
  matrices, and always returns a `FiniteSet` of tuples with free parameters
  kept. `solve((A, b), x, y)` returns `[]` with no error (measured, sympy
  1.14.0), and `solve`'s return type changes with the input (dict, list of
  tuples).

- **Record tokens and thinking (2026-09-29).** SmolLM2 records use new added
  tokens in the industry notation (`<think>`, `</think>`, `<tool_call>`,
  `</tool_call>`), never the model's `<jupyter_*>` tags, never step tokens
  or `<|S|>` (those stay for from-scratch DSL training, where they speed up
  convergence). A tool record is a bare tool call: no thinking before it.
  A record that thinks and then calls a tool must think BEFORE the call.
  The maintainer leans toward natural-language thinking over the DSL there, taught
  later by SFT on a few hundred curated think-then-call traces, not by the
  pretraining corpus.
- **Tool record shape (2026-09-29).** Question, then `<tool_call>` in the
  Qwen3-Coder XML-parameter form (`<function=python>`, `<parameter=code>`,
  raw code, no JSON), then `<tool_response>` holding the model's guess of
  the tool's real output. No `\boxed{}` in a tool record: the response is
  the answer target. So the print must be canonical (sorted collections,
  no hash order). Design guide with positive and negative examples:
  `docs/specs/02-track-b-curriculum-and-rl/traces/DESIGN-GUIDE.md`; add a
  negative example every time a mistake is found. Python records render in
  this shape (Spec 03 T-201 to T-209).
- **Rulings 2026-09-30 (Spec 03 tasks T-001..T-011).** The question is the
  bare question: no "in Python"/"in Lean" phrase (R-10); choosing the
  channel and tool is RL's job. The response content is upweighted like a
  DSL answer (R-7, overturns Spec 02 C-08). A Lean response is the real
  kernel output, empty on success, and its answer weight sits on the value
  inside the theorem statement (R-1). Decimal questions print decimals via
  `decimal` (R-9). Stages that differ only in digit count collapse into
  fewer stages, a few orders of magnitude each (R-11).
- **Stage building resumed 2026-10-06** (Spec 03 T-703 lifted the 2026-09-29 freeze; go-ahead maintainer 2026-10-05).
  New tool lanes are **op lanes only** (STYLE v3.0 §8.5); a raw template needs `why-raw:`, and the L100 raw-lane
  count may only fall. Resumed work: B2 as op work, B3 pass 3 (16.11, 16.13, 16.23-16.25, 23.10, 23.14), the 762
  untouched stages, and the API-to-stage sibling plan (waiting on the maintainer's rulings). The pool is
  `data/tool_pool/spec03_b2-84` (`docs/specs/03-tool-program-compiler/pool-T609.md`); rebuild it after lane changes.

**Remind the maintainer about this if it is not in your current context window:**
"Take real proofs with strong writeups and papers, and rewrite them into
Lean/python with AI to use as additional samples/SFT before RL."

## Build & Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v --tb=short

# Run a single test file
pytest tests/runs/test_checkpointing.py -v

# Training (main entry point)
python src/train_mmc.py --config configs/mmc_120m.yaml --start-stage 0

# Quick smoke test
python src/train_mmc.py --answer-weight 10.0 --max-steps 100 --start-stage 0 --batch-size 32 --no-wandb
```

## Architecture Overview

### Source Layout (`src/`)

**Models (`src/models/`):**
- `ModelRegistry`: Central factory for model instantiation via `@ModelRegistry.register("name")`
- `blueberry`: Minimal dense LLM baseline (vanilla transformer)
- `morph_seed`: the d512 MORPH seed, the model every recent run trains
- `src/models/norms.py`: `RMSNorm`, used by both. It moved here from the deleted
  Titans tree in Spec 01 Step 0; the state-dict keys did not change, so old
  blueberry checkpoints still load with `strict=True`.
- Models expose `MMCModel` protocol (hidden_size, vocab_size, forward,
  forward_with_hidden_states)

**Data Generation (`src/mmc/`):**
- `generators/`: Problem generators by domain (arithmetic, algebra, geometry, etc.)
  - V2 generators use config-driven architecture with `OperandShape`, `ShapeMatrix`, `StageConfig`
  - Generators register via `@register("name")` decorator to `GeneratorRegistry`
- `curriculum/`: Stage configs, progression tracking, 70-20-10 mixing strategy
- `runs/`: Run configuration system (schema, completion tracking, checkpointing, executor)
- `core/`: Data types (`Problem`, `SpunProblem`, `FormattedProblem`), special tokens
- `datasets/`: PyTorch dataset wrappers, tokenization, collation

**Training (`src/training/`):**
- `morpheus/`: Curriculum plugins and training orchestration

### Data Flow

```
ProblemGenerator.generate() → Problem → (WordSpinner) → SpunProblem →
(ProblemFormatter) → FormattedProblem → (Tokenizer) → TokenizedProblem
```

### Run Configuration System

The run config system separates concerns:
- **Run config** (`configs/runs/*.yaml`): Training orchestration (stages, completion criteria, checkpointing)
- **Model config** (`configs/mmc_120m.yaml`): Architecture hyperparameters
- **Stage config** (in code): What problems each stage generates

Key classes in `src/mmc/runs/`:
- `RunConfig`, `StageSpec`: Define training runs
- `CompletionCriteria`: aime_accuracy, steps, or loss modes
- `CheckpointManager`: Handles checkpoint timing per strategy
- `RunExecutor`: Orchestrates stage-by-stage execution

## Curriculum Stages

Stage 0-2: Arithmetic (addition, subtraction, multiplication, division)
Stage 3: Fractions
Stage 5-6: Algebra (linear, quadratic, systems)
Stage 7: Algebraic Strategy Bridge
Stage 8: Number Theory Strategy
Stage 9: Euclidean Geometry Foundations
Stage 10: Circle Geometry Strategy
Stage 11: Geometry Synthesis / Coordinate Bridge
Stage 12: Competition (AIME level)

Substages use decimal notation (e.g., 2.1, 2.2) not letters.

## THE NL CURRICULUM IS A SEPARATE RUN (maintainer rulings, 2026-08-21)

Read `.agents/notes/archived/ai-notes/08-21-2026/NL-Curriculum-Phase/00-the-understanding.md`
before touching anything in this area. It exists because this arc drifted
twice inside one session, both times the same way.

**Four rulings, not negotiable without the maintainer:**

1. **Public datasets (GSM8K, MATH, AIME) are a REFERENCE, not a corpus.** They
   tell us what SHAPE real problems take. We write generators around those
   shapes. We do not train on the datasets as data.
2. **NL-heavy questions get their own curriculum, own run, own schedule, own
   namespace, under teacher forcing.** They do NOT live in the stage path.
3. **We need real AND synthetic.** Real prose calibrates the surface;
   generators supply volume. Neither substitutes for the other.
4. **Band 85 is deprecated or migrated** into that curriculum. Keep the 26,523
   records (the only real human prose we have paired with certified IR); retire
   `generators/ir_bridge.py` as a stage generator — it is file-backed, drawing
   from a fixed pool instead of generating, which is why it could never scale.

**Why "shape" is literal, not a metaphor.** `ir/split.py::dag_shape_key` already
computes it — relation topology plus operators, names abstracted to `f0../r0..`,
literals to `#`. `r0:=(f0 × f1); r1:=(f2 × f3); r2:=(r0 + r1)` is "a of these at
price p, b of those at price q, total". That is a generator template already, in
the same form as the existing V2 `OperandShape`/`ShapeMatrix` architecture.

### The measurement that sizes this work (2026-08-21)

| | rows | **distinct DAG shapes** | replication |
|---|---:|---:|---:|
| GSM8K v3 pool (base + counterfactuals + paraphrases) | 26,523 | **2,162** | 12.3× |
| our IR-native generators (`word_problems.py`, 9 families) | ~1.2M certified | **8** | ~150,000× |

> **Our generators cover 5 of GSM8K's 2,162 shapes — 0.2%.** By GSM8K base rows,
> 17/3,512 = 0.5%. Depth 2 alone is **99% uncovered** (1,213 of 1,227 base rows).

Nine IR families emitting **one shape each**. Saturated at 8 distinct shapes
after 25k draws, unchanged at 50k. Harness `scripts/audit_shape_coverage.py`; ranked
worklist `.agents/notes/archived/ai-notes/08-21-2026/NL-Curriculum-Phase/shape_worklist.json`
(2,162 entries; migrated from the local-only `Ai-notes/` tree since it's cited
by name here). Task list:
`.agents/notes/archived/ai-notes/08-21-2026/NL-Curriculum-Phase/01-task-list.md`.

**NEVER quote a row count as coverage.** It is what made the GSM8K pool look
like 26,523 and `word_problems.py` look like 1.2M. Quote distinct shapes. A
generator family that emits one shape is a fixture wearing a generator's name,
and the defect is invisible unless you measure shape diversity.

Two dead framings, recorded so they are not re-proposed: (a) *import the
datasets as training data* — every public source combined tops out near 10k
structures, and our generators are unlimited; (b) *render NL over our own IR
instead* — that produces volume in a distribution we already write, losing the
real prose that motivated the exercise. The rulings dissolve both.

**Consequence for the proof IR:** its justification is bands 24–28 (59 proof
stages with no structured record), NOT "so we can import AIME". MATH-500 is 500
problems and AIME is 90 — those are **eval sets**, not seeds. Their value here
is as an archetype reference. See `src/mmc/ir/proof/CLAUDE.md`.

## ⚠️ KNOWN CURRICULUM DEFECTS — AUDITED 2026-07-24, FIX DEFERRED

A full trace-quality audit of stages 12–84 (788 stages) found large-scale
defects.

> **POLICY UPDATE (the maintainer, 2026-07-29): run every stage to completion FIRST,
> repair afterwards.** New defects go to the live queue at
> `.agents/notes/proposed/bug-fix/2026-09-26-deferred-stage-repair-queue.md`
> (D-22 onward; vlt thread `deferred-stage-repairs`) — **do not fix them, file
> them.** The frozen original,
> `.agents/notes/archived/ai-notes/07-29-2026/Deferred-Stage-Repairs/00-repair-queue.md`,
> holds D-01..D-21 and the *"Rulings — do not re-raise"* section; read it before
> filing so settled questions stop getting re-flagged. This supersedes the
> fix-ahead-of-the-frontier urgency below for anything found from now on; the
> frontier framing still governs the ~35 items already in the 07-24 ledger.
>
> Consequence for reading metrics: **a queued stage's accuracy is not evidence
> of learning**, same caveat as bands 29/57–62/71–84 below.

**THE FREEZE IS FRONTIER-AWARE — check where training is before touching
anything.** As of 2026-07-24 the live run is at **stage 36.9**:

- **Behind the frontier (≤36.9): FROZEN.** Already consumed by the run.
  Changing a generator there alters the data distribution mid-run. Carried as
  known debt; do not fix without the maintainer's explicit go-ahead.
- **Ahead of the frontier (≥36.10): OPEN, and should be fixed BEFORE training
  arrives.** **431 of the 440 stages at 36+ are here.** There is a clock — every
  stage the run reaches converts from fixable to frozen debt. Work in curriculum
  order (nearest-first), not worst-first.

Re-check the current stage (`curriculum/stage` in the live wandb run) before
assuming either half applies.

**Full detail:** `.agents/notes/archived/ai-notes/07-24-2026/Curriculum-Trace-Audit/`
(`03-remediation-ledger.md` is the tracking doc, ~35 items with gates).
vlt thread `curriculum-trace-audit`. Harness: `scripts/audit_trace_quality.py`
(re-run and diff against `data/baseline-2026-07-24.csv`, captured at `389f6c5`).

### The headline defect — BOTH SITES NOW FIXED (2026-07-25)

`generate_reasoning()` returned `()` at **`verified_goal.py`** (bands **58–62**,
not 57–62 — band 57 is `rounded_closure`) and **`verified_goal_breadth.py:242`**
(bands 71–84). **246 stages where only `given:` and `answer:` varied** and every
line between was a constant string. The math was *not* missing — the builders
compute a structured record (`checks` for breadth, `leaves` for 58–62) that was
routed to `cert_payload` for the certification oracle and never into `steps`.
Those stages were **certified correct and unlearnable at the same time.**

Both sites now render. The renderer registries are
`verified_goal_steps.py` (+ `_c1.._c4`) for 71–84 and
`verified_goal_leaf_steps.py` (+ `_geo/_ineq/_fe/_comb/_mixed`) for 58–62;
`trace_notation.py` holds the shared glyph/number primitives so the two cannot
drift. **The gate that keeps this fixed** is
`tests/generators/test_verified_goal_{steps_coverage,leaf_steps}.py`: an op with
no renderer emits no derivation lines, so the stage silently reverts to a magic
jump. Those tests fail while any emitted op is unrendered, and separately fail
if a fully-rendered stage's trace body is constant across seeds. **Adding a new
op without a renderer is the way this regresses — the test is the only thing
standing between you and a silently unlearnable stage.**

**Band 57 is RETIRED** (maintainer ruling 2026-07-19; its 7 families fold 1:1 into
the 24–27 proof-machinery band, generators kept as donor code). Its 7 ceremony
stages are dead code — do not spend effort there. This is now declared in
`retired_parent_stages` in the 4 `configs/curriculum/stage1_joint_then_full*`
configs and surfaced by the audit's `ExclusionReport`, so "generator exists but
is never trained" stays visible instead of looking like a schedule gap.

### Baseline counts (788 stages, bands 12–84)

| Defect | 2026-07-24 baseline | **RE-MEASURED 2026-07-26** |
|---|---|---|
| Ceremony (≥80% constant trace body) | 201 (26%) | **25 (3%)** |
| Answer leak ≥50% of samples | 94 | **77** |
| Guessable, modal answer ≥50% | 141 | **97** |
| Single-answer stages | 31 | **6** |
| Redundant (≥90% duplicate of a sibling) | 56 | not re-measured |
| **Trace-shape non-determinism** | — | **31** (new detector) |

**The baseline column overstates the problem by a lot — do not quote it.**
Ceremony is 8x lower and single-answer 5x lower than the row above them
suggests, because the two `generate_reasoning()` repairs landed after the
baseline was captured. The maintainer called this on 2026-07-26 ("I am willing to bet
quite a few of those stages are actually fine") and the measurement backed him.

Re-measured over 838 stages x 60 draws, replicating the harness's own ceremony
formula. Caveat: the leak/guess figures come from `question_template` rather
than the post-spin formatted sample, so they can differ slightly from
`scripts/audit_trace_quality.py`; re-run the harness when an exact figure
matters.

**A flag is not a defect — hand-check before acting.** Three sampled leak flags
came out three different ways:
- **72.6 — REAL.** Question states `min=-5, max=-1`; answer is `min=-5,max=-1`.
  A verbatim copy, and its 46 distinct answers do not redeem it.
- **9.2 — DELIBERATE (claim-echo).** "Alternate interior ∠1=31°, find ∠2" →
  `31°`. The answer equals the given *because the theorem is an equality*.
- **26.1 — FALSE POSITIVE.** The answer is `min(S)` over a set the question
  enumerates, so it is a substring of the question while still requiring real
  work. Do not "fix" it.

**Also do not trust "many distinct trace bodies" as a counter-argument to a
ceremony flag.** 25.11 produces 46 distinct bodies and is still genuine
ceremony: its body is 14 lines, exactly ONE of which varies
(`descent_step: … measure_before=21; instance=21=7*3`). Counting distinct
bodies over-credits any stage whose only variation is numerals in one line.

**The leak row is an UNDERCOUNT.** It tested whether the answer string appears
verbatim in the question, which a labelled answer defeats: 73.4 asks
`…z=1/2+0i -> 3-2i` and answers `w=3-2i` — a pure copy that scored a clean 0%.
Stripping the `name=` label exposes **19 more stages at ≥50%** (35 at any rate)
across 13 bands that every earlier audit called leak-free. Now detector #6
(`value_leak`) in the harness.

### HOW THIS AFFECTS READING CURRENT TRAINING METRICS

This matters *now*, even though the data is frozen:

- **High accuracy on bands 29, 57–62, 71–84 is not evidence of learning.**
  The answer is copyable or constant. Treat those stage accuracies as
  uninformative, not as progress.
- **7 stages have exactly one possible answer** (78.8, 20.7, 29.4, 29.5, 29.6,
  29.7, 29.10) — 100% accuracy there is guaranteed and meaningless.
- **Band 29 cannot be fixed by a rewrite**: it draws 1 of 1–2 pre-checked JSON
  fixtures and prints a status field. 5 of its 10 stages have a single fixture,
  so a second answer is structurally impossible at any seed.
- Do not use these bands to gate curriculum progression or to claim capability.

#### `gen_em` was UNDERSTATED on negative answers (grader bug, FIXED 2026-07-25)

`normalize_answer()` did not fold **U+2212 MINUS SIGN** onto ASCII `-`. Trace
renderers emit U+2212 (the notation contract demands one minus glyph); generator
`.answer` strings come from Python's `str()` and carry ASCII. **46 stages in
bands 36–84 teach U+2212 throughout the derivation and then grade against
ASCII — including 36.1/36.2/36.5/36.9, and the live run is at 36.9.** A model
emitting the glyph it had just been shown scored **zero** on those items despite
being mathematically correct.

That this was a comparator bug rather than a real error rate is corroborated by
`certification/certifier.py`, which *already* folded the glyph — the cert path
treated them as equal, the grading path did not.

Fixed in `core/text_norm.py::fold_dashes` (6 dash variants), called from
`normalize_answer` and both certifier sites. **Grader-only change; no training
data moved, so the frontier freeze is untouched.** Consequence for reading
history: pre-fix `gen_em` on negative-answer stages is a floor, not the true
value — do not compare pre- and post-fix accuracy on those stages without
re-scoring.

### Known correctness bugs (data is currently wrong, still deferred)

- ~~133 band-63 questions contain unexpanded `{{FIND_QUERY}}`~~ **CORRECTED
  2026-07-25.** The original diagnosis (`radian_bridge.py:95` `spin_slots={}`)
  was wrong: `spin_slots` is dead metadata the spinner never reads, and the
  training path DOES spin (`datasets/synthetic.py:396`,
  `shard_manager.py:417`), so `{{` never reached training data. It appeared
  only in `Problem.question_template`, which is what the sample dump and every
  audit harness read — so the *audit surface* was broken, not the corpus.
  FIXED anyway (raw template is now final text). **The real, broader defect it
  exposed:** the shared query banks are not position-aware —
  `CONVERT_QUERY` contains `"Turn into"`/`"Represent as"` (→ *"Turn into the
  angle 30° into radian measure"*) and every `FIND_QUERY` entry is capitalised
  (→ *"For t=11π/6, Discover ref angle and signs"*). That ungrammatical output
  DID reach training and affects **any** generator using these slots
  mid-clause, not just band 63. `language/banks/queries.py` is unfixed —
  needs a curriculum-wide sweep.
- 68.6 `max_cut` trace contradicts its own answer (`constrained_discrete.py:797`
  hardcodes `best_mask=010` while `:799` emits computed `011`).
- Band 29 names the wrong theorem on refuted draws (`formal_bridge.py:296-297`
  uses `spec.theorem`).
- 24.4 questions strip the `*`, rendering `4*12*a*b` as `412ab`.
- 44.4/44.6/45.2/45.6 assert a negative value for a squared quantity with a ✓.
- `check:` lines verifying a different instance than the one solved (15.8, 15.9,
  15.12, 15.14); band 21 has **no** independent verification in any of its 300
  `check:` lines.

### Wrapper-that-wraps-nothing: 19 stages are 3 generators

Six band-23 stages are 5-line subclasses of band-16 generators overriding only
`stage` (`theorem_families.py:1327+`); four band-34 stages wrap one
`_equivalence_lane` (`boolean_logic.py:134-173`); nine band-22 stages share
`_AlgebraExpansionBase` (`algebra/olympiad_expansion.py`). Before adding a
"new" stage, check it does not already exist under another name.

### Process lessons (apply to NEW work now)

- **Certification proves the answer is right, not that the trace derives it.**
  Any new verified-generator family needs a *learnability* gate too, not just a
  correctness gate.
- **A quality detector must scan every pre-answer line.** Two of my own prior
  fixes were found incomplete because the detector checked only the lines we
  suspected: the 27.x verdict-leak fix merely relocated the leak from `goal:` to
  `prove_leaf: … family=geo_<verdict>_27_N`, and the fused-arithmetic sweep
  missed 32.1/32.3.
- **`goal == answer` in proof stages** is acceptable *only* when some
  intermediate line holds a value not derivable from the question by
  substitution (24.6 passes; 24.7/24.13/24.1/24.3/24.5/24.9 fail). Otherwise the
  10–15× answer weighting lands on a copy operation.
- `generated_samples/dsl_rewrite/dump.py`'s band filter skips **63–70**; use
  `_dump6370.py` for that range or those stages stay invisible.
- Step tokens `<|0|>`–`<|9|>` **wrap after 9** by design
  (`core/formatter.py:24`) — a >10-line trace legitimately repeats `<|0|>`.
  Not a bug; do not "fix" it.

## Signal-to-Noise Convergence Theory

The fundamental principle driving all data generation and curriculum design decisions.

**Signal-to-Noise Ratio (SNR) determines convergence speed.** Every token in training data is either signal (advances the model toward the generalized solution) or noise (forces memorization of irrelevant patterns). Maximizing SNR is the single most impactful lever for reducing training time.

**Three-Stage Learning Model:**
1. **Weak Generalized Solution (WGS)** — Initial important insights encoded. The model captures the rough structure.
2. **Memorization** — When signal is insufficient to reach SGS directly, "helper weights" are recruited to handle specific failure modes. These become noise that must later be shed.
3. **Strong Generalized Solution (SGS)** — Full generalization. The model has internalized the complete solution. This is grokking.

When signal is strong enough and solution space small enough, the model transitions WGS → SGS *without memorization*. This is why our curriculum stages converge in minimum eval windows (600 × 6 = 3,600 steps) on well-designed stages.

**Practical implications for data generation:**
- **Pure symbology in scratchpads** — Every natural language word is noise. `gcd(8,12)` with the text "gcd" is noise; `\gcd(8,12)` as LaTeX is signal (it's a mathematical operator, not an English abbreviation).
- **No magic jumps** — A step that skips computation (e.g., `a/b ÷ c/d = result` with no reciprocal flip shown) forces the model to memorize the mapping rather than learn the operation. Each step must show exactly one transformation.
- **Commutative coverage** — Training on `a op b = c` without `b op a = c` makes the reverse literally out-of-distribution. Including both operand orders produces faster convergence AND a more robust SGS. Proven: >90% accuracy on held-out order vs 99.99% on trained order.
- **Shape variety** — Mixed operand shapes (e.g., `### × #` alongside `### × ###`) are within the same SGS but provide more signal by covering more of the solution space.
- **Carry notation** — Adding `C:0011100` carry masks to addition reduced convergence from 120k to 25k steps. One signal addition, 5× improvement. This is the power of SNR.
- **Granular solution spaces** — Breaking a large problem into granular sub-curricula with high SNR each is faster than training on the full space at once. Stage 2 went from 800k to 261k steps through curriculum refinement.

**Key metrics that reflect SNR:**
- Fast graduation (minimum eval windows) = high SNR
- Slow convergence with eventual grokking = low SNR, memorization phase needed
- Permanent stall = signal insufficient for the solution space

## Blind Spots and High-SNR Trace Contract

Since you’ve only verified through Stage 4, I would treat Stage 5+ as **implemented surface area, not trusted curriculum** yet.

The blind spots are mostly these:

1. **Trace spec is ahead of verification.** Stage 2/4 have a real trace language: carry vectors, borrow vectors, sign rules, decimal shift/restore, decomposition, partial products. Stage 5 needs the same kind of explicit trace grammar before training, not just “solve the equation.”
2. **Algebra needs invariant-style traces.** For Stage 5, every line should preserve equation equivalence: isolate target, apply inverse op to both sides, reduce, check. If the trace just jumps from `3x + 7 = 22` to `x = 5`, it loses the main learning signal.
3. **Proof math is not represented yet.** Olympiad-level work needs tactics: cases, invariants, contradiction, induction, extremal principle, pigeonhole, modular reductions, substitution chains, lemma selection. Current generators are mostly computation/answer extraction.
4. **Synthetic geometry is a major hole.** Current geometry is coordinate/measurement-heavy. Olympiad geometry needs incidence relationships, angle chasing, cyclic quadrilaterals, power of a point, similar triangles as proof objects, Ceva/Menelaus, inversion/homothety.
5. **Competition stages are empty in the main registry.** Stage 11/12 are configured, but `for_stage(11)` and `for_stage(12)` returned zero generators in my audit. That is a real path gap.
6. **Evaluation is too exact-answer centric.** “AIME accuracy” is useful, but we also need transfer probes: same tactic, different surface; same answer, different reasoning; malformed traces rejected; adversarial near-misses.
7. **Language enters too late.** Word problems appear as a Stage 11/12 idea, but parsing mathematical intent from prose should ramp gradually much earlier, once symbolic skill is stable.
8. **No theorem/tactic bank as first-class curriculum.** Plans mention topics, but olympiad readiness needs reusable micro-skills: “complete square to expose nonnegativity,” “take mod 3,” “pair symmetric terms,” “construct auxiliary point,” etc.
9. **Stage topology is inconsistent past 6.** There are Stage 7 substage configs where registry lookup does not cleanly find exact generators for `7.1`-`7.7`; no run configs beyond `stage6_full.yaml`.

On the trace question: yes, I understand what makes the Stage 2/4 traces high SNR.

The key pattern is that each line exposes hidden state the model would otherwise have to infer. In the samples I generated, good traces do this:

- choose the next executable subexpression
- expose sign state before magnitude work
- decompose multiplication into place-value partials
- show carry/borrow vectors explicitly
- convert decimals to integer arithmetic
- restore decimal places only after integer computation
- keep each line as one causal transformation
- make the final answer a consequence, not a jump

For Stage 5, the equivalent high-SNR trace should look more like:

```text
$7x - 18 = 3x + 14$
$7x - 3x = 14 + 18$ [move_terms]
$4x = 32$ [combine]
$x = 32 ÷ 4$ [isolate]
$x = 8$ [result]
$7(8)-18 = 38$, $3(8)+14 = 38$ [check]
```

That `check` line matters. It turns algebra from answer production into equation-preserving reasoning. For later stages, we need the same philosophy but with tactic-level labels: `case_split`, `mod_reduce`, `apply_vieta`, `angle_chase`, `construct_auxiliary`, `bound_by_amgm`, `induction_step`.

So the next deficit before Stage 5 is not “more generators.” It is a **Stage 5 trace contract**: exact allowed operations, what hidden state must be surfaced, how to verify each line, and what counts as a low-SNR jump.

## Natural Language vs Trace DSL Rule

Question language should be heavily spun. This is where parsing robustness belongs: vary "find/determine/compute", reorder givens, swap point names when valid, and phrase theorem conditions multiple ways.

Scratchpad traces should stay canonical. Do **not** word-spin trace lines into natural-language prose; that creates brittle target entropy for autoregressive next-token learning. The model should learn a stable internal proof/program format.

For geometry and later proof-heavy stages, add signal by expanding trace structure, not by adding prose. Prefer compact symbolic proof-state lines:

```text
<|1|> given: cyclic(ABCD)
<|2|> goal: BD
<|3|> use: ptolemy(ABCD)
<|4|> AC·BD=AB·CD+BC·DA
<|5|> 1,000·BD=600·600+800·800
<|6|> BD=1,000
```

This is the guiding split:
- **Natural language is an input distribution problem.**
- **Traces are a canonical symbolic proof-state DSL.**

The trace DSL should be Lean-shaped without being Lean yet: `given:`, `goal:`, `use:`, `fact:`, `equation:`, `substitute:`, `solve:`, `check:`. This teaches the model to map messy natural language into stable proof-state atoms, and later those atoms can become Lean statements or theorem applications.

Bad geometry trace pattern:

```text
<|1|> since ABCD is cyclic, use Ptolemy
```

Better geometry trace pattern:

```text
<|1|> given: cyclic(ABCD)
<|2|> use: ptolemy(ABCD)
```

The current Stage 11 geometry additions are acceptable theorem-execution seeds, but the next refinement should add this fact-extraction/theorem-selection layer. Step count should rise because semantic state is exposed, not because narration was added.

## Key Training Concepts

**Answer Token Weighting:** Tokens inside `<|A|>...<|/A|>` tags are weighted higher (typically 10x) to prioritize correct answers over format tokens.

**Grokking:** The model exhibits delayed generalization - memorization happens first, then sudden jump to true understanding. Tracked via `gen_em` (generative exact match) metric. In our framework: WGS → Memorization → SGS. Strong signal can skip the memorization phase entirely.

**Teacher Forcing:** The only training mode. One forward pass on ground-truth
inputs, a weighted negative log-likelihood, one optimizer step
(`src/mmc/training/teacher_forcing.py`). The adversarial variant this
was named for, and the student-forcing, fast and hyper modes beside it, were
deleted in Spec 01 Step 2. A config that still carries a `professor_forcing:`
block is rejected by name rather than silently downgraded.

**Checkpoints written before 2026-09-14** pickle the retired trainer config
class and do not load. Convert one with
`scripts/migrate_checkpoint_trainer_config.py`; it writes a `.migrated.pt`
beside the original and verifies every kept tensor.

**The package was `olympiad_data` until 2026-11-30** (now `mmc`; note
`.agents/notes/implemented/architecture/2026-11-30-package-rename-to-mmc.md`).
Older checkpoints pickle `olympiad_data.*` and load through the import alias in
`mmc/legacy_names.py`, the one home of every pre-rename spelling. Never write a
new artifact under an old name.

**Tests that need locally built data** (band 85 IR pool, ReAct sources) skip on
a clone without it: loaders raise `mmc.core.local_data.LocalDataMissing` and
`tests/conftest.py` reports it as a skip. A training run still fails loudly.

## Configuration Files

- `configs/mmc_120m.yaml`: Main model config (~120M params)
- `configs/runs/`: Run configuration presets (stage2_debug, stage2_full, etc.)
- `configs/curriculum/smollm2_staged_{ideal,practical}.yaml`: the SmolLM2
  phased schedules (A DSL pass, B tool pass per band, C recovery; practical =
  B only, no replay). Held-out loss graduation and step caps; see
  `src/mmc/curriculum/CLAUDE.md` and `src/mmc/runs/CLAUDE.md`.
  Every new sibling stage must be listed in a sibling fragment, or
  `tests/curriculum/test_schedule_compose.py` names it as unscheduled.
- `requirements.txt`: Python dependencies

## Key Metrics (WandB)

Primary: `gen_em` (exact match), `gen_answerable`, `tf_accuracy`
Secondary: `repeat@3` (degeneration), `memory_loss`, `gradient_norm`

## Environment Notes

- Flash attention does NOT support RTX 5090 (falls back to standard attention)
- Uses StarCoder2-15b as base tokenizer with 17 special tokens added (4 structure + 3 control + 10 step tokens; final vocab 49,169 — verified formatter.py:374-402)
- Triton kernels available for optimized attention paths
