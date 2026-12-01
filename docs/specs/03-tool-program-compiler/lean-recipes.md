# Lean statement builders and proof recipes (Spec 03 §3.6, T-401, T-402, T-404)

Status: MEASURED 2026-09-30 at HEAD `708a06f` plus the working tree. Owner: S3-4L.
Code: `src/olympiad_data/tool_records/ops/lean.py`. Tests: `tests/tool_records/ops/test_lean_builders.py`,
`tests/tool_records/ops/test_lean_recipes.py`. Evidence: `ignored/spec03/lean/` (logs named below).
T-403 (the pilot Lean ops) is not built: it waits on ruling R-1.

A Lean op lane states what it claims with a **builder** and proves it with a **recipe**. Both are plain
functions; the Lean op entries of `ops/registry.py` (S3-2D) call them. Neither reads a lane block.

## 1. Builders (T-401)

Every argument is a Lean term (`lean.Term`) that the op builds from the transcribed question
(`span_term(mN)`, `number_term(nN)`) or fixed op text (a function name, a carrier type). The value comes
from the DSL answer through a hole. A builder returns a `Statement`: `.signature` (the `theorem t … := by`
line), `.match` (the hole spans as a `lane_spec.Match`), `.holes`, `.hole_types`, `.kind`.

| builder | signature | STYLE §5.4 pinning form |
|---|---|---|
| `value_eq(lhs, value, hole_type, binders=NO_BINDERS)` | `theorem t <binders> : <lhs> = <v>` | 1 (closed `e = v`) |
| `value_singleton(set, value, hole_type, binders=…)` | `theorem t <binders> : <set> = {<v>}` | 1 |
| `value_eqs([(lhs, value, hole_type), …], binders=…)` | `… : <l1> = <v1> ∧ <l2> = <v2> ∧ …` | 7 (conjunction) |
| `crt(var, [(r, m), …], (R, M))` | `… : (∀ x : ℕ, x % m1 = r1 ∧ … ↔ x % M = R) ∧ R < M` | 3 (T-CRT) |
| `crt(var, [(r, m), …])` | `… : ∀ x : ℕ, x % m1 = r1 ∧ … ↔ False` (verdict) | none |
| `is_least(set, value, hole_type, binders=…)` | `… : IsLeast <set> <v>` | 2 |
| `is_greatest(set, value, hole_type, binders=…)` | `… : IsGreatest <set> <v>` | 2 |
| `verdict(prop, holds, binders=…, negation="not")` | `… : <prop>` or `… : ¬ <prop>` (`negation="rel"`: `≠`, `∉`) | none |
| `claim(prop, binders=…)` | `… : <prop>` | none |

Checks beside `t`, for a builder's statement:

| check | call | note |
|---|---|---|
| `u` and `ht` (§5.4) | `Statement.uniqueness(proof=None)` | writes the proof for a closed form 1 or 2 (`h.symm.trans t`, `h.unique t`); with binders the op passes the proof. `lane_spec.uniqueness_part` also takes a builder's match unchanged. |
| `w` (§5.3) | `Statement.witness(lines)` | the op gives the witness proof: a lane block's `witness:` line names lane slots (`#q1`), which a builder's match does not carry |
| `rK`, `rv`, `htrv` (§5.3) | `lean.exclusivity(own, {label: Statement}, {label: lines})` | same text as `lane_spec.exclusivity_part`, built from the op's statements of the other outcomes; `exclusivity_part` itself raises `TemplateError` on a builder match |

Helpers for the terms: `term`, `ident`, `binop` (Lean 4 precedences and associativity), `neg`, `minus`
(`v - (-3)` written `v + 3`), `app`, `dot`, `method`, `fun_`, `big_op` (`∑`/`∏`, body at precedence 67),
`conj` (splices nested conjunctions), `not_`, `negate`, `binder_term`, `binder_mem`, `set_of`, `set_sep`,
`extremum_set` (`{v : T | ∃ x : T, c ∧ v = f}`), `number_term`, `span_term` (flips `>`/`≥` to `<`/`≤`,
the Mathlib form), `Binders` (`.data`, `.hyp` numbers `h1`, `h2`, … in order, `.inst`).

