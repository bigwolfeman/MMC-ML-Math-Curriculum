# Family: stage-15 combinatorics strategy — stages 15.1–15.9 (combinatorics/strategy.py)

## Family map

- File: `src/olympiad_data/generators/combinatorics/strategy.py` (one class per stage;
  registrations :144, :258, :372, :483, :594, :715, :828, :936, :1077).
- 15.1 complement counting (3 lanes), 15.2 double counting (3), 15.3 bijections (3),
  15.4 recurrence states (3), 15.5 invariants (3), 15.6 extremal principle (3),
  15.7 pigeonhole (3), 15.8 graph interpretation (4), 15.9 inclusion–exclusion (3).
- Questions here are REAL word problems (unlike 15.10–18) — this family is the healthiest
  question surface in band A.

## Diagnosis

1. **`_signal()` dead-rng bug** — strategy.py:53-54:
   ```python
   def _signal(rng, *variants): return _step("signals: " + variants[0], "signals")
   ```
   Same bug class as 13.x `_lane`; all 27 lanes emit their first signals variant, always.
   (deep_strategy.py:47 DOES use `rng.choice` — the two copies drifted. This is exactly the
   util-drift failure the codebase rules warn about.)
2. **Prose skeleton**: `signals:` sentences + `legal_transform:` payload table (:34-46) +
   `model_as:`/`bijection:` prose lines.
3. **Magic jumps**: every big count materializes unshown — `C(20,10)=184,756` (15.3 lattice),
   `T(30)=1,346,269` (15.4 tilings DP never unrolled), `p(n,k)` partition DP (15.3), `!n`
   (15.1), `n!` up to 3,628,800. The check lines restate the count.
4. **Near-constant lanes**: 15.2 `expected_fixed_points` answers 1 (or 0 iff n=0);
   15.7 `duplicate_residue` answer is the constant string "two share a residue";
   15.7 `ramsey_r3_3_party` constant ("three mutual acquaintances or three mutual strangers").
5. **Magnitudes**: pools to 1,000 → factorial/Turán answers with 6–7 digits.

## Exemplar traces (new grammar; arithmetic machine-verified)

### 15.1 complement counting

Q: `How many integers from 1 to 90 are not divisible by 4?`

```text
<|0|> given: 1..90, exclude multiples of 4
<|1|> goal: count non-multiples
<|2|> eval: ⌊90/4⌋ = 22
<|3|> eval: 90−22 = 68
<|4|> check: 22·4 = 88 ≤ 90 < 92 = 23·4 ✓
<|5|> answer: 68
```

Q: `5 people stand in a line. In how many orders are Alice and Bob not adjacent?`
(n ≤ 7 so factorials stay ≤ 4 digits)

```text
<|0|> given: 5 people, A,B not adjacent
<|1|> goal: count lineups
<|2|> eval: total = 5! = 120
<|3|> eval: bad: block(AB)·2 = 4!·2 = 24·2 = 48
<|4|> eval: 120−48 = 72
<|5|> check: 72+48 = 120 ✓
<|6|> answer: 72
```

### 15.2 double counting — the constant expectation lane is REPLACED by incidence counting

Q: `A simple graph has 10 vertices, each of degree 3. How many edges are there?`

```text
<|0|> given: simple graph, 10 vertices, all degree 3
<|1|> goal: edges
<|2|> gate: 3 ≤ 10−1 ✓; 10·3 = 30 even ✓
<|3|> use: handshake: Σdeg = 2E → 30 = 2E
<|4|> eval: E = 30/2 = 15
<|5|> check: 2·15 = 30 = 10·3 ✓
<|6|> answer: 15
```

Lane: new lane replacing `expected_fixed_points`.
Q: `6 committees each have 4 members; every person serves on exactly 3 committees. How many people are there?`

```text
<|0|> given: 6 committees × 4 members; each person in 3 committees
<|1|> goal: # people
<|2|> use: double_count(memberships): 6·4 = p·3
<|3|> eval: 24 = 3p → p = 24/3 = 8
<|4|> check: 8·3 = 24 = 6·4 ✓
<|5|> answer: 8
```

(This is double counting doing actual work — count memberships two ways, solve. Sample
committee/member/rate triples with divisibility built in; non-divisible reject stratum ≤15%
answers `impossible` with the gate shown.)

### 15.3 bijections

Q: `A set has 6 elements. How many of its subsets include element 1?`

```text
<|0|> given: set of 6 elements, subsets containing element 1
<|1|> goal: count
<|2|> use: bij: S ↦ S∖{1}, inverse T ↦ T∪{1}
<|3|> eval: free elements = 6−1 = 5 → 2⁵ = 32
<|4|> check: 2⁶/2 = 64/2 = 32 ✓
<|5|> answer: 32
```

