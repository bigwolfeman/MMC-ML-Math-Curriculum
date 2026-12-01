# Post-IMO Fighter Build — Trace/Spec Audit Report

Date: 2026-07-07
Auditor: Claude (orchestrator) + 8 subagents (3 structural, 3 math-correctness, 2 coverage/curriculum)
Scope: `TRACE-EXAMPLES.md` (6278 lines, 344 traces, stages 63–84) vs `IMMENSE-BREADTH-STAGE-SPEC.md`.

Verification legend: **[MECH]** mechanically checked (grep/count/recompute in python/sympy/numpy) ·
**[REV]** manually reviewed · **[INF]** mathematically inferred. No claim here is "formally verified"
(no Lean/Z3 was run — nor should it be at training time).

---

## 1. Executive Summary — **READY AFTER FIXES**

The mathematics is a green light. Across ~260 worked traces recompiled by three independent domain
agents (≈144 machine-recomputed via python/sympy/numpy), **zero correctness errors and zero poison
rules were found.** Every dangerous "lite" trap was actively avoided (correlation≠independence,
Bessel n−1, KL support gates, Jensen direction, non-PSD covariance rejected, defective-matrix
non-diagonalizability, CRT coprimality gating, sup-not-attained, EVT/IVT preconditions, ODE
solutions differentiate back). Structural integrity is also clean: **[MECH]** 0 step-token overflows,
all 344 traces have per-trace-balanced `<|S|>/<|/S|>/<|A|>/<|/A|>`, every trace has a question, and
substage presence is 198/198.

Critically, the **84.8 offline-solver contract is honored in substance, not just claimed** **[REV]**:
traces consume only precomputed `manifest/digest/sha256/status` records and carry an explicit
`runtime_solver_invocation: false` gate; no trace anywhere implies Lean/Z3/SAT runs during training.

What holds it back from "ready" is **not correctness — it is training-SNR hygiene, coverage
overpromises, and curriculum sequencing.** None are blockers; all are fixable in a doc-patch pass
plus a small set of spec (curriculum) revisions. Build should NOT start on the whole arc; it should
start on a verified safe subset while the fixes land.

**Scores (synthesized):** correctness **9.4/10**, symbolic-trace style **7/10**, coverage **8/10**,
curriculum design **7/10**.

---

## 2. Top 20 Issues (ordered by poison-risk then SNR-risk)

Poison risk is **near-zero doc-wide** (no wrong answers found), so this list is dominated by SNR and
coverage-latent-bug risk. Rank = "how much wrong training signal or silent generator gap this
creates."

