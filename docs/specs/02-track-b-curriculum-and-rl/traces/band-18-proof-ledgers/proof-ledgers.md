# Trace family: `proof_ledgers` (band 18)

Status: new family (Spec 03 stage building, W-M17, 2026-10-08), STYLE.md v3.0 op lanes. Lint: SUMMARY PASS, 0 violations, with Lean (§11).

Lean op lanes: every lane block below states `op:` lines (`tool_records/ops/lean_meta.py`, and `crt_system` of the band-16 module). No lane is raw.

Spec: [Spec 02](../../../02-track-b-curriculum-and-rl.md), [Spec 03](../../../03-tool-program-compiler.md). Contract: [STYLE.md](../STYLE.md). Author: W-M17. Measured at a5a25a8 plus this change, seeds 1-400, difficulty 1.0, SmolLM2-135M tokenizer for trained tokens. Lean `v4.31.0` with Mathlib on the 3070 through `scripts/trace_design/lean_check.sh` and the admission runner.

A **trace family** is a set of substages whose tool record has the same shape up
to parameters. Every record in this file is checked by
`./.venv/bin/python scripts/trace_design/lint_records.py <this file>`.

**Result.** Band 18 is 16 substages from two generator modules,
`formalization_bridge.py` (18.1-18.8, 32 lanes) and `olympiad_capstone.py`
(18.9-18.16, 24 lanes). The questions ask for a "proof ledger" (claim atoms, a
dependency graph, a verified leaf, an assembled proof) and then for one value:
the value the claim instantiates. That value is the record's answer, and the
statement is the instantiated claim. 42 lanes are `record`, 2 are `beside`
(18.12) and 12 are `none` (18.2, 18.7, 18.10, 18.16), each with its evidence
in the row.

## 1. Substages covered

| id | generator | lanes | what the record states |
|---|---|---|---|
| 18.1 | `claim_extraction_18_1` | `extract_affine_claim`, `extract_diff_of_squares`, `extract_product_sum`, `extract_square_gap` | f(k) of an affine f; a² − b², a² + b² from a sum and a difference or product; the square gap |
| 18.2 | `lemma_dependency_graph_18_2` | four lanes | none: lemma names, a hidden tie-break, a copied edge |
| 18.3 | `givens_goal_normalization_18_3` | four lanes | f(k) of an affine f on ℤ |
| 18.4 | `algebra_leaf_verification_18_4` | four lanes | the gap a² + b² − 2ab or (a − b)² |
| 18.5 | `geometry_leaf_verification_18_5` | four lanes | `dist (0, 0) (x, y) ^ 2` |
| 18.6 | `contradiction_skeleton_18_6` | four lanes | the squares mod m, and that t is none of them |
| 18.7 | `case_proof_skeleton_18_7` | four lanes | none: the partition {0, …, m − 1} of the stated m |
| 18.8 | `proof_assembly_18_8` | four lanes | the gap, as 18.4 |
| 18.9 | `theorem_precondition_ledger_18_9` | six lanes | the opposite angle of a cyclic quadrilateral |
| 18.10 | `branch_coverage_ledger_18_10` | `core`, `edge` | none, as 18.7 |
| 18.11 | `domain_ledger_formalization_18_11` | `core`, `edge` | the gap, as 18.4 |
| 18.12 | `equality_attainability_ledger_18_12` | `core`, `edge` | beside: the gap, asked alone |
| 18.13 | `dependency_repair_ledger_18_13` | `core`, `edge` | `dist (0, 0) (x, y) ^ 2` |
| 18.14 | `semantic_leaf_status_18_14` | `core`, `edge` | the merged CRT class, or `no solution` |
| 18.15 | `lean_shaped_atoms_18_15` | six lanes | `{x : ℤ | c ≤ a * x + b} = Set.Ici k` |
| 18.16 | `checked_dependency_assembly_18_16` | `core`, `edge` | none, as 18.7 |

The lanes of 18.3-18.16 share every question template of their substage, so
each substage is one template group with one lane block (STYLE §5.3, L53).
18.1 and 18.2 have one template group per lane. The census of every lane is
`ignored/spec03/w-m17/census.md`.

Coverage (every lane of both modules over seeds 1-400). "degenerate" names the
lane block's `degenerate:` predicate (STYLE §6.4); "modal" is the most frequent
admitted answer and its count.

```coverage
module: formalization_bridge.py
stage | lane | tool | status | note
18.1 | extract_affine_claim | lean | record | degenerate: f(0) (the value copies the intercept), f(x) = 1x (it copies the point) or f(1) with no intercept (it copies the slope), 17/97 (§8 B-9); 80/97 admitted, 64 distinct answers, modal `90` 4/80; the lane declares `functions=f`
18.1 | extract_diff_of_squares | lean | record | degenerate: a − b = 1 or a + b = 1, so a² − b² copies the other given, 11/109 (§8 B-10); 98/109 admitted, 38 distinct answers, modal `45` 6/98
18.1 | extract_product_sum | lean | record | degenerate: s² < 4p, no real a, b with a + b = s and ab = p, 15/94 (§8 B-1); 79/94 admitted, 39 distinct answers, modal `398` 5/79
18.1 | extract_square_gap | lean | record | 100/100 admitted, 22 distinct answers, modal `4` 22/100
18.2 | branch_merge_dependency_graph | lean | none | no op can read the question: its data are lemma names L1..L6, which are names, not numbers (STYLE L30), in prose with no math span; and the answer is one of several valid build orders in 97/97 draws, chosen by an index tie-break the question does not state (§8 B-2, B-5)
18.2 | chain_dependency_graph | lean | none | no op can read the question: its data are lemma names L1..L6, which are names, not numbers (STYLE L30), in prose with no math span; Lean states the one build order (§4: `decide` checks it), so the gap is the reader (§8 B-5); one valid order in 109/109 draws
18.2 | cycle_reject_dependency_graph | lean | none | the answer `reject Li<-Lj` names the proposed edge the question states, in 94/94 draws: a copy (§8 B-3); no op can read lemma names (§8 B-5)
18.2 | diamond_dependency_graph | lean | none | no op can read the question (lemma names, §8 B-5); the answer is one of several valid build orders in 100/100 draws, chosen by an index tie-break the question does not state: the statement `the order is unique` is false (§4, `decide` refutes it) (§8 B-2)
18.3 | normalize_affine_value_goal | lean | record | degenerate: f(0) (the value copies the intercept), f(x) = 1x (it copies the point) or f(1) with no intercept (it copies the slope), 20/109 (§8 B-9); 89/109 admitted, 60 distinct answers, modal `4` 4/89; one block of four lanes; `functions=f`
18.3 | normalize_boundary_target_goal | lean | record | degenerate: f(0) (the value copies the intercept), f(x) = 1x (it copies the point) or f(1) with no intercept (it copies the slope), 14/97 (§8 B-9); 83/97 admitted, 60 distinct answers, modal `19` 4/83; same block
18.3 | normalize_integer_domain_goal | lean | record | degenerate: f(0) (the value copies the intercept), f(x) = 1x (it copies the point) or f(1) with no intercept (it copies the slope), 12/100 (§8 B-9); 88/100 admitted, 64 distinct answers, modal `1,099` 4/88; same block
18.3 | normalize_negative_intercept_goal | lean | record | degenerate: f(0) (the value copies the intercept), f(x) = 1x (it copies the point) or f(1) with no intercept (it copies the slope), 11/94 (§8 B-9); 83/94 admitted, 41 distinct answers, modal `8` 6/83; same block
18.4 | verify_boundary_gap_leaf | lean | record | 94/94 admitted, 14 distinct answers, modal `1` 16/94; one block of four lanes
18.4 | verify_equality_gap_leaf | lean | record | 100/100 admitted, 1 distinct answers, modal `0` 100/100; a = b in every draw, so the lane answers 0; its template group answers otherwise (STYLE §6.3: constant is judged per group) (§8 B-6)
18.4 | verify_inequality_gap_leaf | lean | record | 109/109 admitted, 13 distinct answers, modal `1` 26/109; same block
18.4 | verify_positive_domain_gap_leaf | lean | record | 97/97 admitted, 14 distinct answers, modal `1` 14/97; same block
18.5 | verify_axis_distance_leaf | lean | record | excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 0/100 (§8 B-8); 100/100 admitted, 7 distinct answers, modal `81` 17/100; one block of four lanes
18.5 | verify_diagonal_distance_leaf | lean | record | excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 0/97 (§8 B-8); 97/97 admitted, 10 distinct answers, modal `25` 17/97; same block
18.5 | verify_distance_leaf | lean | record | excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 24/109 (§8 B-8); 85/109 admitted, 21 distinct answers, modal `9,901` 13/85; same block
18.5 | verify_large_coordinate_leaf | lean | record | excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 46/94 (§8 B-8); 48/94 admitted, 2 distinct answers, modal `19,602` 24/48; same block
18.6 | assumption_refutation_skeleton | lean | record | 97/97 admitted, 3 distinct answers, modal `{0,1,4}` 42/97; one block of four lanes: the square table and the residue it excludes
18.6 | impossible_square_residue_skeleton | lean | record | 94/94 admitted, 3 distinct answers, modal `{0,1,4}` 42/94; same block
18.6 | modular_contradiction_skeleton | lean | record | 109/109 admitted, 3 distinct answers, modal `{0,1}` 46/109; same block
18.6 | residue_table_contradiction | lean | record | 100/100 admitted, 3 distinct answers, modal `{0,1}` 40/100; same block
18.7 | mod3_branch_coverage_atom | lean | none | the answer is {0, …, m − 1} for the one number m the question states (m ∈ {2, 3, 4, 6}, 400/400 draws, 4 distinct instances in the stage); a Lean statement exists and checks (§4: the residues of the integers mod 3 are {0, 1, 2}), but its value is the range of the stated m, and 400 records of 4 bodies teach no computation (§8 B-4)
18.7 | mod4_branch_coverage_atom | lean | none | the answer is {0, …, m − 1} for the one number m the question states (m ∈ {2, 3, 4, 6}, 400/400 draws, 4 distinct instances in the stage); a Lean statement exists and checks (§4: the residues of the integers mod 3 are {0, 1, 2}), but its value is the range of the stated m, and 400 records of 4 bodies teach no computation (§8 B-4)
18.7 | mod6_branch_coverage_atom | lean | none | the answer is {0, …, m − 1} for the one number m the question states (m ∈ {2, 3, 4, 6}, 400/400 draws, 4 distinct instances in the stage); a Lean statement exists and checks (§4: the residues of the integers mod 3 are {0, 1, 2}), but its value is the range of the stated m, and 400 records of 4 bodies teach no computation (§8 B-4)
18.7 | parity_branch_coverage_atom | lean | none | the answer is {0, …, m − 1} for the one number m the question states (m ∈ {2, 3, 4, 6}, 400/400 draws, 4 distinct instances in the stage); a Lean statement exists and checks (§4: the residues of the integers mod 3 are {0, 1, 2}), but its value is the range of the stated m, and 400 records of 4 bodies teach no computation (§8 B-4)
18.8 | assemble_boundary_ledger_proof | lean | record | 94/94 admitted, 21 distinct answers, modal `4` 13/94; one block of four lanes
18.8 | assemble_branch_leaf_proof | lean | record | 100/100 admitted, 20 distinct answers, modal `9` 20/100; same block
18.8 | assemble_dependency_checked_proof | lean | record | 97/97 admitted, 21 distinct answers, modal `4` 16/97; same block
18.8 | assemble_three_leaf_proof | lean | record | 109/109 admitted, 20 distinct answers, modal `9` 15/109; same block
```

