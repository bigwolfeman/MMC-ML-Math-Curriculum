# Vast.ai Migration & Remote Backup Plan (RTX 5090)

## 1. Remote Backup Server Verification (<backup-host>)
- **Filesystem**: `/srv` on `zp0/srv` (ZFS pool)
- **Available Storage**: **7.1 TB** available
- **Dedicated Backup Directory**: `/srv/backups/olympiad` (owned by `ubuntu:ubuntu`, isolated from other services)
- **Installed Tools**: `rsync` version 3.2.7 installed and verified.

## 2. Vast.ai Instance Requirements (RTX 5090)
- **GPU**: 1x RTX 5090 (32GB VRAM, Blackwell architecture / SM_120)
- **Environment**: CUDA 12.8+ / PyTorch with SM_120 support (e.g. PyTorch 2.6+ / 2.7+). Note: Standard SDPA attention / Triton kernels are used (Flash Attention does not support SM_120).
- **Disk Allocation**: 75–100 GB on Vast.ai instance.

## 3. Data Transfer to Vast.ai
Only the following files are required for the resume run:
- Codebase: `src/`, `configs/`, `requirements.txt`
- Checkpoint: `checkpoints/morph_seed_d512_repair_rerun_v2/final_step_12087526.pt` (~531MB)
- Datasets:
  - `data/stage1_mix/` (~95 MB)
  - `data/morph_shards/` (~3.5 GB)
  - `data/pretrain_mix/` (~2.3 GB)

## 4. Continuous Checkpoint Rsync & Pruning
On Vast.ai:
- Keep the last 2 `.pt` files locally in `checkpoints/morph_seed_d512_repair_rerun_v2/` for instant recovery on restart.
- Background rsync loop pushes all completed checkpoints to `<user>@<backup-host>:/srv/backups/olympiad/morph_seed_d512_repair_rerun_v2/`.
- Prune locally once verified on the backup server to prevent Vast.ai disk saturation.
