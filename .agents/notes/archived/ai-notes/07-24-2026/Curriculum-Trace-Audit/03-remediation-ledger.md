# Remediation ledger

> # 🛑 FREEZE IS FRONTIER-AWARE — corrected 2026-07-24
>
> **The live run is at stage 36.9 (step ~5.05M, wandb `c8brjc7j`).** That splits
> this ledger in two, and the split is the single most important thing on this
> page:
>
> | Region | Status | Why |
> |---|---|---|
> | **≤ 36.9 — behind the frontier** | 🛑 **FROZEN** | Already consumed by the live run. Changing a generator now alters the data distribution mid-run and invalidates comparison with everything trained so far. Carried as known debt. |
> | **≥ 36.10 — ahead of the frontier** | ✅ **OPEN — FIX BEFORE TRAINING ARRIVES** | Not yet trained on. **431 of the 440 stages at 36+ are here.** Fixing them costs nothing and is strictly better than fixing them later. |
>
> Only **9 stages at 36+** (36.1–36.9) are behind the frontier. Essentially the
> entire defect surface at 36+ is still repairable.
>
> **There is a clock on this.** The frontier advances; every stage the run
> reaches converts from "fixable" to "frozen debt". Work in curriculum order so
> fixes stay ahead of training — nearest-first, not worst-first.
>
> ### Resume condition for the FROZEN region (≤36.9)
> Next natural training boundary — a run finishing, a planned curriculum
> regeneration, or a retrain from a checkpoint predating the affected stages.
>
> ### What is still safe to do while frozen
> - Re-run `scripts/audit_trace_quality.py` (read-only) any time. *(Promoted
  out of `scratchpad/`, which is gitignored — the harness this ledger depends on
  was not under version control.)*
> - Apply the *process lessons* to NEW generators (see CLAUDE.md).
> - Adjust how current training metrics are **read** — see the box below.
>
> ### Reading metrics while the defects are in the data
> - High accuracy on bands **29, 57–62, 71–84** is **not evidence of learning** —
>   the answer is copyable or constant there.
> - **7 stages have exactly one possible answer** (78.8, 20.7, 29.4, 29.5, 29.6,
>   29.7, 29.10). 100% there is guaranteed and meaningless.
> - Do not gate curriculum progression, graduation, or capability claims on
>   these bands.

**This is the tracking document.** One row per work item. Update the status
column as work lands; do not delete rows.

---

## 2026-07-25 session — what changed

**P1-1 (bands 71–84) and P1-2 (bands 58–62): both `generate_reasoning()` sites
now render.** Ceremony at 36+ went 184 → 64 with P1-1; P1-2 targets the 55
remaining in 58–62. Registries: `verified_goal_steps.py` (+`_c1.._c4`) and
`verified_goal_leaf_steps.py` (+`_geo/_ineq/_fe/_comb/_mixed`), sharing
`trace_notation.py`. Coverage tests are the anti-regression gate: an unrendered
op silently reverts a stage to a magic jump.

**Scope corrections to this ledger's own framing:**

- `verified_goal.py` covers **58–62, not 57–62**. Band 57 is `rounded_closure`.
- **Band 57 is RETIRED** (maintainer 2026-07-19 — folded 1:1 into the 24–27
  proof-machinery band; generators kept as donor code). Its 7 ceremony stages
  are **dead code, not work items**. Nothing declared this, so the hydra
  coverage test expected 7 stages the schedule will never train; now declared in
  `retired_parent_stages` and surfaced by `ExclusionReport`.
- `reserved_parent_stages` still claimed bands 24–27 had "no generators yet".
  All 57 runtime substages have generators and **are** trained via
  `stage17_24_proof_bundled.yaml`. Now empty.

**Two measurement bugs found — both made the curriculum look better than it is:**

| # | Bug | Impact |
|---|---|---|
| M1 | `normalize_answer()` did not fold **U+2212** onto ASCII `-` | **46 stages** in 36–84 teach U+2212 then grade against ASCII — incl. **36.9, where the live run is**. A model emitting the taught glyph scored **zero** while being correct. `gen_em` on negative-answer stages is a **floor, not the true value**. Grader-only fix → freeze untouched. |
| M2 | Leak detector compared answers **verbatim**, so a `name=` label hid the copy | **19 stages ≥50%** (35 at any rate) across 13 bands that every prior audit called leak-free. 73.4 asks `…z=1/2+0i -> 3-2i`, answers `w=3-2i`. Now detector #6 `value_leak`. |