```coverage
module: olympiad_capstone.py
stages: 18.9 18.10 18.11 18.12 18.13 18.14 18.15 18.16
stage | lane | tool | status | note
18.9 | core | lean | record | 79/79 admitted, 10 distinct answers, modal `117` 14/79; one block; every draw gives ∠A and asks ∠C (§4); over 512: up to 1084 trained tokens, as 17.2 `synthetic_cyclic` (§9)
18.9 | dependency | lean | record | 66/66 admitted, 10 distinct answers, modal `63` 9/66; one block; every draw gives ∠A and asks ∠C (§4); over 512: up to 1084 trained tokens, as 17.2 `synthetic_cyclic` (§9)
18.9 | domain | lean | record | 65/65 admitted, 10 distinct answers, modal `144` 8/65; one block; every draw gives ∠A and asks ∠C (§4); over 512: up to 1084 trained tokens, as 17.2 `synthetic_cyclic` (§9)
18.9 | edge | lean | record | 70/70 admitted, 2 distinct answers, modal `165` 37/70; one block; every draw gives ∠A and asks ∠C (§4); over 512: up to 1084 trained tokens, as 17.2 `synthetic_cyclic` (§9)
18.9 | repair | lean | record | 47/47 admitted, 10 distinct answers, modal `99` 8/47; one block; every draw gives ∠A and asks ∠C (§4); over 512: up to 1084 trained tokens, as 17.2 `synthetic_cyclic` (§9)
18.9 | witness | lean | record | 73/73 admitted, 10 distinct answers, modal `108` 11/73; one block; every draw gives ∠A and asks ∠C (§4); over 512: up to 1084 trained tokens, as 17.2 `synthetic_cyclic` (§9)
18.10 | core | lean | none | the answer is {0, …, m − 1} for the one number m the question states (m ∈ {2, 3, 4, 6}, 400/400 draws, 4 distinct instances in the stage); a Lean statement exists and checks (§4: the residues of the integers mod 3 are {0, 1, 2}), but its value is the range of the stated m, and 400 records of 4 bodies teach no computation (§8 B-4)
18.10 | edge | lean | none | the answer is {0, …, m − 1} for the one number m the question states (m ∈ {2, 3, 4, 6}, 400/400 draws, 4 distinct instances in the stage); a Lean statement exists and checks (§4: the residues of the integers mod 3 are {0, 1, 2}), but its value is the range of the stated m, and 400 records of 4 bodies teach no computation (§8 B-4)
18.11 | core | lean | record | 209/209 admitted, 18 distinct answers, modal `1` 28/209; one block
18.11 | edge | lean | record | 191/191 admitted, 8 distinct answers, modal `5,625` 30/191; same block
18.12 | core | lean | beside | two targets: the question asks the attained minimum gap and its equality witness, the answer is the gap only, in 209/209 draws; and a = b, answer 0, in 93/209 (§8 B-7); the beside records ask the gap alone and state it
18.12 | edge | lean | beside | two targets, as core, in 191/191 draws; a = b, answer 0, in 112/191 (§8 B-7)
18.13 | core | lean | record | excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 0/209 (§8 B-8); 209/209 admitted, 30 distinct answers, modal `234` 13/209; one block
18.13 | edge | lean | record | excluded: a point written with no space after its comma, `(35,120)`, reads as the number 35,120, so the question's numbers are not the point's coordinates, 93/191 (§8 B-8); 98/191 admitted, 2 distinct answers, modal `19602` 51/98; same block
18.14 | core | lean | record | 209/209 admitted, 183 distinct answers, modal `38 mod 66` 3/209; one `value verdict` block, the band-16 T-CRT op `crt_system`
18.14 | edge | lean | record | 191/191 admitted, 164 distinct answers, modal `13 mod 18` 4/191; same block
18.15 | core | lean | record | 79/79 admitted, 7 distinct answers, modal `x>=5` 20/79; one block; every question states over ℤ (§9)
18.15 | dependency | lean | record | 66/66 admitted, 7 distinct answers, modal `x>=-8` 13/66; one block; every question states over ℤ (§9)
18.15 | domain | lean | record | 65/65 admitted, 7 distinct answers, modal `x>=0` 13/65; one block; every question states over ℤ (§9)
18.15 | edge | lean | record | 70/70 admitted, 2 distinct answers, modal `x>=10` 47/70; one block; every question states over ℤ (§9)
18.15 | repair | lean | record | 47/47 admitted, 7 distinct answers, modal `x>=5` 11/47; one block; every question states over ℤ (§9)
18.15 | witness | lean | record | 73/73 admitted, 7 distinct answers, modal `x>=2` 16/73; one block; every question states over ℤ (§9)
18.16 | core | lean | none | the answer is {0, …, m − 1} for the one number m the question states (m ∈ {2, 3, 4, 6}, 400/400 draws, 4 distinct instances in the stage); a Lean statement exists and checks (§4: the residues of the integers mod 3 are {0, 1, 2}), but its value is the range of the stated m, and 400 records of 4 bodies teach no computation (§8 B-4)
18.16 | edge | lean | none | the answer is {0, …, m − 1} for the one number m the question states (m ∈ {2, 3, 4, 6}, 400/400 draws, 4 distinct instances in the stage); a Lean statement exists and checks (§4: the residues of the integers mod 3 are {0, 1, 2}), but its value is the range of the stated m, and 400 records of 4 bodies teach no computation (§8 B-4)
```

