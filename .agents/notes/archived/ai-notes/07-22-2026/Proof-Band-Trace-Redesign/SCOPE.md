# Proof-Band Trace Redesign (2026-07-22)

The maintainer's frame (CORRECTED): NOT "truncate to fit 512". Redesign traces for HIGH
SIGNAL DENSITY — express each real proof compactly; fitting the budget is the
consequence of good design, not the goal. Every offender wastes tokens on
low-SNR noise (case-dumps, 8-digit numbers, triplicated residue lists).

Scope answers: (1) Compact each to fit 512 (keep seq_len, protect throughput pass).
(2) Truncation + SOUNDNESS — swap coverage-only "self-contained" certs for real
recompute oracles; sweep 24-30 for the same unsound pattern.

## Offenders (token-length audit, real spin+format+tokenize, 12 spins)
| stage | generator | max tok | trunc | disease | fix |
|---|---|---|---|---|---|
| 25.1 | refute_proof_negation_25_1 | 486 | 0 | DONE | QR oracle C3, moduli {3,4,6,7,11,12} |
| 25.3 | refute_classical_raa_25_3 | 686 | 3/12 | A: 11-case dump (RAA field prop) | Euclid/valuation; keep classical_raa tactic; close coverage-only gap |
| 25.12 | refute_extremal_vieta_25_12 | 555 | 2/12 | B: 8-digit Vieta numbers | nt_vieta_* family, SMALL numbers |
| 25.15 | refute_mixed_multi_hypothesis_25_15 | 644 | 12/12 | B: multi-leaf + residue lists | shrink moduli per leaf |
| 30.11 | imo_lite_proof_repair_30_11 | 531 | 7/12 | B: big coords + long precond lines | smaller coords |
| 30.12 | imo_lite_full_mixed_30_12 | 546 | 12/12 all pts | B: 4-leaf assembly + coords + CRT | shrink each leaf's operands |
| 27.15 | geo_full_configuration_27_15 | 489 | at-risk | B: near ceiling | trim/shrink |

## Root architecture facts (from 25.1 work)
- Both branch_exhaustive checks (python proof_graph.py:556 + z3 modular_branch_exhaustive
  z3_backend.py:154) are COVERAGE-ONLY — never verify the arithmetic. "Self-contained"
  clashes are UNSOUND (would certify false negations). Real recompute must come from an
  external NT oracle.
- C2 needs a z3 SOLVER obligation present (branch_exhaustive gives it). Bare domain-oracle
  leaf can't reach C2 alone.
- Sound recompute oracles (nt_* in number_theory.py): quadratic_residue_contradiction,
  square_solve/square_residues (recompute root set), vieta_* family (integral_roots,
  second_root_descent, smaller_root, integrality_gate), prime_square_descent (_is_prime),
  legendre_nonresidue/solve, crt_pair, descent_*.
- 512-token limit fundamentally caps residue-list size; compact ARGUMENT (Euclid/valuation/
  Legendre) avoids listing residues at all where possible.

## Verification bar per generator (No-Theater)
200 seeds: cert accepted at >= required level; max real tokens <~470 (0 over 512);
deterministic same-seed; >=2 distinct answers; answer-only tamper 0/N survives;
FALSE-claim (forged wrong modulus/number) REFUTED by the oracle. Plus end-to-end
certified shard gen. Then run cert + curriculum test suites.

## COMPLETED (2026-07-22) — all 6 redesigned, sound, non-truncating
The maintainer reframe applied: NOT truncation — rebuilt each trace around its real proof at high SNR; compactness is the consequence.

| stage | redesign | oracle (sound recompute) | cert | tokens (was) | answers |
|---|---|---|---|---|---|
| 25.1 | QR non-residue (target=m-1), drop case-dump | nt_quadratic_residue_contradiction | C3 | 487 (686→) | 6 |
| 25.3 | classical_raa on non-residue (was field-prop case-dump) | nt_quadratic_residue_contradiction | C3 | 494 (686) | 8 |
| 25.12 | Vieta jump depth>=4 (no sqrt(k) shortcut), small operands | nt_vieta_second_root_descent | C2 | 386 (555) | 8 |
| 25.15 | drop decorative L_cases, make L_par load-bearing | QR + branch parity | C3 | 452 (646) | 24 |
| 30.11 | single-digit coords, drop unused D + dup narration | geometry_triangle_area + theorem_dependency_repair | C3 | 418 (531) | 3-31/pt |
| 30.12 | single-digit coords, CRT mod2/3, drop decorative L_cases | geometry_coordinate_distance + nt_crt_pair + algebra_inequality_gap | C3 | 415 (546) | 2-30/pt |

Verified each (real registry): all-accept at level over 200-300 seeds, 0 over 512, deterministic, answer-only tamper 0/24, FALSE-claim REFUTED by the recompute oracle. Full suite `pytest tests/certification/ tests/generators/` = 1013 passed, 1 pre-existing xfail. End-to-end certified shard gen (require_certification=True) all 6: 0 rows truncated.

Key SNR catches during integration (agent outputs verified, not trusted):
- 25.12 agent's depth-3 made answer=sqrt(k) (k in question) = trivial shortcut bypassing Vieta. Fixed: depth>=4 pool so only route is a'=k*b-a. Also stripped answer-leaking {a_prime} question templates.
- 25.15/30.12 both had DECORATIVE branch_exhaustive leaves (L_cases/L_par) earning zero cert credit (proof_graph genuine-leaf rule) — dropped as honest simplification, not just token-cutting.
- 30.11 `check: deps={...}` line is LOAD-BEARING (only catch for assemble-stripping under route: grammar) — kept.

## REMAINING (not done)
- 27.15 geo_full_configuration_27_15: at-risk (489 max, ~23 margin) but 0/12 truncating — monitor, lower priority.
- SOUNDNESS SWEEP of NON-truncating proof stages (24.6, 25.7, others using coverage-only branch_exhaustive): the 6 truncating ones are now sound, but a full 24-30 audit for the coverage-only pattern remains (scope item).
