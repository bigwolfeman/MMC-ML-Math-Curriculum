# Family 24–27 — Proof Machinery (ATOMS / REFUTE / DESCENT / GEO)

## 0. ADOPTION STATEMENT

`Ai-notes/07-10-2026/Stage-25-28-Proof-Design/TRACES.md` is the approved design
for this band and its traces are already implemented nearly verbatim in the
working tree (checked: the 24.14 production sample is TRACES §5.2's trace
line-for-line; 24.15 matches its design including the computed answer).

**Adopted as-is from TRACES.md (do not re-litigate):**
- The renumbering 22→23→24 ATOMS→25 REFUTE→26 DESCENT→27 GEO→28 ASSEMBLY and
  the stage-57 fold map (§2.2/§2.3) — already realized in the tree.
- §2.5 curriculum-wide colon-DSL conventions (no new prefixes; new semantics as
  canonical payload grammars on `check:`/`prove_leaf:`).
- §3.1 well-foundedness surface (`descent_step: … measure_before/after` +
  `check: wf mu=…`) verbatim — REFUTE and DESCENT share it.
- §3.2 directed-angle surface (`geometry_directed_angle` three-line form)
  verbatim.
- §3.3 contradiction typing (`check: contradiction_type=…`) verbatim.
- §4 cert-path table, §4.1 executed results, and ALL Appendix A NEW-OP /
  GATE-EXT specs (descent_wf, concyclic_det, directed_angle_eq,
  formal_contradiction_type, formal_nd_schema, formal_refutation_witness,
  invariant_preserved, formal_induction_skeleton, nt_euclid_witness,
  least_element, A.10 gate edits).
- The example traces of §5–§8 as the base surfaces for every substage.

**Three deltas this rewrite applies ON TOP of TRACES.md** (the new-grammar
payload discipline the brief mandates):

## 1. Delta A — payload discipline on prose atoms

TRACES traces carry sentence payloads inherited from the production validator's
expectations. Migration (per trace-grammar-proposal.md):

