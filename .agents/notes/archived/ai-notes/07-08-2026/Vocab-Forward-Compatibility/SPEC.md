# Forward-Only Compact Vocab Compatibility Spec

Date: 2026-07-08

## Purpose

Training should be able to resume from an older compact-vocab checkpoint and
train later stages whose generated text needs additional full-token ids.

The system must never silently UNK, never remap existing compact ids, and never
modify the source checkpoint file on disk.

Core rule:

```text
target_vocab = append_only_union(checkpoint_vocab, configured_vocab, required_stage_tokens)
runtime_checkpoint = in_memory_expand(checkpoint, target_vocab)
```

## Non-Negotiable Constraints

- Existing compact ids are immutable.
- `compact_to_full_old` must be an exact prefix of `compact_to_full_new`.
- `full_to_compact` entries for old tokens must be unchanged.
- A checkpoint trained with a larger map must never be loaded into a smaller
  runtime vocab.
- Missing generated tokens must fail before training unless the auto-upgrade
  path is enabled.
- The source checkpoint path must be opened read-only from the user's point of
  view. No in-place save, overwrite, rename, or metadata mutation.
- Any expanded checkpoint state used during training is a runtime object unless
  the user explicitly requests an exported checkpoint artifact.

## Inputs

Runtime resolver inputs:

- `--resume`: optional checkpoint path.
- `tokenizer.vocab_map`: configured compact vocab map.
- Active stage selection:
  - current stage or substage;
  - explicit `stage_ids`;
  - review/lookback stages;
  - pseudo-substage bundles;
  - optional horizon, such as "audit through stage 64".
- Generator formatting mode.
- Base tokenizer name.
- Auto-upgrade flag:
  - proposed: `tokenizer.auto_vocab_upgrade: true`
  - CLI override: `--auto-vocab-upgrade true`
  - default should be `true` for training, `false` for strict CI audits.

## Required Token Discovery

The resolver must enumerate the same surface used by training:

```text
question_template
trace steps
answer
special tokens and formatting wrappers
```

Discovery should be deterministic:

- Iterate every generator registered for each target stage/substage.
- Iterate every `problem_type` when available.
- Use fixed seed sweeps per problem type.
- Include default generation as a separate path.
- Use the same formatter and tokenizer construction as training.

Recommended defaults:

```text
samples_per_problem_type = 128
default_generation_samples = 256 per stage
generation_workers = 0 in resolver path unless explicitly configured
```

The resolver should return:

```text
required_full_ids
missing_from_configured_map
missing_from_checkpoint_map
stage_to_missing_ids
sample_contexts for first N missing ids
```

## Map Lineage

Each compact vocab map should carry metadata sufficient for compatibility:

```json
{
  "compact_vocab_size": 13698,
  "full_vocab_size": 49152,
  "parent_map": "data/vocab_map/v3",
  "parent_compact_vocab_size": 13697,
  "append_only": true,
  "appended_full_ids": [33447],
  "required_stage_ids": ["64.1", "64.2", "...", "64.13"],
  "reason": "Stage 64 unicode theta trace notation",
  "base_tokenizer": "bigcode/starcoder2-15b",
  "created_by": "auto_vocab_upgrade",
  "source_map_sha256": "...",
  "compact_to_full_sha256": "..."
}
```

The loader should accept a map only if:

- full vocab size matches the base tokenizer;
- arrays pass `load_vocab_map` consistency checks;
- if derived from checkpoint map, old compact ids are an exact prefix;
- if configured map and checkpoint map differ, the target map is a valid
  append-only superset of both.

## Target Map Selection

Resolver algorithm:

```text
configured_map = load(config.tokenizer.vocab_map)
checkpoint_map = infer_or_load_checkpoint_map(resume_checkpoint)
base_map = larger_append_only_superset(configured_map, checkpoint_map)
required_ids = enumerate_required_stage_tokens(target_stages)

if required_ids ⊆ base_map:
    target_map = base_map
else if auto_vocab_upgrade:
    target_map = append_missing_tokens(base_map, required_ids)
else:
    fail with missing-token report
```

If `checkpoint_map` is unknown:

- infer compact size from vocab-shaped tensors;
- require that configured map compact size matches inferred size, or that the
  configured map has the inferred map as a known prefix;
- otherwise fail with a message asking for `checkpoint.vocab_map` or explicit
  compatibility override.

