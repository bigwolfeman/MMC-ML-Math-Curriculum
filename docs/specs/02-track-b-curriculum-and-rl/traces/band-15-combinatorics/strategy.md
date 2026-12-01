# Trace family: combinatorics.strategy

Status: migrated to [STYLE.md](../STYLE.md) v2.1 (2026-09-26, W2A; v2 by G3); the lint result is in §11.

Op lanes: migrated (Spec 03 T-605, W-CP, 2026-10-01). Twelve of the thirteen Python lane blocks are op
lanes (STYLE §8.5) over the counting ops of `tool_records/ops/arith.py` and `ops/counting.py`
(`pigeonhole_load`, `pigeonhole_force`); 15.7 `duplicate_residue` stays a raw lane with `why-raw:`.
Every `wording:`, `exclude:` and `degenerate:` line of the template lanes is kept.
Lint after the migration (W-CP, the four band-15 files with bands 20 and 31):
SUMMARY PASS, 0 violations; the run is quoted in `../band-31-probability/probability-stats.md` §10.

Lean op lanes: migrated (Spec 03 T-608, W-VD, 2026-10-01). Twenty-six of the twenty-eight Lean lane
blocks are op lanes over `tool_records/ops/lean_counting.py`. Two keep their templates: 15.8
`tree_colorings` (lean-recipes.md F-8 kept: the question counts the proper colorings of any tree; a
statement over every tree needs a leaf-removal induction that Mathlib does not state, and a statement
over one tree states less than the question) and the `beside` lane 15.5 `domino_coloring_obstruction`
(§8 B-1: the question gives no region, so no op can read one). Each op writes the template lane's
statement and proof, except F-8 (15.8 `perfect_matchings` counts the permutations of cycle type
2^(n/2), `Equiv.Perm.card_of_cycleType`) and F-11 (15.5 `checker_jump_color` writes `≠`). 15.9
`rook_forbidden_diagonal` counts the placements too (F-8 fixed by W-15, maintainer 2026-10-05): `decide` over
`Equiv.Perm (Fin n)`, which takes 6.7-21.8 s of kernel time at n = 7 on the 3070 (3.7 s or less for
n ≤ 6). Its lane block raises its own L52 budget (`kernel-budget:`, allowed for this lane only), and the
kernel-verdict cache (`lean_batch.VerdictCache`) checks each of its 28 distinct statements once. The 15.5
verdict ops decide the label from the question and need W-LA's verdict routing in `ops/lean.py`.
Lint after the Lean migration (W-VD, 2026-10-02, HEAD 4a5ff38 plus W-LA's verdict routing; the four band-15
files with the five band-24-27 files): SUMMARY PASS (v2 rules), admissible records 326 (lean 269/269),
controls 24/24, violations 0.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Pilot author: Design-08-combinatorics (2026-09-25). Standardized by: Std-15 (v1), G3 (v2, 2026-09-26). Measured at `3aecfb7` plus the working tree, SmolLM2-135M tokenizer, Lean on the 3070 (`/mnt/bigdata/olympiad/lean`).

A **trace family** is a set of substages whose tool record has the same shape up
to parameters (digit counts, value ranges). One family, one file.

This module is one family in the DSL sense (one generator file, one trace
grammar). In Lean it is 28 lanes, and each lane (`problem_type`) has its own
statement template. The templates fall into six statement classes (§9 F-1). The
file keeps all nine substages because the classes cut across substages.

Result of the v2 migration: 27 of 28 lanes are `record`, and 1
(`domino_coloring_obstruction`) is `beside`, with two design exemplars of its
corrected sibling. Of the 27, 24 state what the question counts (directly, or
through a fixed encoding named in §6), and 3 state the DSL's closed formula over
the question literals (an arithmetic shadow, which STYLE.md Appendix A.2
proof-machinery C-14 admits in bands 9-30 with the shadow named in the coverage
row). Every value lane has a kernel-checked uniqueness theorem `u` (STYLE.md
§5.4); for the four forced-value lanes `u` also proves that some structure meets
the hypotheses, which v1 checked only in Python.

## 1. Substages covered

Generator module: `src/olympiad_data/generators/combinatorics/strategy.py`. Each
substage draws one of its lanes uniformly at random.

| id | name | generator (registry name) | lanes (`problem_type`) | how it differs from the others |
|---|---|---|---|---|
| 15.1 | complement counting | `complement_counting_15_1` | `not_divisible_count`, `at_least_one_fixed_point`, `named_people_not_adjacent` | count = total − bad |
| 15.2 | double counting | `double_counting_15_2` | `regular_graph_edges`, `tree_degree_sum`, `committee_incidence` | a value forced by a two-way count |
| 15.3 | bijection | `bijection_strategy_15_3` | `subsets_containing_marked_element`, `lattice_paths`, `partition_conjugation` | count through a bijection |
| 15.4 | recurrence state | `recurrence_state_15_4` | `monomer_domino_tilings`, `compositions_1_2_3`, `generating_function_two_coin_partitions` | count through a recurrence or a GF |
| 15.5 | invariants | `invariant_strategy_15_5` | `parity_reachability`, `domino_coloring_obstruction`, `checker_jump_color` | verdict answers (labels) |
| 15.6 | extremal principle | `extremal_principle_15_6` | `minimize_max_box_load`, `turan_triangle_free_edges`, `max_edges_bounded_degree` | a min or max over configurations |
| 15.7 | pigeonhole | `pigeonhole_15_7` | `some_box_at_least`, `duplicate_residue`, `force_box_at_least_k` | a guaranteed value or a forcing threshold |
| 15.8 | graph interpretation | `graph_interpretation_15_8` | `complete_graph_edges`, `tree_edges`, `tree_colorings`, `perfect_matchings` | a count read as a graph quantity |
| 15.9 | inclusion-exclusion | `inclusion_exclusion_audit_15_9` | `three_divisibility_sets`, `derangements_inclusion_exclusion`, `rook_forbidden_diagonal` | alternating sums |

