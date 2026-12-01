#!/bin/bash
# Quick test of overfit-2a stage

echo "Testing overfit-2a stage loading..."
python src/train_olympiad.py \
    --start-stage overfit-2a \
    --batch-size 4 \
    --steps 10 \
    --log-every 1 \
    --sample-every 5
