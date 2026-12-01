# Agent Note: rules over the admitted pool (duplicates, held-out groups, weight on copies and constants)

Status: implemented

Date: 2026-11-07. Author: W-ADM (Claude). Source: the 2026-11-06 training-data audit (Q-MIX W1, Q-LEAN W1/W4, Q-PY
W3/W4; synthesis section C, decisions D5 and D9). Builds on
[the pool instance floor](2026-11-06-pool-instance-floor-and-untrained-holdout.md); supersedes nothing.

## Problem

Admission judges each draw alone, so it cannot see four defects that only the whole pool shows.

- 41,668 of 265,189 admitted rows (bands 2-84, seeds 1-400 at 3f2124b) repeat a (question, program) pair another row
  holds: 35,099 inside one stage, 6,569 copies of a lower stage's row (2.10.3, 2.12.3, 23.4, 23.6 and 23.9 are
  nothing else).
- The held-out split was `seed % holdout_modulus`. One question is drawn at many seeds, so held-out rows had their
  question in training (Q-MIX: 22.5%). Hashing the question alone is not enough: at modulus 10, 5,749 held-out rows
  still had their program, and 6,397 their instance, in the stage's training rows.
- The 5x Lean weight sat on copies and constants: a hole that restates a hypothesis (`(h3 : dist B C = 760) : dist B C
  = 760 ∧ …`) and the parting point of a stage whose pool never draws the other outcome (the CRT `(` of 18.14).
- Nothing refused a row longer than the model context.

## Decision

`tool_records/pool_rules.py`, run by `admission.apply_pool_rules` after the collision gate. Every removed row gets
exactly one reject code; rules run in a fixed order on the rows the earlier rules kept.

- `over_model_context`: trained tokens over `trained_form.model_context_limit()` (the HF config's
  `max_position_embeddings`, 8,192, the number the trainer checks). Removes 0 rows today.
- `duplicate_row`: one copy per (question bytes, program bytes); the lowest stage in curriculum order, then seed,
  lane and tool, keeps it. The lowest stage is the first exposure in every schedule, and the order reads only the row.
- `split_key` on every row: rows linked by a bare question, a program or an instance are one group, keyed by its
  smallest bare question. The reader holds out a row when `split_key % modulus == 0` (`tool_variants.is_heldout_row`).
  Held-out leak at modulus 3, 7 and 10: 0 rows. A pre-W-ADM pool splits by its bare-question hash.
- Weight rules write `weight_spans`/`weight_rule` on Lean rows and keep `answer_spans`, which the RL reader and the tool
  scorer read: `hypothesis_restated` (209 rows, 9.13 and 9.7) and `one_outcome` (1,383 rows, 8 stages). The reader
  weighs `weight_spans`; a weight rule may only remove weight (checked at load).
- Behind flags that default off, measured by `scripts/trace_design/pool_rule_census.py`: `one_step_response` (W1/W2
  pool-wide; removes 2% or more of 13 bands at 5 digits), `body_cap` and `distinct_share_floor` (decision D5).

## Alternatives considered

- Held-out split by the question hash only (the audit's quick win): leaves program and instance leaks (above).
- Writing a held-out flag at admission: fixes the modulus at admission; the split key keeps it the trainer's choice.
- Unweighing by removing spans from `answer_spans`: breaks `rl.answers.LeanGold`, which places every hole in a span.
- Weighing 26.17's right-hand coefficient as `claim_statement_hole` (audit item): the coefficient equals the
  left-hand one and the question's number in 400/400 rows and the rest of the right side never varies, so it would
  weigh a copy. Not done.
- Duplicate owner by the highest stage or by "the lane's own stage": the first has no reason; the second is not
  derivable from a row.

## Consequences

- The composer still splits by seed until `phase_compose._pool_seeds` calls `tool_variants.admitted_stage_split`
  (W-ADM hook). Under the split key, 24 small stages have no held-out row; they train and are not scored.
- A pool admitted after W-ADM carries `instance` and `split_key` on every row. Adding rows can merge groups and move a
  row to the other side; the pool fingerprint includes the files, and a seed-split checkpoint does not resume.
- `distinct_share_floor` at 0.5 removes all of bands 21 and 47: decide D5 per band, not with one number.