## Runtime Checkpoint Expansion

The checkpoint load path should perform copy-on-load expansion:

```text
checkpoint_on_disk -> torch.load(...) -> mutable runtime state dict
runtime state dict -> expanded tensors in memory -> model.load_state_dict(...)
```

It must not write to `--resume`.

Expansion targets:

- Model embedding tables.
- Value embedding tables.
- Output/lm-head tables if present.
- Any tensor explicitly registered as vocab-leading.

Existing utility:

```text
expand_compact_checkpoint_vocab(...)
```

Current utility writes an output checkpoint. The training loader needs a
non-writing companion:

```python
expand_compact_checkpoint_state_in_memory(
    checkpoint: dict,
    old_vocab_size: int,
    new_vocab_size: int,
    state_dict_key: str = "generator_state_dict",
    init: str = "mean",
) -> ExpansionReport
```

The in-memory function should share the tensor expansion logic with the
file-writing function to prevent drift.

## Optimizer State Expansion

Optimizer state is the riskiest part of true resume.

Policy:

- If optimizer state is absent: no action.
- If optimizer state is present and target vocab equals checkpoint vocab: load
  normally.
- If optimizer state is present and vocab expands:
  - expand Adam/AdamW `exp_avg` and `exp_avg_sq` rows with zeros for newly
    appended tokens;
  - preserve existing optimizer rows exactly;
  - preserve scalar step counters exactly;
  - for unknown optimizer state shapes, fail closed unless the user chooses
    `optimizer.resume_on_vocab_expand: fresh`.

Allowed optimizer policies:

```text
strict      -> fail if any optimizer slot cannot be expanded
expand      -> expand known optimizer slots, fail unknown slots
fresh       -> discard optimizer state after explicit console warning
```

Default for training resume should be `expand`.

No silent fallback to fresh optimizer state.

## Console Feedback

The user must be able to understand that a vocab upgrade is happening before
training starts.

Suggested startup output:

```text
[*] Compact vocab resolver
    configured_map: data/vocab_map/v3 (V_c=13697)
    checkpoint_map: inferred V_c=13697
    target_stages: 64.1-64.13
    scanned: 15500 generated surfaces

[VOCAB] Required token audit found 1 token outside configured map.
        full_id=33447 token='Î¸' text='θ'
        first_seen: stage=64.7 generator=spherical_radian_geometry_64_7

[VOCAB] Auto-upgrade enabled.
        target_map: data/vocab_map/v3_auto/stage64_theta
        old V_c: 13697
        new V_c: 13698
        appended: 1 token
        prefix check: PASS

[CKPT] Loading checkpoint read-only:
       checkpoints/morph_seed_512_math/final_step_1020000.pt

[CKPT] Expanding checkpoint tensors in memory only.
       source checkpoint modified on disk: NO
       vocab rows: 13697 -> 13698
       init policy: mean
       expanded model tables: 5
       optimizer policy: expand
       expanded optimizer slots: 10

[VOCAB] Final generated-surface audit: PASS
        scanned: 15500
        missing tokens: 0
```

If auto-upgrade is disabled:

```text
[VOCAB] Required token audit FAILED.
        configured_map: data/vocab_map/v3
        missing tokens: 1
        full_id=33447 token='Î¸' text='θ'
        first_seen: stage=64.7 generator=spherical_radian_geometry_64_7

Training has not started.
Enable tokenizer.auto_vocab_upgrade=true or rebuild/extend the compact vocab map.
```

If a checkpoint has a larger vocab than config:

```text
[VOCAB] Checkpoint vocab is larger than configured map.
        checkpoint V_c: 13698
        configured V_c: 13697
        action: using checkpoint map/superset
        reason: forward-only vocab policy forbids shrinking
```

If map prefix is invalid:

```text
[VOCAB] Incompatible compact vocab maps.
        compact id prefix mismatch at compact_id=...
        Training has not started.
        This would remap token ids and corrupt data/checkpoint semantics.
```

## Checkpoint Metadata

When saving future checkpoints after an auto-upgraded load, include:

```json
{
  "compact_vocab": {
    "map_dir": "data/vocab_map/v3_auto/stage64_theta",
    "compact_vocab_size": 13698,
    "full_vocab_size": 49152,
    "compact_to_full_sha256": "...",
    "parent_maps": ["data/vocab_map/v3"],
    "appended_full_ids": [33447],
    "stage_token_audit": {
      "stage_ids": ["64.1", "...", "64.13"],
      "scanned_surfaces": 15500,
      "missing_tokens": 0
    }
  }
}
```

