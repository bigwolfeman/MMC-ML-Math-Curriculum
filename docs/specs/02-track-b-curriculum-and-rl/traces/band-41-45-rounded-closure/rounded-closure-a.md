# Trace family: rounded_closure (bands 41-45: maps, Catalan objects, double counting, recurrences, inequality gaps)

Status: written to [STYLE.md](../STYLE.md) v3.0 (2026-10-17, W-RC41); the `lint_records.py` result is in the W-RC41 gate file.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Contract: [STYLE.md](../STYLE.md). Author: W-RC41 (Spec 03 stage building, T-703). Date: 2026-10-17. Measured at `b857be1` (working tree), SmolLM2-135M tokenizer, seeds 1-400, difficulty 1.0.

Op lanes: migrated

Every lane block of this file is an op lane (STYLE v3.0 §8.5). The Lean ops
are in `ops/lean_closure_a.py` and the Python ops in `ops/closure_a.py` (both
W-RC41). Six lanes reuse an op of another module, because the concept is the
same (STYLE §5.6): 41.4 `catalan` (paths and binary trees) of `arith.py`, 42.3
`pigeonhole_guaranteed_load` and 42.6 `triangle_free_max_edges` of
`lean_counting.py`, 42.4 `cycle_colorings` and 43.4 `necklaces` of
`counting.py`, and 45.2 `sum_product_square_sum` of `lean_meta.py`. Each op
computes the value from the question's numbers and refuses a guess that is not
that value. A Lean op also refuses numbers that are not an instance of the
object it states (`op_arg_type`): a table with two colliding pairs, a
recurrence that is not a_n = a_{n−1} + a_{n−2}, a 0/2 matrix, a pair that is
not smoothed to the equal pair.

The questions of these bands write their data in prose (`f=[2,3,1,0,4] on
\{0..4\}`, `a_0=0, a_1=3`, `p=a+b=−4`) and hold no `$...$` span, so every op
reads question numbers (`nN`) and structures (`dN`) and checks that each fixed
number of the stage's object is the one the question writes (the 1 of
`n=a+b+1`, the 4 of `4ab`, the 2 of `2ab`).

Bands 46-49 of the same generator family are W-RC46's file; this file does
not change them.

**Result.** 30 lanes. 25 `record` (20 Lean, 5 Python), 0 `beside`, 5 `none`
(2 of them `reader gap`).

## 1. Substages covered

Every stage is one builder of `src/olympiad_data/generators/rounded_closure_bandc.py`
(through `rounded_closure.py`), one generator `rounded_closure_<band>_<k>` with
one lane, and every lane is its own template group. The spin frames
(`rounded_closure_bandc.spin`) all state the question core, so no lane has an
`exclude:` line.

| id | name | tool | question | answer (seed 1) | what the record states or prints |
|---|---|---|---|---|---|
| 41.1 | bijection and inverse maps | Lean | f⁻¹(k) of a table, or a collision witness | `1` | `Function.Bijective f ∧ ∀ i, f i = k ↔ i.val = ?1`, or `¬ (∃ v, …) ∧` the one colliding pair |
| 41.2 | involutions and parity pairings | none | "report fixed points and transposition pairs" | `fixed=0;pairs=2` | §4 |
| 41.3 | encoding and decoding maps | Lean | strings of length L over a letters (adjacent letters distinct, when stated) | `6` | `Fintype.card (Fin L → Fin a)`, or the `Finset.filter` of the maps with s i ≠ s (i + 1) |
| 41.4 | Catalan object models | Python | brackets, Dyck paths, triangulations, binary trees, non-crossing matchings | `429` | `math.comb`, `sympy.binomial`, `sympy.catalan` forms of C_n |
| 41.5 | lattice path reflection | Python | paths below the diagonal, total minus reflected-bad | `2244` | C(u + r, u) − C(u + r, u − 1) by `math.comb` or `sympy.binomial` |
| 41.6 | combinatorial modeling assembly | Lean | n = a + b + 1, then balanced brackets with n pairs | `429` | `Fintype.card {p : DyckWord // p.semilength = a + b + 1}` |
| 42.1 | incidence double counting | Lean | ones of a 0/1 matrix from its row sums | `4` | the ones of every 0/1 matrix with those row sums, by `Finset.card_filter` |
| 42.2 | graph degree and extremal bounds | none | "decide whether a d-regular graph exists" | `feasible,m=4` | §4 |
| 42.3 | pigeonhole | Lean | the load some box must reach | `3` | the 15.7 `IsGreatest` form |
| 42.4 | coloring obstruction (cycle) | Python | proper k-colorings of a cycle | `66` | the chromatic polynomial, a count over `itertools.product` (the one enumeration: the question asks to count colorings), closed walks, the `.trace()` of a `sympy.Matrix` power (W-LIBFIRST, 2026-11-07: it replaced the flat slice `[::k + 1]` of the power) |
| 42.5 | expectation witness | Lean | the least value at least the average | `10` | `IsLeast {x ∈ S \| Σ/n ≤ x}` |
| 42.6 | extremal construction (Turán) | Lean | most edges of a triangle-free graph on n vertices | `342` | `SimpleGraph.extremalNumber n (⊤ : SimpleGraph (Fin 3))` |
| 43.1 | generating function products | none | a coefficient of f·g from coefficient lists | `16` | §4 |
| 43.2 | recurrence from denominator | Lean | a_k for a_n = a_{n−1} + a_{n−2} | `15` | `a k` for every sequence with the stated start and recurrence |
| 43.3 | Catalan and ballot extraction | Lean | C_n by the ballot identity | `58786` | `C(2n, n) − C(2n, n + 1) = catalan n ∧ catalan n = ?1` |
| 43.4 | Burnside fixed points (necklaces) | Python | necklaces of n beads in k colors under rotation | `88725` | Burnside over `math.gcd`, over `sympy.divisors` and `sympy.totient`, least rotations |
| 43.5 | partitions into bounded parts | Python | partitions of n into parts ≤ m | `3` | counts over `itertools.combinations_with_replacement` and `itertools.product` |
| 43.6 | generating function assembly | Lean | unroll the recurrence, then balanced brackets with a_5 pairs | `1430` | `Fintype.card {p : DyckWord // p.semilength = a 5}` |
| 44.1 | normalization choices | Lean | the largest share after normalizing by the total | `5/7` | `IsGreatest {v : ℚ \| ∃ i, v = w i / ∑ j, w j}` |
| 44.2 | AM-GM legality and equality | Lean | the gap (a + b)² − 4ab | `1` | the gap at the stated a, b |
| 44.3 | Cauchy and Engel form | Lean | the Engel gap a²/x + b²/y − (a + b)²/(x + y) | `1/12` | the gap at the stated values over ℚ |
| 44.4 | Jensen preconditions | Lean | the Jensen gap of t² | `1/4` | `(f a + f b) / 2 - f ((a + b) / 2)` for every f with f t = t² |
| 44.5 | sign-aware gates | Lean | multiply a < b by m | `16>−4` | both products and their order (`<` or `>`) |
| 44.6 | SOS residual | Lean | complete the square of a prose polynomial | `−1` | `∀ x : ℝ, x ^ 2 + p * x + q = (x + p / 2) ^ 2 + ?1` with the question's p and q (W-READ2) |
| 45.1 | equality ledger first | Lean | the least a² + b² under a + b = s | `648` | `IsLeast {v : ℝ \| ∃ a b : ℝ, a + b = s ∧ v = a ^ 2 + b ^ 2}` |
| 45.2 | uvw and pqr reductions | Lean | a² + b² from p = a + b, q = ab | `14` | the 18.x `sum_product_square_sum` form |
| 45.3 | smoothing pair moves | Lean | the drop in Σ squares when a pair is smoothed | `2` | the drop at the stated pairs |
| 45.4 | boundary attainment | Lean | the max of a prose linear f on an interval | `4@lo` | `IsGreatest (f '' D) ?1 ∧ {t ∈ D \| f t = ?1} = {e}` with f and D = `Set.Icc lo hi` bound; e is the end the outcome names (W-READ2) |
| 45.5 | rearrangement | Lean | the sorted and the reversed dot products | `same=38;rev=22` | `∑ i, a i * b i = ?1 ∧ ∑ i, a i * b (Fin.rev i) = ?2` |
| 45.6 | inequality proof assembly II | Lean | a² + b² − 2ab from p, q | `12` | the same form as 45.2, for the gap |