M1 is corroborated, not inferred: `certifier.py` *already* folded the glyph, so
the cert path and the grading path disagreed about whether `−24` equals `-24`.

**Still open after this session:** bands 58–62 answer leaks (60.2.1 and 60.3 at
**100%**, 59.4 90%, 62.2 85%, 60.2/60.2.3/60.5 70%); 62.1 draws `kx=c` with
`c=k` so x is always 1; guessable 61.6/62.4/62.7 at 50%; the 19 label-masked
leaks; and the leaf-arg naming indirection (rendered `|AB|²` where the question
says O and M).

**Unverified, and it is the big one:** nothing here has been through a shard
build or a training step. "These stages are now learnable" is a structural
argument from SNR theory, **not a measurement**.

Baseline commit `389f6c5`, 2026-07-24. Baseline metrics in
`data/baseline-2026-07-24.csv`.

Status values: `OPEN` · `IN PROGRESS` · `FIXED (unverified)` · `VERIFIED` ·
`WONTFIX (reason)` · `DEFERRED (reason)`

**A row may only move to `VERIFIED` when its stated gate has actually been run
and its output cited.** "Looks right" is not a gate. Re-running
`scratchpad/trace_audit.py` and diffing against the baseline CSV is the
standard gate for metric-visible defects; metric-invisible defects
(assertion-instead-of-derivation, narrow coverage) need a human or agent read
plus a stated sample.

---

## P0 — correctness bugs (data is currently wrong)