Q: `Count monotone lattice paths from (0,0) to (3,2).`

```text
<|0|> given: paths (0,0)→(3,2), steps R,U
<|1|> goal: count paths
<|2|> use: bij: path ↦ R-position set in 5 slots
<|3|> eval: C(5,3) = 5·4·3/(3·2·1) = 60/6 = 10
<|4|> check: C(5,2) = 10 ✓ (choose U instead)
<|5|> answer: 10
```

(Binomials computed with visible factorials; right+up ≤ 10 keeps C ≤ 4 digits. The
`partition_conjugation` lane's DP answer is unverifiable in-trace — restrict to n ≤ 8 where
the check line can enumerate: `check: p(5, ≤2) = {5, 4+1, 3+2} = 3 ✓`.)

### 15.4 recurrence states — DP UNROLLED

Q: `How many ways can a 1×6 board be tiled by 1×1 squares and 1×2 dominoes?`

```text
<|0|> given: 1×6 board, tiles 1×1, 1×2
<|1|> goal: T(6)
<|2|> rw: T(k) = T(k−1)+T(k−2), T(0)=1, T(1)=1
<|3|> eval: T(2)=2, T(3)=3, T(4)=5
<|4|> eval: T(5)=8, T(6)=13
<|5|> check: T(6) = T(5)+T(4) = 8+5 = 13 ✓
<|6|> answer: 13
```

(n ≤ 10. The n=20/30 samples were pure magic-jump memorization fodder. Catalan lane moves to
15.13's redesign; two-coin lane keeps its `b∈[0,⌊n/2⌋] → ⌊n/2⌋+1` forced-count with the
floor shown.)

### 15.5 invariants (verdict lanes kept, both verdicts sampled ~50/50, data shown)

Q: `A checkerboard region has 14 black and 12 white squares. Can dominoes tile it?`

```text
<|0|> given: region: 14 black, 12 white; domino covers 1 black + 1 white
<|1|> goal: tileable?
<|2|> rw: invariant: covered black − covered white = 0
<|3|> eval: 14−12 = 2 ≠ 0
<|4|> qed: 2≠0 → no tiling
<|5|> answer: not possible
```

Q: `Starting at 7, each move changes the number by +2 or −2. Is 15 reachable?`

```text
<|0|> given: start 7, moves ±2, target 15
<|1|> goal: reachable?
<|2|> rw: invariant: x mod 2; 7→1, 15→1
<|3|> eval: 15−7 = 8; 8/2 = 4 moves
<|4|> check: 7+4·2 = 15 ✓
<|5|> answer: reachable
```

(Reachable branch now exhibits the WITNESS move count — mirrors the 12.15 redesign; blocked
branch runs the parity qed. Note 12.15/15.5 overlap: 12.15 answers the move count, 15.5
answers the verdict with witness/obstruction — keep both only if 12.15 stays small-weight.)

### 15.6 extremal principle

Q: `What is the maximum number of edges in a triangle-free simple graph on 9 vertices?`

```text
<|0|> given: 9 vertices, triangle-free simple graph
<|1|> goal: max edges
<|2|> use: mantel(9): E ≤ ⌊9²/4⌋
<|3|> eval: 81/4 = 20.25 → ⌊81/4⌋ = 20
<|4|> wit: K(4,5): 4·5 = 20 edges, bipartite → triangle-free
<|5|> check: 4+5 = 9 ✓; 20 attained ✓
<|6|> answer: 20
```

(The `wit:` line is the extremal-principle content — bound + attaining construction. Same
shape for `minimize_max_box_load` (⌈items/boxes⌉ + balanced witness) and
`max_edges_bounded_degree` (⌊nd/2⌋ + near-regular witness). n ≤ 24.)

### 15.7 pigeonhole

Q: `25 objects are placed into 6 boxes. What is the largest load some box is guaranteed to have?`

```text
<|0|> given: 25 objects, 6 boxes
<|1|> goal: guaranteed max-box load
<|2|> rw: all boxes ≤ 4 → total ≤ 6·4 = 24 < 25 ✗
<|3|> eval: ⌈25/6⌉ = 5
<|4|> wit: loads (5,4,4,4,4,4), sum = 25 → tight
<|5|> check: 24 < 25 ≤ 30 = 6·5 ✓
<|6|> answer: 5
```

Lane: duplicate-residue lane REDESIGNED — answer becomes the computed threshold.
Q: `How many integers must you pick to guarantee two share a remainder mod 9?`