```coverage
stages: 41.1 41.2 41.3 41.4 41.5 41.6 42.1 42.2 42.3 42.4 42.5 42.6 43.1 43.2 43.3 43.4 43.5 43.6 44.1 44.2 44.3 44.4 44.5 44.6 45.1 45.2 45.3 45.4 45.5 45.6
stage | lane | tool | status | note
41.1 | rounded_closure_41_1 | lean | record | 22 answers, 361 instances, modal `2` 19%; leak 358/400 is the index of a table that lists every index (§5)
41.2 | rounded_closure_41_2 | lean | none | the question asks to report the fixed points and the transposition pairs, the answer is their two counts `fixed=k;pairs=m` (400/400 draws, one template), so the answer is one of two readings (§8 B-1)
41.3 | rounded_closure_41_3 | lean | record | degenerate: the a=6, L=5 adjacent≠ instance, 7776 maps past the kernel budget (6/400, §8 B-4); 33 answers, 20 instances, modal 7%
41.4 | rounded_closure_41_4 | python | record | 24 answers, 85 instances, modal 6%; Lean cannot state 3 of the 5 objects (no triangulation, non-crossing matching or lattice path in Mathlib, §2)
41.5 | rounded_closure_41_5 | python | record | 181 answers, 190 instances, modal 2%; Lean has no lattice path, and a step-list statement enumerates C(u + r, u) paths (§2)
41.6 | rounded_closure_41_6 | lean | record | 24 answers, 186 instances, modal 6%
42.1 | rounded_closure_42_1 | lean | record | 14 answers, 165 instances, modal 14%
42.2 | rounded_closure_42_2 | lean | none | the question asks only whether the graph exists, the answer adds the edge count `m` (210/400) or the degree sum `nd` (190/400), which no word of the question asks for (§8 B-2)
42.3 | rounded_closure_42_3 | lean | record | 4 answers, 78 instances, modal 26%
42.4 | rounded_closure_42_4 | python | record | 150 answers, 166 instances, modal 6%; no chromatic polynomial in Mathlib, and a coloring count is decided over k^n maps (12^24 at the largest draw, §2)
42.5 | rounded_closure_42_5 | lean | record | 11 answers, 394 instances, modal 16%; leak 400/400 is the listed value the average selects (§5)
42.6 | rounded_closure_42_6 | lean | record | 171 answers, 171 instances, modal 2%
43.1 | rounded_closure_43_1 | lean | none | the question does not say whether a coefficient list starts at the constant term; the descending reading changes the answer on 306/400 draws (§8 B-3)
43.2 | rounded_closure_43_2 | lean | record | 21 answers, 36 instances, modal 12%
43.3 | rounded_closure_43_3 | lean | record | 38 answers, 38 instances, modal 5%
43.4 | rounded_closure_43_4 | python | record | 138 answers, 139 instances, modal 2%; Mathlib has no necklace count, and the orbit count runs over k^n colorings (10^20 at the largest draw, §2)
43.5 | rounded_closure_43_5 | python | record | 22 answers, 33 instances, modal 15%; the kernel does not reduce `Nat.Partition.restricted` (decide +kernel stuck at the Decidable instance, probe p5, §2)
43.6 | rounded_closure_43_6 | lean | record | 32 answers, 52 instances, modal 6%
44.1 | rounded_closure_44_1 | lean | record | 51 answers, 244 instances, modal 16%
44.2 | rounded_closure_44_2 | lean | record | 9 answers, 78 instances, modal `0` 31% (a = b)
44.3 | rounded_closure_44_3 | lean | record | 128 answers, 316 instances, modal 7%
44.4 | rounded_closure_44_4 | lean | record | 11 answers, 113 instances, modal `0` 30% (a = b)
44.5 | rounded_closure_44_5 | lean | record | degenerate: the multiplier m = 1, whose answer is the question's own a<b (52/400, §8 B-6); 268 answers, 283 instances, modal 1%
44.6 | rounded_closure_44_6 | lean | record | degenerate: p = 0, where the residual is the stated q, a copy (27/400, §8 B-5); W-READ2: `declare: prose=bare` reads the polynomial (e1); 40 answers, 147 instances, modal `−5/4` 6%
45.1 | rounded_closure_45_1 | lean | record | 172 answers, 172 instances, modal 2%
45.2 | rounded_closure_45_2 | lean | record | 72 answers, 179 instances, modal 5%
45.3 | rounded_closure_45_3 | lean | record | 11 answers, 65 instances, modal 24%
45.4 | rounded_closure_45_4 | lean | record | W-READ2: the function head with its domain `on [lo,hi]` (e1); 75 answers, 380 instances, modal `1@hi` 4%
45.5 | rounded_closure_45_5 | lean | record | 305 answers, 377 instances, modal 1%
45.6 | rounded_closure_45_6 | lean | record | 45 answers, 179 instances, modal 6%
```

Counts: 30 rows; 27 `record` (22 Lean, 5 Python), 0 `beside`, 3 `none`. The census numbers are over the draws of seeds 1-400 that the lane's predicates keep: distinct answers, distinct instances (the tuple of the question's numbers) and the share of the most common answer.

## 2. Tool

Bands 41-45 are in bands 31-84 (STYLE.md §6.1): a lane is `lean` when it
passes the probe, else `python`. Each lane is its own template group, so the
tool is per lane. The probes ran on the 3070 through
`scripts/trace_design/lean_check.sh` (Mathlib `fabf563`), files in
`ignored/spec03/w-rc41/lean/`.

The 20 Lean lanes state the question's object, not an arithmetic shadow of
it: Dyck words through `DyckWord.card_dyckWord_semilength_eq_catalan` (F-8,
as 15.13), `Function.Bijective` of the table, the maps `Fin L → Fin a` for
strings, every 0/1 matrix with the given row sums, every sequence that
satisfies the recurrence, Mathlib's `catalan`, the Turán number through
`SimpleGraph.extremalNumber`, `IsLeast` and `IsGreatest` for the extrema.
44.2-44.4, 45.3 and 45.6 ask for a gap at stated numbers, which is a value, so
the statement is that value (as 18.1 `square_gap`). Uniqueness: a closed
equation or an extremum pins its hole (STYLE §5.4); a statement with binders
gets `u` from a witness (the table itself, the sequence `Nat.rec` builds from
the two start values, the matrix whose row i holds d_i ones, the roots of
z² − sz + p).