| # | Item | Scope | Gate | Status |
|---|---|---|---|---|
| P0-1 | Unexpanded `{{FIND_QUERY}}`/`{{CONVERT_QUERY}}` in `question_template`. **My diagnosis was WRONG** — `spin_slots` is dead metadata the spinner never reads, and the training path DOES spin (`datasets/synthetic.py:396`), so `{{` never reached the corpus; it broke the *audit surface* (dump + harnesses) only. Fixed by making the raw template final text. | band 63, 7 stages | 331→0 raw leaks / 350 samples; answers + trace content bit-identical vs HEAD; clean-worktree isolation run `1013→1014 passed, 1 xfailed` | **VERIFIED 2026-07-25** |
| P0-1b | **The real defect P0-1 exposed, and it is broader.** `language/banks/queries.py` banks are not position-aware: `CONVERT_QUERY` has `"Turn into"`/`"Represent as"` (→ *"Turn into the angle 30° into radian measure"*), `FIND_QUERY` entries are all capitalised (→ *"For t=11π/6, Discover ref angle and signs"*). This ungrammatical output **did** reach training and affects any generator using these slots mid-clause. | curriculum-wide, unscoped | banks position-aware; sweep all mid-clause slot users | OPEN (new, not yet scoped) |
| P0-2 | 68.6 `max_cut` trace contradicts its own answer: `constrained_discrete.py:797` hardcodes `best_mask=010` while :799 emits computed `011`; stated `cut_weight=7` is wrong for mask 010 (=5). | 1 stage | trace line agrees with computed answer over 100 draws | DEFERRED (frozen: training in progress) |
| P0-3 | Impossible premise stamped ✓ (`p,q` drawn without `p²≥4q`). **Scope corrected: bigger than I measured and narrower in stages.** Real rate was **110/800 draws (13.8%; 27.5% within 45.2+45.6)**, of which 91 produced a literally-negative answer for a real square — not the 6/80 I reported. **44.4 and 44.6 were NOT affected**: 44.4 draws a,b directly so the gap is unconditionally ≥0, and 44.6 is completing-the-square where a negative `r` is legitimate — forcing `p²≥4q` there would collapse its answer sign to a constant. Agent correctly refused that part of my brief. | 45.2, 45.6 | 110/800 → **0/2000**; cert C2 accepted 2000/2000, oracle VERIFIED 2000/2000 | **VERIFIED 2026-07-25** |
| P0-4 | `-1²` false as written. **FIXED.** Final measured scope over 51,600 problems (129 stages × 400 draws): 54.3 **282/400**, 54.4 **158/400**, plus a third case the audit missed — **53.5 220/400** (`gate: lo≤x̄≤hi → outside` was false *exactly when* the verdict was 'outside'). | 53.5, 54.3, 54.4 | **660 false lines → 0**; answers + cert_payload identical over 129k draws; regression tests proven to FAIL pre-fix | **VERIFIED 2026-07-25** |
| P0-4b | ASCII hyphen used as minus. Real scope **27 stages** (not ~25). | 27 stages | **32,818 occurrences → 515**, all in the `answer:` echo line | **VERIFIED 2026-07-25** |
| P0-4d | 3 answer strings still ASCII-minus (`bandc:1230` 48.3, `:2591` 52.5, `:3054` 54.2.1). **Cannot be fixed one-sided**: `certification/oracles/rounded_closure.py:2657` rebuilds the same string from raw ints, so a generator-only change gets REFUTED. Needs a coordinated generator+oracle edit. | 3 stages | coordinated edit, oracle still verifies | OPEN (new) |
| P0-4e | English prose inside traces (violates `generators/CLAUDE.md`): `bandc:1243` `→ not parallel`, `:2230` `no integer roots`, `:2564` `no two-sided limit → jump`, `:2570`, `:3403` `Kahn stalls → cyclic`. Bare ASCII `mod` instead of `\bmod` throughout family 56 (`:3686`). No-op line `:2919` (53.5 emits `rw: x̄=42/5=42/5`). | ~6 sites | pure notation | OPEN (new) |
| P0-12 | **78.8 hardcodes `answer = "VC=2"`** (`verified_goal_breadth_c3.py:554`) — the root of the single-answer collapse. Derivation is now real (four interval witnesses ⇒ VC≥2; `1,0,1` squeeze ⇒ VC<3) but the target is still one token sequence. | 1 stage | uniq_answers > 1 | OPEN (new, root-caused) |
| P0-13 | **80.5 emits negative probabilities** — verified 8/300 draws: `P[0,3/2]=-1/4, nonneg=False` (`c3.py:894`). Oracle certifies because it only checks arithmetic. A probability measure cannot be negative. | 1 stage | no negative probability emitted | OPEN (new) |
| P0-14 | **78.2 is UNANSWERABLE**: surface states the answer but never states the joint table (`c3.py:432`). No trace work can fix it — the data must reach the question. Also 80.6 renders the Jacobian `1/3/2` for a=−3/2 (`c3.py:937`). | 2 stages | question states the data | OPEN (new) |
| P0-4c | **DEAD CODE**: `rounded_closure.py::_build_inequality_data()` is unreachable for stages 41-49 — `_RoundedClosureBase.generate()` calls `_bandc.build()` and returns early. I sent an agent to the wrong file because of it. Verified at `rounded_closure.py:2352-2362`. | tooling//hygiene | dead branch removed or documented | OPEN (new) |
| P0-5 | Audit bands 12–35 for the same correctness classes as 36–84. | — | `02-findings-13-35.md` complete | **DONE 2026-07-24** (6 agents) |
| P0-6 | **Band 29 cites the WRONG THEOREM on refuted draws.** `formal_bridge.py:296-297` uses `spec.theorem`, so a question saying `theorem=crt_compatibility_refuted` emits `claim: P0 := stmt[crt_compatibility]`. | 40/200 samples | trace theorem == drawn theorem in all samples | DEFERRED (frozen: training in progress) |
| P0-7 | **24.4 question drops the `*`**, rendering `4*12*a*b` as `to 412ab` (reads as "four hundred twelve ab"); also `42ab`, `45ab`, `410ab`. Question is mathematically wrong as written. | 20/20 samples | question renders `4·12·ab` or `4*12*a*b` | DEFERRED (frozen: training in progress) |
| P0-8 | **`check:` lines verify a different instance than the one solved** (verification theater). 15.14: `Q: coeff of x^12` → `answer: 91` → `check: [x¹](1−x)⁻3 = C(3,2) = 3 ✓`. 15.12: 12/20 checks are a constant 2-box case. 15.9 invokes `D₋₁`, which does not exist. | 15.8, 15.9, 15.12, 15.14 | every `check:` references the solved instance | DEFERRED (frozen: training in progress) |
| P0-9 | **False `depends_on` declarations**: 35.13 `depends_on: L_s <- {L_i}` (surjectivity does not depend on injectivity); 19.5 `L_crt <- {L_dist}` (independent leaves); 19.16 same. | 3+ stages | declared deps are real deps | DEFERRED (frozen: training in progress) |
| P0-10 | 31.15 emits false equation chains: `lemma: L_pac \|Aᶜ\|=10−9=1/10` (\|Aᶜ\| is 1); `lemma: L_pa \|A\|=9/\|Ω\|=10` malformed. 30.11 `claim: P0 cyclic(ABCD)` when only A,B,C are given. 22.11 emits `reject: missing precondition: positivity` for `a=3,b=7` (both positive). 22.12 question never states `t` or `m` (ungrounded). | 4 stages | — | DEFERRED (frozen: training in progress) |
| P0-11 | 28.14/28.15 artifact paths still name the pre-renumbering stage (`fixtures/lean/stage24_14_...`). | 2 stages | paths match current stage ids | DEFERRED (frozen: training in progress) |