No template group mixes a `record` lane with a `beside` or `none` lane (M-9):
18.2, 18.7, 18.10, 18.12 and 18.16 are `none` or `beside` in every lane.

## 2. Tool

`lean` for every lane (STYLE §6.1: bands 9-30). A "proof ledger" question
asks for a formal artifact (claim atoms, typed atoms, a leaf) and one value;
the record is the formal artifact a Mathlib user writes, the claim with the
value in its statement, and its proof. The ledger words (`L_gap`,
`verified_by:`) are DSL wording and are not in the statement.

The 18.15 statements are over ℤ for every template: the lane has one hole type,
one template says "over the integers", and every 18.15 answer is an integer
(400/400 draws). The other templates name no domain.

Lanes with no tool variant (STYLE §6.2):

| reason | lanes |
|---|---|
| no op can read the question (lemma names L1..L6 are names, not givens, STYLE L30; the prose has no math span), and the answer is not fixed by the question or is a copy | 18.2, all four lanes |
| the answer is a function of one stated number with 4 values, a copy of the stated modulus's range | 18.7, 18.10, 18.16 |

## 3. Current DSL record

`./.venv/bin/python scripts/trace_design/sample_stage.py 18.4 --seeds 1`, 193
tokens:

```text
Compute the square gap $a^2+b^2-2ab$ for $a=99$, $b=99$ and verify the leaf.
<|S|>
<|0|> given: a=99, b=99, domain=positive
<|1|> goal: verify exact inequality-gap proof atom
<|2|> use: inequality_gap
<|3|> rw: a^2+b^2-2ab=(a-b)^2
<|4|> eval: (a-b)^2=(99-99)^2=0
<|5|> prove_leaf: L_gap inequality_gap value=(a-b)^2=0 equality=a=b
<|6|> verified_by: L_gap <- algebra_inequality_gap
<|7|> check: 99^2+99^2-2*99*99=0
<|8|> answer: 0
<|/S|>
<|A|>
0
<|/A|>
```

18.2 seed 1, 197 tokens (no tool record; the first trace line lists the
lemmas in the build order the answer gives, §8 B-2):

```text
For the dependency ledger L1 needs L5; L3 needs L5; L6 needs L1,L3, emit edges and the build order.
<|S|>
<|0|> given: lemmas L5,L1,L3,L6; dependency edges declared
<|1|> goal: ⊢ DAG∧topo_order
...
<|1|> answer: L5,L1,L3,L6
<|/S|>
```

## 4. Instance and IR

No generator of band 18 carries a structured instance (`cert_payload` is
`None`); every number of a record comes from the question.

Evidence for the `none` rows, kernel-checked on the 3070
(`ignored/spec03/w-m17/lean/none_ok.lean`, `none_fail.lean`; outputs in
`ignored/spec03/w-m17/logs/lean_none_*.txt`):

```text
theorem chain : ∀ a ∈ ({1, 3, 6} : Finset ℕ), ∀ b ∈ ({1, 3, 6} : Finset ℕ), ∀ c ∈ ({1, 3, 6} : Finset ℕ),
    [a, b, c].Nodup → ([a, b, c].idxOf 1 < [a, b, c].idxOf 6 ∧ [a, b, c].idxOf 6 < [a, b, c].idxOf 3 ↔ [a, b, c] = [1, 6, 3]) := by
  decide
theorem part3 : {r : ℤ | ∃ n : ℤ, n % 3 = r} = {0, 1, 2} := by
  ...
```

Both check (18.2 `chain` seed 2, "L6 needs L1; L3 needs L6"; 18.7 seed 1,
mod 3): Lean can state these lanes. The 18.2 `diamond` statement of seed 1
("L1 needs L5; L3 needs L5; L6 needs L1,L3", answer `L5,L1,L3,L6`) in the same
form is false: `decide` proves its negation (`L5,L3,L1,L6` is valid too), so
no statement pins the answer.

- 18.9: every draw gives ∠A and asks ∠C, as band 17 (strategy-recognition.md §4).
- 18.14: the band-16 T-CRT form (STYLE §5.6), `crt_system`; no draw of seeds
  1-400 has an incompatible system, so the label `no solution` is in the
  table and never admitted.

## 5. Tool records

Every sampler record is the first admitted seed of its lane, rendered by
`make_record.py` from the lane block. The beside records carry the corrected
question of §8.

### 5.1 18.1

```lane
stage: 18.1
lane: extract_affine_claim
tool: lean
kind: value
type: int
hole-type: ℤ
declare: functions=f
op: search('^List', q) => affine_value(m2, m1)
op: affine_value(m1, m2)
degenerate: search('x=0(?![\\d,])|f\\(0\\)', q) or search('f\\(x\\)=1x\\$', q) or (search('f\\(x\\)=\\d+x\\$', q) and search('x=1(?![\\d,])|f\\(1\\)', q))
```

```lane
stage: 18.1
lane: extract_diff_of_squares
tool: lean
kind: value
type: int
hole-type: ℝ
op: difference_of_squares(n1, n2)
degenerate: search('a[-−]b=1\\$|a\\+b=1\\$', q)
```

```lane
stage: 18.1
lane: extract_product_sum
tool: lean
kind: value
type: int
hole-type: ℝ
op: sum_product_square_sum(n1, n2)
degenerate: n[0] * n[0] < 4 * n[1]
```

```lane
stage: 18.1
lane: extract_square_gap
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^Formalize', q) => square_gap(n4, n5)
op: square_gap(n1, n2)
```

```record
stage: 18.1
lane: extract_affine_claim
seed: 5
source: sampler
tool: lean
kind: value
tokens: 109
---
Extract the claim atoms for $f(x)=3x+99$ at $x=50$; instantiate $f(50)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 3 * x + 99) : f 50 = 249 := by
  norm_num [h1]
<|/tool|>
<|A|>249<|/A|><|endoftext|>
```

```record
stage: 18.1
lane: extract_diff_of_squares
seed: 2
source: sampler
tool: lean
kind: value
tokens: 143
---
Given $a+b=4$, $a-b=2$: list the formal claims, then instantiate $a^2-b^2$.
<|tool|>lean
import Mathlib
theorem t (a b : ℝ) (h1 : a + b = 4) (h2 : a - b = 2) : a ^ 2 - b ^ 2 = 8 := by
  have h3 : a ^ 2 - b ^ 2 = (a + b) * (a - b) := by ring
  rw [h3, h1, h2]
  norm_num
<|/tool|>
<|A|>8<|/A|><|endoftext|>
```

```record
stage: 18.1
lane: extract_product_sum
seed: 9
source: sampler
tool: lean
kind: value
tokens: 151
---
If $a+b=20$ and $ab=4$, name the claims and instantiate $a^2+b^2$.
<|tool|>lean
import Mathlib
theorem t (a b : ℝ) (h1 : a + b = 20) (h2 : a * b = 4) : a ^ 2 + b ^ 2 = 392 := by
  have h3 : a ^ 2 + b ^ 2 = (a + b) ^ 2 - 2 * (a * b) := by ring
  rw [h3, h1, h2]
  norm_num
<|/tool|>
<|A|>392<|/A|><|endoftext|>
```

