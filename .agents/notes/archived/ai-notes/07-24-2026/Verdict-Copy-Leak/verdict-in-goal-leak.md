# Verdict-copy leak: goal/check states the answer on decide-conversions

**Date:** 2026-07-24. The maintainer hit it live: stage 28.14 certified holdout = **100%
accuracy that teaches nothing**. The trace:
```
goal: cite lean4 artifact; target=n+0=n            (checked lane)
goal: report kernel status ...; target=n+0=n+1     (rejected lane)
check: deps={L1}; branches_exhaustive=single; kernel_status=rejected
answer: kernel rejected
```
The verdict is copyable from the `goal:` (its wording flips with the answer) and
literally restated in `check: ...; kernel_status=rejected`. The model learns to
copy a field, not verify Lean. **"That is not isolated at all"** — the same
decide-conversion pattern was in the stage-27 geometry lanes.

## Why our detectors missed it
The distinct==1 constant-scan (2 answers), the ~50/50 distribution-scan, and the
same-question→different-answer collision-test all PASS a 50/50 decide lane whose
answer is echoed in a scaffold line. None checked whether the answer VALUE is
copyable from a supervised `goal:`/`check:` line before `<|A|>`. That was the gap.

## Detector built (scratchpad/verdict_leak.py) — a CANDIDATE-SURFACER
Flags: (1) the answer verdict-token in a `goal:`/`claim:` line, (2) a
`field=<verdict>` echo in a `check:`/`given:` line (not a `... ✓` recompute).
**Irreducible false positives** (needs human adjudication, like the collision/
groundedness tools): enumerate-choice goals (27.14 "decide … tangent/secant/
disjoint" — lists all options, carries no answer info), post-derivation
`check: X ✓` / `check: final X=…` (the value was genuinely computed), `claim:`
lines that RECORD a derived transform of the input (24.15 normal form, 25.4 NNF),
and short-numeric substring collisions (`1` inside `13^100 mod 12`).
**The FP-free signal for the pure decide class = the goal is a NON-CONSTANT
function of the answer** (a constant goal that lists every option cannot leak).

## Fixed — decide-conversion goal-leaks (goal → constant enumerate/neutral)
Template already correct in 27.5/27.14 ("decide X via <criterion>", 1 constant
goal → N answers). Brought the leakers to match:

| stage | was (goal = the verdict) | now |
|---|---|---|
| 27.2 | `on_line(P,A,B)` / `between…` / … (5, each=answer) | 1 const: "decide the incidence relation: on_line/on_circle/midpoint/between/foot" |
| 27.3 | `u⟂v` / `u∥v` / `dang…` | 1 const enumerating the 3 |
| 27.6 | `cyclic(ABCD)` / `not_cyclic(ABCD)` | 1 const: "decide cyclic(ABCD) …: cyclic / not_cyclic" |
| 27.7 | `{cong,sim}(ABC,A2B2C2,{dir,refl})` | 1 const: "classify ABC↦A2B2C2: {sim,cong}×{dir,refl}" |
| 27.9 | ptolemy/stewart formula = answer | 1 const listing both formulas |
| 27.15 | `cyclic(ABCD) ∧ ¬tangent(A,⊙O)` | 1 const: "decide cyclicity ∧ tangency-at-A: …" |

All in proof_machinery_b3b.py. No fixtures (27.x certs via
`verified_geometry_predicates` payload). Verified: each now 1 constant goal → all
answers, deterministic, cert level preserved (27.15 C3, rest C2).

## Fixed — 28.14 / 28.15 (fingerprint-constrained)
- Neutral goal, IDENTICAL across lanes: `goal: report the lean4 kernel status;
  target={target}` (target = the legit input). Verdict now read from the lemma
  line ("add_zero closes n+0=n" vs "does not close n+0=n+1" / the L_chain leaves
  c=c*2 unsolved), never from the goal or an echoed field.
- Removed `; kernel_status=rejected` from the rejected `check:` line.
- Both lanes' goal/check feed `problem_fingerprint` (only `formal_artifact:` is
  excluded, and `_canonical_fingerprint_step` normalizes only recognize/lane).
  So **rebuilt all 8 fixture fingerprints** (top-level + nested
  `provenance.problem_fingerprint` — the latter is checked ONLY on verified
  artifacts by `_v1_provenance_errors`, which is why the rejected lane passed
  first and the checked lane didn't). Pure recompute — the theorems (n+0=n true,
  n+0=n+1 false) and Lean status are UNCHANGED; no re-proving. `_formal_artifact_
  step` hashes the fixture file live, so the trace `sha256=` self-updates.
- Verified: C1 160/160 (both lanes, both verdicts), goal_leak 0/160, check_leak
  0/160, deterministic, **tamper swap-answer refutes 120/120** (answer bound to
  the real fixture via fingerprint).

## RESIDUALS — flagged, NOT fixed (need the maintainer's call)
1. **28.14/28.15 triviality:** even de-leaked, only 2 targets each (n+0=n / n+0=n+1;
   a+0=c*1 / a+0=c*2) → the answer is a 1-bit lookup on the target token. Real fix
   = target diversity, which needs NEW real Lean fixtures (varied true/false
   theorems). Bigger project; the de-leak is the acute fix.
2. **27.2 surface leak:** the point-naming telegraphs the relation (`M`=midpoint,
   `F`=foot appear only in those lanes' surfaces). Subtler surface-structure
   guessability, separate from the goal leak.
3. **24.15/24.13/25.4 magic-jump:** the `claim: T1=<answer>` RECORDS a derived
   transform (normalize/NNF/suffices) but the term-moving isn't decomposed — an
   SNR magic-jump, not a verdict-copy leak.

## Verification (commands run)
- `pytest tests/certification tests/generators -q` → **1013 passed, 1 xfailed**.
- Post-fix sweep: 0 remaining verbatim goal≈answer decide-leaks (3 residual flags
  = binary yes/no question framings "reachable?/field?/injective?" — legit).
- NOT run: live training holdout (needs ckpt+GPU) — The maintainer on resume. Mechanistic
  proof: the verdict is no longer present in any pre-`<|A|>` scaffold line, so the
  copy path is gone; the model must read the lemma/eval reasoning.

Files: proof_machinery_b3b.py (27.2/3/6/7/9/15 goals), olympiad_capstone.py
(28.14/28.15 goal+check), fixtures/lean/*.json (8 re-fingerprinted).
Tool: scratchpad/verdict_leak.py.