## P0-TOKEN — 512-token ceiling vs "no magic jumps" (BLOCKER, needs the maintainer's decision)

Discovered 2026-07-25 while verifying the P1 renderer work.

Training uses `seq_len: 512` (`configs/olympiad_120m.yaml:102`) and the
tokenizer **right-truncates** (`datasets/synthetic.py:235`,
`token_ids[:max_seq_len]`). A trace that overruns 512 therefore loses its
`<|A|>` answer region — the model never sees the answer. **This is exactly how
stage 27.15 failed before** (MALFORMED_ANSWER_TAGS, 0 answerable).

Measured worst-case (question + trace, StarCoder2, 12 seeds/stage) across the
121 rendered breadth stages:

| | count |
|---|---|
| **over 512 (broken)** | **18** |
| 400–511 (at risk as more ops render) | 13 |

Worst: `78.9` **1356 tok** (46 steps, 2.6× ceiling), `78.7` 1110, `78.2` 1041,
`78.3` 965, `80.8` 759, `76.8` 757, `76.6` 680, `75.6` 630.

**The tension is structural, not a bug.** Fully decomposing a derivation
("every step shows exactly one transformation") costs tokens; some stages
genuinely cannot show their whole derivation in 512. Mitigation applied
immediately: all four renderer agents were given a hard **≤400 tokens
worst-case** budget with instructions to compress *without* reintroducing
jumps, and to STOP and report any stage that cannot fit rather than silently
compressing it.

**Envelope cost is now measured precisely (121 rendered stages, real formatter + StarCoder2):**

| component | mean tok/stage | max |
|---|---|---|
| family-name repetition (`family=…` echoed 4–5× across `given:`/`goal:`/`case:`/`prove_leaf:`/`check:`/`verified_by:`) | **33** | 36 |
| `surface` duplicated verbatim in BOTH the question text and the `given:` line | **23** | 84 |
| **recoverable total** | **56 (17% of mean 326)** | |

Effect of recovering both: stages over 512 go **9 → 5**. So envelope trimming
fixes roughly half the truncating stages; the rest are genuine multi-check
assembly stages (72.10, 73.8, 74.10, 83.8, 84.9) that need splitting or a
larger `seq_len`.

Four independent confirmations that the envelope, not the derivation, is the
binding constraint: orchestrator (28% of trace cost), c1 (envelope 168–347 tok,
identified the `surface` duplication), c2 (**75.8's envelope alone = 400 tok,
zero headroom for any derivation**), c4 (envelope 266–363 tok = 66–91% of budget).

**Decision needed from the maintainer** — pick one:
1. **Raise `seq_len`** beyond 512 for these bands (costs VRAM and step time;
   `max_seq_len: 1024` RoPE buffer already allows it).
2. **Split the offending stages** into sub-stages, each with a fitting
   derivation (most faithful to the SNR theory, most work).
3. **Accept compressed derivations** on the long stages (partial magic jumps
   survive on ~18 stages).

Note: no symbol is OOV — StarCoder2 byte-BPE covers `⌊⌋↓Σ≤≡∈✓✗≺∖` etc. — but
`⌊`, `⌋`, `⊆` cost **3 tokens each**, so glyph choice is a real budget lever.

## P1 — the systemic ceremony defect

