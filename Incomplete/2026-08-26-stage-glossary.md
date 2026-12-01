# Stage glossary generation — notes

Date: 2026-08-26

## Layout (current)

```
documentation/references/stages/
├── README.md              # category index (11 rows)
├── manifest.md            # full substage inventory (markdown tables by category)
├── 01-special-case/          # stages 0–1
├── 02-core-skills/           # bands 2–8
├── 03-geometry/              # 9–11
├── 04-competition-strategy/  # 12–16
├── 05-proof-machinery/       # 17–28
├── 06-post-imo/              # 29–40
├── 07-rounded-closure/       # 41–57
├── 08-verified-goal/         # 58–62
├── 09-expansion/             # 63–70
├── 10-breadth/               # 71–84
└── 11-ir-bridge/             # 85
```

Legacy `band-NN/` top-level folders removed via `--clean`.

## Regenerate

```bash
PYTHONPATH=src python scripts/generate_stage_glossary.py --all --clean
PYTHONPATH=src python scripts/generate_stage_glossary.py --category core-skills
```

## Not done

- Per-band narrative docs (like `stage2-arithmetic.md`) for bands 4–84
- CI manifest drift check
