# Findings — bands 13–35

Audit date 2026-07-24, commit `389f6c5`. 332 stages. Six Opus agents.
Orchestrator-verified claims are unmarked; **[agent]** marks claims resting on
an agent read only.

**Headline: bands 13–35 are structurally healthier than 36–84** — only 17/332
stages are ceremony (5%, vs 42% later). The defects here are different in kind:
*duplication*, *assertion-instead-of-derivation*, and *verification theater*
(`check:` lines that verify a different instance than the one solved).

## 0. Two corrections to my own prior work

**(a) The 27.x verdict-leak fix did not hold — the leak relocated.** A prior
session neutralised the `goal:` line for 27.2/27.3/27.6/27.7/27.9/27.15 so it
was one constant string across branches. Verified today: the goal-line fix *is*
in place (1 distinct goal line per stage), **but the verdict simply moved to the
`prove_leaf: … family=geo_<verdict>_27_N` line, which still appears before the
answer and still determines it exactly:**

```
27.2 : 4 families -> 4 answers | family DETERMINES answer: True | distinct goal lines: 1
27.3 : 3 families -> 3 answers | family DETERMINES answer: True | distinct goal lines: 1
27.7 : 3 families -> 3 answers | family DETERMINES answer: True | distinct goal lines: 1
27.9 : 2 families -> 2 answers | family DETERMINES answer: True | distinct goal lines: 1
27.10: 2 families -> 2 answers | family DETERMINES answer: True | distinct goal lines: 2
```

`geo_ptolemy_27_9` → `AC·BD=AB·CD+BC·DA`; `geo_stewart_27_9` → the Stewart
identity. **27.10 was never neutralised at all** (2 distinct goal lines; the
goal literally prints `ratio_product=1` / `-1`). Lesson: the detector checked
`goal:` and `check:` but not `family=`, so the fix was validated against an
incomplete leak surface. **Any leak detector must scan every pre-answer line,
not the lines we happened to suspect.**

**(b) The fused-arithmetic sweep missed two stages.** The 32.2 standard landed
correctly (`eval: v·w=3·7+5·3+−6·−8=21+15+48` then the sum), but:

```
32.1  eval: 3+3·7=24, 5+3·3=14, −6+3·−8=−30        <- 6 fused ops, one line
32.3  eval: r1=[3+2·3,5+2·−8]=[9,−11]               <- 2 fused mul-adds
```

**[agent]** 32.4/32.10/33.3 landed only at per-entry granularity
(`AB[0][0]=3·3+5·7=44` is still 3 chained ops), and the three worst offenders
were never touched: 32.6 (RREF asserted), 32.9 (rank asserted), 32.8 (inverse
in one line).

## 1. Correctness bugs

| Bug | Scope | Evidence |
|---|---|---|
| **Band 29 cites the WRONG THEOREM on refuted draws** | 40/200 samples | Question says `theorem=crt_compatibility_refuted` and the artifact is `..._refuted.json`, but `formal_bridge.py:296-297` uses `spec.theorem`, so the trace emits `claim: P0 := stmt[crt_compatibility]` / `lemma: L0 theorem=crt_compatibility`. The trace names a different theorem than the one being certified. |
| **`check:` verifies a different instance than the one solved** **[agent]** | 15.12, 15.14, 15.8 | 15.14: `Q: coefficient of x^12 in (1-x)^-3` → `answer: 91` → `check: [x¹](1−x)⁻3 = C(3,2) = 3 ✓`. The ✓ is attached to an unrelated true statement. 15.12: 12/20 checks are a constant 2-box case regardless of the actual problem. This is verification theater the ceremony metric cannot see. |
| **Non-existent term in a check** **[agent]** | 15.9 | `check: Dₙ = 0·D_-1+(−1)^0 = 1 = 1 ✓` — invokes `D₋₁`, which does not exist. Generator emits `permutations of 0 objects` and negative factorials. |
| **31.15 false equation chains** **[agent]** | 20/20 | `lemma: L_pac \|Aᶜ\|=10−9=1/10` — asserts a cardinality equals 1/10; `\|Aᶜ\|` is 1. Also `lemma: L_pa \|A\|=9/\|Ω\|=10` is malformed. |
| **False `depends_on` declarations** **[agent]** | 19.5, 19.16, 35.13 | 35.13: `depends_on: L_s <- {L_i}` — surjectivity does not depend on injectivity. 19.5: `depends_on: L_crt <- {L_dist}` — the leaves are independent. |
| **30.11 references a non-existent point** **[agent]** | 20/20 | `claim: P0 cyclic(ABCD)` while only A, B, C are given. |
| **28.14/28.15 stale fixture paths** **[agent]** | all samples | Artifact paths still name the pre-renumbering stage: `fixtures/lean/stage24_14_add_zero_core.json`. |

