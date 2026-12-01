# Family 28 — IMO Multi-Lemma Assembly (28.1–28.15)

## 1. Family map

`src/olympiad_data/generators/olympiad_capstone.py`, branches 28.1 :893 through
28.15 (one branch per substage; shared question scaffolding with the 17.8/18.9/
19.10 flashcard machinery). TRACES.md §2.2 moves this content (ex-24.x) here
**unchanged** — so the *position* is settled; the content inherits every defect
diagnosed in family_19 §2, verbatim:

- 14/15 substages answer a constant status string (`proof leaf assembled`,
  `assembled`, `contradiction assembled`, `kernel checked`); only 28.6 reaches
  2 distinct answers.
- The leaf VALUES are computed and discarded (28.1: `f(x)=34x+6; target=40` →
  value in `prove_leaf:`, answer constant).
- Step budget: means 11–18, wrapping tokens (28.15 sample wraps at `<|9|>`).
- 28.1/28.4 duplicate 19.10/19.14/30.1/30.5 at identical difficulty.

## 2. Redesign

28 keeps the **TRACES long assembly form** (claim/lemma/depends_on/verified_by/
assemble/check) as the band's canonical C3 surface — per family_24_27 Delta C
this requires the raised step budget; 28 is the stage that most needs it.
Content deltas:

1. **Answers = certified values** (family_24_27 Delta B, same mapping): 28.1
   affine value; 28.2 gap; 28.3 FE table values; 28.4 CRT residue; 28.5 the
   concluded angle/power; 28.6 the count; 28.7/28.8 the combined cross-domain
   value; 28.9 partition + concluded fact; 28.10 the clashing datum; 28.11 the
   construction witness value; 28.12 the failing precondition + repaired value;
   28.13 the derived missing-lemma value; 28.14 the normalized proof-state atom;
   28.15 the normalized equality (`a=c`) + artifact citation.
2. **Difficulty separation from 19/30**: 28 assemblies must be ≥2 genuinely
   coupled leaves — leaf B consumes leaf A's output (e.g. 28.7: CRT residue
   feeds a coordinate bound; 28.4: two congruences merged THEN reduced mod a
   third). The current "sibling leaves under P0" shape (independent leaves
   glued at assemble:) is 19's job; 28's is chained dependency:
   `depends_on: L2 <- {L1}` where L2's payload uses L1's value.
3. **No fake case leaves** (family_19 §2 parity-liturgy ban applies).

### Exemplar — 28.7 two-domain, chained (values verified)

Q: *"Solve $x\equiv 2\pmod 3$, $x\equiv 3\pmod 5$; then place $P=(x \bmod 7,\ 4)$ and certify $OP^2$. Assemble both leaves."*

(Long-form proof_graph surface, 12 lines — excluded from the ≤10-line
mechanical gate pending the step-budget decision; NEW/long-form ops:
`lemma`, `depends_on`, `assemble`.)

```text
given: preconditions={P0}; x≡2 (mod 3), x≡3 (mod 5); P=(x mod 7, 4); O=(0,0)
goal: assemble CRT leaf into metric leaf; OP²
claim: P0 = \gcd(3,5)=1; O, P declared
lemma: L_crt x=8: 8=2·3+2, 8=5+3
depends_on: L_crt <- {P0}
verified_by: L_crt <- nt_crt_pair
lemma: L_dist P=(8 mod 7, 4)=(1,4); OP²=1+16=17
depends_on: L_dist <- {P0,L_crt}
verified_by: L_dist <- geometry_coordinate_distance
assemble: target <- {L_crt,L_dist}
check: deps={L_crt,L_dist}; 1²+4²=17 ✓
answer: 17
```

(Verified: x=8 satisfies both congruences; 8 mod 7=1; 1+16=17.) L_dist's
payload consumes L_crt's value — the dependency edge is load-bearing for the
first time in this stage. 12 lines: needs the raised budget (or the family_19
compressed form).

## 3. Lane redesign / coverage

- All 15 substages keep their skill identity; the affine/CRT/distance leaf
  *content* dedupes against 19/30 by the chaining requirement above (single-leaf
  assemblies live in 19; chained in 28; mixed-domain chained in 30.7/30.8).
- 28.15's Lean fixture is hash-pinned → structurally single-instance; adopt the
  family_29 fixture-pool remedy (small pool of pre-verified artifacts, answer =
  the normalized equality of the sampled fixture).
- Coverage gap: no assembly in the whole band has a *failing* leaf that must be
  replaced before assembly succeeds (28.13 "proof repair" declares the repair
  rather than deriving it — same fix as 19.17: the repair leaf's computed
  witness becomes the answer).

## 4. Cert-oracle notes

- `proof_graph` + `branch_exhaustive` + `theorem_preconditions`: the long form
  KEEPS parsing; chained `depends_on: L2 <- {L1}` is already legal in the DAG
  parser (verified in TRACES 25.8's L_qr <- {H,L_cases}).
- `_requires_proof_assembly_level` roots: TRACES A.10 item 4 — 28 must be in
  the C3-escalation root set after renumbering; verify `certifier.py` at
  implementation.
- `nt_crt_pair` / `geometry_coordinate_distance`: keep their parsed given/leaf
  surfaces inside lemma payloads — regex check at implementation (same caveat
  as family_19 §6).