Five lanes are Python. Each failed a probe:

- **41.4** draws five Catalan objects in one lane. Mathlib has the Dyck words
  and the binary trees (`treesOfNumNodesEq_card_eq_catalan`), but no
  triangulation of a polygon, no non-crossing matching and no lattice path:
  on the 3070 checkout, `grep -rli triangulat Mathlib/Combinatorics` finds
  only the docstring line 21 of `Catalan/Basic.lean`, and
  `grep -rli 'noncrossing\|non-crossing' Mathlib` finds nothing. One lane block
  has one tool, so the lane cannot be Lean for 3 of its 5 objects.
- **41.5** counts paths below the diagonal. Mathlib has no lattice path type,
  and a statement over step lists makes the kernel enumerate C(u + r, u)
  paths (C(44, 15), about 2.3·10¹¹, at up = 15, right = 29). The identity
  C(u + r, u) − C(u + r, u − 1) alone is the arithmetic shadow the probe
  rejects.
- **42.4**: Mathlib has no chromatic polynomial (`grep -rl chromaticPolynomial
  Mathlib`: 0 files), and a statement over the colorings of the cycle graph is
  decided over k^n maps, 12^24 at the largest draw.
- **43.4**: Mathlib has Burnside's lemma
  (`MulAction.sum_card_fixedBy_eq_card_orbits_mul_card_group`) but no
  necklace count, and the orbit count runs over k^n colorings (10^20 at the
  largest draw).
- **43.5**: Mathlib states the object (`Nat.Partition.restricted n (· ≤ m)`),
  but the kernel does not reduce it. Probe `p5.lean`, `(Nat.Partition.restricted
  5 (· ≤ 2)).card = 3`: `decide +kernel` fails with "Reduction got stuck at
  the `Decidable` instance … card.beq 3", `rfl` fails ("not definitionally
  equal"), and `simp [Nat.Partition.restricted]; decide` gets stuck the same
  way. A count of multiplicity vectors would be a shadow, not the partition.

The Python lanes teach `math.comb`, `sympy.binomial`, `sympy.catalan`,
`itertools.product`, `itertools.combinations_with_replacement`, `math.gcd`,
`sympy.divisors`, `sympy.totient` and `sympy.Matrix` powers; the draw key
picks one of 2 or 3 programs per draw (§6).

**The 41.3 kernel cap.** The adjacent-letters count is decided by the kernel
over every map `Fin L → Fin a`. Measured alone on the 3070 (`lean_ms` minus
the 3.6 s import floor of `p0.lean`): 5^5 = 3125 maps take 5.9 s (`p7.lean`),
6^5 = 7776 maps take 19.7 s (`p6.lean`), over the 10 s budget of STYLE §5.5.
The generator draws a ≤ 6 and L ≤ 5, so a = 6, L = 5 is the only instance over
the cap: the lane block drops it with `degenerate:` (6/400 draws, §8 B-4),
and the op refuses it too.

## 3. Tool records

**41.1.** Largest admitted record of seeds 1-400: seed 25, 247 tokens

```lane
stage: 41.1
lane: rounded_closure_41_1
tool: lean
kind: value verdict
type: int
type: not_bijection@$0,$1 => pattern
type: $0 => pattern
hole-type: ℕ
wording: 0
op: len(n) == 6 => inverse_or_collision(d1, n6)
op: len(n) == 7 => inverse_or_collision(d1, n7)
op: len(n) == 8 => inverse_or_collision(d1, n8)
op: len(n) == 9 => inverse_or_collision(d1, n9)
```

```record
stage: 41.1
lane: rounded_closure_41_1
seed: 25
source: sampler
tool: lean
kind: value
tokens: 247
---
Task (bijection and Inverse Maps): Return f⁻¹ at the query, or a collision witness. Inputs: f=[5,4,6,2,1,0,6] on \{0..6\}, query k=0.
<|tool|>lean
import Mathlib
theorem t (f : Fin 7 → Fin 7) (h1 : f = ![5, 4, 6, 2, 1, 0, 6]) : ¬ (∃ v : ℕ, Function.Bijective f ∧ ∀ i : Fin 7, f i = 0 ↔ i.val = v) ∧ ∀ i j : Fin 7, i < j → (f i = f j ↔ i.val = 2 ∧ j.val = 6) := by
  subst h1
  refine ⟨?_, by decide +kernel⟩
  rintro ⟨-, h2, -⟩
  exact absurd h2.1 (by decide +kernel)
<|/tool|>
<|A|>not_bijection@2,6<|/A|><|endoftext|>
```
```record
stage: 41.1
lane: rounded_closure_41_1
seed: 1
source: sampler
tool: lean
kind: value
tokens: 138
---
Bijection and inverse maps — Return f⁻¹ at the query, or a collision witness. With f=[2,3,1,0,4] on \{0..4\}, query k=3.
<|tool|>lean
import Mathlib
theorem t (f : Fin 5 → Fin 5) (h1 : f = ![2, 3, 1, 0, 4]) : Function.Bijective f ∧ ∀ i : Fin 5, f i = 3 ↔ i.val = 1 := by
  subst h1
  decide +kernel
<|/tool|>
<|A|>1<|/A|><|endoftext|>
```

**41.3.** Largest admitted record of seeds 1-400: seed 63, 115 tokens

```lane
stage: 41.3
lane: rounded_closure_41_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: search('adjacent≠', q) => adjacent_distinct_strings(n1, n2)
op: string_count(n1, n2)
degenerate: search('adjacent≠', q) and n[0] == 6 and n[1] == 5
```

```record
stage: 41.3
lane: rounded_closure_41_3
seed: 63
source: sampler
tool: lean
kind: value
tokens: 115
---
Task (encoding and Decoding Maps): Count the admissible strings. Inputs: alphabet a=5, length L=5, adjacent≠.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter fun s : Fin 5 → Fin 5 => ∀ i j : Fin 5, i.val + 1 = j.val → s i ≠ s j).card = 1280 := by
  decide +kernel
<|/tool|>
<|A|>1280<|/A|><|endoftext|>
```

**41.4.** Largest admitted record of seeds 1-400: seed 222, 108 tokens

```lane
stage: 41.4
lane: rounded_closure_41_4
tool: python
kind: value
type: int
op: search('brackets: ', q) => bracket_sequences(n1, n2)
op: search('paths [(]', q) => catalan(n3)
op: search('convex polygon', q) => polygon_triangulations(n1)
op: search('binary trees', q) => catalan(n1)
op: search('non-crossing matchings', q) => noncrossing_matchings(n1)
```