### Evidence

- Byte equality with the live lane fill (`lane_spec.fill_lean(lane, q, guess).signature`) on real draws
  (`Drawer(1.0)`), 33 cases in `test_lean_builders.py::test_builder_writes_the_existing_statement`, 30
  distinct lane blocks. Blocks per builder (a block is its file and line): value_eq 7, value_singleton
  3, value_eqs 4, crt 3, is_least 3, is_greatest 4, verdict 3, claim 3. A 31st block, 10.18, is the
  `verdict(negation="rel")` and `exclusivity` test.
- Whole lanes: `ignored/spec03/lean/check_builders_vs_baseline.py` runs every case op over every admitted
  T-101 baseline draw of its lane (live draws for 66.5, which the baseline has not reached):
  `ignored/spec03/lean/builders_vs_baseline.log`. Final run: 6866 of 6874 draws over 33 lanes give the
  lane fill's signature byte for byte, 0 draws give a different signature. The 8 others are 16.12
  `coprime_product` draws the op cannot read (`gcd(49,100)`, which the transcriber refuses as a comma
  run). The op half in the tests is a sketch of the op table, not the op table.
- Falsification: `ignored/spec03/lean/mutate_lean.py` breaks one construct at a time (38 mutations: 11
  builders and statement checks, 12 printer, 1 uniqueness, 12 recipes, 2 exclusivity) in a copy of
  `src/olympiad_data` and runs both test files; each mutation must make a test fail:
  `ignored/spec03/lean/mutations.log`.

## 2. Recipes (T-402)

A recipe is a named tactic script with typed holes: `recipe(name, **holes)` checks each hole against
its kind (`h` hypothesis number ≥ 1, `nat`, `int`, `bool`, `term`, `terms`, `terms0`, `name`, `names`,
`names0`) and returns the tactic lines without the 2-space base indent, the shape of a lane block's
`proof:` lines. A missing, unknown or ill-typed hole raises `LeanBuildError`.

Kernel check: `ignored/spec03/lean/kernel_recipes.py` takes 5 or more real draws per recipe (T-101
baseline rows, live draws for bands the baseline has not reached), replaces the lane body's proof by
the recipe's lines, and runs the body on the 3070 through `lint_records.run_lean` (2 in flight). A body
passes when `lint_records.lean_verdict` accepts it (exit 0, no error, no warning but an unused variable,
axioms within propext, Classical.choice, Quot.sound). Kernel time is `lean_ms` minus the import floor
(`FLOOR_BODY`, measured at the start and the end of the run); the table uses the smaller floor, so the
kernel time is an upper bound. The 3070 was shared with the T-101 admission, so times carry load noise
(the floors of the final run were 3691 ms and 3116 ms). Budget L52: 10,000 ms.

Final run: 119/119 recipe bodies pass, 23/23 broken variants fail, 25/25 T-404 jobs as expected, 4/4
proposed forms pass (`ignored/spec03/lean/kernel_recipes.log`, rows in `kernel_recipes.jsonl`). Earlier
runs with the same bodies: `kernel_recipes.run1.*` (18 recipes), `kernel_recipes.run2.*` (5 later
recipes), `kernel_recipes.run3.*` (T-404).

