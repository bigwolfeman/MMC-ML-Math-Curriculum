# Band D — Stage 57.x (Formal Atoms): Position on the Fold Recommendation

Builder: `_build_formal_atom_data`, rounded_closure.py:2123-2260.
TRACES.md (Ai-notes/07-10-2026/Stage-25-28-Proof-Design, §2.3) recommends
folding stage 57 into the proof band entirely. **I was asked to evaluate
that against the dumps and take a position.**

## Position: FOLD AND RETIRE. Concur with TRACES.md §2.3, with evidence.

What the dumps and source show:

1. **All seven lanes are answer-constant verdict flashcards.** Triage: 6/7
   substages emit ONE answer across 20 seeds; the 7th (57.5) has two
   (`applicable`/`blocked`). The answers are: `decomposed`, `rewritten`,
   `skeleton`, `exhaustive`, `applicable|blocked`, `refuted`, `normal`.
   None is a function of the sampled data beyond a binary in one lane.
2. **The traces carry zero per-sample information.** Example
   (band_57/stage_57.3.md): question "base=1, ih=P(n), step=P(n+1),
   base_cases=[1]" — the trace is the 10-line liturgy; nothing about
   induction is checked, instantiated, or even restated outside the b64
   blob. `P(n)` here is an uninterpreted string; there is no proposition.
3. **The sample space is 4 fixed tuples per lane** (`_case_pick` standard
   pools; edge pools unreachable per shared defect D4). 57.3's four
   variants differ only in which of two base-case lists is echoed.
4. **Every 57 skill already exists in the proof band with a real trace
   surface**, per the §2.3 fold map (57.1→24.1 `normalize:`; 57.2→24.4;
   57.3→26.2/26.3; 57.4→24.6 `branch_exhaustive` — certifying TODAY;
   57.5→24.11/24.12 `theorem_preconditions` — certifying TODAY;
   57.6→25.5; 57.7→24.15→29.4). I verified the two "certifies today"
   claims exist as oracle modules (`theorem_preconditions.py`,
   `formal_state.py` in certification/oracles/).
5. **Sequencing is upside down.** 57 sits AFTER stages 41–56 taught the
   same atoms implicitly and 30 stages after 24.x taught them explicitly.
   A flashcard layer that late cannot be load-bearing.

Additional argument TRACES.md did not make: stage 57 is the only place in
50–57 where the payload's `surface` contains **uninterpreted symbolic
strings** ("P(n)", "forall n>=0 P(n)", predicate names like
`divisible_by_3` with no witness computation). Under the new grammar these
are unfixable in place — a groundedness-compliant rewrite of 57 would
literally reproduce the 24.x–26.x designs. That is the definition of a
redundant stage.

## What survives, and where

Per §2.3, the `formal_*` recompute ops in oracles/rounded_closure.py are
implementation donors:

- `formal_rewrite_chain_polynomial` → trace-surface rewrite-chain check
  (24.4): each `rw:` line's polynomial equals the previous under
  normalization — this is a genuinely valuable NEW-OP for the whole
  unified grammar, not just one stage (it can audit `rw:` chains in ANY
  band-D exemplar).
- `formal_induction_skeleton` → 26.2/26.3.
- `formal_typed_counterexample` → 25.5 refutation witness: keep the good
  idea (hypotheses_true ∧ predicate_false, both recomputed), drop the
  current realization where `predicate_value: False` is asserted by the
  generator instead of evaluated. The donor logic must be extended to
  actually evaluate the predicate on the witness (e.g. `even(1)` →
  1 mod 2 = 1 ≠ 0), which the 25.5 design already specifies.
- `formal_case_split_partition` → the partition checker is duplicated in
  three places already (rounded_closure oracle, verified_goal oracle
  `partition` op, generators `_partition_ok`) — consolidation target for
  the implementation wave (util-folder rule).

One 57 lane has content the fold table maps but that I want to flag as
NOT redundant in substance: **57.5's "missing preconditions" set
difference** (required − known∪supplied) with a *computed* missing set is
a nice varied-answer micro-skill (answer = the missing list, not a
verdict). If 24.11/24.12 don't already emit the missing SET as the
answer, port that answer shape during the fold rather than the
`applicable/blocked` verdict.

## Fallback (if the maintainer wants zero churn in 41–57)

TRACES.md's fallback is "keep 57 as post-hoc review only". If so, it still
needs the D1–D4 fixes (b64 removal, dead-lane removal) at minimum, and the
answers must become computed (e.g. 57.4: answer = the case-class sizes
`3,3,2`; 57.6: answer = the counterexample value with the predicate
evaluated). But this is strictly worse than folding: it maintains a second
dialect of the proof-band atoms forever. Not recommended.

## Cert-oracle notes

`formal_statement_decomposition`, `formal_rewrite_chain_polynomial`,
`formal_induction_skeleton`, `formal_case_split_partition`,
`formal_theorem_precondition_match`, `formal_typed_counterexample`,
`formal_lean_normal_form` — all b64-parsing; on fold these ops retire from
the 57 path and their recompute bodies migrate per the map above
(KEEP-AS-DONOR). No trace-surface oracle work needed for 57 itself since
the stage retires.