```record
stage: 18.1
lane: extract_square_gap
seed: 1
source: sampler
tool: lean
kind: value
tokens: 90
---
Extract the claim atoms for the square-gap statement with $a=2$, $b=4$; instantiate $a^2+b^2-2ab$.
<|tool|>lean
import Mathlib
theorem t : (2 : ℤ) ^ 2 + 4 ^ 2 - 2 * 2 * 4 = 4 := by
  norm_num
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

### 5.2 18.3

```lane
stage: 18.3
lane: normalize_affine_value_goal normalize_boundary_target_goal normalize_integer_domain_goal normalize_negative_intercept_goal
tool: lean
kind: value
type: int
hole-type: ℤ
declare: functions=f
op: affine_value(m1, m2)
degenerate: search('x=0(?![\\d,])|f\\(0\\)', q) or search('f\\(x\\)=1x\\$', q) or (search('f\\(x\\)=\\d+x\\$', q) and search('x=1(?![\\d,])|f\\(1\\)', q))
```

```record
stage: 18.3
lane: normalize_affine_value_goal
seed: 2
source: sampler
tool: lean
kind: value
tokens: 112
---
Put the affine value statement $f(x)=1x-10$ at $x=99$ into validator-ready form and compute $f(99)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 1 * x - 10) : f 99 = 89 := by
  norm_num [h1]
<|/tool|>
<|A|>89<|/A|><|endoftext|>
```

```record
stage: 18.3
lane: normalize_boundary_target_goal
seed: 5
source: sampler
tool: lean
kind: value
tokens: 127
---
Put the affine value statement $f(x)=3x-100$ at $x=1,000$ into validator-ready form and compute $f(1,000)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 3 * x - 100) : f 1000 = 2900 := by
  norm_num [h1]
<|/tool|>
<|A|>2,900<|/A|><|endoftext|>
```

```record
stage: 18.3
lane: normalize_integer_domain_goal
seed: 1
source: sampler
tool: lean
kind: value
tokens: 112
---
Normalize the givens and goal for evaluating $f(x)=10x-10$ at x=10, and give $f(10)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 10 * x - 10) : f 10 = 90 := by
  norm_num [h1]
<|/tool|>
<|A|>90<|/A|><|endoftext|>
```

```record
stage: 18.3
lane: normalize_negative_intercept_goal
seed: 9
source: sampler
tool: lean
kind: value
tokens: 114
---
Put the affine value statement $f(x)=10x-10$ at $x=10$ into validator-ready form and compute $f(10)$.
<|tool|>lean
import Mathlib
theorem t (f : ℤ → ℤ) (h1 : ∀ x : ℤ, f x = 10 * x - 10) : f 10 = 90 := by
  norm_num [h1]
<|/tool|>
<|A|>90<|/A|><|endoftext|>
```

### 5.3 18.4

```lane
stage: 18.4
lane: verify_boundary_gap_leaf verify_equality_gap_leaf verify_inequality_gap_leaf verify_positive_domain_gap_leaf
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^Compute', q) => square_gap(n4, n5)
op: search('\\(a-b\\)\\^2', q) => square_gap_square(n1, n2)
op: square_gap(n1, n2)
```

```record
stage: 18.4
lane: verify_boundary_gap_leaf
seed: 9
source: sampler
tool: lean
kind: value
tokens: 82
---
For $a=99$, $b=10$, compute $(a-b)^2$ and check the nonnegative-square leaf.
<|tool|>lean
import Mathlib
theorem t : ((99 : ℤ) - 10) ^ 2 = 7921 := by
  norm_num
<|/tool|>
<|A|>7,921<|/A|><|endoftext|>
```

```record
stage: 18.4
lane: verify_equality_gap_leaf
seed: 1
source: sampler
tool: lean
kind: value
tokens: 92
---
Compute the square gap $a^2+b^2-2ab$ for $a=99$, $b=99$ and verify the leaf.
<|tool|>lean
import Mathlib
theorem t : (99 : ℤ) ^ 2 + 99 ^ 2 - 2 * 99 * 99 = 0 := by
  norm_num
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 18.4
lane: verify_inequality_gap_leaf
seed: 2
source: sampler
tool: lean
kind: value
tokens: 71
---
For $a=1$, $b=1$, compute $(a-b)^2$ and check the nonnegative-square leaf.
<|tool|>lean
import Mathlib
theorem t : ((1 : ℤ) - 1) ^ 2 = 0 := by
  norm_num
<|/tool|>
<|A|>0<|/A|><|endoftext|>
```

```record
stage: 18.4
lane: verify_positive_domain_gap_leaf
seed: 5
source: sampler
tool: lean
kind: value
tokens: 100
---
Compute the exact gap in $a^2+b^2\ge 2ab$ for $a=100$, $b=10$.
<|tool|>lean
import Mathlib
theorem t : (100 : ℤ) ^ 2 + 10 ^ 2 - 2 * 100 * 10 = 8100 := by
  norm_num
<|/tool|>
<|A|>8,100<|/A|><|endoftext|>
```

### 5.4 18.5

```lane
stage: 18.5
lane: verify_axis_distance_leaf verify_diagonal_distance_leaf verify_distance_leaf verify_large_coordinate_leaf
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^Compute', q) => origin_distance_sq(n4, n5)
op: search('^Verify the metric', q) => origin_distance_sq(n2, n3)
op: origin_distance_sq(n3, n4)
exclude: search('\\(−?\\d+,−?\\d{3}\\)', q)
```

```record
stage: 18.5
lane: verify_axis_distance_leaf
seed: 1
source: sampler
tool: lean
kind: value
tokens: 122
---
For $A=(0,0)$ and $B=(10,0)$, compute the squared distance leaf.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[10, 0] ^ 2 = 100 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>100<|/A|><|endoftext|>
```

```record
stage: 18.5
lane: verify_diagonal_distance_leaf
seed: 5
source: sampler
tool: lean
kind: value
tokens: 117
---
Compute $AB^2$ for the segment from $(0,0)$ to $(9,3)$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[9, 3] ^ 2 = 90 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>90<|/A|><|endoftext|>
```

```record
stage: 18.5
lane: verify_distance_leaf
seed: 2
source: sampler
tool: lean
kind: value
tokens: 116
---
For $A=(0,0)$ and $B=(1,1)$, compute the squared distance leaf.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[1, 1] ^ 2 = 2 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>2<|/A|><|endoftext|>
```

```record
stage: 18.5
lane: verify_large_coordinate_leaf
seed: 24
source: sampler
tool: lean
kind: value
tokens: 136
---
Verify the coordinate-distance leaf for $A=(0,0)$, $B=(99,99)$; give $AB^2$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[99, 99] ^ 2 = 19602 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>19,602<|/A|><|endoftext|>
```

### 5.5 18.6

```lane
stage: 18.6
lane: assumption_refutation_skeleton impossible_square_residue_skeleton modular_contradiction_skeleton residue_table_contradiction
tool: lean
kind: value
type: set
hole-type: Finset ℕ
op: search('^Which', q) => square_residue_obstruction(n3, n4)
op: search('^Structure', q) => square_residue_obstruction(n1, n2)
op: square_residue_obstruction(n2, n3)
```

```record
stage: 18.6
lane: assumption_refutation_skeleton
seed: 5
source: sampler
tool: lean
kind: value
tokens: 131
---
Certify no integer $x$ has $x^2\equiv 2\pmod 5$; give the squares mod 5.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 5).image (fun n : ℕ => n ^ 2 % 5) = {0, 1, 4} ∧ ∀ x : ZMod 5, x ^ 2 ≠ 2 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>{0,1,4}<|/A|><|endoftext|>
```

```record
stage: 18.6
lane: impossible_square_residue_skeleton
seed: 9
source: sampler
tool: lean
kind: value
tokens: 134
---
Refute $x^2\equiv 5\pmod 9$ via the complete square-residue table mod 9.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 9).image (fun n : ℕ => n ^ 2 % 9) = {0, 1, 4, 7} ∧ ∀ x : ZMod 9, x ^ 2 ≠ 5 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>{0,1,4,7}<|/A|><|endoftext|>
```

```record
stage: 18.6
lane: modular_contradiction_skeleton
seed: 2
source: sampler
tool: lean
kind: value
tokens: 124
---
Refute $x^2\equiv 2\pmod 3$ via the complete square-residue table mod 3.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 3).image (fun n : ℕ => n ^ 2 % 3) = {0, 1} ∧ ∀ x : ZMod 3, x ^ 2 ≠ 2 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>{0,1}<|/A|><|endoftext|>
```

```record
stage: 18.6
lane: residue_table_contradiction
seed: 1
source: sampler
tool: lean
kind: value
tokens: 134
---
Refute $x^2\equiv 2\pmod 9$ via the complete square-residue table mod 9.
<|tool|>lean
import Mathlib
theorem t : (Finset.range 9).image (fun n : ℕ => n ^ 2 % 9) = {0, 1, 4, 7} ∧ ∀ x : ZMod 9, x ^ 2 ≠ 2 := by
  exact ⟨by decide +kernel, by decide +kernel⟩
