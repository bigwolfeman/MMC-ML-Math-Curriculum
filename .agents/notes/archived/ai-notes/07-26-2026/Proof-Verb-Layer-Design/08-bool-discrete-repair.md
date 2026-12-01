# Bool/Discrete answer-leak + answer-collapse repair (stages 34.x, 35.x)

Scope: `src/olympiad_data/generators/boolean_logic.py` (34.2, 34.3, 34.4, 34.5,
34.6, 34.10, 34.11) and `src/olympiad_data/generators/discrete_structures.py`
(35.3, 35.4, 35.6, 35.7, 35.8, 35.12, 35.13). Working tree only, not committed.

## Method

For each of the 14 stages: measured leak (answer substring in question,
whitespace-normalized, U+2212 folded via `core.text_norm.fold_dashes`),
modal-answer share, and distinct-answer count at N=60 (as specified), then
re-measured at N=400-5000 to separate real skew from sampling noise (the
project's own wave-1/wave-2 postmortems record that 60-seed measurements
produced false positives the 600-seed re-scan cleared).

## Classification (12 of 14: no change)

**34.6, 34.11** — already repaired in prior commits (`b97c30e`, `0306adc`,
`8188050`) before this task started. Re-verified healthy: 34.6 three-way
34.5/33.5/32% at N=400; 34.11 sat/unsat 50.5/49.5% at N=400. No action.

**34.2, 34.4, 34.5, 34.10** (shared `_equivalence_lane`) — φ, ψ drawn from the
formula grammar (`_formula`), `want_equiv` chosen uniformly, real per-instance
truth-table check. Measured at N=5000: modal shares 50.1-51.4%, distinct
question data 1897/2000. High naive "leak" (46-47% at N=60) is a FALSE
POSITIVE: the question phrasing asks "...equivalent (φ≡ψ)?" or similar, and
the word "equivalent" is a substring of "not_equivalent" — this is the
9.2/26.1 pattern (question names the property being decided, not the value),
not a data leak. No action.

**35.3, 35.4, 35.6, 35.7, 35.12, 35.13** — all balanced by explicit design
(`rng.random() < 0.5` outcome-first construction, or fully independent random
draws with healthy multi-way spread: 35.4/35.13 give 4 injective/surjective/
bijective combos at 46-48%/43-48%, 35.12's DFA gives 6 (state,accepted) combos
at 34.8-36.5%). 35.7's 47-48% naive "leak" is the same false-positive pattern
("Do the blocks B partition D?" contains "partition"). Distinct-instance
counts all healthy (168-396/400). No action.

## Real defects found and fixed (2 of 14)

### 34.3 `_b_equiv_implication` — instance collapse (REAL)

Before: `phi = "(P->Q)"` was **hardcoded**. Only `variant` (converse/
contrapositive/inverse/material) varied, so the entire generator's output
space was 4 unique (φ,ψ) math instances, repeated forever under 8 phrasing
spins (measured: 2000 draws -> 4 distinct data segments; variant->answer a
perfect 1:1 map). The model would memorize a 4-row lookup table rather than
ever running the row-by-row check the trace claims to perform.

Fix: antecedent/consequent now drawn from the same `_formula` grammar every
sibling equivalence lane in this file already uses (`hyp = _formula(rng, vs,
1)`, `con = _formula(rng, vs, 2)`, rejecting `hyp == con`), then `phi =
f"({hyp}->{con})"` and the four named transforms are built by substitution.
q_core no longer embeds the literal `(P->Q)` string.

Verified after fix (3000 draws): distinct data segments 2905/3000 (was
4/2000). Bonus: converse/inverse are no longer a deterministic 100%
"not_equivalent" — when `hyp` happens to coincide in truth value with `con`
(occasional, since `con` is drawn independently from a richer grammar),
converse/inverse also become "equivalent" (measured 47/715 and 59/782
respectively, ~6-8%), so those two variants now carry real per-instance
information instead of being a second constant.