| # | Sev | Type | Issue | Fix |
|---|-----|------|-------|-----|
| 1 | important | SNR (systemic) | **Fixed-slot label doctrine not implemented.** [MECH] 117 distinct gate/flag tokens, **82 singletons** (`convex_gate`, `KKT_valid`, `Markov_valid`, `well_defined_gate`, `EVT_precondition`…); form is `equals` not doctrine's `colon`. Open-ended per-concept vocabulary = high target entropy, the exact opposite of "trace diversity should be low." | Collapse to one `gate:` slot with the concept as payload: `gate: convex = true`. Pick colon xor equals globally. See §8. |
| 2 | important | SNR | **Verbose English answer blocks in stages 78/79/80/83** ("There is no unique minimizer. All pairs with a+b=3…"). 63–66 use compact symbolic answers ("2/13", "undefined"). Prose in `<|A|>` adds target entropy, violates the project's own canonical-DSL rule. | Define symbolic verdict atoms (`no_unique_minimizer{a+b=3}`, `reject{mass=11/10}`) and normalize 78/79/80/83. |
| 3 | important | coverage / latent generator bug | **74.7 overpromise** [MECH]: title "Coin Change, Grid Paths, Knapsack, LCS" — both examples are coin-change only. A generator coded to this will silently emit one family. | Add grid-path, 0/1-knapsack, LCS table traces. |
| 4 | important | coverage | **64.11 overpromise**: "confusion metrics, calibration bins, ROC threshold tables" — only confusion shown; calibration + ROC absent. | Add calibration-bin and ROC-threshold-table traces. |
| 5 | important | coverage | **64.1 overpromise**: "sample/weighted/trimmed/pooled" — only mean+trimmed shown. | Add weighted-mean + pooled-variance traces. |
| 6 | important | coverage | **Stage 78 title "Statistical Learning Theory Lite"** [MECH]: 0 hits for VC/PAC/generalization — no learning-theory content at all. | Add a VC/PAC generalization-bound atom, or drop the phrase from the title. |
| 7 | important | design-rule gap | **Magnitude borders absent doc-wide** [MECH]: `99/100`=0, `999/1000`=0, `0.999`=0, `10^k`=0 despite the SPEC rule demanding them "where arithmetic appears." | Add a border lane (9/10, 99/100, 999/1000, 10^k, ~0.001, large exact ints) to existing numeric substages (64/66/77/79). |
| 8 | important | curriculum | **All proof grammar deferred to stage 84.** 84's DSL (`bind:`, `induction_certificate`, `consume_proof_leaf`) is used cold on Rolle/orbit-stabilizer/√2 at first exposure = magic jump. Also matches project blind-spot #8 (theorem/tactic bank as first-class). | Weave proof atoms through 67–74; 84 becomes assembly, not first exposure. |
| 9 | important | curriculum | **Measure-bridge 80 orphaned** 17 stages from probability 63; **80.3 literally duplicates 63.6** (expectation). | Move measure-bridge adjacent to 63–64; drop/redirect the 80.3 duplicate. |
| 10 | important | curriculum | **Opt 65–66 forward-reference LA** definiteness/Hessian that only arrives at 68.7 (65.7 Lagrange, 66.3 Newton, 66.8 saddle classification). | Front-load a quadratic-form/definiteness primitive before 65 (do NOT reorder — opt is the maintainer's priority). |
| 11 | important | banned token | **`selected=`** at L4847, L4906 — literal collision with doctrine's banned control-metadata list (intent benign: argmax answer). Siblings use `argmax=`/`argmin=`. | Rename to `argmin=`/`argmax=`. |
| 12 | important | structure | **Duplicate substage NUMBERS** across main+edge headers: ~40+ collisions across 63/67/68/70/75/76/78/80/81/82/83; **3 inconsistent grouping conventions** coexist. Parser keying on `### N.M` risks silent example drop. | Standardize: one `### N.M` header per substage, edges as extra Question/Trace blocks (or `N.M.k`). |
| 13 | taste→important | curriculum | **66 ↔ 77 duplicate** Newton/conditioning atoms. | Merge; slim 77 to genuinely-numerical atoms (rounding, error propagation, bisection, quadrature). |
| 14 | important | coverage/breadth | **Stage 69 groups** use only cyclic + symmetric — no dihedral/direct-product. This narrow template feeds 69.7–8 actions and 83.5 synthesis. | Add dihedral + direct-product families. |
| 15 | taste | SNR | **RREF / char-poly one-line atoms** in 67–68 (`rref(M)=…`, `chi_A(t)=(t-2)^2`) hide the elimination path. Mitigated by explicit `det(minor)!=0` rank witnesses. | Expand ≥1 elimination/char-poly per stage into intermediate steps. |
| 16 | taste | curriculum | **Bundle 76_80 incoherent** (ODE + numerical + info + modeling + measure grab-bag). | Re-bundle: measure→with 63/64; ODE+numerical together; info theory with stats. |
| 17 | taste | coverage | **Stage 73 complex thin** (~1 example/substage). | Add a 2nd example (esp. edge: arg(0) undefined, non-real-coeff conjugate NOT forced). |
| 18 | taste | SNR | Minor magic-jumps: 76.2 IBP collapsed to one line (verify: mitigates), 78.1 `log2(dyadic)` terms implicit, 66.1 common-denominator combine implicit. | One intermediate line each. |
| 19 | taste | curriculum | Missing bridge substages: 63.2→63.3 (odds/LR appears cold), 81.0 (intervals→balls), 82.0 (maps→morphisms), 71.1→71.2 (limit-def unpack). | Add 1-substage framing on-ramps. |
| 20 | taste | coverage | Missing high-value topics across pillars: Taylor-with-remainder, FTC, MVT/Rolle, LU/QR/Cholesky, matrix exponential, CLT, chi-square GOF, Cauchy–Riemann, DFT-lite, subgradient, interpolation, Euler/RK step. | Add as new substages in a later lane. |

Sub-taste (not ranked): L1871 `Av=3v; valid=false` self-contradiction (state condition, then negate);
assembly-trace step counter wraps `<|9|>→<|0|>` in 65.12/66.10 (cosmetic, and actually doctrine-
compliant wrap); missing blank line before `## Stage 71`/`## Stage 75`; L544 snake-cased proposition
token; L998 reversed-order empty-interval literal.

---

## 3. Per-Stage Score Table

Correctness = mechanically dominant (agents recomputed). Style/Coverage/Gen-readiness = manually
reviewed synthesis. Scale 1–10.

| Stage | Topic | Correct | Sym-style | Coverage | Gen-ready | Notes |
|-------|-------|:---:|:---:|:---:|:---:|-------|
| 63 | Probability models | 10 | 8 | 9 | 9 | Exemplary edges (zero-denom, empty event). **Safe first.** |
| 64 | Statistics | 10 | 8 | 6 | 7 | Overpromise 64.1 + 64.11. Fix before build. |
| 65 | Convexity/Opt I | 10 | 9 | 8 | 9 | Non-attainment handled. Add equality-attained Jensen. **Safe first.** |
| 66 | Opt II/Numerical | 10 | 8 | 7 | 8 | 66↔77 overlap; 66.1 compressed. |
| 67 | LinAlg III | 9 | 7 | 8 | 8 | RREF one-liners; dup 67.4/67.5 numbers. |
| 68 | LinAlg IV spectral | 10 | 7 | 8 | 8 | Defective case correct; char-poly one-line; dup numbers. |
| 69 | Groups/actions | 10 | 8 | 7 | 8 | Only cyclic+symmetric — widen families. |
| 70 | Rings/fields | 10 | 7 | 8 | 8 | `field_gate=` labels; dup Edge numbers. |
| 71 | Analysis I | 10 | 8 | 8 | 8 | 71.1 loose bound (correct); 71.9 terse. |
| 72 | Analysis II | 10 | 9 | 8 | 9 | Strong sup/inf attainment ledger. **Safe first.** |
| 73 | Complex I | 10 | 9 | 7 | 8 | Thin breadth (~1 ex/substage). |
| 74 | Discrete/Algo | 10 | 8 | 6 | 6 | 74.7 overpromise. Fix before build. |
| 75 | Automata/logic | 10 | 7 | 8 | 8 | `answer=invalid_input` ad-hoc; SAT done inline (OK). |
| 76 | ODE/Dynamical | 10 | 8 | 8 | 8 | IBP one-line (verify mitigates). |
| 77 | Numerical | 10 | 8 | 7 | 7 | Dup w/66; 77.8 compares to rounded value. |
| 78 | Info/Learning | 10 | 6 | 5 | 5 | Verbose answers + title has zero learning-theory. **Redesign.** |
| 79 | Modeling | 10 | 6 | 7 | 6 | Prose scratchpad + verbose answers. |
| 80 | Measure bridge | 10 | 6 | 7 | 6 | Verbose answers; 80.3 dup of 63.6; orphaned. **Relocate.** |
| 81 | Topology-lite | 10 | 8 | 8 | 8 | Abrupt vocabulary; add on-ramp. |
| 82 | Category-lite | 10 | 8 | 7 | 7 | Under-loaded (near-trivial lookups); abrupt vocab. |
| 83 | Synthesis II | 10 | 6 | 8 | 7 | Non-PSD rejected correctly; verbose answers. |
| 84 | Proof capstone | 10 | 8 | 8 | 7 | Solver contract clean; proof-atoms concentrated here (see #8). |

---

## 4. Specific Edits Recommended Before Implementation

**Doc-patch (mechanical, low-risk — TRACE-EXAMPLES.md):**
1. Label normalization: `X_gate=bool` → `gate: X = bool`; one form (colon) globally. (§8)
2. Compact `<|A|>` answers in 78/79/80/83 to symbolic verdict atoms.
3. `selected=` → `argmin=`/`argmax=` (L4847, L4906).
4. One `### N.M` header per substage; edges as additional Question/Trace blocks.
5. Fill overpromises: 74.7 (grid/knapsack/LCS), 64.11 (calibration/ROC), 64.1 (weighted/pooled).
6. Add magnitude-border examples to 64/66/77/79.
7. Fix L1871 self-contradiction; add blank lines before Stage 71/75 headers.
8. Resolve Stage 78 title (add VC/PAC atom or rename).

**Spec/curriculum revisions (IMMENSE-BREADTH-STAGE-SPEC.md):**
9. Distribute proof atoms into 67–74; keep 84 for assembly (§2 #8).
10. Relocate measure-bridge 80 adjacent to 63–64; delete 80.3 duplicate of 63.6.
11. Front-load a quadratic-form/definiteness primitive before Stage 65.
12. Merge Newton/conditioning across 66/77.
13. Widen Stage 69 group families.
14. Re-bundle 76_80.
15. Reconcile 84's proof-DSL with the existing baseline 41–57 proof-atom grammar **before** coding
    generators (curriculum agent could not verify these agree — load-bearing).

---

## 5. Stages Safe to Build First

**Lane 1 (the maintainer's priority — optimization + stats):** `63`, `65` are clean now; `66` after the
66↔77 merge decision; `64` after the two overpromise fills. Math is green across all four. Add the
quadratic-form primitive so 65.7/66.3/66.8 have their prerequisite.

**Also safe (independent of curriculum debates):** `72` (analysis II — exemplary attainment
ledgers), `71`, `73` (after adding breadth), `67`/`68`/`69`/`70` after the mechanical
label+numbering pass (their math is machine-verified correct).

`84` is safe *technically* (solver contract is the strongest part of the doc) but should wait on the
proof-atom-distribution decision so it isn't first exposure.

---

## 6. Stages Needing Redesign Before Build

- **78** — title↔content mismatch + verbose answers + weakest coverage. Decide learning-theory
  scope first.
- **80** — relocate + de-duplicate against 63.6; it is currently orphaned and partly redundant.
- **74** — 74.7 must gain grid/knapsack/LCS or the generator bakes in a narrow family.
- **79 / 83** — de-prose the answers before they become the template for downstream synthesis.
- **Proof-atom distribution** (structural, not a single stage): the "defer everything to 84"
  decision should be reversed before 67–74 generators are frozen.

---

## 7. Best and Worst Traces

**Strongest (build these as templates):**
- **63.2** conditional probability with zero-denominator rejection — clean precondition gate → `undefined`.
- **65.2 edge** `f(x)=x` on `[0,1)` — min attained, sup=1 not attained, no max. Textbook non-attainment ledger.
- **68.2** defective-matrix rejection — correctly refuses to diagonalize (avoids the classic false rule).
- **84.8** solver-provenance — consumes precomputed manifest, `runtime_solver_invocation: false`, hash-mismatch reject with no fallback. The doctrine done right.
- **72.3 / 83.8-edge** — sup/inf attainment; non-PSD "covariance" falsified before optimizing.

**Weakest (fix or replace):**
- **78 answer blocks** — full English sentences in `<|A|>` (worst SNR offenders).
- **74.7** — overpromised title, single family shown.
- **79 scratchpad prose** — `unit:`/`valid:` English tags leaning past symbolic.
- **L1871** — `Av=3v; valid=false` self-contradictory ledger line.
- **67.1/68 one-line RREF/char-poly** — softest magic-jumps (mitigated but present).

---

## 8. Trace-Doctrine Update (proposed)

The current doc predates a strict reading of its own label rule; tighten the doctrine so generators
inherit low target entropy:

1. **Fixed-slot labels are closed and colon-form.** Allowed leading labels: `case: gate:
   precondition: witness: certificate: valid: invalid: verify: status: bind:` and pure object defs
   (`A=`, `P=`, set/vector literals). **Ban compound `<concept>_gate`/`<concept>_valid` leading
   tokens** — the concept moves to the payload: `gate: convex = true`, not `convex_gate=true`. This
   converts 82 singleton labels into 1 reused slot. Choose **colon** as the single separator for
   labels; reserve `=` for genuine value assignment (`x=5/2`).
2. **`<|A|>` is symbolic only.** No English sentences. Define a small verdict-atom vocabulary:
   `undefined`, `does_not_exist`, `no_unique_minimizer{constraint}`, `reject{reason=…}`,
   `argmin=…`. Prose belongs in `Notes:`, never in the answer block.
3. **`selected`, `lane`, `route`, `strategy`, `cue`, `recognition_signal` stay banned** even when the
   intended meaning is an answer — use `argmin=/argmax=/winner=`.
4. **Magnitude-border obligation:** every arithmetic substage must include ≥1 border example
   (`9/10, 99/100, 999/1000, 10^k, ~0.001, large exact int`).
5. **One `### N.M` header per substage.** Edge/reject examples are additional `Question:/Trace:`
   blocks under it (or `N.M.k`), never a second `### N.M`.
6. **Proof atoms are first-class from Stage 67 onward**, not deferred to the capstone.
7. Keep the artifact-consumption contract exactly as 84.8 models it (this is the reference).

---

## 9. Recommended Next Action

**PATCH DOC (mechanical items 1–8 of §4) → REVISE SPEC (curriculum items 9–15) → BUILD the safe
subset (lane 1: 63, 65, then 64/66) → re-audit only the patched sections + a diversity run.**

Rationale: correctness is verified clean, so a full re-audit is not warranted. The right sequence is
(a) a low-risk doc-patch pass to fix labels/answers/overpromises/numbering, (b) the handful of
curriculum decisions (proof distribution, measure relocation, quadratic-form front-loading,
41–57 grammar reconciliation) that must be settled *before* generators freeze the object families,
then (c) begin generators for the safe subset while (d) running
`scripts/audit_trace_diversity.py --stages 63-66` on the first outputs. Do **not** build 74/78/80 or
the proof capstone until their redesign items land.

**Bottom line:** the math earns a green light; ship the fixes, not another audit.

---

## 9b. Changes Applied (2026-07-07, per the maintainer's go-ahead)

The maintainer decided: (1) **keep the design-doc symbolic-ledger style as the new standard** (Issue #1
normalization withdrawn — see §10; the `X_gate=` style is now blessed, and the `check: oracle=…b64`
certificate must be re-added at generator-build); (2) **apply content/coverage fixes now.** All new
trace math below was **[MECH]** recomputed in python (fractions/comb) — all pass. Post-edit file
integrity re-verified **[MECH]**: 0 step-token overflows, 0 per-trace delimiter anomalies across 355
blocks, 0 banned control-metadata tokens, self-contradiction gone.

Applied to `TRACE-EXAMPLES.md` (and `IMMENSE-BREADTH-STAGE-SPEC.md` for the 78 substage list):
- **74.7** — added grid-path DP (=6=C(4,2)), 0/1-knapsack 1-D table (opt=7), LCS "AGC"/"AC" (=2). Overpromise closed.
- **64.11** — added calibration-bin table (gaps 1/15, 3/20) and ROC threshold table (6 monotone points). Overpromise closed.
- **64.1** — added weighted-mean (=5) and pooled-variance (=16/3) examples. Overpromise closed.
- **Stage 78 title** — added substage **78.8 VC dimension (intervals on ℝ → VC=2)**, renumbered assembly to **78.9**; SPEC 78 list updated to match. Title now truthful.
- **Magnitude borders** — added border examples to **64.2** (large ints 999999–1000001 → var 2/3, 1), **66.1** (GD step 10³/10⁻³ → 999, decrease 1999/2), **79.2** (cube scale ×10 → ×1000, 999→999000). **77.1** already covered borders (0.009996, 9.995→10.0) so left as-is (its stray prose answer compacted).
- **`selected=`** at the two sites → **`argmin=`** (banned-token collision cleared).
- **Answer compaction** — Stage 78 (5 blocks) done directly; Stages 79/80/83 (36 blocks) via a
  delegated pass with numeric-preservation verification (0 numbers lost); 77.1's one prose answer
  compacted. All prose answers in 78/79/80/83 are now symbolic.
- **68.1 self-contradiction** — `Av=3v; valid=false` → `eigen_gate: Av != 3v; valid=false`.

**Not done (deliberately out of the approved scope):** §2 items #8–#20 (curriculum: proof-atom
distribution, measure-80 relocation, 66↔77 merge, stage-69 breadth, etc.) — these are SPEC/curriculum
decisions, not doc-patch mechanics. Also ~107 sentence-style answers remain in stages OTHER than
78/79/80/83 (pre-existing); compacting those doc-wide is a follow-up if the maintainer wants full consistency.
The `check: oracle=…b64` certificate re-introduction (§10) is a generator-build task, not a doc edit.

---

## 9c. SNR Decomposition Pass (2026-07-07 — magic-jumps on newly-introduced operations)

Goal: raise trace SNR toward the Stage 4 gold bar by decomposing magic-jumps on the operation each
substage *newly introduces*, while preserving mastered-op abbreviations (over-decomposing mastered
ops is itself a defect). Run by 5 sequential domain agents (sequential to avoid concurrent-file-write
races), each recomputing its own math; **all decompositions independently re-verified by the
orchestrator in sympy/fractions — all pass.**

**23 traces decomposed** (out of 355; the rest were already at or near the bar):
- **LA (67-68):** 67.1/67.3 RREF → explicit row operations (`R2<-R2-2R1`, …); 68.2 accepted+defective
  char-poly → `det(A-tI)` expansion. [sympy: rref/charpoly match]
- **Stats/prob/opt (63,66,78):** 63.3 Bayes LR → reciprocal-multiply `(9/10)*(20/1)=180/10=18`;
  66.5 normal-equation solve shown; 78.1/78.2/78.9 `log2(dyadic)` terms evaluated; 78.4 bias-variance
  `(7/2)^2=49/4`, `13-49/4=52/4-49/4=3/4`. [fractions/log2 verified]
- **Algebra/discrete (69):** 69.8 Burnside per-element `Fix(g)=2^{#cycles}` made consistent (was
  collapsed for two rotations). 70/74/75 already gold (DP tables already show every cell).
- **Analysis/complex (71,73,76,77):** 71.9 root-test → coefficient-ratio limit; 73.6/73.8 complex
  products → FOIL; 76.2 integration-by-parts fully shown (ODE differentiated back to verify);
  77.8 Newton residual+quotient shown. [sympy: ODE eq+IC hold]
- **Synthesis/proof (83,84):** 83.1 covariance outer-product sum; 83.2 normal-eq elimination;
  83.3 CRT witness derived (`3^{-1}=2 mod 5`, `n=6`); 83.6 complex mult `(ac-bd)+(ad+bc)i`;
  83.8 char-poly `det(Σ-tI)=(1-t)^2-1/4`; 84.6 extended-Euclid inverse `7·15=1 mod 26`. [sympy verified]

**Left untouched deliberately:** all gate/rejection traces (already gold), 84.8 solver-provenance
(`runtime_solver_invocation: false` intact), 2×2 inverses / diagonal-Σ eigenvalues / special-angle
trig (mastered ops), stages 81/82 (finite lookups — no jumps).

Post-pass integrity **[MECH]**: 0 step-token overflows, 0 per-trace delimiter anomalies (355 blocks),
0 banned tokens, 84.8 contract intact. Traces that grew past 10 steps (76.2) correctly wrap `<|9|>→<|0|>`.

**Re-grade vs Stage 4:** with magic-jumps on new ops now decomposed, the traces move from ~7/10 to
**~8.5/10** against the Stage 4 SNR bar. Remaining gap is inherent/structural, not fixable by
decomposition: (a) breadth-thin coverage (1-2 examples per substage vs Stage 4's saturation), and
(b) the open gate-flag vocabulary (82 singleton flags — a trace-diversity cost the blessed
design-doc style accepts). Residual taste items untouched: ~107 sentence-style answers in stages
OTHER than 78/79/80/83, and 2 prose scratchpad steps in stage 81 (`[0,1] is a real interval.`,
`valid: T is a topology.`).

---

## 10. Production-DSL Reconciliation (orchestrator ground-truth — SUPERSEDES the framing of Issue #1)

**[MECH — generated real traces from the live registry]** After the subagent passes I sampled the
actual emitted traces from the live corpus that stages 63–84 must be consistent with. This changes the
top finding and is the single most important pre-generator item.

The formatter emits `f"{step_token} {step.content}"` (`core/formatter.py:271`) — only `step.content`
is tokenized; the `_step(content, operation)` tag is internal and never reaches training. So the
label discussion is entirely about what appears *inside* `content`.

**The live 31–62 first-post-IMO block (direct predecessor of 63–84) uses a consistent colon proof-state
DSL** (sampled 31.1 prob, 32.1 vectors, 34.1 truth-table, 36.1 calculus, 38.1 group — all identical shape):

```
given: sample_space=[1,2,3,4,5,6]; favorable=[2,4,6]
goal: solve finite sample-space probability
signals: exact finite data are exposed for independent recomputation
case: finite_probability/finite_sample_space_probability
legal_transform: probability_stats_exact finite_table declared
check: oracle=probability_stats data=b64:eyJhbnN3ZXIiOiIxLzIi...   <-- machine-checkable certificate
answer: 1/2
```

or the algebra/leaf variant: `... prove_leaf: L_alg <family> answer=... / verified_by: L_alg <- <family> / check: <recomputation>`.

**The design doc (63–84) uses a different dialect:** bare equations + `X_gate=true`/`valid=false`
flags, with **no `given:/goal:/case:/legal_transform:/verified_by:/answer:` scaffolding and no
`check: oracle=… data=b64:` certificate line at all.** Its "Notes: Validator checks…" is prose *about*
validation, not the emitted certificate the live pipeline produces and the certification system
(C0/C1/C2/C3) consumes.

There are thus **three trace languages**: (A) live production 31–62, (B) this design doc, (C) the
audit-prompt's stated allowed-label set — and all three differ. Issue #1 in §2 (framed as "the doc
violates its colon-form doctrine") is the wrong framing: the doc is internally fine; it simply is not
written in the production DSL. The recommendation "impose colon-form / ban `_gate`" is withdrawn —
the real anchor is corpus (A), which itself uses compound gate names as *values* and a fixed set of
`given/goal/signals/case/legal_transform/prove_leaf/check/verified_by/answer` leading labels.

**Impact:** if generators are built to the design doc verbatim, stages 63–84 will (1) emit a trace
dialect inconsistent with all 62 prior stages — breaking the model's learned proof-state atoms — and
(2) omit the `check: oracle=… data=b64:` certificate payload, silently dropping machine-checkable
certification for the entire breadth arc. This is a **generator-readiness blocker**, not a taste issue.

**Correction to my own process:** during grounding I briefly mis-called an RNG-object repr in an
emitted trace as a corpus bug. It was an artifact of my test harness calling
`generate(problem_type=None, …)` with the rng passed positionally into `problem_type`. Verified with a
correct call (`generate(difficulty=…)`): traces are clean, **no leak exists.** Reported here only for
audit-trail honesty.

**Revised next action:** treat the design doc as a **content/correctness/coverage reference** (which
it is — the math is clean), but **re-express all 63–84 example traces into the production 31–62 DSL,
including real `check: oracle=… data=b64:` certificate payloads where a validator exists, BEFORE
coding generators.** This is a doctrine/decision item for the owner (see the direction options raised
with the maintainer), not something to impose unilaterally. Everything in §2 items #2–#20 still stands and is
orthogonal to this reconciliation.
