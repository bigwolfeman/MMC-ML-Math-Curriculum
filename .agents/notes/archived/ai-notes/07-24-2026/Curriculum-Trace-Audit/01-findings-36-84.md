# Findings — bands 36–84

Audit date 2026-07-24, commit `389f6c5`. 440 stages. Seven Opus agents read the
traces band-by-band; every headline claim below was re-verified by the
orchestrator before being recorded. Claims that rest only on an agent read are
marked **[agent]**.

## 1. Ceremony — 42% of stages at 36+ teach nothing

**184 of 440 stages have a trace body ≥80% byte-identical across all 20
samples.** In bands 57–62 and 71–84 that is *every* stage (246 total).

Mean constant-body fraction by band:

```
36-56:  0.14-0.38   healthy — real per-sample work
57-62:  0.88-0.93   ceremony
63-70:  0.00-0.13   healthy body, but very short traces (3-5 steps)
71-84:  0.88        ceremony
```

Only two lines vary. Verified line-by-line on 57.6, 62.7, 71.10, 78.8, 84.8:

```
[0] VARIES(20)  given: family=verified_information_78_8; points -1,0: all 4 labelings realized
[1] CONST   goal: certify verified_information_78_8
[2] CONST   case: verified_information_78_8/standard
[3] CONST   route: verified_goal
[4] CONST   claim: P0 finite_data declared
[5] CONST   prove_leaf: L_inf verified_goal family=verified_information_78_8
[6] CONST   check: verified_goal recompute leaf=L_inf via verified_information_learning_exact
[7] CONST   verified_by: L_inf <- verified_information_learning_exact
[8] CONST   answer: VC=2          <-- 78.8's answer is constant too: 1 distinct answer in 20/20
```

**Root cause (verified in source):** `generate_reasoning()` returns `()` at
`verified_goal.py:748` (57–62) and `verified_goal_breadth.py:242` (71–84).
Both then emit a hardcoded step tuple (`verified_goal_breadth.py:258-278`).

**The derivation already exists and is discarded.** Builders produce a
structured `checks` list — `{"op": "cauchy_tail_witness", "tail_coef":…,
"eps":…, "N": N}`, `{"op": "telescope_partial_sum", …}`,
`{"op": "radius_geometric", …}` — routed to `cert_payload`, never to `steps`.

These are real problems taught with zero shown work: 71.2 wants an explicit ε–N
witness (`a_n=(7n+2)/(3n+3), L=7/3, eps=1/200` → `N=333`); 62.2.1 wants a CRT
solve then a square (→ `49`). **62.7 is the worst on token cost: a 20-line trace
with 18 constant lines.**

## 2. Correctness bugs — wrong, not merely weak

| Bug | Scope | Evidence |
|---|---|---|
| Unexpanded template placeholders | **133 questions, all band 63** | `Q: {{FIND_QUERY}} the coterminal angle $u∈[0,2π)$ for $t=9π/2$.` Band 63 is the only band in the whole dump containing `{{`. Cause: `geometry/radian_bridge.py:95` sets `spin_slots={}` while its templates use `{{FIND_QUERY}}`/`{{CONVERT_QUERY}}`. Compare `geometry/coordinate.py:138`, which declares them correctly. |
| Self-contradicting trace | 68.6 `max_cut` | `optimization/constrained_discrete.py:797` hardcodes `"<\|1\|> best_mask=010"` while line 799 emits computed `mask={best_mask:03b}` = `011`. Trace states one mask, answers with another; the stated `cut_weight=7` is wrong for mask 010 (it is 5). |
| Impossible premise stamped ✓ | 6/80 samples in 44.4/44.6/45.2/45.6 | `p=a+b=-1, q=ab=3` → `check: gap=(a−b)²=p²−4q=-11 ✓`. A real square asserted negative. `p,q` drawn without enforcing `p²≥4q`, so `a,b` are not real. |
| Step-index collision | **45 stages, 742 samples** (126 stages / 2297 samples curriculum-wide) | Only 10 step tokens exist; traces >10 lines wrap to `<\|0\|>`, so one trace holds two lines labelled `<\|0\|>`. Hits 62.2.x, 75.8, 83.8 and **36.13** in the otherwise-healthy bands. |
| Mixed minus signs | **29 stages, 434 lines** | Unicode `−` for operators, ASCII `-` for literals, same line: `a²+b²=p²−2q=-1²−2·3=-5`. Two tokens for one concept. Separately `-1²` is false as written (precedence gives −1, they mean +1) — 36 lines in 45.2/45.6/44.4. |