```record
stage: 41.4
lane: rounded_closure_41_4
seed: 222
source: sampler
tool: python
kind: value
tokens: 108
---
Task (catalan Object Models): Count the objects of the stated Catalan family. Inputs: paths (0,0)→(6,6), weakly below y=x.
<|tool|>python
import itertools
print(sum(1 for s in itertools.product((1, -1), repeat=2 * 6) if sum(s) == 0 and all(sum(s[:i]) >= 0 for i in range(2 * 6))))
<|/tool|>
<|A|>132<|/A|><|endoftext|>
```
```record
stage: 41.4
lane: rounded_closure_41_4
seed: 2
source: sampler
tool: python
kind: value
tokens: 60
---
Catalan Object Models. Count the objects of the stated Catalan family. Given brackets: n=4 pairs, length 8.
<|tool|>python
import math
print(math.comb(8, 4) // (4 + 1))
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```
```record
stage: 41.4
lane: rounded_closure_41_4
seed: 4
source: sampler
tool: python
kind: value
tokens: 75
---
Catalan Object Models. Count the objects of the stated Catalan family. Given convex polygon, sides=12, triangulations.
<|tool|>python
import math
print(math.comb(2 * (12 - 2), 12 - 2) // (12 - 1))
<|/tool|>
<|A|>16796<|/A|><|endoftext|>
```
```record
stage: 41.4
lane: rounded_closure_41_4
seed: 16
source: sampler
tool: python
kind: value
tokens: 69
---
Catalan object models — Count the objects of the stated Catalan family. With binary trees, 14 internal nodes.
<|tool|>python
import math
print(math.comb(2 * 14, 14) // (14 + 1))
<|/tool|>
<|A|>2674440<|/A|><|endoftext|>
```
```record
stage: 41.4
lane: rounded_closure_41_4
seed: 1
source: sampler
tool: python
kind: value
tokens: 78
---
Catalan Object Models. Count the objects of the stated Catalan family. Given non-crossing matchings, 14 points.
<|tool|>python
import math
print(math.comb(14, 14 // 2) - math.comb(14, 14 // 2 + 1))
<|/tool|>
<|A|>429<|/A|><|endoftext|>
```

**41.5.** Largest admitted record of seeds 1-400: seed 288, 103 tokens

```lane
stage: 41.5
lane: rounded_closure_41_5
tool: python
kind: value
type: int
op: ballot_paths(n1, n2)
```

```record
stage: 41.5
lane: rounded_closure_41_5
seed: 288
source: sampler
tool: python
kind: value
tokens: 103
---
Task (lattice Path Reflection Atoms): Count paths that never rise above the diagonal (total minus reflected-bad). Inputs: up=16, right=30.
<|tool|>python
import sympy
print(sympy.binomial(16 + 30, 16) - sympy.binomial(16 + 30, 16 - 1))
<|/tool|>
<|A|>479755088010<|/A|><|endoftext|>
```

**41.6.** Largest admitted record of seeds 1-400: seed 116, 160 tokens

```lane
stage: 41.6
lane: rounded_closure_41_6
tool: lean
kind: value
type: int
hole-type: ℕ
op: dyck_word_count_sum(n1, n2, n3)
```

```record
stage: 41.6
lane: rounded_closure_41_6
seed: 116
source: sampler
tool: lean
kind: value
tokens: 160
---
Task (combinatorial Modeling Assembly): Derive n, then count balanced brackets with n pairs. Inputs: a=20, b=5; brackets n=a+b+1.
<|tool|>lean
import Mathlib
theorem t : Fintype.card {p : DyckWord // p.semilength = 20 + 5 + 1} = 18367353072152 := by
  rw [DyckWord.card_dyckWord_semilength_eq_catalan, catalan_eq_centralBinom_div]
  decide +kernel
<|/tool|>
<|A|>18367353072152<|/A|><|endoftext|>
```

**42.1.** Largest admitted record of seeds 1-400: seed 35, 311 tokens

```lane
stage: 42.1
lane: rounded_closure_42_1
tool: lean
kind: value
type: int
hole-type: ℕ
op: incidence_ones_count(n1, n2, d1)
```

```record
stage: 42.1
lane: rounded_closure_42_1
seed: 35
source: sampler
tool: lean
kind: value
tokens: 311
---
Task (incidence Double Counting): Count incidences (ones) in the 0/1 matrix from its row sums. Inputs: row_degrees=[3,2,3,2].
<|tool|>lean
import Mathlib
theorem t (c : ℕ) (M : Matrix (Fin 4) (Fin c) ℕ) (h1 : ∀ (i : Fin 4) (j : Fin c), M i j = 0 ∨ M i j = 1) (h2 : ∀ i : Fin 4, ∑ j, M i j = ![3, 2, 3, 2] i) : (Finset.univ.filter fun p : Fin 4 × Fin c => M p.1 p.2 = 1).card = 10 := by
  rw [Finset.card_filter, Fintype.sum_prod_type]
  have h3 : ∀ (i : Fin 4) (j : Fin c), (if M i j = 1 then 1 else 0) = M i j := fun (i : Fin 4) (j : Fin c) => by
    rcases h1 i j with h4 | h4 <;> simp [h4]
  simp [h3, h2, Fin.sum_univ_succ]
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

**42.3.** Largest admitted record of seeds 1-400: seed 6, 315 tokens

```lane
stage: 42.3
lane: rounded_closure_42_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: pigeonhole_guaranteed_load(n1, n2)
```

```record
stage: 42.3
lane: rounded_closure_42_3
seed: 6
source: sampler
tool: lean
kind: value
tokens: 315
---
Task (pigeonhole with Residues and Intervals): Some box holds at least how many objects? Inputs: objects=18, boxes=7.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∀ f : Fin 7 → ℕ, ∑ i : Fin 7, f i = 18 → ∃ i : Fin 7, v ≤ f i} 3 := by
  refine ⟨fun (f : Fin 7 → ℕ) h1 => ?_, fun (v : ℕ) h2 => ?_⟩
  · by_contra! h3
    have h4 := Finset.sum_le_sum (fun (i : Fin 7) (_ : i ∈ Finset.univ) => Nat.succ_le_of_lt (h3 i))
    simp only [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul, Nat.succ_eq_add_one] at h4
    omega
  · obtain ⟨i, h5⟩ := h2 (fun i : Fin 7 => (18 + i.val) / 7) (by decide +kernel)
    omega
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

**42.4.** Largest admitted record of seeds 1-400: seed 92, 96 tokens

W-LIBFIRST (2026-11-07): `cycle_colorings` writes the chromatic polynomial of C_n, the closed walks as the `.trace()` of
the n-th power of K_k's adjacency matrix (it replaced the flat slice `[::k + 1]` of the power, written while `.trace`
was not a kept member), and one enumeration, the count over `itertools.product`: the lane's brute-force variant, kept
because the question asks to count the colorings (it steps aside above 10^5 colorings).

```lane
stage: 42.4
lane: rounded_closure_42_4
tool: python
kind: value
type: int
op: cycle_colorings(n1, n2)
```

```record
stage: 42.4
lane: rounded_closure_42_4
seed: 92
source: sampler
tool: python
kind: value
tokens: 96
---
Task (coloring Obstruction Proofs): Count proper k-colorings of the cycle. Inputs: cycle length=12, colors k=10.
<|tool|>python
import sympy
print((sympy.Matrix([[int(i != j) for j in range(10)] for i in range(10)]) ** 12).trace())
<|/tool|>
<|A|>282429536490<|/A|><|endoftext|>
```

