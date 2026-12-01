# Stage 20 / 22 Variety Audit

Date: 2026-07-03

Scope: Stage 20 combinatorics expansion and Stage 22 inequality/FE proof
assembly.

Note: the intended background subagent runner exited without output in this
environment, so this is a main-agent fallback audit.

## Sampling

Sampled all 27 owned leaf substages, 12 deterministic seeds per leaf.

Result:

```text
substages: 27
warnings under conservative metric: 27
```

Every Stage 20 and Stage 22 substage warned on low normalized trace-signature
count.

## Interpretation

This is not mostly a question wording problem. The prompts generally vary
enough, but the trace skeletons collapse after numbers are normalized.

Stage 20 needs:
- Object-size and boundary lanes for empty/full sets and small graph
  impossibility cases.
- Real branch variation between enumeration, recurrence, bijection,
  inclusion-exclusion, Burnside, Catalan/reflection, generating functions, and
  graph/coloring constraints.
- Brute-force or formula oracle checks for small cases where possible.

Stage 22 needs:
- Equality-attainment and domain legality branches.
- Inequality proof skeleton variants: normalization, tangent/Jensen, SOS,
  equality rejection, mixed FE-bound arguments.
- Multi-branch proof assembly that changes the dependency graph rather than
  only the question sentence.

## Repairs Made

No code was patched in this fallback pass. The flagged issue is semantic
branch/lemma-graph diversity, and a shallow prompt-frame patch would hide the
real deficit.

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
- No Stage 20/22 semantic branch repair was made in this pass. The report is an
  audit finding, not a closure claim for those stages.
