# Family 30 — IMO-Lite Capstone (30.1–30.12)

## 1. Family map

`src/olympiad_data/generators/imo_lite_stage30.py` — three builders
(`_single_domain_builder` 30.1–30.6, `_mixed_builder` 30.7/30.8,
`_special_builder` 30.9–30.12), lane table :38–49, spec table :744–755.

Health split (triage): **healthy** — 30.4 (14), 30.5 (3→more with pools),
30.6 (10), 30.7 (15), 30.8 (17), 30.10 (4); **collapsed** — 30.1/30.2/30.3
(`answer = "proof assembled"`, :271/:330/:365), 30.9 (`contradiction
assembled`, :588), 30.11 (`theorem repaired from coordinate witness`, :661),
30.12 (2).

## 2. Diagnosis

The stage is the band's terminal boss and it is HALF right: the geometry / NT /
combinatorics / mixed builders answer computed values (`dist2`, `residue mod
modulus`, `edges`, `image_radius`). The collapsed half is the same
value-computed-then-discarded pattern as 19/22/28:

- 30.1: eight lanes (`zero_intercept`, `unit_slope`, `target_one`, …) all
  produce affine values that never reach `answer:` (:271).
- 30.2: gap lanes → `"proof assembled"` (:330).
- 30.3: FE finite-domain lanes → `"proof assembled"` (:365) with hardcoded
  domain/codomain tables (samples show `domain=(0,1,2), codomain=(1,3,5)` and
  `f(x)=2x+1` fixed).
- 30.9: QR contradiction with modulus 7 targets — table computable, answer
  constant (:588).
- 30.11: repair witness computed from coordinates, answer constant (:661).

## 3. Redesign (same laws as 19/22/28; only stage-specific notes here)

| Stage | New answer | Note |
|---|---|---|
| 30.1 | the certified affine value | lanes already sample slope/intercept/target — one-line change of intent |
| 30.2 | the gap value + eq_iff verdict | equality lane answers `0, attained` |
| 30.3 | the FE's value table at the stated domain, e.g. `{1,3,5}` | SAMPLE the candidate (a∈{2,3}, b∈{0..3}) and the domain size — currently frozen |
| 30.9 | the recomputed residue table `{0,1,2,4}` (mod 7) | verified: squares mod 7 = 0,1,4,2 — targets 3/5/6 are the nonresidues, sampled |
| 30.11 | the repair witness value (area2 / power) | as family_19 §19.17 |
| 30.12 | the final combined value of the leaf chain | see below |
| others | keep computed answers | payload discipline only |

### 30.12 full-mixed exemplar (chained, verified)

Q: *"Assemble: (1) $x\equiv 3\pmod 4$, $x\equiv 1\pmod 3$ — find $x \bmod 12$; (2) gap of $a^2+b^2\ge 2ab$ at $a=x\bmod 12$, $b=2$; (3) $OP^2$ for $P=(b, \text{gap})$. Close the three-leaf chain."*

(Long-form proof_graph surface, 14 lines — excluded from the ≤10-line
mechanical gate pending the step-budget decision; NEW/long-form ops:
`lemma`, `depends_on`, `assemble`.)

```text
given: preconditions={P0}; x≡3 (mod 4), x≡1 (mod 3); b=2; O=(0,0)
goal: chained leaves; final OP²
lemma: L_crt x=7: 7=4+3, 7=2·3+1
depends_on: L_crt <- {P0}
verified_by: L_crt <- nt_crt_pair
lemma: L_gap a=7: (7−2)²=25
depends_on: L_gap <- {P0,L_crt}
verified_by: L_gap <- algebra_inequality_gap
lemma: L_dist P=(2,25): OP²=4+625=629
depends_on: L_dist <- {P0,L_gap}
verified_by: L_dist <- geometry_coordinate_distance
assemble: target <- {L_crt,L_gap,L_dist}
check: deps={L_crt,L_gap,L_dist}; 2²+25²=629 ✓
answer: 629
```

(Verified: 7 mod 4=3 ✓, 7 mod 3=1 ✓; (7−2)²=25; 49+4−28=25 ✓; 4+625=629.)
Every leaf consumes its predecessor — the IMO-lite claim finally means
something. 14 lines: the raised proof-band step budget (family_24_27 Delta C)
is a prerequisite for this stage.

## 4. Coverage report

- 30 has no lane where the SOLVE PATH must be chosen (every question names its
  leaf family). Given stage 17's redesigned `route:` skill, a 30.13
  "unlabeled mixed" lane — question states only the problem, trace must emit
  the route and the chain — is the natural capstone and directly measures
  whether the 17→30 arc composed. Recommend adding it after the band
  stabilizes.
- 30.3's FE band never rejects a non-solution candidate; one reject lane
  (candidate fails at a stated witness → answer the failing pair) closes the
  loop with 14.x/22.9.

## 5. Cert-oracle notes

- Same oracle set as 19/28 (`nt_crt_pair`, `algebra_inequality_gap`,
  `geometry_coordinate_distance`, QR contradiction, inversion formula,
  proof_graph) — long-form surfaces KEEP-PARSEABLE; chained depends_on legal.
- 30.9 keeps the `check: expected_refutation=quadratic_residue; …` line
  (recomputed, any modulus) — answers-as-tables don't disturb it.
- 30.10's inversion surface is the TRACES 27.12 template — keep verbatim
  (production-verified pair).