| # | Item | Scope | Gate | Status |
|---|---|---|---|---|
| P1-1 | `generate_reasoning()` returned `()` at `verified_goal_breadth.py:242`. **FIXED**: new renderer registry `verified_goal_steps.py` + per-cluster `_c1.._c4`, 110 ops, renders the builders' existing `checks` record into real derivation steps. | bands 71–84, 138 stages | **ceremony ≥0.8: 138 → 1** (only 79.4 remains); band means 0.88 → 0.33–0.62; coverage gate `7 passed`; suite **1224 passed, 1 xfailed** (baseline 1013); 0 answer changes over 51k draws (c4) + 220 draws×24 stages (c2); 0 invalid traces | **VERIFIED 2026-07-25** |
| P1-2 | Same defect at `verified_goal.py:748`. | **bands 57–62, 62 stages** | `trace_audit.py 57 62` ceremony mean <0.40 | DEFERRED (frozen: training in progress) |
| P1-3 | Band 29 (Lean artifact consumption) — ceremony 0.95, and 29.4/29.5/29.6/29.7/29.10 are **single-answer** (`artifact: claim verified` in 20/20). Needs a design decision: rewrite, redesign, or delete. | 10 stages | decision recorded here + gate per decision | DEFERRED (frozen) — awaiting agent verdict |
| P1-4 | Band 20.7 — ceremony 1.00, single answer `6` in 20/20. | 1 stage | uniq_answers > 1 and ceremony < 0.40 | DEFERRED (frozen: training in progress) |
| P1-5 | Fix `dump.py` band filter, which skips 63–70 so those stages never appear in the on-disk review set. | tooling | `dump.py` writes band_63..band_70 | DEFERRED (frozen: training in progress) |

**P1-1/P1-2 sequencing note:** ~40% of the affected stages (band 74 almost
entirely, most of 71, half of 76, 83.1/2/3/7) need *only* this fix. The rest
also need P2 work, so do P1 first and re-measure before scoping P2.

## P2 — answer leaks (answer copyable without reasoning)

| # | Item | Scope | Gate | Status |
|---|---|---|---|---|
| P2-1 | Breadth-band `surface` strings state the certified quantity, then answer with it. ~17 stages incl. 73.5 (`on_circle=True` → `A: on_circle=True`), 72.6, 72.9, 72.10, 77.5, 77.8, 71.10, 71.8, 73.1, 73.4, 73.8, 76.1, 74.9. | ~17 stages | `trace_audit.py` leak <0.20 for each | DEFERRED (frozen: training in progress) |
| P2-2 | 16 stages leaking ~100% in 36–84: 42.5, 46.1, 52.4, 53.2, 60.2.1, 60.3, 72.6, 72.9, 72.10, 73.5, 77.5, 77.8, 78.3 (+50.4, 56.1, 63.2 at ≥95%). | 16 stages | leak <0.20 | DEFERRED (frozen: training in progress) |
| P2-3 | 25 stages leaking ~100% curriculum-wide (12–84). Bands 13–35 members listed in `02-findings-13-35.md`. | 25 stages | leak <0.20 | DEFERRED (frozen: training in progress) |
| P2-4 | **RULED 2026-07-24.** goal==answer is not per se a defect — a prover's terminal token has nowhere else to go. But under this project's 10–15× answer weighting it puts the multiplier on a *copy* while the real computation is weighted 1×, inverting the stage's own gradient priority. **Discriminator: goal==answer is acceptable only when at least one intermediate line contains a value not derivable from the question by substitution.** 24.6 PASSES (computes a real residue table). 24.7, 24.13, 24.1, 24.3, 24.5, 24.9 FAIL. | proof bands | apply discriminator per stage | RULED — apply to 6 failing stages |
| P2-5 | **My prior 27.x verdict-leak fix did not hold — the leak relocated.** The `goal:` neutralisation is in place (1 distinct goal line) but the verdict moved to `prove_leaf: … family=geo_<verdict>_27_N`, which still determines the answer exactly: 27.2 (4 families→4 answers), 27.3 (3→3), 27.7 (3→3), 27.9 (2→2), 27.10 (2→2, never neutralised at all). | 5 stages | no pre-answer line determines the answer | DEFERRED (frozen: training in progress) |
| P2-6 | **Detector limitation — record and fix.** (a) The leak scan checked `goal:`/`check:` but not `family=`, which is how P2-5 escaped. (b) Substring matching misses format-shifted leaks: 24.1 `Q: n divisible by 7 forces n^2 divisible by 49` → `A: n^2 mod 49==0` scored **0/20**. (c) It also false-positives when the question enumerates candidate labels (34.6, 34.11, 31.5). | harness | leak detector scans every pre-answer line + normalises notation | DEFERRED (frozen: training in progress) |

## P3 — guessable / collapsed answer spaces

