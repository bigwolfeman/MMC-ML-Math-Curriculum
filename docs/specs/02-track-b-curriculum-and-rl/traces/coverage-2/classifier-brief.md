# COVERAGE-2 classifier brief (read all of it)

Repo <repo>, branch feature/new.

## Why this exists
The maintainer: "our coverage is still quite poor. We are very far from being able to
train on this at all. Let's start by taking everything we didn't recreate and
putting it into buckets of why we didn't."

Only 168 of 1,106 old stages have a tool form (a Python or Lean record, Spec 02,
STYLE v2.2). 1,022 stages (912 old + 110 sibling stages in bands 72-84) were
NEVER ATTEMPTED: no lane was ever designed for them. "Never attempted" is not a
reason. Your job: for each stage in your band range, find what would stand in
the way of a faithful tool record, from the evidence, and bucket it.

## Inputs
- /tmp/claude-1000/cov2/never_samples.jsonl: one row per never-attempted stage:
  stage, band, sibling flag, and per generator: name, module file, 3 draws
  (seeds 1-3, difficulty 1.0) with problem_type, question, answer, trace lines.
- The generator source (module path in the row) when the samples are not
  enough, e.g. to see the template bank, the answer domain, or the instance space.
- Spec 02 C-10 (docs/specs/02-track-b-curriculum-and-rl.md): bands 0-8 get
  Python; bands 9-30 get Lean (no Python fallback without a maintainer ruling);
  bands 31-84 get Lean if statable, else Python.
- What a faithful tool record is: docs/specs/02-track-b-curriculum-and-rl/traces/STYLE.md
  §0-§8 (skim §6 statability and §8 the B-codes: the catalogue of why a lane
  becomes `beside` or `none`). Root CLAUDE.md: THE PRETRAINING CONTRACT and the
  known-defect classes (ceremony, leak, guessable, ungrounded operator, band 29
  fixtures, wrapper stages).
- Examples of the 47 stages that WERE tried and rejected, with reasons:
  /tmp/claude-1000/cov2/coverage.csv (columns bucket, notes).

## The buckets (use these codes exactly; one PRIMARY per stage, optional SECONDARY)
| code | meaning |
|---|---|
| READY-PY | The question fixes the task and states every input; a short Python program computes the answer; nothing blocks but effort. |
| READY-LEAN | Also statable in Lean 4 + Mathlib as a concrete value or proposition with a standard proof (decide, norm_num, omega, simp, ring, nlinarith, a named lemma); nothing blocks but effort. |
| LEAN-HARD | Sound, but a faithful Lean statement or proof is out of reach or very long (name the missing Mathlib piece or the proof burden). Say whether Python would be faithful. |
| UNGROUNDED | The question does not fix the answer or trace: hidden choice, undefined object, operator or order not stated, nothing asked. |
| LEAK | The answer (or a label-stripped form of it) is printed in or copyable from the question, or constant/guessable (one or two answers dominate). |
| VERDICT-TELL | The wording differs by outcome, or the verdict is constant. |
| NOT-A-VALUE | The answer is a route/strategy name, a status field, a trace or fixture artifact, a meta label: nothing a tool computes or a statement pins. |
| COLLISION | The same question can carry different answers. |
| DUPLICATE | Same generator/instance as another stage (name it). |
| TOO-LONG | The instance forces a record far past the batcher's reach (give the size). |
| OTHER | Say what. |

Rules for judging:
- Judge from the draws and the code, never from the stage or generator name.
- A defect bucket (UNGROUNDED, LEAK, VERDICT-TELL, NOT-A-VALUE, COLLISION,
  DUPLICATE) means the old stage needs a sibling, like the 47 tried ones. Cite
  the evidence (seed and the words).
- READY-* must be honest: if you did not check the instance space or the
  template bank for a hidden choice, look at the generator before saying READY.
- For bands 72-84 the stages are SIB-71 breadth siblings (their questions were
  already rebuilt to be grounded); most are expected READY-*/LEAN-HARD, but check.
- Also record the answer type (int, rational, real/radical, expression, tuple,
  set, verdict, proof-string, label) and, for READY/LEAN-HARD, the tool you would
  use (python or lean).

## Output
Write /tmp/claude-1000/cov2/<YOUR-ID>.csv with header
`stage,band,primary,secondary,answer_type,tool,evidence`
(evidence: one line, <= 200 chars, cite seed/words/file:line). One row per
stage in your range, no stage missing (check the count against the jsonl).
Then a short summary: counts per primary bucket, per band; the 5 most common
concrete reasons inside UNGROUNDED/LEAK/LEAN-HARD; any stage you are unsure of.

## Rules
Read-only on the repo: do not edit any file in the repo. Do not spawn subagents
(the maintainer caps the fleet at 3) and never SendMessage other agents. If you run
Python, use `./.venv/bin/python`, `OMP_NUM_THREADS=1`, under
`flock /tmp/olympiad-phaseB-local.lock`, never CUDA. vlt thread `trace-design`,
`--author <YOUR-ID>`: start and finish (with the bucket counts).

Final report: ASD-STE100 simplified English, no em dashes: the CSV path, the row
count, the bucket table, the top concrete reasons, what you were unsure of and
what you did not check.
