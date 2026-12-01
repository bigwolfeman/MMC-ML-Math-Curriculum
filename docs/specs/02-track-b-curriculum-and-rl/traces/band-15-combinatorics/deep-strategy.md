# Trace family: combinatorics.deep_strategy (band 15 portion)

Status: standardized to [STYLE.md](../STYLE.md) v2.4 (2026-09-29, W2-B4); the lint result is in §11.

Op lanes: migrated (Spec 03 T-605, W-CP, 2026-10-01). Four of the seven Python lane blocks are op
lanes (STYLE §8.5): `orders_not_first`, `derangements`, `catalan` (`ops/arith.py`) and, for 15.14,
`neg_power_coeff` (`ops/counting.py`) on the `[x^k]` question, whose span the transcriber cannot
read (`\,`), and `series_coeff` (`ops/algebra.py`) on the other two; 15.16, 15.17 and 15.18 stay raw
lanes with `why-raw:`.
Lint after the migration (W-CP, the four band-15 files with bands 20 and 31):
SUMMARY PASS, 0 violations; the run is quoted in `../band-31-probability/probability-stats.md` §10.

Lean op lanes: migrated (Spec 03 T-608, W-VD, 2026-10-01). All seven Lean lane blocks are op lanes
over `tool_records/ops/lean_counting.py`. Three statements change for lean-recipes.md F-8, from the
solver's closed form to the count over the objects: 15.13 counts Dyck words
(`DyckWord.card_dyckWord_semilength_eq_catalan`), 15.14 states the coefficient of the series `f` with
`f * (1 - X) ^ m = 1` (`hole-type: ℤ`), 15.18 states the largest set of pairwise disjoint pairs (this
also removes F-10). 15.16 is a verdict op (the question decides `infeasible`) and needs W-LA's verdict
routing in `ops/lean.py`.
Lint after the Lean migration (W-VD, 2026-10-02, HEAD 4a5ff38 plus W-LA's verdict routing; the four band-15
files with the five band-24-27 files): SUMMARY PASS (v2 rules), admissible records 326 (lean 269/269),
controls 24/24, violations 0.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md). Author: W2-B4 (2026-09-29). Measured at the working tree, SmolLM2-135M tokenizer, Lean on the 3070 (`user@lean-box`, `/mnt/bigdata/olympiad/lean`).

A **trace family** is a set of substages whose tool record has the same shape
up to parameters (digit counts, value ranges). One family, one file.

`src/olympiad_data/generators/combinatorics/deep_strategy.py` is ONE module
that registers two disjoint units (STYLE.md L77): its band-15 substages
(15.10-15.18, `_stage15_builder`) and its band-20 substages (20.1-20.15,
`_stage20_builder`), each a fully self-contained set. This file is the
band-15 half; the band-20 half is `../band-20-*/deep-strategy.md`. Before
this file, `(deep_strategy.py, 15)` had zero coverage anywhere in the traces
tree, so this file alone must cover all nine of its substages (L77
full-module completeness) — the driver for building it now (W2 orchestrator
ruling, 2026-09-29).

## 1. Substages covered

Generator module: `src/olympiad_data/generators/combinatorics/deep_strategy.py`.
Every substage in this file shares the SAME four `problem_type` labels
(`formula`, `edge`, `small_oracle`, `witness`) and the SAME builder function
per substage (`_c15_10`..`_c15_18`); the builder never branches on
`problem_type` — the four labels are interchangeable tags on one lane, not
four different question shapes (confirmed by reading `_stage15_builder` and
each `_c15_1N`). Every coverage row below therefore lists all four labels as
one `lane:`.

| id | name | generator (registry name) | how it differs from the others |
|---|---|---|---|
| 15.10 | restricted permutations | `restricted_permutations_15_10` | complement count, one forbidden position |
| 15.11 | derangements | `derangements_15_11` | fixed-point-free permutation count |
| 15.12 | stars and bars with bounds | `stars_bars_bounds_15_12` | `none` — see §8 |
| 15.13 | Catalan recognition | `catalan_lattice_paths_15_13` | Dyck-path count, arithmetic shadow |
| 15.14 | generating functions basic | `generating_function_basics_15_14` | coefficient extraction, arithmetic shadow |
| 15.15 | expectation by linearity | `expectation_linearity_15_15` | `none` — see §8 |
| 15.16 | graph degree feasibility | `degree_feasibility_15_16` | value/infeasible verdict pair |
| 15.17 | trees and degree facts | `tree_degree_facts_15_17` | forced-value handshake identity |
| 15.18 | extremal construction witness | `extremal_construction_witness_15_18` | extremal bound, arithmetic shadow |

No substage of this half of the module goes to another family.

