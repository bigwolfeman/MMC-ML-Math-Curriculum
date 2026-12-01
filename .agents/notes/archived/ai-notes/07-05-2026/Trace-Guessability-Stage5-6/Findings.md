# Guessable-Trace Audit & Fix — Stages 5–6 — 2026-07-05

## The rule being enforced
Questions are word-spun for input diversity. **Traces (scratchpad `steps`) and the
`answer` must be KNOWABLE from the question, never guessable.** Every variable
letter / symbol in `answer`/`steps` must be either (a) present in the question,
(b) fixed by universal convention, or (c) computed from given numbers.

## Trigger
The maintainer caught stage **5.10.3** emitting `h = −4/5u + 7` for a bare "point + slope"
question — `pick_variables(rng, 2)` drew random axis letters (`h`,`u`) that appear
only in the answer/trace, never in the question. Model literally cannot know which
of 67 pool letters to emit → generation failure (`x = −4/5R + 7`).

## Audit (3 parallel subagents over all stage-5 + stage-6 algebra generators)
Signature hunted: any rng-chosen token (letters via `pick_variables`, `rng.choice`,
or a random derivation-path branch) that reaches `answer`/`steps` but is not pinned
by the question. Stage-5: **clean** except 5.10.x. Stage-6: 3 hits.

## Bugs found & fixed (5)
| stage | file | defect | fix |
|---|---|---|---|
| 5.10.3 | slope_linear.py | random axis letters in answer/trace, not in question | pin canonical `x,y`; declare form via new `{{LINE_FORM_TARGET}}` slot (all variants name x&y) |
| 5.10.1 | slope_linear.py | `pick_variables` drawn but **unused** (dead) | removed; answer is the numeric slope |
| 6.19.2 | case_reasoning.py | `VietaRootTransform` "construct" mode: answer quadratic in random `var∈xytmn`, question gave only roots | declare `in $var$` in the question |
| 6.14.2 | functions.py | inverse-swap var `yvar` random over `{y,x,z,w}\{xvar}`, leaks into intermediate trace lines | make `yvar` deterministic partner: `"y" if xvar!="y" else "x"` |
| 6.14.3 | functions.py | same swap-var bug over 6 of 7 trace steps | same deterministic-partner fix |
| 6.6.3 | algebra_core.py | `elimination = rng.choice(["x","y"])` picks the whole derivation **path**, question never states it (path-level guessability) | new `_system_question_elim` declares "by eliminating $x/y$" — both directions stay in coverage, trace knowable |

New spin slot `LINE_FORM_TARGET` wired through queries.py → banks/__init__ →
language/__init__ (all 3 `__all__` + PHRASE_BANKS). 6 variants, each names both x&y.

## Verification (No-Theater)
Determinism/knowability probed directly, not by eye:
- 5.10.3: 40 samples, every answer canonical `y = …`; strict spinner resolves the slot.
- 6.19.2 construct: 152 samples, answer-var == question-declared-var, **0 mismatch**.
- 6.14.2/3: 400 samples each, swap var is a pure function of input letter
  (**x→y, y→x, z→y**), deterministic.
- 6.6.3: 1500 samples, every question declares the eliminated var and it always
  equals the last-solved (back-substituted) var, **0 mismatch, 0 undeclared**.
- Diversity intact: 6.14.2 still shows all 6 question phrasings across seeds.
- Test suite: `tests/generators/` + `tests/data/` → **352 passed, 2 skipped, 0 failed**.

### Test fixed (not code): `test_stage5_question_spinning.py`
`_spun_questions` generated ONE problem (seed 123) and spun it; func_inverse_*
vary phrasing at *generation* time (rng.choice over 6 templates), so it only
passed when seed 123 happened to land on the one spin-slotted variant. Removing the
`yvar` draw shifted the stream off it. Fixed the helper to sample multiple math
seeds (probes the real generation-time diversity) — strengthens every assertion,
weakens none. Confirmed generator genuinely emits all 6 phrasings (25 skeletons/200 seeds).

## Secondary observations — reported to the maintainer, NOT fixed (his call / out of scope)
1. **5.3.1** (pre_algebra.py, `AlgTwoStepSmGenerator`): 20% "flip" renders question
   `b + ax = c` while scratchpad's first restate line is always `ax + b = c`. Values
   identical → knowable, but a mild SNR/consistency wrinkle (question order ≠ step-1 order).
2. **6.14.3 cosmetic**: inverse-rational traces carry zero-term clutter
   (`+ 0x`, `0 − 10y`, `y + −10`). Not guessability, but low-SNR magic-jump-ish noise.
3. **series.py deprecated (stage −2)** `ArithmeticSeriesGenerator`/`GeometricSeriesGenerator`:
   when `n>5` the question shows only 5 terms + `"+ ..."`, never `n` → sum answer not
   recoverable (multiple n → same question, different answer). Marked deprecated,
   `stage == -2`, replaced by Residual* (6.15.x); reachable only by direct name lookup.
   Also `sequences.py:134` `{d(n-1)}` calls an int as a function (latent crash) in the
   deprecated `ArithmeticSequenceGenerator`. Recommend deleting the −2 legacy set.

## Design principle reinforced
Variable-name / notation diversity is a *question* (input-parsing) skill, not a trace
skill. When a stage wants letter variety, the letters must be **declared in the
question** (5.10.2/5.10.4/literal_equations already do this correctly). When they
aren't declared, the trace uses canonical letters or a deterministic rule.