No substage of the module goes to another family. Lane ids L01-L28 run in module
order (the pilot's numbering) and are used in §2, §5, §6 and §9.

Coverage (every lane of the module over seeds 1-400). No two lanes share a
question template, so no template group mixes a `record` lane with a `none` or
`beside` lane (STYLE.md §6.1, REVIEW-1 M-9): `domino_coloring_obstruction` has
three templates of its own.

```coverage
module: combinatorics/strategy.py
stage | lane | tool | status | note
15.1 | not_divisible_count | lean | record | excluded: template 3 "integers at most n" (§8 B-2); degenerate: n < d, where the answer is n (§8 B-10)
15.1 | not_divisible_count | python | record | W2-B4: `n - n // d` (STYLE.md §6.1 v2.4 R-C); same exclude/degenerate as the Lean lane
15.1 | at_least_one_fixed_point | lean | record | degenerate: n < 2 (§8 B-10)
15.1 | at_least_one_fixed_point | python | record | W2-B4: `n! - D_n` via `sympy.subfactorial`; same degenerate as the Lean lane
15.1 | named_people_not_adjacent | lean | record | degenerate: n < 3, answer 0 (§8 B-10); kernel time at n = 7 is the family's largest (§5.1); excluded: n > 7, `decide` over n! permutations exceeds the kernel budget (§8 B-13)
15.1 | named_people_not_adjacent | python | record | W2-B4: `n! - 2·(n-1)!`; same degenerate as the Lean lane; admits the n > 7 draws the Lean lane excludes (§8 B-13)
15.2 | regular_graph_edges | lean | beside | half drop, maintainer ruling 2026-09-27 (REVIEW-2 M-14): 77/149 draws had degree 0 or 2, where the answer is 0 or the printed vertex count; the corrected sibling is 15.20 in regular-graph-handshake.md (§8 B-10)
15.2 | tree_degree_sum | lean | record | forced-value form, `u` takes a spanning tree (§6); degenerate: v < 3 (§8 B-10)
15.2 | committee_incidence | lean | record | forced-value form, `u` builds the incidence (§6); degenerate: 60/120, r = m or r = c, where the answer is a given (§8 B-10)
15.3 | subsets_containing_marked_element | lean | record | degenerate: n < 3 (§8 B-10); excluded: n > 14, `decide` over 2^n subsets exceeds the kernel budget (§8 B-13)
15.3 | subsets_containing_marked_element | python | record | W2-B4: `2^(n-1)`; same degenerate as the Lean lane; admits the n > 14 draws the Lean lane excludes (§8 B-13)
15.3 | lattice_paths | lean | record | encoded: step sequences Fin (r + u) → Bool (§6); degenerate: r = 0 or u = 0 (§8 B-10)
15.3 | lattice_paths | python | record | W2-B4: `math.comb(r+u, r)`; same wording/degenerate as the Lean lane
15.3 | partition_conjugation | lean | record | encoded: antitone Fin m → Fin (n + 1) (§6); degenerate: n = 1 or m = 1 (§8 B-10)
15.4 | monomer_domino_tilings | lean | record | encoded: the set of tile boundaries (§6); degenerate: board length 0 or 1 (§8 B-10); excluded: board length > 11, `decide` over 2^(n+1) cut sets exceeds the kernel budget (§8 B-13)
15.4 | monomer_domino_tilings | python | record | W2-B4: `sympy.fibonacci(n+1)`; same degenerate as the Lean lane; admits the length > 11 draws the Lean lane excludes (§8 B-13); `wording: 1 2` exempts the fixed "1×" board prefix and the "1×2" domino size, neither a real parameter
15.4 | compositions_1_2_3 | lean | record | encoded: the set of partial sums (§6); degenerate: n < 2 (§8 B-10)
15.4 | generating_function_two_coin_partitions | lean | record | degenerate: n < 2 (§8 B-10)
15.5 | parity_reachability | lean | record | verdict table P / ¬ P; degenerate: target = start (§8 B-10)
15.5 | domino_coloring_obstruction | lean | beside | §8 B-1: the old question gives two colour counts and no region, and its answer `possible` is wrong in general; the sibling states the region. over 512: the `not possible` exemplar is 1,003 tokens, because the colour-count proof needs the two per-domino colour facts, the two region counts and the disjoint-union count, and no Mathlib lemma states the domino colouring argument
15.5 | checker_jump_color | lean | record | verdict table P / ¬ P; the colour of (x, y) is (x + y) % 2 by definition; degenerate: the same square twice (§8 B-10)
15.6 | minimize_max_box_load | lean | record | degenerate: 0 objects or 1 box (§8 B-10)
15.6 | turan_triangle_free_edges | lean | record | degenerate: n < 3 (§8 B-10)
15.6 | max_edges_bounded_degree | lean | record | witness: the circulant of §9 F-6; degenerate: d = 0 or v < 3 (§8 B-10)
15.7 | some_box_at_least | lean | record | degenerate: 0 objects or 1 box (§8 B-10)
15.7 | some_box_at_least | python | record | W2-B4: `(N + b - 1) // b`; same degenerate as the Lean lane
15.7 | duplicate_residue | lean | record | IsLeast over the forcing counts (§9 F-1)
15.7 | duplicate_residue | python | record | W2-B4: `m + 1`; no degenerate (matches the Lean lane)
15.7 | force_box_at_least_k | lean | record | IsLeast over the forcing counts (§9 F-1); degenerate: 1 box, where the answer is k (§8 B-10)
15.7 | force_box_at_least_k | python | record | W2-B4: `b·(k-1) + 1`; same degenerate as the Lean lane
15.8 | complete_graph_edges | lean | record | degenerate: n < 3 (§8 B-10)
15.8 | complete_graph_edges | python | record | W2-B4: `math.comb(n, 2)`; same degenerate as the Lean lane
15.8 | tree_edges | lean | record | forced-value form, `u` takes a spanning tree (§6); degenerate: v < 3 (§8 B-10)
15.8 | tree_colorings | lean | record | arithmetic shadow: the DSL formula c·(c−1)^(v−1) (§2); degenerate: 1 vertex or at most 2 colours (§8 B-10)
15.8 | perfect_matchings | lean | record | arithmetic shadow: the DSL formula v!/(2^(v/2)·(v/2)!) (§2); degenerate: 2 points (§8 B-10)
15.8 | perfect_matchings | python | record | W2-B4: `v!/(2^(v/2)·(v/2)!)`; same degenerate as the Lean lane
15.9 | three_divisibility_sets | lean | record | degenerate: the empty range 1 to 0 (§8 B-10)
15.9 | three_divisibility_sets | python | record | W2-B4: pairwise-coprime IE sum over the divisor triple; `wording: 1` exempts the fixed lower bound "1" (the triples in `_COPRIME_TRIPLES` never include 1, so no real divisor is exempted); same degenerate as the Lean lane
15.9 | derangements_inclusion_exclusion | lean | record | degenerate: n < 2 (§8 B-10)
15.9 | derangements_inclusion_exclusion | python | record | W2-B4: `sympy.subfactorial(n)`; same degenerate as the Lean lane
15.9 | rook_forbidden_diagonal | lean | record | the count over `Equiv.Perm (Fin n)` (F-8 fixed, W-15): up to 21.8 s of kernel time at n = 7, under the lane's own `kernel-budget:` (§2); degenerate: no forbidden cell (§8 B-10)
```

W2-B4 (2026-09-29) added a `tool: python` lane beside 13 of the module's 27 Lean
lanes, per STYLE.md §6.1 v2.4 R-C (bands 15, 16, 20, 23, 31, 35 may carry
Python beside Lean). Each Python lane repeats the Lean lane's `wording:`,
`exclude:` and `degenerate:` lines verbatim (and, before the T-605 op-lane
migration, its `bind:` lines), so a draw is admitted or excluded the same way
regardless of which tool the draw-key hash selects (STYLE.md §8.4.3
`DrawKey`). The 14 lanes left Lean-only either have no closed
form Python can state without a loop Mathlib avoids by a structural lemma
(`compositions_1_2_3`, `generating_function_two_coin_partitions`,
`tree_edges`, `tree_colorings`, `rook_forbidden_diagonal`,
`partition_conjugation`), are verdict/beside lanes outside the value-lane
scope of this pass (`parity_reachability`, `domino_coloring_obstruction`,
`checker_jump_color`, `regular_graph_edges`), or are extremal lanes not part
of B4's counting/probability bucket brief (`minimize_max_box_load`,
`turan_triangle_free_edges`, `max_edges_bounded_degree`, `tree_degree_sum`,
`committee_incidence`).

## 2. Tool

`lean`, with 13 lanes carrying a `python` lane beside it as of W2-B4
(2026-09-29). Band 15 is inside bands 9-30, where STYLE.md §6.1 fixes Lean as
the required tool, and v2.4 R-C names band 15 (with 16, 20, 23, 31, 35) as
allowed to add Python beside it for a value lane with a closed form Python
can state directly. A lane Lean cannot state faithfully gets no tool variant
at all.

| lane | id | statement class (§9 F-1) | form | canonical proof |
|---|---|---|---|---|
| `not_divisible_count` | L01 | count | faithful | `decide +kernel` |
| `at_least_one_fixed_point` | L02 | count | faithful | Mathlib derangement count + complement |
| `named_people_not_adjacent` | L03 | count | faithful | `decide +kernel` |
| `regular_graph_edges` | L04 | forced value | faithful | handshake lemma + `omega` |
| `tree_degree_sum` | L05 | forced value | faithful | tree edge count + handshake |
| `committee_incidence` | L06 | forced value | faithful | fiberwise double count + `omega` |
| `subsets_containing_marked_element` | L07 | count | faithful | `decide +kernel` |
| `lattice_paths` | L08 | count | encoded | `decide +kernel` |
| `partition_conjugation` | L09 | count | encoded | `decide +kernel` |
| `monomer_domino_tilings` | L10 | count | encoded | `decide +kernel` |
| `compositions_1_2_3` | L11 | count | encoded | `decide +kernel` |
| `generating_function_two_coin_partitions` | L12 | count (`Set.ncard`) | faithful | explicit bijection with `Finset.range` |
| `parity_reachability` | L13 | verdict (table P / ¬ P) | faithful | invariant induction (neg) or `Int.induction_on` chain (pos) |
| `domino_coloring_obstruction` | L14 | verdict (beside only) | faithful for the sibling's explicit region | canonical tiling (pos) or colour count (neg); §8 B-1 |
| `checker_jump_color` | L15 | verdict (table P / ¬ P) | faithful by definition | `decide +kernel` |
| `minimize_max_box_load` | L16 | extremal (`IsLeast`) | faithful | balanced fill `(N + i) / b` + sum bound |
| `turan_triangle_free_edges` | L17 | extremal (`extremalNumber`) | faithful | Mathlib Turán theorem |
| `max_edges_bounded_degree` | L18 | extremal (`IsGreatest`) | faithful | circulant witness + handshake |
| `some_box_at_least` | L19 | guaranteed (`IsGreatest`) | faithful | sum bound + balanced fill `(N + i) / b` |
| `duplicate_residue` | L20 | threshold (`IsLeast`) | faithful | Mathlib pigeonhole + identity map on every smaller count |
| `force_box_at_least_k` | L21 | threshold (`IsLeast`) | faithful | sum bound + capped fill on every smaller count |
| `complete_graph_edges` | L22 | count | faithful | `card_edgeFinset_top_eq_card_choose_two` |
| `tree_edges` | L23 | forced value | faithful | tree edge count |
| `tree_colorings` | L24 | closed form | arithmetic shadow | `decide +kernel` |
| `perfect_matchings` | L25 | closed form | arithmetic shadow | `decide +kernel` |
| `three_divisibility_sets` | L26 | count | faithful | `decide +kernel` |
| `derangements_inclusion_exclusion` | L27 | count | faithful | Mathlib derangement count |
| `rook_forbidden_diagonal` | L28 | count | faithful (W-15) | `decide +kernel` over `Equiv.Perm (Fin n)` |

"Encoded" means the statement counts a fixed Mathlib-free encoding of the object
(a Bool sequence for a path, a set of partial sums for a composition), because
Mathlib's own type does not reduce in the kernel (`Composition n` and
`Nat.Partition n` are stuck, pilot measurement). The encoding is one per lane
and is stated in §6; it is not a free choice.

Why each closed-form lane cannot state the count:

- `tree_colorings`: the question quantifies over every tree on v vertices.
  Mathlib has no chromatic polynomial of trees, and a brute force over all trees
  is infeasible. A statement for one tree (a path) states less than the question
  asks.
- `perfect_matchings`: the natural encodings (fixed-point-free involutions of
  `Fin 10`, perfect matchings as subgraphs) enumerate 3.6 million objects or
  more at the generator's 10 vertices.
- `rook_forbidden_diagonal` (counts since W-15, 2026-10-05): the count over
  `Equiv.Perm (Fin n)` with the first f diagonal cells forbidden. Mathlib has
  no partial-derangement count, so `decide` enumerates the n! permutations:
  kernel time 6.7 s (f = 1) to 19.6 s (f = 7) at n = 7 with two checks at
  once on the 3070, 21.8 s with four at once, 3.7 s or less for n ≤ 6. maintainer
  ruled the honest count with a kernel-verdict cache (each of the 28 distinct
  statements is checked once) and a budget raise for this lane only, no cap on
  n. `List.permutations'` would reduce faster (about 5.6 s, pilot), but it
  gives the family a second encoding of "permutation" beside the `Equiv.Perm`
  of L02, L03 and L27.

Superseded from the pilot: L11 `compositions_1_2_3` was a closed form through a
local `def c` (pilot Q-1). STYLE.md §5.1 allows one declaration per body, so the
`def` is gone. L11 now counts sets of partial sums (§6), which the kernel checks
in 3.2 s at n = 10. L10 moves to the same encoding so that "a sequence of parts
summing to n" has one encoding in the family (§9 F-4). The pilot's probe
concern (one unworkable lane removes a generator) is void: STYLE.md §6.1 probes
per lane.

## 3. Current DSL record

From `./.venv/bin/python scripts/trace_design/sample_stage.py <id> --seeds <s> --payload`,
verbatim, as the pilot captured them at difficulty 1.0. Every record printed
`--- cert_payload: None`. One full record per substage:

`15.1` seed 11:

```text
===== seed 11  tokens 165  answer '3,186'
How many arrangements of 7 labelled hats return at least one hat to its owner?
<|S|>
<|0|> given: perm of 7, ≥1 fixed point
<|1|> goal: count perms
<|2|> route: complement
<|3|> eval: total = 7! = 5,040
<|4|> eval: D_7 = Σₖ(−1)ᵏ·7!/k! = 1,854
<|5|> eval: 5,040 − 1,854 = 3,186
<|6|> check: 3,186 + 1,854 = 5,040 ✓
<|7|> answer: 3,186
<|/S|>
<|A|>
3,186
<|/A|>
```

`15.2` seed 8:

```text
===== seed 8  tokens 143  answer '12'
A simple graph has 8 vertices, each of degree 3. How many edges are there?
<|S|>
<|0|> given: simple graph, 8 vertices, degree 3
<|1|> goal: count edges
<|2|> gate: 3 ≤ 8−1 ✓; 8·3 = 24 even ✓
<|3|> use: handshake: Σdeg = 2E → 24 = 2E
<|4|> eval: E = 24/2 = 12
<|5|> check: 2·12 = 24 = 8·3 ✓
<|6|> answer: 12
<|/S|>
<|A|>
12
<|/A|>
```

`15.3` seed 16:

```text
===== seed 16  tokens 194  answer '210'
How many monotone lattice paths go from (0,0) to (4,6) using unit right and up steps?
<|S|>
<|0|> given: paths (0,0)→(4,6), steps R,U
<|1|> goal: count paths
<|2|> use: bij: path → R-slots among 10 steps
<|3|> eval: C(10,4) = 10·9·8·7/(1·2·3·4) = 5,040/24 = 210
<|4|> check: choose U instead: 10·9·8·7·6·5/(1·2·3·4·5·6) = 151,200/720 = 210 = 210 ✓
<|5|> answer: 210
<|/S|>
<|A|>
210
<|/A|>
```

`15.4` seed 9:

```text
===== seed 9  tokens 194  answer '149'
Count the ordered ways to write 9 using ordered parts equal to 1, 2, or 3.
<|S|>
<|0|> given: compositions of 9, parts 1,2,3
<|1|> goal: C(9)
<|2|> route: recurrence
<|3|> rw: C(k) = C(k−1)+C(k−2)+C(k−3), C(0)=1, C(1)=1, C(2)=2
<|4|> eval: C(3)=4; C(4)=7; C(5)=13; C(6)=24; C(7)=44; C(8)=81; C(9)=149
<|5|> check: C(9) = 81+44+24 = 149 ✓
<|6|> answer: 149
<|/S|>
<|A|>
149
<|/A|>
```

`15.5` seed 1:

```text
===== seed 1  tokens 141  answer 'not reachable'
A token starts at 99 and changes by ±2 each move. Can it land on 0?
<|S|>
<|0|> given: start 99, moves ±2, target 0
<|1|> goal: reachable?
<|2|> route: parity_invariant
<|3|> inv: x \bmod 2 preserved; Δ ∈ {+2,−2} → Δ even
<|4|> eval: 99 \bmod 2 = 1; 0 \bmod 2 = 0
<|5|> check: 1 ≠ 0 → not reachable ✓
<|6|> answer: not reachable
<|/S|>
<|A|>
not reachable
<|/A|>
```

`15.6` seed 2:

```text
===== seed 2  tokens 130  answer '13'
Placing 38 objects into 3 boxes, what is the minimum achievable maximum occupancy?
<|S|>
<|0|> given: 38 objects, 3 boxes
<|1|> goal: min max load
<|2|> route: extremal
<|3|> rw: max load ≥ ⌈38/3⌉
<|4|> eval: ⌈38/3⌉ = 13
<|5|> wit: balanced fill → max = 13
<|6|> check: 3·13 = 39 ≥ 38 ✓
<|7|> answer: 13
<|/S|>
<|A|>
13
<|/A|>
```

`15.7` seed 24:

```text
===== seed 24  tokens 148  answer '46'
With 9 boxes, how many objects force some box to hold at least 6?
<|S|>
<|0|> given: 9 boxes, force ≥ 6 in one
<|1|> goal: min # objects
<|2|> route: pigeonhole
<|3|> rw: each box ≤ 6−1 → total ≤ 9·(6−1) = 45
<|4|> eval: 45 + 1 = 46
<|5|> wit: 9×(6−1) = 45 filled, all < 6
<|6|> check: 46 = 45+1 → some box ≥ 6 ✓
<|7|> answer: 46
<|/S|>
<|A|>
46
<|/A|>
```

`15.8` seed 27:

```text
===== seed 27  tokens 124  answer '945'
Count the ways to split 10 labelled points into unordered pairs.
<|S|>
<|0|> given: 10 vertices, split into pairs
<|1|> goal: # perfect matchings
<|2|> use: quotient: M = 10!/(2^5·5!)
<|3|> eval: 3,628,800/3,840 = 945
<|4|> check: (10−1)!! = 945 = 945 ✓
<|5|> answer: 945
<|/S|>
<|A|>
945
<|/A|>
```

`15.9` seed 30:

```text
===== seed 30  tokens 151  answer '2,790'
By rook inclusion-exclusion, count the bijections on 7 elements avoiding 4 prescribed diagonal positions.
<|S|>
<|0|> given: 7 positions, 4 forbidden diagonal
<|1|> goal: # placements
<|2|> use: rook_IE: placements = Σₖ(−1)ᵏ·C(4,k)·(7−k)!
<|3|> eval: 5,040−2,880+720−96+6 = 2,790
<|4|> check: rook_sum = 2,790 ✓
<|5|> answer: 2,790
<|/S|>
<|A|>
2,790
<|/A|>
```

The other lanes, same sampler output, header and question line only:

| substage | seed | tokens | question | answer |
|---|---|---|---|---|
| 15.1 | 2 | 112 | How many integers from 1 to 38 are not divisible by 11? | `'35'` |
| 15.1 | 17 | 130 | Count the lineups of 5 people in which Alice and Bob are separated. | `'72'` |
| 15.2 | 12 | 132 | A connected acyclic graph has 1,000 vertices. What is its degree sum? | `'1,998'` |
| 15.2 | 24 | 127 | 5 committees each have 6 members; every person serves on exactly 2 committees. How many people are there? | `'15'` |
| 15.3 | 1 | 146 | A set has 12 elements. How many of its subsets contain element 1? | `'2,048'` |
| 15.3 | 24 | 101 | How many partitions of 4 have at most 3 parts? | `'4'` |
| 15.4 | 1 | 197 | How many ways can a 1×9 board be tiled by 1×1 squares and 1×2 dominoes? | `'55'` |
| 15.4 | 27 | 155 | Count the pairs of nonnegative integers (a,b) with a+2b=1,000. | `'501'` |
| 15.5 | 4 | 133 | Starting at 9, each move adds +2 or −2. Is 1 reachable? | `'reachable'` |
| 15.5 | 7 | 130 | Using a coloring invariant, decide whether 2 black and 30 white squares admit a domino tiling. | `'not possible'` |
| 15.5 | 17 | 126 | A checker at (3,2) moves to (5,5). Is the destination the same color or the opposite color? | `'opposite color'` |
| 15.6 | 9 | 160 | Using the balanced bipartite construction, bound the edges of a triangle-free graph on 20 vertices. | `'100'` |
| 15.6 | 24 | 136 | What is the greatest number of edges a simple graph on 10 vertices can have if every degree is at most 9? | `'45'` |
| 15.7 | 2 | 133 | By the pigeonhole principle, what is the guaranteed fullest-box load for 38 objects in 3 boxes? | `'13'` |
| 15.7 | 11 | 141 | What is the fewest integers forcing a repeated residue modulo 99? | `'100'` |
| 15.8 | 6 | 139 | How many unordered pairs can be formed from 100 people? | `'4,950'` |
| 15.8 | 3 | 109 | How many edges does a tree with 1,000 vertices have? | `'999'` |
| 15.8 | 5 | 124 | Rooting the tree, how many proper colorings of 6 vertices use 3 colors? | `'96'` |
| 15.9 | 1 | 209 | How many integers from 1 to 336 are divisible by 2, 3, or 7? | `'240'` |
| 15.9 | 11 | 175 | By inclusion-exclusion, count the permutations of 7 objects with no fixed point. | `'1,854'` |

## 4. Instance and IR

Today every lane keeps its instance values in method locals and sets no
`cert_payload`. The IR the tool channel needs, per lane. `?v` is the value hole
of the Lean statement template; `{x}` is an instance value written as a plain
decimal literal; `{n + 1}` means the expression `n + 1` written with the
question's literal (`Fin (4 + 1)`), never the computed number (§9 F-3).

| lane | source (strategy.py) | facts | relations | `answer_type` | Lean statement template |
|---|---|---|---|---|---|
| `not_divisible_count` | 192-215 | n, d | bad := floor(n ÷ d); ans := n − bad | int | `((Finset.Icc 1 {n}).filter (fun n : ℕ => ¬ {d} ∣ n)).card = ?v` |
| `at_least_one_fixed_point` | 217-240 | n | total := n!; der := D(n); ans := total − der | int | `(Finset.univ.filter (fun σ : Equiv.Perm (Fin {n}) => ∃ i : Fin {n}, σ i = i)).card = ?v` |
| `named_people_not_adjacent` | 242-265 | n | total := n!; bad := 2·(n−1)!; ans := total − bad | int | `(Finset.univ.filter (fun σ : Equiv.Perm (Fin {n}) => ¬ ((σ 0).val + 1 = (σ 1).val ∨ (σ 1).val + 1 = (σ 0).val))).card = ?v` |
| `regular_graph_edges` | 290-315 | v, d | vd := v × d; ans := vd ÷ 2 | int | binders `(G : SimpleGraph (Fin {v})) [DecidableRel G.Adj] (h1 : ∀ i : Fin {v}, G.degree i = {d})`, statement `G.edgeFinset.card = ?v` |
| `tree_degree_sum` | 317-337 | v | e := v − 1; ans := 2 × e | int | binders `(G : SimpleGraph (Fin {v})) [DecidableRel G.Adj] (h1 : G.IsTree)`, statement `∑ i : Fin {v}, G.degree i = ?v` |
| `committee_incidence` | 339-364 | c, m, r | prod := c × m; ans := prod ÷ r | int | binders `(n : ℕ) (M : Finset (Fin {c} × Fin n))`, `h1`: each committee has {m} members, `h2`: each person is on {r} committees; statement `n = ?v` |
| `subsets_containing_marked_element` | 389-410 | n | ans := 2^(n−1) | int | `((Finset.Icc 1 {n}).powerset.filter (fun s : Finset ℕ => 1 ∈ s)).card = ?v` |
| `lattice_paths` | 412-438 | r, u | ans := C(r+u, r) | int | `(Finset.univ.filter (fun f : Fin ({r} + {u}) → Bool => (Finset.univ.filter (fun i : Fin ({r} + {u}) => f i = true)).card = {r})).card = ?v` |
| `partition_conjugation` | 440-463 | n, m | ans := p(n, ≤ m parts) | int | `(Finset.univ.filter (fun f : Fin {m} → Fin ({n} + 1) => Antitone f ∧ ∑ i : Fin {m}, (f i).val = {n})).card = ?v` |
| `monomer_domino_tilings` | 488-513 | n | T(k) := T(k−1) + T(k−2); ans := T(n) | int | `((Finset.Icc 0 {n}).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ {n} ∈ s ∧ ∀ n ∈ s, n < {n} → n + 1 ∈ s ∨ n + 2 ∈ s)).card = ?v` |
| `compositions_1_2_3` | 515-540 | n | C(k) := C(k−1) + C(k−2) + C(k−3); ans := C(n) | int | as L10 with a third disjunct `n + 3 ∈ s` |
| `generating_function_two_coin_partitions` | 542-563 | n | half := floor(n ÷ 2); ans := half + 1 | int | `{(a, b) : ℕ × ℕ \| a + 2 * b = {n}}.ncard = ?v` |
| `parity_reachability` | 588-612 | s, t | ok := (s − t) % 2 = 0 | label | `Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) {s} {t}`, with `¬ ` when not reachable |
| `domino_coloring_obstruction` | 614-639 | b, w | ok := b = w (wrong in general, §8 B-1) | label | old stage: none. Sibling: region `(Finset.Icc {a} {b} ×ˢ Finset.Icc {c} {d}) \ {({x1}, {y1}), ({x2}, {y2})}` inside the tiling statement of §5 L14 |
| `checker_jump_color` | 641-672 | sx, sy, tx, ty | same := (sx+sy) % 2 = (tx+ty) % 2 | label | `({sx} + {sy}) % 2 = ({tx} + {ty}) % 2`, with `¬ ` for opposite colour |
| `minimize_max_box_load` | 697-720 | i, b | ans := ceil(i ÷ b) | int | `IsLeast {v : ℕ \| ∃ f : Fin {b} → ℕ, ∑ i : Fin {b}, f i = {i} ∧ ∀ i : Fin {b}, f i ≤ v} ?v` |
| `turan_triangle_free_edges` | 722-744 | n | ans := floor(n² ÷ 4) | int | `SimpleGraph.extremalNumber {n} (⊤ : SimpleGraph (Fin 3)) = ?v` |
| `max_edges_bounded_degree` | 746-770 | v, d | ans := floor(v × d ÷ 2) | int | `IsGreatest {v : ℕ \| ∃ (G : SimpleGraph (Fin {v})) (_ : DecidableRel G.Adj), (∀ i : Fin {v}, G.degree i ≤ {d}) ∧ v = G.edgeFinset.card} ?v` |
| `some_box_at_least` | 795-818 | i, b | ans := ceil(i ÷ b) | int | `IsGreatest {v : ℕ \| ∀ f : Fin {b} → ℕ, ∑ i : Fin {b}, f i = {i} → ∃ i : Fin {b}, v ≤ f i} ?v` |
| `duplicate_residue` | 820-842 | m | ans := m + 1 | int | `IsLeast {v : ℕ \| ∀ f : Fin v → ℤ, ∃ i j : Fin v, i ≠ j ∧ f i % {m} = f j % {m}} ?v` |
| `force_box_at_least_k` | 844-868 | b, k | cap := b × (k − 1); ans := cap + 1 | int | `IsLeast {v : ℕ \| ∀ f : Fin {b} → ℕ, ∑ i : Fin {b}, f i = v → ∃ i : Fin {b}, {k} ≤ f i} ?v` |
| `complete_graph_edges` | 894-914 | n | ans := n × (n − 1) ÷ 2 | int | `(⊤ : SimpleGraph (Fin {n})).edgeFinset.card = ?v` |
| `tree_edges` | 916-935 | n | ans := n − 1 | int | binders `(G : SimpleGraph (Fin {n})) [DecidableRel G.Adj] (h1 : G.IsTree)`, statement `G.edgeFinset.card = ?v` |
| `tree_colorings` | 937-959 | v, c | ans := c × (c − 1)^(v − 1) | int | `{c} * ({c} - 1) ^ ({v} - 1) = ?v` |
| `perfect_matchings` | 961-985 | v; p := v ÷ 2 | ans := v! ÷ (2^p × p!) | int | `Nat.factorial {v} / (2 ^ ({v} / 2) * Nat.factorial ({v} / 2)) = ?v` |
| `three_divisibility_sets` | 1022-1054 | n, a, b, c | singles, pairs, triple; ans := singles − pairs + triple | int | `((Finset.Icc 1 {n}).filter (fun n : ℕ => {a} ∣ n ∨ {b} ∣ n ∨ {c} ∣ n)).card = ?v` |
| `derangements_inclusion_exclusion` | 1056-1080 | n | ans := D(n) | int | `(Finset.univ.filter (fun σ : Equiv.Perm (Fin {n}) => ∀ i : Fin {n}, σ i ≠ i)).card = ?v` |
| `rook_forbidden_diagonal` | 1082-1107 | n, f | ans := Σₖ (−1)ᵏ C(f,k) (n−k)! | int | `(Finset.univ.filter (fun σ : Equiv.Perm (Fin {n}) => ∀ i : Fin {n}, i.val < {f} → σ i ≠ i)).card = ?v` (W-15) |

v1 wrote the two threshold lanes as a pair `P v ∧ ¬ P w` with `w` a second
literal `v − 1` that no template slot can ground. v2 writes them as `IsLeast`
over the forcing counts (§9 F-1), which has one hole and the one-form rule of
STYLE.md §5.6.

Migration notes:

1. **Expose the locals.** Each lane method must return its facts (the column
   above) and its lane name in a structured record. Today only the formatted
   strings leave the method.
2. **The IR grammar is too small for this band.** Spec 02 §6.2 lists
   `+ − × ÷ % ^`, `gcd`, `lcm`, `min`, `max`, `abs`, `floor`, `ceil`. This module
   also needs factorial, binomial, derangements, a finite sum and three
   enumerative counts (partitions with at most m parts, tilings, compositions
   with parts ≤ 3). Factorial and binomial fit the `arith` grammar as new
   functions; the enumerative counts need `sym` relations.
3. **Verdict answers.** Three lanes answer with a label (`reachable`, `not
   possible`, `opposite color`). STYLE.md §7 reads them as `type: label`; the
   IR `answer_type` needs the same value.
4. **The Lean template is lane-level.** The fields in `{ }` are the only things
   that vary, plus the proof constants of §6 (the step count of L13, the
   `Finset.range` size of L12, the pigeonhole cap of L21), which are computed
   values like the answer. v2 removed the computed witness loads of L16 and L19
   (the balanced fill is written from the question's literals) and the
   restated derangement count of L02.

## 5. Tool records

Every record below is rendered by `scripts/trace_design/make_record.py` from the
live draw and checked by `scripts/trace_design/lint_records.py`: the question is
the sampler's, the phrase and its position come from the seed (STYLE.md §2.1),
the guess is the DSL answer (commas kept, STYLE.md §3), and the body is
kernel-checked on the 3070 with only `propext`, `Classical.choice` and
`Quot.sound` allowed. The bodies come from this file's renderer (a scratch
script that reads only the question and recomputes the value; it matched the DSL
answer on all 2,701 admitted draws of seeds 1-400).

Each lane has one lane block (STYLE.md §8.4) above its records: its signature
template, its uniqueness proof `u` (value lanes) or verdict table (verdict
lanes), and its admission predicates. For each lane the records are the v1
seeds that are still admitted, the largest admitted record of seeds 1-400 by
token count (STYLE.md §9), and the first admitted draw. Each value lane has one
control, a regression test (STYLE.md §5.4): its first record with the hole
moved up by 1. The v1 polarity controls are retired (STYLE.md §5.4).

The largest admissible record is 359 tokens (L12 at n = 1,000). The only record
over 512 tokens is the `not possible` design exemplar of L14 (§8 B-1).

### 5.1 Kernel cost

Wall time on the 3070 is not a usable measure: four lock slots are shared with
the other agents. Costs below are Lean's own `set_option profiler true`
"type checking took" figure (pilot K-15), on scratch copies of the bodies.
The profiler reports nothing under 0.1 s.

| what | instance | kernel time | source |
|---|---|---|---|
| `Equiv.Perm (Fin 7)`, adjacency predicate (L03) | n = 7 | 7.4 s / 8.0 s (two runs) | this pass |
| partial-sum sets, parts ≤ 3 (L11) | n = 10 | 2.9 s / 3.2 s | this pass |
| partial-sum sets, parts ≤ 2 (L10) | n = 10 | 2.8 s | this pass |
| powerset filter (L07) | `Finset.Icc 1 12` | 1.8 s | this pass |
| `Fin (5 + 5) → Bool` step sequences (L08) | r + u = 10 | 1.6 s | this pass |
| antitone `Fin 3 → Fin (6 + 1)` (L09) | partitions of 6 | 0.3 s | this pass |
| bounded-degree witness `⊤` (L18, v1) | v = 24, d = 23 | 0.2 s | v1 pass |
| balanced witness over `Fin 100` (L16, L19, v1) | 1000 into 100 | < 0.1 s | v1 pass |
| derangement lemma proofs (L02, L27) | n = 7 | < 0.1 s | this pass |
| `Equiv.Perm (Fin 7)`, first 4 diagonal cells forbidden | n = 7, f = 4 | 14.4 s | this pass; rejected then, L28 a closed form |
| `Equiv.Perm (Fin 7)`, first f cells forbidden (L28 since W-15) | n = 7, f = 1..7 | 6.7 s to 19.6 s (21.8 s with four checks at once); n ≤ 6: 3.7 s or less | W-15, 2026-10-06; the lane's `kernel-budget:` |
| part sequences `Fin k → Fin 3`, k ≤ n | n = 7 / n = 10 | 4.7 s / 108 s | pilot; rejected for L11 |
| `Equiv.Perm (Fin 7)`, ∃ fixed point, brute force | n = 7 | 19.8 s | pilot; rejected, L02 uses the lemma |
| complement via `Finset.card_filter_add_card_filter_not` | n = 7 | 20.6 s to 27.8 s | pilot; rejected, see STYLE A.2 K-07 |
| `List.permutations'`, adjacency predicate | n = 7 | 5.6 s | pilot; rejected (§2) |
| `Equiv.Perm (Fin 8)`, adjacency predicate (L03) | n = 8 | 86.6 s (wall 90.0 s minus the 3.4 s import floor) | W-GEN D-74, 2026-10-06, lean_check.sh, two checks at once; the Lean lane excludes n > 7 (§8 B-13) |
| powerset filter (L07) | `Finset.Icc 1 14` / `Icc 1 15` / `Icc 1 16` | 6.3 s / 12.2 s / 26.0 s | W-GEN D-74, same method; the Lean lane excludes n > 14 |
| partial-sum sets, parts ≤ 2 (L10) | n = 11 / 12 / 13 | 4.9 s / 11.4 s / 29.7 s | W-GEN D-74, same method; the Lean lane excludes n > 11 |
| partial-sum sets, parts ≤ 3 (L11) | n = 11 / 12 / 13 | 6.6 s / 15.4 s / 42.0 s | W-GEN D-74, same method; the generator draws n ≤ 11 |
| closed forms: `numDerangements` (L02, L27), `card_of_cycleType` (L25), `card_edgeFinset_top_eq_card_choose_two` (L22), `extremalNumber_top` (L17), the forcing count (L20) | n = 30 / n = 40 / n = 1,000 / n = 1,000 / m = 999 | at the import floor (under 0.7 s) | W-GEN D-74, same method |

`Composition n`, `Nat.Partition n` and `List.permutations` do not reduce in the
kernel (pilot).

**v2 probe (G3, 2026-09-26).** For every `record` lane the file's renderer
produced up to 20 admitted statements of seeds 1-400 (the largest admitted
record by tokens, the first draw of every template, then the first admitted
draws; the whole instance space where it has 20 or fewer admitted
instances), and each ran on the 3070 with its uniqueness theorem `u` built by
`lanes.uniqueness_theorem` from the lane block: 483 `t` and 424 `u` (the two
verdict lanes have no `u`), all accepted with the standard axioms and no
warning other than the unused-variable linter, after one fix (the L02 `simp`
set, §5.2 L02). Wall time per probe file (up to 40 theorems, import floor about
3.5 s included) was 3.5 s to 12.1 s; the largest was L03 (n = 3 to 7, 5 `t` and
5 `u`), so every single body is under the 10 s kernel budget. The circulant
witness of L18 (v = 24, d = 23), the balanced fill `(N + i) / b` of L16 and L19
(1,000 into 100) and the capped fill of L21 (`interval_cases` over v < 51) each
ran inside a probe file of under 6 s.

Three texts changed after the probe, because the full lint found warnings the
probe files did not show: the L02 set equation (`simp only` with an explicit
lemma list, checked alone for n = 2 to 7), the L12 last step (`exact
Finset.card_range _`, so the wrong-value control fails on the proof, not on
the signature), and the tree `u` of L05 and L23 (one term, no `#k` slot). The
linter kernel-checks these on the records of §5.2 only.

### 5.2 Records

#### L01: 15.1 `not_divisible_count`

Count over `Finset.Icc 1 n`. Template 3 ("at most n") is excluded (§8 B-2); a draw with n < d answers n and is degenerate (§8 B-10). W2-B4 adds a `python` lane beside it. Lean records: seeds 319, 14. Largest admitted Lean record of seeds 1-400: seed 319, 94 tokens (v1 form: 96; the v2.4 dual-lane split moved the draws the v1 largest-record seeds 1, 2, 337 fall on to the python side). Python records: seeds 1, 2, 337.

```lane
stage: 15.1
lane: not_divisible_count
tool: lean
kind: value
type: int
hole-type: ℕ
op: count_not_divisible(n1, n2, n3)
exclude: search('at most', q)
degenerate: len(n) > 2 and n[1] < n[2]
```

```lane
stage: 15.1
lane: not_divisible_count
tool: python
kind: value
type: int
wording: 1
exclude: search('at most', q)
degenerate: len(n) > 2 and n[1] < n[2]
op: count_not_divisible(n2, n3)
```




```record
stage: 15.1
lane: not_divisible_count
seed: 319
source: sampler
tool: lean
kind: value
tokens: 92
---
How many integers from 1 to 1,000 are not divisible by 11?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 1 1000).filter (fun n : ℕ => ¬ 11 ∣ n)).card = 910 := by
  decide +kernel
<|/tool|>
<|A|>910<|/A|><|endoftext|>
```

```record
stage: 15.1
lane: not_divisible_count
seed: 14
source: sampler
tool: lean
kind: value
tokens: 85
---
Count the integers from 1 to 29 that avoid divisibility by 9.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 1 29).filter (fun n : ℕ => ¬ 9 ∣ n)).card = 26 := by
  decide +kernel
<|/tool|>
<|A|>26<|/A|><|endoftext|>
```

```record
stage: 15.1
lane: not_divisible_count
seed: 1
source: sampler
tool: python
kind: value
tokens: 43
---
Count the integers from 1 to 7 that avoid divisibility by 2.
Use Python.
<|tool|>python
print(7 - 7 // 2)
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 15.1
lane: not_divisible_count
seed: 2
source: sampler
tool: python
kind: value
tokens: 63
---
How many integers from 1 to 38 are not divisible by 11?
Use Python.
<|tool|>python
print(sum(1 for k in range(1, 38 + 1) if k % 11 != 0))
<|/tool|>
<|A|>35<|/A|><|endoftext|>
```

```record
stage: 15.1
lane: not_divisible_count
seed: 337
source: sampler
tool: python
kind: value
tokens: 57
---
Count the integers from 1 to 1,000 that avoid divisibility by 11.
Use Python.
<|tool|>python
print(1000 - 1000 // 11)
<|/tool|>
<|A|>910<|/A|><|endoftext|>
```

```control
of: 15.1/14/sampler
wrong: 27
---
import Mathlib
theorem t : ((Finset.Icc 1 29).filter (fun n : ℕ => ¬ 9 ∣ n)).card = 27 := by
  decide +kernel
```

#### L02: 15.1 `at_least_one_fixed_point`

The complement of the derangements, as a set equation `h1` (the filter is `univ \ derangements`), then Mathlib's derangement count. v2 drops the v1 intermediate `have` that restated the derangement count 1,854, which cuts the largest record from 414 to 313 tokens. The set equation is closed by `simp only` with the membership lemmas and `not_forall`, `not_not`; a plain `simp` expands the quantifiers over `Fin 2` and needs a different lemma set at n = 2, so the explicit set is the one text for every n. W2-B4 adds a `python` lane beside it. Lean records: seeds 11, 7, 280. Largest admitted Lean record of seeds 1-400: seed 280, 312 tokens (v1 form: 414; the v2.4 dual-lane split moved the draw the v1 largest-record seed 205 falls on to the python side). Python records: seed 205.

```lane
stage: 15.1
lane: at_least_one_fixed_point
tool: lean
kind: value
type: int
hole-type: ℕ
op: count_perms_with_fixed_point(n1)
degenerate: n[0] < 2
```

```lane
stage: 15.1
lane: at_least_one_fixed_point
tool: python
kind: value
type: int
degenerate: n[0] < 2
op: at_least_one_fixed(n1)
```

```record
stage: 15.1
lane: at_least_one_fixed_point
seed: 11
source: sampler
tool: lean
kind: value
tokens: 334
---
How many arrangements of 17 labelled hats return at least one hat to its owner?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 17) => ∃ i : Fin 17, σ i = i)).card = 224837335816336 := by
  have h1 : Finset.univ.filter (fun σ : Equiv.Perm (Fin 17) => ∃ i : Fin 17, σ i = i) = Finset.univ \ (derangements (Fin 17)).toFinset := by
    ext σ
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_sdiff, Set.mem_toFinset, derangements, Set.mem_setOf_eq, not_forall, not_not]
  rw [h1, Finset.card_sdiff_of_subset (Finset.subset_univ _), Set.toFinset_card, card_derangements_eq_numDerangements, Finset.card_univ, Fintype.card_perm, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>224,837,335,816,336<|/A|><|endoftext|>
```


```record
stage: 15.1
lane: at_least_one_fixed_point
seed: 7
source: sampler
tool: lean
kind: value
tokens: 298
---
How many arrangements of 4 labelled hats return at least one hat to its owner?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 4) => ∃ i : Fin 4, σ i = i)).card = 15 := by
  have h1 : Finset.univ.filter (fun σ : Equiv.Perm (Fin 4) => ∃ i : Fin 4, σ i = i) = Finset.univ \ (derangements (Fin 4)).toFinset := by
    ext σ
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_sdiff, Set.mem_toFinset, derangements, Set.mem_setOf_eq, not_forall, not_not]
  rw [h1, Finset.card_sdiff_of_subset (Finset.subset_univ _), Set.toFinset_card, card_derangements_eq_numDerangements, Finset.card_univ, Fintype.card_perm, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 15.1
lane: at_least_one_fixed_point
seed: 280
source: sampler
tool: lean
kind: value
tokens: 329
---
By complementing the derangements, how many permutations of 14 objects have a fixed point?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 14) => ∃ i : Fin 14, σ i = i)).card = 55107190151 := by
  have h1 : Finset.univ.filter (fun σ : Equiv.Perm (Fin 14) => ∃ i : Fin 14, σ i = i) = Finset.univ \ (derangements (Fin 14)).toFinset := by
    ext σ
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_sdiff, Set.mem_toFinset, derangements, Set.mem_setOf_eq, not_forall, not_not]
  rw [h1, Finset.card_sdiff_of_subset (Finset.subset_univ _), Set.toFinset_card, card_derangements_eq_numDerangements, Finset.card_univ, Fintype.card_perm, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>55,107,190,151<|/A|><|endoftext|>
```

```record
stage: 15.1
lane: at_least_one_fixed_point
seed: 205
source: sampler
tool: python
kind: value
tokens: 79
---
By complementing the derangements, how many permutations of 15 objects have a fixed point?
Use Python.
<|tool|>python
import math
import sympy
print(math.factorial(15) - sympy.subfactorial(15))
<|/tool|>
<|A|>826,607,852,266<|/A|><|endoftext|>
```

```control
of: 15.1/11/sampler
wrong: 3187
---
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 17) => ∃ i : Fin 17, σ i = i)).card = 3187 := by
  have h1 : Finset.univ.filter (fun σ : Equiv.Perm (Fin 17) => ∃ i : Fin 17, σ i = i) = Finset.univ \ (derangements (Fin 17)).toFinset := by
    ext σ
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_sdiff, Set.mem_toFinset, derangements, Set.mem_setOf_eq, not_forall, not_not]
  rw [h1, Finset.card_sdiff_of_subset (Finset.subset_univ _), Set.toFinset_card, card_derangements_eq_numDerangements, Finset.card_univ, Fintype.card_perm, Fintype.card_fin]
  decide +kernel
```

#### L03: 15.1 `named_people_not_adjacent`

Brute force over `Equiv.Perm (Fin n)`, `σ i` the position of person i, Alice = 0, Bob = 1. n = 7 is the slowest body of the family (§5.1). Records: seeds 17, 56, 5. Largest admitted record of seeds 1-400: seed 56, 122 tokens (v1 form: 126).

```lane
stage: 15.1
lane: named_people_not_adjacent
tool: lean
kind: value
type: int
hole-type: ℕ
op: count_perms_apart(n1)
degenerate: n[0] < 3
exclude: n[0] > 7
```

```lane
stage: 15.1
lane: named_people_not_adjacent
tool: python
kind: value
type: int
degenerate: n[0] < 3
op: orders_not_adjacent(n1)
```


```record
stage: 15.1
lane: named_people_not_adjacent
seed: 56
source: sampler
tool: lean
kind: value
tokens: 122
---
Using a complement, how many arrangements of 7 people keep two named people non-adjacent?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 7) => ¬ ((σ 0).val + 1 = (σ 1).val ∨ (σ 1).val + 1 = (σ 0).val))).card = 3600 := by
  decide +kernel
<|/tool|>
<|A|>3,600<|/A|><|endoftext|>
```


```record
stage: 15.1
lane: named_people_not_adjacent
seed: 17
source: sampler
tool: python
kind: value
tokens: 60
---
Count the lineups of 4 people in which Alice and Bob are separated.
Use Python.
<|tool|>python
import math
print(math.factorial(4 - 2) * math.perm(4 - 1, 2))
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 15.1
lane: named_people_not_adjacent
seed: 5
source: sampler
tool: python
kind: value
tokens: 87
---
Using a complement, how many arrangements of 4 people keep two named people non-adjacent?
Use Python.
<|tool|>python
import itertools
print(sum(1 for p in itertools.permutations(range(4)) if all({p[i], p[i + 1]} != {0, 1} for i in range(4 - 1))))
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 15.1
lane: named_people_not_adjacent
seed: 207
source: sampler
tool: python
kind: value
tokens: 82
---
Using a complement, how many arrangements of 15 people keep two named people non-adjacent?
Use Python.
<|tool|>python
import math
print(math.factorial(15 - 2) * math.perm(15 - 1, 2))
<|/tool|>
<|A|>1,133,317,785,600<|/A|><|endoftext|>
```

```control
of: 15.1/56/sampler
wrong: 3601
---
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 7) => ¬ ((σ 0).val + 1 = (σ 1).val ∨ (σ 1).val + 1 = (σ 0).val))).card = 3601 := by
  decide +kernel
```

#### L04: 15.2 `regular_graph_edges`

`beside` (a half drop, maintainer ruling 2026-09-27, REVIEW-2 M-14). 77 of the lane's 149 draws in seeds 1-400 have degree 0 or 2, where the answer is 0 or the printed vertex count (§8 B-10), and the `degenerate:` predicate that dropped them rejected more than half of the lane. The corrected sibling is 15.20 ([regular-graph-handshake.md](regular-graph-handshake.md)): degree 3 or more on 4-30 vertices, with the handshake lemma asked for the edges, the vertices or the degree. The block below is the sibling's edges lane keyed on this lane; the beside records are origin draws of this lane in the sibling's wording.

```lane
stage: 15.2
lane: regular_graph_edges
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('^Every', q) => regular_graph_edges(n2, n1)
op: regular_graph_edges(n1, n2)
```

```record
stage: 15.2
lane: regular_graph_edges
seed: 8
source: beside
tool: lean
kind: value
note: §8 B-10: the sibling 15.20 draws degree 3 or more; this origin draw (8 vertices, degree 3) in the sibling's wording
tokens: 161
---
A simple graph has 8 vertices, and every vertex has degree 3. How many edges does it have?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 8)) [DecidableRel G.Adj] (h1 : ∀ i : Fin 8, G.degree i = 3) : G.edgeFinset.card = 12 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
  omega
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 15.2
lane: regular_graph_edges
seed: 54
source: beside
tool: lean
kind: value
note: §8 B-10: the sibling 15.20 draws degree 3 or more; this origin draw (12 vertices, degree 11) in the sibling's wording
tokens: 168
---
Every vertex of a simple graph has degree 11, and the graph has 12 vertices. How many edges are there?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 12)) [DecidableRel G.Adj] (h1 : ∀ i : Fin 12, G.degree i = 11) : G.edgeFinset.card = 66 := by
  have h2 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
  omega
<|/tool|>
<|A|>66<|/A|><|endoftext|>
```

#### L05: 15.2 `tree_degree_sum`

Forced-value form. `u` takes a spanning tree of the complete graph (`Connected.exists_isTree_le`) as the witness structure, so it covers v = 1,000 without computing a tree. Records: seeds 12, 119, 7. Largest admitted record of seeds 1-400: seed 12, 150 tokens (v1 form: 159).

```lane
stage: 15.2
lane: tree_degree_sum
tool: lean
kind: value
type: int
hole-type: ℕ
op: tree_degree_sum(n1)
degenerate: n[0] < 3
```

```record
stage: 15.2
lane: tree_degree_sum
seed: 12
source: sampler
tool: lean
kind: value
tokens: 150
---
A connected acyclic graph has 1,000 vertices. What is its degree sum?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 1000)) [DecidableRel G.Adj] (h1 : G.IsTree) : ∑ i : Fin 1000, G.degree i = 1998 := by
  have h2 := h1.card_edgeFinset
  rw [G.sum_degrees_eq_twice_card_edges]
  simp only [Fintype.card_fin] at h2
  omega
<|/tool|>
<|A|>1,998<|/A|><|endoftext|>
```

```record
stage: 15.2
lane: tree_degree_sum
seed: 119
source: sampler
tool: lean
kind: value
tokens: 150
---
A connected acyclic graph has 1,000 vertices. What is its degree sum?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 1000)) [DecidableRel G.Adj] (h1 : G.IsTree) : ∑ i : Fin 1000, G.degree i = 1998 := by
  have h2 := h1.card_edgeFinset
  rw [G.sum_degrees_eq_twice_card_edges]
  simp only [Fintype.card_fin] at h2
  omega
<|/tool|>
<|A|>1,998<|/A|><|endoftext|>
```

```record
stage: 15.2
lane: tree_degree_sum
seed: 7
source: sampler
tool: lean
kind: value
tokens: 140
---
A connected acyclic graph has 99 vertices. What is its degree sum?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 99)) [DecidableRel G.Adj] (h1 : G.IsTree) : ∑ i : Fin 99, G.degree i = 196 := by
  have h2 := h1.card_edgeFinset
  rw [G.sum_degrees_eq_twice_card_edges]
  simp only [Fintype.card_fin] at h2
  omega
<|/tool|>
<|A|>196<|/A|><|endoftext|>
```

```control
of: 15.2/12/sampler
wrong: 1999
---
import Mathlib
theorem t (G : SimpleGraph (Fin 1000)) [DecidableRel G.Adj] (h1 : G.IsTree) : ∑ i : Fin 1000, G.degree i = 1999 := by
  have h2 := h1.card_edgeFinset
  rw [G.sum_degrees_eq_twice_card_edges]
  simp only [Fintype.card_fin] at h2
  omega
```

#### L06: 15.2 `committee_incidence`

Forced-value form: the number of people `n` and the membership set `M` are binders. `u` builds the incidence where committee i takes the m people after i·m, cyclically, and checks both regularity conditions by `decide +kernel`. Draws with r = m or r = c answer a given number and are degenerate (§8 B-10). Records: seeds 24, 30, 19. Largest admitted record of seeds 1-400: seed 19, 297 tokens (v1 form: 304).

```lane
stage: 15.2
lane: committee_incidence
tool: lean
kind: value
type: int
hole-type: ℕ
op: committee_people(n1, n2, n3)
degenerate: n[1] == n[2] or n[0] == n[2]
```

```record
stage: 15.2
lane: committee_incidence
seed: 24
source: sampler
tool: lean
kind: value
tokens: 293
---
5 committees each have 6 members; every person serves on exactly 2 committees. How many people are there?
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (M : Finset (Fin 5 × Fin n)) (h1 : ∀ i : Fin 5, (M.filter (fun e : Fin 5 × Fin n => e.1 = i)).card = 6) (h2 : ∀ j : Fin n, (M.filter (fun e : Fin 5 × Fin n => e.2 = j)).card = 2) : n = 15 := by
  have h3 := Finset.card_eq_sum_card_fiberwise (f := Prod.fst) (s := M) (t := Finset.univ) (by simp)
  have h4 := Finset.card_eq_sum_card_fiberwise (f := Prod.snd) (s := M) (t := Finset.univ) (by simp)
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3 h4
  omega
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 15.2
lane: committee_incidence
seed: 30
source: sampler
tool: lean
kind: value
tokens: 297
---
By counting memberships two ways: 8 committees of size 4, each person in 1 of them. How many people?
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (M : Finset (Fin 8 × Fin n)) (h1 : ∀ i : Fin 8, (M.filter (fun e : Fin 8 × Fin n => e.1 = i)).card = 4) (h2 : ∀ j : Fin n, (M.filter (fun e : Fin 8 × Fin n => e.2 = j)).card = 1) : n = 32 := by
  have h3 := Finset.card_eq_sum_card_fiberwise (f := Prod.fst) (s := M) (t := Finset.univ) (by simp)
  have h4 := Finset.card_eq_sum_card_fiberwise (f := Prod.snd) (s := M) (t := Finset.univ) (by simp)
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3 h4
  omega
<|/tool|>
<|A|>32<|/A|><|endoftext|>
```

```record
stage: 15.2
lane: committee_incidence
seed: 19
source: sampler
tool: lean
kind: value
tokens: 297
---
By counting memberships two ways: 2 committees of size 6, each person in 1 of them. How many people?
<|tool|>lean
import Mathlib
theorem t (n : ℕ) (M : Finset (Fin 2 × Fin n)) (h1 : ∀ i : Fin 2, (M.filter (fun e : Fin 2 × Fin n => e.1 = i)).card = 6) (h2 : ∀ j : Fin n, (M.filter (fun e : Fin 2 × Fin n => e.2 = j)).card = 1) : n = 12 := by
  have h3 := Finset.card_eq_sum_card_fiberwise (f := Prod.fst) (s := M) (t := Finset.univ) (by simp)
  have h4 := Finset.card_eq_sum_card_fiberwise (f := Prod.snd) (s := M) (t := Finset.univ) (by simp)
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3 h4
  omega
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```control
of: 15.2/24/sampler
wrong: 16
---
import Mathlib
theorem t (n : ℕ) (M : Finset (Fin 5 × Fin n)) (h1 : ∀ i : Fin 5, (M.filter (fun e : Fin 5 × Fin n => e.1 = i)).card = 6) (h2 : ∀ j : Fin n, (M.filter (fun e : Fin 5 × Fin n => e.2 = j)).card = 2) : n = 16 := by
  have h3 := Finset.card_eq_sum_card_fiberwise (f := Prod.fst) (s := M) (t := Finset.univ) (by simp)
  have h4 := Finset.card_eq_sum_card_fiberwise (f := Prod.snd) (s := M) (t := Finset.univ) (by simp)
  simp only [h1, h2, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3 h4
  omega
```

#### L07: 15.3 `subsets_containing_marked_element`

The body does not depend on the template (K-06). Records: seeds 1, 3, 91. Largest admitted record of seeds 1-400: seed 91, 96 tokens (v1 form: 100).

```lane
stage: 15.3
lane: subsets_containing_marked_element
tool: lean
kind: value
type: int
hole-type: ℕ
op: subsets_containing_one(n1)
degenerate: n[0] < 3
exclude: n[0] > 14
```

```lane
stage: 15.3
lane: subsets_containing_marked_element
tool: python
kind: value
type: int
degenerate: n[0] < 3
op: subsets_containing(n1)
```

```record
stage: 15.3
lane: subsets_containing_marked_element
seed: 1
source: sampler
tool: lean
kind: value
tokens: 93
---
A set has 13 elements. How many of its subsets contain element 1?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 1 13).powerset.filter (fun s : Finset ℕ => 1 ∈ s)).card = 4096 := by
  decide +kernel
