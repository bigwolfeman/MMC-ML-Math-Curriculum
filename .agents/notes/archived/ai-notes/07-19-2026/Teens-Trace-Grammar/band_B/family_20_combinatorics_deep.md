# Family 20 — Deep Combinatorics (20.1–20.15)

## 1. Family map

ONE builder emits all fifteen substages:
`src/olympiad_data/generators/combinatorics/deep_strategy.py::_stage20_builder`
(:309–541), spec table `_STAGE20` (:567–583). The same file's `_stage15_builder`
serves 15.10–15.18 — **implementation wave: changes here must not regress 15.x**
(band A scope).

Cert oracles: `certification/oracles/combinatorics.py` dispatch map
`"20.1"–"20.15"` (:679–693) — per-substage `_deep_*` checks; `_deep_burnside`
keys on trace surface (checks length gate at :570).

## 2. Diagnosis

Answers ARE computed here (the band's one virtue — entropy 6–15 for most), but:

**Fake mathematics in five lanes.**
- 20.5 Hall-lite: `answer_value = int(left <= right)` (:354) — the "matching
  count" is a boolean comparing two sizes; no graph exists. Question: *"Resolve
  the Matchings and Hall-Lite boundary case for n=1, colors=5"* — colors as the
  right side of a bipartite graph. 2 distinct answers, vacuous content.
- 20.11 probabilistic method: `answer_value = max(0, colors - 1)` (:389) —
  "expectation" of nothing; the leaf literally reads
  `bound: expectation=3; construct: existence follows from average`.
- 20.12 extremal proofs: `answer_value = max(0, vertices - 1)` (:393) — an
  "upper bound" with no object.
- 20.14 bijection: answer C(n,k) but the leaf is
  `bijection: forward map and inverse map both declared` — no map is ever given.
- 20.15 multi-lemma assembly: `answer_value = n` (:406) — "finite interval
  cardinality n" dressed in a 4-shape dependency graph; the lemma content is
  |{1..n}|=n.

**Magic jumps in the honest lanes.** The formula line states input and output
with no derivation: 20.1 `check_overcount: rook placements on n=5 board give
n!=120` (no 5·4·3·2·1); 20.4 states the chromatic value with
`check: odd/even cycle branch explicit` doing the "work"; 20.9/20.10 name a
bijection/reflection and never execute it.

**Prose channel.** `_LEGALITY_PAYLOADS` (:24–40) + `_signal` variants + lane
steps (`check_overcount: brute-force small cases or formula oracle audited` —
no brute force occurs) are lane-constant English.

**Unstated lane-randomness.** `branch_shape` is rng-chosen (:314) when the
problem_type doesn't pin it — same question, different decoration line
(same-question/different-trace noise).

20.2/20.3's Burnside ledger (`fixed=[r0:16,r1:2,r2:4,r3:2], average=24/4=6`) is
genuinely good signal — the redesign generalizes THIS pattern (expose the
per-element computation) to the whole stage.

## 3. Exemplar traces

### 20.1 rook placements + board IE (derivation shown; IE made real)

Q: *"How many ways to place 5 non-attacking rooks on a 5×5 board?"*

```text
<|0|> given: board 5×5; rooks=5, non-attacking
<|1|> goal: #placements
<|2|> route: bijection_to_permutations
<|3|> rw: placements ↔ permutations of {1,…,5}
<|4|> eval: 5!=5·4=20; 20·3=60; 60·2=120; 120·1=120
<|5|> check: 5 rows, 5 column choices w/o repeat ✓
<|6|> answer: 120
```

Q: *"A 5×5 board, 5 non-attacking rooks, but the cell (1,1) is forbidden. How many placements?"*

```text
<|0|> given: board 5×5; rooks=5; cell(1,1) forbidden
<|1|> goal: #placements
<|2|> route: complement_ie
<|3|> eval: total=5!=120
<|4|> eval: bad(rook on (1,1))=4!=24
<|5|> rw: 120−24=96
<|6|> check: 96+24=120 ✓
<|7|> answer: 96
```

(Verified: 5!=120, 4!=24, 120−24=96.)

### 20.2 Burnside (keep the ledger — it is already right; strip prose)

Q: *"Necklaces: colorings of a 4-cycle with 2 colors up to rotation."*

```text
<|0|> given: cycle n=4; colors=2; group=rotations
<|1|> goal: #orbits
<|2|> use: burnside: #orbits=(Σ fix(r))/4
<|3|> eval: fix=[r0:2^4=16, r1:2^1=2, r2:2^2=4, r3:2^1=2]
<|4|> eval: Σ=16+2+4+2=24
<|5|> eval: 24/4=6
<|6|> check: 4∣24 ✓
<|7|> answer: 6
```

(Verified: gcd exponents 4,1,2,1; 6 necklaces is the known value.)

### 20.4 cycle chromatic (derive, don't declare)

Q: *"Proper colorings of the cycle on 4 vertices with 3 colors."*

```text
<|0|> given: cycle n=4; colors=3
<|1|> goal: #proper colorings
<|2|> use: cycle_chromatic: P(C_n,c)=(c−1)^n+(−1)^n(c−1)
<|3|> eval: (3−1)^4=2^4=16
<|4|> case: n=4 even → +(3−1)=+2
<|5|> eval: 16+2=18
<|6|> check: path P_4: 3·2^3=24 > 18 ✓ cycle constraint binds
<|7|> answer: 18
```

(Verified: P(C4,3)=18.)

### 20.5 Hall — replace the boolean with a real bipartite instance

Q: *"Bipartite graph: $N(1)=\{a\}$, $N(2)=\{a\}$, $N(3)=\{a,b\}$. Find a Hall violator or a perfect matching; answer the size of the maximum matching."*

```text
<|0|> given: N(1)={a}, N(2)={a}, N(3)={a,b}
<|1|> goal: max matching
<|2|> gate: S={1,2}: N(S)={a}, |N(S)|=1<2 ✗ hall
<|3|> fact F1: perfect_matching ✗  [hall_gate]
<|4|> wit: 1↦a, 3↦b
<|5|> check: matched {1,3}, 2 unmatched; 2 = 3−(2−1)  [F1]
<|6|> answer: 2
```

(Verified: deficiency of S={1,2} is 1 → max matching = 3−1 = 2; witness attains
it.) Generator samples neighbor lists over ≤4×≤4 with planted deficiency or a
perfect matching (~50/50) — answer = matching size, varies; the deficient subset
appears in the trace as the failing `gate:`.

### 20.7 Ramsey — pigeonhole forcing as the varied family, R(3,3) as edge

Q: *"Edges at one vertex of the complete graph on 9 vertices are 2-colored; the vertex has degree 8. How many incident edges must share a color?"*

```text
<|0|> given: n=9; deg(v)=8; colors=2
<|1|> goal: forced same-color count
<|2|> use: pigeonhole: max color class ≥ ⌈8/2⌉
<|3|> eval: 8=2·4 → ⌈8/2⌉=4
<|4|> check: 3+5, 4+4 → max side ≥4 ✓
<|5|> answer: 4
```

(Verified.) n samples 5–12 → answer ⌈(n−1)/2⌉ varies. R(3,3)=6 with the K5
witness + K6 forcing stays as the ≤15% edge lane (its current trace is the one
prose-heavy but real proof in the stage; compress payloads to
`wit: C5 2-coloring, no mono K3` / `use: pigeonhole(5,2): ≥3 same color` /
`case: any same-color pair among 3 → K3; else K3 in other color`).

### 20.9 partitions (execute the pairing on the instance)

Q: *"Partitions of 8 into distinct parts."*

```text
<|0|> given: N=8; parts distinct
<|1|> goal: #partitions
<|2|> eval: parts → 8; 7+1; 6+2; 5+3; 5+2+1; 4+3+1
<|3|> eval: #=6
<|4|> check: 4+2+1=7 ✗, 6+1+1 repeats ✗
<|5|> answer: 6
```

(Verified by enumeration: 6.) The Euler odd-parts pairing (currently a named
no-op) moves to a companion lane: *"verify Euler's theorem at N=8"* — enumerate
both sides, `check: 6=6 ✓`, answer 6. N stays ≤10 so enumeration fits.

### 20.10 Catalan reflection (execute the reflection)

Q: *"Lattice paths $(0,0)\to(4,4)$ with unit R/U steps never rising above the diagonal."*

```text
<|0|> given: n=4; steps R,U; constraint y≤x
<|1|> goal: #paths
<|2|> route: reflection
<|3|> eval: total=C(8,4)=70
<|4|> rw: bad → reflected-endpoint paths = C(8,3)
<|5|> eval: C(8,3)=56
<|6|> eval: 70−56=14
<|7|> check: C_4=C(8,4)/5=70/5=14 ✓
<|8|> answer: 14
```

(Verified: 70−56=14=Catalan(4).) This is the reflection *executed* — today the
trace only says "reflection principle rejects bad prefix paths".

### 20.11 probabilistic method (a real expectation)

Q: *"Edges of the complete graph on 5 vertices are 2-colored uniformly at random. Compute the expected number of monochromatic triangles and conclude a coloring with at most that many exists."*

```text
<|0|> given: n=5; colors=2, uniform
<|1|> goal: E[#mono K_3]; existence bound
<|2|> eval: #K_3=C(5,3)=10
<|3|> eval: P(mono)=2/2^3=1/4
<|4|> use: linearity: E=10·1/4=2.5
<|5|> gate: min ≤ E → ∃ coloring ≤2
<|6|> check: 10/4=2.5 ✓
<|7|> answer: 2
```

(Verified: C(5,3)=10; P=2·(1/8)=1/4; E=2.5; some coloring has ≤⌊2.5⌋=2.)
n samples 5–7 → answers 2, 5(E=6.25→6?): n=6: C(6,3)=20, E=5 → answer 5; n=7:
C(7,3)=35, E=8.75 → 8. Varies.

### 20.12 extremal proofs (Mantel instead of n−1)

Q: *"Maximum edges in a triangle-free graph on 6 vertices, with an extremal witness."*

```text
<|0|> given: n=6; triangle-free
<|1|> goal: max edges
<|2|> use: mantel: e ≤ ⌊n²/4⌋ = ⌊36/4⌋
<|3|> eval: 36/4=9
<|4|> wit: K_{3,3}: 3·3=9 edges, bipartite → K_3-free
<|5|> check: 9≤9 attained ✓
<|6|> answer: 9
```

(Verified: Mantel ⌊36/4⌋=9; K3,3 achieves it and is triangle-free.) n samples
4–10 → 4,6,9,12,16,20,25. The upper-bound + witness pattern is exactly what the
`_deep_extremal_*` oracle family wants to see.

### 20.13 invariant + coloring (a stated board, a computed imbalance)

Q: *"A 5×6 board loses two cells of the same color. Can dominoes tile the rest? Report the color imbalance."*

```text
<|0|> given: board 5×6; removed 2 cells, same color
<|1|> goal: tileable?; |black−white|
<|2|> eval: cells=30−2=28
<|3|> eval: colors 15/15 → 13/15 or 15/13
<|4|> gap: |black−white|=2
<|5|> gate: each domino covers 1+1 → needs gap 0
<|6|> check: 2≠0 ✗ tiling
<|7|> answer: gap 2, no tiling
```

(Verified: 5×6 checkerboard has 15+15; removing two same-colored leaves
imbalance 2.) Sampled variants: remove opposite colors → gap 0, answer
"gap 0" + (for even boards) tileable — verdict varies with the removal choice;
board dims sampled.

### 20.14 bijection (the map is shown and inverted on an instance)

Q: *"Compositions of 5: count them via the cut-set bijection."*

```text
<|0|> given: N=5; compositions (ordered sums)
<|1|> goal: #compositions
<|2|> route: bijection_to_subsets
<|3|> rw: compositions ↔ gap subsets: #gaps=5−1=4
<|4|> eval: 2^4=16
<|5|> inv: {1,3} → 1+2+2
<|6|> check: 1+2+2=5 ✓
<|7|> answer: 16
```

(Verified: compositions of N = 2^(N−1); {1,3} cuts 1|2 3|4 5 → parts 1,2,2.)
The `inv:` line executes the inverse map on a sampled subset — that's the
"forward and inverse both declared" promise, kept.

### 20.15 multi-lemma assembly (two real counting leaves)

Q: *"Strings of length 4 over $\{a,b\}$ that start with $a$ or end with $b$: assemble the count from IE leaves."*

```text
<|0|> given: Σ={a,b}; len=4; starts a ∨ ends b
<|1|> goal: |A∪B|
<|2|> fact L_A: |A|=2^3=8  [eval]
<|3|> fact L_B: |B|=2^3=8  [eval]
<|4|> fact L_AB: |A∩B|=2^2=4  [eval]
<|5|> use: ie: |A∪B|=8+8−4  [L_A] [L_B] [L_AB]
<|6|> eval: 8+8−4=12
<|7|> check: 12≤2^4=16 ✓
<|8|> answer: 12
```

(Verified: strings starting a: 8; ending b: 8; both: 4; union 12.) Real
dependency structure: three cited leaves consumed by the IE line — this is what
the current fake `graph=chain/fork` decoration pretended to be.

## 4. Lane redesign

- **Die**: `_LEGALITY_PAYLOADS` prose, `signals:` variants, the decorative
  `branch_shape` line (rng-chosen, unstated), `check_overcount:` lines that
  claim un-run brute force.
- **Replace premise**: 20.5 (real bipartite instance), 20.11 (real expectation),
  20.12 (Mantel/Turán-lite), 20.13 (stated board + computed imbalance), 20.15
  (IE assembly). These five currently teach *wrong* or empty mathematics —
  worse than collapsed answers.
- **Execute**: 20.1 (factorial chain + IE variant), 20.4 (both terms),
  20.9/20.10 (enumeration/reflection executed), 20.14 (map + inverse instance).
- **Keep as-is modulo prose**: 20.2/20.3 Burnside ledger (already the model),
  20.6 (add Prüfer decode instance if kept — currently 2n−2 trivia), 20.8
  (stars&bars, add the coefficient-extraction line `[x^7](1−x)^{−3}=C(9,2)=36`,
  verified).
- 20.7 inverts: pigeonhole-forcing becomes the varied core; R(3,3)=6 becomes
  the edge lane.

## 5. Coverage report

- Nothing in 20 does **double counting** (count one incidence set two ways)
  despite two spec entries naming it — a real gap; candidate: handshake /
  incidence-pair counting with answer = the second count.
- No **pigeonhole beyond the trivial** (20.7 redesign adds the ceil form;
  25.10 covers the contradiction form).
- 20.6 is trivia (2n−2). Either execute a Prüfer decode (sequence → tree,
  answer = degree of a queried vertex) or fold into 20.15.
- The stage never *counts* under a group action beyond cycles — necklaces with
  reflections (dihedral) is the natural 20.3 extension and stays within the
  ledger surface.

## 6. Cert-oracle notes

- `combinatorics.py` `_DEEP_DISPATCH "20.x"` (:679–693): per-substage checks —
  each `_deep_*` must be re-read at implementation. Known: `_deep_burnside`
  gates length 8 for 20.2 (:570). Burnside exemplar keeps
  `fixed=[...]/average=` content → likely KEEP-PARSEABLE with payload tweaks;
  the five replaced premises (20.5/11/12/13/15) are **ORACLE-UPDATE** by
  definition (the old checks certify the fake math).
- The extremal checks `_deep_extremal_*` are substage-gated (`"15.18"/"20.12"`
  per TRACES.md A.10 item 6); Mantel redesign keeps an upper-bound+witness
  surface — extend the check to recompute ⌊n²/4⌋ and the witness edge count.
- 20.15's IE assembly: `proof_graph` requires claim/lemma/depends_on long form
  today; the compressed `fact [eval]` form needs the same parser extension
  proposed in family_19 §6.
