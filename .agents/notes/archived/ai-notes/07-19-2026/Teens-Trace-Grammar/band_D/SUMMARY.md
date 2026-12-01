# Band D SUMMARY — Stages 50.x–62.x (137 substages)

Agent: BandD. Docs in this directory:

1. `00-family-map-and-shared-diagnosis.md` — family map, 7 shared defects,
   oracle architecture, redesign ground rules
2. `50-51-number-theory.md` — NT closure (orders, Fermat/Euler/Wilson,
   CRT, descent, Vieta, Pell)
3. `52-53-analysis-probability.md`
4. `54-55-56-linalg-algorithms-algebra.md`
5. `57-formal-atoms-fold-position.md` — position on the TRACES.md §2.3 fold
6. `58-62-verified-goal.md` — the verified-capstone band + the Option A/B call

## Family list (ground truth, verified from dumps)

Band D = exactly TWO generator files, not the six the briefing guessed:
- `rounded_closure.py` → 50.x–57.x (also owns 41–49 = Band C)
- `verified_goal.py` → 58.x–62.x

## Worst findings (implementation wave MUST NOT miss)

1. **b64 payloads confirmed in BOTH files, ALL 137 substages** (the
   flagged defect class): `check: rounded_closure data=b64:...` and
   `check: verified_goal data=b64:...` are TRAINING TARGETS — a
   base64-encoded JSON dict that contains the answer itself. Largest
   single SNR sink in the band. Every exemplar deletes it.
2. **Answer printed in the question** for most numeric lanes
   (`valuation=4`, `order=`, `solution=`, `ways=`, `distances=`,
   `posterior_odds=`, `residue=`, 52.4 even prints `class=`). The task as
   shipped is substring extraction.
3. **Dead case machinery** (D4; independently found by Band C at
   rounded_closure.py:2307 and by me at sampler.py:347): edge/reject
   lanes unreachable; 50–57 standard pools are 4–5 fixed tuples (41–49
   partially zero-rng). Root cause of the constant-answer triage flags.
   Redesign moves case selection inside default `generate()` with
   rng-weighted lanes.
4. **58–61 are 11/11 answer-constant BY CONSTRUCTION** (collinear points
   constructed collinear, equality witnesses constructed equal, tables
   constructed legal). 61.2.3 answers the literal string
   `tree_edge_count`. 60.4's reject branch doesn't reject.
5. **Step-token overflow**: every 62.x trace (and rounded assembly lanes)
   is 14 lines → wraps to `<|3|> answer:`. Fixed structurally: assembly =
   `fact Fk:` + citation chains, ≤10 lines, liturgy deleted.
6. **Self-certification oracle theater**: both oracles genuinely recompute
   the payload, but payload checks AND answer are authored by the same
   generator dict — wrong generators certify themselves at C2 (the 12.9
   pattern). New contract: oracle derives the expected answer from the
   QUESTION (now stating all data), then optionally C2-checks trace lines.
7. **Title/content fraud**: 58.3 "Similarity and Power" is ratio
   cross-multiplication; 58.4 "Auxiliary Construction Discovery" is a
   midpoint identity; 58.2.2–.4 are one code path; 50.1 has no LTE; 50.3
   Fermat/Euler answers are constant 1 *by the theorem being tested*.

## Positions taken

- **Stage 57: FOLD AND RETIRE** — concur with TRACES.md §2.3, evidence in
  doc 5. Salvage: 57.5's missing-precondition SET as the fold target's
  answer shape; `formal_rewrite_chain_polynomial` promoted to a band-wide
  `rw:`-chain auditor; partition checker exists in 3 copies (consolidate).
- **58–62: Option A recommended** — rebuild as the assembly tier (2–3-leaf
  cited chains, per-domain 58–61, cross-domain 62) rather than folding
  into 4x–5x; it is the only content the 4x–5x band lacks and matches C3
  assembly certification. Option B (fold 58–61, keep 62) documented as the
  cheaper alternative. **the maintainer's call, surfaced per brief §5.**

## Substage arithmetic after proposed folds

- 50.x: 14 → 6 (50.2.x, 50.3.x absorbed as lanes)
- 51.x: 16 → 6
- 52.x: 10 → 9 (52.6.1 folds)
- 53.x: 6 → 6; 54.x: 11 → 7 (54.2 family 6→2); 55.x: 10 → 9 (55.5≡55.5.1
  duplicate); 56.x: 6 → 6 (56.3/56.4 merge candidate flagged)
- 57.x: 7 → 0 (fold to proof band)
- 58–61: ~44 → ~16 under Option A; 62.x: 11 → 5
- Net: 137 → ~70 substages, zero topic loss, all answers computed.

## Coverage gaps worth new lanes (not new stages)

LTE (50.1 title promises it); Euler criterion / Legendre lane (50.5);
limit algebra + squeeze (52); conditional probability & expectation
linearity (53); linear-system solve & eigenvectors (54); binary-search
invariant (55); homomorphism/kernel (56); power-of-a-point done properly
(58.3 exemplar provided); AM-GM/Cauchy n≥3 gap lanes (59).

## Cross-band / cross-file coupling for the implementation wave

- `oracles/verified_goal.py` also serves stage 27 GEO and breadth 71–84 on
  the same b64 surface: removing 58–62 from `_CHECK_IDS` is isolated;
  deleting the b64 decode path is a cross-band decision.
- Substage merges require `curriculum/stages.py` (`SUBSTAGE_CONFIGS`)
  co-changes — both generator files build their spec tables from it.
- 55.3's canonical-order answer needs the tie-break convention stated in
  the question (else non-determinism — the 6.3.x factoring-order class).
- C3 assembly detection (`certifier._requires_proof_assembly_level`) must
  learn the new `fact`/citation assembly signature before the
  `lemma/depends_on/assemble` liturgy is deleted (NEW-OP
  `assembly_citation_graph` proposed in doc 6).

## Verification statement

All exemplar arithmetic machine-checked: 98/98 assertions pass
(`scratchpad/bandD_verify.py`, `bandD_verify2.py`). All exemplar blocks
mechanically validated through `trace_dsl.Trace.build()` via
`scratchpad/validate_exemplars.py band_D`: 53 passed, 0 failed
(2 quoted bad-style samples correctly skipped). Design only: no src/,
tests/, or generator code touched.