<|/tool|>
<|A|>4,096<|/A|><|endoftext|>
```


```record
stage: 15.3
lane: subsets_containing_marked_element
seed: 91
source: sampler
tool: lean
kind: value
tokens: 96
---
Using a bijection, how many subsets of 11 elements are forced to contain element 1?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 1 11).powerset.filter (fun s : Finset ℕ => 1 ∈ s)).card = 1024 := by
  decide +kernel
<|/tool|>
<|A|>1,024<|/A|><|endoftext|>
```

```record
stage: 15.3
lane: subsets_containing_marked_element
seed: 3
source: sampler
tool: python
kind: value
tokens: 76
---
Count the subsets of an 3-element set that include a fixed marked element.
Use Python.
<|tool|>python
import itertools
print(sum(1 for k in range(3 + 1) for s in itertools.combinations(range(1, 3 + 1), k) if 1 in s))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```control
of: 15.3/1/sampler
wrong: 2049
---
import Mathlib
theorem t : ((Finset.Icc 1 13).powerset.filter (fun s : Finset ℕ => 1 ∈ s)).card = 2049 := by
  decide +kernel
```

#### L08: 15.3 `lattice_paths`

Step sequences `Fin (r + u) → Bool` with r `true`s (right steps). The origin `(0,0)` is a `wording:` number (§9 F-8). W2-B4 adds a `python` lane beside it. Lean records: seeds 7, 170. Largest admitted Lean record of seeds 1-400: seed 170, 121 tokens (v1 form: 122; the v2.4 dual-lane split moved the draws the v1 largest-record seeds 16, 119 fall on to the python side). Python records: seeds 16, 119.