| recipe | holes | proves | lanes checked (draws) | lines = lane | kernel ms, final run median / max (max over all runs) |
|---|---|---|---|---|---|
| `decide` | none | a closed decidable goal | 16.20, 15.5, 16.19, 15.1, 16.10, 16.12 (6) | 6/6 | 548 / 818 |
| `subst_decide` | `defs: nat` | a named object bound by defining equations, then `decide +kernel` | 16.12, 23.4 (5) | 5/5 | 2451 / 3760 (run 1: 698) |
| `gate_reject` | none | `¬ ∃ r, gate ∧ …` with a false gate | 16.11, 23.1 (5) | 5/5 | 164 / 273 |
| `crt_iff` | none | T-CRT: `constructor <;> omega` | 16.9, 16.23, 23.13 (5) | 5/5 | 381 / 475 |
| `crt_iff_false` | `var: name` | a system with no solution | 16.23, 23.13 (5) | 5/5 | 1315 / 2871 (run 1: 272) |
| `injective_collapse` | `inj: h`, `eq: h` | `f a = f b` gives `a = b`, then `linarith` | 14.3 (5) | 5/5 | 434 / 890 |
| `extremum_sos` | `witness: terms`, `variables: names`, `constraints: nat`, `hints: terms`, `clear_denominators: bool` | an extremum bounded by squares | 13.1, 13.6, 13.8 min and max (5) | 5/5 | 1210 / 3544 (run 1: 347) |
| `extremum_linear` | `witness`, `variables`, `constraints` | a linear objective on an interval | 13.4 (5) | 5/5 | 255 / 298 |
| `extremum_abs` | `witness`, `variables`, `constraints` | `|x + c|` on an interval | 13.7 (5) | 5/5 | 300 / 321 |
| `least_by_cases` | `var: name` | `IsLeast {n : ℕ | P n} m`, smaller n refuted case by case | 25.16 (5) | 5/5 | 311 / 351 |
| `quadratic_least_root` | `var: name`, `roots: terms`, `excluded: bool` | the least root of a monic quadratic | 23.8 (5) | 5/5 | 327 / 355 (run 1: 1012) |
| `tree_degree_sum` | `tree: h` | the degree sum of a tree | 15.2, 15.17 (5) | 5/5 | 295 / 311 |
| `tree_edges` | `tree: h` | the edge count of a tree | 15.8 (5) | 5/5 | 262 / 304 (run 1: 4018) |
| `handshake` | `hyps: nat` | a regular graph, by the degree sum | 15.20 (5) | 5/5 | 248 / 296 |
| `ring` | none | a polynomial identity | 24.4, 24.19 (5) | 5/5 | 264 / 301 (run 1: 1245) |
| `pell_fundamental` | `d: term`, `y0: term` | the fundamental Pell solution | 16.14, 16.21 (5) | 0/5, replaces flag F-2 | 466 / 500 |
| `linarith_facts` | `facts: terms` | a linear consequence of named lemma instances | 9.1 (5) | 5/5 | 444 / 452 |
| `derangement_count` | `n: term` | the derangements of `Fin n` | 15.11, 15.9 (5) | 5/5 | 312 / 334 |
| `norm_num_closed` | `defs: nat`, `lemmas: names0` | a closed numeric goal | 24.16, 24.22, 66.1, 27.16, 11.20 (5) | 5/5 | 336 / 357 |
| `residue_cases` | `var: name`, `m: term`, `negated: bool`, `sums: bool` | a statement about `e % m` for every integer | 24.6, 25.8, 25.9, 25.3, 25.17, 25.20 (6) | 3/6, replaces F-4 and F-5 | 374 / 708 |
| `root_set_by_factor` | `var: name`, `roots: terms`, `gate: h`, `eq: h` | `{v | v ≠ r ∧ quadratic} = {s}` (Vieta flip) | 25.21 (5) | 5/5 | 337 / 350 |
| `extremum_argset` | `defs: nat`, `witness: term`, `domain: name`, `close: name`, `hints: terms0` | `IsLeast/IsGreatest (image) v ∧ {x | f x = v} = {w}` on ℝ or an interval | 65.3 ×3, 65.4, 65.5, 66.3 ×2 (7) | 6/7, replaces F-6 | 433 / 457 |
| `extremum_argset_finite` | `defs: nat`, `witness: term`, `size: nat`, `punctured: bool` | the same over a listed finite domain | 65.1, 65.2, 65.6 (5) | 5/5 | 361 / 450 |

"lines = lane" counts draws where the recipe writes the lane block's proof lines byte for byte. Where a
recipe replaces a flagged form (§4), its lines differ on purpose and the kernel run is its only proof.
The largest kernel time seen in any run is 4018 ms (`tree_edges`, run 1), under the 10,000 ms budget.