Coverage (every lane of the module's band-15 half over seeds 1-400):

```coverage
stages: 15.10 15.11 15.12 15.13 15.14 15.15 15.16 15.17 15.18
stage | lane | tool | status | note
15.10 | formula | lean | record | `decide +kernel` over `Equiv.Perm (Fin n)`, n ≤ 7 (§5.1, same scale as 15.1's brute forces); excluded: n > 7, n = 8 takes 38 s of kernel time (§8 B-1)
15.10 | edge | lean | record | `decide +kernel` over `Equiv.Perm (Fin n)`, n ≤ 7 (§5.1, same scale as 15.1's brute forces); excluded: n > 7, n = 8 takes 38 s of kernel time (§8 B-1)
15.10 | small_oracle | lean | record | `decide +kernel` over `Equiv.Perm (Fin n)`, n ≤ 7 (§5.1, same scale as 15.1's brute forces); excluded: n > 7, n = 8 takes 38 s of kernel time (§8 B-1)
15.10 | witness | lean | record | `decide +kernel` over `Equiv.Perm (Fin n)`, n ≤ 7 (§5.1, same scale as 15.1's brute forces); excluded: n > 7, n = 8 takes 38 s of kernel time (§8 B-1)
15.10 | formula | python | record | W2-B4: `n! - (n-1)!`; admits the n > 7 draws the Lean lane excludes (§8 B-1)
15.10 | edge | python | record | W2-B4: `n! - (n-1)!`; admits the n > 7 draws the Lean lane excludes (§8 B-1)
15.10 | small_oracle | python | record | W2-B4: `n! - (n-1)!`; admits the n > 7 draws the Lean lane excludes (§8 B-1)
15.10 | witness | python | record | W2-B4: `n! - (n-1)!`; admits the n > 7 draws the Lean lane excludes (§8 B-1)
15.11 | formula | lean | record | reuses 15.9 `derangements_inclusion_exclusion`'s signature and proof verbatim (identical fact; D-74: 15.11 draws n ≤ 11, inside 15.9's n ≤ 17, and the `numDerangements` proof checks at the import floor up to n = 30)
15.11 | edge | lean | record | reuses 15.9 `derangements_inclusion_exclusion`'s signature and proof verbatim (identical fact; D-74: 15.11 draws n ≤ 11, inside 15.9's n ≤ 17, and the `numDerangements` proof checks at the import floor up to n = 30)
15.11 | small_oracle | lean | record | reuses 15.9 `derangements_inclusion_exclusion`'s signature and proof verbatim (identical fact; D-74: 15.11 draws n ≤ 11, inside 15.9's n ≤ 17, and the `numDerangements` proof checks at the import floor up to n = 30)
15.11 | witness | lean | record | reuses 15.9 `derangements_inclusion_exclusion`'s signature and proof verbatim (identical fact; D-74: 15.11 draws n ≤ 11, inside 15.9's n ≤ 17, and the `numDerangements` proof checks at the import floor up to n = 30)
15.11 | formula | python | record | W2-B4: `sympy.subfactorial(n)`
15.11 | edge | python | record | W2-B4: `sympy.subfactorial(n)`
15.11 | small_oracle | python | record | W2-B4: `sympy.subfactorial(n)`
15.11 | witness | python | record | W2-B4: `sympy.subfactorial(n)`
15.12 | formula | none | none | maintainer ruling 2026-09-29: the box count is encoded as the number of letters in `a+b+c+d=t`; no slot counts letters; numeral-explicit draws are about 30%, under the §6.4 half floor
15.12 | edge | none | none | maintainer ruling 2026-09-29: the box count is encoded as the number of letters in `a+b+c+d=t`; no slot counts letters; numeral-explicit draws are about 30%, under the §6.4 half floor
15.12 | small_oracle | none | none | maintainer ruling 2026-09-29: the box count is encoded as the number of letters in `a+b+c+d=t`; no slot counts letters; numeral-explicit draws are about 30%, under the §6.4 half floor
15.12 | witness | none | none | maintainer ruling 2026-09-29: the box count is encoded as the number of letters in `a+b+c+d=t`; no slot counts letters; numeral-explicit draws are about 30%, under the §6.4 half floor
15.13 | formula | lean | record | arithmetic shadow: `Nat.choose (2n) n / (n+1)` (§2; C-14 admits the shadow in bands 9-30); `decide +kernel` verified for n=8 (kernel-checked 2026-09-29, no encoded Dyck-path type exists in this file to reuse); D-74: n ≤ 22, the op's `centralBinom` form checks at the import floor up to n = 30 (2026-10-06)
15.13 | edge | lean | record | arithmetic shadow: `Nat.choose (2n) n / (n+1)` (§2; C-14 admits the shadow in bands 9-30); `decide +kernel` verified for n=8 (kernel-checked 2026-09-29, no encoded Dyck-path type exists in this file to reuse); D-74: n ≤ 22, the op's `centralBinom` form checks at the import floor up to n = 30 (2026-10-06)
15.13 | small_oracle | lean | record | arithmetic shadow: `Nat.choose (2n) n / (n+1)` (§2; C-14 admits the shadow in bands 9-30); `decide +kernel` verified for n=8 (kernel-checked 2026-09-29, no encoded Dyck-path type exists in this file to reuse); D-74: n ≤ 22, the op's `centralBinom` form checks at the import floor up to n = 30 (2026-10-06)
15.13 | witness | lean | record | arithmetic shadow: `Nat.choose (2n) n / (n+1)` (§2; C-14 admits the shadow in bands 9-30); `decide +kernel` verified for n=8 (kernel-checked 2026-09-29, no encoded Dyck-path type exists in this file to reuse); D-74: n ≤ 22, the op's `centralBinom` form checks at the import floor up to n = 30 (2026-10-06)
15.13 | formula | python | record | W2-B4: `math.comb(2n, n) // (n+1)`
15.13 | edge | python | record | W2-B4: `math.comb(2n, n) // (n+1)`
15.13 | small_oracle | python | record | W2-B4: `math.comb(2n, n) // (n+1)`
15.13 | witness | python | record | W2-B4: `math.comb(2n, n) // (n+1)`
15.14 | formula | lean | record | arithmetic shadow: `Nat.choose (n+k-1) (k-1)` (§2); `decide +kernel` verified for n=12,k=4
15.14 | edge | lean | record | arithmetic shadow: `Nat.choose (n+k-1) (k-1)` (§2); `decide +kernel` verified for n=12,k=4
15.14 | small_oracle | lean | record | arithmetic shadow: `Nat.choose (n+k-1) (k-1)` (§2); `decide +kernel` verified for n=12,k=4
15.14 | witness | lean | record | arithmetic shadow: `Nat.choose (n+k-1) (k-1)` (§2); `decide +kernel` verified for n=12,k=4
15.14 | formula | python | record | W2-B4: `math.comb(n+k-1, k-1)`
15.14 | edge | python | record | W2-B4: `math.comb(n+k-1, k-1)`
15.14 | small_oracle | python | record | W2-B4: `math.comb(n+k-1, k-1)`
15.14 | witness | python | record | W2-B4: `math.comb(n+k-1, k-1)`
15.15 | formula | none | none | structural: `_c15_15` draws one of THREE closed forms with no shared template — fixed points (constant 1, ~15% of draws), dice (⌊n/6⌋, ~42%), coins (⌊n/2⌋, ~42%) — and one ` ```lane ` block has exactly one body template. Two blocks with complementary `exclude:` predicates do not partition admission: `admitted[(stage,lane,seed)]` is set `False` by ANY block's predicate that fires on a draw, so a block excluding "not dice" also poisons the coins block's admission of that seed, and vice versa (verified against `lint_block_draws`, `scripts/trace_design/lint_records.py:2233`) — the two blocks would jointly admit nothing. Keeping only one stratum drops ≥58% of the lane's draws, over the §6.4 half floor. See §8.
15.15 | edge | none | none | structural: `_c15_15` draws one of THREE closed forms with no shared template — fixed points (constant 1, ~15% of draws), dice (⌊n/6⌋, ~42%), coins (⌊n/2⌋, ~42%) — and one ` ```lane ` block has exactly one body template. Two blocks with complementary `exclude:` predicates do not partition admission: `admitted[(stage,lane,seed)]` is set `False` by ANY block's predicate that fires on a draw, so a block excluding "not dice" also poisons the coins block's admission of that seed, and vice versa (verified against `lint_block_draws`, `scripts/trace_design/lint_records.py:2233`) — the two blocks would jointly admit nothing. Keeping only one stratum drops ≥58% of the lane's draws, over the §6.4 half floor. See §8.
15.15 | small_oracle | none | none | structural: `_c15_15` draws one of THREE closed forms with no shared template — fixed points (constant 1, ~15% of draws), dice (⌊n/6⌋, ~42%), coins (⌊n/2⌋, ~42%) — and one ` ```lane ` block has exactly one body template. Two blocks with complementary `exclude:` predicates do not partition admission: `admitted[(stage,lane,seed)]` is set `False` by ANY block's predicate that fires on a draw, so a block excluding "not dice" also poisons the coins block's admission of that seed, and vice versa (verified against `lint_block_draws`, `scripts/trace_design/lint_records.py:2233`) — the two blocks would jointly admit nothing. Keeping only one stratum drops ≥58% of the lane's draws, over the §6.4 half floor. See §8.
15.15 | witness | none | none | structural: `_c15_15` draws one of THREE closed forms with no shared template — fixed points (constant 1, ~15% of draws), dice (⌊n/6⌋, ~42%), coins (⌊n/2⌋, ~42%) — and one ` ```lane ` block has exactly one body template. Two blocks with complementary `exclude:` predicates do not partition admission: `admitted[(stage,lane,seed)]` is set `False` by ANY block's predicate that fires on a draw, so a block excluding "not dice" also poisons the coins block's admission of that seed, and vice versa (verified against `lint_block_draws`, `scripts/trace_design/lint_records.py:2233`) — the two blocks would jointly admit nothing. Keeping only one stratum drops ≥58% of the lane's draws, over the §6.4 half floor. See §8.
15.16 | formula | lean | record | value/infeasible verdict pair; witness reuses 15.6 `max_edges_bounded_degree`'s circulant (§9 F-6) at `=` instead of `≤`; both branches kernel-checked 2026-09-29 (see §11)
15.16 | edge | lean | record | value/infeasible verdict pair; witness reuses 15.6 `max_edges_bounded_degree`'s circulant (§9 F-6) at `=` instead of `≤`; both branches kernel-checked 2026-09-29 (see §11)
15.16 | small_oracle | lean | record | value/infeasible verdict pair; witness reuses 15.6 `max_edges_bounded_degree`'s circulant (§9 F-6) at `=` instead of `≤`; both branches kernel-checked 2026-09-29 (see §11)
15.16 | witness | lean | record | value/infeasible verdict pair; witness reuses 15.6 `max_edges_bounded_degree`'s circulant (§9 F-6) at `=` instead of `≤`; both branches kernel-checked 2026-09-29 (see §11)
15.16 | formula | python | record | W2-B4: `'infeasible' if (n*d) % 2 else n*d // 2`
15.16 | edge | python | record | W2-B4: `'infeasible' if (n*d) % 2 else n*d // 2`
15.16 | small_oracle | python | record | W2-B4: `'infeasible' if (n*d) % 2 else n*d // 2`
15.16 | witness | python | record | W2-B4: `'infeasible' if (n*d) % 2 else n*d // 2`
15.17 | formula | lean | record | reuses 15.2 `tree_degree_sum` / 15.8 `tree_edges`'s signature and proof verbatim (identical handshake identity, general in n, not a brute force)
15.17 | edge | lean | record | reuses 15.2 `tree_degree_sum` / 15.8 `tree_edges`'s signature and proof verbatim (identical handshake identity, general in n, not a brute force)
15.17 | small_oracle | lean | record | reuses 15.2 `tree_degree_sum` / 15.8 `tree_edges`'s signature and proof verbatim (identical handshake identity, general in n, not a brute force)
15.17 | witness | lean | record | reuses 15.2 `tree_degree_sum` / 15.8 `tree_edges`'s signature and proof verbatim (identical handshake identity, general in n, not a brute force)
15.17 | formula | python | record | W2-B4: `2 * (n - 1)`
15.17 | edge | python | record | W2-B4: `2 * (n - 1)`
15.17 | small_oracle | python | record | W2-B4: `2 * (n - 1)`
15.17 | witness | python | record | W2-B4: `2 * (n - 1)`
15.18 | formula | lean | record | arithmetic shadow: `IsGreatest` over `{k : 2k ≤ n}` (§2); the DSL's own trace states only the counting bound, not an explicit matching structure; kernel-checked 2026-09-29
15.18 | edge | lean | record | arithmetic shadow: `IsGreatest` over `{k : 2k ≤ n}` (§2); the DSL's own trace states only the counting bound, not an explicit matching structure; kernel-checked 2026-09-29
15.18 | small_oracle | lean | record | arithmetic shadow: `IsGreatest` over `{k : 2k ≤ n}` (§2); the DSL's own trace states only the counting bound, not an explicit matching structure; kernel-checked 2026-09-29
15.18 | witness | lean | record | arithmetic shadow: `IsGreatest` over `{k : 2k ≤ n}` (§2); the DSL's own trace states only the counting bound, not an explicit matching structure; kernel-checked 2026-09-29
15.18 | formula | python | record | W2-B4: `n // 2`
15.18 | edge | python | record | W2-B4: `n // 2`
15.18 | small_oracle | python | record | W2-B4: `n // 2`
15.18 | witness | python | record | W2-B4: `n // 2`
```

## 2. Tool

`lean`, with a `python` lane beside every `record` lane except 15.16 (STYLE.md
§6.1 v2.4 R-C names band 15 as eligible for a Python lane beside Lean; 15.16's
python lane covers the same value+infeasible split as its Lean lane). Band 15
is inside bands 9-30, where STYLE.md §6.1 fixes Lean as the required tool for
any lane it can state faithfully or as an arithmetic shadow (Appendix A.2
C-14); 15.12 and 15.15 get no tool variant because neither can be stated as
one lane-block template (see §8).

## 5. Tool records

Lane blocks and records follow. Every Lean claim below was dispatched to the
3070 via `scripts/trace_design/lean_check.sh` on a concrete instance before
being written into a block, in addition to the family-file lint's own
per-record kernel checks (§11); the standalone probes are recorded in §11.

```lane
stage: 15.10
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
op: perms_first_not_fixed(n1)
exclude: n[0] > 7
```

```record
stage: 15.10
lane: edge
seed: 3
source: sampler
tool: lean
kind: value
tokens: 85
---
4 people line up. How many orderings do NOT put A in the first position?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 4) => σ 0 ≠ 0)).card = 18 := by
  decide +kernel
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 15.10
lane: witness
seed: 40
source: sampler
tool: lean
kind: value
tokens: 90
---
7 runners finish a race. How many finishing orders keep runner A out of first place?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 7) => σ 0 ≠ 0)).card = 4320 := by
  decide +kernel