```lane
stage: 15.3
lane: lattice_paths
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 0
op: search('the R', q) => lattice_paths(n1, n2)
op: lattice_paths_between(n1, n2, n3, n4)
degenerate: n[-1] == 0 or n[-2] == 0
```

```lane
stage: 15.3
lane: lattice_paths
tool: python
kind: value
type: int
wording: 0
degenerate: n[-1] == 0 or n[-2] == 0
op: search('the R', q) => lattice_paths(n1, n2)
op: lattice_paths(n3, n4)
```



```record
stage: 15.3
lane: lattice_paths
seed: 7
source: sampler
tool: lean
kind: value
tokens: 115
---
Using a bijection with step positions, count the R/U paths with 2 right and 6 up steps.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun f : Fin (2 + 6) → Bool => (Finset.univ.filter (fun i : Fin (2 + 6) => f i = true)).card = 2)).card = 28 := by
  decide +kernel
<|/tool|>
<|A|>28<|/A|><|endoftext|>
```

```record
stage: 15.3
lane: lattice_paths
seed: 170
source: sampler
tool: lean
kind: value
tokens: 119
---
How many monotone lattice paths go from (0,0) to (5,5) using unit right and up steps?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun f : Fin (5 + 5) → Bool => (Finset.univ.filter (fun i : Fin (5 + 5) => f i = true)).card = 5)).card = 252 := by
  decide +kernel
<|/tool|>
<|A|>252<|/A|><|endoftext|>
```

```record
stage: 15.3
lane: lattice_paths
seed: 16
source: sampler
tool: python
kind: value
tokens: 63
---
How many monotone lattice paths go from (0,0) to (4,6) using unit right and up steps?
Use Python.
<|tool|>python
import sympy
print(sympy.binomial(4 + 6, 4))
<|/tool|>
<|A|>210<|/A|><|endoftext|>
```

```record
stage: 15.3
lane: lattice_paths
seed: 119
source: sampler
tool: python
kind: value
tokens: 59
---
How many monotone lattice paths go from (0,0) to (2,6) using unit right and up steps?
Use Python.
<|tool|>python
import math
print(math.comb(2 + 6, 2))
<|/tool|>
<|A|>28<|/A|><|endoftext|>
```

```control
of: 15.3/170/sampler
wrong: 253
---
import Mathlib
theorem t : (Finset.univ.filter (fun f : Fin (5 + 5) → Bool => (Finset.univ.filter (fun i : Fin (5 + 5) => f i = true)).card = 5)).card = 253 := by
  decide +kernel
```

#### L09: 15.3 `partition_conjugation`

Antitone tuples `Fin m → Fin (n + 1)` summing to n. Records: seeds 24, 376, 196, 5. Largest admitted record of seeds 1-400: seed 5, 95 tokens (v1 form: 104).

```lane
stage: 15.3
lane: partition_conjugation
tool: lean
kind: value
type: int
hole-type: ℕ
op: partitions_at_most_parts(n1, n2)
degenerate: n[0] == 1 or n[1] == 1
```

```record
stage: 15.3
lane: partition_conjugation
seed: 24
source: sampler
tool: lean
kind: value
tokens: 90
---
How many partitions of 4 have at most 3 parts?
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun f : Fin 3 → Fin (4 + 1) => Antitone f ∧ ∑ i : Fin 3, (f i).val = 4)).card = 4 := by
  decide +kernel
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 15.3
lane: partition_conjugation
seed: 376
source: sampler
tool: lean
kind: value
tokens: 95
---
Count the partitions of 6 into at most 3 parts using Ferrers conjugation.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun f : Fin 3 → Fin (6 + 1) => Antitone f ∧ ∑ i : Fin 3, (f i).val = 6)).card = 7 := by
  decide +kernel
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 15.3
lane: partition_conjugation
seed: 196
source: sampler
tool: lean
kind: value
tokens: 95
---
Using conjugation, how many partitions of 5 use no more than 3 parts?
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun f : Fin 3 → Fin (5 + 1) => Antitone f ∧ ∑ i : Fin 3, (f i).val = 5)).card = 5 := by
  decide +kernel
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```record
stage: 15.3
lane: partition_conjugation
seed: 5
source: sampler
tool: lean
kind: value
tokens: 95
---
Count the partitions of 3 into at most 3 parts using Ferrers conjugation.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun f : Fin 3 → Fin (3 + 1) => Antitone f ∧ ∑ i : Fin 3, (f i).val = 3)).card = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```control
of: 15.3/24/sampler
wrong: 5
---
import Mathlib
theorem t : (Finset.univ.filter (fun f : Fin 3 → Fin (4 + 1) => Antitone f ∧ ∑ i : Fin 3, (f i).val = 4)).card = 5 := by
  decide +kernel
```

#### L10: 15.4 `monomer_domino_tilings`

The set of tile boundaries (§9 F-4), parts 1 and 2. Records: seeds 8, 3, 15, 46. Largest admitted record of seeds 1-400: seed 15, 139 tokens (v1 form: 139).

```lane
stage: 15.4
lane: monomer_domino_tilings
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('does a', q) => monomer_domino_tilings(n1)
op: monomer_domino_tilings(n2)
degenerate: search(r'(1×|length-)[01] (board|strip)', q)
exclude: (search('does a', q) and n[0] > 11) or (not search('does a', q) and n[1] > 11)
```

```lane
stage: 15.4
lane: monomer_domino_tilings
tool: python
kind: value
type: int
wording: 1 2
degenerate: search(r'(1×|length-)[01] (board|strip)', q)
op: search('does a', q) => tilings_1_2(n1)
op: tilings_1_2(n2)
```

```record
stage: 15.4
lane: monomer_domino_tilings
seed: 8
source: sampler
tool: lean
kind: value
tokens: 133
---
How many ways can a 1×6 board be tiled by 1×1 squares and 1×2 dominoes?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 6).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 6 ∈ s ∧ ∀ n ∈ s, n < 6 → n + 1 ∈ s ∨ n + 2 ∈ s)).card = 13 := by
  decide +kernel
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

```record
stage: 15.4
lane: monomer_domino_tilings
seed: 3
source: sampler
tool: lean
kind: value
tokens: 122
---
Count the tilings of a 1×2 strip using unit squares and dominoes.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 2).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 2 ∈ s ∧ ∀ n ∈ s, n < 2 → n + 1 ∈ s ∨ n + 2 ∈ s)).card = 2 := by
  decide +kernel
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 15.4
lane: monomer_domino_tilings
seed: 15
source: sampler
tool: lean
kind: value
tokens: 139
---
How many ways can a 1×11 board be tiled by 1×1 squares and 1×2 dominoes?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 11).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 11 ∈ s ∧ ∀ n ∈ s, n < 11 → n + 1 ∈ s ∨ n + 2 ∈ s)).card = 144 := by
  decide +kernel
<|/tool|>
<|A|>144<|/A|><|endoftext|>
```

```record
stage: 15.4
lane: monomer_domino_tilings
seed: 46
source: sampler
tool: lean
kind: value
tokens: 128
---
Choosing the right state, how many monomer-domino tilings does a length-9 board have?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 9).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 9 ∈ s ∧ ∀ n ∈ s, n < 9 → n + 1 ∈ s ∨ n + 2 ∈ s)).card = 55 := by
  decide +kernel
