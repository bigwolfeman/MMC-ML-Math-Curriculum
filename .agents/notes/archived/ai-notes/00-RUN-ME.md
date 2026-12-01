# 🚀 00-RUN-ME — Canonical Training Commands

The commands that actually work, kept where they can't get lost.

---

## ⭐ THE GOLDEN COMMAND (the maintainer's, run many times)

Blueberry baseline, resume into stage 5, log to `imo-4`:

```bash
python src/train_olympiad.py \
  --config configs/olympiad_120m.yaml \
  --fr-seq-len 64 \
  --model blueberry \
  --batch-size 22 \
  --start-stage 5.1 --end-stage 6 \
  --difficulty 1.0 \
  --sample-every 800 \
  --aime-magnitude \
  --eval-every 400 \
  --wandb-project imo-4 \
  --no-professor-forcing \
  --no-lookback 1 \
  --wandb-run-name blueberry-4.1 \
  --run stage5_full \
  --no-neural-memory \
  --resume checkpoints/completed_stage_4.11.3_step_1258001.pt \
  --max-steps 3000000 \
  --max-seq-len 533
```

### Flag legend (verified against `--help`)
| Flag | Meaning |
|---|---|
| `--config configs/olympiad_120m.yaml` | ~120M model architecture config |
| `--model blueberry` | vanilla dense transformer baseline (no neural memory) |
| `--fr-seq-len 64` | free-running seq length for professor forcing |
| `--batch-size 22` | batch size |
| `--start-stage 5.1 --end-stage 6` | train stage 5 only (`--end-stage` is **exclusive** → stops before 6) |
| `--difficulty 1.0` | **deprecated compat flag** — runtime generation normalizes difficulty; effectively a no-op now |
| `--sample-every 800` | generate/log sample completions every 800 steps |
| `--aime-magnitude` | magnitude-based AIME scoring instead of binary correct/incorrect |
| `--eval-every 400` | run eval every 400 steps |
| `--wandb-project imo-4` | wandb project (CLI **wins** over any config/run-config project) |
| `--no-professor-forcing` | disable the adversarial professor-forcing path |
| `--no-lookback 1` | exclude stage 1 (format-only) from review/lookback batches |
| `--wandb-run-name blueberry-4.1` | wandb run name |
| `--run stage5_full` | run config: stage-5 substage list + completion/checkpoint criteria |
| `--no-neural-memory` | disable TitanMAC neural memory (baseline) |
| `--resume checkpoints/completed_stage_4.11.3_step_1258001.pt` | resume weights + optimizer + scheduler from a completed stage-4 checkpoint |
| `--max-steps 3000000` | global step cap |
| `--max-seq-len 533` | max sequence length (dynamic padding still shrinks per-shard) |

**Precedence note (as of 2026-07-03):** wandb project resolves CLI `--wandb-project` >
run-config `wandb_project` > model-config `wandb.project` > default. So the `imo-4`
here overrides everything, as intended.

---

## 🧪 MORPH-Math seed runs (2026-07-03, new)

Uses the `morph_seed` model + the single-file MORPH curriculum (graduation 3-in-a-row)
+ `MORPH-Math` / `MORPH-Math-Test` wandb projects. **Must use `./.venv/bin/python`** —
the fish/system `python` is CPU-only torch and silently fails `morph_seed` registration.

**Full curriculum, stages 2.1 → 10.9** (d512 seed, v2 vocab map, compile on):
```bash
./.venv/bin/python src/train_olympiad.py \
  --run morph_math \
  --config configs/morph_seed_512_math.yaml \
  --model morph_seed
```
> First ~few minutes: one-time `max-autotune` compile warmup + benign SM120
> `No valid triton configs 101376` spam **before** the first step. That is NOT a hang.

**Stage 2 only** (arithmetic, → `MORPH-Math`):
```bash
./.venv/bin/python src/train_olympiad.py \
  --run morph_math_stage2 \
  --config configs/morph_seed_512_math.yaml \
  --model morph_seed
```

**Smoke test** (fast, → `MORPH-Math-Test`) — add a scratch config with `compile_mode: "off"`
for eager (steps in seconds instead of minutes of warmup):
```bash
./.venv/bin/python src/train_olympiad.py \
  --run morph_math_test \
  --config configs/morph_seed_512_math.yaml \
  --model morph_seed --max-steps 30
```

### Gotchas
- **`morph_seed` ⇒ `./.venv/bin/python`** (registration silently fails otherwise).
- **Smoke tests: set `compile_mode: "off"`** (eager). `max-autotune` is the fast path
  for real runs (~29.8 ms/step) but its warmup is minutes — wrong for a short test.
- **Vocab map**: `morph_seed_512_math.yaml` uses `data/vocab_map/v2` (V_c=6373, covers
  the full 2–40 curriculum). The plain `morph_seed_512.yaml` uses v1 (V_c=3581) and
  **OOVs at stage 3.12** — do not use it for a >stage-2 run.
- **d768 variant** would need a `_math`-on-v2 config; `morph_seed_768_prelude.yaml`
  still points at v1.

---

## Quick reference: other run configs
- `configs/runs/stage2_full.yaml` … `stage19_full.yaml` — per-master-stage curricula (grad 6)
- `configs/runs/morph_math.yaml` — single-file 2.1→10.9 (grad 3, → MORPH-Math)
- `configs/runs/morph_math_stage2.yaml` — stage 2 only (grad 3, → MORPH-Math)
- `configs/runs/morph_math_test.yaml` — 3-stage smoke (→ MORPH-Math-Test)
- `configs/runs/stage2_debug.yaml` — 3 substages, 50 steps each (generic smoke)