## 2. Duplication — worse here than in 36–84

**Band 16 ≡ band 23 is total, and confirmed in source.** Six band-23 generators
are five-line subclasses overriding only the stage string:

```python
@GeneratorRegistry.register("euler_fermat_wilson_23_1")
class EulerFermatWilsonProofGenerator(EulerFermatWilsonGenerator):
    @property
    def stage(self) -> str:
        return "23.1"
```

16.11≡23.1, 16.12≡23.4, 16.13≡23.5, 16.14≡23.9, 16.16≡23.11, 16.17≡23.6 —
byte-identical across all 20 samples. **[agent]** The other six band-23 stages
override `problem_types`+`generate` and are genuinely distinct.

**Band 34 four-way duplication is 100%, not ≥90%.** Trace-body md5 over sample 0:

```
34.2   0ef9b64ea40865f16236fcf1234a6a01
34.4   0ef9b64ea40865f16236fcf1234a6a01
34.5   0ef9b64ea40865f16236fcf1234a6a01
34.10  0ef9b64ea40865f16236fcf1234a6a01
```

**[agent]** Root cause `boolean_logic.py:134-173`: `_b_equiv_demorgan` /
`_b_equiv_cnf` / `_b_equiv_dnf` / `_b_equiv_xor` are one-line wrappers over the
same `_equivalence_lane(...)`; the distinguishing payload
(`{"normal_form":"cnf"}`) lands in metadata and never reaches question, trace,
or answer. None of the four ever performs a De Morgan rewrite, builds a CNF or
DNF, or expands an XOR circuit. A textbook wrapper-that-wraps-nothing.

**Other clusters** **[agent]**: 18.11≡18.12 byte-identical; four stages
(18.7/18.10/18.16/19.15) all do "residue partition mod m"; 28.5/28.7/28.8 share
a byte-identical answer multiset; 25.13/26.9/26.10 share reject-lane text
verbatim; 35.13 duplicates 35.4's instances with a strictly worse trace;
33.12 re-runs 33.4's instances degraded; 33.1/33.2 share all 20 instances.

## 3. Ceremony & constant-answer stages in 13–35

- **Band 29 (0.95 ceremony) is not a curriculum band.** All 10 stages emit one
  9-line skeleton with three substitutions. **[agent, source-confirmed]** The
  generator (`formal_bridge.py` `_problem()`) is a pure template: it
  `json.loads` a fixture and reads `answer = f"artifact: claim {drawn.verdict}"`.
  **There are 15 fixtures total, so band 29 has 15 distinct outputs across all
  10 stages at any seed.** Five stages (29.4/5/6/7/10) have `artifact_variants=()`
  — one fixture, structurally incapable of a second answer.
- **20.7** ceremony 1.00, 1 answer (`6`), 20/20 byte-identical traces.
  **[agent]** **20.14** is worse: the only content line is the constant
  `bijection: forward_map∧inverse_map=declared`, while answers span 11 values —
  the answer is `C(n,colors)` and no binomial is ever written.
- **[agent]** Band 20 overall: 11 stages share the same 19 `(n,colors)` pairs
  and the same question templates; in six the answer is a one-step function of
  a number printed in the question (`n−1`, `2n−2`, `colors−1`, `n!`).

## 4. Assertion-instead-of-derivation — the dominant defect here

This is the class the metrics cannot see, and it is everywhere in 13–35.
Representative **[agent]** cases:

- **25.1/25.3/25.8/25.9/25.15/28.10** — six stages, one quadratic-residue
  template. Every one asserts the residue table whole
  (`check: modulus=6; target=5; residues={0,1,3,4}`) while a
  `branch_exhaustive:` line *falsely claims the cases were enumerated*.