<|/tool|>
<|A|>55<|/A|><|endoftext|>
```

```record
stage: 15.4
lane: monomer_domino_tilings
seed: 216
source: sampler
tool: python
kind: value
tokens: 58
---
Count the tilings of a 1×27 strip using unit squares and dominoes.
Use Python.
<|tool|>python
import sympy
print(sympy.fibonacci(27 + 1))
<|/tool|>
<|A|>317,811<|/A|><|endoftext|>
```

```record
stage: 15.4
lane: monomer_domino_tilings
seed: 31
source: sampler
tool: python
kind: value
tokens: 73
---
How many ways can a 1×6 board be tiled by 1×1 squares and 1×2 dominoes?
Use Python.
<|tool|>python
import math
print(sum(math.comb(6 - k, k) for k in range(6 // 2 + 1)))
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

```control
of: 15.4/8/sampler
wrong: 56
---
import Mathlib
theorem t : ((Finset.Icc 0 6).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 6 ∈ s ∧ ∀ n ∈ s, n < 6 → n + 1 ∈ s ∨ n + 2 ∈ s)).card = 56 := by
  decide +kernel
```

#### L11: 15.4 `compositions_1_2_3`

The set of partial sums (§9 F-4), parts 1, 2 and 3. Records: seeds 9, 112, 7. Largest admitted record of seeds 1-400: seed 112, 140 tokens (v1 form: 149).

```lane
stage: 15.4
lane: compositions_1_2_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: compositions_parts_123(n1, n2, n3, n4)
degenerate: n[0] < 2
```

```record
stage: 15.4
lane: compositions_1_2_3
seed: 9
source: sampler
tool: lean
kind: value
tokens: 136
---
Count the ordered ways to write 9 using ordered parts equal to 1, 2, or 3.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 9).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 9 ∈ s ∧ ∀ n ∈ s, n < 9 → n + 1 ∈ s ∨ n + 2 ∈ s ∨ n + 3 ∈ s)).card = 149 := by
  decide +kernel
<|/tool|>
<|A|>149<|/A|><|endoftext|>
```

```record
stage: 15.4
lane: compositions_1_2_3
seed: 112
source: sampler
tool: lean
kind: value
tokens: 140
---
Choosing a recurrence state, how many compositions of 10 have all parts in {1,2,3}?
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 10).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 10 ∈ s ∧ ∀ n ∈ s, n < 10 → n + 1 ∈ s ∨ n + 2 ∈ s ∨ n + 3 ∈ s)).card = 274 := by
  decide +kernel
<|/tool|>
<|A|>274<|/A|><|endoftext|>
```

```record
stage: 15.4
lane: compositions_1_2_3
seed: 7
source: sampler
tool: lean
kind: value
tokens: 132
---
Count the ordered ways to write 2 using ordered parts equal to 1, 2, or 3.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 0 2).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 2 ∈ s ∧ ∀ n ∈ s, n < 2 → n + 1 ∈ s ∨ n + 2 ∈ s ∨ n + 3 ∈ s)).card = 2 := by
  decide +kernel
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```control
of: 15.4/9/sampler
wrong: 150
---
import Mathlib
theorem t : ((Finset.Icc 0 9).powerset.filter (fun s : Finset ℕ => 0 ∈ s ∧ 9 ∈ s ∧ ∀ n ∈ s, n < 9 → n + 1 ∈ s ∨ n + 2 ∈ s ∨ n + 3 ∈ s)).card = 150 := by
  decide +kernel
```

#### L12: 15.4 `generating_function_two_coin_partitions`

`Set.ncard` of the question's solution set, with the question's names `a` and `b`, through an explicit bijection with `Finset.range (⌊n/2⌋ + 1)`. The 1 of the generating function 1/((1−x)(1−x²)) is a `wording:` number (§9 F-8). Records: seeds 27, 53, 17. Largest admitted record of seeds 1-400: seed 53, 351 tokens (v1 form: 357).

```lane
stage: 15.4
lane: generating_function_two_coin_partitions
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 1
op: search('of x', q) => two_coin_solutions(n5, n6)
op: two_coin_solutions(n1, n2)
degenerate: n[-1] < 2
```

```record
stage: 15.4
lane: generating_function_two_coin_partitions
seed: 27
source: sampler
tool: lean
kind: value
tokens: 333
---
Count the pairs of nonnegative integers (a,b) with a+2b=1,000.
<|tool|>lean
import Mathlib
theorem t : {(a, b) : ℕ × ℕ | a + 2 * b = 1000}.ncard = 501 := by
  have h1 : {(a, b) : ℕ × ℕ | a + 2 * b = 1000} = (Finset.range 501).image (fun b : ℕ => (1000 - 2 * b, b)) := by
    ext ⟨a, b⟩
    simp only [Set.mem_setOf_eq, Finset.coe_image, Finset.coe_range, Set.mem_image, Set.mem_Iio, Prod.mk.injEq]
    constructor
    · intro h2
      exact ⟨b, by omega, by omega, rfl⟩
    · rintro ⟨m, h3, rfl, rfl⟩
      omega
  rw [h1, Set.ncard_coe_finset, Finset.card_image_of_injective _ (fun (m k : ℕ) h4 => by simpa using congrArg Prod.snd h4)]
  exact Finset.card_range _
<|/tool|>
<|A|>501<|/A|><|endoftext|>
```

```record
stage: 15.4
lane: generating_function_two_coin_partitions
seed: 53
source: sampler
tool: lean
kind: value
tokens: 351
---
As the coefficient of x^1,000 in 1/((1−x)(1−x²)), how many solutions are there to a+2b=1,000?
<|tool|>lean
import Mathlib
theorem t : {(a, b) : ℕ × ℕ | a + 2 * b = 1000}.ncard = 501 := by
  have h1 : {(a, b) : ℕ × ℕ | a + 2 * b = 1000} = (Finset.range 501).image (fun b : ℕ => (1000 - 2 * b, b)) := by
    ext ⟨a, b⟩
    simp only [Set.mem_setOf_eq, Finset.coe_image, Finset.coe_range, Set.mem_image, Set.mem_Iio, Prod.mk.injEq]
    constructor
    · intro h2
      exact ⟨b, by omega, by omega, rfl⟩
    · rintro ⟨m, h3, rfl, rfl⟩
      omega
  rw [h1, Set.ncard_coe_finset, Finset.card_image_of_injective _ (fun (m k : ℕ) h4 => by simpa using congrArg Prod.snd h4)]
  exact Finset.card_range _
<|/tool|>
<|A|>501<|/A|><|endoftext|>
```

```record
stage: 15.4
lane: generating_function_two_coin_partitions
seed: 17
source: sampler
tool: lean
kind: value
tokens: 336
---
As the coefficient of x^26 in 1/((1−x)(1−x²)), how many solutions are there to a+2b=26?
<|tool|>lean
import Mathlib
theorem t : {(a, b) : ℕ × ℕ | a + 2 * b = 26}.ncard = 14 := by
  have h1 : {(a, b) : ℕ × ℕ | a + 2 * b = 26} = (Finset.range 14).image (fun b : ℕ => (26 - 2 * b, b)) := by
    ext ⟨a, b⟩
    simp only [Set.mem_setOf_eq, Finset.coe_image, Finset.coe_range, Set.mem_image, Set.mem_Iio, Prod.mk.injEq]
    constructor
    · intro h2
      exact ⟨b, by omega, by omega, rfl⟩
    · rintro ⟨m, h3, rfl, rfl⟩
      omega
  rw [h1, Set.ncard_coe_finset, Finset.card_image_of_injective _ (fun (m k : ℕ) h4 => by simpa using congrArg Prod.snd h4)]
  exact Finset.card_range _
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```control
of: 15.4/27/sampler
wrong: 502
---
import Mathlib
theorem t : {(a, b) : ℕ × ℕ | a + 2 * b = 1000}.ncard = 502 := by
  have h1 : {(a, b) : ℕ × ℕ | a + 2 * b = 1000} = (Finset.range 501).image (fun b : ℕ => (1000 - 2 * b, b)) := by
    ext ⟨a, b⟩
    simp only [Set.mem_setOf_eq, Finset.coe_image, Finset.coe_range, Set.mem_image, Set.mem_Iio, Prod.mk.injEq]
    constructor
    · intro h2
      exact ⟨b, by omega, by omega, rfl⟩
    · rintro ⟨m, h3, rfl, rfl⟩
      omega
  rw [h1, Set.ncard_coe_finset, Finset.card_image_of_injective _ (fun (m k : ℕ) h4 => by simpa using congrArg Prod.snd h4)]
  exact Finset.card_range _
```

#### L13: 15.5 `parity_reachability`

Verdict kind; the table is `P` / `¬ P`, so each record's own proof refutes the other label. Not reachable: the residue of the start is an invariant (`h2`, by induction on the path). Reachable: `h1` builds the chain for every integer step count, and `simpa using h1 k` applies it at k = (t − s) / 2 (v1 needed three lines for this step). Records: seeds 1, 2, 3, 4, 370. Largest admitted record of seeds 1-400: seed 339, 228 tokens (v1 form: 247).

```lane
stage: 15.5
lane: parity_reachability
tool: lean
kind: verdict
type: reachable => label
type: not reachable => label
op: search('^Starting', q) => parity_reachability(n1, n2, n4)
op: search('^Using', q) => parity_reachability(n3, n1, n2)
op: parity_reachability(n1, n2, n3)
degenerate: (search('^Using', q) and n[1] == n[2]) or (not search('^Using', q) and n[0] == n[-1])
```

```record
stage: 15.5
lane: parity_reachability
seed: 1
source: sampler
tool: lean
kind: verdict
tokens: 200
---
A token starts at 99 and changes by ±2 each move. Can it land on 0?
<|tool|>lean
import Mathlib
theorem t : ¬ Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 99 0 := by
  intro h1
  have h2 : ∀ k : ℤ, Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 99 k → k % 2 = 1 := by
    intro k h3
    induction h3 with
    | refl => decide +kernel
    | tail _ h4 ih => rcases h4 with rfl | rfl <;> omega
  have h5 := h2 0 h1
  omega
<|/tool|>
<|A|>not reachable<|/A|><|endoftext|>
```

```record
stage: 15.5
lane: parity_reachability
seed: 2
source: sampler
tool: lean
kind: verdict
tokens: 199
---
Starting at 0, each move adds +2 or −2. Is 37 reachable?
<|tool|>lean
import Mathlib
theorem t : ¬ Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 0 37 := by
  intro h1
  have h2 : ∀ k : ℤ, Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 0 k → k % 2 = 0 := by
    intro k h3
    induction h3 with
    | refl => decide +kernel
    | tail _ h4 ih => rcases h4 with rfl | rfl <;> omega
  have h5 := h2 37 h1
  omega
<|/tool|>
<|A|>not reachable<|/A|><|endoftext|>
```

```record
stage: 15.5
lane: parity_reachability
seed: 3
source: sampler
tool: lean
kind: verdict
tokens: 203
---
A token starts at 99 and changes by ±2 each move. Can it land on 38?
<|tool|>lean
import Mathlib
theorem t : ¬ Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 99 38 := by
  intro h1
  have h2 : ∀ k : ℤ, Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 99 k → k % 2 = 1 := by
    intro k h3
    induction h3 with
    | refl => decide +kernel
    | tail _ h4 ih => rcases h4 with rfl | rfl <;> omega
  have h5 := h2 38 h1
  omega
<|/tool|>
<|A|>not reachable<|/A|><|endoftext|>
```

```record
stage: 15.5
lane: parity_reachability
seed: 4
source: sampler
tool: lean
kind: verdict
tokens: 216
---
Starting at 9, each move adds +2 or −2. Is 1 reachable?
<|tool|>lean
import Mathlib
theorem t : Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 9 1 := by
  have h1 : ∀ k : ℤ, Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 9 (9 + 2 * k) := by
    intro k
    refine Int.induction_on k ?_ ?_ ?_
    · rw [mul_zero, add_zero]
    · intro i ih
      exact ih.tail (Or.inl (by ring))
    · intro i ih
      exact ih.tail (Or.inr (by ring))
  simpa using h1 (-4)
<|/tool|>
<|A|>reachable<|/A|><|endoftext|>
```

```record
stage: 15.5
lane: parity_reachability
seed: 370
source: sampler
tool: lean
kind: verdict
tokens: 226
---
A token starts at 100 and changes by ±2 each move. Can it land on 0?
<|tool|>lean
import Mathlib
theorem t : Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 100 0 := by
  have h1 : ∀ k : ℤ, Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 100 (100 + 2 * k) := by
    intro k
    refine Int.induction_on k ?_ ?_ ?_
    · rw [mul_zero, add_zero]
    · intro i ih
      exact ih.tail (Or.inl (by ring))
    · intro i ih
      exact ih.tail (Or.inr (by ring))
  simpa using h1 (-50)
<|/tool|>
<|A|>reachable<|/A|><|endoftext|>
```

```record
stage: 15.5
lane: parity_reachability
seed: 339
source: sampler
tool: lean
kind: verdict
tokens: 228
---
A token starts at 100 and changes by ±2 each move. Can it land on 40?
<|tool|>lean
import Mathlib
theorem t : Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 100 40 := by
  have h1 : ∀ k : ℤ, Relation.ReflTransGen (fun n m : ℤ => m = n + 2 ∨ m = n - 2) 100 (100 + 2 * k) := by
    intro k
    refine Int.induction_on k ?_ ?_ ?_
    · rw [mul_zero, add_zero]
    · intro i ih
      exact ih.tail (Or.inl (by ring))
    · intro i ih
      exact ih.tail (Or.inr (by ring))
  simpa using h1 (-30)
<|/tool|>
<|A|>reachable<|/A|><|endoftext|>
```

#### L14: 15.5 `domino_coloring_obstruction`

No admissible record: status `beside` (§8 B-1). The old question gives only the
two colour counts, and its DSL answer `possible` is wrong in general
([NONE-LANES-1](../NONE-LANES-1.md) §3: the region {(0,0), (0,3)} has one square
of each colour and no domino tiling). The two records below are design
exemplars of the corrected sibling (STYLE.md §6.3), not data: the sibling
question states the region as a rectangle of lattice squares with two squares
removed. A domino is an anchor square and a direction (`true` = to the right,
`false` = upward); a tiling is a set of dominoes that are pairwise disjoint and
cover the region exactly. The verdict table is `P` / `¬ P`. `possible` is proved
by the canonical tiling (§9 F-10) and `decide +kernel`; `not possible` by the
colour count: every domino covers one square of each colour, and the region
has 30 of one colour and 32 of the other. The negative record is 1,003 tokens
(§9, the coverage row says why no shorter form exists).

```lane
stage: 15.5
lane: domino_coloring_obstruction
tool: lean
kind: verdict
bind: #1=s1 #2=s2 #3=s1 #4=s2 #5=s1 #6=s1 #7=s7 #8=s8
verdict: possible => theorem t : ∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)) {e.1, e.1 + if e.2 then (1, 0) else (0, 1)}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {d.1, d.1 + if d.2 then (1, 0) else (0, 1)}) = (Finset.Icc #1 #2 ×ˢ Finset.Icc #3 #4) \ {(#5, #6), (#7, #8)} := by
verdict: not possible => theorem t : ¬ ∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)) {e.1, e.1 + if e.2 then (1, 0) else (0, 1)}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {d.1, d.1 + if d.2 then (1, 0) else (0, 1)}) = (Finset.Icc #1 #2 ×ˢ Finset.Icc #3 #4) \ {(#5, #6), (#7, #8)} := by
proof: not possible => have h1 : ∀ d : (ℤ × ℤ) × Bool, (({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => (c.1 + c.2) % 2 = 0)).card = 1 := by
proof: not possible =>   rintro ⟨⟨x, y⟩, (_ | _)⟩ <;> simp only [Bool.false_eq_true, ↓reduceIte, Prod.mk_add_mk, add_zero, Finset.filter_insert, Finset.filter_singleton] <;> split_ifs <;> simp_all <;> omega
proof: not possible => have h2 : ∀ d : (ℤ × ℤ) × Bool, (({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => ¬ (c.1 + c.2) % 2 = 0)).card = 1 := by
proof: not possible =>   rintro ⟨⟨x, y⟩, (_ | _)⟩ <;> simp only [Bool.false_eq_true, ↓reduceIte, Prod.mk_add_mk, add_zero, Finset.filter_insert, Finset.filter_singleton] <;> split_ifs <;> simp_all <;> omega
proof: not possible => have h3 : (((Finset.Icc 0 #2 ×ˢ Finset.Icc 0 #2) \ {(0, 0), (#2, #2)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => (c.1 + c.2) % 2 = 0)).card = 30 := by decide +kernel
proof: not possible => have h4 : (((Finset.Icc 0 #2 ×ˢ Finset.Icc 0 #2) \ {(0, 0), (#2, #2)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => ¬ (c.1 + c.2) % 2 = 0)).card = 32 := by decide +kernel
proof: not possible => rintro ⟨D, h5, h6⟩
proof: not possible => rw [← h6, Finset.filter_biUnion, Finset.card_biUnion (fun (d : (ℤ × ℤ) × Bool) h7 (e : (ℤ × ℤ) × Bool) h8 h9 => Finset.disjoint_filter_filter (h5 d h7 e h8 h9))] at h3 h4
proof: not possible => simp only [h1, h2, Finset.sum_const, smul_eq_mul, mul_one] at h3 h4
proof: not possible => omega
proof: possible => exact ⟨{((0, 2), false), ((1, 0), false), ((1, 2), false), ((2, 0), false), ((2, 2), false), ((#2, 0), false), ((#2, 2), false)}, by decide +kernel⟩
```

```record
stage: 15.5
lane: domino_coloring_obstruction
seed: 11
source: beside
tool: lean
kind: verdict
note: §8 B-1: the corrected question states the region (a rectangle of lattice squares with two squares removed) in place of the old black and white counts
tokens: 343
---
A board has the squares (x, y) with 0 ≤ x ≤ 3 and 0 ≤ y ≤ 3. The squares (0, 0) and (0, 1) are removed. Can dominoes tile the remaining squares?
<|tool|>lean
import Mathlib
theorem t : ∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)) {e.1, e.1 + if e.2 then (1, 0) else (0, 1)}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {d.1, d.1 + if d.2 then (1, 0) else (0, 1)}) = (Finset.Icc 0 3 ×ˢ Finset.Icc 0 3) \ {(0, 0), (0, 1)} := by
  exact ⟨{((0, 2), false), ((1, 0), false), ((1, 2), false), ((2, 0), false), ((2, 2), false), ((3, 0), false), ((3, 2), false)}, by decide +kernel⟩
<|/tool|>
<|A|>possible<|/A|><|endoftext|>
```

```record
stage: 15.5
lane: domino_coloring_obstruction
seed: 7
source: beside
tool: lean
kind: verdict
note: §8 B-1: the corrected question states the region (a rectangle of lattice squares with two squares removed) in place of the old black and white counts
tokens: 996
---
A board has the squares (x, y) with 0 ≤ x ≤ 7 and 0 ≤ y ≤ 7. The squares (0, 0) and (7, 7) are removed. Can dominoes tile the remaining squares?
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ D : Finset ((ℤ × ℤ) × Bool), (∀ d ∈ D, ∀ e ∈ D, d ≠ e → Disjoint ({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)) {e.1, e.1 + if e.2 then (1, 0) else (0, 1)}) ∧ D.biUnion (fun d : (ℤ × ℤ) × Bool => {d.1, d.1 + if d.2 then (1, 0) else (0, 1)}) = (Finset.Icc 0 7 ×ˢ Finset.Icc 0 7) \ {(0, 0), (7, 7)} := by
  have h1 : ∀ d : (ℤ × ℤ) × Bool, (({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => (c.1 + c.2) % 2 = 0)).card = 1 := by
    rintro ⟨⟨x, y⟩, (_ | _)⟩ <;> simp only [Bool.false_eq_true, ↓reduceIte, Prod.mk_add_mk, add_zero, Finset.filter_insert, Finset.filter_singleton] <;> split_ifs <;> simp_all <;> omega
  have h2 : ∀ d : (ℤ × ℤ) × Bool, (({d.1, d.1 + if d.2 then (1, 0) else (0, 1)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => ¬ (c.1 + c.2) % 2 = 0)).card = 1 := by
    rintro ⟨⟨x, y⟩, (_ | _)⟩ <;> simp only [Bool.false_eq_true, ↓reduceIte, Prod.mk_add_mk, add_zero, Finset.filter_insert, Finset.filter_singleton] <;> split_ifs <;> simp_all <;> omega
  have h3 : (((Finset.Icc 0 7 ×ˢ Finset.Icc 0 7) \ {(0, 0), (7, 7)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => (c.1 + c.2) % 2 = 0)).card = 30 := by decide +kernel
  have h4 : (((Finset.Icc 0 7 ×ˢ Finset.Icc 0 7) \ {(0, 0), (7, 7)} : Finset (ℤ × ℤ)).filter (fun c : ℤ × ℤ => ¬ (c.1 + c.2) % 2 = 0)).card = 32 := by decide +kernel
  rintro ⟨D, h5, h6⟩
  rw [← h6, Finset.filter_biUnion, Finset.card_biUnion (fun (d : (ℤ × ℤ) × Bool) h7 (e : (ℤ × ℤ) × Bool) h8 h9 => Finset.disjoint_filter_filter (h5 d h7 e h8 h9))] at h3 h4
  simp only [h1, h2, Finset.sum_const, smul_eq_mul, mul_one] at h3 h4
  omega
<|/tool|>
<|A|>not possible<|/A|><|endoftext|>
```

#### L15: 15.5 `checker_jump_color`

Verdict kind, table `P` / `¬ P`: the colour of (x, y) is `(x + y) % 2`, so the statement is the definition. Records: seeds 17, 5, 142. Largest admitted record of seeds 1-400: seed 142, 82 tokens (v1 form: 91).

```lane
stage: 15.5
lane: checker_jump_color
tool: lean
kind: verdict
type: same color => label
type: opposite color => label
op: checker_color(n1, n2, n3, n4)
degenerate: n[0] == n[2] and n[1] == n[3]
```

```record
stage: 15.5
lane: checker_jump_color
seed: 17
source: sampler
tool: lean
kind: verdict
tokens: 74
---
A checker at (3,2) moves to (5,5). Is the destination the same color or the opposite color?
<|tool|>lean
import Mathlib
theorem t : (3 + 2) % 2 ≠ (5 + 5) % 2 := by
  decide +kernel
<|/tool|>
<|A|>opposite color<|/A|><|endoftext|>
```

```record
stage: 15.5
lane: checker_jump_color
seed: 5
source: sampler
tool: lean
kind: verdict
tokens: 70
---
On a checkerboard, compare the colors of (2,10) and (4,12).
<|tool|>lean
import Mathlib
theorem t : (2 + 10) % 2 = (4 + 12) % 2 := by
  decide +kernel
<|/tool|>
<|A|>same color<|/A|><|endoftext|>
```

```record
stage: 15.5
lane: checker_jump_color
seed: 142
source: sampler
tool: lean
kind: verdict
tokens: 82
---
A checker at (10,10) moves to (15,16). Is the destination the same color or the opposite color?
<|tool|>lean
import Mathlib
theorem t : (10 + 10) % 2 ≠ (15 + 16) % 2 := by
  decide +kernel
<|/tool|>
<|A|>opposite color<|/A|><|endoftext|>
```

#### L16: 15.6 `minimize_max_box_load`

`IsLeast` over the achievable maximum loads. The witness is the balanced fill `(N + i) / b` for box i (§9 F-9), which has no branch at all; REVIEW-1 m-9 (a dead `i.val < 0` branch when b divides N) no longer arises. Records: seeds 2, 337. Largest admitted record of seeds 1-400: seed 337, 265 tokens (v1 form: 271).

```lane
stage: 15.6
lane: minimize_max_box_load
tool: lean
kind: value
type: int
hole-type: ℕ
op: min_max_box_load(n1, n2)
degenerate: n[0] == 0 or n[1] == 1
```

```record
stage: 15.6
lane: minimize_max_box_load
seed: 2
source: sampler
tool: lean
kind: value
tokens: 241
---
Placing 38 objects into 3 boxes, what is the minimum achievable maximum occupancy?
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ f : Fin 3 → ℕ, ∑ i : Fin 3, f i = 38 ∧ ∀ i : Fin 3, f i ≤ v} 13 := by
  refine ⟨⟨fun i : Fin 3 => (38 + i.val) / 3, by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro v ⟨f, h1, h2⟩
  have h3 := Finset.sum_le_sum (fun (i : Fin 3) (_ : i ∈ Finset.univ) => h2 i)
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

```record
stage: 15.6
lane: minimize_max_box_load
seed: 337
source: sampler
tool: lean
kind: value
tokens: 265
---
Using an extremal balanced fill, minimize the largest load when 1,000 objects go into 100 boxes.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ f : Fin 100 → ℕ, ∑ i : Fin 100, f i = 1000 ∧ ∀ i : Fin 100, f i ≤ v} 10 := by
  refine ⟨⟨fun i : Fin 100 => (1000 + i.val) / 100, by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro v ⟨f, h1, h2⟩
  have h3 := Finset.sum_le_sum (fun (i : Fin 100) (_ : i ∈ Finset.univ) => h2 i)
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```control
of: 15.6/2/sampler
wrong: 14
---
import Mathlib
theorem t : IsLeast {v : ℕ | ∃ f : Fin 3 → ℕ, ∑ i : Fin 3, f i = 38 ∧ ∀ i : Fin 3, f i ≤ v} 14 := by
  refine ⟨⟨fun i : Fin 3 => (38 + i.val) / 3, by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro v ⟨f, h1, h2⟩
  have h3 := Finset.sum_le_sum (fun (i : Fin 3) (_ : i ∈ Finset.univ) => h2 i)
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
```

#### L17: 15.6 `turan_triangle_free_edges`

Mathlib's `SimpleGraph.extremalNumber` with the triangle `⊤ : SimpleGraph (Fin 3)`, closed by Turán's theorem. Records: seeds 50, 186, 202. Largest admitted record of seeds 1-400: seed 50, 110 tokens (v1 form: 114).

```lane
stage: 15.6
lane: turan_triangle_free_edges
tool: lean
kind: value
type: int
hole-type: ℕ
op: triangle_free_max_edges(n1)
degenerate: n[0] < 3
```

```record
stage: 15.6
lane: turan_triangle_free_edges
seed: 50
source: sampler
tool: lean
kind: value
tokens: 110
---
Using the balanced bipartite construction, bound the edges of a triangle-free graph on 109 vertices.
<|tool|>lean
import Mathlib
theorem t : SimpleGraph.extremalNumber 109 (⊤ : SimpleGraph (Fin 3)) = 2970 := by
  rw [SimpleGraph.extremalNumber_top, SimpleGraph.card_edgeFinset_turanGraph]
  decide +kernel
<|/tool|>
<|A|>2,970<|/A|><|endoftext|>
```

```record
stage: 15.6
lane: turan_triangle_free_edges
seed: 186
source: sampler
tool: lean
kind: value
tokens: 108
---
Using the balanced bipartite construction, bound the edges of a triangle-free graph on 84 vertices.
<|tool|>lean
import Mathlib
theorem t : SimpleGraph.extremalNumber 84 (⊤ : SimpleGraph (Fin 3)) = 1764 := by
  rw [SimpleGraph.extremalNumber_top, SimpleGraph.card_edgeFinset_turanGraph]
  decide +kernel
<|/tool|>
<|A|>1,764<|/A|><|endoftext|>
```

```record
stage: 15.6
lane: turan_triangle_free_edges
seed: 202
source: sampler
tool: lean
kind: value
tokens: 108
---
Using the balanced bipartite construction, bound the edges of a triangle-free graph on 82 vertices.
<|tool|>lean
import Mathlib
theorem t : SimpleGraph.extremalNumber 82 (⊤ : SimpleGraph (Fin 3)) = 1681 := by
  rw [SimpleGraph.extremalNumber_top, SimpleGraph.card_edgeFinset_turanGraph]
  decide +kernel
<|/tool|>
<|A|>1,681<|/A|><|endoftext|>
```

```control
of: 15.6/50/sampler
wrong: 101
---
import Mathlib
theorem t : SimpleGraph.extremalNumber 109 (⊤ : SimpleGraph (Fin 3)) = 101 := by
  rw [SimpleGraph.extremalNumber_top, SimpleGraph.card_edgeFinset_turanGraph]
  decide +kernel
```

#### L18: 15.6 `max_edges_bounded_degree`

`IsGreatest` over attainable edge counts; the witness is the one circulant of §9 F-6 for every (v, d). Records: seeds 24, 20, 17, 38, 68, 5. Largest admitted record of seeds 1-400: seed 68, 350 tokens (v1 form: 326).

```lane
stage: 15.6
lane: max_edges_bounded_degree
tool: lean
kind: value
type: int
hole-type: ℕ
op: max_edges_bounded_degree(n1, n2)
degenerate: n[1] == 0 or n[0] < 3
```

```record
stage: 15.6
lane: max_edges_bounded_degree
seed: 24
source: sampler
tool: lean
kind: value
tokens: 344
---
What is the greatest number of edges a simple graph on 10 vertices can have if every degree is at most 9?
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ (G : SimpleGraph (Fin 10)) (_ : DecidableRel G.Adj), (∀ i : Fin 10, G.degree i ≤ 9) ∧ v = G.edgeFinset.card} 45 := by
  refine ⟨⟨SimpleGraph.fromRel (fun i j : Fin 10 => 2 * ((j.val + 10 - i.val) % 10) ≤ 9 ∨ (9 % 2 = 1 ∧ i.val < 10 / 2 ∧ j.val = i.val + 10 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro v ⟨G, _, h1, rfl⟩
  have h2 := G.sum_degrees_eq_twice_card_edges
  have h3 := Finset.sum_le_sum (fun (i : Fin 10) (_ : i ∈ Finset.univ) => h1 i)
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>45<|/A|><|endoftext|>
```

```record
stage: 15.6
lane: max_edges_bounded_degree
seed: 20
source: sampler
tool: lean
kind: value
tokens: 331
---
Using handshaking, bound the edges of a simple graph with 3 vertices and all degrees ≤ 1.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ (G : SimpleGraph (Fin 3)) (_ : DecidableRel G.Adj), (∀ i : Fin 3, G.degree i ≤ 1) ∧ v = G.edgeFinset.card} 1 := by
  refine ⟨⟨SimpleGraph.fromRel (fun i j : Fin 3 => 2 * ((j.val + 3 - i.val) % 3) ≤ 1 ∨ (1 % 2 = 1 ∧ i.val < 3 / 2 ∧ j.val = i.val + 3 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro v ⟨G, _, h1, rfl⟩
  have h2 := G.sum_degrees_eq_twice_card_edges
  have h3 := Finset.sum_le_sum (fun (i : Fin 3) (_ : i ∈ Finset.univ) => h1 i)
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 15.6
lane: max_edges_bounded_degree
seed: 17
source: sampler
tool: lean
kind: value
tokens: 338
---
Maximize the edges of a simple graph on 10 vertices subject to maximum degree 2.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ (G : SimpleGraph (Fin 10)) (_ : DecidableRel G.Adj), (∀ i : Fin 10, G.degree i ≤ 2) ∧ v = G.edgeFinset.card} 10 := by
  refine ⟨⟨SimpleGraph.fromRel (fun i j : Fin 10 => 2 * ((j.val + 10 - i.val) % 10) ≤ 2 ∨ (2 % 2 = 1 ∧ i.val < 10 / 2 ∧ j.val = i.val + 10 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro v ⟨G, _, h1, rfl⟩
  have h2 := G.sum_degrees_eq_twice_card_edges
  have h3 := Finset.sum_le_sum (fun (i : Fin 10) (_ : i ∈ Finset.univ) => h1 i)
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 15.6
lane: max_edges_bounded_degree
seed: 38
source: sampler
tool: lean
kind: value
tokens: 342
---
Using handshaking, bound the edges of a simple graph with 10 vertices and all degrees ≤ 3.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ (G : SimpleGraph (Fin 10)) (_ : DecidableRel G.Adj), (∀ i : Fin 10, G.degree i ≤ 3) ∧ v = G.edgeFinset.card} 15 := by
  refine ⟨⟨SimpleGraph.fromRel (fun i j : Fin 10 => 2 * ((j.val + 10 - i.val) % 10) ≤ 3 ∨ (3 % 2 = 1 ∧ i.val < 10 / 2 ∧ j.val = i.val + 10 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro v ⟨G, _, h1, rfl⟩
  have h2 := G.sum_degrees_eq_twice_card_edges
  have h3 := Finset.sum_le_sum (fun (i : Fin 10) (_ : i ∈ Finset.univ) => h1 i)
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 15.6
lane: max_edges_bounded_degree
seed: 68
source: sampler
tool: lean
kind: value
tokens: 350
---
What is the greatest number of edges a simple graph on 24 vertices can have if every degree is at most 23?
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ (G : SimpleGraph (Fin 24)) (_ : DecidableRel G.Adj), (∀ i : Fin 24, G.degree i ≤ 23) ∧ v = G.edgeFinset.card} 276 := by
  refine ⟨⟨SimpleGraph.fromRel (fun i j : Fin 24 => 2 * ((j.val + 24 - i.val) % 24) ≤ 23 ∨ (23 % 2 = 1 ∧ i.val < 24 / 2 ∧ j.val = i.val + 24 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro v ⟨G, _, h1, rfl⟩
  have h2 := G.sum_degrees_eq_twice_card_edges
  have h3 := Finset.sum_le_sum (fun (i : Fin 24) (_ : i ∈ Finset.univ) => h1 i)
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>276<|/A|><|endoftext|>
```

```record
stage: 15.6
lane: max_edges_bounded_degree
seed: 5
source: sampler
tool: lean
kind: value
tokens: 331
---
Using handshaking, bound the edges of a simple graph with 5 vertices and all degrees ≤ 2.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ (G : SimpleGraph (Fin 5)) (_ : DecidableRel G.Adj), (∀ i : Fin 5, G.degree i ≤ 2) ∧ v = G.edgeFinset.card} 5 := by
  refine ⟨⟨SimpleGraph.fromRel (fun i j : Fin 5 => 2 * ((j.val + 5 - i.val) % 5) ≤ 2 ∨ (2 % 2 = 1 ∧ i.val < 5 / 2 ∧ j.val = i.val + 5 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro v ⟨G, _, h1, rfl⟩
  have h2 := G.sum_degrees_eq_twice_card_edges
  have h3 := Finset.sum_le_sum (fun (i : Fin 5) (_ : i ∈ Finset.univ) => h1 i)
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
<|/tool|>
<|A|>5<|/A|><|endoftext|>
```

```control
of: 15.6/24/sampler
wrong: 46
---
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ (G : SimpleGraph (Fin 10)) (_ : DecidableRel G.Adj), (∀ i : Fin 10, G.degree i ≤ 9) ∧ v = G.edgeFinset.card} 46 := by
  refine ⟨⟨SimpleGraph.fromRel (fun i j : Fin 10 => 2 * ((j.val + 10 - i.val) % 10) ≤ 9 ∨ (9 % 2 = 1 ∧ i.val < 10 / 2 ∧ j.val = i.val + 10 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩, ?_⟩
  rintro v ⟨G, _, h1, rfl⟩
  have h2 := G.sum_degrees_eq_twice_card_edges
  have h3 := Finset.sum_le_sum (fun (i : Fin 10) (_ : i ∈ Finset.univ) => h1 i)
  simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h3
  omega
```

#### L19: 15.7 `some_box_at_least`

`IsGreatest` over the loads some box must reach; the counterexample above the value is the balanced fill `(N + i) / b` (§9 F-9). W2-B4 adds a `python` lane beside it. Lean records: seeds 90, 15, 21. Largest admitted Lean record of seeds 1-400: seed 90, 330 tokens (v1 form: 338; the v2.4 dual-lane split moved the draws the v1 largest-record seeds 2, 337, 200 fall on to the python side). Python records: seeds 2, 337, 200, 358.

```lane
stage: 15.7
lane: some_box_at_least
tool: lean
kind: value
type: int
hole-type: ℕ
op: pigeonhole_guaranteed_load(n1, n2)
degenerate: n[0] == 0 or n[1] == 1
```

```lane
stage: 15.7
lane: some_box_at_least
tool: python
kind: value
type: int
degenerate: n[0] == 0 or n[1] == 1
op: pigeonhole_load(n1, n2)
```




```record
stage: 15.7
lane: some_box_at_least
seed: 90
source: sampler
tool: lean
kind: value
tokens: 327
---
By the pigeonhole principle, what is the guaranteed fullest-box load for 100 objects in 100 boxes?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∀ f : Fin 100 → ℕ, ∑ i : Fin 100, f i = 100 → ∃ i : Fin 100, v ≤ f i} 1 := by
  refine ⟨fun (f : Fin 100 → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩
  · by_contra! h3
    have h4 := Finset.sum_le_sum (fun (i : Fin 100) (_ : i ∈ Finset.univ) => Nat.succ_le_of_lt (h3 i))
    simp only [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul, Nat.succ_eq_add_one] at h4
    omega
  · obtain ⟨i, h5⟩ := h2 (fun i : Fin 100 => (100 + i.val) / 100) (by decide +kernel)
    omega
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: some_box_at_least
seed: 15
source: sampler
tool: lean
kind: value
tokens: 313
---
By the pigeonhole principle, what is the guaranteed fullest-box load for 3 objects in 11 boxes?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∀ f : Fin 11 → ℕ, ∑ i : Fin 11, f i = 3 → ∃ i : Fin 11, v ≤ f i} 1 := by
  refine ⟨fun (f : Fin 11 → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩
  · by_contra! h3
    have h4 := Finset.sum_le_sum (fun (i : Fin 11) (_ : i ∈ Finset.univ) => Nat.succ_le_of_lt (h3 i))
    simp only [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul, Nat.succ_eq_add_one] at h4
    omega
  · obtain ⟨i, h5⟩ := h2 (fun i : Fin 11 => (3 + i.val) / 11) (by decide +kernel)
    omega
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: some_box_at_least
seed: 21
source: sampler
tool: lean
kind: value
tokens: 302
---
30 objects are placed into 9 boxes. What load is guaranteed in some box?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∀ f : Fin 9 → ℕ, ∑ i : Fin 9, f i = 30 → ∃ i : Fin 9, v ≤ f i} 4 := by
  refine ⟨fun (f : Fin 9 → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩
  · by_contra! h3
    have h4 := Finset.sum_le_sum (fun (i : Fin 9) (_ : i ∈ Finset.univ) => Nat.succ_le_of_lt (h3 i))
    simp only [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul, Nat.succ_eq_add_one] at h4
    omega
  · obtain ⟨i, h5⟩ := h2 (fun i : Fin 9 => (30 + i.val) / 9) (by decide +kernel)
    omega
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: some_box_at_least
seed: 2
source: sampler
tool: python
kind: value
tokens: 55
---
By the pigeonhole principle, what is the guaranteed fullest-box load for 38 objects in 3 boxes?
Use Python.
<|tool|>python
print((38 + 3 - 1) // 3)
<|/tool|>
<|A|>13<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: some_box_at_least
seed: 337
source: sampler
tool: python
kind: value
tokens: 52
---
Distributing 1,000 objects among 100 boxes, what number must some box reach?
Use Python.
<|tool|>python
print(-(-1000 // 100))
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: some_box_at_least
seed: 200
source: sampler
tool: python
kind: value
tokens: 69
---
By the pigeonhole principle, what is the guaranteed fullest-box load for 100 objects in 100 boxes?
Use Python.
<|tool|>python
from fractions import Fraction
import math
print(math.ceil(Fraction(100, 100)))
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: some_box_at_least
seed: 358
source: sampler
tool: python
kind: value
tokens: 70
---
By the pigeonhole principle, what is the guaranteed fullest-box load for 999 objects in 100 boxes?
Use Python.
<|tool|>python
from fractions import Fraction
import math
print(math.ceil(Fraction(999, 100)))
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```control
of: 15.7/90/sampler
wrong: 2
---
import Mathlib
theorem t : IsGreatest {v : ℕ | ∀ f : Fin 100 → ℕ, ∑ i : Fin 100, f i = 100 → ∃ i : Fin 100, v ≤ f i} 2 := by
  refine ⟨fun (f : Fin 100 → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩
  · by_contra! h3
    have h4 := Finset.sum_le_sum (fun (i : Fin 100) (_ : i ∈ Finset.univ) => Nat.succ_le_of_lt (h3 i))
    simp only [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul, Nat.succ_eq_add_one] at h4
    omega
  · obtain ⟨i, h5⟩ := h2 (fun i : Fin 100 => (100 + i.val) / 100) (by decide +kernel)
    omega
```

#### L20: 15.7 `duplicate_residue`

`IsLeast` over the counts that force a repeated residue (§9 F-1): Mathlib's pigeonhole for m + 1, and the identity map on `Fin v` for every smaller v. Records: seeds 11, 205, 7. Largest admitted record of seeds 1-400: seed 83, 348 tokens (v1 form: 369).

```lane
stage: 15.7
lane: duplicate_residue
tool: lean
kind: value
type: int
hole-type: ℕ
op: duplicate_residue_count(n1)
```

```record
stage: 15.7
lane: duplicate_residue
seed: 83
source: sampler
tool: lean
kind: value
tokens: 348
---
How many integers must you pick to guarantee two of them share a remainder modulo 118?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∀ f : Fin v → ℤ, ∃ i j : Fin v, i ≠ j ∧ f i % 118 = f j % 118} 119 := by
  refine ⟨fun (f : Fin 119 → ℤ) => ?_, fun (v : ℕ) h1 => ?_⟩
  · obtain ⟨i, -, j, -, h2, h3⟩ := Finset.exists_ne_map_eq_of_card_lt_of_maps_to (s := Finset.univ) (t := Finset.Ico (0 : ℤ) 118) (f := fun i : Fin 119 => f i % 118) (by decide +kernel) (by intro i _; simp only [Finset.mem_coe, Finset.mem_Ico]; omega)
    exact ⟨i, j, h2, h3⟩
  · by_contra! h2
    obtain ⟨i, j, h3, h4⟩ := h1 (fun i : Fin v => (i.val : ℤ))
    exact h3 (Fin.ext (by omega))
<|/tool|>
<|A|>119<|/A|><|endoftext|>
```

```lane
stage: 15.7
lane: duplicate_residue
tool: python
kind: value
type: int
bind: #1=s1
why-raw: not an op: the fewest integers that force two into one residue class mod m is m + 1, a closed form over the question's numbers with no library call to teach (the op-table §4 rule)
---
print(#1 + 1)
```

```record
stage: 15.7
lane: duplicate_residue
seed: 11
source: sampler
tool: lean
kind: value
tokens: 344
---
What is the fewest integers forcing a repeated residue modulo 144?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∀ f : Fin v → ℤ, ∃ i j : Fin v, i ≠ j ∧ f i % 144 = f j % 144} 145 := by
  refine ⟨fun (f : Fin 145 → ℤ) => ?_, fun (v : ℕ) h1 => ?_⟩
  · obtain ⟨i, -, j, -, h2, h3⟩ := Finset.exists_ne_map_eq_of_card_lt_of_maps_to (s := Finset.univ) (t := Finset.Ico (0 : ℤ) 144) (f := fun i : Fin 145 => f i % 144) (by decide +kernel) (by intro i _; simp only [Finset.mem_coe, Finset.mem_Ico]; omega)
    exact ⟨i, j, h2, h3⟩
  · by_contra! h2
    obtain ⟨i, j, h3, h4⟩ := h1 (fun i : Fin v => (i.val : ℤ))
    exact h3 (Fin.ext (by omega))
<|/tool|>
<|A|>145<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: duplicate_residue
seed: 205
source: sampler
tool: lean
kind: value
tokens: 347
---
Using pigeonhole on residue classes, how many integers force a duplicate remainder mod 124?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∀ f : Fin v → ℤ, ∃ i j : Fin v, i ≠ j ∧ f i % 124 = f j % 124} 125 := by
  refine ⟨fun (f : Fin 125 → ℤ) => ?_, fun (v : ℕ) h1 => ?_⟩
  · obtain ⟨i, -, j, -, h2, h3⟩ := Finset.exists_ne_map_eq_of_card_lt_of_maps_to (s := Finset.univ) (t := Finset.Ico (0 : ℤ) 124) (f := fun i : Fin 125 => f i % 124) (by decide +kernel) (by intro i _; simp only [Finset.mem_coe, Finset.mem_Ico]; omega)
    exact ⟨i, j, h2, h3⟩
  · by_contra! h2
    obtain ⟨i, j, h3, h4⟩ := h1 (fun i : Fin v => (i.val : ℤ))
    exact h3 (Fin.ext (by omega))
<|/tool|>
<|A|>125<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: duplicate_residue
seed: 7
source: sampler
tool: lean
kind: value
tokens: 335
---
What is the fewest integers forcing a repeated residue modulo 39?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∀ f : Fin v → ℤ, ∃ i j : Fin v, i ≠ j ∧ f i % 39 = f j % 39} 40 := by
  refine ⟨fun (f : Fin 40 → ℤ) => ?_, fun (v : ℕ) h1 => ?_⟩
  · obtain ⟨i, -, j, -, h2, h3⟩ := Finset.exists_ne_map_eq_of_card_lt_of_maps_to (s := Finset.univ) (t := Finset.Ico (0 : ℤ) 39) (f := fun i : Fin 40 => f i % 39) (by decide +kernel) (by intro i _; simp only [Finset.mem_coe, Finset.mem_Ico]; omega)
    exact ⟨i, j, h2, h3⟩
  · by_contra! h2
    obtain ⟨i, j, h3, h4⟩ := h1 (fun i : Fin v => (i.val : ℤ))
    exact h3 (Fin.ext (by omega))
