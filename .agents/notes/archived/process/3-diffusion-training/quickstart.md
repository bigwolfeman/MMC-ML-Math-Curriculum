# Quickstart: Diffusion Training Infrastructure

## Prerequisites
- Python 3.10+
- PyTorch 2.x with CUDA
- Existing Olympiad-AI dependencies (`pip install -r requirements.txt`)
- No additional dependencies required (DFM implemented from scratch)

## Smoke Test (Diffusion)
```bash
# Train mulberry on stage 2.1 (basic addition) for 100 steps
python src/train_diffusion.py \
    --config configs/mulberry_88m.yaml \
    --start-stage 2.1 \
    --max-steps 100 \
    --batch-size 32 \
    --no-wandb

# Expected: loss decreases from ~10.8 (ln(49152)) toward ~5-6 within 100 steps
```

## Smoke Test (AR — regression check)
```bash
# Verify existing AR training still works after refactor
python src/train_olympiad.py \
    --config configs/olympiad_120m.yaml \
    --start-stage 0 \
    --max-steps 100 \
    --batch-size 32 \
    --no-wandb

# Expected: identical behavior to pre-refactor
```

## Full Diffusion Training
```bash
python src/train_diffusion.py \
    --config configs/mulberry_88m.yaml \
    --start-stage 0 \
    --answer-weight 10.0 \
    --eval-every 200 \
    --checkpoint-every 5000 \
    --num-sampling-steps 64

# Monitor with WandB:
# - diffusion/loss: denoising CE loss (should decrease)
# - diffusion/corruption_level: average t sampled (should be ~0.5)
# - gen_em: exact match from diffusion sampling (will be 0 initially)
```

## Key Differences from AR Training
| Aspect | AR (train_olympiad.py) | Diffusion (train_diffusion.py) |
|--------|----------------------|-------------------------------|
| Forward | input_ids → shifted logits | corrupt(tokens, t) → predict clean |
| Loss | CE on next token | CE on corrupted positions |
| Generation | Token-by-token (KV cache) | Iterative parallel denoising |
| Attention | Causal (triangular mask) | Bidirectional (full) |
| Eval | Autoregressive sampling | Diffusion sampling (64 steps) |
| Forcing | Teacher/professor/student | N/A |
| Memory | TitanMAC neural memory | N/A |
