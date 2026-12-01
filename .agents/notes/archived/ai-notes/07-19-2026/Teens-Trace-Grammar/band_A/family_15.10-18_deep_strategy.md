# Family: `_stage15_builder` — stages 15.10–15.18 (combinatorics/deep_strategy.py)

## Family map

- Builder: `src/olympiad_data/generators/combinatorics/deep_strategy.py:182`
  (`_stage15_builder`); specs `_STAGE15` :555-565; registered :585-586 with lanes
  `formula/edge/small_oracle/witness`. (Same file's `_stage20_builder` is band B.)
- 15.10 restricted permutations, 15.11 derangements, 15.12 stars-and-bars, 15.13 Catalan,
  15.14 generating functions, 15.15 expectation, 15.16 degree feasibility, 15.17 tree facts,
  15.18 extremal witness.

## Diagnosis — worst question surface in band A

1. **Abstract meta-questions**: every question is `"{title}: formula lane for n=5, k=3."` —
   the model is asked to count "Restricted Permutations objects with n=5, k=2" instead of a
   combinatorial problem. There is no word problem to parse; the title token IS the problem.
   This trains title→formula lookup, zero modeling skill.
2. **Silent clamps make answers WRONG as posed** (deep_strategy.py:211, :216):
   - 15.13: `state_n = min(n, 10)` — a question stating n=99 is answered with C₁₀ = 16,796
     (C₉₉ has 56 digits). The stated data and the answer CONTRADICT.
   - 15.14: `total = min(n, 20)`, `boxes = max(1, k)` — n=100,k=0 silently becomes (20,1).
   - 15.16: degree silently decremented for parity (k is re-printed after mutation, so the
     question is consistent — but the "feasibility" lesson is hidden inside the generator
     instead of the trace).
   **And the cert oracle MIRRORS the clamps** (oracles/combinatorics.py:498, :514, :520 —
   `min(_required_int(given,"n"), 10)`), so certification confirms the wrong-as-posed answer.
   This is the oracle-mirrors-generator trap from the 12-22 cert audit, live in 15.x.
3. **Decoy operands**: k is stated but unused in 15.10, 15.11, 15.13, 15.17, 15.18.
   Ungrounded-question-family adjacent: the stated data is a SUPERSET of the used data.
4. **15.15 is not math**: answer = `min(max(1,n), max(0,k))` — an echo of k dressed as
   "Probability / Expectation".
5. **Registry-name/title scramble** (deep_strategy.py:561-563):
   `graph_coloring_basics_15_15` is titled "Probability / Expectation";
   `trees_graph_counts_15_16` is "Graph Degree Feasibility";
   `expectation_indicators_15_17` is "Trees and Degree Facts". Three names point at the
   wrong content; wandb/config greps for these stages mislead.
6. One shared 9-line skeleton (signals/legal_transform/lane_step/leaf/audit_step) for all
   nine stages; lane steps are lane-constant prose.

## Exemplar traces (new grammar; arithmetic machine-verified)

Every stage gets a CONCRETE question; the k decoy dies where unused; clamps become honest
sampling bounds.

### 15.10 restricted permutations

Q: `5 runners finish a race. How many finishing orders keep runner A out of first place?`

```text
<|0|> given: 5 runners, A ∉ slot 1
<|1|> goal: count orders
<|2|> eval: total = 5! = 120
<|3|> eval: bad (A first) = 4! = 24
<|4|> eval: 120−24 = 96
<|5|> check: direct: slot 1 has 4 choices, rest 4! → 4·24 = 96 ✓
<|6|> answer: 96
```

(Complement AND direct product paths — the two-lane agreement the old `small_oracle` lane
gestured at, actually computed. n ≤ 7.)

### 15.11 derangements

Q: `4 letters go into 4 addressed envelopes. In how many ways does no letter reach its own envelope?`

```text
<|0|> given: 4 letters, 4 envelopes; ∀i: letter i ∉ envelope i
<|1|> goal: D₄
<|2|> rw: Dₙ = (n−1)(Dₙ₋₁+Dₙ₋₂); D₁=0, D₂=1
<|3|> eval: D₃ = 2(1+0) = 2
<|4|> eval: D₄ = 3(2+1) = 9
<|5|> check: 4!/2−4!/6+4!/24 = 12−4+1 = 9 ✓
<|6|> answer: 9
```

(Recurrence unrolled + inclusion–exclusion cross-check: two independent derivations. n ≤ 7.)

### 15.12 stars and bars

Q: `How many nonnegative integer solutions does $a+b+c=7$ have?`

```text
<|0|> given: a+b+c=7, a,b,c≥0
<|1|> goal: # solutions
<|2|> use: stars_bars(7,3): C(7+3−1, 3−1) = C(9,2)
<|3|> eval: C(9,2) = 9·8/2 = 72/2 = 36
<|4|> check: 2-box case a+b=7 → 8 = C(8,1) ✓
<|5|> answer: 36
```

(k=0 stratum stays: `gate: 0 boxes, total 7 > 0 ✗ → 0`. total ≤ 12, boxes ≤ 5.)

### 15.13 Catalan — clamp DIES, n sampled ≤ 8 honestly

Q: `How many Dyck paths have 4 up-steps and 4 down-steps (never dipping below the start)?`

```text
<|0|> given: Dyck paths, 4 up + 4 down, prefix ≥ 0
<|1|> goal: count paths
<|2|> use: catalan(4): C₄ = C(8,4)/(4+1)
<|3|> eval: C(8,4) = 70
<|4|> eval: 70/5 = 14
<|5|> check: C₄ = C₀C₃+C₁C₂+C₂C₁+C₃C₀ = 5+2+2+5 = 14 ✓
<|6|> answer: 14
```

### 15.14 generating functions — clamp DIES, n ≤ 12

Q: `What is the coefficient of $x^6$ in $(1-x)^{-3}$?`

```text
<|0|> given: [x⁶] (1−x)⁻³
<|1|> goal: coefficient
<|2|> use: neg_binom: [xⁿ](1−x)⁻ᵏ = C(n+k−1, k−1)
<|3|> eval: C(6+2, 2) = C(8,2) = 8·7/2 = 28
<|4|> check: [x¹](1−x)⁻³ = C(3,2) = 3 ✓ (1+x+…)³ has 3 ways
<|5|> answer: 28
```

### 15.15 expectation — REBUILT (the k-echo dies; real linearity-of-expectation content)

Q: `Roll 12 fair dice. What is the expected number of dice showing a 3?`

```text
<|0|> given: 12 dice, Xᵢ = [die i shows 3]
<|1|> goal: E[Σ Xᵢ]
<|2|> use: linearity: E[Σ Xᵢ] = Σ E[Xᵢ]
<|3|> eval: E[Xᵢ] = 1/6
<|4|> eval: 12·1/6 = 2
<|5|> check: 6·2 = 12 ✓
<|6|> answer: 2
```

(Fraction answers included: 15 dice → 5/2. Second surface: expected fixed points of a random
permutation of n — answer 1 — kept as a ≤15% stratum inside this varied family, per the
degenerate-lane recipe.)

### 15.16 degree feasibility — parity mutation becomes a VISIBLE gate

Q: `Can a simple graph have 7 vertices each of degree 4? If so, how many edges?`

```text
<|0|> given: 7 vertices, each degree 4, simple
<|1|> goal: edges ∨ infeasible
<|2|> gate: 4 ≤ 7−1 ✓
<|3|> eval: Σdeg = 7·4 = 28
<|4|> gate: 2∣28 ✓
<|5|> eval: edges = 28/2 = 14
<|6|> check: 2·14 = 28 ✓
<|7|> answer: 14
```

Infeasible stratum: `given: 5 vertices, each degree 3` → `eval: 5·3 = 15`, `gate: 2∣15? 15=2·7+1 ✗`,
`qed: odd degree sum → no graph`, `answer: infeasible`. (The generator currently EDITS the
data to dodge this case; the case IS the lesson.)

### 15.17 tree facts

Q: `What is the sum of all vertex degrees in a tree with 9 vertices?`

```text
<|0|> given: tree, 9 vertices
<|1|> goal: Σ degrees
<|2|> use: tree(9): edges = 9−1 = 8
<|3|> use: handshake: Σdeg = 2·8 = 16
<|4|> check: path witness: 2·1+7·2 = 2+14 = 16 ✓
<|5|> answer: 16
```

### 15.18 extremal construction witness

Q: `From 9 points, how many disjoint pairs can be formed at most?`

```text
<|0|> given: 9 points, pairs pairwise disjoint
<|1|> goal: max # pairs
<|2|> rw: 2k ≤ 9 → k ≤ 9/2 → k ≤ 4
<|3|> wit: {1,2},{3,4},{5,6},{7,8} → 4 pairs, point 9 unused
<|4|> check: 2·4 = 8 ≤ 9 ✓; 2·5 = 10 > 9 ✗
<|5|> answer: 4
```

(Bound line + `wit:` + failed-next-value check = the complete extremal-argument shape in
five lines.)

## Lane redesign

- The `formula/edge/small_oracle/witness` lane axis dies; its honest content is absorbed:
  small_oracle → cross-check `check:` lines; witness → `wit:` lines; edge → sampling strata.
- k is REMOVED from questions where unused (15.10/11/13/17/18) — decoy operands are noise.
- Clamps removed; sampling bounds take over (n ≤ 7 factorial lanes, ≤ 8 Catalan, ≤ 12 GF).
- 15.15 rebuilt entirely (see above).
- Rename registries to match content while touching the file:
  `expectation_indicators` ↔ 15.15's new content, `trees_graph_counts` ↔ 15.17,
  `graph_coloring_basics` should DIE or move to 20.4's family (proper colorings already live
  in 15.8). The maintainer should sign off on renames since run configs reference stage ids, not
  registry names (verify before renaming).