<|/tool|>
<|A|>40<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: duplicate_residue
seed: 293
source: sampler
tool: python
kind: value
tokens: 47
---
How many integers must you pick to guarantee two of them share a remainder modulo 121?
Use Python.
<|tool|>python
print(121 + 1)
<|/tool|>
<|A|>122<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: duplicate_residue
seed: 99
source: sampler
tool: python
kind: value
tokens: 44
---
How many integers must you pick to guarantee two of them share a remainder modulo 98?
Use Python.
<|tool|>python
print(98 + 1)
<|/tool|>
<|A|>99<|/A|><|endoftext|>
```

```control
of: 15.7/11/sampler
wrong: 101
---
import Mathlib
theorem t : IsLeast {v : ℕ | ∀ f : Fin v → ℤ, ∃ i j : Fin v, i ≠ j ∧ f i % 144 = f j % 144} 101 := by
  refine ⟨fun (f : Fin 145 → ℤ) => ?_, fun (v : ℕ) h1 => ?_⟩
  · obtain ⟨i, -, j, -, h2, h3⟩ := Finset.exists_ne_map_eq_of_card_lt_of_maps_to (s := Finset.univ) (t := Finset.Ico (0 : ℤ) 144) (f := fun i : Fin 145 => f i % 144) (by decide +kernel) (by intro i _; simp only [Finset.mem_coe, Finset.mem_Ico]; omega)
    exact ⟨i, j, h2, h3⟩
  · by_contra! h2
    obtain ⟨i, j, h3, h4⟩ := h1 (fun i : Fin v => (i.val : ℤ))
    exact h3 (Fin.ext (by omega))