<|/tool|>
<|A|>{0,1,4,7}<|/A|><|endoftext|>
```

### 5.6 18.8

```lane
stage: 18.8
lane: assemble_boundary_ledger_proof assemble_branch_leaf_proof assemble_dependency_checked_proof assemble_three_leaf_proof
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('\\(a-b\\)\\^2', q) => square_gap_square(n1, n2)
op: square_gap(n1, n2)
```

```record
stage: 18.8
lane: assemble_boundary_ledger_proof
seed: 9
source: sampler
tool: lean
kind: value
tokens: 77
---
From the verified leaf, assemble the proof for $a=26$, $b=6$; give $(a-b)^2$.
<|tool|>lean
import Mathlib
theorem t : ((26 : ℤ) - 6) ^ 2 = 400 := by
  norm_num
<|/tool|>
<|A|>400<|/A|><|endoftext|>
```

```record
stage: 18.8
lane: assemble_branch_leaf_proof
seed: 1
source: sampler
tool: lean
kind: value
tokens: 79
---
Assemble the checked square-gap leaf for $a=9$, $b=6$ and report the certified gap.
<|tool|>lean
import Mathlib
theorem t : (9 : ℤ) ^ 2 + 6 ^ 2 - 2 * 9 * 6 = 9 := by
  norm_num
<|/tool|>
<|A|>9<|/A|><|endoftext|>
```

```record
stage: 18.8
lane: assemble_dependency_checked_proof
seed: 5
source: sampler
tool: lean
kind: value
tokens: 86
---
Join the checked gap leaf into the target proof for $a=26$, $b=1$; report the gap.
<|tool|>lean
import Mathlib
theorem t : (26 : ℤ) ^ 2 + 1 ^ 2 - 2 * 26 * 1 = 625 := by
  norm_num
<|/tool|>
<|A|>625<|/A|><|endoftext|>
```

```record
stage: 18.8
lane: assemble_three_leaf_proof
seed: 2
source: sampler
tool: lean
kind: value
tokens: 79
---
Assemble the final square-gap proof for $a=3$, $b=1$ and output the gap value.
<|tool|>lean
import Mathlib
theorem t : (3 : ℤ) ^ 2 + 1 ^ 2 - 2 * 3 * 1 = 4 := by
  norm_num
<|/tool|>
<|A|>4<|/A|><|endoftext|>
```

### 5.7 18.9

```lane
stage: 18.9
lane: core dependency domain edge repair witness
tool: lean
kind: value
type: int
hole-type: ℝ
op: cyclic_opposite_angle(n1)
```

```record
stage: 18.9
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 1057
---
Cyclic quadrilateral $ABCD$ has $\angle A=27^\circ$. Certify the precondition, then find $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 27 * π / 180) : ∠ B C D = 153 * π / 180 := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_right] at h4
    nlinarith [Real.pi_pos]
  have h8 : A ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_left] at h4
    nlinarith [Real.pi_pos]
  have h9 : (∡ B A D).sign ≠ 0 := by
    rw [Real.Angle.sign_ne_zero_iff, EuclideanGeometry.oangle_ne_zero_and_ne_pi_iff_affineIndependent]
    exact (h1.subset (by intro x; simp; tauto)).affineIndependent_of_ne h7.symm h3.left_ne_right h8
  have h10 := h2.oangle_sign_eq_of_sbtw h3
  have h11 := h2.symm.oangle_sign_eq_of_sbtw h3
  have h12 : C ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_right, Real.Angle.sign_zero, EuclideanGeometry.oangle_rotate_sign] at h10
    exact h9 h10
  have h13 : C ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_left, Real.Angle.sign_zero, EuclideanGeometry.oangle_rev, Real.Angle.sign_neg] at h11
    revert h9 h11
    cases (∡ B A C).sign <;> decide +kernel
  have h14 : (2 : ℤ) • ∡ B C D = (2 : ℤ) • ∡ B A D :=
    (h1.subset (by intro x; simp; tauto) : EuclideanGeometry.Cospherical {B, C, A, D}).two_zsmul_oangle_eq h12 h13 h7 h8
  have h15 : (∡ B C D).sign = -(∡ B A D).sign := by
    rw [← EuclideanGeometry.oangle_rotate_sign B C D, h11, ← EuclideanGeometry.oangle_rotate_sign C A B,
      ← EuclideanGeometry.oangle_rotate_sign A B C, EuclideanGeometry.oangle_rev A C B, Real.Angle.sign_neg, ← h10,
      EuclideanGeometry.oangle_rotate_sign B A D]
  have h16 := EuclideanGeometry.cos_oangle_eq_cos_angle h12.symm h13.symm
  rw [Real.Angle.eq_add_pi_of_two_zsmul_eq_of_sign_eq_neg _ _ h14 h15 h9, Real.Angle.cos_add_pi,
    EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, EuclideanGeometry.angle_comm, h4, ← Real.cos_pi_sub] at h16
  have h17 := Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨EuclideanGeometry.angle_nonneg B C D, EuclideanGeometry.angle_le_pi B C D⟩ h16
  linarith
<|/tool|>
<|A|>153<|/A|><|endoftext|>
```

```record
stage: 18.9
lane: dependency
seed: 9
source: sampler
tool: lean
kind: value
tokens: 1051
---
Given cyclic $ABCD$ with $\angle A=117^\circ$, compute the supplementary opposite angle $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 117 * π / 180) : ∠ B C D = 63 * π / 180 := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_right] at h4
    nlinarith [Real.pi_pos]
  have h8 : A ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_left] at h4
    nlinarith [Real.pi_pos]
  have h9 : (∡ B A D).sign ≠ 0 := by
    rw [Real.Angle.sign_ne_zero_iff, EuclideanGeometry.oangle_ne_zero_and_ne_pi_iff_affineIndependent]
    exact (h1.subset (by intro x; simp; tauto)).affineIndependent_of_ne h7.symm h3.left_ne_right h8
  have h10 := h2.oangle_sign_eq_of_sbtw h3
  have h11 := h2.symm.oangle_sign_eq_of_sbtw h3
  have h12 : C ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_right, Real.Angle.sign_zero, EuclideanGeometry.oangle_rotate_sign] at h10
    exact h9 h10
  have h13 : C ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_left, Real.Angle.sign_zero, EuclideanGeometry.oangle_rev, Real.Angle.sign_neg] at h11
    revert h9 h11
    cases (∡ B A C).sign <;> decide +kernel
  have h14 : (2 : ℤ) • ∡ B C D = (2 : ℤ) • ∡ B A D :=
    (h1.subset (by intro x; simp; tauto) : EuclideanGeometry.Cospherical {B, C, A, D}).two_zsmul_oangle_eq h12 h13 h7 h8
  have h15 : (∡ B C D).sign = -(∡ B A D).sign := by
    rw [← EuclideanGeometry.oangle_rotate_sign B C D, h11, ← EuclideanGeometry.oangle_rotate_sign C A B,
      ← EuclideanGeometry.oangle_rotate_sign A B C, EuclideanGeometry.oangle_rev A C B, Real.Angle.sign_neg, ← h10,
      EuclideanGeometry.oangle_rotate_sign B A D]
  have h16 := EuclideanGeometry.cos_oangle_eq_cos_angle h12.symm h13.symm
  rw [Real.Angle.eq_add_pi_of_two_zsmul_eq_of_sign_eq_neg _ _ h14 h15 h9, Real.Angle.cos_add_pi,
    EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, EuclideanGeometry.angle_comm, h4, ← Real.cos_pi_sub] at h16
  have h17 := Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨EuclideanGeometry.angle_nonneg B C D, EuclideanGeometry.angle_le_pi B C D⟩ h16
  linarith
