#!/usr/bin/env bash
# Per-step gate for Spec 01 (docs/specs/01-code-cleanup.md §2.2).
# Runs the real commands and prints the block that goes into the step's
# commit message. It reports; it does not decide. Every count printed here
# is compared by a human against the baseline in spec §9.3.
#
# Usage: contracts/gate.sh [removed-flag ...]
#   removed-flag: names of CLI flags this step deleted; each is grepped out of --help.
set -u
cd "$(git rev-parse --show-toplevel)"
PY=./.venv/bin/python
GATE_DIRS="tests/generators tests/rl tests/vocab tests/training tests/ir tests/certification"

echo "== gate @ $(git rev-parse --short HEAD) $(date -Is)"

echo "-- G-import"
if $PY -c "import sys; sys.path.insert(0,'src'); import models, train_olympiad, olympiad_data.training, olympiad_data.rl"; then
  echo "G-import: exit 0"
else
  echo "G-import: FAILED (exit $?)"
fi

echo "-- G-pytest ($GATE_DIRS)"
$PY -m pytest $GATE_DIRS -q -p no:cacheprovider 2>&1 | tail -3

echo "-- G-help"
if $PY src/train_olympiad.py --help > /tmp/claude-1000/gate-help.txt 2>&1; then
  echo "G-help: exit 0, $(wc -l < /tmp/claude-1000/gate-help.txt) lines"
  for f in "$@"; do
    if grep -q -- "$f" /tmp/claude-1000/gate-help.txt; then echo "G-help: FAILED, removed flag still listed: $f"; fi
  done
else
  echo "G-help: FAILED (exit $?)"
fi

echo "-- G-collect (all of tests/)"
$PY -m pytest tests -q --co -p no:cacheprovider 2>&1 | grep -E "error|collected" | tail -5

echo "-- src/ tracked Python lines"
git ls-files src | grep '\.py$' | xargs wc -l | tail -1

echo "-- G-clean"
if [ -z "$(git status --porcelain)" ]; then echo "G-clean: tree clean"; else echo "G-clean: tree NOT clean (run after commit)"; fi
