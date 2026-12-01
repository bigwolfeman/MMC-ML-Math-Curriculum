# MORPH vs Blueberry A/B — architectural memorization finding (2026-07-03)

## The experiment
Size-matched A/B on stage 2.1 (2-digit addition + carry vector), **matched LR/vocab/
curriculum/width/depth**: d512, 8 layers, v2 compact vocab (V_c=6373), peak LR 3e-4
(cosine), batch 32, 4000 steps, `--no-professor-forcing`, eager+kernels.
- morph: `--run morph_math --config configs/morph_seed_512_math.yaml --model morph_seed`
- blueberry: `configs/blueberry_d512_match.yaml --model blueberry --no-neural-memory`

## Result — MORPH memorizes, blueberry groks
| Step | MORPH AIME | Blueberry AIME |
|---|---|---|
| 400 | 0.76 | 0.24 |
| 800 | 0.88 | 0.72 |
| 1200 | 0.88 | 0.84 |
| 1600 | 0.76 | 0.96 |
| 2000 | 0.68 | **1.00** |
| 2400-3200 | 0.72 (stuck) | 1.00 |

**Smoking gun: MORPH train loss = 0.0000 at step 3200, but generation AIME stuck at 0.72.**
Classic memorization-without-generalization (WGS→Memorization, never→SGS). Blueberry
transitions to SGS (100% gen) by step 2000. **At matched LR this is ARCHITECTURAL, not
the LR** (the 3e-3→3e-4 fix was still correct — 3e-3 caused a worse post-warmup crash —
but 3e-4 does NOT rescue morph's generalization). Failure is always on the **carry vector**
(`C:` line); format/echo/answer-structure all perfect. MORPH also ~3.2x slower
(740 vs 2850 samples/s; ~23 vs ~89 step/s at batch 32).

## Params (verified by inspection, NOT inferred) — answering "is it the bigram?"
MORPH d512 @ V_c=6373 = **42.7M** total; **13.1M is vocab-dim**, blueberry final ~23M.
- **NO bigram table exists** (`bigram_hash_vocab: 0` → disabled → not allocated). Not the bigram.
- Input embedding is **hybrid**: `embed.hybrid.euc_embed` (6373,384)=2.45M +
  `embed.hybrid.lor_embed` (6373,128)=0.82M = 3.27M (lorentz_fraction 0.25 → 128 lor/384 euc).
- **3× `value_embed_tables`** (6373,512) = 3.26M each = **9.78M**, all UNTIED (distinct storage).
- Output head: **TIED** (no separate vocab param).
- (My earlier "4 untied embeddings" was WRONG — it's 1 hybrid input + 3 value tables, output tied.)

## What the value_embed_tables DO (morph/model/transformer.py:532-543, 596-604, 614-644)
"**Value embeddings**" = token-value injection (modded-nanogpt speedrun trick).
`n_ve = min(3, n_prelude) = 3` separate `nn.Embedding(vocab, d)` tables, each paired with a
`ChannelInject(init_scale=0.0)`. At **prelude layers 0,1,2** (`_ve_layer_map=[0,1,2]`),
`_apply_ve` does a FRESH lookup of `input_ids` → d-dim signal → **additively injects it into
the CONTEXT CHANNEL slice** (`_ctx_start:_ctx_end`) of the HC carrier. init_scale=0 → silent at
init, learned in. Purpose: give the first 3 layers repeated direct access to raw token identity
instead of relying on the residual stream to carry it. (Additive alongside x0-skip and bigram;
merged into one injection term for HC perf.)

## Hypothesis (NOT yet proven)
3 private full-vocab lookup tables feeding the first 3 layers = a lot of token-conditioned
"shortcut" capacity right at the input. For a compositional task (carry), that's exactly what
lets a model memorize token→output associations instead of learning the algorithm — fits the
loss-0/gen-stuck signature. Blueberry has none of this (single tied embedding) and groks.
**Prime ablation: n_ve = 0 or 1, re-run the A/B, see if MORPH starts generalizing.** Also
interp the carry circuit directly. Value embeddings are usually HELPFUL for convergence, so
this is a hypothesis to test, not a proven cause.

## Configs/artifacts
- LR fix landed: `configs/runs/morph_math.yaml` + `morph_math_stage2.yaml` → 3.0e-4 (was 3e-3
  = 10x, carried from blueberry stage configs; run-config LR overrides model cfg).
- `configs/blueberry_d512_match.yaml` — reusable size-matched control.
- Logs: scratchpad `morph_3e4.log`, `blueberry_ab.log`.

## Value-embedding ablation launched (2026-07-03)
Added a config knob `n_ve` to control the number of value-embedding tables:
- `MORPHConfig.n_ve: int | None = None` (transformer.py) — None → historical
  `min(3, n_prelude)`; explicit int caps it. Line 533 honors it. Backward-compat
  (None reproduces the pinned growth seed bit-identically).
- `MorphSeedConfig.n_ve: Optional[int] = None` + threaded into `to_morph_config()`.
- **GOTCHA (footgun):** train_olympiad.py forwards morph_seed model-config keys
  through a WHITELIST `_MORPH_SEED_CFG_KEYS` (line 176). Any model.* yaml key NOT
  in that tuple is SILENTLY DROPPED — the model falls back to factory defaults.
  Had to add "n_ve" there. First launch built n_ve=3 (130.3M throwaway / would-be
  42.7M) because the key wasn't whitelisted. Verify param count in the log, never
  trust the yaml alone. The model is built TWICE: full-vocab throwaway (49169) then
  recreated at compact vocab (6373) — BOTH sites take the whitelist.
- Verified (CPU): n_ve=0 → 0 tables, 32.67M total (−9.79M value params) vs
  n_ve=3 baseline 42.70M. Forward pass clean, finite logits.
- Ablation run: `--run morph_math --config morph_seed_512_math_nve0.yaml
  --model morph_seed --no-professor-forcing --max-steps 4200`, project MORPH-Math,
  tags nve0/ablation. Throughput ~720 samples/s = SAME as n_ve=3 → value embeds
  are NOT the speed problem (confirms prediction; slowness is HC/retention/ternary).
  Early AIME: s300=0.60, s400=0.52 (baseline n_ve=3 s400=0.76 — lower early is
  expected, removed a convergence aid). Decisive window 2000-4000: grok=cause found,
  stall≈0.72=not it. RESULT PENDING.

## RESULT: value-embedding hypothesis FALSIFIED (2026-07-03)
n_ve=0 did NOT rescue generalization. Same memorization signature, tables removed:
- Train Loss=0.0000 (NLL 0.0000) at step 4200, but gen AIME oscillates 0.48–0.80.
- BEST AIME across the whole run = 0.80; evals ≥0.9 = **0**; never groks; 0 graduations;
  ends on stage 2.1. Baseline n_ve=3 stalled the same way (~0.68–0.88, stuck ~0.72).
- Throughput unchanged (~800 samples/s) → value embeds cost params, not time.
CONCLUSION: the value_embed_tables are NOT the memorization shortcut. The mechanism
lives deeper in the MORPH core. Biggest UNCONTROLLED difference vs the grokking
blueberry = **ternary QAT backbone + int6 embeds** (blueberry is fp). QAT is a known
grokking-suppressor (discretized weights → rougher landscape, can't reach the sharp
SGS basin). NEXT CUT: ternary off (`ternary: false`, `embed_quant: off`) — does
full-precision MORPH grok? Then HC (hc_streams:1) and retention (retention:false).

## Checkpoint forensics (2026-07-03) — CPU, 3 ckpts @ ~4000 steps
nve0 vs nve3-baseline vs blueberry(grokked). Loaded morph via real model (346 tensors
load clean; the other 346 "missing" are _compiled_model shadow copies — share storage).

### FINDING 1 — GLA retention branch is DEAD (speed-only cost)
Both `ret_gate` (prelude.1, coda.1) sit at logit −5.91 → **sigmoid 0.0027**, UNMOVED from
init (−6). GLA runs full q/k/v/g/r projections + chunked scan every forward, then scales by
0.003. Pure compute, ~zero contribution. Turn `retention:false` → free speedup, no learning loss.

### FINDING 2 — CMS pruning NOT active yet
All 16 `_prune_mask` = 1.000 active. Not a capacity killer at 4200 steps (still costs
per-forward block-score EMA compute, minor).

### FINDING 3 (HEADLINE) — Ternary QAT structurally corrupts the MLP backbone
Effective-ternary vs fp-master relative distortion ||W_eff−W_master||/||W_master||:
- **MLP (16 tensors): mean 0.422**   ← the carry arithmetic lives here
- x0/inject (8): 0.514   lm_mixer: 0.995 (near-random)   embed int6: 0.030 (fine)
- Attention: FP, untouched (attn_proj_quant off; uniq=130906 confirms).
- **Ternary floor on random N(0,1) = 0.513** → the ~0.42 is INHERENT to ternary, not a
  training pathology. The generalizing carry circuit is simply NOT on the ternary lattice.

### UNIFICATION (the maintainer's "speed & perf are related" — CONFIRMED, one root cause)
**Ternary QAT of the MLP backbone produces BOTH symptoms:**
- SLOW: fake-quant (abs/mean/compare/sign/mul) on every MLP+inject+lm weight every forward
  = elementwise-kernel storm (the "~8k unfused kernels" from the perf note).
- CAN'T GROK: STE tunes smooth fp masters but the forward computes a ternary function ~42%
  away. Model MEMORIZES (loss→0 fitting coarse ternary MLPs) but the SHARP generalizing
  carry solution is unrepresentable on the ternary grid → never groks. Blueberry (FP) groks
  because its MLPs can express the exact carry function.
Secondary slow-only: dead GLA retention, CMS scoring, HC Cayley (3 iters).

### DECISIVE NEXT TEST (tests BOTH halves at once)
`ternary:false` + `embed_quant:off` (+ optionally `retention:false`), same 4200-step A/B.
Predict: morph GROKS to ~1.0 AND speeds up. If it groks → root cause = quantization; the
seed's QAT regime (not the architecture) is the problem — grok in FP then QAT-finetune, or
rethink ternary for small-model grokking. If it still stalls → HC/attention core, ablate next.

## DECISIVE: ternary code churn (fable's test, 2026-07-03) — CONFIRMED + stronger than predicted
Compared nve3 baseline ckpts step 3924 vs 4000 (76 steps apart, both train loss ~0):
- **Ternary MLP code-flip rate = 0.6572, EXACTLY the random-chance baseline (0.6572, ratio 1.00).**
  The discrete ternary function the MLPs compute is STATISTICALLY DECORRELATED between the two
  checkpoints — fully rewritten every ~76 steps (an eval window).
- **Shadow (fp master) weight drift = 1.41 ‖Δw‖/‖w‖ over 76 steps** — the masters are on a
  massive random walk, NOT converged, despite loss=0.
- γ (per-tensor scale) drift tiny (0.004), threshold-hug mass 10% — so churn is driven by the
  big shadow random-walk, not just threshold hugging.
MECHANISM (fable, confirmed): grokking = weight-decay migrating weights along the zero-loss
manifold to the low-norm generalizing circuit, function changing CONTINUOUSLY. Under ternary
STE the effective fn only changes at ±0.5γ crossings (discrete jumps, reverted). Basin
migration is mechanically unavailable → trapped at memorization. Here it's worse than "stuck":
the fp walk + ternary snap = a NEW random ternary function every eval → gen accuracy OSCILLATES
0.48–0.80 (not a plateau) = the code-churn signature. Blueberry (fp) groks because its MLPs move
continuously to the sharp carry circuit.

FABLE'S CAVEAT (honest): ternary OWNS the learning failure, but the 3.2× slowness is SPLIT
(attention CCA/CSA/HCA machinery + HC Cayley + dead GLA + per-forward fake-quant). Predict
ternary-off recovers only ~1.3–1.8× of speed, not all. At seq≈52 the HCA compressed branch has
0 blocks (m=128>S) yet still pays its apparatus — a pure tax. Don't promise ternary-off fixes speed.

## Next tests (ready; GPU was busy — The maintainer on RL 30m)
1. PRIMARY: `ternary:false` + keep int6 embeds, same 4200-step A/B. Predict groks→1.0 + partial
   speedup. (If groks+no speedup → learning=ternary, speed=machinery, still clean.)
2. A′ (nearly free, fable): strip parametrizations on the STUCK ckpt (promote fp shadows to plain
   weights), bf16 finetune a few hundred steps. Groks immediately → shadow was near the basin, the
   ternary snap was destroying it every forward. Most direct confirmation, ~0 cost.
IMPLICATION for growth transplant (ternary is load-bearing): straight ternary-from-init may be
unlearnable-past-memorization on sharp-threshold tasks. Fix = quant WARMUP (train fp→grok, THEN
enable QAT), or per-group-64 γ + EMA-frozen scale to kill the detached per-tensor coupling.

## ⚠️ RETRACTION (2026-07-03, later): the code-churn measurement above is INVALID
The two ckpts compared (final_step_3924 vs final_step_4000) are from DIFFERENT RUNS —
FP attention weights between them have cos_sim ≈ 0.000 (completely different models).
Each `final_step_*.pt` in that dir is the final save of a separate run; I compared across
runs. The 0.657-flip-equals-random and the "141% shadow drift" are artifacts of that —
RETRACTED. Also: checkpoints/morph_seed_512_math_nve0/final_step_500.pt (525MB) is from
the BOTCHED first nve0 launch (n_ve=3 model, wrong size) — do not use it as an nve0 ckpt.
STILL VALID (single-ckpt, lineage-independent): ternary MLP distortion ~0.42 vs fp master,
dead GLA gates (0.0027), lm_mixer 0.995, CMS masks 100% active, attention FP.
STATUS: fable's basin-lock mechanism = hypothesis (source-reasoned), NOT yet measured.
To redo validly: resume ONE run, save two ckpts ~100 steps apart at loss≈0, then compare.
LESSON: always verify ckpt lineage (compare an FP tensor, cos_sim>0.99) before any
cross-checkpoint dynamics claim.

## ROOT CAUSE FOUND (2026-07-03, late): GLA GroupNorm causality leak
FP arm result first: fp (ternary:false, embed_quant:off) did NOT grok — best 0.80, same
oscillation. **Ternary FULLY exonerated (learning AND speed: ~745 samples/s = ternary's ~740).**

Then the discriminating experiments (scratchpad/tf_vs_gen_probe.py, fp ckpt, 100 fresh
stage-2.1 problems via the REAL generator/formatter/tokenizer/ShardManager):
- TEST A: teacher-forced exact-match **100/100**; generation **60/100** (same model, same
  problems). Massive tf-vs-gen divergence — matches the 0.6 eval band exactly.
- TEST B (causality probe): corrupt ONLY future tokens (sum/answer digits) → logits at
  positions BEFORE the corruption move by up to **17.9** (4 argmax flips). NON-CAUSAL.
  (Wrapper docs measured ~4e-4 at init — the trained model amplified the channel ~40,000x.)
- TEST C: ret_gate → -30 ⇒ leak = exactly 0.000 (retention is the ONLY leak channel) and
  tf accuracy COLLAPSES 100→17/100. The model's entire tf competence rides on the leak.

MECHANISM: morph/model/gla.py:127 `o = self.gn(o.transpose(1,2)).transpose(1,2)` — comment
says "GroupNorm over channels" but nn.GroupNorm on [B,C,S] normalizes over channels AND THE
WHOLE SEQUENCE AXIS. Every position reads future statistics; the answer appears later in the
sequence; the optimizer routed "prediction" through the leak instead of learning the carry.
Train loss→0 + low eval loss (both teacher-forced, leak present) + gen stuck ~0.6 (future =
pads at gen time, crutch gone) + never groks (no pressure to learn the real algorithm) + no
prior ablation mattered (retention ON in every arm; value-embeds/ternary irrelevant).
Blueberry = strictly causal → forced to learn the algorithm → groks. ALSO corrects my earlier
claim: "GLA dead, retention:false = free speedup, no learning loss" — WRONG. The branch looked
dead (gate 0.0027) but was load-bearing via downstream amplification.

FIX (intended semantics, position-local per-token norm like reference GLA):
  B,S,C = o.shape; o = self.gn(o.reshape(B*S, C)).reshape(B,S,C)
Any MORPH checkpoint trained with retention ON is compromised (leak-reliant) — do not
transplant them. MORPH repo parity/loss-trace gates will need re-baselining after the fix.

CONFIRMATION RUN (in flight): fp + retention:false (leak never exists) —
0.68@200 / 0.80@300 / **0.92@400** — no morph arm ever exceeded 0.88 before. Blueberry-shaped.

## PERF PASS (2026-07-03, post-GLA-fix): padding was the elephant
noret confirmation run final: **7 grok graduations in 4200 steps (2.1→2.8, all 1.000)**.

Decomposition at real stage-2.1 shapes (B=32, T=52, fwd+bwd, perf_probe.py):
- morph pad→256 (old): 54.5 ms/step (587 samples/s)
- morph pad→64:        21.4 ms/step (1497 samples/s)  ← **padding waste was 2.55×**
- blueberry (no pad):   9.5 ms/step (3355 samples/s)  ← remaining machinery gap 2.24×
Kernel census (pad-256): ~3,100 launches/step, no dominant kernel — HC kernels ~6ms,
CCA kernels ~6ms, long elementwise tail (389 bf16 copies!). That tail is the 2.24×.

WHY THIS IS SHIPPABLE NOW (and wasn't before): the GLA causality fix made pad length a
pure perf knob. Verified: same-length different-pad-CONTENT → max|Δ|=0.00 (content-blind,
also re-proves the GLA fix end-to-end w/ fused kernels). pad-64 vs pad-256 differ by
~7.5e-3 fused / 8.2e-4 eager = shape-dependent kernel numerics, benign. T=330 (partial
HCA block at pad 384) fwd+bwd clean.

SHIPPED: `seq_pad_multiple: 64` across configs/morph_seed_512_math*.yaml.
END-TO-END (real train_olympiad path, fp_noret, 150-step smoke): **~2,400 samples/s,
was ~830 → 2.9×**. Morph now ~85% of blueberry's in-training speed.
Remaining 2.24× machinery gap = MORPH-repo work: HC kernel cost, CCA kernels, the
~3k-launch elementwise tail (torch.compile still blocked by window-kernel/dynamo issue).

## Kernel↔compile composition (2026-07-03, late night)
Census first (pad-64 fused-eager step): custom kernels 4.1ms (25%) + GEMMs 4.0ms (25%) +
**eager glue 8.2ms (50%, 2,818 launches)**. Compile beats our kernels by fusing the GLUE,
not by beating the kernels.

Work landed in MORPH repo (all default-off / no-op by default; both test suites green):
1. `kernel_fence` decorator (_eager_flag.py) replaces 13 hard `@torch.compiler.disable`
   fences across 8 kernel modules. Default = fence ON (bit-identical behavior).
   `MORPH_DYNAMO_FENCE=0` → kernels stay INSIDE the compiled graph.
2. dtype pins in CSA/HCA kernels: `(q*scale).to(tl.float32)` etc (6 sites) — dynamo's
   kernel re-trace promotes python-float `scale` to fp64 and poisons tl.dot / loop-carried
   accumulators. No-op in eager; fixes the historical "tl.dot fp64" crash under compile.
3. Known remaining: inductor's generated launcher for _hc_premap kernels mis-passes grid
   args (torch 2.11 nightly bug) → compose with MORPH_HC_FORCE_EAGER=1 (HC falls to eager
   ref, which inductor fuses fine).

MEASURED (B32 S52→64, d512 seed, fwd+bwd+opt):
- fused-eager (shipped today):        21.4 ms  1,497 samples/s
- kernels-in-graph + compile:         19.6 ms  1,630 samples/s  ← composition WORKS but
  kernels are fusion barriers and LOSE per-op at seed shapes
- reference + compile(default):       14.9 ms  2,146 samples/s  ← seed-scale winner
- blueberry:                           9.5 ms  3,355 samples/s
CORRECTNESS: fp32 no-autocast parity eager-vs-compiled(ref): loss Δ=0.00e+00, grad median
3.3e-6, worst 5.6e-5, 0/267 tensors >1e-3 → compiled graph = same math, CERTIFIED. (bf16
autocast shows ~2% median grad deltas = reduction-order rounding, benign — fp32 proves it.)
CONCLUSION: at seed scale run use_kernels=false + compile default (pending hook fix for the
in-loop slowdown, subagent working); kernels + MORPH_DYNAMO_FENCE=0 is for cloud-scale
shapes where the kernel islands win. Old "compile impossible" belief: dead — it was the
self-inflicted fences + the fp64 scale bug, both fixed.

## Eval batching + cuDNN var + hook verdict (2026-07-03, midnight)
1. **Eval generation batched** (compute_aime_accuracy_batch): all 25 prompts right-padded
   into one tensor, stepped together, per-row logits at each row's true length — CORRECT
   only because trailing pad is inert post-GLA-fix. Measured 8.9s→1.3s/eval (6.8x),
   per_sample_correct IDENTICAL. force_per_sample kwarg for A/B. MAC keeps per-sample path.
   The maintainer's live run measured 51% of wall in eval stalls at --eval-every 400 (wandb timestamps).
2. **Hook hypothesis DEAD** (subagent, direct A/B: no measurable difference). Real compiled-
   path killer: `TORCH_CUDNN_V8_API_DISABLED=1` (set by setup_cudnn_flash_attention for
   TitanMAC 5090 SDPA) forces CCA reference F.conv1d onto im2col _slow_conv2d (~55-70% of
   step). Fix: pop the var — RELOCATED from module import (would strip TitanMAC runs; registry
   imports this module in EVERY run) into MorphSeedWrapper.__init__ (verified: registry import
   keeps var, morph build pops). Compiled config E2E: 640 → 2,700-3,600 samples/s.
   PF-off training also no longer materializes unused hidden states (hygiene, not the fix).
3. **kernels-ON config (the maintainer's run) unaffected by the cudnn var** — profiled: slow_conv
   0.0ms set-or-popped (fused CCA conv bypasses cudnn).
4. **The 780-vs-2000 in-train gap: largely MY GPU contention** — benches ran during his live
   run. Datagen exonerated (4.7k-12.5k samples/s standalone; batched tokenization intact
   post agent-recreation, regression test passes).
Suites: 28 passed 2 xpassed. Leak-era fp ckpt scores 0.08 under fixed GLA (confirms
"retention-ON ckpts are dead weights").