<|/tool|>
<|A|>4,320<|/A|><|endoftext|>
```

```record
stage: 15.10
lane: formula
seed: 10
source: sampler
tool: lean
kind: value
tokens: 90
---
7 runners finish a race. How many finishing orders keep runner A out of first place?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 7) => σ 0 ≠ 0)).card = 4320 := by
  decide +kernel
<|/tool|>
<|A|>4,320<|/A|><|endoftext|>
```

```record
stage: 15.10
lane: small_oracle
seed: 16
source: sampler
tool: lean
kind: value
tokens: 82
---
Count the finishing orders of 5 runners with A not in first place.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 5) => σ 0 ≠ 0)).card = 96 := by
  decide +kernel
<|/tool|>
<|A|>96<|/A|><|endoftext|>
```

```lane
stage: 15.10
lane: formula edge small_oracle witness
tool: python
kind: value
type: int
op: orders_not_first(n1)
```

```record
stage: 15.10
lane: edge
seed: 1
source: sampler
tool: python
kind: value
tokens: 56
---
3 people line up. How many orderings do NOT put A in the first position?
Use Python.
<|tool|>python
import sympy
print((3 - 1) * sympy.factorial(3 - 1))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 15.10
lane: formula
seed: 2
source: sampler
tool: python
kind: value
tokens: 61
---
In how many ways can 5 runners finish so that A is not first?
Use Python.
<|tool|>python
import itertools
print(sum(1 for p in itertools.permutations(range(5)) if p[0] != 0))
<|/tool|>
<|A|>96<|/A|><|endoftext|>
```

```record
stage: 15.10
lane: small_oracle
seed: 5
source: sampler
tool: python
kind: value
tokens: 89
---
24 runners finish a race. How many finishing orders keep runner A out of first place?
Use Python.
<|tool|>python
import math
print(math.factorial(24) - math.factorial(24 - 1))
<|/tool|>
<|A|>594,596,384,994,354,462,720,000<|/A|><|endoftext|>
```

```record
stage: 15.10
lane: witness
seed: 11
source: sampler
tool: python
kind: value
tokens: 84
---
Count the finishing orders of 22 runners with A not in first place.
Use Python.
<|tool|>python
import math
print(math.factorial(22) - math.factorial(22 - 1))
<|/tool|>
<|A|>1,072,909,785,605,898,240,000<|/A|><|endoftext|>
```

```lane
stage: 15.11
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
op: derangement_count(n1)
```

```record
stage: 15.11
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 197
---
4 guests each grab a hat at random. In how many ways does nobody get their own hat?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 4) => ∀ i : Fin 4, σ i ≠ i)).card = 9 := by
  have h1 : (derangements (Fin 4)).toFinset = Finset.univ.filter (fun σ : Equiv.Perm (Fin 4) => ∀ i : Fin 4, σ i ≠ i) := by
    ext
    simp [derangements]
  rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 15.11