<|/tool|>
<|A|>63<|/A|><|endoftext|>
```

```record
stage: 18.9
lane: domain
seed: 7
source: sampler
tool: lean
kind: value
tokens: 1055
---
Verify the theorem preconditions for cyclic $ABCD$ ($\angle A=36^\circ$) and report $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 36 * π / 180) : ∠ B C D = 144 * π / 180 := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_right] at h4
    nlinarith [Real.pi_pos]
  have h8 : A ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_left] at h4
    nlinarith [Real.pi_pos]
  have h9 : (∡ B A D).sign ≠ 0 := by
    rw [Real.Angle.sign_ne_zero_iff, EuclideanGeometry.oangle_ne_zero_and_ne_pi_iff_affineIndependent]
    exact (h1.subset (by intro x; simp; tauto)).affineIndependent_of_ne h7.symm h3.left_ne_right h8
  have h10 := h2.oangle_sign_eq_of_sbtw h3
  have h11 := h2.symm.oangle_sign_eq_of_sbtw h3
  have h12 : C ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_right, Real.Angle.sign_zero, EuclideanGeometry.oangle_rotate_sign] at h10
    exact h9 h10
  have h13 : C ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_left, Real.Angle.sign_zero, EuclideanGeometry.oangle_rev, Real.Angle.sign_neg] at h11
    revert h9 h11
    cases (∡ B A C).sign <;> decide +kernel
  have h14 : (2 : ℤ) • ∡ B C D = (2 : ℤ) • ∡ B A D :=
    (h1.subset (by intro x; simp; tauto) : EuclideanGeometry.Cospherical {B, C, A, D}).two_zsmul_oangle_eq h12 h13 h7 h8
  have h15 : (∡ B C D).sign = -(∡ B A D).sign := by
    rw [← EuclideanGeometry.oangle_rotate_sign B C D, h11, ← EuclideanGeometry.oangle_rotate_sign C A B,
      ← EuclideanGeometry.oangle_rotate_sign A B C, EuclideanGeometry.oangle_rev A C B, Real.Angle.sign_neg, ← h10,
      EuclideanGeometry.oangle_rotate_sign B A D]
  have h16 := EuclideanGeometry.cos_oangle_eq_cos_angle h12.symm h13.symm
  rw [Real.Angle.eq_add_pi_of_two_zsmul_eq_of_sign_eq_neg _ _ h14 h15 h9, Real.Angle.cos_add_pi,
    EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, EuclideanGeometry.angle_comm, h4, ← Real.cos_pi_sub] at h16
  have h17 := Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨EuclideanGeometry.angle_nonneg B C D, EuclideanGeometry.angle_le_pi B C D⟩ h16
  linarith
<|/tool|>
<|A|>144<|/A|><|endoftext|>
```

```record
stage: 18.9
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 1051
---
Given cyclic $ABCD$ with $\angle A=15^\circ$, compute the supplementary opposite angle $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 15 * π / 180) : ∠ B C D = 165 * π / 180 := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_right] at h4
    nlinarith [Real.pi_pos]
  have h8 : A ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_left] at h4
    nlinarith [Real.pi_pos]
  have h9 : (∡ B A D).sign ≠ 0 := by
    rw [Real.Angle.sign_ne_zero_iff, EuclideanGeometry.oangle_ne_zero_and_ne_pi_iff_affineIndependent]
    exact (h1.subset (by intro x; simp; tauto)).affineIndependent_of_ne h7.symm h3.left_ne_right h8
  have h10 := h2.oangle_sign_eq_of_sbtw h3
  have h11 := h2.symm.oangle_sign_eq_of_sbtw h3
  have h12 : C ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_right, Real.Angle.sign_zero, EuclideanGeometry.oangle_rotate_sign] at h10
    exact h9 h10
  have h13 : C ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_left, Real.Angle.sign_zero, EuclideanGeometry.oangle_rev, Real.Angle.sign_neg] at h11
    revert h9 h11
    cases (∡ B A C).sign <;> decide +kernel
  have h14 : (2 : ℤ) • ∡ B C D = (2 : ℤ) • ∡ B A D :=
    (h1.subset (by intro x; simp; tauto) : EuclideanGeometry.Cospherical {B, C, A, D}).two_zsmul_oangle_eq h12 h13 h7 h8
  have h15 : (∡ B C D).sign = -(∡ B A D).sign := by
    rw [← EuclideanGeometry.oangle_rotate_sign B C D, h11, ← EuclideanGeometry.oangle_rotate_sign C A B,
      ← EuclideanGeometry.oangle_rotate_sign A B C, EuclideanGeometry.oangle_rev A C B, Real.Angle.sign_neg, ← h10,
      EuclideanGeometry.oangle_rotate_sign B A D]
  have h16 := EuclideanGeometry.cos_oangle_eq_cos_angle h12.symm h13.symm
  rw [Real.Angle.eq_add_pi_of_two_zsmul_eq_of_sign_eq_neg _ _ h14 h15 h9, Real.Angle.cos_add_pi,
    EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, EuclideanGeometry.angle_comm, h4, ← Real.cos_pi_sub] at h16
  have h17 := Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨EuclideanGeometry.angle_nonneg B C D, EuclideanGeometry.angle_le_pi B C D⟩ h16
  linarith
<|/tool|>
<|A|>165<|/A|><|endoftext|>
```

```record
stage: 18.9
lane: repair
seed: 19
source: sampler
tool: lean
kind: value
tokens: 1057
---
Cyclic quadrilateral $ABCD$ has $\angle A=18^\circ$. Certify the precondition, then find $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 18 * π / 180) : ∠ B C D = 162 * π / 180 := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_right] at h4
    nlinarith [Real.pi_pos]
  have h8 : A ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_left] at h4
    nlinarith [Real.pi_pos]
  have h9 : (∡ B A D).sign ≠ 0 := by
    rw [Real.Angle.sign_ne_zero_iff, EuclideanGeometry.oangle_ne_zero_and_ne_pi_iff_affineIndependent]
    exact (h1.subset (by intro x; simp; tauto)).affineIndependent_of_ne h7.symm h3.left_ne_right h8
  have h10 := h2.oangle_sign_eq_of_sbtw h3
  have h11 := h2.symm.oangle_sign_eq_of_sbtw h3
  have h12 : C ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_right, Real.Angle.sign_zero, EuclideanGeometry.oangle_rotate_sign] at h10
    exact h9 h10
  have h13 : C ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_left, Real.Angle.sign_zero, EuclideanGeometry.oangle_rev, Real.Angle.sign_neg] at h11
    revert h9 h11
    cases (∡ B A C).sign <;> decide +kernel
  have h14 : (2 : ℤ) • ∡ B C D = (2 : ℤ) • ∡ B A D :=
    (h1.subset (by intro x; simp; tauto) : EuclideanGeometry.Cospherical {B, C, A, D}).two_zsmul_oangle_eq h12 h13 h7 h8
  have h15 : (∡ B C D).sign = -(∡ B A D).sign := by
    rw [← EuclideanGeometry.oangle_rotate_sign B C D, h11, ← EuclideanGeometry.oangle_rotate_sign C A B,
      ← EuclideanGeometry.oangle_rotate_sign A B C, EuclideanGeometry.oangle_rev A C B, Real.Angle.sign_neg, ← h10,
      EuclideanGeometry.oangle_rotate_sign B A D]
  have h16 := EuclideanGeometry.cos_oangle_eq_cos_angle h12.symm h13.symm
  rw [Real.Angle.eq_add_pi_of_two_zsmul_eq_of_sign_eq_neg _ _ h14 h15 h9, Real.Angle.cos_add_pi,
    EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, EuclideanGeometry.angle_comm, h4, ← Real.cos_pi_sub] at h16
  have h17 := Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨EuclideanGeometry.angle_nonneg B C D, EuclideanGeometry.angle_le_pi B C D⟩ h16
  linarith