## Coverage report

- After the rebuild, 15.10–15.18 finally differ from 15.1–15.9 by DEPTH (recurrences
  unrolled, witnesses, feasibility gates) rather than by abstraction level of the question.
- Overlaps to manage: 15.12 ↔ 15.14 (same C(n+k−1,k−1) object — intended: direct count vs
  coefficient extraction; keep both surfaces but share the builder); 15.17 ↔ 15.2
  tree_degree_sum (fold 15.2's tree lane into 15.17 or vice versa — one should own it);
  15.13 ↔ 15.4 catalan lane (15.13 owns it).
- MISSING at this depth: bounded stars-and-bars (upper limits per variable via IE) — the
  stage TITLE ("Stars and Bars with Bounds") promises it, the generator never does it. A
  second lane: `a+b+c=10, a≤4` → C(12,2)−C(7,2)=66−21=45 (verified) is the natural fill.
- 15.18 is thin (one inequality) — acceptable as witness-discipline seed; consider adding a
  second surface (max edges with no shared endpoint = matching on K_n).

## Cert-oracle notes

Oracle map `oracles/combinatorics.py:670-678` keys stages 15.10–15.18 to `_deep_*` checkers
that parse `given: n=…, k=…` key=value fields:

- **The clamp-mirroring MUST NOT survive**: `_deep_derangements` :498 (`min(n,10)`),
  `_deep_catalan` :514 (`min(n,10)`), `_deep_generating_function` :520 (`min(n,20)`),
  `_deep_expectation_existence` :539 (mirrors the k-echo), `_deep_graph_degree` :530
  (mirrors the silent degree mutation). When the generator is fixed, these oracles must
  recompute from the honestly-sampled data with NO clamps, and REFUTE out-of-range claims
  instead of silently reproducing them → **ORACLE-UPDATE (semantics, not just regex)**.
- New given formats (concrete word data instead of `n=,k=`) → parse the question or the new
  `given:` notation → **ORACLE-UPDATE** across all nine.
- 15.16's infeasible verdict and 15.15's fraction expectations need new expected-value
  branches (trivial).
- No NEW-OP needed; `wit:` covers the witness lines.
