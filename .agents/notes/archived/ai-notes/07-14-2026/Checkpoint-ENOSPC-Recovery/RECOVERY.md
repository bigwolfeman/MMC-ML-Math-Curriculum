# Checkpoint ENOSPC Recovery

At global step 1,080,000, `torch.save` failed because `/dev/sda1` had only
824 KiB available. The resulting `step_1080000.pt` was a 263 MiB partial file
and was deleted.

`step_1070000.pt` was loaded successfully on CPU and contains:

- global step 1,070,000;
- curriculum and sampler stage `3.11.2`;
- AdamW optimizer state;
- shard-state version 2.

The current run directory was pruned from 28 GiB to 3.7 GiB. Retained periodic
checkpoints are 600k, 700k, 800k, 900k, 1,000k, 1,060k, and 1,070k. This
recovered approximately 23.45 GiB.

Checkpoint publication is now atomic: Torch writes and fsyncs a uniquely named
temporary file, atomically replaces the target, and fsyncs the directory. A
failed write removes the temporary file and cannot replace a known-good target.

The Hydra trainer policy keeps the latest five `step_N.pt` files plus every
100,000-step milestone. Named graduation, timeout, token, and final checkpoints
are not pruned. With 528 MiB checkpoints, the remaining run should add roughly
10 GiB of 100k milestones plus a bounded rolling window.

Resume from `step_1070000.pt` with strict optimizer restore. Do not use the
original `fresh` optimizer policy again; the validated checkpoint already
contains the live AdamW state.

## 2026-07-15 Historical Prune

An additional 130 redundant periodic checkpoints were removed, reclaiming
72.09 GiB and increasing `/dev/sda1` availability from 21 GiB to 93 GiB.
Unrelated experiment families were not touched.

Retention decisions:

- Superseded explicit-Euclid v1 periodic checkpoints were removed; its named
  final and Stage 3.1.2 timeout artifacts remain.
- The 4:0:0 Stage-1 lineage retains 100k milestones, the critical 550k restart,
  the latest 680k/690k periodic points, all Stage-1 token milestones, and named
  finals.
- The 4:0:4 comparison lineage retains 100k milestones, the critical 340k
  restart, the latest 360k/370k periodic points, all Stage-1 token milestones,
  and its final checkpoint.

Post-prune load verification succeeded for the 4:0:0 550k restart, the 4:0:4
340k restart, and the current run's 1.42M checkpoint. The current checkpoint is
at Stage `3.15.3.3` with AdamW and shard-state version 2.
