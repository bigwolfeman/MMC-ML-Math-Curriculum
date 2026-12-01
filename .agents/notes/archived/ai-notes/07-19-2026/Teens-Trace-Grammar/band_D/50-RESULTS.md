# D 50.x (stage-50 number theory) — implementation results (ImplCD3, 2026-07-19)

Migrated stage 50 (14 substages) onto the same trace_dsl / off-trace
cert_payload / independent-recompute-oracle machinery built for F41-49. No
stages.py merges (registry topology is ImplB2's) — every substage kept as a
distinct lane with a genuinely distinct computed skill.

## Substage skills (all computed answers, answer-in-question purged)
- **50.1** p-adic valuation via factor ladder (75%) + **LTE lane** (25%,
  fixes the "no LTE anywhere" D6 defect): v_p(aⁿ−bⁿ)=v_p(a−b)+v_p(n).
- **50.2 / 50.2.1–.4** multiplicative-order family, each a distinct answer:
  order (divisor-of-φ ladder) / coprimality-reject (`undefined`) / minimality
  (true order given a false claim) / subgroup index φ(n)/ord / cycle length.
- **50.3 / 50.3.1–.4** exponent reduction with theorem **routing**: auto
  fermat(prime)/euler(composite)/reject(gcd>1); fermat gate; euler gate;
  Wilson ((p−1)!≡p−1); reduced exponent E mod ord. Kills the "aᵖ⁻¹≡1 constant"
  defect — answers are residues, fully varied.
- **50.4** modulus selection: squares mod m enumerated, witness x or `none`.
- **50.5** quadratic-residue table: q sampled from residues AND non-residues
  (old code picked q from the residue set → constant true), witness or `none`.
- **50.6** divisor functions τ/σ/φ from the factorization (which function is
  sampled → 3× answer entropy).

## Wiring
- `rounded_closure_bandc.py`: +NT helpers +14 builders, added to `BUILDERS`
  (generate() auto-routes). Migration is now per-stage: the test split uses
  `MIGRATED = set(BANDC_BUILDERS)`, so 50.x is migrated while 51–57 stay on the
  legacy b64 path.
- `oracles/rounded_closure.py`: +15 `nt_*` families in `_BC_RECOMPUTE`
  (independent recompute; precondition gates raise `_BCRefute` → fail-closed).
- `scratchpad/gate_f4149.py`: +15 `nt_*` checks, sympy-independent
  (`n_order`, `totient`, `multiplicity`, `divisor_sigma`, `isprime`).

## Gate results (foreground, cited)
- 50.x independent gate, 14 × 200 = **2,800**: `min_uniq=5 arith_mismatch=0
  det_fail=0` (sympy recompute).
- Certification 14 × 40: all accepted at C2, `tamper_leak=0`.
- `pytest test_stage41_57_rounded_closure.py`: **15 passed** (MIGRATED now 68
  stages = 41–49 + 50.x).
- Full `tests/{generators,certification,traces}`: **19 failed** vs true baseline
  27 → **0 new failures mine**; all 19 are pre-existing (band-A 15-20, honest-C3
  wave, 58–62 unmigrated) and none touch rounded_closure / nt_ / stage 50.

## Stage 51 (added; NT band 50-51 now COMPLETE)
18 substages migrated the same way. Skills: 51.1 non-coprime CRT (compatibility
gate, answer=x or none); 51.2/.2.1-.4 descent family — Euclid→gcd, halving→step
count, Euclid→step count, valuation→v_p, lex→terminal pair (5 distinct answer
kinds, strict on-screen descent); 51.3/.3.1-.4 Vieta (second root by sum / by
product / integrality-gate roots-or-none / positivity / descent step); 51.4
multiplicative merge τ/σ of a coprime product; 51.5/.5.1-.4 Pell (one step /
nonsquare-gate reject / fundamental-seed search / recurrence step / 2nd-solution
ledger — magnitudes capped ≤4 digits per the doc's warning, D≤12, pair separator
`;` to avoid the thousands-comma parse collision); 51.6 assembly II = CRT→τ C2
fact-chain (F1 cited and consumed).

Gate (foreground, cited): 51.x 18 × 200 = **3,600** — `min_uniq=5
arith_mismatch=0 det_fail=0 cert_fail=0 tamper_leak=0` (hand-rolled Pell/CRT/
Euclid + sympy `divisor_sigma`/`multiplicity`/`integer_nthroot`, independent).
Bug caught by the gate: 51.5.1's valid-branch answer kept a comma
(`721,228`→parsed `721228`, ungrounded) — fixed to `;`. `pytest`: 15 passed
(MIGRATED now 86 = 41–49 + 50 + 51). Full suite: **16 failed** vs baseline 27 →
0 new mine (stage22 dropped 4→1 = concurrent fixes; none touch rounded_closure /
nt_ / 50-51).

## Remaining queue
52 analysis, 53 prob-stats, 54 linalg, 55 algorithms, 56 abstract-algebra
(band_D/52-53 + 54-55-56 docs) — same per-stage `BANDC_BUILDERS` migration; then
58–62 verified_goal REBUILD (genuine C3 ≥2-leaf citation DAG, deserves fresh
context); then 32.12/33.12 retrofit.