- **16.16** — the bounded search IS the skill: `bound: 0<=x<=5, 0<=y<=3` →
  `case: solution_candidates=[(5,2)]`. 24 candidate pairs collapsed to one
  jump; even `2⁵+3²=41` is never written.
- **16.10** — `eval: 24·80 = 1,920 = 19·101+1 → u ≡ 80`. Where did 80 come from?
- **32.6 / 32.9 / 32.8** — RREF, rank, and matrix inverse each asserted in a
  single line.
- **19.10/19.11/19.14** — `prove_leaf: L_aff affine_value f(x)=48x+52 target=49
  value=2,404` (48·49 never appears); `value=(a-b)^2=81,018,001` (8-digit
  square asserted).
- **`branch_exhaustive:` and `verified_by:` are the most damaging tokens in the
  proof bands** — they assert that verification happened in place of the
  verification, structurally identical to the band-81 ceremony pattern.

## 5. Narrow coverage

**[agent]** throughout:

- **35.6 / 35.8** — 11/11 and 10/10 negatives fail on *one* property
  (symmetry, antisymmetry); reflexivity and transitivity never fail. Two-thirds
  of each definition is dead, and the positive case asserts all three at once
  (`qed: refl, sym, trans hold`).
- **35.9 / 35.10** — every sample is the same 3-element chain / 2-edge chain
  with letters renamed. No antichain, no diamond, no fork, no fixpoint
  iteration.
- **Surface shortcuts that bypass the concept** (invisible to the 50/50 metric):
  35.2 decidable by the token `w` never occurring in R; 35.11 by a degree-0
  entry in the degree line; 32.11 by det≠0 in 5/5.
- **Band 16: 41% of all answers (146/360) are canned verdict strings**
  ("no solution", "undefined", "no inverse") vs 1–3% in bands 13/14/15.
  16.4 and 16.18 are 20/20 verdict strings.
- **Band 15 degenerate parameters**: `1 to 0, exclude ÷11`; `arrangements of 0
  labelled hats`; `4 identical balls into 0 boxes`; `tree, 1 vertices`.
- **Misnamed stages**: 20.11 "Probabilistic Method Seeds" contains no
  probability; 20.6 "Trees, Prufer-Lite" never builds a Prüfer sequence;
  26.3 labelled strong induction but only uses S(k)→S(k+1); 33.9 "Least
  Squares" has a single-column A in 20/20 so no normal-equations system arises.
- **Lane labels are fictitious**: 14.13 `lane=degenerate` and `lane=domain`
  emit an identical problem/trace/answer; the same lane-name set is reused
  verbatim across 13.9–13.16, 14.9–14.16, 15.10–15.18 — a shared-builder
  artifact, not real coverage.

## 6. Healthy stages

**[agent]** Band 13 is the healthiest region audited (real per-term `eval:`,
independent `check:` by expansion, `eq_iff:` equality cases) — its flaw is
narrowness, not fakeness. Also strong: 31.1/31.4/31.7/31.8/31.11/31.12
(31.4 Bayes and 31.7 variance are near the 36.3 bar), 33.4 and 33.13 (at or
above 36.3), 35.12 (DFA — the healthiest in 32–35), 19.2 (an honest CRT with
modular inverse and back-substitution), 18.2, 27.13, 27.4, 26.5, 26.12.

## What was not verified

Agents read 20 samples per stage from a single seed, so "branch X never occurs"
claims are established for those samples, not proven dead in the population —
except where traced to source (band 29's `artifact_variants=()`, the band-34
quad, the 16/23 subclasses), which are structural. No certification oracle was
run. **[agent]** An independent arithmetic oracle over bands 17–20 (539
equality chains) and bands 30 (180 samples) found **0 mismatches** — the defect
in these bands is *missing* math, not wrong math. Token lengths were not
measured, so truncation risk is unassessed.

## Correction recorded

Step-index "collision" was initially logged as a bug. It is **by design**:
`core/formatter.py:24` documents `<|0|>` … `<|9|>` "**wrapping after 9**". The
real, smaller finding is that step tokens stop identifying position once a
trace exceeds 10 lines (126 stages / 2297 samples). Ledger row P5-1 corrected.
