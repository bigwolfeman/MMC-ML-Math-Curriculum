# tools/wizard/ — Training Wizard

Interactive CLI for building Olympiad-AI training commands.

## Architecture

```
__main__.py / main.py  →  engine.py (WizardEngine)
                              ├── cli.py (WizardCLI) — rich-based terminal I/O
                              ├── knowledge.py (ParameterKnowledge) — 98+ params, 9 conflicts
                              ├── presets.py (PRESETS) — 7 built-in presets
                              ├── builder.py (CommandBuilder) — state → CLI command
                              ├── validator.py (CommandValidator) — conflict detection
                              ├── output.py (OutputFormatter) — display + save
                              └── config_reader.py — reads configs/runs/*.yaml + checkpoints/
```

## Key Design Decisions

1. **State machine, not decision tree** — `engine.py` runs sequential question groups, each conditionally shown based on accumulated `state: dict[str, Any]`.
2. **Knowledge as code** — Parameters in `knowledge.py` are Python dataclasses, not YAML. Conflict conditions use lambdas.
3. **Preset + override** — Most users pick a preset, then optionally tweak.

## Adding a New CLI Parameter

1. Add `ParamInfo` entry to `PARAMS` list in `knowledge.py`
2. If it needs a question, add it to the appropriate method in `engine.py`
3. Add it to `flag_order` in `builder.py` for correct command output ordering
4. If it has conflicts, add `ConflictRule` to `CONFLICTS` in `knowledge.py`

## Adding a New Preset

Add a `Preset` entry to `PRESETS` dict in `presets.py`.

## Dependencies

Only `rich` (already in project requirements.txt). No additional packages needed.

## Source of Truth

The parameter list in `knowledge.py` must mirror `add_argument()` calls in `src/train_olympiad.py`. When `train_olympiad.py` gets new arguments, update `knowledge.py`.