**42.5.** Largest admitted record of seeds 1-400: seed 207, 166 tokens

```lane
stage: 42.5
lane: rounded_closure_42_5
tool: lean
kind: value
type: int
hole-type: ℚ
op: least_at_least_average(d1)
```

```record
stage: 42.5
lane: rounded_closure_42_5
seed: 207
source: sampler
tool: lean
kind: value
tokens: 166
---
Work the exact case. Give the least value that is at least the average. Setup: values=[11,11,10,4,12].
<|tool|>lean
import Mathlib
theorem t : IsLeast {x ∈ ({11, 11, 10, 4, 12} : Set ℚ) | (11 + 11 + 10 + 4 + 12) / 5 ≤ x} 10 := by
  refine ⟨by norm_num, ?_⟩
  rintro x ⟨rfl | rfl | rfl | rfl | rfl, h1⟩ <;> linarith
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

**42.6.** Largest admitted record of seeds 1-400: seed 345, 122 tokens

```lane
stage: 42.6
lane: rounded_closure_42_6
tool: lean
kind: value
type: int
hole-type: ℕ
op: triangle_free_max_edges(n1)
```

```record
stage: 42.6
lane: rounded_closure_42_6
seed: 345
source: sampler
tool: lean
kind: value
tokens: 122
---
Task (extremal Construction Assembly): Maximum edges of a triangle-free graph on n vertices. Inputs: n=200 vertices, triangle-free.
<|tool|>lean
import Mathlib
theorem t : SimpleGraph.extremalNumber 200 (⊤ : SimpleGraph (Fin 3)) = 10000 := by
  rw [SimpleGraph.extremalNumber_top, SimpleGraph.card_edgeFinset_turanGraph]
  decide +kernel
<|/tool|>
<|A|>10000<|/A|><|endoftext|>
```

**43.2.** Largest admitted record of seeds 1-400: seed 6, 288 tokens

```lane
stage: 43.2
lane: rounded_closure_43_2
tool: lean
kind: value
type: int
hole-type: ℕ
op: recurrence_term(n1, n2, n3, n4, n5, n6, n7)
```

```record
stage: 43.2
lane: rounded_closure_43_2
seed: 6
source: sampler
tool: lean
kind: value
tokens: 288
---
Task (recurrence from Denominator): Compute the recurrence term a_k. Inputs: a_0=2, a_1=1, a_n=a_{n−1}+a_{n−2}; find a_8.
<|tool|>lean
import Mathlib
theorem t (a : ℕ → ℕ) (h1 : a 0 = 2) (h2 : a 1 = 1) (h3 : ∀ n : ℕ, 2 ≤ n → a n = a (n - 1) + a (n - 2)) : a 8 = 47 := by
  have h4 := h3 2 (by norm_num)
  have h5 := h3 3 (by norm_num)
  have h6 := h3 4 (by norm_num)
  have h7 := h3 5 (by norm_num)
  have h8 := h3 6 (by norm_num)
  have h9 := h3 7 (by norm_num)
  have h10 := h3 8 (by norm_num)
  simp only [Nat.reduceSub] at h4 h5 h6 h7 h8 h9 h10
  omega
<|/tool|>
<|A|>47<|/A|><|endoftext|>
```

**43.3.** Largest admitted record of seeds 1-400: seed 129, 188 tokens

```lane
stage: 43.3
lane: rounded_closure_43_3
tool: lean
kind: value
type: int
hole-type: ℕ
op: catalan_ballot(n1, n2, n3, n4)
```

```record
stage: 43.3
lane: rounded_closure_43_3
seed: 129
source: sampler
tool: lean
kind: value
tokens: 188
---
Task (catalan and Ballot Extraction): Compute C_n by the ballot subtraction identity. Inputs: n=40 (ballot form C_n=\binom{2n}{n}−\binom{2n}{n+1}).
<|tool|>lean
import Mathlib
theorem t : Nat.choose (2 * 40) 40 - Nat.choose (2 * 40) (40 + 1) = catalan 40 ∧ catalan 40 = 2622127042276492108820 := by
  rw [catalan_eq_centralBinom_div]
  decide +kernel