```

#### L21: 15.7 `force_box_at_least_k`

`IsLeast` over the object counts that force a box to k (§9 F-1): the sum bound for b(k − 1) + 1, and the fill `min (k − 1) (v − (k − 1) i)` for every smaller v, checked per v by `interval_cases`. Draws with b = 1 answer k and are degenerate (§8 B-10). Records: seeds 24, 116, 37, 5. Largest admitted record of seeds 1-400: seed 37, 305 tokens (v1 form: 299).

```lane
stage: 15.7
lane: force_box_at_least_k
tool: lean
kind: value
type: int
hole-type: ℕ
op: objects_forcing_load(n1, n2)
degenerate: n[0] == 1
```

```lane
stage: 15.7
lane: force_box_at_least_k
tool: python
kind: value
type: int
degenerate: n[0] == 1
op: pigeonhole_force(n1, n2)
```



```record
stage: 15.7
lane: force_box_at_least_k
seed: 37
source: sampler
tool: lean
kind: value
tokens: 305
---
Using generalized pigeonhole, how many objects force a box among 10 to reach 2?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∀ f : Fin 10 → ℕ, ∑ i : Fin 10, f i = v → ∃ i : Fin 10, 2 ≤ f i} 11 := by
  refine ⟨fun (f : Fin 10 → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩
  · by_contra! h3
    have h4 := Finset.sum_le_sum (fun (i : Fin 10) (_ : i ∈ Finset.univ) => Nat.le_of_lt_succ (h3 i))
    simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h4
    omega
  · by_contra! h3
    obtain ⟨i, h4⟩ := h2 (fun i : Fin 10 => min 1 (v - 1 * i.val)) (by interval_cases v <;> decide +kernel)
    omega
<|/tool|>
<|A|>11<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: force_box_at_least_k
seed: 5
source: sampler
tool: lean
kind: value
tokens: 298
---
Using generalized pigeonhole, how many objects force a box among 3 to reach 4?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℕ | ∀ f : Fin 3 → ℕ, ∑ i : Fin 3, f i = v → ∃ i : Fin 3, 4 ≤ f i} 10 := by
  refine ⟨fun (f : Fin 3 → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩
  · by_contra! h3
    have h4 := Finset.sum_le_sum (fun (i : Fin 3) (_ : i ∈ Finset.univ) => Nat.le_of_lt_succ (h3 i))
    simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h4
    omega
  · by_contra! h3
    obtain ⟨i, h4⟩ := h2 (fun i : Fin 3 => min 3 (v - 3 * i.val)) (by interval_cases v <;> decide +kernel)
    omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: force_box_at_least_k
seed: 24
source: sampler
tool: python
kind: value
tokens: 48
---
With 9 boxes, how many objects force some box to hold at least 6?
Use Python.
<|tool|>python
print(9 * (6 - 1) + 1)
<|/tool|>
<|A|>46<|/A|><|endoftext|>
```

```record
stage: 15.7
lane: force_box_at_least_k
seed: 116
source: sampler
tool: python
kind: value
tokens: 80
---
Using generalized pigeonhole, how many objects force a box among 10 to reach 6?
Use Python.
<|tool|>python
from fractions import Fraction
import itertools
import math
print(next(N for N in itertools.count(1) if math.ceil(Fraction(N, 10)) >= 6))
<|/tool|>
<|A|>51<|/A|><|endoftext|>
```

```control
of: 15.7/37/sampler
wrong: 12
---
import Mathlib
theorem t : IsLeast {v : ℕ | ∀ f : Fin 10 → ℕ, ∑ i : Fin 10, f i = v → ∃ i : Fin 10, 2 ≤ f i} 12 := by
  refine ⟨fun (f : Fin 10 → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩
  · by_contra! h3
    have h4 := Finset.sum_le_sum (fun (i : Fin 10) (_ : i ∈ Finset.univ) => Nat.le_of_lt_succ (h3 i))
    simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h4
    omega
  · by_contra! h3
    obtain ⟨i, h4⟩ := h2 (fun i : Fin 10 => min 1 (v - 1 * i.val)) (by interval_cases v <;> decide +kernel)
    omega
```

#### L22: 15.8 `complete_graph_edges`

The edge set of `⊤` for every template (pairs, round-robin games, complete graph; K-06). Records: seeds 6, 28. Largest admitted record of seeds 1-400: seed 28, 117 tokens (v1 form: 118).

```lane
stage: 15.8
lane: complete_graph_edges
tool: lean
kind: value
type: int
hole-type: ℕ
op: complete_graph_edges(n1)
degenerate: n[0] < 3
```

```lane
stage: 15.8
lane: complete_graph_edges
tool: python
kind: value
type: int
degenerate: n[0] < 3
op: pairs(n1)
```


```record
stage: 15.8
lane: complete_graph_edges
seed: 28
source: sampler
tool: lean
kind: value
tokens: 117
---
Interpreting pairwise meetings as edges, how many edges does the complete graph on 142 vertices have?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (⊤ : SimpleGraph (Fin 142)).edgeFinset.card = 10011 := by
  rw [SimpleGraph.card_edgeFinset_top_eq_card_choose_two, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>10,011<|/A|><|endoftext|>
```

```record
stage: 15.8
lane: complete_graph_edges
seed: 6
source: sampler
tool: python
kind: value
tokens: 61
---
In a round-robin tournament with 69 players, how many games are played?
Use Python.
<|tool|>python
import itertools
print(len(list(itertools.combinations(range(69), 2))))
<|/tool|>
<|A|>2,346<|/A|><|endoftext|>
```

```record
stage: 15.8
lane: complete_graph_edges
seed: 282
source: sampler
tool: python
kind: value
tokens: 58
---
Interpreting pairwise meetings as edges, how many edges does the complete graph on 125 vertices have?
Use Python.
<|tool|>python
import math
print(math.comb(125, 2))
<|/tool|>
<|A|>7,750<|/A|><|endoftext|>
```

```control
of: 15.8/28/sampler
wrong: 4951
---
import Mathlib
theorem t : (⊤ : SimpleGraph (Fin 142)).edgeFinset.card = 4951 := by
  rw [SimpleGraph.card_edgeFinset_top_eq_card_choose_two, Fintype.card_fin]
  decide +kernel
```

#### L23: 15.8 `tree_edges`

Forced-value form, `u` as in L05. Records: seeds 3, 53. Largest admitted record of seeds 1-400: seed 53, 124 tokens (v1 form: 131).

```lane
stage: 15.8
lane: tree_edges
tool: lean
kind: value
type: int
hole-type: ℕ
op: tree_edge_count(n1)
degenerate: n[0] < 3
```

```record
stage: 15.8
lane: tree_edges
seed: 3
source: sampler
tool: lean
kind: value
tokens: 116
---
How many edges does a tree with 1,000 vertices have?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 1000)) [DecidableRel G.Adj] (h1 : G.IsTree) : G.edgeFinset.card = 999 := by
  have h2 := h1.card_edgeFinset
  simp only [Fintype.card_fin] at h2
  omega
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```record
stage: 15.8
lane: tree_edges
seed: 53
source: sampler
tool: lean
kind: value
tokens: 124
---
Interpreting the parent relation, how many edges are forced by tree structure on 1,000 vertices?
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 1000)) [DecidableRel G.Adj] (h1 : G.IsTree) : G.edgeFinset.card = 999 := by
  have h2 := h1.card_edgeFinset
  simp only [Fintype.card_fin] at h2
  omega
<|/tool|>
<|A|>999<|/A|><|endoftext|>
```

```control
of: 15.8/3/sampler
wrong: 1000
---
import Mathlib
theorem t (G : SimpleGraph (Fin 1000)) [DecidableRel G.Adj] (h1 : G.IsTree) : G.edgeFinset.card = 1000 := by
  have h2 := h1.card_edgeFinset
  simp only [Fintype.card_fin] at h2
  omega
```

#### L24: 15.8 `tree_colorings`

Closed form (arithmetic shadow, §2): the DSL formula over the question literals. Records: seeds 5, 135. Largest admitted record of seeds 1-400: seed 135, 73 tokens (v1 form: 80). The template "Count the proper c-colorings of a tree on v vertices" states the colours first, so its bind line reads `q1` as the colour count; the other two templates state the vertices first (W-FIX, 2026-09-27: the single bind line put the vertex count in the colour slot on that template, 12 lean_rejected draws in seeds 1-400).

```lane
stage: 15.8
lane: tree_colorings
tool: lean
kind: value
type: int
hole-type: ℕ
bind: search(r'-colorings', q) => #1=s1 #2=s2
bind: #1=s2 #2=s1
signature: theorem t : #1 * (#1 - 1) ^ (#2 - 1) = ?1 := by
proof: (value) => decide +kernel
degenerate: search(r'(use|using) [12] colors|proper [12]-colorings|(of|with|on) 1 vertices', q)
---
  intro v1 h
  exact h.symm.trans t
```

```record
stage: 15.8
lane: tree_colorings
seed: 5
source: sampler
tool: lean
kind: value
tokens: 66
---
Rooting the tree, how many proper colorings of 6 vertices use 3 colors?
<|tool|>lean
import Mathlib
theorem t : 3 * (3 - 1) ^ (6 - 1) = 96 := by
  decide +kernel
<|/tool|>
<|A|>96<|/A|><|endoftext|>
```

```record
stage: 15.8
lane: tree_colorings
seed: 135
source: sampler
tool: lean
kind: value
tokens: 73
---
Rooting the tree, how many proper colorings of 6 vertices use 6 colors?
<|tool|>lean
import Mathlib
theorem t : 6 * (6 - 1) ^ (6 - 1) = 18750 := by
  decide +kernel
<|/tool|>
<|A|>18,750<|/A|><|endoftext|>
```

```control
of: 15.8/5/sampler
wrong: 97
---
import Mathlib
theorem t : 3 * (3 - 1) ^ (6 - 1) = 97 := by
  decide +kernel
```

#### L25: 15.8 `perfect_matchings`

Closed form (arithmetic shadow, §2). The pair count is written `v / 2` (§9 F-3): v1 wrote the computed 5, a literal the question does not state. W2-B4 adds a `python` lane beside it. Lean records: seeds 27, 9, 68. Largest admitted Lean record of seeds 1-400: seed 68, 90 tokens (v1 form: 84; the v2.4 dual-lane split moved the draw the v1 largest-record seed 112 falls on to the python side). Python records: seed 112.

```lane
stage: 15.8
lane: perfect_matchings
tool: lean
kind: value
type: int
hole-type: ℕ
op: pairing_count(n1)
degenerate: n[0] == 2
```

```lane
stage: 15.8
lane: perfect_matchings
tool: python
kind: value
type: int
degenerate: n[0] == 2
op: perfect_matchings(n1)
```

```record
stage: 15.8
lane: perfect_matchings
seed: 27
source: sampler
tool: lean
kind: value
tokens: 119
---
Count the ways to split 16 labelled points into unordered pairs.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 16) => σ.cycleType = Multiset.replicate 8 2)).card = 2027025 := by
  rw [Equiv.Perm.card_of_cycleType]
  decide +kernel
<|/tool|>
<|A|>2,027,025<|/A|><|endoftext|>
```


```record
stage: 15.8
lane: perfect_matchings
seed: 9
source: sampler
tool: lean
kind: value
tokens: 155
---
Count the ways to split 38 labelled points into unordered pairs.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 38) => σ.cycleType = Multiset.replicate 19 2)).card = 8200794532637891559375 := by
  rw [Equiv.Perm.card_of_cycleType]
  decide +kernel
<|/tool|>
<|A|>8,200,794,532,637,891,559,375<|/A|><|endoftext|>
```

```record
stage: 15.8
lane: perfect_matchings
seed: 68
source: sampler
tool: lean
kind: value
tokens: 144
---
How many perfect matchings are there on 32 labelled vertices?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 32) => σ.cycleType = Multiset.replicate 16 2)).card = 191898783962510625 := by
  rw [Equiv.Perm.card_of_cycleType]
  decide +kernel
<|/tool|>
<|A|>191,898,783,962,510,625<|/A|><|endoftext|>
```

```record
stage: 15.8
lane: perfect_matchings
seed: 112
source: sampler
tool: python
kind: value
tokens: 81
---
Interpreting pairings as perfect matchings, how many are there on 36 labelled vertices?
Use Python.
<|tool|>python
import sympy
print(sympy.factorial2(36 - 1))
<|/tool|>
<|A|>221,643,095,476,699,771,875<|/A|><|endoftext|>
```

```control
of: 15.8/27/sampler
wrong: 946
---
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 16) => σ.cycleType = Multiset.replicate 8 2)).card = 946 := by
  rw [Equiv.Perm.card_of_cycleType]
  decide +kernel
```

#### L26: 15.9 `three_divisibility_sets`

Count over `Finset.Icc 1 n`, divisors in the question's order. W2-B4 adds a `python` lane beside it (§8: `wording: 1` exempts the fixed lower bound). Lean records: seeds 1, 59. Largest admitted Lean record of seeds 1-400: seed 59, 118 tokens (v1 form: 119; the v2.4 dual-lane split moved the draws the v1 largest-record seeds 2, 3, 107, 121 fall on to the python side). Python records: seeds 2, 3, 107, 121.

```lane
stage: 15.9
lane: three_divisibility_sets
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('of the', q) => count_divisible_by_one_of_three(n4, n5, n1, n2, n3)
op: count_divisible_by_one_of_three(n1, n2, n3, n4, n5)
degenerate: search(r'to 0\b', q)
```

```lane
stage: 15.9
lane: three_divisibility_sets
tool: python
kind: value
type: int
wording: 1
degenerate: search(r'to 0\b', q)
op: search('of the', q) => count_divisible_by_any(n5, n1, n2, n3)
op: count_divisible_by_any(n2, n3, n4, n5)
```

```record
stage: 15.9
lane: three_divisibility_sets
seed: 1
source: sampler
tool: lean
kind: value
tokens: 105
---
How many integers from 1 to 336 are divisible by 2, 3, or 7?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 1 336).filter (fun n : ℕ => 2 ∣ n ∨ 3 ∣ n ∨ 7 ∣ n)).card = 240 := by
  decide +kernel
<|/tool|>
<|A|>240<|/A|><|endoftext|>
```





```record
stage: 15.9
lane: three_divisibility_sets
seed: 59
source: sampler
tool: lean
kind: value
tokens: 113
---
By inclusion-exclusion, count the integers from 1 to 840 divisible by at least one of 2, 3, 7.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ((Finset.Icc 1 840).filter (fun n : ℕ => 2 ∣ n ∨ 3 ∣ n ∨ 7 ∣ n)).card = 600 := by
  decide +kernel
<|/tool|>
<|A|>600<|/A|><|endoftext|>
```

```record
stage: 15.9
lane: three_divisibility_sets
seed: 2
source: sampler
tool: python
kind: value
tokens: 117
---
By inclusion-exclusion, count the integers from 1 to 84 divisible by at least one of 2, 3, 7.
Use Python.
<|tool|>python
import itertools
import math
d = (2, 3, 7)
print(sum((-1) ** (r + 1) * (84 // math.lcm(*s)) for r in range(1, len(d) + 1) for s in itertools.combinations(d, r)))
<|/tool|>
<|A|>60<|/A|><|endoftext|>
```

```record
stage: 15.9
lane: three_divisibility_sets
seed: 3
source: sampler
tool: python
kind: value
tokens: 101
---
Count the union of the multiples of 3, 4, and 5 among the integers 1 to 660.
Use Python.
<|tool|>python
print(len(set(range(3, 660 + 1, 3)) | set(range(4, 660 + 1, 4)) | set(range(5, 660 + 1, 5))))
<|/tool|>
<|A|>396<|/A|><|endoftext|>
```

```record
stage: 15.9
lane: three_divisibility_sets
seed: 107
source: sampler
tool: python
kind: value
tokens: 122
---
By inclusion-exclusion, count the integers from 1 to 990 divisible by at least one of 2, 3, 11.
Use Python.
<|tool|>python
import itertools
import math
d = (2, 3, 11)
print(sum((-1) ** (r + 1) * (990 // math.lcm(*s)) for r in range(1, len(d) + 1) for s in itertools.combinations(d, r)))
<|/tool|>
<|A|>690<|/A|><|endoftext|>
```

```record
stage: 15.9
lane: three_divisibility_sets
seed: 121
source: sampler
tool: python
kind: value
tokens: 106
---
By inclusion-exclusion, count the integers from 1 to 630 divisible by at least one of 2, 5, 7.
Use Python.
<|tool|>python
print(len(set(range(2, 630 + 1, 2)) | set(range(5, 630 + 1, 5)) | set(range(7, 630 + 1, 7))))
<|/tool|>
<|A|>414<|/A|><|endoftext|>
```

```control
of: 15.9/1/sampler
wrong: 241
---
import Mathlib
theorem t : ((Finset.Icc 1 336).filter (fun n : ℕ => 2 ∣ n ∨ 3 ∣ n ∨ 7 ∣ n)).card = 241 := by
  decide +kernel
```

#### L27: 15.9 `derangements_inclusion_exclusion`

Mathlib's derangement count. Records: seeds 11, 202, 7. Largest admitted record of seeds 1-400: seed 11, 234 tokens (v1 form: 208).

```lane
stage: 15.9
lane: derangements_inclusion_exclusion
tool: lean
kind: value
type: int
hole-type: ℕ
op: derangement_count(n1)
degenerate: n[0] < 2
```

```lane
stage: 15.9
lane: derangements_inclusion_exclusion
tool: python
kind: value
type: int
degenerate: n[0] < 2
op: derangements(n1)
```

```record
stage: 15.9
lane: derangements_inclusion_exclusion
seed: 11
source: sampler
tool: lean
kind: value
tokens: 234
---
By inclusion-exclusion, count the permutations of 17 objects with no fixed point.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 17) => ∀ i : Fin 17, σ i ≠ i)).card = 130850092279664 := by
  have h1 : (derangements (Fin 17)).toFinset = Finset.univ.filter (fun σ : Equiv.Perm (Fin 17) => ∀ i : Fin 17, σ i ≠ i) := by
    ext
    simp [derangements]
  rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>130,850,092,279,664<|/A|><|endoftext|>
```

```record
stage: 15.9
lane: derangements_inclusion_exclusion
seed: 202
source: sampler
tool: lean
kind: value
tokens: 227
---
By inclusion-exclusion, count the permutations of 15 objects with no fixed point.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 15) => ∀ i : Fin 15, σ i ≠ i)).card = 481066515734 := by
  have h1 : (derangements (Fin 15)).toFinset = Finset.univ.filter (fun σ : Equiv.Perm (Fin 15) => ∀ i : Fin 15, σ i ≠ i) := by
    ext
    simp [derangements]
  rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>481,066,515,734<|/A|><|endoftext|>
```


```record
stage: 15.9
lane: derangements_inclusion_exclusion
seed: 7
source: sampler
tool: python
kind: value
tokens: 49
---
By inclusion-exclusion, count the permutations of 4 objects with no fixed point.
Use Python.
<|tool|>python
import sympy
print(sympy.subfactorial(4))
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 15.9
lane: derangements_inclusion_exclusion
seed: 63
source: sampler
tool: python
kind: value
tokens: 64
---
By inclusion-exclusion, count the permutations of 14 objects with no fixed point.
Use Python.
<|tool|>python
import sympy
print(sympy.subfactorial(14))
<|/tool|>
<|A|>32,071,101,049<|/A|><|endoftext|>
```

```control
of: 15.9/11/sampler
wrong: 1855
---
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 17) => ∀ i : Fin 17, σ i ≠ i)).card = 1855 := by
  have h1 : (derangements (Fin 17)).toFinset = Finset.univ.filter (fun σ : Equiv.Perm (Fin 17) => ∀ i : Fin 17, σ i ≠ i) := by
    ext
    simp [derangements]
  rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]
  decide +kernel
```

#### L28: 15.9 `rook_forbidden_diagonal`

Count (F-8 fixed by W-15, 2026-10-05; was the rook inclusion-exclusion sum over ℤ): the permutations of `Fin n` that avoid the first f diagonal cells, by `decide` over `Equiv.Perm (Fin n)`. The `kernel-budget:` line is the maintainer's ruling (2026-10-05): the worst kernel time measured is 21,834 ms (n = 7, f = 7, four checks at once on the 3070; floor 3,322 ms), and 45,000 ms leaves a margin of about 2x. Lint allows the raise on this lane only (`KERNEL_BUDGET_LANES`). Records: seeds 30, 81, 53, 5. Largest admitted record of seeds 1-400: seed 53, 108 tokens (v1 form: 120).

```lane
stage: 15.9
lane: rook_forbidden_diagonal
tool: lean
kind: value
type: int
hole-type: ℕ
kernel-budget: 45000 ms (measured worst 21834 ms, n = 7 f = 7 with four checks at once on the 3070)
op: search('on an', q) => rook_placements_off_diagonal(n1, n4)
op: rook_placements_off_diagonal(n1, n2)
degenerate: n[-1] == 0
```

```record
stage: 15.9
lane: rook_forbidden_diagonal
seed: 30
source: sampler
tool: lean
kind: value
tokens: 105
---
By rook inclusion-exclusion, count the bijections on 7 elements avoiding 4 prescribed diagonal positions.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 7) => ∀ i : Fin 7, i.val < 4 → σ i ≠ i)).card = 2790 := by
  decide +kernel
<|/tool|>
<|A|>2,790<|/A|><|endoftext|>
```

```record
stage: 15.9
lane: rook_forbidden_diagonal
seed: 81
source: sampler
tool: lean
kind: value
tokens: 108
---
Place 7 non-attacking rooks on an 7×7 board avoiding 7 forbidden diagonal cells. How many placements?
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 7) => ∀ i : Fin 7, i.val < 7 → σ i ≠ i)).card = 1854 := by
  decide +kernel
<|/tool|>
<|A|>1,854<|/A|><|endoftext|>
```

```record
stage: 15.9
lane: rook_forbidden_diagonal
seed: 53
source: sampler
tool: lean
kind: value
tokens: 108
---
Place 7 non-attacking rooks on an 7×7 board avoiding 3 forbidden diagonal cells. How many placements?
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 7) => ∀ i : Fin 7, i.val < 3 → σ i ≠ i)).card = 3216 := by
  decide +kernel
<|/tool|>
<|A|>3,216<|/A|><|endoftext|>
```

```record
stage: 15.9
lane: rook_forbidden_diagonal
seed: 5
source: sampler
tool: lean
kind: value
tokens: 98
---
By rook inclusion-exclusion, count the bijections on 3 elements avoiding 2 prescribed diagonal positions.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 3) => ∀ i : Fin 3, i.val < 2 → σ i ≠ i)).card = 3 := by
  decide +kernel
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```control
of: 15.9/30/sampler
wrong: 2791
---
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 7) => ∀ i : Fin 7, i.val < 4 → σ i ≠ i)).card = 2791 := by
  decide +kernel
