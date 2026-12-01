# Band A Summary — stages 12.x–16.x (competition algebra, inequalities, FEs, combinatorics, number theory)

Validation gate: `./.venv/bin/python scratchpad/validate_exemplars.py band_A` →
**97 exemplars PASSED Trace.build(), 0 FAILED** (98 blocks; 1 quoted bad-style sample skipped).
All exemplar arithmetic was additionally machine-verified with throwaway sympy/python scripts.

## Family docs (10)

| Doc | Stages | Generator file |
|---|---|---|
| family_12.1-8_strategy_advanced.md | 12.1–12.8 | algebra/strategy_advanced.py |
| family_12.9-16_algebra_expansion.md | 12.9–12.16 | algebra/olympiad_expansion.py `_algebra_builder` |
| family_13.1-8_inequality_strategy.md | 13.1–13.8 | algebra/inequality_strategy.py |
| family_13.9-16_ineq_expansion.md | 13.9–13.16 | algebra/olympiad_expansion.py `_ineq_builder` |
| family_14.1-8_functional_equation_strategy.md | 14.1–14.8 | algebra/functional_equation_strategy.py |
| family_14.9-16_fe_expansion.md | 14.9–14.16 | algebra/olympiad_expansion.py `_fe_builder` |
| family_15.1-9_combinatorics_strategy.md | 15.1–15.9 | combinatorics/strategy.py |
| family_15.10-18_deep_strategy.md | 15.10–15.18 | combinatorics/deep_strategy.py `_stage15_builder` |
| family_16.1-8_nt_advanced_strategy.md | 16.1–16.8 | number_theory/advanced_strategy.py |
| family_16.9-18_nt_theorem_families.md | 16.9–16.18 | number_theory/theorem_families.py |

## Worst findings (implementation wave MUST NOT miss)

1. **Wrong-as-posed answers with oracle mirroring** — deep_strategy.py:211/:216 silently clamp
   (15.13 `min(n,10)`, 15.14 `min(n,20)`): a question stating n=99 is "answered" with C₁₀,
   and oracles/combinatorics.py:498/:514/:520 REPRODUCE the clamps, certifying the wrong
   answer. Fix generator sampling AND the oracle together; the oracle must refute, not mirror.
2. **Ungrounded-n still live in 14.5** (functional_equation_strategy.py:700-723) — the
   proposal's flagship bug: question says "for n>0", trace goal names a sampled n. The
   `_weighted_lane` demotion did not fix the groundedness. Exemplar states the query point.
3. **Answer collapse clusters**: 13.11–13.16 (5 constant verdict stages on one skeleton),
   12.15 ("same parity" 20/20), 16.1 (all lanes rejection verdicts), 14.10–14.16 pre-conversion
   remnants (56 lane-constant `stage_extra` prose blocks still emitted), 16.18 (four hardcoded
   problems, zero sampling), 15.15 (answer = echo of k, no math).
4. **Dead-rng helpers**: inequality_strategy.py:103 `_lane` and combinatorics/strategy.py:53
   `_signal` both ignore their rng and return the first variant — all "lane/signal variety"
   in 13.1–13.8 and 15.1–15.9 never existed (deep_strategy.py:47 has the correct rng.choice —
   util drift). Fix or (better) delete with the prose skeleton.
5. **Fabricated numbers in traces (theater)**: advanced_strategy.py:696 descent
   `measure_before=prime+1` is an invented measure; 14.6's "cycle reduction when possible"
   never computes the cycle; 12.7/12.1 factorizations and 15.x big counts (C(20,10), T(30),
   derangements) materialize with no visible work.
6. **Registry-name/title scramble** deep_strategy.py:561-563: `graph_coloring_basics_15_15`
   is expectation content, `trees_graph_counts_15_16` is degree feasibility,
   `expectation_indicators_15_17` is tree facts. Renames need the maintainer sign-off (run configs
   reference stage ids, but wandb greps will mislead until fixed).
7. **Duplication audit**: 16.9–16.18 largely re-runs 16.1–16.8 (CRT ×3, inverse ×2, LTE ×2,
   Euler/Fermat/Wilson ×2, Pell/two-squares/exp-Diophantine duplicated between 16.8 lanes and
   dedicated stages); 12.3/12.4/12.9/old-12.16 all sat on symmetric functions; 15.4 vs 15.13
   Catalan; 15.2 vs 15.17 tree degree sum. Consolidation tables are in the family docs; ~6
   freed 16.x slots have proposed fills (v_p(n!), primitive roots, general linear-Diophantine
   solution, bounded stars-and-bars, chained two-theorem inequalities).
8. **Magnitude blowups**: 999³-scale pools in 12.4/12.8/13.1/13.2 (answers to 10¹⁰),
   6-digit factorials in 15.x, 8-digit |z|² in 12.12. Caps specified per family (≤4-digit
   answers unless magnitude IS the skill).

## Cross-cutting design decisions taken (consistent across all 10 docs)

- Verdict-string lanes never exceed ~15% weight and always compute the failing gate on data;
  obstruction stages sample solvable/unsolvable ~50/50 with witness answers.
- Recognition stages (13.16/14.16/16.18) answer `route: value` composites with the routed
  tactic then EXECUTED; route set is a closed enum forced by goal shape.
- Checks are independent recomputations (other endpoint, second path, identity on t=2,
  perturbation point, Horner, swap-test), never answer restatements.
- Questions state ALL data the trace uses; decoy operands removed (deep_strategy k).
- Composite string answers (phi=…, tau=…; Python list reprs) split/normalized.

## Oracle impact (grep `src/olympiad_data/certification/`)

- algebra.py stage-12/13/14 checkers: mostly regex re-keying (given/goal formats); 13.8's
  checker upgrades from trusting the trace's `check: minimum=` to completing the square
  itself; prove_leaf leaf-checkers (:716-856) must be re-keyed to structured lines or retired.
- functional_equations.py: **major rework** — entire certify() path keyed to
  `prove_leaf: fe_candidate` machinery incl. the pinned 14.10 check string (:367-377); replace
  with per-stage recompute checkers. Its `_answer_line_error` never recomputes math (brief's
  known trap, confirmed).
- combinatorics.py: `_deep_*` clamp-mirroring must be removed (finding 1); verdict-lane
  checkers keep semantics; new checkers for the 15.2 incidence and 15.7 threshold lanes.
- number_theory.py (2,764 lines): best oracle family; problem_type re-keying + new expected
  functions for mixed solvable/unsolvable 16.1 and sampled 16.18.
- No NEW-OP registrations strictly required for band A exemplars (validator confirms core
  vocab suffices); optional `descent_step`/`normalize` registrations if the proof-band
  (Stage-25-28 TRACES.md) surface is unified into 16.4/16.6.
