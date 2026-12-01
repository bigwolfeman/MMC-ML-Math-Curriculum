# Quickstart: running one cleanup step

Applies to every step of [Spec 01](../01-code-cleanup.md). Step 0 is used as the example because it is the only one that edits kept files.

## Before the first step (once)

```bash
cd <repo>
git status --porcelain            # must be empty
git rev-parse --short HEAD        # record it
chmod +x docs/specs/01-code-cleanup/contracts/*.sh
docs/specs/01-code-cleanup/contracts/gate.sh > /tmp/claude-1000/gate-baseline.txt
```

Copy the printed counts into spec §9.3 "Before Step 0". The pytest line is the pass/fail/skip baseline every later step compares against. Confirm the two checkpoint files exist on disk: `checkpoint-blueberry-stage-2/final_step_261201.pt` (Step 0 strict load) and the Track A baseline the maintainer confirmed (Step 2 migration).

## Step 0, in order

1. Read spec §3 and research R2, R3, R13 (they change what §3.3 and §3.5 say).
2. `src/models/norms.py`: create it with `RMSNorm` from `src/titans_core/blocks/norms.py:12-96` verbatim. Point the two blueberry imports at it. Verify with the strict load:
   ```bash
   ./.venv/bin/python - <<'EOF'
   import sys, torch; sys.path.insert(0, 'src')
   from models import ModelRegistry
   ck = torch.load('checkpoint-blueberry-stage-2/final_step_261201.pt', map_location='cpu', weights_only=False)
   sd = ck['generator_state_dict']
   # build the model from the checkpoint's recorded config, then:
   # model.load_state_dict(sd, strict=True); print('G-strict-load: PASS', len(sd))
   EOF
   ```
   (The construction call depends on the config the checkpoint carries; read `ck.keys()` and `ck['config']` first.)
3. `src/models/__init__.py`: §3.2.
4. `src/olympiad_data/training/model_factory.py` and `training/__init__.py`: §3.3 plus R3 (`create_small_model` and `--test-mode` go together).
5. `src/train_olympiad.py`: Appendix A, with flags located by name:
   ```bash
   grep -n -- '--use-neural-memory\|--titans-variant\|--fast-mode\|--test-mode' src/train_olympiad.py
   ```
   Keep the `ProfessorForcingTrainer(...)` calls at 3924 and 4130 (R13).
6. `hydra_runtime.py`: delete the derivation at `:174`; add the `forcing` validation before `:189` (R12).
7. Configs: memory keys only (§3.7 as amended by R9). Do not touch `professor_forcing:` blocks.
8. Tests: delete the twelve `test_known_fix_regressions.py` functions R10 assigns to Step 0. Record their ids.
9. Quarantine proof:
   ```bash
   docs/specs/01-code-cleanup/contracts/quarantine.sh
   ```
10. Gate, passing every flag this step removed:
    ```bash
    docs/specs/01-code-cleanup/contracts/gate.sh --use-neural-memory --titans-variant --n-memory-layers \
      --memory-theta-lr --segment-size --n-memory-tokens --use-deep-nested-optimizer --trust-optimizer \
      --lagrangian-optimizer --weight-watcher --student-forcing --fast-mode --hyper-mode --test-mode \
      --no-professor-forcing --fr-seq-len --lambda-adv --disc-lr --gumbel-temp
    ```
    Expected: G-import exit 0; pytest passed == baseline − 12, failed == baseline; G-help clean; G-collect errors ≤ baseline.
11. Commit with the spec's title and the gate block in the body:
    ```bash
    git add -A src configs tests
    git commit -F - <<'EOF'
    cleanup step 0: sever core from Titans, optimizers and adversarial paths

    <paste the gate.sh output>
    Deleted tests (12): <ids>
    Decisions: --fast-mode/--hyper-mode/--student-forcing deleted (R2); --test-mode and create_small_model deleted (R3).

    Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
    EOF
    ```
12. Run `gate.sh` once more after the commit so G-clean reports a clean tree.

## Later steps

Same shape. Differences:

- Step 1 has no quarantine (Step 0 proved it); the deleted-test count is 8 functions plus `tests/standalone/test_spectral_metrics.py`.
- Step 2 waits on two rulings from the maintainer (baseline checkpoint path; `src/training/shared/`), adds `scripts/migrate_checkpoint_trainer_config.py`, and runs the §5.4 probe (G-probe) after the migration. Deleted tests: `test_shapes_and_mask` in `tests/models/test_morph_seed.py`, and `tests/training/conftest_pipeline.py` whole.
- Step 3 has nothing to `git rm` for the two root checkpoint directories (R17); they are disk cleanup.
- Step 5 ends with `contracts/final-grep.sh`, which must print 0 hits.

## If a gate fails

Fix the step. Do not edit a kept area to make a test pass, do not delete a test that asserts retained behaviour, do not lower the gate (spec §1.3, §4, §9.4). If the fix is not obvious, `git stash`, re-run the gate to confirm the tree was green before the step, and bisect the step's edits.