<|/tool|>
<|A|>2622127042276492108820<|/A|><|endoftext|>
```

**43.4.** Largest admitted record of seeds 1-400: seed 92, 104 tokens

```lane
stage: 43.4
lane: rounded_closure_43_4
tool: python
kind: value
type: int
op: necklaces(n1, n2)
```

```record
stage: 43.4
lane: rounded_closure_43_4
seed: 92
source: sampler
tool: python
kind: value
tokens: 104
---
Task (burnside Fixed-Point Tables): Count distinct necklaces under rotation (Burnside). Inputs: beads n=14, colors k=10, rotation group.
<|tool|>python
import sympy
print(sum(sympy.totient(d) * 10 ** (14 // d) for d in sympy.divisors(14)) // 14)
<|/tool|>
<|A|>7142857857190<|/A|><|endoftext|>
```

**43.5.** Largest admitted record of seeds 1-400: seed 27, 108 tokens

```lane
stage: 43.5
lane: rounded_closure_43_5
tool: python
kind: value
type: int
op: bounded_partitions(n1, n2)
```

```record
stage: 43.5
lane: rounded_closure_43_5
seed: 27
source: sampler
tool: python
kind: value
tokens: 108
---
Task (partition Product Ledgers): Count partitions of n into parts of bounded size. Inputs: n=9, parts ≤ 9.
<|tool|>python
import itertools
print(sum(1 for c in itertools.product(*(range(9 // i + 1) for i in range(1, 9 + 1))) if sum(i * j for i, j in zip(range(1, 9 + 1), c)) == 9))
<|/tool|>
<|A|>30<|/A|><|endoftext|>
```

**43.6.** Largest admitted record of seeds 1-400: seed 70, 354 tokens

```lane
stage: 43.6
lane: rounded_closure_43_6
tool: lean
kind: value
type: int
hole-type: ℕ
op: dyck_word_count_recurrence(n1, n2, n3, n4, n5, n6, n7, n8)
```

```record
stage: 43.6
lane: rounded_closure_43_6
seed: 70
source: sampler
tool: lean
kind: value
tokens: 354
---
Task (generating Function Assembly): Unroll the recurrence, then count balanced brackets with a_5 pairs. Inputs: a_0=0, a_1=8, a_n=a_{n−1}+a_{n−2}; brackets n=a_5.
<|tool|>lean
import Mathlib
theorem t (a : ℕ → ℕ) (h1 : a 0 = 0) (h2 : a 1 = 8) (h3 : ∀ n : ℕ, 2 ≤ n → a n = a (n - 1) + a (n - 2)) : Fintype.card {p : DyckWord // p.semilength = a 5} = 2622127042276492108820 := by
  have h4 := h3 2 (by norm_num)
  have h5 := h3 3 (by norm_num)
  have h6 := h3 4 (by norm_num)
  have h7 := h3 5 (by norm_num)
  simp only [Nat.reduceSub] at h4 h5 h6 h7
  have h8 : a 5 = 40 := by omega
  rw [h8, DyckWord.card_dyckWord_semilength_eq_catalan, catalan_eq_centralBinom_div]
  decide +kernel
<|/tool|>
<|A|>2622127042276492108820<|/A|><|endoftext|>
```

**44.1.** Largest admitted record of seeds 1-400: seed 40, 205 tokens

```lane
stage: 44.1
lane: rounded_closure_44_1
tool: lean
kind: value
type: rational
hole-type: ℚ
op: largest_normalized_share(d1)
```

```record
stage: 44.1
lane: rounded_closure_44_1
seed: 40
source: sampler
tool: lean
kind: value
tokens: 205
---
Task (inequality Normalization Choices): Normalize by the total and give the largest share. Inputs: weights=[9,1,4].
<|tool|>lean
import Mathlib
theorem t (w : Fin 3 → ℚ) (h1 : w = ![9, 1, 4]) : IsGreatest {v : ℚ | ∃ i : Fin 3, v = w i / ∑ j, w j} (9 / 14) := by
  subst h1
  refine ⟨⟨⟨0, by norm_num⟩, by norm_num [Fin.sum_univ_succ]⟩, ?_⟩
  rintro x ⟨i, rfl⟩
  fin_cases i <;> norm_num [Fin.sum_univ_succ]
<|/tool|>
<|A|>9/14<|/A|><|endoftext|>
```

**44.2.** Largest admitted record of seeds 1-400: seed 21, 92 tokens

```lane
stage: 44.2
lane: rounded_closure_44_2
tool: lean
kind: value
type: int
hole-type: ℤ
op: sum_square_amgm_gap(n1, n2, n3)
```

```record
stage: 44.2
lane: rounded_closure_44_2
seed: 21
source: sampler
tool: lean
kind: value
tokens: 92
---
Task (aM-GM Legality and Equality): Compare (a+b)² with 4ab and give the gap. Inputs: a=3, b=7.
<|tool|>lean
import Mathlib
theorem t : ((3 : ℤ) + 7) ^ 2 - 4 * 3 * 7 = 16 := by
  norm_num
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

**44.3.** Largest admitted record of seeds 1-400: seed 305, 136 tokens

```lane
stage: 44.3
lane: rounded_closure_44_3
tool: lean
kind: value
type: rational
hole-type: ℚ
op: engel_gap(n1, n2, n3, n4)
```

```record
stage: 44.3
lane: rounded_closure_44_3
seed: 305
source: sampler
tool: lean
kind: value
tokens: 136
---
Task (cauchy and Engel Form): Give the Engel-form gap a²/x+b²/y−(a+b)²/(x+y). Inputs: a=2, b=5, x=5, y=4.
<|tool|>lean
import Mathlib
theorem t : (2 : ℚ) ^ 2 / 5 + 5 ^ 2 / 4 - (2 + 5) ^ 2 / (5 + 4) = 289 / 180 := by
  norm_num
<|/tool|>
<|A|>289/180<|/A|><|endoftext|>
```

**44.4.** Largest admitted record of seeds 1-400: seed 139, 136 tokens

```lane
stage: 44.4
lane: rounded_closure_44_4
tool: lean
kind: value
type: rational
hole-type: ℚ
op: jensen_square_gap(n1, n2)
```

```record
stage: 44.4
lane: rounded_closure_44_4
seed: 139
source: sampler
tool: lean
kind: value
tokens: 136
---
Task (jensen and Tangent Preconditions): Give the Jensen gap for the convex square. Inputs: convex f(t)=t², a=−5, b=4.
<|tool|>lean
import Mathlib
theorem t (f : ℚ → ℚ) (h1 : ∀ t : ℚ, f t = t ^ 2) : (f (-5) + f 4) / 2 - f ((-5 + 4) / 2) = 81 / 4 := by
  norm_num [h1]
<|/tool|>
<|A|>81/4<|/A|><|endoftext|>
```

**44.5.** Largest admitted record of seeds 1-400: seed 20, 120 tokens

```lane
stage: 44.5
lane: rounded_closure_44_5
tool: lean
kind: value verdict
type: int
type: $0<$1 => pattern
type: $0>$1 => pattern
hole-type: ℤ
op: scaled_inequality(n1, n2, n3)
degenerate: search('multiplier m=1(?![0-9])', q)
```

```record
stage: 44.5
lane: rounded_closure_44_5
seed: 20
source: sampler
tool: lean
kind: value
tokens: 120
---
Task (sign-Aware Denominator Gates): Multiply a<b by m and give the resulting inequality. Inputs: a=5, b=11 (a<b), multiplier m=−3.
<|tool|>lean
import Mathlib
theorem t : (5 : ℤ) * (-3) = -15 ∧ (11 : ℤ) * (-3) = -33 ∧ -15 > -33 := by
  norm_num
<|/tool|>
<|A|>−15>−33<|/A|><|endoftext|>
```
```record
stage: 44.5
lane: rounded_closure_44_5
seed: 3
source: sampler
tool: lean
kind: value
tokens: 102
---
Work the exact case. Multiply a<b by m and give the resulting inequality. Setup: a=−3, b=2 (a<b), multiplier m=3.
<|tool|>lean
import Mathlib
theorem t : (-3 : ℤ) * 3 = -9 ∧ (2 : ℤ) * 3 = 6 ∧ -9 < 6 := by
  norm_num
<|/tool|>
<|A|>−9<6<|/A|><|endoftext|>
```

**44.6.** W-READ2. The polynomial is a bare prose expression (`Given
x²+(−4)x+(3).`): the lane declares `prose=bare`, so the transcriber reads it
as `e1` (a `bare` head: the first letter written with a power), parses it and
verifies it; the op checks that it is monic and written x² + (p)x + (q), and
the statement completes the square with the question's own p.

Largest admitted record of seeds 1-400: seed 78, 104 tokens

```lane
stage: 44.6
lane: rounded_closure_44_6
tool: lean
kind: value
type: rational
hole-type: ℝ
declare: prose=bare
degenerate: search('\\(0\\)x', q)
op: complete_square_residual(e1)
```

```record
stage: 44.6
lane: rounded_closure_44_6
seed: 1
source: sampler
tool: lean
kind: value
tokens: 92
---
SOS Residual Verification. Complete the square and give the residual constant. Given x²+(−4)x+(3).
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℝ, x ^ 2 + -4 * x + 3 = (x + -4 / 2) ^ 2 + -1 := by
  intro x
  ring
<|/tool|>
<|A|>−1<|/A|><|endoftext|>
```

```record
stage: 44.6
lane: rounded_closure_44_6
seed: 78
source: sampler
tool: lean
kind: value
tokens: 104
---
Task (sOS Residual Verification): Complete the square and give the residual constant. Inputs: x²+(−3)x+(−5).
<|tool|>lean
import Mathlib
theorem t : ∀ x : ℝ, x ^ 2 + -3 * x + -5 = (x + -3 / 2) ^ 2 + -29 / 4 := by
  intro x
  ring
<|/tool|>
<|A|>−29/4<|/A|><|endoftext|>
```

**45.1.** Largest admitted record of seeds 1-400: seed 5, 191 tokens

```lane
stage: 45.1
lane: rounded_closure_45_1
tool: lean
kind: value
type: rational
hole-type: ℝ
op: fixed_sum_square_min(n1)
```

```record
stage: 45.1
lane: rounded_closure_45_1
seed: 5
source: sampler
tool: lean
kind: value
tokens: 191
---
Task (equality Ledger First): Minimize a²+b² under the fixed sum (equality case). Inputs: a+b=161, minimize a²+b².
<|tool|>lean
import Mathlib
theorem t : IsLeast {v : ℝ | ∃ a b : ℝ, a + b = 161 ∧ v = a ^ 2 + b ^ 2} (25921 / 2) := by
  refine ⟨⟨161 / 2, 161 / 2, by norm_num⟩, ?_⟩
  rintro v ⟨a, b, h1, rfl⟩
  nlinarith [sq_nonneg (a - b)]
<|/tool|>
<|A|>25921/2<|/A|><|endoftext|>
```

**45.2.** Largest admitted record of seeds 1-400: seed 42, 165 tokens

```lane
stage: 45.2
lane: rounded_closure_45_2
tool: lean
kind: value
type: int
hole-type: ℝ
op: sum_product_square_sum(n1, n2)
```

```record
stage: 45.2
lane: rounded_closure_45_2
seed: 42
source: sampler
tool: lean
kind: value
tokens: 165
---
Task (uvw and pqr Symmetric Reductions): Compute a²+b² from the symmetric data p,q. Inputs: p=a+b=−5, q=ab=−8.
<|tool|>lean
import Mathlib
theorem t (a b : ℝ) (h1 : a + b = -5) (h2 : a * b = -8) : a ^ 2 + b ^ 2 = 41 := by
  have h3 : a ^ 2 + b ^ 2 = (a + b) ^ 2 - 2 * (a * b) := by ring
  rw [h3, h1, h2]
  norm_num
<|/tool|>
<|A|>41<|/A|><|endoftext|>
```

**45.3.** Largest admitted record of seeds 1-400: seed 63, 109 tokens

```lane
stage: 45.3
lane: rounded_closure_45_3
tool: lean
kind: value
type: int
hole-type: ℤ
op: smoothing_square_drop(d1, d2)
```

```record
stage: 45.3
lane: rounded_closure_45_3
seed: 63
source: sampler
tool: lean
kind: value
tokens: 109
---
Task (smoothing Pair Moves): Sum-fixed smoothing to the equal pair: give the drop in Σ squares. Inputs: before=(2,18), after=(10,10).
<|tool|>lean
import Mathlib
theorem t : (2 : ℤ) ^ 2 + 18 ^ 2 - (10 ^ 2 + 10 ^ 2) = 128 := by
  norm_num
<|/tool|>
<|A|>128<|/A|><|endoftext|>
```

**45.4.** W-READ2. The function and its domain are prose (`f(t)=−3t+(4) on
[0,1]`): the transcriber reads `e1` as the function head `f(t)=` whose run
ends in `on [a,b]`, the closed domain (W-READ2's text rule). The answer names
the end, so the lane is a pattern verdict: the op decides `lo` or `hi` from
the slope's sign.

Largest admitted record of seeds 1-400: seed 94, 308 tokens

```lane
stage: 45.4
lane: rounded_closure_45_4
tool: lean
kind: value verdict
type: int
hole-type: ℝ
type: $0@lo => pattern
type: $0@hi => pattern
op: linear_max_endpoint(e1)
```

```record
stage: 45.4
lane: rounded_closure_45_4
seed: 1
source: sampler
tool: lean
kind: value
tokens: 298
---
Task (boundary Attainment Audit): Maximize the linear f on the interval (report value and endpoint). Inputs: f(t)=−3t+(4) on [0,1].
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun t : ℝ => -3 * t + 4) (D : Set ℝ) (h2 : D = Set.Icc 0 1) : IsGreatest (f '' D) 4 ∧ {t ∈ D | f t = 4} = {0} := by
  subst h1 h2
  refine ⟨⟨⟨0, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨t, ⟨h3, h4⟩, rfl⟩
    linarith
  · ext t
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>4@lo<|/A|><|endoftext|>
```

```record
stage: 45.4
lane: rounded_closure_45_4
seed: 5
source: sampler
tool: lean
kind: value
tokens: 290
---
Maximize the linear f on the interval (report value and endpoint). Data: f(t)=4t+(−1) on [−1,2].
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun t : ℝ => 4 * t + -1) (D : Set ℝ) (h2 : D = Set.Icc (-1) 2) : IsGreatest (f '' D) 7 ∧ {t ∈ D | f t = 7} = {2} := by
  subst h1 h2
  refine ⟨⟨⟨2, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨t, ⟨h3, h4⟩, rfl⟩
    linarith
  · ext t
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>7@hi<|/A|><|endoftext|>
```

```record
stage: 45.4
lane: rounded_closure_45_4
seed: 94
source: sampler
tool: lean
kind: value
tokens: 308
---
Task (boundary Attainment Audit): Maximize the linear f on the interval (report value and endpoint). Inputs: f(t)=3t+(−3) on [−6,−3].
<|tool|>lean
import Mathlib
theorem t (f : ℝ → ℝ) (h1 : f = fun t : ℝ => 3 * t + -3) (D : Set ℝ) (h2 : D = Set.Icc (-6) (-3)) : IsGreatest (f '' D) (-12) ∧ {t ∈ D | f t = -12} = {-3} := by
  subst h1 h2
  refine ⟨⟨⟨-3, by norm_num, by norm_num⟩, ?_⟩, ?_⟩
  · rintro _ ⟨t, ⟨h3, h4⟩, rfl⟩
    linarith
  · ext t
    simp only [Set.mem_setOf_eq, Set.mem_Icc, Set.mem_singleton_iff]
    constructor
    · rintro ⟨⟨h5, h6⟩, h7⟩
      linarith
    · rintro rfl
      norm_num
<|/tool|>
<|A|>−12@hi<|/A|><|endoftext|>
```

**45.5.** Largest admitted record of seeds 1-400: seed 110, 166 tokens

```lane
stage: 45.5
lane: rounded_closure_45_5
tool: lean
kind: value
type: record
read: same=$0;rev=$1 => ($0, $1)
hole-type: ℤ ; ℤ
op: paired_dot_products(d1, d2)
```

```record
stage: 45.5
lane: rounded_closure_45_5
seed: 110
source: sampler
tool: lean
kind: value
tokens: 166
---
Task (rearrangement and Ordering): Compute the sorted-order and reversed-order dot products. Inputs: a=(5, 7, 8), b=(4, 7, 8).
<|tool|>lean
import Mathlib
theorem t (a b : Fin 3 → ℤ) (h1 : a = ![5, 7, 8]) (h2 : b = ![4, 7, 8]) : ∑ i, a i * b i = 133 ∧ ∑ i, a i * b (Fin.rev i) = 121 := by
  subst h1 h2
  decide +kernel
<|/tool|>
<|A|>same=133;rev=121<|/A|><|endoftext|>
```

**45.6.** Largest admitted record of seeds 1-400: seed 42, 179 tokens

```lane
stage: 45.6
lane: rounded_closure_45_6
tool: lean
kind: value
type: int
hole-type: ℝ
op: sum_product_square_gap(n1, n2, n3)
```

```record
stage: 45.6
lane: rounded_closure_45_6
seed: 42
source: sampler
tool: lean
kind: value
tokens: 179
---
Task (inequality Proof Assembly II): Assemble the AM-GM gap a²+b²−2ab from p,q. Inputs: p=a+b=−5, q=ab=−8.
<|tool|>lean
import Mathlib
theorem t (a b : ℝ) (h1 : a + b = -5) (h2 : a * b = -8) : a ^ 2 + b ^ 2 - 2 * a * b = 57 := by
  have h3 : a ^ 2 + b ^ 2 - 2 * a * b = (a + b) ^ 2 - 4 * (a * b) := by ring
  rw [h3, h1, h2]
  norm_num
<|/tool|>
<|A|>57<|/A|><|endoftext|>
```

## 4. None lanes

Five lanes get no tool record. Each reason is a property of every draw of
seeds 1-400.

- **41.2** (§8 B-1). The question is "Verify the involution and report fixed
  points and transposition pairs." on 400/400 draws, and the DSL answer is two
  counts, `fixed=1;pairs=4` for `f=[0,8,7,6,5,4,3,2,1]`. The question does not
  say "how many" (0/400 draws hold "number" or "count"): "report fixed
  points" asks for the points, `{0}`, and the pairs, `(1,8),(2,7),…`. The
  answer is one reading of two, so the target is not a function of the
  question. The "verify" part is constant: 400/400 tables are involutions,
  because the builder makes them by swapping pairs.
- **42.2** (§8 B-2). "Decide whether a d-regular graph on n vertices exists."
  The DSL answer adds a number the question does not ask for:
  `feasible,m=4` (the edge count n·d/2) on 210/400 draws and `rejected,nd=5`
  (the odd degree sum) on 190/400. A record must state the decision and also
  predict that number, which no word of the question names (the W-G21 and
  W-AA39 rule for unasked fields).
- **43.1** (§8 B-3). "Extract the target coefficient of the product f·g.
  Data: f=[1,1], g=[2,3,3] (coeff lists), target degree d=1." The question
  does not say whether a list starts at the constant term or at the leading
  term. The DSL answer reads it ascending (`5` = 1·3 + 1·2); read descending
  the answer is `6`. Over seeds 1-400 the two readings give different answers
  on 306/400 draws, so the answer is not a function of the question.

## 5. Contract check

- Every lane draws more than 6 distinct instances (the fewest: 41.3 with 20,
  43.2 with 36, 43.3 with 38). No admitted lane has a modal share of 50% or
  more; the largest are 44.2 (`0`, 31%) and 44.4 (`0`, 30%): the gap is 0
  when a = b, which the record must compute like any other value.
- Leaks (the lane statistics count a draw when every number of the answer is
  a number of the question, signs dropped). They are not copies:
  - 41.1, 358/400: the answer is an index of the table, and a table on
    {0..n−1} lists every index (a permutation) or all but one.
  - 42.5, 400/400: the least value at least the average is one of the listed
    values by definition, so it is always in the question; which one needs
    the average (the 26.1 case of the root CLAUDE.md).
  - 44.5 (38/348 after the predicate): when the multiplier is m = 1 the answer is `a<b` with the
    question's own a and b, a copy. The lane block drops those draws with
    `degenerate:` (52/400, §8 B-6). At m = −1 the products are −a and −b and
    the order flips, which is the lesson of the stage.
  - The others (42.3 82, 44.2 61, 43.5 37, 45.3 36, 44.4 32, 41.3 28, 42.4 23,
    45.6 15, 43.2 13, 45.2 13, at most 3 elsewhere) are small integers that
    match a question number by value.
- Trace shape: each op line is one statement form, with one proof text, for
  every draw it selects; 41.3 and 41.4 select the line by the words of the
  question (`adjacent≠`, the name of the Catalan object), 41.1 by the length
  of the table, and 41.1 and 44.5 decide the outcome from the question's
  numbers (`verdict_disagrees` otherwise).

## 6. Conventions

- A Python lane prints one integer (`print(math.comb(42, 21) // (21 + 1))`).
  `sympy.binomial(L, n) / (n + 1)` is an exact `sympy.Integer`, so it prints
  the same digits.
- 41.4's paths and binary trees use the 15.x `catalan` op, whose shapes are
  `sympy.catalan(n)`, `math.comb(2 * n, n) // (n + 1)` and, for n ≤ 9, a count
  of balanced ±1 sequences; the 0 of `(0,0)` is consumed by those programs.
- 41.1's collision outcome restates the question's query: `¬ (∃ v : ℕ,
  Function.Bijective f ∧ ∀ i, f i = k ↔ i.val = v)`, the inverse outcome
  negated, then the colliding pair. The answer weight sits on the `¬` (where
  the two outcomes part) and on the pair's two indices.
- 41.1 writes `wording: 0` for the 0 of `\{0..n−1\}`: the domain is `Fin n`,
  whose least element the type fixes.
- 45.1 states the extremum over ℝ, and 45.2 and 45.6 bind real a, b, as the
  band-13 and band-18 ops do; the uniqueness proofs build the two roots of
  z² − sz + p, with `√` when s² − 4p is not a square.

## 7. Open questions for the maintainer

- 41.2 and 42.2 are each one word away from a record: "report the numbers of
  fixed points and transposition pairs", and "decide … and give the edge count
  (or the degree sum)". Rewrite the questions (repair queue), or keep the
  lanes `none`?
- 43.1: should the sibling question say "coefficients from the constant term"
  (ascending, the DSL's reading)?

## 8. Requirements and defects

These are the question defects of the lanes above, for the repair queue. The
old stages are not edited (R1).

| id | requirement | blocks the tool record? | evidence |
|---|---|---|---|
| B-1 | 41.2 asks to "report fixed points and transposition pairs", and the answer is their two counts; the question must say it wants the counts. | Yes (41.2 `none`) | 400/400 draws, one template; seed 1 `f=[1,0,3,2]` → `fixed=0;pairs=2`. Every table is an involution (400/400), so "verify" is constant. |
| B-2 | 42.2 asks only for the decision; the answer adds m = n·d/2 or n·d. The question must ask for the number too, or the answer must drop it. | Yes (42.2 `none`) | 210/400 `feasible,m=…`, 190/400 `rejected,nd=…`; seed 1 `n=4, d=2` → `feasible,m=4`. |
| B-3 | 43.1 must say the order of a coefficient list. | Yes (43.1 `none`) | 306/400 draws change answer under the descending reading; seed 2 `f=[1,1], g=[2,3,3], d=1` → `5` ascending, `6` descending. |
| B-4 | 41.3's a = 6, L = 5 adjacent-letters instance is over the kernel budget of the Lean record (7776 maps, 19.7 s). Not a question defect. | Only that instance (`degenerate:`, 6/400) | §2 |
| B-5 | 44.6 draws p = 0 on 27/400 draws, where x² + q has the residual q, the constant the question states (a copy). The sibling draws p ≠ 0. (Until W-READ2 this row was the 44.6 and 45.4 reader gap; W-READ2 closed it.) | Only those draws (`degenerate:`, 27/400) | seed 25: `x²+(0)x+(6)` → `6`. |
| B-6 | 44.5 with m = 1 answers `a<b` with the question's own numbers. | Only those draws (`degenerate:`, 52/400) | seed 7: `a=−1, b=1 (a<b), multiplier m=1` → `−1<1`. |
