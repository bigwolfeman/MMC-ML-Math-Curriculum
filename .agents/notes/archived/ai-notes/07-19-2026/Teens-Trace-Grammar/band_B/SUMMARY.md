# Band B Summary — Stages 17.x–30.x (Proof-Machinery Arc)

Author: BandB exemplar agent, 2026-07-19. Design only; no code touched.
Grammar authority: `../trace-grammar-proposal.md` + `trace_dsl.py` validators.
Proof-band authority: `Ai-notes/07-10-2026/Stage-25-28-Proof-Design/TRACES.md`
(ADOPTED for 24–27/28 — see family_24_27 §0 for the exact adopted/modified split).

## Family docs in this directory

| File | Stages | Builder(s) |
|---|---|---|
| family_17_strategy_selection.md | 17.1–17.15 | strategy_recognition.py + olympiad_capstone.py |
| family_18_formalization_bridge.md | 18.1–18.16 | formalization_bridge.py + olympiad_capstone.py |
| family_19_mixed_assembly.md | 19.1–19.18 | mixed_assembly.py + olympiad_capstone.py |
| family_20_combinatorics_deep.md | 20.1–20.15 | combinatorics/deep_strategy.py (shared w/ 15.x!) |
| family_21_geometry_synthesis.md | 21.1–21.15 | geometry/synthesis_deep.py |
| family_22_algebra_proof_leaves.md | 22.1–22.12 | algebra/olympiad_expansion.py `_stage22_builder` |
| family_23_nt_theorem_families.md | 23.1–23.12 | number_theory/theorem_families.py |
| family_24_27_proof_machinery.md | 24–27 | proof_machinery{,_atoms_refute,_b3a,_b3b,_descent_geo}.py — TRACES.md ADOPTION + 3 deltas |
| family_28_proof_assembly.md | 28.1–28.15 | olympiad_capstone.py |
| family_29_formal_bridge.md | 29.1–29.10 | formal_bridge.py |
| family_30_imo_lite.md | 30.1–30.12 | imo_lite_stage30.py |

## Worst findings (ranked)

1. **Phantom certificates (stage 22).** Four `verified_by:` targets grep to
   ZERO hits in `certification/`: `algebra_homogenized_gap`,
   `fe_domain_substitution`, `fe_existence_uniqueness`, `branch_repair_mod3`.
   Traces assert external verification that no code performs.
2. **Questions with no math problem (17.8–17.15, 18.9–18.16 lanes, 22.x).**
   `"Select the legal opening leaf for lane=edge at n=99."` — generator-internal
   lane vocabulary surfaced to the user, decorative n, constant prose answer.
   Unsalvageable as-is; replacements designed (family_17 §3.8-table).
3. **Computed-then-discarded answers (18, 19, 22, 28, 30.1–3/9/11).** The
   generator computes the value, prints it mid-trace, answers a constant status
   string. The 10×-weighted answer channel carries zero data bits in ~50
   substages. Fix is mechanical: promote the computed value.
4. **Oracle-gaming taught as curriculum (19, 28).** A fake parity lemma
   (`branch_exhaustive: modulus=2` glued onto affine/CRT/distance assemblies)
   and a singleton `branch_exhaustive: modulus=1` (19.9) teach that
   certificates are incantations. Ban: case leaves only where a real split
   partitions something the proof uses.
5. **Fake mathematics (stage 20: five lanes).** 20.5 Hall = `int(left<=right)`;
   20.11 "expectation" = `colors−1`; 20.12 extremal = `vertices−1`; 20.14
   bijection with no map; 20.15 assembly counting `|{1..n}|`. Real replacements
   designed (bipartite Hall with planted deficiency, E[mono triangles],
   Mantel + K_{3,3} witness, executed cut-set bijection, IE assembly).
6. **Answer-forcing data leaked into the question (21.2/21.3; 17.1 given-line).**
   The generator derives PD (etc.) and prints it in the question; trace
   re-states givens. Fix = inversion: the trace derives the datum.
7. **Hardcoded "sampled" data**: 19.5 CRT (m1,m2=6,9 frozen), 19.12 FE
   candidate, 19.14 congruences, 21.8 Simson coordinate flashcards, 30.3
   FE table, all 29.x fixtures (structural — see pools remedy, family_29).
8. **Step-token overflow is endemic**: 25.1 hits 63.8 mean steps (full mod-31
   case enumeration); 24.14/25.15/28.x/30.12 wrap `<|0|>` mid-proof.

## Decisions the implementation wave MUST take to the maintainer

