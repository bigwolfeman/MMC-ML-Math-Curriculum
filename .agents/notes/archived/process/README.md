# Archived specs

Three spec-kit directories that predate the `docs/specs/` layout, moved here by
Spec 01 Step 3 with their content unchanged. They are frozen: read them for the
reasoning, do not edit them.

| Directory | Subject | State when archived |
|---|---|---|
| `1-generator-refactor/` | the V2 config-driven generator architecture (`OperandShape`, `ShapeMatrix`, `StageConfig`) | shipped; the architecture it describes is what `src/olympiad_data/generators/` runs today |
| `2-logging-refactor/` | training log and status-display restructuring | was never tracked in git; `/specs/` in `.gitignore` hid it |
| `3-diffusion-training/` | the diffusion training path | the code it specifies (`src/train_diffusion.py`, `src/training/diffusion/`) was deleted in Spec 01 Step 2 |

Two of the three were invisible to git until now. The `/specs/` ignore line that
hid them is gone, so the reasoning ships with the code like every other note.
