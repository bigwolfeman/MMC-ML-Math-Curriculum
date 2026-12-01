# DSL-Graded RL: Per-Line Deterministic Process Rewards — Design Spec

**Date:** 2026-07-22
**Status:** ⚠️ SUPERSEDED AS REWARD DESIGN (2026-07-23, the maintainer) — see PIVOT below. Retained for the infrastructure map (§3), splitter (§4.1), GRPO fixes (§6), and the grader-as-diagnostics role.
**Companion:** `STP-FORMAL.md` — formal analysis (Fable) of the STP boundary-cosine conformance loss.

---

## PIVOT (2026-07-23): Grade the answer; STP at every numbered step

**The maintainer's call, and the reasoning:** the DSL cascade in the reward loop is structurally anti-NLP — L1 penalizes prose, but the project spine IS the NL transition; RL is exactly where natural language must enter the traces. Worse, valid reasoning of the kind we ultimately want (informal arguments, non-computable proofs) is unverifiable *in principle* by cheap checkers — a verified-gated process channel can never consolidate it. Full formalization (Lean-style pure symbolism) is a separate massive research program. We want emergence; content-policing the process channel caps it.

**New design:**
- **Reward = R_out only** (answer exactness — the one language-agnostic verifier). No per-line reward, no cascade in the loop.
- **Process channel = STP boundary-cosine loss at every `<|k|>` step boundary** — content-blind by theorem (C2), so it conforms FORM (stepwise tube coherence) while leaving step language completely free. The verdict-blindness STP-FORMAL framed as a weakness is the selected-for property.
- **Gating choice (the one open design decision):** default **outcome-gated** (STP triples only from R_out=1 rollouts — valid paths compound in whatever language they're written; the compounding mechanism needs SOME gate and the answer is the only one left), ungated as ablation arm. STP-FORMAL's C4 objection to outcome-gating was measured against the per-step soundness bar this pivot deliberately drops.
- **Hard prerequisite:** RL stage selection filtered by the answer-distribution scan — outcome-only reward + our documented guessable-label base rates (273/728 single-answer; answer-collapse sweeps) = RL farms guessable answers. Only answer-entropy-verified generators get rollouts.
- **Grader demotes to instrumentation** (not discarded): offline soundness-rate telemetry on rollouts (right answers from right math? informal-content growth = desired; refuted-symbolic growth = alarm), refuted-atom probe set as drift canary, SFT data-quality role unchanged.
- **Carries over from STP-FORMAL §4–§6 unchanged:** run segmentation at case:/check:/qed:/answer:, boundary-token final-layer states (no mean-pool, no projector), fp32 cosine upcast, λ_STP low-end sweep with cliff watch, collapse canaries, KL retained (simplified: no trichotomy mask partition; uniform KL, outcome-gated waiver as ablation), reference resets.
- **Experiment 0 is now THE gate** (more critical, not less — STP is the only process channel): does boundary-tube structure exist in a from-scratch d512 model? (a) boundary latent-MSE, (b) outcome-margin probe (do R_out=1 vs R_out=0 rollouts separate in tube deviation at all?), (c) semantic-Lipschitz regression. No training required.

Sections below this line describe the superseded per-line reward design; read them as (a) the infrastructure map, which remains accurate, and (b) the diagnostics vocabulary.
**Idea (the maintainer):** we built a DSL into the agent's traces; grade individual atomic units of generated traces against the hand-written DSL (fuzzily, via a checker cascade) and use that as the RL reward instead of pure final-answer correctness.

---

## 1. Summary

Replace outcome-only RLVR reward with a **two-channel reward**: (outcome exactness) + (per-line deterministic grading of the generated trace against the canonical trace DSL). Each generated line gets a score from a checker cascade — *parses → legal op → grounded → semantically sound* — and each line's score becomes a **token-span credit event**, giving GRPO per-line advantages instead of one scalar broadcast over the whole trajectory.

Why this is unusually cheap for us: the reward function mostly exists. `trace_dsl.py` is the validator substrate, `src/olympiad_data/rl/` is a full GRPO scaffolding (~8.9k lines) whose `CreditEvent`s already carry token spans, and `CompiledRolloutSource` retains `raw_problem` + `certification_report` + `cert_payload` at reward time. The learned-PRM literature's central pain — noisy step labels, reward-model drift, judge unreliability — does not exist for a deterministic checker. Our threat model is narrower and different: **spec-gap hacking** (legal-but-vacuous lines), which our existing no-op/groundedness tooling directly addresses.

---

## 2. Literature grounding (condensed; full report in `LIT-REVIEW.md`)

Design rules we adopt, each with its supporting citation:

| # | Rule | Source |
|---|------|--------|
| 1 | Deterministic cascade as the PRM; no learned PRM | Qwen PRM Lessons (2501.07301: MC step labels systematically noisy); VPRM (2601.17223: rule-based step verifiers beat learned PRMs ~+10pts); StepCodeReasoner (2605.11922: GPT-4o judges steps at ~73% vs 100% for trace checks) |
| 2 | **Never sum raw per-line rewards** — mean or min aggregation | PURE (NeurIPS 2025, 2504.15275): summation-form credit collapses training via step-farming; min-form matches test-time PRM use |
| 3 | Outcome term is mandatory, meaningfully weighted | VPRM ablation (process-only → beautiful reasoning to wrong answers); PURE best mix = process + 0.1× outcome |
| 4 | Two-channel: compute outcome and process returns separately, then combine | PRIME (2502.01456) |
| 5 | Validity ≠ progress — need a no-op/progress guard on top of the cascade | PAV (ICLR 2025, 2410.08146): effective step reward is Δ-success-probability, not standalone correctness; 5–6× sample efficiency in online RL |
| 6 | First-error semantics: credit clean prefix, penalize first failing line, discount after | Save-the-Good-Prefix (2601.18984); OmegaPRM first-error framing |
| 7 | Per-segment span advantages are precedented and more sample-efficient | Fine-Grained RLHF (NeurIPS 2023, 2306.01693); SPO (2505.23564) |
| 8 | Dr.GRPO de-biasing (drop per-response length norm + std norm) and DAPO dynamic sampling (skip zero-variance groups) | Dr.GRPO (2503.20783); DAPO (2503.14476) |
| 9 | **KEEP the KL term** at our scale, with ProRL-style periodic reference resets — the big-model "drop KL" consensus does not transfer to 8M–130M | open-rs (2503.16219: 1.5B KL blow-ups/degeneration); ProRL (2505.24864: KL control + reference resets is what makes long RL work) |
| 10 | Difficulty servo: hold group solve rate ≈ 0.5 via generator stage mix | AdaRFT (2504.05520); DeepSeek-Prover-V1.5's intermediate-success-rate filtering |
| 11 | Expectations: RL sharpens SFT-planted ops; expansion is possible with duration+diversity+KL management. Gate on pass@1 lift AND a large-k pass@k probe to tell which regime we're in | Yue et al. (2504.13837) vs ProRL; **Stream of Search (2404.03683)** — closest precedent: ~250M from-scratch model on symbolic traces, RL solved 36% of previously-unsolved problems |

Caveats: the 2026 papers (VPRM, VeriGate, Save-the-Good-Prefix, StepCodeReasoner) were read at abstract level — re-verify before load-bearing use. Nobody has published RL at 8M–130M; dense-vs-sparse efficiency at this scale is extrapolated. **We are generating that evidence.**

---

## 3. Existing infrastructure (verified vs reported)

Read directly this session (✅ = verified by my own read):

- ✅ `src/olympiad_data/generators/trace_dsl.py` — builder/validator, NOT a parser. Reusable internals: `_OPS` registry (17 ops + `register_op`), `_needs_relation` payload validator, `_prose_run` (>3 consecutive words = prose), `_NUMBER`/`_literals`, `_CITE`, `_validate_groundedness` (incremental known-literal set; given/goal may not introduce literals; others must show a relational symbol), `_validate_citations`, structural rules in `build()` (first=given, one goal in first 3, last=answer, check/qed required, ≤max_lines). All pure string logic. Raises `TraceError` on first violation — RL needs tolerant per-line mode.
- ✅ `src/olympiad_data/rl/reward_routes.py` — `RewardRouteId` enum + signal dataclasses + scorer registry, `RewardBounds.clamp`, `PROOF_PARTIAL_CREDIT` (weighted certified-checkpoint fraction) is the nearest cousin of our route.
- ✅ `src/olympiad_data/rl/loss.py` — `build_grpo_rollout_batch`: one row per `CreditEvent`, token mask from `TokenSpan`, group-normalized advantages ((r−mean)/std), `clipped_policy_gradient_loss` (PPO-clip over credited tokens). `GroupKeyKind ∈ {recipe_stage, route}` only.
- ✅ `src/olympiad_data/rl/schema.py` — `CreditEvent(route, value, policy, phase, mask, token_span)`; `TokenSpan(..., mask_tags)`; `TokenLogprobTrace` with model/tokenizer fingerprints; `SourceProvenance(recipe_id, stage_id, problem_type, seed)` — **no per-task id** (gap).
- ✅ `src/olympiad_data/rl/rollout.py` (partial) — `RolloutTask(recipe_id, problem, answer, stage_id, problem_type, seed)`, `PolicyRuntime` protocol, `ParseResult`.

Agent-reported (spot-check before building on them):

- `rl/` also has: `policy_runtime.py` (`TorchPolicyRuntime.generate` + `_score_completion_logprobs`), `source.py` (`compile_source_tasks` retains `raw_problem` + `certification_report`), `reference_policy.py` (KL anchor), `curriculum.py`, `trainer.py`, `training_loop.py`, `security.py` (answer-echo check), `dsl/graph.py` (declarative RolloutBuilder).
- Certification: `certification/certifier.py` — C0–C4 levels; stages 0–5 → `verify_elementary_trace` (SHAPE ONLY), 6–8/63–70 → `verify_computational_trace` (shape only), domain oracles skipped for elementary/computational bands. **C1 for compute band = metadata self-consistency, not recompute.** Oracles recompute from `Problem.cert_payload` (b64 structured inputs), not from the question text; `oracles/number_theory.py` is the sound-recompute exemplar. Known unsoundness: coverage-only `branch_exhaustive` (proof_graph.py:556, z3_backend.py:154) never verifies arithmetic.
- No-op detectors: `src/olympiad_data/audit/detectors.py::find_semantic_noops` (add_zero/sub_zero/mul_one/div_one/restate_unchanged; pure function over line strings) + `scratchpad/trace_snr/snr_audit.py` (operation-aware identity detection with LaTeX normalization; lift-and-shift quality).
- Trace format: `core/tokens.py` — `<|S|>`, `<|/S|>`, `<|A|>`, `<|/A|>`, step tokens `<|0|>`–`<|9|>` **wrapping modulo 10** at MAX_STEPS=40; `core/formatter.py::_format_structured` renders `<|k|> op: payload` lines. Splitter precedents: `audit/detectors.py:34` step-token prefix regex; `grading.py:413` `extract_answer_from_tags`.
- DSL coverage: 23 generator files import trace_dsl (bands 12–17, 19–20, 23, 30–49, capstone). NOT canonical: 18, 21, 24–29 (oracle-parsed proof surface, foldable via `register_op`), 41–49A, 58–62, word_problems, react_bridge. **Stages 0–11 use the older bare-equation scratchpad style — no `op:` prefixes at all.**

---

## 4. Grader architecture

New module: `src/olympiad_data/rl/trace_grading.py` (+ refactor inside trace_dsl.py). Everything deterministic, no model in the loop.

### 4.0 trace_dsl refactor (P0)

Expose the internals as module-level functions WITHOUT changing the builder API (all 23 generator imports and 16 tests must pass untouched):

```python
# new public surface in trace_dsl.py
@dataclass(frozen=True)
class ParsedLine:
    raw: str
    op: str | None          # None = did not parse as "op: payload"
    payload: str
    cites: tuple[str, ...]
    label: str | None       # fact label if op == "fact"

def parse_line(text: str) -> ParsedLine          # split on first ": ", op-shape check
def check_payload(op: str, payload: str) -> str | None   # _OPS[op] validator, tolerant
def prose_run(payload: str) -> int               # rename of _prose_run
def literals(text: str) -> set[str]              # rename of _literals
```

`Trace.atom/build` become thin wrappers over these. Groundedness/citation validators get tolerant twins that return per-line findings instead of raising.

### 4.1 Continuation splitter (token-level, P1)

Grading needs **token spans**, so splitting happens on `completion_token_ids`, not text:

1. Locate special-token ids for `<|S|>`, `<|/S|>`, `<|A|>`, `<|/A|>`, step tokens (ids known from tokenizer; fingerprint-check against `TokenLogprobTrace.tokenizer_fingerprint`).
2. Scratch region = ids between `<|S|>` and `<|/S|>` (or `<|A|>` if `<|/S|>` missing). Line boundaries = step-token positions (NOT step numbers — they wrap mod 10; also newline fallback for lines the model emits without a step token).
3. Each segment: `(token_start, token_end)` in completion coordinates + `tokenizer.decode(segment_ids)` → text for the cascade.
4. Robustness contract (models will emit garbage): consecutive step tokens → empty line (scored 0); no step tokens at all → newline-split; text after `<|/A|>` → ignored for process reward but triggers a small malformed-tail penalty; missing `<|A|>` → outcome reward 0 via existing `extract_answer_from_tags` behavior (missing tags already count wrong).

### 4.2 Per-line cascade

Each line gets `LineGrade(span, checks, score ∈ [0,1])` from ordered layers — a layer only runs if the previous passed:

| Layer | Check | Weight (initial) | Substrate |
|-------|-------|-----------------|-----------|
| L1 parse | `op: payload` shape, op ∈ stage op set, payload non-empty, payload validator (`_needs_relation` etc.), prose_run ≤ 3 | 0.2 | trace_dsl refactor |
| L2 grounded | literal introduction legal per `_validate_groundedness` semantics (incremental known-set threaded through the trace); citations resolve | 0.2 | trace_dsl refactor (tolerant twins) |
| L3 sound | line's math recomputes (profile-dependent, §4.4) | 0.6 | NEW evaluator / oracle adapter |

`score = Σ weight_i · pass_i` up to first failure (a line failing L1 scores 0 regardless of later layers — they don't run). Weights are Hydra config, not constants.

**Exploration-safety trichotomy (the maintainer, 2026-07-22 — process reward must never punish novelty):**

- **VERIFIED** — passes a layer → collects that layer's bonus.
- **UNVERIFIABLE** — parseable but L3 has no coverage for the line form, or novel-but-legal surface → **neutral (caps at L1+L2 credit, never negative)**. Unverifiable ≠ wrong; this is where exploration lives. A novel correct derivation still wins via R_out + group advantage — it just forgoes the process bonus.
- **REFUTED** — the checker recomputes the line and it is FALSE → this line (and first-error semantics from it) carries the penalty. Being provably wrong is not exploration.

Consequence: R_proc is a **bonus channel floored at neutral**, with negative signal reserved exclusively for refutation. The off-manifold-distance role ("don't drift into gibberish") is NOT R_proc's job — it belongs to the KL-to-SFT-reference term (§6.4), which is the principled density penalty: `−log p_ref` is a token-level nonlinear estimate of the SFT trace manifold (better than any embedding-space PCA — the reference model IS the manifold map), the KL coefficient is the exploration margin, and reference resets let the manifold expand as the policy legitimately improves. A PCA/embedding manifold penalty was considered and rejected for the reward loop: it penalizes atypicality rather than incorrectness (anti-exploration by construction) and rewards typical-but-wrong traces. Embedding maps are kept as DIAGNOSTICS only (§8: rollout UMAP/PCA dashboard for mode-collapse and novel-strategy-cluster detection, off the reward path).

**Trace-level structural score** `S ∈ [0,1]` (separate from per-line): fraction of {first line is `given:`, exactly one `goal:` in first 3, `check:`/`qed:` present, last scratch line before `<|A|>` is `answer:`, line count ≤ stage budget}. Emitted as ONE credit event spanning the whole scratch region with small weight — structure is trajectory-shaped, not line-shaped.

### 4.3 No-op / progress guard (PAV: validity ≠ progress)

A line that passes all three layers but is a semantic identity gets its score **multiplied by 0.1** (not zeroed — leave gradient signal for the direction, kill the farming incentive):

- `find_semantic_noops` patterns (add_zero, mul_one, div_one, restate_unchanged) from `audit/detectors.py`
- normalized-duplicate check against all previous lines in the same trace (`find_normalized_duplicates` logic) — catches "repeat a valid line 20×"
- the snr_audit LaTeX-normalization identity patterns (port from scratchpad — P2)

This is the mitigation for the literature's open problem #6 (spec-gap hacking of deterministic checkers). Our audit tooling is ahead of published work here.

### 4.4 Soundness profiles (L3) — per stage band

**Profile A — compute band (stages 2–8): exact-arithmetic line evaluator.** NEW BUILD, and the certification audit shows why: elementary/computational verification is shape-only today; C1 there is metadata self-consistency, NOT recompute. But these lines are bare equations/transformations (`345 × 20 = 6,900`, `4/15 ÷ 19/12 → 4/15 × 12/19`) — the easiest domain to check soundly. Build a small exact evaluator (Fraction/int arithmetic, comma-stripping, the `→` transformation relation, carry/borrow-vector verification against the stated operands). Candidate substrates to evaluate first: `core/exact_finite.py`, `utils/exact_linear.py`, `math_tools/` (agent-flagged, not yet read). NOTE: compute band has no `op:` prefixes — Profile A skips L1's op check (lines are bare math; L1 reduces to prose-guard + non-empty) and runs L2+L3.

**Profile B — DSL band (12+ where trace_dsl is canonical): cascade L1+L2 always; L3 via oracle adapter.** The adapter substitutes model-parsed steps into a copy of the original `Problem` (keeping its `cert_payload`, question, `numeric_answer`) and runs `build_certification_report`. Two honest limitations to engineer around: (a) oracles verify *named claims* scraped from specific trace lines, not arbitrary lines — so L3 coverage in Profile B is partial, and uncovered lines cap at L1+L2 score (0.4); (b) oracle soundness varies — see gating below.

**Certification-tightness gate (which stages get RL at all):** a stage is RL-eligible for Profile B L3 only if its oracles hold under the tamper bar from the Proof-Band-Trace-Redesign scope (answer-tamper 0/N survives, forged-claim REFUTED). Known-unsound surfaces (coverage-only `branch_exhaustive`) are **excluded from L3** — an RL policy will find and farm exactly those gaps (this is the RL-hardening restatement of the C1<C2 completion project: it graduates from cleanup chore to per-band RL unlock).

### 4.5 Per-stage op sets (P2)

`_OPS` is a single global dict mutated at import time. RL grading needs *per-stage legality* (a `descent_step:` in a stage-12 algebra trace should fail L1). Build `stage_op_sets: dict[stage_band, frozenset[str]]` — derivable by scanning what each band's generators actually emit (the `generated_samples/dsl_rewrite/` census of 728 generators is the data source). Keep it config, not code.

---

## 5. Reward composition & credit assignment

### 5.1 Channels

Per rollout (K samples per question, GRPO group = the question):

- **R_out ∈ {0,1}** — existing `FINAL_ANSWER_EXACTNESS` gate (answer_exact via `<|A|>` extraction + normalize_answer).
- **R_proc ∈ [0,1]** — aggregation over LineGrades with **first-error semantics**: `R_proc = mean(score_i for i ≤ first_hard_failure)` scaled by `(lines_before_failure / total_lines)`; a hard failure = L1 fail or L3-refuted. NEVER a sum (PURE). Config flag `agg ∈ {mean_prefix, min}` for the ablation.
- **R_struct ∈ [0,1]** — trace-level structural score (§4.2), small weight.

Scalar (for logging + group normalization): `R = R_out + λ·R_proc + μ·R_struct`, λ init 0.3, μ init 0.05, both Hydra-configured. λ anneal toward outcome-dominant as stage solve rate rises — flagged EXPERIMENTAL (weakest lit support; rule 3 note).

### 5.2 Credit events (the actual mechanism)

Three event families per rollout, all through the existing `CreditEvent` schema:

1. **Outcome event** — route `final_answer_exactness`, value R_out (group-normalized → advantage), span = whole completion. Exists today.
2. **Per-line events** — NEW route `trace_dsl_line`, one event per line, `value = score_i`, `token_span` = that line's span, `mask_tags = {"trace_line"}`. Advantage refinement = **within-trajectory centering**: `A_i = A_group + β·(score_i − mean_j score_j)`. Centered line rewards sum to ~0 regardless of line count → no "more lines = more reward" gradient (the second anti-farming guard after mean-aggregation).
3. **Structural event** — route `trace_dsl_structure`, value R_struct, span = scratch region.

### 5.3 New reward route (reward_routes.py)

```python
class RewardRouteId(StrEnum):
    ...
    TRACE_DSL_LINE = "trace_dsl_line"
    TRACE_DSL_STRUCTURE = "trace_dsl_structure"

@dataclass(frozen=True, slots=True)
class TraceLineSignal:
    phase: str
    line_index: int
    span_start: int
    span_end: int
    l1_parse: bool
    l2_grounded: bool
    l3_sound: bool | None      # None = no L3 coverage for this line (caps at 0.4)
    noop: bool
    visible_to_policy: bool = False
```

Scorer mirrors `_score_proof_partial_credit`'s shape. Weights come in via the bundle, clamp via `RewardBounds`.

### 5.4 Anti-hacking table (each exploit RL will try, and its guard)

| Exploit | Guard |
|---------|-------|
| Pad many valid lines to farm reward | mean/min aggregation (never sum) + within-trajectory centering + line budget in R_struct |
| Repeat one valid line | normalized-duplicate multiplier (§4.3) |
| Emit valid identities (×1, +0) | no-op multiplier (§4.3) |
| Valid lines, wrong answer ("beautiful nonsense") | R_out mandatory and dominant (λ<1); first-error semantics don't rescue a trace whose answer is wrong |
| Skip scratch, answer directly | R_proc→0 (no lines) and R_struct→0; answer-only may still get R_out — acceptable, it's honest; monitor scratch-length collapse in telemetry |
| Farm oracle spec gaps (branch_exhaustive etc.) | known-unsound surfaces excluded from L3 (§4.4 gate) |
| Leave the grammar entirely (reward desert → noise gradient) | KL-to-SFT-reference keeps policy near the trace distribution; parse-rate telemetry alarm |
| Echo answer into a fake check line | `security.py` answer-echo check extended to scratch lines; check-line requires recomputation match under Profile A |

---

## 6. GRPO modifications (loss.py — all small, surgical)

1. **`task` GroupKeyKind** — canonical GRPO normalizes within K rollouts of the SAME question; current `recipe_stage` pools across questions of a stage, biasing advantages when difficulty varies within a stage. Add `task_fingerprint: str` to `SourceProvenance` (sha1 of question text; `seed` is not guaranteed unique) and `"task"` to `GroupKeyKind`. Default `group_by=("task", "recipe_stage", "route")` — falls back gracefully when K=1.
2. **Std-normalization flag** — current code divides by group std (loss.py:124). Dr.GRPO: this over-weights low-variance prompts. Add `advantage_norm ∈ {mean_std, mean_only}`, default `mean_only`, ablate.
3. **Dynamic sampling** — DAPO: drop groups where all rewards equal (zero advantage variance = zero gradient, wasted compute). Add `skip_degenerate_groups: bool = True` (log the drop rate — no silent caps).
4. **KL + reference resets** — wire `reference_policy.py` KL penalty into the loss (verify current wiring status in trainer.py first — agent-reported, unverified); add `reference_reset_every_n_steps` (ProRL-style re-anchor to current policy).

---

## 7. Rollout scope, model, and curriculum servo

- **Policy:** d512 MORPH seed post-SFT (the NLP-Olympiad-transition spine's current artifact; honest free-run gen_em 0.71 baseline). Rollouts on the 5090; watch the UPS constraint — rollout generation is GPU-bound but bursty, keep CPU-side grading threads modest.
- **Pilot band (Profile A):** stages 2–6 arithmetic/fractions — cheapest rollouts (~52-token sequences at 2.1), soundest checkable lines (after the P2 evaluator exists), model has strong SFT competence → K=8 groups have reward variance.
- **Second band (Profile B):** 12–16 (band_A of the trace-grammar rewrite; exemplar-verified stages first).
- **Difficulty servo (AdaRFT):** the generator registry is a difficulty dial nobody in the literature has — select stage/substage mix online to hold group solve rate ≈ 0.5. `rl/curriculum.py` exists (agent-reported); integrate rather than rebuild.
- **Sampling:** temperature ~0.8–1.0, K=8/question. NEEDS BUILDING: eval paths are greedy-only; `TorchPolicyRuntime` is the integration point for a sampled path with logprob capture (its `_score_completion_logprobs` already exists).

---

## 8. Config & telemetry

- **Hydra** (mandatory per house rules): `configs/rl/dsl_graded_grpo.yaml` — cascade weights (L1/L2/L3), λ/μ + anneal schedule, agg mode, no-op multiplier, K, temperature, group_by, advantage_norm, skip_degenerate_groups, KL coef + reset interval, stage mix / servo target, all model+generation params. Full config dict → wandb on every run.
- **wandb per-step:** R_out rate (== gen_em on-policy), R_proc mean, per-layer pass rates (L1/L2/L3 separately — L1 parse rate is the grammar-drift/reward-desert alarm), first-error depth histogram, no-op rate, line-count distribution (padding canary), scratch-length collapse canary, KL divergence, group advantage variance, dropped-group rate, pass@k (k=1,8) on held-out.
- **Hacking review ritual:** every N steps dump the 10 highest-R_proc/lowest-R_out rollouts to a wandb table — that quadrant is where hacks live.
- **Trace-space diagnostics (off the reward path):** periodic embedding map (PCA/UMAP over pooled hidden states or tf-idf of op n-grams) of K rollouts vs gold traces per stage — watch for (a) mode collapse onto generator templates, (b) novel clusters that are outcome-correct (candidate legitimate strategies → candidates for DSL/L3 coverage expansion), (c) drift clusters that are outcome-wrong (KL coefficient too weak). This is the legitimate home of the manifold-map idea: instrument, not reward.

---

## 9. Implementation phases

| Phase | Work | Files | Depends |
|-------|------|-------|---------|
| P0 | trace_dsl refactor: `parse_line`, tolerant validators, zero behavior change for builder (all 16 tests + 23 generator imports pass) | `generators/trace_dsl.py` | — |
| P1 | Token-level splitter + `LineGrade`/`TraceGrade` + cascade L1/L2 + structural score + no-op multiplier (detectors.py reuse) | `rl/trace_grading.py` NEW | P0 |
| P2 | Profile A exact-arithmetic evaluator (stages 2–8) + snr_audit pattern port + per-stage op sets from the 728-gen census | `rl/trace_grading.py`, `rl/stage_ops.py` NEW | P1 |
| P3 | Reward route + signals + credit-event emission; loss.py: task grouping, advantage_norm flag, dynamic sampling; SourceProvenance.task_fingerprint | `rl/reward_routes.py`, `rl/loss.py`, `rl/schema.py`, `rl/rollout.py` | P1 |
| P4 | Sampled rollout path (K per question, temperature, logprob capture); KL wiring check + reference resets; Hydra config + wandb | `rl/policy_runtime.py`, `rl/trainer.py`, `configs/rl/` | P3 |
| P5 | Pilot experiment (§10); then Profile B oracle adapter + cert-tightness gating for band 12–16 | `rl/trace_grading.py`, `certification/` | P2–P4 |

Testing bar per phase: unit tests for every cascade layer including adversarial inputs (empty lines, doubled step tokens, prose smuggling, no-op farms, mod-10 wrapped step labels); property test that centering makes Σ per-line advantage ≈ 0 under line-count changes; end-to-end grade of (a) 1k gold generator traces per stage → expect ~1.0 (calibration; any gold trace scoring <1 is a grader bug or a generator bug — both actionable), (b) 1k mutated traces (tamper harness) → expect graded degradation.

## 10. Pilot experiment & success gates

Stages 2–6, d512 seed post-SFT, K=8, four arms:

1. outcome-only GRPO (baseline)
2. + cascade reward, mean_prefix agg, trajectory-level (no per-line spans) — isolates reward-shaping value
3. + per-line span credit events — isolates credit-assignment value
4. arm 3 with min agg — aggregation ablation

Gates: (a) steps-to-95% on-policy solve rate per stage — dense arms should dominate baseline (lit predicts it; unmeasured at this scale); (b) held-out trace soundness rate (graded by the same cascade — report it as such, it's not an independent judge); (c) pass@64 probe vs SFT checkpoint (sharpen-vs-plant diagnostic); (d) zero hacking-quadrant findings on manual review at 3 checkpoints. If arm 2/3 don't beat arm 1 here — where the verifier is strongest — the idea dies here, cheaply.

## 11. Open items / honestly unverified

- All `rl/` package internals beyond reward_routes/loss/schema/rollout(partial) are agent-reported — spot-verify `source.py`, `trainer.py`, `policy_runtime.py`, `curriculum.py` before P3/P4. In particular whether the trainer currently *runs* end-to-end or is scaffolding-complete-but-unwired.
- Whether `TorchPolicyRuntime` handles TitanMAC/MORPH memory-state save/restore across rollouts (the eval path needed explicit handling at train_olympiad.py:2779).
- Compute-band trace lines: exact grammar inventory (carry vectors `C:0011100`, borrow vectors, decimal shift/restore) — the Profile A evaluator must cover ALL line forms stages 2–8 emit, else uncovered forms silently cap at L2 (grep the generators + formatter fixtures first).
- 2026 lit numbers (VPRM +6.4 F1 etc.) are abstract-level reads.
- Oracle adapter feasibility for Profile B is design-level; the "substitute steps into a Problem copy" path has not been prototyped.
- Rollout throughput budget on the 5090 (K=8 × batch × O(T²) fallback generation could be slow for MORPH — no KV-cache in the batched canvas path; measure before committing to K).
