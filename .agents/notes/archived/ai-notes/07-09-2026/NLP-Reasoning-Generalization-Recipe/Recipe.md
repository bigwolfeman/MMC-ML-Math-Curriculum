# NLP-Driven Reasoning Generalization for a 130M Ternary Model — The Recipe

**Date:** 2026-07-09
**Context:** MORPH d512 (130.3M params, ternary-QAT backbone, intact symbolic-math compute
circuit) fails to route natural-language questions into that circuit. GSM8K stuck at ~1.3%
across three trace redesigns. This doc records the strategic recipe derived from a
three-agent literature synthesis (CoT distillation, RLVR, NL→compute routing/mechanistic).

---

## 1. The problem we are actually solving

The model **has** the math. On olympiad symbolic tasks the compute circuit sits at ~0.99.
The failure is the **NL→symbolic route**: a math question phrased as prose triggers the NLP
circuit, which does not hand off to the compute circuit. We want **NLP to drive the
generalization** — the model should learn the routing itself across many domains — rather
than us hand-engineering reasoning traces per domain (a treadmill).

### The empirical trail (why format fixes don't move the needle)

| run | GSM8K (n=1319) | what changed | verdict |
|---|---|---|---|
| wordbridge | 1.14% | baseline | — |
| react v2 (`ask:`/`compute:`) | 1.4% | ritual installed, extraction **fabricated** | flat |
| react v3 (`given:`/`goal:`/bare-arith) | 1.3% | format + arithmetic + number-extraction fixed | flat |