| # | Item | Scope | Gate | Status |
|---|---|---|---|---|
| P3-1 | 2-label verdict stages at 50–70% modal. All of band 81 (8), all of band 82 (8), plus 78.8 (**1 distinct answer**, `VC=2` in 20/20). | ~30 stages | uniq_answers ≥4 and modal <0.40 | DEFERRED (frozen: training in progress) |
| P3-2 | Band 34 (logic) binary collapse: 34.1 (0.70), 34.8 (0.65), 34.2/34.4/34.5/34.10 (~0.55), 34.3, 34.11, 34.12. | ~9 stages | modal <0.40 | DEFERRED (frozen: training in progress) |
| P3-3 | Band 35 (sets/relations) binary collapse: 35.3, 35.6, 35.7, 35.8, 35.4, 35.13. | 6 stages | modal <0.40 | DEFERRED (frozen: training in progress) |
| P3-4 | Bands 33 binary verdicts: 33.1, 33.2, 33.5, 33.6, 33.11. | 5 stages | modal <0.40 | DEFERRED (frozen: training in progress) |
| P3-5 | 7 single-answer stages curriculum-wide: 78.8, 20.7, 29.4, 29.5, 29.6, 29.7, 29.10. | 7 stages | uniq_answers >1 | DEFERRED (frozen: training in progress) |
| P3-6 | Key distinction for all P3 rows: a 2-label stage is only *defective* if the trace **asserts** the verdict rather than deriving it. Judge per stage before widening the label space. | method | — | NOTE |

## P4 — coverage & redundancy

| # | Item | Scope | Gate | Status |
|---|---|---|---|---|
| P4-1 | 56 redundant stages curriculum-wide (≥90% duplicate of a sibling), 37 clusters. Largest: `58.2≡58.2.3≡58.2.4≡58.7`, `60.1≡60.2.4≡60.6≡60.7`, `22.1≡22.2≡22.3≡22.4≡22.5≡22.10`, `34.2≡34.4≡34.5≡34.10`, band-40-clones-band-38. | 56 stages | redundant count <15 | DEFERRED (frozen: training in progress) |
| P4-2 | **Wrapper-that-wraps-nothing — one root-cause pattern, three sites.** (a) Six band-23 stages are 5-line subclasses of band-16 generators overriding only `stage` (`theorem_families.py:1327+`) → byte-identical output. (b) Four band-34 stages (34.2/34.4/34.5/34.10) are one-line wrappers over the same `_equivalence_lane` (`boolean_logic.py:134-173`); trace-body md5 identical; the distinguishing `{"normal_form":"cnf"}` never leaves metadata. (c) Nine band-22 stages (22.1/2/3/4/5/10 + 22.6/7/9) all share `_AlgebraExpansionBase` in `algebra/olympiad_expansion.py`. **19 stages = 3 real generators.** | 19 stages | each stage emits a distinct problem, or is deleted | DEFERRED (frozen: training in progress) |
| P4-8 | Band-22 duplication is *actively harmful*, not just wasteful: `Q: Normalize a=9,b=100 to p=a+b, q=ab` has a target that never mentions `p` or `q`, so the model learns the prompt is noise. Trains prompt-blindness. | 9 stages | — | NOTE (raises P4-2 priority) |
| P4-9 | **Band 21 contains no independent verification at all.** Every `check:` in all 15 stages is either `check: final <restated answer>` (300 occurrences) or `check: nondegenerate(...)` echoing line 2. `normalize: convention=directed_angle_mod_180` is emitted 300/300 including for problems with no angles. | 15 stages | checks verify by an independent route | DEFERRED (frozen: training in progress) |
| P4-10 | Band 29 is 15 fixtures total across 10 stages — `artifact_variants=()` on 5 of them makes a second answer structurally impossible at any seed. Confirms P1-3 is a redesign/delete, not a rewrite. | 10 stages | see P1-3 | DEFERRED (frozen: training in progress) |
| P4-3 | Bands 63–70 are hardcoded case catalogs — 67.1–68.6 have 4 instances each; whole band = 48 problems. Needs genuine parameterisation. | ~24 stages | ≥50 distinct answers per stage at 600 draws | DEFERRED (frozen: training in progress) |
| P4-4 | Parameter spaces frozen: band 54 all 2×2; bands 38–40 never leave `Z_n, n≤15` + `S_3`; band 64 hyperbolic uses one point pair. | 3 bands | widened; stated per band | DEFERRED (frozen: training in progress) |
| P4-5 | Stages that don't do what they're named: 36.4 (no chain rule), 37.1 (no `exp`), 37.6 (no σ), 55.1 (no induction), 43.4 (no fixed-point table/reflections), 55.6 (2-state DFA only). | 6 stages | each exercises its named skill | DEFERRED (frozen: training in progress) |
| P4-6 | Conceptual duplication not caught by the ≥90% instance test: four Catalan stages (41.4/41.6/43.3/43.6); six stages whose whole content is `12/\|H\|`. | ~10 stages | consolidated | DEFERRED (frozen: training in progress) |
| P4-7 | Step-count discontinuity: band 62 = 16.4 steps, 63–70 = 3.3–6.1, band 71 = 9.4. | bands 63–70 | monotone-ish ramp | DEFERRED (frozen: training in progress) |

