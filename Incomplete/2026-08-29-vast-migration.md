# Vast.ai Migration Status (2026-08-30)

## Completed
1. **Remote Backup Server (`<backup-host>`)**:
   - Disk space verified: 7.1 TB available on `/srv`.
   - Dedicated backup directory `/srv/backups/olympiad/morph_seed_d512_repair_rerun_v2/` created with `ubuntu:ubuntu` permissions.
   - Verified backups: `final_step_12087526.pt`, `step_12090000.pt`, `step_12100000.pt`, `step_12110000.pt`, `step_12120000.pt`, `step_12130000.pt`, `step_12140000.pt` are safely persisted on the VPS.
2. **Backup & Prune Daemon (`scripts/backup_and_prune_daemon.py`)**:
   - Implemented and actively running in the background on the Vast instance.
   - Automatically syncs newly created `.pt` checkpoints to the VPS and prunes older local files, retaining the 2 most recent checkpoints locally.
3. **Vast.ai RTX 5090 Instance Setup & Data Sync**:
   - Instance provisioned and configured (`<vast-host>:<port>`).
   - Synced all required data directories: `data/stage1_mix`, `data/morph_shards`, `data/ir`, `data/vocab_map`, `data/pretrain_mix`, `data/stage1_build`, `data/hf_eval_cache_v2`, `data/wp_mix`, `data/react_mix`, `data/react_sources`, `data/transition_mix`, `data/raw`.
   - External `morph` package linked into virtual environment site-packages.
   - Python 3.10 `StrEnum` backport compatibility and Triton C compilation headers configured.
4. **WandB Integration**:
   - Authenticated with local user API key.
   - Active WandB run logging metrics (current run ID: `51e19zju`).
5. **Training Execution & Stage 24.15 Repair**:
   - Resumed training from `step_12140000.pt` in `tmux` session `training` and progressed to step 12,180,000+.
   - Identified magic jump defect in Stage 24.15 (`atoms_lean_normal_24_15`): jumping from `normalize:` to `claim:` without showing intermediate coefficient movement and reduction.
   - Decomposed Stage 24.15 derivation with explicit `rewrite:` and `reduce_to:` steps, verified C2 certification, synced to Vast instance.
   - Resumed training from `step_12260000.pt`.
   - Advanced past Stage 24 into Stage 27.7, currently at step 12,390,790+.
   - Verified automated backup daemon has synced all intermediate checkpoints (`step_12260000.pt` through `step_12390000.pt`) to the VPS (`<backup-host>`).

## Active Monitoring
1. **Periodic Health Checks**: 1-hour recurring monitoring shell scheduled to track loss curves, sample throughput, checkpoint persistence, and stage transitions.
