# 32.8 onward: rebuilt, and the rollback that makes it reachable

**Date:** 2026-07-25. Commits `f7f80bf` (generators + gate) and `87d0db3`
(resume guard). Supersedes the queue in `00-handoff.md`.

## What was actually wrong

Replaying each stage's EMITTED trace through the strict groundedness rule (the
harness is `scratchpad/strict_scan.py`, method below) gave a per-stage rate of
draws carrying a value no line derived:

| stage | before | defect |
|---|---|---|
| 33.13 | 100% | `(s−1/2)(s−3/2)=0` — both roots by factorisation fiat |
| 33.6 | 85% | two matrix products as four bare vectors; `det(P)` asserted inside the gate that depends on it |
| 33.12 | 80% | `L_eig tr=0,det=−4→λ=−2,2` — trace, determinant AND both eigenvalues behind one arrow |
| 32.8 | 44% | adjugate swap, 2 sign flips, 4 divisions, up to 4 reductions in one `rw:`; `check:` touched 1 of 4 entries |
| 33.14 | 41% | `det=3/4` asserted, no `a·d−b·c` anywhere |
| 33.5 | 28% | `check: Av−λv=[0,4] ✗` printed without subtracting |
| 33.4 | 21% | roots by fiat; `λ²−4λ+−12`, `(λ−−2)` |
| 32.9 | 4% | `rref pivots=(0,1)` asserted; `check: rank+nullity=3` is a TAUTOLOGY (nullity was defined as 3−rank two lines up) |

All 16 rebuilt stages now build with `strict_grounding=True`, so the DSL refuses
a regression at generation time. **The rate is now 0% by construction, not by
measurement.**

Four checks were constant strings or restatements and could not fail on a wrong
answer: 33.7 `(v−proj)·u=0 ✓`, 33.8 `u1·u2=0 ✓`, 32.9 `rank+nullity=3`,
33.1/33.2 echoing their own determinant. All replaced with computations.
33.13's answer space widened 15 → 51.

## THE GATE HAD A THIRD HOLE (fixed)

`00-handoff.md` listed two structural holes in `strict_grounding`. There is a
third and it blocks honest traces rather than admitting bad ones:

**A comma groups thousands in `1 + 80,144` and separates elements in
`Av=[39,102]`.** Insisting on the grouped reading MANUFACTURED the literal
`39102` and rejected the trace that had computed 39 and 102 on the two lines
above. Any 2-vector whose second component has exactly three digits hit this.

A line is now called out only when unaccounted for under BOTH parses, and
`_produces` reads each side the same way. Verified this costs nothing on the
motivating failure: 37.5's `Cov=[[8/3,−16/3],[−16/3,146/9]]` is still rejected.
The documented cost is a ROUND thousands value introduced uncomputed (`x=2,000`
splits to a free 2 and a discarded `000`).

**Holes 1 and 2 from `00-handoff.md` are still open** (verdict-blind,
logarithm-blind).

## `--start-stage` DOES NOT ROLL A RESUME BACK

This is the finding that mattered most and it was not in any note.

`train_olympiad.py:4099` restores `curriculum_state` from the checkpoint. The
redirect at `:4116` fires ONLY when the checkpoint's stage is absent from the
schedule. 37.5 is present, so `--start-stage 32.8` was **silently discarded** —
the run would have resumed at 37.5 and said nothing.

Forcing the stage would not have worked either: all 67 completion trackers in
[32.8, 37.5] sit at `consecutive_perfect == target`, and `completion.py:262` is
a pure state comparison needing no fresh eval, so the run graduates one stage
per step straight back to 37.5.

Two changes:
- `scripts/rollback_curriculum_stage.py` — rewinds the stage, drops the
  graduations, resets tracker PROGRESS (not policy), drops the shard-manager
  resident set. Weights/optimizer/`global_step` untouched. Writes a NEW file.
- `resolve_resume_stage_redirect()` now RAISES on a backtrack request with a
  pointer to that script. Extracted from the ~4000-line entry point so it is
  testable; `tests/training/test_resume_stage_redirect.py` covers 5 cases.

### The rolled-back checkpoint is written and verified

    checkpoints/morph_seed_d512_warmup_all_v2_newgrammar/final_step_5261669.rollback_32_8.pt

- current_stage 37.5 → 32.8 (curriculum AND sampler)
- graduations 690 → 623, last entry `('32.7', 4789201)`
- 67 trackers reset; **32.7 and everything below untouched**
- generator weights bit-identical across all 177 tensors; optimizer step and
  `global_step` (5,261,669) identical
- the original file is unmodified

**Shards are RAM-only** (`shard_manager.py:1583`) and regenerate by calling the
live generators (`:840`). There is no disk cache to invalidate — but the process
MUST be restarted for the new generator code to be imported.

## STILL BROKEN, AND BELOW THE BACKTRACK POINT (needs a ruling)

These are real, measured, and **frozen** because they sit before 32.8:

- **32.5 — 97% of draws carry an ASCII-minus glyph split.** `given:` renders
  `-6x+-5y=-1` one line before `det=[−6·−1−−5·−5]`. Two f-strings,
  `linear_algebra.py:213` and `:245`. Changes question text = data change.
- **32.6 — the rref is asserted.** `eval: rref=[[1,−1/2],[0,0]]` with nothing
  producing it, 32% uncomputed / 15% strict. `check: pivots=(0,1) ✓` restates it.

Backtracking to **32.5** instead of 32.8 costs 3 extra stages (32.5/32.6/32.7)
against a 5.26M-step run. The rollback script takes `--to-stage 32.5` as is.

## NOT VERIFIED

- **The rolled-back checkpoint has never been loaded by `train_olympiad.py`.**
  Structure verified field by field; the actual resume was not run (GPU in use).
  This is the one thing to watch on relaunch.
- 33.11 positive-definite ends at `qed:` with no check at all. 0% strict, both
  Sylvester minors computed, verdict follows — weakest remaining, not broken.
- Bands 32.1-32.4, 32.7, 32.10 were left alone (clean at HEAD, and frozen).

## METHOD

- `scratchpad/strict_scan.py` replays emitted traces through the strict rule.
  **It does not know about `extra_literals`**, so stages declaring the
  quadratic-formula 4 or 32.9's column-count 3 read as failing there. The
  authoritative check is that the generator BUILDS.
- **Mutation-test every test.** All 7 restored defects fail their tests; the
  restored silent-discard fails its test. Two earlier sessions shipped tests
  that asserted internals and passed on broken code.
- Token budget measured with the 17 special tokens actually registered
  (vocab 49168). Worst case 462/512 at 32.8 and 33.6 over 500 draws/stage. The
  naive measurement without special tokens reads ~50 tokens high.

## Line budgets are now in ONE place

`tests/generators/_line_budgets.py`. Two test modules had drifted into duplicate
hand-maintained elif chains over the same stages, with the comments copy-pasted.
