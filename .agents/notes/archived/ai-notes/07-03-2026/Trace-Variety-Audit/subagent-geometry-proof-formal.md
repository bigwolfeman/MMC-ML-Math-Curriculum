# Geometry / Proof / Formal Variety Audit

Date: 2026-07-03

Scope: Stages 9, 10, 11, 17, 18, 19, 21, 24, 29, and 30.

Note: the intended geometry/proof/formal subagent started but exceeded its
explicit cost budget before producing a report. This report records the
main-agent fallback sampler and observed partial/local repairs.

## Sampling

Sampled 134 leaf substages with `SUBSTAGE_CONFIGS` and
`GeneratorRegistry.for_stage(substage)`, 12 deterministic seeds per leaf.

Result:

```text
geometry/proof/formal substages: 134
warnings under conservative metric: 122
```

By parent:

| Stage | Substages | Warned |
| --- | ---: | ---: |
| 9 | 9 | 9 |
| 10 | 9 | 9 |
| 11 | 15 | 8 |
| 17 | 15 | 12 |
| 18 | 16 | 16 |
| 19 | 18 | 18 |
| 21 | 15 | 13 |
| 24 | 15 | 15 |
| 29 | 10 | 10 |
| 30 | 12 | 12 |

## Repairs Present In Worktree

Files changed in this band:
- `src/olympiad_data/generators/formal_bridge.py`
- `src/olympiad_data/generators/imo_lite_stage30.py`
- `src/olympiad_data/generators/olympiad_capstone.py`

Repair type:
- Added compact frame banks for fixed formal-artifact and IMO-lite proof
  assembly questions.
- Did not spin proof traces or certification payloads.

## Remaining Weak Areas

This band is still not variety-complete.

Main deficits:
- Stage 9/10 geometry foundation questions still have many two-frame theorem
  surfaces, and several traces are sparse canonical formulas.
- Stage 17 first-move recognition usually has varied questions but often one
  normalized trace skeleton.
- Stage 18/19/21/24/29/30 are dominated by proof-state or artifact ledgers.
  They need semantic branch families and lemma-graph variation, not just prompt
  frame banks.
- Stage 29 formal bridge is expected to have fixed certified artifacts, so
  variety should come from artifact type, backend, dependency role, and rejection
  cases. It should not fabricate fake formal claims.

## Recommended Next Pass

Split into two implementation passes:
- Geometry foundations: add theorem-precondition and degenerate geometry lanes
  for cyclic/nondegenerate/parallel/tangent/line-circle cases.
- Proof/formal assembly: add 2-4 lemma graph variants and explicit rejection or
  repair branches where validators already support them.

## Verification

Commands run after the current worktree edits:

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
- The fixes here are prompt-surface/frame-bank repairs. The larger
  geometry/proof/formal semantic branch variety pass is still open.