Falsification, per recipe (final run, all 23 fail in Lean as required): a wrong hole value where the
recipe has a value hole (witness moved by +1, roots moved, `y0 + 1`, the tree hypothesis named `h2`,
`n + 1`, the gate hypothesis swapped, the regularity hypothesis left out of `simp`), else the closing
tactic replaced by `skip`. In the unit tests, `mutations.log` breaks each recipe body once more.

## 3. Coverage

### 3.1 Recipe clusters with 5 or more lane blocks (T-105, counted by distinct file:line)

T-105 clusters group blocks by tactic SET, not by script (the `norm_num` cluster holds 21 proof shapes
over 36 rows), so a recipe is one proof shape and a cluster can need several. "Checked" counts the
blocks whose lanes are in the recipe tests; the rest of a covered cluster is not measured one by one.

| cluster | blocks | recipes | blocks checked |
|---|---:|---|---:|
| `decide +kernel` | 71 | `decide`, `subst_decide`, `gate_reject` | 11 |
| `norm_num` | 31 | `norm_num_closed` | 5 |
| `linarith` | 18 | `injective_collapse`, `linarith_facts` | 2 |
| `norm_num + simp + nlinarith + rfl` | 13 | `extremum_argset` | 5 |
| `simp + omega` | 12 | `tree_degree_sum`, `tree_edges`, `handshake` | 5 |
| `simp + linarith` | 9 | raw | 0 |
| `norm_num + nlinarith + rfl` | 8 | `extremum_sos` | 3 |
| `norm_num + linarith` | 8 | raw | 0 |
| `norm_num + rfl` | 8 | `extremum_argset_finite` | 3 |
| `norm_num + simp + interval_cases` | 7 | `residue_cases` | 6 |
| `decide +kernel + simp + omega` | 6 | raw | 0 |
| `decide +kernel + simp + linarith + linear_combination + rfl` | 6 | `root_set_by_factor` | 1 |
| `linarith + ring` | 6 | raw | 0 |
| `linarith + linear_combination + ring` | 6 | raw | 0 |
| `nlinarith + linarith` | 6 | raw | 0 |
| `norm_num + simp + linarith + rfl` | 5 | `extremum_argset` | 2 |

The brief counts 20 clusters with 5 or more members; that count is rows (lane keys). By distinct lane
blocks there are 16. The 4 clusters with 5 or more rows and fewer than 5 blocks (`omega`, 12 rows over
4 blocks, is covered by `crt_iff`, `crt_iff_false`; `decide +kernel + simp`, 3 blocks, by
`derangement_count`; the 16.16/23.11 cluster, 2 blocks; the Pell cluster, 3 blocks, by `pell_fundamental`).

Raw, with the reason:

- `simp + linarith` (9.2 `converse_parallel_check`, `reject_parallel_claim`, `reject_same_side_sum`,
  `same_side_converse`; 9.5; 9.16; 32.5): each proof is a lemma chain for one configuration
  (`AffineSubspace` parallels, oriented angles, a set equality of a linear system). No two blocks share
  a script except the 9.2 pair and the 32.5 pair. 9.16 has lines over 100 tokens.
- `norm_num + linarith` (9.5 `construct_midline_similarity`; 9.6 area forms; 32.11, 32.13 span
  membership): per-configuration rewrites (`areaForm`, `midpoint_vsub_midpoint`). 32.11 has a
  142-token line (N-19).
- `decide +kernel + simp + omega` (15.16, 15.6, 15.7, 25.10): pigeonhole and regular-graph existence.
  Each proof carries its own witness construction (`SimpleGraph.fromRel …`, a fiber function), so the
  recipe would have the whole witness as a hole. 15.7 `duplicate_residue` is DESIGN-GUIDE N-19 itself.