<|/tool|>
<|A|>162<|/A|><|endoftext|>
```

```record
stage: 18.9
lane: witness
seed: 5
source: sampler
tool: lean
kind: value
tokens: 1051
---
Given cyclic $ABCD$ with $\angle A=63^\circ$, compute the supplementary opposite angle $\angle C$.
<|tool|>lean
import Mathlib
open EuclideanGeometry Real
theorem t (A B C D P : EuclideanSpace ℝ (Fin 2)) (h1 : EuclideanGeometry.Cospherical {A, B, C, D}) (h2 : Sbtw ℝ A P C) (h3 : Sbtw ℝ B P D) (h4 : ∠ D A B = 63 * π / 180) : ∠ B C D = 117 * π / 180 := by
  have h5 : Fact (Module.finrank ℝ (EuclideanSpace ℝ (Fin 2)) = 2) := ⟨by simp⟩
  have h6 : Module.Oriented ℝ (EuclideanSpace ℝ (Fin 2)) (Fin 2) := ⟨(EuclideanSpace.basisFun _ ℝ).toBasis.orientation⟩
  have h7 : A ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_right] at h4
    nlinarith [Real.pi_pos]
  have h8 : A ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.angle_self_left] at h4
    nlinarith [Real.pi_pos]
  have h9 : (∡ B A D).sign ≠ 0 := by
    rw [Real.Angle.sign_ne_zero_iff, EuclideanGeometry.oangle_ne_zero_and_ne_pi_iff_affineIndependent]
    exact (h1.subset (by intro x; simp; tauto)).affineIndependent_of_ne h7.symm h3.left_ne_right h8
  have h10 := h2.oangle_sign_eq_of_sbtw h3
  have h11 := h2.symm.oangle_sign_eq_of_sbtw h3
  have h12 : C ≠ B := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_right, Real.Angle.sign_zero, EuclideanGeometry.oangle_rotate_sign] at h10
    exact h9 h10
  have h13 : C ≠ D := by
    rintro rfl
    rw [EuclideanGeometry.oangle_self_left, Real.Angle.sign_zero, EuclideanGeometry.oangle_rev, Real.Angle.sign_neg] at h11
    revert h9 h11
    cases (∡ B A C).sign <;> decide +kernel
  have h14 : (2 : ℤ) • ∡ B C D = (2 : ℤ) • ∡ B A D :=
    (h1.subset (by intro x; simp; tauto) : EuclideanGeometry.Cospherical {B, C, A, D}).two_zsmul_oangle_eq h12 h13 h7 h8
  have h15 : (∡ B C D).sign = -(∡ B A D).sign := by
    rw [← EuclideanGeometry.oangle_rotate_sign B C D, h11, ← EuclideanGeometry.oangle_rotate_sign C A B,
      ← EuclideanGeometry.oangle_rotate_sign A B C, EuclideanGeometry.oangle_rev A C B, Real.Angle.sign_neg, ← h10,
      EuclideanGeometry.oangle_rotate_sign B A D]
  have h16 := EuclideanGeometry.cos_oangle_eq_cos_angle h12.symm h13.symm
  rw [Real.Angle.eq_add_pi_of_two_zsmul_eq_of_sign_eq_neg _ _ h14 h15 h9, Real.Angle.cos_add_pi,
    EuclideanGeometry.cos_oangle_eq_cos_angle h7.symm h8.symm, EuclideanGeometry.angle_comm, h4, ← Real.cos_pi_sub] at h16
  have h17 := Real.injOn_cos ⟨by linarith [Real.pi_pos], by linarith [Real.pi_pos]⟩ ⟨EuclideanGeometry.angle_nonneg B C D, EuclideanGeometry.angle_le_pi B C D⟩ h16
  linarith
<|/tool|>
<|A|>117<|/A|><|endoftext|>
```

### 5.8 18.11

```lane
stage: 18.11
lane: core edge
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^Certify', q) => square_gap_square(n2, n3)
op: square_gap(n1, n2)
```

```record
stage: 18.11
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 81
---
Given $a=13$, $b=1$ (positive), compute the exact square gap.
<|tool|>lean
import Mathlib
theorem t : (13 : ℤ) ^ 2 + 1 ^ 2 - 2 * 13 * 1 = 144 := by
  norm_num
<|/tool|>
<|A|>144<|/A|><|endoftext|>
```

```record
stage: 18.11
lane: edge
seed: 5
source: sampler
tool: lean
kind: value
tokens: 84
---
Certify the exact gap $(a-b)^2$ for $a=100$, $b=1$; compute the exact square gap.
<|tool|>lean
import Mathlib
theorem t : ((100 : ℤ) - 1) ^ 2 = 9801 := by
  norm_num
<|/tool|>
<|A|>9,801<|/A|><|endoftext|>
```

### 5.9 18.12

```lane
stage: 18.12
lane: core edge
tool: lean
kind: value
type: int
hole-type: ℤ
op: search('^Certify', q) => square_gap_square(n2, n3)
op: search('^For positive', q) => square_gap(n1, n2)
op: square_gap(n1, n2)
```

```record
stage: 18.12
lane: core
seed: 1
source: beside
tool: lean
kind: value
note: §8 B-7: one target, the gap, and its expression stated; the old question also asked an equality witness the answer does not give
tokens: 90
---
Given $a=13$, $b=1$ (positive), compute the gap $a^2+b^2-2ab$.
<|tool|>lean
import Mathlib
theorem t : (13 : ℤ) ^ 2 + 1 ^ 2 - 2 * 13 * 1 = 144 := by
  norm_num
<|/tool|>
<|A|>144<|/A|><|endoftext|>
```

```record
stage: 18.12
lane: edge
seed: 5
source: beside
tool: lean
kind: value
note: §8 B-7: one target, the gap; the old question also asked an equality witness
tokens: 82
---
Certify the exact gap $(a-b)^2$ for $a=100$, $b=1$; compute the gap.
<|tool|>lean
import Mathlib
theorem t : ((100 : ℤ) - 1) ^ 2 = 9801 := by
  norm_num
<|/tool|>
<|A|>9,801<|/A|><|endoftext|>
```

### 5.10 18.13

```lane
stage: 18.13
lane: core edge
tool: lean
kind: value
type: int
hole-type: ℝ
op: search('^Compute', q) => origin_distance_sq(n3, n4)
op: search('^Certify', q) => origin_distance_sq(n4, n5)
op: origin_distance_sq(n2, n3)
exclude: search('\\(−?\\d+,−?\\d{3}\\)', q)
```

```record
stage: 18.13
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 122
---
Repair the dependency by proving $AB^2$ for $B=(12,4)$ (anchor origin).
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[12, 4] ^ 2 = 160 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>160<|/A|><|endoftext|>
```

```record
stage: 18.13
lane: edge
seed: 5
source: sampler
tool: lean
kind: value
tokens: 133
---
Verify the metric predicate $AB^2$ for $B=(100,99)$ anchored at $(0,0)$.
<|tool|>lean
import Mathlib
theorem t : dist (!₂[0, 0] : EuclideanSpace ℝ (Fin 2)) !₂[100, 99] ^ 2 = 19801 := by
  rw [EuclideanSpace.dist_eq, Real.sq_sqrt (by positivity)]
  norm_num [Fin.sum_univ_two]
<|/tool|>
<|A|>19801<|/A|><|endoftext|>
```

### 5.11 18.14

```lane
stage: 18.14
lane: core edge
tool: lean
kind: value verdict
type: record
read: $0 mod $1 => ($0, $1)
hole-type: ℕ ; ℕ
type: no solution => label
op: crt_system(n1, n2, n3, n4)
```

```record
stage: 18.14
lane: core
seed: 1
source: sampler
tool: lean
kind: value
tokens: 115
---
Merge $x\equiv 7\pmod{9}$ and $x\equiv 1\pmod{5}$; give the CRT residue class.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 9 = 7 ∧ x % 5 = 1 ↔ x % 45 = 16) ∧ 16 < 45 := by
  constructor <;> omega
<|/tool|>
<|A|>16 mod 45<|/A|><|endoftext|>
```

```record
stage: 18.14
lane: edge
seed: 5
source: sampler
tool: lean
kind: value
tokens: 117
---
Merge $x\equiv 1\pmod{11}$ and $x\equiv 4\pmod{7}$; give the CRT residue class.
<|tool|>lean
import Mathlib
theorem t : (∀ x : ℕ, x % 11 = 1 ∧ x % 7 = 4 ↔ x % 77 = 67) ∧ 67 < 77 := by
  constructor <;> omega
<|/tool|>
<|A|>67 mod 77<|/A|><|endoftext|>
```

### 5.12 18.15

```lane
stage: 18.15
lane: core dependency domain edge repair witness
tool: lean
kind: value
type: int
read: x>=$0 => $0
hole-type: ℤ
op: linear_lower_bound(m1)
```

```record
stage: 18.15
lane: core
seed: 2
source: sampler
tool: lean
kind: value
tokens: 112
---
Convert $ 2x+16\ge 0$ into typed atoms (vars/hypotheses/target) and report $x$'s bound.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | 0 ≤ 2 * x + 16} = Set.Ici (-8) := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_Ici]
  omega