## P5 — housekeeping

| # | Item | Scope | Gate | Status |
|---|---|---|---|---|
| P5-1 | ~~Step-index collision is a bug~~ **CORRECTED 2026-07-24: this is BY DESIGN.** `core/formatter.py:24` documents the token set as "`<\|0\|>` step_0 through `<\|9\|>` step_9, **wrapping after 9**". So a 17-line trace legitimately contains two `<\|0\|>` lines. The real (smaller) finding is that **step tokens stop identifying position once a trace exceeds 10 lines** — 126 stages / 2297 samples. Whether that costs signal is a design question, not a defect. | 126 stages | design decision only | DEFERRED (frozen; downgraded from bug) |
| P5-2 | Mixed Unicode `−` / ASCII `-` in the same trace line. | 29 stages, 434 lines | one minus glyph curriculum-wide | DEFERRED (frozen: training in progress) |
| P5-3 | Seed footgun `rng = kwargs.get("_rng", random)` ignores `seed=`. 58 files; 6 fixed so far. Production passes `_rng` so this affects tests/manual repro only. | 52 files | `seed=` reproducible in all | DEFERRED (offered, not accepted) |
| P5-4 | 24.4 given-line answer-leak. | 1 stage | leak <0.20 | DEFERRED (pre-existing, known) |

---

## Decisions needed from the maintainer

1. **P5-1 step-vocab**: extend beyond 10 step tokens, cap trace length at 10,
   or accept index wrapping? Blocks 126 stages. Extending the vocab is a
   tokenizer change and touches the 49,169 vocab count.
2. **P1-3 band 29**: rewrite, redesign, or delete? Ten stages that currently
   cannot be gotten wrong.
3. **P2-4 proof-stage goal==answer**: defect or by design?
4. Whether to fix P1 (ceremony) before or after P2 (leaks) for the breadth
   bands — the leaked stages will still be trivially solvable after P1 alone.

## Log

- **2026-07-24** — Baseline established at `389f6c5`. Bands 36–84 audited
  (7 agents). Bands 13–35 audited (6 agents). `scratchpad/trace_audit.py`
  written and regression-checked against the hand-computed baseline
  (reproduces 184/440 ceremony, 64 leaks, 16 at ~100%, 45 collide / 742
  samples). **No generator changes made yet — audit only.**
- **2026-07-24, corrections to prior work** — two of my own earlier fixes were
  found incomplete, both recorded above rather than quietly re-done:
  P2-5 (the 27.x verdict-leak fix relocated the leak to `family=` instead of
  removing it) and §0(b) of `02-findings-13-35.md` (the fused-arithmetic sweep
  missed 32.1 and 32.3, and left 32.4/32.10/33.3 at per-entry granularity).
  Also corrected P5-1: step-index wrap is documented behaviour, not a bug.
  **Root lesson: a fix validated against the surface you happened to suspect
  is not a fix. Both misses were detector-scope failures, not code failures.**

## Priority order (recommended)

1. **P0 correctness** — 11 items, all small, all currently poisoning data.
2. **P1-1/P1-2** — the two `generate_reasoning` sites. Largest single lever in
   the project: 246 stages, and ~40% of them need nothing else.
3. **P4-2** — 19 stages collapse to 3 generators. Cheap to resolve (delete or
   differentiate) and P4-8 makes it harmful to leave.
4. **P2-5 + P2-6** — fix the leak *detector* first, then re-scan; otherwise the
   next leak fix will relocate the same way this one did.
5. **P1-3 / P3** — band 29 decision, then answer-space widening.
6. **P4 coverage** — the long tail: parameter spaces, fixed pools, misnamed
   stages.