- `linarith + ring`, `linarith + linear_combination + ring` (9.7, 9.13, 66.2): special right triangles by
  `cos_angle_mul_dist_of_angle_eq_pi_div_two`; lines of 149 to 193 tokens. A recipe would freeze an
  N-19 form. Fix the blocks first (a shorter lemma path), then write the recipe.
- `nlinarith + linarith` (9.4, 9.7 `construct_equilateral_altitude`): altitude and geometric mean; seven
  9.4 lines of 164 to 172 tokens. Same reason.

### 3.2 Statement clusters (T-105)

| cluster | blocks | builder | blocks checked |
|---|---:|---|---:|
| `value: rel =` | 99 | `value_eq` | 4 |
| `value: IsLeast` | 47 | `is_least` | 3 |
| `value: rel ∧` | 42 | `value_eqs` | 4 |
| `verdict: ¬∃ + ∃` | 26 | `verdict` | 1 |
| `value: set =` | 20 | `value_eq` (set hole), `value_singleton` | 6 |
| `value: IsGreatest` | 18 | `is_greatest` | 4 |
| `verdict: rel =` | 9 | `verdict` | 1 |
| `claim: rel ∣` | 7 | `claim` | 1 |
| `claim: rel ≠` | 6 | `claim` | 0 (the statements are unchecked; `residue_cases` proves them) |
| `verdict: rel ∧ + ¬` | 5 | `verdict` | 1 |
| `value verdict: rel ∧ + ∀` | 5 | `crt` | 3 |
| `claim: ∀`, `claim: rel ∧` | 4, 3 | `claim` | 1, 1 |
| `verdict: rel = + rel ≠` | 1 | `verdict(negation="rel")` + `exclusivity` | 1 (10.18) |

Left raw, with the reason:

- `value verdict: rel ∧` (8 blocks: 32.9, 32.12, 66.1, 66.2, 71.11, 71.17): a valued conjunct beside a
  fixed decided conjunct (`A.det = ?1 ∧ A.rank = 2`, `… = ?1 ∧ z ∉ box`). A builder needs a mixed parts
  list; no op consumes it before T-5xx, and these bands sit outside the Spec 02 Lean range 9-30.
- `value: IsGreatest + IsLeast` (4), `value verdict: IsLeast + set =` (3, 16.14 Pell with a pair hole
  `(?1, ?2)`), `value: IsLUB` (3), `value: ∃` (3), `value verdict: set =` (3) and the 21 clusters of 1
  or 2 blocks: each needs its own parts list. Built when an op lane needs one; each is a small
  `Statement` constructor on the `value_eq` model.

## 4. Blocks that fail the ship standard

"Would a Lean user write this?" Each flag names the block, the defect and the proposed form. "Kernel"
means the proposed form passed the 3070 on real draws in `kernel_recipes.log`.