```

## 6. Contract check

Given the question, the Lean body must be unique. The body is a function of the
lane and the instance values, never of the question template (STYLE.md A.2
K-06). The lane is visible from the question: every template of a lane asks the
same kind of thing, and no two lanes share a template. Every choice the
encoding makes, and what fixes it:

| choice | how it is fixed | lanes |
|---|---|---|
| ambient set | "integers from 1 to n" gives `Finset.Icc 1 n`; a finite Mathlib type gives `Finset.univ` (K-02) | L01, L26, L07 |
| ambient set, template 3 of `not_divisible_count` | **not fixed**: "integers at most {n}" has no lower end. The template is excluded (§8 B-2); no record uses it | L01 |
| labels | numbers named in the question are used as is (`1 ∈ s` over `Finset.Icc 1 n`); unnamed objects are `Fin n`; named people get 0, 1, ... in order of first mention (Alice = 0, Bob = 1) (K-03) | L07, L02, L03 |
| permutation direction | `σ i` is where object i goes (its position or its new owner) (K-03) | L02, L03, L27 |
| step encoding | `Fin (r + u) → Bool`; `true` is the first-named step (right, in all three templates); the inner filter counts `true`s against r | L08 |
| partition encoding | antitone `Fin m → Fin (n + 1)`, zero-padded: "at most m parts" is the tuple length | L09 |
| tiling and composition encoding | the set of partial sums: a subset s of `Finset.Icc 0 n` with `0 ∈ s`, `n ∈ s`, and every element below n followed within the largest part size by another element. A composition with parts in {1, …, p} and its set of partial sums determine each other (§9 F-4) | L10, L11 |
| move relation | disjuncts in the question's order: "+2 or −2" and "±2" give `m = n + 2 ∨ m = n - 2`; the start is the first argument, the target the second, in all three templates | L13 |
| verdict | the answer picks one statement of the lane's verdict table `P` / `¬ P` (STYLE.md §5.4); each record's own proof refutes the other label | L13, L14, L15 |
| reachable proof | one text for both directions: `h1 : ∀ k : ℤ, R s (s + 2 * k)` by `Int.induction_on`, then `simpa using h1 k` with k = (t − s) / 2 written as a literal, parenthesized when negative | L13 |
| region and domino | the region is `(Finset.Icc a b ×ˢ Finset.Icc c d) \ {two squares}` in the question's order; a domino is an anchor square and a `Bool` direction (`true` = right, `false` = up); `possible` is proved by the canonical tiling of §9 F-10, `not possible` by the colour count | L14 |
| forced-value form | the instance's object is a binder (`G`, or `n` and `M`) with the question's constraints as hypotheses `h1`, `h2`; the statement is the asked quantity `= ?v` (§9 F-2) | L04, L05, L06, L23 |
| balanced witness | `fun i : Fin b => (N + i.val) / b`, one text for every N and b, with no branch (§9 F-9) | L16, L19 |
| capped witness | `fun i : Fin b => min (k - 1) (v - (k - 1) * i.val)` over the set variable v, checked for each v below the answer by `interval_cases` | L21 |
| identity witness | `fun i : Fin v => (i.val : ℤ)` over the set variable v (K-11) | L20 |
| graph witness | the one circulant of §9 F-6, with v and d as literals | L18, and `u` of L04 |
| intermediate values in proofs | computed, like the answer: the step count in L13, the `Finset.range` size in L12. A wrong one fails the check (K-12) | L12, L13 |
| rook cells | "f forbidden diagonal cells" does not say which f. The count does not depend on it, so the statement forbids the first f, `i.val < f` | L28 |
| closed-form formula | the DSL trace's own formula over the question's literals, in the trace's order (K-10) | L24, L25 |

**Forced-value lanes (L04, L05, L06, L23).** Their statements say "every
structure that meets the constraints has quantity v". That pins v only if at
least one structure exists; if none exists, every v proves. Each draw pool was
checked for existence over its full range, read from `strategy.py`:

- L04 `regular_graph_edges`: v ∈ {2, 3, 4, 5, 6, 8, 10, 12}, d ∈ {0, 1, 2, 3, v − 1} with d ≤ v − 1 and v·d even. All 31 (v, d) pairs have a d-regular graph: the witnesses of §9 F-6 (⊥, a matching, a cycle, a cycle plus diameters, ⊤) were built in Python for every pair and every degree checked equal to d.
- L06 `committee_incidence`: c ∈ 2..8, m ∈ 2..6, r ∣ c·m, r ≤ c. All 123 triples have an incidence: committee i takes people i·m, …, i·m + m − 1 mod p (p = c·m / r), checked in Python for every triple (each committee has m members, each person r committees).
- L05 `tree_degree_sum` and L23 `tree_edges`: v ≥ 1 in every pool; the path on v vertices is a tree.

So no draw makes these statements vacuous. In v2 the Lean kernel also checks
it: each lane's uniqueness proof `u` builds one structure that meets the
constraints (a spanning tree of the complete graph for L05 and L23, the
circulant of §9 F-6 checked d-regular by `decide +kernel` for L04, the cyclic
incidence above for L06) and applies both the record and the other value to
it. `u` does not check if no structure exists, so the linter rejects a vacuous
draw. The probe ran `u` on up to 20 draws per lane (§5.1), not on every draw. A
generator change that admits an empty constraint set (for example an odd v·d)
is requirement B-12 for any sibling stage.

## 7. Phrase classes

The production bank of STYLE.md §2.1 (42 `lean` phrases) applies. None of its
phrases names a statement or proof shape, so none is excluded here.

Family-specific exclusions for the production bank:

| phrase type | example | why |
|---|---|---|
| names a proof method | "Prove it in Lean by brute force.", "... using `decide`", "... by induction" | the method differs per lane (lemma, `decide`, induction) |
| asks for the counted set | "Formalize the set being counted in Lean." | the three closed-form lanes do not state a set |
| asks for a bound plus construction | "Prove the bound and give a construction in Lean." | fits only the extremal lanes |
| suggests the value is given | "Verify the count in Lean." | reads as checking a given value |
| names Mathlib | "Use Mathlib's derangement lemma." | only two lanes use it |

## 8. Beside-stage requirements

Requirements for a corrected sibling stage (R1); the old stage is not edited.
B-1 moves its lane to the sibling (status `beside`, with two design exemplars
in §5.2 L14); B-2 blocks one template (excluded). The others do not block the
tool record, so their lanes keep status `record`.

| id | lane | requirement for the sibling stage | blocks? | evidence |
|---|---|---|---|---|
| B-1 | 15.5 `domino_coloring_obstruction` | The sibling question states the region: a rectangle of lattice squares `0 ≤ x ≤ a`, `0 ≤ y ≤ b` with two named squares removed (the L14 lane block). The generator draws the region and labels it by one of two rules only: `possible` when the canonical tiling of §9 F-10 covers the region, `not possible` when the two colour counts differ. It rejects a draw where the counts are equal and the canonical tiling fails (such a region is tileable in most cases, but the canonical tiling does not find it, so no proof text exists for it). The old question gives only the two colour counts. Its answer is `possible` whenever the counts are equal, but equal counts are necessary, not sufficient, so `possible` is not a consequence of the question and no Lean statement pins it. | yes: status `beside` | `strategy.py:617` `possible = black == white`; seed 11: "decide whether 32 black and 32 white squares admit a domino tiling" → `possible`; [NONE-LANES-1](../NONE-LANES-1.md) §3: the region {(0,0), (0,3)} has one square of each colour and no tiling (A3, `dom_bal.lean`, kernel-checked) |
| B-2 | 15.1 `not_divisible_count` | Every template states the lower end of the range. Template 3 "how many integers at most {n} are not multiples of {d}?" counts an infinite set. | template 3 only: excluded | `strategy.py:202`; 46 of 149 lane draws in seeds 1-400 (seed 22: "Using the complement, how many integers at most 1 are not multiples of 5?") |
| B-3 | 15.5 `domino_coloring_obstruction` | The two verdicts are balanced. b and w are drawn independently from 8 values, so "not possible" is 114 of 131 draws. | covered by B-1 | lane dump, seeds 1-400 |
| B-4 | 15.6 `minimize_max_box_load`, 15.7 `some_box_at_least` | The two substages do not draw the same instance at the same seed from the same formula. | no | seed 2: 38 objects, 3 boxes → 13 in both |
| B-5 | 15.2 `tree_degree_sum`, 15.8 `tree_edges` | Not near-duplicates: 2(v − 1) and v − 1 over the same vertex pool. | no | `strategy.py:318`, `:917` |
| B-6 | 15.3 `lattice_paths`, 15.8 `perfect_matchings` | Check lines do not repeat the value: `... = 151,200/720 = 210 = 210 ✓`, `(10−1)!! = 945 = 945 ✓`. | no | seeds 16 (15.3), 27 (15.8) |
| B-7 | 15.8 `tree_colorings` | The check line checks the instance, not the 2-vertex case. | no | `strategy.py:957` |
| B-8 | 15.9 `rook_forbidden_diagonal` | The check line does not restate the answer (`check: rook_sum = 2,790 ✓`). | no | seed 30 |
| B-9 | several | Number agreement and articles: "1 boxes", "1 players", "1 vertices", "1 colors", "an 7×7 board", "an 6-element set", "at most 1 parts", "1 elements". | no | seeds 1 (15.6), 2, 19, 23 (15.8), 6 (15.9), 8, 15, 20 (15.3) |
| B-10 | 26 lanes | No empty ranges and no degenerate instances. Each lane block declares the draws that are degenerate for it (`degenerate:`, STYLE.md §6.4), for example an empty range, a 1-box or 0-object pigeonhole, a tree on fewer than 3 vertices, a start equal to the target, the same square twice, or an answer that equals a question number (2-regular graphs, one committee per person). Degenerate draws by lane in seeds 1-400: L01 28/149, L02 33/131, L03 21/120, L04 77/149, L05 31/131, L06 60/120, L07 32/149, L08 36/131, L09 52/120, L10 32/149, L11 21/131, L12 16/120, L13 9/149, L15 7/120, L16 38/149, L17 32/131, L18 42/120, L19 38/149, L21 25/120, L22 40/109, L23 23/100, L24 44/97, L25 13/94, L26 10/149, L27 33/131, L28 30/120 (L20 has none). The sibling generator does not draw them. | no | the `degenerate:` line of each lane block in §5.2; seeds 3 (15.1, "from 1 to 0"), 69 (15.5, "(0,0) and (0,0)"), 32 (15.5, "reach 1 from 1") |
| B-11 | 15.7 `duplicate_residue` | The question is grammatical ("What is the fewest integers forcing ..."). | no | seed 11 |
| B-13 | 15.1 `named_people_not_adjacent`, 15.3 `subsets_containing_marked_element`, 15.4 `monomer_domino_tilings` (D-74, maintainer go-ahead 2026-10-06) | The instance range is wider than the Lean kernel budget allows. The generator draws n up to 24, 80 and 28 (60% of draws at or under the Lean cap, so the exclude drops under half of a lane's draws, §6.4); `decide` stays within 10 s of kernel time only up to n = 7 (n! permutations), n = 14 (2^n subsets) and n = 11 (2^(n+1) cut sets). The Lean lane excludes the larger draws; the Python lane admits them. A sibling with a Lean statement that is not decided by enumeration would admit every draw. | no: Lean excludes n over the cap | lean_check.sh on the 3070, 2026-10-06 (import floor 3.4 s): `Equiv.Perm (Fin 8)` adjacency 90.0 s; powerset of `Icc 1 14` 9.7 s, of `Icc 1 15` 15.6 s; cut sets parts ≤ 2 at n = 11 8.3 s, n = 12 14.8 s; parts ≤ 3 at n = 11 10.0 s, n = 12 18.9 s (wall time each) |
| B-12 | 15.2, 15.8 forced-value lanes | The draw pool admits only constraint sets that some structure meets (§6); the sibling states this as a generator invariant with a test. Each lane's `u` already fails on a vacuous draw. | no | §6 |

## 9. Conventions decided

The pilot's conventions K-01 to K-15 are resolved in
[STYLE.md Appendix A.2](../STYLE.md#a2-lean-bands-9-30): K-01 to K-12, K-14 and
K-15 adopted, K-13 rejected (the guess is the DSL answer, commas kept), Q-1
rejected (one declaration, no `def`). K-08's `by_contra!` rule stands. The
family-specific conventions below are the ones STYLE.md does not fix.

| id | convention | reason | rejected alternative |
|---|---|---|---|
| F-1 | Statement class by question shape (pilot K-04, restated). **count**: filter card. **forced value**: binders plus hypotheses, statement `quantity = v` (F-2). **extremal**: `IsLeast`/`IsGreatest {v : ℕ \| ∃ config, ...} ?1`, or Mathlib's own extremal function. **guaranteed**: `IsGreatest {v : ℕ \| ∀ config, ... → ∃ ..., v ≤ ...} ?1`. **threshold** ("fewest N that forces P"): `IsLeast {v : ℕ \| P v} ?1`. **verdict**: a `P` / `¬ P` table. The set variable is `v` (STYLE.md §5.6). | Each class states exactly what the question asks and has a short canonical proof, and `IsLeast`/`IsGreatest` lanes get the one uniqueness proof `h.unique t`. v1 used the pair `P v ∧ ¬P (v − 1)` for thresholds, which needs the literal v − 1 in the signature; the v2 template language has no slot for it (§10 Q-5). `IsLeast` needs a counterexample for every smaller v; one witness text over the set variable v does it (identity map for L20, capped fill for L21), and the records are shorter or 12 tokens longer (L20 369 → 348, L21 299 → 311). | the v1 pair `P v ∧ ¬P (v − 1)`; the `N ≤ ∑ f` reading of "N objects" |
| F-2 | A forced-value lane puts the object in the signature: `(G : SimpleGraph (Fin v)) [DecidableRel G.Adj] (h1 : ...)`, or `(n : ℕ) (M : Finset (Fin c × Fin n)) (h1 : ...) (h2 : ...)`, and states `quantity = v`. | STYLE.md §5.2: every given the question states is a hypothesis, `h1, h2, ...` from the signature on. It also removes the `intro` line. | the pilot's `∀ (G ...) [...], constraints → ...` statement (same meaning, one more tactic line, anonymous hypotheses) |
| F-3 | A size derived from question literals is written as the expression, not its value: `Fin ({r} + {u})`, `Fin ({n} + 1)`, `Finset.range ({f} + 1)`. The ambient set of a partial-sum encoding is `Finset.Icc 0 {n}`, which needs no arithmetic. | The statement then transcribes the question; a precomputed size is a hidden computation (the Lean form of STYLE.md §4.3's "a bound is written as code"). | `Fin 10`, `Fin 5`, `Finset.range 11` |
| F-4 | A sequence of parts summing to n (tilings, compositions) is encoded by its set of partial sums s ⊆ `Finset.Icc 0 n`: `0 ∈ s ∧ n ∈ s ∧ ∀ n ∈ s, n < N → n + 1 ∈ s ∨ ... ∨ n + p ∈ s` with p the largest part. | One encoding for one kind of object across L10 and L11. It is the only kernel-cheap encoding found for L11 (3.2 s at n = 10, against 108 s for part sequences). | part sequences `Fin k → Fin p` summed over k (L10 in the pilot; 108 s for L11); a recurrence `def` (one declaration only) |
| F-5 | Bound-variable names STYLE.md §5.2 leaves open: `f` for a function (a box load, a step sequence, a partition tuple, a residue assignment), `s` for a finite set, `e` for an element of a product type, `M` for an incidence set, `G` for a graph, `σ` for a permutation. A proof-term `fun` binder carries its type like a statement binder (`fun (f : Fin 3 → ℕ) h1 => ?_`); names that `intro`, `rintro` and `obtain` bind take their types from the goal. | One name per role; typed lambdas remove the last untyped binders. | the pilot's mixed `a`, `p`, `x`, `c`, `q`, `v` names; untyped proof lambdas |
| F-6 | The bounded-degree and regular-graph witness is one circulant for every (v, d): `SimpleGraph.fromRel (fun i j : Fin v => 2 * ((j.val + v - i.val) % v) ≤ d ∨ (d % 2 = 1 ∧ i.val < v / 2 ∧ j.val = i.val + v / 2))`. Each vertex is joined to the ⌊d/2⌋ next vertices on each side of a cycle, and for odd d also to the opposite vertex. It is d-regular when v·d is even and d < v, and for d = v − 1 it is the complete graph. | One proof text per lane (STYLE.md §8.4) in place of v1's five-row table (⊥, a matching, a cycle, a cycle plus diameters, ⊤). Checked by `decide +kernel` on every probe draw of L18 and L04 (`u`), including v = 24, d = 23. The largest L18 record grows 326 → 356 tokens, because the literal relation is longer than `⊤`. | the v1 table keyed by (v, d) |
| F-7 | A coercion from `Fin` to ℕ is written `.val`, never `(x : ℕ)`. | One spelling. | the pilot's mix of `(σ 0 : ℕ)` (L03) and `(a i).val` (L09) |
| F-8 | `wording:` numbers (STYLE.md §8.4.1), exempt from L30/L31: in L08 `lattice_paths` the 0 of the origin `(0,0)` (the start of every path, which the step encoding states), and in L12 `generating_function_two_coin_partitions` the 1 of 1/((1−x)(1−x²)) (the part size 1, which the term `a` states). | Each number is structure, not a given: no instance changes it, and writing it into the statement would add a term the encoding does not need. | a statement that carries the origin as coordinates; a `1 * a` term |
| F-9 | The balanced fill for N objects in b boxes is `(N + i) / b` for box i (Hermite's identity: the loads sum to N and differ by at most 1). | One text for every N and b, and no dead branch when b divides N (REVIEW-1 m-9). The largest L19 record shrinks 338 → 331 tokens. | v1's `if i.val < r then q + 1 else q`; the constant witness `fun _ => q` when r = 0 (two texts for one lane) |
| F-10 | The canonical domino tiling (L14): scan the squares of the region in lexicographic order (x, then y); cover the first uncovered square by the upward domino if its upper square is in the region and uncovered, else by the rightward one; write the set of dominoes in that order. The sibling admits `possible` only when this scan covers the region (§8 B-1). | Many tilings exist; the target must be one of them, and the scan fixes it from the region alone. | a search over tilings (non-unique); Gomory's theorem as a Mathlib lemma (not in Mathlib) |

## 10. Open questions for the maintainer

1. **Closed-form lanes (L24, L25; L28 until W-15).** STYLE.md A.2 (proof-machinery C-14)
   admits an arithmetic shadow in bands 9-30 as `record` with the shadow named.
   These records check the DSL's own formula, not the count. Answered for L28
   and L25 (F-8): they count the objects now; L24 `tree_colorings` is accepted
   debt (maintainer 2026-10-05). They teach
   Lean syntax and the value, not formalization. Keep them, or set them to
   `none`?
2. **L03 close to the budget.** `named_people_not_adjacent` at n = 7 used 7.4 s
   and 8.0 s of kernel time in two runs, against the 10 s budget. A loaded pool
   machine could exceed it. Accept, or cap the sibling stage at n = 6 (about 1 s)?
3. **Encoded counts.** L08-L11 count an encoding (Bool step sequences, antitone
   tuples, partial-sum sets). The encoding is fixed per lane (§6, F-4), but the
   model has to learn it; a faithful statement over Mathlib's `Composition` or
   `Nat.Partition` does not reduce in the kernel. Is the encoding acceptable as
   "faithful"?
4. **Degenerate share (L04, L06).** L04 `regular_graph_edges` has 77 of 149
   draws degenerate (degree 0 or 2: the answer is 0 or the vertex count) and
   L06 `committee_incidence` 60 of 120 (the answer equals a question number).
   STYLE.md §6.4 asks that most instances be clean, but its status rules do not
   say what a lane with clean templates and a degenerate majority is. Both stay
   `record` here; the admitted draws are clean. Is a floor needed (for example
   `beside` when more than half the draws are degenerate)?
5. **Threshold form.** STYLE.md's threshold form `P v ∧ ¬P (v − 1)` needs the
   literal v − 1 in the signature, and the v2 template language has no slot
   for it. L20 and L21 use `IsLeast` (§9 F-1). A STYLE amendment is proposed in
   the report.

## 11. Not verified

- The v2 probe (§5.1) ran each lane's `t` and `u` on up to 20 admitted draws of
  seeds 1-400, not on every draw. The file's renderer computed the DSL answer
  on all 2,701 admitted draws (0 mismatches); that checks the templates'
  values, not their proofs.
- The existence checks of §6 are Python constructions over the full pools; the
  kernel checks them only through `u` on the probe draws.
- Kernel times come from the shared 3070 under load from other agents; the pool
  machine and LeanInteract's REPL may give different times. L03 at n = 7 is the
  one lane near the 10 s budget (§10 Q-2).
- Admission rules (the B-2 template exclusion and the `degenerate:`
  predicates) exist only as lane-block predicates; no admission code exists.
- The L14 sibling generator does not exist. Its two records are design
  exemplars on hand-chosen regions; the canonical tiling of §9 F-10 was written
  by hand for the positive exemplar and not produced by code.
- No compiler exists; the bodies are rendered by a scratch script for this
  file, and the linter proves each one kernel-checks and pins its value.
- **W2A (STYLE.md v2.1, 2026-09-26).** One change: the coverage notes of
  15.2 `regular_graph_edges` and `committee_incidence` state the degenerate
  count in the form L66 reads (`77/149`, `60/120`; §12.1 step 17). No record
  changed. Lint: `lint_records.py --jobs 2 band-15-combinatorics/strategy.md`
  prints SUMMARY PASS, violations 0, exit 0.
