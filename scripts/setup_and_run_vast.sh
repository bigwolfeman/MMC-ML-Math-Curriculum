#!/bin/bash
set -euo pipefail

# ==============================================================================
# Vast.ai Training Launch & Background Backup Script (RTX 5090)
# ==============================================================================

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

CHECKPOINT_DIR="checkpoints/morph_seed_d512_repair_rerun_v2"
# Backup target: set these in the environment before running.
BACKUP_HOST="${BACKUP_HOST:?set BACKUP_HOST to the backup server}"
BACKUP_USER="${BACKUP_USER:?set BACKUP_USER to the backup ssh user}"
BACKUP_DIR="${BACKUP_DIR:?set BACKUP_DIR to the remote checkpoint directory}"
SSH_KEY="${SSH_KEY:?set SSH_KEY to the backup ssh private key}"

mkdir -p "$CHECKPOINT_DIR"

echo "=== Vast.ai Olympiad Training Launch ==="
echo "Project Root: $PROJECT_ROOT"
echo "Checkpoint Dir: $CHECKPOINT_DIR"
echo "Backup Destination: $BACKUP_USER@$BACKUP_HOST:$BACKUP_DIR"

# 1. Check Python environment
if [ -d ".venv" ]; then
    echo "[*] Activating .venv..."
    source .venv/bin/activate
elif [ -n "${VIRTUAL_ENV:-}" ]; then
    echo "[*] Using existing virtualenv: $VIRTUAL_ENV"
else
    echo "[!] No virtualenv found. Creating .venv..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    pip install wandb omegaconf hydra-core
fi

export PYTHONPATH="src:${PYTHONPATH:-}"

# 2. Check SSH Key for backup
if [ ! -f "$SSH_KEY" ]; then
    echo "[!] Warning: SSH Key $SSH_KEY not found."
    echo "    To enable automatic checkpoint offload, place your key at $SSH_KEY"
    echo "    or set SSH_KEY=/path/to/key"
    read -p "Continue without backup daemon? [y/N]: " continue_no_backup
    if [[ ! "$continue_no_backup" =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    chmod 600 "$SSH_KEY"
    echo "[*] Starting background checkpoint backup & prune daemon..."
    python3 scripts/backup_and_prune_daemon.py \
        --checkpoint-dir "$CHECKPOINT_DIR" \
        --remote-host "$BACKUP_HOST" \
        --remote-user "$BACKUP_USER" \
        --remote-dir "$BACKUP_DIR" \
        --ssh-key "$SSH_KEY" \
        --keep-recent 2 \
        --interval 120 > backup_daemon.log 2>&1 &
    BACKUP_PID=$!
    echo "[*] Backup daemon running with PID: $BACKUP_PID (logs: backup_daemon.log)"
    trap "kill $BACKUP_PID 2>/dev/null || true" EXIT
fi

# 3. Detect latest available checkpoint in $CHECKPOINT_DIR
LATEST_CKPT=$(ls -t "$CHECKPOINT_DIR"/*.pt 2>/dev/null | head -n 1 || true)
if [ -z "$LATEST_CKPT" ]; then
    LATEST_CKPT="$CHECKPOINT_DIR/final_step_12087526.pt"
fi

echo "[*] Resuming from checkpoint: $LATEST_CKPT"
if [ ! -f "$LATEST_CKPT" ]; then
    echo "[!] Error: Checkpoint file $LATEST_CKPT does not exist!"
    exit 1
fi

# 4. Launch Training
echo "[*] Starting Olympiad-AI training..."
exec python3 src/train_olympiad.py --hydra \
    trainer.eval_every=400 \
    trainer.sample_every=800 \
    trainer.batch_size=48 \
    trainer.max_steps=59000000 \
    +trainer.resume="$LATEST_CKPT" \
    curriculum=stage1_repair_rerun_2026_08_02 \
    run.name=morph-seed-d512-repair-rerun-v2 \
    run.checkpoint_dir="$CHECKPOINT_DIR"