This makes future resumes deterministic: the loader knows which map the
checkpoint expects.

## Config Surface

Proposed Hydra keys:

```yaml
tokenizer:
  vocab_map: data/vocab_map/v3
  auto_vocab_upgrade: true
  auto_vocab_map_dir: data/vocab_map/auto
  vocab_audit_samples_per_problem_type: 128
  vocab_audit_default_samples_per_stage: 256
  vocab_upgrade_horizon: active_mix

checkpointing:
  resume_vocab_policy: forward_only
  checkpoint_state_key: generator_state_dict
  vocab_expand_init: mean
  modify_resume_checkpoint_on_disk: false

optimizer:
  resume_on_vocab_expand: expand  # strict | expand | fresh
```

`modify_resume_checkpoint_on_disk` should remain `false`. If a future export
feature is added, it should be a separate command or explicit output path:

```text
--export-expanded-checkpoint checkpoints/.../expanded_for_vc13698.pt
```

Training should never infer that it is allowed to overwrite the resume file.

## Implementation Plan

1. Add a stage-token audit module.
   - Input: stage ids, tokenizer, compact map.
   - Output: required full ids, missing ids, sample contexts.
   - Reuse `audit_compact_vocab.py` logic where possible.

2. Add compact map prefix utilities.
   - `is_append_only_superset(parent, child)`.
   - `merge_append_only_maps(a, b, required_ids)`.
   - Hard fail on compact id reorder.

3. Add in-memory checkpoint expansion.
   - Refactor current `expand_compact_checkpoint_vocab` so file and in-memory
     paths share tensor expansion.
   - Return a report object for console display.

4. Add optimizer-state expansion.
   - Start with Adam/AdamW.
   - Add explicit failure for unknown optimizer slots.
   - Add tests that old rows are unchanged and new rows are zero.

5. Wire resolver before model/trainer load.
   - Must happen before `CompactTokenizer(...)` is used for training data.
   - Must happen before `model.load_state_dict(...)`.
   - Must happen before optimizer state load.

6. Add console reporting.
   - Print audit, map, checkpoint, tensor expansion, optimizer state expansion.
   - Use clear `PASS`/`FAILED` gates.

7. Save metadata into all future checkpoints.
   - Include target map and token append lineage.
   - Include audit stage set and scanned count.

## Tests

Required tests:

- Map prefix:
  - child with exact prefix passes;
  - child with reordered old ids fails;
  - smaller map rejected for larger checkpoint.
- Token audit:
  - Stage 64 against `v3` finds only `θ`;
  - Stage 64 against upgraded map finds zero OOV.
- In-memory checkpoint expansion:
  - source checkpoint file mtime and hash unchanged;
  - old rows exactly equal;
  - new row count matches target map;
  - metadata report names expanded tensors.
- Optimizer expansion:
  - AdamW slots expand with old rows preserved and new rows zero;
  - unknown optimizer slots fail under `strict`/`expand`;
  - `fresh` discards optimizer state only with explicit report.
- End-to-end smoke:
  - resume old small-map checkpoint;
  - resolver appends needed tokens;
  - model loads expanded runtime state;
  - one generated batch for target stages tokenizes with zero OOV;
  - no write occurs to source checkpoint path.

## Open Questions

- Where should auto-created map artifacts live for normal training runs:
  `data/vocab_map/auto/` or inside the run output directory?
- Should a run auto-save the upgraded map before training starts, or build it
  in a run directory only?
- Which non-MORPH checkpoints have vocab-leading tensors that need registration?
- Do all active custom optimizers expose enough shape information for safe slot
  expansion, or should unknown optimizers default to `strict` fail?

## Recommended Initial Policy

For the next implementation pass:

```text
auto_vocab_upgrade = true
modify_resume_checkpoint_on_disk = false
target map artifact = run output dir + stable stage/token hash
model vocab expansion = in memory
optimizer vocab expansion = AdamW only, otherwise fail unless user chooses fresh
checkpoint save after training = normal new checkpoint with upgraded map metadata
```

This gives us forward-only vocab growth without corrupting old checkpoints or
hiding the fact that the run is changing the runtime compact vocabulary.
