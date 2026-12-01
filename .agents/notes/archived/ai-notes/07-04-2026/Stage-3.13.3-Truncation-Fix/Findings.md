# Stage 3.13.3 (and 3.13.4) Truncation + SNR Fix — 2026-07-04

## Symptom
MORPH seed (d=512, morph_math run, wandb suzrn0r3) mastered 2.1→3.13.2 cleanly
(45 graduations) then **stalled ~50k steps on 3.13.3** ("3-op all operations"
fractions). AIME eval oscillated 0.88↔1.0 — it *could* hit 1.0 but never 3
consecutive perfect evals (the graduation bar). wandb `aime/num_truncated`
spiked from flat-zero → nonzero at the stall. Lots of truncated generations.

## Root cause (diagnosis, all measured on real generator + StarCoder2 tokenizer)
NOT a wrong-answer bug — math verified **0 mismatches / 3000 samples**. Three
compounding data/config problems:

1. **Hard truncation vs the 512 model ceiling.** MORPH seed `max_seq_len=512`;
   wrapper caps generation at `512 − prompt_len` (`morph_seed_wrapper.py:436`),
   and shards truncate to 512 in TRAINING too (`shard_manager.py:736,755`).
   Original 3.13.3: tok p95=513, max=621, **~5% over 512** with a stub prompt
   (more with real prompts). Over-length samples lose their `<|A|>` answer tail
   in both training (answer-token supervision gone) and eval (can't emit answer).
2. **Difficulty cliff.** denom≤30 × 3 add/sub ops, no cross-fraction LCD
   reduction ⇒ LCDs blow up multiplicatively. Max integer in trace hit 332,775;
   step count ~2× stage 3.13.2.
3. **SNR trace bugs** (violated the trace contract): (a) operand-drop — after a
   ×/÷ sub-term resolves, the pairwise left-fold showed only `= cur op next`,
   dropping trailing operands from view for ~6 steps; (b) hidden reduction —
   `Fraction(6,8)` auto-reduces to 3/4 but the `6/8→3/4` step was never shown;
   (c) LCM `(d/gcd)×d2` hides the `d/gcd` division (left as-is; mild at capped denom).

The tail (worst case = 3 chained *different-denominator* add/sub) is what blew
length. That's a 3.13.1 skill repeated, not 3.13.3's "mixed ops" identity.

## Fix (code)
- `generators/config/fraction_stages/advanced.py`: 3.13.3 + 3.13.4 tiers get
  `denom_pool=_FRIENDLY_DENOMS(2,3,4,5,6,8,10,12,15)`, `require_mul_or_div=True`,
  `max_trace_chars=435`; denom_max capped (3.13.3: 8/10/12/15; 3.13.4: ≤12).
  NOTE: `generate()` clamps num_operations→3, so 3.13.4's old "4-op" tiers were
  already 3-op; its real added skill is parentheses.
- `generators/fractions/advanced_v2.py`:
  - `_generate_fraction(..., denom_pool=None)` — draw denoms from composite pool.
  - `generate()` — reject-and-resample loop (≤24 tries) on a char proxy
    (`tokens ≈ 1.12·proxy − 19`, σ≈9, calibrated today); guarantees ≥1 mul/div
    when `require_mul_or_div` (mul/div collapse operands cheaply, bounding the
    number of 6-line LCD add/subs).
  - `_generate_pemdas_steps()` — SNR fixes: emit `reduce_operand` line for any
    silently-reducing operand; emit `add_sub_flatten` line (full remaining
    expression) before the left-fold so no operand ever vanishes.

## Verification (real registry, StarCoder2)
| stage | math_bad | tok p99 | max | >512 |
|---|---|---|---|---|
| 3.13.3 before | 0/3000 | ~534 | 621 | ~5-6.8% |
| **3.13.3 after** | **0/4000** | **467** | **493** | **0.00%** |
| **3.13.4 after** | **0/4000** | **465** | **491** | **0.00%** (was 20.9%) |
- 35,000-sample sweep (all substages, difficulty 0.0–1.0): 0 exceptions, 0 math
  mismatches, correct stage IDs. `pytest tests/generators` 331 passed.
- Backward-compat: 3.13.1/3.13.2 lengths unchanged (they don't set new params);
  they gain only the flatten/reduce SNR lines (verified render correctly).

## Resume
- 3.13.2→3.13.3 graduated at **step 326801**; last clean pre-3.13.3 checkpoint =
  `checkpoints/morph_seed_512_math/step_320000.pt` (mid-3.13.2, uncontaminated).
  `step_330000.pt` + `final_step_377363.pt` are INTO the stuck 3.13.3 — do not use.
- Checkpoints store only weights + global_step (no curriculum state); resume
  curriculum position is set by `--start-stage` (decoupled from ckpt).
- Shards are RAM-only (regen from generators each launch) → fix takes effect on
  resume. `data/morph_shards` is the separate MORPH exporter output, unused here.
- Resume cmd: original launch + `--resume .../step_320000.pt --start-stage 3.13.2`
  (re-graduate 3.13.2 on the new trace format, then flow into fixed 3.13.3/3.13.4).