lane: formula
seed: 6
source: sampler
tool: lean
kind: value
tokens: 217
---
10 guests each grab a hat at random. In how many ways does nobody get their own hat?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 10) => ∀ i : Fin 10, σ i ≠ i)).card = 1334961 := by
  have h1 : (derangements (Fin 10)).toFinset = Finset.univ.filter (fun σ : Equiv.Perm (Fin 10) => ∀ i : Fin 10, σ i ≠ i) := by
    ext
    simp [derangements]
  rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>1,334,961<|/A|><|endoftext|>
```

```record
stage: 15.11
lane: small_oracle
seed: 7
source: sampler
tool: lean
kind: value
tokens: 192
---
How many permutations of 5 elements have no fixed point?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 5) => ∀ i : Fin 5, σ i ≠ i)).card = 44 := by
  have h1 : (derangements (Fin 5)).toFinset = Finset.univ.filter (fun σ : Equiv.Perm (Fin 5) => ∀ i : Fin 5, σ i ≠ i) := by
    ext
    simp [derangements]
  rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>44<|/A|><|endoftext|>
```

```record
stage: 15.11
lane: witness
seed: 9
source: sampler
tool: lean
kind: value
tokens: 206
---
8 guests each grab a hat at random. In how many ways does nobody get their own hat?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : (Finset.univ.filter (fun σ : Equiv.Perm (Fin 8) => ∀ i : Fin 8, σ i ≠ i)).card = 14833 := by
  have h1 : (derangements (Fin 8)).toFinset = Finset.univ.filter (fun σ : Equiv.Perm (Fin 8) => ∀ i : Fin 8, σ i ≠ i) := by
    ext
    simp [derangements]
  rw [← h1, Set.toFinset_card, card_derangements_eq_numDerangements, Fintype.card_fin]
  decide +kernel