| TRACES line | Disciplined form |
|---|---|
| `signals: exhaustive residue cases, one checked leaf per case` | `signals: residue_cases, checked_leaf_per_case` (≤3 snake_case cue atoms — passes the ≥4-word prose guard AND the validator's given<goal<signals ordering; full deletion needs a `verify_strategy_trace` change, defer) |
| `claim: P0 integer parameter is declared` | `claim: P0 = n∈ℤ` |
| `claim: H assumed hypothesis is declared` | `claim: H = x²≡3 (mod 4)  [assumed]` |
| `lemma: L_cases residue classes modulo 4 cover every integer` | `lemma: L_cases residues mod 4 cover ℤ` |
| `conclude: S is empty, every n>=2 has a prime factor` | `conclude: S=∅ → ∀n≥2 ∃p prime, p∣n` |

**CAUTION (oracle keyword matching):** `proof_graph`/NT oracles bind
certificates to lemmas by TEXT matching — e.g. `_matching_lemma_leaf(("square-
residue","refuted"))` for 25.8's `L_qr`. Disciplined lemma payloads MUST retain
the matched keyword tokens (`lemma: L_qr square-residue table refutes H` keeps
both keys, max 3-word run). Implementation must grep every `_matching_lemma_leaf`
pattern before shortening a lemma line — this is the one place payload
discipline can silently break a verified C3 path.

## 2. Delta B — answer de-collapse

Triage: 24.x = 13/15 substages one-answer; 25.x = 11/15; 26.x = 8/14 (sic);
27.x = 10/14. TRACES designed verdict answers for prove-shaped lanes; the brief
overrides: answers become the data-dependent certificate content. Per substage:

| Stage | Current answer | New answer (data-dependent) |
|---|---|---|
| 24.1 | `normalized` | the instantiated target atom, e.g. `n²≡0 (mod 49)` (samples d: 49=7²,144=12²,…) |
| 24.2 | `claims extracted` | the target claim body instantiated (statement family sampled) |
| 24.3 | (1) | valid topo order of the sampled DAG (cf. family_18 §18.2) |
| 24.4 | (9 — healthy) | keep |
| 24.5 | (1) | final closed-goal value (last `nd_close` target instantiated) |
| 24.6 | `proof leaf assembled` | partition + concluded fact: `{0,1} ⊢ 2∣n(n+1)` (modulus/poly sampled: n², n⁴ mod 5, …) |
| 24.7 | (1) | the open goal on the eigenvariable: `n0²≥0` (statement sampled) |
| 24.8 | (1) | the witness value (sampled) |
| 24.9 | (1) | `proof_of_negation, discharges=H` vs `classical_raa, …` + the clashing atoms (both sampled) |
| 24.10 | (1) | the unfolded form |
| 24.11 | (1) | the discharged instance: `13≥12` (a,b sampled — TRACES 24.11's own arithmetic) |
| 24.12 | (1) | repair witness value (cf. 19.17 exemplar) |
| 24.13 | (1) | the sufficient subgoal atom |
| 24.14 | `proof leaves assembled` | the glued divisor + moduli: `6=2·3 ∣ n(n+1)(n+2)` (k∈{2,3} consecutive-product family) |
| 24.15 | (20 — healthy) | keep (this is the pattern: 24.15 already answers the computed normal form) |
| 25.1/25.2 | `contradiction assembled` | the clashing residue datum: `−1∉QR(31)` — see Delta C for the trace |
| 25.3 | (5) | keep + typed tag in answer |
| 25.4 | (1) | the NNF form (quantifier statement sampled) |
| 25.5 | (18 — healthy) | keep (`refuted by n=40: 1681=41·41`) |
| 25.6 | (1) | the incompatibility datum: `⊥: 2≢8 (mod 3)` (congruence pairs sampled) |
| 25.7 | (1) | the odd=even clash instance |
| 25.8/25.9 | (1) | the recomputed residue table: `{0,1}` / `{0,1,4}` / `{0,1,4,7}` (modulus sampled — oracle recomputes any modulus) |
| 25.10 | (1) | ⌈n/k⌉ (n,k sampled) |
| 25.11 | (1) | the descent instance: `91→7` (composite sampled) |
| 25.12/25.14 | (14/19 — healthy) | keep |
| 25.13 | (1) | **oracle-pinned** (`nt_symbolic_descent` requires exactly `no positive integer solutions`) — accepted collapse, justified; in-stage mix with 25.5/25.12/25.14 carries the entropy |
| 25.15 | (1) | pair of certificate data (QR table + branch moduli) |
| 26.1 | (19 — healthy) | keep |
| 26.2/26.3/26.4 | (1) | the audited step instance: `S(4)+5=15=S(5)` (k sampled; TRACES 26.2's own numbers) |
| 26.5 | (6 — healthy) | keep (`terminates in k moves`) |
| 26.6 | (1) | the invariant clash datum: `Δ=0, 0≠−2` (board/counts sampled) |
| 26.7 | (16 — healthy) | keep |
| 26.8 | (1) | the smaller counterexample value |
| 26.9/26.10 | (1/2) | **oracle-pinned** (as 25.13) — accepted |
| 26.11–26.13 | (20/11/8 — healthy) | keep |
| 26.14 | (1) | final measure chain `10→2` + invariant value |
| 27.1 | (1) | nondegeneracy witness: `area2=24` (coords sampled) |
| 27.2/27.3 | (4/3) | the predicate value (midpoint coords / det / dot) |
| 27.4 | (18 — healthy) | keep |
| 27.5/27.6 | (1) | the concluded angle (sampled) |
| 27.7 | (varies) | the Ptolemy product value (TRACES 27.7: `=100`) |
| 27.8 | (1) | the power value / fourth length (invert as family_21 §21.2) |
| 27.9 | (2) | Stewart cevian value (TRACES instance: 13·2+13·2=4·(9+4)=52 → d²=9 given m=n=2,a=4,b=c=√13 — implementation recomputes per sample) |
| 27.10 | (2) | the third ratio forcing Π=1: `BD/DC=6/5` style (two ratios sampled, third computed) |
| 27.13 | (1) | the fourth parameter forcing (A,B;C,D)=−1 |
| 27.14 | (1) | tangency certificate values: `d²=r²=25` |
| 27.15 | (1) | the certified power value (TRACES: `25`) |

Rationale: none of the executed-verified oracle paths in TRACES §4.1 read the
`answer:` line (verified claim in the brief for FE; same for proof_graph/NT/geo
by construction) — redirecting answers to computed content costs zero
certification.

## 3. Delta C — step-token budget and the 25.1 blowup

- **25.1 today emits full residue enumeration for moduli up to 31** → 63.8 mean
  steps, wrapping `<|0|>` six times (production sample quoted in triage). Fix:
  the enumeration NEVER appears line-per-case; it becomes the recomputed-table
  form (25.8's oracle accepts any modulus):

Q: *"Show no integer $n$ satisfies $n^2+1\equiv 0 \pmod{31}$."* (p ≡ 3 mod 4 sampled)

```text
<|0|> given: n²+1≡0 (mod 31)
<|1|> goal: ⊥
<|2|> claim: H = n²+1≡0 (mod 31)  [assumed]
<|3|> rw: n²≡−1 → n² mod 31 = 30
<|4|> check: expected_refutation=quadratic_residue; mode=assumption_to_contradiction; modulus=31; target=30; residues={0,1,2,4,5,7,8,9,10,14,16,18,19,20,25,28}
<|5|> check: contradiction_type=proof_of_negation; discharges=H
<|6|> answer: 30∉QR(31)
```

(Residue table verified by squaring 0..15 mod 31: {0,1,4,9,16,25,5,18,2,19,7,
28,20,14,10,8}; 30 absent. The oracle recomputes it — self-reported tables
can't lie.) 7 lines instead of 68.

- **The genuinely multi-lemma assemblies (24.6, 24.14, 25.3, 25.8, 25.15,
  26.14, 27.15) cannot fit 10 lines in the TRACES long form** (12–24 lines),
  and that long form is exactly what proof_graph/branch_exhaustive verified in
  §4.1. Two options, decision needed from the maintainer/implementation wave:
  1. **Raise the step-token budget for proof-band stages** (formatter: more
     step tokens, e.g. `<|0|>..<|23|>`) — preserves every executed-verified
     surface unchanged. My recommendation.
  2. Compressed `fact Lk: … [oracle; ←refs]` one-liners (family_19 §6) —
     fits 10 lines but requires proof_graph parser extension and re-running
     the §4.1 verification battery.
  Shipping wrapped step tokens again is not an option — it is one of the five
  named defects this rewrite exists to fix.

## 4. Lane redesign

- Adopt TRACES substage tables (§5.1, §6.1, §7.1, §8.1) as the lane inventory —
  no lanes die, none merge (the band was designed post-audit).
- Add sampling where TRACES fixed the instance: 24.14 (coprime moduli pair),
  25.8/25.9 (modulus/target), 25.11 (composite), 26.2 (instance k), 26.12
  (a,b,k triples — TRACES notes the vieta given-regex surface-match risk),
  27.x (integer configs per A.2 ops).
- 25.13/26.9/26.10 keep their oracle-pinned verdict answers; 23.7 folds INTO
  them (family_23).

## 5. Coverage report

- TRACES already flags its own gaps (§ Honest Self-Assessment): no structural-
  induction example (26.4), no pigeonhole trace (25.10), Stewart instance
  without a full trace (27.9). Those three need exemplar-level design during
  implementation — they are the only substages in 24–27 with neither a TRACES
  trace nor a healthy production sample.
- 24.2/24.3 remain GATE-EXT-blocked (formal_state gates list "18.1"/"18.2" +
  "24.2"/"24.3" — the A.10 edits are in the tree per grep
  `{"18.1", "24.2"}` formal_state.py:39 — VERIFIED PRESENT, so this gate-ext
  has landed).
- The C3 path through `descent_wf` leaf binding (25.11/26.8/26.9/26.13/26.14)
  is still NEW-OP — until it lands those stages honestly top out at C2.

## 6. Cert-oracle notes

Fully inherited from TRACES §4/§4.1/Appendix A (executed-verified list:
24.1 C2, 24.6 C3, 24.11 C2, 24.14 C3, 25.3 C3, 25.8 C3, 25.11 C2, 25.13 C2,
26.5 C2, 26.9 C2, 27.4 C2, 27.8 C2). Deltas A/B/C keep every parsed surface:
`normalize:`/`claim:`/`branch_exhaustive:`/`descent_step:`/`check: expected_
refutation…`/`derive_property: equation=…` lines unchanged; only prose padding,
answers, and instance sampling move. The single risk is the lemma-keyword
matching (Delta A caution) — grep `_matching_lemma_leaf` call sites before
touching any `lemma:` line.