<|/tool|>
<|A|>x>=−8<|/A|><|endoftext|>
```

```record
stage: 18.15
lane: dependency
seed: 9
source: sampler
tool: lean
kind: value
tokens: 110
---
Convert $ 6x+6\ge 0$ into typed atoms (vars/hypotheses/target) and report $x$'s bound.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | 0 ≤ 6 * x + 6} = Set.Ici (-1) := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_Ici]
  omega
<|/tool|>
<|A|>x>=−1<|/A|><|endoftext|>
```

```record
stage: 18.15
lane: domain
seed: 7
source: sampler
tool: lean
kind: value
tokens: 105
---
Normalize $ 3x+0 \ge 0$ over the integers to Lean-shaped atoms and solve for the bound on $x$.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | 0 ≤ 3 * x + 0} = Set.Ici 0 := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_Ici]
  omega
<|/tool|>
<|A|>x>=0<|/A|><|endoftext|>
```

```record
stage: 18.15
lane: edge
seed: 1
source: sampler
tool: lean
kind: value
tokens: 109
---
Normalize $ 3x-30 \ge 0$ over the integers to Lean-shaped atoms and solve for the bound on $x$.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | 0 ≤ 3 * x - 30} = Set.Ici 10 := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_Ici]
  omega
<|/tool|>
<|A|>x>=10<|/A|><|endoftext|>
```

```record
stage: 18.15
lane: repair
seed: 19
source: sampler
tool: lean
kind: value
tokens: 107
---
Normalize $ 2x-18 \ge 0$ over the integers to Lean-shaped atoms and solve for the bound on $x$.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | 0 ≤ 2 * x - 18} = Set.Ici 9 := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_Ici]
  omega
<|/tool|>
<|A|>x>=9<|/A|><|endoftext|>
```

```record
stage: 18.15
lane: witness
seed: 5
source: sampler
tool: lean
kind: value
tokens: 110
---
Convert $ 4x-20\ge 0$ into typed atoms (vars/hypotheses/target) and report $x$'s bound.
<|tool|>lean
import Mathlib
theorem t : {x : ℤ | 0 ≤ 4 * x - 20} = Set.Ici 5 := by
  ext x
  simp only [Set.mem_setOf_eq, Set.mem_Ici]
  omega
<|/tool|>
<|A|>x>=5<|/A|><|endoftext|>
```

## 6. Contract check

- The question fixes the trace shape: each template maps to one op line, and
  the op writes one statement form and one proof form.
- 18.4, 18.8, 18.11: the gap is stated as the question writes it,
  `(a - b) ^ 2` when the question writes `(a-b)^2`, else
  `a ^ 2 + b ^ 2 - 2 * a * b`. Several templates name the gap only by the word
  ("Verify the square-gap proof leaf for a=9, b=9; report the gap"); the
  statement then writes `a ^ 2 + b ^ 2 - 2 * a * b`, the form the other
  templates of the group state (§8 B-6).
- The answer is not copyable in a record lane. A draw whose answer is a
  stated number by an identity is dropped by a `degenerate:` predicate: f(0),
  f(x) = 1x, or f(1) with no intercept (§8 B-9); a − b = 1 or a + b = 1
  (§8 B-10). After them, 84 of the 4,137 admitted rows have an answer equal to
  some number the question states. In every template with 10 or more admitted
  rows, no number position equals the answer in more than 24% of the rows
  (18.5 `verify_axis_distance_leaf`, 5/21: AB² = 1 for B = (1, 0)). Each match
  is a small-number coincidence, such as the gap 4 at a = 6, b = 4.
- Lanes with a high modal share: 18.4 `verify_equality_gap_leaf` answers 0 in
  every row (a = b; the group answers otherwise); 18.15 `edge`, 18.5
  `verify_large_coordinate_leaf`, 18.9 `edge` and 18.13 `edge` draw 2
  answers each; their groups answer otherwise.

## 7. Phrase classes

None: the question is the draw's question (STYLE v2.8 §2.1, R-10).

## 8. Beside-stage requirements

| id | requirement for the sibling stage | evidence | blocks? |
|---|---|---|---|
| B-1 | 18.1 `extract_product_sum`: draw s² ≥ 4p, so real a, b exist | s² < 4p in 15/94 draws; the DSL answers s² − 2p anyway | no |
| B-2 | 18.2 `diamond`, `branch_merge`: ask for the build order that takes the smallest available index first (the order the answers give); and do not list the lemmas in the answer order in the trace's first line | more than one valid order in 100/100 and 97/97 draws (`tools/measure_none.py`); `given: lemmas L5,L1,L3,L6` is the answer order | yes |
| B-3 | 18.2 `cycle_reject`: name two or more candidate edges and ask which one closes a cycle | the answer names the one proposed edge the question states in 94/94 draws | yes |
| B-4 | 18.7, 18.10, 18.16: ask for a value the case split computes (for example the residues of n² or n³ mod m), not the partition of the stated m | the answer is {0, …, m − 1} in 400/400 draws of each stage; 4 instances | yes |
| B-5 | 18.2: an op for lemma-dependency questions needs a transcriber construct for `Li needs Lj,Lk` lists (names, not numbers) | `transcribe` returns no reference for these questions | yes |
| B-6 | 18.4, 18.8, 18.11: state the gap's expression in every template; 18.4 `verify_equality_gap_leaf` draws a = b in every draw | `Verify the square-gap proof leaf for $a=9$, $b=9$; report the gap.` names no expression; a = b in 100/100 equality-lane draws | no |
| B-7 | 18.12: ask one target, the gap, and state it; draw a = b in at most a quarter of the draws | "compute the attained minimum gap and its equality witness" answers the gap only (400/400); a = b in 205/400 | yes |
| B-8 | 18.5, 18.13: write a point with a space after the comma, as band 17 requires (strategy-recognition.md, its row B-7) | `B=(100,100)` reads as the number 100,100; the lane blocks exclude these draws: 70/400 of 18.5 (46 of the 94 `verify_large_coordinate_leaf` draws) and 93/400 of 18.13 | no |
| B-9 | 18.1 `extract_affine_claim`, 18.3: do not ask f(0), f(1) of f(x) = ax, or any value of f(x) = 1x | 17/97 draws of 18.1 and 57/400 of 18.3; the value then copies the intercept, the slope or the point (`f(x)=9x+100` at x = 0 gives 100) | no |
| B-10 | 18.1 `extract_diff_of_squares`: draw a + b and a − b both above 1 | a − b = 1 in 11/109 draws; a² − b² then copies a + b | no |

## 9. Conventions

- Over 512 trained tokens: 18.9, the cyclic-angle proof of
  strategy-recognition.md §9.
- 18.15 states every question over ℤ (§2).

## 10. Open questions for the maintainer

- 18.7, 18.10 and 18.16 are `none` by judgement, not because Lean cannot state
  them (§4). The alternative is a record per draw of
  `{r : ℤ | ∃ n : ℤ, n % m = r} = {0, …, m − 1}`: 1,200 rows with 4 distinct
  bodies. I judged that to teach the range of m and nothing else.

## 11. Not verified

- Lint: `lint_records.py` with Lean on strategy-recognition.md and
  proof-ledgers.md together gives SUMMARY PASS (v2 rules), 0 violations, 105
  of 105 admissible records and 6 of 6 beside exemplars (2026-10-08).
- Lean: `leanprover/lean4:v4.31.0`, Mathlib `fabf563a7c95a166b8d7b6efca11c8b4dc9d911f`
  (`lean_check.sh --env`). The admission run of bands 17 and 18 (seeds 1-400)
  kernel-checked every distinct admitted body with its `u`. The lint run
  checked every record of §5 with Lean. Seeds past 400 were not drawn.
- 18.14's label `no solution` has a refutation proof in the band-16 op
  (`crt_system`), but no draw of seeds 1-400 selects it, so no row of this
  band checked it.
- The `none` rows of 18.2 rest on `tools/measure_none.py` over seeds 1-400 and
  on two kernel runs (§4); a lemma graph with a unique order other than a
  chain was not looked for in later seeds.
- The beside records' questions are designs. No sibling generator exists.
