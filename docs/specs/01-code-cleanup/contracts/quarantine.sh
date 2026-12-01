#!/usr/bin/env bash
# Step 0 quarantine proof (docs/specs/01-code-cleanup.md §3.8).
# Moves the Step 1/2 packages out of src/, proves the core imports without
# them, and moves them back whether or not the import succeeded.
set -u
cd "$(git rev-parse --show-toplevel)"
PY=./.venv/bin/python
Q=/tmp/claude-1000/step0-quarantine
mkdir -p "$Q"

declare -A MAP=(
  [src/titans_core]="$Q/titans_core"
  [src/models/titans_core]="$Q/models_titans_core"
  [src/titans_jepa]="$Q/titans_jepa"
  [src/models/mulberry]="$Q/mulberry"
  [src/training]="$Q/training"
)

restore() {
  for src in "${!MAP[@]}"; do
    [ -d "${MAP[$src]}" ] && mv "${MAP[$src]}" "$src"
  done
}
trap restore EXIT

for src in "${!MAP[@]}"; do
  [ -d "$src" ] && mv "$src" "${MAP[$src]}"
done

if $PY -c "import sys; sys.path.insert(0,'src'); import models, train_olympiad, olympiad_data.training, olympiad_data.rl"; then
  echo "G-quarantine: core imports with ${#MAP[@]} packages removed: PASS"
else
  echo "G-quarantine: FAILED (exit $?)"
fi
