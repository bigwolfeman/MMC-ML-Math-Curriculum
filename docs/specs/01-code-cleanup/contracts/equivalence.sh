#!/usr/bin/env bash
# Equivalence gate for Spec 01 (docs/specs/01-code-cleanup.md §1.3).
#
# The pytest gate proves the tests still pass. This proves something stronger
# and narrower: the cleanup did not change what the curriculum emits, what the
# curriculum declares, or what the seed model computes.
#
# Run after every step. Any FAILED line means the step changed behaviour it
# promised not to change. Fix the step; do not re-baseline.
#
# Usage: equivalence.sh [output-dir] [label]
set -u
cd "$(git rev-parse --show-toplevel)"

PY=./.venv/bin/python
BASE=docs/specs/01-code-cleanup/equivalence
OUT="${1:-/tmp/claude-1000/equivalence-after}"
LABEL="${2:-$(git rev-parse --short HEAD)}"
BUNDLE=ignored/equivalence/probe_bundle_13811201.pt
REF_CKPT=checkpoints/morph_seed_d512_repair_rerun_v2/final_step_13811201.migrated.pt

mkdir -p "$OUT"

# The reference checkpoint is not in git. A fresh clone fetches the release copy
# from the Hugging Face Hub: its tensors are bit-identical to the local file (only
# machine-specific config strings differ), and the probe reads tensors only.
if [ ! -f "$REF_CKPT" ]; then
  HF_CKPT=ignored/hf/morph_seed_d512_step_13811201.pt
  if [ ! -f "$HF_CKPT" ]; then
    echo "-- fetching the reference checkpoint from the Hugging Face Hub"
    hf download bigwolfe/olympiad-ai-checkpoints morph_seed_d512_step_13811201.pt --local-dir ignored/hf > /dev/null
  fi
  REF_CKPT=$HF_CKPT
fi

# The bundle is a local derivative of the checkpoint, built once.
if [ ! -f "$BUNDLE" ] && [ -f "$REF_CKPT" ]; then
  echo "-- building the probe bundle from $REF_CKPT"
  mkdir -p "$(dirname "$BUNDLE")"
  CUDA_VISIBLE_DEVICES="" $PY scripts/equivalence/model_probe.py \
    --make-bundle "$REF_CKPT" --out "$BUNDLE" | tail -2
fi
rc=0

echo "=== equivalence gate at $(git rev-parse --short HEAD), label '$LABEL' ==="

# --- G-data: every stage's generated problems, raw and through the full path
$PY scripts/equivalence/data_manifest.py --out "$OUT/data.json" \
  --n 16 --layers both --label "$LABEL" > "$OUT/data.log" 2>&1
tail -4 "$OUT/data.log"
if $PY scripts/equivalence/compare_manifests.py "$BASE/data-before.json" "$OUT/data.json" \
     > "$OUT/data-compare.log" 2>&1; then
  echo "G-data: PASS"
else
  echo "G-data: FAILED — see $OUT/data-compare.log"
  head -40 "$OUT/data-compare.log"
  rc=1
fi

# --- G-curriculum: stage definitions, lookback graph, batch mixing
$PY scripts/equivalence/curriculum_manifest.py --out "$OUT/curriculum.json" \
  --label "$LABEL" > "$OUT/curriculum.log" 2>&1
tail -3 "$OUT/curriculum.log"
if $PY scripts/equivalence/compare_manifests.py "$BASE/curriculum-before.json" \
     "$OUT/curriculum.json" > "$OUT/curriculum-compare.log" 2>&1; then
  echo "G-curriculum: PASS"
else
  echo "G-curriculum: FAILED — see $OUT/curriculum-compare.log"
  head -40 "$OUT/curriculum-compare.log"
  rc=1
fi

# --- G-probe-cpu: the seed model loads strict and computes identical logits.
# CPU only: the local GPU is reserved for training, and the GPU path goes
# through Triton kernels whose numerics are architecture-dependent. The 3070
# run is a separate, same-machine before/after comparison.
# The probe pins itself to one intra-op thread; without that the CPU logits hash
# changes with the thread count (measured: 1, 2 and 4 threads give three hashes).
if [ -f "$BUNDLE" ]; then
  CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 $PY scripts/equivalence/model_probe.py \
    --bundle "$BUNDLE" --device cpu --out "$OUT/probe-cpu.json" \
    --label "$LABEL" > "$OUT/probe-cpu.log" 2>&1
  if $PY scripts/equivalence/compare_manifests.py "$BASE/probe-before-cpu-pinned.json" \
       "$OUT/probe-cpu.json" > "$OUT/probe-compare.log" 2>&1; then
    echo "G-probe-cpu: PASS"
  else
    echo "G-probe-cpu: FAILED — see $OUT/probe-compare.log"
    head -30 "$OUT/probe-compare.log"
    rc=1
  fi
else
  echo "G-probe-cpu: SKIPPED — no bundle at $BUNDLE"
  rc=1
fi

echo "=== equivalence gate rc=$rc ==="
exit $rc
