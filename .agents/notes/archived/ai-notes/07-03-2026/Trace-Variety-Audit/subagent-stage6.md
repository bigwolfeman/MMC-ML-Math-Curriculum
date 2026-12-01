# Stage 6 Variety Audit

Date: 2026-07-03

Scope: Stage 6 algebra substages only.

Note: the intended background subagent runner exited without output in this
environment, so this report is a main-agent fallback audit using the same
substage-level sampling protocol.

## Sampling

Sampled all 82 Stage 6 leaf substages with `SUBSTAGE_CONFIGS` and
`GeneratorRegistry.for_stage(substage)`.

Sampling rule:
- 12 deterministic seeds per leaf substage.
- Normalize numbers before counting question frames and trace signatures.
- Warn on fewer than 3 normalized question frames, repeated suffixes, very low
  trace-signature count, or no simple boundary token in the small sample.

## Repairs Made

Files changed:
- `src/olympiad_data/generators/algebra/algebra_core.py`
- `src/olympiad_data/generators/algebra/algebra_advanced.py`
- `src/olympiad_data/generators/algebra/sequences_v2.py`

Repairs:
- Added compact local prompt frame helpers for expansion, factoring, systems,
  compute, solve, simplify, and series prompts.
- Wired the helpers into the low-frame Stage 6 substages named by the audit:
  `6.2.1`, `6.3.2`, `6.3.6`, `6.6.4`, `6.9.4`, `6.10.1`, `6.10.3`,
  `6.11.2`, `6.11.4`, `6.15.2`, and related adjacent Stage 6 surfaces.
- Kept scratchpad/proof traces canonical; no prose spinning was added to traces.

## After Snapshot

After repair:

```text
Stage 6 warnings: 10
Stage 6 low-frame warnings: []
```

Remaining warnings are not question-surface collapse:
- `6.3.2`, `6.3.6`, `6.9.4`, `6.10.1`, `6.10.3`, `6.11.2`, `6.15.4` have
  low normalized trace-signature counts. Some are acceptable canonical atomic
  traces, but they should be revisited for real branch/edge-family variation.
- `6.13.1`, `6.13.2`, `6.13.3` did not surface a simple boundary token in the
  12-seed sample. That is a weighting warning, not proof of absence.

## Verification

Commands run after the repair:

```bash
python -m compileall -q <touched generator files>
PYTHONPATH=src .venv/bin/python -m pytest -q <focused generator suite>
PYTHONPATH=src .venv/bin/python -m pytest -q <focused certification suite>
PYTHONPATH=src .venv/bin/python -m pytest -q
```

Results:
- `compileall`: exit 0.
- Focused generator suite: `72 passed, 2 warnings in 1.53s`.
- Focused certification suite: `129 passed, 2 warnings in 1.10s`.
- Full suite: `1323 passed, 6 skipped, 2 xpassed, 250 warnings in 15.18s`.

Unverified edge:
- Stage 6 trace-signature warnings remain semantic audit findings, not fixed
  by this prompt-surface pass.