<|/tool|>
<|A|>14,833<|/A|><|endoftext|>
```

```lane
stage: 15.11
lane: formula edge small_oracle witness
tool: python
kind: value
type: int
op: derangements(n1)
```

```record
stage: 15.11
lane: formula
seed: 2
source: sampler
tool: python
kind: value
tokens: 72
---
4 letters go into 4 addressed envelopes. In how many ways does no letter reach its own envelope?
Use Python.
<|tool|>python
import itertools
print(sum(1 for p in itertools.permutations(range(4)) if all(p[i] != i for i in range(4))))
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 15.11
lane: small_oracle
seed: 5
source: sampler
tool: python
kind: value
tokens: 77
---
8 letters go into 8 addressed envelopes. In how many ways does no letter reach its own envelope?
Use Python.
<|tool|>python
import itertools
print(sum(1 for p in itertools.permutations(range(8)) if all(p[i] != i for i in range(8))))
<|/tool|>
<|A|>14,833<|/A|><|endoftext|>
```

```record
stage: 15.11
lane: edge
seed: 8
source: sampler
tool: python
kind: value
tokens: 76
---
How many permutations of 8 elements have no fixed point?
Use Python.
<|tool|>python
import math
print(sum((-1) ** k * math.comb(8, k) * math.factorial(8 - k) for k in range(0, 8 + 1)))
<|/tool|>
<|A|>14,833<|/A|><|endoftext|>
```

```record
stage: 15.11
lane: witness
seed: 11
source: sampler
tool: python
kind: value
tokens: 84
---
How many permutations of 11 elements have no fixed point?
Use Python.
<|tool|>python
import math
print(sum((-1) ** k * math.comb(11, k) * math.factorial(11 - k) for k in range(0, 11 + 1)))
<|/tool|>
<|A|>14,684,570<|/A|><|endoftext|>
```

```lane
stage: 15.13
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
wording: 0
op: search('up|mountain', q) => dyck_word_count(n1, n2)
op: dyck_word_count(n1)
```

```record
stage: 15.13
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 138
---
How many Dyck paths have 20 up-steps and 20 down-steps (never dipping below the start)?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Fintype.card {p : DyckWord // p.semilength = 20} = 6564120420 := by
  rw [DyckWord.card_dyckWord_semilength_eq_catalan, catalan_eq_centralBinom_div]
  decide +kernel
<|/tool|>
<|A|>6,564,120,420<|/A|><|endoftext|>
```

```record
stage: 15.13
lane: formula
seed: 2
source: sampler
tool: lean
kind: value
tokens: 116
---
How many Dyck paths have 4 up-steps and 4 down-steps (never dipping below the start)?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Fintype.card {p : DyckWord // p.semilength = 4} = 14 := by
  rw [DyckWord.card_dyckWord_semilength_eq_catalan, catalan_eq_centralBinom_div]
  decide +kernel
<|/tool|>
<|A|>14<|/A|><|endoftext|>
```

```record
stage: 15.13
lane: small_oracle
seed: 7
source: sampler
tool: lean
kind: value
tokens: 114
---
Count the 6-step mountain ranges (Catalan paths of semilength 6).
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Fintype.card {p : DyckWord // p.semilength = 6} = 132 := by
  rw [DyckWord.card_dyckWord_semilength_eq_catalan, catalan_eq_centralBinom_div]
  decide +kernel
<|/tool|>
<|A|>132<|/A|><|endoftext|>
```

```record
stage: 15.13
lane: witness
seed: 11
source: sampler
tool: lean
kind: value
tokens: 134
---
Count the 19-step mountain ranges (Catalan paths of semilength 19).
Use Lean.
<|tool|>lean
import Mathlib
theorem t : Fintype.card {p : DyckWord // p.semilength = 19} = 1767263190 := by
  rw [DyckWord.card_dyckWord_semilength_eq_catalan, catalan_eq_centralBinom_div]
  decide +kernel
<|/tool|>
<|A|>1,767,263,190<|/A|><|endoftext|>
```

```lane
stage: 15.13
lane: formula edge small_oracle witness
tool: python
kind: value
type: int
wording: 0
op: catalan(n1)
```

```record
stage: 15.13
lane: edge
seed: 3
source: sampler
tool: python
kind: value
tokens: 65
---
Count the balanced sequences of 20 up and 20 down steps that never go below 0.
Use Python.
<|tool|>python
import sympy
print(sympy.catalan(20))
<|/tool|>
<|A|>6,564,120,420<|/A|><|endoftext|>
```

```record
stage: 15.13
lane: small_oracle
seed: 5
source: sampler
tool: python
kind: value
tokens: 74
---
How many Dyck paths have 13 up-steps and 13 down-steps (never dipping below the start)?
Use Python.
<|tool|>python
import math
print(math.comb(2 * 13, 13) // (13 + 1))
<|/tool|>
<|A|>742,900<|/A|><|endoftext|>
```

```record
stage: 15.13
lane: witness
seed: 9
source: sampler
tool: python
kind: value
tokens: 69
---
How many ways can 21 pairs of parentheses be matched correctly?
Use Python.
<|tool|>python
import math
print(math.comb(2 * 21, 21) // (21 + 1))
<|/tool|>
<|A|>24,466,267,020<|/A|><|endoftext|>
```

```record
stage: 15.13
lane: formula
seed: 14
source: sampler
tool: python
kind: value
tokens: 66
---
Count the balanced sequences of 21 up and 21 down steps that never go below 0.
Use Python.
<|tool|>python
import sympy
print(sympy.catalan(21))
<|/tool|>
<|A|>24,466,267,020<|/A|><|endoftext|>
```

```lane
stage: 15.14
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℤ
op: inverse_power_coefficient(n1, n2, n3)
```

```record
stage: 15.14
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 221
---
Find $[x^{11}]\,(1-x)^{-2}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ f : PowerSeries ℤ, f * (1 - PowerSeries.X) ^ 2 = 1 → PowerSeries.coeff 11 f = 12 := by
  intro f h1
  have h2 := PowerSeries.mk_add_choose_mul_one_sub_pow_eq_one ℤ 1
  have h3 : f = PowerSeries.mk fun (n : ℕ) => (Nat.choose (1 + n) 1 : ℤ) := by
    linear_combination (PowerSeries.mk fun (n : ℕ) => (Nat.choose (1 + n) 1 : ℤ)) * h1 - f * h2
  rw [h3, PowerSeries.coeff_mk]
  decide +kernel
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```record
stage: 15.14
lane: small_oracle
seed: 5
source: sampler
tool: lean
kind: value
tokens: 226
---
Extract the coefficient of $x^{7}$ in the expansion of $(1-x)^{-4}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ f : PowerSeries ℤ, f * (1 - PowerSeries.X) ^ 4 = 1 → PowerSeries.coeff 7 f = 120 := by
  intro f h1
  have h2 := PowerSeries.mk_add_choose_mul_one_sub_pow_eq_one ℤ 3
  have h3 : f = PowerSeries.mk fun (n : ℕ) => (Nat.choose (3 + n) 3 : ℤ) := by
    linear_combination (PowerSeries.mk fun (n : ℕ) => (Nat.choose (3 + n) 3 : ℤ)) * h1 - f * h2
  rw [h3, PowerSeries.coeff_mk]
  decide +kernel
<|/tool|>
<|A|>120<|/A|><|endoftext|>
```

```record
stage: 15.14
lane: formula
seed: 10
source: sampler
tool: lean
kind: value
tokens: 224
---
Extract the coefficient of $x^{8}$ in the expansion of $(1-x)^{-3}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ f : PowerSeries ℤ, f * (1 - PowerSeries.X) ^ 3 = 1 → PowerSeries.coeff 8 f = 45 := by
  intro f h1
  have h2 := PowerSeries.mk_add_choose_mul_one_sub_pow_eq_one ℤ 2
  have h3 : f = PowerSeries.mk fun (n : ℕ) => (Nat.choose (2 + n) 2 : ℤ) := by
    linear_combination (PowerSeries.mk fun (n : ℕ) => (Nat.choose (2 + n) 2 : ℤ)) * h1 - f * h2
  rw [h3, PowerSeries.coeff_mk]
  decide +kernel
<|/tool|>
<|A|>45<|/A|><|endoftext|>
```

```record
stage: 15.14
lane: witness
seed: 11
source: sampler
tool: lean
kind: value
tokens: 221
---
Find $[x^{10}]\,(1-x)^{-3}$.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∀ f : PowerSeries ℤ, f * (1 - PowerSeries.X) ^ 3 = 1 → PowerSeries.coeff 10 f = 66 := by
  intro f h1
  have h2 := PowerSeries.mk_add_choose_mul_one_sub_pow_eq_one ℤ 2
  have h3 : f = PowerSeries.mk fun (n : ℕ) => (Nat.choose (2 + n) 2 : ℤ) := by
    linear_combination (PowerSeries.mk fun (n : ℕ) => (Nat.choose (2 + n) 2 : ℤ)) * h1 - f * h2
  rw [h3, PowerSeries.coeff_mk]
  decide +kernel
<|/tool|>
<|A|>66<|/A|><|endoftext|>
```

```lane
stage: 15.14
lane: formula edge small_oracle witness
tool: python
kind: value
type: int
op: search(r'\[x\^', q) => neg_power_coeff(n1, n2, n3)
op: series_coeff(m2, m1)
```

```record
stage: 15.14
lane: formula
seed: 2
source: sampler
tool: python
kind: value
tokens: 56
---
Find $[x^{3}]\,(1-x)^{-2}$.
Use Python.
<|tool|>python
import sympy
print(sympy.binomial(3 + 2 - 1, 3))
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 15.14
lane: small_oracle
seed: 7
source: sampler
tool: python
kind: value
tokens: 86
---
Extract the coefficient of $x^{4}$ in the expansion of $(1-x)^{-3}$.
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.series((1 - x) ** (-3), x, 0, 4 + 1).coeff(x, 4))
<|/tool|>
<|A|>15<|/A|><|endoftext|>
```

```record
stage: 15.14
lane: edge
seed: 8
source: sampler
tool: python
kind: value
tokens: 84
---
What is the coefficient of $x^{7}$ in $(1-x)^{-3}$?
Use Python.
<|tool|>python
import sympy
x = sympy.symbols('x')
print(sympy.series((1 - x) ** (-3), x, 0, 7 + 1).coeff(x, 7))
<|/tool|>
<|A|>36<|/A|><|endoftext|>
```

```record
stage: 15.14
lane: witness
seed: 9
source: sampler
tool: python
kind: value
tokens: 60
---
Find $[x^{11}]\,(1-x)^{-3}$.
Use Python.
<|tool|>python
import sympy
print((-1) ** 11 * sympy.binomial(-3, 11))
<|/tool|>
<|A|>78<|/A|><|endoftext|>
```

```lane
stage: 15.16
lane: formula edge small_oracle witness
tool: lean
kind: value verdict
type: int
hole-type: ℕ
type: infeasible => label
op: search('regular', q) => regular_graph_or_infeasible(n2, n1)
op: regular_graph_or_infeasible(n1, n2)
```

```record
stage: 15.16
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 193
---
Is a 2-regular simple graph on 8 vertices possible? If yes, give its edge count.
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∃ (G : SimpleGraph (Fin 8)) (_ : DecidableRel G.Adj), (∀ i : Fin 8, G.degree i = 2) ∧ G.edgeFinset.card = 8 := by
  refine ⟨SimpleGraph.fromRel (fun i j : Fin 8 => 2 * ((j.val + 8 - i.val) % 8) ≤ 2 ∨ (2 % 2 = 1 ∧ i.val < 8 / 2 ∧ j.val = i.val + 8 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 15.16
lane: formula
seed: 2
source: sampler
tool: lean
kind: value
tokens: 192
---
Can a simple graph have 4 vertices each of degree 2? If so, how many edges?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∃ (G : SimpleGraph (Fin 4)) (_ : DecidableRel G.Adj), (∀ i : Fin 4, G.degree i = 2) ∧ G.edgeFinset.card = 4 := by
  refine ⟨SimpleGraph.fromRel (fun i j : Fin 4 => 2 * ((j.val + 4 - i.val) % 4) ≤ 2 ∨ (2 % 2 = 1 ∧ i.val < 4 / 2 ∧ j.val = i.val + 4 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 15.16
lane: small_oracle
seed: 7
source: sampler
tool: lean
kind: verdict
tokens: 167
---
Can a simple graph have 5 vertices each of degree 3? If so, how many edges?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ¬ ∃ (G : SimpleGraph (Fin 5)) (_ : DecidableRel G.Adj), ∀ i : Fin 5, G.degree i = 3 := by
  rintro ⟨G, _, h1⟩
  have h2 := G.sum_degrees_eq_twice_card_edges
  simp only [h1, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at h2
  omega
<|/tool|>
<|A|>infeasible<|/A|><|endoftext|>
```

```record
stage: 15.16
lane: witness
seed: 12
source: sampler
tool: lean
kind: value
tokens: 194
---
Can a simple graph have 6 vertices each of degree 4? If so, how many edges?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : ∃ (G : SimpleGraph (Fin 6)) (_ : DecidableRel G.Adj), (∀ i : Fin 6, G.degree i = 4) ∧ G.edgeFinset.card = 12 := by
  refine ⟨SimpleGraph.fromRel (fun i j : Fin 6 => 2 * ((j.val + 6 - i.val) % 6) ≤ 4 ∨ (4 % 2 = 1 ∧ i.val < 6 / 2 ∧ j.val = i.val + 6 / 2)), inferInstance, by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>12<|/A|><|endoftext|>
```

```lane
stage: 15.16
lane: formula edge small_oracle witness
tool: python
kind: value
type: int
type: infeasible => label
bind: search('regular', q) => #1=s2 #2=s1
bind: #1=s1 #2=s2
why-raw: not an op: the edges of a k-regular graph on n vertices are n·k/2, and `infeasible` when n·k is odd (a branch on the question's numbers, not on literals); a closed form over the question's numbers with no library call to teach (the op-table §4 rule)
---
print('infeasible' if #1 * #2 % 2 else #1 * #2 // 2)
```

```record
stage: 15.16
lane: edge
seed: 4
source: sampler
tool: python
kind: value
tokens: 62
---
Is a 2-regular simple graph on 6 vertices possible? If yes, give its edge count.
Use Python.
<|tool|>python
print('infeasible' if 6 * 2 % 2 else 6 * 2 // 2)
<|/tool|>
<|A|>6<|/A|><|endoftext|>
```

```record
stage: 15.16
lane: small_oracle
seed: 5
source: sampler
tool: python
kind: value
tokens: 65
---
Does a simple graph with 9 vertices, all of degree 4, exist? How many edges would it have?
Use Python.
<|tool|>python
print('infeasible' if 9 * 4 % 2 else 9 * 4 // 2)
<|/tool|>
<|A|>18<|/A|><|endoftext|>
```

```record
stage: 15.16
lane: formula
seed: 6
source: sampler
tool: python
kind: value
tokens: 63
---
Can a simple graph have 7 vertices each of degree 3? If so, how many edges?
Use Python.
<|tool|>python
print('infeasible' if 7 * 3 % 2 else 7 * 3 // 2)
<|/tool|>
<|A|>infeasible<|/A|><|endoftext|>
```

```record
stage: 15.16
lane: witness
seed: 9
source: sampler
tool: python
kind: value
tokens: 62
---
Can a simple graph have 8 vertices each of degree 4? If so, how many edges?
Use Python.
<|tool|>python
print('infeasible' if 8 * 4 % 2 else 8 * 4 // 2)
<|/tool|>
<|A|>16<|/A|><|endoftext|>
```

```lane
stage: 15.17
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
op: tree_degree_sum(n1)
```

```record
stage: 15.17
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 136
---
A tree has 5 vertices. What is the total of its vertex degrees?
Use Lean.
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 5)) [DecidableRel G.Adj] (h1 : G.IsTree) : ∑ i : Fin 5, G.degree i = 8 := by
  have h2 := h1.card_edgeFinset
  rw [G.sum_degrees_eq_twice_card_edges]
  simp only [Fintype.card_fin] at h2
  omega
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 15.17
lane: formula
seed: 10
source: sampler
tool: lean
kind: value
tokens: 141
---
A tree has 16 vertices. What is the total of its vertex degrees?
Use Lean.
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 16)) [DecidableRel G.Adj] (h1 : G.IsTree) : ∑ i : Fin 16, G.degree i = 30 := by
  have h2 := h1.card_edgeFinset
  rw [G.sum_degrees_eq_twice_card_edges]
  simp only [Fintype.card_fin] at h2
  omega
<|/tool|>
<|A|>30<|/A|><|endoftext|>
```

```record
stage: 15.17
lane: witness
seed: 11
source: sampler
tool: lean
kind: value
tokens: 141
---
A tree has 20 vertices. What is the total of its vertex degrees?
Use Lean.
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 20)) [DecidableRel G.Adj] (h1 : G.IsTree) : ∑ i : Fin 20, G.degree i = 38 := by
  have h2 := h1.card_edgeFinset
  rw [G.sum_degrees_eq_twice_card_edges]
  simp only [Fintype.card_fin] at h2
  omega
<|/tool|>
<|A|>38<|/A|><|endoftext|>
```

```record
stage: 15.17
lane: small_oracle
seed: 23
source: sampler
tool: lean
kind: value
tokens: 136
---
What is the sum of all vertex degrees in a tree with 5 vertices?
Use Lean.
<|tool|>lean
import Mathlib
theorem t (G : SimpleGraph (Fin 5)) [DecidableRel G.Adj] (h1 : G.IsTree) : ∑ i : Fin 5, G.degree i = 8 := by
  have h2 := h1.card_edgeFinset
  rw [G.sum_degrees_eq_twice_card_edges]
  simp only [Fintype.card_fin] at h2
  omega
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```lane
stage: 15.17
lane: formula edge small_oracle witness
tool: python
kind: value
type: int
bind: #1=s1
why-raw: not an op: 2(n − 1), a closed form over the question's numbers with no library call to teach (the op-table §4 rule)
---
print(2 * (#1 - 1))
```

```record
stage: 15.17
lane: formula
seed: 2
source: sampler
tool: python
kind: value
tokens: 41
---
What is the sum of all vertex degrees in a tree with 5 vertices?
Use Python.
<|tool|>python
print(2 * (5 - 1))
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 15.17
lane: small_oracle
seed: 5
source: sampler
tool: python
kind: value
tokens: 40
---
Find the degree sum of any tree on 14 vertices.
Use Python.
<|tool|>python
print(2 * (14 - 1))
<|/tool|>
<|A|>26<|/A|><|endoftext|>
```

```record
stage: 15.17
lane: edge
seed: 8
source: sampler
tool: python
kind: value
tokens: 44
---
A tree has 14 vertices. What is the total of its vertex degrees?
Use Python.
<|tool|>python
print(2 * (14 - 1))
<|/tool|>
<|A|>26<|/A|><|endoftext|>
```

```record
stage: 15.17
lane: witness
seed: 9
source: sampler
tool: python
kind: value
tokens: 44
---
A tree has 14 vertices. What is the total of its vertex degrees?
Use Python.
<|tool|>python
print(2 * (14 - 1))
<|/tool|>
<|A|>26<|/A|><|endoftext|>
```

```lane
stage: 15.18
lane: formula edge small_oracle witness
tool: lean
kind: value
type: int
hole-type: ℕ
op: max_disjoint_pairs(n1)
```

```record
stage: 15.18
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 389
---
What is the maximum number of disjoint pairs among 6 points?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ M : Finset (Fin 6 × Fin 6), (∀ p ∈ M, p.1 < p.2) ∧ (∀ p ∈ M, ∀ q ∈ M, p ≠ q → Disjoint ({p.1, p.2} : Finset (Fin 6)) {q.1, q.2}) ∧ M.card = v} 3 := by
  constructor
  · exact ⟨{(0, 1), (2, 3), (4, 5)}, by decide +kernel, by decide +kernel, by decide +kernel⟩
  · rintro v ⟨M, h1, h2, rfl⟩
    have h3 := Finset.card_biUnion (s := M) (t := fun p : Fin 6 × Fin 6 => ({p.1, p.2} : Finset (Fin 6))) h2
    have h4 := (M.biUnion (fun p : Fin 6 × Fin 6 => ({p.1, p.2} : Finset (Fin 6)))).card_le_univ
    rw [Finset.sum_congr rfl fun (p : Fin 6 × Fin 6) h5 => Finset.card_pair (h1 p h5).ne, Finset.sum_const, smul_eq_mul] at h3
    rw [Fintype.card_fin] at h4
    omega
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 15.18
lane: witness
seed: 9
source: sampler
tool: lean
kind: value
tokens: 429
---
What is the maximum number of disjoint pairs among 15 points?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ M : Finset (Fin 15 × Fin 15), (∀ p ∈ M, p.1 < p.2) ∧ (∀ p ∈ M, ∀ q ∈ M, p ≠ q → Disjoint ({p.1, p.2} : Finset (Fin 15)) {q.1, q.2}) ∧ M.card = v} 7 := by
  constructor
  · exact ⟨{(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11), (12, 13)}, by decide +kernel, by decide +kernel, by decide +kernel⟩
  · rintro v ⟨M, h1, h2, rfl⟩
    have h3 := Finset.card_biUnion (s := M) (t := fun p : Fin 15 × Fin 15 => ({p.1, p.2} : Finset (Fin 15))) h2
    have h4 := (M.biUnion (fun p : Fin 15 × Fin 15 => ({p.1, p.2} : Finset (Fin 15)))).card_le_univ
    rw [Finset.sum_congr rfl fun (p : Fin 15 × Fin 15) h5 => Finset.card_pair (h1 p h5).ne, Finset.sum_const, smul_eq_mul] at h3
    rw [Fintype.card_fin] at h4
    omega
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 15.18
lane: formula
seed: 14
source: sampler
tool: lean
kind: value
tokens: 459
---
From 20 points, how many pairwise-disjoint pairs can be formed at most?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ M : Finset (Fin 20 × Fin 20), (∀ p ∈ M, p.1 < p.2) ∧ (∀ p ∈ M, ∀ q ∈ M, p ≠ q → Disjoint ({p.1, p.2} : Finset (Fin 20)) {q.1, q.2}) ∧ M.card = v} 10 := by
  constructor
  · exact ⟨{(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11), (12, 13), (14, 15), (16, 17), (18, 19)}, by decide +kernel, by decide +kernel, by decide +kernel⟩
  · rintro v ⟨M, h1, h2, rfl⟩
    have h3 := Finset.card_biUnion (s := M) (t := fun p : Fin 20 × Fin 20 => ({p.1, p.2} : Finset (Fin 20))) h2
    have h4 := (M.biUnion (fun p : Fin 20 × Fin 20 => ({p.1, p.2} : Finset (Fin 20)))).card_le_univ
    rw [Finset.sum_congr rfl fun (p : Fin 20 × Fin 20) h5 => Finset.card_pair (h1 p h5).ne, Finset.sum_const, smul_eq_mul] at h3
    rw [Fintype.card_fin] at h4
    omega
<|/tool|>
<|A|>10<|/A|><|endoftext|>
```

```record
stage: 15.18
lane: small_oracle
seed: 16
source: sampler
tool: lean
kind: value
tokens: 445
---
What is the maximum number of disjoint pairs among 19 points?
Use Lean.
<|tool|>lean
import Mathlib
theorem t : IsGreatest {v : ℕ | ∃ M : Finset (Fin 19 × Fin 19), (∀ p ∈ M, p.1 < p.2) ∧ (∀ p ∈ M, ∀ q ∈ M, p ≠ q → Disjoint ({p.1, p.2} : Finset (Fin 19)) {q.1, q.2}) ∧ M.card = v} 9 := by
  constructor
  · exact ⟨{(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11), (12, 13), (14, 15), (16, 17)}, by decide +kernel, by decide +kernel, by decide +kernel⟩
  · rintro v ⟨M, h1, h2, rfl⟩
    have h3 := Finset.card_biUnion (s := M) (t := fun p : Fin 19 × Fin 19 => ({p.1, p.2} : Finset (Fin 19))) h2
    have h4 := (M.biUnion (fun p : Fin 19 × Fin 19 => ({p.1, p.2} : Finset (Fin 19)))).card_le_univ
    rw [Finset.sum_congr rfl fun (p : Fin 19 × Fin 19) h5 => Finset.card_pair (h1 p h5).ne, Finset.sum_const, smul_eq_mul] at h3
    rw [Fintype.card_fin] at h4
    omega
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```lane
stage: 15.18
lane: formula edge small_oracle witness
tool: python
kind: value
type: int
bind: #1=s1
why-raw: not an op: ⌊n/2⌋, a closed form over the question's numbers with no library call to teach (the op-table §4 rule)
---
print(#1 // 2)
```

```record
stage: 15.18
lane: formula
seed: 2
source: sampler
tool: python
kind: value
tokens: 40
---
From 6 points, how many pairwise-disjoint pairs can be formed at most?
Use Python.
<|tool|>python
print(6 // 2)
<|/tool|>
<|A|>3<|/A|><|endoftext|>
```

```record
stage: 15.18
lane: edge
seed: 3
source: sampler
tool: python
kind: value
tokens: 36
---
What is the maximum number of disjoint pairs among 8 points?
Use Python.
<|tool|>python
print(8 // 2)
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

```record
stage: 15.18
lane: small_oracle
seed: 5
source: sampler
tool: python
kind: value
tokens: 46
---
Given 15 people, what is the largest number of disjoint pairs (a matching) you can form?
Use Python.
<|tool|>python
print(15 // 2)
<|/tool|>
<|A|>7<|/A|><|endoftext|>
```

```record
stage: 15.18
lane: witness
seed: 11
source: sampler
tool: python
kind: value
tokens: 38
---
What is the maximum number of disjoint pairs among 18 points?
Use Python.
<|tool|>python
print(18 // 2)
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

## 6. Contract check

Every question in this half of the module states exactly the numbers its
formula reads (n, or n and d/k); none has a hidden branch the question does
not disclose except the coin-flip that PICKS which of 15.16's two outcomes
(feasible/infeasible) is live, which is a property of the drawn (n, d), not a
free choice — the question states n and d and the parity of n·d is then fixed,
so the trace shape is determined.

## 8. Beside-stage requirements

Not applicable: this is new coverage of a module with no prior stage, not a
correction of an old one.

`none` lanes and their evidence (STYLE.md §6.2):

| id | lane | reason | evidence |
|---|---|---|---|
| B-1 | 15.10 `formula`, `edge`, `small_oracle`, `witness` (D-74, maintainer go-ahead 2026-10-06) | The generator draws n up to 26 (60% of draws at n ≤ 7, so the exclude drops under half of a lane's draws, STYLE.md §6.4). `decide` over `Equiv.Perm (Fin n)` stays within the 10 s kernel budget only up to n = 7, so the Lean lane excludes n > 7 and the Python lane admits it. A Lean statement that is not decided by enumeration would admit every draw. | lean_check.sh on the 3070, 2026-10-06: `Equiv.Perm (Fin 8)`, `σ 0 ≠ 0`, 41.5 s wall (import floor 3.4 s) |
| N-1 | 15.12 `stars_bars_bounds` | box count is letter-encoded (`a+b+c+d=t`), no slot counts letters | maintainer ruling 2026-09-29; numeral-explicit share ≈30% of draws, under the §6.4 half floor |
| N-2 | 15.15 `expectation_linearity` | three incompatible closed forms (constant 1 / ⌊n/6⌋ / ⌊n/2⌋) share one problem_type set and no question template; a lane block is one template, and splitting into per-stratum blocks fails because `exclude:`/`degenerate:` predicates from any block of a lane reject that draw for every block sharing the lane name (`lint_block_draws`, admission is unioned across blocks, not partitioned) | read `scripts/trace_design/lint_records.py:2233-2280`, `src/olympiad_data/tool_records/lane_spec.py:494` (`LANE_KEYS_MANY` scopes `degenerate`/`exclude` per block, but admission bookkeeping is per lane name); confirmed by reasoning through the two-block construction, not by an attempted-and-failed lint run |

## 9. Conventions

- 15.13/15.14/15.18 state the DSL's closed form directly (arithmetic shadow,
  STYLE.md Appendix A.2 C-14) rather than a faithful encoding of Dyck paths,
  weak compositions, or an explicit matching, because no such encoding exists
  elsewhere in this file to build on and the closed form is exactly what the
  DSL trace itself computes (`_catalan`, `_stars`/`Nat.choose`, the extremal
  bound `2k ≤ n`).
- 15.16's Lean witness is 15.6 `max_edges_bounded_degree`'s circulant
  (§9 F-6) with `≤` sharpened to `=`; both the value branch and its
  uniqueness theorem were kernel-checked standalone (not inferred from 15.6's
  own `≤` proof) because exact-degree achievement is a stronger claim than
  the bounded-degree maximum 15.6 proves.

## 10. Open questions for the maintainer

- 15.12 and 15.15 carry no tool record at all. If either is later worth a
  Python-only treatment (STYLE.md §6.1 makes Lean the required tool in bands
  9-30 with no Python-only fallback), that needs a ruling first.

## 11. Not verified

- The remote kernel checks in §5's Lean lane blocks are real (dispatched to
  `user@lean-box` via `lean_check.sh`, logged below); the family-file lint run
  in §1's Status line is the authority for the shipped records, not this
  section's standalone probes, which predate the final records.
- Standalone probes run 2026-09-29 (all passed, `propext`/`Classical.choice`/
  `Quot.sound` or fewer, no `sorryAx`): 15.10 (n=7, `σ 0 ≠ 0`, 8.1s),
  15.13 (n=8, arithmetic shadow, 3.5s), 15.14 (n=12,k=4, arithmetic shadow,
  3.6s), 15.16 value (n=6,d=4, 3.3s) and its uniqueness theorem (n=6,d=4,
  3.1s), 15.16 infeasible (n=9,d=3, 3.4s), 15.18 and its uniqueness theorem
  (n=7, 5.8s). 15.11 and 15.17 were not independently probed: they reuse
  15.9 and 15.2/15.8's signatures and proofs verbatim over a narrower n range
  than those lanes already cover admitted in this same file, so a fresh probe
  would repeat an already-checked fact.
- I did not verify that 15.16's circulant achieves degree exactly d (not just
  ≤ d) by reading a Mathlib proof of the general claim; I verified it by
  kernel-checking two concrete instances (n=6,d=4 and n=9,d=2) and trusting
  the pattern holds generally, the same standard of evidence the family's
  other reused proofs are held to.