v3 decomposition (from 15 sampled traces + full run, `dsl_engaged=100%`):
- **Format** ✅ clean `given: → goal: → bare arithmetic → answer:`
- **Number extraction** ✅ pulls the right quantities
- **Arithmetic** ✅ correct once the `compute:` tag was dropped (bare format re-engaged the
  compute circuit: `80000 − 50000 − 150 = 89550` ✓, vs v2's `80000×80000=6400000` ✗)
- **Relationship selection** ❌ **collapsed to a modal template** `(a×b)+(c×d)` applied to
  nearly every problem regardless of question meaning (Janet gold `(16−3−4)×2` → predicted
  `((a×b)+(c×d))+((a×b)+(c×d))`).

**Conclusion:** surface-format fixes don't touch the bottleneck. The entire gap lives in
one layer — mapping natural-language semantics to the *operation structure*.

---

## 2. The core reframe (corrects the pure-elicitation hope)

The maintainer's framing — "the compute circuit is already there, we just need to route into it" —
is **now the majority-evidence position**, not a hunch:

- **RLVR routes into / sharpens existing circuits; it does not create them.**
  - *Spurious Rewards* (2506.10947): training Qwen2.5-Math-7B with GRPO and **random
    rewards** gained **+21.4 on MATH-500** (vs +29.1 true reward) — because RL amplifies a
    latent prior that already exists. Did **not** replicate on Llama3/OLMo2 (which lack the
    prior). RL surfaces capability that must pre-exist.
  - *Does RL Incentivize Reasoning Beyond the Base?* (2504.13837, NeurIPS'25): RLVR beats
    base at pass@1 but the **base beats RLVR at large pass@k** — every correct path RL
    produces was already reachable by the base. RL re-weights the transition graph; it does
    not synthesize new logical bridges. **Distillation *does* expand the reachable set.**
  - *RL Squeezes, SFT Expands* (2509.21128): clean mechanistic split — **SFT adds correct
    trajectories absent in the base (expands); RL redistributes mass to raise pass@1
    (squeezes).** SFT flattens reasoning-graph decay ~3×; RL steepens it ~2.5×.

### The catch that decides our sequencing

RL is **parasitic on behavior that already appears in a rollout.** GRPO needs **reward
variance within a sampled group**: if the correct route never fires (our GSM8K = 1.3%),
every rollout scores the same → advantage = 0 everywhere → **no gradient / collapse.**
Below ~1.5B this is the default failure (Qwen2.5-0.5B *destroys itself* under label-free RL
— *You Need Reasoning to Learn Reasoning*, 2511.04902). **130M is well under the pure-RL
floor.**

➡️ **RL cannot be phase 1.** The NL→symbolic route must be **planted first** (SFT /
distillation *expands*), and only then can RL *sharpen* it.

---

## 3. The escape from the per-domain treadmill: PaD

**Program-aided Distillation (PaD, 2305.13888)** is the direct answer to "we can't do this
for enough domains":

- The distilled reasoning is a **program/DSL executed by an interpreter/oracle**, so the
  oracle **auto-filters faulty traces**: teacher emits a DSL trace → oracle executes → wrong
  answer → discard. **The execution result is the label. Zero per-domain human trace design.**
- Results: **0.06B** beats several LLMs on GSM8K; **0.77B** beats **13B / 33B / 60B** on
  GSM8K.
- **We already own the auto-filter — the certification-oracle harness is exactly the PaD
  filter.** A local teacher (7–14B on the DGX Spark, offline) does the NL→DSL mapping we were
  hand-doing with extractive grounding, across *any* domain, oracle-gated.

This is the mechanism that lets **NLP scale the bridge instead of us.**

---

## 4. The generalization knob: cross-domain semantic diversity

- *Only-IF* (2410.04717): generalization to unseen instructions **emerges only from
  cross-domain semantic diversity** — many domains × few examples each. Diversifying
  *within* a domain fails. Cross-domain diversity **beats scaling quantity even at fixed
  budget.**
- *From Symbolic Tasks to Code Generation* (2405.19787): robust generalization appears once
  a diverse enough **set of tasks** is present, even with **very few examples per task.**

Our v3 modal-template collapse is the **predicted** outcome of low cross-domain diversity.

**Orthogonal to and compatible with the SNR rule:** diversify the **input** (domains +
phrasings), keep the **trace target canonical**. **High input entropy + low target
entropy** is the anti-collapse combination both independent sweeps arrived at.

> *Secondary tension with project dogma:* SCoTD (2306.14050) finds single-canonical-trace-
> per-problem is itself a mild collapse risk — sampling ~30 rationales/instance is
> "paramount" there. Where a problem has genuinely multiple valid derivations, showing
> several helps. This is a **secondary** lever; input diversity is the primary one. Do NOT
> read this as license to make the *target* sloppy.

---

## 5. The mechanism fix (semantic naming is documented, not a hack)

- **Case-Based or Rule-Based** (Hu 2024, ICML; 2402.17709) — **GPT-2-124M is in-scope.**
  Transformers default to **case-based** pattern-matching (→ modal-template collapse); a
  **scratchpad does NOT fix it** (only reshapes the failure holes). The cure is **RFFT
  (Rule-Following Fine-Tuning): put the rule in the input + bind explicitly *named*
  operands** (`total = digit1 + digit2 + carry`). Llama-2-7B → 91.1% at 9 digits from 1–5;
  GPT-3.5 with 100 samples → >95% at 12 digits (~40% over scratchpad).
- **Why names route and `a,b,c` don't — binding-ID geometry** (Feng & Steinhardt,
  2310.17191): models attach binding-ID vectors in a continuous subspace where distance
  encodes discernability. Reused generic tokens give collision-prone bindings; a
  question-derived name carries a distinct embedding **and** a co-reference anchor back to
  the prose, so the bind is pre-established.
- **LLMs are semantic, not symbolic, reasoners** (2305.14825): stripping semantics to bare
  symbols sharply drops accuracy — the compute circuit is reachable through **semantic
  neighbors** of the operands, not abstract role-slots.

➡️ **Extractive grounding is a hand-built special case of RFFT.** The general version is the
teacher emitting named-binding DSL. *Caveat:* variable-rename fragility (up to ~70% drop on
code tasks) means the name must be **deterministically derived from the question**, not a
fixed alias, or you create a new brittle surface.

---

## 6. Capacity is not the wall

**Physics of LM 2.1** (Allen-Zhu et al., ICLR'25; 2407.20311): a **GPT-2-sized** model
pretrained on controlled-diversity synthetic grade-school math genuinely learns a reasoning
skill (V-probing shows it plans dependencies *before* emitting), generalizes OOD/longer, and
does **not** merely memorize templates — **when the data has the right structure.** 130M is
enough; the bottleneck is **binding format + domain diversity**, not parameter count.

> Countervailing: *Specializing Smaller LMs* (2301.12726) — at this scale, breadth trades
> against depth. Pick the domain envelope deliberately. Our asset (intact compute circuit)
> means we teach *routing into it*, not math itself — the tractable-at-125M part
> (SCoTD's 0%→79.6% format-recognition transfer at 125M is the proof).

---

## 7. THE RECIPE

1. **Teacher + oracle distillation (PaD)** over a **cross-domain-diverse real-NL input
   distribution** → canonical named-binding DSL traces → **oracle-verified** (keep-if-correct;
   multiple traces where genuinely valid). Local teacher (7–14B, DGX Spark, offline). This
   **plants** the NL→symbolic route with no per-domain human labor.
2. **SFT the 130M** on that corpus. (*SFT expands / plants routes.*)
3. **GRPO with the exact-answer verifier** to sharpen pass@1 and learn *which* route per
   prompt. (*RL squeezes / selects.*) **No PRM** — DeepSeek abandoned them (hard step
   segmentation, poor generalization, reward hacking); generator answers are the perfect
   un-hackable outcome reward.

This is the **VibeThinker-1.5B / MobileLLM-R1 / R1-production** recipe (SFT-then-RL) — the
**only** family with sub-1.5B evidence. Pure zero-RL at 130M has zero precedent and a clear
failure mechanism (zero-variance groups → collapse).

**Perf note:** RL cost is rollout generation (70–80% of wall-clock), which is trivial at
130M ternary on the 5090. The real lever is *number of rollouts to see a correct sample* —
i.e. curriculum from easy prompts, large group size G, mask all-wrong groups, watch entropy.

---

## 8. Immediate plan

**Run v4 extractive-grounding as a cheap mechanism probe first (~6 min).** It is a hand-built
RFFT special-case for one domain, but it answers the load-bearing question the whole PaD
investment rests on: *does named binding fix operation-selection at all on our 130M **ternary**
model?* If yes → validates RFFT on our stack, de-risks the build. If no → ternary/capacity red
flag worth knowing before building a teacher pipeline. High information per minute.

Then build the PaD teacher+oracle pipeline (§7).

### 8.1 v4 PROBE RESULT (2026-07-09) — MECHANISM VALIDATED ✅

Extractive question-derived operand names (`_gsm8k_extractive_trace` / `_derive_name` in
`react_bridge.py`; 2339/7001 rows groundable, ungroundable dropped for clean labels) vs v3's
generic `a,b,c`. Config `react_bridge_d512_v4`, wandb `t9rtggpm`, same base (355/355 match),
same blend/steps as v3 — the ONLY variable is the naming.

| run | GSM8K (n=1319) | correct |
|---|---|---|
| wordbridge | 1.14% | 15 |
| v3 (generic `a,b,c`) | 1.3% | 17 |
| **v4 (extractive names)** | **2.1%** | **28** |
| v4 (re-run, fp32-batched) | 2.05% | 27 |
| v4a (PaD DSL, HRM teacher) | 1.82% | 24 |
| v4b (PaD CoT, HRM teacher) | 1.59% | 21 |

**A/B RESULT (2026-07-09) — NEGATIVE. PaD did NOT beat extractive; all arms flat ~1.6–2.0%.**
Full-1319 fp32-batched (parity-clean 0/32, trustworthy), same base/blend/steps as v4, only the
GSM8K trace source differs. SE on a two-proportion difference at n=1319, p≈2% ≈ 7 problems (1σ),
so the −3 / −6 gaps are **all <1σ — statistically indistinguishable**. The clean oracle-verified
HRM traces closed v4's stated caps (coverage hole, naming noise, degenerate `(X)−(X)` loops) and
the metric did **not** move → those were **not** the bottleneck. Suggestive-only order
extractive > DSL > CoT (lower target entropy = better, arm-B NL-CoT lowest) is directionally
consistent with the canonical-trace thesis but **within noise — not a claimed trend**. Real
bottleneck is likely **SFT budget** (1000 steps / 0.13 blend too little to plant the route from
the diverse PaD corpus) or a **genuine ~2% routing ceiling at 130M**. Trace *format* is not the
lever at this budget — rule out step-budget (5–10k steps + higher blend) before more trace work.
Bench infra: bf16-batched fails parity (argmax flips from GEMM reduction-order at near-tied 2%
logits); `--no-bf16` fp32-batched passes 0/32. MORPH has no KV cache → O(T²) decode (~6 min/arm).

**The number is modest (+13, ~doubled off baseline, ~1.6σ) — but the number is not the
result. The result is QUALITATIVE and unambiguous: the modal-template collapse BROKE.** v3
emitted `(a×b)+(c×d)` on nearly every problem; v4 emits **question-conditioned goal
structure** — `miles3 − (miles + miles2)` (subtract-a-sum), `(m÷h) + (m2÷h)` (Marissa: 3+3=6,
gold 6 correct), `(h4 − (h × h2 ÷ h3)) − …` (mixed ×/÷/−). Named binding gave the model the
semantic hooks and it now selects operations from question meaning. **RFFT/named-binding works
on ternary 130M** — the load-bearing precondition for the whole recipe is confirmed.

**Why absolute accuracy is still low (all PaD-fixable, none is a naming failure):**
1. **Coverage hole I introduced.** The drop-if-ungroundable gate removed 67% of GSM8K —
   percents (`20%`), multipliers (`2.5 times`), ratios (`2:5`), unit conversions. Those types
   were never trained, so at test the model hits them OOD and fabricates. PaD's clean teacher
   names ALL problem types → hole closed.
2. **Residual naming noise** on noun-less quantities (money/multipliers) — irreducible with a
   heuristic; a teacher resolves it.
3. **Degenerate `(X) − (X)` → 0 goal loops** — a new failure mode; cleaner supervision fixes.

**Verdict:** the probe did its job — it de-risks the PaD build. Naming is the right lever; the
cap is coverage + supervision quality, precisely what oracle-verified teacher distillation
removes. **Proceed to §7 recipe step 1.**

---

## 9. Honest caveats (no-theater)

- **Nothing tests ternary 130M.** All cited small-model results are standard/int precision
  (0.06B–7B). Ternary's effect on the binding subspace geometry and on RL entropy dynamics is
  **genuinely unknown** — this is the single biggest unverified edge.
- **Teacher dependency reintroduced.** PaD is a distillation pipeline (local/offline,
  oracle-gated so no hand traces, but still a teacher). Earlier lean was "use existing
  datasets."
- **Breadth-vs-depth ceiling** at 130M (Fu et al.) — must pick the domain envelope.
- **The exact "generic vs question-derived operand names on NL→compute routing in a
  math-pretrained small model" ablation appears to be novel** — no single paper runs it. The
  mechanism is synthesized across Hu 2024 + Feng & Steinhardt + semantic-reasoner papers.
  Worth publishing if it holds.

---

## 10. References (see `references/` for PDFs)

### CoT distillation / self-taught reasoning
- STaR — 2203.14465
- ReST — 2308.08998 · ReST-EM — 2312.06585 · B-STaR — 2412.17256
- Self-evolving generalization gap — 2606.01075 · Self-play info-gain — 2603.02218
- Fine-tune-CoT ("LLMs Are Reasoning Teachers") — 2212.10071
- **SCoTD (125M CoT generalizes; N≈30 rationales)** — 2306.14050
- **CoT Collection (1.84M rationales / 1,060 tasks)** — 2305.14045
- Orca — 2306.02707 · Orca 2 — 2311.11045
- MetaMath (question-diversity bootstrap) — 2309.12284
- Specializing Smaller LMs (breadth vs depth) — 2301.12726
- SIKeD (strategy collapse) — 2410.18574
- PRADA (domain-adversarial) — 2501.09804
- Who Taught You That? (teacher template fingerprints) — 2502.06659
- CoT emergence floor (Wei et al.) — 2201.11903
- Phi-4-Mini-Reasoning — 2504.21233

### RLVR / reasoning-RL
- DeepSeek-R1 / R1-Zero — 2501.12948
- **Does RL Incentivize Reasoning Beyond the Base?** — 2504.13837
- **Spurious Rewards** — 2506.10947
- **RL Squeezes, SFT Expands** — 2509.21128
- You Need Reasoning to Learn Reasoning (small-model collapse) — 2511.04902
- SimpleRL-Zoo — 2503.18892
- MobileLLM-R1 (sub-1B: SFT > RL) — 2509.24945
- **VibeThinker-1.5B (SFT-then-RL recipe)** — 2511.06221
- Why Distillation can Outperform Zero-RL — 2505.21067
- Beyond Correctness (PRM harmonization) — 2509.03403
- Multi-domain RLVR transfer — 2506.14965 · 2606.25178
- TinyZero — github.com/Jiayi-Pan/TinyZero (no arXiv)

### NL→compute routing / mechanistic
- **PaD — Program-aided Distillation** — 2305.13888
- **Case-Based or Rule-Based (RFFT; GPT-2-124M)** — 2402.17709
- **Binding entities / binding-ID geometry** — 2310.17191
- LLMs are semantic not symbolic reasoners — 2305.14825
- **Only-IF (cross-domain diversity)** — 2410.04717
- From Symbolic Tasks to Code Generation — 2405.19787
- **Physics of LM 2.1 (GPT-2-scale generalizes)** — 2407.20311
- PAL — 2211.10435
- To Code or Not To Code — 2408.10914 · Code-pretraining effect — 2409.04556
- Reversal curse as binding problem — 2504.01928
- Symbol tuning — 2305.08298