```text
<|0|> given: residue classes mod 9
<|1|> goal: min # integers forcing a duplicate
<|2|> rw: 9 classes = 9 boxes
<|3|> eval: 9+1 = 10
<|4|> wit: {0,1,…,8} → 9 distinct residues, no duplicate
<|5|> check: 10 objects, 9 boxes → ⌈10/9⌉ = 2 ✓
<|6|> answer: 10
```

(The `ramsey_r3_3_party` constant lane DIES here — stage 20.7 owns R(3,3) with the full
witness/forcing structure; keeping a constant-answer copy in 15.7 is pure label noise.)

### 15.8 graph interpretation

Q: `In a round-robin tournament with 10 players, how many games are played?`

```text
<|0|> given: 10 players, each pair plays once
<|1|> goal: # games
<|2|> use: model: games = edges(K₁₀) = C(10,2)
<|3|> eval: 10·9/2 = 90/2 = 45
<|4|> check: Σdeg = 10·9 = 90 = 2·45 ✓
<|5|> answer: 45
```

Q: `How many proper colorings does a tree with 5 vertices have using 4 colors?`

```text
<|0|> given: tree, 5 vertices, 4 colors
<|1|> goal: proper colorings
<|2|> rw: root: 4 choices; each of 4 edges: 3 choices below
<|3|> eval: 4·3⁴ = 4·81 = 324
<|4|> check: 2-vertex tree: 4·3 = 12 ordered ≠-pairs ✓
<|5|> answer: 324
```

### 15.9 inclusion–exclusion (divisor sets sampled, not fixed {2,3,5}; complement check)

Q: `How many integers from 1 to 60 are divisible by 2, 3, or 5?`

```text
<|0|> given: 1..60, divisors {2,3,5}
<|1|> goal: |A∪B∪C|
<|2|> eval: singles: 30+20+12 = 62
<|3|> eval: pairs: ⌊60/6⌋+⌊60/10⌋+⌊60/15⌋ = 10+6+4 = 20
<|4|> eval: triple: ⌊60/30⌋ = 2
<|5|> eval: 62−20+2 = 44
<|6|> check: coprime count = 60·(1/2)(2/3)(4/5) = 16; 60−16 = 44 ✓
<|7|> answer: 44
```

(The complement check is an independent second computation; only valid when lcm ∣ n — sample
n as a multiple of 30-style lcm for the check stratum, plain IE check otherwise. Divisor
triples sampled from {2,3,5},{2,3,7},{3,4,5},… — the fixed (2,3,5) was a hidden constant.)

## Lane redesign

- DIES: 15.2 `expected_fixed_points` (constant 1 → replaced by incidence lane above);
  15.7 `ramsey_r3_3_party` (constant; owned by 20.7); 15.7 `duplicate_residue` verdict form
  (rebuilt as computed threshold).
- All `signals:`/`legal_transform:`/`model_as:` skeleton lines die.
- Fix `_signal` dead-rng (or delete with the skeleton).
- Magnitude caps: permutation lanes n ≤ 7, binomial lanes ≤ C(12,·), n ≤ 120 for divisor
  counting, tilings n ≤ 10.

## Coverage report

- MISSING band-wide: multiplication-principle / basic ordered-choice counting is assumed but
  never taught in 15.x (first factorials appear inside complement counting). If earlier
  stages don't cover P(n,k)/C(n,k) mechanics, a 15.0-style substage is needed — the 15.3
  binomial evaluation line is doing remedial work.
- 15.4's `catalan_parenthesizations` duplicates 15.13; keep it OUT of 15.4 (state-selection
  content there is tilings + coin partitions).
- 15.5 vs 12.15 overlap noted above (verdict vs move count) — fine if 12.15 stays light.
- The `partition_conjugation` lane is the only place partitions appear before 20.9 — keep,
  but n ≤ 8 with enumerated check.

## Cert-oracle notes

Oracle: `oracles/combinatorics.py`. Verdict lanes are problem_type-keyed at :224-258
(`domino_coloring_obstruction`, `parity_reachability`, `duplicate_residue`,
`ramsey_r3_3_party`) with real recomputation and C2 only if a decision leaf exists; numeric
lanes (`_rook_forbidden_diagonal` :480 etc.) parse `given:` fields like
`forbidden_diagonal_cells=`.

- Given-line field format changes (`given: 1..90, exclude multiples of 4` instead of
  `given: n=90, divisor=4`) → **ORACLE-UPDATE** across the family: checkers should parse the
  QUESTION (which now states all data) rather than trace-given key=value pairs — that also
  upgrades them from trusting the trace to independent verification.
- `duplicate_residue` expected changes from verdict-string to m+1 → **ORACLE-UPDATE**.
- New 15.2 incidence lane and 15.7 threshold lane need NEW checkers (trivial arithmetic).
- No NEW-OP registrations required (given/goal/eval/use/rw/gate/wit/qed/check/answer).
