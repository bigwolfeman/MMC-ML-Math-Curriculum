# Stage 27.4 "unlearnable" — root cause: ungrounded operator (+ magic mod-jump)

**Date:** 2026-07-23
**Trigger:** Live run `morph-seed-d512-warmup-all-v2-newgrammar` (PID 50303, wandb
`bdapt8d5`) stuck on stage **27.4** (`geo_directed_angle_27_4`): certified-holdout
answer accuracy oscillating **0.80–0.96, mean ≈ 0.867**, never locking to 1.0 →
never graduating. The maintainer's read: "the final couple of steps are a magic step."

## Root cause (the dominant one): an information-theoretic accuracy cap

The generator picks `op = rng.choice(("+","-"))` per instance, but **1 of the 4
question templates omitted the operator**:

```
"Recompute directed_angle(x) from angle(l,m)={a}° and angle(n,p)={b}°."   # no {op}!
```

"...from A and B" never says sum or difference. The trace then commits to a
specific `±`, so on those questions the model can only **coin-flip the operator**.

**Measured (N=2000, old generator):**
- ungrounded (operator absent from question): **24.0%**
- operator split when ungrounded: 256 `−` / 224 `+` = a genuine coin flip
- theoretical cap if model guesses: `0.76·1.0 + 0.24·0.5` = **0.880**
- observed certified-holdout mean: **≈ 0.867**  → near-exact match

This is not a capacity or SNR problem — it's an **unguessable bit** in the input.
No amount of training crosses ~88%. The live GENERATION FAILURE dump confirmed it:
model predicted `)-` prob 0.537 vs expected `)+` prob 0.463 at the operator token —
a coin flip — while nailing the operator-disclosing templates at ~1.0.

## Secondary (the maintainer's intuition): the mod-180 magic jump

The trace jumped `derive_property: x=(A° op B°) mod 180` straight to
`check: final directed_angle(x)=E°`, collapsing **two** ops (raw ±, then the ±180
wrap) into one leap. The model had actually learned this (grounded questions ≈1.0),
but it's still a magic jump and worth decomposing for a cleaner/faster SGS.

## Fix (both, in `_build_27_4`, proof_machinery.py)

1. **Ground the operator in every template.** Template #4 rewritten to include
   `{op}` (givens-first phrasing keeps surface variety):
   `"Given angle(l,m)={a}° and angle(n,p)={b}°, recompute directed_angle(x)=angle(l,m){op}angle(n,p) mod 180."`
2. **Decompose the reduction** into one-transformation lines using the whitelisted
   canonical `eval:` op (NOT `reduce:` — that prefix is not in
   `traces/strategy.py::STRATEGY_DSL_PREFIXES` and refutes C0):
   ```
   derive_property: equation=x=(74°+124°) mod 180
   eval: 74°+124°=198°           # raw arithmetic
   eval: 198°-180°=18°           # single modular wrap (only when raw∉[0,180))
   check: final directed_angle(x)=18°
   ```
   a+b∈[0,358] → ≤1 subtraction of 180; a−b∈[−179,179] → ≤1 addition. Exactly one
   wrap step, and its presence/absence is now a visible, learnable signal.

The oracle (`certification/oracles/geometry.py::_directed_angle_check`) keys only off
`given:` / `derive_property: equation=x=(…) mod 180` / `check:` and recomputes
independently, so the inserted `eval:` lines don't disturb C2.

## Verification (real cert path, N=800)
- ungrounded operator: **0/800** (was 24.0%)
- cert accepted / C2+: **800/800**
- tamper answer→999: rejected (not C2) **800/800** (oracle still binds)
- distinct answers: 177; wrap step shown when needed: 395/800 (~49%)
- Tests: `test_stage27_geometry_verified_goal` + `test_geometry_proof_oracles`
  30 passed/1 xfailed; `test_computational_trace` + `tests/traces/` 163 passed.

## Operational note (IMPORTANT)
The running job imported the OLD generator at launch; **the fix only takes effect on
restart**. No on-disk shard cache exists (RAM shards, generated fresh per run), so a
resume from the latest checkpoint regenerates 27.4 correctly:
```
./.venv/bin/python src/train_olympiad.py --hydra trainer.eval_every=400 \
  trainer.sample_every=800 trainer.batch_size=48 trainer.max_steps=9000000 \
  +trainer.resume=checkpoints/morph_seed_d512_warmup_all_v2_newgrammar/step_4670000.pt \
  curriculum=stage1_joint_then_full_warmup_all \
  run.name=morph-seed-d512-warmup-all-v2-newgrammar \
  run.checkpoint_dir=checkpoints/morph_seed_d512_warmup_all_v2_newgrammar
```

## Reusable detector (generalize this)
**The maintainer (2026-07-23): the `plateau ≈ grounded·1 + ungrounded·0.5` match is a BAD
detector — real training accuracy is too sensitive/noisy (LR, batch/eval variance)
to trust that a plateau number equals a computed cap.** Use it at most as a loose
"go look" hint, never as proof. The reliable, training-independent signals are:

1. **Static groundedness scan** (no model): for each k-way choice the trace commits
   to (operator/branch/selection), check whether the QUESTION discloses it. If a
   fraction of instances omit it, the trace is committing to an unguessable bit.
   This is a pure data-audit — deterministic, exact, no training noise.
2. **Generation-failure token dump**: a failure at a specific operator/choice token
   with ~0.5/0.5 top-2 probabilities is the model telling you the bit is absent.

This is DISTINCT from the answer-collision and answer-distribution scans — those
catch guessable *answers*; this catches an ungrounded *intermediate operator/choice*.
The static scan (#1) is what should be added to the audit harness, not the plateau
arithmetic.

## Not done / unverified
- Training-loop effect unmeasured (data properties proven; learning curve is the maintainer's
  restart to confirm graduation past 88%).
- Did NOT audit sibling stage-27 generators (27.1/2/3/5…) for the same
  ungrounded-choice pattern — recommended follow-up.