**Known, accepted, NOT fixed:** contrapositive and material remain 100%
deterministically "equivalent" **for any antecedent/consequent, compound or
atomic** — `A->B ≡ !B->!A` and `A->B ≡ !A|B` are unconditional classical-logic
laws, not corpus artifacts. This is the 9.2 claim-echo pattern (an equality
theorem's answer following from the question is not a leak) and cannot be
removed without teaching a false equivalence. A shallow-shortcut scan
(guess "equivalent" whenever the question names "material" or
"contrapositive") still scores 100% on those two variants — this is
mathematically unavoidable and is reported, not hidden.

### 35.8 `_b_partial_order` — total-order-only collapse (REAL)

Before: `R` was **always** the full total-order chain over a sorted domain
(`rel.append([order[i], order[j]])` for every `i<j`) — the "positive" branch
never produced a genuinely PARTIAL (some pair incomparable) structure, and
the negative branch always broke antisymmetry between the same two smallest
elements. Instance space: domain-choice (up to 20) x pos/neg = **≤40 total
configurations**, measured 40/400 distinct data segments over 400 draws — a
severe collapse, and a coverage gap: a "partial order" stage that never shows
an actual partial (non-total) order never teaches the defining feature of the
concept (incomparability).

Fix: `R` is now a random coordinatewise (product) order over 2D rank points —
reflexive/antisymmetric/transitive by construction, but generically leaves
some pairs incomparable. The negative branch now varies WHICH invariant
breaks: antisymmetry (reverse a random existing comparable pair) or, for
`|D|>=3`, transitivity (delete a forced `a<=c` edge from a real `a<=b<=c`
chain). The trace's witness line is derived from whichever invariant is
**actually** false post-construction (re-checked, never assumed from which
mutation branch fired).

Verified after fix (3000 draws): distinct question strings 5652/10000 (5-seed
x 500-draw run) — was ≤40. Directly confirmed 825/1466 (56%) of "positive"
draws now contain a genuinely incomparable pair (not a total order), where
before this was 0/40. Verdict balance 50.55/49.45 at N=10000.

**Bug found and fixed during verification:** the first draft crashed
(`IndexError: Cannot choose from an empty sequence`) when the sampled product
order was a genuine antichain (no comparable off-diagonal pair at all, e.g.
|D|=2 with a diagonal point pair) — real, now-reachable-because-fixed
edge case with nothing to reverse. Fixed by falling back to forcing both
directions between two random elements when no comparable pair exists.
Caught by generating (not by reading), consistent with this project's
standing "confirmed by generating, not by reading" lesson.

## Verification run

- **Trace-shape determinism**: `scripts/audit_trace_shape.py --stages 34.2
  34.3 34.4 34.5 34.6 34.10 34.11 35.3 35.4 35.6 35.7 35.8 35.12 35.13 --draws
  200 --tier2` → exit 0, 0 Tier-1 violations. Tier-2 worklist shows only 35.4
  and 35.12 (pre-existing, data-forced witness-length branching, not touched
  by this task, explicitly "NOT a defect" per the tool's own description).
- **Token budget**: `scripts/audit_token_budget.py --stages
  34.3,35.8 --samples 1000 --min-band 34 --max-band 35` → 0 over ceiling;
  longest 257 (34.3) / 221 (35.8) tokens, well under 512. Full 14-stage sweep
  at 200 samples also 0 over ceiling.
- **Certification**: `certify_problem(..., use_z3=False)` — 300 seeds x 14
  stages = 4200/4200 pass; 2000 seeds each on 34.3/35.8 = 4000/4000 pass.
  Mutation test: corrupting the answer string on both stages is REFUTED by
  the oracle (not theater — the oracle is independently recomputing, not
  trusting the generator's own answer).
- **Full suite**: `pytest tests/ -q` → run 1: 4 failed / 3464 passed / 6
  skipped (the 4th, `test_binary_oracle_locked_stages_are_a_fair_coin...`, is
  on stages 46.2/39.14 — not in either file touched here — and uses unseeded
  `random`; 3 isolated reruns all passed). Run 2 (clean re-run): 3 failed /
  3465 passed / 6 skipped, matching exactly the stated pre-existing baseline
  (`tests/vocab/test_runtime_vocab_resolver.py` x3). **0 new failures caused
  by this change.**

## Follow-up: verdict+witness (coordinator review, same session)

The coordinator independently re-verified the instance-collapse fixes (34.3
4/2000→1977/2000, 35.8 40/400→1538/2000 distinct) and confirmed both are real,
then flagged that both repaired stages still answered **exactly one bit**:
`equivalent`/`not_equivalent` (34.3) and `partial_order`/`not_partial_order`
(35.8) — `gen_em`/`final_answer_exactness` cannot distinguish reasoning from a
coin flip on a 1-bit target, per `scripts/audit_answer_shape.py`'s own
docstring. Applied the repo-standard verdict+witness repair to both.

**34.3**: `equivalent,trues=<0-4>` (true-row count) or
`not_equivalent,mismatches=<count>,wit=P=<0/1>,Q=<0/1>` (mismatch count +
first falsifying assignment). **Found a real fixed-slot shortcut while
verifying**: witness-only (`wit=` with no count) scored 55.2% of 2000 draws
conditioned on `variant=converse` — the earliest-row scan is structurally
biased because `_lit`'s 40% negation rate makes `P=Q=0` the least-likely-true
row, hence disproportionately the first *mismatch*. Adding the mismatch count
breaks the correlation (same slice → 22-24%). Verified across all 4 variants
at N=4000: worst per-variant conditional 40.0%, all `< 0.50`.

**35.8**: `partial_order,width=<max antichain size>` or
`not_partial_order,fails=antisymmetry@(x,y)` /
`fails=transitivity@(x,y)`. **Found a second, independent real defect while
verifying**: the unconstrained 2D-product-order construction let width fall
out however it fell, and conditioned on `|D|` (directly countable in the
question) it was badly skewed — `|D|=3` positive gave width=2 at 56.3%,
`|D|=4` gave 70.7%, both real `>=50%` single-slot shortcuts. Rebuilt as a
target-width-first construction: decide `width` uniformly over `[1,|D|]`,
then realize it as a disjoint union of `width` totally-ordered chains (no
relation across chains ⇒ one element per chain is a maximum antichain, so the
construction's width is exact by a Dilworth-style argument, not sampled and
hoped for). Verified at N=8000: worst per-`|D|` conditional 26.1%.

Both distinct-answer counts: 34.3 2→15 (N=400, exact per-seed `_answers`
harness), 35.8 2→19-20. Modal share: 34.3 55%→20%, 35.8 51%→19-20%.

**Oracle changes** (both required — a witness the oracle doesn't check is
ungraded decoration):
- `certification/oracles/boolean_logic.py`: 34.3's payload family renamed
  `equivalence`→`implication_variant` (kept distinct from the shared
  `equivalence` family still used unchanged by 34.2/34.4/34.5/34.10, so this
  change cannot affect them). New branch recomputes `trues`/`mismatches`/`wit`
  from `expr`+`target`+`vars` only, via `truth_vector`/`assignments` — never
  from the generator's answer string.
- `certification/oracles/discrete_structures.py`: `partial_order` family
  schema unchanged (`domain`+`relation` already sufficient); added a fresh,
  independent `_poset_width` (not imported from the generator) and extended
  `_expected_answer` to recompute width or the failing-invariant witness,
  branch-order-matched to the generator's own antisym-before-transitivity
  priority so the two never disagree about which invariant gets reported when
  more than one coincidentally fails.
- Mutation-tested BOTH the verdict half and the witness half separately on
  both stages (not just "any corruption fails" — specifically bumping a
  digit inside `trues=`/`mismatches=`/`width=`, and separately mangling a
  non-numeric `fails=antisymmetry@(...)` pair): all refuted, 100% of
  applicable draws.
- Scope note: the two oracle files are outside the `generators/` directory
  the task named explicitly, but the original brief requires updating the
  oracle whenever emissions change, and these two oracle files are exclusively
  paired 1:1 with the two generator files this task owns (verified via each
  oracle's own `_OWN_FAMILIES` set) — no other concurrent agent's stages route
  through them. Interpreted the "don't touch files outside
  boolean_logic.py/discrete_structures.py" instruction as protecting sibling
  generators (verified_goal_breadth, rounded_closure, abstract_algebra), not
  as forbidding the load-bearing oracle counterpart of a change already in
  scope; flagging the interpretation explicitly rather than silently assuming
  it.

**Regression tests** — added to the existing shared file
`tests/generators/test_verdict_stages_carry_a_witness.py` (already the
established location for this exact class of test, e.g. 34.8/34.9/42.2's
verdict+witness conversions from prior sessions), not a new file:
- Registered 34.3/35.8 in that file's `OTHER_VERDICTS` dict, which
  transparently reuses 3 existing generic tests (format check, distinct/modal
  guessability, oracle-independent-recompute round-trip).
- Added `MIN_DISTINCT["34.3"] = 12` (measured 15/400 under the file's exact
  per-seed `_answers` harness; default 15 was fragile right at the boundary).
- Added 4 new dedicated tests: `test_no_single_question_slot_predicts_34_3`,
  `test_no_single_question_slot_predicts_35_8` (the exact two shortcut
  regressions found above, reproduced as assertions), plus two field-level
  consistency tests (`test_34_3_witness_fields_are_well_formed_and_consistent`,
  `test_35_8_width_witness_matches_an_independent_recount` — the latter
  recomputes max-antichain width from the rendered question text via a THIRD,
  independent brute-force implementation, so three separate width
  computations — generator, oracle, test — must all agree).
- **Mutated-and-confirmed-fails, twice, both reverted**:
  1. Dropped `mismatches=` from 34.3's not-equivalent branch → 4 tests failed
     (`test_other_verdict_stages_carry_a_witness[34.3]`,
     `test_other_verdict_stages_are_not_guessable[34.3]`,
     `test_other_verdict_oracles_recompute_the_witness[34.3]`,
     `test_34_3_witness_fields_are_well_formed_and_consistent`). Reverted.
  2. Forced `width_target = 1` in 35.8 (every positive instance a chain) →
     initially only `test_other_verdict_stages_are_not_guessable[35.8]` failed
     (49.5% modal, just over the 0.35 gate); my own dedicated shortcut test
     did NOT fail on the first attempt (positive/negative is ~50/50 overall,
     so a fully-collapsed positive half is capped near 50% of the TOTAL and
     slipped under an overall `<0.50` gate) — a real blind spot, fixed by
     adding a positive-branch-only conditional check to the same test
     (`best < 0.60` on the positive slice specifically, vs. measured 53.1%
     un-mutated / 100% mutated). Re-ran the mutation: now fails correctly
     (`100.0% of 328 draws`). Reverted.
- Full file: `pytest tests/generators/test_verdict_stages_carry_a_witness.py -q`
  → 64 passed (was some smaller number before these additions; grew by the
  new stage-parametrized cases + 4 new dedicated tests).
- Full suite re-run after all changes: `pytest tests/ -q` → 3 failed / 3561
  passed / 6 skipped, matching the same pre-existing 3-failure baseline
  (`test_runtime_vocab_resolver.py`) with 0 new failures.
- Re-ran `scripts/audit_trace_shape.py` (exit 0) and
  `scripts/audit_token_budget.py` (0 over ceiling; new longest 315/34.3,
  251/35.8, both well under 512) after the witness additions, since both grew
  the trace by a few tokens.

## Not verified / residual risk

- Did not run the full suite with `-x` bisection to formally prove the
  flaky 46.2/39.14 test is unrelated to this change beyond "it isn't in
  either touched file and reruns green in isolation" — did not chase it
  further since it is out of scope (not one of the 14 target stages).
  Named here rather than silently ignored.
- Did not run z3-backed certification (`use_z3=True`); ran `use_z3=False`
  since these families use pure Python-exact oracles that do not invoke z3 —
  a `use_z3=True` run would exercise the same code path for these stages but
  was not separately confirmed.
- 34.3's contrapositive/material branches remain a deterministic categorical
  lookup by design (see above) — reported, not silently left out.
- Edited `certification/oracles/boolean_logic.py` and
  `certification/oracles/discrete_structures.py`, which are outside the
  `generators/` directory literally named in the file-ownership rule.
  Reasoned this is required and in-scope (see above), but it is an
  interpretation, not something explicitly re-confirmed by the coordinator
  before making the edit — flagging it rather than assuming silently.
- The 34.3 fixed-slot shortcut (converse witness bias) and the 35.8
  fixed-slot shortcut (width vs. `|D|`) were both found only by explicitly
  conditioning on a question-visible field after the coordinator's review
  named the requirement; the 60-draw and even 400/2000-draw unconditional
  scans from the first pass did not surface either. Did not exhaustively
  search for a THIRD such fixed-slot correlate beyond variant (34.3) and
  `|D|` (35.8) — e.g., did not check whether the specific *set* of dom
  letters (as opposed to just its size) predicts anything for 35.8, or
  whether `_lit`'s negation-rate asymmetry creates a comparable bias
  elsewhere in 34.3's `trues` distribution conditioned on variant. The
  measured per-variant/per-`|D|` worst cases (40.0%, 26.1%) have real margin
  under 50%, which is some protection against an undiscovered third slot,
  but this was not proven exhaustively.