1. **Step-token budget for proof-band stages (24–30).** TRACES long-form
   assembly surfaces (executed-verified C2/C3) need 12–24 lines; `trace_dsl`
   caps at 10. Options: raise the budget for these stages (my recommendation —
   preserves every verified surface) or the compressed
   `fact Lk: … [oracle; ←refs]` form (needs proof_graph parser extension +
   re-running TRACES §4.1 verification). Do NOT ship wrapped tokens.
2. **Oracle-pinned constant answers**: `nt_symbolic_descent` requires answer
   exactly `no positive integer solutions` (25.13/26.9/26.10). Accepted
   collapse (fold 23.7 into these); alternative is an oracle change.
3. **19.7 → 25.8 fold**, **23.7 → 26.9/26.10 fold**, affine-leaf dedupe across
   18.3/19.1/19.10/28.1/30.1 (chaining requirement differentiates 28; see
   family_28 §2.2).

## Must-not-miss implementation notes

- `combinatorics/deep_strategy.py` also emits 15.10–15.18 (band A) from the
  same builders — coordinate before editing.
- `olympiad_capstone.py` serves FOUR stages (17.8–15, 18.9–16, 19.10–18,
  28.1–15) from one spec table — one edit touches four bands' surfaces.
- Lemma-text keyword matching: `proof_graph`/NT oracles bind certificates via
  `_matching_lemma_leaf(("square-residue","refuted"))`-style text match.
  Payload-disciplining `lemma:` lines can silently break verified C3 paths —
  grep every `_matching_lemma_leaf` call site first (family_24_27 Delta A).
- `formal_state` gates now include 24.2/24.3 (verified present at
  formal_state.py:39/:41) — the TRACES A.10 items 1–2 already landed.
- The FE-oracle trap generalizes: NO oracle in this band reads the `answer:`
  line; answer honesty is entirely the generator's job. Every family doc's
  computed-answer redesign relies on the generator recomputing at build time.
- Every exemplar's arithmetic in these docs was hand-verified this session
  (notably: rational Miquel instance 21.7 — M=(8/5,4/5) on circle(CDE) r²=5;
  QR(31) table; Burnside 4-cycle=6; Catalan reflection 70−56=14; 22.9 both
  f(f(x)) branches; 30.12 chain 7→25→629).

## Coverage gaps worth new substages (the maintainer asked for these)

- **Multi-step angle chasing** — absent from 21 AND 27 (both do single theorem
  applications). Biggest single hole in the geometry arc.
- **Double counting** — named twice in stage-20 specs, never present.
- **Consequential routing** — nowhere does choosing the wrong strategy produce
  a wrong answer until the family_17 redesign; a 30.13 "unlabeled mixed"
  capstone (route + chain, no leaf named in the question) would measure the
  17→30 arc end-to-end.
- **Reject/repair with derived defects** — current "repair" stages declare the
  repair; the redesigns make the failing gate computed (19.17/22.11/24.12),
  and 29 needs a sha-mismatch rejection lane.
- Order-of-element computation (ord_m(a)) between Euler (23.1) and LTE (23.6).

## Mechanical validation (scratchpad/validate_exemplars.py)

Run 2026-07-19: `trace blocks found: 62 / quoted bad samples (skip): 3 /
exemplars PASSED build(): 59 / FAILED: 0`.

Every numbered (`<|k|>`) exemplar block in this band builds clean under
`trace_dsl.Trace.build()` (closed vocab, prose guard, groundedness, citations,
≤10 lines, given/goal/check-or-qed/answer structure).

**Blocks deliberately excluded from the numbered gate** (un-numbered, each
carries an inline caption): 18.7, 22.12, 28.7, 30.12 — long-form oracle
surfaces (`branch_exhaustive:` / `lemma:` / `depends_on:` / `assemble:`) that
exceed the 10-line budget and/or use ops the harness has not registered. They
are design sketches pending the step-budget decision (this file, Decisions §1).

**NEW ops the implementation wave must register** (with real payload
validators; the harness currently registers only its EXTRA_OPS list):

- `branch_exhaustive` — payload `modulus=<m>; residues={…}` (oracle-recomputed
  coverage; used in 18.7/18.10/22.12/24-28 assemblies).
- `lemma` — leaf id + keyword payload (CAUTION: `_matching_lemma_leaf` text
  matching, see family_24_27 Delta A).
- `depends_on` — `<id> <- {<ids>}` DAG edge (proof_graph surface).
- `assemble` — `target <- {<ids>}`.
- `formal_artifact` — `path=…; sha256=…; backend=…; status=…`
  (formal_artifacts.py surface, 28.15/29.x).
- Already permissively registered but needing REAL validators per their oracle
  grammar: `descent_step` (measure_before/after ints), `normalize`
  (vars/hypotheses/target schema), `prove_leaf` (id + typed payload),
  `verified_by` (`<id> <- <oracle>`), `claim` (id + `=` body).