## 3. Too easy

- **Answer leaks:** 64 stages leak in ≥50% of samples, **16 in ~100%**.
  Worst is the verdict-copy class already documented for 27.x/28.x, now the
  *default* in the breadth bands — `73.5`: `Q: ...z=-1/2+1i, on_circle=True...`
  → `A: on_circle=True`. Also `52.6` (`a_n=2·5^n/8^n` → `A: 5/8`), `40.11`
  (question says "Show that Z_14 is **not a field**"), `50.3.3` (Wilson, answer
  always `p−1` with `p` given).
- **Guessable:** 71 of 383 stages have modal answer ≥50%. All 8 of band 81 and
  all 8 of band 82 have exactly 2 answers. **[agent]** In 81/82/84 the verdict
  is a keyword already in the `given:` line (`broken@witness=0` → `broken`;
  `digest ... vs stale consumer` → `artifact_stale`).
- **Assertion instead of derivation** **[agent]**: 43.5 runs a partition DP in
  Python and prints only the scalar. 68.5 `set_cover` runs
  `itertools.combinations` then emits `cover={A,C}`. 38.x answers "is it a
  group?" with `use: additive_mod: T=+ mod 4 → assoc,identity=0,inverses ✓` —
  three axioms in one line.

## 4. Coverage gaps

- **Redundancy: 34 stages (9%) are ≥90%-identical to a sibling** — a measured
  floor. 17 pairs are **100% identical**. Clusters:
  `58.2≡58.2.3≡58.2.4≡58.7`, `60.1≡60.2.4≡60.6≡60.7`, and band 40 largely
  clones 38/39 (`38.7≡38.8≡40.2`, `39.16≡39.9≡40.9`, `38.16≡38.18≡40.5`).
  Bands 57–62: 62 stages collapse to **45 distinct problems**.
  Conceptual duplicates are not counted (four separate Catalan stages at
  41.4/41.6/43.3/43.6; six stages whose whole content is `12/|H|`).
- **Bands 63–70 are hardcoded case catalogs** **[agent, measured at 600
  samples/stage]**: 67.1–68.6 have exactly **4 instances each** — the entire
  constrained+discrete optimization band is **48 problems total**. 24 of 57
  stages produce ≤4 distinct answers no matter how many samples you draw.
- **Parameter spaces never move** **[agent]**: all of band 54 is 2×2 (no cubic
  charpoly, no third leading minor ever arises). Bands 38–40 never leave
  `Z_n, n≤15` plus `S_3` — no `S_4`, no dihedral, no direct products, no
  non-commutative rings. Band 64's hyperbolic sub-band revolves around one
  point pair.
- **Stages that don't do what they're named** **[agent]**: 36.4 "Product &
  Chain Rule" is `route: product_rule` in 20/20. 37.1 "Logits and Softmax"
  contains zero occurrences of `exp`. 37.6 "Correlation and Standardization"
  never divides by σ. 55.1 "induction proofs" contains no induction. 43.4
  "Burnside" never builds a fixed-point table and has no reflections. 55.6
  "Finite Automata Construction" is 2-state DFAs only.
- **Step-count hole** **[agent]**: band 62 = 16.4 steps, bands 63–70 =
  3.3–6.1, band 71 = 9.4. No ramp — the region is a discontinuity.

## 5. What's healthy

Bands **36, 53, 55, 74** are strongest. 36.3/36.6/36.7/36.9 do genuine per-term
work, one transformation per line — **36.3 is the calibration exemplar** for
this audit. 53 and 55 carry real per-instance computation (variance dev-sums,
CLT standardization, BFS levels, Dijkstra relaxation, DP tables).
**Band 74 is the standout in the breadth arc** — MST / edit-distance / knapsack
/ Dijkstra problems are genuinely non-guessable and need *only* a trace
rewrite. Bands 48/49 and 83 have real hidden math (83.1/83.2/83.3/83.7 do OLS
and CRT in Python).

## What was not verified

Certification oracles were not run — the claim is that these answers are
*unexplained by their traces*, not that they are arithmetically wrong, except
the five bugs in §2 which were confirmed by hand or in source. Nothing was
trained, so "unlearnable" is a structural argument from the SNR theory, not a
measured convergence result. The 63–70 fixed-pool sizes and the 68.6 runtime
contradiction are agent-measured against live generators; the orchestrator
verified the `max_cut` source lines and the placeholder count but did not re-run
the 600-sample sweep.