| flag | block (file:line) | defect | proposed form | kernel |
|---|---|---|---|---|
| F-1 | 24.17 `core-wide-siblings.md:277-279`; 24.1 `proof-machinery.md:473-475` | `have h2 : (147 : ℤ) ^ 2 = 21609 := by norm_num`, `rw [h2]`, `exact h2 ▸ pow_dvd_pow_of_dvd h1 2`: the square is parked in a `have`, the `rw` and the `▸` are no-ops, and the claim ablation passes only because the name `h2` is used | state the evaluated target the answer names: `theorem t (n : ℤ) (h1 : 147 ∣ n) : 21609 ∣ n ^ 2`, proof `rw [show (21609 : ℤ) = 147 ^ 2 by norm_num]`, `exact pow_dvd_pow_of_dvd h1 2` | yes (2 draws) |
| F-2 | Pell `diophantine.md:465` (16.14), `:553` (23.9), `band16-beside-siblings.md:635` (16.21), `recognition-descent-assembly.md:454` (23.12) | `have h3 : ∀ y < ?2, 0 < y → …`: the bound variable shadows the solution's `y`; with y0 = 1 the search is empty ceremony | `recipe("pell_fundamental")`: the search names `k`; with y0 = 1 the proof is `exact ⟨by nlinarith, h1⟩` | yes (5 draws, one with y0 = 1) |
| F-3 | the 30 proof lines of 120 or more SmolLM2 tokens, listed in `ignored/spec03/lean/long_lines.tsv` (largest: 11.20 `euclidea-coordinates.md:353`, 313 tokens; 11.23 `:639`, 243; 15.19 `domino-region-tiling.md:145`, 241; 27.15 `proof-machinery.md:4065,4068`, 232; 9.4 `foundations-strategy.md:3750-4332`, seven lines of 164-172; 9.7/9.13, 149-193; 23.14 `band-23-siblings.md:968`, 136) | DESIGN-GUIDE N-19 | a shorter lemma path, or split the line into named `have` steps; not written here | no |
| F-4 | 25.3 `proof-machinery.md:1697-1699`; 25.18 `core-wide-siblings.md:661-663` | `apply Classical.byContradiction`, `intro h1`, `have h2 := not_not.1 h1`: a double negation to reach what `intro h1` gives on a `≠` goal | `recipe("residue_cases", negated=True)`: `intro h1`, the two residue bounds, `interval_cases h4 : x % m <;> simp [pow_succ, Int.mul_emod, h4] at h1` | yes on 25.3; 25.18 not run |
| F-5 | 25.17 `core-wide-siblings.md:596-599`; 25.20 `:794-797` | a `have` that restates the residue identity, `rw`, `generalize`, then `interval_cases r`: three lines where one `simp` set does the work | `recipe("residue_cases")` (`sums=True` adds `Int.add_emod`) | yes |
| F-6 | 66.3 `stationary_global_min` `foundations-convex.md:3414,3419` | `nlinarith [sq_nonneg (x - (-5))]` and `sq_nonneg (x - 0)` | `sq_nonneg (x + 5)`, `sq_nonneg x` (`lean.minus`) | yes |
| F-7 | 10.18 `euclidea-circles.md:597-598` | `#(k)` inside `!₂[…]` writes `!₂[(-6), 0]`: an element of a vector literal is not an argument position; 11.20 mixes `!₂[(2 : ℝ), (-3)]` | `!₂[-6, 0]` (`#k` there) | yes (both outcomes) |
| F-8 | 15.13 `deep-strategy.md:496` (`Nat.choose (2 * n) n / (n + 1)`), 15.14 `:664`, 15.8 `perfect_matchings` `strategy.md:3234`, `tree_colorings` `:3169`, 15.9 `rook_forbidden_diagonal` `:3626`, 15.18 `deep-strategy.md:1190` | the statement is the solver's closed form, not the question: `decide` checks arithmetic, not the count the question asks (the Lean form of DESIGN-GUIDE N-10) | state the count over the objects (`(Finset.univ.filter …).card = ?1`, as 15.11 derangements does) and prove it through a Mathlib lemma | no |
| F-9 | 16.25 `zero-term-square.md:121` | `have h2 : x ^ 2 + 0 ^ 2 = #1 := h1` restates `h1` | drop the line, use `h1` | no |
| F-10 | 15.18 `deep-strategy.md:1191` | one `refine` line with `fun (v2 : ℕ) h1 => by simp only … at h1; omega`: the name `v2` has no `v1`, and `h1` inside a lambda shadows the §5.2 numbering | `constructor`, `· simp only [Set.mem_setOf_eq]; omega`, `· intro v h1`, `  simp only [Set.mem_setOf_eq] at h1`, `  omega` | no |
| F-11 | 15.5 `strategy.md:2090` block; every `P` / `¬ P` verdict pair | `¬ (a % 2 = b % 2)` where Mathlib writes `≠` | keep until lint change L-2 lands, then `negate(style="rel")` | no |

The lane-quality findings for other owners are in §6.

## 5. T-404: the checks on builder output

`kernel_recipes.py` part T-404, final run 25/25 as expected:

- `lane_spec.check_theorems(lane, outcome, surface, builder.signature, builder.match, holes)` returns the
  same text as for the lane fill, and the kernel accepts `t`, `u`, `ht`: value_eq (16.22, 14.3, 16.10
  ×2), value_eqs (16.12 ×2), value_singleton (25.21, 66.5), is_least (13.1), is_greatest (13.4),
  verdict (16.20, both outcomes: a negation pair, no extra theorem).
- `Statement.uniqueness()` equals the lane's `u` and passes on 16.22, 16.10 ×2, 13.1, 13.4.
- `Statement.witness(lines)` equals the lane's `w` and passes on 24.17 ×2 and 24.5.
- `lean.exclusivity` equals `exclusivity_part` and passes on 10.18 (both outcomes, `r1`) and 16.23 (the
  value record refutes `no solution` as `r1`; the no-solution record refutes the value as `rv`, `htrv`).
- `lint_records.claim_ablations` on the builder's 24.17 body (guess `625 ∣ n^2`): the ablated body fails,
  as required. On the guess `21,609 ∣ n^2` it finds no line to ablate (lint change L-1).

### Lint and lane_spec changes proposed (not made: the files are not S3-4L's)

- **L-1** `scripts/trace_design/lint_records.py:3110`, `claim_ablations`: the guess number keeps its
  thousands comma (`21,609`) and never meets the Lean number (`21609`), so a claim whose answer has a
  comma is never ablation-tested. Change
  `wanted = {qn.text for qn in LN.question_numbers(guess)} - stated - {"0", "1"}` to
  `wanted = {qn.text.replace(",", "") for qn in LN.question_numbers(guess)} - stated - {"0", "1"}`.
  Add a self-test case with a comma guess.
- **L-2** `src/olympiad_data/tool_records/lane_spec.py:2487`, `negation_pair`: accept the Mathlib
  spellings, so a verdict pair may be written `a = b` / `a ≠ b` and `a ∈ s` / `a ∉ s` without refute
  lines: also return True when one statement is the other with its top-level `=` replaced by `≠`
  (or `∈` by `∉`), same binders, no other change.
- **L-3** (for op lanes, T-5xx) `lane_spec.exclusivity_part` and the witness line read the lane's slot
  map. An op lane has none. Either the op-lane path of the emitter and the lint calls
  `lean.exclusivity` and `Statement.witness` (no lane_spec change), or `exclusivity_part` takes the
  other outcomes' signatures as an argument. The first needs nothing from S22.

## 6. Findings for other owners

- 25.12 `second_root_descent` (`proof-machinery.md:2169`): the bind lines give the wrong slots on most
  surfaces. Live draws seeds 1, 2, 6 are `fill_error` (`#1 = q5`: no such position); seeds 3, 4, 5
  write a false theorem (seed 3: `{b : ℤ | b ≠ 4 ∧ 1 ^ 2 + b ^ 2 = 2 * (1 * b + 1)} = {112}` for the
  pair (1560, 418) at k = 4). Admission rejects those draws in Lean; the stage trains on fewer rows.
  Read from the fills, not kernel-checked.
- Transcriber (S3-2B): `$(0,3)$` in "maximize … on $(0,3)$" reads as a tuple, where the text means an
  open interval; `$\max(−5x+8)$` and 66.5's `$\Pi_{[4,5]}(−2)$` are `unknown-command` residue (the
  test op reads the three numbers of the `\Pi` span in order, which the text decides); 16.12
  `coprime_product` writes `gcd(49,100)`, which the transcriber refuses as a comma run (one number or
  a list), so 8 of its 97 baseline draws cannot be an op lane until a declaration reads it.

## 7. Not verified

- The builders reproduce 30 lane blocks (31 with 10.18); the other blocks of each cluster are not run against them.
- Recipe lines equal the lane body on the lanes in §2 only; a covered cluster's other blocks are not
  measured one by one.
- Kernel times come from a 3070 shared with the T-101 admission; the budget margin is wide (largest
  4018 ms against 10,000 ms), but single numbers are noisy.
- 25.18 under `residue_cases`; F-3, F-8, F-9, F-10 proposed forms in Lean.
- T-403 (the pilot Lean ops) is not built (R-1).
